"""Versioned problem description, including the provenance of preferences."""
from math import prod

from ..pipeline.control import MAX_BYTES, plan_limits
from ..registry import ROOT, validate_schema
from ..service import strict_loads


def parse(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("decision input too large")
    return strict_loads(raw.decode("utf-8"))


def check_model(m):
    n = len(m["variables"])
    domain = m["domain"]
    if (domain == "choices") != ("choices" in m):
        raise ValueError("explicit candidates required only for the choices domain")
    for key in ("variables","constraints","objectives","choices"):
        items = m.get(key, [])
        if len({x["id"] for x in items}) != len(items):
            raise ValueError("duplicate "+key+" ID")
    sizes = []
    for v in m["variables"]:
        lo, hi = v["lower"], v["upper"]
        if lo is not None and hi is not None and lo > hi:
            raise ValueError("inverted bounds")
        if domain == "integer":
            if type(lo) is not int or type(hi) is not int:
                raise ValueError("finite integer endpoints required")
            sizes.append(hi-lo+1)
    if prod(sizes) > 256 or (domain == "continuous" and n > 4):
        raise ValueError("decision dimension or enumeration limit")
    for group,key in (("objectives","linear"),("constraints","coefficients"),("choices","values")):
        if any(len(a[key]) != n for a in m.get(group,[])):
            raise ValueError("vector length mismatch")
    for obj in m["objectives"]:
        if "quadratic" in obj:
            q = obj["quadratic"]
            if len(q) != n or any(len(row) != n for row in q) or q != list(map(list, zip(*q))):
                raise ValueError("matching symmetric Hessian required")
    if len({"weight" in o for o in m["objectives"]}) != 1:
        raise ValueError("supply all weights and reasons or none")


def validate(job):
    validate_schema(job, ROOT/"interfaces/decision.schema.json")
    plan_limits(job)
    if "model" in job:
        check_model(job["model"])
