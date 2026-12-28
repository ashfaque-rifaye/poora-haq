// The scheme rules, same as poora_haq/rules.py. tests/rules_match.py checks that both always agree. Dates are 'YYYY-MM-DD' or null.
export const PAY = 'PAY', NO = 'NO', PAPER = 'PAPER', PERSON = 'PERSON', SCHEMES = ['PMJJBY', 'PMSBY', 'RuPay'];
const LIFE = [436, 342, 228, 114], CARD = /\b(ATM|POS|AEPS|MICRO ?ATM|ECOM|E-COM|BANK MITRA|BC)\b/i, UNDO = /REVERS|FAILED|DECLIN|RETURN|REFUND/i;
const n = d => Date.UTC(+d.slice(0, 4), d.slice(5, 7) - 1, +d.slice(8, 10)) / 864e5;
export const days = (a, b) => n(b) - n(a), plus = (d, k) => new Date((n(d) + k) * 864e5).toISOString().slice(0, 10), dmy = d => d ? d.split('-').reverse().join('/') : '';

function ratio(a, b) { // the same measure as Python's difflib
  const go = (al, ah, bl, bh) => { let bi = al, bj = bl, k = 0, j2 = {}; for (let i = al; i < ah; i++) { const w = {}; for (let j = bl; j < bh; j++) if (a[i] === b[j]) { const l = w[j] = (j2[j - 1] || 0) + 1; if (l > k) { bi = i - l + 1; bj = j - l + 1; k = l; } } j2 = w; } return k ? k + go(al, bi, bl, bj) + go(bi + k, ah, bj + k, bh) : 0; };
  return a.length + b.length ? 2 * go(0, a.length, 0, b.length) / (a.length + b.length) : 1;
}
export function sameName(a, b) { // true, false, or null when unsure
  if (!a || !b) return null; const [A, B] = [a, b].map(x => x.toLowerCase().match(/[a-z]+/g) || []); if (A.join(' ') === B.join(' ')) return true; if (!A.length || !B.length) return null;
  const hit = (x, y) => x === y || (Math.min(x.length, y.length) <= 2 && x[0] === y[0]) || ratio(x, y) >= .84;
  if (hit(A[0], B[0]) && hit(A.at(-1), B.at(-1)) && Math.min(A[0].length, B[0].length) > 2) return true;
  return ratio(A.join(' '), B.join(' ')) < .72 ? false : null;
}
export const coverYear = d => { const y = +d.slice(0, 4) - (+d.slice(5, 7) >= 6 ? 0 : 1); return [`${y}-06-01`, `${y + 1}-05-31`]; };
const near = (dob, on) => Math.round(days(dob, on) / 365.25), done = (dob, on) => on.slice(0, 4) - dob.slice(0, 4) - (on.slice(5) < dob.slice(5) ? 1 : 0);

const named = (word, text) => text.toUpperCase().replace(/PMJ+BY/g, 'PMJJBY').includes(word);   // Patram can drop or repeat a J
function premium(rows, word, amounts, day) {
  const [start, end] = coverYear(day), top = Math.max(...amounts);
  const debits = (s, e) => rows.flatMap((r, i) => {
    if (!named(word, r.text) || !r.out || UNDO.test(r.text) || !amounts.includes(r.out)) return [];
    // A full-price debit in the last week of May renews the NEXT year; a Rs 114 debit in May joins the current one.
    const june = r.date.slice(0, 4) + '-06-01', d = r.date.slice(5, 7) === '05' && +r.date.slice(8) >= 25 && r.out === top && june > r.date ? june : r.date; if (d < s || d > e) return [];
    return [[r, rows.slice(i + 1).find(q => named(word, q.text) && UNDO.test(q.text) && q.in === r.out && days(r.date, q.date) <= 15) || null]];
  });
  const now = debits(start, end).filter(x => x[0].date <= day), live = now.filter(x => !x[1]);
  return [live[0]?.[0] || null, debits(`${start.slice(0, 4) - 1}-06-01`, plus(start, -1)).some(x => !x[1]), now.find(x => x[1])?.[1] || null];
}

export function decide(f) {
  const have = new Set(f.kinds), rows = f.rows || [], out = Object.fromEntries(SCHEMES.map(s => [s, { status: null, amount: 0, why: [], need: [], due: null, proof: [] }])), { PMJJBY: J, PMSBY: S, RuPay: R } = out, all = Object.values(out);
  const everyone = (status, why, need) => all.forEach(o => { if (o.status === null) { o.status = status; o.why.push(why); if (need) o.need.push(need); } });
  const set = (o, status, amount) => { o.status = status; if (amount !== undefined) o.amount = amount; };

  // 1. Papers every scheme needs, and doubts that block every scheme.
  if (!have.has('death')) everyone(PAPER, 'There is no death certificate in the bundle.', 'Death certificate from the registrar');
  if (!have.has('front') || !have.has('passbook')) everyone(PAPER, 'The passbook details or entries are missing.', 'Passbook first page and entries');
  const ref = f.holder || f.claim_name;
  for (const [label, x] of [['claim form', f.claim_name], ['passbook', f.holder], ['death certificate', f.death_name], ['police report', f.fir_name], ['post-mortem or hospital record', f.med_name]]) if (x && ref && sameName(ref, x) !== true) everyone(PERSON, `The ${label} is in the name of ${x}, but the passbook says ${ref}.`);
  if (have.has('death') && !f.death_name) everyone(PERSON, 'The name on the death certificate could not be read.');
  const dod = f.death_date || null; if (have.has('death') && !dod) everyone(PERSON, 'The date of death on the certificate could not be read with confidence.');
  for (const [label, x] of [['post-mortem or hospital record', f.med_date], ['claim form', f.claim_death_date]]) if (x && dod && x !== dod) everyone(PERSON, `The death certificate says ${dmy(dod)} but the ${label} says ${dmy(x)}.`);
  if (have.has('passbook') && f.rows_state === 'unreadable') everyone(PERSON, 'The passbook entries could not be read. Ask for a clearer copy or a printed statement.');
  if (f.nominee && f.claimant && sameName(f.nominee, f.claimant) === false) everyone(PAPER, `The claimant is ${f.claimant}, but the passbook nominee is ${f.nominee}.`, 'Claim by the nominee, or a legal heir or succession certificate');
  if (all.every(o => o.status)) return out;

  // 2. How the person died.
  const text = [f.manner, f.cause, f.fir_facts].map(x => x || '').join(' ').toLowerCase(), suicide = /suicid|self.?inflict/.test(text), alcohol = /alcohol|intoxicat|liquor/.test(text), papers = ['fir', 'pm', 'hospital'].some(k => have.has(k));
  const accident = papers && !suicide && /accident|collision|struck|hit |snake|fall|drown|electrocut|burn|truck|vehicle/.test(text), acc = f.fir_date || dod, partial = f.rows_state === 'partial';
  const first = rows.reduce((m, r) => !m || r.date < m ? r.date : m, null), start = coverYear(dod)[0], seenAll = first !== null && first <= plus(start, -7);
  const yearly = (o, word, amounts) => {
    const [row, renewal, back] = premium(rows, word, amounts, dod);
    if (row) { o.why.push(`Premium of Rs ${row.out.toFixed(0)} was debited on ${dmy(row.date)}.`); o.proof.push(row); return [row, renewal]; }
    if (back) { set(o, NO); o.why.push(`The premium was debited but returned on ${dmy(back.date)}, so there was no cover.`); o.proof.push(back); }
    else if (partial) { set(o, PERSON); o.why.push('No premium was found, but some passbook lines could not be checked.'); }
    else if (!seenAll) { set(o, PAPER); o.why.push('The passbook pages do not go back far enough to show the premium.'); o.need.push(`Bank statement from 1 May ${start.slice(0, 4)}`); }
    else { set(o, NO); o.why.push(`No premium was paid for the cover year starting 1 June ${start.slice(0, 4)}.`); }
    return [null, false];
  };

  // 3. PMJJBY: any cause, up to age 55, 30-day wait for new joiners unless it was an accident.
  const dob = f.dob || null;
  if (dob && near(dob, dod) >= 55) { set(J, NO); J.why.push(`Life cover ends at 55; age at death was about ${near(dob, dod)}.`); }
  else {
    const [row, renewal] = yearly(J, 'PMJJBY', LIFE);
    if (row) {
      set(J, PAY, 2); const wait = days(row.date, dod);
      if (wait < 30 && !renewal && !accident) {
        if (row.out === 436 && !seenAll) { set(J, PERSON); J.why.push('It is not clear whether this was a renewal or a new joining.'); }
        else { set(J, NO, 0); J.why.push(`Death from illness came ${wait} days after joining, inside the 30-day waiting period.`); }
      } else if (!dob) { set(J, PERSON); J.why.push('The date of birth could not be read, so the age limit is unchecked.'); }
      else J.why.push('Life cover pays for death from any cause.');
    }
  }

  // 4. The two accident covers.
  const proof = [['fir', 'Police report (FIR or panchnama)'], ['pm', 'Post-mortem report']].filter(([k]) => !have.has(k)).map(x => x[1]);
  if (!accident) {
    const why = suicide ? 'The papers point to suicide, which accident cover excludes.' : 'Nothing in the papers shows an accident; this cover is for accidents only.';
    for (const o of [S, R]) { set(o, NO); o.why.push(why); } return finish(out, acc);
  }
  if (dob && !(done(dob, dod) >= 18 && done(dob, dod) <= 70)) { set(S, NO); S.why.push(`Accident cover is for ages 18 to 70; age was ${done(dob, dod)}.`); }
  else {
    const [row] = yearly(S, 'PMSBY', [20]);
    if (row) {
      set(S, PAY, 2);
      if (alcohol) { set(S, PERSON); S.why.push('The post-mortem mentions alcohol. The insurer may question this.'); }
      else if (proof.length && !have.has('hospital')) { set(S, PAPER); S.need.push(...proof); }
      else if (!dob) { set(S, PERSON); S.why.push('The date of birth could not be read, so the age limit is unchecked.'); }
    }
  }
  R.amount = (f.opened || '2019-01-01') > '2018-08-28' ? 2 : 1;
  if (f.pmjdy === null || f.pmjdy === undefined) { set(R, PERSON); R.why.push('The account type could not be read.'); }
  else if (!f.pmjdy) { set(R, NO, 0); R.why.push('This is not a Jan Dhan account with a RuPay card.'); }
  else {
    const lo = plus(acc, -90), close = rows.map((r, i) => [i, r]).filter(([, r]) => lo <= r.date && r.date <= acc && r.out), failed = (i, r) => rows.slice(i + 1).some(q => UNDO.test(q.text) && q.in === r.out && days(r.date, q.date) <= 5);
    const good = close.filter(([i, r]) => CARD.test(r.text) && !UNDO.test(r.text) && !failed(i, r)).map(x => x[1]);
    if (good.length) { set(R, PAY); R.why.push(`Card used on ${dmy(good.at(-1).date)}, ${days(good.at(-1).date, acc)} days before the accident.`); R.proof.push(good.at(-1)); }
    else if (close.some(([, r]) => r.text.toUpperCase().includes('UPI'))) { set(R, PERSON); R.why.push('Only UPI payments fall in the 90 days before the accident. Ask the bank if any card use counts.'); }
    else if (partial) { set(R, PERSON); R.why.push('No card use was found, but some passbook lines could not be checked.'); }
    else if (first === null || first > lo) { set(R, PAPER); R.need.push(`Bank statement from ${dmy(lo)}`); }
    else { set(R, NO, 0); R.why.push(`No successful card use between ${dmy(lo)} and ${dmy(acc)}.`); }
    if (R.status === PAY || R.status === PAPER) {
      if (alcohol) { set(R, PERSON); R.why.push('The post-mortem mentions alcohol, which this policy can exclude.'); }
      else if (f.claim_date && days(acc, f.claim_date) > 90) { set(R, PERSON); R.why.push(`The 90-day limit for reporting ended on ${dmy(plus(acc, 90))}. The insurer accepts late claims only in special cases.`); }
      else if (proof.length) { set(R, PAPER); R.need.push(...proof); }
      else if (!f.opened) { set(R, PERSON); R.why.push('The account opening date decides between Rs 1 lakh and Rs 2 lakh, and it could not be read.'); }
    }
  }
  return finish(out, acc);
}
function finish(out, acc) { if ([PAY, PAPER].includes(out.RuPay.status) && acc) out.RuPay.due = plus(acc, 90); for (const o of Object.values(out)) if (o.status === NO) o.amount = 0; return out; }

/** A passbook checks itself: old balance + deposit - withdrawal must equal the new balance, and dates never go back. Returns the lines that fail. */
export function audit(rows) { return rows.flatMap((r, i) => { const p = rows[i - 1]; if (p && p.bal != null && r.bal != null && Math.abs(p.bal + (r.in || 0) - (r.out || 0) - r.bal) >= .01) return [i]; return p?.date && r.date && r.date < p.date ? [i] : []; }); }
