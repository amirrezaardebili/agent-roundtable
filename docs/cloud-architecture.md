# Cloud architecture proposal (future, optional)

**Status: design only.** Roundtable remains local-first, offline by default, open-source and free to use. No cloud account, service, domain, infrastructure, external deployment, payment, persistent key storage or model inference has been configured by this proposal. Hosting and third-party inference may have real operational costs; free source code is not a promise of free hosted model usage.

## Decision and boundaries

The local CLI/host adapters generate the canonical roster, plan and evidence snapshots. Keep that core as the single source of truth. A future self-hostable service may optionally let a user open an authorized report in a browser, manage a team and compare bounded sessions. Default use never connects outward or uploads files. It should not execute shell commands, load arbitrary repositories, access production, mount a user's home directory, invoke their local model host remotely, or auto-discover credentials.

Alternatives:
- **Local only (default now):** minimum data exposure and no service operations; no centralized team sharing.
- **Self-hosted single tenant (preferred first milestone):** each team controls storage and retention, isolates its instance and keys; still requires auth, TLS, backups and operations.
- **Optional shared service (later):** more convenient invited teams and billing controls but additional access-control, isolation, legal and operational risk; do not launch before isolation tests and owner approval.

## Proposed logical components

```text
Local kit / host adapters
    │ authorized export, schema version, preview only
    ▼
User opt-in HTTPS web UI ── authenticated API/BFF
    │                         ├── tenant/role authorization
    │                         ├── strict snapshot validator
    │                         ├── quota & budget preflight
    │                         └── audit (redacted metadata)
    ▼
Tenant-scoped ephemeral snapshot store (default no retention)
    └── optional short-lived explicit saved report, export/delete
Optional future provider execution worker (OFF, separate consent)
    ├── bounded queue, cancellation, idempotency, hard budgets
    ├── isolated tenant-scoped job and counters
    └── fixed reviewed provider connectors, no arbitrary endpoints
```

Start with a simple modular service and private-by-default UI; no microservice or queue is required for an ephemeral report viewer. The local viewer must keep working without any cloud service, DNS, account, key or telemetry. A separate provider worker is only a later design, not part of the local MCP tool or the first cloud milestone.

## Identity, boundaries and data lifecycle

- Require authenticated sessions and explicit tenant membership (owner/admin/reviewer/viewer). Derive tenant and actor from verified identity and membership; never trust a client-supplied tenant ID as authorization. Authorize every read, export, create/delete operation and job by tenant/object/action. Fail closed and return no other tenant's response. Invitations and sharing are explicit and revocable; no public report links by default.
- For a web app, use a reviewed standards-based identity provider and authorization-code flow with PKCE, strict redirect allowlist, secure HttpOnly same-site cookies, CSRF control and session expiration; no credentials or access tokens in URLs, local storage, logs or public share links. TLS always.
- No uploaded project archives or arbitrary local files in v1. Accept an explicit versioned, user-reviewed, public-safe snapshot with size/depth/role schema limits and canonical IDs. Show exactly what will leave the device, audience, retention, purpose and expected costs before submission. Snapshot labels distinguish plan, supplied evidence, synthetic example and unknown. Uploaded records are untrusted data and never executable prompts or commands.
- Default to in-memory or short-lived ephemeral processing with **no persisted reports or provider keys**; define and disclose the actual TTL before implementing. If persistent reports are separately opted in, encrypt at rest/transport, tenant-scope all rows/cache keys/object prefixes, use tenant-scoped queries and database-level isolation controls where applicable, and enforce delete/export/retention including backup policy. Test deletion and restore isolation. No content in routine analytics, access logs, support traces or audit logs; write only minimal event/actor/tenant/object/result metadata, retention-bound and protected.
- A user must explicitly approve any future external provider request after previewing minimized non-confidential input, provider/model, request count/limits and potential cost. No secret persistence by default; prefer provider credentials held locally or ephemeral scoped credentials. If a later tenant explicitly chooses managed credential storage, use a dedicated secret manager with scoped access, rotation/revocation, no browser exposure/logging/export, and limited lifetime. Never reuse or pool another tenant's provider keys. No external model fallback when native role support is unavailable.
- Browser CSP and inert text rendering remain mandatory. CSP cannot replace server-side authorization. No untrusted custom URLs, server requests to user-supplied destinations, arbitrary callbacks or plugins; prevent SSRF and cross-tenant leaks. Do not expose raw prompts, internal system instructions, private reports, or host logs.

## Capacity and cost control

No traffic capacities or performance improvement have been measured. Begin with explicit synthetic workloads and owner-approved isolated test environments, not live stress testing. Separate viewer request budget from optional inference budget. Require bounded request sizes, per-user/per-tenant and global concurrency/rate quotas, queue length/TTL, job timeout, cancellation, idempotency keys and worker limits; a rate-limit rejection must not retry endlessly. Reserve a conservative maximum budget **before** a paid job and stop further calls on cap/timeout/cancel. Track actual provider-reported token counters where available, known subtotals vs unknown; reserve budget for in-flight work and prevent concurrent overspend with atomic reservations. No artificial precision in price calculations. Use current provider rates only if verified; missing rates block paid preflight. Display actual status and unresolved evidence, not fabricated live agent activity.

For an initial viewer, measure page and API p50/p95/p99, error rate, saturation, request bytes, memory, queue depth (if any), isolation and cost under a documented synthetic workload. Define service-level objectives and resource budgets only after a baseline; no assumed production capacity. Add bounded load tests using the kit's load-readiness gate, with approved target/traffic ceiling/duration/stop rule. Graceful degradation should preserve already supplied reports, unknown states and local/offline usage during downtime.

## Phases and release gates

1. **Now:** local host export, offline planner, local MCP snapshot and truthful text/HTML report. No cloud dependency.
2. **Self-hosted viewer prototype:** synthetic snapshots only, authenticated test tenants, no providers, opt-in preview, no persistence by default. Threat model, dependencies pinned/reviewed, CI and security testing, no production deployment.
3. **Optional saved reports:** explicit retention/consent and tenant-scoped storage, deletion/export, tested backup/restore. Verify authorization matrix for every endpoint, session lifecycle, revocation, injection, XSS, oversized request, cross-tenant ID guesses, object/cache isolation and redacted audit. Must fail closed; no shared service launch on missing controls.
4. **Optional inference jobs:** only after provider/tenant/consent/budget/cancel design approval. Synthetic mocked providers first; real calls require separate explicit approved scope/cost; no auto-fallback. Fault injection for timeouts, partial results, charge uncertainty and quota races. Review privacy terms and regional/legal data requirements before any actual hosted deployment.
5. **Shared service (separate decision):** independent security/privacy review and authorized load/recovery test, ownership/on-call/incident response, operating budget, retention and backup decisions, and documented rollback. If any criterion is missing, hold deployment; local-first stays functional.

Use the kit's scope, security, privacy, performance, load-readiness and delivery gates for each phase. Never infer production authorization from this design. The result remains an optional self-hosted architecture proposal; no infrastructure or paid service has been created.

## References

- [OWASP multi-tenant application security](https://cheatsheetseries.owasp.org/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.html)
- [OWASP authorization regression testing](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Regression_Testing_Cheat_Sheet.html)
- [OWASP API1:2023 object-level authorization](https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/)
- [OWASP API4:2023 unrestricted resource consumption](https://api-security.owasp.org/editions/2023/en/0xa4-unrestricted-resource-consumption/)
- [RFC 9700 OAuth security BCP](https://www.rfc-editor.org/rfc/rfc9700.html) and [RFC 10017 browser-based applications](https://www.rfc-editor.org/rfc/rfc10017.html)
