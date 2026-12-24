// A live race. The server decides the prompts, the clock and the scores; this screen only shows them.
import { $, $$, el, esc, icon, fmt, wait, ask, toast, countUp } from './dom.js';
import { Hud } from './hud.js';
import { player } from '../state.js';
import { sound } from '../audio/audio.js';
import { MODES, ROUNDS, TIERS, tierInfo, shareText } from '../engine/tiers.js';
import { TEAM, fail } from './race.js';
import { share } from './results.js';
const touch = matchMedia('(pointer:coarse)').matches;
export function matchScreen(app, { id, code }) {
  const mp = player.backend.mp, me = player.user && player.user.uid, world = app.world, root = document.createElement('div'); root.className = 'screen match';
  let last = '', m = null, dead = false, hud = null, phase = '', round = -2, timer, chain = Promise.resolve(), vs = null, list = null, off = [], locks = 0, tried = '', shownDepth = 0;
  const now = () => mp.serverNow(), mine = () => m.players[me], sideTeams = () => { const t = mine().team; return [t, ...m.teams.filter(x => x !== t)]; };
  const unsub = mp.watchMatch(id, s => { if (dead) return; if (!s) { if (m || s === null) { toast('This match has closed.'); app.go('race'); } return; } const first = !m; m = s; if (first) setup(); update(); });
  function setup() {
    hud = new Hud(world, { race: true, onSubmit: submit, onQuit: quit, onReport: report }); root.append(hud.el); world.setMode('dig'); shownDepth = m.depth[me] || 0; world.reset(shownDepth);
    const others = Object.entries(m.players).filter(([u]) => u !== me).sort((a, b) => (b[1].team === mine().team) - (a[1].team === mine().team)); world.setRivals(others.map(([u, p]) => ({ id: u, name: p.name, team: p.team, digger: p.equip && p.equip.digger, skin: p.equip && p.equip.skin, color: TEAM[p.team].color }))); hud.setRivals(others.map(([u, p]) => ({ id: u, name: p.name, color: TEAM[p.team].color }))); for (const [u] of others) { world.rivalTo(u, m.depth[u] || 0); hud.rivalTo(u, m.depth[u] || 0); }
    off.push(world.on('impact', e => sound.play('impact', e)), world.on('layer', e => sound.play('layer', e)), world.on('crack', () => sound.play('crack')), world.on('mark', e => { sound.play('mark', e); hud.tagTier(e.id); }), world.on('speed', e => sound.drillPower(0.15 + e.v * 0.85))); for (let i = 0; i < (m.log || []).length; i++) if (m.log[i] && m.log[i][me] && i !== m.round) hud.pip(i, m.log[i][me].dup ? -1 : m.log[i][me].tier);
    if (player.backend.onConnection) off.push(player.backend.onConnection(up => { const b = $('.offline-bar', root); if (!up && !b) root.append(el('<div class="offline-bar" role="status">Connection lost. Reconnecting…</div>')); else if (up && b) b.remove(); }));
  }
  function teams() {
    const lead = Math.max(...m.teams.map(t => m.teamDepth[t] || 0)); hud.n.extra.innerHTML = `<div class="teams">${sideTeams().map(t => `<div class="team ${lead > 0 && (m.teamDepth[t] || 0) === lead ? 'lead' : ''}" style="--c:${TEAM[t].color}"><b>${fmt(m.teamDepth[t] || 0)} m</b><ul>${Object.entries(m.players).filter(([, p]) => p.team === t).map(([u, p]) => `<li class="${u === me ? 'me' : ''} ${(m.online && m.online[u] === false) || (m.left && m.left[u]) ? 'away' : ''}">${m.phase === 'question' && m.locked && m.locked[u] ? icon('check') : ''}${p.bot ? icon('bot') : ''}${esc(u === me ? 'You' : p.name)}</li>`).join('')}</ul></div>`).join('')}</div>`;
    for (const u of Object.keys(m.players)) if (u !== me && world.setRivalOnline) world.setRivalOnline(u, !(m.online && m.online[u] === false) && !(m.left && m.left[u]));
  }
  function update() {
    const changed = m.phase !== phase || m.round !== round; const n = Object.keys(m.locked || {}).length; if (m.phase === 'question' && !changed && n > locks) sound.play('rival'); locks = n; if (m.phase !== 'reveal') teams();
    if (!changed) return; phase = m.phase; round = m.round;
    if (phase === 'intro') intro(); else if (phase === 'question') chain.then(() => question(m)); else if (phase === 'reveal') chain = chain.then(() => reveal(m)).catch(e => console.error(e)); else if (phase === 'done') chain.then(() => { if (!dead) { app.go('matchEnd', { id, code, match: m }); } }); else if (phase === 'dead') { toast('This match was closed because nobody was here.'); app.go('race'); }
  }
  function intro() {
    if (vs) return; const line = t => Object.entries(m.players).filter(([, p]) => p.team === t).map(([u, p]) => esc(u === me ? 'You' : p.name)).join(' + '); vs = el(`<div class="vs">${sideTeams().map((t, i) => `${i ? '<small>against</small>' : ''}<div style="--c:${TEAM[t].color}">${line(t)}</div>`).join('')}<b data-c></b>${m.notice ? `<small>${esc(m.notice)}</small>` : ''}</div>`); root.append(vs);
    let last = 9; const t = setInterval(() => { if (dead || !vs) return clearInterval(t); const s = Math.max(0, Math.ceil((m.until - now()) / 1000)); if (s !== last) { last = s; $('[data-c]', vs).textContent = s > 3 || s < 1 ? '' : s; if (s > 0 && s <= 3) sound.play('count3'); } }, 100); off.push(() => clearInterval(t));
  }
  function question(s) {
    if (dead || m.phase !== 'question' || m.round !== s.round) return; if (vs) { vs.remove(); vs = null; } if (list) { list.remove(); list = null; } tried = ''; last = ''; world.setView('dig'); if (s.round === 0) sound.play('go'); hud.prompt({ round: s.round, text: s.prompt, cat: s.cat }); clearInterval(timer);
    if (s.locked && s.locked[me]) hud.lock('', 'Your answer is in. Waiting for the others…');
    timer = setInterval(() => { if (dead) return clearInterval(timer); const left = m.endsAt - now(); hud.timer(left, (m.seconds || 25) * 1000); if (left <= 0) { clearInterval(timer); if (!hud.locked) bell(); } }, 80);
  }
  /** Time is up: send what is in the box, in case it was right. The referee decides, and only within its own grace period. */
  function bell() { const text = hud.n.input.value.trim(), r0 = m.round; hud.lock(text, 'Time’s up'); sound.play('timeup'); if (text && text !== last) mp.submit({ matchId: id, round: r0, text, last: true }).catch(() => {}); }
  async function submit(text) {
    const r0 = m.round; last = text; hud.busy(true); let r; try { r = await mp.submit({ matchId: id, round: r0, text }); } catch (e) { hud.busy(false); fail(e); return; } if (dead || m.round !== r0 || m.phase !== 'question') return; hud.busy(false); if (hud.locked) return;
    if (r.status === 'ok' || r.status === 'locked') { hud.lock(r.answer || text, 'Locked in. Waiting for the others…'); hud.burst(hud.n.input, 18); sound.play('lock'); return; } hud.unsuggest();
    if (r.status === 'maybe') { last = r.answer; hud.suggest(text, r.answer); hud.n.input.focus({ preventScroll: true }); } else if (r.status === 'many') { tried = text; hud.many(text); } else if (r.status === 'near') { hud.near(); tried = text; } else if (r.status === 'late') hud.lock('', 'Too late for that one'); else { tried = text; hud.no(text); }
  }
  async function report() { if (!tried) return; const text = tried; hud.say('ok', '<span>Thanks! We’ll check that one.</span>'); try { await player.report({ packId: 'match', qid: m.qid || '', prompt: m.prompt, text }); } catch (e) { console.warn(e); } }
  async function reveal(s) {
    if (dead) return; clearInterval(timer); if (vs) { vs.remove(); vs = null; } const R = s.reveal || {}, r = R[me] || { tier: -1, metres: 0 }, late = () => dead || m.round !== s.round || m.phase !== 'reveal', keep = touch && document.activeElement === hud.n.input; if (!hud.locked) hud.lock('', 'Time’s up'); hud.clearTimer(); await wait(120); if (dead) return; hud.hidePlate(); if (keep) hud.n.input.blur();
    const from = shownDepth, to = s.depth[me] || 0; shownDepth = to; const rivals = Object.keys(s.players).filter(u => u !== me), move = () => rivals.forEach((u, i) => setTimeout(() => { if (dead) return; world.rivalTo(u, s.depth[u] || 0); hud.rivalTo(u, s.depth[u] || 0); }, i * 140));
    if (r.metres > 0) {
      const ms = 480; hud.tag(r.answer); world.setMarks(TIERS.map(t => ({ id: t.id, d: from + t.lo }))); sound.play('suspense', { ms }); await world.suspense(ms); if (dead) return; move(); sound.drillStart(0.4); await world.drillTo(to, { tier: r.tier, pace: 0.72 }); sound.drillStop(); if (dead) return;
      hud.pip(s.round, r.tier); teams(); sound.play('reveal', { tier: r.tier }); const show = world.reveal(r.tier); hud.reveal({ tier: r.tier, metres: r.metres, answer: r.answer, small: true }); rows(s, R); await Promise.race([show, wait(Math.max(300, s.until - now() - 250))]);
    } else {
      move(); hud.pip(s.round, -1); teams(); sound.play('miss'); world.miss(); rows(s, R); if (r.dup) hud.reveal({ tier: -1, title: 'Same find', answer: r.answer, how: 'Your teammate got there first, so it counts once', small: true }); else hud.reveal({ tier: -1, title: 'No find', answer: r.text || '', small: true }); await wait(900);
    }
    if (!late()) await Promise.race([wait(Math.max(0, s.until - now() - 120)), until(() => late())]); hud.hideCard();
  }
  const until = f => new Promise(res => { const t = setInterval(() => { if (dead || f()) { clearInterval(t); res(); } }, 90); });
  function rows(s, R) { if (list) list.remove(); const order = Object.keys(s.players).filter(u => u !== me || Object.keys(s.players).length > 2).sort((a, b) => (R[b] ? R[b].metres : 0) - (R[a] ? R[a].metres : 0)); list = el(`<ul class="round-list">${order.map(u => { const x = R[u] || { tier: -1, metres: 0 }, T = tierInfo(x.tier); return `<li style="--c:${TEAM[s.players[u].team].color};--t:${T.color}"><span><small>${esc(u === me ? 'You' : s.players[u].name)}</small><b>${esc(x.answer || (x.tier < 0 ? 'No answer' : ''))}</b></span><em>${x.dup ? 'Same find' : T.short}<small>${x.metres ? '+' + fmt(x.metres) + ' m' : '0 m'}</small></em></li>`; }).join('')}</ul>`); root.append(list); }
  async function quit() { if (!m || m.phase === 'done' || await ask({ title: 'Leave the race?', text: Object.keys(m ? m.players : {}).length > 2 ? 'Your team will have to carry on without you.' : 'The other side wins if you leave.', yes: 'Leave', no: 'Stay', danger: true })) { mp.leaveMatch(id).catch(() => {}); app.go('home'); } }
  return { el: root, destroy() { dead = true; clearInterval(timer); sound.drillStop(); off.forEach(f => typeof f === 'function' && f()); if (typeof unsub === 'function') unsub(); if (hud) hud.destroy(); world.setRivals([]); world.setTension && world.setTension(0); } };
}
export function matchEndScreen(app, { id, code, match }) {
  const mp = player.backend.mp, me = player.user.uid; let m = match, dead = false, pressed = false; const team = m.players[me].team, res = () => m.result.winner === 'draw' ? 'draw' : m.result.winner === team ? 'win' : 'loss', r0 = res(), coins = (m.result.coins || {})[me] || 0;
  const order = [...m.teams].sort((a, b) => (m.teamDepth[b] || 0) - (m.teamDepth[a] || 0)), names = t => Object.entries(m.players).filter(([, p]) => p.team === t).map(([u, p]) => esc(u === me ? 'You' : p.name)).join(', '), tiers = Array.from({ length: ROUNDS }, (_, i) => { const x = m.log && m.log[i] && m.log[i][me]; return x && !x.dup ? x.tier : -1; });
  const root = el(`<div class="screen results"><div class="panel tall"><p class="eyebrow">${MODES[m.mode].name} · ${m.mode}</p><h1 class="total">${{ win: m.teams.length > 2 || MODES[m.mode].size === 1 ? 'You win!' : 'Your team wins!', loss: 'Out-dug', draw: 'Dead level' }[r0]}</h1>${m.result.forfeit ? '<p class="note">The other side left the race.</p>' : ''}
    <ol class="final">${order.map(t => `<li class="${m.result.winner === t ? 'won' : ''}" style="--c:${TEAM[t].color}">${icon(m.result.winner === t ? 'crown' : 'flag')}<b>${names(t)}</b><em>${fmt(m.teamDepth[t] || 0)} m</em></li>`).join('')}</ol><div class="strip" aria-hidden="true">${tiers.map(t => `<i style="--c:${tierInfo(t).color}" class="t${t}"></i>`).join('')}</div><div class="earn">${icon('coin')}<b data-coins>+0</b><span>coins</span></div>
    <div class="row main"><button class="btn" data-re>Rematch</button><button class="btn ghost" data-share>${icon('share')}Share</button></div><p class="note" data-rs role="status"></p>
    <details class="log"><summary>Every answer</summary><table>${(m.log || []).map((L, i) => L ? `<tr><td colspan="3" style="color:var(--ink3);">Prompt ${i + 1}</td></tr>` + Object.entries(L).map(([u, x]) => `<tr><td>${esc(u === me ? 'You' : (m.players[u] || {}).name)}</td><td>${esc(x.answer || '–')}</td><td style="color:${tierInfo(x.tier).color}">${x.dup ? 'Same find' : tierInfo(x.tier).short}</td></tr>`).join('') : '').join('')}</table></details>
    ${player.guest ? '<button class="link wide" data-login>Create a free account to keep your wins</button>' : ''}<button class="btn ghost wide" data-home>${code ? 'Back to the room' : 'Back to the surface'}</button></div></div>`);
  sound.play(r0 === 'win' ? 'win' : r0 === 'draw' ? 'match' : 'lose'); setTimeout(() => !dead && countUp($('[data-coins]', root), 0, coins, 800, v => '+' + v).then(() => sound.play('coin')), 500);
  const re = $('[data-re]', root), st = $('[data-rs]', root), people = () => Object.keys(m.players).filter(u => !m.players[u].bot && !(m.left && m.left[u]));
  const draw = () => { const here = people().filter(u => !(m.online && m.online[u] === false)), gone = Object.keys(m.players).filter(u => !m.players[u].bot && u !== me && ((m.left && m.left[u]) || (m.online && m.online[u] === false))), yes = Object.keys(m.rematch || {}).filter(u => m.rematch[u]); if (gone.length) st.textContent = `${gone.map(u => m.players[u].name).join(' and ')} left.${here.length > 1 || Object.values(m.players).some(p => p.bot) ? ' You can still rematch; empty seats go to computer diggers.' : ' Find a new match instead.'}`; else if (pressed) st.textContent = `${yes.length} of ${here.length} ready. A rematch always has new questions.`; else if (yes.length) st.textContent = `${yes.map(u => m.players[u].name).join(' and ')} wants a rematch!`; else st.textContent = ''; re.disabled = pressed; re.textContent = pressed ? 'Waiting…' : 'Rematch'; };
  re.onclick = async () => { pressed = true; sound.play('tap'); draw(); try { const r = await mp.rematch(id); if (r && r.matchId) go(r.matchId); } catch (e) { pressed = false; draw(); fail(e); } };
  const go = next => { if (dead) return; dead = true; sound.play('match'); app.go('match', { id: next, code }); };
  const unsub = mp.watchMatch(id, s => { if (dead || !s) return; m = s; if (s.next && pressed) return go(s.next); draw(); }); draw();
  $('[data-share]', root).onclick = () => share(shareText({ mode: m.mode, depth: m.depth[me] || 0, tiers, result: { win: 'won', loss: 'lost', draw: 'draw' }[r0], url: location.origin + location.pathname.replace(/index\.html$/, '') })); const l = $('[data-login]', root); if (l) l.onclick = () => app.go('login', { tab: 'up' });
  $('[data-home]', root).onclick = async () => { mp.leaveMatch(id).catch(() => {}); if (code) { try { await mp.joinRoom(code); return app.go('room', { code }); } catch { /* room has closed */ } } app.go('home'); };
  return { el: root, destroy() { dead = true; if (typeof unsub === 'function') unsub(); } };
}
