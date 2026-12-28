// A paper the family does not have: who holds the digital copy, how to get it, and how it joins the rest.
import { esc, dmy, KIND, SCHEMES, rs, sameName } from './core.js';
// Places the central portal says it covers, read from dc.crsorgi.gov.in on 28 Dec 2026.
export const CRS = ['Andaman & Nicobar Islands', 'Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar', 'Chandigarh', 'Chhattisgarh', 'Dadra and Nagar Haveli and Daman and Diu', 'Goa', 'Gujarat', 'Haryana', 'Himachal Pradesh', 'Jammu and Kashmir', 'Jharkhand', 'Ladakh', 'Lakshadweep', 'Madhya Pradesh', 'Maharashtra', 'Manipur', 'Meghalaya', 'Mizoram', 'Nagaland', 'Puducherry', 'Sikkim', 'Tripura', 'Uttar Pradesh', 'Uttarakhand', 'West Bengal'];
export const PART = { Delhi: 'Only the Delhi Cantonment area is on this site.', Telangana: 'Only Greater Hyderabad (GHMC) is on this site.' }, OWN = ['Karnataka', 'Kerala', 'Odisha', 'Punjab', 'Rajasthan', 'Tamil Nadu'];
const LOCKER = ['DigiLocker', 'https://www.digilocker.gov.in/'];
export const SOURCE = {
  death: { get: 'Get the death certificate', holder: 'Registrar of births and deaths', site: ['Open the Civil Registration System', 'https://dc.crsorgi.gov.in/crs/'], also: [LOCKER], state: 1, how: 'The family signs in as themselves and downloads the certificate.', ready: ['death_name|claim_name|holder', 'death_date|claim_death_date|med_date', '+Place of death', '+Registration number, from the receipt'], alt: 'Ask the registrar where the death was recorded: the municipal office, the panchayat or the hospital.', extra: 'If the person had named a nominee in DigiLocker, that nominee can see their saved papers from their own account.' },
  fir: { get: 'Get the police report', holder: 'State police', site: ['Open Digital Police', 'https://digitalpolice.gov.in/'], how: 'Choose the state to reach its own police site, then look for “View FIR” or “FIR copy”.', ready: ['holder|claim_name|death_name', 'fir_date|death_date', '+District and police station', '+FIR number, if the family has it'], alt: 'Ask the police station. The person who reported the accident gets a copy free.', extra: 'Police must post most FIRs online within 24 hours (Supreme Court, 2016). Sensitive cases are left out, and some stations are slow.' },
  pm: { get: 'Get the post-mortem report', holder: 'Hospital that did the examination', how: 'There is no public website for this across India. The hospital or the police station can give a copy, on paper or as a file.', ready: ['holder|claim_name|death_name', 'death_date|fir_date', '+Post-mortem number, if known', '+FIR number and police station'], alt: 'Ask the officer handling the case. The police receive this report from the hospital.' },
  hospital: { get: 'Get the hospital record', holder: 'Hospital records office', how: 'Ask the hospital’s records office for the death summary. Many can send it as a file.', ready: ['holder|claim_name|death_name', 'death_date|claim_death_date', '+Admission number, from any bill or slip'], alt: 'If the hospital refuses, ask in writing and keep the stamped copy of the request.' },
  passbook: { get: 'Print the statement here', holder: 'This bank', how: 'The bank already has this. Print the statement from the branch system, or save it as a PDF.', ready: ['holder|claim_name', '+Account number'], alt: 'If the account is at another branch, ask that branch to send the statement.', extra: 'Never sign in to the net banking of the person who died.' },
  front: { get: 'Print the account details here', holder: 'This bank', how: 'The bank already has this. Print the account page: holder, date of birth, account type, opening date and nominee.', ready: ['holder|claim_name', '+Account number'], alt: 'If the account is at another branch, ask that branch.' },
  claim: { get: 'Get a blank claim form', holder: 'Jan Suraksha portal', site: ['Life cover forms (PMJJBY)', 'https://jansuraksha.gov.in/Forms-PMJJBY.aspx'], also: [['Accident cover forms (PMSBY)', 'https://jansuraksha.gov.in/Forms-PMSBY.aspx']], how: 'Print the form, fill it in with the family, and have the claimant sign it. The RuPay card form comes from the bank.', ready: ['holder|death_name', 'nominee'], alt: 'The branch can print the same forms.' },
  heir: { get: 'Claim in the right name', holder: 'The nominee, or a court or tehsil office', how: 'The passbook names a different nominee. The simplest way is for that nominee to sign the claim form.', ready: ['nominee', 'claimant'], alt: 'If the nominee has died or cannot claim, the family needs a legal heir certificate from the tehsil or district office, or a succession certificate from a civil court.', none: 1 } };
const LABEL = { death_name: 'Name', holder: 'Name', claim_name: 'Name', death_date: 'Date of death', claim_death_date: 'Date of death', med_date: 'Date of death', fir_date: 'Date of the accident', nominee: 'Nominee in the passbook', claimant: 'Who is claiming now' };

/** Which paper a line under "Bring" is about. */
export const kindOf = need => /^Death cert/.test(need) ? 'death' : /^Police/.test(need) ? 'fir' : /^Post-mortem/.test(need) ? 'pm' : /^Bank statement/.test(need) ? 'passbook' : /^Claim by/.test(need) ? 'heir' : /^Passbook/.test(need) ? 'front' : null;
/** Every paper that would move this family forward, with the money behind it: missing, unreadable, or in the wrong name. */
export function gapsIn(c, r) {
  if (!r) return []; const out = new Map(), f = r.f, k = f.kinds, add = (kind, s, why, from) => { const g = out.get(kind) || out.set(kind, { kind, for: new Set, why, from }).get(kind); s.forEach(x => g.for.add(x)); g.from ||= from; };
  for (const s of SCHEMES) for (const n of r.o[s].need) { let x = kindOf(n); if (!x) continue; if (x === 'front' && k.includes('front')) x = 'passbook'; add(x, [s], 'missing', n.match(/from (.+)$/)?.[1]); if (x === 'front' && !k.includes('passbook')) add('passbook', [s], 'missing'); }
  const open = SCHEMES.filter(s => r.o[s].status === 'PERSON'), ref = f.holder || f.claim_name; if (open.length) {
    if (k.includes('death') && !f.death_date) add('death', open, 'unclear'); else if (f.death_name && ref && sameName(ref, f.death_name) !== true) add('death', open, 'name');
    if (k.includes('passbook') && f.rows_state === 'unreadable') add('passbook', open, 'unclear'); }
  return [...out.values()].map(g => ({ ...g, for: [...g.for], money: [...g.for].reduce((a, s) => a + (r.o[s].amount || 0), 0) }));
}
const WHY = { missing: 'is missing', unclear: 'cannot be read', name: 'is in another name' };
export const gapLine = g => g.kind === 'heir' ? 'The claim is not in the nominee’s name' : `${KIND[g.kind].name} ${g.kind === 'passbook' && g.from ? `from ${g.from} ` : ''}${g.kind === 'passbook' ? WHY[g.why].replace('is ', 'are ') : WHY[g.why]}`;
export const gapHTML = (c, g) => `<li><a href="#/family/${c.id}/get/${g.kind}"><b>${esc(gapLine(g))}</b><span>${g.kind === 'heir' ? 'See what to do' : ['passbook', 'front'].includes(g.kind) ? 'Print it from the bank' : 'Get a digital copy'}</span></a></li>`;

/** What to have ready, filled in from the facts already known. */
export function ready(kind, f) { return SOURCE[kind].ready.map(x => { if (x[0] === '+') return [x.slice(1), null]; const k = x.split('|'), hit = k.find(y => f?.[y]); return [LABEL[hit || k[0]], hit ? /_date$/.test(hit) ? dmy(f[hit]) : f[hit] : null]; }); }

/** Joins what was read from newly added pages to the facts already there. Corrections to other papers stay. */
export function absorb(c, f, pages) {
  pages.forEach((p, i) => { const k = f.kinds[i]; if (KIND[k] && k !== 'other') p.kind = k; p.fresh = false; });
  for (const p of pages) { const k = p.kind; if (k === 'passbook') continue; for (const q of c.pages) if (q !== p && q.kind === k && !pages.includes(q)) q.old = true; for (const [x] of KIND[k]?.f || []) if (f[x] !== null && f[x] !== undefined) { c.facts[x] = f[x]; if (c.read) c.read[x] = f[x]; } }
  const pb = pages.find(p => p.kind === 'passbook'); if (pb && f.rows) { const lost = c.facts.rows_state === 'unreadable', key = r => [r.date, r.text, +r.out || 0, +r.in || 0, r.bal].join('|'); if (lost) c.pages.forEach(q => { if (q.kind === 'passbook' && !pages.includes(q)) q.old = true; });
    const rows = lost ? [] : c.facts.rows, seen = new Set(rows.map(key)), all = [...rows, ...f.rows.filter(r => !seen.has(key(r))).map(r => ({ ...r, page: pb.name }))].sort((a, b) => (a.date || '') < (b.date || '') ? -1 : (a.date || '') > (b.date || '') ? 1 : 0);
    c.facts.rows = all; c.facts.rows_state = lost || c.facts.rows_state === 'ok' ? f.rows_state : c.facts.rows_state; if (c.read) { c.read.rows = structuredClone(all); c.read.rows_state = c.facts.rows_state; } }
  const gone = c.pages.filter(p => p.old).map(p => p.name); c.notes = [...c.notes.filter(n => !gone.some(g => n.startsWith(g + ':'))), ...(f.notes || []).map(n => n.replace(/^page_(\d+)\.jpg/, (m, i) => pages[i - 1]?.name || m))]; return c;
}
/** The page that shows a passbook line. */
export const pageOf = (c, row) => { const i = row?.page ? c.pages.findIndex(p => p.name === row.page) : -1; return i >= 0 ? i : c.pages.findIndex(p => p.kind === 'passbook' && !p.old); };
export const money = g => g.money ? `${rs(g.money)} is waiting for ${g.kind === 'heir' ? 'this' : 'this paper'}.` : '';
