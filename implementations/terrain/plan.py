"""Compile explicit terrain assumptions to an A registration sheet and B execution plan."""
from fractions import Fraction
import json

from ..exact import column, matrix, scalar
from ..pipeline.contracts import CONTRACTS
from ..pipeline.control import argument_limits, plan_limits
from ..pipeline.variants import select
from ..registry import ROOT, validate_schema
from ..service import METHODS
from .distances import geometry_inputs
from .fields import quadratic_parts
from .space import VERSION, prepare


def _describe(scene, prepared, methods):
    space, field = scene["space"], scene["field"]
    axes = space["axes"]

    def show(value):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)

    def parameter(label, value, reason):
        return dict(meaning=label, domain="規格化空間上の地形契約による", unit="1", scale="ratio",
                    basis=dict(kind="assumed", reason=reason), value=show(value))

    variables = {"raw_"+a["key"]: dict(meaning=a["meaning"], unit=a["unit"], scale=a["scale"],
                                      domain=show(a["bounds"]), basis=a["basis"]) for a in axes}
    variables["normalized"] = dict(meaning="規格化座標", unit="1", scale="interval", domain="各軸の変換後の区間",
                                   basis=dict(kind="defined", reason=show([a["normalization"] for a in axes])))
    parameters = {
        "anchor": parameter("基準点", prepared["reference"]["z"], space["reference_reason"]),
        "importance": parameter("軸の重み", prepared["weights"], show([a["weight_reason"] for a in axes])),
        "exponent": parameter("距離の次数", scene["p"], scene["distance_reason"]),
        "coefficients": parameter("場の指定", field, field["reason"])}
    return dict(schema_version=VERSION, id=scene["id"], name=scene["name"], purpose=scene["purpose"],
                target_set=space["target_set"], state_variables=variables, parameters=parameters,
                assumptions=scene["assumptions"], constraints=["軸境界を含む。"] + list(map(show, scene["constraints"])),
                methods=methods, error_sources=["規格化、変位、根の浮動小数への丸め。"],
                uncertainty=["重み・係数・基準点は指定された仮定に依存する。"],
                verification=dict(mathematical_checks=["距離公理、場の微分、制約の検算。"],
                                  empirical_status="not_tested", empirical_checks=["外部の独立資料で別途検証する。"]),
                limitations=scene["limitations"],
                terrain=dict(coordinates=show(prepared["axis_order"]), relations="距離の最近接関係",
                             distance=scene["distance_reason"], potential=field["reason"], time="静的断面",
                             sensitivity="仮定別の再計算", alternatives="重み・尺度・基準点・場・制約を差替え可能",
                             information_loss="欠損・未知・定義域外を除き、規格化で微小差が失われ得る。"))


def _equality_check(q, c, ref, constraints):
    """Only an exactly representable, independent equality relaxation can use constrained."""
    equal = [row for row in constraints if row["relation"] == "eq"]
    if not equal or not matrix(q).is_positive_definite:
        return None
    a = [row["coefficients"] for row in equal]
    if matrix(a).rank() != len(a):
        return None
    b = [scalar(row["rhs"]) for row in equal]
    shifted = [x-y for x, y in zip(b, matrix(a)*column(ref))]
    if not all(scalar(float(x)) == x and (not x or 1e-30 <= abs(x) <= 1e30) for x in shifted):
        return None
    return dict(q=q, c=c, a=a, b=list(map(float, shifted)))


def build(scene):
    plan_limits(scene)
    validate_schema(scene, ROOT / "interfaces/terrain.schema.json")
    prepared = prepare(scene["space"])
    ids, geometry = geometry_inputs(prepared, scene["p"])
    ref = prepared["reference"]["z"]
    steps, methods, mapping = {}, {}, {}
    field = scene["field"]
    argument_limits(field)
    if any(len(item["coefficients"]) != len(ref) for item in scene["constraints"]):
        raise ValueError("constraint dimension")
    argument_limits(scene["constraints"])

    def add(key, method, arguments, profile=None, link=False):
        spec = select(method, profile).contract if profile else CONTRACTS[method]
        inputs = {k: {"value": v} for k, v in arguments.items()}
        steps[key] = {"uses": key, "inputs": inputs}
        if profile:
            steps[key]["profile"] = profile
        if link:
            inputs["x"] = {"from": "shift.difference", "convert": ["to_real"], "atol": 1e-12}
        methods[key] = dict(knowledge_id=METHODS[method][0], method=method, role=profile or method,
                            conditions=[spec.conditions], quantities=["normalized", "anchor", "importance",
                                                                     "coefficients", "exponent"],
                            depends_on={"shift": "基準点からの変位を受け取る。"} if link else {})

    add("geometry", "metrics", geometry, "weighted_distances")
    probe = geometry["points"][1] if len(ids) > 1 else ref
    add("shift", "linear", dict(x=probe, y=ref))
    if field["kind"] != "affine_exp":
        q, c, _ = quadratic_parts(field, prepared["weights"])
        add("rank", "linear_system", dict(a=q, b=[-x for x in c]))
        add("probe", "optimization", dict(q=q, c=c), link=True)
        if len(ref) <= 4:
            add("derivatives", "calculus", dict(q=q, c=c), "quadratic_derivatives", link=True)
        eq = _equality_check(q, c, ref, scene["constraints"])
        if eq:
            add("equalities", "constrained", eq)
    elif len(field["a"]) != len(ref) or len(ref) > 12 or not any(field["a"]):
        raise ValueError("affine exponent dimension or coefficients")

    for i, key in enumerate(ids[1:]):
        name = f"sample_{i}"
        z = prepared["points"][key]["z"]
        d = [float(Fraction(x)-Fraction(y)) for x, y in zip(z, ref)]
        if field["kind"] == "diagonal":
            add(name, "quadratic_potential", dict(x=z, center=ref, weights=prepared["weights"]))
        elif field["kind"] == "quadratic":
            if i == 0:
                name = "probe"
            else:
                add(name, "optimization", dict(q=q, c=c, x=d))
        else:
            add(name, "differential", dict(a=field["a"], offset=field["offset"], x=d), "affine_exp", link=i == 0)
        mapping[key] = name
    plan = dict(schema_version=VERSION, run_id=scene["run_id"], data_basis=scene["data_basis"],
                model=_describe(scene, prepared, methods), steps=steps)
    return prepared, ids, mapping, plan
