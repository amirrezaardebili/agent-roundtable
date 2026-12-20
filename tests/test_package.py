import json, pathlib, tomllib, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
class PackageTests(unittest.TestCase):
    def test_plugin_manifest(self):
        market=json.loads((ROOT/".agents/plugins/marketplace.json").read_text())
        entry=market["plugins"][0]
        plugin=ROOT/entry["source"]["path"]
        manifest=json.loads((plugin/".codex-plugin/plugin.json").read_text())
        self.assertEqual(entry["name"],manifest["name"])
        skills=list((plugin/manifest["skills"]).glob("*/SKILL.md"))
        self.assertEqual(len(skills),16)
        for p in skills:
            self.assertTrue(p.read_text().startswith("---\nname: "+p.parent.name+"\n"))
    def test_roles_unique_read_only(self):
        roles=[tomllib.loads(p.read_text()) for p in (ROOT/"roles").glob("*.toml")]
        self.assertEqual(len(roles),54)
        self.assertEqual(len({r["name"] for r in roles}),54)
        for role in roles:
            self.assertEqual(role["sandbox_mode"],"read-only")
            self.assertIn("Do not change files",role["developer_instructions"])
