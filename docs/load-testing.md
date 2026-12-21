# Load testing and capacity evidence

Agent Roundtable can review a load plan and compare reported results to specified targets. It is not a load generator and does not assert that a service will handle a number of users.

## 1. Agree on the shape, not just the headcount

| Quantity | Meaning |
|---|---|
| Total users | Population in scope (registered, daily active, or another documented definition). |
| Peak concurrent users | Simultaneously active sessions in the workload, not total accounts. |
| Arrival rate | New iterations or transactions started per second. Define what an iteration represents. |
| HTTP request rate | Requests per second, potentially several per transaction. Record read/write proportions and payload sizes. |
| Successful throughput | Completed successful requests per second in the same measured window. |

Document representative dataset distributions and scale, cold/warm caches, think time, background processing, hardware, runtime and dependency versions, and measurements from representative isolated conditions. A closed user model and an open arrival-rate model can produce different response behavior; select a model that reflects the scenario. Separately define active sessions and actual inflight work.

## 2. Test readiness

- Explicit environment and owner-approved scope: isolated synthetic or separately approved isolated environment. No live traffic, real accounts, secrets, or production in this workflow.
- Predefine realistic target load, latency SLOs (p95 and p99 with units, plus agreed per-operation constraints), maximum error percentage and minimum successful throughput. Specify how failures/timeouts/dropped work count. Agree on the baseline and compare identical conditions.
- Smoke first; model normal and peak load, bounded stress and longer soak where applicable. Explain why any stress/soak test is not applicable.
- Observe client/worker capacity and abandoned/dropped work as well as server CPU, memory, I/O, network, pools, queue lag, storage and locks. Define ramp, duration, samples, metric windows, repeatability and stop conditions before execution.
- Preserve correctness, tenant isolation, data integrity and security. Define safe stop, recovery to baseline, rollback owner and rollback verification. Review changes separately.

## 3. Offline load checklist

```sh
python3 plugins/agent-roundtable/skills/load-readiness/scripts/check-review.py < plugins/agent-roundtable/skills/load-readiness/example.json
```

The example is fictional. It contains planned measures, not measured capacity. Run from the kit checkout; in an installed project use the corresponding script in `.agents/skills/load-readiness/`. Input only a sanitized JSON evidence summary with exact keys matching the example. No endpoint, credentials, private logs, or sensitive identifiers belong in the report.

For a **plan**, set mode to `plan`; every required evidence row has status `planned` and a brief nonempty evidence summary. For **observed** evidence, set mode to `observed`; each required evidence row has status `observed` and describes what was actually checked (including comparable baseline, conditions, observation window and redacted provenance). Add an `observed` object:

```json
{
  "peak_concurrent_users": 100,
  "arrivals_per_second": 50,
  "requests_per_second": 100,
  "p95_ms": 180,
  "p99_ms": 300,
  "error_rate_percent": 0.5,
  "successful_throughput_rps": 99.5,
  "duration_seconds": 600,
  "sample_count": 60000
}
```

These numbers are synthetic illustrations, not benchmark results. Enter actual reported measurements for a real reviewed run; use the same time window and definitions as the goals. The checker uses numerical comparison to target thresholds only for the observed form, not a plan. The reviewer must still verify achieved distributions and conditions, raw measurements, baseline, whether requirements and stops were honored, representativeness and uncertainties.

Each row may be `hold` with a reason; stress/soak may be `not_applicable` with a reason. Missing or unknown fields fail completeness. Exit codes: **0 complete checklist**, **2 incomplete/invalid**, **10 hold**. This only tests the shape and threshold comparison of submitted summaries. Complete evidence is not independent verification, authorization, a release decision or a capacity guarantee.

## Optional official tool references

- [Grafana k6 API load testing](https://grafana.com/docs/k6/latest/testing-guides/api-load-testing/)
- [k6 scenario executors](https://grafana.com/docs/k6/latest/using-k6/scenarios/executors/) and [thresholds](https://grafana.com/docs/k6/latest/using-k6/thresholds/)
- [k6 metrics](https://grafana.com/docs/k6/latest/using-k6/metrics/reference/) including dropped iterations
- [Locust quick start](https://docs.locust.io/en/stable/quickstart.html) and [distributed generation](https://docs.locust.io/en/stable/running-distributed.html)

These are optional references, not bundled tools. Before installing or running, review exact versions, licensing and scope, and arrange separate authorization. Start with disposable simulations; never send load to an unapproved endpoint.

## Installed-project walkthrough

From your own project conversation, request:

> `$load-readiness` — prepare a bounded load test plan for this project. Inspect relevant local project files only; do not install tools, change files or run tests yet. Distinguish workload assumptions from evidence.

Or use `Roundtable: prepare a load test plan for this project`.

The reviewer should inspect authorized manifests/locks and declared versions, architecture/runbooks, routes and critical handlers, local test fixtures, persistence/queue configuration and declared resource budgets. Map representative user journeys to component work (queries, writes, queue tasks, external calls) and report suspected bottlenecks as hypotheses. Do not copy private source outside the project. Ask about only unresolved material assumptions, such as peak active sessions, arrival rate, RPS mix, traffic seasonality, baseline, agreed SLOs and permitted test environment.

### Example scenario table

All figures below are **fictional planning placeholders**, not recommendations or measured limits. In a hypothetical service with 10,000 registered accounts, an expected 100 simultaneous active sessions and 50 transaction starts per second, two requests per transaction on average could imply approximately 100 requests per second. Actual rates depend on retries, fan-out, think time, background work and latency, which the reviewer must verify. Do not equate 10,000 registered accounts with 10,000 concurrent sessions.

| Stage | Workload proposal | Observation and safe decision |
|---|---|---|
| Smoke | A few synthetic sessions, one read and one write; short duration | Correct responses, data invariants, no unexpected destinations |
| Expected peak | Documented mix, ramp toward 50 transaction starts/s and 100 requests/s; known sample size and window | p95, p99, errors, successful throughput, generator and service saturation |
| Bounded stress | Authorized staged increases around peak; explicit max and stop thresholds | Locate the first sustained saturation; abort on stop criteria, never force a failure |
| Soak | Approved sustained representative peak window | Observe memory, queues, connection pools and latency drift; recover to baseline |

For a script proposal, describe synthetic dataset setup, isolation of stores and queues, fixed environment/resource versions, scenario schedule, fixture cleanup, metric naming and threshold definitions. Prefer a disposable environment and documented local targets. The owner must approve exact test files, environment, load ceiling, time/cost, abort criteria and execution before the runner is used. Report what actually ran, what did not, and confidence limits. If no approved environment or measured evidence exists, return a plan and mark capacity unverified.

## Owner consent before running

Show a clear preflight to the owner: purpose (defensive capacity validation), exact isolated target and allowed operations, workload/request rate/concurrency ceiling, test data, start time and duration, expected cost and impact, monitoring and named stop/rollback criteria. Request an explicit confirmation for execution, separately from preparation or script changes. If any target, authorization or safety condition is unknown, stop at the plan. No attacks or unapproved live endpoints.
