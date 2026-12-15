"""Static landscape analysis and paired, deterministic sensitivity calculations."""
from copy import deepcopy
from fractions import Fraction
from math import isclose

from ..exact import column
from ..pipeline.engine import execute
from ..pipeline.history import digest
from .distances import neighborhood
from .feasible import membership, optimize, region
from .fields import quadratic_parts
from .plan import build
from .space import VERSION


def _vector(values):
    return [float(Fraction(x)) for x in values]


def _crosscheck(outputs, optimum, q):
    if outputs["rank"]["rank"] != optimum["stationary"]["rank"]:
        raise ArithmeticError("stationary rank mismatch")
    if outputs["probe"]["convex"] != optimum["stationary"]["convex"]:
        raise ArithmeticError("convexity mismatch")
    if "derivatives" in outputs:
        check = outputs["derivatives"]
        if (any(check[k] != outputs["probe"][k] for k in ("value", "gradient"))
                or [list(map(Fraction, row)) for row in check["hessian"]] != q):
            raise ArithmeticError("independent polynomial check failed")


def _evaluate(field, outputs, rows, prepared, mapping):
    ref = prepared["reference"]["z"]
    optimum = optimize(prepared, field, rows)
    if field["kind"] != "affine_exp":
        q, c, offset = quadratic_parts(field, prepared["weights"])
        _crosscheck(outputs, optimum, q)
    for key, point in prepared["points"].items():
        point.update(value=None, gradient=None, hessian=None, constraint_check=None,
                     weight_sensitivity=None, step=mapping.get(key))
        if not point["usable"]:
            continue
        point["constraint_check"] = membership(rows, column(point["z"]))
        value = outputs[mapping[key]]
        if field["kind"] == "affine_exp":
            point.update(value)
            continue
        point.update(gradient=_vector(value["gradient"]), hessian=q)
        if field["kind"] == "diagonal":
            point["value"] = float(Fraction(value["potential"]))
            point["weight_sensitivity"] = [
                float((Fraction(x)-Fraction(y))**2/2) for x, y in zip(point["z"], ref)]
        else:
            point["value"] = float(Fraction(value["value"])+Fraction(offset))
    if field["kind"] == "diagonal" and mapping:
        first = prepared["points"][next(iter(mapping))]
        expected = _vector([outputs["probe"]["value"], *outputs["probe"]["gradient"]])
        actual = [first["value"], *first["gradient"]]
        if not all(isclose(x, y, abs_tol=1e-12, rel_tol=1e-12) for x, y in zip(expected, actual)):
            raise ArithmeticError("diagonal and matrix evaluations disagree")
    return optimum


def analyze(scene):
    scene = deepcopy(scene)
    prepared, ids, mapping, plan = build(scene)
    rows = region(scene["space"], prepared, scene["constraints"])
    trace = execute(plan)
    result = dict(schema_version=VERSION, scene_sha256=digest(scene), scene=scene,
                  pipeline=trace, execution=trace["status"], empirical_status="not_tested",
                  mathematical_status="not_checked", field_unit="1", derivative_coordinates="z",
                  space=prepared, geometry=None, optimum=None)
    if trace["status"] != "ok":
        return result  # keep partial evidence; never publish a failed calculation as a field
    outputs = {key: item["outputs"] for key, item in trace["steps"].items()}
    result["geometry"] = neighborhood(ids, outputs["geometry"])
    optimum = _evaluate(scene["field"], outputs, rows, prepared, mapping)
    if "equalities" in outputs and optimum["point"] and scene["field"]["sense"] == "min":
        bound = Fraction(outputs["equalities"]["minimum"]) + Fraction(scene["field"].get("offset", 0))
        if bound > Fraction(optimum["exact_value"]):
            raise ArithmeticError("equality relaxation bound violated")
    result.update(optimum=optimum, mathematical_status="checks_performed")
    return result


def _compatible(a, b):
    def identity(space):
        return (space["target_set"],
                [[axis[k] for k in ("key", "meaning", "unit", "kind", "scale")] for axis in space["axes"]],
                {p["id"]: (p["role"], p["values"]) for p in space["points"]})
    if identity(a["space"]) != identity(b["space"]):
        raise ValueError("paired analysis requires the same raw observations, axes and units")
    if (a["field"]["sense"], a["field"]["role"]) != (b["field"]["sense"], b["field"]["role"]):
        raise ValueError("comparison requires the same objective role and direction")


def _changes(scene):
    space = scene["space"]
    return {"weights": [a["weight"] for a in space["axes"]],
            "bounds": [a["bounds"] for a in space["axes"]],
            "normalization": [a["normalization"] for a in space["axes"]],
            "reference": space["reference"]["values"], "field": scene["field"],
            "p": scene["p"], "constraints": scene["constraints"], "assumptions": scene["assumptions"]}


def compare(baseline, alternative):
    """Same observations, two sets of assumptions. Report alternative minus baseline."""
    a, b = analyze(baseline), analyze(alternative)
    _compatible(baseline, alternative)
    if a["execution"] != "ok" or b["execution"] != "ok":
        raise ValueError("comparison needs two completed runs")
    first, second = _changes(baseline), _changes(alternative)
    changes = {k: [first[k], second[k]] for k in first if first[k] != second[k]}
    left, right = a["geometry"], b["geometry"]
    ids = [k for k in left["ids"] if k in right["ids"]]

    def distance(data, x, y):
        return data["distances"][data["ids"].index(x)][data["ids"].index(y)]

    differences = [[distance(right, x, y)-distance(left, x, y) for y in ids] for x in ids]
    points = {}
    for name, u in a["space"]["points"].items():
        v = b["space"]["points"][name]
        if name not in ids:
            points[name] = {"comparable": False, "statuses": [u["axis_status"], v["axis_status"]]}
            continue
        points[name] = {"comparable": True, "value_delta": v["value"]-u["value"],
                        "radial_delta": right["to_reference"][name]-left["to_reference"][name],
                        "neighbors": [left["nearest"][name], right["nearest"][name]],
                        "feasible": [u["constraint_check"]["feasible"], v["constraint_check"]["feasible"]]}
    x, y = a["optimum"]["point"], b["optimum"]["point"]
    shift = [v-u for u, v in zip(x["raw"], y["raw"])] if x and y else None
    return dict(schema_version=VERSION, baseline=a, alternative=b, changes=changes, ids=ids,
                distance_delta=differences, points=points, representative_shift_raw=shift,
                interpretation="alternative minus baseline, scenario comparison only")
