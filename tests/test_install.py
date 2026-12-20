import pathlib, subprocess, sys, tempfile, unittest, json
ROOT=pathlib.Path(__file__).resolve().parents[1]
class InstallTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=pathlib.Path(self.tmp.name)/"project"
        self.root.mkdir()
    def run_installer(self,*args):
        return subprocess.run([sys.executable,str(ROOT/"install.py"),"--project",str(self.root),*args],capture_output=True,text=True)
    def test_dry_run_does_not_write(self):
        self.assertEqual(self.run_installer().returncode,0)
        self.assertEqual(list(self.root.iterdir()),[])
    def test_install_idempotent_and_remove(self):
        (self.root/"AGENTS.md").write_text("existing")
        self.assertEqual(self.run_installer("--apply").returncode,0)
        p=self.root/".codex/agents/roundtable_cto.toml"
        self.assertTrue(p.is_file())
        self.assertTrue((self.root/".agent-roundtable/checks/scope.py").is_file())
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
if __name__=="__main__":unittest.main()
