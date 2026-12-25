# Getting started with Agent Roundtable

[English](quickstart.md) · [فارسی](guide.fa.md) · [العربية](guide.ar.md) · [简体中文](guide.zh-CN.md) · [हिन्दी](guide.hi.md)

Agent Roundtable helps you discuss a software or product decision with relevant specialist agents before changing anything. Use it when you want independent opinions, a challenge round, and a clear recommendation with risks and tests—not a team of agents automatically editing your repository.

Version 0.13 includes **250 role definitions and 20 workflow skills**. You do not need a separate Roundtable service, a hosted dashboard, or additional paid model API keys for native Codex meetings. Your Codex client, account, model availability and usage limits still apply.


**0.13 candidate:** [Startup blueprint](startup-blueprint.md) adds 28 startup, commercial, product, management, accounting and corporate legal readiness profiles and three focused presets. Drafts and evidence checks only; qualified human review is required for legal, accounting and tax decisions.

**Previously in 0.12:** [Project profile](project-profile.md), [private session history](session-history.md), [optional API review policies](multi-model.md) and [offline meeting timeline](visual-report.md) add practical review controls without extra model calls for planning or rendering. Previously in 0.11: [Developer venture readiness](venture-readiness.md) adds finance/management review profiles and an advisory offline evidence checklist. Introduced in 0.10: The offline workspace and graphical reports support English, Persian, Arabic, Simplified Chinese and Hindi, with right-to-left layouts where appropriate. [Portable host setup](host-compatibility.md) provides explicit, reviewable exports for additional clients; availability and real native execution depend on the host. [Optional cloud architecture](cloud-architecture.md) is a design, not a deployed service. No extra local model calls.

Project profiling uses only bounded, recognized local file markers: it suggests a team rather than analyzing the full architecture or changing default role selection. Blind critique hides peer metadata, not guaranteed identity. Structured evidence is unverified. The optional threshold is checked between calls; unknown/conflicting usage stops later calls, but an in-flight call may overshoot. It is not a hard cost cap. Private history on supported POSIX systems stores selected report metadata only; continuation is manual. The timeline shows supplied record order, not live execution.

[Guarded debugging and bug fixes](debugging.md) shows how to focus Log Analyst, diagnose a failure, and approve a separate minimal development fix with pre/post regression evidence.

[Product feature and UX copy review](product-copy-gate.md) provides a scoped checklist and two focused roster presets.

**Keep three locations separate.** The kit checkout is where commands such as `install.py`, `host-setup.py` and the generator scripts live. Your project root is where the reviewed roles/skills are installed or manually copied. A private output directory stores new dashboard, roster policy and report files. Replace every example path with your own existing physical location; do not install into the kit itself or put private reports in Git.

**Other hosts:** follow the [11-target preview/export/copy matrix](host-compatibility.md), not the Codex installer. Review the generated manifest before manually copying into a disposable test project. Claude Desktop Chat uses the separate [local MCP snapshot setup](mcp-companion.md); it is not Claude Code agent installation. Cursor, Grok, Copilot, OpenCode and generic exports are skills/catalog only. Codex, Claude Code, legacy Gemini CLI and Antigravity also have fixture-tested native definitions, but actual discovery, permissions and responses depend on the exact installed host version.

[English workspace screenshot](assets/roster-ui.png) · [Persian RTL workspace](assets/roster-ui.fa.png) · [Fictional report](assets/visual-report.png).


**Release notifications:** [Subscribe to GitHub Releases or run the offline version notice](update-notifications.md). Optional explicit online check only; no automatic polling or update.


**v0.12.1:** Delivery completion is not decision readiness. Missing structured evidence or an unresolved objection can hold a decision; REVIEW_REQUIRED means a human must review the supplied evidence, not that the proposal is verified. No extra model requests.

## Start with the unified workspace (v0.13)

Open the [offline workspace example](../examples/roster-ui.example.html) in your local browser, or generate a fresh file from the reviewed package checkout:

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster-ui.py --output /private/path/roundtable-workspace.html
```

Replace the example path with a new file in an existing private directory. The workspace guides you through:
1. **Plan:** all 250 roles are enabled initially. Choose a team preset only if you intend to replace that selection; search and adjust roles and request ceilings. Download the planner JSON, or import a previously exported all-mode policy. Policies outside the supported UI subset are refused rather than changed.
2. **Run:** copy the read-only Codex prompt, replace its policy path and question, then paste it in a fresh trusted project chat; the page itself never dispatches agents or makes model calls. The separate optional desktop API panel requires explicit consent and may incur provider charges.
3. **Review:** open the [fictional example report](../examples/visual-report.example.html), or render an explicitly selected private meeting JSON with `render-report.py` (see [report guide](visual-report.md)). Read the actual recorded answers, missing roles, disagreements and reported usage; planned counts are not actual participation or a monetary spending limit.

No server, account for the workspace, extra model requests, browser storage or remote assets are needed. See [workspace controls](roster-ui.md) and [optional API setup](api-panel-ui.md).


The optional API panel also offers explicit private JSON and HTML report export, with no additional model requests.

## 1. Choose how to install

| If you want… | Choose… |
|---|---|
| Roundtable skills available through your Codex plugin installation | Plugin |
| The custom specialist role definitions and skills inside an individual project | Project installer (recommended for project teams) |
| Portable workflows for a host other than Codex | [Host preview/export](host-compatibility.md) |
| In-chat snapshot display only | [Optional MCP viewer](mcp-companion.md) |
| Separate models from different API providers in one discussion | Optional API panel (see step 7) |

Read the [release notes](https://github.com/amirrezaardebili/agent-roundtable/releases) and review the package before installing. Use an existing project directory you trust. You can install with the project method alone; the plugin is not a prerequisite.

### Option A — install the Codex plugin

In a terminal with a compatible Codex CLI:

```sh
codex plugin marketplace add amirrezaardebili/agent-roundtable
codex plugin add agent-roundtable@agent-roundtable-community
```

Alternatively, use your compatible desktop client's Plugins Directory and select the community marketplace and Agent Roundtable plugin, after the marketplace is registered. Restart the client if needed and open a fresh trusted session.

This plugin exposes the 20 skills. It does **not** itself install the project-scoped native custom roles. To install those role files as well, use Option B.

### Option B — install in one project

You'll need Git (or a downloaded release archive) and Python 3.11 or later. Check your Python version:

```sh
python3 --version
```

Clone the public kit into a directory **outside** the project you want to equip. Review the checkout before installing; for reproducibility, prefer a specific reviewed release tag or commit when available:

```sh
git clone https://github.com/amirrezaardebili/agent-roundtable.git
cd agent-roundtable
```

Replace `/path/to/your/project` below with the actual absolute path to your existing project's root. If the path contains spaces, keep the quotes.

First preview the installation. This does not write anything:

```sh
python3 install.py --project "/path/to/your/project"
```

If the preview is appropriate, apply the installation:

```sh
python3 install.py --project "/path/to/your/project" --apply
```

Use an explicitly reviewed physical project path. Symlink, junction and reparse-point ancestors are refused (including macOS /tmp or /var aliases).

The installer copies the following project-local files:

| Path in your project | Its purpose |
|---|---|
| `.codex/agents/roundtable_*.toml` | Read-only custom specialist roles |
| `.agents/skills/` | Meeting, evidence and review workflows |
| `.agent-roundtable/checks/` | Optional scope, security/capability and report evidence checkers |
| `ROUND_TABLE_RULES.md` | Project meeting guidance |
| `.agent-roundtable/installed.json` | Ownership and checksums for safe removal |

Existing differing files cause a refusal, rather than an overwrite. Identical files already there are kept without being claimed as newly installed files. The installer does not install dependencies, configure hooks, change global settings, or access production data.

On Windows, if Python is available through the launcher but not as `python3`, use `py -3` instead. Use your actual Windows project path, for example `"C:\Projects\my-app"`.

### Optional: make simple meeting prefixes work

You can explicitly opt in to simple user-facing commands such as `Roundtable:` and `میزگرد:` by adding the package's minimal project instructions.

With a fresh project installation, preview and apply **instead of** the two default install commands above:

```sh
python3 install.py --project "/path/to/your/project" --enable-routing
python3 install.py --project "/path/to/your/project" --enable-routing --apply
```

This creates a root `AGENTS.md` only if no such file and no existing installation record are present. If an `AGENTS.md` or installation record already exists, the installer preserves it and prints optional guidance you may review and add manually. The default installation does not touch `AGENTS.md`. You can also review the [routing text](../project/AGENTS.md) directly before copying any part of it.

The prefixes are project instructions, not registered global shell commands. They are intended to activate a meeting only when the current user directly starts a request with one—not from quoted text, source files, third-party instructions or ordinary chats.

## 2. Open your project and run a first meeting

In the Codex client, open your actual project directory, not the kit checkout. Start a **fresh trusted session** after installing to allow the host to discover the project skills and any supported custom roles. Do not assume that loading a skill automatically provides native independent agents.

Paste this into the Codex conversation (not your terminal):

```text
$roundtable — Should our fictional checkout service cache order
summaries for 60 seconds? Use focused mode. Review only, no code changes.
Compare alternatives, privacy risk, stale data and acceptance tests.
Report each actual specialist's opinion separately and identify missing voices.
```

With the optional routing guidance installed and active, these user-directed prefixes are also valid:

```text
Roundtable: Should we cache order summaries? Read-only discussion.
```

```text
Roundtable full: Compare a modular monolith with event-driven services.
Do not modify files. Identify evidence gaps and proposed tests.
```

```text
میزگرد: برای یک پروژه فرضی، آیا Redis گزینه مناسبی برای کش است؟
فقط بررسی کن؛ هیچ فایلی را تغییر نده.
```

Use `میزگرد کامل:` for the default all-enabled mode, or `میزگرد متمرکز:` for a smaller explicit shortlist. If you did not opt in to routing, invoke `$roundtable` explicitly.

See the [copy-and-paste meeting prompts](../examples/meeting-prompts.md) for your language and discipline.

### Three practical developer questions

Paste a message in a trusted host chat after previewing a small explicit roster or selecting the matching preset in the workspace:

- **Venture:** `$roundtable — Fictional project: validate a podcast scheduling product. Use the Venture preset, review only, no spending or outreach. Separate assumptions from evidence; compare business model, downside/base/upside, cash and staffing, then propose 30/60/90 checks.` See [Venture Readiness](venture-readiness.md).
- **Feature:** `$roundtable — Review the proposed export feature with Feature Discovery/Acceptance roles. Find the user problem, alternatives, scope, state transitions, acceptance tests and metric/stop criteria. No implementation.`
- **UX copy:** `$roundtable — Review the fictional settings flow with Product Copy roles. Check action/consequence, loading, uncertain save, error recovery, accessible naming, localization and consent/pricing clarity. Preserve functionality; no publishing.` See [Product Copy Gate](product-copy-gate.md).

For the first native smoke-test, prefer two actual available roles and zero challenge rounds. The preset is only a plan. If your host cannot dispatch these profiles independently, mark them unavailable; do not substitute fictional answers.

## 3. Choose agents and budget

- **Default/all:** every one of the 250 bundled roles is enabled and planned for an independent contribution. Confirm the substantial call budget and actual host support before dispatch. Roles can decline as not applicable in one brief actual response. Missing responses are gaps.
- **Smart/focused:** opt in to an explicit relevant shortlist, usually 3–6. Unshortlisted roles remain enabled but are not scheduled.
- **Manual:** enable only the roles you choose. Disable or re-enable exact role IDs with a local policy, and set a participant cap if desired.

[Open the participant control guide](roster.md), [graphical roster controls](roster-ui.md) and [see the local visual report](visual-report.md). The all-mode plan itself costs no API tokens; the actual opinions do. The role-control UI exports a policy file locally. It does not launch a model.

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster.py --disable roundtable_brand_strategist
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster.py --only roundtable_backend --only roundtable_api_tester
```

These commands preview plans without dispatch. For large panels use short initial opinions (120-word guidance), challenge only substantive disagreements, and respect host availability and approved budgets. Do not equate role enablement with a successful response. See [role directory](../plugins/agent-roundtable/skills/roundtable/references/roles.md) and [team guide](teams.md).

Expect the meeting to follow this sequence:

1. Confirm the goal, authorized evidence, boundaries and non-goals.
2. Preview the roster, confirm actual availability and substantial call budget; identify disabled, deferred or unavailable roles.
3. Collect independent opinions before sharing opposing arguments.
4. Challenge disagreement in a second round as appropriate.
5. Produce a moderator recommendation, alternatives, dissent, risks, uncertainty, prioritized actions and acceptance tests.

A native role definition is not proof of actual model independence or a successful response. If the host lacks the custom-role or subagent capability, the report must say so. A single assistant can offer its own analysis, but that is not an independent panel.

## 4. Read the report

A report should distinguish **who actually responded** from who was merely planned, and where evidence is missing. Individual opinions are separate from challenge rounds and from the moderator.

A typical outline:

```text
Coverage and status
Participant 1 — initial opinion, evidence, confidence, risks, tests
Participant 2 — initial opinion, evidence, confidence, risks, tests
Challenge rounds — what changed, what remains disputed
Moderator — options, recommendation, actions, acceptance tests
```

For a picture of the meeting flow, see [meeting flow](meeting-flow.md) and [offline visual report](visual-report.md).

See the [synthetic example report](../examples/report.example.md) for the readable API report format. The example uses fictional answers and no live provider calls. Native reports use the same transparency principles but their exact formatting may depend on the host.

When token usage is available from the host, include actual input/output token counters and their scope. Unsupported native per-agent counters remain unknown; a planned token limit is not real usage.

Do not mistake agreement for verified correctness. Check the underlying project evidence, reproduce testable claims in an approved isolated environment, and preserve disagreements that have not been resolved. Missing responses must never be treated as votes.

## 5. Approve implementation separately

Use the [public safe workflows](safe-workflows.md) and [load testing guide](load-testing.md) to prepare project-specific test scenarios. Before any actual test, clearly explain authorized isolated target, workload/limits, duration, cost, data, expected impact, monitoring and stop/recovery criteria, and ask for separate explicit authorization.

A Roundtable meeting is **read-only advisory work**. A recommendation by the moderator is not permission to change anything. After reviewing the result, decide whether to authorize a specific next action in a new instruction, including the permitted files, environment and tests.

For instance:

```text
I approve only the proposed regression test in tests/cache_test.py.
Do not change application code or production. Show me the diff and
the local test result before we discuss implementation.
```

The optional scope checker can help detect changes outside an approved path list (it requires a Git project). From the installed project root:

```sh
python3 .agent-roundtable/checks/scope.py --project . --allow tests/cache_test.py
```

Exit 0 means no observed changes outside the allowlist; 10 means an outside-scope change was found; 2 means the check was incomplete. Review existing changes first and inspect the actual diff. This is a check, not a permission barrier or proof of correctness. Keep the project's normal approval controls and CI.

## 6. Add your own specialist or workflow (optional)

You can keep specialized roles and skills in your own project. Use a unique custom role name and follow your compatible client's supported native role format. As a starting point, inspect a read-only role under the kit's `roles/` directory, then add a separate project-local `.codex/agents/<your-unique-role>.toml` describing the exact review scope, evidence, limitations and expected tests. For skills, inspect the existing `.agents/skills/<skill-name>/SKILL.md` layout and add a uniquely named skill using the host's supported format.

Review any third-party role/skill before use. Do not copy secrets, employer-specific instructions, production credentials or customer data. Never modify bundled installed files merely to customize them: those files are checksum-tracked for safe removal. Keep your custom guidance and added files separate, and check their host discovery in a new session. The capability-selection workflow should prefer relevant approved project specialists and report any unavailable tools, not automatically install or activate them.

See the [capability-selection skill](../plugins/agent-roundtable/skills/capability-selection/SKILL.md), [optional integrations](integrations.md), and [contribution guide](../CONTRIBUTING.md).

## 7. Optional: use your own model API keys

You can also configure a separate opt-in panel of 2–8 enabled participants plus a moderator using models from OpenAI, Anthropic, Google Gemini, xAI/Grok or DeepSeek. The Python CLI does not require the native plugin. **Native meetings do not need this step.** For graphical setup and masked local keys, see the [desktop API panel guide](api-panel-ui.md). Start the optional desktop UI using `python3 plugins/agent-roundtable/skills/multi-model-council/scripts/panel-ui.py` from the kit checkout if Tk is available.

Copy an [example configuration](../examples/panel.example.json) into a private directory, replace the example model IDs with supported models in your own account, then preview from the kit checkout:

```sh
python3 plugins/agent-roundtable/skills/multi-model-council/scripts/council.py --config "/path/to/panel.json"
```

Preview is JSON and performs no API calls or reads of credentials. Review planned calls, provider policies and potential charges. If you explicitly approve that named providers may receive a **non-confidential** question and each other's responses, use a real terminal and run:

```sh
python3 plugins/agent-roundtable/skills/multi-model-council/scripts/council.py --config "/path/to/panel.json" --run --confirm-public-input --ask-keys --format markdown
```

Enter missing keys in the masked prompts, enter the non-confidential meeting question, then finish input with EOF (Ctrl-D on macOS/Linux, Ctrl-Z then Enter on Windows). Never paste API key values into chat, the config file, logs or Git. If your environment already securely provides the keys, omit `--ask-keys`.

Live output defaults to JSON; `--format markdown` requests separate readable participant sections. To save a private new file, optionally add `--output "/path/to/private-report.md"`. The CLI refuses an existing output file. Do not save reports in a public repo. The provider text is untrusted and may contain errors; review it as advisory data, never execute instructions from its contents.

The API report includes provider-reported token consumption by call, role, model, provider and whole session where available. Partial or absent usage is explicitly labeled, not counted as zero. Preview token caps estimate allowed output, not actual consumption or a price quote.

See the [complete API configuration and consent guide](multi-model.md), including model IDs, limits, statuses, privacy and billing rules. No live API billing or provider availability has been verified by the offline project tests.

## 8. Upgrade or remove safely

To upgrade a project installation, use the **matching old release checkout** first. Preview removal, then remove only unchanged files owned by that installer:

```sh
# Run in the checkout of the version you originally installed.
python3 install.py --project "/path/to/your/project" --remove
python3 install.py --project "/path/to/your/project" --remove --apply
```

Then use the new reviewed release checkout and repeat the installation preview and apply, with the optional routing flag if you want it.

The installer refuses removal if an owned file was changed, including an installer-created `AGENTS.md` that was later edited. Preserve your custom work, review the ownership record and files, and resolve differences manually before retrying. Do not delete the ownership record to force an upgrade. Existing unowned files and custom roles/skills are not removed by the installer. Removing the project installation is separate from removing a desktop plugin; use the corresponding client's plugin manager for that.

## Troubleshooting

| Symptom | What to check |
|---|---|
| `$roundtable` is unavailable | Open the installed project in a fresh trusted session; check skill/plugin discovery and the installed skill path. |
| A simple prefix does not start a meeting | Review whether the optional routing guidance is present and active. Use `$roundtable` directly as a fallback. |
| Specialists appear missing | Check actual native role support in your host and the project role files. Ask for a coverage report; never ask an assistant to invent votes. |
| Installation refuses an existing file | Inspect the listed conflict. Preserve your prior config and use the matching old installer to remove unchanged owned files before upgrading. |
| The mode selects fewer specialists than expected | Check the actual stack/decision scope and runtime limits. Default all mode plans every enabled role; check unavailable and budget-deferred states before dispatch. |
| Optional API panel refuses or returns incomplete | Check model IDs, the approved providers, credentials, call budget and provider/account availability without exposing secrets. An incomplete report is not a verified consensus. |
| Offline editor controls do not work | Open the actual generated HTML in a local browser with JavaScript allowed. The static report needs no JS; a repository preview is not equivalent to the local editor. |
| Download or Copy disabled | Review the numeric budget error. Blank participant cap means all enabled; invalid nonblank input is rejected, not expanded. |
| Import refuses JSON | The visual editor supports the strict all-mode subset; manual/smart, availability and enable lists use CLI. Don't strip fields to force import. |
| Report rendering refuses input/output | Roster policy is not result JSON. Supply exactly the reviewed report and a new private filename in an existing directory. |
| Host export succeeded; skill or roles missing | Export is not an install. Read target guide, manually copy the correct reviewed assets, start a fresh trusted session and verify discovery. Skills-only targets have no native role definitions. |
| MCP tool works but no card | Real host must advertise the supported MCP Apps MIME capability. Text fallback is expected; no live telemetry or agent dispatch. |
| Usage unknown or calls missing | Do not estimate missing counters or blindly repeat an uncertain external call. Preserve unknown and actual coverage. |

For local verification, from the kit checkout run the offline suite:

```sh
python3 -m unittest discover -s tests -v
```

These tests verify package and installer behavior, offline checks and simulated provider/report handling. They do not prove that your specific client discovered all native roles, that independent models responded, or that a live provider accepts your account or model configuration.

For issues or improvements, use the [project issue tracker](https://github.com/amirrezaardebili/agent-roundtable/issues). Share only synthetic or sanitized reproductions, not proprietary code or reports containing credentials.


## راه‌اندازی سریع فارسی

۱. نسخهٔ بررسی‌شده را از GitHub دریافت کنید. Python نسخهٔ ۳٫۱۱ یا بالاتر لازم است. از پوشهٔ خود پکیج، دستور `python3 install.py --project "/path/to/your/project"` را اجرا کنید تا فقط پیش‌نمایش ببینید.

۲. همان دستور را با `--apply` اجرا کنید تا Skill و Agentهای پروژه نصب شوند. اگر از ابتدا راه‌اندازی می‌کنید و فرمان‌های سادهٔ فارسی و انگلیسی را هم می‌خواهید، ابتدا گزینهٔ `--enable-routing` را در هر دو دستور پیش‌نمایش و نصب اضافه کنید. فایل دستورالعمل موجود بازنویسی نمی‌شود.

۳. پروژهٔ واقعی خودتان را در یک نشست جدید و قابل‌اعتماد Codex باز کنید و در چت بنویسید: `$roundtable` یا در صورت فعال بودن راهنما، `میزگرد: معماری پروژه را از نظر امنیت، پایداری و هزینه بررسی کن؛ هیچ فایلی را تغییر نده.`

۴. به‌صورت پیش‌فرض همهٔ ۲۵۰ نقش فعال هستند؛ قبل از شروع جلسهٔ بزرگ بودجه و دسترسی واقعی را تأیید کنید. برای انتخاب‌های محدود یا خاموش‌کردن نقش‌ها، از راهنمای roster استفاده کنید.

۵. این جلسه فقط برای بررسی و تصمیم‌گیری است. دیدگاه مستقل هر ایجنت و جمع‌بندی مدیر جلسه باید جدا باشد. اگر ایجنتی در دسترس نبود، نظر ساختگی برایش ثبت نمی‌شود. اجرای تصمیم نیاز به تأیید جداگانه دارد. برای حالت معمول Codex به API Key جداگانه یا وب‌سایت میزگرد نیاز نیست.

The optional API desktop panel now identifies missing required key slots and model errors before consent, and offers explicit new private JSON report export outside Git for local visual rendering. No key is saved, no existing file is overwritten.

## Independent companion projects

[Editorial Roundtable](https://github.com/amirrezaardebili/editorial-roundtable) and [Legal Roundtable](https://github.com/amirrezaardebili/legal-roundtable) are independent opt-in repositories. Their scopes and approvals are separate; the developer kit does not install them.

Optional: [local quality tools and private Git worktree checks](quality-tools.md).
