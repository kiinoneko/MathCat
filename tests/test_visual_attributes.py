import unittest

import numpy as np
from implementations.visualization.attributes import distribution
from implementations.visualization.plots import compile_plot, figure
from test_visual_contract import example


class Attributes(unittest.TestCase):
    def test_raw_and_undefined_are_distinct(self):
        doc = compile_plot(example("attributes", "quality"))
        s = doc["data"]
        self.assertEqual(s["correlation"][0], [1, -1, None])
        rows = s["views"][0]["points"]
        self.assertEqual(rows[-2]["status"]["x"], "missing")
        self.assertEqual(rows[-1]["status"]["y"], "unknown")
        self.assertIsNone(rows[-1]["raw"])
        axes = figure(doc).axes
        dots = np.vstack([a.get_offsets() for a in axes[0].collections])
        np.testing.assert_equal(dots, [p["raw"][:2] for p in rows[:6]])
        self.assertEqual(axes[3].images[0].get_clim(), (-1, 1))
        self.assertTrue(axes[3].images[0].get_array().mask[0, 2])

    def test_mass(self):
        d = distribution([0, 0, 1, 2], 4, .5)
        self.assertEqual(d["count"], [2, 0, 1, 1])
        self.assertAlmostEqual(np.diff(d["edges"]) @ d["density"], 1)
        self.assertAlmostEqual(np.trapezoid(d["kde"]["density"], d["kde"]["x"]), 1, delta=.003)
        self.assertIsNone(distribution([3, 3], 6, None)["kde"])
        with self.assertRaises(ValueError):
            distribution([1, 2], 6, 1e-12)

    def test_reference_scores_and_information_loss(self):
        for name in ("timeline", "weights"):
            request = example("attributes", name, cluster="hierarchy")
            doc = compile_plot(request)
            s = doc["data"]
            a = request["data"]["analysis"]
            self.assertEqual(s["loss"], a["baseline"]["reduction"]["discarded_fraction"])
            self.assertEqual([p["score"] for p in s["views"][1]["points"]],
                             a["frozen"]["later_scores"])
            self.assertEqual(figure(doc).axes[1].get_ylabel(), "")

    def test_bad_score_and_bad_scale(self):
        for key in ("score", "units"):
            r = example("attributes", "timeline")
            if key == "score":
                r["data"]["views"][1]["points"][0]["baseline_scores"] = [100]
            else:
                r["data"]["analysis"]["baseline"]["matrix"]["units"][0] = "day"
            with self.assertRaises(ValueError):
                compile_plot(r)

    def test_coincident_scores_keep_positions_and_membership(self):
        doc = compile_plot(example("attributes", "weights"))
        ax = figure(doc).axes[1]
        coords = np.vstack([a.get_offsets() for a in ax.collections])
        source = [p["score"][0] for v in doc["data"]["views"] for p in v["points"]]
        np.testing.assert_allclose(sorted(coords[:, 0]), sorted(source))
        self.assertEqual(len(set(map(tuple, coords.tolist()))), 8)
        for row in (0, 1):
            band = coords[abs(coords[:, 1]-row) < .5]
            self.assertEqual(len(band), 4)
            self.assertAlmostEqual(band[:, 1].mean(), row)
