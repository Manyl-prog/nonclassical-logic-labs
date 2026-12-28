import math
import unittest
from pathlib import Path

from fuzzy.engine import InputError, load_model, parse_incidents
from fuzzy.membership import Bell, Gaussian, MembershipError, Sigmoid
from fuzzy.ops import s_prob, t_prod


ROOT = Path(__file__).resolve().parents[1]


class MembershipTests(unittest.TestCase):
    def test_sigmoid_range_and_direction(self):
        rising = Sigmoid(a=0.12, c=75)
        falling = Sigmoid(a=-0.12, c=25)
        self.assertGreater(rising(90), rising(50))
        self.assertGreater(falling(10), falling(40))
        for x in (0, 25, 50, 75, 100):
            self.assertGreaterEqual(rising(x), 0)
            self.assertLessEqual(rising(x), 1)

    def test_gaussian_peak(self):
        g = Gaussian(c=50, sigma=18)
        self.assertAlmostEqual(g(50), 1.0)
        self.assertLess(g(20), g(50))

    def test_invalid_sigma(self):
        with self.assertRaises(MembershipError):
            Gaussian(c=50, sigma=0)

    def test_bell_center(self):
        bell = Bell(a=2, b=2, c=5)
        self.assertAlmostEqual(bell(5), 1.0)


class EngineTests(unittest.TestCase):
    def test_baseline_run(self):
        model = load_model(ROOT / "config" / "default.json")
        result = model.infer("INC-010", 100, 10, 1)
        self.assertGreater(result.priority_wa, 80)
        self.assertTrue(0 <= result.priority_rms <= 100)

    def test_invalid_impact(self):
        with self.assertRaises(InputError):
            parse_incidents({"incidents": [{"id": "X", "impact": 140, "urgency": 5}]})

    def test_missing_field(self):
        with self.assertRaises(InputError):
            parse_incidents({"incidents": [{"id": "X", "impact": 10}]})

    def test_prod_differs_from_min_on_partial_membership(self):
        self.assertNotEqual(t_prod(0.4, 0.7), min(0.4, 0.7))
        self.assertAlmostEqual(s_prob(0.4, 0.7), 0.4 + 0.7 - 0.28)


if __name__ == "__main__":
    unittest.main()
