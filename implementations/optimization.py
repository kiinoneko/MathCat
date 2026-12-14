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
    methods = {"lp": linear_program, "quadratic": quadratic, "descent": descent}
    if op not in methods:
        raise ValueError("unknown optimization operation")
    return methods[op](**data)
