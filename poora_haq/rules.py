"""Scheme rules, in plain code. The model reads; this file decides. Sources: docs/SOURCES.md.

PAY    looks payable        NO      not covered
PAPER  a paper is missing   PERSON  a human must decide
"""
import re
from datetime import date, timedelta
from difflib import SequenceMatcher

PAY, NO, PAPER, PERSON = "PAY", "NO", "PAPER", "PERSON"
PRORATA = {6: 436, 7: 436, 8: 436, 9: 342, 10: 342, 11: 342, 12: 228, 1: 228, 2: 228, 3: 114, 4: 114, 5: 114}
CARD = re.compile(r"\b(ATM|POS|AEPS|MICRO ?ATM|ECOM|E-COM|BANK MITRA|BC)\b", re.I)
UNDO = re.compile(r"REVERS|FAILED|DECLIN|RETURN|REFUND", re.I)

def named(word, text):
    """Is this scheme named in a passbook line? Patram can drop or repeat a J (PMJBY for PMJJBY; seen on practice family D06)."""
    return word in re.sub(r"PMJ+BY", "PMJJBY", text.upper())

def same_name(a, b):
    """True, False, or None when unsure. Initials may stand for a full name."""
    if not a or not b: return None
    A, B = (re.findall(r"[a-z]+", x.lower()) for x in (a, b))
    if A == B: return True
    if not A or not B: return None
    hit = lambda x, y: x == y or (min(len(x), len(y)) <= 2 and (x[0] == y[0])) or SequenceMatcher(None, x, y).ratio() >= .84
    if hit(A[0], B[0]) and hit(A[-1], B[-1]) and min(len(A[0]), len(B[0])) > 2: return True
    return False if SequenceMatcher(None, " ".join(A), " ".join(B)).ratio() < .72 else None

def cover_year(d):
    """Cover runs 1 June to 31 May."""
    y = d.year if d.month >= 6 else d.year - 1
    return date(y, 6, 1), date(y + 1, 5, 31)

def age_nearest(dob, on):
    return round((on - dob).days / 365.25)

def age_completed(dob, on):
    return on.year - dob.year - ((on.month, on.day) < (dob.month, dob.day))

def premium(rows, word, amounts, day):
    """The premium that covers `day`: (row, is_renewal, reversed_row)."""
    start, end = cover_year(day)
    def debits(s, e):
        out = []
        for i, r in enumerate(rows):
            if not named(word, r["text"]) or not r["out"] or UNDO.search(r["text"]) or r["out"] not in amounts: continue
            # A full-price debit in the last week of May renews the NEXT year; a Rs 114 debit in May joins the current one.
            early = r["date"].month == 5 and r["date"].day >= 25 and r["out"] == max(amounts)
            if s <= (max(r["date"], date(r["date"].year, 6, 1)) if early else r["date"]) <= e:
                back = next((q for q in rows[i + 1:] if named(word, q["text"]) and UNDO.search(q["text"]) and q["in"] == r["out"]
                             and (q["date"] - r["date"]).days <= 15), None)
                out.append((r, back))
        return out
    now = [x for x in debits(start, end) if x[0]["date"] <= day]
    live = [r for r, back in now if not back]
    before = [r for r, back in debits(date(start.year - 1, 6, 1), start - timedelta(1)) if not back]
    return (live[0] if live else None), bool(before), next((b for _, b in now if b), None)

def decide(f):
    """f: facts from the papers. Dates are `date` or None. Returns {scheme: {status, amount, why, need, due}}."""
    have, rows = set(f["kinds"]), f.get("rows") or []
    out = {s: dict(status=None, amount=0, why=[], need=[], due=None) for s in ("PMJJBY", "PMSBY", "RuPay")}
    J, S, R = out["PMJJBY"], out["PMSBY"], out["RuPay"]
    def everyone(status, why, need=None):
        for o in out.values():
            if o["status"] is None:
                o["status"] = status; o["why"].append(why)
                if need: o["need"].append(need)

    # 1. Papers every scheme needs, and doubts that block every scheme.
    if "death" not in have: everyone(PAPER, "There is no death certificate in the bundle.", "Death certificate from the registrar")
    if "front" not in have or "passbook" not in have: everyone(PAPER, "The passbook details or entries are missing.", "Passbook first page and entries")
    names = [("claim form", f.get("claim_name")), ("passbook", f.get("holder")), ("death certificate", f.get("death_name")),
             ("police report", f.get("fir_name")), ("post-mortem or hospital record", f.get("med_name"))]
    ref = f.get("holder") or f.get("claim_name")
    for label, n in names:
        if n and ref and same_name(ref, n) is not True: everyone(PERSON, f"The {label} is in the name of {n}, but the passbook says {ref}.")
    if "death" in have and not f.get("death_name"): everyone(PERSON, "The name on the death certificate could not be read.")
    dod = f.get("death_date")
    if "death" in have and not dod: everyone(PERSON, "The date of death on the certificate could not be read with confidence.")
    for label, x in (("post-mortem or hospital record", f.get("med_date")), ("claim form", f.get("claim_death_date"))):
        if x and dod and x != dod: everyone(PERSON, f"The death certificate says {dod:%d/%m/%Y} but the {label} says {x:%d/%m/%Y}.")
    if "passbook" in have and f.get("rows_state") == "unreadable": everyone(PERSON, "The passbook entries could not be read. Ask for a clearer copy or a printed statement.")
    if f.get("nominee") and f.get("claimant") and same_name(f["nominee"], f["claimant"]) is False:
        everyone(PAPER, f"The claimant is {f['claimant']}, but the passbook nominee is {f['nominee']}.", "Claim by the nominee, or a legal heir or succession certificate")
    if all(o["status"] for o in out.values()): return out

    # 2. How the person died.
    text = " ".join(str(f.get(k) or "") for k in ("manner", "cause", "fir_facts")).lower()
    suicide = bool(re.search(r"suicid|self.?inflict", text)); alcohol = bool(re.search(r"alcohol|intoxicat|liquor", text))
    accident = bool(have & {"fir", "pm", "hospital"}) and not suicide and bool(
        re.search(r"accident|collision|struck|hit |snake|fall|drown|electrocut|burn|truck|vehicle", text))
    acc_day = f.get("fir_date") or dod
    partial = f.get("rows_state") == "partial"            # some rows failed the balance check, so "not found" is not proof
    first = min((r["date"] for r in rows), default=None)
    start, _ = cover_year(dod)
    seen_all = first is not None and first <= start - timedelta(7)

    def yearly(o, word, amounts):
        row, renewal, back = premium(rows, word, amounts, dod)
        if row:
            o["why"].append(f"Premium of Rs {row['out']:.0f} was debited on {row['date']:%d/%m/%Y}."); return row, renewal
        if back: o.update(status=NO); o["why"].append(f"The premium was debited but returned on {back['date']:%d/%m/%Y}, so there was no cover.")
        elif partial: o.update(status=PERSON); o["why"].append("No premium was found, but some passbook lines could not be checked.")
        elif not seen_all:
            o.update(status=PAPER); o["why"].append("The passbook pages do not go back far enough to show the premium."); o["need"].append(f"Bank statement from 1 May {start.year}")
        else: o.update(status=NO); o["why"].append(f"No premium was paid for the cover year starting 1 June {start.year}.")
        return None, False

    # 3. PMJJBY: any cause, up to age 55, 30-day wait for new joiners unless it was an accident.
    dob = f.get("dob")
    if dob and age_nearest(dob, dod) >= 55: J.update(status=NO); J["why"].append(f"Life cover ends at 55; age at death was about {age_nearest(dob, dod)}.")
    else:
        row, renewal = yearly(J, "PMJJBY", set(PRORATA.values()))
        if row:
            J.update(status=PAY, amount=2); wait = (dod - row["date"]).days
            if wait < 30 and not renewal and not accident:
                if row["out"] == 436 and not seen_all: J.update(status=PERSON); J["why"].append("It is not clear whether this was a renewal or a new joining.")
                else: J.update(status=NO, amount=0); J["why"].append(f"Death from illness came {wait} days after joining, inside the 30-day waiting period.")
            elif not dob: J.update(status=PERSON); J["why"].append("The date of birth could not be read, so the age limit is unchecked.")
            else: J["why"].append("Life cover pays for death from any cause.")

    # 4. The two accident covers.
    proof = [n for k, n in (("fir", "Police report (FIR or panchnama)"), ("pm", "Post-mortem report")) if k not in have]
    if not accident:
        why = "The papers point to suicide, which accident cover excludes." if suicide else "Nothing in the papers shows an accident; this cover is for accidents only."
        for o in (S, R): o.update(status=NO); o["why"].append(why)
        return finish(out, f, acc_day)
    if dob and not 18 <= age_completed(dob, dod) <= 70: S.update(status=NO); S["why"].append(f"Accident cover is for ages 18 to 70; age was {age_completed(dob, dod)}.")
    else:
        row, _ = yearly(S, "PMSBY", {20})
        if row:
            S.update(status=PAY, amount=2)
            if alcohol: S.update(status=PERSON); S["why"].append("The post-mortem mentions alcohol. The insurer may question this.")
            elif proof and "hospital" not in have: S.update(status=PAPER); S["need"] += proof
            elif not dob: S.update(status=PERSON); S["why"].append("The date of birth could not be read, so the age limit is unchecked.")
    R["amount"] = 2 if (f.get("opened") or date(2019, 1, 1)) > date(2018, 8, 28) else 1
    if f.get("pmjdy") is None: R.update(status=PERSON); R["why"].append("The account type could not be read.")
    elif not f["pmjdy"]: R.update(status=NO, amount=0); R["why"].append("This is not a Jan Dhan account with a RuPay card.")
    else:
        lo = acc_day - timedelta(90)
        near = [(i, r) for i, r in enumerate(rows) if lo <= r["date"] <= acc_day and r["out"]]
        def failed(i, r): return any(UNDO.search(q["text"]) and q["in"] == r["out"] and (q["date"] - r["date"]).days <= 5 for q in rows[i + 1:])
        good = [r for i, r in near if CARD.search(r["text"]) and not UNDO.search(r["text"]) and not failed(i, r)]
        if good: R.update(status=PAY); R["why"].append(f"Card used on {good[-1]['date']:%d/%m/%Y}, {(acc_day - good[-1]['date']).days} days before the accident.")
        elif any("UPI" in r["text"].upper() for _, r in near): R.update(status=PERSON); R["why"].append("Only UPI payments fall in the 90 days before the accident. Ask the bank if any card use counts.")
        elif partial: R.update(status=PERSON); R["why"].append("No card use was found, but some passbook lines could not be checked.")
        elif first is None or first > lo: R.update(status=PAPER); R["need"].append(f"Bank statement from {lo:%d/%m/%Y}")
        else: R.update(status=NO, amount=0); R["why"].append(f"No successful card use between {lo:%d/%m/%Y} and {acc_day:%d/%m/%Y}.")
        if R["status"] in (PAY, PAPER):
            if alcohol: R.update(status=PERSON); R["why"].append("The post-mortem mentions alcohol, which this policy can exclude.")
            elif f.get("claim_date") and (f["claim_date"] - acc_day).days > 90:
                R.update(status=PERSON); R["why"].append(f"The 90-day limit for reporting ended on {acc_day + timedelta(90):%d/%m/%Y}. The insurer accepts late claims only in special cases.")
            elif proof: R.update(status=PAPER); R["need"] += proof
            elif f.get("opened") is None: R.update(status=PERSON); R["why"].append("The account opening date decides between Rs 1 lakh and Rs 2 lakh, and it could not be read.")
    return finish(out, f, acc_day)

def finish(out, f, acc_day):
    if out["RuPay"]["status"] in (PAY, PAPER) and acc_day: out["RuPay"]["due"] = acc_day + timedelta(90)
    for o in out.values():
        if o["status"] == NO: o["amount"] = 0
    return out
