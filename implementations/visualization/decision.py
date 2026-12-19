"""Objective coordinates and explicit constraint diagnostics for small fronts."""
from fractions import Fraction
from io import BytesIO

from matplotlib.colors import ListedColormap
from matplotlib.figure import Figure

from ..pipeline.history import digest
from .style import GOLD, INK, PURPLE, RED, SLATE, TEAL, panel, short, style


def png(result):
    r = result["solution"]
    m = result["request"].get("model",{})
    rows = r.get("candidates",[])
    if not 1 <= len(rows) <= 32 or len(m["objectives"]) != 2:
        raise ValueError("PNG requires two objectives and 1 to 32 evaluated points")
    coords = {x["id"]:[float(Fraction(v)) for v in x["values"]] for x in rows}
    axes = []
    for o in m["objectives"]:
        unit = o["unit"]
        suffix = " ["+unit+"]" if unit.isascii() and unit.isprintable() and len(unit) <= 12 else ""
        axes.append(short(o["id"],24)+suffix+"  /  "+o["sense"])
    with style():
        fig = Figure(figsize=(12, max(6,3.8+.21*len(rows))),dpi=110,facecolor="#fbfcfa")
        fig.subplots_adjust(left=.085,right=.96,top=.75,bottom=.26,wspace=.44)
        fig.text(.065,.925,"MATHCAT    /    005-I     +     005-F",weight="bold",color=TEAL)
        fig.text(.065,.852,"Decision space    /    baseline",weight="bold",fontsize=20,color=INK)
        ax, grid = fig.subplots(1,2)
        panel(ax,"Objective values",*axes)
        if r["frontier_kind"] == "piecewise_linear" and r["frontier"]:
            ax.plot(*zip(*(coords[k] for k in r["frontier"])),color=TEAL,lw=1.5)
        seen = set()
        for i,x in enumerate(rows):
            k = x["id"]
            color, marker, label = (RED,"x","Infeasible") if not x["feasible"] else (
                (TEAL,"o","Frontier") if k in r["frontier"] else (SLATE,".","Other feasible"))
            ax.scatter(*coords[k],color=color,marker=marker,s=70,label=None if label in seen else label)
            seen.add(label)
            if k in r["selected"]:
                ax.scatter(*coords[k],facecolors="none",edgecolors=PURPLE,s=210,lw=1.7,
                           label=None if "Selected" in seen else "Selected")
                seen.add("Selected")
            if len(rows) <= 12:
                ax.annotate(str(i+1),coords[k],xytext=(7,5),textcoords="offset points",fontsize=8)
        ax.margins(.15)
        ax.legend(loc="upper center",bbox_to_anchor=(.5,-.18),ncol=2)
        panel(grid,"Constraint checks    /    slack")
        names = [c["id"] for c in m["constraints"]]
        def cell(row, keys):
            if keys.intersection(row["violations"]):
                return 2
            return int(bool(keys.intersection(row["tight"])))
        colors = [[cell(x,{k}) for k in names]+[cell(x,set(x["slack"])-set(names))] for x in rows]
        if not any(set(x["slack"])-set(names) for x in rows):
            colors = [r[:-1] for r in colors]
            labels = [short(k,12) for k in names]
        else:
            labels = [short(k,12) for k in names]+["Box"]
        grid.grid(False)
        if not labels:
            grid.set_axis_off()
            grid.text(.5,.5,"No constraints",ha="center")
        else:
            grid.imshow(colors,aspect="auto",interpolation="nearest",vmin=0,vmax=2,
                    cmap=ListedColormap(["#d4ebe8",GOLD,RED]))
            for i in range(1,len(rows)):
                grid.axhline(i-.5,color="white",lw=1)
            for j in range(1,len(labels)):
                grid.axvline(j-.5,color="white",lw=1)
            if len(labels) <= 6:
                for i,x in enumerate(rows):
                    for j,key in enumerate(names):
                        v = x["slack"][key]
                        if len(v) <= 8:
                            grid.text(j,i,v,ha="center",va="center",fontsize=9,
                                      color="white" if colors[i][j] else INK)
        grid.set_xticks(range(len(labels)),labels,rotation=35,ha="right")
        grid.set_yticks(range(len(rows)),[f"{i+1}   {short(x['id'],12)}" for i,x in enumerate(rows)],fontsize=8)
        fig.text(.56,.086,"Pale green   within     /     Orange   tight     /     Red   violated",color=SLATE)
        fig.text(.065,.036,"Input    "+result["request_sha256"][:16]+"     /     Model results only",color=SLATE)
        buf = BytesIO()
        fig.savefig(buf,format="png",metadata={"ResultSHA256":digest(result),"Software":"MathCat 005-I"})
        fig.clear()
        return buf.getvalue()
