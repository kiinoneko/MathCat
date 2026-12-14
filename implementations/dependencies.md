# 第002号の依存判断

[固定版](../requirements-dev.txt)をpipで導入。既存のjsonschema 4.26.0（MIT）に、SymPy 1.14.0 とその依存 mpmath 1.3.0（いずれも BSD-3-Clause）を追加。配布メタデータと同梱LICENSEを確認。ライブラリは同梱しない。再配布時は各配布物の著作権・条件・免責表示を保持し、個別収録物の条件と名称による推奨の禁止にも従う。MathCatの配布条件は別途未決。

有理数・根号・記号微分を扱うためSymPyを選択。NumPy・SciPyの浮動小数点解法は大規模数値計算の候補だが、今回は小規模な厳密計算を優先し実行依存に含めない。

## 第004号

NumPy 2.3.5（BSD-3-Clause）を密行列分解と倍精度配列に使用。Python 3.11/3.12 で requirements-dev.txt を導入する。ライブラリは同梱しない。バイナリ配布時は各wheelのLICENSEに含まれるOpenBLAS等の通知も確認する。BLASやOS間で末尾桁、基底の符号、縮退部分空間の基底は変わり得る。

SciPy 1.17.0（BSD-3-Clause）は統計分布・数値最適化に利用する。配布版のメタデータおよび scipy.stats.t の文書で標準化と分位点を確認。固定版の導入にはPython 3.11以上が必要。NetworkX と statsmodels は今回の小規模な計算では不要。
