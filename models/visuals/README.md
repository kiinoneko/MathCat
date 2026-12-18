# 分布と概念地形の参照図

[表示規則](../visualization.md) · [出力手順](../../interfaces/visualization.md) · [検証目録](../../verification/catalog-005-F.json)

すべて架空データ。図中の図形と数値の対応を検査している。実在の対象への適合性、因果や予測精度は未検証。各図から入力記録までたどれる。

[静的4例](#static)　[動的5例](#dynamic)　[属性3例](#attributes)　[複合1例](#overlay)

<a id="static"></a>

## 静的地形

### C1　凸地形

(1, 2) で正勾配が消え、最小値は 0。白点は入力の評価点、矢印は値が増える方向を指す。

[入力 JSON](../../verification/terrain-005-C/convex.json) · [PNG](C1.png)

![凸地形](C1.png)

### C2　鞍点

2uv の原点では正負両方向へ動ける。高さ 0 の二直線が原点で交差し、大域最小値は存在しない。

[入力 JSON](../../verification/terrain-005-C/saddle.json) · [PNG](C2.png)

![鞍点](C2.png)

### C3　等式と上限

u + v = 1、u ≤ 1/4 の青緑の線分上で、平方和は星印の (1/4, 3/4) で最小値 5/8 をとる。線分は表示窓で切っている。

[入力 JSON](../../verification/terrain-005-C/constrained.json) · [PNG](C3.png)

![等式と上限](C3.png)

### C4　同じ属性の二つの表現

第3軸をそれぞれの基準値に固定した断面。規格化、重み、基準が異なる。図を分け、高さの色域をそろえた。

[入力 JSON](../../verification/terrain-005-C/attributes.json) · [PNG](C4.png)

![同じ属性の二つの表現](C4.png)

<a id="dynamic"></a>

## 動的地形

### D1　平衡点への接近

1秒後の数値解は約 (1.271, 1.945)。曲線は標本を順につなぐ補助線。

[入力 JSON](../../verification/evolution-005-D/stable.json) · [PNG](D1.png)

![平衡点への接近](D1.png)

### D2　鞍点周辺の時間発展

初期位置 (1, −1) から鞍点を離れる軌跡。左の矢印は時間微分を示す。

[入力 JSON](../../verification/evolution-005-D/saddle.json) · [PNG](D2.png)

![鞍点周辺の時間発展](D2.png)

### D3　離散的な状態遷移

一方は 2 に近づき、他方は符号が反転する。ステップ間の中間状態は計算していない。

[入力 JSON](../../verification/evolution-005-D/map.json) · [PNG](D3.png)

![離散的な状態遷移](D3.png)

### D4　マルコフ連鎖

第1段階で確率分布は (3/4, 1/4)。左下はシード42による一つの標本列。右の各行は遷移先の確率。

[入力 JSON](../../verification/evolution-005-D/chain.json) · [PNG](D4.png)

![マルコフ連鎖](D4.png)

### D5　場と制約の切替

0.5秒で上限が 3.375 から 4 に変わる。u = 3.5 は旧条件で違反、新条件で適合。同じ位置で値が 24.25 から 29.25 に変わる。

[入力 JSON](../../verification/evolution-005-D/switch.json) · [PNG](D5.png)

![場と制約の切替](D5.png)

<a id="attributes"></a>

## 属性分布

### E1　属性の欠損と定数列

8対象のうち6対象の量的属性が揃う。欠損・未知は各1セル。x と y の相関は −1、定数列との相関は未定義。橙の密度曲線は推定。

[入力 JSON](../../verification/attributes-005-E/quality.json) · [PNG](E1.png)

![属性の欠損と定数列](E1.png)

### E2　重みと群の変化

基準時の PC1 で分散の90%を保持。横位置をそろえたまま同じ得点の点を縦に積む。重みで群分けが変わり、同じ得点を持つ対象も別の群に分かれる。

[入力 JSON](../../verification/attributes-005-E/weights.json) · [PNG](E2.png)

![重みと群の変化](E2.png)

### E3　時点間で固定した主成分

初回の変換を維持すると、3対象の得点は (−2, 0, 2) から (0, 2, 4) に移る。各時点で変換し直すと消える移動に注意。

[入力 JSON](../../verification/attributes-005-E/timeline.json) · [PNG](E3.png)

![時点間で固定した主成分](E3.png)

<a id="overlay"></a>

## 複合表示

### F5　属性と制約を重ねた経路

E3 のモデルに例示用の制約 PC1 ≤ 1 を追加。丸と三角は各時点の入力の射影、四角から星への線は p1 の仮定上の遷移 (−2, −1, 0)。左の高さは PC1²/2。終点残差ゼロは架空の検算結果。

[入力 JSON](../../verification/visual-005-F/overlay-source.json) · [PNG](F5.png) · [数値 JSON](F5.json) · [CSV](F5.csv) · [SVG](F5.svg) · [HTML](F5.html)

![属性と制約を重ねた経路](F5.png)
