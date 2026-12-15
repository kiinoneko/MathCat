"""Weighted Minkowski geometry of dimensionless states."""
from fractions import Fraction
from math import isclose, isfinite
from itertools import combinations, product

from sympy import Rational

from ..metrics import axioms
from ..pipeline.control import argument_limits

AXIOM_ATOL = 1e-12


def distance_table(points, weights, p):
    """Row 0 is the reference. Compute powers exactly before taking roots."""
    argument_limits([points, weights, p])
    if (type(p) is not int or not 1 <= p <= 32 or not points or not weights
            or any(len(row) != len(weights) for row in points)):
        raise ValueError("rectangular points, weights and integer 1..32 required")
    if any(type(x) not in (int, float) or not isfinite(x) for x in
           [*weights, *(v for row in points for v in row)]) or min(weights) < 0:
        raise ValueError("finite coordinates and nonnegative weights required")

    n = len(points)
    rows = [list(map(Fraction, row)) for row in points]
    w = list(map(Fraction, weights))
    table = [[0.0]*n for _ in points]
    for i, j in combinations(range(n), 2):
        power = sum(c * abs(a-b)**p for a, b, c in zip(rows[i], rows[j], w))
        d = float(Rational(power.numerator, power.denominator) ** Rational(1, p))
        if not isfinite(d) or (power and not d):
            raise ArithmeticError("distance overflow or underflow")
        table[i][j] = table[j][i] = d
    checks = axioms(table)
    # A rounded collinear triple can miss the exact rational comparison by an ulp.
    triangle = checks["triangle"] or all(
        table[i][k] <= table[i][j] + table[j][k] or
        isclose(table[i][k], table[i][j] + table[j][k], abs_tol=AXIOM_ATOL, rel_tol=AXIOM_ATOL)
        for i, j, k in product(range(n), repeat=3))
    if not (checks["nonnegative"] and checks["diagonal_zero"] and checks["symmetric"] and triangle):
        raise ArithmeticError("distance axiom check failed")
    return {"distances": table, "similarities": [[1/(1+x) for x in row] for row in table],
            "metric": all(x > 0 for x in w), "sample_separates": checks["separates"],
            "exact_triangle_on_rounded_table": checks["triangle"]}


def geometry_inputs(prepared, p):
    rows = {"reference": prepared["reference"]["z"]}
    rows.update({k: point["z"] for k, point in prepared["points"].items() if point["usable"]})
    return list(rows), dict(points=list(rows.values()), weights=prepared["weights"], p=p)


def neighborhood(ids, result):
    """The reference is not a candidate neighbor. Preserve all computed ties."""
    nearest, radial = {}, {}
    for i, key in enumerate(ids[1:], start=1):
        row = result["distances"][i]
        radial[key] = row[0]
        others = [row[j] for j in range(1, len(ids)) if i != j]
        nearest[key] = [ids[j] for j in range(1, len(ids)) if j != i and row[j] == min(others)]
    return {**result, "ids": ids, "to_reference": radial, "nearest": nearest,
            "kind": "metric" if result["metric"] else "pseudometric"}
