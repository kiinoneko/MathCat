import unittest

from implementations.decision.contract import validate
from implementations.decision.frontier import choices, linear_frontier
from test_decision_contract import job, model, objective, row


def table(points, weights=None):
    m = model([1,0],(None,None),"choices")
    m["objectives"].append(objective([0,1],"other"))
    if weights:
        for o,w in zip(m["objectives"],weights):
            o["weight"]=w
    m["choices"]=[dict(id=f"p{i}",values=p,source="fixture") for i,p in enumerate(points)]
    validate(job(m))
    return m


class Frontier(unittest.TestCase):
    def test_unsupported(self):
        m = table([[0,4],[3,3],[4,0],[4,4],[0,4]], [1,1])
        r = choices(m)
        self.assertEqual(r["frontier"],["p0","p4","p1","p2"])
        self.assertEqual(r["selected"],["p0","p2","p4"])
        self.assertEqual(r["tradeoffs"][-1]["delta"],["1","-3"])

    def test_no_weights(self):
        r = choices(table([[0,4],[1,2],[1,3]]))
        self.assertEqual(r["status"],"pareto_complete")
        self.assertEqual(r["selected"],[])
        self.assertEqual(r["frontier"],["p0","p1"])

    def test_scale_direction(self):
        m = table([[0,0],[1,3],[2,4]], [1,1])
        m["objectives"][1].update(scale=2,sense="max")
        r = choices(m)
        self.assertEqual(r["selected"],["p1"])
        self.assertEqual(r["score"],"-1/2")
        m["constraints"]=[row([1,0],0)]
        self.assertEqual(choices(m)["frontier"],["p0"])

    def test_hull(self):
        m = model([1,0],(0,4))
        m["objectives"].append(objective([0,1],"y"))
        m["constraints"]=[row([1,1],4,"ge")]
        r = linear_frontier(m)
        self.assertEqual(len(r["frontier"]),2)
        self.assertEqual(r["tradeoffs"][0]["delta"],["4","-4"])

    def test_kink(self):
        m = model([1,0],(0,4))
        m["objectives"].append(objective([0,1],"y"))
        m["constraints"]=[row([2,1],4,"ge"),row([1,2],4,"ge","b")]
        r = linear_frontier(m)
        self.assertEqual(len(r["frontier"]),3)
        self.assertEqual(r["candidates"][1]["point"],["4/3","4/3"])
