"""Feeds the TRUE facts (no model) to the rules and compares with the hand-written answers."""
import json, sys
from datetime import date
from poora_haq.rules import decide
HOW = {"road": "Accidental. truck hit", "snake": "Snake bite (accidental)", "suicide": "Suicidal", "alcohol": "Accidental. Smell of alcohol noted"}
sys.path.insert(0, "data"); import cases
D = lambda s: date.fromisoformat(s) if s else None
def facts(c, t):
    g = lambda k, x: t.get(k, {}).get(x); med = t.get("pm") or t.get("hospital") or {}
    num = lambda s: float(s.replace(",", "")) if s else 0
    rows = [dict(date=D(a), text=b, out=num(o), **{"in": num(i)}) for a, b, o, i in g("passbook", "rows") or []]
    f = dict(kinds=c["docs"], claim_name=g("claim", "deceased"), claimant=g("claim", "claimant"), claim_date=D(g("claim", "claim_date")), claim_death_date=D(g("claim", "date_of_death")),
                 death_name=g("death", "deceased"), death_date=D(g("death", "date_of_death")), holder=g("front", "holder"), dob=D(g("front", "date_of_birth")), opened=D(g("front", "opened_on")),
                 pmjdy=g("front", "pmjdy"), nominee=g("front", "nominee"), rows=rows, rows_state="unreadable" if c.get("blur") else "ok", fir_name=g("fir", "victim"), fir_date=D(g("fir", "occurrence_date")),
                 med_name=med.get("deceased"), med_date=D(med.get("date_of_death")), manner=HOW.get(c["manner"]) if med else None, fir_facts=HOW.get(c["manner"], "").replace("Smell of alcohol noted", "") if "fir" in t else None)
    return f

if __name__ == "__main__":
    bad = n = 0
    for split in ("dev", "test"):
        L = json.load(open(f"data/{split}/labels.json", encoding="utf8"))
        for c in getattr(cases, split.upper()):
            f = facts(c, L[c["id"]]["truth"])
            r = decide(f); got = tuple(o["status"] for o in r.values()); amt = tuple(o["amount"] for o in r.values()); n += 1
            okamt = all(a == b for a, b, s in zip(amt, c["amounts"], got) if s == "PAY")
            if got != tuple(c["expect"]) or not okamt: bad += 1; print(c["id"], c["why"], "\n   want", c["expect"], c["amounts"], "\n   got ", got, amt, [o["why"] for o in r.values()])
    print(f"{n - bad} of {n} families match the hand-written answers"); sys.exit(bool(bad))
