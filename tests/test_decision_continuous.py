import unittest
from unittest.mock import patch

from implementations.decision.continuous import solve
from implementations.decision.contract import validate
from test_decision_contract import job, model, row


def checked(m):
    validate(job(m))
    return solve(m)


class Continuous(unittest.TestCase):
    def test_linear(self):
        m = model([3,2],(0,None))
        m["objectives"][0]["sense"]="max"
        m["constraints"]=[row([1,1],4),row([1,0],2,key="cap")]
        r = checked(m)
        self.assertEqual(r["witness"]["point"],["2","2"])
        self.assertEqual(r["witness"]["values"],["10"])
        self.assertTrue(r["global_guaranteed"])

    def test_quadratic(self):
        m = model([0,0],(None,None))
        m["objectives"][0]["quadratic"]=[[2,0],[0,4]]
        m["constraints"]=[row([1,1],1,"eq")]
        r = checked(m)
        self.assertEqual(r["score"],"2/3")
        self.assertEqual(r["witness"]["point"],["2/3","1/3"])
        m["constraints"].append(row([0,1],.5,"ge","floor"))
        self.assertEqual(checked(m)["score"],"3/4")

    def test_infeasible(self):
        m = model([1])
        m["constraints"]=[row([1],2,"ge")]
        self.assertFalse(checked(m)["feasible"])
        m["constraints"]=[row([1],0,"eq"),row([1],1,"eq","other")]
        self.assertEqual(checked(m)["status"],"infeasible")

    def test_unbounded(self):
        m = model([0,-1],(0,None))
        m["objectives"][0]["quadratic"]=[[2,0],[0,0]]
        r = checked(m)
        self.assertEqual(r["status"],"unbounded")
        self.assertTrue(r["feasible"])
        self.assertEqual(r["ray"],["0","1"])

    def test_limit(self):
        with patch("implementations.terrain.feasible.MAX_ACTIVE_SETS",1):
            r = checked(model([-1]))
        self.assertTrue(r["feasible"])
        self.assertEqual(r["status"],"undetermined")
        self.assertFalse(r["global_guaranteed"])

    def test_nonconvex(self):
        m = model([1])
        m["objectives"][0]["quadratic"]=[[-1]]
        with self.assertRaises(ValueError):
            checked(m)
