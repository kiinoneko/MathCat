import unittest
from unittest.mock import patch

from implementations.exact import column
from implementations.terrain.feasible import membership, optimize, region
from implementations.terrain.space import prepare
from test_terrain_space import space


def row(key, a, b, relation="le"):
    return dict(name=key, coefficients=a, rhs=b, relation=relation, reason="test")


def solve(s, constraints, field=None):
    p = prepare(s)
    return optimize(p, field or dict(kind="diagonal", sense="min"), region(s, p, constraints))


class ConstraintTests(unittest.TestCase):
    def test_feasible(self):
        s = space()
        rows = [row("sum", [1, 1], 1, "eq"), row("cap", [1, 0], 0.25)]
        r = solve(s, rows)
        self.assertTrue(r["global_guaranteed"])
        self.assertEqual(r["free_point"], [0, 0])
        self.assertEqual(r["point"]["exact_z"], ["1/4", "3/4"])
        self.assertEqual(r["multipliers"], {"sum": "-3/4", "cap": "1/2"})
        self.assertEqual(r["exact_value"], "5/16")
        point = membership(region(s, prepare(s), rows), column([1, 0]))
        self.assertEqual(point["violations"], ["cap"])
        self.assertEqual(point["tight"], ["sum"])

    def test_boxes_and_maximum(self):
        s = space()
        s["axes"][0].update(bounds=[-1, 2], normalization=dict(mode="minmax", reason="test"))
        s["reference"]["values"] = [2, 1]
        field = dict(kind="quadratic", q=[[-1, 0], [0, -2]], c=[1, 0], offset=3, sense="max")
        r = solve(s, [], field)
        self.assertEqual(r["point"]["raw"], [2, 1])
        self.assertEqual(r["point"]["tight"], ["high:u"])
        self.assertEqual(r["value"], 3)

    def test_empty(self):
        for rows in ([row("a", [1, 0], 0), row("b", [-1, 0], -1)],
                     [row("a", [1, 0], 0, "eq"), row("b", [2, 0], 1, "eq")]):
            self.assertEqual(solve(space(), rows)["status"], "infeasible")

    def test_unbounded_and_no_certificate(self):
        field = dict(kind="quadratic", q=[[0, 1], [1, 0]], c=[0, 0], offset=0, sense="min")
        self.assertEqual(solve(space(), [], field)["status"], "unbounded")
        r = solve(space(), [row("a", [1, 1], 1)], field)
        self.assertEqual(r["status"], "unresolved")
        self.assertFalse(r["global_guaranteed"])
        field["q"], field["c"] = [[1, 0], [0, 0]], [0, 1]
        self.assertEqual(solve(space(), [], field)["status"], "unbounded")
        field["c"] = [0, 0]
        self.assertEqual(solve(space(), [], field)["status"], "optimal")

    def test_limits(self):
        with patch("implementations.terrain.feasible.MAX_ACTIVE_SETS", 1):
            self.assertEqual(solve(space(), [row("a", [1, 1], -1)])["reason"], "active_set_limit")
        for rows in ([row("a", [1], 0)], [row("a", [1, 0], 1)]*2):
            with self.assertRaises(ValueError):
                solve(space(), rows)

    def test_unbounded_ray_with_constraints(self):
        field = dict(kind="quadratic", q=[[2, 0], [0, 0]], c=[0, -2], offset=0, sense="min")
        rows = [row("start", [0, -1], -1), row("fixed", [1, 0], 3, "eq")]
        r = solve(space(), rows, field)
        self.assertEqual(r["status"], "unbounded")
        self.assertEqual(r["feasible_witness"], ["3", "1"])
        self.assertEqual(r["ray"], ["0", "1/2"])
        r = solve(space(), rows+[row("stop", [0, 1], 6)], field)
        self.assertEqual(r["status"], "optimal")
        self.assertEqual(r["point"]["z"], [3, 6])
        self.assertEqual(r["value"], -3)
