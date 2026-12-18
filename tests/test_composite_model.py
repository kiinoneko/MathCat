"""Contract tests for model descriptions. No analysis is run here."""
import io
import json
import unittest
from copy import deepcopy
from graphlib import CycleError
from unittest.mock import patch

from jsonschema import Draft202012Validator, ValidationError

from implementations.composite_model import main, validate_model
from implementations.registry import ROOT, read


EXAMPLE = ROOT / "models/examples/composite-model.json"
SCHEMA = ROOT / "governance/composite-model.schema.json"


class ModelSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        schema = read(SCHEMA)
        Draft202012Validator.check_schema(schema)
        cls.validator = Draft202012Validator(schema)
        cls.model = read(EXAMPLE)

    def reject(self, value):
        with self.assertRaises(ValidationError):
            self.validator.validate(value)

    def test_example_and_required_sections(self):
        self.validator.validate(self.model)
        for key in self.model:
            with self.subTest(missing=key):
                self.reject({k: v for k, v in self.model.items() if k != key})

    def test_version_ids_and_empty_sections(self):
        for key, value in (("schema_version", "2.0.0"), ("id", "MC-KN-000002"),
                           ("id", "MC-MOD-12"), ("name", " "), ("purpose", "\n"),
                           ("target_set", {}), ("state_variables", {}),
                           ("methods", {"one": self.model["methods"]["advance"]}),
                           ("constraints", []), ("error_sources", [""]),
                           ("uncertainty", ["\t"]), ("limitations", ["a", "a"]),
                           ("execute", "unsupported")):
            with self.subTest(key=key, value=value):
                self.reject({**self.model, key: value})

    def test_units_scales_and_domains(self):
        for group, name in (("state_variables", "p"), ("parameters", "initial")):
            for key in ("meaning", "unit", "scale", "domain", "basis"):
                with self.subTest(group=group, key=key):
                    value = deepcopy(self.model)
                    del value[group][name][key]
                    self.reject(value)
        value = deepcopy(self.model)
        value["state_variables"]["p"]["scale"] = "arbitrary"
        self.reject(value)

    def test_provenance_requires_specific_evidence(self):
        for basis in ({"kind": "defined", "reason": "定義"},
                      {"kind": "assumed", "reason": "境界例"},
                      {"kind": "observed", "source": "fixture", "locator": "row 1", "procedure": "計数"},
                      {"kind": "estimated", "source": "fixture", "locator": "rows 1-5",
                       "estimator": "標本比率", "uncertainty": "標本数が少ない"}):
            model = deepcopy(self.model)
            p = model["state_variables"]["p"]
            p["basis"] = basis
            self.validator.validate(model)
            for key in basis:
                with self.subTest(kind=basis["kind"], missing=key):
                    p["basis"] = {k: v for k, v in basis.items() if k != key}
                    self.reject(model)
            p["basis"] = {**basis, "extra": "not allowed"}
            self.reject(model)
        p["basis"] = {"kind": "assumed", "reason": "仮定", "source": "fixture"}
        self.reject(model)

    def test_unknown_does_not_supply_a_value(self):
        model = deepcopy(self.model)
        p = model["parameters"]["transition"]
        p["value"] = None
        self.reject(model)
        p["basis"] = {"kind": "unknown", "reason": "観測なし"}
        self.validator.validate(model)
        p["value"] = 0
        self.reject(model)
        del p["value"]
        self.reject(model)

    def test_empirical_claim_requires_evidence(self):
        model = deepcopy(self.model)
        verification = model["verification"]
        for status in ("supported", "refuted"):
            verification["empirical_status"] = status
            self.reject(model)
            verification["evidence"] = ["fixture: test only"]
            self.validator.validate(model)
            verification["empirical_status"] = "not_tested"
            self.reject(model)
            del verification["evidence"]

    def test_method_declarations_are_closed(self):
        for key, value in (("knowledge_id", "MC-KN-000031\n"), ("method", "run()"),
                           ("role", ""), ("conditions", []), ("quantities", ["p", "p"]),
                           ("depends_on", {"advance": ""}), ("code", "unused")):
            with self.subTest(key=key):
                model = deepcopy(self.model)
                model["methods"]["entropy"][key] = value
                self.reject(model)

    def test_terrain_describes_information_loss_and_alternatives(self):
        fields = ("coordinates", "relations", "distance", "potential", "time",
                  "sensitivity", "alternatives", "information_loss")
        terrain = dict.fromkeys(fields, "テスト用説明")
        self.validator.validate({**self.model, "terrain": terrain})
        for key in fields:
            with self.subTest(key=key):
                self.reject({**self.model, "terrain": {k: v for k, v in terrain.items() if k != key}})


class ModelReferenceTests(unittest.TestCase):
    def setUp(self):
        self.model = read(EXAMPLE)
        self.advance = self.model["methods"]["advance"]
        self.entropy = self.model["methods"]["entropy"]

    def test_example_and_existing_id(self):
        validate_model(self.model)
        self.model["id"] = "MC-MOD-000001"
        with self.assertRaisesRegex(ValueError, "already registered"):
            validate_model(self.model, new=True)

    def test_unknown_and_ambiguous_quantities(self):
        self.advance["quantities"].append("typo")
        with self.assertRaisesRegex(ValueError, "unknown quantities"):
            validate_model(self.model)
        self.model["parameters"]["p"] = self.model["parameters"]["initial"]
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            validate_model(self.model)

    def test_missing_self_and_cyclic_references(self):
        for key in ("missing", "advance"):
            self.advance["depends_on"] = {key: "入力の根拠"}
            with self.assertRaisesRegex(ValueError, "invalid dependency"):
                validate_model(self.model)
        self.advance["depends_on"] = {"entropy": "循環例"}
        with self.assertRaises(CycleError):
            validate_model(self.model)

    def test_missing_or_self_citation(self):
        for key in ("MC-KN-999999", self.model["id"]):
            self.advance["knowledge_id"] = key
            with self.assertRaisesRegex(ValueError, "unknown knowledge|cite itself"):
                validate_model(self.model)

    def test_unverified_and_missing_evidence(self):
        record = read(ROOT / "knowledge/records/MC-KN-000031.json")
        with patch("implementations.composite_model.read", return_value=record):
            record["verification"]["status"] = "withdrawn"
            with self.assertRaisesRegex(ValueError, "unverified"):
                validate_model(self.model)
            record["verification"]["status"] = "verified"
            record["verification"]["record"] = "verification/records/MC-VER-999999.json"
            with self.assertRaisesRegex(ValueError, "missing or unsafe path"):
                validate_model(self.model)

    def test_method_mismatch_and_theory_only(self):
        for method in ("markov", "unsupported", None):
            self.entropy["method"] = method
            with self.assertRaisesRegex(ValueError, "method does not match"):
                validate_model(self.model)
        self.entropy["knowledge_id"] = "MC-KN-000008"
        validate_model(self.model)
        self.entropy["method"] = "information"
        with self.assertRaisesRegex(ValueError, "method does not match"):
            validate_model(self.model)

    def test_cli_rejects_duplicate_keys_and_nonfinite_values(self):
        raw = json.dumps(self.model)
        cases = [raw.replace("{", '{"id": "MC-MOD-000002",', 1)]
        for token in ("NaN", "Infinity", "-Infinity", "1e500"):
            cases.append(raw.replace('"(1, 0)"', token))
        for data in cases:
            with self.subTest(data=data[:55]), patch("sys.argv", ["check"]), \
                    patch("sys.stdin", io.StringIO(data)), patch("sys.stderr", io.StringIO()):
                self.assertEqual(main(), 2)
