# Optional API-backed panels

Agent Roundtable uses native Codex agents by default. The optional standard-library Python CLI connects directly to user-selected providers, independently of any hosted roundtable service. **No keys or paid requests were used in project tests.** Live account/model availability, usage pricing and retention policies are provider-specific. No custom endpoints or fallback providers are accepted.

| Provider | Default local environment variable | Official docs |
|---|---|---|
| OpenAI | OPENAI_API_KEY | [Responses](https://developers.openai.com/api/reference/resources/responses/methods/create) |
| Claude / Anthropic | ANTHROPIC_API_KEY | [Messages](https://platform.claude.com/docs/en/api/overview) |
| Gemini | GEMINI_API_KEY | [GenerateContent](https://ai.google.dev/api/generate-content) |
| Grok / xAI | XAI_API_KEY | [Responses](https://docs.x.ai/developers/rest-api-reference/inference/responses) |
| DeepSeek | DEEPSEEK_API_KEY | [Chat completions](https://api-docs.deepseek.com/api/create-chat-completion/) |

Each role can choose an API key environment variable with a name beginning `ROUND_TABLE_`; a variable must not be shared across providers. API keys remain in memory/environment, not the panel config. Key names are safe to list; key values are not. Don't put keys in your shell history, logs, prompt or Git. Use a trusted secret manager or local masked prompt. Configure distinct budget-limited provider keys where possible. Organization-scoped or specialized authentication may need provider-specific setup not supported by this first release.

## Graphical setup

For a local desktop with Tkinter available, use the [API panel UI](api-panel-ui.md). Choose providers and exact available model IDs, enter masked keys locally and review the exact topic, call budget and data-sharing/cost implications before authorizing any requests. The offline HTML roster never takes API keys. No key is saved to a file or Git.

## First run

1. Copy the example panel JSON to a private directory. Replace each `REPLACE_WITH_..._MODEL` with a supported text model ID in your account; choose 2–8 participants and a moderator. Set mode: `debate`, `brainstorm`, `analysis` or `solve`. Set 0–2 challenge rounds, 256–2048 requested generated tokens per call, and max_calls 3–25.
2. Preview maximum planned calls and the requested output-token caps (not a price quote) from the checked-out kit:

```sh
python3 plugins/agent-roundtable/skills/multi-model-council/scripts/council.py --config /path/to/panel.json
```

3. If you accept the named external providers receiving the question and each other's answers, and their possible charges, run:
```sh
python3 plugins/agent-roundtable/skills/multi-model-council/scripts/council.py --config /path/to/panel.json --run --confirm-public-input --ask-keys
```
Enter missing keys in the masked terminal prompts; then enter a **non-confidential** question and finish with EOF (Ctrl-D on macOS/Linux; Ctrl-Z then Enter on Windows). A real terminal is needed for masked prompts. No file attachments, repo scanning, web tools or background requests. With existing env vars omit --ask-keys. Live output defaults to JSON; optionally add `--format markdown` for a readable, separated report, or `--format markdown --output /private/path/report.md` for a new file with restrictive permissions. JSON consumers can continue to use `--output /private/path/report.json`. Preview is always JSON. Keep reports out of public Git. On project installation the equivalent script is in `.agents/skills/multi-model-council/scripts/council.py`.

Planned maximum calls = enabled participants + selected challenge roles × challenge rounds + 1 moderator. Input tokens cost extra. No automatic retries, custom remote hosts or redirects. Text is bounded and peer excerpts may be truncated. Provider response failures are handled without exposing raw error bodies. Known key values and common secret patterns are redacted or refused, but automatic detection is **not** comprehensive; don't submit confidential data. The server might retain requests according to its policy despite any request storage preference.

All panel turns use core quality principles: current version-matched official evidence when supplied (otherwise freshness unknown), correctness, measurable performance and optimization hypotheses, risks, cost and reproducible acceptance tests. The text-only CLI cannot fetch documentation or perform measurements.

Output includes independent responses, the actual provider/model labels, challenge turns, moderator verdict, coverage and incomplete status. Markdown shows each planned participant and stage in its own section, explicitly labels unavailable/unattempted calls and truncated responses, and keeps the moderator separate. Provider text is rendered literally (not as headings, links or HTML); it remains untrusted and may contain errors. Confidence, dissent and proposed tests are requested, not verified or fabricated. See the [synthetic example report](../examples/report.example.md). Distinct model IDs are not evidence of distinct training data or independence. Exit 0 = all requested turns and at least two distinct successful panel models; 10 = incomplete, including inadequate diversity or provider failure; 2 = invalid configuration/input. A verdict is advisory, never permission to implement.

## Control participation and consumption

Each configured participant defaults to enabled. Set `"enabled": false` on a participant to exclude it without reading its API key or making a request. Configs may contain up to 198 labels but must have 2–8 enabled participants; moderator remains separate. That optional API-panel guard is independent of the 250 native role definitions, and no role-catalog expansion increases the paid panel limit. Specify `"challenge_roles": ["Critic"]` using exact enabled role labels to restrict critique, or `[]`/`"rounds": 0` to skip critiques. If omitted, challenges use all enabled participants for compatibility. Default generation cap is 512 per request (explicitly configurable, 256–2048); existing explicit limits are honored. Peer excerpts are capped to reduce repeated input, with truncation disclosed. Every role in one critique round receives the same frozen prior-round evidence; opinions from that critique round are only shared in a subsequent round or moderator synthesis. Preview planned calls and maximum requested output tokens; these are not exact total tokens, billing or a hard ceiling on input. No silent retries or new provider requests to estimate token usage. Active provider calls require explicit consent.

## Optional review and budget controls (v0.12)

Add one or more fields to a reviewed private panel JSON; omit them to retain the previous behavior.

~~~json
{
  "blind_peer_review": true,
  "structured_evidence": true,
  "max_reported_tokens": 12000
}
~~~

This is a policy fragment, not a complete panel configuration. Blind critique replaces peer role/provider/model metadata with opaque session seat labels in challenge prompts; peer text can still disclose identity. The moderator and report retain attributed responses. Structured evidence requests provider claims/references, inferences, assumptions, unknowns and acceptance tests in the same request. Parsing validates shape, not truth, source authenticity or evidence quality; a missing or invalid structured response remains explicit. The additional instructions and response structure can increase input or output tokens even without extra requests. No token or cost reduction is measured.

### Delivery coverage versus decision readiness

Transport `status` and exit codes stay unchanged: `complete` means delivery coverage, not sound advice. The additive `decision_readiness` object contains `status`, `gaps`, `open_objections` and `unknowns`. The latter two list actual structured responses with role, stage and text; they are unverified, not newly inferred votes or facts.

Structured responses now request `recommendation`, `counterpoints` and `open_objections`, in addition to the existing evidence arrays. The two new arrays use the existing 12-entry / 700-character string limits. Older shapes still parse, but missing substantive fields place readiness on HOLD. The structural gate reports:

- **HOLD:** delivery incomplete, structured evidence absent or invalid, recommendation/counterpoint/acceptance test/claim-or-inference missing, objection status not supplied, or any explicit unknown/open objection.
- **UNKNOWN:** complete plain-text delivery, without structured assessment.
- **REVIEW_REQUIRED:** all required structural elements present, no explicit open objections or unknowns. Human review is still required. Nonempty strings do not prove meaningful critique, accurate citations or adequate tests. This is not PASS, consensus, verified resolution, or approval.

The objection ledger is deliberately conservative: a previously explicit objection remains listed even if later participants agree, omit it, or claim closure. Evidence and acceptance criteria must be verified separately to close it. The tool never infers resolution from agreement or adds model calls to meet the structure; the owner may authorize a targeted follow-up after reviewing the report.

The optional positive integer ceiling checks comparable actual provider token totals between requests. It stops further calls when the reported total reaches or exceeds the threshold or when attempted usage is unknown/conflicting. A request already in flight, including its input tokens, can exceed the threshold; this is not a hard cost, input or invoice limit. No automatic retry, extra model call or fallback. A stopped or missing stage must remain unattempted; never fabricate a recommendation or mark it complete. A completed final call can reach or exceed the threshold without another stage to stop. The optional reported_token_ceiling_state distinguishes below, reached and unknown; stop_reason describes only an actually prevented subsequent call. Original responses are retained only when safe, subject to privacy filtering and excerpt limits. Use provider account spending controls where available for financial limits.

The local panel preview and consent include these controls. The HTML report is a snapshot; for voluntary minimal metadata snapshots and review-only continuation plans, see [session history](session-history.md). No automatic paid-session resume.

## Token usage

A live report includes `records[].usage` for each attempted call and `token_usage` for the whole attempted panel, by role, by provider and by provider/model. Markdown displays the same coverage and counts. We never use word counts as token estimates, ask the provider model to guess its own usage, or call a separate counting API. Preview displays requested limits, not actual consumption.

Each usage metric has a known call count and subtotal; `all_attempted_total` is null unless that metric is available for every attempted call. The per-call `total_source` distinguishes a reported total (`provider`) from an arithmetic sum of comparable actual counters (`derived`). Conflicting reported and derived totals are retained for diagnosis but excluded from the comparable total. Incomplete answers may still have reported token usage; rejected HTTP responses, timeouts, or missing/invalid usage fields are unknown, not zero. Skipped calls are not attempted; no consumption is inferred for them. A successful discussion does not imply complete usage reporting.

| Provider | Accounting |
|---|---|
| [OpenAI Responses](https://developers.openai.com/api/docs/guides/token-counting) | Input includes cached tokens; output includes reasoning/non-visible generation. Cache and reasoning details are breakdowns only. |
| [Anthropic Messages](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) | Input combines uncached, cache creation and cache read counters when all are reported; output is reported directly. A missing cache counter leaves total input unknown. |
| [Gemini GenerateContent](https://ai.google.dev/api/generate-content#UsageMetadata) | Prompt count includes any cached content; tool-prompt tokens are additional input, candidate and thought counts are output. Use the reported total, and infer a missing optional component's contribution only when explicit count arithmetic proves it is zero; otherwise a category subtotal may be unknown even when total is reported. |
| [xAI Responses](https://docs.x.ai/developers/rest-api-reference/inference/responses) | Standard Responses input/output/total fields include cache and reasoning breakdowns. A documented legacy prompt/completion envelope has separate reasoning tokens in its total; do not add them to standard Responses output. |
| [DeepSeek Chat Completions](https://api-docs.deepseek.com/api/create-chat-completion/) | Prompt includes cache hit/miss; completion includes reasoning and, when reported, safety tokens. Details are not added a second time. |

Counters from different providers use different tokenizers. Their sum is a descriptive consumption count, not a standardized workload, price estimate, account quota, billing reconciliation or final bill. No live API-account verification is part of the offline tests.

Native Codex councils report only host-exposed token metadata attributable to actual calls/agents and distinguish unknown and partial coverage. This kit cannot guarantee native per-agent telemetry; where unavailable, display unknown rather than substituting API estimates or reading private logs.

## Presets

The [native role directory](../plugins/agent-roundtable/skills/roundtable/references/roles.md) has 250 roles. For API panels pick a few; design a panel matched to the decision:

- Architecture: Systems Architect, Performance Engineer, Security Reviewer, Pragmatist; CTO moderator.
- Database design: Database Architect, engine specialist, Migration Reviewer, Database Reliability, Database Security; CTO moderator.
- Security: Security Architect, Dependency Reviewer, Privacy Reviewer, Skeptic; Security lead moderator; use only synthetic scenarios.
- Product: Product Manager, Product Owner, Researcher, Analyst; Product lead moderator.
- UI/UX: Product Designer, UX Writer, Accessibility Reviewer, Skeptic; Design moderator.
- Marketing: Competitor Analyst, Market Researcher, Product Marketing, Growth Marketer, Marketing Analytics and relevant paid-media/content/lifecycle roles; Product Owner or marketing lead moderator. For editorial also select a claim verifier and editor.
Use the two- or five-provider example and change the labels/models before the first request. A panel can use several models from one provider or different providers. The API provider, not the role label, determines what actually answers.

## Upgrading an existing project installation

Use the previously installed kit version to preview/remove its unchanged owned files before installing a new release. If you edited them, preserve your changes and review them manually. Never overwrite project or global configuration.
