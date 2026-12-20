---
name: capability-selection
description: Use when a roundtable needs to identify relevant installed agents, skills, harnesses, tools or plugins for a project or decision.
---
# Capability selection and safe orchestration
1. Confirm topic, project boundaries, authorized sources, requested deliverable and non-goals. Read applicable repository instructions. If material scope is unknown, ask first.
2. Discover available native agents, skills, plugins and tools using the host's supported discovery surfaces. Include the bundled role directory and workflow gates. Prefer a relevant project-specific role within its own authorized project; otherwise use the bundled role. Do not duplicate equivalent roles. Skill or tool availability does not mean independent agents are available or that usage is authorized. Never dump local config, credentials, private inventory or project-specific instructions into reports or public repositories.
3. Build a coverage matrix: discipline, exact role, local capability, expected artifact/test, permitted scope, and status available/unavailable/not applicable. Select relevant roles and review actual skill guidance before use. Focused mode uses 3–6 relevant roles; full mode covers all applicable specialties in batches. Missing roles are gaps, not imaginary votes.
4. Route work to the relevant gate and tools:
   - Product/strategy: product-gate, product owner/manager/designer, market research and competitor analyst; marketing-gate for positioning and experiments.
   - UI/UX: design-gate, UI/UX, UX writer, product designer, accessibility and visual reviewer; separately reviewed design/visual tools.
   - Architecture/backend: engineering-gate, CTO, backend/front-end and stack specialists, architecture diagrams and context research. Preserve interfaces and use scoped test fixtures.
   - Database: database-gate, architect, engine specialist, migration/reliability/security/data integrity and QA; optional SQL lint/format, local diagram generator and version-matched tests.
   - Security/performance/release: security/privacy/performance/delivery/scope gates, independent defensive review, tester, DevSecOps and reliability. Use exact diffs, observable metrics, safe test fixtures, and approval boundaries.
5. Refer to the optional upstream integration catalog. Use a tool only if relevant, installed, trusted, supported and authorized for the specific inputs and effects. Do not auto-install, activate unreviewed MCP, execute arbitrary scripts, read secrets, send private data, change live state or pay for services. No third-party API calls without explicit per-session permission and non-confidential input.
6. Collect separate initial opinions, then challenge disagreement; summarize evidence, decisions, failed checks, coverage, blockers, dissent and acceptance tests. Do not treat a harness completion as correctness or implementation approval. Stop before implementation or publication; request authorization separately.
