"""Structural sensitivity under specified scenarios, without probability weights."""
from fractions import Fraction
from itertools import permutations, combinations, product

from ..attributes.analysis import compare as compare_attributes
from ..attributes.analysis import partition_change
from ..evolution.output import simulate
from ..network.contract import Frame, validate as validate_network
from ..network.series import snapshot
from ..registry import ROOT, validate_schema
from ..terrain.analysis import compare as compare_fields


def span(values):
    return [min(values), max(values)]


def terrain(baseline, alternative):
    pair = compare_fields(baseline, alternative)
    validate_schema(pair, ROOT/"interfaces/terrain-result.schema.json")
    points = {}
    for key, status in pair["points"].items():
        bounds = None
        if status["comparable"]:
            bounds = span([pair[k]["space"]["points"][key]["value"]
                           for k in ("baseline", "alternative")])
        points[key] = dict(status, value_range=bounds)
    return dict(points=points, changes=pair["changes"],
                plans=[pair[k]["pipeline"]["plan_sha256"] for k in ("baseline","alternative")])


def evolution(baseline, alternative):
    x, y = simulate(baseline), simulate(alternative)
    if (baseline["mode"] == "markov" or x["coordinates"] != y["coordinates"] or
            any(baseline[k] != alternative[k] for k in ("mode","time","initial")) or
            baseline["terrain"]["space"] != alternative["terrain"]["space"]):
        raise ValueError("matching deterministic space, initial ID, law type and clock required")
    out = []
    for u,v in zip(x["samples"], y["samples"], strict=True):
        out.append(dict(time=u["time"], baseline=u["z"], alternative=v["z"],
                        ranges=[span(p) for p in zip(u["z"], v["z"], strict=True)]))
    return dict(coordinates=x["coordinates"], samples=out,
                plans=[[seg["pipeline"]["plan_sha256"] for seg in r["segments"]] for r in (x,y)])


def attributes(baseline, alternative):
    report = compare_attributes(baseline, alternative)
    if report["kind"] != "scenario":
        raise ValueError("stability requires one time point")
    return {k: report[k] for k in ("changes","ids","baseline_only","alternative_only",
                                   "discarded_fractions","partitions","distance_delta")}


def network(request):
    frames = validate_network(request)
    if len(frames) != 1 or "bridge" in request or len(frames[0].ids) < 2:
        raise ValueError("one network frame with at least two vertices and no nested bridge")
    f = frames[0]
    pairs = permutations if f.data["directed"] else combinations
    unknown = [p for p in pairs(f.ids,2) if f.status(*p) == "unknown"]
    if not 1 <= len(unknown) <= 6:
        raise ValueError("specify one to six uncertain pairs for exhaustive evaluation")
    fixed = {p:e for p,e in f.edges.items() if e["status"] == "present"}
    values = {u: {"out_degree":[], "closeness":[], "betweenness":[]} for u in f.ids}
    components, agreements, first = [], [], None
    for bits in product((0,1), repeat=len(unknown)):
        edges = fixed.copy()
        for (u,v), active in zip(unknown, bits, strict=True):
            if active:
                edges[u,v] = dict(u=u,v=v,status="present",cost=None,strength=None,
                                  source="hypothetical completion")
        data = dict(f.data, edges=list(edges.values()), coverage="complete")
        result = snapshot(Frame(data, f.ids, edges))
        c = result["centrality"]
        for u, metrics in values.items():
            for name, seq in metrics.items():
                source = c if name == "out_degree" else c["hops"]
                seq.append(Fraction(source[name][u]))
        components.append(len(result["structure"]["weak"]))
        labels = [result["groups"]["membership"][u] for u in f.ids]
        if first is None:
            first = labels
        agreements.append(partition_change(f.ids, first, labels)["agreement"])
    return dict(pairs=[list(p) for p in unknown], cases=len(components),
                weak_component_range=span(components), agreement_vs_confirmed=span(agreements),
                centrality={u:{k:list(map(str,span(seq))) for k,seq in m.items()}
                            for u,m in values.items()})


def evaluate(spec):
    results = {"interpretation":"scenario_bounds_without_probability"}
    for fn in (terrain, evolution, attributes):
        if fn.__name__ in spec:
            results[fn.__name__] = fn(**spec[fn.__name__])
    if "network" in spec:
        results["network"] = network(spec["network"])
    return results
