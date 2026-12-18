"""Finite exact Pareto analysis and the lower hull of a bounded linear image."""
from itertools import combinations
from math import comb, lcm

from sympy import Matrix, Rational

from ..exact import column, strings
from ..optimization import pareto
from ..terrain.feasible import membership
from .algebra import factors, inspect, objectives, region, values, weights


def rank(costs, w):
    if w is None:
        # No value judgements: use componentwise dominance alone.
        efficient = [i for i,x in enumerate(costs)
                     if not any(y != x and all(a <= b for a,b in zip(y,x)) for y in costs)]
        return efficient, [], [None]*len(costs)
    # Lift all weighted costs to one common integer grid for the existing
    # exact finite solver, without rounding or changing dominance.
    weighted = [[a*b for a,b in zip(row,w,strict=True)] for row in costs]
    scale = lcm(*(int(v.q) for row in weighted for v in row))
    result = pareto([[int(v*scale) for v in row] for row in weighted], [1]*len(w))
    scores = [str(Rational(int(v),scale)) for v in result["scores"]]
    return result["efficient"], result["selected"], scores


def lower_hull(indices, costs):
    stack = []
    for i in sorted(indices, key=costs.__getitem__):
        if stack and costs[stack[-1]] == costs[i]:
            continue
        while len(stack) >= 2:
            a,b,c = costs[stack[-2]],costs[stack[-1]],costs[i]
            if (b[0]-a[0])*(c[1]-b[1]) > (b[1]-a[1])*(c[0]-b[0]):
                break
            stack.pop()
        stack.append(i)
    return stack


def evaluate(m, candidates, hull=False):
    rows, forms, units, w = region(m), objectives(m), factors(m), weights(m)
    records, ids, costs, raw = [], [], [], []
    for key,x in candidates:
        rec = dict(id=key, score=None, **inspect(rows,forms,x))
        records.append(rec)
        if rec["feasible"]:
            ids.append(key)
            raw.append(values(forms,x))
            costs.append([a*b for a,b in zip(raw[-1],units)])
    result = dict(candidates=records, feasible=bool(ids), frontier=[], selected=[], tradeoffs=[],
                  frontier_kind="piecewise_linear" if hull else "finite", frontier_complete=True,
                  global_guaranteed=False, status="infeasible", score=None)
    if not ids:
        return result
    efficient, best, scores = rank(costs,w)
    by_id = dict(zip(ids,scores))
    for rec in records:
        rec["score"] = by_id.get(rec["id"])
    if hull:
        efficient = lower_hull(efficient,costs)
    ordered = sorted(efficient, key=costs.__getitem__)
    for i,j in zip(ordered, ordered[1:]):
        result["tradeoffs"].append(dict(left=ids[i],right=ids[j],
                                         delta=strings([b-a for a,b in zip(raw[i],raw[j])])))
    return dict(result, frontier=[ids[i] for i in ordered], selected=[ids[i] for i in best],
                score=scores[best[0]] if best else None, global_guaranteed=bool(best),
                status="optimal" if best else "pareto_complete")


def choices(m):
    return evaluate(m, ((c["id"], column(c["values"])) for c in m["choices"]))


def linear_frontier(m):
    """Every vertex has a full rank set of tight normals even on a lower-dimensional face."""
    if (len(m["objectives"]) != 2 or any("quadratic" in o for o in m["objectives"])
            or any(None in (v["lower"],v["upper"]) for v in m["variables"])):
        return None
    rows, n = region(m), len(m["variables"])
    if comb(len(rows),n) > 256:
        return None
    vertices = set()
    for basis in combinations(rows,n):
        a = Matrix.vstack(*(r[2].T for r in basis))
        if not a.det():
            continue
        x = a.inv()*Matrix([r[3] for r in basis])
        if membership(rows,x)["feasible"]:
            vertices.add(tuple(x))
    return evaluate(m, ((f"v{i}", Matrix(x)) for i,x in enumerate(sorted(vertices))), hull=True)
