import importlib.util
import pathlib
import tempfile
import unittest
import re
import hashlib
import base64
import json
import shutil
import subprocess
from html.parser import HTMLParser
from unittest.mock import patch

ROOT=pathlib.Path(__file__).resolve().parents[1]
SCRIPTS=ROOT/"plugins/agent-roundtable/skills/roundtable/scripts"

def module(name):
    spec=importlib.util.spec_from_file_location(name,SCRIPTS/(name+".py"))
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

ui=module("roster-ui")
roster=module("roster")

class Checks(HTMLParser):
    def __init__(self):
        super().__init__();self.roles=[];self.scripts=[]
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=="input" and attrs.get("type")=="checkbox":
            self.roles.append((attrs["value"],"checked" in attrs))
        if tag=="script":
            self.scripts.append(attrs)

class RosterUiTests(unittest.TestCase):
    def test_exact_default_enabled_ids_and_csp(self):
        html=ui.render(); parser=Checks();parser.feed(html)
        self.assertEqual(sorted(parser.roles),sorted((name,True) for name in roster.catalog_roles()))
        self.assertEqual(len(parser.roles),222)
        self.assertEqual(parser.scripts,[{}])
        script=re.search(r"<script>(.*?)</script>",html,re.S).group(1)
        digest=base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
        self.assertIn("sha256-"+digest,html)
        self.assertIn("connect-src 'none'",html)
        self.assertNotIn("innerHTML",script)
        self.assertNotIn("localStorage",script)

    def test_escaped_catalog(self):
        page=ui.render([("roundtable_test","<script>alert(1)</script>")])
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;",page)
        self.assertNotIn("<script>alert(1)</script>",page)

    @unittest.skipUnless(shutil.which("node"),"Node is optional for offline JS compatibility test")
    def test_real_js_policy_builder_matches_planner(self):
        names=roster.catalog_roles()
        script=ui.JS+"\nprocess.stdout.write(JSON.stringify(buildPolicy("+json.dumps(names)+","+json.dumps(names[1:])+",'12','75','0')));"
        p=subprocess.run(["node","-"],input=script,capture_output=True,text=True,check=True)
        policy=json.loads(p.stdout)
        self.assertEqual(policy["disable"],[names[0]])
        self.assertEqual(policy["max_participants"],12)
        plan=roster.plan(policy,names)
        self.assertEqual(plan["counts"]["disabled"],1)
        self.assertEqual(plan["planned_initial_calls"],12)
        self.assertEqual(plan["budget"]["max_opinion_words"],75)
        self.assertEqual(plan["budget"]["challenge_rounds"],0)

    @unittest.skipUnless(shutil.which("node"),"Node is optional for offline JS compatibility test")
    def test_budget_and_search_do_not_rewrite_role_labels(self):
        data = json.dumps({"script": ui.JS, "rows": ui.catalog()})
        result = subprocess.run(["node", str(ROOT / "tests/roster_render_work.js")],
                                input=data, capture_output=True, text=True, check=True)
        metrics = json.loads(result.stdout)
        self.assertEqual(metrics["budgetWrites"], 0)
        self.assertEqual(metrics["searchWrites"], 0)
        self.assertEqual(metrics["toggleWrites"], 1)

    def test_workspace_navigation_and_safe_handoffs(self):
        page=ui.render()
        for target in ("plan", "run", "review"):
            self.assertIn('href="#'+target+'"',page)
            self.assertIn('id="'+target+'"',page)
        for element in ("preset", "apply-preset", "import-policy", "policy-file", "summary",
                        "copy-prompt", "prompt", "report-command", "api-command", "download-in-preview"):
            self.assertIn('id="'+element+'"',page)
        self.assertIn("No model or network calls",page)
        self.assertIn("$roundtable",page)
        self.assertIn("render-report.py --input",page)
        self.assertIn("panel-ui.py",page)
        self.assertIn('dir="auto"',page)
        self.assertIn("position:sticky",page)

    @unittest.skipUnless(shutil.which("node"),"Node is optional for offline JS compatibility test")
    def test_explicit_presets_select_only_known_roles(self):
        names=roster.catalog_roles()
        script=ui.JS+"\nconst all="+json.dumps(names)+";process.stdout.write(JSON.stringify(Object.fromEntries(['product','engineering','security','quality','database','venture','copy','feature','all'].map(name=>[name,presetRoles(all,name)]))));"
        result=subprocess.run(["node","-"],input=script,capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        values=json.loads(result.stdout)
        self.assertEqual(values["all"],names)
        self.assertIn("roundtable_cash_runway_planner",values["venture"])
        self.assertEqual(len(values["venture"]),8)
        self.assertIn("roundtable_product_copy_lead",values["copy"])
        self.assertIn("roundtable_feature_discovery_specialist",values["feature"])
        self.assertEqual(len(values["product"]),len(set(values["product"])))
        self.assertTrue({"roundtable_product_designer","roundtable_ux_writer","roundtable_accessibility_reviewer"}.issubset(values["product"]))
        self.assertTrue({"roundtable_database_architect","roundtable_performance_reviewer","roundtable_load_tester"}.issubset(values["database"]))
        for team in ("product","engineering","security","quality","database","venture","copy","feature"):
            self.assertTrue(set(values[team])<set(names))
            self.assertEqual(values[team],[name for name in names if name in values[team]])
            self.assertTrue(5<=len(values[team])<=8)

    @unittest.skipUnless(shutil.which("node"),"Node is optional for offline JS compatibility test")
    def test_policy_import_roundtrip_and_invalid_rejection(self):
        names=roster.catalog_roles()
        original={"mode":"all","disable":names[:2],"max_participants":8,
                  "max_opinion_words":75,"challenge_rounds":0}
        canonical_defaults={"mode":"all","disable":[],"max_opinion_words":120,"challenge_rounds":1}
        malformed=['{"mode":"all","mode":"all"}', '{"m\\u006fde":"all","mode":"all"}',
                   '{"mode":"smart","shortlist":[]}', '{"mode":"manual","only":[]}',
                   '{"enable":[]}', '{"available":[]}', '{"unknown":true}',
                   '{"disable":["roundtable_nonexistent"]}', json.dumps({"disable":[names[0],names[0]]}),
                   '{"max_participants":2.0}', '{"max_opinion_words":7.5e1}',
                   '{"max_participants":true}', '{"max_participants":223}',
                   '{"max_opinion_words":24}', '{"challenge_rounds":3}', '{"disable":null}',
                   "[]", '{"disable":[]', " "*65536+"{}"]
        js=ui.JS+"""
const all=%s, original=%s, malformed=%s;
const state=parseImportedPolicy(all,JSON.stringify(original));
const actual=buildPolicy(all,state.checked,state.cap,state.words,state.rounds);
const defaults=parseImportedPolicy(all,'{}');
const before=JSON.stringify(state);
const rejected=malformed.map(raw=>{try{parseImportedPolicy(all,raw);return false;}catch{return true;}});
process.stdout.write(JSON.stringify({actual,defaults:buildPolicy(all,defaults.checked,defaults.cap,defaults.words,defaults.rounds),rejected,before,after:JSON.stringify(state)}));
"""%(json.dumps(names),json.dumps(original),json.dumps(malformed))
        result=subprocess.run(["node","-"],input=js,capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)
        got=json.loads(result.stdout)
        self.assertEqual(got["actual"],original)
        self.assertEqual(roster.plan(got["actual"],names),roster.plan(original,names))
        self.assertEqual(got["defaults"],canonical_defaults)
        self.assertTrue(all(got["rejected"]),got["rejected"])
        self.assertEqual(got["before"],got["after"])

    def test_locale_catalog_keys_and_placeholders(self):
        self.assertEqual(set(ui.LANGUAGES),{"en","fa","ar","zh-CN","hi"})
        for key,values in ui.MESSAGES.items():
            with self.subTest(key=key):
                self.assertEqual(len(values),5)
                self.assertTrue(all(isinstance(v,str) and v.strip() for v in values))
                placeholders=set(re.findall(r"\{([a-z]+)\}",values[0]))
                self.assertTrue(all(set(re.findall(r"\{([a-z]+)\}",v))==placeholders for v in values))
        page=ui.render(lang="en")
        ids=re.findall(r'data-i18n(?:-placeholder|-aria-label)?="([^"]+)"',page)
        self.assertTrue(set(ids)<=set(ui.MESSAGES))

    def test_five_locales_rtl_and_canonical_catalog(self):
        for lang,direction in (("en","ltr"),("fa","rtl"),("ar","rtl"),("zh-CN","ltr"),("hi","ltr")):
            with self.subTest(lang=lang):
                page=ui.render(lang=lang); parser=Checks();parser.feed(page)
                self.assertIn(f'<html lang="{lang}" dir="{direction}">',page)
                self.assertIn('id="language"',page)
                self.assertIn('id="clear-filters"',page)
                self.assertIn('data-team=',page)
                self.assertEqual(sorted(parser.roles),sorted((name,True) for name in roster.catalog_roles()))
                script=re.search(r"<script>(.*?)</script>",page,re.S).group(1)
                self.assertIn("sha256-"+base64.b64encode(hashlib.sha256(script.encode()).digest()).decode(),page)
                self.assertIn("connect-src 'none'",page)

    @unittest.skipUnless(shutil.which("node"),"Node is optional for offline JS compatibility test")
    def test_localized_digits_and_invalid_cap_never_expand(self):
        names=roster.catalog_roles()
        script=ui.JS+'''
const all=["roundtable_a","roundtable_b","roundtable_c"];
const values=["۲","٢","२","２","2"];
const policies=values.map(n=>buildPolicy(all,all,n,"۱۲۰","١"));
let invalid=0;for(const n of ["-","۲x","۲.۰","＋２","۲ ۱"]){try{buildPolicy(all,all,n,"120","1")}catch{invalid++;}}
process.stdout.write(JSON.stringify({policies,invalid}));
'''
        result=subprocess.run(["node","-"],input=script,capture_output=True,text=True,check=True)
        actual=json.loads(result.stdout)
        self.assertTrue(all(p["max_participants"]==2 and p["max_opinion_words"]==120 and p["challenge_rounds"]==1 for p in actual["policies"]))
        self.assertEqual(actual["invalid"],5)

    def test_private_new_output(self):
        with tempfile.TemporaryDirectory() as d:
            output=pathlib.Path(d)/"ui.html"
            self.assertEqual(ui.main(["--output",str(output)]),0)
            if ui.os.name=="posix": self.assertEqual(output.stat().st_mode & 0o777,0o600)
            before=output.read_bytes()
            self.assertEqual(ui.main(["--output",str(output)]),2)
            self.assertEqual(output.read_bytes(),before)
