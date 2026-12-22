import pathlib, subprocess, sys, tempfile, unittest, json, hashlib, stat, importlib.util, contextlib, io
from types import SimpleNamespace
from unittest.mock import patch
ROOT=pathlib.Path(__file__).resolve().parents[1]
class InstallTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=pathlib.Path(self.tmp.name).resolve()/"project"
        self.root.mkdir()
    def run_installer(self,*args):
        return subprocess.run([sys.executable,str(ROOT/"install.py"),"--project",str(self.root),*args],capture_output=True,text=True)
    def test_quality_checks_install_remove_preserves_owner(self):
        names=("evidence_common.py","security_evidence.py","capability_doctor.py","report_evidence.py")
        self.assertEqual(self.run_installer("--apply").returncode,0)
        for name in names:
            self.assertTrue((self.root/".agent-roundtable/checks"/name).is_file())
        for name in ("docs_gate.py","release_evidence.py"):
            self.assertFalse((self.root/".agent-roundtable/checks"/name).exists())
        self.assertEqual(self.run_installer("--apply").returncode,0)
        result=subprocess.run([sys.executable,str(self.root/".agent-roundtable/checks/security_evidence.py")],input="{}",capture_output=True,text=True)
        self.assertEqual(result.returncode,2)
        self.assertIn("UNKNOWN",result.stdout)
        self.assertEqual(self.run_installer("--remove","--apply").returncode,0)
        self.assertTrue(all(not (self.root/".agent-roundtable/checks"/name).exists() for name in names))
    def test_dry_run_does_not_write(self):
        self.assertEqual(self.run_installer().returncode,0)
        self.assertEqual(list(self.root.iterdir()),[])
    def test_install_idempotent_and_remove(self):
        (self.root/"AGENTS.md").write_text("existing")
        self.assertEqual(self.run_installer("--apply").returncode,0)
        p=self.root/".codex/agents/roundtable_cto.toml"
        self.assertTrue(p.is_file())
        self.assertTrue((self.root/".agent-roundtable/checks/scope.py").is_file())
        self.assertTrue((self.root/".agents/skills/scope-gate/scripts/scope-baseline.py").is_file())
        self.assertTrue((self.root/".agents/skills/scope-gate/vale/.vale.ini").is_file())
        self.assertTrue((self.root/".agents/skills/multi-model-council/scripts/council.py").is_file())
        self.assertTrue((self.root/".agents/skills/database-gate/scripts/check-review.py").is_file())
        self.assertTrue((self.root/".codex/agents/roundtable_database_architect.toml").is_file())
        self.assertTrue((self.root/".codex/agents/roundtable_competitor_analyst.toml").is_file())
        self.assertTrue((self.root/".agents/skills/capability-selection/SKILL.md").is_file())
        self.assertTrue((self.root/".agents/skills/marketing-gate/scripts/check-review.py").is_file())
        example=self.root/".agents/skills/database-gate/example.json"
        result=subprocess.run([sys.executable,str(self.root/".agents/skills/database-gate/scripts/check-review.py")],input=example.read_text(),capture_output=True,text=True)
        self.assertEqual(result.returncode,0)
        self.assertIn("not verification or release approval",result.stdout)
        self.assertEqual(self.run_installer("--apply").returncode,0)
        self.assertEqual(self.run_installer("--remove","--apply").returncode,0)
        self.assertFalse(p.exists())
        self.assertEqual((self.root/"AGENTS.md").read_text(),"existing")
    def test_generated_python_cache_not_installed(self):
        cache = ROOT/"plugins/agent-roundtable/skills/multi-model-council/scripts/__pycache__"
        cache.mkdir(exist_ok=True)
        generated = cache/"roundtable-test-generated.pyc"
        self.assertFalse(generated.exists())
        generated.write_bytes(b"synthetic cache artifact")
        self.addCleanup(generated.unlink)
        self.assertEqual(self.run_installer("--apply").returncode, 0)
        self.assertFalse(list((self.root/".agents").rglob("*.pyc")))
        self.assertFalse(list((self.root/".agents").rglob("__pycache__")))
    def test_optional_routing_is_previewed_and_owned_only_if_created(self):
        preview=self.run_installer("--enable-routing")
        self.assertEqual(preview.returncode,0)
        self.assertIn("ADD AGENTS.md",preview.stdout)
        self.assertFalse((self.root/"AGENTS.md").exists())
        self.assertEqual(self.run_installer("--enable-routing","--apply").returncode,0)
        instructions=self.root/"AGENTS.md"
        self.assertIn("میزگرد:",instructions.read_text())
        self.assertIn("ROUND_TABLE_RULES.md",instructions.read_text())
        record=json.loads((self.root/".agent-roundtable/installed.json").read_text())
        self.assertIn("AGENTS.md",record["files"])
        self.assertEqual(self.run_installer("--apply").returncode,0)
        self.assertEqual(self.run_installer("--remove","--apply").returncode,0)
        self.assertFalse(instructions.exists())
    def test_optional_routing_preserves_existing_instructions(self):
        instructions=self.root/"AGENTS.md"
        instructions.write_text("Existing owner rules")
        installed=self.run_installer("--enable-routing","--apply")
        self.assertEqual(installed.returncode,0)
        self.assertIn("Existing AGENTS.md preserved",installed.stdout)
        self.assertIn("میزگرد:",installed.stdout)
        self.assertEqual(instructions.read_text(),"Existing owner rules")
        record=json.loads((self.root/".agent-roundtable/installed.json").read_text())
        self.assertNotIn("AGENTS.md",record["files"])
        self.assertEqual(self.run_installer("--remove","--apply").returncode,0)
        self.assertEqual(instructions.read_text(),"Existing owner rules")
    def test_optional_routing_edited_file_preserved(self):
        self.assertEqual(self.run_installer("--enable-routing","--apply").returncode,0)
        instructions=self.root/"AGENTS.md"
        instructions.write_text("Owner edited")
        self.assertNotEqual(self.run_installer("--remove","--apply").returncode,0)
        self.assertEqual(instructions.read_text(),"Owner edited")
    def test_collision_no_other_writes(self):
        p=self.root/".codex/agents/roundtable_cto.toml";p.parent.mkdir(parents=True);p.write_text("custom")
        self.assertNotEqual(self.run_installer("--apply").returncode,0)
        self.assertEqual(p.read_text(),"custom")
        self.assertFalse((self.root/".agents").exists())
    def test_symlink_refused(self):
        outside=pathlib.Path(self.tmp.name)/"outside";outside.mkdir()
        (self.root/".codex").symlink_to(outside,target_is_directory=True)
        self.assertNotEqual(self.run_installer("--apply").returncode,0)
        self.assertEqual(list(outside.iterdir()),[])
    def test_project_with_symlink_ancestor_refused(self):
        alias=self.root.parent/"alias"
        parent=self.root.parent/"actual-parent"
        parent.mkdir()
        project=parent/"nested-project"
        project.mkdir()
        alias.symlink_to(parent,target_is_directory=True)
        result=subprocess.run([sys.executable,"-B",str(ROOT/"install.py"),"--project",str(alias/"nested-project"),"--apply"],capture_output=True,text=True)
        self.assertNotEqual(result.returncode,0)
        self.assertEqual(list(project.iterdir()),[])

    def installer_module(self):
        spec=importlib.util.spec_from_file_location("synthetic_installer",ROOT/"install.py")
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    @contextlib.contextmanager
    def reparse(self, target):
        # Model a Windows junction's actual lstat attributes while retaining
        # the real directory's stat, reads and writes on every platform.
        original=pathlib.Path.lstat
        def lstat(path,*args,**kwargs):
            result=original(path,*args,**kwargs)
            if path==target:
                return SimpleNamespace(st_mode=result.st_mode,
                                       st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)
            return result
        with patch.object(pathlib.Path,"lstat",lstat):
            yield

    def test_reparse_descendant_refused_before_install(self):
        module=self.installer_module()
        codex=self.root/".codex"
        codex.mkdir()
        with self.reparse(codex), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(ValueError):
                module.run(self.root,True,False)
        self.assertEqual(list(codex.iterdir()),[])
        self.assertFalse((self.root/".agents").exists())

    def test_reparse_root_ancestor_refused(self):
        module=self.installer_module()
        with self.reparse(self.root.parent), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(ValueError):
                module.run(self.root,True,False)
        self.assertEqual(list(self.root.iterdir()),[])

    def test_reparse_root_refused(self):
        module=self.installer_module()
        with self.reparse(self.root), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(ValueError):
                module.run(self.root,True,False)
        self.assertEqual(list(self.root.iterdir()),[])

    def test_reparse_state_parent_refused_before_remove(self):
        self.assertEqual(self.run_installer("--apply").returncode,0)
        module=self.installer_module()
        state=self.root/".agent-roundtable/installed.json"
        agent=self.root/".codex/agents/roundtable_cto.toml"
        previous=(state.read_bytes(),agent.read_bytes())
        with self.reparse(state.parent), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(ValueError):
                module.run(self.root,True,True)
        self.assertEqual((state.read_bytes(),agent.read_bytes()),previous)

    def test_reparse_package_roles_parent_refused(self):
        module=self.installer_module()
        with self.reparse(module.BASE/"roles"), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(ValueError):
                module.run(self.root,True,False)
        self.assertEqual(list(self.root.iterdir()),[])

    def test_existing_identical_not_owned(self):
        p=self.root/".codex/agents/roundtable_cto.toml";p.parent.mkdir(parents=True);p.write_bytes((ROOT/"roles/roundtable_cto.toml").read_bytes())
        self.assertEqual(self.run_installer("--apply").returncode,0)
        self.assertEqual(self.run_installer("--remove","--apply").returncode,0)
        self.assertTrue(p.exists())
    def test_changed_file_preserved(self):
        self.assertEqual(self.run_installer("--apply").returncode,0)
        p=self.root/".codex/agents/roundtable_cto.toml";p.write_text("modified")
        self.assertNotEqual(self.run_installer("--remove","--apply").returncode,0)
        self.assertEqual(p.read_text(),"modified")
    def test_state_cannot_claim_edited_owned_file(self):
        self.assertEqual(self.run_installer("--apply").returncode,0)
        agent=self.root/".codex/agents/roundtable_cto.toml"
        other=self.root/".codex/agents/roundtable_backend.toml"
        custom=b"synthetic owner customization"
        agent.write_bytes(custom)
        state=self.root/".agent-roundtable/installed.json"
        record=json.loads(state.read_text())
        record["files"][".codex/agents/roundtable_cto.toml"]=hashlib.sha256(custom).hexdigest()
        state.write_text(json.dumps(record))
        self.assertNotEqual(self.run_installer("--remove","--apply").returncode,0)
        self.assertEqual(agent.read_bytes(),custom)
        self.assertTrue(other.is_file())
        self.assertTrue(state.is_file())
    def test_duplicate_state_keys_refused_without_writes(self):
        self.assertEqual(self.run_installer("--apply").returncode,0)
        state=self.root/".agent-roundtable/installed.json"
        record=json.loads(state.read_text())
        state.write_text('{"format":1,"files":{},"files":'+json.dumps(record["files"])+'}')
        agent=self.root/".codex/agents/roundtable_cto.toml"
        self.assertNotEqual(self.run_installer("--remove","--apply").returncode,0)
        self.assertTrue(agent.is_file())
        self.assertTrue(state.is_file())
    def test_oversized_state_refused_without_writes(self):
        self.assertEqual(self.run_installer("--apply").returncode,0)
        state=self.root/".agent-roundtable/installed.json"
        with state.open("a") as out:
            out.write(" "*(1024*1024+1))
        agent=self.root/".codex/agents/roundtable_cto.toml"
        self.assertNotEqual(self.run_installer("--remove","--apply").returncode,0)
        self.assertTrue(agent.is_file())
        self.assertTrue(state.is_file())
if __name__=="__main__":unittest.main()
