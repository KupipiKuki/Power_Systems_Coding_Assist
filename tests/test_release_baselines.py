"""Regression checks for malformed fixture metadata and ambiguous output."""

from pathlib import Path
import sys
import unittest

TOOLS = Path(__file__).resolve().parents[1] / "power_systems_library" / "tools"
sys.path.insert(0, str(TOOLS))
from run_fixtures import check_measurements


class BaselineTests(unittest.TestCase):
    def setUp(self):
        self.fixture = {
            "patterns": [r"^voltage=(?P<voltage>[\d.]+)$"],
            "expected": {"voltage": {"value": 1.0, "abs_tol": 0.01}},
        }

    def test_matches_one_measurement(self):
        self.assertEqual(check_measurements(self.fixture, "voltage=1.005\n"), {"voltage": 1.005})

    def test_rejects_duplicate_output_lines(self):
        with self.assertRaisesRegex(ValueError, "found 2"):
            check_measurements(self.fixture, "voltage=1.0\nvoltage=0.9\n")

    def test_rejects_duplicate_measurement_names(self):
        self.fixture["patterns"].append(r"^alternate=(?P<voltage>[\d.]+)$")
        with self.assertRaisesRegex(ValueError, "unique named capture"):
            check_measurements(self.fixture, "voltage=0.9\nalternate=1.0\n")
