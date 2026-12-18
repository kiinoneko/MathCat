"""Canonical, validated snapshots with explicit relationship coverage."""
import json
from copy import deepcopy
from dataclasses import dataclass

from ..pipeline.control import MAX_BYTES
from ..registry import ROOT, validate_schema
from ..service import strict_loads


@dataclass
class Frame:
    data: dict
    ids: tuple
    edges: dict

    def status(self, u, v):
        if u == v:
            return "excluded"
        pair = (u, v) if self.data["directed"] else tuple(sorted((u, v)))
        if pair in self.edges:
            return self.edges[pair]["status"]
        return "absent" if self.data["coverage"] == "complete" else "unknown"


def validate(job):
    if len(json.dumps(job, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()) > MAX_BYTES:
        raise ValueError("network byte limit exceeded")
    validate_schema(job, ROOT / "interfaces/network.schema.json")
    result, directions = {}, {}
    for f in deepcopy(job["frames"]):
        layer = f["layer"]
        key = layer, f["time"]
        if key in result or directions.setdefault(layer, f["directed"]) != f["directed"]:
            raise ValueError("duplicate frame or direction change within layer")
        ids = tuple(sorted(n["id"] for n in f["nodes"]))
        if len(set(ids)) != len(ids):
            raise ValueError("duplicate vertex")
        edges = {}
        for e in f["edges"]:
            u, v = e["u"], e["v"]
            if u == v or u not in ids or v not in ids:
                raise ValueError("loop or undeclared endpoint")
            if not f["directed"] and v < u:
                u, v = e["u"], e["v"] = v, u
            if (u, v) in edges or (f["coverage"] == "complete" and e["status"] == "unknown"):
                raise ValueError("duplicate pair or inconsistent coverage")
            edges[u, v] = e
        f["nodes"].sort(key=lambda n: n["id"])
        f["edges"] = [edges[p] for p in sorted(edges)]
        result[key] = Frame(f, ids, edges)
    return [result[k] for k in sorted(result)]


def parse(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("network byte limit exceeded")
    return strict_loads(raw.decode("utf-8"))
