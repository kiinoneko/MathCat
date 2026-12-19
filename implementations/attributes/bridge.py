"""Explicit handoff of PCA coordinates, without prescribing an objective or time law."""
from copy import deepcopy

from ..evolution.output import simulate
from ..pipeline.control import plan_limits
from ..registry import ROOT, validate_schema
from ..terrain.analysis import analyze as static_analysis


def static_scene(snapshot, landscape):
    """Only the coordinates are inferred. The caller supplies every field parameter."""
    plan_limits(landscape)
    keys = {"id", "purpose", "reference", "reference_reason", "weights", "distance_reason",
            "field", "constraints"}
    if not isinstance(landscape, dict) or landscape.keys() != keys:
        raise ValueError("explicit field, reference and distance specification required")
    request, pca = snapshot["request"], snapshot["reduction"]
    ids = snapshot["matrix"]["ids"]
    n = pca["retained"]
    if not n or len(ids) > 15 or "reference" in ids:
        raise ValueError("terrain needs variation, <=15 observations and no reserved reference ID")
    weights = landscape["weights"]
    if not isinstance(weights, list) or len(weights) != n:
        raise ValueError("one terrain weight for each retained axis")
    keys = [f"pc{j+1}" for j in range(n)]
    basis_id = pca["frame_sha256"]
    axes = [dict(key=k, meaning=f"基準断面の第{i+1}主成分", unit="1", kind="abstract",
                 scale="interval", bounds=[None, None],
                 basis=dict(kind="defined", reason="PCA frame " + basis_id),
                 weight=weights[i], weight_reason=landscape["distance_reason"],
                 normalization=dict(mode="affine", origin=0, span=1, reason="無次元の得点をそのまま渡す。"))
            for i, k in enumerate(keys)]

    def point(scores):
        return dict(axes=keys, units=["1"]*n, values=scores)

    space = dict(target_set=dict(definition=request["population"], unit_of_analysis="対象ID",
                                 inclusion_rule="基準時点の数量属性が完全な行"),
                 dimension=n, axes=axes, reference=point(landscape["reference"]),
                 reference_reason=landscape["reference_reason"],
                 points=[dict(id=k, role="evaluation", **point(x))
                         for k, x in zip(ids, pca["scores"], strict=True)])
    return deepcopy(dict(schema_version="0.1.0", id=landscape["id"], run_id=request["run_id"]+"_pc",
                         name="属性の主成分空間に置いた地形", purpose=landscape["purpose"],
                         data_basis="simulated" if request["basis"] == "simulated" else "estimated",
                         assumptions=[request["settings"]["reason"], "主軸は基準時点で固定する。"],
                         limitations=["捨てた方向の変化を表さない。目的と因果は得点から決められない。"],
                         space=space, field=landscape["field"], constraints=landscape["constraints"],
                         p=2, distance_reason=landscape["distance_reason"]))


def connect(report, connection):
    plan_limits(connection)
    if not isinstance(connection, dict) or set(connection) not in ({"landscape"}, {"landscape", "evolution"}):
        raise ValueError("unknown connection")
    base = report.get("baseline", report)
    scene = static_scene(base, connection["landscape"])
    static = static_analysis(scene)
    if static["execution"] != "ok":
        raise ValueError("terrain evaluation failed")
    validate_schema(static, ROOT / "interfaces/terrain-result.schema.json")
    validate_schema(static["pipeline"], ROOT / "interfaces/pipeline-result.schema.json")
    result = dict(frame_sha256=base["reduction"]["frame_sha256"], static=static,
                  dynamic=None, endpoint=None, specification=deepcopy(connection))
    if "evolution" not in connection:
        return result
    if report.get("kind") != "time" or report["frozen"]["status"] != "ok":
        raise ValueError("two matched times and a frozen frame required")
    evo = connection["evolution"]
    if (not isinstance(evo, dict) or "terrain" in evo or "initial_basis" in evo
            or evo.get("mode") not in ("continuous", "discrete")
            or evo.get("initial") not in report["ids"]):
        raise ValueError("specify one paired initial object and a deterministic law")
    initial_basis = dict(kind=scene["data_basis"], reason="基準断面の主成分得点を初期値とする。")
    request = dict(evo, initial_basis=initial_basis, terrain=scene)
    validate_schema(request, ROOT / "interfaces/evolution.schema.json")
    clock = evo["time"]
    start, stop = base["request"]["time"], report["alternative"]["request"]["time"]
    if (clock["unit"] != start["unit"] or clock["start"] != start["value"] or
            float(clock["start"])+clock["steps"]*float(clock["step"]) != stop["value"]):
        raise ValueError("dynamic time grid must match the two time stamps")
    dynamic = simulate(request)
    i = report["ids"].index(evo["initial"])
    observed = report["frozen"]["later_scores"][i]
    modeled = dynamic["samples"][-1]["z"]
    result.update(dynamic=dynamic, endpoint=dict(id=evo["initial"], supplied_projection=observed,
                  modeled=modeled, residual=[x-y for x, y in zip(observed, modeled, strict=True)]))
    return result
