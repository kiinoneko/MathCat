"""Stationarity on the ambient space and safe derivative profiles."""
from math import exp

from sympy import exp as symbolic_exp
from ..calculus import calculus
from ..differential import differential
from ..exact import column, matrix, scalar
from ..linear_system import linear_system
from ..pipeline.control import argument_limits


def quadratic_parts(field, weights):
    n = len(weights)
    if field["kind"] == "diagonal":
        if min(weights) <= 0:
            raise ValueError("diagonal potential requires positive weights")
        q = [[w if i == j else 0 for j in range(n)] for i, w in enumerate(weights)]
        return q, [0]*n, 0
    if field["kind"] != "quadratic":
        raise ValueError("quadratic field required")
    q, c, offset = field["q"], field["c"], field["offset"]
    argument_limits([q, c, offset])
    if matrix(q).shape != (n, n) or matrix(q) != matrix(q).T or len(column(c)) != n:
        raise ValueError("symmetric Hessian and matching dimensions required")
    scalar(offset)
    return q, c, offset


def stationary(q, c):
    """All solutions of Qd = -c. Classification is relative to R^n."""
    h = matrix(q)
    if h.shape != (len(c), len(c)) or h != h.T:
        raise ValueError("symmetric Hessian required")
    solution = linear_system(q, [-x for x in c])
    if h.is_zero_matrix:
        form = "zero"
    elif h.is_positive_definite:
        form = "positive_definite"
    elif h.is_negative_definite:
        form = "negative_definite"
    elif h.is_positive_semidefinite:
        form = "positive_semidefinite"
    elif h.is_negative_semidefinite:
        form = "negative_semidefinite"
    elif h.is_indefinite:
        form = "indefinite"
    else:
        raise ValueError("undetermined Hessian inertia")
    kind = {"positive_definite": "minimum", "positive_semidefinite": "minimum",
            "negative_definite": "maximum", "negative_semidefinite": "maximum",
            "indefinite": "saddle", "zero": "constant"}[form]
    if solution["status"] == "inconsistent":
        kind = "none"
    return {"form": form, "classification": kind, "particular": solution["particular"],
            "kernel": solution["kernel"], "rank": solution["rank"],
            "strict": kind in ("minimum", "maximum") and solution["nullity"] == 0,
            "convex": form in ("positive_definite", "positive_semidefinite", "zero"),
            "concave": form in ("negative_definite", "negative_semidefinite", "zero")}


def polynomial_check(q, c, x):
    """Expand the quadratic as coefficient tuples for the existing calculus method."""
    n = len(x)
    if not 1 <= n <= 4 or len(c) != n or matrix(q).shape != (n, n) or matrix(q) != matrix(q).T:
        raise ValueError("polynomial check needs a symmetric 1..4 dimensional form")
    terms = []
    for i in range(n):
        first = [int(k == i) for k in range(n)]
        terms.append([c[i], *first])
        for j in range(i, n):
            powers = [v + int(k == j) for k, v in enumerate(first)]
            coeff = q[i][j] if i != j else q[i][i]/2
            if i == j and 2*scalar(coeff) != scalar(q[i][i]):
                raise ValueError("inexact coefficient halving")
            terms.append([coeff, *powers])
    result = calculus(terms=terms, point=x, order=2)
    return {name: result[name] for name in ("value", "gradient", "hessian")}


def affine_exp(a, offset, x):
    """Use closed symbolic differentiation and independently check the numeric form."""
    if len(a) != len(x) or not 1 <= len(x) <= 12 or not any(a):
        raise ValueError("nonconstant matching affine coefficients required")
    t = column(a).dot(column(x)) + scalar(offset)
    if abs(t) > 50:
        raise ValueError("exponential argument outside [-50,50]")
    symbolic = differential(function="exp", a=[a], b=[offset], point=x)
    # Compare expressions as output text only. Never interpret them as code.
    v = symbolic_exp(t)
    vector = column(a)
    if (symbolic["values"] != [str(v)]
            or symbolic["jacobian"] != [list(map(str, v*vector))]
            or symbolic["hessians"][0] != [list(map(str, row)) for row in (v*vector*vector.T).tolist()]):
        raise ArithmeticError("exponential derivative mismatch")
    value = exp(float(t))
    return {"value": value, "gradient": [value*w for w in a],
            "hessian": [[value*w*y for y in a] for w in a]}
