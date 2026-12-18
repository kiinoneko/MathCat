import math
import unittest

from implementations.terrain.fields import affine_exp, polynomial_check, quadratic_parts, stationary
from implementations.optimization import quadratic


class FieldTests(unittest.TestCase):
    def test_extrema(self):
        for sign, expected in ((1, "minimum"), (-1, "maximum")):
            result = stationary([[2*sign, sign], [sign, 2*sign]], [0, 3*sign])
            self.assertEqual(result["particular"], ["1", "-2"])
            self.assertTrue(result["strict"])
            self.assertEqual(result["classification"], expected)
        self.assertEqual(stationary([[0, 2], [2, 0]], [0, 0])["classification"], "saddle")

    def test_singular(self):
        r = stationary([[-2, 0], [0, 0]], [4, 0])
        self.assertEqual(r["classification"], "maximum")
        self.assertFalse(r["strict"])
        self.assertEqual(r["kernel"], [["0", "1"]])
        self.assertEqual(stationary([[0]], [0])["classification"], "constant")
        self.assertEqual(stationary([[0]], [1])["classification"], "none")

    def test_central_differences(self):
        q, c, point = [[4, 1], [1, 2]], [-1, 2], [2, 3]
        values = polynomial_check(q, c, point)
        other = quadratic(q, c, point)
        self.assertEqual(values["gradient"], other["gradient"])
        self.assertEqual(values["value"], other["value"])

        def f(i, j):
            x, y = point[0] + i, point[1] + j
            return 2*x*x + x*y + y*y - x + 2*y

        h = 1e-3
        for k, (i, j) in enumerate(((h, 0), (0, h))):
            self.assertAlmostEqual((f(i, j)-f(-i, -j))/(2*h), float(values["gradient"][k]), delta=1e-9)
            self.assertAlmostEqual((f(i, j)-2*f(0, 0)+f(-i, -j))/h**2, q[k][k], delta=1e-7)
        mixed = (f(h, h)-f(-h, h)-f(h, -h)+f(-h, -h))/(4*h*h)
        self.assertAlmostEqual(mixed, q[0][1], delta=1e-7)
        self.assertEqual(values["hessian"], [["4", "1"], ["1", "2"]])

    def test_invalid_field(self):
        with self.assertRaises(ValueError):
            quadratic_parts({"kind": "diagonal"}, [1, 0])
        with self.assertRaises(ValueError):
            quadratic_parts({"kind": "quadratic", "q": [[1, 2], [3, 4]], "c": [0, 0], "offset": 1}, [1, 1])
        with self.assertRaises(ValueError):
            polynomial_check([[1]], [1], [1, 2])

    def test_exponential(self):
        r = affine_exp([1, -2], 0, [3, 1])
        self.assertEqual(r["gradient"], [math.e, -2*math.e])
        self.assertEqual(r["hessian"][1][1], 4*math.e)
        for a, x in (([1], [51]), ([0], [2]), ([1], [1, 2])):
            with self.assertRaises(ValueError):
                affine_exp(a, 0, x)
