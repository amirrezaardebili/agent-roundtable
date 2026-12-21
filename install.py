#!/usr/bin/env python3
"""Offline, project-scoped installation. Dry run unless --apply is provided."""
import argparse
import hashlib
import json
import os
import runpy
import stat
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent
STATE = ".agent-roundtable/installed.json"
MAX_STATE_BYTES = 1024 * 1024
ROUTING_NAME = "AGENTS.md"
ROUTING_SOURCE = BASE/"project/AGENTS.md"

def digest(data):
    return hashlib.sha256(data).hexdigest()

def path_info(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if (stat.S_ISLNK(info.st_mode)
            or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
        raise ValueError("symlink or reparse point refused; choose a physical path")
    return info

def physical_directory(path):
    # Check lexical ancestors before resolving anything. A Windows junction
    # can pass is_dir() and is_symlink() checks, so use the lstat flags.
    path = path.absolute()
    if ".." in path.parts or (os.name == "nt" and path.drive.startswith("\\")):
        raise ValueError("choose a physical local path without parent traversal")
    for ancestor in [*reversed(path.parents), path]:
        info = path_info(ancestor)
        if info is None or not stat.S_ISDIR(info.st_mode):
            raise ValueError("expected an existing physical directory")
    return path

def checked(root, relative):
    path = physical_directory(root)
    parts = relative.split("/")
    if ('\\' in relative or any(name in ("", ".", "..") for name in parts)
            or Path(relative).is_absolute() or Path(relative).drive):
        raise ValueError("invalid package path")
    # Relative paths are generated from the reviewed package, not user-defined.
    for i, name in enumerate(parts):
        if Path(name).drive or (os.name == "nt" and ":" in name):
            raise ValueError("invalid package path")
        path = path / name
        info = path_info(path)
        expected = stat.S_ISREG if i == len(parts) - 1 else stat.S_ISDIR
        if info is not None and not expected(info.st_mode):
            raise ValueError(f"unexpected target type: {relative}")
    return path

def source_bytes(source):
    # Guard package directory links as well as individual file links. Do not
    # traverse any junction leading outside the reviewed source checkout.
    source = checked(BASE, source.relative_to(BASE).as_posix())
    if not source.is_file():
        raise ValueError("invalid source file")
    return source.read_bytes()

def inventory():
    roles_root = physical_directory(BASE/"roles")
    roles = {f".codex/agents/{p.name}": p for p in roles_root.glob("roundtable_*.toml")}
    skills = {}
    source = physical_directory(BASE/"plugins/agent-roundtable/skills")
    pending = [source]
    while pending:
        for p in pending.pop().iterdir():
            info = path_info(p)
            relative = p.relative_to(source)
            if "__pycache__" in relative.parts or p.suffix in (".pyc", ".pyo"):
                continue
            if info is None:
                raise ValueError("source changed during inventory")
            if stat.S_ISDIR(info.st_mode):
                pending.append(p)
            elif stat.S_ISREG(info.st_mode):
                skills[f".agents/skills/{relative.as_posix()}"] = p
            else:
                raise ValueError("unexpected package file")
    check_names = ("scope.py", "evidence_common.py", "security_evidence.py", "capability_doctor.py", "report_evidence.py")
    checks = {f".agent-roundtable/checks/{name}": BASE/"checks"/name for name in check_names}
    return {**roles, **skills, **checks, "ROUND_TABLE_RULES.md": BASE/"project/ROUND_TABLE_RULES.md"}

def run(project, apply, remove, enable_routing=False):
    root = physical_directory(project)
    resolved = root.resolve()
    if resolved in (Path.home().resolve(), Path(root.anchor), BASE) or BASE in resolved.parents:
        raise ValueError("choose an existing project, not home, filesystem root or kit checkout")
    files = inventory()
    state = checked(root, STATE)
    owned = {}
    if state.exists():
        def unique_pairs(pairs):
            result = {}
            for key, value in pairs:
                if key in result:
                    raise ValueError("duplicate installation record key")
                result[key] = value
            return result
        with state.open("rb") as stream:
            encoded = stream.read(MAX_STATE_BYTES + 1)
        if len(encoded) > MAX_STATE_BYTES:
            raise ValueError("oversized installation record")
        raw = json.loads(encoded.decode("utf-8"), object_pairs_hook=unique_pairs)
        if (not isinstance(raw, dict) or set(raw) != {"format", "files"}
                or type(raw["format"]) is not int or raw["format"] != 1
                or not isinstance(raw["files"], dict)):
            raise ValueError("invalid installation record")
        owned = raw["files"]
        if ROUTING_NAME in owned:
            files[ROUTING_NAME] = ROUTING_SOURCE
        # State is a local ownership assertion, not authenticated provenance.
        # Never permit it to authorize removing locally modified/custom bytes.
        # A matching kit may remove only known, byte-identical bundled files.
        for name, recorded in owned.items():
            source = files.get(name)
            if (source is None or not isinstance(recorded, str)
                    or recorded != digest(source_bytes(source))):
                raise ValueError("unknown ownership record; use matching kit version")
    elif remove:
        print("No installation record; nothing removed.")
        return
    if enable_routing and not remove and ROUTING_NAME not in owned:
        instructions = root/ROUTING_NAME
        if instructions.exists() or instructions.is_symlink() or state.exists():
            print("Existing AGENTS.md preserved; add this optional invocation guidance manually." if instructions.exists() or instructions.is_symlink()
                  else "Existing installation preserved; add this optional invocation guidance manually.")
            print(source_bytes(ROUTING_SOURCE).decode("utf-8"))
        else:
            files[ROUTING_NAME] = ROUTING_SOURCE
    targets = {name: checked(root,name) for name in files}
    if remove:
        # Refuse the whole operation if any owned file was edited.
        for name,h in owned.items():
            p=targets[name]
            if p.exists() and digest(p.read_bytes()) != h:
                raise ValueError(f"modified file preserved: {name}")
        for name in sorted(owned):
            print("REMOVE", name)
        if apply:
            for name,h in owned.items():
                p=checked(root,name)
                if p.exists():
                    if digest(p.read_bytes()) != h:
                        raise ValueError(f"modified file preserved: {name}")
                    p.unlink()
            checked(root,STATE).unlink()
        return
    planned = {}
    for name,source in sorted(files.items()):
        data=source_bytes(source)
        out=targets[name]
        if out.exists():
            if out.read_bytes() != data:
                raise ValueError(f"existing file differs; refusing overwrite: {name}")
            print("KEEP",name)
        else:
            planned[name]=data
            print("ADD",name)
    if not apply or not planned:
        return
    created=[]
    new_owned={**owned,**{k:digest(v) for k,v in planned.items()}}
    if state.exists():
        # Existing install may restore missing owned files only. Never change
        # the ownership log to claim unrelated preexisting files.
        if any(k not in owned or owned[k]!=digest(v) for k,v in planned.items()):
            raise ValueError("installation record already exists; remove before changing versions")
    try:
        for name,data in planned.items():
            p=checked(root,name)
            p.parent.mkdir(parents=True,exist_ok=True)
            with checked(root,name).open("xb") as f:
                created.append(name)
                f.write(data)
        state=checked(root,STATE)
        if not state.exists():
            state.parent.mkdir(parents=True,exist_ok=True)
            with checked(root,STATE).open("x",encoding="utf-8") as f:
                f.write(json.dumps({"format":1,"files":new_owned},sort_keys=True,indent=2)+"\n")
    except Exception:
        # Roll back only files created during this operation and still matching.
        for name in created:
            p=checked(root,name)
            if p.exists() and p.read_bytes()==planned[name]:
                p.unlink()
        raise

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project",type=Path,required=True,help="existing physical local project directory; no symlink or junction ancestors (macOS: use /private/tmp for temporary projects)")
    p.add_argument("--apply",action="store_true",help="perform the previewed changes")
    p.add_argument("--remove",action="store_true")
    p.add_argument("--enable-routing",action="store_true",help="opt in to simple Roundtable prefixes; create AGENTS.md only on a fresh install if absent")

    p.add_argument("--profile",action="store_true",help="optional read-only project marker profile; no installation or modification")
    a=p.parse_args()
    try:
        if a.profile:
            if a.apply or a.remove or a.enable_routing:
                raise ValueError("--profile cannot be combined with installation or removal flags")
            script = BASE/"plugins/agent-roundtable/skills/roundtable/scripts/project-profile.py"
            # Use the same fixed reviewed kit script as the installed skill.
            script = checked(BASE, script.relative_to(BASE).as_posix())
            info = script.lstat()
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError("unsafe bundled profile script")
            return runpy.run_path(str(script))["main"](["--project",str(a.project)])
        if a.remove and a.enable_routing:
            raise ValueError("--enable-routing and --remove cannot be combined")
        run(a.project,a.apply,a.remove,a.enable_routing)
    except (OSError,ValueError,TypeError,RecursionError) as error:
        if a.profile:
            print("Profile refused: unavailable or unsafe project/kit metadata",file=sys.stderr)
        else:
            print(f"Refused: {error}",file=sys.stderr)
        return 2
    print("Done." if a.apply else "Dry run; no writes.")
    if not a.remove:
        print("In a fresh trusted Codex session: $roundtable  |  Roundtable: ...  |  میزگرد: ... (prefixes need the optional routing guidance).")
        if a.apply:
            print("Optional first-run advice: repeat this command with --profile instead of --apply (read-only recommendation, no scan ran automatically).", file=sys.stderr)
    return 0

if __name__ == "__main__":
    sys.exit(main())
