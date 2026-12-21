# Portable multilingual workspace design

## Intent
Make the existing local-first decision-review toolkit easier to try, more accessible and portable across coding-agent clients, while fixing concrete integrity and input-validation defects. Preserve the 198 role definitions and 18 workflow skills.

## Approaches
- Keep the existing Codex-specific install and English UI: least disruption, but excludes users of other hosts and does not address accessibility.
- Extend the offline workspace and add a host-specific portable export: selected approach. Host adapters export reviewed material without installing software, changing user configuration or calling models. An existing Codex install stays supported.
- Build and operate a hosted product: document an optional future self-hosted architecture separately. Do not deploy an infrastructure service, add paid dependencies, require accounts, or transmit credentials or project files in this release.

## Acceptance
1. English, Persian and Arabic (RTL), Simplified Chinese, Hindi UI chrome in the roster workspace and graphical evidence views. Preserve canonical role IDs, file names, output JSON and actual opinions. Keep user text inert and indicate English role descriptions that are not translated. Locale switching must not trigger network requests, persistence or model calls.
2. A compact, responsive and keyboard-accessible interface preserves all existing planning controls, supports localized decimal digits, and refuses invalid nonblank budget fields rather than silently widening them. No unapproved dispatch.
3. Portable host export supports documented compatible hosts and a generic fallback; no automatic global settings changes, installations, API calls or unsupported guarantees. Document verified fixture behavior and unknown real-host capability separately.
4. Regression tests for edited owned files, truncated oversized prompts, contradictory report summaries, invalid token counters and dirty-tree evidence that index flags would otherwise conceal. Missing evidence remains unknown, not pass.
5. Keep current GitHub release and local configuration safe until tests and hosted validation pass. Update the released distribution only after review. Cloud design includes privacy, isolation, cost, consent and measurable operating constraints; it is design-only.

## Boundaries
Python 3.11+ and the existing static HTML/CSS/JS implementation; no additional runtime dependency, account, network or model call for local functions. Existing project-owned files are not overwritten or deleted if modified. No real production data or workload tests. No vendor compatibility assertion without real host evidence.
