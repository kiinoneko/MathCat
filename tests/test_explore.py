import copy
from graphlib import CycleError
import unittest
from unittest.mock import patch
from jsonschema import ValidationError
from implementations.explore import check_connections, explore, load_index
from implementations.registry import ROOT, read, validate_schema
from implementations.service import METHODS, handle


class SelectionTests(unittest.TestCase):
    def test_two_paths_by_problem_without_method_names(self):
        rows = explore("経路を探索する", implemented=True)
        self.assertEqual({r["method"] for r in rows}, {"networks", "dijkstra"})
        self.assertTrue(any("負の辺" in r["problems"]["path"] for r in rows))
        self.assertEqual(rows, explore("path", implemented=True))
        with self.assertRaises(ValueError):
            explore("missing")

    def test_derived_and_reverse_edges(self):
        parent, = explore(identifier="MC-KN-000001")
        child, = explore(identifier="MC-KN-000005")
        self.assertEqual(parent["derivations"][child["id"]], child["derived_from"][parent["id"]])
        self.assertTrue(parent["derivations"][child["id"]])
        self.assertEqual({r["id"] for r in explore(implemented=True)},
                         {v[0] for v in METHODS.values()})

    def test_invalid_graph(self):
        records, links = load_index()
        for kind, target, error in [("prerequisites", "MC-KN-000005", CycleError),
                                    ("generalizes", "MC-KN-999999", ValueError),
                                    ("derived_from", "MC-KN-000001", ValueError)]:
            broken = copy.deepcopy(links)
            broken["MC-KN-000001"][kind][target] = "invalid"
            with patch("implementations.explore.load_index", return_value=(records, broken)):
                with self.assertRaises(error):
                    check_connections()
        with patch("implementations.explore.load_index", return_value=(records, {})):
            with self.assertRaises(ValueError):
                check_connections()

    def test_theory_cannot_be_dispatched_or_disguise_a_callable(self):
        record = read(ROOT / "knowledge/records/MC-KN-000001.json")
        record["implementation"] = None
        schema = ROOT / "governance/knowledge.schema.json"
        with self.assertRaises(ValidationError):
            validate_schema(record, schema)
        record.update(schema_version="0.2.0",
                      examples=[dict(description="例", input="x=y=1", expected="等号")])
        validate_schema(record, schema)
        request = read(ROOT / "interfaces/examples/dijkstra.request.json")
        request["method"] = record["id"]
        self.assertEqual(handle(request)["status"], "unsupported_method")
        record["implementation"] = dict(path="fake", symbol="fake", method="fake")
        with self.assertRaises(ValidationError):
            validate_schema(record, schema)

    def test_broader_narrower_and_dependencies(self):
        entries = {row["id"]: row for row in explore()}
        self.assertIn("MC-KN-000026", entries["MC-KN-000005"]["generalizations"])
        self.assertIn("MC-MOD-000001", entries["MC-KN-000004"]["specializations"])
        self.assertIn("MC-KN-000025", entries["MC-KN-000023"]["derivations"])
        self.assertIn("MC-KN-000021", entries["MC-KN-000025"]["derived_from"])

    def test_problem_search_separates_population_from_estimation(self):
        rows = explore("uncertainty")
        self.assertIn("MC-KN-000027", {r["id"] for r in rows if r["method"] == "sample"})
        self.assertIn("probability", {r["method"] for r in rows})
        self.assertIn("MC-KN-000027", {r["id"] for r in explore(implemented=True)})
        self.assertTrue(all(explore(key) for key in read(ROOT / "knowledge/problems.json")))
