#!/usr/bin/env python3
"""outlook.py — the street outside a window, out of the one painting that looks out of it (draft 1, 2026-12-25).

Six paintings of a room show six different streets through its window, and the
set wears the mean of them. This takes the angle that stands at the glass,
paints its bars and blind away and straightens it, for StageOutlook.gd to lay
over the ground and the far side of the street.

  python3 tools/splat/outlook.py v6_sam_bedroom 11 [--panes u0,v0,u1,v1] [--bars u,v]
Writes assets/3d/splats/NAME.out.png and prints what a set file's "outlook" needs.
u and v are how far to the side and up a thing is, a metre before the eye.
"""
import argparse, json, os, sys
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); GODOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
from angle_tool import View


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('name'); ap.add_argument('angle', type=int); ap.add_argument('--panes', required=True, help='what of the picture is glass: left, low, right, high'); ap.add_argument('--bars', required=True, help='the bars across it: a pair of edges for each, x0:x1 upright or y0:y1 level, as u:-.03:.03,v:-.1:-.05'); ap.add_argument('--fine', type=int, default=1500, help='pixels to a unit'); ap.add_argument('--out'); ap.add_argument('--turn', type=float, default=0, help='a window in another wall than the north one: how far left of north it looks, in radians (1.571: west)'); a = ap.parse_args()
    A = '%s/assets/concept/scenes/angles/%s' % (GODOT, a.name); v = next(q for q in json.load(open(A + '/views.json')) if q['k'] == a.angle); V = View(A, v); im = cv2.imread('%s/painted/v%03d.png' % (A, a.angle)); s = im.shape[1] / V.w
    u0, v0, u1, v1 = map(float, a.panes.split(',')); W, H = int((u1 - u0) * a.fine), int((v1 - v0) * a.fine); U, Y = np.meshgrid(np.linspace(u0, u1, W), np.linspace(v1, v0, H)); t = a.turn; D = np.stack([U * np.cos(t) - np.sin(t), Y, -U * np.sin(t) - np.cos(t)], -1); x, y, _ = V.look(V.pos + D * 100)
    o = cv2.remap(im, ((x + .5) * s - .5).astype('f'), ((y + .5) * s - .5).astype('f'), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    for b in a.bars.split(','):                       # over each bar: what is on its one side runs into what is on its other
        k, p, q = b.split(':'); p, q = float(p), float(q); T = o if k == 'u' else o.transpose(1, 0, 2)[:, ::1]
        if k == 'u': i, j = int((p - u0) * a.fine), int((q - u0) * a.fine)
        else: i, j = int((v1 - q) * a.fine), int((v1 - p) * a.fine)
        T = T.astype('f'); n = T.shape[1]; w = j - i; mid = (i + j) / 2; m = 1.6 * w; g = m / (m + w / 2)      # both sides are drawn out until they meet: laid over as a mirror, every house had its own reflection
        x = np.arange(n, dtype='f'); d = np.abs(x - mid); far = m + w / 2; near = np.clip((far - d) / far, 0, 1); src = np.clip(near * far * g, 0, m)      # how far in from the untouched picture
        t = np.clip((far - d) / (.35 * far), 0, 1); src = np.clip(far - d, 0, None) * (1 - t) + src * t      # sets in softly
        lx = np.where(x < i - m, x, np.minimum(i - m + src, i - 1)); rx = np.where(x > j + m, x, np.maximum(j + m - src, j)); lx = np.where(x > mid, i - 1, lx); rx = np.where(x < mid, j, rx)
        h = T.shape[0]; get = lambda q: np.concatenate([cv2.remap(T[k:k + 4000], np.repeat(q[None].astype('f'), len(T[k:k + 4000]), 0), np.repeat(np.arange(len(T[k:k + 4000]), dtype='f')[:, None], n, 1), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) for k in range(0, h, 4000)])
        k = np.clip((x - mid) / (.22 * w) + .5, 0, 1)[None, :, None]; k = k * k * (3 - 2 * k); A, B = get(lx), get(rx); c = int(mid); e = np.stack([np.convolve(np.pad((B[:, c:c + 6].mean(1) - A[:, c - 6:c].mean(1))[:, q], 40, 'edge'), np.hanning(83)[1:-1] / np.hanning(83)[1:-1].sum(), 'valid') for q in range(3)], 1)[:, None]
        fade = np.clip(1 - d / (3 * w), 0, 1)[None, :, None] ** 2; T = (A + e * fade / 2) * (1 - k) + (B - e * fade / 2) * k      # and one light over the join
        o = np.clip(T if b[0] == 'u' else T.transpose(1, 0, 2), 0, 255).astype(np.uint8)
    f = a.out or '%s/assets/3d/splats/%s.out.png' % (GODOT, a.name); cv2.imwrite(f, o); print('"outlook": %s' % json.dumps({'picture': 'res://assets/3d/splats/%s.out.png' % a.name, 'eye': [round(float(q), 3) for q in V.pos], 'panes': [u0, v0, u1, v1], **({'turn': a.turn} if a.turn else {})}), o.shape)


if __name__ == '__main__': main()
