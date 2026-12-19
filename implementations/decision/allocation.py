"""Finite global optimization and certified single-commodity transport."""
from fractions import Fraction
from itertools import product

from ..core import rational
from ..exact import column
from ..network.contract import validate as frames
from ..networks import networks
from . import continuous, frontier
from .contract import check_model


def optimize(m):
    check_model(m)
    if m["domain"] == "choices":
        return frontier.choices(m)
    if m["domain"] == "integer":
        axes = [range(v["lower"], v["upper"]+1) for v in m["variables"]]
        return frontier.evaluate(m, ((f"i{i}", column(x)) for i,x in enumerate(product(*axes))))
    hull = frontier.linear_frontier(m)
    if hull is not None:
        return hull
    return dict(continuous.solve(m), frontier_complete=False)


def allocate(network, source, sink, unit):
    series = frames(network)
    if len(series) != 1 or "bridge" in network:
        raise ValueError("one network snapshot without analysis options required")
    frame = series[0]
    if not frame.data["directed"] or frame.data["coverage"] != "complete":
        raise ValueError("complete directed coverage required")
    graph = {u: {} for u in frame.ids}
    for (u,v), edge in frame.edges.items():
        cap = edge.get("attributes", {}).get("capacity")
        if edge["status"] == "present":
            if not 0 <= rational(cap) <= 10**9:
                raise ValueError("capacity out of range")
            graph[u][v] = cap
        elif cap is not None:
            raise ValueError("capacity on absent edge")

    result = networks("flow", graph, source=source, sink=sink)
    side, value = set(result["source_side"]), Fraction(result["value"])
    balance, cut = dict.fromkeys(graph, 0), 0
    valid = source in side and sink not in side
    for u, edges in graph.items():
        for v, cap in edges.items():
            flow = Fraction(result["flow"][u][v])
            valid &= 0 <= flow <= rational(cap)
            balance[u] += flow
            balance[v] -= flow
            if u in side and v not in side:
                cut += rational(cap)
    valid &= all(b == (value if u == source else -value if u == sink else 0)
                 for u,b in balance.items())
    if not valid or value != cut:
        return dict(status="undetermined", feasible=None, global_guaranteed=False)
    return dict(result, unit=unit, cut_capacity=str(cut), feasible=True,
                status="optimal", global_guaranteed=True)
