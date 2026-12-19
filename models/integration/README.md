# 第005-J号　分野をまたぐ参照モデル

全例が架空のデータで、raw に原記録、mapping に換算と対応、job に計算条件を収める。外部サイト、実在の自治体・企業・交通機関とは接続しない。原記録の意味と仮定の採否は利用側が判断する。

| 分野・入力 | 接続と検算 | 解釈の限界 |
|---|---|---|
| [自然科学](science.json) | C・D→F。二次ポテンシャルの初期値22と、時刻 t での変位 (2+2⁻ᵗ, −(−1)ᵗ) を5点で比較。地形と軌道を描画。 | 外部駆動の仮定。勾配から時間則を導いた例ではない。 |
| [工学・生産管理](industry.json) | E・H→I。所要長と評価点の4行に、反復測定から推定した平均10 m と95%信頼区間の下端約8.037 m を別々に適用。選択が p4 から p1・p2 の同率に変わる。 | 平均の下端は個々の材料の保証下限ではない。 |
| [経済・行政](public.json) | I。納税者負担の予算上限を6から5に変更し、便益仮定も変更。時間・枠数を含め8通りの最悪時評価で a と b の組 i6、得点 −4。 | 仮の便益点と作業時間の等配点。因果・実益・配点の社会的妥当性は未確認。 |
| [交通・ネットワーク](transport.json) | G→I。s→a→b→t の最短4分と、有向網全体の最大輸送量5 kg を検算。 | 1断面。混雑や時間帯をまたぐ移動は扱わない。 |

共通の交換例はリポジトリ直下で次のように実行する。対象を変えるときは入力ファイル名を変更する。

```sh
export EXAMPLE_DIR="$(mktemp -d)"
python -m implementations.integration.adapter pack < models/integration/industry.json > "$EXAMPLE_DIR/request.json"
python -m implementations.integration.adapter serve < "$EXAMPLE_DIR/request.json" > "$EXAMPLE_DIR/response.json"
python -c 'import json, os; print(json.dumps({k:json.load(open(os.path.join(os.environ["EXAMPLE_DIR"],k+".json"),encoding="utf-8")) for k in ("request","response")},ensure_ascii=False))' | python -m implementations.integration.adapter check
```

[交換規格と役割分担](../../interfaces/exchange.md)を参照。実行結果には提供側の環境情報が含まれる。JSON出力をリポジトリ内に作ると未追跡の作業ファイルになるため、証跡採取時は別の作業ディレクトリを指定する。

## 保存出力

[数値抜粋・CSV](../../verification/integration-005-J/)には、各依頼のハッシュと比較に使った原単位の値を保存した。全応答は上の手順で再生成できる。下図の番号は候補列又は描画用の配置に対応する。

![架空の事業選択と制約別の余裕](public.png)

![輸送網の確認済み有向辺と隣接行列](transport.png)
