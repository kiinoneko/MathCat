"""A predeclared family of two-sided hypotheses about one estimand."""
from fractions import Fraction
from math import sqrt

from scipy.stats import binomtest

from ..sample import sample


def holm(p_values):
    adjusted = [None]*len(p_values)
    largest = 0.
    for rank, i in enumerate(sorted(range(len(p_values)), key=p_values.__getitem__)):
        largest = max(largest, (len(p_values)-rank)*p_values[i])
        adjusted[i] = min(1., largest)
    return adjusted


def compare(spec, data, estimate):
    if spec["model"] == "descriptive":
        raise ValueError("test assumptions missing")
    targets = spec["tests"]
    if len({h["null"] for h in targets}) != len(targets):
        raise ValueError("duplicate null hypothesis")
    level = spec.get("confidence", .95)
    alpha = float(1-Fraction(str(level)))
    rows = []
    for h in targets:
        null = h["null"]
        diff = estimate["point"]-null
        if spec["model"] == "normal":
            method = "two_sided_one_sample_t"
            stat = sample(data["values"], null_mean=null, confidence=level)
            p, score = stat["p_value"], stat["statistic"]
            effect = diff/sqrt(float(Fraction(estimate["sample_variance"])))
        else:
            if not 0 <= null <= 1:
                raise ValueError("invalid null probability")
            method = "two_sided_exact_binomial"
            score = estimate["successes"]
            p = float(binomtest(score, data["n"], null).pvalue)
            effect = None
        threshold = h.get("threshold")
        rows.append(dict(null=null, statistic=score, p=p, difference=diff, cohen_d=effect,
                         threshold=threshold, point_reaches_threshold=(
                             abs(diff) >= threshold if threshold is not None else None)))
    for row, adjusted in zip(rows, holm([r["p"] for r in rows]), strict=True):
        row.update(holm_p=adjusted, reject=adjusted <= alpha)
    return dict(method=method, alpha=alpha, adjustment="holm", results=rows)
