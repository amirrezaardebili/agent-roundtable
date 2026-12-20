import pathlib, subprocess, tempfile, unittest, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
class ScopeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=pathlib.Path(self.tmp.name)
        self.git("init","-q")
        (self.root/"app.py").write_text("old")
        (self.root/"other.py").write_text("old")
        self.git("add",".")
        self.git("-c","user.name=Fixture","-c","user.email=fixture@example.invalid","commit","-qm","fixture")
    def git(self,*args):
        subprocess.run(["git","-C",str(self.root),*args],check=True,capture_output=True)
    def check(self,*args):
        return subprocess.run([sys.executable,str(ROOT/"checks/scope.py"),"--project",str(self.root),*args],capture_output=True,text=True)
    def test_allowed(self):
        (self.root/"app.py").write_text("new")
        self.assertEqual(self.check("--allow","app.py").returncode,0)
    def test_outside_scope(self):
        (self.root/"other.py").write_text("new")
        self.assertEqual(self.check("--allow","app.py").returncode,10)
    def test_untracked_and_staged(self):
        (self.root/"other.py").write_text("new");self.git("add","other.py")
        (self.root/"extra.py").write_text("new")
        r=self.check("--allow","app.py")
        self.assertEqual(r.returncode,10)
        self.assertIn("extra.py",r.stdout);self.assertIn("other.py",r.stdout)
    def test_invalid_allow(self):
        self.assertEqual(self.check("--allow","../").returncode,2)
