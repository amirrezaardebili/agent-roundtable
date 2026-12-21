import json, pathlib, re, tomllib, unittest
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
        self.assertEqual(len(roles),114)
        self.assertEqual(len({r["name"] for r in roles}),114)
        for role in roles:
            self.assertEqual(role["sandbox_mode"],"read-only")
            self.assertIn("Do not change files",role["developer_instructions"])

    def test_expanded_specialist_roles_and_documentation(self):
        expected = {
            "roundtable_senior_android_kotlin",
            "roundtable_senior_ios_swift",
            "roundtable_senior_react_native",
            "roundtable_senior_flutter_dart",
            "roundtable_senior_java_spring",
            "roundtable_senior_csharp_dotnet",
            "roundtable_senior_python",
            "roundtable_senior_node_typescript",
            "roundtable_senior_php",
            "roundtable_senior_rust",
            "roundtable_senior_c",
            "roundtable_senior_cpp",
            "roundtable_senior_ruby",
            "roundtable_senior_elixir",
            "roundtable_senior_scala",
            "roundtable_senior_vue",
            "roundtable_senior_angular",
            "roundtable_senior_svelte",
            "roundtable_senior_bash_shell",
            "roundtable_senior_r",
            "roundtable_senior_haskell",
            "roundtable_senior_lua",
            "roundtable_senior_perl",
            "roundtable_senior_cobol",
            "roundtable_senior_fsharp",
            "roundtable_senior_objective_c",
            "roundtable_senior_dart_language",
            "roundtable_senior_kotlin_jvm",
            "roundtable_senior_sql",
            "roundtable_senior_matlab_julia",
            "roundtable_senior_webassembly",
            "roundtable_senior_embedded_iot",
            "roundtable_senior_game_engine",
            "roundtable_language_generalist",
            "roundtable_software_architect",
            "roundtable_platform_engineer",
            "roundtable_cloud_architect",
            "roundtable_observability_engineer",
            "roundtable_data_engineer",
            "roundtable_ml_engineer",
            "roundtable_llm_agent_reviewer",
            "roundtable_qa_automation",
            "roundtable_accessibility_reviewer",
            "roundtable_release_manager",
            "roundtable_technical_writer",
            "roundtable_localization_specialist",
            "roundtable_finops_reviewer",
            "roundtable_network_engineer",
            "roundtable_senior_powershell",
            "roundtable_senior_groovy",
            "roundtable_desktop_engineer",
            "roundtable_senior_sqlite",
            "roundtable_sqlserver_specialist",
            "roundtable_oracle_database_specialist",
            "roundtable_mongodb_specialist",
            "roundtable_redis_specialist",
            "roundtable_graph_database_specialist",
            "roundtable_search_engine_specialist",
            "roundtable_event_streaming_specialist",
            "roundtable_test_build_engineer",
        }
        paths = {p.stem:p for p in (ROOT/"roles").glob("roundtable_*.toml")}
        self.assertEqual(expected-paths.keys(), set())
        directory = ROOT/"plugins/agent-roundtable/skills/roundtable/references/roles.md"
        documented = re.findall(r"^\| `(roundtable_[a-z0-9_]+)` \|", directory.read_text(), re.M)
        self.assertEqual(set(documented), set(paths))
        self.assertEqual(len(documented), len(paths))
        for name in expected:
            role = tomllib.loads(paths[name].read_text())
            self.assertEqual(role["name"], name)
            self.assertIn("Do not change files", role["developer_instructions"])
            self.assertIn("authorized evidence", role["developer_instructions"])
            self.assertIn("proposed acceptance tests", role["developer_instructions"])
            self.assertIn("unknowns", role["developer_instructions"])
            self.assertIn("confidence", role["developer_instructions"])
            self.assertIn("dissent", role["developer_instructions"])

    def test_new_roles_present_in_project_install_inventory(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("rt_install", ROOT/"install.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        installed = module.inventory()
        for p in (ROOT/"roles").glob("roundtable_*.toml"):
            self.assertEqual(installed[f".codex/agents/{p.name}"], p)
