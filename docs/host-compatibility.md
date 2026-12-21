# Use Roundtable across different AI hosts

Agent Roundtable's **host** is the application that loads skills and may dispatch independent agents (Codex, Claude Code, Cursor, Gemini CLI, etc.). A **provider** is an optional external model API. The two are not interchangeable: installing the kit in an AI host does not grant access to a different model's account or API. Native host use consumes the host's usual model allowance; the optional provider panel has its own separate approvals, keys, data transfer and costs.

Roundtable's planner, gates and export bundles operate locally with Python 3.11+ and no added dependencies, provider calls, network requests or automatic model selection. A generated definition, available skill or planned role is not proof of dispatch or response. Use the host's real invocation and permissions; mark unknown/unavailable roles honestly.

## Export a host-specific bundle (new in 0.10)

The Codex project installer remains supported with stricter physical-path and ownership checks. For other environments, export to a **separate** new or empty physical local directory whose parent already exists. Run the first command from the reviewed kit checkout to see exactly what would be written:

```sh
python3 host-setup.py --target claude-code --output /absolute/physical/path/roundtable-claude
# After reviewing the preview:
python3 host-setup.py --target claude-code --output /absolute/physical/path/roundtable-claude --apply
```

Use the same command with a target from the matrix below. The exporter defaults to dry run and requires an explicit target. Replace example paths with paths on your machine. It refuses symlinked paths and parent traversals; on macOS, for instance, the physical temporary directory is usually `/private/tmp`, not the symlink `/tmp`. Do not export into global host settings or a live project. Existing unrelated content or modified exports are refused as a whole; an exact repeat is a no-op.

Each export includes a SHA-256 file manifest (`roundtable-export.json`), canonical role mapping (`roundtable-role-map.json`), a host guide and license. Syntax is deterministic and uses the same canonical roster as the kit. The output is **not** an installed plugin, global configuration or executable cloud service. For a separate isolated trusted synthetic workspace, review the hashes and contents, then manually copy only the assets you want at their shown project-relative paths. Never overwrite a conflicting host file. The user reviews and authorizes any host install/registration independently. The exporter never starts host apps, opens sessions, changes trust or approvals, writes project routers, registers MCP servers, reads credentials or installs dependencies.

For targets with native files, all canonical role IDs are preserved in the map. Codex keeps its original underscore names; generated Markdown native aliases use hyphens (for example, `roundtable_backend` → `roundtable-backend`). The host-specific definitions constrain their declared tools, but cannot guarantee host behavior or path-level access control by themselves; never use them against private/unapproved data. Follow host policy and owner scope. If tool restrictions cannot be verified, do not dispatch: mark unavailable. For targets without generated native roles, a skill remains useful for applying gates and planning. Native agent availability is unknown; do not simulate independent opinions. Cursor/Grok's documented readonly controls restrict writes but are not an exhaustive tool/egress allowlist; that is why this export does not offer native reviewer definitions. Additional hosts can use the generic bundle without assuming a particular agent/plugin format.

## Target matrix: practical export and manual copy

Use the exact target ID from the matrix below. From the reviewed kit root, substitute the target and a separate new/empty physical local output folder:

```sh
python3 host-setup.py --target TARGET --output /absolute/physical/path/export-folder
python3 host-setup.py --target TARGET --output /absolute/physical/path/export-folder --apply
```

The first command previews (no writes); apply only after inspection. Read `ROUND_TABLE_HOST_GUIDE.md`, `roundtable-export.json` (SHA-256 hashes), `roundtable-role-map.json` (canonical role IDs/aliases), and the actual produced files. Copy only reviewed assets to the same relative paths under a disposable trusted project root, preserving existing files. Do not copy a whole bundle over global settings. These steps are intentionally manual: a generated file is not proof of installation.

| Exact target | After inspecting export, copy into the test project root | Verify in the actual app |
|---|---|---|
| `codex` | `.agents/skills/` and `.codex/agents/*.toml`; prefer the owned [project installer](quickstart.md) for Codex | New trusted session; try `$roundtable`, confirm actual agent discovery and restrictions |
| `claude-code` | `.claude/skills/` and `.claude/agents/*.md` (declared Read/Grep/Glob allowlist) | Open test project in Claude Code; check skills/subagents, invoke `/roundtable` if detected |
| `claude-desktop` | Nothing: guide/map only, no Code skill or agent definitions | Manually register [local MCP snapshot](mcp-companion.md#claude-desktop-chat); test synthetic text/card if supported |
| `gemini-cli` | `.agents/skills/` and `.gemini/agents/*.md` (declared read/grep/glob) | In a supported legacy CLI, `/skills list`, activate Roundtable, check local subagents |
| `cursor` | `.agents/skills/` only | Verify your actual legacy version's skills menu; no generated native reviewer files |
| `grok-build` | `.agents/skills/` only | Agents Window; check `/roundtable` discovery; no generated native reviewer files |
| `grok-terminal` | `.grok/skills/` only | Installed Terminal UI skills menu; do not reuse Agents Window output at the wrong path |
| `antigravity` | `.agents/skills/` and `.agents/agents/*.md` (declared read/internal reply; commands off) | Exact App/CLI/IDE surface, `/roundtable` if discovered, separately verify read/internal-reply restrictions |
| `copilot-vscode` | `.agents/skills/` only | Open test workspace; activate in VS Code skills menu if supported, no native role permission claims |
| `opencode` | `.opencode/skills/` only | Explicitly activate through installed version's documented skills surface |
| `generic` | `.agents/skills/` only, or a reviewed configured directory documented by your host | Activate Roundtable manually in a compatible Agent Skills host; no assumed native agent format |

For example, with Claude Code, manually copy the two reviewed sibling trees from the export into the isolated project's `.claude` directory only when their destinations do not conflict. Keep the generated manifest outside the test project, open the project in a fresh host session, check skill discovery, and verify read-only restrictions before agreeing to two small synthetic independent reviews. For Claude Desktop Chat, do not copy Code files at all; use the one-server MCP registration instructions separately.

These are fixture-tested layouts and documented activation hints, not proof of host compatibility, real independent execution or inline rendering. If discovery or effective permissions cannot be verified, mark unavailable instead of granting broader tools. Exact repeat of an unchanged owned export is a no-op; modified or unrelated content is refused. When removing manually transferred files, use the manifest to identify exact unchanged copies and preserve custom edits.

### Important host-specific differences

- **Claude Code vs Claude Desktop Chat:** Claude Code discovers its own project skills/agents. Desktop Chat is a different surface (a local Chat MCP extension is not the same as a Code plugin). Do not load this bundle's Claude Code review definitions into the desktop Chat app by assumption. See [local MCP setup](mcp-companion.md).
- **Gemini CLI vs Antigravity:** Google now directs new users to Antigravity. Existing Gemini CLI users can use the legacy target if their installed version supports skills and local subagents. Antigravity uses the common `.agents/skills/` folder; its agent syntax is separate. Its explicit-tool restrictions are documented, but the vendor also warns of possible hangs for unknown tool names; only documented exact read and internal parent-reply tools are generated. Test your installed surface before dispatch. If the host can't safely discover/restrict an agent, mark unavailable rather than granting broader tools.
- **Cursor/Grok:** Current Cursor documentation links redirect to the Grok Build docs. Treat the legacy Cursor install, Agents Window, and Terminal UI as separate surfaces. Their discovery directories differ; use the matching export, not all exports at once. Do not infer access controls from a product name.
- **OpenCode and Copilot:** portable skills only, without assumptions about the installed version's agent permission schema. If the tool uses a different configured skills folder, consult its official docs; do not override existing configuration.

## Local MCP snapshot view

This is orthogonal to skills/native review roles. The existing optional [MCP companion](mcp-companion.md) exposes **one read-only snapshot tool**, not a dispatcher. For explicit setup, use the reviewed checkout's absolute Python/server paths and manually register the local STDIO transport according to the host's official documentation. No exported bundle writes such settings. Do not put personal paths in committed files. Hosts advertising the MCP Apps MIME capability may render the card; otherwise use text. Neither compatibility nor live telemetry is inferred from a host name.

Examples of opt-in configuration surfaces (not commands executed by the exporter):

- Codex and Claude: [companion guide](mcp-companion.md).
- Legacy Gemini CLI: [MCP server documentation](https://geminicli.com/docs/tools/mcp-server/); user-operated `gemini mcp add` can register a local stdio server in the selected scope.
- Antigravity: [migration guide](https://antigravity.google/docs/cli/gcli-migration/) describes separate MCP profiles; use its current MCP settings UI, never replace legacy config automatically.
- Grok Build / Terminal UI: [Agents Window MCP](https://docs.grok.com/build/agents-window/mcp), [Terminal UI MCP](https://docs.grok.com/build/features/mcp-servers).
- Others: a compatible local MCP client may call the tool. No inline UI guaranteed.

Windows reparse-point classification is tested with deterministic synthetic stat records on every platform; the actual directory-junction fixture is a separate opt-in Windows check. On a Windows PowerShell runner that permits junction creation, run `$env:ROUNDTABLE_WINDOWS_JUNCTION_SMOKE="1"; python -B -m unittest discover -s tests -p test_host_setup.py`. If junction creation fails, that optional check reports NOT VERIFIED/fails rather than claiming a pass. No actual Windows junction was verified on macOS, and the Windows-only check is not registered in the mandatory portable suite there.

Only synthetic fixtures were used for in-browser protocol tests. The chat host may retain conversation data and use its normal model allowance; only explicitly approved public-safe snapshots should be passed to it.

## Verification checklist

1. Run the exporter dry run and inspect expected files. Preview only must leave no new files. Apply into an isolated empty folder; verify SHA-256 manifest and exact-repeat no-op, reject symlinks/collisions.
2. Use a clean synthetic workspace and record exact host version and surface. Copy reviewed assets individually, start a fresh trusted session and verify the skill is discovered. Run the offline planner, then try a two-role plan and inspect the budget; no paid or external calls.
3. Before a native-dispatch claim, separately approve the small test within the host's normal account budget. Check actual named agent discovery and effective deny of write/shell/network actions with synthetic files, no production target or secrets. If tools differ or access is broader, stop. Run two independent reviews and record separate results, failures/unattempted roles, and known token counters only. No automatic API fallback.
4. If opting into MCP, separately register the fixed local server path. Try a synthetic plan/report and verify text fallback and, only when advertised/supported, the real inline card. Remove just the companion after the test. Report exact verified host/version/features; fixture tests are not a real host smoke test.

## Primary documentation

- [Agent Skills format](https://agentskills.io/specification)
- [Claude Code skills](https://code.claude.com/docs/en/skills) and [custom subagents](https://code.claude.com/docs/en/sub-agents)
- [Claude Desktop local MCP](https://support.claude.com/en/articles/10949351-getting-started-with-local-mcp-servers-on-claude-desktop), [connector-type distinctions](https://support.claude.com/en/articles/11725091-when-to-use-desktop-and-web-connectors)
- [Gemini CLI skills](https://geminicli.com/docs/cli/skills/), [subagents](https://geminicli.com/docs/core/subagents/), [tool names](https://geminicli.com/docs/reference/tools/)
- [Antigravity migration](https://antigravity.google/docs/cli/gcli-migration/), [skills](https://antigravity.google/docs/skills/), [subagents](https://antigravity.google/docs/subagents/)
- [Grok Build Agents Window skills](https://docs.grok.com/build/agents-window/skills), [subagents](https://docs.grok.com/build/agents-window/subagents), [Terminal UI](https://docs.grok.com/build/features/subagents)
- [VS Code skills](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference)
- [OpenCode skills](https://opencode.ai/docs/skills/)
