#!/usr/bin/env python3
"""graft_mouth.py — a moving mouth for a figure that already has its bones.

DRAFT 1 (2026-12-24): the Stranger. Andy: "stranger not lip synced. That'll need
to be on models going forward that are speaking." His hood was sewn and his
bones set before he had a mouth, so wrap_hero.py (spec with "mouth_only") makes
the lower face, and this puts it into the finished figure: the old mouth comes
off, the new one goes on with its nine speech shapes, its teeth and its tongue,
all on the head's bone. A figure wrapped before it gets bones never needs this.

  python3 godot/tools/figure/graft_mouth.py WRAPPED.glb FIGURE_live.glb [--out FILE]
"""
import argparse, json, os, struct, sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig_body import read
TY = {5126: 'f', 5125: 'I', 5123: 'H', 5121: 'B'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('wrapped'); ap.add_argument('glb'); ap.add_argument('--out'); a = ap.parse_args()
    S, SB = read(a.wrapped); J, B = read(a.glb); C = np.load(a.wrapped + '.cut.npz')
    if any(m.get('name') == 'Face' for m in J['meshes']): raise SystemExit('this one has its face already')
    def get(j, b, i):
        c = j['accessors'][i]; k = NC[c['type']]
        if 'bufferView' in c: v = j['bufferViews'][c['bufferView']]; x = np.frombuffer(bytes(b), TY[c['componentType']], c['count'] * k, v.get('byteOffset', 0) + c.get('byteOffset', 0)).reshape(-1, k).copy()
        else: x = np.zeros((c['count'], k), TY[c['componentType']])
        if 'sparse' in c:
            s = c['sparse']; vi, vv = j['bufferViews'][s['indices']['bufferView']], j['bufferViews'][s['values']['bufferView']]
            n = np.frombuffer(bytes(b), TY[s['indices']['componentType']], s['count'], vi.get('byteOffset', 0) + s['indices'].get('byteOffset', 0)); x[n] = np.frombuffer(bytes(b), TY[c['componentType']], s['count'] * k, vv.get('byteOffset', 0) + s['values'].get('byteOffset', 0)).reshape(-1, k)
        return x
    def blob(x, **k): B.extend(b'\0' * (-len(B) % 4)); J['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=len(x), **k)); B.extend(x); return len(J['bufferViews']) - 1
    def put(x, kind, target=34962):
        ct = {'f': 5126, 'I': 5125, 'H': 5123, 'B': 5121}[x.dtype.char]; c = dict(bufferView=blob(np.ascontiguousarray(x).tobytes(), target=target), componentType=ct, count=len(x), type=kind)
        if kind == 'VEC3': c['min'], c['max'] = x.min(0).tolist(), x.max(0).tolist()
        J['accessors'].append(c); return len(J['accessors']) - 1
    def thin(x, eps):                                                                                  # a shape that moves few points keeps only those
        i = np.where(np.abs(x).max(1) > eps)[0]; i = i if len(i) else np.array([0]); y = x[i].astype('f')
        J['accessors'].append(dict(componentType=5126, count=len(x), type='VEC3', min=np.minimum(y.min(0), 0).tolist(), max=np.maximum(y.max(0), 0).tolist(), sparse=dict(count=len(i), indices=dict(bufferView=blob(i.astype('I').tobytes()), componentType=5125), values=dict(bufferView=blob(y.tobytes())))))
        return len(J['accessors']) - 1

    # ── from the hero's own size to the figure's ──
    prim = J['meshes'][0]['primitives'][0]; at = prim['attributes']; P = get(J, B, at['POSITION']); F = get(J, B, prim['indices']).reshape(-1, 3).astype(np.int64); mid = P[F].mean(1)
    cut = C['cut']; H = C['mid']
    k = 1.8 / float(C['tall']); near = cKDTree(mid); put_ = lambda dx: (cut - [dx, H[1], 0]) * k; err = lambda dx: np.median(near.query(put_(dx))[0])
    dx = min(np.linspace(-.04, .04, 161), key=err)
    for step in (2e-4, 2e-5, 2e-6): dx = min(dx + np.arange(-10, 11) * step, key=err)
    d = cKDTree(put_(dx)).query(mid)[0]; gone = d < 4e-5; print('scale %.4f, middle %.4f (off by %.1g m): %d of %d old triangles found again' % (k, dx, err(dx), gone.sum(), len(cut)))
    if gone.sum() < .9 * len(cut): raise SystemExit('these two are not the same hero')
    place = lambda x: ((x - [dx, H[1], 0]) * k).astype('f')
    # what was sunk behind the seam stays, a little deeper, on corners of its own
    sk = cKDTree(place(C['sunk_at'])).query(mid)[0] < 4e-5; N = get(J, B, at['NORMAL']); deep = F[sk].ravel(); extra = len(P)
    arr = {q: get(J, B, i) for q, i in at.items()}; arr = {q: np.concatenate([x, x[deep]]) for q, x in arr.items()}; arr['POSITION'][extra:] -= arr['NORMAL'][extra:] * .0022
    keep = np.concatenate([F[~gone], np.arange(extra, extra + len(deep)).reshape(-1, 3)])
    kinds = {3: 'VEC3', 2: 'VEC2', 4: 'VEC4'}; prim['attributes'] = {q: put(x, kinds[x.shape[1]]) for q, x in arr.items()}; prim['indices'] = put(keep.astype('I').ravel(), 'SCALAR', 34963)

    # ── the new face ──
    face = next(m for m in S['meshes'] if m['name'] == 'Face'); w0 = np.array([(np.array(C['mid']) * [1, 0, 0])[0], 0, 0]); jc = J['accessors'][at['JOINTS_0']]['componentType']
    names = [J['nodes'][j].get('name') for j in J['skins'][0]['joints']]; ih = names.index('head'); tex, mats, prims = {}, {}, []
    def image(t):
        i = S['textures'][t]['source']
        if i not in tex: im = S['images'][i]; v = S['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0); J['images'].append(dict(bufferView=blob(bytes(SB[o:o + v['byteLength']])), mimeType=im['mimeType'], name=im.get('name', 'face'))); J['textures'].append(dict(sampler=0, source=len(J['images']) - 1)); tex[i] = len(J['textures']) - 1
        return tex[i]
    def material(i):
        if i not in mats:
            m = json.loads(json.dumps(S['materials'][i])); p = m['pbrMetallicRoughness']
            for h in (p.get('baseColorTexture'), p.get('metallicRoughnessTexture'), m.get('normalTexture')):
                if h: h['index'] = image(h['index'])
            J['materials'].append(m); mats[i] = len(J['materials']) - 1
        return mats[i]
    for p in face['primitives']:
        q = p['attributes']; x = get(S, SB, q['POSITION']) + [C['mid'][0], C['mid'][1], 0]; n = len(x); we = np.zeros((n, 4), 'f'); we[:, 0] = 1; jo = np.zeros((n, 4), TY[jc]); jo[:, 0] = ih
        prims.append(dict(attributes=dict(POSITION=put(place(x), 'VEC3'), NORMAL=put(get(S, SB, q['NORMAL']), 'VEC3'), TEXCOORD_0=put(get(S, SB, q['TEXCOORD_0']), 'VEC2'), JOINTS_0=put(jo, 'VEC4'), WEIGHTS_0=put(we, 'VEC4')),
                          indices=put(get(S, SB, p['indices']).astype('I').ravel(), 'SCALAR', 34963), material=material(p['material']), targets=[dict(POSITION=thin(get(S, SB, t['POSITION']) * k, 2e-6), NORMAL=thin(get(S, SB, t['NORMAL']), 2e-3)) for t in p['targets']]))
    J['meshes'].append(dict(name='Face', primitives=prims, weights=face['weights'], extras=face['extras'])); J['nodes'].append(dict(name='Face', mesh=len(J['meshes']) - 1, skin=next(n_ for n_ in J['nodes'] if n_.get('mesh') == 0)['skin'])); new = len(J['nodes']) - 1
    body = next(i for i, n_ in enumerate(J['nodes']) if n_.get('mesh') == 0); par = next((n_ for n_ in J['nodes'] if body in n_.get('children', [])), None); (par['children'] if par else J['scenes'][J.get('scene', 0)]['nodes']).append(new)
    # what nobody asks for any more goes, the old mouth's lists with it
    used = set()
    def walk(o):
        if isinstance(o, dict):
            if 'attributes' in o: used.update(o['attributes'].values()); used.add(o['indices']); [used.update(t.values()) for t in o.get('targets', [])]
            if 'inverseBindMatrices' in o: used.add(o['inverseBindMatrices'])
            [walk(x) for x in o.values()]
        elif isinstance(o, list): [walk(x) for x in o]
    walk({'m': J['meshes'], 's': J['skins']}); am = {o: i for i, o in enumerate(sorted(used))}; J['accessors'] = [J['accessors'][o] for o in sorted(used)]
    for m in J['meshes']:
        for p in m['primitives']: p['attributes'] = {q: am[i] for q, i in p['attributes'].items()}; p['indices'] = am[p['indices']]; p['targets'] = [{q: am[i] for q, i in t.items()} for t in p.get('targets', [])] or p.pop('targets', None); p.get('targets') or p.pop('targets', None)
    for s in J['skins']: s['inverseBindMatrices'] = am[s['inverseBindMatrices']]
    spots = [x for c in J['accessors'] for x in ([c] if 'bufferView' in c else []) + ([c['sparse']['indices'], c['sparse']['values']] if 'sparse' in c else [])] + [i for i in J['images'] if 'bufferView' in i]
    all_ = bytes(B); old, J['bufferViews'], vm = J['bufferViews'], [], {}; del B[:]
    for x in spots:
        i = x['bufferView']
        if i not in vm: v = dict(old[i]); o = v.get('byteOffset', 0); B.extend(b'\0' * (-len(B) % 4)); v['byteOffset'] = len(B); B.extend(all_[o:o + v['byteLength']]); J['bufferViews'].append(v); vm[i] = len(J['bufferViews']) - 1
        x['bufferView'] = vm[i]
    B.extend(b'\0' * (-len(B) % 4)); J['buffers'][0]['byteLength'] = len(B); t = json.dumps(J).encode(); t += b' ' * (-len(t) % 4)
    with open(a.out or a.glb, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(B)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B))
    print('%d shapes, %.1f MB' % (len(face['extras']['targetNames']), len(B) / 1e6))


if __name__ == '__main__':
    main()
