"""Sample covariances and numerical diagnostics on the same complete cases."""
from fractions import Fraction
from math import sqrt

import numpy as np

from ..least_squares import least_squares
from ..linear import linear
from ..numeric import array, checked


def collinearity(matrix):
    keys = matrix["active"]
    if not keys:
        return dict(status="no_variation", rank=0, condition=None, vif={})
    z = array(matrix["z"], 2)
    n, p = z.shape
    # A wide design may have full row rank yet cannot identify all columns.
    spec = least_squares(matrix["z"], z[:, 0].tolist())
    rank = spec["rank"]
    condition = linear("condition", a=matrix["z"])["condition"] if rank == p else None
    vif = {}
    for j, key in enumerate(keys):
        if p == 1:
            vif[key] = dict(status="finite", value=1.0)
            continue
        y = z[:, j]
        fit = least_squares(np.delete(z, j, axis=1).tolist(), y.tolist())
        ratio = fit["residual"]/np.linalg.norm(y)
        if ratio <= max(n, p)*np.finfo(float).eps:
            vif[key] = dict(status="dependent_at_precision", value=None)
        else:
            vif[key] = dict(status="finite", value=float(max(1, 1/ratio**2)))
    return dict(status="rank_deficient" if rank < p else "full_column_rank",
                rank=rank, cutoff=spec["cutoff"], condition=condition,
                sample_limited=p >= n, vif=vif)


@checked
def relations(matrix):
    keys = matrix["numeric"]
    stats = matrix["statistics"]
    n = len(matrix["ids"])
    centered = [[Fraction(row[i])-Fraction(stats[k]["exact_mean"]) for row in matrix["raw"]]
                for i, k in enumerate(keys)]
    cov = [[sum(a*b for a, b in zip(x, y))/(n-1) for y in centered] for x in centered]
    corr = []
    for i, row in enumerate(cov):
        values = []
        for j, c in enumerate(row):
            variance_product = cov[i][i]*cov[j][j]
            # The exact squared ratio avoids cancellation and values outside [-1,1].
            values.append(None if not variance_product else
                          (-1 if c < 0 else 1)*sqrt(float(c*c/variance_product)))
        corr.append(values)
    return dict(keys=keys, n=n, denominator=n-1, units=matrix["units"],
                covariance=[[float(c) for c in row] for row in cov], correlation=corr,
                collinearity=collinearity(matrix), causal_inference=False)
