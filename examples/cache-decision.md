# Example: a synthetic caching decision

Topic: cache an order summary for 60 seconds? Scope: fictional service, no live system access. Desired outcome: lower repeated read latency without leaking another customer's summary or serving unacceptable stale status.

Suggested roles: product owner (freshness requirement), backend (lookup contract), cache reviewer (key/invalidation), security/privacy (tenant isolation), database/performance (baseline workload), tester/reliability (stale/miss/failure test), CTO moderator. Ask them independently, then share conflicting findings only. A possible acceptance test is two synthetic tenants with identical order IDs; no cross-tenant response, and verify invalidation after status change. Compare latency in a disposable fixture against an uncached baseline. Do not claim the cache improves latency until measured. The result should preserve dissent and ask for a separate decision before implementation.
