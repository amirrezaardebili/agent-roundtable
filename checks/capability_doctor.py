"""Validate a supplied reviewed capability inventory; optionally hash listed local files."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
from urllib.parse import urlsplit

from evidence_common import digest, fail, load_stdin, pinned_version, print_result, result, schema_version, token

MAX_CAPABILITIES = 100
MAX_FILES = 128
MAX_FILE_BYTES = 16 * 1024 * 1024
MAX_TARGET_BYTES = 64 * 1024 * 1024
PERMISSIONS = {"network","filesystem_read","filesystem_write","execution","external_share"}
REQUIRED = {"id","kind","version","source","sha256","license","review","permissions"}

def valid_source(value):
    if (not isinstance(value, str) or len(value)>300 or not value.isascii() or
            any(ord(c)<33 or ord(c)>126 for c in value)):
        return False
    try:
        url = urlsplit(value)
        return (url.scheme=="https" and url.hostname is not None and "." in url.hostname and
                url.username is None and url.password is None and url.port in (None,443) and
                not url.query and not url.fragment and "\\" not in value)
    except ValueError:
        return False

def declared_license(value):
    return (isinstance(value,str) and len(value)<=96 and
            re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.()+ -]*",value) is not None and
            value.lower() not in {"none","unknown","noassertion","unlicensed"})

# Conservative exclusions are not secret detection; review the manifest before use.
SENSITIVE_PARTS={".git",".ssh",".gnupg",".aws",".azure",".kube",".docker","credentials",
                 "secrets","auth.json","credentials.json","credentials.yml","credentials.yaml",
                 "secrets.json","secrets.yml","secrets.yaml","id_rsa","id_ed25519","id_ecdsa"}

def sensitive(part):
    name=part.casefold()
    return name in SENSITIVE_PARTS or name==".env" or name.startswith(".env.") or name.endswith((".pem",".p12",".pfx",".key"))

def relative_file(value):
    if not isinstance(value,str) or not 1<=len(value)<=240:
        return False
    parts=value.split("/")
    return len(parts)<=16 and all(
        1<=len(part)<=96 and part not in (".","..") and not sensitive(part) and not part.endswith((" ",".")) and
        re.fullmatch(r"[A-Za-z0-9_.+-][A-Za-z0-9_.+ -]*",part) is not None
        for part in parts)

def manifest_digest(files):
    return hashlib.sha256(json.dumps(sorted(files,key=lambda f:f["path"]),
                                     ensure_ascii=True,sort_keys=True,separators=(",",":")).encode("ascii")).hexdigest()

def validate_files(files, expected_digest):
    if not isinstance(files,list) or not 1<=len(files)<=MAX_FILES:
        fail()
    seen=set()
    for file in files:
        if (not isinstance(file,dict) or set(file)!={"path","sha256"} or
                not relative_file(file["path"]) or not digest(file["sha256"])):
            fail()
        key=file["path"].casefold()
        if key in seen:
            fail()
        seen.add(key)
    if manifest_digest(files)!=expected_digest:
        fail()

def validate_inventory(doc):
    if not isinstance(doc,dict) or set(doc)!={"schema_version","capabilities"} or not schema_version(doc["schema_version"]):
        fail()
    capabilities=doc["capabilities"]
    if not isinstance(capabilities,list) or not 1<=len(capabilities)<=MAX_CAPABILITIES:
        fail()
    ids=set()
    for c in capabilities:
        if not isinstance(c,dict) or not REQUIRED.issubset(c) or set(c)-REQUIRED-{"files"}:
            fail()
        if (not token(c["id"],64) or c["id"].casefold() in ids or c["kind"] not in ("skill","plugin","tool","harness") or
                not pinned_version(c["version"]) or not valid_source(c["source"]) or not digest(c["sha256"]) or
                not declared_license(c["license"]) or c["review"] not in ("approved","hold","unknown")):
            fail()
        ids.add(c["id"].casefold())
        permissions=c["permissions"]
        if not isinstance(permissions,dict) or set(permissions)!=PERMISSIONS or any(type(v) is not bool for v in permissions.values()):
            fail()
        if "files" in c:
            validate_files(c["files"],c["sha256"])
    return capabilities

def secure_open_available():
    return (os.name=="posix" and hasattr(os,"O_NOFOLLOW") and hasattr(os,"O_DIRECTORY") and
            os.open in os.supports_dir_fd and os.stat in os.supports_dir_fd and os.stat in os.supports_follow_symlinks)

def physical_directory(raw):
    target=Path(raw)
    if (target.anchor!=os.sep or str(target)!=raw or len(target.parts)<3 or ".." in target.parts or
            any(sensitive(part) for part in target.parts[1:])):
        fail()
    home=Path.home().resolve()
    broad_home_targets={home/name for name in (".codex",".agents",".config","Desktop","Documents","Downloads","Library")}
    if target==home or target in home.parents or target in broad_home_targets:
        fail()
    return target

def open_tree(parent, parts):
    """Open each directory without following any symlink, retaining only the final fd."""
    current=os.dup(parent)
    try:
        for name in parts:
            nxt=os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=current)
            os.close(current)
            current=nxt
        return current
    except BaseException:
        os.close(current)
        raise

def fingerprint(info):
    return (info.st_dev,info.st_ino,info.st_size,info.st_mtime_ns,info.st_ctime_ns,info.st_nlink)

def regular_info(info):
    return stat.S_ISREG(info.st_mode) and info.st_nlink==1 and 0<=info.st_size<=MAX_FILE_BYTES

def hash_listed_file(base,file_path,total):
    parts=file_path.split("/")
    parent=open_tree(base,parts[:-1])
    try:
        name=parts[-1]
        before=os.stat(name,dir_fd=parent,follow_symlinks=False)
        if not regular_info(before) or total+before.st_size>MAX_TARGET_BYTES:
            fail()
        flags=os.O_RDONLY|os.O_NOFOLLOW|getattr(os,"O_NONBLOCK",0)
        fd=os.open(name,flags,dir_fd=parent)
        with os.fdopen(fd,"rb") as stream:
            opened=os.fstat(stream.fileno())
            if not regular_info(opened) or fingerprint(opened)!=fingerprint(before):
                fail()
            h=hashlib.sha256()
            read=0
            while True:
                chunk=stream.read(min(65536,opened.st_size-read+1))
                if not chunk:
                    break
                read+=len(chunk)
                if read>opened.st_size:
                    fail()
                h.update(chunk)
            if read!=opened.st_size or fingerprint(os.fstat(stream.fileno()))!=fingerprint(opened):
                fail()
        return h.hexdigest(),total+read
    finally:
        os.close(parent)

def verify_target(capability,raw_target):
    if not secure_open_available() or "files" not in capability:
        return result("UNKNOWN","secure file verification unavailable or explicit manifest absent")
    target=physical_directory(raw_target)
    anchor=os.open(target.anchor,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        base=open_tree(anchor,target.parts[1:])
    finally:
        os.close(anchor)
    try:
        total=0
        for file in capability["files"]:
            computed,total=hash_listed_file(base,file["path"],total)
            if computed!=file["sha256"]:
                return result("HOLD","listed file hash mismatch")
    finally:
        os.close(base)
    return result("PASS","listed file hashes match supplied manifest; not verification or permission")

def evaluate(doc,chosen=None,target=None):
    capabilities=validate_inventory(doc)
    if any(c["review"]=="hold" for c in capabilities):
        return result("HOLD","one or more reviewed capability entries are held")
    if any(c["review"]!="approved" for c in capabilities):
        return result("UNKNOWN","one or more capability reviews are unresolved")
    if chosen is None and target is None:
        return result("PASS","reviewed capability inventory supplied; not verification or permission")
    selected=[c for c in capabilities if c["id"]==chosen]
    if len(selected)!=1 or target is None:
        fail()
    return verify_target(selected[0],target)

def arguments(argv):
    if not argv:
        return None,None
    if len(argv)!=4 or set(argv[::2])!={"--capability","--target"}:
        fail()
    pairs=dict(zip(argv[::2],argv[1::2]))
    if not token(pairs["--capability"],64):
        fail()
    return pairs["--capability"],pairs["--target"]

def main(argv=None):
    argv=sys.argv[1:] if argv is None else argv
    if argv==["--help"]:
        print("Usage: capability_doctor.py [--capability ID --target ABSOLUTE_PHYSICAL_DIR] < inventory.json")
        return 0
    try:
        selected,target=arguments(argv)
        answer=evaluate(load_stdin(),selected,target)
    except (ValueError,UnicodeError,RecursionError,OSError,TypeError,OverflowError):
        answer=result("UNKNOWN","invalid, oversized or unsafe capability evidence or target")
    return print_result(answer)

if __name__=="__main__":
    sys.exit(main())
