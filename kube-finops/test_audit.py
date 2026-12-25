import json
import unittest
from pathlib import Path
from audit import audit


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name("demo.json").read_text())
        self.samples = self.data["p95"]["data"]["result"]

    def test_demo(self):
        report = audit(self.data)
        self.assertEqual(report["candidate_cpu_m"], 740)
        self.assertEqual([r["status"] for r in report["containers"]],
                         ["review", "keep", "missing_or_stale", "check_capacity"])

    def test_stale(self):
        self.samples[0]["value"][0] -= 60
        self.assertEqual(audit(self.data)["candidate_cpu_m"], 0)

    def test_namespace_isolation(self):
        self.samples[0]["metric"]["namespace"] = "other"
        self.assertEqual(audit(self.data)["usage_without_request"], 1)
        self.assertEqual(audit(self.data)["candidate_cpu_m"], 0)

    def test_floor(self):
        self.samples[0]["value"][1] = "0"
        self.assertEqual(audit(self.data)["candidate_cpu_m"], 950)

    def test_duplicate(self):
        self.samples.append(self.samples[0])
        with self.assertRaises(ValueError):
            audit(self.data)

    def test_invalid(self):
        for value in ("NaN", "Inf", "-1"):
            self.samples[0]["value"][1] = value
            with self.assertRaises(ValueError):
                audit(self.data)
