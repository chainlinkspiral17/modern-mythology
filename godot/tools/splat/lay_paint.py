#!/usr/bin/env python3
"""lay_paint.py — Andy's painted angles laid on the shape of the set, at full sharpness.

DRAFT 1 (2026-12-24). Nothing is baked into a smaller picture: every small piece of
the set keeps pointing at the painting that shows it best, and the light is evened
out softly where one painting takes over from the next. What stands wrong in the
set or in a painting is mended by tools/splat/mends/PLACE.json (and .py, for things
that are made anew). The sky of all paintings becomes one round sky.

  python3 godot/tools/splat/lay_paint.py --place v5_riverfront --painted DIR [--out DIR] [--look "x,y,z,pitch,yaw,fov;…" --to pictures/]

Needs numpy, SciPy, OpenCV, Pillow and a C compiler (lay.c). The game reads what comes out with
scripts/vn/PaintedSet.gd; --look shows the same picture without the game.
"""
import argparse, ctypes, importlib.util, json, os, platform, shutil, subprocess, sys, time
import numpy as np, cv2
from scipy import sparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import set_mesh, pics
HERE = set_mesh.HERE; GODOT = set_mesh.GODOT; F = lambda a: a.ctypes.data_as(ctypes.c_void_p); NONE = 255


def lib():
    """lay.c, built here; on a machine without a compiler (the Steam Machine), the same thing built elsewhere"""
    so = os.path.join(os.environ.get('LAY_DIR', os.path.expanduser('~/.cache')), 'mm_lay.so'); src = os.path.join(HERE, 'lay.c'); os.makedirs(os.path.dirname(so), exist_ok=True)
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src):
        cc = next((c for c in ('cc', 'gcc', 'clang') if shutil.which(c)), None); done = cc and subprocess.run([cc, '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', '-o', so, src, '-lm'], stderr=subprocess.DEVNULL).returncode == 0
        if not done: return ctypes.CDLL(os.path.join(HERE, 'lay.%s.so' % platform.machine()))
    return ctypes.CDLL(so)


def cam(at, w, h):
    a, b, f = at[3:6]; c, s, cp, sp = np.cos(b), np.sin(b), np.cos(a), np.sin(a); R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    if len(at) > 6 and at[6]: r = at[6]; R = R @ np.array([[np.cos(r), -np.sin(r), 0], [np.sin(r), np.cos(r), 0], [0, 0, 1]])
    t = np.tan(np.radians(f) / 2); return np.r_[at[:3], R.ravel(), t * w / h, t].astype(np.float32)


def to_view(c, P):
    q = (P - c[:3]) @ c[3:12].reshape(3, 3); z = -q[..., 2]; s = np.maximum(z, 1e-4); return q[..., 0] / s / c[12], q[..., 1] / s / c[13], z


def normals(T):
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def refine(T, W, C, limit, most=4000000):
    """cut long edges in half until every piece is small enough; both sides of an edge always agree"""
    for turn in range(16):
        a, b, c = T[:, 0], T[:, 1], T[:, 2]; mids = [(a + b) / 2, (b + c) / 2, (c + a) / 2]; cut = np.stack([np.linalg.norm((q - p)[:, :3], axis=1) > limit(m[:, :3]) for (p, q), m in zip(((a, b), (b, c), (c, a)), mids)], 1); n = cut.sum(1)
        if not n.any() or len(T) > most: break
        out, src = [T[n == 0]], [np.where(n == 0)[0]]; ab, bc, ca = mids
        for k in range(3):                                   # one edge
            i = np.where((n == 1) & cut[:, k])[0]; p = [a, b, c][k][i], [a, b, c][(k + 1) % 3][i], [a, b, c][(k + 2) % 3][i]; m = mids[k][i]; out += [np.stack([p[0], m, p[2]], 1), np.stack([m, p[1], p[2]], 1)]; src += [i, i]
        for k in range(3):                                   # two edges: k stays whole
            i = np.where((n == 2) & ~cut[:, k])[0]; p = [a, b, c][k][i], [a, b, c][(k + 1) % 3][i], [a, b, c][(k + 2) % 3][i]; m1, m2 = mids[(k + 1) % 3][i], mids[(k + 2) % 3][i]; out += [np.stack([p[0], p[1], m1], 1), np.stack([p[0], m1, m2], 1), np.stack([m2, m1, p[2]], 1)]; src += [i, i, i]
        i = np.where(n == 3)[0]; out += [np.stack([a[i], ab[i], ca[i]], 1), np.stack([ab[i], b[i], bc[i]], 1), np.stack([ca[i], bc[i], c[i]], 1), np.stack([ab[i], bc[i], ca[i]], 1)]; src += [i] * 4; j = np.concatenate(src); T, W, C = np.concatenate(out).astype(np.float32), W[j], C[j]
    return T, W, C


def blur(a, s):
    """a wide soft average of a float picture"""
    r = 2 * max(1, int(round(s))) + 1; a = np.ascontiguousarray(a, np.float32); shape = a.shape
    for _ in range(3): a = cv2.blur(a, (r, r), borderType=cv2.BORDER_REPLICATE)
    return a.reshape(shape)


def grow(m, r): return cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))) > 0


def steps(Z):
    """pixels beside a jump in distance: (the near side, the far side)"""
    z = np.minimum(Z, 5000); near = np.zeros(z.shape, bool); far = near.copy()
    for ax in (0, 1):
        a, b = np.take(z, range(z.shape[ax] - 1), ax), np.take(z, range(1, z.shape[ax]), ax); lo = np.minimum(a, b); j = abs(a - b) > .06 * lo + .06; s0, s1 = [slice(None)] * 2, [slice(None)] * 2; s0[ax], s1[ax] = slice(0, -1), slice(1, None)
        near[tuple(s0)] |= j & (a < b); near[tuple(s1)] |= j & (b < a); far[tuple(s0)] |= j & (a > b); far[tuple(s1)] |= j & (b > a)
    return near, far


def pick(img, x, y):
    h, w = img.shape[:2]; return img[np.clip(np.round(y).astype(int), 0, h - 1), np.clip(np.round(x).astype(int), 0, w - 1)]


def smooth_tap(img, x, y):
    x, y = np.asarray(x, np.float32), np.asarray(y, np.float32); one = x.ndim == 1
    if not one: return cv2.remap(img, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    n = len(x); m = -(-n // 16384) if n else 0
    if not n: return np.zeros((0, img.shape[2]), np.float32)
    X, Y = np.zeros(m * 16384, np.float32), np.zeros(m * 16384, np.float32); X[:n], Y[:n] = x, y; return cv2.remap(img, X.reshape(m, 16384), Y.reshape(m, 16384), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(-1, img.shape[2])[:n]


def box_mask(shape, boxes):
    """boxes in fractions of the picture: left, top, right, bottom (ellipse when a fifth value is 1)"""
    h, w = shape; m = np.zeros((h, w), bool); Y, X = np.mgrid[0:h, 0:w]
    for b in boxes:
        x0, y0, x1, y1 = b[0] * w, b[1] * h, b[2] * w, b[3] * h; m |= (((X - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2 + ((Y - (y0 + y1) / 2) / ((y1 - y0) / 2)) ** 2 < 1) if len(b) > 4 and b[4] else (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
    return m


def glob(names, pats):
    import fnmatch; return np.array([any(fnmatch.fnmatchcase(n, p) for p in pats) for n in names], bool)


def lay(T, W, C, names, cams, P, mend, L, log=print, rounds=14, eyes=None, ghost=None, gone=0, use=None, just=None, bare=None):
    """for every corner of every piece: which painting, and how much lighter or darker it has to be there"""
    K, h, w = P.shape[:3]; t0 = time.time(); N = normals(T)
    key = np.concatenate([np.round(T.reshape(-1, 3) * 500), np.round(np.repeat(N, 3, 0) * 12), np.repeat(W, 3)[:, None]], 1).astype(np.int32); _, first, ix = np.unique(np.ascontiguousarray(key).view(np.dtype((np.void, key.dtype.itemsize * key.shape[1]))).ravel(), return_index=True, return_inverse=True); ix = ix.reshape(-1, 3)
    V = T.reshape(-1, 3)[first]; NV = np.repeat(N, 3, 0)[first]; thing = np.repeat(W, 3)[first]; n = len(V); log('%d pieces, %d corners (%.0f s)' % (len(T), n, time.time() - t0))
    S = np.zeros((n, K), np.float32); col = np.zeros((n, K, 3), np.float32); Z, I = np.empty((h, w), np.float32), np.empty((h, w), np.int32); only = mend.get('only', []); skies = []
    wet = glob(names, mend.get('wet', []))[thing] & (abs(NV[:, 1]) > .9)      # what mirrors looks different from every side
    TT = T if ghost is None or not len(ghost) else np.ascontiguousarray(np.concatenate([T, ghost]), np.float32)
    haunted = mend.get('ghost_in', range(K)); TN = np.ascontiguousarray(np.concatenate([T, ghost[gone:]]), np.float32) if gone else TT      # paintings made since the ghost left the set
    for k in range(K):
        if use is not None and k not in use: skies.append(np.zeros((h, w), bool)) if just is not None else (L.see(F(TT if k in haunted else TN), len(TT if k in haunted else TN), F(cams[k]), w, h, F(Z), F(I)), skies.append(I < 0)); continue
        clean = bare is not None and k in mend.get('plate', {}).values(); TK = bare[0] if clean else bare[1] if bare is not None and k in mend['plate_of'] else TT if k in haunted else TN; L.see(F(TK), len(TK), F(cams[k]), w, h, F(Z), F(I)); near, far = steps(Z); lost = grow((I >= len(T)) & (I < len(T) + gone), 14) if gone and not clean and k in haunted else None; skies.append(I < 0)
        x, y, z = to_view(cams[k], V); u, v = (x + 1) * w / 2 - .5, (1 - y) * h / 2 - .5; ok = (z > .1) & (abs(x) < .999) & (abs(y) < .999)
        ray = cams[k][:3] - V; ray /= np.maximum(np.linalg.norm(ray, axis=1, keepdims=True), 1e-6); face = abs((ray * NV).sum(1)); px = 2 * cams[k][12] / w * z      # metres a pixel covers there
        seen = np.max([pick(Z, u + a, v + b) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))], 0); ok &= z < seen + .015 + .004 * z + 2 * px / np.maximum(face, .05)
        edge = np.clip(np.minimum(np.minimum(u, w - u), np.minimum(v, h - v)) / 60, 0, 1); s = np.where(ok, np.maximum(face, .02) ** .8 / px * edge, 0)
        f5, f12, n3 = grow(far, 4), grow(far, 12), grow(near, 4); mine = lambda m: pick(m, u, v); s *= np.where(mine(f5), .04 if eyes is None else .3, np.where(mine(f12), .35 if eyes is None else .85, 1)) * np.where(mine(n3), .6, 1); s *= mend.get('trust', {}).get(str(k), 1)
        if eyes is not None:                                 # a shot: the painting taken from most nearly the same side
            r2 = np.stack([e - V for e in eyes]); r2 /= np.maximum(np.linalg.norm(r2, axis=2, keepdims=True), 1e-6); turn = np.arccos(np.clip((r2 * ray).sum(2), -1, 1)).max(0); s = s * np.exp(-turn / np.where(wet, .07, .16)) * np.maximum(px, 1e-6) ** .4
        if k in mend.get('through', []): s = np.maximum(s, np.where((z > .1) & (abs(x) < .999) & (abs(y) < .999), 1e-9, 0))      # what this painting hides behind something, and nobody else shows: more of what hides it, rather than a dark hole
        if lost is not None: s = np.where(mine(lost), 0, s)
        bad = mend.get('not', {}).get(str(k)); s = np.where(pick(box_mask((h, w), bad), u, v), 0, s) if bad else s
        if just is not None: s = np.where(just[thing] == (k in mend['plate_of']), s, 0) if clean or k in mend['plate_of'] else np.where(just[thing], 0, s)
        if k in mend.get('lends', {}): s = np.where(glob(names, mend['lends'][k])[thing], s, 0)
        for pat, ks in only:
            if k not in ks: s[glob(names, [pat])[thing]] = 0
        S[:, k] = s; lv = np.clip(np.log2(np.maximum(.25 / np.maximum(px, 1e-6), 1)), 0, 7); small = P[k].astype(np.float32); acc = np.zeros((n, 3), np.float32); g = np.where(s > 0)[0]
        for l in range(8):
            wt = np.clip(1 - abs(lv[g] - l), 0, 1); m = g[wt > 0]; acc[m] += smooth_tap(small, (u[m] + .5) / 2 ** l - .5, (v[m] + .5) / 2 ** l - .5) * wt[wt > 0][:, None]; hh, ww = small.shape[0] // 2 * 2, small.shape[1] // 2 * 2; small = (small[:hh:2, :ww:2] + small[1:hh:2, :ww:2] + small[:hh:2, 1:ww:2] + small[1:hh:2, 1:ww:2]) / 4 if min(hh, ww) > 7 else small
        col[:, k] = acc
    log('seen by at least one painting: %.0f%% (%.0f s)' % (100 * (S.max(1) > 0).mean(), time.time() - t0)); E = np.unique(np.sort(np.concatenate([ix[:, [0, 1]], ix[:, [1, 2]], ix[:, [2, 0]]]), 1), axis=0); E = E[E[:, 0] != E[:, 1]]; A = np.concatenate([E, E[:, ::-1]]); deg = np.bincount(A[:, 0], minlength=n)[:, None] + 1e-6; G = sparse.csr_matrix((np.ones(len(A), np.float32), (A[:, 0], A[:, 1])), (n, n))
    best = S.max(1); has = best > 0; cost = np.where(S > 0, -np.log(np.maximum(S, 1e-12) / np.maximum(best, 1e-12)[:, None]), 60).astype(np.float32); lab = S.argmax(1); rng = np.random.default_rng(1)
    for r in range(rounds):                                  # neighbours like to share a painting
        q = np.where(has)[0]; vote = (G @ sparse.csr_matrix((np.ones(len(q), np.float32), (q, lab[q])), (n, K))).toarray(); new = (cost - 1.6 * vote / deg).argmin(1); go = rng.random(n) < .7; lab = np.where(go, new, lab)
    lab[~has] = NONE
    wt = S ** 2; wt /= np.maximum(wt.sum(1, keepdims=True), 1e-20); mean = (wt[..., None] * col).sum(1); mean[~has] = 0
    for _ in range(10):                                      # one quiet light over every surface
        s = G @ mean; c = G @ has.astype(np.float32)[:, None]; mean = np.where(has[:, None], .5 * mean + .5 * (s + mean) / (c + 1), 0).astype(np.float32)
    lum = lambda a: a @ np.array([.3, .5, .2], np.float32) + 9; off = np.where(S > 0, np.clip(lum(mean)[:, None] / lum(col), .5, 1.9), 1).astype(np.float32); off[glob(names, mend.get('as_painted', []))[thing]] = 1      # a tree's crown has sky between its leaves: evening its light out draws the crown's outline on the sky
    # what no painting shows: from the same thing, then from things of its name, then from its neighbours
    import re
    stem = np.unique([re.sub(r'[\d_.]+', '', x) for x in names], return_inverse=True)[1][thing]; fill = np.zeros((n, 3), np.float32); know = has.copy(); fill[has] = mean[has]
    for _ in range(40):
        c = G @ know.astype(np.float32)[:, None]; g = ~know & (c[:, 0] > 0)
        if not g.any(): break
        s = G @ (fill * know[:, None]); fill[g] = (s[g] / c[g]) * .985; know |= g
    side = (NV[:, 1] > .5) * 1 + (NV[:, 1] < -.5) * 2; grp = stem * 3 + side; tally = lambda i, m, v: (np.stack([np.bincount(i, v[:, z], m) for z in range(3)], 1), np.bincount(i, minlength=m)[:, None].astype(float)); s, c = tally(grp[has], grp.max() + 1, mean[has]); g = ~know & (c[grp, 0] > 20); fill[g] = (s / np.maximum(c, 1))[grp[g]] * .8; know |= g
    base = np.zeros((n, 3), np.float32); base[ix.ravel()] = np.repeat(C, 3, 0); cell = lambda b: (np.clip(b * 7.99, 0, 7).astype(int) @ [64, 8, 1]); s, c = tally(cell(base[has]), 512, mean[has]); g = ~know; m = mean[has].mean(0); cc = cell(base[g]); fill[g] = np.where(c[cc] > 30, s[cc] / np.maximum(c[cc], 1), m) * .75
    ids = lab[ix].astype(np.uint8); M = np.ones((len(T), 3, 3), np.float32)
    for j in range(3):
        k = np.minimum(ids[:, j], K - 1); own = off[ix[:, j], k]
        for i in range(3): vis = S[ix[:, i], k] > 0; M[:, i, j] = np.where(vis, off[ix[:, i], k], own)
    log('laid (%.0f s)' % (time.time() - t0)); return ids, M, fill[ix], skies


def sky(P, cams, open_sky, mend, H=2048, first=None, skip=()):
    """all painted skies as one: every direction from the painting that shows it best (first: the painting a shot leans on)"""
    K, h, w = P.shape[:3]; W2 = 2 * H; v, u = np.mgrid[0:H, 0:W2]; th = (v + .5) / H * np.pi; ph = ((u + .5) / W2 - .5) * 2 * np.pi; D = np.stack([np.sin(ph) * np.sin(th), np.cos(th), -np.cos(ph) * np.sin(th)], -1).astype(np.float32); out = np.zeros((H, W2, 3), np.float32); low = out.copy(); sumw = np.zeros((H, W2, 1), np.float32); lows = []; trust = lambda k: 40. if first is not None and k in first else mend.get('sky_trust', {}).get(str(k), 1)
    for k in range(K):
        if k in skip: continue
        m = open_sky[k].copy(); m &= ~grow(~m, 6); pic = P[k]; whole = first is not None and k in first and mend.get('sky_whole')
        if whole: m[:] = True                                # a camera that hardly leaves this painting: its tree tops stay in its sky, and what a step to the side lets out is more of the same tree
        elif first is not None and k in first and mend.get('sky_mend'): hole = cv2.morphologyEx(np.pad(m, 80, mode='edge').astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (91, 91)))[80:-80, 80:-80].astype(bool) & ~m; pic = without(P[k], hole, never=~m); m |= hole
        kept = blur((~box_mask((h, w), mend.get('sky_not', {}).get(str(k), []))).astype(np.float32), 34); q = D @ cams[k][3:12].reshape(3, 3).astype(np.float32); z = -q[..., 2]; ok = z > .05; s = np.where(ok, z, 1); x, y = q[..., 0] / s / cams[k][12], q[..., 1] / s / cams[k][13]; ok &= (abs(x) < .995) & (abs(y) < .995); a, b = (x + 1) * w / 2 - .5, (1 - y) * h / 2 - .5
        soft = np.clip(blur(m.astype(np.float32), 5) * 2 - 1, 0, 1) * np.clip(kept * 2 - 1, 0, 1); wt = np.where(ok, smooth_tap(np.dstack([soft] * 3), a, b)[..., 0] * np.clip((1 - abs(x)) * 6, 0, 1) * np.clip((1 - abs(y)) * 6, 0, 1), 0)
        if wt.max() <= 0: continue
        if mend.get('sky_low') and not (first is not None and k in first): wt = wt * np.clip((D[..., 1] - mend['sky_low']) / .08, 0, 1)
        c = np.where(wt[..., None] > 0, smooth_tap(pic.astype(np.float32), a, b), 0).astype(np.float32); lw = blur(wt, 40)[..., None]; lc = blur(c * wt[..., None], 40) / np.maximum(lw, 1e-4); lows.append((k, wt, c.astype(np.float16), lc.astype(np.float16)))
    for k, wt, c, lc in lows: g = wt[..., None] ** 2 * trust(k); low += lc * g; sumw += g
    low /= np.maximum(sumw, 1e-6); tot = np.zeros((H, W2, 1), np.float32); top = np.max([wt * (3 if trust(k) > 2 else 1) for k, wt, _, _ in lows], 0)
    for k, wt, c, lc in lows: ww = wt * (3 if trust(k) > 2 else 1); g = (np.clip(1 - (top - ww) / .25, 0, 1) * wt)[..., None]; out += g * (low + c - lc); tot += g
    known = tot[..., 0] > .02; out /= np.maximum(tot, 1e-6); fine = np.where(known[..., None], out - blur(out * known[..., None], 30) / np.maximum(blur(known.astype(np.float32), 30)[..., None], 1e-3), 0); a, m = out * known[..., None], known[..., None].astype(np.float32); done = known.copy()
    for s in (8, 24, 70, 200, 500):                          # nothing painted there: the light from round about …
        r = blur(np.concatenate([a, m], -1), s); f = r[..., :3] / np.maximum(r[..., 3:], 1e-5); g = (~done) & (r[..., 3] > .02); out[g] = f[g]; done |= g
    hole = ~known; fill = np.zeros_like(out); have = np.zeros((H, W2), bool)
    for dx, dy in ((420, 0), (-420, 0), (700, 40), (-700, -40), (1100, 0), (-1100, 60), (300, 200), (-300, -200), (1500, 0)):      # … and clouds from farther along
        g = hole & ~have & np.roll(known, (dy, dx), (0, 1)); fill[g] = np.clip(np.roll(fine, (dy, dx), (0, 1))[g] * .6, -14, 14); have |= g
    edge = blur(hole.astype(np.float32), 6)[..., None]; out = out + fill * edge * np.clip((H * .52 - v) / 60, 0, 1)[..., None]; return np.clip(out, 0, 255).astype(np.uint8)


def slim(pic, near, wide=27):
    """only the lamp post itself, inside the ground it stands on: what is thin, darker than both sides and long, and the small bright lamp. A wide hole beside the sun would be filled with a second sun"""
    a = pic.astype(np.uint8); hat = lambda how, w, h: cv2.morphologyEx(a, how, np.ones((h, w), np.uint8)); line = lambda m, w, h: cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((h, w), np.uint8)) > 0
    post = line(hat(cv2.MORPH_BLACKHAT, wide, 1).max(2) > 34, 1, 41); arm = line(hat(cv2.MORPH_BLACKHAT, 1, wide).max(2) > 34, 11, 1); hot = (a.min(2) > 120) & (hat(cv2.MORPH_TOPHAT, wide * 2, 1).max(2) > 60) & (hat(cv2.MORPH_TOPHAT, 1, wide).max(2) > 60); up = np.zeros_like(near)
    n, lab, st, _ = cv2.connectedComponentsWithStats(near.astype(np.uint8), connectivity=8)
    for x, y, w, h, _ in st[1:]: up[y:y + int(h * .34), x:x + w] = True      # an arm and a lamp are only at the top of it
    return grow((post | ((arm | line(hot, 5, 3)) & up)) & near, 4)


def without(src, m, ways=(60, -60, 100, -100, 150, -150, 210, -210, 280, -280), never=None):
    """a painting with something in it taken out: the broad light carried in from round the hole, the small detail from beside it"""
    h, w = src.shape[:2]; Y, X = np.mgrid[0:h, 0:w]; soft = lambda a, s: cv2.blur(cv2.blur(a, (s, s)), (s, s)); src = src.astype(np.float32); k = (~m).astype(np.float32); todo = m.copy(); never = m if never is None else never | m
    fine = np.clip((src + 5) / (soft(src * k[..., None], 91) / np.maximum(soft(k, 91), 1e-3)[..., None] + 5), 0, 7); det = np.ones_like(src)
    for dx in ways:
        x2 = np.clip(X + dx, 0, w - 1); g = todo & (X + dx >= 0) & (X + dx < w) & ~never[Y, x2]; f = np.minimum(cv2.distanceTransform(g.astype(np.uint8), cv2.DIST_L2, 3) / 8, 1)[..., None]; det *= np.where(g[..., None], fine[Y, x2] ** f, 1); todo &= ~g
    a = src * k[..., None]; low = np.zeros_like(src); have = np.zeros((h, w), np.float32)
    for s in (9, 21, 45, 91, 181, 361, 721): e = soft(k, s); g = np.clip(e * 4, 0, 1) * (1 - have); low += (soft(a, s) / np.maximum(e, 1e-3)[..., None]) * g[..., None]; have += g
    low = np.where(m[..., None], cv2.GaussianBlur(np.where(m[..., None], low, src), (0, 0), 5), src); return np.clip((low + 5) * det - 5, 0, 255).astype(np.uint8)


def see_place(L, T, ids, M, fill, cams, P, S, at, w=1280, h=720, over=2):
    c = cam(at, w, h); ww, hh = w * over, h * over; Z, I, o = np.empty((hh, ww), np.float32), np.empty((hh, ww), np.int32), np.empty((hh, ww, 3), np.float32); L.see(F(T), len(T), F(c), ww, hh, F(Z), F(I)); L.look(F(T), F(ids), F(M), F(fill), F(cams), F(P), len(P), P.shape[2], P.shape[1], F(S) if S is not None else None, S.shape[1] if S is not None else 0, S.shape[0] if S is not None else 0, F(c), ww, hh, F(Z), F(I), F(o)); return np.clip(o.reshape(h, over, w, over, 3).mean((1, 3)), 0, 255).astype(np.uint8)


def mends_of(place):
    f = os.path.join(HERE, 'mends', place); m = json.load(open(f + '.json')) if os.path.exists(f + '.json') else {}; mod = None
    if os.path.exists(f + '.py'): s = importlib.util.spec_from_file_location('mend', f + '.py'); mod = importlib.util.module_from_spec(s); s.loader.exec_module(mod)
    return m, mod


def paintings(plan, folder, most=None):
    ks = [k for k in range(min(len(plan['angles']), most or 99)) if os.path.exists('%s/v%03d.png' % (folder, k))]; assert ks and ks == list(range(len(ks))), 'an angle in between has no painting'
    P = np.stack([pics.read('%s/v%03d.png' % (folder, k)) for k in ks]); return P, np.stack([cam(plan['angles'][k]['at'], P.shape[2], P.shape[1]) for k in ks])


def ahead(T, looks, wide=1.12):
    """pieces that some camera of a shot has in its picture"""
    ok = np.zeros(len(T), bool)
    for at in looks:
        c = cam(at, 1280, 540); x, y, z = to_view(c, T); z0 = z > .05; o = ((~z0).all(1)) | ((x > wide) & z0).all(1) | ((x < -wide) & z0).all(1) | ((y > wide * 1.35) & z0).all(1) | ((y < -wide * 1.35) & z0).all(1); ok |= ~o
    return ok


def build(place, painted, model=None, looks=None, fine=.016, log=print, first=None, use=None, gone_too=(), just=(), sky_not=None, lends=None, own_mend=None, front=(), front_of=None):
    """the whole place, or (looks: cameras along a shot) only what that shot sees, painted for that shot"""
    L = lib(); plan = json.load(open(os.path.join(HERE, 'plans', place + '.json'))); mend, made = mends_of(place); P, cams = paintings(plan, painted, mend.get('paintings')); P = made.better(P) if made and hasattr(made, 'better') else P; plan['drop'] = [d for d in plan.get('drop', []) if not glob([d.rstrip('*')], mend.get('ghost', []))[0]]; T, C, W, names, glass = set_mesh.load(plan, model or os.path.join(GODOT, 'assets/3d/locales', mend['model'] + '.glb'), mend.get('drop', []))
    T = made.shape(T, W, names) if made and hasattr(made, 'shape') else T      # what the paint has larger than the set
    for name, kind, a, b in mend.get('call', []):            # shapes the plan adds have numbers for names
        names = [name + '_' + n.rsplit('_', 1)[1] if n.startswith(kind) and a <= int(n.rsplit('_', 1)[1]) < b else n for n in names]
    if 'within' in mend: lo, hi = np.array(mend['within']).reshape(2, 3); m = T.mean(1); q = ((m > lo) & (m < hi)).all(1); T, C, W = T[q], C[q], W[q]
    n0 = len(cams); plates = made.plates(P, cams, L, T, W, names) if made and hasattr(made, 'plates') else []      # paintings with what stands in front taken out, for what lies behind it
    if len(front):                                           # what stands before everything else in a shot's own painting, taken out of it for what lies behind
        h, w = P.shape[1:3]; TF = np.ascontiguousarray(T, np.float32); hit = glob(names, list(front)); thin = glob(names, mend.get('thin', [])); just = list(just) + list(front)
        for of in front_of or first: Z, I = np.empty((h, w), np.float32), np.empty((h, w), np.int32); L.see(F(TF), len(TF), F(cams[of]), w, h, F(Z), F(I)); m = grow((I >= 0) & (hit & ~thin)[W[np.maximum(I, 0)]], mend.get('front_grow', 11)); post = slim(P[of], grow((I >= 0) & (hit & thin)[W[np.maximum(I, 0)]], 26)) if thin.any() else np.zeros((h, w), bool); plates.append((of, without(cv2.inpaint(P[of], post.astype(np.uint8), 7, cv2.INPAINT_TELEA) if post.any() else P[of], m)))
    for of, pic in plates: mend.setdefault('plate', {})[of] = len(cams); mend.setdefault('not', {})[str(len(cams))] = mend.get('not', {}).get(str(of), []); P = np.concatenate([P, pic[None]]); cams = np.concatenate([cams, cams[of][None]])
    if len(front): use = None if use is None else list(use) + [mend['plate'][k] for k in front_of or first if front_of is None or k in use]; first = [mend['plate'][k] for k in first]
    if sky_not: mend.setdefault('sky_not', {}).update(sky_not)
    mend.update(own_mend or {})                              # what only this shot mends its own way
    lends = {int(k): v for k, v in (lends or {}).items()}; mend['lends'] = lends      # a painting that gives a shot only certain things
    gone = glob(names, mend.get('ghost', []))[W]; ghost = T[gone]; took = len(ghost); T, C, W = T[~gone], C[~gone], W[~gone]; OT = np.zeros((0, 3, 5), np.float32); OW = np.zeros(0, int)      # a ghost still hides what stood behind it when the angles were painted
    if made and hasattr(made, 'add'):
        t, c, wh, nn, uv = made.add(); q = glob(nn, mend.get('own', []))[wh]; OT, OW = np.concatenate([t[q], uv[q]], 2), wh[q] + len(names); T, C, W, names = np.concatenate([T, t[~q]]), np.concatenate([C, c[~q]]), np.concatenate([W, wh[~q] + len(names)]), names + nn
    eyes = np.array([a[:3] for a in looks], float) if looks else np.concatenate([cams[:, :3], np.array(mend.get('near', np.zeros((0, 3))), float).reshape(-1, 3)]); far = lambda m: np.min([np.linalg.norm(m - e, axis=1) for e in eyes], 0); size = lambda m: np.clip(fine * far(m), .09, 8.)
    whole, WW = T, W; out = glob(names, list(gone_too)); jm = None; bare = None
    if len(gone_too): q = ~out[W]; T, W, C = T[q], W[q], C[q]
    if len(gone_too) and len(OT): q = ~out[OW]; OT, OW = OT[q], OW[q]
    if any(n.startswith('Card_') for n in just) and hasattr(made, 'cards'):
        t, nn, wh = made.cards(P, cams, just); T, C, W, names = np.concatenate([T, t]), np.concatenate([C, np.full((len(t), 3), .1, np.float32)]), np.concatenate([W, wh + len(names)]), list(names) + nn
    if looks: q = ahead(T, looks); T, W, C = T[q], W[q], C[q]
    for k in ((8, 3) if looks else ()):                      # what a shot cannot have in its picture goes early
        T, W, C = refine(T, W, C, lambda m: size(m) * k); q = ahead(T, looks); T, W, C = T[q], W[q], C[q]
    base = T, W, C; hides = np.concatenate([ghost, whole]) if looks else ghost; hot = None; level = lambda m: np.clip(np.round(np.log2(size(m) * 5) * 2), -20, 20).astype(np.int64)
    def cells(m, lv): return (np.floor(m / (2. ** (lv / 2))[:, None]).astype(np.int64) @ np.array([73856093, 19349663, 83492791])) * 64 + lv + 32
    for turn in ((0, 1) if looks else (1,)):                 # a shot is laid twice: once to find where paintings meet or end, then finely there and in big pieces elsewhere
        T, W, C = base; T, W, C = refine(T, W, C, size if not looks else (lambda m: size(m) * 1.3) if not turn else (lambda m: size(m) * np.where(hot[cells(m, level(m)) & 0x3ffffff], 1, 3.6))); T = np.ascontiguousarray(T, np.float32); log('cut into %d' % len(T))
        if looks:                                            # only what is really in sight; the rest still hides things from the painted angles
            hit = np.zeros(len(T) + 1, bool); A = np.ascontiguousarray(np.concatenate([T, OT[..., :3]]), np.float32); Z, I = np.empty((1200, 2400), np.float32), np.empty((1200, 2400), np.int32); way = [np.array(looks[0], float)]
            for a, b in zip(looks[:-1], looks[1:]): way += [np.array(a, float) + (np.array(b, float) - np.array(a, float)) * t for t in (.25, .5, .75, 1.)]
            for at in way: L.see(F(A), len(A), F(cam([*at[:5], at[5] * 1.1], 2400, 1200)), 2400, 1200, F(Z), F(I)); hit[np.where((I < 0) | (I >= len(T)), len(T), I)] = True
            hit = hit[:-1]; key = (np.round(T.reshape(-1, 3) * 500).astype(np.int64) @ np.array([73856093, 19349663, 83492791])).reshape(-1, 3)      # and whatever touches it, for the slivers between two looks
            for ring in range(2): tab = np.zeros(0x4000000, bool); tab[key[hit] & 0x3ffffff] = True; hit |= tab[key & 0x3ffffff].any(1)
            T, W, C = np.ascontiguousarray(T[hit]), W[hit], C[hit]
        if just: jm = glob(names, just); mend['plate_of'] = list(mend['plate'].keys()); out = glob(names, list(gone_too)); q = ~(jm | out)[WW]; q2 = ~out[WW]; bare = [np.ascontiguousarray(np.concatenate(a), np.float32) for a in ([T[~jm[W]], whole[q]], [T, ghost[:took], whole[q2]])]
        ids, M, fill, skies = lay(T, W, C, names, cams, P, mend, L, log=log, eyes=eyes if looks else None, ghost=hides, gone=int(took), use=use, just=jm, bare=bare)
        if not turn and looks:
            d = np.stack([M[:, i, i] for i in range(3)], 1); meet = (ids != ids[:, :1]).any(1) | (np.ptp(d, 1) > .12); m = T[meet].reshape(-1, 3); m = np.concatenate([m, T[meet].mean(1)]); lv = level(m); hot = [cells(m, lv + e) for e in (0, 1, -1)]
            for ax in range(3):
                for s in (-1, 1): o = np.zeros(3); o[ax] = s; hot.append(cells(m + o * (2. ** (lv / 2))[:, None] * .5, lv))
            h = np.concatenate(hot); hot = np.zeros(0x4000000, bool); hot[h & 0x3ffffff] = True; log('paintings meet in %.0f%% of it' % (100 * meet.mean()))
    if len(OT): OT, OW, _ = refine(OT, OW, np.zeros((len(OT), 3), np.float32), lambda m: np.maximum(size(m), .3)); t = OT[..., :3]; n = np.repeat(normals(t), 3, 0); l = made.light(t.reshape(-1, 3), n).reshape(-1, 3, 1); T = np.concatenate([T, t]); W = np.concatenate([W, OW]); ids = np.concatenate([ids, np.full((len(t), 3), 254, np.uint8)]); M = np.concatenate([M, np.ones((len(t), 3, 3), np.float32)]); fill = np.concatenate([fill, np.concatenate([OT[..., 3:5], l], 2)]).astype(np.float32); P = np.concatenate([P, made.atlas(P)[None]])
    wet = np.zeros(len(names), np.uint8); wet[glob(names, mend.get('wet', []))] = 1; wet[glob(names, mend.get('water', []))] = 2; wet[glob(names, mend.get('as_painted', []))] = 3
    return dict(wet=wet[W], T=np.ascontiguousarray(T, np.float32), W=W, ids=ids, M=M.astype(np.float32), fill=fill.astype(np.float32), cams=cams, names=names, P=P, neon=made.neon(P) if made and hasattr(made, 'neon') and 'Neon_*' not in gone_too else None, NEON=getattr(made, 'NEON', None), sky=sky(P[:len(cams)], cams, skies, mend, first=first, skip=list(mend['plate_of'] if just else range(n0, len(cams))) + list(lends)) if mend.get('sky', True) else None)


def keep(b, out):
    os.makedirs(out, exist_ok=True); np.savez(out + '/laid.npz', **{k: b[k] for k in ('T', 'W', 'ids', 'M', 'fill', 'cams', 'wet')}); json.dump(b['names'], open(out + '/names.json', 'w')); np.save(out + '/paint.npy', b['P'])
    if b['sky'] is not None: pics.save(out + '/sky.png', b['sky'])
    if b['neon'] is not None: pics.save(out + '/neon.png', b['neon']); json.dump(b['NEON'], open(out + '/neon.json', 'w'))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--place', required=True); ap.add_argument('--painted', required=True); ap.add_argument('--model'); ap.add_argument('--work', required=True); ap.add_argument('--fine', type=float, default=.016); ap.add_argument('--shots', help='a json: {"name": {"looks": [[x,y,z,pitch,yaw,fov], ...]}}'); ap.add_argument('--only'); a = ap.parse_args()
    if not a.shots: keep(build(a.place, a.painted, a.model, fine=a.fine), a.work); return
    for n, s in json.load(open(a.shots)).items():
        if n[0] != '_' and (not a.only or n in a.only.split(',')): print(n); keep(build(a.place, a.painted, a.model, looks=s['looks'], fine=s.get('fine', a.fine), first=s.get('first'), use=s.get('use'), gone_too=s.get('gone', ()), just=s.get('just', ()), sky_not=s.get('sky_not'), lends=s.get('lends'), own_mend=s.get('mend'), front=s.get('front', ()), front_of=s.get('front_of')), a.work + '/' + n)


if __name__ == '__main__': main()
