"""Startup scopes are original, local, advisory and discoverable."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "plugins/agent-roundtable/skills/roundtable/scripts"
def load(name, file):
    spec = importlib.util.spec_from_file_location(name, file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

ROLES = {
    "startup": ["startup_executive_strategist", "business_development_lead", "business_model_validation_reviewer",
                "business_plan_writer", "proposal_writer", "feasibility_study_analyst", "pitch_deck_writer",
                "fundraising_readiness_reviewer", "business_performance_okr_reviewer",
                "business_process_improvement_reviewer", "customer_support_operations_reviewer",
                "people_talent_operations_readiness"],
    "marketing": ["market_sizing_analyst", "go_to_market_strategist", "sales_pipeline_reviewer",
                  "commercial_negotiation_preparation"],
    "product": ["customer_problem_validation_reviewer", "product_monetization_experiment_reviewer",
                "product_ecosystem_strategist"],
    "legal": ["corporate_governance_readiness", "corporate_contract_readiness",
              "intellectual_property_readiness", "regulatory_market_entry_readiness",
              "employment_compliance_readiness"],
    "accounting": ["bookkeeping_close_reviewer", "tax_reporting_readiness", "payroll_accounting_readiness",
                   "receivables_payables_reviewer"],
}
class StartupTeam(unittest.TestCase):
    def test_scoped_roles_and_groups(self):
        ui = load("new_roster_ui", SCRIPTS / "roster-ui.py")
        roster = load("new_roster", SCRIPTS / "roster.py")
        catalog = roster.catalog_roles()
        installer = load("new_installer", ROOT / "install.py")
        inventory = installer.inventory()
        names = {f"roundtable_{name}" for group in ROLES.values() for name in group}
        self.assertEqual(len(names), 28)
        self.assertTrue(names <= set(catalog), names - set(catalog))
        self.assertEqual(len(catalog), 250)
        for group, roles in ROLES.items():
            for role in roles:
                rid = "roundtable_" + role
                p = ROOT / "roles" / (rid + ".toml")
                data = tomllib.loads(p.read_text())
                self.assertEqual(data["name"], rid)
                self.assertEqual(data["sandbox_mode"], "read-only")
                self.assertEqual(ui.team(rid), group)
                self.assertEqual(inventory[f".codex/agents/{rid}.toml"], p)
                for phrase in ("Do not change files", "authorized evidence", "qualified human", "unknown", "dissent"):
                    self.assertIn(phrase, data["developer_instructions"])
        self.assertEqual(roster.plan()["planned_initial_calls"], 250)

    @unittest.skipUnless(shutil.which("node"), "Node required for JS preset verification")
    def test_focused_startup_accounting_and_legal_presets(self):
        ui = load("startup_ui", SCRIPTS / "roster-ui.py")
        names = [name for name, _ in ui.catalog()]
        script = ui.JS + "\nconst all=" + json.dumps(names) + ";process.stdout.write(JSON.stringify(['startup','legal','accounting'].map(k=>presetRoles(all,k))));"
        result = subprocess.run(["node", "-"], input=script, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        startup, legal, accounting = json.loads(result.stdout)
        self.assertEqual(len(startup), len(set(startup)))
        self.assertLessEqual(len(startup), 16)
        self.assertIn("roundtable_feasibility_study_analyst", startup)
        self.assertIn("roundtable_business_plan_writer", startup)
        self.assertIn("roundtable_financial_planning_analyst", startup)
        self.assertIn("roundtable_product_manager", startup)
        self.assertIn("roundtable_go_to_market_strategist", startup)
        self.assertIn("roundtable_corporate_governance_readiness", legal)
        self.assertIn("roundtable_bookkeeping_close_reviewer", accounting)
        self.assertIn("roundtable_business_controls_accounting_readiness", accounting)
        for lang in ui.LANGUAGES:
            html = ui.render(lang=lang)
            for preset in ("startup", "legal", "accounting"):
                self.assertIn(f'value="{preset}"', html)
