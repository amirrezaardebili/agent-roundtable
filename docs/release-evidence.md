# Offline release evidence

Run the fixed release checks from a trusted, **clean Git checkout**:

```sh
python -B checks/release_evidence.py
```

Python 3.11 or newer, Git and Node are required. Node executes JavaScript compatibility tests; without it the result cannot pass. The harness runs the offline unittest suite, the documentation consistency gate, and a synthetic installer lifecycle in an OS temporary directory. Nothing is installed in your real project. The fixture verifies dry run, install, repeated install, edited-file refusal, remove/reinstall and preservation of owner instructions. It exercises the same-version reinstall path, not migration from every historic release.

The JSON receipt includes per-check status, Git/Python/Node/platform versions, package version, commit, a deterministic SHA-256 of tracked source paths and file contents, and a checksum of the canonical receipt. A dirty, missing or changed checkout cannot pass. The check independently reconciles the staged index and raw working-file bytes against the actual HEAD tree, ignores Git replacement refs, and rejects symlinked or reparse-point paths. Hidden changes under assume-unchanged or skip-worktree cannot pass. Git executable mode is checked in the index everywhere and in the worktree on POSIX; Windows cannot expose that bit. Use an exact-byte checkout without CRLF conversion or content filters (the hosted disposable runners set `core.autocrlf=false` before checkout). The checksum detects accidental modification; it is not a cryptographic signature or third-party attestation. Even a structurally valid receipt could be fabricated by someone who controls the file. Trust evidence only from a known execution. Verification rejects unknown or missing fixed check rows, missing versions, malformed or duplicate-key JSON and stale source. Child output is not included to avoid accidentally exposing secrets. For debugging use the ordinary unittest command locally.

For an optional local browser check (requires an installed compatible Chromium/Chrome):

```sh
python -B checks/release_evidence.py --browser
```

When requested the browser check is mandatory. The browser-execution flag and receipt-verification flag are separate modes. Otherwise it is explicitly marked SKIP. Browser, native Tk interaction, live external providers, external scanners and production load checks are not silently counted as successful. The harness does not invoke provider APIs, scanners or load tests. Only the explicitly requested browser smoke opens a local synthetic page. It does not run against a real site.

Statuses:

- **PASS:** the named check ran and passed.
- **FAIL:** a required assertion or command failed.
- **SKIP:** the check did not run or a mandatory test was skipped.
- **BLOCKED:** prerequisite, evidence, freshness or environment was insufficient.

Save a receipt outside the repository (do not include private logs or generated receipts in commits), then verify it against the same clean checkout:

```sh
python -B checks/release_evidence.py > /tmp/roundtable-evidence.json
python -B checks/release_evidence.py --verify /tmp/roundtable-evidence.json
```

On Windows, use a path outside the checkout such as the system temporary directory. Verification checks receipt structural consistency, exact source provenance and recorded mandatory results, not whether a check ran on a different operating system or remained valid after dependencies changed. Rerun the harness when your environment changes. The receipt is evidence for its own execution only, not release approval or proof of production readiness.

The GitHub Actions workflow runs the checks on hosted Linux, macOS and Windows with Python 3.11 and 3.12, no repository secrets, no external models, read-only contents permission, and pinned actions. A separate required Linux browser check is included. A workflow definition is not evidence that CI has run: inspect each actual job's result before making a cross-platform claim.
