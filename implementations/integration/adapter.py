"""Offline consumer/provider example. Locators and raw fields are inert JSON."""
from copy import deepcopy
import argparse
from hashlib import sha256
import json
import sys

from ..pipeline.control import MAX_BYTES, plan_limits
from ..pipeline.history import digest
from ..registry import ROOT, read, validate_schema
from ..service import strict_loads
from . import VERSION
from .catalog import PATH
from .engine import ERRORS, parse, resolve, run
from .plan import schedule, transfer


def packet(**fields):
    body = dict(provider="MathCat",contract_version=VERSION,**fields)
    return dict(body,sha256=digest(body))


def verify_packet(value, field):
    validate_schema(value,ROOT/"interfaces/exchange.schema.json")
    if field not in value or digest({k:v for k,v in value.items() if k!="sha256"}) != value["sha256"]:
        raise ValueError("wrong message type or packet checksum")


def inspect(request):
    plan_limits(request)
    verify_packet(request,"job")
    job, lineage = request["job"],request["lineage"]
    validate_schema(job,ROOT/"interfaces/integration.schema.json")
    if digest(lineage["raw"]) != lineage["raw_sha256"] or lineage["mapping"].keys() != job["steps"].keys():
        raise ValueError("raw records or step mapping mismatch")
    entries = read(PATH)["functions"]
    required = {s["function"]:resolve(s,entries)["version"] for s in job["steps"].values()}
    if request["requirements"] != required:
        raise ValueError("capabilities mismatch")
    schedule(job["steps"])
    return job


def pack(job,raw,mapping):
    validate_schema(job,ROOT/"interfaces/integration.schema.json")
    request = packet(job=job,requirements={s["function"]:s["version"] for s in job["steps"].values()},
                     lineage=dict(raw=raw,raw_sha256=digest(raw),mapping=mapping))
    inspect(request)
    return request


def serve(request):
    report = run(inspect(request))
    response = packet(request_sha256=request["sha256"],report=report)
    verify_packet(response,"report")
    return response


def check(request,response):
    job = inspect(request)
    verify_packet(response,"report")
    report = response["report"]
    validate_schema(report,ROOT/"interfaces/integration-result.schema.json")
    order, parents = schedule(job["steps"])
    if (response["request_sha256"] != request["sha256"] or report["request_sha256"] != digest(job)
            or report["order"] != order or report["steps"].keys() != job["steps"].keys()
            or report["calls"] > job["max_calls"]
            or any(job[k] != report[k] for k in ("id","source","purpose"))):
        raise ValueError("response does not match request")
    functions = read(PATH)["functions"]
    if sum(item["called"] for item in report["steps"].values()) != report["calls"]:
        raise ValueError("incorrect call count")
    sources = {}
    for key in order:
        step = job["steps"][key]
        item = report["steps"][key]
        meta = resolve(step,functions)
        ref = meta["verification"]
        if (item["function"] != step["function"] or item["version"] != step["version"]
                or item.get("parents") != parents[key] or item["verification"] != ref
                or item["verification_sha256"] != sha256((ROOT/ref).read_bytes()).hexdigest()):
            raise ValueError("step or evidence mismatch")
        if item["status"] in ("ok","partial"):
            data = deepcopy(step["input"])
            history = []
            if any(report["steps"][p]["status"] != "ok" for p in parents[key]):
                raise ValueError("result from unavailable dependency")
            if "when" in step:
                condition = step["when"]
                actual = report["steps"][condition["from"]]["result"]["solution"]["feasible"]
                if actual != condition["feasible"]:
                    raise ValueError("condition did not pass")
            for link in step.get("transfers",[]):
                parent = report["steps"][link["from"]]
                transfer(data,link,parent)
                history.append(dict(link,source_sha256=parent["result_sha256"]))
            if history != item.get("transfers") or digest(data) != item["input_sha256"]:
                raise ValueError("input or transfer mismatch")
            identity = (item["function"],item["version"],item["input_sha256"])
            if not item["called"]:
                expected = sources.get(identity)
                if expected is None or expected != (item.get("reused_from"),item["result_sha256"]):
                    raise ValueError("unverified reuse")
            elif item["status"]=="ok":
                sources[identity] = (key,item["result_sha256"])
        if "result" in item:
            if item.get("result_sha256") != digest(item["result"]):
                raise ValueError("result checksum mismatch")
            if meta["output"]:
                validate_schema(item["result"],ROOT/meta["output"])
    statuses = {x["status"] for x in report["steps"].values()}
    expected = "ok" if statuses <= {"ok","skipped"} else (
        "partial" if statuses & {"ok","partial"} else "failed")
    if report["status"] != expected:
        raise ValueError("inconsistent execution status")
    return dict(compatible=True,status=report["status"],request_sha256=request["sha256"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode",choices=["pack","serve","check"])
    args = parser.parse_args()
    try:
        if args.mode == "check":
            raw = sys.stdin.buffer.read(80*MAX_BYTES+1)
            if len(raw) > 80*MAX_BYTES:
                raise ValueError("response too large")
            out = check(**strict_loads(raw.decode("utf-8")))
        else:
            data = parse(sys.stdin.buffer.read(MAX_BYTES+1))
            out = pack(**data) if args.mode == "pack" else serve(data)
        print(json.dumps(out,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(",",":")))
        return int(out.get("report",out).get("status","ok") != "ok")
    except ERRORS as exc:
        print(json.dumps(dict(status="rejected",reason=str(exc)[:400])),file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
