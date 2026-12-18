import csv
import io
import json
import math
import unittest

from jsonschema import ValidationError
from PIL import Image

from implementations.pipeline.history import digest
from implementations.registry import ROOT
from implementations.uncertainty.__main__ import render
from implementations.uncertainty.analysis import run
from implementations.visualization.uncertainty import png
from test_uncertainty_contract import study


def fixture(name):
    return (ROOT/f"models/uncertainty/{name}.json").read_bytes()


class Integration(unittest.TestCase):
    def test_coverage(self):
        n = 10
        bounds = [run(study([1]*k+[0]*(n-k),model="bernoulli"))
                  ["estimate"]["confidence_interval"]["bounds"] for k in range(n+1)]
        for p in [0,.01,.1,.25,.5,.9,.99,1]:
            coverage = sum(math.comb(n,k)*p**k*(1-p)**(n-k)
                           for k,(l,h) in enumerate(bounds) if l <= p <= h)
            self.assertGreaterEqual(coverage, .95-1e-12)

    def test_binary(self):
        r = json.loads(render(fixture("binary")))
        self.assertEqual(r["estimate"]["point"],.6)
        self.assertAlmostEqual(r["posterior"]["mean"],7/12)
        self.assertEqual(r["simulation"]["analytic"]["cdf"],848/1024)
        self.assertNotEqual(r["posterior"]["credible_interval"]["bounds"],
                            r["estimate"]["confidence_interval"]["bounds"])

    def test_readings(self):
        r = json.loads(render(fixture("readings")))
        self.assertEqual(r["evidence"]["missing_ids"],["r3"])
        self.assertEqual(r["estimate"]["point"],10)
        v = r["propagation"]
        self.assertAlmostEqual(v["baseline"]["variance"],3.415)
        self.assertAlmostEqual(v["baseline"]["point"],15)
        self.assertAlmostEqual(v["point_shift"],10)
        self.assertAlmostEqual(v["alternative"]["variance"],5.915)

    def test_repeat(self):
        raw = fixture("binary")
        for fmt in ["json","csv","png"]:
            self.assertEqual(render(raw,fmt),render(raw,fmt))
        j = json.loads(raw)
        r = run(j)
        j["sample"]["bootstrap"]["seed"] += 1
        alt = run(j)
        self.assertNotEqual(r["bootstrap"]["means_sha256"],alt["bootstrap"]["means_sha256"])
        self.assertEqual(r["estimate"],alt["estimate"])
        self.assertEqual(r["simulation"],alt["simulation"])

    def test_exchange(self):
        raw = fixture("readings")
        r = json.loads(render(raw))
        self.assertEqual(r["request_sha256"],digest(json.loads(raw)))
        payload = render(raw,"png")
        self.assertEqual(png(r), payload)
        image = Image.open(io.BytesIO(payload))
        self.assertEqual(image.info["ResultSHA256"],digest(r))
        for row in csv.DictReader(io.StringIO(render(raw,"csv").decode())):
            node = r
            for part in row["pointer"].split("/")[1:]:
                node = node[int(part)] if isinstance(node,list) else node[part]
            expected = len(node) if isinstance(node,(list,dict)) else node
            self.assertEqual(json.loads(row["value_json"]),expected)

    def test_blocked(self):
        for change in [dict(design="dependent"), dict(bias="unknown"),dict(basis="estimated"),
                       dict(model="descriptive",bootstrap=dict(seed=1,draws=500))]:
            with self.assertRaises(ValueError):
                run(study(**change))
        for bad in [b'{}',b'{"a":1,"a":2}',b'NaN',b'1e999',b'\xff']:
            with self.assertRaises((ValueError,ValidationError)):
                render(bad)

    def test_unknown(self):
        cfg = json.loads(fixture("readings"))
        cfg["propagation"]["baseline"]["model_sd"] = None
        self.assertIsNone(run(cfg)["propagation"]["baseline"]["output_sd"])
        self.assertTrue(render(json.dumps(cfg).encode(),"png").startswith(b"\x89PNG"))

    def test_limits(self):
        job = study(range(512),bootstrap=dict(seed=0,draws=20000))
        r = run(job)
        self.assertEqual(r["estimate"]["point"],255.5)
        self.assertGreater(r["bootstrap"]["bootstrap_se"],0)
        job["sample"]["bootstrap"]["draws"] += 1
        with self.assertRaises(ValidationError):
            run(job)
