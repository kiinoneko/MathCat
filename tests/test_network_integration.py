import csv
from fractions import Fraction
import io
from itertools import combinations, permutations
import json
import unittest

from jsonschema import ValidationError
from PIL import Image

from implementations.network.bridge import run
from implementations.network.contract import validate
from implementations.network.measures import measures
from implementations.network.output import encode, render
from implementations.network.series import snapshot
from implementations.pipeline.history import digest
from implementations.registry import ROOT
from test_network_contract import series


def exhaustive(ids, graph):
    """Independent enumeration of all simple paths on tiny graphs."""
    bet = dict.fromkeys(ids, Fraction())
    d = {}
    for u, v in permutations(ids, 2):
        paths = []
        for length in range(len(ids)-1):
            for via in permutations(sorted(set(ids)-{u,v}), length):
                p = (u,)+via+(v,)
                arcs = list(zip(p, p[1:]))
                if all(x in graph for x in arcs):
                    paths.append((sum(graph[x] for x in arcs), via))
        if paths:
            d[u,v] = min(paths)[0]
            best = [via for w, via in paths if w == d[u,v]]
            for via in best:
                for x in via:
                    bet[x] += Fraction(1, len(best))
    return d, {u: str(x/((len(ids)-1)*(len(ids)-2))) for u,x in bet.items()}


class Integration(unittest.TestCase):
    def test_exhaustive(self):
        for ids, directed in [("abc", True), ("abcd", False)]:
            pairs = list((permutations if directed else combinations)(ids, 2))
            for mask in range(64):
                graph = {pair: 1+i%3 for i,pair in enumerate(pairs) if mask & (1 << i)}
                job = series(ids, graph, directed)
                for e in job["frames"][0]["edges"]:
                    e["cost"] = graph[e["u"],e["v"]]
                if not directed:
                    graph.update({(v,u): w for (u,v),w in graph.items()})
                d, bet = exhaustive(ids, graph)
                result = snapshot(validate(job)[0])
                s = result["structure"]
                self.assertEqual(result["centrality"]["cost"]["betweenness"], bet)
                for u,v in permutations(ids, 2):
                    dist = s["cost"][u]["distances"][v]
                    self.assertEqual(dist, str(d[u,v]) if (u,v) in d else None)
                    self.assertEqual(s["reachable"][ids.index(u)][ids.index(v)], (u,v) in d)

    def test_limit(self):
        ids = "abcdefghijklmnop"
        job = series(ids, permutations(ids, 2), True)
        f = snapshot(validate(job)[0])
        self.assertEqual(f["structure"]["edge_count"], 240)
        self.assertEqual(f["groups"]["parts"], [list(ids)])
        self.assertEqual(set(f["centrality"]["cost"]["betweenness"].values()), {"0"})

    def test_singleton_and_missing(self):
        job = series(pairs=["ab"])
        job["frames"][0]["edges"][0]["cost"] = None
        self.assertIsNone(measures(validate(job)[0])["cost"])
        job = series("a", [])
        self.assertIsNone(run(job)["frames"][0]["groups"]["modularity"])

    def test_csv_png(self):
        raw = (ROOT / "models/network/layers.json").read_bytes()
        report = json.loads(render(raw))
        rows = list(csv.DictReader(io.StringIO(render(raw, "csv").decode())))
        for row in rows:
            value = report
            for part in row["pointer"].split("/")[1:]:
                value = value[int(part)] if isinstance(value, list) else value[part]
            self.assertEqual(json.loads(row["value_json"]),
                             len(value) if isinstance(value, (list, dict)) else value)
        png = render(raw, "png", frame=1)
        im = Image.open(io.BytesIO(png))
        f = report["frames"][1]
        self.assertEqual(im.info["FrameSHA256"], digest(f))
        self.assertEqual(im.info["JobSHA256"], report["job_sha256"])
        self.assertEqual(png, encode(report, "png", frame=1))
        # Sample the actual centers of all adjacency cells, including unknown.
        colors = dict(present="007c78", excluded="dce5e7", unknown="f6ca78", absent="ffffff")
        w,h = im.size
        rows = f["structure"]["adjacency"]
        for i,row in enumerate(rows):
            for j,status in enumerate(row):
                x = .735*w + .56*h*((j+.5)/len(rows)-.5)
                y = .28*h + .56*h*(i+.5)/len(rows)
                self.assertEqual(bytes(im.getpixel((int(x), int(y)))[:3]).hex(), colors[status])

    def test_repeat(self):
        raw = (ROOT / "models/network/linked.json").read_bytes()
        a, b = json.loads(render(raw)), json.loads(render(raw))
        self.assertEqual(a,b)
        self.assertEqual(encode(a,"csv"),encode(b,"csv"))
        self.assertEqual(encode(a,"png","overlay"),encode(b,"png","overlay"))

    def test_rejections(self):
        raw = (ROOT / "models/network/layers.json").read_bytes()
        with self.assertRaises(ValueError):
            render(raw, "png", frame=-1)
        with self.assertRaises(ValueError):
            render(raw, view="overlay")
        for bad in [b'{"a":1,"a":2}', b'{}', b'[]', b'1e999', b'\xff']:
            with self.assertRaises((ValidationError, ValueError)):
                render(bad)

    def test_direction_and_weights(self):
        job = series("abc", ["ab","ba","bc","ca"], True)
        a = run(job)
        for edge in job["frames"][0]["edges"]:
            edge["strength"] = 1e9
        b = run(job)
        for key in ["centrality", "structure", "groups"]:
            self.assertEqual(a["frames"][0][key], b["frames"][0][key])
        self.assertEqual(encode(a,"png")[:8], b"\x89PNG\r\n\x1a\n")
