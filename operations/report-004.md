# MathCat 拡充報告書 第004号

2026-12-15（日本時間）。基点は [main c72c896](https://github.com/kiinoneko/MathCat/commit/c72c8969f68fba03fbf227ee80797334feb84481)。第001〜003号の登録39件・計算9手法・既存52テストを確認し、作業ブランチ `directive-004` で段階的に検証した。main への統合は別判断とする。

**既存39件のうち23件に計算機能があり、16件は理論専用。** 第003号の14件を同一IDで実装形式に移行し、手計算例は証明ファイルに残した。既存の計算手法にも操作を追加した。知識件数、method 数、個々の操作数は区別する。各IDの数式・導出・出典・検査記録は[手法別仕様](../interfaces/applied.md)、検査の累積件数は[進捗](progress.md)から参照できる。

## 分野別に提供する範囲

| 群 | 手法と解釈 | 限界・引き継ぎ |
|---|---|---|
| 1 線形代数 | 既存の長方形演算を継承。linear_system で厳密階数・核・解分類。linear で実正方行列の複素固有対、対称・一般分解と条件数。least_squares で薄いSVD、射影、最小ノルム解 | 閾値で特異方向を落とす。固有基底が不安定なら逆を返さない。015 |
| 2 微積分・数値解析 | differential でアフィン合成の三関数の勾配・ヤコビ・ヘッセ、差分とテイラー剰余。integral で記号積分と台形則。calculus で多項式の零点・補間 | 任意の式は受け付けない。残差と根の誤差を区別。015 |
| 3 微分方程式・力学系 | initial_value で定係数アフィンの一階・連立初期値問題をEuler法または古典RK4法で時系列化。dynamics で一次元の離散・連続固定点、平衡点、安定性 | 固定刻みで硬い系の安定性は保証しない。015 |
| 4 確率・統計 | distribution で二項・ポアソン・正規・指数分布。sample で標本平均・不偏分散、正規一標本の両側t区間と検定、単回帰・重回帰と残差・てこ比等。monte_carlo でベルヌーイ試行と誤差上界 | 依存標本や因果推論への流用不可。016 |
| 5 グラフ | centrality で次数・媒介・近接・固有ベクトル中心性、PageRank、密度・局所クラスタリング。networks で木、流れ、カット、負閉路影響と最短路復元、辺数制約付き歩道 | 中心性は単純無向で重みを無視。負閉路の影響は単一始点。017 |
| 6 最適化 | optimization で自由変数のLP、整数・混合整数、連続LPの感度、射影勾配、有限候補の多目的選択。constrained で線形等式制約付き正定値二次目的・乗数・感度 | 非線形最適化は凸二次に限定。実行不能・非有界・上限・判別不能を分ける。018 |
| 7 ゲーム | game で二利得表の支配戦略、純粋ナッシュ均衡、パレート効率。二人零和なら混合ミニマックスと保証値の差 | 有限零和での存在は戦略の一意性や行動予測を意味しない。018 |
| 8 情報 | information でシャノン・同時・条件付きエントロピー、相互情報量、平均情報利得、方向付きKL | 有限離散、ビット単位。無限大と零を区別。019 |
| 9 確率過程 | markov で有限行列の多段遷移、吸収状態、閉類別の定常分布とシード付きランダムウォーク | 時間一様。定常分布が一つでも周期性により収束しない場合がある。019 |

## 依頼方法と概念地形への接続

[目的別索引](../knowledge/index.md)は手法名なしで選べる。例えば「変化を分析する」で時間が連続か、離散か、確率的かを決める。入力と仮定は [JSON依頼例](../interfaces/examples/markov.request.json) のように書く。外部入力は実行せず、固定した関数名・配列・数値だけを解釈する。

多次元の状態・尺度には linear と metrics、近さの比較には距離、局所構造には quadratic_potential、calculus、differential の値・勾配・曲率を使える。勾配の負をベクトル場とする選択にはモデル側の根拠が要る。停留点の局所分類と、凸性などから保証される大域最小を区別する。時間推移には第3・9群、不確実性には第4・8群、関係網と回数制約付き経路には第5群、複数主体の戦略には第7群を使える。[統合・校正は第005号の課題](issues.md)とした。

## 検証と再開

[再現手順](../README.md)で Python 3.12.14 の91テスト、登録39件の参照とハッシュ、表示・索引、旧CLI出力照合を検査。既知解、独立な公式・再構成・残差、刻み半減、境界・不正入力、シード再現を利用した。追加例のうち25通りはサービスを通じて分岐・出力・知識IDを検査した。依存版とライセンスは[依存判断](../implementations/dependencies.md)を参照。

数学的条件と導出はAIによる自己点検であり、独立査読・形式証明・実証は未実施。既存出典の参照範囲は各対応票の箇所に限る。追加した導出と数値検算を外部資料の認定と混同しない。数値計算には丸め・桁落ち・反復上限がある。適用範囲外の拡張は[課題015〜021](issues.md)に残した。

機能と契約の最終検証点は `75b27c4`。中断時は該当ブランチの最新の合格コミットを照合し、作業ツリーの既存差分を保持して再開する。未着手の項目は台帳の再開条件ごとに分割する。

## 各段階のGitHub Actions

| コミット | 段階 | Python 3.11・3.12 |
|---|---|---|
| [ebd14fe](https://github.com/kiinoneko/MathCat/commit/ebd14fed8f691e4f115add2765db047da361fbac) | 階数と特異系の解分類 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49344870048) |
| [d316f6b](https://github.com/kiinoneko/MathCat/commit/d316f6ba684af6400a1672cdc78130ed531b0248) | 薄いSVD・最小二乗・直交射影 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49345085520) |
| [8ac8d81](https://github.com/kiinoneko/MathCat/commit/8ac8d81ddb33d5c65f07e449b6d00baf73c09d8b) | 実対称固有値分解・条件数 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49345219110) |
| [e94525c](https://github.com/kiinoneko/MathCat/commit/e94525cf10af2cf200ce15c8700516b0aa8ca62e) | 標本平均・不偏分散と両側t推測 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49345405345) |
| [c6f1e3e](https://github.com/kiinoneko/MathCat/commit/c6f1e3e6ea7de00105a07399765ec5db216f7ac5) | 二項分布と3分布の質量・密度・累積確率 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49345530037) |
| [9381416](https://github.com/kiinoneko/MathCat/commit/938141697301a58d2cabdce0dd3d806e761e0146) | 単回帰・重回帰と診断 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49345621630) |
| [4e073f8](https://github.com/kiinoneko/MathCat/commit/4e073f8683b7e33cf09b26c4cfff354c5cf00517) | ベルヌーイ型モンテカルロと推定誤差 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49345727759) |
| [d9e6b84](https://github.com/kiinoneko/MathCat/commit/d9e6b84aa487e79aef40eb8a3c6a84c3fddb54cb) | 次数中心性・密度・局所クラスタリング | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49345834961) |
| [f78fec8](https://github.com/kiinoneko/MathCat/commit/f78fec84a6eb6ed8af931706f96112a5f844f6f0) | 媒介・近接中心性 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49345927841) |
| [ebd9b78](https://github.com/kiinoneko/MathCat/commit/ebd9b780331ba95caf50c1d01380dcc82db58688) | 固有ベクトル中心性とPageRank | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49346010682) |
| [ed4d2f0](https://github.com/kiinoneko/MathCat/commit/ed4d2f0584476ed0b32eb2003939f85820e7cda7) | 負閉路の影響範囲と最短経路復元 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49346129439) |
| [f11e1d9](https://github.com/kiinoneko/MathCat/commit/f11e1d9161d1d4693cf7b9c21a106c1a2f34128f) | 最小全域木と最大流・最小カット | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49346240871) |
| [65245d7](https://github.com/kiinoneko/MathCat/commit/65245d7b2b6ce2cad14a5a08b55b3e582e8700ad) | 線形計画・整数計画・混合整数計画 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49346386448) |
| [cb45895](https://github.com/kiinoneko/MathCat/commit/cb4589563e9a807041b5b1d98122b3a282895cce) | 等式制約付き凸二次最小化・ラグランジュ乗数・感度 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49346472936) |
| [bb275a1](https://github.com/kiinoneko/MathCat/commit/bb275a190f463af8c235954fd44768a59c5393fe) | 箱制約への射影勾配降下 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49346547949) |
| [00bd417](https://github.com/kiinoneko/MathCat/commit/00bd4178338b46a2a3e97b5984770853a270e3e5) | 有限候補の多目的選択とパレート判定 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49346666320) |
| [73caa4c](https://github.com/kiinoneko/MathCat/commit/73caa4c3e9c85eee73d6076c73499a7de2c16565) | 非多項式の勾配・ヤコビ行列・ヘッセ行列 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49346774160) |
| [1ff9fe5](https://github.com/kiinoneko/MathCat/commit/1ff9fe51b153275284a89051cfb1a24ce52928cc) | 記号積分・台形則・打切り誤差 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49346856644) |
| [585e5f1](https://github.com/kiinoneko/MathCat/commit/585e5f10a838f29a8c860f4575542150c6790faf) | テイラー展開・剰余評価・数値微分 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49346970398) |
| [dde4bf8](https://github.com/kiinoneko/MathCat/commit/dde4bf8f43591091d1db643c0394b74694d3c64b) | 一変数補間とニュートン法 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49347102909) |
| [39ced9b](https://github.com/kiinoneko/MathCat/commit/39ced9b1d00d5ec5deb5e85ddfe487abafaa8243) | 線形初期値問題のEuler法・古典RK4法 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49347185957) |
| [47a5c42](https://github.com/kiinoneko/MathCat/commit/47a5c423d8a07dab25a37e54d82218bf54e678b4) | 離散反復・連続平衡・局所安定性 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49347320391) |
| [45185f9](https://github.com/kiinoneko/MathCat/commit/45185f9fa9df066450bccc305519522f1694395a) | 支配戦略・純粋ナッシュ均衡・パレート効率 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49347444114) |
| [b6b9208](https://github.com/kiinoneko/MathCat/commit/b6b9208e4ffd6c7a2e032dd337ac32b43400a68c) | 二人零和混合戦略とミニマックス | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49347536265) |
| [676f1a6](https://github.com/kiinoneko/MathCat/commit/676f1a6846f8f0f418821375c5056b7b33f5b718) | シャノン・同時・条件付きエントロピー | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49347633994) |
| [37fb8c0](https://github.com/kiinoneko/MathCat/commit/37fb8c027d0478123608d7ecee317ba708d2c717) | 相互情報量・情報利得とKLダイバージェンス | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49347724487) |
| [b76f67d](https://github.com/kiinoneko/MathCat/commit/b76f67d2d08de89a676919f0827950d35e081692) | 有限推移行列・多段分布と吸収状態 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49347879638) |
| [2522b52](https://github.com/kiinoneko/MathCat/commit/2522b52b19f5eacce38e86a3066b7312c693a350) | 定常分布・ランダムウォーク・状態遷移シミュレーション | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49347977720) |
| [db62c8c](https://github.com/kiinoneko/MathCat/commit/db62c8ceb96bfbe11383be8b8b21f8a2d63bbb2d) | 一般実正方行列の複素固有対と分解 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49348149890) |
| [e2afa3f](https://github.com/kiinoneko/MathCat/commit/e2afa3fe2436e242d7396611c04f04430c0b751e) | 辺数制約下の最小費用経路 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49348261907) |
| [75b27c4](https://github.com/kiinoneko/MathCat/commit/75b27c420f2328ea6f8492f3c4bd5d39c5c05af8) | 入力分岐と適用条件の整合検査 | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49348628820) |
