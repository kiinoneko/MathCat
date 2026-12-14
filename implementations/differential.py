"""Componentwise smooth functions of real affine coordinates."""
from sympy import sin, cos, exp, symbols
from .exact import matrix, column, rows_of, strings

FUNCTIONS = {"sin": sin, "cos": cos, "exp": exp}


def _chain(function, a, b, point):
    a, b, p = matrix(a), column(b), column(point)
    if function not in FUNCTIONS or a.shape != (len(b), len(p)) or max(a.shape) > 12:
        raise ValueError("sin/cos/exp and matching dimensions <=12 required")
    z = symbols("z")
    f = FUNCTIONS[function](z)
    first, second = f.diff(z), f.diff(z, 2)
    values, jac, hessians = [], [], []
    for i, t in enumerate(a*p+b):
        row = a.row(i)
        values.append(f.subs(z, t))
        jac.append(strings(first.subs(z, t)*row))
        hessians.append(rows_of(second.subs(z, t)*(row.T*row)))
    return dict(values=strings(values), jacobian=jac, hessians=hessians)


def differential(function, *args, **data):
    if not args and data.get("op") == "local":
        data.pop("op")
        return _local(function, **data)
    return _chain(function, *args, **data)


def _local(function, center, target, order, h):
    import math
    from .exact import scalar
    c, t, step = map(scalar, (center, target, h))
    if (type(order) is not int or not 0 <= order <= 16 or function not in FUNCTIONS or
            max(abs(c), abs(t), step) > 50 or step <= 0 or float(c)+float(step) == float(c)):
        raise ValueError("check function, order 0..16, range and step size")
    z = symbols("z")
    f = FUNCTIONS[function](z)
    coefficients = [f.diff(z, k).subs(z, c)/math.factorial(k) for k in range(order+1)]
    m = exp(max(c, t)) if function == "exp" else 1
    bound = m*abs(t-c)**(order+1)/math.factorial(order+1)
    g = {"exp": math.exp, "sin": math.sin, "cos": math.cos}[function]
    slope = (g(float(c+step))-g(float(c-step)))/(2*float(step))
    if not math.isfinite(slope):
        raise ValueError("non-finite slope")
    return dict(coefficients=strings(coefficients), remainder_bound=str(bound),
                derivative=slope, difference=abs(slope-float(f.diff(z).subs(z, c))))
