import datetime
import json
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "checks/security_evidence.py"
SCOPE = "a" * 64
MARKER = "SYNTHETIC_SECRET_DO_NOT_ECHO"


def fixture():
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    row = {"tool": "synthetic-scanner", "tool_version": "1.2.3",
           "scope_sha256": SCOPE, "scan_date": today, "status": "pass"}
    checks = {name: dict(row) for name in ("secrets", "dependencies", "source", "configuration")}
    checks["dependencies"]["advisory_date"] = today
    return {"schema_version": 1, "scope_sha256": SCOPE, "checks": checks}


class SecurityEvidenceTests(unittest.TestCase):
    def run_gate(self, data):
        proc = subprocess.run([sys.executable, str(SCRIPT)],
                              input=data if isinstance(data, str) else json.dumps(data),
                              text=True, capture_output=True)
        self.assertEqual(proc.stderr, "")
        self.assertNotIn(MARKER, proc.stdout)
        return proc

    def test_current_matching_evidence(self):
        result = self.run_gate(fixture())
        self.assertEqual(result.returncode, 0)
        self.assertTrue(result.stdout.startswith("PASS:"))
        self.assertIn("not verification or approval", result.stdout)

    def test_unknown_missing_stale_future_and_mismatched_scope(self):
        stale = (datetime.datetime.now(datetime.timezone.utc).date() - datetime.timedelta(days=8)).isoformat()
        future = (datetime.datetime.now(datetime.timezone.utc).date() + datetime.timedelta(days=1)).isoformat()
        for modify in (
            lambda x: x["checks"].pop("secrets"),
            lambda x: x["checks"]["source"].update(status="unknown"),
            lambda x: x["checks"]["source"].update(scan_date=stale),
            lambda x: x["checks"]["source"].update(scan_date=future),
            lambda x: x["checks"]["source"].update(scope_sha256="b" * 64),
            lambda x: x["checks"]["dependencies"].pop("advisory_date"),
            lambda x: x["checks"]["dependencies"].update(advisory_date=stale),
            lambda x: x["checks"]["source"].update(tool_version="unknown"),
        ):
            doc = fixture(); modify(doc)
            with self.subTest(doc=doc):
                p = self.run_gate(doc)
                self.assertEqual(p.returncode, 2)
                self.assertTrue(p.stdout.startswith("UNKNOWN:"))

    def test_confirmed_hold_precedes_incomplete(self):
        d = fixture()
        d["checks"]["source"]["status"] = "hold"
        d["checks"].pop("configuration")
        p = self.run_gate(d)
        self.assertEqual(p.returncode, 10)
        self.assertTrue(p.stdout.startswith("HOLD:"))

    def test_strict_bounded_json_and_no_echo(self):
        extra = fixture(); extra["checks"]["source"]["unexpected"] = MARKER
        for raw in (extra, "[]", "{", '{"schema_version":NaN}',
                    '{"schema_version":1,"schema_version":1}',
                    '{"checks":{"a":{"tool":"x","tool":"y"}}}',
                    "x" * 262145):
            with self.subTest(raw=type(raw).__name__):
                p = self.run_gate(raw)
                self.assertEqual(p.returncode, 2)
                self.assertTrue(p.stdout.startswith("UNKNOWN:"))
