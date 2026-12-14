import unittest
import numpy as np
from implementations.least_squares import least_squares


class Projection(unittest.TestCase):
    def test_svd(self):
        a, b = np.array([[1, 1], [1, 1], [0, 0]]), [2, 4, 1]
        d = least_squares(a.tolist(), b)
        self.assertEqual(d["rank"], 1)
        np.testing.assert_allclose(d["solution"], [1.5, 1.5])
        np.testing.assert_allclose((np.array(d["u"])*d["singular"]) @ d["vt"], a)
        np.testing.assert_allclose(a.T @ (np.array(d["projection"])-b), 0, atol=1e-12)

    def test_boundaries(self):
        self.assertEqual(least_squares([[0, 0]], [2])["solution"], [0, 0])
        for a in [[[True]], [[float("nan")]], [[1], [2]]]:
            with self.assertRaises(ValueError):
                least_squares(a, [1])
