import json
import unittest
from unittest.mock import patch

from implementations.pipeline.engine import execute
from implementations.registry import ROOT, read
from implementations.service import handle
from test_pipeline_contracts import examples
from test_pipeline_engine import add_step, fixture
from test_pipeline_history import cli


EXAMPLE = ROOT / "interfaces/examples/markov-entropy.pipeline.json"


class MarkovEntropyTests(unittest.TestCase):
    def setUp(self):
        self.plan = read(EXAMPLE)
        self.steps = self.plan["steps"]

    def test_original_model_exact_distributions_and_entropy(self):
        self.assertEqual(self.plan["model"], read(ROOT / "models/examples/composite-model.json"))
        with patch("implementations.service.handle", wraps=handle) as service:
            result = execute(self.plan)
        self.assertEqual([c.args[0]["method"] for c in service.call_args_list],
                         ["markov", "markov", "information", "information"])
        self.assertEqual(result["status"], "ok")
        for t, dist, column, bits in [(0, ["1", "0"], [[1.0], [0.0]], 0),
                                      (1, ["1/2", "1/2"], [[0.5], [0.5]], 1)]:
            with self.subTest(t=t):
                source = result["steps"][f"advance_{t}"]
                dest = result["steps"][f"entropy_{t}"]
                self.assertEqual(source["outputs"]["distribution"], dist)
                self.assertEqual(dest["inputs"]["joint"], column)
                self.assertEqual(dest["outputs"]["joint"], bits)
                self.assertEqual(dest["ports"]["outputs"]["joint"]["unit"], "bit")
                self.assertEqual(dest["normalization"]["joint_total"], 1)
                audit = dest["transfers"][0]["operations"]
                self.assertEqual([a["rule"] for a in audit], ["to_real", "column"])
                self.assertEqual([a["max_abs_error"] for a in audit], ["0", "0"])

    def test_cli_success_and_replay(self):
        code, stdout, stderr = cli(EXAMPLE.read_bytes())
        self.assertEqual((code, stderr), (0, ""))
        record = json.loads(stdout)
        self.assertEqual(record, execute(record["plan"]))

    def test_order_and_missing_conversion(self):
        dest = self.steps["entropy_1"]
        dest["states"] = ["B", "A"]
        with self.assertRaisesRegex(ValueError, "states"):
            execute(self.plan)
        dest["states"] = ["A", "B"]
        dest["inputs"]["joint"]["convert"] = ["to_real"]
        with self.assertRaisesRegex(ValueError, "rank"):
            execute(self.plan)

    def test_bad_distribution_or_matrix_blocks_only_its_branch(self):
        args = self.steps["advance_1"]["inputs"]
        for k, bad in (("initial", [1.1, -0.1]), ("initial", [0, 0]), ("initial", [1]),
                       ("transition", [[0, 1], [0, 0.99]]), ("transition", [[1, 0]])):
            with self.subTest(k=k, bad=bad):
                previous = args[k]["value"]
                args[k]["value"] = bad
                results = execute(self.plan)["steps"]
                self.assertEqual(results["advance_1"]["status"], "failed")
                self.assertEqual(results["entropy_1"]["status"], "blocked")
                self.assertEqual(results["entropy_0"]["outputs"]["joint"], 0)
                args[k]["value"] = previous

    def test_lossy_rational_conversion_is_reported(self):
        # Binary approximations in a 1:2 ratio give exact thirds after normalization.
        self.plan["model"]["parameters"]["transition"]["value"] = "((1/3, 2/3), (0, 1))"
        for key in ("advance_0", "advance_1"):
            self.steps[key]["inputs"]["transition"]["value"] = [[1/3, 2/3], [0, 1]]
        result = execute(self.plan)
        self.assertEqual(result["status"], "partial")
        dest = result["steps"]["entropy_1"]
        self.assertIn("tolerance", dest["reason"])
        self.assertTrue(dest["transfers"][0]["operations"][0]["loss"])
        self.assertEqual(result["steps"]["advance_1"]["outputs"]["distribution"], ["1/3", "2/3"])
        self.steps["entropy_1"]["inputs"]["joint"]["atol"] = 1e-15
        self.assertEqual(execute(self.plan)["status"], "ok")


class ServiceCoverageTests(unittest.TestCase):
    def test_all_23_operations_in_a_plan(self):
        plan = fixture()
        plan["model"]["methods"].clear()
        plan["steps"].clear()
        for name, args in examples():
            add_step(plan, name, name, args)
            if name in ("markov", "information"):
                plan["steps"][name]["states"] = ["A", "B"]
        self.assertEqual(len(plan["steps"]), 23)
        result = execute(plan)
        self.assertEqual({k: s["reason"] for k, s in result["steps"].items() if s["status"] != "ok"}, {})
