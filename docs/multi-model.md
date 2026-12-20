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
Enter missing keys in the masked terminal prompts; then enter a **non-confidential** question and finish with EOF (Ctrl-D on macOS/Linux; Ctrl-Z then Enter on Windows). A real terminal is needed for masked prompts. No file attachments, repo scanning, web tools or background requests. With existing env vars omit --ask-keys. Result prints JSON; optionally add `--output /private/path/report.json` for a new file with restrictive permissions. Keep reports out of public Git. On project installation the equivalent script is in `.agents/skills/multi-model-council/scripts/council.py`.

Planned maximum calls = participants × (1 + challenge rounds) + 1 moderator. Input tokens cost extra. No automatic retries, custom remote hosts or redirects. Text is bounded and peer excerpts may be truncated. Provider response failures are handled without exposing raw error bodies. Known key values and common secret patterns are redacted or refused, but automatic detection is **not** comprehensive; don't submit confidential data. The server might retain requests according to its policy despite any request storage preference.

Output includes independent responses, the actual provider/model labels, challenge turns, moderator verdict, coverage and incomplete status. Distinct model IDs are not evidence of distinct training data or independence. Exit 0 = all requested turns and at least two distinct successful panel models; 10 = incomplete, including inadequate diversity or provider failure; 2 = invalid configuration/input. A verdict is advisory, never permission to implement.

## Presets

The [native role directory](../plugins/agent-roundtable/skills/roundtable/references/roles.md) has 54 roles. For API panels pick a few; design a panel matched to the decision:

- Architecture: Systems Architect, Performance Engineer, Security Reviewer, Pragmatist; CTO moderator.
- Database design: Database Architect, engine specialist, Migration Reviewer, Database Reliability, Database Security; CTO moderator.
- Security: Security Architect, Dependency Reviewer, Privacy Reviewer, Skeptic; Security lead moderator; use only synthetic scenarios.
- Product: Product Manager, Product Owner, Researcher, Analyst; Product lead moderator.
- UI/UX: Product Designer, UX Writer, Accessibility Reviewer, Skeptic; Design moderator.
- Marketing: Competitor Analyst, Market Researcher, Product Marketing, Growth Marketer, Marketing Analytics and relevant paid-media/content/lifecycle roles; Product Owner or marketing lead moderator. For editorial also select a claim verifier and editor.
Use the two- or five-provider example and change the labels/models before the first request. A panel can use several models from one provider or different providers. The API provider, not the role label, determines what actually answers.

## Upgrading an existing project installation

Use the previously installed kit version to preview/remove its unchanged owned files before installing a new release. If you edited them, preserve your changes and review them manually. Never overwrite project or global configuration.
