## プロファイルのコミットとタグ

- macOSの変更は `mac:`、Windowsの変更は `win:` で始まる別々のコミットにします。両OSを更新した場合も、同じコミットに入れません。
- 対象OSの `profiles/mac/` または `profiles/win/` のJSONと関連するREADMEの変更をまとめます。配置図の生成とコミットは GitHub Actions に任せます。
- GitHub Actions がOS別のコミットに注釈付きタグを付けます。macOSは `mac-vMAJOR.MINOR.PATCH`、Windowsは `win-vMAJOR.MINOR.PATCH` 形式とし、それぞれ直近の同じ接頭辞のタグから独立してバージョンを進めます。タグのバージョンはリポジトリで管理します。エクスポートJSONの `version` はLauncherの値を保持します。
- 生成スクリプトやリポジトリ全体に関する共通の変更は、OS別のプロファイル変更から分けてコミットします。共通コミットにOS別タグは付けません。
- ローカルでは `main` をプッシュします。タグの作成と送信は GitHub Actions に任せます。公開済みのタグは付け替えません。

## 自動処理

- 各クローンで[READMEの初回設定](README.md#初回設定)を行います。
- `pre-commit` がOS間の混在や共通ファイルとの混在を拒否します。`commit-msg` が接頭辞を検証します。フックを迂回する `--no-verify` は使いません。
- 「Release profile」は各OSの最新タグ以降に対象フォルダを変更したコミットを古い順に処理し、末尾の番号を1つずつ増やします。タグ時点のJSONを GitHub Releases に添付します。途中で失敗した場合は同じワークフローを再実行できます。
- 「Update keymaps」はJSON更新時に配置図を生成し、`keymaps` ブランチにOS別にコミットします。生成図はバージョン更新の対象外です。
