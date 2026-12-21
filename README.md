# Agent Roundtable

<img src="docs/assets/roundtable-logo.png" alt="Agent Roundtable: moderator hub with six specialist seats" width="104" height="104">

**A multidisciplinary decision review kit for software and product teams.** 222 original role definitions, 20 workflow skills, and a project-local installer. Human approval before any implementation. Native Codex use needs no separate provider key or hosted Roundtable server. Optional API panels use your own provider keys and may incur provider charges and provider-specific retention. No hooks or background jobs.

**Read the guide:** [English](docs/quickstart.md) · [فارسی](docs/guide.fa.md) · [العربية](docs/guide.ar.md) · [简体中文](docs/guide.zh-CN.md) · [हिन्दी](docs/guide.hi.md)

[Start here](docs/quickstart.md) · [Choose agents](docs/roster.md) · [Visual meeting](docs/visual-report.md) · [Meeting flow](docs/meeting-flow.md) · [Meeting prompts](examples/meeting-prompts.md) · [Sample report](examples/report.example.md) · [222 roles](plugins/agent-roundtable/skills/roundtable/references/roles.md) · [Optional multi-model setup](docs/multi-model.md)

| Choose | What you get |
|---|---|
| Codex plugin | Workflow skills and the role directory |
| Project install | Workflow skills, native custom role files, scope checker and optional project routing |
| Portable host export | Reviewable local bundles for 11 target surfaces; compatibility depends on actual host |
| Optional API council | A bounded panel of separately chosen providers; user-supplied keys and explicit consent |

## v0.11 — developer venture readiness and product copy

Fourteen distinct read-only finance and management roles complement existing software, product and marketing specialists. The Venture preset and a bounded [venture-readiness workflow](docs/venture-readiness.md) support idea validation, business model, scenario economics, cash runway, budget, staffing, launch evidence and 30/60/90-day review. No financial transactions, regulated investment, legal/accounting advice, private accounts or automatic launch.

Ten focused product feature and UX copy specialists plus a [product-copy quality gate](docs/product-copy-gate.md) cover state accuracy, recovery, plain language, accessibility, localization, voluntary conversion and consent/pricing clarity. Two small explicit native presets support product copy and feature discovery; no auto-publish, behavior change or fabricated claims.

## v0.10 — portable, multilingual and local-first

- A compact offline workspace and graphical evidence views in English, فارسی, العربية, 简体中文 and हिन्दी, including right-to-left layout. Canonical role IDs and actual opinion text are not translated automatically.
- [Host compatibility and setup](docs/host-compatibility.md): explicit preview/export for 11 target surfaces including Codex, Claude Code/Desktop, Cursor, Gemini CLI, Antigravity, Grok, VS Code Copilot, OpenCode and generic Agent Skills hosts. **Export layouts are fixture-tested; real host discovery, native role dispatch and inline rendering are not guaranteed.**
- Report, token-counter, ownership-state, bounded-input and committed-source evidence improvements. Keep missing evidence unknown rather than claiming a pass.
- [Optional cloud architecture](docs/cloud-architecture.md): a privacy-first, self-hostable future design with tenant isolation and cost limits. This is a design only—not a deployed or required service.

For a portable bundle, preview from a reviewed checkout, replacing the output path with a new physical local folder:

```sh
python3 host-setup.py --target claude-code --output /absolute/physical/path/roundtable-claude
```

No model request, host setup, global settings edit or external provider connection is performed by this preview. See the host guide before applying.

### Independent companion projects

[Editorial Roundtable](https://github.com/amirrezaardebili/editorial-roundtable) and [Legal Roundtable](https://github.com/amirrezaardebili/legal-roundtable) are separately maintained, opt-in repositories. They are not dependencies and are never installed by the developer kit.

## See the local workspace

Plan a review, hand it off to Codex, and inspect the recorded evidence without additional model calls for the UI.

![Agent Roundtable local workspace, displaying enabled role profiles, team controls and language selection](docs/assets/roster-ui.png)

[Persian RTL workspace](docs/assets/roster-ui.fa.png) · [Report overview](docs/assets/visual-report.png) · [Persian RTL report](docs/assets/visual-report.fa.png) · [v0.8 meeting room example](docs/assets/meeting-room.png). The report screenshots use a fictional fixture, not live agent activity or measured token usage.

## Install as a Codex plugin

```sh
codex plugin marketplace add amirrezaardebili/agent-roundtable
codex plugin add agent-roundtable@agent-roundtable-community
```

Alternatively, open the Codex/ChatGPT desktop Plugins Directory, select the marketplace **agent-roundtable-community**, and install Agent Roundtable. Restart the app if the marketplace does not appear. Compatible clients load the skills; native custom roles are installed separately via the project method. See [official plugin documentation](https://developers.openai.com/plugins/build/plugins). This is a GitHub marketplace distribution, not an official universal-directory listing.

## Install inside a project

Requires Python 3.11+ and a trusted Codex project. Clone or download a reviewed release, then from the kit checkout:

```sh
python3 install.py --project /path/to/your/project
python3 install.py --project /path/to/your/project --apply
```

The first command previews. The second installs project-scoped roles in `.codex/agents` and skills in `.agents/skills`, plus the local scope checker in `.agent-roundtable/checks` and optional guidance in `ROUND_TABLE_RULES.md`. Existing files are never overwritten. Use an explicitly reviewed physical project path; symlink, junction and reparse-point ancestors are refused (on macOS, use the reviewed physical path instead of a /tmp or /var alias). By default AGENTS.md, project configuration, hooks and global settings are not modified. To opt in to simple bilingual request prefixes, use `--enable-routing` in both preview and apply commands. On a fresh project without AGENTS.md, this creates a small owned instruction file; if AGENTS.md or a prior installation already exists, it preserves it and prints guidance to copy manually. Use a fresh Codex session in the trusted project. Do not run installation alongside concurrent changes to these paths.

Uninstall (preview first, then apply):

```sh
python3 install.py --project /path/to/your/project --remove
python3 install.py --project /path/to/your/project --remove --apply
```

Only unchanged files created by the installer are removed. Modified files cause a safe refusal; review them manually. Existing identical files are not claimed. Empty directories may remain.

## Run a meeting

In a fresh trusted project session, call the installed skill directly with `$roundtable`. If you opted into the project routing guidance, use simple request prefixes:

> Roundtable: Review the architecture of our API.
>
> میزگرد: معماری API رو بررسی کن.
>
> Roundtable full: Evaluate the database migration plan.

Default and full mode plan all 222 enabled roles, subject to availability, explicit budget and substantial-session confirmation. Focused/smart mode is opt-in and uses an explicit relevant shortlist. Manual mode and enable/disable choices are supported. The prefix triggers a read-only decision review, not code execution or implementation. No ordinary request activates it automatically. [Quick-start and troubleshooting](docs/quickstart.md) · [More meeting prompts](examples/meeting-prompts.md).

> $roundtable -- topic: Should our fictional service cache order summaries for 60 seconds? Full mode. Read-only review. No code changes. Compare impact, security, failure modes, and give acceptance tests.

The moderator selects roles, requests independent first-round opinions, challenges disagreements in a second round, and reports the evidence, options, tradeoffs, unknowns, dissent and next steps. Default all mode plans all enabled roles in bounded batches; each actual response is recorded, or the coverage gap is disclosed. If the runtime lacks independent agents, it discloses this rather than inventing opinions. See [role directory](plugins/agent-roundtable/skills/roundtable/references/roles.md) and [example](examples/cache-decision.md).

## Optional multi-model API council (v0.2)

Use your own API keys for OpenAI, Claude, Gemini, Grok and DeepSeek. Choose a model per role, four meeting modes, challenge rounds, and a moderator. The native Codex-only mode remains the default; remote calls require explicit opt-in with non-confidential input. [Setup and examples](docs/multi-model.md).

## v0.9 — verifiable quality and optional in-chat viewing

- [Offline release evidence](docs/release-evidence.md): fixed checks, versioned receipts, checksums, synthetic installer lifecycle and a pinned multi-platform CI matrix.
- [Security evidence](docs/security-evidence.md), [report validation](docs/report-evidence.md), [capability doctor](docs/capability-doctor.md), and [documentation gate](docs/docs-gate.md): bounded, read-only checks that preserve missing evidence instead of claiming it passed.
- [Optional local MCP companion](docs/mcp-companion.md): text and graphical snapshots of explicitly supplied plans/reports for compatible hosts. No extra provider calls, keys, project access, or live dispatch. Inline UI in real Codex and Claude hosts still requires verification.

## v0.8 — one local workspace, three clear steps

[Open the offline workspace example](examples/roster-ui.example.html) from a reviewed local checkout or generate a new private file:

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster-ui.py --output /private/path/roundtable-workspace.html
```

**Plan → Run → Review.** Start with every role enabled; optionally replace the selection with a curated team preset. Search, adjust the roles and request ceilings, then export the policy or import a supported previously exported policy. Copy the native Codex instruction and take it to a trusted project chat; the browser never runs an agent. Review actual meeting evidence in the offline renderer, or inspect the [fictional visual report](examples/visual-report.example.html) first. [Workspace guide](docs/roster-ui.md) · [Visual reports](docs/visual-report.md) · [Optional local API panel](docs/api-panel-ui.md).

All controls work locally. No server, account for the workspace, browser storage, external assets or extra model calls. Native host usage and separately approved external-provider calls retain their own limits and costs. Neither planned participation nor request ceilings are actual responses, token usage or spending limits.

## v0.7 — control the roundtable and its cost

| Task | How |
|---|---|
| Choose or disable roles | [Roster planner](docs/roster.md) and [role-control UI](docs/roster-ui.md) with local JSON policy export |
| Minimize calls | concise initial opinions, optional shortlist, explicit participant/round ceilings, only material disagreement challenges |
| Connect optional external models | [Local API panel](docs/api-panel-ui.md) with masked keys and explicit cost/peer-sharing consent; no keys saved |
| Visualize actual opinions | [Offline graphic meeting report](docs/visual-report.md), no added model calls |
| Avoid common mistakes | [Public safe workflows](docs/safe-workflows.md) and offline change-readiness checklist |
| Prepare high-scale project testing | [Load-readiness guide](docs/load-testing.md); project-specific plan, explicit isolated target and separate owner consent before any execution |

**222 planned does not mean 222 responded.** The default includes every enabled role, but actual availability, explicit budget, failures and runtime limits are disclosed. The optional API council allows at most eight enabled participants and has its own explicit paid-call approval; it never automatically dispatches 222 external calls.

## Specialized teams and QA (v0.6)

The role directory now includes 84 additional specialists across distinct disciplines: 24 QA/test roles, 20 engineering/data/AI roles, 20 product/design/marketing/delivery roles, and 20 security/privacy/platform/SRE roles. The existing 114 roles are preserved. Use [participant control](docs/roster.md) to choose between the default all-enabled roster and explicit smaller panels.

[Team selection guide](docs/teams.md) · [Quality engineering and testing](docs/quality.md)

Core principles: current version-matched official evidence, principled architecture, correctness and maintainability, measurable high performance and evidence-led optimization. Each relevant decision must compare risks, costs, alternatives and testable acceptance criteria without sacrificing security, privacy, accessibility or reliability. [Performance review](plugins/agent-roundtable/skills/performance-gate/SKILL.md).

## Cross-stack specialists and readable reports (v0.5)

Choose the specialists that match the actual languages, frameworks, operating systems and deployment targets of your project. The expanded [role directory](plugins/agent-roundtable/skills/roundtable/references/roles.md) covers native and cross-platform mobile, frontend frameworks, backend and systems languages, data/AI, platform and reliability, quality, accessibility and release disciplines. Focused/smart mode stays small; default all mode plans the entire enabled roster, subject to availability and approved budget. An uncovered stack can use a general specialist with verified project-specific evidence. No claim is made that every language has its own specialist or that native independent agents are available in every host.

Each meeting now requests a separate first-round opinion, evidence, recommendation, risk, confidence and test from each actual agent, then attributes critique and unresolved disagreements separately from the moderator's recommendation. No response means unavailable, not an invented vote. The API CLI still defaults to JSON; add `--format markdown` for a readable report with the actual responses separated by role and round. See the [synthetic example report](examples/report.example.md) and [CLI guidance](docs/multi-model.md). No standalone web dashboard or API access is required for native meetings.

**Token usage:** Optional API panels report actual provider response counters per call, role, model, provider and session, with known subtotals and missing usage clearly labeled. Native meetings report only usage the host exposes. Planned token caps are not consumption or cost estimates.

## Included capabilities

Scope guard, competitive intelligence and marketing, product/PO/PM, UI/UX, UX writing, design review, mobile (Kotlin/Swift/React Native/Flutter), backend and frontend specialist languages, database/cache/queue/API, QA automation, AI/data engineering, privacy/security/DevSecOps, cloud and platform engineering, reliability/performance, accessibility, localization, release coordination, documentation and FinOps. [Optional tools catalog](docs/integrations.md) links to separately licensed upstream tools; installation is never automatic.

## Marketing and competitor review (v0.4)

Eight marketing specialists cover competitive intelligence, market research, positioning, growth experiments, marketing analytics, paid media, content/SEO, and lifecycle. Use [marketing-gate](plugins/agent-roundtable/skills/marketing-gate/SKILL.md) for evidence-based recommendations and an offline evidence checklist. No campaign changes, spend or outreach.

The [capability-selection](plugins/agent-roundtable/skills/capability-selection/SKILL.md) skill instructs the moderator to select relevant local agents, skills, harnesses and available trusted tools, with explicit scope and coverage. No personal configuration is bundled or uploaded.

## Database design and review (v0.3)

Use the six database specialists for ERDs/schema design, PostgreSQL, MySQL, safe migrations, reliability and data security. The offline database evidence checklist validates completeness and reports hold conditions; it never connects to a database or executes SQL. See [database workflow, optional SQL tooling and examples](docs/database.md). The project installer includes the new roles and skill; for upgrades, safely remove the old version's unchanged owned files using its matching installer before installing the new release.

## Local scope check

Before and after an approved change, run from this checkout:

```sh
python3 checks/scope.py --project /path/to/your/project --allow app.py --allow tests/test_app.py
```

After project installation, run the same script as `python3 .agent-roundtable/checks/scope.py --project . --allow app.py` from the project root. Checks staged, unstaged and non-ignored untracked paths. Exit 10 means outside scope; 2 means incomplete. Preexisting changes will be reported too. It does not inspect ignored files, enforce write access, or prove correctness. Review the actual diff as well.

## Verify

```sh
python3 -m unittest discover -s tests -v
```

This is guidance and a file installer, not a security sandbox or proof that every agent is available. Keep project rules, CI checks and human approvals. Never give agents secrets or production access simply to use the kit. [License](LICENSE) applies to original files only.
