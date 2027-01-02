#!/usr/bin/env python3
"""Every thing in a painted room in clean stuff of its own (Major Arcana 6, 2027-01-02; Andy, of the rooms of chapters 2 to 5: "super rough and unrealized").

Nineteen paintings of one kitchen agree about its walls and not about the third rung of a stool: laid on small things they leave shreds. Here a thing keeps what the paintings agree on, how light it is
where (slowly, over a hand's breadth) and its colour, and the rest is one clean piece of the same painter's wood, enamel or paint, laid along the grain of each board by itself.

fix.json "wear": [{"of": [names], "but": [names], "box": only in here, "cloth": "wood" (plates/cloth_wood.png, a flat clean piece; none: each piece of the thing keeps one colour, its own), "px": its texels a metre, "long": [low, high] only pieces this long, "high": [low, high] only pieces this tall,
  "light": 0 to 1 how much of the painted light stays, "blur": metres it is taken over, "gain": [r, g, b] or one number, "col": [r, g, b] the colour itself, "vary": how much one board differs from the next, "rim": only this far in from the edges of each thing (a picture's frame), "form": how much a side turned away from the windows is darker, "same": true, every piece "col", "mix": 1 all of it .. 0 none}]"""
import os, numpy as np, cv2


def pieces(T):
    """which triangles hang together: a leg, a board, a knob"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    v = np.round(T.reshape(-1, 3) * 2000).astype(np.int64); _, i = np.unique(v, axis=0, return_inverse=True); i = i.reshape(-1, 3); n = i.max() + 1
    a, b = np.r_[i[:, 0], i[:, 1]], np.r_[i[:, 1], i[:, 2]]; k, l = connected_components(coo_matrix((np.ones(len(a), np.int8), (a, b)), (n, n)), False); return k, l[i[:, 0]]


def slow_light(Q, n, l, S):
    """the light of the paint over a hand's breadth, on each way a side faces by itself: a mean in cubes, read smoothly between them"""
    from scipy.spatial import cKDTree
    way = np.abs(n).argmax(1) * 2 + (np.take_along_axis(n, np.abs(n).argmax(1)[:, None], 1)[:, 0] > 0); g = np.floor(Q / S).astype(np.int64); key = ((g[:, 0] + 2048) * 4096 + g[:, 1] + 2048) * 4096 + g[:, 2] + 2048; key = key * 8 + way
    u, inv = np.unique(key, return_inverse=True); c = np.bincount(inv).astype('f'); m = np.bincount(inv, l) / c; at = np.stack([np.bincount(inv, Q[:, k]) / c for k in range(3)], 1); w6 = np.bincount(inv, way) / c
    far = np.concatenate([at, w6[:, None] * 50], 1); d, i = cKDTree(far).query(far, k=min(9, len(far)), workers=-1); d = d.reshape(len(far), -1); i = i.reshape(len(far), -1); w = np.exp(-(d / (1.1 * S)) ** 2) * np.minimum(c[i], 60); m = (m[i] * w).sum(1) / w.sum(1)      # the cubes among themselves
    out = np.zeros(len(Q), 'f'); tree = cKDTree(far)
    for s in range(0, len(Q), 1 << 19):
        d, i = tree.query(np.concatenate([Q[s:s + (1 << 19)], way[s:s + (1 << 19), None] * 50.], 1), k=min(6, len(far)), workers=-1); d = d.reshape(len(d), -1); i = i.reshape(len(i), -1); w = np.exp(-(d / (.75 * S)) ** 2) + 1e-6; out[s:s + (1 << 19)] = (m[i] * w).sum(1) / w.sum(1)
    return out


def wear(rgb, b, place, cell, nn, P, folder, say=print):
    names = [x for x in np.unique(place.name) if any(w in x for w in b['of']) and not any(w in x for w in b.get('but', []))]; tri = np.isin(place.name, names)
    if 'box' in b: lo, hi = np.array(b['box'][:3], float), np.array(b['box'][3:], float); tri &= ((place.hi > lo) & (place.lo < hi)).all(1)
    if not tri.any(): say('wear: nothing of', b['of']); return
    ix = np.where(tri)[0]; T = P[ix]; k, l = pieces(T); cen = np.zeros((k, 3)); E = np.zeros((k, 3, 3)); long, slim, rise = np.zeros(k), np.zeros(k), np.zeros(k)
    o = np.argsort(l, kind='stable'); cut = np.r_[0, np.where(np.diff(l[o]))[0] + 1, len(o)]
    for q in range(len(cut) - 1):
        j = o[cut[q]:cut[q + 1]]; v = T[j].reshape(-1, 3); c = l[j[0]]; cen[c] = (v.min(0) + v.max(0)) / 2; size = np.ptp(v, 0); a = np.eye(3)
        if size.min() > .25 * size.max() or True:                # boards that stand askew: their own axes, where they are clearer than the room's
            x = v - v.mean(0); w_, e_ = np.linalg.eigh(x.T @ x); e_ = e_[:, ::-1].T; own_ = np.ptp(v @ e_.T, 0)
            if np.prod(own_ + 1e-3) < .8 * np.prod(size + 1e-3): a = e_; size = own_
        r = np.argsort(-size); E[c] = a[r]; long[c] = size[r[0]]; slim[c] = size[r[2]]; rise[c] = np.ptp(v[:, 1])
    if 'long' in b: good = (long >= b['long'][0]) & (long <= b['long'][1]); keep = good[l]; tri[ix[~keep]] = False
    if 'high' in b: good = (rise >= b['high'][0]) & (rise <= b['high'][1]); tri[ix[~good[l]]] = False
    of = np.full(len(P), -1); of[ix] = l; cc = cell[tri[place.of[cell]]]
    if not len(cc): return
    Q, t = place(cc)
    if 'box' in b: m = ((Q > lo) & (Q < hi)).all(1); cc, Q, t = cc[m], Q[m], t[m]
    if 'rim' in b:                                           # only the frame round a picture, each thing by its own edges
        m = np.zeros(len(Q), bool)
        for x in names: w = place.name[t] == x; a, z = P[place.name == x].reshape(-1, 3).min(0), P[place.name == x].reshape(-1, 3).max(0); thin = np.argmin(z - a); d = np.minimum(Q[w] - a, z - Q[w]); d[:, thin] = 9; m[w] = d.min(1) < b['rim']
        cc, Q, t = cc[m], Q[m], t[m]
    n = nn[t]; p_ = of[t]; old = rgb[cc].astype('f'); lum = old @ np.array([.3, .59, .11], 'f'); rng = np.random.default_rng(len(names) + k)
    L = slow_light(Q, n, np.sqrt(lum), b.get('blur', .09)) ** 2; mid = np.median(L); rel = np.clip(L / max(mid, 1), b.get('dark', .38), b.get('lit', 1.9)) ** b.get('light', .8)
    sun = np.array(b.get('sun', [.45, .75, .48]), float); sun /= np.linalg.norm(sun); rel *= 1 - b.get('form', .22) * (.5 - .5 * (n @ sun)); rel *= (1 + b.get('vary', .07) * rng.standard_normal(k))[p_].clip(.7, 1.3)
    if b.get('cloth'):
        pic = cv2.imread(os.path.join(folder, 'cloth_%s.png' % b['cloth']))[..., ::-1].astype('f'); S = b.get('px', 600); h, w = pic.shape[:2]; col = np.median(pic.reshape(-1, 3), 0)
        e1, e2, e3 = E[p_, 0], E[p_, 1], E[p_, 2]; end = np.abs((n * e1).sum(1)) > .8; u = (Q * e1).sum(1); u[end] = (Q[end] * e2[end]).sum(1) * 2.5; side = np.cross(n, e1); side /= np.maximum(np.linalg.norm(side, axis=1), 1e-6)[:, None]; v = (Q * side).sum(1); v[end] = (Q[end] * e3[end]).sum(1)
        off = rng.random((k, 2)) * 7; x, y = (u + off[p_, 0]) * S, (v + off[p_, 1]) * S; fold = lambda q, m: (m - 1.001) - np.abs(np.mod(q, 2 * m - 2) - (m - 1)); x, y = fold(x, w).astype('f').clip(0, w - 1.01), fold(y, h).astype('f').clip(0, h - 1.01); new = np.zeros((len(x), 3), 'f')
        for s in range(0, len(x), 1 << 20): r = slice(s, s + (1 << 20)); q = len(x[r]); pad = -q % 1024; new[r] = cv2.remap(pic, np.pad(x[r], (0, pad)).reshape(-1, 1024), np.pad(y[r], (0, pad)).reshape(-1, 1024), cv2.INTER_LINEAR).reshape(-1, 3)[:q]
        if b.get('hue'): own_ = np.median(old[lum > np.percentile(lum, 30)], 0); new *= (own_ / own_.mean()) / (col / col.mean()) * b['hue'] + 1 - b['hue']
        if b.get('level'): new *= np.median(lum) / max(col @ np.array([.3, .59, .11]), 1) * b['level'] + 1 - b['level']
        new[end] *= .82
    else:
        H = b.get('bands', 0); band = np.zeros(len(p_), np.int64) if not H else np.floor((Q[:, 1] - Q[:, 1].min()) / H).astype(np.int64)      # what was turned on a wheel has its stripes, its lid and its foot by height
        key = p_.astype(np.int64) * 4096 + band; new = np.zeros_like(old); o = np.argsort(key, kind='stable'); cut = np.r_[0, np.where(np.diff(key[o]))[0] + 1, len(o)]; whole = {}
        for q in range(len(cut) - 1):
            j = o[cut[q]:cut[q + 1]]; s_ = old[j[::max(1, len(j) // 400)]]; y_ = s_.mean(1)
            if b.get('rich'): y_ = (s_.max(1) - s_.min(1)) / (s_.max(1) + 20); s_ = s_[y_ >= np.percentile(y_, 100 * (1 - b['rich']))]      # glass: the side that was painted, not the one that took the wall
            else: s_ = s_[(y_ >= np.percentile(y_, 25)) & (y_ <= np.percentile(y_, 85))]
            c = np.median(s_, 0)
            if b.get('leaf') and long[p_[j[0]]] < .24 and slim[p_[j[0]]] < .045 and c[1] < 1.03 * c[0]: c = np.array([88, 104, 46.]) * (.75 + .5 * rng.random())      # a leaf that took the wall behind it is green all the same
            elif b.get('leaf') and slim[p_[j[0]]] >= .045 and long[p_[j[0]]] < .3 and c[1] > .82 * c[0]: c = np.array([158, 84, 44.]) * (.85 + .3 * rng.random())      # and its pot is clay
            new[j] = c
        rel /= max(np.median(rel), .2); rel = rel.clip(.5, 1.5)
    if b.get('same'): new[:] = np.array(b['col'], 'f'); new *= 1 + b.get('vary', .03) * rng.standard_normal((k, 3)).astype('f')[p_] * .6      # all of one batch: a tile is no browner for the board that leans on it
    elif 'col' in b: new = new / np.maximum(np.median(new.reshape(-1, 3), 0), 1) * np.array(b['col'], 'f')
    warm = np.clip((rel / np.median(rel) - 1.08) * 2.2, 0, 1)[:, None] * b.get('sunny', .6)       # where the sun lies it is yellower, not only lighter
    new = new * rel[:, None] * (1 + warm * np.array([.05, -.01, -.14])) * np.array(b.get('gain', 1), 'f'); m = b.get('mix', 1.); rgb[cc] = np.clip(old * (1 - m) + new * m + rng.random((len(cc), 1)), 0, 255).astype(np.uint8)
    say('%s: %d pieces, %d spots in %s' % (','.join(b['of'])[:60], k, len(cc), b.get('cloth', 'one colour each')))
