"""Exact finite-dimensional real linear algebra, with complex eigenspaces."""
from .numeric import checked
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
    if op == "general_eigen":
        return _general_eigen(**data)
    if op in ("symmetric_eigen", "condition"):
        return _spectral(op, **data)
    if op in ("add", "multiply"):
        return matrices(operation=op, **data)
    operations = {"vectors": vectors, "det": determinant, "solve": solve, "eigen": eigen}
    if op not in operations:
        raise ValueError("unknown linear operation")
    return operations[op](**data)


@checked
def _spectral(op, a):
    import numpy as np
    from .numeric import array
    m = array(a, 2)
    if max(m.shape) > 512:
        raise ValueError("dimensions above 512")
    if op == "condition":
        s = np.linalg.svd(m, compute_uv=False)
        deficient = s[-1] <= max(m.shape)*np.finfo(float).eps*s[0]
        return {"condition": None if deficient else float(s[0]/s[-1])}
    if not np.array_equal(m, m.T):
        raise ValueError("symmetric matrix required")
    values, q = np.linalg.eigh(m)
    return {"values": values.tolist(), "vectors": q.tolist(),
            "residual": float(np.linalg.norm(m @ q - q*values))}


@checked
def _general_eigen(a):
    import numpy as np
    from .numeric import array
    m = array(a, 2)
    if m.shape[0] != m.shape[1] or len(m) > 256:
        raise ValueError("square matrix of order at most 256 required")
    values, v = np.linalg.eig(m)
    error = float(np.linalg.norm(m@v-v*values))
    s = np.linalg.svd(v, compute_uv=False)
    usable = s[-1] > np.sqrt(np.finfo(float).eps)*s[0]

    def parts(z):
        return {"real": z.real.tolist(), "imag": z.imag.tolist()}

    return dict(values=parts(values), vectors=parts(v), residual=error,
                inverse=parts(np.linalg.inv(v)) if usable else None)
