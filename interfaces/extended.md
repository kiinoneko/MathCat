# 第002号の追加手法

[既存依頼例](examples/dijkstra.request.json)の method と data を置換。封筒は0.1.0。各節の手法名が method、引数は data のキー。各JSON正本の examples に入出力例がある。追加手法の引数・次元・余分なキーは関数側で検査する。配列は非空、行列は行ごとの配列。数は有限int/float、bool不可。二進値を有理数化し、計算値は文字列（根号 sqrt、べき **、虚数単位 I を含み得る。表示用、実行禁止）。個数・添字は整数、判定は真偽値または分類名。大入力の時間・メモリは保証しない。

## linear

op と次の引数を渡す。vectors(x,y) は和・差・内積と各2ノルム。add(a,b) と multiply(a,b) は行列和と積。det(a) は行列式、solve(a,b) は正則系の解（bはベクトル）、eigen(a) は2次以下で複素固有値、代数的重複度と固有空間の基底ベクトル列。基底の規格化・順序は保証しない。

## networks

graph はDijkstraと同形で負辺可。op は adjacency（vertices 順の重み行列、辺なしはnull）、connected（弱・強連結）、bfs / dfs（探索順）、bellman_ford（単一始点距離）、floyd_warshall（全点対距離）。探索と単一始点だけ source を要求。隣接先は受信順で訪問。距離のnullは未到達。対象負閉路はinvalid_input。
