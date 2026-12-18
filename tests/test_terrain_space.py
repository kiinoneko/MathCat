import unittest

from jsonschema import ValidationError

from implementations.terrain.space import decode, prepare


def space():
    def axis(key, unit):
        return dict(key=key, meaning=key, unit=unit, kind="abstract", scale="ratio",
                    bounds=[None, None], basis=dict(kind="assumed", reason="synthetic"),
                    normalization=dict(mode="affine", origin=0, span=1, reason="unit scale"),
                    weight=1, weight_reason="equal in fixture")

    def point(x, y):
        return dict(axes=["u", "v"], units=["m", "s"], values=[x, y])

    return dict(target_set=dict(definition="states", unit_of_analysis="point", inclusion_rule="fixture"),
                dimension=2, axes=[axis("u", "m"), axis("v", "s")],
                reference=point(0, 0), reference_reason="origin for test",
                points=[dict(id="first", role="evaluation", **point(3, 4)),
                        dict(id="second", role="grid", **point(0, 4))])


class StateSpaceTests(unittest.TestCase):
    def test_affine_and_minmax(self):
        s = space()
        s["axes"][0].update(kind="physical", bounds=[0, 6], normalization=dict(mode="minmax", reason="range"))
        s["axes"][1]["normalization"].update(origin=1, span=3)
        actual = prepare(s)
        z = actual["points"]["first"]["z"]
        self.assertEqual(z, [0.5, 1])
        self.assertEqual(decode(z, actual["normalization"]), [3, 4])

    def test_missing_unknown_and_boundary(self):
        s = space()
        s["points"][0]["values"] = [None, "unknown"]
        s["axes"][1]["bounds"] = [0, 3]
        actual = prepare(s)
        self.assertEqual(actual["points"]["first"]["axis_status"], ["missing", "unknown"])
        self.assertEqual(actual["points"]["first"]["z"], [None, None])
        self.assertEqual(actual["points"]["second"]["axis_status"], ["present", "outside_domain"])
        self.assertTrue(actual["reference"]["usable"])

    def test_axis_and_unit_rejection(self):
        for change in (dict(axes=["v", "u"]), dict(values=[1]), dict(units=["cm", "s"]),
                       dict(values=[False, 0]), dict(values=[float("nan"), 1])):
            s = space()
            s["points"][0].update(change)
            with self.subTest(change=change), self.assertRaises((ValidationError, ValueError)):
                prepare(s)

    def test_invalid_axes(self):
        for change in (dict(scale="nominal"), dict(scale="ordinal"), dict(key="v"), dict(weight=-1),
                       dict(weight_reason=" "), dict(bounds=[2, 1]),
                       dict(normalization=dict(mode="minmax", reason="no bounds")),
                       dict(normalization=dict(mode="affine", origin=0, span=0, reason="bad"))):
            s = space()
            s["axes"][0].update(change)
            with self.subTest(change=change), self.assertRaises((ValidationError, ValueError)):
                prepare(s)

    def test_limits(self):
        s = space()
        for n in (3, 17):
            s["dimension"] = n
            with self.assertRaises((ValidationError, ValueError)):
                prepare(s)
        s = space()
        s["reference"]["values"][0] = "unknown"
        with self.assertRaises(ValueError):
            prepare(s)
