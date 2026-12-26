#!/usr/bin/env python3
"""see_behind.py — what stands behind the first thing in a painting (draft 1, 2026-12-26).

Andy: "I like depth and motion and using the space." When the camera leaves the painter's spot, it sees past the edge of a
chair: carpet, a table, the wall. The 3D place knows what is there and how far; Andy's other paintings of the same room
know what it looks like. This finds, for every spot of a painting, the first three surfaces along the painter's ray, and
takes the paint of the second and the third from whichever other painting sees them best. What none of them sees is filled
in from the same thing's own paint. Nothing is painted anew, and what the painter saw stays as it is.

  python3 godot/tools/splat/see_behind.py --place v5_dambrosios_formal --painted DIR --out DIR [--only t14,back] [--jobs 3]

then lay_depth.py --place … --behind DIR. DIR of --painted holds the painter's own pictures (back/vNNN.png or vNNN.back.png),
never the finished copies. rooms/PLACE.json needs "behind": {"glb": the place, "skip": names of small things that the
painter set elsewhere, "cloth": names of hangings (the first group is the table), "solid": what a cloth never covers}.
About three minutes a picture on a slow machine; it only has to run when a painting changes.
"""
import argparse, json, os, re, sys
import numpy as np
import cv2
import trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lay_room import W, H, turn, rays, outline, far_along, ball, fill
from pics import read
LOOK = np.array([.299, .587, .114], np.float32)
OPEN = dict(xW=-1e3, xE=1e3, yF=0., yC=1e3, zN=-1e3, zS=1e3)
yy, xx = np.mgrid[0:H, 0:W].astype(float)


# ---- the place, seen from a painter's spot
def soup(glb):
    s = trimesh.load(glb, process=False); T, I, names = [], [], []
    for n in s.graph.nodes_geometry:
        M, g = s.graph[n]; m = s.geometry[g]; F = m.faces if np.linalg.det(M[:3, :3]) > 0 else m.faces[:, ::-1]; T.append((m.vertices @ M[:3, :3].T + M[:3, 3])[F]); I.append(np.full(len(F), len(names))); names.append(str(n))
    return np.concatenate(T), np.concatenate(I), names


def seen(cam, T, I, near=.12):
    """the triangles on the canvas: corners, one over the distance, whose it is, whether it faces the lens"""
    q = (T - np.array(cam[:3])) @ turn(cam[3], cam[4], cam[6]); face = (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) * q[:, 0]).sum(1) < 0; z = -q[..., 2]; f = H / 2 / np.tan(np.radians(cam[5]) / 2); out = []
    for i in np.where((z > near).any(1))[0]:
        ps = [q[i]]
        if not (z[i] > near).all():                          # cut off what lies behind the lens
            r = []
            for a in range(3):
                A, B = q[i][a], q[i][(a + 1) % 3]; za, zb = -A[2], -B[2]
                if za > near: r.append(A)
                if (za > near) != (zb > near): r.append(A + (B - A) * (near - za) / (zb - za))
            ps = [np.array([r[0], r[j], r[j + 1]]) for j in range(1, len(r) - 1)]
        for p in ps:
            zz = -p[:, 2]; x = W / 2 + f * p[:, 0] / zz; y = H / 2 - f * p[:, 1] / zz
            if x.max() > 0 and x.min() < W and y.max() > 0 and y.min() < H: out.append((x, y, 1 / zz, I[i], face[i]))
    return out


def nearest(ts, may=None):
    N = np.zeros((H, W), np.float32); G = np.full((H, W), -1, np.int32)
    for x, y, iz, g, front in ts:
        if may is not None and not front: continue
        x0, x1 = max(int(np.floor(x.min() - .5)), 0), min(int(np.ceil(x.max() + .5)), W - 1); y0, y1 = max(int(np.floor(y.min() - .5)), 0), min(int(np.ceil(y.max() + .5)), H - 1); d = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
        if x1 < x0 or y1 < y0 or abs(d) < 1e-9: continue
        X = np.arange(x0, x1 + 1) + .5; Y = (np.arange(y0, y1 + 1) + .5)[:, None]; a = ((x[1] - X) * (y[2] - Y) - (x[2] - X) * (y[1] - Y)) / d; b = ((x[2] - X) * (y[0] - Y) - (x[0] - X) * (y[2] - Y)) / d; c = 1 - a - b; m = (a >= 0) & (b >= 0) & (c >= 0)
        if not m.any(): continue
        n = a * iz[0] + b * iz[1] + c * iz[2]; s = (slice(y0, y1 + 1), slice(x0, x1 + 1)); m &= n > N[s]
        if may is not None: m &= may(s, n, g)
        N[s] = np.where(m, n, N[s]); G[s] = np.where(m, g, G[s])
    return N, G


def hangs(S, N, near):
    """how far a painted cloth reaches: its outline, and down to its hem, known where nothing nearer stands before it and in between from beside it"""
    h = np.zeros((H, W), np.uint8); cv2.fillPoly(h, [cv2.convexHull(np.concatenate(cv2.findContours(S.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]))], 1); xs = np.where(S.any(0))[0]; low = H - 1 - S[::-1, xs].argmax(0); free = (N[np.minimum(low + 6, H - 1), xs] < near * 1.02) & (low < H - 8)
    if free.sum() <= max(20, .15 * len(xs)): return h > 0
    hem = np.interp(np.arange(W), xs[free], low[free].astype(float)); least = np.zeros(W, np.float32); least[xs[~free]] = low[~free]; own = np.ones(W, bool); own[xs[free]] = False; hem = np.where(own, np.maximum(hem, cv2.dilate(least[None], np.ones((1, 121), np.uint8))[0]), hem)      # where something hides it, never higher than it is seen to hang beside there
    return (h > 0) & (np.arange(H)[:, None] <= hem + 2)


def flat(cam, a):
    """a tablecloth that only the painter put there ("as": its name): the place gets it for this angle, so that it goes on under what stands on it"""
    out = []
    for l in a['line']:
        l = np.array(l, float); ring = np.array(cam[:3]) + rays(cam, l[:, 0], l[:, 1]) * far_along(cam, a['at'], OPEN, rays(cam, l[:, 0], l[:, 1]))[:, None]; mid = ring.mean(0)
        for p, q in zip(ring, np.roll(ring, -1, 0)): out.append([mid, p, q] if np.cross(p - mid, q - mid) @ (np.array(cam[:3]) - mid) > 0 else [mid, q, p])
    return np.array(out)


def three(R, k, cam, add, T, I, names, pic):
    """the first, second and third surface of angle k"""
    for a in add:
        if a.get('as'): t = flat(cam, a); T, I = np.concatenate([T, t]), np.concatenate([I, np.full(len(t), names.index(a['as']))])
    laid = [l for a in add if a.get('as') for l in a['line']]; add = [a for a in add if not a.get('as')]; b = R['behind']; no = '|'.join(p for p in (b.get('skip'), b.get('without', {}).get(str(k))) if p); keep = np.array([not re.search(no, n) for n in names]) if no else np.ones(len(names), bool); ok = keep[I]; ts = seen(cam, T[ok], I[ok]); N, G = nearest(ts); stood = np.zeros((H, W), bool); round_ = stood.copy()
    # the painter's wall may end before the place's: right of that edge the picture already shows what is behind ("open")
    ends = next((P.get('open', []) for P in R['pictures'].values() if P['from'] == k), []); gone = np.zeros((H, W), bool); wall = np.array([False] * (len(names) + 1))
    if ends:
        for e in ends: gone |= outline(e['line']) > .5; wall[:-1] |= np.array([bool(re.search(e['what'], n)) for n in names])
        n2, g2 = nearest(ts, lambda s, n, g: ~(gone[s] & wall[g])); q = gone & wall[G]; N, G = np.where(q, n2, N).astype(np.float32), np.where(q, g2, G)
    for a in add:                                            # what the painter put there and the place doesn't have
        m = cv2.dilate((outline(a['line']) > .4).astype(np.uint8), ball(a.get('grow', 1))) > 0; t = far_along(cam, a['at'], OPEN, rays(cam, xx, yy)); m &= (t > .05) & (1 / np.maximum(t, .05) > N); N = np.where(m, 1 / np.maximum(t, .05), N).astype(np.float32); stood |= m; round_ |= m & bool(a.get('round'))
    # a painted tablecloth hangs a hand wider than the place's: what is painted as cloth goes with its table, and where the place's stands out past it, it doesn't
    hang = [re.match(b['cloth'], n) if b.get('cloth') else None for n in names]; tables = sorted({m[1] for m in hang if m}); M = {t: np.isin(G, [i for i, m in enumerate(hang) if m and m[1] == t]) for t in tables}; few = {t: m for t, m in M.items() if m.sum() > 150}; M = {t: m for t, m in few.items() if m.sum() > 1500}; wider = np.zeros((H, W), bool); less = wider.copy(); hull = {}
    halo = cv2.dilate(stood.astype(np.uint8), ball(8)) > 0      # the shine round a glass is no cloth
    under = []
    if M:
        s = cv2.GaussianBlur(pic, (0, 0), 1.5); l = s @ LOOK; like = ((l > 26) & (s[..., 1] > .5 * s[..., 0]) & (s[..., 2] > .26 * s[..., 0])) | (l > 120); solid = np.array([bool(re.search(b.get('solid', '^$'), n)) for n in names]); block = np.where(G >= 0, solid[np.maximum(G, 0)], False); hung = np.any(list(M.values()), 0)
        far = {t: cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5) for t, m in few.items()}; least = np.min(list(far.values()), 0)
        drawn = {}                                           # whose edge somebody traced: nothing is guessed there
        for l in next((P.get('cloths', []) for P in R['pictures'].values() if P['from'] == k), []) + laid: q = outline([l]) > .5; t = max(few, key=lambda t: (few[t] & q).sum()); drawn[t] = q; M.setdefault(t, few[t])
        for t in sorted(M, key=lambda t: np.median(N[M[t]])):
            if t in drawn:
                q, m = drawn[t], M[t]; hull[t] = q; ys, xs = np.where(m & q & ~stood); seed = np.ones((H, W), np.uint8); seed[ys, xs] = 0; lab = cv2.distanceTransformWithLabels(seed, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)[1]; tn = np.zeros(lab.max() + 1, np.float32); tg = np.zeros(lab.max() + 1, np.int32); tn[lab[ys, xs]] = N[ys, xs]; tg[lab[ys, xs]] = G[ys, xs]; tn = tn[lab]; high = far_along(cam, {'y': T[np.isin(I, [i for i, h in enumerate(hang) if h and h[1] == t])][..., 1].max()}, OPEN, rays(cam, xx, yy)); high = 1 / np.maximum(high, .05); ty, tx = np.zeros((2, lab.max() + 1), np.float32); ty[lab[ys, xs]], tx[lab[ys, xs]] = ys, xs; tn = np.where((high < tn) & (high > tn * .75) & (np.median(N[ys, xs]) > .45) & (ty[lab] - yy > .6 * abs(tx[lab] - xx)), high, tn).astype(np.float32)      # past its far edge a near table's painted cloth lies as flat as the table
                e = q & ~m & ~stood & ~(block & (N > tn * .97)) & (tn > N); N = np.where(e, tn, N).astype(np.float32); G = np.where(e, tg[lab], G); wider |= e; less |= m & ~q & ~stood; under.append((q, tn, tg[lab], np.array([i for i, h in enumerate(hang) if h and h[1] == t]))); continue
            # what only brushes the table is something else that shines
            m = M[t]; mid = np.median(N[m]); c = (like & (far[t] < 30 + 75 * min(mid / .45, 1)) & ~(hung & ~m) & ~(block & (N > mid * .95)) & ~halo).astype(np.uint8); c = cv2.morphologyEx(c, cv2.MORPH_CLOSE, ball(9)); c[halo] = 0; L = cv2.connectedComponents(c)[1]; on, many = np.unique(L[m & (L > 0)], return_counts=True); size = np.bincount(L.ravel()); S = np.isin(L, on[(many > 4000) | (many > .35 * size[on])]) if len(on) else np.zeros((H, W), bool); whole = cv2.morphologyEx((S | (halo & m & like) | (stood & m)).astype(np.uint8), cv2.MORPH_CLOSE, ball(16)) > 0; ys, xs = np.where(m & whole)
            if len(ys) < 500: continue
            mine = (S if S.any() else whole & m) & (far[t] <= least + 1); q = cv2.connectedComponents(cv2.morphologyEx(mine.astype(np.uint8), cv2.MORPH_OPEN, ball(5)))[1]; big = np.bincount(q.ravel(), minlength=2); big[0] = 0; own = np.bincount(q.ravel(), weights=m.ravel(), minlength=2); mine &= np.isin(q, [i for i in range(1, len(big)) if i == big.argmax() or own[i] > .5 * big[i]]); hull[t] = hangs(mine if mine.any() else whole & m, N, mid)      # not where another table's cloth is nearer
            seed = np.ones((H, W), np.uint8); seed[ys, xs] = 0; lab = cv2.distanceTransformWithLabels(seed, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)[1]; tn = np.zeros(lab.max() + 1, np.float32); tg = np.zeros(lab.max() + 1, np.int32); tn[lab[ys, xs]] = N[ys, xs]; tg[lab[ys, xs]] = G[ys, xs]; e = S & ~m & ~hung & (far[t] <= least + 1) & (tn[lab] > N); N = np.where(e, tn[lab], N).astype(np.float32); G = np.where(e, tg[lab], G); wider |= e; less |= m & ~whole & ~stood
    inside = {i: hull[m[1]] for i, m in enumerate(hang) if m and m[1] in hull}; card = stood | wider; gap = lambda n: n / (1 + n * .05) * .99; may = lambda s, g: inside[g][s] if g in inside else ~gone[s] if wall[g] else True; ground = np.array([bool(re.search(b.get('ground', 'Floor|Rug'), n)) for n in names] + [False]); past = lambda n, g: n * .998 if ground[g] else gap(n)      # nothing lies behind the ground, and it begins right behind what stands on it
    B, GB = nearest(ts, lambda s, n, g: (~ground[G[s]] | card[s]) & may(s, g) & (n < np.where(card[s], N[s] * .97, past(N[s], g))) & ((G[s] != g) | card[s]))
    C, GC = nearest(ts, lambda s, n, g: ~ground[GB[s]] & may(s, g) & (B[s] > .02) & (n < past(B[s], g)) & (GB[s] != g) & (G[s] != g))
    for q, tn, tg, ids in under:                                  # and it goes on behind what stands on it or before it, also where the place's own is smaller
        e = q & (N > tn * 1.02) & (B < tn * .98) & ~np.isin(GB, ids); C, GC = np.where(e, B, C), np.where(e, GB, GC); B, GB = np.where(e, tn, B), np.where(e, tg, GB)
    N, G, B, GB, C, GC = np.where(less, B, N), np.where(less, GB, G), np.where(less, C, B), np.where(less, GC, GB), np.where(less, 0, C).astype(np.float32), np.where(less, -1, GC)
    # the last soft pixels of a thing's outline go with the thing, or they stay behind as a pale line on the floor
    step = cv2.dilate(N, ball(2)) - N > .02 + N * .1
    if step.any():
        near = cv2.dilate(step.astype(np.uint8), ball(3)) > 0; q = near & ~step & (N >= cv2.dilate(N, ball(3)) * .93); seed = np.where(q, 0, 1).astype(np.uint8); lab = cv2.distanceTransformWithLabels(seed, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)[1]; tn = np.zeros(lab.max() + 1, np.float32); tg = np.zeros(lab.max() + 1, np.int32); tn[lab[q]] = N[q]; tg[lab[q]] = G[q]; ts_ = np.zeros(lab.max() + 1, bool); ts_[lab[q]] = stood[q]
        e = step & (tn[lab] > N * 1.05) & ~stood; stood = stood | (e & ts_[lab]); C, GC = np.where(e, B, C), np.where(e, GB, GC); B, GB = np.where(e, N, B), np.where(e, G, GB); N, G = np.where(e, tn[lab], N).astype(np.float32), np.where(e, tg[lab], G)
    return dict(cam=np.array(cam, float), N=N, G=G, B=B.astype(np.float32), GB=GB, C=C.astype(np.float32), GC=GC, stood=stood, round=round_, ground=ground[G] & ~stood)


# ---- the paint, from every painting that sees it
def at(img, u, v, how):
    n, w = len(u), 4096; p = (-n) % w; r = cv2.remap(img, np.pad(u.astype(np.float32), (0, p)).reshape(-1, w), np.pad(v.astype(np.float32), (0, p)).reshape(-1, w), how); return r.reshape((-1,) + r.shape[2:])[:n]


def onto(cam, X): q = (X - cam[:3]) @ turn(cam[3], cam[4], cam[6]); z = -q[..., 2]; z = np.where(z > .05, z, 1e6); f = H / 2 / np.tan(np.radians(cam[5]) / 2); return W / 2 + f * q[..., 0] / z, H / 2 - f * q[..., 1] / z, z


def soft_fill(img, known):
    k = known.astype(np.float32); acc = np.zeros_like(img); have = np.zeros_like(k)
    for s in (5, 11, 23, 47, 95, 191, 383, 767): e = cv2.blur(k, (s, s)); g = np.clip(e * 6, 0, 1) * (1 - have); acc += cv2.blur(img * k[..., None], (s, s)) / np.maximum(e, 1e-5)[..., None] * g[..., None]; have += g
    return acc / np.maximum(have, 1e-4)[..., None]


def flows(src, K, U, start):
    """the light and shade of a cloth go on across what is covered, with no edge where the cover began: a skin stretched between all that is known round it"""
    y, x = np.where(U); s = (slice(max(y.min() - 40, 0), y.max() + 41), slice(max(x.min() - 40, 0), x.max() + 41)); k = K[s]; r = (cv2.dilate(U[s].astype(np.uint8), ball(6)) > 0) & ~k; a = src[s].astype(np.float32); v = start[s].astype(np.float32); cross = np.float32([[0, 1, 0], [1, 0, 1], [0, 1, 0]])
    for f in (16, 8, 4, 2, 1):
        size = max(k.shape[1] // f, 2), max(k.shape[0] // f, 2); w = cv2.resize(k.astype(np.float32), size, interpolation=cv2.INTER_AREA); c = cv2.resize(a * k[..., None], size, interpolation=cv2.INTER_AREA) / np.maximum(w, 1e-3)[..., None]; on = w > .35; free = (cv2.resize(r.astype(np.float32), size, interpolation=cv2.INTER_AREA) > .05) & ~on; v = np.where(on[..., None], c, cv2.resize(v, size, interpolation=cv2.INTER_AREA if v.shape[0] > size[1] else cv2.INTER_LINEAR)).astype(np.float32); g = (on | free).astype(np.float32); n = cv2.filter2D(g, -1, cross, borderType=cv2.BORDER_CONSTANT); go = free & (n > 0)
        for _ in range(260 if f > 2 else 90): v[go] = (cv2.filter2D(v * g[..., None], -1, cross, borderType=cv2.BORDER_CONSTANT) / np.maximum(n, 1e-3)[..., None])[go]
    out = start.astype(np.float32).copy(); out[s][U[s]] = v[U[s]]; return out


def small(img, known, f):
    """a smaller picture made of its known pixels alone: nothing else's colour runs in"""
    k = known.astype(np.float32); size = (W // f, H // f); w = cv2.resize(k, size, interpolation=cv2.INTER_AREA); return cv2.resize(img.astype(np.float32) * k[..., None], size, interpolation=cv2.INTER_AREA) / np.maximum(w, 1e-3)[..., None], w > .3


def crisp(img, n, where, wide=4):
    """right up to where a thing ends it keeps its own colour: what is within a few pixels of an edge is painted again from the same thing's inside"""
    n = n.astype(np.float32); edge = cv2.dilate(n, ball(1)) - cv2.erode(n, ball(1)) > .012 + n * .05; todo = (cv2.dilate(edge.astype(np.uint8), ball(wide)) > 0) & where; img = img.astype(np.float32).copy(); know = where & ~todo; to = lambda a, dx, dy: cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
    for _ in range(3 * wide):
        if not todo.any(): break
        acc = np.zeros_like(img); w = np.zeros((H, W), np.float32)
        for dx, dy, k in ((1, 0, 1.), (-1, 0, 1.), (0, 1, 1.), (0, -1, 1.), (1, 1, .7), (1, -1, .7), (-1, 1, .7), (-1, -1, .7)): q = (to(know.astype(np.uint8), dx, dy) > 0) & todo & (abs(to(n, dx, dy) - n) < .010 + n * .035); acc[q] += to(img, dx, dy)[q] * k; w[q] += k
        g = w > 0; img[g] = acc[g] / w[g][:, None]; know |= g; todo &= ~g
    return img


class Room:
    def __init__(s, views, pics, names):
        s.v, s.pic = views, pics; s.names = names; kin = [re.sub(r'[-+]?\d+', '#', n) for n in names]; ids = {}; s.kin = np.array([ids.setdefault(a, len(ids)) for a in kin]); s.safe = {}
        for k, v in views.items():                           # not beside an edge: there a painting may be a finger's breadth off
            n = v['N']; e = (cv2.dilate(n, ball(3)) - cv2.erode(n, ball(3))) > .02 + n * .12; e |= cv2.dilate(n, ball(11)) - n > .02 + n * .1; a = (~e).astype(np.float32); a[cv2.dilate(v['stood'].astype(np.uint8), ball(12)) > 0] = 0; s.safe[k] = a
        got = [[] for _ in ids]                              # how light each kind of thing is, and how far from red: no white cloth on a chair or a carpet
        for k, v in views.items():
            G = v['G'][::4, ::4]; m = (G >= 0) & (cv2.erode(s.safe[k], ball(5))[::4, ::4] > 0); f = s.kin[G[m]]; c = pics[k][::4, ::4][m]; l = np.stack([c @ LOOK, (c[:, 1] + 6) / (c[:, 0] + 6)], 1); o = np.argsort(f, kind='stable'); f, l = f[o], l[o]; e = np.searchsorted(f, np.arange(len(ids) + 1))
            for i in range(len(ids)):
                if e[i + 1] - e[i] > 30: got[i].append(l[e[i]:e[i + 1]])
        got = [np.concatenate(q) if q else None for q in got]; s.light = np.array([[np.percentile(q[:, 0], 3) * .7 - 2, np.percentile(q[:, 0], 93) * 1.25 + 6] if q is not None else [0, 255.] for q in got]); s.hue = np.array([[np.percentile(q[:, 1], 4) - .08, np.percentile(q[:, 1], 92) + .08] if q is not None else [0, 9.] for q in got])

    def fits(s, col, g):
        i = s.kin[np.maximum(g, 0)]; r, h = s.light[i], s.hue[i]; l = col @ LOOK; q = (col[..., 1] + 6) / (col[..., 0] + 6); return (g < 0) | ((l >= r[..., 0]) & (l <= r[..., 1]) & (q >= h[..., 0]) & (q <= h[..., 1]))

    def tones(s, k0):
        """how the light of the other paintings differs from this one's, going by what both show"""
        n = s.v[k0]['N'][::4, ::4]; cam = s.v[k0]['cam']; X = cam[:3] + rays(cam, xx[::4, ::4], yy[::4, ::4]) / np.maximum(n, .02)[..., None]; A = s.pic[k0][::4, ::4]; out = {}
        for k in s.v:
            if k == k0: continue
            u, v, z = onto(s.v[k]['cam'], X); a, b = u.astype(np.float32), v.astype(np.float32); ok = (u > 12) & (u < W - 12) & (v > 12) & (v < H - 12) & (s.safe[k0][::4, ::4] > .9) & (n > .1) & (abs(cv2.remap(s.v[k]['N'], a, b, cv2.INTER_NEAREST) * z - 1) < .04) & (cv2.remap(s.safe[k], a, b, cv2.INTER_LINEAR) > .95); q = cv2.remap(s.pic[k], a, b, cv2.INTER_LINEAR)
            out[k] = np.clip((np.median(A[ok], 0) + 3) / (np.median(q[ok], 0) + 3), .6, 1.6) if ok.sum() > 400 else np.ones(3)
        return out

    def look(s, k0, tone, n, G, where):
        cam = s.v[k0]['cam']; ys, xs = np.where(where); X = cam[:3] + rays(cam, xs.astype(float), ys.astype(float)) / n[ys, xs][:, None]; to = X - cam[:3]; to /= np.linalg.norm(to, axis=1)[:, None]; g = G[ys, xs]; best = np.zeros(len(ys)); col = np.zeros((len(ys), 3), np.float32); who = np.full(len(ys), -1)
        for k in s.v:
            if k == k0: continue
            u, v, z = onto(s.v[k]['cam'], X); ok = (u > 12) & (u < W - 12) & (v > 12) & (v < H - 12) & (abs(at(s.v[k]['N'], u, v, cv2.INTER_NEAREST) * z - 1) < .04) & (at(s.safe[k], u, v, cv2.INTER_LINEAR) > .95); w = X - s.v[k]['cam'][:3]; d = np.linalg.norm(w, axis=1); c = at(s.pic[k], u, v, cv2.INTER_LINEAR); same = at(s.v[k]['G'].astype(np.float32), u, v, cv2.INTER_NEAREST) == g
            q = np.where(ok & s.fits(c, g), (.15 + np.clip((w / d[:, None] * to).sum(1), 0, 1)) * np.clip(1 / n[ys, xs] / d, .3, 1.2) ** .5 + .3 * same, 0); m = q > best; col[m] = c[m] * tone[k]; best = np.maximum(best, q); who[m] = k
        return ys, xs, col, best > 0, who

    def sheets(s, k0, cloth, reach=460):
        v = s.v[k0]; n1, n2, n3, G, GB, GC = (v[a] for a in ('N', 'B', 'C', 'G', 'GB', 'GC')); pic = s.pic[k0]; s.clean = None; glow = (cv2.dilate(v['stood'].astype(np.uint8), ball(7)) > 0) & ~v['stood'] & (cv2.dilate(n1 * v['stood'], ball(8)) > n1 * 1.12 + .01)      # the soft light round a glass stays with the glass, not on the floor behind it
        if glow.any(): q = cv2.inpaint(pic.clip(0, 255).astype(np.uint8), (glow | v['stood']).astype(np.uint8), 3, cv2.INPAINT_TELEA); s.clean = np.where(glow[..., None], q, pic).astype(np.uint8); pic = np.where((glow | v['stood'])[..., None], q, pic).astype(np.float32)
        tone = s.tones(k0); mine = (s.safe[k0] > 0) & ~v['stood'] & s.fits(pic, G); need = cv2.morphologyEx(edges(n1, reach).astype(np.uint8), cv2.MORPH_CLOSE, ball(5)) > 0; sky = need & (n2 <= .021) & (n1 > .03) & ~v['ground']; n2 = np.where(sky, 1 / 50, n2).astype(np.float32); hole = need & (n2 > 0)
        top = np.array([bool(re.match(cloth, n)) if cloth else False for n in s.names]); ys, xs, col, ok, who = s.look(k0, tone, n2, GB, hole); ok &= ~sky[ys, xs] & ~(top[np.maximum(GB[ys, xs], 0)] & (GB[ys, xs] >= 0)); out = pic.copy(); got = np.zeros((H, W), bool); got[ys, xs] = ok; out[ys[ok], xs[ok]] = col[ok]; miss = hole & ~got; far = sky & miss; K = (n1 < .021) & (s.safe[k0] > 0)
        if far.any() and K.sum() > 4000: f = fill(pic.astype(np.uint8), far, never=~K, ways=[60, -60, 90, -90, 130, -130, 180, -180, 240, -240, 320, -320]); out[far] = f[far]
        if far.any():                                        # behind a lamp in the window the water keeps the lamp's shine round it
            c = cv2.connectedComponents((far & (cv2.dilate(v['stood'].astype(np.uint8), ball(3)) > 0)).astype(np.uint8))[1]; few = np.isin(c, [i for i, n in enumerate(np.bincount(c.ravel())) if i and 300 < n < 9000])
            if few.any(): out[few] = flows(pic, (n1 < .021) & ~(cv2.dilate(v['stood'].astype(np.uint8), ball(2)) > 0), few, out)[few]
        miss &= ~far; ids, c = np.unique(GB[miss], return_counts=True); mean = {}; dark = np.array([26., 14, 10])
        for g in ids[np.argsort(-c)]:                        # what no painting sees: the thing's own paint goes on
            U = miss & (GB == g); near = cv2.erode(((GB == g) & got).astype(np.uint8), ball(2)) > 0; K = (cv2.erode(((G == g) & mine).astype(np.uint8), ball(1)) > 0) | near; src = np.where(near[..., None], out, pic).astype(np.float32); kin = s.kin[g]
            if K.sum() < 400: out[U] = mean.get(kin, dark); continue
            mean.setdefault(kin, src[K].mean(0)); q = cv2.resize(soft_fill(*small(src, K, 2)), (W, H))
            if top[g]: out[U] = flows(pic, (G == g) & ~(cv2.dilate(v['stood'].astype(np.uint8), ball(2)) > 0), U, q)[U]
            elif U.sum() <= 6000: out[U] = q[U]
            else: f = fill(src.clip(0, 255).astype(np.uint8), U, never=~K, ways=[60, -60, 100, -100, 150, -150, [0, 60], [0, -60], 210, -210, 280, -280, [0, 120], [0, -120], 400, -400]).astype(np.float32); a = np.clip((cv2.distanceTransform((~K).astype(np.uint8), cv2.DIST_L2, 3) - 240) / 160, 0, 1)[..., None]; out[U] = (f * (1 - a) + q * a)[U]
        U = hole & (cv2.dilate(v['round'].astype(np.uint8), ball(4)) > 0)      # a small thing in front of what only the painter knows ("round"): what is painted round it goes on behind it
        if U.any(): out[U] = flows(pic, ~(cv2.dilate(v['stood'].astype(np.uint8), ball(3)) > 0) & (n1 < np.median(n1[v['round']]) * .92), U, out)[U]; got |= U
        lab = np.full((H, W), -2.); lab[ys, xs] = np.where(ok, who, -1); j = np.zeros((H, W), bool); j[1:] |= lab[1:] != lab[:-1]; j[:, 1:] |= lab[:, 1:] != lab[:, :-1]; w = cv2.GaussianBlur(cv2.dilate((j & hole).astype(np.uint8), ball(2)).astype(np.float32), (0, 0), 1.5)[..., None]; out = np.where(hole[..., None], out * (1 - w) + cv2.GaussianBlur(out, (0, 0), 2.5) * w, pic); out = crisp(out, np.where(hole, n2, n1), hole); beside = (cv2.dilate(n1, ball(4)) > n1 * 1.02 + .004) & ~hole | (cv2.dilate(n1, ball(2)) > n1 * 1.02 + .004); out[beside] = crisp(pic, n1, np.ones((H, W), bool), 3)[beside]      # and what lies beside a near thing has none of its soft rim
        h3 = need & (n3 > .021) & (v['B'] > .021); ys, xs, col, ok, _ = s.look(k0, tone, n3, GC, h3); third = out.copy(); g3 = np.zeros((H, W), bool); g3[ys, xs] = ok; third[ys[ok], xs[ok]] = col[ok]; m3 = h3 & ~g3      # the floor behind a table behind its flowers
        for g in np.unique(GC[m3]):
            U = m3 & (GC == g); inner = lambda m, n: cv2.erode(m.astype(np.uint8), ball(n)) > 0; a, b = inner((GC == g) & g3, 2), inner((GB == g) & hole, 7); K = inner((G == g) & mine, 5) | a | b      # not from its borders: there another thing's paint has run in
            if K.sum() < 400 or U.sum() < 200: third[U] = mean.get(s.kin[g], dark); continue
            src = np.where(a[..., None], third, np.where(b[..., None], out, pic)).astype(np.float32); third[U] = cv2.resize(soft_fill(*small(src, K, 4)), (W, H))[U]
        third = crisp(third, np.where(h3, n3, 0), h3)
        ring = (cv2.dilate(h3.astype(np.uint8), ball(6)) > 0) & ~h3      # a little past its edge, so that no cloth runs into it when it is made smaller
        if ring.any(): lab = cv2.distanceTransformWithLabels((~h3).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)[1]; tc = np.zeros((lab.max() + 1, 3), np.float32); tc[lab[h3]] = third[h3]; third[ring] = tc[lab[ring]]
        return dict(front=n1, back=np.where(hole, n2, n1), hole=hole, third=np.where(h3, n3, np.minimum(n2, 1 / 50)).astype(np.float32)), out, third, got.sum() / max(hole.sum(), 1)


def edges(n, reach, step=.010):
    """how far in from every edge a moving lens can look"""
    h2, w2 = H // 2, W // 2; m = cv2.dilate(n, ball(2))[::2, ::2]; near = np.zeros((h2, w2), bool); far = near.copy()
    for ax in (0, 1):
        a, b = (m[1:], m[:-1]) if ax == 0 else (m[:, 1:], m[:, :-1]); j = a - b; s = step + .04 * np.maximum(a, b); up, dn = j > s, j < -s
        if ax == 0: near[1:] |= up; far[:-1] |= up; near[:-1] |= dn; far[1:] |= dn
        else: near[:, 1:] |= up; far[:, :-1] |= up; near[:, :-1] |= dn; far[:, 1:] |= dn
    wall = far & ~near; cross = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)
    for _ in range(reach // 2): near = (cv2.dilate(near.astype(np.uint8), cross) > 0) & ~wall
    return cv2.resize(near.astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST) > 0


_CTX = {}


def first(k): R, cams, add, T, I, names, pics = _CTX['a']; cv2.setNumThreads(1); return k, three(R, k, cams[k], add.get(k, []), T, I, names, pics[k])


def second(job):
    name, k, out = job; cv2.setNumThreads(1); q, two, three_, share = _CTX['room'].sheets(k, _CTX['cloth']); np.savez('%s/s%d.npz' % (out, k), **q); cv2.imwrite('%s/s%d.png' % (out, k), two.clip(0, 255).astype(np.uint8)[..., ::-1]); (cv2.imwrite('%s/f%d.png' % (out, k), _CTX['room'].clean[..., ::-1]) if _CTX['room'].clean is not None else None); cv2.imwrite('%s/u%d.png' % (out, k), cv2.resize(three_.clip(0, 255).astype(np.uint8)[..., ::-1], (W // 2, H // 2), interpolation=cv2.INTER_AREA)); print('%s: hidden %.0f %%, %.0f %% of it from the other paintings' % (name, 100 * q['hole'].mean(), 100 * share), flush=True)


def main():
    import multiprocessing as mp; cv2.setNumThreads(1)      # before anything else: a forked helper would wait for ever for OpenCV's own threads
    ap = argparse.ArgumentParser(); ap.add_argument('--place', required=True); ap.add_argument('--painted', required=True); ap.add_argument('--out', required=True); ap.add_argument('--only'); ap.add_argument('--jobs', type=int, default=2); a = ap.parse_args()
    R = json.load(open('%s/rooms/%s.json' % (HERE, a.place))); plan = json.load(open('%s/plans/%s.json' % (HERE, R.get('plan', a.place))))['angles']; find = lambda k: next((p for p in ('%s/v%03d.back.png' % (a.painted, k), '%s/back/v%03d.png' % (a.painted, k)) if os.path.exists(p)), None)
    use = {n: P for n, P in R['pictures'].items() if not a.only or n in a.only.split(',')}; cams = {k: list(p['at']) + [0] * (7 - len(p['at'])) for k, p in enumerate(plan) if find(k)}; cams.update({P['from']: P['cam'] for P in R['pictures'].values()}); add = {P['from']: P.get('add', []) for P in R['pictures'].values()}; pics = {k: np.ascontiguousarray(read(find(k)))[..., :3].astype(np.float32) for k in cams}
    T, I, names = soup(os.path.join(HERE, '../..', R['behind']['glb'])); names += [a['as'] for l in add.values() for a in l if a.get('as')]; _CTX['a'] = (R, cams, add, T, I, names, pics); os.makedirs(a.out, exist_ok=True); ctx = mp.get_context('fork')
    with ctx.Pool(a.jobs) as p: views = dict(p.imap_unordered(first, list(cams)))
    _CTX['room'] = Room(views, pics, names); _CTX['cloth'] = R['behind'].get('top', '')
    with ctx.Pool(a.jobs) as p: list(p.imap_unordered(second, [(n, P['from'], a.out) for n, P in use.items()]))


if __name__ == '__main__': main()
