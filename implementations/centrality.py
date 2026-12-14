"""Unweighted simple undirected graph measures."""
from fractions import Fraction
from .networks import _validate


def centrality(graph):
    g = _validate(graph)
    n = len(g)
    if not 2 <= n <= 250 or any(u == v or u not in g[v] for u in g for v in g[u]):
        raise ValueError("simple undirected graph on 2..250 vertices required")
    adj = {u: set(g[u]) for u in g}
    degree = {u: len(a) for u, a in adj.items()}
    cluster = {}
    for u, neighbors in adj.items():
        k = degree[u]
        links = sum(len(adj[v] & neighbors) for v in neighbors)
        cluster[u] = str(Fraction(links, k*(k-1))) if k > 1 else "0"
    return dict(degree=degree, clustering=cluster,
                centrality={u: str(Fraction(k, n-1)) for u, k in degree.items()},
                density=str(Fraction(sum(degree.values()), n*(n-1))))
