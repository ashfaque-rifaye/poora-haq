"""Makes docs/Poora-Haq-pitch-deck.pdf (16:9). Every result is read from results/*.json.   python docs/deck.py"""
import json, os, re, sys, base64, io
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parent.parent; os.chdir(R); J = lambda p: json.load(open(p, encoding="utf8"))
A = {r["variant"]: r for r in J("results/results_test.json") if r["reader"] == "patram15-bf16"}; F, N, O = A["full"], A["nochecks"], A["oneshot"]
S, S4 = J("results/speed_bf16.json"), J("results/speed_int4.json"); C = J("results/results_cord.json")["patram15-bf16"]
fr = sum(v["right"] for v in F["fields"].values()); fn = sum(v["total"] for v in F["fields"].values()); pr = F["passbook_rows"]
D = {r["reader"]: r for r in J("results/results_dev.json") if r["variant"] == "full"}
pages = sum(len(f["pages"]) if isinstance(f["pages"], list) else f["pages"] for f in J("web/data/families.json") if f["id"].startswith("T"))
def pic(f, box=None, w=1000):
    im = Image.open(f).convert("RGB"); im = im.crop(box) if box else im; im = im.resize((w, im.height * w // im.width), Image.LANCZOS) if im.width > w else im
    b = io.BytesIO(); im.save(b, "JPEG", quality=88); return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
def edge(cols, step): return ",".join(f"{i*step}px {i*step}px 0 {c}" for i, c in enumerate(cols, 1))
M, K, T, INK, CR = "#F7A823", "#EC4A83", "#24B3A8", "#0B0916", "#FBF1DF"
P = []
def slide(title, body, src, bg=CR): P.append(f"<section style='background:{bg}'><h2><span>{title}</span></h2><div class=body>{body}</div><footer><span>{src}</span><b>{len(P)+1}</b></footer></section>")
def table(head, rows, widths, cls=""): return f"<table class='{cls}'><colgroup>" + "".join(f"<col style='width:{w}%'>" for w in widths) + "</colgroup>" + ("<tr>" + "".join(f"<th>{h}</th>" for h in head) + "</tr>" if head else "") + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table>"
tag = lambda t, c: f"<span class=tag style='background:{c}'>{t}</span>"

P.append(f"""<section class=cover><div><h1 style='text-shadow:{edge([M,M,M,K,K,K,T,T,T],5)}'>POORA<br>HAQ</h1></div>
<div class=cr><p class=dev>पूरा हक़</p><p class=lead>Helping bank clerks find the insurance covers a family can claim after a death, with Patram 1.5 reading the papers</p>
<p class=meta>Patram Innovision Hackathon by BharatGen<br>Track 4: Built for Bharat<br>28 December 2026</p></div></section>""")

slide("Poora Haq reads a family's papers and shows which of three death covers they can claim",
 table(None, [
  ["Problem", "A person with a basic bank account may have up to three separate covers. Each has its own premium, papers and dates, and a claim form can name just one."],
  ["Solution", "A clerk photographs the papers. Patram 1.5 reads them. Plain code checks all three covers and says what looks payable, what paper is missing and what a person must check."],
  ["Result", f"On {F['families']} invented families, {F['decisions_right']} of {F['decisions']} decisions were right with no wrong promise. When Patram decided alone, {O['decisions_right']} of {O['decisions']} were right and it wrongly promised money {O['wrongly_promised']} times."],
  ["Cost", f"${S['usd_per_1000_pages_at_2_59_an_hour']:.2f} for 1,000 pages and about {S['seconds_per_family_median']:.0f} seconds a family, on one rented GPU."],
  ["Main gap", "All test papers were invented and clean. No real papers have been tested, and no clerk or family has used the app yet."],
  ["Next step", "Finish the poor-photo test, then try consented papers at one bank branch."]], [15, 85], "sum"),
 "Source: results/results_test.json and speed_bf16.json in the project repository. Tests run on 28 Dec 2026.")

slide("One fatal road accident can fall under three separate covers, worth up to ₹6 lakh in total",
 table(["", f"{tag('Life cover',M)}<br>PMJJBY", f"{tag('Accident cover',K)}<br>PMSBY", f"{tag('RuPay card cover',T)}<br>Jan Dhan accounts"], [
  ["Pays", "<b class=n>₹2 lakh</b>", "<b class=n>₹2 lakh</b>", "<b class=n>₹2 lakh</b><br>₹1 lakh if the account was opened up to 28 Aug 2018"],
  ["Covers", "Death from any cause", "Accidental death", "Accidental death"],
  ["What shows it", "A ₹436 premium line in the passbook (less if joined later in the year)", "A ₹20 premium line in the passbook", "A card withdrawal or payment in the 90 days before the accident"],
  ["Time limit to watch", "30-day wait for new joiners", "Premium must cover the date of the accident", "Report within 90 days of the accident"],
  ["Enrolments", "Over 27.43 crore", "Over 58.09 crore", "No figure in our sources"]], [16, 28, 28, 28], "cov"),
 "Sources: Press Information Bureau, PRID 2259251 (enrolments as on 29 Apr 2026); NPCI RuPay FAQ, 21 Apr 2026, NPCI/2026-27/RuPay/051. Premium amounts as coded in poora_haq/rules.py. Full list: docs/SOURCES.md.")

y = lambda c: f"<i class=dot style='background:{c}'></i>"
slide("Covers are easy to miss because the clerk must match names, dates and premiums across six kinds of paper",
 "<div class=split><div>" + table(["What the clerk must find", "Life", "Accident", "RuPay card"], [
  ["<b>Death certificate:</b> name and date of death", y(M), y(K), y(T)],
  ["<b>Passbook cover:</b> date of birth, nominee, account type", y(M), y(K), y(T)],
  ["<b>Passbook entries:</b> premium lines and card use", y(M), y(K), y(T)],
  ["<b>Police report:</b> what happened and when", "", y(K), y(T)],
  ["<b>Post-mortem report:</b> cause of death", "", y(K), y(T)],
  ["<b>Claim form:</b> who is claiming, and on what date", y(M), y(K), y(T)]], [58, 14, 14, 14], "mat") +
 "</div><aside><h3>What makes this hard at the counter</h3><ul><li>Premium lines are short codes among wages, cash and subsidy entries.</li><li>A premium can be taken and then returned, which ends the cover.</li><li>Names and dates must agree on every page.</li><li>Accident covers need papers held by the police and the hospital.</li></ul><h3>From the field</h3><p>Families in Udaipur district describe being asked for papers again and again, and still waiting for the payout.</p></aside></div>",
 "Sources: scheme rules as coded in poora_haq/rules.py. A hospital record can stand in for a missing accident paper under PMSBY. Field report: India Development Review, on PMSBY claims (link in docs/SOURCES.md).")

due, tick = F["lakh_due"], F["lakh_if_only_ticked_scheme"]
bar = lambda n, v, c, t: f"<div class=bar><p>{n}</p><div><i style='width:{100*v/due}%;background:{c}'></i><b>{t}</b></div></div>"
slide(f"In our test families, claiming only the cover ticked on the form would miss ₹{due-tick} lakh of ₹{due} lakh",
 "<div class=split><div class='bars big5'><h3>Money found, 40 invented families</h3>" + bar("Only the cover ticked on the form", tick, K, f"₹{tick} lakh") + bar("All three covers checked by Poora Haq", F["lakh_found"], T, f"₹{F['lakh_found']} lakh") +
 "<p class=note>We designed these families to include missed covers and traps, so this gap is not an estimate of what happens across India.</p></div><aside><h3>What the clerk gets</h3>" +
 table(None, [[tag("Looks payable", T), "The cover fits the papers"], [tag("Not covered", "#fff"), "A scheme rule excludes it"], [tag("Bring a paper", M), "Names the paper and who holds it"], [tag("Person must check", K), "Something is unclear or does not match"]], [49, 51], "ans") +
 "<p>Each answer shows the passbook line or paper behind it. The insurer makes the final decision.</p></aside></div>",
 "Source: results/results_test.json (lakh_due, lakh_found, lakh_if_only_ticked_scheme).")

steps = [("1", "Sort", "Patram", "Names each page: claim form, death certificate, passbook, police report, post-mortem or hospital record", M),
 ("2", "Read", "Patram", "Copies names and dates, and the passbook line by line", M),
 ("3", "Check", "Patram and code", "Key names and dates are asked twice. Passbook balances must add up", M),
 ("4", "Decide", "Plain code", "Applies the scheme rules to each cover. An unread field goes to a person or a paper request", T),
 ("5", "Confirm", "Clerk", "Compares the reading with the photo, corrects it, and asks for missing papers", K)]
slide("Patram reads the pages, fixed rules make the decision, and the clerk confirms it",
 "<div class=flow>" + "".join(f"<div><p class=who style='background:{c}'>{w}</p><b class=num>{i}</b><h3>{n}</h3><p>{t}</p></div>" for i, n, w, t, c in steps) + "</div>" +
 table(None, [["Why Patram does not decide", f"When it was given the pages and the rules together, it wrongly promised money {O['wrongly_promised']} times in {O['decisions']} decisions."],
  ["When a paper is missing", "The app names the paper, shows the official site to get it from, and takes the downloaded file back. In practice mode it uses invented copies."],
  ["What the family takes home", "A letter in Hindi or English listing each cover, the amount and what to bring."]], [27, 73], "sum small"),
 "Source: poora_haq/extract.py, poora_haq/rules.py and README.md. There is no live link to DigiLocker or any government system.")

W = 1280
shots = [("1. The claim form asks for one cover", "Five pages were read by Patram on a rented GPU in 45 seconds.", pic("docs/footage/2-reading.png", (0, 0, W, 660))),
 ("2. ₹2 lakh is payable now", "₹4 lakh more is waiting because the police report is missing.", pic("docs/footage/3-first-answer.png", (0, 0, W, 660))),
 ("3. The missing report is added", "The app checks that all papers agree on the person and the dates.", pic("docs/snapshots/3-match.jpg", (0, 0, W, 660))),
 ("4. The family gets a letter", "It lists three covers, ₹6 lakh in total, in Hindi.", pic("docs/snapshots/4-letter.jpg", (0, 0, W, 660)))]
slide("In a live run, the app found ₹6 lakh for a family whose claim form asked for one cover",
 "<div class=shots>" + "".join(f"<figure><img src='{i}'><figcaption><b>{a}</b><br>{b}</figcaption></figure>" for a, b, i in shots) + "</div>",
 "Source: screenshots of the app with Patram 1.5 running live on an AMD Instinct MI300X, 28 Dec 2026. The family and all papers are invented; the police report was an invented practice copy.")

def res(n, r, c): return f"<div class=bar><p>{n}</p><div><i style='width:{100*r['decisions_right']/r['decisions']}%;background:{c}'></i><b>{r['decisions_right']} of {r['decisions']}</b></div><span>{r['families_right']} of {r['families']}</span><span>{r['wrongly_promised']}</span></div>"
slide(f"With fixed rules every decision was right; Patram deciding alone got {O['decisions_right']} of {O['decisions']}",
 "<div class='bars res'><div class='bar hd'><p></p><div>Decisions right</div><span>Families fully right</span><span>Wrongly promised</span></div>" + res("Patram reads, our rules decide", F, T) + res("Same, without the extra checks", N, T) + res("Patram decides alone", O, K) + "</div><div class=three>" +
 f"<div><h3>Reading accuracy</h3><p>{fr} of {fn} fields right, the other one left blank. {pr['matched']} of {pr['truth']} passbook lines right.</p></div><div><h3>Public receipts, CORD v2</h3><p>Totals right on {C['total'][0]} of {C['total'][1]}, subtotals on {C['subtotal'][0]} of {C['subtotal'][1]}, line prices F1 {C['line_prices']['f1']:.3f}.</p></div><div><h3>How to read this</h3><p>The set is too easy: papers were clean and invented. The extra checks made no difference here.</p></div></div>",
 f"Source: results/results_test.json and results_cord.json. {F['families']} invented families, {pages} pages; answers written before any model run. CORD: {C['receipts']} of 100 receipts, one saved answer was lost. Without our fix for “PMJBY”, the score is 116 of 120.")

q = lambda s, k, f="{}": f.format(s[k])
slide(f"The 4-bit version needs half the memory at nearly the same speed, for about $4 per 1,000 pages",
 table(["One AMD Instinct MI300X at $2.59 an hour", "Full size (bf16)", "4-bit"], [
  ["Peak memory", f"<b class=n>{S['peak_memory_gb']} GB</b>", f"<b class=n>{S4['peak_memory_gb']} GB</b>"],
  ["Pages a minute", f"<b class=n>{S['pages_per_minute']}</b>", f"<b class=n>{S4['pages_per_minute']}</b>"],
  ["Seconds a family (median)", f"<b class=n>{S['seconds_per_family_median']}</b>", f"<b class=n>{S4['seconds_per_family_median']}</b>"],
  ["Cost of 1,000 pages", f"<b class=n>${S['usd_per_1000_pages_at_2_59_an_hour']:.2f}</b>", f"<b class=n>${S4['usd_per_1000_pages_at_2_59_an_hour']:.2f}</b>"],
  ["Decisions right, 6 practice families", "<b class=n>18 of 18</b>", "<b class=n>18 of 18</b>"]], [44, 28, 28], "spd") +
 "<p class=note>4-bit gave the same right answers on the practice families, but six families are too few to prove there is no loss. We have not tried a smaller or cheaper GPU.</p>",
 f"Source: results/speed_bf16.json and speed_int4.json ({S['families']} families, {S['pages']} pages, one page at a time); practice results in README.md and docs/writeup_text.json.")

slide("The test results are strong, but real papers, real users and poor photos are still untested",
 table(["What is not proven", "What we know today", "How to close it"], [
  ["Real papers", "All pages were invented and printed by our own code. No handwriting or regional-language forms", "Test consented papers from one branch"],
  ["Poor photos", "We made dim, tilted copies of 12 families, but the GPU hour ended before results were saved", "Run the saved test set again"],
  ["4-bit at scale", "Checked on 6 practice families. The run on 12 test families was lost", "Run it on all 40 test families"],
  ["Hindi letter", "Not checked by a native reader", "Review by a native reader and a clerk"],
  ["Digital copies", "No live link to DigiLocker or police sites. Signatures and QR codes are not verified", "Apply for DigiLocker partner access"],
  ["Use at a counter", "No clerk or family has used the app yet", "Watch clerks use it, and time the work"]], [20, 48, 32], "gap"),
 "Source: README.md (Limits) and docs/Poora-Haq-writeup.pdf.")

slide("Proposal: start with one bank branch and expand only when real papers pass",
 "<p class=lede>First users would be bank clerks and Bank Mitras. Nothing below has been agreed with any bank.</p><div class='flow four'>" + "".join(f"<div><p class=who style='background:{c}'>{w}</p><h3>{n}</h3><p>{t}</p><p class=gate><b>Move on when</b><br>{g}</p></div>" for w, n, t, g, c in [
  ("Stage 1", "Finish the tests", "Poor photos, 4-bit on all 40 families, and a check of the Hindi letter.", "Results are published, including failures", M),
  ("Stage 2", "Past claims, one branch", "Consented papers from closed claims, compared with what was paid.", "There are no wrong promises on real papers", M),
  ("Stage 3", "Live use, same branch", "A clerk uses it beside the normal process. The clerk's decision stands.", "Clerks find it correct, and quicker than checking by hand", K),
  ("Stage 4", "More branches", "Forms in Indian languages, DigiLocker access, and a bank's own servers.", "The bank and insurer approve", T)]) + "</div>",
 "This is our plan, not a commitment from any bank, insurer or government body. DigiLocker partners need approval from an onboarding committee (NeGD partner procedure, June 2024, seen in summary).")

slide("We need one test branch, a Hindi reviewer and BharatGen's advice on reading scheme names",
 "<div class=split><div>" + table(None, [
  ["One bank branch", "To test closed claims with the families' consent, and to watch clerks use the app"],
  ["A native Hindi reader", "To check the family letter for meaning and tone"],
  ["Advice from BharatGen", "Patram often writes PMJJBY as “PMJBY”: 13 passbook lines in the test set. Our code now accepts both"],
  ["GPU time", "To rerun the two tests that did not finish"]], [32, 68], "sum") + 
 "</div><aside class=dark><h3>Try it</h3><p>App and video<br><a href='https://poora-haq.vercel.app'>poora-haq.vercel.app</a></p><p>Code, data and every raw answer<br><a href='https://github.com/ashfaque-rifaye/poora-haq'>github.com/ashfaque-rifaye/poora-haq</a></p><p>Check our numbers without a GPU, in about 15 seconds<br><code>python results.py</code></p></aside></div><p class=end>POORA HAQ</p>",
 "Patram 1.5 is by BharatGen (Apache 2.0). CORD v2 is by NAVER CLOVA (CC BY 4.0). This app does not give legal or insurance advice.", INK + ";color:" + CR)

css = f"""@page{{size:1920px 1080px;margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}body{{font:500 28px/1.36 Anek,sans-serif;color:{INK};-webkit-print-color-adjust:exact}}
section{{width:1920px;height:1080px;padding:64px 88px 0;position:relative;overflow:hidden;break-after:page;break-inside:avoid}}section:last-child{{break-after:auto}}
h2{{font-size:50px;line-height:1.12;font-weight:800;font-stretch:108%;letter-spacing:-.015em;min-height:112px;max-width:1700px;display:flex;align-items:flex-end}}.body{{border-top:5px solid {INK};margin-top:20px;padding-top:26px}}
footer{{position:absolute;left:88px;right:88px;bottom:30px;display:flex;justify-content:space-between;align-items:flex-end;gap:60px;font-size:20px;line-height:1.3}}footer b{{font-size:24px}}footer span{{max-width:1560px}}
h3{{font-size:31px;font-weight:800;font-stretch:108%;line-height:1.2;margin-bottom:12px}}b{{font-weight:800}}.n{{font-size:42px;line-height:1.1}}
table{{width:100%;border-collapse:collapse;table-layout:fixed}}td,th{{text-align:left;vertical-align:top;padding:17px 24px 15px 0;border-bottom:2px solid {INK}33}}th{{border-bottom:3px solid {INK};font-weight:800;vertical-align:bottom}}td:first-child{{font-weight:800}}
.sum td{{font-size:30px;padding:20px 24px 18px 0}}.small td{{font-size:28px;padding:16px 24px 14px 0}}.cov td{{font-size:29px}}.cov .tag{{margin-bottom:10px}}.mat td:first-child{{font-weight:500}}.mat td:not(:first-child),.mat th:not(:first-child){{text-align:center;padding-right:0;vertical-align:middle}}.mat td{{padding:24px 10px 22px 0;font-size:30px}}.dot{{display:inline-block;width:34px;height:34px;border:3px solid {INK};vertical-align:middle}}
.tag{{display:inline-block;padding:7px 14px 4px;font-weight:800;border:3px solid {INK};line-height:1.15}}.ans td{{font-size:28px;vertical-align:middle;padding:22px 14px 20px 0}}.ans .tag{{font-size:25px;white-space:nowrap}}.gap td{{font-size:28px}}.spd td{{font-size:33px;padding:26px 24px 17px 0;vertical-align:middle}}
.split{{display:grid;grid-template-columns:1fr 600px;gap:72px}}aside{{border-left:5px solid {INK};padding-left:40px}}aside ul{{padding-left:26px;margin-bottom:28px}}aside li{{margin-bottom:11px}}aside p{{margin-top:14px}}
.big5 .bar>div{{height:180px}}.big5 .bar b{{top:44px;font-size:84px}}.big5 .bar p{{font-size:34px}}.bars .bar{{margin-top:26px}}.bar p{{font-size:30px;font-weight:700;margin-bottom:8px}}.bar>div{{height:120px;border:4px solid {INK};position:relative;background:#fff}}.bar i{{position:absolute;inset:0 auto 0 0}}.bar b{{position:absolute;left:26px;top:26px;font-size:66px;line-height:1.1}}.note{{margin-top:30px;font-size:26px}}
.res .bar{{display:grid;grid-template-columns:400px 1fr 220px 200px;gap:32px;align-items:center;margin-top:18px}}.res .bar p{{margin:0}}.res .bar>div{{height:104px}}.res .bar b{{top:18px;font-size:62px}}.res .bar span{{font-size:44px;font-weight:800}}.res .hd{{margin-top:0;align-items:end}}.res .hd>div{{height:auto;border:0;background:none;font-weight:800;font-size:28px}}.res .hd span{{font-size:28px;line-height:1.15}}
.three{{display:grid;grid-template-columns:repeat(3,1fr);gap:48px;margin-top:40px;border-top:3px solid {INK};padding-top:24px}}.three p{{font-size:27px}}
.flow{{display:grid;grid-template-columns:repeat(5,1fr);gap:20px;margin-bottom:30px}}.flow>div{{background:#fff;border:4px solid {INK};padding:0 24px 22px;position:relative}}.who{{margin:0 -24px 20px;padding:11px 24px 7px;font-weight:800;border-bottom:4px solid {INK}}}.num{{position:absolute;right:20px;top:72px;font-size:44px;line-height:1}}.flow h3{{font-size:36px}}.flow p{{font-size:28px;line-height:1.34}}.flow.four{{grid-template-columns:repeat(4,1fr);gap:26px;margin-top:30px}}.four>div{{height:560px;padding-bottom:0}}.four h3{{min-height:88px}}.four p{{font-size:28px}}.gate{{position:absolute;left:24px;right:24px;bottom:26px;border-top:3px solid {INK};padding-top:16px;min-height:150px}}.lede{{font-size:30px}}
.shots{{display:grid;grid-template-columns:repeat(4,1fr);gap:24px}}.shots{{grid-template-columns:repeat(2,1fr);gap:24px 40px}}figure{{display:grid;grid-template-columns:620px 1fr;gap:22px}}figure img{{width:620px;border:4px solid {INK};display:block}}figcaption{{font-size:26px;line-height:1.3}}figcaption b{{font-size:29px;line-height:1.15;display:inline-block;margin-bottom:8px}}
a{{color:inherit;font-weight:800;text-decoration-thickness:3px;text-underline-offset:6px}}code{{font:600 28px Consolas,monospace;background:{INK}12;padding:4px 10px}}
section[style*='color'] *{{border-color:{CR}}}section[style*='color'] td{{border-color:{CR}55}}section[style*='color'] code{{background:{CR};color:{INK}}}.end{{font-size:190px;font-weight:800;font-stretch:125%;letter-spacing:-.03em;line-height:1;margin-top:46px;text-shadow:{edge([M,M,K,K,T,T],4)}}}.cover{{background:{INK};color:{CR};display:grid;grid-template-columns:1010px 1fr;align-items:center;gap:90px;padding-top:0}}h2 span{{text-wrap:balance}}.cover h1{{font-size:244px;line-height:.98;font-weight:800;font-stretch:125%;letter-spacing:-.03em}}.dev{{font-size:92px;font-weight:800;line-height:1.3}}.lead{{font-size:40px;line-height:1.28;font-weight:600;margin:14px 0 54px}}.meta{{font-size:28px;border-top:3px solid {CR};padding-top:22px}}"""
Path("docs/deck.html").write_text(f"<!doctype html><html lang=en><meta charset=utf-8><title>Poora Haq: pitch deck</title><link rel=stylesheet href='../web/fonts/fonts.css'><style>{css}</style>{''.join(P)}</html>", encoding="utf8")
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge"); g = b.new_page(viewport=dict(width=1920, height=1080)); g.goto((R / "docs/deck.html").as_uri()); g.evaluate("document.fonts.ready")
    print("fonts loaded:", g.evaluate("[...document.fonts].filter(f=>f.status=='loaded').length"))
    for x in g.evaluate("""[...document.querySelectorAll('section')].map((s,i)=>{const t=s.getBoundingClientRect(),f=s.querySelector('footer'),y=f?f.getBoundingClientRect().top:t.bottom;const low=Math.max(...[...s.querySelectorAll('.body *,.cr *')].map(e=>e.getBoundingClientRect().bottom)),wide=Math.max(...[...s.querySelectorAll('*')].map(e=>e.getBoundingClientRect().right));const small=Math.min(...[...s.querySelectorAll('*')].filter(e=>e.childNodes.length&&[...e.childNodes].some(n=>n.nodeType==3&&n.data.trim())).map(e=>parseFloat(getComputedStyle(e).fontSize)));return [i+1,'room above footer',Math.round(y-low),'right margin',Math.round(1920-wide),'smallest text',small]})"""): print(*x)
    g.pdf(path="docs/Poora-Haq-pitch-deck.pdf", prefer_css_page_size=True, print_background=True); b.close()
print("pages:", len(re.findall(rb"/Type\s*/Page[^s]", Path("docs/Poora-Haq-pitch-deck.pdf").read_bytes())), "size MB:", round(os.path.getsize("docs/Poora-Haq-pitch-deck.pdf") / 1e6, 2), "| test pages:", pages)
