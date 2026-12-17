"""Git hooks for separate Orca echo profile releases."""

import re
import subprocess
import sys
from pathlib import Path


def git(*args):
    return subprocess.check_output(["git", *args], encoding="utf-8", errors="surrogateescape")


def scope(path):
    for system, image in (("mac", "mac"), ("win", "windows")):
        if path.startswith((f"profiles/{system}/", f"doc/materials/image/{image}-layer-")):
            return system
    return "common"


def next_tag(system):
    prefix = f"{system}-v"
    tags = git("tag", "--list", prefix + "*").splitlines()
    versions = [tuple(map(int, tag[len(prefix):].split("."))) for tag in tags
                if re.fullmatch(prefix + r"\d+\.\d+\.\d+", tag)]
    if not versions:
        return prefix + "1.0.0"
    major, minor, patch = max(versions)
    return f"{prefix}{major}.{minor}.{patch + 1}"


def main(hook, *args):
    revision = ("--cached",) if hook != "post-commit" else ("HEAD^", "HEAD")
    paths = git("diff", "--name-only", "--no-renames", "-z", *revision).split("\0")
    scopes = {scope(path) for path in paths if path}
    if len(scopes) > 1:
        sys.exit("macOS・Windows・共通の変更は別々にステージしてコミットしてください。")
    if not scopes:
        return
    system = scopes.pop()
    if hook == "commit-msg":
        message = Path(args[0]).read_text(encoding="utf-8")
        if system == "common":
            if message.startswith(("mac:", "win:")):
                sys.exit("共通の変更には OS の接頭辞を付けないでください。")
        elif not message.startswith(system + ":"):
            sys.exit(f"コミットメッセージを {system}: で始めてください。")
    elif system != "common":
        if hook == "pre-commit":
            image = "windows" if system == "win" else "mac"
            if f"profiles/{system}/{image}-profile.json" in paths:
                subprocess.run([sys.executable, "scripts/render-keymaps.py", "--staged", image], check=True)
        elif hook == "post-commit":
            tag = next_tag(system)
            if subprocess.call(["git", "tag", "-a", tag, "-m", tag, "HEAD"]):
                sys.exit(f"コミットは完了しましたが {tag} の作成に失敗しました。タグを確認してください。")
            print(f"タグを作成しました: {tag}")


if __name__ == "__main__":
    main(*sys.argv[1:])
