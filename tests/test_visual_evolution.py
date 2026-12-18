import unittest

import numpy as np
from implementations.visualization.plots import compile_plot, figure
from test_visual_contract import example


class Dynamic(unittest.TestCase):
    def test_chain_law_and_single_draw(self):
        doc = compile_plot(example("evolution", "chain"))
        s = doc["data"]
        np.testing.assert_allclose(np.sum(s["distribution"], axis=1), 1)
        self.assertEqual(s["distribution"][1], [.75, .25])
        axes = figure(doc).axes
        self.assertEqual(axes[2].images[0].get_clim(), (0, 1))
        np.testing.assert_equal(axes[1].lines[0].get_ydata(), s["sample_indices"])

    def test_shared_phase_coordinates_and_jump(self):
        doc = compile_plot(example("evolution", "switch"))
        s = doc["data"]
        a, b = s["layers"]
        for key in ("limits", "coordinates", "color_limits"):
            self.assertEqual(a[key], b[key])
        self.assertEqual(a["vectors"][0][0], [1, 0])
        self.assertEqual(a["constraints"]["rows"][0]["rhs"], 3.375)
        self.assertEqual(b["constraints"]["rows"][0]["rhs"], 4)
        self.assertFalse(s["samples"][2]["before_change"]["feasible"])
        self.assertTrue(s["samples"][2]["constraints"]["feasible"])
        ax = figure(doc).axes[-1]
        self.assertEqual(next(l for l in ax.lines if l.get_linestyle() == "--").get_ydata().tolist(), [24.25, 29.25])

    def test_paths_and_derivatives(self):
        for name in ("map", "stable", "saddle"):
            r = example("evolution", name)
            doc = compile_plot(r)
            samples = r["data"]["samples"]
            vectors = doc["data"]["layers"][0]["vectors"]
            self.assertEqual(vectors is None, name == "map")
            ax = figure(doc).axes[-2]
            for j, line in enumerate(ax.lines):
                np.testing.assert_equal(line.get_xdata(), [s["time"] for s in samples])
                np.testing.assert_equal(line.get_ydata(), [s["z"][j] for s in samples])

    def test_modified_distribution_time_and_potential(self):
        for name, key, value in (("chain", "distribution", ["0", "0"]),
                                 ("stable", "time", 100), ("map", "potential", 0)):
            r = example("evolution", name)
            r["data"]["samples"][0][key] = value
            with self.assertRaises(ValueError):
                compile_plot(r)
