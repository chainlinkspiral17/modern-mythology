#!/usr/bin/env python3
"""rims.py — where a painted thing really ends (draft 1, 2026-12-27).

thing_fit.py lays the set's outline of a thing over the painted one. They never
agree to the last hand: where the set's is wider, the thing would wear a rim of
the wall or the floor behind it (pale edges round a bag, tiled chair feet). This
looks at the colours on both sides of every outline and gives back what is
plainly the ground's; paint_set.py then draws the thing's own paint out to there.

  python3 tools/splat/rims.py --things DIR/things.npz --painted DIR/orig [--look DIR/rims]
Writes into things.npz ("own"; the first outlines stay in it as "own0", so it can be run again).
"""
import argparse, os
import numpy as np, cv2


def cut(pic, m, p=22, w=13):
    """the thing itself, cut out by its colours, looked for from the set's outline inwards and outwards; None where the colours don't tell"""
    ys, xs = np.where(m); H, W = m.shape; y0, y1, x0, x1 = max(ys.min() - p, 0), min(ys.max() + p + 1, H), max(xs.min() - p, 0), min(xs.max() + p + 1, W); q, n = pic[y0:y1, x0:x1], m[y0:y1, x0:x1].astype(np.uint8)
    d = cv2.distanceTransform(cv2.copyMakeBorder(n, 1, 1, 1, 1, cv2.BORDER_REPLICATE), cv2.DIST_L2, 3)[1:-1, 1:-1]; o = cv2.distanceTransform(1 - n, cv2.DIST_L2, 3); deep = min(w, max(2.5, np.percentile(d[n > 0], 60)))
    g = np.where(n > 0, np.where(d > deep, cv2.GC_FGD, cv2.GC_PR_FGD), np.where(o > w, cv2.GC_BGD, cv2.GC_PR_BGD)).astype(np.uint8)
    if n.sum() < 200 or (g == cv2.GC_FGD).sum() < 25 or (g == cv2.GC_BGD).sum() < 25: return None
    try: cv2.grabCut(q, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
    except cv2.error: return None
    f = ((g & 1) > 0).astype(np.uint8); k, l = cv2.connectedComponents(f); f = np.isin(l, np.unique(l[g == cv2.GC_FGD])).astype(np.uint8); r = f.sum() / n.sum()
    return (f, n, x0, y0) if .6 < r < 1.6 else None


def fit(pic, m):
    """how the set's outline has to be moved (2 x 3, in this size) to lie on the painted thing"""
    c = cut(pic, m)
    if c is None: return None
    f, n, x0, y0 = c; iou = lambda a: (np.minimum(a, f).sum() / max(np.maximum(a, f).sum(), 1e-6)); one = iou(n.astype('f')); best = (one, None); F, N = f.astype('f'), n.astype('f'); h, w = f.shape
    for kind, steps in ((cv2.MOTION_TRANSLATION, 60), (cv2.MOTION_AFFINE, 60)):
        A = np.eye(2, 3, dtype='f') if best[1] is None else best[1].copy()
        for s in (5, 2):
            try: _, A = cv2.findTransformECC(cv2.GaussianBlur(F, (0, 0), s), cv2.GaussianBlur(N, (0, 0), s), A, kind, (3, steps, 1e-4), None, 1)      # N seen through A lies on F
            except cv2.error: break
        L = A[:, :2]; at = L @ [w / 2, h / 2] + A[:, 2] - [w / 2, h / 2]
        if abs(np.linalg.det(L) - 1) > .35 or np.abs(L - np.eye(2)).max() > .25 or np.abs(at).max() > 24: continue
        got = iou(cv2.warpAffine(N, A, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP))
        if got > best[0] + (.004 if kind == cv2.MOTION_TRANSLATION else .015): best = (got, A)
    if best[1] is None or best[0] < one + .02 or best[0] < .72: return None
    A = np.vstack([best[1], [0, 0, 1]]); T = np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1.]]); return (T @ np.linalg.inv(A) @ np.linalg.inv(T))[:2], one, best[0]


def trim(pic, m, bare, reach=13, most=7):
    """m: the outline, at half size; bare: wall and floor. What of it, near its edge, is painted like the wall or floor beside it: a few spots deep, never where it meets another thing"""
    ys, xs = np.where(m); p = 14; y0, y1, x0, x1 = max(ys.min() - p, 0), ys.max() + p + 1, max(xs.min() - p, 0), xs.max() + p + 1; q, n, r_ = pic[y0:y1, x0:x1], m[y0:y1, x0:x1].astype(np.uint8), bare[y0:y1, x0:x1].astype(np.uint8)
    d = cv2.distanceTransform(cv2.copyMakeBorder(n, 1, 1, 1, 1, cv2.BORDER_REPLICATE), cv2.DIST_L2, 3)[1:-1, 1:-1]; near = cv2.distanceTransform(1 - r_, cv2.DIST_L2, 3); deep = min(reach, max(2.5, np.percentile(d[n > 0], 70))); out = np.zeros_like(m)
    if n.sum() < 160: return out
    g = np.where(n > 0, np.where(d > deep, cv2.GC_FGD, cv2.GC_PR_FGD), cv2.GC_BGD).astype(np.uint8)
    if (g == cv2.GC_FGD).sum() < 25 or (g == cv2.GC_BGD).sum() < 25: return out
    try: cv2.grabCut(q, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 3, cv2.GC_INIT_WITH_MASK)
    except cv2.error: return out
    bad = ((g == cv2.GC_PR_BGD) & (n > 0)).astype(np.uint8); bad = cv2.morphologyEx(bad, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); k, l = cv2.connectedComponents(bad); rim = np.unique(l[(d < 2) & (bad > 0)]); bad = np.isin(l, rim[rim > 0]) & (d <= most) & (near <= most + 1); left = cv2.medianBlur(((n > 0) & ~bad).astype(np.uint8) * 255, 7) > 0; bad = (n > 0) & ~left & (near <= most + 2)      # only what hangs together with the edge, and no ragged line
    if bad.sum() > .4 * n.sum(): return out                     # the two are of one colour: nothing to be learnt here
    out[y0:y1, x0:x1] = bad; return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--things', required=True); ap.add_argument('--painted', required=True); ap.add_argument('--look', default=''); ap.add_argument('--but', default='Window,Outside,Plant,Fan,Lamps,Rug,Crown', help='these keep their outlines'); a = ap.parse_args()
    z = dict(np.load(a.things)); own = z.get('own0', z['own']).copy(); z['own0'] = own.copy(); z['H0'] = z.get('H0', z['H']).copy(); z['H'] = z['H0'].copy(); names = [str(n) for n in z['names']]; big = z['big'].astype(bool); but = [b for b in a.but.split(',') if b]; from multiprocessing.pool import ThreadPool
    if a.look: os.makedirs(a.look, exist_ok=True)

    def one(i):
        k = int(z['ks'][i]); pic = cv2.imread('%s/v%03d.png' % (a.painted, k)); o = own[i]; h, w = o.shape; pic = cv2.resize(pic, (w, h), interpolation=cv2.INTER_AREA); new = o.copy(); said = []
        ts = [int(t) for t in np.unique(o[o >= 0]) if not big[t] and not any(b in names[t] for b in but)]; moves = {t: fit(pic, o == t) for t in ts}; moves = {t: v for t, v in moves.items() if v}
        for t in sorted(moves, key=lambda t: -(own[i] == t).sum()):
            A, was, now = moves[t]; m = (own[i] == t).astype('f'); new[new == t] = -2; to = cv2.warpAffine(m, A.astype('f'), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) > .5; free = (new < 0) | (big[np.maximum(new, 0)]); new[to & free] = t
            B = np.array([[2, 0, .5], [0, 2, .5], [0, 0, 1.]]) @ np.vstack([A, [0, 0, 1]]) @ np.array([[.5, 0, -.25], [0, .5, -.25], [0, 0, 1.]]); z['H'][i, t] = B @ z['H'][i, t]; said.append('%s %.2f>%.2f' % (names[t], was, now))
        o = new.copy(); said = ['%d moved:' % len(moves)] + said + ['| trimmed:']
        for t in np.unique(o[o >= 0]):
            if big[t] or any(b in names[t] for b in but): continue
            b = trim(pic, o == t, (o < 0) | big[np.maximum(o, 0)])
            if b.any(): new[b] = -2; said.append('%s %.0f%%' % (names[t], 100 * b.sum() / (o == t).sum()))
        if a.look: v = np.clip(pic * 1.4, 0, 255).astype(np.uint8); v[(new == -2) & (o >= 0)] = (255, 0, 255); cv2.imwrite('%s/r%03d.jpg' % (a.look, k), v)
        return i, k, new, said
    cv2.setNumThreads(1)
    with ThreadPool(3) as p:
        for i, k, new, said in p.imap_unordered(one, range(len(own))): own[i] = new; print('view %2d: %s' % (k, ', '.join(said)[:220]), flush=True)
    z['own'] = own; np.savez_compressed(a.things, **z)


if __name__ == '__main__': main()
