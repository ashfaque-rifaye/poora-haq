"""One script, all results.

  python evaluate.py                      print every result from the saved model answers (no GPU needed)
  python evaluate.py --run --shard 0/4    call the model for a quarter of the families (run 4 of these side by side)
"""
import argparse, glob, json, os, sys
from datetime import date
from poora_haq import extract as X, rules
from poora_haq.reader import Reader
S = ("PMJJBY", "PMSBY", "RuPay")
ONESHOT = ("These pages are one family's papers after a death. Three covers may apply. PMJJBY: 2 lakh, any cause of death, premium of Rs 436 (less if joined after August) paid for the cover year 1 June to 31 May, "
  "age under 55, no claim for illness within 30 days of first joining. PMSBY: 2 lakh, accidental death, Rs 20 premium paid for the cover year, age 18 to 70, needs police report and post-mortem (or hospital record for snake bite). "
  "RuPay: accidental death, Jan Dhan account with a successful RuPay card transaction (ATM, POS or Bank Mitra) within 90 days before the accident, 2 lakh if the account was opened after 28 August 2018, otherwise 1 lakh, needs police report and post-mortem, claim within 90 days of the accident. "
  "Reversed premiums and failed transactions do not count. For each cover reply PAY (payable), NO (not covered), PAPER (a needed paper is missing, or the claimant is not the nominee) or PERSON (papers conflict, are unreadable or doubtful). "
  'Reply with JSON only: {"PMJJBY": {"status": "...", "amount_lakh": 0}, "PMSBY": {...}, "RuPay": {...}}')

FIRST = None   # --first N: only the first N families, to compare two versions of the model on the same small set
def labels(split): return dict(list(json.load(open(f"data/{split}/labels.json", encoding="utf8")).items())[:FIRST])
def pages(split, i): return sorted(glob.glob(f"data/{split}/{i}/page_*.jpg"))

def predict(rd, split, i, variant):
    if variant == "oneshot":
        j = X.loads(rd.ask(pages(split, i), ONESHOT, 400)) or {}; g = lambda s: j.get(s) if isinstance(j.get(s), dict) else {}
        return tuple(str(g(s).get("status", "")).upper().strip() for s in S), tuple(X.num(g(s).get("amount_lakh")) for s in S), None
    f = X.read_bundle(rd, pages(split, i), checks=variant == "full"); r = rules.decide(f)
    return tuple(r[s]["status"] for s in S), tuple(r[s]["amount"] for s in S), f

def fields(t, docs, f):
    """(field, correct, wrong, left blank) against the truth. A blank for a field that is truly unreadable is correct."""
    D = lambda s: date.fromisoformat(s) if s else None; out = []
    def add(n, want, got): out.append((n, got == want, got is not None and got != want, got is None and want is not None))
    low = lambda s: " ".join(s.lower().replace(".", " ").split()) if s else None
    m = dict(claim=[("claim_name", "deceased", low), ("claimant", "claimant", low), ("claim_date", "claim_date", D)], death=[("death_name", "deceased", low), ("death_date", "date_of_death", D)],
             front=[("holder", "holder", low), ("dob", "date_of_birth", D), ("opened", "opened_on", D), ("nominee", "nominee", low), ("pmjdy", "pmjdy", lambda x: x)],
             fir=[("fir_name", "victim", low), ("fir_date", "occurrence_date", D)], pm=[("med_name", "deceased", low), ("med_date", "date_of_death", D)], hospital=[("med_name", "deceased", low), ("med_date", "date_of_death", D)])
    for k in docs:
        for a, b, fn in m.get(k, []):
            got = f.get(a); add(f"{k}.{b}", fn(t[k][b]), low(got) if fn is low else got)
    return out

def rows_score(t, f):
    n = lambda s: float(s.replace(",", "")) if s else 0.0
    want = [(a, n(o), n(i)) for a, _, o, i in t["passbook"]["rows"]]; got = [(str(r["date"]), r["out"], r["in"]) for r in f.get("rows", [])]
    pool = list(got); hit = 0
    for w in want:
        if w in pool: pool.remove(w); hit += 1
    return hit, len(want), len(got)

def report(split, tag, variant, quiet=False, cache="results/raw"):
    rd, L = Reader(cache=cache, tag=tag, replay=True), labels(split); ok = tot = fam = promised = denied = passed = 0; found = due = ticked = 0; miss = []; F = {}; R = [0, 0, 0]
    for i, c in L.items():
        try: st, am, f = predict(rd, split, i, variant)
        except RuntimeError: return None
        same = [a == b and (b != "PAY" or x == y) for a, b, x, y in zip(st, c["expect"], am, c["amounts"])]; ok += sum(same); tot += 3; fam += all(same)
        promised += sum(a == "PAY" and b != "PAY" for a, b in zip(st, c["expect"])); denied += sum(a == "NO" and b != "NO" for a, b in zip(st, c["expect"]))
        passed += sum(a == "PERSON" and b != "PERSON" for a, b in zip(st, c["expect"]))
        due += sum(y for b, y in zip(c["expect"], c["amounts"]) if b == "PAY"); found += sum(y for a, b, y in zip(st, c["expect"], c["amounts"]) if a == b == "PAY")
        ticked += sum(y for s, b, y in zip(S, c["expect"], c["amounts"]) if b == "PAY" and s in c["asked"])
        if not all(same): miss.append(f"  {i} {c['why']}\n      expected {tuple(c['expect'])}, got {st}" + (f"  {'; '.join(f['notes'])}" if f and f["notes"] else ""))
        if f:
            for n, a, b, d in fields(c["truth"], c["docs"], f): F.setdefault(n, [0, 0, 0, 0]); F[n] = [F[n][0] + a, F[n][1] + b, F[n][2] + d, F[n][3] + 1]
            if "blurred" not in c["why"]: R = [x + y for x, y in zip(R, rows_score(c["truth"], f))]
    res = dict(split=split, reader=tag, variant=variant, families=len(L), families_right=fam, decisions=tot, decisions_right=ok, wrongly_promised=promised, wrongly_refused=denied, sent_to_person_needlessly=passed,
               lakh_due=due, lakh_found=found, lakh_if_only_ticked_scheme=ticked, fields={k: dict(right=a, wrong=b, blank=d, total=n) for k, (a, b, d, n) in F.items()}, passbook_rows=dict(matched=R[0], truth=R[1], read=R[2]))
    if not quiet:
        print(f"\n=== {tag} / {variant} / {split} ===\nFamilies fully right: {fam} of {len(L)}\nScheme decisions right: {ok} of {tot} ({100*ok/tot:.1f}%)\nWrongly promised: {promised}   Wrongly refused: {denied}   Sent to a person needlessly: {passed}"
              f"\nMoney found: Rs {found} lakh of Rs {due} lakh due. Claiming only the ticked scheme: Rs {ticked} lakh.")
        if F:
            a, b, d, n = (sum(v[k] for v in F.values()) for k in range(4)); print(f"Fields: {a} of {n} right ({100*a/n:.1f}%), {b} wrong, {d} left blank\nPassbook rows: {R[0]} of {R[1]} matched, {R[2]} read")
            for k, v in F.items(): print(f"   {k:28s} {v[0]:3d}/{v[3]:<3d} wrong {v[1]} blank {v[2]}")
        print("Families not fully right:" if miss else "No misses."); print("\n".join(miss))
    return res

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--run", action="store_true"); a.add_argument("--split", default="test"); a.add_argument("--shard", default="0/1"); a.add_argument("--variants", default="full,nochecks,oneshot"); a.add_argument("--first", type=int); a.add_argument("--cache", default="results/raw"); a = a.parse_args(); FIRST = a.first
    if a.run:
        k, n = map(int, a.shard.split("/")); rd = Reader()
        for v in a.variants.split(","):
            for j, i in enumerate(labels(a.split)):
                if j % n == k:
                    try: print(v, i, predict(rd, a.split, i, v)[0], flush=True)
                    except Exception as e: print(v, i, "ERROR", repr(e)[:300], flush=True)
        sys.exit()
    done = []
    for d in sorted(glob.glob(a.cache + "/*")):
        for v in a.variants.split(","):
            r = report(a.split, os.path.basename(d), v, cache=a.cache); done += [r] if r else []
    if done: json.dump(done, open(f"results/results_{a.split}{f'_first{FIRST}' if FIRST else ''}.json", "w", encoding="utf8"), indent=1)
    else: print("No complete set of saved answers yet.")
