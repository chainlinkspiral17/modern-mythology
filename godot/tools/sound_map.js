/* sound_map.js — recordings → a map of playable sounds, similar ones close together.
 *
 *   SoundMap.analyze(mono, sampleRate, { source, maxPerSource }) → { sounds: [...], left: [{ t0, t1, why }], seconds }
 *     finds the stretches of a recording that hold ONE steady note and measures each. A full mix is not thrown away
 *     whole: its solo moments are kept, the rest (chords, drums, noise, near silence) is listed in `left` with the reason.
 *     sound: { id, source, t0, t1, midi (fractional), cents (its pitch every 50 ms, against midi), clarity, purity, rms, bright (Hz),
 *              noise 0–1, attack (s), decay (dB/s), timbre [18] }
 *   SoundMap.layout(sounds, { seed }) → sets x, y (0–1) on every sound. A small t-SNE on what they sound like (never on
 *     their file or name), turned so that dark → bright runs left → right and pure → rough runs bottom → top. Same input, same map.
 *   SoundMap.inCircle(sounds, { x, y, r }) · SoundMap.makePatch({ id, name, circles, sounds, … }) → a patch: the sounds
 *     under the circles with their places, so a later map with more sounds on it never changes an older patch.
 *   SoundMap.Bank — the map and patches on disk (resources/music/sound_map/), and the audio behind them: read from the game
 *     folder, from the page's own drop, or from slices kept in the browser. Nothing here goes to the network.
 *
 * Pure functions above Bank: they run in a page, a worker and Node alike. Our own code throughout.
 */
(function (F, root) { F(root); root.SoundMap._src = '(' + F + ')(self)'; if (typeof module !== 'undefined' && module.exports) module.exports = root.SoundMap; })(function (root) {
  'use strict';
  const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
  const hz2midi = f => 69 + 12 * Math.log2(f / 440), midi2hz = m => 440 * Math.pow(2, (m - 69) / 12);
  const median = a => { if (!a.length) return 0; const s = Float64Array.from(a).sort(), h = s.length >> 1; return s.length % 2 ? s[h] : (s[h - 1] + s[h]) / 2; };
  function hash(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  function rng(seed) { let a = (seed >>> 0) || 1; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

  // ── FFT (radix 2, in place) ──────────────────────────────────────
  const plans = new Map();
  function plan(n) {
    let p = plans.get(n); if (p) return p;
    const cos = new Float64Array(n / 2), sin = new Float64Array(n / 2), rev = new Uint32Array(n), bits = Math.log2(n);
    for (let i = 0; i < n / 2; i++) { cos[i] = Math.cos(2 * Math.PI * i / n); sin[i] = Math.sin(2 * Math.PI * i / n); }
    for (let i = 0; i < n; i++) { let r = 0; for (let b = 0; b < bits; b++) r |= ((i >> b) & 1) << (bits - 1 - b); rev[i] = r; }
    p = { cos, sin, rev }; plans.set(n, p); return p;
  }
  function fft(re, im) {
    const n = re.length, { cos, sin, rev } = plan(n);
    for (let i = 0; i < n; i++) { const j = rev[i]; if (j > i) { let t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; } }
    for (let size = 2; size <= n; size <<= 1) {
      const half = size >> 1, step = n / size;
      for (let i = 0; i < n; i += size) for (let j = i, k = 0; j < i + half; j++, k += step) {
        const l = j + half, tr = re[l] * cos[k] + im[l] * sin[k], ti = im[l] * cos[k] - re[l] * sin[k];
        re[l] = re[j] - tr; im[l] = im[j] - ti; re[j] += tr; im[j] += ti;
      }
    }
  }
  // half-rate copy for the pitch search (a short windowed-sinc low-pass first)
  function halve(x) {
    const T = 15, h = new Float64Array(2 * T + 1); let s = 0;
    for (let i = -T; i <= T; i++) { const w = 0.5 + 0.5 * Math.cos(Math.PI * i / (T + 1)), v = (i ? Math.sin(Math.PI * i * 0.45) / (Math.PI * i) : 0.45) * w; h[i + T] = v; s += v; }
    const n = x.length >> 1, y = new Float32Array(n);
    for (let i = 0; i < n; i++) { let a = 0; const c = 2 * i; for (let k = -T; k <= T; k++) { const j = c + k; if (j >= 0 && j < x.length) a += x[j] * h[k + T]; } y[i] = a / s; }
    return y;
  }

  // ── pitch (YIN, its difference function by FFT) ──────────────────
  const FMIN = 48, FMAX = 1600;
  function pitchTrack(y, sr) {
    const W = 1024, N = 4096, hop = Math.round(sr * 0.0232), lagMax = Math.min(W - 2, Math.ceil(sr / FMIN)), lagMin = Math.max(2, Math.floor(sr / FMAX));
    const n = Math.max(0, Math.floor((y.length - 2 * W) / hop) + 1), f0 = new Float32Array(n), clar = new Float32Array(n), rms = new Float32Array(n);
    const ar = new Float64Array(N), ai = new Float64Array(N), br = new Float64Array(N), bi = new Float64Array(N), d = new Float64Array(lagMax + 2), cum = new Float64Array(2 * W + 1);
    for (let f = 0; f < n; f++) {
      const o = f * hop; let e = 0;
      ar.fill(0); ai.fill(0); br.fill(0); bi.fill(0);
      for (let i = 0; i < 2 * W; i++) { const v = y[o + i]; br[i] = v; cum[i + 1] = cum[i] + v * v; if (i < W) ar[i] = v; }
      e = cum[2 * W]; rms[f] = Math.sqrt(e / (2 * W));
      if (rms[f] < 1e-4) continue;
      fft(ar, ai); fft(br, bi);                                 // correlation of the first W samples against 2W
      for (let i = 0; i < N; i++) { const r = ar[i] * br[i] + ai[i] * bi[i], m = ar[i] * bi[i] - ai[i] * br[i]; ar[i] = r; ai[i] = -m; }
      fft(ar, ai);
      const e0 = cum[W]; let run = 0, best = -1;
      d[0] = 1;
      for (let L = 1; L <= lagMax + 1; L++) { const df = e0 + (cum[L + W] - cum[L]) - 2 * ar[L] / N; run += df; d[L] = run > 0 ? df * L / run : 1; }
      for (let L = lagMin; L <= lagMax; L++) if (d[L] < 0.14) { while (L + 1 <= lagMax && d[L + 1] < d[L]) L++; best = L; break; }
      if (best < 0) { let m = 1e9; for (let L = lagMin; L <= lagMax; L++) if (d[L] < m) { m = d[L]; best = L; } }
      const a = d[best - 1], b = d[best], c = d[best + 1], q = a - 2 * b + c, off = q > 1e-12 ? clamp((a - c) / (2 * q), -1, 1) : 0;
      f0[f] = sr / (best + off); clar[f] = clamp(1 - b, 0, 1);
    }
    return { f0, clar, rms, hop: hop / sr, win: 2 * W / sr, n };
  }

  // ── one candidate stretch, measured ──────────────────────────────
  const MEL = 18, SPEC = 8192;
  let melBank = null, melSr = 0;
  function mel(sr) {
    if (melBank && melSr === sr) return melBank;
    const m = f => 2595 * Math.log10(1 + f / 700), im = x => 700 * (Math.pow(10, x / 2595) - 1), lo = m(60), hi = m(Math.min(11000, sr / 2)), P = [];
    for (let i = 0; i < MEL + 2; i++) P.push(im(lo + (hi - lo) * i / (MEL + 1)) * SPEC / sr);
    melBank = []; for (let i = 0; i < MEL; i++) melBank.push([P[i], P[i + 1], P[i + 2]]);
    melSr = sr; return melBank;
  }
  // average power spectrum of x[a, b)
  function spectrum(x, a, b) {
    const N = SPEC, P = new Float64Array(N / 2), re = new Float64Array(N), im = new Float64Array(N), len = b - a, frames = Math.max(1, Math.min(6, Math.floor((len - N) / (N / 2)) + 1));
    for (let f = 0; f < frames; f++) {
      const o = a + (frames > 1 ? Math.floor((len - N) * f / (frames - 1)) : Math.max(0, (len - N) >> 1)), w = Math.min(N, len);
      re.fill(0); im.fill(0);
      for (let i = 0; i < w; i++) re[i] = (x[o + i] || 0) * (0.5 - 0.5 * Math.cos(2 * Math.PI * i / w));
      fft(re, im); for (let i = 0; i < N / 2; i++) P[i] += (re[i] * re[i] + im[i] * im[i]) / frames;
    }
    return P;
  }
  // how much of the sound sits on the harmonics of f0 (0 = no more than chance, 1 = all of it), and those harmonics' levels
  function harmonics(P, sr, f0, halfBins = 3) {
    const bin = sr / SPEC, top = Math.min(P.length - 1, Math.floor(6000 / bin)), lo = Math.max(1, Math.floor(45 / bin));
    let tot = 0, on = 0, cover = 0; const H = [];
    const mark = new Uint8Array(top + 1);
    for (let i = lo; i <= top; i++) tot += P[i];
    for (let k = 1; k * f0 < 6000 && k <= 60; k++) {
      const w = Math.max(halfBins, k * f0 * 0.012 / bin), c = k * f0 / bin; let s = 0;
      for (let i = Math.max(lo, Math.ceil(c - w)); i <= Math.min(top, Math.floor(c + w)); i++) { s += P[i]; if (!mark[i]) { mark[i] = 1; on += P[i]; cover++; } }
      if (k <= 12) H.push(s);
    }
    const ch = Math.min(0.9, cover / (top - lo + 1)), r = tot > 0 ? on / tot : 0;
    return { purity: clamp((r - ch) / (1 - ch), 0, 1), H, tot };
  }
  function analyze(x, sr, { source = 'sound', maxPerSource = 28, minLen = 0.28, maxLen = 3.6 } = {}) {
    const half = halve(x), tr = pitchTrack(half, sr / 2), sounds = [], left = [];
    let peakRms = 0; for (const r of tr.rms) if (r > peakRms) peakRms = r;
    const quiet = Math.max(0.0012, peakRms * 0.02), at = f => f * tr.hop;
    // runs of clear, steady pitch
    const runs = []; let s = -1, ref = 0, hist = [];
    const close = e => { if (s >= 0) runs.push([s, e]); s = -1; hist = []; };
    for (let f = 0; f < tr.n; f++) {
      const ok = tr.clar[f] > 0.8 && tr.rms[f] > quiet, m = ok ? hz2midi(tr.f0[f]) : 0;
      if (!ok) { close(f); continue; }
      if (s >= 0 && Math.abs(m - ref) > 0.45) close(f);
      if (s < 0) s = f;
      hist.push(m); if (hist.length > 12) hist.shift(); ref = median(hist);
    }
    close(tr.n);
    const why = { chord: 'chord or mix', short: 'too short', edge: 'pitch moves' };
    const cand = [];
    for (const [a, b] of runs) {
      const t0 = at(a), t1 = at(b - 1) + tr.win * 0.75;
      if (t1 - t0 < minLen) { left.push({ t0, t1, sec: (b - a) * tr.hop, why: why.short }); continue; }
      const parts = Math.max(1, Math.ceil((t1 - t0) / maxLen));
      for (let p = 0; p < parts; p++) cand.push([a + Math.floor((b - a) * p / parts), a + Math.floor((b - a) * (p + 1) / parts)]);
    }
    for (const [a, b] of cand) {
      let t0 = Math.max(0, at(a)), t1 = Math.min(x.length / sr, at(b - 1) + tr.win * 0.75);
      if (t1 - t0 < minLen) continue;
      const i0 = Math.floor(t0 * sr), i1 = Math.floor(t1 * sr), fs = []; for (let f = a; f < b; f++) fs.push(hz2midi(tr.f0[f]));
      let m = median(fs); const P = spectrum(x, i0, i1);
      // the note itself, not a note that two others happen to share: its first partial has to be there
      let f0 = midi2hz(m), h = harmonics(P, sr, f0), mul = 1;
      for (const k of [2, 3]) {
        const top = Math.max(...h.H), odd = h.H.reduce((q, v, i) => q + ((i + 1) % k ? v : 0), 0), all = h.H.reduce((q, v) => q + v, 0);
        if (h.H[0] < top * 0.0025 && odd < all * 0.02) { const h2 = harmonics(P, sr, f0 * k); if (h2.purity > 0.6) { mul = k; h = h2; break; } }
      }
      if (h.H[0] < Math.max(...h.H) * 0.0025 || h.purity < 0.72) { left.push({ t0, t1, sec: (b - a) * tr.hop, why: why.chord }); continue; }
      m += 12 * Math.log2(mul); f0 *= mul;
      // its loudest partials one by one: a low "note" has harmonics everywhere, so a mix can look like one by chance
      { const bin = sr / SPEC, pk = []; let top = 0; for (let i = 8; i * bin < 6000; i++) if (P[i] > P[i - 1] && P[i] >= P[i + 1]) { pk.push(i); if (P[i] > P[top]) top = i; }
        let on = 0, all = 0; for (const i of pk) if (P[i] > P[top] * 0.03) { const A = Math.log(P[i - 1] + 1e-30), B = Math.log(P[i] + 1e-30), C = Math.log(P[i + 1] + 1e-30), q = A - 2 * B + C, f = (i + (q < 0 ? clamp((A - C) / (2 * q), -0.5, 0.5) : 0)) * bin, k = Math.max(1, Math.round(f / f0)), w = Math.sqrt(P[i]); all += w; if (Math.abs(f - k * f0) < Math.max(bin * (i1 - i0 < SPEC ? 1.6 : 0.8), f * 0.012) && Math.abs(f - k * f0) < f0 * 0.2) on += w; }
        if (Math.round(top * bin / f0) > 10 || on < all * 0.8) { left.push({ t0, t1, sec: (b - a) * tr.hop, why: why.chord }); continue; } }
      // sharpen the pitch: energy-weighted partials 1–6 (a parabola through each peak)
      { const bin = sr / SPEC; let num = 0, den = 0;
        for (let k = 1; k <= 6 && k * f0 < 5000; k++) { const c = k * f0 / bin; let pk = Math.round(c); for (let i = Math.floor(c - 2.5); i <= Math.ceil(c + 2.5); i++) if (P[i] > P[pk]) pk = i; if (pk < 2) continue;
          const A = Math.log(P[pk - 1] + 1e-30), B = Math.log(P[pk] + 1e-30), C = Math.log(P[pk + 1] + 1e-30), q = A - 2 * B + C, dd = q < 0 ? clamp((A - C) / (2 * q), -0.5, 0.5) : 0, est = (pk + dd) * bin / k;
          if (Math.abs(12 * Math.log2(est / f0)) > 0.4) continue; const w = Math.sqrt(P[pk]) * k; num += hz2midi(est) * w; den += w; }
        if (!(den > 0) || Math.abs(num / den - m) >= 0.3) { left.push({ t0, t1, sec: (b - a) * tr.hop, why: why.edge }); continue; }    // two ways of measuring it disagree: don't trust either
        if (i1 - i0 > SPEC * 0.8) { const mm = num / den; { const mv = mm - m; m = mm; for (let i = 0; i < fs.length; i++) fs[i] += mv; } } }
      const spread = (() => { const v = fs.map(z => Math.abs(z + 12 * Math.log2(mul) - m)).sort((p, q) => p - q); return v[Math.floor(v.length * 0.9)]; })();
      if (spread > 0.6) { left.push({ t0, t1, sec: (b - a) * tr.hop, why: why.edge }); continue; }
      // its pitch every 50 ms in cents against midi: the player corrects each grain by this
      const cents = [], step = 0.05; for (let t = 0; t < t1 - t0; t += step) { const f = clamp(Math.round((t - tr.win / 2) / tr.hop), 0, fs.length - 1); let q = 0, c = 0; for (let k = -2; k <= 2; k++) if (fs[f + k] !== undefined) { q += fs[f + k]; c++; } cents.push(Math.round((q / c + 12 * Math.log2(mul) - m) * 100)); }
      // level, attack, decay from a 10 ms envelope
      const hopE = Math.round(sr * 0.01), env = []; let e = 0; for (let i = i0; i + hopE <= i1; i += hopE) { let q = 0; for (let j = 0; j < hopE; j++) q += x[i + j] * x[i + j]; env.push(Math.sqrt(q / hopE)); e += q; }
      const rms = Math.sqrt(e / Math.max(1, i1 - i0)), pk = Math.max(...env), ip = env.findIndex(v => v >= pk * 0.8), tail = env[env.length - 1] + 1e-6;
      const attack = ip * 0.01, decay = clamp(20 * Math.log10((pk + 1e-6) / tail) / Math.max(0.05, (env.length - ip) * 0.01), 0, 80);
      let cn = 0, cd = 0; const bin = sr / SPEC; for (let i = 8; i < 11000 / bin && i < P.length; i++) { const v = Math.sqrt(P[i]); cn += v * i * bin; cd += v; }
      const timbre = mel(sr).map(([A, B, C]) => { let q = 0; for (let i = Math.max(1, Math.floor(A)); i <= C && i < P.length; i++) q += P[i] * (i < B ? (i - A) / (B - A || 1) : (C - i) / (C - B || 1)); return Math.log10(Math.max(q, 0) + 1e-9); });
      const tm = timbre.reduce((q, v) => q + v, 0) / MEL;
      let clar = 0; for (let f = a; f < b; f++) clar += tr.clar[f]; clar /= b - a;
      const r3 = v => Math.round(v * 1000) / 1000;
      sounds.push({ id: hash(source + '@' + t0.toFixed(2)).toString(36), source, t0: r3(t0), t1: r3(t1), midi: r3(m), cents, clarity: r3(clar), purity: r3(h.purity), rms: Math.round(rms * 1e5) / 1e5, bright: Math.round(cn / (cd || 1)), noise: r3(1 - h.purity), attack: r3(attack), decay: Math.round(decay * 10) / 10, timbre: timbre.map(v => Math.round((v - tm) * 100) / 100) });
    }
    // everything between the runs
    let hush = 0, rough = 0; for (let f = 0; f < tr.n; f++) { if (tr.rms[f] <= quiet) hush++; else if (tr.clar[f] <= 0.8) rough++; }
    if (rough) left.push({ sec: rough * tr.hop, why: 'no clear pitch (drums, noise, a full mix)' });
    if (hush) left.push({ sec: hush * tr.hop, why: 'near silence' });
    // keep the best of a long recording, spread over its notes: one file must not swamp the map
    const score = q => q.purity * 1.2 + q.clarity + Math.min(1, (q.t1 - q.t0) / 1.5) * 0.5;
    let kept = sounds;
    if (sounds.length > maxPerSource) {
      const by = new Map(); for (const q of sounds.slice().sort((p, r) => score(r) - score(p))) { const k = Math.round(q.midi); (by.get(k) || by.set(k, []).get(k)).push(q); }
      kept = []; for (let i = 0; kept.length < maxPerSource; i++) for (const l of by.values()) if (l[i] && kept.length < maxPerSource) kept.push(l[i]);
      const K = new Set(kept); for (const q of sounds) if (!K.has(q)) left.push({ t0: q.t0, t1: q.t1, why: 'enough from this recording' });
      kept.sort((p, q) => p.t0 - q.t0);
    }
    return { sounds: kept, left, seconds: x.length / sr };
  }
  // the same, off the page's thread when the browser allows a worker made from text (else on it, after a breath)
  let W = null, wid = 0; const jobs = new Map();
  function analyzeAsync(x, sr, o = {}) {
    if (W === null) { try { W = new Worker(URL.createObjectURL(new Blob([root.SoundMap._src + ';onmessage=e=>{const m=e.data;try{postMessage({id:m.id,r:self.SoundMap.analyze(m.x,m.sr,m.o)})}catch(x){postMessage({id:m.id,e:String(x&&x.message||x)})}}'], { type: 'text/javascript' }))); W.onmessage = e => { const j = jobs.get(e.data.id); if (!j) return; jobs.delete(e.data.id); e.data.e ? j[1](new Error(e.data.e)) : j[0](e.data.r); }; W.onerror = () => { W = false; for (const [k, j] of [...jobs]) { jobs.delete(k); setTimeout(() => { try { j[0](analyze(j[2], sr, o)); } catch (e) { j[1](e); } }, 0); } }; } catch (e) { W = false; } }
    if (W) return new Promise((res, rej) => { const id = ++wid; jobs.set(id, [res, rej, x]); W.postMessage({ id, x, sr, o }); });
    return new Promise((res, rej) => setTimeout(() => { try { res(analyze(x, sr, o)); } catch (e) { rej(e); } }, 16));
  }
  // the reasons a recording's other seconds were left out: [[why, seconds]…]
  const leftSummary = left => { const m = new Map(); for (const l of left) m.set(l.why, (m.get(l.why) || 0) + (l.sec !== undefined ? l.sec : l.t1 - l.t0)); return [...m].sort((a, b) => b[1] - a[1]); };

  // ── the map ──────────────────────────────────────────────────────
  // what a sound is like, as numbers: timbre most, then brightness, roughness, how it starts and dies; pitch only a little,
  // so a circle holds one colour of sound over several notes
  function features(sounds) {
    const F = sounds.map(s => [...s.timbre.map(v => v * 0.55), Math.log2(s.bright / 1000) * 1.6, s.noise * 5, Math.log2(0.02 + s.attack) * 0.35, Math.sqrt(s.decay) * 0.22, Math.log2(0.2 + s.t1 - s.t0) * 0.25, (s.midi - 60) / 12 * 0.35]);
    const D = F[0] ? F[0].length : 0, mu = new Float64Array(D); for (const f of F) for (let i = 0; i < D; i++) mu[i] += f[i] / F.length;
    return F.map(f => f.map((v, i) => v - mu[i]));
  }
  const dist2 = (a, b) => { let s = 0; for (let i = 0; i < a.length; i++) { const d = a[i] - b[i]; s += d * d; } return s; };
  const TSNE_MAX = 1400;
  function tsne(F, seed) {
    const n = F.length, R = rng(seed), perp = Math.min(22, Math.max(2, (n - 1) / 3)), P = new Float64Array(n * n), logU = Math.log(perp);
    for (let i = 0; i < n; i++) {
      const d = new Float64Array(n); for (let j = 0; j < n; j++) d[j] = i === j ? 0 : dist2(F[i], F[j]);
      let b = 1, lo = 0, hi = Infinity, row = new Float64Array(n);
      for (let it = 0; it < 40; it++) { let s = 0, h = 0; for (let j = 0; j < n; j++) { row[j] = i === j ? 0 : Math.exp(-d[j] * b); s += row[j]; } s = s || 1e-12; for (let j = 0; j < n; j++) h += d[j] * row[j]; h = Math.log(s) + b * h / s; for (let j = 0; j < n; j++) row[j] /= s; const df = h - logU; if (Math.abs(df) < 1e-4) break; if (df > 0) { lo = b; b = hi === Infinity ? b * 2 : (b + hi) / 2; } else { hi = b; b = (b + lo) / 2; } }
      for (let j = 0; j < n; j++) P[i * n + j] = row[j];
    }
    for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) { const v = Math.max((P[i * n + j] + P[j * n + i]) / (2 * n), 1e-12); P[i * n + j] = P[j * n + i] = v; }
    // start from the two strongest directions in the data, so the big shape of the map is the data's own
    const D = F[0].length, pc = (skip) => { let v = Array.from({ length: D }, () => R() - 0.5); for (let it = 0; it < 60; it++) { if (skip) { const p = v.reduce((s, x, i) => s + x * skip[i], 0); v = v.map((x, i) => x - p * skip[i]); } const w = new Array(D).fill(0); for (const f of F) { const p = f.reduce((s, x, i) => s + x * v[i], 0); for (let i = 0; i < D; i++) w[i] += p * f[i]; } const l = Math.hypot(...w) || 1; v = w.map(x => x / l); } return v; };
    const v1 = pc(), v2 = pc(v1), Y = new Float64Array(2 * n), V = new Float64Array(2 * n), G = new Float64Array(2 * n);
    let sd = 0; for (let i = 0; i < n; i++) { Y[2 * i] = F[i].reduce((s, x, k) => s + x * v1[k], 0); Y[2 * i + 1] = F[i].reduce((s, x, k) => s + x * v2[k], 0); sd += Y[2 * i] ** 2; }
    sd = Math.sqrt(sd / n) || 1; for (let i = 0; i < 2 * n; i++) Y[i] = Y[i] / sd * 1e-2 + (R() - 0.5) * 1e-4;
    const iters = n > 700 ? 320 : 450, lr = Math.max(40, n / 6); const Q = new Float64Array(n * n);
    for (let it = 0; it < iters; it++) {
      const ex = it < 90 ? 8 : 1, mo = it < 90 ? 0.5 : 0.8; let Z = 0;
      for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) { const a = Y[2 * i] - Y[2 * j], b = Y[2 * i + 1] - Y[2 * j + 1], q = 1 / (1 + a * a + b * b); Q[i * n + j] = q; Z += 2 * q; }
      G.fill(0);
      for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) { const q = Q[i * n + j], g = 4 * (ex * P[i * n + j] - q / Z) * q, a = g * (Y[2 * i] - Y[2 * j]), b = g * (Y[2 * i + 1] - Y[2 * j + 1]); G[2 * i] += a; G[2 * i + 1] += b; G[2 * j] -= a; G[2 * j + 1] -= b; }
      for (let i = 0; i < 2 * n; i++) { V[i] = mo * V[i] - lr * G[i]; Y[i] += clamp(V[i], -4, 4); }
    }
    return Y;
  }
  // keep: sounds that already have a place stay there, and new ones settle beside what they sound like
  function layout(sounds, { seed = 7, keep = false } = {}) {
    const n = sounds.length; if (!n) return sounds;
    const old = keep ? sounds.map((s, i) => (s.x !== undefined ? i : -1)).filter(i => i >= 0) : [];
    if (old.length >= 12) {
      const F = features(sounds), gap = Math.min(0.03, 0.55 / Math.sqrt(n)), put = old.map(i => [sounds[i].x, sounds[i].y]), R = rng(seed);
      sounds.forEach((s, i) => {
        if (s.x !== undefined) return; const near = old.map(j => [dist2(F[i], F[j]), j]).sort((a, b) => a[0] - b[0]).slice(0, 4); let x = 0, y = 0, w = 0;
        for (const [d, j] of near) { const q = 1 / (d + 0.05); w += q; x += q * sounds[j].x; y += q * sounds[j].y; } x /= w; y /= w;
        for (let k = 0; k < 60; k++) { const a = k * 2.4, r = gap * 0.5 * Math.sqrt(k), u = clamp(x + r * Math.cos(a), 0.01, 0.99), v = clamp(y + r * Math.sin(a), 0.01, 0.99); if (k === 59 || !put.some(p => Math.hypot(p[0] - u, p[1] - v) < gap * 0.8)) { x = u; y = v; break; } }
        s.x = Math.round(x * 1e4) / 1e4; s.y = Math.round(y * 1e4) / 1e4; put.push([s.x, s.y]);
      });
      return sounds;
    }
    if (n < 4) { sounds.forEach((s, i) => { s.x = (i + 1) / (n + 1); s.y = 0.5; }); return sounds; }
    const F = features(sounds), pick = n <= TSNE_MAX ? sounds.map((_, i) => i) : Array.from({ length: TSNE_MAX }, (_, i) => Math.floor(i * n / TSNE_MAX)), Y0 = tsne(pick.map(i => F[i]), seed), Y = new Float64Array(2 * n), at = new Map(pick.map((i, k) => [i, k]));
    for (let i = 0; i < n; i++) {
      if (at.has(i)) { const k = at.get(i); Y[2 * i] = Y0[2 * k]; Y[2 * i + 1] = Y0[2 * k + 1]; continue; }
      const near = pick.map((j, k) => [dist2(F[i], F[j]), k]).sort((a, b) => a[0] - b[0]).slice(0, 5); let w = 0; for (const [d, k] of near) { const q = 1 / (d + 1e-6); w += q; Y[2 * i] += q * Y0[2 * k]; Y[2 * i + 1] += q * Y0[2 * k + 1]; } Y[2 * i] /= w; Y[2 * i + 1] /= w;
    }
    // turn it: brightness along x, then roughness up y (mirror if needed)
    const b = sounds.map(s => Math.log2(s.bright)), r = sounds.map(s => s.noise), mean = a => a.reduce((s, v) => s + v, 0) / a.length, mb = mean(b), mr = mean(r); let cx = 0, cy = 0;
    for (let i = 0; i < n; i++) { cx += Y[2 * i] / n; cy += Y[2 * i + 1] / n; }
    let gx = 0, gy = 0; for (let i = 0; i < n; i++) { gx += (Y[2 * i] - cx) * (b[i] - mb); gy += (Y[2 * i + 1] - cy) * (b[i] - mb); }
    const th = Math.atan2(gy, gx), c = Math.cos(th), s = Math.sin(th); let up = 0;
    const X = []; for (let i = 0; i < n; i++) { const u = Y[2 * i] - cx, v = Y[2 * i + 1] - cy, p = [u * c + v * s, v * c - u * s]; X.push(p); up += p[1] * (r[i] - mr); }
    if (up < 0) for (const p of X) p[1] = -p[1];
    // even the spacing out a little (blend of place and rank), then keep dots from sitting on each other
    for (const k of [0, 1]) { const o = X.map((p, i) => [p[k], i]).sort((p, q) => p[0] - q[0]), lo = o[0][0], hi = o[n - 1][0] || 1; o.forEach(([v, i], q) => { X[i][k + 2] = 0.55 * (v - lo) / (hi - lo || 1) + 0.45 * q / (n - 1); }); }
    const gap = Math.min(0.03, 0.55 / Math.sqrt(n));
    for (let it = 0; it < 30; it++) for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) { const dx = X[i][2] - X[j][2], dy = X[i][3] - X[j][3], d = Math.hypot(dx, dy); if (d < gap) { const m = (gap - d) / 2 * 0.6, ux = d > 1e-9 ? dx / d : Math.cos(i), uy = d > 1e-9 ? dy / d : Math.sin(i); X[i][2] += ux * m; X[i][3] += uy * m; X[j][2] -= ux * m; X[j][3] -= uy * m; } }
    sounds.forEach((q, i) => { q.x = Math.round(clamp(0.03 + 0.94 * X[i][2], 0, 1) * 1e4) / 1e4; q.y = Math.round(clamp(0.03 + 0.94 * X[i][3], 0, 1) * 1e4) / 1e4; });
    return sounds;
  }
  const inCircle = (sounds, c) => sounds.filter(s => Math.hypot(s.x - c.x, s.y - c.y) <= c.r);

  // ── patches ──────────────────────────────────────────────────────
  // A patch is what a character or a chapter names ("grain:<id>"). Everything it needs is in it but the audio.
  const PATCH_DEFAULTS = { behaviour: 'cloud', size: 1, density: 1, scatter: 0.5, width: 0.7, attack: 0.12, release: 0.9, motion: 'breathe', motionRate: 0.25, motionDepth: 0.4, tone: 1, synth: null, blend: 0, gain: 1, octave: 0 };
  const MAX_SOUNDS = 40;
  function makePatch(o) {
    const cs = (o.circles || []).slice(0, 3), seen = new Map();
    const from = o.only && o.only.length ? (o.sounds || []).filter(s => o.only.includes(s.source)) : o.sounds || [];     // only: these recordings alone
    cs.forEach((c, k) => { for (const s of inCircle(from, c)) if (!seen.has(s.id)) seen.set(s.id, Object.assign({}, s, { c: k })); });
    let list = [...seen.values()];
    if (list.length > MAX_SOUNDS) {                       // thin evenly over the notes, the clearest first
      list.sort((a, b) => b.purity + b.clarity - a.purity - a.clarity); const by = new Map(); for (const s of list) { const k = Math.round(s.midi); (by.get(k) || by.set(k, []).get(k)).push(s); }
      const out = []; for (let i = 0; out.length < MAX_SOUNDS; i++) for (const l of by.values()) if (l[i] && out.length < MAX_SOUNDS) out.push(l[i]); list = out;
    }
    const p = Object.assign({}, PATCH_DEFAULTS); for (const k of Object.keys(PATCH_DEFAULTS)) if (o[k] !== undefined) p[k] = o[k];
    return Object.assign({ id: o.id, name: o.name || o.id, feel: o.feel || '', circles: cs.map(c => ({ x: c.x, y: c.y, r: c.r })) }, o.only && o.only.length ? { only: o.only.slice() } : {}, p,
      { sounds: list.map(({ id, source, t0, t1, midi, cents, purity, x, y, c }) => ({ id, source, t0, t1, midi, cents, purity, x, y, c })) });
  }

  // ── the map on disk and the audio behind it ──────────────────────
  const DIR = 'resources/music/sound_map', MAP = DIR + '/map.json', PATCHES = DIR + '/patches.json';
  class Bank {
    constructor({ AK } = {}) { this.AK = AK; this.sources = {}; this.sounds = []; this.patches = {}; this.cut = new Map(); this.files = new Map(); this.busy = new Map(); this.missing = new Set(); this.rev = 1; }
    get game() { const A = this.AK || (typeof AK !== 'undefined' ? AK : root.AK), G = A && A.game; return G && (G.root || G.linked) ? G : null; }
    // the committed map + patches (needs the game folder linked). Quietly empty when there is none yet
    async load() {
      const G = this.game; if (!G) return this;
      try { const m = JSON.parse(await G.readText(MAP)); this.sources = m.sources || {}; this.sounds = m.sounds || []; this.rev = m.rev || 1; } catch (e) { /* no map yet */ }
      try { this.patches = JSON.parse(await G.readText(PATCHES)).patches || {}; } catch (e) { /* none yet */ }
      this.missing.clear(); this.loaded = true; return this;
    }
    async save({ map = true, patches = true } = {}) {
      const G = this.game; if (!G) throw new Error('link the game folder first'); const J = t => new Blob([t], { type: 'application/json' });
      if (map) await G.write(MAP, J(this.mapText())); if (patches) await G.write(PATCHES, J(this.patchText()));
    }
    // one line per sound: a change to the map reads as a change of those lines
    mapText() { const l = o => JSON.stringify(o); return '{\n"_doc": "SOUND MAP (sound_map.html): where the playable sounds are inside each recording, and where they sit on the map. Measurements only, no audio.",\n"rev": ' + this.rev + ',\n"sources": {\n' + Object.entries(this.sources).map(([k, v]) => l(k) + ': ' + l(v)).join(',\n') + '\n},\n"sounds": [\n' + this.sounds.map(l).join(',\n') + '\n]\n}\n'; }
    patchText() { const l = o => JSON.stringify(o); return '{\n"_doc": "SOUND MAP patches: an instrument a score voice names as grain:<id>. Written by sound_map.html.",\n"patches": {\n' + Object.entries(this.patches).map(([k, v]) => { const { sounds, ...o } = v; return l(k) + ': ' + l(o).slice(0, -1) + ', "sounds": [\n' + sounds.map(l).join(',\n') + '\n]}'; }).join(',\n') + '\n}\n}\n'; }
    addSource(name, info, result) {
      this.sources[name] = Object.assign({}, info, { seconds: Math.round(result.seconds * 10) / 10, kept: result.sounds.length, left: leftSummary(result.left).map(([w, s]) => [w, Math.round(s * 10) / 10]) });
      this.sounds = this.sounds.filter(s => s.source !== name).concat(result.sounds);
    }
    // give a source's audio directly (a dropped file, a decoded take): only the playable stretches are kept in memory —
    // whole recordings, decoded, are ~20 MB each and a map holds hundreds
    cutUp(name, mono, sr) {
      const want = new Map(this.sounds.filter(s => s.source === name).map(s => [s.id, s])); for (const p of Object.values(this.patches)) for (const s of p.sounds) if (s.source === name) want.set(s.id, s);
      for (const s of want.values()) this.cut.set(s.id, { pcm: mono.slice(Math.floor(s.t0 * sr), Math.ceil(s.t1 * sr)), sr }); this.missing.delete(name); return want.size;
    }
    async fetchSource(name, ctx) {
      if (this.missing.has(name)) return false;
      if (!this.busy.has(name)) this.busy.set(name, (async () => {
        try {
          const src = this.sources[name] || {}, G = this.game; let f = this.files.get(name);
          if (!f && G) for (const p of [src.path, ...(src.paths || [])].filter(Boolean)) if (await G.exists(p)) { f = await G.readFile(p); break; }
          if (!f) throw new Error('not on this machine');
          const b = await ctx.decodeAudioData(await f.arrayBuffer()); this.cutUp(name, toMono(b), b.sampleRate); return true;
        } catch (e) { this.missing.add(name); return false; } finally { this.busy.delete(name); }
      })());
      return this.busy.get(name);
    }
    async slice(s, ctx) { if (!this.cut.has(s.id) && s.source) { await this.fetchSource(s.source, ctx); } return this.cut.get(s.id) || null; }
    // a patch with its slices of audio: [{…sound, pcm: Float32Array, sr}] — sounds whose recording isn't here are left out
    async slices(patch, ctx, onProgress) {
      const names = [...new Set(patch.sounds.filter(s => !this.cut.has(s.id)).map(s => s.source))]; let k = 0;
      for (const n of names) { if (onProgress) onProgress(k, names.length, (this.sources[n] || {}).title || n); await this.fetchSource(n, ctx); k++; }
      return patch.sounds.map(s => { const c = this.cut.get(s.id); return c ? Object.assign({}, s, c) : null; }).filter(Boolean);
    }
    // who to credit for a patch (every recording it uses)
    credits(patch) { return [...new Set(patch.sounds.map(s => s.source))].map(n => { const s = this.sources[n] || {}; return { source: n, title: s.title || n, artist: s.artist || '', license: s.license || '', url: s.url || '', cleared: licenceOk(s.license) }; }); }
  }
  function toMono(b) { const n = b.length, o = new Float32Array(n), C = b.numberOfChannels; for (let c = 0; c < C; c++) { const d = b.getChannelData(c); for (let i = 0; i < n; i++) o[i] += d[i] / C; } return o; }

  // which licences may be cut up and sold: named exactly, everything else is refused
  const FREE = /^(CC0( 1\.0)?|Public Domain( Mark 1\.0)?|CC[- ]BY (2\.0|2\.5|3\.0|4\.0)|own)$/i;
  const licenceOk = l => FREE.test(String(l || '').trim());

  // the one bank the tools on a page share (the DAW, the AUDIO DIRECTOR and the map itself)
  function shared() { const S = root.SoundMap; if (!S._shared) S._shared = new Bank(); if (S._shared.loaded || !S._shared.game) return Promise.resolve(S._shared); return S._loading || (S._loading = S._shared.load().finally(() => { S._loading = null; })); }

  root.SoundMap = { shared, analyze, analyzeAsync, layout, inCircle, makePatch, leftSummary, Bank, toMono, licenceOk, PATCH_DEFAULTS, MAX_SOUNDS, DIR, MAP, PATCHES, hz2midi, midi2hz, pitchTrack, halve, features, rng, hash, fft };
}, typeof window !== 'undefined' ? window : globalThis);
