#!/usr/bin/env python3
"""pierce.py — does anybody pass through anything? (draft 1, 2026-12-24)

Andy, of draft 3: "He clips through the counter", "FT isn't embedded in the
counter", fingertips through the phone. continuity.py only knows where a hand
is, not what it goes through. This takes the poses the chapters really play
(StageFilm --stills D --dry 1 --poses F), puts the whole skin on them, and
measures how deep it goes into the furniture, into the things people hold and
lay down, and into other people; how deep things go into furniture and into one
another; and which things hang in the air.

  pierce.py POSES.jsonl… --set SHAPE --fixes FIXES.json --cast SETFILE.json [--least 1.2] [--all]
Lines read: how deep (cm), node, shot, who and with what part, into what, and "seen" when it is in the picture.
"""
import argparse, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'splat'))
import set_fix
from scipy.spatial import cKDTree
from joints import Figure
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')


def pieces_of(shape, fix):
    J = json.load(open(shape + '.json')); P = np.fromfile(shape + '.bin', '<f4').reshape(-1, 3, 3).astype(float); out = []; k = 0; P = set_fix.moved(P, J, np.repeat(np.arange(len(J)), [j['tris'] for j in J]), fix)
    for j in J:
        q = P[k:k + j['tris']]; k += j['tris']
        if j['kind'] != 'solid' or any(w in j['name'] for w in fix.get('drop', [])) or not len(q): continue
        a, b = q.reshape(-1, 3).min(0), q.reshape(-1, 3).max(0)
        if (b - a).min() < .002 or np.abs(a).max() > 40: continue
        n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); L = np.linalg.norm(n, axis=1); ok = L > 1e-9; n = n[ok] / L[ok, None]; d = (n * q[ok, 0]).sum(1); c = (a + b) / 2; s = np.where(n @ c > d, -1, 1); n *= s[:, None]; d *= s
        _, u = np.unique(np.c_[n, d].round(2), axis=0, return_index=True); n, d = n[u], d[u]; V = np.unique(q.reshape(-1, 3).round(4), axis=0)
        if len(V) > 400: V = V[::len(V) // 400]
        if (V @ n.T - d).max() > .004: continue                                 # hollow or bent: only what is solid counts
        out.append((j['name'].split('/')[-1], a, b, n, d))
    for i, s in enumerate(fix.get('solid', [])):
        a, b = np.array(s[:3]), np.array(s[3:6]); n = np.vstack([-np.eye(3), np.eye(3)]); out.append((s[6] if len(s) > 6 else 'solid %d' % i, a, b, n, np.r_[-a, b]))
    return out


def into(X, piece):
    """how deep each point is inside, 0 outside"""
    _, a, b, n, d = piece; r = np.zeros(len(X)); k = np.flatnonzero(((X > a) & (X < b)).all(1))
    if len(k):
        r[k] = np.maximum(0, (d - X[k] @ n.T).min(1))
        if (b - a)[1] < .09 and (b - a)[[0, 2]].min() > .12: r[k] = np.maximum(r[k], b[1] - X[k, 1])      # a board or a seat: how far below its top
    return r


def box(p):
    c, R, h = np.array(p[:3]), np.array(p[3:12]).reshape(3, 3), np.maximum(np.array(p[12:15]), .0004); s = np.linalg.norm(R, axis=1); return c, R / s[:, None], h * s, p[15]


def into_box(X, B):
    c, R, h, rnd = B; q = (X - c) @ R.T; r = np.zeros(len(X)); k = np.flatnonzero((np.abs(q) < h).all(1))
    if len(k):
        dep = h - np.abs(q[k])
        if rnd: dep = np.c_[h[0] - np.hypot(q[k, 0], q[k, 2]), dep[:, 1]]
        r[k] = np.maximum(0, dep.min(1))
    return r


def corners(B):
    c, R, h, _ = B; g = np.array([[x, y, z] for x in (-1, 0, 1) for y in (-1, 1) for z in (-1, 0, 1)]) * h; return c + g @ R


def seen(X, cam, wide=16 / 9):
    e, f = np.array(cam[:3]), np.array(cam[3:6]); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f); d = X - e; z = d @ f; t = np.tan(np.radians(cam[6]) / 2); return bool(((z > .05) & (np.abs(d @ u) < z * t) & (np.abs(d @ r) < z * t * wide)).any())


WHAT = dict(hand='hand', fing='hand', thum='hand', twis='forearm', fore='forearm', elba='elbow', elbb='elbow', elbc='elbow', arm='arm', arma='arm', armb='arm', delt='shoulder', clav='shoulder', thig='thigh', groi='hips', hips='hips', knea='knee', kneb='knee', knec='knee', shin='shin', foot='foot', spin='waist', ches='chest', neck='neck', head='head')
def part_of(n): return WHAT.get(n.split('_')[0][:4], n.split('_')[0]) + dict(l=' left', r=' right').get(n[-1] if n[-2:-1] == '_' else '', '')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('poses', nargs='+'); ap.add_argument('--set', required=True); ap.add_argument('--fixes'); ap.add_argument('--cast', required=True); ap.add_argument('--least', type=float, default=1.2); ap.add_argument('--all', action='store_true'); ap.add_argument('--every', type=int, default=2); a = ap.parse_args()
    fix = json.load(open(a.fixes)) if a.fixes and os.path.exists(a.fixes) else {}; parts = pieces_of(a.set, fix); lo = np.array([p[1] for p in parts]); hi = np.array([p[2] for p in parts]); cast = json.load(open(a.cast))['cast']; F = {}; total = 0
    floors = json.load(open(a.cast)).get('floors', [])
    for who, c in cast.items():
        f = Figure(os.path.join(H, 'assets/3d/characters/heroes', c['model'] + '.glb')); main_ = [f.names[i] for i in f.J[np.arange(len(f.P)), f.W.argmax(1)]]; hand = np.array([m.split('_')[0] in ('hand', 'fing1', 'fing2', 'thumb', 'twist') for m in main_]); rest = np.flatnonzero(~hand); k = np.r_[np.flatnonzero(hand), rest[::max(1, len(rest) // 3500)]]; F[who] = (f, k, np.array(main_)[k])
    for path in a.poses:
        rows = [json.loads(l) for l in open(path) if l.endswith('}\n')][::a.every]; bad = {}
        def tell(r, what, into_, d, X):
            key = (r['node'], what, into_); o = bad.setdefault(key, [0, 0, r['shot'], r['t'], False]); o[1] += 1; o[4] |= seen(X, r['cam'])
            if d > o[0]: o[0] = d; o[3] = r['t']
        for r in rows:
            if r.get('wing'): continue
            body = {}
            for who, row in r['who'].items():
                f, k, part = F[who]; X = f.pose(row, k); M = np.array(row['_at']); X = X @ M[:9].reshape(3, 3) + M[9:]; body[who] = X; A, B = X.min(0), X.max(0)
                for i in np.flatnonzero(((lo < B) & (hi > A)).all(1)):
                    d = into(X, parts[i])
                    if d.max() > a.least / 100: j = d.argmax(); tell(r, '%s %s' % (who, part_of(part[j])), parts[i][0], d.max(), X[[j]])
            things = {id: [box(p) for p in ps] for id, ps in r['props'].items()}
            for id, bs in things.items():
                for who, X in body.items():
                    d = np.max([into_box(X, b) for b in bs], 0) if bs else np.zeros(1)
                    if d.max() > .0025: j = d.argmax(); tell(r, '%s %s' % (who, part_of(F[who][2][j])), id, d.max(), X[[j]])
                C = np.concatenate([corners(b) for b in bs]) if bs else np.zeros((0, 3))
                if not len(C): continue
                A, B = C.min(0), C.max(0)
                for i in np.flatnonzero(((lo < B) & (hi > A)).all(1)):
                    d = into(C, parts[i])
                    if d.max() > .006: tell(r, id, parts[i][0], d.max(), C[[d.argmax()]])
                for o, os_ in things.items():
                    if o == id or not os_: continue
                    d = np.max([into_box(C, b) for b in os_], 0)
                    if d.max() > .004: tell(r, id, o, d.max(), C[[d.argmax()]])
                near = min([np.linalg.norm(X - (A + B) / 2, axis=1).min() for X in body.values()] or [9])
                if near > .12:                                                  # nobody has it: something must be under it
                    under = [p[2][1] for p in parts if p[1][0] - .02 < C[:, 0].mean() < p[2][0] + .02 and p[1][2] - .02 < C[:, 2].mean() < p[2][2] + .02 and p[2][1] < A[1] + .03] + [b[0][1] + b[2][1] for o, s in things.items() if o != id for b in s if abs(b[0][0] - C[:, 0].mean()) < .1 and abs(b[0][2] - C[:, 2].mean()) < .1 and b[0][1] < A[1]]
                    gap = A[1] - max(under) if under else 9
                    if gap > .012: tell(r, id, 'nothing: it hangs in the air', gap, C[[0]])
            names = list(body)
            for x in range(len(names)):
                for y in range(len(names)):
                    if x == y: continue
                    X, Y = body[names[x]], body[names[y]]; h = np.flatnonzero(np.char.startswith(F[names[x]][2].astype(str), ('hand')) | np.char.startswith(F[names[x]][2].astype(str), 'fing')); 
                    if not len(h) or np.linalg.norm(X[h].mean(0) - Y.mean(0)) > 1.6: continue
                    D, at = cKDTree(Y).query(X[h]); m = D.min()
                    if m < .02: bad.setdefault((r['node'], '%s touches %s (%s)' % (names[x], names[y], F[names[y]][2][at[D.argmin()]]), ''), [0, 0, r['shot'], r['t'], True])[1] += 1
        L = sorted(((v, k) for k, v in bad.items()), key=lambda q: -q[0][0]); show = [q for q in L if a.all or q[0][4]]; total += len(show); print('%s: %d in the picture, %d out of it' % (os.path.basename(path), sum(q[0][4] for q in L), sum(not q[0][4] for q in L)))
        for (d, n, shot, t, s), (node, what, i) in show: print('  %5.1f cm  node %-4s %-8s %4.1f s  %-26s in %s%s' % (100 * d, node, shot or '-', t, what, i, '' if s else '   (unseen)') if i else '            node %-4s %-8s %4.1f s  %s, %d looks' % (node, shot or '-', t, what, n))
    return total


if __name__ == '__main__': main()
