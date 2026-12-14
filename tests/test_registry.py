import copy
import shutil
import tempfile
import unittest
from pathlib import Path
from jsonschema import ValidationError
from implementations.registry import ROOT, read, validate_record, validate_repository, validate_schema
from implementations.render import render


class RegistryIntegrity(unittest.TestCase):
    def setUp(self):
        self.record = read(ROOT / "knowledge/records/MC-KN-000001.json")

    def test_registry_and_generated_views(self):
        self.assertGreaterEqual(validate_repository(), 3)
        for path in (ROOT / "knowledge/records").glob("*.json"):
            self.assertEqual((ROOT / f"knowledge/{path.stem}.md").read_text(), render(read(path)))

    def test_required_fields_and_no_unknown_fields(self):
        for field in self.record:
            with self.subTest(field=field):
                bad = copy.deepcopy(self.record)
                del bad[field]
                with self.assertRaises(ValidationError):
                    validate_schema(bad, ROOT / "governance/knowledge.schema.json")
        bad = dict(self.record, unsupported="field")
        with self.assertRaises(ValidationError):
            validate_record(bad)

    def test_false_verification_and_unknown_references_rejected(self):
        mutations = [
            lambda d: d["verification"].update(status="candidate"),
            lambda d: d["verification"].update(record=None),
            lambda d: d["classification"].update(msc2020=["99"]),
            lambda d: d["classification"].update(local=["MC-TAX-missing"]),
            lambda d: d["classification"].update(local=["MC-TAX-physics"]),
            lambda d: d.update(sources=["MC-SRC-999999"]),
            lambda d: d.update(related=["MC-KN-999999"]),
            lambda d: d["proof"].update(path="../outside.md"),
            lambda d: d["proof"].update(path="/etc/passwd"),
            lambda d: d["history"][0].update(date="2026-99-99"),
        ]
        for index, mutate in enumerate(mutations):
            with self.subTest(index=index):
                bad = copy.deepcopy(self.record)
                mutate(bad)
                with self.assertRaises((ValidationError, ValueError)):
                    validate_record(bad)

    def test_edit_after_verification_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns(".git", "__pycache__"))
            proof = root / self.record["proof"]["path"]
            proof.write_text(proof.read_text() + "\nUnreviewed change\n")
            with self.assertRaisesRegex(ValueError, "stale verification"):
                validate_record(self.record, root)


if __name__ == "__main__":
    unittest.main()
