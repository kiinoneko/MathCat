import unittest
from math import sqrt

from implementations.network.contract import validate
from implementations.network.measures import measures
from test_network_contract import series


class Measures(unittest.TestCase):
    def test_star(self):
        c = measures(validate(series(pairs=["ab", "ac", "ad"]))[0])
        self.assertEqual(c["hops"], c["cost"])
        self.assertEqual(c["out_degree"]["a"], "1")
        self.assertEqual(c["hops"]["betweenness"]["a"], "1")
        self.assertEqual(c["hops"]["closeness"]["b"], "3/5")
        self.assertAlmostEqual(c["eigenvector"]["a"], 1/sqrt(2))
        for v in "bcd":
            self.assertAlmostEqual(c["eigenvector"][v], 1/sqrt(6))

    def test_directed_diamond(self):
        job = series(pairs=["ab", "ac", "bd", "cd"], directed=True)
        job["frames"][0]["edges"][0]["cost"] = 3
        c = measures(validate(job)[0])
        self.assertEqual(c["out_degree"]["a"], "2/3")
        self.assertEqual(c["in_degree"]["a"], "0")
        for v in "bc":
            self.assertEqual(c["hops"]["betweenness"][v], "1/12")
        self.assertEqual(c["cost"]["betweenness"]["c"], "1/6")
        self.assertEqual(c["cost"]["closeness"]["a"], "1/2")
        self.assertIsNone(c["eigenvector"])

    def test_incoming_orientation(self):
        c = measures(validate(series("abc", ["ab", "bc", "ca", "ac"], True))[0])
        v = c["eigenvector"]
        self.assertGreater(v["c"], v["a"])
        self.assertGreater(v["a"], v["b"])

    def test_disconnected(self):
        c = measures(validate(series())[0])
        self.assertEqual(c["hops"]["closeness"]["b"], "2/3")
        self.assertEqual(c["hops"]["closeness"]["d"], "0")
        self.assertIsNone(c["eigenvector"])
        self.assertIsNone(measures(validate(series("a", []))[0])["hops"])

    def test_cycle_ties(self):
        c = measures(validate(series(pairs=["ab","bc","cd","da"]))[0])
        self.assertEqual(set(c["cost"]["betweenness"].values()), {"1/6"})
        self.assertEqual(c["cost"], c["hops"])
