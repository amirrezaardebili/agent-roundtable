from pathlib import Path
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "plugins/agent-roundtable/skills"
CORE = ("baseline diff", "behavior contracts", "unrelated", "rollback", "hold")

class IntegrityContractTests(unittest.TestCase):
    def test_all_relevant_gates_carry_integrity_contract(self):
        for path in (ROOT/"project/ROUND_TABLE_RULES.md", SKILLS/"roundtable/SKILL.md",
                     SKILLS/"engineering-gate/SKILL.md", SKILLS/"change-readiness/SKILL.md"):
            with self.subTest(path=path.name, parent=path.parent.name):
                text = path.read_text().lower()
                for term in CORE:
                    self.assertIn(term, text)

    def test_relevant_roles_preserve_integrity_and_readonly(self):
        for name in ("log_analyst", "code_reviewer", "regression_tester"):
            role = tomllib.loads((ROOT/"roles"/f"roundtable_{name}.toml").read_text())
            self.assertEqual(role["sandbox_mode"], "read-only")
            for term in ("baseline diff", "behavior contracts", "unrelated", "hold"):
                with self.subTest(role=name, term=term):
                    self.assertIn(term, role["developer_instructions"].lower())

if __name__ == "__main__":
    unittest.main()
