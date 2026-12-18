"""Read a single execution plan; return an evidence record on stdout."""
import argparse
import json
import sys

from jsonschema import ValidationError

from ..registry import ROOT, validate_schema
from ..service import strict_loads
from .contracts import catalog
from .control import MAX_BYTES
from .engine import execute


def main():
    parser = argparse.ArgumentParser(description="MathCat の数理機能を接続して実行する")
    parser.add_argument("--catalog", action="store_true", help="使用可能な手法と入出力を表示する")
    args = parser.parse_args()
    if args.catalog:
        print(json.dumps(catalog(), ensure_ascii=False, indent=2))
        return 0
    try:
        raw = sys.stdin.buffer.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("plan byte limit exceeded")
        result = execute(strict_loads(raw.decode("utf-8")))
        validate_schema(result, ROOT / "interfaces/pipeline-result.schema.json")
        encoded = json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2)
    except (ValidationError, ValueError, TypeError, ArithmeticError, OSError, KeyError, RecursionError) as exc:
        message = exc.message if isinstance(exc, ValidationError) else str(exc)
        print(json.dumps({"status": "invalid_input", "reason": message[:500]}), file=sys.stderr)
        return 2
    print(encoded)
    return 0 if result["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
