import unittest
from copy import deepcopy

import numpy as np

from implementations.attributes.analysis import compare, partition_change
from test_attributes_matrix import snapshot


class ChangeTests(unittest.TestCase):
    def test_translation_not_visible_in_refitted_axes(self):
        a = snapshot([(-1,), (0,), (1,)])
        b = snapshot([(9,), (10,), (11,)])
        b["time"]["value"] = 1
        c = compare(a, b)
        self.assertEqual(c["kind"], "time")
        self.assertEqual(c["baseline"]["reduction"]["scores"], c["alternative"]["reduction"]["scores"])
        np.testing.assert_allclose(c["frozen"]["score_delta"], [[10]]*3)
        self.assertEqual(len(set(c["frozen"]["fixed_center_labels"])), 1)
        np.testing.assert_allclose(c["distance_delta"], 0)

    def test_reweighting_swaps_groups_without_moving_data(self):
        a = snapshot([(-1, -1), (-1, 1), (1, -1), (1, 1)])
        b = deepcopy(a)
        a["attributes"][0]["weight"] = 9
        b["attributes"][1]["weight"] = 9
        r = compare(a, b)
        self.assertEqual(r["kind"], "scenario")
        self.assertEqual(r["changes"]["weights"], {"x0": [9, 1], "x1": [1, 9]})
        self.assertEqual(r["frozen"]["weighted_displacement"], [0]*4)
        self.assertGreater(r["frozen"]["refit_distance_effect"][0][1], 0)
        for method in ("kmeans", "hierarchy"):
            self.assertAlmostEqual(r["partitions"][method]["agreement"], 1/3)
        np.testing.assert_allclose(r["discarded_fractions"], [0.1, 0.1])

    def test_columns_and_incomplete_pairs(self):
        a = snapshot([(1,), (2,), (3,)])
        b = snapshot([(1, None), (2, 1), (3, 2)])
        r = compare(a, b)
        self.assertEqual(r["ids"], ["p01", "p02"])
        self.assertEqual(r["baseline_only"], ["p00"])
        self.assertEqual(r["changes"]["added"], ["x1"])
        self.assertEqual(r["frozen"]["score_delta"], [[0], [0]])
        removed = compare(b, a)
        self.assertEqual(removed["changes"]["removed"], ["x1"])
        self.assertEqual(removed["frozen"]["status"], "missing_baseline_attributes")

    def test_unobserved_displacement(self):
        a = snapshot([(-1, -1), (-1, 1), (1, -1), (1, 1)])
        a["attributes"][0]["weight"] = 4
        b = deepcopy(a)
        for row in b["records"]:
            row["values"]["x1"] += 2
        r = compare(a, b)
        np.testing.assert_allclose(r["frozen"]["score_delta"], 0, atol=1e-12)
        self.assertGreater(min(r["frozen"]["omitted_displacement"]), 1)

    def test_label_permutation_and_incompatible_units(self):
        r = partition_change(["a", "b", "c"], [1, 0, 1], [0, 1, 0])
        self.assertEqual(r["agreement"], 1)
        b = snapshot()
        b["attributes"][0]["unit"] = "cm"
        with self.assertRaises(ValueError):
            compare(snapshot(), b)
        b = snapshot()
        b["time"]["value"] = -1
        with self.assertRaises(ValueError):
            compare(snapshot(), b)
