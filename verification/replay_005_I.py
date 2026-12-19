"""Regenerate the four reference jobs and compare numeric and rendering hashes."""
import argparse
from hashlib import sha256
from pathlib import Path
import json

from implementations.registry import ROOT, read
from implementations.decision.__main__ import render
from implementations.decision.analysis import run
from implementations.visualization.export import _csv
from implementations.visualization.decision import png


def replay(destination=None, strict=False):
    if destination is not None:
        destination.mkdir()
    else:
        catalog = read(ROOT/"verification/catalog-005-I.json")
        for name, checksum in catalog["sha256"].items():
            if sha256((ROOT/name).read_bytes()).hexdigest() != checksum:
                raise ValueError("changed reference "+name)
    hashes, differences = {}, []
    for name in ("portfolio","surface","limits","flow"):
        raw = (ROOT/f"models/decision/{name}.json").read_bytes()
        encoded = render(raw)
        result = json.loads(encoded)
        fresh = run(result["request"])
        if result != fresh or result["request"] != json.loads(raw):
            raise ValueError("unstable analysis or request mismatch "+name)
        outputs = {"json":encoded,"csv":_csv(fresh)}
        if name in ("portfolio","limits"):
            outputs["png"] = png(fresh)
        for fmt, data in outputs.items():
            repeated = {"json":lambda: (json.dumps(fresh, sort_keys=True, ensure_ascii=False,
                          allow_nan=False, separators=(",", ":"))+"\n").encode(),
                        "csv":lambda: _csv(result), "png":lambda: png(result)}[fmt]()
            key = name+"."+fmt
            if data != repeated:
                raise ValueError("unstable export "+key)
            hashes[key] = sha256(data).hexdigest()
            if destination is not None:
                (destination/key).write_bytes(data)
            elif hashes[key] != catalog["outputs"][key]:
                if strict or fmt != "png":
                    raise ValueError("saved hash mismatch "+key)
                differences.append(key)
    if destination is not None:
        (destination/"hashes.json").write_text(json.dumps(hashes,indent=2)+"\n",encoding="utf-8")
    elif hashes.keys() != catalog["outputs"].keys():
        raise ValueError("missing reference output")
    print(json.dumps(dict(exports=len(hashes), rendering_differences=differences)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write",type=Path)
    parser.add_argument("--strict-images",action="store_true")
    args = parser.parse_args()
    replay(args.write,args.strict_images)
