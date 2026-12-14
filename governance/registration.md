# 知識標準登録規格 v0.1.0

正本：[JSON Schema](knowledge.schema.json)（Draft 2020-12）。全フィールド必須。JSONの数式はLaTeX文字列。空欄を避け、非該当の場合も理由を書く。未検証段階の `verification.record` のみnullを許す。

| 指令上の項目 | JSONキー |
|---|---|
| 一意番号・名称・種別 | id / name / kind |
| 数学的分類 | classification.local / msc2020 / granularity |
| 定義・数式 | definition / formulas |
| 成立条件・仮定 | conditions / assumptions |
| 証明・導出過程 | proof.path / method |
| 適用範囲・適用限界 | scope / limitations |
| 反例 | counterexamples（条件下に存在しなければ条件を外した例） |
| 計算例 | examples（入力と期待値） |
| 実装方法 | implementation（path / symbol / method） |
| 関連知識・応用可能性 | related / applications |
| 原典・出典 | sources（出典台帳のID） |
| 検証状態 | verification（数学的状態と実証状態を分離） |
| 更新履歴 | history（date / version / change） |

## IDと重複
`MC-KN-000001`：知識、`MC-ALG-000001`：アルゴリズム、`MC-MOD-000001`：モデル。各名前空間の6桁通番、ゼロ詰め。分類をIDに埋めず再分類でIDを変えない。予約は `inbox` の候補に明記し、リポジトリ内の最大通番と衝突を検査する。並行作業時は登録直前のmainと照合し、既存IDを上書きしない。撤回後も番号を再利用しない。

正式レコードは `knowledge/records/<id>.json`、表示は `knowledge/<id>.md`、証明は `proofs/<id>.md`。モデル仕様は `models/`、アルゴリズム仕様は `algorithms/` を追加参照する。JSONと表示の乖離を検査する。

## 検証状態
`candidate`：inboxのみ。`verified`：証明又は定義の整合、出典、実装を記録した範囲で正式登録。`withdrawn`：誤り等により提供停止、記録を保持。正式領域ではcandidateを拒否する。実証は `not_applicable / not_tested / supported / refuted` で別管理する。モデルのverifiedは現実への妥当性の認定ではない。

数学的検証後の昇格は機械検査だけでは完了しない。検証者が定義域・証明・反例・引用箇所を読み、検証記録を作成する。数値実験は補助証拠としてのみ扱う。
