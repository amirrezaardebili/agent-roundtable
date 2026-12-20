---
name: security-gate
description: Review defensive project risks, dependency advisories, secrets, and secure delivery.
---

# security-gate

Review scope, trust boundaries, least privilege, authentication, authorization, input validation, secret handling, dependency lockfiles, IaC and CI. Consult official advisories by exact installed version; record dates and affected/fixed ranges. If approved, run local scanners only on authorized paths with redacted output. No external uploads, exploitation, production access or automatic updates. Missing/failed or stale scanner data is INCOMPLETE, not PASS. Do not expose secret values. Report impact, evidence, mitigation, residual risk and safe validation plan.
