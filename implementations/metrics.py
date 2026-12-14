"""Weighted p-distances and exhaustive finite-table axiom checks."""
from sympy import Rational
from .exact import column, matrix


def minkowski(x, y, p, **data):
    x, y = column(x), column(y)
    w = column(data.pop("weights", [1]*len(x)))
    if data or len(x) != len(y) or len(x) != len(w) or any(a < 0 for a in w):
        raise ValueError("matching vectors and nonnegative weights required")
    if type(p) is not int or not 1 <= p <= 32:
        raise ValueError("integer p from 1 through 32 required")
    total = sum(a*abs(t)**p for a, t in zip(w, x-y))
    return {"distance": str(total**Rational(1, p)), "separates": all(a != 0 for a in w)}


def axioms(table):
    d = matrix(table)
    if not d.is_square:
        raise ValueError("square distance table required")
    points = range(d.rows)
    checks = {
        "nonnegative": all(a >= 0 for a in d),
        "diagonal_zero": all(d[i, i] == 0 for i in points),
        "symmetric": d == d.T,
        "triangle": all(d[i, j] <= d[i, k]+d[k, j]
                        for i in points for j in points for k in points),
    }
    pseudo = all(checks.values())
    distinct = all(d[i, j] != 0 for i in points for j in points if i != j)
    return dict(checks, separates=distinct, pseudometric=pseudo, metric=pseudo and distinct)


def metrics(op, **data):
    if op == "axioms":
        return axioms(**data)
    if op == "minkowski":
        return minkowski(**data)
    if op in ("euclidean", "manhattan"):
        return minkowski(p=2 if op == "euclidean" else 1, **data)
    raise ValueError("unknown metric operation")
