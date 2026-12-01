"""Redraws the Discord button in profile/assets with the server's current member count.

Standard library only. The glyphs and layout come from discord-button.json, which the design repo's
tools/github-profile/build.py writes. Run from the repo root: python3 scripts/discord-button.py
"""
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIT = json.loads((ROOT / "scripts/discord-button.json").read_text())
INVITE = "ZJ5ZYnK9We"


def members() -> int:
    url = f"https://discord.com/api/v10/invites/{INVITE}?with_counts=true"
    req = urllib.request.Request(url, headers={"User-Agent": "summerhosting-profile"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return int(json.load(r)["approximate_member_count"])


def word(n: int) -> str:
    if n == 1:
        return "członek"
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return "członkowie"
    return "członków"


def number(n: int) -> str:
    # pl-PL groups thousands only from five digits, with a no-break space (Intl.NumberFormat)
    s = str(n)
    if len(s) < 5:
        return s
    groups = []
    while s:
        groups.insert(0, s[-3:])
        s = s[:-3]
    return " ".join(groups)


def draw(n: int, mode: str) -> str:
    t = KIT["themes"][mode]
    x = KIT["count_x"]
    parts = []
    for ch in number(n):
        if ch == " ":
            x += KIT["space"] * 0.6
            continue
        g = KIT["glyphs"][ch]
        parts.append(f'<path transform="translate({x:.2f} 0)" fill="{t["muted"]}" d="{g["d"]}"/>')
        x += g["w"]
    x += KIT["space"]
    w_ = KIT["words"][word(n)]
    parts.append(f'<path transform="translate({x:.2f} 0)" fill="{t["muted"]}" d="{w_["d"]}"/>')
    w = x + w_["w"] + KIT["pad"]
    h, side = KIT["height"], KIT["side"]
    label = f"Discord, {number(n)} {word(n)}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w + 2 * side:.2f}" height="{h}" '
            f'viewBox="{-side} 0 {w + 2 * side:.2f} {h}" role="img" aria-label="{label}"><title>{label}</title>'
            f'<rect x="0.5" y="0.5" width="{w - 1:.2f}" height="{h - 1}" rx="8" fill="{t["btn"]}" stroke="{t["input"]}"/>'
            f'{t["fixed"]}{"".join(parts)}</svg>')


def main(n: int | None = None):
    n = members() if n is None else n
    n = (n + 50) // 100 * 100  # nearest hundred, so the files change only when the hundred does
    for mode in KIT["themes"]:
        (ROOT / f"profile/assets/link-discord-{mode}.svg").write_text(draw(n, mode))


if __name__ == "__main__":
    import sys
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)
