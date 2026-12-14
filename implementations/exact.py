"""Shared exact inputs. Never pass user strings to SymPy."""
from sympy import Matrix, Rational
from .core import rational, vector


def scalar(value):
    return Rational(rational(value))


def column(values):
    return Matrix(vector(values))


def matrix(rows):
    if not isinstance(rows, (list, tuple)) or not rows:
        raise ValueError("nonempty matrix required")
    return Matrix([vector(row) for row in rows])


def strings(values):
    return list(map(str, values))


def rows_of(array):
    return list(map(strings, array.tolist()))
