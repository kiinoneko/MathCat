import math
import unittest

from implementations.uncertainty.contract import validate
from implementations.uncertainty.estimate import estimate
from implementations.uncertainty.randomness import posterior, resample, simulate
from test_uncertainty_contract import study


def simulation(**kw):
    cfg = dict(law="normal",parameters={"mean":2,"sd":1},cutoff=2,unit="m",
               draws=10000,seed=19,epsilon=.05,source="test") | kw
    validate(dict(schema_version="0.1.0",purpose="fixture",simulation=cfg))
    return simulate(cfg)


class Probability(unittest.TestCase):
    def test_laws(self):
        for model, params, x, expected in [
                ("binomial", dict(n=2,p=.5),1,.75),("normal",dict(mean=1,sd=2),1,.5),
                ("poisson",dict(rate=2),0,math.exp(-2)),("exponential",dict(rate=1),1,1-math.exp(-1))]:
            a = simulation(law=model,parameters=params,cutoff=x)
            self.assertAlmostEqual(a["analytic"]["cdf"], expected)

    def test_mc(self):
        a = simulation()
        self.assertEqual(a,simulation())
        self.assertNotEqual(a["hits"],simulation(seed=3)["hits"])
        self.assertAlmostEqual(a["bound"],.01)
        self.assertLess(a["absolute_error"],.03)

    def test_beta(self):
        j = study([1],model="bernoulli",prior=dict(alpha=1,beta=1,reason="uniform"))
        s = j["sample"]
        p = posterior(s,estimate(s,validate(j)))
        self.assertEqual(p["mean"],2/3)
        self.assertAlmostEqual(p["credible_interval"]["bounds"][0],math.sqrt(.025))

    def test_bootstrap(self):
        j = study([0,1],model="bernoulli",bootstrap=dict(draws=10000,seed=8))
        a = resample(j["sample"],validate(j))
        self.assertEqual(a,resample(j["sample"],validate(j)))
        self.assertAlmostEqual(a["bootstrap_se"], math.sqrt(.125),delta=.01)
        self.assertEqual(a["bounds"],[0,1])

    def test_reject(self):
        for x, level in [([1,1],.95),([1,2],.9999)]:
            j = study(x,confidence=level,bootstrap=dict(draws=500,seed=0))
            with self.assertRaises(ValueError):
                resample(j["sample"],validate(j))
        with self.assertRaises(ValueError):
            simulation(parameters=dict(mean=1,sd=0))
        with self.assertRaises(ValueError):
            posterior(study()["sample"],{})
