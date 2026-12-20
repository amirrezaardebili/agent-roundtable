import json, pathlib, subprocess, sys, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
SCRIPT=ROOT/'plugins/agent-roundtable/skills/database-gate/scripts/check-review.py'
def go(doc):
    return subprocess.run([sys.executable,str(SCRIPT)],input=json.dumps(doc),text=True,capture_output=True)
def sample():
    return {'engine':'postgresql','version':'18','scope':'synthetic','kinds':['design'],'checks':{k:{'status':'pass','evidence':'synthetic test reference'} for k in ['model','constraints','ownership','workload']}}
class Gate(unittest.TestCase):
    def test_complete(self): self.assertEqual(go(sample()).returncode,0)
    def test_hold(self):
        d=sample();d['checks']['constraints']['status']='hold';self.assertEqual(go(d).returncode,10)
    def test_missing(self):
        d=sample();del d['checks']['ownership'];self.assertEqual(go(d).returncode,2)
    def test_unknown(self):
        d=sample();d['checks']['model']['status']='unknown';self.assertEqual(go(d).returncode,2)
    def test_migration(self):
        d=sample();d['kinds'].append('migration');self.assertEqual(go(d).returncode,2)
    def test_blank_evidence(self):
        d=sample();d['checks']['model']['evidence']=' ';self.assertEqual(go(d).returncode,2)
    def test_invalid_kind(self):
        d=sample();d['kinds']=['deploy'];self.assertEqual(go(d).returncode,2)
    def test_no_echo(self):
        d=sample();d['checks']['model']['evidence']='DO_NOT_PRINT_FIXTURE';self.assertNotIn('DO_NOT_PRINT_FIXTURE',go(d).stdout+go(d).stderr)
if __name__=='__main__': unittest.main()
