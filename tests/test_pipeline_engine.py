import unittest
from unittest.mock import patch

from jsonschema import ValidationError

from implementations.pipeline.engine import compile_plan, execute
from implementations.registry import ROOT, read
from implementations.service import METHODS


def fixture():
    model = read(ROOT / "models/examples/composite-model.json")
    model["state_variables"] = {"length": {
        "meaning": "同じ基準による長さ", "unit": "m", "scale": "ratio", "domain": "実数の配列",
        "basis": {"kind": "assumed", "reason": "合成試験用"}}}
    model.update(parameters={}, methods={}, name="接続試験", purpose="ベクトル和と距離の検算")
    plan = dict(schema_version="0.1.0", run_id="test", data_basis="simulated", model=model, steps={})
    add_step(plan, "distance", "metrics", {"y": [0, 0]}, ["sum"])
    add_step(plan, "sum", "linear", {"x": [1, 2], "y": [3, 4]})
    plan["steps"]["sum"]["unit"] = "m"
    step = plan["steps"]["distance"]
    step["unit"] = "cm"
    step["inputs"]["x"] = dict(convert=["m_to_cm", "to_real"], atol=0, **{"from": "sum.sum"})
    return plan


def add_step(plan, name, method, args, parents=()):
    plan["model"]["methods"][name] = dict(
        knowledge_id=METHODS[method][0], method=method, role="検算", conditions=["試験用"],
        quantities=["length"], depends_on={x: "試験用の依存" for x in parents})
    plan["steps"][name] = dict(uses=name, inputs={k: {"value": v} for k, v in args.items()})


class PipelineTests(unittest.TestCase):
    def test_order_and_transfer(self):
        plan = fixture()
        result = execute(plan)
        self.assertEqual(result["order"], ["sum", "distance"])
        dest = result["steps"]["distance"]
        self.assertEqual(dest["inputs"]["x"], [400, 600])
        self.assertEqual(dest["outputs"]["distance"], "1000")
        self.assertEqual(len(dest["transfers"][0]["operations"]), 2)
        self.assertEqual(plan, fixture())

    def test_bad_references_caught_before_dispatch(self):
        for ref in ("sum.missing", "missing.sum", "distance.distance", "sum.dot", "sum.sum.extra"):
            plan = fixture()
            plan["steps"]["distance"]["inputs"]["x"]["from"] = ref
            with self.subTest(ref=ref), patch("implementations.service.handle") as call:
                with self.assertRaises((ValueError, ValidationError)):
                    execute(plan)
                call.assert_not_called()

    def test_invalid_order_and_method(self):
        plan = fixture()
        plan["steps"]["sum"]["after"] = ["distance"]
        with self.assertRaises(ValueError):
            compile_plan(plan)
        plan["model"]["methods"]["sum"]["depends_on"] = {"distance": "循環"}
        with self.assertRaises(ValueError):
            compile_plan(plan)
        plan = fixture()
        plan["model"]["methods"]["sum"]["method"] = "custom_function"
        with self.assertRaises(ValueError):
            compile_plan(plan)
        plan = fixture()
        plan["steps"]["sum"]["uses"] = "missing"
        with self.assertRaises(ValueError):
            compile_plan(plan)

    def test_unit_scale_and_unknown_quantities(self):
        plan = fixture()
        step = plan["steps"]["sum"]
        step["inputs"]["x"]["quantity"] = "length"
        compile_plan(plan)
        step["inputs"]["y"]["quantity"] = "missing"
        with self.assertRaisesRegex(ValueError, "undeclared"):
            compile_plan(plan)
        del step["inputs"]["y"]["quantity"]
        meta = plan["model"]["state_variables"]["length"]
        meta["scale"] = "ordinal"
        with self.assertRaisesRegex(ValueError, "scale"):
            compile_plan(plan)
        meta["basis"] = {"kind": "unknown", "reason": "未観測"}
        with self.assertRaisesRegex(ValueError, "unresolved"):
            compile_plan(plan)

    def test_wrong_unit_and_implicit_conversion(self):
        for unit, rules in (("s", ["m_to_cm", "to_real"]), ("cm", ["to_real"]), ("m", [])):
            plan = fixture()
            step = plan["steps"]["distance"]
            step["unit"] = unit
            step["inputs"]["x"]["convert"] = rules
            with self.subTest(unit=unit), self.assertRaises(ValueError):
                compile_plan(plan)
