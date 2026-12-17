"""Git hooks for separate Orca echo profile releases."""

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


def main(hook, *args):
    paths = git("diff", "--name-only", "--no-renames", "-z", "--cached").split("\0")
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


if __name__ == "__main__":
    main(*sys.argv[1:])
