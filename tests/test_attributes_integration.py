"""Independent checks of the public JSON path, through the existing terrain engines."""
import json
import unittest

import numpy as np

from implementations.attributes.__main__ import render
from implementations.attributes.output import replay_input
from implementations.pipeline.engine import execute as run_plan
from implementations.registry import ROOT
from test_attributes_matrix import snapshot


def run_example(name):
    raw = (ROOT / f"models/attributes/{name}.json").read_bytes()
    record = json.loads(render(raw))
    if replay_input(record) != json.loads(raw):
        raise AssertionError("job did not round-trip")
    return record


class AttributeIntegration(unittest.TestCase):
    def test_quality_and_low_rank(self):
        result = run_example("quality")
        a = result["analysis"]
        m, r = a["matrix"], a["relations"]
        self.assertEqual(m["excluded"], ["p7", "p8"])
        self.assertEqual(m["active"], ["x", "y"])
        self.assertEqual(m["statistics"]["x"]["iqr_flags"], ["p6"])
        self.assertEqual(m["statistics"]["y"]["iqr_flags"], ["p6"])
        self.assertEqual(r["covariance"], [[123.5, -247, 0], [-247, 494, 0], [0, 0, 0]])
        self.assertEqual(r["correlation"][0], [1, -1, None])
        self.assertEqual(a["reduction"]["rank"], 1)
        np.testing.assert_allclose(a["reduction"]["restored"]["raw"], m["raw"], atol=1e-12)
        self.assertEqual(a["groups"]["kmeans"]["members"][1], ["p6"])
        self.assertEqual(result["views"][0]["points"][7]["status"]["y"], "unknown")
        self.assertIsNone(result["connection"])

    def test_assumptions_alone_change_partition(self):
        a = run_example("weights")["analysis"]
        for key in ("kmeans", "hierarchy"):
            self.assertEqual(a["baseline"]["groups"][key]["labels"], [0, 0, 1, 1])
            self.assertEqual(a["alternative"]["groups"][key]["labels"], [0, 1, 0, 1])
            self.assertEqual(len(a["partitions"][key]["changed_pairs"]), 4)
        np.testing.assert_allclose(a["discarded_fractions"], [0.1, 0.1])
        self.assertEqual(a["frozen"]["weighted_displacement"], [0]*4)
        self.assertEqual(a["baseline"]["empirical_status"], "not_tested")

    def test_frozen_time_to_terrain(self):
        r = run_example("timeline")
        a, b = r["views"]
        self.assertNotEqual(a["local_frame"], b["local_frame"])
        np.testing.assert_allclose([p["local_scores"] for p in b["points"]], [[-2], [0], [2]], atol=1e-12)
        np.testing.assert_allclose([p["baseline_scores"] for p in b["points"]], [[0], [2], [4]], atol=1e-12)
        c = r["connection"]
        self.assertEqual(c["frame_sha256"], r["baseline_frame"])
        self.assertAlmostEqual(c["static"]["space"]["points"]["p1"]["value"], 2)
        trajectory = c["dynamic"]["samples"]
        np.testing.assert_allclose([s["z"] for s in trajectory], [[-2], [-1], [0]], atol=1e-12)
        np.testing.assert_allclose(c["endpoint"]["residual"], [0], atol=1e-12)
        traces = [c["static"]["pipeline"], *[segment["pipeline"] for segment in c["dynamic"]["segments"]]]
        for trace in traces:
            self.assertEqual(run_plan(trace["plan"]), trace)

    def test_maximum_dimensions(self):
        s = snapshot([tuple(i*(j+1) for j in range(16)) for i in range(16)])
        raw = json.dumps(dict(schema_version="0.1.0", baseline=s)).encode()
        r = json.loads(render(raw))["analysis"]
        self.assertEqual(r["reduction"]["rank"], 1)
        self.assertTrue(r["relations"]["collinearity"]["sample_limited"])
        self.assertEqual(len(r["groups"]["geometry"]["distances"]), 16)
        self.assertEqual(len(r["reduction"]["svd"]["vt"]), 16)
