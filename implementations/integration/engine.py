"""A closed set of local calls, each validated by its own original contract."""
from copy import deepcopy
from hashlib import sha256
import json

from jsonschema import ValidationError

from .. import service
from ..attributes.output import execute as attributes
from ..composite_model import validate_model
from ..decision.analysis import run as decision
from ..evolution.output import simulate
from ..network.bridge import run as network
from ..pipeline.control import MAX_BYTES, argument_limits, operation_limits, plan_limits
from ..pipeline.engine import execute as pipeline
from ..pipeline.history import digest, environment
from ..registry import ROOT, read, validate_schema
from ..terrain.analysis import analyze
from ..uncertainty.analysis import run as uncertainty
from ..visualization.plots import compile_plot
from . import VERSION
from .catalog import PATH

ERRORS = (ValidationError, ValueError, TypeError, LookupError, ArithmeticError, RuntimeError, OSError)


def parse(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("integration input exceeds byte limit")
    return service.strict_loads(raw.decode("utf-8"))


def search(query):
    inventory = read(PATH)
    terms = query.casefold().split()
    return {key:v for key,v in inventory["functions"].items()
            if all(term in (key+" "+v["title"]+" "+str(v["conditions"])).casefold() for term in terms)}


def model(data):
    validate_model(data)
    return dict(id=data["id"],description_valid=True,calculated=False)


HANDLERS = dict(model=model,pipeline=pipeline,terrain=analyze,evolution=simulate,attributes=attributes,
                visualization=compile_plot,network=network,uncertainty=uncertainty,decision=decision)


def resolve(step, functions):
    name = step["function"]
    meta = functions.get(name)
    if (not meta or meta["status"] != "implemented" or step["version"] != meta["version"]
            or name not in HANDLERS and name not in {"method."+k for k in service.METHODS}):
        raise ValueError("unsupported function or version")
    return meta


def invoke(name, data, meta):
    plan_limits(data)
    validate_schema(data,ROOT/meta["input"])
    if name.startswith("method."):
        if name != "method."+data["method"]:
            raise ValueError("method identity mismatch")
        argument_limits(data["data"])
        operation_limits(data["method"],data["data"])
        result = service.handle(data)
        if result["status"] != "ok":
            raise ValueError(result["errors"][0]["message"])
    else:
        result = HANDLERS[name](data)
    if meta["output"]:
        validate_schema(result,ROOT/meta["output"])
    # Normalize tuples and JSON object keys before any inter-step transfer.
    result = json.loads(json.dumps(result,allow_nan=False))
    status = "ok"
    if name == "pipeline":
        status = result["status"]
    if name == "terrain" and result["execution"] != "ok":
        status = "partial"
    return status,result


def run(job):
    plan_limits(job)
    validate_schema(job, ROOT/"interfaces/integration.schema.json")
    steps = job["steps"]
    functions = read(PATH)["functions"]
    metadata = {k:resolve(step,functions) for k,step in steps.items()}
    order = sorted(steps)
    records, calls = {}, 0
    for key in order:
        step, meta = steps[key], metadata[key]
        name, data = step["function"],deepcopy(step["input"])
        ref = meta["verification"]
        rec = records[key] = dict(function=name,version=step["version"],verification=ref,
                                  verification_sha256=sha256((ROOT/ref).read_bytes()).hexdigest(),
                                  input_sha256=digest(data))
        if calls >= job["max_calls"]:
            rec.update(status="blocked",reason="call budget exhausted")
            continue
        calls += 1
        try:
            status,value = invoke(name,data,meta)
            rec.update(status=status,result=value,result_sha256=digest(value))
            if status == "failed":
                rec["reason"] = "native execution failed"
        except ERRORS as exc:
            message = exc.message if isinstance(exc,ValidationError) else str(exc)
            rec.update(status="failed",reason=message[:400],error_type=type(exc).__name__)
    outcomes = {r["status"] for r in records.values()}
    status = "ok" if outcomes <= {"ok","skipped"} else (
        "partial" if outcomes & {"ok","partial"} else "failed")
    result = dict(schema_version=VERSION,id=job["id"],purpose=job["purpose"],status=status,
                  source=deepcopy(job["source"]),request_sha256=digest(job),environment=environment(),
                  order=order,calls=calls,steps=records,empirical_status="not_tested")
    validate_schema(result,ROOT/"interfaces/integration-result.schema.json")
    return result
