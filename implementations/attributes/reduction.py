"""Weighted standardized PCA, with explicit forward and inverse coordinates."""
from fractions import Fraction

import numpy as np

from ..least_squares import least_squares
from ..numeric import array, checked
from ..pipeline.history import digest


def weighted(matrix):
    return array(matrix["z"], 2)*np.sqrt(array(matrix["weights"]))


def project(raw, frame):
    """Transform ordered raw observations with the frozen reference basis."""
    z = np.array([[float(Fraction(x)-Fraction(shift))/sd for x, shift, sd in
                   zip(row, frame["mean"], frame["sd"], strict=True)] for row in raw])
    a = z*np.sqrt(frame["weights"])
    return a, a @ np.array(frame["axes"]).T


def _restore(matrix, standardized):
    raw = np.array(matrix["raw"], dtype=float)
    result = raw.copy()
    for i, key in enumerate(matrix["active"]):
        stat = matrix["statistics"][key]
        mean = Fraction(stat["exact_mean"])
        result[:, matrix["numeric"].index(key)] = [
            float(mean+Fraction(float(v)*stat["sd"])) for v in standardized[:, i]]
    return dict(raw=result.tolist(), keys=matrix["numeric"], units=matrix["units"],
                rmse=np.sqrt(np.mean((raw-result)**2, axis=0)).tolist())


@checked
def reduce_dimensions(matrix, components):
    if type(components) is not int or not 1 <= components <= 16:
        raise ValueError("component budget outside 1..16")
    if not matrix["active"]:
        return dict(status="no_variation", requested=components, retained=0, rank=0,
                    scores=None, frame=None, discarded_fraction=None)
    a = weighted(matrix)
    # Reuse the thin SVD and the rank rule of the existing solver.
    fit = least_squares(a.tolist(), a[:, 0].tolist())
    u, s, vt = (np.array(fit[k]) for k in ("u", "singular", "vt"))
    r = min(components, fit["rank"])
    # Sign convention alone cannot make a repeated subspace's basis unique.
    for i, axis in enumerate(vt):
        if axis[np.argmax(np.abs(axis))] < 0:
            vt[i] *= -1
            u[:, i] *= -1
    energy = s**2
    ratio = energy/energy.sum()
    scores = a @ vt[:r].T
    recovered = scores @ vt[:r]
    loss = float(np.linalg.norm(a-recovered))
    residual = float(np.linalg.norm(a-(u*s) @ vt))
    if (residual > 1e-12*np.linalg.norm(a) or
            abs(loss**2-energy[r:].sum()) > 1e-12*energy.sum()):
        raise ArithmeticError("SVD or projection residual exceeds tolerance")
    stats = [matrix["statistics"][k] for k in matrix["active"]]
    tied = [i+1 for i in range(len(s)-1) if s[i]-s[i+1] <= fit["cutoff"]]
    frame = dict(keys=matrix["active"], units=[matrix["units"][matrix["numeric"].index(k)]
                                              for k in matrix["active"]],
                 mean=[stat["exact_mean"] for stat in stats], sd=[stat["sd"] for stat in stats],
                 weights=matrix["weights"], axes=vt[:r].tolist())
    return dict(status="ok", requested=components, retained=r, rank=fit["rank"],
                cutoff=fit["cutoff"], tied_after=tied, cuts_tie=r in tied,
                frame=frame, frame_sha256=digest(frame),
                svd=dict(u=u.tolist(), singular=s.tolist(), vt=vt.tolist(), residual=residual),
                eigenvalues=(energy/(len(a)-1)).tolist(), explained=ratio.tolist(),
                cumulative=np.cumsum(ratio).tolist(), scores=scores.tolist(),
                retained_fraction=float(ratio[:r].sum()), discarded_fraction=float(ratio[r:].sum()),
                reconstruction_norm=loss, row_error=np.linalg.norm(a-recovered, axis=1).tolist(),
                restored=_restore(matrix, recovered/np.sqrt(matrix["weights"])))
