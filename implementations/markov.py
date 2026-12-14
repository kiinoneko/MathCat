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


def _power(transition, initial, steps):
    p, pi = _transition(transition), column(initial).T
    if (type(steps) is not int or not 0 <= steps <= 100 or pi.cols != p.rows or
            any(x < 0 for x in pi) or abs(sum(pi)-1) > Rational(1, 10**12)):
        raise ValueError("initial distribution and 0..100 steps required")
    power = p**steps
    return dict(power=rows_of(power), distribution=strings(pi*power/sum(pi)),
                absorbing=[i for i in range(p.rows) if p[i, i] == 1])


def markov(transition, *args, **data):
    if data.get("op") == "walk":
        data.pop("op")
        return _walk(_transition(transition), *args, **data)
    return _power(transition, *args, **data)


def _stationary(p):
    """One extreme stationary distribution per closed communicating class."""
    from sympy import eye
    n = p.rows
    reach = [{j for j in range(n) if p[i, j] or j == i} for i in range(n)]
    for k in range(n):
        for row in reach:
            if k in row:
                row.update(reach[k])
    results = []
    for i, reachable in enumerate(reach):
        if i != min(reachable) or any(reach[j] != reachable for j in reachable):
            continue
        ids = sorted(reachable)
        basis, = (p.extract(ids, ids).T-eye(len(ids))).nullspace()
        pi = ["0"]*n
        for j, value in zip(ids, strings(basis/sum(basis))):
            pi[j] = value
        results.append(pi)
    return results


def _walk(p, start, steps, seed):
    import numpy as np
    if type(start) is not int or not 0 <= start < p.rows or type(steps) is not int or not 0 <= steps <= 10000:
        raise ValueError("valid starting index and 0..10000 steps required")
    if type(seed) is not int or not 0 <= seed < 2**64:
        raise ValueError("unsigned 64-bit seed required")
    rng = np.random.Generator(np.random.PCG64(seed))
    probs = np.array(p.tolist(), dtype=float)
    trajectory = [start]
    for _ in range(steps):
        trajectory.append(int(rng.choice(p.rows, p=probs[trajectory[-1]])))
    return dict(stationary=_stationary(p), trajectory=trajectory)
