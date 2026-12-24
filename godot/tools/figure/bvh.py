"""bvh.py — reads a BVH take into turns and places in space (numpy only)."""
import numpy as np


def _rot(axis, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); o, z = np.ones_like(a), np.zeros_like(a)
    m = {'X': [[o, z, z], [z, c, -s], [z, s, c]], 'Y': [[c, z, s], [z, o, z], [-s, z, c]], 'Z': [[c, -s, z], [s, c, z], [z, z, o]]}[axis]
    return np.moveaxis(np.array(m), -1, 0)


def load(path, step=1):
    """names, parent, offsets, dt, R[frame,joint,3,3] (in space), P[frame,joint,3]"""
    head, body = open(path).read().split('MOTION'); names, par, off, chan, stack = [], [], [], [], []; end = False
    for ln in head.splitlines():
        w = ln.split()
        if not w: continue
        if w[0] in ('ROOT', 'JOINT'): names.append(w[1]); par.append(stack[-1] if stack else -1); stack.append(len(names) - 1)
        elif w[0] == 'End': names.append(names[stack[-1]] + '_end'); par.append(stack[-1]); stack.append(len(names) - 1); chan.append([]); end = True
        elif w[0] == 'OFFSET': off.append([float(v) for v in w[1:4]])
        elif w[0] == 'CHANNELS': chan.append(w[2:])
        elif w[0] == '}': stack.pop()
    ln = body.strip().splitlines(); dt = float(ln[1].split()[-1]); keep = [0] + list(range(1, len(ln) - 2, step)); D = np.array([np.fromstring(ln[2 + i], sep=' ') for i in keep]); n = len(D)
    off = np.array(off); R = np.zeros((n, len(names), 3, 3)); P = np.zeros((n, len(names), 3)); c = 0
    for j, ch in enumerate(chan):
        r = np.tile(np.eye(3), (n, 1, 1)); t = np.tile(off[j], (n, 1))
        for k in ch:
            if k.endswith('position'): t[:, 'XYZ'.index(k[0])] = D[:, c] + off[j]['XYZ'.index(k[0])]
            else: r = r @ _rot(k[0], D[:, c])
            c += 1
        p = par[j]
        if p < 0: R[:, j], P[:, j] = r, t
        else: R[:, j] = R[:, p] @ r; P[:, j] = P[:, p] + np.einsum('nij,nj->ni', R[:, p], t)
    return names, par, off, dt * step, R, P
