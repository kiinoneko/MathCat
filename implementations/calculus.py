"""Local polynomial calculus. Inputs are coefficients and multi-indices only."""
from math import prod
from sympy import Poly, hessian, symbols
from .exact import column, rows_of, scalar, strings


def _classify(gradient, second):
    if any(gradient):
        return "nonstationary"
    if second.is_positive_definite:
        return "minimum"
    if second.is_negative_definite:
        return "maximum"
    if second.is_indefinite:
        return "saddle"
    return "inconclusive"


def _polynomial(terms, point, order):
    p = column(point)
    if len(p) > 5 or type(order) is not int or not 0 <= order <= 12:
        raise ValueError("at most five variables and order 0..12 required")
    if not isinstance(terms, list) or not terms:
        raise ValueError("nonempty terms required")
    x = symbols(f"x:{len(p)}")
    f = scalar(0)
    for term in terms:
        if not isinstance(term, list) or len(term) != len(p)+1:
            raise ValueError("each term requires coefficient and one power per variable")
        c, *powers = term
        if any(type(k) is not int or k < 0 for k in powers) or sum(powers) > 12:
            raise ValueError("nonnegative integer powers of total degree at most 12 required")
        f += scalar(c)*prod(t**k for t, k in zip(x, powers))
    at = dict(zip(x, p))
    partials = [f.diff(t) for t in x]
    gradient = [d.subs(at) for d in partials]
    second = hessian(f, x).subs(at)
    shifted = Poly(f.xreplace({t: t+a for t, a in at.items()}), *x)
    series = [[str(c), *powers] for powers, c in shifted.terms()
              if c and sum(powers) <= order]
    return {"value": str(f.subs(at)), "partials": strings(partials),
            "gradient": strings(gradient), "hessian": rows_of(second),
            "taylor": series, "classification": _classify(gradient, second)}


def calculus(*args, **data):
    if not args and data.get("op") in ("interpolate", "newton"):
        op = data.pop("op")
        return (_interpolate if op == "interpolate" else _newton)(**data)
    return _polynomial(*args, **data)


def _interpolate(nodes, values, target):
    x, y, t = column(nodes), column(values), scalar(target)
    if len(x) != len(y) or len(set(x)) != len(x) or len(x) > 30:
        raise ValueError("up to 30 distinct nodes with matching values required")
    answer = sum(v*prod((t-b)/(a-b) for b in x if b != a) for a, v in zip(x, y))
    return {"value": str(answer)}


def _newton(coefficients, initial, tolerance, iterations):
    from .numeric import array
    import numpy as np
    c = array(coefficients)
    x, tol = float(scalar(initial)), float(scalar(tolerance))
    if type(iterations) is not int or not 0 <= iterations <= 100 or not 0 < tol < 1 or len(c) > 31:
        raise ValueError("order <=30, tolerance in (0,1), steps 0..100 required")
    with np.errstate(all="raise", under="ignore"):
        try:
            for i in range(iterations+1):
                value, slope = c[-1], 0.
                for a in c[-2::-1]:
                    slope, value = slope*x+value, value*x+a
                if abs(value) <= tol:
                    stop = "residual"
                elif not slope:
                    stop = "zero_derivative"
                elif i == iterations:
                    stop = "limit"
                else:
                    x -= value/slope
                    continue
                return dict(point=float(x), residual=float(abs(value)), iterations=i, stop=stop)
        except FloatingPointError as exc:
            raise ValueError("numerical range exceeded") from exc
