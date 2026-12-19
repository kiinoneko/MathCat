"""LP and convex QP certificates using the static terrain active-set solver."""
from sympy import eye, zeros

from ..exact import strings
from ..terrain.feasible import _kkt
from .algebra import factors, inspect, objectives, region, weights


def solve(m):
    if m["domain"] != "continuous":
        raise ValueError("continuous domain required")
    rows, forms, w = region(m), objectives(m), weights(m)
    n = len(m["variables"])
    h, g, offset = zeros(n), zeros(n,1), 0
    result = dict(status="undetermined", global_guaranteed=False, feasible=None,
                  witness=None, score=None, reason=None, multipliers=None)
    if w is not None:
        for (q,c,b),unit,weight in zip(forms, factors(m), w, strict=True):
            h += weight*unit*q
            g += weight*unit*c
            offset += weight*unit*b
        if h.is_positive_semidefinite is not True:
            raise ValueError("continuous scalar objective must be convex after sign conversion")
        outcome, x, dual = _kkt(h,g,rows)
        if outcome == "certified":
            return dict(result, status="optimal", feasible=True, global_guaranteed=True,
                        witness=inspect(rows,forms,x), reason="convex_kkt", multipliers=dual,
                        score=str(x.dot(h*x)/2+g.dot(x)+offset),
                        uniqueness="strict_convexity" if h.is_positive_definite else "not_assessed")
    else:
        outcome = "no_weights"

    # Project zero onto the closed feasible polyhedron. The auxiliary Hessian
    # is positive definite, so a complete unsuccessful search proves emptiness.
    proof, x, _ = _kkt(eye(n),zeros(n,1),rows)
    if proof in ("exhausted","inconsistent"):
        return dict(result,status="infeasible",feasible=False,reason="empty_polyhedron")
    if x is None:
        return dict(result,reason="active_set_limit")
    result.update(feasible=True,witness=inspect(rows,forms,x))
    if w is None:
        return dict(result,reason="no_weights")
    # An admissible recession direction with H d=0 and g'd <= -1
    # proves divergence irrespective of the feasible starting point.
    cone = [(key,eq,a,0) for key,eq,a,_ in rows]
    cone.extend((f"kernel:{i}",True,h[:,i],0) for i in range(n))
    cone.append(("slope:",False,g,-1))
    ray_status,d,_ = _kkt(eye(n),zeros(n,1),cone)
    if d is not None:
        return dict(result,status="unbounded",reason="improving_ray",ray=strings(d))
    reason = "active_set_limit" if "limit" in (outcome,ray_status) else "no_certificate"
    return dict(result,reason=reason)
