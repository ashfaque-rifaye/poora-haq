// Shared pieces: storage in this browser, a family's record, money, and the stacked lettering.
import { decide, SCHEMES, days, plus, dmy, sameName } from './rules.js';
export const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const esc = t => String(t ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
export const rs = lakh => '₹' + Math.round(lakh * 1e5).toLocaleString('en-IN'), rupee = t => esc(t).replace(/\bRs (?=\d)/g, '₹');
export const today = () => { const d = new Date(); return new Date(d - d.getTimezoneOffset() * 6e4).toISOString().slice(0, 10); };
export const plural = (n, a, b = a + 's') => `${n} ${n === 1 ? a : b}`;
export const say = t => { const e = $('#say'); e.textContent = t; e.classList.add('on'); say.at = Date.now(); clearTimeout(say.t); say.t = setTimeout(() => e.classList.remove('on'), 4200); };

export const COVER = { PMJJBY: { name: 'Life cover', long: 'PMJJBY', hi: 'जीवन बीमा', c: 'gold' }, PMSBY: { name: 'Accident cover', long: 'PMSBY', hi: 'दुर्घटना बीमा', c: 'rani' }, RuPay: { name: 'RuPay card cover', long: 'Jan Dhan card', hi: 'रुपे कार्ड दुर्घटना बीमा', c: 'mor' } };
export const STATUS = { PAY: 'Looks payable', PAPER: 'Bring a paper', PERSON: 'Needs a person', NO: 'Not covered' };
export const KIND = {
  claim: { name: 'Claim form', hi: 'दावा फ़ॉर्म', use: 'What the family asked for', f: [['claim_name', 'Name of the person who died'], ['claimant', 'Who is claiming'], ['claim_date', 'Date of claim', 'date'], ['claim_death_date', 'Date of death on this form', 'date']] },
  death: { name: 'Death certificate', hi: 'मृत्यु प्रमाण पत्र', use: 'All three covers need it', f: [['death_name', 'Name'], ['death_date', 'Date of death', 'date']] },
  front: { name: 'Passbook cover page', hi: 'पासबुक का पहला पन्ना', use: 'Age, account type, nominee', f: [['holder', 'Account holder'], ['dob', 'Date of birth', 'date'], ['opened', 'Account opened on', 'date'], ['nominee', 'Nominee'], ['pmjdy', 'Jan Dhan account with a RuPay card', 'yes']] },
  passbook: { name: 'Passbook entries', hi: 'पासबुक की एंट्री', use: 'Shows premiums and card use', f: [] },
  fir: { name: 'Police report', hi: 'पुलिस रिपोर्ट', use: 'After an accident', f: [['fir_name', 'Name of the victim'], ['fir_date', 'Date of the accident', 'date'], ['fir_facts', 'What happened', 'long']] },
  pm: { name: 'Post-mortem report', hi: 'पोस्टमार्टम रिपोर्ट', use: 'After an accident', f: [['med_name', 'Name'], ['med_date', 'Date of death', 'date'], ['cause', 'Cause of death'], ['manner', 'Manner of death', 'manner']] },
  hospital: { name: 'Hospital record', hi: 'अस्पताल का रिकॉर्ड', use: 'For a snake bite or a fall', f: [['med_name', 'Name'], ['med_date', 'Date of death', 'date'], ['cause', 'Cause of death']] },
  other: { name: 'Not one of the papers', hi: 'कोई और काग़ज़', use: '', f: [] } };
const OWNER = {}; for (const [k, v] of Object.entries(KIND)) for (const [f] of v.f) (OWNER[f] ||= []).push(k); OWNER.manner = ['pm', 'hospital'];

// Storage: everything stays in this browser.
let db, mem = new Map(); const open = () => db ||= new Promise((ok, no) => { const r = indexedDB.open('poora-haq', 1); r.onupgradeneeded = () => r.result.createObjectStore('families', { keyPath: 'id' }); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); });
const run = (mode, fn) => open().then(d => new Promise((ok, no) => { const t = d.transaction('families', mode), q = fn(t.objectStore('families')); t.oncomplete = () => ok(q?.result); t.onerror = t.onabort = () => no(t.error); }));
const safe = (p, alt) => p.catch(e => { if (!safe.told) { safe.told = 1; console.warn(e); say('This browser will not save families. They will be gone when you close the page.'); } return alt(); });
export const store = {
  all: () => safe(run('readonly', s => s.getAll()), () => [...mem.values()]), get: id => safe(run('readonly', s => s.get(id)), () => mem.get(id)),
  put: c => { c.changed = Date.now(); mem.set(c.id, c); return safe(run('readwrite', s => s.put(c)), () => 0); }, del: id => { mem.delete(id); return safe(run('readwrite', s => s.delete(id)), () => 0); } };
const urls = new WeakMap(); export const pic = p => p.url || (urls.has(p.blob) || urls.set(p.blob, URL.createObjectURL(p.blob)), urls.get(p.blob));

export const fresh = () => ({ id: Date.now().toString(36) + Math.random().toString(36).slice(2, 6), made: Date.now(), asked: [], pages: [], have: [], facts: null, read: null, by: null, notes: [] });
/** A practice family, before its papers are read. */
export const sample = x => ({ ...fresh(), id: x.id, practice: true, asked: x.asked, title: 'Practice family ' + +x.id.slice(1), pages: Array.from({ length: x.pages }, (_, i) => ({ url: `samples/${x.id}/page_${i + 1}.jpg`, name: `page_${i + 1}.jpg`, kind: null, check: null })) });
/** Puts what the reader found into the family's record. */
export function settle(c, f, by) { c.pages.forEach((p, i) => { p.kind = KIND[f.kinds[i]] ? f.kinds[i] : 'other'; p.old = p.fresh = false; }); c.have = []; const clean = { ...blank(), claim_date: null }; for (const k of Object.keys(clean)) if (f[k] !== undefined) clean[k] = f[k]; c.facts = clean; c.read = structuredClone(clean); c.by = by; c.notes = f.notes || []; return c; }
export const blank = () => ({ ...Object.fromEntries(Object.keys(OWNER).map(k => [k, null])), claim_date: today(), rows: [], rows_state: 'ok' });
export const kinds = c => [...new Set([...c.pages.map(p => p.old ? null : p.kind), ...c.have].filter(k => k && k !== 'other'))];
/** The facts the rules may use: only those whose paper is really in the bundle. */
export function usable(c) { const k = kinds(c), f = { ...c.facts, kinds: k }; for (const [x, own] of Object.entries(OWNER)) if (!own.some(o => k.includes(o))) f[x] = null; f.rows = k.includes('passbook') ? (f.rows || []).filter(r => r.date).map(r => ({ ...r, text: r.text || '', out: +r.out || 0, in: +r.in || 0 })).sort((a, b) => a.date < b.date ? -1 : a.date > b.date ? 1 : 0) : []; return f; }
export function result(c) {
  if (!c.facts) return null; const f = usable(c), o = decide(f), of = s => SCHEMES.filter(k => o[k].status === s), add = l => l.reduce((a, k) => a + o[k].amount, 0), as = c.practice ? f.claim_date || today() : today();
  const pay = of('PAY'), wait = [...of('PAPER'), ...of('PERSON')], due = o.RuPay.due;
  return { o, f, pay, wait, found: add(pay), held: add(wait), stuck: wait.length > 0 && !add(pay) && !add(wait), // stuck: the papers cannot settle anything until a person looks
     extra: c.asked.length ? add(pay.filter(k => !c.asked.includes(k))) : 0, due, as, left: due ? days(as, due) : null };
}
/** Where the family stands against the 90 days, in words. A claim form dated inside the limit counts as reported in time. */
export const clock = r => r.left >= 0 ? `${plural(r.left, 'day')} left to report the accident` : r.f.claim_date && r.f.claim_date <= r.due ? `Claim form dated ${dmy(r.f.claim_date)}, inside the 90 days` : 'The 90 days are over';
export const nameOf = c => c.facts?.holder || c.facts?.claim_name || c.facts?.death_name || c.title || 'Unnamed family';
/** Facts the clerk still has to look at. */
export const gaps = c => c.facts ? kinds(c).flatMap(k => KIND[k].f.filter(([x, , t]) => (c.facts[x] === null || c.facts[x] === undefined || c.facts[x] === '') && t !== 'long' && x !== 'cause' && x !== 'manner' && x !== 'claim_death_date').map(([x]) => x)) : [];

// Lettering with one group of outlines for every cover found.
let pen; const width = t => { pen ||= document.createElement('canvas').getContext('2d'); pen.font = '800 100px Anek, "Nirmala UI", sans-serif'; if ('fontStretch' in pen) pen.fontStretch = 'expanded'; return pen.measureText(t).width; };
export const layers = (list, each = 4) => list.flatMap(s => Array(each).fill(`var(--${COVER[s]?.c || s})`));
export function echo(t, cols, { k = 2.7, lw = 1.7, cls = '' } = {}) {
  const w = width(t) + 4, n = cols.length, W = w + n * k + 3, H = 92 + n * k * .84, at = `x="1" y="75"`;
  return `<svg class="echo ${cls}" viewBox="0 0 ${W.toFixed(1)} ${H.toFixed(1)}" style="--r:${(W / H).toFixed(4)}" role="img" aria-label="${esc(t)}">${cols.map((c, i) => [c, i + 1]).reverse().map(([c, i]) => `<text ${at} class="e" style="--x:${(i * k).toFixed(2)}px;--y:${(i * k * .84).toFixed(2)}px;--i:${i};stroke:${c};stroke-width:${lw * 2}">${esc(t)}</text>`).join('')}<text ${at} class="f">${esc(t)}</text></svg>`;
}
/** Ninety ticks, one for each day the family has to report the accident. */
export function ruler(left, cls = '') { const n = Math.max(0, Math.min(90, left)); return `<svg class="ruler ${cls}" viewBox="0 0 900 40" preserveAspectRatio="none" role="img" aria-label="${left < 0 ? 'The 90 days are over' : plural(left, 'day') + ' left of 90'}">${Array.from({ length: 90 }, (_, i) => `<path d="M${i * 10 + 3} ${i >= 90 - n ? 0 : 16}V40" class="${i >= 90 - n ? 'on' : ''}"/>`).join('')}</svg>`; }
export { SCHEMES, days, plus, dmy, sameName };
