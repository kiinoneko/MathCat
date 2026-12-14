# MathCat 拡充報告書 第003号

2026-12-15 完了。[候補一覧](../inbox/directive-003.md)の5群30分野から各1件を正式登録した。保留は0件。第001号・第002号の9件を含む計39件を[目的・分野別索引](../knowledge/index.md)で検索できる。このうち9件は Python と JSON で計算できる。今回の30件は理論専用で、計算用の `implementation` は `null` とした。

## 何を調べられるか

| 群 | MC-KN 番号末尾 | 問いの例 | 読み始める項目 |
|---|---|---|---|
| 数学の基礎 | 008〜013 | 二つの集合に共通する要素を二重に数えていないか | [包除原理](../knowledge/MC-KN-000008.md) |
| 基本数学 | 014〜019 | 線形変換で失われる自由度はいくつか | [階数・零化次数定理](../knowledge/MC-KN-000015.md) |
| 解析数学 | 020〜025 | 経路に沿った積分を両端だけで求められるか | [勾配場の線積分](../knowledge/MC-KN-000025.md) |
| 不確実性及び情報 | 026〜031 | 標本から求めた比率の誤差をどこまで抑えられるか | [標本比率と誤差上界](../knowledge/MC-KN-000029.md) |
| 構造及び最適化 | 032〜037 | 局所的な最小値で全体の最小値も保証できるか | [凸最小化の条件](../knowledge/MC-KN-000035.md) |

[8つの目的](../knowledge/index.md)ごとに、具体的な問い、入力、成立条件、限界、代替案を並べた。例えば [不確実性の評価](../knowledge/problems/uncertainty.md) では、値が同じ 1、3、5 でも、等確率の母集団全体なら既存の `probability` で母分散 8/3 を求める。独立同分布の標本として母分散を推定するなら [不偏分散](../proofs/MC-KN-000027.md) は 4 になる。どちらを選ぶかは抽出設計による。

[相互参照表](../knowledge/relations.md)には前提30件、導出元19件、一般化3件、特殊化1件の関係を理由付きで登録した。逆引きは集計に含めていない。[線積分の導出](../knowledge/relations.md#mc-kn-000025)からは、曲線に沿う連鎖律と微積分の基本定理の両方を参照できる。一般化と特殊化の逆引き表示は[統合検査で修正](https://github.com/kiinoneko/MathCat/commit/2c8fb21967ecd4e806a42f8ed865dfeb36c819ad)した。

## 復旧と段階別の確認

第002号の統合時点 `144d2a1` から、数式の分断修正、候補受付、登録規格の追補、資料調査を経た [dd0e4cf](https://github.com/kiinoneko/MathCat/commit/dd0e4cffa352a2554e0d317ee7555f1727afee19) を復旧の基点とした。手元に残っていた集合論と数理論理学の2件を再検査し、残り28件を番号順に登録した。

各分野の[進捗と個別点検](progress.md)、[証明](../proofs/)、[出典台帳](../sources/catalog.json)、[検証記録](../verification/records/)を参照。1件ずつコミットし、2〜3件ごとに main に反映した。下表の検査は各回の最終コミットに対する GitHub Actions の結果。

| MC-KN 番号末尾 | 反映時点 | 自動検査 |
|---|---|---|
| 008〜009 | [5984ff0](https://github.com/kiinoneko/MathCat/commit/5984ff013448947293fee773263d135cf4993517) | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49339417319) |
| 010〜011 | [c3dfb0c](https://github.com/kiinoneko/MathCat/commit/c3dfb0c9b4a275331b589dd900de0310d6298160) | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49339606398) |
| 012〜013 | [b40496e](https://github.com/kiinoneko/MathCat/commit/b40496e8299aec1eba086b88cfa6fa06f0e6e8de) | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49339735831) |
| 014〜016 | [76d89d6](https://github.com/kiinoneko/MathCat/commit/76d89d678865b9c00749a1bc3056ff5a06715c55) | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49339937866) |
| 017〜019 | [b07781e](https://github.com/kiinoneko/MathCat/commit/b07781ee7b307dccdd1e1f68c65d33c65ffb89e3) | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49340131112) |
| 020〜022 | [4181515](https://github.com/kiinoneko/MathCat/commit/41815155379765f8f45e6db7324b05f43713a70c) | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49340346241) |
| 023〜025 | [60ad2dc](https://github.com/kiinoneko/MathCat/commit/60ad2dcbc4347b679e5b95a885e617178d4e80a5) | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49340549994) |
| 026〜028 | [2dab03f](https://github.com/kiinoneko/MathCat/commit/2dab03f35d302f0eb83f86758871a048fbffae77) | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49340760103) |
| 029〜031 | [cd22ec8](https://github.com/kiinoneko/MathCat/commit/cd22ec83f324b3b88057b565854301aece3988f4) | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49340966272) |
| 032〜034 | [487763a](https://github.com/kiinoneko/MathCat/commit/487763a495c63c36f8da59f96ec054553ce1239b) | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49341178972) |
| 035〜037 | [d0ab485](https://github.com/kiinoneko/MathCat/commit/d0ab485a677997efce61356f408e8576342cdf69) | [合格](https://github.com/kiinoneko/MathCat/actions/runs/49341396988) |

## 検証範囲と引継ぎ

- [再現手順](../README.md)に沿い、Python 3.12.16 で52テスト、39件の登録・出典・証跡・表示、索引10ページと内部リンク689か所、既存の Dijkstra 法の出力例を照合した。[索引の検査結果とハッシュ](../verification/catalog-003.json)を記録し、[GitHub Actions](https://github.com/kiinoneko/MathCat/actions/runs/49342496752)でも Python 3.11 と 3.12 の検査に合格した。
- 各項目の定義、条件、導出、反例、計算例を AI が自己点検した。独立査読・形式証明・歴史的初出の確定は未実施。抽出仮定やモデルの係数が現実に妥当かは、利用先で別途検証する。
- 目的検索は登録した日本語の目的名またはキーを使う。代替案には計算機能のないものも含む。第004号以降の実装候補と継続事項は[課題台帳](issues.md)に記録した。
