"""Pass explicit, dimensionless network features to E, C, D and F."""
from fractions import Fraction

from ..attributes.output import execute
from ..visualization.contract import job as visual_job
from ..visualization.export import export
from .series import analyze


def attribute_input(report):
    meta = report["metadata"]
    cfg = meta["bridge"]
    times = cfg["times"]
    if times != sorted(times):
        raise ValueError("expected chronological times")
    selected = [f for f in report["frames"] if f["input"]["layer"] == cfg["layer"]
                and f["input"]["time"] in times]
    if len(selected) != len(times):
        raise ValueError("unknown network frame")
    ids = selected[0]["structure"]["ids"]
    keys = sorted(cfg["weights"])
    job = dict(schema_version="0.1.0")
    for i, f in enumerate(selected):
        data, c, s = f["input"], f["centrality"], f["structure"]
        if s["unknown_pairs"] or s["ids"] != ids or len(ids) < 2:
            raise ValueError("bridge requires identical vertex sets and known pair status")
        scores = {**c, **c["hops"]}
        if any(scores[k] is None for k in keys):
            raise ValueError("undefined feature cannot be imputed")
        source = dict(title=data["source"], locator=report["job_sha256"])
        attributes = [dict(key=k, scale="ratio", unit="1", meaning="Binary graph / "+k,
                           source=source, weight=cfg["weights"][k], weight_reason=cfg["reason"])
                      for k in keys]
        records = [dict(id=u, values={k: float(Fraction(scores[k][u])) for k in keys},
                        source=dict(title=node["source"], locator=report["job_sha256"]+" / "+u))
                   for u, node in zip(ids, data["nodes"], strict=True)]
        job["baseline" if i == 0 else "alternative"] = dict(
            schema_version="0.1.0", run_id=f"network_{i}", purpose=cfg["reason"],
            population="Network vertices / "+cfg["layer"], basis=meta["basis"],
            time=dict(unit=meta["time_unit"], value=data["time"]),
            attributes=attributes, records=records,
            settings={k: cfg[k] for k in ("components", "k", "seed", "reason")} | {"missing": "reject"})
    if "connection" in cfg:
        job["connection"] = cfg["connection"]
    return job


def run(job):
    report = analyze(job)
    report["linked"] = execute(attribute_input(report)) if "bridge" in job else None
    return report


def visualize(report, target, formats):
    data = report["linked"]
    if not data:
        raise ValueError("bridge required")
    if target in ("terrain", "evolution"):
        field = "static" if target == "terrain" else "dynamic"
        data = (data["connection"] or {}).get(field)
        if not data:
            raise ValueError("missing terrain or evolution connection")
    request = visual_job(target, data, "Network features / "+target, report["job_sha256"])
    return export(request, formats)
