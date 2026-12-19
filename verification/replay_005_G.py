"""Reproduce G, E, C, D, pipeline and F data in the recorded environment."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from implementations.network.output import encode, render
from implementations.network.bridge import visualize
from implementations.pipeline.engine import execute
from implementations.registry import ROOT, read
from verification.replay_005_E import normalize, pipelines, snapshots

SAVED = ROOT / "verification/network-005-G"


def check_record(current, saved, sha):
    if saved["linked"]:
        for item in [*snapshots(saved["linked"]), *pipelines(saved["linked"])]:
            env = item["environment"]
            if env["commit_sha"] != sha or env["dirty"] is not False:
                raise ValueError("unexpected reference checkout")
        for trace in pipelines(current["linked"]):
            if execute(trace["plan"]) != trace:
                raise ValueError("pipeline changed")
        current = dict(current, linked=normalize(current["linked"]))
        saved = dict(saved, linked=normalize(saved["linked"]))
    if current != saved:
        raise ValueError("numerical or environment mismatch")


def artifacts(record):
    files = {"json": encode(record), "csv": encode(record, "csv")}
    for i in range(len(record["frames"])):
        files[f"{i}.png"] = encode(record, "png", frame=i)
    if record["linked"]:
        for view in ("attributes", "terrain", "evolution", "overlay"):
            payloads = visualize(record, view, ("json", "csv", "png"))
            files.update({view+"."+fmt: data for fmt, data in payloads.items()})
    return files


def replay(destination=None, strict=False):
    if destination:
        destination.mkdir()
    else:
        catalog = read(ROOT / "verification/catalog-005-G.json")
        for name, expected in catalog["sha256"].items():
            if sha256((ROOT/name).read_bytes()).hexdigest() != expected:
                raise ValueError("changed reference file "+name)
    hashes, differences = {}, []
    for stem in ("layers", "linked"):
        raw = (ROOT/f"models/network/{stem}.json").read_bytes()
        current = json.loads(render(raw))
        if current != json.loads(render(raw)):
            raise ValueError("non-repeatable analysis")
        recorded = current if destination else read(SAVED/(stem+".json"))
        if not destination:
            check_record(current, recorded, catalog["tested_sha"])
        # F embeds the hash of the complete upstream result including its Git SHA.
        outputs = artifacts(recorded)
        if outputs != artifacts(recorded):
            raise ValueError("non-repeatable export")
        for suffix, data in outputs.items():
            key = stem+"."+suffix
            hashes[key] = sha256(data).hexdigest()
            if destination:
                (destination/key).write_bytes(data)
            elif hashes[key] != catalog["outputs"][key]:
                if strict or not key.endswith(".png"):
                    raise ValueError("export mismatch "+key)
                differences.append(key)
    if destination:
        (destination/"hashes.json").write_text(json.dumps(hashes, indent=2)+"\n", encoding="utf-8")
    elif hashes.keys() != catalog["outputs"].keys():
        raise ValueError("missing exports")
    print(json.dumps(dict(exports=len(hashes), image_differences=differences)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", type=Path)
    parser.add_argument("--strict-images", action="store_true")
    args = parser.parse_args()
    replay(args.write, args.strict_images)
