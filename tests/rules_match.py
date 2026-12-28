"""The rules exist twice: Python (evaluation) and JavaScript (the app). This feeds both the same facts, 46 families plus thousands of random twists, and compares every word.
  python tests/rules_match.py"""
import json, os, random, subprocess, sys, tempfile
from datetime import date, timedelta
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path[:0] = [".", "data"]
import cases; from test_rules import facts; from poora_haq.rules import decide, same_name
base = []
for s in ("dev", "test"):
    L = json.load(open(f"data/{s}/labels.json", encoding="utf8")); base += [facts(c, L[c["id"]]["truth"]) for c in getattr(cases, s.upper())]
R = random.Random(7); DATES = [k for k in base[0] if "date" in k or k in ("dob", "opened")]; NAMES = ["claim_name", "claimant", "death_name", "holder", "nominee", "fir_name", "med_name"]
TX = ["ATM CASH WDL", "UPI/PAYTM", "TO PMJJBY RENEWAL", "PMJBY PREM", "PMJBY REVERSED", "PMSBY PREMIUM", "PMJJBY PREM REVERSAL", "PMSBY RETURNED", "POS PURCHASE", "POS FAILED REFUND", "BC CASH", "CREDIT INTEREST", "AEPS WDL"]
def twist(f):
    f = {**f, "kinds": list(f["kinds"]), "rows": [dict(r) for r in f["rows"]]}
    for _ in range(R.randint(1, 5)):
        w = R.randrange(9)
        if w == 0: k = R.choice(DATES); f[k] = None if R.random() < .3 else (f.get(k) or date(2026, 9, 14)) + timedelta(R.randint(-130, 130))
        elif w == 1: k = R.choice(NAMES); v = f.get(k) or "Asha Devi"; f[k] = R.choice([None, v[:-1], v.split()[0], v.upper(), "R. " + v.split()[-1], "Mohan Lal", v[1:], v.replace("a", "e", 1)])
        elif w == 2 and f["kinds"]: f["kinds"].pop(R.randrange(len(f["kinds"])))
        elif w == 3 and f["rows"]: f["rows"].pop(R.randrange(len(f["rows"])))
        elif w == 4: f["rows"].append(dict(date=date(2025, 5, 1) + timedelta(R.randint(0, 540)), text=R.choice(TX), out=R.choice([0, 20, 20, 114, 228, 342, 436, 436, 500]), **{"in": R.choice([0, 0, 20, 436, 500])})); f["rows"].sort(key=lambda r: r["date"])
        elif w == 5: f["pmjdy"] = R.choice([True, False, None])
        elif w == 6: f["rows_state"] = R.choice(["ok", "partial", "unreadable"])
        elif w == 7: f[R.choice(["manner", "cause", "fir_facts"])] = R.choice([None, "Accidental fall", "Suicidal", "Natural", "smell of liquor", "struck by vehicle"])
        else: f["dob"] = date(2026 - R.randint(16, 74), R.randint(1, 12), R.randint(1, 28))
    return f
F = base + [twist(R.choice(base)) for _ in range(6000)]; iso = lambda o: json.dumps(o, default=lambda d: d.isoformat())
W = [(R.choice(F)["holder"] or "x", R.choice(F)["claimant"] or "y") for _ in range(500)] + [(f.get("holder"), f.get("death_name")) for f in F[:1500]]
with tempfile.TemporaryDirectory() as t:
    p = os.path.join(t, "f.json"); open(p, "w", encoding="utf8").write(iso([F, W]))
    js = json.loads(subprocess.run(["node", "--input-type=module", "-e", "import fs from 'fs';const {decide,sameName}=await import('./web/app/rules.js');const [F,W]=JSON.parse(fs.readFileSync(process.argv[1],'utf8'));process.stdout.write(JSON.stringify([F.map(f=>{try{return decide(f)}catch(e){return 'ERR '+e.message}}),W.map(([a,b])=>sameName(a,b))]))", p], capture_output=True, text=True, encoding="utf8", check=True).stdout)
bad = 0; seen = {}
for f, b in zip(F, js[0]):
    try: a = json.loads(iso(decide(f)))
    except Exception as e: a = "ERR " + repr(e)
    if isinstance(b, dict): [o.pop("proof") for o in b.values()]
    if a != b and not (isinstance(a, str) and isinstance(b, str)):
        bad += 1
        if bad < 4: print("PYTHON", a, "\nJS    ", b, "\nFACTS ", iso(f)[:900], "\n")
    if isinstance(a, dict): k = tuple(o["status"] for o in a.values()); seen[k] = seen.get(k, 0) + 1
    else: seen["error"] = seen.get("error", 0) + 1
nb = sum(same_name(a, b) is not c for (a, b), c in zip(W, js[1]))
print(f"{len(F)} sets of facts, {bad} differ. {len(W)} name pairs, {nb} differ. {len(seen)} different outcomes covered. Both failed on: {seen.get('error', 0)}"); sys.exit(bool(bad or nb))
