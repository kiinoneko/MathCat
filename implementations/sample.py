"""Sample summaries, optionally with two-sided one-sample t inference."""
from .core import rational, vector
from .numeric import checked


@checked
def sample(x, **options):
    x = vector(x)
    n = len(x)
    if n < 2:
        raise ValueError("sample size at least two required")
    mean = sum(x)/n
    variance = sum((z-mean)**2 for z in x)/(n-1)
    result = dict(n=n, mean=str(mean), variance=str(variance))
    if not options:
        return result
    if set(options) != {"null_mean", "confidence"} or not variance:
        raise ValueError("t inference requires both parameters and positive variance")
    from scipy.stats import t
    level = rational(options["confidence"])
    if not 0 < level < 1:
        raise ValueError("confidence outside (0,1)")
    se = float(variance/n)**0.5
    statistic = float(mean-rational(options["null_mean"]))/se
    width = float(t.isf(float(1-level)/2, n-1))*se
    p = float(2*t.sf(abs(statistic), n-1))
    return dict(result, standard_error=se, interval=[float(mean)-width, float(mean)+width],
                statistic=statistic, p_value=p, reject=p < float(1-level))
