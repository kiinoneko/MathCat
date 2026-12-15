"""Content-addressed evidence for deterministic replay in a matching environment."""
from copy import deepcopy
from fractions import Fraction
from hashlib import sha256
from importlib.metadata import version
import json
import platform
import re
import subprocess

from ..registry import ROOT, read
from ..service import METHODS
from .contracts import CONTRACTS, VERSION


def digest(value):
    raw = json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                     separators=(",", ":")).encode()
    return sha256(raw).hexdigest()


def environment():
    commit = dirty = None
    try:
        def git(*args):
            return subprocess.check_output(["git", "--no-optional-locks", *args], cwd=ROOT,
                                           stderr=subprocess.DEVNULL, timeout=5).decode().strip()

        if git("rev-parse", "--show-toplevel") == str(ROOT):
            candidate = git("rev-parse", "HEAD")
            if re.fullmatch("[0-9a-f]{40}", candidate):
                commit = candidate
                dirty = bool(git("status", "--porcelain", "--untracked-files=normal"))
    except (OSError, subprocess.SubprocessError, UnicodeError):
        pass
    patterns = ("implementations/**/*.py", "interfaces/*.schema.json", "governance/*.schema.json",
                "knowledge/records/*.json", "verification/records/*.json", "requirements-dev.txt")
    hashes = {p.relative_to(ROOT).as_posix(): sha256(p.read_bytes()).hexdigest()
              for pattern in patterns for p in ROOT.glob(pattern)}
    return {"commit_sha": commit, "dirty": dirty, "source_sha256": digest(hashes),
            "python": platform.python_version(), "system": platform.system(),
            "machine": platform.machine(),
            "packages": {k: version(k) for k in ("jsonschema", "numpy", "scipy", "sympy", "mpmath")}}


def normalization(method, data):
    """Report normalizers intrinsic to the two existing probability methods."""
    if method == "markov":
        return {"arithmetic": "rational", "initial_total": str(sum(map(Fraction, data["initial"]))),
                "row_totals": [str(sum(map(Fraction, row))) for row in data["transition"]]}
    if method == "information":
        import numpy as np
        return {"arithmetic": "float64", "joint_total": float(np.asarray(data["joint"], dtype=float).sum())}
    return None


def new_record(entry, step):
    key = METHODS[step.method][0]
    spec = step.variant.contract if step.variant else CONTRACTS[step.method]
    evidence = read(ROOT / f"knowledge/records/{key}.json")["verification"]["record"]
    return {"alias": entry["uses"], "method": step.method, "knowledge_id": key,
            "parents": sorted(step.parents), "inputs": {}, "outputs": {},
            "transfers": [], "reason": None, "fixed": ({"profile": entry["profile"]} if step.variant else dict(spec.fixed)),
            "precision": spec.precision, "conditions": spec.conditions,
            "ports": {"inputs": {k: v.describe() for k, v in step.inputs.items()},
                      "outputs": {k: v.describe() for k, v in step.outputs.items()}},
            "verification_record": evidence, "verification_sha256": sha256((ROOT / evidence).read_bytes()).hexdigest(),
            "seed": None, "normalization": None}


def report(plan, status, order, attempts, records, runtime):
    return deepcopy({"schema_version": VERSION, "status": status, "run_id": plan["run_id"],
                     "model_id": plan["model"]["id"], "plan_sha256": digest(plan), "plan": plan,
                     "environment": runtime, "order": order, "attempted": attempts,
                     "steps": records, "mathematical_review": "not_assessed",
                     "empirical_review": "not_assessed"})
