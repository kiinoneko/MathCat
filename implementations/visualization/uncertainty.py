"""F display adapter for H: interval types and error budgets stay distinct."""
from io import BytesIO

from matplotlib.figure import Figure

from ..pipeline.history import digest
from .style import TEAL, GOLD, SLATE, PURPLE, INK, style, short


def intervals(r):
    items = []
    est = r.get("estimate", {})
    if est.get("confidence_interval"):
        ci = est["confidence_interval"]
        items.append(("Confidence", ci, est["point"], TEAL))
    if "posterior" in r:
        post = r["posterior"]
        items.append(("Credible", post["credible_interval"], post["mean"], PURPLE))
    if "bootstrap" in r:
        items.append(("Bootstrap", r["bootstrap"], est["point"], GOLD))
    return items


def png(r):
    items = intervals(r)
    prop = r.get("propagation")
    if not items and not prop:
        raise ValueError("interval or propagation result required")
    with style():
        fig = Figure(figsize=(11, 6.6 if items and prop else 4.5), dpi=110, facecolor="#fbfcfa")
        fig.text(.05,.92,"MATHCAT    /    005-H     +     UNCERTAINTY",color=TEAL,weight="bold")
        fig.text(.05,.04,"Request SHA-256    "+r["request_sha256"][:22]+
                 "      /      Conditional on supplied assumptions",color=SLATE,fontsize=9)
        axes = iter(fig.subplots(int(bool(items))+int(bool(prop)),1,squeeze=False).ravel())
        fig.subplots_adjust(left=.24,right=.94,bottom=.20,top=.78,hspace=1.15)
        if items:
            ax = next(axes)
            ax.set_title("Recorded values    /    n = "+str(r["estimate"]["n"]),loc="left",weight="bold")
            for i, (name, data, point, color) in enumerate(items):
                low, high = data["bounds"]
                ax.plot([low, high], [i, i], color=color, lw=3, marker="|", ms=12)
                ax.scatter(point, i, color=color, edgecolor="white", s=100,zorder=4)
            ax.set_yticks(range(len(items)), [f"{name}   {v['level']:.5g}" for name,v,_,_ in items])
            ax.set_ylim(len(items)-.5, -.5)
            unit = short(r["evidence"]["unit"], 20)
            ax.set_xlabel("Estimate and interval  ["+(unit if unit.isascii() and unit.isprintable() else "input unit")+"]")
        if prop:
            ax = next(axes)
            b = prop["baseline"]
            sd = b["output_sd"]
            label = "unknown total" if sd is None else f"output SD = {sd:.5g}"
            ax.set_title("Baseline error budget    /    "+label,loc="left",weight="bold")
            # A JSON round trip may sort keys. Always draw the same category order.
            order = ("observation", "sampling", "parameter", "interaction", "model")
            vals = {key: b["known_contributions"][key] for key in order}
            bars = ax.barh(list(vals), [v if v is not None else 0 for v in vals.values()],color=TEAL)
            ax.margins(x=.2)
            ax.bar_label(bars, labels=["" if v is None else f"{v:.4g}" for v in vals.values()],
                         padding=4, color=INK, fontsize=9)
            for key, value in vals.items():
                if value is None or any(p[1] == key for p in b["unresolved"]):
                    ax.text(.66,key,"incomplete",ha="right",va="center",color=INK,
                            transform=ax.get_yaxis_transform(),bbox=dict(color="white"))
            unit = short(prop["output_unit"], 20)
            ax.set_xlabel("Known variance  ["+(unit if unit.isascii() and unit.isprintable() else "output unit")+"]²")
        buf = BytesIO()
        fig.savefig(buf, format="png",metadata={"ResultSHA256":digest(r),"Software":"MathCat 005-H"})
        fig.clear()
        return buf.getvalue()
