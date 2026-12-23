#!/usr/bin/env python3
"""make_figure.py — a rigged, dressed, expressive figure from public-domain parts.

DRAFT 1 (2026-12-23). A homemade stand-in for what Humanoit does (sliders in,
rigged GLB out) without Epic's MetaHuman data: the body, its shape sliders,
its expressions and its skin weights are MakeHuman's core assets, released
CC0; the skin paint, the hair and the clothes are made here. Writes a GLB that
Portrait3D loads like any hero: 1 unit = 1 m, feet at 0, skeleton, and six
morphs (blink smile sad angry surprised talk).

Draft 2 targets: hair styles as presets, garments as separate shells with
real folds, a likeness pass per character from the turnaround art, brows as
geometry, the figure's own JSON per character.

  git clone --filter=blob:none https://github.com/makehumancommunity/makehuman
  pip install numpy opencv-python-headless scipy
  python3 godot/tools/figure/make_figure.py --data makehuman/makehuman/data \
      --spec godot/tools/figure/stand_in.json --out stand_in.glb
"""
import argparse, json, os, struct
import numpy as np, cv2
from scipy.spatial import cKDTree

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


def paint_skin(b, V, tri, spec, eye, size=2048):
    lip = np.maximum(np.linalg.norm(b.target('mouth/mouth-upperlip-volume-incr'), axis=1),
                     np.linalg.norm(b.target('mouth/mouth-lowerlip-volume-incr'), axis=1))
    lip /= lip.max()
    pm, hit = position_map(tri, V, b.T, [lip], size)
    P, lip = pm[..., :3], pm[..., 3]
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]
    ex, ey, ez = eye
    skin = np.array(spec['skin'], np.float32)
    c = np.ones((size, size, 3), np.float32) * skin
    face = smooth(ey - 1.6, ey - 1.1, y) * smooth(0.5, 0.9, z)
    red = np.array([1.04, 0.86, 0.84])
    warm = 0
    for cx, cy, r in ((ex + .16, ey - .42, .34), (0, ey - .47, .2), (0, ey - 1.12, .22)):       # cheeks, nose, chin
        warm = warm + np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (r * r))
    c *= 1 + (np.clip(warm, 0, 1) * face * 0.55)[..., None] * (red - 1)
    c *= (0.95 + 0.10 * noise(P, 9.0) * (0.6 + 0.4 * noise(P, 31.0)))[..., None]
    # the lids: a breath of shade in the crease, a dark lash line
    de = np.sqrt(((x - ex) / .34) ** 2 + ((y - ey) / .2) ** 2)
    c *= 1 - (np.exp(-((de - 1.0) / .35) ** 2) * face * .20)[..., None] * np.array([.7, 1, 1])
    # lips
    L = smooth(.33, .62, lip)[..., None]
    c = c * (1 - L) + L * np.array(spec['lips'], np.float32) * (0.92 + .16 * noise(P * [3, 1, 1], 24.0))[..., None]
    # brows: an arc over each eye, drawn hair by hair
    t = (x - (ex - .17)) / .47
    arc = ey + .245 + .085 * np.sin(np.clip(t, 0, 1) * 2.3) - .03 * t
    th = .050 * (1 - .62 * np.clip(t, 0, 1))
    hairs = .55 + .45 * np.sin(150 * (x * .9 + (y - arc) * -1.5) + 5 * noise(P, 40.0))
    brow = np.exp(-((y - arc) / th) ** 2) * smooth(-.05, .10, t) * (1 - smooth(.88, 1.06, t)) * face
    B = np.clip(brow * (.55 + .5 * hairs), 0, .92)[..., None]
    c = c * (1 - B) + B * np.array(spec['brow'], np.float32)
    # under the hair
    sc = scalp_mask(P, eye)[..., None] * .92
    c = c * (1 - sc) + sc * np.array(spec['hair'], np.float32) * .55
    # bleed past the seams
    img = (np.clip(c, 0, 1) * 255).astype(np.uint8)
    k = np.ones((3, 3), np.uint8)
    for _ in range(6):
        g = cv2.dilate(img * hit[..., None].astype(np.uint8), k)
        h2 = cv2.dilate(hit.astype(np.uint8), k) > 0
        img = np.where(hit[..., None], img, g); hit = h2
    return img


def scalp_mask(P, eye):
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]
    ex, ey, ez = eye
    line = ey + .74 - .32 * smooth(.35, .75, x) - (z < .62) * 0  # the forehead's hairline, falling to the temple
    front = smooth(line - .05, line + .06, y)
    side = smooth(ey - .02, ey + .12, y) * (1 - smooth(.45, .62, z))
    back = smooth(ey - .72, ey - .5, y) * (1 - smooth(-.12, .08, z))
    return np.clip(np.maximum(np.maximum(front, side), back), 0, 1)


# ── hair: ribbons that fall from a parting over the skull ────────
def make_hair(V, tri, eye, spec):
    head = np.unique(tri[..., 0])
    P = V[head]
    N = normals(V, tri[..., 0])[head]
    P, N = P[P[:, 1] > eye[1] - 1.9], N[P[:, 1] > eye[1] - 1.9]
    tree = cKDTree(P)
    ex, ey, ez = eye
    length, wave, part = spec['length'], spec.get('wave', .5), spec.get('part', .25)
    # roots: random points on scalp triangles
    T = tri[..., 0]
    ctr = V[T].mean(1)
    area = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1)
    w = area * (scalp_mask(ctr, eye) > .5)
    n = spec.get('ribbons', 3000)
    f = RNG.choice(len(T), n, p=w / w.sum())
    r = np.sqrt(RNG.random(n)); q = RNG.random(n)
    R = (1 - r)[:, None] * V[T[f, 0]] + (r * (1 - q))[:, None] * V[T[f, 1]] + (r * q)[:, None] * V[T[f, 2]]
    top = R[:, 1].max()
    seg = 12
    layer = RNG.random(n) ** .8                       # 0 = under, 1 = over
    side = np.where(R[:, 0] > part, 1.0, -1.0)
    # combed away from the parting, over the skull, then down
    crown = smooth(ey + .25, top, R[:, 1])
    d = np.stack([side * (.5 + .7 * crown), .28 * crown - .5 * (1 - crown), np.where(R[:, 2] > .5, .15, -.5) - .15 * crown], -1)
    d += RNG.normal(0, .07, (n, 3))
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    L = length * (.82 + .25 * RNG.random(n)) * np.where(R[:, 1] < ey, .55, 1.0)
    bottom = spec['ends'] + RNG.normal(0, .06, n)
    step = L / seg
    pts = [R]
    phase = noise(R, 3.0) * 9
    p = R.copy()
    for i in range(seg):
        g = np.clip((i + 1) / 5, 0, 1)
        d = d + g * np.array([0, -1.15, 0]) * (1 - .25 * crown)[:, None]
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        p = p + d * step[:, None]
        # stay outside the head, each layer at its own height
        dist, j = tree.query(p)
        lift = .05 + .13 * layer * smooth(0, 4, i + 1) + .03 * (i / seg)
        h = ((p - P[j]) * N[j]).sum(1)
        push = np.maximum(lift - h, 0) * (dist < .9)
        # and lie on it: loose strands settle back towards their layer
        push = push - np.clip(h - lift, 0, .5) * .38 * (dist < 1.4) * (p[:, 1] > ey - 1.5)
        p = p + N[j] * push[:, None]
        d = d - N[j] * (np.minimum((d * N[j]).sum(1), 0) * (push > 0))[:, None]
        k = i / seg
        p = p + np.stack([np.cos(phase + 5.5 * k), 0 * phase, np.sin(phase + 5.5 * k)], -1) * (.012 + .035 * k) * wave
        # keep the face clear: strands in front are swept behind the cheekbone
        infront = (p[:, 2] > .55) & (p[:, 1] < ey + .62)
        lim = .60 + .10 * smooth(ey + .3, ey - .9, p[:, 1])
        ax = np.abs(p[:, 0])
        p[:, 0] = np.where(infront & (ax < lim), np.sign(np.where(p[:, 0] == 0, side, p[:, 0])) * (ax + .6 * (lim - ax)), p[:, 0])
        p[:, 1] = np.maximum(p[:, 1], bottom)
        pts.append(p.copy())
    C = np.stack(pts, 1)                               # n x seg+1 x 3
    tan = np.gradient(C, axis=1)
    tan /= np.maximum(np.linalg.norm(tan, axis=2, keepdims=True), 1e-9)
    ctrh = np.array([0, ey + .1, .25])
    out = C - ctrh; out[..., 1] *= .4
    out /= np.linalg.norm(out, axis=2, keepdims=True)
    wdir = np.cross(tan, out); wdir /= np.maximum(np.linalg.norm(wdir, axis=2, keepdims=True), 1e-9)
    k = np.linspace(0, 1, seg + 1)
    width = (.036 + .028 * RNG.random(n))[:, None] * (np.interp(k, [0, .12, .75, 1], [.45, 1, .9, .08]))[None]
    A, B = C - wdir * width[..., None], C + wdir * width[..., None]
    pos = np.stack([A, B], 2).reshape(-1, 3)
    nor = out + .35 * np.stack([-wdir, wdir], 2).transpose(2, 0, 1, 3)[0] * 0
    nor = np.repeat(nor[:, :, None], 2, 2) + .45 * np.stack([-wdir, wdir], 2)
    nor = (nor / np.linalg.norm(nor, axis=3, keepdims=True)).reshape(-1, 3)
    uv = np.stack(np.broadcast_arrays(np.stack([RNG.random(n) * .92, RNG.random(n) * 0 + .0], -1)[:, None, None, 0] + np.array([0, .08])[None, None], k[None, :, None]), -1).reshape(-1, 2)
    o = np.arange(n)[:, None] * 2 * (seg + 1) + np.arange(seg)[None] * 2
    o = o.ravel()
    idx = np.concatenate([np.stack([o, o + 1, o + 2], 1), np.stack([o + 1, o + 3, o + 2], 1)])
    return pos, nor, uv, idx


def hair_texture(col, size=512):
    x = np.arange(size) / size
    tone = np.zeros(size)
    for f, a in ((7, .22), (23, .18), (61, .16), (151, .10)):
        tone += a * np.sin(2 * np.pi * f * x + RNG.random() * 6)
    v = np.linspace(0, 1, size)
    g = (1 + .55 * tone)[None] * (np.interp(v, [0, .1, .5, 1], [.55, .85, 1.0, 1.18]))[:, None]
    return (np.clip(np.array(col)[None, None] * g[..., None], 0, 1) * 255).astype(np.uint8)


def eye_texture(col, size=512):
    y, x = np.mgrid[0:size, 0:size] / size * 2 - 1
    r, a = np.hypot(x, y), np.arctan2(y, x)
    c = np.ones((size, size, 3)) * [.86, .84, .82]
    c *= (1 - .35 * smooth(.45, 1, r))[..., None]
    fib = .75 + .25 * np.sin(a * 46 + 3 * np.sin(a * 7)) * smooth(.1, .3, r) + .25 * smooth(.3, .14, r)
    iris = np.array(col)[None, None] * (fib * (1 - .65 * smooth(.32, .41, r)))[..., None] * 1.35
    m = (1 - smooth(.39, .425, r))[..., None]
    c = c * (1 - m) + iris * m
    m = (1 - smooth(.155, .185, r))[..., None]
    c = c * (1 - m) + .02 * m
    return (np.clip(c, 0, 1) * 255).astype(np.uint8)


def knit_texture(col, size=512, rib=64, amp=.10):
    y, x = np.mgrid[0:size, 0:size] / size
    g = 1 + amp * np.sin(2 * np.pi * rib * x) + amp * .5 * np.sin(2 * np.pi * rib * 1.5 * y + 3 * np.sin(2 * np.pi * rib * x))
    g += .04 * RNG.normal(size=(size, size))
    return (np.clip(np.array(col)[None, None] * g[..., None], 0, 1) * 255).astype(np.uint8)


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

    def material(s, name, img, rough, two=False):
        ok, enc = cv2.imencode('.jpg', img[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])
        s.j['images'].append(dict(bufferView=s.view(enc.tobytes()), mimeType='image/jpeg', name=name))
        s.j['textures'].append(dict(source=len(s.j['images']) - 1, sampler=0))
        s.j['materials'].append(dict(name=name, doubleSided=two, pbrMetallicRoughness=dict(
            baseColorTexture=dict(index=len(s.j['textures']) - 1), metallicFactor=0.0, roughnessFactor=rough)))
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
    body = b.tris('body')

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

    # clothes: MakeHuman's own cloth helper, loosened
    tights = b.tris('helper-tights')
    tv = np.unique(tights[..., 0])
    waist, hip = J[names.index('spine04')][1], J[names.index('root')][1]
    neck = J[names.index('neck01')][1]
    C = V.copy()
    n0 = normals(V, tights[..., 0])
    fit = spec['clothes']
    ankle = J[names.index('foot.L')][1]
    hem = hip - .15
    arm = W[:, [i for i, n in enumerate(names) if 'arm' in n]].sum(1)
    up = np.maximum(smooth(hem - .05, hem + .05, V[:, 1]), arm)[:, None]
    C += n0 * (fit['ease_top'] * up + fit['ease_legs'] * (1 - up))
    C = relax(C, tights[..., 0], fit.get('drape', 14), .5, hold=.7 * smooth(neck - .25, neck + .1, V[:, 1]))
    n1 = normals(C, tights[..., 0])
    fold = (noise(C * [1, .35, 1], 5.0) - .5) * .10 * smooth(neck - .2, neck - 1.2, C[:, 1])
    C += n1 * (fold[:, None] + .035)
    knit = G.material('top', knit_texture(fit['top']), .95, True)
    jean = G.material('legs', knit_texture(fit['legs'], rib=170, amp=.06), .9)
    shoe = G.material('shoes', knit_texture(fit['shoes'], rib=20, amp=.02), .6)
    y = V[:, 1]
    # the neckline dips in front; the hem is level; sleeves are always top
    collar = neck + fit.get('collar', .30) - .30 * smooth(.3, 1.2, V[:, 2]) - y
    top_f = np.minimum(np.where(arm > .5, 1.0, y - hem), collar)
    n2 = normals(C, tights[..., 0])
    add('top', C, tights, b.T * 3, W, knit, N=n2, clip=top_f)
    # the hem hangs outside the waistband
    C2 = C - n1 * (.07 * smooth(hem - .3, hem + .1, y))[:, None]
    add('legs', C2, tights, b.T * 3, W, jean, clip=np.minimum(np.where(arm > .3, -1.0, hem + .5 - y), y - ankle))
    add('shoes', C + n1 * .05, tights, b.T * 3, W, shoe, clip=np.where(arm > .3, -1.0, ankle + .12 - y))

    # skin: only what shows
    c3 = V[body[..., 0]].mean(1)
    hand = W[:, [i for i, n in enumerate(names) if any(k in n for k in ('wrist', 'finger', 'metacarpal', 'lowerarm02'))]].sum(1)[body[..., 0]].mean(1)
    show = (c3[:, 1] > neck - np.where(c3[:, 2] > .55, .95, 0.0)) & (np.abs(c3[:, 0]) < 1.05) | (hand > .5)
    skin_m = G.material('skin', paint_skin(b, V, body, spec, eye), .62)
    add('skin', V, body[show], b.T, W, skin_m, N=normals(V, body[..., 0]), morph=mood)
    flat = lambda col: np.full((8, 8, 3), (np.array(col) * 255).astype(np.uint8), np.uint8)
    lash = G.material('lashes', flat(np.array(spec['brow']) * .4), .8, True)
    teeth = G.material('teeth', flat([.50, .46, .42]), .7)
    tong = G.material('tongue', flat([.55, .27, .26]), .5)
    for g in [g for g in b.F if 'eyelashes-2' in g]:
        add('lashes', V, b.tris(g), b.T, W, lash, morph=mood)
    for g in ('helper-upper-teeth', 'helper-lower-teeth'):
        add('teeth', V * [.86, 1, 1] - [0, 0, .10], b.tris(g), b.T, W, teeth, morph=mood)
    add('tongue', V, b.tris('helper-tongue'), b.T, W, tong, morph=mood)
    eyes = G.material('eyes', eye_texture(spec['eyes']), .12)
    for g in ('helper-l-eye', 'helper-r-eye'):
        t = b.tris(g); v = np.unique(t[..., 0]); c = (V[v].max(0) + V[v].min(0)) / 2; r = (V[v].max(0) - V[v].min(0))[1] / 2
        uv = np.zeros((len(V), 2)); d = (V - c) / r
        uv[:, 0], uv[:, 1] = d[:, 0] * .49 + .5, d[:, 1] * .49 + .5
        back = d[:, 2] < 0
        uv[back] = [.99, .5]
        t = t.copy(); t[..., 1] = t[..., 0]
        w = np.zeros_like(W); w[:, names.index('head')] = 1
        add('eyes', V, t, uv, w, eyes)

    p, n, uv, idx = make_hair(V, body, eye, spec['hair_cut'])
    w = np.zeros((len(p), len(names)), np.float32); w[:, names.index('head')] = 1
    parts.append(dict(name='hair', p=p, n=n, uv=uv, i=idx, w=w, m=None, mat=G.material('hair', hair_texture(spec['hair']), .78, True)))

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
