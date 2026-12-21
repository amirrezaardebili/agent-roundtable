# Visual meeting report (offline)

From the unified workspace’s Review step, open the fictional sample or render an explicitly selected private JSON file using the command below. This is a local evidence viewer, not a live meeting dashboard. Use the linked sections for the moderator conclusion, coverage, usage and detailed responses.

The static HTML snapshot shows a supplied-record-order timeline (not measured elapsed time), distinct unrecorded, unavailable and failed states, the meeting flow, a moderator hub surrounded by up to eight representative seats, a complete responsive participant-seat grid, role selection and recorded outcomes, token usage when available, individual opinions and the moderator. Each seat includes text labels (colors are supplemental); all supplied participants remain in the full seat grid. This keeps the visual roundtable readable even for 222 roles. No extra model requests, browser server, JavaScript, packages, internet access or external assets are needed. It is not a live execution dashboard.

See [private session history](session-history.md) for optional metadata-only snapshots and review-only continuation plans. The separate history feature is supported on POSIX with fail-closed permissions; the HTML viewer itself remains offline.

## Decision readiness versus delivery

Starting with v0.12.1, the offline report separately displays supplied substantive readiness (HOLD, UNKNOWN or REVIEW_REQUIRED). A transport-complete report can have open objections or insufficient evidence. REVIEW_REQUIRED never equates to validated truth or permission to act. A legacy or malformed readiness field remains unknown; the viewer does not make model requests or infer closure.

## Try it with fictional data

[Download the generated example HTML](../examples/visual-report.example.html) and open it locally for a preview. This is the actual renderer output from the fictional JSON fixture.

From a reviewed kit checkout run:

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/render-report.py --input examples/visual-report.example.json --output /private/path/example-report.html
```

Replace the output path with a **new file in an existing private directory** you control, outside shared repositories. Open it locally in your browser. The example's opinions, provider labels and token counters are synthetic; no provider was called.

## Know which file you have

| Input | Use |
|---|---|
| Downloaded roster policy | Planning or native host handoff only. No actual responses. |
| Fictional report JSON | Safe renderer practice; synthetic opinions and counters. |
| Native host report JSON | Actual supplied and authorized stage records; leave missing usage and voices unknown. |
| Optional API report JSON | Review actual supplied response counters; provider retention and separate costs apply. |

Render the fictional report in Persian with `--lang fa`:

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/render-report.py --input examples/visual-report.example.json --lang fa --output /private/path/example-report-fa.html
```

Inspect supplied status separately from evidence integrity. HOLD means a contradiction; UNKNOWN means evidence/provenance is not independently established. Neither is permission to execute. The viewer is static and reads only the exact supplied report.

## Render a real report

For a separately authorized API meeting, keep the default JSON output (see [the API guide](multi-model.md)). Save it only to an approved private path, then run the same renderer with that explicit JSON input. A native meeting can export a reviewed JSON snapshot in this shape when available:

```json
{
  "status": "incomplete",
  "roster": [
    {"role": "Example reviewer", "enabled": true, "state": "selected", "reason": "Scope match"},
    {"role": "Other reviewer", "enabled": false, "state": "disabled", "reason": "User excluded"}
  ],
  "records": [
    {"role": "Example reviewer", "stage": "independent", "status": "ok", "text": "Separate opinion from the actual response."}
  ]
}
```

The optional roster contains the owner's enablement decisions and actual selection state: for example selected, eligible, disabled, not_applicable, unavailable, budget_deferred, received, failed or not_attempted. Reasons are inert text. Each role appears once in the roster. A role can be enabled yet not selected, or selected without returning a successful response. Only records supplied from actual execution count as observed responses; the roster alone does not establish that a role participated. Report genuine missing data, not simulated opinions.

Existing API reports also work without roster metadata. In that case the visualizer shows only the roles in the observed records and labels enablement unknown, rather than pretending to know the full role inventory. The input file is bounded to 16 MiB and each roster or records array to 1,500 entries. A new HTML output is created with mode 0600 on POSIX; check platform permissions before sharing. The renderer refuses existing output files. It does not scan directories, access a project or call a provider.

Outputs can contain private material even when rendered as safe inert text. Review access and keep them local; never publish an actual report or embed secrets in it. The tool does not verify claims or reconstruct omitted opinions, expenses, votes, or live telemetry. No implementation permission is implied.

For a long meeting, if the host exposes actual stage results and the owner requests ongoing views, export a new private snapshot after an authorized batch and render it locally. A planned seat, dispatched attempt and received answer are different states; do not infer live activity between snapshots. No additional inference is needed to render an already supplied snapshot.

The renderer accepts `--lang en|fa|ar|zh-CN|hi` (choose one value, e.g. `--lang fa`). Persian and Arabic use RTL layout; role IDs, evidence, opinions and source status remain literal. It labels supplied status separately from evidence: contradictory snapshots show HOLD, other snapshots remain UNKNOWN for provenance. Aggregate totals are shown only if per-record counters and supplied attempts reconcile; incomplete figures are labeled, not guessed as zero. For strict offline evidence checking use `checks/report_evidence.py` separately. No language selection requires an external service.
