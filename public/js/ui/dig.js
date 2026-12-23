// Solo digs: the endless dig and the daily dig.
import { wait, sheet, ask, toast, el } from './dom.js';
import { Hud } from './hud.js';
import { player, store, settings } from '../state.js';
import { sound } from '../audio/audio.js';
import { judge } from '../engine/match.js';
import { tierOf, metresOf, ROUNDS, SECONDS } from '../engine/tiers.js';
import { loadManifest, loadPack, loadWords } from '../engine/library.js';
import { dayNumber, pickUnseen, countUnseen } from '../engine/packs.js';

export async function dailyInfo() { const m = await loadManifest(), day = dayNumber(new Date(), m.dailyStart); return { day, id: 'd' + day, open: day >= 1 && day <= m.daily, early: day < 1, done: player.seen.has('d' + day), result: player.dailyResult(day), manifest: m }; }
export const activeDig = () => { const a = store.get('active', null); return a && a.who === who() && a.round < ROUNDS && Date.now() - a.at < 36e5 * 20 ? a : null; };
const who = () => player.signedIn ? player.user.uid : 'g';

/** Chooses a dig this player has never had and marks it as used before showing it. */
async function claimSolo() {
  const m = await loadManifest();
  for (let tries = 0; tries < 30; tries++) { const id = pickUnseen('s', m.solo, [player.allSeen()]); if (!id) return null; if (await player.reserve(id)) return id; }
  return null;
}
export async function soloLeft() { const m = await loadManifest(); return countUnseen('s', m.solo, player.seen); }

export function digScreen(app, { mode, resume }) {
  const world = app.world; let dead = false, hud, state, pack, words = null, off = [];
  const root = document.createElement('div'); root.className = 'screen dig';
  const touch = matchMedia('(pointer:coarse)').matches;
  /** On phones each prompt starts with a tap: it opens the keyboard and gives you a breather. The clock is not running yet. */
  const gate = label => new Promise(res => { const b = el(`<button class="tapgo"><span>${label}</span></button>`), key = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } }, go = () => { removeEventListener('keydown', key); b.remove(); if (!dead) { hud.warm(); res(); } }; addEventListener('keydown', key); b.onclick = go; root.append(b); });
  const save = () => store.set('active', { ...state, who: who(), at: Date.now() });
  async function start() {
    loadWords().then(w => words = w);
    try {
      if (resume) state = resume;
      else if (mode === 'daily') { const d = await dailyInfo(); if (d.done || !d.open) return app.go('home'); if (!await player.reserve(d.id)) { toast('You already dug today’s dig on another device.'); return app.go('home'); } state = { mode, packId: d.id, day: d.day, round: 0, finds: [], depth: 0 }; }
      else { const id = await claimSolo(); if (!id) return outOfDigs(app); state = { mode: 'solo', packId: id, round: 0, finds: [], depth: 0 }; }
      pack = await loadPack(state.packId); if (dead) return; save();
    } catch (e) { console.error(e); if (dead) return; toast(navigator.onLine === false ? 'You’re offline. Reconnect to dig.' : 'The questions didn’t load. Try again.', 'bad'); return app.go('home'); }
    hud = new Hud(world, { onSubmit: submit, onSkip: () => finish(null, 'skip'), onQuit: quit, onReport: report }); root.append(hud.el); state.finds.forEach((f, i) => hud.pip(i, f.tier));
    world.setMode('dig'); world.reset(state.depth); off.push(world.on('impact', e => sound.play('impact', e)), world.on('layer', e => { sound.play('layer', e); if (e && e.name) banner(e.name); }), world.on('crack', () => sound.play('crack')));
    await wait(resume ? 300 : 650); let first = true; for (; state.round < ROUNDS && !dead;) { if (touch && !(resume && first && state.endsAt)) await gate(first ? 'Tap to start digging' : 'Next prompt'); first = false; await round(); if (dead) return; }
    done();
  }
  function banner(name) { const o = root.querySelector('.layer-banner'); if (o) o.remove(); const b = document.createElement('div'); b.className = 'layer-banner'; b.textContent = name; root.append(b); setTimeout(() => b.remove(), 1900); }
  let q, endsAt, timer, settle, tried = '';
  function round() {
    q = pack.q[state.round]; tried = ''; hud.prompt({ round: state.round, text: q.p, cat: q.c }); endsAt = state.endsAt && state.endsAt > Date.now() ? state.endsAt : state.endsAt ? 0 : Date.now() + SECONDS * 1000; state.endsAt = endsAt || 1; save();
    return new Promise(res => { settle = res; const tick = () => { const left = endsAt - Date.now(); hud.timer(left); if (left <= 0) { clearInterval(timer); if (!hud.locked) finish(null, 'time'); } }; clearInterval(timer); timer = setInterval(tick, 80); tick(); });
  }
  function submit(text) { if (hud.locked) return; if (Date.now() > endsAt + 150) return finish(null, 'time'); const r = judge(q, text, { realWords: words }); if (r.status === 'ok') return finish(r, 'ok', text); tried = text; if (r.status === 'near') hud.near(); else if (r.status === 'no') hud.no(text); }
  async function report() { if (!tried) return; const text = tried; hud.say('ok', '<span>Thanks! We’ll check that one.</span>'); sound.play('tap'); try { await player.report({ packId: state.packId, qid: q.id, prompt: q.p, text: text.slice(0, 80) }); } catch (e) { console.warn(e); } }
  async function finish(r, how, typed) {
    if (hud.locked || dead) return; clearInterval(timer); const i = state.round, rare = q.a.slice(Math.floor(q.a.length * 0.8)).map(s => s.split('|')[0]).filter(s => s.length < 26), pick = []; while (pick.length < 2 && rare.length) pick.push(rare.splice(Math.floor(Math.random() * rare.length), 1)[0]);
    let find;
    if (r) { const tier = tierOf(r.index, q.a.length); find = { p: q.p, answer: r.answer, typed, tier, metres: metresOf(r.index, q.a.length), rank: r.index + 1, of: q.a.length, rare: pick }; } else find = { p: q.p, answer: '', typed: tried, tier: -1, metres: 0, rank: 0, of: q.a.length, rare: pick, common: q.a.slice(0, 3).map(s => s.split('|')[0]) };
    const from = state.depth; state.finds.push(find); state.depth += find.metres; state.round++; state.endsAt = 0; save();
    if (r) {
      hud.lock(r.answer); sound.play('lock'); await wait(settings.reduced ? 350 : 420); hud.hidePlate(); const ms = 850 + Math.random() * 650; sound.play('suspense', { ms }); await world.suspense(ms); if (dead) return;
      hud.startGain(from); sound.drillStart(0.35 + find.tier * 0.13); await world.drillTo(state.depth, { tier: find.tier }); sound.drillStop(); if (dead) return;
      hud.landed(find.tier, find.metres, r.answer, how === 'ok' && r.how === 'typo' ? 'spelling forgiven' : ''); hud.pip(i, find.tier); sound.play('reveal', { tier: find.tier }); await world.reveal(find.tier, {}); if (dead) return; await wait(find.tier >= 4 ? 700 : 450);
    } else {
      hud.lock('', how === 'time' ? 'Time’s up' : 'Skipped'); sound.play(how === 'time' ? 'timeup' : 'miss'); await wait(380); hud.hidePlate(); hud.landed(-1, 0, `Try ${find.common.slice(0, 2).join(' or ')} next time`); hud.pip(i, -1); await world.miss(); if (dead) return; await wait(650);
    }
    hud.hideGain(); settle();
  }
  async function done() { store.del('active'); const tiers = state.finds.map(f => f.tier), res = await player.recordDig({ mode: state.mode, day: state.day, packId: state.packId, depth: state.depth, tiers }); if (dead) return; app.go('results', { ...state, tiers, coins: res.coins, saved: res.saved, error: res.error }); }
  async function quit() { if (state && state.mode === 'daily') { const y = await ask({ title: 'Leave the daily dig?', text: 'The timer keeps running. You can come back and carry on from the home screen today.', yes: 'Leave', no: 'Keep digging' }); if (y) app.go('home'); } else { const y = await ask({ title: 'End this dig?', text: 'You’ll lose the coins from this dig, and these prompts won’t come up again.', yes: 'End dig', no: 'Keep digging', danger: true }); if (y) { store.del('active'); app.go('home'); } } }
  start();
  return { el: root, destroy() { dead = true; clearInterval(timer); sound.drillStop(); off.forEach(f => typeof f === 'function' && f()); if (hud) hud.destroy(); world.setTension && world.setTension(0); } };
}
export function outOfDigs(app) { app.go('home'); sheet(`<h2>You’ve dug up everything</h2><p>You have played every endless dig in the library, and we never repeat a question. New ones are added automatically, so check back soon.</p><p>The daily dig and multiplayer use their own separate questions.</p><div class="row"><button class="btn" data-x>OK</button></div>`, { cls: 'small', label: 'No new digs left' }); }
