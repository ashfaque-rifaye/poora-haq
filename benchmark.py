"""Public benchmark: CORD v2 test split (100 real receipts, CC BY 4.0, naver-clova-ix/cord-v2). Reads totals and line prices, the same skill a passbook needs.
  python benchmark.py --run --shard 0/4   |   python benchmark.py   (prints scores from saved answers)"""
import argparse, collections, glob, io, json, os, re
from pathlib import Path
from poora_haq import extract as X
from poora_haq.reader import Reader
PROMPT = ('Read this receipt. Reply with JSON only: {"items": [{"name": "...", "price": "..."}], "subtotal": "...", "total": "..."}. '
          "One entry per line item, in order, with its line price exactly as printed. Use null for a value that is not printed. Do not guess.")
D = Path("results/cord"); dig = lambda s: re.sub(r"\D", "", str(s)) if s not in (None, "") else ""
def flat(v): return [y for x in v for y in flat(x)] if isinstance(v, list) else [v]

def truth(gt):
    m = gt.get("menu") or []; m = m if isinstance(m, list) else [m]
    g = lambda k, f: next((dig(x) for x in flat(((gt.get(k) or {}) if isinstance(gt.get(k), dict) else {}).get(f)) if dig(x)), "")
    return dict(prices=[dig(p) for i in m if isinstance(i, dict) for p in flat(i.get("price"))[:1] if dig(p)], subtotal=g("sub_total", "subtotal_price"), total=g("total", "total_price"))

def fetch():
    import pandas as pd; from huggingface_hub import HfApi, hf_hub_download
    D.mkdir(parents=True, exist_ok=True); T = {}; R = "naver-clova-ix/cord-v2"
    fs = [f for f in HfApi().list_repo_files(R, repo_type="dataset") if "test" in f and f.endswith(".parquet")]
    df = pd.concat([pd.read_parquet(hf_hub_download(R, f, repo_type="dataset")) for f in sorted(fs)])
    from PIL import Image
    for i, r in enumerate(df.itertuples()):
        im = Image.open(io.BytesIO(r.image["bytes"])).convert("RGB"); im.thumbnail((1600, 1600)); im.save(D / f"{i:03d}.jpg", quality=92); T[f"{i:03d}"] = truth(json.loads(r.ground_truth)["gt_parse"])
    json.dump(T, open(D / "truth.json", "w")); print(len(T), "receipts ready")

def score(T, ask):
    ok = collections.Counter(); n = collections.Counter(); hit = got = want = bad = 0
    for i, t in T.items():
        j = X.loads(ask(i)); bad += not isinstance(j, dict); j = j if isinstance(j, dict) else {}
        for k in ("subtotal", "total"):
            if t[k]: n[k] += 1; ok[k] += dig(j.get(k)) == t[k]
        a = collections.Counter(dig(x.get("price")) for x in (j.get("items") or []) if isinstance(x, dict) and dig(x.get("price"))); b = collections.Counter(t["prices"])
        hit += sum((a & b).values()); got += sum(a.values()); want += sum(b.values())
    p, r = hit / max(got, 1), hit / max(want, 1)
    return dict(receipts=len(T), total=[ok["total"], n["total"]], subtotal=[ok["subtotal"], n["subtotal"]], line_prices=dict(matched=hit, read=got, truth=want, f1=round(2 * p * r / max(p + r, 1e-9), 4)), unusable_answers=bad)

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--run", action="store_true"); a.add_argument("--fetch", action="store_true"); a.add_argument("--shard", default="0/1"); a = a.parse_args()
    if a.fetch: fetch(); raise SystemExit
    T = json.load(open(D / "truth.json"))
    if a.run:
        k, n = map(int, a.shard.split("/")); rd = Reader()
        for j, i in enumerate(T):
            if j % n == k: rd.ask([D / f"{i}.jpg"], PROMPT, 1500); print("cord", i, flush=True)
        raise SystemExit
    out = {}
    for d in sorted(glob.glob("results/raw/*")):
        rd = Reader(tag=os.path.basename(d), replay=True)
        def saved(i):
            try: return bool(rd.ask([D / f"{i}.jpg"], PROMPT, 1500))
            except RuntimeError: return False
        U = {i: t for i, t in T.items() if saved(i)}      # only receipts whose answer was saved; the count is printed
        if not U: continue
        out[rd.tag] = r = score(U, lambda i: rd.ask([D / f"{i}.jpg"], PROMPT, 1500)); p = r["line_prices"]
        print(f"\n=== {rd.tag} / CORD v2 test receipts: {len(U)} of {len(T)} ===\nTotal right: {r['total'][0]} of {r['total'][1]}   Subtotal right: {r['subtotal'][0]} of {r['subtotal'][1]}\nLine prices: {p['matched']} matched, {p['read']} read, {p['truth']} true (F1 {p['f1']:.3f})   Unusable answers: {r['unusable_answers']}")
    json.dump(out, open("results/results_cord.json", "w"), indent=1)
