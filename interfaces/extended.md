# 第002号の追加手法

[既存依頼例](examples/dijkstra.request.json)の method と data を置換。封筒は0.1.0。各節の手法名が method、引数は data のキー。各JSON正本の examples に入出力例がある。追加手法の引数・次元・余分なキーは関数側で検査する。配列は非空、行列は行ごとの配列。数は有限int/float、bool不可。二進値を有理数化し、計算値は文字列（根号 sqrt、べき **、虚数単位 I を含み得る。表示用、実行禁止）。個数・添字は整数、判定は真偽値または分類名。大入力の時間・メモリは保証しない。

## linear

op と次の引数を渡す。vectors(x,y) は和・差・内積と各2ノルム。add(a,b) と multiply(a,b) は行列和と積。det(a) は行列式、solve(a,b) は正則系の解（bはベクトル）、eigen(a) は2次以下で複素固有値、代数的重複度と固有空間の基底ベクトル列。基底の規格化・順序は保証しない。

## networks

graph はDijkstraと同形で負辺可。op は adjacency（vertices 順の重み行列、辺なしはnull）、connected（弱・強連結）、bfs / dfs（探索順）、bellman_ford（単一始点距離）、floyd_warshall（全点対距離）。探索と単一始点だけ source を要求。隣接先は受信順で訪問。距離のnullは未到達。対象負閉路はinvalid_input。

## calculus

point は1〜5変数の評価点、terms は [係数, x0の指数, x1の指数, …] の列。指数は非負整数、各項の総次数と打切り次数 order は0〜12。value は関数値、partials は各偏導関数の式（1変数なら導関数）、gradient と hessian は点での値。taylor は増分を変数とする同形式の非零項（係数は文字列、零多項式は空列）。classification は非停留 nonstationary、狭義局所極小 minimum、狭義局所極大 maximum、鞍点 saddle、判定保留 inconclusive。

## probability

op は conditional(joint, given) で共通事象と条件事象の確率から条件付き確率、bayes(prior, likelihood, false_positive) で仮説の事前確率と仮説成立時・不成立時の観測確率から周辺確率と事後確率を計算。moments(x) は同長の y と weights をそれぞれ省略可。重みの既定は等重み。各列の母平均・母分散・標準偏差を配列で、2列なら共分散と相関も返す。零分散時の相関はnull。

## optimization

op は lp(c,a,b,lower,upper) で cᵀx を ax≤b と有限の成分上下限のもとで最小化。a,b を両方空配列にすれば箱のみ。実行可能なら feasible=true と最小値・最適点の一つ、空集合なら feasible=false。上下限の逆転は入力不正。候補の組合せは2000以下。

quadratic(q,c,x) は対称行列 q について xᵀqx/2+cᵀx の値、勾配、凸性を返す。descent(q,c,x,step,iterations) は同じ関数で正定値を要求。正の固定幅は最大絶対行和の逆数以下、更新回数上限は0〜100。返却点・値・勾配・更新回数と停止理由（stationary は勾配零、limit は上限到達）を確認する。

## metrics

op は euclidean(x,y)、manhattan(x,y)、minkowski(x,y,p) のいずれか。任意の weights は各成分の非負重み、既定は全て1。p は1〜32の整数。distance は距離値、separates は全空間での分離性。axioms(table) は有限正方表の非負性・対角零・対称性・三角不等式・異点の分離性を厳密比較し、擬距離と距離の判定も返す。計算量は点数の三乗。丸め許容幅は設けない。
