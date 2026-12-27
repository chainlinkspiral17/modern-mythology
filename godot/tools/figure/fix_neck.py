#!/usr/bin/env python3
"""fix_neck.py — the jaw belongs to the skull (draft 1, 2026-12-24).

SUPERSEDED (2026-12-27) by solid_body.py, which needs no numbers. Kept for figures made with it.

Andy: "John's model is looking deformed. His jaw looks broken, too." The split
between the neck bone and the head bone ran level through the chin, so chin,
lower teeth and tongue stayed behind when a head turned. A skull ends along a
line that climbs from under the chin to behind the ears. This deals the pull of
the two bones out again along that line and leaves every other bone alone.

  python3 godot/tools/figure/fix_neck.py FIGURE_live.glb --chin 1.632,0.085 --throat 1.622,0.035 --nape 1.665,-0.085
Each is height,depth in metres: the chin's underside, where jaw turns into
throat, and where the skull ends at the back.
"""
import argparse, json, struct, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig_body import read


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('glb'); ap.add_argument('--out'); [ap.add_argument('--' + k, required=True) for k in ('chin', 'throat', 'nape')]; ap.add_argument('--soft', type=float, default=.05, help='how much neck, in metres, the turn is spread over'); a = ap.parse_args()
    J, B = read(a.glb); line = sorted((tuple(map(float, getattr(a, k).split(',')))[::-1] for k in ('chin', 'throat', 'nape')))      # depth, height
    zs, ys = map(np.array, zip(*line)); names = [J['nodes'][j].get('name') for j in J['skins'][0]['joints']]; ih, ik = names.index('head'), names.index('neck')
    TY = {5126: 'f', 5123: 'H', 5121: 'B'}; NC = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}
    def view(i): c = J['accessors'][i]; v = J['bufferViews'][c['bufferView']]; k = NC[c['type']]; return np.frombuffer(B, TY[c['componentType']], c['count'] * k, v.get('byteOffset', 0) + c.get('byteOffset', 0)).reshape(-1, k)
    seen, moved = set(), 0
    for m in J['meshes']:
        for p in m['primitives']:
            q = p['attributes']
            if q['WEIGHTS_0'] in seen: continue
            seen.add(q['WEIGHTS_0']); P, jo, we = view(q['POSITION']), view(q['JOINTS_0']), view(q['WEIGHTS_0']); n = len(P)
            W = np.zeros((n, len(names)), 'f'); np.add.at(W, (np.arange(n)[:, None], jo.astype(int)), we); s = W[:, ih] + W[:, ik]
            t = np.clip((P[:, 1] - (np.interp(P[:, 2], zs, ys) - a.soft)) / a.soft, 0, 1); t = t * t * (3 - 2 * t)
            if m.get('name') != 'Body' and not (s > .02).all() and s.max() < .02: continue
            was = W[:, ih].copy(); s = np.where(t > .999, np.maximum(s, W.sum(1) * (s > .02)), s); extra = s - W[:, ih] - W[:, ik]; W[:, ih] = s * t; W[:, ik] = s * (1 - t)
            if (extra > 1e-4).any(): r = extra > 1e-4; oth = [k for k in range(len(names)) if k not in (ih, ik)]; W[np.ix_(r, oth)] = 0
            top = np.argsort(-W, 1)[:, :4]; tw = np.take_along_axis(W, top, 1); tw /= np.maximum(tw.sum(1, keepdims=True), 1e-9); jo[:] = top.astype(jo.dtype); we[:] = tw; moved += int((np.abs(W[:, ih] - was) > .05).sum())
    t = json.dumps(J).encode(); t += b' ' * (-len(t) % 4)
    with open(a.out or a.glb, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(B)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B))
    print('%d corners changed hands' % moved)


if __name__ == '__main__':
    main()
