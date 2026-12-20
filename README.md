# Agent Roundtable

**A multidisciplinary decision review kit for software and product teams.** 54 original role definitions, 16 workflow skills, and a project-local installer. Human approval before any implementation. Native Codex use needs no separate provider key or hosted Roundtable server. Optional API panels use your own provider keys and may incur provider charges and provider-specific retention. No hooks or background jobs.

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

The first command previews. The second installs project-scoped roles in `.codex/agents` and skills in `.agents/skills`, plus the local scope checker in `.agent-roundtable/checks` and optional guidance in `ROUND_TABLE_RULES.md`. Existing files are never overwritten, and AGENTS.md, project configuration, hooks and global settings are not modified. If you want automatic discovery guidance, manually add a reference to ROUND_TABLE_RULES.md in your existing AGENTS.md after review. Use a fresh Codex session in the trusted project. Do not run installation alongside concurrent changes to these paths.

Uninstall (preview first, then apply):

```sh
python3 install.py --project /path/to/your/project --remove
python3 install.py --project /path/to/your/project --remove --apply
```

Only unchanged files created by the installer are removed. Modified files cause a safe refusal; review them manually. Existing identical files are not claimed. Empty directories may remain.

## Run a meeting

> $roundtable -- topic: Should our fictional service cache order summaries for 60 seconds? Full mode. Read-only review. No code changes. Compare impact, security, failure modes, and give acceptance tests.

The moderator selects roles, requests independent first-round opinions, challenges disagreements in a second round, and reports the evidence, options, tradeoffs, unknowns, dissent and next steps. Full mode includes all applicable roles, batched within runtime limits. If the runtime lacks independent agents, it discloses this rather than inventing opinions. See [role directory](plugins/agent-roundtable/skills/roundtable/references/roles.md) and [example](examples/cache-decision.md).

## Optional multi-model API council (v0.2)

Use your own API keys for OpenAI, Claude, Gemini, Grok and DeepSeek. Choose a model per role, four meeting modes, challenge rounds, and a moderator. The native Codex-only mode remains the default; remote calls require explicit opt-in with non-confidential input. [Setup and examples](docs/multi-model.md).

## Included capabilities

Scope guard, competitive intelligence and marketing, product/PO/PM, UI/UX, UX writing, design review, backend/frontend, Laravel/Go/React, database/cache/queue/API, QA, privacy/security/DevSecOps, reliability/performance, release coordination, content and editorial review, architectural diagrams and documentation research. [Optional tools catalog](docs/integrations.md) links to separately licensed upstream tools; installation is never automatic.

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
