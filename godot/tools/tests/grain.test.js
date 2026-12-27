// SOUND MAP + GRAIN PLAYER: listening, layout, patches and the four ways of playing — made-up tones only, no recordings, no browser
const { suite, TOOLS } = require('./harness');
const path = require('path'), fs = require('fs');
const SM = require(path.join(TOOLS, 'sound_map.js')), G = require(path.join(TOOLS, 'grain_synth.js')), SG = require(path.join(TOOLS, 'seqgen.js'));
const SR = 44100, hz = m => 440 * Math.pow(2, (m - 69) / 12);
const tone = (m, sec, { bend = 0, amp = 0.3, h = [1, 0.5, 0.3, 0.15] } = {}) => { const n = Math.round(sec * SR), x = new Float32Array(n); let p = 0; for (let i = 0; i < n; i++) { p += 2 * Math.PI * hz(m + bend / 100 * Math.sin(2 * Math.PI * 1.1 * i / SR)) / SR; const e = Math.min(1, i / 1500, (n - i) / 1500); for (let k = 0; k < h.length; k++) x[i] += amp * e * h[k] * Math.sin(p * (k + 1)); } return x; };
const join = (...a) => { const o = new Float32Array(a.reduce((s, x) => s + x.length, 0)); let k = 0; for (const x of a) { o.set(x, k); k += x.length; } return o; };
const gap = s => new Float32Array(Math.round(s * SR));
// cents off the wanted note, by the strongest comb of partials in one long spectrum (not the tool's own pitch code)
function off(x, note) {
  const N = 1 << 17, re = new Float64Array(N), im = new Float64Array(N), n = Math.min(N, x.length); for (let i = 0; i < n; i++) re[i] = x[i] * (0.5 - 0.5 * Math.cos(2 * Math.PI * i / n)); SM.fft(re, im);
  let best = 0, bv = -1e99; for (let c = -60; c <= 60; c++) { let s = 0; for (let k = 1; k < 5; k++) { const b = Math.round(k * hz(note) * Math.pow(2, c / 1200) * N / SR); let e = 1e-12; for (let j = b - 1; j <= b + 1; j++) e += re[j] * re[j] + im[j] * im[j]; s += Math.log(e); } if (s > bv) { bv = s; best = c; } } return best;
}

suite('grain · sound map, grain player, score link', async t => {
  await t.test('listening: notes are found at their pitch; a chord, noise and silence are left out', async () => {
    let r = 1; const noise = Float32Array.from({ length: SR }, () => ((r = (r * 16807) % 2147483647) / 2147483647 - 0.5) * 0.4), a = tone(60, 1), b = tone(64, 1), c = tone(67.5, 1), chord = a.map((v, i) => (v + b[i] + c[i]) / 2);
    const x = join(tone(57, 1), gap(0.4), noise, gap(0.4), chord, gap(0.4), tone(69.3, 1), gap(0.4)), o = SM.analyze(x, SR, { source: 's' });
    const at = s => (s.t0 + s.t1) / 2; t.ok(o.sounds.length >= 2, 'found ' + o.sounds.length);
    for (const s of o.sounds) { const m = at(s) < 1.2 ? 57 : at(s) > 4 ? 69.3 : null; t.ok(m !== null, 'a sound from the noise or the chord got in at ' + at(s).toFixed(2) + ' s'); t.ok(Math.abs(s.midi - m) < 0.06, 'pitch ' + s.midi + ' for ' + m); }
  });
  await t.test('layout: same input, same map; adding sounds with keep never moves the old ones', async () => {
    const mk = n => SM.analyze(join(...Array.from({ length: n }, (_, i) => join(tone(42 + i * 2.5, 0.6, { h: [1, 0.8 - i * 0.05, 0.06 * i, 0.03 * i] }), gap(0.3)))), SR, { source: 'm' }).sounds, a = mk(14), b = mk(14); SM.layout(a); SM.layout(b);
    t.eq(a.map(s => [s.x, s.y]), b.map(s => [s.x, s.y]), 'deterministic'); t.ok(a.every(s => s.x >= 0 && s.x <= 1 && s.y >= 0 && s.y <= 1), 'inside the map');
    const was = a.map(s => [s.x, s.y]), more = SM.analyze(join(tone(70, 0.6), gap(0.3), tone(74, 0.6)), SR, { source: 'n' }).sounds; SM.layout(a.concat(more), { keep: true }); t.eq(a.map(s => [s.x, s.y]), was, 'old sounds stay'); t.ok(more.every(s => Number.isFinite(s.x)), 'new ones are placed');
  });
  await t.test('every way of playing: in tune over two octaves from bending sources, no clicks, no overs, no dropouts, same seed same sound', async () => {
    const x = join(tone(50, 1.2, { bend: 35 }), gap(0.3), tone(57, 1.2, { bend: 20 }), gap(0.3), tone(64, 1.2)), o = SM.analyze(x, SR, { source: 's' }); SM.layout(o.sounds);
    const p = SM.makePatch({ id: 'p', circles: [{ x: 0.5, y: 0.5, r: 1 }], sounds: o.sounds }), set = G.prepare(p.sounds.map(s => Object.assign({}, s, { sr: SR, pcm: x.slice(Math.floor(s.t0 * SR), Math.ceil(s.t1 * SR)) })));
    for (const behaviour of Object.keys(G.BEHAVIOURS)) for (const note of [48, 55, 62, 69]) {
      const go = (chunk = 4096) => { const v = new G.Voice({ set, p: Object.assign({}, G.DEFAULTS, { behaviour }), circles: p.circles, note, vel: 1, sr: SR, bpm: 90, seed: 4 }), n = SR * 4, l = new Float32Array(n), r = new Float32Array(n); for (let i = 0; i < n; i += chunk) v.render(l, r, Math.min(chunk, n - i), i); return l.map((q, i) => (q + r[i]) / 2); };
      const y = go(), w = behaviour + ' ' + note; t.eq(Array.from(y.slice(50000, 50050)), Array.from(go().slice(50000, 50050)), w + ' repeats');
      const s = y.slice(SR); t.ok(Math.abs(off(s, note)) <= 12, w + ' is ' + off(s, note) + ' cents off'); let pk = 0, e = 0, d2 = []; for (let i = 0; i < s.length; i++) { pk = Math.max(pk, Math.abs(s[i])); e += s[i] * s[i]; if (i > 1) d2.push(Math.abs(s[i] - 2 * s[i - 1] + s[i - 2])); }
      d2.sort((a, b) => a - b); t.ok(pk < 1.4 && Math.sqrt(e / s.length) > 0.01, w + ' level, peak ' + pk.toFixed(2)); t.ok(d2[d2.length - 1] < 8 * d2[Math.floor(d2.length * 0.999)], w + ' has a click');
      if (behaviour !== 'chop') { let q = 0; for (let i = 0; i + 4410 < s.length; i += 4410) { let z = 0; for (let j = 0; j < 4410; j++) z += s[i + j] * s[i + j]; if (z / 4410 < e / s.length / 100) q++; } t.eq(q, 0, w + ' drops out'); }
    }
  });
  await t.test('licences: only named free ones count as cleared', async () => { for (const l of ['CC0 1.0', 'CC BY 4.0', 'Public Domain Mark 1.0', 'own']) t.ok(SM.licenceOk(l), l); for (const l of ['CC BY-SA 4.0', 'CC BY-NC 4.0', 'CC BY-ND 3.0', 'unknown', '', null]) t.ok(!SM.licenceOk(l), String(l)); });
  await t.test('the committed map and patches: complete, no audio, every grains entry in the score names a patch that exists', async () => {
    const R = path.join(TOOLS, '..'), J = p => JSON.parse(fs.readFileSync(path.join(R, p), 'utf8')), m = J(SM.MAP), P = J(SM.PATCHES).patches, score = J('resources/music/score/sound_map.json');
    for (const s of m.sounds) { if (!m.sources[s.source]) throw new Error('sound without a recording: ' + s.id); if (!(s.x >= 0 && s.x <= 1 && s.y >= 0 && s.y <= 1 && s.t1 > s.t0)) throw new Error('bad sound ' + s.id); }
    for (const p of Object.values(P)) { t.ok(p.sounds.length && p.sounds.length <= SM.MAX_SOUNDS, p.id); for (const s of p.sounds) if (!m.sources[s.source]) throw new Error(p.id + ' uses a recording that is not on the map'); if (p.clearedOnly) t.ok(p.sounds.every(s => SM.licenceOk(m.sources[s.source].license)), p.id + ' is cleared only'); }
    t.eq(SG.checkScore(score, { grains: Object.keys(P) }), [], 'score fields'); t.ok(SG.checkScore({ chapters: { vol5_ch2: { grains: { pad: 'grain:nope' } } } }, { grains: Object.keys(P) }).length, 'a missing patch is reported');
  });
  await t.test('grains in the score change nothing until a take asks for them', async () => {
    const T = { id: 'vol5_x', vol: 5, chapters: ['vol5_ch2_a'] }, base = { chapters: { vol5_ch2: { style: ['trip_hop', 'ambient'], voices: { pad: ['pad_warm', 'pad_tape_wobble'] } } }, characters: {}, volumes: {}, tracks: {} }, with_ = JSON.parse(JSON.stringify(base)); with_.chapters.vol5_ch2.grains = { pad: ['grain:a', 'grain:b'] };
    for (let seed = 1; seed < 30; seed++) { const a = SG.applyScore({ seed }, base, T), b = SG.applyScore({ seed }, with_, T); t.ok(/^grain:/.test(b.grains.pad), 'noted'); delete b.grains; t.eq(b, a, 'seed ' + seed); }
  });
});
