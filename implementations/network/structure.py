"""Structural analysis on confirmed ties, with explicit uncertainty bounds."""
from fractions import Fraction

from ..networks import networks


def graph(frame, weight=None):
    result = {u: {} for u in frame.ids}
    for edge in frame.data["edges"]:
        if edge["status"] != "present":
            continue
        value = 1 if weight is None else edge[weight]
        if value is None:
            return None
        u, v = edge["u"], edge["v"]
        result[u][v] = value
        if not frame.data["directed"]:
            result[v][u] = value
    return {u: dict(sorted(row.items())) for u, row in result.items()}


def projection(g):
    return {u: {v: 1 for v in g if v in g[u] or u in g[v]} for u in g}


def reachable(g):
    return {u: set(networks("bfs", g, source=u)["order"]) for u in g}


def components(reach):
    # Mutual reachability is an equivalence relation.
    seen, parts = set(), []
    for u in reach:
        if u not in seen:
            part = sorted(v for v in reach[u] if u in reach[v])
            parts.append(part)
            seen.update(part)
    return parts


def paths(g):
    if g is None:
        return None
    return {u: networks("routes", g, source=u) for u in g}


def structure(frame):
    g = graph(frame)
    n = len(g)
    possible = {u: {v: 1 for v in g if frame.status(u, v) in ("present", "unknown")} for u in g}
    lower, upper = reachable(g), reachable(possible)
    # None = a path would require at least one unconfirmed tie.
    reach = [[True if v in lower[u] else None if v in upper[u] else False for v in g] for u in g]
    m, cap = (sum(map(len, a.values())) for a in (g, possible))
    divisor = 1 if frame.data["directed"] else 2
    return dict(ids=list(g), adjacency=[[frame.status(u, v) for v in g] for u in g],
                edge_count=m // divisor, unknown_pairs=(cap-m) // divisor,
                density_bounds=[str(Fraction(x, n*(n-1))) for x in (m, cap)] if n > 1 else None,
                weak=components(reachable(projection(g))), strong=components(lower),
                reachable=reach, hops=paths(g), cost=paths(graph(frame, "cost")))
