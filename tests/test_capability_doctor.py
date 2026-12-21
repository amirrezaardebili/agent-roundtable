import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "checks/capability_doctor.py"
MARKER = "SYNTHETIC_SECRET_DO_NOT_ECHO"


def manifest_hash(rows):
    return hashlib.sha256(json.dumps(sorted(rows, key=lambda row: row["path"]), separators=(",", ":"), ensure_ascii=True, sort_keys=True).encode()).hexdigest()


def fixture(files=None):
    c = {"id": "example-skill", "kind": "skill", "version": "1.0.0",
         "source": "https://example.invalid/project", "sha256": "a" * 64,
         "license": "MIT", "review": "approved",
         "permissions": {"network": False, "filesystem_read": True,
                         "filesystem_write": False, "execution": False, "external_share": False}}
    if files is not None:
        c["files"] = files; c["sha256"] = manifest_hash(files)
    return {"schema_version": 1, "capabilities": [c]}


class CapabilityDoctorTests(unittest.TestCase):
    def doctor(self, d, args=()):
        p = subprocess.run([sys.executable, str(SCRIPT), *args],
                           input=d if isinstance(d, str) else json.dumps(d),
                           text=True, capture_output=True)
        self.assertEqual(p.stderr, "")
        self.assertNotIn(MARKER, p.stdout)
        return p

    def test_reviewed_inventory_only_pass(self):
        p = self.doctor(fixture())
        self.assertEqual(p.returncode, 0)
        self.assertIn("PASS:", p.stdout)
        self.assertIn("not verification or permission", p.stdout)

    def test_review_missing_unknown_or_rejected(self):
        for change in (
            lambda c: c.update(review="unknown"),
            lambda c: c.pop("sha256"),
            lambda c: c["permissions"].pop("execution"),
            lambda c: c.update(version="latest"),
            lambda c: c.update(license="NOASSERTION"),
            lambda c: c.update(source="https://example.invalid/x?token="+MARKER),
            lambda c: c.update(source="https://@example.invalid/project"),
            lambda c: c.update(sha256="a"*63),
        ):
            d = fixture(); change(d["capabilities"][0]); p = self.doctor(d)
            self.assertEqual(p.returncode, 2)
            self.assertIn("UNKNOWN:", p.stdout)
        d = fixture(); d["capabilities"][0]["review"]="hold"; p = self.doctor(d)
        self.assertEqual(p.returncode,10); self.assertIn("HOLD:",p.stdout)

    def test_strict_manifest_not_executable(self):
        d=fixture(); d["capabilities"][0]["command"]=MARKER
        duplicate=fixture(); duplicate["capabilities"] *= 2
        for raw in (d, duplicate, '{"schema_version":1,"schema_version":2}',
                    '{"schema_version":Infinity}', "[]", "{" ,"x"*262145):
            p=self.doctor(raw)
            self.assertEqual(p.returncode, 2)
            self.assertIn("UNKNOWN:",p.stdout)

    def test_path_requires_explicit_safe_selection(self):
        d=fixture()
        for args in (["--target","/"], ["--capability","example-skill"], ["--target",MARKER,"--capability","example-skill"], ["--bad",MARKER]):
            p=self.doctor(d,args)
            self.assertEqual(p.returncode,2)
            self.assertIn("UNKNOWN:",p.stdout)

    def test_manifest_digest_and_paths_are_validated_even_without_target(self):
        for path in ("../secret","/absolute","a/../secret","a//b","C:/abc","a\\b", ".git/config", "keys/.env", "auth.json", "ssh/id_rsa"):
            p=self.doctor(fixture([{"path":path,"sha256":"b"*64}]))
            self.assertEqual(p.returncode,2)
        entries=[{"path":"README.md","sha256":"b"*64}]
        d=fixture(entries); d["capabilities"][0]["sha256"]="0"*64
        self.assertEqual(self.doctor(d).returncode,2)
        self.assertEqual(self.doctor(fixture(entries+entries)).returncode,2)

    def test_target_hashes_only_explicit_files_and_refuses_mismatch_symlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp).resolve()
            data=b"public example"
            p=target/"README.md"; p.write_bytes(data)
            (target/MARKER).write_text("not in manifest")
            d=fixture([{"path":"README.md","sha256":hashlib.sha256(data).hexdigest()}])
            args=["--capability","example-skill","--target",str(target)]
            result=self.doctor(d,args)
            secure_available = (os.name == "posix" and hasattr(os, "O_NOFOLLOW") and hasattr(os, "O_DIRECTORY") and
                                os.open in os.supports_dir_fd and os.stat in os.supports_dir_fd and
                                os.stat in os.supports_follow_symlinks)
            if not secure_available:
                self.assertEqual(result.returncode,2)
                self.assertIn("UNKNOWN:",result.stdout)
                self.assertIn("secure file verification unavailable",result.stdout)
                return
            self.assertEqual(result.returncode,0)
            self.assertIn("listed file hashes match",result.stdout)
            p.write_bytes(b"changed"); result=self.doctor(d,args)
            self.assertEqual(result.returncode, 10)
            self.assertIn("HOLD:",result.stdout)
            p.unlink(); p.symlink_to(target/MARKER)
            self.assertEqual(self.doctor(d,args).returncode,2)
            p.unlink()
            self.assertEqual(self.doctor(d,args).returncode,2)
            os.link(target/MARKER,p)
            self.assertEqual(self.doctor(d,args).returncode,2)
