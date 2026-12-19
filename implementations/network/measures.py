"""Exact geodesic fractions and incoming Perron centrality on confirmed links."""
from fractions import Fraction

import numpy as np

from ..centrality import centrality
from .structure import graph, structure


def geodesics(g, routes):
    """Positive lengths give a shortest-path DAG for each source."""
    n = len(g)
    bet = dict.fromkeys(g, Fraction())
    close = {}
    for s in g:
        d = {u: int(x) for u, x in routes[s]["distances"].items() if x is not None}
        order = sorted(d, key=d.get)
        count = dict.fromkeys(g, 0)
        count[s] = 1
        successors = {}
        for u in order:
            successors[u] = [v for v, w in g[u].items() if d[v] == d[u]+w]
            for v in successors[u]:
                count[v] += count[u]
        dep = dict.fromkeys(g, Fraction())
        for u in reversed(order[1:]):
            for v in successors[u]:
                dep[u] += Fraction(count[u], count[v]) * (1+dep[v])
            bet[u] += dep[u]
        close[s] = str(Fraction((len(d)-1)**2, (n-1)*sum(d.values()))) if len(d) > 1 else "0"
    return dict(closeness=close, betweenness={
        u: str(x/((n-1)*(n-2))) if n > 2 else "0" for u, x in bet.items()})


def incoming(g):
    a = np.array([[float(u in g[v]) for v in g] for u in g])
    values, vectors = np.linalg.eig(a)
    i = values.real.argmax()
    v = np.abs(vectors[:, i])
    if np.any(v <= 0) or np.linalg.norm(a @ v-values[i].real*v) > 1e-10:
        raise ArithmeticError("Perron residual")
    return dict(zip(g, v.tolist()))


def measures(frame, s=None):
    s = structure(frame) if s is None else s
    g = graph(frame)
    n = len(g)
    if n == 1:
        return dict(out_degree=None, in_degree=None, hops=None, cost=None,
                    eigenvector=None, spectral_status="singleton")
    if frame.data["directed"]:
        out = {u: str(Fraction(len(g[u]), n-1)) for u in g}
        inc = {u: str(Fraction(sum(u in row for row in g.values()), n-1)) for u in g}
        hops = geodesics(g, s["hops"])
        eigen = incoming(g) if len(s["strong"]) == 1 else None
    else:
        out = inc = centrality(g)["centrality"]
        hops = centrality(g, "paths")
        eigen = centrality(g, "spectral")["eigenvector"]
    weighted = geodesics(graph(frame, "cost"), s["cost"]) if s["cost"] is not None else None
    return dict(out_degree=out, in_degree=inc, hops=hops, cost=weighted,
                eigenvector=eigen, spectral_status="ok" if eigen else "not_strongly_connected")
