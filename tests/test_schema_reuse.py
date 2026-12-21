"""Per-exchange schema checks. No persistent state or shared mutable cache."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from unittest.mock import patch

from jsonschema import Draft202012Validator as Validator, SchemaError, ValidationError

from implementations import registry, service
from implementations.integration import adapter
from test_exchange_methods import request, sample
from test_integration_api import job, path, step


def bundle(n=1):
    steps = {}
    for i in range(n):
        item = path()
        item["input"]["request_id"] = "case-" + str(i)
        item["input"]["data"]["graph"]["A"]["B"] = i
        steps["s"+str(i)] = item
    return (job(**steps), {k: s["input"]["data"] for k, s in steps.items()},
            {k: "same graph and source" for k in steps})


class LocalExchange(unittest.TestCase):
    def test_only_repeated_schema_checks_eliminated(self):
        args = bundle(8)
        plain = adapter.pack(*args)
        response = adapter.serve(plain)
        expected = (plain, response, adapter.check(plain, response))
        for reuse, n in ((False, 68), (True, 7), (True, 7)):
            calls = []
            original = Validator.validate

            def count(self, *pos, **kw):
                calls.append(1)
                return original(self, *pos, **kw)

            with patch.object(Validator, "check_schema", wraps=Validator.check_schema) as checks, \
                    patch.object(Validator, "validate", count):
                result = adapter.exchange(*args, reuse_schemas=reuse)
            self.assertEqual(result, expected)
            self.assertEqual((checks.call_count, len(calls)), (n, 68))
            self.assertEqual(response["report"]["calls"], 8)

    def test_partial_does_not_hide_invalid_sibling(self):
        spec, raw, mapping = bundle(2)
        spec["steps"]["s1"]["input"]["data"]["source"] = "unknown"
        normal = adapter.exchange(spec, raw, mapping)
        trial = adapter.exchange(spec, raw, mapping, reuse_schemas=True)
        self.assertEqual(normal, trial)
        self.assertEqual(trial[2]["status"], "partial")
        self.assertEqual(trial[1]["report"]["steps"]["s1"]["status"], "failed")

    def test_failures_do_not_escape_their_request(self):
        # Keep each state alive through the assertions to rule out object ID reuse.
        args = bundle()
        sync = Barrier(3, timeout=30)
        live = []
        serve = adapter._serve

        def intervene(message, state):
            self.assertEqual(len(state), 2)
            live.append(state)
            sync.wait()
            self.assertEqual(len(state), 2)
            if message["job"]["id"] == "bad":
                raise RuntimeError("interrupted")
            return serve(message, state)

        def lane(index):
            spec, raw, mapping = deepcopy(args)
            for attempt in range(2):
                broken = index == 0 and attempt == 0
                spec["id"] = "bad" if broken else "job"+str(index)
                if broken:
                    with self.assertRaisesRegex(RuntimeError, "interrupted"):
                        adapter.exchange(spec, raw, mapping, reuse_schemas=True)
                else:
                    q, r, receipt = adapter.exchange(spec, raw, mapping, reuse_schemas=True)
                    self.assertEqual(receipt["status"], "ok")
                    self.assertEqual(r["report"]["id"], spec["id"])
                    self.assertEqual(r["request_sha256"], q["sha256"])
                sync.wait()

        with patch.object(adapter, "_serve", intervene), ThreadPoolExecutor(3) as pool:
            list(pool.map(lane, range(3)))
        self.assertEqual(len({id(x) for x in live}), 6)
        self.assertTrue(all(not state for state in live))

    def test_bad_switch_and_extra_wire_fields(self):
        args = bundle()
        for value in (1, "true", None):
            with self.assertRaises(TypeError):
                adapter.exchange(*args, reuse_schemas=value)
        with self.assertRaises(TypeError):
            adapter.pack(*args, _checked={})
        with self.assertRaises(TypeError):
            adapter.check({}, {}, _checked={})

    def test_tampered_evidence_still_rejected(self):
        req, reply, _ = adapter.exchange(*bundle(), reuse_schemas=True)
        reply["report"]["steps"]["s0"]["verification_sha256"] = "0"*64
        reply["sha256"] = adapter.digest({k: v for k, v in reply.items() if k != "sha256"})
        with self.assertRaisesRegex(ValueError, "evidence mismatch"):
            adapter.check(req, reply)

    def test_all_methods_with_reuse(self):
        for name in sorted(service.METHODS):
            with self.subTest(name=name):
                case = sample(name)
                req = request(name, case["input"])
                args = (job(one=step("method."+name, req)), req["data"], {"one": "input"})
                _, response, receipt = adapter.exchange(*args, reuse_schemas=True)
                self.assertEqual(receipt["status"], "ok")
                self.assertEqual(response["report"]["steps"]["one"]["result"], service.handle(req))


class SchemaInvalidation(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.file = Path(temp.name)/"sample.json"
        self.file.write_bytes(b'{"type":"string"}')
        allowed = patch.object(registry, "_EXCHANGE_SCHEMAS", frozenset({self.file}))
        allowed.start()
        self.addCleanup(allowed.stop)
        self.state = {}

    def validate(self, value):
        registry.validate_schema(value, self.file, _checked=self.state)

    def test_same_size_and_timestamp(self):
        stamp = self.file.stat().st_mtime_ns
        self.validate("ok")
        self.file.write_bytes(b'{"type":"number"}')
        os.utime(self.file, ns=(stamp, stamp))
        with self.assertRaises(ValidationError):
            self.validate("ok")
        self.validate(1)

    def test_read_failure_never_leaves_last_success(self):
        for bad, error in ((None, FileNotFoundError), (b'{', json.JSONDecodeError),
                           (b'{"type":"bad"}', SchemaError), (b'\xff', UnicodeDecodeError)):
            self.file.write_bytes(b'{"type":"string"}')
            self.validate("ok")
            if bad is None:
                self.file.unlink()
            else:
                self.file.write_bytes(bad)
            for _ in range(2):
                with self.assertRaises(error):
                    self.validate("ok")
                self.assertFalse(self.state)
        self.file.write_bytes(b'{"type":"string"}')
        self.validate("restored")

    def test_format_and_instance_checks_remain_active(self):
        self.file.write_bytes(b'{"type":"string","format":"date"}')
        self.validate("2026-12-22")
        for value in ("invalid", True):
            with self.assertRaises(ValidationError):
                self.validate(value)

    def test_unlisted_schema_always_checked(self):
        other = self.file.with_name("other.json")
        other.write_bytes(self.file.read_bytes())
        with patch.object(Validator, "check_schema", wraps=Validator.check_schema) as calls:
            for _ in range(2):
                registry.validate_schema("ok", other, _checked=self.state)
            self.assertEqual(calls.call_count, 2)
        self.assertFalse(self.state)
