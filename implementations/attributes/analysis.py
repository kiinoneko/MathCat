"""Independent snapshots and paired observations under a frozen baseline frame."""
from copy import deepcopy
from itertools import combinations

import numpy as np

from ..numeric import checked
from ..pipeline.history import digest, environment
from ..service import METHODS
from .groups import groups
from .matrix import prepare
from .reduction import project, reduce_dimensions
from .relations import relations


def analyze(request):
    matrix = prepare(request)
    settings = request["settings"]
    return dict(schema_version="0.1.0", request=deepcopy(request), request_sha256=digest(request),
                execution="ok", empirical_status="not_tested", environment=environment(),
                knowledge={k: METHODS[k][0] for k in ("sample", "linear", "least_squares", "metrics")},
                matrix=matrix, relations=relations(matrix),
                reduction=reduce_dimensions(matrix, settings["components"]),
                groups=groups(matrix, settings["k"], settings["seed"]))


def _columns(request):
    return {a["key"]: a for a in request["attributes"]}


def _changes(a, b):
    if a["population"] != b["population"] or a["time"]["unit"] != b["time"]["unit"]:
        raise ValueError("incompatible population or time units")
    if b["time"]["value"] < a["time"]["value"]:
        raise ValueError("time must not go backwards")
    x, y = _columns(a), _columns(b)
    weights = {}
    for key in sorted(x.keys() & y.keys()):
        if any(x[key].get(k) != y[key].get(k) for k in ("meaning", "scale", "unit", "levels")):
            raise ValueError(f"{key}: shared attribute definition changed")
        if x[key]["weight"] != y[key]["weight"]:
            weights[key] = [x[key]["weight"], y[key]["weight"]]
    return dict(added=sorted(y.keys()-x.keys()), removed=sorted(x.keys()-y.keys()),
                weights=weights, settings={k: [v, b["settings"][k]] for k, v in a["settings"].items()
                                            if b["settings"][k] != v})


def _aligned(result, ids, key):
    group = result["groups"]
    if group[key] is None:
        return None
    lookup = dict(zip(group["ids"], group[key]["labels"], strict=True))
    return [lookup[k] for k in ids]


def partition_change(ids, left, right):
    if left is None or right is None or len(ids) < 2:
        return None
    pairs = list(combinations(range(len(ids)), 2))
    changes = [[ids[i], ids[j]] for i, j in pairs if (left[i] == left[j]) != (right[i] == right[j])]
    return dict(changed_pairs=changes, agreement=1-len(changes)/len(pairs))


def _distances(result, ids):
    data = result["groups"]
    if data["geometry"] is None:
        return None
    indices = [data["ids"].index(k) for k in ids]
    return np.array(data["geometry"]["distances"])[np.ix_(indices, indices)]


def _frozen(base, alt, ids):
    frame = base["reduction"]["frame"]
    if not frame or not ids:
        return dict(status="no_baseline_variation_or_pairs")
    absent = set(frame["keys"])-set(alt["matrix"]["numeric"])
    if absent:
        return dict(status="missing_baseline_attributes", absent=sorted(absent))

    def transform(result):
        lookup = {r["id"]: r["values"] for r in result["request"]["records"]}
        return project([[lookup[i][k] for k in frame["keys"]] for i in ids], frame)

    x, p = transform(base)
    y, q = transform(alt)
    shift = y-x
    retained = q-p
    residual = shift-retained @ np.array(frame["axes"])
    result = dict(status="ok", frame_sha256=base["reduction"]["frame_sha256"],
                  baseline_scores=p.tolist(), later_scores=q.tolist(), score_delta=retained.tolist(),
                  weighted_displacement=np.linalg.norm(shift, axis=1).tolist(),
                  omitted_displacement=np.linalg.norm(residual, axis=1).tolist(),
                  refit_distance_effect=None, fixed_center_labels=None)
    refit = _distances(alt, ids)
    fixed = np.linalg.norm(y[:, None, :]-y[None, :, :], axis=2)
    result["later_distances"] = fixed.tolist()
    if refit is not None:
        result["refit_distance_effect"] = (refit-fixed).tolist()
    fit = base["groups"]["kmeans"]
    if fit:
        d = np.linalg.norm(y[:, None, :]-np.array(fit["centers"])[None, :, :], axis=2)
        result["fixed_center_labels"] = np.argmin(d, axis=1).tolist()
    return result


@checked
def compare(baseline, alternative):
    a, b = analyze(baseline), analyze(alternative)
    changes = _changes(baseline, alternative)
    left, right = set(a["matrix"]["ids"]), set(b["matrix"]["ids"])
    ids = sorted(left & right)
    x, y = _distances(a, ids), _distances(b, ids)
    loss = [r["reduction"]["discarded_fraction"] for r in (a, b)]
    return dict(schema_version="0.1.0", baseline=a, alternative=b,
                kind="time" if baseline["time"] != alternative["time"] else "scenario",
                changes=changes, ids=ids, baseline_only=sorted(left-right), alternative_only=sorted(right-left),
                discarded_fractions=loss, distance_delta=None if x is None or y is None else (y-x).tolist(),
                frozen=_frozen(a, b, ids),
                partitions={k: partition_change(ids, _aligned(a, ids, k), _aligned(b, ids, k))
                            for k in ("kmeans", "hierarchy")})
