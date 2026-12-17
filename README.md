## Orca echo JP キーマップ

Keychron Orca echo JPのmacOS用・Windows用プロファイルです。このページで両方のLayer 0〜7を確認できます。

| プロファイル | 配置図 | インポート用JSON |
| --- | --- | --- |
| [macOS](profiles/mac/README.md) | [macOSの配置図](#macos) | [mac-profile.json](profiles/mac/mac-profile.json) |
| [Windows](profiles/win/README.md) | [Windowsの配置図](#windows) | [windows-profile.json](profiles/win/windows-profile.json) |

- **黄色のキー**は上段が短押し、下段が長押しです。
- **▽**は透過（下位の有効なレイヤーの割り当てを使う）、**—**は無効です。
- **Fn(n)** は押している間だけLayer nを有効にし、**TO(n)** はLayer nに切り替えます。
- 図の下の **Knob 0〜2** はJSONの番号順で、各組は左回転／右回転の順です。

## macOS

### Layer 0

![macOS Layer 0のキー配置](doc/materials/image/mac-layer-0.svg)

<details>
<summary>Layer 1〜7を表示</summary>

### Layer 1

![macOS Layer 1のキー配置](doc/materials/image/mac-layer-1.svg)

### Layer 2

![macOS Layer 2のキー配置](doc/materials/image/mac-layer-2.svg)

### Layer 3

![macOS Layer 3のキー配置](doc/materials/image/mac-layer-3.svg)

### Layer 4

![macOS Layer 4のキー配置](doc/materials/image/mac-layer-4.svg)

### Layer 5

![macOS Layer 5のキー配置](doc/materials/image/mac-layer-5.svg)

### Layer 6

![macOS Layer 6のキー配置](doc/materials/image/mac-layer-6.svg)

### Layer 7

![macOS Layer 7のキー配置](doc/materials/image/mac-layer-7.svg)

</details>

## Windows

### Layer 0

![Windows Layer 0のキー配置](doc/materials/image/windows-layer-0.svg)

<details>
<summary>Layer 1〜7を表示</summary>

### Layer 1

![Windows Layer 1のキー配置](doc/materials/image/windows-layer-1.svg)

### Layer 2

![Windows Layer 2のキー配置](doc/materials/image/windows-layer-2.svg)

### Layer 3

![Windows Layer 3のキー配置](doc/materials/image/windows-layer-3.svg)

### Layer 4

![Windows Layer 4のキー配置](doc/materials/image/windows-layer-4.svg)

### Layer 5

![Windows Layer 5のキー配置](doc/materials/image/windows-layer-5.svg)

### Layer 6

![Windows Layer 6のキー配置](doc/materials/image/windows-layer-6.svg)

### Layer 7

![Windows Layer 7のキー配置](doc/materials/image/windows-layer-7.svg)

</details>

## プロファイルを使う・更新する

[Releases](https://github.com/funaryou/orca-echo-profiles/releases) で対象OSのバージョンを選び、Assets からJSONをダウンロードし、[Keychron Launcher](https://launcher.keychron.com/#/keymap)の「キーマップ → インポート」で読み込みます。

### 初回設定

クローン後にリポジトリのルートで次の設定を行います。Gitフック（コミット時に自動で動く処理）にはPython 3を使います。

```bash
git config --local core.hooksPath .githooks
git config --local push.followTags true
```

### 更新手順

1. `git pull --ff-only --tags` で最新の配置図とタグを取得し、LauncherからエクスポートしたJSONを対象OSのフォルダで差し替えます。
2. 対象OSのファイルだけをステージ（次のコミットに含める変更を選択）します。macOSとWindows、共通ファイルは別々にコミットします。
3. macOSは `mac:`、Windowsは `win:` で始まるメッセージでコミットします。コミット成功後に対象OSのタグの末尾が1つ進みます。
4. `git push` すると、GitHub Actions がタグごとに対応するJSONを Releases に公開します。`main` のJSONに変更があれば、配置図を再生成して差分をOS別に自動コミットします。

macOSを更新する例です。

```bash
git add profiles/mac
git commit -m "mac: 親指キーの割り当てを更新"
git push
```

両OSの図を手元で確認するときは `python3 scripts/render-keymaps.py` で再生成できます。詳細は[コミットルール](AGENTS.md)を参照してください。

配置図はJSONのキー割り当て、短押し・長押し、ホイール回転を表示します。マクロ名は記録されているスロット番号で表示します。物理配置と表示名は接続時のKeychron Launcherを参照しています。
