# MathCat 統合利用ガイド v0.1.0

## 最初の実行

Python 3.11 又は 3.12 を使用する。リポジトリ直下で実行し、外部サービスへの接続や他リポジトリの変更は行わない。

```sh
python -m pip install -r requirements-visual.txt
python -m implementations.integration --guide 配分
python -m implementations.integration --search 最適化
python -c 'import json; print(json.dumps(json.load(open("models/integration/industry.json",encoding="utf-8"))["job"],ensure_ascii=False))' | python -m implementations.integration
```

最後の例は平均長を使った場合と信頼区間下端を使った場合で工程の選択を比較する。steps.nominal.result.solution.selected は p4、steps.conservative.result.solution.selected は p1 と p2。比較の意味と別分野の例は [4モデル](../models/integration/README.md) に記載した。

## 目的から探す

[短い指令と運用手順](../operations/integration.json) の intent を --guide に指定する。--search は空白区切りの全語を識別子・名称・条件から部分一致で探す。空文字列なら全候補。暗黙の配点や条件補完は行わない。[機能目録](capabilities.json) の knowledge は知識39件の原典ID、検証先、適用条件と限界を示す。16件の theory_only は照会専用。functions は直接計算できる23手法と9モジュール。pipeline は B の手法別23操作と追加3プロファイルの型・単位・尺度・固定引数。重複する数を足して機能総数とはしない。

| 指定 | 選択の目安 | 入力の正本 |
|---|---|---|
| method.手法名 | 単一計算。識別子の後半と input.method を一致させる | [単体](request.schema.json) |
| model | 登録票・依存・知識IDの静的検査。計算・登録はしない | [A](../governance/composite-model.schema.json) |
| pipeline | 数値を変換・転送する型付き計画。反復、分岐、上限も個別指定 | [B](pipeline.md) |
| terrain / evolution | 単一断面、時間則つきの状態変化 | [C](terrain.schema.json)・[D](evolution.schema.json) |
| attributes / visualization | 多属性・群の比較、図の数値層 | [E](attributes-job.schema.json)・[F](visualization.schema.json) |
| network | 方向・費用・強さ・未確認を保持した構造分析 | [G](network.schema.json) |
| uncertainty | 仮定を明示した推定・検定・誤差評価 | [H](uncertainty.schema.json) |
| decision | 実行可能性、複数目的、離散配分、条件変更 | [I](decision.schema.json) |

## 依頼の組み立て

[共通入力](integration.schema.json) の id、purpose、source、max_calls、steps を指定する。1工程だけでも同じ形式を使える。各工程に function、version、input を置き、共通版 schema_version、機能版 version、内側の schema_version はすべて 0.1.0 を明記。source は原データの所在と固定版、basis は simulated 等の区分。単位・尺度・仮定は各手法の input で宣言する。単体の units は利用側の申告であり、単位を自動推論しない。数値変換を伴う処理は B のポート契約と誤差上限を使う。

after は先行IDの配列。when に from と feasible を置くと I の実行可能性が一致したときだけ進む。実行不能も正常な数理結果であり、未判定は false に変換しない。transfers は from・port・reason を必須とし、転送先は空ける。転送後にも受け側の入力を検査する。

| port | 経路 | 対応規則 |
|---|---|---|
| plot | C / D / E → F | 同じ target の data。overlay は E の接続済みデータが必要 |
| capacity | G → I | 全数把握された1有向断面を allocation.network へ。容量は辺属性から取得 |
| choices | E → I | 単一断面の完全行。数量属性名・順序・単位を variables と照合し原値を model.choices に渡す |
| mean / low / high | H → I | 正規標本の平均・信頼区間下端・上端。constraint に指定した同一単位の制約の rhs に渡す |

## 結果と復旧

[共通出力](integration-result.schema.json) の order は確定した依存順。未定義・循環・未知機能・版違いは開始前に拒否する。依存元が成功した枝だけ実行し、独立枝を継続する。skipped は条件不成立、blocked は前提の欠落・呼出上限など、failed は工程失敗、partial は一部成功。skipped の結果を要求する後続工程も blocked となる。CLI 終了値は成功0、部分失敗・失敗1、依頼拒否2。

steps の input_sha256 は呼出時の転送後入力、result_sha256 は当該結果、verification と verification_sha256 は検証資料とそのハッシュ。契約に不備があれば reason を調べる。B の内部証跡は当該 result に保持。実行成功と数学的最適性は別判定。empirical_status は not_tested。信頼区間、分類、中心性、重み付き評価を実証や因果の証拠としない。

1依頼は262144バイト、深さ20、整数64ビット以内、最大8工程・上位呼出8回。依存検査と順序決定は工程数 V、依存数 E に対し整列を除き O(V+E)。同一依頼で機能・版・転送後入力のハッシュが一致する成功結果だけを再利用し reused_from を付す。calls は上位呼出数で、内部ソルバーの試行数ではない。単体計算にも B の軸16要素、steps 100、n 100000 等の上限を課す。B の計画は24工程以内。各結果は再符号化後2 MiB以内。実時間やピークメモリは保証しない。

中断時は [運用手順](../operations/integration.json) の checkpoint を残す。元の依頼・原記録、提供版、出力と環境を保管し、途中の依頼は同じ版から再実行する。外部の利用者は [提供側と利用側の仕様](exchange.md) と [実行例](../models/integration/README.md) を参照する。
