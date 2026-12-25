#!/usr/bin/env python3
"""set_mesh.py — the solid triangles of a 3D place, read without opening the game.

DRAFT 1 (2026-12-24). lay_paint.py lays Andy's paintings on them. A place is a
built model (assets/3d/locales/NAME.glb) with the plan's "add" shapes put in
and its "drop" names taken out, in the game's own metres.

  load(plan) -> tris (n,3,3) f32, colour (n,3) f32 0..1, thing (n) int, names [str], glass (n) bool
"""
import fnmatch, json, os, struct
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); GODOT = os.path.dirname(os.path.dirname(HERE))
KIND = {5120: ('i1', 1), 5121: ('u1', 1), 5122: ('<i2', 2), 5123: ('<u2', 2), 5125: ('<u4', 4), 5126: ('<f4', 4)}
WIDE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def glb(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n]); body = memoryview(b)[28 + n:]

    def acc(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t, size = KIND[a['componentType']]; w = WIDE[a['type']]; at = v.get('byteOffset', 0) + a.get('byteOffset', 0); step = v.get('byteStride', 0)
        if step and step != size * w:
            raw = np.frombuffer(body, 'u1', count=step * (a['count'] - 1) + size * w, offset=at); ix = np.arange(a['count'])[:, None] * step + np.arange(size * w); out = raw[ix].copy().view(t).reshape(-1, w)
        else: out = np.frombuffer(body, t, count=a['count'] * w, offset=at).reshape(-1, w)
        return out.astype(np.float32) / {'u1': 255, '<u2': 65535}.get(t, 1) if a.get('normalized') else out

    def place(x):
        if 'matrix' in x: return np.array(x['matrix'], float).reshape(4, 4).T
        m = np.eye(4); q = x.get('rotation', [0, 0, 0, 1]); X, Y, Z, W = q; s = np.array(x.get('scale', [1, 1, 1]), float)
        m[:3, :3] = np.array([[1 - 2 * (Y * Y + Z * Z), 2 * (X * Y - Z * W), 2 * (X * Z + Y * W)], [2 * (X * Y + Z * W), 1 - 2 * (X * X + Z * Z), 2 * (Y * Z - X * W)], [2 * (X * Z - Y * W), 2 * (Y * Z + X * W), 1 - 2 * (X * X + Y * Y)]]) * s
        m[:3, 3] = x.get('translation', [0, 0, 0]); return m

    T, C, W, names = [], [], [], []; todo = [(i, np.eye(4)) for i in g['scenes'][g.get('scene', 0)]['nodes']]
    while todo:
        i, up = todo.pop(); x = g['nodes'][i]; m = up @ place(x); todo += [(c, m) for c in x.get('children', [])]
        if 'mesh' not in x: continue
        for p in g['meshes'][x['mesh']]['primitives']:
            if p.get('mode', 4) != 4: continue
            v = acc(p['attributes']['POSITION']).astype(float) @ m[:3, :3].T + m[:3, 3]; ix = acc(p['indices']).reshape(-1, 3).astype(int) if 'indices' in p else np.arange(len(v)).reshape(-1, 3)
            if np.linalg.det(m[:3, :3]) < 0: ix = ix[:, [0, 2, 1]]
            c = acc(p['attributes']['COLOR_0']).astype(np.float32) if 'COLOR_0' in p['attributes'] else np.full((len(v), 4), .5, np.float32); c = c if c.shape[1] == 4 else np.c_[c, np.ones(len(c), np.float32)]
            T.append(v[ix]); C.append(c[ix].mean(1)); W.append(np.full(len(ix), len(names))); names.append(x.get('name', '?'))
    return np.concatenate(T).astype(np.float32), np.concatenate(C), np.concatenate(W), names


def cyl(top, seg=28):
    a = np.linspace(0, 2 * np.pi, seg + 1); x, z = np.sin(a) * .5, np.cos(a) * .5; T = []
    for i in range(seg):
        p, q = (x[i], z[i]), (x[i + 1], z[i + 1]); b0, b1 = [p[0], -.5, p[1]], [q[0], -.5, q[1]]; t0, t1 = [p[0] * top, .5, p[1] * top], [q[0] * top, .5, q[1] * top]
        T += [[b0, b1, t1], [b0, t1, t0], [[0, -.5, 0], b1, b0]] + ([[[0, .5, 0], t0, t1]] if top else [])
    return np.array(T)


def ball(n=20, m=11):
    a = np.linspace(0, 2 * np.pi, n + 1); b = np.linspace(0, np.pi, m + 1); P = np.stack([np.sin(b)[:, None] * np.sin(a) * .5, np.cos(b)[:, None] * np.ones(n + 1) * .5, np.sin(b)[:, None] * np.cos(a) * .5], -1); T = []
    for i in range(m):
        for j in range(n):
            if i: T.append([P[i, j], P[i + 1, j], P[i, j + 1]])
            if i < m - 1: T.append([P[i, j + 1], P[i + 1, j], P[i + 1, j + 1]])
    return np.array(T)


def box():
    c = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]); q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return np.array([t for a, b, d, e in q for t in ([c[a], c[b], c[d]], [c[a], c[d], c[e]])])


def shapes(path):
    """the plain shapes of tools/splat/land.py and stages.py, as PlaceCapture.gd stands them up"""
    M = {'cyl': cyl(1), 'cone': cyl(0), 'ball': ball(), 'dome': ball()[:, ::-1], 'box': box(), 'pane': box()}; T, C, W, names = [], [], [], []
    for it in json.load(open(path)):
        a, b, c = np.radians([it[8], it[7], it[9]]); ca, sa, cb, sb, cc, sc = np.cos(a), np.sin(a), np.cos(b), np.sin(b), np.cos(c), np.sin(c)
        R = np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]]) @ np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]]) @ np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]])
        t = (M.get(it[0], M['box']) * np.array(it[4:7])) @ R.T + np.array(it[1:4]); h = it[10].lstrip('#'); T.append(t); C.append(np.tile([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)] + [.28 if it[0] == 'pane' else 1.], (len(t), 1))); W.append(np.full(len(t), len(names))); names.append('land_' + it[0] + '_%d' % len(names))
    return np.concatenate(T).astype(np.float32), np.concatenate(C).astype(np.float32), np.concatenate(W), names


def load(plan, model, drop=()):
    parts = [glb(model)]; f = os.path.join(HERE, 'stages', plan.get('add', '-') + '.json')
    if os.path.exists(f): parts.append(shapes(f))
    T, C, W, names = [], [], [], []
    for t, c, w, n in parts: T.append(t); C.append(c); W.append(w + len(names)); names += n
    T, C, W = np.concatenate(T), np.concatenate(C), np.concatenate(W); out = list(plan.get('drop', [])) + list(drop); bad = np.array([any(fnmatch.fnmatchcase(n, p) for p in out) for n in names])
    flat = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-9; ok = ~bad[W] & flat
    return T[ok], C[ok, :3], W[ok], names, C[ok, 3] < .98
