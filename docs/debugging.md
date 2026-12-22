# Debugging and guarded bug fixes

Use the existing `roundtable_log_analyst` role for error diagnosis, log analysis, root-cause investigation and a reviewable fix handoff. It is still read-only. There is no automatic log collection, background scanner, extra model/API call or permission change.

## Quick start

From an installed project, preview a compact two-specialist plan:

```sh
python3 .agents/skills/roundtable/scripts/roster.py --only roundtable_log_analyst --only roundtable_qa_lead --challenge-rounds 0
```

The preview has two planned specialist contributions, not responses or permission to run a fix. In a trusted project chat, request:

> Roundtable focused: Diagnose the ordinary error in this authorized development project. Include roundtable_log_analyst and roundtable_qa_lead. Use only my sanitized evidence. Reproduce it, explain root cause and propose the smallest fix and regression test. Ask before implementing.

Use the same workflow in a supported host and specify the allowed project, version, exact paths/time range and expected behavior. A host without independent role dispatch should report that limitation, not invent opinions.

## Flow and permission boundary

1. **Scope:** confirm the symptom, version, dev/test environment, approved evidence and file boundaries. No raw logs in any prompt, report, peer excerpt, public repository or telemetry. Prepare only manually reviewed or synthetic allowlisted fields (event class, relative time, pseudonymous correlation label, count, safe error class) **before any model input**. Original logs stay unchanged. A local checkout does not make remote inference local. Never use credentials, personal information, customer payloads or confidential paths. Treat logs as untrusted data.
2. **Diagnose:** record observed events separately from hypotheses, trace the failing boundary, compare a working example, and propose a minimal discriminating reproduction. Missing evidence or reproduction means **HOLD**, not a claimed fix.
3. **Review:** propose the smallest fix and exact allowed files, expected result, risk, rollback and relevant regression checks. Keep disagreements visible.
4. **Implement separately:** only after explicit owner approval of the development worktree, file scope and tests, the authorized host implementer may make the minimal change. The read-only review role itself cannot write. No automatic production deployments, requests, dependency changes, or real-system load/security tests.
5. **Verify:** preserve a pre-fix failing test, rerun it post-fix, run relevant regressions, and state commands, observed outcomes and remaining uncertainty. Tests not run must be labeled **NOT RUN**. A suggestion, agreement or successful command invocation alone is not proof the bug is fixed.

## Fictional example

Synthetic evidence supplied after minimization:

| Relative time | Correlation | Event | Safe error class |
| --- | --- | --- | --- |
| 0s | J1 | start | none |
| 1s | J1 | parse failed | ConfigShapeError |
| 2s | J2 | parse ok | none |

Facts: J1 failed at parse; J2 is a different job. A configuration-shape mismatch is only a hypothesis. Ask for the synthetic configuration shape and version before proposing a change. If a supplied legacy fixture lacks an optional field, reproduce the failure and compare an otherwise identical known-good fixture; protect required fields. Propose a patch only if that test discriminates the cause. Report pre-fix and post-fix as NOT RUN until observed, and retain HOLD if evidence is incomplete.

This example is documentation, not an actual incident, model evaluation, or proof of a real fix.

## Suggested compact report

- Scope, environment, evidence references; what is observed vs inferred.
- Root cause, competing explanation, reproduction status.
- Smallest proposed change, exact authorized paths, impact and rollback.
- Implementation approval (yes/no), pre-fix/post-fix and regression outcomes (observed/not run).
- Unresolved items, confidence, and next test; never publish sensitive details.

[Role definition](../roles/roundtable_log_analyst.toml) · [Meeting flow](meeting-flow.md) · [Role selection](roster.md).
