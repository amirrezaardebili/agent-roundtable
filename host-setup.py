#!/usr/bin/env python3
"""Offline export of review-only Roundtable assets for a selected host.

Dry run by default. Writes only a new/empty explicitly requested export
directory, never a host config or an existing project. Python 3.11+.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys
import stat
import tomllib

BASE = Path(__file__).resolve().parent
SKILLS = BASE / "plugins/agent-roundtable/skills"
ROLE_ROOT = BASE / "roles"
MANIFEST = "roundtable-export.json"
ROLE_MAP = "roundtable-role-map.json"
GUIDE = "ROUND_TABLE_HOST_GUIDE.md"
CHECKS = ("scope.py", "evidence_common.py", "security_evidence.py", "capability_doctor.py", "report_evidence.py")
# Native definitions are generated only where vendor docs describe explicit
# tool restrictions; actual behavior still depends on the user's host/version.
TARGETS = {
    "codex": (".agents/skills", ".codex/agents", "$roundtable", "https://developers.openai.com/codex/"),
    "claude-code": (".claude/skills", ".claude/agents", "/roundtable", "https://code.claude.com/docs/en/skills"),
    "claude-desktop": (None, None, "Optional MCP snapshot only", "https://support.claude.com/en/articles/10949351-getting-started-with-local-mcp-servers-on-claude-desktop"),
    "gemini-cli": (".agents/skills", ".gemini/agents", "Activate roundtable using the host skill tool", "https://geminicli.com/docs/cli/skills/"),
    "cursor": (".agents/skills", None, "/roundtable", "https://docs.grok.com/build/agents-window/skills"),
    "grok-build": (".agents/skills", None, "/roundtable", "https://docs.grok.com/build/agents-window/skills"),
    "grok-terminal": (".grok/skills", None, "Activate roundtable in the host skill menu", "https://docs.grok.com/build/features/subagents"),
    "antigravity": (".agents/skills", ".agents/agents", "/roundtable", "https://antigravity.google/docs/skills/"),
    "generic": (".agents/skills", None, "Explicitly activate the roundtable skill", "https://agentskills.io/specification"),
    "copilot-vscode": (".agents/skills", None, "Activate roundtable using the VS Code skill menu", "https://code.visualstudio.com/docs/agents/reference/agent-skills-reference"),
    "opencode": (".opencode/skills", None, "Activate roundtable via the skill tool", "https://opencode.ai/docs/skills/"),
}
DENY_COMPONENTS = {".git", ".codex", ".claude", ".cursor", ".gemini", ".grok", ".agents",
                   ".opencode", ".agent-roundtable", ".config", ".local", ".ssh", ".aws", ".azure", ".kube", "library"}
ROLE_RE = re.compile(r"roundtable_[a-z0-9_]+")
SKILL_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def unsafe_link(path):
    """Reject POSIX symlinks and Windows reparse points, including junctions.

    lstat works on Python 3.11 without Path.is_junction (added in 3.12).
    A missing entry is safe to create; other inspection failures fail closed.
    """
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    reparse_flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & reparse_flag)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=True, indent=2) + "\n").encode()


def read_source(path):
    relative = path.relative_to(BASE)
    current = BASE
    for component in relative.parts:
        current = current / component
        if unsafe_link(current):
            raise ValueError("Unexpected package symlink")
    if not path.is_file() or path.stat().st_size > 2 * 1024 * 1024:
        raise ValueError("Unexpected package file")
    return path.read_bytes()


def roles():
    if unsafe_link(ROLE_ROOT) or not ROLE_ROOT.is_dir():
        raise ValueError("Unexpected role directory")
    result = {}
    for p in sorted(ROLE_ROOT.glob("roundtable_*.toml")):
        data = read_source(p)
        role = tomllib.loads(data.decode("utf-8"))
        name = role.get("name")
        if (set(role) != {"name", "description", "sandbox_mode", "developer_instructions"}
                or not isinstance(name, str) or not ROLE_RE.fullmatch(name) or p.stem != name
                or name in result or role.get("sandbox_mode") != "read-only"
                or not all(isinstance(role.get(k), str) and role[k].strip()
                           for k in ("description", "developer_instructions"))):
            raise ValueError("Unexpected role schema")
        result[name] = (role, data)
    # A missing role must not silently disappear from the advertised inventory.
    source = read_source(SKILLS / "roundtable/references/roles.md").decode("utf-8")
    directory = re.findall(r"^\| `(roundtable_[a-z0-9_]+)` \|", source, re.MULTILINE)
    if not result or len(directory) != len(set(directory)) or set(directory) != set(result):
        raise ValueError("Role catalog mismatch")
    return result


def markdown_role(target, role, alias):
    # Quoted JSON scalars/arrays are valid YAML 1.2; all metadata is from the
    # reviewed package, never interpolated from a user's prompt.
    desc = json.dumps("Explicit Roundtable review only. " + role["description"], ensure_ascii=True)
    lines = ["---", f"name: {alias}", f"description: {desc}", "model: inherit"]
    if target == "claude-code":
        lines += ['tools: ["Read", "Grep", "Glob"]']
    elif target == "gemini-cli":
        lines += ["kind: local", 'tools: ["read_file", "grep_search", "glob"]']
    elif target == "antigravity":
        lines += ['tools: ["read_file", "send_message"]', "excludeDefaultComponents: true",
                  'commandExecutionPolicy: "off"', "mainAgent: false", "subagent: true"]
    else:
        raise ValueError("Unsupported native adapter")
    lines += ["---", "", f"Canonical role ID: {role['name']}.",
              "Only for an explicitly approved Roundtable review. Respect the host's real sandbox "
              "and permissions; do not access secrets or use external services. If restricted tools "
              "are unavailable or unexpectedly broadened, report unavailable and stop.",
              "", role["developer_instructions"], ""]
    return "\n".join(lines).encode()


def guide(target, skill_dir, agent_dir, invoke, source, count):
    text = [
        "# Agent Roundtable host export",
        "",
        f"Target: `{target}`. This is a generated review-only bundle, **not an installed plugin**.",
        "The files are fixture-tested, but discovery, permission enforcement, model dispatch and inline "
        "UI have not been verified in this exact host version. Never treat definitions as completed opinions.",
        "",
        "## Use safely",
        "",
        "1. Review the exported file hashes in `roundtable-export.json` and the mapping in `roundtable-role-map.json`.",
        "2. Use an isolated trusted synthetic project first. Manually copy only the required assets to their "
        "shown project-relative paths if they do not already exist. Do not overwrite existing files, merge settings, "
        "copy into global directories, or install unreviewed packages. A fresh bundle is not project installation.",
    ]
    if skill_dir:
        text += [f"3. Skills live at `{skill_dir}/`; confirm the host discovers them before use. "
                 f"Invoke: **{invoke}**. Ask for planning only first.",
                 f"Offline planner: `python3 {skill_dir}/roundtable/scripts/roster.py` (all roles planned, no dispatch).",
                 "Copy the included `.agent-roundtable/checks/` and `ROUND_TABLE_RULES.md` only into a trusted "
                 "project without collisions. Respect host restrictions and approve scripts before running them."]
    else:
        text += ["3. This chat surface receives no workspace skills or native agents from this bundle. "
                 "Use the optional local MCP companion from the reviewed source checkout only if your host supports it."]
    if agent_dir:
        text += [f"4. This bundle contains {count} native role definitions at `{agent_dir}/`. "
                 "Confirm each desired agent by the exported alias and that its allowed tools really are constrained "
                 "in your exact host/version. Test denied write/shell/network access in the isolated fixture. "
                 "Do not dispatch a role if the host does not expose or enforce the intended restrictions."]
    else:
        text += ["4. No native role definitions are exported for this target. Role catalog entries are **planning only**. "
                 "If the installed host has verified independently dispatched reviewers and effective restrictions, "
                 "record actual results using canonical IDs. Otherwise make a single-review report with missing coverage; "
                 "do not simulate independent agents or switch to a paid API to fill gaps."]
    text += [
        "",
        "## Optional in-chat MCP (manual only)",
        "",
        "From the reviewed kit checkout, consult `docs/mcp-companion.md`. Register the exact reviewed local "
        "`integrations/mcp/server.py` using the host's supported STDIO configuration, if applicable. "
        "Nothing in this bundle registers MCP, grants approval, reads API keys or starts a server. "
        "The tool only displays an explicitly supplied approved public-safe snapshot. Rendering inline requires "
        "advertised MCP Apps capability; otherwise use the text fallback. Native model calls and host retention "
        "are controlled by the host and may consume its normal allowance.",
        "",
        "The kit's optional multi-provider panel is a different capability: it uses external model API calls "
        "only with separate explicit permission and budget. Never use it as a silent native-host fallback.",
        "",
        f"Official target documentation: {source}",
        "Full compatibility matrix and host-specific setup suggestions: `docs/host-compatibility.md` in the reviewed kit.",
        "",
    ]
    return "\n".join(text).encode()


def build(target):
    skill_dir, agent_dir, invoke, source = TARGETS[target]
    role_data = roles()
    out = {}
    mappings = []
    aliases = set()
    for name, (role, original) in role_data.items():
        alias = name if target == "codex" else name.replace("_", "-")
        if agent_dir:
            if alias.casefold() in aliases:
                raise ValueError("Native alias collision")
            aliases.add(alias.casefold())
            suffix = ".toml" if target == "codex" else ".md"
            out[f"{agent_dir}/{alias}{suffix}"] = original if target == "codex" else markdown_role(target, role, alias)
        mappings.append({"canonical_id": name, "native_name": alias if agent_dir else None,
                         "availability": "unverified_definition" if agent_dir else "planning_only"})
    if skill_dir:
        if unsafe_link(SKILLS) or not SKILLS.is_dir():
            raise ValueError("Unexpected skills directory")
        for p in sorted(SKILLS.rglob("*")):
            if unsafe_link(p):
                raise ValueError("Unexpected package symlink")
            rel = p.relative_to(SKILLS)
            if "__pycache__" in rel.parts or p.suffix in (".pyc", ".pyo"):
                continue
            if p.is_file():
                reviewed_style_assets = {
                    "scope-gate/vale/.vale.ini",
                    "scope-gate/vale/styles/RoundtableUX/GenericLink.yml",
                    "scope-gate/vale/styles/RoundtableUX/UnqualifiedError.yml",
                }
                if ((p.suffix not in (".md", ".py", ".json") and rel.as_posix() not in reviewed_style_assets)
                        or not SKILL_RE.fullmatch(rel.parts[0])):
                    raise ValueError("Unexpected skill asset")
                data = read_source(p)
                if p.name == "SKILL.md":
                    if len(rel.parts) != 2 or not data.startswith(f"---\nname: {rel.parts[0]}\n".encode()):
                        raise ValueError("Unexpected skill metadata")
                out[f"{skill_dir}/{rel.as_posix()}"] = data
        for name in CHECKS:
            out[f".agent-roundtable/checks/{name}"] = read_source(BASE / "checks" / name)
        out["ROUND_TABLE_RULES.md"] = read_source(BASE / "project/ROUND_TABLE_RULES.md")
    out[ROLE_MAP] = json_bytes({"target": target, "roles": mappings, "note": "Definitions/plans only; no actual host or participation verified."})
    out[GUIDE] = guide(target, skill_dir, agent_dir, invoke, source, len(aliases))
    out["LICENSE"] = read_source(BASE / "LICENSE")
    if len(set(k.casefold() for k in out)) != len(out):
        raise ValueError("Case-insensitive package collision")
    for item in out:
        path = PurePosixPath(item)
        if path.is_absolute() or any(part in ("", ".", "..") for part in path.parts):
            raise ValueError("Unexpected export path")
    out[MANIFEST] = json_bytes({
        "format": 1, "target": target, "host_verified": False,
        "native_role_definitions": len(aliases),
        "files": {name: digest(data) for name, data in sorted(out.items())},
    })
    return out


def check_path(path):
    # Require a physical absolute path (use an explicitly resolved parent).
    if ".." in path.parts:
        raise ValueError("Parent traversal refused")
    path = path.absolute()
    if any(part.casefold() in DENY_COMPONENTS for part in path.parts):
        raise ValueError("Host or sensitive configuration path refused")
    for ancestor in [path, *path.parents]:
        if unsafe_link(ancestor):
            raise ValueError("Symlink path refused; choose a physical export path")
    if path == Path(path.anchor) or path == Path.home().resolve() or path == BASE or BASE in path.parents or path in BASE.parents:
        raise ValueError("Choose a separate local export folder")
    if not path.parent.is_dir():
        raise ValueError("Output parent must already exist")
    if path.exists() and not path.is_dir():
        raise ValueError("Output is not a directory")
    return path


def verify_existing(path, out):
    if not path.exists():
        return False
    if not any(path.iterdir()):
        return False
    # Refuse unrelated directories before walking them or reading any user data.
    manifest = path / MANIFEST
    if (unsafe_link(manifest) or not manifest.is_file() or
            manifest.stat().st_size != len(out[MANIFEST]) or manifest.read_bytes() != out[MANIFEST]):
        raise ValueError("Nonempty or modified output collision")
    # Existing exports are no-ops only if the entire expected tree matches.
    # Search only the explicitly requested output, and refuse rather than merge.
    dirs = {p.as_posix() for name in out for p in PurePosixPath(name).parents if p.as_posix() != "."}
    found = set()
    pending = [path]
    while pending:
        for p in pending.pop().iterdir():
            name = p.relative_to(path).as_posix()
            if unsafe_link(p):
                raise ValueError("Unexpected symlink in output")
            if p.is_dir():
                if name not in dirs:
                    raise ValueError("Nonempty output collision")
                pending.append(p)
            elif p.is_file():
                if name not in out or p.stat().st_size != len(out[name]) or p.read_bytes() != out[name]:
                    raise ValueError("Nonempty or modified output collision")
                found.add(name)
            else:
                raise ValueError("Unexpected output entry")
    if found != set(out):
        raise ValueError("Incomplete or different output; choose a fresh folder")
    return True


def target_file(root, name):
    if unsafe_link(root):
        raise ValueError("Output root symlink refused")
    path = root
    for part in PurePosixPath(name).parts:
        path = path / part
        if unsafe_link(path):
            raise ValueError("Output symlink refused")
    return path


def write_bundle(path, out):
    created_files, created_dirs = [], []
    try:
        if not path.exists():
            path.mkdir()
            created_dirs.append(path)
        if unsafe_link(path) or not path.is_dir() or any(path.iterdir()):
            raise ValueError("Output changed before export")
        for name, data in sorted(out.items(), key=lambda item: (item[0] == MANIFEST, item[0])):
            target = target_file(path, name)
            missing = []
            parent = target.parent
            while parent != path and not parent.exists():
                missing.append(parent)
                parent = parent.parent
            for parent in reversed(missing):
                if unsafe_link(parent):
                    raise ValueError("Output parent symlink")
                parent.mkdir()
                created_dirs.append(parent)
            with target_file(path, name).open("xb") as f:
                created_files.append((name, data))
                f.write(data)
    except (OSError, ValueError):
        # Never remove a file that no longer equals this export's bytes.
        for name, data in reversed(created_files):
            try:
                p = target_file(path, name)
                if p.is_file() and p.stat().st_size == len(data) and p.read_bytes() == data:
                    p.unlink()
            except (OSError, ValueError):
                pass
        for p in reversed(created_dirs):
            try:
                if not unsafe_link(p):
                    p.rmdir()
            except OSError:
                pass
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", required=True, choices=sorted(TARGETS))
    parser.add_argument("--output", required=True, type=Path, help="new or empty separate physical local folder")
    parser.add_argument("--apply", action="store_true", help="write the previewed export only")
    args = parser.parse_args()
    try:
        path = check_path(args.output)
        out = build(args.target)
        identical = verify_existing(path, out)
        print(f"Target {args.target}: {len(out)} exported files; host not verified. No model calls or config registration.")
        if identical:
            print("Existing identical export; no changes.")
        else:
            for name in sorted(out):
                print("ADD", name)
            if args.apply:
                write_bundle(path, out)
                print("Export created. Review before manually copying to a synthetic project.")
            else:
                print("Dry run; no writes. Add --apply to create this export.")
        return 0
    except (OSError, ValueError, TypeError, UnicodeError) as exc:
        # Filesystem paths may be personal; avoid echoing underlying exceptions.
        print("Refused: export destination or source package is unsafe, different, or unavailable. Choose a separate physical empty folder.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
