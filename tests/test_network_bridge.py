import json
import unittest
from copy import deepcopy

from implementations.attributes.output import replay_input
from implementations.network.bridge import attribute_input, run, visualize
from implementations.registry import ROOT, read


class Bridge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.job = read(ROOT / "models/network/linked.json")
        cls.result = run(cls.job)

    def test_records(self):
        job = attribute_input(self.result)
        self.assertEqual(job, replay_input(self.result["linked"]))
        self.assertEqual(job["baseline"]["records"][2]["values"],
                         {"betweenness": 2/3, "out_degree": 1/2})
        self.assertEqual(job["alternative"]["records"][0]["values"],
                         {"betweenness": 1, "out_degree": 1})

    def test_fixed(self):
        link = self.result["linked"]
        conn = link["connection"]
        x = link["views"][0]["points"][0]["baseline_scores"]
        y = link["views"][1]["points"][0]["baseline_scores"]
        self.assertEqual(conn["static"]["space"]["points"]["a"]["z"], x)
        self.assertEqual(conn["dynamic"]["samples"][-1]["z"], x)
        self.assertAlmostEqual(conn["endpoint"]["residual"][0], y[0]-x[0])
        self.assertEqual(link["baseline_frame"], conn["frame_sha256"])

    def test_visual(self):
        for name in ["attributes", "terrain", "evolution", "overlay"]:
            doc = json.loads(visualize(self.result, name, ["json"])["json"])
            self.assertEqual(doc["target"], name)
            self.assertEqual(doc["source"]["locator"], self.result["job_sha256"])

    def test_reject(self):
        for change in [dict(times=[2,0]), dict(layer="bad"), dict(times=[0,3])]:
            job = deepcopy(self.job)
            job["bridge"].update(change)
            with self.assertRaises(ValueError):
                run(job)
        job = deepcopy(self.job)
        job["frames"][0]["coverage"] = "partial"
        with self.assertRaises(ValueError):
            run(job)
