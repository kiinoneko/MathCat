"""Find mathematical methods by intent, with explicit evidence and reverse links."""
import argparse
import json
from graphlib import TopologicalSorter
from .registry import ROOT, read, validate_schema

INVERSE = {"prerequisites": "required_by", "derived_from": "derivations",
           "generalizes": "generalizations", "specializes": "specializations"}


def load_index(root=ROOT):
    def files(directory):
        return {p.stem: read(p) for p in sorted((root / "knowledge" / directory).glob("*.json"))}
    return files("records"), files("connections")


def check_connections(root=ROOT):
    from .service import METHODS
    records, guides = load_index(root)
    if guides.keys() != records.keys():
        raise ValueError("missing or orphan connection file")
    registered = {entry[0]: (key, entry[1]) for key, entry in METHODS.items()}
    problems = read(root / "knowledge/problems.json")
    graph, hierarchy = TopologicalSorter(), TopologicalSorter()
    for key, guide in guides.items():
        validate_schema(guide, root / "governance/connection.schema.json")
        rec = records[key]
        if key != guide["id"] or set(guide["source_locators"]) != set(rec["sources"]):
            raise ValueError(f"{key}: inconsistent ID or source locator")
        if guide["problems"].keys() - problems.keys():
            raise ValueError(f"{key}: unknown problem")
        for edge in INVERSE:
            for target in guide[edge]:
                if target == key or target not in records:
                    raise ValueError(f"{key}: invalid relation {target}")
                if active(rec) and not active(records[target]):
                    raise ValueError(f"{key}: withdrawn reference {target}")
        graph.add(key, *guide["prerequisites"], *guide["derived_from"])
        hierarchy.add(key, *guide["generalizes"])
        for broader in guide["specializes"]:
            hierarchy.add(broader, key)
        impl = rec["implementation"]
        if (impl is not None) != (key in registered):
            raise ValueError(f"{key}: service/knowledge mismatch")
        if impl is not None:
            method, function = registered[key]
            if (impl["symbol"] != method or function.__name__ != method or
                    impl["path"] != function.__module__.replace(".", "/") + ".py"):
                raise ValueError(f"{key}: service binding mismatch")
    if registered.keys() - records.keys() or len(registered) != len(METHODS):
        raise ValueError("invalid service inventory")
    graph.prepare()
    hierarchy.prepare()


def active(rec):
    return rec["verification"]["status"] == "verified"


def explore(problem=None, *, identifier=None, field=None, implemented=False, root=ROOT):
    """Read verified records only. Reverse edges do not need duplicate registration."""
    records, guides = load_index(root)
    labels = read(root / "knowledge/problems.json")
    if problem is not None:
        problem = {v: k for k, v in labels.items()}.get(problem, problem)
        if problem not in labels:
            raise ValueError("unknown problem")
    rows = []
    for key, guide in guides.items():
        rec = records[key]
        if not active(rec) or (identifier and key != identifier) or (field and guide["field"] != field):
            continue
        if problem and problem not in guide["problems"]:
            continue
        impl = rec["implementation"]
        if implemented and not impl:
            continue
        inverse = {reverse: {i: item[edge][key] for i, item in guides.items()
                             if key in item[edge] and active(records[i])}
                   for edge, reverse in INVERSE.items()}
        rows.append({**guide, **inverse, "name": rec["name"], "classification": rec["classification"],
                     "conditions": rec["conditions"], "limitations": rec["limitations"],
                     "method": impl["symbol"] if impl else None, "proof": rec["proof"]["path"],
                     "related": [i for i in rec["related"] if active(records[i])]})
    return rows


def main():
    from .registry import validate_repository
    parser = argparse.ArgumentParser(description="問題の性質から数学の候補を探す")
    parser.add_argument("problem", nargs="?", help="目的のキーまたは日本語名")
    parser.add_argument("--id", dest="identifier")
    parser.add_argument("--field")
    parser.add_argument("--implemented", action="store_true")
    parser.add_argument("--list", action="store_true", help="目的の一覧を表示")
    args = vars(parser.parse_args())
    if args.pop("list"):
        result = read(ROOT / "knowledge/problems.json")
    else:
        validate_repository()
        try:
            result = explore(**args)
        except ValueError:
            parser.error("未登録の目的です。--list で選択肢を確認してください。")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
