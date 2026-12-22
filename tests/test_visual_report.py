import importlib.util
import json
import pathlib
import re
import tempfile
import unittest
import os
import html
import unicodedata
from unittest.mock import patch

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
        # Only fixed, intra-document navigation anchors may be active.
        self.assertTrue(all(href.startswith('#') for href in re.findall(r'<a[^>]+href="([^"]+)"', html)))
        self.assertIn("Content-Security-Policy",html)
        for label in ("Enabled","Disabled","Not applicable","Budget deferred","Received","Unavailable"):
            self.assertIn(label,html)
        self.assertIn("challenge-1",html)
        self.assertIn("Review before approval",html)
        self.assertIn("15",html)
    def test_escaping_matches_reference_and_uses_no_per_character_categories(self):
        text = "".join(map(chr, range(0x110000)))
        expected = html.escape("".join(
            ch if ch in "\n\t" or (
                unicodedata.category(ch) not in ("Cc", "Cs") and
                not 0x202A <= ord(ch) <= 0x202E and not 0x2066 <= ord(ch) <= 0x2069
            ) else "\\u%04x" % ord(ch) for ch in text
        ), quote=True)
        with patch.object(unicodedata, "category", side_effect=AssertionError("per-character classification")):
            self.assertEqual(viewer.esc(text), expected)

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
    def test_decision_first_and_usable_internal_navigation(self):
        report=sample(); report["verdict"]="تصمیم <b>آزمایشی</b>"
        html=viewer.render(report)
        self.assertIn('id="conclusion"',html)
        self.assertLess(html.index('id="conclusion"'),html.index('id="coverage"'))
        self.assertEqual(html.count('تصمیم &lt;b&gt;آزمایشی&lt;/b&gt;'),1)
        links=re.findall(r'<a[^>]+href="#([^"]+)"',html)
        self.assertTrue({"main","conclusion","coverage","usage","flow","meeting","roster","opinions"}.issubset(links))
        self.assertTrue(all(html.count('id="'+target+'"')==1 for target in links))
        self.assertIn('aria-label="Report navigation"',html)
        self.assertIn("script-src 'none'",html)

    def test_missing_usage_remains_visible_unknown_not_zero(self):
        html=viewer.render(sample())
        self.assertIn('id="usage"',html)
        self.assertIn("Overall token usage was not supplied",html)
        section=html.split('id="usage"',1)[1].split('</section>',1)[0]
        self.assertEqual(section.count('<strong>unknown</strong>'),3)
        self.assertNotIn('<strong>0</strong>',section)
        report=sample()
        report["token_usage"]={"overall":{"input_tokens":{"known_subtotal":10,"known_calls":1}}}
        partial=viewer.render(report).split('id="usage"',1)[1].split('</section>',1)[0]
        self.assertIn("Known subtotal: 10",partial)
        self.assertIn("1 recorded call",partial)
        self.assertNotIn("Known subtotal: unknown",partial)

    def test_role_evidence_grouping_and_narrow_direction_aware_table(self):
        report={"roster":[{"role":f"R-{i:03d}","enabled":True,"state":"eligible","reason":""} for i in range(198)],
                "records":[{"role":"R-000","stage":"independent","status":"ok","text":"سلام"},
                           {"role":"R-001","stage":"independent","status":"failed","error":"failed"}]}
        html=viewer.render(report)
        self.assertIn('<details class="role-group"',html)
        self.assertIn('Recorded responses (1)',html)
        self.assertIn('Unsuccessful attempts (1)',html)
        self.assertIn('No recorded attempts (196)',html)
        roster=html.split('id="roster"',1)[1].split('</section>',1)[0]
        self.assertEqual(roster.count('<th scope="row"'),198)
        self.assertIn('role="region"',roster)
        self.assertIn('tabindex="0"',roster)
        self.assertIn('Scroll this table horizontally on small screens.',roster)
        self.assertIn('overflow-x:auto',html)
        self.assertIn(':focus-visible',html)
        self.assertIn('text-align:start',html)
        self.assertIn('<pre dir="auto">سلام</pre>',html)

    def test_untrusted_role_cannot_create_navigation(self):
        report={"records":[{"role":'x" onclick="alert(1)',"stage":"independent","status":"ok","text":"<a href=https://attacker.invalid>Click</a>"}]}
        html=viewer.render(report)
        self.assertIn('x&quot; onclick=&quot;alert(1)',html)
        self.assertIn('&lt;a href=https://attacker.invalid&gt;Click&lt;/a&gt;',html)
        self.assertNotIn('<a href=https://attacker.invalid>',html)
        self.assertIn('dir="auto"',html)

    def test_contradictory_supplied_report_is_not_certified(self):
        report=sample();report.update(status="complete",attempted_calls=99,planned_calls=1)
        report["roster"][0].update(enabled=False,state="disabled")
        report["token_usage"]={"overall":{key:{"known_calls":3,"known_subtotal":0,"all_attempted_total":0} for key in ("input_tokens","output_tokens","total_tokens")}}
        page=viewer.render(report)
        self.assertIn("Supplied status: complete", page)
        self.assertIn("HOLD", page)
        self.assertIn("Attempt count differs", page)
        self.assertIn("Disabled or excluded role", page)
        usage=page.split('id="usage"',1)[1].split('</section>',1)[0]
        self.assertEqual(usage.count('<strong>unknown</strong>'),3)
        self.assertNotIn('<strong>0</strong>',usage)

    def test_missing_evidence_is_unknown(self):
        page=viewer.render({"status":"complete","records":[]})
        self.assertIn("UNKNOWN",page)
        self.assertIn("Supplied status: complete",page)

    def test_unreconciled_aggregate_never_displayed_as_a_total(self):
        report={"roster":[{"role":"A","enabled":True,"state":"received"}],
                "records":[{"role":"A","stage":"independent","status":"ok","text":"fictional"}],
                "status":"complete","verdict":"fictional","planned_calls":1,"attempted_calls":1,
                "token_usage":{"overall":{"total_tokens":{"known_calls":1,"known_subtotal":0,"all_attempted_total":0}}}}
        page=viewer.render(report)
        usage=page.split('id="usage"',1)[1].split('</section>',1)[0]
        self.assertEqual(usage.count('<strong>unknown</strong>'),3)
        self.assertIn("Supplied only; not reconciled",usage)
        self.assertNotIn('<strong>0</strong>',usage)

    def test_reconciled_measured_zero_is_not_erased(self):
        report={"roster":[{"role":"A","enabled":True,"state":"received"}],
                "records":[{"role":"A","stage":"independent","status":"ok","text":"fictional","usage":{"input_tokens":0,"output_tokens":0,"total_tokens":0}}],
                "status":"complete","verdict":"fictional","planned_calls":1,"attempted_calls":1,
                "token_usage":{"overall":{key:{"known_calls":1,"known_subtotal":0,"all_attempted_total":0} for key in ("input_tokens","output_tokens","total_tokens")}}}
        page=viewer.render(report)
        usage=page.split('id="usage"',1)[1].split('</section>',1)[0]
        self.assertEqual(usage.count('<strong>0</strong>'),3)
        self.assertNotIn("HOLD",page)

    def test_report_locales_and_literal_evidence(self):
        report=sample();report["verdict"]="Moderator conclusion / Coverage / Token usage"
        titles={"en":"Session review","fa":"بازبینی جلسه","ar":"مراجعة الجلسة","zh-CN":"会话审查","hi":"सत्र समीक्षा"}
        for lang,title in titles.items():
            with self.subTest(lang=lang):
                page=viewer.render(report,lang=lang)
                self.assertIn(f'<html lang="{lang}" dir="{"rtl" if lang in ("fa","ar") else "ltr"}">',page)
                self.assertIn(title,page)
                self.assertIn('<pre dir="auto">Moderator conclusion / Coverage / Token usage</pre>',page)
                self.assertIn("script-src 'none'",page)
                if lang!="en": self.assertNotIn('<h2 id="coverage">Coverage</h2>',page)


    def test_timeline_preserves_supplied_order_and_explicit_outcomes(self):
        report=sample()
        report.update(planned_calls=6, attempted_calls=4)
        report["records"][0]["truncated"]=True
        report["records"].insert(2,{"role":"Another","stage":"independent","status":"failed","error":"synthetic"})
        report["roster"].append({"role":"Pending","enabled":True,"state":"not_attempted","reason":"Not scheduled"})
        page=viewer.render(report)
        flow=page.split('id="flow"',1)[1].split('</section>',1)[0]
        self.assertIn("Supplied record order",flow)
        self.assertIn("Recorded sequence",flow)
        sequence=flow.split('<ol class="timeline">',1)[1].split('</ol>',1)[0]
        self.assertEqual(sequence.count('<li class="timeline-event '),4)
        self.assertLess(sequence.index("Builder"),sequence.index("Another"))
        self.assertLess(sequence.index("Another"),sequence.index("Chair"))
        self.assertIn("Unavailable",sequence)
        self.assertIn("Failed",sequence)
        self.assertIn("Received",sequence)
        self.assertIn("Response size limit reached; text truncated.",sequence)
        self.assertIn("Reported total tokens: 15",sequence)
        self.assertIn("Reported total tokens: unknown",sequence)
        self.assertIn("Record gap against supplied plan: 2",flow)
        self.assertIn("No recorded attempts",flow)
        self.assertIn("Pending",flow)
        self.assertIn("Not attempted",flow)
        self.assertIn("Budget deferred",flow)
        self.assertNotIn("Synthetic example only.",sequence)

    def test_timeline_never_infers_missing_plan_or_fabricates_timestamp(self):
        report={"records":[{"role":"X<script>","stage":"future<script>","status":"ok","text":"",
                            "usage":{"total_tokens":0}}]}
        flow=viewer.render(report).split('id="flow"',1)[1].split('</section>',1)[0]
        self.assertIn("Record gap against supplied plan: unknown",flow)
        self.assertIn("No answer text provided",flow)
        self.assertIn("Reported total tokens: 0",flow)
        self.assertIn("future&lt;script&gt;",flow)
        self.assertNotIn("<script>",flow)
        self.assertNotIn("<time",flow)
        self.assertIn("Other recorded stages",flow)
        self.assertIn("0 / 1",flow)

    def test_timeline_localized_heading_and_unknown_on_roster_only(self):
        report={"roster":[{"role":"A","enabled":True,"state":"selected"}],"records":[]}
        titles={"en":"Recorded sequence","fa":"ترتیب ثبت‌شده","ar":"التسلسل المسجل","zh-CN":"记录顺序","hi":"दर्ज क्रम"}
        for lang,title in titles.items():
            flow=viewer.render(report,lang).split('id="flow"',1)[1].split('</section>',1)[0]
            self.assertIn(title,flow)
            self.assertNotIn('<li class="timeline-event ',flow)
            self.assertIn("unknown" if lang=="en" else viewer.translate("unknown",lang),flow)


    def test_timeline_supplied_budget_state_and_stop_remain_distinct(self):
        report=sample()
        report.update(reported_token_ceiling_state="reached",stop_reason=None)
        flow=viewer.render(report).split('id="flow"',1)[1].split('</section>',1)[0]
        self.assertIn("Supplied budget evidence",flow)
        self.assertIn("Reported ceiling state: Reached",flow)
        self.assertIn("Stop reason: None supplied",flow)
        self.assertNotIn("Collection stopped",flow)
        report.update(reported_token_ceiling_state="unknown",
                      stop_reason="reported_token_usage_unknown")
        flow=viewer.render(report).split('id="flow"',1)[1].split('</section>',1)[0]
        self.assertIn("Reported ceiling state: Unknown",flow)
        self.assertIn("Collection stopped because reported token usage was unknown",flow)
        self.assertIn("not a hard spending cap",flow)
        report["stop_reason"]="<script>invalid()</script>"
        flow=viewer.render(report).split('id="flow"',1)[1].split('</section>',1)[0]
        self.assertIn("Unrecognized supplied stop reason",flow)
        self.assertNotIn("<script>",flow)
        self.assertNotIn("Collection stopped",flow)
        self.assertNotIn("Supplied budget evidence",viewer.render(sample()))

    def test_decision_readiness_separate_from_completed_transport(self):
        report={"status":"complete","verdict":"All agree.","records":[
            {"role":"A","stage":"independent","status":"ok","text":"All agree."},
            {"role":"Chair","stage":"moderator","status":"ok","text":"All agree."}]}
        report["decision_readiness"]={"status":"HOLD","gaps":[{"reason":"No concrete option"}],
            "open_objections":[{"role":"A","stage":"independent","text":"<script>Concern</script>"}],
            "unknowns":[{"role":"Chair","stage":"moderator","text":"No acceptance test"}]}
        page=viewer.render(report)
        readiness=page.split('id="readiness"',1)[1].split('</section>',1)[0]
        self.assertIn("Supplied status: complete",page)
        self.assertLess(page.index('id="readiness"'),page.index('id="conclusion"'))
        self.assertIn("HOLD",readiness)
        self.assertIn("No concrete option",readiness)
        self.assertIn("&lt;script&gt;Concern&lt;/script&gt;",readiness)
        self.assertNotIn("<script>",readiness)
        self.assertIn("No acceptance test",readiness)
        self.assertIn("not independently verified",readiness)
        self.assertIn("not authorization",readiness)

    def test_decision_readiness_invalid_or_legacy_is_unknown(self):
        report=sample()
        for value in (None, {}, {"status":"PASS","gaps":[],"open_objections":[],"unknowns":[]},
                      {"status":"HOLD","gaps":[{"reason":"bad", "role":"A"}],"open_objections":[],"unknowns":[]},
                      {"status":"REVIEW_REQUIRED","gaps":[],"open_objections":[{"text":"<img src=x>"}],"unknowns":[]}):
            report["decision_readiness"]=value
            readiness=viewer.render(report).split('id="readiness"',1)[1].split('</section>',1)[0]
            self.assertIn("UNKNOWN",readiness)
            self.assertNotIn("PASS",readiness)
            self.assertNotIn("<img",readiness)
        del report["decision_readiness"]
        self.assertIn("UNKNOWN",viewer.render(report).split('id="readiness"',1)[1].split('</section>',1)[0])

    def test_decision_readiness_localized_and_bounded(self):
        report=sample()
        report["decision_readiness"]={"status":"REVIEW_REQUIRED","gaps":[{"reason":f"g-{i:02}"} for i in range(25)],"open_objections":[],"unknowns":[]}
        for lang,title in {"en":"Decision readiness","fa":"آمادگی تصمیم","ar":"جاهزية القرار","zh-CN":"决策就绪度","hi":"निर्णय की तैयारी"}.items():
            page=viewer.render(report,lang)
            readiness=page.split('id="readiness"',1)[1].split('</section>',1)[0]
            self.assertIn(title,readiness)
            self.assertIn("REVIEW_REQUIRED",readiness)
            self.assertIn("25",readiness)
            self.assertIn("g-19",readiness)
            self.assertNotIn("g-20",readiness)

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
