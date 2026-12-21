#!/usr/bin/env python3
"""Offline release documentation checks. No commands from documents are executed."""
from pathlib import Path
import argparse
import importlib.util
import json
import re
import shlex
import sys
import unicodedata
from urllib.parse import unquote, urlsplit

PLUGIN = Path("plugins/agent-roundtable")
SCRIPT_DIR = PLUGIN / "skills/roundtable/scripts"
LOCALES = {
    Path("docs/quickstart.md"): (r"(\d+) role definitions", r"(\d+) workflow skills"),
    Path("docs/guide.fa.md"): (r"(\d+) تعریف نقش", r"(\d+) مهارت گردش‌کار"),
    Path("docs/guide.ar.md"): (r"(\d+) تعريفًا للأدوار", r"(\d+) مهارة لسير العمل"),
    Path("docs/guide.zh-CN.md"): (r"(\d+) 个角色定义", r"(\d+) 项工作流技能"),
    Path("docs/guide.hi.md"): (r"(\d+) विशेषज्ञ भूमिकाएँ", r"(\d+) कार्यप्रवाह स्किल"),
}
README = Path("README.md")
VERSION = re.compile(r"(?<![\d.])(\d+\.\d+(?:\.\d+)?)(?![\d.])")
COMMANDS = {
    "codex plugin marketplace add amirrezaardebili/agent-roundtable",
    "codex plugin add agent-roundtable@agent-roundtable-community",
    *(f"python3 install.py --project /path/to/your/project{suffix}" for suffix in
      ("", " --apply", " --enable-routing", " --enable-routing --apply",
       " --remove", " --remove --apply")),
    f"python3 {SCRIPT_DIR.as_posix()}/roster-ui.py --output /private/path/roundtable-workspace.html",
    f"python3 {SCRIPT_DIR.as_posix()}/roster.py --disable roundtable_brand_strategist",
    f"python3 {SCRIPT_DIR.as_posix()}/roster.py --only roundtable_backend --only roundtable_api_tester",
}


def normalize_digits(text):
    return "".join(str(unicodedata.decimal(ch)) if ch.isdecimal() else
                   "." if ch == "٫" else ch for ch in text)


def canonical_facts(root):
    manifest = json.loads((root / PLUGIN / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
    version = manifest["version"]
    if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("Plugin manifest version must be major.minor.patch")
    roles = sum(1 for file in (root / "roles").glob("roundtable_*.toml") if file.is_file())
    skills = sum(1 for file in (root / PLUGIN / "skills").glob("*/SKILL.md") if file.is_file())
    if not roles or not skills:
        raise ValueError("Missing role or skill inventory")
    return version, roles, skills


def check_facts(path, source, facts):
    version, role_count, skill_count = facts
    # Introductory release facts only. Historical release sections and examples are not current claims.
    prose = normalize_digits(source)
    intro = re.split(r"^##\s", prose, maxsplit=1, flags=re.M)[0]
    expected_patterns = LOCALES.get(path, (r"(\d+) original role definitions", r"(\d+) workflow skills"))
    errors = []
    for pattern, expected, label in zip(expected_patterns, (role_count, skill_count), ("role count", "skill count")):
        matches = re.findall(pattern, intro)
        if matches != [str(expected)]:
            errors.append(f"{path}: introductory {label} does not match inventory ({expected})")
    if path in LOCALES:
        # Arabic/Persian put the version in the first workspace heading, not intro.
        heading = re.search(r"^##\s+(.+)$", prose, re.M)
        first = VERSION.search(intro)
        if first is None and heading:
            first = VERSION.search(heading.group(1))
        allowed = {version, ".".join(version.split(".")[:2])}
        if not first or first.group(1) not in allowed:
            errors.append(f"{path}: introductory release version does not match manifest ({version})")
        # Where present, the first workspace heading also states its version.
        if heading:
            workspace = VERSION.search(heading.group(1))
            if workspace and workspace.group(1) not in allowed:
                errors.append(f"{path}: workspace heading version does not match manifest ({version})")
    return errors


def fenced_blocks(source):
    fence = None
    for line in source.splitlines():
        match = re.match(r"^\s*(`{3,}|~{3,})", line)
        if match:
            marker = match.group(1)
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence):
                fence = None
            continue
        yield line, fence is not None


def check_commands(path, source):
    found = set()
    for line, fenced in fenced_blocks(source):
        if fenced and re.match(r"\s*(?:python3 |codex plugin )", line):
            try:
                found.add(tuple(shlex.split(line)))
            except ValueError:
                continue
    missing = sorted(command for command in COMMANDS if tuple(shlex.split(command)) not in found)
    return [f"{path}: missing shared command: {command}" for command in missing]


def markdown_links(source):
    # Check the repo's inline Markdown destinations, reference definitions and HTML src/href.
    # Fenced or inline code shows examples, not navigation.
    for line, fenced in fenced_blocks(source):
        if fenced:
            continue
        line = re.sub(r"`[^`]*`", "", line)
        yield from re.findall(r"\]\(\s*(?:<([^>]+)>|([^\s)]+))", line)
        yield from (("", dest) for dest in re.findall(r"^\s*\[[^\]]+\]:\s*(\S+)", line))
        yield from (("", dest) for dest in re.findall(r'\b(?:src|href)\s*=\s*["\']([^"\']+)["\']', line, re.I))


def check_links(root, path, source):
    errors = []
    root = root.resolve()
    for angle, bare in markdown_links(source):
        destination = (angle or bare).strip("<>")
        try:
            parsed = urlsplit(destination)
            if parsed.scheme or parsed.netloc:
                continue  # external, never requested
            local_path = unquote(parsed.path)
            if not local_path:
                continue  # fragment-only navigation is not file resolution
            if "\\" in local_path or local_path.startswith("/") or "\x00" in local_path:
                raise ValueError("absolute or invalid local path")
            target = (root / path.parent / local_path).resolve()
            if not target.is_relative_to(root):
                raise ValueError("path escapes checkout")
            if not target.exists():
                raise ValueError("missing target")
        except (ValueError, OSError, RuntimeError):
            errors.append(f"{path}: invalid local link: {destination}")
    return errors


def compare_example(name, actual, expected):
    return [] if actual == expected else [f"{name}: generated example is stale; regenerate from bundled public fixture"]


def load_script(root, relative, name):
    path = root / relative
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("Renderer escapes checkout")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_generated(root):
    # Run only known local render functions against public bundled data, never execute doc commands.
    roster = load_script(root, SCRIPT_DIR / "roster-ui.py", "docs_gate_roster")
    viewer = load_script(root, SCRIPT_DIR / "render-report.py", "docs_gate_viewer")
    fixture = root / "examples/visual-report.example.json"
    expected = {
        "examples/roster-ui.example.html": roster.render(),
        "examples/visual-report.example.html": viewer.render(viewer.load_report(fixture)),
    }
    errors = []
    for name, rendered in expected.items():
        errors.extend(compare_example(name, (root / name).read_text(encoding="utf-8"), rendered))
    return errors


def check(root):
    root = root.resolve()
    facts = canonical_facts(root)
    errors = []
    for path in [README, *LOCALES]:
        source = (root / path).read_text(encoding="utf-8")
        errors.extend(check_facts(path, source, facts))
        if path in LOCALES:
            errors.extend(check_commands(path, source))
    paths = [README, Path("CONTRIBUTING.md"), Path("SECURITY.md")]
    paths += [path.relative_to(root) for directory in ("docs", "examples")
              for path in (root / directory).glob("*.md")]
    for path in sorted(set(paths)):
        errors.extend(check_links(root, path, (root / path).read_text(encoding="utf-8")))
    errors.extend(check_generated(root))
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    try:
        errors = check(root)
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as error:
        print(f"Docs gate incomplete: {type(error).__name__}", file=sys.stderr)
        return 2
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 2
    print("Docs gate passed: five guides, shared commands, current facts, relative file links, two generated HTML examples.")
    return 0


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    raise SystemExit(main())
