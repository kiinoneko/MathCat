"""Check both differential forms and every registered method via the exchange."""
from copy import deepcopy
import unittest

from implementations import service
from implementations.integration import adapter
from implementations.registry import ROOT, read
from test_integration_api import job, step


def sample(name):
    key = service.METHODS[name][0]
    return read(ROOT / f"knowledge/records/{key}.json")["examples"][0]


def request(name, data):
    return dict(schema_version="0.1.0", method=name, request_id="example-"+name, data=data,
                context=dict(purpose="exchange regression", assumptions=["synthetic example"],
                             data_basis="simulated", units={"input": "as registered"}))


def deliver(req):
    spec = job(example=step("method."+req["method"], req))
    message = adapter.pack(spec, req["data"], {"example": "unchanged example input"})
    response = adapter.serve(message)
    receipt = adapter.check(message, response)
    return receipt, response["report"]["steps"]["example"]


class ExchangeMethods(unittest.TestCase):
    def check_success(self, method, data, expected=None):
        req = request(method, data)
        original = deepcopy(req)
        direct = service.handle(req)
        self.assertEqual(direct["status"], "ok")
        receipt, item = deliver(req)
        self.assertTrue(receipt["compatible"])
        self.assertEqual(receipt["status"], "ok", item.get("reason"))
        self.assertTrue(item["called"])
        self.assertEqual(item["status"], "ok")
        self.assertEqual(item["result"], direct)
        if expected is not None:
            self.assertEqual(direct["result"], expected)
        self.assertEqual(req, original)

    def test_registered_methods(self):
        self.assertEqual(len(service.METHODS), 23)
        for name in sorted(service.METHODS):
            with self.subTest(method=name):
                case = sample(name)
                self.check_success(name, case["input"], case["expected"])

    def test_chain(self):
        case = sample("differential")
        self.assertNotIn("order", case["input"])
        self.check_success("differential", case["input"], case["expected"])

    def test_local_order_limits(self):
        for order in (0, 16):
            with self.subTest(order=order):
                self.check_success("differential", dict(op="local", function="sin", center=0,
                                                       target=1, h=0.01, order=order))

    def test_invalid_differential_forms(self):
        local = dict(op="local", function="sin", center=0, target=1, h=0.01)
        for data, error in ((dict(sample("differential")["input"], order=1), "ValidationError"),
                            (local, "ValidationError"), (dict(local, order=True), "ValidationError"),
                            (dict(local, order=-1), "ValueError"), (dict(local, order=17), "ValueError")):
            with self.subTest(data=data):
                req = request("differential", data)
                self.assertEqual(service.handle(req)["status"], "invalid_input")
                receipt, item = deliver(req)
                self.assertTrue(receipt["compatible"])
                self.assertEqual(receipt["status"], "failed")
                self.assertEqual(item["error_type"], error)
                self.assertNotIn("result", item)
                if data.get("order") == 17:
                    self.assertEqual(item["reason"], "derivative order limit exceeded")
