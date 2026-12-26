#!/usr/bin/env python3
"""room_murmur.py OUT.wav : a dining room on a Friday, heard from inside it. Two dozen people who never say a word (buzz and vowels that wander, each with a breath of
its own), a laugh going up here and there, forks on plates, now and then a glass. 40 s, its end laid over its start so that it goes round without a seam. No recording in it."""
import sys, numpy as np, wave
SR, LONG, LAP = 22050, 40, 3
rng = np.random.default_rng(4); n = SR * (LONG + LAP); t = np.arange(n) / SR
VOWELS = np.array([[730, 1090, 2440], [570, 840, 2410], [440, 1020, 2240], [530, 1840, 2480], [390, 1990, 2550], [300, 870, 2240], [640, 1190, 2390], [490, 1350, 1690]], float)


def slow(points, at):                                  # a line through values that change at given times
    return np.interp(t, at, points).astype(np.float32)


def talker(f0, loud, laugh=None):
    at = [0.]; gate = []; pitch = []; vow = []; talk = rng.random() < .6; left = rng.uniform(.5, 3)
    while at[-1] < t[-1]:
        step = rng.uniform(.13, .27); left -= step
        if left < 0: talk = not talk; left = rng.uniform(1.2, 4.5) if talk else rng.uniform(1.0, 5.0)
        gate.append(rng.uniform(.45, 1.) * talk); pitch.append(f0 * 2 ** rng.normal(.0, .13)); vow.append(rng.integers(len(VOWELS))); at.append(at[-1] + step)
    at = np.array(at[:-1]); g = np.array(gate); env = np.zeros(n, np.float32)
    env = slow(np.stack([g * .15, g], 1).ravel(), np.stack([at, at + .06], 1).ravel()); p = slow(pitch, at); F = [slow(VOWELS[vow][:, i] * (1.12 if f0 > 150 else 1.), at) for i in range(3)]
    if laugh is not None:                              # ha-ha-ha, falling
        for a in laugh:
            for k in range(int(rng.integers(5, 9))):
                i = int((a + k * .17) * SR); w = np.hanning(int(.13 * SR)); j = min(n, i + len(w)); env[i:j] = np.maximum(env[i:j], (1.35 * .9 ** k * w)[:j - i]); p[i:j] = f0 * 1.7 * .955 ** k
    ph = np.cumsum(2 * np.pi * p / SR); y = np.zeros(n, np.float32)
    for k in range(1, int(3000 / f0) + 1):
        f = p * k; a = sum(w * np.exp(-.5 * ((f - c) / b) ** 2) for c, b, w in zip(F, (95, 120, 170), (1., .55, .22))) + .3 * np.exp(-((f - 170) / 130) ** 2); y += (a * np.sin(k * ph + k)).astype(np.float32)
    return y * env * loud


y = sum(talker(rng.uniform(95, 135) if i % 2 else rng.uniform(165, 225), rng.uniform(.25, 1.) ** 1.5, [rng.uniform(4, LONG - 4)] if i in (2, 5, 9, 12, 16) else None) for i in range(24))
y /= np.abs(y).max()
for _ in range(34):                                    # forks and knives
    i = int(rng.uniform(0, n - SR)); m = int(.16 * SR); e = np.exp(-np.arange(m) / SR * rng.uniform(26, 60)); f = rng.uniform(2300, 5200); y[i:i + m] += rng.uniform(.015, .06) * e * (np.sin(2 * np.pi * f * np.arange(m) / SR) + .6 * np.sin(2 * np.pi * f * 1.51 * np.arange(m) / SR))
for _ in range(5):                                     # a glass
    i = int(rng.uniform(0, n - SR)); m = int(.9 * SR); e = np.exp(-np.arange(m) / SR * 6.5); f = rng.uniform(1900, 2700); y[i:i + m] += .05 * e * (np.sin(2 * np.pi * f * np.arange(m) / SR) + .4 * np.sin(2 * np.pi * f * 2.32 * np.arange(m) / SR))
m = int(.9 * SR); ir = rng.normal(size=m) * np.exp(-np.arange(m) / SR * 6.5); N = 1 << int(np.ceil(np.log2(n + m)))
Y = np.fft.rfft(y, N); fr = np.fft.rfftfreq(N, 1 / SR); wet = np.fft.irfft(Y * np.fft.rfft(ir, N), N)[:n]; wet /= np.abs(wet).max(); y = .35 * y + .9 * wet
Y = np.fft.rfft(y, N) / np.sqrt(1 + (fr / 1900) ** 4) * (fr ** 2 / (fr ** 2 + 130 ** 2)) ** 3; y = np.fft.irfft(Y, N)[:n]      # soft walls, curtains, a carpet
L = SR * LONG; w = np.linspace(0, 1, SR * LAP); out = y[:L].copy(); out[:SR * LAP] = y[:SR * LAP] * np.sqrt(w) + y[L:L + SR * LAP] * np.sqrt(1 - w)
out *= .5 / np.abs(out).max(); f = wave.open(sys.argv[1], 'wb'); f.setparams((1, 2, SR, 0, 'NONE', '')); f.writeframes((out * 32767).astype('<i2').tobytes()); f.close(); print('rms %.1f dB' % (20 * np.log10(np.sqrt((out ** 2).mean()))))
