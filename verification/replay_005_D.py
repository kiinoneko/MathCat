"""Strict replay in the recorded Python environment, allowing a docs-only commit."""
from implementations.evolution.output import simulate
from implementations.pipeline.engine import execute
from implementations.registry import ROOT, read


def compare_trace(saved, current):
    for trace in (saved, current):
        for key in ("commit_sha", "dirty"):
            trace["environment"].pop(key, None)
    if saved != current:
        raise ValueError("trace mismatch; check source digest and environment")


def main():
    for name in ("stable", "map", "saddle", "chain", "switch"):
        saved = read(ROOT / f"verification/evolution-005-D/{name}.json")
        request = read(ROOT / f"models/dynamic/{name}.json")
        current = simulate(request)
        for previous, new in zip(saved["segments"], current["segments"], strict=True):
            trace = previous["pipeline"]
            compare_trace(trace, execute(trace["plan"]))
            compare_trace(trace, new["pipeline"])
        if saved != current:
            raise ValueError(f"{name}: result mismatch")
        print(name, len(saved["samples"]), "samples,", len(saved["segments"]), "plans matched")


if __name__ == "__main__":
    main()
