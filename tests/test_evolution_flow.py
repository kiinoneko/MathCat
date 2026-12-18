import math
import unittest

from implementations.evolution.contract import prepare
from implementations.evolution.flow import field, integrate, potential
from test_evolution_contract import example


def solve(req):
    phase = prepare(req)[1][0]
    return integrate(req, phase, phase["initial"], req["time"]["steps"])


class FlowTests(unittest.TestCase):
    def test_gradient(self):
        req = example()
        phase = prepare(req)[1][0]
        z = phase["initial"]
        self.assertEqual(potential(phase, z), (22, [4, -12]))
        self.assertEqual(field(phase, z)["vector"], [-4, 12])
        self.assertIsNone(field(phase, [1, 2])["direction"])
        states, errors, trace = solve(req)
        self.assertEqual(trace["status"], "ok")
        exact = [1+2*math.exp(-2), 2-3*math.exp(-4)]
        coarse = math.dist(states[-1], exact)
        self.assertLess(coarse, .005)
        req["time"].update(step=.125, steps=8)
        fine = solve(req)[0][-1]
        self.assertLess(math.dist(fine, exact), coarse/10)
        self.assertEqual(errors[-1], math.dist(states[-1], fine))

    def test_euler_and_initial(self):
        req = example()
        req["scheme"] = "euler"
        self.assertEqual(solve(req)[0][-1], [1.125, 2])
        req["terrain"]["space"]["points"][0]["values"] = [5, 2]
        self.assertEqual(solve(req)[0][-1], [1.25, 2])

    def test_general_field(self):
        req = example()
        req["rule"] = dict(per="s", kind="affine", a=[[0, -1], [1, 0]], b=[0, 0])
        z = solve(req)[0][-1]
        self.assertAlmostEqual(z[0], 3*math.cos(1)+math.sin(1), places=4)
