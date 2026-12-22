import os, pathlib, subprocess, tempfile, unittest, sys, json
SCRIPT = pathlib.Path(__file__).resolve().parents[1]/'plugins/agent-roundtable/skills/scope-gate/scripts/scope-baseline.py'
class ScopeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.base=pathlib.Path(self.tmp.name).resolve()
        self.root=self.base/'repo'; self.root.mkdir(); self.baseline=self.base/'before.json'
        self.git('init','-q'); self.git('config','user.email','fixture@example.invalid'); self.git('config','user.name','Fixture')
        (self.root/'src').mkdir(); (self.root/'docs').mkdir()
        self.put('src/amount.ts','const total = 1;\n'); self.put('docs/owner.txt','original\n')
        self.git('add','.'); self.git('commit','-qm','fixture')
        self.put('docs/owner.txt','owner work\n'); self.put('scratch.txt','owner note\n')
    def git(self,*args):
        return subprocess.check_output(['git','-C',str(self.root),*args],stderr=subprocess.PIPE)
    def put(self,p,text):
        (self.root/p).write_text(text)
    def run_cli(self,command,*extra):
        r=subprocess.run([sys.executable,'-B',str(SCRIPT),command,'--project',str(self.root),'--baseline',str(self.baseline),*extra],capture_output=True,text=True)
        return r.returncode, json.loads(r.stdout)
    def snapshot(self):
        code,_=self.run_cli('snapshot'); self.assertEqual(code,0)
    def check(self):
        return self.run_cli('check','--allow','src/amount.ts')
    def test_preserve_existing_dirty_files(self):
        self.snapshot(); self.put('src/amount.ts','const total = 2;\n')
        code,result=self.check(); self.assertEqual(code,0); self.assertEqual(result['changed'],['src/amount.ts']); self.assertEqual(result['preserved_dirty'],2)
    def test_same_status_tracked_content_drift(self):
        self.snapshot(); before=self.git('status','--porcelain'); self.put('docs/owner.txt','different owner work\n'); self.assertEqual(before,self.git('status','--porcelain'))
        code,result=self.check(); self.assertEqual(code,10); self.assertEqual(result['outside_scope'],['docs/owner.txt'])
    def test_same_status_untracked_content_drift(self):
        self.snapshot(); before=self.git('status','--porcelain'); self.put('scratch.txt','different owner note\n'); self.assertEqual(before,self.git('status','--porcelain'))
        code,result=self.check(); self.assertEqual(code,10); self.assertEqual(result['outside_scope'],['scratch.txt'])
    def test_index_only_drift(self):
        self.snapshot(); self.git('add','docs/owner.txt')
        code,result=self.check(); self.assertEqual(code,10); self.assertEqual(result['outside_scope'],['docs/owner.txt'])
    def test_missing_or_head_changed_is_incomplete(self):
        code,result=self.check(); self.assertEqual(code,2); self.assertEqual(result['status'],'INCOMPLETE')
        self.snapshot(); self.git('commit','--allow-empty','-qm','new head')
        code,result=self.check(); self.assertEqual(code,2); self.assertEqual(result['status'],'INCOMPLETE')
    def test_different_worktree_is_incomplete(self):
        self.snapshot(); other=self.base/'other'; self.git('worktree','add','--detach',str(other))
        self.root=other; code,result=self.check(); self.assertEqual(code,2); self.assertEqual(result['status'],'INCOMPLETE')
    def test_new_untracked_offscope(self):
        self.snapshot(); self.put('new.txt','not allowed\n')
        code,result=self.check(); self.assertEqual(code,10); self.assertEqual(result['outside_scope'],['new.txt'])
    def test_no_ignored_scope_claim(self):
        self.put('.gitignore','ignored.txt\n'); self.snapshot(); self.put('ignored.txt','unchecked\n')
        code,result=self.check(); self.assertEqual(code,0); self.assertIn('ignored files',result['limitations'])
    def test_review_does_not_mutate_owner_index_or_worktree(self):
        before=self.git('status','--porcelain'); idx=self.git('ls-files','--stage')
        note=(self.root/'docs/owner.txt').read_bytes()
        self.snapshot(); self.assertEqual(self.check()[0],0)
        self.assertEqual(before,self.git('status','--porcelain')); self.assertEqual(idx,self.git('ls-files','--stage'))
        self.assertEqual(note,(self.root/'docs/owner.txt').read_bytes())
    def test_skip_worktree_is_incomplete(self):
        self.git('update-index','--skip-worktree','src/amount.ts')
        code,result=self.run_cli('snapshot'); self.assertEqual(code,2)
    def test_untrusted_baseline_permissions_rejected(self):
        self.snapshot(); self.baseline.chmod(0o644)
        code,result=self.check(); self.assertEqual(code,2)
    def test_snapshot_refuses_project_destination(self):
        self.baseline=self.root/'baseline.json'
        code,result=self.run_cli('snapshot'); self.assertEqual(code,2)
        self.assertFalse(self.baseline.exists())
    def test_insecure_parent_rejected(self):
        self.base.chmod(0o755)
        try:
            code,result=self.run_cli('snapshot')
            self.assertEqual(code,2)
        finally: self.base.chmod(0o700)
    def test_hardlinked_dirty_file_rejected(self):
        self.put('new.txt','synthetic owner work')
        os.link(self.root/'new.txt',self.base/'other-file')
        self.assertEqual(self.run_cli('snapshot')[0],2)
    def test_unsafe_git_environment_is_ignored(self):
        from unittest.mock import patch
        with patch.dict(os.environ,{"GIT_DIR":"/not/a/git/dir","GIT_INDEX_FILE":"/not/an/index"}):
            self.snapshot()
            self.assertEqual(self.check()[0],0)
class UnsupportedPlatformTests(unittest.TestCase):
    def test_unsupported_platform_refuses_without_writes(self):
        with tempfile.TemporaryDirectory() as d:
            baseline=pathlib.Path(d)/"before.json"
            r=subprocess.run([sys.executable,"-B",str(SCRIPT),"snapshot","--project",d,"--baseline",str(baseline)],capture_output=True,text=True)
            self.assertEqual(r.returncode,2)
            self.assertEqual(json.loads(r.stdout)["status"],"INCOMPLETE")
            self.assertFalse(baseline.exists())
# Select the applicable platform suite; the other platform's behavior is
# verified separately by the native CI matrix, not counted as a skipped check.
if os.name=="posix" and hasattr(os,"O_NOFOLLOW"):
    del UnsupportedPlatformTests
else:
    del ScopeTests
if __name__=='__main__': unittest.main()
