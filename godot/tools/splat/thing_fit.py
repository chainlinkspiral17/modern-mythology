#!/usr/bin/env python3
"""thing_fit.py — each thing of a room lined up with each painting on its own (draft 1, 2026-12-26).

Andy: "I don't like the cut out on planes look at all." / "I like how ch 0/1 look." The paint belongs on the real set. What stood in the
way was the lining up: a painter shifts a poster ten pixels one way and the lamp beside it eight the other, and one soft bend for the whole
picture put both back at the price of wavy frames and roofs. A thing does not bend. So every thing of the set (the poster, the desk, the
door) gets one flat move of its own in every painting, straight lines stay straight, and paint_set.py (--things) takes its paint from there.

  python3 thing_fit.py --set DIR/shape --views DIR --painted ORIGINALS --fixes fixes/PLACE.json --out DIR/things.npz [--look DIR2]

Out: "names" (things), "H" (views, things, 3, 3): from a pixel of the set's picture to the painting's pixel; "score" how well it sits
(0..1, below 0: not measured, it goes with what it stands by); "own" (views, h/2, w/2) which thing the PAINTING shows at each spot.
"""
import argparse, ctypes, json, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from angle_tool import View, lines, soft
import set_fix, lay_paint
F = lambda a: a.ctypes.data_as(ctypes.c_void_p)
W, H = 1024, 576                                             # what it is measured at: half the painting


def load(a, fix):
    J = json.load(open(a.set + '.json')); P = np.fromfile(a.set + '.bin', '<f4').reshape(-1, 3, 3).astype(np.float64); obj = np.repeat(np.arange(len(J)), [j['tris'] for j in J])
    solid = np.array([j['kind'] == 'solid' for j in J]); gone = np.array([any(w in set_fix.name_of(j) for w in fix.get('drop', [])) for j in J]); k = solid[obj] & ~gone[obj]; k[k] = set_fix.once(J, P[k], obj[k])
    for b in fix.get('drop_box', []): k &= ~((P > b[:3]) & (P < b[3:])).all((1, 2))
    return J, P[k], obj[k]


def things(J, fix):
    """which parts move together: a drawer with its dresser. "together": [[name, part of a name, …]] in the fixes; else every name by itself"""
    n = [set_fix.name_of(j) for j in J]; out = list(n)
    for g in fix.get('together', []):
        for i, x in enumerate(n):
            if any(w in x for w in g[1:]): out[i] = g[0]
    names = sorted(set(out)); return names, np.array([names.index(x) for x in out])


def outline(ids, z):
    """the set's own edges: where one thing ends and another begins, and where its sides meet"""
    e = np.zeros(ids.shape, np.float32)
    for ax in (0, 1):
        d = np.diff(ids, axis=ax) != 0; s = np.abs(np.diff(z, axis=ax)) > .03 + .02 * np.minimum(*( (z[1:], z[:-1]) if ax == 0 else (z[:, 1:], z[:, :-1]) ))
        d = (d | s).astype(np.float32); e[(slice(0, -1), slice(None)) if ax == 0 else (slice(None), slice(0, -1))] += d
    return np.minimum(e, 1)


def score(t, m, b):
    """how alike two pictures of edges are where m says"""
    a = t[m]; b = b[m]; a = a - a.mean(); b = b - b.mean(); return float((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum()) + 1e-6))


def shift(T, m, B, R, H0, near=.12):
    """the best plain shift of the masked piece of T in B, already moved by H0, up to R"""
    b = cv2.warpPerspective(B, H0, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); y, x = np.where(m); x0, x1, y0, y1 = x.min(), x.max() + 1, y.min(), y.max() + 1
    if x1 - x0 < 6 or y1 - y0 < 6: return None
    P = cv2.copyMakeBorder(b, R, R, R, R, cv2.BORDER_REFLECT)[y0:y1 + 2 * R, x0:x1 + 2 * R]; t = T[y0:y1, x0:x1].astype(np.float32); w = m[y0:y1, x0:x1].astype(np.float32)
    q = cv2.matchTemplate(P.astype(np.float32), t, cv2.TM_CCOEFF_NORMED, mask=w); q = np.where(np.isfinite(q), q, -1); g = np.arange(-R, R + 1) / R; q = q - near * (g[:, None] ** 2 + g[None] ** 2); _, best, _, at = cv2.minMaxLoc(q.astype(np.float32)); return at[0] - R, at[1] - R, best, float(best - np.median(q))


def fit_affine(T, m, B, H0):
    """from about right to right: stretched and turned a little as well"""
    b = cv2.warpPerspective(B, H0, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); M = np.eye(2, 3, dtype=np.float32); mask = (m * 255).astype(np.uint8)
    try:
        for s in (3.0, 1.4): _, M = cv2.findTransformECC(soft(T, s), soft(b, s), M, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 60, 1e-5), mask, 1)
    except cv2.error: return None
    return np.vstack([M, [0, 0, 1]])


def sane(A, x, y, far):
    """no thing grows by a tenth or leans by more than a painter's hand"""
    q = np.float64([[x.min(), y.min()], [x.max(), y.min()], [x.max(), y.max()], [x.min(), y.max()]]); r = cv2.perspectiveTransform(q.reshape(-1, 1, 2), A).reshape(-1, 2); return np.abs(r - q).max() < far and abs(np.linalg.det(A[:2, :2]) - 1) < .16 and np.abs(A[0, 1]) < .09 and np.abs(A[1, 0]) < .09


def whole(T, B, ids):
    """the whole picture in one piece first: many small pieces, and what most of them agree on"""
    S, step, R = 64, 32, 40; c, d = [], []; P = cv2.copyMakeBorder(B, R, R, R, R, cv2.BORDER_REFLECT)
    for y in range(0, H - S + 1, step):
        for x in range(0, W - S + 1, step):
            t = T[y:y + S, x:x + S]
            if t.std() < .08: continue
            q = cv2.matchTemplate(P[y:y + S + 2 * R, x:x + S + 2 * R], t, cv2.TM_CCOEFF_NORMED); g = np.arange(-R, R + 1) / R; q = q - .12 * (g[:, None] ** 2 + g[None] ** 2); _, b, _, at = cv2.minMaxLoc(q.astype(np.float32))
            if b > .22: c.append((x + S / 2, y + S / 2)); d.append((x + S / 2 + at[0] - R, y + S / 2 + at[1] - R))
    if len(c) < 14: return np.eye(3)
    cv2.setRNGSeed(7); M, ok = cv2.findHomography(np.float32(c), np.float32(d), cv2.RANSAC, 6, maxIters=6000, confidence=.997); rim = np.float32([[0, 0], [W, 0], [W, H], [0, H]]).reshape(-1, 1, 2)
    good = M is not None and ok.mean() > .18 and np.abs(cv2.perspectiveTransform(rim, M) - rim).max() < .10 * W; return M if good else np.eye(3)


def from_afar(E, B, G0):
    """the same for a painting that is far off: the picture is laid over the set's outlines from many starts, first blurred so that a line need only pass near, then sharper. Whoever fits best wins"""
    best = []; q = 4; w, h = W // q, H // q; small = lambda a, s: cv2.resize(soft(a, s), (w, h), interpolation=cv2.INTER_AREA); norm = lambda a: (a - soft(a, 30)) / (a.std() + 1e-6)
    T, P = norm(small(E, 9)), norm(small(B, 9)); ones = np.ones((h, w), np.float32); c = np.float64([[1, 0, w / 2], [0, 1, h / 2], [0, 0, 1]]); ci = np.linalg.inv(c); K = np.diag([1 / q, 1 / q, 1.])

    def like(M, T, P):
        warp = lambda a: cv2.warpPerspective(a, M, (T.shape[1], T.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); on = warp(np.ones_like(P)); a = T * on; b = warp(P); return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum() + 1e-6)) * min(1, on.mean() / .72)
    for z in (.88, .94, 1, 1.06, 1.13):
        for zx in (.96, 1, 1.04):
            for dx in range(-42, 43, 6):
                for dy in range(-24, 25, 6): M = c @ np.diag([z * zx, z, 1]) @ ci; M[0, 2] += dx; M[1, 2] += dy; best.append((like(M, T, P), M))
    best.sort(key=lambda b: -b[0]); picked = []
    for g, M in best:
        if all(np.abs(M - N).max() > 5 for _, N in picked): picked.append((g, M))
        if len(picked) >= 7: break
    fine = [(norm(soft(E, 4)), norm(soft(B, 4))), (norm(soft(E, 2)), norm(soft(B, 2)))]; rim = np.float32([[0, 0], [W, 0], [W, H], [0, H]]).reshape(-1, 1, 2); out = [(like(G0, *fine[1]) + .01, G0)]
    for g, M in picked:
        M = np.linalg.inv(K) @ M @ K; M = M / M[2, 2]
        try:
            for (t, b), n in zip(fine, (50, 40)): _, M = cv2.findTransformECC(t.astype(np.float32), b.astype(np.float32), M.astype(np.float32), cv2.MOTION_HOMOGRAPHY, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, n, 1e-5), None, 1)
        except cv2.error: continue
        if np.abs(cv2.perspectiveTransform(rim, M.astype(np.float64)) - rim).max() < .26 * W: out.append((like(M, *fine[1]), M.astype(np.float64)))
    out.sort(key=lambda b: -b[0]); return out[0][1], out[0][0], out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--only', default=''); [ap.add_argument('--' + x, required=x in ('set', 'views', 'painted', 'out')) for x in ('set', 'views', 'painted', 'out', 'fixes', 'look')]; a = ap.parse_args()
    fix = json.load(open(a.fixes)) if a.fixes and os.path.exists(a.fixes) else {}; J, P, obj = load(a, fix); names, of = things(J, fix); th = of[obj]; n = len(names); T = np.ascontiguousarray(P.astype(np.float32)); L = lay_paint.lib()
    mid = np.array([P[th == i].mean((0, 1)) if (th == i).any() else [1e9] * 3 for i in range(n)]); box = [(P[th == i].min((0, 1)), P[th == i].max((0, 1))) if (th == i).any() else (np.full(3, 1e9),) * 2 for i in range(n)]
    big = np.array([any(w in x for w in fix.get('shell', ['Wall_', 'Ceil', 'Carpet', 'Floor', 'Subfloor', 'Ground', 'Room_'])) and not any(w in x for w in fix.get('hung', ['Pinboard', 'Snapshot', 'Map', 'Print', 'Shirt', 'Box', 'Garment'])) for x in names])
    V = [v for v in json.load(open(a.views + '/views.json')) if os.path.exists('%s/v%03d.png' % (a.painted, v['k'])) and (not a.only or str(v['k']) in a.only.split(','))]; HH = np.tile(np.eye(3), (len(V), n, 1, 1)); SC = np.full((len(V), n), -1.); OWN = np.zeros((len(V), H, W), np.int16)
    up = np.diag([2., 2., 1.]); up[0, 2] = up[1, 2] = .5; dn = np.linalg.inv(up)
    for i, v in enumerate(V):
        cam = View(a.views, v); c = np.r_[cam.pos, cam.R.ravel(), cam.tx, cam.ty].astype(np.float32); Z, I = np.empty((H, W), np.float32), np.empty((H, W), np.int32); L.see(F(T), len(T), F(c), W, H, F(Z), F(I))
        ids = np.where(I >= 0, th[np.maximum(I, 0)], -1); nr = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-9; side = np.where(I >= 0, np.round(nr[np.maximum(I, 0)] @ [3, 17, 5]).astype(int), -99)
        pic = cv2.resize(cv2.imread('%s/v%03d.png' % (a.painted, v['k'])), (W, H), interpolation=cv2.INTER_AREA); st = cv2.resize(cv2.imread('%s/v%03d.png' % (a.views, v['k'])), (W, H), interpolation=cv2.INTER_AREA)
        e = np.maximum(outline(ids, Z), .45 * outline(side, np.zeros_like(Z))); E = soft(e, 1.3) * 2 + .25 * np.clip(lines(st), 0, 2); B = np.clip(soft(lines(pic), .8), 0, 3).astype(np.float32); E = E.astype(np.float32)
        G, like_, _ = from_afar(E, B, whole(E, B, ids)); HH[i] = up @ G @ dn; area = np.bincount(ids[ids >= 0], minlength=n)
        for go in (0, 1):                                    # twice: what is sure the first time says how the whole picture lies, and from there the rest is looked for close by
            SC[i] = -1
            for t in np.argsort(-area):
                if area[t] < 160 or big[t]: continue
                m = ids == t; y, x = np.where(m); w_, h_ = np.ptp(x), np.ptp(y)
                if min(w_, h_) < 9: continue
                r = int(np.clip(.06 * max(w_, h_), 3, 9)); wide = cv2.dilate(m.astype(np.uint8), np.ones((2 * r + 1, 2 * r + 1), np.uint8)) > 0
                nearer = (ids >= 0) & ~m & (Z < np.median(Z[m]) - .05); wide &= ~cv2.dilate(nearer.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) | m      # what stands before it has edges of its own
                if E[wide].std() < .05: continue
                q = shift(E, wide, B, (26, 16)[go], G)
                if q is None or q[2] < (.24, .16)[go]: SC[i, t] = 0 if q is None else max(q[2], 0); continue
                A = np.eye(3); A[0, 2], A[1, 2] = q[0], q[1]; base = score(E, wide, cv2.warpPerspective(B, G @ A, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)); got = A
                if min(w_, h_) > 22:
                    M = fit_affine(E, wide, B, G @ A)
                    if M is not None and sane(M, x, y, 14 + .05 * max(w_, h_)):
                        s = score(E, wide, cv2.warpPerspective(B, G @ A @ M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE))
                        if s > base + .005: got, base = A @ M, s
                HH[i, t] = up @ G @ got @ dn; SC[i, t] = base
            if go == 0:
                a_, b_ = [], []
                for t in np.where((SC[i] > .3) & ~big)[0]:
                    y, x = np.where(ids == t); q = np.float64([[np.percentile(x, u), np.percentile(y, w)] for u in (5, 95) for w in (5, 95)]); a_.append(q); b_.append(cv2.perspectiveTransform(q.reshape(-1, 1, 2), dn @ HH[i, t] @ up).reshape(-1, 2))
                if len(a_) >= 4:
                    cv2.setRNGSeed(7); a_, b_ = np.concatenate(a_), np.concatenate(b_); M, ok = cv2.findHomography(a_, b_, cv2.RANSAC, 7, maxIters=6000, confidence=.997); rim = np.float32([[0, 0], [W, 0], [W, H], [0, H]]).reshape(-1, 1, 2)
                    if M is not None and ok.mean() > .4 and np.abs(cv2.perspectiveTransform(rim, M) - rim).max() < .12 * W: G = M; HH[i] = up @ G @ dn
        for t, q in fix.get('by_hand', {}).get(str(v['k']), {}).items():      # "by_hand": {angle: {thing: [[x, y of the set's picture, x, y of the painting, in 2048ths], …]}}: read off by eye
            q = np.float64(q); t = names.index(t)
            HH[i, t] = np.vstack([cv2.estimateAffine2D(q[:, :2], q[:, 2:])[0], [0, 0, 1]]) if len(q) == 3 else cv2.findHomography(q[:, :2], q[:, 2:])[0] if len(q) > 3 else HH[i, t] @ np.float64([[1, 0, 0], [0, 1, 0], [0, 0, 1]]) if not len(q) else np.float64([[1, 0, (q[:, 2] - q[:, 0]).mean()], [0, 1, (q[:, 3] - q[:, 1]).mean()], [0, 0, 1]]); SC[i, t] = 1
        # what could not be measured goes with the nearest thing that could, if it touches it; else with the whole picture
        sure = np.where((SC[i] > .22) & ~big)[0]
        for t in np.where((area > 0) & (SC[i] <= .22) & ~big)[0]:
            if not len(sure): break
            gap = np.array([np.linalg.norm(np.maximum(0, np.maximum(box[s][0] - box[t][1], box[t][0] - box[s][1]))) for s in sure]) + .15 * np.linalg.norm(mid[sure] - mid[t], axis=1); s = sure[gap.argmin()]
            if gap.min() < .25: HH[i, t] = HH[i, s]; SC[i, t] = -.5 * SC[i, s]
        own = np.full((H, W), -1, np.int16); far = [np.median(Z[ids == t]) if area[t] else 1e9 for t in range(n)]      # the painting's own outlines: far things first, near ones over them
        for t in sorted(np.where(area > 0)[0], key=lambda t: -far[t] - 100 * big[t]):
            q = cv2.warpPerspective(((ids == t) * 255).astype(np.uint8), dn @ HH[i, t] @ up, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); own[q > 127] = t
        for t in np.where((SC[i] <= .22) & (area > 0) & ~big)[0]:      # where a thing is that could not be measured nobody knows for sure: what lies behind it takes no paint from near there
            for M_ in (HH[i, t], up @ G @ dn):
                q = cv2.warpPerspective(((ids == t) * 255).astype(np.uint8), dn @ M_ @ up, (W, H)) > 127; q = cv2.dilate(q.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))) > 0; own[q & big[np.maximum(own, 0)] & (own >= 0)] = -2
        OWN[i] = own; ok = SC[i] > .22; print('view %2d: %d things measured of %d, median %.2f; the whole %.2f alike, moved %.0f px' % (v['k'], ok.sum(), (area > 160).sum(), np.median(SC[i][ok]) if ok.any() else 0, like_, np.linalg.norm(cv2.perspectiveTransform(np.float64([[[1024, 576]]]), HH[i][0] if big[0] else up @ G @ dn) - [1024, 576])), flush=True)
        if a.look:
            os.makedirs(a.look, exist_ok=True); full = cv2.resize(pic, (W, H)); ed = np.zeros((H, W), np.uint8)
            for t in np.where(area > 160)[0]:
                q = cv2.warpPerspective(((ids == t) * 255).astype(np.uint8), dn @ HH[i, t] @ up, (W, H)); cs, _ = cv2.findContours((q > 127).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE); cv2.drawContours(full, cs, -1, (0, 255, 255) if SC[i, t] > .22 else (255, 0, 255) if SC[i, t] < 0 else (0, 0, 255), 1)
            cv2.imwrite('%s/f%03d.jpg' % (a.look, v['k']), full)
    np.savez_compressed(a.out, names=np.array(names), ks=np.array([v['k'] for v in V]), H=HH, score=SC, own=OWN, big=big)


if __name__ == '__main__': main()
