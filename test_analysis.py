import unittest
from analysis import HERE, analyse, read, report, validate


class EnergyTests(unittest.TestCase):
    def setUp(self):
        self.rows = read(HERE / "ireland.csv")

    def test_duplicate_or_missing_year(self):
        self.rows[0]['year'] = 2016
        with self.assertRaises(ValueError):
            validate(self.rows)

    def test_reconciliation(self):
        self.rows[-1]["q4"] += 5
        with self.assertRaises(ValueError):
            validate(self.rows)

    def test_change_and_rounding(self):
        result = analyse(self.rows[::-1])
        self.assertIsNone(result[0]["yoy_pct"])
        self.assertEqual(result[-1]['dc_change'], 690)
        self.assertEqual(result[-1]['component_gap'], 1)
        self.assertEqual(result[-1]['quarter_gap'], -1)

    def test_report(self):
        html = report(analyse(self.rows))
        self.assertIn("76.6%", html)
        self.assertIn("1,261 GWh", html)
        self.assertNotIn("@", html)
