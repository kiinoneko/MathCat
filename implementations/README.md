# 参照実装

Python 3.11以上、検査用依存は requirements-dev.txt。3手法は core.py、JSON受付は service.py、整合検査は registry.py、表示生成は render.py。

intはそのまま、floatはPythonが保持する二進浮動小数点値をFractionで厳密に有理数化する。例：0.5は1/2、0.1は二進近似値に対応する分数。結果は整数又は「分子/分母」の文字列なのでオーバーフローによるInfinityや小さな数の消失を回避するが、十進小数の入力意図・測定誤差までは補正しない。受信側は有理数として読むか精度を指定して数値化する。

巨大入力・高ビット長では処理時間/メモリが増える。信頼できない入力を公開サービスにする場合の容量・時間制限は依頼元の実行環境で設定する。本実装はローカル参照CLIである。

```sh
python -m implementations.service < interfaces/examples/dijkstra.request.json
```

成功は終了コード0、入力不正・未対応・検証欠損はJSONエラーを出して終了コード2。関数呼出しでは不正入力にValueError。数学的検証記録とデータ由来の申告は別物である。

## 第002号

[追加手法](../interfaces/extended.md)は各手法と同名のモジュール・関数で提供。例えば `from implementations.linear import linear` の後に `linear(op="det", a=[[1,2],[3,4]])` を呼ぶと `{"determinant": "-2"}` を得る。引数の不足・型不正ではTypeErrorまたはValueError。CLI経由なら検証記録も確認する。記号式の表記は[依存版](dependencies.md)に依存し、文字列を実行しない。
