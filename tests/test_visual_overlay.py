import unittest

from implementations.attributes.output import execute, replay_input
from implementations.pipeline.history import digest
from implementations.visualization.plots import compile_plot, figure
from test_visual_contract import example


class Overlay(unittest.TestCase):
    def test_endpoints_and_heights(self):
        doc = compile_plot(example("overlay", "timeline"))
        s = doc["data"]
        self.assertEqual(s["endpoint"]["residual"], [0])
        self.assertEqual([p["z"] for p in s["samples"]], [[-2], [-1], [0]])
        later = s["projections"][1]["points"]["p3"]
        self.assertEqual(later["z"], [4])
        self.assertEqual(later["value"], 8)
        self.assertIn([4, 8], figure(doc).axes[0].collections[-1].get_offsets().tolist())

    def test_derived_constraint(self):
        r = example("overlay", "timeline")
        a = replay_input(r["data"])
        a["connection"]["landscape"]["constraints"] = [
            dict(name="limit", relation="le", coefficients=[1], rhs=1, reason="架空例の境界を検査する。")]
        r["data"] = execute(a)
        doc = compile_plot(r)
        region = doc["data"]["layer"]["constraints"]
        self.assertEqual(region["rows"][0]["boundary"], [[1.]])
        self.assertEqual(max(region["feasible"]), [1])
        self.assertEqual(figure(doc).axes[0].lines[1].get_xdata(), [1, 1])

    def test_incompatible_connections(self):
        for key in ("unit", "scale", "frame", "time", "end"):
            r = example("overlay", "timeline")
            link = r["data"]["connection"]
            static = link["static"]
            if key == "frame":
                link["frame_sha256"] = "a"*64
            elif key == "time":
                link["dynamic"]["request"]["time"]["start"] = 1
                link["dynamic"]["request_sha256"] = digest(link["dynamic"]["request"])
            elif key == "end":
                link["endpoint"]["residual"] = [1]
            else:
                static["scene"]["space"]["axes"][0][key] = "m" if key == "unit" else "ratio"
                static["scene_sha256"] = digest(static["scene"])
            with self.subTest(key=key), self.assertRaises(ValueError):
                compile_plot(r)
