import json
import unittest
from jsonschema import ValidationError
from implementations.registry import ROOT, read, validate_schema
from implementations.service import handle


class ExtendedContract(unittest.TestCase):
    def test_additional_keys_rejected_by_schema(self):
        base = read(ROOT / "interfaces/examples/dijkstra.request.json")
        for path in (ROOT / "knowledge/records").glob("*.json"):
            rec = read(path)
            if rec["implementation"] is None:
                self.assertEqual(rec["schema_version"], "0.2.0")
                continue
            data = dict(rec["examples"][0]["input"], extra=0)
            request = dict(base, method=rec["implementation"]["symbol"], data=data)
            with self.subTest(method=request["method"]), self.assertRaises(ValidationError):
                validate_schema(request, ROOT / "interfaces/request.schema.json")

    def test_other_operations_through_service(self):
        base = read(ROOT / "interfaces/examples/dijkstra.request.json")
        for method, data in [
            ("linear", dict(op="eigen", a=[[0, -1], [1, 0]])),
            ("networks", dict(op="floyd_warshall", graph={"a": {"b": -1}, "b": {}})),
            ("calculus", dict(terms=[[1, 1, 2]], point=[1, 2], order=3)),
            ("probability", dict(op="bayes", prior=1, likelihood=1, false_positive=0)),
            ("optimization", dict(op="descent", q=[[2]], c=[1], x=[3], step=.5, iterations=2)),
            ("metrics", dict(op="axioms", table=[[0, 0], [0, 0]])),
        ]:
            with self.subTest(method=method):
                response = handle(dict(base, method=method, data=data))
                self.assertEqual(response["status"], "ok", response)
                json.dumps(response, allow_nan=False)
