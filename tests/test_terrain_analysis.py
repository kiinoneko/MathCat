from copy import deepcopy
import unittest

from implementations.terrain.analysis import analyze, compare
from test_terrain_plan import scene
from test_terrain_feasible import row


class AnalysisTests(unittest.TestCase):
    def test_sensitivity(self):
        base = scene()
        alt = deepcopy(base)
        alt["space"]["axes"][0]["weight"] = 3
        result = compare(base, alt)
        self.assertEqual(result["baseline"]["space"]["points"]["first"]["weight_sensitivity"], [4.5, 8])
        self.assertEqual(result["points"]["first"]["value_delta"], 9)
        self.assertEqual(result["points"]["second"]["value_delta"], 0)
        self.assertEqual(result["distance_delta"][1][2], 3**0.5*3 - 3)
        self.assertEqual(result, compare(base, alt))

    def test_changes_and_point_alignment(self):
        base = scene()
        alt = deepcopy(base)
        alt["space"]["reference"]["values"] = [2, 1]
        alt["space"]["axes"][0]["normalization"]["span"] = 2
        alt["space"]["points"].reverse()
        alt["p"] = 1
        alt["constraints"] = [row("cap", [1, 0], 0.5)]
        s = compare(base, alt)
        self.assertEqual(set(s["changes"]), {"reference", "normalization", "constraints", "p"})
        self.assertEqual(s["points"]["first"]["feasible"], [True, False])
        self.assertEqual(s["representative_shift_raw"], [1, 1])
        self.assertEqual(s["distance_delta"][1][2], -1.5)

    def test_alternative_and_missing(self):
        base = scene()
        base["space"]["points"][0]["values"] = [None, "unknown"]
        alt = deepcopy(base)
        alt["field"].update(kind="quadratic", q=[[1, -2], [-2, 1]], c=[1, 1], offset=1)
        result = compare(base, alt)
        self.assertFalse(result["points"]["first"]["comparable"])
        self.assertIsNone(result["representative_shift_raw"])
        self.assertEqual(result["points"]["second"]["value_delta"], 5)
        self.assertIsNone(result["baseline"]["space"]["points"]["first"]["gradient"])
        alt["space"]["points"][1]["values"][0] = 1
        with self.assertRaises(ValueError):
            compare(base, alt)

    def test_exponential_and_partial(self):
        s = scene()
        s["field"].update(kind="affine_exp", a=[1, -1], offset=1)
        r = analyze(s)
        self.assertEqual(r["optimum"]["status"], "infimum_not_attained")
        self.assertEqual(r["space"]["points"]["first"]["hessian"], [[1, -1], [-1, 1]])
        s["field"]["a"] = [20, -1]
        r = analyze(s)
        self.assertEqual(r["execution"], "partial")
        self.assertIsNone(r["optimum"])
        self.assertIn("exponential", r["pipeline"]["steps"]["sample_0"]["reason"])
        self.assertEqual(r["pipeline"]["steps"]["sample_1"]["status"], "ok")

    def test_all_missing(self):
        s = scene()
        for point in s["space"]["points"]:
            point["values"][0] = None
        r = analyze(s)
        self.assertEqual(r["geometry"]["ids"], ["reference"])
        self.assertEqual(r["optimum"]["status"], "optimal")
        self.assertEqual(r["empirical_status"], "not_tested")
