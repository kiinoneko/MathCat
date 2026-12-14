import unittest
from implementations.networks import networks
from implementations.core import dijkstra


class NetworksTests(unittest.TestCase):
    g = {"a": {"b": 0, "c": 1}, "b": {"d": -2}, "c": {}, "d": {"a": 3}}

    def test_walks(self):
        for op, order in [("bfs", "abcd"), ("dfs", "abdc")]:
            self.assertEqual(networks(op, self.g, source="a")["order"], list(order))
        self.assertEqual(networks("adjacency", self.g)["matrix"][0], [None, "0", "1", None])
        self.assertEqual(networks("connected", self.g), dict(weak=True, strong=False))
        self.assertTrue(networks("connected", {"a": {}})["strong"])
        self.assertFalse(networks("connected", {"a": {}, "b": {}})["weak"])

    def test_paths(self):
        for g in (self.g, {"a": {"b": 0.5}, "b": {"a": 0}}):
            distances = networks("floyd_warshall", g)["distances"]
            for u in g:
                self.assertEqual(networks("bellman_ford", g, source=u)["distances"], distances[u])
                if g != self.g:
                    self.assertEqual(distances[u], dijkstra(g, u)["distances"])
        self.assertEqual(networks("bellman_ford", self.g, source="a")["distances"]["d"], "-2")

    def test_cycles(self):
        g = {"a": {}, "b": {"b": -1}}
        self.assertIsNone(networks("bellman_ford", g, source="a")["distances"]["b"])
        for graph in (g, {"a": {"b": -2}, "b": {"a": 1}}):
            with self.assertRaises(ValueError):
                networks("bellman_ford", graph, source="b")
            with self.assertRaises(ValueError):
                networks("floyd_warshall", graph)

    def test_invalid(self):
        for g in ({}, {"a": {"b": 1}}, {"a": {"a": True}}, {"a": []}):
            with self.assertRaises(ValueError):
                networks("adjacency", g)
