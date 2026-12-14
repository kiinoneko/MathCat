import math
import unittest
from implementations.distribution import distribution


class Laws(unittest.TestCase):
    def test_mass(self):
        self.assertAlmostEqual(distribution("binomial", 2, n=4, p=.5)["mass"], 6/16)
        self.assertAlmostEqual(distribution("poisson", 0, rate=2)["mass"], math.exp(-2))
        self.assertEqual(distribution("poisson", 0, rate=0)["mass"], 1)

    def test_density(self):
        self.assertEqual(distribution("normal", 1, mean=1, sd=2)["cdf"], .5)
        self.assertAlmostEqual(distribution("exponential", math.log(2), rate=1)["cdf"], .5)
        for args in [dict(model="normal", mean=0, sd=0), dict(model="poisson", rate=-1),
                     dict(model="binomial", n=True, p=0)]:
            with self.assertRaises(ValueError):
                distribution(x=0, **args)
