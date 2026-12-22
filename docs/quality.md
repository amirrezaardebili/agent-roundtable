# Quality engineering and testing

The QA team is a set of **read-only reviewers**. Select the testing specialists that match the actual change, risk, technology and supported environment. These are native role definitions, not preinstalled test frameworks, credentials, device laboratories or permission to run tests.

## Choose a QA panel

| Decision or risk | Relevant roles |
|---|---|
| Business logic and invariants | Unit tester, property tester, QA automation, code reviewer |
| Component and client/server compatibility | Integration, API, consumer-contract, database and E2E testers |
| User-facing journeys | End-to-end, exploratory, usability, UAT, regression |
| Mobile and web UI | Mobile, browser compatibility, visual regression, accessibility and localization testers |
| Performance and reliability | Load, resilience, concurrency, regression and reliability reviewers |
| Data, privacy and security | Database, data quality, privacy, existing security tester and dependency reviewer |
| AI-assisted systems | AI evaluation tester, LLM reviewer, privacy and QA automation |
| Shipping upgrades | Installation tester, regression, UAT, QA lead and release manager |

The QA lead proposes risk priorities; the tester/QA automation roles coordinate broad coverage; specialized testers design precise evidence and acceptance checks. Do not duplicate every specialist on every meeting. Pick the actual available roles based on scope.

## Example request

```text
Roundtable: Review the QA strategy for a fictional mobile checkout flow.
Select applicable testing specialists. Propose unit, API/contract, integration,
E2E, mobile, accessibility, resilience and regression tests as appropriate.
Use synthetic data and state evidence gaps, acceptance criteria, risk and
test ownership. Review only; no file changes or live services.
```

Use the direct `$roundtable` skill if optional project routing is not enabled. Default all mode plans every enabled role subject to availability and approved budget; for a small specialized QA review, explicitly choose smart/focused mode or a manual shortlist.

## Expected test evidence

Each reviewer should distinguish proposed, not run, passed, failed, blocked and unavailable cases. Define the fixture, environment and version, expected behavior, observed result when available, source of evidence, and severity/priority. A coverage statistic is not proof of correct behavior. A mock or synthetic test is not a production or user research result.

The moderator records coverage gaps, dissent, risks, independently observed outcomes and a prioritized test plan. Never treat missing evidence as a pass. Before implementing tests or executing a plan, obtain separate approval for target files, permitted tools, test accounts, network, isolation and cost; avoid real data and production by default. Existing sandbox, CI and release rules apply.

For approved code changes, [quality tools and private worktree baseline](quality-tools.md) extends scope-gate with local before/after evidence for existing dirty tracked and nonignored untracked files. Select the existing Code Reviewer and applicable testers. It does not replace behavior, security or performance verification.
