# 検証と再検証

[検証規格](standard.md)・[証跡Schema](record.schema.json)・[初期証跡](records/MC-VER-000001.json)。

初期3件は1つの共通検証記録で束ねる。記録中の対象ファイルを変更すると、ハッシュ検査が失敗してJSONサービスの提供も停止する。新しい値に機械的に置き換えるだけで再認定してはならない。

再検証の手順：

1. 変更の影響を受ける証明・条件・実装・参照先を特定し点検する。
2. 必要な検査を実行し、失敗を修正する。独立性・実証の有無は事実どおり記録する。
3. 点検した対象のSHA-256を取得し、対象リスト・方法・結果・日付を記録する。例：`sha256sum implementations/core.py`。
4. `python -m implementations.render` で表示を更新する。生成ファイルのハッシュも記録する。
5. `python -m unittest discover -s tests -v`、`python -m implementations.registry`、`python -m implementations.render --check` を実行する。
6. 知識の更新履歴と進捗を更新し、意味のまとまりでコミットする。

数学的正当性に疑義がある場合は `withdrawn` とし、提供を停止して再調査する。新規登録には別の検証IDを使い、初期記録へ無関係な対象を無制限に加えない。
