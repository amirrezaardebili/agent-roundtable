#!/usr/bin/env python3
"""Local release evidence, never calls models or scanners. Run trusted checkout only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import stat
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = ('python-unit', 'installer-lifecycle', 'node-available', 'docs-gate')
NONEXECUTED = ('native-tk-interaction', 'live-provider', 'external-scanner', 'production-load')
CHECK_NAMES = {*REQUIRED, 'local-browser', *NONEXECUTED}
MAX_RECEIPT = 1024 * 1024
STATES = {'PASS', 'FAIL', 'SKIP', 'BLOCKED'}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode('utf-8')


def command(args, timeout=180):
    # Do not inherit model keys, GitHub tokens, or arbitrary config variables.
    allow = ('PATH', 'SYSTEMROOT', 'WINDIR', 'COMSPEC', 'PATHEXT', 'TEMP', 'TMP', 'TMPDIR', 'HOME', 'USERPROFILE', 'LOCALAPPDATA', 'APPDATA', 'LANG', 'LC_ALL')
    env = {k:os.environ[k] for k in allow if k in os.environ}
    env.update(PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1', GIT_TERMINAL_PROMPT='0')
    return subprocess.run(args, cwd=ROOT, env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, timeout=timeout, check=False)


def git(*args):
    result = command(['git', '--no-replace-objects', *args], timeout=20)
    if result.returncode:
        raise ValueError('Git provenance unavailable')
    return result.stdout


def tracked_file(name):
    # Resolve each descendant without traversing symlinked directories or
    # Windows reparse points. ROOT itself is the resolved, trusted checkout.
    if ('\\' in name or any(part in ('', '.', '..') for part in name.split('/'))
            or Path(name).is_absolute() or Path(name).drive):
        raise ValueError('Unsafe tracked path; provenance blocked')
    current = ROOT
    parts = name.split('/')
    for i, part in enumerate(parts):
        if Path(part).drive or (os.name == 'nt' and ':' in part):
            raise ValueError('Unsafe tracked path; provenance blocked')
        current = current / part
        info = current.lstat()
        reparse = getattr(info, 'st_file_attributes', 0) & getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 0)
        expected = stat.S_ISREG if i == len(parts) - 1 else stat.S_ISDIR
        if reparse or not expected(info.st_mode):
            raise ValueError('Non-regular tracked path; provenance blocked')
    return current, info


def digest_blob(name, size, oid, mode, capture=False):
    target, info = tracked_file(name)
    if info.st_size != size:
        # Do not read a modified file whose size may be arbitrarily large.
        raise ValueError('Tracked file size differs from HEAD')
    content = hashlib.sha256()
    blob = hashlib.new('sha1' if len(oid) == 40 else 'sha256', usedforsecurity=False)
    blob.update(f'blob {size}\0'.encode('ascii'))
    data = bytearray() if capture else None
    with target.open('rb') as file:
        opened = os.fstat(file.fileno())
        if (not stat.S_ISREG(opened.st_mode) or opened.st_size != size
                or (opened.st_dev, opened.st_ino) != (info.st_dev, info.st_ino)):
            raise ValueError('Tracked file changed during provenance')
        remaining = size
        while remaining:
            chunk = file.read(min(remaining, 1024 * 1024))
            if not chunk:
                raise ValueError('Tracked file changed during provenance')
            remaining -= len(chunk)
            content.update(chunk)
            blob.update(chunk)
            if data is not None:
                data.extend(chunk)
        if file.read(1):
            raise ValueError('Tracked file grew during provenance')
        after = os.fstat(file.fileno())
        if (after.st_size, after.st_mtime_ns, after.st_ctime_ns, after.st_mode) != (
                opened.st_size, opened.st_mtime_ns, opened.st_ctime_ns, opened.st_mode):
            raise ValueError('Tracked file changed during provenance')
    # POSIX worktrees expose Git's owner executable bit; Windows does not.
    # The index mode is checked on all platforms independently below.
    exact_mode = os.name == 'nt' or bool(info.st_mode & stat.S_IXUSR) == (mode == b'100755')
    return content.hexdigest(), blob.hexdigest() == oid and exact_mode, data


def provenance():
    commit = git('rev-parse', 'HEAD').decode('ascii').strip()
    if not re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}', commit):
        raise ValueError('Invalid HEAD')
    top = git('rev-parse', '--show-toplevel').decode('utf-8').rstrip('\r\n')
    if Path(top).resolve() != ROOT:
        raise ValueError('Not a release checkout root')

    # Git status can hide modified files (assume-unchanged, skip-worktree,
    # filemode=false or filters). Compare the actual HEAD object's blobs and
    # the complete staged index independently. Git replacement refs are off.
    tree = {}
    for raw in git('ls-tree', '-r', '-l', '-z', '--full-tree', commit).split(b'\0'):
        if not raw:
            continue
        metadata, sep, path = raw.partition(b'\t')
        mode, kind, oid, size = metadata.split()
        if (not sep or not path or path in tree or kind != b'blob'
                or mode not in (b'100644', b'100755') or not size.isdigit()
                or len(oid) != len(commit) or not re.fullmatch(rb'[0-9a-f]+', oid)):
            raise ValueError('Unsupported HEAD tree entry')
        tree[path] = (mode, oid, int(size))
    expected_index = sorted(mode + b' ' + oid + b' 0\t' + path
                            for path, (mode, oid, _) in tree.items())
    index = sorted(raw for raw in git('ls-files', '--stage', '-z').split(b'\0') if raw)
    clean = index == expected_index and not git('ls-files', '--others', '--exclude-standard', '-z')

    files = []
    plugin_path = b'plugins/agent-roundtable/.codex-plugin/plugin.json'
    plugin_bytes = None
    # Enumerate only HEAD's tracked paths; never open ignored, staged-only
    # or untracked files, even if their names appear in the Git index/status.
    for raw, (mode, oid, size) in sorted(tree.items()):
        name = raw.decode('utf-8')
        digest, matches, data = digest_blob(name, size, oid.decode('ascii'), mode, raw == plugin_path)
        clean = clean and matches
        files.append({'path':name, 'sha256':digest})
        if raw == plugin_path:
            plugin_bytes = data
    if plugin_bytes is None:
        raise ValueError('Tracked plugin metadata missing')
    metadata = json.loads(plugin_bytes.decode('utf-8'))
    version = metadata.get('version') if isinstance(metadata, dict) else None
    if not isinstance(version, str) or not re.fullmatch(r'\d+\.\d+\.\d+(?:[-+][A-Za-z0-9.-]+)?', version):
        raise ValueError('Invalid plugin metadata')
    clean = clean and git('rev-parse', 'HEAD').decode('ascii').strip() == commit
    return {'commit':commit, 'clean':clean, 'tree_sha256':sha(canonical(files)),
            'version':version, 'tracked_files':len(files)}


def record(name,status,required,detail):
    if status not in STATES:
        raise ValueError('Unknown status')
    return dict(name=name,status=status,required=required,detail=detail)


def valid_source(source):
    return (isinstance(source, dict)
            and set(source) == {'commit','clean','tree_sha256','version','tracked_files'}
            and isinstance(source['commit'],str)
            and re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}',source['commit']) is not None
            and type(source['clean']) is bool
            and isinstance(source['tree_sha256'],str)
            and re.fullmatch(r'[0-9a-f]{64}',source['tree_sha256']) is not None
            and isinstance(source['version'],str)
            and re.fullmatch(r'\d+\.\d+\.\d+(?:[-+][A-Za-z0-9.-]+)?',source['version']) is not None
            and type(source['tracked_files']) is int and source['tracked_files'] > 0)


def valid_tools(versions):
    patterns = {'python':r'\d+\.\d+\.\d+', 'node':r'v\d+\.\d+\.\d+',
                'git':r'git version \d+\.\d+(?:\.[0-9A-Za-z.]+)?(?: \([A-Za-z0-9 .-]+\))?',
                'platform':r'[A-Za-z0-9._-]+', 'architecture':r'[A-Za-z0-9._-]+'}
    return (isinstance(versions,dict) and set(versions) == set(patterns)
            and all(isinstance(versions[name],str) and len(versions[name]) <= 100
                    and re.fullmatch(pattern, versions[name]) is not None
                    and versions[name].lower() not in ('unknown','none','unavailable')
                    for name,pattern in patterns.items()))


def valid_rows(checks):
    if not isinstance(checks,list) or len(checks) != len(CHECK_NAMES):
        return False
    names = set()
    for row in checks:
        if (not isinstance(row,dict) or set(row) != {'name','status','required','detail'}
            or not isinstance(row['name'],str) or row['name'] not in CHECK_NAMES or row['name'] in names
            or not isinstance(row['status'],str) or row['status'] not in STATES
            or type(row['required']) is not bool or not isinstance(row['detail'],str)
            or not row['detail'] or len(row['detail']) > 500):
            return False
        name = row['name']
        names.add(name)
        if name in REQUIRED and not row['required']:
            return False
        if name in NONEXECUTED and (row['required'] or row['status'] != 'SKIP'):
            return False
        if name == 'local-browser' and not row['required'] and row['status'] != 'SKIP':
            return False
    return names == CHECK_NAMES


def parse_receipt(raw):
    if len(raw) > MAX_RECEIPT:
        raise ValueError('Receipt too large')
    def unique(pairs):
        out = {}
        for k,v in pairs:
            if k in out:
                raise ValueError('Duplicate receipt key')
            out[k]=v
        return out
    def reject(_value):
        raise ValueError('Unsupported receipt number')
    try:
        return json.loads(raw.decode('utf-8'),object_pairs_hook=unique,
                          parse_float=reject,parse_constant=reject)
    except RecursionError as error:
        raise ValueError('Receipt nesting too deep') from error


def overall(source,checks):
    if not valid_source(source) or not source['clean'] or not valid_rows(checks):
        return 'BLOCKED'
    names = [c['name'] for c in checks]
    if len(names) != len(set(names)) or not set(REQUIRED) <= set(names):
        return 'BLOCKED'
    mandatory = [c for c in checks if c['required'] or c['name'] in REQUIRED]
    for status in ('FAIL','BLOCKED','SKIP'):
        if any(c['status'] == status for c in mandatory):
            return status
    if any(c['status'] != 'PASS' for c in mandatory):
        return 'BLOCKED'
    return 'PASS'


def receipt(source,checks,versions=None):
    status = overall(source,checks)
    if status == 'PASS' and not valid_tools(versions):
        status = 'BLOCKED'
    body = {'format':1, 'provenance':source, 'checks':checks,
            'tools':versions or {}, 'overall':status}
    return {**body, 'sha256':sha(canonical(body))}


def verify(report, source, require_browser=False):
    # A structural check, never an attestation that recorded tests executed.
    try:
        if (not isinstance(report,dict) or set(report) != {'format','provenance','checks','tools','overall','sha256'}
            or type(report['format']) is not int or report['format'] != 1
            or not valid_source(report['provenance']) or not valid_tools(report['tools'])
            or not valid_rows(report['checks'])):
            return False
        checks = report['checks']
        if require_browser and not any(r['name']=='local-browser' and r['required'] and r['status']=='PASS' for r in checks):
            return False
        expected = receipt(source, checks, report['tools'])
        return report == expected and expected['overall'] == 'PASS'
    except (KeyError, TypeError, ValueError, AttributeError):
        return False


def unit_result(code, output):
    if code:
        return 'FAIL'
    match = re.search(r'^Ran (\d+) tests? in ', output, re.M)
    if not match or int(match.group(1)) == 0 or not re.search(r'^OK(?:\s|$|\()', output, re.M):
        return 'BLOCKED'
    if re.search(r'\b(?:skipped|expected failures)=[1-9]\d*', output):
        return 'SKIP'
    return 'PASS'


def installer_fixture():
    name = 'installer-lifecycle'
    try:
        with tempfile.TemporaryDirectory(prefix='roundtable-release-') as tmp:
            project = Path(tmp).resolve() / 'project'
            project.mkdir()
            owner = project / 'AGENTS.md'
            owner.write_bytes(b'owner content')
            def invoke(*args):
                p = command([sys.executable, '-B', str(ROOT/'install.py'), '--project', str(project), *args], 60)
                return p.returncode == 0
            def require(condition):
                if not condition:
                    raise ValueError('fixture invariant failed')
            require(invoke() and list(project.iterdir()) == [owner])
            require(invoke('--apply','--enable-routing'))
            agent = project/'.codex/agents/roundtable_cto.toml'
            previous = agent.read_bytes()
            state = project/'.agent-roundtable/installed.json'
            require(state.is_file() and invoke('--apply'))
            agent.write_bytes(b'local customization')
            require(not invoke('--remove','--apply') and not invoke('--apply'))
            require(agent.read_bytes() == b'local customization' and state.is_file())
            agent.write_bytes(previous)
            # Documented safe upgrade path: remove the old package then install anew.
            require(invoke('--remove','--apply') and not state.exists() and not agent.exists())
            require(invoke('--apply') and agent.read_bytes() == previous)
            require(invoke('--remove','--apply') and owner.read_bytes() == b'owner content')
        return record(name,'PASS',True,'Dry run; install; idempotency; edited-file refusal; remove/reinstall; owner preservation (same-version fixture, not historic upgrade).')
    except subprocess.TimeoutExpired:
        return record(name,'BLOCKED',True,'Installer fixture timeout.')
    except (OSError, ValueError):
        return record(name,'FAIL',True,'Installer fixture invariant failed; output withheld.')


def checks(browser=False):
    results = []
    versions = {'python':platform.python_version(), 'platform':platform.system(), 'architecture':platform.machine()}
    try:
        versions['git'] = git('--version').decode('ascii').strip()
    except (OSError,ValueError,UnicodeError,subprocess.TimeoutExpired):
        pass
    try:
        p = command([sys.executable,'-B','-m','unittest','discover','-s','tests','-v'])
        output = p.stdout.decode('utf-8',errors='replace')
        count = re.search(r'^Ran (\d+) tests? in ',output,re.M)
        results.append(record('python-unit',unit_result(p.returncode,output),True,
                              'Executed '+(count.group(1) if count else 'unknown number of')+' tests; child output withheld.'))
    except (OSError,subprocess.TimeoutExpired):
        results.append(record('python-unit','BLOCKED',True,'Unit test execution unavailable or timed out.'))
    results.append(installer_fixture())
    try:
        p = command(['node','--version'],10)
        version = p.stdout.decode('ascii').strip()
        present = p.returncode == 0 and re.fullmatch(r'v\d+\.\d+\.\d+',version)
        if present:
            versions['node'] = version
        results.append(record('node-available','PASS' if present else 'BLOCKED',True,'Node required for JavaScript compatibility tests.'))
    except (UnicodeError,OSError,subprocess.TimeoutExpired):
        results.append(record('node-available','BLOCKED',True,'Node version could not be established.'))
    try:
        p = command([sys.executable,'-B',str(ROOT/'checks/docs_gate.py')],60)
        status = 'PASS' if p.returncode == 0 and b'Docs gate passed:' in p.stdout else 'FAIL'
        results.append(record('docs-gate',status,True,'Generated examples, localized guides and release facts.'))
    except (OSError,subprocess.TimeoutExpired):
        results.append(record('docs-gate','BLOCKED',True,'Documentation gate unavailable or timed out.'))
    if browser:
        try:
            p = command([sys.executable,'-B',str(ROOT/'tests/browser_workspace_smoke.py')],110)
            status = 'PASS' if p.returncode == 0 and b'PASS: real headless browser DOM exercised' in p.stdout else 'FAIL'
            results.append(record('local-browser',status,True,'Synthetic DOM smoke test, not native GUI/accessibility coverage.'))
        except (OSError,subprocess.TimeoutExpired):
            results.append(record('local-browser','BLOCKED',True,'Browser unavailable or timed out.'))
    else:
        results.append(record('local-browser','SKIP',False,'Optional browser test not requested.'))
    for name in NONEXECUTED:
        results.append(record(name,'SKIP',False,'Outside this offline evidence scope.'))
    return results,versions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser',action='store_true',help='Explicitly require local browser smoke test.')
    parser.add_argument('--verify',type=Path,help='Check a local JSON receipt against current clean checkout.')
    args = parser.parse_args()
    if args.verify and args.browser:
        parser.error('--browser and --verify are separate modes')
    try:
        source = provenance()
        if args.verify:
            if not args.verify.is_file() or args.verify.stat().st_size > MAX_RECEIPT:
                raise ValueError('Invalid receipt')
            with args.verify.open('rb') as file:
                report = parse_receipt(file.read(MAX_RECEIPT + 1))
            ok = verify(report,source)
            print('PASS: receipt structurally matches source and required checks; not execution attestation' if ok else 'BLOCKED: stale or incomplete receipt')
            return 0 if ok else 1
        if not source['clean']:
            raise ValueError('Checkout does not exactly match HEAD')
        rows, versions = checks(args.browser)
        if provenance() != source:
            source = {**source,'clean':False}
        report = receipt(source,rows,versions)
        print(json.dumps(report,sort_keys=True,indent=2))
        return 0 if report['overall'] == 'PASS' else 1
    except (OSError,ValueError,UnicodeError,subprocess.TimeoutExpired):
        print(json.dumps({'format':1,'overall':'BLOCKED','reason':'Provenance or receipt unavailable.'}))
        return 1


if __name__ == '__main__':
    sys.exit(main())
