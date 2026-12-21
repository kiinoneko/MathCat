# 第006号　外部接続時の微分の修正と規格検査の効率化

基準 [e2bffdbe](https://github.com/kiinoneko/MathCat/commit/e2bffdbe270f5ed60d0cab2572a310fc7babb9e5)。第005号までの知識39件・計算対応23手法・接続26操作と検証目録を継承する。交換仕様 v0.1.0 と入力制約を維持する。作業先は directive-006。

## 工程1　登録例を交換経由で検査

2026-12-22 JST。合成関数の微分 MC-KN-000023 の登録例は、直接実行で成立し、交換経由で失敗した。入力規格が許さない order を共通の計算量検査が参照し KeyError になった。交換の形式に適合していても計算の成功は別に確認する。

次数上限の判定対象を局所展開に限定した。合成関数の微分、局所展開の次数0・16を確認し、次数の余分な指定・欠落・真偽値・負数・17を拒否した。登録済み23手法の各先頭例で、直接実行・交換経由・登録値の一致を確認した。

- 修正前に test_chain が失敗し、修正後に25試験が合格した。CPython 3.12.16 と requirements-visual.txt の依存版を使用。
- 再現コマンドは `PYTHONPATH=tests python3 -B -m unittest -v test_exchange_methods test_differential test_integration_exchange test_integration_regression test_pipeline_engine`。
- [検査コード](../tests/test_exchange_methods.py)と[変更箇所](../implementations/pipeline/control.py)の照合値は最終検証目録に記録する。規格の再利用と時間比較は別工程とする。

## 工程2　同じ依頼内の規格検査を選択的に再利用

2026-12-22 JST。Python のローカル交換に限り、呼出し側が明示して規格検査を再利用できる。無指定時と個別の pack / serve / check は従来の検査を行う。局所変数を内部処理に渡し、終了・例外の双方で消去する。関数の差替え、スレッド間の共有、常駐の状態を要しない。JSON からは選択できない。

- 8工程の依頼で規格検査68回から7回、個別データ検査68回、演算8回。既存の呼出しとの応答・証跡の一致を確認した。
- 3スレッドの6依頼で一つを中断し、他の処理、同一スレッドでの再試行、全状態の解放を確認。規格の同サイズ・同時刻更新、読取失敗、破損、復旧、対象外、形式制約、部分失敗も点検した。
- 変更前の登録検証37件について全対象のハッシュを照合後、変更した共通実装の参照だけを更新し再検証の経緯を追記した。知識、証明、数学の計算実装、JSON 形式は変更していない。
- `PYTHONPATH=tests python3 -B -m unittest -v test_schema_reuse test_service test_registry test_integration_operations` の23件が合格。登録39件、表示・索引・機能目録・経路CLIの出力例を照合した。
