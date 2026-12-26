#!/usr/bin/env python3
"""lay_room.py — a painted room as standing layers (draft 1, 2026-12-25).

A room Andy painted from several sides is shown one painting at a time, each from the spot it was painted from, untouched
and at its full sharpness. So that the camera can move a little and the river lies truly behind the window, the painting
is taken apart into layers (the river, the gallery's rail, the walls, the desk, the lamp, the chair …), every one with its
own outline and its own distance. What a layer hides is filled in behind it. rooms/PLACE.json holds only the outlines, read
off the paintings by eye, and where each layer stands; no painting goes into the repo.

  python3 godot/tools/splat/lay_room.py --place v5_dante_office --painted DIR [--only high,chair] [--out godot/assets/3d/splats]

DIR holds the painter's own pictures (ask/vNNN.back.png); the finished ones are bent here and there.
Writes PLACE.PICTURE.room.bin: "MML1", the length of a JSON header, the header, its parts (as pack_place.py).
"""
import argparse, json, os, sys
import numpy as np
import cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from pack_place import write
from pics import webp, read
W, H, CELL = 2048, 1152, 16
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)


def turn(a, b, r):
    c, s, cp, sp = np.cos(b), np.sin(b), np.cos(a), np.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]) @ np.array([[np.cos(r), -np.sin(r), 0], [np.sin(r), np.cos(r), 0], [0, 0, 1]])


def rays(cam, x, y):
    """which way the pixels look, one metre along the lens"""
    f = H / 2 / np.tan(np.radians(cam[5]) / 2); d = np.stack([(np.asarray(x, float) - W / 2) / f, (H / 2 - np.asarray(y, float)) / f, -np.ones_like(np.asarray(x, float))], -1); return d @ turn(cam[3], cam[4], cam[6]).T


def hit(cam, p, y):
    d = rays(cam, *p); t = (y - cam[1]) / d[1]; return np.array(cam[:3]) + d * t


def far_along(cam, how, room, d):
    """how far along each ray a surface lies"""
    o = np.array(cam[:3]); v = lambda a: room[a] if isinstance(a, str) else a
    if 'y' in how and len(how) == 1: return (v(how['y']) - o[1]) / np.where(abs(d[..., 1]) < 1e-6, 1e-6, d[..., 1])
    if 'x' in how: return (v(how['x']) - o[0]) / np.where(abs(d[..., 0]) < 1e-6, 1e-6, d[..., 0])
    if 'z' in how: return (v(how['z']) - o[2]) / np.where(abs(d[..., 2]) < 1e-6, 1e-6, d[..., 2])
    if 'box' in how:                                         # the room itself, from inside
        out = np.full(d.shape[:-1], 1e9)
        for ax, lo, hi in ((0, 'xW', 'xE'), (1, 'yF', 'yC'), (2, 'zN', 'zS')): t = (np.where(d[..., ax] > 0, room[hi], room[lo]) - o[ax]) / np.where(abs(d[..., ax]) < 1e-6, 1e-6, d[..., ax]); out = np.minimum(out, np.where(t > 0, t, 1e9))
        return out
    if 'through' in how: a, b = (hit(cam, p, v(how['y'])) for p in how['through']); n = np.cross(b - a, [0, 1, 0]); return ((a - o) @ n) / np.where(abs(d @ n) < 1e-6, 1e-6, d @ n)
    a = hit(cam, how['stand'], v(how['y'])) if 'stand' in how else o + rays(cam, W / 2, H / 2) * how['off']; n = turn(0, cam[4], 0) @ np.array([0, 0, 1.]); return ((a - o) @ n) / np.where(abs(d @ n) < 1e-6, 1e-6, d @ n)


def outline(polys, size=(H, W), ss=4):
    m = np.zeros(size, np.float32)
    for p in polys:
        q = np.array(p, np.float64); a = np.zeros(size, np.uint8); cv2.fillPoly(a, [np.round((q + .0) * 256).astype(np.int32)], 255, lineType=cv2.LINE_AA, shift=8); m = np.maximum(m, a / 255.)
    return m


def bars(lines, size=(H, W)):
    """things drawn as lines: [[x, y, half width], …]"""
    polys = []
    for l in lines:
        for (x0, y0, a), (x1, y1, b) in zip(l[:-1], l[1:]):
            n = np.array([y0 - y1, x1 - x0], float); n /= max(np.linalg.norm(n), 1e-6); polys.append([[x0 + n[0] * a, y0 + n[1] * a], [x1 + n[0] * b, y1 + n[1] * b], [x1 - n[0] * b, y1 - n[1] * b], [x0 - n[0] * a, y0 - n[1] * a]])
    return outline(polys, size)


ball = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def grown(m, r):
    """an outline a little farther out, its rim soft"""
    k = max(int(np.ceil(r)), 0); m = cv2.dilate(m, ball(k)) if k else m; return cv2.GaussianBlur(m, (0, 0), .8)


def mirror(m):
    """for every pixel of a hole its mirror image beyond the nearest edge, along its row or its column"""
    def one(a):
        h, w = a.shape; x = np.tile(np.arange(w), (h, 1)); far = 1 << 20; l = np.maximum.accumulate(np.where(~a, x, -far), 1); r = np.minimum.accumulate(np.where(~a, x, far)[:, ::-1], 1)[:, ::-1]; return np.where(x - l <= r - x, 2 * l + 1 - x, 2 * r - 1 - x), np.minimum(x - l, r - x)
    (x, dx), (y, dy) = one(m), [a.T for a in one(m.T)]; yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]]; q = dx <= dy; return np.where(q, x, xx), np.where(q, yy, y)


def fill(pic, hole, never=None, ways=None):
    """the picture with a hole painted shut: broad light from round it, small detail from beside it (ways: how far to look, across or [across, down])"""
    m = hole > 0
    if not m.any(): return pic.copy()
    never = m if never is None else never | m; src = pic.astype(np.float32); soft = lambda a, s: cv2.blur(cv2.blur(a, (s, s)), (s, s)); k = (~never).astype(np.float32); ways = ways or [60, -60, 100, -100, 150, -150, 210, -210, 280, -280]
    fine = np.clip((src + 5) / (soft(src * k[..., None], 91) / np.maximum(soft(k, 91), 1e-3)[..., None] + 5), 0, 7); det = np.ones_like(src); todo = m.copy(); yy, xx = np.mgrid[0:H, 0:W]
    for w in ways:
        if w == 'mirror': x3, y3 = mirror(m)      # as if a mirror stood at the hole's nearest edge: nothing repeats and nothing breaks off
        elif w == 'any': x3, y3 = mirror(m | never)
        elif isinstance(w, dict): (vx, vy), (x0, x1) = w['to'], w['x']; x3 = np.where((xx >= x0) & (xx < x1), np.round(vx + (xx - vx) * w['by']).astype(int), -1); y3 = np.round(vy + (yy - vy) * w['by']).astype(int)      # a quay that runs away from the eye goes on toward the same point
        else: dx, dy = w if isinstance(w, (list, tuple)) else (w, 0); x3, y3 = xx + dx, yy + dy
        x2, y2 = np.clip(x3, 0, W - 1), np.clip(y3, 0, H - 1); g = todo & (x2 == x3) & (y2 == y3) & ~never[y2, x2]
        if g.any(): r = np.minimum(cv2.distanceTransform(g.astype(np.uint8), cv2.DIST_L2, 3) / 4, 1)[..., None]; det *= np.where(g[..., None], fine[y2, x2] ** r, 1); todo &= ~g
        if not todo.any(): break
    a = src * k[..., None]; low = np.zeros_like(src); have = np.zeros((H, W), np.float32)
    for s in (9, 21, 45, 91, 181, 361, 721): e = soft(k, s); g = np.clip(e * 4, 0, 1) * (1 - have); low += (soft(a, s) / np.maximum(e, 1e-3)[..., None]) * g[..., None]; have += g
    low = np.where(m[..., None], cv2.GaussianBlur(np.where((m | never)[..., None], low, src), (0, 0), 3), src); return np.where(m[..., None], np.clip((low + 5) * det - 5, 0, 255), src).astype(np.uint8)


def places(cam, room, d):
    """where on the room's own six sides each ray lands, and on which"""
    o = np.array(cam[:3]); T = []
    for ax, lo, hi in ((0, 'xW', 'xE'), (1, 'yF', 'yC'), (2, 'zN', 'zS')): t = (np.where(d[..., ax] > 0, room[hi], room[lo]) - o[ax]) / np.where(abs(d[..., ax]) < 1e-6, 1e-6, d[..., ax]); T.append(np.where(t > 0, t, 1e9))
    T = np.stack(T); s = T.argmin(0); return o + d * T.min(0)[..., None], s * 2 + (np.take_along_axis(np.moveaxis(d, -1, 0), s[None], 0)[0] > 0)


def marks(P):
    """what is known of the room as this painting has it: its corners, and its window's edges where both are in the picture"""
    r = P['room']; k = {'x': [r['xW'], r['xE']], 'y': [r['yF'], r['yC']], 'z': [r['zN'], r['zS']]}; q = np.array([p for g in panes(P) for p in g], float); side = 5 if 'pane' in P or P.get('lead') else 4; win = {}
    if len(q):
        z = P.get('pane', r['zS'] if side == 5 else r['zN']); z = r[z] if isinstance(z, str) else z; d = rays(P['cam'], q[:, 0], q[:, 1]); X0 = np.array(P['cam'][:3]) + d * ((z - P['cam'][2]) / d[:, 2])[:, None]
        for a, ax in (('x', 0), ('y', 1)):
            for f, name in ((np.argmin, 'lo'), (np.argmax, 'hi')): i = f(X0[:, ax]); win[a + name] = float(X0[i, ax]) if 12 < q[i, 0] < W - 12 and 12 < q[i, 1] < H - 12 else None
    return k, side, win


def borrowed(name, pic, hole, all_, get, log=lambda *a: None):
    """the walls and the floor behind things, taken from the other paintings of the same room: they show the same spot from beside it"""
    P = all_[name]; yy, xx = np.where(hole); d = rays(P['cam'], xx + .5, yy + .5); X0, s0 = places(P['cam'], P['room'], d); ka, sa, wa = marks(P); best = np.full(len(xx), -1.); col = np.zeros((len(xx), 3), np.float32)
    full = rays(P['cam'], X[::2, ::2] + .5, Y[::2, ::2] + .5); XF, sF = places(P['cam'], P['room'], full); mine = pic[::2, ::2].astype(np.float32); free = ~hole[::2, ::2]
    for b, Q in all_.items():
        if b == name or 'room' not in Q or not Q.get('lend', 1) or not any(L['name'] == 'room' for L in Q['layers']): continue
        kb, sb, wb = marks(Q); src = get(Q['from'])
        for m in Q.get('mend', []): src = mended(src, m, get)
        hid = cv2.dilate(outline(Q['things']), ball(4)) if Q.get('things') else np.zeros((H, W), np.float32)      # what stands there too, though it was left on the wall
        for L in Q['layers'][[L['name'] for L in Q['layers']].index('room') + 1:]:
            if L.get('leaf'): continue
            hid = np.maximum(hid, cv2.dilate(shape_of(L), ball(max(L.get('spill', 0), 7))))
        hid = np.maximum(hid, cv2.dilate(glass_of(Q), ball(1))) > .02

        def seen_there(X1, side):
            Z = X1.copy()
            for ax, a in enumerate('xyz'):
                p, q = list(ka[a]), list(kb[a])
                M = np.interp(X1[..., ax], p, q)
                if a != 'z' and sa == sb and all(wa.get(a + e) is not None and wb.get(a + e) is not None for e in ('lo', 'hi')): M = np.where(side == sa, np.interp(X1[..., ax], [p[0], wa[a + 'lo'], wa[a + 'hi'], p[1]], [q[0], wb[a + 'lo'], wb[a + 'hi'], q[1]]), M)
                Z[..., ax] = M
            v = (Z - np.array(Q['cam'][:3])) @ turn(*[Q['cam'][i] for i in (3, 4, 6)]); f = H / 2 / np.tan(np.radians(Q['cam'][5]) / 2); z = np.maximum(-v[..., 2], 1e-3); u, w = v[..., 0] / z * f + W / 2 - .5, H / 2 - v[..., 1] / z * f - .5
            ok = (-v[..., 2] > .15) & (u > 3) & (w > 3) & (u < W - 4) & (w < H - 4); ok &= ~hid[np.clip(np.round(w).astype(int), 0, H - 1), np.clip(np.round(u).astype(int), 0, W - 1)]; return u.astype(np.float32), w.astype(np.float32), ok, f / z
        take = lambda im, u, w: cv2.remap(im, u if u.ndim == 2 else u[None], w if w.ndim == 2 else w[None], cv2.INTER_LINEAR)
        u, w, ok, _ = seen_there(XF, sF); there = take(src, u, w).astype(np.float32); both = (ok & free).astype(np.float32); bl = lambda a: cv2.GaussianBlur(a, (0, 0), 45); e = bl(both)
        wide = lambda a, k: (bl(a * k[..., None]) + a.reshape(-1, 3)[k.reshape(-1) > 0].mean(0) * .02) / (e[..., None] + .02) if k.sum() > 500 else np.ones_like(a)
        gain = np.clip((wide(mine, both) + 3) / (wide(there, both) + 3), .35, 1.8) if both.sum() > 500 else np.ones_like(mine)
        u, w, ok, dens = seen_there(X0, s0)
        if not ok.any(): continue
        # the best is the one that sees it straight and close
        n = np.array([[1., 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]])[s0]; to = np.array(Q['cam'][:3]) - X0; face = np.clip((to * n).sum(1) / np.linalg.norm(to, axis=1), 0, 1); score = np.where(ok & (face > np.where(s0 // 2 == 1, .1, .34)), dens * (.15 + face), -1); g = score > best
        near = float((np.abs(there - mine).mean(2) * both).sum() / max(both.sum(), 1)); log('    %-7s sees %.2f of it, %.0f px of common wall, off by %.1f' % (b, ok.mean(), both.sum() * 4, near))
        c = np.concatenate([take(src, u[i:i + 30000], w[i:i + 30000])[0] for i in range(0, len(u), 30000)]).astype(np.float32) * gain[yy // 2, xx // 2]; col[g] = c[g]; best[g] = score[g]
    out = pic.copy(); got = np.zeros((H, W), bool); k = best > 0; out[yy[k], xx[k]] = np.clip(col[k], 0, 255).astype(np.uint8); got[yy[k], xx[k]] = True; return out, got


def beyond(pic, P, fold=28, shy=7, wet=40):
    """the view goes on past the window's frame, for an eye that moves: mirrored at its sides; above and below only the nearest sky and water, back and forth, or a spire would hang upside down"""
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [cv2.convexHull(np.round(np.concatenate([np.array(q, float) for q in (P.get('open') or P['glass'])])).astype(np.int32))], 1); xs = np.where(m.any(0))[0]
    a, b = max(xs[0] + shy, 0) if xs[0] > 0 else 0, xs[-1] - shy if xs[-1] < W - 1 else W - 1; x = np.arange(W); x = np.where(x < a, 2 * a - x, np.where(x > b, 2 * b - x, x)); x = np.clip(x, a, b)
    top = m.argmax(0); low = H - 1 - m[::-1].argmax(0); top = np.where(top > 0, top + shy, 0)[x]; low = np.where(low < H - 1, low - wet, H - 1)[x]; tri = lambda d, f: f - np.abs(np.mod(d, 2 * f) - f); y = np.arange(H)[:, None]; deep = np.clip((low - P['water'][0]) * .55, 12, 110); y2 = np.round(np.where(y < top, top + tri(top - y, fold), np.where(y > low, low - tri(y - low, deep), y))).astype(int); far = pic
    for q in P.get('lone', []): k = cv2.dilate((outline([q['line']]) > .5).astype(np.uint8), ball(3)) > 0; far = fill(far, k, never=k | (m == 0), ways=q['ways'])      # there is only one boat on that river
    go = np.clip(cv2.distanceTransform(m, cv2.DIST_L2, 3) / 8, 0, 1)[..., None]; far = far[np.clip(y2, 0, H - 1), np.tile(x, (H, 1))]; return (pic * go + far * (1 - go)).astype(np.uint8)


def runs_on(L, P, by=280):
    """a rail outside does not end where the window does: its long bars go on past the frame, both ways"""
    q = np.concatenate([np.array(a, float) for a in (P.get('open') or P['glass'])]); L['runs'] = [q[:, 0].min() + 8, q[:, 0].max() - 8]; new = []
    for l in L['bars']:
        if abs(l[-1][0] - l[0][0]) > 100: l = [list(a) for a in l]; go = lambda a, b, d: [b[0] + d, b[1] + (b[1] - a[1]) / (b[0] - a[0]) * d, max(b[2] + (b[2] - a[2]) / (b[0] - a[0]) * d, 1.)]; l = [go(l[1], l[0], -by)] + l + [go(l[-2], l[-1], by)]
        new.append(l)
    L['bars'] = new


def along(pic, L):
    """the paint of a rail past the frame: its own, from the other side of the frame's edge"""
    a, b = L['runs']; x = np.arange(W, dtype=np.float32); x2 = np.clip(np.where(x < a, 2 * a - x, np.where(x > b, 2 * b - x, x)), a, b).astype(np.float32); out = pic; yy = np.arange(H, dtype=np.float32)[:, None]
    for l in L['bars']:
        if abs(l[-1][0] - l[0][0]) < 100: continue
        q = np.array(l, float); y, y2, w = (np.interp(u, q[:, 0], q[:, i]).astype(np.float32) for u, i in ((x, 1), (x2, 1), (x, 2))); at = (np.abs(yy - y) < w + 5) & ((x < a) | (x > b)) & (x > q[0, 0]) & (x < q[-1, 0])
        out = np.where(at[..., None], cv2.remap(pic, np.tile(x2, (H, 1)), yy - y + y2, cv2.INTER_LINEAR), out)
    return out


def far_of(pic, P, others, reach=60):
    """what lies outside a window: first the rail is taken away (water from just above or below it), then the window's bars, then whatever stands before it"""
    glass = glass_of({'glass': P['open']} if P.get('open') else P); keep = cv2.erode((glass > .5).astype(np.uint8), ball(P.get('shy', 4))) > 0; near = cv2.distanceTransform((glass <= .5).astype(np.uint8), cv2.DIST_L2, 5) < reach
    rail = np.max([cv2.dilate((L['_mask'] > .02).astype(np.uint8), ball(3)) for L in P['layers'] if L['name'] == 'rail'] or [np.zeros((H, W), np.uint8)], 0) > 0; out = pic
    if rail.any(): out = fill(out, rail & keep, never=rail | ~keep | others, ways=[[0, -18], [0, 18], [0, -26], [0, 26], [0, -36], [0, 36], [0, -60], [14, 0], [-14, 0], [24, -9], [-24, 9]])
    out = fill(out, near & (~keep | others), never=~keep | others, ways=(P.get('ways') or [60, -60, 100, -100, 150, -150, 210, -210, 280, -280]) + ['any']); return beyond(out, P) if P.get('water') and not P.get('outside') else out


def shape_of(L):
    m = outline(L.get('line', [])) if L.get('line') else np.zeros((H, W), np.float32)
    if L.get('bars'): m = np.maximum(m, bars(L['bars']))
    if L.get('less'): m = np.minimum(m, 1 - outline(L['less']))
    return m


def panes(P):
    """a window's panes; a leaded one as its columns [left edge above, below, right edge above, below] at two heights and its rows [upper edge left, right, lower edge left, right] at two places"""
    out = list(P.get('glass', []))
    for w in P.get('lead', []):
        (ya, yb), (xa, xb) = w['down'], w['along']; col = lambda t, b: (np.array([t, ya], float), np.array([b, yb], float)); row = lambda l, r: (np.array([xa, l], float), np.array([xb, r], float))
        def meet(p, q): (a, b), (c, d) = p, q; r, s = b - a, d - c; return (a + r * (((c - a)[0] * s[1] - (c - a)[1] * s[0]) / (r[0] * s[1] - r[1] * s[0]))).tolist()
        for lt, lb, rt, rb in w['cols']:
            for tl, tr, bl, br in w['rows']: out.append([meet(row(tl, tr), col(lt, lb)), meet(row(tl, tr), col(rt, rb)), meet(row(bl, br), col(rt, rb)), meet(row(bl, br), col(lt, lb))])
    return out


def glass_of(P): return outline(panes(P)) if P.get('glass') or P.get('lead') else np.zeros((H, W), np.float32)


def grid(cam, L, room):
    """the layer's own surface, as a net over the painting: where each knot stands"""
    m = cv2.dilate((L['_mask'] > .003).astype(np.uint8), ball(3)); gx, gy = np.arange(0, W + 1, CELL), np.arange(0, H + 1, CELL); GX, GY = np.meshgrid(gx, gy); out = 48.; GX2 = np.where(GX == 0, -out, np.where(GX == W, W + out, GX)); GY2 = np.where(GY == 0, -out, np.where(GY == H, H + out, GY))      # it goes on a little beyond the frame
    d = rays(cam, GX2, GY2); at = L['at'] if isinstance(L['at'], list) else [L['at']]; T = np.stack([far_along(cam, {k: v for k, v in a.items() if k != 'in'}, room, d) for a in at])
    if len(at) > 1:                                          # which of its faces a knot belongs to: the one it lies in, else the nearest
        D = []
        for a in at: q = np.zeros((H, W), np.uint8); cv2.fillPoly(q, [np.round(np.array(a['in'])).astype(np.int32)], 1); D.append(cv2.distanceTransform(1 - q, cv2.DIST_L2, 5)[np.clip(GY, 0, H - 1), np.clip(GX, 0, W - 1)])
        t = np.take_along_axis(T, np.argmin(np.stack(D), 0)[None], 0)[0]
    else: t = T[0]
    t = np.where((t <= .05) | (t > 400), 400, t); pts = np.array(cam[:3]) + d * t[..., None]
    n = GX.shape[1]; cells = m[:H // CELL * CELL, :W // CELL * CELL].reshape(H // CELL, CELL, W // CELL, CELL).max((1, 3)) > 0; cy, cx = np.where(cells); a = cy * n + cx; idx = np.stack([a, a + 1, a + n + 1, a, a + n + 1, a + n], 1).reshape(-1); use, ix = np.unique(idx, return_inverse=True)
    return pts.reshape(-1, 3)[use].astype(np.float32), ix.reshape(-1, 3).astype(np.int32)


def closer(cam, layers, room, by):
    """how much nearer the lens has to be drawn so that a camera moving half of `by` either way never sees past the painting's edge"""
    R = turn(cam[3], cam[4], cam[6]); f = H / 2 / np.tan(np.radians(cam[5]) / 2); s = np.linspace(0, 1, 60); edge = np.concatenate([np.stack([a, b], 1) for a, b in ((s * W, s * 0), (s * W, s * 0 + H), (s * 0, s * H), (s * 0 + W, s * H))]); which = np.repeat([1, 1, 0, 0], 60); need = 1.
    for L in layers:
        x, y = np.clip(edge[:, 0].astype(int), 0, W - 1), np.clip(edge[:, 1].astype(int), 0, H - 1); q = L['_mask'][y, x] > .5
        if not q.any(): continue
        at = L['at'] if isinstance(L['at'], list) else [L['at']]; d = rays(cam, edge[q, 0], edge[q, 1]); T = np.stack([far_along(cam, {k: v for k, v in a.items() if k != 'in'}, room, d) for a in at])
        if len(at) > 1: D = np.stack([[-cv2.pointPolygonTest(np.float32(a['in']), (float(u), float(v)), True) for u, v in edge[q]] for a in at]); T = np.take_along_axis(T, D.argmin(0)[None], 0)
        t = np.where((T[0] <= .05) | (T[0] > 400), 400, T[0]); X0 = d * t[:, None]
        for side in (-.5, .5):
            v = (X0 - R @ (np.array([by[0], by[1], -by[2]]) * side)) @ R; z = np.maximum(-v[:, 2], .05); u = np.stack([v[:, 0] / z * f / (W / 2), v[:, 1] / z * f / (H / 2)], 1); a = np.abs(u[np.arange(len(u)), which[q]]); need = max(need, 1 / max(a.min(), .5))
    return float(need)


def seen(layers):
    """of every layer only what nothing stands before"""
    out, over = [], np.zeros((H, W), bool)
    for L in reversed(layers): out.append({**L, '_mask': ((L['_mask'] > .5) & ~over).astype(np.float32)}); over |= L['_mask'] > .5
    return out[::-1]


def png(a): return cv2.imencode('.png', a[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 7])[1].tobytes()


def picture(place, name, P, all_, painted, out, log=print):
    get = lambda k: np.ascontiguousarray(read('%s/v%03d.back.png' % (painted, k)) if os.path.exists('%s/v%03d.back.png' % (painted, k)) else read('%s/v%03d.png' % (painted, k)))[..., :3]
    cam, room = P['cam'], P['room']; pic = get(P['from']); assert pic.shape == (H, W, 3), pic.shape
    for m in P.get('mend', []): pic = mended(pic, m, get)
    whole = pic; pic = pic.copy()
    for m in P.get('bar', []): pic = mended(pic, m, get)
    glass = glass_of(P); layers = P['layers']; front = np.zeros((H, W), np.float32)
    for L in layers:
        if L['name'] == 'rail' and L.get('bars') and (P.get('open') or P.get('glass')) and not L.get('ends'): runs_on(L, P)
        L['_mask'] = np.ones((H, W), np.float32) if L.get('all') else shape_of(L)
        if L['name'] == 'room': L['_mask'] = 1 - cv2.GaussianBlur(cv2.erode(glass, ball(1)), (0, 0), .7) if glass.any() else L['_mask']
        elif not L.get('all') and L['name'] != 'far': L['_mask'] = grown(L['_mask'], L.get('grow', 1.5))
    sheets = [pic]; reach = P.get('reach', 60); off = lambda m: cv2.distanceTransform((m <= .5).astype(np.uint8), cv2.DIST_L2, 5) if (m > .5).any() else np.full((H, W), 1e6, np.float32); has_far = any(L['name'] == 'far' for L in layers)
    for i, L in enumerate(layers):                           # what stands before a layer, painted shut behind it
        over = np.max([cv2.dilate(M['_mask'], ball(M['spill'])) if M.get('spill') else M['_mask'] for M in layers[i + 1:] if not M.get('leaf')] or [front], 0) > .02; n = L['name']; L['sheet'] = 0
        if L.get('hall'): new = hall(L)                      # what a door shows when it opens
        elif n == 'far':
            hide = np.max([M['_mask'] for M in layers if M['name'] not in ('far', 'room', 'rail') and not M.get('leaf')] or [front], 0) > .02; new = far_of(whole, P, hide, reach) if not P.get('outside') or P['outside'].get('keep') else None; new = outside(new, P, get, all_) if P.get('outside') else new
        else:
            own = L['_mask'] > .9; m = over & (off(L['_mask']) < (reach if n != 'room' else 1e9))
            if n != 'room': m &= off(L['_mask'] * ~over) < reach      # only as far as it could ever come into sight
            if (m & (L['_mask'] > .02)).sum() < 40: continue
            src, got = pic, np.zeros((H, W), bool)
            if n == 'room' and len(all_) > 1:               # first what the other paintings of this room show there, then what is still missing
                thin = np.max([M['_mask'] for M in layers[i + 1:] if M.get('bars') and not M.get('line')] or [front], 0) > .02      # behind a rail the wall itself goes on
                src, got = borrowed(name, pic, m & ~thin & (glass < .9), all_, get, log)
            m &= ~got; new = fill(src, m, never=(over & ~got) | ~own, ways=L.get('ways', P.get('ways'))); new = along(new, L) if L.get('runs') else new
            for q in P.get('own', []) if n == 'room' else []: U = over & (outline([q['line']]) > .5); f = fill(pic, U, never=over | ~own, ways=q['ways']); new = np.where(U[..., None], f, new)      # where this painting's own woodwork just goes on
        L['sheet'] = len(sheets); sheets.append(new)
    before = np.max([L['_mask'] for L in layers if L['name'] not in ('far', 'room') and not L.get('leaf')] or [front], 0)
    masks = []; head = {'cam': [float(a) for a in cam], 'layers': [], 'move': P.get('move'), 'size': [W, H]}; parts = []
    for L in layers:
        pts, ix = grid(cam, L, room); n = L['name']; sheet = L['sheet']; one = L.get('all') or L['_mask'].min() > .99
        head['layers'].append({'name': n, 'sheet': sheet, 'mask': -1 if one else len(masks), 'knots': len(pts), 'faces': len(ix), **{k: L[k] for k in ('hide', 'show', 'glow', 'hinge') if k in L}})
        if L.get('hinge'): q = np.array(L['hinge'], float); d = rays(cam, q[:, 0], q[:, 1]); head['layers'][-1]['hinge'] = [[round(float(v), 4) for v in x] for x in np.array(cam[:3]) + d * far_along(cam, L['at'], room, d)[:, None]]
        if not one: masks.append(np.clip(L['_mask'] * 255 + .5, 0, 255).astype(np.uint8))
        parts += [('at_' + n, pts.tobytes(), True), ('ix_' + n, ix[:, [0, 2, 1]].tobytes(), True)]
    if glass.any(): head['glass'] = len(masks); masks.append(np.clip(cv2.GaussianBlur(glass, (0, 0), .7) * (1 - before) * 255, 0, 255).astype(np.uint8)); pts, ix = grid(cam, {'_mask': glass, 'at': {'z': P['pane']} if 'pane' in P else {'z': 'zN'}}, room); parts += [('at_glass', pts.tobytes(), True), ('ix_glass', ix[:, [0, 2, 1]].tobytes(), True)]
    if P.get('water') and has_far: w = np.clip((Y - P['water'][0]) / 6, 0, 1) * (off(glass) < 5 * reach); w *= 1 - outline(P['still']) if P.get('still') else 1; head['river'] = [len(masks), P['water'][0] / H]; masks.append((cv2.GaussianBlur(w.astype(np.float32), (0, 0), 2) * 255).astype(np.uint8))
    head['rain'] = P.get('rain', 0.); head['close'] = round(closer(cam, seen(layers), room, P['move']['by']) + .004, 4) if P.get('move') else 1.
    if P.get('print'): head['print'] = {**{k: P['print'][k] for k in ('on', 'lines')}, 'corners': [[round(float(v), 5) for v in hit(cam, p, P['print']['y'])] for p in P['print']['quad']]}      # what is printed on a card, set by the game's own type
    while len(masks) % 3: masks.append(np.zeros((H, W), np.uint8))
    for i in range(0, len(masks), 3): parts.append(('mask%d' % (i // 3), png(np.dstack(masks[i:i + 3])), False))
    for i, s in enumerate(sheets): parts.append(('sheet%d' % i, webp(np.ascontiguousarray(s), 95 if i == 0 else 92), False))
    head['sheets'] = len(sheets); head['masks'] = len(masks) // 3; os.makedirs(out, exist_ok=True); write('%s/%s.%s.room.bin' % (out, place, name), head, parts)
    return dict(pic=pic, sheets=sheets, layers=layers, head=head, glass=glass, room=room)


def hall(L):
    """the passage behind a door: dark wood, the light of the stairs from one side, a strip of its floor"""
    (x0, y0), (x1, y1) = np.array(L['line'][0]).min(0), np.array(L['line'][0]).max(0); h = L['hall']; u, v = np.clip((X - x0) / (x1 - x0), 0, 1), np.clip((Y - y0) / (y1 - y0), 0, 1); c = lambda k: np.array(h[k], np.float32)
    a = c('dark') + (c('light') - c('dark')) * (np.exp(-((u - h.get('from', 0)) / .42) ** 2) * (.45 + .55 * np.exp(-((v - .35) / .45) ** 2)))[..., None]; floor = cv2.GaussianBlur((v > h.get('floor', .93)).astype(np.float32), (0, 0), 1.2)[..., None]; a = a * (1 - floor) + (a * .55 + c('light') * .3) * floor
    seam = np.exp(-((np.abs((u * 3.2) % 1 - .5) - .5) / .035) ** 2)[..., None]; return np.clip(a * (1 - .35 * seam * (1 - floor)), 0, 255).astype(np.uint8)


def flat(src, quad, size):
    """a slanted rectangle of a painting, seen straight on"""
    w, h = size; M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), np.float32(quad)); return cv2.warpPerspective(src, M, size, flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP)


def onto(dst, src, quad_src, quad_dst, m=None, soft=1.2):
    """a slanted piece of one painting laid over a slanted piece of another"""
    M = cv2.getPerspectiveTransform(np.float32(quad_src), np.float32(quad_dst)); s = np.sqrt(abs(np.linalg.det(M[:2, :2] / M[2, 2]))); src = cv2.GaussianBlur(src, (0, 0), max(.42 / s - .3, .01)) if s < .8 else src
    warped = cv2.warpPerspective(src, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); a = cv2.GaussianBlur(outline([quad_dst]) if m is None else m, (0, 0), soft)[..., None]; return np.clip(dst * (1 - a) + warped * a, 0, 255).astype(np.uint8)


def mended(pic, m, get):
    """what one painting shows and the others don't, settled: {"out": outline(s), "ways": …} paints it shut; {"take": k, "from": quad, "to": quad} brings the thing over from painting k"""
    if 'out' in m:
        h = outline(m['out'] if isinstance(m['out'][0][0], (list, tuple)) else [m['out']]); h = np.maximum(h, bars(m['bars'])) if m.get('bars') else h; hole = cv2.dilate((h > .02).astype(np.uint8), ball(m.get('grow', 2))) > 0; keep = None
        if m.get('only'): keep = ~(outline(m['only']) > .5)      # detail may come only from here
        new = fill(pic, hole, never=hole if keep is None else hole | keep, ways=m.get('ways')); a = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 1.2)[..., None]; return np.clip(pic * (1 - a) + new * a, 0, 255).astype(np.uint8)
    if m.get('like'): src = get(m['take']).astype(np.float32); have = lambda p, q: p[outline([q]) > .5].mean(0) + 2; src = np.clip(src * np.clip(have(pic.astype(np.float32), m['like']) / have(src, m['from']), .3, 1.6) * m.get('light', 1.), 0, 255).astype(np.uint8); return onto(pic, src, m['from'], m['to'], None, m.get('soft', .7))
    if 'take' in m: return onto(pic, get(m['take']), m['from'], m['to'], outline([m['round']]) if m.get('round') else None, m.get('soft', 1.2))
    return pic


def outside(far, P, get, all_):
    """the river as another painting has it, laid behind this window"""
    o = P['outside']; Q = all_[o['of']]; src = get(Q['from'])
    for m in Q.get('mend', []): src = mended(src, m, get)
    for L in Q['layers']: L.setdefault('_mask', np.ones((H, W), np.float32) if L.get('all') else shape_of(L))
    src = far_of(src, Q, np.max([L['_mask'] > .02 for L in Q['layers'] if L['name'] not in ('far', 'room', 'rail')] or [np.zeros((H, W), bool)], 0)); yb = o.get('deep')
    if yb: src[yb:] = src[yb - (130 - np.abs(np.mod(np.arange(yb, H) - yb, 260) - 130))]      # more water below: its lights go on downwards
    yt = o.get('high')
    if yt: src[:yt] = src[np.clip(2 * yt - np.arange(0, yt), 0, H - 1)]
    a, b = np.float32(o['from']), np.float32(o['to']); M = cv2.getAffineTransform(a, b); s = np.sqrt(abs(np.linalg.det(M[:, :2]))); src = cv2.GaussianBlur(src, (0, 0), max(.42 / s - .3, .01)) if s < .8 else src
    new = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) * np.array(o.get('light', [1, 1, 1]), np.float32); new = np.clip(new, 0, 255).astype(np.uint8); return new if not o.get('keep') else np.where(outline(o['keep'])[..., None] > .5, far, new)


def look(r, dx=0., dy=0., dz=0., w=1280):
    """the picture from beside its own spot, for checking without the game"""
    cam = r['head']['cam']; R = turn(cam[3], cam[4], cam[6]); o = np.array(cam[:3]) + R @ np.array([dx, dy, -dz]); f = H / 2 / np.tan(np.radians(cam[5]) / 2); out = np.zeros((H, W, 3), np.float32); room = r['room']
    for L in r['layers']:
        pts, ix = grid(cam, L, room); q = (pts - o) @ R; z = np.maximum(-q[:, 2], .05); at = np.stack([q[:, 0] / z * f + W / 2, H / 2 - q[:, 1] / z * f], 1); q0 = (pts - np.array(cam[:3])) @ R; z0 = np.maximum(-q0[:, 2], .05); uv = np.stack([q0[:, 0] / z0 * f + W / 2, H / 2 - q0[:, 1] / z0 * f], 1)
        mx, my = net(at, uv, ix, z, z0); h = next(a for a in r['head']['layers'] if a['name'] == L['name']); c = cv2.remap(r['sheets'][h['sheet']], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); m = cv2.remap(L['_mask'].astype(np.float32), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * (mx > -1e4); out = out * (1 - m[..., None]) + c * m[..., None]
    return cv2.resize(np.clip(out, 0, 255).astype(np.uint8), (w, w * 9 // 16), interpolation=cv2.INTER_AREA)


def net(at, uv, ix, z, z0):
    """for every pixel of the new view, where it was in the painting (small cells: straight across each is near enough)"""
    mx = np.full((H, W), -1e5, np.float32); my = mx.copy()
    for t in ix:
        a = at[t]; x0, y0 = np.floor(a.min(0)).astype(int); x1, y1 = np.ceil(a.max(0)).astype(int); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W - 1), min(y1, H - 1)
        if x1 < x0 or y1 < y0: continue
        d = (a[1, 0] - a[0, 0]) * (a[2, 1] - a[0, 1]) - (a[2, 0] - a[0, 0]) * (a[1, 1] - a[0, 1])
        if abs(d) < 1e-6: continue
        yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]; u = ((xx - a[0, 0]) * (a[2, 1] - a[0, 1]) - (a[2, 0] - a[0, 0]) * (yy - a[0, 1])) / d; v = ((a[1, 0] - a[0, 0]) * (yy - a[0, 1]) - (xx - a[0, 0]) * (a[1, 1] - a[0, 1])) / d; q = (u >= -.02) & (v >= -.02) & (u + v <= 1.02); b = uv[t]; mx[y0:y1 + 1, x0:x1 + 1][q] = (b[0, 0] + u * (b[1, 0] - b[0, 0]) + v * (b[2, 0] - b[0, 0]))[q]; my[y0:y1 + 1, x0:x1 + 1][q] = (b[0, 1] + u * (b[1, 1] - b[0, 1]) + v * (b[2, 1] - b[0, 1]))[q]
    return mx, my


def one(job):
    place, n, painted, out = job; cv2.setNumThreads(2); R = json.load(open('%s/rooms/%s.json' % (HERE, place)))['pictures']; picture(place, n, R[n], R, painted, out)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--place', required=True); ap.add_argument('--painted', required=True); ap.add_argument('--out', default=os.path.join(HERE, '../../assets/3d/splats')); ap.add_argument('--only'); a = ap.parse_args(); R = json.load(open('%s/rooms/%s.json' % (HERE, a.place)))['pictures']
    names = [n for n in R if not a.only or n in a.only.split(',')]; jobs = [(a.place, n, a.painted, a.out) for n in names]
    if len(jobs) == 1: one(jobs[0]); return
    import multiprocessing as mp
    with mp.get_context('spawn').Pool(min(len(jobs), 3, max(1, (os.cpu_count() or 2) // 2))) as pool:      # each holds a gigabyte or so
        for _ in pool.imap_unordered(one, jobs, 1): pass


if __name__ == '__main__': main()
