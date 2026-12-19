import unittest
from io import BytesIO

from PIL import Image

from implementations.decision.analysis import run
from implementations.pipeline.history import digest
from implementations.registry import ROOT, read
from implementations.visualization.decision import png
from test_decision_allocation import transport
from test_decision_contract import job, model, row
from test_decision_frontier import table


def linked(m, **parts):
    return run(job(m) | dict(connections=dict(reason="test",**parts)))


def uncertain():
    sample = read(ROOT/"models/uncertainty/readings.json")["sample"]
    del sample["bootstrap"], sample["tests"]
    return dict(sample=sample,constraint="limit")


class Links(unittest.TestCase):
    def test_fields(self):
        d = read(ROOT/"models/dynamic/map.json")
        m = model([1,1],(None,None))
        for v,k in zip(m["variables"],"uv"):
            v["id"]=k
        m["constraints"] = [row([1,0],2.5)]
        r = linked(m,terrain=d["terrain"],evolution=d)["connections"]
        self.assertEqual(r["terrain"]["probe"]["field"],22)
        trace = r["evolution"]
        self.assertEqual(r["terrain"]["probe"]["decision"],trace[0]["decision"])
        self.assertEqual(len(trace),5)
        self.assertEqual(trace[0]["decision"]["values"],["2"])
        self.assertFalse(trace[0]["decision"]["feasible"])
        self.assertTrue(trace[1]["decision"]["feasible"])
        self.assertEqual(trace[1]["decision"]["tight"],["limit"])
        self.assertEqual(trace[2]["decision"]["slack"]["limit"],"1/4")

    def test_axis(self):
        with self.assertRaises(ValueError):
            linked(model(),terrain=read(ROOT/"models/dynamic/map.json")["terrain"])

    def test_groups(self):
        a = read(ROOT/"models/attributes/weights.json")["baseline"]
        m = table([[0,0]])
        for v,k in zip(m["variables"],"xy"):
            v["id"]=k
        m["choices"] = [dict(id=x["id"],values=list(x["values"].values()),source="test")
                        for x in a["records"]]
        r = linked(m,attributes=a)["connections"]["attributes"]
        self.assertEqual(r["frontier_groups"],{"p1":r["groups"]["p1"]})
        m["variables"][0]["unit"] = "s"
        with self.assertRaises(ValueError):
            linked(m,attributes=a)

    def test_confidence(self):
        m = model([-1],(7,12),"integer")
        m["constraints"] = [row([1],10)|dict(unit="m")]
        h = linked(m,interval=uncertain())["connections"]["interval"]
        self.assertEqual(h["point"],10)
        self.assertEqual(h["sensitivity"]["minimax"]["score"],"-8")
        self.assertEqual(h["sensitivity"]["cases"]["high"]["score"],"-11")
        m["constraints"][0]["unit"] = "s"
        with self.assertRaises(ValueError):
            linked(m,interval=uncertain())

    def test_flow(self):
        j = job(None)
        del j["model"]
        self.assertEqual(run(j|dict(allocation=transport()))["solution"]["value"],"7/2")

    def test_image(self):
        m = table([[0,4],[1,3],[2,1],[3,0]],[1,1])
        m["constraints"] = [row([1,0],2.5)]
        r = run(job(m))
        data = png(r)
        self.assertEqual(Image.open(BytesIO(data)).info["ResultSHA256"],digest(r))
        with self.assertRaises(ValueError):
            png(run(job(model())))
