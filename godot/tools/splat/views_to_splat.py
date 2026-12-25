#!/usr/bin/env python3
"""views_to_splat.py — a walked-through place as splats: many pictures with
their distances in (PlaceCapture.gd), one cloud the camera can travel in out.

DRAFT 1 (2026-12-24). A picture taken from one spot tears when the camera
leaves it; a cloud gathered from seventy spots does not. Each pixel goes back
to where it was in the room; of all the pixels that saw a patch of wall the
one that saw it from nearest and straightest on is kept; the patch becomes one
flat splat lying on the wall. Flat splats are solid, so nothing is sorted and
the depth buffer does the work: the camera is free. (surfel_splat.gdshader)

Output (<out>.walk.bin): "MMS2", u32 splats, side, rows, 7 f32 (low corner,
span, finest size), gzip of three RGBA8 pictures: 12 bytes a splat
(surfel_packed.gdshader).   pip install numpy opencv-python-headless
Draft 2 targets: true capture of a real room, level of detail by distance.
"""
import argparse, glob, gzip, json, os, struct
import numpy as np, cv2


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--views', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--cell', type=float, default=.0045, help='splat spacing per metre of distance from the walk'); ap.add_argument('--min', type=float, default=.010); ap.add_argument('--far', type=float, default=22.0); ap.add_argument('--fat', type=float, default=1.0); ap.add_argument('--fill', help='a folder of views used only where the others saw nothing')
    a = ap.parse_args()
    views = [dict(v, dir=d, late=i) for i, d in enumerate([a.views] + ([a.fill] if a.fill else [])) for f in sorted(glob.glob(d + '/views*.json')) for v in json.load(open(f))]
    stops = np.array([v['pos'] for v in views]); P, C, N, Q, F, L = [], [], [], [], [], []
    for v in views:
        rgb = cv2.imread('%s/v%03d.png' % (v['dir'], v['k'])); d = cv2.imread('%s/d%03d.png' % (v['dir'], v['k'])); f = v['dir'] + '/reach.txt'; reach = float(open(f).read()) if os.path.exists(f) else 50.
        if rgb is None or d is None: continue
        rgb = rgb[..., ::-1]; g_ = np.clip(np.round((d[..., ::-1].astype(np.float32) - 64) / 2), 0, 95); z = (g_ @ np.array([9216, 96, 1], np.float32)) * reach / 884735
        h, w = z.shape; ty = np.tan(np.radians(v['fov']) / 2); tx = ty * w / h
        if v['keep'] == 0: tx = np.tan(np.radians(v['fov']) / 2); ty = tx * h / w
        X, Y = np.meshgrid(((np.arange(w) + .5) / w * 2 - 1) * tx, (1 - (np.arange(h) + .5) / h * 2) * ty)
        p = np.stack([X * z, Y * z, -z], -1)
        gx, gy = np.zeros_like(p), np.zeros_like(p); gx[:, 1:-1] = p[:, 2:] - p[:, :-2]; gy[1:-1] = p[:-2] - p[2:]
        n = np.cross(gx, gy); ln = np.linalg.norm(n, axis=-1, keepdims=True); n = n / np.maximum(ln, 1e-12)
        face = -(n * p).sum(-1) / np.maximum(np.linalg.norm(p, axis=-1), 1e-6)
        # the sky, and the dark behind a door: a painted shell all round, just past everything else
        sky = z > .98 * reach; r = np.linalg.norm(p, axis=-1, keepdims=True); shell = p / np.maximum(r, 1e-6) * (a.far + 8); p = np.where(sky[..., None], shell, p); n = np.where(sky[..., None], -shell / (a.far + 8), n); face = np.where(sky, 1, face); ln = np.where(sky[..., None], 1, ln); z = np.where(sky, -shell[..., 2], z)
        # not across an edge: there the slope is a lie
        jump = np.maximum(np.abs(gx[..., 2]), np.abs(gy[..., 2]))
        # landscape is a front that faces us: flat ground running off to the horizon would be all edge otherwise
        w_ = 1 / np.maximum(z, .05); bend_ = np.zeros_like(w_); bend_[:, 1:-1] = np.abs(w_[:, 2:] + w_[:, :-2] - 2 * w_[:, 1:-1]); bend_[1:-1] = np.maximum(bend_[1:-1], np.abs(w_[2:] + w_[:-2] - 2 * w_[1:-1])); out = (z > 30) & ~sky
        jump = np.where(out & (bend_ * z < .02), 0, jump); n = np.where(out[..., None], -p / np.maximum(r, 1e-6), n); face = np.where(out, 1, face)
        ok = (z > .15) & ((z < a.far) | sky) & (face > .10) & (jump < .02 + .10 * z) & (ln[..., 0] > 0); ok[:2] = ok[-2:] = False; ok[:, :2] = ok[:, -2:] = False
        c, s = np.cos(v['rot'][1]), np.sin(v['rot'][1]); cp, sp = np.cos(v['rot'][0]), np.sin(v['rot'][0])
        R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
        P.append((p[ok] @ R.T + v['pos']).astype('f')); N.append((n[ok] @ R.T).astype('f')); C.append(rgb[ok]); Q.append((z[ok] / np.maximum(face[ok], .2)).astype('f')); bend = np.minimum((n[2:, 1:-1] * n[:-2, 1:-1]).sum(-1), (n[1:-1, 2:] * n[1:-1, :-2]).sum(-1)); flat = jump < .02 + .10 * z; flat[1:-1, 1:-1] &= bend > .85; rim = cv2.distanceTransform(flat.astype(np.uint8), cv2.DIST_L2, 5); wide = np.maximum(face, .3) ** -.75; wide = np.clip(rim / 1.45, 1, wide); F.append((z * 2 * ty / h * wide)[ok].astype('f')); L.append(np.full(ok.sum(), v["late"], np.uint8))      # no big splat hangs over an edge
    P, N, C, Q, F, L = map(np.concatenate, (P, N, C, Q, F, L)); print('%d views, %.1f M pixels' % (len(views), len(P) / 1e6))
    # what lies past 45 m is drawn in towards us, in its own direction and order: places keep to 90 m, so the near things keep their fine steps
    mid = stops.mean(0); v = P - mid; r = np.linalg.norm(v, axis=1, keepdims=True); pull = np.where(r > 45, (45 + 45 * (1 - 45 / np.maximum(r, 45))) / np.maximum(r, 1e-6), 1).astype('f'); P = (mid + v * pull).astype('f'); F = F * pull[:, 0]
    # a splat is as big as the pixel that saw it was wide out there; the finest sighting of a patch wins,
    # and a coarser one only comes in where no finer one lies
    lev = np.clip(np.ceil(np.log2(np.maximum(F * 1.45, a.min) / a.min) * 2), 0, 14).astype(np.int8); side = ((N > .5) @ [1, 2, 4] + (N < -.5) @ [8, 16, 32]).astype(np.int64)
    def keys(i, c): k = np.floor(P[i] / c).astype(np.int64); return (k[:, 0] * 73856093) ^ (k[:, 1] * 19349663) ^ (k[:, 2] * 83492791) ^ (side[i] * 2654435761)
    kept, cols, size = np.zeros(0, np.int64), np.zeros((0, 3), 'f'), np.zeros(0, 'f')
    for late in range(L.max() + 1):
        for l in np.unique(lev[L == late]):
            c = a.min * 2 ** (l / 2); i = np.where((lev == l) & (L == late))[0]; h = keys(i, c)
            if len(kept):                                          # what lies there already, by how much of the cell it covers
                hk, inv = np.unique(keys(kept, c), return_inverse=True); full = hk[np.bincount(inv, np.minimum(size / c, 1) ** 2) > .35]; free = ~np.isin(h, full); i, h = i[free], h[free]
            if not len(i): continue
            o = np.lexsort((Q[i], h)); i, h = i[o], h[o]; first = np.r_[True, np.diff(h) != 0]; at = np.where(first)[0]; grp = np.cumsum(first) - 1
            use = np.arange(len(i)) - at[grp] < 4; col = np.zeros((len(at), 3), 'f'); np.add.at(col, grp[use], C[i[use]].astype('f')); col /= np.bincount(grp[use])[:, None]
            kept = np.r_[kept, i[at]]; cols = np.r_[cols, col]; size = np.r_[size, np.full(len(at), c, 'f')]
    p, n, s, col = P[kept], N[kept], size * a.fat, cols / 255
    # 12 bytes a splat: place 3x16 bits, facing 2, colour 3, size 1; near ones kept together, each byte in its own plane
    low = p.min(0); span = np.maximum(p.max(0) - low, 1e-3); u = np.round((p - low) / span * 65535).astype(np.uint32); m = np.zeros(len(u), np.uint64)
    for b in range(16):
        for ax in range(3): m |= ((u[:, ax] >> b) & 1).astype(np.uint64) << np.uint64(3 * b + ax)
    o = np.argsort(m); u, n, s, col = u[o], n[o], s[o], col[o]; e = n / np.abs(n).sum(1, keepdims=True); f = np.where(e[:, 2:] < 0, (1 - np.abs(e[:, 1::-1])) * np.where(e[:, :2] >= 0, 1, -1), e[:, :2])
    B = np.zeros((len(u), 12), np.uint8); B[:, [0, 2, 4]] = u >> 8; B[:, [1, 3, 5]] = u & 255; B[:, 6:8] = np.round((f + 1) * 127.5); B[:, 8:11] = np.clip(np.round(col * 255), 0, 255); B[:, 11] = np.clip(np.round(np.log2(np.maximum(s / a.min, 1)) * 4), 0, 255)
    side = 2048; rows = -(-len(B) // side); T = np.zeros((rows * side, 12), np.uint8); T[:len(B)] = B
    with open(a.out + '.walk.bin', 'wb') as f: f.write(b'MMS2' + struct.pack('<III7f', len(B), side, rows, *low, *span, a.min) + gzip.compress(np.concatenate([T[:, :4], T[:, 4:8], T[:, 8:12]]).tobytes(), 9)); M = B
    print('%d splats, %.1f MB' % (len(M), os.path.getsize(a.out + '.walk.bin') / 1e6))


if __name__ == '__main__':
    main()
