"""set_fix.py — what a set's fixes file does to its shape (draft 1, 2026-12-24); paint_set.py, tops.py and pierce.py all read it here, so they agree.

  "drop":    [part of a name, …]            these are not there
  "support": [[x0,y0,z0, x1,y1,z1], …]      a block put under (or a rod over) a thing that hung in the air.
             Andy: "Lots of issues with objects hovering, may need support placed under them rather than redoing splats."
  "move":    [{"box": […6], "by": [x,y,z], "but": [part of a name, …], "squeeze": [from, old end, new end]}]
             what lies in the box is painted where it was and then stands somewhere else (the shelves John stood in)
  "swing":   [{"name", "of": [part of a name, …], "top": [x,y,z]}]      hangs loose: the game swings it (StageLife.gd)
"""
import numpy as np


def name_of(j): return j['name'].split('/')[-1]


def once(J, P, obj):
    """the same side twice (a thing and the batch it was put in): one of them stays, the one with a name"""
    q = np.round(P * 500).astype(np.int64); key = np.sort((q[..., 0] * 73856093) ^ (q[..., 1] * 19349663) ^ (q[..., 2] * 83492791), 1); chunk = np.array([name_of(j).startswith(('Chunk', '@')) for j in J])[obj]
    o = np.lexsort((chunk, key[:, 2], key[:, 1], key[:, 0])); same = np.r_[False, (np.diff(key[o], axis=0) == 0).all(1)]; keep = np.ones(len(P), bool); keep[o[same]] = False; return keep


def named(J, obj, parts): return np.array([any(w[1:] == name_of(j) if w[0] == '=' else w in name_of(j) for w in parts) for j in J])[obj]


def boxes(L):
    """the outside of each box, wound as Godot does"""
    if not len(L): return np.zeros((0, 3, 3))
    out = []; F = [(0, 1, 3, 2), (5, 4, 6, 7), (4, 0, 2, 6), (1, 5, 7, 3), (2, 3, 7, 6), (4, 5, 1, 0)]
    for b in L:
        c = np.array([[b[0 + 3 * (k & 1)], b[1 + 3 * (k >> 1 & 1)], b[2 + 3 * (k >> 2)]] for k in range(8)], float); m = c.mean(0)
        for f in F:
            for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3])):
                q = c[list(t)]; n = np.cross(q[1] - q[0], q[2] - q[0]); out.append(q if (n * (q.mean(0) - m)).sum() < 0 else q[[0, 2, 1]])
    return np.array(out)


def moved(P, J, obj, fix):
    """P with everything that was moved where it stands now; obj below 0: belongs to nothing with a name"""
    P = P.copy()
    for m in fix.get('move', []):
        c = P.mean(1); b = np.array(m['box'], float); k = ((c > b[:3]) & (c < b[3:])).all(1); k[obj >= len(J)] = False; o = (obj >= 0) & (obj < len(J)); k[o] &= ~named(J, obj[o], m.get('but', []))
        if 'squeeze' in m:      # [from, where its end stands, where it should stand, axis]: longer or shorter, the near end stays
            a, old, new = m['squeeze'][:3]; ax = int(m['squeeze'][3]) if len(m['squeeze']) > 3 else 0; q = P[k]; x = q[..., ax]; q[..., ax] = np.where((x - a) * (old - a) > 0, a + (x - a) * (new - a) / (old - a), x); P[k] = q
        P[k] += np.array(m.get('by', [0, 0, 0]), float)
    return P
