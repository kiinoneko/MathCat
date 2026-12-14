"""Exact classification over rationalized real input."""
from .exact import column, matrix, strings


def linear_system(a, b):
    a, b = matrix(a), column(b)
    if a.rows != b.rows:
        raise ValueError("one right-hand value per row required")
    reduced, pivots = a.row_join(b).rref()
    basis = list(map(strings, a.nullspace()))
    result = dict(rank=a.cols-len(basis), nullity=len(basis), kernel=basis)
    if a.cols in pivots:
        return dict(result, status="inconsistent", particular=None)
    x = ["0"] * a.cols
    for i, j in enumerate(pivots):
        x[j] = str(reduced[i, -1])
    return dict(result, status="infinite" if basis else "unique", particular=x)
