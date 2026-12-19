import csv
from fractions import Fraction
from io import BytesIO, StringIO
from itertools import product
import json
import unittest

from PIL import Image
from jsonschema import ValidationError

from implementations.decision.__main__ import render
from implementations.decision.analysis import run
from implementations.pipeline.history import digest
from implementations.registry import ROOT, read, validate_schema
from test_decision_contract import job, model, row


def reference(name):
    return read(ROOT/f"models/decision/{name}.json")


def solve(m):
    return json.loads(render(json.dumps(job(m)).encode()))["solution"]


class Integrated(unittest.TestCase):
    def test_full_search(self):
        r = run(reference("portfolio"))
        feasible, worst = {}, {}
        for a,b,c in product(range(2),repeat=3):
            cost, hours = 2*a+3*b+4*c, 2*a+b+4*c
            if cost > 6 or hours > 5 or a+b+c > 2:
                continue
            key = f"i{4*a+2*b+c}"
            gain = 5*a+4*b+7*c
            feasible[key] = (gain,hours)
            if cost <= 5:
                worst[key] = hours-min(gain,2*a+5*b+9*c)
        front = {k for k,(g,h) in feasible.items()
                 if not any(y >= g and t <= h and (y,t) != (g,h) for y,t in feasible.values())}
        self.assertEqual(set(r["solution"]["frontier"]),front)
        robust = r["scenarios"]["minimax"]
        self.assertEqual({k:int(v["score"]) for k,v in robust["worst"].items()},worst)
        self.assertEqual(robust["selected"],[k for k,v in worst.items() if v == min(worst.values())])

    def test_analytic(self):
        r = run(reference("surface"))
        self.assertEqual(r["solution"]["witness"]["point"],["1","2"])
        self.assertEqual(r["solution"]["score"],"0")
        for i,s in enumerate(r["connections"]["evolution"]):
            u,v = 2+Fraction(1,2**i),(-1)**(i+1)
            self.assertEqual(Fraction(s["decision"]["values"][0]),(u-1)**2+2*(v-2)**2)

    def test_weights_constraints(self):
        m = reference("limits")["model"]
        self.assertEqual(solve(m)["selected"],["p2","p4"])
        m["objectives"][0]["weight"]=2
        self.assertEqual(solve(m)["selected"],["p4"])
        m["constraints"][0]["rhs"]=8
        self.assertEqual(solve(m)["selected"],["p3"])

    def test_certificates(self):
        m = model([-1],(0,None))
        self.assertEqual(solve(m)["status"],"unbounded")
        m["constraints"] = [row([1],-1)]
        self.assertEqual(solve(m)["status"],"infeasible")
        self.assertEqual(run(reference("flow"))["solution"]["value"],"5")

    def test_search_budget(self):
        m = model([-1]*4)
        m["constraints"] = [row([1]*4,10+i,key=f"extra{i}") for i in range(5)]
        r = solve(m)
        self.assertTrue(r["feasible"])
        self.assertFalse(r["global_guaranteed"])
        self.assertEqual((r["status"],r["reason"]),("undetermined","active_set_limit"))

    def test_no_unsupported_front(self):
        m = reference("surface")["model"]
        m["objectives"].append(m["objectives"][0] | dict(id="other"))
        r = solve(m)
        self.assertFalse(r["frontier_complete"])
        self.assertEqual(r["reason"],"no_weights")

    def test_exports(self):
        request = reference("portfolio")
        raw = json.dumps(request).encode()
        r = json.loads(render(raw))
        self.assertEqual(r["request_sha256"],digest(request))
        rows = csv.DictReader(StringIO(render(raw,"csv").decode()))
        cells = {x["pointer"]:json.loads(x["value_json"]) for x in rows}
        self.assertEqual(cells["/solution/selected/0"],r["solution"]["selected"][0])
        self.assertEqual(cells["/scenarios/minimax/score"],"-4")
        img = render(raw,"png")
        self.assertEqual(img,render(raw,"png"))
        self.assertEqual(Image.open(BytesIO(img)).info["ResultSHA256"],digest(r))

    def test_inconsistent_claim(self):
        r = run(reference("flow"))
        r["solution"]["feasible"] = False
        with self.assertRaises(ValidationError):
            validate_schema(r,ROOT/"interfaces/decision-result.schema.json")
        bad = reference("portfolio") | dict(allocation=reference("flow")["allocation"])
        with self.assertRaises(ValidationError):
            run(bad)
