"""Network views. Layout never feeds graph analysis."""
from io import BytesIO
import json
from math import cos, sin, tau

from matplotlib.figure import Figure
from matplotlib.patches import Patch

from ..pipeline.history import digest
from ..registry import ROOT, validate_schema
from ..visualization.export import _csv
from ..visualization.style import GROUPS, INK, LINE, SLATE, TEAL, style
from .bridge import run, visualize
from .contract import parse


def draw(frame):
    data, s = frame["input"], frame["structure"]
    ids, groups = s["ids"], frame["groups"]["membership"]
    n = len(ids)
    pos = {u: (sin(tau*i/n), cos(tau*i/n)) for i, u in enumerate(ids)}
    fig = Figure(figsize=(12, 6.8), facecolor="#fbfcfa", dpi=110)
    fig.text(.055, .93, "MATHCAT    /    005-G     +     "+data["layer"], color=TEAL, weight="bold")
    mode = "Directed" if data["directed"] else "Undirected"
    fig.text(.054, .86, f"{mode} links at t = {data['time']}", weight="bold", fontsize=21)
    fig.text(.055, .81, f"{n} vertices    /    {s['edge_count']} confirmed edges    /    "
             f"{s['unknown_pairs']} unknown pairs    /    {len(set(groups.values()))} groups", color=SLATE)
    ax = fig.add_axes([.04,.13,.43,.62], aspect="equal", xlim=(-1.32,1.32), ylim=(-1.32,1.32))
    ax.axis("off")
    labels = [u if max(map(len, ids)) <= 8 else str(i+1) for i, u in enumerate(ids)]
    for e in data["edges"]:
        if e["status"] != "present":
            continue
        u, v = e["u"], e["v"]
        directed = data["directed"]
        bend = .10 if directed and s["adjacency"][ids.index(v)][ids.index(u)] == "present" else 0
        ax.annotate("", xy=pos[v], xytext=pos[u], arrowprops=dict(
            arrowstyle="-|>" if directed else "-", color=SLATE, lw=1.6,
            shrinkA=11, shrinkB=11, connectionstyle=f"arc3,rad={bend}"), zorder=1)
    for u, label in zip(ids, labels):
        x, y = pos[u]
        ax.scatter(x, y, s=390, color=GROUPS[groups[u]], edgecolor="white", linewidth=1.5, zorder=2)
        ax.text(x*1.18, y*1.18, label, ha="center", va="center", weight="bold", fontsize=9)
    matrix = fig.add_axes([.535,.16,.40,.56])
    palette = {"excluded": LINE, "absent": "#ffffff", "unknown": "#f6ca78", "present": TEAL}
    from matplotlib.colors import to_rgb
    matrix.imshow([[to_rgb(palette[x]) for x in row] for row in s["adjacency"]], interpolation="nearest")
    matrix.grid(False)
    matrix.set_xticks(range(n), labels, rotation=90 if n > 8 or max(map(len, labels)) > 3 else 0)
    matrix.set_yticks(range(n), labels)
    matrix.set_xticks([i-.5 for i in range(n+1)], minor=True)
    matrix.set_yticks([i-.5 for i in range(n+1)], minor=True)
    matrix.grid(True, which="minor")
    matrix.tick_params(which="both", length=0, labelsize=8)
    matrix.set_title("Adjacency   /   row to column", pad=10, weight="bold")
    fig.legend(handles=[Patch(facecolor=c, edgecolor=LINE, label=k) for k,c in palette.items()],
               loc="lower center", bbox_to_anchor=(.735,.02), ncol=4, fontsize=9)
    fig.text(.055, .07, "Color = group     /     ID order on circle     /     No metric distance", color=INK)
    key = "1-based ID index" if labels != ids else "Vertex IDs"
    fig.text(.055, .032, key+"    /    Frame SHA-256   "+digest(frame)[:16], color=SLATE, fontsize=9)
    return fig


def encode(report, fmt="json", view="network", frame=0):
    if frame and (view != "network" or fmt != "png"):
        raise ValueError("frame selection is only for network PNG")
    if view != "network":
        return visualize(report, view, [fmt])[fmt]
    if fmt == "csv":
        return _csv(report)
    if fmt == "json":
        return (json.dumps(report, ensure_ascii=False, sort_keys=True, allow_nan=False,
                           separators=(",", ":"))+"\n").encode()
    if fmt != "png" or not 0 <= frame < len(report["frames"]):
        raise ValueError("invalid network format or frame")
    item = report["frames"][frame]
    with style():
        fig = draw(item)
        try:
            buf = BytesIO()
            fig.savefig(buf, format="png", metadata={"FrameSHA256": digest(item),
                        "JobSHA256": report["job_sha256"], "Software": "MathCat 005-G"})
            return buf.getvalue()
        finally:
            fig.clear()


def render(raw, fmt="json", view="network", frame=0):
    report = run(parse(raw))
    validate_schema(report, ROOT / "interfaces/network-result.schema.json")
    return encode(report, fmt, view, frame)
