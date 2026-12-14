import unittest
from implementations.registry import ROOT, read


class FormulaIntegrity(unittest.TestCase):
    def test_display_math_is_not_split_across_entries(self):
        for path in (ROOT / "knowledge/records").glob("*.json"):
            for formula in read(path)["formulas"]:
                with self.subTest(record=path.stem, formula=formula):
                    self.assertFalse(formula.rstrip().endswith("\\"))
                    depth = 0
                    for char in formula.replace(r"\{", "").replace(r"\}", ""):
                        depth += (char == "{") - (char == "}")
                        self.assertGreaterEqual(depth, 0)
                    self.assertEqual(depth, 0)
                    for opening, closing in [(r"\lVert", r"\rVert"), (r"\lvert", r"\rvert"),
                                             (r"\left", r"\right")]:
                        self.assertEqual(formula.count(opening), formula.count(closing))
