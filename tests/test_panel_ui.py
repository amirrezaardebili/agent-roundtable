import importlib.util
import pathlib
import sys
import tempfile
import textwrap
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

    def test_optional_policy_fields_and_preview_disclosure(self):
        self.assertEqual(ui.panel_policy(False,False,""),{})
        self.assertEqual(ui.panel_policy(True,True,"1200"),
                         {"blind_peer_review":True,"structured_evidence":True,"max_reported_tokens":1200})
        for bad in ("0","-1","1.5","１２","a"," "*3+"1", "9"*20):
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                ui.panel_policy(True,False,bad)
        config={**raw(),**ui.panel_policy(True,True,"1200")}
        with patch.object(ui.council,"validate_config",return_value={**ui.checked_panel(raw(),"Synthetic"),**ui.panel_policy(True,True,"1200")}), patch.object(ui.council,"ask_provider",side_effect=AssertionError("offline")):
            for lang in ui.LANGUAGES:
                loc=ui.PanelLanguage(lang);preview=ui.preview_panel(config,"Synthetic",lang=lang)
                self.assertIn(loc.text("preview_blind",value=loc.text("yes")),preview)
                self.assertIn(loc.text("preview_evidence",value=loc.text("yes")),preview)
                self.assertIn(loc.text("preview_reported",tokens="1200"),preview)
                self.assertIn(loc.text("preview_policy_limits"),preview)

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


    def test_private_html_export_offline_inert_and_redacted(self):
        keys={"openai":"test-key-1","anthropic":"test-key-2"}
        calls=[]
        def fake(role,*args):
            calls.append(role["role"])
            return "<script>bad()</script> https://example.invalid test-key-1"
        _,result=ui.run_panel_result(raw(),"Synthetic",keys,confirmed=True,ask=fake)
        with tempfile.TemporaryDirectory() as d:
            output=pathlib.Path(d)/"report.html"
            with patch.object(ui.council,"ask_provider",side_effect=AssertionError("network forbidden during export")):
                try:
                    ui.export_report(result,output)
                except ValueError as error:
                    self.fail("Private HTML export should accept a valid result: "+str(error))
            html=output.read_text()
            self.assertEqual(calls,["First","Second","Chair"])
            self.assertIn("Content-Security-Policy",html)
            self.assertIn("default-src 'none'",html)
            self.assertIn("&lt;script&gt;bad()&lt;/script&gt;",html)
            self.assertNotIn("<script>bad()</script>",html)
            self.assertNotIn('href="https://example.invalid"',html)
            self.assertNotIn("test-key-1",html)
            self.assertIn("[REDACTED]",html)
            self.assertIn("First",html)
            self.assertIn("3 / 3",html)
            if os.name=="posix": self.assertEqual(output.stat().st_mode & 0o777,0o600)
            with self.assertRaises((ValueError,OSError)): ui.export_report(result,output)
            self.assertEqual(output.read_text(),html)

    def test_html_export_refuses_unsafe_destinations_and_credential_patterns(self):
        keys={"openai":"test-key-1","anthropic":"test-key-2"}
        _,result=ui.run_panel_result(raw(),"Synthetic",keys,confirmed=True,ask=lambda *a:"Fictional opinion")
        with tempfile.TemporaryDirectory() as d:
            root=pathlib.Path(d)
            repo=root/"repo";repo.mkdir();(repo/".git").mkdir();(repo/".git"/"HEAD").write_text("ref: refs/heads/main")
            for path in (repo/"result.html",root/"missing"/"result.html",root/"result.txt"):
                with self.assertRaises(ValueError): ui.export_report(result,path)
                self.assertFalse(path.exists())
            target=root/"existing.html";target.write_text("unchanged")
            if os.name=="posix":
                link=root/"linked.html";link.symlink_to(target)
                with self.assertRaises((ValueError,OSError)): ui.export_report(result,link)
                self.assertEqual(target.read_text(),"unchanged")
            report={**result,"verdict":"sk-"+"A"*32}
            unsafe=root/"unsafe.html"
            with self.assertRaises(ValueError):ui.export_report(report,unsafe)
            self.assertFalse(unsafe.exists())


    def test_review_gate_needs_current_preview_and_both_consents(self):
        gate=ui.ReviewGate()
        config=raw()
        gate.remember(config,"Fictional choice")
        self.assertTrue(gate.ready(config,"Fictional choice",True,True))
        self.assertFalse(gate.ready(config,"Other choice",True,True))
        self.assertFalse(gate.ready({**config,"rounds":1},"Fictional choice",True,True))
        self.assertFalse(gate.ready(config,"Fictional choice",False,True))
        self.assertFalse(gate.ready(config,"Fictional choice",True,False))
        gate.invalidate()
        self.assertFalse(gate.ready(config,"Fictional choice",True,True))
        gate.remember(config,"Fictional choice")
        self.assertTrue(gate.ready(config,"Fictional choice",True,True))


    def test_modal_mutations_refuse_without_provider_requests(self):
        for mutation in ("topic","panel","key","consent","invalidate_and_remember"):
            with self.subTest(mutation=mutation):
                gate=ui.ReviewGate()
                state={"raw":raw(),"topic":"Synthetic","keys":{"openai":"test-key-1","anthropic":"test-key-2"},"consents":(True,True)}
                gate.remember(state["raw"],state["topic"])
                snapshot=lambda:(state["raw"],state["topic"])
                keys=lambda:state["keys"]
                consents=lambda:state["consents"]
                def confirm():
                    self.assertTrue(gate.confirming)
                    if mutation=="topic": state["topic"]="Changed"
                    elif mutation=="panel": state["raw"]["moderator"]["model"]="changed"
                    elif mutation=="key": state["keys"]["openai"]="replacement"
                    elif mutation=="consent": state["consents"]=(True,False)
                    else:
                        gate.invalidate();gate.remember(state["raw"],state["topic"])
                    return True
                with patch.object(ui.council,"ask_provider",side_effect=AssertionError("no requests during confirmation")):
                    with self.assertRaises(ValueError):
                        gate.authorize(snapshot,keys,consents,confirm)
                self.assertFalse(gate.confirming)
                self.assertIsNone(gate.pending)

    def test_modal_reentrancy_fails_closed(self):
        gate=ui.ReviewGate(); config=raw()
        gate.remember(config,"Synthetic")
        snapshot=lambda:(config,"Synthetic")
        keys=lambda:{"openai":"test-key-1","anthropic":"test-key-2"}
        consents=lambda:(True,True)
        def confirm():
            with self.assertRaises(ValueError):
                gate.authorize(snapshot,keys,consents,lambda:self.fail("nested confirmation forbidden"))
            return True
        with self.assertRaises(ValueError):
            gate.authorize(snapshot,keys,consents,confirm)
        self.assertFalse(gate.confirming)
        self.assertIsNone(gate.pending)

    def test_modal_one_exact_snapshot_is_consumed_only_when_confirmed(self):
        gate=ui.ReviewGate();config=raw();entered={"openai":"test-key-1","anthropic":"test-key-2"}
        gate.remember(config,"Synthetic")
        snapshot=lambda:(config,"Synthetic")
        keys=lambda:entered
        consents=lambda:(True,True)
        self.assertIsNone(gate.authorize(snapshot,keys,consents,lambda:False))
        self.assertFalse(gate.confirming)
        approved=gate.authorize(snapshot,keys,consents,lambda:True)
        self.assertFalse(gate.confirming)
        self.assertIsNone(gate.pending)
        config["moderator"]["model"]="changed";entered["openai"]="replacement"
        approved_config,approved_topic,approved_keys=approved
        self.assertEqual(approved_config["moderator"]["model"],"test-c")
        self.assertEqual(approved_topic,"Synthetic")
        self.assertEqual(approved_keys["openai"],"test-key-1")
        calls=[]
        def fake(role,*args):calls.append(role["role"]);return "Fictional response"
        ui.run_panel_result(approved_config,approved_topic,approved_keys,confirmed=True,ask=fake)
        self.assertEqual(calls,["First","Second","Chair"])
        with self.assertRaises(ValueError):
            gate.authorize(snapshot,keys,consents,lambda:self.fail("consumed preview cannot start again"))

    def test_localized_preview_preserves_exact_payload_and_is_offline(self):
        expected={"en":"OFFLINE PREVIEW","fa":"پیش‌نمایش آفلاین","ar":"معاينة دون اتصال","zh-CN":"离线预览","hi":"ऑफ़लाइन पूर्वावलोकन"}
        with patch.object(ui.council,"ask_provider",side_effect=AssertionError("no requests")):
            for lang,heading in expected.items():
                with self.subTest(lang=lang):
                    preview=ui.preview_panel(raw(),"Fictional choice",lang=lang)
                    self.assertIn(heading,preview)
                    self.assertIn("Fictional choice",preview)
                    self.assertIn("openai / test-a",preview)
                    self.assertIn("anthropic / test-b",preview)
                    self.assertIn("deepseek / test-z",preview)
        self.assertEqual(ui.preview_panel(raw(),"Fictional choice"),ui.preview_panel(raw(),"Fictional choice",lang="en"))

    def test_language_switch_invalidates_gate_without_mutating_payload(self):
        gate=ui.ReviewGate();config=raw()
        gate.remember(config,"Synthetic")
        before=json.dumps(config,sort_keys=True)
        locale=ui.PanelLanguage()
        self.assertEqual(locale.code,"en")
        self.assertTrue(gate.ready(config,"Synthetic",True,True))
        locale.switch("fa",gate)
        self.assertEqual(locale.code,"fa")
        self.assertTrue(locale.rtl)
        self.assertFalse(gate.ready(config,"Synthetic",True,True))
        self.assertEqual(json.dumps(config,sort_keys=True),before)
        with self.assertRaises(ValueError):locale.switch("unknown",gate)
        self.assertEqual(locale.code,"fa")
        locale.switch("hi",gate)
        self.assertFalse(locale.rtl)

    def test_five_language_message_catalog_and_safety_labels(self):
        from string import Formatter
        self.assertEqual(set(ui.LANGUAGES),{"en","fa","ar","zh-CN","hi"})
        baseline=set(ui.MESSAGES["en"])
        for lang,messages in ui.MESSAGES.items():
            self.assertEqual(set(messages),baseline)
            for key,value in messages.items():
                self.assertTrue(value.strip())
                fields=lambda s:set(name for _,name,_,_ in Formatter().parse(s) if name)
                self.assertEqual(fields(value),fields(ui.MESSAGES["en"][key]),(lang,key))
        # Distinct explicit approvals, not vague one-click consent.
        for lang in ui.LANGUAGES:
            local=ui.PanelLanguage(lang)
            self.assertNotEqual(local.text("consent_topic"),local.text("consent_share"))
            self.assertTrue(local.text("consent_topic").strip())
            self.assertTrue(local.text("consent_share").strip())
            self.assertTrue(local.text("confirm_run_body").strip())

    def test_headless_window_locale_selection_preserves_fields_and_reconsent(self):
        # Exercise the actual launch wiring with small inert Tk stand-ins.
        # This is a callback/field test, not a native rendering assertion.
        import types
        widgets=[]
        class Var:
            def __init__(self,value=None):self.value=value;self.traces=[]
            def get(self):return self.value
            def set(self,value):
                self.value=value
                for callback in self.traces:callback()
            def trace_add(self,mode,callback):self.traces.append(callback)
        class Widget:
            def __init__(self,parent=None,**options):
                self.parent=parent;self.options=options;self.bindings={};widgets.append(self)
            def configure(self,**options):self.options.update(options)
            def grid(self,**options):pass
            def pack(self,**options):pass
            def columnconfigure(self,*args,**kwargs):pass
            def rowconfigure(self,*args,**kwargs):pass
            def bind(self,event,callback):self.bindings[event]=callback
            def focus_set(self):pass
            def create_window(self,*args,**kwargs):return 1
            def yview(self,*args):pass
            def set(self,*args):pass
            def add(self,*args,**kwargs):pass
            def tab(self,*args,**kwargs):pass
            def select(self,*args,**kwargs):pass
            def tag_configure(self,*args,**kwargs):pass
            def tag_add(self,*args,**kwargs):pass
            def lookup(self,*args):return "white"
        class Text(Widget):
            def __init__(self,*args,**kwargs):
                super().__init__(*args,**kwargs);self.value="";self.modified=False
            def delete(self,*args):self.value=""
            def insert(self,index,value):self.value+=value
            def get(self,*args):return self.value
            def edit_modified(self,value=None):
                if value is None:return self.modified
                self.modified=value
        classes={name:type(name,(Widget,),{}) for name in ("Frame","Label","Button","Checkbutton","LabelFrame","Combobox","Scrollbar","Notebook","Entry","Spinbox","Style")}
        tester=self
        class Root(Widget):
            def title(self,value):self.window_title=value
            def geometry(self,*args):pass
            def minsize(self,*args):pass
            def protocol(self,*args):pass
            def mainloop(self):
                entries=[w for w in widgets if isinstance(w,classes["Entry"])]
                masked=[w for w in entries if w.options.get("show")=="*"]
                tester.assertEqual(len(masked),5)
                normal=[w for w in entries if w not in masked]
                # Row creation order is role entry then exact model entry.
                for index,model in ((1,"exact-model-one"),(3,"exact-model-two"),(17,"exact-model-moderator")):
                    normal[index].options["textvariable"].set(model)
                for widget,value in zip(masked,("mock-key-a","mock-key-b","","","")):
                    widget.options["textvariable"].set(value)
                texts=[w for w in widgets if isinstance(w,Text)]
                topic,preview,_result=texts
                topic.insert("1.0","Public test topic")
                button=lambda key:next(w for w in widgets if isinstance(w,classes["Button"]) and w.options.get("text")==ui.MESSAGES["en"][key])
                preview_button=button("preview_action")
                run_button=button("run_action")
                preview_button.options["command"]()
                tester.assertIn("openai / exact-model-one",preview.value)
                tester.assertIn("anthropic / exact-model-two",preview.value)
                consent_labels={textwrap.fill(ui.MESSAGES["en"][k],width=74,break_long_words=False,break_on_hyphens=False)
                                for k in ("consent_topic","consent_share")}
                consents=[w for w in widgets if isinstance(w,classes["Checkbutton"]) and w.options.get("text") in consent_labels]
                tester.assertEqual(len(consents),2)
                for widget in consents:widget.options["variable"].set(True)
                tester.assertEqual(run_button.options["state"],"normal")
                policy_toggle=lambda key:next(w for w in widgets if isinstance(w,classes["Checkbutton"]) and w.options.get("text")==ui.MESSAGES["en"][key])
                blind=policy_toggle("blind_review")
                evidence=policy_toggle("structured_evidence")
                ceiling=next(w.options["textvariable"] for w in normal if w.parent.options.get("text")==ui.MESSAGES["en"]["review_policy"])
                for var,value in ((blind.options["variable"],True),(evidence.options["variable"],True),(ceiling,"1200")):
                    var.set(value)
                    tester.assertEqual(run_button.options["state"],"disabled")
                    tester.assertTrue(all(w.options["variable"].get() is False for w in consents))
                    preview_button.options["command"]()
                    for widget in consents:widget.options["variable"].set(True)
                    tester.assertEqual(run_button.options["state"],"normal")
                tester.assertIn("1200",preview.value)
                run_button.options["command"]()  # Decline the final modal; no provider calls.
                tester.assertEqual(len(confirmations),1)
                local=ui.PanelLanguage()
                tester.assertIn(local.text("preview_blind",value=local.text("yes")),confirmations[0])
                tester.assertIn(local.text("preview_reported",tokens="1200"),confirmations[0])
                tester.assertIn(local.text("preview_policy_limits"),confirmations[0])
                selector=next(w for w in widgets if w.options.get("values")==tuple(ui.LANGUAGES.values()))
                selector.options["textvariable"].set(ui.LANGUAGES["fa"])
                selector.bindings["<<ComboboxSelected>>"](None)
                tester.assertEqual(run_button.options["state"],"disabled")
                tester.assertTrue(all(w.options["variable"].get() is False for w in consents))
                tester.assertEqual([w.options["textvariable"].get() for w in masked][:2],["mock-key-a","mock-key-b"])
                tester.assertEqual(self.window_title,ui.MESSAGES["fa"]["window_title"])
                tester.assertIn("پیش‌نمایش",preview.value)
                preview_button.options["command"]()
                tester.assertIn("پیش‌نمایش آفلاین",preview.value)
                tester.assertIn("openai / exact-model-one",preview.value)
                tester.assertIn("anthropic / exact-model-two",preview.value)
                tester.assertIn("Public test topic",preview.value)
                tester.assertEqual(run_button.options["state"],"disabled")
        tk=types.ModuleType("tkinter");tk.Tk=Root;tk.StringVar=lambda value="":Var(value);tk.BooleanVar=lambda value=False:Var(value);tk.Canvas=Widget
        ttk=types.ModuleType("tkinter.ttk")
        for name,value in classes.items():setattr(ttk,name,value)
        dialogs=types.ModuleType("tkinter.messagebox");files=types.ModuleType("tkinter.filedialog")
        confirmations=[]
        dialogs.askyesno=lambda title,body,**kwargs:confirmations.append(body) or False
        scroll=types.ModuleType("tkinter.scrolledtext");scroll.ScrolledText=Text
        tk.ttk=ttk;tk.messagebox=dialogs;tk.filedialog=files
        validator=ui.council.validate_config
        def validate_with_policy(data):
            base={k:v for k,v in data.items() if k not in {"blind_peer_review","structured_evidence","max_reported_tokens"}}
            return {**validator(base),**{k:v for k,v in data.items() if k not in base}}
        with patch.dict(sys.modules,{"tkinter":tk,"tkinter.ttk":ttk,"tkinter.messagebox":dialogs,"tkinter.filedialog":files,"tkinter.scrolledtext":scroll}), patch.object(ui.council,"ask_provider",side_effect=AssertionError("provider must not be called")), patch.object(ui.council,"validate_config",side_effect=validate_with_policy):
            self.assertEqual(ui.launch(),0)
