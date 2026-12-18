"""Frozen, unconstrained affine diagnostics. Do not infer switched stability."""
import numpy as np
from scipy.linalg import expm

from ..dynamics import dynamics
from ..linear import linear
from ..linear_system import linear_system
from .flow import affine


def fixed_points(rule):
    axes = [dynamics("discrete", r, b, 0, 0)
            for r, b in zip(rule["rates"], rule["offsets"], strict=True)]
    free = [i for i, axis in enumerate(axes) if axis["equilibria"] == "all"]
    if any(axis["equilibria"] == "none" for axis in axes):
        return dict(status="inconsistent", particular=None, free_axes=free)
    return dict(status="infinite" if free else "unique", free_axes=free,
                particular=[axis["point"] or "0" for axis in axes])


def sensitivity(a, continuous, steps, h):
    # Upper blocks propagate initial and constant additive perturbations.
    n = len(a)
    aug = np.block([[a, np.eye(n)], [np.zeros_like(a), np.eye(n)*int(not continuous)]])
    try:
        with np.errstate(over="raise", invalid="raise"):
            m = expm(aug*(steps*h)) if continuous else np.linalg.matrix_power(aug, steps)
        if np.isfinite(m).all():
            return dict(initial=m[:n, :n].tolist(), additive=m[:n, n:].tolist())
    except (ArithmeticError, np.linalg.LinAlgError):
        pass
    return None


def diagnose(request, phase, steps):
    continuous = request["mode"] == "continuous"
    h = request["time"]["step"]
    rule = phase["rule"]
    if continuous:
        a, b = affine(phase)
        eq = linear_system(a, [-x for x in b])
    else:
        a = np.diag(rule["rates"]).tolist()
        eq = fixed_points(rule)
    eig = linear(op="general_eigen", a=a)
    values = eig["values"]
    lam = np.array(values["real"]) + 1j*np.array(values["imag"])
    gap = lam.real if continuous else abs(lam)-1
    tol = 1e-10*max(1., float(np.linalg.norm(a)))
    reliable = eig["inverse"] is not None and eig["residual"] <= tol
    if eq["status"] == "inconsistent":
        stability = "no_equilibrium"
    elif not reliable:
        stability = "undetermined"
    elif max(gap) < -tol:
        stability = "asymptotic"
    elif max(gap) > tol:
        stability = "unstable"
    else:
        stability = "undetermined"
    radius = None
    if continuous:
        x = h*lam
        factor = 1+x if request["scheme"] == "euler" else 1+x+x**2/2+x**3/6+x**4/24
        radius = float(max(abs(factor)))
    return dict(scope="frozen_unconstrained", equilibrium=eq, jacobian=a,
                eigenvalues=values, residual=eig["residual"], tolerance=tol,
                stability=stability, saddle=bool(stability == "unstable" and min(gap) < -tol),
                integrator_radius=radius,
                sensitivity=sensitivity(np.asarray(a, float), continuous, steps, h))
