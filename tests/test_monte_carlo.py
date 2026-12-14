import unittest
from implementations.monte_carlo import monte_carlo


class MonteCarlo(unittest.TestCase):
    def test_bound(self):
        d = monte_carlo(.5, 10000, 7, .05)
        self.assertEqual(d, monte_carlo(.5, 10000, 7, .05))
        self.assertAlmostEqual(d["bound"], .01)
        self.assertLess(abs(d["estimate"]-.5), .03)
        self.assertEqual(monte_carlo(1, 10, 0, .1)["hits"], 10)
        with self.assertRaises(ValueError):
            monte_carlo(.5, 0, 1, .1)
