"""Directed graphs with exact signed weights."""
from collections import deque
from math import inf
from .core import rational


def _validate(graph):
    if not isinstance(graph, dict) or not graph:
        raise ValueError("nonempty graph required")
    for u, edges in graph.items():
        if not isinstance(u, str) or not u or not isinstance(edges, dict):
            raise ValueError("expected vertex name and adjacency object")
        if not edges.keys() <= graph.keys():
            raise ValueError("unknown vertex")
    return {u: {v: rational(w) for v, w in edges.items()} for u, edges in graph.items()}


def _walk(g, source, depth=False):
    pending = deque([source])
    visited = {}
    while pending:
        u = pending.pop() if depth else pending.popleft()
        if u not in visited:
            visited[u] = None
            pending.extend(reversed(g[u]) if depth else g[u])
    return list(visited)


def _connectivity(g):
    source = next(iter(g))
    reverse = {u: {} for u in g}
    for u in g:
        for v in g[u]:
            reverse[v][u] = None
    both = {u: g[u] | reverse[u] for u in g}
    return {"weak": len(_walk(both, source)) == len(g),
            "strong": len(_walk(g, source)) == len(_walk(reverse, source)) == len(g)}


def _format(d):
    return {v: None if w == inf else str(w) for v, w in d.items()}


def _bellman(g, source):
    d = dict.fromkeys(g, inf)
    d[source] = 0
    for _ in g:
        old = d.copy()
        for u in g:
            if old[u] != inf:
                for v, w in g[u].items():
                    d[v] = min(d[v], old[u]+w)
        if old == d:
            return _format(d)
    raise ValueError("reachable negative cycle")


def _floyd(g):
    d = {u: {v: g[u].get(v, inf) for v in g} for u in g}
    for u in g:
        d[u][u] = min(0, d[u][u])
    for k in g:
        for u in g:
            if d[u][k] == inf:
                continue
            for v in g:
                if d[k][v] != inf:
                    d[u][v] = min(d[u][v], d[u][k]+d[k][v])
        if any(d[u][u] < 0 for u in g):
            raise ValueError("negative cycle")
    return {u: _format(row) for u, row in d.items()}


def networks(op, graph, **data):
    g = _validate(graph)
    if op in ("bfs", "dfs", "bellman_ford"):
        if set(data) != {"source"} or data["source"] not in g:
            raise ValueError("valid source required")
        if op == "bellman_ford":
            return {"distances": _bellman(g, data["source"])}
        return {"order": _walk(g, data["source"], op == "dfs")}
    if data:
        raise ValueError("unexpected parameters")
    if op == "adjacency":
        return {"vertices": list(g), "matrix": [
            [str(g[u][v]) if v in g[u] else None for v in g] for u in g]}
    if op == "connected":
        return _connectivity(g)
    if op == "floyd_warshall":
        return {"distances": _floyd(g)}
    raise ValueError("unknown graph operation")
