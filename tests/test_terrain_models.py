import json
import unittest

from implementations.registry import ROOT
from implementations.terrain.__main__ import render


def example(name, paired=False):
    raw = (ROOT / f"models/terrain/{name}.json").read_bytes()
    encoded, code = render(raw, paired)
    if code:
        raise AssertionError("incomplete reference calculation")
    return json.loads(encoded)


class LandscapeExamples(unittest.TestCase):
    def test_convex(self):
        r = example("convex")
        self.assertEqual(r["empirical_status"], "not_tested")
        optimum = r["optimum"]
        self.assertTrue(optimum["stationary"]["strict"])
        self.assertEqual(optimum["stationary"]["classification"], "minimum")
        self.assertEqual(optimum["point"]["raw"], [1, 2])
        self.assertEqual(optimum["value"], 0)
        points = r["space"]["points"]
        self.assertEqual(points["probe"]["value"], 22)
        self.assertEqual(points["probe"]["gradient"], [4, -12])
        self.assertEqual(points["probe"]["weight_sensitivity"], [2, 4.5])
        self.assertEqual(len(points), 10)
        for p in points.values():
            x, y = p["z"]
            self.assertEqual(p["value"], (x-1)**2+2*(y-2)**2)
            self.assertEqual(p["gradient"], [2*(x-1), 4*(y-2)])
            self.assertEqual(p["hessian"], [[2, 0], [0, 4]])
        self.assertEqual(r["pipeline"]["steps"]["sample_0"]["knowledge_id"], "MC-MOD-000001")

    def test_saddle(self):
        r = example("saddle")
        self.assertEqual(r["optimum"]["stationary"]["classification"], "saddle")
        self.assertEqual(r["optimum"]["status"], "unbounded")
        self.assertIsNone(r["optimum"]["point"])
        points = r["space"]["points"]
        self.assertEqual(points["origin"]["gradient"], [0, 0])
        self.assertEqual(points["origin"]["hessian"], [[0, 2], [2, 0]])
        self.assertEqual(points["ascending"]["value"], 2)
        self.assertEqual(points["descending"]["value"], -2)
