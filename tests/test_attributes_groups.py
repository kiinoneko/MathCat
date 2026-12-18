from unittest.mock import patch
import unittest

from implementations.attributes.groups import groups
from implementations.attributes.matrix import prepare
from test_attributes_matrix import snapshot


class GroupTests(unittest.TestCase):
    def test_separation_and_reproducibility(self):
        s = snapshot([(-6,), (-5,), (-4,), (4,), (5,), (6,)])
        result = groups(prepare(s), 2, 47)
        for method in ("kmeans", "hierarchy"):
            p = result[method]
            self.assertEqual(p["labels"], [0, 0, 0, 1, 1, 1])
            self.assertGreater(p["mean_silhouette"], 0.8)
            self.assertAlmostEqual(p["silhouette"][0], 1-1.5/11)
        self.assertAlmostEqual(result["kmeans"]["inertia"], 4/(154/5))
        self.assertEqual(result["hierarchy"]["linkage"][-1][3], 6)
        s["records"].reverse()
        self.assertEqual(groups(prepare(s), 2, 47), result)

    def test_cosine_zero_and_magnitude(self):
        d = groups(prepare(snapshot([(-1,), (0,), (1,)])), 2, 7)
        self.assertEqual(d["cosine"][1], [None]*3)
        self.assertEqual(d["cosine"][0][2], -1)
        self.assertEqual(d["geometry"]["distances"][0][2], 2)
        self.assertAlmostEqual(d["geometry"]["similarities"][0][2], 1/3)

    def test_duplicates_and_invalid_k(self):
        m = prepare(snapshot([(0,), (0,), (2,)]))
        self.assertEqual(groups(m, 3, 1)["status"], "insufficient_distinct_points")
        self.assertEqual(groups(m, 2, 1)["kmeans"]["silhouette"], [1, 1, 0])
        self.assertEqual(groups(prepare(snapshot([(2,), (2,)])), 2, 1)["status"], "no_variation")
        with self.assertRaises(ValueError):
            groups(m, 1, 1)

    def test_singletons(self):
        result = groups(prepare(snapshot()), 3, 2)
        for key in ("kmeans", "hierarchy"):
            self.assertIsNone(result[key]["mean_silhouette"])
            self.assertEqual(result[key]["labels"], [0, 1, 2])

    def test_nonconvergence_preserves_hierarchy(self):
        with patch("implementations.attributes.groups.UPDATES", 1):
            r = groups(prepare(snapshot()), 2, 1)
        self.assertIsNone(r["kmeans"])
        self.assertEqual(r["status"], "no_converged_start")
        self.assertEqual(len(r["hierarchy"]["members"]), 2)
