#!/usr/bin/env python3
"""lift.py — take one thing out of a laid shot, so that it can move: a parked car that drives away.

What it carries is still Andy's painting. The side of it no painting shows is the shown side turned over.
The ground it stood on is the same painting with the thing painted out ("ground": which painting, how far beside it to look, and what wet ground looks like there).

  python3 godot/tools/splat/lift.py --shot v5_riverfront.rise --as v5_riverfront.leaves [--dir godot/assets/3d/splats]

What to take stands in tools/splat/shots/NAME.lifts.json: {"leaves": {"from": "rise", "thing": "sedan", "box": [[x,y,z],[x,y,z]], "over": "z", "middle": 8.0}}
"""
import argparse, gzip, json, os, struct
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); GODOT = os.path.dirname(os.path.dirname(HERE))


def read(path):
    f = open(path, 'rb'); assert f.read(4) == b'MML1'; h = json.loads(f.read(struct.unpack('<I', f.read(4))[0])); d = {}
    for n, stored, whole in h['parts']: raw = f.read(stored); d[n] = (gzip.decompress(raw) if whole else raw, bool(whole))
    return h, d


def write(path, h, d):
    body = b''; h['parts'] = []
    for n, (raw, pack) in d.items(): s = gzip.compress(raw, 7, mtime=0) if pack else raw; h['parts'].append([n, len(s), len(raw) if pack else 0]); body += s
    j = json.dumps(h).encode(); open(path, 'wb').write(b'MML1' + struct.pack('<I', len(j)) + j + body)


def under(h, d, s, at, ix, T, mine, paints):
    """the ground it hid: the painting it stands in with the thing painted out, laid down only where it stood; everything beside it stays as painted"""
    import cv2, lay_room as L
    G = s['ground']; k = G['painting']; pic = cv2.imdecode(np.frombuffer(paints[k], np.uint8), 1); H, W = pic.shape[:2]; c = h['cams'][k]; ax, ab, bk = (np.array([c[3 + i], c[6 + i], c[9 + i]]) for i in range(3))
    def on(p): q = p - np.array(c[:3]); z = np.maximum(-(q @ bk), .01); return np.stack([((q @ ax) / c[12] / z * .5 + .5) * W, (.5 - (q @ ab) / c[13] / z * .5) * H], -1)
    m = np.zeros((H, W), np.uint8)
    for t in on(T[mine]): cv2.fillConvexPoly(m, np.round(t).astype(np.int32), 255)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, L.ball(9)); m = np.maximum(cv2.dilate(m, L.ball(9)), cv2.dilate(np.roll(m, 14, 0), L.ball(8)))      # and the dark it throws before itself
    o = L.fill(pic, m, None, G['ways']).astype(np.float32); lum = o @ np.array([.15, .55, .3], np.float32)
    # wet asphalt has one colour for each brightness, dark blue to amber: what came from under the red letters takes it too
    y0, y1, x0, x1 = G['like']; a = pic[y0:y1, x0:x1].reshape(-1, 3).astype(np.float32); la = a @ np.array([.15, .55, .3], np.float32); at_ = np.arange(4, 200, 8.); hue = np.array([(a[abs(la - v) < 8] / np.maximum(la[abs(la - v) < 8], 1)[:, None]).mean(0) if (abs(la - v) < 8).sum() > 40 else [np.nan] * 3 for v in at_]); ok = ~np.isnan(hue[:, 0])
    o = np.stack([lum * np.interp(lum, at_[ok], hue[ok, i]) for i in range(3)], -1); al = cv2.GaussianBlur(cv2.dilate(m, L.ball(3)), (0, 0), 4)
    ys, xs = np.where(al > 0); bx = [int(max(xs.min() - 4, 0)), int(max(ys.min() - 4, 0)), int(min(xs.max() + 5, W)), int(min(ys.max() + 5, H))]; crop = np.dstack([np.clip(o, 0, 255), al]).astype(np.uint8)[bx[1]:bx[3], bx[0]:bx[2]]
    h['under'] = {'painting': k, 'part': [bx[0] / W, bx[1] / H, (bx[2] - bx[0]) / W, (bx[3] - bx[1]) / H]}; d['under_picture'] = (cv2.imencode('.webp', crop, [cv2.IMWRITE_WEBP_QUALITY, 95])[1].tobytes(), False)
    # a flat sheet of its own over the place: under a parked car the ground was never seen, and the set has a hole there
    lo, hi = np.array(s['box'], float); st = .25; gx, gz = np.meshgrid(np.arange(lo[0] - 6, hi[0] + 6, st), np.arange(lo[2] - 6, hi[2] + 6, st)); n1, n0 = gx.shape; P = np.stack([gx, np.full_like(gx, s['stands'][1]), gz], -1).reshape(-1, 3); q = np.round(on(P)).astype(int)
    see = (q >= 0).all(1) & (q[:, 0] < W) & (q[:, 1] < H) & (((P - np.array(c[:3])) @ bk) < -.5); v = np.zeros(len(q), bool); v[see] = cv2.dilate(al, L.ball(40))[q[see, 1], q[see, 0]] > 0
    a0 = (np.arange(n1 - 1)[:, None] * n0 + np.arange(n0 - 1)).reshape(-1); F = np.concatenate([np.stack([a0, a0 + 1, a0 + n0], 1), np.stack([a0 + 1, a0 + n0 + 1, a0 + n0], 1)]); F = F[v[F].any(1)]; v2, i2 = np.unique(F, return_inverse=True)
    all_ = np.frombuffer(d['paint'][0], np.float32).reshape(-1, 4); flat = np.unique(ix[(abs(T[..., 1] - s['stands'][1]) < .025).all(1)]); g = all_[flat]; w = g[:, 0].astype(int); one = (w % 256 == k) & (w // 65536 == k); gain = np.median(g[one][:, 1:], 0) if one.any() else np.ones(3)
    up = P[v2] + [0, .034, 0]; cu = np.tile(np.r_[k * (1 + 256 + 65536), gain], (len(v2), 1)); uv = np.tile([4., 0.], (len(v2), 1)); print('ground: %d pieces, light %s' % (len(F), gain))
    for n, a_ in (('under_at', up.astype(np.float32)), ('under_paint', cu.astype(np.float32)), ('under_uv', uv.astype(np.float32)), ('under_index', i2.reshape(-1).astype(np.int32))): d[n] = (np.ascontiguousarray(a_).tobytes(), True)


def lift(h, d, s, paints=None):
    at = np.frombuffer(d['at'][0], np.float32).reshape(-1, 3); ix = np.frombuffer(d['index'][0], np.int32).reshape(-1, 3); lo, hi = np.array(s['box'], float); T = at[ix]
    mine = ((T > lo) & (T < hi)).all((1, 2)) & (T[..., 1].max(1) > s['stands'][1] + .03); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); ax = 'xyz'.index(s['over']); mid = s['middle']; good = s.get('shown', 1)
    c = T.mean(1); side = (c[:, ax] - mid) * good
    # what faces away on the far half goes; the near half's sides, turned over, take its place
    ny = abs(n[:, ax]) > .35; keep = mine & ~(ny & (side < 0)); twin = mine & ny & (side > 0)
    v0, i0 = np.unique(ix[keep], return_inverse=True); v1, i1 = np.unique(ix[twin], return_inverse=True)
    P, Q = at[v0].copy(), at[v1].copy(); Q[:, ax] = 2 * mid - Q[:, ax]
    # a piece looks itself up in the painting where it was painted: the turned one has to remember where that was
    was = np.concatenate([at[v0], at[v1]]).astype(np.float32); cu, uv = (np.frombuffer(d[k][0], np.float32).reshape(len(at), -1) for k in ('paint', 'uv')); g = lambda a: np.concatenate([a[v0], a[v1]])
    if s.get('ground'): under(h, d, s, at, ix, T, mine, paints)
    d['index'] = (ix[~mine].astype(np.int32).tobytes(), True)
    for k, a in (('thing_at', np.concatenate([P, Q]).astype(np.float32)), ('thing_was', was), ('thing_paint', g(cu)), ('thing_uv', g(uv)), ('thing_index', np.concatenate([i0.reshape(-1), i1.reshape(-1) + len(v0)]).astype(np.int32))): d[k] = (np.ascontiguousarray(a).tobytes(), True)
    h['thing'] = {'name': s['thing'], 'stands': s['stands']}; print('%s: %d pieces lifted, %d turned over' % (s['thing'], keep.sum(), twin.sum())); return h, d


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--place', required=True); ap.add_argument('--dir', default=os.path.join(GODOT, 'assets/3d/splats')); a = ap.parse_args()
    for to, s in json.load(open(os.path.join(HERE, 'shots', a.place + '.lifts.json'))).items():
        if to[0] == '_': continue
        h, d = read(os.path.join(a.dir, '%s.%s.laid.bin' % (a.place, s['from']))); lift(h, d, s, [v[0] for v in read(os.path.join(a.dir, a.place + '.paints.bin'))[1].values()]); write(os.path.join(a.dir, '%s.%s.laid.bin' % (a.place, to)), h, d)


if __name__ == '__main__': main()
