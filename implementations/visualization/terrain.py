"""Conditional slices. No inference of a full-space optimum from a sampled grid."""
from fractions import Fraction

import numpy as np

from ..terrain.feasible import region
from ..terrain.fields import quadratic_parts, stationary
from ..terrain.space import prepare
from .geometry import bounds, evaluate, grid, scales
from .style import GOLD, INK, RED, TEAL, panel, sheet, short


def _slice(record, count, extra):
    scene, opt = record["scene"], record["optimum"]
    space = prepare(scene["space"])
    for key, value in space.items():
        if key != "points" and value != record["space"][key]:
            raise ValueError("terrain coordinate mismatch")
    ref = space["reference"]["z"]
    parts = quadratic_parts(scene["field"], space["weights"])
    rows = region(scene["space"], space, scene["constraints"])
    points = []
    for key, p in space["points"].items():
        saved = record["space"]["points"][key]
        if any(saved[k] != v for k, v in p.items()):
            raise ValueError("point mismatch")
        on_plane = p["usable"] and p["z"][2:] == ref[2:]
        if p["usable"]:
            val, grad = evaluate(parts, ref, p["z"])
            if not np.allclose([val, *grad], [saved["value"], *saved["gradient"]],
                               atol=1e-10, rtol=1e-10):
                raise ValueError("point field mismatch")
        points.append(dict(id=key, z=p["z"], status=p["axis_status"], on_plane=on_plane,
                           value=saved["value"]))
    stationary_info = stationary(*parts[:2])
    if stationary_info != opt["stationary"]:
        raise ValueError("stationary analysis mismatch")
    marks = []
    sample = [ref, *extra]+[p["z"] for p in points if p["on_plane"]]
    d = stationary_info["particular"]
    if d:
        z = [r+float(Fraction(x)) for r, x in zip(ref, d, strict=True)]
        if z[2:] == ref[2:]:
            sample.append(z)
            marks.append(dict(z=z, label=stationary_info["classification"], kind="stationary"))
    if opt["point"] and opt["point"]["z"][2:] == ref[2:]:
        z = opt["point"]["z"]
        sample.append(z)
        marks.append(dict(z=z, label="optimum", kind="optimum"))
    if stationary_info["classification"] == "saddle":
        sample.extend([[2*r-v for r, v in zip(ref, x)] for x in sample])
    for mark in marks:
        mark["value"] = float(evaluate(parts, ref, mark["z"])[0])
    layer = grid(parts, space, rows, bounds(sample), count)
    layer.update(role=scene["field"]["role"], sense=scene["field"]["sense"],
                 status=opt["status"], points=points, marks=marks,
                 basis_sha256=record["scene_sha256"])
    return layer


def series(result, options):
    runs = [result["baseline"], result["alternative"]] if "baseline" in result else [result]
    layers = [_slice(r, options["grid"], []) for r in runs]
    if len({(g["role"], g["sense"]) for g in layers}) != 1:
        raise ValueError("incompatible field comparison")
    scales(layers)
    return dict(layers=layers)


def boundaries(ax, g):
    section = g["constraints"]
    if not section["rows"]:
        return
    dim = len(g["axes"])
    for row in section["rows"]:
        ends = row["boundary"]
        if dim == 2 and len(ends) == 2:
            ax.plot(*zip(*ends), "--", color=RED, lw=1.8, zorder=4)
        elif dim == 1 and ends:
            ax.axvline(ends[0][0], ls="--", color=RED, lw=1.8)
    vertices = section["feasible"]
    if not vertices:
        ax.text(.02, .95, "No feasible point in view", transform=ax.transAxes, va="top",
                bbox=dict(facecolor="white", edgecolor="none"))
    elif dim == 1:
        a, b = min(vertices)[0], max(vertices)[0]
        if a == b:
            ax.axvline(a, color=TEAL, lw=4)
        else:
            ax.axvspan(a, b, color=TEAL, alpha=.14)
    elif len(vertices) == 1:
        ax.scatter(*vertices[0], s=115, color="white", edgecolor=INK, zorder=5)
    elif len(vertices) == 2:
        ax.plot(*zip(*vertices), color="white", lw=5, zorder=5)
        ax.plot(*zip(*vertices), color=TEAL, lw=2.6, zorder=5)
    else:
        ax.fill(*zip(*vertices), facecolor="white", alpha=.22, hatch="//", edgecolor=INK)


def plane(ax, g, options, title, vectors=None, vector_scale=None):
    x, y = g["coordinates"]
    lo, hi = g["color_limits"]
    ax.grid(False)
    img = ax.pcolormesh(x, y, g["value"], cmap=options["palette"],
                        vmin=lo, vmax=hi, shading="nearest")
    for level in g["contours"]:
        for path in level["paths"]:
            ax.plot(*zip(*path), lw=1., color="white", alpha=.8)
    if vectors is not None:
        step = max(1, len(x)//8)
        v = np.asarray(vectors)
        norm = np.linalg.norm(v, axis=-1).max() if vector_scale is None else vector_scale
        if norm > 0:
            dx = min(x[-1]-x[0], y[-1]-y[0])
            u, w = v[::step, ::step].transpose(2, 0, 1)
            ax.quiver(x[::step], y[::step], u, w, angles="xy", scale_units="xy",
                      scale=norm*11/dx, pivot="middle", color=INK, edgecolor="white",
                      linewidth=.35, width=.006, zorder=3)
    boundaries(ax, g)
    ax.set(xlim=g["limits"][0], ylim=g["limits"][1])
    ax.set_aspect("equal", adjustable="box")
    panel(ax, title, *(short(k, 14)+"  [z]" for k in g["axes"]))
    return img


def profile(ax, g, title):
    x = g["coordinates"][0]
    panel(ax, title, short(g["axes"][0])+"  [z]", g["role"].title()+"  [1]")
    ax.plot(x, g["value"], color=INK, lw=2)
    ax.set(xlim=g["limits"][0], ylim=g["color_limits"])
    boundaries(ax, g)


def _marks(ax, g):
    visible = [p["z"][:2] if len(p["z"]) > 1 else [p["z"][0], p["value"]]
               for p in g["points"] if p["on_plane"]]
    if visible:
        ax.scatter(*zip(*visible), color="white", edgecolor=INK, s=42, zorder=6, label="Input")
    for mark in g["marks"]:
        opt = mark["kind"] == "optimum"
        xy = mark["z"][:2]
        if len(xy) == 1:
            # Use the exact sampled point's own value, not the closest grid cell.
            xy = [xy[0], mark["value"]]
        label = mark["label"].title()
        if not opt and g["constraints"]["rows"]:
            label = "Free "+label.lower()
        ax.scatter(*xy, s=195 if opt else 105, color=GOLD if opt else "white",
                   marker="*" if opt else "D", edgecolor=INK, label=label, zorder=7)
    if visible or g["marks"]:
        ax.legend(loc="upper center", bbox_to_anchor=(.5, -.13), ncols=3, columnspacing=1.0)


def draw(doc):
    layers, settings = doc["data"]["layers"], doc["display"]
    g = layers[0]
    note = ("Separate reference slices   ·   remaining axes fixed at each reference" if len(layers)>1
            else f"{g['role'].title()}    /    {g['status']}    ·    arrows show positive gradient")
    if any(x["constraints"]["rows"] for x in layers):
        note += "    ·    red dashed boundary, hatched or teal feasible set"
    fig = sheet(doc, "Static terrain", note)
    fig.subplots_adjust(bottom=.21, top=.785, wspace=.25)
    width = 2 if len(g["axes"]) == 2 or len(layers)>1 else 1
    for i, item in enumerate(layers):
        title = ["Baseline slice", "Alternative slice"][i] if len(layers)>1 else ("Level sets" if len(item["reference"]) == 2 else "Reference slice")
        ax = fig.add_subplot(1, width, i+1)
        if len(item["axes"]) == 1:
            profile(ax, item, "Field section")
        else:
            img = plane(ax, item, settings, title, item["gradient"])
            fig.colorbar(img, ax=ax, shrink=.78, pad=.04, label=item["role"].title()+"  [1]")
        _marks(ax, item)
    if len(layers) == 1 and width == 2:
        ax = fig.add_subplot(122, projection="3d")
        x, y = np.meshgrid(*g["coordinates"])
        lo, hi = g["color_limits"]
        ax.plot_surface(x, y, np.asarray(g["value"]), cmap=settings["palette"],
                        vmin=lo, vmax=hi, rstride=1, cstride=1, linewidth=.24, edgecolor="#ffffff60")
        ax.view_init(elev=settings["elevation"], azim=settings["azimuth"])
        panel(ax, "Full field   /   feasibility shown at left", *[short(k)+"  [z]" for k in g["axes"]])
        ax.set_zlabel(g["role"].title()+"  [1]")
        ax.set_zlim(lo, hi)
    return fig
