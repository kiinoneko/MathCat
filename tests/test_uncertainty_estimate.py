import math
import unittest

from implementations.uncertainty.contract import validate
from implementations.uncertainty.estimate import estimate
from test_uncertainty_contract import study


def fit(*args, **kw):
    job = study(*args, **kw)
    return estimate(job["sample"], validate(job))


class Estimate(unittest.TestCase):
    def test_student(self):
        a = fit()
        self.assertEqual(a["point"], 2)
        self.assertAlmostEqual(a["standard_error"], 1/math.sqrt(3))
        self.assertAlmostEqual(a["confidence_interval"]["bounds"][1], 2+4.30265273/math.sqrt(3))
        self.assertAlmostEqual(a["planning"][-1]["standard_error"], a["standard_error"]/2)

    def test_endpoints(self):
        for x in ([0]*4, [1]*4):
            a = fit(x, model="bernoulli")
            l, r = a["confidence_interval"]["bounds"]
            self.assertAlmostEqual(r-l, 1-.025**.25)
            self.assertIsNotNone(a["precision_warning"])
            self.assertEqual(a["planning"][0]["standard_error"], .25)

    def test_one_binary(self):
        a = fit([1],model="bernoulli",confidence=.9)
        self.assertAlmostEqual(a["confidence_interval"]["bounds"][0], .05)

    def test_degenerate(self):
        for x in [[1], [2,2]]:
            with self.assertRaises(ValueError):
                fit(x)
        self.assertIsNone(fit([1],model="descriptive")["confidence_interval"])
        with self.assertRaises(ValueError):
            fit([0, 2], model="bernoulli")

    def test_outlier(self):
        a = fit([0,0,0,0,10,None],model="descriptive",missing="unknown")
        self.assertEqual(a["outlier_candidates"], ["r4"])
        self.assertEqual(a["point"], 2)
