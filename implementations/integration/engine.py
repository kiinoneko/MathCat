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
from .plan import schedule, transfer

ERRORS = (ValidationError, ValueError, TypeError, AttributeError, LookupError, ArithmeticError, RuntimeError, OSError)


def parse(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("integration input exceeds byte limit")
    return service.strict_loads(raw.decode("utf-8"))


def search(query):
    inventory = read(PATH)
    terms = query.casefold().split()
    return {key:v for key,v in inventory["functions"].items()
            if all(term in (key+" "+v["title"]+" "+str(v["conditions"])).casefold() for term in terms)}


def guide(intent):
    book = read(ROOT/"operations/integration.json")
    if intent not in book["intents"]:
        raise ValueError("unknown intent, use --search for candidates")
    choice = book["intents"][intent]
    spec = read(PATH)["functions"][choice["function"]]
    return dict(choice,contract=spec,procedure=book["procedure"])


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


def invoke(name, data, meta, *, _checked=None):
    plan_limits(data)
    validate_schema(data,ROOT/meta["input"], _checked=_checked)
    if name.startswith("method."):
        if name != "method."+data["method"]:
            raise ValueError("method identity mismatch")
        # Validate the original request before B's arithmetic budget checks.
        argument_limits(data["data"])
        if data["method"] == "markov":
            matrix = data["data"].get("transition")
            if (not isinstance(matrix,list) or any(not isinstance(row,list) or
                    any(type(v) not in (int,float) for v in row) for row in matrix)):
                raise ValueError("numeric transition matrix required")
        operation_limits(data["method"],data["data"])
        result = service.handle(data, _checked=_checked)
        if result["status"] != "ok":
            raise ValueError(result["errors"][0]["message"])
    else:
        result = HANDLERS[name](data)
    if meta["output"]:
        validate_schema(result,ROOT/meta["output"], _checked=_checked)
    # Normalize tuples and JSON object keys before any inter-step transfer.
    result = json.loads(json.dumps(result,allow_nan=False))
    status = "ok"
    if name == "pipeline":
        status = result["status"]
    if name == "terrain" and result["execution"] != "ok":
        status = "partial"
    return status,result


def run(job, *, _checked=None):
    plan_limits(job)
    validate_schema(job, ROOT/"interfaces/integration.schema.json", _checked=_checked)
    steps = job["steps"]
    functions = read(PATH)["functions"]
    metadata = {k:resolve(step,functions) for k,step in steps.items()}
    order, parents = schedule(steps)
    records, calls, completed = {}, 0, {}
    for key in order:
        step, meta = steps[key], metadata[key]
        name, data = step["function"],deepcopy(step["input"])
        ref = meta["verification"]
        rec = records[key] = dict(function=name,version=step["version"],verification=ref,
                                  verification_sha256=sha256((ROOT/ref).read_bytes()).hexdigest(),
                                  input_sha256=digest(data),called=False)
        rec["parents"] = parents[key]
        unavailable = [k for k in parents[key] if records[k]["status"] != "ok"]
        if unavailable:
            rec.update(status="blocked",reason="dependency unavailable",blocked_by=unavailable)
            continue
        if "when" in step:
            test = step["when"]
            feasible = records[test["from"]]["result"]["solution"]["feasible"]
            if feasible is None:
                rec.update(status="blocked",reason="feasibility undetermined")
                continue
            if feasible != test["feasible"]:
                rec.update(status="skipped",reason="condition false")
                continue
        try:
            rec["transfers"] = []
            for link in step.get("transfers",[]):
                parent = records[link["from"]]
                transfer(data,link,parent)
                rec["transfers"].append(dict(link,source_sha256=parent["result_sha256"]))
            rec["input_sha256"] = digest(data)
            identity = (name,step["version"],rec["input_sha256"])
            if identity in completed:
                prior = completed[identity]
                rec.update(status="ok",reused_from=prior,result=deepcopy(records[prior]["result"]),
                           result_sha256=records[prior]["result_sha256"])
                continue
            if calls >= job["max_calls"]:
                rec.update(status="blocked",reason="call budget exhausted")
                continue
            calls += 1
            rec["called"] = True
            status,value = invoke(name,data,meta, _checked=_checked)
            if len(json.dumps(value,ensure_ascii=False).encode()) > 8*MAX_BYTES:
                raise ValueError("step result exceeds byte limit")
            rec.update(status=status,result=value,result_sha256=digest(value))
            if status == "ok":
                completed[identity] = key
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
    validate_schema(result,ROOT/"interfaces/integration-result.schema.json", _checked=_checked)
    return result
