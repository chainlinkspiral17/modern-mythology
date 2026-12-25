#!/usr/bin/env python3
"""rig_plain.py — a Meshy hero as it came, made ready for rig_body.py: 1.8 m
tall, feet at 0, its middle at x 0, and the first bones (root, spine, neck,
head) with weights by height. DRAFT 1 (2026-12-24): the Stranger, whose face
stays in his hood. A hero who speaks goes through wrap_hero.py instead.

  python3 tools/figure/rig_plain.py in.glb out.glb --neck 1.50,-.04 --head 1.60,-.02 [--tall 1.8] [--soft .035]
"""
import argparse, json, struct
import numpy as np


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--neck', required=True); ap.add_argument('--head', required=True); ap.add_argument('--tall', type=float, default=1.8); ap.add_argument('--soft', type=float, default=.035); a = ap.parse_args()
    b = open(a.src, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = bytearray(b[28 + n:]); B = B[:J['buffers'][0]['byteLength']]
    assert len(J['meshes']) == 1 and not J.get('skins') and 'KHR_draco_mesh_compression' not in J.get('extensionsRequired', []), 'one plain mesh, please'
    def view(i): c = J['accessors'][i]; v = J['bufferViews'][c['bufferView']]; assert 'byteStride' not in v or v['byteStride'] == 12; o = v.get('byteOffset', 0) + c.get('byteOffset', 0); return np.frombuffer(bytes(B[o:o + 12 * c['count']]), '<f4').reshape(-1, 3).copy(), o
    def put(x, kind, ct, target=None):
        B.extend(b'\0' * (-len(B) % 4)); v = dict(buffer=0, byteOffset=len(B), byteLength=x.nbytes); B.extend(x.tobytes())
        if target: v['target'] = target
        J['bufferViews'].append(v); J['accessors'].append(dict(bufferView=len(J['bufferViews']) - 1, componentType=ct, count=len(x), type=kind)); return len(J['accessors']) - 1
    prims = J['meshes'][0]['primitives']; V = [view(p['attributes']['POSITION']) for p in prims]; A = np.concatenate([v for v, _ in V]); k = a.tall / np.ptp(A[:, 1]); head = A[A[:, 1] > A[:, 1].max() - .12 * np.ptp(A[:, 1])]; mid = (head[:, 0].min() + head[:, 0].max()) / 2
    ny, nz = map(float, a.neck.split(',')); hy, hz = map(float, a.head.split(',')); at = {'root': (0, 0, 0), 'spine': (0, 1.0, 0), 'neck': (0, ny, nz), 'head': (0, hy, hz)}
    for p, (v, o) in zip(prims, V):
        v = ((v - [mid, A[:, 1].min(), 0]) * k).astype('<f4'); B[o:o + v.nbytes] = v.tobytes(); c = J['accessors'][p['attributes']['POSITION']]; c['min'], c['max'] = v.min(0).tolist(), v.max(0).tolist()
        s = lambda y: np.clip((v[:, 1] - y) / a.soft / 2 + .5, 0, 1); hd, nk = s(hy), s(ny); w = np.stack([1 - nk, nk - np.minimum(nk, hd), np.minimum(nk, hd), 0 * nk], 1).astype('<f4')
        wide = np.hypot(v[:, 0], v[:, 2] - nz) > .20; w[wide & (v[:, 1] < hy + .05)] = [1, 0, 0, 0]      # shoulders and collar stay with the chest
        p['attributes']['JOINTS_0'] = put(np.tile(np.array([[1, 2, 3, 0]], np.uint8), (len(v), 1)), 'VEC4', 5121, 34962); p['attributes']['WEIGHTS_0'] = put(w, 'VEC4', 5126, 34962)
    J['meshes'][0]['name'] = 'Body'; o = 1; names = ['root', 'spine', 'neck', 'head', 'eye_l', 'eye_r']; at['eye_l'], at['eye_r'] = (.03, hy + .08, hz + .08), (-.03, hy + .08, hz + .08); up = {'spine': 'root', 'neck': 'spine', 'head': 'neck', 'eye_l': 'head', 'eye_r': 'head'}
    J['nodes'] = [dict(name='Body', mesh=0, skin=0)] + [dict(name=q, translation=(np.array(at[q]) - at.get(up.get(q), (0, 0, 0))).tolist()) for q in names]
    for c, p in up.items(): J['nodes'][o + names.index(p)].setdefault('children', []).append(o + names.index(c))
    M = np.tile(np.eye(4, dtype='<f4'), (6, 1, 1)); M[:, 3, :3] = -np.array([at[q] for q in names]); J['skins'] = [dict(joints=[o + i for i in range(6)], skeleton=o, inverseBindMatrices=put(M.reshape(-1, 16), 'MAT4', 5126))]; J['scenes'] = [dict(nodes=[0, o])]; J['scene'] = 0; J.pop('animations', None)
    B.extend(b'\0' * (-len(B) % 4)); J['buffers'][0]['byteLength'] = len(B); t = json.dumps(J).encode(); t += b' ' * (-len(t) % 4)
    with open(a.out, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(B)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B))
    print('%.1f MB, %d corners, scaled by %.3f' % (len(B) / 1e6, len(A), k))


if __name__ == '__main__':
    main()
