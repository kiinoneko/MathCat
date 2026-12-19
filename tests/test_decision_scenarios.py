import unittest
from copy import deepcopy

from implementations.decision.allocation import optimize
from implementations.decision.contract import validate
from implementations.decision.scenarios import compare
from test_decision_contract import job, model, row
from test_decision_frontier import table


def change(m, other, robust=True):
    s = dict(cases=[dict(id="change",reason="synthetic",model=other)],robust=robust)
    validate(job(m) | dict(scenarios=s))
    return compare(m,optimize(m),**s)


class Scenarios(unittest.TestCase):
    def test_compromise(self):
        m = model([1],(0,2),"integer")
        other = deepcopy(m)
        other["objectives"][0].update(linear=[-1],offset=2)
        r = change(m,other)
        self.assertEqual(r["always_selected"],[])
        self.assertEqual(r["changes"]["change"]["score_delta"]["i2"],"-2")
        self.assertEqual(r["minimax"]["selected"],["i1"])
        self.assertEqual(r["minimax"]["worst"]["i1"]["cases"],["baseline","change"])

    def test_no_common(self):
        m = model([1],domain="integer")
        r = change(m|dict(constraints=[row([1],0)]),m|dict(constraints=[row([1],1,"ge")]))
        self.assertEqual(r["minimax"]["status"],"infeasible")
        self.assertEqual(r["changes"]["change"]["lost_feasibility"],["i0"])

    def test_tied(self):
        m = table([[0,1],[1,0],[2,2]],[1,1])
        r = change(m,m|dict(choices=m["choices"][::-1]))
        self.assertEqual(r["always_selected"],["p0","p1"])
        self.assertEqual(r["minimax"]["selected"],["p0","p1"])

    def test_weights(self):
        m = table([[0,1],[1,0]],[1,2])
        other = table([[0,1],[1,0]],[2,1])
        r = change(m,other,False)
        self.assertEqual(r["cases"]["change"]["selected"],["p0"])
        self.assertFalse(r["changes"]["change"]["comparable_scores"])
        with self.assertRaises(ValueError):
            change(m,other)

    def test_unmatched(self):
        m = table([[0,1],[1,0]])
        with self.assertRaises(ValueError):
            change(m,m)
        with self.assertRaises(ValueError):
            change(m,table([[0,2],[1,0]]),False)
        with self.assertRaises(ValueError):
            change(model(),model(),False)
