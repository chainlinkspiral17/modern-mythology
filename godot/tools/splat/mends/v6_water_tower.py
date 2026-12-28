"""The painted crowns are leafier than the set's: every tree is made a little larger, so that a whole painted one, with the sky between its leaves, stands on it."""
import numpy as np


def shape(T, W, names):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    T = np.array(T, np.float32)
    for n, name in enumerate(names):
        at = np.where(W == n)[0]
        if name.startswith('Live_Oak'):
            t = T[at]; q = np.unique(np.round(t.reshape(-1, 3) * 200).astype(int), axis=0, return_inverse=True)[1].reshape(-1, 3); k = q.max() + 1
            c = connected_components(coo_matrix((np.ones(len(q) * 2), (np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 2]])), (k, k)), directed=False)[1][q[:, 0]]
            for i in range(c.max() + 1):
                v = t[c == i]; lo, hi = v.reshape(-1, 3).min(0), v.reshape(-1, 3).max(0)
                if lo[1] > 1.2 and (hi - lo).max() > .8: mid, half = (lo + hi) / 2, (hi - lo) / 2; t[c == i] = mid + (v - mid) * ((half + (.5, .45, .5)) / np.maximum(half, .1))
            T[at] = t
        elif name == 'Van':                                  # its seats and dash go: Ackerly's own cab (van_cab.glb) stands in it
            v = T[at]; c = v.mean(1); q = (np.abs(c[:, 0] + 7.42) < 1.02) & (c[:, 2] > 35.7) & (c[:, 1] < 1.62) & (c[:, 1] > .1) & (c[:, 1] < 1.68 - (c[:, 2] - 37.2) * 1.4 - .06) & (c[:, 2] < 37.9); v[q] = v[q][:, :1]; T[at] = v
        elif name.startswith(('Treeline', 'Creek_Wood')): v = T[at]; y = v[..., 1]; v[..., 1] = y + np.clip((y - 2.5) / 4, 0, 1) * 2.4; T[at] = v
    return T


def better(P):
    """HARMONY CREEK drawn a little closer to the middle of the tank in the painting that stands before it: on the round wall the K lay so far to the side that it slid off when the camera went up to it"""
    import cv2
    w = P.shape[2] / 2048.; x0, x1, y0, y1 = 855.6, 1062., 331., 389.; c, r = (x0 + x1) / 2, (x1 - x0) / 2; a, b = .70, .87      # the letters reach b of the way to the tank's edge; they are to reach a
    p = P[1]; h, W = p.shape[:2]; X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(h, dtype=np.float32)); t = (X / w - c) / r; s = np.abs(t)
    g = np.where(s < a, s * b / a, np.minimum(b + (s - a) * (1 - b) / (1 - a), 1)); inside = (s < 1) & (Y / w > y0 + 26 * s * s) & (Y / w < y1)
    q = cv2.remap(p, np.where(inside, (np.sign(t) * g * r + c) * w, X).astype(np.float32), Y, cv2.INTER_CUBIC); P[1] = np.where(inside[..., None], q, p)
    return P
