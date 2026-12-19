"""Generate the inventory from the registered records and the typed B contracts."""
import argparse
import json

from ..pipeline.contracts import catalog
from ..registry import ROOT, read
from ..service import METHODS
from . import VERSION

PATH = ROOT/"interfaces/capabilities.json"
# Direct integration dependencies. Optional links are described in the native contracts.
MODULES = {
    "model": ("A","複合モデル登録票の静的検査",[], "計算・登録は行わない"),
    "pipeline": ("B","型付き連続実行・条件分岐・変換",["model"],"最大24工程。契約にある操作だけを接続"),
    "terrain": ("C","静的地形・距離・勾配・実行可能領域",["pipeline"],"単一断面。評価点と格子点は計15点以内"),
    "evolution": ("D","動的地形・状態遷移・安定性",["terrain","pipeline"],"指定した時間則と標本時点の範囲"),
    "attributes": ("E","多次元属性・主成分・分類・変化",["terrain","evolution"],"数量の完全行。群は意味分類を保証しない"),
    "visualization": ("F","分布・地形・軌道・重ね合わせの可視化",["attributes","terrain","evolution"],"描画位置と構造を区別"),
    "network": ("G","ネットワーク・経路・中心性・集団・層比較",["attributes","visualization"],"16頂点8断面。未確認辺と欠辺は別"),
    "uncertainty": ("H","推定・検定・確率・誤差伝播・感度",["terrain","evolution","attributes","network"],"標本512件まで。独立性などの仮定が必要"),
    "decision": ("I","多目的最適化・整数配分・最大流・最悪時評価",
                 ["terrain","evolution","attributes","visualization","network","uncertainty"],
                 "連続4変数、有限256候補、最大8条件。最適性の証明不足は未判定")
}


def build():
    knowledge, functions = {}, {}
    for path in sorted((ROOT/"knowledge/records").glob("*.json")):
        k = read(path)
        key = k["id"]
        entry = {n:k[n] for n in ("name","conditions","limitations","sources","related")}
        entry.update(record=str(path.relative_to(ROOT)), verification=k["verification"]["record"],
                     status="theory_only", function=None)
        if k["implementation"]:
            name = k["implementation"]["symbol"]
            if METHODS[name][0] != key or k["verification"]["status"] != "verified":
                raise ValueError("registry mismatch "+key)
            fid = "method."+name
            entry.update(status="implemented",function=fid)
            functions[fid] = dict(version=VERSION, status="implemented", title=k["name"],
                knowledge_id=key, dependencies=[], implementation=k["implementation"]["path"],
                conditions=k["conditions"], limitations=k["limitations"],
                input="interfaces/request.schema.json",output="interfaces/response.schema.json",
                verification=entry["verification"])
        knowledge[key] = entry
    if set(functions) != {"method."+k for k in METHODS}:
        raise ValueError("service registry mismatch")
    for name,(stage,title,links,limit) in MODULES.items():
        src = "attributes-job" if name == "attributes" else name
        proof = f"verification/catalog-005-{stage}.json"
        functions[name] = dict(version=VERSION,status="implemented",stage=stage,title=title,
            dependencies=links, verification=proof, conditions=[limit],limitations=read(ROOT/proof)["limitations"],
            input="governance/composite-model.schema.json" if stage=="A" else f"interfaces/{src}.schema.json",
            output=None if stage=="A" else f"interfaces/{name}-result.schema.json",
            implementation="implementations/composite_model.py" if stage=="A" else "implementations/"+name)
    ports = catalog()
    return dict(schema_version=VERSION,knowledge=knowledge,functions=functions,pipeline=ports,
                counts=dict(knowledge=len(knowledge),methods=len(METHODS),modules=len(MODULES),
                            operations=len(ports["methods"])+len(ports["profiles"])))


def encoded():
    return json.dumps(build(),ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        if PATH.read_text(encoding="utf-8") != encoded():
            raise SystemExit("capabilities.json differs from registry")
    else:
        print(encoded(),end="")
