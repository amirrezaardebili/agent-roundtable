"""Developer product copy evidence, fictional only."""
import json
import pathlib
import subprocess
import sys
import unittest
import tomllib
ROOT=pathlib.Path(__file__).resolve().parents[1]
SKILL=ROOT/"plugins/agent-roundtable/skills/product-copy-gate"
NAMES=["product_copy_lead","action_consequence_microcopy_specialist","error_recovery_copy_specialist","onboarding_state_copy_specialist","conversion_copy_reviewer","consent_pricing_copy_reviewer","localized_ux_copy_reviewer","accessible_plain_language_reviewer","feature_discovery_specialist","feature_acceptance_experiment_reviewer"]

class ProductCopyGate(unittest.TestCase):
    def fixture(self):return json.loads((SKILL/"example.json").read_text(encoding="utf-8"))
    def check(self,doc):
        p=subprocess.run([sys.executable,str(SKILL/"scripts/check-review.py")],input=doc if isinstance(doc,str) else json.dumps(doc),capture_output=True,text=True,timeout=10)
        self.assertEqual(p.stderr,"");return p.returncode,p.stdout
    def test_fictional_complete(self):
        code,out=self.check(self.fixture())
        self.assertEqual(code,0);self.assertIn("not verification or approval",out)
    def test_missing_action_consequence_recovery_and_locale(self):
        for changes in ("action","consequence","recovery","uncertain","locale","feature","placeholder"):
            with self.subTest(changes=changes):
                d=self.fixture()
                if changes=="action":d["states"]["action"]["action"]=None
                elif changes=="consequence":d["states"]["confirmation"]["consequence"]=None
                elif changes=="recovery":d["states"]["error"]["recovery"]=None
                elif changes=="uncertain":d["states"]["uncertain"]["status"]="unknown"
                elif changes=="locale":d["locales"]["fa"]["direction_checked"]=None
                elif changes=="feature":d["feature"]["acceptance"]=None
                elif changes=="placeholder":d["locales"]["ar"]["placeholder_parity"]=None
                self.assertEqual(self.check(d)[0],2)
    def test_known_blocks_precede_missing(self):
        for changes in ("dark","truth","claim","rtl","placeholder","consent"):
            d=self.fixture();d["feature"]["metric"]=None
            if changes=="dark":d["checks"]["no_dark_patterns"]["status"]="hold"
            elif changes=="truth":d["checks"]["state_truth"]["status"]="hold"
            elif changes=="claim":d["checks"]["claim_evidence"]["status"]="hold"
            elif changes=="rtl":d["locales"]["fa"]["direction_checked"]=False
            elif changes=="placeholder":d["locales"]["fa"]["placeholder_parity"]=False
            elif changes=="consent":d["states"]["consent_pricing"]["status"]="hold"
            self.assertEqual(self.check(d)[0],10)
    def test_not_applicable_explicit_and_strict(self):
        d=self.fixture();d["states"]["consent_pricing"]={"status":"not_applicable","evidence":"Fictional tool has no consent or payment surface.","copy":None,"action":None,"consequence":None,"recovery":None}
        self.assertEqual(self.check(d)[0],0)
        d["states"]["action"]["status"]="not_applicable";self.assertEqual(self.check(d)[0],2)
        d=self.fixture();d["states"]["consent_pricing"]["status"]="not_applicable"
        self.assertEqual(self.check(d)[0],2)
    def test_invisible_only_evidence_never_passes(self):
        for field,value in (("action","\u200b"),("recovery","\x00"),("claim","\u200e"),("consent","\u200c")):
            with self.subTest(field=field):
                d=self.fixture()
                if field=="action":d["states"]["action"]["action"]=value
                elif field=="recovery":d["states"]["error"]["recovery"]=value
                elif field=="claim":d["checks"]["claim_evidence"]["evidence"]=value
                else:d["states"]["consent_pricing"]["consequence"]=value
                self.assertEqual(self.check(d)[0],2)
        d=self.fixture();d["states"]["action"]["action"]="بررسی\u200cکنید"
        self.assertEqual(self.check(d)[0],0)
    def test_invalid_no_echo(self):
        for raw in ('{"schema_version":1,"schema_version":2}','{"schema_version":NaN}','x'*262145):
            self.assertEqual(self.check(raw)[0],2)
        d=self.fixture();d["private"]="SYNTHETIC_DO_NOT_ECHO"
        code,out=self.check(d);self.assertEqual(code,2);self.assertNotIn("SYNTHETIC_DO_NOT_ECHO",out)
    def test_roles_safe_and_registered(self):
        catalog=(ROOT/"plugins/agent-roundtable/skills/roundtable/references/roles.md").read_text(encoding="utf-8")
        for name in NAMES:
            full="roundtable_"+name
            role=tomllib.loads((ROOT/"roles"/(full+".toml")).read_text(encoding="utf-8"))
            self.assertEqual(role["sandbox_mode"],"read-only")
            self.assertIn("Do not change files",role["developer_instructions"])
            self.assertIn("no auto-publish",role["developer_instructions"].lower())
            self.assertIn(full,catalog)
