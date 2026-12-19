"""Shared figure layout. All user labels are plain text."""
from contextlib import contextmanager

import matplotlib as mpl
from matplotlib.figure import Figure
from matplotlib.font_manager import fontManager

INK, SLATE, LINE = "#142f43", "#4c6677", "#dce5e7"
TEAL, GOLD, PURPLE, RED = "#007c78", "#d87019", "#7255a6", "#b23950"
GROUPS = [TEAL, GOLD, PURPLE, "#3267b1", "#af3857", "#66862e", "#98643c", "#008fb9",
          "#d54e1d", "#555c99", "#1b533f", "#ae8729", "#9f5094", "#59677e", "#8a3b1a", INK]


@contextmanager
def style():
    fonts = ["DejaVu Sans"]
    if any(f.name == "Noto Sans CJK JP" for f in fontManager.ttflist):
        fonts.append("Noto Sans CJK JP")
    with mpl.rc_context({"font.family": fonts, "text.usetex": False, "text.parse_math": False,
                         "svg.hashsalt": "mathcat-005-F", "svg.fonttype": "none",
                         "font.size": 10, "text.color": INK, "axes.labelcolor": SLATE,
                         "axes.titlecolor": INK, "axes.edgecolor": LINE, "axes.axisbelow": True,
                         "axes.spines.right": False, "axes.spines.top": False,
                         "grid.color": LINE, "grid.linewidth": .7, "axes.grid": True,
                         "xtick.color": SLATE, "ytick.color": SLATE, "xtick.labelsize": 9,
                         "ytick.labelsize": 9, "legend.frameon": False, "legend.fontsize": 9}):
        yield


def short(value, n=30):
    return value if len(value) <= n else value[:n-1]+"…"


def sheet(doc, section, subtitle):
    fig = Figure(figsize=(13, 8.6), dpi=110, facecolor="#fbfcfa")
    fig.subplots_adjust(left=.082, right=.944, top=.798, bottom=.15, wspace=.32, hspace=.58)
    fig.text(.062, .948, "MATHCAT    /    005-F     +     "+section.upper(),
             weight="bold", fontsize=10, color=TEAL)
    fig.text(.062, .897, short(doc["source"]["title"], 47), weight="bold", fontsize=22)
    fig.text(.062, .861, subtitle, color=SLATE, fontsize=10)
    fig.text(.062, .049, "Source   /   "+short(doc["source"]["locator"], 85),
             color=SLATE, fontsize=8.5)
    fig.text(.94, .049, "Model output   ·   No causal or predictive validation    /    "+
             doc["data_sha256"][:10], ha="right", color=SLATE, fontsize=8.5)
    return fig


def panel(ax, title, x="", y=""):
    ax.set_title(title, loc="left", fontsize=12, pad=11, weight="bold")
    ax.set_xlabel(x)
    ax.set_ylabel(y)


def span(lo, hi):
    pad = (hi-lo)*.12 if hi > lo else max(abs(lo)*.1, 1.)
    return [float(lo-pad), float(hi+pad)]
