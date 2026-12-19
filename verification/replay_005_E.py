"""Replay static, dynamic, and attribute records in the saved numerical environment."""
from copy import deepcopy
from hashlib import sha256

from implementations.attributes.output import execute, replay_input
from implementations.pipeline.engine import execute as run_plan
from implementations.registry import ROOT, read, validate_schema


def snapshots(record):
    report = record["analysis"]
    if record["kind"] == "single":
        return [report]
    return [report["baseline"], report["alternative"]]


def pipelines(record):
    link = record["connection"]
    if link is not None:
        yield link["static"]["pipeline"]
        if link["dynamic"] is not None:
            for segment in link["dynamic"]["segments"]:
                yield segment["pipeline"]


def normalize(record):
    result = deepcopy(record)
    for item in [*snapshots(result), *pipelines(result)]:
        # Source hash, library versions, numerical results and inputs must still agree.
        for key in ("commit_sha", "dirty"):
            item["environment"].pop(key)
    return result


def main():
    catalog = read(ROOT / "verification/catalog-005-E.json")
    for name in ("quality", "weights", "timeline"):
        relative = f"verification/attributes-005-E/{name}.json"
        path = ROOT / relative
        if sha256(path.read_bytes()).hexdigest() != catalog["sha256"][relative]:
            raise ValueError(f"{name}: changed record")
        saved = read(path)
        validate_schema(saved, ROOT / "interfaces/attributes-result.schema.json")
        job = replay_input(saved)
        if job != read(ROOT / f"models/attributes/{name}.json"):
            raise ValueError(f"{name}: input mismatch")
        for item in [*snapshots(saved), *pipelines(saved)]:
            env = item["environment"]
            if env["dirty"] is not False or env["commit_sha"] != catalog["tested_sha"]:
                raise ValueError(f"{name}: source checkout mismatch")
        fresh = execute(job)
        for trace in pipelines(fresh):
            if run_plan(trace["plan"]) != trace:
                raise ValueError(f"{name}: pipeline replay mismatch")
        if normalize(saved) != normalize(fresh):
            raise ValueError(f"{name}: check source digest, environment and results")
        print(name, len(snapshots(saved)), "snapshots,", len(list(pipelines(saved))), "plans matched")


if __name__ == "__main__":
    main()
