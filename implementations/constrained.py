"""Strictly convex quadratic objective with independent affine equalities."""
from sympy import zeros
from .exact import matrix, column, strings


def constrained(q, c, a, b):
    q, c, a, b = matrix(q), column(c), matrix(a), column(b)
    if (max(q.shape+a.shape) > 24 or q.shape != (len(c), len(c)) or
            a.shape != (len(b), len(c)) or q != q.T or not q.is_positive_definite):
        raise ValueError("matching dimensions <=24 and symmetric positive definite Q required")
    if a.rank() != a.rows:
        raise ValueError("independent constraints required")
    system = q.row_join(a.T).col_join(a.row_join(zeros(a.rows)))
    sol = system.LUsolve((-c).col_join(b))
    x, lam = sol[:len(c), :], sol[len(c):, :]
    return dict(point=strings(x), minimum=str(x.dot(q*x)/2+c.dot(x)),
                multipliers=strings(lam), sensitivity=strings(-lam))
