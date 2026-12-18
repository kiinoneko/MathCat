import math
import unittest

from implementations.metrics import metrics
from implementations.pipeline.engine import execute
from implementations.terrain.distances import distance_table, geometry_inputs, neighborhood
from implementations.terrain.space import prepare
from test_pipeline_engine import fixture
from test_terrain_space import space


class DistanceTests(unittest.TestCase):
    def test_existing_metrics_and_axioms(self):
        for p, expected in ((1, 7), (2, 5), (3, 91**(1/3))):
            data = distance_table([[0, 0], [3, 4], [0, 4]], [1, 1], p)
            d = data["distances"]
            self.assertAlmostEqual(d[0][1], expected)
            self.assertEqual(d[1][0], d[0][1])
            self.assertTrue(data["metric"] and data["sample_separates"])
            for i in range(3):
                self.assertEqual(d[i][i], 0)
                for j in range(3):
                    for k in range(3):
                        self.assertLessEqual(d[i][k], d[i][j]+d[j][k]+1e-12)
                        self.assertGreaterEqual(d[i][k], 0)
            if p < 3:
                result = metrics(("manhattan", "euclidean")[p-1], x=[0, 0], y=[3, 4])
                self.assertEqual(float(result["distance"]), d[0][1])

    def test_zero_weights_and_labels(self):
        z = distance_table([[0, 0], [1, 0], [1, 1]], [0, 2], 2)
        self.assertFalse(z["metric"] or z["sample_separates"])
        self.assertEqual(z["similarities"][0][1], 1)
        self.assertAlmostEqual(z["distances"][1][2], math.sqrt(2))
        for p, w in ((0, [1]), (33, [1]), (1.5, [1]), (1, [-1]), (1, [1, 2])):
            with self.assertRaises(ValueError):
                distance_table([[0]], w, p)

    def test_neighbors_and_missing(self):
        s = space()
        ids, data = geometry_inputs(prepare(s), 2)
        result = neighborhood(ids, distance_table(**data))
        self.assertEqual(result["to_reference"]["first"], 5)
        self.assertEqual(result["nearest"]["first"], ["second"])
        s["points"][0]["values"][0] = None
        ids, data = geometry_inputs(prepare(s), 2)
        self.assertEqual(neighborhood(ids, distance_table(**data))["nearest"], {"second": []})

    def test_pipeline_selection(self):
        plan = fixture()
        entry = plan["steps"]["distance"]
        entry.pop("unit")
        entry.update(profile="weighted_distances", after=["sum"],
                     inputs={k: {"value": v} for k, v in geometry_inputs(prepare(space()), 2)[1].items()})
        result = execute(plan)
        self.assertEqual(result["steps"]["distance"]["outputs"]["distances"][0][1], 5)
        entry["unit"] = "s"
        with self.assertRaises(ValueError):
            execute(plan)
        del entry["unit"]
        entry["profile"] = "other"
        with self.assertRaises(ValueError):
            execute(plan)
