"""Compile numeric layers once. The figure uses no external IO."""
import json

from ..registry import validate_schema
from . import attributes, evolution, overlay, terrain
from .contract import SCHEMAS, prepare
from .style import GROUPS, style

PLOTS = {"overlay": overlay, "evolution": evolution, "terrain": terrain, "attributes": attributes}


def compile_plot(request):
    doc = prepare(request)
    doc["data"] = PLOTS[doc["target"]].series(doc["data"], doc["display"])
    if doc["target"] == "attributes" or doc["data"].get("mode") == "markov":
        doc["display"]["category_colors"] = list(GROUPS)
    json.dumps(doc, allow_nan=False)
    validate_schema(doc, SCHEMAS / "visualization-result.schema.json")
    return doc


def figure(doc):
    """Draw a trusted document produced by compile_plot."""
    with style():
        return PLOTS[doc["target"]].draw(doc)
