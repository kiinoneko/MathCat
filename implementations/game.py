"""Two finite players, both maximizing their own payoffs."""
from .exact import matrix


def _pure(row, column):
    a, b = matrix(row), matrix(column)
    if a.shape != b.shape or a.rows*a.cols > 400:
        raise ValueError("equal payoff shapes up to 400 profiles required")
    rows, cols = range(a.rows), range(a.cols)
    best_a = [max(a.col(j)) for j in cols]
    best_b = [max(b.row(i)) for i in rows]
    pairs = [(i, j) for i in rows for j in cols]
    outcomes = {(a[p], b[p]) for p in pairs}
    return dict(
        dominant_rows=[i for i in rows if all(a[i, j] == best_a[j] for j in cols)],
        dominant_columns=[j for j in cols if all(b[i, j] == best_b[i] for i in rows)],
        pure_nash=[[i, j] for i, j in pairs if a[i, j] == best_a[j] and b[i, j] == best_b[i]],
        efficient=[[i, j] for i, j in pairs
                   if not any(x >= a[i, j] and y >= b[i, j] and (x, y) != (a[i, j], b[i, j])
                              for x, y in outcomes)])


def game(row, *args, **data):
    if not args and data == {"op": "minimax"}:
        return _mixed(row)
    return _pure(row, *args, **data)


def _mixed(row):
    import numpy as np
    from scipy.optimize import linprog
    from .numeric import array
    a = array(row, 2)
    if a.size > 400 or np.max(np.abs(a)) > 1e8:
        raise ValueError("up to 400 profiles and payoff magnitudes <=1e8 required")

    def maximize_guarantee(m):
        n, k = m.shape
        res = linprog(np.r_[np.zeros(n), -1.],
                      A_ub=np.column_stack([-m.T, np.ones(k)]), b_ub=np.zeros(k),
                      A_eq=[np.r_[np.ones(n), 0.]], b_eq=[1.],
                      bounds=[(0., 1.)]*n+[(None, None)], method="highs")
        if res.success:
            p = np.maximum(res.x[:-1], 0.)
            if np.isfinite(p).all() and p.sum() > 0:
                return p/p.sum()
        return None

    x, y = maximize_guarantee(a), maximize_guarantee(-a.T)
    if x is None or y is None:
        return {"status": "unresolved"}
    lower, upper = float(min(x@a)), float(max(a@y))
    if abs(upper-lower) > 1e-7:
        return {"status": "unresolved"}
    return dict(status="approximate", row=x.tolist(), column=y.tolist(),
                value=float(x@a@y), gap=abs(upper-lower))
