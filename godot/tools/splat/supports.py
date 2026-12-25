#!/usr/bin/env python3
"""supports.py — finds what hangs in the air in a set and puts something under it (draft 1, 2026-12-24).

Andy, of draft 3: "Lots of issues with objects hovering, may need support placed under them rather than redoing splats."
A thing is held when it stands on something held, sticks into it, or is a small part on its side. Whatever is left
hangs: low things get a block under them down to what is below, high ones a rod up to what is above. The blocks go into
the fixes file as "support"; paint_set.py paints them.   supports.py SET FIXES.json [--write] [--reach 14]
"""
import argparse, json, os, re, sys
from collections import deque
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import set_fix


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('set'); ap.add_argument('fixes'); ap.add_argument('--write', action='store_true'); ap.add_argument('--reach', type=float, default=14); ap.add_argument('--not', dest='no', default='Kudzu|Mural|Corkboard|Death_Mask|Duct|Smoke|Steam|Awning|Roof|Pilot|WallPhoto|WallClock|Stall_|OutSign|HeatLamp|Pulley|Register_Crown|MagLamp'); a = ap.parse_args()
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    J = json.load(open(a.set + '.json')); P = np.fromfile(a.set + '.bin', '<f4').reshape(-1, 3, 3).astype(float); fix = json.load(open(a.fixes)); obj = np.repeat(np.arange(len(J)), [j['tris'] for j in J])
    ok = np.array([j['kind'] == 'solid' for j in J])[obj]; P, obj = P[ok], obj[ok]; k = set_fix.once(J, P, obj) & ~set_fix.named(J, obj, fix.get('drop', []) + [w for g in fix.get('swing', []) for w in g['of']]); P, obj = P[k], obj[k]
    v = np.unique(P.reshape(-1, 3).round(3), axis=0, return_inverse=True)[1].ravel().reshape(-1, 3); v = v + obj[:, None].astype(np.int64) * (v.max() + 1); v = np.unique(v, return_inverse=True)[1].reshape(-1, 3); n = v.max() + 1
    c = connected_components(coo_matrix((np.ones(2 * len(v)), (np.r_[v[:, 0], v[:, 1]], np.r_[v[:, 1], v[:, 2]])), (n, n)), False)[1][v[:, 0]]; c = np.unique(c, return_inverse=True)[1]; N = c.max() + 1
    A = np.full((N, 3), 1e9); B = -A; np.minimum.at(A, c, P.min(1)); np.maximum.at(B, c, P.max(1)); own = np.zeros(N, int); own[c] = obj; name = [re.sub(r'\d+', '#', set_fix.name_of(J[i])) for i in own]; e = .012; size = B - A
    held = (A[:, 1] < .03) | (size[:, [0, 2]].max(1) > 9) | (size.max(1) > 6); Q = deque(np.flatnonzero(held))
    while Q:
        i = Q.popleft(); t = np.flatnonzero(~held & ((A < B[i] + e) & (B > A[i] - e)).all(1))
        if len(t): deep = (np.minimum(B[t], B[i]) - np.maximum(A[t], A[i])).min(1) > .004; t = t[(A[t, 1] > B[i, 1] - .03) | deep | (size[t].prod(1) < .12 * size[i].prod()) | (np.sort(size[t], 1)[:, 1] < .05)]; held[t] = True; Q.extend(t)
    left = set(np.flatnonzero(~held).tolist()); out = []
    while left:
        s = [left.pop()]; g = []
        while s: i = s.pop(); g.append(i); t = [k for k in left if ((A[k] < B[i] + e) & (B[k] > A[i] - e)).all()]; left.difference_update(t); s += t
        lo, hi = A[g].min(0), B[g].max(0); who = ','.join(sorted({name[k] for k in g})); mid = (lo + hi) / 2
        if np.abs(mid[[0, 2]]).max() > a.reach or re.search(a.no, who) or (hi - lo)[1] < .003: continue
        base = min(g, key=lambda k: (A[k, 1], -size[k].prod())); x0, x1 = A[base], B[base]; m = (x0 + x1) / 2; r = np.setdiff1d(np.arange(N), g); over = r[(A[r, 0] < m[0] + .01) & (B[r, 0] > m[0] - .01) & (A[r, 2] < m[2] + .01) & (B[r, 2] > m[2] - .01)]
        below = over[B[over, 1] <= lo[1] + .02]; y = B[below, 1].max() if len(below) else 0.0; gap = lo[1] - y; w = (x1 - x0)[[0, 2]]
        if gap < .008: continue
        if lo[1] < 2.3 or gap < .1:
            h = np.minimum(w * (.44 if gap < .08 else .30), .30 if gap < .08 else .10); h = np.maximum(h, .006); b = [m[0] - h[0], y - .005, m[2] - h[1], m[0] + h[0], lo[1] + .006, m[2] + h[1]]; kind = 'under'
        else:
            top = max(g, key=lambda k: B[k, 1]); m = (A[top] + B[top]) / 2; above = r[(A[r, 0] < m[0] + .03) & (B[r, 0] > m[0] - .03) & (A[r, 2] < m[2] + .03) & (B[r, 2] > m[2] - .03) & (A[r, 1] >= hi[1] - .02)]; Y = A[above, 1].min() if len(above) else 7.0; gap = Y - hi[1]
            if gap < .008 or gap > 3.5: continue
            b = [m[0] - .008, hi[1] - .02, m[2] - .008, m[0] + .008, Y + .01, m[2] + .008]; kind = 'from above'
        out.append([round(float(x), 3) for x in b]); print('%-11s %-60s at %5.2f %5.2f %5.2f, %3.0f cm' % (kind, who[:60], *mid, gap * 100))
    print(len(out), 'supports for', N, 'parts')
    if a.write: fix['support'] = out; json.dump(fix, open(a.fixes, 'w'), indent=1)


if __name__ == '__main__': main()
