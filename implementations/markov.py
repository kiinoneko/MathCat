"""Finite row-stochastic matrices. Keep positive support exact."""
from sympy import Rational
from .exact import column, matrix, rows_of, strings


def _transition(transition):
    p = matrix(transition)
    if not p.is_square or p.rows > 16 or any(v < 0 for v in p):
        raise ValueError("nonnegative square matrix of order at most 16 required")
    for i in range(p.rows):
        total = sum(p.row(i))
        if abs(total-1) > Rational(1, 10**12):
            raise ValueError("row sum differs from one")
        p[i, :] /= total
    return p


def markov(transition, initial, steps):
    p, pi = _transition(transition), column(initial).T
    if (type(steps) is not int or not 0 <= steps <= 100 or pi.cols != p.rows or
            any(x < 0 for x in pi) or abs(sum(pi)-1) > Rational(1, 10**12)):
        raise ValueError("initial distribution and 0..100 steps required")
    power = p**steps
    return dict(power=rows_of(power), distribution=strings(pi*power/sum(pi)),
                absorbing=[i for i in range(p.rows) if p[i, i] == 1])
