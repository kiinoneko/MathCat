"""Coordinate transforms with explicit raw units and missingness."""
from fractions import Fraction
from math import isfinite

from ..pipeline.control import argument_limits, plan_limits
from ..registry import ROOT, validate_schema

VERSION = "0.1.0"


def finite(x):
    if type(x) not in (int, float) or not isfinite(x):
        raise ValueError("finite real number required")
    argument_limits(x)
    return x


def transform(axis):
    lo, hi = axis["bounds"]
    for x in (lo, hi):
        if x is not None:
            finite(x)
    if lo is not None and hi is not None and lo > hi:
        raise ValueError("reversed bounds")
    spec = axis["normalization"]
    if spec["mode"] == "minmax":
        if lo is None or hi is None or lo == hi:
            raise ValueError("minmax needs finite, distinct endpoints")
        origin, span = lo, Fraction(hi) - Fraction(lo)
    else:
        origin, span = finite(spec["origin"]), finite(spec["span"])
    finite(axis["weight"])
    return {"origin": origin, "span": finite(float(span)), "unit": axis["unit"]}


def encode(values, scales):
    return [None if x in (None, "unknown") else finite(float(
        (Fraction(finite(x)) - Fraction(s["origin"])) / Fraction(s["span"])))
        for x, s in zip(values, scales, strict=True)]


def decode(z, scales):
    return [float(Fraction(x) * Fraction(s["span"]) + Fraction(s["origin"]))
            for x, s in zip(z, scales, strict=True)]


def prepare(space):
    plan_limits(space)
    validate_schema(space, ROOT / "interfaces/terrain-space.schema.json")
    axes = space["axes"]
    keys = [a["key"] for a in axes]
    units = [a["unit"] for a in axes]
    if type(space["dimension"]) is not int or space["dimension"] != len(keys):
        raise ValueError("dimension mismatch")
    if len(set(keys)) != len(keys):
        raise ValueError("repeated axis")
    scales = [transform(a) for a in axes]

    def point(raw):
        if raw["axes"] != keys or len(raw["values"]) != len(keys):
            raise ValueError("coordinate axes or dimension mismatch")
        if raw["units"] != units:
            raise ValueError("coordinate unit mismatch")
        values = raw["values"]
        status = []
        for a, x in zip(axes, values):
            low, high = a["bounds"]
            if x not in (None, "unknown"):
                finite(x)
            if x is None:
                status.append("missing")
            elif x == "unknown" or a["basis"]["kind"] == "unknown":
                status.append("unknown")
            elif (low is not None and x < low) or (high is not None and x > high):
                status.append("outside_domain")
            else:
                status.append("present")
        usable = all(s == "present" for s in status)
        z = encode([x if s == "present" else None for s, x in zip(status, values)], scales)
        return {"raw": values, "z": z, "axis_status": status, "usable": usable}

    reference = point(space["reference"])
    if not reference["usable"]:
        raise ValueError("reference must be known and in domain")
    points = {}
    for entry in space["points"]:
        key = entry["id"]
        if key in points or key == "reference":
            raise ValueError("duplicate or reserved point id")
        points[key] = {"role": entry["role"], **point(entry)}
    return {"axis_order": keys, "units": units, "normalization": scales,
            "reference": reference, "points": points,
            "weights": [a["weight"] for a in axes]}
