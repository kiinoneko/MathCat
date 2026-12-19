import unittest

from jsonschema import ValidationError
from implementations.attributes.matrix import prepare


def snapshot(rows=((1, 2), (2, 4), (3, 6))):
    keys = [f"x{i}" for i in range(len(rows[0]))]
    source = dict(title="synthetic fixture", locator="table 1")
    attrs = [dict(key=k, meaning=k, unit="m" if i == 0 else "s", scale="ratio",
                  weight=1, weight_reason="equal", source=source) for i, k in enumerate(keys)]
    return dict(schema_version="0.1.0", run_id="trial", purpose="test", population="objects",
                time=dict(value=0, unit="step"), basis="simulated", attributes=attrs,
                records=[dict(id=f"p{i:02}", source=source, values=dict(zip(keys, row))) for i, row in enumerate(rows)],
                settings=dict(missing="complete_cases", components=1, k=2, seed=7, reason="test"))


class MatrixTests(unittest.TestCase):
    def test_standardize(self):
        s = snapshot()
        s["attributes"][1]["scale"] = "interval"
        s["records"].reverse()
        m = prepare(s)
        self.assertEqual(m["units"], ["m", "s"])
        self.assertEqual(m["z"], [[-1, -1], [0, 0], [1, 1]])
        self.assertEqual(m["minmax"][1], [0.5, 0.5])
        self.assertEqual(m["statistics"]["x1"]["sd"], 2)

    def test_levels(self):
        for scale in ("nominal", "ordinal"):
            s = snapshot(((1, "a"), (2, "b"), (3, None)))
            s["attributes"][1].update(scale=scale, weight=None, levels=["a", "b"])
            m = prepare(s)
            self.assertEqual(m["active"], ["x0"])
            self.assertEqual(m["categories"]["p00"]["x1"], "a")
            self.assertEqual(m["excluded"], [])
            s["records"][0]["values"]["x1"] = 1
            with self.assertRaises(ValueError):
                prepare(s)

    def test_missing_unknown(self):
        s = snapshot(((None, 2), (1, 4), (2, "unknown"), (3, 6)))
        m = prepare(s)
        self.assertEqual(m["excluded"], ["p00", "p02"])
        self.assertEqual(m["statuses"]["p00"]["x0"], "missing")
        self.assertEqual(m["statuses"]["p02"]["x1"], "unknown")
        self.assertEqual(m["raw"], [[1, 4], [3, 6]])
        s["settings"]["missing"] = "reject"
        with self.assertRaises(ValueError):
            prepare(s)

    def test_flags(self):
        m = prepare(snapshot([(0, 9)]*4+[(100, 9)]))
        self.assertEqual(m["statistics"]["x0"]["iqr_flags"], ["p04"])
        self.assertEqual(m["active"], ["x0"])
        self.assertEqual(m["raw"][-1], [100, 9])
        self.assertEqual(prepare(snapshot(((1,), (1,))))["z"], [[], []])

    def test_reject(self):
        for x in (True, "2", float("inf"), 2**53+1, "unknown"):
            with self.assertRaises((ValueError, ValidationError)):
                prepare(snapshot(((0,), (x,))))
        for change in (dict(weight=0), dict(weight_reason=" "), dict(key="x1"), dict(source={})):
            s = snapshot()
            s["attributes"][0].update(change)
            with self.assertRaises((ValueError, ValidationError)):
                prepare(s)
        with self.assertRaises(ValidationError):
            prepare(snapshot([(1, 2)]*17))
