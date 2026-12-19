from copy import deepcopy
import unittest
from unittest.mock import patch

from jsonschema import ValidationError

from implementations.integration.adapter import check, pack, serve
from implementations.pipeline.history import digest
from test_integration_api import job, path


def request():
    return pack(job(route=path()),dict(raw_edges=path()["input"]["data"]["graph"]),
                dict(route="raw_edges to graph, start A"))


def reseal(p):
    p["sha256"] = digest({k:v for k,v in p.items() if k!="sha256"})


class Exchange(unittest.TestCase):
    def test_roundtrip(self):
        p = request()
        original = deepcopy(p)
        self.assertEqual(check(p,serve(p))["status"],"ok")
        self.assertEqual(p,original)

    def test_rejected_before_dispatch(self):
        for field,value in [("provider","Elsewhere"),("contract_version","2.0"),
                            ("requirements",{"network":"0.1.0"}),("script","unused")]:
            p = request()|{field:value}
            reseal(p)
            with patch("implementations.integration.adapter.run") as call:
                with self.assertRaises((ValueError,ValidationError)):
                    serve(p)
                call.assert_not_called()

    def test_trace(self):
        p = request()
        p["lineage"]["raw"]["raw_edges"]["A"]["B"]=5
        reseal(p)
        with self.assertRaises(ValueError):
            serve(p)
        with self.assertRaises(ValueError):
            pack(job(route=path()),dict(x=1),dict(other="wrong"))

    def test_response(self):
        p = request()
        out = serve(p)
        for field in ("result_sha256","verification_sha256"):
            modified = deepcopy(out)
            modified["report"]["steps"]["route"][field]="0"*64
            reseal(modified)
            with self.assertRaises(ValueError):
                check(p,modified)
        p["job"]["source"]["revision"]="different"
        reseal(p)
        with self.assertRaises(ValueError):
            check(p,out)

    def test_partial_is_visible(self):
        bad = path()
        bad["input"]["data"]["graph"]["A"]["B"]=-2
        p = pack(job(a=bad,b=path()),dict(raw="fixture"),dict(a="negative",b="valid"))
        self.assertEqual(check(p,serve(p))["status"],"partial")
