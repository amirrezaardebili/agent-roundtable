# Capability Doctor

An offline advisory checker for a supplied, previously reviewed capability inventory. It never discovers the workstation's plugins, inspects credentials, installs packages, calls models, runs scripts, opens network connections or grants permissions. Independent review establishes provenance, license, trust and scope.

~~~sh
python3 checks/capability_doctor.py < capabilities.json
~~~

Each record declares an ID, kind (skill, plugin, tool, harness), specific version, HTTPS source without embedded credentials/query/fragment, pinned lower-case SHA-256 digest, license statement, review decision and explicit permission booleans. These describe supplied evidence, not permissions to execute. A claimed approved status cannot authenticate the reviewer.

### Fictional inventory example

All values are illustrative; review is deliberately unresolved and its package digest is not verified.

~~~json
{
  "schema_version": 1,
  "capabilities": [
    {
      "id": "example-skill",
      "kind": "skill",
      "version": "1.2.3",
      "source": "https://example.invalid/example-skill",
      "sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "license": "MIT",
      "review": "unknown",
      "permissions": {
        "network": false,
        "filesystem_read": true,
        "filesystem_write": false,
        "execution": false,
        "external_share": false
      }
    }
  ]
}
~~~

Do not supply private URLs, identifiers, raw settings or secrets. A version label and HTTPS URL are not proof of trustworthy software. See [optional upstream integrations](integrations.md).

## Optional verification of explicit listed files

For a specifically scoped reviewed local capability directory, add a nonempty files list to its inventory record. Each item has exactly path and sha256. Replace the record digest with the canonical file-manifest SHA-256. Without files, that digest is a declared artifact pin the doctor cannot verify.

Canonical encoding: sort file objects by path, serialize the list using Python JSON with ensure_ascii=True, sort_keys=True, separators=(",", ":"), UTF-8/ASCII bytes and no newline, then SHA-256 the serialized bytes. Each listed file digest is the SHA-256 of its raw bytes. Obtain the trusted manifest independently; do not derive a new expected manifest from a changed installation.

Use an exact reviewed ID and absolute physical (not symlinked) directory path:

~~~sh
python3 checks/capability_doctor.py --capability example-skill --target /absolute/physical/reviewed-skill < capabilities.json
~~~

Only supported where POSIX allows secure descriptor-relative nofollow file opens. Checks only listed regular files, never omitted files or the whole directory tree. Relative traversal, duplicate paths (including case-insensitive aliases), special files, symlinks, hard links, some known credential locations, filesystem root, user home and common broad user directories are refused. Exclusions are not comprehensive secret detection. Never use sensitive manifests or targets. The check is not race-proof on a malicious concurrently modified filesystem; files changing during reads are refused.

Limits: 256 KiB UTF-8 JSON, up to 100 records, up to 128 listed files per record, 16 MiB per checked file and 64 MiB total per target. Exact fields, unique keys, no floats/nonfinite values. No dynamic command is accepted. Unsupported secure file checks return UNKNOWN instead of falling back to weaker opens; inventory-level checks do not require a target.

## Result

- **PASS (0)**: structurally complete inventory, all entries marked approved. With explicit target, listed hashes also matched the supplied manifest at read time. **Not verification of the review or package safety, or permission to execute.**
- **HOLD (10)**: a reviewed entry is held or a checked file digest differs. Stop and investigate through a separately authorized scoped review.
- **UNKNOWN (2)**: invalid, missing, unsafe, oversized, unreadable, unsupported, unresolved or unavailable evidence.

The doctor prints fixed result messages; IDs, paths, contents, digests and URL values are never printed. It never modifies targets or inventory.
