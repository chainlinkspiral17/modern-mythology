"""in_shots.py — only what a stage's own shots can see (draft 1, 2026-12-25).

An outdoor set runs on for hundreds of metres and a scene may look at it once.
All of the riverboat's lot, river and town is four and a half million triangles;
the one shot of the steps needs a tenth of that, and leaves the picture finer.

  paint_set.py … --shots resources/stages/vol5_ch0_booth6.json#boat     every shot there in the wing "boat"
"""
import json, os
import numpy as np, cv2
WIDE = 3.75; ROOM = 1.10; STEPS = (0, .5, 1); SWAY = .12      # as wide as the widest screen, a little more all round, along the whole move, and what the camera breathes


def cameras(where):
    """[(eye, 3 x 3 with right, up, back in its rows, tangent of half the height)] along every shot"""
    f, wing = (where.split('#') + [''])[:2]; out = []
    if not os.path.exists(f): f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', f)
    for beat in json.load(open(f))['beats'].values():
        for s in beat if isinstance(beat, list) else []:
            if s.get('wing', '') != wing or not isinstance(s.get('look'), list) or len(s['look']) != 3: continue
            a, b = np.array(s['from'], float), np.array(s.get('to', s['from']), float); l, m = np.array(s['look'], float), np.array(s.get('look_to', s['look']), float); v = s.get('fov', 40); v = v if isinstance(v, list) else [v, v]
            for t in STEPS:
                e = a + (b - a) * t; z = e - (l + (m - l) * t); z /= np.linalg.norm(z); x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); out.append((e, np.stack([x, np.cross(z, x), z]), np.tan(np.radians(max(v)) / 2) * ROOM))
    if not out: raise SystemExit('no shot in %s stands in "%s"' % (f, wing))
    return out


def in_frame(P, cams):
    """triangles that are not wholly past one side of every picture; big ones are never lost"""
    keep = np.zeros(len(P), bool)
    for e, R, t in cams:
        q = (P - e) @ R.T; d = -q[..., 2]; x, y = t * WIDE, t; r = SWAY
        keep |= ~((d < .05 - r).all(1) | (q[..., 0] > x * d + r * (1 + x)).all(1) | (-q[..., 0] > x * d + r * (1 + x)).all(1) | (q[..., 1] > y * d + r * (1 + y)).all(1) | (-q[..., 1] > y * d + r * (1 + y)).all(1))
    return keep


def not_hidden(P, cams, h=420):
    """of small triangles: those with nothing standing well before them. The picture's depths are drawn from back to front, then the farthest near each spot counts, so an edge never eats what looks past it"""
    keep = np.zeros(len(P), bool); w = int(h * WIDE)
    for e, R, t in cams:
        q = (P - e) @ R.T; d = -q[..., 2]; ok = (d > .05).all(1); i = np.where(ok)[0]; keep |= ~ok & (d > .05).any(1); f = h / 2 / t; D = d[i]; at = np.stack([q[i, :, 0] / D * f + w / 2, -q[i, :, 1] / D * f + h / 2], -1)
        inside = (at[..., 0].max(1) > 0) & (at[..., 0].min(1) < w) & (at[..., 1].max(1) > 0) & (at[..., 1].min(1) < h); i, D, at = i[inside], D[inside], at[inside]; o = np.argsort(-D.min(1)); Z = np.full((h, w), 1e9, 'f'); pts = np.round(np.clip(at, -20000, 20000) * 16).astype(np.int32); dd = D.max(1).astype(float); size = np.ptp(at, axis=1).max(1)
        for k in o:
            if size[k] > .7: cv2.fillConvexPoly(Z, pts[k], dd[k], cv2.LINE_8, 4)
        Z = cv2.dilate(Z, np.ones((9, 9), np.uint8)); mid = np.concatenate([at, at.mean(1, keepdims=True)], 1); dm = np.concatenate([D, D.mean(1, keepdims=True)], 1); x = np.clip(mid[..., 0], 0, w - 1).astype(int); y = np.clip(mid[..., 1], 0, h - 1).astype(int)
        keep[i[(dm < Z[y, x] * 1.03 + .15).any(1) | (size > 40)]] = True
    return keep
