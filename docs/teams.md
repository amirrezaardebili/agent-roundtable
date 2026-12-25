# Specialist teams and routing

Agent Roundtable v0.13 provides 250 original role definitions and 20 workflow skills. A role is a scoped review profile, not a model subscription, guarantee of expertise, installation of a separate toolchain, or permission to act independently on a live system.

Use the [role directory](../plugins/agent-roundtable/skills/roundtable/references/roles.md) for all exact identifiers. The extended teams below are selection guides; teams intentionally overlap at their interfaces, but one appropriate specialist is usually enough for a narrow question.

| Team | Select by decision | Examples |
|---|---|---|
| Architecture and engineering | Domain boundaries, protocols, modularity, migration, distributed transactions, network and state | CTO, software/domain/distributed consistency architect, event-driven architect, API lifecycle, GraphQL/RPC, frontend architecture, multitenancy and workflow specialists |
| Language and application development | Actual project language, framework, platform, client and build targets | Go, Laravel/PHP, Java/Spring, C#/.NET, Python, Kotlin, Swift, React Native, Flutter, React, Vue, Angular, Svelte, Rust and other stack specialists |
| Database, data and AI | Storage engine, schema, transaction, analytics, CDC, streaming, lineage, model/retrieval lifecycle | Database architect, engine specialists, storage, analytical modeling, CDC, streaming, data quality, ML lifecycle, RAG and model evaluation |
| Quality and verification | Critical paths, integration risks, device/browser matrix, correctness, resilience and acceptance | QA lead, unit, integration, API, contract, E2E, exploratory, regression, mobile, performance/load, database, property, accessibility, AI evaluation and installation testers |
| Product and strategy | Product outcomes, opportunities, scope, economics and measurable requirements | Product owner/manager, product strategy, business analyst, product analytics/operations, pricing and packaging |
| Developer venture readiness | Idea, business model, finance scenarios, cash runway, budget, workforce, portfolio, risk and 30/60/90 launch evidence | Venture business model architect, FP&A, unit economics, cash runway, budget/resource, operating model, launch readiness; complement existing product and finance roles |
| Product feature and UX copy | State truth, action/consequence, recovery, clear consent/pricing, plain language/locale and feature evidence | Product copy lead, action/error/onboarding/conversion/consent copy reviewers, localized/plain-language copy, feature discovery and acceptance |
| Design, writing and research | User evidence, experience, UI system, accessibility and content | UX researcher, information architect, interaction/service designer, design-system reviewer, UI/UX, UX writer, content designer, visual reviewer and accessibility reviewer |
| Marketing and growth | Audience, competitive evidence, positioning, channels and measurement | Market research, competitor intelligence, product marketing, growth, analytics, content/SEO, brand, channel partnership, sales enablement, customer success and lifecycle |
| Security, privacy and compliance | Trust boundaries, dependencies, identity, sensitive data and verified advisories | Security architect/reviewer/tester, application and cloud security, IAM, secrets, supply chain, cryptography, privacy engineering, compliance evidence, vulnerability triage and defensive incident reviewer |
| Platform, DevOps and SRE | Deployment safety, infrastructure, reliability, recovery and cost | Platform engineer, IaC, Kubernetes, CI/CD, SLO/error budget, capacity, disaster recovery, progressive delivery, edge delivery, incident and cloud cost |
| Delivery, people and documentation | Sequencing, flow, team-level enablement and knowledge | PMO, delivery manager, Scrum master, agile flow reviewer, people development, technical writer and documentation architect |

## How to convene a team

1. State the decision, project stack and allowed evidence. Clarify material ambiguity before any review.
2. Default all mode plans every enabled role; review verified availability, scope and budget before batch dispatch. For explicit smart/focused mode choose roughly 3–6 relevant roles; manual allowlist and disabling are supported. A role actually dispatched can abstain if not applicable. Never fabricate missing opinions.
3. Collect independent opinions first, then ask specialists to critique conflicting recommendations. Report missing voices and unverified claims explicitly.
4. Ask each role for evidence, alternatives, risks, reported confidence and proposed acceptance checks. Keep incomplete evidence, dissent and moderator synthesis separate.
5. Approve implementation or test execution separately. Do not send project data to external providers or activate tools merely because a role mentions them. Follow project and host security rules.

For an unfamiliar stack, use the general language specialist and disclose the expertise gap. For a test plan, see [Quality engineering](quality.md). For quick invocation and installation see the [Quick start](quickstart.md).

### Example

```text
Roundtable full: Compare two fictional architectures for an audio application.
Preview all enabled roles; I may narrow the roster before approving dispatch.
Ask each participating role for a concise opinion or genuine abstention.
Separate every actual initial opinion and critique, identify missing evidence,
show host-provided token usage if available, and give acceptance checks.
Review only. Do not modify files, execute tests or contact external services.
```

Use `$roundtable` when optional request-prefix routing is not enabled. The moderator should ask for separate approval before any changes.

## Shared quality bar

Ask all relevant specialists to compare standards and actual version support, correctness, security, maintainability and measurable performance. Distinguish verified facts from hypotheses. Propose a representative baseline and performance budget; no invented percent improvements or needless upgrades. Treat cost, accessibility, privacy, reliability and rollback as explicit tradeoffs, never optional sacrifices. See the [performance gate](../plugins/agent-roundtable/skills/performance-gate/SKILL.md).

## Startup blueprint
The existing specialists for product, engineering, finance, marketing, delivery and risk remain available. Use the [startup blueprint](startup-blueprint.md) for a cross-functional, evidence-backed proposal or feasibility study. Use the focused Startup, Accounting readiness and Corporate legal readiness presets separately when needed, rather than repeatedly inviting every role. Legal and accounting readiness are checklists for qualified human reviewers; they do not produce definitive advice, filings or transactions.
