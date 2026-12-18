import unittest
from jsonschema import ValidationError

from implementations.pipeline.engine import execute
from implementations.terrain.plan import build
from test_terrain_feasible import row
from test_terrain_space import space


def scene():
    return dict(schema_version="0.1.0", id="MC-MOD-910001", run_id="demo", name="demo",
                purpose="integration test", data_basis="simulated", assumptions=["synthetic"],
                limitations=["test only"], space=space(), p=2, distance_reason="norm",
                field=dict(kind="diagonal", sense="min", role="potential", reason="test"), constraints=[])


class PlanTests(unittest.TestCase):
    def test_end_to_end(self):
        s = scene()
        s["constraints"] = [row("total", [1, 1], 2, "eq")]
        p, ids, mapping, plan = build(s)
        result = execute(plan)
        steps = result["steps"]
        self.assertEqual([k for k, v in steps.items() if v["status"] != "ok"], [])
        self.assertEqual(steps["probe"]["inputs"]["x"], [3.0, 4.0])
        self.assertEqual(steps["probe"]["parents"], ["shift"])
        self.assertEqual(steps["derivatives"]["outputs"]["gradient"], ["3", "4"])
        self.assertEqual(steps["equalities"]["outputs"]["point"], ["1", "1"])
        self.assertEqual(steps[mapping["first"]]["outputs"]["potential"], "25/2")
        self.assertEqual(steps["geometry"]["outputs"]["distances"][0][1], 5)
        self.assertEqual(result["plan"]["model"]["verification"]["empirical_status"], "not_tested")

    def test_budget(self):
        s = scene()
        s["space"]["points"] = [dict(s["space"]["points"][0], id=f"p{i}") for i in range(15)]
        actual = build(s)[3]
        self.assertLessEqual(len(actual["steps"]), 24)
        self.assertEqual(len(actual["steps"]["geometry"]["inputs"]["points"]["value"]), 16)
        s["space"]["points"].append(dict(s["space"]["points"][0], id="extra"))
        with self.assertRaises(ValidationError):
            build(s)

    def test_closed_fields(self):
        s = scene()
        s["field"].update(kind="affine_exp", a=[1, -1], offset=1)
        result = execute(build(s)[3])
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["steps"]["sample_0"]["outputs"]["gradient"], [1, -1])
        s["field"]["formula"] = "__import__('os')"
        with self.assertRaises(ValidationError):
            build(s)

    def test_input_bounds_even_without_usable_points(self):
        s = scene()
        for p in s["space"]["points"]:
            p["values"][0] = None
        s["field"].update(kind="affine_exp", a=[1e35, 1], offset=0)
        with self.assertRaises(ValueError):
            build(s)
        s["field"]["a"] = [1, 1]
        s["space"]["axes"][1]["bounds"] = [0, 10]
        s["space"]["points"][0]["values"][1] = 1e40
        with self.assertRaises(ValueError):
            build(s)

    def test_sixteen_coordinates(self):
        s = scene()
        space = s["space"]
        space["dimension"] = 16
        space["axes"] = [dict(space["axes"][0], key=f"x{i}") for i in range(16)]
        for point in [space["reference"], *space["points"]]:
            point.update(axes=[a["key"] for a in space["axes"]], units=["m"]*16, values=list(range(16)))
        space["reference"]["values"] = [0]*16
        r = execute(build(s)[3])
        self.assertEqual(r["status"], "ok")
        self.assertEqual(r["steps"]["sample_0"]["outputs"]["potential"], "620")
