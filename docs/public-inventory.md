# Public Agent & Tool Inventory

This is a shareable installation catalog for developers. It lists publicly distributed role definitions, skills, optional harnesses and tools; no credentials, local filesystem information, private project details, personal settings or third-party plugin files are included. The core catalog was verified against the public Developer Agent Roundtable [v0.11.1 reviewed stable release](https://github.com/amirrezaardebili/agent-roundtable/releases/tag/v0.11.1); its role and skill inventory is retained in v0.12. External packages are separate upstream products, subject to their own licenses, current versions, permissions and subscription requirements. Their presence in a package catalog is not proof of activation, account connection, security approval or compatibility with every host. Install only those you need.

**Jump to:** [Install](#1-install-agent-roundtable) · [Token and context tools](#token-and-context-efficiency) · [Roles](#2-all-250-public-native-role-ids) · [Skills](#3-all-20-workflow-skills) · [Harnesses and rules](#4-public-harnesses-rules-and-quality-gates) · [Engineering tools](#5-optional-public-engineering-tools) · [Optional plugins](#6-other-public-plugins-and-skills-optional) · [Safety](#7-installation-safety-checklist)

## راهنمای سریع فارسی

این کاتالوگ عمومی برای نصب مستقل است؛ همهٔ ۲۵۰ نقش، ۲۰ اسکیل و راهنماهای بررسی کیفیت خود Roundtable، به‌همراه ابزارهای عمومی اختیاری و پیوند رسمی نصب آن‌ها در متن آمده‌اند.

۱. ابتدا یک نسخهٔ مشخص و بررسی‌شده از Roundtable دریافت کنید و پیش‌نمایش نصب را در پروژهٔ آزمایشی خودتان اجرا کنید.
۲. برای Codex، نصب پلاگین و نصب نقش‌های پروژه دو مرحلهٔ مستقل هستند؛ برای Claude Code، Gemini و Cursor از راهنمای سازگاری استفاده کنید.
۳. ابزارهای جانبی را جداگانه از ناشر اصلی، متناسب با سیستم و مجوزهای خودتان نصب کنید. کلیدها، تنظیمات و فایل‌های شخصی دیگران لازم نیست؛ بعضی ابزارهای خارجی ممکن است به حساب و کلید خودتان نیاز داشته باشند.

[راهنمای فارسی کامل](guide.fa.md) · [شروع سریع و نصب](quickstart.md) · [سازگاری با میزبان‌ها](host-compatibility.md)

## 1. Install Agent Roundtable

[Repository](https://github.com/amirrezaardebili/agent-roundtable) · [Latest tagged release](https://github.com/amirrezaardebili/agent-roundtable/releases/latest) · [v0.11.1 reviewed baseline](https://github.com/amirrezaardebili/agent-roundtable/releases/tag/v0.11.1) · [Quickstart](quickstart.md) · [Persian guide](guide.fa.md) · [Host compatibility](host-compatibility.md)

The MIT-licensed package contains **250 review-oriented specialist role definitions and 20 workflow skills**. These definitions describe review policy, not enforceable host permissions. The native Codex plugin supplies the skills; install into a trusted project separately for the role definitions. It is not necessary to install all optional third-party tools to use Roundtable.

For a compatible Codex CLI, review the publisher, marketplace source and selected version before activation; these commands use the configured marketplace, not a pinned project tag:

```sh
codex plugin marketplace add amirrezaardebili/agent-roundtable
codex plugin add agent-roundtable@agent-roundtable-community
```

Then, with Git and Python 3.11+ available, use an explicitly reviewed release (commands run from the kit checkout; replace the sample project path):

```sh
git clone --branch v0.11.1 https://github.com/amirrezaardebili/agent-roundtable.git
cd agent-roundtable
python3 install.py --project "/absolute/path/to/your/project"
python3 install.py --project "/absolute/path/to/your/project" --apply
```

The example uses a reviewed release tag; confirm the published commit before installing. To install a newer reviewed stable version, replace v0.11.1 with its published tag from [Releases](https://github.com/amirrezaardebili/agent-roundtable/releases). The decision-first Markdown renderer is part of v0.11.1.

Preview first. Default installation protects existing differing files. The project installer does not change existing AGENTS.md, install dependencies, contact production or set API keys. Review `--enable-routing` in the quickstart before opting in. Open a fresh trusted Codex session to allow host discovery. On Windows use `py -3` if needed. For Claude Code, Cursor, Gemini, Antigravity and other clients follow the official [portable host matrix](host-compatibility.md): exports have different capabilities; not every host supports native independent dispatch. No blanket installation into worktrees, global settings or repositories.

Start a review-only meeting with `$roundtable`; the graphical workspace is an offline planner, not an agent runner. [Workspace](roster-ui.md) · [API panel](api-panel-ui.md) · [Visual report](visual-report.md) · [Optional MCP viewer](mcp-companion.md). API model calls and connections are optional and require separate credentials/consent; never commit keys or private reports. From a v0.12 or newer reviewed kit, [project profile](project-profile.md), [private history](session-history.md), [optional budget and evidence controls](multi-model.md) and [offline timeline](visual-report.md) are also available. The installation example above remains pinned to the prior reviewed stable tag; select the corresponding newer release for these features and consult [release notifications](update-notifications.md).

## Token and context efficiency

**ابزارهای کاهش مصرف توکن و مدیریت کانتکست:** RTK برای کوتاه‌کردن خروجی دستورات؛ Context Mode برای بازیابی گزینشی خروجی‌های بزرگ؛ Graphify برای جست‌وجوی هدفمند ساختار کد و مستندات؛ Context7 برای مستندات مرتبط با نسخه؛ gstack و ECC برای گردش‌کار و انتخاب محدود اسکیل‌ها. این ابزارها اختیاری هستند؛ بدون اندازه‌گیری در یک سناریوی واقعی نمی‌توان درصد صرفه‌جویی را تضمین کرد.

| Public tool | Official source / install | How it helps |
|---|---|---|
| RTK (Rust Token Killer) | [rtk-ai/rtk](https://github.com/rtk-ai/rtk) · [Homebrew](https://formulae.brew.sh/formula/rtk); `brew install rtk` | Condenses supported command output; retain access to raw diagnostic output and review hooks before enabling. |
| Context Mode | [mksglu/context-mode](https://github.com/mksglu/context-mode) · [Codex installation](https://github.com/mksglu/context-mode/blob/main/docs/install/codex.md); `codex plugin marketplace add mksglu/context-mode` then follow its reviewed installation guide | Keeps large tool outputs outside the conversation for selective retrieval; review local context storage, retention, hooks and permissions. |
| Graphify | [Graphify-Labs/graphify](https://github.com/Graphify-Labs/graphify); `uv tool install graphifyy` or `pipx install graphifyy` | Structure-first code and document search. After review, on a disposable project use the documented `graphify install --project --platform codex`; it may add project instructions/hooks. Do not publish private indexes. |
| Context7 | [upstash/context7](https://github.com/upstash/context7) | Retrieve relevant version-specific library docs rather than repeatedly loading entire documents. Follow the host-specific MCP guide and explicit access controls. |
| gstack | [garrytan/gstack](https://github.com/garrytan/gstack) · [Complete public skill catalog](https://github.com/garrytan/gstack/blob/main/docs/skills.md) | Context-save/restore, scoped product/design/engineering reviews, QA, DX and release workflows. Review upstream host setup, hooks and write/deploy permissions; no auto-ship. |
| ECC | [Public agents](https://github.com/affaan-m/ECC/tree/main/agents) · [skills](https://github.com/affaan-m/ECC/tree/main/skills) · [rules](https://github.com/affaan-m/ECC/tree/main/rules) · [hooks](https://github.com/affaan-m/ECC/tree/main/hooks) | Selective skills, context-aware workflows and harnesses. Follow the reviewed host adapter; avoid indiscriminate hook activation. |

**With Roundtable itself:** use a focused roster or explicit roles and a participant cap, limit challenge rounds, and avoid repeated model calls for local planning/rendering. Track actual reported input/output, unknown usage, and the task outcome. A compact report is not a measured API token reduction. Compare on the same synthetic task and host/model/settings, verify equivalent correctness, and keep raw evidence available.

## 2. All 250 public native role IDs

Each definition is available in its own public TOML file. Listed IDs are exact; these are role definitions, not 250 background processes or a proof of actual host discovery. Use relevant specialists and budget limits.
- [`roundtable_accessibility_reviewer`](../roles/roundtable_accessibility_reviewer.toml)
- [`roundtable_accessibility_tester`](../roles/roundtable_accessibility_tester.toml)
- [`roundtable_accessible_plain_language_reviewer`](../roles/roundtable_accessible_plain_language_reviewer.toml)
- [`roundtable_action_consequence_microcopy_specialist`](../roles/roundtable_action_consequence_microcopy_specialist.toml)
- [`roundtable_agile_flow_reviewer`](../roles/roundtable_agile_flow_reviewer.toml)
- [`roundtable_ai_eval_tester`](../roles/roundtable_ai_eval_tester.toml)
- [`roundtable_analytical_modeling_specialist`](../roles/roundtable_analytical_modeling_specialist.toml)
- [`roundtable_api_contract`](../roles/roundtable_api_contract.toml)
- [`roundtable_api_lifecycle_architect`](../roles/roundtable_api_lifecycle_architect.toml)
- [`roundtable_api_tester`](../roles/roundtable_api_tester.toml)
- [`roundtable_application_security_reviewer`](../roles/roundtable_application_security_reviewer.toml)
- [`roundtable_audio_qa`](../roles/roundtable_audio_qa.toml)
- [`roundtable_backend`](../roles/roundtable_backend.toml)
- [`roundtable_brand_strategist`](../roles/roundtable_brand_strategist.toml)
- [`roundtable_browser_compatibility_tester`](../roles/roundtable_browser_compatibility_tester.toml)
- [`roundtable_budget_resource_planner`](../roles/roundtable_budget_resource_planner.toml)
- [`roundtable_business_analyst`](../roles/roundtable_business_analyst.toml)
- [`roundtable_business_controls_accounting_readiness`](../roles/roundtable_business_controls_accounting_readiness.toml)
- [`roundtable_business_risk_continuity_reviewer`](../roles/roundtable_business_risk_continuity_reviewer.toml)
- [`roundtable_cache_reviewer`](../roles/roundtable_cache_reviewer.toml)
- [`roundtable_cash_runway_planner`](../roles/roundtable_cash_runway_planner.toml)
- [`roundtable_change_data_capture_specialist`](../roles/roundtable_change_data_capture_specialist.toml)
- [`roundtable_channel_partnership_strategist`](../roles/roundtable_channel_partnership_strategist.toml)
- [`roundtable_check_run`](../roles/roundtable_check_run.toml)
- [`roundtable_cicd_pipeline_reviewer`](../roles/roundtable_cicd_pipeline_reviewer.toml)
- [`roundtable_claim_verifier`](../roles/roundtable_claim_verifier.toml)
- [`roundtable_cloud_architect`](../roles/roundtable_cloud_architect.toml)
- [`roundtable_cloud_cost_forecaster`](../roles/roundtable_cloud_cost_forecaster.toml)
- [`roundtable_cloud_security_reviewer`](../roles/roundtable_cloud_security_reviewer.toml)
- [`roundtable_code_reviewer`](../roles/roundtable_code_reviewer.toml)
- [`roundtable_communications_strategist`](../roles/roundtable_communications_strategist.toml)
- [`roundtable_competitor_analyst`](../roles/roundtable_competitor_analyst.toml)
- [`roundtable_compliance_evidence_reviewer`](../roles/roundtable_compliance_evidence_reviewer.toml)
- [`roundtable_concurrency_tester`](../roles/roundtable_concurrency_tester.toml)
- [`roundtable_consent_pricing_copy_reviewer`](../roles/roundtable_consent_pricing_copy_reviewer.toml)
- [`roundtable_content_designer`](../roles/roundtable_content_designer.toml)
- [`roundtable_content_seo_strategist`](../roles/roundtable_content_seo_strategist.toml)
- [`roundtable_contract_tester`](../roles/roundtable_contract_tester.toml)
- [`roundtable_conversion_copy_reviewer`](../roles/roundtable_conversion_copy_reviewer.toml)
- [`roundtable_cryptography_reviewer`](../roles/roundtable_cryptography_reviewer.toml)
- [`roundtable_cto`](../roles/roundtable_cto.toml)
- [`roundtable_customer_success_strategist`](../roles/roundtable_customer_success_strategist.toml)
- [`roundtable_data_engineer`](../roles/roundtable_data_engineer.toml)
- [`roundtable_data_integrity`](../roles/roundtable_data_integrity.toml)
- [`roundtable_data_quality_lineage_specialist`](../roles/roundtable_data_quality_lineage_specialist.toml)
- [`roundtable_data_quality_tester`](../roles/roundtable_data_quality_tester.toml)
- [`roundtable_database_architect`](../roles/roundtable_database_architect.toml)
- [`roundtable_database_migration_reviewer`](../roles/roundtable_database_migration_reviewer.toml)
- [`roundtable_database_reliability`](../roles/roundtable_database_reliability.toml)
- [`roundtable_database_reviewer`](../roles/roundtable_database_reviewer.toml)
- [`roundtable_database_security`](../roles/roundtable_database_security.toml)
- [`roundtable_database_tester`](../roles/roundtable_database_tester.toml)
- [`roundtable_delivery_manager`](../roles/roundtable_delivery_manager.toml)
- [`roundtable_dependency_security`](../roles/roundtable_dependency_security.toml)
- [`roundtable_design_system_reviewer`](../roles/roundtable_design_system_reviewer.toml)
- [`roundtable_desktop_engineer`](../roles/roundtable_desktop_engineer.toml)
- [`roundtable_devsecops`](../roles/roundtable_devsecops.toml)
- [`roundtable_disaster_recovery_specialist`](../roles/roundtable_disaster_recovery_specialist.toml)
- [`roundtable_distributed_consistency_architect`](../roles/roundtable_distributed_consistency_architect.toml)
- [`roundtable_documentation_architect`](../roles/roundtable_documentation_architect.toml)
- [`roundtable_domain_modeling_architect`](../roles/roundtable_domain_modeling_architect.toml)
- [`roundtable_e2e_tester`](../roles/roundtable_e2e_tester.toml)
- [`roundtable_edge_delivery_reviewer`](../roles/roundtable_edge_delivery_reviewer.toml)
- [`roundtable_error_recovery_copy_specialist`](../roles/roundtable_error_recovery_copy_specialist.toml)
- [`roundtable_event_driven_architect`](../roles/roundtable_event_driven_architect.toml)
- [`roundtable_event_streaming_specialist`](../roles/roundtable_event_streaming_specialist.toml)
- [`roundtable_exploratory_tester`](../roles/roundtable_exploratory_tester.toml)
- [`roundtable_feature_acceptance_experiment_reviewer`](../roles/roundtable_feature_acceptance_experiment_reviewer.toml)
- [`roundtable_feature_discovery_specialist`](../roles/roundtable_feature_discovery_specialist.toml)
- [`roundtable_financial_planning_analyst`](../roles/roundtable_financial_planning_analyst.toml)
- [`roundtable_financial_reviewer`](../roles/roundtable_financial_reviewer.toml)
- [`roundtable_finops_reviewer`](../roles/roundtable_finops_reviewer.toml)
- [`roundtable_frontend`](../roles/roundtable_frontend.toml)
- [`roundtable_frontend_architect`](../roles/roundtable_frontend_architect.toml)
- [`roundtable_graph_database_specialist`](../roles/roundtable_graph_database_specialist.toml)
- [`roundtable_graphql_specialist`](../roles/roundtable_graphql_specialist.toml)
- [`roundtable_growth_marketer`](../roles/roundtable_growth_marketer.toml)
- [`roundtable_identity_access_reviewer`](../roles/roundtable_identity_access_reviewer.toml)
- [`roundtable_incident_management_reviewer`](../roles/roundtable_incident_management_reviewer.toml)
- [`roundtable_information_architect`](../roles/roundtable_information_architect.toml)
- [`roundtable_infrastructure_as_code_reviewer`](../roles/roundtable_infrastructure_as_code_reviewer.toml)
- [`roundtable_installation_tester`](../roles/roundtable_installation_tester.toml)
- [`roundtable_integration_tester`](../roles/roundtable_integration_tester.toml)
- [`roundtable_interaction_designer`](../roles/roundtable_interaction_designer.toml)
- [`roundtable_investment_case_reviewer`](../roles/roundtable_investment_case_reviewer.toml)
- [`roundtable_kubernetes_reviewer`](../roles/roundtable_kubernetes_reviewer.toml)
- [`roundtable_language_generalist`](../roles/roundtable_language_generalist.toml)
- [`roundtable_launch_readiness_coordinator`](../roles/roundtable_launch_readiness_coordinator.toml)
- [`roundtable_lifecycle_marketer`](../roles/roundtable_lifecycle_marketer.toml)
- [`roundtable_linkedin_editor`](../roles/roundtable_linkedin_editor.toml)
- [`roundtable_linkedin_en_writer`](../roles/roundtable_linkedin_en_writer.toml)
- [`roundtable_linkedin_fa_writer`](../roles/roundtable_linkedin_fa_writer.toml)
- [`roundtable_llm_agent_reviewer`](../roles/roundtable_llm_agent_reviewer.toml)
- [`roundtable_load_tester`](../roles/roundtable_load_tester.toml)
- [`roundtable_localization_specialist`](../roles/roundtable_localization_specialist.toml)
- [`roundtable_localization_tester`](../roles/roundtable_localization_tester.toml)
- [`roundtable_localized_ux_copy_reviewer`](../roles/roundtable_localized_ux_copy_reviewer.toml)
- [`roundtable_log_analyst`](../roles/roundtable_log_analyst.toml)
- [`roundtable_market_researcher`](../roles/roundtable_market_researcher.toml)
- [`roundtable_marketer`](../roles/roundtable_marketer.toml)
- [`roundtable_marketing_analytics`](../roles/roundtable_marketing_analytics.toml)
- [`roundtable_ml_engineer`](../roles/roundtable_ml_engineer.toml)
- [`roundtable_ml_lifecycle_specialist`](../roles/roundtable_ml_lifecycle_specialist.toml)
- [`roundtable_mobile_tester`](../roles/roundtable_mobile_tester.toml)
- [`roundtable_model_evaluation_specialist`](../roles/roundtable_model_evaluation_specialist.toml)
- [`roundtable_modernization_architect`](../roles/roundtable_modernization_architect.toml)
- [`roundtable_mongodb_specialist`](../roles/roundtable_mongodb_specialist.toml)
- [`roundtable_multitenancy_architect`](../roles/roundtable_multitenancy_architect.toml)
- [`roundtable_mysql_specialist`](../roles/roundtable_mysql_specialist.toml)
- [`roundtable_network_engineer`](../roles/roundtable_network_engineer.toml)
- [`roundtable_observability_engineer`](../roles/roundtable_observability_engineer.toml)
- [`roundtable_offline_sync_specialist`](../roles/roundtable_offline_sync_specialist.toml)
- [`roundtable_onboarding_state_copy_specialist`](../roles/roundtable_onboarding_state_copy_specialist.toml)
- [`roundtable_operating_model_architect`](../roles/roundtable_operating_model_architect.toml)
- [`roundtable_oracle_database_specialist`](../roles/roundtable_oracle_database_specialist.toml)
- [`roundtable_organization_workforce_planner`](../roles/roundtable_organization_workforce_planner.toml)
- [`roundtable_paid_media_reviewer`](../roles/roundtable_paid_media_reviewer.toml)
- [`roundtable_people_development_advisor`](../roles/roundtable_people_development_advisor.toml)
- [`roundtable_performance_reviewer`](../roles/roundtable_performance_reviewer.toml)
- [`roundtable_platform_engineer`](../roles/roundtable_platform_engineer.toml)
- [`roundtable_pmo`](../roles/roundtable_pmo.toml)
- [`roundtable_portfolio_prioritization_advisor`](../roles/roundtable_portfolio_prioritization_advisor.toml)
- [`roundtable_postgres_specialist`](../roles/roundtable_postgres_specialist.toml)
- [`roundtable_pricing_packaging_strategist`](../roles/roundtable_pricing_packaging_strategist.toml)
- [`roundtable_privacy_engineer`](../roles/roundtable_privacy_engineer.toml)
- [`roundtable_privacy_reviewer`](../roles/roundtable_privacy_reviewer.toml)
- [`roundtable_privacy_tester`](../roles/roundtable_privacy_tester.toml)
- [`roundtable_procurement_vendor_evaluator`](../roles/roundtable_procurement_vendor_evaluator.toml)
- [`roundtable_product_analytics`](../roles/roundtable_product_analytics.toml)
- [`roundtable_product_copy_lead`](../roles/roundtable_product_copy_lead.toml)
- [`roundtable_product_designer`](../roles/roundtable_product_designer.toml)
- [`roundtable_product_manager`](../roles/roundtable_product_manager.toml)
- [`roundtable_product_marketing`](../roles/roundtable_product_marketing.toml)
- [`roundtable_product_operations`](../roles/roundtable_product_operations.toml)
- [`roundtable_product_owner`](../roles/roundtable_product_owner.toml)
- [`roundtable_product_strategy`](../roles/roundtable_product_strategy.toml)
- [`roundtable_progressive_delivery_reviewer`](../roles/roundtable_progressive_delivery_reviewer.toml)
- [`roundtable_property_tester`](../roles/roundtable_property_tester.toml)
- [`roundtable_qa_automation`](../roles/roundtable_qa_automation.toml)
- [`roundtable_qa_lead`](../roles/roundtable_qa_lead.toml)
- [`roundtable_queue_reviewer`](../roles/roundtable_queue_reviewer.toml)
- [`roundtable_rag_retrieval_specialist`](../roles/roundtable_rag_retrieval_specialist.toml)
- [`roundtable_realtime_communication_specialist`](../roles/roundtable_realtime_communication_specialist.toml)
- [`roundtable_redis_specialist`](../roles/roundtable_redis_specialist.toml)
- [`roundtable_regression_reproducer`](../roles/roundtable_regression_reproducer.toml)
- [`roundtable_regression_tester`](../roles/roundtable_regression_tester.toml)
- [`roundtable_release_manager`](../roles/roundtable_release_manager.toml)
- [`roundtable_reliability`](../roles/roundtable_reliability.toml)
- [`roundtable_resilience_tester`](../roles/roundtable_resilience_tester.toml)
- [`roundtable_revenue_operations_analyst`](../roles/roundtable_revenue_operations_analyst.toml)
- [`roundtable_rpc_integration_specialist`](../roles/roundtable_rpc_integration_specialist.toml)
- [`roundtable_sales_enablement_strategist`](../roles/roundtable_sales_enablement_strategist.toml)
- [`roundtable_scrum_master`](../roles/roundtable_scrum_master.toml)
- [`roundtable_search_engine_specialist`](../roles/roundtable_search_engine_specialist.toml)
- [`roundtable_secrets_management_reviewer`](../roles/roundtable_secrets_management_reviewer.toml)
- [`roundtable_security_architect`](../roles/roundtable_security_architect.toml)
- [`roundtable_security_incident_reviewer`](../roles/roundtable_security_incident_reviewer.toml)
- [`roundtable_security_reviewer`](../roles/roundtable_security_reviewer.toml)
- [`roundtable_security_tester`](../roles/roundtable_security_tester.toml)
- [`roundtable_senior_android_kotlin`](../roles/roundtable_senior_android_kotlin.toml)
- [`roundtable_senior_angular`](../roles/roundtable_senior_angular.toml)
- [`roundtable_senior_bash_shell`](../roles/roundtable_senior_bash_shell.toml)
- [`roundtable_senior_c`](../roles/roundtable_senior_c.toml)
- [`roundtable_senior_cobol`](../roles/roundtable_senior_cobol.toml)
- [`roundtable_senior_cpp`](../roles/roundtable_senior_cpp.toml)
- [`roundtable_senior_csharp_dotnet`](../roles/roundtable_senior_csharp_dotnet.toml)
- [`roundtable_senior_dart_language`](../roles/roundtable_senior_dart_language.toml)
- [`roundtable_senior_elixir`](../roles/roundtable_senior_elixir.toml)
- [`roundtable_senior_embedded_iot`](../roles/roundtable_senior_embedded_iot.toml)
- [`roundtable_senior_flutter_dart`](../roles/roundtable_senior_flutter_dart.toml)
- [`roundtable_senior_fsharp`](../roles/roundtable_senior_fsharp.toml)
- [`roundtable_senior_game_engine`](../roles/roundtable_senior_game_engine.toml)
- [`roundtable_senior_go`](../roles/roundtable_senior_go.toml)
- [`roundtable_senior_groovy`](../roles/roundtable_senior_groovy.toml)
- [`roundtable_senior_haskell`](../roles/roundtable_senior_haskell.toml)
- [`roundtable_senior_ios_swift`](../roles/roundtable_senior_ios_swift.toml)
- [`roundtable_senior_java_spring`](../roles/roundtable_senior_java_spring.toml)
- [`roundtable_senior_kotlin_jvm`](../roles/roundtable_senior_kotlin_jvm.toml)
- [`roundtable_senior_laravel`](../roles/roundtable_senior_laravel.toml)
- [`roundtable_senior_lua`](../roles/roundtable_senior_lua.toml)
- [`roundtable_senior_matlab_julia`](../roles/roundtable_senior_matlab_julia.toml)
- [`roundtable_senior_node_typescript`](../roles/roundtable_senior_node_typescript.toml)
- [`roundtable_senior_objective_c`](../roles/roundtable_senior_objective_c.toml)
- [`roundtable_senior_perl`](../roles/roundtable_senior_perl.toml)
- [`roundtable_senior_php`](../roles/roundtable_senior_php.toml)
- [`roundtable_senior_powershell`](../roles/roundtable_senior_powershell.toml)
- [`roundtable_senior_python`](../roles/roundtable_senior_python.toml)
- [`roundtable_senior_r`](../roles/roundtable_senior_r.toml)
- [`roundtable_senior_react`](../roles/roundtable_senior_react.toml)
- [`roundtable_senior_react_native`](../roles/roundtable_senior_react_native.toml)
- [`roundtable_senior_ruby`](../roles/roundtable_senior_ruby.toml)
- [`roundtable_senior_rust`](../roles/roundtable_senior_rust.toml)
- [`roundtable_senior_scala`](../roles/roundtable_senior_scala.toml)
- [`roundtable_senior_sql`](../roles/roundtable_senior_sql.toml)
- [`roundtable_senior_sqlite`](../roles/roundtable_senior_sqlite.toml)
- [`roundtable_senior_svelte`](../roles/roundtable_senior_svelte.toml)
- [`roundtable_senior_vue`](../roles/roundtable_senior_vue.toml)
- [`roundtable_senior_webassembly`](../roles/roundtable_senior_webassembly.toml)
- [`roundtable_seo_reviewer`](../roles/roundtable_seo_reviewer.toml)
- [`roundtable_service_designer`](../roles/roundtable_service_designer.toml)
- [`roundtable_slo_error_budget_specialist`](../roles/roundtable_slo_error_budget_specialist.toml)
- [`roundtable_software_architect`](../roles/roundtable_software_architect.toml)
- [`roundtable_software_supply_chain_reviewer`](../roles/roundtable_software_supply_chain_reviewer.toml)
- [`roundtable_sqlserver_specialist`](../roles/roundtable_sqlserver_specialist.toml)
- [`roundtable_sre_capacity_planner`](../roles/roundtable_sre_capacity_planner.toml)
- [`roundtable_storage_engineering_specialist`](../roles/roundtable_storage_engineering_specialist.toml)
- [`roundtable_stream_processing_specialist`](../roles/roundtable_stream_processing_specialist.toml)
- [`roundtable_technical_writer`](../roles/roundtable_technical_writer.toml)
- [`roundtable_test_build_engineer`](../roles/roundtable_test_build_engineer.toml)
- [`roundtable_tester`](../roles/roundtable_tester.toml)
- [`roundtable_transaction_workflow_specialist`](../roles/roundtable_transaction_workflow_specialist.toml)
- [`roundtable_uat_tester`](../roles/roundtable_uat_tester.toml)
- [`roundtable_ui_ux`](../roles/roundtable_ui_ux.toml)
- [`roundtable_unit_economics_analyst`](../roles/roundtable_unit_economics_analyst.toml)
- [`roundtable_unit_tester`](../roles/roundtable_unit_tester.toml)
- [`roundtable_usability_tester`](../roles/roundtable_usability_tester.toml)
- [`roundtable_ux_researcher`](../roles/roundtable_ux_researcher.toml)
- [`roundtable_ux_writer`](../roles/roundtable_ux_writer.toml)
- [`roundtable_venture_business_model_architect`](../roles/roundtable_venture_business_model_architect.toml)
- [`roundtable_visual_regression_tester`](../roles/roundtable_visual_regression_tester.toml)
- [`roundtable_visual_reviewer`](../roles/roundtable_visual_reviewer.toml)
- [`roundtable_vulnerability_triage_specialist`](../roles/roundtable_vulnerability_triage_specialist.toml)
- [`roundtable_startup_executive_strategist`](../roles/roundtable_startup_executive_strategist.toml)
- [`roundtable_business_development_lead`](../roles/roundtable_business_development_lead.toml)
- [`roundtable_business_model_validation_reviewer`](../roles/roundtable_business_model_validation_reviewer.toml)
- [`roundtable_business_plan_writer`](../roles/roundtable_business_plan_writer.toml)
- [`roundtable_proposal_writer`](../roles/roundtable_proposal_writer.toml)
- [`roundtable_feasibility_study_analyst`](../roles/roundtable_feasibility_study_analyst.toml)
- [`roundtable_pitch_deck_writer`](../roles/roundtable_pitch_deck_writer.toml)
- [`roundtable_fundraising_readiness_reviewer`](../roles/roundtable_fundraising_readiness_reviewer.toml)
- [`roundtable_business_performance_okr_reviewer`](../roles/roundtable_business_performance_okr_reviewer.toml)
- [`roundtable_business_process_improvement_reviewer`](../roles/roundtable_business_process_improvement_reviewer.toml)
- [`roundtable_customer_support_operations_reviewer`](../roles/roundtable_customer_support_operations_reviewer.toml)
- [`roundtable_people_talent_operations_readiness`](../roles/roundtable_people_talent_operations_readiness.toml)
- [`roundtable_market_sizing_analyst`](../roles/roundtable_market_sizing_analyst.toml)
- [`roundtable_go_to_market_strategist`](../roles/roundtable_go_to_market_strategist.toml)
- [`roundtable_sales_pipeline_reviewer`](../roles/roundtable_sales_pipeline_reviewer.toml)
- [`roundtable_commercial_negotiation_preparation`](../roles/roundtable_commercial_negotiation_preparation.toml)
- [`roundtable_customer_problem_validation_reviewer`](../roles/roundtable_customer_problem_validation_reviewer.toml)
- [`roundtable_product_monetization_experiment_reviewer`](../roles/roundtable_product_monetization_experiment_reviewer.toml)
- [`roundtable_product_ecosystem_strategist`](../roles/roundtable_product_ecosystem_strategist.toml)
- [`roundtable_corporate_governance_readiness`](../roles/roundtable_corporate_governance_readiness.toml)
- [`roundtable_corporate_contract_readiness`](../roles/roundtable_corporate_contract_readiness.toml)
- [`roundtable_intellectual_property_readiness`](../roles/roundtable_intellectual_property_readiness.toml)
- [`roundtable_regulatory_market_entry_readiness`](../roles/roundtable_regulatory_market_entry_readiness.toml)
- [`roundtable_employment_compliance_readiness`](../roles/roundtable_employment_compliance_readiness.toml)
- [`roundtable_bookkeeping_close_reviewer`](../roles/roundtable_bookkeeping_close_reviewer.toml)
- [`roundtable_tax_reporting_readiness`](../roles/roundtable_tax_reporting_readiness.toml)
- [`roundtable_payroll_accounting_readiness`](../roles/roundtable_payroll_accounting_readiness.toml)
- [`roundtable_receivables_payables_reviewer`](../roles/roundtable_receivables_payables_reviewer.toml)

## 3. All 20 workflow skills

- [`architecture-diagrams`](../plugins/agent-roundtable/skills/architecture-diagrams/SKILL.md)
- [`capability-selection`](../plugins/agent-roundtable/skills/capability-selection/SKILL.md)
- [`change-readiness`](../plugins/agent-roundtable/skills/change-readiness/SKILL.md)
- [`context-research`](../plugins/agent-roundtable/skills/context-research/SKILL.md)
- [`database-gate`](../plugins/agent-roundtable/skills/database-gate/SKILL.md)
- [`delivery-gate`](../plugins/agent-roundtable/skills/delivery-gate/SKILL.md)
- [`design-gate`](../plugins/agent-roundtable/skills/design-gate/SKILL.md)
- [`editorial-gate`](../plugins/agent-roundtable/skills/editorial-gate/SKILL.md)
- [`engineering-gate`](../plugins/agent-roundtable/skills/engineering-gate/SKILL.md)
- [`load-readiness`](../plugins/agent-roundtable/skills/load-readiness/SKILL.md)
- [`marketing-gate`](../plugins/agent-roundtable/skills/marketing-gate/SKILL.md)
- [`multi-model-council`](../plugins/agent-roundtable/skills/multi-model-council/SKILL.md)
- [`performance-gate`](../plugins/agent-roundtable/skills/performance-gate/SKILL.md)
- [`privacy-gate`](../plugins/agent-roundtable/skills/privacy-gate/SKILL.md)
- [`product-copy-gate`](../plugins/agent-roundtable/skills/product-copy-gate/SKILL.md)
- [`product-gate`](../plugins/agent-roundtable/skills/product-gate/SKILL.md)
- [`roundtable`](../plugins/agent-roundtable/skills/roundtable/SKILL.md)
- [`scope-gate`](../plugins/agent-roundtable/skills/scope-gate/SKILL.md)
- [`security-gate`](../plugins/agent-roundtable/skills/security-gate/SKILL.md)
- [`venture-readiness`](../plugins/agent-roundtable/skills/venture-readiness/SKILL.md)

## 4. Public harnesses, rules and quality gates

- [Project routing rules](../project/AGENTS.md) and [meeting rules](../project/ROUND_TABLE_RULES.md): review-only defaults, scope preservation, disagreement, evidence and human approval.
- [Scope checker](../checks/scope.py), [capability doctor](../checks/capability_doctor.py), [report evidence](../checks/report_evidence.py), [security evidence](../checks/security_evidence.py), [docs gate](../checks/docs_gate.py), [release evidence](../checks/release_evidence.py).
- Skill-specific optional check-review scripts: [change readiness](../plugins/agent-roundtable/skills/change-readiness/scripts/check-review.py), [database](../plugins/agent-roundtable/skills/database-gate/scripts/check-review.py), [load readiness](../plugins/agent-roundtable/skills/load-readiness/scripts/check-review.py), [marketing](../plugins/agent-roundtable/skills/marketing-gate/scripts/check-review.py), [product copy](../plugins/agent-roundtable/skills/product-copy-gate/scripts/check-review.py), [venture readiness](../plugins/agent-roundtable/skills/venture-readiness/scripts/check-review.py).
- [Release test workflow](../.github/workflows/quality.yml); local offline suite: `python3 -B -m unittest discover -s tests -v`. From a clean committed checkout, `python3 -B checks/release_evidence.py` verifies required offline gates. Read [release evidence guide](release-evidence.md), [security evidence guide](security-evidence.md) and [report evidence guide](report-evidence.md). No automatic target scanning or production execution; optional external checks require explicit scope and approval.

## 5. Optional public engineering tools

These are separate upstream packages, not dependencies bundled by Roundtable. On macOS with Homebrew already configured, inspect `brew info <formula>` and install individually, for example `brew install gitleaks`. Choose only approved tools and reviewed versions. On other OSes follow the official package's installation guide (or upstream releases).

If you have reviewed all seven packages and want them on macOS, install them individually or use:

```sh
brew install gitleaks osv-scanner govulncheck trivy sqlfluff pgformatter tbls
```

This installs the CLI tools only; it does not authorize scanning or run a check against any project.

| Tool | Purpose | Official source / installation |
|---|---|---|
| Gitleaks | Secret scanning | [Upstream](https://github.com/gitleaks/gitleaks) · [Homebrew](https://formulae.brew.sh/formula/gitleaks) |
| OSV-Scanner | Dependency vulnerability advisories | [Upstream](https://github.com/google/osv-scanner) · [Homebrew](https://formulae.brew.sh/formula/osv-scanner) |
| govulncheck | Go vulnerability analysis | [Go documentation](https://go.dev/doc/security/vuln/) · [Homebrew](https://formulae.brew.sh/formula/govulncheck) |
| Trivy | Filesystem/container vulnerability and misconfiguration scanning | [Docs](https://trivy.dev/) · [Homebrew](https://formulae.brew.sh/formula/trivy) |
| SQLFluff | SQL lint/format | [Docs](https://docs.sqlfluff.com/) · [Homebrew](https://formulae.brew.sh/formula/sqlfluff) |
| pgFormatter | PostgreSQL formatting | [Upstream](https://github.com/darold/pgFormatter) · [Homebrew](https://formulae.brew.sh/formula/pgformatter) |
| tbls | Database documentation and ERD | [Upstream](https://github.com/k1LoW/tbls) · [Homebrew](https://formulae.brew.sh/formula/tbls) |
| Git Worktree Runner (git-gtr) | Isolated Git worktrees | [Official project and installation](https://github.com/coderabbitai/git-worktree-runner) |
| k6 | Authorized performance test scenarios | [Official docs](https://grafana.com/docs/k6/latest/) · [Homebrew](https://formulae.brew.sh/formula/k6) |
| ShellCheck | Shell lint | [Upstream](https://github.com/koalaman/shellcheck) · [Homebrew](https://formulae.brew.sh/formula/shellcheck) |
| uv | Python tool/environment management | [Official docs](https://docs.astral.sh/uv/) · [Homebrew](https://formulae.brew.sh/formula/uv) |

Database credentials and production data are not needed for offline synthetic examples. Never execute schema changes, scan external hosts, or send source/credentials merely because a role suggests it. Check the public upstream release and pin a reviewed compatible version. Individual machine-specific version details are intentionally omitted. Vulnerability database freshness and OS support must be checked at use time.

### Common public development prerequisites and supporting tools

These are general developer tools, not Roundtable agents. Install only the components your host/project requires from their official sources: [Git](https://git-scm.com/), [GitHub CLI](https://cli.github.com/), [Python](https://www.python.org/), [Node.js](https://nodejs.org/), [FFmpeg](https://ffmpeg.org/), [ImageMagick](https://imagemagick.org/), [MySQL](https://dev.mysql.com/doc/), and [Redis](https://redis.io/docs/). Do not start a database or service, access its data, or alter existing version pinning merely to try an AI skill.

## 6. Other public plugins and skills (optional)

The public distribution metadata was matched with vendor repositories or official marketplace names. These tools are **not redistributed** here; follow upstream installation instructions. Their local package cache versions do not prove active installation, runtime authorization, or safety; verify current publisher, license, source, release, host support and permissions before installation. Do not mass-enable hooks, network connectors or automatic file edits.

| Package | Public upstream / official install guide | Notes |
|---|---|---|
| gstack | [garrytan/gstack](https://github.com/garrytan/gstack) · [Complete skill directory](https://github.com/garrytan/gstack/blob/main/docs/skills.md) | Product/CEO, engineering, design, DX, QA, release and review workflows; review hooks, browser, deployment and write permissions. |
| Graphify | [Graphify-Labs/graphify](https://github.com/Graphify-Labs/graphify) | Knowledge graph for code/docs; review indexing and keep project data private. |
| Playwright | [Official docs](https://playwright.dev/) · [microsoft/playwright](https://github.com/microsoft/playwright) | Browser testing with synthetic fixtures; protect signed-in sessions. |
| Superpowers | [obra/superpowers](https://github.com/obra/superpowers) | Test-first engineering, planning, independent review, verification. |
| ECC | [affaan-m/ECC](https://github.com/affaan-m/ECC) | Agent roles, skills, hooks and harness; review per-host adapters and automation. |
| Context Mode | [mksglu/context-mode installation](https://github.com/mksglu/context-mode/blob/main/docs/install/README.md) | Context management; hooks and MCP integration depend on host. |
| Context7 | [upstash/context7](https://github.com/upstash/context7) | Current library documentation; optional MCP, follow host-specific setup and access controls. |
| Redis development skills | [redis/agent-skills](https://github.com/redis/agent-skills) | Redis patterns; no live instance access by default. |
| Unslop UI | [felipebasurto/unslop-ui](https://github.com/felipebasurto/unslop-ui) | Explicitly invoke for a scoped UI review; preserve semantics and interaction logic; review changes before applying. |
| Archify | [tt-a1i/archify](https://github.com/tt-a1i/archify) | Diagram skill; optional, **not fully security-cleared**. Review source and disable automatic update checks/connections; avoid default network/repo access and outbound diagram sharing. Do not silently copy/install it. |
| Humanizer | [blader/humanizer](https://github.com/blader/humanizer) | Writing review; never change facts or fabricate attribution. |
| Anthropic skills | [anthropics/skills](https://github.com/anthropics/skills) | Choose reviewed public skills; individual license and platform may differ. |
| Adobe for creativity | [adobe/skills](https://github.com/adobe/skills) | Vendor skill/connector; may need separate account and entitlement. |
| Canva | [canva-sdks/canva-skills](https://github.com/canva-sdks/canva-skills) | Design assistance; use vendor permissions. |
| Bright Data | [brightdata/brightdata-plugin](https://github.com/brightdata/skills) | External data connector; verify allowed targets and privacy. |
| Adspirer Ads Agent | [amekala/ads-mcp](https://github.com/amekala/ads-mcp) | Optional marketing connector; never create campaigns/spend without separate approval. |
| Apollo | [apolloio/apollo-mcp-plugin](https://github.com/apolloio/apollo-mcp-plugin) | Optional CRM/prospecting; no outreach without consent. |
| Bigdata.com | [Bigdata-com/bigdata-plugins-marketplace](https://github.com/Bigdata-com/bigdata-plugins-marketplace/tree/main/plugins/bigdata-com) | External data account; source/terms apply. |
| Chronograph GP | [chronograph-pe/chronograph-gp-claude-plugin](https://github.com/chronograph-pe/chronograph-gp-claude-plugin) | Optional vendor finance connector. |
| Chronograph LP | [chronograph-pe/chronograph-lp-claude-plugin](https://github.com/chronograph-pe/chronograph-lp-claude-plugin) | Optional vendor finance connector. |
| Desktop Commander | [wonderwhy-er/DesktopCommanderMCP](https://github.com/wonderwhy-er/DesktopCommanderMCP) | Review filesystem/command authority; never grant unrestricted access. |
| Leadfeeder | [Leadfeeder/leadfeeder-mcp-plugin](https://github.com/Leadfeeder/leadfeeder-mcp-plugin) | Vendor account/lead data. |
| Miro | [miroapp/miro-ai](https://github.com/miroapp/miro-ai) | Design/collaboration; verify workspace audience. |
| Nimble | [Nimbleway/agent-skills](https://github.com/Nimbleway/agent-skills) | External web/data tools. |
| Postiz | [gitroomhq/postiz-agent](https://github.com/gitroomhq/postiz-agent) | Social publishing; drafting only until user approves posting. |
| Product tracking skills | [accoil/product-tracking-skills](https://github.com/accoil/product-tracking-skills) | Product analytics. |
| Searchfit SEO | [searchfit/searchfit-seo](https://github.com/searchfit/searchfit-seo) | Search/content assistance. |
| Slack | [slackapi/slack-mcp-plugin](https://github.com/slackapi/slack-skills-plugin) | Access subject to destination and user permission. |
| S&P Global | [kensho-technologies/spglobal-agent-skills](https://github.com/kensho-technologies/spglobal-agent-skills) | Optional commercial data; no financial decisions. |
| VibeProspecting | [explorium-ai/vibeprospecting-plugin](https://github.com/explorium-ai/vibeprospecting-plugin) | Optional marketing data. |
| Zocks | [zocks-communications/zocks-agent-plugins](https://github.com/zocks-communications/zocks-agent-plugins) | Optional vendor connector. |
| Zoom | [zoom/zoom-plugin](https://github.com/zoom/zoom-plugin-claude) | Optional meeting tools. |

### Public vendor marketplace packages

[Anthropic knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) publishes public role/workflow packages for design, product-management, engineering, marketing, brand-voice, customer-support, enterprise-search, data, finance, human-resources, operations, productivity, sales, and cowork-plugin-management. Other public marketplace packages include bio-research, legal, common-room, small-business, pdf-viewer, daloopa, blackrock-advisor-center-plugin, informatica-for-claude-platform, claude-for-financial-advisors, and intuit-quickbooks, as listed in the [official marketplace manifest](https://github.com/anthropics/knowledge-work-plugins/blob/main/.claude-plugin/marketplace.json). These are separate upstream products, not Roundtable role sets or a claim of active account connections. Check the exact package in the current public marketplace before installing it. The following is the vendor's installation approach for a compatible Claude Code client (the second command is one example, not a blanket install):

```sh
claude plugin marketplace add anthropics/knowledge-work-plugins
claude plugin install product-management@knowledge-work-plugins
```

For supported ChatGPT/Codex clients, browse the [official Plugins Directory quickstart](https://developers.openai.com/plugins/quickstart) and select required plugins by purpose. Examples: Codex Security ([docs](https://developers.openai.com/codex/security)), GitHub, Figma, Google Drive, Google Calendar, Gmail, Google Contacts, Adobe, Supermetrics and other vendor apps. Discovery, subscriptions, account connectors, runtime availability and approvals are controlled by the host. Built-in client capabilities such as browser/computer use, documents, slides, spreadsheets, PDFs, templates, cloud environment, visualization and sites are not necessarily installable standalone packages. Install only from supported directories; do not copy plan state, browser history, chat history or first-party runtime files.

## 7. Installation safety checklist

1. Review the source from the official publisher and check its license and version.
2. Prefer a pinned, reviewed release. Never run arbitrary URLs or third-party install instructions blindly.
3. Start with one disposable project, preview changes, and check exact file ownership. Do not copy private global configs, logs, keys, or worktrees.
4. Keep third-party connectors, hooks, file writes, production access, scans, paid provider calls and external posting disabled until separately approved.
5. Verify that the intended skills and roles are actually discovered by your trusted host. Run an offline fixture first; role count/planning status is not a response receipt.
6. Run the project's own tests and release checks. No test here guarantees a secure or bug-free project, or real-world throughput.

This catalog covers the public Developer Roundtable release and separately sourced public tools. Private custom configurations and unverified packages are intentionally out of scope. External packages remain maintained and licensed by their original publishers.

## 8. Optional local quality evidence
The updated scope-gate provides a private before/after Git dirty-worktree comparison and optional English Vale style suggestions. Review the [quality tools workflow](quality-tools.md) for Actionlint, Hadolint, ast-grep, Hyperfine and Vale links and separate installation guidance. These five upstream programs are not bundled or auto-installed. No hooks or private machine settings are included.
