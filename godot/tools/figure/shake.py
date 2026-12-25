"""How much a staged figure moves, and how fast: millimetres that belong to a slow change of
place (below 0.7 a second), to a gesture (0.7 to 3) and to a tremble (above 3).
godot … StageFilm.tscn -- --scene S --only N --trace t.jsonl ; python shake.py t.jsonl [fps]"""
import json, sys, numpy as np
rows = [json.loads(l) for l in open(sys.argv[1])]; fps = float(sys.argv[2]) if len(sys.argv) > 2 else 60
cuts = [0] + [i for i in range(1, len(rows)) if rows[i]['shot'] != rows[i-1]['shot'] or rows[i]['node'] != rows[i-1]['node']] + [len(rows)]
def bands(x):
    x = x - np.linspace(0, 1, len(x))[:, None] * (x[-1] - x[0]) - x[0]; f = np.fft.rfftfreq(len(x), 1 / fps); X = np.fft.rfft(x, axis=0)
    return [1000 * np.sqrt((np.abs(np.fft.irfft(X * ((f >= a) & (f < b))[:, None], len(x), axis=0)) ** 2).sum(1).mean()) for a, b in ((0, .7), (.7, 3), (3, 99))]
for a, b in zip(cuts, cuts[1:]):
    if b - a < fps * 1.5: continue
    r = rows[a + int(.8 * fps):b] if b - a > 2.3 * fps else rows[a:b]; print('node %s  %.1f s' % (r[0]['node'], (b - a) / fps))
    c = np.array([q['cam'] for q in r]); print('   camera aim (mm at 2 m): slow %5.1f  gesture %5.1f  tremble %5.2f' % tuple(bands(c[:, 3:6] * 2)))
    for w in r[0]['who']:
        if not all(w in q['who'] for q in r): continue
        for k in ('hips', 'chest', 'head', 'hand_l', 'hand_r'):
            x = np.array([q['who'][w][k] for q in r]); print('   %-9s %-7s place %5.1f %5.1f %5.2f   aim %5.1f %5.1f %5.2f' % ((w, k) + tuple(bands(x[:, :3])) + tuple(bands((x[:, 3:] - x[:, :3])))))
