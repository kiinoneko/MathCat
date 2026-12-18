"""Dynamic terrain JSON output with the complete replay input and pipeline traces."""
from copy import deepcopy
import json

from ..pipeline.history import digest
from ..registry import ROOT, validate_schema
from ..service import METHODS
from .contract import prepare
from .discrete import chain
from .stability import diagnose
from .trajectory import trajectory


def simulate(request):
    times, phases = prepare(request)
    request = deepcopy(request)
    if request["mode"] == "markov":
        samples, probability, trace = chain(request, times)
        segments = [dict(start=0, end=len(times)-1, pipeline=trace, diagnostic=None)]
        coordinates = dict(states=probability["states"])
        methods = ["markov"]
        uncertainty = "指示変数の標準偏差。遷移行列は固定し、推定誤差は未評価。"
    else:
        probability = None
        samples, segments = trajectory(request, times, phases)
        for segment, phase in zip(segments, phases, strict=True):
            segment["diagnostic"] = diagnose(request, phase, segment["end"]-segment["start"])
        coordinates = {key: phases[0]["space"][key] for key in ("axis_order", "units", "normalization")}
        methods = ["optimization", "linear"]
        if request["mode"] == "continuous":
            methods.extend(["initial_value", "linear_system"])
        else:
            methods.append("dynamics")
        uncertainty = "区間感度は固定した係数に依存。観測誤差の分布と累積誤差上界は未評価。"
    for segment in segments:
        validate_schema(segment["pipeline"], ROOT / "interfaces/pipeline-result.schema.json")
    result = dict(schema_version=request["schema_version"], request=request, request_sha256=digest(request),
                  execution="ok", empirical_status="not_tested", uncertainty=uncertainty,
                  knowledge={k: METHODS[k][0] for k in methods}, coordinates=coordinates,
                  samples=samples, probability=probability, segments=segments)
    json.dumps(result, allow_nan=False)
    validate_schema(result, ROOT / "interfaces/evolution-result.schema.json")
    return result
