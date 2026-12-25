#!/usr/bin/env python3
"""crowns.py - the crowns of an exterior's trees, cut to the paintings' own skylines. DRAFT 1 (2026-12-25)

A painted street's trees never have the outline a builder gives them, and where the set's crown is bigger than the painted one the
SKY is painted on its leaves. Here each tree gets a room to stand in (place, height, reach, lowest leaves); every part of the room
that is sky in the paintings that see it is taken away (the nearer painting counts more, a thing in front counts as nothing seen),
and what is left becomes one smooth hull.

  python3 crowns.py --plan plans/P.json --views DIR --painted DIR2 --rooms rooms.json --out ../blender/_props/deep_X_crowns.json
DIR: d###.png and views.json of the angles (PlaceCapture), one for each painting found in DIR2 (v###.png), in order.
rooms.json: {"trees": [[x, y, height, reach, lowest]], "front": {"angle from 0": [[left, top, right, bottom] in shares: branches
the painter hung before the view, no evidence there]}}, x and y as in Blender. Out: a small table, [[x, y, height, rings, limb ends]] (table)
Draft 2 targets: trees found by themselves; the far woods' skyline the same way.
"""
import argparse, json, os, sys
import numpy as np, cv2
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from angle_tool import View

ST = .35


def hull(keep, lo):
    """one closed skin round the kept cells (surface nets on a grid twice as wide)"""
    f = nd.gaussian_filter(np.pad(keep.astype(np.float32), 4), 1.15)[::2, ::2, ::2]; f = np.pad(f, 1); s = 2 * ST; o = np.array(lo) - ST * 4 - s; g = f - .42; V, idx = [], {}; n = g.shape
    inside = g > 0; cell = np.zeros(tuple(k - 1 for k in n), int)
    for d in np.ndindex(2, 2, 2): cell += inside[tuple(slice(a, k - 1 + a) for a, k in zip(d, n))]
    E = [((0, 0, 0), (1, 0, 0)), ((0, 1, 0), (1, 1, 0)), ((0, 0, 1), (1, 0, 1)), ((0, 1, 1), (1, 1, 1)), ((0, 0, 0), (0, 1, 0)), ((1, 0, 0), (1, 1, 0)), ((0, 0, 1), (0, 1, 1)), ((1, 0, 1), (1, 1, 1)), ((0, 0, 0), (0, 0, 1)), ((1, 0, 0), (1, 0, 1)), ((0, 1, 0), (0, 1, 1)), ((1, 1, 0), (1, 1, 1))]
    for c in np.argwhere((cell > 0) & (cell < 8)):
        P = []
        for a, b in E:
            u, v = g[tuple(c + a)], g[tuple(c + b)]
            if (u > 0) != (v > 0): t = u / (u - v); P.append(np.array(a) + t * (np.array(b) - np.array(a)))
        idx[tuple(c)] = len(V); V.append(o + s * (c + np.mean(P, 0)))
    F = []
    for ax in range(3):
        a1, a2 = [k for k in range(3) if k != ax]; e = np.zeros(3, int); e[ax] = 1; sl0 = [slice(None)] * 3; sl1 = [slice(None)] * 3; sl0[ax] = slice(0, -1); sl1[ax] = slice(1, None); cr = inside[tuple(sl0)] != inside[tuple(sl1)]
        for c in np.argwhere(cr):
            q = []
            for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)): k = c.copy(); k[a1] -= i; k[a2] -= j; q.append(idx.get(tuple(k)))
            if None in q: continue
            if inside[tuple(c)] != (ax == 1): q = q[::-1]                       # all the same way round
            F += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    return np.array(V), F


def leafy(V, F, seed, by):
    """the skin pushed in and out, point by point: leaves against the sky, not a balloon"""
    N = np.zeros_like(V); T = np.array(F); f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); [np.add.at(N, T[:, i], f) for i in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; vol = (V[T[:, 0]] * f).sum(); return V + N * np.sign(vol) * np.random.default_rng(seed).uniform(-by, by, (len(V), 1))


def table(x, y, h, V, F, limbs, L=11, A=20):
    """a skin as rings: [height, middle x, y, reach in A directions], centimetres. The builder makes the skin again from it (deep_ranch.crowns): numbers in git, no model"""
    V = np.array(V); T = V[np.array([f[:3] for f in F])]; lo, hi = V[:, 2].min(), V[:, 2].max(); rows = []
    for i in range(L):
        z = lo + (hi - lo) * (.03 + .94 * i / (L - 1)); d = T[..., 2] - z; E = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            on = d[:, a] * d[:, b] < 0; t = (d[:, a] / np.where(on, d[:, a] - d[:, b], 1))[:, None]; E.append(np.where(on[:, None], T[:, a, :2] + t * (T[:, b, :2] - T[:, a, :2]), np.nan))
        E = np.stack(E, 1); E = E[(~np.isnan(E[..., 0])).sum(1) == 2]; E = E[~np.isnan(E[..., 0])].reshape(-1, 2, 2); c = (E.min((0, 1)) + E.max((0, 1))) / 2; E = E - c; r = []
        for k in range(A):
            s, q = np.sin(2 * np.pi * k / A), np.cos(2 * np.pi * k / A); u, w = E @ np.array([-s, q]), E @ np.array([q, s]); on = (u[:, 0] * u[:, 1] <= 0) & (np.abs(u[:, 0] - u[:, 1]) > 1e-9); t = u[on, 0] / (u[on, 0] - u[on, 1]); w = w[on, 0] + t * (w[on, 1] - w[on, 0]); r.append(int(round(100 * (w[w > 0].max() if (w > 0).any() else .05))))
        rows.append([int(round(100 * z)), int(round(100 * c[0])), int(round(100 * c[1])), *r])
    return [x, y, h, rows, limbs]


def main():
    ap = argparse.ArgumentParser(); [ap.add_argument('--' + k, required=True) for k in ('plan', 'views', 'painted', 'rooms', 'out')]; a = ap.parse_args(); R = json.load(open(a.rooms)); front = {int(k): v for k, v in R.get('front', {}).items()}; got = sorted(int(f[1:4]) for f in os.listdir(a.painted) if f[0] == 'v' and f.endswith('.png') and len(f) == 8); meta = json.load(open(a.views + '/views.json')); S = []
    for i, k in enumerate(got):
        v = View(a.views, meta[i]); im = cv2.resize(cv2.imread('%s/v%03d.png' % (a.painted, k)), (v.w, v.h), interpolation=cv2.INTER_AREA); sky = cv2.GaussianBlur(im, (0, 0), 1.4).max(-1) > 78; sky[int(.61 * v.h):] = False; bad = np.zeros_like(sky)
        for x0, y0, x1, y1 in front.get(k, []): bad[int(y0 * v.h):int(y1 * v.h), int(x0 * v.w):int(x1 * v.w)] = True
        S.append((k, v, sky, bad))
    out = []
    for n, (x, y, h, r, low) in enumerate(R['trees']):
        ax = np.arange(-r, r + ST, ST); az = np.arange(max(1.2, low * .8), h * 1.22, ST); X, Y, Z = np.meshgrid(ax, ax, az, indexing='ij'); q = np.stack([x + X, Z, -(y + Y)], -1); pro, con, seen = np.zeros(X.shape), np.zeros(X.shape), []
        for k, v, sky, bad in S:
            px, py, d = v.look(q); D = float(np.hypot(x - v.pos[0], -y - v.pos[2])); ok = (d > .5) & (px > 2) & (px < v.w - 3) & (py > 2) & (py < v.h - 3)
            if D > 75 or ok.mean() < .3: continue
            i, j = np.where(ok, px, 0).astype(int), np.where(ok, py, 0).astype(int); ok &= (v.z[j, i] > D - r - 1.5) & ~bad[j, i]
            if ok.mean() < .12: continue
            w = 1 / max(D, 8) ** 1.3; pro += w * (ok & ~sky[j, i]); con += w * (ok & sky[j, i]); seen.append(k + 1)
        t = pro + con; e = np.sqrt((X / r) ** 2 + (Y / r) ** 2 + ((Z - (low + h) / 2) / ((h - low) / 2 * 1.12)) ** 2); wob = nd.gaussian_filter(np.random.default_rng(n).normal(size=X.shape), 2.2); wob /= np.abs(wob).max(); e = e + .16 * wob
        keep = np.where(t > 0, (con < .42 * t) & (e < 1.10), e < .86); keep = nd.binary_opening(keep, iterations=1); lab, m = nd.label(keep)
        if not m: print(n, 'nothing left of', (x, y)); continue
        keep = lab == np.bincount(lab[keep]).argmax(); V, F = hull(keep, (-r, -r, az[0])); V = leafy(V, F, n, .30 if h > 5 else .16); c = np.argwhere(nd.binary_erosion(keep, iterations=2)); c = c if len(c) else np.argwhere(keep); rng = np.random.default_rng(n); L = [c[rng.integers(len(c))]]
        while len(L) < 6: L.append(c[np.argmax(np.min([((c - p) ** 2).sum(1) for p in L], 0))])
        out.append([x, y, h, np.round(V, 2).tolist(), F, [[round(float(ax[p[0]]), 2), round(float(ax[p[1]]), 2), round(float(az[p[2]]), 2)] for p in L]]); print('%2d (%.1f, %.1f) seen by %s: %.0f%% left, %d triangles, top %.1f' % (n, x, y, seen, 100 * keep.mean(), len(F), V[:, 2].max()))
    json.dump([table(*c) for c in out], open(a.out, 'w'), separators=(',', ':'))


if __name__ == '__main__': main()
