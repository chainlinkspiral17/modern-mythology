#!/usr/bin/env python3
"""water_mirror.py — the river of a painted place as one picture by direction (draft 1, 2026-12-25).

A light that lies on water belongs to whoever looks at it: it always points at
the eye. Painted fast onto the river it would lean over as soon as the camera
moves, so this gathers the river from every painting by direction and distance,
and the game looks it up from where the camera is now (laid_paint.gdshader).
Water that mirrors something near (the box "near" of the mends file, the boat)
is left as it was laid.

  python3 water_mirror.py --place v5_riverfront --painted FOLDER --out FOLDER
writes mirror.png and mirror.json. mends/PLACE.json: "mirror": {"from": [x, z],
"level": -2.5, "reach": 95, "near": [x0, x1, z0, z1], "turn": [from, to], "not": {}}"""
import argparse, json, os, sys
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lay_paint as lp, set_mesh as sm
R0, R1, H0 = 1.3, 170., 3.6


def even(r, h):
    """a distance on the water as from a standing height: near, the same slant; far, the same place"""
    t = np.clip((r - 15) / 55, 0, 1); t = t * t * (3 - 2 * t); return r * (H0 / h * (1 - t) + t)


def hits(px, pz, dx, dz, b):
    """does the light from the far side cross this box on its way here? how nearly, 0 to 1"""
    sx = np.where(abs(dx) < 1e-5, 1e-5, dx); sz = np.where(abs(dz) < 1e-5, 1e-5, dz); a, c = (b[0] - px) / sx, (b[1] - px) / sx; e, f = (b[2] - pz) / sz, (b[3] - pz) / sz
    lo = np.maximum(np.minimum(a, c), np.minimum(e, f)); hi = np.minimum(np.maximum(a, c), np.maximum(e, f)); return (hi > np.maximum(lo, 0))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--place', required=True); ap.add_argument('--painted', required=True); ap.add_argument('--out', required=True); ap.add_argument('--wide', type=int, default=6144); ap.add_argument('--high', type=int, default=768); a = ap.parse_args()
    plan = json.load(open('%s/plans/%s.json' % (HERE, a.place))); mend = json.load(open('%s/mends/%s.json' % (HERE, a.place))); q = mend['mirror']; O, lev, R = np.array(q['from'], float), q['level'], q['reach']
    T, C, W, names, _ = sm.load(plan, '%s/../../assets/3d/locales/%s.glb' % (HERE, mend.get('model') or plan['preset']), mend.get('drop', [])); T = np.ascontiguousarray(T, np.float32); wet = np.zeros(len(names), bool); wet[lp.glob(names, mend['water'])] = True
    P, cams = lp.paintings(plan, a.painted, mend.get('paintings')); h, w = P.shape[1:3]; L = lp.lib(); F = lp.F; A, B = q['turn']; az = A + (np.arange(a.wide) + .5) / a.wide * (B - A); rn = R0 * (R1 / R0) ** ((np.arange(a.high) + .5) / a.high); AZ, RN = np.meshgrid(az, rn); qx, qz = O[0] - np.sin(AZ) * R, O[1] - np.cos(AZ) * R; lows = []; table = R0 / 4 * (R1 * 4 / R0 * 4) ** np.linspace(0, 1, 4000)
    for k in range(len(P)):
        c = cams[k]; hk = c[1] - lev; Z, I = np.empty((h, w), np.float32), np.empty((h, w), np.int32); L.see(F(T), len(T), F(np.ascontiguousarray(c, np.float32)), w, h, F(Z), F(I)); m = (I >= 0) & wet[W[np.maximum(I, 0)]]
        if m.mean() < .01: continue
        m &= ~lp.box_mask((h, w), q.get('not', {}).get(str(k), [])); m = cv2.erode(m.astype(np.uint8), np.ones((15, 15))); r = np.interp(RN, even(table, hk), table); dx, dz = qx - c[0], qz - c[2]; n = np.hypot(dx, dz); dx /= n; dz /= n; p = np.stack([c[0] + dx * r, np.full_like(r, lev), c[2] + dz * r], -1)
        v = p - c[:3]; e = v @ c[3:12].reshape(3, 3); z = -e[..., 2]; ok = z > .1; z = np.where(ok, z, 1); x, y = e[..., 0] / z / c[12], e[..., 1] / z / c[13]; ok &= (abs(x) < .995) & (abs(y) < .995) & ~hits(p[..., 0], p[..., 2], dx, dz, q['near']); u, t = (x + 1) * w / 2 - .5, (1 - y) * h / 2 - .5
        soft = np.clip(lp.blur(m.astype(np.float32), 3) * 2 - 1, 0, 1); wt = np.where(ok, lp.smooth_tap(np.dstack([soft] * 3), u, t)[..., 0] * np.clip((1 - abs(x)) * 7, 0, 1) * np.clip((1 - abs(y)) * 7, 0, 1), 0) * float(q.get('trust', {}).get(str(k), 1))
        if wt.max() <= 0: continue
        pic = np.where(wt[..., None] > 0, lp.smooth_tap(P[k].astype(np.float32), u, t), 0).astype(np.float32); lw = lp.blur(wt.astype(np.float32), 30)[..., None]; lows.append((wt.astype(np.float32), pic, lp.blur(pic * wt[..., None].astype(np.float32), 30) / np.maximum(lw, 1e-4))); print(k + 1, '%.0f%%' % (100 * (wt > .1).mean()))
    top = np.max([l[0] for l in lows], 0); out = np.zeros((a.high, a.wide, 3), np.float32); tot = np.zeros((a.high, a.wide, 1), np.float32); low, sw = out.copy(), tot.copy()
    for wt, pic, lc in lows: g = wt[..., None] ** 2; low += lc * g; sw += g
    low /= np.maximum(sw, 1e-6)
    for wt, pic, lc in lows: g = (np.clip(1 - (top - wt) / .2, 0, 1) * wt)[..., None]; out += g * (low + pic - lc); tot += g
    known = tot[..., 0] > .05; out /= np.maximum(tot, 1e-6); cv2.imwrite(a.out + '/mirror_known.png', np.where(known[..., None], out, 0).clip(0, 255).astype(np.uint8)[..., ::-1])
    m = known.astype(np.float32); s = out * m[..., None]; done = known.copy(); base = out.copy()                # not painted anywhere: first what lies above and below it in the same direction, for a light on water is long
    for kx, ky in ((3, 61), (9, 181), (31, 401), (121, 601), (601, 767)): sh = lambda i: cv2.blur(cv2.blur(i, (kx, ky)), (kx, ky)); e = sh(m); g = ~done & (e > .012); base[g] = (sh(s) / np.maximum(e, 1e-5)[..., None])[g]; done |= g
    fine = np.where(known[..., None], out / np.maximum(lp.blur(s, 14) / np.maximum(lp.blur(m, 14)[..., None], 1e-3), 3), 1); det = np.ones_like(out); todo = ~known                  # and the ripples from farther along the same ring
    for d in list(range(190, 3000, 170)):
        for sgn in (1, -1): g = todo & np.roll(known, sgn * d, 1); det[g] = np.roll(fine, sgn * d, 1)[g]; todo &= ~g
    edge = lp.blur((~known).astype(np.float32), 5)[..., None]; out = np.where(known[..., None], out * (1 - edge) + base * edge, base * np.clip(det, .3, 2.4)); os.makedirs(a.out, exist_ok=True)
    cv2.imwrite(a.out + '/mirror.png', np.clip(out, 0, 255).astype(np.uint8)[..., ::-1]); json.dump({'from': q['from'], 'level': lev, 'reach': R, 'near': q['near'], 'turn': q['turn'], 'rings': [R0, R1, H0]}, open(a.out + '/mirror.json', 'w')); print('known %.0f%%' % (100 * known.mean()))


if __name__ == '__main__': main()
