#!/usr/bin/env python3
"""rig_body.py — bones for a hero's whole body, so the 3D characters can move.

DRAFT 1 (2026-12-23): John. Andy: "If you can animate the 3D models of the
characters with the humanoit, that's great, too." Humanoit's bodies are Epic's;
this gives our own heroes what one of its figures has. wrap_hero.py's *_live.glb
already has root, spine, neck, head and eyes. This adds hips, chest, shoulders,
upper arms, forearms with a twist, hands, two finger joints, a thumb and legs.
Where a bone's pull ends and the next begins comes from heat spreading through
the solid body from the bones (Baran & Popovic 2007), so a sleeve follows its
arm and not the ribs beside it. Neck and head keep the weights they had.

  python3 godot/tools/figure/rig_body.py --spec godot/tools/figure/john_body.json \\
      godot/assets/3d/characters/heroes/john_frank_live.glb
Spec: joints of the figure's left side in metres (x > 0; the right is its mirror).
Draft 2 targets: single fingers, cloth of its own for the apron.
"""
import argparse, json, struct
import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.csgraph import dijkstra
from scipy.sparse.linalg import cg
from scipy.spatial import cKDTree
SIDE = [('clav', 'chest', 'neck_side', 'shoulder'), ('arm', 'clav', 'shoulder', 'elbow'), ('fore', 'arm', 'elbow', 'mid'), ('twist', 'fore', 'mid', 'wrist'), ('hand', 'twist', 'wrist', 'knuckle'),
        ('fing1', 'hand', 'knuckle', 'fold'), ('fing2', 'fing1', 'fold', 'tip'), ('thumb', 'hand', 'thumb0', 'thumb1'), ('thigh', 'hips', 'hip', 'knee'), ('shin', 'thigh', 'knee', 'ankle'), ('foot', 'shin', 'ankle', 'toe')]


def read(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), bytearray(b[28 + n:])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('glb'); ap.add_argument('--spec', required=True); ap.add_argument('--out'); a = ap.parse_args()
    J, B = read(a.glb); spec = json.load(open(a.spec)); other = {k: np.array(v, float) for k, v in spec.pop('right', {}).items()}; S = {k: np.array(v, float) for k, v in spec.items() if not k.startswith('_')}; names = [n.get('name') for n in J['nodes']]
    if 'arm_l' in names: raise SystemExit('this one has its bones already')
    TY = {5126: 'f', 5125: 'I', 5123: 'H', 5121: 'B'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
    def get(i): c = J['accessors'][i]; v = J['bufferViews'][c['bufferView']]; k = NC[c['type']]; return np.frombuffer(bytes(B), TY[c['componentType']], c['count'] * k, v.get('byteOffset', 0) + c.get('byteOffset', 0)).reshape(-1, k).copy()
    def put(x, kind, target=None):
        B.extend(b'\0' * (-len(B) % 4)); v = dict(buffer=0, byteOffset=len(B), byteLength=x.nbytes); B.extend(x.tobytes())
        if target: v['target'] = target
        J['bufferViews'].append(v); J['accessors'].append(dict(bufferView=len(J['bufferViews']) - 1, componentType={'f': 5126, 'H': 5123, 'B': 5121}[x.dtype.char], count=len(x), type=kind)); return len(J['accessors']) - 1
    # the bones: name -> parent, head, tail
    wh = {}
    def world(i, at): t = at + np.array(J['nodes'][i].get('translation', [0, 0, 0])); wh[names[i]] = t; [world(c, t) for c in J['nodes'][i].get('children', [])]
    world(names.index('root'), np.zeros(3)); bones = {'hips': ('root', S['pelvis'], S['waist']), 'spine': ('hips', S['waist'], S['ribs']), 'chest': ('spine', S['ribs'], wh['neck'])}; flip = np.array([-1, 1, 1])
    R = {**S, **other}                                                 # the right side, where it is not the left's mirror
    for q in (S, R): q['mid'] = (q['elbow'] + q['wrist']) / 2
    for s, m, q in (('_l', 1, S), ('_r', flip, R)):
        for n, p, h, t in SIDE: bones[n + s] = (p if p in ('chest', 'hips') else p + s, q[h] * m, q[t] * m)
    prims = J['meshes'][[m.get('name') for m in J['meshes']].index('Body')]['primitives']; pos = [get(p['attributes']['POSITION']) for p in prims]; V = np.concatenate(pos); F = np.concatenate([get(p['indices']).reshape(-1, 3) + o for p, o in zip(prims, np.cumsum([0] + [len(x) for x in pos]))])
    # the body as solid 1 cm cubes
    u = .01; lo = V.min(0) - 3 * u; shape = np.ceil((V.max(0) - lo) / u).astype(int) + 4; rng = np.random.default_rng(1); tri = V[F]; area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1); f = rng.choice(len(F), 1200000, p=area / area.sum()); r = np.sort(rng.random((len(f), 2)), 1); P = (tri[f] * np.stack([r[:, 0], r[:, 1] - r[:, 0], 1 - r[:, 1]], 1)[..., None]).sum(1)
    G = np.zeros(shape, bool); G[tuple(((np.r_[P, V] - lo) / u).astype(int).T)] = True
    for ax in (1, 1, 1): G |= np.stack([ndimage.binary_fill_holes(G[:, k]) for k in range(shape[1])], 1)
    ids = -np.ones(shape, int); cells = np.argwhere(G); ids[G] = np.arange(len(cells)); C = lo + (cells + .5) * u; I, K, W = [], [], []
    for d in [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, -1, 0), (1, 0, 1), (1, 0, -1), (0, 1, 1), (0, 1, -1)]:
        q = cells + d; ok = ((q >= 0) & (q < shape)).all(1); j = np.full(len(cells), -1); j[ok] = ids[tuple(q[ok].T)]; ok = j >= 0; I.append(np.where(ok)[0]); K.append(j[ok]); W.append(np.full(ok.sum(), np.linalg.norm(d)))
    I, K, W = map(np.concatenate, (I, K, W)); g = sparse.coo_matrix((W, (I, K)), shape=(len(cells),) * 2).tocsr(); tree = cKDTree(C); order = list(bones); dist = []
    for n in order:                                                # how far every cube is from each bone, through the flesh
        h, t = bones[n][1], bones[n][2]; seeds = np.unique(tree.query(h + np.linspace(.04, .96, 40)[:, None] * (t - h))[1]); dist.append(dijkstra(g, directed=False, indices=seeds, min_only=True))
    dist = np.minimum(np.array(dist).T, 1e4); near = dist.argmin(1); H = 1.6 / np.maximum(dist.min(1), .7) ** 2; w6 = W < 1.1; A = sparse.coo_matrix((np.ones(w6.sum()), (I[w6], K[w6])), shape=g.shape).tocsr(); A = A + A.T; L = sparse.diags(np.asarray(A.sum(1)).ravel()) - A + sparse.diags(H)
    T = np.stack([cg(L, H * (near == b), rtol=1e-5, maxiter=400)[0] for b in range(len(order))], 1); T = np.clip(T, 0, 1)
    d, i = tree.query(V, k=8); w = 1 / np.maximum(d, 1e-4) ** 2; N = (T[i] * w[..., None]).sum(1); N /= N.sum(1, keepdims=True)
    # the new nodes; root > hips > spine > chest > neck
    at = {n: len(J['nodes']) + k for k, n in enumerate(x for x in order if x != 'spine')}; at.update({n: names.index(n) for n in ('root', 'spine', 'neck', 'head', 'eye_l', 'eye_r')}); head = {n: b[1] for n, b in bones.items()}; head.update({n: wh[n] for n in ('root', 'neck', 'head')}); up = {n: b[0] for n, b in bones.items()}; up['neck'] = 'chest'
    J['nodes'] += [dict(name=n) for n in order if n != 'spine']; J['nodes'][at['root']]['children'] = []; J['nodes'][at['spine']]['children'] = []
    for n, p in up.items(): J['nodes'][at[n]]['translation'] = (head[n] - head[p]).tolist(); J['nodes'][at[p]].setdefault('children', []).append(at[n])
    skin = J['skins'][0]; old = [names[k] for k in skin['joints']]; ibm = get(skin['inverseBindMatrices']).reshape(-1, 4, 4); new = [n for n in order if n != 'spine']; M = np.tile(np.eye(4, dtype='f'), (len(new), 1, 1)); M[:, 3, :3] = -np.array([head[n] for n in new]); ibm[old.index('spine'), 3, :3] = -head['spine']
    skin['joints'] += [at[n] for n in new]; skin['inverseBindMatrices'] = put(np.r_[ibm, M].astype('f').reshape(-1, 16), 'MAT4'); slot = {n: k for k, n in enumerate(old + new)}; col = np.array([slot[n] for n in order]); o = 0
    chest = slot['chest']
    for m in J['meshes']:
        for p in m['primitives']:
            q = p['attributes']; jo, we = get(q['JOINTS_0']).astype(int), get(q['WEIGHTS_0']).astype('f'); n = len(jo); full = np.zeros((n, len(slot)), 'f'); np.add.at(full, (np.arange(n)[:, None], jo), we); body = full[:, slot['root']] + full[:, slot['spine']]; full[:, [slot['root'], slot['spine']]] = 0
            if m.get('name') == 'Body': full[:, col] += body[:, None] * N[o:o + n]; o += n
            else: full[:, chest] += body
            top = np.argsort(-full, 1)[:, :4]; tw = np.take_along_axis(full, top, 1); tw /= tw.sum(1, keepdims=True); q['JOINTS_0'] = put(top.astype(np.uint8), 'VEC4', 34962); q['WEIGHTS_0'] = put(tw.astype('f'), 'VEC4', 34962)
    B.extend(b'\0' * (-len(B) % 4)); J['buffers'][0]['byteLength'] = len(B); t = json.dumps(J).encode(); t += b' ' * (-len(t) % 4)
    with open(a.out or a.glb, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(B)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B))
    print('%d bones, %d cubes, %.1f MB' % (len(slot), len(cells), len(B) / 1e6))


if __name__ == '__main__':
    main()
