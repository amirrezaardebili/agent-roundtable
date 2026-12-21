"""Exercise the public host bundle CLI against isolated synthetic folders."""
import hashlib
import json
import os
import runpy
import stat
from types import SimpleNamespace
from unittest.mock import Mock
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
ENTRY = ROOT / "host-setup.py"
TARGETS = {
    "codex": (".agents/skills", ".codex/agents", 212),
    "claude-code": (".claude/skills", ".claude/agents", 212),
    "claude-desktop": (None, None, 0),
    "gemini-cli": (".agents/skills", ".gemini/agents", 212),
    "cursor": (".agents/skills", None, 0),
    "grok-build": (".agents/skills", None, 0),
    "grok-terminal": (".grok/skills", None, 0),
    "antigravity": (".agents/skills", ".agents/agents", 212),
    "generic": (".agents/skills", None, 0),
    "copilot-vscode": (".agents/skills", None, 0),
    "opencode": (".opencode/skills", None, 0),
}


def launch(target, output, apply=False):
    args = [sys.executable, "-B", str(ENTRY), "--target", target, "--output", str(output)]
    if apply:
        args.append("--apply")
    return subprocess.run(args, capture_output=True, text=True, timeout=15)


def files(path):
    return {p.relative_to(path).as_posix(): p.read_bytes() for p in path.rglob("*") if p.is_file()}


class Hosts(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name).resolve()

    def test_preview_is_read_only_and_requires_explicit_target(self):
        out = self.path / "preview"
        result = launch("claude-code", out)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(out.exists())
        self.assertIn("Dry run", result.stdout)
        self.assertNotEqual(launch("unsupported", out).returncode, 0)
        self.assertFalse(out.exists())

    def test_all_targets_emit_deterministic_manifest_and_safe_layout(self):
        for target, (skills, agents, count) in TARGETS.items():
            with self.subTest(target=target):
                out = self.path / target
                self.assertEqual(launch(target, out, True).returncode, 0)
                data = files(out)
                manifest = json.loads(data["roundtable-export.json"])
                self.assertEqual(manifest["target"], target)
                self.assertEqual(manifest["native_role_definitions"], count)
                self.assertEqual(manifest["host_verified"], False)
                self.assertEqual(manifest["files"], {
                    k: hashlib.sha256(v).hexdigest() for k, v in data.items()
                    if k != "roundtable-export.json"
                })
                mapping = json.loads(data["roundtable-role-map.json"])
                self.assertEqual(len(mapping["roles"]), 212)
                self.assertEqual(len({r["canonical_id"] for r in mapping["roles"]}), 212)
                aliases = [r["native_name"] for r in mapping["roles"] if r["native_name"] is not None]
                self.assertEqual(len(aliases), count)
                self.assertEqual(len(set(aliases)), count)
                self.assertEqual(len(list((out / agents).glob("*"))) if agents else 0, count)
                if skills:
                    self.assertEqual(len(list((out / skills).glob("*/SKILL.md"))), 19)
                    for skill in (out / skills).glob("*/SKILL.md"):
                        self.assertIn(f"name: {skill.parent.name}", skill.read_text())
                else:
                    self.assertFalse(any(k.endswith("SKILL.md") for k in data))
                self.assertFalse(any(k.endswith(("settings.json", "mcp.json", "config.toml", "AGENTS.md", "CLAUDE.md", "GEMINI.md")) for k in data))
                self.assertEqual(launch(target, out, True).returncode, 0)
                self.assertEqual(files(out), data)

    def test_native_metadata_uses_restricted_documented_tools(self):
        for target, (prefix, tools) in {
            "claude-code": (".claude/agents", 'tools: ["Read", "Grep", "Glob"]'),
            "gemini-cli": (".gemini/agents", 'tools: ["read_file", "grep_search", "glob"]'),
            "antigravity": (".agents/agents", 'tools: ["read_file", "send_message"]'),
        }.items():
            out = self.path / target
            self.assertEqual(launch(target, out, True).returncode, 0)
            text = (out / prefix / "roundtable-backend.md").read_text()
            frontmatter = text.split("---")[1]
            self.assertIn(tools, frontmatter)
            self.assertIn("model: inherit", frontmatter)
            for forbidden in ("run_command", "run_shell_command", "Bash", "Write", "Edit", "mcpServers"):
                self.assertNotIn(forbidden, frontmatter)
            if target == "antigravity":
                self.assertIn("excludeDefaultComponents: true", frontmatter)
                self.assertIn('commandExecutionPolicy: "off"', frontmatter)
                self.assertIn("mainAgent: false", frontmatter)
            self.assertIn("roundtable_backend", text)

    def test_collision_and_modified_bundle_preserved(self):
        out = self.path / "existing"
        out.mkdir()
        sentinel = out / "sentinel.txt"
        sentinel.write_text("user data")
        self.assertNotEqual(launch("generic", out, True).returncode, 0)
        self.assertEqual(files(out), {"sentinel.txt": b"user data"})
        out = self.path / "export"
        self.assertEqual(launch("generic", out, True).returncode, 0)
        document = out / "ROUND_TABLE_HOST_GUIDE.md"
        document.write_text("user edited")
        before = files(out)
        self.assertNotEqual(launch("generic", out, True).returncode, 0)
        self.assertNotEqual(launch("claude-code", out, True).returncode, 0)
        self.assertEqual(files(out), before)

    def test_symlink_ancestors_and_global_config_paths_refused(self):
        real = self.path / "real"
        real.mkdir()
        link = self.path / "link"
        try:
            link.symlink_to(real, target_is_directory=True)
        except OSError:
            if os.name != "nt":
                raise
        else:
            self.assertNotEqual(launch("generic", link / "out", True).returncode, 0)
            self.assertEqual(list(real.iterdir()), [])
        config = self.path / ".codex"
        config.mkdir()
        self.assertNotEqual(launch("generic", config / "out", True).returncode, 0)
        self.assertEqual(list(config.iterdir()), [])
        self.assertNotEqual(launch("generic", self.path / "a" / ".." / "out", True).returncode, 0)

    def test_exported_planner_executes_without_source_checkout(self):
        out = self.path / "standalone"
        self.assertEqual(launch("claude-code", out, True).returncode, 0)
        planner = out / ".claude/skills/roundtable/scripts/roster.py"
        result = subprocess.run([sys.executable, "-B", str(planner), "--only", "roundtable_backend"],
                                cwd=str(out), capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["planned_order"], ["roundtable_backend"])
        manifest = json.loads((out / "roundtable-export.json").read_bytes())
        self.assertIn(".agent-roundtable/checks/report_evidence.py", manifest["files"])

    def test_reparse_point_classification_without_windows_runtime(self):
        module = runpy.run_path(str(ENTRY))
        unsafe = module["unsafe_link"]
        node = Mock()
        node.lstat.return_value = SimpleNamespace(st_mode=stat.S_IFDIR, st_file_attributes=0x400)
        self.assertTrue(unsafe(node))
        node.lstat.return_value = SimpleNamespace(st_mode=stat.S_IFDIR, st_file_attributes=0)
        self.assertFalse(unsafe(node))
        node.lstat.return_value = SimpleNamespace(st_mode=stat.S_IFLNK)
        self.assertTrue(unsafe(node))
        node.lstat.side_effect = FileNotFoundError
        self.assertFalse(unsafe(node))

    # The mandatory portable suite verifies lstat/reparse classification. Real
    # Windows junction creation depends on the runner's filesystem/permissions.
    # Register this extra test only on an explicitly opted-in Windows runner.
    if os.name == "nt" and os.environ.get("ROUNDTABLE_WINDOWS_JUNCTION_SMOKE") == "1":
        def test_windows_junction_parent_refused(self):
            real = self.path / "sibling-project"
            real.mkdir()
            junction = self.path / "junction"
            result = subprocess.run(["cmd", "/c", "mklink", "/J", str(junction), str(real)],
                                    capture_output=True, text=True, timeout=10)
            if result.returncode:
                self.fail("NOT VERIFIED: directory junction unavailable on this Windows fixture")
            try:
                self.assertNotEqual(launch("generic", junction / "out", True).returncode, 0)
                self.assertEqual(list(real.iterdir()), [])
            finally:
                os.rmdir(junction)

    def test_existing_empty_folder_supported(self):
        out = self.path / "empty"
        out.mkdir()
        self.assertEqual(launch("generic", out, True).returncode, 0)
        self.assertTrue((out / "roundtable-export.json").exists())


if __name__ == "__main__":
    unittest.main()
