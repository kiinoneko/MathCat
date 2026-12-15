"""Plan and dispatch closed, typed calls through the existing MathCat service."""
from dataclasses import dataclass
from graphlib import TopologicalSorter
import json

from .. import service
from ..composite_model import validate_model
from ..registry import ROOT, validate_schema
from .contracts import CONTRACTS, VERSION, check, ports
from .conversion import check_link, convert


@dataclass
class Step:
    method: str
    inputs: dict
    outputs: dict
    parents: set


def source_port(steps, ref):
    parent, name = ref.split(".")
    if parent not in steps or name not in steps[parent].outputs:
        raise ValueError(f"undefined output: {ref}")
    return parent, steps[parent].outputs[name]


def compile_plan(plan):
    json.dumps(plan, allow_nan=False)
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
        steps[key] = Step(method, inputs, outputs, set(entry.get("after", [])))

    graph = TopologicalSorter()
    for key in sorted(steps):
        step = steps[key]
        entry = definitions[key]
        if "when" in entry:
            raise ValueError("conditions not enabled")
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
        check(port, value, sizes)
        variable = arg.get("quantity", name if name in alias["quantities"] else None)
        declared = quantities[variable].get("value") if variable else None
        if type(declared) in (float, int) and value != declared:
            raise ValueError(f"{name}: numeric parameter differs from model")
        data[name] = value

    if "steps" in data:
        sizes["t"] = data["steps"] + 1
    context = {"purpose": model["purpose"], "assumptions": model["assumptions"],
               "data_basis": plan["data_basis"], "units": {k: v.unit for k, v in step.inputs.items()}}
    response = service.handle({"schema_version": "0.1.0", "request_id": key,
                               "method": step.method, "context": context,
                               "data": {**data, **CONTRACTS[step.method].fixed}})
    if response["status"] != "ok":
        raise ValueError(f"{response['status']}: {response['errors'][0]['message']}")
    if response["knowledge_ids"] != [alias["knowledge_id"]]:
        raise ValueError("unexpected service identity")
    outputs = {}
    for name, port in step.outputs.items():
        value = response["result"][name]
        check(port, value, sizes)
        outputs[name] = value
    log.update(outputs=outputs, status="ok", verification=response["verification_refs"])


def execute(plan):
    steps, order = compile_plan(plan)
    records = {}
    for key in order:
        records[key] = {"inputs": {}, "outputs": {}, "transfers": []}
        dispatch(plan, key, steps, records, records[key])
    return {"schema_version": VERSION, "order": order, "steps": records}
