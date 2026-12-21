"""Schema and referential validation; not a mathematical proof checker."""
import hashlib
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


# Only these local, self-contained schemas are eligible within one exchange.
_EXCHANGE_SCHEMAS = frozenset(ROOT / name for name in (
    "interfaces/exchange.schema.json", "interfaces/integration.schema.json",
    "interfaces/integration-result.schema.json", "interfaces/request.schema.json",
    "interfaces/response.schema.json", "governance/knowledge.schema.json",
    "verification/record.schema.json",
))


def validate_schema(value, schema_path, *, _checked=None):
    if _checked is None or schema_path not in _EXCHANGE_SCHEMAS:
        schema = read(schema_path)
        Draft202012Validator.check_schema(schema)
    else:
        # Evict before I/O. Only a successful schema check can restore this entry.
        previous = _checked.pop(schema_path, None)
        raw = schema_path.read_bytes()
        schema = json.loads(raw.decode("utf-8"))
        if previous != raw:
            Draft202012Validator.check_schema(schema)
        _checked[schema_path] = raw
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(value)


def local_path(root, name):
    if not isinstance(name, str) or not name or Path(name).is_absolute():
        raise ValueError("repository-relative path required")
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError(f"missing or unsafe path: {name}")
    return path


def validate_record(record, root=ROOT, *, _checked=None):
    validate_schema(record, root / "governance/knowledge.schema.json", _checked=_checked)
    if record["verification"]["status"] == "candidate":
        raise ValueError("candidate belongs in inbox")
    tax = read(root / "taxonomy/msc2020-crosswalk.json")
    cats = {c["id"] for c in tax["categories"]}
    cls = record["classification"]
    if not set(cls["local"]) <= cats:
        raise ValueError("unknown local classification")
    allowed = set(tax["msc_roots"]) if cls["granularity"] == "root" else set(tax.get("msc_details", {}))
    if not set(cls["msc2020"]) <= allowed:
        raise ValueError("unverified MSC code")
    by_cat = {c["id"]: set(c["msc_roots"]) for c in tax["categories"]}
    mapped = set().union(*(by_cat[c] for c in cls["local"]))
    if not {c[:2] for c in cls["msc2020"]} <= mapped:
        raise ValueError("MSC/local crosswalk mismatch")
    sources = read(root / "sources/catalog.json")["sources"]
    if not set(record["sources"]) <= {s["id"] for s in sources}:
        raise ValueError("missing source")
    local_path(root, record["proof"]["path"])
    if record["implementation"] is not None:
        local_path(root, record["implementation"]["path"])
    for related in record["related"]:
        if related == record["id"]:
            raise ValueError("self reference")
        local_path(root, f"knowledge/records/{related}.json")
    if record["verification"]["status"] == "verified":
        path = local_path(root, record["verification"]["record"])
        audit = read(path)
        validate_schema(audit, root / "verification/record.schema.json", _checked=_checked)
        if audit["result"] != "pass" or record["id"] not in audit["target_ids"]:
            raise ValueError("verification does not cover record")
        required = {f"knowledge/records/{record['id']}.json", record["proof"]["path"]}
        if record["implementation"] is not None:
            required.add(record["implementation"]["path"])
        else:
            required.update({f"knowledge/connections/{record['id']}.json",
                             f"knowledge/{record['id']}.md", "sources/catalog.json",
                             "governance/connection.schema.json", "governance/knowledge.schema.json"})
        if not required <= set(audit["artifacts"]):
            raise ValueError("incomplete verification hashes")
        for name, expected in audit["artifacts"].items():
            actual = hashlib.sha256(local_path(root, name).read_bytes()).hexdigest()
            if actual != expected:
                raise ValueError(f"stale verification: {name}")


def validate_repository(root=ROOT):
    for p in [root / "governance/knowledge.schema.json", root / "verification/record.schema.json"]:
        Draft202012Validator.check_schema(read(p))
    tax = read(root / "taxonomy/msc2020-crosswalk.json")
    roots = tax["msc_roots"]
    if len(roots) != 63 or len(set(roots)) != 63:
        raise ValueError("MSC2020 root inventory mismatch")
    ids = [c["id"] for c in tax["categories"]]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate taxonomy ID")
    if {v for c in tax["categories"] for v in c["msc_roots"]} != set(roots):
        raise ValueError("incomplete crosswalk")
    if any(not set(c["related"]) <= set(ids) for c in tax["categories"]):
        raise ValueError("broken taxonomy relation")
    sources = read(root / "sources/catalog.json")["sources"]
    if len({s["id"] for s in sources}) != len(sources):
        raise ValueError("duplicate source ID")
    records = list((root / "knowledge/records").glob("*.json"))
    seen = set()
    for path in records:
        rec = read(path)
        if rec["id"] in seen or path.stem != rec["id"]:
            raise ValueError("duplicate or misplaced ID")
        expected_prefix = {"theorem": "MC-KN-", "definition": "MC-KN-", "algorithm": "MC-ALG-", "model": "MC-MOD-"}[rec["kind"]]
        if not rec["id"].startswith(expected_prefix):
            raise ValueError("ID kind mismatch")
        seen.add(rec["id"])
        validate_record(rec, root)
    from .explore import check_connections
    check_connections(root)
    return len(records)


if __name__ == "__main__":
    print(f"Registry checks passed: {validate_repository()} records")
