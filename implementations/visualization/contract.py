"""Versioned input dispatch. Never dereference a source locator."""
from copy import deepcopy

from ..attributes.output import replay_input
from ..pipeline.control import plan_limits
from ..pipeline.history import digest
from ..registry import ROOT, validate_schema

VERSION = "0.1.0"
DEFAULTS = dict(grid=25, bins=6, palette="viridis", cluster="kmeans",
                azimuth=-55, elevation=32)
SCHEMAS = ROOT / "interfaces"


def job(target, data, title, locator, **display):
    return dict(schema_version=VERSION, target=target, data=data, display=display,
                source=dict(title=title, locator=locator))


def check_result(kind, data):
    validate_schema(data, SCHEMAS / f"{kind}-result.schema.json")
    if kind == "attributes":
        original = replay_input(data)
        validate_schema(original, SCHEMAS / "attributes-job.schema.json")
        if len(data["views"]) != (1 if data["kind"] == "single" else 2):
            raise ValueError("attribute view count mismatch")
        return
    key = "scene" if kind == "terrain" else "request"
    records = [data["baseline"], data["alternative"]] if "baseline" in data else [data]
    for record in records:
        if record["execution"] != "ok" or record[key+"_sha256"] != digest(record[key]):
            raise ValueError("incomplete run or changed source input")
        validate_schema(record[key], SCHEMAS / f"{kind}.schema.json")
        if kind == "terrain" and record["mathematical_status"] != "checks_performed":
            raise ValueError("terrain checks unavailable")


def prepare(request):
    """Check the outer contract, the upstream versioned result and the original job hash."""
    plan_limits(request)
    validate_schema(request, SCHEMAS / "visualization.schema.json")
    target, data = request["target"], request["data"]
    display = DEFAULTS | request["display"]
    if any(type(display[k]) is not int for k in ("grid", "bins")) or display["grid"] % 2 == 0:
        raise ValueError("integer bins and odd integer grid required")
    for value in request["source"].values():
        if not value.strip() or not value.isprintable():
            raise ValueError("printable, nonblank source required")
    check_result("attributes" if target == "overlay" else target, data)
    if target == "overlay" and not data["connection"]:
        raise ValueError("overlay requires a linked attribute analysis")
    return dict(schema_version=VERSION, target=target, display=display,
                source=deepcopy(request["source"]), data_sha256=digest(data),
                empirical_status="not_tested", data=deepcopy(data))
