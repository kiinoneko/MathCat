import itertools
import math
import random
import unittest
from fractions import Fraction
from implementations.core import cauchy_schwarz, dijkstra, quadratic_potential


class MathematicalImplementations(unittest.TestCase):
    def test_cauchy_exhaustive_small_integer_vectors(self):
        vectors = list(itertools.product(range(-2, 3), repeat=2))
        for x in vectors:
            for y in vectors:
                result = cauchy_schwarz(x, y)
                # Independent 2D Lagrange identity, not just lhs <= rhs.
                self.assertEqual(Fraction(result["gap"]), (x[0]*y[1]-x[1]*y[0])**2)

    def test_cauchy_zero_equality_and_extremes(self):
        self.assertEqual(cauchy_schwarz([0, 0], [3, 4])["gap"], "0")
        self.assertEqual(cauchy_schwarz([1, 2], [2, 4])["gap"], "0")
        self.assertEqual(cauchy_schwarz([1e308], [1e308])["gap"], "0")
        self.assertEqual(cauchy_schwarz([5e-324], [5e-324])["gap"], "0")

    def test_invalid_vectors(self):
        for x, y in [([], []), ([1], [1, 2]), ([True], [1]), ([math.inf], [1]), ([math.nan], [1]), (["1"], [1])]:
            with self.subTest(x=x), self.assertRaises(ValueError):
                cauchy_schwarz(x, y)

    def test_shortest_paths_against_floyd_warshall(self):
        rng = random.Random(20261214)
        for _ in range(40):
            vertices = list("ABCDE")
            graph = {u: {v: rng.randrange(6) for v in vertices if rng.random() < .35} for u in vertices}
            distance = {(u, v): (0 if u == v else graph[u].get(v, math.inf)) for u in vertices for v in vertices}
            for k in vertices:
                for u in vertices:
                    for v in vertices:
                        distance[u, v] = min(distance[u, v], distance[u, k] + distance[k, v])
            for source in vertices:
                result = dijkstra(graph, source)
                for v in vertices:
                    actual = result["distances"][v]
                    self.assertEqual(math.inf if actual is None else Fraction(actual), distance[source, v])
                    if actual is not None and v != source:
                        chain, node, cost = set(), v, 0
                        while node != source:
                            self.assertNotIn(node, chain)
                            chain.add(node)
                            parent = result["previous"][node]
                            cost += graph[parent][node]
                            node = parent
                        self.assertEqual(cost, Fraction(actual))

    def test_graph_boundaries_and_invalid_edges(self):
        self.assertEqual(dijkstra({"A": {"A": 0}, "B": {}}, "A")["distances"], {"A": "0", "B": None})
        self.assertEqual(dijkstra({"A": {"B": .5}, "B": {}}, "A")["distances"]["B"], "1/2")
        for graph, source in [({}, "A"), ({"A": {}}, "B"), ({"A": {"B": 1}}, "A"), ({"A": {}, "B": {"B": -1}}, "A"), ({"A": {"A": math.nan}}, "A"), ({"A": {"A": True}}, "A")]:
            with self.subTest(graph=graph), self.assertRaises(ValueError):
                dijkstra(graph, source)

    def test_potential_gradient_and_sensitivity_independent_differences(self):
        x, center, weights = [3, -1], [1, 2], [2, 4]
        result = quadratic_potential(x, center, weights)
        self.assertEqual(result["potential"], "22")
        self.assertEqual(result["minimizer"], ["1", "2"])
        self.assertEqual(quadratic_potential(center, center, weights)["potential"], "0")
        for i in range(2):
            plus, minus = x.copy(), x.copy()
            plus[i] += 1
            minus[i] -= 1
            derivative = (Fraction(quadratic_potential(plus, center, weights)["potential"]) - Fraction(quadratic_potential(minus, center, weights)["potential"])) / 2
            self.assertEqual(derivative, Fraction(result["gradient"][i]))
            changed = weights.copy()
            changed[i] += 1
            sensitivity = Fraction(quadratic_potential(x, center, changed)["potential"]) - Fraction(result["potential"])
            self.assertEqual(sensitivity, Fraction(result["weight_sensitivity"][i]))

    def test_potential_rejects_nonconvex_or_degenerate_weights(self):
        for weights in [[0], [-1], [math.inf], [True], [1, 2]]:
            with self.subTest(weights=weights), self.assertRaises(ValueError):
                quadratic_potential([0], [0], weights)


if __name__ == "__main__":
    unittest.main()
