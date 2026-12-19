"""Apply a decision model to compatible A–H inputs, preserving the evidence."""
from copy import deepcopy

from ..attributes.analysis import analyze as attributes
from ..evolution.output import simulate
from ..exact import column
from ..pipeline.history import digest
from ..terrain.analysis import analyze as terrain
from ..uncertainty.analysis import run as statistics
from .algebra import inspect, objectives, region, weights
from .allocation import allocate, optimize
from .contract import validate
from .scenarios import compare


def probe(m, axes):
    if m["domain"] != "continuous" or [(v["id"],v["unit"]) for v in m["variables"]] != [
            (k,"1") for k in axes]:
        raise ValueError("continuous dimensionless variables in normalized axis order required")
    rows, forms = region(m), objectives(m)
    return lambda z: inspect(rows, forms, column(z))


def interval_cases(m, baseline, sample, constraint):
    h = statistics(dict(schema_version="0.1.0",purpose="RHS sensitivity",sample=sample))
    est = h["estimate"]
    interval = est["confidence_interval"]
    row = next((r for r in m["constraints"] if r["id"] == constraint), None)
    if not interval or not row or row["unit"] != h["evidence"]["unit"]:
        raise ValueError("confidence interval and matching constraint unit required")
    cases = []
    for name, rhs in zip(("low","high"), interval["bounds"], strict=True):
        if not -1e9 <= rhs <= 1e9:
            raise ValueError("interval endpoint outside decision range")
        other = deepcopy(m)
        other["constraints"][m["constraints"].index(row)]["rhs"] = rhs
        cases.append(dict(id=name,model=other))
    return dict(point=est["point"],standard_error=est["standard_error"],
                confidence_interval=interval, measurement=h["evidence"]["measurement"],
                sensitivity=compare(m,baseline,cases,robust=weights(m) is not None))


def connect(m, baseline, links):
    result = {}
    if "terrain" in links:
        c = terrain(links["terrain"])
        if c["execution"] != "ok":
            raise ValueError("incomplete terrain")
        evaluate = probe(m,c["space"]["axis_order"])
        result["terrain"] = {
            k:dict(field=p["value"],terrain_constraints=p["constraint_check"],
                   decision=evaluate(p["z"]) if p["usable"] else None)
            for k,p in c["space"]["points"].items()}
    if "evolution" in links:
        d = simulate(links["evolution"])
        if d["probability"] is not None:
            raise ValueError("a normalized trajectory is required")
        evaluate = probe(m,d["coordinates"]["axis_order"])
        result["evolution"] = [dict(time=s["time"],phase=s["phase_start"],
                                    terrain_constraints=s["constraints"],decision=evaluate(s["z"]))
                               for s in d["samples"]]
    if "attributes" in links:
        e = attributes(links["attributes"])
        matrix, groups = e["matrix"], e["groups"]
        if (m["domain"] != "choices" or
                [(v["id"],v["unit"]) for v in m["variables"]] !=
                list(zip(matrix["numeric"],matrix["units"],strict=True)) or
                {c["id"]:c["values"] for c in m["choices"]} !=
                dict(zip(matrix["ids"],matrix["raw"],strict=True))):
            raise ValueError("use E retained rows, numeric axes and units exactly")
        labels = dict(zip(groups["ids"],groups["kmeans"]["labels"],strict=True)) if groups["kmeans"] else {}
        result["attributes"] = dict(excluded=matrix["excluded"],groups=labels,
            frontier_groups={k:labels.get(k) for k in baseline["frontier"]})
    if "interval" in links:
        result["interval"] = interval_cases(m,baseline,**links["interval"])
    return result


def run(job):
    validate(job)
    result = dict(schema_version="0.1.0",request=deepcopy(job),request_sha256=digest(job),
                  empirical_status="not_tested")
    if "allocation" in job:
        result["solution"] = allocate(**job["allocation"])
    else:
        m = job["model"]
        solution = result["solution"] = optimize(m)
        if "scenarios" in job:
            result["scenarios"] = compare(m,solution,**job["scenarios"])
        if "connections" in job:
            result["connections"] = connect(m,solution,job["connections"])
    return result
