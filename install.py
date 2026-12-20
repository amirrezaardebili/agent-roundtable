#!/usr/bin/env python3
"""Offline, project-scoped installation. Dry run unless --apply is provided."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent
STATE = ".agent-roundtable/installed.json"

def digest(data):
    return hashlib.sha256(data).hexdigest()

def inventory():
    roles = {f".codex/agents/{p.name}": p for p in (BASE/"roles").glob("roundtable_*.toml")}
    skills = {}
    source = BASE/"plugins/agent-roundtable/skills"
    for p in source.rglob("*"):
        if p.is_symlink():
            raise ValueError("unexpected symlink in package")
        if p.is_file():
            skills[f".agents/skills/{p.relative_to(source).as_posix()}"] = p
    return {**roles, **skills, "ROUND_TABLE_RULES.md": BASE/"project/ROUND_TABLE_RULES.md", ".agent-roundtable/checks/scope.py": BASE/"checks/scope.py"}

def checked(root, relative):
    path = root
    for name in Path(relative).parts:
        if name in ("", ".", "..") or name.startswith("/"):
            raise ValueError("invalid package path")
        path = path/name
        if path.is_symlink():
            raise ValueError(f"symlink refused: {relative}")
        if path != root/relative and path.exists() and not path.is_dir():
            raise ValueError(f"non-directory parent: {relative}")
    if path.exists() and not path.is_file():
        raise ValueError(f"non-file target: {relative}")
    return path

def run(project, apply, remove):
    if project.is_symlink() or not project.is_dir():
        raise ValueError("project must be an existing, non-symlink directory")
    root = project.resolve()
    if root in (Path.home().resolve(), Path(root.anchor), BASE) or BASE in root.parents:
        raise ValueError("choose an existing project, not home, filesystem root or kit checkout")
    files = inventory()
    state = checked(root, STATE)
    owned = {}
    if state.exists():
        raw = json.loads(state.read_text(encoding="utf-8"))
        if not isinstance(raw, dict) or raw.get("format") != 1 or not isinstance(raw.get("files"), dict):
            raise ValueError("invalid installation record")
        owned = raw["files"]
        if any(k not in files or not isinstance(v,str) or len(v) != 64 for k,v in owned.items()):
            raise ValueError("unknown ownership record; use matching kit version")
    elif remove:
        print("No installation record; nothing removed.")
        return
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
            state.unlink()
        return
    planned = {}
    for name,source in sorted(files.items()):
        if source.is_symlink() or not source.is_file():
            raise ValueError("invalid source file")
        data=source.read_bytes()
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
    p.add_argument("--project",type=Path,required=True)
    p.add_argument("--apply",action="store_true",help="perform the previewed changes")
    p.add_argument("--remove",action="store_true")
    a=p.parse_args()
    try:
        run(a.project,a.apply,a.remove)
    except (OSError,ValueError,TypeError) as error:
        print(f"Refused: {error}",file=sys.stderr)
        return 2
    print("Done." if a.apply else "Dry run; no writes.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
