#!/usr/bin/env python3
"""mend_glasses.py — whoever wears glasses wears one pair, and it goes with the skull.

DRAFT 1 (2027-01-01). Andy, playing chapter 0: "Double glasses on Frasier." He
had one pair. The sliver of light on his right lens ("glint", wrap_hero.py) is
white and lies in front of a face, so solid_body.py took a third of it for what
bends with the neck. Facing front it was a sliver; with his head turned it was
pulled out from the lens to the neck, and the brush drew it as a second arm.
Beside it hung two crumbs of the glasses he was sculpted with, one at each
hinge, which came off the skull with nothing round them (28 triangles).

one_pair(g) puts both right, and nothing else in the file moves:
  - the arms end behind the ears, not through them, and the glints sit up by the
    rim, where they don't cross an eye seen from the side;
  - frames and glints hang on the bone "head" alone;
  - a loose piece of the old sculpt as small as a fingernail that floats at the
    new frames goes.
solid_body.py does it last, for every figure. By hand, for a finished one:

  python3 godot/tools/figure/mend_glasses.py FIGURE.glb --out NEW.glb
  python3 godot/tools/figure/mend_glasses.py FIGURE.glb --check
"""
import argparse, sys
import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
WORN = ('frames', 'glint')             # wrap_hero.py's names for what sits on a nose


def worn(g): return [q for _, q in g.prims() if 'material' in q and g.J['materials'][q['material']].get('name') in WORN]


def off_the_head(g, q): return int((g.full(q)[:, g.id['head']] < .999).sum())


def crumbs(g, size=60, near=.008):
    """(surface, its triangles, which of them are loose bits of an older pair) for each surface that has some"""
    W = worn(g); tree = cKDTree(np.concatenate([g.get(q['attributes']['POSITION']) for q in W])) if W else None; out = []
    for _, q in g.prims() if W else ():
        if q in W or q.get('targets') or g.J['materials'][q.get('material', 0)].get('name') not in ('hero', 'Material_0'): continue
        P, F = g.get(q['attributes']['POSITION']), g.get(q['indices']).reshape(-1, 3).astype(int); v = np.unique(np.round(P / 5e-5).astype(int), axis=0, return_inverse=True)[1].ravel(); t = v[F]
        e = np.r_[t[:, :2], t[:, 1:]]; c = connected_components(sparse.coo_matrix((np.ones(len(e)), e.T), shape=(v.max() + 1,) * 2), directed=False)[1][t[:, 0]]; n = np.bincount(c)[c]; few = np.where(n < size)[0]; d = tree.query(P[F[few]].reshape(-1, 3))[0].reshape(-1, 3)
        far, touch = np.zeros(c.max() + 1), np.ones(c.max() + 1); np.maximum.at(far, c[few], d.max(1)); np.minimum.at(touch, c[few], d.min(1)); bad = (n < size) & (far[c] < .016) & (touch[c] < near)
        if bad.any(): out.append((q, F, bad))
    return out


def tuck(g):
    """the end of an arm dipped through the front of the ear and came out on it as a splinter: it stays level now and goes in where the ear meets the skull"""
    n = 0
    for q in worn(g):
        i = q['attributes']['POSITION']; P = g.get(i); z = P[:, 2]
        if np.ptp(z) < .06: continue                                            # a rim, the bridge, a glint
        at = np.linspace(z.min(), z.max(), 60); mid = lambda k: np.array([(lambda y: (y.min() + y.max()) / 2)(P[np.abs(z - a) < .0022][:, k]) if (np.abs(z - a) < .0022).any() else np.nan for a in at])
        y = mid(1); ok = np.isfinite(y); top = np.nanmax(y); back = at < at[np.nanargmax(y)] + 1e-9
        if top - y[ok][0] < .002: continue                                      # level already
        t = np.clip((at[back].max() - z) / max(np.ptp(at[back]) * .6, 1e-6), 0, 1); t = t * t * (3 - 2 * t); P[:, 1] += t * (top - np.interp(z, at[ok], y[ok])); P[:, 0] -= np.sign(P[:, 0].mean()) * .005 * t; n += int((t > 0).sum())
        g.put(P.astype('f'), 'VEC3', 34962, i); g.J['accessors'][i].update(min=P.min(0).tolist(), max=P.max(0).tolist())
    return n


def raise_glints(g):
    """seen from the side a glint in the middle of the lens lies across the eye, where the brush makes a scratch of it: it belongs up by the rim"""
    R = []
    for q in worn(g):
        P = g.get(q['attributes']['POSITION']); lo, hi = P.min(0), P.max(0)
        if hi[2] - lo[2] < .04 and hi[1] - lo[1] > .03: c = (lo + hi) / 2; R.append((c[:2], np.hypot(*(P[:, :2] - c[:2]).T).min()))      # a lens: its middle, and how wide it is inside the rim
    for q in worn(g):
        if g.J['materials'][q['material']]['name'] != 'glint' or not R: continue
        i = q['attributes']['POSITION']; P = g.get(i); c, r = min(R, key=lambda x: np.hypot(*(P[:, :2].mean(0) - x[0]))); d = P[:, :2] - c; h = np.hypot(*d.T)
        if h.mean() > .86 * r: continue
        t = np.arctan2(d[:, 1], d[:, 0]); t -= np.sign(t.mean() - np.pi / 2) * .25; h += .92 * r - h.mean(); P[:, 0], P[:, 1] = c[0] + h * np.cos(t), c[1] + h * np.sin(t)
        g.put(P.astype('f'), 'VEC3', 34962, i); g.J['accessors'][i].update(min=P.min(0).tolist(), max=P.max(0).tolist())


def one_pair(g):
    """says how many points came back to the head and how many triangles went"""
    back = gone = 0; tuck(g); raise_glints(g)
    for q in worn(g):
        k = off_the_head(g, q)
        if not k: continue
        A = q['attributes']; J, W = g.get(A['JOINTS_0']), g.get(A['WEIGHTS_0']); J[:] = 0; W[:] = 0; J[:, 0] = g.id['head']; W[:, 0] = np.iinfo(W.dtype).max if W.dtype.kind == 'u' else 1
        A['JOINTS_0'] = g.put(J, 'VEC4', 34962); A['WEIGHTS_0'] = g.put(W, 'VEC4', 34962); back += k
    for q, F, bad in crumbs(g): q['indices'] = g.put(F[~bad].astype('I').reshape(-1, 1), 'SCALAR', 34963); gone += int(bad.sum())
    return back, gone


def main():
    from solid_body import Glb
    ap = argparse.ArgumentParser(); ap.add_argument('glb'); ap.add_argument('--out'); ap.add_argument('--check', action='store_true'); a = ap.parse_args(); g = Glb(a.glb); W = worn(g)
    if not W: print('no glasses'); return
    if a.check:
        k, c = sum(off_the_head(g, q) for q in W), sum(int(b.sum()) for _, _, b in crumbs(g)); print('%d points of the glasses hang on something else than the head, %d triangles of an older pair' % (k, c)); sys.exit(bool(k or c))
    if not a.out: raise SystemExit('--out NEW.glb (the one that is there is kept)')
    print('%d points back on the head, %d triangles of an older pair gone' % one_pair(g)); g.write(a.out)


if __name__ == '__main__':
    main()
