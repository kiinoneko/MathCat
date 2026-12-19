"""Exact half-plane clipping and separate floating-point samples for display."""
from fractions import Fraction

import contourpy
import numpy as np

from .style import span


def bounds(points):
    return [span(min(axis), max(axis)) for axis in list(zip(*points, strict=True))[:2]]


def _clip(vertices, normal, rhs):
    def slack(p):
        return rhs-sum(a*x for a, x in zip(normal, p, strict=True))

    result = []
    for p, q in zip(vertices, vertices[1:]+vertices[:1]):
        u, v = slack(p), slack(q)
        if u >= 0:
            result.append(p)
        if u*v < 0:
            result.append(tuple(x+(y-x)*u/(u-v) for x, y in zip(p, q)))
    return list(dict.fromkeys(result))


def cut(rows, ref, limits):
    """Intersect a viewport with inequalities and both signs of each equality."""
    def numbers(vertices):
        return [[float(x) for x in v] for v in vertices]

    x, y = map(Fraction, limits[0])
    box = [(x,), (y,)]
    if len(limits) == 2:
        lo, hi = map(Fraction, limits[1])
        box = [(x, lo), (y, lo), (y, hi), (x, hi)]
    polygon = box
    lines = []
    for name, eq, a, b in rows:
        coeff = [Fraction(str(c)) for c in a]
        rhs = Fraction(str(b))-sum(w*Fraction(z) for w, z in zip(coeff[2:], ref[2:], strict=True))
        normal = coeff[:2]
        opposite = [-w for w in normal]
        border = _clip(_clip(box, normal, rhs), opposite, -rhs) if any(normal) else []
        lines.append(dict(name=name, equality=eq, normal=list(map(float, normal)),
                          rhs=float(rhs), boundary=numbers(border)))
        polygon = _clip(polygon, normal, rhs)
        if eq:
            polygon = _clip(polygon, opposite, -rhs)
    return dict(rows=lines, feasible=numbers(polygon))


def evaluate(parts, reference, points):
    q, c, offset = parts
    d = np.asarray(points, dtype=float)-reference
    h = d @ np.array(q, dtype=float)
    g = h+c
    values = (d*(.5*h+c)).sum(axis=-1)+offset
    if not np.isfinite(values).all() or not np.isfinite(g).all():
        raise ValueError("nonfinite terrain")
    return values, g


def grid(parts, space, rows, limits, count):
    ref = space["reference"]["z"]
    lines = [np.linspace(*b, count) for b in limits]
    if any(np.any(np.diff(axis) <= 0) for axis in lines):
        raise ValueError("collapsed terrain grid")
    coords = np.stack(np.meshgrid(*lines), axis=-1)
    z = np.broadcast_to(ref, coords.shape[:-1]+(len(ref),)).copy()
    z[..., :len(lines)] = coords
    value, grad = evaluate(parts, ref, z)
    crossing = _saddle(parts, ref, limits) if len(lines) == 2 else None
    return dict(critical_contour=crossing, axes=space["axis_order"][:2], unit="1", normalization=space["normalization"],
                reference=ref, limits=limits, coordinates=[axis.tolist() for axis in lines],
                value=value.tolist(), gradient=grad[..., :2].tolist(), origin="model_grid",
                constraints=cut(rows, ref, limits))


def _saddle(parts, reference, limits):
    """At a saddle level, the two null directions cross. Marching squares is ambiguous."""
    q, c, _ = parts
    a = np.array(q, dtype=float)[:2, :2]
    eigen, basis = np.linalg.eigh(a)
    if not eigen[0] < 0 < eigen[1]:
        return None
    center = np.array(reference[:2])-np.linalg.solve(a, c[:2])
    if any(not lo < v < hi for v, (lo, hi) in zip(center, limits)):
        return None
    height = float(evaluate(parts, reference, [*center, *reference[2:]])[0])
    paths = []
    for sign in (-1, 1):
        direction = basis @ [np.sqrt(eigen[1]), sign*np.sqrt(-eigen[0])]
        intervals = [sorted(((lo-v)/d, (hi-v)/d))
                     for v, d, (lo, hi) in zip(center, direction, limits) if d]
        ends = [max(t[0] for t in intervals), 0, min(t[1] for t in intervals)]
        paths.append([(center+t*direction).tolist() for t in ends])
    return dict(level=height, origin="quadratic_crossing", paths=paths)


def scales(grids):
    low = min(float(np.min(g["value"])) for g in grids)
    high = max(float(np.max(g["value"])) for g in grids)
    for g in grids:
        for point in g.get("marks", []):
            low = min(low, point["value"])
            high = max(high, point["value"])
    limits = [low, high] if low < high else span(low, high)
    for g in grids:
        g.update(color_limits=limits, contours=[])
        if len(g["axes"]) == 2 and low < high:
            x, y = g["coordinates"]
            gen = contourpy.contour_generator(x=x, y=y, z=g["value"], name="serial")
            crossing = g["critical_contour"]
            for level in np.linspace(low, high, 9)[1:-1]:
                if crossing and abs(crossing["level"]-level) <= 1e-12*(high-low):
                    g["contours"].append(crossing)
                    continue
                lines = [line.tolist() for line in gen.lines(level) if len(line) >= 2]
                if lines:
                    g["contours"].append(dict(level=float(level), paths=lines, origin="interpolated"))
