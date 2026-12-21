# Optional first-use project profile

The profile adapts Roundtable **recommendations**, not the application code or
global agent settings. It is a deterministic, offline suggestion using only
metadata for a small fixed set of conventional top-level filenames. Running a
normal installer preview or applying an installation never triggers this scan.

From a reviewed kit checkout, before or immediately after installation:

```text
python3 install.py --project "/absolute/physical/project" --profile
```

Or from the installed skill in an explicitly authorized project root:

```text
python3 .agents/skills/roundtable/scripts/project-profile.py --project "/absolute/physical/project"
```

Replace the example with the intended absolute, existing, physical project
directory. Never point it at home, a broad workspace collection, system root,
or a network filesystem. On macOS, use the physical path rather than a symlink (for example,
`/private/tmp` rather than `/tmp` for a specific test project).
The installer flag cannot be combined with installation, routing, or removal.

The JSON includes fixed candidate signals (e.g. `go-tooling`), primary stack
signal (`unknown` if none or several independent ecosystems are seen), suggested
workflow skills, an optional smart roster policy capped at eight roles, and
unknown availability and installed configuration with zero attempts. A filename only suggests tooling;
packages, versions, actual language/framework, architecture, databases, and
deployment topology are **not** confirmed. A package manifest is not a
declaration of server-side or browser-side behavior. Unknown means unknown.

The tool does not recursively enumerate anything, read application or user project files
(including manifests, configuration, credentials, instructions, code, or Git
history), use a model or make network requests, install dependencies, write
project files, or modify any active agent policy. Symlink/reparse-point paths,
hard-linked or non-regular marker files, traversal, and unsafe broad roots are
refused. Metadata-only inspection still assumes a trusted project root that
isn't being concurrently replaced; don't run against an actively hostile mount.
The CLI uses only fixed recommendation constants checked against the reviewed role
catalog and workflow skills in release tests; it never opens bundled catalogs
or instructions and never executes sibling helpers at runtime. This avoids any
dependency on live file-identity semantics or line endings. It does not verify
whether a local installation is current, intact, or enabled, and cannot attest
actual role availability. Verify the reviewed installed kit and host explicitly
before proceeding. It prints no project paths, raw names or file contents.

To preview the recommendation, inspect the optional policy separately:

```text
python3 .agents/skills/roundtable/scripts/project-profile.py --project "/absolute/physical/project" --policy-only
```

Only if you choose to adopt it, save the reviewed policy JSON in a **new** private
file at your explicitly authorized location, outside any shared repository,
then use the usual roster planner:

```text
python3 .agents/skills/roundtable/scripts/roster.py --policy "/private/path/reviewed-project-policy.json"
```

The proposed policy uses smart mode, a short ordered list, up to eight planned
roles, an initial word cap of 90, and zero challenge rounds. All bundled roles
remain enabled by package default (not a live check of local settings); others outside the opted-in shortlist are not
disabled, and host availability remains unknown. You can change the policy
or keep the default full review. Confirm the actual available roles and budget
before dispatch; no automatic calls or consensus are implied. This is a smaller
planning suggestion, not a measured token or response-time improvement.

The profile is discoverable on first Roundtable use in a trusted, explicitly
scoped local project. If the scope is not clear, the assistant asks or skips
the profile rather than scanning another directory. Meeting profile selection
and actual execution remain separate, user-controlled actions.
