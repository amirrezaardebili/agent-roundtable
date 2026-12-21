"""Venture review tests use fictional evidence; no provider or actual financial actions."""
import copy
import json
import pathlib
import subprocess
import sys
import unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
SKILL=ROOT/"plugins/agent-roundtable/skills/venture-readiness"
SCRIPT=SKILL/"scripts/check-review.py"
EXAMPLE=SKILL/"example.json"
NAMES=["venture_business_model_architect","financial_planning_analyst","unit_economics_analyst","cash_runway_planner","budget_resource_planner","revenue_operations_analyst","procurement_vendor_evaluator","investment_case_reviewer","portfolio_prioritization_advisor","organization_workforce_planner","operating_model_architect","business_risk_continuity_reviewer","launch_readiness_coordinator","business_controls_accounting_readiness"]

class VentureReadiness(unittest.TestCase):
    def fixture(self):
        return json.loads(EXAMPLE.read_text(encoding="utf-8"))
    def check(self,doc):
        p=subprocess.run([sys.executable,str(SCRIPT)],input=doc if isinstance(doc,str) else json.dumps(doc),text=True,capture_output=True,timeout=10)
        self.assertEqual(p.stderr,"")
        return p.returncode,p.stdout
    def test_complete_fictional_review(self):
        code,out=self.check(self.fixture());self.assertEqual(code,0);self.assertIn("PASS:",out);self.assertIn("not verification or approval",out)
    def test_conflicts_fail_closed(self):
        for mutation in ("contribution","cash","runway","allocation","gap","overspend","negative_cash"):
            with self.subTest(mutation=mutation):
                d=self.fixture();s=d["scenarios"]["base"]
                if mutation=="contribution":s["contribution_minor"]+=1
                elif mutation=="cash":s["closing_cash_minor"]+=1
                elif mutation=="runway":s["runway_months_floor"]+=1
                elif mutation=="allocation":d["budget"]["allocated_minor"]+=1
                elif mutation=="gap":d["staffing"]["gap_fte_tenths"]+=1
                elif mutation=="overspend":d["budget"]["limit_minor"]=1
                elif mutation=="negative_cash":s.update(cash_out_minor=2000000,net_cash_flow_minor=s["cash_in_minor"]-2000000,closing_cash_minor=s["opening_cash_minor"]+s["cash_in_minor"]-2000000,runway_months_floor=0)
                self.assertEqual(self.check(d)[0],10)
    def test_known_deficits_hold_even_if_derived_claim_is_missing(self):
        for mutation in ("missing_gap","missing_allocation","missing_cash_totals","zero_runway"):
            with self.subTest(mutation=mutation):
                d=self.fixture();s=d["scenarios"]["base"]
                if mutation=="missing_gap":d["staffing"].update(required_fte_tenths=50,available_fte_tenths=0,gap_fte_tenths=None)
                elif mutation=="missing_allocation":d["budget"].update(limit_minor=1,allocated_minor=None)
                elif mutation=="missing_cash_totals":s.update(cash_out_minor=2000000,net_cash_flow_minor=None,closing_cash_minor=None,runway_months_floor=None)
                elif mutation=="zero_runway":s.update(cash_out_minor=1099999,net_cash_flow_minor=-999999,closing_cash_minor=1,runway_months_floor=0)
                self.assertEqual(self.check(d)[0],10)
    def test_missing_assumption_reference_is_unknown(self):
        d=self.fixture();d["assumptions"][0].pop("source_ref",None)
        self.assertEqual(self.check(d)[0],2)
    def test_missing_unknown_not_zero(self):
        for mutation in ("scenario","currency","source","cash","milestone","staffing","check"):
            d=self.fixture()
            if mutation=="scenario":del d["scenarios"]["downside"]
            elif mutation=="currency":d["currency"]=None
            elif mutation=="source":d["assumptions"][0]["source"]=None
            elif mutation=="cash":d["scenarios"]["base"]["opening_cash_minor"]=None
            elif mutation=="milestone":d["milestones"]["60"]["target"]=None
            elif mutation=="staffing":d["staffing"]["available_fte_tenths"]=None
            elif mutation=="check":d["checks"]["customer_problem"]["status"]="unknown"
            self.assertEqual(self.check(d)[0],2)
    def test_malformed_oversized_and_no_echo(self):
        for raw in ('{"schema_version":1,"schema_version":2}', '{"schema_version":NaN}', "x"*262145):
            self.assertEqual(self.check(raw)[0],2)
        d=self.fixture();d["extra"]="SYNTHETIC_DO_NOT_ECHO"
        code,out=self.check(d);self.assertEqual(code,2);self.assertNotIn("SYNTHETIC_DO_NOT_ECHO",out)
    def test_roles_registered_and_safe(self):
        import tomllib
        catalog=(ROOT/"plugins/agent-roundtable/skills/roundtable/references/roles.md").read_text(encoding="utf-8")
        for name in NAMES:
            full="roundtable_"+name
            data=tomllib.loads((ROOT/"roles"/(full+".toml")).read_text(encoding="utf-8"))
            self.assertEqual(data["name"],full);self.assertEqual(data["sandbox_mode"],"read-only")
            self.assertIn("Do not change files",data["developer_instructions"]);self.assertIn("no financial transactions",data["developer_instructions"].lower())
            self.assertIn(full,catalog)
