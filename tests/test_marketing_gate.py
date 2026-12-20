import json,pathlib,subprocess,sys,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
SKILL=ROOT/'plugins/agent-roundtable/skills/marketing-gate'
def fixture(): return json.loads((SKILL/'example.json').read_text())
def call(doc):
    return subprocess.run([sys.executable,str(SKILL/'scripts/check-review.py')],input=json.dumps(doc),text=True,capture_output=True)
class MarketingGate(unittest.TestCase):
    def test_complete(self): self.assertEqual(call(fixture()).returncode,0)
    def test_hold(self):
        d=fixture();d['checks']['privacy']['status']='hold';self.assertEqual(call(d).returncode,10)
    def test_missing(self):
        d=fixture();del d['checks']['baseline'];self.assertEqual(call(d).returncode,2)
    def test_unknown(self):
        d=fixture();d['checks']['audience']['status']='unknown';self.assertEqual(call(d).returncode,2)
    def test_no_echo(self):
        d=fixture();d['checks']['objective']['evidence']='SYNTHETIC_PRIVATE_MARKER';self.assertNotIn('SYNTHETIC_PRIVATE_MARKER',call(d).stdout)
    def test_directory_complete(self):
        import tomllib
        roles={tomllib.loads(p.read_text())['name'] for p in (ROOT/'roles').glob('*.toml')}
        doc=(ROOT/'plugins/agent-roundtable/skills/roundtable/references/roles.md').read_text()
        self.assertEqual(roles,{line.split('`')[1] for line in doc.splitlines() if line.startswith('| `roundtable_')})
