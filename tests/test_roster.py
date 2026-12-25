import importlib.util
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "plugins/agent-roundtable/skills/roundtable/scripts/roster.py"
SPEC = importlib.util.spec_from_file_location("roster", SCRIPT)
roster = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(roster)


class RosterTests(unittest.TestCase):
    def setUp(self):
        self.roles = roster.catalog_roles()
        self.a, self.b, self.c = self.roles[:3]

    def test_all_default(self):
        result = roster.plan()
        self.assertEqual(len(result["roster"]), 250)
        self.assertEqual(result["planned_initial_calls"], 250)
        self.assertEqual(result["counts"]["enabled"], 250)
        self.assertTrue(all(x["enabled"] and x["state"] == "planned" for x in result["roster"]))
        self.assertEqual(result["availability"], "unknown")
        self.assertEqual(result["status"], "planned")

    def test_toggle(self):
        result = roster.plan({"disable": [self.a]})
        self.assertEqual(result["counts"]["disabled"], 1)
        self.assertEqual(result["planned_initial_calls"], len(self.roles)-1)
        self.assertFalse(result["roster"][0]["enabled"])

    def test_manual(self):
        r = roster.plan({"mode": "manual", "only": [self.b], "enable": [self.a]})
        self.assertEqual(r["planned_order"], [self.b, self.a])
        self.assertEqual(r["counts"]["disabled"], len(self.roles)-2)

    def test_smart_budget(self):
        r = roster.plan({"mode": "smart", "shortlist": [self.c, self.a, self.b],
                         "max_participants": 1})
        self.assertEqual(r["planned_order"], [self.c])
        self.assertEqual(r["counts"]["not_applicable"], len(self.roles)-3)
        self.assertEqual(r["counts"]["budget_deferred"], 2)

    def test_availability(self):
        r = roster.plan({"available": [self.b], "disable": [self.a]})
        self.assertEqual(r["availability"], "supplied")
        self.assertEqual(r["planned_order"], [self.b])
        self.assertEqual(r["counts"]["unavailable"], len(self.roles)-2)
        self.assertEqual(r["budget"]["max_challenge_calls"], 1)

    def test_caps_zero(self):
        r = roster.plan({"max_participants": 0, "challenge_rounds": 0})
        self.assertEqual(r["counts"]["budget_deferred"], 250)
        self.assertEqual(r["budget"]["max_specialist_calls"], 0)

    def test_invalid(self):
        for p in ({"mode": "smart"}, {"mode": "manual"}, {"only": [self.a]},
                  {"disable": ["sk-secret"]}, {"available": [self.a, self.a]},
                  {"max_participants": True}, {"enable": [self.a], "disable": [self.a]},
                  {"private_key": "do-not-echo"}):
            with self.subTest(p=p), self.assertRaises(roster.PolicyError) as err:
                roster.plan(p)
            self.assertNotIn("do-not-echo", str(err.exception))

    def test_local_output_private_no_overwrite_and_toggle(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)/"plan.json"
            policy = Path(td)/"policy.json"
            policy.write_text(json.dumps({"disable": [self.a]}))
            run = [sys.executable, str(SCRIPT), "--policy", str(policy), "--enable", self.a,
                   "--max-participants", "1", "--output", str(out)]
            self.assertEqual(subprocess.run(run, capture_output=True).returncode, 0)
            self.assertEqual(json.loads(out.read_text())["planned_order"], [self.a])
            if os.name == "posix":
                self.assertEqual(stat.S_IMODE(out.stat().st_mode), 0o600)
            original = out.read_bytes()
            self.assertEqual(subprocess.run(run, capture_output=True).returncode, 2)
            self.assertEqual(out.read_bytes(), original)
            run = subprocess.run([sys.executable, str(SCRIPT), "--disable", "SECRET-123"], capture_output=True)
            self.assertEqual(run.returncode, 2)
            self.assertNotIn(b"SECRET-123", run.stderr)

    def test_installed_layout(self):
        with tempfile.TemporaryDirectory() as td:
            installed = Path(td)/".agents/skills/roundtable"
            shutil.copytree(SCRIPT.parents[1], installed)
            run = subprocess.run([sys.executable, str(installed/"scripts/roster.py"), "--only", self.a],
                                 capture_output=True, check=True)
            self.assertEqual(json.loads(run.stdout)["planned_order"], [self.a])

    def test_policy_size_no_echo(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/"policy.json"
            p.write_text("X" * (roster.MAX_POLICY_BYTES + 1))
            self.assertRaises(roster.PolicyError, roster.read_policy, p)
            p.write_text('{"mode":"all","mode":"smart"}')
            self.assertRaises(roster.PolicyError, roster.read_policy, p)

if __name__ == "__main__":
    unittest.main()
