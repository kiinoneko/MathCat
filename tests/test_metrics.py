import unittest
from implementations.metrics import metrics


class MetricTests(unittest.TestCase):
    def test_norms(self):
        for op, value in [("euclidean", "5"), ("manhattan", "7")]:
            self.assertEqual(metrics(op, x=[0, 0], y=[3, 4])["distance"], value)
        self.assertEqual(metrics("minkowski", x=[1]*8, y=[0]*8, p=3)["distance"], "2")
        self.assertEqual(metrics("euclidean", x=[1], y=[0], weights=[0]),
                         dict(distance="0", separates=False))

    def test_tables(self):
        self.assertTrue(metrics("axioms", table=[[0, 1], [1, 0]])["metric"])
        r = metrics("axioms", table=[[0, 0], [0, 0]])
        self.assertTrue(r["pseudometric"])
        self.assertFalse(r["metric"])
        for key, table in [("symmetric", [[0, 1], [2, 0]]), ("diagonal_zero", [[1]]),
                           ("nonnegative", [[0, -1], [-1, 0]]),
                           ("triangle", [[0, 1, 3], [1, 0, 1], [3, 1, 0]])]:
            result = metrics("axioms", table=table)
            self.assertFalse(result[key])
            self.assertFalse(result["pseudometric"])

    def test_invalid(self):
        for p in (True, 0, 0.5, 33):
            with self.assertRaises(ValueError):
                metrics("minkowski", x=[1], y=[0], p=p)
        with self.assertRaises(ValueError):
            metrics("manhattan", x=[1], y=[0], weights=[-1])
        with self.assertRaises(ValueError):
            metrics("axioms", table=[[0, 1]])
