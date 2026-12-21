import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "plugins/agent-roundtable/skills/change-readiness"
SCRIPT = SKILL / "scripts/check-review.py"
SPEC = importlib.util.spec_from_file_location("change_readiness", SCRIPT)
CHECKER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECKER)


class ChangeReadinessTests(unittest.TestCase):
    def fixture(self):
        return json.loads((SKILL / "example.json").read_text())

    def test_complete_is_not_approval(self):
        code, message = CHECKER.evaluate(self.fixture())
        self.assertEqual(code, 0)
        self.assertIn("not verification or approval", message)

    def test_missing_and_unknown_are_incomplete(self):
        for modify in (
            lambda d: d["checks"].pop("scope"),
            lambda d: d["checks"]["scope"].update(status="unknown"),
            lambda d: d["checks"]["scope"].update(evidence="  "),
        ):
            with self.subTest(modify=modify):
                doc = self.fixture()
                modify(doc)
                self.assertEqual(CHECKER.evaluate(doc)[0], 2)

    def test_hold_has_precedence_over_incomplete(self):
        doc = self.fixture()
        doc["checks"]["scope"]["status"] = "hold"
        doc["checks"].pop("independent_review")
        code, message = CHECKER.evaluate(doc)
        self.assertEqual(code, 10)
        self.assertIn("scope", message)
        self.assertIn("independent_review", message)
        doc["checks"]["scope"]["evidence"] = ""
        self.assertEqual(CHECKER.evaluate(doc)[0], 10)

    def test_only_optional_checks_may_be_not_applicable(self):
        doc = self.fixture()
        doc["checks"]["ux_accessibility"]["status"] = "not_applicable"
        self.assertEqual(CHECKER.evaluate(doc)[0], 0)
        doc["checks"]["scope"]["status"] = "not_applicable"
        self.assertEqual(CHECKER.evaluate(doc)[0], 2)

    def test_unknown_fields_and_sensitive_values_never_echo(self):
        sensitive = "synthetic_github_token_123456"
        doc = self.fixture()
        doc["checks"]["scope"]["evidence"] = sensitive
        doc["checks"][sensitive] = {"status": "hold", "evidence": sensitive}
        result = subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(doc),
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn(sensitive, result.stdout + result.stderr)

    def test_malformed_and_oversized_input(self):
        for raw in ("{", "x" * 262145, "[]", '{"checks": {}, "checks": {}}'):
            result = subprocess.run([sys.executable, str(SCRIPT)], input=raw,
                                    text=True, capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stderr, "")
