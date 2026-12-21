# 外部利用のためのローカル交換仕様 v0.1.0

[交換規格](exchange.schema.json)・[共通依頼](integration.schema.json)・[共通結果](integration-result.schema.json)・[識別子一覧](capabilities.json)・[参照実装](../implementations/integration/adapter.py) を対応させる。UTF-8 JSON 一件を標準入力から読み、標準出力に一件を返す。通信、外部コードのロード、原典の自動取得は行わない。

## 責任範囲

利用側はデータの入手権限、母集団、欠損、単位・尺度、仮定、重みの根拠、分野固有の判断を担当する。source.repository、revision、locator に利用側の固定版と原データの位置、basis に根拠の区分を記す。raw は渡してよい原記録の抜粋、mapping は全工程IDごとの変換説明。個人情報・秘密を含めない。MathCat は原記録と入力の意味的一致や出所の真偽を認定しない。

提供側は閉じた機能集合、入出力検査、依存・上限の管理、数理結果と証跡を担当する。提供者名 MathCat、交換版、全使用機能のIDと版を完全一致で照合する。破壊的変更はメジャー、互換追加はマイナー、訂正はパッチを更新し、自動降格や暗黙変換を行わない。利用側は提供コミット・依存版を固定し、契約更新時に検算をやり直す。

## 参照アダプター

1. 利用側の pack が job、raw、mapping を受け、必要機能表 requirements、原記録と依頼のダイジェストを付与する。
2. 提供側の serve が依頼を照合してから実行し、依頼ハッシュと report を返す。
3. 利用側の check は request と response を一つのオブジェクトに入れて受け取り、版・工程・出典・順序・結果・証跡を照合する。依頼と同じ提供版の検証ファイルを使う。compatible は形式上の互換性であり、実行状態は status で別に確認する。

ハッシュは Python の json.dumps に sort_keys=True、ensure_ascii=False、allow_nan=False、separators=(',',':') を指定し UTF-8 化した SHA-256。各封筒自身の sha256 は算出時に除外。原ファイルのバイト列、送信者認証、署名、改ざんに対する真正性保証とは異なる。信頼できる提供元とのローカル照合に限定する。

依頼は封筒込み262144バイト、深さ20、最大8工程、工程の結果は再符号化して2 MiB以内、check 入力は20 MiBまで。既存の各数理機能の制限も適用する。終了値0は実行成功、1は部分失敗又は失敗、2は契約拒否。最適性等の判定は各結果を読む。中断時は固定版・原記録・依頼を保存し、照合して再実行する。外部リポジトリへの書込みや常駐サービス化は対象外。

## 第006号　ローカルで1件を通して実行する場合

Python 内で依頼生成から応答検査までを一度に行うときは、次のように検査済みの規格を同じ依頼の中で再利用できる。既存の個別操作と JSON 形式は変わらない。

```python
from implementations.integration.adapter import exchange
from implementations.registry import ROOT, read

example = read(ROOT / "models/integration/transport.json")
request, response, receipt = exchange(**example, reuse_schemas=True)
if not receipt["compatible"] or receipt["status"] != "ok":
    raise ValueError("incomplete exchange")
```

- 既定値は False。呼出し側が Python で True を指定した1件だけに適用する。外部 JSON にこのスイッチや検査状態を追加しない。外部の入力は引き続き厳密に解析し、サイズ・深度・工程・演算量の上限を守る。
- 対象は、交換、統合依頼、統合結果、計算依頼、計算応答、知識登録票、検証記録の7規格。全てローカルの自己完結した固定規格で、同じ検査器・設定を前提にする。規格の全バイトを毎回読み、前回成功した同じパスの内容と一致したときだけ規格自体の再検査を省く。個別の値と形式は毎回確認する。
- 読取・解析・規格検査の失敗で以前の成功記録を破棄する。通常終了と例外終了の両方で検査記録を消去する。登録票・検証証跡、来歴、入力・出力、演算結果の検査を省略しない。
- 一つの同期呼出しにローカルな状態を明示的に渡す。並行する呼出しが状態を共有することはない。非同期の処理移動やプロセスをまたぐ再利用には対応しない。外部参照、検査器、対象規格の変更時は適用範囲を再確認するまで False を使う。
- 合成関数の微分は function、a、b、point を使い、order は指定しない。局所展開では op に local を指定し、order は0〜16の整数とする。
