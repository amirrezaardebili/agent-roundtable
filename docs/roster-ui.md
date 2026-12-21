# Graphical roster editor — offline

Open the [generated roster editor](../examples/roster-ui.example.html) locally to see the bundled roles. This self-contained HTML is a lightweight **policy editor**, not a running meeting or a service. All 198 bundled roles begin enabled. Search names or remits; filter by enablement; toggle individual checkboxes, enable all, enable/disable visible results, or restore defaults.

Set an optional participant cap, an opinion-word budget, and maximum challenge rounds. The displayed estimates count maximum planned specialist invitations/calls under the policy, not actual agents, tokens or cost. A cap applies in bundled catalog order. Runtime availability and actual replies remain unknown until host verification and an authorized meeting.

## Generate a fresh editor

From a reviewed kit checkout run:

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster-ui.py --output /private/path/roster-editor.html
```

Choose an explicit new file in an existing private directory, then open it in a browser. Local JavaScript is needed for the controls and JSON download. No server, dependencies, external assets, network requests, telemetry, model calls, local storage or API keys. The generated editor is mode 0600 on POSIX; verify platform permissions before sharing.

The **Download policy JSON** button exports only role choices and numeric planning limits. Review the preview first. Your browser may use its normal download folder: move the file to a private path if necessary. The editor never writes project configuration or executes the policy.

## Use the exported JSON

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster.py --policy /private/path/roundtable-roster.json --output /private/path/roster-plan.json
```

The planner creates a preview only—verify host role availability, authorization and budget before starting any actual meeting. In the trusted project chat, say `$roundtable — use my reviewed roster policy at /private/path/roundtable-roster.json and evaluate this decision: ...` (or the configured `Roundtable:` prefix). The moderator reads only that explicitly authorized file, validates the policy, previews the actual host roster and asks for substantial-session approval before dispatch. The settings file is not automatically executed. See the [visual report guide](visual-report.md) for a separate graphical **session snapshot** with actual independent responses and unavailable or failed attempts. Neither editor nor report incurs extra model tokens.

The generated HTML, CSP script hash, catalog IDs, output permissions and JavaScript policy-builder compatibility with the actual Python planner are tested offline. This does not claim that every browser or native host has been exercised end to end.
