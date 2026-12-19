"""Preserve source scales and missingness before making a complete-case matrix."""
from fractions import Fraction
from math import sqrt

import numpy as np

from ..numeric import checked
from ..pipeline.control import argument_limits, plan_limits
from ..registry import ROOT, validate_schema
from ..sample import sample


def _number(x):
    if type(x) not in (int, float) or (type(x) is int and int(float(x)) != x):
        raise ValueError("binary64 input would change the integer or type")
    argument_limits(x)
    return x


def _column(values, ids):
    summary = sample(values)
    mean = Fraction(summary["mean"])
    std = sqrt(float(Fraction(summary["variance"])))
    lo, hi = min(values), max(values)
    q1, q3 = np.quantile(values, [0.25, 0.75], method="linear")
    fence = 1.5*(q3-q1)
    outliers = [k for k, v in zip(ids, values) if v < q1-fence or v > q3+fence]
    stats = dict(mean=float(mean), exact_mean=str(mean), sd=std, min=lo, max=hi,
                 constant=lo == hi, iqr_flags=outliers)
    if lo == hi:
        return stats, None, None
    width = Fraction(hi)-Fraction(lo)
    z = [float(Fraction(x)-mean)/std for x in values]
    return stats, z, [float((Fraction(x)-Fraction(lo))/width) for x in values]


@checked
def prepare(request):
    plan_limits(request)
    validate_schema(request, ROOT / "interfaces/attributes.schema.json")
    _number(request["time"]["value"])
    options = request["settings"]
    if any(type(options[k]) != int for k in ("seed", "k", "components")):
        raise ValueError("integer settings required")
    attributes = {a["key"]: a for a in request["attributes"]}
    if len(attributes) != len(request["attributes"]):
        raise ValueError("duplicate attribute")
    numeric = [k for k, a in attributes.items() if a["scale"] in ("ratio", "interval")]
    if not numeric:
        raise ValueError("at least one quantitative attribute required")
    for key in numeric:
        _number(attributes[key]["weight"])
    ids, raw, statuses, categories, excluded = [], [], {}, {}, []
    for item in sorted(request["records"], key=lambda row: row["id"]):
        label, values = item["id"], item["values"]
        if label in statuses or values.keys() != attributes.keys():
            raise ValueError("duplicate object or mismatched attribute keys")
        status = statuses[label] = {}
        categories[label] = {}
        for key, a in attributes.items():
            x = values[key]
            status[key] = "missing" if x is None else "unknown" if x == "unknown" else "present"
            if key not in numeric:
                if status[key] == "present" and x not in a["levels"]:
                    raise ValueError(f"{key}: undeclared category or rank")
                categories[label][key] = x
            elif status[key] == "present":
                _number(x)
        if any(status[k] != "present" for k in numeric):
            if options["missing"] == "reject":
                raise ValueError("incomplete quantitative observation")
            excluded.append(label)
        else:
            ids.append(label)
            raw.append([values[k] for k in numeric])
    if len(ids) < 2:
        raise ValueError("need two complete quantitative observations")
    stats, active, weights, z, normalized = {}, [], [], [], []
    for key, values in zip(numeric, zip(*raw), strict=True):
        stats[key], column, scaled = _column(list(values), ids)
        if column is not None:
            active.append(key)
            weights.append(attributes[key]["weight"])
            z.append(column)
            normalized.append(scaled)
    return dict(ids=ids, excluded=excluded, statuses=statuses, categories=categories,
                numeric=numeric, units=[attributes[k]["unit"] for k in numeric],
                raw=raw, statistics=stats, active=active, weights=weights,
                z=np.array(z).reshape(len(z), len(ids)).T.tolist(),
                minmax=np.array(normalized).reshape(len(z), len(ids)).T.tolist())
