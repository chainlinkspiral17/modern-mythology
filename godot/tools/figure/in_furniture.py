#!/usr/bin/env python3
"""in_furniture.py (draft 1, 2027-01-01): whose body is inside the furniture, line by line.

Every bone of everybody, with a thickness, against the room itself: the painted set as voxels of 2 cm.
  godot --headless --path godot --fixed-fps 24 res://tools/StageFilm.tscn -- --scene vol5_ch2_priestess --stills /tmp/x --dry 1 --poses /tmp/p.jl
  python3 tools/figure/in_furniture.py /tmp/p.jl assets/3d/splats/v5_bungalow.set.bin [WHO] [--deep 0.03]
Run from godot/. Somebody who sits is 5 to 8 cm in the cushion, and that is right. A hand on a thing is not counted.
Needs numpy and scipy."""
import gzip
import json
import struct
import sys

import numpy as np
from scipy.ndimage import distance_transform_edt

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "splat"))
from set_read import corners, head

CELL = 0.02
THICK = (("toe", .02), ("foot", .035), ("thigh", .075), ("shin", .05), ("hips", .10), ("chest", .10), ("fore", .035), ("neck", .05),
         ("head", .08), ("clav", .05), ("arm", .04))
SKIP = ("fi_", "fing", "eye", "elb", "kne", "delt", "nk", "hand", "root")


def room(path, low, high):
    """how far every 2 cm cell between low and high is from the nearest surface of the set"""
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[4:8])[0]
    h = json.loads(b[8:8 + n])
    raw = gzip.decompress(b[8 + n:])
    v, _, wide = corners(h, raw)
    t = np.frombuffer(raw, "<i4", h["tris"] * 3, h["points"] * wide).reshape(-1, 3)
    T = v[t]
    T = T[((T.max(1) > low) & (T.min(1) < high)).all(1)]
    g = np.zeros(np.ceil((high - low) / CELL).astype(int), bool)
    edge = np.linalg.norm(T - np.roll(T, 1, 1), axis=2).max(1)
    steps = np.minimum(np.ceil(edge / (CELL * .9)).astype(int) + 1, 600)
    for m in np.unique(steps):
        i, j = np.meshgrid(np.arange(m + 1), np.arange(m + 1))
        w = (i + j) <= m
        a, d = (i[w] / m)[None, :, None], (j[w] / m)[None, :, None]
        some = T[steps == m]
        k = max(1, 3000000 // a.size)
        for s in range(0, len(some), k):
            r = some[s:s + k]
            p = (r[:, None, 0] + a * (r[:, None, 1] - r[:, None, 0]) + d * (r[:, None, 2] - r[:, None, 0])).reshape(-1, 3)
            p = p[p[:, 1] > .03]
            c = ((p - low) / CELL).astype(int)
            c = c[((c >= 0) & (c < g.shape)).all(1)]
            g[c[:, 0], c[:, 1], c[:, 2]] = True
    return distance_transform_edt(~g) * CELL


def thick(bone):
    b = bone.lower()
    if b.startswith(SKIP):
        return None
    for name, r in THICK:
        if name in b:
            return r
    return None


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--wing" in sys.argv:
        args.remove(sys.argv[sys.argv.index("--wing") + 1])
    deep = float(sys.argv[sys.argv.index("--deep") + 1]) if "--deep" in sys.argv else .03
    if "--deep" in sys.argv:
        args.remove(sys.argv[sys.argv.index("--deep") + 1])
    rows = [json.loads(line) for line in open(args[0])]
    rows = [r for r in rows if (r.get("wing") or "") == (sys.argv[sys.argv.index("--wing") + 1] if "--wing" in sys.argv else "")]
    bodies = []
    for r in rows:
        for who, b in r["who"].items():
            if len(args) > 2 and who != args[2]:
                continue
            names = [n for n in b if not n.startswith(("_", "ask")) and thick(n)]
            turn, at = np.array(b["_at"][:9]).reshape(3, 3), np.array(b["_at"][9:])
            bodies.append((r["node"], r["shot"], r["t"], who, names, np.array([b[n][:3] for n in names]) @ turn + at))
    every = np.concatenate([b[5] for b in bodies])
    low, high = every.min(0) - .3, every.max(0) + .3
    h = head(args[1])                     # never more than the set itself: who waits far off for a cue, or stands in another place, would make the grid huge
    low, high = np.maximum(low, np.array(h["low"]) - .1), np.minimum(high, np.array(h["low"]) + np.array(h["span"]) + .1)
    low[1] = 0.0
    far = room(args[1], low, high)
    worst = {}
    for node, shot, t, who, names, p in bodies:
        c = ((p - low) / CELL).astype(int)
        ok = ((c >= 0) & (c < far.shape)).all(1)
        d = np.full(len(p), -1.0)
        d[ok] = np.array([thick(n) for n in names])[ok] - far[c[ok, 0], c[ok, 1], c[ok, 2]]
        for i in np.where(d > deep)[0]:
            q = worst.setdefault((node, shot, who), {})
            if d[i] > q.get(names[i], (0,))[0]:
                q[names[i]] = (float(d[i]), p[i], t)
    for (node, shot, who), q in worst.items():
        most = sorted(q.items(), key=lambda x: -x[1][0])[:4]
        print("line %s  %s  %s: " % (node, shot, who) + "; ".join("%s %.0f cm at %s, %.1f s" % (n, v[0] * 100, np.round(v[1], 2).tolist(), v[2]) for n, v in most))
    print("%d shots with somebody more than %.0f cm in something" % (len(worst), deep * 100))


if __name__ == "__main__":
    main()
