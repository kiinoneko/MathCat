"""Compile explicit per-segment checks into 005-A sheets and 005-B plans."""
from ..pipeline.contracts import CONTRACTS
from ..pipeline.engine import execute
from ..service import METHODS


def run(request, method, calls):
    spec = CONTRACTS[method]
    steps, methods = {}, {}
    for key, inputs in calls.items():
        steps[key] = dict(uses=key, inputs={k: dict(value=v) for k, v in inputs.items()})
        if method == "markov":
            steps[key]["states"] = request["rule"]["states"]
        methods[key] = dict(knowledge_id=METHODS[method][0], method=method, role=key,
                            conditions=[spec.conditions], quantities=["state"], depends_on={})
    state = dict(meaning="規格化された座標又は確率分布", unit="1", scale="ratio",
                 domain="実ベクトル又は確率単体", basis=dict(kind="defined", reason="動的地形の状態契約"))
    model = dict(schema_version=request["schema_version"], id=request["id"],
                 name="動的地形の区間計算", purpose=request["purpose"],
                 target_set=dict(definition="指定した状態空間", unit_of_analysis="一時点の状態",
                                 inclusion_rule="指定順の全成分が既知"),
                 state_variables=dict(state=state), parameters={}, methods=methods,
                 assumptions=[request["law_basis"]["reason"]], constraints=["区間内で係数を固定"],
                 error_sources=["数値化と離散化"], uncertainty=["初期状態と係数の根拠に依存"],
                 verification=dict(mathematical_checks=["時系列の検算"], empirical_status="not_tested",
                                   empirical_checks=["独立観測との対照が必要"]),
                 limitations=["制約を課した到達可能性は保証しない"])
    trace = execute(dict(schema_version=request["schema_version"], run_id=request["run_id"],
                         data_basis="simulated", model=model, steps=steps))
    if trace["status"] != "ok":
        raise ValueError([s["reason"] for s in trace["steps"].values() if s["status"] != "ok"])
    return {k: s["outputs"] for k, s in trace["steps"].items()}, trace
