import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "plugins/agent-roundtable/skills/load-readiness"
EXAMPLE = json.loads((SKILL / "example.json").read_text())


class LoadReadinessTests(unittest.TestCase):
    def run_checker(self, data, raw=False):
        result = subprocess.run(
            [sys.executable, str(SKILL / "scripts/check-review.py")],
            input=data if raw else json.dumps(data).encode(), capture_output=True,
        )
        self.assertEqual(result.stderr, b"")
        return result.returncode, result.stdout.decode().strip()

    def observed(self):
        data = copy.deepcopy(EXAMPLE)
        data["mode"] = "observed"
        for section in ("checks", "test_types"):
            for row in data[section].values():
                row["status"] = "observed"
                row["evidence"] = "Fictional measured evidence fixture only"
        data["observed"] = {
            "peak_concurrent_users": 100, "arrivals_per_second": 50,
            "requests_per_second": 100, "p95_ms": 180, "p99_ms": 300,
            "error_rate_percent": 0.5, "successful_throughput_rps": 99.5,
            "duration_seconds": 600, "sample_count": 60000,
        }
        return data

    def test_plan_is_not_measured(self):
        code, result = self.run_checker(EXAMPLE)
        self.assertEqual(code, 0)
        self.assertIn("not measured evidence", result)

    def test_observed_requires_measures_and_observed_statuses(self):
        data = self.observed()
        code, result = self.run_checker(data)
        self.assertEqual(code, 0)
        self.assertIn("not independent verification or capacity proof", result)
        del data["observed"]
        self.assertEqual(self.run_checker(data)[0], 2)
        data = self.observed()
        data["checks"]["baseline"]["status"] = "planned"
        self.assertEqual(self.run_checker(data)[0], 2)

    def test_hold_unsafe_environment_and_failed_threshold(self):
        data = copy.deepcopy(EXAMPLE)
        data["environment"] = "live"
        self.assertEqual(self.run_checker(data)[0], 10)
        data = self.observed()
        for key, value in (("p99_ms", 600), ("requests_per_second", 98), ("error_rate_percent", 2), ("successful_throughput_rps", 98)):
            draft = copy.deepcopy(data)
            draft["observed"][key] = value
            if key == "requests_per_second":
                draft["observed"]["successful_throughput_rps"] = 97
            self.assertEqual(self.run_checker(draft)[0], 10)
        data["checks"]["baseline"]["status"] = "hold"
        self.assertEqual(self.run_checker(data)[0], 10)

    def test_missing_and_invalid_shape(self):
        for key, value in (("peak_concurrent_users", True), ("target_arrivals_per_second", 0), ("total_users", 10)):
            data = copy.deepcopy(EXAMPLE)
            data["workload"][key] = value
            self.assertEqual(self.run_checker(data)[0], 2)
        data = copy.deepcopy(EXAMPLE)
        del data["checks"]["observability"]
        self.assertEqual(self.run_checker(data)[0], 2)

    def test_exemption_only_for_stress_soak(self):
        data = copy.deepcopy(EXAMPLE)
        data["test_types"]["stress"] = {"status": "not_applicable", "evidence": "Bounded scenario rationale."}
        self.assertEqual(self.run_checker(data)[0], 0)
        data["test_types"]["load"] = {"status": "not_applicable", "evidence": "Not accepted."}
        self.assertEqual(self.run_checker(data)[0], 2)

    def test_malformed_input_and_no_echo(self):
        for raw in (b'{"mode":"private-secret","mode":"plan"}', b'NaN', b' ' * 65537, b'\xff'):
            self.assertEqual(self.run_checker(raw, raw=True), (2, "INCOMPLETE"))
        data = copy.deepcopy(EXAMPLE)
        data["checks"]["baseline"]["evidence"] = "fictional-sensitive-marker"
        self.assertNotIn("fictional-sensitive-marker", self.run_checker(data)[1])
        data["unexpected"] = "fictional-sensitive-marker"
        self.assertEqual(self.run_checker(data), (2, "INCOMPLETE"))
