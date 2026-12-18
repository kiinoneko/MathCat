"""Read a single bounded job from stdin."""
import argparse
import json
import sys

from jsonschema import ValidationError

from ..pipeline.control import MAX_BYTES
from .output import render


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("format", nargs="?", default="json", choices=["json", "csv", "png"])
    parser.add_argument("--view", default="network",
                        choices=["network", "attributes", "terrain", "evolution", "overlay"])
    parser.add_argument("--frame", type=int, default=0)
    args = parser.parse_args()
    try:
        payload = render(sys.stdin.buffer.read(MAX_BYTES+1), args.format, args.view, args.frame)
    except (ValidationError, ValueError, TypeError, LookupError, ArithmeticError, OSError, RuntimeError) as exc:
        reason = exc.message if isinstance(exc, ValidationError) else str(exc)
        print(json.dumps(dict(status="rejected", reason=reason[:500])), file=sys.stderr)
        return 2
    sys.stdout.buffer.write(payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
