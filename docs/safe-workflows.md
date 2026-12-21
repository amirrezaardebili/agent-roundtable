# Safer software workflows

Agent Roundtable promotes transferable safeguards without private project rules or examples. Apply only the relevant gates. A meeting is read-only and a recommendation does not authorize implementation.

| Failure to avoid | Practical guardrail |
|---|---|
| Wrong scope, damaged unrelated work | Clarify outcome and non-goals; inspect authorized baseline and compare exact diff. Stop on unexpected scope or unresolved ownership. |
| Unsupported implementation advice | Identify actual version, supported lifecycle and primary documentation. Keep assumptions and unknowns explicit. |
| False success or duplicated updates | Separate proposed, attempted, confirmed and unknown outcomes. Verify exact state independently; never blindly retry an uncertain write. |
| Hidden regressions | Define representative fixtures, expected results, negative controls and observed tests. Ask an independent reviewer to check evidence; no invented approvals. |
| Unnecessarily slow or costly code | Measure comparable baselines against performance budgets, consider compatibility and security, and prefer the smallest justified change. |
| Broken user experience | Preserve input and semantics; ensure meaningful pending/success/error/unknown states and accessible keyboard and assistive-technology behavior. |
| Unsafe deployments | Define recovery or rollback, migration compatibility, stop triggers, staged verification and separate release approval. Never assume a backup is restorable. |
| Private data accidentally disclosed | Use synthetic inputs, redact sensitive details, and avoid sending private files or logs to providers. Review public artifacts before sharing. |

## Offline evidence checklist

The `change-readiness` skill checks a sanitized JSON evidence record. Copy the public fictional example, replace it with safe references only, and use the explicit required keys and pass/hold/unknown states documented in that skill. Mark optional UX/release checks not applicable only with a reason.

```sh
python3 plugins/agent-roundtable/skills/change-readiness/scripts/check-review.py < review.json
```

The checker reads only stdin and reports fixed check names. It does not evaluate factual correctness, access the project, authenticate approvals, execute tests, deploy, scan for secrets, or grant permission. Exit 0 means the supplied checklist is complete; exit 10 means known hold; exit 2 means incomplete/invalid. An actual review and the applicable authorization and domain gates are still required.

After a project-local install, run the checker under `.agents/skills/change-readiness/scripts/check-review.py` instead. Do not record real secrets in the evidence file or commit private review artifacts. See [quality engineering](quality.md) and [optional integrations](integrations.md).
