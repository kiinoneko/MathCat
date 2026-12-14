"""Compare an exact primitive with a composite trapezoidal rule."""
import math
from sympy import symbols, integrate
from .differential import FUNCTIONS
from .exact import scalar
from .numeric import checked


@checked
def integral(function, a, b, steps):
    lo, hi = scalar(a), scalar(b)
    if function not in FUNCTIONS or not -100 <= lo < hi <= 100:
        raise ValueError("sin/cos/exp on -100 <= a < b <= 100 required")
    if type(steps) is not int or not 1 <= steps <= 100000:
        raise ValueError("steps outside 1..100000")
    x = symbols("x")
    primitive = integrate(FUNCTIONS[function](x), x)
    exact = primitive.subs(x, hi)-primitive.subs(x, lo)
    f = {"sin": math.sin, "cos": math.cos, "exp": math.exp}[function]
    h = float((hi-lo)/steps)
    if not h or float(lo)+h == float(lo):
        raise ValueError("step below numerical resolution")
    interior = math.fsum(f(float(lo)+i*h) for i in range(1, steps))
    estimate = h*((f(float(lo))+f(float(hi)))/2+interior)
    bound = math.exp(float(hi)) if function == "exp" else 1.
    return dict(primitive=str(primitive), exact=str(exact), estimate=estimate,
                error=abs(estimate-float(exact)), truncation_bound=float(hi-lo)*h*h*bound/12)
