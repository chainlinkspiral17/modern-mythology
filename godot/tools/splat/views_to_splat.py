#!/usr/bin/env python3
"""views_to_splat.py — a walked-through place as splats: many pictures with
their distances in (PlaceCapture.gd), one cloud the camera can travel in out.

DRAFT 1 (2026-12-24). A picture taken from one spot tears when the camera
leaves it; a cloud gathered from seventy spots does not. Each pixel goes back
to where it was in the room; of all the pixels that saw a patch of wall the
one that saw it from nearest and straightest on is kept; the patch becomes one
flat splat lying on the wall. Flat splats are solid, so nothing is sorted and
the depth buffer does the work: the camera is free. (surfel_splat.gdshader)

Output (<out>.walk.bin): "MMSW", u32 splats, gzip of 16 f32 a splat (Godot's
MultiMesh layout: 3x4 transform with the two flat axes in the first two
columns, colour).   pip install numpy opencv-python-headless
Draft 2 targets: true capture of a real room, level of detail by distance.
"""
import argparse, glob, gzip, json, os, struct
import numpy as np, cv2


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--views', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--cell', type=float, default=.0045, help='splat spacing per metre of distance from the walk'); ap.add_argument('--min', type=float, default=.010); ap.add_argument('--far', type=float, default=22.0); ap.add_argument('--fat', type=float, default=.92)
    a = ap.parse_args()
    views = [v for f in sorted(glob.glob(a.views + '/views*.json')) for v in json.load(open(f))]
    stops = np.array([v['pos'] for v in views]); P, C, N, Q, D = [], [], [], [], []
    for v in views:
        rgb = cv2.imread('%s/v%03d.png' % (a.views, v['k'])); d = cv2.imread('%s/d%03d.png' % (a.views, v['k']))
        if rgb is None or d is None: continue
        rgb = rgb[..., ::-1]; g_ = np.clip(np.round((d[..., ::-1].astype(np.float32) - 64) / 2), 0, 95); z = (g_ @ np.array([9216, 96, 1], np.float32)) * 50 / 884735
        h, w = z.shape; ty = np.tan(np.radians(v['fov']) / 2); tx = ty * w / h
        if v['keep'] == 0: tx = np.tan(np.radians(v['fov']) / 2); ty = tx * h / w
        X, Y = np.meshgrid(((np.arange(w) + .5) / w * 2 - 1) * tx, (1 - (np.arange(h) + .5) / h * 2) * ty)
        p = np.stack([X * z, Y * z, -z], -1)
        gx, gy = np.zeros_like(p), np.zeros_like(p); gx[:, 1:-1] = p[:, 2:] - p[:, :-2]; gy[1:-1] = p[:-2] - p[2:]
        n = np.cross(gx, gy); ln = np.linalg.norm(n, axis=-1, keepdims=True); n = n / np.maximum(ln, 1e-12)
        face = -(n * p).sum(-1) / np.maximum(np.linalg.norm(p, axis=-1), 1e-6)
        # not across an edge: there the slope is a lie
        jump = np.maximum(np.abs(gx[..., 2]), np.abs(gy[..., 2])); ok = (z > .15) & (z < a.far) & (face > .10) & (jump < .02 + .10 * z) & (ln[..., 0] > 0); ok[:2] = ok[-2:] = False; ok[:, :2] = ok[:, -2:] = False
        c, s = np.cos(v['rot'][1]), np.sin(v['rot'][1]); cp, sp = np.cos(v['rot'][0]), np.sin(v['rot'][0])
        R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
        P.append((p[ok] @ R.T + v['pos']).astype('f')); N.append((n[ok] @ R.T).astype('f')); C.append(rgb[ok]); Q.append((z[ok] / np.maximum(face[ok], .2)).astype('f'))
    P, N, C, Q = map(np.concatenate, (P, N, C, Q)); print('%d views, %.1f M pixels' % (len(views), len(P) / 1e6))
    # how far each point is from the walk decides how fine it must be
    from scipy.spatial import cKDTree
    near = cKDTree(stops).query(P, workers=-1)[0]; lev = np.clip(np.ceil(np.log2(np.maximum(near * a.cell, a.min) / a.min) * 2) / 2, 0, 8); cell = a.min * 2 ** lev
    key = np.floor(P / cell[:, None]).astype(np.int64); side = (N > .5).astype(np.int64) @ [1, 2, 4] + (N < -.5).astype(np.int64) @ [8, 16, 32]
    h = (key[:, 0] * 73856093) ^ (key[:, 1] * 19349663) ^ (key[:, 2] * 83492791) ^ (side * 2654435761) ^ ((lev * 2).astype(np.int64) * 97531)
    o = np.lexsort((Q, h)); first = np.r_[True, np.diff(h[o]) != 0]; keep = o[first]; cnt = np.diff(np.r_[np.where(first)[0], len(o)]); seen = cnt >= 2
    grp = np.cumsum(first) - 1                             # the colour: the few best sightings, not one pixel's noise
    rank = np.arange(len(o)) - np.where(first)[0][grp]; use = rank < 5; col = np.zeros((len(keep), 3)); np.add.at(col, grp[use], C[o[use]].astype('f')); col /= np.minimum(cnt, 5)[:, None]
    keep, col = keep[seen], col[seen] / 255; p, n, s = P[keep], N[keep], cell[keep] * a.fat
    t = np.cross(n, np.where(np.abs(n[:, 1:2]) > .9, [[1., 0, 0]], [[0, 1., 0]])); t /= np.linalg.norm(t, axis=1, keepdims=True); b = np.cross(n, t)
    M = np.zeros((len(p), 16), 'f'); M[:, [0, 4, 8]] = t * s[:, None]; M[:, [1, 5, 9]] = b * s[:, None]; M[:, [2, 6, 10]] = n * .001; M[:, [3, 7, 11]] = p; M[:, 12:15] = col; M[:, 15] = 1
    with open(a.out + '.walk.bin', 'wb') as f: f.write(b'MMSW' + struct.pack('<I', len(M)) + gzip.compress(M.tobytes(), 6))
    print('%d splats, %.1f MB' % (len(M), os.path.getsize(a.out + '.walk.bin') / 1e6))


if __name__ == '__main__':
    main()
