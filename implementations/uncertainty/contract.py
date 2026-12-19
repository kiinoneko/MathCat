"""Validate evidence and explicitly gate population inference."""
from ..pipeline.control import MAX_BYTES, plan_limits
from ..registry import ROOT, validate_schema
from ..service import strict_loads


def parse(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("uncertainty input too large")
    return strict_loads(raw.decode("utf-8"))


def evidence(spec):
    rows = spec["rows"]
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("duplicate sampling unit")
    omitted = [r["id"] for r in rows if r["value"] is None]
    if omitted and spec["missing"] == "reject":
        raise ValueError("missing observation")
    values = [r["value"] for r in rows if r["value"] is not None]
    if not values or any(0 < abs(x) < 1e-12 for x in values):
        raise ValueError("empty sample or observation below numeric limit")
    risks = []
    if omitted and spec["missing"] != "mcar":
        risks.append("unknown_missing_mechanism")
    if spec["basis"] == "estimated":
        risks.append("estimates_are_not_raw_observations")
    if spec["design"] != "iid":
        risks.append("iid_not_asserted")
    if spec["bias"] != "assumed_absent":
        risks.append("selection_bias_unresolved")
    if spec["model"] != "descriptive" and risks:
        raise ValueError(", ".join(risks))
    if spec["model"] == "bernoulli" and any(x not in (0, 1) for x in values):
        raise ValueError("binary recorded outcomes required")
    return dict(values=values, n=len(values), submitted=len(rows), missing_ids=omitted,
                inference_blockers=risks, basis=spec["basis"], unit=spec["unit"],
                measurement=spec["measurement"], target="recorded_values")


def validate(job):
    validate_schema(job, ROOT / "interfaces/uncertainty.schema.json")
    plan_limits(job)
    if "sample" in job:
        return evidence(job["sample"])
