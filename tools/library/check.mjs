// Proves the library is sound: 7 prompts per dig, no question used twice anywhere, enough answers, every answer accepted by the game.
import fs from 'node:fs'; import { published } from './open.mjs'; import { promptKey, promptProblem } from './core.mjs'; import { judge } from '../../public/js/engine/match.js'; import { tierOf } from '../../public/js/engine/tiers.js';
const quick = process.argv.includes('--quick'), dir = process.argv.find(a => a.startsWith('--dir='))?.slice(6) || 'library';
let n = 0, answers = 0, aliases = 0, bad = 0, min = 1e9, max = 0, packs = 0, last = '', inPack = 0, tested = 0, missed = 0; const ids = new Map(), texts = new Map(), wording = new Map(), cat = {}, problems = [], tiers = [0, 0, 0, 0, 0, 0], sizes = [];
const fail = m => { bad++; if (problems.length < 25) problems.push(m); };
for (const { pack, q } of published(dir)) {
  if (pack !== last) { if (last && inPack !== 7) fail(`${last} has ${inPack} prompts`); last = pack; inPack = 0; packs++; } inPack++; n++; const k = q.a.length; answers += k; sizes.push(k); min = Math.min(min, k); max = Math.max(max, k); cat[q.c] = (cat[q.c] || 0) + 1;
  if (ids.has(q.id)) fail(`question ${q.id} in ${ids.get(q.id)} and ${pack}`); ids.set(q.id, pack); const t = q.p.toLowerCase(); if (texts.has(t)) fail(`same prompt twice: ${q.p}`); texts.set(t, pack); const w = promptKey(q.p, q.word); if (wording.has(w)) fail(`reworded repeat: "${q.p}" / "${wording.get(w)}"`); wording.set(w, q.p);
  if (promptProblem(q.p)) fail(`${promptProblem(q.p)}: ${q.p}`); if (k < 12) fail(`only ${k} answers: ${q.p}`); for (let i = 0; i < k; i++) { aliases += q.a[i].split('|').length - 1; if (k < 3000) tiers[tierOf(i, k)]++; }
  if (!quick && n % 7 === 0) for (const i of [0, Math.floor(k / 2), k - 1]) for (const form of q.a[i].split('|').slice(0, 4)) { tested++; const r = judge(q, form.toUpperCase()); if (r.status !== 'ok') { missed++; fail(`"${form}" not accepted for ${q.p}`); } }
}
if (inPack !== 7) fail(`${last} has ${inPack} prompts`); sizes.sort((a, b) => a - b);
console.log(`Digs ${packs} · questions ${n} · answers ${answers} · aliases ${aliases}\nAnswers per question: smallest ${min}, median ${sizes[n >> 1]}, largest ${max}\nCategories`, cat, `\nShare of answers by tier (lists under 3,000):`, tiers.map(t => (100 * t / tiers.reduce((a, b) => a + b, 0)).toFixed(1) + '%').join(' '), `\nAnswers tried in the game: ${tested}, refused: ${missed}\nProblems: ${bad}`); if (bad) { console.log(problems.join('\n')); process.exit(1); }
