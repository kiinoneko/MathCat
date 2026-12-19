from copy import deepcopy
import unittest

from implementations.attributes.analysis import analyze, compare
from implementations.attributes.bridge import connect, static_scene
from test_attributes_matrix import snapshot


def link():
    return dict(landscape=dict(id="MC-MOD-005511", purpose="test static coordinates", reference=[0],
                               reference_reason="centroid", weights=[1], distance_reason="equal axes",
                               field=dict(kind="diagonal", role="potential", sense="min", reason="test only"),
                               constraints=[]),
                evolution=dict(schema_version="0.1.0", id="MC-MOD-005512", run_id="trajectory",
                               purpose="test projection", mode="discrete", initial="p00",
                               time=dict(unit="step", start=0, step=1, steps=1),
                               law_basis=dict(kind="assumed", reason="known shift"),
                               rule=dict(kind="diagonal_map", rates=[1], offsets=[2])))


def series():
    a = snapshot([(-1,), (0,), (1,)])
    b = snapshot([(1,), (2,), (3,)])
    b["time"]["value"] = 1
    return a, b


class TerrainLinkTests(unittest.TestCase):
    def test_static_and_dynamic(self):
        report = compare(*series())
        r = connect(report, link())
        self.assertEqual(r["static"]["space"]["points"]["p00"]["z"], [-1])
        self.assertEqual(r["static"]["space"]["points"]["p00"]["value"], 0.5)
        self.assertEqual(r["dynamic"]["samples"][0]["z"], [-1])
        self.assertEqual(r["endpoint"]["modeled"], [1])
        self.assertEqual(r["endpoint"]["residual"], [0])
        self.assertEqual(r["frame_sha256"], report["frozen"]["frame_sha256"])
        self.assertEqual(r["dynamic"]["segments"][0]["pipeline"]["status"], "ok")

    def test_objective_separate(self):
        record = analyze(series()[0])
        first = link()["landscape"]
        second = deepcopy(first)
        second["field"].update(kind="quadratic", role="objective", q=[[4]], c=[0], offset=0)
        a, b = [connect(record, dict(landscape=p))["static"] for p in (first, second)]
        self.assertEqual(a["geometry"], b["geometry"])
        self.assertEqual(b["space"]["points"]["p00"]["value"], 2)
        self.assertIsNone(connect(record, dict(landscape=first))["dynamic"])
        del second["field"]
        with self.assertRaises(ValueError):
            static_scene(record, second)

    def test_invalid_link(self):
        report = compare(*series())
        for option in (dict(initial="missing"), dict(mode="markov"),
                       dict(time=dict(unit="step", start=0, steps=2, step=1))):
            spec = link()
            spec["evolution"].update(option)
            with self.assertRaises(ValueError):
                connect(report, spec)

    def test_static_budget(self):
        large = analyze(snapshot([(v,) for v in range(16)]))
        with self.assertRaises(ValueError):
            static_scene(large, link()["landscape"])
