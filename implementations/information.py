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
def information(joint):
    p = _mass(joint, 2)
    hx, hy, hxy = _entropy(p.sum(axis=1)), _entropy(p.sum(axis=0)), _entropy(p)
    return dict(x=hx, y=hy, joint=hxy, x_given_y=hxy-hy, y_given_x=hxy-hx)
