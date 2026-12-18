"""Recorded-value mean and Bernoulli proportion with marginal coverage."""
from fractions import Fraction
from math import sqrt

import numpy as np
from scipy.stats import binomtest, t

from ..sample import sample


def estimate(spec, data):
    x, n = data["values"], data["n"]
    model = spec["model"]
    level = spec.get("confidence", .95)
    summary = sample(x) if n > 1 else dict(mean=str(Fraction(x[0])), variance=None)
    point = float(Fraction(summary["mean"]))
    lo, hi = np.quantile(x, [.25, .75], method="linear").tolist()
    flagged = [r["id"] for r in spec["rows"] if r["value"] is not None and
               not lo-1.5*(hi-lo) <= r["value"] <= hi+1.5*(hi-lo)]
    result = dict(point=point, sample_variance=summary["variance"], n=n,
                  outlier_candidates=flagged, standard_error=None, confidence_interval=None,
                  planning=[], method=model, precision_warning=None)
    if model == "descriptive":
        if "confidence" in spec:
            raise ValueError("no confidence interval for descriptive mode")
        return result
    if model == "normal":
        stat = sample(x, null_mean=0, confidence=level)
        interval = stat["interval"]
        scale, method = sqrt(float(Fraction(summary["variance"]))), "student_t"
        se = stat["standard_error"]
    else:
        hits = int(sum(x))
        interval = list(binomtest(hits, n).proportion_ci(confidence_level=level, method="exact"))
        scale, method = .5, "clopper_pearson"
        se = sqrt(point*(1-point)/n)
        result.update(successes=hits)
        if hits in (0,n):
            result["precision_warning"] = "boundary_plugin_se_not_certainty"
    if interval[0] >= interval[1]:
        raise ValueError("interval collapsed at available precision")
    for size in (n, 2*n, 4*n):
        error = scale/sqrt(size)
        row = dict(n=size, standard_error=error)
        if model == "normal":
            row["half_width"] = float(t.isf((1-level)/2, size-1))*error
        result["planning"].append(row)
    return result | dict(standard_error=se, confidence_interval=dict(
        method=method, level=level, bounds=list(map(float, interval))),
        planning_basis="sd_held_fixed" if model == "normal" else "maximum_se_at_p_half")
