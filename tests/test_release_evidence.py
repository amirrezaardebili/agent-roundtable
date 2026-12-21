import importlib.util
import pathlib
import json
import tempfile
import unittest
from unittest.mock import patch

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

    def test_receipt_checksum_deterministic_and_duplicates_rejected(self):
        m = self.module()
        source,checks,versions=self.fixture(m)
        self.assertEqual(m.receipt(source,checks,versions)['sha256'],m.receipt(source,checks,versions)['sha256'])
        self.assertFalse(m.verify(m.receipt(source,checks+[checks[0]],versions),source))

if __name__ == '__main__':
    unittest.main()
