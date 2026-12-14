import unittest
from implementations.constrained import constrained


class ConvexTests(unittest.TestCase):
    def test_stationarity(self):
        r = constrained([[2, 0], [0, 2]], [0, 0], [[1, 1]], [1])
        self.assertEqual(r, dict(point=["1/2", "1/2"], minimum="1/2", multipliers=["-1"],
                                 sensitivity=["1"]))
        with self.assertRaises(ValueError):
            constrained([[1]], [0], [[1], [1]], [1, 1])
        with self.assertRaises(ValueError):
            constrained([[-1]], [0], [[1]], [0])
