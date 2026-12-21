"""Strict, bounded JSON parsing for advisory offline evidence checkers."""
import json
import re
import sys

MAX_BYTES = 262144

def fail():
    raise ValueError("invalid evidence")

def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            fail()
        result[key] = value
    return result

def reject_number(_value):
    # These schemas have no float fields; reject floats and NaN/Infinity.
    fail()

def load_stdin():
    raw = sys.stdin.buffer.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        fail()
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_pairs,
                      parse_constant=reject_number, parse_float=reject_number)

def schema_version(value):
    return type(value) is int and value == 1

def digest(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None

def token(value, maximum=96):
    return (isinstance(value, str) and len(value) <= maximum and
            re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._+-]*", value) is not None)

def pinned_version(value):
    return (token(value) and
            (re.search(r"[0-9]", value) is not None or re.fullmatch(r"[a-f]{40,64}", value) is not None) and
            value.lower() not in {"unknown", "latest", "main", "master", "head"})

def result(state, message):
    # Callers use fixed messages, never user-provided evidence or path names.
    return {"PASS": 0, "HOLD": 10, "UNKNOWN": 2}[state], f"{state}: {message}"

def print_result(answer):
    code, message = answer
    print(message)
    return code
