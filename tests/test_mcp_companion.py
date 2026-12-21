"""Protocol tests against the opt-in companion's real stdio entry point."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SERVER = ROOT / "integrations/mcp/server.py"
URI = "ui://agent-roundtable/v1.html"
MIME = "text/html;profile=mcp-app"
EXT = "io.modelcontextprotocol/ui"
POLICY = {"mode": "manual", "only": ["roundtable_backend", "roundtable_api_tester"], "challenge_rounds": 0}
REPORT = {"policy": POLICY, "source": "host_reported", "records": [
    {"role": "roundtable_backend", "stage": "independent", "status": "ok", "text": "<img src=x onerror=alert(1)>", "usage": {"input_tokens": 10, "output_tokens": 2, "total_tokens": 12}},
    {"role": "roundtable_api_tester", "stage": "independent", "status": "failed"}
]}


def req(i, method, params=None):
    obj = {"jsonrpc": "2.0", "id": i, "method": method}
    if params is not None:
        obj["params"] = params
    return obj


def init(ui=True, version="2025-11-25"):
    caps = {"extensions": {EXT: {"mimeTypes": [MIME]}}} if ui else {}
    return [req(1, "initialize", {"protocolVersion": version, "capabilities": caps, "clientInfo": {"name": "test", "version": "1"}}),
            {"jsonrpc": "2.0", "method": "notifications/initialized"}]


def call(i, args):
    return req(i, "tools/call", {"name": "roundtable_view", "arguments": args})


def invoke(messages):
    wire = "".join((msg if isinstance(msg, str) else json.dumps(msg)) + "\n" for msg in messages)
    result = subprocess.run([sys.executable, "-B", str(SERVER)], input=wire, capture_output=True, text=True, timeout=10)
    if result.returncode != 0:
        raise AssertionError(f"companion exited {result.returncode}: {result.stderr}")
    if result.stderr:
        raise AssertionError("unexpected stderr output")
    return [json.loads(line) for line in result.stdout.splitlines()]


class CompanionProtocol(unittest.TestCase):
    def test_negotiation_and_resource(self):
        output = invoke(init() + [req(2, "tools/list"), req(3, "resources/list"), req(4, "resources/read", {"uri": URI})])
        self.assertEqual([x["id"] for x in output], [1, 2, 3, 4])
        tool = output[1]["result"]["tools"][0]
        self.assertEqual(tool["_meta"]["ui"]["resourceUri"], URI)
        self.assertTrue(tool["annotations"]["readOnlyHint"])
        self.assertEqual(output[2]["result"]["resources"][0]["mimeType"], MIME)
        resource = output[3]["result"]["contents"][0]
        self.assertEqual(resource["mimeType"], MIME)
        self.assertEqual(resource["_meta"]["ui"]["csp"]["connectDomains"], [])
        self.assertIn("Content-Security-Policy", resource["text"])
        self.assertIn("ui/notifications/tool-result", resource["text"])
        self.assertNotIn("https://", resource["text"])

    def test_text_fallback_and_plan(self):
        output = invoke(init(False, "2025-06-18") + [req(2, "tools/list"), call(3, {"mode": "plan", "policy": POLICY})])
        self.assertNotIn("_meta", output[1]["result"]["tools"][0])
        result = output[2]["result"]
        data = result["structuredContent"]
        self.assertEqual(data["coverage"]["planned"], 2)
        self.assertEqual(data["coverage"]["recorded"], 0)
        self.assertEqual(data["usage"]["total_tokens"]["all_recorded_total"], None)
        self.assertEqual(data["roster"][0]["role"], "roundtable_backend")
        self.assertIn("No execution", result["content"][0]["text"])

    def test_report_preserves_coverage_unknown_and_escaped_data(self):
        result = invoke(init() + [call(2, {"mode": "report", **REPORT})])[-1]["result"]
        data = result["structuredContent"]
        self.assertEqual(data["coverage"], {"total": 212, "planned": 2, "recorded": 2, "received": 1, "failed": 1, "not_recorded": 0})
        self.assertEqual(data["usage"]["total_tokens"], {"known_subtotal": 12, "known_records": 1, "all_recorded_total": None})
        self.assertEqual(data["records"][0]["text"], REPORT["records"][0]["text"])
        self.assertIn("host_reported", result["content"][0]["text"])
        self.assertIn("unknown", result["content"][0]["text"])

    def test_inconsistent_usage_is_rejected_without_echo(self):
        bad_usage=[{"input_tokens":10,"output_tokens":5,"total_tokens":1},
                   {"input_tokens":10,"total_tokens":9},
                   {"output_tokens":9,"total_tokens":3},
                   {"input_tokens":3,"output_tokens":4,"total_tokens":8}]
        messages=init()+[call(i+2,{"mode":"report",**REPORT,"records":[{**REPORT["records"][0],"usage":usage}]}) for i,usage in enumerate(bad_usage)]
        out=invoke(messages)[1:]
        self.assertTrue(all(x["result"].get("isError") for x in out))
        self.assertTrue(all("structuredContent" not in x["result"] for x in out))
        allowed=invoke(init()+[call(2,{"mode":"report",**REPORT,"records":[{**REPORT["records"][0],"usage":{"input_tokens":3,"total_tokens":10}}]})])[-1]["result"]
        self.assertEqual(allowed["structuredContent"]["usage"]["output_tokens"]["all_recorded_total"],None)

    def test_invalid_contract_errors_do_not_echo(self):
        bad = [
            {"mode": "plan", "policy": {"only": ["../PRIVATE"]}},
            {"mode": "plan", "policy": POLICY, "path": "/PRIVATE"},
            {"mode": "report", **REPORT, "records": REPORT["records"] * 2},
            {"mode": "report", **REPORT, "records": [{"role": "roundtable_cto", "stage": "independent", "status": "ok", "text": "PRIVATE"}]},
            {"mode": "report", **REPORT, "records": [{"role": "roundtable_backend", "stage": "independent", "status": "ok", "text": "PRIVATE", "usage": {"total_tokens": -1}}]},
            {"mode": "report", **REPORT, "records": [{"role": "roundtable_backend", "stage": "challenge-1", "status": "ok", "text": "PRIVATE"}]},
        ]
        results = invoke(init() + [call(i+2, obj) for i, obj in enumerate(bad)])[1:]
        self.assertTrue(all(x["result"]["isError"] for x in results))
        self.assertNotIn("PRIVATE", json.dumps(results))

    def test_protocol_invalid_and_unknown_methods(self):
        output = invoke([req(9, "tools/list")] + init() + [
            '{"jsonrpc":"2.0","id":10,"method":"ping","method":"ping"}',
            req(11, "resources/read", {"uri": "file:///PRIVATE"}),
            req(12, "tools/unknown"),
            {"jsonrpc": "2.0", "method": "notifications/cancelled", "params": {"requestId": 9}},
            req(13, "ping"),
        ])
        self.assertEqual(output[0]["error"]["code"], -32002)
        self.assertEqual(output[2]["error"]["code"], -32700)
        self.assertEqual(output[3]["error"]["code"], -32602)
        self.assertEqual(output[4]["error"]["code"], -32601)
        self.assertEqual(output[5]["result"], {})
        self.assertNotIn("PRIVATE", json.dumps(output))

    def test_oversize_line_and_recovery(self):
        output = invoke(init() + ["x" * 600000, req(2, "ping")])
        self.assertEqual(output[1]["error"]["code"], -32700)
        self.assertEqual(output[2]["result"], {})

    def test_modern_stateless_discovery_and_per_request_capabilities(self):
        def modern(i, method, params=None, ui=False, version="2026-07-28"):
            params = dict(params or {})
            params["_meta"] = {
                "io.modelcontextprotocol/protocolVersion": version,
                "io.modelcontextprotocol/clientCapabilities": {"extensions": {EXT: {"mimeTypes": [MIME]}}} if ui else {},
            }
            return req(i, method, params)
        output = invoke([
            modern(1, "server/discover", ui=True),
            modern(2, "tools/list", ui=True),
            modern(3, "tools/list"),
            modern(4, "tools/call", {"name": "roundtable_view", "arguments": {"mode": "plan", "policy": POLICY}}),
            modern(5, "resources/read", {"uri": URI}, ui=True),
            modern(6, "ping", version="2099-01-01"),
            req(7, "server/discover", {"_meta": {"io.modelcontextprotocol/protocolVersion": "2026-07-28"}}),
        ])
        discover = output[0]["result"]
        self.assertEqual(discover["supportedVersions"], ["2026-07-28", "2025-11-25", "2025-06-18"])
        self.assertEqual(discover["resultType"], "complete")
        self.assertEqual(discover["cacheScope"], "private")
        self.assertIn("io.modelcontextprotocol/serverInfo", discover["_meta"])
        self.assertIn("_meta", output[1]["result"]["tools"][0])
        self.assertNotIn("_meta", output[2]["result"]["tools"][0])
        self.assertEqual(output[3]["result"]["structuredContent"]["coverage"]["planned"], 2)
        self.assertEqual(output[4]["result"]["contents"][0]["mimeType"], MIME)
        self.assertEqual(output[4]["result"]["ttlMs"], 0)
        self.assertEqual(output[5]["error"]["code"], -32022)
        self.assertEqual(output[5]["error"]["data"]["supported"], ["2026-07-28", "2025-11-25", "2025-06-18"])
        self.assertEqual(output[6]["error"]["code"], -32602)

    def test_local_rate_limit(self):
        msgs = init() + [call(i+2, {"mode": "plan", "policy": POLICY}) for i in range(31)]
        output = invoke(msgs)
        self.assertFalse(output[30]["result"].get("isError", False))
        self.assertTrue(output[31]["result"]["isError"])
        self.assertIn("rate limit", output[31]["result"]["content"][0]["text"])

    def test_ui_mime_not_advertised_means_fallback(self):
        messages = init()
        messages[0]["params"]["capabilities"]["extensions"][EXT]["mimeTypes"] = ["text/plain"]
        result = invoke(messages + [req(2, "tools/list"), req(3, "resources/list")])
        self.assertNotIn("_meta", result[1]["result"]["tools"][0])
        self.assertEqual(result[2]["result"]["resources"], [])

if __name__ == "__main__":
    unittest.main()
