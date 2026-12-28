// The story: one drawing on one canvas, moved by scrolling. Distances are in screens of scroll.
const R = document.documentElement, $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, seg = (x, a, b) => clamp((x - a) / (b - a)), mix = (a, b, t) => a + (b - a) * t;
const io = t => t * t * (3 - 2 * t), out = t => 1 - (1 - t) ** 4, TAU = Math.PI * 2;
const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)), rgb = (c, a = 1) => `rgb(${c.map(Math.round).join(' ')}/${a})`, mix3 = (a, b, t) => a.map((v, i) => mix(v, b[i], t));
const NIGHT = hex('#0B0916'), MILK = hex('#FBF1DF'), GOLD = hex('#F7A823'), RANI = hex('#EC4A83'), MOR = hex('#24B3A8'), DARK = hex('#0B0916');

$$('[data-w]').forEach(p => p.innerHTML = p.textContent.split(' ').map(w => `<span class="w">${w}</span>`).join(' '));
// Every line below is from one of our made-up families.
const LEDGER = [['28-05-25', 'PMJJBY RENEWAL 2025-26', '436', '5,117'], ['28-05-25', 'PMSBY RENEWAL 2025-26', '20', '5,097'], ['16-03-26', 'MGNREGA WAGE CREDIT', '', '19,602'], ['09-04-26', 'PM KISAN CREDIT', '', '21,647'], ['27-05-26', 'PMJJBY RENEWAL 2026-27', '436', '23,353', 'gold'], ['27-05-26', 'PMSBY RENEWAL 2026-27', '20', '23,333', 'rani'], ['30-06-26', 'CREDIT INTEREST', '', '23,390'], ['22-07-26', 'MGNREGA WAGE CREDIT', '', '25,532'], ['20-08-26', 'ATM CASH, RUPAY CARD', '700', '26,832', 'mor'], ['16-09-26', 'MGNREGA WAGE CREDIT', '', '28,362']];
$('#ledger').innerHTML = `<div class="r h"><span>Date</span><span>Particulars</span><span>Out</span><span>Balance</span></div>` + LEDGER.map(r => `<div class="r"${r[4] ? ` data-hit style="--c:var(--${r[4]})"` : ''}>${r.slice(0, 4).map(x => `<span>${x}</span>`).join('')}</div>`).join('') + '<div class="scan"></div>';
const SAY = ['Patram reads every line, then checks that each balance adds up.', '₹436 in May. That is a year of life cover: ₹2 lakh.', '₹20 the same day. That is accident cover: another ₹2 lakh.', 'One card withdrawal, 25 days before the accident. That keeps the RuPay cover alive: ₹2 lakh more.'];

if (R.classList.contains('film')) start();
else $$('.covers li').forEach(e => e.classList.add('in'));

async function start() {
  const cv = $('#film'), g = cv.getContext('2d'), head = $('header'), panels = $$('.p').map(e => ({ e, r: e.dataset.r.split(' ').map(Number) }));
  await Promise.race([document.fonts.load('800 80px Anek', 'POORA ₹2,0 पूरा हक़'), new Promise(r => setTimeout(r, 2500))]);
  let W, H, D, y = scrollY / innerHeight, t = 0, last = 0, mx = 0, my = 0, tx = 0, ty = 0, born = 0, L = [], size, cap, room, moved = false;
  const font = (px, st = 'expanded') => { g.font = `800 ${px}px Anek, "Nirmala UI", sans-serif`; if ('fontStretch' in g) g.fontStretch = st; };

  function layout() {
    W = innerWidth; H = cv.clientHeight; D = Math.min(devicePixelRatio || 1, W * H > 2.2e6 ? 1.25 : 1.75); cv.width = W * D; cv.height = H * D;
    const pad = Math.max(18, W * .036), textTop = Math.min(...$$('.hero>:not(.sr)').filter(e => e.offsetHeight).map(e => e.offsetTop)), foot = innerHeight - textTop + (W > 820 ? 22 : 14), tall = W / innerHeight < .9;
    font(100); const w1 = g.measureText('POORA').width / 100; cap = .66;
    size = Math.min((W - pad * 2 - W * .035) / w1 * (tall ? 1 : .93), (innerHeight - 96 - foot) / (cap * 2 + .2)); font(size);
    const lead = size * (cap + .13), top = tall ? Math.min(innerHeight * .2, Math.max(96, textTop - (size * cap + size * (cap + .13)) - 30)) : 92, base = [top + size * cap, top + size * cap + lead]; L = []; room = textTop - base[1];
    for (const [i, s] of ['POORA', 'HAQ'].entries()) {
      const w = g.measureText(s).width, x0 = i ? (tall ? pad : W - pad - W * .035 - w) : pad;
      for (let k = 0; k < s.length; k++) { const a = g.measureText(s.slice(0, k)).width, b = g.measureText(s.slice(0, k + 1)).width, o = L.find(l => l.row === i && l.k === k); L.push({ c: s[k], x: x0 + a, w: b - a, y: base[i], dx: 0, dy: 0, r: 0, vx: 0, vy: 0, vr: 0 }); }
    }
  }
  const tallS = () => W / innerHeight < .9;
  const ramp = u => u < .5 ? mix3(GOLD, RANI, u * 2) : mix3(RANI, MOR, u * 2 - 1);

  // The ground colour for each scene. Text colour follows it.
  function field(y) {
    const K = [[0, NIGHT, 0], [6.75, NIGHT, 0], [7.15, GOLD, 1], [7.55, GOLD, 1], [7.85, MILK, 1], [10.25, MILK, 1], [10.6, RANI, 1], [12, RANI, 1], [12.4, NIGHT, 0], [99, NIGHT, 0]];
    let i = 1; while (y > K[i][0]) i++; const u = io(seg(y, K[i - 1][0], K[i][0])); return { bg: mix3(K[i - 1][1], K[i][1], u), ink: mix3(MILK, DARK, seg(mix(K[i - 1][2], K[i][2], u), .35, .65)) };
  }
  // Solid lettering with outlined copies stacked behind it.
  function stack(s, x, yy, n, dx, dy, col, face, bg, lw) {
    g.lineJoin = 'round'; for (let i = n; i > 0; i--) { const a = clamp(n - i + 1); g.globalAlpha = a; g.lineWidth = lw * 2; g.strokeStyle = rgb(col(i)); g.strokeText(s, x + dx * i, yy + dy * i); g.fillStyle = rgb(bg); g.fillText(s, x + dx * i, yy + dy * i); }
    g.globalAlpha = 1; g.fillStyle = rgb(face); g.fillText(s, x, yy);
  }
  // A thumb impression, the way many of these families sign.
  function thumb(cx, cy, s, a, draw) {
    g.save(); g.translate(cx, cy); g.rotate(.22 + mx * .05); g.lineWidth = 2; g.lineCap = 'round';
    for (let i = 1; i < 19; i++) {
      const r = i / 18, gap = (i * 2.399) % TAU; g.strokeStyle = rgb(ramp(r), a); g.beginPath(); let pen = false;
      for (let k = 0; k <= 90 * draw; k++) {
        const th = k / 90 * TAU + 1.2, d = Math.abs(((th - gap) % TAU + TAU) % TAU), b = Math.abs(((th - gap - 2.6) % TAU + TAU) % TAU), q = s * r * (1 + .07 * Math.sin(th * 3 + i * .5 + t * .25) + .05 * Math.sin(th * 5 - i * .3));
        const X = Math.cos(th) * q * .74, Y = Math.sin(th) * q * (Math.sin(th) < 0 ? 1.06 : .94) + s * .16 * (1 - r) * Math.cos(th * 2);
        if (d < .16 || b < .1) { pen = false; continue; } pen ? g.lineTo(X, Y) : g.moveTo(X, Y); pen = true;
      } g.stroke();
    } g.restore();
  }
  // Ruled passbook lines, lifted by a slow wave.
  function rules(a, col, draw, y0, y1, n) {
    g.lineWidth = 1.25; g.strokeStyle = rgb(col, a); for (let i = 0; i < n; i++) { g.beginPath(); const v = i / (n - 1), Y = mix(y0, y1, v); for (let x = 0; x <= W * draw + 24; x += 24) { const e = Math.sin(x * .0031 + t * .35 + i * .16) * 22 * Math.sin(v * Math.PI) + my * 14 * Math.sin(x / W * 3); x ? g.lineTo(x, Y + e) : g.moveTo(x, Y + e); } g.stroke(); }
  }
  function stamp(cx, cy, r, a) {
    g.save(); g.translate(cx, cy); g.rotate(t * .06 - .3 + y * .5); g.strokeStyle = g.fillStyle = rgb(RANI, a); g.lineWidth = 3; for (const q of [r, r * .68]) { g.beginPath(); g.arc(0, 0, q, 0, TAU); g.stroke(); }
    g.font = `700 ${r * .2}px Anek`; g.textAlign = 'center'; const s = 'CLAIM IN FULL • EVERY COVER • '; for (let i = 0; i < s.length; i++) { g.save(); g.rotate(i / s.length * TAU); g.fillText(s[i], 0, -r * .77); g.restore(); }
    g.restore(); g.textAlign = 'left';
  }

  function hero(F, y) {
    const p = seg(y, .15, 2.75), e = io(seg(y, .1, .8)), intro = out(seg(t - born, .1, 1.7)), n = Math.round(mix(13, 34, seg(y, .1, .6))), O = L[2], ox = O.x + O.w / 2, oy = O.y - size * cap / 2;
    const cam = p ** 1.7 * 12.6, zs = mix(.0001, .4, e), vx = mix(ox, W / 2, io(seg(y, .2, 1.1))), vy = mix(oy, innerHeight / 2, io(seg(y, .2, 1.1))), dx = (size * .021) * (1 + mx * .55), dy = (size * .021) * (1 + my * .55), art = 1 - seg(y, .1, .7);
    if (art > 0) { rules(.34 * art, MOR, out(seg(t - born, .2, 2.4)), innerHeight * .6, innerHeight * .97, 13); const s = Math.min(W * .16, innerHeight * .25); if (W > 820 || room > 200) thumb((W > 820 ? W * .17 : W * .6) + mx * 14, innerHeight * (W > 820 ? .6 : .53) + my * 12, W > 820 ? s : innerHeight * .155, art, out(seg(t - born, .3, 2.6))); if (W > 820 || tallS()) stamp(W > 820 ? W * .905 : W * .84, innerHeight * (W > 820 ? .24 : .145), Math.min(105, W * .12) * intro, art); }
    font(size); g.lineJoin = 'round';
    for (let i = Math.round(n * intro); i >= 0; i--) {
      const z = i * zs * (1 + i * .004) - cam + 1; if (z < .045) continue; const s = 1 / z; if (s * size < 2) continue; const fog = clamp((n - i) / 7) * clamp((z - .045) * 5), off = i * (1 - e);
      const c = ramp(((i / 13) % 2 > 1 ? 2 - (i / 13) % 2 : (i / 13) % 2)), solid = 1 - seg(y, .15, .5);
      for (const l of L) {
        const lag = i * .06, X = l.x + l.dx * (1 + lag) + dx * off - ox, Y = l.y + l.dy * (1 + lag) + dy * off - oy, sx = vx + X * s, sy = vy + Y * s; if (sx > W || sx + l.w * s < 0 || sy < -10 || sy - size * s > H) continue;
        g.save(); g.translate(sx, sy); g.scale(s, s); if (l.r) g.rotate(l.r * (1 + lag)); g.globalAlpha = fog;
        if (i) { g.lineWidth = Math.max(2.1, 2.1 * Math.min(s, 2.6)) * 2 / s; g.strokeStyle = rgb(c); g.strokeText(l.c, 0, 0); g.globalAlpha = fog * (s > 12 ? 0 : 1); g.fillStyle = rgb(F.bg); if (solid > 0 || s < 1.6) g.fillText(l.c, 0, 0); }
        else { g.globalAlpha = 1 - seg(y, .3, .75); g.fillStyle = rgb(F.ink); g.fillText(l.c, 0, 0); if (y > .2) { g.globalAlpha = 1; g.lineWidth = 5 / s; g.strokeStyle = rgb(GOLD); g.strokeText(l.c, 0, 0); } }
        g.restore();
      }
    } g.globalAlpha = 1;
  }
  function hindi(F, y) {
    const a = out(seg(y, 2.05, 2.75)), b = seg(y, 3.3, 3.55); if (a <= 0 || b >= 1) return; const px = Math.min(W * .2, innerHeight * .42) * mix(.25, 1, a) * (1 + b * .3); font(px); const s = 'पूरा हक़', w = g.measureText(s).width;
    g.globalAlpha = 1 - b; const k = px * .017; if (b > 0) { g.fillStyle = rgb(F.ink); g.fillText(s, (W - w) / 2, innerHeight * .56); g.globalAlpha = 1; return; }
    stack(s, (W - w) / 2, innerHeight * .56, 15 * a, k * (1 + mx * .5), k * (1 + my * .5), i => ramp(i / 15), F.ink, F.bg, 2);
  }
  const money = v => '₹' + Math.round(v).toLocaleString('en-IN');
  function sum(F, y) {
    const a = out(seg(y, 4.75, 5.05)), z = seg(y, 7.5, 7.8); if (a <= 0 || z >= 1) return; const s2 = io(seg(y, 5.55, 5.95)), s3 = io(seg(y, 6.25, 6.7)), v = 2e5 * (1 + s2 + s3), n = 4 * a + 5 * s2 + 6 * s3;
    if (W < 700 && tallS()) { // on a phone the figure is set in two lines, as large as the screen allows
      font(100); const p1 = Math.min((W - 36) / (g.measureText('₹6').width / 100 + 15 * .017), innerHeight * .36), a1 = '₹' + Math.round(v / 1e5), kk = p1 * .017, up = z * innerHeight * .9, fl = seg(y, 6.75, 7.15), Cc = i => mix3(i <= 4 ? GOLD : i <= 9 ? RANI : MOR, MILK, i <= 4 ? fl : 0);
      font(p1); stack(a1, 16, innerHeight * .435 - up, n, kk, kk * .8, Cc, F.ink, F.bg, 1.8); font(p1 * .4); stack('lakh', 18, innerHeight * .435 + p1 * .42 - up, n * .5, kk, kk * .8, Cc, F.ink, F.bg, 1.6); return;
    }
    let px = Math.min(W * .235, innerHeight * .5); font(px); const w = g.measureText('₹6,00,000').width, room = W * .92 - 15 * px * .024; if (w > room) px *= room / w; font(px); const k = px * .026, lift = z * innerHeight * .9;
    const flip = seg(y, 6.75, 7.15), C = i => mix3(i <= 4 ? GOLD : i <= 9 ? RANI : MOR, MILK, i <= 4 ? flip : 0);
    stack(money(v), Math.max(18, W * .036), innerHeight * .57 - lift, n, k, k * .82, C, F.ink, F.bg, Math.max(1.6, px * .0085));
  }
  function clock(F, y) {
    const a = out(seg(y, 10.4, 10.85)), z = seg(y, 12.0, 12.35); if (a <= 0 || z >= 1) return; const left = Math.round(mix(90, 5, io(seg(y, 10.95, 11.85)))), wide = !tallS(), r = Math.min(W * (wide ? .215 : .4), innerHeight * (wide ? .4 : .25)) * mix(.6, 1, a), cx = wide ? W * .265 : W / 2, cy = innerHeight * (wide ? .53 : .37);
    g.save(); g.globalAlpha = 1 - z; g.translate(cx, cy); g.lineCap = 'butt';
    for (let i = 0; i < 90; i++) { const on = i < left, th = -Math.PI / 2 + i / 90 * TAU, q = on ? r : r * .9; g.lineWidth = Math.max(2.5, r * .024); g.strokeStyle = rgb(DARK, on ? 1 : .22); g.beginPath(); g.moveTo(Math.cos(th) * r * .8, Math.sin(th) * r * .8); g.lineTo(Math.cos(th) * q, Math.sin(th) * q); g.stroke(); }
    font(r * .82, 'normal'); const s = String(left), w = g.measureText(s).width; stack(s, -w / 2 - r * .04, r * .25, 9, r * .013, r * .013, i => i <= 3 ? GOLD : i <= 6 ? MILK : MOR, F.ink, F.bg, 1.8); g.restore(); g.globalAlpha = 1;
  }

  // Behind the two sentences: one thumb impression, drawn as you scroll. That is one claim, for one payout.
  function people(y) { const a = seg(y, 3.4, 3.75) * (1 - seg(y, 4.55, 4.8)); if (a > 0) thumb(W / 2 + mx * 20, innerHeight * .52 + my * 16, Math.min(W * .5, innerHeight * .56) * (1 + seg(y, 3.4, 4.8) * .25), a * .42, seg(y, 3.4, 4.4)); }
  // The date it could not read becomes a question, in the same stacked lettering.
  function ask(F, y) { const a = out(seg(y, 13.12, 13.5)) * (1 - seg(y, 14.05, 14.2)); if (a <= 0) return; const b = $('#sd').getBoundingClientRect(), px = parseFloat(getComputedStyle($('#sd')).fontSize) * 1.25; font(px); const w = g.measureText('?').width, k = px * .03 * a; stack('?', b.left + b.width / 2 - w / 2 - k * 5, b.top + b.height * .84, 10 * a, k * (1 + mx * .5), k * (1 + my * .5), i => ramp(i / 10), F.ink, F.bg, 2); }

  function words(y) {
    for (const { e, r: [a, b] } of panels) {
      const first = a < 0, f = first ? 1 - seg(y, b - .55, b - .2) : seg(y, a, a + .16) * (1 - seg(y, b - .16, b)); const on = f > .001; if (e._on !== on) { e._on = on; e.classList.toggle('on', on); } if (!on) continue; e.style.opacity = f;
      const ws = e._w ||= [...e.querySelectorAll('.w')]; ws.forEach((w, i) => w.classList.toggle('in', y > a + .06 + i / ws.length * (b - a) * .42));
    }
    $$('.covers li').forEach((l, i) => l.classList.toggle('in', y > [4.95, 5.75, 6.5][i])); $('#m0').textContent = y > 6.45 ? 'They may be owed' : y > 5.55 ? 'The account had more covers' : 'They asked for'; $('.money').classList.toggle('flip', y > 6.95);
    const q = seg(y, 8.1, 9.95), led = $('#ledger'), rows = led._r ||= [...led.querySelectorAll('.r')], h = led.clientHeight, at = q * h; $('.scan').style.transform = `translateY(${at}px)`; $('.scan').style.opacity = q > 0 && q < 1 ? 1 : 0; let hits = 0; rows.forEach(r => { if ('hit' in r.dataset) { const on = at > r.offsetTop + r.offsetHeight * .7; r.classList.toggle('hit', on); hits += on; } }); if ($('#bk')._h !== hits) { $('#bk')._h = hits; $('#bk').textContent = SAY[hits]; }
    const m = seg(y, 12.65, 13.15), lost = m > .97; $('#sd').textContent = lost ? '?' : '14/09/2026'; $('#sd').style.opacity = lost ? 0 : 1; $('#sd').style.filter = lost ? '' : `blur(${(m * .16).toFixed(3)}em)`; for (const [id, k] of [['#s0', 1 - seg(y, 13, 13.2)], ['#s1', seg(y, 13.15, 13.35)], ['#s2', seg(y, 13.35, 13.55)]]) $(id).style.opacity = k;
  }
  let bgS = '';
  function frame(now) {
    const dt = Math.min(.05, (now - last) / 1000 || 0); last = now; t += dt; if (!born) born = t; const goal = scrollY / innerHeight; y += (goal - y) * (1 - Math.exp(-dt * 11)); if (Math.abs(goal - y) < .0004) y = goal;
    const idle = moved ? 0 : 1; mx += (tx + idle * .5 * Math.sin(t * .6) - mx) * .07; my += (ty + idle * .4 * Math.sin(t * .47 + 1) - my) * .07;
    if (y < 15.4) {
      const F = field(y), s = rgb(F.bg); if (s !== bgS) { bgS = s; R.style.setProperty('--bg', s); R.style.setProperty('--ink', rgb(F.ink)); }
      for (const l of L) { l.vx += (-l.dx * 130 - l.vx * 9) * dt; l.vy += (-l.dy * 130 - l.vy * 9) * dt; l.vr += (-l.r * 110 - l.vr * 8) * dt; l.dx += l.vx * dt; l.dy += l.vy * dt; l.r += l.vr * dt; }
      g.setTransform(D, 0, 0, D, 0, 0); g.clearRect(0, 0, W, H); if (y < 2.85) hero(F, y); hindi(F, y); sum(F, y); people(y); clock(F, y); words(y); ask(F, y);
    }
    requestAnimationFrame(frame);
  }
  // The header sits on whatever is beneath it.
  function bar() { const f = $$('.flow').find(s => { const b = s.getBoundingClientRect(); return b.top <= 40 && b.bottom > 40; }); head.classList.toggle('solid', !!f); if (f) { const c = getComputedStyle(f); head.style.setProperty('--hbg', c.backgroundColor); head.style.setProperty('--hink', c.color); head.style.setProperty('--bg', c.backgroundColor); head.style.setProperty('--ink', c.color); } else ['--bg', '--ink'].forEach(k => head.style.removeProperty(k)); }
  addEventListener('scroll', bar, { passive: true }); addEventListener('resize', () => { layout(); bar(); }); addEventListener('pointermove', e => {
    moved = true; tx = e.clientX / W * 2 - 1; ty = e.clientY / innerHeight * 2 - 1; if (y > .4) return; const v = Math.min(40, Math.hypot(e.movementX, e.movementY)); for (const l of L) { const X = l.x + l.w / 2 - e.clientX, Y = l.y - size * cap / 2 - e.clientY, k = Math.exp(-(X * X + Y * Y) / (size * size * .22)); l.vx += e.movementX * k * 7; l.vy += e.movementY * k * 7; l.vr += (e.movementX * -Y) / size / size * v * k * .5; }
  }, { passive: true });
  $$('nav [data-to]').forEach(a => a.onclick = e => { e.preventDefault(); scrollTo({ top: a.dataset.to * innerHeight + innerHeight * (a.dataset.to < 5 ? .5 : .2), behavior: 'smooth' }); });
  layout(); bar(); requestAnimationFrame(frame);
}
