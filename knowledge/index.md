# 数学の手法を探す

目的を選ぶと、具体的な問いと候補を比較できます。各候補のリンク先で入力・成立条件・限界・代替案・証明を確認してください。

## 目的から探す

| 目的 | 候補数 | 計算可能な候補 | 検索キー |
|---|---:|---:|---|
| [構造を把握する](problems/structure.md) | 13 | 5 | `structure` |
| [関係性を測定する](problems/relation.md) | 9 | 8 | `relation` |
| [変化を分析する](problems/change.md) | 13 | 8 | `change` |
| [不確実性を評価する](problems/uncertainty.md) | 7 | 6 | `uncertainty` |
| [経路を探索する](problems/path.md) | 3 | 2 | `path` |
| [最適解を求める](problems/optimum.md) | 7 | 6 | `optimum` |
| [抽象空間を構築する](problems/space.md) | 9 | 5 | `space` |
| [論理的矛盾を検出する](problems/logic.md) | 9 | 2 | `logic` |

一つの知識が複数の目的に対応します。理論のみの項目も証明・具体例・反例を読めます。計算には [依頼仕様](../interfaces/README.md) と [追加手法の引数](../interfaces/extended.md) を参照してください。

## 分野から探す

| 分野 | 手法と根拠を読む | 計算 |
|---|---|---|
| グラフ理論 | [Dijkstra法（非負重みの有向グラフ）](relations.md#mc-alg-000001) | `dijkstra` |
| グラフ理論 | [有向グラフの探索・連結性・Bellman–Ford法とFloyd–Warshall法](relations.md#mc-alg-000002) | `networks` |
| グラフ理論 | [有限無向グラフの握手補題と奇数次数の頂点](relations.md#mc-kn-000032) | `centrality` |
| 線形代数学 | [Cauchy–Schwarz不等式（実数有限次元）](relations.md#mc-kn-000001) | `cauchy_schwarz` |
| 線形代数学 | [有限次元ベクトル・行列演算と固有空間](relations.md#mc-kn-000002) | `linear` |
| 線形代数学 | [線形写像の階数・零化次数定理](relations.md#mc-kn-000015) | `linear_system` |
| 微分積分学 | [多項式の微分・勾配・ヘッセ行列・テイラー展開と極値判定](relations.md#mc-kn-000004) | `calculus` |
| 微分積分学 | [連続関数の積分と微分の基本定理](relations.md#mc-kn-000021) | `integral` |
| 確率論 | [有限分布の条件付き確率・ベイズの定理と母モーメント](relations.md#mc-kn-000005) | `probability` |
| 確率論 | [有限分割による全確率の公式](relations.md#mc-kn-000026) | 理論のみ |
| 数理最適化 | [目的関数と制約・凸性・線形計画法・二次目的の勾配降下法](relations.md#mc-kn-000006) | `optimization` |
| 数理最適化 | [凸最小化における局所解の大域性](relations.md#mc-kn-000035) | `constrained` |
| 距離空間 | [距離の公理と擬距離・ユークリッド距離・マンハッタン距離・ミンコフスキー距離](relations.md#mc-kn-000007) | `metrics` |
| 距離空間 | [逆三角不等式と基準点までの距離の変動](relations.md#mc-kn-000033) | 理論のみ |
| 集合論 | [有限集合の和と包除原理](relations.md#mc-kn-000008) | 理論のみ |
| 数理論理学 | [命題の含意と反例による矛盾の判定](relations.md#mc-kn-000009) | 理論のみ |
| 数体系 | [実数の上限公理とアルキメデス性](relations.md#mc-kn-000010) | 理論のみ |
| 写像及び関数 | [写像の逆像と共通部分](relations.md#mc-kn-000011) | 理論のみ |
| 証明方法 | [数学的帰納法と連続する整数の和](relations.md#mc-kn-000012) | 理論のみ |
| 関係及び順序 | [半順序集合の最小元の一意性](relations.md#mc-kn-000013) | 理論のみ |
| 初等代数学 | [平方完成による二次方程式の解と判別式](relations.md#mc-kn-000014) | 理論のみ |
| 幾何学 | [実内積空間の直交と三平方の定理](relations.md#mc-kn-000016) | `least_squares` |
| 三角法 | [平面回転から導く正弦・余弦の加法定理](relations.md#mc-kn-000017) | 理論のみ |
| 整数論 | [ユークリッドの互除法と最大公約数](relations.md#mc-kn-000018) | 理論のみ |
| 組合せ数学 | [二項定理と部分集合の数](relations.md#mc-kn-000019) | 理論のみ |
| 極限 | [実数列の収束と極限の一意性](relations.md#mc-kn-000020) | 理論のみ |
| 級数 | [実等比級数の収束条件と残差](relations.md#mc-kn-000022) | 理論のみ |
| 多変数解析 | [微分可能な曲線に沿う連鎖律](relations.md#mc-kn-000023) | `differential` |
| 多変数解析 | [対角二次ポテンシャルによる概念的地形](relations.md#mc-mod-000001) | `quadratic_potential` |
| 微分方程式 | [定係数の一階線形初期値問題と解の一意性](relations.md#mc-kn-000024) | `initial_value` |
| ベクトル解析 | [勾配場の線積分と経路独立性](relations.md#mc-kn-000025) | 理論のみ |
| 統計学 | [独立同分布標本における不偏分散](relations.md#mc-kn-000027) | `sample` |
| 確率分布 | [二項分布と有限点でのポアソン・正規・指数分布の評価](relations.md#mc-kn-000028) | `distribution` |
| 統計的推定 | [標本比率の不偏性とチェビシェフの誤差上界](relations.md#mc-kn-000029) | `monte_carlo` |
| 情報理論 | [有限離散エントロピーの連鎖律](relations.md#mc-kn-000030) | `information` |
| 確率過程 | [有限マルコフ連鎖の多段推移](relations.md#mc-kn-000031) | `markov` |
| 位相数学 | [距離から生成される位相と開集合の公理](relations.md#mc-kn-000034) | 理論のみ |
| ゲーム理論 | [二人零和ゲームの純粋戦略と鞍点](relations.md#mc-kn-000036) | `game` |
| 力学系 | [一次元線形反復の固定点と安定性](relations.md#mc-kn-000037) | `dynamics` |

## 手元で絞り込む

リポジトリのルートで実行します。検索結果は JSON です。登録した日本語の目的名か検索キーで選べます。

```sh
python -m implementations.explore --list
python -m implementations.explore 経路を探索する --implemented
python -m implementations.explore uncertainty
python -m implementations.explore --field 統計学
python -m implementations.explore --id MC-KN-000025
```

`method` が `null` のときは理論のみです。代替案には未実装のものも含みます。 `--implemented` は計算機能を持つ候補だけを残します。適用する前にデータが条件を満たすか確認してください。
