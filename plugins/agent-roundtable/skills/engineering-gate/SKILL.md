---
name: engineering-gate
description: Review backend, frontend, API, architecture, database, queues and code correctness.
---

# engineering-gate

Identify boundaries and invariants. Trace inputs through validation/auth, services, persistence and output. Consider migration and rollback, caching, concurrency, retries, API compatibility and reproducibility. Prefer test-first changes after approval. Record exact test output and failures; no passing claim without evidence.

For engineering decisions verify actual framework, runtime and dependency versions, support status and applicable official standards from authorized evidence. Identify correctness invariants and testability before optimization. Consider measured bottlenecks, explicit performance budgets, alternatives, compatibility, security, privacy, accessibility, reliability, resource costs and operational complexity. Apply performance-gate for a reproducible baseline and acceptance plan; avoid unnecessary upgrades and premature optimization. Mark unknown or unmeasured claims, and stop before implementation without approval.
