#!/usr/bin/env python3
"""pack_place.py — what lay_paint.py laid, as the two files the game reads (draft 1, 2026-12-24).

  NAME.paints.bin   the paintings themselves (WebP, full size), once for every shot of a place
  NAME.SHOT.laid.bin   the shape one shot sees, pointing into them; its sky; the neon

  python3 godot/tools/splat/pack_place.py --name v5_riverfront --laid DIR/wide,DIR/wheel --out godot/assets/3d/splats
Both start with "MML1", the length of a JSON header, the header, then what it lists: [name, bytes stored, bytes unpacked (0: not gzipped)].
"""
import argparse, gzip, json, os, shutil, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pics import webp, read




def write(path, head, parts):
    body = b''; head['parts'] = []
    for name, data, pack in parts: d = gzip.compress(data, 7, mtime=0) if pack else data; head['parts'].append([name, len(d), len(data) if pack else 0]); body += d
    h = json.dumps(head).encode(); open(path, 'wb').write(b'MML1' + struct.pack('<I', len(h)) + h + body); print('%s  %.1f MB' % (os.path.basename(path), os.path.getsize(path) / 1e6))


def used(z, K):
    """how much of the shot each painting covers"""
    i = z['ids'].ravel(); return np.bincount(i, minlength=256)[:K]


def shown(Z, cams, K, size):
    """which part of each painting the place really shows: the pieces that carry it, from where it was painted"""
    import cv2, lay_paint as lp
    w, h = size; L = lp.lib(); F = lp.F; out = np.zeros((K, h, w), np.uint8); ball = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    for z in Z:
        T = np.ascontiguousarray(z['T'], np.float32); A, I = np.empty((h, w), np.float32), np.empty((h, w), np.int32)
        for k in range(K):
            has = (z['ids'] == k).any(1)
            if not has.any(): continue
            for r, q in ((14, has), (44, has & (z['wet'] > 0) & (z['wet'] < 3))):
                if q.any(): t = np.ascontiguousarray(T[q]); L.see(F(t), len(t), F(np.ascontiguousarray(cams[k], np.float32)), w, h, F(A), F(I)); out[k] |= cv2.dilate((I >= 0).astype(np.uint8), ball(r))
    return out > 0


def only(pic, m):
    """a painting where the place shows it, and beyond that a soft carrying-on of its colours, so that no edge ever darkens"""
    import cv2
    a = pic.astype(np.float32) * m[..., None]; k = m.astype(np.float32); low = np.zeros_like(a); have = np.zeros(m.shape, np.float32); soft = lambda x, s: cv2.blur(cv2.blur(x, (s, s)), (s, s))
    for s in (15, 41, 121, 361, 1081): e = soft(k, s); g = np.clip(e * 4, 0, 1) * (1 - have); low += (soft(a, s) / np.maximum(e, 1e-3)[..., None]) * g[..., None]; have += g
    return np.where(m[..., None], pic, np.clip(low, 0, 255)).astype(np.uint8)


def one(job):
    a, d, order, at, own, cams, size = job; z = dict(np.load(d + '/laid.npz')); more = z['cams']; z['cams'] = np.concatenate([more, cams[len(more):]])
    T, ids, M, fill = z['T'], at[z['ids']].astype(np.uint8), z['M'], z['fill']; n = len(T); mine = ids[:, 0] == 254; same = (ids[:, :1] == ids).all(1) & ~mine; wet = z['wet'] if 'wet' in z else np.zeros(n, np.uint8)
    tag = np.where(same[:, None], 3, [[0, 1, 2]]); which = (ids.astype(np.int64) @ [1, 256, 65536]).astype(np.float32); gain = M.astype(np.float32).copy(); gain[same, :, 0] = np.stack([M[same, i, i] for i in range(3)], 1); gain[same, :, 1:] = 1
    bare = (ids == 255).any(1); col = np.zeros((n, 3, 3), np.int64); col[bare] = np.clip(np.round(fill[bare] / 3) * 3, 0, 255); s = np.array(size, np.float32); uv = np.stack([tag + 4. * wet[:, None], col @ [1, 256, 65536]], 2).astype(np.float32); uv[mine] = (fill[mine][..., :2] + .5) / s; gain[mine] = 1; gain[mine, :, 0] = fill[mine][..., 2]
    rec = np.concatenate([(np.round(T * 1024) / 1024).astype(np.float32), np.repeat(which[:, None, None], 3, 1), np.round(gain * 48) / 48, uv], 2).reshape(-1, 9); u, ix = np.unique(np.ascontiguousarray(rec).view('V36').ravel(), return_inverse=True); u = u.view(np.float32).reshape(-1, 9)
    parts = [('at', u[:, :3].tobytes(), True), ('paint', u[:, 3:7].tobytes(), True), ('uv', u[:, 7:].tobytes(), True), ('index', ix.reshape(-1, 3)[:, [0, 2, 1]].astype(np.int32).tobytes(), True)]; head = {'corners': len(u), 'pieces': n, 'cams': z['cams'][order].astype(float).round(6).tolist(), 'own': bool(own)}
    if os.path.exists(d + '/sky.png'): parts.append(('sky', webp(read(d + '/sky.png'), 92), False))
    if os.path.exists(d + '/neon.png'): parts.append(('light', webp(read(d + '/neon.png'), 94), False)); head['sign'] = json.load(open(d + '/neon.json'))
    write('%s/%s.%s.laid.bin' % (a.out, a.name, os.path.basename(d.rstrip('/'))), head, parts)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--name', required=True); ap.add_argument('--laid', required=True); ap.add_argument('--out', required=True); ap.add_argument('--mirror', help='the folder water_mirror.py wrote'); ap.add_argument('--tidy', action='store_true', help='the laid folders go afterwards: 200 MB a shot'); a = ap.parse_args(); shots = a.laid.split(','); Z = [{k: q[k] for k in ('cams', 'ids', 'T', 'wet')} for q in (np.load(d + '/laid.npz') for d in shots)]; P = np.load(shots[0] + '/paint.npy', mmap_mode='r'); K = len(Z[0]['cams']); need = np.zeros(K, bool)
    for z in Z: need |= used(z, K) > 0
    order = np.where(need)[0]; at = np.full(256, 255); at[order] = np.arange(len(order)); own = len(P) > K; at[254] = 254
    most = max((z['cams'] for z in Z), key=len); part = shown(Z, most, K, (P.shape[2], P.shape[1])); pics = [only(np.asarray(P[k]), part[k]) for k in order] + ([np.asarray(P[K])] if own else []); print('of the paintings the place shows', ' '.join('%d: %.0f%%' % (k + 1, 100 * part[k].mean()) for k in order))
    write('%s/%s.paints.bin' % (a.out, a.name), {'size': [P.shape[2], P.shape[1]], 'layers': len(pics), **({'river': json.load(open(a.mirror + '/mirror.json'))} if a.mirror else {})}, [('p%d' % i, webp(p), False) for i, p in enumerate(pics)] + ([('mirror', webp(read(a.mirror + '/mirror.png'), 92), False)] if a.mirror else []))
    import multiprocessing as mp
    with mp.get_context('fork').Pool(3) as pool: pool.map(one, [(a, d, order, at, own, Z[0]['cams'], (P.shape[2], P.shape[1])) for d in shots], 1)
    for d in shots if a.tidy else []: shutil.rmtree(d)


if __name__ == '__main__': main()
