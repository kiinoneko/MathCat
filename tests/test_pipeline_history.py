import hashlib
import io
import json
import subprocess
import unittest
from unittest.mock import patch

from implementations.pipeline.__main__ import main
from implementations.pipeline.engine import execute
from implementations.pipeline.history import digest
from implementations.registry import ROOT, validate_schema
from test_pipeline_engine import add_step, fixture


def cli(raw):
    stdin = io.TextIOWrapper(io.BytesIO(raw))
    with stdin, patch("sys.argv", ["pipeline"]), patch("sys.stdin", stdin), \
            patch("sys.stdout", io.StringIO()) as out, patch("sys.stderr", io.StringIO()) as err:
        return main(), out.getvalue(), err.getvalue()


class HistoryTests(unittest.TestCase):
    def test_seed_and_exact_replay(self):
        plan = fixture()
        add_step(plan, "simulation", "monte_carlo", dict(p=0.45, n=500, seed=123, epsilon=0.05))
        result = execute(plan)
        self.assertEqual(result["status"], "ok")
        validate_schema(result, ROOT / "interfaces/pipeline-result.schema.json")
        self.assertEqual(result["plan_sha256"], digest(plan))
        self.assertEqual(result["run_id"], plan["run_id"])
        self.assertEqual(result["model_id"], plan["model"]["id"])
        log = result["steps"]["simulation"]
        self.assertEqual(log["knowledge_id"], "MC-KN-000029")
        self.assertEqual(log["seed"], 123)
        self.assertEqual(log["verification_sha256"],
                         hashlib.sha256((ROOT / log["verification_record"]).read_bytes()).hexdigest())
        self.assertEqual(result, execute(result["plan"]))
        plan["steps"]["simulation"]["inputs"]["seed"]["value"] = 124
        self.assertNotEqual(digest(plan), result["plan_sha256"])
        self.assertEqual(result["plan"]["steps"]["simulation"]["inputs"]["seed"]["value"], 123)
        self.assertEqual(result["mathematical_review"], "not_assessed")
        self.assertEqual(result["empirical_review"], "not_assessed")
        if (ROOT / ".git").exists():
            head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
            self.assertEqual(result["environment"]["commit_sha"], head)

    def test_cli_partial_audit(self):
        plan = fixture()
        plan["steps"]["distance"]["inputs"]["y"]["value"] = [0]
        code, out, err = cli(json.dumps(plan).encode())
        self.assertEqual((code, err), (1, ""))
        result = json.loads(out)
        self.assertEqual(result["steps"]["distance"]["error_type"], "ValueError")
        self.assertEqual(result["steps"]["distance"]["outputs"], {})
        self.assertEqual(result["steps"]["sum"]["verification"],
                         ["verification/records/MC-VER-000002.json"])

    def test_reject_invalid_json_and_version(self):
        for raw in (b'{"a":0,"a":0}', b'{"bad":NaN}', b'{"bad":1e900}', b'{}', b'\xff',
                    json.dumps({**fixture(), "schema_version": "1.0.0"}).encode(),
                    b" " * 262145):
            code, out, err = cli(raw)
            self.assertEqual((code, out), (2, ""))
            self.assertEqual(json.loads(err)["status"], "invalid_input")
