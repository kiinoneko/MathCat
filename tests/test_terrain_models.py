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

    def test_constrained(self):
        r = example("constrained")
        opt = r["optimum"]
        self.assertEqual(opt["free_point"], [0, 0])
        self.assertTrue(opt["global_guaranteed"])
        self.assertEqual(opt["point"]["z"], [0.25, 0.75])
        self.assertEqual(opt["exact_value"], "5/8")
        self.assertEqual(opt["point"]["tight"], ["sum", "cap"])
        self.assertEqual(opt["multipliers"], {"sum": "-3/2", "cap": "1"})
        self.assertEqual(r["pipeline"]["steps"]["equalities"]["outputs"],
                         {"point": ["1/2", "1/2"], "minimum": "1/2"})
        points = r["space"]["points"]
        self.assertEqual(points["equal"]["constraint_check"]["violations"], ["cap"])
        self.assertEqual(points["free"]["constraint_check"]["violations"], ["sum"])
        self.assertTrue(points["boundary"]["constraint_check"]["feasible"])

    def test_attributes(self):
        r = example("attributes", paired=True)
        self.assertEqual(r["ids"], ["reference", "a", "b", "c"])
        self.assertEqual(r["baseline"]["geometry"]["to_reference"], {"a": 1, "b": 1.5, "c": 2})
        self.assertEqual(r["points"]["a"]["value_delta"], 29/32)
        self.assertEqual(r["points"]["b"]["neighbors"], [["a"], ["c"]])
        self.assertAlmostEqual(r["points"]["a"]["radial_delta"], 45**0.5/4-1)
        self.assertEqual(r["points"]["b"]["radial_delta"], -1.5)
        self.assertEqual(r["points"]["c"]["radial_delta"], -0.75)
        self.assertEqual(r["representative_shift_raw"], [0, 6, 0])
        self.assertFalse(r["points"]["partial"]["comparable"])
        self.assertEqual(r["alternative"]["space"]["points"]["partial"]["axis_status"],
                         ["missing", "present", "unknown"])
        self.assertEqual(set(r["changes"]), {"weights", "normalization", "reference"})
