# Agent Roundtable Implementation Plan

Goal: distribute an original, clean two-mode roundtable kit.
Architecture: one canonical skills package plus project-local role templates and a standard-library installer.
- [x] Verify installer fails safely before implementation (collision, symlinks, root path, unchanged removal).
- [x] Create original roles and skill workflows, marketplace manifest, rules and integration catalog.
- [x] Implement project-local installer, dry-run and hash-based removal; tests repeat install, conflict, symlink and modified uninstall.
- [x] Verify plugin manifest, roles, catalog, synthetic review and full test suite.
- [ ] Audit exact committed files and secret scan. Publish verified public repo with no private metadata.
