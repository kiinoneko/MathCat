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

## 工程3　回帰試験と処理時間の比較

2026-12-22 JST。既存403件と新規14件の計417件が合格した。所要141.705秒。追加した試験は微分と交換4件、規格検査の再利用と分離10件。各工程の部分試験はこの合計に加算しない。

[計測処理](../verification/benchmark_006.py)では同じ修正版の同じ依頼を使い、各条件で通常と再利用の実行順を交互に入れ替えた。3条件の順列を一度ずつ使い、各6組、計36回の実行を行った。全18組で依頼・応答・確認結果が一致し、実行回数が計画通りで、実時間・CPU時間ともに再利用側が短かった。

| 公開例に基づく条件 | 通常の実時間 | 再利用の実時間 | 実時間短縮率 | 通常のCPU時間 | 再利用のCPU時間 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 合成関数の微分1件 | 288.60 ms | 155.77 ms | 46.02% | 287.09 ms | 154.23 ms |
| 二次ポテンシャル8件 | 1618.50 ms | 196.87 ms | 87.84% | 1616.39 ms | 195.34 ms |
| 最短経路と二次ポテンシャル各4件 | 1610.52 ms | 206.89 ms | 87.15% | 1608.11 ms | 205.23 ms |

時刻と各試行のナノ秒値は[計測記録](../verification/benchmark-006.json)を参照。表の時間は各方式の中央値。短縮率は1から再利用側の中央値を通常側の中央値で割った値を引いたもの。起動・入力作成・結果の比較を除き、依頼生成から確認までを同一プロセス内で計測した。計測用の作業領域には Git 履歴を含めていない。依存版は requirements-visual.txt に従った。環境や処理内容で差が変わるため、費用、電力、実運用での短縮率は推定しない。

### 再現手順

リポジトリ直下で依存版を合わせて実行する。保存結果の照合に処理時間の再計測は必要ない。再計測する場合のみ `python3 -B -m verification.benchmark_006` を別の出力先で実行する。

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 MPLBACKEND=Agg
python3 -B -m unittest discover -s tests -v
python3 -B -m implementations.registry
python3 -B -m implementations.render --check
python3 -B -m implementations.catalog --check
python3 -B -m implementations.integration.catalog --check
python3 -B -m implementations.service < interfaces/examples/dijkstra.request.json
python3 -B -m verification.replay_006
```

## 工程4　4分野の出力と検証記録の照合

2026-12-22 JST。科学・産業・公共・交通の公開例を通常の個別操作と検査再利用ありの一括操作で実行した。全4分野で応答全体が一致し、受領結果は成功。第005-J号の保存値に対し、JSON 4件、CSV 4件、PNG 2件の全10件で SHA-256 が一致した。描画環境で差が出る場合は rendering_differences に記録されるため、画像の一致は別途確認する。

[検証目録](../verification/catalog-006.json)の63ファイルを第005-J号の93ファイルに重ね、重複を除いた139ファイルと知識39件を照合した。変更前の目録と実行記録は元の版に残してある。検証目録自身を照合するには配布元の Git 履歴も確認する。

### 引継ぎ

- 第006号はローカルの CPython 3.12.16 で検証した。以後の再開時は基準版、対象ブランチの先頭、未反映の差分、CIの実行対象を照合する。過去の試験結果を新たなCIの結果として扱わない。
- 既存の個別操作は引き続き利用できる。検査の再利用は明示的に選ぶ場合だけ有効。運用範囲の拡大は[継続課題 MC-ISSUE-041](issues.md)の確認後に判断する。独立審査、他のシステムでの採用、現実の実証は未実施。
