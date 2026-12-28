// "Check at home": five questions, no papers, nothing sent anywhere. It never says no when the family is unsure; it tells them what to ask.
import { $, $$, esc, rs, echo, layers, ruler, days, plus, dmy, today, COVER } from './core.js';
const Q = [
  { id: 'how', tone: 'night', en: 'How did they die?', hi: 'मृत्यु कैसे हुई?', a: [['accident', 'An accident', 'दुर्घटना से'], ['illness', 'Illness or old age', 'बीमारी या उम्र से'], ['unsure', 'Not sure', 'पता नहीं']], note: ['A road accident, a fall, drowning, electric shock or a snake bite counts as an accident.', 'सड़क दुर्घटना, गिरना, डूबना, करंट लगना या साँप का काटना भी दुर्घटना है।'] },
  { id: 'age', tone: 'gold', en: 'How old were they?', hi: 'उनकी उम्र कितनी थी?', a: [['young', 'Under 18', '18 से कम'], ['mid', '18 to 54', '18 से 54'], ['old', '55 to 70', '55 से 70'], ['elder', 'Over 70', '70 से ज़्यादा']] },
  { id: 'life', tone: 'milk', en: 'Does the passbook show ₹436 or PMJJBY?', hi: 'क्या पासबुक में ₹436 या PMJJBY लिखा है?', a: [['yes', 'Yes', 'हाँ'], ['no', 'No', 'नहीं'], ['unsure', 'I can’t tell', 'पता नहीं']], note: ['Look near the end of May and June. In a first year it can be ₹342, ₹228 or ₹114.', 'मई के आख़िर और जून के आसपास देखें। पहले साल में यह ₹342, ₹228 या ₹114 हो सकता है।'], row: ['27-05-26', 'PMJJBY RENEWAL', '436'], skip: s => s.age === 'old' || s.age === 'elder' },
  { id: 'acc', tone: 'rani', en: 'Does it show ₹20 or PMSBY?', hi: 'क्या उसमें ₹20 या PMSBY लिखा है?', a: [['yes', 'Yes', 'हाँ'], ['no', 'No', 'नहीं'], ['unsure', 'I can’t tell', 'पता नहीं']], note: ['It is a small line, once a year, often on the same day.', 'यह साल में एक बार की छोटी एंट्री है, अक्सर उसी दिन।'], row: ['27-05-26', 'PMSBY RENEWAL', '20'], skip: s => s.how === 'illness' || s.age === 'elder' || s.age === 'young' },
  { id: 'card', tone: 'mor', en: 'Did they have a Jan Dhan account and use its card in the last 90 days?', hi: 'क्या उनका जन धन खाता था, और आख़िरी 90 दिनों में उसका कार्ड इस्तेमाल हुआ था?', a: [['yes', 'Yes', 'हाँ'], ['no', 'No', 'नहीं'], ['unsure', 'Not sure', 'पता नहीं']], note: ['At an ATM, in a shop, or with a Bank Mitra. Count back from the day of the accident.', 'एटीएम, दुकान या बैंक मित्र के पास। दुर्घटना के दिन से पीछे गिनें।'], skip: s => s.how === 'illness' },
  { id: 'when', tone: 'night', en: 'When was the accident?', hi: 'दुर्घटना कब हुई?', date: 1, skip: s => s.how === 'illness' || s.card === 'no' } ];
const W = { back: ['Back', 'पीछे'], next: ['Next', 'आगे'], skip: ['I don’t know the date', 'तारीख़ पता नहीं'], private: ['Nothing you answer leaves this phone.', 'आपके जवाब इस फ़ोन से बाहर नहीं जाते।'], upto: ['The family may be owed up to', 'परिवार को इतना तक मिल सकता है'], none: ['These answers do not point to any of the three covers.', 'इन जवाबों से तीनों में से कोई बीमा नहीं दिखता।'], still: ['Still ask the bank to look at the passbook. Small lines are easy to miss.', 'फिर भी बैंक से पासबुक देखने को कहें। छोटी एंट्री छूट जाती है।'],
  yes: ['Claim this', 'इसका दावा करें'], ask: ['Ask the bank to check', 'बैंक से जाँच करवाएँ'], take: ['Take these to the bank', 'ये काग़ज़ बैंक ले जाएँ'], left: [n => `${n} days left to report the accident for the card cover. Last day: `, n => `कार्ड बीमा के लिए दुर्घटना की सूचना देने में ${n} दिन बाक़ी हैं। आख़िरी दिन: `], over: ['More than 90 days have passed since the accident. Ask the bank about a late claim for the card cover.', 'दुर्घटना को 90 दिन से ज़्यादा हो गए हैं। कार्ड बीमा के लिए बैंक से देरी वाले दावे के बारे में पूछें।'], print: ['Print this list', 'यह सूची छापें'], lost: ['A paper is missing? See who has a copy', 'कोई काग़ज़ नहीं है? देखें किसके पास कॉपी है'], have: ['We have the papers now', 'अब काग़ज़ हमारे पास हैं'], again: ['Start again', 'फिर से शुरू करें'], end: ['This is a guide, not a decision. The insurer decides.', 'यह सिर्फ़ जानकारी है। फ़ैसला बीमा कंपनी करती है।'] };
const DOCS = { base: [['Death certificate', 'मृत्यु प्रमाण पत्र'], ['Passbook, every page', 'पासबुक, सारे पन्ने'], ['The claimant’s Aadhaar and bank details', 'दावा करने वाले का आधार और बैंक की जानकारी']], acc: [['Police report (FIR or panchnama)', 'पुलिस रिपोर्ट (एफ़आईआर या पंचनामा)'], ['Post-mortem report', 'पोस्टमार्टम रिपोर्ट'], ['The RuPay card, if you have it', 'रुपे कार्ड, अगर हो']] };

/** What five answers point to. 'yes' = claim it, 'ask' = have the bank look, null = does not apply. */
export function guess(s) {
  const acc = s.how !== 'illness', mark = v => v === 'yes' ? 'yes' : v === 'unsure' ? 'ask' : null, soft = v => v && s.how === 'unsure' ? 'ask' : v;
  const PMJJBY = ['young', 'mid'].includes(s.age) ? mark(s.life) : null, PMSBY = acc && ['mid', 'old'].includes(s.age) ? soft(mark(s.acc)) : null, late = s.when && days(s.when, today()) > 90, RuPay = acc ? soft(mark(s.card)) : null;
  return { PMJJBY, PMSBY, RuPay: RuPay === 'yes' && late ? 'ask' : RuPay };
}
export function checkView(root, tone) {
  let s = {}, at = 0, lang = localStorage.haqLang === 'en' ? 0 : 1; const w = k => W[k][lang], steps = () => Q.filter(q => !q.skip?.(s));
  const flip = `<button class="flip" type="button">${['हिन्दी', 'English'][lang]}</button>`;
  function draw(focus) {
    const L = steps(), q = L[at], flipB = `<button class="flip" type="button">${['हिन्दी', 'English'][lang]}</button>`;
    if (!q) return end(flipB); tone(q.tone);
    root.innerHTML = `<section class="ask" lang="${lang ? 'hi' : 'en'}"><div class="askbar">${flipB}<span class="steps" aria-label="${at + 1} / ${L.length}">${L.map((_, i) => `<i class="${i <= at ? 'on' : ''}"></i>`).join('')}</span></div>
      <h1 tabindex="-1">${esc(lang ? q.hi : q.en)}</h1>${q.row ? `<div class="mini"><span>${q.row[0]}</span><span>${q.row[1]}</span><b>${q.row[2]}</b></div>` : ''}${q.note ? `<p class="note">${q.note[lang]}</p>` : ''}
      ${q.date ? `<div class="when"><input type="date" max="${today()}" value="${s.when || ''}" aria-label="${esc(lang ? q.hi : q.en)}"><button class="btn" data-next>${w('next')}</button><button class="plain" data-v="">${w('skip')}</button></div>` : `<div class="picks">${q.a.map(([v, e, h]) => `<button type="button" data-v="${v}" class="${s[q.id] === v ? 'was' : ''}">${lang ? h : e}</button>`).join('')}</div>`}
      <div class="askend">${at ? `<button class="plain" data-back>${w('back')}</button>` : ''}<span>${w('private')}</span></div></section>`;
    if (focus) $('h1', root).focus({ preventScroll: true });
    const go = v => { s[q.id] = v; for (const x of Q) if (x.skip?.(s)) delete s[x.id]; at = steps().indexOf(q) + 1; draw(1); scrollTo(0, 0); };
    $$('[data-v]', root).forEach(b => b.onclick = () => go(b.dataset.v)); const n = $('[data-next]', root); if (n) n.onclick = () => { const i = $('input', root); i.value && i.value <= today() ? go(i.value) : i.reportValidity() && i.focus(); };
    wire();
  }
  function wire() { $('.flip', root).onclick = () => { lang = 1 - lang; localStorage.haqLang = lang ? 'hi' : 'en'; draw(); }; const b = $('[data-back]', root); if (b) b.onclick = () => { at--; draw(1); }; const a = $('[data-again]', root); if (a) a.onclick = () => { s = {}; at = 0; draw(1); }; const p = $('[data-print]', root); if (p) p.onclick = () => print(); }
  function end(flipB) {
    const g = guess(s), on = Object.keys(g).filter(k => g[k]), left = s.when && g.RuPay ? 90 - days(s.when, today()) : null, acc = on.some(k => k !== 'PMJJBY'); tone(on.length > 1 ? 'gold' : on.length ? 'milk' : 'night');
    root.innerHTML = `<section class="ask done" lang="${lang ? 'hi' : 'en'}"><div class="askbar">${flipB}</div>${on.length ? `<p class="note">${w('upto')}</p><h1 tabindex="-1" class="eh">${echo(rs(on.length * 2), layers(on))}</h1>` : `<h1 tabindex="-1">${w('none')}</h1><p class="note">${w('still')}</p>`}
      <ul class="got">${on.map(k => `<li style="--c:var(--${COVER[k].c})"><b>${lang ? COVER[k].hi : COVER[k].name}</b><span>${w(g[k])}</span></li>`).join('')}</ul>
      ${left === null ? '' : left < 0 ? `<p class="note">${w('over')}</p>` : `${ruler(left)}<p class="note">${W.left[lang](left)}${dmy(plus(s.when, 90))}</p>`}
      ${on.length ? `<h2>${w('take')}</h2><ul class="take">${[...DOCS.base, ...(acc ? DOCS.acc : [])].map(d => `<li>${d[lang]}</li>`).join('')}</ul>` : ''}
      <div class="askend">${on.length ? `<button class="btn" data-print>${w('print')}</button>` : ''}<a class="plain" href="#/get">${w('lost')}</a><a class="plain" href="#/new">${w('have')}</a><button class="plain" data-again>${w('again')}</button><button class="plain" data-back>${w('back')}</button><span>${w('end')}</span></div></section>`; wire();
  }
  draw();
}
