import unittest
from jsonschema import ValidationError

from implementations.integration.engine import HANDLERS, parse, run, search
from implementations.pipeline.history import digest
from implementations.registry import ROOT, read


def step(name,data):
    return dict(function=name,version="0.1.0",input=data)


def job(**steps):
    return dict(id="demo",purpose="test",schema_version="0.1.0",steps=steps,max_calls=8,
                source=dict(repository="fixture",revision="1",locator="row 1",basis="simulated"))


def path():
    return step("method.dijkstra",read(ROOT/"interfaces/examples/dijkstra.request.json"))


class API(unittest.TestCase):
    def test_discovery(self):
        self.assertIn("decision",search("最適化"))
        self.assertIn("method.dijkstra",search("DIJKSTRA"))
        self.assertEqual({k for k in search("") if "." not in k},HANDLERS.keys())

    def test_proof(self):
        j = job(route=path())
        r = run(j)
        self.assertEqual(r["request_sha256"],digest(j))
        self.assertEqual(r["source"],j["source"])
        item = r["steps"]["route"]
        self.assertEqual(item["status"],"ok")
        self.assertEqual(item["result_sha256"],digest(item["result"]))
        self.assertEqual(item["result"]["knowledge_ids"],["MC-ALG-000001"])

    def test_partial(self):
        bad = path()
        bad["input"]["method"]="linear"
        r = run(job(bad=bad,good=path()))
        self.assertEqual(r["status"],"partial")
        self.assertEqual(r["steps"]["bad"]["status"],"failed")
        self.assertEqual(r["steps"]["good"]["status"],"ok")

    def test_contract(self):
        for raw in (b'{"id":1,"id":2}',b'NaN',b' '*262145):
            with self.assertRaises(ValueError):
                parse(raw)
        for delta in (dict(function="eval"),dict(version="0.2.0"),dict(code="ignored")):
            with self.assertRaises((ValidationError,ValueError)):
                run(job(x=path()|delta))

    def test_model_only(self):
        m = read(ROOT/"models/examples/composite-model.json")
        self.assertFalse(run(job(m=step("model",m)))["steps"]["m"]["result"]["calculated"])
