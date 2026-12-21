# MathCat

数学を蓄積し、あらゆる学問を接続する

数学的知識・証明・モデル・アルゴリズムを蓄積・検証し、あらゆる学問に数理的手段を提供する独立した専門機関です。特定の学問・産業・政治思想・用途に従属しません。

**設立指令 第001号：基盤整備完了（v0.1.0、2026-12-14）。** 数学全般を段階的に収容できる分類・登録・検証・外部連携の仕組みと、3件の試験登録を提供します。全数学の知識収集を完了したという意味ではありません。

**拡充指令 第002号（2026-12-14）** 6分野の基礎演算を追加し、計9件を登録しました。[拡充報告書](operations/report-002.md)に検証範囲と残件、[追加手法](interfaces/extended.md)にPython・JSONの引数と出力をまとめています。

**拡充指令 第003号（2026-12-15）** 30分野から理論30件を追加し、計39件を登録しました。既存の9件には計算機能があります。[拡充報告書](operations/report-003.md)で各段階の検査と残件を確認できます。

**拡充指令 第004号**　39件の知識のうち23件で計算できます。[分野別の達成範囲と残件](operations/report-004.md)・[追加手法の入力と結果](interfaces/applied.md)を参照してください。

**第005号の作業ブランチ**　[複合モデル登録](governance/composite-model.md)・[数理機能の接続](interfaces/pipeline.md)・[静的概念地形](models/static-terrain.md)・[動的概念地形](models/dynamic-terrain.md)・[多次元属性分析](models/attribute-analysis.md)・[分布と地形の可視化](models/visualization.md)・[ネットワーク複合分析](models/network/README.md)・[統計と不確実性の評価](models/uncertainty/README.md)・[多目的最適化と資源配分](models/decision/README.md)を利用できます。[進捗と適用範囲](operations/progress-005.md)も確認してください。

## 第006号　外部接続と規格検査

合成関数の微分を交換経由で利用できるよう、次数検査の対象を局所展開に限定した。直接実行と交換の両方で登録例を照合する。同期処理の1依頼内で規格検査の再利用を選択できる。既定は無効。入力・応答の検査は毎回実行する。

[利用例と適用条件](interfaces/exchange.md) ・ [進捗と再現手順](operations/progress-006.md) ・ [検証目録](verification/catalog-006.json)

第005-J号の目録と再生プログラムは当時の保存版に対応する。第006号では `python -m verification.replay_006` で更新分を含む検証と4分野の再生を行う。第005-J号の保存版を再検査する場合は基準コミット e2bffdbe を使用する。

## 統合利用

[利用ガイド](interfaces/integration.md)・[機能目録](interfaces/capabilities.json)・[外部交換仕様](interfaces/exchange.md)・[架空の4分野で試す](models/integration/README.md)・[統合検証目録](verification/catalog-005-J.json)

Python 3.11 / 3.12 と requirements-visual.txt の環境で、目的から利用できる機能と必要な入力を確認できます。外部接続は標準入出力で JSON を交換するローカル参照実装です。

```sh
python -m implementations.integration --guide 配分
python -m implementations.integration --search 経路
python -m implementations.integration.catalog --check
python -m verification.replay_006
```

## 数学の手法を探す

[目的・分野から探す](knowledge/index.md)　[知識のつながりをたどる](knowledge/relations.md)

手法名が分からないときは、[経路を探索する](knowledge/problems/path.md)、[不確実性を評価する](knowledge/problems/uncertainty.md) などの目的を選びます。具体的な問いから候補を絞り、入力・成立条件・限界・代替案を比べられます。計算欄に `method` 名がある項目は JSON で依頼できます。

## 案内

| 目的 | 参照先 |
|---|---|
| 目的・禁止事項 | [基本規程](governance/charter.md)・[AGENTS.md](AGENTS.md) |
| 全体設計・配置 | [基本仕様](governance/specification.md) |
| 数学の分類 | [MSC2020との対応](taxonomy/README.md)（63大分類、独自12区分） |
| 知識を登録する | [標準登録規格](governance/registration.md)・[JSON Schema](governance/knowledge.schema.json) |
| 発見を持ち込む | [受付工程](inbox/README.md)・[受付テンプレート](inbox/template.json) |
| 正当性・実装を検証する | [検証規格](verification/standard.md)・[検証記録](verification/records/MC-VER-000001.json) |
| 他のリポジトリから使う | [外部連携仕様](interfaces/README.md)・[実装仕様](implementations/README.md) |
| 複数属性の関係・群・変動を調べる | [入出力と分析条件](models/attribute-analysis.md)・[3例と手計算](models/attributes/README.md) |
| 概念的地形を作る | [地形モデル仕様](models/terrain-framework.md)・[静的地形の4例と検算](models/terrain/README.md)・[応用例](applications/abstract-state-example.md) |
| 状態の時間変化・境界通過・確率遷移を調べる | [動的地形の仕様](models/dynamic-terrain.md)・[5例と解析解](models/dynamic/README.md) |
| 数値と図を外部で利用する | [参照図13例](models/visuals/README.md)・[可視化の入出力と再現手順](interfaces/visualization.md)・[検証目録](verification/catalog-005-F.json) |
| 関係・経路・中心性・集団・時点と層の変化を調べる | [ネットワーク規格と参照図](models/network/README.md)・[入力](interfaces/network.schema.json)・[検証目録](verification/catalog-005-G.json) |
| 推定・検定・誤差伝播と頑健性を調べる | [統計規格と3参照例](models/uncertainty/README.md)・[入力](interfaces/uncertainty.schema.json)・[検証目録](verification/catalog-005-H.json) |
| 目的間の競合・資源制約・条件変更を比較する | [意思決定規格と4参照例](models/decision/README.md)・[入力](interfaces/decision.schema.json)・[検証目録](verification/catalog-005-I.json) |
| 指令と進捗 | [要件対応](operations/directive-001.md)・[進捗](operations/progress.md)・[設立報告](operations/establishment-report-001.md) |
| 未解決事項 | [課題台帳](operations/issues.md) |

## 試験登録

| ID | 内容 | 実装 |
|---|---|---|
| [MC-KN-000001](knowledge/MC-KN-000001.md) | 実数有限次元のCauchy–Schwarz不等式 | 内積平方・上界・差 |
| [MC-ALG-000001](knowledge/MC-ALG-000001.md) | 非負重みのDijkstra法 | 距離・最短路の前駆頂点 |
| [MC-MOD-000001](knowledge/MC-MOD-000001.md) | 対角二次ポテンシャル | 値・勾配・重み感度・最小点 |

数学的証明、実装検査、数値実験、現実の実証を区別します。試験登録の検証はAIによる自己点検で、独立査読・機械形式証明は未実施。地形モデルの重みと状態は説明用の仮定であり、現実の因果関係の証明ではありません。

## 再現手順

Python 3.11以上。リポジトリのルートで実行します。

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-visual.txt
python -m unittest discover -s tests -v
python -m implementations.registry
python -m implementations.render --check
python -m implementations.catalog --check
python -m implementations.service < interfaces/examples/dijkstra.request.json
```

Windowsでは環境の有効化を `.venv\Scripts\activate` に読み替えます。結果は [出力例](interfaces/examples/dijkstra.response.json) と一致します。この例の数値結果は有理数文字列、未到達距離はnull。成功時終了コード0、入力不正・未対応・検証欠損は2です。

例えば、2状態間を移動する確率が一定なら以下のように候補を調べ、[例](interfaces/examples/markov.request.json)を実行できます。初期状態から毎回確率1/2で吸収状態へ移るとき、3段後の分布は `["1/8", "7/8"]` です。

```sh
python -m implementations.explore --field 確率過程 --implemented
python -m implementations.service < interfaces/examples/markov.request.json
```

知識や接続データの変更後は `python -m implementations.render` と `python -m implementations.catalog` で表示を更新します。

GitHub ActionsでもPython 3.11/3.12の検査を設定しています。各コミットの実行状態はActionsで確認してください。登録Schemaと出典・証跡を検査する仕組みは数学的証明の自動認定器ではありません。

MathCat独自成果の配布ライセンスは未指定です。第三者の原典・教材は出典台帳で管理し、本文・動画・字幕を無断転載しません。
