"""Comparable snapshots and changes in the evidence for ties."""
from fractions import Fraction
from itertools import combinations

from ..pipeline.history import digest
from .contract import validate
from .groups import detect
from .measures import measures
from .structure import structure


def snapshot(f):
    s = structure(f)
    return dict(input=f.data, structure=s, centrality=measures(f, s), groups=detect(f))


def present(f):
    return {p for p, e in f.edges.items() if e["status"] == "present"}


def change(a, b, kind):
    old, new = set(a.ids), set(b.ids)
    key = lambda f: [f.data["layer"], f.data["time"]]
    result = dict(kind=kind, left=key(a), right=key(b),
                  nodes_added=sorted(new-old), nodes_removed=sorted(old-new))
    if a.data["directed"] != b.data["directed"]:
        return dict(result, status="direction_mismatch", edges=None)
    x, y = present(a), present(b)
    edges = dict(added=[], removed=[], uncertain=[], scope=[], weights=[])
    for p in sorted(x ^ y):
        if not set(p) <= old & new:
            category = "scope"
        elif "unknown" in (a.status(*p), b.status(*p)):
            category = "uncertain"
        else:
            category = "added" if p in y else "removed"
        edges[category].append(list(p))
    for p in sorted(x & y):
        for k in ("cost", "strength"):
            u, v = a.edges[p][k], b.edges[p][k]
            if u != v:
                edges["weights"].append(dict(pair=list(p), field=k, before=u, after=v))
    # Compare only pairs having evidence on both sides, ignoring joint absences.
    union = len(x & y)+len(edges["added"])+len(edges["removed"])
    return dict(result, status="ok", edges=edges, confirmed_delta=len(y)-len(x),
                common_count=len(x & y), comparable_union=union,
                jaccard=str(Fraction(len(x & y), union)) if union else None)


def analyze(job):
    frames = validate(job)
    previous, changes = {}, []
    for f in frames:
        layer = f.data["layer"]
        if layer in previous:
            changes.append(change(previous[layer], f, "time"))
        previous[layer] = f
    changes.extend(change(a, b, "layer") for a, b in combinations(frames, 2)
                   if a.data["time"] == b.data["time"])
    return dict(schema_version="0.1.0", job_sha256=digest(job),
                metadata={k: v for k, v in job.items() if k != "frames"},
                scope="confirmed_edges", frames=[snapshot(f) for f in frames],
                comparisons=changes)
