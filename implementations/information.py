"""Base-two information on finite probability spaces."""
import math
from .numeric import array, checked


def _mass(values, dim):
    p = array(values, dim)
    if p.size > 100000 or (p < 0).any() or abs(float(p.sum())-1) > 1e-12:
        raise ValueError("nonnegative probabilities summing to one required")
    return p/p.sum()


def _entropy(p):
    return -math.fsum(x*math.log2(x) for x in p.flat if x)


@checked
def information(*args, **data):
    if data.get("op") == "kl":
        data.pop("op")
        return _kl(*args, **data)
    return _joint(*args, **data)


def _joint(joint):
    p = _mass(joint, 2)
    hx, hy, hxy = _entropy(p.sum(axis=1)), _entropy(p.sum(axis=0)), _entropy(p)
    return dict(x=hx, y=hy, joint=hxy, x_given_y=hxy-hy, y_given_x=hxy-hx,
                mutual=hx+hy-hxy, information_gain=hx+hy-hxy)


def _kl(p, q):
    p, q = _mass(p, 1), _mass(q, 1)
    if p.shape != q.shape:
        raise ValueError("same ordered alphabet required")
    if ((p > 0) & (q == 0)).any():
        return dict(infinite=True, bits=None)
    divergence = math.fsum(x*(math.log2(x)-math.log2(y)) for x, y in zip(p, q) if x)
    return dict(infinite=False, bits=divergence)
