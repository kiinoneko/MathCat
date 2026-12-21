"""Verify current file pins and compare all four public cases with and without reuse."""
from hashlib import sha256
import json

from implementations.integration.adapter import exchange
from implementations.integration.catalog import PATH, encoded
from implementations.registry import ROOT, read, validate_repository
from verification.replay_005_J import NAMES, trial


def verify_files():
    latest = read(ROOT / "verification/catalog-006.json")
    previous = read(ROOT / "verification/catalog-005-J.json")
    files = {**previous["sha256"], **latest["sha256"]}
    for name, expected in files.items():
        if sha256((ROOT/name).read_bytes()).hexdigest() != expected:
            raise ValueError("changed file: "+name)
    if PATH.read_text(encoding="utf-8") != encoded():
        raise ValueError("inventory mismatch")
    return len(files)


def compare_examples():
    previous = read(ROOT / "verification/catalog-005-J.json")
    differences, hashes = [], {}
    for name in NAMES:
        original, outputs, _ = trial(name)
        data = read(ROOT / f"models/integration/{name}.json")
        _, candidate, receipt = exchange(**data, reuse_schemas=True)
        if not receipt["compatible"] or receipt["status"] != "ok" or original != candidate:
            raise ValueError("exchange mismatch: "+name)
        for path, payload in outputs.items():
            hashes[path] = sha256(payload).hexdigest()
            if hashes[path] != previous["outputs"][path]:
                if not path.endswith(".png"):
                    raise ValueError("reference mismatch: "+path)
                differences.append(path)
    if hashes.keys() != previous["outputs"].keys():
        raise ValueError("missing reference output")
    return dict(domains=list(NAMES), outputs=hashes, rendering_differences=differences)


if __name__ == "__main__":
    print(json.dumps(dict(files=verify_files(), records=validate_repository(),
                          **compare_examples()), indent=2))
