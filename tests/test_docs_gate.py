"""Read-only documentation release checks and deliberate drift cases."""
import unittest
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("docs_gate", ROOT / "checks/docs_gate.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class DocsGateTests(unittest.TestCase):
    def test_checkout_is_consistent(self):
        self.assertEqual(gate.check(ROOT), [])

    def test_all_locales_stale_count_and_version(self):
        import re
        facts = gate.canonical_facts(ROOT)
        for path, patterns in gate.LOCALES.items():
            with self.subTest(locale=path):
                source = gate.normalize_digits((ROOT / path).read_text())
                self.assertEqual(gate.check_facts(path, source, facts), [])
                for pattern, actual in zip(patterns, facts[1:]):
                    match = re.search(pattern, source)
                    mutated = source[:match.start(1)] + str(actual + 1) + source[match.end(1):]
                    self.assertTrue(gate.check_facts(path, mutated, facts))
                match = gate.VERSION.search(source)
                self.assertTrue(gate.check_facts(path, source[:match.start()] + "999.999" + source[match.end():], facts))

    def test_shared_commands_cannot_disappear(self):
        path = Path("docs/guide.hi.md")
        source = (ROOT / path).read_text()
        self.assertEqual(gate.check_commands(path, source), [])
        self.assertTrue(gate.check_commands(path, source.replace("codex plugin marketplace add ", "codex plugin marketplace remove ", 1)))
        self.assertTrue(gate.check_commands(path, source.replace("--only roundtable_backend", "--only roundtable_cto", 1)))

    def test_links_are_local_bounded_and_checked_without_network(self):
        path = Path("docs/quickstart.md")
        self.assertEqual(gate.check_links(ROOT, path, "[external](https://example.invalid) [home](../README.md)\n```sh\n[not a link](fake.md)\n```"), [])
        self.assertTrue(gate.check_links(ROOT, path, "[missing](not-present.md)"))
        self.assertTrue(gate.check_links(ROOT, path, "[escape](../../README.md)"))
        self.assertTrue(gate.check_links(ROOT, path, "[encoded escape](%2e%2e/%2e%2e/README.md)"))
        self.assertTrue(gate.check_links(ROOT, path, '<img src="missing.png">'))

    def test_generator_mutation_detected(self):
        self.assertEqual(gate.compare_example("example.html", "<html>real</html>", "<html>real</html>"), [])
        self.assertTrue(gate.compare_example("example.html", "<html>stale</html>", "<html>real</html>"))
