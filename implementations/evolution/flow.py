"""Constant affine fields over one time interval in normalized coordinates."""
from fractions import Fraction
from math import dist, hypot

import numpy as np

from ..initial_value import initial_value
from ..optimization import quadratic
from .bridge import run


def affine(phase):
    rule = phase["rule"]
    if rule["kind"] == "affine":
        return rule["a"], rule["b"]
    q, c, _ = phase["parts"]
    ref = phase["space"]["reference"]["z"]
    m = rule["mobility"]
    return (-m*np.array(q, float)).tolist(), (m*(np.array(q, float) @ ref - c)).tolist()


def potential(phase, z):
    q, c, offset = phase["parts"]
    ref = phase["space"]["reference"]["z"]
    result = quadratic(q, c, [x-y for x, y in zip(z, ref, strict=True)])
    return (float(Fraction(result["value"]) + offset),
            [float(Fraction(v)) for v in result["gradient"]])


def field(phase, z):
    a, b = affine(phase)
    v = (np.array(a, float) @ z + b).tolist()
    speed = hypot(*v)
    return dict(vector=v, speed=speed, direction=[x/speed for x in v] if speed else None)


def integrate(request, phase, initial, steps):
    h = request["time"]["step"]
    scheme = request["scheme"]
    a, b = affine(phase)
    coarse = dict(a=a, b=b, initial=initial, h=h, steps=steps)
    fine = dict(coarse, h=h/2, steps=2*steps)
    outputs, trace = run(request, "initial_value", dict(coarse=coarse, fine=fine))
    # The B profile fixes RK4. Keep its independent comparison for Euler runs.
    if scheme == "rk4":
        states, refined = outputs["coarse"]["states"], outputs["fine"]["states"]
    else:
        states = initial_value(scheme, **coarse)["states"]
        refined = initial_value(scheme, **fine)["states"]
    errors = [dist(x, y) for x, y in zip(states, refined[::2], strict=True)]
    return states, errors, trace
