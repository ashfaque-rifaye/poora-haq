# Poora Haq (पूरा हक़): finds the insurance covers a family can claim after a death

When someone with a basic bank account dies in India, their family may be owed up to three insurance covers. Each has its own form, papers and dates. Poora Haq lets a bank clerk photograph the family's papers. **Patram 1.5 reads them. Plain code, not a model, decides** which covers look payable, what is missing, and what a person must check.

| Cover | Pays | Main conditions the code checks |
|---|---|---|
| Life cover (PMJJBY) | ₹2 lakh, any cause | premium paid for that year, age, 30-day wait for new joiners |
| Accident cover (PMSBY) | ₹2 lakh | accidental death, ₹20 premium paid, police report and post-mortem |
| RuPay card cover (Jan Dhan accounts) | ₹2 lakh, or ₹1 lakh for accounts opened up to 28 Aug 2018 | accidental death, card used in the 90 days before, reported within 90 days |

Four answers are possible: **PAY** (looks payable), **NO**, **PAPER** (bring this paper) and **PERSON** (a person must check). The insurer always makes the final decision.

**Live app:** https://poora-haq.vercel.app  |  **Video:** [docs/Poora-Haq-demo.mp4](docs/Poora-Haq-demo.mp4)  |  **Pitch deck:** [docs/Poora-Haq-pitch-deck.pdf](docs/Poora-Haq-pitch-deck.pdf)  |  **Write-up:** [docs/Poora-Haq-writeup.pdf](docs/Poora-Haq-writeup.pdf)

![The answer screen, read live by Patram 1.5](docs/shots/answer.jpg)

## Results
One AMD Instinct MI300X, 28 Dec 2026. 40 invented families, 225 pages, 120 decisions. The expected answers were written before any model run.

| | Families fully right | Decisions right | Wrongly promised |
|---|---|---|---|
| **Patram reads, our rules decide** | 40 of 40 | **120 of 120** | 0 |
| Same, without the extra checks | 40 of 40 | 120 of 120 | 0 |
| Patram decides alone (baseline) | 8 of 40 | 66 of 120 | 51 |

- **Fields:** 527 of 528 right, 0 wrong, 1 left blank. Passbook lines: 928 of 928.
- **CORD v2 public receipts** (99 of 100; one saved answer was lost): totals 89 of 94, subtotals 64 of 64, line prices F1 0.928.
- **Full size (bf16):** 10.77 pages a minute, 31 s per family, 17.7 GB, $4.01 per 1,000 pages.
- **4-bit:** 10.28 pages a minute, 8.4 GB, $4.20 per 1,000 pages. On the 6 practice families it gave the same right answers as full size. That is too few to prove there is no loss.

**Read these with care.** A perfect score means this test is too easy, not that the app is finished: the papers are clean and synthetic. The extra checks made no difference here. Patram often writes PMJJBY as "PMJBY"; we found that on a practice family and made the code accept it before scoring the test set. Without that fix the score is 116 of 120. Two tests did not finish and have no result: worse photos (`data/hard/`) and 4-bit on 12 test families (`results/raw/patram15-int4/`).

## See the results yourself (no GPU, about 15 seconds)
```
pip install pillow
python results.py        # prints every number above from Patram's saved answers
python test_rules.py     # the rules against hand-written answers
```
Every raw answer from Patram is in `results/raw/` and `results/speed_raw/`.

## Run the app
```
python app.py                                        # http://localhost:8600, saved readings
PATRAM_LOCAL=1 python app.py                         # live reading, on a machine with a GPU
```

## Run Patram yourself
Ask for access at https://huggingface.co/bharatgenai/Patram1.5-7B, then on a machine with a GPU (18 GB of memory in bf16):
```
pip install transformers==4.57.6 accelerate bitsandbytes einops pillow requests
python evaluate.py --run && python evaluate.py
```
We used one rented AMD Instinct MI300X. The exact steps are in [gpu/README.md](gpu/README.md).

## How it works
1. **Sort.** Patram names each page: claim form, death certificate, passbook, police report, post-mortem or hospital record.
2. **Read.** It copies out the fields as JSON. The passbook table is read row by row.
3. **Check.** Key dates and names are asked a second way; if the two answers differ, the field is left blank. A passbook checks itself: old balance + deposit − withdrawal must equal the new balance. If it doesn't, the page is read again in two enlarged halves.
4. **Decide.** `poora_haq/rules.py` applies the scheme rules. It never guesses: a blank field leads to PERSON or PAPER.
5. **Explain.** The app shows which line on which paper led to each answer, and prints a letter in Hindi or English.

## What is in here
| Path | What |
|---|---|
| `poora_haq/` | `reader.py` (asks Patram), `extract.py` (questions and checks), `rules.py` (the decision) |
| `data/` | 6 practice and 40 test families, 100% invented. Expected answers were written by hand before any model run |
| `results.py` | prints every result |
| `evaluate.py`, `benchmark.py`, `speed.py` | accuracy, public benchmark, speed and cost |
| `web/`, `app.py` | the app. The same rules run in JavaScript; `tests/rules_match.py` checks that both versions agree |
| `docs/SOURCES.md` | where the scheme rules and official links come from |

## Limits
- The papers are invented and printed by our own code. Real papers are messier, and we have not tested on them.
- Digital copies: the app points to the official site and takes the downloaded file back. It has no live link to DigiLocker or any government system. The "Practice records office" holds invented copies.
- It does not verify digital signatures or QR codes.
- The Hindi text has not been checked by a native reader.
- This is not legal or insurance advice.

Patram 1.5 is by BharatGen (Apache 2.0). CORD v2 is by NAVER CLOVA (CC BY 4.0). pdf.js is by Mozilla (Apache 2.0).
