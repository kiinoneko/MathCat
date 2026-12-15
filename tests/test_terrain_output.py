import json
import unittest
from copy import deepcopy

from jsonschema import ValidationError

from implementations.registry import ROOT, validate_schema
from implementations.terrain.__main__ import render
from test_terrain_plan import scene


class OutputTests(unittest.TestCase):
    def test_json_and_grid(self):
        s = scene()
        s["space"]["points"][0]["values"][0] = None
        output, code = render(json.dumps(s).encode())
        record = json.loads(output)
        points = record["space"]["points"]
        self.assertEqual(code, 0)
        self.assertEqual(points["second"]["role"], "grid")
        self.assertEqual(points["second"]["value"], 8)
        self.assertIsNone(points["first"]["value"])
        self.assertEqual(record["scene"], s)
        self.assertEqual(record["pipeline"]["plan"]["model"]["id"], s["id"])
        del points["second"]["hessian"]
        with self.assertRaises(ValidationError):
            validate_schema(record, ROOT / "interfaces/terrain-result.schema.json")

    def test_rejection(self):
        for raw in (b'{"id":0,"id":1}', b'{"a":NaN}', b' '*262145):
            with self.assertRaises(ValueError):
                render(raw)
        with self.assertRaises(ValueError):
            render(b"{}", paired=True)

    def test_comparison_and_partial(self):
        a = scene()
        b = deepcopy(a)
        b["space"]["axes"][0]["weight"] = 9
        output, code = render(json.dumps(dict(baseline=a, alternative=b)).encode(), paired=True)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(output)["points"]["first"]["value_delta"], 36)
        a["field"].update(kind="affine_exp", a=[30, 1], offset=0)
        output, code = render(json.dumps(a).encode())
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(output)["mathematical_status"], "not_checked")
