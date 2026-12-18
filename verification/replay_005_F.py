"""Rebuild numeric layers and all five artifacts twice from frozen C/D/E outputs."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

from implementations.registry import ROOT, read
from implementations.visualization import job
from implementations.visualization.export import export

# Stable stems distinguish the two saddle examples and the two uses of timeline.
CASES = (
    ("C1", "terrain", "convex", "Convex potential"),
    ("C2", "terrain", "saddle", "Saddle in a cross term"),
    ("C3", "terrain", "constrained", "An active constraint shifts the minimum"),
    ("C4", "terrain", "attributes", "Two normalizations of the same space"),
    ("D1", "evolution", "stable", "Motion toward equilibrium"),
    ("D2", "evolution", "saddle", "Flow near a saddle"),
    ("D3", "evolution", "map", "A discrete two-axis map"),
    ("D4", "evolution", "chain", "Two-state Markov chain"),
    ("D5", "evolution", "switch", "A change in the field and constraint"),
    ("E1", "attributes", "quality", "Variation, constant values and gaps"),
    ("E2", "attributes", "weights", "Changing the weights"),
    ("E3", "attributes", "timeline", "Two dates in one coordinate frame"),
    ("F5", "overlay", "overlay-source", "A path through constrained PCA space"),
)
FOLDERS = {"terrain": "terrain-005-C", "evolution": "evolution-005-D",
           "attributes": "attributes-005-E", "overlay": "visual-005-F"}


def examples():
    for key, target, stem, title in CASES:
        locator = f"verification/{FOLDERS[target]}/{stem}.json"
        yield key, job(target, read(ROOT / locator), title, locator)


def hashes(payloads):
    return {fmt: sha256(raw).hexdigest() for fmt, raw in payloads.items()}


def replay(destination=None):
    results = {}
    for key, request in examples():
        start = perf_counter()
        outputs = export(request)
        elapsed = perf_counter()-start
        if outputs != export(request):
            raise ValueError("non-reproducible export "+key)
        if destination is not None:
            for fmt, payload in outputs.items():
                (destination / f"{key}.{fmt}").write_bytes(payload)
        results[key] = dict(source=request["source"]["locator"],
                            data_sha256=json.loads(outputs["json"])["data_sha256"],
                            first_export_seconds=round(elapsed, 4),
                            bytes={k: len(v) for k, v in outputs.items()},
                            sha256=hashes(outputs))
    return results


def check(results, strict_images=False):
    recorded = read(ROOT / "verification/catalog-005-F.json")
    for path, expected in recorded["sha256"].items():
        if sha256((ROOT/path).read_bytes()).hexdigest() != expected:
            raise ValueError("snapshot file differs: "+path)
    rendering_differences = []
    for key, entry in results.items():
        original = recorded["execution_records"][key]
        for fmt, digest in entry["sha256"].items():
            if digest != original["sha256"][fmt]:
                if strict_images or fmt in ("csv", "json"):
                    raise ValueError("digest mismatch: "+key+"."+fmt)
                rendering_differences.append(key+"."+fmt)
    print(json.dumps(dict(cases=len(results), rendered_bytes_differ=rendering_differences)))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", type=Path, help="new output directory, must not exist")
    parser.add_argument("--strict-images", action="store_true")
    args = parser.parse_args()
    if args.write:
        args.write.mkdir()
    results = replay(args.write)
    if args.write:
        (args.write/"records.json").write_text(json.dumps(results, indent=2)+"\n", encoding="utf-8")
    else:
        check(results, args.strict_images)


if __name__ == "__main__":
    main()
