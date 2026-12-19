"""Deterministic positive-gain modularity merges on binary weak projection."""
from fractions import Fraction
from itertools import combinations

from .structure import graph, projection


def detect(frame):
    g = projection(graph(frame))
    m = sum(map(len, g.values())) // 2
    parts = [(u,) for u in g]
    trace = []

    def volume(group):
        return sum(len(g[u]) for u in group)

    def cross(a, b):
        return sum(v in g[u] for u in a for v in b)

    def gain(a, b):
        return Fraction(cross(a, b), m) - Fraction(volume(a)*volume(b), 2*m*m)

    while m and len(parts) > 1:
        # Lexicographic order resolves equal gains, independently of input order.
        delta, a, b = min((-gain(a, b), a, b) for a, b in combinations(parts, 2))
        if delta >= 0:
            break
        trace.append(dict(left=list(a), right=list(b), gain=str(-delta)))
        parts.remove(a)
        parts.remove(b)
        parts.append(tuple(sorted(a+b)))
        parts.sort()

    q = sum(Fraction(cross(p, p), 2*m) - Fraction(volume(p), 2*m)**2 for p in parts) if m else None
    membership = {u: i for i, p in enumerate(parts) for u in p}
    counts = [[0]*len(parts) for _ in parts]
    for e in frame.data["edges"]:
        if e["status"] == "present":
            i, j = membership[e["u"]], membership[e["v"]]
            counts[i][j] += 1
            if i != j and not frame.data["directed"]:
                counts[j][i] += 1
    return dict(parts=list(map(list, parts)), membership=membership, edge_counts=counts,
                modularity=str(q) if m else None, merges=trace, projection_edges=m)
