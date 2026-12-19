# 第005号 引継ぎ

作業先は [directive-005](https://github.com/kiinoneko/MathCat/tree/directive-005)。[進捗台帳](progress-005.md)を正本とする。第005号の基点は `c7491662a7114485cbc28b7087eecf9e675c480e`。main に直接反映しない。

## 再開時の照合

1. 最新の main と作業ブランチの SHA、未コミット差分、退避、作業用ブランチを確認する。手元の成果を消さず、リモートと内容を突き合わせる。
2. [作業規程](../AGENTS.md)、[全体進捗](progress.md)、[課題](issues.md)、台帳の確定点から先の差分、[自動検査](https://github.com/kiinoneko/MathCat/actions?query=branch%3Adirective-005)を確認する。台帳に未記載のコミットがあれば、実際の内容と検査結果を先に照合する。
3. 「次」は最初の未完了工程を一つだけ対象にする。中断時には同じ工程の未完了部分で再開する。小単位で検査・コミットし、GitHub 側の SHA を確認して台帳を更新する。不能事項は課題台帳に残す。
4. PR は 005-J の統合検査後に作成する。main への統合は別途判断を受ける。

```sh
git status --short --branch
git fetch origin main directive-005
git rev-parse origin/main origin/directive-005
git log -5 --format="%H %s" origin/directive-005
git diff --stat origin/main...origin/directive-005
```

上記は参照と履歴の確認用。台帳に書き込んだ SHA はその記入時点で確認済みのコミットを指す。最新の SHA は `git rev-parse origin/directive-005` と GitHub で照合する。取得時に環境の証明書が必要な場合は `git -c http.sslCAInfo="$SSL_CERT_FILE" fetch origin main directive-005` を使う。

## 固定する境界

[第004号の提供範囲](report-004.md)と [JSON 契約](../interfaces/README.md) を引き継ぐ。依頼元が属性を抽出して出典、単位、仮定を明示する。MathCat は明示された構造に対する数学を担当する。外部のコードや文字列表現を実行しない。実装・理論・実証の状態を個別に確認する。

## 第005-A号の成果

- [登録規格](../governance/composite-model.md)と [Schema](../governance/composite-model.schema.json) はモデルの記述用。既存の [単一手法の依頼](../interfaces/README.md)と区別する。知識39件・計算対応23件は変更していない。運用上の再開地点は[専用台帳](progress-005.md)の「現在地」を優先する。
- [記入例](../models/examples/composite-model.json)は架空の状態 A、B の分布を比較する。値は仮定、ID は例示、検証欄には検査方法を記した。依存関係の記述が通っても、実行可能性や実証の完了を示すものではない。
### 検査の再現

```sh
python -m implementations.composite_model < models/examples/composite-model.json
python -m unittest discover -s tests -p test_composite_model.py
```

全体は [README の再現手順](../README.md)で確認する。第004号の検証スナップショットはその時点の記録として保持する。

## 第005-B号　数理機能の連続実行

2026-12-16。実装と接続検査を含む確定点は `6d7090f8692ccaae509db709a3c2ca08720eaab3`。台帳と検証記録を含む最新のコミットは冒頭の手順で確認する。

[数理機能接続規格](../interfaces/pipeline.md) · [計画の Schema](../interfaces/pipeline.schema.json) · [出力の Schema](../interfaces/pipeline-result.schema.json) · [実行例](../interfaces/examples/markov-entropy.pipeline.json) · [保存した実行記録](../verification/markov-entropy-005-B.json) · [検証記録](../verification/catalog-005-B.json)

```sh
python -m implementations.pipeline --catalog
python -m implementations.pipeline < interfaces/examples/markov-entropy.pipeline.json
python -m unittest discover -s tests -p 'test_pipeline*.py'
python -m unittest discover -s tests
```

- `implementations.pipeline.engine.execute` は検証済みの個別手法を既存サービス経由で呼ぶ。計画内の手法は登録票の別名で指定し、手法間の前提を一致させる。出力参照、分岐、変換は許可されたものだけを使う。
- 23手法から各1操作を接続用に公開。個別サービスの全操作や全戻り値を接続対象にはしていない。追加するときは引数、意味、単位、尺度、形状、条件、上限と精度を照合し、正常・異常系と実サービスの入出力を検査する。
- 再現するときは実行記録の `plan` を入力する。同じ実装と入力で結果が一致するかを確認する。保存した記録は作業差分のない上記コミットで生成した。別コミットでは少なくとも `environment.commit_sha` が変わる。
- 手法固有の数値誤差、観測の信頼性、仮定の適否は別途審査する。実行計画に含まれるデータと仮定は記録にも残る。実データを含む記録の扱いは依頼元の条件を確認する。

## 第005-C号　静的概念地形

2026-12-16。実行記録を採取した実装の確定点は `e56ccd77c882f40022e94a64f5478631fab1b921`。既存の登録39件、計算機能23件、従来の接続23操作を維持。追加した3操作は手法ごとに許可した profile で選ぶ。[標準仕様](../models/static-terrain.md)・[4例の数式と手計算](../models/terrain/README.md)・[検証記録](../verification/catalog-005-C.json)・[出力の保存先](../verification/terrain-005-C/)を参照。

```sh
python -m unittest discover -s tests -p 'test_terrain*.py'
python -m implementations.terrain < models/terrain/convex.json
python -m implementations.terrain < models/terrain/saddle.json
python -m implementations.terrain < models/terrain/constrained.json
python -m implementations.terrain --compare < models/terrain/attributes.json
python -m unittest discover -s tests
```

[座標](../interfaces/terrain-space.schema.json)・[地形](../interfaces/terrain.schema.json)・[結果](../interfaces/terrain-result.schema.json)の契約を使う。実行計画は各記録の pipeline.plan。比較では baseline と alternative の各記録に含む。保存時は上記の同一コミット、作業差分なし。別環境では環境欄を切り分け、数値結果、仮定、入力・計画のハッシュを照合する。第004号・第005-A/B号の検証目録は各時点の記録を保った。

固定した仮定での計算から実証や因果を認定しない。最大24工程、入力各軸16要素、地形は基準点と最大15標本。格子の座標を明示する。制約外と未知・欠損を分ける。最適性は status、global_guaranteed とその根拠を参照する。大規模探索や一般の非凸問題などの限界は [MC-ISSUE-015、018、020、022](issues.md) へ引き継ぐ。

## 第005-D号　動的概念地形

2026-12-18。入力・実装・参照例の確定点は `58fcce5a6dd6e01b0cfa5f0db28979af62c3c840`。既存の知識39件、計算対応23件、接続26操作、依存関係と規模上限を変更していない。[仕様](../models/dynamic-terrain.md)・[架空5例](../models/dynamic/README.md)・[検証記録](../verification/catalog-005-D.json)・[保存出力](../verification/evolution-005-D/)。

```sh
python -m unittest discover -s tests -p 'test_evolution*.py'
python -m implementations.evolution < models/dynamic/switch.json
python -m verification.replay_005_D
python -m unittest discover -s tests
```

保存結果は上記の作業差分なしのコミットで採取。再検査用モジュールはこの後の記録コミットに含む。保存時と同じ実行環境で使い、Gitの先端と作業差分フラグだけを比較から除く。実装ダイジェスト、Python、OS、依存パッケージ、浮動小数値が異なる場合は差を個別に調べる。後から照合する場合は catalog のハッシュを記録時点のファイルと比較する。

出力では時刻順の samples、区間ごとの segments、有限連鎖の probability、座標・単位の coordinates を参照。境界の符号変化と切替による違反を分け、切替系全体の安定や実行可能性を断定しない。観測と仮定、固定係数での分布と単一標本路も区別する。残件は [MC-ISSUE-019、020、023](issues.md) を参照。

## 第005-E号　多次元属性分析

2026-12-18。E5 の確認点 `e085913571bdd4097b17d08e194846d0a6aae052` から復旧し、手元の地形接続を再利用した。E7 の検査済み実装は `95794f5de6eede48200e325967f847e7c56f21f1`。数値と実行記録はこのコミットで採取。第005号開始時の知識39件、計算対応23件、接続可能26操作を維持した。実データの実証は未実施。

[仕様と数式](../models/attribute-analysis.md) ・ [入力例・手計算](../models/attributes/README.md) ・ [結果](../verification/attributes-005-E/) ・ [検証目録](../verification/catalog-005-E.json)

```sh
python -m implementations.attributes < models/attributes/quality.json
python -m implementations.attributes < models/attributes/weights.json
python -m implementations.attributes < models/attributes/timeline.json
python -m verification.replay_005_E
python -m unittest discover -s tests
```

- 依頼は [ジョブ](../interfaces/attributes-job.schema.json) の baseline に [断面](../interfaces/attributes.schema.json) を置く。比較は alternative、地形は connection を明示。尺度に応じた取扱い、重み、欠損、出典を確認する。各断面16対象・16属性、静的地形15対象、動的地形4軸の上限がある。課題024・025は [課題台帳](issues.md) で継続する。
- [出力](../interfaces/attributes-result.schema.json) の views は対象・時刻別の数値。時系列では baseline_frame と baseline_scores で初回座標にそろえる。local_scores は各断面固有。比較不能時に null をゼロ補完しない。投影の情報損失と各時点での群の再推定を区別する。数値の位置に密度や価値の意味を自動付与しない。
- 保存時と同じ Python・依存パッケージ・実装で照合する。再実行スクリプトは元記録の SHA と未変更状態を先に検査し、比較時にコミット SHA と作業差分フラグだけを除く。過去版の目録はそれぞれの記録コミットと照合する。

## 第005-F号　分布・概念地形の可視化

基準は `061a88015ef8a715dfd0797c880fe6a962172c5e`。実装・補正・統合検査の確定点は `012a61d98c8d1efefd7dd1ae2cd69f19c16efbf7`。図版と目録を含む先端は [作業履歴](https://github.com/kiinoneko/MathCat/commits/directive-005/) で確認する。[参照図13例](../models/visuals/README.md)・[表示規則](../models/visualization.md)・[入出力](../interfaces/visualization.md)・[検証目録](../verification/catalog-005-F.json) が対応する。

```sh
python -m pip install -r requirements-visual.txt
python -m unittest discover -s tests
python -m implementations.registry
python -m implementations.render --check
python -m implementations.catalog --check
python -m verification.replay_005_F
```

- 再検査は保存した C・D・E の12例と制約付きの派生例を読み、同じ環境で13例 × 5形式を各2回生成する。全対象ファイルのハッシュ、数値 JSON・CSV を目録と照合する。画像や HTML の環境差は一覧に出す。同じ描画環境では `--strict-images` を付けて全形式のバイト一致も検査する。将来の改訂後はこの目録を登録したコミットで照合する。
- ファイル生成には `python -m verification.replay_005_F --write /tmp/mathcat-005-f` のように新規ディレクトリを指定する。参照図は全 PNG と複合例の5形式を保存。F5 の入力は `verification/visual-005-F/overlay-source.json`。E3 の再実行依頼に例示用の不等式を1件追加して E を再実行した結果で、既存12例を上書きしていない。
- F は表示処理。知識39件、計算対応23件、接続26操作は維持した。外部の受渡しは入力 JSON に結果全体を入れ、出典を明示する。数値条件・根拠は元の分析に戻る。表示の成功から数学的正当性、現実への適合、因果関係を推定しない。
- 課題026・027は [課題台帳](issues.md) を参照。動的表示は確定系1〜2軸又はマルコフ連鎖。重ね合わせには完全に一致する PCA 基準と固定の場が必要。制約と場を切り替える場合は F4 の段階表示を使う。

## 第005-G号　ネットワーク複合分析

2026-12-19。基点 e6676ac57ba2a09ee82be4244204fe069ba52f94。実装・検査確定点は 707518e93dfd8e47a6f4921cb2b6de20df9aedd5。知識39件、計算対応23件、Bの接続26操作を維持。G は[専用の入力](../interfaces/network.schema.json)を受ける。[仕様・参照モデル・図](../models/network/README.md)、[出力](../interfaces/network-result.schema.json)、[保存値](../verification/network-005-G/)、[検証目録](../verification/catalog-005-G.json)を参照。

```sh
python -m pip install -r requirements-visual.txt
python -m unittest discover -s tests -p 'test_network_*.py'
python -m implementations.network < models/network/layers.json
python -m implementations.network --view overlay < models/network/linked.json
python -m verification.replay_005_G
python -m unittest discover -s tests
```

G7の作業差分なしの状態で2入力の全結果を保存。再検査は同じPython、実装、依存と数値環境で行う。保存した属性・計画の環境を照合し、現在の結果とはGitのコミットと差分フラグだけを除いて比較する。Fの出力は元記録のハッシュを含むため、保存値から21点を各2回生成する。画像の環境差は一覧に出す。同じ描画環境では --strict-images でバイト一致まで確認できる。--write は新規ディレクトリに現在の結果を生成する。将来の変更後は各目録を登録したコミットで照合する。

関係の有無・費用の欠損・対象集合の変化を区別し、実証や権限の推測に用いない。適用限界は[課題017、020、024〜030](issues.md)を参照。実データによる検証・独立査読は未実施。

## 第005-H号　統計・不確実性評価

2026-12-19。基点 fe140de39de74139ebbfec527a473f7227eb51dc。実装・検査確定点 38afd9c4620f00d9063f8db1ed2ef70213f794d4。39登録・23手法・接続26操作を継承。[入力](../interfaces/uncertainty.schema.json)・[出力](../interfaces/uncertainty-result.schema.json)・[仕様・参照図](../models/uncertainty/README.md)・[保存結果](../verification/uncertainty-005-H/)・[検証目録](../verification/catalog-005-H.json)。

```sh
python -m pip install -r requirements-visual.txt
python -m unittest discover -s tests -p 'test_uncertainty_*.py'
python -m implementations.uncertainty < models/uncertainty/readings.json
python -m implementations.uncertainty < models/uncertainty/scenarios.json
python -m verification.replay_005_H
python -m unittest discover -s tests
```

H7の未変更環境で3依頼からJSON・CSV各3件、PNG2件を採取。目録のハッシュと同一実装・依存環境で照合する。--strict-images は同じ描画環境での画像一致を要求する。--write は新規ディレクトリに現在の結果を生成する。正規標本の平均と二値標本の比率、独立誤差の伝播、指定シナリオの感度を区別する。未知の誤差に0を代入しない。中心性を権限とみなさない。実データの校正、実証、外部査読は未実施。[課題016、020、028、031〜033](issues.md)を継続する。各時点の目録は当時の資料登録コミットで検査する。

## 第005-I号　多目的最適化・制約付き意思決定

H完了時の 8b55afa854c172ff83a25349da58cc3941c62409 を継承。復旧時点 c418ea69fe6d87ed3579029025d0079acad5f501 までのI1〜I3を保持し、I4から再開した。I7検査確定点は 90f74e1bdeb5b54ea4b5149a780a5127945668c5。登録庫39件、計算対応23件、接続26操作は維持。Iは専用のJSON契約とCLIで提供する。

- [仕様と4参照例](../models/decision/README.md)・[検証目録](../verification/catalog-005-I.json)・[数値とCSV](../verification/decision-005-I/)・[課題034〜036](issues.md)
- [入力正本](../interfaces/decision.schema.json)・[出力正本](../interfaces/decision-result.schema.json)・[検証手順](../verification/replay_005_I.py)

```sh
python -m implementations.decision < models/decision/portfolio.json
python -m verification.replay_005_I --strict-images
python -m unittest discover -s tests -v
```

既存333件と追加40件。手元の描画環境が異なる場合は通常の再生で画像差を分離する。各号の目録には進捗台帳など更新対象も含まれるため、過去の目録は当時の資料登録コミットで照合する。比較は明示された目的・制約・ケースに限り、局所探索だけで大域性を主張しない。配点の妥当性、現実の最善策、因果、実証や外部査読は未判定。

## 第005-J号　総合機能統合とローカル交換

- [利用ガイド](../interfaces/integration.md)・[交換仕様](../interfaces/exchange.md)・[運用手順](integration.json)・[4分野の入力](../models/integration/README.md)・[統合検証目録](../verification/catalog-005-J.json)
- 検査確定点 a09838729df9e0d2177e466df9a79fd11cdffaef。再現には Python 3.12 と requirements-visual.txt を使用。通常の再生は数値出力と登録済みファイルを照合し、画像の実行環境差を報告する。--strict-images は保存画像2点の一致も要求する。--history は A〜I の履歴を含む Git クローンが必要。全応答と環境依存の3図は同一実行環境で2回照合する。

```sh
python -m implementations.integration.catalog --check
python -m unittest discover -s tests -v
python -m verification.replay_005_J --history --strict-images
```

## 再開地点

[台帳](progress-005.md)で最終資料のSHAと両CIを確認し、PRが未作成なら既存PRを照合してから作成する。作成済みならPRの検査結果とレビュー状態を確認する。mainへの統合は別途承認を待つ。[次号への引継書](handover-006.md)は登録のみ。次号の実施は新指令を待つ。
