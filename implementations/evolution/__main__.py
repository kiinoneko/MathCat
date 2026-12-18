"""Read one bounded UTF-8 request. Never load user paths or expressions."""
import json
import sys

from jsonschema import ValidationError

from ..pipeline.control import MAX_BYTES
from ..service import strict_loads
from .output import simulate


def render(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("evolution byte limit exceeded")
    result = simulate(strict_loads(raw.decode("utf-8")))
    return json.dumps(result, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def main():
    try:
        data = render(sys.stdin.buffer.read(MAX_BYTES + 1))
    except (ValidationError, ValueError, TypeError, ArithmeticError, OSError, KeyError,
            RuntimeError, RecursionError) as exc:
        reason = exc.message if isinstance(exc, ValidationError) else str(exc)
        print(json.dumps(dict(status="rejected", reason=reason[:500])), file=sys.stderr)
        return 2
    print(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
