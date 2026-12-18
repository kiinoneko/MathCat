"""One reproducible result with separate interval and error semantics."""
from copy import deepcopy

from ..numeric import checked
from ..pipeline.history import digest
from .contract import validate
from .estimate import estimate
from .propagation import propagate
from .randomness import posterior, resample, simulate
from .scenarios import evaluate
from .testing import compare


@checked
def run(job):
    data = validate(job)
    result = dict(schema_version="0.1.0", request=deepcopy(job), request_sha256=digest(job),
                  empirical_status="not_tested", causal_status="not_assessed")
    summary = None
    if data:
        spec = job["sample"]
        summary = estimate(spec, data)
        result.update(evidence=data, estimate=summary)
        if "tests" in spec:
            result["testing"] = compare(spec, data, summary)
        if "prior" in spec:
            result["posterior"] = posterior(spec, summary)
        if "bootstrap" in spec:
            result["bootstrap"] = resample(spec, data)
    if "simulation" in job:
        result["simulation"] = simulate(job["simulation"])
    if "propagation" in job:
        result["propagation"] = propagate(job["propagation"], summary, data and data["unit"])
    if "scenarios" in job:
        result["scenarios"] = evaluate(job["scenarios"])
    return result
