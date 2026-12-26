#!/usr/bin/env python3
"""lay_depth.py — a painted room as one sheet with its distances (draft 1, 2026-12-26).

Where a painting follows the 3D place it was painted over line for line (D'Ambrosio's dining room does), nobody has to cut
it into layers: the place itself knows how far every spot of it is. The painting stays whole and untouched; people stand
in it behind whatever is nearer than they are, and the lens can be out of focus by the true distances. The camera may leave
its spot, some forty centimetres any way and a metre forward: every pixel is looked up along its own ray (draft 2,
2026-12-26, painted_room_relief.gdshader). For that there is a second sheet with what the near things hide: the wall goes
on behind a chair, its paint filled in from beside it.

  python3 godot/tools/splat/lay_depth.py --place v5_dambrosios_formal --painted DIR --deep DIR [--only t14] [--out …]

DIR of --painted: the painter's own vNNN.back.png (or back/vNNN.png); --deep: dNNN.png, what PlaceCapture.gd wrote of the
same angles (the painting page keeps them next to the pictures). rooms/PLACE.json: which angle, what the painter added to
the place and where that stands, the far shore's line. Writes PLACE.PICTURE.room.bin like lay_room.py.
"""
import argparse, json, os, sys
import numpy as np
import cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lay_room import W, H, X, Y, rays, far_along, outline, ball, png, turn, fill
from pack_place import write
from pics import webp, read


def metres(path, reach=50.):
    """the distances PlaceCapture wrote: three digits of 96 steps"""
    d = cv2.imread(path)[..., ::-1].astype(np.float32); g = np.clip(np.round((d - 64) / 2), 0, 95); return (g @ np.array([9216, 96, 1], np.float32)) * reach / 884735


def behind(pic, z, reach=170, step=.010):
    """what near things hide: the distances with their edges a hair wider (so that a chair takes its own outline along), and the
    paint and the distances behind them, as far in from every edge as a moving lens can look"""
    n = 1 / np.maximum(z, .3); n = cv2.dilate(n.astype(np.float32), ball(2)); h2, w2 = H // 2, W // 2; m = n[::2, ::2]
    near = np.zeros((h2, w2), bool); far = near.copy()
    for ax in (0, 1):                                        # both sides of every jump
        a, b = (m[1:], m[:-1]) if ax == 0 else (m[:, 1:], m[:, :-1]); j = a - b; up, dn = j > step, j < -step
        if ax == 0: near[1:] |= up; far[:-1] |= up; near[:-1] |= dn; far[1:] |= dn
        else: near[:, 1:] |= up; far[:, :-1] |= up; near[:, :-1] |= dn; far[:, 1:] |= dn
    hole = near & ~far; cross = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8); wall = far & ~near
    for _ in range(reach // 2): hole = (cv2.dilate(hole.astype(np.uint8), cross) > 0) & ~wall
    lo = cv2.erode(m, np.ones((3, 3), np.uint8)); known = ~hole & ~cv2.dilate(near.astype(np.uint8), cross).astype(bool); b = np.where(known, m, 0).astype(np.float32); k = known.astype(np.float32); acc = np.zeros_like(b); have = np.zeros_like(k)
    top = cv2.distanceTransform((~wall).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL) if False else None
    for s in (5, 11, 23, 47, 95, 191, 383, 767):             # from the nearest that is known, the far side of the edge before the near one
        e = cv2.blur(k, (s, s)); v = cv2.blur(b, (s, s)) / np.maximum(e, 1e-5); g = np.clip(e * 6, 0, 1) * (1 - have); acc += v * g; have += g
    back = np.where(hole, np.minimum(acc / np.maximum(have, 1e-4), m - .004), m)
    # near things beside the hole must not colour it: whatever stands nearer than the ground found there
    big = cv2.resize(hole.astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST) > 0; B = cv2.resize(cv2.GaussianBlur(back, (0, 0), 1.2) * hole + back * ~hole, (W, H), interpolation=cv2.INTER_NEAREST); B = np.where(big, np.minimum(B, n), n)
    paint = fill(pic, cv2.dilate(big.astype(np.uint8), ball(3)) > 0, never=cv2.dilate(big.astype(np.uint8), ball(5)) > 0)
    return n, B, paint, big


def coded(n): q = np.clip(np.round(.3 * n * 65535), 0, 65535).astype(np.int32); return png(np.dstack([q >> 8, q & 255, 0 * q]).astype(np.uint8))


def nearby(n, tile=16):
    """the nearest thing about every tile of 16 pixels, itself and two tiles round: where a ray is nearer than that, there is only air"""
    return cv2.dilate(n.reshape(H // tile, tile, W // tile, tile).max((1, 3)).astype(np.float32), np.ones((5, 5), np.uint8)) * 1.0005 + 1e-4


def picture(place, name, P, painted, deep, out, hidden=None):
    k = P['from']; f = next(p for p in ('%s/v%03d.back.png' % (painted, k), '%s/back/v%03d.png' % (painted, k), '%s/v%03d.png' % (painted, k)) if os.path.exists(p)); pic = np.ascontiguousarray(read(f))[..., :3]; assert pic.shape == (H, W, 3), pic.shape
    cam = P['cam']; z = metres('%s/d%03d.png' % (deep, P.get('deep', k)), P.get('reach', 50.)); z = cv2.resize(z, (W, H), interpolation=cv2.INTER_NEAREST) if z.shape != (H, W) else z; z[z < .05] = P.get('reach', 50.)
    room = dict(xW=-1e3, xE=1e3, yF=P.get('floor', 0.), yC=1e3, zN=-1e3, zS=1e3)
    for a in P.get('add', []):                               # what the painter put there and the place doesn't have
        m = cv2.dilate((outline(a['line']) > .4).astype(np.uint8), ball(a.get('grow', 1))) > 0; t = far_along(cam, a['at'], room, rays(cam, X, Y)); z = np.where(m & (t > .05), np.minimum(z, t) if not a.get('over') else t, z)
    for a in P.get('gone', []): m = outline(a['line']) > .4; t = far_along(cam, a['at'], room, rays(cam, X, Y)); z = np.where(m, t, z)
    if hidden:                                               # what see_behind.py found there, in the place and in the other paintings of it
        q = np.load('%s/s%d.npz' % (hidden, k)); raw = np.clip(q['front'], 1 / 60, 3.3).astype(np.float32); n = cv2.dilate(raw, ball(2)); hole = q['hole']; B = np.where(n > raw * 1.02 + .004, raw, np.where(hole, np.minimum(np.maximum(q['back'], 1 / 60), n - .002), n));      # a near thing reaches two pixels over what is beside it: that goes on right behind it
        paint = read('%s/s%d.png' % (hidden, k))[..., :3]
        if os.path.exists('%s/f%d.png' % (hidden, k)): pic = np.ascontiguousarray(read('%s/f%d.png' % (hidden, k)))[..., :3]      # the painting without the glow round its glasses
    else: n, B, paint, hole = behind(pic, z)
    head = {'cam': [float(a) for a in cam], 'layers': [], 'move': None, 'size': [W, H], 'close': 1., 'rain': P.get('rain', 0.), 'deep': 1, 'relief': 1, 'nearest': round(float(n.max()), 4)}; parts = []; masks = []
    c = np.array([[-W, -H], [2 * W, -H], [2 * W, 2 * H], [-W, 2 * H]], float); far = np.array(cam[:3]) + rays(cam, c[:, 0], c[:, 1]) * P.get('sheet', 6.); ix = np.array([[0, 1, 2], [0, 2, 3]], np.int32)
    head['layers'].append({'name': 'far', 'sheet': 0, 'mask': -1, 'knots': 4, 'faces': 2}); parts += [('at_far', far.astype(np.float32).tobytes(), True), ('ix_far', ix.tobytes(), True)]
    if P.get('water'):
        glass = cv2.morphologyEx((z > P.get('beyond', 14.)).astype(np.uint8), cv2.MORPH_OPEN, ball(2)); glass = (cv2.dilate(glass, ball(9)) & (z > 3.2 if P.get('through') is None else z > P['through'])).astype(np.uint8); w = cv2.GaussianBlur(glass.astype(np.float32), (0, 0), 1.) * np.clip((Y - P['water'][0]) / 6, 0, 1)
        head['river'] = [0, P['water'][0] / H]; masks += [np.clip(w * 255, 0, 255).astype(np.uint8), np.clip(cv2.GaussianBlur(cv2.erode(glass, ball(1)).astype(np.float32), (0, 0), .8) * 255, 0, 255).astype(np.uint8), np.zeros((H, W), np.uint8)]
        if P.get('rain'): head['glass'] = 1; pts = np.array(cam[:3]) + rays(cam, c[:, 0], c[:, 1]) * P.get('pane', 2.6); parts += [('at_glass', pts.astype(np.float32).tobytes(), True), ('ix_glass', ix.tobytes(), True)]
    for i in range(0, len(masks), 3): parts.append(('mask%d' % (i // 3), png(np.dstack(masks[i:i + 3])), False))
    parts += [('sheet0', webp(pic, 95), False), ('sheet1', webp(paint, 92), False), ('deep0', coded(n), False), ('deep1', coded(B), False), ('nearby', coded(nearby(n)), False)]; head['sheets'] = 2
    if hidden and 'third' in q: parts += [('sheet2', webp(np.ascontiguousarray(read('%s/u%d.png' % (hidden, k))[..., :3]), 88), False), ('deep2', coded(np.minimum(cv2.resize(q['third'], (W // 2, H // 2), interpolation=cv2.INTER_NEAREST), cv2.resize(B, (W // 2, H // 2), interpolation=cv2.INTER_NEAREST) - .001)), False)]; head['sheets'] = 3
    head['masks'] = len(masks) // 3
    os.makedirs(out, exist_ok=True); write('%s/%s.%s.room.bin' % (out, place, name), head, parts); return z


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--place', required=True); ap.add_argument('--painted', required=True); ap.add_argument('--deep', required=True); ap.add_argument('--out', default=os.path.join(HERE, '../../assets/3d/splats')); ap.add_argument('--only'); ap.add_argument('--behind'); a = ap.parse_args()
    for n, P in json.load(open('%s/rooms/%s.json' % (HERE, a.place)))['pictures'].items():
        if not a.only or n in a.only.split(','): picture(a.place, n, P, a.painted, a.deep, a.out, a.behind)


if __name__ == '__main__': main()
