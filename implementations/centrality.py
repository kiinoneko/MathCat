"""Unweighted simple undirected graph measures."""
from fractions import Fraction
from .networks import _validate


def centrality(graph, op=None):
    g = _validate(graph)
    n = len(g)
    if not 2 <= n <= 250 or any(u == v or u not in g[v] for u in g for v in g[u]):
        raise ValueError("simple undirected graph on 2..250 vertices required")
    adj = {u: set(g[u]) for u in g}
    if op == "spectral":
        return _spectral(adj)
    if op == "paths":
        return _paths(adj)
    if op is not None:
        raise ValueError("unknown operation")
    degree = {u: len(a) for u, a in adj.items()}
    cluster = {}
    for u, neighbors in adj.items():
        k = degree[u]
        links = sum(len(adj[v] & neighbors) for v in neighbors)
        cluster[u] = str(Fraction(links, k*(k-1))) if k > 1 else "0"
    return dict(degree=degree, clustering=cluster,
                centrality={u: str(Fraction(k, n-1)) for u, k in degree.items()},
                density=str(Fraction(sum(degree.values()), n*(n-1))))


def _paths(adj):
    n = len(adj)
    bet = dict.fromkeys(adj, Fraction(0))
    closeness = {}
    for source in adj:
        order = [source]
        distance = {source: 0}
        count = dict.fromkeys(adj, 0)
        count[source] = 1
        for v in order:
            for w in adj[v]:
                if w not in distance:
                    distance[w] = distance[v]+1
                    order.append(w)
                if distance[w] == distance[v]+1:
                    count[w] += count[v]
        reached = len(order)-1
        closeness[source] = str(Fraction(reached**2, (n-1)*sum(distance.values()))) if reached else "0"
        dependency = dict.fromkeys(adj, Fraction(0))
        for w in reversed(order[1:]):
            bet[w] += dependency[w]
            for v in adj[w]:
                if distance[v]+1 == distance[w]:
                    dependency[v] += (1+dependency[w])*Fraction(count[v], count[w])
    return dict(closeness=closeness,
                betweenness={u: str(b/((n-1)*(n-2))) if n > 2 else "0" for u, b in bet.items()})


def _spectral(adj):
    import numpy as np
    from .networks import _walk
    n = len(adj)
    a = np.array([[v in adj[u] for v in adj] for u in adj], dtype=float)
    degree = a.sum(axis=1)
    transition = a/np.where(degree, degree, 1)[:, None]
    transition[degree == 0] = 1/n
    # Resolve the damped fixed point directly, including dangling vertices.
    rank = np.linalg.solve(np.eye(n)-.85*transition.T, np.full(n, .15/n))
    eigen = None
    if len(_walk(adj, next(iter(adj)))) == n:
        _, q = np.linalg.eigh(a)
        eigen = dict(zip(adj, np.abs(q[:, -1]).tolist()))
    return dict(pagerank=dict(zip(adj, rank.tolist())), eigenvector=eigen)
