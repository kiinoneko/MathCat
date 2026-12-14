import math
import unittest
from implementations.initial_value import initial_value


class InitialValue(unittest.TestCase):
    def test_convergence(self):
        def error(s, n):
            r = initial_value(s, [[1]], [0], [1], 1/n, n)
            return abs(r["states"][-1][0]-math.e)
        for s, ratio in [("euler", 2), ("rk4", 16)]:
            self.assertAlmostEqual(error(s, 40)/error(s, 80), ratio, delta=ratio*.05)

    def test_coupling(self):
        r = initial_value("rk4", [[0, 1], [0, 0]], [0, 2], [0, 0], .5, 2)
        self.assertEqual(r["states"][-1], [1, 2])
        with self.assertRaises(ValueError):
            initial_value("rk4", [[0]], [0], [1], 0, 2)
