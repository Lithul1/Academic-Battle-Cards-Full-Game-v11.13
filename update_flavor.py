#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""update_flavor.py -- refresh the Card Forge's catalog-fed blocks from the workbook.

Keeps three things in the Forge in step with the catalog: the flavour quotes,
the move titles, and the list of characters who already have an arc.

    python3 update_flavor.py ABC_Flavor_Text.xlsx [abc_card_forge.html]

Reads the Flavor Text sheet -- from the catalog workbook itself, or from the
standalone ABC_Flavor_Text.xlsx -- and rewrites the FLAVOR list inside the Forge,
between the FLAVOR-REPO START / END markers. Nothing else in the Forge is
touched, and a .bak is written first.

Every row is checked against the character roster already inside the Forge:
  * the deck must exist
  * character_id must be a real character in THAT deck, or blank for a
    book-wide line
  * approved must be y
Rejected rows are listed with the reason, so a typo can never quietly put
one book's quote on another book's card. Standard library only.
"""
import io, os, re, sys, json, shutil, zipfile, datetime
import xml.etree.ElementTree as ET

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
SHEETS = ["Flavor Text", "Flavor_Text"]   # the catalog's sheet first, then the standalone workbook's
COLS = ["deck", "character_id", "character_name", "speaker", "quote", "citation", "approved"]

def die(m): sys.exit("[update_flavor] ABORT: " + m)

def col_index(ref):
    m = re.match(r"([A-Z]+)", ref or ""); n = 0
    for ch in (m.group(1) if m else ""): n = n * 26 + (ord(ch) - 64)
    return n - 1

def all_sheets(path):
    with zipfile.ZipFile(path) as z:
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        return [sh.get("name") for sh in wb.iter(NS + "sheet")]

def pick_sheet(path):
    with zipfile.ZipFile(path) as z:
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        have = [sh.get("name") for sh in wb.iter(NS + "sheet")]
    for n in SHEETS:
        if n in have: return n
    die("no flavour sheet found (looked for %s; the workbook has: %s)" % (" or ".join(SHEETS), ", ".join(have)))

def read_sheet(path, name):
    with zipfile.ZipFile(path) as z:
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        target = None
        for sh in wb.iter(NS + "sheet"):
            if sh.get("name") == name:
                t = rels.get(sh.get(REL + "id"), "")
                target = t[1:] if t.startswith("/xl/") else (t if t.startswith("xl/") else "xl/" + t.lstrip("/"))
        if not target: die("the workbook has no sheet named %r" % name)
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(NS + "si"):
                shared.append("".join(t.text or "" for t in si.iter(NS + "t")))
        rows = []
        for row in ET.fromstring(z.read(target)).iter(NS + "row"):
            cells = {}
            for c in row.iter(NS + "c"):
                i = col_index(c.get("r")); t = c.get("t")
                if t == "inlineStr":
                    v = "".join(x.text or "" for x in c.iter(NS + "t"))
                else:
                    ve = c.find(NS + "v"); v = ve.text if ve is not None and ve.text is not None else ""
                    if t == "s" and v.isdigit(): v = shared[int(v)]
                cells[i] = (v or "").strip()
            rows.append([cells.get(i, "") for i in range(max(cells) + 1)] if cells else [])
        return rows

def roster_from_forge(src):
    m = re.search(r"const ARC_ROSTER = (\[.*?\]);", src, re.S)
    if not m: die("could not find ARC_ROSTER in the Forge -- is this v1.5 or newer?")
    ids = {}
    for r in json.loads(m.group(1)):
        ids.setdefault(r[0], set()).add(r[1])
    return ids

def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    xlsx = sys.argv[1]
    forge = sys.argv[2] if len(sys.argv) > 2 else "abc_card_forge.html"
    for p in (xlsx, forge):
        if not os.path.exists(p): die("no such file: " + p)
    src = open(forge, encoding="utf-8").read()
    if "/* FLAVOR-REPO START */" not in src: die("the Forge has no flavour repository block to update")
    decks = roster_from_forge(src)

    sheet = pick_sheet(xlsx)
    rows = read_sheet(xlsx, sheet)
    if not rows: die("the %s sheet is empty" % sheet)
    hdr = [c.strip().lower() for c in rows[0]]
    for need in COLS:
        if need not in hdr: die("the sheet is missing the %r column" % need)
    idx = {c: hdr.index(c) for c in COLS}

    kept, rejected, seen = [], [], set()
    for n, r in enumerate(rows[1:], start=2):
        if not any(x.strip() for x in r): continue
        g = lambda c: (r[idx[c]] if idx[c] < len(r) else "").strip()
        deck, cid, speaker, quote, cite, ok = g("deck"), g("character_id"), g("speaker"), g("quote"), g("citation"), g("approved")
        if ok.lower() not in ("y", "yes", "true", "1"):
            rejected.append((n, quote[:40], "approved is not y")); continue
        if not quote:
            rejected.append((n, "", "no quote")); continue
        if deck not in decks:
            rejected.append((n, quote[:40], "unknown deck %r" % deck)); continue
        if cid and cid not in decks[deck]:
            rejected.append((n, quote[:40], "%r is not a character in %s" % (cid, deck))); continue
        key = (deck, cid, quote.lower())
        if key in seen:
            rejected.append((n, quote[:40], "duplicate")); continue
        seen.add(key)
        kept.append([deck, cid, speaker, quote, cite])

    if not kept: die("nothing to write -- every row was rejected")

    # --- move titles, if the catalog carries them
    titles, trej = [], []
    tsheet = next((n for n in ("Move Titles", "Move_Titles") if n in all_sheets(xlsx)), None)
    if tsheet:
        trows = read_sheet(xlsx, tsheet)
        thdr = [c.strip().lower() for c in trows[0]]
        if all(c in thdr for c in ("deck", "character_id", "slot", "title")):
            ti = {c: thdr.index(c) for c in ("deck", "character_id", "slot", "title")}
            ap = thdr.index("approved") if "approved" in thdr else None
            tseen = set()
            for n, r in enumerate(trows[1:], start=2):
                if not any(x.strip() for x in r): continue
                g = lambda c: (r[ti[c]] if ti[c] < len(r) else "").strip()
                deck, cid, slot, title = g("deck"), g("character_id"), g("slot"), g("title")
                okcol = (r[ap] if ap is not None and ap < len(r) else "y").strip().lower()
                if okcol not in ("y", "yes", "true", "1", ""):
                    trej.append((n, title[:30], "approved is not y")); continue
                if not title: continue
                if deck not in decks:
                    trej.append((n, title[:30], "unknown deck %r" % deck)); continue
                if cid and cid not in decks[deck]:
                    trej.append((n, title[:30], "%r is not a character in %s" % (cid, deck))); continue
                if slot not in ("atk", "blk"):
                    trej.append((n, title[:30], "slot must be atk or blk")); continue
                key = (deck, cid, slot, title.lower())
                if key in tseen:
                    trej.append((n, title[:30], "duplicate")); continue
                tseen.add(key)
                titles.append([deck, cid, slot, title])
        tblock = ("/* TITLES-REPO START */\nconst TITLES = [\n%s\n]; /* %d titles, updated %s */\n/* TITLES-REPO END */"
                  % (",\n".join("  " + json.dumps(t, ensure_ascii=False) for t in titles), len(titles),
                     datetime.date.today().isoformat()))
        if titles:
            src3, thits = re.subn(r"/\* TITLES-REPO START \*/.*?/\* TITLES-REPO END \*/", lambda m: tblock, src, count=1, flags=re.S)
            if thits == 1: src = src3

    # --- the lines that already exist in the catalog, so the Forge can warn about duplicates
    built = {}
    if "Characters" in all_sheets(xlsx):
        crows = read_sheet(xlsx, "Characters")
        chdr = [c.strip().lower() for c in crows[0]]
        ci = {c: chdr.index(c) for c in ("deck", "id", "name", "act", "evolves_from", "base") if c in chdr}
        if len(ci) == 6:
            stages = {}
            for r in crows[1:]:
                get = lambda c: (r[ci[c]] if ci[c] < len(r) else "").strip()
                if not get("id") or get("act") in ("", "1"): continue
                key = get("base").replace(" ", "")
                stages.setdefault(key, []).append((get("act"), get("name")))
            for key, v in stages.items():
                k = key.replace(",", ":")
                built[k] = " \u2192 ".join(n for _, n in sorted(v))
        bblock = ("/* ARC-BUILT START */\nconst ARC_BUILT = %s;\n/* ARC-BUILT END */"
                  % json.dumps(built, ensure_ascii=False))
        src2, bhits = re.subn(r"/\* ARC-BUILT START \*/.*?/\* ARC-BUILT END \*/", lambda m: bblock, src, count=1, flags=re.S)
        if bhits == 1: src = src2

    body = ",\n".join("  " + json.dumps(k, ensure_ascii=False) for k in kept)
    block = ('/* FLAVOR-REPO START */\nconst FLAVOR = [\n%s\n]; /* %d quotes, updated %s */\n/* FLAVOR-REPO END */'
             % (body, len(kept), datetime.date.today().isoformat()))
    new, hits = re.subn(r"/\* FLAVOR-REPO START \*/.*?/\* FLAVOR-REPO END \*/", lambda m: block, src, count=1, flags=re.S)
    if hits != 1: die("the repository block was not replaced")
    shutil.copyfile(forge, forge + ".bak")
    open(forge, "w", encoding="utf-8").write(new)

    per = {}
    for k in kept: per[k[0]] = per.get(k[0], 0) + 1
    print("[update_flavor] read %r from %s" % (sheet, os.path.basename(xlsx)))
    if titles: print("[update_flavor] wrote %d move titles" % len(titles))
    for n, t, why in trej: print("    title row %-4d %-32s %s" % (n, t, why))
    if built: print("[update_flavor] arc lines known to the Forge: %d" % len(built))
    print("[update_flavor] wrote %d quotes into %s" % (len(kept), forge))
    for d in sorted(per): print("    %-14s %4d" % (d, per[d]))
    if rejected:
        print("\n  %d row%s rejected:" % (len(rejected), "" if len(rejected) == 1 else "s"))
        for n, q, why in rejected: print("    row %-4d %-42s %s" % (n, q, why))
    else:
        print("\n  every row accepted")

if __name__ == "__main__": main()
