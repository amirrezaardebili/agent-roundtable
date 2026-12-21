import json, pathlib, sys, unittest
from unittest.mock import patch
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"plugins/agent-roundtable/skills/multi-model-council/scripts"))
import council

def config():
    return council.validate_config({"participants":[{"role":"Engineer","provider":"openai","model":"a"},{"role":"Reviewer","provider":"anthropic","model":"b"}],"moderator":{"role":"Chair","provider":"gemini","model":"c"},"rounds":1})

class TokenUsageTests(unittest.TestCase):
    def test_five_provider_schemas_no_double_count(self):
        cases = [
            ("openai", {"usage":{"input_tokens":100,"output_tokens":30,"total_tokens":130,"input_tokens_details":{"cached_tokens":40},"output_tokens_details":{"reasoning_tokens":8}}}, (100,30,130), "provider"),
            ("xai", {"usage":{"input_tokens":100,"output_tokens":30,"total_tokens":130}}, (100,30,130), "provider"),
            ("xai", {"usage":{"prompt_tokens":32,"completion_tokens":9,"total_tokens":151,"prompt_tokens_details":{"cached_tokens":8},"completion_tokens_details":{"reasoning_tokens":110}}}, (32,119,151), "provider"),
            ("deepseek", {"usage":{"prompt_tokens":100,"completion_tokens":30,"total_tokens":130,"prompt_cache_hit_tokens":40,"prompt_cache_miss_tokens":60,"completion_tokens_details":{"reasoning_tokens":8}}}, (100,30,130), "provider"),
            ("anthropic", {"usage":{"input_tokens":60,"cache_creation_input_tokens":10,"cache_read_input_tokens":30,"output_tokens":30}}, (100,30,130), "derived"),
            ("gemini", {"usageMetadata":{"promptTokenCount":90,"cachedContentTokenCount":20,"toolUsePromptTokenCount":10,"candidatesTokenCount":22,"thoughtsTokenCount":8,"totalTokenCount":130}}, (100,30,130), "provider"),
        ]
        for provider, data, expected, source in cases:
            with self.subTest(provider=provider):
                u=council.extract_usage(provider,data)
                self.assertEqual(tuple(u[k] for k in ("input_tokens","output_tokens","total_tokens")),expected)
                self.assertEqual(u["total_source"],source)
                self.assertEqual(u["status"],"complete")
    def test_missing_invalid_and_conflicting_data(self):
        for data in ({},{ "usage": {"input_tokens":True,"output_tokens":-1,"total_tokens":"9"}},{"usage":None}):
            u=council.extract_usage("openai",data)
            self.assertIsNone(u["total_tokens"])
            self.assertEqual(u["status"],"unknown")
        u=council.extract_usage("anthropic",{"usage":{"input_tokens":5,"output_tokens":2}})
        self.assertIsNone(u["input_tokens"])
        self.assertEqual(u["output_tokens"],2)
        self.assertEqual(u["details"]["uncached_input_tokens"],5)
        self.assertIsNone(u["total_tokens"])
        u=council.extract_usage("openai",{"usage":{"input_tokens":10,"output_tokens":5,"total_tokens":16}})
        self.assertEqual(u["reported_total_tokens"],16)
        self.assertEqual(u["derived_total_tokens"],15)
        self.assertIsNone(u["total_tokens"])
        self.assertEqual(u["status"],"partial")
    def test_gemini_optional_fields_not_guessed(self):
        u=council.extract_usage("gemini",{"usageMetadata":{"promptTokenCount":10,"candidatesTokenCount":5,"totalTokenCount":17}})
        self.assertEqual(u["total_tokens"],17)
        self.assertIsNone(u["output_tokens"])
        self.assertEqual(u["status"],"partial")
        u=council.extract_usage("gemini",{"usageMetadata":{"promptTokenCount":10,"candidatesTokenCount":5,"totalTokenCount":15}})
        self.assertEqual((u["input_tokens"],u["output_tokens"]),(10,5))
        self.assertIsNone(u["details"].get("thoughts_tokens"))
    def test_aggregate_complete_partial_and_missing_calls(self):
        def fake(role,system,prompt,limit):
            if role["role"]=="Engineer": return council.ProviderAnswer("answer",council.extract_usage("openai",{"usage":{"input_tokens":8,"output_tokens":2,"total_tokens":10}}))
            if role["role"]=="Reviewer": return "legacy text response"
            raise council.ProviderError("network")
        r=council.deliberate(config(),"topic",fake,[])
        report=r["token_usage"]
        self.assertEqual(report["overall"]["attempted_calls"],5)
        self.assertEqual(report["overall"]["total_tokens"]["known_calls"],2)
        self.assertEqual(report["overall"]["total_tokens"]["known_subtotal"],20)
        self.assertIsNone(report["overall"]["total_tokens"]["all_attempted_total"])
        self.assertEqual(report["by_role"]["Engineer"]["total_tokens"]["all_attempted_total"],20)
        self.assertIsNone(report["by_role"]["Reviewer"]["total_tokens"]["known_subtotal"])
        self.assertEqual(report["by_provider"]["anthropic"]["attempted_calls"],2)
        self.assertEqual(report["overall"]["status"],"partial")
        self.assertEqual(r["status"],"incomplete")
        markdown=council.render_markdown(config(),r)
        self.assertIn("Token usage",markdown)
        self.assertIn("20",markdown)
        self.assertIn("unknown",markdown.lower())
    def test_model_aggregate_groups_shared_provider_and_model(self):
        cfg=council.validate_config({"participants":[{"role":"First","provider":"openai","model":"a"},{"role":"Second","provider":"openai","model":"a"},{"role":"Third","provider":"anthropic","model":"b"}],"moderator":{"role":"Chair","provider":"gemini","model":"c"},"rounds":0})
        def fake(role,*args):
            return council.ProviderAnswer("synthetic response",council.extract_usage("openai",{"usage":{"input_tokens":8,"output_tokens":2,"total_tokens":10}}))
        result=council.deliberate(cfg,"synthetic",fake,[])
        shared=result["token_usage"]["by_model"]["openai"]["a"]
        self.assertEqual(shared["attempted_calls"],2)
        self.assertEqual(shared["total_tokens"]["all_attempted_total"],20)
        rendered=council.render_markdown(cfg,result)
        self.assertIn("### By model",rendered)
        self.assertIn("openai / a",rendered)
    def test_usage_retained_on_truncated_provider_answer(self):
        role=config()["participants"][0]
        with patch.object(council.http.client,"HTTPSConnection") as conn:
            response=conn.return_value.getresponse.return_value
            response.status=200
            response.read.return_value=json.dumps({"status":"incomplete","usage":{"input_tokens":12,"output_tokens":8,"total_tokens":20}}).encode()
            with self.assertRaises(council.ProviderError) as raised:
                council.ask_provider(role,"system","prompt",256,{role["key_env"]:"fake"})
            self.assertEqual(raised.exception.usage["total_tokens"],20)
        def fake(role,system,prompt,limit):
            raise council.ProviderError("incomplete response",usage=council.extract_usage("openai",{"usage":{"input_tokens":12,"output_tokens":8,"total_tokens":20}}))
        result=council.deliberate(config(),"topic",fake,[])
        self.assertEqual(result["status"],"incomplete")
        self.assertEqual(result["records"][0]["usage"]["total_tokens"],20)
        self.assertEqual(result["token_usage"]["overall"]["total_tokens"]["all_attempted_total"],40)
        self.assertEqual(result["token_usage"]["overall"]["attempted_calls"],2)
        self.assertEqual(result["token_usage"]["by_role"]["Chair"]["attempted_calls"],0)
        self.assertIsNone(result["token_usage"]["by_role"]["Chair"]["total_tokens"]["known_subtotal"])
