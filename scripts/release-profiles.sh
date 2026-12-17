#!/usr/bin/env bash
set -euo pipefail

assets=$(mktemp -d)
trap 'rm -rf "$assets"' EXIT

publish() {
  local tag=$1
  git show "$tag:profiles/$os/$file" > "$assets/$file"
  jq -e '.keymap | length == 8' "$assets/$file" >/dev/null
  if gh release view "$tag" >/dev/null 2>&1; then
    if ! gh release view "$tag" --json assets --jq '.assets[].name' | grep -Fxq "$file"; then
      gh release upload "$tag" "$assets/$file"
    fi
    gh release download "$tag" --pattern "$file" --output - | cmp - "$assets/$file"
  else
    gh release create "$tag" "$assets/$file" --verify-tag --title "Orca echo JP · $title ${tag#*-}" \
      --notes "Keychron Launcher 用の $title プロファイルです。Assets から $file をダウンロードしてください。"
  fi
}

for os in mac win; do
  case "$os" in
    mac) file=mac-profile.json; title=macOS ;;
    win) file=windows-profile.json; title=Windows ;;
  esac
  # Resume from the last tag even if a prior run stopped before uploading the asset.
  latest=$(git tag --list "$os-v*" --sort=version:refname | grep -E "^$os-v[0-9]+\.[0-9]+\.[0-9]+$" | tail -1)
  git merge-base --is-ancestor "$latest" HEAD
  publish "$latest"
  patch=${latest##*.}
  commits=$(git rev-list --reverse --first-parent "$latest..HEAD" -- "profiles/$os/")
  for commit in $commits; do
    patch=$((patch + 1))
    tag="${latest%.*}.$patch"
    git show "$commit:profiles/$os/$file" | jq -e '.keymap | length == 8' >/dev/null
    git tag -a "$tag" "$commit" -m "$tag"
    git push origin "refs/tags/$tag"
    publish "$tag"
  done
done
