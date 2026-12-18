import json
import unittest

from implementations.evolution.__main__ import render
from implementations.pipeline.control import MAX_BYTES
from implementations.pipeline.history import digest
from test_evolution_contract import example
from test_evolution_discrete import discrete, stochastic


class OutputTests(unittest.TestCase):
    def test_roundtrip(self):
        for req in [example(), discrete(), stochastic([[.5, .5], [0, 1]])]:
            out = json.loads(render(json.dumps(req).encode()))
            self.assertEqual(out["request_sha256"], digest(out["request"]))
            self.assertEqual(out["request"], req)
            self.assertEqual(out["empirical_status"], "not_tested")
            self.assertEqual(len(out["samples"]), 5)
            record = out["segments"][0]["pipeline"]
            self.assertEqual(record["plan_sha256"], digest(record["plan"]))
            self.assertEqual(record["status"], "ok")

    def test_bad_json(self):
        for raw in [b'{"x":1,"x":0}', b'{"x":NaN}', b' '* (MAX_BYTES+1), b'\xff']:
            with self.assertRaises(ValueError):
                render(raw)

    def test_overflow(self):
        req = example()
        req["rule"]["mobility"] = 1e29
        with self.assertRaises(ValueError):
            render(json.dumps(req).encode())
