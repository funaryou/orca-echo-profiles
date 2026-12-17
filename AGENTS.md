## プロファイルのコミットとタグ

- macOSの変更は `mac:`、Windowsの変更は `win:` で始まる別々のコミットにします。両OSを更新した場合も、同じコミットに入れません。
- 対象OSの `profiles/mac/` または `profiles/win/` のJSONと関連するREADMEの変更をまとめます。配置図の生成とコミットは GitHub Actions に任せます。
- OS別のコミットには注釈付きタグを付けます。macOSは `mac-vMAJOR.MINOR.PATCH`、Windowsは `win-vMAJOR.MINOR.PATCH` 形式とし、それぞれ直近の同じ接頭辞のタグから独立してバージョンを進めます。タグのバージョンはリポジトリで管理します。エクスポートJSONの `version` はLauncherの値を保持します。
- 生成スクリプトやリポジトリ全体に関する共通の変更は、OS別のプロファイル変更から分けてコミットします。共通コミットにOS別タグは付けません。
- GitHubにプッシュするときは、各OSのコミットと対応するタグもプッシュします。公開済みのタグは付け替えません。

## 自動処理

- 各クローンで[READMEの初回設定](README.md#初回設定)を行い、作業前に `git pull --ff-only --tags` を実行します。
- `pre-commit` がステージ済みのファイルを確認します。OS間の混在や共通ファイルとの混在を拒否します。`commit-msg` が接頭辞を検証します。フックを迂回する `--no-verify` は使いません。
- `post-commit` が対象OSのローカル最大バージョンの末尾を1つ増やし、初回は `1.0.0` から開始します。タグ作成に失敗してもコミットは成立するため、公開前に `git tag --points-at HEAD` で確認します。
- `main` へのプッシュ後、GitHub Actions が配置図の差分をOS別にコミットします。生成図だけの自動コミットはバージョン更新の対象外です。
- OS別タグのプッシュで、そのタグ時点のJSONを GitHub Releases に添付します。既存タグには Actions の「Release profile」からタグ名を指定して実行できます。
