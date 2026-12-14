"""Small exact boxed linear programs and unconstrained quadratics."""
from itertools import combinations
from math import comb
from sympy import eye
from .exact import column, matrix, scalar, strings


def linear_program(c, a, b, lower, upper):
    c, lo, hi = map(column, (c, lower, upper))
    n = len(c)
    if len(lo) != n or len(hi) != n or any(l > u for l, u in zip(lo, hi)):
        raise ValueError("consistent finite bounds required")
    if a == [] and b == []:
        constraints, bounds = eye(n), hi
    else:
        constraints, bounds = matrix(a), column(b)
        if constraints.cols != n or constraints.rows != len(bounds):
            raise ValueError("constraint dimension mismatch")
        constraints = constraints.col_join(eye(n))
        bounds = bounds.col_join(hi)
    constraints = constraints.col_join(-eye(n))
    bounds = bounds.col_join(-lo)
    if comb(len(bounds), n) > 2000:
        raise ValueError("at most 2000 active sets supported")
    best = None
    for indices in combinations(range(len(bounds)), n):
        active = constraints[list(indices), :]
        if not active.det():
            continue
        x = active.LUsolve(bounds[list(indices), :])
        if any(r > 0 for r in constraints*x-bounds):
            continue
        value = c.dot(x)
        if best is None or value < best[0]:
            best = value, x
    if best is None:
        return {"feasible": False}
    return {"feasible": True, "minimum": str(best[0]), "point": strings(best[1])}


def _inputs(q, c, x):
    q, c, x = matrix(q), column(c), column(x)
    if q.shape != (len(c), len(c)) or len(c) != len(x) or q != q.T:
        raise ValueError("symmetric matrix and matching vectors required")
    return q, c, x


def _evaluate(q, c, x):
    return {"value": str(x.dot(q*x)/2+c.dot(x)), "gradient": strings(q*x+c)}


def quadratic(q, c, x):
    q, c, x = _inputs(q, c, x)
    convex = q.is_positive_semidefinite
    if convex is None:
        raise ValueError("undetermined definiteness")
    return dict(_evaluate(q, c, x), convex=bool(convex))


def descent(q, c, x, step, iterations):
    q, c, x = _inputs(q, c, x)
    step = scalar(step)
    if type(iterations) is not int or not 0 <= iterations <= 100:
        raise ValueError("iteration budget must be 0..100")
    bound = max(sum(map(abs, row)) for row in q.tolist())
    if not q.is_positive_definite or not 0 < step*bound <= 1:
        raise ValueError("positive definite Q and 0 < step <= 1/max absolute row sum required")
    for k in range(iterations+1):
        g = q*x+c
        if not any(g) or k == iterations:
            return dict(_evaluate(q, c, x), point=strings(x), iterations=k,
                        stop="limit" if any(g) else "stationary")
        x -= step*g


def optimization(op, **data):
    methods = {"pareto": pareto, "projected": projected, "program": program, "lp": linear_program, "quadratic": quadratic, "descent": descent}
    if op not in methods:
        raise ValueError("unknown optimization operation")
    return methods[op](**data)


def program(c, a, b, integer):
    """Free variables. Encode equalities and bounds as rows of A x <= b."""
    from scipy.optimize import linprog
    import numpy as np
    from .numeric import array
    c, a, b, integer = array(c), array(a, 2), array(b), array(integer)
    if a.shape != (len(b), len(c)) or len(c) != len(integer) or max(a.shape) > 300:
        raise ValueError("matching dimensions <= 300 required")
    if not np.isin(integer, [0, 1]).all():
        raise ValueError("integrality entries must be zero or one")
    for values in (a, b, c):
        magnitudes = np.abs(values[values != 0])
        if np.any(magnitudes < 1e-8) or np.any(magnitudes > 1e10):
            raise ValueError("rescale data for HiGHS")
    res = linprog(c, A_ub=a, b_ub=b, bounds=(None, None), integrality=integer,
                  method="highs", options={"time_limit": 5., "mip_rel_gap": 0.})
    if not res.success:
        return {"status": {1: "limit", 2: "infeasible", 3: "unbounded"}.get(res.status, "unknown")}
    x = res.x
    if (not np.isfinite(x).all() or not np.isfinite(res.fun) or
            np.any(a@x-b > 1e-6) or np.any(integer*np.abs(x-np.rint(x)) > 1e-6)):
        return {"status": "unknown"}
    return dict(status="optimal", point=x.tolist(), minimum=float(res.fun),
                marginal=None if integer.any() else res.ineqlin.marginals.tolist())


def projected(q, c, x, lower, upper, iterations):
    q, c, x = _inputs(q, c, x)
    lo, hi = column(lower), column(upper)
    if (len(lo) != len(x) or len(hi) != len(x) or len(x) > 24 or
            not q.is_positive_definite or type(iterations) is not int or not 0 <= iterations <= 100):
        raise ValueError("positive definite, matching sizes <=24, 0..100 steps required")
    if any(not l <= z <= h for l, z, h in zip(lo, x, hi)):
        raise ValueError("initial point outside box")
    bound = max(sum(map(abs, row)) for row in q.tolist())
    for k in range(iterations+1):
        trial = x-(q*x+c)/bound
        for i, (l, z, h) in enumerate(zip(lo, trial, hi)):
            trial[i] = max(l, min(z, h))
        if trial == x or k == iterations:
            return dict(_evaluate(q, c, x), point=strings(x), iterations=k,
                        stop="optimal" if trial == x else "limit")
        x = trial


def pareto(costs, weights):
    """All objectives are minimized. Preserve ties between identical candidates."""
    costs, weights = matrix(costs), column(weights)
    if costs.cols != len(weights) or costs.rows > 300 or any(w <= 0 for w in weights):
        raise ValueError("up to 300 rows and one positive weight per objective required")
    rows = costs.tolist()
    scores = list(costs*weights)
    best = min(scores)
    efficient = [i for i, x in enumerate(rows)
                 if not any(y != x and all(a <= b for a, b in zip(y, x)) for y in rows)]
    return dict(efficient=efficient, selected=[i for i, s in enumerate(scores) if s == best],
                scores=strings(scores))
