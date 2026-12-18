import unittest

from jsonschema import ValidationError
from implementations.evolution.contract import prepare
from implementations.registry import ROOT, read


def example():
    scene = read(ROOT / "models/terrain/convex.json")
    scene["space"]["points"] = scene["space"]["points"][:1]
    basis = dict(kind="assumed", reason="架空の試験条件")
    return dict(schema_version="0.1.0", id="MC-MOD-005401", run_id="check",
                purpose="二次場の負勾配流", initial_basis=basis, law_basis=basis,
                mode="continuous", time=dict(start=0, step=0.25, steps=4, unit="s"),
                initial="probe", terrain=scene, scheme="rk4",
                rule=dict(kind="gradient", mobility=1, per="s"))


class ContractTests(unittest.TestCase):
    def test_reuse_space(self):
        times, phases = prepare(example())
        self.assertEqual(times, [0, .25, .5, .75, 1])
        self.assertEqual(phases[0]["initial"], [3, -1])

    def test_bad_time(self):
        for key, value in [("step", 0), ("start", 1e20), ("step", float("nan")),
                           ("steps", 51), ("steps", 1.0), ("unit", "ms")]:
            req = example()
            req["time"][key] = value
            with self.assertRaises((ValidationError, ValueError)):
                prepare(req)

    def test_bad_state_and_law(self):
        for patch in [dict(initial="missing"), dict(code="1+1"),
                      dict(rule=dict(kind="affine", per="s", a=[[1]], b=[2])),
                      dict(changes=[dict(at=4, reason="late", constraints=[])])]:
            with self.assertRaises((ValidationError, ValueError)):
                prepare({**example(), **patch})
        req = example()
        req["terrain"]["space"]["points"][0]["units"][1] = "m"
        with self.assertRaises(ValueError):
            prepare(req)
