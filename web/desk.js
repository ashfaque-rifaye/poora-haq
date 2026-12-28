// The desk on the homepage. It keeps families in the same store as the app, so whatever is opened here carries on there.
import { esc, rs, rupee, COVER, STATUS, KIND, SCHEMES, store, result, nameOf, sample, settle, fresh } from './app/core.js';
import { open } from './app/photo.js'; import { gapsIn } from './app/copies.js';
const $ = i => document.getElementById(i), NAME = { PMJJBY: 'Life cover (PMJJBY)', PMSBY: 'Accident cover (PMSBY)', RuPay: 'RuPay card accident cover' }, still = matchMedia('(prefers-reduced-motion:reduce)').matches;
const get = u => fetch(u).then(r => r.ok ? r.json() : null).catch(() => null), day = d => new Date(d + 'T12:00').toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });
const [S, saved] = await Promise.all([get('data/families.json').then(x => x || []), get('data/readings.json')]), out = $('out'), desk = $('desk');
$('fam').innerHTML = S.map(x => `<option value="${x.id}">${rupee(x.why)}</option>`).join(''); const fam = () => S.find(x => x.id === $('fam').value);
if (saved?.source === 'answer key') { $('source').hidden = false; $('source').textContent = 'Design preview. These results come from the answer key, not from Patram yet.'; }

function papers(c) { $('papers').innerHTML = c.pages.map((p, i) => `<button type="button" style="--r:${[-2.4, 1.6, -1, 2.2, -1.8, 1.2][i % 6]}deg;--i:${i}" aria-label="Enlarge page ${i + 1}"><img src="${p.url}" alt=""><span>${p.kind ? KIND[p.kind].name : 'Page ' + (i + 1)}</span></button>`).join(''); }
$('papers').onclick = e => { const b = e.target.closest('button'); if (!b) return; const d = document.createElement('dialog'); d.innerHTML = `<img src="${b.querySelector('img').src}" alt="${esc(b.innerText)}">`; d.onclick = () => d.close(); d.onclose = () => d.remove(); document.body.append(d); d.showModal(); };
const show = () => { const f = fam(); if (!f) return; out.hidden = true; $('msg').textContent = ''; papers(sample(f)); sessionStorage.haqFam = f.id; };
$('fam').onchange = show;

$('go').onclick = async () => {
  const f = fam(); if (!f) return; const r = saved?.families[f.id]; if (!r) { $('msg').textContent = 'The saved reading could not be opened. Reload the page to try again.'; return; }
  out.hidden = true; $('go').disabled = true; desk.classList.add('reading'); $('msg').textContent = 'Opening the saved reading of these papers.';
  const old = await store.get(f.id), c = old?.facts ? old : settle(old || sample(f), r, saved.source); if (!old?.facts) await store.put(c); await new Promise(r => setTimeout(r, still ? 0 : 900));
  $('go').disabled = false; desk.classList.remove('reading'); if (fam() !== f) return; draw(c); mine(); out.scrollIntoView({ behavior: still ? 'auto' : 'smooth', block: 'start' });
};
// Your own photos start here and carry on in the app, which checks each one and shows what is missing.
$('up').onchange = async e => {
  const all = [...e.target.files], c = fresh(); e.target.value = ''; if (!all.length) return; $('msg').textContent = 'Checking the photos.'; let bad = 0;
  for (const f of all.slice(0, 12)) try { const x = await open(f, 12 - c.pages.length, name => prompt(`${name} has a password. Type it to open the file on this device.`)); for (const p of x.pages) c.pages.push({ ...p, kind: null, ...(p.pdf ? { copy: new Date().toLocaleDateString('en-CA') } : {}) }); } catch { bad++; }
  if (!c.pages.length) { $('msg').textContent = 'Only photos and PDF files can be added.'; return; } await store.put(c); $('msg').textContent = ''; location.href = `app.html#/family/${c.id}/papers`;
};

function draw(c, quick) {
  const r = result(c), E = SCHEMES.map(k => [k, r.o[k]]), of = s => E.filter(([, o]) => o.status === s), go = s => `app.html#/family/${c.id}/${s}`, fixed = c.read && JSON.stringify(c.read) !== JSON.stringify(c.facts); papers(c);
  $('msg').textContent = fixed ? 'This answer includes the corrections you made to the facts.' : '';
  $('ask').textContent = c.asked.length ? c.asked.map(s => NAME[s]).join(', ') : 'Not stated'; $('tl').textContent = r.stuck ? 'Nothing is ready to claim yet' : r.found || !r.held ? 'Looks payable' : 'Not ready yet. Up to'; $('held').hidden = !(r.found && r.held); $('more').textContent = 'up to ' + rs(r.held); $('tot').classList.toggle('words', r.stuck); const goal = r.found || r.held, t0 = performance.now();
  if (r.stuck) $('tot').textContent = 'A person must check first'; else (function tick(n) { const u = still || quick ? 1 : Math.min(1, Math.max(0, (n - t0) / 1100)); $('tot').textContent = rs(Math.round(goal * 20 * (1 - (1 - u) ** 4)) / 20); if (u < 1) requestAnimationFrame(tick); })(t0);
  $('cards').innerHTML = E.map(([k, o]) => `<article class="card ${o.status}" style="--c:var(--${COVER[k].c})"><h3>${NAME[k]}</h3><p class="st">${STATUS[o.status]}</p>${o.amount ? `<p class="amt">${rs(o.amount)}</p>` : ''}<ul>${o.why.map(w => `<li>${rupee(w)}</li>`).join('')}</ul>${o.need.length ? `<p class="need"><b>Bring:</b> ${[...new Set(o.need)].map(rupee).join('; ')}</p>` : ''}${o.due ? `<p class="due">Report by ${day(o.due)}</p>` : ''}</article>`).join('');
  const part = (h, l, f) => l.length ? `<h4>${h}</h4><ul>${l.map(([k, o]) => `<li><span>${NAME[k]}${o.due && o.status === 'PAY' ? `, by ${day(o.due)}` : ''}</span><b>${f(o)}</b></li>`).join('')}</ul>` : '';
  $('slip').innerHTML = `<h3>For ${esc(c.facts.claimant || 'the family')}</h3><p>About the papers of ${esc(c.facts.death_name || c.facts.holder || 'the person who died')}.</p>` + part('Claim these now / <span lang="hi">अभी दावा करें</span>', of('PAY'), o => rs(o.amount)) + part('Bring a paper first / <span lang="hi">पहले यह कागज़ लाएँ</span>', of('PAPER'), o => [...new Set(o.need)].map(rupee).join('<br>')) + part('A bank officer will check these / <span lang="hi">बैंक अधिकारी जाँच करेंगे</span>', of('PERSON'), o => o.amount ? 'up to ' + rs(o.amount) : '') + (goal || r.stuck ? '' : '<p style="margin-top:18px">None of the three covers applies, going by these papers. Ask the bank if there is any other policy.</p>') + '<p style="margin-top:22px">The insurer makes the final decision.</p>';
  $('toLetter').href = go('letter'); $('toProof').href = go('answer'); $('toFacts').href = go('facts'); $('toMatch').href = go('match'); const g = gapsIn(c, r)[0], fix = $('toFix'); fix.hidden = !g; if (g) { fix.href = go('get/' + g.kind); fix.textContent = g.kind === 'heir' ? 'See who should claim' : ['passbook', 'front'].includes(g.kind) ? 'Print the missing statement' : `Get a digital copy: ${KIND[g.kind].name.toLowerCase()}`; } $('notes').innerHTML = c.notes.map(rupee).join(' '); out.hidden = false;
}

// The way back to families already on this device.
async function mine() {
  const all = await store.all(), n = all.length, sum = all.reduce((a, c) => a + (result(c)?.found || 0), 0); $('mine').hidden = !n; if (!n) return;
  $('mineT').textContent = n === 1 ? `Go back to ${nameOf(all[0])}` : `Go back to your ${n} families`; $('mineP').textContent = sum ? `${rs(sum)} looks payable so far.` : 'Their papers are waiting to be read.';
}
async function start() { if (S.some(x => x.id === sessionStorage.haqFam)) $('fam').value = sessionStorage.haqFam; show(); const f = fam(), c = f && await store.get(f.id); if (c?.facts) draw(c, 1); await mine(); }
await start(); // a reopened answer makes the page longer, so go to the linked section again
if (!out.hidden && location.hash.length > 1 && performance.getEntriesByType('navigation')[0]?.type === 'navigate') $(location.hash.slice(1))?.scrollIntoView({ behavior: 'instant' });
addEventListener('pageshow', e => e.persisted && start());
