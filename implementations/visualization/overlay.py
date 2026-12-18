"""Join only an explicit E → C → D connection with a fixed, shared basis."""

from ..attributes.bridge import static_scene
from ..terrain.fields import quadratic_parts
from . import attributes, evolution, terrain
from .contract import check_result
from .geometry import evaluate, scales
from .style import GOLD, GROUPS, INK, PURPLE, TEAL, panel, sheet, short, span


def series(record, options):
    attr = attributes.series(record, options)
    report, link = record["analysis"], record["connection"]
    if (attr["kind"] != "time" or not link["dynamic"] or not link["endpoint"] or
            link["frame_sha256"] != attr["frame_sha256"] or
            report["frozen"]["frame_sha256"] != attr["frame_sha256"]):
        raise ValueError("a fixed paired PCA frame and dynamic connection are required")
    static, dynamic = link["static"], link["dynamic"]
    check_result("terrain", static)
    check_result("evolution", dynamic)
    spec = link["specification"]
    scene = static_scene(report["baseline"], spec["landscape"])
    req = dynamic["request"]
    if (scene != static["scene"] or scene != req["terrain"] or
            spec["evolution"] != {k: v for k, v in req.items() if k not in ("terrain", "initial_basis")}
            or req.get("changes") or req["mode"] == "markov"):
        raise ValueError("a single identical terrain, law and coordinate system are required")
    motion = evolution.series(dynamic, options)
    views = attr["views"]
    samples = motion["samples"]
    if any(view["time"] != dict(value=sample["time"], unit=motion["time_unit"])
           for view, sample in zip(views, (samples[0], samples[-1]))):
        raise ValueError("incompatible time grids")
    parts = quadratic_parts(scene["field"], static["space"]["weights"])
    ref = static["space"]["reference"]["z"]
    coords = [s["z"] for s in samples]
    projections = []
    for i, view in enumerate(views):
        points = {}
        for p in view["points"]:
            z = p["score"]
            if z is None:
                continue
            if i == 0 and static["space"]["points"][p["id"]]["z"] != z:
                raise ValueError("terrain and baseline scores differ")
            coords.append(z)
            points[p["id"]] = dict(z=z, value=float(evaluate(parts, ref, z)[0]), group=p["group"])
        projections.append(dict(time=view["time"], points=points))
    end = link["endpoint"]
    k = req["initial"]
    y, z = projections[1]["points"][k]["z"], samples[-1]["z"]
    if end != dict(id=k, supplied_projection=y, modeled=z, residual=[a-b for a, b in zip(y, z)]):
        raise ValueError("endpoint comparison mismatch")
    layer = terrain._slice(static, options["grid"], coords)
    scales([layer])
    layer.update(start=0, end=len(samples)-1)
    return dict(layer=layer, projections=projections, samples=samples, endpoint=end,
                frame_sha256=attr["frame_sha256"], frame=attr["frame"], loss=attr["loss"],
                time_unit=motion["time_unit"], mode=motion["mode"])


def draw(doc):
    s, cfg = doc["data"], doc["display"]
    g, samples = s["layer"], s["samples"]
    title = f"Fixed PCA basis    ·    {s['loss']:.1%} variance omitted    ·    height is potential"
    if g["constraints"]["rows"]:
        title += "    ·    shading = feasible, dashed = boundary"
    fig = sheet(doc, "Linked coordinates", title)
    fig.subplots_adjust(bottom=.19)
    layout = fig.add_gridspec(2, 2, width_ratios=(1.37, 1), wspace=.28)
    main = fig.add_subplot(layout[:, 0])
    two = len(g["axes"]) == 2
    if two:
        img = terrain.plane(main, g, cfg, "Potential and projected points")
        fig.colorbar(img, ax=main, shrink=.7, label="Potential  [1]")
    else:
        terrain.profile(main, g, "Potential and projected points")
        main.set_ylim(*span(*g["color_limits"]))
    evolution.track(main, g, samples)
    for i, view in enumerate(s["projections"]):
        xy = [p["z"] if two else [p["z"][0], p["value"]] for p in view["points"].values()]
        main.scatter(*zip(*xy), marker="^" if i else "o", s=190 if i else 320,
                     edgecolor=PURPLE if i else TEAL, facecolor="none", lw=2, zorder=12,
                     label=f"Input t = {view['time']['value']:g}")
    main.plot([], [], "o-", color=INK, markerfacecolor=GOLD, label="Model")
    main.legend(loc="upper center", bbox_to_anchor=(.5, -.105), ncols=3, columnspacing=1.)
    axis = "Time  ["+short(s["time_unit"])+"]"
    state, value = fig.add_subplot(layout[0, 1]), fig.add_subplot(layout[1, 1])
    panel(state, "Modeled path   /   "+short(s["endpoint"]["id"], 12), axis, "PCA score [1]")
    panel(value, "Potential at modeled states", axis, "Value [1]")
    t = [p["time"] for p in samples]
    for i, k in enumerate(g["axes"]):
        state.plot(t, [p["z"][i] for p in samples], "o-", color=GROUPS[i], label=k.upper())
        state.scatter(t[-1], s["endpoint"]["supplied_projection"][i], marker="^",
                      facecolor="none", s=150, edgecolor=PURPLE, lw=2,
                      label="Supplied end" if not i else None)
    if len(t) <= 8:
        for ax in (state, value):
            ax.set_xticks(t)
    state.legend()
    value.plot(t, [p["potential"] for p in samples], "o-", color=TEAL)
    return fig
