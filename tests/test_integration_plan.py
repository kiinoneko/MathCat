import unittest
from unittest.mock import patch

from implementations.integration.engine import run
from implementations.registry import ROOT, read
from test_integration_api import job, path, step


def reference(name):
    return read(ROOT/f"models/{name}.json")


def link(parent,port,**kw):
    return dict(port=port,reason="test",**{"from":parent},**kw)


class Plan(unittest.TestCase):
    def test_preflight(self):
        for after in (["absent"],["x"],["y"]):
            with patch("implementations.integration.engine.invoke") as call:
                with self.assertRaises(ValueError):
                    run(job(x=path()|dict(after=after),y=path()|dict(after=["x"])))
                call.assert_not_called()

    def test_pipeline(self):
        p = read(ROOT/"interfaces/examples/markov-entropy.pipeline.json")
        r = run(job(b=step("pipeline",p)))["steps"]["b"]
        self.assertEqual(r["status"],"ok")
        self.assertEqual(len(r["result"]["attempted"]),4)
        p["max_calls"] = 1
        r = run(job(b=step("pipeline",p),c=path()|dict(after=["b"])))
        self.assertEqual(r["steps"]["b"]["status"],"partial")
        self.assertEqual(r["steps"]["c"]["status"],"blocked")

    def test_branch(self):
        a = step("decision",reference("decision/portfolio"))
        b = path()|dict(when={"from":"a","feasible":False})
        r = run(job(a=a,b=b))
        self.assertEqual((r["steps"]["b"]["status"],r["calls"]),("skipped",1))
        b["when"]["feasible"]=True
        r = run(job(a=a,b=b)|dict(max_calls=1))
        self.assertEqual(r["steps"]["b"]["reason"],"call budget exhausted")

    def test_transfer(self):
        source = reference("decision/limits")
        links = source.pop("connections")
        h = dict(schema_version="0.1.0",purpose="test",sample=links["interval"]["sample"])
        e = dict(schema_version="0.1.0",baseline=links["attributes"])
        del source["model"]["choices"],source["model"]["constraints"][0]["rhs"]
        t = [link("e","choices"),link("h","low",constraint="length")]
        j = job(h=step("uncertainty",h),e=step("attributes",e),
                a=step("decision",source)|dict(transfers=t))
        r = run(j)
        self.assertEqual(r["order"][-1],"a")
        self.assertEqual(r["steps"]["a"]["result"]["solution"]["selected"],["p1","p3"])
        source["model"]["constraints"][0]["unit"]="s"
        self.assertEqual(run(j)["steps"]["a"]["status"],"failed")
        t.append(link("h","high",constraint="length"))
        with self.assertRaises(ValueError):
            run(j)

    def test_network(self):
        i = reference("decision/flow")
        g = i["allocation"].pop("network")
        r = run(job(g=step("network",g),i=step("decision",i)|dict(transfers=[link("g","capacity")])))
        self.assertEqual(r["steps"]["i"]["result"]["solution"]["value"],"5")

    def test_plot(self):
        v = dict(schema_version="0.1.0",target="terrain",source=dict(title="test",locator="test"),display={})
        j = job(c=step("terrain",reference("terrain/convex")),
                f=step("visualization",v)|dict(transfers=[link("c","plot")]))
        r = run(j)
        self.assertEqual(r["steps"]["f"]["result"]["data_sha256"],r["steps"]["c"]["result_sha256"])
        v["data"]={}
        self.assertEqual(run(j)["steps"]["f"]["status"],"failed")
