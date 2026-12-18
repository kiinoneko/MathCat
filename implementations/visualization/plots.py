"""Compile numeric layers once. The figure uses no external IO."""
import json

from . import overlay, attributes, evolution, terrain
from ..registry import validate_schema
from .contract import SCHEMAS, prepare
from .style import style

PLOTS = {"overlay": overlay, "evolution": evolution, "terrain": terrain, "attributes": attributes}


def compile_plot(request):
    doc = prepare(request)
    doc["data"] = PLOTS[doc["target"]].series(doc["data"], doc["display"])
    json.dumps(doc, allow_nan=False)
    validate_schema(doc, SCHEMAS / 'visualization-result.schema.json')
    return doc


def figure(doc):
    """Draw a trusted document produced by compile_plot."""
    with style():
        return PLOTS[doc["target"]].draw(doc)
