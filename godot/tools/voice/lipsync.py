#!/usr/bin/env python3
"""lipsync.py — a recorded voice line in, a mouth track out.

DRAFT 2 (2026-12-23). For every voiced `say` line of a scene:
  1. a small speech model (NeMo Conformer-CTC, ONNX, apache-2.0 by its repo card, used here as a
     ruler only) says when each word of the script is spoken;
  2. the CMU dictionary gives the word's sounds; the sounds share the word's
     time by how long each kind usually lasts, then slide to where the sound
     itself changes (closures to the quiet dip, s/sh/f to the hiss);
  3. sounds become mouth shapes (the v_* morphs of wrap_hero.py), opened by how
     loud the voice is at that moment, each starting a little before it is heard
     and blending into its neighbours (Cohen and Massaro's dominance curves);
  4. the syllables that stand out (loud, high, long) and the breaks between
     phrases are written down too: FacePlay.gd nods, lifts a brow and blinks by them.
Output, one file per scene: {"<NNN>": {"len", "fps", "curves": {shape: [0..100]},
"beats": [[t, strength]], "gaps": [[from, to]], "start", "end", "who", "asks", "thought"}}
LipSync.gd reads it. A `think` line keeps its beats and has no curves. Text in *(stage directions between quotes)* is matched to
what is heard: words the recording leaves out are simply given no time.
Draft 3 targets: a breath before a long line, laughter.

  pip install numpy onnxruntime cmudict      (and ffmpeg on the path)
  python3 godot/tools/voice/lipsync.py --scene godot/resources/scenes/vol5/vol5_ch0_frasier.json \
      --model model.onnx --tokens tokens.txt --out godot/resources/lipsync/vol5_ch0_frasier.json
"""
import argparse, json, os, re, subprocess
import numpy as np

SR = 16000
FPS = 30
ALL = ['v_aa', 'v_eh', 'v_ee', 'v_oh', 'v_oo', 'v_mm', 'v_ff', 'v_ll', 'v_ss']
SHAPE = {
    'AA': {'v_aa': .85}, 'AE': {'v_aa': .55, 'v_eh': .35}, 'AH': {'v_aa': .42, 'v_eh': .15}, 'AO': {'v_oh': .80}, 'AW': {'v_aa': .75, 'v_oo': .15}, 'AY': {'v_aa': .75, 'v_ee': .20},
    'EH': {'v_eh': .80}, 'ER': {'v_oh': .30, 'v_eh': .25}, 'EY': {'v_eh': .60, 'v_ee': .35}, 'IH': {'v_eh': .30, 'v_ee': .40}, 'IY': {'v_ee': .90}, 'OW': {'v_oh': .75, 'v_oo': .25}, 'OY': {'v_oh': .80},
    'UH': {'v_oo': .50, 'v_eh': .15}, 'UW': {'v_oo': .90}, 'W': {'v_oo': .95}, 'Y': {'v_ee': .60}, 'R': {'v_oo': .40, 'v_eh': .12}, 'L': {'v_ll': .80},
    'M': {'v_mm': 1.0}, 'B': {'v_mm': 1.0}, 'P': {'v_mm': 1.0}, 'F': {'v_ff': .95}, 'V': {'v_ff': .85}, 'TH': {'v_ll': .60, 'v_ss': .2}, 'DH': {'v_ll': .55, 'v_ss': .15},
    'S': {'v_ss': .90}, 'Z': {'v_ss': .85}, 'SH': {'v_ss': .55, 'v_oo': .45}, 'ZH': {'v_ss': .5, 'v_oo': .4}, 'CH': {'v_ss': .55, 'v_oo': .45}, 'JH': {'v_ss': .5, 'v_oo': .4},
    'T': {'v_ss': .45, 'v_ll': .20}, 'D': {'v_ss': .35, 'v_ll': .30}, 'N': {'v_ll': .45, 'v_ss': .15}, 'K': {'v_eh': .30}, 'G': {'v_eh': .30}, 'NG': {'v_eh': .28}, 'HH': {'v_eh': .30},
}
LONG = {'AA': 10, 'AE': 11, 'AH': 6, 'AO': 11, 'AW': 14, 'AY': 13, 'EH': 8, 'ER': 10, 'EY': 12, 'IH': 6, 'IY': 9, 'OW': 12, 'OY': 14, 'UH': 6, 'UW': 10, 'W': 6, 'Y': 5, 'R': 6, 'L': 6, 'M': 7, 'B': 6, 'P': 8,
        'F': 9, 'V': 6, 'TH': 8, 'DH': 4, 'S': 10, 'Z': 8, 'SH': 11, 'ZH': 8, 'CH': 11, 'JH': 9, 'T': 6, 'D': 5, 'N': 6, 'K': 7, 'G': 6, 'NG': 7, 'HH': 6}
VOWEL = {k for k in SHAPE if len(k) == 2 and k[0] in 'AEIOU'}
HISS, SHUT = {'S', 'Z', 'SH', 'ZH', 'CH', 'JH', 'F', 'TH', 'T'}, {'M', 'B', 'P'}


def audio(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def fbank(x, n=80):
    """kaldi's log-mel filterbank, which the model was shown in training"""
    x = np.pad(x * 32768, (200, 200)); win, hop = 400, 160
    f = np.stack([x[i:i + win] for i in range(0, len(x) - win, hop)]); f = f - f.mean(1, keepdims=True)
    f = np.concatenate([f[:, :1] * .03, f[:, 1:] - .97 * f[:, :-1]], 1) * (.5 - .5 * np.cos(2 * np.pi * np.arange(win) / (win - 1))) ** .85
    P = np.abs(np.fft.rfft(f, 512)) ** 2; mel = lambda h: 1127 * np.log(1 + h / 700)
    e = np.linspace(mel(20), mel(SR / 2), n + 2); b = mel(np.arange(257) * SR / 512)
    W = np.stack([np.clip(np.minimum((b - e[i]) / (e[i + 1] - e[i]), (e[i + 2] - b) / (e[i + 2] - e[i + 1])), 0, None) for i in range(n)])
    F = np.log(np.maximum(P @ W.T, 1e-7)).astype(np.float32)
    return (F - F.mean(0)) / (F.std(0) + 1e-5)


def say(text):
    """the words the script has, as the model writes them"""
    t = re.sub(r'\[[^\]]*\]', ' ', text).lower().replace('’', "'")
    return re.findall(r"[a-z']+", t)


def spoken(text):
    """only what stands between quotes is spoken; the rest is narration"""
    t = re.sub(r'\[[^\]]*\]', ' ', text).replace('“', '"').replace('”', '"'); q = re.findall(r'"([^"]*)"?', t)
    return say(' '.join(q[i] for i in range(len(q)))) if '"' in t else say(t)


def pieces(word, vocab):
    """the word in the model's own syllables, longest first"""
    s, out = '▁' + word, []
    while s:
        for n in range(len(s), 0, -1):
            if s[:n] in vocab: out.append(vocab[s[:n]]); s = s[n:]; break
        else: s = s[1:]
    return out


def align(lp, words, vocab, blank):
    """CTC forced alignment; a word the voice never says can be stepped over at a price"""
    toks, owner = [], []
    for i, w in enumerate(words):
        for k in pieces(w, vocab): toks.append(k); owner.append(i)
    S = [blank]; own = [-1]
    for k, o in zip(toks, owner): S += [k, blank]; own += [o, -1]
    T, n = len(lp), len(S); best = np.full((T, n), -1e9); back = np.zeros((T, n), int); em = lp[:, S]
    best[0, 0], best[0, 1] = em[0, 0], em[0, 1]
    first = {i: owner.index(i) * 2 + 1 for i in set(owner)}; last = {i: (len(owner) - 1 - owner[::-1].index(i)) * 2 + 1 for i in set(owner)}
    for t in range(1, T):
        c = np.stack([best[t - 1], np.r_[-1e9, best[t - 1, :-1]], np.r_[-1e9, -1e9, best[t - 1, :-2]]])
        same = np.r_[False, False, np.array(S[2:]) == np.array(S[:-2])]; c[2, (np.array(S) == blank) | same] = -1e9
        k = c.argmax(0); best[t] = c.max(0) + em[t]; back[t] = np.arange(n) - k
    j = n - 1 if best[-1, -1] > best[-1, -2] else n - 2; path = []
    for t in range(T - 1, -1, -1): path.append(j); j = back[t, j]
    path = path[::-1]; hit = {}
    for t, j in enumerate(path):
        if own[j] >= 0: hit.setdefault(own[j], []).append(t)
    return hit, float(best[-1].max() / T)


def sounds(word, d):
    if word in d: return [re.sub(r'\d', '', p) for p in d[word][0]]
    w = word.strip("'")
    if w in d: return [re.sub(r'\d', '', p) for p in d[w][0]]
    if w.endswith("in"): return sounds(w + 'g', d)[:-1] + ['N'] if w + 'g' in d else ['AH', 'N']
    guess = {'a': 'AE', 'e': 'EH', 'i': 'IH', 'o': 'OW', 'u': 'AH', 'y': 'IY', 'c': 'K', 'q': 'K', 'x': 'K', 'j': 'JH', 'h': 'HH'}
    return [guess.get(c, c.upper()) for c in w if guess.get(c, c.upper()) in SHAPE]


LIGHT = set("a an the and or but of to in on at for from by as is are was were be been am it its it's i you he she we they me him her us them my your his our their this that so if than then do does did has have had can could will would i'm you're".split())


def stresses(word, d, n):
    """1 on the vowel a speaker leans on; the small words get none"""
    e = d.get(word) or d.get(word.strip("'")); s = [int(p[-1]) if p[-1].isdigit() else 0 for p in e[0]] if e else [1] * n
    return ([0] * n if word in LIGHT else (s + [0] * n)[:n])


def track(x, words, hit, step, d):
    hop = SR // 100; n = len(x) // hop
    fr = x[:n * hop].reshape(n, hop); loud = np.sqrt((fr ** 2).mean(1)); loud = np.convolve(loud, np.ones(3) / 3, 'same'); top = np.percentile(loud, 95) + 1e-6; lv = np.clip(loud / top, 0, 1) ** .5
    hiss = np.array([((np.diff(np.sign(f)) != 0).mean()) for f in fr]); hiss = np.convolve(hiss, np.ones(3) / 3, 'same')
    order = [i for i in range(len(words)) if i in hit]; seg = []; stress = []
    for a, i in enumerate(order):
        t0 = hit[i][0] * step - .03; nxt = hit[order[a + 1]][0] * step - .03 if a + 1 < len(order) else n / 100
        ph = sounds(words[i], d)
        want = sum(LONG[p] for p in ph) * .011; end = min(nxt, max(hit[i][-1] * step + .10, t0 + want))
        # a word ends where the voice does
        k0, k1 = int(max(t0, 0) * 100), min(int(end * 100), n)
        while k1 > k0 + 4 and lv[k1 - 1] < .12: k1 -= 1
        L = np.array([LONG[p] for p in ph], float); cut = k0 + np.r_[0, np.cumsum(L) / L.sum()] * (k1 - k0)
        for j in range(1, len(ph)):        # slide each border to where the sound changes
            lo, hi = int(max(cut[j] - 5, cut[j - 1] + 2)), int(min(cut[j] + 5, cut[j + 1] - 2))
            if hi <= lo: continue
            r = np.arange(lo, hi + 1); r = r[(r > 1) & (r < n - 1)]
            if len(r) == 0: continue
            h = lambda p: 1 if p in HISS else 0; v = lambda p: 1 if p in VOWEL else (-1 if p in SHUT else 0)
            s = (h(ph[j]) - h(ph[j - 1])) * (hiss[r + 1] - hiss[r - 1]) * 4 + (v(ph[j]) - v(ph[j - 1])) * (lv[r + 1] - lv[r - 1]) * 2 - .012 * np.abs(r - cut[j])
            cut[j] = r[int(np.argmax(s))]
        st = stresses(words[i], d, len(ph))
        for j, p in enumerate(ph): seg.append((cut[j] / 100, cut[j + 1] / 100, p)); stress.append(st[j])
    # ── the mouth as curves: each sound pulls the lips toward its shape for a while
    # before and after it is heard, the strong ones (closed lips, a lip on the teeth)
    # over the weak (t, d, n, k), so neighbours blend as they do in a real mouth
    N = int(len(x) / SR * FPS) + 2; tt = np.arange(N) / FPS; num = {k: np.zeros(N) for k in ALL}; den = np.full(N, 1e-3)
    for a, (t0, t1, p) in enumerate(seg):
        a0, a1 = int(t0 * 100), max(int(t1 * 100), int(t0 * 100) + 1); amp = float(lv[a0:a1].max()) if a0 < n else 0
        lips = p in SHUT | {'F', 'V'}; vow = p in VOWEL
        g = 1.0 if lips else (.28 + .62 * amp if vow else .55 + .3 * amp)            # talk is small; only a raised voice opens wide
        if lips: c, w_, s_ = (t0 + t1) / 2 - .015, max((t1 - t0) * .5, .035), 6.0
        elif vow: c, w_, s_ = (t0 + t1) / 2 - .03, max((t1 - t0) * .62, .07), 1.0
        elif p in ('W', 'R', 'SH', 'ZH', 'CH', 'JH'): c, w_, s_ = (t0 + t1) / 2 - .03, max((t1 - t0) * .7, .07), 1.6
        else: c, w_, s_ = (t0 + t1) / 2 - .02, max((t1 - t0) * .5, .04), .45
        D = s_ * np.exp(-np.abs((tt - c) / w_) ** 2.2); den += D
        for k, v in SHAPE[p].items(): num[k] += D * min(v * g, 1)
    heard = np.zeros(N)                    # where nothing is said the lips come to rest
    for t0, t1, p in seg: heard = np.maximum(heard, np.clip(np.minimum((tt - t0 + .11) / .08, (t1 + .13 - tt) / .10), 0, 1))
    curves = {}
    for k in ALL:
        c = num[k] / np.maximum(den, .55) * heard; c = np.convolve(np.pad(c, 1, 'edge'), [.22, .56, .22], 'valid')
        if c.max() > .02: curves[k] = [int(round(v * 100)) for v in c]
    # ── what the rest of the face goes by: the stressed syllables that stand out
    f0 = pitch(x, n); med = np.median(f0[f0 > 0]) if (f0 > 0).any() else 0; cand = []
    for (t0, t1, p), st in zip(seg, stress):
        if p not in VOWEL or st != 1: continue
        a0, a1 = int(t0 * 100), max(int(t1 * 100), int(t0 * 100) + 2); v = f0[a0:a1]; v = v[v > 0]
        up = np.log2(np.percentile(v, 80) / med) if len(v) and med else 0
        cand.append(((t0 + t1) / 2, float(lv[a0:a1].max()) * .6 + np.clip(up, -.3, .8) * 1.1 + min(t1 - t0, .25) * 1.2))
    beats = []
    for c, s_ in sorted(cand, key=lambda q: -q[1]):
        if all(abs(c - b_[0]) > .42 for b_ in beats): beats.append([round(c, 2), s_])
    if beats: top_ = max(b_[1] for b_ in beats); beats = sorted([b_[0], round(float(np.clip(b_[1] / top_, .15, 1)), 2)] for b_ in beats if b_[1] > .45 * top_)
    # and the breaks between phrases, where people blink, breathe and look somewhere else
    gaps = [[round(b_[1], 2), round(a_[0], 2)] for b_, a_ in zip(seg[:-1], seg[1:]) if a_[0] - b_[1] > .17]
    return dict(len=round(len(x) / SR, 3), fps=FPS, curves=curves, beats=beats, gaps=gaps, start=round(seg[0][0], 2) if seg else 0, end=round(seg[-1][1], 2) if seg else 0), seg


def pitch(x, n):
    """how high the voice is, every hundredth of a second; 0 where there is no voice"""
    f0 = np.zeros(n); w = 640
    for i in range(2, n - 4):
        s = x[i * 160 - 240:i * 160 + 400]
        if len(s) < w or np.abs(s).max() < .01: continue
        s = (s - s.mean()) * np.hanning(w); A = np.fft.irfft(np.abs(np.fft.rfft(s, 2048)) ** 2)[:320]; A = A / (A[0] + 1e-9); k = 40 + int(np.argmax(A[40:266]))
        if A[k] > .38: f0[i] = SR / k
    return f0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--scene', required=True); ap.add_argument('--model', required=True); ap.add_argument('--tokens', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--root', default='godot'); ap.add_argument('--show', action='store_true')
    a = ap.parse_args()
    import onnxruntime as ort, cmudict
    d = cmudict.dict(); vocab = {l.rsplit(' ', 1)[0]: int(l.rsplit(' ', 1)[1]) for l in open(a.tokens, encoding='utf-8')}; blank = vocab['<blk>']; sym = {v: k for k, v in vocab.items()}
    s = ort.InferenceSession(a.model, providers=['CPUExecutionProvider']); names = [i.name for i in s.get_inputs()]
    out = {}
    for n in json.load(open(a.scene))['nodes']:
        if n.get('t') not in ('say', 'think') or not n.get('voice') or not os.path.exists(os.path.join(a.root, n['voice'])): continue
        x = audio(os.path.join(a.root, n['voice'])); F = fbank(x).T[None]
        lp = s.run(None, {names[0]: F, names[1]: np.array([F.shape[2]], np.int64)})[0][0]; step = len(x) / SR / len(lp)
        ids = lp.argmax(1); heard = ''.join(sym[k] for i, k in enumerate(ids) if k != blank and (i == 0 or ids[i - 1] != k)).replace('▁', ' ').strip()
        opts = [w for w in (spoken(n['text']), say(n['text'])) if w]; words, (hit, sc) = max(((w, align(lp, w, vocab, blank)) for w in opts), key=lambda q: q[1][1])
        key = os.path.splitext(os.path.basename(n['voice']))[0]; out[key], seg = track(x, words, hit, step, d); out[key]['who'] = n.get('char', ''); out[key]['asks'] = n['text'].rstrip('"”* ').endswith('?')
        if n['t'] == 'think': out[key].pop('curves'); out[key]['thought'] = True          # said with the mouth shut
        print('%s %-8s %5.2fs score %.2f | %s' % (key, n.get('char'), len(x) / SR, sc, heard))
        if a.show: print('   ', ' '.join('%s@%.2f' % (words[i], hit[i][0] * step) for i in sorted(hit)))
    os.makedirs(os.path.dirname(a.out), exist_ok=True); json.dump(out, open(a.out, 'w'), separators=(',', ':'))
    print('%d lines -> %s' % (len(out), a.out))


if __name__ == '__main__':
    main()
