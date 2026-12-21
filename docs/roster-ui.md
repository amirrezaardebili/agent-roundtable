# Unified local workspace (v0.8)

Open the [generated workspace example](../examples/roster-ui.example.html) from a reviewed local checkout. This is a self-contained **offline policy editor and hand-off guide**, not a running meeting or hosted service.

- **Plan**: all 198 roles start enabled. Use search, enable/disable visible results, restore defaults, or explicitly replace the selection using a team preset. Teams are curated starting points, not predictions of relevance. Set an optional participant cap, opinion-word budget, and maximum challenge rounds. The cap follows bundled catalog order, not relevance ranking. Actual host availability remains unknown.
- **Import/export**: download planner JSON with role selection and numeric limits; import a previously exported policy in the supported all-mode subset. Unsupported policies are refused rather than silently rewritten; the existing Python CLI planner still supports manual/smart and other documented fields. Recheck selection and ceilings before applying an imported policy. The page does not save files automatically or change project configuration.
- **Run**: copy the provided native Codex instruction, replace its path/question, and paste it in a fresh trusted project chat. The generated page never starts agents, invokes providers or grants implementation approval. Separate API-backed roles remain optional, bounded and require their own explicit authorization.
- **Review**: follow the explicit report generation command, or open the [fictional demo](../examples/visual-report.example.html). The report shows a supplied evidence snapshot and clearly distinguishes reported results from missing roles. No live monitoring.

## Generate a fresh workspace

From a reviewed kit checkout:

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster-ui.py --output /private/path/roundtable-workspace.html
```

Replace the path with an explicit new file inside a private directory you control. Open the HTML locally. Local JavaScript is required for editing and import/export. The generated editor is mode 0600 on POSIX; verify platform permissions before sharing. No server, dependencies, external assets, model requests, telemetry, local storage or API keys.

## Use the exported JSON

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster.py --policy /private/path/roundtable-roster.json --output /private/path/roster-plan.json
```

The planner outputs a preview only. Review it, and in the trusted project chat use `$roundtable — use my reviewed roster policy at /private/path/roundtable-roster.json and evaluate this decision: ...` (or the configured `Roundtable:` prefix). The moderator validates the exact policy, previews actual available roles and seeks substantial-session consent before dispatch. Browser downloads may use your default download folder; relocate the policy to a private path.

See the [visual report guide](visual-report.md) for recorded evidence and the [optional local desktop API panel](api-panel-ui.md). Planner ceilings count maximum planned specialist invitations/calls, not token consumption, actual agents or spending limits.

The test suite verifies the actual planner, generated HTML, CSP and validation paths; platform and interactive verification limits are reported separately.
