"""Finite probabilities and population moments."""
from sympy import sqrt
from .exact import column, scalar, strings


def _unit(value):
    p = scalar(value)
    if not 0 <= p <= 1:
        raise ValueError("probability outside [0,1]")
    return p


def conditional(joint, given):
    j, g = _unit(joint), _unit(given)
    if not g or j > g:
        raise ValueError("positive conditioning mass at least equal to joint required")
    return {"conditional": str(j/g)}


def bayes(prior, likelihood, false_positive):
    p, a, b = map(_unit, (prior, likelihood, false_positive))
    total = p*a + (1-p)*b
    if not total:
        raise ValueError("zero evidence")
    return {"evidence": str(total), "posterior": str(p*a/total)}


def moments(x, **data):
    x = column(x)
    w = column(data.pop("weights", [1]*len(x)))
    if len(w) != len(x) or any(i < 0 for i in w) or not sum(w):
        raise ValueError("matching nonnegative weights with positive total required")
    w = w/sum(w)
    samples = [x]
    if "y" in data:
        y = column(data.pop("y"))
        if len(y) != len(x):
            raise ValueError("paired data required")
        samples.append(y)
    if data:
        raise ValueError("unknown moment argument")
    means = [w.dot(z) for z in samples]
    centered = [z.applyfunc(lambda t: t-m) for z, m in zip(samples, means)]

    def inner(a, b):
        return w.dot(a.multiply_elementwise(b))

    variances = [inner(z, z) for z in centered]
    deviations = list(map(sqrt, variances))
    result = {"expectation": strings(means), "variance": strings(variances),
              "std": strings(deviations)}
    if len(samples) == 2:
        cov = inner(*centered)
        scale = deviations[0]*deviations[1]
        result.update(covariance=str(cov), correlation=str(cov/scale) if scale else None)
    return result


def probability(op, **data):
    operations = {"conditional": conditional, "bayes": bayes, "moments": moments}
    if op not in operations:
        raise ValueError("unknown probability operation")
    return operations[op](**data)
