import unittest
from dataclasses import replace

from jsonschema import Draft202012Validator
from implementations.pipeline.contracts import CONTRACTS, Port, catalog, check, compatible, ports
from implementations.registry import ROOT, read
from implementations.service import METHODS, handle


def examples():
    for name, spec in CONTRACTS.items():
        key = METHODS[name][0]
        data = read(ROOT / f"knowledge/records/{key}.json")["examples"][0]["input"]
        data = {
            "probability": dict(prior=0.5, likelihood=0.8, false_positive=0.1),
            "linear": dict(x=[1, 2], y=[3, 4]),
            "information": dict(joint=[[0.5], [0.5]]),
            "optimization": dict(q=[[2]], c=[1], x=[0]),
            "calculus": dict(nodes=[1, 2], values=[3, 4], target=1.5),
            "differential": dict(center=0, target=1, order=2, h=0.01),
        }.get(name, data)
        yield name, {k: data[k] for k in spec.inputs}


class Contracts(unittest.TestCase):
    def test_schema_and_inventory(self):
        Draft202012Validator.check_schema(read(ROOT / "interfaces/pipeline.schema.json"))
        self.assertEqual(set(catalog()["methods"]), set(METHODS))
        for spec in catalog()["methods"].values():
            self.assertTrue((ROOT / spec["verification"]).is_file())
            self.assertTrue(spec["conditions"] and spec["limitations"] and spec["precision"])

    def test_every_profile_against_existing_service(self):
        for name, data in examples():
            with self.subTest(name=name):
                states = ["A", "B"] if name in {"markov", "information"} else []
                inputs, outputs = ports(name, states=states)
                sizes = {}
                for k, port in inputs.items():
                    check(port, data[k], sizes)
                response = handle(dict(
                    schema_version="0.1.0", request_id="test", method=name,
                    data={**data, **CONTRACTS[name].fixed},
                    context=dict(purpose="test", assumptions=["fixture"], data_basis="simulated", units={})))
                self.assertEqual(response["status"], "ok", response["errors"])
                for k, port in outputs.items():
                    check(port, response["result"][k], sizes)

    def test_dimensions_domain_and_units(self):
        vector = Port(shape=("n",))
        sizes = {}
        check(vector, [1, 2], sizes)
        with self.assertRaises(ValueError):
            check(vector, [2], sizes)
        for change in (dict(dtype="integer"), dict(domain="probability"), dict(scale="nominal"),
                       dict(shape=("n", 1)), dict(unit="m"), dict(states=("b", "a"))):
            with self.assertRaises(ValueError):
                compatible(vector, replace(vector, **change))
        for method, unit in (("unknown", "1"), ("linear", "kg"), ("markov", "m")):
            with self.assertRaises(ValueError):
                ports(method, unit)

    def test_probability_axes(self):
        inputs, _ = ports("markov", states=["A", "B"])
        for key, bad in (("transition", [[0.5, 0.5], [1]]), ("initial", [1.0]),
                         ("initial", [0.5, 0.6]), ("initial", [-1, 2]), ("initial", [True, False])):
            with self.assertRaises(ValueError):
                check(inputs[key], bad, {})
        with self.assertRaises(ValueError):
            ports("markov", states=["A", "A"])
