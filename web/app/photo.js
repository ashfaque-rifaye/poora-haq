// Gets a photo ready and checks it before anyone spends time reading it.
const load = f => createImageBitmap(f, { imageOrientation: 'from-image' });
/** One file becomes one or more checked pages. A PDF is opened in this browser; `ask` is called when it has a password. */
export async function open(file, room = 12, ask = () => null) {
  if (file.type !== 'application/pdf' && !/\.pdf$/i.test(file.name)) return { pages: [await prepare(file)], total: 1 };
  const lib = await import('./pdf/pdf.min.mjs'), at = x => new URL(x, import.meta.url).href; lib.GlobalWorkerOptions.workerSrc = at('./pdf/pdf.worker.min.mjs');
  const job = lib.getDocument({ data: new Uint8Array(await file.arrayBuffer()), standardFontDataUrl: at('./pdf/fonts/'), isEvalSupported: false }); let stop = false;
  job.onPassword = async (send, why) => { const p = await ask(file.name, why === lib.PasswordResponses.INCORRECT_PASSWORD); if (p === null) { stop = true; job.destroy(); } else send(p); };
  let doc; try { doc = await job.promise; } catch (e) { if (stop) return { pages: [], total: 0, stopped: true }; throw e; }
  const pages = []; for (let n = 1; n <= Math.min(room, doc.numPages); n++) {
    const p = await doc.getPage(n), one = p.getViewport({ scale: 1 }), v = p.getViewport({ scale: Math.min(4, 1700 / Math.max(one.width, one.height)) }), c = document.createElement('canvas'); c.width = v.width; c.height = v.height;
    const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); await p.render({ canvasContext: g, viewport: v }).promise; pages.push({ blob: await new Promise(r => c.toBlob(r, 'image/jpeg', .92)), name: `${file.name.replace(/\.pdf$/i, '')} ${n}.jpg`, check: judge(c), pdf: true }); }
  const total = doc.numPages; await job.destroy(); return { pages, total };
}
export async function prepare(file) {
  const im = await load(file), big = Math.max(im.width, im.height), s = Math.min(1, 2400 / big); let blob = file;
  if (s < 1 || file.type !== 'image/jpeg') { const c = document.createElement('canvas'); c.width = im.width * s; c.height = im.height * s; const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.drawImage(im, 0, 0, c.width, c.height); blob = await new Promise(r => c.toBlob(r, 'image/jpeg', .92)); }
  else blob = new Blob([await file.arrayBuffer()], { type: 'image/jpeg' });
  return { blob, name: file.name, check: judge(im) };
}
/** Sharpness is measured where there is ink: how quickly dark turns to light at the edges of letters. */
export function measure(im) {
  const w = 1000, h = Math.round(im.height / im.width * w), c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0, w, h);
  const d = g.getImageData(0, 0, w, h).data, L = new Float32Array(w * h); let sum = 0; for (let i = 0; i < L.length; i++) sum += L[i] = .3 * d[i * 4] + .59 * d[i * 4 + 1] + .11 * d[i * 4 + 2];
  const e = []; for (let y = 1; y < h - 1; y += 2) for (let x = 1; x < w - 1; x += 2) { const i = y * w + x; e.push(Math.abs(L[i + 1] - L[i - 1]) + Math.abs(L[i + w] - L[i - w])); } e.sort((a, b) => b - a);
  return { sharp: e[Math.floor(e.length * .02)], light: sum / L.length, px: Math.min(im.width, im.height) };
}
export function judge(im) {
  const m = measure(im);
  if (m.px < 500) return { ok: false, say: 'Too small to read. Take the photo closer.' };
  if (m.light < 60) return { ok: false, say: 'Too dark. Move to better light.' };
  if (m.sharp < 60) return { ok: false, say: 'Blurred. Hold still and take it again.' };
  return { ok: true, say: 'Clear' };
}
