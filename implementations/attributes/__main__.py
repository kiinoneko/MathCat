"""Run one bounded attribute job on UTF-8 standard input."""
import json
import sys

from jsonschema import ValidationError

from ..pipeline.control import MAX_BYTES
from ..service import strict_loads
from .output import execute


def render(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("attribute job byte limit exceeded")
    data = execute(strict_loads(raw.decode("utf-8")))
    return json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def main():
    try:
        encoded = render(sys.stdin.buffer.read(MAX_BYTES + 1))
    except (ValidationError, ValueError, TypeError, ArithmeticError, OSError, KeyError,
            RuntimeError, RecursionError) as exc:
        reason = exc.message if isinstance(exc, ValidationError) else str(exc)
        print(json.dumps({"status": "rejected", "reason": reason[:500]}), file=sys.stderr)
        return 2
    print(encoded)
    return 0


if __name__ == "__main__":
    sys.exit(main())
