#!/usr/bin/env python3
"""make_figure.py — a rigged, dressed, expressive figure from public-domain parts.

DRAFT 2 (2026-12-23; draft 1 the same day). A homemade stand-in for what Humanoit does (sliders in,
rigged GLB out) without Epic's MetaHuman data: the body, its shape sliders,
its expressions and its skin weights are MakeHuman's core assets, released
CC0; the skin paint, the hair and the clothes are made here. Writes a GLB that
Portrait3D loads like any hero: 1 unit = 1 m, feet at 0, skeleton, and six
morphs (blink smile sad angry surprised talk).

Draft 2 ("is there a way to tune it up in quality?"): the body is subdivided
once; the light a painter would put in is baked into the paint (occlusion by
the body, clothes and hair, plus soft highlights), because the portrait
shader is matte and reads the texture, not a gloss; pores, lip lines and knit
are normal maps; brows, lashes and hair are strands; collar, cuffs and hem are
rolled ribs. Draft 3 targets: hair styles as presets, garments with their own
cut, a likeness pass per character from the turnaround art, one JSON each.

  git clone --filter=blob:none https://github.com/makehumancommunity/makehuman
  pip install numpy opencv-python-headless scipy trimesh embreex
  python3 godot/tools/figure/make_figure.py --data makehuman/makehuman/data \
      --spec godot/tools/figure/stand_in.json --out stand_in.glb
"""
import argparse, json, os, struct
import numpy as np, cv2
from scipy import sparse
from scipy.spatial import cKDTree, Delaunay

DM = 0.1                                   # MakeHuman works in decimetres
RNG = np.random.default_rng(7)


# ── reading MakeHuman ────────────────────────────────────────────
class Base:
    def __init__(s, data):
        s.data = data
        V, T, s.F = [], [], {}
        g = None
        for l in open(os.path.join(data, '3dobjs/base.obj')):
            p = l.split()
            if not p:
                continue
            if p[0] == 'v': V.append([float(x) for x in p[1:4]])
            elif p[0] == 'vt': T.append([float(x) for x in p[1:3]])
            elif p[0] == 'g': g = p[1]
            elif p[0] == 'f': s.F.setdefault(g, []).append([tuple(int(y) - 1 for y in x.split('/')[:2]) for x in p[1:]])
        s.V, s.T = np.array(V), np.array(T)

    def target(s, name):
        d = np.zeros_like(s.V)
        for l in open(os.path.join(s.data, 'targets', name + '.target')):
            p = l.split()
            if len(p) == 4 and p[0] != '#':
                d[int(p[0])] = [float(x) for x in p[1:]]
        return d

    def tris(s, group):
        """(vertex, uv) index triples"""
        o = []
        for q in s.F[group]:
            for i in range(1, len(q) - 1):
                o.append((q[0], q[i], q[i + 1]))
        return np.array(o)                 # n x 3 x 2


def shape(b, spec):
    sex, age = spec.get('sex', 'female'), spec.get('age', 'young')
    d = np.zeros_like(b.V)
    for r, w in spec['heritage'].items():
        d += w * b.target('macrodetails/%s-%s-%s' % (r, sex, age))
    m, w = spec.get('muscle', 'average'), spec.get('weight', 'average')
    d += b.target('macrodetails/universal-%s-%s-%smuscle-%sweight' % (sex, age, m, w))
    h = spec.get('height', 0.0)
    d += abs(h) * b.target('macrodetails/height/%s-%s-%smuscle-%sweight-%sheight' % (sex, age, m, w, 'max' if h > 0 else 'min'))
    for t, k in spec.get('sliders', {}).items():
        d += k * b.target(t)
    return b.V + d


MOODS = {
    'blink':     {'eye-left-closure': 1, 'eye-right-closure': 1},
    'smile':     {'mouth-corner-puller': 0.8, 'eye-left-slit': 0.35, 'eye-right-slit': 0.35},
    'sad':       {'mouth-depression': 0.7, 'eyebrows-left-inner-up': 0.9, 'eyebrows-right-inner-up': 0.9, 'eye-left-slit': 0.25, 'eye-right-slit': 0.25},
    'angry':     {'eyebrows-left-down': 1, 'eyebrows-right-down': 1, 'mouth-compression': 0.7, 'nose-compression': 0.4, 'eye-left-slit': 0.3, 'eye-right-slit': 0.3},
    'surprised': {'eyebrows-left-up': 1, 'eyebrows-right-up': 1, 'eye-left-opened-up': 0.8, 'eye-right-opened-up': 0.8, 'mouth-open': 0.45},
    'talk':      {'mouth-open': 0.55},
}


def moods(b, heritage):
    out = {}
    for n, units in MOODS.items():
        d = np.zeros_like(b.V)
        for u, k in units.items():
            for r, w in heritage.items():
                d += k * w * b.target('expression/units/%s/%s' % (r, u))
        out[n] = d
    return out


# ── skeleton ─────────────────────────────────────────────────────
def skeleton(b, V):
    sk = json.load(open(os.path.join(b.data, 'rigs/default.mhskel')))
    wt = json.load(open(os.path.join(b.data, 'rigs/default_weights.mhw')))['weights']
    names, left = [], dict(sk['bones'])
    while left:                            # parents first
        for n in list(left):
            if left[n]['parent'] in (None, '') or left[n]['parent'] in names:
                names.append(n); del left[n]
    par = [names.index(sk['bones'][n]['parent']) if sk['bones'][n]['parent'] else -1 for n in names]
    J = np.array([V[sk['joints'][sk['bones'][n]['head']]].mean(0) for n in names])
    W = np.zeros((len(V), len(names)), np.float32)
    for n, l in wt.items():
        if n in names:
            a = np.array(l)
            W[a[:, 0].astype(int), names.index(n)] = a[:, 1]
    bare = W.sum(1) < 1e-6
    W[bare, names.index('head')] = 1
    return names, par, J, W / W.sum(1, keepdims=True)


def rot(axis, deg):
    a = np.radians(deg); x = np.array(axis, float); x /= np.linalg.norm(x)
    K = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


def pose_matrices(names, par, J, turns):
    M = np.zeros((len(names), 4, 4))
    for i, n in enumerate(names):
        R = np.eye(4); R[:3, :3] = turns.get(n, np.eye(3)); R[:3, 3] = J[i] - R[:3, :3] @ J[i]
        M[i] = R if par[i] < 0 else M[par[i]] @ R
    return M


def skin(P, W, M, vec=False):
    B = np.einsum('vj,jab->vab', W, M)
    r = np.einsum('vab,vb->va', B[:, :3, :3], P)
    return r if vec else r + B[:, :3, 3]


# ── geometry helpers ─────────────────────────────────────────────
def normals(P, tri):
    n = np.zeros_like(P)
    f = np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]])
    for k in range(3):
        np.add.at(n, tri[:, k], f)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def relax(P, tri, n, k=0.5, hold=None):
    e = np.unique(np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), 1), axis=0)
    P = P.copy()
    for _ in range(n):
        s, c = np.zeros_like(P), np.zeros(len(P))
        for a, b in ((0, 1), (1, 0)):
            np.add.at(s, e[:, a], P[e[:, b]]); np.add.at(c, e[:, a], 1)
        q = np.where(c[:, None] > 0, s / np.maximum(c, 1)[:, None], P)
        step = k if hold is None else k * (1 - hold)[:, None]
        P += step * (q - P)
    return P


def noise(p, f):
    """cheap smooth 3D noise, 0..1"""
    s = 0
    for i, (a, b, c) in enumerate(((1, .7, .3), (-.6, 1, .5), (.4, -.5, 1), (.9, .2, -.8))):
        s = s + np.sin(f * (1 + i * .37) * (a * p[..., 0] + b * p[..., 1] + c * p[..., 2]) + i * 1.7)
    return s / 8 + .5


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def subdivide(quads, nv, nt):
    """one Catmull-Clark step. quads: n x 4 x 2 (vertex, uv). Returns the new
    quads and two sparse operators, so positions, morphs, weights and paint
    masks all go through the same smoothing"""
    n = len(quads); v, u = quads[..., 0], quads[..., 1]
    a, b_ = v.ravel(), np.roll(v, -1, 1).ravel()
    key = np.sort(np.stack([a, b_], 1), 1)
    E, ei = np.unique(key, axis=0, return_inverse=True); ei = ei.ravel().reshape(n, 4)
    ne = len(E); one = np.ones
    I = lambda rows, cols, vals, m: sparse.csr_matrix((vals, (rows, cols)), shape=(m, nv))
    F = I(np.repeat(np.arange(n), 4), v.ravel(), one(4 * n) / 4, n)
    fe = sparse.csr_matrix((one(4 * n), (ei.ravel(), np.repeat(np.arange(n), 4))), shape=(ne, n))
    cnt = np.asarray(fe.sum(1)).ravel()
    ends = I(np.repeat(np.arange(ne), 2), E.ravel(), one(2 * ne), ne)
    inner = sparse.diags((cnt == 2) * .25); rim = sparse.diags((cnt != 2) * .5)
    Ed = inner @ (ends + fe @ F) + rim @ ends
    fv = sparse.csr_matrix((one(4 * n), (v.ravel(), np.repeat(np.arange(n), 4))), shape=(nv, n))
    val = np.asarray(fv.sum(1)).ravel(); used = val > 0; val = np.maximum(val, 1)
    ev = sparse.csr_matrix((one(2 * ne), (E.ravel(), np.repeat(np.arange(ne), 2))), shape=(nv, ne))
    onrim = np.asarray(ev @ (cnt != 2).astype(float)).ravel() > 0
    keep = sparse.identity(nv, format='csr')
    mid = .5 * ends
    evn = np.maximum(np.asarray(ev.sum(1)).ravel(), 1)
    smooth_v = sparse.diags(1 / val) @ (sparse.diags(1 / val) @ (fv @ F)) + sparse.diags(2 / val / evn) @ (ev @ mid) + sparse.diags((val - 3) / val)
    rimv = sparse.diags(.25 * onrim) @ (ev @ sparse.diags((cnt != 2).astype(float)) @ mid) + sparse.diags(.5 * onrim)
    pick = used & ~onrim
    Vv = sparse.diags(pick.astype(float)) @ smooth_v + rimv + sparse.diags((~used).astype(float)) @ keep
    S = sparse.vstack([Vv, Ed, F]).tocsr()
    # uvs stay linear, seams stay seams
    ua, ub = u.ravel(), np.roll(u, -1, 1).ravel()
    ku = np.sort(np.stack([ua, ub], 1), 1)
    Eu, eu = np.unique(ku, axis=0, return_inverse=True); eu = eu.ravel().reshape(n, 4)
    J = lambda rows, cols, vals, m: sparse.csr_matrix((vals, (rows, cols)), shape=(m, nt))
    U = sparse.vstack([sparse.identity(nt), J(np.repeat(np.arange(len(Eu)), 2), Eu.ravel(), one(2 * len(Eu)) / 2, len(Eu)),
                       J(np.repeat(np.arange(n), 4), u.ravel(), one(4 * n) / 4, n)]).tocsr()
    k = np.arange(4); out = np.zeros((n, 4, 4, 2), int)
    for c in k:
        out[:, c, 0] = quads[:, c]
        out[:, c, 1] = np.stack([nv + ei[:, c], nt + eu[:, c]], 1)
        out[:, c, 2] = np.stack([nv + ne + np.arange(n), nt + len(Eu) + np.arange(n)], 1)
        out[:, c, 3] = np.stack([nv + ei[:, c - 1], nt + eu[:, c - 1]], 1)
    return out.reshape(-1, 4, 2), S, U


def diffuse_fill(img, mask, levels=9):
    """push-pull: fill `mask` softly from what surrounds it"""
    m = (~mask).astype(np.float32); x = img.astype(np.float32) * m[..., None]; pyr = [(x, m)]
    for _ in range(levels):
        x, m = cv2.pyrDown(x), cv2.pyrDown(m); pyr.append((x, m))
    f = None
    for x, m in reversed(pyr):
        here = x / np.maximum(m[..., None], 1e-4)
        if f is None: f = here; continue
        a = np.clip(m[..., None] * 3, 0, 1); f = here * a + cv2.resize(f, (x.shape[1], x.shape[0]), interpolation=cv2.INTER_LINEAR) * (1 - a)
    s = cv2.GaussianBlur(f, (0, 0), 4)
    return np.where(mask[..., None], s, img).astype(np.float32)


def to_tris(q):
    return np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])


def occlusion(P, N, soup, rays=72, reach=6.0):
    """how much open sky each point sees, 0..1 (cosine weighted)"""
    import trimesh
    m = trimesh.Trimesh(*soup, process=False)
    k = np.arange(rays) + .5
    rr, ph = np.sqrt(k / rays), np.pi * (1 + 5 ** .5) * k
    d0 = np.stack([rr * np.cos(ph), rr * np.sin(ph), np.sqrt(1 - k / rays)], -1)
    live = np.linalg.norm(N, axis=1) > .5              # points no face uses have no normal
    full, P, N = np.ones(len(P)), P[live], N[live]
    a = np.where(np.abs(N[:, :1]) > .8, [[0., 1, 0]], [[1., 0, 0]])
    X = np.cross(N, a); X /= np.linalg.norm(X, axis=1, keepdims=True); Y = np.cross(N, X)
    seen = np.zeros(len(P))
    for d in d0:
        D = X * d[0] + Y * d[1] + N * d[2]
        seen += ~m.ray.intersects_any(P + N * .012, D)
    full[live] = seen / rays
    return full


# ── the skin, painted by where each texel sits on the face ───────
def position_map(tri, V, T, extra, size):
    """rasterise the UV layout: texel -> rest position (and extra per-vertex channels)"""
    ch = np.concatenate([V] + [e[:, None] for e in extra], 1)
    out = np.zeros((size, size, ch.shape[1]), np.float32)
    hit = np.zeros((size, size), bool)
    for t in tri:
        uv = T[t[:, 1]] * [size, -size] + [0, size]
        lo, hi = np.floor(uv.min(0)).astype(int), np.ceil(uv.max(0)).astype(int) + 1
        lo, hi = np.clip(lo, 0, size), np.clip(hi, 0, size)
        if (hi <= lo).any():
            continue
        x, y = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5)
        a, b, c = uv
        det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(det) < 1e-9:
            continue
        w1 = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / det
        w2 = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / det
        m = (w1 >= -.02) & (w2 >= -.02) & (w1 + w2 <= 1.02)
        v = (1 - w1 - w2)[..., None] * ch[t[0, 0]] + w1[..., None] * ch[t[1, 0]] + w2[..., None] * ch[t[2, 0]]
        out[lo[1]:hi[1], lo[0]:hi[0]][m] = v[m]
        hit[lo[1]:hi[1], lo[0]:hi[0]] |= m
    return out, hit


def bleed(img, hit, n=8):
    k = np.ones((3, 3), np.uint8)
    for _ in range(n):
        g = cv2.dilate(img * hit[..., None].astype(np.uint8), k)
        h2 = cv2.dilate(hit.astype(np.uint8), k) > 0
        img = np.where(hit[..., None], img, g); hit = h2
    return img


def normal_map(h, strength):
    """a height picture as a glTF tangent-space normal map"""
    h = h.astype(np.float32)
    dx, dy = cv2.Sobel(h, cv2.CV_32F, 1, 0, scale=1 / 8), cv2.Sobel(h, cv2.CV_32F, 0, 1, scale=1 / 8)
    n = np.stack([-dx * strength, dy * strength, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return ((n * .5 + .5) * 255).astype(np.uint8)


def brow_arc(t, eye):
    """height of the brow over the face at t = 0 (inner) .. 1 (tail)"""
    return eye[1] + .235 + .115 * np.sin(np.clip(t, 0, 1) * 2.25) - .045 * t


def paint_skin(V, T, tri, lip, ao, spec, eye, size=2048):
    pm, hit = position_map(tri, V, T, [lip, ao], size)
    P, lip, ao = pm[..., :3], pm[..., 3], pm[..., 4]
    ao = cv2.GaussianBlur(np.where(hit, ao, 1), (0, 0), 2)
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]
    ex, ey, ez = eye
    c = np.ones((size, size, 3), np.float32) * np.array(spec['skin'], np.float32)
    face = smooth(ey - 1.6, ey - 1.1, y) * smooth(0.5, 0.9, z)
    blob = lambda cx, cy, rx, ry: np.exp(-((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2) * face
    # colour zones: yellow-pale brow, red middle, cool jaw; mottled, never flat
    red = blob(ex + .17, ey - .44, .30, .24) * .8 + blob(0, ey - .50, .17, .14) + blob(0, ey - 1.13, .2, .13) * .5
    c *= 1 + np.clip(red, 0, 1)[..., None] * np.array([.03, -.13, -.12])
    c *= 1 + blob(0, ey + .55, .55, .28)[..., None] * np.array([.03, .025, -.01])
    c *= 1 + (smooth(ey - .7, ey - 1.2, y) * face)[..., None] * np.array([-.035, -.015, .01])
    m1, m2, m3 = noise(P, 6.0), noise(P + 3, 17.0), noise(P * 1.3 + 1, 43.0)
    c *= (1 + .07 * (m1 - .5) + .06 * (m2 - .5) + .05 * (m3 - .5))[..., None]
    c *= 1 + ((m2 - .5) * .10)[..., None] * np.array([1, -.6, -.6])
    fine = RNG.normal(size=(size, size)).astype(np.float32)
    pore = cv2.GaussianBlur(fine, (0, 0), 1.3); pore /= pore.std()
    c *= (1 - .018 * np.clip(pore, 0, 3))[..., None]
    fr = cv2.GaussianBlur((RNG.random((size, size)) > .9985).astype(np.float32), (0, 0), 1.6)
    fr = np.clip(fr / .06, 0, 1) * (blob(ex + .05, ey - .36, .42, .22) + blob(0, ey - .3, .2, .2)) * spec.get('freckles', .5)
    c *= 1 - np.clip(fr, 0, 1)[..., None] * np.array([.10, .18, .22])
    # what the light would do, painted in: the portrait shader is matte
    glow = (blob(0, ey - .22, .055, .30) * .7 + blob(0, ey - .50, .06, .06) + blob(ex + .20, ey - .27, .17, .10) * .8
            + blob(ex + .05, ey + .16, .20, .045) * .8 + blob(0, ey + .55, .30, .18) * .5 + blob(0, ey - 1.18, .11, .08) * .5
            + blob(.05, ey - .74, .035, .035) * .5)
    c *= 1 + (glow * .13)[..., None] * np.array([1, 1, 1.05])
    # eyes: a warm socket, a crease, a wet pink rim
    de = np.sqrt(((x - ex - .01) / .30) ** 2 + ((y - ey - .015) / .16) ** 2)
    c *= 1 - (np.exp(-((de - 1.05) / .40) ** 2) * face * .15)[..., None] * np.array([.6, 1, 1])
    crease = np.exp(-((y - ey - .145 - .03 * np.cos((x - ex) * 7)) / .014) ** 2) * smooth(.27, .19, np.abs(x - ex)) * face
    c *= 1 - (crease * .30)[..., None] * np.array([.7, 1, 1])
    lid = np.exp(-((de - .62) / .10) ** 2) * face
    c *= 1 - (lid * np.where(y > ey, .42, .10))[..., None] * np.array([.8, 1, 1])
    # lips: a soft border, fine lines, wetter in the middle of the lower one
    lines = noise(P * [1, .12, .12], 70.0)
    L = (smooth(.26, .58, lip) * smooth(.75, 1.0, z))[..., None]
    lc = np.array(spec['lips'], np.float32) * (0.90 + .16 * lines + .05 * m2)[..., None]
    lc = lc * (1 - .16 * np.exp(-((y - (ey - .885)) / .035) ** 2))[..., None]
    lc = lc + (blob(.10, ey - .965, .09, .022) * .13)[..., None]
    c = c * (1 - .88 * L) + .88 * L * lc
    # the brow's own shadow under its hairs
    t = (x - (ex - .19)) / .50
    brow = np.exp(-((y - brow_arc(t, eye)) / (.050 * (1 - .55 * np.clip(t, 0, 1)))) ** 2) * smooth(-.06, .12, t) * (1 - smooth(.80, 1.02, t)) * face
    B = np.clip(brow * .50, 0, 1)[..., None]
    c = c * (1 - B) + B * np.array(spec['brow'], np.float32)
    sc = scalp_mask(P, eye)[..., None] * .94
    c = c * (1 - sc) + sc * np.array(spec['hair'], np.float32) * .45
    # occlusion, the way skin takes it: shadows go red, not grey
    a = np.clip(ao / .80, 0, 1) ** 1.15
    c *= np.stack([a ** .62, a ** .92, a ** .98], -1)
    h = .55 * pore * (1 - L[..., 0]) * (.5 + .5 * m2) + 5.0 * lines * L[..., 0]
    return bleed((np.clip(c, 0, 1) * 255).astype(np.uint8), hit), normal_map(cv2.GaussianBlur(h, (0, 0), .8), .55)


def paint_cloth(V, T, tri, ao, col, size, gauge, amp, worn=0.0):
    """knit or denim, drawn in the cloth's own layout, with its folds' shade"""
    pm, hit = position_map(tri, V, T, [ao], size)
    P, ao = pm[..., :3], cv2.GaussianBlur(np.where(hit, pm[..., 3], 1), (0, 0), 3)
    yy, xx = np.mgrid[0:size, 0:size] / size
    g = 2 * np.pi * gauge
    # stockinette: columns of little Vs
    s = np.abs(np.sin(g * xx / 2))
    h = s ** .7 * (.55 + .45 * np.cos(g * .75 * yy * 2 + 2.4 * np.abs(((xx * gauge) % 1) - .5) * 2))
    c = np.array(col)[None, None] * (1 - amp + 2 * amp * h)[..., None]
    c = c * (1 + .10 * (noise(P, 2.2) - .5) + .08 * (noise(P, 9.0) - .5) + .035 * RNG.normal(size=(size, size)))[..., None]
    if worn:
        c = c * (1 + worn * np.exp(-((P[..., 1] + 3.5) / 1.6) ** 2) * smooth(.3, 1.0, P[..., 2]))[..., None]
    a = np.clip(ao / .85, 0, 1) ** 1.2
    c = c * (.16 + .84 * a)[..., None]
    return bleed((np.clip(c, 0, 1) * 255).astype(np.uint8), hit), normal_map(h.astype(np.float32), 5.0 * amp / .12)


def scalp_mask(P, eye):
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]
    ex, ey, ez = eye
    line = ey + .74 - .32 * smooth(.35, .75, x) - (z < .62) * 0  # the forehead's hairline, falling to the temple
    front = smooth(line - .05, line + .06, y)
    side = smooth(ey - .02, ey + .12, y) * (1 - smooth(.45, .62, z))
    back = smooth(ey - .72, ey - .5, y) * (1 - smooth(-.12, .08, z))
    return np.clip(np.maximum(np.maximum(front, side), back), 0, 1)


# ── hair: ribbons that fall from a parting over the skull ────────
def make_hair(V, tri, N, eye, spec, soup):
    """ribbons combed from a parting, gathered into locks, each lying on the
    layer under it; their tone comes from how much light reaches them"""
    head = np.unique(tri[..., 0]); head = head[V[head][:, 1] > eye[1] - 1.9]
    P, Nh = V[head], N[head]
    tree = cKDTree(P)
    ex, ey, ez = eye
    length, wave, part = spec['length'], spec.get('wave', .5), spec.get('part', .25)
    T = tri[..., 0]
    ctr = V[T].mean(1)
    area = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1)
    sm = scalp_mask(ctr, eye)
    w = area * (sm > .5) * (1 + 1.5 * (ctr[:, 1] > ey + .5))
    n = spec.get('ribbons', 6500)
    f = RNG.choice(len(T), n, p=w / w.sum())
    r = np.sqrt(RNG.random(n)); q = RNG.random(n)
    R = (1 - r)[:, None] * V[T[f, 0]] + (r * (1 - q))[:, None] * V[T[f, 1]] + (r * q)[:, None] * V[T[f, 2]]
    top = R[:, 1].max()
    seg = 13
    # locks: each ribbon belongs to the nearest of a few hundred guides
    guides = R[RNG.choice(n, spec.get('locks', 420), replace=False)]
    lock = cKDTree(guides).query(R)[1]
    lr = RNG.random((len(guides), 4))[lock]
    layer = np.clip(.65 * RNG.random(n) ** .8 + .35 * lr[:, 0], 0, 1)
    side = np.where(guides[lock][:, 0] > part, 1.0, -1.0)
    crown = smooth(ey + .25, top, R[:, 1])
    d = np.stack([side * (.5 + .7 * crown), .28 * crown - .5 * (1 - crown), np.where(R[:, 2] > .5, .15, -.5) - .15 * crown], -1)
    d += (lr[:, 1:4] - .5) * .16 + RNG.normal(0, .035, (n, 3))
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    L = length * (.86 + .14 * lr[:, 1] + .08 * RNG.random(n)) * np.where(R[:, 1] < ey, .55, 1.0)
    bottom = spec['ends'] + (lr[:, 2] - .5) * .16 + RNG.normal(0, .03, n)
    step = L / seg
    pts, p = [R], R.copy()
    phase = lr[:, 3] * 6.3 + noise(guides[lock], 3.0) * 6
    for i in range(seg):
        g = np.clip((i + 1) / 4.5, 0, 1); k = i / seg
        d = d + g * np.array([0, -1.15, 0]) * (1 - .25 * crown)[:, None]
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        p = p + d * step[:, None]
        dist, j = tree.query(p)
        lift = .035 + .12 * layer * smooth(0, 3.5, i + 1) + .03 * k
        h = ((p - P[j]) * Nh[j]).sum(1)
        push = np.maximum(lift - h, 0) * (dist < .9)
        push = push - np.clip(h - lift, 0, .5) * .42 * (dist < 1.4) * (p[:, 1] > ey - 1.5)
        p = p + Nh[j] * push[:, None]
        d = d - Nh[j] * (np.minimum((d * Nh[j]).sum(1), 0) * (push > 0))[:, None]
        a = phase + 5.0 * k
        p = p + np.stack([np.cos(a), 0 * a, np.sin(a)], -1) * (.008 + .032 * k) * wave
        # a lock closes towards its tip
        if i > 3:
            c = np.stack([np.bincount(lock, p[:, q_], len(guides)) for q_ in range(3)], 1) / np.maximum(np.bincount(lock, minlength=len(guides)), 1)[:, None]
            pull = c[lock] - p; far = np.linalg.norm(pull, axis=1) > .8
            p = p + pull * np.where(far, 0, .10 * k)[:, None] * [1, .3, 1]
        front = (p[:, 2] > .55) & (p[:, 1] < ey + .62)
        lim = .60 + .10 * smooth(ey + .3, ey - .9, p[:, 1])
        ax = np.abs(p[:, 0])
        p[:, 0] = np.where(front & (ax < lim), np.sign(np.where(p[:, 0] == 0, side, p[:, 0])) * (ax + .6 * (lim - ax)), p[:, 0])
        # the ends tuck under a little
        p[:, 1] = np.maximum(p[:, 1], bottom)
        pts.append(p.copy())
    C = np.stack(pts, 1)
    C[:, 2:-1] = .25 * C[:, 1:-2] + .5 * C[:, 2:-1] + .25 * C[:, 3:]
    fly = RNG.random(n) < .05                          # a few that never behave
    C[fly] += (np.linspace(0, 1, seg + 1)[None, :, None] ** 2) * RNG.normal(0, .10, (fly.sum(), 1, 3))
    width = (.017 + .017 * RNG.random(n)) * np.where(fly, .35, 1)
    ctrh = np.array([0, ey + .1, .25])
    out = C - ctrh; out[..., 1] *= .4
    pos, nor, idx = ribbons(C, out, width, [.5, 1, .95, .12])
    import trimesh
    mid = C.reshape(-1, 3); on = (out / np.linalg.norm(out, axis=2, keepdims=True)).reshape(-1, 3)
    hair_soup = (np.concatenate([soup[0], pos]), np.concatenate([soup[1], idx + len(soup[0])]))
    ao = occlusion(mid + on * .02, on, hair_soup, rays=28, reach=3).reshape(n, seg + 1)
    ao = np.apply_along_axis(lambda a: np.convolve(np.pad(a, 1, 'edge'), [.25, .5, .25], 'valid'), 1, ao)
    lo, hi = np.percentile(ao, 4), np.percentile(ao, 96)
    tone = np.clip((ao - lo) / (hi - lo), 0, 1) * .80 + .10 * lr[:, :1] + .06 * RNG.random((n, 1))
    # the ring of light over a head of hair
    ny = on.reshape(n, seg + 1, 3)
    uv = np.stack([np.stack([tone * .95, tone * .95 + .012], 2), np.repeat(np.linspace(0, 1, seg + 1)[None, :, None], 2, 2) * np.ones((n, 1, 1))], -1).reshape(-1, 2)
    return pos, nor, uv, idx, hair_soup


def ribbons(C, out, width, prof):
    """flat strands along curves C (n x k x 3), turned to face `out`"""
    n, k = C.shape[:2]
    tan = np.gradient(C, axis=1); tan /= np.maximum(np.linalg.norm(tan, axis=2, keepdims=True), 1e-9)
    out = out / np.maximum(np.linalg.norm(out, axis=2, keepdims=True), 1e-9)
    wd = np.cross(tan, out); wd /= np.maximum(np.linalg.norm(wd, axis=2, keepdims=True), 1e-9)
    s = np.linspace(0, 1, k)
    ww = (width[:, None] * np.interp(s, np.linspace(0, 1, len(prof)), prof)[None])[..., None]
    pos = np.stack([C - wd * ww, C + wd * ww], 2).reshape(-1, 3)
    nor = np.repeat(out[:, :, None], 2, 2) + .35 * np.stack([-wd, wd], 2)
    nor = (nor / np.maximum(np.linalg.norm(nor, axis=3, keepdims=True), 1e-9)).reshape(-1, 3)
    o = (np.arange(n)[:, None] * 2 * k + np.arange(k - 1)[None] * 2).ravel()
    idx = np.concatenate([np.stack([o, o + 1, o + 2], 1), np.stack([o + 1, o + 3, o + 2], 1)])
    fn = np.cross(pos[idx[:, 1]] - pos[idx[:, 0]], pos[idx[:, 2]] - pos[idx[:, 0]])
    back = (fn * nor[idx[:, 0]]).sum(1) < 0
    idx[back] = idx[back][:, [0, 2, 1]]
    return pos, nor, idx


def hair_texture(col, size=1024):
    """across: from the dark under-layers to the lit top; down: root to tip"""
    u, v = np.arange(size) / size, np.linspace(0, 1, size)
    tone = .24 + 1.02 * u ** 1.1
    fine = sum(a * np.sin(2 * np.pi * f * u + RNG.random() * 6) for f, a in ((41, .05), (97, .06), (173, .05)))
    band = .30 * np.exp(-((v - .30) / .10) ** 2) + .10 * np.exp(-((v - .62) / .12) ** 2)
    g = tone[None] * (1 + fine[None]) * np.interp(v, [0, .06, .5, 1], [.62, .85, 1.0, 1.10])[:, None] * (1 + band[:, None] * u[None] ** 2)
    c = np.array(col)[None, None] * g[..., None] * 1.25
    c = c + (band[:, None] * u[None] ** 3 * .10)[..., None] * np.array([1, .86, .70])
    return (np.clip(c, 0, 1) * 255).astype(np.uint8)


def eye_texture(col, size=768):
    y, x = np.mgrid[0:size, 0:size] / size * 2 - 1
    r, a = np.hypot(x, y), np.arctan2(y, x)
    c = np.ones((size, size, 3)) * [.84, .80, .77]
    vein = smooth(.55, .95, r) * (.5 + .5 * np.sin(a * 23 + 6 * np.sin(r * 14 + a * 3)))
    c *= 1 - (.18 * smooth(.5, 1, r) + .10 * vein)[..., None] * np.array([.5, 1.1, 1.1])
    fib = .62 + .30 * np.abs(np.sin(a * 37 + 2.5 * np.sin(a * 9) + 4 * r)) * smooth(.12, .3, r) + .55 * smooth(.30, .17, r) * smooth(.12, .19, r)
    low = 1 + .45 * smooth(-.1, .35, y)                    # light gathers in the lower half of an iris
    iris = np.array(col)[None, None] * (fib * low * (1 - .78 * smooth(.33, .425, r)))[..., None] * 1.55
    m = (1 - smooth(.405, .44, r))[..., None]
    c = c * (1 - m) + iris * m
    m = (1 - smooth(.150, .175, r))[..., None]
    c = c * (1 - m) + .012 * m
    c *= (1 - .62 * smooth(.02, -.62, y))[..., None]        # the lid's shadow
    for cx, cy, rad, s in ((-.13, -.15, .062, 1.0), (.12, .17, .035, .35)):
        k = (1 - smooth(rad * .7, rad, np.hypot(x - cx, y - cy)))[..., None] * s
        c = c * (1 - k) + k
    return (np.clip(c, 0, 1) * 255).astype(np.uint8)


def rib_texture(col, ribs=8, size=256):
    x = np.arange(size) / size
    h = np.abs(np.sin(np.pi * ribs * x)) ** .6
    c = np.array(col)[None, None] * (.50 + .55 * h)[None, :, None] * np.interp(np.linspace(0, 1, size), [0, .15, .5, .85, 1], [.45, .9, 1.05, .9, .4])[:, None, None]
    c = np.tile(c, (1, 1, 1)) * (1 + .05 * RNG.normal(size=(size, size, 1)))
    return (np.clip(c, 0, 1) * 255).astype(np.uint8)


def loops(tri):
    """the open edges of a surface, as ordered rings of vertices"""
    e = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])
    k, inv, c = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True)
    nxt = {a: b for (a, b), n in zip(e, c[inv.ravel()]) if n == 1}
    out = []
    while nxt:
        a, b = nxt.popitem(); ring = [a]
        while b in nxt:
            ring.append(b); b = nxt.pop(b)
        out.append(ring)
    return out


def tube(P, W, ring, prof, axis, n=112, ribs=.075):
    """a ribbed band along a ring: prof = (outward, along) steps in decimetres"""
    q, w = P[ring], W[ring]
    for _ in range(3):
        q = .25 * np.roll(q, 1, 0) + .5 * q + .25 * np.roll(q, -1, 0)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1))])
    at = np.linspace(0, s[-1], n, endpoint=False)
    Q = np.stack([np.interp(at, s, np.append(q[:, i], q[0, i])) for i in range(3)], 1)
    ww = np.stack([np.interp(at, s, np.append(w[:, i], w[0, i])) if w[:, i].any() else np.zeros(n) for i in range(w.shape[1])], 1)
    for _ in range(4):
        Q = .25 * np.roll(Q, 1, 0) + .5 * Q + .25 * np.roll(Q, -1, 0)
    axis = np.array(axis, float) / np.linalg.norm(axis)
    o = Q - Q.mean(0); o -= (o @ axis)[:, None] * axis; o /= np.linalg.norm(o, axis=1, keepdims=True)
    m = len(prof)
    pos = np.stack([Q + o * a + axis * b for a, b in prof], 1)          # n x m x 3
    i, j = np.meshgrid(np.arange(n), np.arange(m - 1), indexing='ij')
    a, b, c, d = i * (m + 0) + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + j + 1, i * m + j + 1
    idx = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)])
    pos = pos.reshape(-1, 3)
    N = normals(pos, idx)
    if (N * np.repeat(o, m, 0)).sum(1)[1::m].mean() < 0:
        idx = idx[:, ::-1]; N = -N
    per = s[-1] / ribs / 8                                               # texture repeats round the ring
    uv = np.stack([np.repeat(np.arange(n) / n * np.round(per), m), np.tile(np.linspace(0, 1, m), n)], -1)
    # close the seam: the last column needs its own uv
    uv2 = uv[:m].copy(); uv2[:, 0] = np.round(per)
    last = idx >= 0; big = len(pos)
    pos, N, uv, ww = np.vstack([pos, pos[:m]]), np.vstack([N, N[:m]]), np.vstack([uv, uv2]), np.vstack([np.repeat(ww, m, 0), np.repeat(ww[:1], m, 0)])
    wrap = (idx < m) & (idx.max(1) >= (n - 1) * m)[:, None]
    idx = np.where(wrap, idx + big, idx)
    return pos, N, uv, idx, ww / ww.sum(1, keepdims=True)


# ── glTF ─────────────────────────────────────────────────────────
class Glb:
    def __init__(s):
        s.b, s.j = b'', dict(asset=dict(version='2.0', generator='make_figure.py (Modern Mythology)'), buffers=[], bufferViews=[],
                             accessors=[], images=[], textures=[], materials=[], samplers=[dict(magFilter=9729, minFilter=9987)])

    def view(s, raw, target=None):
        s.b += b'\0' * (-len(s.b) % 4)
        v = dict(buffer=0, byteOffset=len(s.b), byteLength=len(raw))
        if target: v['target'] = target
        s.b += raw; s.j['bufferViews'].append(v)
        return len(s.j['bufferViews']) - 1

    def acc(s, a, kind, target=34962):
        ct = {'f': 5126, 'I': 5125, 'H': 5123, 'B': 5121}[a.dtype.char if a.dtype.char in 'fIHB' else {'L': 'I'}[a.dtype.char]]
        d = dict(bufferView=s.view(a.tobytes(), target), componentType=ct, count=len(a), type=kind)
        if kind == 'VEC3' and ct == 5126:
            d['min'], d['max'] = a.min(0).tolist(), a.max(0).tolist()
        s.j['accessors'].append(d)
        return len(s.j['accessors']) - 1

    def thin(s, a, eps):
        """a morph's differences: only the points that move are written (none: an accessor with no data is all zeros)"""
        a = np.where(np.abs(a) < eps, 0, a).astype('f'); k = np.where(np.abs(a).max(1) > 0)[0]
        d = dict(componentType=5126, count=len(a), type='VEC3', min=np.minimum(a.min(0), 0).tolist(), max=np.maximum(a.max(0), 0).tolist())
        if len(k): d['sparse'] = dict(count=len(k), indices=dict(bufferView=s.view(k.astype('I').tobytes()), componentType=5125), values=dict(bufferView=s.view(a[k].tobytes())))
        s.j['accessors'].append(d)
        return len(s.j['accessors']) - 1

    def image(s, name, img):
        if not isinstance(img, bytes): img = cv2.imencode('.jpg', img[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])[1].tobytes()
        s.j['images'].append(dict(bufferView=s.view(img), mimeType='image/jpeg', name=name))
        s.j['textures'].append(dict(source=len(s.j['images']) - 1, sampler=0))
        return len(s.j['textures']) - 1

    def material(s, name, img, rough, two=False, bump=None):
        m = dict(name=name, doubleSided=two, pbrMetallicRoughness=dict(
            baseColorTexture=dict(index=s.image(name, img)), metallicFactor=0.0, roughnessFactor=rough))
        if bump is not None:
            m['normalTexture'] = dict(index=s.image(name + '_normal', bump))
        s.j['materials'].append(m)
        return len(s.j['materials']) - 1

    def save(s, path):
        s.b += b'\0' * (-len(s.b) % 4)
        s.j['buffers'] = [dict(byteLength=len(s.b))]
        j = json.dumps(s.j).encode(); j += b' ' * (-len(j) % 4)
        with open(path, 'wb') as f:
            f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(s.b)))
            f.write(struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(s.b), b'BIN\0') + s.b)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--data', required=True); ap.add_argument('--spec', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    b = Base(a.data)
    V = shape(b, spec)
    names, par, J, W = skeleton(b, V)
    mood = moods(b, spec['heritage'])
    le = b.tris('helper-l-eye')
    eye = V[np.unique(le[..., 0])].mean(0)

    # stand at ease: arms down, elbows soft, a little weight in the neck
    turns = {}
    for sd, sg in (('L', 1), ('R', -1)):
        turns['clavicle.' + sd] = rot((0, 0, 1), -4 * sg)
        turns['upperarm01.' + sd] = rot((0, 0, 1), -spec.get('arms', 34) * sg)
        turns['lowerarm01.' + sd] = rot((1, 0, 0), -12) @ rot((0, 0, 1), -5 * sg)
        turns['lowerarm02.' + sd] = rot((.5 * sg, -.8, 0), 55 * sg)      # palms to the thighs
        turns['upperleg01.' + sd] = rot((0, 0, 1), -5 * sg)
    for n, r in spec.get('pose', {}).items():
        turns[n] = rot((0, 1, 0), r[1]) @ rot((1, 0, 0), r[0]) @ rot((0, 0, 1), r[2]) @ turns.get(n, np.eye(3))
    M = pose_matrices(names, par, J, turns)

    parts = []                             # name, pos, normal, uv, idx, weights, morphs, material
    G = Glb()

    def cut(q, s):
        """keep the part of the surface where s >= 0, with a clean edge"""
        F, new, out = q['i'], {}, []
        chans = {k: list(q[k]) for k in ('p', 'n', 'uv', 'w')}

        def mid(a, b_):
            k = (min(a, b_), max(a, b_))
            if k not in new:
                f = s[k[0]] / (s[k[0]] - s[k[1]])
                for c in chans: chans[c].append(q[c][k[0]] * (1 - f) + q[c][k[1]] * f)
                new[k] = len(chans['p']) - 1
            return new[k]
        for f in F:
            inn = [s[v] >= 0 for v in f]
            if all(inn): out.append(f); continue
            if not any(inn): continue
            poly = []
            for i in range(3):
                a, b_ = f[i], f[(i + 1) % 3]
                if inn[i]: poly.append(a)
                if inn[i] != inn[(i + 1) % 3]: poly.append(mid(a, b_))
            out += [[poly[0], poly[i], poly[i + 1]] for i in range(1, len(poly) - 1)]
        for c in chans: q[c] = np.array(chans[c])
        q['i'] = np.array(out)

    def add(name, P, tri, UV, w, mat, N=None, morph=None, clip=None):
        """tri: n x 3 x 2 (vertex, uv) -> one vertex per distinct pair"""
        pair, inv = np.unique(tri.reshape(-1, 2), axis=0, return_inverse=True)
        n = normals(P, tri[..., 0]) if N is None else N
        parts.append(dict(name=name, p=P[pair[:, 0]], n=n[pair[:, 0]], uv=UV[pair[:, 1]] * [1, -1] + [0, 1], i=inv.reshape(-1, 3), w=w[pair[:, 0]],
                          m=None if morph is None else {k: d[pair[:, 0]] for k, d in morph.items()}, mat=mat))
        if clip is not None: cut(parts[-1], clip[pair[:, 0]])

    # everything smooth goes through one subdivision
    bq = np.array([q for q in b.F['body'] if len(q) == 4]); tq = np.array([q for q in b.F['helper-tights'] if len(q) == 4])
    q2, S, U = subdivide(bq, len(V), len(b.T)); Bv, Bt, Bw = S @ V, U @ b.T, (S @ W).astype(np.float32)
    body = to_tris(q2); Bn = normals(Bv, body[..., 0])
    lipm = np.maximum(np.linalg.norm(b.target('mouth/mouth-upperlip-volume-incr'), axis=1), np.linalg.norm(b.target('mouth/mouth-lowerlip-volume-incr'), axis=1))
    lipm = S @ (lipm / lipm.max()); Bm = {k: S @ d for k, d in mood.items()}

    # clothes: MakeHuman's own cloth helper, loosened
    q3, S3, U3 = subdivide(tq, len(V), len(b.T)); Tv, Tt, Tw = S3 @ V, U3 @ b.T, (S3 @ W).astype(np.float32)
    tights = to_tris(q3); tt = tights[..., 0]
    hip, neck, ankle = J[names.index('root')][1], J[names.index('neck01')][1], J[names.index('foot.L')][1]
    fit = spec['clothes']; hem = hip - .15
    arm = Tw[:, [i for i, n in enumerate(names) if 'arm' in n]].sum(1)
    y = Tv[:, 1]
    up = np.maximum(smooth(hem - .05, hem + .05, y), arm)[:, None]
    C = Tv + normals(Tv, tt) * (fit['ease_top'] * up + fit['ease_legs'] * (1 - up))
    C = relax(C, tt, fit.get('drape', 30), .5, hold=.7 * smooth(neck - .25, neck + .1, y))
    n1 = normals(C, tt)
    # folds: long soft ones from the shoulder, tight ones where a sleeve bends
    elbow = np.exp(-(np.linalg.norm(Tv - J[names.index('lowerarm01.L')] * np.where(Tv[:, :1] > 0, 1, [[-1, 1, 1]]), axis=1) / .55) ** 2)
    drop = smooth(neck - .2, neck - 1.3, y)
    fold = (np.abs(np.sin(C[:, 0] * 3.1 + 1.3 * np.sin(y * .9) + .8 * np.sign(C[:, 0]))) ** 2 - .4) * .055 * drop * (arm < .5) \
        + (np.sin(9 * (y + .5 * np.abs(C[:, 0])) + 2 * noise(C, 3.0))) * .035 * elbow + (noise(C * [1, .3, 1], 3.0) - .5) * .05 * drop
    C += n1 * (fold[:, None] + .04)
    n2 = normals(C, tt)
    collar = neck + fit.get('collar', .22) - .34 * smooth(.3, 1.2, Tv[:, 2]) - y
    clip = dict(top=np.minimum(np.where(arm > .5, 1.0, y - hem), collar),
                legs=np.minimum(np.where(arm > .3, -1.0, hem + .5 - y), y - ankle),
                shoes=np.where(arm > .3, -1.0, ankle + .12 - y))
    C2 = C - n1 * (.07 * smooth(hem - .3, hem + .1, y))[:, None]
    wear = (np.concatenate([C, Bv]), np.concatenate([tt[(clip['top'][tt] > 0).all(1)], body[..., 0][(Bv[body[..., 0]][..., 1] > neck - .1).all(1)] + len(C)]))
    top_tri = tights[(clip['top'][tt] > -.2).any(1)]
    ao_c = occlusion(C, n2, wear)

    # skin: only what shows
    c3 = Bv[body[..., 0]].mean(1)
    hand = Bw[:, [i for i, n in enumerate(names) if any(k in n for k in ('wrist', 'finger', 'metacarpal'))]].sum(1)[body[..., 0]].mean(1)
    show = ((c3[:, 1] > neck - np.where(c3[:, 2] > .55, .95, 0.0)) & (np.abs(c3[:, 0]) < 1.05)) | (hand > .4)

    flat = lambda col: np.full((8, 8, 3), (np.clip(np.array(col), 0, 1) * 255).astype(np.uint8), np.uint8)
    hair_p, hair_n, hair_uv, hair_i, hair_soup = make_hair(Bv, body, Bn, eye, spec['hair_cut'], wear)
    ao_b = occlusion(Bv, Bn, hair_soup)
    img, bump = paint_skin(Bv, Bt, body, lipm, ao_b, spec, eye)
    add('skin', Bv, body[show], Bt, Bw, G.material('skin', img, .62, bump=bump), N=Bn, morph=Bm)

    img, bump = paint_cloth(C, Tt, tights, ao_c, fit['top'], 2048, fit.get('gauge', 300), .13)
    knit = G.material('top', img, .95, True, bump)
    add('top', C, tights, Tt, Tw, knit, N=n2, clip=clip['top'])
    rib = G.material('ribs', rib_texture(fit['top']), .95, True)
    top = parts[-1]
    # weld what the uv seams split, then find the garment's openings
    key, inv = np.unique(np.round(top['p'], 4), axis=0, return_inverse=True); inv = inv.ravel()
    wsum = np.zeros((len(key), Tw.shape[1])); np.add.at(wsum, inv, top['w']); wsum /= np.maximum(wsum.sum(1, keepdims=True), 1e-9)
    ti = inv[top['i']]; ti = ti[(ti[:, 0] != ti[:, 1]) & (ti[:, 1] != ti[:, 2]) & (ti[:, 0] != ti[:, 2])]
    for ring in loops(ti):
        c = key[ring].mean(0)
        if len(ring) < 16:
            continue
        if c[1] > neck - .8 and abs(c[0]) < .5:
            prof, ax = [(-.03, -.03), (.035, .0), (.055, .06), (.045, .13), (.0, .165), (-.05, .14), (-.06, .05)], (0, 1, -.28)
        elif abs(c[0]) < .5:
            prof, ax = [(-.05, .05), (.03, .03), (.05, -.08), (.045, -.26), (.01, -.33), (-.04, -.28)], (0, 1, 0)
        else:
            s = 'L' if c[0] > 0 else 'R'
            ax = J[names.index('lowerarm02.' + s)] - J[names.index('wrist.' + s)]
            prof = [(-.04, .10), (.03, .06), (.045, -.03), (.035, -.13), (-.02, -.16), (-.05, -.10)]
        p, nn, uv, idx, w = tube(key, wsum, ring, prof, ax, ribs=.055)
        parts.append(dict(name='rib', p=p, n=nn, uv=uv, i=idx, w=w.astype(np.float32), m=None, mat=rib))
    img, bump = paint_cloth(C2, Tt, tights, ao_c, fit['legs'], 1024, 340, .07, .25)
    add('legs', C2, tights, Tt, Tw, G.material('legs', img, .9, bump=bump), N=n2, clip=clip['legs'])
    add('shoes', C + n1 * .05, tights, Tt, Tw, G.material('shoes', paint_cloth(C, Tt, tights, ao_c, fit['shoes'], 512, 20, .02)[0], .6), clip=clip['shoes'])

    # the mouth's inside, dark towards the back
    teeth = G.material('teeth', flat([.60, .56, .50]), .5)
    tong = G.material('tongue', flat([.38, .16, .15]), .5)
    for g in ('helper-upper-teeth', 'helper-lower-teeth'):
        add('teeth', V * [.74, 1, 1] - [0, 0, .16], b.tris(g), b.T, W, teeth, morph=mood)
    add('tongue', V - [0, .02, .06], b.tris('helper-tongue'), b.T, W, tong, morph=mood)
    eyes = G.material('eyes', eye_texture(spec['eyes']), .12)
    for g in ('helper-l-eye', 'helper-r-eye'):
        t = b.tris(g); v = np.unique(t[..., 0]); c = (V[v].max(0) + V[v].min(0)) / 2; r = (V[v].max(0) - V[v].min(0))[1] / 2
        uv = np.zeros((len(V), 2)); d = (V - c) / r
        uv[:, 0], uv[:, 1] = d[:, 0] * .49 + .5, d[:, 1] * .49 + .5
        uv[d[:, 2] < 0] = [.99, .5]
        t = t.copy(); t[..., 1] = t[..., 0]
        w = np.zeros_like(W); w[:, names.index('head')] = 1
        add('eyes', V, t, uv, w, eyes)

    # brows and lashes: strands rooted on the moving skin
    def strands(name, idx3, bary, src, off, out, width, prof, mat):
        """curves given as (surface point + offset): idx3, bary n x k x 3"""
        Pp, Ww, Mm = src
        at = lambda A: (A[idx3] * bary[..., None]).sum(2)
        C_ = at(Pp) + off
        p, nn, ii = ribbons(C_, out, width, prof)
        k = C_.shape[1]
        s = np.tile(np.repeat(np.linspace(0, 1, k), 2), len(C_))
        parts.append(dict(name=name, p=p, n=nn, uv=np.stack([np.zeros_like(s) + .5, s], -1), i=ii, w=np.repeat(at(Ww).reshape(-1, Ww.shape[1]), 2, 0),
                          m={q_: np.repeat(at(d_).reshape(-1, 3), 2, 0) for q_, d_ in Mm.items()}, mat=mat))
    face_t = body[..., 0][(c3[:, 1] > eye[1] - .3) & (c3[:, 1] < eye[1] + .9) & (c3[:, 2] > .7)]
    D = cKDTree(Bv[face_t].mean(1)[:, :2])
    def on_face(xy):
        cand = D.query(xy, 12)[1]; best = np.zeros((len(xy), 3), int); bb = np.zeros((len(xy), 3)); score = np.full(len(xy), -9.)
        for k in range(12):
            tr = face_t[cand[:, k]]; A, B_, C_ = (Bv[tr[:, i]] for i in range(3))
            den = (B_[:, 0] - A[:, 0]) * (C_[:, 1] - A[:, 1]) - (C_[:, 0] - A[:, 0]) * (B_[:, 1] - A[:, 1]); den = np.where(np.abs(den) < 1e-12, 1e-12, den)
            u_ = ((xy[:, 0] - A[:, 0]) * (C_[:, 1] - A[:, 1]) - (C_[:, 0] - A[:, 0]) * (xy[:, 1] - A[:, 1])) / den
            v_ = ((B_[:, 0] - A[:, 0]) * (xy[:, 1] - A[:, 1]) - (xy[:, 0] - A[:, 0]) * (B_[:, 1] - A[:, 1])) / den
            sc = np.minimum(np.minimum(u_, v_), 1 - u_ - v_)
            use = sc > score; score[use] = sc[use]; best[use] = tr[use]; bb[use] = np.stack([1 - u_ - v_, u_, v_], 1)[use]
        return best, bb
    bm = G.material('brow', flat(np.array(spec['brow']) * .9), .8, True)
    nb = spec.get('brow_hairs', 300); s = np.tile([1.0, -1.0], nb // 2)
    tt_ = RNG.random(nb) ** 1.1; wid = .033 * (1 - .60 * tt_) * np.minimum(1, .55 + tt_ * 4)
    up_ = RNG.uniform(-1, 1, nb)
    root = np.stack([(eye[0] - .19) + .50 * tt_, brow_arc(tt_, eye) + up_ * wid - .012], 1)
    ang = np.radians(np.interp(tt_, [0, .15, .5, 1], [78, 48, 18, -16]) - up_ * 16 + RNG.normal(0, 6, nb))
    ln = .075 + .045 * RNG.random(nb)
    k = np.linspace(0, 1, 4)[None]
    xy = root[:, None] + np.stack([np.cos(ang)[:, None] * k, np.sin(ang)[:, None] * k - .15 * k ** 2 * (up_[:, None] > 0)], -1) * ln[:, None, None]
    xy[..., 0] *= s[:, None]
    ix, ba = on_face(xy.reshape(-1, 2)); ix, ba = ix.reshape(nb, 4, 3), ba.reshape(nb, 4, 3)
    nn = (Bn[ix] * ba[..., None]).sum(2)
    strands('brow', ix, ba, (Bv, Bw, Bm), nn * (.006 + .010 * k[..., None]), nn, .0032 + .002 * RNG.random(nb), [.7, 1, .7, .1], bm)
    lm = G.material('lashes', flat([.035, .025, .02]), .8, True)
    for sd, sg in (('l', 1), ('r', -1)):
        for grp, cnt, long_, lift in (('2', 38, .075, .060), ('1', 18, .022, -.018)):
            lt = b.tris('helper-%s-eyelashes-%s' % (sd, grp))
            pr = np.unique(lt.reshape(-1, 2), axis=0); pv, pt = pr[:, 0], b.T[pr[:, 1]]
            q = V[pv]
            # the root line: the lash strip's inner edge, sampled along the lid
            a_ = np.argsort(q[:, 0]); bins = np.linspace(q[:, 0].min() + .004, q[:, 0].max() - .004, 26)
            rootv = []
            for lo_, hi_ in zip(bins[:-1], bins[1:]):
                w_ = np.where((q[:, 0] >= lo_ - .006) & (q[:, 0] <= hi_ + .006))[0]
                if len(w_): rootv.append(pv[w_[np.argmin(q[w_, 2])]])
            rootv = np.array(rootv); rootv = rootv[np.argsort(V[rootv][:, 0] * sg)]
            f = np.sort(RNG.random(cnt)) * (len(rootv) - 1.001); i0 = f.astype(int); fr = f - i0
            idx3 = np.repeat(np.stack([rootv[i0], rootv[i0 + 1], rootv[i0]], 1)[:, None], 5, 1)
            ba = np.repeat(np.stack([1 - fr, fr, 0 * fr], 1)[:, None], 5, 1)
            k = np.linspace(0, 1, 5)[None, :, None]
            fan = (f / len(rootv) - .42)[:, None, None]; l_ = long_ * (.75 + .35 * RNG.random((cnt, 1, 1))) * (1 + .5 * np.clip(fan, 0, 1))
            off = l_ * (k * np.array([0, 0, .85]) + k ** 2 * np.array([0, lift / long_, .0]) + k * fan * np.array([.75 * sg, 0, 0])) + np.array([0, .002, .006])
            o_ = np.broadcast_to(np.array([0, 1.0, .5]), off.shape)
            strands('lashes', idx3, ba, (V, W, mood), off, o_, np.full(cnt, .0036 if grp == '2' else .0022), [1, .9, .55, .08], lm)

    w = np.zeros((len(hair_p), len(names)), np.float32); w[:, names.index('head')] = 1
    parts.append(dict(name='hair', p=hair_p, n=hair_n, uv=hair_uv, i=hair_i, w=w, m=None, mat=G.material('hair', hair_texture(spec['hair']), .78, True)))

    # pose, metres, feet on the floor
    Jp = np.array([(M[i] @ np.append(J[i], 1))[:3] for i in range(len(names))])
    for q in parts:
        q['q'] = skin(q['p'], q['w'], M); q['qn'] = skin(q['n'], q['w'], M, True)
        if q['m']: q['qm'] = {k: skin(d, q['w'], M, True) for k, d in q['m'].items()}
    lo = min(q['q'][:, 1].min() for q in parts)
    off = np.array([0, -lo, 0])
    prims, still, tris = [], [], 0          # what the face moves, and what it does not
    for q in parts:
        top = np.argsort(-q['w'], 1)[:, :4]; tw = np.take_along_axis(q['w'], top, 1); tw /= tw.sum(1, keepdims=True)
        nn = q['qn'] / np.maximum(np.linalg.norm(q['qn'], axis=1, keepdims=True), 1e-9)
        pr = dict(attributes=dict(POSITION=G.acc(((q['q'] + off) * DM).astype('f'), 'VEC3'), NORMAL=G.acc(nn.astype('f'), 'VEC3'),
                                  TEXCOORD_0=G.acc(q['uv'].astype('f'), 'VEC2'), JOINTS_0=G.acc(top.astype('H'), 'VEC4'),
                                  WEIGHTS_0=G.acc(tw.astype('f'), 'VEC4')),
                  indices=G.acc(q['i'].astype('I').ravel(), 'SCALAR', 34963), material=q['mat'])
        if q['m']:
            pr['targets'] = [dict(POSITION=G.acc((q['qm'][k] * DM).astype('f'), 'VEC3')) for k in MOODS]
        (prims if q['m'] else still).append(pr); tris += len(q['i'])
    Jm = (Jp + off) * DM
    ibm = np.tile(np.eye(4, dtype='f'), (len(names), 1, 1)); ibm[:, 3, :3] = -Jm      # column-major
    nodes = [dict(name=nm.replace('.', '_'), translation=(Jm[i] - (Jm[par[i]] if par[i] >= 0 else 0)).tolist(),
                  children=[k for k, pp in enumerate(par) if pp == i]) for i, nm in enumerate(names)]
    for x in nodes:
        if not x['children']: del x['children']
    nodes += [dict(name='Face', mesh=0, skin=0), dict(name='Dress', mesh=1, skin=0)]
    G.j.update(nodes=nodes, meshes=[dict(name='Face', primitives=prims, weights=[0.0] * len(MOODS), extras=dict(targetNames=list(MOODS))),
                                    dict(name='Dress', primitives=still)],
               skins=[dict(joints=list(range(len(names))), inverseBindMatrices=G.acc(ibm.reshape(-1, 16), 'MAT4', None), skeleton=0)],
               scenes=[dict(nodes=[i for i, pp in enumerate(par) if pp < 0] + [len(names), len(names) + 1])], scene=0)
    G.save(a.out)
    print('%d triangles, %d joints, %.2f m, %.1f MB' % (tris, len(names), max((q['q'][:, 1] + off[1]).max() for q in parts) * DM, os.path.getsize(a.out) / 1e6))


if __name__ == '__main__':
    main()
