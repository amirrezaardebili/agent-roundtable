# Report evidence check

From the reviewed checkout:

    python3 checks/report_evidence.py < private-report.json

Installed projects can use the corresponding checker under .agent-roundtable/checks. Input is bounded JSON from stdin. Output contains only a fixed advisory status, never report text. Duplicate keys, unsupported fields, non-finite values and invalid counters are refused; malformed or incomplete evidence returns UNKNOWN. Inconsistent role attempts, disabled roles that responded, duplicate role stages, or conflicting usage arithmetic return HOLD. PASS means the supplied complete report is internally consistent, not that its contents or provenance were independently verified, and not approval.

The checker covers standard roster/records fields from the bundled council; some legacy or host-specific reports have incomplete evidence and cannot pass. A missing per-call usage counter stays unknown, not zero. In particular a legacy report with aggregate-only usage can still be viewed privately, but cannot pass the checker. The visual renderer refuses duplicate JSON keys and invalid nonfinite constants while remaining compatible with such incomplete reports.

Do not publish private reports or credentials. This checker makes no provider calls and does not run tests against a project.
