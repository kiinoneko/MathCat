"""Exact coefficients after binary64 decoding. No input expressions."""
from sympy import eye, zeros

from ..exact import column, matrix, scalar, strings
from ..terrain.feasible import membership


def region(m):
    rows = []
    for r in m["constraints"]:
        sign = -1 if r["relation"] == "ge" else 1
        rows.append((r["id"], r["relation"] == "eq", sign*column(r["coefficients"]),
                     sign*scalar(r["rhs"])))
    basis = eye(len(m["variables"]))
    for i,v in enumerate(m["variables"]):
        for key,sign in (("lower",-1),("upper",1)):
            if v[key] is not None:
                rows.append((key+":"+v["id"],False,sign*basis[:,i],sign*scalar(v[key])))
    return rows


def objectives(m):
    n = len(m["variables"])
    return [(matrix(o["quadratic"]) if "quadratic" in o else zeros(n), column(o["linear"]),
             scalar(o.get("offset",0))) for o in m["objectives"]]


def factors(m):
    return [(1 if o["sense"] == "min" else -1)/scalar(o["scale"]) for o in m["objectives"]]


def weights(m):
    if "weight" in m["objectives"][0]:
        return [scalar(o["weight"]) for o in m["objectives"]]
    return [scalar(1)] if len(m["objectives"]) == 1 else None


def values(forms, x):
    return [x.dot(q*x)/2+c.dot(x)+b for q,c,b in forms]


def inspect(rows, forms, x):
    return dict(point=strings(x), values=strings(values(forms,x)), **membership(rows,x))
