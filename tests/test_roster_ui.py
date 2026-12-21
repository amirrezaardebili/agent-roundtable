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
        self.assertEqual(parser.roles,[(name,True) for name in roster.catalog_roles()])
        self.assertEqual(len(parser.roles),198)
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
        p=subprocess.run(["node","-e",script],capture_output=True,text=True,check=True)
        policy=json.loads(p.stdout)
        self.assertEqual(policy["disable"],[names[0]])
        self.assertEqual(policy["max_participants"],12)
        plan=roster.plan(policy,names)
        self.assertEqual(plan["counts"]["disabled"],1)
        self.assertEqual(plan["planned_initial_calls"],12)
        self.assertEqual(plan["budget"]["max_opinion_words"],75)
        self.assertEqual(plan["budget"]["challenge_rounds"],0)

    def test_private_new_output(self):
        with tempfile.TemporaryDirectory() as d:
            output=pathlib.Path(d)/"ui.html"
            self.assertEqual(ui.main(["--output",str(output)]),0)
            if ui.os.name=="posix": self.assertEqual(output.stat().st_mode & 0o777,0o600)
            before=output.read_bytes()
            self.assertEqual(ui.main(["--output",str(output)]),2)
            self.assertEqual(output.read_bytes(),before)
