from graphlib import TopologicalSorter
import unittest

from implementations.integration.catalog import PATH, build, encoded
from implementations.registry import ROOT


class Inventory(unittest.TestCase):
    def test_snapshot(self):
        self.assertEqual(PATH.read_text(encoding="utf-8"),encoded())
        self.assertEqual(build()["counts"],dict(knowledge=39,methods=23,modules=9,operations=26))

    def test_evidence(self):
        data = build()
        self.assertEqual(sum(k["status"]=="theory_only" and k["function"] is None
                             for k in data["knowledge"].values()),16)
        for key,entry in data["functions"].items():
            for field in ("verification","input","implementation","output"):
                if entry[field] is not None:
                    self.assertTrue((ROOT/entry[field]).exists(),(key,field))
            self.assertTrue(entry["conditions"] and entry["limitations"])

    def test_dependencies(self):
        entries = build()["functions"]
        graph = {k:v["dependencies"] for k,v in entries.items()}
        self.assertEqual(set(TopologicalSorter(graph).static_order()),set(entries))
        for k in build()["pipeline"]["methods"]:
            self.assertIn("method."+k,entries)
