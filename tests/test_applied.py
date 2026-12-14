"""Exercise additional dispatch branches beyond the examples in the inventory."""
import json
import unittest
from jsonschema import ValidationError
from implementations.registry import ROOT, read, validate_schema
from implementations.service import handle, METHODS


class AppliedRequests(unittest.TestCase):
    def test_dispatch(self):
        g = {"a": {"b": 1}, "b": {"a": 1}}
        base = read(ROOT / "interfaces/examples/dijkstra.request.json")
        for method, data, field in [
            ("linear", dict(op="symmetric_eigen", a=[[2]]), "values"),
            ("linear", dict(op="general_eigen", a=[[2]]), "inverse"),
            ("linear", dict(op="condition", a=[[2]]), "condition"),
            ("sample", dict(x=[0, 1], confidence=.95, null_mean=1), "p_value"),
            ("sample", dict(x=[1, 3, 1], design=[[0], [1], [2]]), "leverage"),
            ("distribution", dict(model="normal", mean=0, sd=1, x=1), "density"),
            ("distribution", dict(model="poisson", rate=1, x=1), "mass"),
            ("distribution", dict(model="exponential", rate=1, x=1), "cdf"),
            ("centrality", dict(op="paths", graph=g), "betweenness"),
            ("centrality", dict(op="spectral", graph=g), "pagerank"),
            ("networks", dict(op="tree", graph=g), "weight"),
            ("networks", dict(op="routes", graph=g, source="a"), "paths"),
            ("networks", dict(op="flow", graph=g, source="a", sink="b"), "source_side"),
            ("networks", dict(op="bounded_route", graph=g, source="a", target="b", max_edges=1), "path"),
            ("optimization", dict(op="program", c=[1], a=[[-1]], b=[0], integer=[1]), "minimum"),
            ("optimization", dict(op="pareto", costs=[[1]], weights=[1]), "efficient"),
            ("optimization", dict(op="projected", q=[[1]], c=[0], lower=[0], upper=[1],
                                  x=[1], iterations=2), "stop"),
            ("differential", dict(op="local", function="exp", center=0, target=1, order=3,
                                  h=.1), "remainder_bound"),
            ("calculus", dict(op="interpolate", nodes=[1], values=[1], target=1), "value"),
            ("calculus", dict(op="newton", coefficients=[0, 1], initial=1, tolerance=.01,
                              iterations=2), "residual"),
            ("initial_value", dict(scheme="rk4", a=[[1]], b=[0], initial=[1], h=.1, steps=2), "states"),
            ("dynamics", dict(mode="continuous", rate=-1, offset=0, initial=1, steps=2), "stability"),
            ("game", dict(op="minimax", row=[[1]]), "gap"),
            ("information", dict(op="kl", p=[1], q=[1]), "bits"),
            ("markov", dict(op="walk", transition=[[1]], start=0, seed=1, steps=1), "trajectory"),
        ]:
            with self.subTest(method=method, field=field):
                response = handle(dict(base, method=method, data=data))
                self.assertEqual(response["status"], "ok", response)
                self.assertIn(field, response["result"])
                self.assertEqual(response["knowledge_ids"], [METHODS[method][0]])
                self.assertTrue(response["uncertainty"])
                json.dumps(response, allow_nan=False)

    def test_variant_arguments(self):
        base = read(ROOT / "interfaces/examples/dijkstra.request.json")
        for method, data in [
            ("calculus", dict(op="newton")),
            ("networks", dict(op="flow", graph={"x": {}})),
            ("sample", dict(x=[1, 2], confidence=.9)),
            ("distribution", dict(model="normal", x=2, rate=1)),
        ]:
            with self.subTest(method=method), self.assertRaises(ValidationError):
                validate_schema(dict(base, method=method, data=data), ROOT / "interfaces/request.schema.json")
