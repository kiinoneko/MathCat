import copy
import json
import subprocess
import sys
import unittest
from unittest.mock import patch
from implementations.registry import ROOT, read, validate_schema
from implementations.service import handle, strict_loads


class ServiceContract(unittest.TestCase):
    def setUp(self):
        self.request = read(ROOT / "interfaces/examples/dijkstra.request.json")

    def test_documented_response_and_all_calculation_examples(self):
        self.assertEqual(handle(self.request), read(ROOT / "interfaces/examples/dijkstra.response.json"))
        for path in (ROOT / "knowledge/records").glob("*.json"):
            record = read(path)
            if record["implementation"] is None:
                self.assertEqual(record["schema_version"], "0.2.0")
                continue
            for example in record["examples"]:
                request = copy.deepcopy(self.request)
                request.update(method=record["implementation"]["symbol"], data=example["input"])
                response = handle(request)
                self.assertEqual(response["status"], "ok", response)
                self.assertEqual(response["result"], example["expected"])
                validate_schema(response, ROOT / "interfaces/response.schema.json")

    def test_invalid_requests(self):
        mutations = [
            lambda d: d.update(schema_version="99"),
            lambda d: d.update(extra="unsupported"),
            lambda d: d.pop("request_id"),
            lambda d: d["context"].pop("assumptions"),
            lambda d: d["data"]["graph"]["A"].update(B=-1),
            lambda d: d["data"]["graph"]["A"].update(B=True),
            lambda d: d["data"]["graph"]["A"].update(B=float("inf")),
            lambda d: d["data"].update(source="missing"),
            lambda d: d.update(method="cauchy_schwarz", data={"x":[1], "y":[1,2]}),
            lambda d: d.update(method="quadratic_potential", data={"x":[0], "center":[0], "weights":[0]}),
        ]
        for index, mutate in enumerate(mutations):
            with self.subTest(index=index):
                bad = copy.deepcopy(self.request)
                mutate(bad)
                response = handle(bad)
                self.assertEqual(response["status"], "invalid_input", response)
                self.assertIsNone(response["result"])
        self.assertEqual(handle([])["status"], "invalid_input")

    def test_unknown_method(self):
        self.request["method"] = "unimplemented"
        self.assertEqual(handle(self.request)["status"], "unsupported_method")

    def test_no_result_without_valid_verification(self):
        with patch("implementations.service.validate_record", side_effect=ValueError("stale verification")):
            response = handle(self.request)
        self.assertEqual(response["status"], "verification_failed")
        self.assertIsNone(response["result"])
        withdrawn = read(ROOT / "knowledge/records/MC-ALG-000001.json")
        withdrawn["verification"]["status"] = "withdrawn"
        with patch("implementations.service.read", return_value=withdrawn):
            self.assertEqual(handle(self.request)["status"], "verification_failed")

    def test_strict_json_parser(self):
        for text in ['{"x":1,"x":2}', '{"x":NaN}', '{"x":Infinity}', '{"x":-Infinity}', '{']:
            with self.subTest(text=text), self.assertRaises(ValueError):
                strict_loads(text)

    def test_cli_success_and_error_exit_codes(self):
        success = subprocess.run([sys.executable, "-m", "implementations.service"], input=json.dumps(self.request), text=True, capture_output=True, cwd=ROOT)
        self.assertEqual(success.returncode, 0, success.stderr)
        self.assertEqual(json.loads(success.stdout)["status"], "ok")
        for raw in ["{", '{"x":NaN}', '{"x":1,"x":2}']:
            result = subprocess.run([sys.executable, "-m", "implementations.service"], input=raw, text=True, capture_output=True, cwd=ROOT)
            self.assertEqual(result.returncode, 2, result.stderr)
            payload = json.loads(result.stdout)
            self.assertEqual(payload["status"], "invalid_input")
            validate_schema(payload, ROOT / "interfaces/response.schema.json")


if __name__ == "__main__":
    unittest.main()
