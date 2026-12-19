"""Query the inventory or run a bounded local JSON request."""
import argparse
import json
import sys

from ..pipeline.control import MAX_BYTES
from .engine import ERRORS, guide, parse, run, search


def main():
    parser = argparse.ArgumentParser()
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--search")
    options.add_argument("--guide")
    args = parser.parse_args()
    try:
        if args.search is not None:
            result = search(args.search)
        elif args.guide is not None:
            result = guide(args.guide)
        else:
            result = run(parse(sys.stdin.buffer.read(MAX_BYTES+1)))
        print(json.dumps(result,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(",",":")))
        return int(args.search is None and args.guide is None and result["status"] != "ok")
    except ERRORS as exc:
        print(json.dumps(dict(status="rejected",reason=str(exc)[:400])),file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
