#!/usr/bin/env python3
"""set_tidy.py — a last look over a painted set: its tiled floor, and furniture that stands there more than once (2027-01-01).

Andy, of the diner played from inside: a chair and a table were drawn long across the floor behind them. The twelve paintings were laid on
the set from where they were painted; where a painter put a chair leg a finger's breadth beside the set's own, its paint went past the leg and
onto the floor behind it, metres long, and nobody saw it while the camera stood where the paintings had.

So, on the finished file (the .set.bin that paint_set.py wrote), and only where it is wrong:
  tiles    floor that a painting saw only right beside something standing in front of it is thrown away, and that tile wears the paint of
           another tile of its colour, a clean one from nearby, in its own light
  same     tables and chairs that are the same three times over: each spot takes its paint from whichever of them was seen best

  python3 set_tidy.py --set NAME.set.bin --views DIR --painted DIR/painted --plan tools/splat/fixes/diner_counter.tidy.json
"""
import argparse, gzip, json, os, struct, sys, time
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from angle_tool import View
from paint_set import bc1
T0 = time.time()
def say(*a): print('%5.1f s ' % (time.time() - T0), *a, flush=True)


def unbc1(b, w, h):
    """BC1 back to a picture (h, w, 3), its sides filled up to fours"""
    bw, bh = (w + 3) // 4, (h + 3) // 4; q = np.frombuffer(b, '<u4').reshape(-1, 2); a, z = q[:, 0] & 0xffff, q[:, 0] >> 16
    def c(v): return np.stack([(v >> 11) * (255 / 31), (v >> 5 & 63) * (255 / 63), (v & 31) * (255 / 31)], 1).astype('f')
    A, Z = c(a), c(z); four = (a > z)[:, None]; pal = np.stack([A, Z, np.where(four, (2 * A + Z) / 3, (A + Z) / 2), np.where(four, (A + 2 * Z) / 3, 0)], 1)
    idx = (q[:, 1:2] >> (2 * np.arange(16, dtype=np.uint32))) & 3; px = np.take_along_axis(pal, idx[:, :, None].astype(int), 1)
    return np.clip(px.reshape(bh, bw, 4, 4, 3).transpose(0, 2, 1, 3, 4).reshape(bh * 4, bw * 4, 3) + .5, 0, 255).astype(np.uint8)


class Set:
    def __init__(self, path):
        f = open(path, 'rb').read(); assert f[:4] == b'MMP1'; n = struct.unpack('<I', f[4:8])[0]; self.h = json.loads(f[8:8 + n]); self.raw = bytearray(gzip.decompress(f[8 + n:])); h = self.h
        v = np.frombuffer(self.raw, '<u2', h['points'] * 5).reshape(-1, 5); self.tri = np.frombuffer(self.raw, '<u4', h['tris'] * 3, h['points'] * 10).reshape(-1, 3); self.W, self.H = h['wide'], h['tall']
        self.P = (np.array(h['low']) + np.array(h['span']) * v[:, :3] / 65535)[self.tri]; self.at = (v[:, 3:] / 65535 * [self.W, self.H])[self.tri]; o = h['points'] * 10 + h['tris'] * 12; w, t = self.W, self.H; self.mips = []
        for _ in range(h['mips']): s = ((w + 3) // 4) * ((t + 3) // 4) * 8; self.mips.append((o, s, w, t)); o += s; w, t = max(1, w // 2), max(1, t // 2)
        o, s, w, t = self.mips[0]; self.root = unbc1(bytes(self.raw[o:o + s]), w, t)[:t, :w]
        N = np.cross(self.P[:, 1] - self.P[:, 0], self.P[:, 2] - self.P[:, 0]); self.N = -N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)

    def texels(self, which):
        """the texels of these triangles: their numbers, where each is in the room, whose it is"""
        own = np.full((self.H, self.W), -1, np.int32); q8 = np.round((self.at - .5) * 256).astype(np.int32); ids = np.where(which)[0]
        for i in ids: cv2.polylines(own, [q8[i]], True, int(i), 2, cv2.LINE_8, 8)
        for i in ids: cv2.fillConvexPoly(own, q8[i], int(i), cv2.LINE_8, 8)
        own = own.ravel(); cell = np.where(own >= 0)[0]; t = own[cell]; P, A = self.P[t], self.at[t]; f1, f2, q = A[:, 1] - A[:, 0], A[:, 2] - A[:, 0], np.stack([cell % self.W + .5, cell // self.W + .5], 1) - A[:, 0]
        d = f1[:, 0] * f2[:, 1] - f1[:, 1] * f2[:, 0]; d = np.where(np.abs(d) < 1e-9, 1e-9, d); u = (q[:, 0] * f2[:, 1] - q[:, 1] * f2[:, 0]) / d; w = (f1[:, 0] * q[:, 1] - f1[:, 1] * q[:, 0]) / d
        return cell, P[:, 0] + (P[:, 1] - P[:, 0]) * u[:, None] + (P[:, 2] - P[:, 0]) * w[:, None], t

    def get(self, cell): return (self.root.reshape(-1, 3)[cell] / 255.) ** 2 * 255          # colours are kept as their square roots

    def put(self, cell, rgb): self.root.reshape(-1, 3)[cell] = np.clip(np.sqrt(np.clip(rgb, 0, 255) / 255) * 255 + .5, 0, 255).astype(np.uint8); self.new.ravel()[cell] = 1

    def save(self, path):
        """only the little squares that changed are packed again, in every size"""
        m, pic = self.new, self.root; done = 0
        for o, s, w, t in self.mips:
            if (w, t) != (self.W, self.H): pic = cv2.resize(pic, (w, t), interpolation=cv2.INTER_AREA); m = (cv2.resize(m.astype('f'), (w, t), interpolation=cv2.INTER_AREA) > 0).astype(np.uint8)
            p = np.pad(pic, ((0, -t % 4), (0, -w % 4), (0, 0)), 'edge'); k = np.pad(m, ((0, -t % 4), (0, -w % 4)), 'edge'); bw = p.shape[1] // 4; hit = np.where(k.reshape(k.shape[0] // 4, 4, bw, 4).max((1, 3)).ravel())[0]; done += len(hit)
            if not len(hit): continue
            b = p.reshape(-1, 4, bw, 4, 3).transpose(0, 2, 1, 3, 4).reshape(-1, 4, 4, 3)[hit]; out = np.frombuffer(bc1(b.transpose(1, 0, 2, 3).reshape(4, -1, 3)), np.uint8).reshape(-1, 8); all_ = np.frombuffer(self.raw, np.uint8, s, o).reshape(-1, 8).copy(); all_[hit] = out; self.raw[o:o + s] = all_.tobytes()
        j = json.dumps(self.h).encode(); tmp = path + '.part'; open(tmp, 'wb').write(b'MMP1' + struct.pack('<I', len(j)) + j + gzip.compress(bytes(self.raw), 6)); os.replace(tmp, path); say('%d little squares packed again, %.1f MB' % (done, os.path.getsize(path) / 1e6))


def load_views(a):
    V = [View(a.views, v) for v in json.load(open(a.views + '/views.json')) if os.path.exists('%s/v%03d.png' % (a.painted, v['k']))]
    for v in V:
        f = '%s/v%03d.fits.png' % (a.painted, v.k); v.ok = .15 + .85 * np.clip((cv2.resize(cv2.imread(f, 0), (v.w, v.h)).astype('f') / 255 - .15) / .3, 0, 1) if os.path.exists(f) else np.ones((v.h, v.w), 'f')
        z = v.z; g = np.maximum(np.abs(np.diff(z, axis=0, append=z[-1:])), np.abs(np.diff(z, axis=1, append=z[:, -1:]))); v.edge = cv2.distanceTransform((g < .03 + .04 * z).astype(np.uint8), cv2.DIST_L2, 3); v.f = v.w / 2 / v.tx
    return V


def saw(v, Q, N):
    """how well this painting saw these spots, as paint_set.py weighs it; and where in it they are"""
    x, y, z = v.look(Q); on = (z > .12) & (x > 1) & (y > 1) & (x < v.w - 2) & (y < v.h - 2); xi, yi = np.where(on, x, 0).astype(int), np.where(on, y, 0).astype(int); D = np.stack([v.z[yi, xi], v.z[yi, xi + 1], v.z[yi + 1, xi], v.z[yi + 1, xi + 1]]); r = v.pos - Q; r /= np.linalg.norm(r, axis=1, keepdims=True); c = (r * N).sum(1)
    near = (np.abs(D - z) < .012 + .006 * z + .06 * z / v.f / np.maximum(np.abs(c), .08)).any(0) & (c > .04); rim = np.minimum.reduce([x, y, v.w - x, v.h - y]) / (.07 * v.w); return np.where(on & near, v.f / np.maximum(z, .1) * np.maximum(c, 0) * np.clip(rim, .02, 1) * v.ok[yi, xi], 0), xi, yi


def tiles(S, V, b, show=None):
    """"tiles": {"box": [x0, z0, x1, z1] the room, "size": a tile, "from": [x, z] a corner of one, "near": how many spots of a painting (2048 wide) beside something standing there count as spoilt, "under": [x0, z0, x1, z1] boxes left alone}"""
    x0, z0, x1, z1 = b['box']; s = b['size']; ox, oz = b['from']; G = b.get('grain', .004); n = int(round(s / G)); G = s / n
    i0, j0 = int(np.floor((x0 - ox) / s + 1e-6)), int(np.floor((z0 - oz) / s + 1e-6)); ni, nj = int(np.ceil((x1 - ox) / s - 1e-6)) - i0, int(np.ceil((z1 - oz) / s - 1e-6)) - j0; X0, Z0 = ox + i0 * s, oz + j0 * s; w, h = ni * n, nj * n
    flat = (np.abs(S.P[:, :, 1]) < .012).all(1) & (S.N[:, 1] > .9) & (S.P[:, :, 0].max(1) > x0) & (S.P[:, :, 0].min(1) < x1) & (S.P[:, :, 2].max(1) > z0) & (S.P[:, :, 2].min(1) < z1)
    cell, Q, t = S.texels(flat); k = (Q[:, 0] > X0) & (Q[:, 0] < X0 + ni * s - 1e-6) & (Q[:, 2] > Z0) & (Q[:, 2] < Z0 + nj * s - 1e-6); cell, Q = cell[k], Q[k]; col = S.get(cell); gx, gy = (Q[:, 0] - X0) / G, (Q[:, 2] - Z0) / G; at = gy.astype(int) * w + gx.astype(int)
    cnt = np.bincount(at, minlength=w * h).astype('f'); pic = np.stack([np.bincount(at, col[:, c], minlength=w * h) for c in range(3)], 1).astype('f') / np.maximum(cnt, 1)[:, None]; pic, have = pic.reshape(h, w, 3), (cnt > 0).reshape(h, w); say('%.1f M spots of floor, %.0f%% of %d x %d tiles' % (len(cell) / 1e6, 100 * have.mean(), ni, nj))
    for _ in range(4):                                           # coarse texels leave gaps between them
        u = cv2.boxFilter(have.astype('f'), -1, (3, 3), normalize=False); m = (~have) & (u > 0); pic[m] = (cv2.boxFilter(pic * have[..., None], -1, (3, 3), normalize=False)[m] / u[m][:, None]); have = have | m
    # who painted each spot, and was it clear of everything that stands there
    st = 4; gx2, gz2 = np.meshgrid((np.arange(0, w, st) + .5 * st) * G + X0, (np.arange(0, h, st) + .5 * st) * G + Z0); g = np.stack([gx2, 0 * gx2, gz2], -1).reshape(-1, 3); up = np.tile([0., 1., 0.], (len(g), 1)); tot, bad, best = np.zeros(len(g)), np.zeros(len(g)), np.zeros(len(g))
    for v in V:
        M = v.points(); floor = np.abs(M[..., 1]) < .02 + .004 * v.z; clear = cv2.distanceTransform(floor.astype(np.uint8), cv2.DIST_L2, 5) * 2048 / v.w; q, xi, yi = saw(v, g, up); e = .12 + .88 * np.clip(v.edge[yi, xi] / 5, 0, 1); k_ = (q * e) ** 6; c_ = np.clip((b['near'] - clear[yi, xi]) / (b['near'] * .35), 0, 1); tot += k_; bad += k_ * c_; best = np.maximum(best, q * (1 - c_))
    dirt = np.where(best < b.get('least', 30), 1., np.where(tot > 0, bad / np.maximum(tot, 1e-30), 1.)).reshape(gx2.shape).astype('f'); dirt = cv2.dilate(dirt, np.ones((3, 3))); dirt = cv2.resize(cv2.GaussianBlur(dirt, (0, 0), 1.2), (w, h), interpolation=cv2.INTER_LINEAR); mask = np.clip((dirt - .12) / .45, 0, 1); mask = mask * mask * (3 - 2 * mask)
    for bx in b.get('leave', []): mask[max(0, int((bx[1] - Z0) / G)):int((bx[3] - Z0) / G), max(0, int((bx[0] - X0) / G)):int((bx[2] - X0) / G)] = 0
    mask[~have] = 1; clean = (mask < .02) & have
    # the light that lies on the floor, slowly changing, apart from what colour a tile is
    TI, TJ = np.meshgrid(np.arange(w) // n + i0, np.arange(h) // n + j0); odd = (TI + TJ) % 2; L = np.log(pic + 3); base = np.zeros((2, 3))
    for o in (0, 1): base[o] = np.median(L[clean & (odd == o)], 0)
    dev = L - base[odd]; r = .45 / G; small = lambda a: cv2.resize(a, (w // 8, h // 8), interpolation=cv2.INTER_AREA); wt = small(clean.astype('f')); a1 = small(dev.astype('f') * clean[..., None]); light = cv2.GaussianBlur(a1, (0, 0), r / 8) + 1e-3 * cv2.GaussianBlur(a1, (0, 0), 3 * r / 8); light /= (cv2.GaussianBlur(wt, (0, 0), r / 8) + 1e-3 * cv2.GaussianBlur(wt, (0, 0), 3 * r / 8) + 1e-7)[..., None]; light = cv2.resize(light, (w, h), interpolation=cv2.INTER_LINEAR)
    fine = L - light; rng = np.random.default_rng(4); out = pic.copy(); T = lambda a, j, i: a[j * n:(j + 1) * n, i * n:(i + 1) * n]
    ok = np.array([[T(clean, j, i).mean() for i in range(ni)] for j in range(nj)]); glare = np.array([[np.percentile(cv2.GaussianBlur(T(fine, j, i).mean(-1), (0, 0), 12) - base[(i + i0 + j + j0) % 2].mean(), 97) for i in range(ni)] for j in range(nj)]); wrong = np.array([[T(mask, j, i).max() for i in range(ni)] for j in range(nj)]); used = {}; told = 0
    for j, i in np.argwhere(wrong > .02):
        o = (i + i0 + j + j0) % 2; c = [(jj, ii) for jj in range(nj) for ii in range(ni) if (ii + i0 + jj + j0) % 2 == o and ok[jj, ii] > .97 and (jj, ii) != (j, i)]
        if not c: continue
        cost = [np.hypot(jj - j, ii - i) * .25 + 9 * max(0, glare[jj, ii] - .12) + 1.2 * used.get((jj, ii), 0) + .8 * rng.random() for jj, ii in c]; jj, ii = c[int(np.argmin(cost))]; used[jj, ii] = used.get((jj, ii), 0) + 1; told += 1
        d = T(fine, jj, ii); lo = cv2.GaussianBlur(d, (0, 0), 7, borderType=cv2.BORDER_REPLICATE) - base[o]; d = d - np.clip(lo - .04, 0, None) * .92 - .5 * np.clip(lo + .1, None, 0)      # a lamp's streak on the tile it came from stays there
        new = np.exp(d + T(light, j, i)) - 3; m = T(mask, j, i)[..., None]; out[j * n:(j + 1) * n, i * n:(i + 1) * n] = T(pic, j, i) * (1 - m) + np.clip(new, 0, 255) * m
    # things stand on it again: a little dark where they do
    low = (S.P[:, :, 1].min(1) < .10) & (S.P[:, :, 1].max(1) > .02) & ~flat; foot = np.zeros((h, w), np.uint8)
    for p in S.P[low]: cv2.fillConvexPoly(foot, np.round(np.stack([(p[:, 0] - X0) / G, (p[:, 2] - Z0) / G], 1)).astype(np.int32), 1); cv2.polylines(foot, [np.round(np.stack([(p[:, 0] - X0) / G, (p[:, 2] - Z0) / G], 1)).astype(np.int32)], True, 1, 2)
    far = cv2.distanceTransform(1 - foot, cv2.DIST_L2, 5) * G; out *= 1 - (b.get('foot', .45) * np.exp(-far / .05) * mask)[..., None]
    see = lambda a: cv2.remap(a, *[np.r_[q_ - .5, np.zeros(-len(q_) % 1024)].astype('f').reshape(-1, 1024) for q_ in (gx, gy)], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(-1, *a.shape[2:])[:len(gx)]
    m = see(mask); k = m > .01; old = S.get(cell[k]); S.put(cell[k], old * (1 - m[k][:, None]) + see(out)[k] * m[k][:, None]); say('%d tiles of %d mended, %.0f%% of the floor' % (told, ni * nj, 100 * mask.mean()))
    if show: cv2.imwrite(show, np.concatenate([np.sqrt(np.clip(q_, 0, 255) / 255) * 255 for q_ in (pic, np.repeat(mask[..., None] * 255, 3, 2), out)], 0)[::3, ::3, ::-1].astype(np.uint8))


def same(S, V, b):
    """"same": [{"at": [[x, z], …] the middles, "half": [x, z], "y": [low, high]}]: the same table and chairs, over and over"""
    at = np.array(b['at'], float); hx, hz = b['half']; y0, y1 = b['y']; C = S.P.mean(1); who = np.full(len(C), -1)
    for i, (x, z) in enumerate(at): who[(np.abs(S.P[:, :, 0] - x) < hx).all(1) & (np.abs(S.P[:, :, 2] - z) < hz).all(1) & (S.P[:, :, 1] > y0 - 1e-3).all(1) & (S.P[:, :, 1] < y1).all(1) & (S.P[:, :, 1].max(1) > .012)] = i
    from scipy.spatial import cKDTree
    cell, Q, t = S.texels(who >= 0); N = S.N[t]; i = who[t]; q = np.zeros(len(cell))
    for v in V: k, xi, yi = saw(v, Q, N); e = np.clip(v.edge[yi, xi] / b.get('clear', 4), 0, 1); q = np.maximum(q, k * (.05 + .95 * e))
    col = S.get(cell); own = Q - np.stack([at[i, 0], 0 * q, at[i, 1]], 1); key = np.concatenate([own, N * .06], 1); new = col.copy(); bq = q.copy(); changed = np.zeros(len(q), bool)
    for s in range(len(at)):
        o = i == s; g = np.where(o & (q > b.get('least', 25)))[0]
        if len(g) < 50 or o.all(): continue
        r = np.where(~o)[0]; d, j = cKDTree(key[g]).query(key[r], k=3, distance_upper_bound=.02, workers=-1); hit = np.isfinite(d[:, 0]); j = np.where(np.isfinite(d), j, j[:, :1]); j[~hit] = 0; w = np.where(np.isfinite(d), 1 / (d + 1e-3), 0); w /= np.maximum(w.sum(1, keepdims=True), 1e-9); dq = (q[g][j] * w).sum(1); k = hit & (dq > 1.6 * np.maximum(bq[r], 1)); new[r[k]] = (col[g][j[k]] * w[k][..., None]).sum(1); bq[r[k]] = dq[k]; changed[r[k]] = True
    S.put(cell[changed], new[changed]); say('%d of %d spots of furniture take their paint from its twin' % (changed.sum(), len(q)))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--set', required=True); ap.add_argument('--views', required=True); ap.add_argument('--painted', required=True); ap.add_argument('--plan', required=True); ap.add_argument('--out'); ap.add_argument('--show'); a = ap.parse_args()
    p = json.load(open(a.plan)); S = Set(a.set)
    if S.h.get('tidy'): sys.exit('This set has been tidied already')
    S.h['tidy'] = 1; S.new = np.zeros((S.H, S.W), np.uint8); say(a.set.split('/')[-1], S.h['tris'], 'triangles, texture %d x %d' % (S.W, S.H)); V = load_views(a)
    for b in p.get('same', []): same(S, V, b)
    for b in p.get('tiles', []): tiles(S, V, b, a.show)
    S.save(a.out or a.set)


if __name__ == '__main__': main()
