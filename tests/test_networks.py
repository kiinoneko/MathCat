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

    def test_routes(self):
        g = {"a": {"b": 1, "d": 2}, "b": {"c": -3}, "c": {"b": 1, "e": 0},
             "d": {"f": -1}, "e": {}, "f": {}, "z": {"z": -1}}
        r = networks("routes", g, source="a")
        self.assertEqual(r["unbounded"], ["b", "c", "e"])
        self.assertEqual(r["paths"]["f"], ["a", "d", "f"])
        self.assertIsNone(r["distances"]["z"])
        self.assertEqual(networks("routes", self.g, source="a")["distances"],
                         networks("bellman_ford", self.g, source="a")["distances"])
        self.assertEqual(networks("routes", {"a": {"a": -1}}, source="a")["paths"], {})

    def test_tree(self):
        g = {"a": {"b": 2, "c": 0}, "b": {"a": 2, "c": -1}, "c": {"a": 0, "b": -1}}
        self.assertEqual(networks("tree", g)["weight"], "-1")
        with self.assertRaises(ValueError):
            networks("tree", dict(g, d={}))

    def test_flow(self):
        g = {"a": {"b": 2, "c": 1}, "b": {"a": 1, "c": 1, "d": 1}, "c": {"d": 2}, "d": {}}
        r = networks("flow", g, source="a", sink="d")
        self.assertEqual(r["value"], "3")
        self.assertEqual(r["source_side"], ["a"])
        self.assertEqual(r["flow"]["b"]["c"], "1")
        with self.assertRaises(ValueError):
            networks("flow", self.g, source="a", sink="b")

    def test_budget(self):
        g = {"a": {"b": 1, "c": 5}, "b": {"b": -1, "c": 2}, "c": {}}
        def route(k):
            return networks("bounded_route", g, source="a", target="c", max_edges=k)
        self.assertIsNone(route(0)["path"])
        self.assertEqual(route(1)["cost"], "5")
        self.assertEqual(route(3), dict(cost="2", path=["a", "b", "b", "c"]))
        with self.assertRaises(ValueError):
            route(-1)
