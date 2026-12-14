"""Scalar affine maps and scalar continuous-time affine fields."""
from sympy import exp
from .exact import scalar


def dynamics(mode, rate, offset, initial, steps):
    r, b, x = map(scalar, (rate, offset, initial))
    if mode not in ("discrete", "continuous") or type(steps) is not int or not 0 <= steps <= 100:
        raise ValueError("discrete or continuous and 0..100 steps required")
    discrete = mode == "discrete"
    divisor = 1-r if discrete else -r
    threshold = abs(r)-1 if discrete else r
    kind = "unique" if divisor else ("none" if b else "all")
    equilibrium = b/divisor if divisor else None
    stability = "asymptotic" if threshold < 0 else "unstable" if threshold > 0 else "neutral"
    states = [str(x)]
    for t in range(1, steps+1):
        if discrete:
            x = r*x+b
            states.append(str(x))
        else:
            states.append(str(equilibrium+(x-equilibrium)*exp(t*r) if r else x+t*b))
    return dict(equilibria=kind, point=str(equilibrium) if divisor else None,
                stability=None if kind == "none" else stability, states=states)
