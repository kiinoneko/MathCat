# 第005号 進捗台帳

2026-12-19（日本時間） · [作業ブランチ directive-005](https://github.com/kiinoneko/MathCat/tree/directive-005) · [引継ぎ](handover-005.md)

## 現在地

- **005-A〜J の実装・検査資料を登録**。再開時は先頭と [Actions](https://github.com/kiinoneko/MathCat/actions?query=branch%3Adirective-005) の両ジョブ、未反映の差分を確認する。
- J の検査確定点は a09838729df9e0d2177e466df9a79fd11cdffaef。[統合利用ガイド](../interfaces/integration.md)・[統合検証目録](../verification/catalog-005-J.json)・[第006号への引継書](handover-006.md)。
- I の検査確定点は 90f74e1bdeb5b54ea4b5149a780a5127945668c5。[参照4例・図](../models/decision/README.md)・[検証目録](../verification/catalog-005-I.json)。
- H の検査確定点は 38afd9c4620f00d9063f8db1ed2ef70213f794d4。[参照例・図](../models/uncertainty/README.md)・[検証目録](../verification/catalog-005-H.json)。
- G の検査確定点は 707518e93dfd8e47a6f4921cb2b6de20df9aedd5。[2入力と図](../models/network/README.md)・[検証目録](../verification/catalog-005-G.json)。
- F の実装・検査確定点は `012a61d98c8d1efefd7dd1ae2cd69f19c16efbf7`。[参照図13例](../models/visuals/README.md)・[検証目録](../verification/catalog-005-F.json) を参照。
- 台帳自身を含む最新の SHA は [GitHub の先頭コミット](https://github.com/kiinoneko/MathCat/commits/directive-005/) で確認する。各作業の記録には書き込み後に照合できた確定点を記録する。

| 工程 | 内容 | 状態 |
|---|---|---|
| 005-A | 複合数理モデル標準規格 | 完了 |
| 005-B | 数理機能接続機構 | 完了 |
| 005-C | 静的概念地形 | 完了 |
| 005-D | 動的概念地形 | [限定範囲完了](../models/dynamic-terrain.md) |
| 005-E | 多次元属性分析 | [指定範囲完了](../models/attribute-analysis.md) |
| 005-F | 分布・概念地形可視化 | [指定範囲完了](../models/visualization.md) |
| 005-G | ネットワーク複合分析 | [指定範囲完了](../models/network/README.md) |
| 005-H | 統計・不確実性評価 | [指定範囲完了](../models/uncertainty/README.md) |
| 005-I | 多目的最適化・制約付き意思決定 | [指定範囲完了](../models/decision/README.md) |
| 005-J | 統合検査・外部連携・報告・PR | 資料登録・PR照合先は末尾 |

## 005-A の記録

### A1　基点と継承範囲

[第004号を統合した main](https://github.com/kiinoneko/MathCat/commit/c7491662a7114485cbc28b7087eecf9e675c480e) は指定基準と一致。既存の第005号ブランチ、未コミットの変更、退避された変更は見つからなかった。既存のローカル作業履歴を保持した。Git の取得には環境の認証局証明書を指定した。

作業規程・基本規程・基本仕様、全体の進捗・課題、第004号報告、概念地形仕様、外部連携仕様と応用数学の依頼仕様を確認。Python 3.12.16 で既存91テスト、登録庫39件、表示と索引の再生成照合、Dijkstra 法の出力比較、マルコフ連鎖の3段分布の照合に合格。計算対応23件・理論専用16件、MSC2020 大分類63件、探索目的8種を確認した。

追加は `operations/progress-005.md` と `operations/handover-005.md`。案内を `operations/README.md` に追記。未解決の [MC-ISSUE-020](issues.md) は概念地形の統合・校正と実データでの検証を含むため継続する。

反映済み [2f608e7](https://github.com/kiinoneko/MathCat/commit/2f608e791c61229cc8ee1eff44d255de93a31412) · [自動検査合格](https://github.com/kiinoneko/MathCat/actions/runs/49501757881)

### A2　登録票の構造と記入例

[JSON Schema](../governance/composite-model.schema.json)、[架空の二状態系の記入例](../models/examples/composite-model.json)、[検査コード](../tests/test_composite_model.py)を追加し、この台帳を更新した。Draft 2020-12 のメタスキーマ検査、記入例、根拠区分・証拠不足・未知値・余分なキー・概念地形の項目などを検査。対象テスト8件に合格。記入例は知識の登録件数に含めない。

反映済み [f50d1c8](https://github.com/kiinoneko/MathCat/commit/f50d1c81e918b02b7f9d32132a7f2ecf1c03cec2) · [自動検査合格](https://github.com/kiinoneko/MathCat/actions/runs/49502197953)

### A3　登録時の参照検査

[静的検査](../implementations/composite_model.py)を追加。検査コードと台帳を更新。記入例を新規候補として検査し、対象テスト計15件に合格。知識と提供名の不一致、撤回・証跡欠損、量の重複と参照切れ、手法間の依存循環、非有限値や重複キーの拒否を確認した。計算手法は呼び出さない。

反映済み [a4ff3a7](https://github.com/kiinoneko/MathCat/commit/a4ff3a7771d00574f43c16890b4327d06f42b336) · [自動検査合格](https://github.com/kiinoneko/MathCat/actions/runs/49502443368)

### A4　登録規格と利用手順

[登録規格](../governance/composite-model.md)を追加し、運用案内、専用台帳、引継ぎを更新。必須15項目、知識登録との関係、形式検査と内容審査の分担を記載。第004号の検証対象は変更しない。

既存91件と追加15件の計106テスト、39件の登録検査、表示・索引の再生成照合、既存CLIの2例、記入例の検査に合格。必須15項目の対応表、内部リンク、10工程の掲載を確認。[第004号スナップショット](../verification/catalog-004.json)の169ファイルは SHA-256 がすべて一致。

反映済み [a3e9090](https://github.com/kiinoneko/MathCat/commit/a3e90906377beab586083d3bfc574353582dc380) · [Python 3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/49502847838)

### A5　完了判定

登録規格の必須項目と記入例、誤った登録の拒否、既存成果の保持を確認した。[検証記録](../verification/catalog-005-A.json)を追加し、この台帳を更新。最新の台帳コミットは `git log -1 --format=%H origin/directive-005 -- operations/progress-005.md` で照合できる。

005-A 内に処理不能の項目はない。005-B〜J は未着手。記入例は検査用で、モデルの実行・実証・正式登録は行っていない。外部連携の統合と PR は 005-J に残し、main は変更していない。

## 005-B の記録

2026-12-16。基点は `9c5525e458eb2257b797660a3151a918100e11fb`。第005-A号と第004号のハッシュ8件・169件を照合。既存106テスト、39件の登録と23手法、登録票と参照検査を確認した。main は c749166 のまま。

### B1

計算対応23手法ごとに1操作と搬送対象を指定した。接続テスト4件に合格。全23操作の入出力を既存サービスと照合し、次元、状態数、尺度、単位、確率の異常を拒否した。

対象は `implementations/pipeline/__init__.py`、`implementations/pipeline/contracts.py`、`interfaces/pipeline.schema.json`、`interfaces/pipeline.md`、`tests/test_pipeline_contracts.py` と本台帳。

B1 反映済み [`c8b5316d76b1992d97575a3e66d8a9dede00c330`](https://github.com/kiinoneko/MathCat/commit/c8b5316d76b1992d97575a3e66d8a9dede00c330) · [Python 3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/49654832303)

### B2

有理数、浮動小数、列とベクトル、確率、長さ・時間を検査。対象9テストに合格。1/2 は厳密変換でき、1/3 では絶対許容誤差0の拒否と微小誤差の記録を確認した。

対象は `implementations/pipeline/conversion.py`、`tests/test_pipeline_conversion.py`、`interfaces/pipeline.md` と本台帳。

B2 反映済み [`95ddc5f1fcee42df01fb02864f53936b5d53f5c2`](https://github.com/kiinoneko/MathCat/commit/95ddc5f1fcee42df01fb02864f53936b5d53f5c2) · [Python 3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/49655046430)

### B3

対象14テスト合格。記載順を逆にしたベクトル和から距離計算へ、m から cm に明示換算して搬送した。未定義の出力、循環、未知の手法、暗黙変換、未確定の量を拒否。

対象は `implementations/pipeline/engine.py`、`tests/test_pipeline_engine.py`、`interfaces/pipeline.md` と本台帳。

B3 反映済み [`948eb0e85e414fe21f9f58197d60e9a4711b8b74`](https://github.com/kiinoneko/MathCat/commit/948eb0e85e414fe21f9f58197d60e9a4711b8b74) · [Python 3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/49655322177)

### B4

対象19テスト合格。中間の次元不一致による停止、成功結果保持、独立枝の継続、分岐の両側、異常入力、予算超過を検査。

対象は `implementations/pipeline/control.py`、`implementations/pipeline/engine.py`、`tests/test_pipeline_engine.py`、`interfaces/pipeline.md`、`interfaces/pipeline.schema.json` と本台帳。

B4 反映済み [`954aeaba814da8b66ff77c6fb671301d76579abe`](https://github.com/kiinoneko/MathCat/commit/954aeaba814da8b66ff77c6fb671301d76579abe) · [Python 3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/49655655582)

### B5

対象22テスト合格。固定種での再実行、計画の保存、検証記録・コミットとの照合、部分失敗の証跡、重複キーと非有限値等の拒否を確認。カタログに23手法を確認した。

対象は `implementations/pipeline/history.py`、`implementations/pipeline/__main__.py`、`implementations/pipeline/engine.py`、`implementations/pipeline/contracts.py`、`tests/test_pipeline_history.py`、`interfaces/pipeline-result.schema.json`、`interfaces/pipeline.md` と本台帳。

B5 反映済み [`a6dc946f1b027adbec1fed6d25a5912822bc779f`](https://github.com/kiinoneko/MathCat/commit/a6dc946f1b027adbec1fed6d25a5912822bc779f) · [Python 3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/49656121371)

### 接続試験

第005-A号の記入例と同一の登録票で初期0ビット、一段後1ビットを確認。既存106件と追加28件の全134テスト、登録39件、表示、索引、従来の CLI 例を照合した。23手法を一つの計画で検査し、中間失敗後の独立工程の継続も実行順で確認した。

対象は `interfaces/examples/markov-entropy.pipeline.json`、`tests/test_pipeline_integration.py`、`tests/test_pipeline_engine.py`、`interfaces/pipeline.md` と本台帳。

接続試験 反映済み [`6d7090f8692ccaae509db709a3c2ca08720eaab3`](https://github.com/kiinoneko/MathCat/commit/6d7090f8692ccaae509db709a3c2ca08720eaab3) · [Python 3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/49656619555)

### 005-B　完了判定

2026-12-16。[接続規格](../interfaces/pipeline.md)、[入出力例](../interfaces/examples/markov-entropy.pipeline.json)、[検証記録](../verification/catalog-005-B.json)、[実行記録](../verification/markov-entropy-005-B.json)を照合した。接続試験のコミットで作業差分がないことを確認し、保存した計画から実行記録を再生成した。出力はバイト単位で一致した。検証・実行記録を追加し、専用台帳と引継ぎ資料を更新した。

本工程で作業不能の項目はない。23手法の接続範囲は各1操作と契約に示した出力に限る。005-C〜J、実データの校正（[課題020](issues.md)）、外部専門機関との実接続、PR、main への統合は未実施。

## 005-C の記録

2026-12-16。基点は `aae32418aba7e81ee71e70aef495a76edd83c3f5`。第005-B号と第004号のハッシュ19件・169件を照合。既存134テスト、39件の登録、23手法、複合モデルの登録票と参照を確認した。main は c749166。

### C1

状態空間の5テスト合格。原座標への復元、次元・単位・尺度・重み・規格化の拒否、欠損・未知・領域外の区別を確認した。

対象は `implementations/terrain/__init__.py`、`implementations/terrain/space.py`、`interfaces/terrain-space.schema.json`、`models/static-terrain.md`、`tests/test_terrain_space.py` と本台帳。

C1 反映済み [`ac8bb0fee460103d580ed1f235a2e5c9ad68148d`](https://github.com/kiinoneko/MathCat/commit/ac8bb0fee460103d580ed1f235a2e5c9ad68148d) · [Python 3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/49659623240)

### C2

距離4件と従来の接続28件に合格。既存手法との一致、距離公理、擬距離、欠損除外、近接、追加操作の拒否条件を確認した。

対象は `models/static-terrain.md`、`implementations/terrain/distances.py`、`tests/test_terrain_distance.py`、`implementations/pipeline/variants.py`、`interfaces/pipeline.schema.json`、`implementations/pipeline/engine.py`、`implementations/pipeline/contracts.py`、`implementations/pipeline/history.py` と本台帳。

C2 反映済み [`cc3a963a88a1ff1d7d0fc5cd946beac6925f070a`](https://github.com/kiinoneko/MathCat/commit/cc3a963a88a1ff1d7d0fc5cd946beac6925f070a) · [Python 3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/49660060967)

### C3

局所構造5テスト合格。極小・極大・鞍点・特異系、交差項の中心差分と記号微分、指数の上限を検査した。

対象は `implementations/terrain/fields.py`、`implementations/pipeline/variants.py`、`tests/test_terrain_fields.py`、`models/static-terrain.md` と本台帳。

C3 反映済み [`be40c742d077009d5c4b852407b7e41623d0050f`](https://github.com/kiinoneko/MathCat/commit/be40c742d077009d5c4b852407b7e41623d0050f) · [Python 3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/49660701759)

### C4

制約5テスト合格。境界、等式と不等式の同時適用、最適点の移動、実行不能、非有界、未判定、実行上限を確認した。

対象は `implementations/terrain/feasible.py`、`tests/test_terrain_feasible.py`、`models/static-terrain.md` と本台帳。

C4 反映済み [`7d6e170e19fb59228501e9cc747e847044883b42`](https://github.com/kiinoneko/MathCat/commit/7d6e170e19fb59228501e9cc747e847044883b42) · [Python 3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/49661033175)

### C5a

計画3件と従来の連続実行28件に合格。指数関数プロファイルで既存の局所微分専用の次数検査が誤適用されたため、登録した操作名で制限を選択するよう修正。閉じた入力、上限、登録票、結果の搬送を確認した。

対象は `implementations/terrain/plan.py`、`implementations/pipeline/engine.py`、`interfaces/terrain.schema.json`、`tests/test_terrain_plan.py`、`models/static-terrain.md` と本台帳。

C5a 反映済み [`2ef3f29ef5785d9295d49623374a66ce43ae9dc0`](https://github.com/kiinoneko/MathCat/commit/2ef3f29ef5785d9295d49623374a66ce43ae9dc0) · [Python 3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/49661412154)

### C5b

感度と分析5件合格。重みの解析的感度、基準点・規格化・制約変更、代替二次式、入力順序、再現性、全欠損、失敗時の独立工程の保持を確認した。

対象は `implementations/terrain/analysis.py`、`tests/test_terrain_analysis.py`、`models/static-terrain.md` と本台帳。

C5b 反映済み [`5a540fd5368f89f5044fde1c2f4096d69ee3140c`](https://github.com/kiinoneko/MathCat/commit/5a540fd5368f89f5044fde1c2f4096d69ee3140c) · [Python 3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/49661680258)

### C6

出力3件合格。格子の数値、欠損、比較、部分失敗、必須行列・重複キー・不正値・容量の検査を実施。JSONを正本とし、応用候補8分野を整理。CSVと描画は含めない。

対象は `implementations/terrain/__main__.py`、`interfaces/terrain-result.schema.json`、`tests/test_terrain_output.py`、`models/static-terrain.md` と本台帳。

C6 反映済み [`663a68419a1119c23624022edb2bc634c6f1c78e`](https://github.com/kiinoneko/MathCat/commit/663a68419a1119c23624022edb2bc634c6f1c78e) · [Python 3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/49662074115)

### R12

参照モデル1・2の2件合格。既存対角例の関数値22、勾配、ヘッセ行列、格子9点、最小点の一意性と交差項のみの不定値例の両方向・鞍点・非有界性を照合した。

対象は `models/terrain/convex.json`、`models/terrain/saddle.json`、`models/terrain/README.md`、`tests/test_terrain_models.py` と本台帳。

R12 反映済み [`071aadb9446e5f657ea8a1530aeb44e5048bd9d1`](https://github.com/kiinoneko/MathCat/commit/071aadb9446e5f657ea8a1530aeb44e5048bd9d1) · [Python 3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/49662457274)

### R34

参照モデル4件合格。第3例で等式緩和の下界1/2、境界での最小値5/8、乗数と不適合点を検査。第4例で重み・規格化・基準点の変更、最近接先の逆転と不完全点の除外を確認した。

対象は `models/terrain/constrained.json`、`models/terrain/attributes.json`、`models/terrain/README.md`、`tests/test_terrain_models.py` と本台帳。

R34 反映済み [`d63fb44958b6eb81ba97545b1738afa5707b022f`](https://github.com/kiinoneko/MathCat/commit/d63fb44958b6eb81ba97545b1738afa5707b022f) · [Python 3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/49662841942)

### CQA

地形37テスト、知識39件と索引の検査に合格。全点欠損時の係数と領域外の異常入力を拒否し、16軸で値620を検算。制約を保つ無限方向と上限導入後の解を確認。旧モデルの検証対象文書へのリンク追加はハッシュ不一致で検出したため取り消し、案内をルートREADMEと接続規格に置いた。

対象は `README.md`、`implementations/terrain/feasible.py`、`implementations/terrain/plan.py`、`implementations/terrain/space.py`、`interfaces/pipeline.md`、`interfaces/terrain-result.schema.json`、`models/static-terrain.md`、`tests/test_terrain_feasible.py`、`tests/test_terrain_plan.py` と本台帳。

CQA 反映済み [`e56ccd77c882f40022e94a64f5478631fab1b921`](https://github.com/kiinoneko/MathCat/commit/e56ccd77c882f40022e94a64f5478631fab1b921) · [Python 3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/49663243745)

### 確定検査と保存物

既存134件と追加37件、合計171件が手元の Python 3.12 で合格。知識39件、計算対応23件、従来の23操作と追加3操作を照合。第005-A号の登録票、第005-B号の二状態系、既存の出力・索引検査も合格。4出力を再実行してバイト単位で一致し、5計画を証跡から再実行して一致を確認した。今回は数学的な検算とプログラムの検査を行い、実証は行っていない。

[第005-C号の検証記録](../verification/catalog-005-C.json)と [4出力](../verification/terrain-005-C/)を追加し、本台帳・[引継ぎ](handover-005.md)・[課題台帳](issues.md)を更新した。C1〜C6・参照モデルの対象範囲を完了。条件付きで大域性を証明できない場合の扱い、一般非線形・非凸問題と実データ校正の残件は MC-ISSUE-015、018、020、022 を参照。第005-D号以降、PR、main への統合は未実施。

## 第005-D号　動的概念地形

### D1　復旧確認・時間契約

起点 804124f29b9971639fe72566fc383b3f6f019eea の [CI合格](https://github.com/kiinoneko/MathCat/actions/runs/49663715402) と手元171件合格を確認。リモートと一致し復旧対象の差分なし。知識39件・計算対応23件・23標準操作と3追加操作・静的4例を継承。[時間契約](../models/dynamic-terrain.md)と入力検査を追加し test_evolution_contract.py の3件合格。次は連続時間計算。各段階の反映結果は次の記録に追記する。

### D2　連続時間・勾配流

D1 [9c3161eb28fb](https://github.com/kiinoneko/MathCat/commit/9c3161eb28fb64c5680217a12186aa94f5144f3e) [CI 合格](https://github.com/kiinoneko/MathCat/actions/runs/50279029530)

test_evolution_flow.py の3件合格。解析解、刻み半減、初期値変更、停止点と回転場を照合。第005-B号の RK4 と既存 Euler を使用。次は離散写像と有限連鎖。

### D3　離散写像と有限マルコフ連鎖

D2 [ad41ffe80a76](https://github.com/kiinoneko/MathCat/commit/ad41ffe80a7614fd7b69e1239c2b46adad2a57fe) [CI 合格](https://github.com/kiinoneko/MathCat/actions/runs/50279248632)

D1 CI合格。test_evolution_discrete.py の5件合格。軸別写像、確率質量、seed再現、吸収・複数閉類・周期2、異常行列を確認。次は時変断面と制約の診断。

### D4　時間依存地形・変動制約

D3 [a664a3496c86](https://github.com/kiinoneko/MathCat/commit/a664a3496c86706d05d91a202acc62652f00b7a8) [CI 合格](https://github.com/kiinoneko/MathCat/actions/runs/50279414963)

test_evolution_trajectory.py の3件合格。場と移動の寄与、切替前後の制約違反、境界通過、変更順を確認。次は固定断面での平衡・安定性。

### D5　平衡点・局所安定性・感度

D4 [402ed8eb7197](https://github.com/kiinoneko/MathCat/commit/402ed8eb71977b8f6a14a36a6d71cdd7660e419c) [CI 合格](https://github.com/kiinoneko/MathCat/actions/runs/50279541115)

D2 CI合格。test_evolution_stability.py の4件合格。鞍型、境界、欠陥行列、固定点なし・無数、刻み過大、加法項・初期値の感度を検算。次は標準JSON出力。

### D6　機械可読の時系列・実行証跡

D5 [833086188ee6](https://github.com/kiinoneko/MathCat/commit/833086188ee61821b005e6d43b4ff12895761db1) [CI 合格](https://github.com/kiinoneko/MathCat/actions/runs/50279696778)

D3 CI合格。test_evolution_output.py の3件合格。3形式の往復、入力・計画ハッシュ、重複キー、非有限数、サイズ超過と数値オーバーフローを検査。次は参照5例と回帰検査。

### D7　参照5例と統合検算

D6 [10bdb6aee9d7](https://github.com/kiinoneko/MathCat/commit/10bdb6aee9d7e28be492cf526e08833ba1a083b5) [CI 合格](https://github.com/kiinoneko/MathCat/actions/runs/50279918293)

D4・D5 CI合格。test_evolution_models.py の5件合格。安定、周期写像、鞍点、確率過程、場・制約切替の全標本を検算。[入力と式](../models/dynamic/README.md)を追加した。次は全件回帰・出力保存と再実行。

### D号の確定検査

D7 [58fcce5a6dd6](https://github.com/kiinoneko/MathCat/commit/58fcce5a6dd6e01b0cfa5f0db28979af62c3c840) [CI 合格](https://github.com/kiinoneko/MathCat/actions/runs/50280137348)

D1〜D7 は全て GitHub に反映し Python 3.11・3.12 の両ジョブ合格。手元は Python 3.12.14 で既存171件＋追加26件＝197件合格。知識登録・生成文書・索引・既存サービス例・登録票・接続例も確認。作業差分のない D7 で[5出力](../verification/evolution-005-D/)を各2回生成しバイト一致、6計画を再実行し証跡の全項目が一致した。16状態周期、4軸4区間、50更新と半刻み100更新を追加検査した。既存上限の緩和はない。

[検証目録](../verification/catalog-005-D.json)・[引継ぎ](handover-005.md)・[課題](issues.md)を更新した。検証対象は架空入力の計算と数学的検算。一般の非線形系、時間非一様な連鎖、切替系全体の安定性、制約下の到達可能性、実証は未解決。第005-E号以降、PR、mainへの統合は実施していない。

## 005-E の記録（2026-12-18）

作業開始時の directive-005 は `f71f0a21a6893dff9a62cafbab3dc1d2b4b33287`。[直近のCI](https://github.com/kiinoneko/MathCat/actions/runs/50281511779)は合格。main は `7eb3662e3a8dcf5cfbae7b132bfd555d3abadb09`（PR #3）で内容一致。D号の36ファイルのハッシュ、既存197テスト、39登録・23手法・26操作を確認。E号で main は変更しない。

### E1　属性・原典の契約と標準化

行列5件合格。尺度・単位、ラベル、欠損・未知、標準化、定数列、外れ値、入力上限を検査した。

変更は `implementations/attributes/__init__.py`、`implementations/attributes/matrix.py`、`interfaces/attributes.schema.json`、`models/attribute-analysis.md`、`tests/test_attributes_matrix.py` と本台帳。

E1 反映確認 [`1b416f25dcf7b81a200b698d3197f4145cc567ec`](https://github.com/kiinoneko/MathCat/commit/1b416f25dcf7b81a200b698d3197f4145cc567ec) [CI 両環境合格](https://github.com/kiinoneko/MathCat/actions/runs/50283291590)

### E2　共分散・相関行列と多重共線性の診断

関係分析4件合格。既存の母モーメントと標本補正を照合し、完全・近似従属、直交、定数列と欠損を検査した。

変更は `implementations/attributes/relations.py`、`tests/test_attributes_relations.py`、`models/attribute-analysis.md` と本台帳。

E2 反映確認 [`1b86e126b904d1fcff77636b2c6b8a86b6fd297d`](https://github.com/kiinoneko/MathCat/commit/1b86e126b904d1fcff77636b2c6b8a86b6fd297d) [CI 両環境合格](https://github.com/kiinoneko/MathCat/actions/runs/50283458929)

### E3　重み付き主成分・特異値と原単位での復元誤差

次元削減4件合格。階数1、幅広行列、等しい特異値、重み3対1での寄与率75%・情報損失25%と元単位でのRMSEを検算した。

変更は `implementations/attributes/reduction.py`、`tests/test_attributes_reduction.py`、`models/attribute-analysis.md` と本台帳。

E3 反映確認 [`a207f3ea669fb0d95333f7a240f693b323c281a7`](https://github.com/kiinoneko/MathCat/commit/a207f3ea669fb0d95333f7a240f693b323c281a7) [CI 両環境合格](https://github.com/kiinoneko/MathCat/actions/runs/50283700634)

### E4　距離・コサイン類似度と二つのクラスタリング

集団構造5件合格。既知の分離・群内平方和、シルエット、ゼロベクトル、重複点・全単独群、未収束時の部分結果と乱数種による再現を確認。

変更は `implementations/attributes/groups.py`、`tests/test_attributes_groups.py`、`models/attribute-analysis.md` と本台帳。

E4 反映確認 [`9268139b02c77cb229f7c33ffaf42284d9e194ab`](https://github.com/kiinoneko/MathCat/commit/9268139b02c77cb229f7c33ffaf42284d9e194ab) [CI 両環境合格](https://github.com/kiinoneko/MathCat/actions/runs/50283930517)

### E5　属性変更と固定した座標基準による時系列比較

感度5件合格。平行移動の復元、重みの変更による分類の逆転、追加・削除、欠損、縮約で失う移動、ラベル交換と単位不一致を検査した。

変更は `implementations/attributes/analysis.py`、`tests/test_attributes_analysis.py`、`models/attribute-analysis.md` と本台帳。

E5 反映確認 [`e085913571bdd4097b17d08e194846d0a6aae052`](https://github.com/kiinoneko/MathCat/commit/e085913571bdd4097b17d08e194846d0a6aae052) [CI 両環境合格](https://github.com/kiinoneko/MathCat/actions/runs/50284190314)

### E6a　主成分得点を静的地形・動的地形に接続

E5 の確認済み先端から、未コミットだった接続実装と検査を保持して再開した。地形接続4件合格。静的評価、同一基準での時系列残差、目的変更、初期対象・時刻・規模の拒否を確認。

変更は `implementations/attributes/bridge.py`、`tests/test_attributes_bridge.py`、`models/attribute-analysis.md` と本台帳。

E6a 反映確認 [`e96d83d04d92e1f0696d4b4b47cd118dc5e357a9`](https://github.com/kiinoneko/MathCat/commit/e96d83d04d92e1f0696d4b4b47cd118dc5e357a9) [CI 両環境合格](https://github.com/kiinoneko/MathCat/actions/runs/50294765703)

### E6b　版付きJSONと固定基準・各時点別の座標出力

出力4件合格。欠損・定数列、比較できない対象、二つの座標基準、入力復元、キー重複と上限を検査。描画や密度推定は行わない。

変更は `implementations/attributes/output.py`、`implementations/attributes/__main__.py`、`interfaces/attributes-job.schema.json`、`interfaces/attributes-result.schema.json`、`tests/test_attributes_output.py`、`models/attribute-analysis.md` と本台帳。

E6b 反映確認 [`1f56896ff9893c4f208b3a3522a275e56877e145`](https://github.com/kiinoneko/MathCat/commit/1f56896ff9893c4f208b3a3522a275e56877e145) [CI 両環境合格](https://github.com/kiinoneko/MathCat/actions/runs/50295161391)

### E7　架空の3例と上限で属性分析から地形までを統合検査

統合検算4件を含む属性分析35件合格。完全負相関、定数、欠損・未知、外れ値、低階数、重み変更と群の分離、投影・二段階遷移・接続計画の再実行、16対象16属性を照合。

変更は `README.md`、`models/attribute-analysis.md`、`models/attributes/README.md`、`models/attributes/quality.json`、`models/attributes/weights.json`、`models/attributes/timeline.json`、`tests/test_attributes_integration.py` と本台帳。

E7 反映確認 [`95794f5de6eede48200e325967f847e7c56f21f1`](https://github.com/kiinoneko/MathCat/commit/95794f5de6eede48200e325967f847e7c56f21f1) [CI 両環境合格](https://github.com/kiinoneko/MathCat/actions/runs/50295569216)

### 第005-E号の確定検査

E1〜E7（E6は接続と出力に分割）の8コミットをGitHubで照合。Python 3.11・3.12の両ジョブがすべて合格した。Python 3.12.16で既存197件と追加35件、計232件合格。39登録・計算対応23件・接続26操作、生成文書と索引、サービス例、第005-A〜D号の例を確認した。

E7 の作業差分なしの状態で[3件の出力](../verification/attributes-005-E/)を各2回生成しバイト一致。5断面の共分散・相関・距離・主成分固有値を照合し、地形の2計画の実行記録も再現した。仮定に基づく数値検算で、実証・独立査読は未実施。

[検証目録](../verification/catalog-005-E.json)、[再検査スクリプト](../verification/replay_005_E.py)、保存出力、[引継ぎ](handover-005.md)、[課題台帳](issues.md)、本台帳を更新した。混合尺度の距離・欠測の推定・群の妥当性・大規模化などは MC-ISSUE-024・025 に記録。F号以降と main への統合は実施していない。

## 005-F の記録（2026-12-18）

基点 `061a88015ef8a715dfd0797c880fe6a962172c5e`。Eの[直近のCI](https://github.com/kiinoneko/MathCat/actions/runs/50296213417)合格、目録の33ファイルと既存232テスト、39登録・23手法・26操作を確認。main は `7eb3662e3a8dcf5cfbae7b132bfd555d3abadb09`。

### F1　可視化の入力規格と描画条件

既存の検証用依存を保持。専用の依存指定と入力検査を追加。新規4件合格、C・D・E の実例12件を入力として受理。

変更は `.github/workflows/verify.yml`、`requirements-visual.txt`、`interfaces/visualization.schema.json`、`implementations/visualization/__init__.py`、`implementations/visualization/contract.py`、`models/visualization.md`、`tests/test_visual_contract.py` と本台帳。

F1 反映確認 [`01cabd07522598c6cf773956f791f9ae4dd6badc`](https://github.com/kiinoneko/MathCat/commit/01cabd07522598c6cf773956f791f9ae4dd6badc) [CI 両環境合格](https://github.com/kiinoneko/MathCat/actions/runs/50300178702)

### F2　属性分布・密度推定と共通基準の PCA 表示

F 累計8件合格。属性3例、二軸の元座標、定数列、欠損と未知、度数・密度、共通射影と損失率を確認。

変更は `implementations/visualization/style.py`、`implementations/visualization/plots.py`、`implementations/visualization/attributes.py`、`tests/test_visual_attributes.py`、`models/visualization.md` と本台帳。

F2 反映確認 [`267c5cbee435f3f96b8cff28f815317173dd67b5`](https://github.com/kiinoneko/MathCat/commit/267c5cbee435f3f96b8cff28f815317173dd67b5) [CI 両環境合格](https://github.com/kiinoneko/MathCat/actions/runs/50300639167)

### F3　静的地形の断面・勾配・立体図と制約境界

F 累計12件合格。静的4例の既知の極値・鞍点、二次形式、等高線、等式の端点、異なる断面を照合。

変更は `implementations/visualization/geometry.py`、`implementations/visualization/plots.py`、`implementations/visualization/terrain.py`、`tests/test_visual_terrain.py`、`models/visualization.md` と本台帳。

F3 反映確認 [`6c323ac9079cc9ecbbc49990a8b74a9860c3eb61`](https://github.com/kiinoneko/MathCat/commit/6c323ac9079cc9ecbbc49990a8b74a9860c3eb61) [CI 両環境合格](https://github.com/kiinoneko/MathCat/actions/runs/50301058161)

### F4　共通尺度での時間発展・制約切替とマルコフ連鎖

F 累計16件合格。動的5例で軌跡、確率と標本、位相切替前後の制約と場、時刻ずれの拒否を確認。

変更は `implementations/visualization/plots.py`、`implementations/visualization/evolution.py`、`tests/test_visual_evolution.py`、`models/visualization.md` と本台帳。

F4 反映確認 [`dfc389e9d5046fabd10134f80b32b138c03e453a`](https://github.com/kiinoneko/MathCat/commit/dfc389e9d5046fabd10134f80b32b138c03e453a) [CI 両環境合格](https://github.com/kiinoneko/MathCat/actions/runs/50301504556)

### F5　属性・制約・状態遷移を共通の主成分座標で合成

F 累計19件合格。既存時系列と制約を追加した架空例、終点、得点の高さ及び単位・尺度・基底・時刻・残差不一致の拒否を検査。

変更は `implementations/visualization/plots.py`、`implementations/visualization/overlay.py`、`tests/test_visual_overlay.py`、`models/visualization.md` と本台帳。

F5 反映確認 [`8a2709129d7295566e81c31dc8a2d009b8a2dd61`](https://github.com/kiinoneko/MathCat/commit/8a2709129d7295566e81c31dc8a2d009b8a2dd61) [CI 両環境合格](https://github.com/kiinoneko/MathCat/actions/runs/50301918065)

### F6　数値データの契約と JSON・CSV・SVG・PNG・HTML 出力

F 累計23件合格。5形式を CLI で生成。CSV全ノード、画像構造、重複キー拒否、出典のエスケープ、単一例の5形式の再実行一致を確認。

変更は `implementations/visualization/plots.py`、`implementations/visualization/export.py`、`implementations/visualization/__main__.py`、`README.md`、`interfaces/visualization.md`、`interfaces/visualization.schema.json`、`interfaces/visualization-result.schema.json`、`tests/test_visual_export.py`、`models/visualization.md` と本台帳。

F6 反映確認 [`4e5b014a8a836f0724e91a6d2fa928b495aebac3`](https://github.com/kiinoneko/MathCat/commit/4e5b014a8a836f0724e91a6d2fa928b495aebac3) [CI 両環境合格](https://github.com/kiinoneko/MathCat/actions/runs/50302334023)

### F7　参照13例の統合検算と鞍点での交線補正

F 累計28件合格。12例を再利用し E の架空時系列に PC1 ≤ 1 を追加した派生例も検査。13例 × 5形式を各2回生成してバイト一致。色域、格子値、曲線上の誤差、制約、軌跡、二軸の複合表示を照合。登録・索引・応答例も合格。

変更は `implementations/visualization/attributes.py`、`implementations/visualization/evolution.py`、`implementations/visualization/export.py`、`implementations/visualization/geometry.py`、`implementations/visualization/plots.py`、`interfaces/visualization-result.schema.json`、`interfaces/visualization.md`、`models/visualization.md`、`tests/test_visual_integration.py`、`verification/replay_005_F.py`、`verification/visual-005-F/overlay-source.json` と本台帳。

F7 反映確認 [`85851ba77f46890b68b5f747b8b157ff54e51cbf`](https://github.com/kiinoneko/MathCat/commit/85851ba77f46890b68b5f747b8b157ff54e51cbf) [CI 両環境合格](https://github.com/kiinoneko/MathCat/actions/runs/50303080567)

### F7a　同じ得点に重なる対象の表示と SVG の保存を補正

F7 反映後の全回帰260件合格。E2 では2対象ずつの同一得点が重なって群の差が隠れるため、横位置を保持し、行内で縦に並べた。8点の配置を検査し F 累計29件合格。保存時の SVG 行末空白も除去。

変更は `implementations/visualization/attributes.py`、`implementations/visualization/export.py`、`tests/test_visual_attributes.py`、`models/visualization.md` と本台帳。

F7a 反映確認 [`012a61d98c8d1efefd7dd1ae2cd69f19c16efbf7`](https://github.com/kiinoneko/MathCat/commit/012a61d98c8d1efefd7dd1ae2cd69f19c16efbf7) [CI 両環境合格](https://github.com/kiinoneko/MathCat/actions/runs/50303524650)

### F7　最終検査と引継ぎ

F1〜F7 と補正の計8コミットで GitHub の SHA と Python 3.11・3.12 の合格を照合。補正後の Python 3.12.16 で既存232件と追加29件の計261件、登録、表示・索引、経路探索の応答例が合格。知識39件・計算対応23件・接続26操作を維持した。

未変更の実装確定点から13例×5形式を各2回生成し、65組がバイト一致。[参照図](../models/visuals/README.md)に13枚の PNG と複合例の JSON・CSV・SVG・HTML を保存。全形式は [再生成手順](../verification/replay_005_F.py) で取り出せる。入力と対象ファイルのハッシュ、実行時間、未検証範囲は [検証目録](../verification/catalog-005-F.json) に記録した。

本台帳、README、[課題台帳](issues.md) の026・027、[引継ぎ](handover-005.md) を更新。先端の資料登録分は GitHub の履歴と Actions で照合する。次の指令を待つ。G 以降の作業、PR、main への反映なし。

## 005-G の記録（2026-12-19 日本時間）

基点 e6676ac57ba2a09ee82be4244204fe069ba52f94、main 7eb3662。作業差分なし。F号の60ハッシュ一致、最終CI両環境合格。既存の networks と centrality を再利用する。各段階の SHA・CI は後続の記録で照合する。

### G1　[入力規格](../interfaces/network.schema.json)

層と時点、原典、方向、端点、属性、強さと費用、未確認と不在を区別。[仕様](../models/network/README.md)、contract と専用テスト5件合格。

### G2　接続構造

基点の既存261件合格。G1 は a1a6c2e で反映。既存の探索と経路復元を利用し、隣接・到達・密度の不確実性と強弱連結、費用と辺数の相違を確認。G累計9件合格。

### G3　中心性

無向の既存3操作を再利用。有向・費用経路の同率配分、入方向固有ベクトル、星・菱形・閉路・非連結と孤立点を検算。G累計14件合格。

### G4　集団構造

二値無向射影での分割、併合履歴と元の方向での群間集計を実装。三角形2群、相互辺、空辺、同順位を検算しG累計18件合格。G1の両CI合格を確認。

### G5　動的・多層比較

断面の統合と時点・層の比較を追加。調査対象の変化、未確認、確認済み増減、重み、方向の不一致と空集合を検査しG累計22件合格。

### G6　属性分析・地形・可視化の接続

[架空の道から星への変化](../models/network/linked.json)で G → E → C・D → F の4表示契約、固定射影、係数と入力の復元を検査しG累計26件合格。G2・G3のCI両環境合格を確認。

### G7　統合検証

G1〜G6 のGitHub登録とCI両環境合格を確認。出力規格・CLI・参照モデル・再検査を追加。G専用33件合格。3頂点有向64通りと4頂点無向64通りで全単純路から費用・到達・媒介を照合し、16頂点240辺、孤立・同率・異常入力、CSVの各行とPNG隣接行列の全セル、複合結果の再実行を検査。次は確定点から目録と参照結果を保存する。

### G号　確定検査と引継ぎ

| 工程 | GitHub | Python CI |
|---|---|---|
| G1 | [a1a6c2ee23](https://github.com/kiinoneko/MathCat/commit/a1a6c2ee23c3f42613086b6f0f1598a3eb2e7cd6) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50381889738) |
| G2 | [bb59e31fe2](https://github.com/kiinoneko/MathCat/commit/bb59e31fe2fefbf45094a22686082faea75a7426) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50382047664) |
| G3 | [41a4ab1f49](https://github.com/kiinoneko/MathCat/commit/41a4ab1f499101a6bd3f3bc3c62cdec6d6b5b5a9) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50382205977) |
| G4 | [946dd7471a](https://github.com/kiinoneko/MathCat/commit/946dd7471a95e15acee466a2190d2b0f8ab78045) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50382356061) |
| G5 | [407bd5c1b2](https://github.com/kiinoneko/MathCat/commit/407bd5c1b273464849773a3335f0ee4075510447) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50382491773) |
| G6 | [09c2bcaba9](https://github.com/kiinoneko/MathCat/commit/09c2bcaba91d1e738a1e8185cf533c9c0a9019ca) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50382732967) |
| G7 | [707518e93d](https://github.com/kiinoneko/MathCat/commit/707518e93dfd8e47a6f4921cb2b6de20df9aedd5) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50383355964) |

Python 3.12.16 で既存261件と追加33件の全294件、登録庫39件、表示・索引、Dijkstra応答例、複合モデル登録票とマルコフ連鎖からの情報量計算を確認。計算対応23件、接続26操作を維持。G7の差分なしの状態から2入力5断面、JSON・CSV・PNG合計21点を各2回生成しバイト一致。Eの2断面とBの2実行計画を含む記録を保存した。

[目録](../verification/catalog-005-G.json)、[保存値](../verification/network-005-G/)、[参照図](../models/network/README.md)、[課題028〜030](issues.md)、[引継ぎ](handover-005.md)を登録。最終資料のコミットはこの台帳を含むため先頭と Actions で確認する。PR 作成・main への統合・H号以降の作業なし。新たな指令を待つ。

## 005-H の記録（2026-12-19 日本時間）

基点 fe140de39de74139ebbfec527a473f7227eb51dc、main 7eb3662。差分・退避なし。G号の目録40ファイルと両CIの合格を確認。各段階の SHA とCIは確定記録にまとめる。

### H1　統計・不確実性の入力規格

[入力契約](../interfaces/uncertainty.schema.json)と[仕様](../models/uncertainty/README.md)を追加。観測・推定・架空、標本偏り、未知の誤差、欠損処理、原典、重複と規模を検査。
H1の専用5件合格。

### H2　平均と比率の推定、標本数と精度の比較

着手時の既存294件合格。標準誤差、自由度2、全成功・全失敗、1件、分散0、欠損と外れ値を検算。H累計10件合格。

### H3　両側検定、効果量とHolm補正

H累計15件合格。二項の全成功、同率・順序・飽和、重複拒否、統計的有意性と実用閾値を照合。最終順位の倍率は1のため検算側の期待値を0.9に訂正。

### H4　4分布・ベータ事後分布・モンテカルロとブートストラップ

各分布の既知値、Beta(2,1)分位点、反復平均の理論分散1/8、乱数種と再現性、拒否条件を照合。H累計20件合格。

### H5　観測・推定・係数・モデル誤差の伝播と感度

独立な符号誤差8通りの全列挙で平均7、一次分散41、積項込み45を確認。未知の総分散保留、単位拒否、係数照合と仮定変更を検査。H累計25件合格。

### H6　地形・属性・ネットワークの感度と区間表示を接続

H累計31件合格。C・Dの2仮定の範囲、Eの2分類法、Fの区間と分散寄与、Gの全補完を検査。離散刻みは1固定のため、時計不一致の検査は有効な別ステップ数を使用。

### H7　統合検査・再実行とJSON、CSV、PNG出力

H1〜H6の両CI合格。H専用39件合格。図の項目順を固定しJSON往復後も画像一致を確認。修正中の初回全検査では既存の履歴比較が実装ハッシュの変更（0d8a08c9→4421388c）を検出。修正前後の値を照合し履歴3件を単独で再検査、合格。検査基準は変更せず、この確定点で全件再実行する。

### H号　確定検査と引継ぎ

| 工程 | GitHub | Python CI |
|---|---|---|
| H1 | [c713b17c87](https://github.com/kiinoneko/MathCat/commit/c713b17c879ab2ca4b521efa0d7e444cea5de745) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50385033769) |
| H2 | [b5c62004af](https://github.com/kiinoneko/MathCat/commit/b5c62004af0cca5d94a229e8db1e20ca55ee87a6) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50385181889) |
| H3 | [1e5f73b6db](https://github.com/kiinoneko/MathCat/commit/1e5f73b6db6160979eb9ccc4e97b4cea976dd6af) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50385366073) |
| H4 | [8307767f0d](https://github.com/kiinoneko/MathCat/commit/8307767f0d114073205653be9408a2d71610a2e9) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50385553189) |
| H5 | [54248aa637](https://github.com/kiinoneko/MathCat/commit/54248aa6375d4be3edaf67b906b3ff707cff555d) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50385753672) |
| H6 | [6abe022af0](https://github.com/kiinoneko/MathCat/commit/6abe022af07ebda3dd05b65515fdc4b0f703bb50) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50386147418) |
| H7 | [38afd9c462](https://github.com/kiinoneko/MathCat/commit/38afd9c4620f00d9063f8db1ed2ef70213f794d4) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50386783922) |

H7 を固定し Python 3.12.16 で既存294件・追加39件の全333件合格。登録庫39件、表示・索引、従来の経路探索例、複合モデル登録票、マルコフ連鎖と情報量計算、計算対応23件・接続26操作を照合。未変更のH7から3参照モデル・8出力を各2回生成し、JSON・CSV・PNG のバイト一致を確認した。

[検証目録](../verification/catalog-005-H.json)・[保存結果](../verification/uncertainty-005-H/)・[課題031〜033](issues.md)・[引継ぎ](handover-005.md)を登録。最終資料のコミットは本台帳を含むためGitHubの先頭とActionsで確認する。PR・mainへの反映・I号以降の作業は実施していない。

## 005-I の記録（2026-12-19 日本時間）

基点 8b55afa854c172ff83a25349da58cc3941c62409、main 7eb3662。差分・退避なし。H号の53ハッシュと両CI合格を確認。工程単位で登録し、SHA と両CIを確定記録にまとめる。

### I1　変数・目的・尺度・明示的重みと資源制約の標準規格

[規格](../interfaces/decision.schema.json)と[適用限界](../models/decision/README.md)を追加。重みの部分指定、尺度0、重複、次元違い、上限と入力異常を検査。専用5件合格。

### I2　線形計画・凸二次計画の実行可能性と最適性を分離

既存333件合格。Cの活性集合・制約検査を再利用。解析的な最適値10、2/3、3/4、矛盾した等式、非有界方向、探索打切りと非凸拒否を確認。I累計11件合格。

### I3　有限候補の非劣集合と連続2線形目的のフロンティア

既存paretoを再利用し同率・非支持解・方向・尺度・無配点を検算。連続解の線分と折点(4/3,4/3)を照合。I累計16件合格。

### I4　整数・組合せ選択と有向ネットワーク資源配分

再開時に c418ea69 と作業ツリー・GitHub の一致、退避なし、I1〜I3の両CI合格を確認。予算・時間・容量の全8組、整数同率4件、実行不能、最大流とカット容量7/2、未知・容量欠損拒否、証明不一致時の未判定を検査。I累計21件合格。

### I5　有限シナリオの感度・安定性と共通実行可能集合の最悪時最適化

得点変動、最適集合の交差、制約変更で共通案なし、両端の最適点と異なる最悪時最適点、同率、配点変更と比較不能の拒否を検査。I累計26件合格。

### I6　地形・状態遷移・多属性・描画・最大流・信頼区間との接続

C/Dの同一初期点、漸化式と境界・余裕、Eの候補と群、Fの図と結果ハッシュ、Gの容量、Hの信頼区間両端による上限8・11を検算。軸・単位の不一致も拒否。I累計32件合格。

### I7　解析解・全探索・判定限界と4参照モデルの出力を統合検証

二次式と漸化式、独立全列挙、同率、配点・制約変更、非有界・実行不能・実上限256での打切りを検査。I累計40件合格。4入力からのJSON・CSV・PNG計10出力は各2回一致。I4〜I6の両CI合格を確認。

### I号　検査確定記録

| 工程 | コミット | GitHub Actions |
|---|---|---|
| I1 | [772df86690](https://github.com/kiinoneko/MathCat/commit/772df866902b1278cb4891e2fbeda16bd72159e4) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50388952659) |
| I2 | [7c1781ae6d](https://github.com/kiinoneko/MathCat/commit/7c1781ae6d93474980e6144ae5048b827a8f3280) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50389147793) |
| I3 | [c418ea69fe](https://github.com/kiinoneko/MathCat/commit/c418ea69fe6d87ed3579029025d0079acad5f501) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50389337875) |
| I4 | [db5ed94cf7](https://github.com/kiinoneko/MathCat/commit/db5ed94cf7051bb5f3ff2ea428bd688a6665446e) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50441050791) |
| I5 | [a160fde23c](https://github.com/kiinoneko/MathCat/commit/a160fde23cf0e052cd446f032e5f06541e988822) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50441174747) |
| I6 | [7db3d1bcc5](https://github.com/kiinoneko/MathCat/commit/7db3d1bcc50471022cca1e031747422ace9f94a9) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50441369951) |
| I7 | [90f74e1bde](https://github.com/kiinoneko/MathCat/commit/90f74e1bdeb5b54ea4b5149a780a5127945668c5) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50441659106) |

I7 の未変更ツリーで Python 3.12.16 により既存333件・追加40件の計373件合格。登録庫39件・計算対応23件・接続26操作を維持し、表示・索引、経路探索、複合モデル、マルコフ連鎖と情報量の例を検査。4参照例・10出力の再現性、容量729通りでのカットとの一致と256整数候補中の同率最適70件を確認した。

[検証目録](../verification/catalog-005-I.json)・[保存した数値とCSV](../verification/decision-005-I/)・[参照モデルと図](../models/decision/README.md)・[課題034〜036](issues.md)・[引継書](handover-005.md)を登録。最終資料を含むコミットのSHAとCIはブランチ先頭とActionsで照合する。J号未着手。PR作成・mainへの統合なし。

## 005-J の記録（2026-12-19 日本時間）

基点 cbafccff4651e1abc556773df43c98288d0dc9cc。差分・退避なし。I最終CI両環境、60ハッシュ・10出力を照合。各工程のpushと両CIは確定後に集約する。対象はMathCat内に限る。

### J1　知識・計算手法・型付き操作・A〜Iの機械可読目録

[機能目録](../interfaces/capabilities.json)を正本群から生成。39知識、計算23・理論専用16、接続26操作、9モジュールの条件・制限・証跡・依存を照合。専用3件と再生成一致。

### J2　登録済み機能を共通JSONから検索・実行し出典と検証証跡を保存

共通入出力、指定版・既存契約の検査、静的検査と計算、独立工程の部分失敗を分離。任意コード・未知機能・重複キー・過大入力を拒否。J累計8件合格。

### J3　既存実行計画を維持し分岐・依存検査と型付き受け渡しを追加

Bの4工程と打切りを再利用。循環・未定義・上書き・単位違い・重複転送を拒否し、条件不成立と失敗波及を区別。C→F、E/H→I、G→Iを確認。J累計14件合格。

### J4　外部接続の版・原記録・応答照合とローカル参照アダプター

[交換仕様](../interfaces/exchange.md)を登録。版・識別子・原記録・出典・結果ハッシュ・余分な実行指定を検査。部分失敗と互換性を分離した。J累計19件合格。外部リポジトリの変更なし。

### J5　短い指令の選択手順・重複抑制・中断復旧規程を整備

[運用手順](integration.json)とAGENTS.mdを対応付けた。10指令の解決、入力差・失敗・別依頼の再計算、成功時のみ同一依頼で1回に抑制することを検査。J累計22件合格。

### J6　自然科学・生産・経済行政・交通の架空4モデルを交換規格で検証

[4入力](../models/integration/README.md)の原記録から照合までを確認。初期値22、利用可能長による選択変化、最悪時評価−4、最短4分と最大輸送量5 kgを検算。CLI往復とJ累計26件合格。

### J7　A〜Iの保存証跡と交換契約・複合実行の再現性を統合検査

A〜Iの各登録コミットから9目録・延べ348ファイルを照合。4依頼の全応答、数値・CSV各4点と画像5点を同一環境で各2回比較。転送後の入力・再利用・呼出数の整合検査を追加。J累計30件合格。全件回帰の対象SHAは本コミットで固定する。

### J8　最終資料とPR

| 工程 | コミット | GitHub Actions |
|---|---|---|
| J1 | [7becf0a7e1](https://github.com/kiinoneko/MathCat/commit/7becf0a7e1b57c8ed5fd6975f48a4347c324de96) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50454468442) |
| J2 | [fa90edc30c](https://github.com/kiinoneko/MathCat/commit/fa90edc30c5b7ae05d0720143d280165f1c1ae44) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50454593124) |
| J3 | [6292c5f9e5](https://github.com/kiinoneko/MathCat/commit/6292c5f9e506f6977c7ddf9912841c8d9696834a) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50454739109) |
| J4 | [7ffc24c3d8](https://github.com/kiinoneko/MathCat/commit/7ffc24c3d850ef4ca236e7702ce2cfc3e6331bfb) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50454887826) |
| J5 | [abf9061a4c](https://github.com/kiinoneko/MathCat/commit/abf9061a4c19c32efd2964297cbe760652c242b0) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50454996767) |
| J6 | [31bb25e9fd](https://github.com/kiinoneko/MathCat/commit/31bb25e9fde0e2ea4afbbae80eaa7ebbed81559e) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50455180039) |
| J7 | [a09838729d](https://github.com/kiinoneko/MathCat/commit/a09838729df9e0d2177e466df9a79fd11cdffaef) | [3.11・3.12 合格](https://github.com/kiinoneko/MathCat/actions/runs/50455381937) |

J7 の未変更ツリーで既存373件、追加30件の計403件合格。登録庫39件と表示・索引、計算対応23件、接続26操作の整合を確認した。A〜Iの9目録・延べ348ファイルを各保存時点で照合。架空4例を各2回実行し、全応答、JSON・CSV各4点と画像5点が一致。環境識別値を含む3画像は同一環境内で比較し、保存出力は10点とした。

[総合機能目録](../interfaces/capabilities.json)・[統合検証目録](../verification/catalog-005-J.json)・[数値出力](../verification/integration-005-J/)・[利用ガイド](../interfaces/integration.md)・[交換仕様](../interfaces/exchange.md)・[課題](issues.md)・[引継書](handover-006.md)を登録。J8自身のコミットとCIは[履歴](https://github.com/kiinoneko/MathCat/commits/directive-005/)と[Actions](https://github.com/kiinoneko/MathCat/actions?query=branch%3Adirective-005)で照合する。J8の両CI合格後に[main向けPR](https://github.com/kiinoneko/MathCat/pulls?q=is%3Apr+head%3Adirective-005+base%3Amain)を作成する。mainへの統合は別途承認を要する。第006号は未着手。
