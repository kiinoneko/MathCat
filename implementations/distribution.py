"""Point masses/densities and lower tails, without fitting."""
from .core import rational
from .numeric import checked


@checked
def distribution(model, x, **parameters):
    from scipy.stats import binom, poisson, norm, expon
    x = float(rational(x))
    params = {k: float(rational(v)) for k, v in parameters.items()}
    if model == "binomial" and params.keys() == {"n", "p"}:
        n, p = parameters["n"], params["p"]
        if type(n) is not int or not 0 <= n <= 10**7 or not 0 <= p <= 1:
            raise ValueError("invalid binomial parameters")
        law = binom(n, p)
    elif model == "normal" and params.keys() == {"mean", "sd"} and params["sd"] > 0:
        law = norm(params["mean"], params["sd"])
    elif model == "exponential" and params.keys() == {"rate"} and params["rate"] > 0:
        law = expon(scale=1/params["rate"])
    elif model == "poisson" and params.keys() == {"rate"} and params["rate"] >= 0:
        law = poisson(params["rate"])
    else:
        raise ValueError("invalid distribution or parameter set")
    if model in ("poisson", "binomial"):
        return dict(mass=float(law.pmf(x)), cdf=float(law.cdf(x)))
    return dict(density=float(law.pdf(x)), cdf=float(law.cdf(x)))
