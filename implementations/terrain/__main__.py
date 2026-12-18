"""JSON output for static fields, sampled grids and paired scenarios."""
import argparse
import json
import sys

from jsonschema import ValidationError

from ..pipeline.control import MAX_BYTES
from ..registry import ROOT, validate_schema
from ..service import strict_loads
from .analysis import analyze, compare


def render(raw, paired=False):
    if len(raw) > MAX_BYTES:
        raise ValueError("terrain byte limit exceeded")
    data = strict_loads(raw.decode("utf-8"))
    if paired:
        if not isinstance(data, dict) or data.keys() != {"baseline", "alternative"}:
            raise ValueError("two named scenarios required")
        result = compare(**data)
        records = [result["baseline"], result["alternative"]]
    else:
        result = analyze(data)
        records = [result]
    for record in records:
        validate_schema(record["pipeline"], ROOT / "interfaces/pipeline-result.schema.json")
    validate_schema(result, ROOT / "interfaces/terrain-result.schema.json")
    return (json.dumps(result, ensure_ascii=False, allow_nan=False, separators=(",", ":")),
            0 if all(r["execution"] == "ok" for r in records) else 1)


def main():
    parser = argparse.ArgumentParser(description="静的地形を評価して証跡付きの JSON を出力する")
    parser.add_argument("--compare", action="store_true", help="同じ対象の二つの仮定を比較する")
    args = parser.parse_args()
    try:
        data, code = render(sys.stdin.buffer.read(MAX_BYTES + 1), args.compare)
    except (ValidationError, ValueError, TypeError, ArithmeticError, OSError, KeyError, RecursionError) as exc:
        message = exc.message if isinstance(exc, ValidationError) else str(exc)
        print(json.dumps({"status": "rejected", "reason": message[:500]}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(data)
    return code


if __name__ == "__main__":
    sys.exit(main())
