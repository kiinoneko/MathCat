import math
import unittest

from implementations.evolution.contract import prepare
from implementations.evolution.stability import diagnose
from test_evolution_contract import example
from test_evolution_discrete import discrete


def inspect(req):
    return diagnose(req, prepare(req)[1][0], req["time"]["steps"])


class StabilityTests(unittest.TestCase):
    def test_flow_sensitivity(self):
        req = example()
        report = inspect(req)
        self.assertEqual(report["equilibrium"]["particular"], ["1", "2"])
        self.assertEqual(report["stability"], "asymptotic")
        self.assertAlmostEqual(report["sensitivity"]["initial"][0][0], math.exp(-2))
        self.assertAlmostEqual(report["sensitivity"]["additive"][0][0], (1-math.exp(-2))/2)
        req["scheme"] = "euler"
        req["time"]["step"] = 1
        self.assertGreater(inspect(req)["integrator_radius"], 1)

    def test_saddle(self):
        req = example()
        req["rule"] = dict(kind="affine", per="s", a=[[0, 2], [2, 0]], b=[0, 0])
        report = inspect(req)
        self.assertTrue(report["saddle"])
        self.assertEqual(report["stability"], "unstable")

    def test_inconclusive(self):
        req = example()
        for a in [[[0, -1], [1, 0]], [[-1, 1], [0, -1]], [[0, 0], [0, -2]]]:
            req["rule"] = dict(kind="affine", per="s", a=a, b=[0, 0])
            self.assertEqual(inspect(req)["stability"], "undetermined")

    def test_map(self):
        req = discrete()
        self.assertEqual(inspect(req)["stability"], "undetermined")
        req["rule"]["rates"] = [-.5, .5]
        report = inspect(req)
        self.assertEqual(report["stability"], "asymptotic")
        self.assertEqual(report["equilibrium"]["particular"], ["2/3", "0"])
        self.assertEqual(report["sensitivity"]["additive"][1][1], 1.875)
        req["rule"]["rates"] = [1, 1]
        self.assertEqual(inspect(req)["stability"], "no_equilibrium")
        req["rule"]["offsets"] = [0, 0]
        self.assertEqual(inspect(req)["equilibrium"]["status"], "infinite")
