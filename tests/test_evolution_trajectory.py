import unittest

from implementations.evolution.contract import prepare
from implementations.evolution.trajectory import trajectory
from test_evolution_contract import example
from test_evolution_discrete import discrete


def cap(b):
    return dict(name="cap", relation="le", coefficients=[1, 0], rhs=b, reason="試験上限")


def moving():
    req = example()
    req["rule"] = dict(kind="affine", per="s", a=[[0, 0], [0, 0]], b=[1, 0])
    req["terrain"]["constraints"] = [cap(3.375)]
    field = dict(kind="quadratic", role="potential", sense="min", reason="断面を変更",
                 q=[[2, 0], [0, 4]], c=[-2, 0], offset=10)
    req["changes"] = [dict(at=2, field=field, constraints=[cap(4)], reason="上限を緩和",
                           rule=dict(kind="gradient", mobility=1, per="s"))]
    return req


class TrajectoryTests(unittest.TestCase):
    def test_split(self):
        req = moving()
        samples, segments = trajectory(req, *prepare(req))
        self.assertEqual(len(samples), 5)
        self.assertEqual(len(segments), 2)
        at = samples[2]
        self.assertEqual(at["z"], [3.5, -1])
        self.assertEqual(at["field"]["vector"], [-3, 12])
        self.assertEqual(at["terrain_delta"], 5)
        self.assertEqual(at["boundary_events"][0]["chord_fraction"], .5)
        self.assertFalse(at["before_change"]["feasible"])
        self.assertTrue(at["constraints"]["feasible"])
        self.assertFalse(at["sampled_path_feasible"])
        for prev, now in zip(samples, samples[1:]):
            self.assertAlmostEqual(now["potential"]-prev["potential"],
                                   now["motion_delta"]+now["terrain_delta"])

    def test_constraints_only(self):
        req = discrete()
        req["changes"] = [dict(at=1, reason="境界", constraints=[cap(2.5)]),
                          dict(at=2, reason="縮小", constraints=[cap(2)])]
        samples, _ = trajectory(req, *prepare(req))
        self.assertEqual(samples[1]["constraints"]["tight"], ["cap"])
        self.assertEqual(samples[2]["boundary_events"][0]["kind"], "depart")
        self.assertTrue(samples[2]["before_change"]["feasible"])
        self.assertFalse(samples[2]["constraints"]["feasible"])
        self.assertEqual(samples[2]["terrain_delta"], 0)

    def test_unordered(self):
        req = moving()
        req["changes"] *= 2
        with self.assertRaises(ValueError):
            prepare(req)
