---
name: roundtable
description: Run a read-only multidisciplinary Agent Roundtable to evaluate a decision, surface disagreement and recommend next steps.
---

# roundtable

1. Establish the topic, desired outcome, constraints, non-goals, authorized evidence and completion criteria. Ask only about material ambiguity. Do not write to the project or external services.
2. Apply the capability-selection skill to discover relevant locally available roles, skills, harnesses, tools and plugins, then select specialists from [the role directory](references/roles.md). Document chosen capabilities and omissions. Never expose local inventory or auto-activate tools. Offer focused mode (3–6 roles) or full mode (all applicable roles). Name omitted roles and why. In full mode use batches within runtime capacity; cap rounds at two unless the owner requests more. Use native independent subagents where available; otherwise be explicit that the result is one assistant's analysis, not a roundtable. Do not fabricate votes or agents.
3. Send each specialist the same decision and evidence constraints independently, without other opinions before round one. Ask for evidence, recommendation, alternate option, tradeoffs, risk, priority, confidence, and a test that would change their recommendation. Wait for responses or mark unavailable.
4. Share only a minimal sanitized summary of conflicting conclusions in round two. Ask each relevant specialist to challenge the strongest opposing argument and identify a discriminating test. Keep unresolved disagreements visible and avoid forced consensus.
5. Moderator (CTO for engineering, Product Owner/Manager for product) merges the responses into: objective; participant/coverage table; options and decision matrix; independent findings; dissent; evidence gaps; recommendation with rationale; prioritized actions, owner and acceptance tests. Do not present unverified assertions as facts.
6. Stop after the report. Ask for separate permission before implementing an agreed proposal; respect stricter project rules. For implementation use the relevant gates (scope, product, design, engineering, database, marketing, performance, security, privacy, delivery). Never weaken sandbox, approval, permissions, or project safeguards.

For marketing decisions, select competitor analyst, market researcher, product marketing, growth, analytics, and channel specialists as appropriate; use marketing-gate for dated evidence and measurable experiments. No actual spending, posting, outreach or campaign change.

For database decisions, select the database architect, relevant engine specialist, migration, reliability, security and integrity roles as applicable; use the database-gate skill for an explicit evidence checklist.

Do not send private code, credentials, logs or files to external services; do not auto-install a third-party tool. For a tool that is unavailable, propose offline/manual equivalent and mark untested. No claim of live independent review without actual agent responses.

Optional: choose one of four modes (debate, brainstorm, analysis, solve). For distinct API-backed models, use the multi-model-council skill only with explicit per-session provider and non-confidential input approval. Never infer model diversity from role labels.
