"""Closed polyhedra in normalized coordinates. Certify small convex problems."""
from fractions import Fraction
from itertools import combinations
from math import isfinite

from sympy import Matrix, eye, zeros

from ..exact import column, matrix, scalar, strings
from ..pipeline.control import argument_limits
from .fields import quadratic_parts, stationary
from .space import decode, encode

MAX_ACTIVE_SETS = 256


def region(space, prepared, constraints):
    """Rows are (name, equality, normal, upper bound) in z, not in displacement."""
    n = space["dimension"]
    if len(constraints) > 16:
        raise ValueError("too many constraints")
    rows = []
    names = set()
    for item in constraints:
        name, op = item["name"], item["relation"]
        if name in names or ":" in name or op not in ("eq", "le"):
            raise ValueError("constraint name or relation")
        names.add(name)
        argument_limits(item)
        a = column(item["coefficients"])
        if len(a) != n:
            raise ValueError("constraint dimension")
        rows.append((name, op == "eq", a, scalar(item["rhs"])))
    for i, axis in enumerate(space["axes"]):
        for side, sign, bound in zip(("low", "high"), (-1, 1), axis["bounds"]):
            if bound is not None:
                value = encode([bound], [prepared["normalization"][i]])[0]
                rows.append((side + ":" + axis["key"], False, sign*eye(n)[:, i], sign*scalar(value)))
    return rows


def membership(rows, z):
    violations, tight, slack = [], [], {}
    for name, equality, a, b in rows:
        gap = b - a.dot(z)
        slack[name] = str(gap)
        if gap < 0 or (equality and gap != 0):
            violations.append(name)
        if gap == 0:
            tight.append(name)
    return {"feasible": not violations, "violations": violations, "tight": tight, "slack": slack}


def _kkt(h, g, rows):
    """Seek a certificate for 1/2 z'Hz + g'z using independent active normals."""
    eq = [row for row in rows if row[1]]
    le = [row for row in rows if not row[1]]
    n = h.rows
    if eq:
        a = Matrix.vstack(*(row[2].T for row in eq))
        indices = a.T.rref()[1]
        if a.row_join(Matrix([row[3] for row in eq])).rank() > len(indices):
            return "inconsistent", None, {}
        eq = [eq[i] for i in indices]
    count = 0
    for size in range(min(n-len(eq), len(le))+1):
        for additional in combinations(le, size):
            count += 1
            if count > MAX_ACTIVE_SETS:
                return "limit", None, {}
            active = eq + list(additional)
            a = Matrix.vstack(*(row[2].T for row in active)) if active else zeros(0, n)
            if a.rank() != len(active):
                continue
            b = Matrix([row[3] for row in active]) if active else zeros(0, 1)
            system = h.row_join(a.T).col_join(a.row_join(zeros(len(active))))
            try:
                sol, params = system.gauss_jordan_solve((-g).col_join(b))
            except ValueError:  # inconsistent stationary equations on this face
                continue
            sol = sol.xreplace(dict.fromkeys(params, 0))
            z = sol[:n, :]
            if any(v < 0 for v in sol[n+len(eq):]) or not membership(rows, z)["feasible"]:
                continue
            if system*sol != (-g).col_join(b):
                raise ArithmeticError("KKT residual")
            return "certified", z, {row[0]: str(sol[n+i]) for i, row in enumerate(active)}
    return "exhausted", None, {}


def optimize(prepared, field, rows):
    """Optimize only the requested sense. No global claim without a certificate."""
    r = column(prepared["reference"]["z"])
    sign = {"min": 1, "max": -1}[field["sense"]]
    result = {"status": "unresolved", "global_guaranteed": False, "point": None,
              "value": None, "convex_region": True, "multipliers": {}, "free_point": None}
    outcome = None
    if field["kind"] == "affine_exp":
        if len(field["a"]) != len(r) or not any(column(field["a"])):
            raise ValueError("nonconstant exponent required")
        result["stationary"] = {"classification": "none", "convex": True, "concave": False}
        if not rows:
            return dict(result, status="infimum_not_attained" if sign == 1 else "unbounded")
    else:
        q, c, offset = quadratic_parts(field, prepared["weights"])
        info = result["stationary"] = stationary(q, c)
        convex = info["convex" if sign == 1 else "concave"]
        if convex and info["particular"] is not None:
            free = r + Matrix([Fraction(x) for x in info["particular"]])
            result["free_point"] = list(map(float, free))
        elif not rows:
            return dict(result, status="unbounded")
        if convex:
            h, g = matrix(q), column(c)
            outcome, z, multipliers = _kkt(sign*h, sign*(g-h*r), rows)
            if outcome == "certified":
                d = z-r
                value = d.dot(h*d)/2 + g.dot(d) + scalar(offset)
                point = dict(z=list(map(float, z)), exact_z=strings(z),
                             raw=decode(z, prepared["normalization"]), **membership(rows, z))
                if not all(map(isfinite, point["raw"] + point["z"] + [float(value)])):
                    raise ArithmeticError("optimum out of range")
                return dict(result, status="optimal", point=point, global_guaranteed=True,
                            multipliers=multipliers, value=float(value), exact_value=str(value))
            if outcome == "inconsistent":
                return dict(result, status="infeasible")
    # Every nonempty closed polyhedron admits a unique projection of zero.
    proof, z, _ = _kkt(eye(len(r)), zeros(len(r), 1), rows)
    if proof in ("exhausted", "inconsistent"):
        return dict(result, status="infeasible")
    if z is not None and outcome == "exhausted" and info["kernel"]:
        # A feasible ray in ker(Q) with negative signed slope certifies unboundedness.
        cone = [(name, eq, a, 0) for name, eq, a, _ in rows]
        cone.extend((f"kernel:{i}", True, h[:, i], 0) for i in range(len(r)))
        cone.append(("ray:slope", False, sign*g, -1))
        direction, ray, _ = _kkt(eye(len(r)), zeros(len(r), 1), cone)
        if direction == "certified":
            return dict(result, status="unbounded", feasible_witness=strings(z), ray=strings(ray))
        outcome = direction
    reason = "active_set_limit" if "limit" in (proof, outcome) else "no_global_certificate"
    return dict(result, reason=reason, feasible_witness=strings(z) if z is not None else None)
