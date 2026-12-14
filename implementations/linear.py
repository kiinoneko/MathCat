"""Exact finite-dimensional real linear algebra, with complex eigenspaces."""
from .exact import column, matrix, rows_of, strings


def vectors(x, y):
    a, b = column(x), column(y)
    return {"sum": strings(a+b), "difference": strings(a-b),
            "dot": str(a.dot(b)), "norm_x": str(a.norm()), "norm_y": str(b.norm())}


def matrices(a, b, operation):
    a, b = matrix(a), matrix(b)
    return {"matrix": rows_of(a+b if operation == "add" else a*b)}


def square(a):
    m = matrix(a)
    if not m.is_square:
        raise ValueError("square matrix required")
    return m


def determinant(a):
    return {"determinant": str(square(a).det())}


def solve(a, b):
    m, rhs = square(a), column(b)
    if m.rows != rhs.rows or not m.det():
        raise ValueError("matching dimensions and unique solution required")
    return {"solution": strings(m.LUsolve(rhs))}


def eigen(a):
    m = square(a)
    if m.rows > 2:
        raise ValueError("eigenspaces supported through order two")
    return {"eigenspaces": [
        {"value": str(v), "multiplicity": count, "basis": list(map(strings, basis))}
        for v, count, basis in m.eigenvects()
    ]}


def linear(op, **data):
    if op in ("add", "multiply"):
        return matrices(operation=op, **data)
    operations = {"vectors": vectors, "det": determinant, "solve": solve, "eigen": eigen}
    if op not in operations:
        raise ValueError("unknown linear operation")
    return operations[op](**data)
