# 数理機能の接続規格 v0.1.0

[実行計画の Schema](pipeline.schema.json) と [手法ごとの接続契約](../implementations/pipeline/contracts.py) を併用する。[複合モデル登録票](../governance/composite-model.md)は `model` にそのまま入れる。計画には版 `schema_version`、依頼元の `run_id`、データ由来 `data_basis`、工程辞書 `steps` を指定する。

## 使用できる操作

既存23手法の各1操作に限定する。`catalog()` の方法名が識別子で、`fixed` が固定引数、`inputs` と `outputs` が接続できる項目。手法に複数の機能がある場合も固定引数は変更できない。条件・限界と検証記録は同じカタログに含める。[個別の仕様](applied.md)と [第002号の仕様](extended.md)も参照する。

| 分野 | 接続できる手法と範囲 |
|---|---|
| 確率・情報 | markov の分布と行列べき、information の一列の確率表、probability の二値ベイズ、distribution の二項分布、monte_carlo のベルヌーイ試行、sample の平均と件数 |
| 線形代数・距離 | linear のベクトル和差、linear_system の階数・核次元、least_squares の最小二乗、cauchy_schwarz の内積評価、metrics のマンハッタン距離 |
| 解析・変化 | calculus の補間、integral の正弦積分、differential の正弦の中心差分、initial_value の RK4、dynamics の離散反復 |
| 目的関数 | quadratic_potential、optimization の二次式評価、constrained の等式制約付き最小化 |
| 構造・戦略 | networks の連結性、centrality の密度、dijkstra の頂点別距離、game の純粋均衡 |

## 工程と量

工程名は計画内で一意。各工程の `uses` は登録票の手法別名を指す。`inputs` の各キーには `{"value": [1,0]}` のような直接値か、`{"from":"advance.distribution","convert":["to_real","column"],"atol":0}` のような工程名と出力名の参照を置く。式や任意のパスは使えない。

- 実数は有限の JSON 数、整数は整数値のトークン、有理数は符号付き整数または分子と正の分母を斜線で区切った文字列。真偽値と数値を区別する。ラベル・隣接辞書・未到達を含む頂点別距離は数値配列に転用できない。
- 配列形状は軸長の列で、空列はスカラー。同一工程内の同じ記号は同じ長さ。k は明示した状態列 `states` の長さ。markov では推移行列の行・列と初期分布に同じ順序を用いる。information はその順序の一列の確率表を取る。t は初期時点を含む長さ。確率は各成分が [0,1]、総和または各行和が1。差の上限は実数で 1e−12、有理数で0。
- 単位の既定は無次元 1。linear、sample、metrics の量は工程の `unit` で m、cm、s、ms も選べる。情報量の出力は bit。尺度は名義・比例を区別し、量の種類、単位、軸、状態順序の一致を求める。個数やグラフ密度を確率に読み替えない。
- 接続時の絶対許容誤差 `atol` は変換のための上限。各計算自体の丸めや推定誤差には適用しない。手法の成立条件、観測根拠、独立性などの実質的な確認は利用者が行う。
