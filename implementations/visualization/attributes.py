"""Raw complete cases, Gaussian kernel estimate and frozen-frame scores."""
from collections import Counter
import math

import numpy as np

from ..attributes.matrix import prepare as matrix_from
from ..attributes.reduction import project
from ..pipeline.history import digest
from .style import GOLD, GROUPS, INK, LINE, TEAL, panel, sheet, short, span


def distribution(values, bins, bandwidth):
    x = np.asarray(values, dtype=float)
    sd = x.std(ddof=1)
    h = bandwidth if bandwidth is not None else float(sd*len(x)**(-.2))
    low, high = x.min(), x.max()
    edges = np.linspace(low, high, bins+1) if high > low else np.array(span(low, high))
    if np.any(np.diff(edges) <= 0):
        raise ValueError("histogram resolution exceeds numeric precision")
    counts, _ = np.histogram(x, edges)
    estimate = None
    if h:
        grid = np.linspace(low-3*h, high+3*h, 161)
        if np.any(np.diff(grid) <= 0) or np.max(np.diff(grid)) > h:
            raise ValueError("bandwidth unresolved on the density grid")
        kernel = np.exp(-.5*((grid[:, None]-x)/h)**2)
        density = kernel.mean(axis=1)/(math.sqrt(2*math.pi)*h)
        estimate = dict(method="gaussian_kde", bandwidth=h, x=grid.tolist(),
                        density=density.tolist(), origin="estimated",
                        rule="specified" if bandwidth is not None else "sample_sd*n^(-1/5)")
    return dict(origin="binned", edges=edges.tolist(), count=counts.tolist(),
                density=(counts/(len(x)*np.diff(edges))).tolist(), kde=estimate)


def _snapshot(snapshot, view, frame, cluster, ids):
    m = matrix_from(snapshot["request"])
    for key in ("raw", "ids", "numeric", "units", "statuses"):
        if snapshot["matrix"][key] != m[key]:
            raise ValueError("attribute matrix mismatch")
    if view["time"] != snapshot["request"]["time"]:
        raise ValueError("attribute time mismatch")
    indexed = {p["id"]: p for p in view["points"]}
    if set(indexed) != set(m["statuses"]) or len(indexed) != len(view["points"]):
        raise ValueError("attribute id mismatch")
    points = []
    fit = snapshot["groups"][cluster]
    for key, status in m["statuses"].items():
        p = indexed[key]
        i = m["ids"].index(key) if key in m["ids"] else None
        raw = m["raw"][i] if i is not None else None
        label = fit["labels"][i] if fit and raw else None
        if (p["status"] != status or p["labels"][cluster] != label or
                (label is not None and (type(label) is not int or not 0 <= label < len(GROUPS)))):
            raise ValueError("attribute status or label mismatch")
        score = p["baseline_scores"]
        if frame and key in ids:
            ordered = [raw[m["numeric"].index(k)] for k in frame["keys"]]
            expected = project([ordered], frame)[1][0]
            if (not score or len(score) != len(expected) or
                    not np.allclose(score, expected, rtol=1e-10, atol=1e-12)):
                raise ValueError("PCA coordinate mismatch")
        elif score is not None:
            raise ValueError("unpaired score")
        points.append(dict(id=key, raw=raw, status=status, group=label, score=score))
    meta = {a["key"]: a for a in snapshot["request"]["attributes"]}
    axes = [dict(key=k, unit=meta[k]["unit"], scale=meta[k]["scale"]) for k in m["numeric"]]
    return dict(time=view["time"], axes=axes, points=points)


def series(result, options):
    a = result["analysis"]
    both = result["kind"] != "single"
    snapshots = [a["baseline"], a["alternative"]] if both else [a]
    base = snapshots[0]
    pca = base["reduction"]
    frame = pca["frame"]
    if frame and (digest(frame) != result["baseline_frame"] or
                  result["baseline_frame"] != pca["frame_sha256"]):
        raise ValueError("PCA basis mismatch")
    if both and a["frozen"]["status"] != "ok":
        raise ValueError("comparison needs compatible baseline scores")
    views = []
    for i, snapshot in enumerate(snapshots):
        ids = a["ids"] if i else base["matrix"]["ids"]
        views.append(_snapshot(snapshot, result["views"][i], frame, options["cluster"], ids))
    points = views[0]["points"]
    first = [p["raw"][0] for p in points if p["raw"]]
    corr = base["relations"]["correlation"]
    n = len(views[0]["axes"])
    if (len(corr) != n or any(len(row) != n for row in corr) or
            any(x is not None and not -1 <= x <= 1 for row in corr for x in row)):
        raise ValueError("invalid correlation matrix")
    return dict(kind=result["kind"], views=views, frame=frame, frame_sha256=result["baseline_frame"],
                projection_unit="1", loss=sum(pca["explained"][2:]) if frame and
                pca["retained"] >= 2 else pca["discarded_fraction"],
                distribution=distribution(first, options["bins"], options.get("bandwidth")),
                correlation=corr, correlation_limits=[-1, 1], scope="baseline")


def _dots(ax, rows, field, marker="o", row=0, legend=False):
    rows = [p for p in rows if p[field]]
    groups = sorted({p["group"] for p in rows}, key=str)
    # In a 1D strip, stack coincident scores inside the category band. Never jitter x.
    multiplicities = Counter(p[field][0] for p in rows if len(p[field]) == 1)
    seen = Counter()
    for group in groups:
        xy = []
        for p in rows:
            if p["group"] != group:
                continue
            v = p[field]
            if len(v) == 1:
                x = v[0]
                n = multiplicities[x]
                offset = (seen[x]-(n-1)/2)*min(.16, .8/n)
                seen[x] += 1
                xy.append((x, row+offset))
            else:
                xy.append(v)
        color = GROUPS[group] if group is not None else INK
        label = ("Group "+str(group) if group is not None else "Ungrouped") if legend else None
        ax.scatter([v[0] for v in xy], [v[1] for v in xy],
                   c=color, s=68, edgecolor="white", linewidth=.9, marker=marker, label=label)
    ax.margins(.13)
    if legend:
        if len(groups) <= 6:
            ax.legend(loc="best", ncols=min(3, len(groups)))
        else:
            ax.legend(loc="best", ncols=4, fontsize=7, columnspacing=.7, handletextpad=.1)


def draw(doc):
    s = doc["data"]
    baseline = s["views"][0]
    rows = baseline["points"]
    states = [v for p in rows for v in p["status"].values()]
    info = (f"Baseline   /   {sum(p['raw'] is not None for p in rows)} complete rows"
            f"     ·     {states.count('missing')} missing cells     ·     {states.count('unknown')} unknown"
            f"     ·     {doc['display']['cluster']} labels are local to each fit")
    fig = sheet(doc, "Attribute distribution", info)
    raw, scores, hist, heat = fig.subplots(2, 2).flat
    names = [short(a["key"], 12) for a in baseline["axes"]]
    labels = [f"{k}  [{short(a['unit'], 12)}]" for k, a in zip(names, baseline["axes"])]
    panel(raw, "01    Input coordinates", labels[0], labels[1] if len(labels)>1 else "")
    _dots(raw, rows, "raw", legend=True)
    if len(labels) == 1:
        raw.set(yticks=[], ylim=(-.5, .5))
    if s["frame"]:
        dim = min(2, len(s["frame"]["axes"]))
        panel(scores, f"02    Fixed PCA     /     {s['loss']:.1%} reference variance omitted",
              "PC1  [1]", "PC2  [1]" if dim == 2 else "")
        for i, view in enumerate(s["views"]):
            _dots(scores, view["points"], "score", "o" if i == 0 else "^", i)
            label = ("Base" if i == 0 else "Alt") if s["kind"] != "time" else (
                f"{view['time']['value']} {view['time']['unit']}")
            if dim == 2:
                scores.scatter([], [], c=INK, marker="o" if i == 0 else "^", label=label)
            else:
                scores.text(-.025, i, label, ha="right", va="center", transform=scores.get_yaxis_transform())
        if dim == 1:
            scores.set(yticks=[], ylim=(-.5, len(s["views"])-.5))
            if any(len(values) != len(set(values)) for values in (
                    [p["score"][0] for p in v["points"] if p["score"]] for v in s["views"])):
                scores.set_xlabel("PC1  [1]     ·     equal scores stacked within each row")
        elif len(s["views"]) > 1:
            scores.legend()
    else:
        panel(scores, "02    PCA unavailable   /   constant attributes")
        scores.set_axis_off()
    d = s["distribution"]
    panel(hist, "03    Binned sample and estimated density", labels[0],
          "Density  [1 / "+short(baseline["axes"][0]["unit"], 10)+"]")
    hist.bar(d["edges"][:-1], d["density"], np.diff(d["edges"]), align="edge",
             color="#a3d6d0", edgecolor=TEAL, label="Histogram")
    if d["kde"]:
        kde = d["kde"]
        hist.plot(kde["x"], kde["density"], color=GOLD, lw=2.3, label=f"KDE   h = {kde['bandwidth']:.3g}")
    hist.legend()
    panel(heat, "04    Pearson correlation    /    grey is undefined")
    z = np.asarray(s["correlation"], dtype=float)
    heat.grid(False)
    heat.set_facecolor(LINE)
    image = heat.imshow(z, vmin=-1, vmax=1, cmap="RdBu_r", aspect="auto")
    heat.set_xticks(range(len(names)), names, rotation=40 if len(names)>5 else 0)
    heat.set_yticks(range(len(names)), names)
    if len(names) <= 6:
        for (j, i), v in np.ndenumerate(z):
            heat.text(i, j, "—" if np.isnan(v) else f"{v:.2f}", ha="center", va="center",
                      weight="bold", color="white" if abs(v)>.65 else INK)
    fig.colorbar(image, ax=heat, pad=.04, ticks=[-1, 0, 1], label="r  [1]")
    return fig
