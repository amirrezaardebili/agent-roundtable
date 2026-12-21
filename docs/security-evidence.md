# Security Evidence Gate

An **offline advisory evidence checker** for approved defensive reviews. It does not run scanners, fetch advisories, inspect project files or determine whether software is secure. Supply only a sanitized record of checks already performed within explicitly approved scope. No evidence values are printed.

~~~sh
python3 checks/security_evidence.py < security-review.json
~~~

## Required evidence

| Check | Evidence to supply |
|---|---|
| secrets | Secret exposure in scope; redacted findings only |
| dependencies | Dependency/version evidence against dated advisories |
| source | Defensive application/source code review |
| configuration | Applicable configuration, permissions, delivery/IaC security |

Use a SHA-256 digest of the agreed sanitized scope descriptor (for example, a versioned path allowlist plus immutable commit identity). Every scan must refer to the same scope digest. The checker cannot establish what a scanner actually examined. Never hash credentials or include paths, findings, environment variables or raw logs in the input.

Record an actual tool version, UTC scan date and reported status. Dependency evidence additionally requires the advisory dataset date. Freshness is at most seven days from the current UTC date, inclusive; future dates are not valid, and the advisory date cannot be after the scan date. Never invent a clean scan for an absent tool or unsupported category.

### Fictional example

Replace the dates, tool labels, versions, digest and statuses with genuine review evidence; these illustrative values are not scan results.

~~~json
{
  "schema_version": 1,
  "scope_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "checks": {
    "secrets": {
      "tool": "example-secrets",
      "tool_version": "1.2.3",
      "scope_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "scan_date": "2000-01-01",
      "status": "unknown"
    },
    "dependencies": {
      "tool": "example-dependencies",
      "tool_version": "1.2.3",
      "scope_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "scan_date": "2000-01-01",
      "advisory_date": "2000-01-01",
      "status": "unknown"
    },
    "source": {
      "tool": "example-source-review",
      "tool_version": "1.2.3",
      "scope_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "scan_date": "2000-01-01",
      "status": "unknown"
    },
    "configuration": {
      "tool": "example-config-review",
      "tool_version": "1.2.3",
      "scope_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "scan_date": "2000-01-01",
      "status": "unknown"
    }
  }
}
~~~

## Result

- **PASS (0)**: all four supplied matching-scope checks report pass and are current. This is **not verification or approval**.
- **HOLD (10)**: a matching-scope dated check reports an unresolved finding; elapsed time does not clear a hold.
- **UNKNOWN (2)**: missing, stale, future, mismatched, incomplete, malformed or oversized evidence.

UTF-8 JSON input is bounded to 256 KiB; unknown fields, duplicate keys, floats and nonfinite numbers are refused. Output names only fixed categories, never caller-supplied values. No status proves security, scanner integrity, advisory freshness, scope correctness or authorization. Follow [security policy](../SECURITY.md) and [safe workflows](safe-workflows.md) for a separately authorized mitigation and verification plan. The gate never installs scanners or refreshes advisories.
