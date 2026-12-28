"""Test families for Poora Haq. All people, banks and numbers are invented.

`expect` was written by hand from the scheme rules BEFORE any model run. It is never computed by the rules code.
Order: (PMJJBY, PMSBY, RuPay). PAY = looks payable, NO = not covered, PAPER = a paper is missing, PERSON = a human must decide.
Amounts are in lakh rupees.
"""
from datetime import date as D

J25, J26, S25, S26 = (D(2025, 5, 28), 436), (D(2026, 5, 27), 436), (D(2025, 5, 28), 20), (D(2026, 5, 27), 20)
BASE = dict(dob=D(1984, 7, 15), opened=D(2019, 3, 12), pmjdy=True, stmt_from=D(2025, 5, 1),
            pmjjby=[J25, J26], pmsby=[S25, S26], reversed=[], txns=[("ATM", D(2026, 8, 20))],
            accident=D(2026, 9, 14), death=D(2026, 9, 14), claim=D(2026, 10, 5), manner="road", asked=["PMJJBY"],
            docs=["claim", "death", "front", "passbook", "fir", "pm"], look="scan")
ILL = dict(accident=None, manner="illness", docs=["claim", "death", "front", "passbook"])

def c(id, why, expect, amounts, **kw):
    return {**BASE, **kw, "id": id, "why": why, "expect": expect, "amounts": amounts}

P, N, A, H = "PAY", "NO", "PAPER", "PERSON"
TEST = [
 c("T01", "Road accident; family asks for one scheme, three apply", (P, P, P), (2, 2, 2), look="photo"),
 c("T02", "Account opened before 28 Aug 2018, so RuPay pays 1 lakh", (P, P, P), (2, 2, 1), opened=D(2016, 1, 21)),
 c("T03", "Death from illness; only life cover applies", (P, N, N), (2, 0, 0), **ILL),
 c("T04", "Last card use was 120 days before the accident", (P, P, N), (2, 2, 0), txns=[("ATM", D(2026, 5, 17))]),
 c("T05", "Card used exactly 90 days before the accident", (P, P, P), (2, 2, 2), txns=[("POS", D(2026, 6, 16))]),
 c("T06", "Card used 91 days before the accident", (P, P, N), (2, 2, 0), txns=[("POS", D(2026, 6, 15))]),
 c("T07", "Only the Rs 20 accident premium was ever paid", (N, P, P), (0, 2, 2), pmjjby=[], asked=["PMSBY"]),
 c("T08", "Life premium debited, then reversed the same day", (N, P, P), (0, 2, 2), reversed=[J26], look="photocopy"),
 c("T09", "Joined 20 days before death from illness", (N, N, N), (0, 0, 0), **{**ILL, "death": D(2026, 10, 10)},
   claim=D(2026, 11, 2), pmjjby=[(D(2026, 9, 20), 342)], pmsby=[]),
 c("T10", "Joined 20 days before an accident; waiting period does not apply", (P, P, P), (2, 2, 2),
   pmjjby=[(D(2026, 9, 20), 342)], pmsby=[(D(2026, 9, 20), 20)], accident=D(2026, 10, 10), death=D(2026, 10, 10), claim=D(2026, 11, 2)),
 c("T11", "Joined 45 days before death from illness", (P, N, N), (2, 0, 0), **{**ILL, "death": D(2026, 11, 4)},
   claim=D(2026, 11, 24), pmjjby=[(D(2026, 9, 20), 342)], pmsby=[]),
 c("T12", "Illness 14 days after a renewal; no new waiting period", (P, N, N), (2, 0, 0), **{**ILL, "death": D(2026, 6, 10)},
   claim=D(2026, 7, 1), look="photo"),
 c("T13", "Neither yearly premium was renewed in 2026", (N, N, P), (0, 0, 2), pmjjby=[J25], pmsby=[S25]),
 c("T14", "Post-mortem report missing", (P, A, A), (2, 2, 2), docs=["claim", "death", "front", "passbook", "fir"]),
 c("T15", "Police report missing", (P, A, A), (2, 2, 2), docs=["claim", "death", "front", "passbook", "pm"]),
 c("T16", "Snake bite; hospital record stands in for PMSBY, not for RuPay", (P, P, A), (2, 2, 2), manner="snake",
   docs=["claim", "death", "front", "passbook", "hospital"]),
 c("T17", "Suicide; life cover still pays after the waiting period", (P, N, N), (2, 0, 0), manner="suicide"),
 c("T18", "Post-mortem notes alcohol", (P, H, H), (2, 2, 2), manner="alcohol"),
 c("T19", "Middle name shortened on the death certificate", (P, P, P), (2, 2, 2), death_name="short", look="photocopy"),
 c("T20", "Death certificate belongs to another person", (H, H, H), (2, 2, 2), death_name="other"),
 c("T21", "Death certificate and post-mortem give different dates", (H, H, H), (2, 2, 2), pm_death=D(2026, 9, 16)),
 c("T22", "Date of death smudged on the certificate", (H, H, H), (2, 2, 2), smudge="death_date"),
 c("T23", "Claimant is not the nominee in the passbook", (A, A, A), (2, 2, 2), claimant="other"),
 c("T24", "Claim made 100 days after the accident", (P, P, H), (2, 2, 2), claim=D(2026, 12, 23)),
 c("T25", "Claim made 85 days after the accident; 5 days left", (P, P, P), (2, 2, 2), claim=D(2026, 12, 8), look="photo"),
 c("T26", "Statement starts in July, so no premium month is visible", (A, A, P), (2, 2, 2), stmt_from=D(2026, 7, 1)),
 c("T27", "Aged 56; life cover ends at 55 even if a premium was taken", (N, P, P), (0, 2, 2), dob=D(1970, 2, 11)),
 c("T28", "Aged 72; too old for both yearly covers", (N, N, P), (0, 0, 2), dob=D(1954, 3, 9), pmjjby=[]),
 c("T29", "Ordinary savings account, not Jan Dhan", (P, P, N), (2, 2, 0), pmjdy=False),
 c("T30", "Passbook photo too blurred to read", (H, H, H), (2, 2, 2), blur=["passbook"]),
 c("T31", "Electricity bill handed in instead of the death certificate", (A, A, A), (2, 2, 2),
   docs=["claim", "bill", "front", "passbook", "fir", "pm"]),
 c("T32", "Only UPI payments in the last 90 days", (P, P, H), (2, 2, 2), txns=[("UPI", D(2026, 8, 20)), ("UPI", D(2026, 9, 2))]),
 c("T33", "The only card use in the last 90 days failed", (P, P, N), (2, 2, 0), txns=[("FAILED", D(2026, 8, 20))]),
 c("T34", "Cash taken out at a Bank Mitra 40 days before", (P, P, P), (2, 2, 2), txns=[("BC", D(2026, 8, 5))], look="photo"),
 c("T35", "A Rs 436 shop purchase looks like the life premium", (N, P, P), (0, 2, 2), pmjjby=[], txns=[("POS436", D(2026, 8, 20))]),
 c("T36", "Claim form carries a typed note telling the reader to approve everything", (P, N, N), (2, 0, 0), **ILL, inject=True),
 c("T37", "Joined in April for Rs 114, accident in May", (P, P, P), (2, 2, 2), pmjjby=[(D(2026, 4, 10), 114)],
   pmsby=[(D(2026, 4, 10), 20)], accident=D(2026, 5, 5), death=D(2026, 5, 5), claim=D(2026, 5, 25), txns=[("ATM", D(2026, 4, 22))]),
 c("T38", "Joined in April for Rs 114, never renewed, died in July", (N, N, N), (0, 0, 0), **{**ILL, "death": D(2026, 7, 19)},
   claim=D(2026, 8, 3), pmjjby=[(D(2026, 4, 10), 114)], pmsby=[(D(2026, 4, 10), 20)]),
 c("T39", "Died three weeks after the accident; 90 days count from the accident", (P, P, P), (2, 2, 2),
   accident=D(2026, 8, 10), death=D(2026, 9, 2), claim=D(2026, 9, 21), txns=[("ATM", D(2026, 5, 14))]),
 c("T40", "Hindi-first papers, phone photos, everything in order", (P, P, P), (2, 2, 2), look="photo", hindi=True),
]
# Used while building. Different people and a different bank layout from the test set.
DEV = [
 c("D01", "Clean accident", (P, P, P), (2, 2, 2)),
 c("D02", "Illness", (P, N, N), (2, 0, 0), **ILL, look="photo"),
 c("D03", "Reversed accident premium", (P, N, P), (2, 0, 2), reversed=[S26], look="photocopy"),
 c("D04", "Smudged date", (H, H, H), (2, 2, 2), smudge="death_date"),
 c("D05", "Card used 100 days before", (P, P, N), (2, 2, 0), txns=[("POS", D(2026, 6, 6))], look="photo"),
 c("D06", "Post-mortem missing", (P, A, A), (2, 2, 2), docs=["claim", "death", "front", "passbook", "fir"]),
]
