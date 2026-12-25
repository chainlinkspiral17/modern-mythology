#!/usr/bin/env python3
"""tops.py — how high the tables are, so no hand goes through one (draft 1, 2026-12-24).
John's hands sank into the counter in the napkin close-up. This lays a grid over a set and keeps the highest thing
between knee and chest in each cell; BodyPlay lifts wrist and fingertips over it.

  tops.py SHAPE(.bin/.json from PlaceCapture --mesh) OUT.tops.bin [--fixes FILE]
OUT: f32 x0, z0, cell; i32 w, h; then w*h bytes, 0 = nothing there, else height = 0.5 + byte * 0.004 m.
"""
import argparse, json, os, struct
import sys
import numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'splat'))
import set_fix


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('shape'); ap.add_argument('out'); ap.add_argument('--fixes'); a = ap.parse_args(); C = .025
    J = json.load(open(a.shape + '.json')); P = np.fromfile(a.shape + '.bin', '<f4').reshape(-1, 3, 3); fix = json.load(open(a.fixes)) if a.fixes and os.path.exists(a.fixes) else {}
    use = np.repeat([j['kind'] == 'solid' and not any(w in j['name'] for w in fix.get('drop', [])) for j in J], [j['tris'] for j in J])
    P = set_fix.moved(P, J, np.repeat(np.arange(len(J)), [j['tris'] for j in J]), fix); extra = set_fix.boxes(fix.get('support', [])).astype('f'); P = np.concatenate([P, extra]); use = np.r_[use, np.ones(len(extra), bool)]
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); y = P[..., 1]; use &= (np.abs(n[:, 1]) > .75) & (y.min(1) > .52) & (y.max(1) < 1.36) & (np.abs(P[..., [0, 2]]).max((1, 2)) < 40)
    P = P[use]; o = P[..., [0, 2]].reshape(-1, 2).min(0) - .1; w, h = np.ceil((P[..., [0, 2]].reshape(-1, 2).max(0) + .1 - o) / C).astype(int); G = np.zeros((h, w), np.uint8)
    for t in P[np.argsort(P[..., 1].max(1))]:                   # the low ones first: the highest stays
        q = np.round((t[:, [0, 2]] - o) / C * 16).astype(np.int32); cv2.fillConvexPoly(G, q, int(np.clip(round((t[:, 1].max() - .5) / .004), 1, 255)), lineType=cv2.LINE_8, shift=4)
    open(a.out, 'wb').write(struct.pack('<3f2i', o[0], o[1], C, w, h) + G.tobytes()); print(a.out, w, h, '%.0f%% covered' % (100 * (G > 0).mean()))


if __name__ == '__main__': main()
