import unittest

import numpy as np
from implementations.visualization.geometry import cut
from implementations.visualization.plots import compile_plot, figure
from test_visual_contract import example


class Static(unittest.TestCase):
    def layer(self, name, **settings):
        return compile_plot(example("terrain", name, **settings))["data"]["layers"][0]

    def test_surface_and_gradient(self):
        doc = compile_plot(example("terrain", "convex", azimuth=30, grid=9))
        g = doc["data"]["layers"][0]
        self.assertEqual(g["marks"][-1]["z"], [1, 2])
        x, y = np.meshgrid(*g["coordinates"])
        q = example("terrain", "convex")["data"]["space"]["weights"]
        np.testing.assert_allclose(g["value"], (q[0]*(x-1)**2+q[1]*(y-2)**2)/2)
        np.testing.assert_allclose(g["gradient"], np.stack([q[0]*(x-1), q[1]*(y-2)], axis=-1))
        self.assertEqual(figure(doc).axes[-1].azim, 30)

    def test_contours_and_saddle(self):
        g = self.layer("saddle")
        self.assertEqual(g["marks"][0]["label"], "saddle")
        self.assertEqual(g["status"], "unbounded")
        self.assertTrue(g["contours"])
        for c in g["contours"]:
            for path in c["paths"]:
                for x, y in path:
                    self.assertAlmostEqual(2*x*y, c["level"], places=11)

    def test_equality_and_degenerate_intersections(self):
        g = self.layer("constrained")
        poly = g["constraints"]["feasible"]
        self.assertEqual(len(poly), 2)
        self.assertIn([.25, .75], poly)
        for x, y in poly:
            self.assertLessEqual(x, .25)
            self.assertAlmostEqual(x+y, 1)
        rows = [("x", True, [1, 0], 0), ("y", True, [0, 1], 1)]
        self.assertEqual(cut(rows, [0, 0], [[0, 1]]*2)["feasible"], [[0, 1]])
        self.assertFalse(cut([("a", False, [1], -1)], [0], [[0, 1]])["feasible"])

    def test_separate_planes(self):
        a, b = compile_plot(example("terrain", "attributes"))["data"]["layers"]
        self.assertNotEqual(a["normalization"], b["normalization"])
        self.assertEqual(a["color_limits"], b["color_limits"])
        self.assertFalse(a["points"][-2]["on_plane"])
        self.assertFalse(a["points"][-1]["on_plane"])
