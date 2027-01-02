#!/usr/bin/env python3
"""touch.py SET.set.bin TABLE.json: what the things of a room that wears Andy's paint are like close up, and how they shine (draft 1, 2027-01-02).

Andy on Elicia's rebuilt bungalow: "Yes, that's the bar". Her room is made of its own shapes, each of which knows what it is (bungalow/comp.py). A room laid with
paintings (paint_set.py) knew only its colours: where the camera came closer than the paint was fine, all of it turned to the same small strokes, a tile as a coat.
The shapes have names. TABLE says which name is what; every corner then carries it beside its paint, as SplatScene.gd and painted_set.gdshader read it:

  {"things": [["regular expression for the name", stuff, shine, dull], ...first that fits counts...], "upright": ["names whose boards stand whatever their shape"]}
  stuff: 0 as before, 1 wood, 2 cloth, 3 board, 4 plaster, 5 paper, 6 rug, 7 leather; 16 more for what is painted over or glazed, so that it only hints. shine 0..1 (over .9 it is metal), dull 0 mirror .. 1.

paint_set.py does this at the end of a bake ("touch" in the fixes) and leaves NAME.who.npz beside the work; with that, this program changes its mind in seconds."""
import sys, json, re, struct, gzip, numpy as np


def oct_(n):
    o = n[:, :2] / np.maximum(np.abs(n).sum(1, keepdims=True), 1e-9); s = np.where(o < 0, -1., 1.); return np.where(n[:, 2:] < 0, (1 - np.abs(o[:, ::-1])) * s, o)


def kinds(names, table):
    out = np.zeros((len(names), 3))
    for i, n in enumerate(names):
        for pat, stuff, shine, dull in table['things']:
            if re.search(pat, n): out[i] = stuff, shine, dull; break
    return out


def corners(v, uv, tri, who, names, table, W, H):
    """v corners in the room, uv 0..1, tri, who: the thing each triangle is of"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    px = uv * [W, H]; n = np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]]); N = np.zeros((len(v), 3))
    for k in range(3): np.add.at(N, tri[:, k], n)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    of = np.zeros(len(v), int); of[tri.ravel()] = np.repeat(who, 3); K = kinds(names, table)[of]
    a, b = px[tri[:, 1]] - px[tri[:, 0]], px[tri[:, 2]] - px[tri[:, 0]]; flat = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]); big = np.abs(n).max(1); per = np.sqrt(flat / np.maximum(big, 1e-12))      # a piece of paint is its surface seen straight along one axis of the room
    ij = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]]]); c = connected_components(coo_matrix((np.ones(len(ij)), (ij[:, 0], ij[:, 1])), (len(v), len(v))), False)[1]
    m = c.max() + 1; lo = np.full((m, 2), 1e9); hi = -lo; np.minimum.at(lo, c, px); np.maximum.at(hi, c, px); size = hi - lo; w = np.zeros(m); s = np.zeros(m); ct = c[tri[:, 0]]; np.add.at(w, ct, flat); np.add.at(s, ct, per * flat); per = (s / np.maximum(w, 1e-9))[c]
    up = np.array([any(re.search(p, x) for p in table.get('upright', [])) for x in names] or [False])[of]; lies = (size[:, 0] > size[:, 1])[c] & ~up
    feel = np.round(np.clip(np.concatenate([oct_(N) * .5 + .5, K[:, 1:]], 1), 0, 1) * 255).astype('u1'); pm = np.clip(per * 8, 1, 65535).astype('<u2'); we = np.stack([K[:, 0].astype('u1'), lies.astype('u1'), (pm & 255).astype('u1'), (pm >> 8).astype('u1')], 1)
    return feel, we


def onto(head, body, who, names, table):
    """the same set, with what its things are like laid at its end"""
    body = body[:int(head.get('feel', len(body)))]; n, t = head['points'], head['tris']
    f = np.frombuffer(body, '<u2', n * 5).reshape(n, 5) / 65535.; v, uv = f[:, :3] * head['span'] + head['low'], f[:, 3:]
    if head.get('exact'): v = np.frombuffer(body, '<f4', n * 3).reshape(n, 3).astype(float); uv = np.frombuffer(body, '<f4', n * 2, n * 12).reshape(n, 2).astype(float)
    tri = np.frombuffer(body, '<u4', t * 3, n * (20 if head.get('exact') else 10)).reshape(t, 3).astype(int); feel, we = corners(v, uv, tri, who, names, table, head['wide'], head['tall'])
    head = dict(head, feel=len(body), weave=len(body) + n * 4, whole=True, touch=True, raw=len(body) + n * 8); return head, body + feel.tobytes() + we.tobytes()


def read(path): b = open(path, 'rb').read(); n = struct.unpack('<I', b[4:8])[0]; return json.loads(b[8:8 + n]), gzip.decompress(b[8 + n:])
def write(path, head, body): j = json.dumps(head).encode(); open(path, 'wb').write(b'MMP1' + struct.pack('<I', len(j)) + j + gzip.compress(body, 6))


if __name__ == '__main__':
    path, table, who = sys.argv[1], json.load(open(sys.argv[2])), np.load(sys.argv[3]); head, body = onto(*read(path), who['who'], [str(x) for x in who['names']], table.get('touch', table)); write(path, head, body); print(path, head['points'], 'corners')
