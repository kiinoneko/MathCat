"""Matched alternatives across finite, explicitly stated assumptions."""
from fractions import Fraction

from .algebra import weights
from .allocation import optimize
from .contract import check_model


def identity(m):
    return (m["domain"], m["variables"],
            {c["id"]: c["values"] for c in m.get("choices", [])},
            [(o["id"],o["sense"],o["unit"],o["scale"]) for o in m["objectives"]])


def compare(model, baseline, cases, robust):
    if model["domain"] == "continuous":
        raise ValueError("finite decisions required for scenario matching")
    if robust and weights(model) is None:
        raise ValueError("robust comparison requires scalar scores")
    selected, efficient = set(baseline["selected"]), set(baseline["frontier"])
    base = {r["id"]:r for r in baseline["candidates"]}
    common = {k for k,r in base.items() if r["feasible"]}
    retained = set(selected)
    results = {"baseline":baseline}
    changes = {}
    for case in cases:
        key, m = case["id"], case["model"]
        check_model(m)
        if key in results or identity(m) != identity(model):
            raise ValueError("distinct scenario IDs and matched decisions, units and scales required")
        comparable = weights(m) == weights(model) and weights(m) is not None
        if robust and not comparable:
            raise ValueError("minimax requires fixed preferences")
        r = results[key] = optimize(m)
        now = set(r["selected"])
        retained &= now
        possible = {x["id"] for x in r["candidates"] if x["feasible"]}
        common &= possible
        delta = {}
        if comparable:
            for x in r["candidates"]:
                old = base[x["id"]]["score"]
                if old is not None and x["feasible"]:
                    delta[x["id"]] = str(Fraction(x["score"])-Fraction(old))
        changes[key] = dict(retained=sorted(selected & now), lost_feasibility=sorted(selected-possible),
                            frontier_added=sorted(set(r["frontier"])-efficient),
                            frontier_removed=sorted(efficient-set(r["frontier"])),
                            score_delta=delta, comparable_scores=comparable)
    summary = dict(cases={k:v for k,v in results.items() if k != "baseline"},
                   changes=changes, common_feasible=sorted(common), always_selected=sorted(retained))
    if robust:
        peaks = {k:{} for k in sorted(common)}
        for key,r in results.items():
            for x in r["candidates"]:
                if x["id"] in common:
                    peaks[x["id"]][key] = Fraction(x["score"])
        worst = {k:max(scores.values()) for k,scores in peaks.items()}
        best = min(worst.values(),default=None)
        summary["minimax"] = dict(status="optimal" if common else "infeasible",
                                  feasible=bool(common), global_guaranteed=bool(common),
                                  score=str(best) if common else None,
                                  selected=[k for k,v in worst.items() if v == best],
                                  worst={k:dict(score=str(v),cases=[i for i,s in peaks[k].items() if s == v])
                                         for k,v in worst.items()})
    return summary
