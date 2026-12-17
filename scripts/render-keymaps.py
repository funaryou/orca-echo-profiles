"""Render Orca echo JP diagrams from the original Keychron Launcher exports."""

import argparse
import json
import subprocess
from html import escape
from pathlib import Path
from string import ascii_uppercase


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "doc/materials/image"
PROFILES = {
    "mac": ("macOS", "profiles/mac/mac-profile.json"),
    "windows": ("Windows", "profiles/win/windows-profile.json"),
}

# Matrix columns run left to right across the two halves in Launcher.
COLUMN_Y = (65, 65, 48, 31, 48, 55, 57, 57, 57, 48, 31, 48, 65, 65)
GAPS = {(1, 6), (1, 7), (3, 6), (3, 7), (3, 8)}
POSITIONS = {(row, col) for row in range(4) for col in range(14)} - GAPS

LABELS = {
    **dict(enumerate(ascii_uppercase, 4)),
    **dict(enumerate("1234567890", 30)),
    0: "—", 1: "▽", 40: "Enter", 41: "Esc", 42: "Backspace", 43: "Tab",
    44: "Space", 45: "-", 46: "=", 47: "[", 48: "]", 49: "\\",
    51: ";", 52: "'", 53: "`", 54: ",", 55: ".", 56: "/",
    0x0238: "?", 0x003B: "F2", 0x4F: "→", 0x50: "←", 0x51: "↓", 0x52: "↑",
    0xA8: "Mute", 0xA9: "Vol +", 0xAA: "Vol −", 0xC1: "MCtrl",
    0xD1: "Mouse 1", 0xD2: "Mouse 2", 0xD3: "Mouse 3",
    0xD9: "Scroll ↑", 0xDA: "Scroll ↓", 0xDB: "Scroll ←", 0xDC: "Scroll →",
    0xE0: "Ctrl", 0xE1: "Shift", 0xE2: "Alt", 0xE3: "Win",
    0x012C: "Ctrl+Space", 0x7E09: "Cmd", 0x7E1D: "Ball scroll",
    0x7E1E: "Gesture",
}


def label(code):
    for start, prefix in ((0x5200, "TO"), (0x5220, "Fn")):
        if start <= code < start + 8:
            return f"{prefix}({code - start})"
    if 0x7700 <= code <= 0x777F:
        return f"M{code - 0x7700}"
    return LABELS.get(code, f"0x{code:04X}")


def render(os_name, layer, keys, tap_holds, knobs):
    title = f"{os_name} · Layer {layer}"
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1112" height="424" viewBox="0 0 1112 424" role="img" aria-labelledby="title">',
        f'<title id="title">Orca echo JP · {title}</title>',
        '<rect width="1112" height="424" rx="18" fill="#eff3f7"/>',
        '<g font-family="system-ui, sans-serif">',
        f'<text x="28" y="37" fill="#18283a" font-size="24" font-weight="700">{title}</text>',
        '<text x="1084" y="36" text-anchor="end" fill="#526277" font-size="16">Orca echo JP</text>',
        '<path d="M34 57H514Q530 57 530 73V331Q530 347 514 344L367 323H34Q18 323 18 307V73Q18 57 34 57Z" fill="#dce5ee"/>',
        '<path d="M598 57H1078Q1094 57 1094 73V307Q1094 323 1078 323H745L598 344Q582 347 582 331V73Q582 57 598 57Z" fill="#dce5ee"/>',
        '<g transform="rotate(15 488 304)" fill="#7d90a4"><rect x="473" y="276" width="30" height="56" rx="9"/>'
        '<path d="M481 283v42m7-42v42m7-42v42" stroke="#c7d3de" stroke-width="2"/></g>',
        '<circle cx="625" cy="310" r="24" fill="#7d90a4"/><circle cx="619" cy="303" r="10" fill="#a4b5c5"/>',
    ]
    for row, col in sorted(POSITIONS):
        x = 30 + col * 70 + (72 if col >= 7 else 0)
        y = 34 + COLUMN_Y[col] + row * 56
        height = 108 if (row, col) in {(0, 6), (0, 7)} else 52
        transform = ""
        if (row, col) == (3, 5):
            x, y = 383, 266
            transform = f' transform="rotate(15 {x + 32} {y + 26})"'
        code = keys[row, col]
        tap_hold = tap_holds.get((row, col))
        if tap_hold:
            fill, stroke, ink = "#fff0cf", "#ba781d", "#673909"
            lines = [label(tap_hold["tap"]), label(tap_hold["hold"])]
        elif code in (0, 1):
            fill, stroke, ink = "#edf2f7", "#c6d1dc", "#586779"
            lines = [label(code)]
        else:
            fill, stroke, ink = "#fff", "#9cb2cc", "#163b63"
            lines = [label(code)]
        parts.append(f'<g{transform}><rect x="{x}" y="{y}" width="64" height="{height}" rx="8" fill="{fill}" stroke="{stroke}"/>')
        for index, line in enumerate(lines):
            size = 10 if len(line) >= 9 else 14
            center = y + height / 2 if len(lines) == 1 else y + 16 + index * 20
            parts.append(
                f'<text x="{x + 32}" y="{center:g}" fill="{ink}" font-size="{size}" '
                f'font-weight="650" text-anchor="middle" dominant-baseline="central">{escape(line)}</text>'
            )
        if tap_hold:
            parts.append(f'<path d="M{x + 7} {y + 26}h50" stroke="{stroke}" opacity=".45"/>')
        parts.append("</g>")

    for knob in knobs:
        x = 28 + knob["ei"] * 360
        values = escape(f'{label(knob["left"])} / {label(knob["right"])}')
        parts.append(
            f'<text x="{x}" y="391" fill="#253d55" font-size="15">'
            f'<tspan font-weight="700">Knob {knob["ei"]}</tspan> · {values}</text>'
        )
    return "\n".join([*parts, "</g></svg>", ""])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--staged", choices=PROFILES, help="Render and stage one profile from the Git index")
    staged = parser.parse_args().staged
    diagrams = {}
    for name, (os_name, path) in PROFILES.items():
        if staged and staged != name:
            continue
        if staged:
            profile = json.loads(subprocess.check_output(["git", "show", ":" + path], cwd=ROOT))
        else:
            profile = json.loads((ROOT / path).read_text(encoding="utf-8"))
        if len(profile["keymap"]) != 8:
            raise ValueError(f"{name}: expected 8 layers")
        for layer, entries in enumerate(profile["keymap"]):
            raw_keys = {(key["row"], key["col"]): key["val"] for key in entries}
            if (len(entries) != 56 or raw_keys.keys() != POSITIONS | GAPS
                    or any(raw_keys[gap] != 0 for gap in GAPS)):
                raise ValueError(f"{name} Layer {layer}: unexpected Orca echo JP matrix")
            tap_holds = {(key["row"], key["col"]): key for key in profile["tapHold"] if key["layer"] == layer}
            if tap_holds.keys() != {position for position, code in raw_keys.items() if code == 0x7E1A}:
                raise ValueError(f"{name} Layer {layer}: mismatched tap-hold entries")
            knobs = sorted((knob for knob in profile["knobs"] if knob["layer"] == layer), key=lambda knob: knob["ei"])
            if [knob["ei"] for knob in knobs] != [0, 1, 2]:
                raise ValueError(f"{name} Layer {layer}: expected knob indexes 0, 1, 2")
            diagrams[f"{name}-layer-{layer}.svg"] = render(os_name, layer, raw_keys, tap_holds, knobs)

    outputs = [OUTPUT / filename for filename in diagrams]
    if staged and subprocess.call(["git", "diff", "--quiet", "--", *outputs], cwd=ROOT):
        raise SystemExit("配置図に未ステージの変更があります。先に確認してください。")
    if staged:
        changed = subprocess.check_output(
            ["git", "diff", "--cached", "--name-only", "--", *outputs], cwd=ROOT, text=True
        )
        for path in changed.splitlines():
            output = ROOT / path
            if not output.is_file() or output.read_text(encoding="utf-8") != diagrams[output.name]:
                raise SystemExit(f"{path} のステージ済みの内容が生成結果と異なります。")
    for filename, svg in diagrams.items():
        (OUTPUT / filename).write_text(svg, encoding="utf-8")
    if staged:
        subprocess.run(["git", "add", "--", *outputs], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
