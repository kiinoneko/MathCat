"""Exact rational reference implementations over finite int/float inputs."""
from fractions import Fraction
from heapq import heappop, heappush
from math import isfinite


def rational(value):
    if type(value) not in (int, float):
        raise ValueError("finite int/float required; bool is not a number here")
    if isinstance(value, float) and not isfinite(value):
        raise ValueError("non-finite number")
    return Fraction(value)


def vector(values):
    if not isinstance(values, (list, tuple)) or not values:
        raise ValueError("nonempty vector required")
    return [rational(v) for v in values]


def cauchy_schwarz(x, y):
    x, y = vector(x), vector(y)
    if len(x) != len(y):
        raise ValueError("dimension mismatch")
    dot = sum(a * b for a, b in zip(x, y))
    lhs = dot * dot
    rhs = sum(a * a for a in x) * sum(b * b for b in y)
    return {"lhs": str(lhs), "rhs": str(rhs), "gap": str(rhs - lhs)}


def dijkstra(graph, source):
    if not isinstance(graph, dict) or not graph:
        raise ValueError("nonempty adjacency object required")
    if any(not isinstance(v, str) or not v for v in graph):
        raise ValueError("nonempty string vertex IDs required")
    if not isinstance(source, str) or source not in graph:
        raise ValueError("source not in graph")
    clean = {}
    # Validate the entire graph, including unreachable components.
    for u, edges in graph.items():
        if not isinstance(edges, dict):
            raise ValueError("adjacency object required")
        clean[u] = {}
        for v, weight in edges.items():
            if v not in graph:
                raise ValueError("undeclared destination")
            w = rational(weight)
            if w < 0:
                raise ValueError("negative edge")
            clean[u][v] = w
    distances = {v: None for v in graph}
    previous = {v: None for v in graph}
    distances[source] = Fraction(0)
    queue = [(Fraction(0), source)]
    while queue:
        distance, u = heappop(queue)
        if distance != distances[u]:
            continue
        for v, w in clean[u].items():
            candidate = distance + w
            if distances[v] is None or candidate < distances[v]:
                distances[v] = candidate
                previous[v] = u
                heappush(queue, (candidate, v))
    return {
        "distances": {v: None if d is None else str(d) for v, d in distances.items()},
        "previous": previous,
    }


def quadratic_potential(x, center, weights):
    x, center, weights = vector(x), vector(center), vector(weights)
    if len(x) != len(center) or len(x) != len(weights):
        raise ValueError("dimension mismatch")
    if any(w <= 0 for w in weights):
        raise ValueError("strictly positive weights required")
    delta = [a - b for a, b in zip(x, center)]
    value = sum(w * d * d / 2 for w, d in zip(weights, delta))
    return {
        "potential": str(value),
        "gradient": [str(w * d) for w, d in zip(weights, delta)],
        "weight_sensitivity": [str(d * d / 2) for d in delta],
        "minimizer": [str(c) for c in center],
        "minimum": "0",
    }
