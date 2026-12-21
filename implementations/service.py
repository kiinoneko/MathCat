"""Versioned JSON CLI; no network service or automatic model selection."""
import json
import sys
from jsonschema import ValidationError
from .core import cauchy_schwarz, dijkstra, quadratic_potential
from .linear import linear
from .networks import networks
from .calculus import calculus
from .probability import probability
from .optimization import optimization
from .metrics import metrics
from .linear_system import linear_system
from .least_squares import least_squares
from .sample import sample
from .distribution import distribution
from .monte_carlo import monte_carlo
from .centrality import centrality
from .constrained import constrained
from .differential import differential
from .integral import integral
from .initial_value import initial_value
from .dynamics import dynamics
from .game import game
from .information import information
from .markov import markov
from .registry import ROOT, read, validate_record, validate_schema

METHODS = {
    "markov": ("MC-KN-000031", markov, ["履歴が効く場合は状態を拡張する。"]),
    "information": ("MC-KN-000030", information, ["数値の散らばりには分散。"]),
    "game": ("MC-KN-000036", game, ["零和なら行利得の負を列利得にする。"]),
    "dynamics": ("MC-KN-000037", dynamics, ["連立系の軌道は initial_value。"]),
    "initial_value": ("MC-KN-000024", initial_value, ["一次元斉次なら指数関数の厳密解。"]),
    "integral": ("MC-KN-000021", integral, ["原始関数の両端差で照合。"]),
    "differential": ("MC-KN-000023", differential, ["多項式なら calculus。"]),
    "constrained": ("MC-KN-000035", constrained, ["線形目的には optimization の program。"]),
    "centrality": ("MC-KN-000032", centrality, ["到達可能性なら networks。"]),
    "monte_carlo": ("MC-KN-000029", monte_carlo, ["既知の成功確率なら二項分布で直接評価。"]),
    "distribution": ("MC-KN-000028", distribution, ["観測からの推定には sample。"]),
    "sample": ("MC-KN-000027", sample, ["分布仮定を置けない標本比率には誤差上界を検討。"]),
    "least_squares": ("MC-KN-000016", least_squares, ["厳密な整合性には linear_system。"]),
    "linear_system": ("MC-KN-000015", linear_system, ["近似データには特異値による判断。"]),
    "metrics": ("MC-KN-000007", metrics, ["非対称な遷移費用には有向グラフ。"]),
    "optimization": ("MC-KN-000006", optimization, ["大規模線形計画は専用ソルバーを検討。"]),
    "probability": ("MC-KN-000005", probability, ["標本推定には別途推定量を選択。"]),
    "calculus": ("MC-KN-000004", calculus, ["退化点では高次項を解析。"]),
    "networks": ("MC-ALG-000002", networks, ["非負重みの単一始点はdijkstra。"]),
    "linear": ("MC-KN-000002", linear, ["大規模系には数値分解を検討。"]),
    "cauchy_schwarz": ("MC-KN-000001", cauchy_schwarz, ["Hölderの不等式（未実装）"]),
    "dijkstra": ("MC-ALG-000001", dijkstra, ["探索順はnetworksのbfs、負辺ありならbellman_ford"]),
    "quadratic_potential": ("MC-MOD-000001", quadratic_potential, ["一般対称二次目的の評価はoptimizationのquadratic"]),
}


def envelope(request=None):
    request = request if isinstance(request, dict) else {}
    return {
        "schema_version": "0.1.0",
        "request_id": request.get("request_id") if isinstance(request.get("request_id"), str) else None,
        "status": "invalid_input",
        "method": request.get("method") if isinstance(request.get("method"), str) else None,
        "knowledge_ids": [], "result": None, "conditions": [], "code_refs": [],
        "verification_refs": [], "uncertainty": [], "limitations": [],
        "alternatives": [], "errors": [],
    }


def error(response, status, message, *, _checked=None):
    response.update(status=status, result=None, errors=[{"code": status, "message": message}])
    validate_schema(response, ROOT / "interfaces/response.schema.json", _checked=_checked)
    return response


def handle(request, *, _checked=None):
    response = envelope(request)
    try:
        validate_schema(request, ROOT / "interfaces/request.schema.json", _checked=_checked)
    except ValidationError as exc:
        return error(response, "invalid_input", exc.message, _checked=_checked)
    if request["method"] not in METHODS:
        return error(response, "unsupported_method", "手法が実装されていません", _checked=_checked)
    identifier, function, alternatives = METHODS[request["method"]]
    try:
        record = read(ROOT / f"knowledge/records/{identifier}.json")
        if record["verification"]["status"] != "verified":
            raise ValueError("提供停止中の知識")
        validate_record(record, _checked=_checked)
    except (OSError, ValueError, KeyError, ValidationError) as exc:
        return error(response, "verification_failed", str(exc), _checked=_checked)
    try:
        result = function(**request["data"])
        json.dumps(result, allow_nan=False)
    except (TypeError, ValueError, ArithmeticError) as exc:
        return error(response, "invalid_input", str(exc), _checked=_checked)
    precision = record["implementation"]["method"]
    if function in (dijkstra, cauchy_schwarz, quadratic_potential):
        precision = "入力のint/float値を有理数として厳密計算。"
    response.update(
        status="ok", result=result, knowledge_ids=[identifier],
        conditions=record["conditions"],
        code_refs=[record["implementation"]["path"] + ":" + record["implementation"]["symbol"]],
        verification_refs=[record["verification"]["record"]],
        uncertainty=[precision + "十進小数の意図と二進float値の差、測定誤差は補正しない。",
                     "依頼元contextは申告であり、実証的妥当性・因果関係は検証していない。"],
        limitations=record["limitations"], alternatives=alternatives,
    )
    validate_schema(response, ROOT / "interfaces/response.schema.json", _checked=_checked)
    return response


def strict_loads(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("duplicate JSON key")
            result[key] = value
        return result

    def constant(value):
        raise ValueError("non-finite JSON constant: " + value)

    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)


def main():
    try:
        request = strict_loads(sys.stdin.read())
    except (ValueError, RecursionError) as exc:
        response = error(envelope(), "invalid_input", str(exc))
    else:
        response = handle(request)
    print(json.dumps(response, ensure_ascii=False, indent=2, allow_nan=False))
    return 0 if response["status"] == "ok" else 2


if __name__ == "__main__":
    sys.exit(main())
