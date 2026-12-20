#!/usr/bin/env python3
"""Read-only check of staged, unstaged and non-ignored untracked paths."""
import argparse
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys

def git(root, *args):
    return subprocess.run(["git","--no-optional-locks","-C",str(root),*args],
                          check=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE).stdout

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--project",type=Path,required=True)
    ap.add_argument("--allow",action="append",required=True,help="exact repository-relative file path")
    a=ap.parse_args()
    try:
        allowed=set()
        for path in a.allow:
            parts=path.split("/")
            if any(x in ("",".","..") for x in parts) or PurePosixPath(path).is_absolute():
                raise ValueError("only exact repository-relative paths are accepted")
            allowed.add(path)
        root=a.project.resolve(strict=True)
        if Path(os.fsdecode(git(root,"rev-parse","--show-toplevel")).strip()).resolve()!=root:
            raise ValueError("select the repository root")
        paths=set()
        for flags in [("diff","--cached","--name-only","--no-renames","--no-ext-diff","--ignore-submodules=none","-z","--"),("diff","--name-only","--no-renames","--no-ext-diff","--ignore-submodules=none","-z","--"),("ls-files","--others","--exclude-standard","-z")]:
            paths.update(os.fsdecode(p) for p in git(root,*flags).split(b"\0") if p)
        outside=sorted(paths-allowed)
        print(json.dumps({"changed":sorted(paths),"outside_scope":outside},ensure_ascii=True))
        return 10 if outside else 0
    except (ValueError,OSError,subprocess.CalledProcessError):
        print("INCOMPLETE: invalid scope or unavailable Git evidence",file=sys.stderr)
        return 2

if __name__=="__main__":
    sys.exit(main())
