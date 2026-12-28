"""A stand-in for Patram, for building and testing the app without a GPU. It looks up our own sample pages in the ANSWER KEY; it reads nothing.
Its answers are never used in any result: evaluate.py does not import it, and the app shows "Answer key" wherever it is used."""
import hashlib, json, sys, time
from datetime import date
from pathlib import Path
from . import extract as X
ROOT = Path(__file__).parent.parent; dm = lambda s: "/".join(reversed(s.split("-"))) if s else None

def balances(c):
    """The passbook exactly as printed, with balances."""
    sys.path[:0] = [str(ROOT / "data")]; import make_documents as M
    n = lambda s: float(s.replace(",", "")) if s else None
    return [dict(date=x.isoformat(), text=t, out=n(a), **{"in": n(k)}, bal=n(z)) for x, t, a, k, z in M.ledger(c, M.people(c))]

class StandIn:
    tag, name = "answer key", "Answer key"
    def __init__(self, delay=0.0):
        sys.path[:0] = [str(ROOT / "data"), str(ROOT)]; import cases; from test_rules import HOW
        self.how, self.delay, self.pages = HOW, delay, {}
        for split in ("dev", "test"):
            L = json.load(open(ROOT / f"data/{split}/labels.json", encoding="utf8"))
            for c in getattr(cases, split.upper()):
                for i, k in enumerate(L[c["id"]]["docs"]): self.pages[hashlib.sha256((ROOT / f"data/{split}/{c['id']}/page_{i+1}.jpg").read_bytes()).digest()] = (c, k, L[c["id"]]["truth"][k])
    def ask(self, images, prompt, max_tokens=0):
        time.sleep(self.delay); b = images[0] if isinstance(images[0], bytes) else Path(images[0]).read_bytes(); hit = self.pages.get(hashlib.sha256(b).digest())
        if prompt == X.CLASSIFY: return X.KINDS.get(hit[1] if hit else "other", X.KINDS["other"])
        if not hit: return "[]" if prompt == X.TABLE else "{}"
        c, k, t = hit; g = t.get
        if prompt == X.TABLE: return "[]" if c.get("blur") else json.dumps([dict(date=dm(r["date"]), particulars=r["text"], withdrawal=r["out"], deposit=r["in"], balance=r["bal"]) for r in balances(c)])
        v = dict(claim=lambda: dict(deceased_name=g("deceased"), date_of_death=dm(g("date_of_death")), claimant_name=g("claimant"), date_of_claim=dm(g("claim_date"))), death=lambda: dict(deceased_name=g("deceased"), date_of_death=dm(g("date_of_death"))),
                 front=lambda: dict(account_holder=g("holder"), date_of_birth=dm(g("date_of_birth")), account_type="SB-PMJDY" if g("pmjdy") else "SB-GENERAL", account_opened_on=dm(g("opened_on")), nominee_name=g("nominee")),
                 fir=lambda: dict(victim_name=g("victim"), date_of_occurrence=dm(g("occurrence_date")), brief_facts=self.how.get(c["manner"], "").replace("Smell of alcohol noted", "").strip()),
                 pm=lambda: dict(deceased_name=g("deceased"), date_of_death=dm(g("date_of_death")), manner_of_death=self.how.get(c["manner"])), hospital=lambda: dict(deceased_name=g("deceased"), date_of_death=dm(g("date_of_death")), cause_of_death=self.how.get(c["manner"])))[k]()
        for (kind, field), q in X.AGAIN.items():
            if kind == k and prompt.startswith(q): return v.get(field) or "UNREADABLE"
        return json.dumps(v)
