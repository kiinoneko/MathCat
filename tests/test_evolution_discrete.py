from fractions import Fraction
import unittest

from implementations.evolution.contract import prepare
from implementations.evolution.discrete import chain, iterate
from test_evolution_contract import example


def discrete():
    req = example()
    del req["scheme"]
    req.update(mode="discrete", time=dict(start=0, step=1, steps=4, unit="step"),
               rule=dict(kind="diagonal_map", rates=[.5, -1], offsets=[1, 0]))
    return req


def stochastic(p):
    req = discrete()
    del req["terrain"]
    req.update(mode="markov", initial="a",
               rule=dict(kind="chain", states=["a", "b"], transition=p, seed=42))
    return req


def walk(p):
    req = stochastic(p)
    return chain(req, prepare(req)[0])


class DiscreteTests(unittest.TestCase):
    def test_map(self):
        req = discrete()
        phase = prepare(req)[1][0]
        states, _, _ = iterate(req, phase, phase["initial"], 4)
        self.assertEqual(states[-1], [2+1/16, -1])
        self.assertEqual(states[1], [2.5, 1])

    def test_period(self):
        samples, info, _ = walk([[0, 1], [1, 0]])
        self.assertEqual(info["closed_classes"][0]["period"], 2)
        self.assertTrue(info["unique_stationary"])
        self.assertFalse(info["converges_for_all_initial"])
        self.assertEqual(samples[1]["distribution"], ["0", "1"])
        self.assertEqual(samples[2]["state"], "a")

    def test_absorption(self):
        samples, info, _ = walk([[.5, .5], [0, 1]])
        self.assertEqual(info["absorbing"], ["b"])
        self.assertEqual(samples[-1]["distribution"], ["1/16", "15/16"])
        info = walk([[1, 0], [0, 1]])[1]
        self.assertFalse(info["unique_stationary"])
        self.assertTrue(info["converges_for_all_initial"])

    def test_mass_and_seed(self):
        p = [[.3, .7], [.2, .8]]
        samples, info, _ = walk(p)
        self.assertEqual(samples, walk(p)[0])
        for row in info["transition"] + [s["distribution"] for s in samples]:
            self.assertEqual(sum(map(Fraction, row)), 1)

    def test_invalid(self):
        for p in [[[1]], [[1, 1], [1, 0]], [[-1, 2], [0, 1]]]:
            with self.assertRaises(ValueError):
                walk(p)
