import unittest
import numpy as np

from implementations.attributes.matrix import prepare
from implementations.attributes.reduction import project, reduce_dimensions, weighted
from test_attributes_matrix import snapshot


class ReductionTests(unittest.TestCase):
    def test_rank_one(self):
        m = prepare(snapshot([(1, -2, 5), (2, -4, 5), (3, -6, 5)]))
        d = reduce_dimensions(m, 3)
        self.assertEqual((d["rank"], d["retained"]), (1, 1))
        self.assertEqual(d["frame"]["keys"], ["x0", "x1"])
        self.assertAlmostEqual(d["explained"][0], 1)
        self.assertAlmostEqual(d["eigenvalues"][0], 2)
        np.testing.assert_allclose(d["restored"]["raw"], m["raw"], atol=1e-12)
        self.assertLess(d["reconstruction_norm"], 1e-12)

    def test_weight_and_loss(self):
        s = snapshot([(x, y) for x in (-1, 1) for y in (-2, 2)])
        s["attributes"][0]["weight"] = 3
        m = prepare(s)
        d = reduce_dimensions(m, 1)
        np.testing.assert_allclose(d["cumulative"], [0.75, 1])
        self.assertAlmostEqual(d["discarded_fraction"], 0.25)
        self.assertAlmostEqual(d["reconstruction_norm"]**2, 3)
        np.testing.assert_allclose(d["restored"]["rmse"], [0, 2], atol=1e-12)
        a, scores = project(m["raw"], d["frame"])
        np.testing.assert_allclose(a, weighted(m))
        np.testing.assert_allclose(scores, d["scores"])
        u, sig, vt = (np.array(d["svd"][k]) for k in ("u", "singular", "vt"))
        np.testing.assert_allclose((u*sig)@vt, a, atol=1e-12)

    def test_tie_and_full_basis(self):
        m = prepare(snapshot([(1, 1), (1, -1), (-1, 1), (-1, -1)]))
        self.assertTrue(reduce_dimensions(m, 1)["cuts_tie"])
        d = reduce_dimensions(m, 2)
        self.assertFalse(d["cuts_tie"])
        self.assertAlmostEqual(d["discarded_fraction"], 0)
        np.testing.assert_allclose(d["restored"]["raw"], m["raw"])

    def test_wide_constant_and_budget(self):
        m = prepare(snapshot([(1, 2, 3), (3, 4, 5)]))
        self.assertEqual(reduce_dimensions(m, 2)["retained"], 1)
        c = prepare(snapshot([(2,), (2,)]))
        self.assertIsNone(reduce_dimensions(c, 1)["discarded_fraction"])
        with self.assertRaises(ValueError):
            reduce_dimensions(m, 0)
