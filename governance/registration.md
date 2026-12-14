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

## 第003号の追補

既存の 0.1.0 は実装パス・関数・実装方法が必須。追加した 0.2.0 は理論を登録する形式で、定義・定理を対象に implementation は明示的に null とする。例の input と expected は手計算の記述である。計算を提供する場合は実装・検査・検証記録とサービス契約を揃え、同じ ID のまま対応形式へ移行する。計算サービスの通信版は 0.1.0 のまま。

各 ID につき knowledge/connections に [対応票](connection.schema.json) を置く。field と MSC 分類の粒度は異なる。prerequisites は理解に必要な知識、derived_from は実際の導出に使った登録結果、generalizes は一般化する対象、specializes はより一般の対象を指す。値は接続理由。関係が未登録なら空の辞書とし、論理的に独立だという主張はしない。両向きの重複入力を避けるため逆引きは自動生成する。related は従来の自由な関連参照として維持する。前提・導出元と一般化の階層はそれぞれ循環を禁じる。

problems のキーは [目的一覧](../knowledge/problems.json)、値は選別条件。inputs は必要な入力、alternatives は代替案と使い分け、source_locators は出典 ID ごとの参照箇所。代替案は理論を含み、実装の有無は method と提供範囲で確認する。実証のない応用例は仮定として扱う。理論の検証では実装検査欄に非該当の理由と例の確認方法を残し、証明・出典・対応票・表示・検査のハッシュを固定する。
