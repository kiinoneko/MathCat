"""Time-ordered samples and right-continuous phase views on one fixed scale."""
from fractions import Fraction

import numpy as np

from ..evolution.contract import prepare
from ..evolution.flow import affine
from ..exact import column
from ..markov import markov
from ..pipeline.control import operation_limits
from ..terrain.feasible import membership
from ..terrain.space import decode
from .geometry import bounds, evaluate, grid, scales
from .style import GOLD, GROUPS, INK, RED, TEAL, panel, sheet, short
from .terrain import plane, profile


def _chain(record, times):
    request = record["request"]
    rule = request["rule"]
    states = rule["states"]
    if states != record["coordinates"]["states"] or states != record["probability"]["states"]:
        raise ValueError("state order mismatch")
    start = states.index(request["initial"])
    steps = len(times)-1
    operation_limits("markov", dict(transition=rule["transition"], steps=steps))
    pi = [int(i == start) for i in range(len(states))]
    transition = markov(rule["transition"], initial=pi, steps=1)["power"]
    walk = markov(rule["transition"], op="walk", start=start, steps=steps, seed=rule["seed"])
    if transition != record["probability"]["transition"]:
        raise ValueError("transition matrix mismatch")
    p = [list(map(Fraction, row)) for row in transition]
    mass, path = [], []
    for sample, state in zip(record["samples"], walk["trajectory"], strict=True):
        if sample["distribution"] != list(map(str, pi)) or states[state] != sample["state"]:
            raise ValueError("distribution or sample path mismatch")
        mass.append(list(map(float, pi)))
        path.append(state)
        pi = [sum(x*y for x, y in zip(pi, col)) for col in zip(*p)]
    return dict(states=states, transition=[list(map(float, row)) for row in p],
                distribution=mass, sample_indices=path, seed=rule["seed"], color_limits=[0, 1])


def _check(sample, phase, prior):
    z = sample["z"]
    space = phase["space"]
    if (len(z) != len(space["axis_order"]) or sample["phase_start"] != phase["at"] or
            decode(z, space["normalization"]) != sample["raw"] or
            membership(phase["rows"], column(z)) != sample["constraints"]):
        raise ValueError("state or constraint mismatch")
    expected, grad = evaluate(phase["parts"], space["reference"]["z"], z)
    old, before = expected, None
    if prior is not None:
        old = evaluate(prior["parts"], space["reference"]["z"], z)[0]
        before = membership(prior["rows"], column(z))
    if (sample["before_change"] != before or not np.allclose(
            [expected, expected-old, *grad],
            [sample["potential"], sample["terrain_delta"], *sample["gradient"]],
            rtol=1e-10, atol=1e-10)):
        raise ValueError("invalid phase change or field values")


def series(record, options):
    req, samples = record["request"], record["samples"]
    times, phases = prepare(req)
    if [(s["index"], s["time"]) for s in samples] != list(enumerate(times)):
        raise ValueError("time grid mismatch")
    result = dict(mode=req["mode"], times=times, time_unit=req["time"]["unit"])
    if not phases:
        return result | _chain(record, times)
    space = phases[0]["space"]
    keys = ("axis_order", "units", "normalization")
    if (record["coordinates"] != {k: space[k] for k in keys} or
            samples[0]["z"] != phases[0]["initial"]):
        raise ValueError("coordinate or initial state mismatch")
    if len(space["axis_order"]) > 2:
        raise ValueError("phase portraits require one or two coordinates")
    ref = space["reference"]["z"]
    points = [s["z"] for s in samples]+[ref]
    # Include axis-aligned thresholds even if all samples lie on one side.
    for phase in phases:
        for _, _, a, b in phase["rows"]:
            nonzero = [i for i, c in enumerate(a) if c]
            if len(nonzero) == 1:
                i = nonzero[0]
                p = list(ref)
                p[i] = float(b/a[i])
                points.append(p)
    limits = bounds(points)
    layers = []
    for i, phase in enumerate(phases):
        start = phase["at"]
        stop = phases[i+1]["at"] if i+1 < len(phases) else len(times)
        for j in range(start, stop):
            _check(samples[j], phase, phases[i-1] if i and j == start else None)
        layer = grid(phase["parts"], space, phase["rows"], limits, options["grid"])
        layer.update(start=start, end=min(stop, len(times)-1), role="potential", vectors=None)
        if req["mode"] == "continuous":
            a, b = affine(phase)
            coords = np.stack(np.meshgrid(*layer["coordinates"]), axis=-1)
            layer["vectors"] = (coords @ np.asarray(a).T+b).tolist()
        layers.append(layer)
    scales(layers)
    return result | dict(layers=layers, samples=samples, axes=space["axis_order"])


def _draw_chain(doc, s, axis):
    fig = sheet(doc, "Stochastic dynamics",
                f"Row transitions    ·    exact law shown as probabilities    ·    one simulated path, seed {s['seed']}")
    axes = fig.add_gridspec(2, 2, width_ratios=(1.25, 1))
    mass, sample, transition = (fig.add_subplot(k) for k in (axes[0, 0], axes[1, 0], axes[:, 1]))
    labels = [short(k, 12) for k in s["states"]]
    ids = range(len(labels))
    panel(mass, "01    Distribution at each step", axis, "Probability")
    times = s["times"]
    width = .8*(times[1]-times[0])
    bottom = np.zeros(len(times))
    for i, values in enumerate(np.array(s["distribution"]).T):
        mass.bar(times, values, width, bottom=bottom, color=GROUPS[i], label=labels[i])
        bottom += values
    mass.set_ylim(0, 1)
    if len(labels) <= 6:
        mass.legend(ncols=1, loc="center left", bbox_to_anchor=(1, .5))
    else:
        mass.legend(ncols=2, loc="center left", bbox_to_anchor=(1, .5),
                    fontsize=7, handlelength=.9, columnspacing=.6)
    panel(sample, "02    Single realization", axis, "State")
    sample.step(times, s["sample_indices"], where="post", color=INK, lw=1.6)
    sample.scatter(times, s["sample_indices"], color=[GROUPS[i] for i in s["sample_indices"]], zorder=3)
    sample.set_yticks(ids, labels)
    sample.set_ylim(-.4, len(labels)-.6)
    sample.set_xlim(mass.get_xlim())
    panel(transition, "03    Transition matrix", "To", "From")
    transition.grid(False)
    img = transition.imshow(s["transition"], cmap=doc["display"]["palette"], vmin=0, vmax=1)
    transition.set_yticks(ids, labels)
    transition.set_xticks(ids, labels, rotation=40 if len(labels)>5 else 0)
    if len(labels) <= 6:
        for (j, i), v in np.ndenumerate(s["transition"]):
            transition.text(i, j, f"{v:.3g}", color="white" if v<.6 else INK,
                            ha="center", va="center", weight="bold", fontsize=13)
    fig.colorbar(img, ax=transition, orientation="horizontal", pad=.14, label="Probability")
    return fig


def track(ax, layer, samples):
    segment = samples[layer["start"]:layer["end"]+1]
    coords = [s["z"] if len(s["z"]) == 2 else
              [s["z"][0], s["potential"]-(s["terrain_delta"] if j else 0)]
              for j, s in enumerate(segment)]
    ax.plot(*zip(*coords), color="white", lw=4, zorder=7)
    ax.plot(*zip(*coords), "o-", color=INK, markerfacecolor=GOLD, ms=5, lw=1.7, zorder=8)
    ax.scatter(*coords[0], marker="s", color="white", edgecolor=INK, zorder=9, s=55)
    ax.scatter(*coords[-1], marker="*", color=GOLD, edgecolor=INK, zorder=10, s=130)
    for j, p in enumerate(segment):
        status = p["before_change"] if j and p["before_change"] else p["constraints"]
        if not status["feasible"]:
            ax.scatter(*coords[j], marker="x", s=90, color=RED, lw=2, zorder=11)


def draw(doc):
    s, cfg = doc["data"], doc["display"]
    axis = "Time  ["+short(s["time_unit"], 12)+"]"
    if s["mode"] == "markov":
        return _draw_chain(doc, s, axis)
    layers, samples, times = s["layers"], s["samples"], s["times"]
    n = len(layers)
    mode = "Flow vectors" if s["mode"] == "continuous" else "Discrete updates"
    fig = sheet(doc, "Dynamic terrain", mode+"    ·    square to star per phase    ·    chords join samples"
                "    ·    red cross = constraint violation")
    layout = fig.add_gridspec(2, 2 if n <= 2 else 4, hspace=.55, wspace=.42)
    if n == 1:
        panes, state, potential = [layout[:, 0]], layout[0, 1], layout[1, 1]
    else:
        panes = [layout[0, j] for j in range(n)]
        state, potential = layout[1, :layout.ncols//2], layout[1, layout.ncols//2:]
    max_norm = max((np.linalg.norm(g["vectors"], axis=-1).max() for g in layers
                    if g["vectors"] is not None), default=0)
    for i, (g, loc) in enumerate(zip(layers, panes)):
        ax = fig.add_subplot(loc)
        title = f"Phase {i+1}    /    t = {times[g['start']]:g}"
        if len(s["axes"]) == 2:
            img = plane(ax, g, cfg, title, g["vectors"], max_norm)
            ax.set_aspect("auto")
            if n <= 2 or i == n-1:
                fig.colorbar(img, ax=ax, pad=.03, shrink=.86, label="Potential  [1]")
        else:
            profile(ax, g, title)
        track(ax, g, samples)
    state, potential = fig.add_subplot(state), fig.add_subplot(potential)
    panel(state, "State coordinates", axis, "Normalized [1]")
    panel(potential, "Potential at sample times", axis, "Value [1]")
    for i, k in enumerate(s["axes"]):
        state.plot(times, [p["z"][i] for p in samples], "o-", color=GROUPS[i], label=short(k))
    state.legend()
    for g in layers:
        j, k = g["start"], g["end"]
        values = [p["potential"] for p in samples[j:k+1]]
        values[-1] -= samples[k]["terrain_delta"]
        potential.plot(times[j:k+1], values, "o-", color=TEAL)
        if j:
            state.axvline(times[j], color=RED, ls="--")
            p = samples[j]
            potential.plot([times[j]]*2, [p["potential"]-p["terrain_delta"], p["potential"]],
                           "--", color=RED, lw=2)
    return fig
