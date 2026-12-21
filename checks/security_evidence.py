"""Validate supplied security evidence only. Does not inspect projects or run scanners."""
import datetime as dt
import re
import sys

from evidence_common import digest, fail, load_stdin, pinned_version, print_result, result, schema_version, token

CHECKS = ("secrets", "dependencies", "source", "configuration")
FIELDS = {"tool", "tool_version", "scope_sha256", "scan_date", "status"}
MAX_AGE_DAYS = 7

def parse_date(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        fail()
    return dt.date.fromisoformat(value)

def evaluate(doc, today=None):
    today = today if today is not None else dt.datetime.now(dt.timezone.utc).date()
    if not isinstance(doc, dict) or set(doc) != {"schema_version","scope_sha256","checks"}:
        fail()
    if not schema_version(doc["schema_version"]) or not digest(doc["scope_sha256"]):
        fail()
    checks = doc["checks"]
    if not isinstance(checks, dict) or set(checks) - set(CHECKS):
        fail()
    unavailable, blockers = [], []
    for name in CHECKS:
        row = checks.get(name)
        expected = FIELDS | ({"advisory_date"} if name == "dependencies" else set())
        if row is None:
            unavailable.append(name)
            continue
        if not isinstance(row, dict) or set(row) - expected:
            fail()
        if not FIELDS.issubset(row):
            unavailable.append(name)
            continue
        status = row["status"]
        if (status not in ("pass","hold","unknown") or not token(row["tool"]) or
                not pinned_version(row["tool_version"]) or not digest(row["scope_sha256"])):
            unavailable.append(name)
            continue
        date = parse_date(row["scan_date"])
        if row["scope_sha256"] != doc["scope_sha256"] or date > today:
            unavailable.append(name)
            continue
        # A matching, dated unresolved finding does not become a pass merely
        # because time has elapsed. A stale positive scan, by contrast, cannot pass.
        if status == "hold":
            blockers.append(name)
        fresh = (today-date).days <= MAX_AGE_DAYS
        if name == "dependencies":
            if "advisory_date" not in row:
                fresh = False
            else:
                advisory_date = parse_date(row["advisory_date"])
                fresh = fresh and advisory_date <= date and 0 <= (today-advisory_date).days <= MAX_AGE_DAYS
        if status == "unknown" or not fresh:
            unavailable.append(name)
    if blockers:
        return result("HOLD","unresolved security checks: "+", ".join(blockers))
    if unavailable:
        return result("UNKNOWN","missing, stale, mismatched or incomplete checks: "+", ".join(unavailable))
    return result("PASS","supplied security evidence complete; not verification or approval")

def main():
    try:
        answer = evaluate(load_stdin())
    except (ValueError, UnicodeError, TypeError, RecursionError, OSError, OverflowError):
        answer = result("UNKNOWN","invalid or oversized security evidence")
    return print_result(answer)

if __name__ == "__main__":
    sys.exit(main())
