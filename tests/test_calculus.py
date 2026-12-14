import unittest
from implementations.calculus import calculus


class CalculusTests(unittest.TestCase):
    def test_shift(self):
        r = calculus([[1, 3]], [2], 2)
        self.assertEqual(r["taylor"], [["6", 2], ["12", 1], ["8", 0]])
        self.assertEqual(r["classification"], "nonstationary")
        self.assertEqual(r["gradient"], ["12"])

    def test_mixed(self):
        r = calculus([[1, 1, 1]], [0, 0], 2)
        self.assertEqual(r["hessian"], [["0", "1"], ["1", "0"]])
        self.assertEqual(r["classification"], "saddle")
        self.assertEqual(calculus([[1, 1, 1]], [2, 3], 1)["taylor"],
                         [["3", 1, 0], ["2", 0, 1], ["6", 0, 0]])

    def test_stationary(self):
        for c, k, label in [(1, 2, "minimum"), (-1, 2, "maximum"),
                            (1, 4, "inconclusive"), (0, 0, "inconclusive")]:
            self.assertEqual(calculus([[c, k]], [0], 0)["classification"], label)

    def test_invalid(self):
        for terms in ([], [[1, -1]], [[1, True]], [[1, 13]], [["x", 1]], [[1]]):
            with self.assertRaises(ValueError):
                calculus(terms, [1], 2)
        with self.assertRaises(ValueError):
            calculus([[1, 0]], [0], -1)

    def test_interpolate(self):
        self.assertEqual(calculus(op="interpolate", nodes=[-1, 0, 1], values=[1, 0, 1],
                                  target=.5)["value"], "1/4")
        with self.assertRaises(ValueError):
            calculus(op="interpolate", nodes=[1, 1], values=[1, 0], target=0)

    def test_newton(self):
        def solve(x, n):
            return calculus(op="newton", coefficients=[-2, 0, 1], initial=x,
                            tolerance=1e-12, iterations=n)
        self.assertAlmostEqual(solve(1, 10)["point"], 2**.5)
        self.assertEqual(solve(0, 10)["stop"], "zero_derivative")
        self.assertEqual(solve(1, 0)["stop"], "limit")
