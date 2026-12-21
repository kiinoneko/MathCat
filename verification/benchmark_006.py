"""Measure the two local exchange modes on public examples. Emits JSON only."""
from copy import deepcopy
from datetime import datetime, timezone
from itertools import permutations
import json
from statistics import median
from time import perf_counter_ns, process_time_ns

from implementations.integration.adapter import exchange
from implementations.registry import ROOT, read
from implementations.service import METHODS

PROFILES = {
    "chain": ["differential"],
    "batch": ["quadratic_potential"] * 8,
    "mixed": ["dijkstra", "quadratic_potential"] * 4,
}


def workload(profile):
    steps, raw, mapping = {}, {}, {}
    for i, method in enumerate(PROFILES[profile]):
        key = "step"+str(i)
        record = read(ROOT / f"knowledge/records/{METHODS[method][0]}.json")
        data = deepcopy(record["examples"][0]["input"])
        if method == "dijkstra":
            data["source"] = sorted(data["graph"])[i//2]
        elif method == "quadratic_potential":
            data["x"][0] += i
        req = dict(schema_version="0.1.0", request_id=key, method=method, data=data,
                   context=dict(purpose=profile, assumptions=["synthetic test"],
                                data_basis="simulated", units={"data": "dimensionless"}))
        steps[key] = dict(function="method."+method, version="0.1.0", input=req)
        raw[key], mapping[key] = data, key+" unchanged"
    job = dict(id="benchmark", purpose=profile, schema_version="0.1.0", steps=steps,
               max_calls=len(steps), source=dict(repository="kiinoneko/MathCat",
               revision="006", locator="verification/benchmark_006.py", basis="simulated"))
    return job, raw, mapping


def measure():
    inputs = {k: workload(k) for k in PROFILES}
    reference = {}
    rows = []
    start = datetime.now(timezone.utc)
    for n, order in enumerate(permutations(PROFILES), 1):
        for reuse in ((False, True) if n % 2 else (True, False)):
            for name in order:
                t, cpu = perf_counter_ns(), process_time_ns()
                req, resp, receipt = exchange(*inputs[name], reuse_schemas=reuse)
                elapsed, cost = perf_counter_ns()-t, process_time_ns()-cpu
                if (not receipt["compatible"] or receipt["status"] != "ok"
                        or resp["report"]["calls"] != len(PROFILES[name])):
                    raise ValueError("incomplete exchange " + name)
                outputs = (req, resp, receipt)
                if outputs != reference.setdefault(name, deepcopy(outputs)):
                    raise ValueError("non-identical replay " + name)
                rows.append(dict(pair=n, reuse=reuse, profile=name, elapsed_ns=elapsed, cpu_ns=cost))
    summary = {}
    for name in PROFILES:
        summary[name] = {}
        for column in ("elapsed_ns", "cpu_ns"):
            a, b = ([r[column] for r in rows if r["profile"] == name and r["reuse"] == flag]
                    for flag in (False, True))
            old, new = median(a), median(b)
            summary[name][column] = dict(plain=old, reuse=new, reduction=1-new/old,
                                         faster_pairs=sum(y < x for x, y in zip(a, b, strict=True)))
    return dict(start_utc=start.isoformat(), end_utc=datetime.now(timezone.utc).isoformat(),
                trials=rows, summary=summary)


if __name__ == "__main__":
    print(json.dumps(measure(), indent=2, allow_nan=False))
