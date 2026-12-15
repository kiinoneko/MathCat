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

## 第005-A号の成果と次回の確認点

- [登録規格](../governance/composite-model.md)と [Schema](../governance/composite-model.schema.json) はモデルの記述用。既存の [単一手法の依頼](../interfaces/README.md)と区別する。知識39件・計算対応23件は変更していない。運用上の再開地点は[専用台帳](progress-005.md)の「現在地」を優先する。
- [記入例](../models/examples/composite-model.json)は架空の状態 A、B の分布を比較する。値は仮定、ID は例示、検証欄には検査方法を記した。依存関係の記述が通っても、実行可能性や実証の完了を示すものではない。
- 005-B の最初の確認対象は、[既存の応用手法](../interfaces/applied.md)での `markov` の有理数文字列の配列と、`information` の数値の二次元表。状態の順序、形状、単位、変換精度と成立条件を照合し、変換不能時の扱いを先に定める。現時点で連続実行、変換、分岐、実行履歴の実装はない。
- 未解決の [MC-ISSUE-020](issues.md) は継続する。実データへの適合と外部連携、最終報告、PR は未実施。第005-B号から先の作業は次の指令を待つ。

### 検査の再現

```sh
python -m implementations.composite_model < models/examples/composite-model.json
python -m unittest discover -s tests -p test_composite_model.py
```

全体は [README の再現手順](../README.md)で確認する。第004号の検証スナップショットはその時点の記録として保持する。
