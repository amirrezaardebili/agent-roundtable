# Unified multilingual local workspace

Open the [generated workspace example](../examples/roster-ui.example.html) from a reviewed local checkout. This is a self-contained **offline policy editor and hand-off guide**, not a running meeting or hosted service.

- **Plan**: all 250 roles start enabled. Open compact team groups to see roles. Search names or English technical remits, enable/disable matching roles (including matches in collapsed groups), clear filters, restore defaults, or explicitly replace the selection using a team preset. Group actions apply to the whole named team. Presentation grouping does not change canonical planner order. Teams are curated starting points, not predictions of relevance. Set an optional participant cap, opinion-word budget, and maximum challenge rounds. The cap follows bundled catalog order, not relevance ranking. Actual host availability remains unknown.
- **Import/export**: download planner JSON with role selection and numeric limits; import a previously exported policy in the supported all-mode subset. Unsupported policies are refused rather than silently rewritten; the existing Python CLI planner still supports manual/smart and other documented fields. Recheck selection and ceilings before applying an imported policy. The page does not save files automatically or change project configuration.
- **Run**: enter a decision topic and private policy path locally, review and copy the instruction, and paste it manually into a fresh trusted project chat. Neither input is read as a file or persisted. The generated page never starts agents, invokes providers or grants implementation approval. Separate API-backed roles remain optional, bounded and require their own explicit authorization.
- **Review**: follow the explicit report generation command, or open the [fictional demo](../examples/visual-report.example.html). The report shows a supplied evidence snapshot and clearly distinguishes reported results from missing roles. No live monitoring.

## Common tasks

| Task | What to do |
|---|---|
| Smaller venture or feature panel | Apply Venture, Feature Discovery/Acceptance or Product Copy only if you want to replace the current role selection. Inspect planned invitations and cap before downloading. |
| Include/exclude a team | Expand a team to inspect IDs. Group buttons affect the whole named group; matching buttons affect filtered matches including collapsed groups. Clear filters to see the full catalog. |
| Bound the review | Blank cap means all enabled; invalid nonblank values disable download and Copy. The cap uses catalog order, so choose the relevant roles explicitly. |
| Bring your own policy | Import reviewed local all-mode JSON (64 KiB). Choices change only after validation and confirmation. CLI-only modes are refused, not silently converted. |
| Start a real review | Download to a private path, enter that actual path and topic, review prompt and paste manually into a trusted project chat; check availability and consent first. |
| Read evidence | Generate a distinct snapshot using report JSON, not selection-policy JSON; see [visual report](visual-report.md). |

Language changes affect the view, not selected IDs or numeric policy. Successfully copying a prompt does not mean a meeting ran. Actual user opinions and technical role identifiers are not translated automatically.

## Generate a fresh workspace

From a reviewed kit checkout:

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster-ui.py --output /private/path/roundtable-workspace.html
```

Select English, Persian, Arabic, Simplified Chinese, or Hindi via the page language menu, or generate the page in that language:

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster-ui.py --lang fa --output /private/path/roundtable-fa.html
```

Supported locale codes: `en`, `fa`, `ar`, `zh-CN`, `hi`. Persian and Arabic use right-to-left layout; role names, technical descriptions, IDs, provider names, command and JSON syntax stay canonical (English/LTR where applicable). Numeric inputs accept ASCII, Persian, Arabic, Devanagari and fullwidth digits; invalid nonblank values block export, and JSON numbers remain canonical. Language changes do not reset selected roles, limits or local handoff inputs. The companion report uses a separately generated snapshot; this workspace does not translate user evidence. Native OS file controls follow the browser/OS language.

Sample synthetic views: [English](assets/roster-ui.png) · [Persian](assets/roster-ui.fa.png).

Replace the path with an explicit new file inside a private directory you control. Open the HTML locally. Local JavaScript is required for editing and import/export. The generated editor is mode 0600 on POSIX; verify platform permissions before sharing. No server, dependencies, external assets, model requests, telemetry, local storage or API keys.

## Use the exported JSON

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/roster.py --policy /private/path/roundtable-roster.json --output /private/path/roster-plan.json
```

The planner outputs a preview only. Review it, and in the trusted project chat use `$roundtable — use my reviewed roster policy at /private/path/roundtable-roster.json and evaluate this decision: ...` (or the configured `Roundtable:` prefix). The moderator validates the exact policy, previews actual available roles and seeks substantial-session consent before dispatch. Browser downloads may use your default download folder; relocate the policy to a private path.

See the [visual report guide](visual-report.md) for recorded evidence and the [optional local desktop API panel](api-panel-ui.md). Planner ceilings count maximum planned specialist invitations/calls, not token consumption, actual agents or spending limits.

The test suite verifies the actual planner, generated HTML, CSP and validation paths; platform and interactive verification limits are reported separately.

The v0.13 candidate adds three focused presets: Startup blueprint (16 roles), Accounting readiness (7) and Corporate legal readiness (7). The old Venture preset remains eight roles. All 250 definitions remain enabled on a fresh page; applying a preset explicitly replaces that selection. See [startup blueprint](startup-blueprint.md). The older screenshots show their original version.
