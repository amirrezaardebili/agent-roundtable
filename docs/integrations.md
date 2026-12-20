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
| Laravel-aware development | [Laravel Boost](https://github.com/laravel/boost) (do not connect production) |
| Secret scanning | [Gitleaks](https://github.com/gitleaks/gitleaks) (redact results) |
| Dependency verification | [OSV-Scanner](https://github.com/google/osv-scanner), [govulncheck](https://go.dev/doc/security/vuln/) (stale/missing data is incomplete) |
| Image/IaC scanning | [Trivy](https://github.com/aquasecurity/trivy) (avoid uploading artifacts) |
| Defensive code review | [Codex Security](https://developers.openai.com/codex/security) (availability depends on plan and environment) |
| Product and visual workflow | [Figma](https://developers.figma.com/), [Adobe developer tools](https://developer.adobe.com/) (optional account-specific connectors) |
| Observability | [Sentry](https://docs.sentry.io/), [Redis](https://redis.io/docs/latest/) (local or authorized sanitized evidence only) |
| Hosting/version control | [GitHub](https://docs.github.com/), [GitLab](https://docs.gitlab.com/) (external writes require approval) |

Additional local workflow families include design variants, UI quality review, product gates, security, performance, knowledge clarification (Feynman-style), agent coordination, QA, and context management. The original roundtable skills cover these functions without importing third-party files. No proprietary connectors or account data are included.
