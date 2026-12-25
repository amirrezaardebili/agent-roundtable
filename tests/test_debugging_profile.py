import importlib.util
from pathlib import Path
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "plugins/agent-roundtable/skills/roundtable"
ROLE = "roundtable_log_analyst"

class DebuggingContractTests(unittest.TestCase):
    def test_stable_log_role_has_guarded_fix_handoff(self):
        role = tomllib.loads((ROOT/"roles"/(ROLE+".toml")).read_text(encoding="utf-8"))
        self.assertEqual(role["name"], ROLE)
        self.assertEqual(role["sandbox_mode"], "read-only")
        self.assertIn("bug", role["description"].lower())
        guidance = role["developer_instructions"].lower()
        for term in ("before any model input", "untrusted data", "root cause", "reproduce",
                     "separate explicit approval", "authorized development worktree",
                     "smallest fix", "pre-fix", "post-fix", "not run",
                     "do not change files", "production", "scope"):
            with self.subTest(term=term):
                self.assertIn(term, guidance)

    def test_native_roster_can_focus_without_expanding_calls(self):
        spec = importlib.util.spec_from_file_location("debug_roster", KIT/"scripts/roster.py")
        roster = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(roster)
        result = roster.plan({"mode":"manual","only":[ROLE,"roundtable_qa_lead"],"challenge_rounds":0})
        self.assertEqual(result["planned_order"], [ROLE,"roundtable_qa_lead"])
        self.assertEqual(result["planned_initial_calls"], 2)
        self.assertEqual(roster.plan()["counts"]["enabled"], 250)

    def test_routing_and_docs_explain_approval_and_missing_evidence(self):
        skill = (KIT/"SKILL.md").read_text(encoding="utf-8").lower()
        for term in (ROLE, "before any model input", "separate explicit approval", "pre-fix", "post-fix"):
            self.assertIn(term, skill)
        doc = (ROOT/"docs/debugging.md").read_text(encoding="utf-8").lower()
        for term in (ROLE, "hold", "not run", "pre-fix", "post-fix", "synthetic", "no raw logs"):
            self.assertIn(term, doc)

if __name__ == "__main__":
    unittest.main()
