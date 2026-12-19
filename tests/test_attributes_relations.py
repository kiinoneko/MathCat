from fractions import Fraction
import unittest

from implementations.attributes.matrix import prepare
from implementations.attributes.relations import relations
from implementations.probability import moments
from test_attributes_matrix import snapshot


def evaluate(rows):
    return relations(prepare(snapshot(rows)))


class RelationshipTests(unittest.TestCase):
    def test_known_sample(self):
        r = evaluate([(1, 6), (2, 4), (3, 2)])
        self.assertEqual(r["covariance"], [[1, -2], [-2, 4]])
        self.assertEqual(r["correlation"], [[1, -1], [-1, 1]])
        population = moments([1, 2, 3], y=[6, 4, 2])
        self.assertEqual(Fraction(population["covariance"])*3/2, -2)
        self.assertEqual(r["collinearity"]["rank"], 1)
        self.assertIsNone(r["collinearity"]["vif"]["x0"]["value"])
        self.assertFalse(r["causal_inference"])

    def test_joint_dependency(self):
        rows = [(x, y, x+y) for x in [-1, 1] for y in [-1, 1]]
        r = evaluate(rows)
        self.assertEqual(r["correlation"][0][1], 0)
        self.assertAlmostEqual(r["correlation"][0][2], 2**-0.5)
        self.assertEqual(r["collinearity"]["status"], "rank_deficient")
        self.assertEqual(r["collinearity"]["rank"], 2)
        self.assertIsNone(r["collinearity"]["condition"])

    def test_orthogonal_and_near_dependence(self):
        rows = [(x, y) for x in [-1, 1] for y in [-1, 1]]
        d = evaluate(rows)["collinearity"]
        self.assertAlmostEqual(d["condition"], 1)
        self.assertAlmostEqual(d["vif"]["x1"]["value"], 1)
        d = evaluate([(x, x+1e-4*y) for x, y in rows])["collinearity"]
        self.assertEqual(d["rank"], 2)
        self.assertGreater(d["vif"]["x1"]["value"], 1e7)

    def test_constant_and_incomplete(self):
        r = evaluate([(1, 9), (None, 7), (3, 9)])
        self.assertEqual(r["n"], 2)
        self.assertEqual(r["covariance"], [[2, 0], [0, 0]])
        self.assertEqual(r["correlation"], [[1, None], [None, None]])
        self.assertEqual(evaluate([(1,), (1,)])["collinearity"]["status"], "no_variation")
