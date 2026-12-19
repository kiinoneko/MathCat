import unittest
from unittest.mock import patch

from implementations.decision.allocation import optimize, allocate
from implementations.decision.contract import validate
from test_decision_contract import job, model, row


def transport():
    edges = [dict(u=u,v=v,status="present",source="test",strength=20,cost=1,
                  attributes=dict(capacity=c))
             for u,v,c in [("s","a",5),("a","s",3),("a","t",2.5),("s","t",1)]]
    frame = dict(layer="l",time=0,directed=True,coverage="complete",source="test",
                 nodes=[dict(id=i,source="test") for i in "sat"],edges=edges)
    net = dict(schema_version="0.1.0",basis="simulated",time_unit="s",cost_unit="1",
               strength_unit="1",frames=[frame])
    return dict(network=net,source="s",sink="t",unit="kg")


class Allocation(unittest.TestCase):
    def test_binary(self):
        m = model([-3,-4,-5],domain="integer")
        m["constraints"] = [row([2,3,4],6,resource="budget"),
                            row([1,2,2],3,key="duration",resource="time"),
                            row([1,1,1],2,key="size",resource="capacity")]
        validate(job(m))
        r = optimize(m)
        self.assertEqual(len(r["candidates"]),8)
        self.assertEqual((r["selected"],r["score"]),(["i5"],"-8"))

    def test_integer_ties(self):
        m = model([1,1],(-2,2),"integer")
        m["constraints"] = [row([1,1],1,"eq")]
        self.assertEqual(len(optimize(m)["selected"]),4)
        m["constraints"][0]["rhs"] = 0.5
        self.assertEqual(optimize(m)["status"],"infeasible")

    def test_cut(self):
        req = job(None)
        del req["model"]
        validate(req | dict(allocation=transport()))
        r = allocate(**transport())
        self.assertEqual((r["value"],r["cut_capacity"]),("7/2","7/2"))
        self.assertEqual(r["flow"]["a"]["s"],"0")

    def test_network_conditions(self):
        for change in [dict(coverage="partial"),dict(directed=False),{}]:
            a = transport()
            f = a["network"]["frames"][0]
            f.update(change)
            if not change:
                del f["edges"][0]["attributes"]
            with self.assertRaises(ValueError):
                allocate(**a)

    def test_failed_certificate(self):
        r = allocate(**transport())
        r["flow"]["a"]["t"] = "1"
        with patch("implementations.decision.allocation.networks",return_value=r):
            self.assertEqual(allocate(**transport())["status"],"undetermined")
