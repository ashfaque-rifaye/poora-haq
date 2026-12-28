// The saved readings, put through the app's own rules, against the answers written by hand. node tests/readings_match.mjs
import fs from 'fs'; import { decide, SCHEMES } from '../web/app/rules.js';
const J = p => JSON.parse(fs.readFileSync(new URL('../web/data/' + p, import.meta.url), 'utf8')), F = J('families.json'), R = J('readings.json'); let bad = 0;
for (const c of F) { const o = decide(R.families[c.id]), got = SCHEMES.map(s => o[s].status), ok = got.every((g, i) => g === c.expect[i] && (g !== 'PAY' || o[SCHEMES[i]].amount === c.amounts[i])); if (!ok) { bad++; console.log(c.id, c.why, '\n  want', c.expect.join(), '\n  got ', got.join(), R.families[c.id].notes); } }
console.log(`${F.length - bad} of ${F.length} families right, reading by: ${R.source}`); if (R.source === 'answer key') process.exit(bad ? 1 : 0);
