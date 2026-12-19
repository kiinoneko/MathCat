from copy import deepcopy
import unittest

from implementations.integration.adapter import pack,serve,check
from implementations.integration.engine import run
from implementations.registry import ROOT,read
from test_integration_exchange import reseal
from test_integration_api import path,job,step


class Regression(unittest.TestCase):
    def test_duplicate_accounting(self):
        p = pack(job(a=path(),b=path()),dict(source="A"),dict(a="first",b="same"))
        out = serve(p)
        self.assertEqual(check(p,out)["status"],"ok")
        self.assertEqual(out["report"]["calls"],1)
        out["report"]["steps"]["b"]["reused_from"]="b"
        reseal(out)
        with self.assertRaises(ValueError):
            check(p,out)

    def test_lineage(self):
        p = pack(**read(ROOT/"models/integration/transport.json"))
        out = serve(p)
        for field,value in (("input_sha256","0"*64),("transfers",[]),("called",False)):
            changed = deepcopy(out)
            changed["report"]["steps"]["dispatch"][field]=value
            reseal(changed)
            with self.assertRaises(ValueError):
                check(p,changed)

    def test_markov_rejects_strings(self):
        data = read(ROOT/"interfaces/examples/markov.request.json")
        data["data"]["transition"][0][0]="0.5"
        self.assertEqual(run(job(a=step("method.markov",data)))["status"],"failed")

    def test_limits_and_isolation(self):
        p = job(**{key:path() for key in "abcdefgh"})
        p["steps"]["a"]["input"]["data"]["source"]="missing"
        p["max_calls"]=2
        p["steps"]["b"]["after"]=["a"]
        r = run(p)
        self.assertEqual((r["status"],r["calls"]),("partial",2))
        self.assertEqual(r["steps"]["b"]["status"],"blocked")
        self.assertEqual(r["steps"]["h"]["status"],"ok")
