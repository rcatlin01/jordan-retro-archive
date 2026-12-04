#!/usr/bin/env python3
"""Rebuild the AJ3-AJ6 portion of data/releases.json from House of Heat's
"complete guide" pages (retail releases only, with dates and style codes).

Usage: python3 scripts/build_from_houseofheat.py
Entries for other models are carried over from the existing file untouched.
"""
import html, json, re, sys, urllib.request
from pathlib import Path

GUIDE = "https://houseofheat.co/jordan/complete-guide-every-air-jordan-{}-colorway"
MODELS = [3, 4, 5, 6]
OUT = Path(__file__).resolve().parent.parent / "data" / "releases.json"

HEX = {
    "white": "#ffffff", "sail": "#f3eddc", "summit white": "#f4f1ea", "phantom": "#d8d4cc", "ivory": "#f3eddc",
    "pale ivory": "#f3eddc", "bone": "#e3dac9", "cream": "#f1e6c8", "light bone": "#e3dac9", "off white": "#f1ede4",
    "black": "#111111", "anthracite": "#2b2b2b", "off noir": "#2a2a2a", "charcoal": "#36454f", "dark charcoal": "#2f3a40",
    "grey": "#8a8d91", "gray": "#8a8d91", "cement grey": "#a3a4a6", "cement gray": "#a3a4a6", "cool grey": "#a9aeb3",
    "neutral grey": "#a39e98", "wolf grey": "#9a9ea1", "light graphite": "#9ea3a6", "silver": "#c0c0c0",
    "metallic silver": "#c0c0c0", "pewter": "#8a8d91", "smoke grey": "#9ba0a3", "stealth": "#6b6f73", "light smoke grey": "#c4c6c8",
    "red": "#c8102e", "fire red": "#d22630", "varsity red": "#c8102e", "university red": "#d22630", "gym red": "#b3202a",
    "sport red": "#c8102e", "infrared": "#f2545b", "infrared 23": "#f2545b", "bright crimson": "#d6203c", "true red": "#c8102e",
    "cardinal red": "#9e1b32", "cardinal": "#9e1b32", "dark red": "#7a1a24", "team red": "#c8102e", "siren red": "#d2293d",
    "pink": "#f4a6c0", "hot punch": "#f0447c", "rush pink": "#f48fb1", "true berry": "#b0386c", "crimson": "#c8102e",
    "orange": "#f26b1d", "team orange": "#f26b1d", "bright citrus": "#f7931e", "safety orange": "#ff6700", "orange peel": "#f7931e",
    "yellow": "#f4d000", "varsity maize": "#ffc72c", "tour yellow": "#f6d200", "lightning": "#f4e04d", "gold": "#c9a227",
    "metallic gold": "#c9a227", "university gold": "#ffb81c", "volt": "#d7f75b", "sulfur": "#e5d34a", "pale citron": "#e9eb9e",
    "green": "#2f8f4e", "pine green": "#0b5d3b", "lucky green": "#2e9e5b", "court green": "#2e8b57", "green glow": "#9be8b0",
    "electric green": "#3cd070", "neon": "#6ef06e", "emerald": "#1e8f6b", "hyper jade": "#0fa890", "teal": "#0f8b8d",
    "blue": "#1d4ed8", "true blue": "#2f6db5", "royal": "#1d4ed8", "royal blue": "#1d4ed8", "game royal": "#1d4ed8",
    "university blue": "#7bafd4", "carolina blue": "#7bafd4", "columbia blue": "#9bc3e6", "powder blue": "#a8c8e8",
    "navy": "#1c2a4a", "midnight navy": "#1c2a4a", "obsidian": "#22304a", "dark powder blue": "#3e6b9e", "military blue": "#5b7a9b",
    "french blue": "#3b6bb5", "hyper royal": "#2457d6", "laser blue": "#4aa3df", "blue chill": "#8fb8d8", "bluebird": "#8fc3e8",
    "aquatone": "#8fd0d0", "tinker": "#f26b1d", "light aqua": "#9fe0e0", "clear": "#e8f1f2",
    "purple": "#5b2d8e", "court purple": "#5b2d8e", "grape": "#6f2da8", "imperial purple": "#5a3d8a", "violet ore": "#8d7b9f", "dark concord": "#4b2e83", "concord": "#4b2e83",
    "brown": "#6b4423", "mocha": "#5c3a2a", "dark mocha": "#4a2c1d", "light british tan": "#c5a77a", "tan": "#c5a77a", "khaki": "#bfa97c",
    "gum": "#b8895a", "gum light brown": "#b8895a", "light brown": "#a9794b", "bronze eclipse": "#7a5a43", "hemp": "#b7a27a",
    "light orewood brown": "#d3b48a", "orewood brown": "#d3b48a", "sand": "#d8c7a3", "taupe": "#8b7765", "military brown": "#6b5a43", "olive": "#6b6b3a",
    "medium olive": "#6b6b3a", "cargo khaki": "#9b8b60", "desert clay": "#b87a5a", "sierra red": "#a8352a",
}
HEX.update({
    "photon dust": "#d9dce0", "pure platinum": "#c9cacc", "dark grey": "#4d5156", "dark gray": "#4d5156", "varsity royal": "#1d4ed8",
    "muslin": "#e5dcc5", "coconut milk": "#f1ead9", "night stadium": "#2a2e45", "reflect silver": "#bfc3c7", "bordeaux": "#5b1a2c",
    "dark smoke grey": "#5c6064", "boarder blue": "#9ec4de", "light sand": "#e3d7bd", "dark obsidian": "#1c2438", "gum yellow": "#d9a441",
    "taupe haze": "#a89a8f", "rattan": "#c8a977", "jade horizon": "#7bc4b0", "green bean": "#9bd04f", "flint grey": "#8c9094",
    "army olive": "#5b6032", "deep burgundy": "#5a1a2a", "sequoia": "#6b4a36", "football grey": "#c4c6c8", "multi-color": "#c8102e",
})
DEFAULT = ["#8a8d91", "#111111"]

def clean(s): return s.replace("​", "").replace("\xa0", " ").strip()

def fetch(n):
    req = urllib.request.Request(GUIDE.format(n), headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")

def entries(page):
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", page, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", "\n", t))
    pat = r"(Air Jordan[^\n]*?)\n\s*Release Date:\s*([^\n]*)\n\s*Style Code:\s*([^\n]*)\n\s*Color:\s*([^\n]*)"
    return [tuple(clean(g) for g in m.groups()) for m in re.finditer(pat, t)]

def colors(text):
    out = []
    for part in re.split(r"[/]", text.lower()):
        part = re.sub(r"[^a-z0-9 \-]", "", part).strip()
        cands = [part, part.replace("-", " ")] + [p.strip() for p in part.split("-")]
        for c in cands:
            h = HEX.get(c)
            if h:
                if h not in out: out.append(h)
                break
    for d in DEFAULT:
        if len(out) < 2 and d not in out: out.append(d)
    return out[:4]

def convert(n, head, date, code, color, url):
    m = re.match(r"(Air Jordan \d+(?:\s+(?:GS|Low|Mid|PS|TD|Retro|OG))*)\s*(.*)", head)
    name = m.group(1) if m else head
    rest = m.group(2) if m else ""
    nick = re.findall(r"[“\"]([^”\"]+)[”\"]", rest)
    nick = nick[0].strip() if nick else ""
    notes = [x for x in re.findall(r"\(([^)]+)\)", rest)]
    dm = re.fullmatch(r"(\d{1,2})/\d+/(\d{4})", date)
    if dm: year, month = int(dm.group(2)), int(dm.group(1))  # tolerate source typos like 12/2502/2023
    else:
        ym = re.search(r"(\d{4})", date)
        if not ym: return None
        year, month = int(ym.group(1)), None
    if not nick:
        nick = color.split("/")[0].split("-")[0].strip() or "Original colorway"
    r = {"model": n, "name": name, "nickname": nick, "year": year, "month": month,
         "styleCode": code or None, "colors": colors(color), "colorway": color, "source": url}
    if notes: r["notes"] = ", ".join(notes)
    return r

def main():
    existing = json.loads(OUT.read_text())
    keep = [r for r in existing if r["model"] not in MODELS]
    new = []
    for n in MODELS:
        rows = entries(fetch(n))
        print(f"AJ{n}: {len(rows)} entries", file=sys.stderr)
        for row in rows:
            r = convert(n, *row, GUIDE.format(n))
            if r: new.append(r)
    allr = keep + new
    allr.sort(key=lambda r: (r["model"], r["year"], r["month"] or 0, r["nickname"]))
    OUT.write_text("[\n" + ",\n".join("  " + json.dumps(r, ensure_ascii=False) for r in allr) + "\n]\n")
    print(f"wrote {len(allr)} releases ({len(keep)} carried over, {len(new)} new)", file=sys.stderr)

if __name__ == "__main__":
    main()
