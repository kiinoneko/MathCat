"""Render the GitHub reading index from verified records and their typed links."""
import argparse
from .explore import explore
from .registry import ROOT, read, validate_repository

LINKS = {
    "prerequisites": "前提",
    "derived_from": "導出元",
    "required_by": "これを前提とする項目",
    "derivations": "ここから導く結果",
    "generalizes": "一般化した対象",
    "specializes": "より一般の知識",
    "generalizations": "この内容を一般化する知識",
    "specializations": "この内容を特殊化する知識",
}


def label(row):
    return f"`{row['method']}`" if row["method"] else "理論のみ"


def link(row, prefix=""):
    return f"[{row['name']}]({prefix}relations.md#{row['id'].lower()})"


def join_phrases(phrases):
    return " ".join(s if s.endswith("。") else s + "。" for s in phrases)


def pages(root=ROOT):
    data = {x["id"]: x for x in explore(root=root)}
    problems = read(root / "knowledge/problems.json")
    sources = {s["id"]: s for s in read(root / "sources/catalog.json")["sources"]}
    by_field = {}
    for row in data.values():
        by_field.setdefault(row["field"], []).append(row)

    index = ["# 数学の手法を探す", "",
             "目的を選ぶと、具体的な問いと候補を比較できます。各候補のリンク先で入力・成立条件・限界・代替案・証明を確認してください。", "",
             "## 目的から探す", "",
             "| 目的 | 候補数 | 計算可能な候補 | 検索キー |", "|---|---:|---:|---|"]
    files = {}
    for key, title in problems.items():
        relevant = [row for row in data.values() if key in row["problems"]]
        implemented = sum(bool(x["method"]) for x in relevant)
        index.append(f"| [{title}](problems/{key}.md) | {len(relevant)} | {implemented} | `{key}` |")
        lines = [f"# {title}", "", "[目的一覧に戻る](../index.md) · [全項目の関係](../relations.md)", "",
                 "問いに近い行を選び、手法名のリンクから前提と反例を確認します。計算欄のコードは JSON 依頼の `method` 名です。", "",
                 "| 調べたいこと | 知識と手法 | 計算 |", "|---|---|---|"]
        for row in relevant:
            lines.append(f"| {row['problems'][key]} | {link(row, '../')} | {label(row)} |")
        lines.extend(["", "## 入力と使い分け", ""])
        for row in relevant:
            lines += [f"### {row['name']}", "", f"**入力**　{row['inputs']}",
                      "", f"**成立条件**　{join_phrases(row['conditions'])}",
                      "", f"**限界**　{join_phrases(row['limitations'])}",
                      "", f"**代替案**　{join_phrases(row['alternatives'])}", "",
                      f"[証明](../../{row['proof']}) · [反例と計算例](../{row['id']}.md) · "
                      f"[知識のつながり](../relations.md#{row['id'].lower()})", ""]
        files[f"problems/{key}.md"] = "\n".join(lines)

    index.extend(["", "一つの知識が複数の目的に対応します。理論のみの項目も証明・具体例・反例を読めます。"
                  "計算には [依頼仕様](../interfaces/README.md) と [追加手法の引数](../interfaces/extended.md) を参照してください。", "",
                  "## 分野から探す", "", "| 分野 | 手法と根拠を読む | 計算 |", "|---|---|---|"])
    for field, group in by_field.items():
        for row in group:
            index.append(f"| {field} | {link(row)} | {label(row)} |")
    index.extend(["", "## 手元で絞り込む", "",
                  "リポジトリのルートで実行します。検索結果は JSON です。登録した日本語の目的名か検索キーで選べます。", "",
                  "```sh", "python -m implementations.explore --list",
                  "python -m implementations.explore 経路を探索する --implemented",
                  "python -m implementations.explore uncertainty",
                  "python -m implementations.explore --field 統計学",
                  "python -m implementations.explore --id MC-KN-000025", "```", "",
                  "`method` が `null` のときは理論のみです。代替案には未実装のものも含みます。"
                  " `--implemented` は計算機能を持つ候補だけを残します。適用する前にデータが条件を満たすか確認してください。", ""])
    files["index.md"] = "\n".join(index)
    lines = ["# 知識間の関係", "", "[目的・分野から探す](index.md)", "",
             "前提は理解に必要な内容、導出元は証明に使った結果です。前提や導出元から、それを使う項目もたどれます。"
             "一般化の範囲は各行の説明に限ります。記載のない関係は未登録です。", ""]
    for key, row in data.items():
        lines.extend([f"## {key}", "", f"**{row['name']}**　{row['field']} · {label(row)}", "",
                      f"[登録と反例]({key}.md) · [証明](../{row['proof']}) · [接続データ](connections/{key}.json)", "",
                      " · ".join(f"[{problems[k]}](problems/{k}.md)" for k in row["problems"]), ""])
        seen = set()
        for kind, relation in LINKS.items():
            for target, reason in row[kind].items():
                lines.append(f"- {relation}　{link(data[target])}　{reason}")
                seen.add(target)
        for target in row["related"]:
            if target not in seen:
                lines.append(f"- 関連　{link(data[target])}")
        for src, locator in row["source_locators"].items():
            lines.append(f"- 出典　[{sources[src]['title']}]({sources[src]['url']})　{locator}")
        lines += ["", "[索引に戻る](index.md)", ""]
    files["relations.md"] = "\n".join(lines)
    return files


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    validate_repository()
    for filename, body in pages().items():
        path = ROOT / "knowledge" / filename
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != body:
                raise SystemExit(f"stale index: {filename}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body, encoding="utf-8")


if __name__ == "__main__":
    main()
