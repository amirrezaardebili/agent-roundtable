# Optional upstream integrations

Nothing below is vendored, auto-installed, authenticated, or required by this kit. Review upstream source, licenses, exact version, provenance, permissions, and privacy before separately approving installation. Never copy local account or project configurations. These are integration suggestions, not endorsement or verified compatibility.

| Capability | Upstream source |
|---|---|
| Architecture diagrams | [Archify](https://github.com/tt-a1i/archify) (explicit opt-in; no private repo or PR upload; isolation required) |
| UI cleanup | [Unslop UI](https://github.com/felipebasurto/unslop-ui) (preserve semantics and functionality) |
| Code and architecture graph | [Graphify](https://github.com/Graphify-Labs/graphify) (review sources and network behavior first) |
| Documentation | [Context7](https://github.com/upstash/context7) (avoid private data in queries) |
| Engineering workflows | [gstack](https://github.com/garrytan/gstack), [Superpowers](https://github.com/obra/superpowers), [Everything Claude Code](https://github.com/affaan-m/ECC) (choose only reviewed relevant skills) |
| Browser/QA | [Playwright](https://playwright.dev/) (test authorized fixtures) |
| Python tests / fixtures | [pytest](https://docs.pytest.org/en/stable/) (review plugins separately; use isolated synthetic fixtures) |
| Performance tests | [Grafana k6](https://grafana.com/docs/k6/latest/) (bounded synthetic load on an authorized isolated environment; no shared or production load without separate scope approval) |
| Accessibility evidence | [WCAG 2.2](https://www.w3.org/TR/WCAG22/) (check the applicable project standard and use manual verification alongside automated tests) |
| Laravel-aware development | [Laravel Boost](https://github.com/laravel/boost) (do not connect production) |
| SQL lint and formatting | [SQLFluff](https://docs.sqlfluff.com/en/stable/), [pgFormatter](https://github.com/darold/pgformatter) (use sanitized SQL and raw templater, no in-place fix without approval) |
| Database documentation / ERD | [tbls](https://github.com/k1LoW/tbls) (synthetic disposable database only by default, no credentials or production) |
| Market and competitor research | Official public competitor pages and consented user research; [Google Trends](https://trends.google.com/trends/) (normalized interest, not market share) |
| Marketing analytics | [Google Analytics](https://developers.google.com/analytics), [Meta Ad Library](https://www.facebook.com/ads/library/) (authorized evidence only; no tracking or campaign writes) |
| Secret scanning | [Gitleaks](https://github.com/gitleaks/gitleaks) (redact results) |
| Dependency verification | [OSV-Scanner](https://github.com/google/osv-scanner), [govulncheck](https://go.dev/doc/security/vuln/) (stale/missing data is incomplete) |
| Image/IaC scanning | [Trivy](https://github.com/aquasecurity/trivy) (avoid uploading artifacts) |
| Defensive code review | [Codex Security](https://developers.openai.com/codex/security) (availability depends on plan and environment) |
| Product and visual workflow | [Figma](https://developers.figma.com/), [Adobe developer tools](https://developer.adobe.com/) (optional account-specific connectors) |
| Observability | [Sentry](https://docs.sentry.io/), [Redis](https://redis.io/docs/latest/) (local or authorized sanitized evidence only) |
| Hosting/version control | [GitHub](https://docs.github.com/), [GitLab](https://docs.gitlab.com/) (external writes require approval) |

| GitHub Actions lint | [Actionlint](https://github.com/rhysd/actionlint) (approved YAML only; no workflow execution) |
| Dockerfile lint | [Hadolint](https://github.com/hadolint/hadolint) (static; no daemon/build/pull) |
| Structural source search | [ast-grep](https://ast-grep.github.io/) (approved paths, explicit pattern, no rewrite) |
| Local synthetic timing | [Hyperfine](https://github.com/sharkdp/hyperfine) (approved deterministic commands, not load capacity) |
| English copy suggestions | [Vale](https://vale.sh/) (local bundled suggestions; not a general UX or Persian grammar gate) |

Additional local workflow families include design variants, UI quality review, product gates, security, performance, knowledge clarification (Feynman-style), agent coordination, QA, and context management. The original roundtable skills cover these functions without importing third-party files. No proprietary connectors or account data are included.

Before choosing an optional tool, state which evidence it would supply and whether an existing local gate or test already covers that need. Pin and review exact versions; do not activate or download tools just to populate a checklist. The [change readiness review](safe-workflows.md) coordinates these checks without dependencies or external execution.
