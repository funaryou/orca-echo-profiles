## プロファイルのコミットとタグ

- macOSの変更は `mac:`、Windowsの変更は `win:` で始まる別々のコミットにします。両OSを更新した場合も、同じコミットに入れません。
- 対象OSの `profiles/mac/` または `profiles/win/` のJSONとREADME、および、そのOSの生成図を同じコミットに含めます。コミット前に `python3 scripts/render-keymaps.py` を実行し、対象OSの差分を確認します。
- OS別のコミットには注釈付きタグを付けます。macOSは `mac-vMAJOR.MINOR.PATCH`、Windowsは `win-vMAJOR.MINOR.PATCH` 形式とし、それぞれ直近の同じ接頭辞のタグから独立してバージョンを進めます。タグのバージョンはリポジトリで管理します。エクスポートJSONの `version` はLauncherの値を保持します。
- 生成スクリプトやリポジトリ全体に関する共通の変更は、OS別のプロファイル変更から分けてコミットします。共通コミットにOS別タグは付けません。
- GitHubにプッシュするときは、各OSのコミットと対応するタグもプッシュします。公開済みのタグは付け替えません。
