import unittest
from implementations.integral import integral


class Quadrature(unittest.TestCase):
    def test_order(self):
        r = integral("exp", 0, 1, 16)
        self.assertLess(r["error"], r["truncation_bound"])
        self.assertAlmostEqual(r["error"]/integral("exp", 0, 1, 32)["error"], 4, places=3)
        with self.assertRaises(ValueError):
            integral("sin", 1, 1, 10)
