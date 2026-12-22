# Offline workspace performance

**Scope:** Isolated checkout of v0.12.1. No model, prompt, network permission,
selection default, objection, or readiness change. Do not change project installs.

1. Compare identical synthetic 222-role workload before and after. Count writes
   on the roster for budget edits, search and toggles; check UI policy and locale
   parity. Record generation time and memory separately from interactive latency.
2. Cache immutable roster references/filter text, skip unchanged per-role writes,
   and isolate budget refresh from roster refresh. Keep the original HTML role list,
   collapsed teams, existing tab order, exact catalog IDs, validated JSON and CSP.
3. Profile renderer. Keep an optimization only if fixture output remains
   byte-identical, including warnings and unresolved objections.
4. Regenerate bundled fixtures, run all offline tests and release gates, document
   measurements/limits, and prepare a reviewable patch.
