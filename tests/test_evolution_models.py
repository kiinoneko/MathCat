"""Independent checks of the five versioned, synthetic requests."""
from fractions import Fraction
from math import dist, exp
import unittest

from implementations.evolution.output import simulate
from implementations.registry import ROOT, read


def model(name):
    req = read(ROOT / f"models/dynamic/{name}.json")
    result = simulate(req)
    assert len(result["samples"]) == req["time"]["steps"]+1
    return result["samples"], [s["diagnostic"] for s in result["segments"]]


class ReferenceTests(unittest.TestCase):
    def test_stable(self):
        samples, (diag,) = model("stable")
        self.assertEqual(diag["stability"], "asymptotic")
        for s in samples:
            t = s["time"]
            self.assertLess(dist(s["z"], [1+2*exp(-2*t), 2-3*exp(-4*t)]), .001)
            self.assertEqual(s["raw"], s["z"])
        self.assertTrue(all(s["motion_delta"] < 0 for s in samples[1:]))

    def test_map(self):
        samples, (diag,) = model("map")
        self.assertEqual(diag["stability"], "undetermined")
        for k, s in enumerate(samples):
            self.assertEqual(s["z"], [2+2**(-k), -(-1)**k])

    def test_saddle(self):
        samples, (diag,) = model("saddle")
        self.assertTrue(diag["saddle"])
        self.assertEqual(diag["equilibrium"]["particular"], ["0", "0"])
        for s in samples:
            x = exp(2*s["time"])
            self.assertLess(dist(s["z"], [x, -x]), .00056)

    def test_chain(self):
        samples, _ = model("chain")
        for k, s in enumerate(samples):
            p = Fraction(2, 3) + Fraction(1, 3*4**k)
            self.assertEqual(s["distribution"], [str(p), str(1-p)])
        self.assertEqual("".join(s["state"] for s in samples), "ababbabbb")

    def test_switch(self):
        samples, (first, second) = model("switch")
        self.assertEqual(first["stability"], "no_equilibrium")
        self.assertEqual(second["equilibrium"]["particular"], ["2", "2"])
        self.assertEqual(samples[2]["terrain_delta"], 5)
        self.assertEqual(samples[2]["before_change"]["violations"], ["cap"])
        self.assertFalse(samples[-1]["sampled_path_feasible"])
        for s in samples:
            t = s["time"]
            exact = ([3+t, -1] if t <= .5 else
                     [2+1.5*exp(-2*(t-.5)), 2-3*exp(-4*(t-.5))])
            self.assertLess(dist(s["z"], exact), .022)
