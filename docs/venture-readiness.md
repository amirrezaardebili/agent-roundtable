# Developer venture readiness (v0.11)

Use the `venture-readiness` workflow to review a software product or project idea from zero to one. It provides 14 new read-only profiles focused on developer business and management, not a financial advisory service. No financial transactions, purchases, securities, private accounting systems, employee decisions, definitive legal/tax/accounting advice, or automatic deployment.

## Decision flow

1. **Discover:** problem, segment, evidence, value, alternative and falsifiable assumptions. Reuse product strategy, pricing, business analysis and market research.
2. **Model:** base/downside/upside monthly scenario with explicit currency, minor units, measurement period, dated sources and hypothesis labels. Revenue, variable cost and contribution are illustrative operational measures, separate from cash receipts/outflows.
3. **Plan:** budget envelope, category allocations, build/buy/exit risks, aggregate team capacity and responsibilities. Compare alternatives and opportunity cost, including deferral.
4. **Prepare launch:** customer problem, business model, pricing, procurement, staffing, engineering, security, quality, operations, risk contingency and recovery. Record blockers, responsible roles and evidence. Critical financial or staffing deficits remain HOLD even if other checks pass.
5. **Learn:** explicit 30 / 60 / 90 day objectives, metrics, targets, responsible roles and stop conditions. No automatic launch or external action.

Open the local roster workspace and choose the Venture preset (eight focused roles), or select the full Finance & management presentation group; the native default remains all 250 roles enabled/planned, not dispatched. The moderator must confirm scope, material assumptions and an explicit budget before a substantial meeting. Existing roles remain available; do not duplicate their reviews.

## Offline checker

```sh
python3 plugins/agent-roundtable/skills/venture-readiness/scripts/check-review.py < plugins/agent-roundtable/skills/venture-readiness/example.json
```

Use only sanitized aggregates or fictional evidence. The included example is entirely fictional; its PASS means the test data is arithmetically/structurally consistent, not a business recommendation.

Schema: `schema_version: 1`, `scope: developer_project`, declared three-letter currency, declared minor units per major (1/10/100/1000), monthly `period_start` (first day of month), evidence `as_of`. All money fields are integer minor units in the declared currency and period. No exchange conversion or externally sourced rates; currency validity, scenario ordering, funding adequacy and actual source authenticity are not established. `null` means unavailable, never zero.

- Assumptions: stable synthetic ID, source type (synthetic/hypothesis/observed_sanitized/quoted_public), source as-of date, sanitized source reference label and statement. Other sections reference these IDs; actual provenance and accuracy require review.
- Three scenarios: units, revenue, variable cost, contribution = revenue − variable cost; cash in/out, net cash flow = in − out, opening/closing cash = opening + net. If negative monthly net flow, approximate whole-month runway = max(0, closing cash) // abs(net cash flow). If not burning, runway must be null (not a claim of infinite runway). A negative closing balance or zero whole-month runway under assumed continuing burn is a conservative review HOLD even if supplied derived totals are omitted; it is not a solvency determination or a minimum recommended runway. This is constant-burn arithmetic, not a liquidity forecast; model timing, commitments and reserves separately.
- Budget: category estimates (engineering/product/operations/acquisition/contingency), allocation sum, limit. Over-allocation remains HOLD even if the claimed allocation sum is missing.
- Staffing: aggregate required/available full-time equivalents in tenths; gap = max(0, required − available). Gap > 0 remains HOLD even if the claimed gap is missing pending a scoped staffing decision.
- Checks: fixed named rows with pass/hold/unknown, assumption IDs and sanitized evidence. Milestones: days 30/60/90 each require metric, target, role owner, stop condition, objective and reference IDs.

The checker accepts bounded JSON via stdin only, rejects duplicate keys, unknown fields, non-integer numbers and oversized input; no input is echoed. Exit 0 PASS (supplied evidence internally consistent), 10 HOLD (contradiction, deficit or unresolved hold), 2 UNKNOWN (missing/invalid evidence). No external calls, dependencies, private access, or authority to act. Pass is not a recommendation, verified forecast, financial audit or authorization to implement.

## Reuse existing specialist roles

Venture roles complement the existing financial calculation/reconciliation reviewer, FinOps/cloud cost, product strategy, pricing/packaging, marketing/customer success, PMO/delivery, QA/security and compliance evidence. Select only roles relevant to the approved project question in focused mode.

For a complete startup plan, see [Startup blueprint](startup-blueprint.md), which extends this workflow with specialized business development, feasibility, proposal writing, management, accounting and corporate legal readiness roles. No professional determination or financial, legal or external action is authorized by a review.
