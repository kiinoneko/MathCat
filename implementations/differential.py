"""Componentwise smooth functions of real affine coordinates."""
from sympy import sin, cos, exp, symbols
from .exact import matrix, column, rows_of, strings

FUNCTIONS = {"sin": sin, "cos": cos, "exp": exp}


def differential(function, a, b, point):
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
