# Local session history and continuation (v1)

This is an offline **review-only** snapshot tool, not a provider session resume API. It never calls a model, retries a turn, dispatches an agent, executes a plan, or searches a home directory/project for reports. Choose the exact JSON report deliberately. Keep one private directory per session and supply **cumulative** reports for that same session, using only bundled public role IDs. If a custom role is present, one snapshot is supported; a second snapshot is refused because anonymous labels cannot establish stable identity across reports. Choose a separate new private directory for any independent custom panel. A distinct session requires a different new directory.

## Commands

Run from the reviewed checkout. Replace both example paths with your own physical paths (no parent traversal or symlink/junction components); the history folder must be a new directory or an existing owner-only directory containing only valid history snapshots. Its parent must already exist. On macOS, use `pwd -P` inside your intended directory to find its physical path. For example, `/tmp` is an alias on macOS, and is refused. POSIX Linux/macOS are supported: the CLI fails closed on Windows where the Python standard library cannot establish the same no-follow descriptor traversal and owner-only permissions. Do not copy snapshots into a public repository or synchronised folder. The offline suite has platform-specific history coverage: supported POSIX hosts run 13 functional history tests plus one capability-refusal test; Windows runs one real CLI refusal test (all four commands) plus the capability-refusal test. A Windows test pass verifies refusal, not Windows history support.

```sh
python3 plugins/agent-roundtable/skills/roundtable/scripts/session-history.py save --report /private/physical/example-report.json --history /private/physical/my-session --confirm-write
python3 plugins/agent-roundtable/skills/roundtable/scripts/session-history.py list --history /private/physical/my-session
python3 plugins/agent-roundtable/skills/roundtable/scripts/session-history.py view --history /private/physical/my-session --sequence 1
python3 plugins/agent-roundtable/skills/roundtable/scripts/session-history.py plan --history /private/physical/my-session
```

Only `save` writes and requires `--confirm-write`. `list`, `view`, and `plan` validate the complete chain and do not write. `view` defaults to the latest snapshot; `plan` accepts the latest sequence only. A cumulative new snapshot must preserve previously recorded completed role/stage pairs. An interrupted or corrupted write fails closed; do not repair or override its digest to make it look valid. Start a new owner-approved history in a separately reviewed directory if necessary. Concurrent appenders cannot overwrite one another's files; avoid concurrent appends. Keep a private backup if the session matters.

The synthetic report in [examples/session-history.example.json](../examples/session-history.example.json) contains no provider text beyond a fictional marker; it illustrates successful, unattempted and unavailable evidence. The CLI's output is JSON and can be consumed locally by a compatible visual report. No actual provider call or measured usage is claimed.

## Snapshot JSON contract

An immutable `snapshot-NNNN.json` is written with exclusive creation, mode `0600`, in the chosen owner-only directory (new directory mode `0700`). Each envelope holds the following fields:

```json
{
  "schema_version": 1,
  "sha256": "sha256 of canonical payload",
  "payload": {
    "sequence": 1,
    "previous_sha256": null,
    "report_status": "incomplete",
    "planned_calls": 3,
    "attempted_calls": 1,
    "roster": [
      {"role":"roundtable_backend","state":"received","enabled":true},
      {"role":"role-001","state":"not_attempted","enabled":true}
    ],
    "records": [
      {"role":"roundtable_backend","stage":"independent","status":"complete","input_tokens":null,"output_tokens":null,"total_tokens":null}
    ],
    "evidence": "supplied-unverified"
  }
}
```

The digest is SHA-256 of compact ASCII JSON (`ensure_ascii=True`, key sorted, separators `,`/`:`) of the payload only. The first snapshot's `previous_sha256` is `null`; later snapshots identify the immediately preceding payload digest. Missing sequence numbers, unrecognised folder entries, unrecognised snapshot fields, duplicate JSON keys, malformed values, contradictory counts, duplicate role/stage records, forged digest and inconsistent known token totals are refused. This unkeyed chain detects internal inconsistency, not deletion of its final snapshots or an attacker who can rewrite the entire chain; source evidence is unverified. It is not proof of actual model calls, agreement, trust, completeness or authorization.

Only identifiers found in the bundled public role directory are retained. All other role names are replaced by `role-001`, `role-002`, etc., in first-encounter order (roster then records). The mapping is not persisted; the owner must identify these aliases from the separately selected original report, for the single snapshot. Custom aliases may not be appended or joined to an existing public-role chain. No original label, topic, prompt, response body, error detail, provider/model, credential, source path or environment is saved. Role/usage metadata may still be sensitive: retain it privately. Counts are integers or `null` (unknown), not estimated zero.

`report_status` is supplied status, not verification. Roster states preserve supplied scheduling/evidence labels; `unknown` with `enabled:null` denotes a record whose role is not in the roster. Record statuses are `complete` (supplied `ok` with a non-empty untruncated response), `failed`, `unavailable`, or `unknown`. A `complete` status is not independently authenticated. Stage values are `independent`, `moderator`, `challenge-1`, or `challenge-2`. Unrecognised/missing token metrics remain `null`; reported partial counts are not converted into total costs. An explicit conflicting total requires a null total and retains optional `conflicting_total:true`; a contradictory known total is refused. Complete reports must not contradict their roster; API-format complete reports require matching moderator synthesis and at least two distinct successful models, while native reports without the API indicator are not assumed to require a moderator.

## Continuation plan

The plan is an advisory list of actual missing/non-complete evidence from the selected latest cumulative snapshot. Each item has `role`, `stage` (possibly `null` if unknown), `state`, and `action:"review"`. Completed role/stage pairs are excluded; disabled and not-applicable roles are excluded. Failed, unavailable, deferred and unknown stages are explicitly distinguished and never retried automatically. Missing first response is reported with stage `null` rather than guessing if the role is a specialist or moderator. Planned but unallocated calls are a count, not inferred stages or model invocations. `dispatch_authorized` is always `false`. Re-identify anonymous roles, inspect original evidence, set a fresh explicit budget and secure scope, and obtain owner approval before any separate native-host action. Never claim these plans restore provider session context.

Bounds: input report ≤16 MiB, each snapshot ≤1 MiB, ≤64 snapshots per session folder, ≤1500 roster/record entries, and known numeric evidence ≤10¹⁸. A refusal returns exit code 2 with a generic diagnostic, rather than exposing source content. No extra model call is made by this feature.
