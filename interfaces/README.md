# 外部連携仕様 v0.1.0

依頼元は任意のリポジトリ又はプログラム。MathCatの内部ファイル配置を外部の命名規則に従属させない。ネットワークサービスは設置せず、JSONファイル/標準入出力による参照CLIを実装する。詳細は [実装仕様](../implementations/README.md)。

- [入力Schema](request.schema.json)・[出力Schema](response.schema.json)
- [有向グラフの依頼例](examples/dijkstra.request.json)
- `schema_version` は完全一致で判定。未知版・必須項目不足・追加項目はinvalid_input。
- 入力はUTF-8 JSONオブジェクト1件。NaN/Infinity・重複キー・非有限演算結果を拒否する。
- `context` に目的・仮定・データ由来・単位を付す。単位の自動換算や実証性の自動認定は行わない。
- 戻り値には手法、数式を参照できる知識ID、成立条件、コード、検証記録、不確実性、適用限界、代替手法を含める。
- 未対応手法はunsupported_method。検証欠損・撤回・ハッシュ不一致はverification_failed。入力不正はinvalid_input。成功時のみresultを返す。
- request_idは追跡用。欠損/壊れたJSONではnull。リポジトリ相対参照は利用したコミットと組み合わせて固定する。

| 初期手法 | 入力 | 結果 | 制限 |
|---|---|---|---|
| cauchy_schwarz | 同じ長さの実数配列x,y | 内積平方・ノルム平方積・差（有理数文字列） | 有限のPython int/floatを正確な有理数として扱う |
| dijkstra | graph: 頂点→隣接頂点→非負重み、source | 距離・直前頂点 | 有向グラフ、全頂点をキーに列挙。未到達はnull、ゼロ重み可 |
| quadratic_potential | x,center,weights | ポテンシャル、勾配、重み感度、最小点 | 同じ次元、正の重み、規格化済み無次元座標 |

距離・ポテンシャル・勾配等の数値結果は有理数文字列で返す。未到達距離のみnull。精度は実装仕様を参照する。行動予測・因果推論・価値判断を結果に含めない。代替手法の案内はその実装の存在を保証しない。

MathCatが選択肢を提案する一般の依頼は、目的、変数、定義域、観測根拠、制約、精度要求、計算予算をMarkdownでinboxに受け付け、検証済み手法への変換を行う。自由記述からの自動モデル選択は初期範囲外。
