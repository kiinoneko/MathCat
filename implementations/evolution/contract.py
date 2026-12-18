"""Validate the entire schedule before integration. No interpolation of inputs."""
from ..pipeline.control import argument_limits, plan_limits
from ..registry import ROOT, validate_schema
from ..terrain.feasible import region
from ..terrain.fields import quadratic_parts
from ..terrain.plan import build


def square(a, n):
    return len(a) == n and all(len(row) == n for row in a)


def prepare(request):
    plan_limits(request)
    validate_schema(request, ROOT / "interfaces/evolution.schema.json")
    clock, rule = request["time"], request["rule"]
    argument_limits(clock)
    count = clock["steps"]
    if type(count) is not int:
        raise ValueError("integer steps required")
    times = [float(clock["start"]) + i*float(clock["step"]) for i in range(count+1)]
    if any(t >= u for t, u in zip(times, times[1:])):
        raise ValueError("time grid collapsed")
    if request["mode"] == "markov":
        argument_limits(rule)
        if (type(rule["seed"]) is not int or request["initial"] not in rule["states"]
                or not square(rule["transition"], len(rule["states"]))):
            raise ValueError("invalid state order, dimension or seed")
        return times, []

    scene = request["terrain"]
    phases = []
    for change in [{"at": 0}, *request.get("changes", [])]:
        start = change["at"]
        if type(start) is not int or start >= count or (phases and start <= phases[-1]["at"]):
            raise ValueError("changes must be strictly ordered interior indices")
        scene = {**scene, **{k: change[k] for k in ("field", "constraints") if k in change}}
        space, _, _, _ = build(scene)
        point = space["points"].get(request["initial"])
        n = len(space["axis_order"])
        if n > 4 or not point or not point["usable"]:
            raise ValueError("complete in-domain initial point on 1..4 axes required")
        field = scene["field"]
        if field["role"] != "potential" or field["sense"] != "min":
            raise ValueError("minimization potential required")
        parts = quadratic_parts(field, space["weights"])
        rows = region(scene["space"], space, scene["constraints"])
        rule = change.get("rule", rule)
        argument_limits(rule)
        if request["mode"] == "continuous":
            if rule.get("per") != clock["unit"]:
                raise ValueError("rate and clock units must agree")
            if rule["kind"] == "affine" and (not square(rule["a"], n) or len(rule["b"]) != n):
                raise ValueError("affine dimension")
        elif (rule["kind"] != "diagonal_map" or len(rule["rates"]) != n
              or len(rule["offsets"]) != n):
            raise ValueError("discrete rule or dimension")
        phases.append(dict(at=start, rule=rule, parts=parts, rows=rows, space=space,
                           initial=point["z"]))
    return times, phases
