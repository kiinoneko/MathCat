import unittest

from implementations.uncertainty.contract import validate
from implementations.uncertainty.estimate import estimate
from implementations.uncertainty.testing import compare, holm
from test_uncertainty_contract import study


def family(targets, **args):
    job = study(tests=[dict(null=x,reason="given",threshold=10) for x in targets],**args)
    spec, data = job["sample"], validate(job)
    return compare(spec, data, estimate(spec,data))["results"]


class Testing(unittest.TestCase):
    def test_holm(self):
        for p, expected in zip(holm([.02,.01,.018,.9]), [.054,.04,.054,.9], strict=True):
            self.assertAlmostEqual(p, expected)
        self.assertEqual(holm([.8,.7]), [1,1])
        self.assertEqual(holm([.03,.03]), [.06,.06])

    def test_d(self):
        r = family([0,2])
        self.assertEqual(r[0]["cohen_d"],2)
        self.assertEqual(r[1]["p"],1)
        self.assertEqual(r[0]["holm_p"],2*r[0]["p"])

    def test_importance(self):
        x = family([0],values=[1,1.01,1.02])[0]
        self.assertTrue(x["reject"])
        self.assertFalse(x["point_reaches_threshold"])

    def test_exact(self):
        x = family([.5],values=[1]*5,model="bernoulli")[0]
        self.assertAlmostEqual(x["p"],1/16)
        self.assertFalse(x["reject"])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            family([2],values=[0,1],model="bernoulli")
        with self.assertRaises(ValueError):
            family([0,0])
        with self.assertRaises(ValueError):
            family([1],model="descriptive")
