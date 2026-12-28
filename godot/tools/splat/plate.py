#!/usr/bin/env python3
"""A floor, a wall or a rug laid flat and made whole before it goes on the set (Volume 6's prologue, 2026-12-27).

Sixteen paintings of one room have sixteen floors: some of wood, some of carpet, the sun elsewhere on each, and a chair that stands a hand away from where the set has it. Taken together they leave
shreds of chair legs all over. Here ONE painting leads: its floor is straightened, everything that isn't floor is cut out with room to spare, the next paintings only fill what it doesn't show, in its
colour, and what nobody shows is grown from the clean part, whole holes at a time, moved so that boards and patterns run on. paint_set.py --plates lays the pictures on.

  python3 plate.py --set DIR/shape --views DIR --painted DIR --things things.npz --plates plates.json --out DIR [--only NAME]
plates.json: [{"name", "thing": whose sides, "axis": 0 x, 1 y, 2 z, "at": metres, "box": [u0, u1, v0, v1] metres (y: x and z; x: z and y; z: x and y), "px": a metre, "from": [angles, the leader first],
  "grow": {"*": 12, "Chair": 45} how far to keep off each thing, pixels of the painting, "cut": {"14": [[u0, v0, u1, v1], …]} more that is not to be used, "calm": 0 to 1 how much of the painted sun goes}]"""
import argparse, json, os, sys, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import paint_set as ps


def flat(p, S):
    """the spots of the plate, row by row; for walls the first row is the top"""
    u0, u1, v0, v1 = p['box']; w, h = int(round((u1 - u0) * S)), int(round((v1 - v0) * S)); U, V = np.meshgrid(u0 + (np.arange(w) + .5) / S, v0 + (np.arange(h) + .5) / S); Q = np.zeros((h * w, 3)); ax = p['axis']; Q[:, ax] = p['at']
    if ax == 1: Q[:, 0], Q[:, 2] = U.ravel(), V.ravel()
    elif ax == 0: Q[:, 2], Q[:, 1] = U.ravel(), v0 + v1 - V.ravel()
    else: Q[:, 0], Q[:, 1] = U.ravel(), v0 + v1 - V.ravel()
    return Q, w, h


def slow(im, m, r):
    f = cv2.GaussianBlur(m, (0, 0), r) + 1e-5; return cv2.GaussianBlur(im * m[..., None], (0, 0), r) / f[..., None], f


def spread(im, m, r=24):
    """the slow colour carried into the holes, from coarse to fine"""
    out = np.zeros_like(im); have = np.zeros(m.shape, 'f')
    for s in (r * 27, r * 9, r * 3, r):
        k = max(1, int(s / 6)); a = cv2.resize(im * m[..., None], (max(1, im.shape[1] // k), max(1, im.shape[0] // k)), interpolation=cv2.INTER_AREA); b = cv2.resize(m, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA); g = s / k; c, d = cv2.GaussianBlur(a, (0, 0), g), cv2.GaussianBlur(b, (0, 0), g)
        c = cv2.resize(c / (d[..., None] + 1e-6), (im.shape[1], im.shape[0]), interpolation=cv2.INTER_LINEAR); d = cv2.resize(d, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_LINEAR); w = np.clip(d / .25, 0, 1)[..., None] if s != r * 27 else 1; out = out * (1 - w) + c * w
    return out


def grow(rough, m, tries=500, seed=5, size=170):
    """every hole wears a clean piece from elsewhere, the one whose surroundings fit best there"""
    rng = np.random.default_rng(seed); h, w = m.shape; q = 4; have = m > .5; out = rough * have[..., None]; g = cv2.resize(out, (w // q, h // q), interpolation=cv2.INTER_AREA); hs = cv2.erode(have.astype(np.uint8), np.ones((3, 3), np.uint8)); hs = cv2.resize(hs, (w // q, h // q), interpolation=cv2.INTER_NEAREST) > 0; clean = have.copy()
    ys, xs = np.mgrid[0:h:size, 0:w:size]
    for y, x in sorted(zip(ys.ravel(), xs.ravel()), key=lambda c: -hs[c[0] // q:(c[0] + size) // q, c[1] // q:(c[1] + size) // q].mean() if min(hs[c[0] // q:(c[0] + size) // q, c[1] // q:(c[1] + size) // q].shape) else 0):
        y1, x1 = min(h, y + size), min(w, x + size)
        if have[y:y1, x:x1].all(): continue
        pad = 40; a, b, c, d = max(0, y - pad), min(h, y1 + pad), max(0, x - pad), min(w, x1 + pad); A, B, C, D = a // q, b // q, c // q, d // q; know = hs[A:B, C:D]; need = ~have[a:b, c:d]; best = (1e18, None); nd = cv2.resize(need.astype(np.uint8), (D - C, B - A), interpolation=cv2.INTER_NEAREST) > 0; cs = cv2.resize(clean.astype(np.uint8), (w // q, h // q), interpolation=cv2.INTER_AREA) > 0
        for _ in range(tries):
            dy, dx = int(rng.integers(-A, h // q - B + 1)), int(rng.integers(-C, w // q - D + 1)); py, px = dy * q, dx * q
            s = cs[A + dy:B + dy, C + dx:D + dx] if A + dy >= 0 and C + dx >= 0 else cs[:0]
            if s.shape != know.shape or not s[nd].mean() > .985: continue
            k = know & s; e = ((g[A:B, C:D] - g[A + dy:B + dy, C + dx:D + dx]) ** 2).sum(-1)[k].mean() if k.sum() > 30 else 1e6 + rng.random()
            if e < best[0]: best = (e, (py, px))
        if best[1] is None: continue
        dy, dx = best[1]; dy, dx = max(dy, -a), max(dx, -c); src = rough[a + dy:b + dy, c + dx:d + dx] if clean[a + dy:b + dy, c + dx:d + dx].all() else out[a + dy:b + dy, c + dx:d + dx]; n = min(src.shape[0], b - a); n2 = min(src.shape[1], d - c); src = src[:n, :n2]; sl = (slice(a, a + n), slice(c, c + n2)); wh = np.zeros((h, w), 'f')[sl]; wh[y - a:y1 - a, x - c:x1 - c] = 1; wh = cv2.GaussianBlur(wh, (0, 0), 9); hole = cv2.GaussianBlur((~have[sl]).astype('f'), (0, 0), 3) if have[sl].any() else np.ones_like(wh)
        w_ = np.where(have[sl], np.clip(hole * 2 - .3, 0, 1) * wh, np.where(wh > .02, np.maximum(wh, (np.abs(out[sl]).sum(-1) == 0)), 0))[..., None]; out[sl] = out[sl] * (1 - w_) + src * w_; have[sl] |= wh > .5; g[A:B, C:D] = cv2.resize(out[a:b, c:d], (D - C, B - A), interpolation=cv2.INTER_AREA); hs[A:B, C:D] |= cv2.resize(have[a:b, c:d].astype(np.uint8), (D - C, B - A), interpolation=cv2.INTER_NEAREST) > 0
    return out, have


def tiles(rough, m, T, start, seed=5):
    """tiles and boards: every one of the floor is one of those the painting shows whole, or put together of two that show their halves; the joints stay straight and in step"""
    rng = np.random.default_rng(seed); h, w = m.shape; ty, tx = T; ny, nx = int(h / ty) + 3, int(w / tx) + 3; Hh, Ww = int(round(ty)), int(round(tx)); pad = 6; edge = np.minimum(cv2.distanceTransform((np.pad(m, 1) > .5).astype(np.uint8), cv2.DIST_L2, 3)[1:-1, 1:-1] / 14 - .2, 1).clip(0); src = []
    for i in range(-1, ny):
        for j in range(-1, nx):
            M = np.float32([[1, 0, start[1] + j * tx - pad], [0, 1, start[0] + i * ty - pad]]); g = lambda x_: cv2.warpAffine(x_, M, (Ww + 2 * pad, Hh + 2 * pad), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); e = g(edge.astype('f'))
            if (e > 0).mean() > .12: src.append((g(rough.astype('f')), e))
    out = np.zeros_like(rough); wt = np.zeros((h, w), 'f') + 1e-9; print('  %d tiles to take from' % len(src))
    ramp = np.minimum(np.minimum(np.arange(Hh + 2 * pad) + 1, np.arange(Hh + 2 * pad)[::-1] + 1)[:, None], np.minimum(np.arange(Ww + 2 * pad) + 1, np.arange(Ww + 2 * pad)[::-1] + 1)[None]).clip(0, 2 * pad) / (2 * pad)
    for i in range(-1, ny):
        for j in range(-1, nx):
            pic, w_ = np.zeros((Hh + 2 * pad, Ww + 2 * pad, 3), 'f'), np.zeros((Hh + 2 * pad, Ww + 2 * pad), 'f') + 1e-12; here = sorted(range(len(src)), key=lambda q: -rng.random() * (src[q][1] > 0).mean())
            for r, q in enumerate(here): k = src[q][1] * np.float32(.03) ** r; pic += src[q][0] * k[..., None]; w_ += k
            pic /= w_[..., None]; M = np.float32([[1, 0, start[1] + j * tx - pad], [0, 1, start[0] + i * ty - pad]]); k = (ramp * (w_ > 2e-12)).astype('f'); out += cv2.warpAffine(pic * k[..., None], M, (w, h)); wt += cv2.warpAffine(k, M, (w, h))
    out = out / wt[..., None]; k = np.clip(edge * 1.3 - .3, 0, 1)[..., None]; return out * (1 - k) + rough * k, wt > .01


def make(p, a, views, z):
    names = list(z['names']); ks = z['ks'].tolist(); big = z['big'].astype(bool); t = names.index(p['thing']); S = p.get('px', 420); Q, w, h = flat(p, S); im = np.zeros((h, w, 3), 'f'); m = np.zeros((h, w), 'f'); shown = []; by = [v for k in p.get('from', []) for v in views if v['k'] == k]
    if 'quilt' in p:            # boards, plaster or cloth with no picture of its own: small pieces of the clean stretches the paintings have ("quilt": [[painting, u from, u to, v from, v to], ...]), each laid where it carries on what lies beside it and joined along the line where the two differ least ("piece": [across, along] in metres)
        src = []
        for k_, *b_ in p['quilt']:
            v = ps.View(a.views, next(v for v in views if v['k'] == k_)); pic = cv2.imread('%s/v%03d.png' % (a.painted, k_)); o_ = [i_ for i_ in (0, 1, 2) if i_ != p['axis']]; W_, H_ = int((b_[1] - b_[0]) * S), int((b_[3] - b_[2]) * S); U_, V_ = np.meshgrid(b_[0] + (np.arange(W_) + .5) / S, b_[2] + (np.arange(H_) + .5) / S); At = np.zeros((H_ * W_, 3)); At[:, p['axis']] = p['at']; At[:, o_[0]] = U_.ravel(); At[:, o_[1]] = V_.ravel()
            x, y, d = v.look(At); H = z['H'][ks.index(k_), t]; f = H[2, 0] * x + H[2, 1] * y + H[2, 2]; sc = pic.shape[1] / v.w; q_ = cv2.remap(pic, ((H[0, 0] * x + H[0, 1] * y + H[0, 2]) / f * sc).reshape(H_, W_).astype('f'), ((H[1, 0] * x + H[1, 1] * y + H[1, 2]) / f * sc).reshape(H_, W_).astype('f'), cv2.INTER_AREA).astype('f'); one = cv2.GaussianBlur(q_, (0, 0), S * p.get('even', .12)); src.append(q_ * (1 + .85 * (np.median(q_.reshape(-1, 3), 0) / np.maximum(one, 3) - 1)))
        if 'board' in p:        # with "board": [wide, long, 0 or 1 for the way they run (across u or along v)] the paintings give the colours, light to dark, and the boards are laid whole: each with its own tone and grain, a dark line between
            wide, long_, al = p['board']; rng = np.random.default_rng(p.get('seed', 5)); px = np.concatenate([q_.reshape(-1, 3) for q_ in src]); lum = px @ np.array([.114, .587, .299], 'f'); order = np.argsort(lum); ramp = np.stack([px[order[int(a_ * len(px)):int(a_ * len(px)) + max(50, len(px) // 60)]].mean(0) for a_ in np.linspace(.04, .94, 24)]); ramp = cv2.GaussianBlur(ramp.astype('f'), (1, 7), 0, sigmaY=1.5)
            hh, ww = (h, w) if al else (w, h); xx, yy = np.meshgrid(np.arange(ww) / S, np.arange(hh) / S); n_ = np.floor(xx / wide).astype(int); shift = rng.random(n_.max() + 1) * long_; row = np.floor((yy + shift[n_]) / long_).astype(int); tone = rng.normal(0, .13, (n_.max() + 1, row.max() + 1)); off = rng.integers(0, 4000, (n_.max() + 1, row.max() + 1))
            def noise(sx, sy, seed): q_ = cv2.GaussianBlur(np.random.default_rng(seed).normal(0, 1, (hh + 4200, ww)).astype('f'), (0, 0), sigmaX=max(sx * S, .3), sigmaY=sy * S); return q_ / q_.std()
            Yi = np.arange(hh)[:, None] + off[n_, row]; Xi = np.arange(ww)[None].repeat(hh, 0); grain = .55 * noise(.0022, .10, 1)[Yi, Xi] + .5 * noise(.010, .16, 2)[Yi, Xi] + .55 * noise(.03, .22, 3)[Yi, Xi]; val = .5 + tone[n_, row] + .15 * grain; fx = np.minimum(np.mod(xx, wide), wide - np.mod(xx, wide)); fy = np.mod(yy + shift[n_], long_); fy = np.minimum(fy, long_ - fy); line = 1 - .62 * np.exp(-(fx / .0022) ** 2) - .5 * np.exp(-(fy / .0022) ** 2); edge = 1 - .16 * np.exp(-(fx / .008) ** 2)
            val = np.clip(val, 0, 1) * 23; lo_ = np.floor(val).astype(int).clip(0, 22); res = ramp[lo_] + (ramp[lo_ + 1] - ramp[lo_]) * (val - lo_)[..., None]; res = res * (line * edge)[..., None]; res = res if al else res.transpose(1, 0, 2); res = np.clip(res * float(p.get('gain', 1)), 0, 255).astype(np.uint8); cv2.imwrite('%s/%s.png' % (a.out, p['name']), res); cv2.imwrite('%s/%s.look.jpg' % (a.out, p['name']), res); print(p['name'], w, h, 'boards'); return
        m0 = np.median(src[0].reshape(-1, 3), 0); src = [q_ * (m0 / np.median(q_.reshape(-1, 3), 0)) for q_ in src]; src += [q_[::-1] for q_ in src] + [q_[:, ::-1] for q_ in src]; bw, bh = [int(x_ * S) for x_ in p.get('piece', [.16, .24])]; ow, oh = bw // 3, bh // 4; res = np.zeros((h + bh, w + bw, 3), 'f'); rng = np.random.default_rng(p.get('seed', 5))
        for Y in range(0, h, bh - oh):
            for X in range(0, w, bw - ow):
                M_ = np.zeros((bh, bw), 'f'); M_[:oh] = 1 if Y else 0; M_[:, :ow] = np.maximum(M_[:, :ow], 1 if X else 0); T_ = res[Y:Y + bh, X:X + bw].copy(); best = []
                for n_, q_ in enumerate(src):
                    if q_.shape[0] <= bh or q_.shape[1] <= bw: continue
                    e_ = cv2.matchTemplate(q_, T_, cv2.TM_SQDIFF, mask=np.repeat(M_[..., None], 3, 2)) if M_.any() else np.zeros((q_.shape[0] - bh + 1, q_.shape[1] - bw + 1), 'f'); pick = rng.permutation(e_.size)[:400] if not M_.any() else np.argpartition(e_.ravel(), min(6, e_.size - 1))[:6]; best += [(float(e_.ravel()[c_]), n_, int(c_)) for c_ in pick]
                best.sort(); lim = best[0][0] * 1.25 + 1; best = [b_ for b_ in best if b_[0] <= lim]; _, n_, c_ = best[rng.integers(len(best))]; q_ = src[n_]; r_, c_ = divmod(c_, q_.shape[1] - bw + 1); new = q_[r_:r_ + bh, c_:c_ + bw]; diff = ((new - T_) ** 2).sum(2); keep = np.ones((bh, bw), 'f')

                def cut(D_):        # the cheapest way down through D_: how far across it lies, row by row
                    C_ = D_.copy()
                    for r in range(1, len(C_)): pr = np.pad(C_[r - 1], 1, constant_values=1e18); C_[r] += np.minimum(np.minimum(pr[:-2], pr[1:-1]), pr[2:])
                    at_ = [int(C_[-1].argmin())]
                    for r in range(len(C_) - 2, -1, -1): l_ = max(at_[-1] - 1, 0); at_.append(l_ + int(C_[r, l_:at_[-1] + 2].argmin()))
                    return np.array(at_[::-1])
                if X: keep *= (np.arange(bw)[None] >= cut(diff[:, :ow])[:, None])
                if Y: keep *= (np.arange(bh)[:, None] >= cut(diff[:oh].T)[None])
                keep = cv2.GaussianBlur(keep.astype('f'), (0, 0), 1.0); keep[(M_ == 0)] = 1; res[Y:Y + bh, X:X + bw] = T_ + (new - T_) * keep[..., None]
        res = np.clip(res[:h, :w] * float(p.get('gain', 1)), 0, 255).astype(np.uint8); cv2.imwrite('%s/%s.png' % (a.out, p['name']), res); cv2.imwrite('%s/%s.look.jpg' % (a.out, p['name']), res); print(p['name'], w, h, 'quilted'); return
    if 'fold' in p:             # stripes, weave, planks: the one clean stretch a painting has of them, mirrored on and on ("fold": {"k", "from": [u from, u to, v from, v to]})
        q_ = p['fold']; v = ps.View(a.views, next(v for v in views if v['k'] == q_['k'])); pic = cv2.imread('%s/v%03d.png' % (a.painted, v.k)); o_ = [i_ for i_ in (0, 1, 2) if i_ != p['axis']]; o_ = o_ if p['axis'] != 0 else [2, 1]; b_ = np.array(q_['from'], float).reshape(2, 2); At = Q.copy()
        for i_ in (0, 1): n_ = b_[i_, 1] - b_[i_, 0]; At[:, o_[i_]] = b_[i_, 0] + n_ - np.abs(np.mod(Q[:, o_[i_]] - b_[i_, 0], 2 * n_) - n_)
        if 'quad' in q_: M = cv2.getPerspectiveTransform(np.float32([[b_[0, 0], b_[1, 0]], [b_[0, 1], b_[1, 0]], [b_[0, 1], b_[1, 1]], [b_[0, 0], b_[1, 1]]]), np.float32(q_['quad'])); At[:, o_] = cv2.perspectiveTransform(At[None][:, :, o_], M)[0]      # that stretch lies askew in the painting: its corners there
        x, y, d = v.look(At); H = z['H'][ks.index(v.k), t]; f = H[2, 0] * x + H[2, 1] * y + H[2, 2]; sc = pic.shape[1] / v.w; res = cv2.remap(pic, ((H[0, 0] * x + H[0, 1] * y + H[0, 2]) / f * sc).reshape(h, w).astype('f'), ((H[1, 0] * x + H[1, 1] * y + H[1, 2]) / f * sc).reshape(h, w).astype('f'), cv2.INTER_CUBIC).astype('f'); one = cv2.GaussianBlur(res, (0, 0), S * .45); res = np.clip(res * (1 + float(p.get('calm', .5)) * (np.median(one.reshape(-1, 3), 0) / np.maximum(one, 3) - 1)) * float(p.get('gain', 1)), 0, 255).astype(np.uint8); cv2.imwrite('%s/%s.png' % (a.out, p['name']), res); cv2.imwrite('%s/%s.look.jpg' % (a.out, p['name']), res); print(p['name'], w, h, 'folded'); return
    if 'rings' in p:            # a braided rug is one band of rings going round: the band a painting shows straight and whole makes all of it ("k", "edge" the rug's edge in that painting along u, "deep" how far in the band is good, "along" from and to along v, "here" the rug's box on the set)
        q_ = p['rings']; v = ps.View(a.views, next(v for v in views if v['k'] == q_['k'])); pic = cv2.imread('%s/v%03d.png' % (a.painted, v.k)); g_ = q_['here']; o_ = [i_ for i_ in (0, 1, 2) if i_ != p['axis']]; u_, w_ = Q[:, o_[0]], Q[:, o_[1]]; e_ = np.stack([g_[1] - u_, u_ - g_[0], g_[3] - w_, w_ - g_[2]], 1); d_ = e_.min(1); s_ = np.where(e_.argmin(1) < 2, w_, u_)
        fold = lambda x_, n_: n_ - np.abs(np.mod(x_, 2 * n_) - n_)
        At = Q.copy(); At[:, o_[0]] = q_['edge'] - np.where(d_ < 0, d_, fold(d_, q_['deep'])); lo_, hi_ = q_['along']; At[:, o_[1]] = lo_ + fold(s_ + 9 + .37 * np.floor(np.maximum(d_, 0) / q_['deep']), hi_ - lo_); x, y, d = v.look(At); H = z['H'][ks.index(v.k), t]; f = H[2, 0] * x + H[2, 1] * y + H[2, 2]; sc = pic.shape[1] / v.w; res = cv2.remap(pic, ((H[0, 0] * x + H[0, 1] * y + H[0, 2]) / f * sc).reshape(h, w).astype('f'), ((H[1, 0] * x + H[1, 1] * y + H[1, 2]) / f * sc).reshape(h, w).astype('f'), cv2.INTER_CUBIC)
        gain = float(p.get('gain', 1)); res = np.clip(res * gain, 0, 255).astype(np.uint8); cv2.imwrite('%s/%s.png' % (a.out, p['name']), res); cv2.imwrite('%s/%s.look.jpg' % (a.out, p['name']), res); print(p['name'], w, h, 'one band of rings'); return
    for n, v_ in enumerate(by):
        k = v_['k']; i = ks.index(k); v = ps.View(a.views, v_); At = Q
        if str(k) in p.get('as', {}):            # the thing lies elsewhere in this painting: its four corners there, for the four corners it has here ("here")
            o_ = [i_ for i_ in (0, 1, 2) if i_ != p['axis']]; o_ = o_ if p['axis'] != 0 else [2, 1]; M = cv2.getPerspectiveTransform(np.float32(p['here']), np.float32(p['as'][str(k)])); At = Q.copy(); At[:, o_] = cv2.perspectiveTransform(Q[None][:, :, o_], M)[0]
        x, y, d = v.look(At); H = z['H'][i, t]; e = H[2, 0] * x + H[2, 1] * y + H[2, 2]; X, Y = (H[0, 0] * x + H[0, 1] * y + H[0, 2]) / e, (H[1, 0] * x + H[1, 1] * y + H[1, 2]) / e; pic = cv2.imread('%s/v%03d.png' % (a.painted, k)); sc = pic.shape[1] / v.w
        ok = (d > .12) & (X > 6) & (Y > 6) & (X < v.w - 7) & (Y < v.h - 7); o = z['own'][i]; bad = np.zeros(o.shape, np.uint8); gr = p.get('grow', {}); base = gr.get('*', 12)
        for j in np.unique(o):
            if j == t or '*' in p.get('also', []) or (j >= 0 and names[j] in p.get('also', [])): continue
            r = next((r for q, r in gr.items() if q != '*' and j >= 0 and q in names[j]), base) if j >= 0 and not big[j] else 5; r = max(1, int(r / 2)); bad |= cv2.dilate((o == j).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
        X, Y = np.where(ok, X, -99).reshape(h, w).astype('f'), np.where(ok, Y, -99).reshape(h, w).astype('f'); mk = cv2.remap(1 - bad.astype('f'), X / 2 - .25, Y / 2 - .25, cv2.INTER_LINEAR, borderValue=0) > .98
        c = np.abs((v.pos - Q)[:, p['axis']]) / np.maximum(np.linalg.norm(v.pos - Q, axis=1), .1); fine = (v.w / 2 / v.tx / np.maximum(d, .2) * c).reshape(h, w); mk &= fine > p.get('least', 45); got = cv2.remap(pic, X * sc, Y * sc, cv2.INTER_CUBIC, borderValue=0).astype('f')
        for b in p.get('cut', {}).get(str(k), []):          # [u0, v0, u1, v1] or the corners [[u, v], …], where the painting has it
            b = np.array(b if isinstance(b[0], list) else [[b[0], b[1]], [b[2], b[1]], [b[2], b[3]], [b[0], b[3]]], float); q_ = np.stack([(b[:, 0] - p['box'][0]) * S, ((b[:, 1] - p['box'][2]) if p['axis'] == 1 else (p['box'][3] - b[:, 1])) * S], 1); no = cv2.fillPoly(np.zeros(mk.shape, np.uint8), [np.round(q_).astype(np.int32)], 1); r = int(p.get('off', .05) * S); mk &= cv2.dilate(no, np.ones((2 * r + 1, 2 * r + 1), np.uint8)) == 0
        mk = cv2.erode(cv2.morphologyEx(mk.astype(np.uint8), cv2.MORPH_OPEN, np.ones((25, 25), np.uint8)), np.ones((5, 5), np.uint8)).astype('f'); shown.append((k, got * mk[..., None]))
        if not mk.any(): continue
        if not m.any(): im, m = got * mk[..., None], mk; continue
        new = mk * (m < .5)                                      # in the leader's colour: the slow colour of this one is bent to the leader's round the edge of what it adds
        if new.sum() < 400: continue
        both = mk * m; ref = spread(im, m, 20); mine = spread(got, mk, 20); ratio = np.log((ref + 6) / (mine + 6)); near = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3))), (0, 0), 90)[..., None]; al = float(p.get('hold', .75)); got = (got + 6) * np.exp(ratio * al) - 6
        soft = cv2.GaussianBlur(cv2.erode(m, np.ones((13, 13))), (0, 0), 4); soft = np.where(m > .5, np.clip(soft * 1.0 / .6, 0, 1), 0) * (both > 0) + (m > .5) * (both == 0); w_ = np.where(mk > .5, 1 - soft, 0)[..., None]; im = im * (1 - w_) + got * w_; m = np.maximum(m, mk)
    ref = spread(im, m, 26); calm = p.get('calm', 0)
    if calm: lum = ref @ np.array([.11, .59, .3], 'f'); top = np.percentile(lum[m > .5], 45); g = np.where(lum > top, (top / np.maximum(lum, 1)) ** calm, 1)[..., None]; mid = np.median(ref[(m > .5) & (lum < top * 1.1)], 0); ref2 = ref * g; hue = mid / mid.mean(); k_ = np.clip(1 - g, 0, 1) * 1.2; ref2 = ref2 * (1 - k_) + ref2.mean(-1, keepdims=True) * hue * k_
    else: ref2 = ref
    rough = (im + 4) / (ref + 4); seen = m > .5
    if p.get('grain'):           # the light of them all, the tiles of this one alone
        g_ = [x_ for k_, x_ in shown if k_ == p['grain']][0]; gm = (g_.sum(-1) > 0).astype('f'); rough = (g_ + 4) / (spread(g_, gm, 26) + 4); m = gm
    rough = np.where(m[..., None] > .5, rough, 0).astype('f'); T = p.get('period'); vert = lambda z_: (z_ - p['box'][2]) * S if p['axis'] == 1 else (p['box'][3] - z_) * S; at_ = T and (vert(p['phase'][1]) % (T[1] * S), ((p['phase'][0] - p['box'][0]) * S) % (T[0] * S)); out, have = tiles(rough, m, [T[1] * S, T[0] * S], at_, p.get('seed', 5)) if T else grow(rough, m, seed=p.get('seed', 5), size=int(p.get('patch', .4) * S)); out = np.where(have[..., None], out, 1); res = np.clip(out * (ref2 + 4) - 4, 0, 255).astype(np.uint8)
    cv2.imwrite('%s/%s.png' % (a.out, p['name']), res); s = 700 / max(w, h); lay = [cv2.resize(x_, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) for x_ in [res, np.where(seen[..., None], res, 0).astype(np.uint8)] + [np.clip(x_, 0, 255).astype(np.uint8) for _, x_ in shown]]
    for l_, x_ in zip(['whole', 'seen'] + [str(k) for k, _ in shown], lay): cv2.putText(x_, l_, (8, 30), 0, .9, (0, 255, 255), 2)
    cv2.imwrite('%s/%s.look.jpg' % (a.out, p['name']), np.hstack(lay)); print(p['name'], w, h, '%.0f%% shown' % (100 * seen.mean()), flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); [ap.add_argument('--' + n, required=n != 'only') for n in ('set', 'views', 'painted', 'things', 'plates', 'out', 'only')]; a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); z = dict(np.load(a.things)); z.update(H=z.get('H0', z['H']), own=z.get('own0', z['own'])); views = json.load(open(a.views + '/views.json'))
    views = [v for v in views if os.path.exists('%s/v%03d.png' % (a.painted, v['k']))]
    for p in json.load(open(a.plates)):
        if not a.only or p['name'] in a.only.split(','): make(p, a, views, z)
