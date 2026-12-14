# 知識間の関係

[目的・分野から探す](index.md)

前提は理解に必要な内容、導出元は証明に使った結果です。前提や導出元から、それを使う項目もたどれます。一般化の範囲は各行の説明に限ります。記載のない関係は未登録です。

## MC-ALG-000001

**Dijkstra法（非負重みの有向グラフ）**　グラフ理論 · `dijkstra`

[登録と反例](MC-ALG-000001.md) · [証明](../proofs/MC-ALG-000001.md) · [接続データ](connections/MC-ALG-000001.json)

[経路を探索する](problems/path.md)

- 導出元　[数学的帰納法と連続する整数の和](relations.md#mc-kn-000012)　確定した頂点の個数について帰納し、次の取り出しでも距離が最短であることを示す。
- 出典　[MIT 6.006 Spring 2020 Lecture 13: Dijkstra’s Algorithm](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/d819e7f4568aced8d5b59e03db6c7b67_MIT6_006S20_lec13.pdf)　MIT 6.006 Lecture 13 pp.1–4

[索引に戻る](index.md)

## MC-ALG-000002

**有向グラフの探索・連結性・Bellman–Ford法とFloyd–Warshall法**　グラフ理論 · `networks`

[登録と反例](MC-ALG-000002.md) · [証明](../proofs/MC-ALG-000002.md) · [接続データ](connections/MC-ALG-000002.json)

[経路を探索する](problems/path.md) · [構造を把握する](problems/structure.md) · [最適解を求める](problems/optimum.md)

- 導出元　[数学的帰納法と連続する整数の和](relations.md#mc-kn-000012)　許す辺数または中継点を一つずつ増やして最短距離の漸化式を正当化する。
- 関連　[Dijkstra法（非負重みの有向グラフ）](relations.md#mc-alg-000001)
- 出典　[SciPy 1.17.0 scipy.sparse.csgraph](https://docs.scipy.org/doc/scipy/reference/sparse.csgraph.html)　SciPy csgraph の探索・連結性・2種の最短路関数。導出は証明ファイル。

[索引に戻る](index.md)

## MC-KN-000001

**Cauchy–Schwarz不等式（実数有限次元）**　線形代数学 · `cauchy_schwarz`

[登録と反例](MC-KN-000001.md) · [証明](../proofs/MC-KN-000001.md) · [接続データ](connections/MC-KN-000001.json)

[関係性を測定する](problems/relation.md)

- ここから導く結果　[有限次元ベクトル・行列演算と固有空間](relations.md#mc-kn-000002)　標準2ノルムの三角不等式で交差項を評価。
- ここから導く結果　[有限分布の条件付き確率・ベイズの定理と母モーメント](relations.md#mc-kn-000005)　中心化ベクトルを質量の平方根で重み付けし相関の上限を得る。
- 関連　[対角二次ポテンシャルによる概念的地形](relations.md#mc-mod-000001)
- 出典　[Basic Analysis I, version 5.4 (2021-06-08)](https://live.ocw.mit.edu/courses/18-100a-real-analysis-fall-2020/mit18_100af20_basic_analysis.pdf)　Lebl, Lemma 7.1.4

[索引に戻る](index.md)

## MC-KN-000002

**有限次元ベクトル・行列演算と固有空間**　線形代数学 · `linear`

[登録と反例](MC-KN-000002.md) · [証明](../proofs/MC-KN-000002.md) · [接続データ](connections/MC-KN-000002.json)

[構造を把握する](problems/structure.md) · [関係性を測定する](problems/relation.md) · [抽象空間を構築する](problems/space.md)

- 導出元　[Cauchy–Schwarz不等式（実数有限次元）](relations.md#mc-kn-000001)　標準2ノルムの三角不等式で交差項を評価。
- これを前提とする項目　[目的関数と制約・凸性・線形計画法・二次目的の勾配降下法](relations.md#mc-kn-000006)　制約の交点は連立方程式、曲率は対称行列で扱う。
- これを前提とする項目　[線形写像の階数・零化次数定理](relations.md#mc-kn-000015)　線形結合と行列の作用を使う。
- これを前提とする項目　[実内積空間の直交と三平方の定理](relations.md#mc-kn-000016)　標準内積とノルムの計算が具体例を与える。
- これを前提とする項目　[平面回転から導く正弦・余弦の加法定理](relations.md#mc-kn-000017)　基底の像から回転を表す。
- これを前提とする項目　[微分可能な曲線に沿う連鎖律](relations.md#mc-kn-000023)　勾配と速度を内積で結ぶ。
- これを前提とする項目　[有限マルコフ連鎖の多段推移](relations.md#mc-kn-000031)　中間状態についての和が行列積となる。
- この内容を一般化する知識　[距離の公理と擬距離・ユークリッド距離・マンハッタン距離・ミンコフスキー距離](relations.md#mc-kn-000007)　2ノルムによる距離は p=2、全重み1の特殊例。
- 出典　[SymPy 1.14.0 Matrix API](https://docs.sympy.org/latest/modules/matrices/matrices.html)　SymPy Matrix の dot, norm, det, eigenvects, LUsolve

[索引に戻る](index.md)

## MC-KN-000004

**多項式の微分・勾配・ヘッセ行列・テイラー展開と極値判定**　微分積分学 · `calculus`

[登録と反例](MC-KN-000004.md) · [証明](../proofs/MC-KN-000004.md) · [接続データ](connections/MC-KN-000004.json)

[変化を分析する](problems/change.md) · [最適解を求める](problems/optimum.md)

- この内容を特殊化する知識　[対角二次ポテンシャルによる概念的地形](relations.md#mc-mod-000001)　勾配・ヘッセ行列は対角二次多項式の場合に限定。
- 出典　[SymPy 1.14.0](https://docs.sympy.org/latest/modules/matrices/matrices.html)　SymPy の Poly.diff、hessian 等。極値の判定は内部導出。

[索引に戻る](index.md)

## MC-KN-000005

**有限分布の条件付き確率・ベイズの定理と母モーメント**　確率論 · `probability`

[登録と反例](MC-KN-000005.md) · [証明](../proofs/MC-KN-000005.md) · [接続データ](connections/MC-KN-000005.json)

[不確実性を評価する](problems/uncertainty.md) · [関係性を測定する](problems/relation.md)

- 導出元　[Cauchy–Schwarz不等式（実数有限次元）](relations.md#mc-kn-000001)　中心化ベクトルを質量の平方根で重み付けし相関の上限を得る。
- これを前提とする項目　[独立同分布標本における不偏分散](relations.md#mc-kn-000027)　分散・共分散の定義と中心化を使う。一般の標本では有限二次モーメントを仮定。
- ここから導く結果　[有限分割による全確率の公式](relations.md#mc-kn-000026)　正の質量では条件付き確率を比で定義する。
- ここから導く結果　[有限離散エントロピーの連鎖律](relations.md#mc-kn-000030)　条件付き確率による積の分解と加重平均を使う。
- この内容を一般化する知識　[有限分割による全確率の公式](relations.md#mc-kn-000026)　二値ベイズの分母に現れる観測確率の計算を有限分割に広げる。
- 出典　[SymPy 1.14.0 sympy.stats](https://docs.sympy.org/latest/modules/stats.html)　SymPy stats の P, E, variance, covariance, correlation

[索引に戻る](index.md)

## MC-KN-000006

**目的関数と制約・凸性・線形計画法・二次目的の勾配降下法**　数理最適化 · `optimization`

[登録と反例](MC-KN-000006.md) · [証明](../proofs/MC-KN-000006.md) · [接続データ](connections/MC-KN-000006.json)

[最適解を求める](problems/optimum.md) · [変化を分析する](problems/change.md)

- 前提　[有限次元ベクトル・行列演算と固有空間](relations.md#mc-kn-000002)　制約の交点は連立方程式、曲率は対称行列で扱う。
- ここから導く結果　[凸最小化における局所解の大域性](relations.md#mc-kn-000035)　定義の凸結合不等式を局所最小点と改善候補に使う。
- 一般化した対象　[対角二次ポテンシャルによる概念的地形](relations.md#mc-mod-000001)　二次目的で Q=diag(w), c=−Qa とすると定数差を除き対角地形。
- 関連　[半順序集合の最小元の一意性](relations.md#mc-kn-000013)
- 出典　[SciPy 1.17.0 optimize.linprog](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.linprog.html)　SciPy linprog の制約記法。二次関数の保証は内部導出。

[索引に戻る](index.md)

## MC-KN-000007

**距離の公理と擬距離・ユークリッド距離・マンハッタン距離・ミンコフスキー距離**　距離空間 · `metrics`

[登録と反例](MC-KN-000007.md) · [証明](../proofs/MC-KN-000007.md) · [接続データ](connections/MC-KN-000007.json)

[関係性を測定する](problems/relation.md) · [抽象空間を構築する](problems/space.md) · [論理的矛盾を検出する](problems/logic.md)

- これを前提とする項目　[実数列の収束と極限の一意性](relations.md#mc-kn-000020)　三角不等式と異点の分離を使う。
- ここから導く結果　[逆三角不等式と基準点までの距離の変動](relations.md#mc-kn-000033)　距離公理のうち三角不等式と対称性を使う。
- ここから導く結果　[距離から生成される位相と開集合の公理](relations.md#mc-kn-000034)　三角不等式で開球の開性を示す。
- 一般化した対象　[有限次元ベクトル・行列演算と固有空間](relations.md#mc-kn-000002)　2ノルムによる距離は p=2、全重み1の特殊例。
- 出典　[SciPy 1.17.0 scipy.spatial.distance](https://docs.scipy.org/doc/scipy/reference/spatial.distance.html)　SciPy spatial.distance の euclidean, cityblock, minkowski と表検査の仕様。三角不等式は独自判定。

[索引に戻る](index.md)

## MC-KN-000008

**有限集合の和と包除原理**　集合論 · 理論のみ

[登録と反例](MC-KN-000008.md) · [証明](../proofs/MC-KN-000008.md) · [接続データ](connections/MC-KN-000008.json)

[構造を把握する](problems/structure.md) · [論理的矛盾を検出する](problems/logic.md)

- これを前提とする項目　[写像の逆像と共通部分](relations.md#mc-kn-000011)　共通部分への所属条件と集合の外延性を使う。
- これを前提とする項目　[半順序集合の最小元の一意性](relations.md#mc-kn-000013)　包含を例に集合の比較を構成する。
- これを前提とする項目　[二項定理と部分集合の数](relations.md#mc-kn-000019)　有限集合とその部分集合を使って積の選択を数える。
- これを前提とする項目　[有限分割による全確率の公式](relations.md#mc-kn-000026)　区分の重なりがないことを確かめる。
- これを前提とする項目　[有限無向グラフの握手補題と奇数次数の頂点](relations.md#mc-kn-000032)　有限集合の要素数を異なる分割で数える。
- これを前提とする項目　[距離から生成される位相と開集合の公理](relations.md#mc-kn-000034)　和集合と共通部分の所属条件を使う。
- 出典　[Mathematics for Computer Science, 18 May 2015](https://www.ocw.mit.edu/courses/6-042j-mathematics-for-computer-science-spring-2015/mit6_042js15_textbook2.pdf)　§14.9.1（2集合の和の計数）。

[索引に戻る](index.md)

## MC-KN-000009

**命題の含意と反例による矛盾の判定**　数理論理学 · 理論のみ

[登録と反例](MC-KN-000009.md) · [証明](../proofs/MC-KN-000009.md) · [接続データ](connections/MC-KN-000009.json)

[論理的矛盾を検出する](problems/logic.md)

- これを前提とする項目　[実数の上限公理とアルキメデス性](relations.md#mc-kn-000010)　存在の否定を全称命題として仮定し矛盾を導く。
- これを前提とする項目　[数学的帰納法と連続する整数の和](relations.md#mc-kn-000012)　帰納段階の含意だけでは基底の真偽が決まらない。
- これを前提とする項目　[半順序集合の最小元の一意性](relations.md#mc-kn-000013)　存在を仮定した一意性の含意と存在自体を区別する。
- 出典　[Mathematics for Computer Science, 18 May 2015](https://www.ocw.mit.edu/courses/6-042j-mathematics-for-computer-science-spring-2015/mit6_042js15_textbook2.pdf)　§3.1（含意の真理表）。

[索引に戻る](index.md)

## MC-KN-000010

**実数の上限公理とアルキメデス性**　数体系 · 理論のみ

[登録と反例](MC-KN-000010.md) · [証明](../proofs/MC-KN-000010.md) · [接続データ](connections/MC-KN-000010.json)

[変化を分析する](problems/change.md) · [論理的矛盾を検出する](problems/logic.md)

- 前提　[命題の含意と反例による矛盾の判定](relations.md#mc-kn-000009)　存在の否定を全称命題として仮定し矛盾を導く。
- これを前提とする項目　[平方完成による二次方程式の解と判別式](relations.md#mc-kn-000014)　実数を順序体として扱い平方の非負性を使う。
- これを前提とする項目　[実数列の収束と極限の一意性](relations.md#mc-kn-000020)　具体例で誤差幅を満たす自然数の存在を保証する。
- ここから導く結果　[距離から生成される位相と開集合の公理](relations.md#mc-kn-000034)　無限共通部分の反例で 1/n が任意の正数より小さくなる。
- 出典　[Basic Analysis I, version 5.4 (2021-06-08)](https://live.ocw.mit.edu/courses/18-100a-real-analysis-fall-2020/mit18_100af20_basic_analysis.pdf)　定義1.1.3、定理1.2.4 (i)。

[索引に戻る](index.md)

## MC-KN-000011

**写像の逆像と共通部分**　写像及び関数 · 理論のみ

[登録と反例](MC-KN-000011.md) · [証明](../proofs/MC-KN-000011.md) · [接続データ](connections/MC-KN-000011.json)

[構造を把握する](problems/structure.md) · [論理的矛盾を検出する](problems/logic.md)

- 前提　[有限集合の和と包除原理](relations.md#mc-kn-000008)　共通部分への所属条件と集合の外延性を使う。
- これを前提とする項目　[線形写像の階数・零化次数定理](relations.md#mc-kn-000015)　零の逆像と写像の像を取り分ける。
- これを前提とする項目　[微分可能な曲線に沿う連鎖律](relations.md#mc-kn-000023)　関数の合成の定義域を合わせる。
- 出典　[Basic Analysis I, version 5.4 (2021-06-08)](https://live.ocw.mit.edu/courses/18-100a-real-analysis-fall-2020/mit18_100af20_basic_analysis.pdf)　命題0.3.15 と直後の順像の注意。

[索引に戻る](index.md)

## MC-KN-000012

**数学的帰納法と連続する整数の和**　証明方法 · 理論のみ

[登録と反例](MC-KN-000012.md) · [証明](../proofs/MC-KN-000012.md) · [接続データ](connections/MC-KN-000012.json)

[論理的矛盾を検出する](problems/logic.md) · [構造を把握する](problems/structure.md)

- 前提　[命題の含意と反例による矛盾の判定](relations.md#mc-kn-000009)　帰納段階の含意だけでは基底の真偽が決まらない。
- ここから導く結果　[Dijkstra法（非負重みの有向グラフ）](relations.md#mc-alg-000001)　確定した頂点の個数について帰納し、次の取り出しでも距離が最短であることを示す。
- ここから導く結果　[有向グラフの探索・連結性・Bellman–Ford法とFloyd–Warshall法](relations.md#mc-alg-000002)　許す辺数または中継点を一つずつ増やして最短距離の漸化式を正当化する。
- ここから導く結果　[有限マルコフ連鎖の多段推移](relations.md#mc-kn-000031)　零段から n 段への帰納法を使う。
- ここから導く結果　[一次元線形反復の固定点と安定性](relations.md#mc-kn-000037)　一段の更新を n 回の式にする。
- 出典　[Mathematics for Computer Science, 18 May 2015](https://www.ocw.mit.edu/courses/6-042j-mathematics-for-computer-science-spring-2015/mit6_042js15_textbook2.pdf)　§5.1 帰納法の原理と証明手順。

[索引に戻る](index.md)

## MC-KN-000013

**半順序集合の最小元の一意性**　関係及び順序 · 理論のみ

[登録と反例](MC-KN-000013.md) · [証明](../proofs/MC-KN-000013.md) · [接続データ](connections/MC-KN-000013.json)

[構造を把握する](problems/structure.md) · [最適解を求める](problems/optimum.md)

- 前提　[有限集合の和と包除原理](relations.md#mc-kn-000008)　包含を例に集合の比較を構成する。
- 前提　[命題の含意と反例による矛盾の判定](relations.md#mc-kn-000009)　存在を仮定した一意性の含意と存在自体を区別する。
- これを前提とする項目　[ユークリッドの互除法と最大公約数](relations.md#mc-kn-000018)　正の約数の大小と整除による半順序を区別する。
- これを前提とする項目　[二人零和ゲームの純粋戦略と鞍点](relations.md#mc-kn-000036)　有限個の実数の最小元・最大元で行と列を比較する。
- 出典　[Mathematics for Computer Science, 18 May 2015](https://www.ocw.mit.edu/courses/6-042j-mathematics-for-computer-science-spring-2015/mit6_042js15_textbook2.pdf)　定義9.6.13（反射的な半順序）。一意性は反対称性から導出。

[索引に戻る](index.md)

## MC-KN-000014

**平方完成による二次方程式の解と判別式**　初等代数学 · 理論のみ

[登録と反例](MC-KN-000014.md) · [証明](../proofs/MC-KN-000014.md) · [接続データ](connections/MC-KN-000014.json)

[構造を把握する](problems/structure.md) · [変化を分析する](problems/change.md)

- 前提　[実数の上限公理とアルキメデス性](relations.md#mc-kn-000010)　実数を順序体として扱い平方の非負性を使う。
- 関連　[有限次元ベクトル・行列演算と固有空間](relations.md#mc-kn-000002)
- 出典　[College Algebra 2e](https://openstax.org/books/college-algebra-2e/pages/2-key-equations)　第2章 Key Equations の二次方程式の解の公式。実根の分類は平方完成による。

[索引に戻る](index.md)

## MC-KN-000015

**線形写像の階数・零化次数定理**　線形代数学 · `linear_system`

[登録と反例](MC-KN-000015.md) · [証明](../proofs/MC-KN-000015.md) · [接続データ](connections/MC-KN-000015.json)

[構造を把握する](problems/structure.md) · [抽象空間を構築する](problems/space.md)

- 前提　[有限次元ベクトル・行列演算と固有空間](relations.md#mc-kn-000002)　線形結合と行列の作用を使う。
- 前提　[写像の逆像と共通部分](relations.md#mc-kn-000011)　零の逆像と写像の像を取り分ける。
- 出典　[Linear Algebra Done Right, 4th edition](https://linear.axler.net/LADR4e.pdf)　定理3.21（線形写像の基本定理）。

[索引に戻る](index.md)

## MC-KN-000016

**実内積空間の直交と三平方の定理**　幾何学 · `least_squares`

[登録と反例](MC-KN-000016.md) · [証明](../proofs/MC-KN-000016.md) · [接続データ](connections/MC-KN-000016.json)

[関係性を測定する](problems/relation.md) · [抽象空間を構築する](problems/space.md)

- 前提　[有限次元ベクトル・行列演算と固有空間](relations.md#mc-kn-000002)　標準内積とノルムの計算が具体例を与える。
- これを前提とする項目　[平面回転から導く正弦・余弦の加法定理](relations.md#mc-kn-000017)　互いに直交する単位ベクトルを確認する。
- 関連　[Cauchy–Schwarz不等式（実数有限次元）](relations.md#mc-kn-000001)
- 関連　[距離の公理と擬距離・ユークリッド距離・マンハッタン距離・ミンコフスキー距離](relations.md#mc-kn-000007)
- 関連　[線形写像の階数・零化次数定理](relations.md#mc-kn-000015)
- 出典　[Linear Algebra Done Right, 4th edition](https://linear.axler.net/LADR4e.pdf)　定義6.10・定理6.12。逆向きは実内積での展開による。

[索引に戻る](index.md)

## MC-KN-000017

**平面回転から導く正弦・余弦の加法定理**　三角法 · 理論のみ

[登録と反例](MC-KN-000017.md) · [証明](../proofs/MC-KN-000017.md) · [接続データ](connections/MC-KN-000017.json)

[変化を分析する](problems/change.md) · [抽象空間を構築する](problems/space.md)

- 前提　[有限次元ベクトル・行列演算と固有空間](relations.md#mc-kn-000002)　基底の像から回転を表す。
- 前提　[実内積空間の直交と三平方の定理](relations.md#mc-kn-000016)　互いに直交する単位ベクトルを確認する。
- 出典　[Precalculus 2e](https://openstax.org/books/precalculus-2e/pages/7-2-sum-and-difference-identities)　§7.2 正弦・余弦の和と差。回転による証明は独自に構成。

[索引に戻る](index.md)

## MC-KN-000018

**ユークリッドの互除法と最大公約数**　整数論 · 理論のみ

[登録と反例](MC-KN-000018.md) · [証明](../proofs/MC-KN-000018.md) · [接続データ](connections/MC-KN-000018.json)

[構造を把握する](problems/structure.md)

- 前提　[半順序集合の最小元の一意性](relations.md#mc-kn-000013)　正の約数の大小と整除による半順序を区別する。
- 関連　[数学的帰納法と連続する整数の和](relations.md#mc-kn-000012)
- 出典　[Mathematics for Computer Science, 18 May 2015](https://www.ocw.mit.edu/courses/6-042j-mathematics-for-computer-science-spring-2015/mit6_042js15_textbook2.pdf)　§8.2 最大公約数と Euclid のアルゴリズム。

[索引に戻る](index.md)

## MC-KN-000019

**二項定理と部分集合の数**　組合せ数学 · 理論のみ

[登録と反例](MC-KN-000019.md) · [証明](../proofs/MC-KN-000019.md) · [接続データ](connections/MC-KN-000019.json)

[構造を把握する](problems/structure.md)

- 前提　[有限集合の和と包除原理](relations.md#mc-kn-000008)　有限集合とその部分集合を使って積の選択を数える。
- ここから導く結果　[実等比級数の収束条件と残差](relations.md#mc-kn-000022)　二項展開から幾何的減衰を一次式の逆数で上から抑える。
- ここから導く結果　[二項分布と有限点でのポアソン・正規・指数分布の評価](relations.md#mc-kn-000028)　成功位置の個数と確率の総和を二項定理で確認する。
- 関連　[多項式の微分・勾配・ヘッセ行列・テイラー展開と極値判定](relations.md#mc-kn-000004)
- 関連　[数学的帰納法と連続する整数の和](relations.md#mc-kn-000012)
- 出典　[Mathematics for Computer Science, 18 May 2015](https://www.ocw.mit.edu/courses/6-042j-mathematics-for-computer-science-spring-2015/mit6_042js15_textbook2.pdf)　§14.5、定理14.6.4（二項定理）。

[索引に戻る](index.md)

## MC-KN-000020

**実数列の収束と極限の一意性**　極限 · 理論のみ

[登録と反例](MC-KN-000020.md) · [証明](../proofs/MC-KN-000020.md) · [接続データ](connections/MC-KN-000020.json)

[変化を分析する](problems/change.md) · [論理的矛盾を検出する](problems/logic.md)

- 前提　[距離の公理と擬距離・ユークリッド距離・マンハッタン距離・ミンコフスキー距離](relations.md#mc-kn-000007)　三角不等式と異点の分離を使う。
- 前提　[実数の上限公理とアルキメデス性](relations.md#mc-kn-000010)　具体例で誤差幅を満たす自然数の存在を保証する。
- これを前提とする項目　[連続関数の積分と微分の基本定理](relations.md#mc-kn-000021)　微分係数は差商の極限で決まる。
- これを前提とする項目　[実等比級数の収束条件と残差](relations.md#mc-kn-000022)　部分和の列の極限を用いる。
- 関連　[命題の含意と反例による矛盾の判定](relations.md#mc-kn-000009)
- 出典　[Basic Analysis I, version 5.4 (2021-06-08)](https://live.ocw.mit.edu/courses/18-100a-real-analysis-fall-2020/mit18_100af20_basic_analysis.pdf)　§2.1、命題2.1.6。逆例には定義7.1.1の分離条件を参照。

[索引に戻る](index.md)

## MC-KN-000021

**連続関数の積分と微分の基本定理**　微分積分学 · `integral`

[登録と反例](MC-KN-000021.md) · [証明](../proofs/MC-KN-000021.md) · [接続データ](connections/MC-KN-000021.json)

[変化を分析する](problems/change.md)

- 前提　[実数列の収束と極限の一意性](relations.md#mc-kn-000020)　微分係数は差商の極限で決まる。
- ここから導く結果　[勾配場の線積分と経路独立性](relations.md#mc-kn-000025)　各区間の導関数の積分を両端の差にする。
- 関連　[多項式の微分・勾配・ヘッセ行列・テイラー展開と極値判定](relations.md#mc-kn-000004)
- 出典　[Basic Analysis I, version 5.4 (2021-06-08)](https://live.ocw.mit.edu/courses/18-100a-real-analysis-fall-2020/mit18_100af20_basic_analysis.pdf)　§5.3、特に定理5.3.3（積分で定めた関数の微分）。

[索引に戻る](index.md)

## MC-KN-000022

**実等比級数の収束条件と残差**　級数 · 理論のみ

[登録と反例](MC-KN-000022.md) · [証明](../proofs/MC-KN-000022.md) · [接続データ](connections/MC-KN-000022.json)

[変化を分析する](problems/change.md)

- 前提　[実数列の収束と極限の一意性](relations.md#mc-kn-000020)　部分和の列の極限を用いる。
- 導出元　[二項定理と部分集合の数](relations.md#mc-kn-000019)　二項展開から幾何的減衰を一次式の逆数で上から抑える。
- ここから導く結果　[一次元線形反復の固定点と安定性](relations.md#mc-kn-000037)　収束証明で用いた公比のべきの極限を再利用する。
- 出典　[Basic Analysis I, version 5.4 (2021-06-08)](https://live.ocw.mit.edu/courses/18-100a-real-analysis-fall-2020/mit18_100af20_basic_analysis.pdf)　命題2.5.5、命題2.5.9、例2.5.10。残差は有限和の式から導出。

[索引に戻る](index.md)

## MC-KN-000023

**微分可能な曲線に沿う連鎖律**　多変数解析 · `differential`

[登録と反例](MC-KN-000023.md) · [証明](../proofs/MC-KN-000023.md) · [接続データ](connections/MC-KN-000023.json)

[変化を分析する](problems/change.md)

- 前提　[写像の逆像と共通部分](relations.md#mc-kn-000011)　関数の合成の定義域を合わせる。
- 前提　[有限次元ベクトル・行列演算と固有空間](relations.md#mc-kn-000002)　勾配と速度を内積で結ぶ。
- これを前提とする項目　[定係数の一階線形初期値問題と解の一意性](relations.md#mc-kn-000024)　指数関数と一次式の合成の微分が積分因子の計算に必要。
- ここから導く結果　[勾配場の線積分と経路独立性](relations.md#mc-kn-000025)　曲線上の内積を合成関数の導関数に置き換える。
- 関連　[多項式の微分・勾配・ヘッセ行列・テイラー展開と極値判定](relations.md#mc-kn-000004)
- 関連　[対角二次ポテンシャルによる概念的地形](relations.md#mc-mod-000001)
- 関連　[連続関数の積分と微分の基本定理](relations.md#mc-kn-000021)
- 出典　[Calculus Volume 3](https://openstax.org/books/calculus-volume-3/pages/4-5-the-chain-rule)　§4.5 曲線に沿う合成関数の微分。有限次元への拡張は全微分の定義を使う。

[索引に戻る](index.md)

## MC-KN-000024

**定係数の一階線形初期値問題と解の一意性**　微分方程式 · `initial_value`

[登録と反例](MC-KN-000024.md) · [証明](../proofs/MC-KN-000024.md) · [接続データ](connections/MC-KN-000024.json)

[変化を分析する](problems/change.md)

- 前提　[微分可能な曲線に沿う連鎖律](relations.md#mc-kn-000023)　指数関数と一次式の合成の微分が積分因子の計算に必要。
- 関連　[連続関数の積分と微分の基本定理](relations.md#mc-kn-000021)
- 関連　[対角二次ポテンシャルによる概念的地形](relations.md#mc-mod-000001)
- 関連　[一次元線形反復の固定点と安定性](relations.md#mc-kn-000037)
- 出典　[Calculus Volume 1](https://openstax.org/books/calculus-volume-1/pages/6-8-exponential-growth-and-decay)　§6.8 指数成長・減衰。任意の実初期値と一意性は積の微分から導出。

[索引に戻る](index.md)

## MC-KN-000025

**勾配場の線積分と経路独立性**　ベクトル解析 · 理論のみ

[登録と反例](MC-KN-000025.md) · [証明](../proofs/MC-KN-000025.md) · [接続データ](connections/MC-KN-000025.json)

[経路を探索する](problems/path.md) · [抽象空間を構築する](problems/space.md)

- 導出元　[微分可能な曲線に沿う連鎖律](relations.md#mc-kn-000023)　曲線上の内積を合成関数の導関数に置き換える。
- 導出元　[連続関数の積分と微分の基本定理](relations.md#mc-kn-000021)　各区間の導関数の積分を両端の差にする。
- 関連　[対角二次ポテンシャルによる概念的地形](relations.md#mc-mod-000001)
- 出典　[Calculus Volume 3](https://openstax.org/books/calculus-volume-3/pages/6-3-conservative-vector-fields)　§6.3 勾配場と線積分の基本定理。

[索引に戻る](index.md)

## MC-KN-000026

**有限分割による全確率の公式**　確率論 · 理論のみ

[登録と反例](MC-KN-000026.md) · [証明](../proofs/MC-KN-000026.md) · [接続データ](connections/MC-KN-000026.json)

[不確実性を評価する](problems/uncertainty.md) · [構造を把握する](problems/structure.md)

- 前提　[有限集合の和と包除原理](relations.md#mc-kn-000008)　区分の重なりがないことを確かめる。
- 導出元　[有限分布の条件付き確率・ベイズの定理と母モーメント](relations.md#mc-kn-000005)　正の質量では条件付き確率を比で定義する。
- これを前提とする項目　[二項分布と有限点でのポアソン・正規・指数分布の評価](relations.md#mc-kn-000028)　確率の排反加法性を使う。
- ここから導く結果　[有限マルコフ連鎖の多段推移](relations.md#mc-kn-000031)　中間状態の排反な事象で場合分けする。
- 一般化した対象　[有限分布の条件付き確率・ベイズの定理と母モーメント](relations.md#mc-kn-000005)　二値ベイズの分母に現れる観測確率の計算を有限分割に広げる。
- 出典　[Mathematics for Computer Science, 18 May 2015](https://www.ocw.mit.edu/courses/6-042j-mathematics-for-computer-science-spring-2015/mit6_042js15_textbook2.pdf)　§17.5 全確率。有限個の区分への拡張は排反加法性から導出。

[索引に戻る](index.md)

## MC-KN-000027

**独立同分布標本における不偏分散**　統計学 · `sample`

[登録と反例](MC-KN-000027.md) · [証明](../proofs/MC-KN-000027.md) · [接続データ](connections/MC-KN-000027.json)

[不確実性を評価する](problems/uncertainty.md) · [関係性を測定する](problems/relation.md)

- 前提　[有限分布の条件付き確率・ベイズの定理と母モーメント](relations.md#mc-kn-000005)　分散・共分散の定義と中心化を使う。一般の標本では有限二次モーメントを仮定。
- ここから導く結果　[標本比率の不偏性とチェビシェフの誤差上界](relations.md#mc-kn-000029)　独立標本の平均の分散公式を指示変数に適用。n=1 は直接確認。
- 関連　[実内積空間の直交と三平方の定理](relations.md#mc-kn-000016)
- 出典　[Sampling and Bootstrapping, CS 109, Lecture Notes 17](https://web.stanford.edu/class/archive/cs/cs109/cs109.1178/lectureHandouts/170-samples.pdf)　Estimating Mean and Variance from Sample。標本平均を用いる分散推定の導出。

[索引に戻る](index.md)

## MC-KN-000028

**二項分布と有限点でのポアソン・正規・指数分布の評価**　確率分布 · `distribution`

[登録と反例](MC-KN-000028.md) · [証明](../proofs/MC-KN-000028.md) · [接続データ](connections/MC-KN-000028.json)

[不確実性を評価する](problems/uncertainty.md)

- 前提　[有限分割による全確率の公式](relations.md#mc-kn-000026)　確率の排反加法性を使う。
- 導出元　[二項定理と部分集合の数](relations.md#mc-kn-000019)　成功位置の個数と確率の総和を二項定理で確認する。
- これを前提とする項目　[標本比率の不偏性とチェビシェフの誤差上界](relations.md#mc-kn-000029)　二項分布の総成功数を n で割る。
- 関連　[独立同分布標本における不偏分散](relations.md#mc-kn-000027)
- 出典　[Mathematics for Computer Science, 18 May 2015](https://www.ocw.mit.edu/courses/6-042j-mathematics-for-computer-science-spring-2015/mit6_042js15_textbook2.pdf)　§18.3 The General Binomial Distribution、定理14.6.4。

[索引に戻る](index.md)

## MC-KN-000029

**標本比率の不偏性とチェビシェフの誤差上界**　統計的推定 · `monte_carlo`

[登録と反例](MC-KN-000029.md) · [証明](../proofs/MC-KN-000029.md) · [接続データ](connections/MC-KN-000029.json)

[不確実性を評価する](problems/uncertainty.md)

- 前提　[二項分布と有限点でのポアソン・正規・指数分布の評価](relations.md#mc-kn-000028)　二項分布の総成功数を n で割る。
- 導出元　[独立同分布標本における不偏分散](relations.md#mc-kn-000027)　独立標本の平均の分散公式を指示変数に適用。n=1 は直接確認。
- 出典　[Mathematics for Computer Science, 18 May 2015](https://www.ocw.mit.edu/courses/6-042j-mathematics-for-computer-science-spring-2015/mit6_042js15_textbook2.pdf)　§§19.2–19.4 チェビシェフの定理、分散と無作為標本による推定。

[索引に戻る](index.md)

## MC-KN-000030

**有限離散エントロピーの連鎖律**　情報理論 · `information`

[登録と反例](MC-KN-000030.md) · [証明](../proofs/MC-KN-000030.md) · [接続データ](connections/MC-KN-000030.json)

[不確実性を評価する](problems/uncertainty.md) · [関係性を測定する](problems/relation.md)

- 導出元　[有限分布の条件付き確率・ベイズの定理と母モーメント](relations.md#mc-kn-000005)　条件付き確率による積の分解と加重平均を使う。
- 出典　[EE376A Course Notes](https://web.stanford.edu/class/ee376a/files/lecture_notes.pdf#page=13)　定義10と式 (2.38)。底を2に固定。

[索引に戻る](index.md)

## MC-KN-000031

**有限マルコフ連鎖の多段推移**　確率過程 · `markov`

[登録と反例](MC-KN-000031.md) · [証明](../proofs/MC-KN-000031.md) · [接続データ](connections/MC-KN-000031.json)

[変化を分析する](problems/change.md) · [不確実性を評価する](problems/uncertainty.md)

- 前提　[有限次元ベクトル・行列演算と固有空間](relations.md#mc-kn-000002)　中間状態についての和が行列積となる。
- 導出元　[有限分割による全確率の公式](relations.md#mc-kn-000026)　中間状態の排反な事象で場合分けする。
- 導出元　[数学的帰納法と連続する整数の和](relations.md#mc-kn-000012)　零段から n 段への帰納法を使う。
- 関連　[有限無向グラフの握手補題と奇数次数の頂点](relations.md#mc-kn-000032)
- 出典　[Introduction to Probability, Lecture 24, Finite-State Markov Chains](https://ocw.mit.edu/courses/res-6-012-introduction-to-probability-spring-2018/b6df3134854be35c002ca7ba9991d428_MITRES_6_012S18_L24AS.pdf#page=4)　Lecture 24 の n-step transition probabilities。

[索引に戻る](index.md)

## MC-KN-000032

**有限無向グラフの握手補題と奇数次数の頂点**　グラフ理論 · `centrality`

[登録と反例](MC-KN-000032.md) · [証明](../proofs/MC-KN-000032.md) · [接続データ](connections/MC-KN-000032.json)

[構造を把握する](problems/structure.md) · [論理的矛盾を検出する](problems/logic.md) · [関係性を測定する](problems/relation.md)

- 前提　[有限集合の和と包除原理](relations.md#mc-kn-000008)　有限集合の要素数を異なる分割で数える。
- 関連　[有向グラフの探索・連結性・Bellman–Ford法とFloyd–Warshall法](relations.md#mc-alg-000002)
- 関連　[有限マルコフ連鎖の多段推移](relations.md#mc-kn-000031)
- 出典　[Mathematics for Computer Science, 18 May 2015](https://www.ocw.mit.edu/courses/6-042j-mathematics-for-computer-science-spring-2015/mit6_042js15_textbook2.pdf)　補題11.2.1。次数和から奇数次数の個数を導く。

[索引に戻る](index.md)

## MC-KN-000033

**逆三角不等式と基準点までの距離の変動**　距離空間 · 理論のみ

[登録と反例](MC-KN-000033.md) · [証明](../proofs/MC-KN-000033.md) · [接続データ](connections/MC-KN-000033.json)

[関係性を測定する](problems/relation.md) · [抽象空間を構築する](problems/space.md)

- 導出元　[距離の公理と擬距離・ユークリッド距離・マンハッタン距離・ミンコフスキー距離](relations.md#mc-kn-000007)　距離公理のうち三角不等式と対称性を使う。
- 出典　[Basic Analysis I, version 5.4 (2021-06-08)](https://live.ocw.mit.edu/courses/18-100a-real-analysis-fall-2020/mit18_100af20_basic_analysis.pdf)　定義7.1.1 の距離公理と §1.3 の実数の逆三角不等式。距離関数への拡張は独自導出。

[索引に戻る](index.md)

## MC-KN-000034

**距離から生成される位相と開集合の公理**　位相数学 · 理論のみ

[登録と反例](MC-KN-000034.md) · [証明](../proofs/MC-KN-000034.md) · [接続データ](connections/MC-KN-000034.json)

[抽象空間を構築する](problems/space.md) · [論理的矛盾を検出する](problems/logic.md)

- 前提　[有限集合の和と包除原理](relations.md#mc-kn-000008)　和集合と共通部分の所属条件を使う。
- 導出元　[距離の公理と擬距離・ユークリッド距離・マンハッタン距離・ミンコフスキー距離](relations.md#mc-kn-000007)　三角不等式で開球の開性を示す。
- 導出元　[実数の上限公理とアルキメデス性](relations.md#mc-kn-000010)　無限共通部分の反例で 1/n が任意の正数より小さくなる。
- これを前提とする項目　[凸最小化における局所解の大域性](relations.md#mc-kn-000035)　集合内の局所近傍を開球で表す。
- 出典　[Basic Analysis I, version 5.4 (2021-06-08)](https://live.ocw.mit.edu/courses/18-100a-real-analysis-fall-2020/mit18_100af20_basic_analysis.pdf)　§7.2、命題7.2.6 と例7.2.7。開球の開性も検証。

[索引に戻る](index.md)

## MC-KN-000035

**凸最小化における局所解の大域性**　数理最適化 · `constrained`

[登録と反例](MC-KN-000035.md) · [証明](../proofs/MC-KN-000035.md) · [接続データ](connections/MC-KN-000035.json)

[最適解を求める](problems/optimum.md)

- 前提　[距離から生成される位相と開集合の公理](relations.md#mc-kn-000034)　集合内の局所近傍を開球で表す。
- 導出元　[目的関数と制約・凸性・線形計画法・二次目的の勾配降下法](relations.md#mc-kn-000006)　定義の凸結合不等式を局所最小点と改善候補に使う。
- 関連　[線形写像の階数・零化次数定理](relations.md#mc-kn-000015)
- 出典　[Convex Optimization](https://web.stanford.edu/~boyd/cvxbook/bv_cvxbook.pdf#page=152)　§4.2.2 Local and global optima。実行可能集合上での主張を使う。

[索引に戻る](index.md)

## MC-KN-000036

**二人零和ゲームの純粋戦略と鞍点**　ゲーム理論 · `game`

[登録と反例](MC-KN-000036.md) · [証明](../proofs/MC-KN-000036.md) · [接続データ](connections/MC-KN-000036.json)

[最適解を求める](problems/optimum.md) · [構造を把握する](problems/structure.md)

- 前提　[半順序集合の最小元の一意性](relations.md#mc-kn-000013)　有限個の実数の最小元・最大元で行と列を比較する。
- 関連　[目的関数と制約・凸性・線形計画法・二次目的の勾配降下法](relations.md#mc-kn-000006)
- 出典　[Game Theory, Alive](https://homes.cs.washington.edu/~karlin/GameTheoryBook.pdf#page=48)　定義2.4.1。有限行列での最大最小値の一致条件を導出。

[索引に戻る](index.md)

## MC-KN-000037

**一次元線形反復の固定点と安定性**　力学系 · `dynamics`

[登録と反例](MC-KN-000037.md) · [証明](../proofs/MC-KN-000037.md) · [接続データ](connections/MC-KN-000037.json)

[変化を分析する](problems/change.md)

- 導出元　[数学的帰納法と連続する整数の和](relations.md#mc-kn-000012)　一段の更新を n 回の式にする。
- 導出元　[実等比級数の収束条件と残差](relations.md#mc-kn-000022)　収束証明で用いた公比のべきの極限を再利用する。
- 関連　[定係数の一階線形初期値問題と解の一意性](relations.md#mc-kn-000024)
- 関連　[有限マルコフ連鎖の多段推移](relations.md#mc-kn-000031)
- 関連　[目的関数と制約・凸性・線形計画法・二次目的の勾配降下法](relations.md#mc-kn-000006)
- 出典　[Introduction to Dynamical Systems](https://www.math.ucdavis.edu/~hunter/m207/m207.pdf)　§1.6、式 (1.15)–(1.16)。一次元への制限と境界分類は直接導出。

[索引に戻る](index.md)

## MC-MOD-000001

**対角二次ポテンシャルによる概念的地形**　多変数解析 · `quadratic_potential`

[登録と反例](MC-MOD-000001.md) · [証明](../proofs/MC-MOD-000001.md) · [接続データ](connections/MC-MOD-000001.json)

[変化を分析する](problems/change.md) · [抽象空間を構築する](problems/space.md) · [最適解を求める](problems/optimum.md)

- より一般の知識　[多項式の微分・勾配・ヘッセ行列・テイラー展開と極値判定](relations.md#mc-kn-000004)　勾配・ヘッセ行列は対角二次多項式の場合に限定。
- この内容を一般化する知識　[目的関数と制約・凸性・線形計画法・二次目的の勾配降下法](relations.md#mc-kn-000006)　二次目的で Q=diag(w), c=−Qa とすると定数差を除き対角地形。
- 関連　[Cauchy–Schwarz不等式（実数有限次元）](relations.md#mc-kn-000001)
- 出典　[MathCat 対角二次ポテンシャルの導出](https://github.com/kiinoneko/MathCat/blob/main/proofs/MC-MOD-000001.md)　内部導出 MC-MOD-000001。現実の適合性は未検証。

[索引に戻る](index.md)
