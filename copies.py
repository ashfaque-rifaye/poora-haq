"""Digital copies for the practice families whose papers have a gap: a missing report, a smudged date, a blurred passbook.
They stand for what an office would send back. All invented, and never part of the test set or its scores.
  python copies.py --draw   draws the pages       python copies.py --read   Patram reads them (needs the model)"""
import hashlib, io, json, sys
from datetime import date
from pathlib import Path
from poora_haq import extract as X
D = Path("data/copies")
WANT = {"T14": "pm", "T15": "fir", "T20": "death", "T22": "death", "T26": "passbook", "T30": "passbook", "T31": "death"}

def setup():
    sys.path[:0] = ["data"]; import cases, make_documents as M
    out = {}
    for c in cases.TEST:
        k = WANT.get(c["id"])
        if not k: continue
        n = {a: b for a, b in c.items() if a not in ("smudge", "blur", "death_name")}; n["docs"] = [k]; rows = None
        if c["id"] == "T26":                              # the bank prints only the months the family's pages leave out
            start = float(M.ledger(c, M.people(c))[0][4].replace(",", "")); n.update(stmt_from=date(2026, 5, 1), claim=date(2026, 6, 30)); rows = M.ledger(n, M.people(n))
            f = lambda s: float(s.replace(",", "")); add = start - f(rows[-1][4]); rows = [(*r[:4], M.m(f(r[4]) + add)) for r in rows]
        out[c["id"]] = (k, n, rows)
    return M, out

def draw():
    from PIL import Image; from playwright.sync_api import sync_playwright
    M, todo = setup(); D.mkdir(exist_ok=True); real = M.ledger
    band = "<div style='background:#17324d;color:#fff;margin:-46px -54px 30px;padding:14px 54px;font:600 19px Arial'>DIGITAL COPY <span style='float:right;font-weight:400'>Practice records office</span></div>"
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="msedge"); g = b.new_page(viewport={"width": 1000, "height": 600}, device_scale_factor=1.3)
        for i, (k, c, rows) in todo.items():
            M.ledger = (lambda *_: rows) if rows else real
            g.set_content("<meta charset=utf-8>" + M.CSS + band + M.MAKE[k](c, M.people(c))); Image.open(io.BytesIO(g.screenshot(full_page=True))).convert("RGB").save(D / f"{i}_{k}.jpg", quality=86)
        b.close()

def read(rd): return {i: dict(kind=k, facts=X.read_bundle(rd, [str(D / f"{i}_{k}.jpg")])) for i, k in WANT.items()}

def teach(standin):
    """Lets the answer-key reader know these pages too."""
    from poora_haq import standin as SI; M, todo = setup(); old = SI.balances; fixed = {}
    for i, (k, c, rows) in todo.items():
        t = M.truth({**c, "docs": [k]}, M.people(c)); t = json.loads(json.dumps(t, default=str))[k]
        standin.pages[hashlib.sha256((D / f"{i}_{k}.jpg").read_bytes()).digest()] = (c, k, t)
        if rows: fixed[id(c)] = [dict(date=x.isoformat(), text=a, out=SIn(o), **{"in": SIn(n)}, bal=SIn(z)) for x, a, o, n, z in rows]
    SI.balances = lambda c: fixed.get(id(c)) or old(c); return standin
SIn = lambda s: float(s.replace(",", "")) if s else None

if __name__ == "__main__":
    if "--draw" in sys.argv: draw(); print(len(WANT), "copies drawn")
    if "--read" in sys.argv:
        from poora_haq.reader import Reader
        for i, r in read(Reader()).items(): print("copy", i, r["kind"], r["facts"]["notes"], flush=True)
