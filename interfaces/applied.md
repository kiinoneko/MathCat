# 応用数学の依頼仕様

[依頼例](examples/dijkstra.request.json)の method と data を置換し、context に自分の仮定・単位・目的・データ由来を書く。各節の括弧内が method。コード行は data のキーと型で、? は省略可。v は非空実ベクトル、m は非空実行列（行の配列）、f は有限実数、i は整数、s は文字列、g は有向隣接辞書、b は真偽値。列挙値は / で区切る。入力は数値のみを数として受け付ける。関数名は method と同じ。出力・例はリンク先の正本を参照。

再現は [README](../README.md) の全検査を使用。返却値の丸めと測定誤差は別に扱い、前提をデータが満たすかは利用側で確認する。小規模の参照実装であり、巨大配列や高ビット長の処理時間・メモリは保証しない。

## 階数と特異系の解分類（linear_system）

[MC-KN-000015](../knowledge/MC-KN-000015.md) · [導出](../proofs/MC-KN-000015.md) · [検査](../verification/records/MC-VER-000015.json)

`a:m b:v`

行数と右辺長を一致させる。rank と nullity は階数と核次元。status は unique / infinite / inconsistent。全解は particular に kernel の任意の線形結合を加えたもの。解なしでは particular は null。

有理数による厳密計算。浮動小数点の微小なずれでも厳密階数は変わる。 近似データには特異値による判断。

## 薄いSVD・最小二乗・直交射影（least_squares）

[MC-KN-000016](../knowledge/MC-KN-000016.md) · [導出](../proofs/MC-KN-000016.md) · [検査](../verification/records/MC-VER-000016.json)

`a:m b:v`

行数と b の長さは同じ。u, singular, vt が薄い分解。cutoff = 最大次元×機械イプシロン×最大特異値を超える rank 個に限り、最小ノルム解 solution、射影 projection、残差2ノルム residual を返す。

NumPy float64 の近似。各次元512以下。打切り後の部分空間で解く。 厳密な整合性には linear_system。

## 実対称固有値分解・条件数（linear）

[MC-KN-000002](../knowledge/MC-KN-000002.md) · [導出](../proofs/MC-KN-000002.md) · [検査](../verification/records/MC-VER-000002.json)

`op:symmetric_eigen/condition a:m`

symmetric_eigen は実対称行列に限り固有値 values、列固有ベクトル vectors、AQ−QΛ の Frobenius 残差 residual を返す。condition は長方形も可。2ノルム条件数を返し、least_squares と同じ閾値で数値的に階数不足なら null。

symmetric_eigen と condition は float64 近似。各次元512以下。重根の基底は一意でない。 一般の実行列にはSVDで伸縮を調べる。

## 標本平均・不偏分散と両側t推測（sample）

[MC-KN-000027](../knowledge/MC-KN-000027.md) · [導出](../proofs/MC-KN-000027.md) · [検査](../verification/records/MC-VER-000027.json)

`x:v null_mean?:f confidence?:f`

n, mean, variance を返す。独立同分布の正規母集団・正の分散を仮定し標本分散が正なら、帰無平均と信頼係数（0と1の間）を両方指定。標準誤差、両側区間 interval、t統計量 statistic、両側 p_value、p値が有意水準を下回るか reject を返す。

標本要約は有理数、推測はSciPy float64。信頼係数は反復抽出時の被覆率。p値は帰無仮説の確率ではない。 分布仮定を置けない標本比率には誤差上界を検討。

## 二項分布と3分布の質量・密度・累積確率（distribution）

[MC-KN-000028](../knowledge/MC-KN-000028.md) · [導出](../proofs/MC-KN-000028.md) · [検査](../verification/records/MC-VER-000028.json)

`model:binomial/poisson/normal/exponential x:f n?:i p?:f rate?:f mean?:f sd?:f`

binomial は n（0〜千万）と p（0〜1）、poisson は非負 rate（区間平均）、normal は mean と正の sd、exponential は正の rate。指定分布の引数だけを与える。cdf は x 以下の確率、離散なら mass、連続なら density も返す。

SciPy float64。密度は点確率ではない。極端な裾で0や1に丸まる。 観測からの推定には sample。

## 単回帰・重回帰と診断（sample）

[MC-KN-000027](../knowledge/MC-KN-000027.md) · [導出](../proofs/MC-KN-000027.md) · [検査](../verification/records/MC-VER-000027.json)

`x:v design:m`

x は応答、design は切片を除く説明変数（観測ごとに1行）。切片を自動追加し列独立・残差自由度正を要求。coefficients は切片から順に係数、残差 residuals、てこ比 leverage、条件数 condition、決定係数 r2（定数応答は null）を返す。

回帰はNumPy float64。最大1万行128変数。因果や外挿性能は保証しない。回帰の計算自体には正規性不要。 共線性があれば least_squares で最小ノルム解を検討。

## ベルヌーイ型モンテカルロと推定誤差（monte_carlo）

[MC-KN-000029](../knowledge/MC-KN-000029.md) · [導出](../proofs/MC-KN-000029.md) · [検査](../verification/records/MC-VER-000029.json)

`p:f n:i seed:i epsilon:f`

確率 p、試行数 n（1〜百万）、符号なし64ビット種、正の許容誤差。hits は成功数、estimate は比率、standard_error は理論標準誤差、bound は絶対誤差が許容値以上となる確率の理論上界。

PCG64とfloat64による確率的近似。独立試行モデルの上界で、特定の擬似乱数列への保証ではない。 既知の成功確率なら二項分布で直接評価。

## 次数中心性・密度・局所クラスタリング（centrality）

[MC-KN-000032](../knowledge/MC-KN-000032.md) · [導出](../proofs/MC-KN-000032.md) · [検査](../verification/records/MC-VER-000032.json)

`graph:g`

2〜250点、自己辺なし、各辺を双方向に記載。数値重みは無視。degree は次数、centrality は次数中心性、density は全体密度、clustering は隣人間の辺密度（次数2未満は0）。

有理数による厳密計算。重み付き・有向指標には使わない。 到達可能性なら networks。

## 媒介・近接中心性（centrality）

[MC-KN-000032](../knowledge/MC-KN-000032.md) · [導出](../proofs/MC-KN-000032.md) · [検査](../verification/records/MC-VER-000032.json)

`op:paths graph:g`

同じ単純無向グラフで betweenness は端点を除いた順序付き対で規格化（2点なら0）。closeness は到達割合で補正。孤立点はともに0。

有理数による厳密計算。重みは無視。最短路が複数なら等分。 負の重みを含む距離は networks で別途算出。

## 固有ベクトル中心性とPageRank（centrality）

[MC-KN-000032](../knowledge/MC-KN-000032.md) · [導出](../proofs/MC-KN-000032.md) · [検査](../verification/records/MC-VER-000032.json)

`op:spectral graph:g`

単純無向の隣接行列で eigenvector は連結時の単位主固有ベクトル（非連結は null）。pagerank は減衰率0.85、一様再出発、孤立点から一様遷移。

spectral はNumPy float64。密行列の直接法。順位は因果的な影響力を意味しない。 直接の接続数だけなら次数中心性。

## 負閉路の影響範囲と最短経路復元（networks）

[MC-ALG-000002](../knowledge/MC-ALG-000002.md) · [導出](../proofs/MC-ALG-000002.md) · [検査](../verification/records/MC-VER-000003.json)

`op:routes graph:g source:s`

始点 source と250点以下のグラフ。paths は有限な宛先ごとに最短路を一つ、unbounded は下限なしの頂点、distances は距離（未到達・下限なしは null）。

有理数による厳密計算。同率経路の列挙はしない。 非負辺なら dijkstra。

## 最小全域木と最大流・最小カット（networks）

[MC-ALG-000002](../knowledge/MC-ALG-000002.md) · [導出](../proofs/MC-ALG-000002.md) · [検査](../verification/records/MC-VER-000003.json)

`op:tree/flow graph:g source?:s sink?:s`

150頂点以下。tree は自己辺なし対称重みの連結グラフだけで、edges（両端と重み）と総 weight を返す。flow は非負容量と異なる source, sink が必須。value は最大流量、flow は反対流を相殺した辺流量、source_side は最小カットの始点側。

有理数による厳密計算。tree に端点指定は不可。flow は単一品種。 費用と流量を同時に扱うなら線形計画を検討。

## 線形計画・整数計画・混合整数計画（optimization）

[MC-KN-000006](../knowledge/MC-KN-000006.md) · [導出](../proofs/MC-KN-000006.md) · [検査](../verification/records/MC-VER-000006.json)

`op:program c:v a:m b:v integer:v`

各変数は自由。integer の1が整数、0が連続。Ax≤b の行で上下限も表し、等式は正負2行。status が optimal の時だけ minimum, point と右辺感度 marginal（整数ありは null）。他は infeasible, unbounded, limit, unknown（判別不能）。

program はSciPy HiGHS float64。各次元300以下、非零係数の絶対値は1e−8〜1e10。5秒上限。制約・整数違反が1e−6超なら unknown。ソルバー判定は厳密証明ではなく、感度は基底変更をまたぐ保証なし。 小規模有限箱の厳密計算には lp。

## 等式制約付き凸二次最小化・ラグランジュ乗数・感度（constrained）

[MC-KN-000035](../knowledge/MC-KN-000035.md) · [導出](../proofs/MC-KN-000035.md) · [検査](../verification/records/MC-VER-000035.json)

`q:m c:v a:m b:v`

正定値対称 Q、行独立な A について Ax=b の下で xᵀQx/2+cᵀx を最小化。最適点 point、minimum、乗数 multipliers と右辺微分 sensitivity を返す。

有理数による厳密計算。各次元24以下。一般非凸問題や従属制約は対象外。 線形目的には optimization の program。

## 箱制約への射影勾配降下（optimization）

[MC-KN-000006](../knowledge/MC-KN-000006.md) · [導出](../proofs/MC-KN-000006.md) · [検査](../verification/records/MC-VER-000006.json)

`op:projected q:m c:v x:v lower:v upper:v iterations:i`

正定値対称 Q の二次目的。箱内の初期点 x、上下限、更新上限0〜100を指定。point, value, gradient, iterations と stop（固定点なら optimal、途中なら limit）を返す。

有理数による厳密計算。24変数以下。制約境界では最適でも勾配が零とは限らない。 線形等式なら constrained。

## 有限候補の多目的選択とパレート判定（optimization）

[MC-KN-000006](../knowledge/MC-KN-000006.md) · [導出](../proofs/MC-KN-000006.md) · [検査](../verification/records/MC-VER-000006.json)

`op:pareto costs:m weights:v`

costs は行が候補、列が最小化する目的。weights は全て正。efficient は非支配行、selected は重み付き合計 scores が最小の行。添字は0始まりで同値を保持。

有理数による厳密計算。300候補以下。選好重みの根拠と単位調整は依頼元で確認する。 連続な線形目的の加重和なら program。

## 非多項式の勾配・ヤコビ行列・ヘッセ行列（differential）

[MC-KN-000023](../knowledge/MC-KN-000023.md) · [導出](../proofs/MC-KN-000023.md) · [検査](../verification/records/MC-VER-000023.json)

`function:sin/cos/exp a:m b:v point:v`

点 point で Ax+b の各成分に同じ sin, cos, exp を適用。values が値、jacobian の各行が成分勾配、hessians が各成分の二階微分。

SymPyの記号式を表示用に返す。各次元12以下。角度はラジアン。任意の式は受理しない。 多項式なら calculus。

## 記号積分・台形則・打切り誤差（integral）

[MC-KN-000021](../knowledge/MC-KN-000021.md) · [導出](../proofs/MC-KN-000021.md) · [検査](../verification/records/MC-VER-000021.json)

`function:sin/cos/exp a:f b:f steps:i`

sin, cos, exp、−100≤a<b≤100、等分数 steps は1〜10万。primitive は原始関数の一つ、exact は定積分、estimate は台形近似、error は厳密式の数値化との差の絶対値、truncation_bound は理論上界の近似。

原始関数は記号計算、台形則はfloat64。丸め誤差を上界に含めない。 原始関数の両端差で照合。

## テイラー展開・剰余評価・数値微分（differential）

[MC-KN-000023](../knowledge/MC-KN-000023.md) · [導出](../proofs/MC-KN-000023.md) · [検査](../verification/records/MC-VER-000023.json)

`op:local function:sin/cos/exp center:f target:f order:i h:f`

中心と評価点は絶対値50以下、次数0〜16、差分幅は0より大きく50以下。coefficients は中心からの増分の昇べき係数、remainder_bound は評価点での絶対剰余上界。derivative は中心差分、difference は記号微分の数値との差。

local の差分はfloat64。小さ過ぎる差分幅で桁落ち。剰余上界は差分の誤差を表さない。 導関数の式はアフィン合成のヤコビ行列でも得られる。

## 一変数補間とニュートン法（calculus）

[MC-KN-000004](../knowledge/MC-KN-000004.md) · [導出](../proofs/MC-KN-000004.md) · [検査](../verification/records/MC-VER-000004.json)

`op:interpolate/newton nodes?:v values?:v target?:f coefficients?:v initial?:f tolerance?:f iterations?:i`

interpolate は異なる nodes（30点以下）、対応する values、target のみで補間値 value を返す。newton は昇べき coefficients（30次以下）、initial、絶対残差 tolerance（0と1の間）、iterations（0〜100）のみ。点 point、残差 residual、回数、stop（residual, zero_derivative, limit）を返す。

補間は有理数、newton はfloat64。補間は外挿精度を保証しない。小さな残差は根への近さを保証せず、初期値で発散し得る。 符号変化のある連続区間なら二分法を検討。

## 線形初期値問題のEuler法・古典RK4法（initial_value）

[MC-KN-000024](../knowledge/MC-KN-000024.md) · [導出](../proofs/MC-KN-000024.md) · [検査](../verification/records/MC-VER-000024.json)

`scheme:euler/rk4 a:m b:v initial:v h:f steps:i`

定係数 y′=Ay+b。時刻0の initial、正の刻み h、0〜5000ステップ。times と states は初期値を含む。1変数でも行列とベクトルで渡す。

float64 の固定刻み近似。32次元以下。固定刻み陽解法で硬い系の安定性や長時間精度は保証しない。 一次元斉次なら指数関数の厳密解。

## 離散反復・連続平衡・局所安定性（dynamics）

[MC-KN-000037](../knowledge/MC-KN-000037.md) · [導出](../proofs/MC-KN-000037.md) · [検査](../verification/records/MC-VER-000037.json)

`mode:discrete/continuous rate:f offset:f initial:f steps:i`

一次元で rate=r, offset=b とし、離散更新または連続変化率を rx+b とする。states は initial から整数時刻0〜steps（最大100）。equilibria は unique, all, none、point は一意時のみ。stability は asymptotic, neutral（安定だが漸近安定でない）, unstable、平衡なしなら null。

有理数または記号指数式。定係数の自律系。巨大分数では桁数制限あり。 連立系の軌道は initial_value。

## 支配戦略・純粋ナッシュ均衡・パレート効率（game）

[MC-KN-000036](../knowledge/MC-KN-000036.md) · [導出](../proofs/MC-KN-000036.md) · [検査](../verification/records/MC-VER-000036.json)

`row:m column:m`

同じ形の二つの利得表で両者とも自分の値を最大化。dominant_rows, dominant_columns は常に最適な戦略（同率可）。pure_nash は相互最適応答、efficient は純粋結果間の非支配組。添字は0始まり。

有理数による厳密計算。400組まで。空リストは純粋均衡なし。複数解もあり得る。均衡は現実の行動予測ではない。 零和なら行利得の負を列利得にする。

## 二人零和混合戦略とミニマックス（game）

[MC-KN-000036](../knowledge/MC-KN-000036.md) · [導出](../proofs/MC-KN-000036.md) · [検査](../verification/records/MC-VER-000036.json)

`op:minimax row:m`

行利得のみを指定し列利得はその負。status=approximate のとき row と column は確率ベクトル、value は行期待利得、gap は双方の保証値の差の絶対値。求解失敗・差が1e−7超は unresolved。

minimax はSciPy HiGHS float64。絶対利得1e8以下、400組まで。有限零和では混合均衡が存在し値は一意だが戦略の一意性や現実の選択は保証しない。 純粋戦略なら二表で全列挙。

## シャノン・同時・条件付きエントロピー（information）

[MC-KN-000030](../knowledge/MC-KN-000030.md) · [導出](../proofs/MC-KN-000030.md) · [検査](../verification/records/MC-VER-000030.json)

`joint:m`

行 X・列 Y の同時確率表。周辺 x, y、同時 joint、条件付き x_given_y, y_given_x をビットで返す。一変数なら1列にする。

底2、float64 近似。10万要素以下、非負で総和と1の差が1e−12以下なら正規化。差の丸めで微小負値があり得る。 数値の散らばりには分散。

## 相互情報量・情報利得とKLダイバージェンス（information）

[MC-KN-000030](../knowledge/MC-KN-000030.md) · [導出](../proofs/MC-KN-000030.md) · [検査](../verification/records/MC-VER-000030.json)

`op:kl p:v q:v`

joint 形式の出力に mutual と information_gain（Y を知るときの X の平均情報利得）を含む。別形式 op=kl は同じ順で並ぶ二つの確率ベクトルを比較。P が正で Q が零の点があれば infinite=true, bits=null。

KL は底2のfloat64。KL は非対称で距離ではない。情報利得は因果を示さない。 対称な比較には両分布の平均へのKLの平均を検討。

## 有限推移行列・多段分布と吸収状態（markov）

[MC-KN-000031](../knowledge/MC-KN-000031.md) · [導出](../proofs/MC-KN-000031.md) · [検査](../verification/records/MC-VER-000031.json)

`transition:m initial:v steps:i`

16状態以下。transition は非負の正方行列、initial は分布。行と初期分布は総和が1から1e−12以内なら規格化。steps は0〜100。power は行列べき、distribution は推移後の分布、absorbing は吸収状態の0始まり番号。

規格化後は有理数計算。分数が大きい場合は文字列変換上限あり。吸収状態が存在しても必ず吸収されるとは限らない。 履歴が効く場合は状態を拡張する。

## 定常分布・ランダムウォーク・状態遷移シミュレーション（markov）

[MC-KN-000031](../knowledge/MC-KN-000031.md) · [導出](../proofs/MC-KN-000031.md) · [検査](../verification/records/MC-VER-000031.json)

`op:walk transition:m start:i steps:i seed:i`

同じ推移行列、0始まりの開始番号 start、0〜1万段、符号なし64ビット種。stationary は閉じた通信類ごとの極端な定常分布のリスト、trajectory は初期点を含むランダムウォーク。

定常分布は有理数、経路はPCG64とfloat64。定常分布はリストの任意の凸結合。周期性による非収束や、微小遷移の丸めに注意。 単一試行と比較するには markov の多段分布。

## 一般実正方行列の複素固有対と分解（linear）

[MC-KN-000002](../knowledge/MC-KN-000002.md) · [導出](../proofs/MC-KN-000002.md) · [検査](../verification/records/MC-VER-000002.json)

`op:general_eigen a:m`

256次以下。values と列固有ベクトル vectors は実部 real と虚部 imag に分離。residual は AV−VΛ の Frobenius ノルム。固有ベクトル行列の最小特異値が最大値の√ε倍以下なら inverse は null、それ以外は数値逆行列。

general_eigen はfloat64とcomplex128。小残差でも固有値の前進誤差や対角化可能性は保証できない。重根付近の判定は目安。 対称なら symmetric_eigen、小さい行列なら eigen。

## 辺数制約下の最小費用経路（networks）

[MC-ALG-000002](../knowledge/MC-ALG-000002.md) · [導出](../proofs/MC-ALG-000002.md) · [検査](../verification/records/MC-VER-000003.json)

`op:bounded_route graph:g source:s target:s max_edges:i`

150頂点以下、始点 source から終点 target まで max_edges（0〜200）辺以内。cost と path を返し未到達なら両方 null。負閉路も許す。

有理数による厳密計算。反復頂点を許す歩道。資源量の複数制約は扱わない。 回数制限なしで負閉路を調べるには routes。
