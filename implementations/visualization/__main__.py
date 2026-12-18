"""One request from stdin, one response to stdout. No file or URL input options."""
import argparse
import json
import sys

from jsonschema import ValidationError

from ..pipeline.control import MAX_BYTES
from .export import FORMATS, render


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("format", choices=FORMATS)
    args = parser.parse_args()
    try:
        response = render(sys.stdin.buffer.read(MAX_BYTES+1), args.format)
    except (ValidationError, ValueError, TypeError, LookupError, ArithmeticError,
            RuntimeError, OSError) as exc:
        reason = exc.message if isinstance(exc, ValidationError) else str(exc)
        print(json.dumps(dict(status="rejected", reason=reason[:500])), file=sys.stderr)
        return 2
    sys.stdout.buffer.write(response)
    return 0


if __name__ == "__main__":
    sys.exit(main())
