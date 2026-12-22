# Local quality tools and worktree integrity

Use this optional workflow only in a trusted, user-selected development Git root. It does not install anything or run automatically. The five upstream tools can be independently installed after reviewing official source, license, pinned release and platform compatibility. A missing tool is NOT RUN, not a reason to download software silently.

| Tool | Evidence | Upstream |
|---|---|---|
| Actionlint | Static workflow YAML and expressions | [GitHub](https://github.com/rhysd/actionlint) |
| Hadolint | Static Dockerfile findings | [GitHub](https://github.com/hadolint/hadolint) |
| ast-grep | Read-only AST-based search | [Documentation](https://ast-grep.github.io/) |
| Hyperfine | Repeatable local synthetic timing | [GitHub](https://github.com/sharkdp/hyperfine) |
| Vale | Two optional English UI/docs suggestions | [Documentation](https://vale.sh/) |

Do not start workflows or Docker, rewrite source, download style packs, run arbitrary commands, or measure a live environment without separate authorization. Use the existing specialist roles; the Code Reviewer assesses scope, QA validates behavior, writers evaluate text in context. These local utilities make no model requests by themselves; no token savings or performance gains are claimed.

## Protect preexisting worktree changes

The standard path-only checker cannot distinguish changed bytes in an already dirty path. The optional POSIX harness fingerprints Git-visible dirty worktree content and staged index records, records exact HEAD/branch/worktree identity, and compares before and after. It never stages or restores project files. Windows returns INCOMPLETE for this optional harness; other Roundtable capabilities are unchanged.

From a trusted kit or installed skill, create an owner-only temporary directory outside the project **after consent**. Replace the example absolute paths with your approved project and actual skill path; keep the baseline local and private (it contains paths and hashes).

~~~sh
python3 -B /absolute/skill/scripts/scope-baseline.py snapshot --project /absolute/project --baseline /absolute/private-directory/before.json
python3 -B /absolute/skill/scripts/scope-baseline.py check --project /absolute/project --baseline /absolute/private-directory/before.json --allow src/example.py
~~~

Pass one literal --allow per approved changed file. Do not run on untrusted repositories or concurrent/malicious filesystem mutations; trusted Git configuration is required. Refuses unsafe or unsupported evidence, including skip-worktree/assume-unchanged, unsafe file types, oversized content and unsupported platform. A baseline must exist in an owner-only directory, outside the project.

- **PASS_SCOPE_ONLY (0)**: no observed off-scope net Git-visible dirty change.
- **HOLD (10)**: off-scope drift observed; do not modify or revert it without owner agreement.
- **INCOMPLETE (2)**: missing, unsafe, unsupported or mismatched evidence; do not infer a pass.

Ignored files, Git-hidden changes, transient writes, external state, concurrent attribution and actual behavior are outside the guarantee. It is not a lock, comprehensive monitor, or proof of permission/security. Preserve unrelated work and verify affected contracts with actual tests. No raw baseline or sensitive path names in shared reports.

See the installed scope-gate skill for the full workflow. For optional local English copy feedback, Vale can be pointed explicitly at the skill's bundled `vale/.vale.ini` and an approved sanitized Markdown draft. Suggestions flag vague link or error wording; they do not verify tone, grammar, localization or accessibility.
