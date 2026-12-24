// All sound is synthesised live with Web Audio. No recordings, no samples.
const NOTE = n => 440 * Math.pow(2, (n - 69) / 12);
class Sound {
  constructor() { this.ctx = null; this.muted = false; this.musicOn = true; this.vol = 0.9; this.depth = 0; this.loop = null; this.nextBar = 0; this.last = {}; }
  /** Call from a tap or key press: browsers only allow sound after one. */
  unlock() {
    if (this.ctx) { if (this.ctx.state === 'suspended' && !document.hidden) this.ctx.resume().catch(() => {}); return; }
    const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
    try { this.ctx = new AC({ latencyHint: 'interactive' }); } catch { return; }
    const c = this.ctx; this.master = c.createGain(); this.master.gain.value = this.muted ? 0 : this.vol; const comp = c.createDynamicsCompressor(); comp.threshold.value = -16; comp.knee.value = 18; comp.ratio.value = 5; comp.attack.value = 0.004; comp.release.value = 0.18;
    this.master.connect(comp); comp.connect(c.destination); this.sfx = c.createGain(); this.sfx.connect(this.master); this.music = c.createGain(); this.music.gain.value = this.musicOn ? 0.5 : 0; this.music.connect(this.master);
    // cave echo
    const d = c.createDelay(1), fb = c.createGain(), lp = c.createBiquadFilter(); d.delayTime.value = 0.27; fb.gain.value = 0.36; lp.type = 'lowpass'; lp.frequency.value = 2100; this.echo = c.createGain(); this.echo.gain.value = 0.5; this.echo.connect(d); d.connect(lp); lp.connect(fb); fb.connect(d); lp.connect(this.master);
    const n = c.sampleRate * 2, buf = c.createBuffer(1, n, c.sampleRate), a = buf.getChannelData(0); for (let i = 0; i < n; i++) a[i] = Math.random() * 2 - 1; this.noiseBuf = buf;
    if (this.timer) clearInterval(this.timer); this.timer = setInterval(() => this.sched(), 400);
    document.addEventListener('visibilitychange', () => { if (!this.ctx) return; if (document.hidden) { this.drillStop(); this.ctx.suspend(); } else this.ctx.resume().catch(() => {}); });
  }
  setMuted(m) { this.muted = m; if (this.ctx) this.master.gain.setTargetAtTime(m ? 0 : this.vol, this.ctx.currentTime, 0.02); }
  setMusic(on) { this.musicOn = on; if (this.ctx) this.music.gain.setTargetAtTime(on ? 0.5 : 0, this.ctx.currentTime, 0.4); }
  setDepth(d) { this.depth = d; }
  get t() { return this.ctx.currentTime; }
  tone({ f = 440, to, at = 0, dur = 0.2, vol = 0.2, type = 'sine', attack = 0.005, curve = 0.3, wet = 0, dest, detune = 0, lp }) {
    const c = this.ctx, t = this.t + at, o = c.createOscillator(), g = c.createGain(); o.type = type; o.detune.value = detune; o.frequency.setValueAtTime(f, t); if (to) o.frequency.exponentialRampToValueAtTime(Math.max(20, to), t + dur * 0.95);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(vol, t + attack); g.gain.setTargetAtTime(0.0001, t + attack, Math.max(0.01, dur * curve)); let out = g;
    if (lp) { const q = c.createBiquadFilter(); q.type = 'lowpass'; q.frequency.value = lp; o.connect(q); q.connect(g); } else o.connect(g);
    out.connect(dest || this.sfx); if (wet) { const w = c.createGain(); w.gain.value = wet; g.connect(w); w.connect(this.echo); } o.start(t); o.stop(t + dur + attack + 0.4);
  }
  noise({ at = 0, dur = 0.2, vol = 0.2, type = 'lowpass', f = 1200, to, q = 0.8, attack = 0.003, wet = 0, curve = 0.3, dest }) {
    const c = this.ctx, t = this.t + at, s = c.createBufferSource(), b = c.createBiquadFilter(), g = c.createGain(); s.buffer = this.noiseBuf; s.loop = true; b.type = type; b.Q.value = q; b.frequency.setValueAtTime(f, t); if (to) b.frequency.exponentialRampToValueAtTime(Math.max(30, to), t + dur);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(vol, t + attack); g.gain.setTargetAtTime(0.0001, t + attack, Math.max(0.01, dur * curve)); s.connect(b); b.connect(g); g.connect(dest || this.sfx); if (wet) { const w = c.createGain(); w.gain.value = wet; g.connect(w); w.connect(this.echo); } s.start(t, Math.random()); s.stop(t + dur + attack + 0.4);
  }
  bell(n, at = 0, vol = 0.14, dur = 0.9, wet = 0.4) { const f = NOTE(n); this.tone({ f, at, dur, vol, type: 'sine', wet }); this.tone({ f: f * 2.76, at, dur: dur * 0.4, vol: vol * 0.32, wet }); this.tone({ f: f * 5.4, at, dur: dur * 0.18, vol: vol * 0.16 }); }
  brass(n, at = 0, dur = 0.5, vol = 0.1) { for (const d of [-7, 6]) this.tone({ f: NOTE(n), at, dur, vol, type: 'sawtooth', attack: 0.03, curve: 0.5, detune: d, lp: 1500 + n * 18, wet: 0.25 }); }
  thud(at = 0, vol = 0.6, f = 110) { this.tone({ f, to: 34, at, dur: 0.32, vol, type: 'sine', curve: 0.35 }); this.noise({ at, dur: 0.14, vol: vol * 0.5, f: 900, to: 160 }); }
  /** Continuous drill motor while the digger moves. */
  drillStart(power = 0.5) {
    if (!this.ctx || this.loop) return; const c = this.ctx, t = this.t, g = c.createGain(), o = c.createOscillator(), o2 = c.createOscillator(), n = c.createBufferSource(), bp = c.createBiquadFilter(), ng = c.createGain(), lp = c.createBiquadFilter(), lfo = c.createOscillator(), lg = c.createGain();
    o.type = 'sawtooth'; o2.type = 'square'; o.frequency.value = 46; o2.frequency.value = 69.5; n.buffer = this.noiseBuf; n.loop = true; bp.type = 'bandpass'; bp.frequency.value = 520; bp.Q.value = 0.7; ng.gain.value = 0.55; lp.type = 'lowpass'; lp.frequency.value = 420; lfo.type = 'square'; lfo.frequency.value = 17; lg.gain.value = 0.35;
    const am = c.createGain(); am.gain.value = 0.65; lfo.connect(lg); lg.connect(am.gain); o.connect(lp); o2.connect(lp); lp.connect(am); n.connect(bp); bp.connect(ng); ng.connect(am); am.connect(g); g.connect(this.sfx); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(0.13 + 0.12 * power, t + 0.18);
    for (const x of [o, o2, n, lfo]) x.start(); this.loop = { g, o, o2, bp, lfo, lp, nodes: [o, o2, n, lfo] }; this.drillPower(power);
  }
  drillPower(p) { const L = this.loop; if (!L || Math.abs(p - (L.p ?? -1)) < 0.05) return; L.p = p; const t = this.t; L.o.frequency.setTargetAtTime(42 + 60 * p, t, 0.12); L.o2.frequency.setTargetAtTime(63 + 92 * p, t, 0.12); L.bp.frequency.setTargetAtTime(380 + 1500 * p, t, 0.12); L.lfo.frequency.setTargetAtTime(13 + 22 * p, t, 0.12); L.lp.frequency.setTargetAtTime(320 + 900 * p, t, 0.12); }
  drillStop() { const L = this.loop; if (!L) return; this.loop = null; const t = this.t; L.g.gain.cancelScheduledValues(t); L.g.gain.setTargetAtTime(0.0001, t, 0.05); for (const x of L.nodes) x.stop(t + 0.4); }
  play(name, o = {}) {
    if (!this.ctx || this.ctx.state !== 'running') return; const now = this.t; if (now - (this.last[name] || -1) < 0.03) return; this.last[name] = now;
    const s = this;
    switch (name) {
      case 'tap': s.tone({ f: 520, to: 340, dur: 0.06, vol: 0.12, type: 'triangle' }); break;
      case 'type': { const n = Math.min(24, o.n || 0); s.tone({ f: 620 + n * 34 + Math.random() * 60, dur: 0.025, vol: 0.05, type: 'triangle' }); s.noise({ dur: 0.02, vol: 0.05, type: 'highpass', f: 3200 }); break; }
      case 'maybe': s.bell(76, 0, 0.09, 0.3, 0.2); s.bell(81, 0.09, 0.1, 0.45, 0.3); break;
      case 'mark': { const n = [60, 64, 67, 72, 76, 84][o.id || 0]; s.bell(n + 12, 0, 0.13 + (o.id || 0) * 0.015, 0.7, 0.6); s.bell(n + 19, 0.05, 0.07, 0.6, 0.6); s.thud(0, 0.3 + (o.id || 0) * 0.06, 130); s.noise({ dur: 0.18, vol: 0.12, type: 'highpass', f: 2600, wet: 0.3 }); break; }
      case 'coinfly': s.bell(88 + Math.min(10, (o.n || 0) % 11), 0, 0.055, 0.16, 0.1); break;
      case 'deeper': s.noise({ dur: 0.32, vol: 0.16, type: 'bandpass', f: 1600, to: 240, q: 1.4 }); s.tone({ f: 420, to: 130, dur: 0.24, vol: 0.12, type: 'triangle' }); s.thud(0.16, 0.3, 120); break;
      case 'best': [72, 76, 79, 84, 88].forEach((n, i) => s.bell(n, i * 0.06, 0.12, 0.9, 0.5)); s.brass(60, 0, 0.7, 0.06); s.brass(67, 0, 0.7, 0.06); break;
      case 'roll': { const b = 64 + Math.min(7, o.n || 2) * 2; [0, 4, 7].forEach((d, i) => s.bell(b + d, i * 0.055, 0.09, 0.4, 0.3)); break; }
      case 'stamp': s.thud(0, 0.32, 150); s.bell(60 + [0, 4, 7, 12, 16, 19][Math.max(0, o.t || 0)], 0.01, o.t < 0 ? 0 : 0.1, 0.4, 0.3); break;
      case 'open': s.noise({ dur: 0.12, vol: 0.08, type: 'bandpass', f: 600, to: 1800 }); s.tone({ f: 260, to: 420, dur: 0.1, vol: 0.09, type: 'triangle' }); break;
      case 'close': s.tone({ f: 400, to: 230, dur: 0.1, vol: 0.09, type: 'triangle' }); break;
      case 'prompt': s.noise({ dur: 0.18, vol: 0.09, type: 'bandpass', f: 300, to: 1300 }); s.thud(0.1, 0.22, 150); s.bell(72, 0.12, 0.05, 0.4); break;
      case 'wrong': s.tone({ f: 190, to: 120, dur: 0.16, vol: 0.2, type: 'sawtooth', lp: 700 }); s.tone({ f: 170, to: 96, at: 0.09, dur: 0.18, vol: 0.18, type: 'sawtooth', lp: 600 }); break;
      case 'near': s.tone({ f: 330, dur: 0.1, vol: 0.13, type: 'triangle' }); s.tone({ f: 311, at: 0.1, dur: 0.16, vol: 0.13, type: 'triangle' }); break;
      case 'lock': s.noise({ dur: 0.05, vol: 0.3, type: 'highpass', f: 2200 }); s.thud(0.01, 0.4, 170); s.bell(67, 0.03, 0.1, 0.35); break;
      case 'tick': s.tone({ f: 1250, dur: 0.03, vol: 0.09, type: 'square', lp: 2600 }); break;
      case 'tock': s.tone({ f: 1700, dur: 0.04, vol: 0.15, type: 'square', lp: 3400 }); s.tone({ f: 82, dur: 0.12, vol: 0.3 }); break;
      case 'timeup': s.tone({ f: 300, to: 70, dur: 0.6, vol: 0.25, type: 'sawtooth', lp: 900, wet: 0.4 }); s.thud(0.1, 0.4); break;
      case 'suspense': { const d = (o.ms || 1100) / 1000; s.tone({ f: 52, to: 104, dur: d, vol: 0.26, type: 'triangle', attack: d * 0.7, curve: 0.12 }); s.noise({ dur: d, vol: 0.12, type: 'bandpass', f: 180, to: 1500, attack: d * 0.8, curve: 0.08, q: 2 }); for (let i = 0; i < 6; i++) s.tone({ f: 60, at: d * (1 - Math.pow(0.68, i)), dur: 0.09, vol: 0.12 + i * 0.03 }); break; }
      case 'crack': s.noise({ dur: 0.07, vol: 0.28, type: 'highpass', f: 900, to: 2600 }); s.tone({ f: 200 + Math.random() * 90, to: 70, dur: 0.08, vol: 0.18, type: 'triangle' }); break;
      case 'layer': s.noise({ dur: 0.5, vol: 0.22, type: 'lowpass', f: 700, to: 90, wet: 0.5 }); s.bell(55 + (o.index || 0) * 2, 0.02, 0.09, 1.2, 0.8); break;
      case 'impact': { const t = o.tier || 0; s.thud(0, 0.5 + t * 0.09, 120 - t * 9); s.noise({ dur: 0.25 + t * 0.12, vol: 0.2 + t * 0.05, f: 1400, to: 80, wet: 0.35 }); break; }
      case 'miss': s.tone({ f: 233, dur: 0.22, vol: 0.13, type: 'triangle' }); s.tone({ f: 185, to: 160, at: 0.2, dur: 0.45, vol: 0.13, type: 'triangle', wet: 0.3 }); s.noise({ at: 0.05, dur: 0.5, vol: 0.08, f: 500, to: 120 }); break;
      case 'reveal': s.reveal(o.tier || 0); break;
      case 'coin': s.bell(88, 0, 0.09, 0.2, 0.1); s.bell(93, 0.06, 0.1, 0.35, 0.15); break;
      case 'count': s.tone({ f: 1100 + (o.k || 0) * 900, dur: 0.025, vol: 0.05, type: 'square', lp: 3000 }); break;
      case 'buy': [76, 79, 83, 88].forEach((n, i) => s.bell(n, i * 0.07, 0.11, 0.5)); s.noise({ dur: 0.1, vol: 0.14, type: 'highpass', f: 4000 }); break;
      case 'equip': s.noise({ dur: 0.06, vol: 0.18, type: 'bandpass', f: 2400 }); s.bell(74, 0.04, 0.1, 0.3); s.bell(81, 0.1, 0.09, 0.3); break;
      case 'join': s.bell(72, 0, 0.1, 0.3); s.bell(79, 0.08, 0.1, 0.4); break;
      case 'match': [60, 67, 72, 76, 79].forEach((n, i) => s.brass(n, i * 0.08, 0.35, 0.06)); s.thud(0.4, 0.5); break;
      case 'count3': s.tone({ f: 392, dur: 0.16, vol: 0.2, type: 'triangle', wet: 0.2 }); break;
      case 'go': s.brass(67, 0, 0.4, 0.09); s.brass(74, 0, 0.4, 0.08); s.thud(0, 0.5); break;
      case 'rival': s.tone({ f: 620, to: 780, dur: 0.07, vol: 0.09, type: 'triangle' }); break;
      case 'win': [60, 64, 67, 72, 76, 79, 84].forEach((n, i) => { s.brass(n, i * 0.1, 0.5, 0.06); s.bell(n + 12, i * 0.1, 0.07, 0.6); }); s.thud(0.72, 0.7, 90); break;
      case 'lose': [67, 63, 60, 55].forEach((n, i) => s.tone({ f: NOTE(n), at: i * 0.18, dur: 0.4, vol: 0.13, type: 'triangle', wet: 0.4 })); break;
      default: s.tone({ f: 440, dur: 0.05, vol: 0.05 });
    }
  }
  reveal(t) {
    const s = this;
    if (t <= 0) { s.thud(0, 0.35, 140); s.noise({ dur: 0.2, vol: 0.12, f: 700, to: 150 }); s.tone({ f: 294, at: 0.05, dur: 0.12, vol: 0.09, type: 'triangle' }); return; }
    if (t === 1) { s.thud(0, 0.4, 130); s.bell(67, 0.02, 0.13, 0.4); s.bell(71, 0.12, 0.13, 0.5); s.bell(74, 0.22, 0.1, 0.5); return; }
    if (t === 2) { s.thud(0, 0.5, 110); [71, 74, 78, 83, 86].forEach((n, i) => s.bell(n, i * 0.075, 0.12, 0.9, 0.6)); s.noise({ dur: 0.7, vol: 0.05, type: 'highpass', f: 6000, wet: 0.5 }); return; }
    if (t === 3) { s.noise({ dur: 0.12, vol: 0.4, type: 'highpass', f: 1200 }); s.thud(0.02, 0.65, 100); [56, 63, 68, 72, 75, 80].forEach((n, i) => { s.tone({ f: NOTE(n), at: 0.08 + i * 0.05, dur: 1.5, vol: 0.075, type: 'triangle', wet: 0.7 }); s.bell(n + 12, 0.1 + i * 0.07, 0.08, 1.2, 0.7); }); return; }
    if (t === 4) { s.tone({ f: 70, to: 900, dur: 0.5, vol: 0.2, type: 'sawtooth', lp: 1800, attack: 0.3 }); s.noise({ dur: 0.5, vol: 0.2, type: 'bandpass', f: 300, to: 5000, attack: 0.35 }); s.thud(0.5, 0.9, 90); [57, 64, 69, 73, 76, 81].forEach((n, i) => { s.brass(n, 0.5 + i * 0.03, 1.2, 0.05); s.bell(n + 12, 0.55 + i * 0.08, 0.1, 1.4, 0.8); }); for (let i = 0; i < 14; i++) s.bell(81 + [0, 4, 7, 12, 16][i % 5], 1 + i * 0.07, 0.045, 0.5, 0.6); return; }
    // Motherlode
    s.tone({ f: 38, dur: 3.2, vol: 0.5, curve: 0.5 }); s.tone({ f: 60, to: 28, dur: 1.4, vol: 0.6 }); s.noise({ dur: 1.6, vol: 0.4, f: 2200, to: 60, wet: 0.6 }); for (const a of [0, 0.22, 0.44]) s.thud(a, 0.8, 120 - a * 60);
    const fan = [[0.6, [60, 64, 67]], [0.86, [60, 64, 67]], [1.0, [65, 69, 72]], [1.36, [67, 71, 74]], [1.72, [72, 76, 79, 84]]]; for (const [a, ch] of fan) for (const n of ch) s.brass(n, a, a > 1.7 ? 2.2 : 0.3, 0.075); s.thud(1.72, 1, 80);
    for (let i = 0; i < 46; i++) s.bell(72 + [0, 2, 4, 7, 9, 12, 14, 16, 19][(i * 5) % 9], 1.75 + i * 0.062, 0.05 + 0.03 * Math.random(), 0.6, 0.5); s.noise({ at: 1.72, dur: 2.4, vol: 0.09, type: 'highpass', f: 7000, curve: 0.6, wet: 0.4 });
  }
  /** Gentle generative cave music that darkens with depth. */
  sched() {
    const c = this.ctx; if (!c || c.state !== 'running' || !this.musicOn || this.muted) { this.nextBar = 0; return; } if (this.nextBar === 0) this.nextBar = this.t + 0.2;
    while (this.nextBar < this.t + 0.9) {
      const d = this.depth, L = d < 150 ? 0 : d < 1200 ? 1 : d < 3300 ? 2 : d < 5000 ? 3 : 4, roots = [57, 53, 50, 52, 45], scales = [[0, 2, 4, 7, 9], [0, 3, 5, 7, 10], [0, 2, 3, 7, 8], [0, 2, 4, 6, 9, 11], [0, 1, 5, 7, 8]], root = roots[L] + [0, 0, 5, 3][Math.floor(this.bar = (this.bar || 0) + 1) % 4 | 0], sc = scales[L], at = this.nextBar - this.t, bar = 3.2;
      for (const n of [root - 12, root - 5, root + sc[1]]) this.tone({ f: NOTE(n), at, dur: bar * 1.4, vol: 0.055, type: 'triangle', attack: 1.1, curve: 0.35, dest: this.music, lp: 900 });
      for (let i = 0; i < 8; i++) if (Math.random() < (L === 0 ? 0.42 : 0.3)) { const n = root + 12 + sc[Math.floor(Math.random() * sc.length)] + (Math.random() < 0.3 ? 12 : 0); this.tone({ f: NOTE(n), at: at + i * bar / 8 + Math.random() * 0.02, dur: 0.9, vol: 0.04, type: L === 3 ? 'sine' : 'triangle', dest: this.music, wet: 0.35 }); }
      if (L >= 1 && Math.random() < 0.5) this.tone({ f: 1400 + Math.random() * 900, to: 700, at: at + Math.random() * bar, dur: 0.07, vol: 0.03, dest: this.music, wet: 0.9 }); // water drop
      this.nextBar += bar;
    }
  }
}
export const sound = new Sound();
