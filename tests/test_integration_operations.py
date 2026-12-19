import unittest
from unittest.mock import patch

from implementations.integration.engine import guide, invoke, run
from implementations.registry import ROOT, read
from test_integration_api import path,job


class Operations(unittest.TestCase):
    def test_guide(self):
        book = read(ROOT/"operations/integration.json")
        for intent in book["intents"]:
            self.assertEqual(guide(intent)["contract"]["status"],"implemented")
        self.assertEqual(guide("分類")["function"],"attributes")
        with self.assertRaises(ValueError):
            guide("unknown")

    def test_reuse(self):
        j = job(a=path(),b=path()|dict(after=["a"]))|dict(max_calls=1)
        with patch("implementations.integration.engine.invoke",wraps=invoke) as call:
            r = run(j)
            self.assertEqual((r["status"],r["calls"],call.call_count),("ok",1,1))
            self.assertEqual(r["steps"]["b"]["reused_from"],"a")
            self.assertIsNot(r["steps"]["a"]["result"],r["steps"]["b"]["result"])
            run(j)
            self.assertEqual(call.call_count,2)

    def test_no_reuse(self):
        j = job(a=path(),b=path())
        j["steps"]["b"]["input"]["data"]["source"]="B"
        self.assertEqual(run(j)["calls"],2)
        broken = path()
        broken["input"]["data"]["source"]="absent"
        r = run(job(a=broken,b=broken))
        self.assertEqual((r["status"],r["calls"]),("failed",2))
