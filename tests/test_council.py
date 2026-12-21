import sys, pathlib, unittest, json, subprocess
from unittest.mock import patch, MagicMock
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"plugins/agent-roundtable/skills/multi-model-council/scripts"))
import council
def panel():
    return council.validate_config({"participants":[{"role":"Builder","provider":"openai","model":"model-a"},{"role":"Critic","provider":"anthropic","model":"model-b"}],"moderator":{"role":"Chair","provider":"gemini","model":"model-c"},"mode":"debate","rounds":1,"max_calls":5,"max_output_tokens":256})
class CouncilTests(unittest.TestCase):
    def test_validate_refuses_urls_and_key_fields(self):
        for bad in [{"url":"https://example.invalid"},{"api_key":"fake"},{"key_env":"PATH"}]:
            c={"participants":[{"role":"x","provider":"openai","model":"a",**bad},{"role":"y","provider":"gemini","model":"b"}],"moderator":{"role":"z","provider":"anthropic","model":"c"}}
            with self.assertRaises(ValueError): council.validate_config(c)
    def test_disabled_roles_and_targeted_challenges(self):
        raw={"participants":[
            {"role":"Builder","provider":"openai","model":"a"},
            {"role":"Critic","provider":"anthropic","model":"b"},
            {"role":"Disabled","provider":"xai","model":"c","enabled":False}],
            "moderator":{"role":"Chair","provider":"gemini","model":"d"},
            "challenge_roles":["Critic"],"rounds":1,"max_calls":4}
        cfg=council.validate_config(raw)
        self.assertEqual(cfg["planned_calls"],4)
        self.assertEqual(cfg["max_output_tokens"],512)
        calls=[]
        result=council.deliberate(cfg,"synthetic",lambda role,*args: calls.append(role["role"]) or "Opinion",[])
        self.assertEqual(calls,["Builder","Critic","Critic","Chair"])
        disabled=next(x for x in result["roster"] if x["role"]=="Disabled")
        self.assertFalse(disabled["enabled"])
        self.assertEqual(disabled["state"],"disabled")
        self.assertIn("Disabled",council.render_markdown(cfg,result))
        self.assertEqual(result["status"],"complete")
    def test_cannot_challenge_disabled_or_unknown_role(self):
        raw={"participants":[{"role":"First","provider":"openai","model":"a"},{"role":"Second","provider":"anthropic","model":"b"},{"role":"Off","provider":"xai","model":"c","enabled":False}],"moderator":{"role":"Chair","provider":"gemini","model":"d"}}
        for role in ["Off","Unknown"]:
            with self.assertRaises(ValueError): council.validate_config({**raw,"challenge_roles":[role]})
        raw["participants"][2]["enabled"]="false"
        with self.assertRaises(ValueError): council.validate_config(raw)
    def test_budget_preflight(self):
        c={"participants":[{"role":"x","provider":"openai","model":"a"},{"role":"y","provider":"gemini","model":"b"}],"moderator":{"role":"z","provider":"anthropic","model":"c"},"max_calls":2}
        with self.assertRaises(ValueError): council.validate_config(c)
    def test_fixed_endpoints_and_keys(self):
        cases=[("openai","api.openai.com","/v1/responses"),("anthropic","api.anthropic.com","/v1/messages"),("gemini","generativelanguage.googleapis.com","/v1beta/models/model-a:generateContent"),("xai","api.x.ai","/v1/responses"),("deepseek","api.deepseek.com","/chat/completions")]
        for provider,expected_host,expected_path in cases:
            host,path,headers,body=council.request_parts(provider,"model-a","fake-key","system","prompt",256)
            self.assertEqual((host,path),(expected_host,expected_path))
            self.assertNotIn("fake-key",json.dumps(body))
            self.assertIn("fake-key",json.dumps(headers))
        self.assertFalse(council.request_parts("openai","model-a","fake-key","s","p",256)[3]["store"])
    def test_response_extraction(self):
        fixtures={"openai":{"status":"completed","output":[{"type":"message","content":[{"type":"output_text","text":"answer"}]}]},"anthropic":{"stop_reason":"end_turn","content":[{"type":"text","text":"answer"}]},"gemini":{"candidates":[{"finishReason":"STOP","content":{"parts":[{"text":"answer"}]}}]},"xai":{"status":"completed","output":[{"type":"message","content":[{"type":"output_text","text":"answer"}]}]},"deepseek":{"choices":[{"finish_reason":"stop","message":{"content":"answer","reasoning_content":"ignored"}}]}}
        for provider,response in fixtures.items(): self.assertEqual(council.extract_text(provider,response),"answer")
    def test_sequential_debate_and_redaction(self):
        calls=[]
        def fake(role,system,prompt,limit):
            calls.append((role["role"],prompt))
            return "Answer "+role["role"]+" FAKESECRET"
        r=council.deliberate(panel(),"synthetic question",fake,["FAKESECRET"])
        self.assertEqual(len(calls),5)
        self.assertEqual(calls[0][1],calls[1][1])
        self.assertIn("Answer Builder",calls[2][1])
        self.assertIn("Answer Critic",calls[3][1])
        self.assertNotIn("FAKESECRET",json.dumps(r))
        self.assertNotIn("FAKESECRET",str(calls))
        self.assertEqual(r["status"],"complete")
    def test_core_quality_principles_for_every_turn(self):
        systems=[]
        def fake(role,system,prompt,limit):
            systems.append(system)
            return "Synthetic opinion"
        council.deliberate(panel(),"Synthetic architecture decision",fake,[])
        self.assertEqual(len(systems),5)
        for system in systems:
            self.assertIn("version-matched official evidence",system)
            self.assertIn("measured baseline",system)
            self.assertIn("performance budget",system)
            self.assertIn("security",system)
            self.assertIn("Do not claim a speedup",system)
    def test_challenge_round_uses_frozen_prior_evidence(self):
        challenge_prompts=[]
        def fake(role,system,prompt,limit):
            if "strongest opposing" in system:
                challenge_prompts.append(prompt)
                return "New challenge response from "+role["role"]
            return "Independent view from "+role["role"]
        council.deliberate(panel(),"Synthetic",fake,[])
        self.assertEqual(len(challenge_prompts),2)
        self.assertEqual(challenge_prompts[0],challenge_prompts[1])
        self.assertNotIn("New challenge response",challenge_prompts[1])
    def test_failure_is_not_fabricated(self):
        def fake(role,system,prompt,limit):
            if role["role"]=="Critic": raise council.ProviderError("unavailable")
            return "Answer"
        r=council.deliberate(panel(),"synthetic",fake,[])
        self.assertEqual(r["status"],"incomplete")
        self.assertIsNone(r["verdict"])
    def test_secret_input_denied_before_request(self):
        fake=MagicMock()
        with self.assertRaises(ValueError): council.deliberate(panel(),"synthetic FAKESECRET",fake,["FAKESECRET"])
        fake.assert_not_called()
    def test_redirect_is_not_followed(self):
        role=panel()["participants"][0]
        with patch.object(council.http.client,"HTTPSConnection") as connect:
            conn=connect.return_value
            response=conn.getresponse.return_value
            response.status=302
            with self.assertRaises(council.ProviderError): council.ask_provider(role,"s","p",256,{role["key_env"]:"fake-key"})
            connect.assert_called_once_with("api.openai.com",timeout=45)
            response.read.assert_not_called()
            conn.close.assert_called_once()
    def test_reject_partial_output(self):
        with self.assertRaises(council.ProviderError):
            council.extract_text("deepseek",{"choices":[{"finish_reason":"length","message":{"content":"partial"}}]})
    def test_dry_run_and_missing_consent(self):
        script=ROOT/"plugins/agent-roundtable/skills/multi-model-council/scripts/council.py"
        config=ROOT/"examples/panel.example.json"
        dry=subprocess.run([sys.executable,str(script),"--config",str(config)],capture_output=True,text=True)
        self.assertEqual(dry.returncode,0)
        self.assertIn("preview",dry.stdout)
        refused=subprocess.run([sys.executable,str(script),"--config",str(config),"--run"],input="synthetic",capture_output=True,text=True)
        self.assertNotEqual(refused.returncode,0)
        self.assertIn("confirm-public-input",refused.stderr)
