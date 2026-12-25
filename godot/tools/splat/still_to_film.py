#!/usr/bin/env python3
"""still_to_film.py — the sea in one painting, moving in a loop, as an atlas of
small frames for gauss_splat.gdshader's `film` (draft 1, 2026-12-24).

The water flows two ways at once, half a loop apart, and one fades into the
other, so the loop has no seam. Only the colour moves; the splats stay.
Draft 2 targets: a real clip of the same place in place of the made one.
  python3 still_to_film.py --image beach.jpg --out blue_sand --top .27 --bottom .63
"""
import argparse, json
import numpy as np, cv2

ap = argparse.ArgumentParser(); ap.add_argument('--image', required=True); ap.add_argument('--out', required=True); ap.add_argument('--top', type=float, required=True); ap.add_argument('--bottom', type=float, required=True); ap.add_argument('--fps', type=float, default=10)
a = ap.parse_args(); W, H, G = 400, 225, 6
im = cv2.resize(cv2.imread(a.image), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; Y, X = np.meshgrid(np.arange(H) / H, np.arange(W) / W, indexing='ij'); lum = cv2.GaussianBlur(im.mean(-1), (0, 0), 2)
s = lambda e0, e1, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - e0) / (e1 - e0), 0, 1))
sea = s(a.top, a.top + .02, Y) * s(a.bottom, a.bottom - .10, Y) * s(.12, .24, lum); near = np.clip((Y - a.top) / (a.bottom - a.top), 0, 1)
fx = sea * (6 * np.sin(Y * 60 + X * 5) * .3 - 5 * near); fy = sea * (3 + 13 * near)
foam = sea * s(.45, .7, lum) * (Y < a.top + .16); fy = fy - 11 * foam; n = G * G; at = np.zeros((H * G, W * G, 3), np.uint8); gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
for k in range(n):
    p = k / n; w = lambda q: cv2.remap(im, (gx - fx * q).astype(np.float32), (gy - fy * q).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    f = w(p - .5 if p >= .5 else p) if False else None; q1, q2 = p, (p + .5) % 1; w1 = 1 - abs(2 * q1 - 1); f = w(q1 - .5) * w1 + w(q2 - .5) * (1 - w1)
    f *= (1 + .10 * sea * np.sin(2 * np.pi * (p * 2 - Y * 9 + X * 1.5)))[..., None]; r, c = divmod(k, G); at[r * H:(r + 1) * H, c * W:(c + 1) * W] = (np.clip(f, 0, 1) * 255).astype(np.uint8)
cv2.imwrite(a.out + '.film.jpg', at, [1, 88]); json.dump(dict(cols=G, rows=G, fps=a.fps, box=[-.2, a.top - .03, 1.2, a.bottom + .02]), open(a.out + '.film.json', 'w'))
