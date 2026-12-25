#!/usr/bin/env python3
"""adopt_rig.py — a figure rigged by Meshy (or Mixamo), in the bones this game moves.

DRAFT 1 (2026-12-24). Andy: "If we need characters with better rigging in meshy
going forward, include it in the hero tool." Meshy's rigging finds the joints
and deals out the weights by itself, fingers too, so nobody has to read a new
character's joints off by hand (john_body.json was). This renames its bones to
ours, folds the ones BodyPlay does not move into their neighbours, stands the
figure on the floor facing us, and adds the twist in the forearm. Next come a
mouth (wrap_hero.py / graft_mouth.py) and the small bones (soft_joints.py).

  python3 godot/tools/figure/adopt_rig.py RIGGED.glb NAME_live.glb [--tall 1.8]
Tried on a figure of ours in Mixamo's names; not yet on a rig Meshy has made.
"""
import argparse, json, re, struct, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig_body import read
TY = {5126: 'f', 5125: 'I', 5123: 'H', 5121: 'B'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
SIDE = [('shoulder', 'clav'), ('forearm', 'fore'), ('arm', 'arm'), ('upleg', 'thigh'), ('leg', 'shin'), ('toebase', 'foot'), ('toe_end', 'foot'), ('toeend', 'foot'), ('foot', 'foot')]
UP = {'hips': 'root', 'spine': 'hips', 'chest': 'spine', 'neck': 'chest', 'head': 'neck', 'eye_l': 'head', 'eye_r': 'head'}
for s_ in '_l', '_r': UP.update({'clav' + s_: 'chest', 'arm' + s_: 'clav' + s_, 'fore' + s_: 'arm' + s_, 'twist' + s_: 'fore' + s_, 'hand' + s_: 'twist' + s_, 'fing1' + s_: 'hand' + s_, 'fing2' + s_: 'fing1' + s_, 'thumb' + s_: 'hand' + s_, 'thigh' + s_: 'hips', 'shin' + s_: 'thigh' + s_, 'foot' + s_: 'shin' + s_})


def ours(name):
    """the bone of ours that does the work of one of theirs"""
    n = re.sub(r'^.*[:|]', '', name).replace(' ', '').lower(); n = re.sub(r'^mixamorig_?', '', n)
    m = re.match(r'^(left|right)(.*)$', n) or re.match(r'^(l|r)_(.*)$', n)
    if m:
        s = '_l' if m[1][0] == 'l' else '_r'; r = m[2].strip('_')
        if r.startswith('hand') and r != 'hand':
            j = re.search(r'(\d)', r); k = int(j[1]) if j else 1
            return ('thumb' if 'thumb' in r else 'fing1' if k == 1 else 'fing2') + s
        if r == 'hand': return 'hand' + s
        return next((b + s for a, b in SIDE if r.startswith(a)), None)
    if n.startswith('hips') or n == 'pelvis': return 'hips'
    if n.startswith('spine'): return 'spine' if n in ('spine', 'spine0', 'spine00') else 'chest'
    if n.startswith('neck'): return 'neck'
    if n.startswith('head'): return 'head'
    return None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--tall', type=float, default=1.8); a = ap.parse_args(); J, B = read(a.src)
    def get(i): c = J['accessors'][i]; v = J['bufferViews'][c['bufferView']]; k = NC[c['type']]; d = np.dtype(TY[c['componentType']]); o = v.get('byteOffset', 0) + c.get('byteOffset', 0); st = v.get('byteStride', 0) or k * d.itemsize; return np.ndarray((c['count'], k), d, bytes(B), o, (st, d.itemsize)).copy()
    def put(x, kind, target=None):
        B.extend(b'\0' * (-len(B) % 4)); v = dict(buffer=0, byteOffset=len(B), byteLength=x.nbytes); B.extend(np.ascontiguousarray(x).tobytes())
        if target: v['target'] = target
        c = dict(bufferView=len(J['bufferViews']), componentType={'f': 5126, 'H': 5123, 'B': 5121, 'I': 5125}[x.dtype.char], count=len(x), type=kind); J['bufferViews'].append(v)
        if kind == 'VEC3': c['min'], c['max'] = x.min(0).tolist(), x.max(0).tolist()
        J['accessors'].append(c); return len(J['accessors']) - 1
    if not J.get('skins'): raise SystemExit('no skeleton in this file: rig it first')
    skin = J['skins'][0]; theirs = [J['nodes'][j].get('name', '') for j in skin['joints']]; bind = np.linalg.inv(get(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)); pos = bind[:, :3, 3]; up = {c: i for i, n in enumerate(J['nodes']) for c in n.get('children', [])}
    to = [ours(n) for n in theirs]
    for i, j in enumerate(skin['joints']):                              # an extra bone (hair, a coat's hem) goes with whatever it hangs from
        k = j
        while to[i] is None and k in up:
            k = up[k]
            if k in skin['joints']: to[i] = ours(theirs[skin['joints'].index(k)])
    to = [t or 'hips' for t in to]; first = {}
    for i, t in enumerate(to):
        if ours(theirs[i]) == t and (t not in first or (t.startswith('fing') and 'middle' in theirs[i].lower())): first[t] = i
    lost = [n for n in ('hips', 'spine', 'chest', 'neck', 'head', 'clav_l', 'arm_l', 'fore_l', 'hand_l', 'thigh_l', 'shin_l', 'foot_l', 'clav_r', 'arm_r', 'fore_r', 'hand_r', 'thigh_r', 'shin_r', 'foot_r') if n not in first]
    if lost: raise SystemExit('bones I cannot find in it: %s. It has: %s' % (', '.join(lost), ', '.join(theirs[:30])))
    body = [(i, n) for i, n in enumerate(J['nodes']) if 'mesh' in n]; prims = [p for _, n in body for p in J['meshes'][n['mesh']]['primitives']]; V = [get(p['attributes']['POSITION']).astype(float) for p in prims]; A = np.concatenate(V)
    k = a.tall / np.ptp(A[:, 1]); hd = pos[first['head']]; mid = np.array([hd[0], A[:, 1].min(), 0]); place = lambda x: (x - mid) * k; at = {t: place(pos[i]) for t, i in first.items()}
    if at['arm_l'][0] < at['arm_r'][0]: raise SystemExit('its left is on our right: it faces away. Turn it to face +Z')
    at['root'] = np.zeros(3)
    for s, x in ('_l', 1), ('_r', -1):
        at['twist' + s] = (at['fore' + s] + at['hand' + s]) / 2; on = at['hand' + s] - at['fore' + s]; on /= np.linalg.norm(on)
        at.setdefault('fing1' + s, at['hand' + s] + on * .085); at.setdefault('fing2' + s, at['hand' + s] + on * .13); at.setdefault('thumb' + s, at['hand' + s] + on * .03 + [0, 0, .03]); at['eye' + s] = at['head'] + [.032 * x, .09, .08]
    order = ['root', 'spine', 'neck', 'head', 'eye_l', 'eye_r', 'hips', 'chest'] + [b + s for s in ('_l', '_r') for b in ('clav', 'arm', 'fore', 'twist', 'hand', 'fing1', 'fing2', 'thumb', 'thigh', 'shin', 'foot')]; slot = {n: i for i, n in enumerate(order)}; col = np.array([slot[t] for t in to])
    # a figure made with its arms out (T or A) lets them hang, a little at a time, so its shoulders keep their flesh; ours all rest like that
    ARM = ('arm', 'fore', 'twist', 'hand', 'fing1', 'fing2', 'thumb'); turns = []
    def about(ax, th): x, y, z = ax; K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K
    for s, x in ('_l', 1), ('_r', -1):
        for b, tip, want in (('arm', 'fore', (.26 * x, -.96, -.08)), ('fore', 'hand', (.18 * x, -.95, .25))):
            d, w_ = at[tip + s] - at[b + s], np.array(want); d = d / np.linalg.norm(d); w_ = w_ / np.linalg.norm(w_); ax = np.cross(d, w_); th = np.arctan2(np.linalg.norm(ax), d @ w_)
            if th < np.radians(12): continue
            goes = [c + s for c in ARM[ARM.index(b):]]; R = about(ax / np.linalg.norm(ax), th / 14); c = at[b + s].copy(); turns.append((goes, R, c)); print('%s comes down %.0f degrees' % (b + s, np.degrees(th)))
            for g in goes: at[g] = np.linalg.matrix_power(R, 14) @ (at[g] - c) + c
    for p, v in zip(prims, V):
        q = p['attributes']; jo, we = get(q['JOINTS_0']).astype(int), get(q['WEIGHTS_0']); we = we.astype('f') / (1 if we.dtype.char == 'f' else np.iinfo(we.dtype).max); n = len(v); full = np.zeros((n, len(order)), 'f'); np.add.at(full, (np.arange(n)[:, None], col[jo]), we); full /= np.maximum(full.sum(1, keepdims=True), 1e-9); x = place(v); nn = get(q['NORMAL']).astype(float) if 'NORMAL' in q else None
        for goes, R, c in turns:
            w_ = full[:, [slot[g] for g in goes]].sum(1, keepdims=True)
            for _ in range(14):
                x = x + w_ * ((x - c) @ R.T + c - x)
                if nn is not None: nn = nn + w_ * (nn @ R.T - nn); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
        if nn is not None: q['NORMAL'] = put(nn.astype('f'), 'VEC3', 34962)
        for s in '_l', '_r':                                            # the lower half of a forearm goes with its twist
            d = at['hand' + s] - at['fore' + s]; u = np.clip(((x - at['fore' + s]) @ d) / (d @ d), 0, 1); sh = np.clip((u - .15) / .7, 0, 1); f = full[:, slot['fore' + s]]; full[:, slot['twist' + s]] += f * sh; full[:, slot['fore' + s]] = f * (1 - sh)
        top = np.argsort(-full, 1)[:, :4]; tw = np.take_along_axis(full, top, 1); tw /= np.maximum(tw.sum(1, keepdims=True), 1e-9); q['POSITION'] = put(x.astype('f'), 'VEC3', 34962); q['JOINTS_0'] = put(top.astype(np.uint8), 'VEC4', 34962); q['WEIGHTS_0'] = put(tw.astype('f'), 'VEC4', 34962)
        for e in ('JOINTS_1', 'WEIGHTS_1', 'TANGENT'): q.pop(e, None)
    for p in prims: p.pop('extensions', None)
    J['meshes'] = [dict(name='Body', primitives=prims)]; J['nodes'] = [dict(name='Body', mesh=0, skin=0)] + [dict(name=n, translation=(at[n] - (at[UP[n]] if n in UP else 0)).tolist()) for n in order]
    for n in order:
        if n in UP: J['nodes'][1 + slot[UP[n]]].setdefault('children', []).append(1 + slot[n])
    M = np.tile(np.eye(4, dtype='f'), (len(order), 1, 1)); M[:, 3, :3] = -np.array([at[n] for n in order]); J['skins'] = [dict(joints=[1 + i for i in range(len(order))], skeleton=1, inverseBindMatrices=put(M.reshape(-1, 16), 'MAT4'))]; J['scenes'] = [dict(nodes=[0, 1])]; J['scene'] = 0; J.pop('animations', None)
    B.extend(b'\0' * (-len(B) % 4)); J['buffers'] = [dict(byteLength=len(B))]; t = json.dumps(J).encode(); t += b' ' * (-len(t) % 4)
    with open(a.out, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(B)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B))
    print('%d of their bones became %d of ours, %.1f MB' % (len(theirs), len(order), len(B) / 1e6))


if __name__ == '__main__':
    main()
