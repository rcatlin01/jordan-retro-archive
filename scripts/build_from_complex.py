#!/usr/bin/env python3
"""Add AJ1, AJ2, AJ7, AJ8 and AJ11-AJ14 releases from Sole Collector's
"definitive guide to colorways" pages (hosted on complex.com).

Most of those guides stop around 2016 (AJ11 runs to Dec 2025). Seed entries dated
after a guide's last release are kept, still unverified. Entries for models this
script does not cover are untouched.

Usage: python3 scripts/build_from_complex.py
"""
import html, json, re, sys, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_from_houseofheat import colors

GUIDE = "https://www.complex.com/sneakers/a/sole-collector/air-jordan-{}-the-definitive-guide-to-colorways"
MODELS = {1: "1-high", 2: "2", 7: "7", 8: "8", 11: "11", 12: "12", 13: "13", 14: "14"}
OUT = Path(__file__).resolve().parent.parent / "data" / "releases.json"
# Guides often give only a colorway. Hand-kept nicknames, keyed by style code, fill the gap.
NICKS = json.loads((OUT.parent / "nicknames.json").read_text())

MONTHS={m:i+1 for i,m in enumerate("january february march april may june july august september october november december".split())}
MONTHS.update({m[:3]:v for m,v in list(MONTHS.items())})
MONTHS['sept']=9
CODE=re.compile(r'^(?:[A-Z]{1,3}\d{4}-\d{3}|\d{6}-\d{3}|\d{4})$')
def text(t):
    t=re.sub(r'<(script|style)[^>]*>.*?</\1>','',t,flags=re.S)
    t=html.unescape(re.sub(r'<[^>]+>','\n',t)).replace('​','').replace('\xa0',' ')
    L=[l.strip() for l in t.split('\n')]
    return [l for l in L if l and l!='Advertisement']
def pdate(s):
    s=s.strip().rstrip('.')
    m=re.fullmatch(r'(\d{1,2})/(\d{1,2}|xx)/(\d{4})',s)
    if m: return int(m.group(3)),int(m.group(1))
    m=re.fullmatch(r'([A-Za-z]+)\.? (?:\d{1,2}(?:st|nd|rd|th)?,? )?(\d{4})',s)
    if m and m.group(1).lower() in MONTHS: return int(m.group(2)),MONTHS[m.group(1).lower()]
    m=re.fullmatch(r'(\d{1,2})/(\d{1,2}|xx)/(\d{2})',s)
    if m: y=int(m.group(3)); return (2000+y if y<=30 else 1900+y),int(m.group(1))
    m=re.fullmatch(r'(\d{4})',s)
    if m and 1984<int(s)<2030: return int(s),None
    return None
def parse(page):
    L=text(page)
    # join "Label" ":" value forms
    out=[];cur=None
    def flush():
        nonlocal cur
        if cur and cur.get('date') and cur.get('code'): out.append(cur)
        cur=None
    i=0
    head=re.compile(r'^(?:\d+\s+)?(Air Jordan\s*[^:]*)$',re.I)
    while i<len(L):
        l=L[i]
        m=head.match(l)
        if m and not re.match(r'(Air Jordan (?:\d+ )?(?:colorways|releases)|Air Jordans )',l,re.I) and len(l)<110:
            flush();cur={'head':m.group(1).strip()};i+=1;continue
        if cur is None: i+=1;continue
        lab=re.match(r'^(Style Code|Colorway|Release Date|Retail Price|Price)\s*:?\s*(.*)$',l,re.I)
        if lab:
            k=lab.group(1).lower();v=lab.group(2).lstrip(':').strip()
            if not v and i+1<len(L):
                nxt=L[i+1]
                if nxt.startswith(':'): v=nxt.lstrip(':').strip();i+=1
                elif not re.match(r'^(Style Code|Colorway|Release Date|Retail Price|Price)',nxt,re.I) and not head.match(nxt) and not re.fullmatch(r'\d+',nxt): v=nxt;i+=1
            if k=='style code': cur['code']=v
            elif k=='colorway': cur['color']=v
            elif k=='release date':
                d=pdate(v)
                if d and 'date' not in cur: cur['date']=d
            i+=1;continue
        # unlabeled
        if CODE.match(l) and 'code' not in cur: cur['code']=l
        elif pdate(l) and 'date' not in cur and 'code' in cur: cur['date']=pdate(l)
        elif 'code' in cur and 'color' not in cur and '/' in l: cur['color']=l
        i+=1
    flush()
    return out

def fetch(slug):
    req = urllib.request.Request(GUIDE.format(slug), headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")

QUOTES = "\u2018\u2019\u201c\u201d'\""
def split_head(head, model):
    head = re.sub(r"\s+", " ", head).strip()
    m = re.search(r"(?<!\S)[\u2018\u201c'\"](.+)[\u2019\u201d'\"]", head)  # opener must start a word (not the ' in Women's)
    nick = m.group(1).strip(QUOTES + " ") if m else ""
    name = (head[:m.start()] + head[m.end():]) if m else head
    notes = re.findall(r"\(([^)]+)\)", name)
    name = re.sub(r"\([^)]*\)", "", name).strip(" -")
    return name, nick, ", ".join(notes)

def convert(model, e, url):
    name, nick, notes = split_head(e["head"], model)
    color = e.get("color", "")
    if not nick: nick = NICKS.get(e["code"].strip()) or color or "Original colorway"
    year, month = e["date"]
    r = {"model": model, "name": name, "nickname": nick, "year": year, "month": month,
         "styleCode": e["code"].strip() or None, "colors": colors(color), "colorway": color, "source": url}
    if notes: r["notes"] = notes
    return r

def main():
    existing = json.loads(OUT.read_text())
    # drop earlier output of this script, plus seed entries it replaces
    new, last = [], {}
    for model, slug in MODELS.items():
        url = GUIDE.format(slug)
        seen = set()
        for e in parse(fetch(slug)):
            r = convert(model, e, url)
            roman = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV"][model]
            if not re.match(rf"Air Jordan (?:{model}|{roman})(?![\dIVX])", r["name"]): continue  # e.g. 4LAB1 on the AJ1 page
            k = (r["styleCode"], r["year"], r["month"], r["nickname"].lower())
            if k in seen: continue
            seen.add(k); new.append(r)
        ds = [(r["year"], r["month"] or 0) for r in new if r["model"] == model]
        last[model] = max(ds)
        print(f"AJ{model}: {len(ds)} entries, through {last[model]}", file=sys.stderr)
    got_codes = {(r["model"], r["styleCode"]) for r in new if r["styleCode"]}
    got_nick = {(r["model"], r["nickname"].lower(), r["year"]) for r in new}
    def superseded(r):
        if r["model"] not in MODELS: return False
        if r.get("source"): return True  # earlier output of this script
        if r["styleCode"]: return (r["model"], r["styleCode"]) in got_codes
        return (r["model"], r["nickname"].lower(), r["year"]) in got_nick
    keep = [r for r in existing if not superseded(r)]
    allr = keep + new
    # a re-run must not duplicate: dedupe on identity
    uniq = {}
    for r in allr: uniq[(r["model"], r["year"], r["month"], r["styleCode"], r["nickname"].lower())] = r
    allr = sorted(uniq.values(), key=lambda r: (r["model"], r["year"], r["month"] or 0, r["nickname"]))
    OUT.write_text("[\n" + ",\n".join("  " + json.dumps(r, ensure_ascii=False) for r in allr) + "\n]\n")
    print(f"wrote {len(allr)} releases", file=sys.stderr)

if __name__ == "__main__":
    main()
