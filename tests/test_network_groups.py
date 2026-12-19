import unittest
from fractions import Fraction

from implementations.network.contract import validate
from implementations.network.groups import detect
from test_network_contract import series


def groups(ids, pairs, directed=False):
    return detect(validate(series(ids, pairs, directed))[0])


class Groups(unittest.TestCase):
    def test_bridge(self):
        pairs = ["ab", "ac", "bc", "cd", "de", "ef", "df"]
        x = groups("abcdef", pairs)
        self.assertEqual(x["parts"], [list("abc"), list("def")])
        self.assertEqual(x["edge_counts"], [[3, 1], [1, 3]])
        self.assertEqual(x["modularity"], "5/14")
        self.assertEqual(sum(Fraction(s["gain"]) for s in x["merges"])-Fraction(34,196),
                         Fraction(5,14))
        self.assertEqual(groups("abcdef", pairs, True)["edge_counts"], [[3, 1], [0, 3]])

    def test_tied_merges(self):
        edges = ["ab", "bc", "cd", "da"]
        x = groups("abcd", edges)
        self.assertEqual(x, groups("dcba", edges[::-1]))
        self.assertEqual(x["parts"], [["a", "b"], ["c", "d"]])
        self.assertEqual(x["modularity"], "0")

    def test_empty(self):
        x = groups("abc", [])
        self.assertIsNone(x["modularity"])
        self.assertEqual(x["parts"], [["a"], ["b"], ["c"]])

    def test_reciprocal(self):
        x = groups("abc", ["ab","ba"], True)
        self.assertEqual(x["projection_edges"], 1)
        self.assertEqual(x["edge_counts"], [[2, 0], [0, 0]])
