# Optional in-chat MCP snapshot viewer

Use this companion to **view** an authorized Roundtable roster or supplied meeting report alongside a conversation. It does not run a council, call a provider, read a project, change agents, or monitor a live meeting. Its single tool, `roundtable_view`, uses the included role catalog and policy planner. No added model calls, API keys, package installation, HTTP server, telemetry or account are required. Your chat host still uses its usual model/token allowance, and may retain tool inputs/outputs in the conversation. Use only explicitly approved public-safe facts, never secrets, private files, logs, credentials or private source code.

## Start safely

Obtain and inspect a released kit in a stable local folder; use Python 3.11+ and the script at `integrations/mcp/server.py`. Do not register a path in an untrusted or mutable checkout. This companion is **not** enabled by the normal kit install. It is not a remote connector, marketplace submission or automatic startup alteration. The examples below are instructions for the user to opt in; do not overwrite unrelated configuration or run unreviewed shell commands.

### Codex Desktop / CLI

In supported Codex Desktop versions, use Settings → MCP servers → Add server → STDIO (labels vary by version). Name it `agent-roundtable-ui`; command is the absolute path of your reviewed Python interpreter, and the one argument is the absolute path to `integrations/mcp/server.py`. Restart the relevant session; use the MCP server settings to check registration. Alternatively, with an inspected local CLI installation:

```sh
codex mcp add agent-roundtable-ui -- /absolute/path/to/python3 /absolute/path/to/kit/integrations/mcp/server.py
```

This user-initiated command changes your Codex MCP configuration. Remove only this companion using the same settings or `codex mcp remove agent-roundtable-ui`. Keep tool approval enabled, and only invoke for content you want in the host conversation. Text fallback is intended for non-UI clients. The interactive card is conditional on the running host advertising MCP Apps. This release does not claim verified inline rendering in Codex Desktop.

### Claude Desktop (Chat)

Use Claude Desktop's local MCP configuration, not a Claude Code-only plugin. On macOS, the configuration file is ordinarily `~/Library/Application Support/Claude/claude_desktop_config.json`; on Windows, see the official instructions linked below. Merge **only** this entry into the existing `mcpServers` map, replacing both absolute paths. Never replace unrelated servers. Restart Claude Desktop, and try a synthetic report only. Remove just this entry to disable it.

```json
{
  "mcpServers": {
    "agent-roundtable-ui": {
      "command": "/absolute/path/to/python3",
      "args": ["/absolute/path/to/kit/integrations/mcp/server.py"]
    }
  }
}
```

Claude Desktop chat's interactive-connector support does not guarantee compatibility with every local server/version. Official Desktop Extensions (.mcpb) are another packaging route, not included here. Claude Web/mobile cannot start this local stdio process from another device. This release has not verified inline rendering in a real Claude Desktop host.

### Claude Code

The terminal/Code surface has separate MCP settings and may be text-only. To opt in for the current project scope:

```sh
claude mcp add --transport stdio --scope local agent-roundtable-ui -- /absolute/path/to/python3 /absolute/path/to/kit/integrations/mcp/server.py
```

Verify the tool in `/mcp` and retain approval prompts. Remove with `claude mcp remove agent-roundtable-ui --scope local` when no longer needed. Do not commit a shared `.mcp.json` with personal paths. A Claude Code plugin with local MCP is distinct from a Chat Desktop connector. This release has not been smoke-tested in Claude Code, and does not claim terminal iframe rendering.

## Call the single read-only tool

Ask the chat host: “Use roundtable_view to show a **plan only** for the backend and API testing roles. No execution or live review.” The exact tool arguments are:

```json
{"mode":"plan","policy":{"mode":"manual","only":["roundtable_backend","roundtable_api_tester"],"challenge_rounds":0}}
```

Omit policy to plan all bundled roles. Planning is not permission to dispatch them. Policy is the same strict, validated inline object as [the roster planner](roster.md), never a file path. The output contains every catalog role with plan state and separate recorded initial response status.

For a fictional report, provide the inline tool argument object in [the synthetic fixture](../integrations/mcp/synthetic-report.json). For a real report, the caller must explicitly select and supply permitted data from actual recorded host results. The companion has no access to prior chat history or runtime telemetry. Report schema:

- `mode: "report"`, `policy` (same planner policy), `source: "host_reported"` or `"synthetic"`, and `records` array.
- Record: canonical `role` ID, `stage` (`independent`, permitted `challenge-1` or `challenge-2`, or CTO `moderator`), `status` (`ok` or `failed`), optional inert `text` (required nonempty on success, max 1,500 characters), optional `usage` object.
- Each role/stage occurs once; specialist records must belong to the computed plan; challenge records require prior successful stages. Moderator is an explicitly supplied CTO-stage record, not assumed from the specialist roster.
- Usage accepts only nonnegative integer `input_tokens`, `output_tokens`, `total_tokens` recorded for that stage. Omit unavailable counters; no guessing or estimating. All-recorded totals are unknown if any provided stage lacks the metric. This cannot establish an all-attempted total; executions omitted from the snapshot are unknown. Synthetic counters remain clearly labeled.
- No extra fields, arbitrary resource URIs, input paths, provider credentials, command, API endpoint, or persisted session state. Whole stdio message capped at 512 KiB; role IDs are checked against the catalog. A local per-process limit permits 30 tool calls per 10 seconds; subsequent calls return a recoverable tool error.

The tool returns a text report and structured data derived from the same normalized snapshot. Clients advertising the standard MCP Apps MIME type may also render the versioned `ui://agent-roundtable/v1.html` resource. UI search and disclosure sections are local; there are no action buttons that dispatch other tools. The view uses static hash-pinned inline CSS/JS, strict no-network CSP, sandboxed host messaging, and inert text nodes. The snapshot's source is a caller assertion, not independently verified; never claim actual model execution or a complete meeting from these records alone.

## Verified scope and protocol versions

This minimal Python stdlib implementation supports the intended local stdio subset of the **2026-07-28** stateless MCP core revision (server/discover, per-request version and capabilities, resultType and private zero-TTL caching hints) and the legacy **2025-11-25 and 2025-06-18** handshake revisions (initialize/initialized). All support ping, tools/list, tools/call, resources/list, resources/templates/list and resources/read. The view negotiates the **2026-01-26 MCP Apps** handshake. No HTTP, subscriptions, sampling, elicitation, tasks, multi-round-trip input or unrelated tools are implemented. These are contract-tested protocol subsets, not certification or a verified real-host compatibility claim. Unknown protocols in legacy initialize receive the newest supported legacy version per the spec. Use the text report when inline graphics are not supported.

Run the local contract tests from a reviewed checkout:

```sh
python3 -B -m unittest discover -s tests -p test_mcp_companion.py
python3 -B tests/browser_mcp_companion_smoke.py
```

The optional second command requires local Chrome/Chromium and Node with the built-in WebSocket API; it uses synthetic data in a sandboxed browser fixture and a temporary loopback DevTools test channel, not a real chat host. Installing this tool does not grant access to private project material. Before publishing a real compatibility claim, verify a clean registration, synthetic tool call, resource/card rendering, fallback and removal in that exact desktop/CLI host version; report unsupported hosts honestly.

Official references: [MCP lifecycle](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle), [MCP Apps](https://modelcontextprotocol.io/extensions/apps/overview), [MCP Apps specification](https://github.com/modelcontextprotocol/ext-apps/blob/main/specification/2026-01-26/apps.mdx), [version compatibility](https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning), [Codex MCP configuration](https://developers.openai.com/codex/mcp), [OpenAI UI docs](https://developers.openai.com/plugins/build/chatgpt-ui), [Claude local MCP](https://support.claude.com/en/articles/10949351-getting-started-with-local-mcp-servers-on-claude-desktop), [Claude connector types](https://support.claude.com/en/articles/11725091-when-to-use-desktop-and-web-connectors), [Claude Code MCP](https://code.claude.com/docs/en/mcp).

The optional snapshot UI has a local language selector (English, Persian, Arabic, Simplified Chinese, Hindi); RTL applies to Persian and Arabic. Original role IDs, stages, statuses and opinion text are not translated. Planning mode displays plan counts and does not display recorded-opinion or actual-usage sections. This selector changes only the view, in memory. Token counters must be internally consistent: a supplied total cannot be below either supplied component; when both components and total are provided, the total must equal their sum. Contradictory values are rejected rather than recomputed or silently accepted.
