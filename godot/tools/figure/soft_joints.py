#!/usr/bin/env python3
"""soft_joints.py — flesh that stays on the bone (draft 1, 2026-12-24).

Andy: "I am seeing characters lose mass and deflate and twist like paper at the
joints." A bone's pull fades into the next one's along a straight line between
the two places, so a limb thins where they meet: by a third at a bent knee, to
half at a forearm turned over. The cure is the one film riggers use: more bones
between. A turn along a limb is dealt out over four small ones and a bend over
three at the joint, so no two neighbours are ever far apart. BodyPlay moves
them; a figure without them still works. Every limb is dealt again by where a
point lies along it; what else pulls on it (a coat, a shoulder) keeps its share.

  python3 godot/tools/figure/soft_joints.py FIGURE_live.glb [--out FILE]
Check with joints.py.
"""
import argparse, json, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig_body import read
TY = {5126: 'f', 5125: 'I', 5123: 'H', 5121: 'B'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
# new bone: (hangs from, sits at, share of the way toward the next bone's place)
NEW = {'delt': ('clav', 'arm', 0), 'deltb': ('clav', 'arm', 0), 'arma': ('clav', 'arm', 0), 'armb': ('clav', 'arm', 0), 'elba': ('arm', 'fore', 0), 'elbb': ('arm', 'fore', 0), 'elbc': ('arm', 'fore', 0), 'forea': ('fore', 'fore', .3), 'twista': ('fore', 'fore', .75),
       'knea': ('thigh', 'shin', 0), 'kneb': ('thigh', 'shin', 0), 'knec': ('thigh', 'shin', 0)}
# along the limb, in bones (1.0 is the elbow, the knee): who holds a point there. The numbers after a joint are centimetres from it
ARM = [('delt', 0, -1), ('deltb', 0, 3), ('arma', 0, 8), ('armb', .6, 0), ('arm', 1, -6), ('elba', 1, -2.6), ('elbb', 1, 0), ('elbc', 1, 2.6), ('fore', 1, 6), ('forea', 1.42, 0), ('twist', 1.66, 0), ('twista', 1.86, 0), ('hand', 2, 0)]
LEG = [('thigh', 0, 0), ('thigh', 1, -9), ('knea', 1, -4), ('kneb', 1, 0), ('knec', 1, 4), ('shin', 1, 9)]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('glb'); ap.add_argument('--out'); a = ap.parse_args(); J, B = read(a.glb); names = [n.get('name') for n in J['nodes']]
    if 'elbb_l' in names: raise SystemExit('this one has soft joints already')
    def get(i): c = J['accessors'][i]; v = J['bufferViews'][c['bufferView']]; k = NC[c['type']]; return np.frombuffer(bytes(B), TY[c['componentType']], c['count'] * k, v.get('byteOffset', 0) + c.get('byteOffset', 0)).reshape(-1, k).copy()
    def over(i, x):                                                     # the new list lies where the old one lay when it fits
        c = J['accessors'][i]; v = J['bufferViews'][c['bufferView']]; o = v.get('byteOffset', 0) + c.get('byteOffset', 0); b = x.astype(TY[c['componentType']]).tobytes(); B[o:o + len(b)] = b
    skin = J['skins'][0]; jn = [names[j] for j in skin['joints']]; ibm = get(skin['inverseBindMatrices']).reshape(-1, 4, 4); at = {n: -ibm[i, 3, :3].astype(float) for i, n in enumerate(jn)}; first = len(J['nodes']); add = []
    for s in '_l', '_r':
        for n, (up, here, u) in NEW.items():
            p = at[here + s] + u * (at['hand' + s] - at['fore' + s]); at[n + s] = p; k = len(J['nodes']); J['nodes'].append(dict(name=n + s, translation=(p - at[up + s if up != 'hips' else up]).tolist())); J['nodes'][names.index(up + s if up != 'hips' else up)].setdefault('children', []).append(k); add.append(n + s)
    M = np.tile(np.eye(4, dtype='f'), (len(add), 1, 1)); M[:, 3, :3] = -np.array([at[n] for n in add]); x = np.r_[ibm, M].astype('f').tobytes(); B.extend(b'\0' * (-len(B) % 4)); J['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=len(x))); B.extend(x)
    J['accessors'].append(dict(bufferView=len(J['bufferViews']) - 1, componentType=5126, count=len(ibm) + len(add), type='MAT4')); skin['inverseBindMatrices'] = len(J['accessors']) - 1; skin['joints'] += list(range(first, first + len(add))); jn += add; slot = {n: i for i, n in enumerate(jn)}
    from joints import along
    done = set()
    for p in next(m for m in J['meshes'] if m['name'] == 'Body')['primitives']:
        q = p['attributes']
        if q['JOINTS_0'] in done: continue
        done.add(q['JOINTS_0']); P, jo, we = get(q['POSITION']).astype(float), get(q['JOINTS_0']).astype(int), get(q['WEIGHTS_0']); n = len(P); full = np.zeros((n, len(jn)), 'f'); np.add.at(full, (np.arange(n)[:, None], jo), we)
        for s in '_l', '_r':
            for chain, olds, plan in ((['arm', 'fore', 'hand', 'fing2'], ['arm', 'fore', 'twist'], ARM), (['thigh', 'shin', 'foot'], ['thigh', 'shin'], LEG)):
                rest = np.array([at[c + s] for c in chain]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(rest, axis=0), axis=1))]; own = [slot[o + s] for o in olds]; k = np.where(full[:, own].sum(1) > 0)[0]; t = along(P[k], rest)[0]; share = full[np.ix_(k, own)].sum(1)
                hand = slot['hand' + s]; near = plan is ARM
                if near: wrist = full[k, hand] * (t < L[2]); share = share + wrist; full[k, hand] -= wrist                # the hand's own flesh stays the hand's
                full[np.ix_(k, own)] = 0; xs = np.array([np.interp(u, range(len(L)), L) + c / 100 for _, u, c in plan]); f = np.interp(t, xs, np.arange(len(xs))); i = np.floor(f).astype(int).clip(0, len(xs) - 2); u = f - i; ids = np.array([slot[b + s] for b, _, _ in plan])
                np.add.at(full, (k, ids[i]), share * (1 - u)); np.add.at(full, (k, ids[i + 1]), share * u)
        top = np.argsort(-full, 1)[:, :4]; tw = np.take_along_axis(full, top, 1); lost = 1 - tw.sum(1); tw /= tw.sum(1, keepdims=True); over(q['JOINTS_0'], top); over(q['WEIGHTS_0'], tw); print('%d points, at most %.0f%% of a pull left out' % (n, 100 * lost.max()))
    B.extend(b'\0' * (-len(B) % 4)); J['buffers'][0]['byteLength'] = len(B); t = json.dumps(J).encode(); t += b' ' * (-len(t) % 4)
    with open(a.out or a.glb, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(B)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B))
    print('%d bones' % len(jn))


if __name__ == '__main__':
    main()
