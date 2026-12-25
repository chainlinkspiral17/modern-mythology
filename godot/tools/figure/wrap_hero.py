#!/usr/bin/env python3
"""wrap_hero.py — a hero you already have, with a face that can speak.

DRAFT 1 (2026-12-23): Frasier. Meshy's heroes are one frozen shell: the eyes
are paint, the lips are fused, the glasses are part of the skull. This keeps
the hero (body, jacket, locs, paint) and changes only the face:
  1. MakeHuman's CC0 head is bent onto the hero by landmarks (spec: a pair of
     points per feature), then every vertex slides along its normal until it
     lies on the hero's own surface;
  2. the hero's paint is carried over to it, texel by texel; whatever hid
     behind the glasses is filled in and drawn again;
  3. so the face has lids, eyeballs, lips that part, teeth and a tongue, and
     the morphs: six moods and nine mouth shapes for speech;
  4. the old face and glasses come off the shell; new glasses go on.
Writes a GLB Portrait3D loads like the original. Draft 2 targets: sit the
glasses' arms on the ears, freckle-level paint under the lenses, a jaw bone.

  python3 godot/tools/figure/wrap_hero.py --data makehuman/makehuman/data \
      --spec godot/tools/figure/frasier.json --out frasier_temple_live.glb
"""
import argparse, io, json, os, sys
import numpy as np, cv2, trimesh
from scipy import sparse
from scipy.interpolate import RBFInterpolator
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_figure as mf
from make_figure import normals, smooth, noise, to_tris, subdivide, position_map, diffuse_fill, occlusion, ribbons, Glb, RNG

VISEMES = {                                # MakeHuman face units, mixed by hand
    'v_aa': {'mouth-open': .80},
    'v_eh': {'mouth-open': .42, 'mouth-corner-puller': .15, 'mouth-retraction': .25},
    'v_ee': {'mouth-open': .16, 'mouth-corner-puller': .40, 'mouth-retraction': .55, 'mouth-parling': .35},
    'v_oh': {'mouth-open': .52, 'mouth-pursing': .65, 'mouth-protusion': .12},
    'v_oo': {'mouth-open': .10, 'mouth-pursing': 1.0, 'mouth-protusion': .10},
    'v_mm': {'mouth-compression': .75},
    'v_ff': {'mouth-open': .06, 'mouth-compression': .25, 'mouth-elevation': .45},
    'v_ll': {'mouth-open': .30, 'mouth-parling': .20},
    'v_ss': {'mouth-open': .07, 'mouth-retraction': .35, 'mouth-parling': .60},
}
UNITS = {                                  # what the rest of a face does while it talks and listens (Portrait3D's FacePlay)
    'brow_l': {'eyebrows-left-up': .75, 'eyebrows-left-extern-up': .2}, 'brow_r': {'eyebrows-right-up': .75, 'eyebrows-right-extern-up': .2},
    'brow_in': {'eyebrows-left-inner-up': .9, 'eyebrows-right-inner-up': .9}, 'brow_down': {'eyebrows-left-down': .9, 'eyebrows-right-down': .9},
    'squint': {'eye-left-slit': .9, 'eye-right-slit': .9}, 'wide': {'eye-left-opened-up': .8, 'eye-right-opened-up': .8},
    'smirk': {'mouth-corner-puller': .75},
}


def lap(tri, n):
    e = np.unique(np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), 1), axis=0)
    A = sparse.coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr()
    return sparse.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--data', required=True); ap.add_argument('--spec', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    spec = json.load(open(a.spec)); here = os.path.dirname(os.path.abspath(a.spec))

    # ── the hero ─────────────────────────────────────────────────
    sc = trimesh.load(os.path.join(here, spec['hero']), process=False); hm = list(sc.geometry.values())[0]
    HV, HF, HUV, HN = np.array(hm.vertices), np.array(hm.faces), np.array(hm.visual.uv), np.array(hm.vertex_normals)
    mat = hm.visual.material
    HT, HB = np.asarray(mat.baseColorTexture.convert('RGB')), np.asarray(mat.normalTexture.convert('RGB'))
    ctr = HV[HF].mean(1)
    gl = spec.get('glasses'); cx = spec['mid']; mouth_only = spec.get('mouth_only', False)          # a face half hidden (the Stranger's), wrapped from the nose down
    ys, zs = spec['seam'][1] - .6512, spec['seam'][2] - .1213          # heights and depths below were measured on Frasier; the lips carry them over
    units_dir = 'expression/units/%s/' % max(spec['heritage'], key=spec['heritage'].get)

    arm_y = lambda z: None if gl is None else gl['arm'][0] + gl['arm'][1] * (.12 - z)

    def behind_glasses(P, grow=0.0):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]
        m = np.zeros(x.shape, bool)
        if mouth_only: return m                   # only the mouth is new: the eyes stay the hero's own
        if gl is None:                     # no glasses: only the painted eyes go
            for ex, ey, _z in spec['eyes_at']:
                m |= (((x - ex) / (spec['redo'][0] + grow)) ** 2 + ((y - ey) / (spec['redo'][1] + grow)) ** 2 < 1) & (z > spec['patch']['z'] - .01)
            return m
        for ex, ey in gl['lenses']:
            m |= (np.hypot(x - ex, y - ey) < gl['r'] + grow) & (z > .05)
        m |= (np.abs(x - cx) < .012 + grow) & (np.abs(y - gl['bridge']) < .008 + grow) & (z > .08)
        m |= (np.abs(x - cx) > .050 - grow) & (np.abs(x - cx) < .078) & (np.abs(y - arm_y(z)) < .0105 + grow) & (z > gl['arm_from']) & (z < .115)
        return m
    clear = ~behind_glasses(ctr)
    def hair(P, grow=0.0):                 # hair that lies over the face (spec 'hair': [[y, x], …], low to high, on one side)
        if 'hair' not in spec: return np.zeros(P.shape[:-1], bool)
        h_ = np.array(spec['hair']); s_ = np.sign(h_[:, 1].mean() - cx); e_ = np.interp(P[..., 1], h_[:, 0], h_[:, 1])
        return ((P[..., 0] - e_) * s_ > -grow) & (P[..., 1] > h_[0, 0]) & (P[..., 1] < h_[-1, 0] + .02)
    shell = trimesh.Trimesh(HV, HF[clear], process=False)

    TX = HT.astype(np.float32) / 255
    def paint_at(L, it):
        fc = shell.faces[it]; uv = (HUV[fc] * trimesh.triangles.points_to_barycentric(HV[fc], L)[..., None]).sum(1); s = TX.shape[0]
        mx, my = uv[:, 0] * s - .5, (1 - uv[:, 1]) * s - .5
        x0, y0 = np.clip(np.floor(mx).astype(int), 0, s - 2), np.clip(np.floor(my).astype(int), 0, s - 2); fx, fy = np.clip(mx - x0, 0, 1)[:, None], np.clip(my - y0, 0, 1)[:, None]
        return (TX[y0, x0] * (1 - fx) + TX[y0, x0 + 1] * fx) * (1 - fy) + (TX[y0 + 1, x0] * (1 - fx) + TX[y0 + 1, x0 + 1] * fx) * fy

    # ── MakeHuman's head, bent to the landmarks ──────────────────
    b = mf.Base(a.data); V = mf.shape(b, spec)
    names, par, J, W = mf.skeleton(b, V)
    LM = np.array([l['mh'] for l in spec['landmarks']]); LH = np.array([l['hero'] for l in spec['landmarks']])
    bend_ = RBFInterpolator(LM, LH, kernel='thin_plate_spline', smoothing=1e-4)
    def warp(X):                           # landmarks, then each eye turned level (spec 'level', degrees)
        Y_ = bend_(X)
        for ex, ey, _z in spec['eyes_at']:
            d = Y_[:, :2] - [ex, ey]; sg = np.sign(ex - spec['mid']); w_ = smooth(.026, .013, np.hypot(d[:, 0], d[:, 1])) * (Y_[:, 2] > spec['patch']['z'])
            th = -sg * np.radians(spec.get('level', 0)) * w_; c_, s_ = np.cos(th), np.sin(th)
            Y_[:, 0], Y_[:, 1] = ex + d[:, 0] * c_ - d[:, 1] * s_, ey + d[:, 0] * s_ + d[:, 1] * c_
        return Y_
    quads = np.array([q for q in b.F['body'] if len(q) == 4])
    hq = quads[(V[quads[..., 0]][..., 1].min(1) > next(l['mh'][1] for l in spec['landmarks'] if l['name'] == 'chin') - .6)]
    q2, S, U = subdivide(hq, len(V), len(b.T))
    B0, T, tri = S @ V, U @ b.T, to_tris(q2); tv = tri[..., 0]
    B = warp(B0); scale = np.cbrt(np.abs(np.linalg.det(np.linalg.lstsq(np.c_[LM, np.ones(len(LM))], LH, rcond=None)[0][:3])))
    print('scale %.4f, landmark error %.2f mm' % (scale, 1000 * np.linalg.norm(warp(LM) - LH, axis=1).max()))
    N = normals(B, tv)
    used = np.zeros(len(B), bool); used[np.unique(tv)] = True

    # what faces outward (not the mouth's inside, the nostrils, the lids' backs)
    N0 = normals(B0, tv); live = np.where(used)[0]
    own = trimesh.Trimesh(B0, tv, process=False)
    hit = own.ray.intersects_location(B0[live] + N0[live] * .012, N0[live], multiple_hits=False)
    inside = np.zeros(len(B), bool); d = np.linalg.norm(hit[0] - B0[live][hit[1]], axis=1); inside[live[hit[1][d < 1.2]]] = True

    # the mouth's lining and the nostrils have islands of their own in the unwrap
    from scipy.sparse.csgraph import connected_components
    tu = tri[..., 1]; comp = connected_components(sparse.coo_matrix((np.ones(len(tu) * 2), (np.r_[tu[:, 0], tu[:, 1]], np.r_[tu[:, 1], tu[:, 2]])), shape=(len(T), len(T))))[1]
    main_ = np.bincount(comp[tu[:, 0]]).argmax(); lining = np.zeros(len(B), bool); fcomp = comp[tu[:, 0]]
    cavity = [k for k in np.unique(fcomp) if k != main_ and inside[tv[fcomp == k]].mean() > .5]; print('lining islands', len(cavity), [(round(float(np.ptp(B[tv[fcomp == k]][..., 0])), 3), round(float(B[tv[fcomp == k]][..., 1].mean() - ys), 3), int((fcomp == k).sum())) for k in cavity], 'others', [(int((fcomp == k).sum()), round(float(inside[tv[fcomp == k]].mean()), 2), round(float(B[tv[fcomp == k]][..., 1].mean() - ys), 3)) for k in np.unique(fcomp) if k not in cavity and k != main_])
    lining[np.unique(tv[np.isin(fcomp, cavity)])] = True; lining &= (np.abs(B[:, 0] - cx) < .045) & (B[:, 1] < .71 + ys) & (B[:, 1] > .60 + ys)
    inside |= lining
    region = used & (B[:, 1] > spec['patch']['y'][0] - .02) & (B[:, 1] < spec['patch']['y'][1] + .02) & (B[:, 2] > spec['patch']['z'] - .02)
    ask = np.where(region & ~inside & ~behind_glasses(B, .004) & ~hair(B, .004))[0]
    # slide each vertex along its normal to the shell
    reach = .016
    off = np.full(len(B), np.nan)
    for sgn in (1, -1):
        L, ir, it = shell.ray.intersects_location(B[ask] - sgn * N[ask] * reach, sgn * N[ask], multiple_hits=True)
        t = np.linalg.norm(L - (B[ask] - sgn * N[ask] * reach)[ir], axis=1) - reach
        fn = shell.face_normals[it]; ok = (np.abs(t) < reach) & ((fn * N[ask][ir]).sum(1) > .3)
        for i, tt in zip(ir[ok], (sgn * t)[ok]):
            k = ask[i]
            if np.isnan(off[k]) or abs(tt) < abs(off[k]): off[k] = tt
    for l_ in spec['landmarks']:           # a nose's wing folds: the smooth bend keeps its crease clean, the scan does not
        if l_['name'].startswith('ala'): off[np.linalg.norm(B - l_['hero'], axis=1) < .0085] = np.nan
    known = ~np.isnan(off)
    # hold the displacement where it is known, let it relax everywhere else
    A = lap(tv, len(B)); I = sparse.identity(len(B)); Ls = (I - A)
    w = known * 1.0
    M = (sparse.diags(w * .05 + (~used) * 1.0 + used * 1e-5) + Ls.T @ Ls).tocsc()
    disp = splu(M).solve(np.nan_to_num(off) * w * .05)
    print('%d of %d face points on the shell, mean slide %.1f mm, residual %.2f mm' % (known.sum(), len(ask), 1000 * np.abs(off[known]).mean(), 1000 * np.abs(disp - off)[known].mean()))
    P = B + N * disp[:, None]
    P = mf.relax(P, tv, 2, .35)
    N = normals(P, tv)

    # the patch: the face up to the hairline, the ears and under the jaw
    px = spec['patch']
    lim = np.minimum.reduce([P[:, 1] - px['y'][0], px['y'][1] - P[:, 1], (P[:, 2] - px['z']),
                             np.where(P[:, 1] < px['jaw'][0], P[:, 2] - px['jaw'][1], 1)] +
                            [np.where(P[:, 1] > y_, w_ - np.abs(P[:, 0] - cx), 1) for y_, w_ in px.get('narrow', [])])          # above this height no wider than that
    cav = np.isin(fcomp, cavity) & (np.abs(P[tv][..., 0] - cx).max(1) < .05)
    keep = cav | ((lim[tv].min(1) > 0) & ((fcomp == main_) | (P[tv][..., 1].min(1) > .66 + ys)))
    lim[np.unique(tv[cav])] = np.maximum(lim[np.unique(tv[cav])], .02)      # the lining is never an edge
    face = tri[keep]; fv = np.unique(face[..., 0])

    if 'cheeks' in spec:                   # the mouth's lining comes in from the cheeks, or it shows through them when the lips purse
        lv = np.unique(tv[cav]); edge = np.intersect1d(lv, np.unique(tv[keep & ~cav])); k_ = smooth(0, .007, cKDTree(P[edge]).query(P[lv])[0]); x_ = P[lv, 0] - cx; m_ = .012
        P[lv, 0] = cx + x_ + k_ * np.sign(x_) * np.maximum(np.abs(x_) - m_, 0) * (spec['cheeks'] - 1); print('lining %.0f mm wide, was %.0f' % (1000 * np.ptp(P[lv, 0]), 1000 * np.ptp(x_)))

    # morphs, carried through the bend: each unit's ends are warped, the difference kept
    def carry(units):
        D = sum(k * S @ b.target(units_dir + u) for u, k in units.items())
        mv = np.linalg.norm(D, axis=1) > 1e-5
        out = np.zeros_like(B); out[mv] = warp(B0[mv] + D[mv]) - B[mv]
        return out * smooth(0, .012, lim)[:, None]
    shapes = {**mf.MOODS, **VISEMES, **UNITS}
    morph = {k: carry(u) for k, u in shapes.items()}
    morph['blink'][:, 0] = 0               # a lid comes straight down
    morph['smirk'] *= smooth(-.004, .016, (B[:, 0] - cx) * spec.get('smirk', 1))[:, None]          # one corner of the mouth
    P += morph['blink'] * spec.get('lids', 0); morph['blink'] *= spec.get('blink', 1) - spec.get('lids', 0)          # how heavy they hang at rest
    for k in VISEMES: morph[k] *= (1 - .85 * smooth(.669 + ys, .681 + ys, B[:, 1]))[:, None]          # speech stops at the nose

    # each eyeball sits where the lids' own edge says, and no lid passes through it
    def lid_edge(e, lower):
        sg = np.sign(e[0] - cx); v_ = fv[np.hypot((P[fv][:, 0] - e[0]) / 1.5, P[fv][:, 1] - e[1]) < .0115]; dy = morph['blink'][:, 1]; out = []; uu = (P[v_][:, 0] - e[0]) * sg
        bins = np.linspace(-.0135, .0140, 23)
        for lo_, hi_ in zip(bins[:-1], bins[1:]):          # the edge is what a blink moves most
            cand = v_[(uu >= lo_) & (uu < hi_)]
            if len(cand) == 0: continue
            k_ = cand[np.argmax(dy[cand] if lower else -dy[cand])]
            if (dy[k_] > .0003) if lower else (dy[k_] < -.0008): out.append(k_)
        if len(out) > 6:
            i_ = np.arange(len(out)); yy_ = P[out][:, 1]; wt = np.ones(len(out))
            for _ in range(6): fit = np.polyfit(i_, yy_, 3 if len(out) > 9 else 2, w=wt); wt = 1 / (1 + ((yy_ - np.polyval(fit, i_)) / .0005) ** 2)
            yc = yy_ + (0 if lower else 1) * morph['blink'][out, 1]; w2 = np.ones(len(out))          # and shut, the lid's edge is one line too
            for _ in range(6): f2 = np.polyfit(i_, yc, 2, w=w2); w2 = 1 / (1 + ((yc - np.polyval(f2, i_)) / .0006) ** 2)
            out = [k_ for k_, o_, c_ in zip(out, np.abs(yy_ - np.polyval(fit, i_)), np.abs(yc - np.polyval(f2, i_))) if o_ < .0011 and c_ < .0016]
        return np.array(out)
    ball = []
    for e in [] if mouth_only else np.array(spec['eyes_at'], float):
        r_ = spec.get('eye_r', .0128); ed = np.concatenate([lid_edge(e, False), lid_edge(e, True)]).astype(int); d2 = ((P[ed][:, :2] - e[:2]) ** 2).sum(1); ok = d2 < (.85 * r_) ** 2
        c0 = np.array([e[0], e[1], np.median(P[ed][ok][:, 2] - np.sqrt(r_ ** 2 - d2[ok])) - spec.get('eye_in', .0004)]); ball.append((c0, r_))
        for D_ in [None] + list(morph):
            X = P if D_ is None else P + morph[D_]; v_ = fv[np.linalg.norm(P[fv] - c0, axis=1) < 2 * r_]
            d = X[v_] - c0; n_ = np.linalg.norm(d, axis=1); hit_ = (n_ < r_ + .0005) & (d[:, 2] > .15 * r_); push = d[hit_] * ((r_ + .0005) / n_[hit_] - 1)[:, None]
            if D_ is None: P[v_[hit_]] += push
            else: morph[D_][v_[hit_]] += push
        print('eye at z %.4f, %d lid points moved off it' % (c0[2], hit_.sum()))
    N = normals(P, tv)

    # ── the paint ────────────────────────────────────────────────
    size = spec.get('texture', 2048)
    uvb = T[np.unique(face[..., 1])]; lo, hi = uvb.min(0) - .004, uvb.max(0) + .004
    # the face gets nearly the whole sheet; the mouth's lining a strip at its side
    fm = comp[face[..., 1]].reshape(len(face), 3)[:, 0] == main_; mt = np.unique(face[fm][..., 1]); lo, hi = T[mt].min(0) - .001, T[mt].max(0) + .001
    Tn = (T - lo) / (hi - lo) * [.90, 1]
    if (~fm).any():
        lt = np.unique(face[~fm][..., 1]); l0, l1 = T[lt].min(0), T[lt].max(0); Tn[lt] = [.915, .02] + (T[lt] - l0) / (l1 - l0) * [.08, .3]
    lipm = np.maximum(np.linalg.norm(b.target('mouth/mouth-upperlip-volume-incr'), axis=1), np.linalg.norm(b.target('mouth/mouth-lowerlip-volume-incr'), axis=1)); lipm = S @ (lipm / lipm.max())
    pm, hitm = position_map(face, P, Tn, [N[:, 0], N[:, 1], N[:, 2], lipm, inside * 1.0], size)
    Q, QN, lip, ins = pm[..., :3], pm[..., 3:6], pm[..., 6], pm[..., 7]; lin = np.broadcast_to(((np.arange(size) + .5) / size > .907)[None], (size, size))
    want = hitm & ~lin & ~behind_glasses(Q, .0015) & (ins < .5) & ~hair(Q, .004)
    by = spec['brow_at']; want &= mouth_only or ~((np.abs(Q[..., 1] - by) < spec.get('brow_clear', .0075)) & (np.abs(np.abs(Q[..., 0] - cx) - .036) < .026))
    for sx_, sy_, sr_ in spec.get('spots', []): want &= np.hypot(Q[..., 0] - sx_, Q[..., 1] - sy_) > sr_          # paint that no longer sits where it was drawn
    iy, ix = np.where(want)
    o, n_ = Q[iy, ix].astype(float), QN[iy, ix].astype(float); n_ /= np.linalg.norm(n_, axis=1, keepdims=True)
    L, ir, it = shell.ray.intersects_location(o + n_ * .006, -n_, multiple_hits=False)
    near = np.linalg.norm(L - o[ir], axis=1) < .008
    ir, it, L = ir[near], it[near], L[near]
    col = paint_at(L, it)
    c = np.zeros((size, size, 3), np.float32); got = np.zeros((size, size), bool)
    c[iy[ir], ix[ir]] = col; got[iy[ir], ix[ir]] = True
    # drop the rim of every hole: it carries the frame's colour
    core = cv2.erode(got.astype(np.uint8), mf_disk(7)) > 0
    c = diffuse_fill(c, ~core); c = cv2.bilateralFilter(c.astype(np.float32), 11, .07, 4)
    print('paint: %.0f%% of the face from the hero, the rest filled' % (100 * core[hitm].mean()))
    eyeL, eyeR = np.array(spec['eyes_at'])
    hole = cv2.GaussianBlur((~core).astype(np.float32), (0, 0), 6)
    # give the filled skin the grain the rest has
    g = RNG.normal(size=(size, size)).astype(np.float32); g = cv2.GaussianBlur(g, (0, 0), 1.2); g /= g.std()
    q = (Q - Q[hitm].mean(0)) * 100
    c *= 1 + (hole * (.022 * g + .10 * (noise(q, 2.2) - .5) + .07 * (noise(q, 6.0) - .5)))[..., None]
    x, y = Q[..., 0], Q[..., 1]
    for e in () if mouth_only else (eyeL, eyeR):
        s = np.sign(e[0] - cx); u, v = (x - e[0]) * s * 100, (y - e[1]) * 100          # centimetres, u outward
        r = np.sqrt((u / 1.75) ** 2 + ((v - .05) / .95) ** 2)
        c *= 1 - (.20 * spec.get('socket', 1) * np.exp(-((r - 1.0) / .42) ** 2) * hitm)[..., None] * np.array([.75, 1, 1.05])          # the socket
        if 'liner' in spec:                # the dark John wears around his eyes
            k_ = (spec['liner'][3] * np.exp(-(np.maximum(np.abs(r - .80) - .16, 0) / .26) ** 2) * hitm)[..., None]; c = c * (1 - k_) + np.array(spec['liner'][:3], np.float32) * k_
        cr = np.exp(-((v - (.78 + .10 * np.cos(u * .9) - .05 * u)) / .055) ** 2) * smooth(1.75, 1.2, np.abs(u))
        c *= 1 - (.42 * cr)[..., None]
        c *= 1 - (.34 * np.exp(-((v + 1.05 - .06 * u * u) / .10) ** 2) * smooth(1.3, .7, np.abs(u)) * .5)[..., None]
        rim = np.exp(-((r - .74) / .10) ** 2)
        c *= 1 - (rim * np.where(v > 0, .28, .14) * smooth(1.45, 1.0, np.abs(u)))[..., None]
        c *= 1 + (.10 * np.exp(-((u - .1) / .8) ** 2 - ((v - .55) / .16) ** 2))[..., None]
    # brows: the soft shadow under the strands
    eye = [0, 0, 0]
    def brow_y(t): return by - .0042 + spec.get('brow_arch', .0085) * np.sin(np.clip(t, 0, 1) * 2.15) - spec.get('brow_drop', .003) * t
    ax = np.abs(x - cx); t = (ax - spec['brow_x'][0]) / (spec['brow_x'][1] - spec['brow_x'][0])
    br = np.exp(-((y - brow_y(t)) / (spec.get('brow_w', .0029) * 1.25 * (1 - .5 * np.clip(t, 0, 1)))) ** 2) * smooth(-.05, .15, t) * (1 - smooth(.85, 1.05, t)) * (Q[..., 2] > .05 + zs)
    bp = 0 if mouth_only else spec.get('brow_paint', .55); c = c * (1 - bp * br[..., None]) + bp * br[..., None] * np.array(spec['brow'], np.float32)
    # inside the lips and nose
    zlip = spec['seam'][2] - 60 * (x - spec['seam'][0]) ** 2 * .3 + spec.get('lip_turn', 0) * (x - spec['seam'][0]) - spec.get('lip_deep', 0)
    nose_ = smooth(.0165, .0140, np.abs(x - cx)) * smooth(.0025, .0045, np.abs(x - cx)) * smooth(.698 + ys, .692 + ys, y)
    lips_ = smooth(.036, .031, np.abs(x - cx)) * (np.abs(y - spec['seam'][1]) < .02) * (Q[..., 2] > .085 + zs)
    mouth = np.where(lin, 1.0, smooth(.3, .9, ins) * np.where(y > .672 + ys, nose_, lips_)).astype(np.float32); deep = np.where(lin | (y > .672 + ys), 1, smooth(.0, .008, zlip - Q[..., 2])).astype(np.float32)
    dark = np.where((y > .672 + ys)[..., None], [.10, .05, .045], [.060, .018, .017]); m_ = (mouth * deep)[..., None]
    lipc = np.array(spec['lip'], np.float32); near_lip = ((y < .672 + ys) * mouth * (1 - deep))[..., None]
    c = c * (1 - near_lip) + lipc * .62 * near_lip; c = c * (1 - m_) + dark * m_
    upl = (smooth(.18, .5, lip) * smooth(spec['seam'][1] - .003, spec['seam'][1] + .001, y) * (1 - mouth))[..., None]
    lum = c.mean(-1, keepdims=True) / max(float(c[(upl[..., 0] > .5) & hitm].mean()), .05)
    c = c * (1 - .62 * upl) + lipc * lum * .62 * upl
    low = (smooth(.18, .5, lip) * smooth(spec['seam'][1] + .001, spec['seam'][1] - .003, y) * (1 - mouth))[..., None] * spec.get('lower_lip', 0)
    c = c * (1 - low) + lipc * 1.12 * (c.mean(-1, keepdims=True) / max(float(c[(low[..., 0] > .1) & hitm].mean()) if low.max() > .1 else 1, .05)) * low
    img = mf.bleed((np.clip(c, 0, 1) * 255).astype(np.uint8), hitm)
    lines = noise(q * [1, .15, .15], 14.0)
    bump = mf.normal_map(cv2.GaussianBlur(.5 * g + 3.0 * lines * smooth(.3, .6, lip), (0, 0), .8), .5 * spec.get('pores', 1))

    # at the patch's edge the shading follows the hero's own
    rim_v = fv[lim[fv] < .016]
    dd, ii = cKDTree(HV).query(P[rim_v], 6); ww = 1 / (dd + 1e-4); nb = (HN[ii] * ww[..., None]).sum(1); nb /= np.linalg.norm(nb, axis=1, keepdims=True)
    k = smooth(.016, .002, lim[rim_v])[:, None]
    N[rim_v] = N[rim_v] * (1 - k) + nb * k; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    # there the patch lands on the shell itself (closest point, from a dense sampling), a hair over it
    hf = np.where((ctr[:, 1] > .56 + ys) & (ctr[:, 1] < .84 + ys) & clear)[0]; ab = RNG.dirichlet([1, 1, 1], (len(hf), 24)); sp_ = (HV[HF[hf]][:, None] * ab[..., None]).sum(2).reshape(-1, 3)
    near_v = fv[(lim[fv] < .014) & (P[fv][:, 1] < .70 + ys)]; dd, ii = cKDTree(sp_).query(P[near_v], 4); print('edge stood off the shell by up to %.1f mm' % (1000 * dd.max()))
    kk = (smooth(.014, .006, lim[near_v]) * (dd[:, 0] < .02))[:, None]; P[near_v] = P[near_v] * (1 - kk) + sp_[ii].mean(1) * kk
    P[fv] += N[fv] * (.0004 * smooth(.012, .0, lim[fv]))[:, None]

    # ── take the old face off the shell ──────────────────────────
    tree = cKDTree(P[fv]); patch = trimesh.Trimesh(P, FTall := face[..., 0], process=False)
    SN = lambda p: HN if len(p) == len(HV) else hm.face_normals          # the shell's own facing: under the jaw is not the cheek
    def under(p):                          # how far inside the patch's edge a point of the shell lies; -1 off it
        dist, nn = tree.query(p); n = N[fv][nn]; out = np.full(len(p), -1.0)
        for s_ in (1, -1):
            L, ir, _ = patch.ray.intersects_location(p - s_ * n * .0002, s_ * n, multiple_hits=False)
            low_ = (p[ir][:, 1] < spec['chin'] + .014) & (SN(p)[ir][:, 1] < -.30)
            ok = (np.linalg.norm(L - p[ir], axis=1) < np.where(low_, .0035, .014)) & (((patch.face_normals[_] * SN(p)[ir]).sum(1) > .2) | (p[ir][:, 1] > spec['chin'] + .029)); q_ = tree.query(L[ok])[1]; out[ir[ok]] = np.maximum(out[ir[ok]], lim[fv][q_])
        # in the creases (a nose's wing) the two do not face alike: what lies this close to the inside of the patch is under it
        near_ = (dist < .0065) & (lim[fv][nn] > .016) & (np.abs(p[:, 1] - (.690 + ys)) < .03) & (np.abs(p[:, 0] - cx) < .034); out[near_] = np.maximum(out[near_], lim[fv][nn][near_])
        return out
    uv_, uc = under(HV), under(ctr)
    old = (uv_[HF].min(1) > .0065) & (uc > .0065)
    fringe = np.zeros(len(ctr), bool) if gl is None else behind_glasses(ctr, .002) & (ctr[:, 2] > gl['arm_from']) & (np.abs(ctr[:, 1] - .72) < .05)
    for ex, ey, _z in [] if mouth_only else spec['eyes_at']:     # the eyes painted on the shell
        old |= (((ctr[:, 0] - ex) / .0215) ** 2 + ((ctr[:, 1] - ey) / .0120) ** 2 < 1) & (ctr[:, 2] > spec['patch']['z'] + .008)
    old |= fringe
    old &= ~hair(ctr) & (ctr[:, 1] < spec.get('hairline', 9))
    HF2 = HF[~old]
    back_ = old & ((uv_[HF].min(1) < .024) & (ctr[:, 2] < .075 + zs) | (np.abs(ctr[:, 0] - cx) > .040) | (ctr[:, 1] > spec['seam'][1] + .030))          # sunk behind the new skin: no hole ever shows
    if mouth_only: np.savez(a.out + '.cut.npz', cut=ctr[old], mid=[cx, HV[:, 1].min(), 0], tall=np.ptp(HV[:, 1]), sunk_at=ctr[back_])          # for graft_mouth.py
    print('%d of %d triangles came off the shell' % (old.sum(), len(HF)))

    # ── write it ─────────────────────────────────────────────────
    G = Glb(); parts = []
    joints = ['root', 'spine', 'neck', 'head']; jp = np.array([[cx, 0, 0], [cx, 0.10, 0], [cx, spec['neck_y'], spec['neck_z']], [cx, spec['neck_y'] + .06, spec['neck_z'] + .01]])
    floor = HV[:, 1].min(); jp[0, 1] = floor
    def weigh(p):
        y_ = p[:, 1] - .35 * (p[:, 2] - spec['neck_z'])
        hd = smooth(spec['neck_y'] + .01, spec['neck_y'] + .055, y_); nk = smooth(spec['neck_y'] - .045, spec['neck_y'] + .01, y_) * (1 - hd); sp = smooth(-.1, .2, p[:, 1]) * (1 - hd - nk)
        return np.stack([1 - hd - nk - sp, sp, nk, hd], 1).astype(np.float32)
    def add(name, p, n, uv, idx, mat, m=None, w=None, bone=None):
        idx = np.asarray(idx); u_, inv = np.unique(idx, return_inverse=True)
        parts.append(dict(name=name, p=p[u_], n=n[u_], uv=uv[u_], i=inv.reshape(-1, 3), mat=mat, bone=bone, w=weigh(p[u_]) if w is None else np.tile(np.array(w, np.float32), (len(u_), 1)),
                          m=None if m is None else {k: d[u_] for k, d in m.items()}))
    HEAD = [0, 0, 0, 1]
    front = lambda n: (lambda q_: q_ / np.linalg.norm(q_, axis=1, keepdims=True))(n * .30 + [0, 0, .85])
    raw = lambda im: (lambda f: (im.save(f, 'JPEG', quality='keep'), f.getvalue())[1])(io.BytesIO())       # the hero's own bytes, untouched
    hm_ = G.material('hero', raw(mat.baseColorTexture), 1.0, bump=raw(mat.normalTexture)); G.j['materials'][hm_]['pbrMetallicRoughness'].update(metallicFactor=1.0, metallicRoughnessTexture=dict(index=G.image('hero_mr', raw(mat.metallicRoughnessTexture))))
    add('hero', HV, HN, HUV * [1, -1] + [0, 1], HF2, hm_)
    # a lining of the old skin, sunk a little, behind the seam: no gap ever shows through
    add('hero', HV - HN * .0022, HN, HUV * [1, -1] + [0, 1], HF[old & ~fringe & (uv_[HF].min(1) < .024) & (ctr[:, 2] < .075 + zs)], hm_)
    pair, inv = np.unique(face.reshape(-1, 2), axis=0, return_inverse=True)
    # nothing lights the inside of a mouth from behind the skull: its normals face front
    FN = N[pair[:, 0]].copy(); pv = P[pair[:, 0]]; fr = ((Tn[pair[:, 1]][:, 0] > .907) | (inside[pair[:, 0]] & (pv[:, 1] < .672 + ys) & (np.abs(pv[:, 0] - cx) < .036)))[:, None]
    FN = np.where(fr, front(FN), FN)
    add('face', pv, FN, Tn[pair[:, 1]] * [1, -1] + [0, 1], inv.reshape(-1, 3), G.material('face', img, .62), {k: d[pair[:, 0]] for k, d in morph.items()})
    cv2.imwrite(a.out + '.face.jpg', img[..., ::-1])

    # the temples' print on the skull: lofted over from the skin above and below
    for s_ in (-1, 1) if gl else ():
        zz = np.linspace(gl['arm_from'] - .006, .062, 40); row = []
        for e_ in (1, -1):
            yy = arm_y(zz) + e_ * .0240; L, ir, it = shell.ray.intersects_location(np.stack([cx + s_ * .2 + 0 * zz, yy, zz], 1), np.tile([-s_, 0, 0.], (40, 1)), multiple_hits=True)
            d_ = (L[:, 0] - cx) * s_; ok = (d_ > .045) & (d_ < gl['skull']) & (shell.face_normals[it][:, 0] * s_ > .5); L, ir, it, d_ = L[ok], ir[ok], it[ok], d_[ok]      # the skin, not a loc in front of it
            o_ = np.lexsort((-d_, ir)); o_ = o_[np.r_[True, np.diff(ir[o_]) > 0]]; lc = paint_at(L[o_], it[o_])
            row.append((np.stack([np.interp(zz, zz[ir[o_]], L[o_][:, i]) if i < 2 else zz for i in range(3)], 1), np.stack([np.interp(zz, zz[ir[o_]], lc[:, i]) for i in range(3)], 1)))
        f_ = np.linspace(0, 1, 12)[:, None, None]; g_p = row[0][0] * (1 - f_) + row[1][0] * f_; g_c = row[0][1] * (1 - f_) + row[1][1] * f_
        g_p[..., 0] += s_ * (.0012 * np.sin(f_[..., 0] * np.pi)) - s_ * .0004 * smooth(.028, .034, g_p[..., 2]) * 3
        idx = np.array([[a_ * 40 + b_, a_ * 40 + b_ + 1, a_ * 40 + b_ + 41, a_ * 40 + b_ + 40] for a_ in range(11) for b_ in range(39)]); idx = np.concatenate([idx[:, [0, 1, 2]], idx[:, [0, 2, 3]]])
        pp = g_p.reshape(-1, 3); nn_ = normals(pp, idx)
        if nn_[:, 0].mean() * s_ < 0: idx = idx[:, ::-1]; nn_ = -nn_
        tex = cv2.resize(g_c.astype(np.float32), (256, 64), interpolation=cv2.INTER_CUBIC); tex *= 1 + .03 * cv2.GaussianBlur(RNG.normal(size=(64, 256)), (0, 0), .8)[..., None] * 2
        a_, b_ = np.meshgrid((np.arange(12) + .5) / 12, (np.arange(40) + .5) / 40, indexing='ij')
        add('side', pp, nn_, np.stack([b_.ravel(), a_.ravel()], 1), idx, G.material('side%d' % s_, (np.clip(tex, 0, 1) * 255).astype(np.uint8), .7), None, HEAD)

    # eyes, teeth, tongue: MakeHuman's, bent the same way
    mfull = {k: sum(kk * b.target(units_dir + u) for u, kk in us.items()) for k, us in shapes.items()}
    WV = None
    et = G.material('eyes', (mf.eye_texture(spec['eyes']) * np.array(spec.get('white', [.84, .81, .78]))).astype(np.uint8), .15)
    lift = RBFInterpolator(P[fv][::7] - N[fv][::7] * 0, (N[fv] * disp[fv][:, None])[::7], neighbors=24, kernel='linear')
    for g_ in () if mouth_only else ('helper-l-eye', 'helper-r-eye'):
        t = b.tris(g_)[..., 0]; v_ = np.unique(t); c0 = (V[v_].max(0) + V[v_].min(0)) / 2; r0 = (V[v_].max(0) - V[v_].min(0))[1] / 2
        d = (V - c0) / r0; e = eyeL if c0[0] > 0 else eyeR
        uv = d[:, :2] * .49 * [1, -1] + .5; uv[d[:, 2] < 0] = [.99, .5]
        c1, r_ = ball[0 if c0[0] > 0 else 1]; d = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1)          # no bulge: the lids were cleared for a ball
        p = c1 + d * r_ * spec.get('eye_size', 1.0); add('eyes', p, d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9), uv, t, et, {k: np.tile([0, 0, -.0026 if k == 'blink' else 0], (len(p), 1)) for k in shapes}, HEAD, 4 if c0[0] > 0 else 5)          # it sinks as the lid comes over it
    flat = lambda col: np.full((8, 8, 3), (np.array(col) * 255).astype(np.uint8), np.uint8)
    def bent(g_, mat, tweak):
        t = b.tris(g_)[..., 0]; v_ = np.unique(t); p = np.zeros_like(V); p[v_] = warp(V[v_] * [tweak[0], 1, 1] + [0, tweak[1], tweak[2]])
        m = {}
        for k, D in mfull.items():
            q_ = np.zeros_like(V); q_[v_] = D[v_] * scale; m[k] = q_
        lo_, hi_ = p[v_].min(0), p[v_].max(0); q_ = (p - lo_) / (hi_ - lo_)
        add(g_, p, front(normals(p, t)), np.clip(q_[:, [0, 2]], .01, .99), t, mat, m)
    tong = G.material('tongue', (np.clip(np.array([.30, .10, .095]) * (np.linspace(.03, 1, 64)[:, None] ** 1.3 * (1 - .75 * np.abs(np.linspace(-1, 1, 64)[None]) ** 2.5))[..., None], 0, 1) * 255).astype(np.uint8), .85)
    bent('helper-tongue', tong, [.72, -.10, -.12])
    # teeth: two arches of our own, drawn tooth by tooth and dark toward the cheeks
    sx, sy, sz = spec['seam']; tl = b.tris('helper-lower-teeth')[..., 0]; tl = np.unique(tl); TP = np.c_[warp(V[tl]), np.ones(len(tl))]
    jaw = {k: np.linalg.lstsq(TP, D[tl] * scale, rcond=None)[0] for k, D in mfull.items()}
    for upper in (True, False):
        nu, nv = 49, 7; u_ = np.linspace(-1, 1, nu); hw = .0225 if upper else .0205; back = spec['teeth'][0] + (0 if upper else .0030)
        tooth = teeth_texture(upper); vv = np.linspace(0, 1, nv)             # 0 at the gum, 1 at the edge
        xx = sx + hw * np.sin(u_ * 1.35) / np.sin(1.35); zz = sz - back - (1 - np.cos(u_ * 1.35)) * .0225
        e_ = spec['teeth'][1] * (1 if upper else 1); h_ = .0120 if upper else .0105
        yy = (sy - e_ + h_ * (1 - vv)[:, None]) if upper else (sy - e_ - .0030 - h_ * (1 - vv)[:, None])
        p = np.stack([np.broadcast_to(xx, (nv, nu)), np.broadcast_to(yy, (nv, nu)), np.broadcast_to(zz - .0025 * (1 - vv)[:, None] ** 2, (nv, nu))], -1).reshape(-1, 3)
        i_, j_ = np.meshgrid(np.arange(nv - 1), np.arange(nu - 1), indexing='ij'); q_ = (i_ * nu + j_).ravel(); idx = np.concatenate([np.stack([q_, q_ + 1, q_ + nu + 1], 1), np.stack([q_, q_ + nu + 1, q_ + nu], 1)])
        n = normals(p, idx)
        if n[:, 2].mean() < 0: idx = idx[:, ::-1]; n = -n
        uv = np.stack([np.tile(u_ * .5 + .5, nv), np.repeat(vv, nu)], -1)
        add('teeth', p, n, uv, idx, G.material('teeth%d' % upper, tooth, .35, True), {k: (0 * p if upper else np.c_[p, np.ones(len(p))] @ jaw[k]) + shapes[k].get('mouth-pursing', 0) * np.array([0, .005 if upper else -.002, -.0055]) for k in shapes})

    # strands: brows and lashes on the moving skin
    FT = face[..., 0]
    def on_face(xy, zmin=.05 + zs):
        ft = FT[(P[FT][..., 2].min(1) > zmin)]; D = cKDTree(P[ft].mean(1)[:, :2]); cand = D.query(xy, 14)[1]
        best, bb, score = np.zeros((len(xy), 3), int), np.zeros((len(xy), 3)), np.full(len(xy), -9.)
        for k in range(14):
            tr = ft[cand[:, k]]; A_, B_, C_ = (P[tr[:, i]] for i in range(3))
            den = (B_[:, 0] - A_[:, 0]) * (C_[:, 1] - A_[:, 1]) - (C_[:, 0] - A_[:, 0]) * (B_[:, 1] - A_[:, 1]); den = np.where(np.abs(den) < 1e-14, 1e-14, den)
            u_ = ((xy[:, 0] - A_[:, 0]) * (C_[:, 1] - A_[:, 1]) - (C_[:, 0] - A_[:, 0]) * (xy[:, 1] - A_[:, 1])) / den
            v_ = ((B_[:, 0] - A_[:, 0]) * (xy[:, 1] - A_[:, 1]) - (xy[:, 0] - A_[:, 0]) * (B_[:, 1] - A_[:, 1])) / den
            sc_ = np.minimum(np.minimum(u_, v_), 1 - u_ - v_); use = sc_ > score
            score[use] = sc_[use]; best[use] = tr[use]; bb[use] = np.stack([1 - u_ - v_, u_, v_], 1)[use]
        return best, np.clip(bb, -.2, 1.2)
    def strands(name, i3, ba, off, out, width, prof, mat, flip=None):
        at = lambda A_: (A_[i3] * ba[..., None]).sum(2)
        C_ = at(P) + off; p, n, ii = ribbons(C_, out, width, prof); s = np.tile(np.repeat(np.linspace(0, 1, C_.shape[1]), 2), len(C_))
        add(name, p, n, np.stack([0 * s + .5, s], -1), ii, mat, {k: np.repeat((at(d_) + (flip if flip is not None and k == 'blink' else 0)).reshape(-1, 3), 2, 0) for k, d_ in morph.items()})
    nb_ = 0 if mouth_only else 2 * int(260 * spec.get('brow_w', .0029) / .0029 * spec.get('brow_dense', 1)); s = np.tile([1., -1.], nb_ // 2); t = RNG.random(nb_); up = RNG.uniform(-1, 1, nb_)
    wid = spec.get('brow_w', .0029) * (1 - .45 * t) * np.minimum(1, .5 + 4 * t)
    root = np.stack([spec['brow_x'][0] + (spec['brow_x'][1] - spec['brow_x'][0]) * t, brow_y(t) + up * wid - .0008], 1)
    ang = np.radians(np.interp(t, [0, .2, .6, 1], np.array([70, 35, 8, -22]) * spec.get('brow_lift', 1)) - up * 14 + RNG.normal(0, 7, nb_)); k = np.linspace(0, 1, 4)[None]
    xy = root[:, None] + np.stack([np.cos(ang)[:, None] * k, np.sin(ang)[:, None] * k], -1) * spec.get('brow_len', 1) * (.0050 + .0035 * RNG.random(nb_))[:, None, None]
    xy[..., 0] = cx + xy[..., 0] * s[:, None]
    i3, ba = on_face(xy.reshape(-1, 2)); i3, ba = i3.reshape(nb_, 4, 3), ba.reshape(nb_, 4, 3)
    fits = (np.linalg.norm((P[i3] * ba[..., None]).sum(2)[..., :2] - xy, axis=2) < .0012).all(1) & (np.ptp((P[i3] * ba[..., None]).sum(2)[..., 2], axis=1) < .010)
    i3, ba, nb_ = i3[fits], ba[fits], int(fits.sum()); print(nb_, 'brow strands'); nn_ = (N[i3] * ba[..., None]).sum(2)
    if not mouth_only: strands('brow', i3, ba, nn_ * (.0004 + .0009 * k[..., None]), nn_, .00030 + .0002 * RNG.random(nb_), [.7, 1, .7, .1], G.material('brow', flat(spec['brow']), .8, True))
    # lashes: along the lid's open edge, found where the lid turns inside
    lm = G.material('lashes', flat([.03, .022, .02]), .8, True)
    e_ = np.sort(np.concatenate([FT[:, [0, 1]], FT[:, [1, 2]], FT[:, [2, 0]]]), 1)
    for e in () if mouth_only else (eyeL, eyeR):
        sg = np.sign(e[0] - cx)
        v_ = fv[(np.hypot((P[fv][:, 0] - e[0]) / 1.5, P[fv][:, 1] - e[1]) < .0115)]
        for lower in (False, True):
            rootv = lid_edge(e, lower)
            if len(rootv) < 6: continue
            cnt = int((16 if lower else 54) * spec.get('lashes', 1))
            f = np.sort(RNG.random(cnt)) * (len(rootv) - 1.01); i0 = f.astype(int); fr = f - i0
            i3 = np.repeat(np.stack([rootv[i0], rootv[i0 + 1], rootv[i0]], 1)[:, None], 5, 1); ba = np.repeat(np.stack([1 - fr, fr, 0 * fr], 1)[:, None], 5, 1)
            kk = np.linspace(0, 1, 5)[None, :, None]; fan = (f / len(rootv) - .42)[:, None, None]
            l_ = (.0022 if lower else .0044) * (.7 + .4 * RNG.random((cnt, 1, 1)))
            off_ = l_ * (kk * np.array([0, 0, .8]) + kk ** 2 * np.array([0, -.55 if lower else .75, 0]) + kk * fan * np.array([.8 * sg, 0, 0]))
            strands('lashes', i3, ba, off_, np.broadcast_to(np.array([0, 1., .5]), off_.shape), np.full(cnt, .00018 if lower else .00026), [1, .9, .55, .08], lm, None if lower else off_ * [0, -1.5, 0])

    # ── new glasses ──────────────────────────────────────────────
    if gl:
        gm = G.material('frames', frame_texture(gl['colour']), .3)
        rz = [np.max(P[fv][np.hypot(P[fv][:, 0] - ex, P[fv][:, 1] - ey) < gl['rim'] * .95][:, 2]) for ex, ey in gl['lenses']]
        z0 = max(rz) + gl['stand']
        def pipe(path, r1, r2, closed, nseg=14):
            path = np.array(path); k = len(path)
            tan = (np.roll(path, -1, 0) - np.roll(path, 1, 0)) if closed else np.gradient(path, axis=0); tan /= np.linalg.norm(tan, axis=1, keepdims=True)
            up_ = np.array([0, 0, 1.]) if closed else np.array([0, 1., 0]); X = np.cross(tan, up_); X /= np.linalg.norm(X, axis=1, keepdims=True); Y = np.cross(X, tan)
            an = np.linspace(0, 2 * np.pi, nseg, endpoint=False)
            r1, r2 = np.broadcast_to(r1, k), np.broadcast_to(r2, k)
            ca, sa = np.sign(np.cos(an)) * np.abs(np.cos(an)) ** .75, np.sign(np.sin(an)) * np.abs(np.sin(an)) ** .75
            n = X[:, None] * np.cos(an)[None, :, None] + Y[:, None] * np.sin(an)[None, :, None]
            p = path[:, None] + X[:, None] * (ca[None] * r1[:, None])[..., None] + Y[:, None] * (sa[None] * r2[:, None])[..., None]
            i, j = np.meshgrid(np.arange(k if closed else k - 1), np.arange(nseg), indexing='ij'); i2, j2 = (i + 1) % k, (j + 1) % nseg
            A_, B_, C_, D_ = i * nseg + j, i2 * nseg + j, i2 * nseg + j2, i * nseg + j2
            idx = np.concatenate([np.stack([A_, B_, C_], -1).reshape(-1, 3), np.stack([A_, C_, D_], -1).reshape(-1, 3)])
            p, n = p.reshape(-1, 3), n.reshape(-1, 3); fn = np.cross(p[idx[:, 1]] - p[idx[:, 0]], p[idx[:, 2]] - p[idx[:, 0]])
            if (fn * n[idx[:, 0]]).sum() < 0: idx = idx[:, ::-1]
            # what is drawn: lighter on the front face, with a soft streak
            uv = np.stack([np.repeat(np.linspace(0, 1, k), nseg), np.tile((np.sin(an) * .5 + .5) * .96 + .02, k)], -1)
            add('frames', p, n, uv, idx, gm, None, HEAD)
        wrapz = lambda x_: z0 - .30 * np.maximum(np.abs(x_ - cx) - .012, 0) ** 1.35 * 2.2
        for ex, ey in gl['lenses']:
            t = np.linspace(0, 2 * np.pi, 72, endpoint=False); xx = ex + gl['rim'] * np.cos(t)
            pipe(np.stack([xx, ey + gl['rim'] * .97 * np.sin(t), wrapz(xx)], 1), gl['tube'], gl['tube'] * 1.1, True)
        (lx, ly), (rx, ry) = gl['lenses']
        t = np.linspace(0, 1, 16); xx = (lx + gl['rim'] * .97) * (1 - t) + (rx - gl['rim'] * .97) * t
        pipe(np.stack([xx, (ly + ry) / 2 + .005 + .0035 * np.sin(t * np.pi), wrapz(xx) + .001], 1), .0017, .0018, False)
        for (ex, ey), s_, ear in ((gl['lenses'][0], -1, gl['ears'][0]), (gl['lenses'][1], 1, gl['ears'][1])):
            x1 = ex + s_ * gl['rim']; A_ = np.array([x1, ey + .004, wrapz(x1)]); K = np.array([x1 + s_ * .006, ey + .005, wrapz(x1) - .006]); E = np.array(ear)
            t = np.linspace(0, 1, 30)[:, None]
            path = np.concatenate([A_ + (K - A_) * t[::6], K + (E - K) * t[1:]])
            path[:, 1] -= .010 * smooth(.88, 1.0, np.linspace(0, 1, len(path)))
            path = np.stack([np.convolve(np.pad(path[:, i], 2, 'edge'), np.ones(5) / 5, 'valid') for i in range(3)], 1)
            pipe(path, np.linspace(.0016, .0012, len(path)), np.linspace(.0030, .0022, len(path)), False)
        # a sliver of light on each lens
        gs = G.material('glint', flat([.80, .86, .90]), .1, True)
        for ex, ey in gl['lenses']:
            t = np.linspace(2.05, 2.75, 12); C_ = np.stack([ex + gl['rim'] * .74 * np.cos(t), ey + gl['rim'] * .74 * np.sin(t), wrapz(ex + 0 * t) + .0004], 1)[None]
            p, n, ii = ribbons(C_, np.broadcast_to([0, 0, 1.], C_.shape), np.array([.0007]), [.05, 1, .8, .05])
            add('glint', p, n, np.full((len(p), 2), .5), ii, gs, None, HEAD)

    prims, still, tris = [], [], 0
    def weld_ok(q_):                       # vertices split by the unwrap would crease: they keep their rest normal
        k = np.round(q_['p'], 6); _, inv_, cnt_ = np.unique(k, axis=0, return_inverse=True, return_counts=True); return (cnt_[inv_.ravel()] == 1) * 1.0
    for q_ in parts:
        nn_ = q_['n'] / np.maximum(np.linalg.norm(q_['n'], axis=1, keepdims=True), 1e-9)
        pr = dict(attributes=dict(POSITION=G.acc((q_['p'] - [cx, floor, 0]).astype('f'), 'VEC3'), NORMAL=G.acc(nn_.astype('f'), 'VEC3'), TEXCOORD_0=G.acc(q_['uv'].astype('f'), 'VEC2'),
                                  JOINTS_0=G.acc(np.tile(np.arange(4) if q_['bone'] is None else [0, 0, 0, q_['bone']], (len(q_['p']), 1)).astype('H'), 'VEC4'), WEIGHTS_0=G.acc((q_['w'] / q_['w'].sum(1, keepdims=True)).astype('f'), 'VEC4')),
                  indices=G.acc(q_['i'].astype('I').ravel(), 'SCALAR', 34963), material=q_['mat'])
        if q_['m']:                        # a target with no normals turns black half way in Godot: give it some, real ones on the skin
            def bent_n(k):
                if q_['name'] != 'face' or not np.abs(q_['m'][k]).max() > 0: return np.zeros_like(nn_)
                return (normals(q_['p'] + q_['m'][k], q_['i']) - normals(q_['p'], q_['i'])) * weld_ok(q_)[:, None]
            if False and q_['name'] == 'face':       # and a normal map needs tangents that do not flip between the two ends
                i_ = q_['i']; e1, e2 = q_['p'][i_[:, 1]] - q_['p'][i_[:, 0]], q_['p'][i_[:, 2]] - q_['p'][i_[:, 0]]; w1, w2 = q_['uv'][i_[:, 1]] - q_['uv'][i_[:, 0]], q_['uv'][i_[:, 2]] - q_['uv'][i_[:, 0]]
                det = w1[:, 0] * w2[:, 1] - w2[:, 0] * w1[:, 1]; det = np.where(np.abs(det) < 1e-14, 1e-14, det); tu_ = (e1 * w2[:, 1:] - e2 * w1[:, 1:]) / det[:, None]; tv_ = (e2 * w1[:, :1] - e1 * w2[:, :1]) / det[:, None]
                T1, T2 = np.zeros_like(nn_), np.zeros_like(nn_)
                for c_ in range(3): np.add.at(T1, i_[:, c_], tu_); np.add.at(T2, i_[:, c_], tv_)
                T1 -= nn_ * (T1 * nn_).sum(1, keepdims=True); ln = np.linalg.norm(T1, axis=1, keepdims=True); alt = np.cross(nn_, [0, 1, 0.01]); T1 = np.where(ln > 1e-9, T1 / np.maximum(ln, 1e-9), alt / np.linalg.norm(alt, axis=1, keepdims=True))
                sgn = np.where((np.cross(nn_, T1) * T2).sum(1) < 0, -1., 1.); pr['attributes']['TANGENT'] = G.acc(np.c_[T1, sgn].astype('f'), 'VEC4')
                flat0 = G.acc(np.zeros_like(nn_).astype('f'), 'VEC3'); tan0 = dict(TANGENT=flat0)
            else: tan0 = {}
            pr['targets'] = [dict(**tan0, POSITION=G.thin(q_['m'][k], 2e-6), NORMAL=G.thin(bent_n(k), 2e-3)) for k in shapes]
        (prims if q_['m'] else still).append(pr); tris += len(q_['i'])
    # two more joints: each eyeball turns in its socket
    joints += ['eye_l', 'eye_r']; par = [-1, 0, 1, 2, 3, 3]; jp = np.concatenate([jp, [b_[0] for b_ in ball] if ball else np.array(spec['eyes_at'], float) + [0, 0, .06 + zs]]) - [cx, floor, 0]; nj = len(joints)
    ibm = np.tile(np.eye(4, dtype='f'), (nj, 1, 1)); ibm[:, 3, :3] = -jp
    nodes = [dict(name=n, translation=(jp[i] - (jp[par[i]] if i else 0)).tolist(), **({'children': [k for k in range(nj) if par[k] == i]} if i in par else {})) for i, n in enumerate(joints)]
    nodes += [dict(name='Face', mesh=0, skin=0), dict(name='Body', mesh=1, skin=0)]
    G.j.update(nodes=nodes, meshes=[dict(name='Face', primitives=prims, weights=[0.0] * len(shapes), extras=dict(targetNames=list(shapes))), dict(name='Body', primitives=still)],
               skins=[dict(joints=list(range(nj)), inverseBindMatrices=G.acc(ibm.reshape(-1, 16), 'MAT4', None), skeleton=0)], scenes=[dict(nodes=[0, nj, nj + 1])], scene=0)
    G.save(a.out)
    print('%d triangles, %.1f MB' % (tris, os.path.getsize(a.out) / 1e6))


def teeth_texture(upper, w=768, h=96):
    cuts = np.cumsum([0, 8.6, 6.8, 7.6, 7.0, 6.6, 9.5] if upper else [0, 5.4, 5.8, 6.8, 7.0, 7.0, 10.]); cuts = cuts / cuts[-1]
    u = np.abs(np.linspace(-1, 1, w)); v = np.linspace(0, 1, h)[:, None]; k = np.clip(np.searchsorted(cuts, u, 'right') - 1, 0, 5)
    f = (u - cuts[k]) / (cuts[k + 1] - cuts[k]); side = np.minimum(f, 1 - f)
    c = np.array([.62, .575, .50]) * np.ones((h, w, 1)); c *= (1 - .10 * (v - .5) ** 2)[..., None]
    gap = np.exp(-(side / .055) ** 2); c *= 1 - (.55 * gap * smooth(.0, .5, v))[..., None]
    gum = v < .26 - .16 * (1 - (2 * f - 1) ** 2) ** .5 * -1 * 0 - .10 * np.sin(np.pi * f)
    c = np.where(gum[..., None], np.array([.40, .17, .16]), c)
    c *= np.interp(u, [0, .30, .55, .8, 1], [1, .92, .55, .22, .10])[None, :, None] * (1 if upper else .62)
    edge = v > 1 - .11 * np.maximum(1 - side / .22, 0) ** 2 - (.05 * (k == 1) if upper else 0)
    c = np.where((edge | (v > .985))[..., None], np.array([.10, .04, .04]), c)      # the game's shader has no cut-out
    return (np.clip(c, 0, 1) * 255).astype(np.uint8)


def mf_disk(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def frame_texture(col, w=512, h=64):
    x, y = np.arange(w) / w, np.linspace(0, 1, h)
    m = .85 + .10 * np.sin(x * 40 + 3 * np.sin(x * 13))[None] + .05 * RNG.normal(size=(h, w))
    g = np.interp(y, [0, .35, .62, .74, .86, 1], [.5, .78, 1.0, 1.30, 1.05, .85])[:, None]
    return (np.clip(np.array(col)[None, None] * (m * g)[..., None], 0, 1) * 255).astype(np.uint8)


if __name__ == '__main__':
    main()
