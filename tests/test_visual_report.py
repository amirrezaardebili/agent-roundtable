import importlib.util
import json
import pathlib
import tempfile
import unittest
import os

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "plugins/agent-roundtable/skills/roundtable/scripts/render-report.py"
spec = importlib.util.spec_from_file_location("visual_report", SCRIPT)
viewer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(viewer)

def sample():
    return {"status": "incomplete", "mode": "debate",
            "roster": [
                {"role":"Builder","enabled":True,"state":"selected","reason":"Relevant"},
                {"role":"Designer","enabled":False,"state":"disabled","reason":"Owner choice"},
                {"role":"DBA","enabled":True,"state":"not_applicable","reason":"No database"},
                {"role":"QA","enabled":True,"state":"budget_deferred","reason":"Budget"}],
            "records":[{"role":"Builder","stage":"independent","status":"ok","provider":"openai",
                        "model":"sample","text":"<script>bad()</script> https://example.invalid",
                        "usage":{"input_tokens":10,"output_tokens":5,"total_tokens":15}},
                       {"role":"Builder","stage":"challenge-1","status":"unavailable","error":"missing"},
                       {"role":"Chair","stage":"moderator","status":"ok","text":"Review before approval"}]}

class VisualReportTests(unittest.TestCase):
    def test_inert_text_and_state(self):
        html = viewer.render(sample())
        self.assertIn("&lt;script&gt;bad()&lt;/script&gt;",html)
        self.assertNotIn("<script>",html)
        self.assertNotIn('<a href=',html)
        self.assertIn("Content-Security-Policy",html)
        for label in ("Enabled","Disabled","Not applicable","Budget deferred","Received","Unavailable"):
            self.assertIn(label,html)
        self.assertIn("challenge-1",html)
        self.assertIn("Review before approval",html)
        self.assertIn("15",html)
    def test_legacy_observed_only(self):
        html = viewer.render({"records":[{"stage":"independent","role":"A","status":"ok","text":"X"}]})
        self.assertIn("Enablement unknown",html)
        self.assertIn("Roster unavailable",html)
        self.assertNotIn("198",html)
    def test_roundtable_and_complete_198_seat_map(self):
        report={"roster":[{"role":f"R-{i:03d}","enabled":True,"state":"eligible","reason":""} for i in range(198)],
                "records":[{"role":"Moderator","stage":"moderator","status":"ok","text":"Synthetic conclusion"}]}
        html=viewer.render(report)
        self.assertIn("Showing 8 of 198 participant roles",html)
        self.assertIn("Moderator hub",html)
        self.assertIn("Moderator response recorded",html)
        grid=html.split('<ul class="seat-grid">',1)[1].split('</ul>',1)[0]
        self.assertEqual(grid.count('<li class="seat '),198)
        self.assertIn("R-197",grid)
        self.assertIn("No response record",grid)
    def test_missing_and_malformed(self):
        for report in [[], {"records":"bad"}, {"roster":[{"role":"A","enabled":"true","state":"eligible","reason":""}]},
                       {"records":[{"role":"x","stage":"independent","status":"ok","text":{}}]}]:
            with self.assertRaises(ValueError):
                viewer.render(report)
        html = viewer.render({"roster":[{"role":"A","enabled":True,"state":"received","reason":""}],"records":[]})
        self.assertIn("No response record",html)
    def test_private_output(self):
        with tempfile.TemporaryDirectory() as d:
            src = pathlib.Path(d)/"report.json"
            target = pathlib.Path(d)/"report.html"
            src.write_text(json.dumps(sample()))
            self.assertEqual(viewer.main(["--input",str(src),"--output",str(target)]),0)
            if os.name == 'posix':
                self.assertEqual(target.stat().st_mode & 0o777, 0o600)
            before=target.read_bytes()
            self.assertEqual(viewer.main(["--input",str(src),"--output",str(target)]),2)
            self.assertEqual(target.read_bytes(),before)
    def test_oversize_and_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            src=pathlib.Path(d)/"big"
            with src.open("wb") as stream:
                stream.truncate(viewer.MAX_BYTES+1)
            with self.assertRaises(ValueError): viewer.load_report(src)
            if os.name == "posix":
                link=pathlib.Path(d)/"link"
                link.symlink_to(src)
                with self.assertRaises((ValueError,OSError)): viewer.load_report(link)
