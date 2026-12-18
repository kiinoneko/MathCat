"""Finite Monte Carlo error, empirical resampling and conjugate inference."""
from math import sqrt

import numpy as np
from scipy.stats import beta

from ..distribution import distribution
from ..monte_carlo import monte_carlo
from ..pipeline.history import digest


def posterior(spec, summary):
    if spec["model"] != "bernoulli":
        raise ValueError("Beta prior requires iid Bernoulli observations")
    prior, k, n = spec["prior"], summary["successes"], summary["n"]
    a, b = prior["alpha"]+k, prior["beta"]+n-k
    level = spec.get("confidence", .95)
    tail = (1-level)/2
    bounds = beta.ppf([tail, 1-tail], a, b).tolist()
    if not 0 < bounds[0] < bounds[1] < 1:
        raise ValueError("posterior interval beyond numeric resolution")
    return dict(alpha=a, beta=b, mean=a/(a+b), credible_interval=dict(
        level=level, method="beta_equal_tail", bounds=bounds))


def resample(spec, data):
    cfg = spec["bootstrap"]
    n, draws, seed = data["n"], cfg["draws"], cfg["seed"]
    level = spec.get("confidence", .95)
    tail = (1-level)/2
    if (type(seed) is not int or type(draws) is not int or spec["model"] == "descriptive"
            or n < 2 or draws*tail < 5-1e-10 or len(set(data["values"])) < 2):
        raise ValueError("iid varying sample and at least five expected draws per tail required")
    rng = np.random.Generator(np.random.PCG64(seed))
    means = np.empty(draws)
    for start in range(0, draws, 256):
        block = means[start:start+256]
        block[:] = rng.choice(data["values"], size=(len(block), n)).mean(axis=1)
    return dict(method="percentile_mean", level=level, draws=draws, seed=seed,
                generator="PCG64", means_sha256=digest(means.tolist()),
                bootstrap_se=float(means.std(ddof=1)),
                bounds=np.quantile(means, [tail, 1-tail], method="linear").tolist(),
                warning="approximate_coverage_discrete_or_small_samples_may_undercover")


def simulate(cfg):
    law, params, limit = cfg["law"], cfg["parameters"], cfg["cutoff"]
    if any(0 < abs(x) < 1e-12 for x in params.values()):
        raise ValueError("simulation parameter too small")
    analytic = distribution(law, limit, **params)
    # Uniform thresholding on F(x) is exact for the event X <= x.
    p = analytic["cdf"]
    result = monte_carlo(p, cfg["draws"], cfg["seed"], cfg["epsilon"])
    return dict(analytic=analytic, event="X <= cutoff", generator="PCG64", **result,
                absolute_error=abs(result["estimate"]-p),
                worst_case_se=.5/sqrt(cfg["draws"]))
