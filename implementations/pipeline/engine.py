"""Plan and dispatch closed, typed calls through the existing MathCat service."""
from dataclasses import dataclass
from graphlib import TopologicalSorter
from jsonschema import ValidationError

from .. import service
from ..composite_model import validate_model
from ..registry import ROOT, validate_schema
from .contracts import CONTRACTS, check, ports
from .control import MAX_STEPS, argument_limits, guard, operation_limits, plan_limits
from .conversion import check_link, convert
from .variants import Variant, select
from .history import environment, new_record, normalization, report


@dataclass
class Step:
    method: str
    inputs: dict
    outputs: dict
    parents: set
    variant: Variant | None = None


def source_port(steps, ref):
    parent, name = ref.split(".")
    if parent not in steps or name not in steps[parent].outputs:
        raise ValueError(f"undefined output: {ref}")
    return parent, steps[parent].outputs[name]


def compile_plan(plan):
    plan_limits(plan)
    validate_schema(plan, ROOT / "interfaces/pipeline.schema.json")
    model = plan["model"]
    validate_model(model)
    aliases = model["methods"]
    quantities = model["parameters"] | model["state_variables"]
    definitions = plan["steps"]
    steps = {}
    for key, entry in definitions.items():
        alias = aliases.get(entry["uses"])
        if alias is None or alias["method"] not in CONTRACTS:
            raise ValueError(f"{key}: unknown or non-executable method")
        method = alias["method"]
        variant = select(method, entry["profile"]) if "profile" in entry else None
        if variant:
            if entry.get("unit", "1") != "1" or "states" in entry:
                raise ValueError("only dimensionless coordinates in terrain profiles")
            inputs, outputs = variant.contract.inputs, variant.contract.outputs
        else:
            inputs, outputs = ports(method, entry.get("unit", "1"), entry.get("states", []))
        if inputs.keys() != entry["inputs"].keys():
            raise ValueError(f"{key}: expected inputs {sorted(inputs)}")
        if any(quantities[q]["basis"]["kind"] == "unknown" for q in alias["quantities"]):
            raise ValueError(f"{key}: unresolved model quantity")
        for name, arg in entry["inputs"].items():
            variable = arg.get("quantity", name if name in alias["quantities"] else None)
            if variable is not None:
                if variable not in alias["quantities"]:
                    raise ValueError(f"{key}: undeclared quantity {variable}")
                meta = quantities[variable]
                if (meta["unit"], meta["scale"]) != (inputs[name].unit, inputs[name].scale):
                    raise ValueError(f"{key}.{name}: incompatible model unit or scale")
        steps[key] = Step(method, inputs, outputs, set(entry.get("after", [])), variant)

    graph = TopologicalSorter()
    for key in sorted(steps):
        step = steps[key]
        entry = definitions[key]
        if "when" in entry:
            condition = entry["when"]
            parent, port = source_port(steps, condition["from"])
            guard(port, condition, condition["value"])
            step.parents.add(parent)
        for name, arg in entry["inputs"].items():
            if "from" in arg:
                parent, port = source_port(steps, arg["from"])
                check_link(port, step.inputs[name], arg["convert"])
                step.parents.add(parent)
        if step.parents - steps.keys() or key in step.parents:
            raise ValueError(f"{key}: invalid predecessor")
        expected = aliases[entry["uses"]]["depends_on"].keys()
        if {definitions[p]["uses"] for p in step.parents} != expected:
            raise ValueError(f"{key}: dependencies differ from model")
        graph.add(key, *sorted(step.parents))
    return steps, list(graph.static_order())


def dispatch(plan, key, steps, records, log):
    step = steps[key]
    entry = plan["steps"][key]
    model = plan["model"]
    quantities = model["parameters"] | model["state_variables"]
    alias = model["methods"][entry["uses"]]
    sizes = {}
    data = log["inputs"]
    for name, port in step.inputs.items():
        arg = entry["inputs"][name]
        if "from" in arg:
            parent, source = source_port(steps, arg["from"])
            value = records[parent]["outputs"][arg["from"].split(".")[1]]
            history = {"from": arg["from"], "input": name, "operations": []}
            log["transfers"].append(history)
            value = convert(value, source, port, arg["convert"], arg["atol"], history["operations"])
        else:
            value = arg["value"]
        argument_limits(value)
        check(port, value, sizes)
        variable = arg.get("quantity", name if name in alias["quantities"] else None)
        declared = quantities[variable].get("value") if variable else None
        if type(declared) in (float, int) and value != declared:
            raise ValueError(f"{name}: numeric parameter differs from model")
        data[name] = value

    log["seed"] = data.get("seed")
    operation_limits(entry.get("profile", step.method), data)
    log["normalization"] = normalization(step.method, data)
    if "steps" in data:
        sizes["t"] = data["steps"] + 1
    if step.variant:
        # validate_model already validated the associated knowledge and its evidence.
        result = step.variant.compute(**data)
        verification = [log["verification_record"]]
    else:
        context = {"purpose": model["purpose"], "assumptions": model["assumptions"],
                   "data_basis": plan["data_basis"], "units": {k: v.unit for k, v in step.inputs.items()}}
        response = service.handle({"schema_version": "0.1.0", "request_id": key,
                                   "method": step.method, "context": context,
                                   "data": {**data, **CONTRACTS[step.method].fixed}})
        if response["status"] != "ok":
            raise ValueError(f"{response['status']}: {response['errors'][0]['message']}")
        if response["knowledge_ids"] != [alias["knowledge_id"]]:
            raise ValueError("unexpected service identity")
        result = response["result"]
        verification = response["verification_refs"]
    outputs = {}
    for name, port in step.outputs.items():
        value = result[name]
        check(port, value, sizes)
        outputs[name] = value
    log.update(outputs=outputs, status="ok", verification=verification)


def execute(plan):
    steps, order = compile_plan(plan)
    runtime = environment()
    records = {}
    calls = []
    for key in order:
        definition = plan["steps"][key]
        step = steps[key]
        log = new_record(definition, step)
        records[key] = log
        blocked = sorted(k for k in step.parents if records[k]["status"] != "ok")
        if blocked:
            log.update(status="blocked", reason="predecessor unavailable", blocked_by=blocked)
            continue
        if "when" in definition:
            condition = definition["when"]
            parent, port = source_port(steps, condition["from"])
            actual = records[parent]["outputs"][condition["from"].split(".")[1]]
            passed = guard(port, condition, actual)
            log["condition"] = {"actual": actual, "passed": passed}
            if not passed:
                log.update(status="skipped", reason="condition false")
                continue
        if len(calls) >= plan.get("max_calls", MAX_STEPS):
            log.update(status="failed", reason="call budget exhausted")
            continue
        calls.append(key)
        try:
            dispatch(plan, key, steps, records, log)
        except (ValueError, TypeError, ArithmeticError, KeyError, OSError,
                RuntimeError, ValidationError) as exc:
            log.update(status="failed", reason=str(exc), error_type=type(exc).__name__)
    outcomes = {item["status"] for item in records.values()}
    status = "ok"
    if "failed" in outcomes:
        status = "partial" if "ok" in outcomes else "failed"
    return report(plan, status, order, calls, records, runtime)
