# Product feature & UX copy review

The developer-only Product Copy Gate complements the broad UX writer, product owner/manager, content designer, accessibility and localization roles. The new specialist profiles concentrate on actionable text, state accuracy, error recovery, consent/pricing clarity, accessible wording and feature discovery/acceptance.

## Review the whole user task

- Identify a real user problem, feature outcome, evidence, alternative and non-goals. Set acceptance criteria that agree with actual behavior. Proposed experiment metrics, baseline, window, stop condition and guardrails are hypotheses, not measured results.
- Write the action and its actual consequence in plain language. For a meaningful confirmation, name the operation, affected data, reversibility, and next step. Do not hide cost, data sharing or material limitations behind vague copy.
- Cover loading/pending, empty, validation and error, success and uncertain outcome. Use actionable recovery. Do not report success before durable evidence; a potentially completed write needs status verification before retry. Avoid fake progress or unsupported times.
- Keep terminology consistent. No dark patterns (false urgency, coercive choice, confusing opt out), unsupported quantitative claims, promises, or disguised costs. For an applicable paid or consent flow, distinguish price, timing, scope, optionality and renewal/cancellation where relevant without changing approved terms or giving legal/accounting advice.
- Use human-readable labels and programmatically associated help, errors and announcements; check keyboard and assistive technology behavior, contrast and no color-only meaning using existing design and accessibility gates.
- Review actual target locales, placeholders, stable IDs and semantic meaning; test RTL and text expansion when appropriate. Do not auto-translate actual user content.

Use explicit Product copy or Feature discovery presets in the native roster, or select specialists individually. All 222 roles remain enabled/planned by default, not dispatched; confirm real availability and substantial budgets. No automated implementation, publication, experiment or external communication.

## Offline supplied evidence checklist

```sh
python3 plugins/agent-roundtable/skills/product-copy-gate/scripts/check-review.py < plugins/agent-roundtable/skills/product-copy-gate/example.json
```

Example is fictional. JSON has `schema_version: 1`, `scope: developer_project`, source synthetic or sanitized, ISO date, bounded flow summary, and the explicit target locales from en/fa/ar/zh-CN/hi. Use sanitized evidence or fictional examples only.

- Fixed states: action, loading, empty, error, success, uncertain, confirmation, consent/pricing. Status pass/hold/unknown; optional states loading/empty/uncertain/confirmation/consent_pricing may be not_applicable only with an explicit explanation and null copy/action/consequence/recovery. Pass requires evidence and copy; actionable states action/error/uncertain/confirmation/consent_pricing additionally require action and consequence; error and uncertain require recovery.
- Fixed checks: terminology/voice, state truth, plain language, accessibility, claims evidence, consent clarity, no dark patterns, feature behavior. Provide evidence and pass/hold/unknown; do not assume N/A on these broad safeguards.
- Each declared locale requires supplied status/evidence, placeholder parity and direction checked (false signals HOLD, null is UNKNOWN). This does not actually translate or test presentation.
- Feature evidence records problem, outcome, acceptance, metric, baseline, stop condition and evidence. Unknown or invisible-only evidence cannot become PASS (valid combining and joiner characters inside actual text are permitted).

The checker reads bounded JSON from stdin, never echoes supplied content, and rejects duplicate/unknown fields, malformed or oversized input. Exit 0 PASS = supplied evidence complete, 10 HOLD = known blocker remains, 2 UNKNOWN = invalid or missing evidence. It is not an independent assessment of meaning, actual behavior, claims, translation, accessibility, consent, or approval. Run actual reviewed design/engineering tests only within authorized scope.
