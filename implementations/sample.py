"""Sample summaries, optionally with two-sided one-sample t inference."""
from .core import rational, vector
from .numeric import checked


@checked
def sample(x, **options):
    if set(options) == {"design"}:
        return _regression(options["design"], x)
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


def _regression(design, response):
    import numpy as np
    from .numeric import array
    a, y = array(design, 2), array(response)
    n, p = a.shape
    if n != len(y) or n <= p+1 or n > 10000 or p > 128:
        raise ValueError("matching rows, residual degrees of freedom and small design required")
    a = np.column_stack([np.ones(n), a])
    beta, _, rank, s = np.linalg.lstsq(a, y, rcond=None)
    if rank < p+1:
        raise ValueError("collinear design")
    residual = y-a@beta
    total = np.sum((y-y.mean())**2)
    q, _ = np.linalg.qr(a, mode="reduced")
    return dict(coefficients=beta.tolist(), residuals=residual.tolist(),
                leverage=np.sum(q*q, axis=1).tolist(), condition=float(s[0]/s[-1]),
                r2=None if np.all(y == y[0]) else float(1-residual@residual/total))
