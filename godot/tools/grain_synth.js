/* grain_synth.js — plays a SOUND MAP patch: grains of real recordings, always in key, blended with a FORGE preset.
 *
 *   const g = new GrainSynth(ctx, { output }); await g.init(); await g.load(patch, bank);   // sound_map.js makes both
 *   g.noteOn(60, 0.8, when); g.noteOff(60, when2); g.bpm = 84; g.setState({ behaviour: 'chop', blend: 0.4 });
 *
 * Behaviours (GrainSynth.BEHAVIOURS):
 *   cloud  many long soft grains from all over the circle, scattered left and right
 *   drift  one recording at a time, read far slower than it was played, sliding into its neighbour on the map
 *   chop   short hits with their own attacks on a sixteenth grid at the song's tempo, a pattern the seed picks and keeps
 *   hum    two-period grains laid down at the note's own rate: the pitch moves, the body of the sound stays (a voice stays that voice)
 *
 * In tune: every grain is re-pitched from the pitch measured AT that place in the recording (sound.cents), not the file's average.
 * No worklet: a voice is rendered in plain JS into short buffers a little ahead of time (GrainVoice.render), so the live
 * player, an OfflineAudioContext and Node run the same samples, on file:// too, and offline renders can run side by side.
 * Same patch + note + seed → the same samples.
 */
(function (root) {
  'use strict';
  const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
  function rng(seed) { let a = (seed >>> 0) || 1; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const BEHAVIOURS = {
    cloud: { name: 'CLOUD', what: 'many soft grains at once, spread wide' },
    drift: { name: 'DRIFT', what: 'one sound at a time, stretched slow, sliding to its neighbour' },
    chop: { name: 'CHOP', what: 'short hits on the beat grid, in a pattern that repeats' },
    hum: { name: 'HUM', what: 'held in place: the pitch moves, the body of the sound stays' },
  };
  const DEFAULTS = { behaviour: 'cloud', size: 1, density: 1, scatter: 0.5, width: 0.7, attack: 0.12, release: 0.9, motion: 'breathe', motionRate: 0.25, motionDepth: 0.4, tone: 1, synth: null, blend: 0, gain: 1, octave: 0 };
  const LEVEL = 0.15;                                 // a held voice's RMS at velocity 1, before the strip: level with the FORGE pads
  const MAX_GRAINS = 40;                              // per voice; the scheduler never asks for more
  const HANN = new Float32Array(2049); for (let i = 0; i <= 2048; i++) HANN[i] = 0.5 - 0.5 * Math.cos(2 * Math.PI * i / 2048);

  // a copy with the top octave taken off, for grains read faster than they were recorded (else they alias)
  function lowpassed(x, fc) {
    const T = 16, h = new Float64Array(2 * T + 1); let s = 0;
    for (let i = -T; i <= T; i++) { const w = 0.5 + 0.5 * Math.cos(Math.PI * i / (T + 1)), v = (i ? Math.sin(2 * Math.PI * fc * i) / (Math.PI * i) : 2 * fc) * w; h[i + T] = v; s += v; }
    const y = new Float32Array(x.length); for (let i = 0; i < x.length; i++) { let a = 0; for (let k = -T; k <= T; k++) { const j = i + k; if (j >= 0 && j < x.length) a += x[j] * h[k + T]; } y[i] = a / s; } return y;
  }
  // slices from SoundMap.Bank.slices() → what a voice reads: level-matched, no DC, edges safe to read past
  function prepare(slices) {
    return slices.filter(s => s.pcm && s.pcm.length > 256).map(s => {
      const n = s.pcm.length, x = new Float32Array(n + 8); let dc = 0; for (let i = 0; i < n; i++) dc += s.pcm[i]; dc /= n;
      let e = 0; for (let i = 0; i < n; i++) { x[i + 4] = s.pcm[i] - dc; e += x[i + 4] * x[i + 4]; }
      const g = clamp(1 / (Math.sqrt(e / n) || 1), 0, 400); for (let i = 0; i < x.length; i++) x[i] *= g;    // RMS 1
      return { id: s.id, x, n, sr: s.sr, midi: s.midi, cents: s.cents || [0], px: s.x ?? 0.5, py: s.y ?? 0.5, c: s.c || 0, q: s.purity ?? 0.95, lp: null, lp2: null };
    });
  }
  const pcmFor = (s, rate) => (rate <= 1.3 ? s.x : rate <= 2.6 ? s.lp || (s.lp = lowpassed(s.x, 0.21)) : s.lp2 || (s.lp2 = lowpassed(s.x, 0.11)));

  // ── one note ─────────────────────────────────────────────────────
  class GrainVoice {
    // p: the patch's settings (live object: changes are heard from the next grain on) · set: prepare()d slices
    constructor({ set, p, circles, note, vel = 0.8, sr = 44100, bpm = 90, seed = 1, clock = 0 }) {
      this.set = set; this.p = p; this.circles = circles && circles.length ? circles : [{ x: 0.5, y: 0.5, r: 0.5 }]; this.note = note + 12 * (p.octave || 0); this.vel = vel; this.sr = sr; this.bpm = bpm;
      this.R = rng(Math.imul(seed ^ (note * 2654435761), 1597334677)); this.at = 0; this.next = 0; this.g = []; this.cur = null; this.bend = 0; this.clock = clock; this.ph = this.R();
      // the chop pattern belongs to the seed, not the note, so a chord's notes lock together
      const Q = rng(seed ^ 0x51ed270b); this.pat = Array.from({ length: 16 }, (_, i) => ({ on: Q(), acc: (i % 4 === 0 ? 1 : i % 2 === 0 ? 0.72 : 0.55) * (0.85 + 0.3 * Q()), pick: Q(), oct: Q(), len: Q() }));
    }
    // where each circle is now: still, breathing with the tempo, wandering, or along a path he drew
    centre(k, t) {
      const c = this.circles[k] || this.circles[0], p = this.p, d = p.motion === 'still' ? 0 : p.motionDepth, w = 2 * Math.PI * (this.bpm / 240) * p.motionRate * t + 2.1 * k + 6.283 * this.ph * (p.motion === 'wander' ? 1 : 0);
      if (p.motion === 'path' && p.path && p.path.length > 1) { const P = p.path, T = P[P.length - 1][0] || 1, u = (t * Math.max(0.05, p.motionRate * 4)) % T; let i = 1; while (i < P.length - 1 && P[i][0] < u) i++; const a = P[i - 1], b = P[i], f = clamp((u - a[0]) / Math.max(1e-6, b[0] - a[0]), 0, 1); return { x: a[1] + (b[1] - a[1]) * f, y: a[2] + (b[2] - a[2]) * f, r: c.r }; }
      if (p.motion === 'wander') return { x: c.x + c.r * d * 0.9 * Math.sin(w), y: c.y + c.r * d * 0.9 * Math.sin(w * 0.618 + 1.3), r: c.r };
      return { x: c.x, y: c.y, r: c.r * (1 - 0.65 * d * (0.5 + 0.5 * Math.sin(w))) };
    }
    // a sound for this note: near the circle's middle, and not carried too far from its own pitch
    pick(t, u) {
      const S = this.set, held = this.p.behaviour === 'hum' || this.p.behaviour === 'drift'; let tot = 0; const W = this._w || (this._w = new Float64Array(S.length)), cs = this.circles.map((_, k) => this.centre(k, t));
      for (let i = 0; i < S.length; i++) { const s = S[i], c = cs[s.c] || cs[0], d = Math.hypot(s.px - c.x, s.py - c.y) / Math.max(0.02, c.r), st = this.note - s.midi, far = st > 0 ? st / 9 : st / 13; W[i] = (0.02 + Math.exp(-d * d * 2.2)) * Math.exp(-far * far) * (held ? Math.pow(s.q, 7) : 1); tot += W[i]; }
      if (!(tot > 1e-12)) { let b = 0; for (let i = 1; i < S.length; i++) if (Math.abs(this.note - S[i].midi) < Math.abs(this.note - S[b].midi)) b = i; return S[b]; }
      let x = u * tot; for (let i = 0; i < S.length; i++) if ((x -= W[i]) <= 0) return S[i]; return S[S.length - 1];
    }
    ratio(s, pos) { const c = s.cents, f = clamp(pos / s.sr / 0.05, 0, c.length - 1), i = Math.floor(f), a = c[i], b = c[Math.min(i + 1, c.length - 1)]; return Math.pow(2, (this.note + this.bend - s.midi - (a + (b - a) * (f - i)) / 100) / 12); }
    // the place near `pos` whose wave lines up with what the last grain is playing (else two overlapping copies cancel)
    align(s, pos, rate, last, startAt) {
      if (!last || last.dead) return pos;
      const step = s.sr / this.sr, per = s.sr / (440 * Math.pow(2, (s.midi - 69) / 12)), N = 96, inc = Math.max(1, per * 1.5 / N), a = [], b0 = last.pos + (startAt - last.start) * last.rate;
      if (b0 < 0 || b0 + per * 1.5 * last.rate / (rate * step || 1) >= last.s.n - 4) return pos;
      const LX = last.x, SX = s.x; for (let i = 0; i < N; i++) { const q = b0 + i * inc * (last.rate / (rate * step)); const j = q | 0, f = q - j; a.push(LX[j + 4] + (LX[j + 5] - LX[j + 4]) * f); }
      let best = -1e9, bp = pos, c0 = -1e9, up = false, cl = 0, cr = 0; const hop = Math.max(0.5, per / 48);
      for (let o = -per / 2; o < per / 2; o += hop) { const q0 = pos + o; if (q0 < 0 || q0 + N * inc >= s.n) continue; let c = 0, e = 1e-9; for (let i = 0; i < N; i++) { const q = q0 + i * inc, j = q | 0, v = SX[j + 4] + (SX[j + 5] - SX[j + 4]) * (q - j); c += a[i] * v; e += v * v; } c /= Math.sqrt(e); if (up) { cr = c; up = false; } if (c > best) { best = c; bp = q0; cl = c0; cr = -1e9; up = true; } c0 = c; }
      if (cl > -1e8 && cr > -1e8) { const q = cl - 2 * best + cr; if (q < 0) bp += hop * clamp((cl - cr) / (2 * q), -0.5, 0.5); }   // between two tries: a steady error here would be heard as a wrong pitch
      return bp;
    }
    add(s, o) {                                       // o: start (frames, may be fractional), len (frames), pos (source frames), rate (source frames per frame), gain, pan, shape
      if (this.g.length >= MAX_GRAINS) return null;
      const room = s.n - 2 - o.pos, len = Math.min(o.len, room / o.rate); if (len < 24) return null;
      const w = this.p.width, pan = clamp(o.pan * w, -1, 1) * Math.PI / 4 + Math.PI / 4;
      const g = { s, x: pcmFor(s, o.rate * this.sr / s.sr), start: o.start, end: o.start + len, len, pos: o.pos, rate: o.rate, l: o.gain * Math.cos(pan) * Math.SQRT2, r: o.gain * Math.sin(pan) * Math.SQRT2, shape: o.shape || 0, fade: Math.min(len * 0.45, o.fade || 0), dead: false };
      this.g.push(g); return g;
    }
    // lay down every grain that starts before frame `to`
    schedule(to) {
      const p = this.p, R = this.R, sr = this.sr, S = this.set; if (!S.length) { this.next = to; return; }
      while (this.next < to) {
        const at = this.next, t = at / sr + this.clock;
        if (p.behaviour === 'chop') {
          const step = 60 / this.bpm / 4 * sr, i = Math.round(at / step), q = this.pat[i % 16], hot = clamp(0.28 + 0.34 * p.density, 0.1, 1);
          this.next = (i + 1) * step;
          if (i % 16 !== 0 && q.on > hot) continue;
          const s = this.pick(t, (q.pick + p.scatter * 0.35 * (R() - 0.5) + 1) % 1), up = q.oct > 0.86 && this.note < 74 ? 2 : 1, len = step * (0.7 + 1.5 * q.len) * clamp(p.size, 0.3, 3);
          const pos = Math.floor(R() * p.scatter * Math.max(0, s.n * 0.5 - len)), rate = this.ratio(s, pos + len / 2) * up * s.sr / sr;
          this.add(s, { start: at, len, pos, rate, gain: 1.25 * q.acc, pan: (i % 2 ? 1 : -1) * (0.3 + 0.7 * q.len), shape: 1, fade: 0.003 * sr });
        } else if (p.behaviour === 'hum') {
          let c = this.cur;
          if (!c || c.until <= at) { const s = this.pick(t, R()); c = this.cur = { s, pos: s.n * (0.25 + 0.35 * R()), dir: R() < 0.5 ? -1 : 1, until: at + sr * (2.5 + 3 * R()) / Math.max(0.3, p.density), from: this.cur, at, pan: (R() * 2 - 1) * 0.8, last: null }; if (c.from) c.from.from = null; }
          const f = 440 * Math.pow(2, (this.note + this.bend - 69) / 12), T = sr / f;
          const lay = (h, g) => {
            const s = h.s, ratio = this.ratio(s, h.pos), far = ratio > 2 ? ratio / 2 : ratio < 0.5 ? ratio * 2 : 1, read = clamp(Math.pow(ratio / far, clamp(1.2 - p.size, 0, 1) * 0.6), 0.5, 2.2) * far * s.sr / sr, per = s.sr / (440 * Math.pow(2, (s.midi - 69) / 12)), len = Math.max(2 * T, 2 * per / read * 0.98);
            h.pos += h.dir * T * 0.06 * (0.4 + p.scatter); const hi = s.n - len * read - 4; if (h.pos < 8) { h.pos = 8; h.dir = 1; } else if (h.pos > hi) { h.pos = Math.max(8, hi); h.dir = -1; }
            const pos = clamp(this.align(s, h.pos, read, h.last ? Object.assign({}, h.last, { start: h.last.start + T, dead: false }) : null, at), 0, Math.max(0, hi));
            h.last = this.add(s, { start: at, len, pos, rate: read, gain: g * Math.sqrt(2 * T / len), pan: h.pan }) || h.last;
          };
          const x = c.from ? clamp((at - c.at) / (0.5 * sr), 0, 1) : 1; lay(c, Math.sin(x * Math.PI / 2)); if (c.from) { if (x >= 1) c.from = null; else lay(c.from, Math.cos(x * Math.PI / 2)); }
          this.next = at + T;
        } else if (p.behaviour === 'drift') {
          let c = this.cur; const len = Math.round(clamp(0.16 * p.size, 0.05, 0.6) * sr), hop = len / 3;      // three deep: two deep flutters by 5 dB at the grain rate wherever the overlap doesn't line up exactly
          if (!c || at >= c.until) { const s = this.pick(t, R()), slow = 0.1 + 0.25 * p.scatter; c = { s, pos: Math.max(4, s.n * 0.04 + R() * p.scatter * s.n * 0.25), v: slow, until: at + sr * (1.8 + 2.6 * R()) / clamp(p.density, 0.3, 3), pan: (R() * 2 - 1) * 0.9, last: null, from: this.cur, at }; if (c.from) c.from.from = null; this.cur = c; }
          const lay = (h, g) => {
            const s = h.s; let rate = this.ratio(s, h.pos + len * 0.5) * s.sr / sr; const need = len * rate; if (h.pos + need > s.n - 4) { h.v = -Math.abs(h.v); h.pos = Math.max(4, s.n - 5 - need); } if (h.pos < 4) { h.v = Math.abs(h.v); h.pos = 4; }
            const pos = clamp(this.align(s, h.pos, rate, h.last, at), 0, Math.max(0, s.n - 4 - need));
            h.last = this.add(s, { start: at, len, pos, rate, gain: g * 0.72, pan: h.pan }) || h.last; h.pos += hop * h.v * s.sr / sr;
          };
          const x = c.from ? clamp((at - c.at) / (0.9 * sr), 0, 1) : 1; lay(c, Math.sin(x * Math.PI / 2)); if (c.from) { if (x >= 1) c.from = null; else lay(c.from, Math.cos(x * Math.PI / 2)); }
          this.next = at + hop;
        } else {                                       // cloud
          const len = clamp(0.24 * p.size, 0.03, 1.2) * (0.75 + 0.5 * R()), over = clamp(6 * p.density, 1.2, 16), s = this.pick(t, R()), n = Math.round(len * sr);
          const rate0 = this.ratio(s, s.n / 2) * s.sr / sr, span = Math.max(0, s.n - 6 - n * rate0), pos = 3 + span * (p.scatter >= 0.999 ? R() : clamp(0.45 + (R() - 0.5) * 2 * p.scatter * 0.55, 0, 1)), rate = this.ratio(s, pos + n * rate0 / 2) * s.sr / sr;
          this.add(s, { start: at, len: n, pos, rate, gain: 1.63 / Math.sqrt(over), pan: R() * 2 - 1 });
          this.next = at + len / over * sr * (0.6 + 0.8 * R());
        }
      }
    }
    // add the next n frames into l, r (from offset o). The envelope is the device's (a gain node), not in here
    render(l, r, n, o = 0) { for (let i = 0; i < n; i += 1024) this._render(l, r, Math.min(1024, n - i), o + i); }
    _render(l, r, n, o) {
      const a = this.at, b = a + n; this.schedule(b); const G = this.g, amp = LEVEL * Math.pow(Math.max(0.01, this.vel), 0.45) * this.p.gain; let live = 0;
      for (const g of G) {
        if (g.start < b && g.end > a) {
          const x = g.x, i0 = Math.max(0, Math.ceil(g.start - a)), i1 = Math.min(n, Math.ceil(g.end - a)), k = 2048 / g.len, L = g.l * amp, Rr = g.r * amp, top = g.s.n + 2; let q = a + i0 - g.start, f = g.pos + q * g.rate;
          for (let i = i0; i < i1; i++, q++, f += g.rate) {
            const j = f | 0, t = f - j; if (j > top) break;
            const p0 = x[j + 3], p1 = x[j + 4], p2 = x[j + 5], p3 = x[j + 6];
            const v = p1 + 0.5 * t * (p2 - p0 + t * (2 * p0 - 5 * p1 + 4 * p2 - p3 + t * (3 * (p1 - p2) + p3 - p0)));
            let w; if (g.shape) { const e = g.len - q; w = Math.exp(-3.2 * q / g.len); if (q < g.fade) w *= 0.5 - 0.5 * Math.cos(Math.PI * q / g.fade); const z = g.len * 0.2; if (e < z) w *= 0.5 - 0.5 * Math.cos(Math.PI * Math.max(0, e) / z); }
            else { const h = q * k, hi = h | 0; w = HANN[hi] + (HANN[Math.min(2048, hi + 1)] - HANN[hi]) * (h - hi); }
            l[o + i] += v * w * L; r[o + i] += v * w * Rr;
          }
        }
        if (g.end > b) G[live++] = g; else g.dead = true;
      }
      G.length = live; this.at = b;
    }
  }

  // ── the instrument ───────────────────────────────────────────────
  const AHEAD = 0.26, BLOCK = 2048;
  class GrainSynth {
    constructor(ctx, { output, maxVoices = 14, seed = 1, forge, light = false } = {}) {
      this.ctx = ctx; this.max = maxVoices; this.seed = seed; this.light = light; this.forgeOpts = forge || {}; this.offline = typeof ctx.startRendering === 'function';
      this.output = ctx.createGain(); this.tone = ctx.createBiquadFilter(); this.tone.type = 'lowpass'; this.tone.Q.value = -3; this.grainBus = ctx.createGain(); this.synthBus = ctx.createGain(); this.grainBus.connect(this.tone); this.tone.connect(this.output); this.synthBus.connect(this.output); this.output.connect(output || ctx.destination);
      this.params = Object.assign({}, DEFAULTS); this.patch = null; this.set = []; this.voices = []; this.bpm = 90; this.count = 0; this.t0 = 0; this.inner = null; this.bend = 0; this.stat = { grains: 0, late: 0, cost: 0 };
    }
    async init() {}
    // patch: SoundMap.makePatch's object. bank: anything with slices(patch, ctx) (or pass the slices themselves)
    async load(patch, bank) {
      this.patch = patch; const sl = Array.isArray(bank) ? bank : await bank.slices(patch, this.ctx); this.missing = patch.sounds ? patch.sounds.length - sl.length : 0; this.set = prepare(sl);
      if (!this.set.length) throw new Error('no recordings for "' + (patch.name || patch.id) + '" on this machine');
      const st = {}; for (const k of [...Object.keys(DEFAULTS), 'path']) if (patch[k] !== undefined) st[k] = patch[k]; await this.setState(st); return this;
    }
    getState() { return Object.assign({}, this.params); }
    async setState(s) {
      s = s || {}; const old = this.params.synth; Object.assign(this.params, s); const p = this.params, now = this.ctx.currentTime;
      this.tone.frequency.setTargetAtTime(Math.min(this.ctx.sampleRate * 0.46, 500 * Math.pow(40, clamp(p.tone, 0, 1))), now, 0.02);
      const b = p.synth ? clamp(p.blend, 0, 1) : 0; this.grainBus.gain.setTargetAtTime(Math.cos(b * Math.PI / 2), now, 0.02); this.synthBus.gain.setTargetAtTime(Math.sin(b * Math.PI / 2) * 0.9, now, 0.02);
      if (this.offline) { this.grainBus.gain.value = Math.cos(b * Math.PI / 2); this.synthBus.gain.value = Math.sin(b * Math.PI / 2) * 0.9; }
      if (p.synth !== old || (p.synth && !this.inner)) {
        if (this.inner) { try { this.inner.dispose(); } catch (e) {} this.inner = null; }
        if (p.synth && typeof root.ForgeSynth === 'function') { const f = new root.ForgeSynth(this.ctx, Object.assign({ output: this.synthBus, maxVoices: Math.min(12, this.max), light: this.light }, this.forgeOpts)); this.inner = f; await f.init(); try { f.loadPreset(p.synth); } catch (e) { this.inner = null; } }
      }
    }
    syncAt(t) { this.t0 = t; }
    _voice(n, v, when) {
      const env = this.ctx.createGain(); env.gain.value = 0; env.connect(this.grainBus);
      const V = { n, when, env, off: null, till: null, frame: Math.round(when * this.ctx.sampleRate), src: new Set(), core: new GrainVoice({ set: this.set, p: this.params, circles: this.patch && this.patch.circles, note: n, vel: Math.pow(clamp(v, 0, 1), 1.3), sr: this.ctx.sampleRate, bpm: this.bpm, seed: (this.seed * 7919 + (this.params.behaviour === 'chop' ? 0 : this.count)) >>> 0, clock: when - this.t0 }) };
      V.core.bend = this.bend; this.count++; return V;
    }
    _env(V, off) {                                     // the whole envelope when both ends are known; the attack alone when not
      const g = V.env.gain, a = Math.max(0.004, this.params.attack), r = Math.max(0.02, this.params.release), t = V.when;
      if (off === undefined) { g.setValueAtTime(0, t); g.linearRampToValueAtTime(1, t + a); return; }
      const top = clamp((off - t) / a, 0.02, 1); g.setValueAtTime(0, t); g.linearRampToValueAtTime(top, Math.min(t + a, off)); if (t + a < off) g.setValueAtTime(1, off);
      g.setTargetAtTime(0, off, r / 4.5); g.setValueAtTime(top * Math.exp(-4.5), off + r); g.linearRampToValueAtTime(0, off + r + 0.02);
    }
    _chunk(V, frames) {
      const c = this.ctx, b = c.createBuffer(2, frames, c.sampleRate), l = b.getChannelData(0), r = b.getChannelData(1); V.core.render(l, r, frames);
      const s = c.createBufferSource(); s.buffer = b; s.connect(V.env); s.start(V.frame / c.sampleRate); V.src.add(s); s.onended = () => { V.src.delete(s); try { s.disconnect(); } catch (e) {} }; V.frame += frames; this.stat.grains = V.core.g.length;
    }
    noteOn(n, v = 0.8, when = this.ctx.currentTime) {
      if (this.inner) this.inner.noteOn(n, v, when);
      if (!this.set.length) return;
      if (this.offline) { (this.pend || (this.pend = [])).push({ n, v, when }); return; }
      const now = this.ctx.currentTime, t = Math.max(when, now + 0.006), same = this.voices.find(V => V.n === n && V.off === null); if (same) this._release(same, t);
      const held = this.voices.filter(V => !V.cut); if (held.length >= this.max) this._cut(held.sort((a, b) => (a.off === null) - (b.off === null) || a.when - b.when)[0], now);
      const V = this._voice(n, v, t); this.voices.push(V); this._env(V); this._pump(); if (!this.timer) this.timer = setInterval(() => this._pump(), 35);
    }
    noteOff(n, when = this.ctx.currentTime) {
      if (this.inner) this.inner.noteOff(n, when);
      if (this.offline) {
        const P = this.pend || [], i = P.findIndex(q => q.n === n); if (i < 0) return; const q = P.splice(i, 1)[0], V = this._voice(q.n, q.v, q.when), off = Math.max(q.when + 0.01, when);
        this._env(V, off); this._chunk(V, Math.ceil((off - q.when + Math.max(0.02, this.params.release) + 0.03) * this.ctx.sampleRate)); return;
      }
      const V = this.voices.find(q => q.n === n && q.off === null); if (V) this._release(V, Math.max(when, this.ctx.currentTime));
    }
    _release(V, off) {
      const g = V.env.gain, now = this.ctx.currentTime, a = Math.max(0.004, this.params.attack), r = Math.max(0.02, this.params.release), at = t => clamp((t - V.when) / a, 0, 1);
      off = Math.max(off, now); g.cancelScheduledValues(now); g.setValueAtTime(at(now), now); if (off > now + 0.001) g.linearRampToValueAtTime(at(off), off);
      g.setTargetAtTime(0, off, r / 4.5); g.setValueAtTime(at(off) * Math.exp(-4.5), off + r); g.linearRampToValueAtTime(0, off + r + 0.02); V.off = off; V.till = off + r + 0.04;
    }
    _cut(V, now) { V.cut = true; const g = V.env.gain; if (g.cancelAndHoldAtTime) g.cancelAndHoldAtTime(now); else { g.cancelScheduledValues(now); } g.setTargetAtTime(0, now, 0.008); V.off = V.off ?? now; V.till = now + 0.06; }
    _pump() {
      const now = this.ctx.currentTime, sr = this.ctx.sampleRate, t0 = typeof performance !== 'undefined' ? performance.now() : 0;
      for (let i = this.voices.length - 1; i >= 0; i--) {
        const V = this.voices[i];
        if (V.till !== null && now > V.till) { for (const s of V.src) { try { s.stop(); } catch (e) {} } V.env.disconnect(); this.voices.splice(i, 1); continue; }
        if (V.frame / sr < now) { const skip = Math.ceil((now + 0.004) * sr) - V.frame; if (V.core.at > 0) this.stat.late++; V.frame += skip; }    // fell behind (a blocked page): go on from here rather than pile up
        while (V.frame / sr < now + AHEAD && (V.till === null || V.frame / sr < V.till)) this._chunk(V, BLOCK);
      }
      this.stat.cost = 0.9 * this.stat.cost + 0.1 * ((typeof performance !== 'undefined' ? performance.now() : 0) - t0) / 35;
      if (!this.voices.length && this.timer) { clearInterval(this.timer); this.timer = null; }
    }
    // a render that never sends a note's end still hears it (the DAW always does)
    flush() { if (this.offline && this.pend && this.inner && this.inner.flush) return this.inner.flush(); }
    allOff(when = this.ctx.currentTime) { if (this.inner) this.inner.allOff(when); if (this.offline) { for (const q of (this.pend || []).slice()) this.noteOff(q.n, Math.max(when, q.when + 0.05)); return; } for (const V of this.voices) if (V.off === null) this._release(V, when); }
    cc(num, v) { if (num === 1) this.params.motionDepth = v > 1 ? v / 127 : v; else if (num === 74) this.setState({ tone: v > 1 ? v / 127 : v }); }
    pitchBend(v) { this.bend = 2 * v; for (const V of this.voices) V.core.bend = this.bend; if (this.inner && this.inner.pitchBend) this.inner.pitchBend(v); }
    dispose() { if (this.timer) clearInterval(this.timer); this.timer = null; for (const V of this.voices) for (const s of V.src) { try { s.stop(); } catch (e) {} } this.voices = []; if (this.inner) { try { this.inner.dispose(); } catch (e) {} } this.output.disconnect(); }
  }
  GrainSynth.BEHAVIOURS = BEHAVIOURS; GrainSynth.DEFAULTS = DEFAULTS; GrainSynth.Voice = GrainVoice; GrainSynth.prepare = prepare; GrainSynth.LEVEL = LEVEL;
  root.GrainSynth = GrainSynth;
  if (typeof module !== 'undefined' && module.exports) module.exports = GrainSynth;
})(typeof window !== 'undefined' ? window : globalThis);
