#!/usr/bin/env python3
"""paint_set.py — the painted angles laid on the set itself (draft 1, 2026-12-24).

Andy, after playing chapters 0 and 1: "it needs to be much finer, and still not
slow the system to a halt", "it needs to look clean, not jagged and pixelated",
"use the original 3D background models as a fallback to fill in what wasn't
rendered, while still preserving the visual priority of the splat."
A splat is a cloud of flat dots, the finest a centimetre across, and where no
painted angle looked there are none. But the angles were painted over a set
whose shape we have. So the paint goes onto that shape: every spot of every
surface takes its colour from the paintings that saw it best, as fine as they
are; a spot none of them saw gets the paint of what is around it, laid over the
set's own markings. No dots, no holes, nothing in the air, and one texture to
look up where two million dots were drawn.

  godot … tools/splat/PlaceCapture.tscn -- --preset P --paint 0 --mesh DIR/set        # the shape
  python3 paint_set.py --set DIR/set --views DIR --painted DIR/painted [--stage DIR2] --out NAME.set.bin

Output "MMP1": u32 length + JSON head, then gzip: corners (3 x u16 place, 2 x u16
texture), corner numbers (u32), and the texture as BC1 with its smaller sizes.
"exact" in the head (a set with a street and a sky round it): all the places come first
as 3 x f32, then all the texture places as 2 x f32. set_read.py reads both kinds.
Colours are kept as their square roots, so that the darks do not band.
Draft 2 targets: real space behind panes; lamps on their own layer, to flicker.
"""
import functools
import argparse, gzip, json, os, struct, sys, time
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from angle_tool import reach_of, View, sky_beside, made_for
import set_fix, in_shots
T0 = time.time()
def say(*a): print('%5.1f s ' % (time.time() - T0), *a, flush=True)


def cut(P, obj, eyes, near=2.4):
    """no side longer than this near the cameras, longer far off; both owners of an edge decide alike, so nothing tears"""
    done, d_obj = [], []
    for _ in range(40):
        E = np.stack([P[:, 1] - P[:, 0], P[:, 2] - P[:, 1], P[:, 0] - P[:, 2]], 1); M = np.stack([P[:, 1] + P[:, 0], P[:, 2] + P[:, 1], P[:, 0] + P[:, 2]], 1) / 2; far = np.linalg.norm(M[:, :, None] - eyes, axis=-1).min(-1); over = np.linalg.norm(E, axis=-1) / np.maximum(near, far * .35); k = over.argmax(1); big = over.max(1) > 1
        done.append(P[~big]); d_obj.append(obj[~big])
        if not big.any(): break
        i = np.arange(big.sum()); k = k[big]; Q = P[big]; m = M[big][i, k]; a, b, c = Q[i, k], Q[i, (k + 1) % 3], Q[i, (k + 2) % 3]; P = np.concatenate([np.stack([a, m, c], 1), np.stack([m, b, c], 1)]); obj = np.tile(obj[big], 2)
    return np.concatenate(done), np.concatenate(d_obj)


def near_part(P, obj, home, R):
    """a floor or a lawn of two triangles that runs on past R keeps what lies this side of it: it is cut small out there first"""
    done, d_obj = [], []
    for _ in range(24):
        r = np.linalg.norm(P - home, axis=-1); E = np.stack([P[:, 1] - P[:, 0], P[:, 2] - P[:, 1], P[:, 0] - P[:, 2]], 1); L = np.linalg.norm(E, axis=-1); big = (r.max(1) >= R) & (L.max(1) > R / 10); done.append(P[~big]); d_obj.append(obj[~big])
        if not big.any(): break
        i = np.arange(big.sum()); k = L[big].argmax(1); Q = P[big]; a, b, c = Q[i, k], Q[i, (k + 1) % 3], Q[i, (k + 2) % 3]; m = (a + b) / 2; P = np.concatenate([np.stack([a, m, c], 1), np.stack([m, b, c], 1)]); obj = np.tile(obj[big], 2)
        ok = np.linalg.norm(P.mean(1) - home, axis=1) - np.linalg.norm(P - P.mean(1)[:, None], axis=-1).max(1) < R; P, obj = P[ok], obj[ok]
    return np.concatenate(done), np.concatenate(d_obj)


def charts(P, obj, eyes):
    """triangles that hang together and face the same way, laid flat"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); ax = np.abs(n).argmax(1); way = ax * 2 + (n[np.arange(len(n)), ax] > 0)
    q = np.round(P.reshape(-1, 3) / .002).astype(np.int64); k = (q[:, 0] * 73856093) ^ (q[:, 1] * 19349663) ^ (q[:, 2] * 83492791); v = np.unique(k, return_inverse=True)[1].reshape(-1, 3)
    e = np.concatenate([v[:, [0, 1]], v[:, [1, 2]], v[:, [2, 0]]]); e.sort(1); t = np.tile(np.arange(len(P)), 3); key = (e[:, 0].astype(np.int64) * (v.max() + 1) + e[:, 1]) * 6 + way[t]; o = np.lexsort((t, key)); same = np.diff(key[o]) == 0; a, b = t[o[:-1]][same], t[o[1:]][same]; m = P.mean(1); far = np.linalg.norm(m[:, None] - eyes, axis=-1).min(1); room = 3.2 * 2 ** np.ceil(np.log2(np.maximum(far / 7, 1))); box = np.floor(m / room[:, None]).astype(int); ok = (obj[a] == obj[b]) & (box[a] == box[b]).all(1) & (room[a] == room[b])
    c = connected_components(coo_matrix((np.ones(ok.sum()), (a[ok], b[ok])), (len(P), len(P))), False)[1]
    uv = np.where((ax == 0)[:, None, None], P[..., [2, 1]], np.where((ax == 1)[:, None, None], P[..., [0, 2]], P[..., [0, 1]])); return c, uv, n


def pack(w, h, W):
    """shelves: the tall ones first"""
    o = np.argsort(-h, kind='stable'); x = np.zeros(len(w), int); y = np.zeros(len(w), int); cx = cy = sh = 0
    for i in o:
        if cx + w[i] > W: cx, cy, sh = 0, cy + sh, 0
        x[i], y[i] = cx, cy; cx += w[i]; sh = max(sh, h[i])
    return x, y, cy + sh


@functools.lru_cache(None)
def one_colour():
    """for each of 256 shades the two ends whose two-to-one blend comes nearest to it, for 5 and for 6 bits; ends that lie close together before ends far apart"""
    out = []
    for n in (31, 63): e = np.arange(n + 1) * 255 / n; i, j = [q.ravel() for q in np.meshgrid(range(n + 1), range(n + 1), indexing='ij')]; mix = (2 * e[i] + e[j]) / 3; k = (np.abs(mix[None] - np.arange(256)[:, None]) + .03 * np.abs(e[i] - e[j])).argmin(1); out.append(np.stack([i[k], j[k]], 1).astype(np.uint32))
    return out


def bc1(img):
    """a picture (h, w, 3; sides in fours) as BC1: 8 bytes for 4 x 4"""
    h, w = img.shape[:2]; b = img.reshape(h // 4, 4, w // 4, 4, 3).transpose(0, 2, 1, 3, 4).reshape(-1, 16, 3).astype('f'); out = np.zeros((len(b), 2), '<u4')
    for s in range(0, len(b), 1 << 18):
        x = b[s:s + (1 << 18)]; m = x.mean(1, keepdims=True); d = x - m; cov = np.einsum('nij,nik->njk', d, d); v = np.ones((len(x), 3), 'f') + d[:, 0] * 1e-3
        for _ in range(4): v = np.einsum('njk,nk->nj', cov, v); v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-9
        t = np.einsum('nij,nj->ni', d, v); lo, hi = t.min(1), t.max(1); pad = (hi - lo) / 32; A = m[:, 0] + v * (hi - pad)[:, None]; Z = m[:, 0] + v * (lo + pad)[:, None]
        def five(c, r=np.round): q = np.clip(r(c / 255 * [31, 63, 31]), 0, [31, 63, 31]).astype(np.uint32); return q[:, 0] << 11 | q[:, 1] << 5 | q[:, 2]
        def back(q): return np.stack([(q >> 11) * (255 / 31), (q >> 5 & 63) * (255 / 63), (q & 31) * (255 / 31)], 1).astype('f')
        # 5 and 6 bits a colour are coarse steps on a quiet dark wall: rounded, its paint falls apart into greenish and reddish patches. So three pairs are tried: the rounded one, the pair just
        # outside of it, and the pair whose blend comes nearest to the middle; what counts is each spot and, more, the whole little square's colour
        up = np.where(v >= 0, 1, -1); tab = one_colour(); mid = np.clip(m[:, 0] + .5, 0, 255).astype(int); best = None
        for a, z in ((five(A), five(Z)), (five(A * 1., lambda q: np.where(up > 0, np.ceil(q - .02), np.floor(q + .02))), five(Z, lambda q: np.where(up > 0, np.floor(q + .02), np.ceil(q - .02)))), tuple(tab[0][mid[:, 0], k] << 11 | tab[1][mid[:, 1], k] << 5 | tab[0][mid[:, 2], k] for k in (0, 1))):
            sw = a < z; a, z = np.where(sw, z, a), np.where(sw, a, z); ca, cz = back(a), back(z); pal = np.stack([ca, cz, (2 * ca + cz) / 3, (ca + 2 * cz) / 3], 1); e = ((x[:, :, None] - pal[:, None]) ** 2).sum(-1); idx = e.argmin(-1).astype(np.uint32); idx[a == z] = 0
            got = np.take_along_axis(pal, idx[:, :, None].astype(int), 1); cost = ((x - got) ** 2).sum((1, 2)) + 40 * ((m[:, 0] - got.mean(1)) ** 2).sum(1)
            if best is None: best = [cost, a, z, idx]; continue
            w_ = cost < best[0]; best = [np.where(w_, cost, best[0]), np.where(w_, a, best[1]), np.where(w_, z, best[2]), np.where(w_[:, None], idx, best[3])]
        a, z, idx = best[1:]
        out[s:s + len(x), 0] = a | z << 16; out[s:s + len(x), 1] = (idx << (2 * np.arange(16, dtype=np.uint32))).sum(1)
    return out.tobytes()


WHO = np.array([[230, 40, 40], [40, 200, 60], [50, 80, 240], [240, 230, 40], [240, 120, 200], [60, 220, 230], [250, 140, 30], [150, 60, 220]] + [[110, 15, 15], [15, 90, 25], [20, 30, 110], [115, 110, 15], [115, 55, 95], [20, 105, 110], [120, 65, 10], [70, 25, 105]], float)


class by_thing:
    """what thing_fit.py found: every thing of the room lined up with every painting by itself (2026-12-26). One painting leads on each thing, the one that shows most of it, and the
    next only fills in what that one doesn't see, so that no quilt is patched together from four quilts. "lead": {thing: [angles]}, "not": {angle: [things]} in the fixes overrule it"""
    def __init__(self, a, fix, J, obj, V, P):
        import thing_fit
        z = np.load(a.things); names, of = thing_fit.things(J[:[j['name'] for j in J].index('Support')], fix); self.names = list(z['names']); assert names == self.names, 'things.npz is of another set or other fixes'
        of = np.r_[of, np.full(max(len(J), obj.max() + 1) - len(of), names.index(fix['beyond_as']) if 'beyond_as' in fix else 0)]; self.of = of[obj]; at = {int(k): i for i, k in enumerate(z['ks'])}; self.H = np.stack([z['H'][at[v.k]] for v in V]); self.score = np.stack([z['score'][at[v.k]] for v in V]); self.big = z['big'].astype(bool)
        self.gain = {v.k: np.ones(3) for v in V}; self.own = {}; self.clear = {}; self.inward = {}; self.i = {v.k: i for i, v in enumerate(V)}
        for v in V:
            o = z['own'][at[v.k]]; self.own[v.k] = o; g = self.big[np.maximum(o, 0)] | (o < 0); self.clear[v.k] = cv2.distanceTransform(g.astype(np.uint8), cv2.DIST_L2, 3)      # on a wall: how far the nearest thing is
            for t in np.unique(o[o >= 0]):          # for a thing: from any spot at or just past its rim, the nearest spot well inside it. Right at the rim the painter was already on the wall
                if self.big[t]: continue
                m = (o == t).astype(np.uint8); ys, xs = np.where(m); y0, y1, x0, x1 = max(ys.min() - 26, 0), ys.max() + 27, max(xs.min() - 26, 0), xs.max() + 27; m = m[y0:y1, x0:x1]; e = cv2.erode(cv2.copyMakeBorder(m, 1, 1, 1, 1, cv2.BORDER_REPLICATE), np.ones((3, 3), np.uint8))[1:-1, 1:-1]; near = cv2.dilate(e, np.ones((5, 5), np.uint8)); e = e | (m & ~near & 1); d, l = cv2.distanceTransformWithLabels(1 - e, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
                ey, ex = np.where(e); at_ = np.zeros((l.max() + 1, 2), np.int32); at_[l[ey, ex]] = np.stack([ex, ey], 1); to_ = at_[l].astype('f'); to_[..., 0] -= np.arange(l.shape[1]); to_[..., 1] -= np.arange(l.shape[0])[:, None]; self.inward[v.k, int(t)] = (x0, y0, cv2.GaussianBlur(to_, (0, 0), 1.6), d.astype('f'))
        self.part = np.ones((len(V), len(names)))

    def where(self, v, th, X, Y):
        H = self.H[self.i[v.k]][th]; d = H[:, 2, 0] * X + H[:, 2, 1] * Y + H[:, 2, 2]; x = (H[:, 0, 0] * X + H[:, 0, 1] * Y + H[:, 0, 2]) / d; y = (H[:, 1, 0] * X + H[:, 1, 1] * Y + H[:, 1, 2]) / d; o = self.own[v.k]; h, w = o.shape
        xi, yi = np.round(x / 2 - .25).astype(int), np.round(y / 2 - .25).astype(int); ins = (xi >= 1) & (yi >= 1) & (xi < w - 1) & (yi < h - 1); xi, yi = np.where(ins, xi, 0), np.where(ins, yi, 0); there = o[yi, xi]; g = self.big[th]; m = np.where(there == -2, .06, np.clip((self.clear[v.k][yi, xi] - 3) / 8, 0, 1) ** 2) * (g & ((there < 0) | self.big[np.maximum(there, 0)])); x, y = x.copy(), y.copy()
        for t in np.unique(th[~g & ins]):
            if (v.k, int(t)) not in self.inward: continue
            x0, y0, to, d = self.inward[v.k, int(t)]; i = np.where((th == t) & ins)[0]; a, b = x[i] / 2 - .25 - x0, y[i] / 2 - .25 - y0; k = (a >= 0) & (b >= 0) & (a < d.shape[1] - 1) & (b < d.shape[0] - 1); i, a, b = i[k], a[k], b[k]
            if not len(i): continue
            n_ = -len(i) % 1024; A, B = np.r_[a, np.zeros(n_)].astype('f').reshape(-1, 1024), np.r_[b, np.zeros(n_)].astype('f').reshape(-1, 1024); get = lambda f_: cv2.remap(f_, A, B, cv2.INTER_LINEAR).reshape(A.size, -1)[:len(i)]; far, to_ = get(d)[:, 0], get(to); k = far < 25; i, far, to_ = i[k], far[k], to_[k]      # between its spots too, or every rim gets teeth
            x[i] += to_[:, 0] * 2; y[i] += to_[:, 1] * 2; m[i] = np.where(far < 8, np.clip(1 - far / 9, .05, 1), .004 * (1 - far / 26))      # further out only where nothing else is known: better its own cloth drawn long than the floor
        return x, y, ins * m

    def lead(self, S, area, fix, V, P, N, seen, two):
        n = len(self.names); full = np.bincount(self.of, area, minlength=n); ks = [v.k for v in V]; self.part[:] = .0; off = np.zeros(self.part.shape, bool); cap = np.minimum(S, 500)
        for k, w in fix.get('not', {}).items():
            for t, x in enumerate(self.names): off[self.i[int(k)], t] |= int(k) in self.i and any(q == '*' or q in x for q in w)
        good = np.where(self.score > .22, .6 + self.score, np.where(self.score < 0, .45, .3)); good = np.where(self.big, 1, good)
        R = np.stack([np.bincount(self.of, area * np.sqrt(c), minlength=n) for c in cap]) * good * ~off; told = 0
        for t in range(n):
            o = [k for k in np.argsort(-R[:, t]) if R[k, t] > 0]; led = [self.i[k] for k in next((v for x, v in fix.get('lead', {}).items() if x == self.names[t]), []) if k in self.i]; o = led + [k for k in o if k not in led]; told += bool(led); f_ = self.i.get(fix.get('first', -1), -1)
            if f_ >= 0 and not off[f_, t] and R[f_, t] > .12 * R[:, t].max(): o = [f_] + [k for k in o if k != f_]      # "first": the room as one of its paintings has it, for the shots that stand where that one was painted: it leads on all it shows, the others only fill in what it doesn't
            for r, k in enumerate(o): self.part[k, t] = (.02 if not self.big[t] else .03) ** r
        self.part[off] = 0; self.part = np.maximum(self.part, 0); say('%d things, each with its own leading painting (%d of them told which)' % (n, told))
        # how bright each painting is against the others, where they show the same spot of wall or floor
        import itertools; im = {}; rng = np.random.default_rng(3); w_ = area * (self.big[self.of] & (S.max(0) > 0)); tr = rng.choice(len(P), 40000, p=w_ / w_.sum()); u = rng.random((40000, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); Q = P[tr, 0] + (P[tr, 1] - P[tr, 0]) * u[:, :1] + (P[tr, 2] - P[tr, 0]) * u[:, 1:]
        for i, v in enumerate(V):
            q, x, y = seen(Q, N[tr], two[tr], v, self.of[tr]); m = q > 20; im[i] = (m, np.log(v.low[np.clip((y * v.sy).astype(int), 0, v.low.shape[0] - 1), np.clip((x * v.sx).astype(int), 0, v.low.shape[1] - 1)] + 4))
        A, b = [], []
        for i, j in itertools.combinations(range(len(V)), 2):
            m = im[i][0] & im[j][0]
            if m.sum() > 60: r = np.zeros(len(V)); w = min(1, m.sum() / 600); r[i], r[j] = w, -w; A.append(r); b.append(-w * np.median(im[i][1][m] - im[j][1][m], 0))
        if A:
            A.append(np.full(len(V), .05)); b.append(np.zeros(3)); A += list(np.eye(len(V)) * .1); b += [np.zeros(3)] * len(V); g = np.linalg.lstsq(np.array(A), np.array(b), rcond=None)[0]
            for i, v in enumerate(V): self.gain[v.k] = np.exp(np.clip(g[i], -.5, .5)); 
            for v in V:                                   # "gain": a painting whose own room is lit as it should be keeps its light
                if str(v.k) in fix.get('gain', {}): self.gain[v.k] = np.full(3, float(fix['gain'][str(v.k)]))
            say('brightness against each other: ' + ' '.join('%d:%.2f' % (v.k, self.gain[v.k].mean()) for v in V))

    def even(self, v, im, low): im *= self.gain[v.k].astype('f'); low *= self.gain[v.k].astype('f')


def behind(V, painted, fix):
    """a set built again and painted anew, with paintings of the earlier set still there (their notes say "refit"): dim evening pictures beside bright morning ones. If the fixes ask
    for it ("earlier_behind": true), the earlier ones are used only where no new one looks, in the tone of the new ones. One that is painted again has a new note, and counts in full"""
    for v in V: v.lead = 1.
    if not fix.get('earlier_behind'): return
    note = lambda v: json.load(open('%s/v%03d.json' % (painted, v.k))) if os.path.exists('%s/v%03d.json' % (painted, v.k)) else {}
    old = [v for v in V if note(v).get('refit')]; new = [v for v in V if v not in old]
    if not old or not new: return
    V.sort(key=lambda v: v in old)                              # the new ones first: the others are measured against them
    for v in old:
        v.lead = .1; P = v.points()[::6, ::6]; far = v.z[::6, ::6] > .98 * v.reach; h, w = P.shape[:2]; mine = cv2.resize(v.low, (v.w, v.h), interpolation=cv2.INTER_AREA)[::6, ::6]; ok = v.ok[::6, ::6] > .6; A, B = [], []
        for s in new:
            x, y, z = s.look(P); on = (z > .2) & (x > 1) & (y > 1) & (x < s.w - 2) & (y < s.h - 2) & ok & ~far; xi, yi = np.where(on, x, 0).astype(int), np.where(on, y, 0).astype(int); on &= (np.abs(s.z[yi, xi] - z) < .05 + .02 * z) & (s.ok[yi, xi] > .6)
            A.append(mine[on]); B.append(s.low[np.clip((yi[on] * s.sy).astype(int), 0, s.low.shape[0] - 1), np.clip((xi[on] * s.sx).astype(int), 0, s.low.shape[1] - 1)])
        A, B = np.log(np.concatenate(A) + 6), np.log(np.concatenate(B) + 6)
        if len(A) < 400: say('angle %d is of the earlier set: used only where no new one looks' % (v.k + 1)); continue
        k = np.clip((np.percentile(B, 85, 0) - np.percentile(B, 15, 0)) / np.maximum(np.percentile(A, 85, 0) - np.percentile(A, 15, 0), .2), .7, 1.15); a0, b0 = np.median(A, 0), np.median(B, 0)
        v.im = np.clip(np.exp(b0 + (np.log(v.im + 6) - a0) * k) - 6, 0, 255).astype('f'); v.low = cv2.GaussianBlur(v.im, (0, 0), v.im.shape[1] / 90)
        say('angle %d is of the earlier set: used only where no new one looks, made %.1f times as bright to go with them' % (v.k + 1, float(np.exp(b0 - a0).mean())))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--set', required=True); ap.add_argument('--views', required=True); ap.add_argument('--painted', required=True); ap.add_argument('--stage', help='free pictures of the unpainted set, for what no painting saw'); ap.add_argument('--out', required=True)
    ap.add_argument('--first', type=int, default=-1, help='this painting leads on everything it shows'); ap.add_argument('--fine', type=float, default=420, help='texels a metre at the most'); ap.add_argument('--plain', type=float, default=70, help='texels a metre where no painting looks'); ap.add_argument('--width', type=int, default=8192); ap.add_argument('--tall', type=int, default=8192); ap.add_argument('--ground', type=float, default=.55, help='how dark the shadow where things meet'); ap.add_argument('--show'); ap.add_argument('--fixes'); ap.add_argument('--marks', help='what was marked in the splat studio'); ap.add_argument('--shots', help='only what the shots of this stage see: FILE#WING (in_shots.py)'); ap.add_argument('--hold', help='keep the painted part here, to try the rest again quickly'); ap.add_argument('--things', help='each thing lined up with each painting by itself, and who leads on it (thing_fit.py)'); ap.add_argument('--plates', help='plates.json: flat sides that were made whole beforehand (plate.py), their pictures in plates/ beside it'); ap.add_argument('--who', action='store_true', help='no paint: each painting its own flat colour (WHO, in order red, green, blue, yellow, pink, cyan, orange, purple, then the same darker), to see which one paints what'); ap.add_argument('--jobs', type=int, default=os.cpu_count())
    a = ap.parse_args(); J = json.load(open(a.set + '.json')); P = np.fromfile(a.set + '.bin', '<f4').reshape(-1, 3, 3).astype(np.float64); cnt = np.array([j['tris'] for j in J]); obj = np.repeat(np.arange(len(J)), cnt); solid = np.array([j['kind'] == 'solid' for j in J]); both = np.array([j['both'] for j in J])
    home = np.mean([v['pos'] for v in json.load(open(a.views + '/views.json'))], 0); a_far = 120 if reach_of(a.views) < 60 else reach_of(a.views)      # what stands round where we look from, wherever the set has its middle
    P, obj = near_part(P, obj, home, a_far)
    area = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2; fix = json.load(open(a.fixes)) if a.fixes and os.path.exists(a.fixes) else {}; fix.update({'first': a.first} if a.first >= 0 else {}); marked(a, fix); gone = np.array([any(w in j['name'] for w in fix.get('drop', [])) for j in J]); keep = solid[obj] & (area > 1e-8) & (np.linalg.norm(P - home, axis=-1).max(1) < a_far)
    keep[keep] = set_fix.once(J, P[keep], obj[keep]); keep &= ~gone[obj]
    for b in fix.get('drop_box', []): keep &= ~((P > b[:3]) & (P < b[3:])).all((1, 2))
    P, obj = P[keep], obj[keep]
    for b in fix.get('nudge', []):           # two faces in one plane flicker: what lies whole in the box steps a few millimetres aside (roberts/fight.py finds them)
        q = set_fix.named(J, obj, [b['of']]) & ((P > b['box'][:3]) & (P < b['box'][3:])).all((1, 2)); P = P.copy(); P[q] += np.array(b['by'], P.dtype); say('nudged %d corners of %s' % (q.sum() * 3, b['of']))
    prop = set_fix.boxes(fix.get('support', [])); P = np.concatenate([P, prop]); obj = np.r_[obj, np.full(len(prop), len(J))]; J.append(dict(name='Support', tris=len(prop), kind='solid', both=False)); both = np.r_[both, False]; say(len(prop) // 12, 'supports')
    sky = a_far > 120 or any((View(a.views, v, (256, 144)).z > .98 * reach_of(a.views)).mean() > .001 for v in json.load(open(a.views + '/views.json')))
    if sky and not fix.get('no_sky') and not any('Sky_Dome' in j['name'] for j in J):          # outdoors, and a room whose window shows the sky: the painted sky, on a dome past everything
        R = 1.05 * a_far; el = np.radians(np.r_[-6, -2, np.linspace(1, 88, 15)]); az = np.linspace(0, 2 * np.pi, 49); g = home + R * np.stack([np.cos(el)[:, None] * np.sin(az), np.repeat(np.sin(el)[:, None], 49, 1), np.cos(el)[:, None] * np.cos(az)], -1)
        A, B, C, D = g[:-1, :-1], g[:-1, 1:], g[1:, 1:], g[1:, :-1]; T = np.concatenate([np.stack([A, B, C], 2), np.stack([A, C, D], 2)]).reshape(-1, 3, 3); m = T.mean(1) - home; flip = (-np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) * m).sum(1) > 0; T[flip] = T[flip][:, [0, 2, 1]]; P = np.concatenate([P, T]); obj = np.r_[obj, np.full(len(T), len(J))]; both = np.r_[both, False]
    shown = in_shots.cameras(a.shots) if a.shots else []
    if shown: k_ = in_shots.in_frame(P, shown); P, obj = P[k_], obj[k_]
    views = [v for v in json.load(open(a.views + '/views.json')) if os.path.exists('%s/v%03d.png' % (a.painted, v['k']))]; V = [View(a.views, v) for v in views]; eyes = np.array([v.pos for v in V]); P, obj = cut(P, obj, eyes)
    if shown: k_ = in_shots.in_frame(P, shown); P, obj = P[k_], obj[k_]; k_ = in_shots.not_hidden(P, shown); P, obj = P[k_], obj[k_]
    area = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2; say(len(P), 'triangles', '%.0f m2' % area.sum(), len(V), 'paintings')
    for v in V:
        z = v.z; g = np.maximum.reduce([np.abs(np.diff(z, axis=0, append=z[-1:])), np.abs(np.diff(z, axis=1, append=z[:, -1:])), np.abs(np.diff(z, axis=0, prepend=z[:1])), np.abs(np.diff(z, axis=1, prepend=z[:, :1]))]); v.edge = cv2.distanceTransform((g < .03 + .04 * z).astype(np.uint8), cv2.DIST_L2, 3).astype('f')
        im = cv2.imread('%s/v%03d.png' % (a.painted, v.k))[..., ::-1].astype('f'); v.im = im; v.low = cv2.GaussianBlur(im, (0, 0), im.shape[1] / 90); v.sx, v.sy = im.shape[1] / v.w, im.shape[0] / v.h; v.f = v.w / 2 / v.tx * v.sx
        # where the painting drew something else than the set has there, another angle's paint comes first; a box in the fixes ("skip": {"angle, from 0": [[left, top, right, bottom] in shares of the picture]}) is never used
        f = '%s/v%03d.fits.png' % (a.painted, v.k); v.ok = np.ones((v.h, v.w), 'f')
        if os.path.exists(f) and not (v.k in fix.get('trust', []) and lines_up(f)): v.ok = .15 + .85 * np.clip((cv2.resize(cv2.imread(f, 0), (v.w, v.h)).astype('f') / 255 - .15) / .3, 0, 1)
        ours = made_for(a.painted, v.k, fix)      # an angle painted again since owes the boxes nothing
        for x0, y0, x1, y1 in fix.get('skip', {}).get(str(v.k), []) if ours else []: v.ok[int(y0 * v.h):int(np.ceil(y1 * v.h)), int(x0 * v.w):int(np.ceil(x1 * v.w))] = 0
        if ours and fix.get('sky', {}).get(str(v.k)):                    # what was painted into the open sky and does not stand there ("sky": the same kind of boxes)
            up = cv2.resize((v.z > .98 * v.reach).astype(np.uint8), (im.shape[1], im.shape[0]), interpolation=cv2.INTER_NEAREST) > 0; im, mended = sky_beside(im, up, fix['sky'][str(v.k)]); v.im = im.astype('f'); v.low = cv2.GaussianBlur(v.im, (0, 0), im.shape[1] / 90); v.ok = np.where(cv2.resize(mended.astype(np.uint8), (v.w, v.h), interpolation=cv2.INTER_NEAREST) > 0, 1, v.ok)
    behind(V, a.painted, fix)
    # the glare of one painting against the next: each is brought to what they agree on, slowly over the picture (draft 2: more than one number a painting)
    # two paintings of one wall never hang its pictures in quite the same place, and six of one street are six streets. "taken": [{"box": [x0, y0, z0, x1, y1, z1], "from": [angles, from 0]}]:
    # what lies in that box is painted by the first of these that sees it; the next only where the ones before it saw nothing; no other at all. The first box that holds a spot counts (2026-12-25)
    taken = [(np.array(b['box'], float), b['from']) for b in fix.get('taken', [])]
    def share(Q, k):
        out, free = np.ones(len(Q)), np.ones(len(Q), bool)
        for b, of in taken: m = free & ((Q > b[:3]) & (Q < b[3:])).all(1); free &= ~m; out[m] = .001 ** of.index(k) if k in of else 0
        return out
    thin = [(b['angle'], np.array(b['box'], float), float(b.get('loose', .25))) for b in fix.get('bend', []) if b.get('through')]      # "loose": how far before the wall that thing stood, metres
    TH = by_thing(a, fix, J, obj, V, P) if a.things else None
    def seen(Q, N, two, v, th=None):
        """how well this painting saw these spots, and where in it they are"""
        x, y, z = v.look(Q); ins = (z > .12) & (x > 1) & (y > 1) & (x < v.w - 2) & (y < v.h - 2); s = np.zeros(len(Q), 'f'); i = np.where(ins)[0]
        if len(i):
            X, Y, z_ = x[i], y[i], z[i]; xi, yi = X.astype(int), Y.astype(int); D = np.stack([v.z[yi, xi], v.z[yi, xi + 1], v.z[yi + 1, xi], v.z[yi + 1, xi + 1]]); r = v.pos - Q[i]; r /= np.linalg.norm(r, axis=1, keepdims=True); c = (r * N[i]).sum(1); c = np.where(two[i], np.abs(c), c)
            tol = .012 + .006 * z_ + .02 * z_ / v.f * 3 / np.maximum(np.abs(c), .08); near = (np.abs(D - z_) < tol).any(0) & (c > .04)
            for k_, b_, *_ in thin: near |= (k_ == v.k) & ((Q[i] > b_[:3]) & (Q[i] < b_[3:])).all(1) & (D > z_ - (_[0] if _ else .25)).all(0)      # something thin stood before it that is dropped now: the painting shows it flat on the door
            up = np.linalg.norm(Q[i] - home, axis=1) > 1.02 * a_far; near = np.where(up, (D > .98 * v.reach).all(0), near); fine = v.f / z_ * np.maximum(c, 0); rim = np.minimum.reduce([X, Y, v.w - X, v.h - Y]) / (.07 * v.w); e = np.clip(v.edge[yi, xi] / 5, 0, 1); s[i] = near * fine * np.clip(rim, .02, 1) * (.12 + .88 * e) * v.ok[yi, xi]
            if TH is not None and th is not None:           # where the painter has this very thing; nothing where something else is painted there
                x, y = x.copy(), y.copy(); x[i], y[i], m_ = TH.where(v, th[i], X, Y); s[i] *= m_
        return s, x, y
    # a door the painting drew leaning ("bend": [{"angle", "box", "axis": 0 for a wall that faces east or west, 2 north or south, "by": [[along the wall, up, how far beside that place the painting has it, how far above], …]}]): its paint is fetched from where it is
    from scipy.interpolate import RBFInterpolator
    bends = [(b['angle'], np.array(b['box'], float), 2 - b['axis'], RBFInterpolator(np.array(b['by'], float)[:, :2], np.array(b['by'], float)[:, 2:], kernel='linear')) for b in fix.get('bend', []) if b['axis'] != 1]
    # a floor ("axis": 1) is bent the same way, "by": [[x, z, how far beside in x, above, in z], …]
    bends += [(b['angle'], np.array(b['box'], float), None, RBFInterpolator(np.array(b['by'], float)[:, :2], np.array(b['by'], float)[:, 2:], kernel='linear')) for b in fix.get('bend', []) if b['axis'] == 1]
    def bent(Q, v, x, y):
        for k, b, al, by in bends:
            if k != v.k: continue
            m = ((Q > b[:3]) & (Q < b[3:])).all(1)
            if m.any() and al is None: q = Q[m] + np.concatenate([by(Q[m][s_:s_ + 40000][:, [0, 2]]) for s_ in range(0, int(m.sum()), 40000)]); x, y = x.copy(), y.copy(); x[m], y[m], _ = v.look(q)
            elif m.any(): q = Q[m].copy(); o = np.concatenate([by(q[s_:s_ + 40000][:, [al, 1]]) for s_ in range(0, len(q), 40000)]); q[:, al] += o[:, 0]; q[:, 1] += o[:, 1]; x, y = x.copy(), y.copy(); x[m], y[m], _ = v.look(q)
        return x, y
    N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); N /= -np.linalg.norm(N, axis=1, keepdims=True)                          # Godot winds its fronts clockwise
    two = both[obj]; c, uv, _ = charts(P, obj, eyes); nc = c.max() + 1; probe = np.concatenate([P.mean(1), (P[:, 0] + P.mean(1)) / 2, (P[:, 1] + P.mean(1)) / 2, (P[:, 2] + P.mean(1)) / 2]); best = np.zeros(len(P), 'f')
    for v in V: best = np.maximum(best, seen(probe, np.tile(N, (4, 1)), np.tile(two, 4), v, TH and np.tile(TH.of, 4))[0].reshape(4, -1).max(0))
    if TH: TH.lead(np.stack([seen(probe[:len(P)], N, two, v, TH.of)[0] for v in V]), area, fix, V, P, N, seen, two)
    want = np.zeros(nc); 
    for q in (0,): np.maximum.at(want, c, best)
    far = np.full(nc, 1e9); np.minimum.at(far, c, np.linalg.norm(P.mean(1)[:, None] - eyes, axis=-1).min(1)); want = np.clip(want, np.minimum(a.plain, 4 * a.plain / np.maximum(far, .1)), a.fine); lo = np.full((nc, 2), 1e9); hi = np.full((nc, 2), -1e9); np.minimum.at(lo, c, uv.min(1)); np.maximum.at(hi, c, uv.max(1)); size = hi - lo
    for b in fix.get('twins', []):                             # walls that will wear another's paint need room for it
        m = np.zeros((nc, 3)); np.add.at(m, c, P.mean(1)); m /= np.bincount(c, minlength=nc)[:, None]; k_ = ((m > b[:3]) & (m < b[3:])).all(1); want[k_] = np.maximum(want[k_], 300)
    say(nc, 'charts; %.0f m2 seen by a painting; %.1f M texels wanted' % (area[best > 0].sum(), (size.prod(1) * want ** 2).sum() / 1e6)); k = 1.0
    while True:
        d = np.maximum(want * k, 1); w = np.ceil(size * d[:, None]).astype(int) + 5; big = w[:, 0] > a.width; d[big] *= (a.width - 6) / w[big, 0]; w = np.ceil(size * d[:, None]).astype(int) + 5
        x0, y0, tall = pack(w[:, 0], w[:, 1], a.width)
        if tall <= a.tall: break
        k *= max(.80, min(.97, (a.tall / tall) ** .55))
    H = -(-tall // 64) * 64; say('texture %d x %d, detail kept %.2f' % (a.width, H, k)); W = a.width
    at = (uv - lo[c][:, None]) * d[c][:, None, None] + np.stack([x0, y0], 1)[c][:, None] + 2.5                                       # texels, centres on the half
    own = np.full((H, W), -1, np.int32); q8 = np.round((at - .5) * 256).astype(np.int32)                                            # which triangle each texel lies on: a wide outline first, the faces over it
    for i in range(len(P)): cv2.polylines(own, [q8[i]], True, i, 2, cv2.LINE_8, 8)
    for i in np.argsort(-area, kind='stable'): cv2.fillConvexPoly(own, q8[i], int(i), cv2.LINE_8, 8)
    own = own.ravel()
    cell = np.where(own >= 0)[0]; say('%.1f M texels in use of %.1f' % (len(cell) / 1e6, H * W / 1e6)); rgb = np.zeros((H * W, 3), np.uint8); sure = np.zeros(H * W, np.uint8)
    # each texel: where it is in the room, who saw it
    nn = N; e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; f1, f2 = at[:, 1] - at[:, 0], at[:, 2] - at[:, 0]; det = f1[:, 0] * f2[:, 1] - f1[:, 1] * f2[:, 0]; det = np.where(np.abs(det) < 1e-9, 1e-9, det)
    def place(cells): t = own[cells]; q = np.stack([cells % W + .5, cells // W + .5], 1) - at[t, 0]; u = (q[:, 0] * f2[t, 1] - q[:, 1] * f2[t, 0]) / det[t]; w_ = (f1[t, 0] * q[:, 1] - f1[t, 1] * q[:, 0]) / det[t]; return P[t, 0] + e1[t] * u[:, None] + e2[t] * w_[:, None], t
    place.of, place.lo, place.hi = own, P.min(1), P.max(1); place.name = np.array([set_fix.name_of(j) for j in J] + ['Sky'] * 9)[np.minimum(obj, len(J))]
    def pick(im, x, y): return cv2.remap(im, x.astype('f').reshape(-1, 1024), y.astype('f').reshape(-1, 1024), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(-1, im.shape[2])
    # small things ("whole": their size in metres at the most): each side takes its paint from the one painting that saw it best, for two paintings of the same small window never agree and their mean is a smudge
    small = size.max(1) < fix.get('whole', 0); sharp = np.zeros((len(V), nc), 'f'); got = np.zeros((len(V), nc), 'f')
    if small.any():
        some = cell[::5]; some = some[small[c[own[some]]]]
        for s in range(0, len(some), 1 << 19):
            Q, t = place(some[s:s + (1 << 19)])
            for i, v in enumerate(V): q = seen(Q, nn[t], two[t], v, TH and TH.of[t])[0]; sharp[i] += np.bincount(c[t], q, minlength=nc) * v.lead; got[i] += np.bincount(c[t], q > 0, minlength=nc)
        got = got[sharp.argmax(0), np.arange(nc)] / np.maximum(np.bincount(c[own[some]], minlength=nc), 1)      # how much of a side its own painting looked at
        sharp = (sharp / np.maximum(sharp.max(0), 1e-9)) ** 16; sharp[:, ~small] = 1; say('%d small sides, each from one painting' % small.sum())
    def job(s):
        cc = cell[s:s + (1 << 19)]; Q, t = place(cc); NN, TW = nn[t], two[t]; sh = np.zeros((len(cc), 3)); wh = np.zeros(len(cc)) + 1e-90; sl = sh.copy(); wl = wh.copy(); ws = wh.copy(); top = np.zeros(len(cc), 'f')
        for k_, v in enumerate(V):
            q, x, y = seen(Q, NN, TW, v, TH and TH.of[t]); x, y = bent(Q, v, x, y); i = np.where(q > 0)[0]
            if not len(i): continue
            n_ = len(i); ii = np.concatenate([i, np.full(-n_ % 1024, i[-1])]); X, Y = (x[ii] + .5) * v.sx - .5, (y[ii] + .5) * v.sy - .5; im = pick(v.im, X, Y)[:n_]; low = pick(v.low, X, Y)[:n_]; (TH.even(v, im, low) if TH else None); im, low = (np.tile(WHO[v.k % 16], (n_, 1)).astype('f'),) * 2 if a.who else (im, low); q = q[i]; part_ = share(Q[i], v.k) * (TH.part[k_, TH.of[t[i]]] if TH else 1); pull = sharp[k_, c[t[i]]] + 1e-7; a1 = np.where(small[c[t[i]]], q * 1e-3, q ** 6 * 1e-9) * pull; a2 = q ** 1.2 * pull ** .5
            a1 = a1 * part_ ** (3.5 if TH else 2); a2 = a2 * part_ ** (2. if TH else 1.5); q = q * (part_ > 0)
            if v.lead == 1: top[i] = np.maximum(top[i], q)
            else: g = np.clip((q / np.maximum(top[i], 1e-6) - 6) / 12, 0, 1); a1 = a1 * g; a2 = a2 * g      # of the earlier set (behind): only where the new ones see nothing, or hardly graze it
            sh[i] += (im - low) * a1[:, None]; wh[i] += a1; sl[i] += low * a2[:, None]; wl[i] += a2; ws[i] += q ** 1.2
        off_ = np.minimum.reduce([np.linalg.norm(Q - e_, axis=1) for e_ in eyes])                                                            # far things are painted small: they count as seen all the same (2026-12-25: the sky and the houses out of a window went dark)
        return s, np.clip(sh / wh[:, None] + sl / wl[:, None] + .5, 0, 255).astype(np.uint8), (np.clip(ws / (a.plain * .25 * np.minimum(1, 8 / np.maximum(off_, .1))) ** 1.2, 0, 1) * 255).astype(np.uint8)
    from multiprocessing.pool import ThreadPool
    if a.hold and os.path.exists(a.hold): held = np.load(a.hold); rgb, sure = held['rgb'], held['sure']
    else:
      with ThreadPool(a.jobs) as pool:
        for s, c_, u_ in pool.imap_unordered(job, range(0, len(cell), 1 << 19)): cc = cell[s:s + (1 << 19)]; rgb[cc] = c_; sure[cc] = u_
    for b in fix.get('mend', []):                                                                                                   # marked in the studio: this paint is wrong
        for s in range(0, len(cell), 1 << 21): cc = cell[s:s + (1 << 21)]; Q, _ = place(cc); sure[cc[((Q > b[:3]) & (Q < b[3:])).all(1)]] = 0
    if a.hold and not os.path.exists(a.hold): np.savez(a.hold, rgb=rgb, sure=sure)
    for b in json.load(open(a.plates)) if a.plates else []:          # floors, walls and rugs that were laid flat and made whole first (plate.py)
        pic = cv2.imread(os.path.dirname(a.plates) + '/plates/%s.png' % b['name'])[..., ::-1]; ax = b['axis']; u0, u1, v0, v1 = b['box']; bx = [0, 0, 0, 0, 0, 0]; bx[ax], bx[ax + 3] = b['at'] - b.get('deep', .04), b['at'] + b.get('deep', .04); U, V_ = (2, 1) if ax == 0 else (0, 2) if ax == 1 else (0, 1); bx[U], bx[U + 3], bx[V_], bx[V_ + 3] = u0, u1, v0, v1; names_ = b.get('things', [b['thing']])
        for o in b.get('onto', []):          # or as a material, boards that run on: what lies in the box, its grain along that axis of the room, wears the picture mirrored on and on
            pc = pic[::-1].transpose(1, 0, 2) if b.get('upright') else pic; S_ = pic.shape[1] / (u1 - u0); lo_, hi_ = o['box'][:3], o['box'][3:]
            for ax_ in o.get('axes', range(3)):
                cc, q = picked({'of': o['of'], 'flat': o.get('flat', .58)}, place, cell, nn, o['box'], ax_, 0); al = o['along']; ot = [i for i in range(3) if i not in (ax_, al)]; al, ot = (al, ot[0]) if len(ot) == 1 else (ot[0], ot[1]); fold = lambda x, m: (m - 1) - np.abs(x % (2 * m - 2) - (m - 1)); g_ = o.get('light', [1, 1, 1])[ax_]
                if len(cc): rgb[cc] = np.clip(pc[fold(((q[:, ot] + .37 * ax_) * S_).astype(int), pc.shape[0]), fold(((q[:, al] + .7 * ax_) * S_).astype(int), pc.shape[1])] * g_, 0, 255).astype(np.uint8); sure[cc] = 255
        if 'onto' in b: continue
        cc, q = picked({'of': names_, 'flat': b.get('flat', .8)}, place, cell, nn, bx, ax, b.get('side', 0)); x, y = (q[:, U] - u0) * pic.shape[1] / (u1 - u0) - .5, (q[:, V_] - v0 if ax == 1 else v1 - q[:, V_]) * pic.shape[0] / (v1 - v0) - .5
        for s in range(0, len(cc), 1 << 20): c_ = cc[s:s + (1 << 20)]; n_ = len(c_); X = np.r_[x[s:s + n_], np.zeros(-n_ % 1024)]; Y = np.r_[y[s:s + n_], np.zeros(-n_ % 1024)]; rgb[c_] = pick(pic, X, Y)[:n_]; sure[c_] = 255
        say('%s laid on, %d spots' % (b['name'], len(cc)))
    say('painted; %.0f%% of the texels seen' % (100 * (sure[cell] > 127).mean()))
    if a.who: fix = {k: v for k, v in fix.items() if k in ('drop', 'drop_box', 'swing')}
    for b in fix.get('twins', []) if small.any() else []: twins(rgb, sure, cell, c[own[cell]], lo, size, x0, y0, d, W, uv, P, N, c, b, got)
    if a.who: rgb[cell[sure[cell] < 60]] = 60
    else: fill(a, rgb, sure, cell, place, own, c, nn, W, (np.linalg.norm(P.mean(1) - home, axis=1) < 60).astype('f')); say('the rest filled')
    for b in fix.get('unlit', []):                              # a lamp that was painted burning and is off in the scene: its light is taken out of the paint before a wall is painted anew ("unlit": [{"at", "reach", "much"}])
        for s in range(0, len(cell), 1 << 21): cc = cell[s:s + (1 << 21)]; Q, _ = place(cc); g = 1 - b['much'] * np.exp(-2 * ((Q - b['at']) ** 2).sum(1) / b['reach'] ** 2); w_ = g < .995; rgb[cc[w_]] = np.clip(rgb[cc[w_]] * g[w_, None] + .5, 0, 255).astype(np.uint8)
    if fix.get('wear'):                                         # small things in clean stuff of their own (wear.py)
        import wear
        for b in fix['wear']: wear.wear(rgb, b, place, cell, nn, P, os.path.join(os.path.dirname(a.plates or a.fixes), 'plates'), say)
    for b in fix.get('copy', []): copy(rgb, b, place, cell, nn)
    for b in fix.get('plain', []): plain(rgb, b, place, cell, nn)
    for b in fix.get('bare', []): bare(rgb, b, place, cell, nn)
    for b in fix.get('floor', []): bare_floor(rgb, b, place, cell, nn, P, obj, J)
    for b in fix.get('only', []): only(rgb, b, place, cell, nn)
    for b in fix.get('field', []): field(rgb, b, place, cell, nn)
    for b in fix.get('crown', []): crown(rgb, b, place, cell, nn)
    for b in fix.get('tint', []): tint(rgb, b, place, cell, nn)
    # out past the edges of every chart, so that smaller sizes do not take the dark in
    img = rgb.reshape(H, W, 3); have = (own >= 0).reshape(H, W).astype(np.uint8)
    for _ in range(6):
        w_ = cv2.boxFilter(have.astype('f'), -1, (3, 3), normalize=False); m = cv2.boxFilter(img.astype('f') * have[..., None], -1, (3, 3), normalize=False); new = (have == 0) & (w_ > 0); img[new] = (m[new] / w_[new][:, None]); have[new] = 1
    if a.ground > 0: ground(img, a, P, own, place, cell, nn, home, W, H); say('the shadow under things')
    P = set_fix.moved(P, J, obj, fix); part = np.full(len(P), -1)
    for i, g in enumerate(fix.get('swing', [])): part[obj < len(J)] = np.where(set_fix.named(J, obj[obj < len(J)], g['of']), i, part[obj < len(J)])
    if a.show: cv2.imwrite(a.show, cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)[..., ::-1]); np.save(a.show + '.sure.npy', sure[cell][::50])
    save(a, P, at, img, W, H, part, fix.get('swing', []), obj, [j['name'] for j in J], fix.get('touch')); say('%.1f MB' % (os.path.getsize(a.out) / 1e6))


def fill(a, rgb, sure, cell, place, own, chart, nn, W, near_by, eyes=None):
    """where no painting looked: the colour of what is seen nearest, changing slowly, and over it the grain of a painted patch that is like it (draft 2)"""
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(1); H = len(own) // W; todo = cell[sure[cell] < 250]; s_ = cell[sure[cell] > 200]; s_ = rng.choice(s_, min(len(s_), 4000000), replace=False)
    # what is seen, thinned to one spot a hand's breadth, so that a finely painted corner does not outvote a wall
    Q, t = place(s_); key = np.concatenate([Q, nn[t] * .35], 1); b = np.floor(key / .06).astype(np.int64); h = b @ np.array([1, 4001, 16008001, 64048012001 % (1 << 40), 7919, 104729]); _, inv, n = np.unique(h, return_inverse=True, return_counts=True); inv = inv.ravel(); add = lambda x: np.stack([np.bincount(inv, x[:, k]) for k in range(x.shape[1])], 1) / n[:, None]; tree = cKDTree(add(key)); C = add(rgb[s_].astype('f'))
    g = 8; kx = (todo % W) // g + (todo // W) // g * (W // g + 1); u, first, inv = np.unique(kx.astype(np.int64) * 200000 + chart[own[todo]] % 200000, return_index=True, return_inverse=True); q, t = place(todo[first]); far, i = tree.query(np.concatenate([q, nn[t] * .35], 1), k=48, workers=-1)
    w = np.exp(-(far - far[:, :1]) / (.22 * far[:, :1] + .05)) + 1e-6; w *= np.clip((far[:, -1:] - far) / (far[:, -1:] - far[:, :1] + 1e-6), 0, 1) + 1e-3; c = (C[i] * w[..., None]).sum(1) / w.sum(1, keepdims=True); c *= np.clip(1.04 - .32 * far[:, :1] / (1 if eyes is None else np.maximum(1, np.linalg.norm(q[:, None] - eyes, axis=-1).min(1, keepdims=True) / 3)), .45, 1); k = (sure[todo] / 255.)[:, None]; k = k * k * (3 - 2 * k); img = rgb.reshape(H, W, 3); on = own >= 0
    rgb[todo] = np.clip(rgb[todo] * k + c[inv.ravel()] * (1 - k), 0, 255); un = np.zeros(H * W, 'f'); un[todo] = 1 - k[:, 0]; un = un.reshape(H, W, 1); w_ = cv2.GaussianBlur(on.reshape(H, W).astype('f'), (0, 0), 9)[..., None] + 1e-4; soft = cv2.GaussianBlur(img.astype('f') * on.reshape(H, W, 1), (0, 0), 9) / w_; img[:] = np.clip(img * (1 - un) + soft * un + .5, 0, 255)      # no steps between those cells
    # the grain: patches of 64 that are painted all over, each less its own slow colour. None with a pattern (blinds, tiles): on a plain wall that shows
    B = 64; hb, wb = H // B, W // B; good = (sure.reshape(H, W) > 200) & on.reshape(H, W); full = np.argwhere(good[:hb * B, :wb * B].reshape(hb, B, wb, B).all((1, 3))); say('%d painted patches to take the grain from' % len(full))
    if len(full) < 20: return
    full = full[rng.permutation(len(full))[:6000]]; T = np.stack([img[y * B:y * B + B, x * B:x * B + B] for y, x in full]).astype('f'); mean = T.mean((1, 2)); D = np.stack([x - cv2.GaussianBlur(x, (0, 0), 14) for x in T]); rough = D.std((1, 2, 3)); cq, ct = place(np.array([(y * B + B // 2) * W + x * B + B // 2 for y, x in full])); hue = np.stack([(T[..., 0] - T[..., 1]).std((1, 2)), (T[..., 2] - T[..., 1]).std((1, 2))]).max(0); F = np.abs(np.fft.rfft2(D.mean(-1))) ** 2; F[:, 0, 0] = 0; even = F.reshape(len(F), -1).max(1) / (F.sum((1, 2)) + 1e-6); ok = (rough > 2) & (rough < np.percentile(rough, 60)) & (hue < 6 if (hue < 6).sum() > 40 else True) & (even < max(.10, np.percentile(even, 50))); T, mean, D, cq, ct = T[ok], mean[ok], D[ok], cq[ok], ct[ok]      # plain stuff only: no bits of a poster on the ceiling
    pull = lambda q, n_, c_: np.concatenate([q * .5, n_ * .8, c_ / 28], 1); near = cKDTree(pull(cq, nn[ct], mean)); own_c = chart[own[todo]]; o = np.argsort(own_c, kind='stable'); oc = own_c[o]; start = np.r_[0, np.where(np.diff(oc))[0] + 1]; stop = np.r_[start[1:], len(oc)]; mid = todo[o[(start + stop) // 2]]; mq, mt = place(mid); lay = np.stack([np.add.reduceat(rgb[todo[o]][:, k_].astype('f'), start) for k_ in range(3)], 1) / (stop - start)[:, None]; pick2 = near.query(pull(mq, nn[mt], lay), k=6, workers=-1)[1]
    who = np.zeros(len(todo), np.int32); who[o] = np.repeat(np.arange(len(start)), stop - start); a_, b_ = pick2[:, 0], pick2[np.arange(len(pick2)), rng.integers(1, 6, len(pick2))]; x, y = todo % W, todo // W; fold = lambda v, off: np.abs((v + off) % (2 * B) - B + .5).astype(int).clip(0, B - 1)
    mask = cv2.resize(rng.random((H // 40, W // 40)).astype('f'), (W, H), interpolation=cv2.INTER_CUBIC).ravel()[todo]; m = np.clip((mask - .5) * 3 + .5, 0, 1); m = m * m * (3 - 2 * m)
    for s in range(0, len(todo), 1 << 21):
        z = slice(s, s + (1 << 21)); v = who[z]; r1 = D[a_[v], fold(y[z], 0), fold(x[z], 0)]; r2 = D[b_[v], fold(y[z], 37), fold(x[z], 23)]; base = rgb[todo[z]].astype('f'); lum = base.mean(1, keepdims=True); g1, g2 = (np.clip((lum + 6) / (mean[q_[v]].mean(1, keepdims=True) + 6), .3, 1.5) for q_ in (a_, b_)); e = np.sqrt(1 - m[z])[:, None], np.sqrt(m[z])[:, None]; rgb[todo[z]] = np.clip(base + (r1 * g1 * e[0] + r2 * g2 * e[1]) * (1 - k[z]) * near_by[own[todo[z]]][:, None] + .5, 0, 255)      # the sky and the far bank stay soft: a painted patch up there reads as what it was cut from


def marked(a, fix):
    """the splat studio's marks (tools/SplatStudio.gd): wrong paint grows again, what is to go goes; windows, covers and lights the game does by itself"""
    if not a.marks or not os.path.exists(a.marks): return
    for m in json.load(open(a.marks)).get('marks', []):
        if m['kind'] == 'wrong': fix.setdefault('mend', []).append(m['box'])
        if m['kind'] in ('hovering', 'window'): fix.setdefault('drop_box', []).append(m['box'])
    say('%d marks from the splat studio' % len(json.load(open(a.marks)).get('marks', [])))


def twins(rgb, sure, cell, of, lo, size, x0, y0, d, W, uv, P, N, c, b, got):
    """many small houses in a row ("twins": [box]): a wall no painting looked at wears the wall of another one of about its size, windows and all, instead of a smudge"""
    n = len(size); mid = np.zeros((n, 3)); np.add.at(mid, c, P.mean(1)); up = np.zeros(n); np.add.at(up, c, np.abs(N[:, 1])); m = np.bincount(c, minlength=n); mid /= m[:, None]; up /= m
    here = ((mid > b[:3]) & (mid < b[3:])).all(1) & (up < .2) & (size.min(1) > .03) & (size.max(1) < .9); on = np.bincount(of, minlength=n); had = np.bincount(of, sure[cell] / 255., minlength=n) / np.maximum(on, 1)
    good = np.where(here & (had > .93) & (got > .93))[0]; bare = np.where(here & (had < .6))[0]; H = len(rgb) // W; img = rgb.reshape(H, W, 3); order = np.argsort(of, kind='stable'); start = np.searchsorted(of[order], np.arange(n + 1)); rng = np.random.default_rng(5); done = 0
    if len(good) < 8: return
    lum = rgb[cell].mean(1); m1 = np.bincount(of, lum, minlength=n) / np.maximum(on, 1); m2 = np.sqrt(np.maximum(np.bincount(of, lum * lum, minlength=n) / np.maximum(on, 1) - m1 * m1, 0)); good = good[m2[good] >= np.percentile(m2[good], 45)]      # the ones with windows in them
    for k in bare:
        off = np.abs(np.log(size[good] / size[k])).max(1) - .08 * np.log(np.maximum(d[good], 1)) + .15 * rng.random(len(good)); g = good[off.argmin()]
        if np.abs(np.log(size[g] / size[k])).max() > .7: continue
        cc = cell[order[start[k]:start[k + 1]]]; u = np.stack([cc % W - x0[k] - 2, cc // W - y0[k] - 2], 1) / (size[k] * d[k]); q = np.clip(u, 0, 1) * size[g] * d[g] + 2 + [x0[g], y0[g]]; w = (sure[cc] / 255.)[:, None]; w = w * w
        got = cv2.remap(img, q[:, 0].astype('f')[None], q[:, 1].astype('f')[None], cv2.INTER_LINEAR)[0] if len(cc) < 32000 else img[q[:, 1].astype(int), q[:, 0].astype(int)]
        rgb[cc] = rgb[cc] * w + got * (1 - w); sure[cc] = 255; done += 1
    say('%d walls of %d wear the paint of another like them' % (done, len(bare)))


def lines_up(f):
    """a painting is only trusted while its own check says that it matches the set: a later one may not"""
    try: return bool(json.load(open(f.replace('.fits.png', '.json'))).get('good', True))
    except (OSError, ValueError): return True


def copy(rgb, b, place, cell, nn):
    """paint from beside, as a painter lifts it: what lies in the box wears what is "by" metres away ("copy": [{"box", "by": [x, y, z], "soft": metres its edge takes, "of": [x, y, z] only sides that face this way,
    "from": [x, y, z] take it from sides that face this way, "gain": so much brighter}]). For a thing that was painted lying on a cloth and is in somebody's hands in the scene (2026-12-25)"""
    from scipy.spatial import cKDTree
    lo, hi, by, soft = np.array(b['box'][:3], float), np.array(b['box'][3:], float), np.array(b['by'], float), b.get('soft', .03); pad = .03; to, fr, tq, fq = [], [], [], []
    for s in range(0, len(cell), 1 << 21):
        cc = cell[s:s + (1 << 21)]; Q, t = place(cc); m = ((Q > lo) & (Q < hi)).all(1)
        if 'of' in b: m &= (nn[t] @ np.array(b['of'], float)) > .6
        to.append(cc[m]); tq.append(Q[m]); m = ((Q > lo + by - pad) & (Q < hi + by + pad)).all(1) & ~((Q > lo) & (Q < hi)).all(1)
        if 'from' in b: m &= (nn[t] @ np.array(b['from'], float)) > .6
        fr.append(cc[m]); fq.append(Q[m])
    to, fr, tq, fq = np.concatenate(to), np.concatenate(fr), np.concatenate(tq), np.concatenate(fq)
    if not len(to) or not len(fr): say('nothing to copy for', b['box']); return
    far, i = cKDTree(fq).query(tq + by, k=3, workers=-1); w = 1 / (far + 1e-4); w /= w.sum(1, keepdims=True); new = (rgb[fr[i]].astype('f') * w[..., None]).sum(1) * b.get('gain', 1)
    e = np.minimum(tq - lo, hi - tq); e = np.where(hi - lo > 3 * soft, e, 9).min(1); g = np.clip(e / soft, 0, 1)[:, None] if soft > 0 else 1; g = g * g * (3 - 2 * g); rgb[to] = np.clip(rgb[to] * (1 - g) + new * g + .5, 0, 255).astype(np.uint8)


def bare(flat, b, place, cell, nn):
    """a piece of wall with nothing on it, where every painting left the ghost of something that stands elsewhere ("bare": [{"box", "axis": 0 for a wall that faces east or west, 2 north or south, "like": [low, high]}]):
    it takes the wall's own colour from the clean band between those two heights, straight up or down from there, and a little of its unevenness. "melt": over how many metres it goes over into what is above the box; "along": take that colour from this stretch of the wall instead; "rough": how much more uneven; "flat": 0 takes the edges of things in the box too; "by": so much darker; "top": [[along, height], …] where it ends above, when that slopes"""
    lo, hi = np.array(b['box'][:3], float), np.array(b['box'][3:], float); ax = b['axis']; al = 2 - ax; y0, y1 = b['like']; cc, q = [], []; bc, bq = [], []
    for s in range(0, len(cell), 1 << 21):
        c = cell[s:s + (1 << 21)]; Q, t = place(c); flat_on = np.abs(nn[t, ax]) > b.get('flat', .8) - 1e-3; w = (Q > lo) & (Q < hi); k = w.all(1) & flat_on; cc.append(c[k]); q.append(Q[k]); k = w[:, ax] & (((Q[:, al] > b['along'][0]) & (Q[:, al] < b['along'][1])) if 'along' in b else w[:, al]) & (Q[:, 1] > y0) & (Q[:, 1] < y1) & flat_on; bc.append(c[k]); bq.append(Q[k])
    cc, q, bc, bq = map(np.concatenate, (cc, q, bc, bq))
    if not len(cc) or not len(bc): return
    if 'along' in b: bq = bq.copy(); bq[:, al] = lo[al] + (hi[al] - lo[al]) * (np.arange(len(bq)) % 997) / 997     # one colour for all of it
    n = int((hi[al] - lo[al]) / .02) + 1; i = ((bq[:, al] - lo[al]) / .02).astype(int); row = np.array([[np.median(flat[bc[i == j], k]) if (i == j).any() else np.nan for k in range(3)] for j in range(n)]); g = ~np.isnan(row[:, 0]); row = np.stack([np.interp(np.arange(n), np.where(g)[0], row[g, k]) for k in range(3)], 1); row = np.stack([np.convolve(np.pad(row[:, k], 8, 'edge'), np.hanning(19)[1:-1] / np.hanning(19)[1:-1].sum(), 'valid') for k in range(3)], 1)
    u = np.clip((q[:, al] - lo[al]) / .02, 0, n - 1.001); a = u.astype(int); f = (u - a)[:, None]; want = (row[a] * (1 - f) + row[np.minimum(a + 1, n - 1)] * f) * b.get('by', 1)
    rng = np.random.default_rng(5); S = .012; h, w = int((hi[1] - lo[1]) / S) + 3, int((hi[al] - lo[al]) / S) + 3; no = sum(cv2.GaussianBlur(rng.standard_normal((h, w)).astype('f'), (0, 0), r) * r * m for r, m in ((.8, 1.2), (3, 1.5), (9, 2.2))) * b.get('rough', 1); want += cv2.remap(no, (q[:, al] / S - lo[al] / S).astype('f').reshape(-1, 1), ((q[:, 1] - lo[1]) / S).astype('f').reshape(-1, 1), cv2.INTER_LINEAR) if len(q) < 32000 else no[((q[:, 1] - lo[1]) / S).astype(int), ((q[:, al] - lo[al]) / S).astype(int)][:, None]
    e = np.minimum.reduce([q[:, al] - lo[al], hi[al] - q[:, al]]) if b.get('soft_sides', True) else 1; k = np.clip(e / .03, 0, 1) * (np.clip((hi[1] - q[:, 1]) / b['melt'], 0, 1) if 'melt' in b else 1) * (np.clip((np.interp(q[:, al], *np.array(b['top'], float).T) - q[:, 1]) / b['melt'], 0, 1) if 'top' in b else 1); k = np.broadcast_to(k, len(q))[:, None]; old = flat[cc].astype('f'); flat[cc] = np.clip(old + (want - old) * k + .5, 0, 255); say('%d spots of bare wall' % len(cc))


def bare_floor(flat, b, place, cell, nn, P, obj, J):
    """a piece of floor where the paintings left the legs of a chair that stands elsewhere ("floor": [{"box", "like": [x0, x1] a clean strip beside it, "grain": [x0, z0, x1, z1] a clean piece, "sun": [x, y, z] the way
    the light goes, "of": [names that throw a shadow], "much": how dark, "under": [x0, x1, how much darker by there]}]): the colour of the strip at the same z, the grain of the clean piece, and one shadow of each leg"""
    lo, hi = np.array(b['box'][:3], float), np.array(b['box'][3:], float); g = b['grain']; cc, q, sc, sq, gc, gq = [], [], [], [], [], []
    for s in range(0, len(cell), 1 << 21):
        c = cell[s:s + (1 << 21)]; Q, t = place(c); up = (np.abs(nn[t, 1]) > .8) & (Q[:, 1] > lo[1]) & (Q[:, 1] < hi[1]); k = up & ((Q > lo) & (Q < hi)).all(1); cc.append(c[k]); q.append(Q[k])
        k = up & (Q[:, 0] > b['like'][0]) & (Q[:, 0] < b['like'][1]) & (Q[:, 2] > lo[2] - .1) & (Q[:, 2] < hi[2] + .1); sc.append(c[k]); sq.append(Q[k]); k = up & (Q[:, 0] > g[0]) & (Q[:, 0] < g[2]) & (Q[:, 2] > g[1]) & (Q[:, 2] < g[3]); gc.append(c[k]); gq.append(Q[k])
    cc, q, sc, sq, gc, gq = map(np.concatenate, (cc, q, sc, sq, gc, gq))
    if min(len(cc), len(sc), len(gc)) < 100: say('floor: nothing to take it from'); return
    n = int((hi[2] - lo[2]) / .04) + 6; i = ((sq[:, 2] - lo[2] + .1) / .04).astype(int); row = np.array([np.median(flat[sc[i == j]], 0) if (i == j).any() else [np.nan] * 3 for j in range(n)]); ok = ~np.isnan(row[:, 0]); row = np.stack([np.interp(np.arange(n), np.where(ok)[0], row[ok, k]) for k in range(3)], 1); row = np.stack([np.convolve(np.pad(row[:, k], 3, 'edge'), np.hanning(9)[1:-1] / np.hanning(9)[1:-1].sum(), 'valid') for k in range(3)], 1)
    S = .0035; gw, gh = int((g[2] - g[0]) / S), int((g[3] - g[1]) / S); pic, have = np.zeros((gh, gw, 3), 'f'), np.zeros((gh, gw), 'f'); u, v = ((gq[:, 0] - g[0]) / S).astype(int).clip(0, gw - 1), ((gq[:, 2] - g[1]) / S).astype(int).clip(0, gh - 1)
    np.add.at(pic, (v, u), flat[gc].astype('f')); np.add.at(have, (v, u), 1); f = cv2.GaussianBlur(have, (0, 0), 1.2) + 1e-4; pic = cv2.GaussianBlur(pic, (0, 0), 1.2) / f[..., None] * (have == 0)[..., None] + pic / np.maximum(have, 1)[..., None]; slow = cv2.GaussianBlur(pic, (0, 0), 22); rough = np.clip(pic / np.maximum(slow, 4), .5, 1.6)
    fold = lambda x, m: (m - 1) - np.abs(x % (2 * m - 2) - (m - 1)); grain = rough[fold(((q[:, 2] - lo[2]) / S).astype(int), gh), fold(((q[:, 0] - lo[0]) / S).astype(int), gw)]
    want = np.stack([np.interp((q[:, 2] - lo[2] + .1) / .04, np.arange(n), row[:, k]) for k in range(3)], 1) * grain
    if b.get('under'): a0, a1, d = b['under']; want *= (1 - (1 - d) * np.clip((q[:, 0] - a0) / (a1 - a0), 0, 1))[:, None]
    if b.get('of'):
        sun = np.array(b['sun'], float); sun /= -sun[1]; T = P[np.r_[np.array([any(w in j['name'] for w in b['of']) for j in J]), False][np.minimum(obj, len(J))]]; W, H = int((hi[0] - lo[0] + 1) / .004), int((hi[2] - lo[2] + 1) / .004); dark = np.zeros((H, W), 'f')
        for a, z, soft in ((0, .12, 2), (.12, .3, 5), (.3, .6, 10), (.6, 2, 20)):              # the higher a thing, the softer its shadow
            m = np.zeros((H, W), np.uint8); L = T[(T[:, :, 1].mean(1) >= a) & (T[:, :, 1].mean(1) < z)]
            for t_ in L: e = t_ + sun * t_[:, 1:2]; cv2.fillConvexPoly(m, np.round(np.stack([(e[:, 0] - lo[0] + .5) / .004, (e[:, 2] - lo[2] + .5) / .004], 1)).astype(np.int32), 255)
            dark = np.maximum(dark, cv2.GaussianBlur(m.astype('f') / 255, (0, 0), soft))
        want *= (1 - b.get('much', .4) * dark[((q[:, 2] - lo[2] + .5) / .004).astype(int), ((q[:, 0] - lo[0] + .5) / .004).astype(int)])[:, None]
    e = np.minimum.reduce([q[:, 0] - lo[0], hi[2] - q[:, 2]]); k = np.clip(e / b.get('melt', .05), 0, 1)[:, None]; old = flat[cc].astype('f'); flat[cc] = np.clip(old + (want - old) * k + .5, 0, 255); say('%d spots of bare floor' % len(cc))


def only(flat, b, place, cell, nn):
    """a thing that wears paint of what lies behind it, for the painted one stands a little beside it ("only": [{"box", "ratio": [low, high] of red to blue, "light": [low, high]}]): what is not of its own colour takes the nearest that is"""
    from scipy.spatial import cKDTree
    lo, hi = np.array(b['box'][:3], float), np.array(b['box'][3:], float); cc, q, tt = [], [], []
    for s in range(0, len(cell), 1 << 21): c = cell[s:s + (1 << 21)]; Q, t = place(c); k = ((Q > lo) & (Q < hi)).all(1); cc.append(c[k]); q.append(Q[k]); tt.append(t[k])
    cc, q, tt = map(np.concatenate, (cc, q, tt)); col = flat[cc].astype('f'); rb = (col[:, 0] + 4) / (col[:, 2] + 4); lum = col.mean(1); r, l = b.get('ratio', [0, 99]), b.get('light', [0, 255]); good = (rb > r[0]) & (rb < r[1]) & (lum > l[0]) & (lum < l[1])
    if good.sum() < 200 or good.all(): say('only: %d of %d are its own' % (good.sum(), len(cc))); return
    key = np.concatenate([q * b.get('stretch', [1, 1, 1]), nn[tt] * .05], 1); g = np.where(good)[0]; g = np.random.default_rng(3).permutation(g)[:400000]; d, i = cKDTree(key[g]).query(key[~good], k=8, workers=-1); w = np.exp(-d / (d[:, :1] + .004)); w /= w.sum(1, keepdims=True); mean = (col[g][i] * w[..., None]).sum(1); flat[cc[~good]] = np.clip(mean * .55 + col[g][i[:, 0]] * .45 + .5, 0, 255); say('only: %d of %d were not its own' % ((~good).sum(), len(cc)))


def picked(b, place, cell, nn, box, ax, side):
    lo, hi = np.array(box[:3], float), np.array(box[3:], float); cc, q = [], []; near = (np.isin(place.name, [x for x in np.unique(place.name) if any(w in x for w in b['of']) and not any(w in x for w in b.get('but', []))]) if b.get('of') else True) & ((place.hi > lo) & (place.lo < hi)).all(1) & (np.abs(nn[:, ax]) > b.get('flat', .8) if side == 0 else nn[:, ax] * side > b.get('flat', .8)); cell = cell[near[place.of[cell]]]      # only sides that reach into the box: the rest needs no looking at
    for s in range(0, len(cell), 1 << 21): c = cell[s:s + (1 << 21)]; Q, t = place(c); k = ((Q > lo) & (Q < hi)).all(1); cc.append(c[k]); q.append(Q[k])
    if not cc: return cell[:0], np.zeros((0, 3))
    return np.concatenate(cc), np.concatenate(q)


def tooth(u, v, amp, seed=7):
    """the unevenness of plaster: broad, middling and fine, so that a dark gradient does not band"""
    rng = np.random.default_rng(seed); S = .006; w = 1024; out = np.zeros(len(u), 'f')
    pic = sum(cv2.GaussianBlur(np.pad(rng.standard_normal((w, w)).astype('f'), 64, 'wrap'), (0, 0), r)[64:-64, 64:-64] * r * m for r, m in ((.7, 1.1), (2.2, .9), (7, .8), (22, 1.1)))
    for s in range(0, len(u), 1 << 20): a = (u[s:s + (1 << 20)] / S) % w; c = (v[s:s + (1 << 20)] / S) % w; out[s:s + (1 << 20)] = pic[c.astype(int) % w, a.astype(int) % w]
    return out * amp


def field(flat, b, place, cell, nn):
    """a whole stretch of ceiling or wall that is only itself ("field": [{"box", "axis": 0 east or west, 1 up or down, 2 north or south, "side": which way it faces, "from": another box to take the colour from, "blue": true for these walls}]):
    ("clamp": past the box it is taken from the colour stays as it was at its edge.) Paintings that hang their mouldings, fans and shadows a hand apart leave shreds of all of them there. One slow change of light and colour is fitted to what most of it agrees on, and it is painted anew with that (Andy, 2026-12-25: "the roof needs to be cleaned up, lots of errors in it")"""
    ax = b['axis']; u_, v_ = [i for i in range(3) if i != ax]; cc, q = picked(b, place, cell, nn, b['box'], ax, b.get('side', 0)); fc, fq = picked(b, place, cell, nn, b.get('from', b['box']), ax, b.get('side', 0))
    if not len(cc) or len(fc) < 500: return
    rng = np.random.default_rng(3); k = rng.permutation(len(fc))[:200000]; C = flat[fc[k]].astype('f'); X = fq[k]; lum = C @ [.3, .59, .11]
    ok = lum > 4
    if b.get('blue'): ok &= (C[:, 2] > C[:, 0] * 1.12)
    m = np.median(lum[ok]); ok &= (lum > .72 * m) & (lum < 1.45 * m); c0 = np.array(b.get('from', b['box']), float).reshape(2, 3).mean(0); far = 1. if b.get('clamp') else 9.; r0 = np.maximum(np.ptp(np.array(b.get('from', b['box']), float).reshape(2, 3), 0) / 2, .05)
    B = lambda Q: (lambda a, c: np.stack([np.ones_like(a), a, c, a * c, a * a, c * c], 1)[:, :b.get('terms', 6)])(np.clip((Q[:, u_] - c0[u_]) / r0[u_], -far, far), np.clip((Q[:, v_] - c0[v_]) / r0[v_], -far, far)).astype('f')
    A = B(X); w = ok.astype('f')
    for _ in range(12):
        R = A.T @ (A * w[:, None]) + np.diag([1e-3] + [40.] * (A.shape[1] - 1)).astype('f'); K = np.linalg.solve(R, A.T @ (C * w[:, None])); d = (C - A @ K) @ np.array([.3, .59, .11], 'f'); sd = 1.4826 * np.median(np.abs(d[ok])) + .5; w = ok / (1 + (d / sd) ** 2 * (1 + 2 * (d < 0))) ** 1.5
    want = np.concatenate([B(q[s:s + (1 << 20)]) @ K for s in range(0, len(q), 1 << 20)]); g = want @ np.array([.3, .59, .11], 'f'); want *= (1 + tooth(q[:, u_], q[:, v_], b.get('tooth', .020)))[:, None]
    lo, hi = np.array(b['box'][:3], float), np.array(b['box'][3:], float); soft = b.get('soft', [.04, .04, .04, .04]); e = np.ones(len(q), 'f')
    for x, l, h, s0, s1 in ((q[:, u_], lo[u_], hi[u_], soft[0], soft[1]), (q[:, v_], lo[v_], hi[v_], soft[2], soft[3])):
        if s0: e = np.minimum(e, np.clip((x - l) / s0, 0, 1))
        if s1: e = np.minimum(e, np.clip((h - x) / s1, 0, 1))
    e = (e * e * (3 - 2 * e))[:, None]; old = flat[cc].astype('f'); flat[cc] = np.clip(old + (want - old) * e + rng.random((len(cc), 1)), 0, 255); say('%d spots painted anew, %s (%.0f%% of what was there agreed)' % (len(cc), K[0].round().tolist(), 100 * (w > .3).mean()))


def tint(flat, b, place, cell, nn):
    """a wall that came out greyer than its neighbour at the corner ("tint": [{"box", "axis", "gain": [r, g, b]}]): only what is wall there, not the wood and paper that hang on it"""
    cc, q = picked(b, place, cell, nn, b['box'], b['axis'], 0); C = flat[cc].astype('f'); k = np.clip((C[:, 2] - C[:, 0]) / 5, 0, 1)[:, None]; flat[cc] = np.clip(C * (1 + (np.array(b['gain'], 'f') - 1) * k) + .5, 0, 255)


def crown(flat, b, place, cell, nn):
    """a moulding along the ceiling ("crown": [{"box": the room inside it, "y": [low, high], "deep": how far it stands out}]): the same wood all the way round, lit by which way each of its faces looks"""
    lo, hi = np.array(b['box'][:3], float), np.array(b['box'][3:], float); y0, y1 = b['y']; cc, q, n = [], [], []
    for s in range(0, len(cell), 1 << 21):
        c = cell[s:s + (1 << 21)]; Q, t = place(c); e = np.minimum.reduce([Q[:, 0] - lo[0], hi[0] - Q[:, 0], Q[:, 2] - lo[2], hi[2] - Q[:, 2]]); k = (Q[:, 1] > y0) & (Q[:, 1] < y1) & (e > .002) & (e < b['deep']) & (Q > lo - .01).all(1) & (Q < hi + .2).all(1); cc.append(c[k]); q.append(Q[k]); n.append(nn[t[k]])
    cc, q, n = map(np.concatenate, (cc, q, n)); C = flat[cc].astype('f'); lum = C @ [.3, .59, .11]; warm = (C[:, 2] < C[:, 0] * 1.05) & (lum > np.quantile(lum, .5)); base = np.median(C[warm], 0) if warm.any() else np.array([150, 140, 125.])
    room = (lo + hi) / 2; to = room - q; to[:, 1] = 0; to /= np.linalg.norm(to, axis=1)[:, None]; out = np.abs((n * to).sum(1)); down = np.abs(n[:, 1]); f = .66 + .30 * out + .10 * down * (q[:, 1] < y0 + .03)
    x = q[:, 1]; line = lambda y, w, m: 1 - m * np.exp(-((x - y) / w) ** 2); f = f * line(y0 + .002, .004, .30) * line(2.7315, .0035, .20) * line(2.7505, .003, .22)
    along = np.where(np.abs(to[:, 0]) > .7, q[:, 2], q[:, 0]); f = f * (1 + tooth(along, q[:, 1] * 1.7, .022, 11)); flat[cc] = np.clip(base[None] * f[:, None] + np.random.default_rng(4).random((len(cc), 1)), 0, 255); say('%d spots of moulding, %s' % (len(cc), base.round().tolist()))


def plain(flat, b, place, cell, nn):
    """a table top that is only itself: paintings leave the ghosts of what stood on it, and seams where two of them meet. Its light and colour stay, its small marks go down to a hint (Andy: "lots of areas missing texture or detail"; the grain up close is painted_set.gdshader's)"""
    lo, hi = np.array(b['box'][:3]), np.array(b['box'][3:]); S = b.get('spot', .008); wide = b.get('soft', .05); cc = []; at = []
    for s in range(0, len(cell), 1 << 21):
        c = cell[s:s + (1 << 21)]; Q, t = place(c); k = ((Q > lo) & (Q < hi)).all(1) & (nn[t, 1] * b.get('side', 1) > .8); cc.append(c[k]); at.append(Q[k][:, [0, 2]])
    cc, at = np.concatenate(cc), np.concatenate(at)
    if not len(cc): return
    g = ((at - lo[[0, 2]]) / S); w, h = (np.ceil((hi - lo)[[0, 2]] / S).astype(int) + 1); i = g.astype(int); i = i[:, 1] * w + i[:, 0]; n = np.bincount(i, minlength=w * h).astype('f'); pic = np.stack([np.bincount(i, flat[cc, k], minlength=w * h) for k in range(3)], 1).astype('f') / np.maximum(n, 1)[:, None]; pic, on = pic.reshape(h, w, 3), (n > 0).astype('f').reshape(h, w)
    blur = lambda q, r: cv2.GaussianBlur(q, (0, 0), r / S)
    low = blur(pic * on[..., None], wide) / (blur(on, wide)[..., None] + 1e-4); see = lambda q: cv2.remap(q, g[:, 0].astype('f').reshape(-1, 1)[:len(g) // 4096 * 4096].reshape(-1, 4096) - .5, g[:, 1].astype('f').reshape(-1, 1)[:len(g) // 4096 * 4096].reshape(-1, 4096) - .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(-1, 3)
    m = len(g) // 4096 * 4096; L = np.concatenate([see(low), low[g[m:, 1].astype(int), g[m:, 0].astype(int)]]); e = np.minimum.reduce([at[:, 0] - lo[0], hi[0] - at[:, 0], at[:, 1] - lo[2], hi[2] - at[:, 1]]); k = np.clip(e / .03, 0, 1)[:, None] * (1 - b.get('keep', .25)); old = flat[cc].astype('f'); flat[cc] = np.clip(old + (L - old) * k + .5, 0, 255); say('%d spots of a plain top' % len(cc))


def ground(img, a, P, own, place, cell, nn, home, W, H):
    """a little shadow where a thing meets what it stands on, so that nothing looks as if it floated (Andy, of draft 3: "objects hovering")"""
    from scipy.spatial import cKDTree
    m = P.mean(1); d = np.where((nn[:, 1] < -.6) & (m[:, 1] < 2.4) & (np.linalg.norm(m - home, axis=1) < 16))[0]; e1, e2 = P[d, 1] - P[d, 0], P[d, 2] - P[d, 0]; ar = np.linalg.norm(np.cross(e1, e2), axis=1) / 2; n = np.clip(np.ceil(ar / .0009), 1, 1500).astype(int); i = np.repeat(np.arange(len(d)), n); rng = np.random.default_rng(3); u, v = rng.random((2, len(i))); sw = u + v > 1; u[sw], v[sw] = 1 - u[sw], 1 - v[sw]
    tree = cKDTree(P[d][i, 0] + e1[i] * u[:, None] + e2[i] * v[:, None]); t = own[cell]; k = (nn[t, 1] > .6) & (m[t, 1] < 2.0) & (np.linalg.norm(m[t] - home, axis=1) < 16); cc = cell[k]; flat = img.reshape(-1, 3)
    from multiprocessing.pool import ThreadPool
    def job(s): c = cc[s:s + (1 << 19)]; Q, _ = place(c); far, _ = tree.query(Q + [0, .012, 0], k=1, distance_upper_bound=.16); return c, 1 - a.ground * np.exp(-np.minimum(far, .16) / .045) * np.clip((.16 - np.minimum(far, .16)) / .05, 0, 1)
    with ThreadPool(a.jobs) as pool:
        for c, w in pool.imap_unordered(job, range(0, len(cc), 1 << 19)): flat[c] = flat[c] * w[:, None]


FINEST = .0003      # metres: the coarsest step a corner may be rounded to


def save(a, P, at, img, W, H, part, swing, obj=None, names=(), feels=None):
    root = np.sqrt(img.astype('f') / 255) * 255; mips = []; m = root; 
    while True:
        h, w = m.shape[:2]; p = np.pad(m, ((0, -h % 4), (0, -w % 4), (0, 0)), 'edge'); mips.append(bc1(p))
        if w == 1 and h == 1: break
        m = cv2.resize(m, (max(1, w // 2), max(1, h // 2)), interpolation=cv2.INTER_AREA)
    lo = P.min((0, 1)); span = P.max((0, 1)) - lo; q = np.round((P.reshape(-1, 3) - lo) / span * 65535).clip(0, 65535).astype('<u2'); w5 = np.round(at.reshape(-1, 2) / [W, H] * 65535).clip(0, 65535).astype('<u2')
    # sixty-five thousand steps over a room are a hair each; over a room with its street and its sky round it (Antonio's office, 630 m) they are a centimetre, and every sheet of paper, pane and
    # coat of plaster sank into what it lay on: shards, and a flicker wherever the camera moved (Andy, 2027-01-01: "Ember and Ash is full of flickering textures"). So: whole numbers only where they are fine enough
    exact = bool(span.max() / 65535 > FINEST); key = np.concatenate([P.reshape(-1, 3).astype('<f4').view('u1').reshape(-1, 12), w5.view('u1').reshape(-1, 4)], 1) if exact else np.concatenate([q, w5], 1).view('u1').reshape(-1, 10); key = np.ascontiguousarray(key)
    _, first, idx = np.unique(key.view('V%d' % key.shape[1]).ravel(), return_index=True, return_inverse=True); v = q[first]; corners = P.reshape(-1, 3)[first].astype('<f4').tobytes() + (w5[first] / 65535).astype('<f4').tobytes() if exact else key[first].tobytes(); tri = idx.reshape(-1, 3).astype('<u4')
    # neighbours together, so that it packs small; what hangs loose at the end, each on its own
    ok = (tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2]); tri, part = tri[ok], part[ok]; who = None if obj is None else np.asarray(obj)[ok]
    o = np.lexsort((v[tri[:, 0], 1] >> 11, v[tri[:, 0], 2] >> 10, v[tri[:, 0], 0] >> 10, part)); tri, part = tri[o], part[o]; who = None if who is None else who[o]; loose = [dict(name=g['name'], top=g['top'], start=int((part < i).sum()), tris=int((part == i).sum())) for i, g in enumerate(swing)]; body = corners + tri.tobytes() + b''.join(mips); head = dict(points=len(v), tris=len(tri), low=lo.tolist(), span=span.tolist(), wide=int(W), tall=int(H), mips=len(mips), raw=len(body)); head.update(dict(exact=True) if exact else {}); head.update(dict(loose=loose, still=int((part < 0).sum())) if loose else {})
    if a.hold and who is not None: np.savez_compressed(os.path.join(os.path.dirname(a.hold), 'who.npz'), who=who, names=np.array(names))
    if feels and who is not None: import touch; head, body = touch.onto(head, body, who, names, feels)      # what each thing is like close up, and how it shines
    j = json.dumps(head).encode()
    open(a.out, 'wb').write(b'MMP1' + struct.pack('<I', len(j)) + j + gzip.compress(body, 6))


if __name__ == '__main__':
    main()
