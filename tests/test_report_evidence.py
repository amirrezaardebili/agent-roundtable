import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
import importlib.util

ROOT=pathlib.Path(__file__).resolve().parents[1]
CHECK=ROOT/"checks"/"report_evidence.py"
VIEW=ROOT/"plugins/agent-roundtable/skills/roundtable/scripts/render-report.py"

def sample():
    role={"role":"A","enabled":True,"state":"received"}
    row={"role":"A","stage":"independent","status":"ok","text":"fictional","usage":{"input_tokens":10,"output_tokens":5,"total_tokens":15}}
    return {"status":"complete","mode":"analysis","roster":[role],"records":[row],"planned_calls":1,"attempted_calls":1,"token_usage":{"overall":{f"{key}_tokens":{"known_calls":1,"known_subtotal":n,"all_attempted_total":n} for key,n in (("input",10),("output",5),("total",15))}},"verdict":"fictional"}

class ReportEvidence(unittest.TestCase):
    def run_check(self,data):
        raw=data if isinstance(data,str) else json.dumps(data)
        p=subprocess.run([sys.executable,str(CHECK)],input=raw,text=True,capture_output=True,timeout=10)
        return p.returncode,p.stdout

    def test_complete_consistent(self):
        self.assertEqual(self.run_check(sample()),(0,"PASS: internally consistent supplied evidence; not verification or approval.\n"))

    def test_duplicate_key_rejected_checker_and_renderer(self):
        raw='{"records":[],"records":[],"note":"secret-fixture-marker"}'
        code,out=self.run_check(raw)
        self.assertEqual(code,2)
        self.assertNotIn("secret-fixture-marker",out)
        spec=importlib.util.spec_from_file_location("renderer",VIEW)
        m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"report.json";p.write_text(raw)
            with self.assertRaises(ValueError):m.load_report(p)

    def test_inconsistent_coverage(self):
        for mutation in ("disabled","attempts","duplicate","missing"):
            with self.subTest(mutation=mutation):
                r=sample()
                if mutation=="disabled":r["roster"][0]["enabled"]=False;r["roster"][0]["state"]="disabled"
                if mutation=="attempts":r["attempted_calls"]=2
                if mutation=="duplicate":r["records"]*=2;r["planned_calls"]=2;r["attempted_calls"]=2
                if mutation=="missing": r["roster"].append({"role":"B","enabled":True,"state":"selected"})
                self.assertEqual(self.run_check(r)[0],10)

    def test_usage_arithmetic_and_missing(self):
        r=sample();r["token_usage"]["overall"]["total_tokens"]["known_subtotal"]=99
        self.assertEqual(self.run_check(r)[0],10)
        r=sample();r["records"][0]["usage"]["total_tokens"]=-1
        self.assertEqual(self.run_check(r)[0],2)
        r=sample();r.pop("token_usage");r["records"][0].pop("usage")
        code,out=self.run_check(r);self.assertEqual(code,2);self.assertIn("UNKNOWN",out)

    def test_unknown_fields_and_nonfinite(self):
        r=sample();r["secret"]="private-marker"
        code,out=self.run_check(r);self.assertEqual(code,2);self.assertNotIn("private-marker",out)
        self.assertEqual(self.run_check('{"records":[],"attempted_calls":NaN}')[0],2)

    def test_complete_dissent_and_usage_consistency(self):
        for mutation in ("state","usage_status","aggregate_status","provider_total","missing_verdict","moderator_only","status_counts","empty_group","derived_total","null_source","extra_planned"):
            with self.subTest(mutation=mutation):
                r=sample();u=r["records"][0]["usage"];agg=r["token_usage"]["overall"]
                if mutation=="state":r["roster"][0]["state"]="failed"
                elif mutation=="usage_status":u["status"]="unknown"
                elif mutation=="aggregate_status":agg["status"]="unknown"
                elif mutation=="provider_total":u.update(total_source="provider",reported_total_tokens=200)
                elif mutation=="missing_verdict":del r["verdict"]
                elif mutation=="moderator_only":r["records"][0]["stage"]="moderator"
                elif mutation=="status_counts":agg.update(calls_with_complete_usage=1,calls_with_partial_usage=1)
                elif mutation=="empty_group":r["token_usage"]["by_role"]={"A":{}}
                elif mutation=="derived_total":u.update(total_source="provider",reported_total_tokens=15,derived_total_tokens=200)
                elif mutation=="null_source":u.update(total_source=None)
                elif mutation=="extra_planned":r["planned_calls"]=2
                self.assertIn(self.run_check(r)[0],(2,10))
    def test_api_group_evidence(self):
        from test_council import council,panel
        config=panel()
        answer=lambda *args:council.ProviderAnswer("fictional",council.extract_usage("openai",{"usage":{"input_tokens":10,"output_tokens":5,"total_tokens":15}}))
        r=council.deliberate(config,"fictional topic",answer,[])
        self.assertEqual(self.run_check(r)[0],0)
        del r["token_usage"]["by_provider"]
        self.assertEqual(self.run_check(r)[0],2)

    def test_actual_structured_blind_and_budget_evidence(self):
        from test_council import council,panel
        config=panel()
        config.update(structured_evidence=True,blind_peer_review=True)
        fixture={"facts":[{"claim":"A","source":"Fixture"}],"inferences":[],"assumptions":[],"unknowns":[],
                 "acceptance_tests":["Test A"],"recommendation":"Option A","counterpoints":["Option B"],"open_objections":[]}
        def answer(text):
            return lambda *args:council.ProviderAnswer(text,council.extract_usage("openai",{"usage":{"input_tokens":10,"output_tokens":5,"total_tokens":15}}))
        for text,state in (("I agree.","HOLD"),(json.dumps(fixture),"REVIEW_REQUIRED"),(json.dumps({**fixture,"open_objections":["Open test"]}),"HOLD")):
            r=council.deliberate(config,"fixture",answer(text),[])
            self.assertEqual(r["decision_readiness"]["status"],state)
            self.assertEqual(self.run_check(r)[0],0)
            r["decision_readiness"]["open_objections"].append({"role":"forged","stage":"moderator","text":"Fake"})
            self.assertEqual(self.run_check(r)[0],10)
        config["max_reported_tokens"]=15
        r=council.deliberate(config,"fixture",answer(json.dumps(fixture)),[])
        self.assertEqual(self.run_check(r)[0],2)
        r["reported_token_ceiling_state"]="below"
        self.assertEqual(self.run_check(r)[0],10)
        r=council.deliberate(config,"fixture",lambda *args:"I agree.",[])
        self.assertEqual(r["reported_token_ceiling_state"],"unknown")
        self.assertEqual(self.run_check(r)[0],2)
        r["decision_readiness"]["status"]="PASS"
        self.assertEqual(self.run_check(r)[0],2)
        r=council.deliberate(config,"fixture",lambda *args:"I agree.",[])
        r["decision_readiness"]["gaps"][0]["reason"]="not_a_reason"
        self.assertEqual(self.run_check(r)[0],2)

    def test_partial_fixture_not_complete(self):
        path=ROOT/"examples"/"visual-report.example.json"
        code,out=self.run_check(path.read_text());self.assertEqual(code,2);self.assertIn("UNKNOWN",out)

if __name__=="__main__":unittest.main()
