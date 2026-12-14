import unittest
from implementations.centrality import centrality


class GraphMeasures(unittest.TestCase):
    path = {"a": {"b": 1}, "b": {"a": 1, "c": 1}, "c": {"b": 1}}

    def test_local(self):
        r = centrality(self.path)
        self.assertEqual(r["density"], "2/3")
        self.assertEqual(r["centrality"]["a"], "1/2")
        self.assertEqual(r["clustering"]["b"], "0")
        g = {u: {v: 1 for v in "abc" if v != u} for u in "abc"}
        self.assertEqual(centrality(g)["clustering"]["a"], "1")
        with self.assertRaises(ValueError):
            centrality({"a": {"b": 1}, "b": {}})

    def test_paths(self):
        r = centrality(self.path, op="paths")
        self.assertEqual(r["betweenness"], dict(a="0", b="1", c="0"))
        self.assertEqual(r["closeness"]["a"], "2/3")
        g = {u: {v: 1 for v in "abcd" if (ord(u)-ord(v)) % 2} for u in "abcd"}
        self.assertEqual(centrality(g, op="paths")["betweenness"]["a"], "1/6")
        self.assertEqual(centrality(dict(g, e={}), op="paths")["closeness"]["e"], "0")

    def test_spectral(self):
        r = centrality(self.path, op="spectral")
        self.assertAlmostEqual(r["eigenvector"]["b"], 2**-.5)
        self.assertAlmostEqual(sum(r["pagerank"].values()), 1)
        self.assertAlmostEqual(r["pagerank"]["b"], .05+.85*(1-r["pagerank"]["b"]))
        r = centrality({"a": {}, "b": {}}, op="spectral")
        self.assertIsNone(r["eigenvector"])
        self.assertAlmostEqual(r["pagerank"]["a"], .5)
