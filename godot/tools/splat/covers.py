#!/usr/bin/env python3
"""covers.py — the cloth of a bed as a flat picture, off the packed room (draft 1, 2026-12-25).

A painted bed is made: whoever lies in it lies on it. StageCovers.gd lays a
cover of the same cloth over them; this takes that cloth's own paint, seen from
above, out of assets/3d/splats/NAME.set.bin.

  python3 tools/splat/covers.py v6_sam_bedroom --pieces Bed_Quilt,Bed_Sheet,Bed_Pillows,Bed_Mattress --box=-2.2,-4.45,.12,-2.85
Writes assets/3d/splats/NAME.cover.png (square roots, like the packed paint; the alpha is how high the bed lies there).
"""
import argparse, gzip, json, os, struct
import numpy as np, cv2
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from set_read import corners
HERE = os.path.dirname(os.path.abspath(__file__)); GODOT = os.path.dirname(os.path.dirname(HERE))


def bc1(raw, w, h):
    W, H = (w + 3) // 4, (h + 3) // 4; b = np.frombuffer(raw, '<u4', W * H * 2).reshape(-1, 2); c = b[:, 0]; a, d = c & 0xffff, c >> 16
    rgb = lambda q: np.stack([(q >> 11) * (255 / 31), (q >> 5 & 63) * (255 / 63), (q & 31) * (255 / 31)], 1).astype('f'); A, D = rgb(a), rgb(d); four = (a > d)[:, None]
    pal = np.stack([A, D, np.where(four, (2 * A + D) / 3, (A + D) / 2), np.where(four, (A + 2 * D) / 3, 0)], 1); k = (b[:, 1, None] >> (2 * np.arange(16, dtype='u4'))) & 3
    return np.take_along_axis(pal, k[..., None].astype(int), 1).reshape(H, W, 4, 4, 3).transpose(0, 2, 1, 3, 4).reshape(H * 4, W * 4, 3)[:h, :w]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('name'); ap.add_argument('--pieces', required=True, help='the names of what lies on the bed, with commas'); ap.add_argument('--box', required=True, help='x0,z0,x1,z1 in metres'); ap.add_argument('--high', default='.25,1.0', help='what heights the alpha holds'); ap.add_argument('--fine', type=float, default=700)
    a = ap.parse_args(); S = '%s/assets/3d/splats/%s' % (GODOT, a.name); x0_, z0_, x1_, z1_ = map(float, a.box.split(',')); low, high = map(float, a.high.split(','))
    f = open(S + '.set.bin', 'rb'); assert f.read(4) == b'MMP1'; hd = json.loads(f.read(struct.unpack('<I', f.read(4))[0])); body = gzip.decompress(f.read()); n = hd['points']; P, uv, wide = corners(hd, body); tri = np.frombuffer(body, '<u4', hd['tris'] * 3, n * wide).reshape(-1, 3)
    uv = uv * [hd['wide'], hd['tall']]; pic = bc1(body[n * wide + len(tri) * 12:], (hd['wide'] + 3) // 4 * 4, (hd['tall'] + 3) // 4 * 4)
    sh = '%s/assets/concept/scenes/angles/%s/shape' % (GODOT, a.name); J = json.load(open(sh + '.json')); Q = np.fromfile(sh + '.bin', '<f4').reshape(-1, 3, 3); k = 0; own = []
    for j in J:
        if any(j['name'].endswith(p) for p in a.pieces.split(',')): own.append(Q[k:k + j['tris']])
        k += j['tris']
    from scipy.spatial import cKDTree
    q = np.concatenate(own); T = P[tri]; c = T.mean(1); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
    m = (c > q.min((0, 1)) - .03).all(1) & (c < q.max((0, 1)) + .03).all(1) & (np.abs(N[:, 1]) > .05); m[m] = cKDTree(np.concatenate([q.mean(1), q.reshape(-1, 3)])).query(c[m])[0] < .05
    W, H = int((x1_ - x0_) * a.fine), int((z1_ - z0_) * a.fine); out = np.zeros((H, W, 3), 'f'); top = np.full((H, W), -9., 'f')
    for t in np.flatnonzero(m):
        p = (T[t][:, [0, 2]] - [x0_, z0_]) * a.fine; x0, y0 = np.floor(p.min(0)).astype(int).clip(0); x1, y1 = np.ceil(p.max(0)).astype(int) + 1; x1, y1 = min(x1, W), min(y1, H)
        if x1 <= x0 or y1 <= y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); e, g, r = p[1] - p[0], p[2] - p[0], np.stack([X - p[0, 0], Y - p[0, 1]], -1); d = e[0] * g[1] - e[1] * g[0]
        if abs(d) < 1e-9: continue
        b1 = (r[..., 0] * g[1] - r[..., 1] * g[0]) / d; b2 = (e[0] * r[..., 1] - e[1] * r[..., 0]) / d; y = T[t][0, 1] + b1 * (T[t][1, 1] - T[t][0, 1]) + b2 * (T[t][2, 1] - T[t][0, 1]); on = (b1 > -.02) & (b2 > -.02) & (b1 + b2 < 1.02) & (y > top[y0:y1, x0:x1])
        if not on.any(): continue
        w = uv[tri[t]]; u = w[0] + b1[..., None] * (w[1] - w[0]) + b2[..., None] * (w[2] - w[0]); out[y0:y1, x0:x1][on] = cv2.remap(pic, (u[..., 0] - .5).astype('f'), (u[..., 1] - .5).astype('f'), cv2.INTER_LINEAR)[on]; top[y0:y1, x0:x1][on] = y[on]
    hole = (top < -8).astype('u1'); o = cv2.inpaint(np.clip(out, 0, 255).astype('u1'), hole, 5, cv2.INPAINT_TELEA); lie = np.clip((np.where(hole > 0, low, top) - low) / (high - low) * 255, 0, 255).astype('u1')
    cv2.imwrite(S + '.cover.png', np.dstack([o[..., ::-1], lie])); print(o.shape, 'empty %.3f' % hole.mean())


if __name__ == '__main__': main()
