"""Compute a bounded I job. Do not accept precomputed or executable input."""
import argparse
import json
import sys

from jsonschema import ValidationError

from ..pipeline.control import MAX_BYTES
from ..registry import ROOT, validate_schema
from ..visualization.export import _csv
from ..visualization.decision import png
from .analysis import run
from .contract import parse


def render(raw, fmt="json"):
    result = run(parse(raw))
    validate_schema(result, ROOT / "interfaces/decision-result.schema.json")
    if fmt == "csv":
        return _csv(result)
    if fmt == "png":
        return png(result)
    if fmt != "json":
        raise ValueError("unknown decision format")
    return (json.dumps(result, sort_keys=True, ensure_ascii=False, allow_nan=False,
                       separators=(",", ":"))+"\n").encode()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("format", nargs="?", default="json", choices=["json","csv","png"])
    args = parser.parse_args()
    try:
        payload = render(sys.stdin.buffer.read(MAX_BYTES+1),args.format)
    except (ValidationError, ValueError, TypeError, ArithmeticError, LookupError, RuntimeError, OSError) as exc:
        message = exc.message if isinstance(exc, ValidationError) else str(exc)
        print(json.dumps(dict(status="rejected", reason=message[:500])), file=sys.stderr)
        return 2
    sys.stdout.buffer.write(payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
