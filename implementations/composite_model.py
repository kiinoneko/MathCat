"""Static checks for composite model descriptions. Never dispatch a method."""
import argparse
from graphlib import TopologicalSorter
import json
import sys

from jsonschema import ValidationError

from .registry import ROOT, read, validate_record, validate_schema
from .service import METHODS, strict_loads


def validate_model(model, root=ROOT, *, new=False):
    """Validate the description and its references, without registering it."""
    # Overflowing JSON exponents can become infinities even with parse_constant.
    json.dumps(model, allow_nan=False)
    validate_schema(model, root / "governance/composite-model.schema.json")

    records = root / "knowledge/records"
    if new and (records / f"{model['id']}.json").exists():
        raise ValueError(f"{model['id']}: model ID already registered")

    variables, parameters = model["state_variables"], model["parameters"]
    overlap = variables.keys() & parameters.keys()
    if overlap:
        raise ValueError(f"ambiguous quantities: {sorted(overlap)}")
    quantities = variables.keys() | parameters.keys()
    methods = model["methods"]
    dependencies = TopologicalSorter()
    for alias, step in methods.items():
        missing = set(step["quantities"]) - quantities
        if missing:
            raise ValueError(f"{alias}: unknown quantities: {sorted(missing)}")
        parents = step["depends_on"]
        missing = parents.keys() - methods.keys()
        if missing or alias in parents:
            raise ValueError(f"{alias}: invalid dependency: {sorted(missing or {alias})}")
        dependencies.add(alias, *parents)
    dependencies.prepare()  # Detect cycles only. No scheduling or data transfer.

    checked = {}
    for alias, step in methods.items():
        key = step["knowledge_id"]
        if key == model["id"]:
            raise ValueError(f"{alias}: model cannot cite itself")
        if key not in checked:
            path = records / f"{key}.json"
            if not path.is_file():
                raise ValueError(f"{alias}: unknown knowledge ID {key}")
            record = read(path)
            if record["id"] != key or record["verification"]["status"] != "verified":
                raise ValueError(f"{alias}: unverified or mismatched knowledge {key}")
            validate_record(record, root)
            implementation = record["implementation"]
            checked[key] = None if implementation is None else implementation["symbol"]
        method = step["method"]
        if method != checked[key] or (
            method is not None and (method not in METHODS or METHODS[method][0] != key)
        ):
            raise ValueError(f"{alias}: method does not match {key}")


def main():
    parser = argparse.ArgumentParser(description="複合モデル登録票を標準入力から1件検査する")
    parser.add_argument("--new", action="store_true", help="正式登録済みのモデルIDを拒否する")
    args = parser.parse_args()
    try:
        model = strict_loads(sys.stdin.read())
        validate_model(model, new=args.new)
    except ValidationError as exc:
        print(f"{exc.json_path}: {exc.message}", file=sys.stderr)
        return 2
    except (ValueError, OSError, KeyError, RecursionError) as exc:
        print(f"Invalid model: {exc}", file=sys.stderr)
        return 2
    print(f"{model['id']}: description and references checked")
    return 0


if __name__ == "__main__":
    sys.exit(main())
