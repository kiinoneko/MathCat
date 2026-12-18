import unittest

from implementations.network.contract import validate
from implementations.network.structure import structure
from test_network_contract import series


class Structure(unittest.TestCase):
    def test_directed(self):
        s = structure(validate(series(pairs=["ab", "ba", "bc"], directed=True))[0])
        self.assertEqual(s["strong"], [["a", "b"], ["c"], ["d"]])
        self.assertEqual(s["weak"], [["a", "b", "c"], ["d"]])
        self.assertEqual(s["reachable"][2], [False, False, True, False])
        self.assertEqual(s["density_bounds"], ["1/4"]*2)
        self.assertEqual(s["hops"]["a"]["paths"]["c"], ["a", "b", "c"])

    def test_weights(self):
        job = series("abc", ["ab", "bc", "ac"])
        job["frames"][0]["edges"][-1].update(cost=5, strength=100)
        s = structure(validate(job)[0])
        self.assertEqual(s["cost"]["c"]["paths"]["a"], ["c", "b", "a"])
        self.assertEqual(s["hops"]["c"]["distances"]["a"], "1")
        self.assertEqual(s["density_bounds"], ["1", "1"])

    def test_unknown(self):
        job = series(coverage="partial")
        job["frames"][0]["edges"][0]["cost"] = None
        s = structure(validate(job)[0])
        self.assertIsNone(s["cost"])
        self.assertEqual(s["density_bounds"], ["1/3", "1"])
        self.assertEqual(s["reachable"][0], [True, True, True, None])
        self.assertEqual(s["adjacency"][0], ["excluded", "present", "unknown", "unknown"])

    def test_singleton(self):
        s = structure(validate(series("a", []))[0])
        self.assertIsNone(s["density_bounds"])
        self.assertEqual(s["reachable"], [[True]])
