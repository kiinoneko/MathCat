import unittest

from jsonschema import ValidationError

from implementations.uncertainty.contract import parse, validate


def study(values=(1, 2, 3), **changes):
    sample = dict(population="synthetic population", unit="m", conditions="one per unit",
                  source="synthetic:series", basis="simulated", design="iid",
                  bias="assumed_absent", missing="reject",
                  measurement=dict(sd=None, reason="unknown"), reason="test assumptions",
                  model="normal", rows=[dict(id=f"r{i}", value=x, source=f"fixture {i}")
                                        for i,x in enumerate(values)])
    return dict(schema_version="0.1.0", purpose="verification", sample=sample | changes)


class Contract(unittest.TestCase):
    def test_missing(self):
        s = validate(study([1,None,0], missing="mcar"))
        self.assertEqual(s["values"], [1,0])
        self.assertEqual(s["missing_ids"], ["r1"])
        self.assertIsNone(s["measurement"]["sd"])

    def test_design(self):
        for x in [dict(design="dependent"),dict(design="unknown"),dict(bias="suspected"),
                  dict(bias="unknown"),dict(basis="estimated")]:
            with self.assertRaises(ValueError):
                validate(study(**x))
            self.assertTrue(validate(study(model="descriptive", **x))["inference_blockers"])

    def test_missing_gate(self):
        for policy in ["reject", "unknown"]:
            with self.assertRaises(ValueError):
                validate(study([1,2,None],missing=policy))
        with self.assertRaises(ValueError):
            validate(study([None],missing="mcar"))

    def test_types(self):
        for job in [study([False]),study([float("inf")]),study(source=" "),
                    study(measurement={"sd":-1,"reason":"x"}),study(range(513))]:
            with self.assertRaises((ValueError, ValidationError)):
                validate(job)

    def test_identity(self):
        job = study()
        job["sample"]["rows"][1]["id"] = "r0"
        with self.assertRaises(ValueError):
            validate(job)
        for raw in [b'NaN', b'{"a":1,"a":1}', b' '*262145]:
            with self.assertRaises(ValueError):
                parse(raw)
