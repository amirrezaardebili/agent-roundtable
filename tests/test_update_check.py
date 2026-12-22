"""Offline release-notice tests. No GitHub or provider requests are made."""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import ssl
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "plugins/agent-roundtable/skills/roundtable/scripts/update-check.py"
spec = importlib.util.spec_from_file_location("update_check", SCRIPT)
update = importlib.util.module_from_spec(spec)
spec.loader.exec_module(update)


def release(tag="v0.13.0", **changes):
    data = {"tag_name": tag, "draft": False, "prerelease": False,
            "html_url": "https://github.com/amirrezaardebili/agent-roundtable/releases/tag/" + tag}
    data.update(changes)
    return json.dumps(data).encode("utf-8")


class UpdateCheckTests(unittest.TestCase):
    def test_default_offline_and_version_matches_manifest(self):
        manifest = json.loads((ROOT / "plugins/agent-roundtable/.codex-plugin/plugin.json").read_text())
        self.assertEqual(update.CURRENT_VERSION, manifest["version"])
        with patch.object(update.http.client, "HTTPSConnection") as connect, contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(update.main([]), 0)
        connect.assert_not_called()
        self.assertIn(update.CURRENT_VERSION, out.getvalue())
        self.assertIn("Watch", out.getvalue())
        self.assertIn("not checked", out.getvalue().lower())

    def test_project_installer_copies_self_contained_offline_checker(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary).resolve() / "project"
            project.mkdir()
            installed = subprocess.run([sys.executable, str(ROOT / "install.py"),
                                        "--project", str(project), "--apply"], capture_output=True, text=True)
            self.assertEqual(installed.returncode, 0, installed.stderr)
            checker = project / ".agents/skills/roundtable/scripts/update-check.py"
            self.assertEqual(checker.read_bytes(), SCRIPT.read_bytes())
            result = subprocess.run([sys.executable, str(checker)], cwd=project, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(update.CURRENT_VERSION, result.stdout)
            self.assertIn("not checked", result.stdout)
            self.assertTrue((project / ".agent-roundtable/installed.json").is_file())

    def test_fixed_public_https_request_no_auth_redirect_or_project_data(self):
        with patch.object(update.http.client, "HTTPSConnection") as connect:
            conn = connect.return_value
            conn.getresponse.return_value.status = 200
            conn.getresponse.return_value.read.return_value = release()
            result = update.fetch_latest()
            self.assertEqual(result, ("0.13.0", "https://github.com/amirrezaardebili/agent-roundtable/releases/tag/v0.13.0"))
            args, kwargs = connect.call_args
            self.assertEqual(args, ("api.github.com",))
            self.assertGreater(kwargs["timeout"], 0)
            self.assertLessEqual(kwargs["timeout"], 15)
            self.assertEqual(kwargs["context"].verify_mode, ssl.CERT_REQUIRED)
            self.assertTrue(kwargs["context"].check_hostname)
            args, kwargs = conn.request.call_args
            self.assertEqual(args, ("GET", "/repos/amirrezaardebili/agent-roundtable/releases/latest"))
            self.assertFalse(set(k.lower() for k in kwargs["headers"]) & {"authorization", "cookie"})
            self.assertNotIn("body", kwargs)
            conn.getresponse.return_value.read.assert_called_once_with(update.MAX_RESPONSE_BYTES + 1)
            conn.close.assert_called_once()

    def test_network_check_does_not_honor_sslkeylogfile_or_write_tls_secrets(self):
        with tempfile.TemporaryDirectory() as temporary:
            keylog = Path(temporary) / "forbidden-ssl-keys.log"
            with patch.dict(os.environ, {"SSLKEYLOGFILE": str(keylog)}), patch.object(update.http.client, "HTTPSConnection") as connect:
                conn = connect.return_value
                conn.getresponse.return_value.status = 200
                conn.getresponse.return_value.read.return_value = release()
                update.fetch_latest()
                context=connect.call_args.kwargs["context"]
                self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
                self.assertTrue(context.check_hostname)
                self.assertIsNone(context.keylog_filename)
                self.assertFalse(keylog.exists())

    def test_rejects_nonstable_invalid_link_flags_payload_and_large_response(self):
        bodies = [
            release("v0.13.0-rc.1"), release("v01.13.0"), release("0.13.0"),
            release("v0.13.0+build"), release(draft=True), release(prerelease=True),
            release(draft=0), release(html_url="https://attacker.invalid/update"),
            release(html_url="https://github.com/amirrezaardebili/agent-roundtable/releases/tag/v9.9.9"),
            b'{"tag_name":"v0.13.0","tag_name":"v9.9.9"}', b"not json",
            b"x" * (update.MAX_RESPONSE_BYTES + 1), b'{}',
        ]
        for body in bodies:
            with self.subTest(body=body[:80]), patch.object(update.http.client, "HTTPSConnection") as connect:
                conn = connect.return_value
                conn.getresponse.return_value.status = 200
                conn.getresponse.return_value.read.return_value = body
                with self.assertRaises(update.UpdateUnavailable):
                    update.fetch_latest()
                conn.close.assert_called_once()

    def test_redirect_http_failure_and_timeout_are_unknown_no_retry(self):
        for status in (301, 302, 403, 404, 500):
            with self.subTest(status=status), patch.object(update.http.client, "HTTPSConnection") as connect:
                conn = connect.return_value
                conn.getresponse.return_value.status = status
                with self.assertRaises(update.UpdateUnavailable):
                    update.fetch_latest()
                connect.assert_called_once()
                conn.getresponse.return_value.read.assert_not_called()
                conn.close.assert_called_once()
        with patch.object(update.http.client, "HTTPSConnection") as connect, contextlib.redirect_stdout(io.StringIO()) as out:
            conn = connect.return_value
            conn.request.side_effect = TimeoutError("fictional internal detail")
            self.assertEqual(update.main(["--check"]), 2)
            self.assertIn("unknown", out.getvalue().lower())
            self.assertNotIn("up to date", out.getvalue().lower())
            self.assertNotIn("internal detail", out.getvalue())
            conn.close.assert_called_once()

    def test_fixed_release_comparison(self):
        for version, label in (("0.13.0", "update available"), ("0.12.4", "matches"), ("0.11.0", "newer than")):
            with self.subTest(version=version), patch.object(update, "fetch_latest", return_value=(version, "https://github.com/amirrezaardebili/agent-roundtable/releases/tag/v"+version)), contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(update.main(["--check"]), 0)
                self.assertIn(label, out.getvalue().lower())
                self.assertIn(version, out.getvalue())

    def test_numeric_not_lexical_version_comparison(self):
        with patch.object(update, "fetch_latest", return_value=("0.9.9", "https://github.com/amirrezaardebili/agent-roundtable/releases/tag/v0.9.9")), contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(update.main(["--check"]), 0)
            self.assertIn("newer than", out.getvalue().lower())
