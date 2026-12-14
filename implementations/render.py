"""Deterministic Markdown view of the authoritative knowledge JSON."""
import argparse
import json
from .registry import ROOT, read

LABELS = {
    "id": "識別番号", "kind": "種別", "classification": "数学的分類",
    "definition": "定義", "formulas": "数式", "conditions": "成立条件",
    "assumptions": "仮定", "proof": "証明・導出", "scope": "適用範囲",
    "limitations": "適用限界", "counterexamples": "反例", "examples": "計算例",
    "implementation": "実装方法", "related": "関連知識", "applications": "応用可能性",
    "sources": "原典・出典", "verification": "検証状態", "history": "更新履歴",
}


def render(record):
    lines = [f"# {record['id']} — {record['name']}", "", "<!-- Generated from records JSON; do not edit directly. -->", ""]
    for key, label in LABELS.items():
        lines.extend([f"## {label}", ""])
        value = record[key]
        if key == "implementation" and value is None:
            lines.append("文献・証明のみ。計算サービスには未実装。")
        elif key == "proof" and record["implementation"] is None:
            lines.append(f"[証明と導出](../{value['path']})")
        elif key == "examples" and record["implementation"] is None:
            for case in value:
                lines.extend([f"**{case['description']}**", "", case["input"], "", case["expected"]])
        elif key == "formulas":
            lines.extend("$$\n" + formula + "\n$$\n" for formula in value)
        elif isinstance(value, str):
            lines.append(value)
        elif isinstance(value, list) and all(isinstance(v, str) for v in value):
            lines.extend("- " + item for item in value)
            if not value:
                lines.append("該当項目なし。")
        else:
            lines.extend(["```json", json.dumps(value, ensure_ascii=False, indent=2), "```"])
        lines.append("")
    if record["implementation"] is None:
        lines.extend([f"[関連と出典の詳細](connections/{record['id']}.json) · "
                      f"[検証記録](../{record['verification']['record']})", ""])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for path in sorted((ROOT / "knowledge/records").glob("*.json")):
        target = ROOT / f"knowledge/{path.stem}.md"
        expected = render(read(path))
        if args.check:
            if not target.is_file() or target.read_text(encoding="utf-8") != expected:
                raise SystemExit(f"stale view: {target.name}")
        else:
            target.write_text(expected, encoding="utf-8")


if __name__ == "__main__":
    main()
