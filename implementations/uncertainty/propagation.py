"""Exact second moments of independent random slopes times random inputs."""
from fractions import Fraction
from math import sqrt

from ..core import rational


def number(x):
    if 0 < abs(x) < 1e-12:
        raise ValueError("propagation input below numeric limit")
    return rational(x)


def variance(sd):
    return None if sd is None else number(sd)**2


def evaluate(spec, law, inputs):
    slopes = law["coefficients"]
    if [c["name"] for c in slopes] != [x["name"] for x in inputs]:
        raise ValueError("coefficient names and order must match inputs")
    y = number(law["offset"])
    terms, unknown = [], []
    totals = dict(observation=Fraction(), sampling=Fraction(), parameter=Fraction(),
                  interaction=Fraction(), model=variance(law["model_sd"]))
    for row, coef in zip(inputs, slopes, strict=True):
        x, a = number(row["value"]), number(coef["value"])
        vx, va = variance(row["sd"]), variance(coef["sd"])
        y += a*x
        kind = row["kind"]
        parts = {kind: None if vx is None else a*a*vx,
                 "parameter": None if va is None else x*x*va,
                 "interaction": None if vx is None or va is None else vx*va}
        for k,v in parts.items():
            if v is None:
                unknown.append([row["name"], k])
            else:
                totals[k] += v
        terms.append(dict(name=row["name"], input_derivative=float(a), slope_derivative=float(x),
                          variances={k: None if v is None else float(v) for k,v in parts.items()}))
    if totals["model"] is None:
        unknown.append([None, "model"])
    subtotal = sum(v for v in totals.values() if v is not None)
    return dict(point=float(y), terms=terms, unresolved=unknown,
                known_contributions={k: None if v is None else float(v) for k,v in totals.items()},
                known_variance_subtotal=float(subtotal),
                linearized_variance=None if unknown else float(subtotal-totals["interaction"]),
                variance=None if unknown else float(subtotal),
                output_sd=None if unknown else sqrt(float(subtotal)))


def propagate(spec, summary=None, unit=None):
    inputs, used = [], False
    if len({r["name"] for r in spec["inputs"]}) != len(spec["inputs"]):
        raise ValueError("duplicate uncertainty source name")
    for row in spec["inputs"]:
        if row["value"] == "sample_mean" or row["sd"] == "standard_error":
            if (not summary or used or unit != row["unit"] or row["value"] != "sample_mean"
                    or row["sd"] != "standard_error" or summary["standard_error"] is None
                    or summary["precision_warning"]):
                raise ValueError("need one compatible, nondegenerate sample estimate")
            inputs.append(dict(row, value=summary["point"], sd=summary["standard_error"], kind="sampling"))
            used = True
        else:
            inputs.append(dict(row, kind="observation"))
    base = evaluate(spec, spec["baseline"], inputs)
    out = dict(inputs=inputs, output_unit=spec["output_unit"], baseline=base)
    if "alternative" in spec:
        other = evaluate(spec, spec["alternative"], inputs)
        out.update(alternative=other, point_shift=other["point"]-base["point"])
    return out
