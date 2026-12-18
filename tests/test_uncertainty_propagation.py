from itertools import product
import unittest

from implementations.uncertainty.contract import validate
from implementations.uncertainty.estimate import estimate
from implementations.uncertainty.propagation import propagate
from test_uncertainty_contract import study


def example():
    obj = dict(name="length",unit="m",value=2,sd=1,source="simulated")
    law = dict(offset=1, coefficients=[dict(name="length",value=3,sd=2)],
               model_sd=4,reason="fixture")
    return dict(output_unit="s",assumption="independent_centered_errors",reason="test",
                inputs=[obj],baseline=law)


class Propagation(unittest.TestCase):
    def test_complete_enumeration(self):
        cfg = example()
        validate(dict(schema_version="0.1.0",purpose="test",propagation=cfg))
        r = propagate(cfg)["baseline"]
        y = [1+(3+a)*(2+x)+e for a,x,e in product([-2,2],[-1,1],[-4,4])]
        self.assertEqual(r["point"],sum(y)/8)
        self.assertEqual(r["variance"],sum((v-7)**2 for v in y)/8)
        self.assertEqual(r["linearized_variance"],41)
        self.assertEqual(r["variance"],45)
        self.assertEqual(r["terms"][0]["slope_derivative"],2)

    def test_unknown(self):
        cfg = example()
        cfg["inputs"][0]["sd"] = None
        r = propagate(cfg)["baseline"]
        self.assertIsNone(r["output_sd"])
        self.assertEqual(r["known_variance_subtotal"],32)
        cfg["baseline"]["model_sd"] = None
        self.assertIsNone(propagate(cfg)["baseline"]["variance"])

    def test_alternative(self):
        cfg = example()
        cfg["alternative"] = dict(cfg["baseline"],offset=-1)
        self.assertEqual(propagate(cfg)["point_shift"],-2)

    def test_sample(self):
        cfg, j = example(), study()
        cfg["inputs"][0].update(value="sample_mean",sd="standard_error")
        s = estimate(j["sample"],validate(j))
        r = propagate(cfg,s,"m")["baseline"]
        self.assertAlmostEqual(r["known_contributions"]["sampling"],3)
        with self.assertRaises(ValueError):
            propagate(cfg,s,"cm")

    def test_invalid(self):
        cfg = example()
        cfg["baseline"]["coefficients"][0]["name"]="other"
        with self.assertRaises(ValueError):
            propagate(cfg)
