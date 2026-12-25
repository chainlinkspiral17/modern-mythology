#!/usr/bin/env python3
"""mesh_to_splat_video.py — a speaking hero as a splat video.

DRAFT 1 (2026-12-24). One cloud of splats sits on the hero's skin, hair and
clothes; for every frame of a recorded line each splat is told how far it has
moved (the mouth shapes from resources/lipsync, a blink, a turn of the head).
The game plays it from one texture: no skeleton, no morphs, no mesh.

Output (<out>.splatvid.bin): "MMSV", u32 splats, u32 frames, f32 fps, u32 wide,
gzip(splats x 16 f32 + wide x rows x frames x RGB half). SplatScene.load_clip.
  python3 godot/tools/splat/mesh_to_splat_video.py --glb X_live.glb \
      --track godot/resources/lipsync/vol5_ch0_frasier.json --line 012 --out godot/assets/3d/splats/frasier_speaks
Draft 2 targets: colour that changes with the light, cloth that follows.
"""
import argparse, gzip, io, json, os, struct
import numpy as np
from PIL import Image


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--glb', required=True); ap.add_argument('--track', required=True); ap.add_argument('--line', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--count', type=int, default=48000); ap.add_argument('--fps', type=int, default=20); ap.add_argument('--from-y', type=float, default=1.28, help='metres: what is kept of the figure')
    a = ap.parse_args(); rng = np.random.default_rng(5)
    s = open(a.glb, 'rb').read(); n = struct.unpack('<I', s[12:16])[0]; j = json.loads(s[20:20 + n]); b = s[28 + n:]
    view = lambda i: b[j['bufferViews'][i].get('byteOffset', 0):][:j['bufferViews'][i]['byteLength']]
    def acc(i):
        q = j['accessors'][i]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[q['type']]; dt = {5126: 'f', 5125: 'I', 5123: 'H'}[q['componentType']]; o = np.zeros((q['count'], c), dt)
        if 'bufferView' in q: o = np.frombuffer(view(q['bufferView']), dt, q['count'] * c).reshape(-1, c).copy()
        if 'sparse' in q: o[np.frombuffer(view(q['sparse']['indices']['bufferView']), 'I')] = np.frombuffer(view(q['sparse']['values']['bufferView']), 'f').reshape(-1, 3)
        return o
    pics = {}
    def paint(mat, uv):
        t = j['materials'][mat]['pbrMetallicRoughness'].get('baseColorTexture')
        if t is None: return np.tile(j['materials'][mat]['pbrMetallicRoughness'].get('baseColorFactor', [.5] * 4)[:3], (len(uv), 1))
        k = j['textures'][t['index']]['source']
        if k not in pics: pics[k] = np.asarray(Image.open(io.BytesIO(view(j['images'][k]['bufferView']))).convert('RGB'))
        im = pics[k]; h, w = im.shape[:2]; return im[np.clip((uv[:, 1] * h).astype(int), 0, h - 1), np.clip((uv[:, 0] * w).astype(int), 0, w - 1)] / 255
    names = j['meshes'][0]['extras']['targetNames']; tr = json.load(open(a.track))[a.line]; F = int(np.ceil(tr['len'] * a.fps)); T = np.arange(F) / a.fps
    neck = np.zeros(3)
    for i, nd in enumerate(j['nodes'][:4]): neck += np.array(nd['translation'])
    # weights over time: the mouth from the track, two blinks, brows on the beats
    W = {k: np.interp(T * tr['fps'], np.arange(len(c)), np.array(c) / 100) for k, c in tr['curves'].items()}
    bump = lambda t0, up, down: np.clip(np.minimum((T - t0) / up, 1 - (T - t0 - up) / down), 0, 1)
    W['blink'] = np.maximum(bump(.25, .08, .2), bump(tr['len'] * .62, .08, .2)); W['brow_l'] = W['brow_r'] = np.clip(sum(q[1] * .5 * bump(q[0] - .1, .15, .5) for q in tr['beats']), 0, 1)
    nod = np.radians(1.2 * np.sin(T * 1.9) + sum(3.0 * q[1] * bump(q[0] - .05, .12, .4) for q in tr['beats'])); turn = np.radians(4 * np.sin(T * 1.1 + .5))
    P, N, C, M, H, A = [], [], [], [], [], []
    for mesh in j['meshes']:
        for p in mesh['primitives']:
            v = acc(p['attributes']['POSITION']); vn = acc(p['attributes']['NORMAL']); uv = acc(p['attributes']['TEXCOORD_0']); f = acc(p['indices']).reshape(-1, 3); w = acc(p['attributes']['WEIGHTS_0']); jn = acc(p['attributes']['JOINTS_0'])
            f = f[v[f][:, :, 1].min(1) > a.from_y]
            if len(f) == 0: continue
            ar = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2; nm = j['materials'][p['material']].get('name', '')
            c = v[f].mean(1); fine = {'face': 7, 'eyes': 26, 'teeth0': 12, 'teeth1': 12, 'tongue': 5, 'brow': 14, 'lashes': 14, 'frames': 9}.get(nm, 1.0) * np.where(c[:, 1] > neck[1], 1.6, 1) * np.where(vn[f[:, 0]][:, 2] < -.3, .15, 1)
            head = (w * (jn >= 3)).sum(1) if len(w) else 0
            A.append((v, vn, uv, f, ar * fine, fine, p, head, nm))
    tot = sum(x[4].sum() for x in A)
    for v, vn, uv, f, wt, fine, p, head, nm in A:
        k = int(round(a.count * wt.sum() / tot))
        if k < 1: continue
        t = rng.choice(len(f), k, p=wt / wt.sum()); r = rng.random((k, 2)); r = np.where(r.sum(1, keepdims=True) > 1, 1 - r, r); bc = np.c_[1 - r.sum(1), r]
        g = lambda x: (x[f[t]] * bc[..., None]).sum(1)
        P.append(g(v)); N.append(g(vn)); C.append(paint(p['material'], g(uv))); H.append((head[f[t]] * bc).sum(1))
        S_ = np.sqrt(tot / a.count / (fine[t] if np.ndim(fine) else fine)) * .92; M.append((np.stack([sum(W[m][i] * D for m, D in dl) for i in range(F)]) if (dl := [(m, g(acc(p['targets'][names.index(m)]['POSITION']))) for m in W if m in names]) else np.zeros((F, k, 3))) if 'targets' in p else np.zeros((F, k, 3)))
        A[0] = A[0]; H[-1] = np.c_[H[-1], S_ * np.ones(k)]
    P, N, C, H, M = np.concatenate(P), np.concatenate(N), np.concatenate(C), np.concatenate(H), np.concatenate(M, 1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    hd, size = H[:, 0], H[:, 1]
    for i in range(F):                     # the head turns about the neck
        q = P + M[i]; d = q - neck; c, s_ = np.cos(turn[i]), np.sin(turn[i]); cp, sp = np.cos(nod[i]), np.sin(nod[i])
        R = np.array([[c, 0, s_], [0, 1, 0], [-s_, 0, c]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]); M[i] = (q * (1 - hd[:, None]) + (d @ R.T + neck) * hd[:, None]) - P
    key = np.array([-.45, .55, .70]); key /= np.linalg.norm(key); lit = .34 + .78 * np.clip(N @ key, 0, 1)[:, None] * [1.0, .90, .78] + .30 * np.clip(N @ [.9, .1, -.4], 0, 1)[:, None] * [.45, .62, 1.0]
    col = np.clip(C * lit * 1.12, 0, 1); mid = np.array([neck[0], neck[1] + .13, neck[2] + .03]); P = P - mid
    o = np.argsort(P[:, 2]); P, N, col, size, M = P[o], N[o], col[o], size[o], M[:, o]
    t = np.cross(N, np.where(np.abs(N[:, 1:2]) > .9, [[1., 0, 0]], [[0, 1., 0]])); t /= np.linalg.norm(t, axis=1, keepdims=True); bb = np.cross(N, t); X = np.zeros((len(P), 16), 'f')
    X[:, [0, 4, 8]] = t * size[:, None]; X[:, [1, 5, 9]] = bb * size[:, None]; X[:, [2, 6, 10]] = N * .0006; X[:, [3, 7, 11]] = P; X[:, 12:15] = col; X[:, 15] = .96
    wide = 1024; rows = -(-len(P) // wide); mv = np.zeros((F, rows * wide, 3), np.float16); mv[:, :len(P)] = M
    with open(a.out + '.splatvid.bin', 'wb') as fo: fo.write(b'MMSV' + struct.pack('<IIfI', len(P), F, a.fps, wide) + gzip.compress(X.tobytes() + mv.tobytes(), 6))
    print('%d splats, %d frames, %.1f MB' % (len(P), F, os.path.getsize(a.out + '.splatvid.bin') / 1e6))


if __name__ == '__main__':
    main()
