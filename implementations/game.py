"""Two finite players, both maximizing their own payoffs."""
from .exact import matrix


def game(row, column):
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
