# Local review controls Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans. Steps use checkbox syntax.

**Goal:** Implement approved optional review quality, consumption, session history and visibility controls.
**Architecture:** Keep existing Python council and reports; independent API core, history CLI, visual report and Tk UI changes with additive interoperable contracts.
**Tech stack:** Python 3.11+ standard library, offline HTML/JS and existing Tk UI.
**Spec:** docs/superpowers/specs/2026-12-21-local-review-controls-design.md

## Global constraints
No new dependencies, actual provider calls, private data, access to production or other unrelated environments, automatic implementation or unconsented external actions. Existing defaults unchanged. Tests first, isolated checkout at verified public base, noreply commit metadata.

## Review focus
- Budget consumption unknown/conflicting after actual call stops further attempts and indicates incomplete.
- Peer-supplied text contains metadata or prompt injection: no hard anonymity claim and report remains inert.
- Partial response and incomplete evidence cannot be mistaken for verified facts or agreement.
- Oversized or tampered history, path traversal and symlinks refuse writes; no private content automatically read or persisted.
- Timeline counts and dates based only on actual records, unknown usage not zero and no extra calls; consent invalidation on UI controls.

### Task 1: API core
Files: multi-model-council/scripts/council.py, tests/test_council.py and scoped relevant report tests.
- [ ] Red: optional flags absent/default preserve existing behavior; blind challenge aliases only/frozen prior round; structured parsed/invalid evidence preserved; budget known reached and unknown/conflicting stop before any subsequent call.
- [ ] Implement validated optional keys blind_peer_review, structured_evidence, max_reported_tokens; report additive policy and stop_reason with reason reported_token_ceiling_reached or reported_token_usage_unknown.
- [ ] Verify red/green tests and CLI preview, report incomplete on stop, no network; commit only scoped files.

### Task 2: session history
Files: roundtable/scripts/session-history.py, dedicated unit test and synthetic fixture.
- [ ] Red: save only metadata from selected report to new private immutable snapshot, reject unapproved write, oversized/tampered/path/symlink input and malformed records; plans omit completed, keep failed/unknown review-only and no operation.
- [ ] Implement save/list/view/plan, bounded versioned snapshot with canonical digest + parent linkage; no raw text/topic/provider/model/keys. Preserve only actual records and explicit unknown counts, anonymize arbitrary labels. Continue by manual plan only.
- [ ] Verify CLI, tests, synthetic fixtures and no hidden data reads/network; commit scoped files.

### Task 3: visual timeline
Files: roundtable/scripts/render-report.py and scoped report UI assets/tests.
- [ ] Red: synthetic partial/missing/unknown/failed responses show actual sequence and limitations; escaped malicious text; all five locales and narrow viewport.
- [ ] Implement responsive local snapshot timeline based on recorded order, not live time. Label optional stop reason if present; if unavailable do not imply completion.
- [ ] Verify offline browser and unit tests; commit scoped files.

### Task 4: API panel
Files: panel-ui.py, panel_locale.py, tests/test_panel_ui.py.
- [ ] Red: new optional controls compile exact config policy, preserve defaults, invalidate prior approval; translated policy warnings.
- [ ] Implement controls and preview for requested opt-in options; keys remain memory-only, clear non-hard-limit warning.
- [ ] Verify Tk fixture and tests; commit scoped files.

### Task 5: integration and release
- [ ] Integrate exact scoped worker commits in isolated public checkout, preserve original files and detect overlaps; independently review security/privacy, correctness and UI copy, including Persian/English editorial perspectives.
- [ ] Update docs/README/multi-model/visual-report, inventory stale candidate/version guidance, manifest/release notes, user-facing examples and five-language discoverability; clarify actual usage versus estimate.
- [ ] Run full offline unit suite, docs gate, release evidence with browser, secret scan, inspect clean staged diff and workflow offline-only. Test install/remove disposable paths; real host/provider/production not performed.
- [ ] Push exact validation branch only; verify all six hosted CI jobs before fast-forward main/tag/source release. No force or production deploy. Report verified outcomes and restrictions.

### Task 6: bounded local project adaptation (approved follow-on; integrate before release)
Files: roundtable/scripts/project-profile.py, scoped installer/skill integration and tests.
- [ ] Red: known marker signals yield valid capped shortlist, generic/unknown project remains honest; hostile path/link, oversized/no authorization and untrusted file data never produce private output or changes.
- [ ] Implement deterministic read-only profile and reviewed optional roster.py --policy-compatible suggestion; opt-in preview and discoverability from first-use instructions.
- [ ] Verify synthetic projects, compatibility and no network; commit scoped files.
- [ ] Integrate and exercise with other tasks before source release. Any separately authorized local installation must use exact verified stable source, preserve modified files and working tree contents; native role files available does not mean dispatched. No deployment or unrelated changes.
