import unittest
from implementations.optimization import optimization


class OptimizationTests(unittest.TestCase):
    def test_lp(self):
        r = optimization("lp", c=[-1, -1], a=[[2, 1], [1, 2]], b=[1, 1],
                         lower=[0, 0], upper=[1, 1])
        self.assertEqual(r, dict(feasible=True, minimum="-2/3", point=["1/3", "1/3"]))
        self.assertEqual(optimization("lp", c=[1], a=[], b=[], lower=[-2], upper=[-2])["minimum"], "-2")
        self.assertFalse(optimization("lp", c=[1], a=[[1]], b=[-1],
                                      lower=[0], upper=[2])["feasible"])

    def test_convexity(self):
        for a, expected in [(1, True), (2, False)]:
            r = optimization("quadratic", q=[[1, a], [a, 1]], c=[0, 0], x=[1, 1])
            self.assertEqual(r, dict(value=str(1+a), gradient=[str(1+a)]*2, convex=expected))

    def test_descent(self):
        args = dict(q=[[2]], c=[-2], x=[3], iterations=3)
        self.assertEqual(optimization("descent", step=0.5, **args)["stop"], "stationary")
        r = optimization("descent", step=0.25, **args)
        self.assertEqual(r["point"], ["5/4"])
        self.assertEqual(r["stop"], "limit")

    def test_invalid(self):
        for q, step in [([[0]], 1), ([[2]], 1), ([[2]], 0)]:
            with self.assertRaises(ValueError):
                optimization("descent", q=q, c=[0], x=[1], step=step, iterations=1)
        with self.assertRaises(ValueError):
            optimization("lp", c=[1], a=[], b=[], lower=[2], upper=[1])

    def test_program(self):
        def run(mask):
            return optimization("program", c=[-1, -1], a=[[1, 0], [0, 1]],
                                b=[1.5, 1.5], integer=mask)
        for mask, minimum in [([0, 0], -3), ([1, 0], -2.5), ([1, 1], -2)]:
            self.assertAlmostEqual(run(mask)["minimum"], minimum)
        self.assertEqual(run([0, 0])["marginal"], [-1, -1])
        for rows, status in [([[1]], "unbounded"), ([[1], [-1]], "infeasible")]:
            r = optimization("program", c=[1], a=rows, b=[-1]*len(rows), integer=[0])
            self.assertEqual(r["status"], status)
        with self.assertRaises(ValueError):
            run([0, 2])

    def test_projected(self):
        args = dict(q=[[2]], c=[-4], lower=[0], upper=[1], x=[0])
        self.assertEqual(optimization("projected", **args, iterations=0)["stop"], "limit")
        r = optimization("projected", **args, iterations=3)
        self.assertEqual((r["stop"], r["point"], r["gradient"]), ("optimal", ["1"], ["-2"]))

    def test_pareto(self):
        r = optimization("pareto", costs=[[0, 3], [2, 2], [3, 0], [3, 1], [0, 3]], weights=[1, 1])
        self.assertEqual(r["efficient"], [0, 1, 2, 4])
        self.assertEqual(r["selected"], [0, 2, 4])
        with self.assertRaises(ValueError):
            optimization("pareto", costs=[[1]], weights=[0])
