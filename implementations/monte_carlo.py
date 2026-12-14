"""Seeded Bernoulli Monte Carlo with an analytic error bound."""
import numpy as np
from .core import rational
from .numeric import checked


@checked
def monte_carlo(p, n, seed, epsilon):
    p, eps = float(rational(p)), float(rational(epsilon))
    if not 0 <= p <= 1 or eps <= 0 or type(n) is not int or not 1 <= n <= 1000000:
        raise ValueError("probability, positive tolerance and n in 1..1000000 required")
    if type(seed) is not int or not 0 <= seed < 2**64:
        raise ValueError("unsigned 64-bit seed required")
    rng = np.random.Generator(np.random.PCG64(seed))
    hits = int((rng.random(n) < p).sum())
    error = (p*(1-p)/n)**0.5
    return dict(hits=hits, estimate=hits/n, standard_error=error,
                bound=min(1., error/eps)**2)
