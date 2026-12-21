import importlib.util
import pathlib
import sys
import tempfile
import json
import os
import unittest
from unittest.mock import patch

ROOT=pathlib.Path(__file__).resolve().parents[1]
SCRIPTS=ROOT/"plugins/agent-roundtable/skills/multi-model-council/scripts"
sys.path.insert(0,str(SCRIPTS))
spec=importlib.util.spec_from_file_location("panel_ui", SCRIPTS/"panel-ui.py")
ui=importlib.util.module_from_spec(spec);spec.loader.exec_module(ui)

def raw():
    return {"participants":[{"role":"First","provider":"openai","model":"test-a","enabled":True},
                            {"role":"Second","provider":"anthropic","model":"test-b","enabled":True},
                            {"role":"Disabled","provider":"deepseek","model":"test-z","enabled":False}],
            "moderator":{"role":"Chair","provider":"openai","model":"test-c"},
            "rounds":0,"max_output_tokens":256,"max_calls":3,"mode":"debate"}

class PanelUiTests(unittest.TestCase):
    def test_preview_offline_and_disabled(self):
        with patch.object(ui.council,"ask_provider",side_effect=AssertionError("network not allowed")):
            preview=ui.preview_panel(raw(),"Fictional choice")
        self.assertIn("3",preview)
        self.assertIn("Disabled",preview)
        self.assertIn("Fictional choice",preview)

    def test_required_consent_and_key_validation(self):
        def forbidden(*args): self.fail("no request allowed")
        for consent,keys in ((False,{"openai":"test-key-1","anthropic":"test-key-2"}),
                             (True,{"openai":"test-key-1"})):
            with self.assertRaises(ValueError):
                ui.run_panel(raw(),"Synthetic",keys,confirmed=consent,ask=forbidden)

    def test_actual_fake_engine_and_redaction(self):
        keys={"openai":"test-key-1","anthropic":"test-key-2","deepseek":"unused-key"}
        calls=[]
        def fake(role,system,prompt,limit,passed):
            calls.append(role["role"])
            self.assertNotIn("DEEPSEEK_API_KEY",passed)
            return "Fake echo test-key-1 and unused-key"
        text=ui.run_panel(raw(),"Synthetic",keys,confirmed=True,ask=fake)
        self.assertEqual(calls,["First","Second","Chair"])
        self.assertNotIn("test-key-1",text)
        self.assertNotIn("unused-key",text)
        self.assertIn("[REDACTED]",text)
        self.assertIn("Disabled",text)

    def test_secret_in_topic_or_labels_refused_before_request(self):
        keys={"openai":"test-key-1","anthropic":"test-key-2"}
        def forbidden(*args): self.fail("no request allowed")
        for topic,data in (("do test-key-1",raw()),("Synthetic",{**raw(),"moderator":{"role":"test-key-1","provider":"openai","model":"test-c"}})):
            with self.assertRaises(ValueError):
                ui.run_panel(data,topic,keys,confirmed=True,ask=forbidden)

    def test_preflight_names_missing_key_without_changes(self):
        keys={"openai":"test-key-1","deepseek":"unused-key"}
        before=dict(keys)
        with patch.object(ui.council,"ask_provider",side_effect=AssertionError("network not allowed")):
            with self.assertRaisesRegex(ValueError,"anthropic"):
                ui.preflight_panel(raw(),"Synthetic",keys)
        self.assertEqual(keys,before)

    def test_private_export_and_visual_renderer(self):
        keys={"openai":"test-key-1","anthropic":"test-key-2"}
        _,result=ui.run_panel_result(raw(),"Synthetic",keys,confirmed=True,ask=lambda *a:"Echo test-key-1")
        with tempfile.TemporaryDirectory() as d:
            output=pathlib.Path(d)/"report.json"
            ui.export_report(result,output)
            if os.name=="posix": self.assertEqual(output.stat().st_mode & 0o777, 0o600)
            data=json.loads(output.read_text())
            self.assertEqual(data["attempted_calls"],3)
            self.assertIn("disabled",{r["state"] for r in data["roster"]})
            self.assertNotIn("test-key-1",output.read_text())
            with self.assertRaises((ValueError,OSError)): ui.export_report(result,output)
            git_dir=pathlib.Path(d)/"repo";git_dir.mkdir();(git_dir/".git").mkdir();(git_dir/".git"/"HEAD").write_text("ref: refs/heads/main")
            with self.assertRaises(ValueError):ui.export_report(result,git_dir/"report.json")
            viewer_path=ROOT/"plugins/agent-roundtable/skills/roundtable/scripts/render-report.py"
            viewer_spec=importlib.util.spec_from_file_location("viewer",viewer_path)
            viewer=importlib.util.module_from_spec(viewer_spec);viewer_spec.loader.exec_module(viewer)
            html=viewer.render(data)
            self.assertIn("Disabled",html)
            self.assertIn("First",html)
            self.assertIn("3 / 3",html)
