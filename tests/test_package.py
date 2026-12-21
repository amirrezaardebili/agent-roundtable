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
        self.assertEqual(len(skills),18)
        for p in skills:
            self.assertTrue(p.read_text().startswith("---\nname: "+p.parent.name+"\n"))
    def test_roles_unique_read_only(self):
        roles=[tomllib.loads(p.read_text()) for p in (ROOT/"roles").glob("*.toml")]
        self.assertEqual(len(roles),198)
        self.assertEqual(len({r["name"] for r in roles}),198)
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

    def test_quality_specialists_are_distinct_and_read_only(self):
        names = ['roundtable_qa_lead', 'roundtable_unit_tester', 'roundtable_integration_tester', 'roundtable_api_tester', 'roundtable_contract_tester', 'roundtable_e2e_tester', 'roundtable_exploratory_tester', 'roundtable_regression_tester', 'roundtable_load_tester', 'roundtable_resilience_tester', 'roundtable_concurrency_tester', 'roundtable_database_tester', 'roundtable_mobile_tester', 'roundtable_browser_compatibility_tester', 'roundtable_visual_regression_tester', 'roundtable_accessibility_tester', 'roundtable_localization_tester', 'roundtable_usability_tester', 'roundtable_uat_tester', 'roundtable_data_quality_tester', 'roundtable_ai_eval_tester', 'roundtable_privacy_tester', 'roundtable_installation_tester', 'roundtable_property_tester']
        directory = (ROOT/"plugins/agent-roundtable/skills/roundtable/references/roles.md").read_text()
        descriptions = set()
        for name in names:
            role = tomllib.loads((ROOT/"roles"/(name+".toml")).read_text())
            self.assertEqual(role["name"], name)
            self.assertEqual(role["sandbox_mode"], "read-only")
            self.assertIn("Do not change files", role["developer_instructions"])
            self.assertIn("Label proposed tests as not run", role["developer_instructions"])
            self.assertIn(f"| `{name}` |", directory)
            self.assertNotIn(role["description"], descriptions)
            descriptions.add(role["description"])

    def test_v06_all_specialists_are_installer_ready(self):
        names = ['roundtable_accessibility_tester', 'roundtable_agile_flow_reviewer', 'roundtable_ai_eval_tester', 'roundtable_analytical_modeling_specialist', 'roundtable_api_lifecycle_architect', 'roundtable_api_tester', 'roundtable_application_security_reviewer', 'roundtable_brand_strategist', 'roundtable_browser_compatibility_tester', 'roundtable_business_analyst', 'roundtable_change_data_capture_specialist', 'roundtable_channel_partnership_strategist', 'roundtable_cicd_pipeline_reviewer', 'roundtable_cloud_cost_forecaster', 'roundtable_cloud_security_reviewer', 'roundtable_communications_strategist', 'roundtable_compliance_evidence_reviewer', 'roundtable_concurrency_tester', 'roundtable_content_designer', 'roundtable_contract_tester', 'roundtable_cryptography_reviewer', 'roundtable_customer_success_strategist', 'roundtable_data_quality_lineage_specialist', 'roundtable_data_quality_tester', 'roundtable_database_tester', 'roundtable_delivery_manager', 'roundtable_design_system_reviewer', 'roundtable_disaster_recovery_specialist', 'roundtable_distributed_consistency_architect', 'roundtable_documentation_architect', 'roundtable_domain_modeling_architect', 'roundtable_e2e_tester', 'roundtable_edge_delivery_reviewer', 'roundtable_event_driven_architect', 'roundtable_exploratory_tester', 'roundtable_frontend_architect', 'roundtable_graphql_specialist', 'roundtable_identity_access_reviewer', 'roundtable_incident_management_reviewer', 'roundtable_information_architect', 'roundtable_infrastructure_as_code_reviewer', 'roundtable_installation_tester', 'roundtable_integration_tester', 'roundtable_interaction_designer', 'roundtable_kubernetes_reviewer', 'roundtable_load_tester', 'roundtable_localization_tester', 'roundtable_ml_lifecycle_specialist', 'roundtable_mobile_tester', 'roundtable_model_evaluation_specialist', 'roundtable_modernization_architect', 'roundtable_multitenancy_architect', 'roundtable_offline_sync_specialist', 'roundtable_people_development_advisor', 'roundtable_pricing_packaging_strategist', 'roundtable_privacy_engineer', 'roundtable_privacy_tester', 'roundtable_product_analytics', 'roundtable_product_operations', 'roundtable_product_strategy', 'roundtable_progressive_delivery_reviewer', 'roundtable_property_tester', 'roundtable_qa_lead', 'roundtable_rag_retrieval_specialist', 'roundtable_realtime_communication_specialist', 'roundtable_regression_tester', 'roundtable_resilience_tester', 'roundtable_rpc_integration_specialist', 'roundtable_sales_enablement_strategist', 'roundtable_secrets_management_reviewer', 'roundtable_security_incident_reviewer', 'roundtable_service_designer', 'roundtable_slo_error_budget_specialist', 'roundtable_software_supply_chain_reviewer', 'roundtable_sre_capacity_planner', 'roundtable_storage_engineering_specialist', 'roundtable_stream_processing_specialist', 'roundtable_transaction_workflow_specialist', 'roundtable_uat_tester', 'roundtable_unit_tester', 'roundtable_usability_tester', 'roundtable_ux_researcher', 'roundtable_visual_regression_tester', 'roundtable_vulnerability_triage_specialist']
        self.assertEqual(len(names), 84)
        for name in names:
            p = ROOT / 'roles' / (name + '.toml')
            role = tomllib.loads(p.read_text())
            self.assertEqual(role['name'], name)
            self.assertEqual(role['sandbox_mode'], 'read-only')
            self.assertEqual(set(role), {'name', 'description', 'sandbox_mode', 'developer_instructions'})
            for required in ('Do not change files', 'authorized evidence', 'not run', 'confidence', 'dissent'):
                self.assertIn(required, role['developer_instructions'])

    def test_public_language_guides_and_visual_examples(self):
        for name in ("quickstart.md","guide.fa.md","guide.ar.md","guide.zh-CN.md","guide.hi.md"):
            path=ROOT/"docs"/name
            self.assertTrue(path.is_file(),name)
            self.assertIn("panel-ui.py",path.read_text())
        for name in ("roster-ui.example.html","visual-report.example.html"):
            self.assertTrue((ROOT/"examples"/name).is_file())
