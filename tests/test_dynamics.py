import unittest
from implementations.dynamics import dynamics


class Affine(unittest.TestCase):
    def test_equilibria(self):
        self.assertEqual(dynamics("continuous", -1, 2, 2, 1)["states"], ["2", "2"])
        self.assertEqual(dynamics("discrete", 1, 1, 0, 1)["equilibria"], "none")
        self.assertEqual(dynamics("continuous", 0, 0, 0, 1)["equilibria"], "all")
        self.assertEqual(dynamics("discrete", -1, 0, 1, 1)["stability"], "neutral")
        self.assertEqual(dynamics("continuous", .5, 0, 1, 1)["stability"], "unstable")
        with self.assertRaises(ValueError):
            dynamics("discrete", 1, 0, 1, -1)
