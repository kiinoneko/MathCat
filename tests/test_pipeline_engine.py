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


class ExecutionControlTests(unittest.TestCase):
    def test_branch_taken_skipped_and_blocked(self):
        plan = fixture()
        decision = {"from": "sum.sum", "op": "eq", "value": "1000", "unit": "cm"}
        add_step(plan, "gate", "sample", {"x": [2, 4]}, ["distance"])
        plan["steps"]["gate"]["when"] = decision
        add_step(plan, "next", "sample", {"x": [1, 4]}, ["gate"])
        plan["steps"]["next"]["after"] = ["gate"]
        with self.assertRaisesRegex(ValueError, "scalar"):
            compile_plan(plan)
        decision["from"] = "distance.distance"
        result = execute(plan)
        self.assertEqual(result["steps"]["next"]["status"], "ok")
        decision["op"] = "gt"
        result = execute(plan)
        self.assertEqual(result["steps"]["gate"]["status"], "skipped")
        self.assertEqual(result["steps"]["next"]["status"], "blocked")
        self.assertEqual(result["steps"]["next"]["blocked_by"], ["gate"])
        self.assertEqual(result["attempted"], ["sum", "distance"])
        decision["unit"] = "m"
        with self.assertRaisesRegex(ValueError, "unit"):
            compile_plan(plan)

    def test_middle_failure_preserves_results_and_independent_work(self):
        plan = fixture()
        plan["steps"]["distance"]["inputs"]["y"]["value"] = [0]
        add_step(plan, "dependent", "sample", {"x": [1, 4]}, ["distance"])
        plan["steps"]["dependent"]["after"] = ["distance"]
        add_step(plan, "separate", "sample", {"x": [1, 3]}, ["sum"])
        plan["steps"]["separate"]["after"] = ["sum"]
        result = execute(plan)
        self.assertEqual(result["status"], "partial")
        records = result["steps"]
        self.assertEqual(records["sum"]["outputs"]["sum"], ["4", "6"])
        self.assertEqual(records["distance"]["status"], "failed")
        self.assertIn("dimension", records["distance"]["reason"])
        self.assertEqual(records["dependent"]["status"], "blocked")
        self.assertEqual(records["separate"]["outputs"]["mean"], "2")
        self.assertEqual(result["attempted"], ["sum", "distance", "separate"])

    def test_bad_inputs_and_service_error(self):
        plan = fixture()
        for bad in ([0, None], ["x+2", 2], [0, True], [1] * 17):
            plan["steps"]["sum"]["inputs"]["x"]["value"] = bad
            with self.subTest(bad=bad), patch("implementations.service.handle") as call:
                self.assertEqual(execute(plan)["status"], "failed")
                call.assert_not_called()
        plan = fixture()
        with patch("implementations.service.handle", side_effect=ArithmeticError("numeric fault")):
            records = execute(plan)["steps"]
            self.assertEqual(records["sum"]["error_type"], "ArithmeticError")
            self.assertEqual(records["distance"]["status"], "blocked")

    def test_call_budget_and_global_limits(self):
        plan = fixture()
        plan["max_calls"] = 1
        result = execute(plan)
        self.assertEqual(result["attempted"], ["sum"])
        self.assertIn("budget", result["steps"]["distance"]["reason"])
        for budget in (0, 25, True, 1.0):
            plan["max_calls"] = budget
            with self.assertRaises((ValidationError, ValueError)):
                compile_plan(plan)
        for value in (float("inf"), float("nan"), 2**65, "x"*262145):
            plan = fixture()
            plan["steps"]["sum"]["inputs"]["x"]["value"] = [1, value]
            with self.assertRaises(ValueError):
                execute(plan)

    def test_closed_arguments_conditions_and_work_limit(self):
        plan = fixture()
        add_step(plan, "simulation", "monte_carlo", dict(p=0.5, n=100001, seed=7, epsilon=0.1))
        self.assertIn("budget", execute(plan)["steps"]["simulation"]["reason"])
        plan["steps"]["sum"]["when"] = dict(op="exec", value=1, unit="1", **{"from": "simulation.hits"})
        with self.assertRaises(ValidationError):
            execute(plan)
        plan = fixture()
        plan["steps"]["sum"]["inputs"]["op"] = {"value": "solve"}
        with self.assertRaisesRegex(ValueError, "expected inputs"):
            execute(plan)
