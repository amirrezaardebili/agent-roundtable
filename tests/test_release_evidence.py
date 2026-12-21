import importlib.util
import pathlib
import json
import os
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from contextlib import contextmanager

ROOT = pathlib.Path(__file__).resolve().parents[1]

class ReleaseEvidenceTests(unittest.TestCase):
    def module(self):
        path = ROOT / 'checks/release_evidence.py'
        self.assertTrue(path.is_file(), 'release evidence harness missing')
        spec = importlib.util.spec_from_file_location('release_evidence', path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def fixture(self, m):
        source = {'commit':'a'*40, 'tree_sha256':'b'*64, 'clean':True,
                  'version':'0.9.0', 'tracked_files':220}
        versions = {'python':'3.11.9','node':'v22.1.0','platform':'Darwin','architecture':'arm64','git':'git version 2.49.0'}
        rows = [m.record(name,'PASS',True,'ok') for name in m.REQUIRED]
        rows += [m.record(name,'SKIP',False,'not run') for name in
                 ('local-browser','native-tk-interaction','live-provider','external-scanner','production-load')]
        return source, rows, versions

    def test_strict_receipt_schema_and_scope(self):
        m=self.module()
        src, rows, versions=self.fixture(m)
        self.assertTrue(m.verify(m.receipt(src,rows,versions),src))
        self.assertFalse(m.verify(m.receipt(src,rows,{}),src))
        self.assertFalse(m.verify(m.receipt(src,rows[:-1],versions),src))
        for wrong in ({**rows[0], 'required':False}, {**rows[0], 'required':1},
                      {**rows[0], 'status':'MAYBE'}, {**rows[0], 'detail':None}):
            self.assertFalse(m.verify(m.receipt(src,[wrong,*rows[1:]],versions),src))
        self.assertFalse(m.verify(m.receipt(src,rows+[m.record('unknown','PASS',False,'ok')],versions),src))
        self.assertFalse(m.verify(m.receipt(src,rows,{**versions,'node':'unknown'}),src))
        self.assertIn('docs-gate',m.REQUIRED)

    def test_receipt_rejects_duplicate_json_keys_and_nonfinite(self):
        m=self.module()
        for raw in (b'{"format":1,"format":1}',b'{"number":NaN}',b'{"number":1.0}'):
            with self.assertRaises(ValueError):
                m.parse_receipt(raw)

    def test_browser_scope_and_ambiguous_cli(self):
        m=self.module()
        src, rows, versions=self.fixture(m)
        self.assertFalse(m.verify(m.receipt(src,rows,versions),src,require_browser=True))
        rows=[{**r,'required':True,'status':'PASS'} if r['name']=='local-browser' else r for r in rows]
        self.assertTrue(m.verify(m.receipt(src,rows,versions),src,require_browser=True))
        with patch('sys.argv',['release_evidence.py','--browser','--verify','unused.json']):
            with self.assertRaises(SystemExit):
                m.main()

    def test_missing_and_stale_evidence_never_pass(self):
        m = self.module()
        source,checks,versions = self.fixture(m)
        report = m.receipt(source, checks,versions)
        self.assertTrue(m.verify(report, source))
        self.assertFalse(m.verify(report, {**source, 'commit':'d'*40}))
        self.assertFalse(m.verify(m.receipt(source, checks[:-1],versions), source))
        self.assertFalse(m.verify(m.receipt({**source, 'clean':False}, checks,versions), source))
        self.assertFalse(m.verify({**report, 'overall':'FAIL'}, source))

    def test_failed_skipped_or_blocked_required_check_never_passes(self):
        m = self.module()
        source,rows,versions=self.fixture(m)
        for status in ('FAIL','SKIP','BLOCKED'):
            checks = [{**r,'status':status} if r['name']==m.REQUIRED[0] else r for r in rows]
            self.assertFalse(m.verify(m.receipt(source,checks,versions),source))

    def test_unit_summary_does_not_treat_no_tests_or_skips_as_pass(self):
        m = self.module()
        self.assertEqual(m.unit_result(0,'Ran 0 tests in 0.0s\nOK'), 'BLOCKED')
        self.assertEqual(m.unit_result(0,'Ran 4 tests in 0.1s\nOK (skipped=1)'), 'SKIP')
        self.assertEqual(m.unit_result(1,'synthetic failure'), 'FAIL')
        self.assertEqual(m.unit_result(0,'Ran 4 tests in 0.1s\nOK'), 'PASS')
        self.assertEqual(m.unit_result(0,'Ran 4 tests in 0.1s\nOK (expected failures=1)'), 'SKIP')

    def test_fixed_installer_lifecycle_isolated(self):
        m = self.module()
        self.assertEqual(m.installer_fixture()['status'],'PASS')

    @contextmanager
    def release_checkout(self, m):
        # All source files and changes are synthetic; never touch a real project.
        with tempfile.TemporaryDirectory(prefix='roundtable-provenance-') as tmp:
            root = pathlib.Path(tmp).resolve()
            def git(*args):
                env = {**os.environ, 'GIT_CONFIG_NOSYSTEM':'1',
                       'GIT_CONFIG_GLOBAL':os.devnull, 'GIT_TERMINAL_PROMPT':'0'}
                result = subprocess.run(['git', *args], cwd=root, env=env,
                                        capture_output=True, check=True, timeout=20)
                return result.stdout
            git('init','-q','--template=')
            git('config','user.name','Synthetic Fixture')
            git('config','user.email','fixture@users.noreply.github.com')
            git('config','commit.gpgsign','false')
            git('config','core.autocrlf','false')
            git('config','core.hooksPath',str(root/'no-hooks'))
            plugin = root/'plugins/agent-roundtable/.codex-plugin/plugin.json'
            plugin.parent.mkdir(parents=True)
            plugin.write_bytes(b'{"version":"0.9.0"}')
            tracked = root/'data/fixture.txt'
            tracked.parent.mkdir()
            tracked.write_bytes(b'original\n')
            git('add','.')
            git('commit','-qm','Synthetic release fixture')
            with patch.object(m, 'ROOT', root):
                yield root, git, tracked

    def test_provenance_blocks_hidden_same_length_worktree_changes(self):
        for flag in ('--assume-unchanged','--skip-worktree'):
            with self.subTest(flag=flag):
                m = self.module()
                with self.release_checkout(m) as (root, git, tracked):
                    original = m.provenance()
                    self.assertTrue(original['clean'])
                    git('update-index',flag,'data/fixture.txt')
                    tracked.write_bytes(b'modified\n')
                    # Demonstrate the real blind spot in Git's status heuristics.
                    self.assertEqual(git('status','--porcelain=v1'), b'')
                    actual = m.provenance()
                    self.assertEqual(actual['commit'],original['commit'])
                    self.assertNotEqual(actual['tree_sha256'],original['tree_sha256'])
                    self.assertFalse(actual['clean'])
                    src, rows, versions = self.fixture(m)
                    self.assertFalse(m.verify(m.receipt(actual,rows,versions),actual))

    def test_provenance_checks_executable_mode_where_supported(self):
        m = self.module()
        with self.release_checkout(m) as (root, git, tracked):
            self.assertTrue(m.provenance()['clean'])
            if os.name == 'nt':
                # Windows cannot expose the worktree executable bit, but the
                # staged mode must still match HEAD.
                git('update-index','--chmod=+x','data/fixture.txt')
            else:
                git('config','core.filemode','false')
                tracked.chmod(0o755)
                self.assertEqual(git('status','--porcelain=v1'), b'')
            self.assertFalse(m.provenance()['clean'])

    def test_provenance_refuses_tracked_path_with_symlink_parent(self):
        m = self.module()
        with self.release_checkout(m) as (root, git, tracked):
            moved = root/'moved'
            tracked.parent.rename(moved)
            tracked.parent.symlink_to(moved, target_is_directory=True)
            with self.assertRaises(ValueError):
                m.provenance()

    def test_provenance_blocks_staged_change_even_if_worktree_matches_head(self):
        m = self.module()
        with self.release_checkout(m) as (root, git, tracked):
            original = m.provenance()
            tracked.write_bytes(b'modified\n')
            git('add','data/fixture.txt')
            tracked.write_bytes(b'original\n')
            actual = m.provenance()
            self.assertEqual(actual['tree_sha256'],original['tree_sha256'])
            self.assertFalse(actual['clean'])

    def test_provenance_ignores_replacement_refs(self):
        m = self.module()
        with self.release_checkout(m) as (root, git, tracked):
            original = m.provenance()
            tracked.write_bytes(b'modified\n')
            git('add','data/fixture.txt')
            git('commit','-qm','Alternate synthetic tree')
            alternate = git('rev-parse','HEAD').decode('ascii').strip()
            git('update-ref','HEAD',original['commit'])
            git('replace',original['commit'],alternate)
            self.assertEqual(git('status','--porcelain=v1'), b'')
            actual = m.provenance()
            self.assertEqual(actual['commit'],original['commit'])
            self.assertFalse(actual['clean'])

    def test_provenance_never_treats_line_ending_conversion_as_exact(self):
        m = self.module()
        with self.release_checkout(m) as (root, git, tracked):
            git('config','core.autocrlf','true')
            tracked.write_bytes(b'original\r\n')
            # Even a filter-normalized worktree does not exactly match HEAD.
            try:
                self.assertFalse(m.provenance()['clean'])
            except ValueError:
                pass  # a blocked provenance is also a safe refusal

    def test_dirty_provenance_does_not_run_checks(self):
        m=self.module()
        src, rows, versions=self.fixture(m)
        with patch.object(m,'provenance',return_value={**src,'clean':False}), \
             patch.object(m,'checks',return_value=(rows,versions)) as checks, \
             patch('sys.argv',['release_evidence.py']), patch('builtins.print'):
            self.assertEqual(m.main(),1)
            checks.assert_not_called()

    def test_receipt_checksum_deterministic_and_duplicates_rejected(self):
        m = self.module()
        source,checks,versions=self.fixture(m)
        self.assertEqual(m.receipt(source,checks,versions)['sha256'],m.receipt(source,checks,versions)['sha256'])
        self.assertFalse(m.verify(m.receipt(source,checks+[checks[0]],versions),source))

if __name__ == '__main__':
    unittest.main()
