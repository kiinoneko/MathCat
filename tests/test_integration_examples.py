import unittest

from implementations.integration.adapter import check,pack,serve
from implementations.registry import ROOT,read


class Examples(unittest.TestCase):
    def example(self,name):
        req = pack(**read(ROOT/f"models/integration/{name}.json"))
        response = serve(req)
        self.assertEqual(check(req,response)["status"],"ok")
        return {key:item["result"] for key,item in response["report"]["steps"].items()}

    def test_science(self):
        r = self.example("science")
        samples = r["motion"]["samples"]
        self.assertEqual([s["z"] for s in samples],[[2+2**(-i),-(-1)**i] for i in range(5)])
        self.assertEqual(r["field"]["space"]["points"]["probe"]["value"],samples[0]["potential"])
        self.assertEqual(r["surface"]["target"],"terrain")
        self.assertEqual(r["trace"]["target"],"evolution")

    def test_industry(self):
        r = self.example("industry")
        self.assertEqual(r["sample"]["estimate"]["point"],10)
        self.assertEqual(r["features"]["analysis"]["matrix"]["ids"],["p1","p2","p3","p4"])
        self.assertEqual(r["nominal"]["solution"]["selected"],["p4"])
        self.assertEqual(r["conservative"]["solution"]["selected"],["p1","p2"])

    def test_public(self):
        r = self.example("public")["portfolio"]
        self.assertEqual(r["solution"]["score"],"-6")
        self.assertEqual(r["scenarios"]["minimax"]["score"],"-4")
        self.assertEqual(r["scenarios"]["minimax"]["selected"],["i6"])

    def test_transport(self):
        r = self.example("transport")
        routes = r["routes"]["frames"][0]["structure"]["cost"]["s"]
        self.assertEqual(routes["paths"]["t"],["s","a","b","t"])
        self.assertEqual(routes["distances"]["t"],"4")
        self.assertEqual(r["dispatch"]["solution"]["value"],"5")
