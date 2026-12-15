"""Typed views of existing operations. Shapes use local symbols per invocation."""
from dataclasses import asdict, dataclass, replace
from fractions import Fraction
from math import isfinite
import re

from ..registry import ROOT, read
from ..service import METHODS

VERSION = "0.1.0"
UNITS = {"1": "dimensionless", "bit": "information", "m": "length", "cm": "length",
         "s": "time", "ms": "time"}
TOLERANCE = 1e-12


@dataclass(frozen=True)
class Port:
    dtype: str = "real"
    shape: tuple = ()
    domain: str = "number"
    unit: str = "1"
    scale: str = "ratio"
    states: tuple = ()

    def describe(self):
        return {**asdict(self), "shape": list(self.shape), "states": list(self.states),
                "dimension": UNITS[self.unit]}


@dataclass(frozen=True)
class Contract:
    inputs: dict
    outputs: dict
    conditions: str
    fixed: dict
    precision: str = "rational"


R, Q, I = Port(), Port("rational"), Port("integer", domain="count")
V, W = Port(shape=("n",)), Port("rational", ("n",))
A, S = Port(shape=("m", "n")), Port(shape=("n", "n"))
U = Port(domain="probability")
BIT = Port(domain="entropy", unit="bit")
FLAG = Port("boolean", domain="flag", scale="nominal")
GRAPH = Port("graph", domain="adjacency", scale="nominal")
STEP = Port("integer", domain="steps")
POS = Port(domain="positive")
WEIGHTS = Port(shape=("n",), domain="positive")

# Only the named outputs cross the boundary. Fixed arguments cannot come from a plan.
CONTRACTS = {
    "markov": Contract(
        {"transition": Port(shape=("k", "k"), domain="transition"),
         "initial": Port(shape=("k",), domain="distribution"), "steps": STEP},
        {"distribution": Port("rational", ("k",), "distribution"),
         "power": Port("rational", ("k", "k"), "transition")},
        "有限時間一様、行確率行列と初期分布は同じ状態順。", {}, "normalized rational"),
    "information": Contract(
        {"joint": Port(shape=("k", 1), domain="distribution")},
        {"joint": BIT, "x": BIT, "y": BIT},
        "有限離散分布を一列で指定。底2、零質量は寄与なし。", {}, "float64"),
    "monte_carlo": Contract(
        {"p": U, "n": Port("integer", domain="trials"),
         "seed": Port("integer", domain="seed", scale="nominal"), "epsilon": POS},
        {"hits": I, "estimate": U, "standard_error": R, "bound": U},
        "独立ベルヌーイ、正の許容幅と明示した乱数種。", {}, "PCG64 float64"),
    "distribution": Contract({"x": I, "n": I, "p": U}, {"mass": U, "cdf": U},
                             "同一成功確率の独立試行。非負整数で評価。", {"model": "binomial"}, "float64"),
    "probability": Contract({"prior": U, "likelihood": U, "false_positive": U},
                            {"posterior": replace(U, dtype="rational"), "evidence": replace(U, dtype="rational")},
                            "二値仮説。観測確率が正。", {"op": "bayes"}),
    "sample": Contract({"x": V}, {"mean": Q, "n": I},
                       "標本数2以上。同じ単位の標本平均。独立性の認定はしない。", {}),
    "linear": Contract({"x": V, "y": V}, {"sum": W, "difference": W},
                       "同じ座標系、単位、長さ。", {"op": "vectors"}),
    "metrics": Contract({"x": V, "y": V}, {"distance": Q},
                        "同じ単位と長さ。重みなしマンハッタン距離。", {"op": "manhattan"}),
    "cauchy_schwarz": Contract({"x": V, "y": V}, {"lhs": Q, "rhs": Q, "gap": Q},
                              "有限次元の実ベクトル。成分順をそろえる。", {}),
    "linear_system": Contract({"a": A, "b": Port(shape=("m",))}, {"rank": I, "nullity": I},
                              "行数と右辺の長さが一致。入力値に対する厳密階数。", {}),
    "least_squares": Contract({"a": A, "b": Port(shape=("m",))},
                              {"solution": V, "projection": Port(shape=("m",)), "rank": I, "residual": R},
                              "薄いSVDの閾値で数値階数を決定。", {}, "float64"),
    "optimization": Contract({"q": S, "c": V, "x": V}, {"value": Q, "gradient": W, "convex": FLAG},
                             "対称行列の二次式を指定点で評価。", {"op": "quadratic"}),
    "constrained": Contract({"q": S, "c": V, "a": A, "b": Port(shape=("m",))},
                            {"minimum": Q, "point": W}, "正定値対称な二次項、行独立な等式制約。", {}),
    "quadratic_potential": Contract({"x": V, "center": V, "weights": WEIGHTS},
                                    {"potential": Q, "gradient": W, "minimizer": W},
                                    "規格化済み座標と正の重み。", {}),
    "calculus": Contract({"nodes": V, "values": V, "target": R}, {"value": Q},
                         "互いに異なる節点での一変数補間。外挿精度は保証しない。", {"op": "interpolate"}),
    "integral": Contract({"a": R, "b": R, "steps": STEP}, {"estimate": R, "error": R},
                         "正弦の台形則。ラジアン、−100≤a<b≤100、1段以上。", {"function": "sin"}, "float64"),
    "differential": Contract({"center": R, "target": R, "order": I, "h": POS},
                             {"derivative": R, "difference": R}, "正弦の中心差分。角度はラジアン、次数16以下。",
                             {"op": "local", "function": "sin"}, "float64"),
    "initial_value": Contract({"a": S, "b": V, "initial": V, "h": POS, "steps": STEP},
                              {"states": Port(shape=("t", "n")), "times": Port(shape=("t",))},
                              "定係数アフィン系、時刻0からの固定刻み。硬い系に注意。", {"scheme": "rk4"}, "float64"),
    "dynamics": Contract({"rate": R, "offset": R, "initial": R, "steps": STEP},
                         {"states": Port("rational", ("t",))}, "一次元離散アフィン反復。", {"mode": "discrete"}),
    "networks": Contract({"graph": GRAPH}, {"weak": FLAG, "strong": FLAG},
                         "全頂点を列挙した有向グラフの連結性。", {"op": "connected"}),
    "centrality": Contract({"graph": GRAPH}, {"density": replace(Q, domain="density")},
                           "単純無向、2頂点以上。辺重みは使わない。", {}),
    "dijkstra": Contract({"graph": GRAPH, "source": Port("label", domain="vertex", scale="nominal")},
                         {"distances": Port("distances", domain="distances")},
                         "非負辺。未到達点の距離は null のまま保持。", {}),
    "game": Contract({"row": A, "column": A},
                     {"pure_nash": Port("integer", ("pairs", 2), "index", scale="nominal")},
                     "同形の二利得表、各自最大化。純粋均衡の添字対は空も可。", {}),
}


def ports(method, unit="1", states=()):
    if method not in CONTRACTS:
        raise ValueError("unsupported method")
    if unit not in UNITS or (unit != "1" and
                             (method not in {"sample", "linear", "metrics"} or unit == "bit")):
        raise ValueError("unsupported unit")
    if method in {"markov", "information"}:
        if not 1 <= len(states) <= 16 or len(set(states)) != len(states) or any(
                not isinstance(s, str) or not s.strip() for s in states):
            raise ValueError("ordered distinct state labels required")
    elif states:
        raise ValueError("unexpected state labels")

    def bind(port):
        if "k" in port.shape:
            return replace(port, states=tuple(states))
        return replace(port, unit=unit) if port.domain == "number" else port

    def bound(mapping):
        return {key: bind(port) for key, port in mapping.items()}

    spec = CONTRACTS[method]
    return bound(spec.inputs), bound(spec.outputs)


def compatible(source, target):
    for field in ("dtype", "unit", "scale", "domain", "states"):
        if getattr(source, field) != getattr(target, field):
            raise ValueError(f"incompatible {field}")
    if len(source.shape) != len(target.shape):
        raise ValueError("incompatible rank")
    for a, b in zip(source.shape, target.shape):
        if isinstance(a, int) and isinstance(b, int) and a != b:
            raise ValueError("incompatible shape")


def number(value, dtype):
    if dtype == "rational":
        if not isinstance(value, str) or not re.fullmatch(r"-?[0-9]{1,2048}(/[1-9][0-9]{0,2047})?", value):
            raise ValueError("expected rational text")
        return Fraction(value)
    if dtype == "integer" and type(value) is not int:
        raise ValueError("integer required")
    if dtype not in {"integer", "real"} or type(value) not in (int, float) or not isfinite(value):
        raise ValueError("finite number required")
    return value


def check(port, value, sizes):
    """Check a port and bind shared dimensions inside this step."""
    kind = port.dtype
    if kind == "boolean":
        if type(value) is not bool:
            raise ValueError("boolean required")
        return
    if kind == "label":
        if not isinstance(value, str) or not value.strip():
            raise ValueError("vertex label required")
        return
    if kind in {"graph", "distances"}:
        if not isinstance(value, dict) or not 1 <= len(value) <= 16:
            raise ValueError("invalid vertex map")
        for label, row in value.items():
            if not isinstance(label, str) or not label.strip():
                raise ValueError("invalid vertex")
            if kind == "graph":
                if not isinstance(row, dict) or row.keys() - value.keys():
                    raise ValueError("invalid adjacency")
                for weight in row.values():
                    number(weight, "real")
            elif row is not None:
                number(row, "rational")
        return

    def unpack(data, shape):
        if not shape:
            return [number(data, kind)]
        if not isinstance(data, list):
            raise ValueError("array required")
        axis = shape[0]
        expected = axis if isinstance(axis, int) else sizes.setdefault(axis, len(data))
        if len(data) != expected or (axis == "k" and expected != len(port.states)):
            raise ValueError("dimension mismatch")
        if not data and axis != "pairs":
            raise ValueError("empty dimension")
        return [x for part in data for x in unpack(part, shape[1:])]

    flat = unpack(value, port.shape)
    if port.domain in {"probability", "distribution", "transition", "density"}:
        if any(not 0 <= x <= 1 for x in flat):
            raise ValueError("probability outside [0,1]")
        if port.domain in {"distribution", "transition"}:
            width = len(port.states)
            tol = 0 if kind == "rational" else TOLERANCE
            for i in range(0, len(flat), width):
                if abs(sum(map(Fraction, flat[i:i+width])) - 1) > tol:
                    raise ValueError("probability mass must sum to one")
    if port.domain == "positive" and any(x <= 0 for x in flat):
        raise ValueError("positive value required")
    if port.domain in {"steps", "count", "index", "seed", "trials"} and any(x < 0 for x in flat):
        raise ValueError("nonnegative integer required")


def catalog():
    from .variants import descriptions
    result = {}
    for name, spec in CONTRACTS.items():
        key = METHODS[name][0]
        record = read(ROOT / f"knowledge/records/{key}.json")
        result[name] = {
            "knowledge_id": key, "verification": record["verification"]["record"],
            "conditions": spec.conditions, "limitations": record["limitations"],
            "fixed": spec.fixed, "precision": spec.precision,
            "inputs": {k: v.describe() for k, v in spec.inputs.items()},
            "outputs": {k: v.describe() for k, v in spec.outputs.items()},
        }
    return {
        "schema_version": VERSION, "methods": result, "profiles": descriptions(),
        "unit_dimensions": UNITS,
        "configurable_units": {k: ["1", "m", "cm", "s", "ms"] for k in ("linear", "metrics", "sample")},
        "ordered_states": ["markov", "information"],
        "mass_atol": {"real": TOLERANCE, "rational": 0},
        "transfer": {"tolerance": "explicit absolute per stage", "implicit": False,
                     "allowed": read(ROOT / "interfaces/pipeline.schema.json")["$defs"]["input"]
                     ["oneOf"][1]["properties"]["convert"]["items"]["enum"]},
    }
