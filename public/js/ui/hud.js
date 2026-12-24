// The digging interface: depth gauge, timer, prompt plate, answer box and the reveal read-out. Used by solo and multiplayer.
import { $, el, esc, icon, fmt, clamp, nice } from './dom.js';
import { TIERS, LAYERS, layerAt, MAX_DEPTH, tierInfo, ROUNDS, LINES, DRY_LINES, almost } from '../engine/tiers.js';
import { findIcon } from '../cosmetics/sprites.js';
import { settings } from '../state.js';
import { sound } from '../audio/audio.js';
const CAT = { places: 'Places', people: 'People', sport: 'Sport', film: 'Film & TV', music: 'Music', books: 'Books', games: 'Games', food: 'Food & drink', nature: 'Nature', science: 'Science', body: 'Body & medicine', words: 'Words', everyday: 'Everyday', history: 'History', brands: 'Brands & tech', culture: 'Culture' };
const yOf = d => Math.pow(clamp(d / MAX_DEPTH), 0.62) * 100; // gauge gives the shallow layers more room
export class Hud {
  constructor(world, { onSubmit, onSkip, onQuit, onReport, race = false } = {}) {
    this.world = world; this.cb = { onSubmit, onSkip, onQuit, onReport }; this.from = 0; this.rivals = new Map();
    this.el = el(`<div class="hud ${race ? 'race' : ''}">
      <header class="hud-top"><button class="round-btn" data-quit aria-label="Leave this dig">${icon('back')}</button>
        <div class="box depth" aria-live="off"><small data-layer>Surface</small><b data-depth>0 m</b></div>
        <div class="mid"><ol class="pips" aria-label="Finds so far">${Array.from({ length: ROUNDS }, () => '<li></li>').join('')}</ol><small data-count></small></div>
        <div class="box timer" role="timer"><small data-label>Time</small><b data-sec>25</b></div></header>
      <div class="gauge" aria-hidden="true"><div class="gauge-in">${LAYERS.map((l, i) => { const a = yOf(l.at), b = yOf(LAYERS[i + 1] ? LAYERS[i + 1].at : MAX_DEPTH); return `<i class="gl gl${i}" style="top:${a}%;height:${b - a}%"></i>`; }).join('')}<div data-marks></div><div class="gm me" data-me><span></span></div></div></div>
      <section class="card" data-card hidden aria-live="polite"></section>
      <div class="extra" data-extra></div>
      <section class="plate" data-plate hidden><div class="bubble" data-bubble role="status" hidden></div><div class="clock" aria-hidden="true"><i data-bar></i></div><div class="plate-head"><span class="cat" data-cat></span></div><h2 data-prompt tabindex="-1"></h2>
        <form data-form autocomplete="off"><label class="sr" for="answer">Your answer</label><input id="answer" name="answer" type="text" maxlength="80" enterkeyhint="go" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" placeholder="Type one answer"><button class="btn dig" type="submit" aria-label="Dig with this answer">${icon('pick')}<span data-go>Dig</span></button></form>
        <div class="msg" data-msg role="status" aria-live="polite"></div></section></div>`);
    const q = s => $(`[data-${s}]`, this.el); this.n = { depth: q('depth'), layer: q('layer'), sec: q('sec'), plate: q('plate'), count: q('count'), cat: q('cat'), prompt: q('prompt'), form: q('form'), msg: q('msg'), card: q('card'), bubble: q('bubble'), go: q('go'), label: q('label'), box: $('.timer', this.el), me: q('me'), marks: q('marks'), extra: q('extra'), input: $('#answer', this.el), bar: q('bar'), timer: $('.timer', this.el), pips: [...this.el.querySelectorAll('.pips li')] };
    this.n.form.addEventListener('submit', e => { e.preventDefault(); if (this.locked) return; const v = this.n.input.value.trim(); if (!v) { this.shake(); return; } this.cb.onSubmit && this.cb.onSubmit(v); });
    this.n.input.addEventListener('input', () => { const v = this.n.input.value; sound.play('type', { n: v.length }); this.chips(); this.n.form.classList.toggle('ready', !!v.trim()); if (this.pending && v !== this.pending) this.unsuggest(); this.say(''); });
    this.n.msg.addEventListener('click', e => { if (e.target.closest('[data-report]')) this.cb.onReport && this.cb.onReport(); if (e.target.closest('[data-skip]')) this.cb.onSkip && this.cb.onSkip(); });
    q('quit').onclick = () => this.cb.onQuit && this.cb.onQuit();
    const frame = () => { if (this.dead) return; this.raf = requestAnimationFrame(frame); this.tick(); }; this.raf = requestAnimationFrame(frame);
  }
  destroy() { this.dead = true; this.asking(false); this.untag(); this.leave && this.leave(); cancelAnimationFrame(this.raf); this.el.remove(); }
  tick() { // follow the world's real digging depth
    const d = Math.max(0, this.world.depth || 0); if (d !== this.shown) { this.shown = d; this.n.depth.textContent = fmt(d) + ' m'; const L = d < 1 ? 'Surface' : layerAt(d).name; if (L !== this.layer) { this.layer = L; this.n.layer.textContent = L; } this.n.me.style.top = yOf(d) + '%'; sound.setDepth(d); }
    if (this.tagEl) this.follow();
  }
  /** Bits of rock hop off the answer box as you type. */
  chips() { const b = this.n.input.getBoundingClientRect(); this.w ||= document.createElement('canvas').getContext('2d'); this.w.font = getComputedStyle(this.n.input).font; const x = Math.min(b.right - 12, b.left + 14 + this.w.measureText(this.n.input.value).width); this.world.puff && this.world.puff(x, b.top, 3); }
  /** Shows what we think was meant. Digging again confirms it; changing the text says no. */
  suggest(typed, answer) { const n = this.n; this.pending = answer; n.input.value = answer; n.input.setSelectionRange && n.input.setSelectionRange(answer.length, answer.length); n.bubble.innerHTML = `<p><s>${esc(typed)}</s><i>→</i><b>${esc(answer)}</b></p><small>Dig again to confirm, or keep typing</small>`; n.bubble.hidden = false; n.bubble.classList.remove('in'); void n.bubble.offsetWidth; n.bubble.classList.add('in'); n.go.textContent = 'Yes'; n.form.classList.add('sure'); this.say(''); n.msg.innerHTML = ''; sound.play('maybe'); this.burst(n.input, 10, ['#f2c230', '#fff2b0']); }
  unsuggest() { this.pending = null; this.n.bubble.hidden = true; this.n.go.textContent = 'Dig'; this.n.form.classList.remove('sure'); }
  burst(node, n = 8, colours) { const b = node.getBoundingClientRect(); this.world.puff && this.world.puff(b.left + b.width / 2, b.top + b.height / 2, n, colours, b.width / 4); }
  /** The answer itself falls with the digger. It takes the colour of every line it breaks through. */
  tag(answer) { this.untag(); const t = this.tagEl = el(`<div class="fall"><span>${esc(answer)}</span><i>▼</i></div>`), i = this.n.input.getBoundingClientRect(), c = this.world.cv.getBoundingClientRect(); this.tagFrom = [i.left + i.width / 2 - c.left, i.top - c.top]; this.tagT = performance.now(); $('#stage').append(t); this.follow(); }
  follow() { const k = clamp((performance.now() - this.tagT) / 420), e = 1 - Math.pow(1 - k, 3), [x, y] = this.world.at(0, this.world.y + 11), t = performance.now() / 1000, sway = settings.reduced ? 0 : Math.sin(t * 5.2) * 3.5, px = this.tagFrom[0] + (x - this.tagFrom[0]) * e + (settings.reduced ? 0 : Math.sin(t * 3.1) * 7 * e), py = this.tagFrom[1] + (y - this.tagFrom[1]) * e; this.tagEl.style.transform = `translate(${px.toFixed(1)}px,${py.toFixed(1)}px) translate(-50%,0) rotate(${sway.toFixed(2)}deg)`; }
  tagTier(id) { if (!this.tagEl) return; this.tagEl.style.setProperty('--c', tierInfo(id).color); const s = this.tagEl.firstChild; s.classList.remove('bump'); void s.offsetWidth; s.classList.add('bump'); }
  untag() { if (this.tagEl) { this.tagEl.remove(); this.tagEl = null; } }
  /** The find: picture, name, answer, metres and a word about it. With a button it waits for the player; without one it just shows. */
  reveal({ tier, metres = 0, answer = '', title, sub = '', line, how = '', button = '', tags = [], small = false }) {
    const T = tierInfo(tier), c = this.n.card, L = tier < 0 ? DRY_LINES : LINES[tier], name = title || T.name; this.untag(); let d = 0; c.className = `card t${tier} ${small ? 'small' : ''}`; c.style.setProperty('--c', T.color); c.hidden = false;
    c.innerHTML = `<div class="rays"></div><div class="pic"></div><h2 class="find-name" aria-label="${esc(name)}">${name.split(' ').map(w => `<span class="w">${[...w].map(x => `<i style="animation-delay:${60 + d++ * 38}ms">${esc(x)}</i>`).join('')}</span>`).join(' ')}</h2>${answer ? `<p class="find-a">${tier < 0 ? esc(answer) : `“${esc(nice(answer))}”`}</p>` : ''}<p class="find-m"><b data-m>${metres > 0 ? '+0 m' : '0 m'}</b>${sub ? `<span>${esc(sub)}</span>` : ''}</p><p class="find-l">${esc(how || line || L[Math.floor(Math.random() * L.length)])}</p>${tier >= 0 && almost(tier, metres) ? `<p class="find-n">So close to ${esc(TIERS[tier + 1].name)}!</p>` : ''}${tags.length ? `<p class="find-t">${tags.map(t => `<em>${esc(t)}</em>`).join('')}</p>` : ''}${button ? `<button class="btn deeper" data-next>${esc(button)}<i>▼</i></button>` : ''}`;
    const pic = findIcon(tier), k = document.createElement('canvas'); k.width = pic.width; k.height = pic.height; k.getContext('2d').drawImage(pic, 0, 0); $('.pic', c).append(k); void c.offsetWidth; c.classList.add('in');
    if (metres > 0) { const m = $('[data-m]', c), t0 = performance.now(), ms = settings.reduced ? 1 : 420 + tier * 90; const run = () => { if (!m.isConnected) return; const q = clamp((performance.now() - t0) / ms); m.textContent = '+' + fmt(metres * (1 - Math.pow(1 - q, 3))) + ' m'; if (q < 1) requestAnimationFrame(run); }; run(); }
    if (!button) return Promise.resolve();
    return new Promise(res => { let done = false; const b = $('[data-next]', c), go = () => { if (done) return; done = true; removeEventListener('keydown', key); b.disabled = true; this.burst(b, 16); sound.play('deeper'); if (this.warmNext) this.warm(); res(true); }, key = e => { if ((e.key === 'Enter' || e.key === ' ') && !e.repeat && !document.querySelector('.veil')) { e.preventDefault(); go(); } }; this.leave = () => { done = true; removeEventListener('keydown', key); res(false); }; b.onclick = go; setTimeout(() => { if (!done) addEventListener('keydown', key); }, 350); });
  }
  hideCard() { const c = this.n.card; if (c.hidden) return; c.classList.remove('in'); c.classList.add('out'); setTimeout(() => { if (c.classList.contains('out')) { c.hidden = true; c.innerHTML = ''; } }, 200); }
  /** The box at the top right is the clock while you think and your coins while you celebrate. */
  showCoins(n) { this.sec = null; this.n.box.classList.add('coins'); this.n.box.classList.remove('warn'); this.n.label.textContent = 'Coins'; this.coinsNow = n; this.n.sec.textContent = n; }
  coinTick() { this.coinsNow++; this.n.sec.textContent = this.coinsNow; this.n.box.classList.remove('pop'); void this.n.box.offsetWidth; this.n.box.classList.add('pop'); sound.play('coinfly', { n: this.coinsNow }); }
  picSpot() { const p = $('.pic', this.n.card); if (!p) return []; const b = p.getBoundingClientRect(); return [b.left + b.width / 2, b.top + b.height / 2]; }
  coinSpot() { const b = this.n.box.getBoundingClientRect(); return [b.left + b.width / 2, b.top + b.height / 2]; }
  prompt({ round, text, cat, sub }) {
    const n = this.n; this.asking(true); this.locked = false; n.plate.hidden = false; n.plate.classList.remove('gone', 'in'); void n.plate.offsetWidth; n.plate.classList.add('in'); n.count.textContent = `Prompt ${round + 1} of ${ROUNDS}`; this.unsuggest(); this.untag(); this.hideCard(); n.box.classList.remove('coins', 'pop'); n.label.textContent = 'Time'; this.sec = null; n.form.classList.remove('ready'); n.cat.textContent = sub || CAT[cat] || ''; n.cat.dataset.cat = cat || ''; n.prompt.innerHTML = text.split(' ').map((w, i) => `<span style="animation-delay:${40 + i * 45}ms">${esc(w)}</span>`).join(' '); n.prompt.classList.toggle('long', text.length > 46); n.input.value = ''; n.input.readOnly = false; n.form.classList.remove('off'); this.say(''); n.pips.forEach((p, i) => p.classList.toggle('now', i === round)); sound.play('prompt');
    n.input.focus({ preventScroll: true });
  }
  /** Tells the page to keep the box above where the keyboard goes. */
  asking(on) { dispatchEvent(new CustomEvent('ml-asking', { detail: on })); }
  /** Called straight from a tap so phones open the keyboard with the next prompt. */
  warm() { const n = this.n; n.plate.hidden = false; n.plate.classList.remove('gone'); n.input.readOnly = false; n.input.value = ''; this.asking(true); n.input.focus({ preventScroll: true }); }
  timer(ms, total = 25000) {
    const s = Math.max(0, ms / 1000), n = this.n, sec = Math.ceil(s - 0.001); n.bar.style.transform = `scaleX(${clamp(ms / total)})`; if (sec !== this.sec) { this.sec = sec; n.sec.textContent = sec; if (sec <= 5 && sec > 0) { n.box.classList.remove('beat'); void n.box.offsetWidth; n.box.classList.add('beat'); } if (sec <= 10 && sec > 0 && !this.locked) sound.play(sec <= 5 ? 'tock' : 'tick'); }
    n.timer.classList.toggle('warn', s <= 10); this.el.classList.toggle('urgent', s <= 5.05 && s > 0 && !this.locked); this.world.setTension && this.world.setTension(this.locked ? 0 : clamp((10 - s) / 10));
  }
  clearTimer() { this.el.classList.remove('urgent'); this.n.timer.classList.remove('warn'); this.world.setTension && this.world.setTension(0); }
  say(kind, html = '') { this.n.msg.className = 'msg ' + (kind || ''); this.n.msg.innerHTML = kind ? html : this.cb.onSkip ? '<button type="button" class="link" data-skip>Skip this one</button>' : ''; }
  no(text) { this.shake(); sound.play('wrong'); this.say('bad', `<span>“${esc(text)}” isn’t in our library. Try another.</span><button type="button" class="link" data-report>This should count</button>`); this.n.input.select(); }
  many(text) { this.shake(); sound.play('near'); this.say('warn', `<span>More than one answer fits “${esc(text)}”. Which one?</span>`); const i = this.n.input; i.setSelectionRange && i.setSelectionRange(i.value.length, i.value.length); }
  near() { this.shake(); sound.play('near'); this.say('warn', '<span>So close! Check the spelling.</span>'); this.n.input.select(); }
  shake() { this.n.form.classList.remove('shake'); void this.n.form.offsetWidth; this.n.form.classList.add('shake'); }
  busy(b) { this.n.form.classList.toggle('off', b); this.n.input.readOnly = b; }
  /** Freezes the box once an answer is accepted. */
  lock(answer, note) { this.locked = true; this.unsuggest(); if (!note) this.burst(this.n.input, 18); this.clearTimer(); this.n.input.value = answer || this.n.input.value; this.n.form.classList.add('off'); this.n.input.readOnly = true; this.say(note ? 'ok hold' : '', note ? `<span>${esc(note)}</span>` : ''); if (!note) this.n.msg.innerHTML = ''; }
  hidePlate() { this.asking(false); this.n.plate.classList.add('gone'); this.n.input.readOnly = false; this.n.input.blur(); setTimeout(() => { if (this.n.plate.classList.contains('gone')) this.n.plate.hidden = true; }, 260); }
  pip(i, tier) { const p = this.n.pips[i]; if (!p) return; p.className = 'done t' + tier + (this.quietPips ? '' : ' pop'); p.style.setProperty('--c', tierInfo(tier).color); p.title = tierInfo(tier).name; }
  /** Other players on the depth gauge. */
  setRivals(list) { this.n.marks.innerHTML = ''; this.rivals.clear(); for (const r of list) { const m = el(`<div class="gm" style="--c:${r.color}"><span></span><em>${esc(r.name.slice(0, 2))}</em></div>`); this.n.marks.append(m); this.rivals.set(r.id, m); } }
  rivalTo(id, d) { const m = this.rivals.get(id); if (m) m.style.top = yOf(d) + '%'; }
}
