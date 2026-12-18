import unittest

import numpy as np
from implementations.attributes.output import execute, replay_input
from implementations.visualization.export import export
from implementations.visualization.plots import compile_plot, figure
from verification.replay_005_F import examples
from test_visual_contract import example


class Integration(unittest.TestCase):
    def test_all_reference_documents(self):
        requests = dict(examples())
        self.assertEqual(len(requests), 13)
        for key, request in requests.items():
            with self.subTest(case=key):
                self.assertEqual(export(request, ["json"]), export(request, ["json"]))
                doc = compile_plot(request)
                s = doc["data"]
                fig = figure(doc)
                if "layers" in s:
                    maps = [a.collections[0] for a in fig.axes if a.get_xlabel().endswith("[z]")
                            and a.name == "rectilinear" and a.collections]
                    for image, layer in zip(maps, s["layers"], strict=True):
                        np.testing.assert_allclose(image.get_array(), layer["value"])
                        self.assertEqual(image.get_clim(), tuple(layer["color_limits"]))
                        self.assertEqual(image.cmap.name, doc["display"]["palette"])
                if "distribution" in s and "views" in s:
                    self.assertEqual(sum(s["distribution"]["count"]),
                                     sum(p["raw"] is not None for p in s["views"][0]["points"]))

    def test_saddle_lines_cross_without_detour(self):
        s = compile_plot(example("terrain", "saddle"))["data"]["layers"][0]
        crossing = next(c for c in s["contours"] if c["level"] == 0)
        self.assertEqual(crossing["origin"], "quadratic_crossing")
        self.assertEqual(len(crossing["paths"]), 2)
        for path in crossing["paths"]:
            self.assertEqual(path[1], [0, 0])
            for a, b in zip(path, path[1:]):
                x, y = (np.array(a)+b)/2
                self.assertAlmostEqual(2*x*y, 0, places=12)

    def test_interpolation_error_bound_and_view(self):
        doc = compile_plot(example("terrain", "constrained", grid=41, palette="cividis"))
        g = doc["data"]["layers"][0]
        # On either edge the exact square minus its chord is bounded by h²/4.
        tolerance = max(np.diff(axis).max() for axis in g["coordinates"])**2/4+1e-13
        for contour in g["contours"]:
            for path in contour["paths"]:
                for x, y in path:
                    self.assertLessEqual(abs(x*x+y*y-contour["level"]), tolerance)
        ax = figure(doc).axes[0]
        xy = np.array([.25, .75])
        np.testing.assert_allclose(ax.transData.inverted().transform(ax.transData.transform(xy)), xy)
        self.assertEqual(ax.collections[0].cmap.name, "cividis")

    def test_two_axis_pca_and_terrain(self):
        r = example("attributes", "weights")
        a = replay_input(r["data"])
        for k in ("baseline", "alternative"):
            a[k]["settings"]["components"] = 2
        a["alternative"]["time"]["value"] = 2
        spec = replay_input(example("overlay", "timeline")["data"])["connection"]
        spec["landscape"].update(reference=[0, 0], weights=[1, 1])
        spec["evolution"]["rule"].update(rates=[1, 1], offsets=[1, 0])
        a["connection"] = spec
        r["data"] = execute(a)
        doc = compile_plot(r)
        self.assertEqual(figure(doc).axes[1].get_ylabel(), "PC2  [1]")
        r["target"] = "overlay"
        doc = compile_plot(r)
        self.assertEqual(doc["data"]["layer"]["axes"], ["pc1", "pc2"])
        self.assertEqual(figure(doc).axes[0].get_ylabel(), "pc2  [z]")
        self.assertAlmostEqual(doc["data"]["loss"], 0)

    def test_nonzero_data_survive_presentation_changes(self):
        r = example("terrain", "convex")
        default = compile_plot(r)
        r["display"] = dict(palette="magma", elevation=71, azimuth=12)
        other = compile_plot(r)
        self.assertEqual(other["data"], default["data"])
        self.assertEqual(other["data_sha256"], default["data_sha256"])
        self.assertEqual(figure(other).axes[-1].elev, 71)
