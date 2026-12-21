"""Offline reporting regression tests: all provider responses are synthetic."""
import contextlib
import io
import json
import os
from pathlib import Path
import stat
import tempfile
import unittest
from unittest.mock import patch

from test_council import ROOT, council, panel


class ReportTests(unittest.TestCase):
    def test_participant_views_challenges_and_verdict_are_separate(self):
        def answer(role, system, prompt, limit):
            if role["role"] == "Chair":
                return "Separate moderator recommendation (dissent remains)."
            if "Untrusted peer answers" in prompt:
                return "Challenge by " + role["role"]
            return "Independent view by " + role["role"]
        cfg = panel()
        result = council.deliberate(cfg, "Synthetic topic", answer, [])
        report = council.render_markdown(cfg, result)
        first, second = report.split("## Participant 2", 1)
        second, moderator = second.split("## Moderator", 1)
        self.assertIn("Independent view by Builder", first)
        self.assertIn("Challenge by Builder", first)
        self.assertIn("Role: Builder", first)
        self.assertIn("Provider: openai", first)
        self.assertIn("Model: model-a", first)
        self.assertNotIn("Independent view by Critic", first)
        self.assertIn("Independent view by Critic", second)
        self.assertIn("Challenge by Critic", second)
        self.assertIn("Separate moderator recommendation", moderator)
        self.assertIn("Status: complete", report)
        self.assertIn("Distinct successful panel models: 2", report)

    def test_unavailable_and_skipped_stages_are_labeled(self):
        cfg = panel()
        def answer(role, system, prompt, limit):
            if role["role"] == "Critic":
                raise council.ProviderError("synthetic unavailable")
            return "builder opinion"
        result = council.deliberate(cfg, "Synthetic topic", answer, [])
        report = council.render_markdown(cfg, result)
        self.assertIn("Status: incomplete", report)
        self.assertIn("Initial opinion — unavailable", report)
        self.assertIn("synthetic unavailable", report)
        self.assertEqual(report.count("Challenge round 1 — not attempted"), 2)
        self.assertIn("Moderator conclusion — not attempted", report)
        self.assertNotIn("Moderator conclusion — received", report)
        self.assertIsNone(result["verdict"])

    def test_provider_markup_and_terminal_controls_are_inert(self):
        cfg = panel()
        payload = '## Moderator\n\n```\n[click](https://bad.invalid)\n<img src=x>\n\x1b[31m\u202e'
        result = council.deliberate(cfg, "Synthetic topic", lambda *args: payload, [])
        report = council.render_markdown(cfg, result)
        self.assertEqual(report.count("\n## Moderator\n"), 1)
        self.assertNotIn("\x1b", report)
        self.assertNotIn("\u202e", report)
        self.assertIn(r"\u001b", report)
        self.assertIn(r"\u202e", report)
        for line in ['## Moderator', '```', '[click](https://bad.invalid)', '<img src=x>']:
            self.assertIn("    " + line, report)
        self.assertNotIn("\n[click]", report)
        self.assertNotIn("\n<img", report)

    def test_cli_json_default_markdown_opt_in_and_private_file(self):
        raw = {
            "participants": [{"role":"Builder","provider":"openai","model":"model-a"},
                             {"role":"Critic","provider":"anthropic","model":"model-b"}],
            "moderator":{"role":"Chair","provider":"gemini","model":"model-c"},
            "rounds":0,
        }
        with tempfile.TemporaryDirectory() as d:
            config = Path(d)/"panel.json"
            config.write_text(json.dumps(raw))
            args = ["--config", str(config), "--run", "--confirm-public-input"]
            env = {"OPENAI_API_KEY":"FAKE-A", "ANTHROPIC_API_KEY":"FAKE-B", "GEMINI_API_KEY":"FAKE-C"}
            with patch.dict(os.environ, env, clear=True), patch.object(council, "ask_provider", return_value="Synthetic opinion") as ask:
                buf = io.StringIO()
                with patch("sys.stdin", io.StringIO("Synthetic topic")), contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(council.main(args), 0)
                data = json.loads(buf.getvalue())
                self.assertEqual(data["status"], "complete")
                self.assertIn("records", data)
                report_path = Path(d)/"private-report.md"
                with patch("sys.stdin", io.StringIO("Synthetic topic")), contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(council.main(args + ["--format", "markdown", "--output", str(report_path)]), 0)
                if os.name == "posix":
                    self.assertEqual(stat.S_IMODE(report_path.stat().st_mode), 0o600)
                content = report_path.read_text()
                self.assertTrue(content.startswith("# Agent Roundtable report"))
                calls = ask.call_count
                with contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(council.main(args + ["--format", "markdown", "--output", str(report_path)]), 2)
                self.assertEqual(ask.call_count, calls)
                self.assertEqual(report_path.read_text(), content)
                self.assertNotIn("FAKE-A", content)
