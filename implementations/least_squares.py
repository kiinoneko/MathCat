"""Reduced SVD and orthogonal projection onto the retained range."""
import numpy as np
from .numeric import array, checked


@checked
def least_squares(a, b):
    a, b = array(a, 2), array(b)
    if a.shape[0] != b.size or max(a.shape) > 512:
        raise ValueError("matching row count and dimensions <= 512 required")
    u, s, vt = np.linalg.svd(a, full_matrices=False)
    cutoff = float(max(a.shape)*np.finfo(float).eps*s[0])
    r = int((s > cutoff).sum())
    z = u[:, :r].T @ b
    x = vt[:r].T @ (z/s[:r])
    projection = u[:, :r] @ z
    return dict(u=u.tolist(), singular=s.tolist(), vt=vt.tolist(), rank=r,
                cutoff=cutoff, solution=x.tolist(), projection=projection.tolist(),
                residual=float(np.linalg.norm(b-projection)))
