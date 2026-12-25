# Agent Roundtable

<img src="docs/assets/roundtable-logo.png" alt="Agent Roundtable: moderator hub with six specialist seats" width="104" height="104">

**Make better technical and product decisions before changing code.** Agent Roundtable is a local-first, read-only decision review kit with 250 original role definitions, 20 workflow skills, and a project-local installer. It helps a host coordinate independent specialist opinions, compare alternatives and identify risks, evidence gaps and acceptance tests. It does not autonomously implement or launch projects.

**Read in your language:** [English](docs/quickstart.md) · [فارسی](docs/guide.fa.md) · [العربية](docs/guide.ar.md) · [简体中文](docs/guide.zh-CN.md) · [हिन्दी](docs/guide.hi.md)

**Shareable installation catalog:** [Public agents, skills, harnesses, tools and plugins](docs/public-inventory.md) (English + Persian quick guide).

## Start in five minutes

**Try the dashboard without installing anything.** Download or clone a reviewed [release](https://github.com/amirrezaardebili/agent-roundtable/releases), then open [the generated offline workspace](examples/roster-ui.example.html) locally in your browser. It does not run a meeting, send a request, read credentials or save a policy automatically.

![Local workspace with team groups, selection controls, language menu and request ceilings; v0.12.4 workspace screenshot; 222 roles enabled at that version](docs/assets/roster-ui.png)

[Persian RTL workspace](docs/assets/roster-ui.fa.png) · [Fictional report overview](docs/assets/visual-report.png) · [Persian RTL report](docs/assets/visual-report.fa.png). The report images show synthetic opinions and counters, not a live meeting or measured model usage.

1. **Plan:** choose a small team preset for your question, or explicitly enable/disable individual roles. Set a participant cap and challenge rounds. All 250 roles are enabled by default; they are not automatically executed.
2. **Run:** download the JSON policy, move it to an existing private directory, enter the real policy path and your topic, then review and copy the generated instruction into a trusted project chat. The page never sends it automatically.
3. **Review:** collect actual recorded independent responses if your host supports them. Render a private report JSON, or explore the [fictional example report](examples/visual-report.example.html). Distinguish planned roles, actual attempts, received answers, missing evidence and unknown usage.

[Workspace guide](docs/roster-ui.md) · [Role selection](docs/roster.md) · [Visual report](docs/visual-report.md) · [Meeting flow](docs/meeting-flow.md).

## New in v0.13.0 (candidate)

[Startup blueprint](docs/startup-blueprint.md) adds 28 original specialist definitions for product, go-to-market, business development, proposal and business-plan drafting, feasibility, management, accounting and corporate legal readiness. The local workspace has focused Startup, Accounting and Legal readiness presets in five languages. All 250 native roles are enabled/planned by default, not automatically dispatched. Existing roles and 20 skills are retained; no additional dependencies or mandatory model calls. Legal and accounting profiles identify evidence gaps for qualified professionals, not professional advice or authorization to transact.

## New in v0.12.4

[Local quality tools and private worktree integrity](docs/quality-tools.md): scope-gate includes a POSIX before/after dirty-worktree comparison, two optional English Vale suggestions, and safe guidance for Actionlint, Hadolint, ast-grep, Hyperfine and Vale. The existing Code Reviewer and relevant specialists use the evidence without duplicated roles or automatic execution. No binaries, new dependency, model calls or private data are shipped. [Release notes](docs/v0.12.4-release-notes.md).

## New in v0.12.3

[Guarded debugging and bug-fix workflow](docs/debugging.md): the existing Log Analyst profile correlates minimized evidence, distinguishes hypotheses from root cause, and proposes a scoped correction and regression test. The council remains read-only; actual code changes require separate approval and a permitted development host. All 222 roles and 20 skills remain. [Release notes](docs/v0.12.3-release-notes.md).

## New in v0.12.2

Smaller offline roster HTML, less redundant roster rendering work, and faster synthetic report generation. All 222 roles stay enabled by default; role selection, report evidence and token accounting are preserved. See the [reproducible benchmark](docs/offline-performance.md) and [release notes](docs/v0.12.2-release-notes.md). No model-token or production-throughput improvement is claimed.

## New in v0.12.1

The optional API report now distinguishes response delivery from substantive readiness. A complete delivery can still have HOLD or UNKNOWN; explicit unresolved objections and missing structured evidence remain visible, and REVIEW_REQUIRED means human evidence review is needed, never verified correctness. Native workflow guidance requires a concrete counterargument and discriminating test before claiming resolution. No additional model requests are introduced by this patch. [Release notes](docs/v0.12.1-release-notes.md).

## New in v0.12

- [Project profile](docs/project-profile.md): identify allowlisted project markers locally and recommend a compact smart-mode team. The full roster remains enabled.
- [Optional API policies](docs/multi-model.md): blind critique metadata, structured unverified evidence and a reported-token stopping threshold between calls.
- [Private local history](docs/session-history.md): save minimal selected-report metadata and prepare a manual continuation plan on supported POSIX systems.
- [Visual meeting timeline](docs/visual-report.md): show supplied record order, missing or failed stages and usage coverage, without additional requests.

Planning, local history and rendering make no additional model calls. Structured evidence instructions can increase input or output tokens even without extra requests; no token or cost savings are measured. An approved panel or native review can still consume model tokens. None authorizes implementation.

**Stay informed:** [Subscribe to release-only notifications or check your installed version manually](docs/update-notifications.md). The optional check uses one explicit public GitHub request; nothing is polled, downloaded or installed automatically.

## Choose how to install

| You want… | Choose… |
|---|---|
| Only the Codex workflow skills | Community Codex plugin |
| Native role-definition files and skills inside a specific Codex project | Project installer; plugin is not a prerequisite |
| Skills or role files for Claude Code, Gemini CLI, Cursor, Grok, Antigravity, Copilot, OpenCode | [Portable host export](docs/host-compatibility.md); inspect and manually copy into your chosen test workspace |
| A report alongside a compatible chat | [Optional local MCP snapshot companion](docs/mcp-companion.md); not a dispatcher |
| Separately chosen external provider models | [Optional API council](docs/multi-model.md); user-provided keys, explicit approval and provider costs |

**Host ≠ provider.** A host loads skills and may dispatch independent agents; an external provider supplies an optional model API. Export layouts and local protocol fixtures are tested, but real-host discovery, effective permission restrictions, independent execution and inline card support must be verified against the installed host version. A role profile is not a model subscription or proof of an actual agent.

### Codex plugin (skills only)

In a compatible Codex terminal:

```sh
codex plugin marketplace add amirrezaardebili/agent-roundtable
codex plugin add agent-roundtable@agent-roundtable-community
```

Or register/select **agent-roundtable-community** in your compatible desktop Plugins Directory and install the plugin. Start a fresh trusted session; check that `$roundtable` is available. This exposes the workflow skills, not project-scoped native custom roles. See [official plugin documentation](https://developers.openai.com/plugins/build/plugins). It is a GitHub community marketplace, not a claim of a universal official-directory listing.

### Project installation (Codex)

Requires Git or a downloaded reviewed release archive and Python 3.11+. For a version-bound installation, choose a published, reviewed tag from Releases and verify the corresponding commit before installing. The **kit checkout** and your actual **project root** are separate directories.

```sh
git clone https://github.com/amirrezaardebili/agent-roundtable.git
cd agent-roundtable
python3 --version
python3 install.py --project "/path/to/your/project"
```

Replace the example path with your existing, reviewed physical project directory. The last command is a dry run (no writes). On Windows use the actual Windows path and `py -3` if `python3` is unavailable. On macOS, the actual physical path is required rather than a symbolic alias such as `/tmp`; use `pwd -P` inside your known workspace to inspect it.

After reviewing the preview:

```sh
python3 install.py --project "/path/to/your/project" --apply
```

This copies skills, role files, local evidence checkers and meeting guidance into that project only. It refuses conflicting files, symlink/junction/reparse-point ancestors and unreviewed overwrites. It does not install dependencies, register MCP, change global configuration or modify an existing `AGENTS.md`. To opt into simple request prefixes, use `--enable-routing` for both preview and apply on a fresh project; when existing instructions are present, review and copy the printed optional guidance manually instead. See [complete installation and safe upgrade steps](docs/quickstart.md).

### Other hosts: preview, export, inspect, copy

Example for Claude Code, from the reviewed kit root; the output folder must have an existing physical parent and be new or empty:

```sh
python3 host-setup.py --target claude-code --output /absolute/physical/path/roundtable-claude
python3 host-setup.py --target claude-code --output /absolute/physical/path/roundtable-claude --apply
```

The second command is a separate, explicit export—not installation into the host. Inspect its manifest, canonical role map and target guide. Copy only desired, reviewed project-relative files into a disposable trusted project, preserving existing files. The [host matrix](docs/host-compatibility.md) gives exact targets and destinations for all 11 surfaces, activation hints and a real-host verification sequence. Claude Desktop Chat uses the opt-in MCP instructions instead of Claude Code agent files.

## Your first review: keep it small

From the kit checkout, preview an explicit two-role plan (no agents or API keys required):

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster.py --mode manual --only roundtable_backend --only roundtable_api_tester --challenge-rounds 0
```

Open your **actual project** in a fresh trusted Codex session. Paste this as a conversation message, not a terminal command:

```text
$roundtable — Review a fictional API caching decision.
Use focused mode with backend and API tester only.
Preview actual availability and budget; ask before dispatch.
Read-only: no code changes, network or load tests.
Compare alternatives, privacy/staleness risks and acceptance checks.
Attribute only actual independent responses; report missing voices.
```

Use `Roundtable:`, `Roundtable focused:`, or the bilingual `میزگرد:` prefixes only if you explicitly installed or adopted project routing guidance. Otherwise call the skill directly. Full/default plans all enabled roles; manual enables only your named choices; focused/smart uses an explicit ordered shortlist. Never assume all scheduled role profiles can run at once.

### Developer idea, feature and quality examples

| Decision | Native starting point | Evidence to ask for |
|---|---|---|
| Is a software business idea viable enough to explore? | Venture preset; [Venture Readiness](docs/venture-readiness.md) | Problem evidence, explicit currency/period assumptions, three scenarios, budget/runway, staffing, launch holds, 30/60/90 outcomes; no financial action |
| Is a new feature worth building? | Feature Discovery/Acceptance preset | User problem, non-goals, alternative, measurable outcome, behavior states, acceptance, experiment guardrails; no rollout |
| Is checkout or settings copy clear? | Product Copy preset; [Product Copy Gate](docs/product-copy-gate.md) | State truth, action/consequence, recovery, consent/pricing clarity, plain language, claims, accessibility and locale checks; no publication |
| Can a migration or service handle load? | Relevant database, engineering, SRE and QA profiles | Scoped migration/recovery, baselines, synthetic load plan, correctness and latency evidence; no live database/load test |

[More meeting prompts](examples/meeting-prompts.md) · [Role directory](plugins/agent-roundtable/skills/roundtable/references/roles.md) · [Team guide](docs/teams.md).

## Local dashboard and report commands

Generate a new offline workspace in a private directory (select en, fa, ar, zh-CN or hi; RTL for fa/ar):

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster-ui.py --lang fa --output /private/path/roundtable-workspace.html
```

Try the static report renderer with the supplied fictional JSON:

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/render-report.py --input examples/visual-report.example.json --lang fa --output /private/path/example-report.html
```

These output paths must be new files in an existing private directory. For an actual report, substitute the exact reviewed private JSON—not the roster policy. The renderer is an offline snapshot, not live monitoring or a source of missing responses. [Actual report schema and integrity labels](docs/visual-report.md). [Bounded report evidence checker](docs/report-evidence.md) distinguishes inconsistent or missing evidence from approval.

## Usage, cost and safety

- Opening the dashboard, planning, exporting, local report rendering and the local snapshot viewer do not add model/API calls. Native chat/independent agent work still consumes the host's normal allowance.
- With 250 planned specialists and one possible challenge round, the plan ceiling is 500 specialist invitations, excluding moderator/host overhead. This is not actual execution, token usage or a spending limit. Focused presets and explicit caps let users reduce scope; preview and approve substantial sessions.
- Optional external providers require separately supplied model IDs/keys and explicit public-safe input, peer sharing and cost consent. The API panel permits 2–8 enabled specialists plus moderator (up to 198 configured labels); its guard is independent of the 250 native role profiles. Provider tokenizers, billing and retention vary. No automatic API dispatch or access to private code.
- Report only host/provider counters actually available, including partial usage; unknown is not zero. Missing roles are missing, not fictional opinions.
- Review-only workflows do not authorize changes, purchases, outreach, load tests or publishing. Discuss scope, exact target, acceptance and risk; obtain separate approval before implementing or any real-world action. No secrets or unapproved data in shared reports, even if the generated HTML is inert and local.

[Cost and multi-model setup](docs/multi-model.md) · [Safe workflows](docs/safe-workflows.md) · [Optional local MCP](docs/mcp-companion.md) · [Optional cloud design](docs/cloud-architecture.md) (design only; not a deployed service).

## Quality, maintenance and troubleshooting

| Need | Guide |
|---|---|
| Check source/installation/tests and evidence | [Release evidence](docs/release-evidence.md), [docs gate](docs/docs-gate.md) |
| Check scope, security, trusted tools and report consistency | [Safe workflows](docs/safe-workflows.md), [security evidence](docs/security-evidence.md), [capability doctor](docs/capability-doctor.md), [report evidence](docs/report-evidence.md) |
| Review database, performance or load readiness | [Database](docs/database.md), [load testing](docs/load-testing.md), [quality](docs/quality.md) |
| Skill missing, role unavailable, import rejected, output exists, no inline snapshot | [Troubleshooting in the quickstart](docs/quickstart.md), [host guide](docs/host-compatibility.md), [workspace](docs/roster-ui.md) |

To upgrade/remove a project install, first use its **matching old release** and the same exact reviewed target:

```sh
python3 install.py --project "/path/to/your/project" --remove
python3 install.py --project "/path/to/your/project" --remove --apply
```

Removal only deletes unchanged owned files. Modified or conflicting files cause safe refusal; preserve your own work and never delete the ownership record to force cleanup. Review the new release and preview/apply it afterward. Desktop plugin removal, portable export copies and MCP registration are separate operations; remove only the selected exact assets/config entry you added.

From a reviewed source checkout:

```sh
python3 -m unittest discover -s tests -v
python3 checks/docs_gate.py
python3 checks/release_evidence.py
```

The release evidence harness also requires Git and Node for the declared compatibility tests. Inspect actual CI jobs for the exact release; the source is not an enforcement sandbox, production validation or real-host compatibility certification.

For current v0.12.1 changes, see [release notes](docs/v0.12.1-release-notes.md), [v0.12 local review controls](docs/v0.12-release-notes.md), [v0.11.1 decision-first Markdown](docs/v0.11.1-release-notes.md), [v0.11 venture and copy gates](docs/v0.11-release-notes.md) and [all releases](https://github.com/amirrezaardebili/agent-roundtable/releases). Earlier milestones include the [v0.10 multilingual workspace and portable exports](docs/v0.10-release-notes.md), [v0.9 offline quality evidence and MCP](docs/v0.9-release-notes.md), and [v0.8 local workspace](docs/v0.8-release-notes.md).

## Independent companion projects

[Editorial Roundtable](https://github.com/amirrezaardebili/editorial-roundtable) (editorial/research) · [Legal Roundtable](https://github.com/amirrezaardebili/legal-roundtable) (jurisdiction-aware evidence and qualified review).

These are separate opt-in repositories, not dependencies or automatically installed by the developer kit.

[License](LICENSE) applies to original files only. [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md).
