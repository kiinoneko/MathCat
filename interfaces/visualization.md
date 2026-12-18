# 第005-F号　可視化の受け渡し v0.1.0

[入力](visualization.schema.json)と[数値出力](visualization-result.schema.json)は UTF-8 の JSON。入力の data には既存の [C](terrain-result.schema.json)・[D](evolution-result.schema.json)・[E](attributes-result.schema.json) の結果全体を渡す。target と各対応は[表示規則](../models/visualization.md)に従う。任意ファイルの読込みや外部サイト参照を設定できる項目はない。入力には出典を明記し、渡す前に原典と結果の信頼性を確認する。

## 実行例

リポジトリのルートで次を実行する。requirements-visual.txt は従来の分析依存を含む。図に日本語を使う環境では Noto Sans CJK JP を用意し、字形を確認する。

```sh
python -m pip install -r requirements-visual.txt
python - <<'PY' > job.json
from pathlib import Path
import json
from implementations.visualization import job
p = Path("verification/attributes-005-E/quality.json")
request = job("attributes", json.loads(p.read_text(encoding="utf-8")),
              "Attribute quality", str(p), bins=6, cluster="kmeans")
print(json.dumps(request, ensure_ascii=False, allow_nan=False))
PY
python -m implementations.visualization json < job.json > plot.json
python -m implementations.visualization csv  < job.json > plot.csv
python -m implementations.visualization svg  < job.json > plot.svg
python -m implementations.visualization png  < job.json > plot.png
python -m implementations.visualization html < job.json > plot.html
```

Python では次のように複数形式を一度に生成できる。入力の数値を維持して表示だけを変更するときは request の display を変更する。

```python
from implementations.visualization.export import export
payloads = export(request, ["json", "png"])
Path("plot.png").write_bytes(payloads["png"])
```

## データを読む

| 出力 | 読取規則 |
|---|---|
| JSON | data は数値層、display は既定値を補った設定、source は題と出典。data_sha256 は入力 data をキー順・空白なし・UTF-8 で直列化したハッシュ。群番号・状態順に対応する色は display.category_colors に格納する。入力全体は別途保管する。 |
| CSV | 全 JSON ノードを pointer, type, value_json に展開。空ポインタが根。キー中の ~ と / を順に ~0 と ~1 にする。配列は添字順、オブジェクトはキー順。容器の値は要素数、葉は JSON として復号する。文字列は引用符を含めて保持する。 |
| SVG | 静止ベクトル図。表示フォントは閲覧環境に依存する。 |
| PNG | 1430 × 946 画素。固定寸法の静止画。 |
| HTML | SVG のデータ URI と折り畳める数値・条件を内包。通信、スクリプトとも不要。 |

- attributes の views[].points[] は id、raw、status、score、group を対応付ける。raw は各 views[].axes 順。distribution の edges と count、density は基準時先頭列の区間と度数、実測度数に基づく密度。kde は推定座標と推定密度。loss は基準時の表示省略率。
- terrain と確定系 evolution の layers[] は coordinates の x、y に対応する value[j][i] と gradient[j][i]、等高線 contours[].paths（origin が interpolated なら補間、quadratic_crossing なら二次形式の交線）、constraints.feasible の順序付き頂点を持つ。1次元は value[i]。evolution の samples は時間順。区間終端と次の始端は同時刻で、before_change は切替直前の状態判定を表す。
- 確率系は states 順の transition、時刻順の distribution、単一標本の sample_indices を渡す。overlay は同一基準での layer、projections、samples、endpoint と基底を渡す。
- 正常時は標準出力に指定形式のバイト列、終了コード 0。不正な依頼は終了コード 2、理由は標準エラー。重複キー、非有限数、上限超過、不整合を拒否する。出力を再び入力にせず元の依頼を使う。
