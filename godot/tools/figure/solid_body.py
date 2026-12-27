#!/usr/bin/env python3
"""solid_body.py — a body that holds when it is used (draft 2, 2026-12-27).

Andy: "when characters lean their heads down to look at something, their
jaws/necks collapse. Build the solid fixes for characters first" and "Fix one
character first then apply it to others. Don't keep solving the same problem."

What was wrong, in every figure: the bones "neck" and "head" sit six
centimetres apart, right under the chin and in the front half of the neck. All
of a look down happened at one crease there, and what lay below it belonged to
the chest. fix_neck.py moved that crease about, a figure at a time. A person's
neck bends from its root, at the height of the collar and near the back, up to
between the ears, a little at every step.

So this gives a figure four small bones along the line a spine takes (nk1 to
nk4) and deals its skin out along them. It asks for no numbers: it finds the
chin, the throat and the size of the head in the shape itself, and tells skin,
hair and cloth apart by their colour and place. The skull, the jaw and all hair
go with the head as one piece; a collar stays with the shoulders and gives a
little; the skin between is stretched evenly from the one to the other.
BodyPlay.gd turns the bones (head_to). A figure without them plays as before.

The other places that broke, in the same one step and just as measured:
  arms    a sculpt grows an arm and the trunk together at the pit, a bent arm to
          itself, a hand to the hip. They are cut apart along a smooth line and
          closed (armpits), who holds the skin changes over a hand's breadth
          (shoulders, crook), an arm cut off at the shoulder is sewn on (seal)
  legs    trousers and shoes that were one piece are parted (legs); an apron or
          a coat hem is not
  neck    what opens between collar and chin is skin, not a smear of shirt
          (bare_skin, bare_face), and a plain neck sits just under the skin, so
          a gap at a collar shows a neck and not through him (core)
  points  that lie on one another are held by the same bones, or a seam opens (same)
What a hand was sculpted holding stays put: BodyPlay.gd's HOLDS says whose.
hard_poses.py is the proof: 23 poses, in check_character.py.

  python3 godot/tools/figure/solid_body.py FIGURE_live.glb [--out FILE] [--spec FILE.json] [--look PICTURE.jpg]
Run it after rig_body.py and soft_joints.py; again is fine. --spec may hold
"chin" (height, metres) or "cloth" (0..1, how much a collar gives) for a figure
the measuring gets wrong; check_character.py says so when that is needed.
"""
import argparse, itertools, json, os, re, struct, sys
import cv2, numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig_body import read
TY = {5126: 'f', 5125: 'I', 5123: 'H', 5121: 'B'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
SKIN, HAIR, CLOTH = 0, 1, 2
NEW = ['nk1', 'nk2', 'nk3', 'nk4']
KNOTS = [0, .2, .42, .64, .84, 1]            # chest, nk1 … nk4, head: who holds a point that far up the neck


class Glb:
    def __init__(s, path):
        s.J, s.B = read(path); J = s.J; sk = J['skins'][0]; s.names = [J['nodes'][j].get('name') for j in sk['joints']]; s.id = {n: i for i, n in enumerate(s.names)}
        s.at = -s.get(sk['inverseBindMatrices']).reshape(-1, 4, 4)[:, 3, :3].astype(float)

    def get(s, i):
        c = s.J['accessors'][i]; v = s.J['bufferViews'][c['bufferView']]; k = NC[c['type']]; o = v.get('byteOffset', 0) + c.get('byteOffset', 0); d = np.dtype(TY[c['componentType']]); return np.frombuffer(bytes(s.B[o:o + c['count'] * k * d.itemsize]), d).reshape(-1, k).copy()

    def put(s, x, kind, target=None, old=None):
        """a new list, or the same place again when it fits"""
        if old is not None:
            c = s.J['accessors'][old]; v = s.J['bufferViews'][c['bufferView']]
            if TY[c['componentType']] == x.dtype.char and c['count'] == len(x) and 'byteStride' not in v: o = v.get('byteOffset', 0) + c.get('byteOffset', 0); s.B[o:o + x.nbytes] = x.tobytes(); return old
        s.B.extend(b'\0' * (-len(s.B) % 4)); v = dict(buffer=0, byteOffset=len(s.B), byteLength=x.nbytes); s.B.extend(x.tobytes())
        if target: v['target'] = target
        s.J['bufferViews'].append(v); s.J['accessors'].append(dict(bufferView=len(s.J['bufferViews']) - 1, componentType={'f': 5126, 'I': 5125, 'H': 5123, 'B': 5121}[x.dtype.char], count=len(x), type=kind)); return len(s.J['accessors']) - 1

    def prims(s):
        for m in s.J['meshes']:
            for p in m['primitives']: yield m.get('name'), p

    def full(s, q):
        jo, we = s.get(q['attributes']['JOINTS_0']).astype(int), s.get(q['attributes']['WEIGHTS_0']); W = np.zeros((len(jo), len(s.names)), 'f'); np.add.at(W, (np.arange(len(jo))[:, None], jo), we); return W / np.maximum(W.sum(1, keepdims=True), 1e-9)

    def bones(s, new):
        """new: name -> (hangs from, where). One that is there already is moved"""
        J = s.J; sk = J['skins'][0]; nn = [n.get('name') for n in J['nodes']]
        for n, (up, p) in new.items():
            t = (np.array(p) - s.at[s.id[up]]).tolist()
            if n in s.id: J['nodes'][nn.index(n)]['translation'] = t; s.at[s.id[n]] = p; continue
            k = len(J['nodes']); J['nodes'].append(dict(name=n, translation=t)); J['nodes'][nn.index(up)].setdefault('children', []).append(k); sk['joints'].append(k); nn.append(n); s.id[n] = len(s.names); s.names.append(n); s.at = np.vstack([s.at, p])
        M = np.tile(np.eye(4, dtype='f'), (len(s.at), 1, 1)); M[:, 3, :3] = -s.at; sk['inverseBindMatrices'] = s.put(M.reshape(-1, 16), 'MAT4', old=sk['inverseBindMatrices'])

    def slim(s):
        """each step above laid new lists beside the old: one of every point, and nothing that nothing uses"""
        for _, q in s.prims():
            if q.get('targets'): continue
            A = q['attributes']; F = s.get(q['indices']).ravel().astype(int); V = {n: s.get(A[n])[F] for n in A}; key = np.concatenate([np.ascontiguousarray(V[n]).view('u1').reshape(len(F), -1) for n in sorted(A)], 1); _, first, back = np.unique(np.ascontiguousarray(key).view([('', key.dtype, key.shape[1])]).ravel(), return_index=True, return_inverse=True)
            for n in A:
                X = V[n][first]; A[n] = s.put(X, {2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}[X.shape[1]], 34962)
                if n == 'POSITION': s.J['accessors'][A[n]].update(min=X.min(0).tolist(), max=X.max(0).tolist())
            q['indices'] = s.put(back.ravel().astype('I').reshape(-1, 1), 'SCALAR', 34963)
        J, acc, views = s.J, {}, {}
        def a(i): return acc.setdefault(i, len(acc))
        def v(i): return views.setdefault(i, len(views))
        for _, q in s.prims():
            for d in [q['attributes']] + q.get('targets', []):
                for n in d: d[n] = a(d[n])
            q['indices'] = a(q['indices'])
        for k in J['skins']: k['inverseBindMatrices'] = a(k['inverseBindMatrices'])
        for k in J.get('animations', []):
            for x in k['samplers']: x['input'], x['output'] = a(x['input']), a(x['output'])
        J['accessors'] = [dict(J['accessors'][i]) for i in acc]
        for c in J['accessors']:
            if 'bufferView' in c: c['bufferView'] = v(c['bufferView'])
            if 'sparse' in c: c['sparse'] = json.loads(json.dumps(c['sparse'])); c['sparse']['indices']['bufferView'] = v(c['sparse']['indices']['bufferView']); c['sparse']['values']['bufferView'] = v(c['sparse']['values']['bufferView'])
        for k in J.get('images', []):
            if 'bufferView' in k: k['bufferView'] = v(k['bufferView'])
        B, new = bytearray(), []
        for i in views: w = dict(J['bufferViews'][i]); o = w.get('byteOffset', 0); B.extend(b'\0' * (-len(B) % 4)); w['byteOffset'] = len(B); B.extend(s.B[o:o + w['byteLength']]); new.append(w)
        J['bufferViews'] = new; s.B = B

    def write(s, path):
        s.slim()
        J, B = s.J, s.B; B.extend(b'\0' * (-len(B) % 4)); J['buffers'][0]['byteLength'] = len(B); t = json.dumps(J).encode(); t += b' ' * (-len(t) % 4)
        with open(path, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(B)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B))


def paint(g, mi):
    m = g.J['materials'][mi]; pb = m.get('pbrMetallicRoughness', {}); t = pb.get('baseColorTexture')
    if t is None: return np.tile((np.array(pb.get('baseColorFactor', [1, 1, 1, 1]))[2::-1] * 255).astype('u1'), (4, 4, 1))
    tx = g.J['textures'][t['index']]; src = tx.get('source', tx.get('extensions', {}).get('EXT_texture_webp', {}).get('source')); v = g.J['bufferViews'][g.J['images'][src]['bufferView']]; im = cv2.imdecode(np.frombuffer(bytes(g.B[v.get('byteOffset', 0):][:v['byteLength']]), 'u1'), 1); return cv2.blur(im, (5, 5)) if min(im.shape[:2]) > 256 else im


class Shell:
    """every surface of the figure as one: points that lie together are one point"""
    def __init__(s, g):
        s.g = g; s.cut = .09; P, F, C, o = [], [], [], 0; s.parts = []; tx = {}
        for n, q in g.prims():
            p = g.get(q['attributes']['POSITION']).astype(float); u = np.nan_to_num(g.get(q['attributes']['TEXCOORD_0'])); mi = q.get('material', 0)
            if mi not in tx: tx[mi] = paint(g, mi)
            t = tx[mi]; h, w = t.shape[:2]; s.parts.append((n, q, o, len(p))); P.append(p); C.append(t[np.floor(u[:, 1] * h).astype(int) % h, np.floor(u[:, 0] * w).astype(int) % w]); F.append(g.get(q['indices']).reshape(-1, 3).astype(int) + o); o += len(p)
        P, C, F = np.concatenate(P), np.concatenate(C).astype(float), np.concatenate(F); _, k, inv = np.unique(np.round(P / 2e-4).astype(int), axis=0, return_index=True, return_inverse=True); s.inv = inv.ravel(); s.P = P[k]; n = len(k)
        s.C = np.stack([np.bincount(s.inv, C[:, i], n) for i in range(3)], 1) / np.bincount(s.inv, minlength=n)[:, None]; F = s.inv[F]; s.F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])]
        s.lab = cv2.cvtColor(s.C[None].astype('u1'), cv2.COLOR_BGR2LAB)[0].astype(float); s.E = np.unique(np.sort(np.concatenate([s.F[:, [0, 1]], s.F[:, [1, 2]], s.F[:, [2, 0]]]), 1), axis=0); s.L = np.linalg.norm(s.P[s.E[:, 0]] - s.P[s.E[:, 1]], axis=1); s.face = np.zeros(n, bool)
        for nm, q, o, c in s.parts:
            if nm == 'Face': s.face[s.inv[o:o + c]] = True


def marks(sh, spec={}):
    """chin, throat and the size of the head, from the profile; the spine's line from those"""
    g = sh.g; E = (g.at[g.id['eye_l']] + g.at[g.id['eye_r']]) / 2; ys = np.arange(E[1] - .05, E[1] - .24, -.002); zf = np.full(len(ys), -9.); T = sh.P[sh.F]; a = T[..., 0] - E[0]
    T = T[(a.min(1) < .004) & (a.max(1) > -.004) & (T[..., 1].max(1) > ys[-1]) & (T[..., 1].min(1) < ys[0])]; y0, y1, z1 = T[..., 1].min(1), T[..., 1].max(1), T[..., 2].max(1)
    for i, y in enumerate(ys):
        k = (y0 <= y + .001) & (y1 >= y - .001)
        if k.any(): zf[i] = z1[k].max()
    d = E[1] - ys; lip = zf[(d > .065) & (d < .10)].max(); at = lambda i: zf[int(np.clip(i, 0, len(ys) - 1))]
    fall = np.array([at(i - 1) - at(i + 4) if .082 < d[i] < .15 and at(i - 1) > lip - .05 else -9 for i in range(len(ys))]); i = int(fall.argmax()); sure = fall[i] > .012; chin = spec.get('chin', ys[i] if sure else E[1] - .118); k = (E[1] - chin) / .118      # k: how large the head is, 1 for eyes 11.8 cm over the chin
    j = (ys < chin - .004) & (ys > chin - .03 * k); th = float(np.median(zf[j])); ao = E + np.array([0, -.048, -.085]) * k; c7 = ao + np.array([0, -.145, -.037]) * k
    m = dict(E=E, k=k, chin=chin, throat=th, ao=ao, c7=c7, sure=bool(sure or 'chin' in spec), chain=[c7 + (ao - c7) * u for u in (0, 1 / 3, 2 / 3, 1)])
    m['up'] = np.array(sorted([(.2, chin - .009 * k), (th + .03 * k, chin - .009 * k), (th + .005, chin - .011 * k), (min(ao[2] - .005, th - .03), ao[1] - .049 * k), (ao[2] - .09 * k, ao[1] - .022 * k)]))      # depth, height: over this line it is skull
    m['lo'] = np.array(sorted([(ao[2] + .10 * k, c7[1] - .057 * k), (ao[2] + .043 * k, c7[1] - .042 * k), (ao[2] - .037 * k, c7[1] - .012 * k), (ao[2] - .107 * k, c7[1] + .003)])); return m      # under this one it is chest


def groups(X, k, all_=False):
    r = np.random.default_rng(3); X = X[r.choice(len(X), min(len(X), 3000), replace=False)]; C = X[r.choice(len(X), min(k, len(X)), replace=False)]
    for _ in range(12): l = np.linalg.norm(X[:, None] - C[None], axis=2).argmin(1); C = np.array([X[l == j].mean(0) if (l == j).any() else C[j] for j in range(len(C))])
    C = C[np.bincount(l, minlength=len(C)) > .06 * len(X)]
    for _ in range(6 * all_):                                                  # a colour that a fair part of them has is never left out: a pale shirt under a dark jacket
        d = np.linalg.norm(X[:, None] - C[None], axis=2).min(1); far = X[d > 22]
        if len(far) < .03 * len(X): break
        near = np.linalg.norm(far - np.median(far, 0), axis=1); a = far[near.argmin()]; C = np.vstack([C, far[np.linalg.norm(far - a, axis=1) < 22].mean(0)])
    return C


def kinds(sh, m):
    """whose surface is it: skin, hair or cloth. What it looks like and where it is, smoothed along the surface; a jump of colour ends it"""
    P, n, E, k, ao, c7, e = sh.P, len(sh.P), m['E'], m['k'], m['ao'], m['c7'], sh.E; lab = sh.lab * [.45, 1.3, 1.3]; jump = np.linalg.norm(lab[e[:, 0]] - lab[e[:, 1]], axis=1); x = np.abs(P[:, 0] - E[0])
    front = (P[:, 2] > ao[2] + .03 * k) & (x < .05 * k) & (P[:, 1] > m['chin'] + .01) & (P[:, 1] < E[1] - .02 * k); top = (P[:, 1] > E[1] + .085 * k) | ((P[:, 1] > E[1]) & (P[:, 2] < ao[2] - .05 * k)); low = (P[:, 1] < c7[1] - .01) & (P[:, 1] > c7[1] - .22 * k) & (x < .17 * k)
    d = lambda R: np.linalg.norm(lab[:, None] - R[None], axis=2).min(1); ds = d(groups(lab[front], 3)); t = lab[top & (ds > 7)]; hr = groups(t if len(t) > 300 else lab[top], 3); c = lab[low & (ds > 10)]
    dh = d(hr); y = (P[:, 1] - c7[1]) / k; long_ = np.zeros(n, bool)
    if (dh[low & (P[:, 2] > ao[2])] < 7).mean() < .35:                         # long hair goes on over collar and back, as long as it looks like hair and no coat of the same colour begins
        as_ = (dh < 8) & (P[:, 1] > c7[1] - .4 * k) & (ds > dh) & ~((x < .065 * k) & (P[:, 2] > ao[2] - .01 * k) & (P[:, 1] < m['chin'] + .01)); both = as_[e].all(1) & (jump < 12); c = connected_components(sparse.coo_matrix((np.ones(both.sum()), e[both].T), shape=(n, n)), directed=False)[1]; long_ = as_ & np.isin(c, np.unique(c[as_ & (P[:, 1] > E[1])]))
        long_ &= np.bincount(c[as_], minlength=c.max() + 1)[c] > 300; c = lab[low & (ds > 10) & ~long_]
    U = np.stack([ds, dh, d(groups(c if len(c) > 300 else lab[low], 5, True))], 1); sh.like = U.copy(); m['long'] = int((long_ & (y < 0)).sum())
    U[:, 2] += np.clip(y - .09, 0, .05) * 600 * (P[:, 1] > np.interp(P[:, 2], [ao[2] - .09 * k, ao[2]], [ao[1] - .02 * k, m['chin'] - .004])) * np.clip(1.6 - (np.minimum(U[:, 0], U[:, 1]) - U[:, 2]) / 15, 0, 1); U[:, 0] += np.clip(-y - .16, 0, .1) * 400; U[long_, 2] += 25; U[:, 1] += np.clip(.03 - y, 0, .2) * 60 * ~long_ + 18 * ((P[:, 2] > ao[2] + .02 * k) & (P[:, 1] < m['chin']))      # no cloth on a face, no skin on a waistcoat
    U = np.exp(-np.clip(U, 0, 60) / 6); U /= U.sum(1, keepdims=True) + 1e-12; w = np.exp(-(jump / 7) ** 2) + .004; A = sparse.coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr(); dg = np.asarray(A.sum(1)).ravel(); Q = U.copy()
    for _ in range(120): Q = (A @ Q + .06 * U) / (dg + .06)[:, None]
    l = Q.argmax(1); l[sh.face & ~((sh.like[:, 2] < 10) & (sh.like[:, :2].min(1) > sh.like[:, 2] + 12) & (P[:, 1] < m['chin'] + .03) & (x > .045 * k))] = SKIN; l[(P[:, 2] > ao[2] + .02 * k) & (x < .06 * k) & (P[:, 1] > m['chin'] - .004) & (l == CLOTH)] = SKIN      # a grey beard is no shirt
    for _ in range(2):                                                         # a patch cut off from its own is what lies round it: hair hangs from a head, cloth from a body
        same = l[e[:, 0]] == l[e[:, 1]]; c = connected_components(sparse.coo_matrix((np.ones(same.sum()), e[same].T), shape=(n, n)), directed=False)[1]; ok = np.zeros(c.max() + 1, bool); loose = connected_components(sparse.coo_matrix((np.ones(len(e)), e.T), shape=(n, n)), directed=False)[1]
        for kind, where in ((HAIR, (P[:, 1] > E[1]) | long_), (CLOTH, y < -.05), (SKIN, sh.face & (l == SKIN) | front | (y < -.2))): ok[np.unique(c[where & (l == kind)])] = True
        big = np.bincount(loose); part = np.bincount(c); alone = part[c] == big[loose]; sure = (l == CLOTH) & (sh.like[:, 2] < 10) & (sh.like[:, :2].min(1) > sh.like[:, 2] + 12); bad = ~ok[c] & ~alone & ~((np.bincount(c, sure, minlength=c.max() + 1) > .6 * part)[c] & (part[c] > 25)); b = bad[e[:, 0]] != bad[e[:, 1]]; i, o = np.where(bad[e[b, 0]], e[b, 0], e[b, 1]), np.where(bad[e[b, 0]], e[b, 1], e[b, 0]); V = np.zeros((c.max() + 1, 3)); np.add.at(V, (c[i], l[o]), 1); l = np.where(bad & (V[c].sum(1) > 0), V[c].argmax(1), l)
    l[(l == HAIR) & (dh > 18) & (P[:, 1] < m['chin'] + .01) & (P[:, 2] > ao[2] - .04 * k) & (x < .09 * k) & ~long_] = SKIN      # a pale throat between long hair is no hair
    return l


def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def strength(sh, m, kind, spec={}):
    """0: goes with the chest, 1: with the skull. Between them the neck's own skin, stretched evenly along the surface"""
    P, n, mid, k = sh.P, len(sh.P), m['E'][0], m['k']; up, lo = np.interp(P[:, 2], *m['up'].T), np.interp(P[:, 2], *m['lo'].T); x = np.abs(P[:, 0] - mid); raw = np.clip((P[:, 1] - lo) / (up - lo), 0, 1) * (1 - ease((x - .08 * k) / (.06 * k)))
    head = (P[:, 1] > up) & (kind != CLOTH) & ((x < .13 * k) | (P[:, 1] > m['c7'][1] + .045 * k)); s = np.full(n, np.nan); s[raw <= 0] = 0; c = kind == CLOTH; s[c] = spec.get('cloth', .24) * raw[c]
    h = kind == HAIR; s[h] = 1 - .88 * ease((m['chin'] - .01 - P[h, 1]) / (.20 * k)); s[head] = 1                # long hair lies on the back: the lower, the less it turns
    f, h = np.where(np.isnan(s))[0], np.where(~np.isnan(s))[0]; e, w = sh.E, 1 / np.maximum(sh.L, 1e-4); A = sparse.coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr(); dg = np.asarray(A.sum(1)).ravel() + 1e-9
    if len(f): pull = 1e-3 * dg[f]; s[f] = spsolve((sparse.diags(dg[f] + pull) - A[f][:, f]).tocsc(), A[f][:, h] @ s[h] + pull * raw[f])
    return s


def deal(s):
    W = np.zeros((len(s), 6)); f = np.interp(s, KNOTS, range(6)); i = np.floor(f).astype(int).clip(0, 4); n = np.arange(len(s)); W[n, i] = 1 - (f - i); W[n, i + 1] += f - i; return W


def strays(sh, m, kind):
    """rods and splinters that stand off a bare throat go back into it. Moves points of the figure; says how many"""
    P, k = sh.P, m['k']; a, b = m['chain'][0], m['chain'][3]; u = (b - a) / np.linalg.norm(b - a); h = (P - a) @ u; r = P - a - h[:, None] * u; q = np.linalg.norm(r, axis=1); t = np.arctan2(r[:, 0], r[:, 2]); z = np.interp(P[:, 2], *m['up'].T)
    near = np.where((np.abs(t) < 1.5) & (P[:, 1] < z - .002) & (h > -.03 * k) & (q < .16 * k))[0]; sk = near[(kind[near] == SKIN)]
    if len(sk) < 200: return 0
    X = np.c_[t[sk] * .06, h[sk]]; tree = cKDTree(X); ask = np.c_[t[near] * .06, h[near]]; d, i = tree.query(ask, k=min(260, len(sk)), distance_upper_bound=.020 * k); have = np.isfinite(d).sum(1) > 25; Q = np.where(np.isfinite(d), np.r_[q[sk], np.nan][np.minimum(i, len(sk))], np.nan); base = np.full(len(near), np.inf)
    if have.any(): base[have] = np.nanpercentile(Q[have], 25, axis=1)
    off = np.zeros(len(P), bool); off[near[q[near] > base + .0045]] = True; e = sh.E; same = off[e[:, 0]] & off[e[:, 1]]; c = connected_components(sparse.coo_matrix((np.ones(same.sum()), e[same].T), shape=(len(P),) * 2), directed=False)[1]; edge = off[e[:, 0]] != off[e[:, 1]]; i, o = np.where(off[e[edge, 0]], e[edge, 0], e[edge, 1]), np.where(off[e[edge, 0]], e[edge, 1], e[edge, 0])
    rim = np.bincount(c[i], minlength=c.max() + 1); bare = np.bincount(c[i], kind[o] == SKIN, minlength=c.max() + 1); size = np.bincount(c[off], minlength=c.max() + 1); wide = np.array([np.ptp(P[(c == j) & off], 0)[0] if 0 < size[j] < 900 else 9 for j in range(c.max() + 1)]) if off.any() else []
    take = off & (rim[c] > 0) & (bare[c] > .8 * rim[c]) & (size[c] < 900) & (np.asarray(wide)[c] < .02 * k)
    j = {v: n for n, v in enumerate(near)}
    for v in np.where(take)[0]: w = base[j[v]] - .002; sh.P[v] = a + h[v] * u + r[v] / q[v] * w
    if take.any():
        for nm, p, o, c_ in sh.parts:
            x = sh.inv[o:o + c_]; hit = take[x]
            if hit.any(): V = sh.g.get(p['attributes']['POSITION']); V[hit] = sh.P[x[hit]]; sh.g.put(V.astype('f'), 'VEC3', 34962, p['attributes']['POSITION'])
        kind[take] = SKIN
    return int(take.sum())


def hem(sh, q, o, c, kind, s):
    """a collar ends in an edge of its own: wherever cloth meets skin or hair, the last four millimetres are cut off and only they stretch. Gives a figure's lists back, longer"""
    g = sh.g; A = q['attributes']; F = g.get(q['indices']).reshape(-1, 3).astype(int); own = sh.inv[o:o + c]; cl = kind[own] == CLOTH; n = cl[F].sum(1); k = np.where((n == 1) | (n == 2))[0]; keep = np.delete(F, k, 0); V = {a: g.get(A[a]) for a in A}; P = sh.P[own]; new = {}; add = {a: [] for a in A}; f2 = []; S = list(s[own]); K = list(kind[own]); at = [len(own)]; W = list(own)
    def cut(i, j):                                                         # i is cloth, j is not
        if (i, j) in new: return new[i, j]
        L = np.linalg.norm(P[i] - P[j]); u = 1 - min(.8, .004 / max(L, 1e-6))
        for a in A: x, y = V[a][i], V[a][j]; add[a].append(x if a in ('JOINTS_0', 'WEIGHTS_0') else x + (y - x) * u)
        S.append(S[i]); K.append(CLOTH); W.append(own[i]); new[i, j] = at[0]; at[0] += 1; return new[i, j]
    for t in F[k]:
        c_ = cl[t]; r = int(np.argmax(c_) if c_.sum() == 1 else np.argmin(c_)); x, y, z = t[r], t[(r + 1) % 3], t[(r + 2) % 3]       # x stands alone
        if c_.sum() == 1: a, b = cut(x, y), cut(x, z); f2 += [(x, a, b), (a, y, z), (a, z, b)]
        else: a, b = cut(y, x), cut(z, x); f2 += [(x, a, b), (a, y, z), (a, z, b)]
    if add['POSITION']: V = {a: np.r_[V[a], np.array(add[a]).astype(V[a].dtype)] for a in A}
    return V, np.r_[keep, np.array(f2, int).reshape(-1, 3)], np.array(S), np.array(K), np.array(W)


def patch(uv, lab, neck):
    """where in a painting there is a bit of plain skin: (middle, half its width in dots)"""
    h, w = lab.shape[:2]
    if not len(neck): return (0, (0, 0), 1)
    ref = np.median(lab[(uv[neck, 1] * h).astype(int) % h, (uv[neck, 0] * w).astype(int) % w], 0); best = (1e9, None, 0)
    for r in (max(6, w // 80), max(4, w // 140), 3):
        for v in neck[::max(1, len(neck) // 700)]:
            a, b = int(uv[v, 1] * h), int(uv[v, 0] * w); p = lab[a - r:a + r + 1, b - r:b + r + 1]
            if a < r or b < r or p.shape[:2] != (2 * r + 1, 2 * r + 1): continue
            t = np.abs(p - ref).max(2).mean() + 2 * p.std((0, 1)).max()
            if t < best[0]: best = (t, (b / w, a / h), r)
        if best[0] < 22: break
    if best[1] is None: best = (0, (0, 0), 1)
    return best


def bare_face(sh, m, s):
    """the face was laid over a head that wore a collar, so its lower edge has collar paint on it. Below the jaw it gets plain skin too"""
    g, k, body = sh.g, m['k'], next((q.get('material') for n, q, o, c in sh.parts if n == 'Body'), None); part = next(((q, o, c) for n, q, o, c in sh.parts if n == 'Face' and q.get('material') == body), None)
    if part is None: return 0
    q, o, c = part; A = q['attributes']; P, uv = g.get(A['POSITION']).astype(float), g.get(A['TEXCOORD_0']); F = g.get(q['indices']).reshape(-1, 3).astype(int); own = sh.inv[o:o + c]; lab = cv2.cvtColor(paint(g, q['material']), cv2.COLOR_BGR2LAB).astype('f'); h, w = lab.shape[:2]; at = lambda u: lab[(u[:, 1] * h).astype(int) % h, (u[:, 0] * w).astype(int) % w]
    line = np.interp(P[:, 2], *m['up'].T); low = P[:, 1] < line + .004 * k; neck = np.where((sh.like[own, 0] < 9) & (P[:, 1] < m['chin'] + .03 * k) & (np.abs(P[:, 0] - m['E'][0]) < .075 * k))[0]
    if len(neck) < 20: return 0
    ref = np.median(at(uv[neck]), 0); far = lambda u: np.linalg.norm((at(u) - ref) * [.45, 1.3, 1.3], axis=1); d = np.max([far(uv[F].mean(1))] + [far(uv[F[:, i]]) for i in range(3)], 0); t = ((P[:, 1] - m['c7'][1]) / (m['ao'][1] - m['c7'][1]))[:, None]; off = P - (m['c7'] + (m['ao'] - m['c7']) * t); inside = np.hypot(off[:, 0], off[:, 2]) < np.where(off[:, 2] > .03 * k, .095, .072) * k; hit = np.where(low[F].all(1) & inside[F].all(1) & (d > 15))[0]; best = patch(uv, lab, neck)
    if not len(hit) or best[1] is None: return 0
    f = F[hit].ravel(); X = P[f] - P[f].mean(0); size = np.abs(X[:, :2]).max() + 1e-6; r = best[2] * .85; new = np.stack([best[1][0] + X[:, 0] / size * r / w, best[1][1] - X[:, 1] / size * r / h], 1).astype('f'); n = len(P); T = {2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}
    for name in list(A):
        V = g.get(A[name]); V = np.r_[V, new if name == 'TEXCOORD_0' else V[f]].astype(V.dtype); A[name] = g.put(V, T[V.shape[1]], 34962)
        if name == 'POSITION': g.J['accessors'][A[name]].update(min=V.min(0).tolist(), max=V.max(0).tolist())
    for t in q.get('targets', []):                                             # what the face does when it talks, for the new points too
        for name in list(t):
            c_ = g.J['accessors'][t[name]]
            V = np.zeros((n, 3), 'f') if 'bufferView' not in c_ else g.get(t[name]); z = c_.get('sparse')
            if z:                                                              # only the points that move are written down
                def few(v, d, m_): b = g.J['bufferViews'][v['bufferView']]; a = b.get('byteOffset', 0) + v.get('byteOffset', 0); return np.frombuffer(bytes(g.B[a:a + z['count'] * m_ * np.dtype(d).itemsize]), d)
                V[few(z['indices'], TY[z['indices']['componentType']], 1).astype(int)] = few(z['values'], 'f', 3).reshape(-1, 3)
            V = np.r_[V, V[f]].astype(V.dtype); t[name] = g.put(V, T[V.shape[1]], 34962)
            if name == 'POSITION': g.J['accessors'][t[name]].update(min=V.min(0).tolist(), max=V.max(0).tolist())
    F[hit] = np.arange(n, n + len(f)).reshape(-1, 3); q['indices'] = g.put(F.astype('I').reshape(-1, 1), 'SCALAR', 34963); return len(hit)


def core(sh, m, kind, s):
    """a plain neck inside the neck, a few millimetres under the skin, that bends as the skin does. Where collar, face and neck come apart one sees neck, not through him"""
    g, k = sh.g, m['k']; q = next((q for n, q, o, c in sh.parts if n == 'Body'), None); a, b = m['c7'], m['ao']; mid = m['E'][0]
    ys = np.linspace(a[1] - .035 * k, b[1] - .035 * k, 15); n = 40; th = np.arange(n) * 2 * np.pi / n; ax = lambda y: a + (b - a) * np.reshape((y - a[1]) / (b[1] - a[1]), (-1, 1)); C = ax(sh.P[:, 1]); d = sh.P - C; R = np.hypot(d[:, 0], d[:, 2]); T = np.arctan2(d[:, 0], d[:, 2]) % (2 * np.pi); tight = (R < .10 * k) & (R > .02 * k); near = (kind != CLOTH) & tight; wear = np.full((15, len(th)), np.nan); fur = np.zeros((15, len(th)), bool)
    r, u = np.full((15, n), np.nan), np.full((15, n), np.nan)
    for i, y in enumerate(ys):
        slab = np.abs(sh.P[:, 1] - y) < .009 * k; z = np.where(near & slab)[0]; z2 = np.where((kind == CLOTH) & tight & slab)[0]
        for j in range(n):
            e = z2[np.abs((T[z2] - th[j] + np.pi) % (2 * np.pi) - np.pi) < .14]
            if len(e): wear[i, j] = np.percentile(R[e], 5)
            e = np.where(slab & (kind != CLOTH) & (R < .16 * k) & (np.abs((T - th[j] + np.pi) % (2 * np.pi) - np.pi) < .14))[0]; fur[i, j] = len(e) > 0 and (kind[e] == HAIR).mean() > .5
            e = z[np.abs((T[z] - th[j] + np.pi) % (2 * np.pi) - np.pi) < .14]
            if len(e) >= 3: r[i, j] = np.percentile(R[e], 15); u[i, j] = np.median(s[e][R[e] < r[i, j] + .008])
    if np.isfinite(r).mean() < .08: return 0
    skin = [(q_, o, c) for nm, q_, o, c in sh.parts if q_.get('material') == q.get('material')]; best = None; lab = cv2.cvtColor(paint(g, q.get('material', 0)), cv2.COLOR_BGR2LAB).astype('f'); h, w = lab.shape[:2]
    for q_, o, c in skin[::-1]:
        i_ = sh.inv[o:o + c]; e = np.where((sh.like[i_, 0] < 9) & (kind[i_] == SKIN) & (sh.P[i_, 1] < m['chin'] + .03 * k) & (sh.P[i_, 1] > a[1] - .02) & (np.abs(sh.P[i_, 0] - mid) < .09 * k))[0]
        if len(e) > 20 and best is None: best = patch(g.get(q_['attributes']['TEXCOORD_0'])[:c], lab, e)
    if best is None or best[1] is None: return 0
    lin = np.clip((ys - ys[0]) / (ys[-1] - ys[0]), 0, 1)[:, None] * np.ones(n); gap = np.isnan(r); I, J_ = np.where(~gap); tree = cKDTree(np.c_[I, 1.0 * J_].repeat(3, 0) + np.tile([[0, 0], [0, n], [0, -n]], (len(I), 1))); _, w3 = tree.query(np.c_[np.where(gap)], k=4)
    r[gap] = np.fmin(r[I[w3 // 3], J_[w3 // 3]].min(1), wear[gap] - .002 * k); u[gap] = .5 * lin[gap] + .5 * u[I[w3 // 3], J_[w3 // 3]].mean(1)
    pad = lambda x: np.pad(np.pad(x, ((0, 0), (3, 3)), 'wrap'), ((3, 3), (0, 0)), 'edge'); low = cv2.erode(pad(r).astype('f'), np.ones((3, 3))); r = np.minimum(cv2.GaussianBlur(low, (5, 5), 1.1)[3:-3, 3:-3], r); bare = r - .0015 * k; r = r - .005 * k; r = r.clip(.012 * k, .062 * k); u = cv2.GaussianBlur(pad(u).astype('f'), (5, 5), 1.1)[3:-3, 3:-3].clip(0, 1)
    for nm, q_, o, c in sh.parts:                                              # cloth that was sculpted into the neck shows as soon as he turns: it goes
        if nm != 'Body': continue
        F_ = g.get(q_['indices']).reshape(-1, 3).astype(int); Y = g.get(q_['attributes']['POSITION']).astype(float); e = Y - ax(Y[:, 1]); t = np.arctan2(e[:, 0], e[:, 2]) % (2 * np.pi); i = np.interp(Y[:, 1], ys, np.arange(15)); wide = map_coordinates(np.c_[bare, bare[:, :1]], [i, t / (2 * np.pi) * n], order=1)
        cl = np.zeros(len(Y), bool); cl[:c] = kind[sh.inv[o:o + c]] == CLOTH; into = cl & (np.hypot(e[:, 0], e[:, 2]) < wide) & (Y[:, 1] > ys[2]) & (Y[:, 1] < ys[-1]); out = into[F_].all(1)
        if out.any() and not out.all(): q_['indices'] = g.put(F_[~out].astype('I').reshape(-1, 1), 'SCALAR', 34963); m['sunk'] = m.get('sunk', 0) + int(out.sum())
    D = np.stack([np.sin(th), 0 * th, np.cos(th)], 1); X = (ax(ys)[:, None] + r[..., None] * D[None]).reshape(-1, 3); N = np.tile(D, (15, 1)); i, j = np.mgrid[:14, :n]; v = lambda i, j: (i * n + j % n).ravel(); F = np.r_[np.c_[v(i, j), v(i, j + 1), v(i + 1, j)], np.c_[v(i, j + 1), v(i + 1, j + 1), v(i + 1, j)]]
    F = F[~fur.ravel()[F].any(1)]                                              # behind hanging hair it is dark, not bare
    if not len(F): return 0
    A = q['attributes']; W = np.zeros((len(X), len(g.names)), 'f'); K = deal(np.where(X[:, 1] > np.interp(X[:, 2], *m['up'].T), 1, u.ravel())); W[:, g.id['chest']] = K[:, 0]
    for e, nm in enumerate(NEW + ['head']): W[:, g.id[nm]] = K[:, e + 1]
    top = np.argsort(-W, 1)[:, :4]; tw = np.take_along_axis(W, top, 1); tw /= tw.sum(1, keepdims=True); old = len(g.get(A['POSITION'])); rr = best[2] * .8; uv = np.c_[best[1][0] + rr / w * np.sin(np.tile(th, 15)), best[1][1] + rr / h * np.repeat(np.linspace(-1, 1, 15), n)]; T_ = {2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}; add = dict(POSITION=X, NORMAL=N, TEXCOORD_0=uv, JOINTS_0=top, WEIGHTS_0=tw)
    for name in list(A):
        V = g.get(A[name]); one = add.get(name); one = np.repeat(V[:1], len(X), 0) if one is None else one; V = np.r_[V, one.astype(V.dtype)]; A[name] = g.put(V, T_[V.shape[1]], 34962)
        if name == 'POSITION': g.J['accessors'][A[name]].update(min=V.min(0).tolist(), max=V.max(0).tolist())
    q['indices'] = g.put(np.r_[g.get(q['indices']).reshape(-1, 3), F + old].astype('I').reshape(-1, 1), 'SCALAR', 34963); return len(F)


def bare_skin(sh, m, kind, s):
    """what opens between collar and hair when a head goes down is neck: those stretched pieces get plain skin, so no collar is smeared along them"""
    g = sh.g; k = m['k']; body = next(((q, o, c) for n, q, o, c in sh.parts if n == 'Body'), None)
    if body is None: return 0
    q, o, c = body; A = q['attributes']; V, F, S_, K_, W_ = hem(sh, q, o, c, kind, s); X = V['POSITION'][F].astype(float); S = S_[F]; L = np.maximum.reduce([np.linalg.norm(X[:, a] - X[:, b], axis=1) for a, b in ((0, 1), (1, 2), (2, 0))]); strain = np.ptp(S, axis=1) / np.maximum(L, 1e-4); C = sh.lab[W_[F]]; mixed = np.ptp(C, axis=1).max(1) > 9
    like = sh.like[W_[F]].mean(1); odd = (K_[F] != CLOTH).all(1) & (like[:, 2] + 7 < like[:, :2].min(1)) & (S.max(1) > .3) & ((X[:, :, 2].max(1) < m['ao'][2]) | (X[:, :, 2].max(1) < m['ao'][2] + .045 * k) & (np.abs(X[:, :, 0] - m['E'][0]).min(1) > .025 * k) & (X[:, :, 1] < np.interp(X[:, :, 2], *m['up'].T) - .006 * k).all(1)) & (X[:, :, 1].max(1) < m['ao'][1] - .015 * k) & (np.linalg.norm((X.mean(1) - m['chain'][1] - (m['ao'] - m['c7']) * ((X.mean(1)[:, 1] - m['chain'][1][1]) / (m['ao'][1] - m['c7'][1]))[:, None])[:, [0, 2]], axis=1) < .066 * k)      # collar paint on what is neck
    odd |= (K_[F] == HAIR).all(1) & (like[:, 1] > 13) & (like[:, 2] > 12) & (X[:, :, 1].max(1) < m['ao'][1] - .01 * k) & (X[:, :, 1].min(1) > m['c7'][1]) & (np.hypot(X[:, :, 0] - m['E'][0], X[:, :, 2] - m['ao'][2] + .02 * k).max(1) < .085 * k) & (m.get('long', 0) < 200)      # the inside of a collar, stuck under short hair
    hit = np.where((odd | (strain > 26 / k) & (np.ptp(S, axis=1) > .06) & (mixed | (K_[F] != SKIN).any(1))) & (X[:, :, 1].max(1) < m['E'][1]))[0]
    for name in A: A[name] = g.put(V[name], {2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}[V[name].shape[1]], 34962, A[name])
    q['indices'] = g.put(F.astype('I').reshape(-1, 1), 'SCALAR', 34963)
    if not len(hit): return 0
    uv = g.get(A['TEXCOORD_0']); im = paint(g, q.get('material', 0)); h, w = im.shape[:2]; lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype('f'); x = np.abs(sh.P[:, 0] - m['E'][0]); own = W_; neck = np.where((K_ == SKIN) & (kind[own] == SKIN) & (s[own] > .3) & (sh.P[own, 1] < m['chin'] + .03) & (sh.P[own, 1] > m['c7'][1]) & (x[own] < .09 * k) & (sh.like[own, 0] < 9))[0]
    fur = (K_[F[hit]] == HAIR).any(1) & ((S[hit].min(1) < .02) | (np.abs(X[hit].mean(1)[:, 0] - m['E'][0]) > .075 * k) | (X[hit].mean(1)[:, 2] < m['ao'][2] - .07 * k)); hairy = np.where((K_ == HAIR) & (sh.like[own, 1] < 8) & (sh.P[own, 1] < m['E'][1]))[0]      # under long hair it is dark with hair
    if len(hairy) < 50 or not m.get('long'): fur[:] = False
    spot = None
    if len(neck) < 20:                                                         # no bare neck on the body itself: the face shares its painting
        f_ = next(((a, b, d) for n, a, b, d in sh.parts if n == 'Face' and a.get('material') == q.get('material')), None)
        if f_: u_ = g.get(f_[0]['attributes']['TEXCOORD_0']); i_ = sh.inv[f_[1]:f_[1] + f_[2]]; c_ = np.where((sh.like[i_, 0] < 9) & (sh.P[i_, 1] < m['chin'] + .03 * k))[0]; spot = patch(u_[:f_[2]], lab, c_) if len(c_) > 20 else None
    if not len(neck) and spot is None:
        if not fur.any(): return 0
        hit, fur = hit[fur], fur[fur]
    best = spot or patch(uv, lab, neck)
    r = best[2] * .85; P = X[hit].reshape(-1, 3); m0 = P - P.mean(0); size = np.abs(m0[:, :2]).max() + 1e-6; new = np.stack([best[1][0] + m0[:, 0] / size * r / w, best[1][1] - m0[:, 1] / size * r / h], 1).astype('f'); z = np.repeat(fur, 3)
    if fur.any(): new[z] = lay(P[z], *plain(g, q, uv, hairy))
    f = F[hit].ravel(); n = len(uv)
    for name in list(A):
        V = g.get(A[name]); add = new if name == 'TEXCOORD_0' else V[f]
        if name == 'NORMAL':                                                   # they are lit as the round neck they stand for, not as the ledge of a collar
            a, b = m['c7'], m['ao']; t = ((P[:, 1] - a[1]) / (b[1] - a[1]))[:, None]; N = P - (a + (b - a) * t); N[:, 1] = 0; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6); add = np.where(z[:, None], add, N)
        V = np.r_[V, add].astype(V.dtype); A[name] = g.put(V, {2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}[V.shape[1]], 34962)
        if name == 'POSITION': g.J['accessors'][A[name]].update(min=V.min(0).tolist(), max=V.max(0).tolist())
    F[hit] = np.arange(n, n + len(f)).reshape(-1, 3); q['indices'] = g.put(F.astype('I').reshape(-1, 1), 'SCALAR', 34963); return len(hit)


# who holds a point of the arm, by how far along it lies: joints as in soft_joints.py (0 the shoulder, 1 the elbow), and centimetres past them
ARM = [('delt', 0, -1), ('deltb', 0, 3), ('arma', 0, 8), ('armb', .6, 0), ('arm', 1, -6), ('elba', 1, -2.6), ('elbb', 1, 0), ('elbc', 1, 2.6), ('fore', 1, 6)]


def normals(sh):
    T = sh.P[sh.F]; N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); V = np.zeros_like(sh.P)
    for i in range(3): np.add.at(V, sh.F[:, i], N)
    return V / np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-12)


def armness(sh, side):
    """0: the trunk's, 1: the arm's. A waistcoat's side looks at the arm, a sleeve's inside looks at the trunk, and there is a groove between them: that tells them apart where they touch"""
    g, P, n, e = sh.g, sh.P, len(sh.P), sh.E; S, E = (g.at[g.id[b + side]] for b in ('arm', 'fore')); x = 1 if side == '_l' else -1; ln = np.linalg.norm(E - S); k = ln / .305; N = sh.N; mid = (g.at[g.id['arm_l']] + g.at[g.id['arm_r']]) / 2
    ln_ = [g.at[g.id[b + side]] for b in ('arm', 'fore', 'hand', 'fing2')]; t, r, off = np.zeros(n), np.full(n, 9.), np.zeros((n, 3)); far = 0
    for i, (p0, p1) in enumerate(zip(ln_[:-1], ln_[1:])):                     # how far down the arm a point lies, and which way off it
        L = np.linalg.norm(p1 - p0); v = (P - p0) @ (p1 - p0) / L; w = np.clip(v, -.01 if i == 0 else 0, L + (9 if i == 2 else 0)); o = P - p0 - (w / L)[:, None] * (p1 - p0); q = np.linalg.norm(o, axis=1); z = q < r; t[z], r[z], off[z] = (far + (v if i == 0 else w))[z], q[z], o[z]; far += L
    out = (off * N).sum(1) / np.maximum(r, 1e-6); trunk = P - np.c_[np.full(n, mid[0]), P[:, 1], np.full(n, mid[2])]; face = (trunk * N).sum(1) / np.maximum(np.linalg.norm(trunk, axis=1), 1e-6); inn = (P[:, 0] - S[0]) * x; was = sh.arm[side]
    # below the armpit it is one or the other: whichever is nearer along the surface, a groove or a change of cloth being far to cross
    d = P[e[:, 0]] - P[e[:, 1]]; bend = ((N[e[:, 0]] - N[e[:, 1]]) * d).sum(1) / np.maximum(sh.L, 1e-6); jump = np.linalg.norm((sh.lab[e[:, 0]] - sh.lab[e[:, 1]]) * [.6, 1.2, 1.2], axis=1); cost = sh.L * (1 + 25 * np.clip(-bend, 0, 1) + (jump / 14) ** 2) + 1e-6; G = sparse.coo_matrix((np.r_[cost, cost], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr()
    sh.reach = ln + .95 * np.linalg.norm(ln_[2] - ln_[1])
    sure = (t > .09 * k) & (was > .6) & (out > .35) & (r < .085 * k) & ((inn > .01 * k) | (t > ln)); body = (was < .02) & (inn < -.03 * k) & (t < 1.3 * ln) | (out < -.5) & (face > .5) & (t > .05 * k) | (was < .002) & (r > .12 * k)
    own = (t > ln) & (was > .6) & (r < .07 * k); body &= ~own; sure |= own & (was > .95) & (out > -.2)
    own = (was > .9) & (((t > 1.05 * ln) & (r < .06 * k)) | ((t > .6 * ln) & (r < .045 * k))); body &= ~own; sure |= own                    # skin this close around the bones of an arm is the arm's, whichever way it looks
    a = np.full(n, np.nan)
    if sure.any():
        dist = [dijkstra(G, directed=False, indices=np.where(z)[0], min_only=True) for z in (sure, body & ~sure)]; low = t > sh.cut * k; dist = [np.minimum(x, 1e6) for x in dist]; u = np.clip((dist[1] - dist[0]) / np.maximum(dist[1] + dist[0], 1e-6), -.6, .6); u = np.nan_to_num(u); B = sparse.coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr(); B = sparse.diags(1 / np.maximum(np.asarray(B.sum(1)).ravel(), 1)) @ B
        for _ in range(14): u = .4 * u + .6 * (B @ u)
        for v in (True, False):                                                # an island of the one in the other is no border
            z = np.where(((u > 0) == v) & (t > .5 * sh.cut * k) & (t < sh.reach))[0]
            if len(z) < 2: continue
            m, c = connected_components(B[z][:, z], directed=False); size = np.bincount(c); seeds = np.bincount(c, (sure if v else body & ~sure)[z].astype(float)); w = z[(size[c] < .25 * size.max()) & (seeds[c] < .3 * size[c])]; u[w] = np.where(v, -.02, .02)
        sh.border = u; a[low] = (u > 0)[low]
    a[t > sh.reach] = (was > .5)[t > sh.reach]; up = ~(t > sh.cut * k); a[up & (inn < -.075 * k)] = 0; a[up & (out < -.25) & (face > .2) & (t > .05 * k)] = 0; a[up & (inn > .035 * k) & (r < .12 * k)] = 1; a[up & (was < 1e-3) & (inn < -.05 * k)] = 0
    sh.stray = 0
    if side != g.holds and not getattr(g, 'forced', {}).get(side):             # what hung beside the arm and is not the arm's: a strap, the coat's hem at the wrist
        z = np.where((np.nan_to_num(a) > .5) & (t > .5 * sh.cut * k))[0]; c = connected_components(sparse.coo_matrix((np.ones(len(e)), e.T), shape=(n, n)).tocsr()[z][:, z], directed=False)[1]; near = np.full(c.max() + 1, 9.) if len(z) else np.zeros(1); np.minimum.at(near, c, r[z]); size = np.bincount(c); w = z[(near[c] > .075 * k) & (size[c] < .3 * size.max())]; a[w] = 0; sh.stray = len(w)
        w0, w1 = ln + .7 * np.linalg.norm(ln_[2] - ln_[1]), ln + np.linalg.norm(ln_[2] - ln_[1]); cuff = (t > w0) & (t < w1 - .02) & (off[:, 0] * x > .5 * r) & (was > .6) & (r < .12 * k); palm = (t > w1 + .05) & (was > .9) & (r < .05 * k)
        if cuff.sum() > 30 and palm.sum() > 30:                                # a hem runs across the arm; what a hand holds runs along it and stays
            q = np.linalg.norm((sh.lab - np.median(sh.lab[palm], 0)) * [.45, 1.3, 1.3], axis=1); u_ = np.percentile(r[cuff], 75); w = np.where((np.nan_to_num(a) > .5) & (t > w0) & (t < w1 + .12) & (r > 1.5 * u_ + .008) & (q > 18))[0]
            if len(w) > 40 and r[w].max() > .10 * k and np.ptp(np.percentile(t[w], [10, 90])) < .03: a[w] = 0; sh.stray += len(w)
    for p_, v in getattr(g, 'forced', {}).get(side, []):
        i = cKDTree(P).query(p_)[1]; a[i] = v
    if getattr(g, 'forced', {}).get(side):
        for _ in range(4):                                                     # no piece hangs between the two
            T = sh.F[(t[sh.F].min(1) > .8 * sh.cut * k) & (np.ptp(np.nan_to_num(a[sh.F], nan=.5), 1) > .6)]; m = np.median(a[T], 1); a[T.ravel()] = np.repeat(m, 3)
    f, h = np.where(np.isnan(a))[0], np.where(~np.isnan(a))[0]; w = 1 / np.maximum(sh.L, 1e-4); A = sparse.coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr(); dg = np.asarray(A.sum(1)).ravel() + 1e-9; pull = 1e-3 * dg[f]
    if len(f): a[f] = spsolve((sparse.diags(dg[f] + pull) - A[f][:, f]).tocsc(), A[f][:, h] @ a[h] + pull * np.clip(was[f], 0, 1))
    return np.clip(a, 0, 1), np.clip(t, 0, None), k


def plain(g, q, uv, where, wide=None):
    """a quiet spot of the painting among these points: its middle and how far it is quiet, for what needs paint and has none"""
    im = paint(g, q.get('material', 0)); h, w = im.shape[:2]; lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype('f'); ref = np.median(lab[(uv[where, 1] * h).astype(int) % h, (uv[where, 0] * w).astype(int) % w], 0); best = (1e9, uv[where[0]].astype(float), 1)
    for r in (max(6, w // 80), max(4, w // 140), 3):
        for v in where[::max(1, len(where) // 700)]:
            a, b = int(uv[v, 1] * h), int(uv[v, 0] * w); p = lab[a - r:a + r + 1, b - r:b + r + 1]
            if a < r or b < r or p.shape[:2] != (2 * r + 1, 2 * r + 1): continue
            t = np.abs(p - ref).max(2).mean() + 2 * p.std((0, 1)).max()
            if t < best[0]: best = (t, np.array([b / w, a / h]), r)
        if best[0] < 22: break
    return best[1], best[2] * .85 / np.array([w, h])


def lay(P, mid, r):
    m = P - P.mean(0); return (mid + m[:, :2] * [1, -1] / (np.abs(m[:, :2]).max() + 1e-6) * r).astype('f')


def ears(P):
    """a bent rim in space, filled with triangles: laid flat, then the best corner is cut off until none is left"""
    c = P - P.mean(0); U = np.linalg.svd(c, full_matrices=False)[2][:2]; q = c @ U.T; area = .5 * (q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum(); q = q if area > 0 else q * [1, -1]; L = list(range(len(P))); T = []
    x = lambda a, b, c_: (q[b, 0] - q[a, 0]) * (q[c_, 1] - q[a, 1]) - (q[b, 1] - q[a, 1]) * (q[c_, 0] - q[a, 0])
    while len(L) > 3:
        best = (-1e9, 0)
        for i in range(len(L)):
            a, b, c_ = L[i - 1], L[i], L[(i + 1) % len(L)]; s = x(a, b, c_); l = max(np.sum((q[a] - q[c_]) ** 2), np.sum((q[a] - q[b]) ** 2), np.sum((q[b] - q[c_]) ** 2)) + 1e-12; good = s / l
            if s > 0:
                o = np.array([v for v in L if v not in (a, b, c_)]); w = [(q[v1, 0] - q[v0, 0]) * (q[o, 1] - q[v0, 1]) - (q[v1, 1] - q[v0, 1]) * (q[o, 0] - q[v0, 0]) for v0, v1 in ((a, b), (b, c_), (c_, a))]
                if ((w[0] > 1e-12) & (w[1] > 1e-12) & (w[2] > 1e-12)).any(): good -= 5
            else: good -= 10
            if good > best[0]: best = (good, i)
        i = best[1]; T.append((L[i - 1], L[i], L[(i + 1) % len(L)])); L.pop(i)
    return T + [tuple(L)] if len(L) == 3 else T


def dome(R, high, core, end=None, fine=3):
    """a rounded lid over a rim: filled, made finer, and raised in the middle, away from the core of the limb"""
    P, T = list(np.asarray(R, float)), [tuple(int(v) for v in t) for t in ears(R)]
    for _ in range(fine):
        mid, T2 = {}, []
        def m(a, b):
            key = (min(a, b), max(a, b))
            if key not in mid: mid[key] = len(P); P.append((P[a] + P[b]) / 2)
            return mid[key]
        for a, b, c in T: x, y, z = m(a, b), m(b, c), m(c, a); T2 += [(a, x, z), (x, b, y), (z, y, c), (x, y, z)]
        T = T2
    P, T = np.array(P), np.array(T); n = len(P); e = np.sort(np.r_[T[:, :2], T[:, 1:], T[:, [2, 0]]], 1); e, c = np.unique(e, axis=0, return_counts=True); edge = np.zeros(n, bool); edge[e[c == 1]] = True; w = np.ones(len(e)); A = sparse.coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr(); L = sparse.diags(np.asarray(A.sum(1)).ravel()) - A; f = ~edge
    F = P - P.mean(0); s, N = np.linalg.svd(np.asarray(R) - np.mean(R, 0), full_matrices=False)[1:]; N = N[2]; o = P.mean(0) - core
    if end is not None: v = (end - core) / np.linalg.norm(end - core); o = o - (o @ v) * v
    N = N if N @ o > 0 else -N
    if f.any():
        K = L[f][:, f].tocsc(); P[f] = spsolve(K, -L[f][:, edge] @ P[edge]); h = spsolve(K, np.ones(f.sum())); wide = np.sort(np.ptp((R - np.mean(R, 0)) @ np.linalg.svd(np.asarray(R) - np.mean(R, 0), full_matrices=False)[2].T, axis=0))[1]; P[f] += N * (np.clip(h / h.max(), 0, 1) ** (.5 if high > 0 else 1) * np.clip(high * wide, -.012, .03))[:, None]
    q = P[T]; M = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); T, M = (T[:, ::-1], -M) if (M @ N).sum() < 0 else (T, M); V = np.zeros_like(P)
    for i in range(3): np.add.at(V, T[:, i], M)
    return P, T, V / np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-12)


def rims(F):
    """the open edges of a skin, one ring after another"""
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); S = set(map(tuple, e.tolist())); nx = {}; out = []
    for a, b in S:
        if (b, a) not in S: nx.setdefault(b, []).append(a)
    while nx:
        x = next(iter(nx)); L = [x]
        while L[-1] in nx:
            y = nx[L[-1]].pop()
            if not nx[L[-1]]: del nx[L[-1]]
            if y == x: break
            if y in L: i = L.index(y); out.append(L[i:]); L = L[:i + 1]; continue      # a ring that touches itself is two
            L.append(y)
        out.append(L)
    return [L for L in out if len(L) > 2]


def holes(g):
    """a sculpted figure is whole; where an earlier step cut a hand off a coat and left a hole, it is closed again, in the cloth's own colour. The opening for the face stays"""
    done = 0
    for name, q in list(g.prims()):
        if name != 'Body': continue
        sh = Shell(g); _, _, o, c = next(x for x in sh.parts if x[1] is q); A = q['attributes']; F0 = g.get(q['indices']).reshape(-1, 3).astype(int); I = sh.inv[F0 + o]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 2] != I[:, 0])]; V = {n: g.get(A[n]) for n in A}; first = np.zeros(len(sh.P), int); first[sh.inv[o:o + c]] = np.arange(c); new = {n: [] for n in A}; tri = []; count = c; faces = sh.P[sh.face]
        all_ = rims(I); near_ = [L for L in all_ if len(faces) and len(L) > 20 and np.linalg.norm(faces.mean(0) - sh.P[L].mean(0)) < .12]; W_ = g.full(q); leg = [[i for n, i in g.id.items() if n.endswith(s) and n.startswith(('thigh', 'shin', 'foot', 'toe', 'kne'))] for s in ('_l', '_r')] if 'shin_l' in g.id else None; mask = max(near_, key=lambda L: np.ptp(sh.P[L], 0).sum(), default=None)
        for L in all_:
            R = sh.P[L]
            if L is mask or (L in near_ and np.ptp(R, 0).max() > .1): continue
            f_ = first[np.array(L)]
            if leg and all((W_[f_][:, x].sum(1) > .5).any() for x in leg) and R[:, 1].max() < g.at[g.id['shin_l']][1] + .15: continue      # not across from one leg to the other
            P, T, N = dome(R, 0., R.mean(0) - sh_n(sh, L) * .1, fine=0 if len(L) < 12 else 1); near = first[np.array(L)[cKDTree(R).query(P)[1]]]; size = np.ptp(R, 0).max()
            if size > .02: ring = first[np.array(L)]; uvs = lay(P[:, [2, 1, 0]] if np.ptp(R[:, 0]) < np.ptp(R[:, 2]) else P, *plain(g, q, V['TEXCOORD_0'], ring))
            else: uvs = np.repeat(V['TEXCOORD_0'][near[:1]], len(P), 0)
            for n in A: new[n].append({'POSITION': P, 'NORMAL': N, 'TEXCOORD_0': uvs}.get(n, V[n][near]))
            tri.append(T + count); count += len(P); done += 1
        if not tri: continue
        for n in A:
            X = np.r_[V[n], np.concatenate(new[n]).astype(V[n].dtype)]; A[n] = g.put(X, {2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}[X.shape[1]], 34962)
            if n == 'POSITION': g.J['accessors'][A[n]].update(min=X.min(0).tolist(), max=X.max(0).tolist())
        q['indices'] = g.put(np.r_[F0, np.concatenate(tri)].astype('I').reshape(-1, 1), 'SCALAR', 34963)
    return done


def seal(g):
    """an arm that was cut off its shoulder by an earlier step is sewn on again: a strip of the same cloth over the gap, above the armpit"""
    done = 0
    for name, q in list(g.prims()):
        if name != 'Body' or 'arm_l' not in g.id: continue
        sh = Shell(g); _, _, o, c = next(x for x in sh.parts if x[1] is q); A = q['attributes']; F0 = g.get(q['indices']).reshape(-1, 3).astype(int); I = sh.inv[F0 + o]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 2] != I[:, 0])]; k = np.linalg.norm(g.at[g.id['fore_l']] - g.at[g.id['arm_l']]) / .305; first = np.zeros(len(sh.P), int); first[sh.inv[o:o + c]] = np.arange(c); T = []; gone = set()
        near = lambda L: np.linalg.norm(sh.P[L] - g.at[g.id['arm_l' if sh.P[L].mean(0)[0] > 0 else 'arm_r']], axis=1) < .2 * k
        R = [np.array(L) for L in rims(I) if len(L) > 20 and near(L).mean() > .15]
        for a, b in itertools.permutations(range(len(R)), 2):
            if (b, a) in gone: continue
            A_, B_ = R[a], R[b]; d, i = cKDTree(sh.P[B_]).query(sh.P[A_]); ok = near(A_) & (d < .07 * k) & (sh.P[A_][:, 1] > g.at[g.id['arm_l']][1] - .1 * k)
            if ok.sum() < 8 or ok.all(): continue
            z = np.where(ok & ~np.roll(ok, 1))[0]; runs = []
            for x in z:                                                        # a gap of a few points in between is none
                y = x; miss = 0
                while miss < 6 and y - x < len(A_): y += 1; miss = 0 if ok[y % len(A_)] else miss + 1
                runs.append((x, y - miss))
            x, y = max(runs, key=lambda v: v[1] - v[0]); a_ = [A_[v % len(A_)] for v in range(x, y + 1)]; b0, b1 = i[x % len(A_)], i[y % len(A_)]; n = len(B_); up, dn = [B_[(b0 + v) % n] for v in range((b1 - b0) % n + 1)], [B_[(b0 - v) % n] for v in range((b0 - b1) % n + 1)]; b_ = min((up, dn), key=lambda v: cKDTree(sh.P[a_]).query(sh.P[v])[0].max()); gone.add((a, b)); u = v = 0
            while u < len(a_) - 1 or v < len(b_) - 1:
                if v == len(b_) - 1 or (u < len(a_) - 1 and np.linalg.norm(sh.P[a_[u + 1]] - sh.P[b_[v]]) < np.linalg.norm(sh.P[a_[u]] - sh.P[b_[v + 1]])): T.append((a_[u], a_[u + 1], b_[v])); u += 1
                else: T.append((b_[v], a_[u], b_[v + 1])); v += 1
        if not T: continue
        e = {(int(x), int(y)) for t in I for x, y in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}; T = [t[::-1] if any((int(x), int(y)) in e for x, y in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))) else t for t in T]; T = np.array(T); f = first[T].ravel()      # turned as what they join
        for n in A:
            V = g.get(A[n]); w = V[f]; w = np.repeat(w[0::3], 3, 0) if n == 'TEXCOORD_0' else w; X = np.r_[V, w].astype(V.dtype); A[n] = g.put(X, {2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}[X.shape[1]], 34962)
            if n == 'POSITION': g.J['accessors'][A[n]].update(min=X.min(0).tolist(), max=X.max(0).tolist())
        q['indices'] = g.put(np.r_[F0, c + np.arange(len(f)).reshape(-1, 3)].astype('I').reshape(-1, 1), 'SCALAR', 34963); done += len(T)
    return done


def legs(g):
    """shoes, or trouser legs, that were sculpted touching: they walk apart. Cut along the middle, each side its own leg's, and closed. A skirt is as deep between the legs as over them, and stays whole"""
    done = 0
    for name, q in list(g.prims()):
        if name != 'Body' or 'shin_l' not in g.id: continue
        sh = Shell(g); _, _, o, c = next(x for x in sh.parts if x[1] is q); A = q['attributes']; F = g.get(q['indices']).reshape(-1, 3).astype(int); I = sh.inv[F + o]; P = sh.P; dist = {}
        for s in ('_l', '_r'):
            B = [g.at[g.id[b + s]] for b in ('thigh', 'shin', 'foot')]; B.append(B[-1] + [0, -.07, .12]); dist[s] = np.full(len(P), 9.)
            for a, b in zip(B[:-1], B[1:]): v = b - a; w = np.clip((P - a) @ v / (v @ v), 0, 1); dist[s] = np.minimum(dist[s], np.linalg.norm(P - a - w[:, None] * v, axis=1))
        u = dist['_r'] - dist['_l']; e = sh.E; n = len(P); B = sparse.coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr(); B = sparse.diags(1 / np.maximum(np.asarray(B.sum(1)).ravel(), 1)) @ B
        for _ in range(6): u = .5 * u + .5 * (B @ u)
        lab = u > 0; knee = g.at[g.id['shin_l']][1]; mix = lab[I].any(1) & ~lab[I].all(1); y = P[I][..., 1]; top = 0.
        for a in np.arange(0, knee + .12, .04):                                # how far up they are two legs and no skirt
            z = mix & (y.max(1) > a) & (y.min(1) <= a + .04); b = (P[:, 1] > a) & (P[:, 1] < a + .04) & (np.abs(u) > .05)
            if not z.any() and a > .15 and top == 0: break                    # an apron or a coat's hem hangs before both legs; what is grown together starts at the shoes
            if z.any() and b.any() and np.ptp(P[I[z]].reshape(-1, 3)[:, 2]) > .72 * np.ptp(P[b][:, 2]): break
            if z.any(): top = a + .04
        mix &= y.max(1) < top
        if mix.sum() < 8: continue
        W = g.full(q); own = sh.inv[o:o + c]; low = np.where(P[own, 1] < top)[0]
        for a, b, k_ in (('_l', '_r', lab), ('_r', '_l', ~lab)):               # each side follows its own leg alone, more and more toward the ground
            z = low[k_[own[low]]]; how = ease((top - P[own[z], 1]) / .06)[:, None]
            for x in [x[:-2] for x in g.names if x.endswith(b) and x.startswith(('thigh', 'shin', 'foot', 'toe', 'kne'))]: i, j = g.id[x + a], g.id[x + b]; W[z, i] += W[z, j] * how[:, 0]; W[z, j] *= 1 - how[:, 0]
        keep_four(g, q, W); V = {m: g.get(A[m]) for m in A}; new = {m: [] for m in A}; made = {}; tri = []; at = [c]
        def point(i, j, v):                                                    # on the edge between i and j, a hair to the side of v
            if (min(i, j), max(i, j), v) in made: return made[min(i, j), max(i, j), v]
            x, y_ = (i, j) if lab[own[i]] == v else (j, i); f = np.clip(u[own[x]] / (u[own[x]] - u[own[y_]]), .05, .95); L = np.linalg.norm(P[own[x]] - P[own[y_]]); f -= min(.001 / L, .04)
            for m in A: a, b = V[m][x], V[m][y_]; new[m].append(a if m[:6] in ('JOINTS', 'WEIGHT') else a + (b - a) * f)
            made[min(i, j), max(i, j), v] = at[0]; at[0] += 1; return at[0] - 1
        nx = {True: {}, False: {}}
        for t in F[mix]:
            for v in (True, False):
                poly = []
                for a in range(3):
                    i, j = t[a], t[(a + 1) % 3]
                    if lab[own[i]] == v: poly.append(i)
                    if lab[own[i]] != lab[own[j]]: poly.append(point(i, j, v))
                tri += [(poly[0], poly[a], poly[a + 1]) for a in range(1, len(poly) - 1)]; a, b = [x for x in poly if x >= c]; nx[v].setdefault(a, []).append(b); nx[v].setdefault(b, []).append(a)
        weld = {}; at0 = c                                                     # points of two patches of paint that are one point of the skin
        for v in nx:
            pos = lambda x: tuple(np.round(new['POSITION'][x - c], 5)); by = {}
            for a, bs in nx[v].items(): by.setdefault(pos(a), set()).update(pos(b) for b in bs); weld[pos(a)] = a
            seen = set()
            for x in sorted(by, key=lambda z: len(by[z])):
                if x in seen: continue
                L = [x]; seen.add(x)
                while True:
                    y_ = next((z for z in by[L[-1]] if z not in seen), None)
                    if y_ is None: break
                    L.append(y_); seen.add(y_)
                if len(L) < 5: continue
                R = np.array(L); shut = len(by[x]) > 1 and L[0] in by[L[-1]]; ring = R if shut else np.r_[R, R[-1] + (R[0] - R[-1]) * np.linspace(0, 1, 9)[1:-1, None]]; side = (g.at[g.id['shin_l' if v else 'shin_r']] - R.mean(0)) * [1, 0, 0]; X, T, N = dome(ring, 0., R.mean(0) + side); src = np.array([weld[z] for z in L])[cKDTree(R).query(X)[1]]; near = np.where((np.abs(u[own] - (.03 if v else -.03)) < .03) & (cKDTree(R).query(P[own])[0] < .05))[0]; uvs = lay(X[:, [2, 1, 0]], *plain(g, q, V['TEXCOORD_0'], near if len(near) > 30 else low))
                for m in A: new[m].extend(list({'POSITION': X, 'NORMAL': N, 'TEXCOORD_0': uvs}[m]) if m in ('POSITION', 'NORMAL', 'TEXCOORD_0') else [new[m][i - c] for i in src])
                tri += (T + at[0]).tolist(); at[0] += len(X)
        for m in A:
            X = np.r_[V[m], np.array(new[m]).astype(V[m].dtype)]; A[m] = g.put(X, {2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}[X.shape[1]], 34962)
            if m == 'POSITION': g.J['accessors'][A[m]].update(min=X.min(0).tolist(), max=X.max(0).tolist())
        q['indices'] = g.put(np.r_[F[~mix], np.array(tri, int)].astype('I').reshape(-1, 1), 'SCALAR', 34963); done += int(mix.sum())
    return done


def sh_n(sh, L):
    if not hasattr(sh, 'N'): sh.N = normals(sh)
    n = sh.N[L].mean(0); return n / max(np.linalg.norm(n), 1e-9)


def armpits(g):
    """a sculpted figure's arms are grown to its sides, a hand's breadth further down than an armpit. Cut them free there and close both sides, so an arm that lifts leaves no web"""
    if 'deltb_l' not in g.id: return 0
    done = 0; g.forced = {'_l': [], '_r': []}
    for s in ('_l', '_r'):
        sh = Shell(g); part = next((x for x in sh.parts if x[0] == 'Body'), None)
        if part is None: return 0
        _, q, o, c = part; A = q['attributes']; col_ = '_l_r'.index(s) // 2; arm_set(sh, s)
        if '_T' not in A: A['_T'] = g.put(np.full((c, 2), np.nan, 'f'), 'VEC2')      # whose a point is, left and right, written on the point itself: two may lie in one place
        a, t, k = armness(sh, s); lab = a > .5; low = sh.cut * k; F = g.get(q['indices']).reshape(-1, 3).astype(int); I = sh.inv[F + o]; mix = lab[I].any(1) & ~lab[I].all(1) & (t[I].min(1) > low) & ((t[I].max(1) < sh.reach) | (s != g.holds))
        if mix.sum() < 6: continue
        m = np.where(mix)[0]; e = np.r_[np.c_[m, I[m, 0] + len(F)], np.c_[m, I[m, 1] + len(F)], np.c_[m, I[m, 2] + len(F)]]; _, comp = connected_components(sparse.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(F) + len(sh.P),) * 2), directed=False); comp = comp[m]; crumbs = []
        for v in np.unique(comp):                                              # a finger's tip that only just touches the coat: let go, nothing to close
            z = m[comp == v]
            if np.ptp(sh.P[I[z].ravel()], 0).max() < .022 * k or len(z) < 4: crumbs.extend(z.tolist())
        mix[crumbs] = False
        V = {n: g.get(A[n]) for n in A}; z = sh.inv[o:o + c]; w = (t[z] > low) & ((t[z] < sh.reach) | (s != g.holds)); V['_T'][w, col_] = lab[z][w]; new = {n: [] for n in A}; tri = []; count = [len(V['POSITION'])]
        spot = {v: plain(g, q, V['TEXCOORD_0'], np.where((lab[sh.inv[o:o + c]] == v) & (np.abs(t[sh.inv[o:o + c]] - .16 * k) < .06 * k) & (np.linalg.norm(sh.P[sh.inv[o:o + c]] - g.at[g.id['arm' + s]], axis=1) < .25 * k))[0]) for v in (False, True)}; mid = np.array([(g.at[g.id['arm_l']][0] + g.at[g.id['arm_r']][0]) / 2, 0, g.at[g.id['chest']][2]])
        pit = []
        def say(P, v):                                                         # the arm's, the trunk's, and along the fold of the armpit a little of both
            if not pit: return np.full(len(P), float(v))
            (X0, X1), = pit; h = np.clip(((P - X0) @ (X1 - X0)) / ((X1 - X0) @ (X1 - X0)), 0, 1); return .2 + (v - .2) * ease(np.linalg.norm(P - X0 - h[:, None] * (X1 - X0), axis=1) / (.03 * k))
        def fold(P):                                                           # how far from the fold of the armpit
            if not pit: return np.full(len(P), 9.)
            (X0, X1), = pit; h = np.clip(((P - X0) @ (X1 - X0)) / ((X1 - X0) @ (X1 - X0)), 0, 1); return np.linalg.norm(P - X0 - h[:, None] * (X1 - X0), axis=1)
        def whose_(v): x = [np.nan, np.nan]; x[col_] = v; return x
        def patch(R, side):                                              # closes a side of trunk or arm over its rim
            P, T, N = dome(R, .05 if side else -.22, g.at[g.id['arm' + s]] if side else mid * [1, 0, 1] + [0, R[:, 1].mean(), 0], None if not side else g.at[g.id['fore' + s]]); here = np.where((V['_T'][:c, col_] > .5 if side else V['_T'][:c, col_] < .5) & (cKDTree(R).query(V['POSITION'][:c])[0] < .03 * k))[0] if np.linalg.norm(R.mean(0) - g.at[g.id['arm' + s]]) > .27 * k else []; uvs = lay(P[:, [2, 1, 0]], *(plain(g, q, V['TEXCOORD_0'], here) if len(here) > 9 else spot[side]))
            up_ = fold(P[T].mean(1)) < .010 * k
            if not side and up_.any():                                         # up in the fold it is the shirt that shows, not the coat
                f_ = T[up_].ravel(); T = np.r_[T[~up_], len(P) + np.arange(len(f_)).reshape(-1, 3)]; uvs = np.r_[uvs, lay(P[:, [2, 1, 0]], *spot[True])[f_]]; P, N = np.r_[P, P[f_]], np.r_[N, N[f_]]
            sayso = say(P, side); g.forced[s].append((P, sayso))
            m = np.where(side_of[0 if side else 1])[0]; base = [whose[m[z]] for z in cKDTree(made[m]).query(P)[1]]
            for i in range(len(P)):
                for n in A: new[n].append({'POSITION': P[i], 'NORMAL': N[i], 'TEXCOORD_0': uvs[i], '_T': whose_(sayso[i])}.get(n, new[n][base[i] - c]))
            tri.extend((T + count[0]).tolist()); count[0] += len(P)
        u = sh.border; own = {}; seg = {True: [], False: []}; halves = []; share = {}; sp = {}
        for r in I[mix]:
            for x, y in ((r[0], r[1]), (r[1], r[2]), (r[2], r[0])):
                if lab[x] != lab[y]: share[(min(x, y), max(x, y))] = share.get((min(x, y), max(x, y)), 0) + 1
        whole = np.setdiff1d(np.where(~mix)[0], crumbs); ends = set()
        for r in I[whole[lab[I[whole]].any(1) & ~lab[I[whole]].all(1)]]:
            for x, y in ((r[0], r[1]), (r[1], r[2]), (r[2], r[0])):
                if lab[x] != lab[y] and (min(x, y), max(x, y)) in share: ends.add((min(x, y), max(x, y)))
        def at(x, y, v):                                                       # where the border crosses an edge, a hair to the side of v; the ends of the border stay whole
            key = (min(x, y), max(x, y)); x, y = (x, y) if lab[x] else (y, x); f = np.clip(u[x] / (u[x] - u[y]) if u[x] > 0 >= u[y] else .5, .12, .88); d = np.linalg.norm(sh.P[x] - sh.P[y])
            if key not in ends: f += min(.0012 / d, .1) * (-1 if v else 1)
            else: v = None
            sp[(key, v)] = (x, y, f, sh.P[x] * (1 - f) + sh.P[y] * f); return key, v
        for fr, r in zip(F[mix], I[mix]):
            c3 = {True: [], False: []}
            for q0 in range(3):
                x, y = r[q0], r[(q0 + 1) % 3]; c3[bool(lab[x])].append(('v', fr[q0]))
                if lab[x] != lab[y]:
                    for v in (True, False): c3[v].append(('e', at(x, y, v), fr[q0], fr[(q0 + 1) % 3], x))
            for v in (True, False):
                poly = c3[v]; halves += [(v, (poly[0], poly[z], poly[z + 1])) for z in range(1, len(poly) - 1)]; ks = [z[1] for z in poly if z[0] == 'e']; seg[v].append((ks[0], ks[1]))
        split = []
        for z in np.setdiff1d(whole[(lab[I[whole]].any(1)) & (~lab[I[whole]].all(1))], crumbs):
            for q0 in range(3):
                x, y = I[z][q0], I[z][(q0 + 1) % 3]; key = (min(x, y), max(x, y))
                if key in ends: K = ('e', (key, None), F[z][q0], F[z][(q0 + 1) % 3], x); halves += [(None, (('v', F[z][q0]), K, ('v', F[z][(q0 + 2) % 3]))), (None, (K, ('v', F[z][(q0 + 1) % 3]), ('v', F[z][(q0 + 2) % 3])))]; split.append(z); break
        def put(K):
            if K[0] == 'v': return int(K[1])
            _, k_, f0, f1, x0 = K
            if (k_, f0, f1) in own: return own[(k_, f0, f1)]
            x, y, f, P_ = sp[k_]; f = f if x0 == x else 1 - f; mine = f0 if (k_[1] is None and f < .5) or (k_[1] is not None and bool(lab[x0]) == k_[1]) else f1
            for n in A:
                val = V[n][f0] * (1 - f) + V[n][f1] * f if n not in ('JOINTS_0', 'WEIGHTS_0', 'JOINTS_1', 'WEIGHTS_1') else V[n][mine]
                new[n].append(P_ if n == 'POSITION' else whose_(.2 if k_[1] is None else say(P_[None], k_[1])[0]) if n == '_T' else val / max(np.linalg.norm(val), 1e-9) if n == 'NORMAL' else val)
            own[(k_, f0, f1)] = count[0]; count[0] += 1; return count[0] - 1
        flank = sh.P[~lab & (np.abs(sh.P[:, 0] - mid[0]) > .05 * k)]; flank = flank[(flank[:, 0] > mid[0]) == (s == '_l')]
        def proud(R):                                                          # how far the lower edge of the cut stands off the side of the body below it
            y0 = R[:, 1].min(); b = flank[(flank[:, 1] < y0 - .012 * k) & (flank[:, 1] > y0 - .06 * k) & (flank[:, 2] > R[:, 2].min() - .01) & (flank[:, 2] < R[:, 2].max() + .01)]
            if len(b) < 20 or len(R) < 9: return np.zeros(len(R))
            x = np.clip(np.abs(R[:, 0] - mid[0]) - np.percentile(np.abs(b[:, 0] - mid[0]), 95) - .35 * (R[:, 1] - y0), 0, .02 * k)
            if os.environ.get('LOUD'): print(s, 'stands off', x.max().round(4))
            return x
        chains = []; z = np.where((t > low) & ((t < sh.reach) | (s != g.holds)))[0]; g.forced[s].append((sh.P[z], lab[z].astype(float)))      # who is whose is settled once
        for v in (True, False):
            nx = {}
            for x, y in seg[v]: nx.setdefault(x, []).append(y); nx.setdefault(y, []).append(x)
            seen = set()
            for x in sorted(nx, key=lambda z: len(nx[z])):                     # from an end first
                if x in seen: continue
                L = [x]; seen.add(x)
                while True:
                    y = next((z for z in nx[L[-1]] if z not in seen), None)
                    if y is None: break
                    L.append(y); seen.add(y)
                shut = len(nx[x]) > 1; R = np.array([sp[z][3] for z in L])
                for _ in range(24 if len(R) > 4 else 0): R = .5 * R + .25 * (np.roll(R, 1, 0) + np.roll(R, -1, 0)) if shut else np.r_[R[:1], .5 * R[1:-1] + .25 * (R[2:] + R[:-2]), R[-1:]]      # a hem runs smooth
                if not v: w = (mid - R) * [1, 0, 1]; w /= np.linalg.norm(w, axis=1, keepdims=True); R = R + w * ((.006 * k + proud(R)) * np.clip(np.minimum(np.arange(len(R)), np.arange(len(R))[::-1]) / 6, 1 if shut else 0, 1))[:, None]      # the coat's side lies a little under the sleeve
                for z, r in zip(L, R): sp[z] = (*sp[z][:3], r)
                chains.append((v, L, shut))
        tops = np.array([sp[e][3] for v, L, shut in chains if not shut and len(L) > 8 for e in (L[0], L[-1]) if min(t[sp[e][0]], t[sp[e][1]]) < low + .035 * k])      # the fold of the armpit runs between the ends that lie up there; an end down at a cuff is none
        longest = max((L for v, L, shut in chains if not shut), key=len, default=[])
        if len(longest) > 20 and (len(tops) < 2 or np.linalg.norm(tops - tops[0], axis=1).max() < .05 * k): tops = np.array([sp[e][3] for e in (longest[0], longest[-1]) if min(t[sp[e][0]], t[sp[e][1]]) < low + .2 * k])
        if len(tops): d_ = np.linalg.norm(tops[:, None] - tops[None], axis=2); i, j = np.unravel_index(d_.argmax(), d_.shape); pit.append((tops[i], tops[j] + 1e-6))
        if os.environ.get('LOUD'): print(s, 'pit', [z.round(3).tolist() for z in pit[0]] if pit else None)
        z = np.where(~np.isnan(V['_T'][:, col_]))[0]; V['_T'][z, col_] = [say(V['POSITION'][i:i + 1].astype(float), V['_T'][i, col_])[0] for i in z]
        if chains:                                                             # the coat's edge goes in with it, so no corner of it comes through the sleeve
            z = np.where(V['_T'][:, col_] < .5)[0]; p_ = V['POSITION'][z].astype(float); d_ = cKDTree(np.array([sp[x][3] for v, L, _ in chains if not v for x in L])).query(p_)[0]; w = (mid - p_) * [1, 0, 1]; w /= np.linalg.norm(w, axis=1, keepdims=True); V['POSITION'][z] = p_ + w * (.007 * k * ease(1 - d_ / (.03 * k)))[:, None]
        cut = [[put(K) for K in T] for _, T in halves]; made = np.array([sp[z[0]][3] for z in own]); whose = [own[z] for z in own]; side_of = np.array([z[0][1] is None or z[0][1] for z in own]), np.array([z[0][1] is None or not z[0][1] for z in own])
        for v, L, shut in chains:
                R = np.array([sp[z][3] for z in L])
                if os.environ.get('LOUD'): print(s, 'arm' if v else 'trunk', len(L), 'closed' if shut else 'open', R.mean(0).round(3), np.ptp(R, 0).round(3))
                if len(R) < 3: continue
                line = [] if shut else R[-1] + (R[0] - R[-1]) * np.linspace(0, 1, 9)[1:-1, None]
                patch(np.r_[R, line] if not shut else R, v)
        stay = ~mix; stay[split] = False; stay[np.array(crumbs, int)] = False; F2 = F[stay]; I2 = I[stay]; im = cv2.cvtColor(paint(g, q.get('material', 0)), cv2.COLOR_BGR2LAB).astype('f'); hh, ww = im.shape[:2]; tone = {v: im[int(spot[v][0][1] * hh) % hh, int(spot[v][0][0] * ww) % ww] for v in spot}; cutp = cKDTree(sh.P[np.unique(I[mix])])
        near = np.where((cutp.query(sh.P[I2].mean(1))[0] < .05 * k) & (t[I2].min(1) > low) & (t[I2].max(1) < .28 * k))[0]; col = im[(V['TEXCOORD_0'][F2[near]][..., 1] * hh).astype(int) % hh, (V['TEXCOORD_0'][F2[near]][..., 0] * ww).astype(int) % ww]
        for v in (False, True):                                                # where the one's paint had run over onto the other
            z = near[(lab[I2[near]] == v).all(1) & (np.linalg.norm(col - tone[not v], axis=2).min(1) + 4 < np.linalg.norm(col - tone[v], axis=2).max(1)) & (np.linalg.norm(col - tone[v], axis=2).max(1) > 26)]
            if not len(z) or np.linalg.norm(tone[v] - tone[not v]) < 25: continue
            fl = F2[z].ravel(); uvs = lay(V['POSITION'][fl][:, [2, 1, 0]].astype(float), *spot[v])
            for n in A: new[n].extend(uvs if n == 'TEXCOORD_0' else V[n][fl])
            F2[z] = (count[0] + np.arange(len(fl))).reshape(-1, 3); count[0] += len(fl)
        for v in (False, True):
            z = np.array([i for i, h in enumerate(halves) if h[0] == v], int)
            if not len(z) or np.linalg.norm(tone[v] - tone[not v]) < 25: continue
            full = {n: np.r_[V[n], np.array(new[n]).reshape(-1, V[n].shape[1])] for n in A}; T = np.array(cut)[z]; uv_ = full['TEXCOORD_0'][T]; col = im[(uv_[..., 1] * hh).astype(int) % hh, (uv_[..., 0] * ww).astype(int) % ww]; near_ = fold(full['POSITION'][T].astype(float).mean(1)) < .012 * k
            for x in (False, True):
                w = z[(np.linalg.norm(full['POSITION'][T].mean(1) - g.at[g.id['arm' + s]], axis=1) < .3 * k) & (near_ | v if x else ~near_ & (not v)) & (np.linalg.norm(col - tone[x], axis=2).max(1) > 26)]
                if not len(w): continue
                fl = np.array(cut)[w].ravel(); uvs = lay(full['POSITION'][fl][:, [2, 1, 0]].astype(float), *spot[x])
                for n in A: new[n].extend(uvs if n == 'TEXCOORD_0' else full[n][fl])
                for i, y in zip(w, (count[0] + np.arange(len(fl))).reshape(-1, 3)): cut[i] = list(y)
                count[0] += len(fl)
        for n in A:
            X = np.r_[V[n], np.array(new[n]).astype(V[n].dtype).reshape(-1, V[n].shape[1])]; A[n] = g.put(X, {2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}[X.shape[1]], 34962)
            if n == 'POSITION': g.J['accessors'][A[n]].update(min=X.min(0).tolist(), max=X.max(0).tolist())
        F = np.r_[F2, np.array(cut, int).reshape(-1, 3), np.array(tri, int).reshape(-1, 3)]; T = g.get(A['_T'])[:, col_][F]; d = np.nanmax(np.c_[T, np.full(len(T), -9)], 1) - np.nanmin(np.c_[T, np.full(len(T), 9)], 1); ok = ~(d > .7) | (np.isnan(T).any(1)); F = F[ok]      # not a thread between the two
        if os.environ.get('LOUD'): print(s, (~ok).sum(), 'threads cut')
        q['indices'] = g.put(F.astype('I').reshape(-1, 1), 'SCALAR', 34963); done += int(mix.sum()); crumble(g, q, len(F2), k)
    return done


def crook(g):
    """an arm that was sculpted bent has its forearm grown to its upper arm in the crook. Who holds the skin there changes over a finger's breadth, never from one point to the next"""
    sh = Shell(g); part = next((x for x in sh.parts if x[0] == 'Body'), None); done = 0
    if part is None or 'arm_l' not in g.id: return 0
    _, q, o, c = part; own = sh.inv[o:o + c]; W = g.full(q); n = len(sh.P); k = np.maximum(np.bincount(own, minlength=n), 1); V = np.stack([np.bincount(own, W[:, j], minlength=n) / k for j in range(W.shape[1])], 1); e = sh.E; was = V.copy(); hit = np.zeros(n, bool)
    for s in ('_l', '_r'):
        if s == g.holds: continue
        arm = (V[:, arm_bones(g, s)].sum(1) > .97) & (V[:, [g.id[b + s] for b in ('hand', 'fing1', 'fing2', 'thumb') if b + s in g.id]].sum(1) < .05); E = e[arm[e].all(1)]; L = np.maximum(np.linalg.norm(sh.P[E[:, 0]] - sh.P[E[:, 1]], axis=1), .002)
        if not len(E): continue
        A = sparse.coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(n, n)).tocsr(); deg = np.maximum(np.asarray(A.sum(1)).ravel(), 1); at = np.where(arm)[0]
        for turn in range(16):
            bad = np.abs(V[E[:, 0]] - V[E[:, 1]]).sum(1) > 150 * L; m = np.zeros(n); m[E[bad].ravel()] = 1
            if not bad.any(): break
            for _ in range(4): m = np.minimum(m + A @ m, 1)
            z = np.where((m > 0) & arm)[0]; hit[z] = True
            for _ in range(6): V[z] = .4 * V[z] + .6 * (A[z] @ V) / deg[z][:, None]
    x = hit[own]
    if x.any(): W[x] = V[own[x]]; keep_four(g, q, W); done = int(hit.sum())
    return done


def same(g):
    """two points in one place are one point of the skin and move as one, unless a cut parted arm from trunk or leg from leg there"""
    for name, q in g.prims():
        if name != 'Body': continue
        P = g.get(q['attributes']['POSITION']).astype(float); e = cKDTree(P).query_pairs(1.2e-5, output_type='ndarray'); inv = connected_components(sparse.coo_matrix((np.ones(len(e)), e.T), shape=(len(P),) * 2), directed=False)[1]; W = g.full(q); n = np.bincount(inv); limb = [arm_bones(g, s) for s in ('_l', '_r')] + [[i for x, i in g.id.items() if x.endswith(s) and x.startswith(('thigh', 'shin', 'foot', 'toe', 'kne'))] for s in ('_l', '_r')]
        M = np.stack([np.bincount(inv, W[:, j]) / n for j in range(W.shape[1])], 1); parted = np.zeros(len(n), bool)
        for x in limb:
            u = W[:, x].sum(1); hi, lo = np.full(len(n), -1.), np.full(len(n), 2.); np.maximum.at(hi, inv, u); np.minimum.at(lo, inv, u); parted |= hi - lo > .5
        z = ~parted[inv] & (n[inv] > 1) & (np.abs(W - M[inv]).sum(1) > .01)
        if z.any(): W[z] = M[inv[z]]; keep_four(g, q, W)


def crumble(g, q, old, k):
    """what a cut left hanging on nothing, a scrap of cloth between two cuts, is taken away; what was a thing of its own before stays"""
    F = g.get(q['indices']).reshape(-1, 3).astype(int); P = g.get(q['attributes']['POSITION']).astype(float); _, inv = np.unique(np.round(P / .0002).astype(int), axis=0, return_inverse=True); I = inv.ravel()[F]; e = np.r_[I[:, :2], I[:, 1:]]; _, c = connected_components(sparse.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(I.max() + 1,) * 2), directed=False); c = c[I[:, 0]]; new = np.bincount(c, np.arange(len(F)) >= old, minlength=c.max() + 1); n = np.bincount(c, minlength=c.max() + 1); drop = np.zeros(len(n), bool)
    for x in np.where((new > 0) & (n < 1500))[0]: drop[x] = np.ptp(P[F[c == x]].reshape(-1, 3), 0).max() < .16 * k
    if os.environ.get('LOUD'): print(drop.sum(), 'scraps', n[drop].tolist())
    if drop.any(): q['indices'] = g.put(F[~drop[c]].astype('I').reshape(-1, 1), 'SCALAR', 34963)


def arm_bones(g, s): return [i for n, i in g.id.items() if n.endswith(s) and not n.startswith(('clav', 'thigh', 'shin', 'foot', 'toe', 'kne', 'eye', 'hip', 'calf'))]


def arm_set(sh, s):
    g = sh.g; own = arm_bones(g, s)
    if not hasattr(sh, 'arm'): sh.N = normals(sh); sh.arm = {}
    sh.arm[s] = np.zeros(len(sh.P)); full = []
    for _, q, o, c in sh.parts: W = g.full(q); full.append(W); sh.arm[s][sh.inv[o:o + c]] = W[:, own].sum(1)
    return own, full


def shoulders(sh):
    """an arm that goes up takes its sleeve along and leaves the coat where it is"""
    g = sh.g
    if 'deltb_l' not in g.id: return {}
    own = {s: arm_bones(g, s) for s in ('_l', '_r')}; sh.N = normals(sh); sh.arm = {s: np.zeros(len(sh.P)) for s in own}; full = []
    for _, q, o, c in sh.parts:
        W = g.full(q); full.append(W)
        for s in own: sh.arm[s][sh.inv[o:o + c]] = W[:, own[s]].sum(1)
    res = {}
    for s in own:
        a, t, k = armness(sh, s); res[s] = a; L = np.linalg.norm(g.at[g.id['fore' + s]] - g.at[g.id['arm' + s]]); xs = np.array([j * L + cm / 100 for _, j, cm in ARM]); ids = np.array([g.id[b + s] for b, _, _ in ARM])
        for (_, q, o, c), W in zip(sh.parts, full):
            i = sh.inv[o:o + c]; was = W[:, own[s]].sum(1); u = a[i]
            if '_T' in q['attributes']: tag = g.get(q['attributes']['_T'])[:, '_l_r'.index(s) // 2]; u = np.where(np.isnan(tag), u, tag)
            z = np.where((t[i] < .20 * k) & ((np.abs(u - was) > 1e-3) | (was > 1e-3)) & (t[i] < L - .07) & (W[:, [g.id[b + s] for b in ('hand', 'fing1', 'fing2', 'thumb', 'twist') if b + s in g.id]].sum(1) < .5))[0]
            y = np.where((t[i] >= min(.20 * k, L - .07)) & (np.abs(u - was) > 1e-3) & ((t[i] < sh.reach) | (s != g.holds)))[0]; V = W[y].copy(); mine = np.isin(np.arange(V.shape[1]), own[s]); V[(u[y] < .5)[:, None] & mine] = 0; V[(u[y] >= .5)[:, None] & ~mine & (was[y] > .02)[:, None]] = 0; r = V.sum(1, keepdims=True); no = r[:, 0] < 1e-4; V = V / np.maximum(r, 1e-9); V[no] = 0; ours = np.where((was < .02) & (u < .5))[0]
            if no.any() and len(ours): V[no] = W[ours[cKDTree(sh.P[i[ours]]).query(sh.P[i[y[no]]])[1]]]      # what the coat gets back moves as the coat beside it does
            W[y] = V
            if not len(z): continue
            V = W[z]; keep = np.ones(V.shape[1], bool); keep[own[s]] = False; rest = V * keep; r = rest.sum(1, keepdims=True); none = r[:, 0] < 1e-4; rest = rest / np.maximum(r, 1e-9); rest[none] = 0; rest[none, g.id['clav' + s]] = 1; f = np.interp(t[i][z], xs, np.arange(len(xs))); j = np.floor(f).astype(int).clip(0, len(xs) - 2); n = np.arange(len(z)); V = rest * (1 - u[z])[:, None]; V[n, ids[j]] += u[z] * (1 - (f - j)); V[n, ids[j + 1]] += u[z] * (f - j); W[z] = V
    for (n_, q, o, c), W in zip(sh.parts, full):
        keep_four(g, q, W); q['attributes'].pop('_T', None)
        if n_ != 'Body': continue
        F = g.get(q['indices']).reshape(-1, 3).astype(int); W = g.full(q); bad = np.zeros(len(F), bool)
        for s in own:
            if s == g.holds: continue
            u = W[:, own[s]].sum(1); S = g.at[g.id['arm' + s]]; E = g.at[g.id['fore' + s]]; v = (E - S) / np.linalg.norm(E - S); h = (sh.P[sh.inv[o:o + c]] - S) @ v; bad |= (np.ptp(u[F], 1) > .7) & (h[F].min(1) > .16)
        if bad.any(): q['indices'] = g.put(F[~bad].astype('I').reshape(-1, 1), 'SCALAR', 34963)
        if os.environ.get('LOUD'): print(bad.sum(), 'threads from arm to trunk')
    return res


def keep_four(g, q, W):
    t = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, t, 1); lost = float((1 - w.sum(1)).max()); w /= w.sum(1, keepdims=True); a = q['attributes']; jt = g.get(a['JOINTS_0']).dtype
    a['JOINTS_0'] = g.put(t.astype(jt), 'VEC4', 34962, a['JOINTS_0']); a['WEIGHTS_0'] = g.put(w.astype('f'), 'VEC4', 34962, a['WEIGHTS_0']); return lost


def view(sh, val, cam, look, fov=24, size=560):
    cam, look = np.array(cam, float), np.array(look, float); f = look - cam; f /= np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f); T = sh.P[sh.F]; S = size / 2 / np.tan(np.radians(fov / 2)); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); Q = T - cam; o = np.argsort(-(Q.mean(1) @ f))
    p = np.stack([size / 2 + S * (Q @ r) / (Q @ f), size / 2 - S * (Q @ u) / (Q @ f)], 2); ok = (p.min((1, 2)) > -50) & (p.max((1, 2)) < size + 50); c = val[sh.F].mean(1) * (.55 + .45 * np.abs(N @ -f))[:, None]; im = np.full((size, size, 3), 60, 'u1')
    for i in o[ok[o]]: cv2.fillConvexPoly(im, (p[i] * 8).astype(int), c[i].tolist(), cv2.LINE_8, 3)
    return im


def look(sh, m, kind, s, path):
    a = np.array([[60, 60, 200], [60, 200, 220], [80, 200, 80], [220, 160, 60], [255, 120, 200]], float); t = np.clip(s, 0, 1) * 4; i = np.floor(t).astype(int).clip(0, 3); how = a[i] * (1 - (t - i))[:, None] + a[i + 1] * (t - i)[:, None]; who = np.array([[120, 160, 230], [90, 200, 90], [220, 140, 90]], float)[kind]; y, c = m['chin'] - .01, m['E'][0]
    cv2.imwrite(path, np.hstack([view(sh, v, cam, [c, y, 0]) for v, cam in ((sh.C, [.5 + c, y - .1, 1.0]), (who, [1.1 + c, y, .3]), (who, [.5 + c, y - .1, 1.0]), (how, [1.1 + c, y, .3]), (how, [.5 + c, y - .1, 1.0]), (how, [-.5 + c, y + .2, -1.0]))]))


def solid(g, spec={}, picture=None):
    fresh = not g.J['asset'].get('extras', {}).get('solid_body'); apart = legs(g) if fresh else 0; sewn = seal(g) if fresh else 0; shut = holes(g) if fresh else 0; cut = armpits(g) if fresh else 0; g.J['asset'].setdefault('extras', {})['solid_body'] = 1; sh = Shell(g); m = marks(sh, spec); kind = kinds(sh, m); m['cut'] = cut; m['sewn'] = sewn; m['apart'] = apart; m['shut'] = shut; m['strays'] = strays(sh, m, kind); s = strength(sh, m, kind, spec)
    if picture: look(sh, m, kind, s, picture)
    g.bones({n: ('chest', m['chain'][i]) for i, n in enumerate(NEW)}); far = 0
    down = [g.id[n] for n in ('chest', 'clav_l', 'clav_r', 'spine')]; neck = [g.id[n] for n in ['neck', 'head'] + NEW]; new = [g.id[n] for n in NEW + ['head']]
    for _, q, o, c in sh.parts:
        W = g.full(q); u = s[sh.inv[o:o + c]]; k = np.where((u > 1e-4) | (W[:, neck].sum(1) > 1e-4))[0]
        if not len(k): continue
        V = W[k]; share = V[:, down + neck].sum(1); rest = V[:, down]; r = rest.sum(1, keepdims=True); rest = np.where(r > 1e-4, rest / np.maximum(r, 1e-9), [[1, 0, 0, 0]]); D = deal(u[k])
        sure = u[k] > .999; V[sure] = np.where(np.isin(np.arange(V.shape[1]), [g.id['eye_l'], g.id['eye_r']]), V[sure], 0); share[sure] = 1 - V[sure].sum(1)      # the skull is the skull's alone
        V[:, down + neck] = 0; V[:, down] = (share * D[:, 0])[:, None] * rest; V[:, new] += share[:, None] * D[:, 1:]; W[k] = V
        far = max(far, keep_four(g, q, W))
    m['arm'] = shoulders(sh); m['eased'] = crook(g); same(g)
    m['bared'] = bare_face(sh, m, s) + bare_skin(sh, m, kind, s); m['core'] = core(sh, m, kind, s) if fresh else 0; return m, kind, s, far


def holding(path):
    """the arm that keeps what it was sculpted holding (BodyPlay.gd, HOLDS) stays grown to the coat at the hand"""
    t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scripts', 'vn', 'BodyPlay.gd'), encoding='utf8').read(); h = dict(re.findall(r'"(\w+)": "([lr])"', re.search(r'const HOLDS := \{(.*?)\}', t).group(1))); n = os.path.basename(path)
    return next(('_' + v for k, v in h.items() if k in n), '')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('glb'); ap.add_argument('--out'); ap.add_argument('--spec'); ap.add_argument('--look'); a = ap.parse_args(); g = Glb(a.glb); g.holds = holding(a.glb)
    if 'chest' not in g.id: raise SystemExit('no body bones yet: rig_body.py first')
    m, kind, s, far = solid(g, json.load(open(a.spec)) if a.spec else {}, a.look); g.write(a.out or a.glb)
    print('chin %.3f m%s, head %.2f of the usual, root of the neck %.3f, between the ears %.3f; %d points stretch, %d strays put back, %d pieces bared, %d cut under the arms, %d holes closed, %d stitches at a shoulder, %d cut between the legs, %d points of long hair, %d points eased in the crook of an arm, at most %.0f%% of a pull left out' % (m['chin'], '' if m['sure'] else ' (GUESSED: give "chin" in --spec)', m['k'], m['c7'][1], m['ao'][1], ((s > .001) & (s < .999)).sum(), m['strays'], m['bared'], m['cut'], m['shut'], m['sewn'], m['apart'], m['long'], m['eased'], 100 * far))


if __name__ == '__main__':
    main()
