"""Keep the published reading paths in sync with the registry and the intake."""
import re
import unittest

from implementations.catalog import pages
from implementations.explore import explore
from implementations.registry import ROOT, read


class CatalogTests(unittest.TestCase):
    def test_directive_003_intake(self):
        inbox = (ROOT / "inbox/directive-003.md").read_text(encoding="utf-8")
        candidates = re.findall(r"^\| (MC-KN-\d{6}) \| ([^|]+?) \|", inbox, re.M)
        self.assertEqual(len(candidates), 30)
        self.assertEqual(len({key for key, _ in candidates}), 30)
        self.assertEqual(len({field for _, field in candidates}), 30)
        registered = {row["id"]: row for row in explore()}
        for key, field in candidates:
            with self.subTest(key=key):
                self.assertIn(key, registered)
                self.assertEqual(registered[key]["field"], field)
                self.assertTrue((ROOT / registered[key]["proof"]).is_file())
                record = read(ROOT / "knowledge/records" / (key + ".json"))
                evidence = read(ROOT / record["verification"]["record"])
                self.assertIn(key, evidence["target_ids"])
                self.assertEqual(evidence["result"], "pass")

    def test_reading_paths_match_data(self):
        outputs = pages()
        problems = read(ROOT / "knowledge/problems.json")
        self.assertEqual(set(outputs), {"index.md", "relations.md"} |
                         {f"problems/{key}.md" for key in problems})
        for name, body in outputs.items():
            path = ROOT / "knowledge" / name
            self.assertEqual(path.read_text(encoding="utf-8"), body, name)
        for row in explore():
            anchor = "relations.md#" + row["id"].lower()
            self.assertIn(anchor, outputs["index.md"])
            for key in problems:
                page = outputs[f"problems/{key}.md"]
                self.assertEqual(anchor in page, key in row["problems"], (anchor, key))

    def test_local_links_and_record_anchors(self):
        outputs = pages()
        for name, body in outputs.items():
            base = (ROOT / "knowledge" / name).parent
            for href in re.findall(r"\]\(([^)]+)\)", body):
                if href.startswith(("https://", "http://")):
                    continue
                path, _, anchor = href.partition("#")
                with self.subTest(page=name, link=href):
                    target = (base / path).resolve()
                    self.assertTrue(target.is_relative_to(ROOT))
                    self.assertTrue(target.is_file())
                    if anchor:
                        self.assertEqual(target, ROOT / "knowledge/relations.md")
                        self.assertEqual(outputs["relations.md"].count("## " + anchor.upper() + "\n"), 1)
