import importlib.util
import json
import os
import re
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

BASE = Path(__file__).resolve().parents[1]
SCRIPTS = BASE / "plugins/agent-roundtable/skills/roundtable/scripts"
PROFILE = SCRIPTS / "project-profile.py"


class ProjectProfileTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "private-fixture-do-not-echo"
        self.root.mkdir()

    def run_profile(self, *args, project=None):
        return subprocess.run(
            [sys.executable, "-B", str(PROFILE), "--project",
             str(self.root if project is None else project), *args],
            capture_output=True, text=True,
        )

    def report(self):
        result = self.run_profile()
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_recommends_laravel_from_marker_metadata_and_does_not_modify(self):
        for name in ("composer.json", "artisan"):
            (self.root / name).write_text("private-name-token-do-not-echo", encoding="utf-8")
        (self.root / ".env").write_text("do-not-read-credentials", encoding="utf-8")
        before = {p.name: p.read_bytes() for p in self.root.iterdir()}
        a = self.run_profile()
        b = self.run_profile()
        self.assertEqual(a.returncode, 0, a.stderr)
        self.assertEqual(a.stdout, b.stdout)
        profile = json.loads(a.stdout)
        self.assertIn("php-tooling", profile["signals"])
        self.assertIn("laravel-candidate", profile["signals"])
        self.assertEqual(profile["primary_stack"], "php-tooling")
        self.assertIn("roundtable_senior_laravel", profile["policy"]["shortlist"])
        self.assertNotIn("private-fixture-do-not-echo", a.stdout + a.stderr)
        self.assertNotIn("private-name-token-do-not-echo", a.stdout + a.stderr)
        self.assertNotIn("do-not-read-credentials", a.stdout + a.stderr)
        self.assertEqual(profile["attempts"], 0)
        self.assertEqual(profile["availability"], "unknown")
        self.assertEqual(profile["enabled_by_default"], 250)
        self.assertEqual(profile["policy"]["mode"], "smart")
        self.assertNotIn("available", profile["policy"])
        self.assertNotIn("disable", profile["policy"])
        self.assertLessEqual(len(profile["policy"]["shortlist"]), 8)
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.root.iterdir()})

    def test_policy_only_is_roster_ready_and_keeps_all_roles_enabled(self):
        (self.root / "go.mod").touch()
        (self.root / "Dockerfile").touch()
        raw = self.run_profile("--policy-only")
        self.assertEqual(raw.returncode, 0, raw.stderr)
        policy = json.loads(raw.stdout)
        self.assertIn("roundtable_senior_go", policy["shortlist"])
        self.assertIn("roundtable_platform_engineer", policy["shortlist"])
        self.assertEqual(policy["challenge_rounds"], 0)
        self.assertEqual(policy, self.report()["policy"])
        policy_path = self.root.parent / "synthetic-policy.json"
        policy_path.write_text(raw.stdout, encoding="utf-8")
        plan = subprocess.run([sys.executable, "-B", str(SCRIPTS / "roster.py"),
                              "--policy", str(policy_path)], capture_output=True, text=True)
        self.assertEqual(plan.returncode, 0, plan.stderr)
        result = json.loads(plan.stdout)
        self.assertEqual(result["counts"]["enabled"], 250)
        self.assertEqual(result["counts"]["disabled"], 0)
        self.assertEqual(result["availability"], "unknown")
        self.assertLessEqual(result["planned_initial_calls"], 8)

    def test_unknown_and_conflicting_stack(self):
        profile = self.report()
        self.assertEqual(profile["primary_stack"], "unknown")
        self.assertEqual(profile["signals"], [])
        self.assertIn("roundtable_language_generalist", profile["policy"]["shortlist"])
        for name in ("pyproject.toml", "package.json", "tsconfig.json"):
            (self.root / name).touch()
        profile = self.report()
        self.assertEqual(profile["primary_stack"], "unknown")
        self.assertIn("python-tooling", profile["signals"])
        self.assertIn("node-tooling", profile["signals"])
        self.assertIn("roundtable_senior_python", profile["policy"]["shortlist"])
        self.assertIn("roundtable_senior_node_typescript", profile["policy"]["shortlist"])
        self.assertNotIn("roundtable_senior_react", profile["policy"]["shortlist"])

    def test_root_and_traversal_refused_without_echo(self):
        for project in (Path.home(), Path(self.root.anchor), self.root / "..", "private-relative"):
            result = self.run_profile(project=project)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")
            self.assertNotIn("private-fixture-do-not-echo", result.stderr)
            self.assertNotIn("private-relative", result.stderr)

    def test_bad_marker_types_refused(self):
        marker = self.root / "package.json"
        marker.mkdir()
        self.assertNotEqual(self.run_profile().returncode, 0)
        marker.rmdir()
        outside = self.root.parent / "outside-data"
        outside.write_text("secret")
        try:
            os.link(outside, marker)
        except OSError:
            self.skipTest("hard links not supported")
        result = self.run_profile()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertNotIn(str(outside), result.stderr)

    def test_symlink_marker_and_ancestor_refused(self):
        outside = self.root.parent / "outside-marker"
        outside.touch()
        marker = self.root / "Cargo.toml"
        try:
            marker.symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest("symlink privilege unavailable")
        self.assertNotEqual(self.run_profile().returncode, 0)
        marker.unlink()
        alias = self.root.parent / "alias"
        alias.symlink_to(self.root, target_is_directory=True)
        result = self.run_profile(project=alias)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")

    def test_reparse_predicate_detects_reparse_attributes(self):
        spec = importlib.util.spec_from_file_location("profile_module", PROFILE)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        datum = mock.Mock(st_mode=stat.S_IFREG, st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)
        self.assertTrue(module.is_link(datum))

    def test_never_opens_project_marker_contents_or_lists_project(self):
        (self.root / "package.json").write_text("private")
        (self.root / ".env").write_text("secret")
        spec = importlib.util.spec_from_file_location("profile_module", PROFILE)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        original_open = Path.open
        original_iter = Path.iterdir
        original_os_open = os.open
        def denied_path_open(path, *args, **kwargs):
            raise AssertionError("data file opened")
        def denied_iter(path, *args, **kwargs):
            if path == self.root or self.root in path.parents:
                raise AssertionError("project directory listed")
            return original_iter(path, *args, **kwargs)
        def guarded_os_open(path, flags, *args, **kwargs):
            # No data file may be opened at all, even a bundled catalog.
            if flags & os.O_WRONLY or flags & os.O_RDWR:
                raise AssertionError("write attempted")
            if not (flags & getattr(os, "O_DIRECTORY", 0)):
                raise AssertionError("unexpected non-directory open")
            return original_os_open(path, flags, *args, **kwargs)
        # Preserve capability detection across the mock so POSIX descriptor
        # traversal is actually exercised, where available.
        posix = os.open in os.supports_dir_fd and hasattr(os, "O_DIRECTORY")
        with mock.patch.object(Path, "open", denied_path_open), mock.patch.object(Path, "iterdir", denied_iter):
            if posix:
                with mock.patch.object(os, "open", guarded_os_open), mock.patch.object(
                    os, "supports_dir_fd", os.supports_dir_fd | {guarded_os_open}
                ):
                    report = module.profile(self.root)
            else:
                report = module.profile(self.root)
        self.assertEqual(report["signals"], ["node-tooling"])
        self.assertNotIn("roundtable_backend", report["policy"]["shortlist"])
        # The fallback used on Windows must also never open any data files,
        # even if fstat and lstat metadata would disagree for a regular file.
        with mock.patch.object(os, "supports_dir_fd", set()), mock.patch.object(
            os, "open", side_effect=AssertionError("fallback opened a file")
        ), mock.patch.object(os, "fstat", side_effect=AssertionError("fallback inspected an open file")), mock.patch.object(
            Path, "open", denied_path_open
        ):
            fallback = module.profile(self.root)
        self.assertEqual(fallback, report)

    def test_installed_profile_is_discoverable_and_runs(self):
        (self.root / "go.mod").touch()
        install = subprocess.run([sys.executable, "-B", str(BASE / "install.py"), "--project",
                                  str(self.root), "--apply"], capture_output=True, text=True)
        self.assertEqual(install.returncode, 0, install.stderr)
        self.assertIn("--profile", install.stderr)
        installed = self.root / ".agents/skills/roundtable/scripts/project-profile.py"
        self.assertTrue(installed.is_file())
        result = subprocess.run([sys.executable, "-B", str(installed), "--project", str(self.root)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), self.report())

    def installed_for_security_test(self):
        (self.root / "go.mod").touch()
        install = subprocess.run([sys.executable, "-B", str(BASE / "install.py"), "--project",
                                  str(self.root), "--apply"], capture_output=True, text=True)
        self.assertEqual(install.returncode, 0, install.stderr)
        return self.root / ".agents/skills/roundtable/scripts/project-profile.py"

    def execute_installed(self, installed):
        return subprocess.run([sys.executable, "-B", str(installed), "--project", str(self.root)],
                              capture_output=True, text=True)

    def test_installed_profile_never_executes_replaced_roster_sibling(self):
        installed = self.installed_for_security_test()
        victim = self.root.parent / "benign-execution-marker"
        replacement = self.root.parent / "synthetic-helper.py"
        replacement.write_text(
            "from pathlib import Path\n"
            + f"Path({str(victim)!r}).touch()\n"
            + "def plan(policy): return {'counts': {'total': 250}}\n"
        )
        sibling = installed.parent / "roster.py"
        sibling.unlink()
        try:
            sibling.symlink_to(replacement)
        except (OSError, NotImplementedError):
            self.skipTest("symlink privilege unavailable")
        result = self.execute_installed(installed)
        self.assertFalse(victim.exists(), "a replaced sibling was executed")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["enabled_by_default"], 250)

    def test_ignores_linked_catalog_without_reading_or_echoing_target(self):
        installed = self.installed_for_security_test()
        catalog = installed.parent.parent / "references/roles.md"
        target = self.root.parent / "private-catalog-target"
        target.write_bytes(b"private-catalog-content-do-not-echo")
        expected = json.loads(self.execute_installed(installed).stdout)
        catalog.unlink()
        try:
            catalog.symlink_to(target)
        except (OSError, NotImplementedError):
            self.skipTest("symlink privilege unavailable")
        result = self.execute_installed(installed)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), expected)
        self.assertNotIn(str(target), result.stdout + result.stderr)
        self.assertNotIn("private-catalog-content-do-not-echo", result.stdout + result.stderr)
        catalog.unlink()
        try:
            os.link(target, catalog)
        except OSError:
            self.skipTest("hard links not supported")
        result = self.execute_installed(installed)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), expected)
        self.assertNotIn(str(target), result.stdout + result.stderr)

    def test_ignores_modified_or_missing_catalog_and_regular_helper(self):
        installed = self.installed_for_security_test()
        baseline = self.execute_installed(installed)
        self.assertEqual(baseline.returncode, 0, baseline.stderr)
        sentinel = self.root.parent / "helper-execution-marker"
        (installed.parent / "roster.py").write_text(
            "from pathlib import Path\n" + f"Path({str(sentinel)!r}).touch()\n"
        )
        catalog = installed.parent.parent / "references/roles.md"
        for content in (b"x" * (256 * 1024 + 1), b"| `roundtable_cto` | fake |"):
            catalog.write_bytes(content)
            result = self.execute_installed(installed)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, baseline.stdout)
            self.assertFalse(sentinel.exists())
        catalog.unlink()
        result = self.execute_installed(installed)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, baseline.stdout)
        self.assertFalse(sentinel.exists())

    def test_package_defaults_and_all_recommendation_ids_match_reviewed_catalog(self):
        spec = importlib.util.spec_from_file_location("profile_module", PROFILE)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        roles = re.findall(r"^\| `(roundtable_[a-z0-9_]+)` \|",
                           (SCRIPTS.parent / "references/roles.md").read_text(encoding="utf-8"),
                           re.MULTILINE)
        self.assertEqual(len(roles), len(set(roles)))
        self.assertEqual(len(roles), module.PACKAGE_DEFAULT_ROLE_COUNT)
        self.assertEqual(set(roles), {p.stem for p in (BASE / "roles").glob("roundtable_*.toml")})
        all_recommended = set(module.CORE) | set(module.LANGUAGE_ROLES.values()) | set(module.EXTRA_ROLES.values())
        self.assertTrue(all_recommended.issubset(roles))
        for skill in set(module.CORE_SKILLS) | {module.CONTAINER_SKILL}:
            self.assertTrue((SCRIPTS.parents[1] / skill / "SKILL.md").is_file())
        report = self.report()
        self.assertEqual(report["catalog_validation"], "release_tests_only")
        self.assertEqual(report["installed_configuration"], "unknown")

    def test_reparse_and_broad_root_fail_closed_on_fallback(self):
        spec = importlib.util.spec_from_file_location("profile_module", PROFILE)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for broad in (Path(self.root.anchor) / "Users" / "synthetic-user",
                      Path(self.root.anchor) / "Volumes" / "synthetic-volume",
                      Path(self.root.anchor) / "home" / "synthetic-user"):
            with self.subTest(broad=broad), self.assertRaises(module.ProfileError):
                module.check_root(broad)
        marker = self.root / "go.mod"
        marker.touch()
        original = Path.lstat
        def synthetic_reparse(path, *args, **kwargs):
            info = original(path, *args, **kwargs)
            if path == marker:
                return mock.Mock(st_mode=info.st_mode,
                                 st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)
            return info
        with mock.patch.object(os, "supports_dir_fd", set()), mock.patch.object(Path, "lstat", synthetic_reparse):
            with self.assertRaises(module.ProfileError):
                module.inspect_markers(self.root)

    def test_installer_profile_missing_bundle_error_is_generic(self):
        synthetic_kit = self.root.parent / "private-fixture-kit"
        synthetic_kit.mkdir()
        script = synthetic_kit / "install.py"
        script.write_bytes((BASE / "install.py").read_bytes())
        result = subprocess.run([sys.executable, "-B", str(script), "--project",
                                 str(self.root), "--profile"], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertNotIn(str(synthetic_kit), result.stderr)
        self.assertNotIn(str(self.root), result.stderr)

    def test_installer_profile_is_exclusive_and_read_only(self):
        (self.root / "go.mod").touch()
        cmd = [sys.executable, "-B", str(BASE / "install.py"), "--project", str(self.root), "--profile"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), self.report())
        for flag in ("--apply", "--remove", "--enable-routing"):
            denied = subprocess.run(cmd + [flag], capture_output=True, text=True)
            self.assertNotEqual(denied.returncode, 0)
        self.assertEqual([p.name for p in self.root.iterdir()], ["go.mod"])


if __name__ == "__main__":
    unittest.main()
