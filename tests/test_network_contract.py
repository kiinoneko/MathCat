import unittest
from copy import deepcopy

from jsonschema import ValidationError

from implementations.network.contract import parse, validate


def series(ids="abcd", pairs=("ab", "bc"), directed=False, coverage="complete"):
    frame = dict(layer="links", time=0, directed=directed, coverage=coverage, source="fixture",
                 nodes=[dict(id=i, source="fixture:node") for i in ids],
                 edges=[dict(u=u, v=v, source="fixture:edge", status="present", cost=1,
                             strength=None) for u, v in pairs])
    return dict(schema_version="0.1.0", time_unit="step", strength_unit="score",
                cost_unit="tick", basis="simulated", frames=[frame])


class Contract(unittest.TestCase):
    def test_coverage(self):
        job = series(coverage="partial")
        f = validate(job)[0]
        self.assertEqual(f.status("b", "a"), "present")
        self.assertEqual(f.status("a", "c"), "unknown")
        job["frames"][0]["edges"][0].update(status="absent", cost=None)
        self.assertEqual(validate(job)[0].status("a", "b"), "absent")
        self.assertEqual(validate(series())[0].status("a", "c"), "absent")

    def test_identity(self):
        for job in [series("aab"), series(pairs=["aa"]), series(pairs=["ae"]),
                    series(pairs=["ab", "ba"]), series("abcdefghijklmnopq")]:
            with self.assertRaises((ValueError, ValidationError)):
                validate(job)
        validate(series(pairs=["ab", "ba"], directed=True))

    def test_weights_and_evidence(self):
        for change in [dict(cost=True), dict(cost=0), dict(strength=-1), dict(source=" "),
                       dict(status="unknown", cost=None), dict(status="absent"), dict(x=3)]:
            job = series()
            job["frames"][0]["edges"][0].update(change)
            with self.assertRaises((ValueError, ValidationError)):
                validate(job)

    def test_time_layer(self):
        job = series()
        job["frames"].append(deepcopy(job["frames"][0]))
        with self.assertRaises(ValueError):
            validate(job)
        job["frames"][1].update(time=1, directed=True)
        with self.assertRaises(ValueError):
            validate(job)

    def test_input(self):
        for raw in [b'{"x":2,"x":3}', b'NaN', b' ' * 262145]:
            with self.assertRaises(ValueError):
                parse(raw)
        job = series()
        job["frames"][0]["nodes"][0]["attributes"] = {"x": float("inf")}
        with self.assertRaises(ValueError):
            validate(job)
