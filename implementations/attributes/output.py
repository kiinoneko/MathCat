"""Single, paired and terrain-linked JSON analysis. Never render or infer a density."""
import json

from ..pipeline.control import plan_limits
from ..pipeline.history import digest
from ..registry import ROOT, validate_schema
from .analysis import analyze, compare
from .bridge import connect


def _points(snapshot, common, frozen):
    matrix, pca = snapshot["matrix"], snapshot["reduction"]
    labels = {k: snapshot["groups"][k] for k in ("kmeans", "hierarchy")}
    rows = []
    for key, status in matrix["statuses"].items():
        i = matrix["ids"].index(key) if key in matrix["ids"] else None
        usable = i is not None and pca["status"] == "ok"
        rows.append(dict(id=key, status=status, categories=matrix["categories"][key],
                         local_scores=pca["scores"][i] if usable else None,
                         baseline_scores=frozen[common.index(key)] if key in common else None,
                         error=pca["row_error"][i] if usable else None,
                         labels={k: item["labels"][i] if item and usable else None
                                 for k, item in labels.items()}))
    return dict(run_id=snapshot["request"]["run_id"], time=snapshot["request"]["time"],
                local_frame=pca.get("frame_sha256"), points=rows)


def execute(job):
    """Accept one versioned job. All snapshots must satisfy the attribute contract."""
    plan_limits(job)
    validate_schema(job, ROOT / "interfaces/attributes-job.schema.json")
    if "alternative" in job:
        report = compare(job["baseline"], job["alternative"])
        base = report["baseline"]
        kind = report["kind"]
    else:
        report = base = analyze(job["baseline"])
        kind = "single"
    connection = connect(report, job["connection"]) if "connection" in job else None
    scores = base["reduction"]["scores"]
    views = [_points(base, base["matrix"]["ids"] if scores else [], scores)]
    if kind != "single":
        frozen = report["frozen"].get("later_scores")
        views.append(_points(report["alternative"], report["ids"] if frozen else [], frozen))
    result = dict(schema_version="0.1.0", job_sha256=digest(job), kind=kind,
                  analysis=report, connection=connection, coordinate_unit="1",
                  baseline_frame=base["reduction"].get("frame_sha256"), views=views)
    json.dumps(result, allow_nan=False)
    validate_schema(result, ROOT / "interfaces/attributes-result.schema.json")
    return result


def replay_input(record):
    """Rebuild the job without any environment flags or derived data."""
    report = record["analysis"]
    job = dict(schema_version=record["schema_version"])
    if record["kind"] == "single":
        job["baseline"] = report["request"]
    else:
        job.update({k: report[k]["request"] for k in ("baseline", "alternative")})
    if record["connection"] is not None:
        job["connection"] = record["connection"]["specification"]
    if digest(job) != record["job_sha256"]:
        raise ValueError("stored job digest mismatch")
    return job
