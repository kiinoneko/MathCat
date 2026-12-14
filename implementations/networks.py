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
    if op == "tree":
        return _tree(g, **data)
    if op == "flow":
        return _flow(g, **data)
    if op == "routes":
        return _routes(g, **data)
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


def _routes(g, source):
    if source not in g or len(g) > 250:
        raise ValueError("valid source and at most 250 vertices required")
    d = dict.fromkeys(g, inf)
    d[source] = 0
    for _ in range(len(g)-1):
        old = d.copy()
        for u in g:
            if old[u] != inf:
                for v, w in g[u].items():
                    d[v] = min(d[v], old[u]+w)
        if old == d:
            break
    # Seed all relaxable endpoints, then take their forward closure.
    bad = {v for u in g if d[u] != inf for v, w in g[u].items() if d[u]+w < d[v]}
    queue = deque(bad)
    while queue:
        for v in g[queue.popleft()]:
            if v not in bad:
                bad.add(v)
                queue.append(v)
    paths = {} if source in bad else {source: [source]}
    queue = deque(paths)
    while queue:
        u = queue.popleft()
        for v, w in g[u].items():
            if v not in paths and v not in bad and d[u]+w == d[v]:
                paths[v] = paths[u]+[v]
                queue.append(v)
    return {"paths": paths, "unbounded": sorted(bad),
            "distances": {v: str(d[v]) if v in paths else None for v in g}}


def _tree(g):
    if len(g) > 150 or any(u == v or g[v].get(u) != w for u in g for v, w in g[u].items()):
        raise ValueError("symmetric weights without loops, up to 150 vertices")
    reached = {next(iter(g))}
    total, edges = 0, []
    while len(reached) < len(g):
        w, u, v = min((w, u, v) for u in reached for v, w in g[u].items() if v not in reached)
        edges.append([u, v, str(w)])
        total += w
        reached.add(v)
    return dict(edges=edges, weight=str(total))


def _flow(g, source, sink):
    if source not in g or sink not in g or source == sink or len(g) > 150:
        raise ValueError("distinct terminals on up to 150 vertices required")
    residual = {u: dict(edges) for u, edges in g.items()}
    for u, edges in g.items():
        for v, capacity in edges.items():
            if capacity < 0:
                raise ValueError("negative capacity")
            residual[v].setdefault(u, 0)
    total = 0
    while True:
        parent = {source: None}
        queue = deque([source])
        while queue:
            u = queue.popleft()
            for v, cap in residual[u].items():
                if cap > 0 and v not in parent:
                    parent[v] = u
                    queue.append(v)
        if sink not in parent:
            return dict(value=str(total), source_side=sorted(parent),
                        flow={u: {v: str(max(0, w-residual[u][v])) for v, w in edges.items()}
                              for u, edges in g.items()})
        v, path = sink, []
        while v != source:
            path.append((parent[v], v))
            v = parent[v]
        inc = min(residual[u][v] for u, v in path)
        total += inc
        for u, v in path:
            residual[u][v] -= inc
            residual[v][u] += inc
