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
