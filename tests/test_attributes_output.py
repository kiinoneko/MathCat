import json
import unittest

from jsonschema import ValidationError
from implementations.attributes.__main__ import render
from implementations.attributes.output import execute, replay_input
from implementations.registry import ROOT, validate_schema
from test_attributes_bridge import series, link
from test_attributes_matrix import snapshot


def job(s):
    return dict(schema_version="0.1.0", baseline=s)


class AttributeOutputs(unittest.TestCase):
    def test_view_and_digest(self):
        request = job(snapshot([(1,), (2,), (None,), (3,)]))
        result = json.loads(render(json.dumps(request).encode()))
        self.assertEqual(replay_input(result), request)
        view = result["views"][0]
        self.assertEqual(view["local_frame"], result["baseline_frame"])
        self.assertIsNone(view["points"][2]["local_scores"])
        self.assertIsNone(view["points"][2]["labels"]["kmeans"])
        result["analysis"]["request"]["settings"]["seed"] = 1
        with self.assertRaises(ValueError):
            replay_input(result)
        del view["points"][0]["baseline_scores"]
        with self.assertRaises(ValidationError):
            validate_schema(result, ROOT / "interfaces/attributes-result.schema.json")

    def test_frozen_and_local_scores(self):
        a, b = series()
        request = dict(job(a), alternative=b)
        out = execute(request)
        self.assertEqual(replay_input(out), request)
        first = out["views"][1]["points"][0]
        self.assertEqual(first["local_scores"], [-1])
        self.assertEqual(first["baseline_scores"], [1])
        self.assertNotEqual(out["views"][1]["local_frame"], out["baseline_frame"])

    def test_constant_and_disjoint(self):
        a = snapshot([(1,), (1,)])
        report = execute(job(a))
        self.assertIsNone(report["baseline_frame"])
        self.assertEqual(report["analysis"]["groups"]["status"], "no_variation")
        b = snapshot()
        for p in b["records"]:
            p["id"] += "_other"
        r = execute(dict(job(snapshot()), alternative=b))
        self.assertEqual(r["analysis"]["ids"], [])
        self.assertIsNone(r["views"][1]["points"][0]["baseline_scores"])

    def test_rejections(self):
        for raw in (b'{"x":1,"x":2}', b'{"x":NaN}', b' '*262145):
            with self.assertRaises(ValueError):
                render(raw)
        for request in (dict(job(snapshot()), script="1+1"), dict(job(snapshot()), connection=link())):
            with self.assertRaises(ValidationError):
                execute(request)
