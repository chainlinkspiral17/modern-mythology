"""deep_maya.py: what fills Maya Daigle's room (maya_bedroom, draft 7, 2026-12-25).

The paint tool (tools/splat) shows an image model this set as pale clay: whatever does not read from its shape alone is
invented anew in every angle. So the soft things here are real cloth (a grid with thickness, folds, a hem), the books are
books, the leaves are leaves, and every open door has a room behind it.

A `Bulk` gathers many small parts into ONE mesh (one draw call), each part with its own colour, wound outward by the way it
is made; `emit()` hands it to geometry.make_mesh, so the audits see it. Metres, Z up, every random choice seeded."""
import math
import random
from .geometry import make_mesh, _gen_lathe, _gen_tube, _uv_sphere, _fix_winding, _rot3

WHITE = (0.93, 0.92, 0.88, 1.0); PAPER = (0.92, 0.90, 0.84, 1.0); INK = (0.16, 0.16, 0.20, 1.0)
BRASS = (0.72, 0.60, 0.36, 1.0); STEEL = (0.70, 0.72, 0.74, 1.0); DARK = (0.12, 0.12, 0.14, 1.0)
TEAL = (0.36, 0.72, 0.70, 1.0); BLUSH = (0.94, 0.80, 0.86, 1.0); LAV = (0.66, 0.56, 0.78, 1.0)
NAVY = (0.16, 0.18, 0.28, 1.0); DENIM = (0.30, 0.42, 0.58, 1.0); CREAM = (0.92, 0.88, 0.78, 1.0)
LEAF = (0.34, 0.54, 0.34, 1.0); LEAF2 = (0.46, 0.64, 0.38, 1.0); CLAY = (0.76, 0.48, 0.36, 1.0)
BOOKS = [(0.62, 0.26, 0.24, 1.0), (0.22, 0.30, 0.46, 1.0), (0.86, 0.72, 0.36, 1.0), (0.26, 0.46, 0.42, 1.0), (0.78, 0.76, 0.70, 1.0),
         (0.44, 0.30, 0.50, 1.0), (0.16, 0.17, 0.20, 1.0), (0.82, 0.50, 0.32, 1.0), (0.54, 0.66, 0.74, 1.0), (0.72, 0.56, 0.62, 1.0)]


def tint(c, k):
    return (min(1.0, c[0] * k), min(1.0, c[1] * k), min(1.0, c[2] * k), c[3])


def _norm(a):
    l = math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]) or 1.0
    return (a[0] / l, a[1] / l, a[2] / l)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def smooth01(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def turn(p, c, yaw=0.0, pitch=0.0, roll=0.0):
    return _rot3([p], c, yaw, pitch, roll)[0]


class Bulk:
    """many parts, one mesh. A name may carry a view tag: Bulk("Rug__mb_base")."""

    def __init__(self, name):
        self.name, self.v, self.f, self.c, self.s = name, [], [], [], []

    def raw(self, verts, faces, col, smooth=False):
        """col: one colour, or one for each face"""
        n = len(self.v); self.v += [tuple(p) for p in verts]; self.f += [[i + n for i in f] for f in faces]
        self.c += list(col) if isinstance(col, list) else [col] * len(faces); self.s += [smooth] * len(faces); return self

    def convex(self, verts, faces, col, smooth=False):
        n = float(len(verts)); c = tuple(sum(v[k] for v in verts) / n for k in range(3)); return self.raw(verts, _fix_winding(verts, faces, c), col, smooth)

    # -- hard things
    def box(self, center, size, col, yaw=0.0, pitch=0.0, roll=0.0, cut=0.0, about=None):
        """a box, its edges cut back by `cut`; turned about its own centre, or about `about`"""
        x, y, z = center; a, b, h = (abs(s) / 2 for s in size); cut = min(cut, a * .45, b * .45, h * .45)
        if cut < 1e-4:
            v = [(x + i * a, y + j * b, z + k * h) for k in (-1, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            f = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
        else:
            v, d = [], {}
            for i in (-1, 1):
                for j in (-1, 1):
                    for k in (-1, 1):
                        d[i, j, k, 0] = len(v); v.append((x + i * a, y + j * (b - cut), z + k * (h - cut)))
                        d[i, j, k, 1] = len(v); v.append((x + i * (a - cut), y + j * b, z + k * (h - cut)))
                        d[i, j, k, 2] = len(v); v.append((x + i * (a - cut), y + j * (b - cut), z + k * h))
            f = [[d[i, j, k, 0] for j, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for i in (-1, 1)] + [[d[i, j, k, 1] for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for j in (-1, 1)] + [[d[i, j, k, 2] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k in (-1, 1)]
            f += [[d[i, j, -1, 0], d[i, j, 1, 0], d[i, j, 1, 1], d[i, j, -1, 1]] for i in (-1, 1) for j in (-1, 1)] + [[d[i, -1, k, 0], d[i, 1, k, 0], d[i, 1, k, 2], d[i, -1, k, 2]] for i in (-1, 1) for k in (-1, 1)] + [[d[-1, j, k, 1], d[1, j, k, 1], d[1, j, k, 2], d[-1, j, k, 2]] for j in (-1, 1) for k in (-1, 1)]
            f += [[d[i, j, k, m] for m in range(3)] for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
        if yaw or pitch or roll:
            v = _rot3(v, about or center, yaw, pitch, roll)
        return self.convex(v, f, col)

    def lathe(self, center, profile, col, segments=14, yaw=0.0, pitch=0.0, roll=0.0, loop=False, smooth=True, oval=1.0):
        """profile [(r, z)..] run counter-clockwise in (r, z): bottom, out, up, back in; `oval` squeezes y"""
        v, f = _gen_lathe((0.0, 0.0, 0.0), profile, segments, loop); pts = [(float(r), float(z)) for r, z in profile]
        if not loop:
            pts = pts + [(0.0, pts[-1][1]), (0.0, pts[0][1])]
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) < 0:
            f = [list(reversed(q)) for q in f]
        v = [(p[0] + center[0], p[1] * oval + center[1], p[2] + center[2]) for p in v]
        return self.raw(_rot3(v, center, yaw, pitch, roll) if yaw or pitch or roll else v, f, col, smooth)

    def tube(self, path, radius, col, segments=7, smooth=True):
        v, f = _gen_tube([tuple(p) for p in path], radius, segments); return self.raw(v, f, col, smooth)

    def ball(self, center, r, col, squash=1.0, noise=0.0, seed=0, rings=7, segments=10, smooth=True):
        v, f = _uv_sphere(center, r, rings, segments, squash, noise, seed); return self.raw(v, _fix_winding(v, f, center), col, smooth)

    def prism(self, center, poly, h, col, axis='Z', yaw=0.0, pitch=0.0, roll=0.0):
        """a convex outline [(u, v)..] run along an axis (Z: x,y; X: y,z; Y: x,z)"""
        x, y, z = center; n = len(poly); at = {'Z': lambda u, v, w: (x + u, y + v, z + w), 'X': lambda u, v, w: (x + w, y + u, z + v), 'Y': lambda u, v, w: (x + u, y + w, z + v)}[axis]
        v = [at(u, w, -h / 2) for u, w in poly] + [at(u, w, h / 2) for u, w in poly]; f = [list(range(n)), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
        return self.convex(_rot3(v, center, yaw, pitch, roll) if yaw or pitch or roll else v, f, col)

    # -- soft things
    def soft(self, center, size, col, yaw=0.0, pitch=0.0, roll=0.0, round=0.35, puff=0.0, rings=10, segments=18, wrinkle=0.0, seed=0):
        """a box with rounded edges, its faces swollen by `puff` and wrinkled"""
        e = max(.06, round); a, b, h = (s / 2 for s in size); f = lambda w: math.copysign(abs(math.cos(w)) ** e, math.cos(w)); g = lambda w: math.copysign(abs(math.sin(w)) ** e, math.sin(w)); R = random.Random(seed); q = [R.uniform(0, 6.28) for _ in range(6)]
        def at(x, y, z):
            k = puff * max(0, 1 - (x / a) ** 2) * max(0, 1 - (y / b) ** 2); w = 1 + wrinkle * (math.sin(x * 34 + q[0] + y * 19) + math.sin(y * 41 + q[1] - z * 23) + math.sin(z * 37 + q[2] + x * 21)) / 3
            return (center[0] + x * w, center[1] + y * w, center[2] + z * (1 + k) * w)
        v = [at(0, 0, -h)]
        for i in range(1, rings):
            t = -math.pi / 2 + math.pi * i / rings
            v += [at(a * f(t) * f(-math.pi + 2 * math.pi * j / segments), b * f(t) * g(-math.pi + 2 * math.pi * j / segments), h * g(t)) for j in range(segments)]
        v.append(at(0, 0, h)); top = len(v) - 1; F = [[0, 1 + (j + 1) % segments, 1 + j] for j in range(segments)]
        for i in range(rings - 2):
            p, r = 1 + i * segments, 1 + (i + 1) * segments; F += [[p + j, p + (j + 1) % segments, r + (j + 1) % segments, r + j] for j in range(segments)]
        l = 1 + (rings - 2) * segments; F += [[l + j, l + (j + 1) % segments, top] for j in range(segments)]
        return self.raw(_rot3(v, center, yaw, pitch, roll) if yaw or pitch or roll else v, F, col, True)

    def cloth(self, nu, nv, fn, col, thick=0.010, under=True, flip=False, cfn=None, smooth=True):
        """a sheet of cloth: fn(u, v) over 0..1 gives its outer face; its face looks along du x dv (flip: the other way); the
        inner face lies `thick` behind it (under=False: only the outer face and a hem). cfn(u, v): the colour there"""
        P = [[fn(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)]; N = []
        for i in range(nu + 1):
            row = []
            for j in range(nv + 1):
                a, b, c, d = P[min(i + 1, nu)][j], P[max(i - 1, 0)][j], P[i][min(j + 1, nv)], P[i][max(j - 1, 0)]
                n = _norm(_cross((a[0] - b[0], a[1] - b[1], a[2] - b[2]), (c[0] - d[0], c[1] - d[1], c[2] - d[2]))); row.append(tuple(-k for k in n) if flip else n)
            N.append(row)
        w = nv + 1; m = (nu + 1) * w; v = [p for r in P for p in r] + [tuple(p[k] - n[k] * thick for k in range(3)) for r, s in zip(P, N) for p, n in zip(r, s)]; F, C, S = [], [], []
        for i in range(nu):
            for j in range(nv):
                q = [i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1]; q = q[::-1] if flip else q; c = cfn((i + .5) / nu, (j + .5) / nv) if cfn else col; F.append(q); C.append(c); S.append(smooth)
                if under is True or (callable(under) and under((i + .5) / nu, (j + .5) / nv)):
                    F.append([k + m for k in q[::-1]]); C.append(c); S.append(smooth)
        E = [(i * w, (i + 1) * w) for i in range(nu)] + [(nu * w + j, nu * w + j + 1) for j in range(nv)] + [((i + 1) * w + nv, i * w + nv) for i in range(nu)] + [(j + 1, j) for j in range(nv)]
        for p, q in E:
            p, q = (q, p) if flip else (p, q); F.append([q, p, p + m, q + m]); C.append(tint(col, .9)); S.append(False)
        n = len(self.v); self.v += v; self.f += [[k + n for k in f] for f in F]; self.c += C; self.s += S; return self

    def pillow(self, center, size, col, yaw=0.0, pitch=0.0, roll=0.0, seed=0, pipe=None, dent=0.0, n=16, sag=0.0, cfn=None):
        """a stuffed cushion: fat in the middle, drawn to four ears, creased toward them; pipe: the colour of its cord"""
        a, b, h = (s / 2 for s in size); R = random.Random(seed); q = [R.uniform(0, 6.28) for _ in range(8)]
        def rim(u, v):
            return a * u * (1 - .085 * (1 - v * v)), b * v * (1 - .085 * (1 - u * u))
        def fat(u, v, s):
            t = max(0, (1 - u * u) * (1 - v * v)) ** .42; k = min(1, (abs(u * v)) ** 1.5 * 2.2); cr = .16 * k * math.sin(math.atan2(v, u) * 22 + q[0]) + .05 * math.sin(u * 7 + q[1] + s) * math.sin(v * 6 + q[2])
            return h * t * (1 + cr) - (dent * math.exp(-((u - .1) ** 2 + (v + .05) ** 2) * 5) if s > 0 else 0)
        S = lambda i: math.sin(math.pi / 2 * (2 * i / n - 1)) * .35 + (2 * i / n - 1) * .65
        def at(i, j, s):
            u, v = S(i), S(j); x, y = rim(u, v); return (center[0] + x, center[1] + y, center[2] + s * fat(u, v, s) - sag * u * u * h)
        V, I = [], {}
        for s in (1, -1):
            for i in range(n + 1):
                for j in range(n + 1):
                    if s < 0 and (i in (0, n) or j in (0, n)):
                        I[s, i, j] = I[1, i, j]; continue
                    I[s, i, j] = len(V); V.append(at(i, j, s))
        F, C = [], []
        for i in range(n):
            for j in range(n):
                c = cfn(S(i + .5), S(j + .5)) if cfn else col; F += [[I[1, i, j], I[1, i + 1, j], I[1, i + 1, j + 1], I[1, i, j + 1]], [I[-1, i, j], I[-1, i, j + 1], I[-1, i + 1, j + 1], I[-1, i + 1, j]]]; C += [c, c]
        T = lambda pts: _rot3(pts, center, yaw, pitch, roll) if yaw or pitch or roll else pts
        self.raw(T(V), F, C, True)
        if pipe:
            loop = [(i, 0) for i in range(n)] + [(n, j) for j in range(n)] + [(i, n) for i in range(n, 0, -1)] + [(0, j) for j in range(n, -1, -1)]
            self.tube(T([at(i, j, 1) for i, j in loop]), .0085, pipe, 6)
        return self

    def loft(self, rings, col, smooth=True, caps=True):
        """rings of equally many points, joined one to the next and closed at both ends; turned to face out whatever way they run"""
        n = len(rings[0]); v = [p for r in rings for p in r]; f = [[k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i] for k in range(len(rings) - 1) for i in range(n)]; m = len(f); m0 = v[0]
        e = [list(range(n))[::-1], [len(v) - n + i for i in range(n)]]; vol = 0.0
        for q in f + e:
            a = v[q[0]]
            for i in range(1, len(q) - 1):
                c, d = v[q[i]], v[q[i + 1]]; vol += sum((a[k] - m0[k]) * w for k, w in enumerate(_cross([c[k] - m0[k] for k in range(3)], [d[k] - m0[k] for k in range(3)])))
        if vol < 0:
            f, e = [q[::-1] for q in f], [q[::-1] for q in e]
        self.raw(v, f, col, smooth)
        if caps:
            self.raw(rings[0], [e[0]], col); self.raw(rings[-1], [[i - len(v) + n for i in e[1]]], col)
        return self

    def spin(self, x, y, yaw):
        """turn all that is in it so far about the upright through (x, y)"""
        c, s = math.cos(yaw), math.sin(yaw); self.v = [(x + (p[0] - x) * c - (p[1] - y) * s, y + (p[0] - x) * s + (p[1] - y) * c, p[2]) for p in self.v]; return self

    def emit(self):
        if not self.v:
            return None
        lo, hi = [min(p[k] for p in self.v) for k in range(3)], [max(p[k] for p in self.v) for k in range(3)]; c = tuple((a + b) / 2 for a, b in zip(lo, hi))
        bb = [(x, y, z) for z in (lo[2], hi[2]) for x, y in ((lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1]))]
        o = make_mesh(self.name, bb, [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], self.c[0], center=c)      # recorded as its box
        me = getattr(o, 'data', None)
        if me is None or not hasattr(me, 'from_pydata'):
            return o
        me.clear_geometry(); me.from_pydata(self.v, [], self.f); me.update()
        me.polygons.foreach_set('use_smooth', self.s); at = me.color_attributes.get('Col') or me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
        for p, c in zip(me.polygons, self.c):
            for i in p.loop_indices:
                at.data[i].color = c
        me.color_attributes.active_color_name = 'Col'; return o


# ------------------------------------------------------------------ things made of a few parts
def book(b, x, y, z, t, d, h, col, *, spine='-Y', lean=0.0, flat=False, yaw=0.0):
    """a book: covers a little larger than its pages. Standing with its spine toward `spine` ('-Y', '+X', '-X') from the shelf
    point (x, y): the middle of its spine's foot; flat: (x, y) its middle, `t` its height"""
    cv = .0035
    if flat:
        for dz, s in ((cv / 2, 1), (t - cv / 2, 1)):
            b.box((x, y, z + dz), (h, d, cv), col, yaw=yaw)
        c, s = math.cos(yaw), math.sin(yaw); b.box((x - s * .003, y + c * .003, z + t / 2), (h - .012, d - .010, t - 2 * cv), PAPER, yaw=yaw); b.box((x + s * (d / 2 - .002), y - c * (d / 2 - .002), z + t / 2), (h, .005, t), col, yaw=yaw); return
    ux, uy = {'-Y': (0, 1), '+X': (-1, 0), '-X': (1, 0)}[spine]                       # into the shelf
    sx = lambda a, c, e: (a, c, e) if uy else (c, a, e); at = lambda s, k, e: (x + (s if uy else k * ux), y + (k if uy else s), z + e); piv = (x + (t / 2 if uy else 0) * (1 if lean > 0 else -1), y + (0 if uy else t / 2) * (1 if lean > 0 else -1), z); kw = dict(about=piv, **({'pitch': lean} if uy else {'roll': -lean})) if lean else {}
    b.box(at(0, .003, h / 2), sx(t, .006, h), col, **kw)
    for s in (-1, 1):
        b.box(at(s * (t / 2 - cv / 2), d / 2, h / 2), sx(cv, d, h), tint(col, .94), **kw)
    b.box(at(0, d / 2, h / 2 - .001), sx(t - 2 * cv, d - .014, h - .010), PAPER, **kw)
    if t > .024:
        b.box(at(0, .0005, h * .78), sx(t * .9, .004, h * .09), tint(col, 1.7 if sum(col[:3]) < 1.4 else .6), **kw)


def row_of_books(b, x0, x1, y, z, hmax, seed, *, spine='-Y', fill=1.0, dmax=.21):
    """books side by side from x0 to x1 on a board at z, the last few leaning on the rest"""
    R = random.Random(seed); x = x0; end = x0 + (x1 - x0) * fill; along_x = spine == '-Y'
    while True:
        t = R.choice((.018, .022, .026, .030, .034, .040, .048)); h = min(hmax - .012, R.choice((.175, .19, .20, .21, .225, .24, .26, .28))); d = min(dmax, h * .68)
        if x + t > end:
            break
        rest = end - x - t; out = R.uniform(0, .018); lean = 0.0
        if rest < .12 and fill < .97:
            lean = -(.16 + .10 * R.random()); need = h * math.sin(-lean) + t
            if x + need > x1:
                break
            a = x + h * math.sin(-lean) * .0 + t / 2; book(b, *((a + h * math.sin(-lean), y + out) if along_x else (y + out, a + h * math.sin(-lean))), z, t, d, h, R.choice(BOOKS), spine=spine, lean=lean); break
        book(b, *((x + t / 2, y + out) if along_x else (y + (-out if spine == '+X' else out), x + t / 2)), z, t, d, h, R.choice(BOOKS), spine=spine); x += t + .0015


def pile_of_books(b, x, y, z, n, seed, *, w=.24, d=.17, yaw=0.0, cols=None, thin=1.0):
    R = random.Random(seed); top = z
    for i in range(n):
        t = R.choice((.016, .022, .028, .036)) * thin; k = R.uniform(.82, 1.0); book(b, x + R.uniform(-.012, .012), y + R.uniform(-.010, .010), top, t, d * k, w * k, (cols or BOOKS)[R.randrange(len(cols or BOOKS))], flat=True, yaw=yaw + R.uniform(-.22, .22)); top += t + .0008
    return top


def spiral_notebook(b, x, y, z, col, *, w=.21, l=.27, t=.014, yaw=0.0, fine=False):
    """closed, its wire along the long left edge"""
    c, s = math.cos(yaw), math.sin(yaw); at = lambda u, v, e: (x + u * c - v * s, y + u * s + v * c, z + e)
    b.box(at(0, 0, .0012), (w, l, .0024), tint(col, .8), yaw=yaw); b.box(at(.004, 0, t / 2), (w - .014, l - .008, t - .005), PAPER, yaw=yaw); b.box(at(0, 0, t - .0012), (w, l, .0024), col, yaw=yaw)
    for k in range(12 if fine else 9):
        if not fine:
            b.box(at(-w / 2 + .003, -l / 2 + .02 + k * (l - .04) / 8, t / 2), (.017, .013, t + .005), STEEL, yaw=yaw); continue
        v = -l / 2 + .018 + k * (l - .036) / 11; b.tube([at(-w / 2 + .010 + .012 * math.cos(a), v, t / 2 + (t / 2 + .004) * math.sin(a)) for a in [2 * math.pi * i / 7 for i in range(8)]], .0022, STEEL, 4)


def leaf(b, base, az, up, length, width, col, *, droop=.6, fold=.25, thick=.0035, n=6, heart=False):
    """one leaf from its foot: it goes out toward `az` (radians round Z) and up at `up`, and bends over by `droop`; a midrib fold"""
    ca, sa = math.cos(az), math.sin(az); cum = [(0.0, 0.0)]
    for i in range(n):
        a = up - droop * (i + .5) / n; r, z = cum[-1]; cum.append((r + length / n * math.cos(a), z + length / n * math.sin(a)))
    def at(u, v):
        i = min(n - 1, int(v * n)); f = v * n - i; r = cum[i][0] + (cum[i + 1][0] - cum[i][0]) * f; z = cum[i][1] + (cum[i + 1][1] - cum[i][1]) * f
        w = width / 2 * ((1 - v) ** .55 * (min(1, v * 5 + .55)) * 1.05 if heart else math.sin(math.pi * min(1, .06 + v * .94)) ** .7); s = 2 * u - 1; a = up - droop * v
        lift = fold * abs(s) * w; return (base[0] + (r - math.sin(a) * lift) * ca - s * w * sa, base[1] + (r - math.sin(a) * lift) * sa + s * w * ca, base[2] + z + math.cos(a) * lift)
    return b.cloth(4 if width > .09 else 2, n, at, col, thick=thick, flip=True)


def pot(b, x, y, z, r, h, col, *, saucer=True):
    if saucer:
        b.lathe((x, y, z), [(0, 0), (r * 1.05, 0), (r * 1.22, .018), (r * 1.14, .020), (r * .9, .010), (0, .010)], tint(col, .85), 18); z += .010
    b.lathe((x, y, z), [(0, 0), (r * .72, 0), (r * .96, h * .80), (r * 1.06, h * .80), (r * 1.08, h), (r * .95, h), (r * .92, h * .86), (0, h * .86)], col, 18); b.lathe((x, y, z + h * .84), [(0, 0), (r * .90, 0), (r * .5, .012), (0, .016)], (0.22, 0.16, 0.12, 1.0), 12, smooth=False); return z + h * .86


def sneaker(b, x, y, z, yaw, col, *, left=False, L=.275, tip=0.0):
    """a canvas high-top, its toe toward `yaw`: rubber sole and toe cap, the laced front, the tongue, an open collar"""
    m = -1 if left else 1; ts = [i / 13 for i in range(14)]; half = lambda s: .030 + .017 * math.sin(math.pi * min(1, .12 + s * .92)) + .004 * smooth01((s - .55) / .2) * (1 - smooth01((s - .9) / .1)); bend = lambda s: m * .012 * math.sin(math.pi * s); T = lambda pts: [turn(p, (x, y, z), yaw, tip, 0) for p in pts]; X = lambda s: x + L * (s - .5); end = lambda s: math.sqrt(max(.02, 1 - max(0, (s - .80) / .20) ** 2.4)) * math.sqrt(max(.10, 1 - max(0, (.12 - s) / .12) ** 2.2))
    sole = []
    for zz, k in ((0, .95), (.006, 1.03), (.026, 1.05), (.032, 1.0)):
        sole.append(T([(X(s), y + bend(s) + half(s) * end(s) * k * e, z + zz + .008 * smooth01((s - .8) / .2)) for e, seq in ((-1, ts), (1, ts[::-1])) for s in seq]))
    b.loft(sole, WHITE, smooth=False); H = lambda s: .064 + .092 * (1 - smooth01((s - .30) / .28)) - .020 * smooth01((s - .62) / .38); R = []; S = [.015, .06, .14, .24, .34, .42, .50, .58, .66, .76, .85, .93, .985]
    for s in S:
        h, w = H(s), half(s) * end(s) * .96; hi = smooth01((h - .075) / .05); R.append(T([(X(s) + (0.010 * hi * max(0, math.sin(a)) if s < .1 else 0), y + bend(s) + w * math.copysign(abs(math.cos(a)) ** .62, math.cos(a)) * (1 - .30 * hi * max(0, math.sin(a)) ** .6), z + .026 + h * max(0, math.sin(a)) ** (.85 - .35 * hi)) for a in [math.pi * k / 12 for k in range(13)]]))
    b.loft(R[:10], col); b.loft([[tuple(c + (.0 if j != 2 else .0015) for j, c in enumerate(p)) for p in r] for r in R[8:]], WHITE); c = lambda s, o, u: turn((X(s), y + bend(s) + u, z + .026 + H(s) + o), (x, y, z), yaw, tip, 0)
    b.lathe(c(.20, -.006, 0), [(0, 0), (.030, 0), (.034, .010), (.028, .014), (.024, .004), (0, .004)], tint(col, .8), 16, yaw=yaw, pitch=tip, oval=.78); b.lathe(c(.20, .0, 0), [(0, 0), (.0235, 0), (0, .001)], DARK, 14, yaw=yaw, pitch=tip, oval=.75, smooth=False)
    b.box(c(.345, .012, 0), (.012, .042, .050), tint(col, .85), yaw=yaw, pitch=tip - .35, cut=.004)
    for k in range(5):
        s = .37 + k * .055; b.box(c(s, .002, 0), (.0085, .050 - .004 * k, .009), WHITE, yaw=yaw + (.16 if k % 2 else -.16), pitch=tip + .7 - .10 * k)
    for e in (-1, 1): b.tube([c(.36, .008, e * .005), c(.33, .010, e * .030), c(.36, -.020, e * .046), c(.39, -.004, e * .020)], .0032, WHITE, 5)


def garment(b, hook, face, col, *, w=.46, l=.70, d=.10, seed=0, sleeves=.60, hood=False, wide=1.05, out=.06, trim=None, open_front=False):
    """a top hanging by its neck from `hook` (x, y, z) on a wall that faces `face` (unit x, y): shoulders fall away, the body
    hangs in folds, the sleeves hang down its sides"""
    R = random.Random(seed); nx, ny = face; ax, ay = -ny, nx; q = [R.uniform(0, 6.28) for _ in range(4)]; at = lambda u, o, z: (hook[0] + ax * u + nx * (o + out), hook[1] + ay * u + ny * (o + out), hook[2] + z); rings = []; N = 26
    for k, (z, hw, dp) in enumerate(((0, .055, .05), (-.035, .085, .07), (-.075, w * .36, d * .8), (-.12, w * .47, d), (-.22, w * .46, d), (-.36, w * .46, d * .95), (-.52, w * .47, d * .9), (-l * .85, w * .49 * wide, d * .85), (-l, w * .50 * wide, d * .8))):
        if k > 4 and z < -l * .99 and k < 8:
            continue
        g = smooth01((-z - .08) / .3); rings.append([at(hw * math.copysign(abs(math.cos(t)) ** .75, math.cos(t)) * (1 + .03 * g * math.sin(5 * t + q[0])), dp / 2 * math.copysign(abs(math.sin(t)) ** .7, math.sin(t)) + (.016 * g * (math.sin(9 * t + q[1]) + .6 * math.sin(14 * t + q[2]))) + .02 * g, z + (.012 * math.sin(3 * t + q[3]) if k == 8 else 0)) for t in [2 * math.pi * i / N for i in range(N)]])
    b.loft(rings[::-1], col)
    if trim:
        b.loft([[tuple(p[i] + (at(0, 0, -.035)[i] - at(0, 0, 0)[i]) * k for i in range(3)) for p in rings[-1]] for k in (1, 0)], trim)
    for s in (-1, 1):
        if sleeves:
            pts = [(s * w * .40, .0, -.10), (s * w * .52, .015, -.20), (s * w * .56, .02, -.20 - sleeves * .35), (s * (w * .55 + .01), .025, -.20 - sleeves * .75), (s * w * .54, .02, -.18 - sleeves)]; b.tube([at(*p) for p in pts], .047, tint(col, .93), 10); e = at(*pts[-1]); b.tube([(e[0], e[1], e[2] + .045), (e[0], e[1], e[2] - .008)], .051, trim or tint(col, .85), 10)
    if hood:
        b.loft([[at(hw * math.cos(t), o + dp * math.sin(t), z) for t in [2 * math.pi * i / 16 for i in range(16)]] for z, hw, dp, o in ((-.24, .05, .02, .09), (-.20, .11, .05, .085), (-.12, .13, .07, .075), (-.04, .11, .06, .06), (.0, .05, .03, .05))], tint(col, .88))
        for s in (-1, 1):
            b.tube([at(s * .035, .135, -.16), at(s * .038, .085 + d / 2, -.24), at(s * .042, .06 + d / 2, -.36)], .006, WHITE, 5)
    if open_front:
        b.tube([at(0, .035 + d / 2, -.10), at(.004, .045 + d / 2, -.3), at(0, .05 + d / 2, -l)], .008, tint(col, .6), 5)


def heap(b, x, y, z, col, seed, *, r=.24, h=.12, sq=.8, yaw=0.0):
    """a garment dropped on the floor: a low mound of cloth, its folds running round and over it"""
    R = random.Random(seed); q = [R.uniform(0, 6.28) for _ in range(10)]
    def at(u, v):
        a = 2 * math.pi * u; edge = r * (1 + .16 * math.sin(2 * a + q[0]) + .10 * math.sin(5 * a + q[1]) + .05 * math.sin(9 * a + q[2])); k = v; rr = edge * k
        t = (1 - k ** 2.2) ** .8 * h * (1 + .30 * math.sin(3 * a + q[3] + 5 * k)); f = .022 * math.sin(k * 15 + 2.2 * math.sin(2 * a + q[4]) + q[5]) * min(1, 3 * (1 - k)) + .016 * math.sin(7 * a + 6 * k + q[6]) * min(1, k * 2) * min(1, 4 * (1 - k))
        px, py = rr * math.cos(a), rr * sq * math.sin(a); c, s = math.cos(yaw), math.sin(yaw); return (x + px * c - py * s, y + px * s + py * c, max(z + .006, z + .012 + t + f * (1 if k < .96 else .2)))
    return b.cloth(48, 12, at, col, thick=.006, under=False, flip=True)


# ------------------------------------------------------------------ her bed
class BedTop:
    """the shape bedding takes on a mattress: flat (rumpled) on top, round over the edge, hanging in folds down the sides and
    the foot. at(u, v, lift): u = metres of cloth across from the middle, v = metres along (world y; below `foot` it hangs)"""

    def __init__(self, cx, foot, head, top, half, side=.36, end=.36, sit=None):
        self.cx, self.foot, self.head, self.top, self.half, self.side, self.end, self.sit = cx, foot, head, top, half, side, end, sit; self.creases = []; self.r = .045

    def rumple(self, x, y):
        z = .004 * math.sin(x * 9 + 1.3) * math.sin(y * 7 + .4)
        for x0, y0, x1, y1, h, w in self.creases:
            dx, dy = x1 - x0, y1 - y0; l2 = dx * dx + dy * dy; t = ((x - x0) * dx + (y - y0) * dy) / l2; k = max(0, min(1, t)); wx, wy = x0 + dx * k, y0 + dy * k; bow = .025 * math.sin(math.pi * k + x0 * 9); n = math.sqrt(l2); d = math.hypot(x - wx + dy / n * bow, y - wy - dx / n * bow); z += 1.35 * h * math.exp(-(d / (1.45 * w)) ** 2) * (1 - .55 * abs(2 * k - 1) ** 2)
        if self.sit:
            z -= .020 * math.exp(-((x - self.sit[0]) ** 2 + (y - self.sit[1]) ** 2) / .055)
        return z

    def at(self, u, v, lift=0.0, wave=1.0):
        s = 1 if u >= 0 else -1; du = max(0.0, abs(u) - self.half); dv = max(0.0, self.foot - v); bx, by = s * min(abs(u), self.half), max(v, self.foot); base = self.top + self.rumple(self.cx + bx, by); L = math.hypot(du, dv)
        if L < 1e-6:
            return (self.cx + bx, by, base + lift)
        ex, ey = s * du / L, -dv / L; th = math.atan2(dv, du)
        if du > 0 and dv > 0:
            L *= (self.side * math.cos(th) ** 2 + self.end * math.sin(th) ** 2) / min(self.side / max(math.cos(th), 1e-6), self.end / max(math.sin(th), 1e-6))
        r = self.r + lift; turn_ = min(L / self.r, math.pi / 2); out, down = r * math.sin(turn_), r * (1 - math.cos(turn_)); down += max(0, L - self.r * math.pi / 2); way = -by if dv <= 0 else (-self.foot + th * .34 if du > 0 else -self.foot + math.pi / 2 * .34 + (self.half - abs(bx)))
        k = smooth01((L - .02) / .20) * wave; q = way * 2 * math.pi / .155 + s * .9; out += k * (.017 * math.sin(q + .8 * math.sin(way * 5)) + .007 * math.sin(q * 2.3 + 1) + .012) + .02 * k * L; lat = .010 * k * math.cos(q)
        return (self.cx + bx + ex * out - ey * lat * s, by + ey * out + abs(ex) * lat, base + lift - down + (.006 * math.sin(way * 11) * k if L > .1 else 0))


def bed(name, *, x=0.0, foot=3.41, head=5.31, half=.55, top=.565, wood=(0.52, 0.40, 0.50, 1.0), cover=(0.60, 0.42, 0.72, 1.0), sit=(-.02, 4.26)):
    """Maya's bed, made in a hurry and sat on: a slatted headboard, the violet bedspread over it down to the rails and
    creased where she sits, the sheet turned over it aslant, a knitted blanket across the foot, pillows against the head"""
    b = Bulk(name + '_Frame'); hb = head + .035
    for s in (-1, 1):
        b.box((x + s * (half + .035), hb, .50), (.062, .058, 1.00), wood, cut=.010); b.lathe((x + s * (half + .035), hb, 1.00), [(0, 0), (.036, 0), (.036, .010), (.020, .018), (.034, .040), (.030, .066), (0, .078)], wood, 12); b.box((x + s * (half - .06), foot + .10, .11), (.06, .06, .22), wood, cut=.008)
        b.box((x + s * (half - .03), (foot + head) / 2, .27), (.035, head - foot - .02, .13), wood, cut=.006)
        b.box((x + s * (half - .06), (foot + head) / 2 + .1, .11), (.05, .05, .22), wood, cut=.006)
    b.box((x, foot + .03, .27), (2 * half - .03, .035, .13), wood, cut=.006); b.box((x, (foot + head) / 2, .33), (2 * half - .06, head - foot - .06, .022), tint(wood, .8))
    pts = [(-half - .01, 0.0), (half + .01, 0.0), (half + .01, .07)] + [(half * (1 - i / 6) + .0, .07 + .055 * math.sin(math.pi * i / 12)) for i in range(1, 12)] + [(-half - .01, .07)]
    b.prism((x, hb, .845), pts, .036, wood, 'Y'); b.box((x, hb, .50), (2 * half, .034, .075), wood, cut=.006)
    for k in range(7):
        b.box((x - half + .095 + k * (2 * half - .19) / 6, hb, .69), (.066, .026, .32), tint(wood, .92 if k % 2 else 1.0), cut=.005)
    b.emit()
    b = Bulk(name + '_Mattress'); b.soft((x, (foot + head) / 2, .425), (2 * half, head - foot, .215), (0.92, 0.88, 0.86, 1.0), round=.12, segments=28); b.emit()
    B = BedTop(x, foot, head, top, half, side=.36, end=.345, sit=sit); sx, sy = sit
    B.creases = [(x0 + x, y0, x1 + x, y1, h, w) for x0, y0, x1, y1, h, w in (
        (-.17, 4.08, -.52, 3.66, .030, .026), (.16, 4.08, .50, 3.78, .028, .028), (.02, 3.98, .07, 3.52, .022, .028), (-.24, 4.34, -.55, 4.42, .032, .030), (.24, 4.36, .55, 4.50, .026, .028), (-.32, 3.98, -.14, 3.60, .018, .022),
        (.34, 3.98, .22, 3.62, .020, .024), (-.20, 4.50, -.48, 4.72, .026, .030), (.20, 4.50, .40, 4.74, .026, .030), (-.14, 4.56, .16, 4.52, .026, .032), (-.50, 4.12, -.30, 4.16, .018, .020), (.52, 4.20, .30, 4.20, .020, .022), (-.05, 3.80, .28, 3.44, .016, .020), (-.45, 3.52, -.10, 3.46, .014, .020), (-.52, 4.28, -.22, 4.24, .030, .030), (.18, 4.30, .52, 4.36, .034, .034), (-.08, 4.02, -.30, 3.70, .026, .028), (.10, 4.02, .32, 3.86, .024, .026))]
    A = Bulk(name + '_Sheet'); fitted = BedTop(x, foot, head, top - .012, half, side=.17, end=.1)
    fitted.creases = [(x0 + x, y0, x1 + x, y1, h, w) for x0, y0, x1, y1, h, w in ((-.50, 4.64, -.12, 4.80, .014, .018), (-.42, 4.92, .05, 4.86, .012, .018), (.10, 4.90, .50, 4.99, .012, .016), (-.2, 5.1, .3, 5.06, .010, .018))]
    A.cloth(46, 30, lambda u, v: fitted.at((u * 2 - 1) * (half + .165), 4.52 + v * (head - 4.52 - .01), .002, .5), WHITE, thick=.006, under=False); A.emit()
    slant = lambda u: 4.42 + .20 * (u / half * .5 + .5) + .018 * math.sin(u * 8 + .7)                          # where the turned-over sheet begins
    C = Bulk(name + '_Spread'); W, y0 = half + .36, foot - .345
    band = lambda u, v: LAV if abs(abs(u * 2 - 1) * W - (half - .13)) < .022 or abs(y0 + v * (4.5 - y0) - (foot + .14)) < .022 else (TEAL if abs(abs(u * 2 - 1) * W - (half - .185)) < .011 or abs(y0 + v * (4.5 - y0) - (foot + .195)) < .011 else (tint(cover, .8) if abs(u * 2 - 1) > .975 or v < .015 else cover))
    C.cloth(72, 66, lambda u, v: B.at((u * 2 - 1) * W, y0 + v * (slant((u * 2 - 1) * half) + .13 - y0), .006), cover, thick=.012, under=lambda u, v: abs(u * 2 - 1) * W > half - .02 or y0 + v * (4.5 - y0) < foot + .02, cfn=band); C.emit()
    T = Bulk(name + '_Turndown'); w2 = half + .30
    T.cloth(60, 14, lambda u, v: B.at((u * 2 - 1) * w2, slant((u * 2 - 1) * half) + v * .27, .020 + .034 * math.sin(math.pi * min(1, v * 1.02 + .02)) ** .55 * (1 + .25 * math.sin(u * 17 + 5 * v)) - .012 * smooth01((v - .8) / .2)), WHITE, thick=.012, cfn=lambda u, v: LAV if .05 < v < .12 or .17 < v < .20 else WHITE); T.emit()
    K = Bulk(name + '_Knit_Blanket'); a, c = half + .27, half + .34
    mid = lambda t: 3.80 + .16 * (t - .5) + .020 * math.sin(t * 9); wide = lambda t: .30 - .060 * math.sin(math.pi * t) + .02 * math.sin(t * 13)
    kn = lambda u, v: B.at(-a + u * (a + c), mid(u) + (v * 2 - 1) * wide(u), .030 + .021 * math.sin(v * 2 * math.pi * 3.2 + 1.8 * math.sin(u * 5)) + .005 * math.sin(v * 2 * math.pi * 13), 1.0)
    K.cloth(60, 38, kn, TEAL, thick=.018, cfn=lambda u, v: CREAM if int(u * 26) % 6 == 0 else (tint(TEAL, .74) if int(u * 26) % 6 in (3,) else TEAL), under=lambda u, v: u < .22 or u > .78 or v < .06 or v > .94)
    for e in (0.0, 1.0):
        for k in range(13):
            p = kn(e, (k + .5) / 13); K.lathe((p[0], p[1], p[2] - .075), [(0, 0), (.011, .004), (.009, .05), (.012, .066), (.006, .080), (0, .082)], CREAM, 6)
    K.emit()
    return B


def bed_pillows(name, B, x=0.0, head=5.31, top=.56):
    """two for sleeping against the headboard (one still holds her back), the blush and the teal cushion in front"""
    P = Bulk(name + '_Pillow_Pair'); hem = lambda u, v: LAV if .80 < u < .86 else WHITE
    P.pillow((x - .27, head - .165, top + .205), (.60, .42, .17), WHITE, roll=math.radians(62), yaw=.04, seed=3, dent=.045, cfn=hem, pipe=(0.86, 0.85, 0.82, 1.0)); P.pillow((x + .285, head - .225, top + .125), (.58, .42, .17), WHITE, roll=math.radians(27), yaw=-.10, seed=5, dent=.03, cfn=hem, pipe=(0.86, 0.85, 0.82, 1.0)); P.emit()
    A = Bulk(name + '_ThrowPillow_A'); A.pillow((x - .27, head - .355, top + .165), (.40, .40, .16), BLUSH, roll=math.radians(52), yaw=.16, seed=7, pipe=(0.80, 0.56, 0.66, 1.0), dent=.012); A.emit()
    A = Bulk(name + '_ThrowPillow_B'); A.pillow((x + .27, head - .50, top + .105), (.38, .38, .16), TEAL, roll=math.radians(14), yaw=-.35, seed=9, pipe=CREAM, dent=.015, cfn=lambda u, v: CREAM if abs(abs(u) - .5) < .06 or abs(abs(v) - .5) < .06 else TEAL); A.emit()


# ------------------------------------------------------------------ on the walls
def tapestry(name, wx, y, z, w, h):
    """the mandala cloth on the west wall (x = wx, the room is toward +x): loops over a turned rod, folds falling from the loops,
    a hem, tassels"""
    R = Bulk(name + '_Rod'); top = z + h / 2; rx = wx + .074; R.tube([(rx, y - w / 2 - .09, top + .035), (rx, y + w / 2 + .09, top + .035)], .0165, (0.52, 0.40, 0.28, 1.0), 10)
    for s in (-1, 1):
        R.ball((rx, y + s * (w / 2 + .11), top + .035), .032, (0.52, 0.40, 0.28, 1.0)); R.box((wx + .036, y + s * (w / 2 + .055), top + .030), (.076, .022, .030), (0.36, 0.28, 0.20, 1.0), cut=.004); R.box((wx + .006, y + s * (w / 2 + .055), top + .02), (.012, .05, .11), (0.36, 0.28, 0.20, 1.0), cut=.004)
    R.emit(); T = Bulk(name + '_Cloth'); n = 8; base = (0.22, 0.38, 0.42, 1.0)
    def col(u, v):
        p, q = (u - .5) * w, (v - .5) * h; r, a = math.hypot(p, q), math.atan2(q, p); pet = abs(math.cos(4 * a)); pet2 = abs(math.sin(8 * a))
        if v > .955 or v < .05 or u < .035 or u > .965: return LAV
        if .07 < v < .10 or .905 < v < .935 or .05 < u < .068 or .932 < u < .95: return CREAM
        for k, (cy, cz) in enumerate(((-.58, .36), (.58, .36), (-.58, -.36), (.58, -.36))):
            d, e = math.hypot(p - cy * w / 1.5, q - cz * h / 1.1), math.atan2(q - cz * h / 1.1, p - cy * w / 1.5)
            if d < .030: return (0.96, 0.90, 0.70, 1.0)
            if d < .055 + .035 * abs(math.cos(3 * e)): return (0.82, 0.52, 0.58, 1.0)
        if r < .045: return (0.96, 0.90, 0.70, 1.0)
        if r < .08 + .06 * pet: return (0.82, 0.52, 0.58, 1.0)
        if r < .165: return CREAM
        if r < .19 + .10 * pet: return (0.36, 0.66, 0.66, 1.0)
        if r < .305: return LAV
        if r < .325 + .06 * pet2: return CREAM
        if .395 < r < .415: return (0.82, 0.52, 0.58, 1.0)
        if .415 < r < .44 + .03 * pet2: return LAV
        return base
    fold = lambda u, v: .020 * math.cos(u * 2 * math.pi * n / 1.0 + .5 * math.sin(3 * (1 - v))) * (.35 + .65 * v ** 1.5) + .016 * math.sin(u * 11 + 2.1 * (1 - v)) * (1 - v) ** .5 + .010 * math.sin((u + v * .35) * 23) * (1 - v)
    T.cloth(76, 52, lambda u, v: (wx + .060 + fold(u, v), y - w / 2 + u * w * (1 - .012 * v) + .006 * w * v, top - h + v * h - .020 * v ** 6 * (.5 - .5 * math.cos(u * 2 * math.pi * n + math.pi)) - .012 * (1 - v) * math.sin(u * 7)), base, thick=.008, under=False, cfn=col)
    for k in range(n + 1):
        u = min(.985, max(.015, k / n)); yy = y - w / 2 + u * w; T.cloth(2, 8, lambda s, t, yy=yy: (rx + .0215 * math.sin(math.pi * 2 * t * .82 + .55), yy - .027 + s * .054, top + .035 - .0215 * math.cos(2 * math.pi * t * .82 + .55) - (.03 if t in (0, 1) else 0)), LAV, thick=.004)
    for k in range(19):
        u = (k + .5) / 19; yy = y - w / 2 + u * w; x0 = wx + .058 + fold(u, 0); zz = top - h - .012 * math.sin(u * 7); T.lathe((x0, yy, zz - .072), [(0, 0), (.012, .002), (.010, .045), (.013, .058), (.007, .066), (.007, .078), (0, .078)], CREAM, 6)
    T.emit()


def framed(b, c, w, h, face, *, bar=.032, deep=.030, col=(0.14, 0.13, 0.13, 1.0), mat=.045, pic=None, seed=0, tilt=0.0, into=None):
    """a picture on a wall: four bars, the mat set back in them, and the picture `pic`: a list of (u0, v0, u1, v1, colour, proud)
    in shares of the picture. `face`: '+X', '-X', '+Y', '-Y'. c = its middle ON the wall"""
    n = {'+X': (1, 0), '-X': (-1, 0), '+Y': (0, 1), '-Y': (0, -1)}[face]; a = (-n[1], n[0]); ct, st = math.cos(tilt), math.sin(tilt)
    def slab(u, v, o0, o1, su, sv, k, cut=0.0):
        uu, vv = u * ct - v * st, u * st + v * ct; o = (o0 + o1) / 2; p = (c[0] + a[0] * uu + n[0] * o, c[1] + a[1] * uu + n[1] * o, c[2] + vv); s = (su, o1 - o0, sv) if n[1] else (o1 - o0, su, sv); r = -tilt * a[0] if n[1] else 0; rr = tilt * a[1] if n[0] else 0
        b.box(p, s, k, pitch=r, roll=rr, cut=cut)
    for s in (-1, 1):
        slab(0, s * (h / 2 - bar / 2), .001, deep, w, bar, col, .004); slab(s * (w / 2 - bar / 2), 0, .001, deep, bar, h - 2 * bar, col, .004)
    slab(0, 0, .001, deep * .45, w - 2 * bar + .004, h - 2 * bar + .004, (0.95, 0.94, 0.91, 1.0)); pw, ph = w - 2 * bar - 2 * mat, h - 2 * bar - 2 * mat; o = deep * .45
    b = into or b
    for u0, v0, u1, v1, k, pr in pic or [(0, 0, 1, 1, (0.55, 0.55, 0.54, 1.0), 0)]:
        slab(((u0 + u1) / 2 - .5) * pw, ((v0 + v1) / 2 - .5) * ph, o - .001, o + .0015 + pr, (u1 - u0) * pw, (v1 - v0) * ph, k)


GREY = lambda k: (k, k, k * .98, 1.0)
PHOTOS = [  # her grandfather's black-and-white prints: water and sky, a road and poles, a tree on a rise
    [(0, 0, 1, 1, GREY(.70), 0), (0, 0, 1, .36, GREY(.34), .001), (.12, .30, .62, .42, GREY(.20), .002), (.66, .34, .70, .74, GREY(.16), .003), (.60, .68, .76, .74, GREY(.16), .003)],
    [(0, 0, 1, 1, GREY(.80), 0), (0, 0, 1, .28, GREY(.46), .001), (.40, 0, .56, .28, GREY(.62), .002), (.70, .10, .735, .86, GREY(.18), .003), (.60, .74, .84, .775, GREY(.18), .003), (.18, .20, .20, .54, GREY(.2), .003), (.13, .48, .25, .50, GREY(.2), .003)],
    [(0, 0, 1, 1, GREY(.62), 0), (0, 0, 1, .22, GREY(.28), .001), (.44, .18, .50, .50, GREY(.12), .003), (.28, .44, .68, .72, GREY(.16), .003), (.36, .68, .60, .82, GREY(.18), .003)],
    [(0, 0, 1, 1, GREY(.76), 0), (0, 0, 1, .30, GREY(.40), .001), (.04, .26, .46, .46, GREY(.24), .002), (.10, .44, .34, .60, GREY(.16), .003), (.40, .42, .43, .84, GREY(.14), .003), (.55, .22, .98, .34, GREY(.28), .002), (.62, .66, .74, .80, GREY(.94), .002)]]


def corkboard(name, wx, y, z, w=1.10, h=.80, seed=4):
    """her board, west wall: a wooden frame, photographs, tickets and cards curling off their pins"""
    b = Bulk(name); wood = (0.42, 0.31, 0.24, 1.0); b.box((wx + .013, y, z), (.026, w - .04, h - .04), (0.62, 0.46, 0.30, 1.0))
    for s in (-1, 1):
        b.box((wx + .021, y, z + s * (h / 2 - .02)), (.042, w, .042), wood, cut=.006); b.box((wx + .021, y + s * (w / 2 - .02), z), (.042, .042, h - .084), wood, cut=.006)
    b.emit(); R = random.Random(seed); it = Bulk(name + '_Cards'); k = 0
    cards = [(-.40, .20, .20, .15, 'ph'), (-.16, .23, .13, .17, 'ph'), (.07, .20, .19, .14, 'ph'), (.31, .21, .15, .19, 'card'), (-.42, -.02, .16, .12, 'card'), (-.22, -.03, .17, .13, 'ph'), (.02, -.01, .13, .17, 'ph'), (.22, -.03, .13, .10, 'card'), (.41, -.05, .15, .20, 'ph'),
             (-.40, -.22, .18, .13, 'ph'), (-.17, -.22, .10, .16, 'tick'), (-.03, -.23, .10, .15, 'tick'), (.15, -.21, .19, .14, 'ph'), (.35, -.25, .15, .10, 'card')]
    for (cy, cz, cw, ch, kind) in cards:
        a = R.uniform(-.13, .13); curl = R.uniform(.014, .030); side = R.choice((-1, 1)); q = R.random(); c = {'ph': (0.95, 0.94, 0.91, 1.0), 'card': R.choice(((0.96, 0.95, 0.90, 1.0), (0.98, 0.92, 0.62, 1.0), (0.80, 0.90, 0.92, 1.0))), 'tick': R.choice(((0.90, 0.60, 0.46, 1.0), (0.62, 0.74, 0.86, 1.0)))}[kind]
        def fn(u, v, cy=cy, cz=cz, cw=cw, ch=ch, a=a, curl=curl, side=side):
            p, t = (u - .5) * cw, (v - 1) * ch; o = .006 + curl * (1 - v) ** 2 * (1 + .5 * side * (2 * u - 1)); return (wx + .027 + o, y + cy + p * math.cos(a) - t * math.sin(a), z + cz + ch / 2 + p * math.sin(a) + t * math.cos(a))
        pal = [(0.30, 0.42, 0.52, 1.0), (0.58, 0.40, 0.34, 1.0), (0.34, 0.48, 0.38, 1.0), (0.62, 0.56, 0.70, 1.0), (0.74, 0.62, 0.44, 1.0)]; g, sk = R.sample(pal, 2)
        def cf(u, v, kind=kind, c=c, g=g, sk=sk, q=q):
            if kind == 'ph':
                if not (.09 < u < .91 and .10 < v < .90): return c
                if (u - .35 - .3 * q) ** 2 * 5 + (v - .56) ** 2 * 9 < .16: return (0.86, 0.70, 0.60, 1.0)
                if abs(u - .35 - .3 * q) < .20 and v < .42: return tint(g, .55)
                return tint(sk, 1.35) if v > .5 else g
            if kind == 'card': return INK if (int(v * 12) % 2 == 0 and .12 < u < (.86 if int(v * 6) % 3 else .55) and .1 < v < .84) else c
            return tint(c, .6) if .74 < v < .80 or (v < .3 and int(u * 14) % 2) else c
        it.cloth(12, 12, fn, c, thick=.0035, under=False, cfn=cf); p = fn(.5, .95); it.ball((p[0] + .009, p[1], p[2]), .0105, R.choice(((0.84, 0.22, 0.22, 1.0), (0.96, 0.80, 0.24, 1.0), (0.24, 0.52, 0.78, 1.0), (0.34, 0.68, 0.42, 1.0))), rings=5, segments=8)
    it.tube([(wx + .036, y + w / 2 - .12, z + h / 2 - .01), (wx + .048, y + w / 2 - .115, z + .02), (wx + .046, y + w / 2 - .06, z - .02), (wx + .036, y + w / 2 - .045, z + h / 2 - .01)], .006, (0.82, 0.52, 0.58, 1.0), 5); it.emit()


def round_mirror(name, wx, y, z, r=.34, frame=TEAL):
    """on the east wall (x = wx, the room toward -x): a moulded wooden ring five centimetres deep, the glass set back in it, three
    snapshots stuck in its edge and beads hung over it"""
    f = Bulk(name + 'Frame'); m = 40; prof = [(.0, .0), (.0, .030), (.012, .046), (.034, .050), (.052, .036), (.060, .022), (.060, .0)]; rings = [[(wx - o, y + (r - .012 + k) * math.cos(a), z + (r - .012 + k) * math.sin(a)) for a in [2 * math.pi * i / m for i in range(m)]] for k, o in prof]
    v = [p for q in rings for p in q]; n = len(rings); f.raw(v, [[k * m + i, k * m + (i + 1) % m, ((k + 1) % n) * m + (i + 1) % m, ((k + 1) % n) * m + i][::-1] for k in range(n) for i in range(m)], frame, True); f.emit()
    g = Bulk(name); g.prism((wx - .010, y, z), [(r * math.cos(a), r * math.sin(a)) for a in [2 * math.pi * i / m for i in range(m)]], .016, (0.80, 0.86, 0.92, 1.0), 'X'); g.emit()
    s = Bulk(name + '_Snapshots')
    for a, t, c in ((-.62, .10, (0.58, 0.40, 0.34, 1.0)), (-.93, -.16, (0.34, 0.48, 0.58, 1.0)), (3.72, .2, (0.62, 0.56, 0.70, 1.0)), (.62, -.12, (0.74, 0.62, 0.44, 1.0)), (4.45, -.10, (0.44, 0.56, 0.48, 1.0))):
        cy, cz = y + (r - .035) * math.cos(a), z + (r - .035) * math.sin(a)
        s.cloth(8, 8, lambda u, v, cy=cy, cz=cz, t=t: (wx - .034 - .020 * v, cy + ((u - .5) * .10) * math.cos(t) - ((v - .4) * .13) * math.sin(t), cz + ((u - .5) * .10) * math.sin(t) + ((v - .4) * .13) * math.cos(t)), WHITE, thick=.004, flip=True, cfn=lambda u, v, c=c: WHITE if not (.1 < u < .9 and .2 < v < .92) else (c if v < .6 else tint(c, 1.5)))
    for k in range(4): s.box((wx - .052, y - .12, z + r - .055 - k * .062), (.004, .056, .060), WHITE, cut=.0); s.box((wx - .0555, y - .12, z + r - .055 - k * .062), (.004, .044, .048), ((0.42, 0.50, 0.58, 1.0), (0.56, 0.42, 0.40, 1.0), (0.40, 0.52, 0.46, 1.0), (0.58, 0.50, 0.62, 1.0))[k])
    p0 = (wx - .052, y + .15, z + math.sqrt(max(0, (r + .02) ** 2 - .15 ** 2)))
    for d, n, c in ((.33, 24, (0.86, 0.74, 0.46, 1.0)), (.20, 15, (0.90, 0.88, 0.84, 1.0))):
        w = .040 + .10 * d; loop = lambda t, w=w, d=d: (wx - .056, p0[1] - w * math.cos(math.pi * t) * (1 + .12 * math.sin(math.pi * t)), p0[2] + .012 - d * math.sin(math.pi * t) ** .75); s.tube([loop(i / 30) for i in range(31)], .0055, tint(c, .85), 5)
        for k in range(n):
            s.ball(loop((k + .5) / n), .0105, c, rings=4, segments=6)
    s.emit()


def fairy(name, pts, n, *, sag=.07, seed=0, first=0, col=(1.0, 0.84, 0.60, 1.0)):
    """a string of globe lights from hook to hook, `n` globes to a span"""
    R = random.Random(seed); c = Bulk(name + '_String'); k = first; wire = (0.22, 0.24, 0.24, 1.0)
    for a, b in zip(pts, pts[1:]):
        s = sag * R.uniform(.7, 1.25); at = lambda t: tuple(a[i] + (b[i] - a[i]) * t - (s * 4 * t * (1 - t) if i == 2 else 0) for i in range(3)); c.tube([at(i / 10) for i in range(11)], .0062, wire, 6); c.ball(a, .013, STEEL, rings=4, segments=6)
        for j in range(n):
            p = at((j + .5) / n); c.lathe((p[0], p[1], p[2] - .034), [(0, 0), (.012, 0), (.013, .030), (0, .036)], wire, 8); g = Bulk(name + '_%d' % k); g.ball((p[0], p[1], p[2] - .054), .027, col, rings=7, segments=10); g.emit(); k += 1
    c.ball(pts[-1], .013, STEEL, rings=4, segments=6); c.emit(); return k


def curtain(name, x0, x1, y, top, bottom, col, *, folds=6, seed=0, deep=.040, hem=None):
    """one panel drawn aside, hanging from its rod (the wall is toward +y): gathered at the heading, opening toward the hem"""
    q = random.Random(seed).uniform(0, 6.28); w = x1 - x0; b = Bulk(name)
    def at(u, v):
        k = .45 + .55 * v; a = u * 2 * math.pi * folds + q + .7 * math.sin(v * 3 + u * 4); return (x0 + w * (u + (u - .5) * .10 * v) + .012 * math.cos(a) * k, y - .010 + deep * k * math.sin(a) + .010 * math.sin(a * 2.1 + 1) * v, top - v * (top - bottom) + .010 * math.sin(u * 9) * v)
    b.cloth(folds * 12, 22, at, col, thick=.010, flip=False, cfn=lambda u, v: hem if hem and v > .93 else (tint(col, .9) if v < .045 else col)); b.emit()


# ------------------------------------------------------------------ furniture
def bookcase(name, x0, x1, yb, top, deep, seed, *, wood=(0.56, 0.42, 0.52, 1.0), boards=5):
    """against the north wall (its back at y = yb, open toward -y), packed the way a reader packs one: rows, some leaning, piles
    lying flat on the rows' ends, a box of comics, things in front"""
    b = Bulk(name + '_Case'); t = .024; w = x1 - x0; cx = (x0 + x1) / 2; yf = yb - deep
    for x in (x0 + t / 2, x1 - t / 2):
        b.box((x, yb - deep / 2, top / 2), (t, deep, top), wood, cut=.004)
    b.box((cx, yb - .006, top / 2), (w - .01, .012, top - .01), tint(wood, .72)); b.box((cx, yb - deep / 2 - .008, top - .012), (w + .03, deep + .02, .026), wood, cut=.005); b.box((cx, yf + .02, .035), (w - 2 * t, .02, .07), wood)
    zs = [.075 + k * (top - .10) / boards for k in range(boards)]
    for z in zs:
        b.box((cx, yb - deep / 2 - .002, z), (w - 2 * t, deep - .012, .022), wood, cut=.003)
    b.emit(); s = Bulk(name + '_Books'); a, e = x0 + t + .004, x1 - t - .004; gap = zs[1] - zs[0] - .022; R = random.Random(seed); front = yf + .035
    for k, z in enumerate(zs):
        z += .011
        if k == 0:                                            # big flat things and two card boxes
            comic_box(s, a + .14, yf + .17, z, .24, .27, min(gap - .02, .27), seed, along='Y'); row_of_books(s, a + .29, e - .31, front, z, gap, seed + 1); top_ = pile_of_books(s, e - .15, yf + .16, z, 6, seed + 2, w=.27, d=.20)
        elif k == 1:
            row_of_books(s, a, a + .55, front, z, gap, seed + 3, fill=.95); pile_of_books(s, a + .69, yf + .14, z, 7, seed + 4); row_of_books(s, a + .83, e, front, z, gap, seed + 5)
        elif k == 2:
            row_of_books(s, a, e - .26, front, z, gap, seed + 6, fill=.93); z2 = pile_of_books(s, e - .12, yf + .14, z, 5, seed + 7, w=.21); s.lathe((e - .12, yf + .13, z2), [(0, 0), (.032, 0), (.040, .05), (.030, .085), (.026, .085), (.034, .05), (0, .01)], (0.36, 0.60, 0.66, 1.0), 14)
        elif k == 3:
            pile_of_books(s, a + .13, yf + .14, z, 6, seed + 8, w=.23); row_of_books(s, a + .27, e, front, z, gap, seed + 9, fill=.94)
        else:
            row_of_books(s, a, a + .46, front, z, gap, seed + 10, fill=.96); framed(s, (a + .60, yf + .16, z + .13), .17, .23, '-Y', bar=.018, deep=.02, mat=.012, pic=PHOTOS[2], col=(0.60, 0.50, 0.34, 1.0)); row_of_books(s, a + .71, e, front, z, gap, seed + 11, fill=.97)
    s.emit(); return top


def comic_box(b, x, y, z, w, l, h, seed, *, along='Y', lid=False, col=(0.93, 0.92, 0.89, 1.0)):
    """a white card box for comics, open: bagged comics standing in it with dividers; along: the way the row runs"""
    s = (lambda a, c, e: (a, c, e)) if along == 'Y' else (lambda a, c, e: (c, a, e)); at = (lambda u, v, e: (x + u, y + v, z + e)) if along == 'Y' else (lambda u, v, e: (x + v, y + u, z + e)); t = .008; R = random.Random(seed); d = h * .80
    b.box(at(0, 0, .004), s(w, l, .008), col)
    for k in (-1, 1):
        b.box(at(k * (w / 2 - t / 2), 0, d / 2), s(t, l, d), col); b.box(at(0, k * (l / 2 - t / 2), d / 2), s(w, t, d), tint(col, .96)); b.box(at(0, k * (l / 2 + .001), d * .68), s(w * .36, .003, .030), (0.30, 0.28, 0.26, 1.0))
    if lid:
        b.box(at(0, 0, d + .012), s(w + .018, l + .018, .040), tint(col, .98), cut=.004); return d + .034
    v = -l / 2 + .022
    while v < l / 2 - .030:
        th = R.choice((.006, .008, .010)); tall = h - .012 - R.uniform(0, .018); divider = R.random() < .14; b.box(at(R.uniform(-.004, .004), v, tall / 2 + .009 + (.016 if divider else 0)), s(w - .03, th, tall), WHITE if divider else R.choice(BOOKS), **({'roll': -.07} if along == 'Y' else {'pitch': .07})); v += th + R.uniform(.003, .010)
    return h


def dresser(name, wall, y, *, w=.90, d=.50, h=.84, wood=(0.56, 0.42, 0.52, 1.0), out=(.022, 0.0, .20)):
    """the vanity: against the east wall (x = wall), three drawers toward -x, the top one pulled out with clothes in it"""
    b = Bulk(name + '_Body'); cx = wall - d / 2; xf = wall - d; dk = tint(wood, .80)
    for s in (-1, 1):
        b.box((cx, y + s * (w / 2 - .014), h / 2 + .03), (d - .02, .028, h - .10), wood, cut=.005)
        for x in (xf + .045, wall - .05):
            b.lathe((x, y + s * (w / 2 - .045), 0), [(0, 0), (.018, 0), (.026, .05), (.030, .08), (0, .08)], wood, 10)
    b.box((cx, y, h - .016), (d + .015, w + .035, .032), wood, cut=.009); b.box((cx, y, .09), (d - .02, w - .04, .02), wood); b.box((wall - .012, y, h / 2 + .03), (.012, w - .04, h - .10), dk); b.box((xf + .02, y, .095), (.022, w - .05, .040), wood)
    b.emit(); g = (h - .84) / 3; hs = [(.12, .235 + g), (.365 + g, .215 + g), (.59 + 2 * g, .205 + g)]
    for k, (z, dh) in enumerate(hs):
        q = Bulk('%s_Drawer_%d' % (name, k)); x = xf - out[k]; q.box((x + .004, y, z + dh / 2), (.024, w - .062, dh - .012), tint(wood, .90), cut=.006); q.box((x - .009, y, z + dh / 2), (.006, w - .15, dh - .075), tint(wood, 1.06), cut=.002)
        for s in (-1, 1):
            q.box((x + d / 2 - .02, y + s * (w / 2 - .05), z + dh / 2 - .01), (d - .06, .012, dh - .05), (0.80, 0.72, 0.62, 1.0))
        q.box((x + d / 2 - .02, y, z + .022), (d - .06, w - .10, .010), (0.80, 0.72, 0.62, 1.0)); q.emit(); q = Bulk('%s_Pull_%d' % (name, k))
        for s in (-1, 1):
            q.lathe((x - .010, y + s * w * .25, z + dh / 2), [(0, 0), (.010, 0), (.009, .012), (.020, .022), (.018, .034), (0, .038)], BRASS, 12, pitch=-math.pi / 2)
        q.emit()
    if out[2] < .1: return h
    c = Bulk(name + '_Drawer_Clothes'); z, dh = hs[2]; R = random.Random(8)
    for k, col in enumerate(((0.78, 0.74, 0.80, 1.0), (0.36, 0.60, 0.62, 1.0), (0.88, 0.72, 0.66, 1.0), (0.24, 0.26, 0.36, 1.0), (0.90, 0.86, 0.76, 1.0))):
        c.soft((xf - .095, y - .32 + k * .16, z + dh - .045 + R.uniform(-.008, .012)), (.17, .145, .09), col, round=.42, wrinkle=.07, seed=k, segments=14, rings=8)
    c.cloth(14, 12, lambda u, v: (xf - .13 - .105 * smooth01(v * 2.6) - .012 * math.sin(u * 14) * v, y + .06 + u * .20 + .015 * math.sin(v * 6), z + dh + .010 - .16 * max(0, v - .30) / .7 + .018 * math.sin(math.pi * min(1, v * 2.4)) + .008 * math.sin(u * 19)), (0.82, 0.52, 0.58, 1.0), thick=.010); c.emit(); return h


def dresser_top(name, x, y, z):
    """what stands on it: bottles (Trinket_0..2 are the old names), a jewellery tree, a hairbrush, a box, a framed snapshot, a dish"""
    G = [((0.86, 0.62, 0.72, 1.0), .034, .10), ((0.62, 0.78, 0.86, 1.0), .028, .145), ((0.92, 0.82, 0.42, 1.0), .038, .085)]
    for k, (c, r, h) in enumerate(G):
        b = Bulk('Trinket_%d' % k); px, py = (x + .02, x - .10, x + .06)[k], y - .36 + (0, .085, .13)[k]; b.lathe((px, py, z), [(0, 0), (r, 0), (r * 1.05, .010), (r * 1.05, h * .60), (r * .45, h * .76), (r * .40, h * .82), (0, h * .82)], c, 14); b.lathe((px, py, z + h * .82), [(0, 0), (r * .55, 0), (r * .60, h * .2), (r * .35, h * .28), (0, h * .28)], BRASS, 12); b.emit()
    b = Bulk(name + '_Things'); tx, ty = x + .04, y + .02; iron = (0.24, 0.22, 0.24, 1.0)
    b.lathe((tx, ty, z), [(0, 0), (.065, 0), (.060, .014), (.016, .022), (.0125, .04), (.0125, .33), (.018, .345), (0, .365)], iron, 14); R = random.Random(5)
    for k, (h, l, a) in enumerate(((.150, .125, .6), (.150, .125, 3.74), (.225, .105, 2.17), (.225, .105, 5.31), (.295, .080, .6), (.295, .080, 3.74))):
        tip = (tx + l * math.cos(a), ty + l * math.sin(a), z + h + .040); b.tube([(tx, ty, z + h), (tx + l * .55 * math.cos(a), ty + l * .55 * math.sin(a), z + h + .010), tip], .0090, iron, 8); b.ball(tip, .0145, iron, rings=6, segments=9)
        if k in (1, 2, 5):
            hx, hy, hz = tx + l * .72 * math.cos(a), ty + l * .72 * math.sin(a), z + h + .034; dl = (.0, .115, .150, 0, 0, .185)[k]; c = (None, TEAL, (0.86, 0.74, 0.46, 1.0), None, None, (0.90, 0.88, 0.84, 1.0))[k]; ux, uy = -math.sin(a), math.cos(a); hang = [(hx + ux * .021 * math.cos(q) * (1 + .35 * math.sin(q)), hy + uy * .021 * math.cos(q) * (1 + .35 * math.sin(q)), hz - dl * max(0, math.sin(q)) ** .8) for q in [math.pi * i / 12 for i in range(13)]]
            b.tube(hang, .0062, c, 6); b.lathe((hx, hy, hz - dl - .024), [(0, 0), (.010, .004), (.014, .014), (.006, .026), (0, .028)], c, 8)
        elif k == 0:
            b.tube([(tx + l * .62 * math.cos(a) + .030 * math.cos(q) * -math.sin(a), ty + l * .62 * math.sin(a) + .030 * math.cos(q) * math.cos(a), z + h - .008 + .030 * math.sin(q)) for q in [2 * math.pi * i / 16 for i in range(17)]], .0075, (0.82, 0.52, 0.58, 1.0), 6)
    b.box((x + .09, y + .27, z + .040), (.16, .22, .080), (0.44, 0.28, 0.30, 1.0), cut=.008); b.box((x + .09, y + .27, z + .092), (.17, .23, .024), (0.50, 0.33, 0.34, 1.0), cut=.007); b.box((x + .003, y + .27, z + .072), (.010, .030, .036), BRASS, cut=.002)
    b.soft((x - .12, y + .20, z + .016), (.062, .105, .030), (0.60, 0.44, 0.60, 1.0), round=.5, yaw=.5); b.tube([(x - .145, y + .245, z + .016), (x - .20, y + .335, z + .013)], .011, (0.60, 0.44, 0.60, 1.0), 8)
    b.lathe((x - .11, y - .09, z), [(0, 0), (.040, 0), (.058, .020), (.054, .022), (.036, .006), (0, .006)], (0.90, 0.88, 0.84, 1.0), 16); b.tube([(x - .13, y - .09, z + .020), (x - .105, y - .075, z + .024), (x - .09, y - .10, z + .020), (x - .115, y - .11, z + .022), (x - .13, y - .09, z + .020)], .006, BRASS, 5)
    framed(b, (x + .175, y - .21, z + .115), .17, .22, '-X', bar=.020, deep=.022, mat=.0, col=(0.72, 0.62, 0.44, 1.0), pic=[(0, 0, 1, 1, (0.70, 0.76, 0.80, 1.0), 0), (0, 0, 1, .4, (0.44, 0.52, 0.40, 1.0), .001), (.2, 0, .48, .62, (0.52, 0.36, 0.44, 1.0), .002), (.26, .58, .42, .82, (0.86, 0.68, 0.58, 1.0), .002), (.52, 0, .8, .56, (0.40, 0.46, 0.60, 1.0), .002), (.58, .52, .74, .76, (0.86, 0.68, 0.58, 1.0), .002)]); b.emit()


def nightstand(name, x, y, *, w=.40, d=.40, h=.56, wood=(0.56, 0.42, 0.52, 1.0)):
    """legs, a drawer, an open shelf with books lying in it; it faces -y"""
    b = Bulk(name)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box((x + sx * (w / 2 - .022), y + sy * (d / 2 - .022), (h - .03) / 2), (.036, .036, h - .03), wood, cut=.005)
        b.box((x + sx * (w / 2 - .016), y, h - .10), (.014, d - .06, .15), wood)
    b.box((x, y, h - .014), (w + .02, d + .02, .028), wood, cut=.008); b.box((x, y + d / 2 - .012, h / 2), (w - .05, .012, h - .1), tint(wood, .75)); b.box((x, y, .15), (w - .03, d - .03, .020), wood, cut=.004); b.box((x, y - d / 2 + .016, h - .105), (w - .085, .022, .135), tint(wood, .90), cut=.005); b.box((x, y, h - .185), (w - .06, d - .04, .012), wood); b.emit()
    p = Bulk(name + '_Pull'); p.lathe((x, y - d / 2 + .005, h - .105), [(0, 0), (.009, 0), (.008, .012), (.019, .022), (.017, .032), (0, .036)], BRASS, 12, roll=math.pi / 2); p.emit()
    c = Bulk(name + '_Shelf_Books'); pile_of_books(c, x - .02, y - .02, .160, 5, 21, w=.25, d=.19); c.emit()


def desk(name, x, y, *, w=1.00, d=.60, top=.76, wood=(0.56, 0.42, 0.52, 1.0)):
    """Desk_Top and its turned legs as they were, with a drawer in the apron, back and side boards and a foot rail"""
    b = Bulk(name + '_Top'); b.box((x, y, top - .020), (w, d, .040), wood, cut=.010); b.emit(); b = Bulk(name + '_Apron_F'); dk = tint(wood, .84)
    b.box((x, y - d / 2 + .045, top - .095), (w - .12, .022, .112), wood); b.box((x, y + d / 2 - .045, top - .095), (w - .12, .022, .112), wood)
    for s in (-1, 1):
        b.box((x + s * (w / 2 - .06), y, top - .095), (.022, d - .12, .112), wood); b.box((x + s * .215, y - d / 2 + .032, top - .095), (.36, .014, .084), dk, cut=.004); b.lathe((x + s * .215, y - d / 2 + .026, top - .095), [(0, 0), (.009, 0), (.008, .012), (.019, .020), (.016, .030), (0, .034)], BRASS, 12, roll=math.pi / 2)
    b.box((x, y + d / 2 - .06, .16), (w - .12, .028, .036), wood, cut=.006); b.emit(); b = Bulk(name + '_Leg_Set')
    for i in (-1, 1):
        for j in (-1, 1):
            q = (x + i * (w / 2 - .06), y + j * (d / 2 - .06)); b.lathe((*q, 0), [(0, 0), (.020, 0), (.028, .04), (.020, .09), (.026, .26), (.034, .38), (.022, .47), (.030, .50), (.030, .52), (0, .52)], wood, 12); b.box((*q, .63), (.060, .060, .22), wood, cut=.006)
    b.emit()


def chair(name, x, y, yaw, *, wood=(0.50, 0.38, 0.30, 1.0)):
    """a wooden kitchen chair turned to a desk's use; at yaw 0 the sitter looks toward +y. Returns local(u, v, z) -> world"""
    b = Bulk(name); c, s = math.cos(yaw), math.sin(yaw); L = lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, z); B = lambda u, v, z, su, sv, sz, k=wood, cut=.006, **kw: b.box(L(u, v, z), (su, sv, sz), k, yaw=yaw, cut=cut, **kw)
    b.cloth(10, 10, lambda u, v: L((u - .5) * (.42 - .03 * (1 - v)) , (v - .5) * .40, .462 - .010 * math.sin(math.pi * u) * math.sin(math.pi * v)), tint(wood, 1.12), thick=.028)
    for su in (-1, 1):
        b.tube([L(su * .185, .165, 0), L(su * .170, .150, .44)], .0185, wood, 9); b.tube([L(su * .175, -.200, 0), L(su * .165, -.165, .44), L(su * .165, -.185, .66), L(su * .170, -.235, .885)], .0185, wood, 9); b.ball(L(su * .170, -.237, .89), .023, wood, rings=5, segments=9); b.tube([L(su * .180, .160, .17), L(su * .172, -.185, .17)], .012, wood, 7)
    b.tube([L(-.178, 0, .17), L(.178, 0, .17)], .012, wood, 7); b.tube([L(-.180, .160, .26), L(.180, .160, .26)], .013, wood, 7)
    for z, v, h in ((.565, -.176, .055), (.685, -.190, .055), (.825, -.219, .100)):
        b.cloth(8, 2, lambda u, t, z=z, v=v, h=h: L((u - .5) * .33, v - .030 * math.sin(math.pi * u) + .010 - (t - .5) * h * .2, z + (t - .5) * h + (.018 * math.sin(math.pi * u) if h > .06 and t > .6 else 0)), wood, thick=.018, flip=True)
    b.emit(); return L


def cardigan_on_chair(name, L, col=(0.66, 0.60, 0.72, 1.0)):
    """hung over the chair's back by its shoulders: the back of it behind, the fronts and the ribbed edges in front, the sleeves down the sides"""
    b = Bulk(name); q = lambda a, t: .010 * math.sin(a * 21 + 3 * t) * t + .007 * math.sin(a * 39 + 1) * t
    def body(u, v, back=.50, front=.30):                       # v: from the hem behind, over the rail, to the hem in front
        s = -back + v * (back + front); a = (u - .5) * (.45 + .03 * abs(s)); r = .034
        if s < -r: z, o, k = .905 + s + r, -.250 - .034 - .045 * smooth01(-s / .4), min(1, -s / .25)
        elif s > r: z, o, k = .905 - s + r, -.222 + .030 + .020 * smooth01(s / .3), -min(1, s / .2)
        else: z, o, k = .905 + r * math.cos(s / r * math.pi / 2) * .8, -.237 + r * math.sin(s / r * math.pi / 2), 0
        return L(a, o - q(u, abs(k)) * (1 if k >= 0 else -1) - .012 * abs(k), z - .030 * (abs(2 * u - 1) ** 2.5))
    b.cloth(30, 34, body, col, thick=.011, flip=True, cfn=lambda u, v: tint(col, .82) if v < .055 or v > .945 or (v > .66 and .46 < u < .54) else col)
    for s in (-1, 1):
        b.tube([L(s * .200, -.262, .880), L(s * .245, -.275, .80), L(s * .255, -.285, .66), L(s * .240, -.290, .50), L(s * .248, -.280, .37)], .042, tint(col, .95), 10); b.tube([L(s * .246, -.281, .400), L(s * .248, -.280, .345)], .038, tint(col, .82), 10)
    for k in range(3):
        b.ball(L(.018, -.168, .83 - k * .075), .010, (0.86, 0.84, 0.78, 1.0), rings=4, segments=8)
    b.emit()


def desk_lamp(x, y, z):
    """Lamp_Base, Lamp_Arm, Lamp_Head, Lamp_Bulb: a weighted foot, a jointed arm, a cone shade tipped over the desk"""
    b = Bulk('Lamp_Base'); b.lathe((x, y, z), [(0, 0), (.080, 0), (.080, .012), (.066, .026), (.022, .032), (.018, .05), (0, .05)], DARK, 20); b.emit()
    b = Bulk('Lamp_Arm'); e, h = (x - .055, y, z + .235), (x + .085, y - .02, z + .385); b.tube([(x, y, z + .04), e], .0115, DARK, 9); b.tube([e, h], .0115, DARK, 9); b.ball(e, .021, DARK); b.ball(h, .019, DARK); b.emit(); t = math.radians(150); hx, hy, hz = h
    b = Bulk('Lamp_Head'); b.lathe((hx + .006, hy, hz - .004), [(0, 0), (.022, .0), (.030, .030), (.082, .120), (.078, .121), (.026, .036), (0, .036)], TEAL, 20, pitch=t); b.emit(); b = Bulk('Lamp_Bulb'); c = turn((hx + .006, hy, hz + .072), (hx + .006, hy, hz - .004), 0, t, 0); b.ball(c, .026, (0.98, 0.94, 0.80, 1.0)); b.emit()


def bedside_lamp(name, x, y, z, *, col=BLUSH):
    b = Bulk(name); b.lathe((x, y, z), [(0, 0), (.055, 0), (.055, .012), (.030, .022), (.044, .07), (.046, .11), (.022, .155), (.012, .165), (.012, .20), (0, .20)], (0.62, 0.74, 0.76, 1.0), 18); m = 20; v, f = [], []
    b.lathe((x, y, z + .175), [(.098, 0), (.064, .150), (.060, .150), (.094, .0)], (0.95, 0.88, 0.80, 1.0), m, loop=True); b.ball((x, y, z + .235), .026, (0.99, 0.95, 0.82, 1.0)); b.box((x, y, z + .312), (.122, .010, .008), BRASS); b.box((x, y, z + .312), (.010, .122, .008), BRASS); b.lathe((x, y, z + .300), [(0, 0), (.008, 0), (.010, .022), (0, .030)], BRASS, 8); b.emit()


def box_fan(name, x, y, *, yaw=0.0, s=.52, d=.13, col=(0.80, 0.78, 0.74, 1.0)):
    """the box fan on its two feet: a frame with rounded corners, five blades on a motor, a grille of rings and spokes on both faces, a
    carrying handle, the switch. At yaw 0 it blows toward -y"""
    z0 = .035; cz = z0 + s / 2; T = lambda p: turn(p, (x, y, cz), yaw); b = Bulk(name); r = s * .435; m = 32; ring = []
    sq = lambda a: (lambda c, e: (s / 2 * math.copysign(abs(c) ** .30, c), s / 2 * math.copysign(abs(e) ** .30, e)))(math.cos(a), math.sin(a)); A = [2 * math.pi * i / m for i in range(m)]
    prof = [(lambda a: sq(a), -d / 2), (lambda a: sq(a), d / 2), (lambda a: (r * math.cos(a), r * math.sin(a)), d / 2), (lambda a: (r * math.cos(a), r * math.sin(a)), -d / 2)]; V = [T((x + g(a)[0], y + o, cz + g(a)[1])) for g, o in prof for a in A]
    b.raw(V, [[k * m + i, k * m + (i + 1) % m, ((k + 1) % 4) * m + (i + 1) % m, ((k + 1) % 4) * m + i][::-1] for k in range(4) for i in range(m)], col)
    for e in (-1, 1):
        b.box(T((x + e * s * .36, y, .0175)), (.055, d + .10, .035), tint(col, .7), yaw=yaw, cut=.006)
    b.tube([T((x - .07, y, cz + s / 2 - .005)), T((x - .06, y, cz + s / 2 + .032)), T((x + .06, y, cz + s / 2 + .032)), T((x + .07, y, cz + s / 2 - .005))], .011, tint(col, .7), 8); b.lathe(T((x + s * .40, y - d / 2, cz + s * .40)), [(0, 0), (.024, 0), (.020, .024), (0, .026)], DARK, 12, roll=math.pi / 2, yaw=yaw); b.emit()
    g = Bulk(name + '_Grille'); wire = (0.42, 0.43, 0.46, 1.0)
    for f in (-1, 1):
        for q in (.24, .42, .60, .78, .95):
            g.tube([T((x + r * q * math.cos(a), y + f * (d / 2 - .010), cz + r * q * math.sin(a))) for a in [2 * math.pi * i / 28 for i in range(29)]], .0062, wire, 5)
        for k in range(8):
            a = math.pi * k / 4; g.tube([T((x + r * .16 * math.cos(a), y + f * (d / 2 - .012), cz + r * .16 * math.sin(a))), T((x + r * 1.01 * math.cos(a), y + f * (d / 2 - .012), cz + r * 1.01 * math.sin(a)))], .0068, wire, 5)
        g.lathe(T((x, y + f * (d / 2 - .012), cz)), [(0, -.010), (.040, -.010), (.036, .012), (0, .016)], tint(col, .85), 16, roll=-f * math.pi / 2, yaw=yaw)
    g.lathe(T((x, y + .03, cz)), [(0, 0), (.055, 0), (.055, .06), (0, .06)], DARK, 14, roll=math.pi / 2, yaw=yaw)
    for k in range(5):
        a0 = 2 * math.pi * k / 5; g.cloth(6, 8, lambda u, v, a0=a0: T((x + (.045 + v * (r * .86 - .045)) * math.cos(a0 + (u - .5) * (.75 + .25 * v)), y + (u - .5) * .062 * (1 - .3 * v), cz + (.045 + v * (r * .86 - .045)) * math.sin(a0 + (u - .5) * (.75 + .25 * v)))), (0.62, 0.72, 0.76, 1.0), thick=.007)
    g.emit()


def ceiling_fan(name, x, y, ceil, *, wood=(0.62, 0.50, 0.42, 1.0)):
    """five blades and a frosted dome (Ceiling_Dome keeps the old fixture's name)"""
    b = Bulk(name); br = (0.60, 0.52, 0.38, 1.0); b.lathe((x, y, ceil - .055), [(0, 0), (.045, 0), (.075, .055), (0, .055)], br, 20); b.tube([(x, y, ceil - .16), (x, y, ceil - .05)], .016, br, 10); b.lathe((x, y, ceil - .275), [(0, 0), (.085, 0), (.118, .030), (.118, .085), (.070, .125), (0, .130)], br, 24)
    for k in range(5):
        a = 2 * math.pi * k / 5 + .35; c, s = math.cos(a), math.sin(a); P = lambda r, t, z: (x + r * c - t * s, y + r * s + t * c, ceil + z); b.box(P(.165, 0, -.232), (.13, .040, .012), br, yaw=a, cut=.003)
        hw = lambda v: .052 + .020 * smooth01(v * 1.4); b.cloth(4, 14, lambda u, v: P(.20 + .44 * v, (u - .5) * 2 * hw(v) * (math.sqrt(max(0, 1 - max(0, (v - .86) / .14) ** 2)) * .85 + .15), -.226 + (u - .5) * .040), wood, thick=.013, flip=True)
    b.emit(); d = Bulk('Ceiling_Dome'); d.lathe((x, y, ceil - .385), [(0, 0), (.05, .004), (.095, .030), (.122, .075), (.126, .112), (0, .112)], (0.96, 0.90, 0.72, 1.0), 24); d.emit()


def hamper(name, x, y):
    """woven willow: stakes with the weave going in and out between them, a rolled rim, the lid pushed back by what is in it"""
    b = Bulk(name); col = (0.74, 0.62, 0.44, 1.0); m, n = 48, 26; H = .60; R = lambda t: .205 + .050 * t
    V = [(x + (R(k / n) + .0065 * math.cos(math.pi * k) * math.cos(12 * a) + .002) * math.cos(a), y + (R(k / n) + .0065 * math.cos(math.pi * k) * math.cos(12 * a)) * math.sin(a), .012 + H * k / n) for k in range(n + 1) for a in [2 * math.pi * i / m for i in range(m)]]
    b.raw(V, [[k * m + i, k * m + (i + 1) % m, (k + 1) * m + (i + 1) % m, (k + 1) * m + i] for k in range(n) for i in range(m)], [tint(col, .86 if k % 2 else 1.0) for k in range(n) for i in range(m)]); b.lathe((x, y, H), [(.240, 0), (.272, 0), (.276, .016), (.272, .030), (.240, .030)], tint(col, .85), 40, loop=True); b.lathe((x, y, 0), [(0, 0), (.215, 0), (.222, .012), (.215, .026), (0, .026)], tint(col, .85), 32)
    b.lathe((x, y, H - .03), [(0, 0), (.236, 0), (0, .01)], (0.30, 0.25, 0.20, 1.0), 20)
    for s in (-1, 1):
        b.tube([(x + .268 * math.cos(a), y + s * .0 + .268 * math.sin(a) * 1.0, .46 + .05 * math.sin((a - c) / .35 * math.pi / 2 + math.pi / 2)) for c in ((0.0 if s > 0 else math.pi),) for a in [c - .35 + .7 * i / 8 for i in range(9)]], .012, tint(col, .8), 7)
    b.emit(); c = Bulk(name + '_Clothes')
    for k, (dx, dy, dz, sx, sy, sz, cl) in enumerate(((-.05, .06, .63, .30, .26, .15, (0.80, 0.78, 0.82, 1.0)), (.09, -.05, .64, .24, .28, .14, DENIM), (-.08, -.10, .635, .22, .2, .13, (0.82, 0.52, 0.58, 1.0)))):
        c.soft((x + dx, y + dy, dz), (sx, sy, sz), cl, round=.55, wrinkle=.10, seed=k + 40, yaw=k * .8)
    c.cloth(12, 18, lambda u, v: (x + .10 + .185 * smooth01(v * 2.2) + .012 * math.sin(u * 15 + v * 4), y - .10 + (u - .5) * (.17 - .05 * v) + .02 * math.sin(v * 5), .70 + .025 * math.sin(math.pi * min(1, v * 2)) - .36 * max(0, v - .33) / .67), DENIM, thick=.012, flip=True); c.emit()
    l = Bulk(name + '_Lid'); lx, ly = x - .10, y + .06; l.lathe((lx, ly, .705), [(0, 0), (.262, 0), (.272, .014), (.262, .030), (.18, .044), (0, .050)], tint(col, .92), 36, pitch=-.20, roll=.10)
    for q in (.07, .14, .21):
        l.tube([turn((lx + q * math.cos(a), ly + q * math.sin(a), .705 + .050 - .1 * q), (lx, ly, .705), 0, -.20, .10) for a in [2 * math.pi * i / 24 for i in range(25)]], .008, tint(col, .78), 6)
    l.tube([turn((lx + .035 * math.cos(a), ly, .752 + .030 * math.sin(a)), (lx, ly, .705), 0, -.20, .10) for a in [math.pi * i / 8 for i in range(9)]], .010, tint(col, .75), 7); l.emit()


def backpack(name, x, y, z, yaw, col=(0.20, 0.21, 0.26, 1.0)):
    """her school bag, leaning back on the wall behind it (at yaw 0 its front looks toward +x)"""
    b = Bulk(name); T = lambda u, v, w: turn((x + u, y + v, z + w), (x, y, z), yaw, -.16, 0); tk = dict(yaw=yaw, pitch=-.16); rings = []
    for k, (w, hw, dp, o) in enumerate(((.0, .135, .070, .0), (.03, .155, .086, .0), (.16, .165, .098, .006), (.30, .162, .090, .004), (.39, .145, .076, -.004), (.445, .105, .052, -.014), (.47, .05, .02, -.022))):
        rings.append([T(o + dp * math.copysign(abs(math.sin(a)) ** .6, math.sin(a)), hw * math.copysign(abs(math.cos(a)) ** .6, math.cos(a)), w + .010) for a in [2 * math.pi * i / 22 for i in range(22)]])
    b.loft(rings, col); b.soft(T(.105, 0, .15), (.085, .245, .215), tint(col, 1.2), round=.30, **tk); b.soft(T(.088, 0, .335), (.065, .22, .10), tint(col, 1.12), round=.35, **tk)
    for s in (-1, 1):
        b.soft(T(.0, s * .165, .11), (.11, .055, .17), tint(col, 1.1), round=.4, **tk); b.cloth(3, 16, lambda u, v, s=s: T(-.085 - .035 * math.sin(math.pi * v) if v < .1 else -.02 + .0 * v, s * (.095 + .10 * math.sin(math.pi * v)) + (u - .5) * .050, .44 - .40 * v), tint(col, 1.3), thick=.012)
    b.tube([T(-.03, -.045, .465), T(-.03, -.035, .525), T(-.03, .035, .525), T(-.03, .045, .465)], .0105, tint(col, 1.3), 8); b.tube([T(.153, -.095, .225), T(.158, 0, .243), T(.153, .095, .225)], .0065, STEEL, 6); b.tube([T(.060 + .03 * math.sin(math.pi * i / 12), .148 * math.cos(math.pi * i / 12), .27 + .175 * math.sin(math.pi * i / 12)) for i in range(13)], .0065, STEEL, 6); b.box(T(.160, .06, .19), (.008, .018, .05), (0.82, 0.52, 0.58, 1.0), **tk); b.lathe(T(.158, -.05, .16), [(0, 0), (.020, 0), (.018, .006), (0, .006)], TEAL, 12, pitch=math.pi / 2 - .16, yaw=yaw); b.emit()


def rag_rug(name, x, y, rx, ry, *, fold=None, cols=(TEAL, (0.30, 0.62, 0.62, 1.0), LAV, TEAL, CREAM, (0.44, 0.74, 0.72, 1.0), TEAL, (0.82, 0.52, 0.58, 1.0))):
    """a braided rug: rounds of plait laid from the middle out, each a ridge. fold: the line (world y) past which it is turned back"""
    b = Bulk(name); n = 15; per = 4; m = 72; w = 1.0 / n; V, F, C = [], [], []
    def at(t, a, z):
        px, py = x + rx * t * math.cos(a), y + ry * t * math.sin(a)
        if fold is not None and py > fold - .02:
            d = py - (fold - .02); r = .022
            if d < math.pi * r: return (px, fold - .02 + r * math.sin(d / r), .004 + r - r * math.cos(d / r) + (z - .004) * math.cos(d / r))
            return (px * 1.0 + .02 * math.sin(px * 5), fold - .02 - (d - math.pi * r), .004 + 2 * r - (z - .004) + .010 * math.sin(d * 9 + px * 3) + .006)
        return (px, py, z)
    prof = [(k * w + w * j / per, .0065 + .0155 * math.sin(math.pi * j / per) ** .6) for k in range(n) for j in range(per)] + [(1.0, .004), (.99, .0008)]
    V.append(at(0, 0, .012))
    for t, z in prof[1:]:
        for i in range(m):
            a = 2 * math.pi * i / m; V.append(at(t, a, z + .0035 * math.sin(a * 36 + int(t * n) * 1.7) * (z > .012)))
    for i in range(m):
        F.append([0, 1 + i, 1 + (i + 1) % m]); C.append(cols[0])
    for k in range(len(prof) - 2):
        for i in range(m):
            F.append([1 + k * m + i, 1 + (k + 1) * m + i, 1 + (k + 1) * m + (i + 1) % m, 1 + k * m + (i + 1) % m]); q = min(n - 1, int((k + 1) / per)); c = cols[q % len(cols)]; C.append(tint(c, 1.07 if (i // 2 + q) % 2 else .94))
    b.raw(V, F, C, True)
    if fold is not None:                                       # its underside shows where it is turned back
        b.raw([(p[0], p[1], p[2] - .003) for p in V], [f[::-1] for f in F], [tint(c, .75) for c in C], True)
    b.emit()


def record_player(name, x, y, *, yaw=0.0):
    """Crate, RecordPlayer and what belongs to it: a slatted crate of records, the deck on it with its lid up"""
    b = Bulk('Crate'); w, d, h = .46, .42, .46; col = (0.70, 0.56, 0.40, 1.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box((x + sx * (w / 2 - .018), y + sy * (d / 2 - .018), h / 2), (.036, .036, h), tint(col, .85), cut=.004)
        for k in range(4):
            b.box((x + sx * (w / 2 + .004), y, .060 + k * .115), (.014, d, .080), col, cut=.003)
    for k in range(4):
        b.box((x, y - d / 2 - .004, .060 + k * .115), (w, .014, .080), col, cut=.003) if k < 1 else None; b.box((x, y + d / 2 + .004, .060 + k * .115), (w, .014, .080), col, cut=.003)
    b.box((x, y, .020), (w - .03, d - .03, .016), col); b.box((x, y, h + .009), (w + .05, d + .05, .020), col, cut=.004); b.spin(x, y, yaw).emit()
    s = Bulk('Crate_Slot_Records'); R = random.Random(12); u = -w / 2 + .055
    while u < w / 2 - .05:
        s.box((x + u, y - .015 + R.uniform(-.008, .006), .030 + .155), (.0045, .315, .312), R.choice(BOOKS), pitch=.10 + R.uniform(-.02, .02)); u += R.choice((.009, .012, .016))
    s.spin(x, y, yaw).emit(); z = h + .019; p = Bulk(name); p.box((x, y, z + .050), (.44, .36, .085), (0.48, 0.34, 0.26, 1.0), cut=.008); p.box((x, y, z + .096), (.425, .345, .010), DARK, cut=.002); p.box((x, y + .175, z + .235), (.44, .022, .29), (0.52, 0.38, 0.30, 1.0), roll=-.18, cut=.008)
    for e in (-1, 1):
        p.lathe((x + e * .15, y - .183, z + .045), [(0, 0), (.014, 0), (.012, .016), (0, .018)], BRASS, 10, roll=math.pi / 2); p.box((x + e * .16, y - .15, z + .004), (.05, .04, .012), DARK)
    p.spin(x, y, yaw).emit(); q = Bulk('RecordPlatter'); q.lathe((x - .045, y, z + .100), [(0, 0), (.158, 0), (.158, .012), (0, .012)], (0.34, 0.34, 0.36, 1.0), 32); q.spin(x, y, yaw).emit(); q = Bulk('Record'); q.lathe((x - .045, y, z + .1125), [(0, 0), (.150, 0), (.150, .003), (.10, .0045), (.055, .003), (0, .003)], (0.08, 0.08, 0.09, 1.0), 32); q.spin(x, y, yaw).emit(); q = Bulk('Record_Label'); q.lathe((x - .045, y, z + .1165), [(0, 0), (.050, 0), (.050, .002), (0, .002)], (0.86, 0.62, 0.72, 1.0), 20); q.spin(x, y, yaw).emit()
    q = Bulk('Tonearm'); px, py = x + .165, y + .115; q.lathe((px, py, z + .10), [(0, 0), (.026, 0), (.026, .030), (.014, .040), (0, .040)], STEEL, 14); q.tube([(px + .01, py + .04, z + .135), (px, py, z + .138), (px - .005, py - .12, z + .134), (px - .045, py - .20, z + .126)], .0068, STEEL, 7); q.box((px - .052, py - .212, z + .122), (.020, .034, .016), DARK, yaw=-.4); q.spin(x, y, yaw).emit()


def low_shelf(name, x, y0, y1, *, d=.32, h=.56, wood=(0.62, 0.50, 0.42, 1.0)):
    """two boards and four uprights along the west wall (its back at x), under the tapestry: comics in card boxes, magazines, a basket"""
    b = Bulk(name); cx = x + d / 2; L = y1 - y0
    for y in (y0 + .012, y0 + L / 3, y0 + 2 * L / 3, y1 - .012):
        b.box((cx, y, h / 2), (d, .024, h), wood, cut=.004)
    for z in (.055, h - .012):
        b.box((cx + (.004 if z > .3 else 0), (y0 + y1) / 2, z), (d + (.012 if z > .3 else -.01), L + (.02 if z > .3 else -.03), .024), wood, cut=.005)
    b.box((x + .008, (y0 + y1) / 2, h / 2), (.012, L - .03, h - .03), tint(wood, .75)); b.box((x + d - .03, (y0 + y1) / 2, .022), (.018, L - .05, .044), wood); b.emit(); s = Bulk(name + '_Goods'); z = .067; bay = L / 3
    comic_box(s, x + d / 2 + .005, y0 + bay / 2 - .095, z, .165, .27, .285, 31, along='X'); comic_box(s, x + d / 2 + .005, y0 + bay / 2 + .095, z, .165, .27, .285, 32, along='X')
    row_of_books(s, y0 + bay + .02, y0 + 2 * bay - .02, x + d - .03, z, .40, 33, spine='+X', fill=.90); pile = y0 + 2.5 * bay
    s.lathe((x + d / 2, pile, z), [(0, 0), (.115, 0), (.142, .20), (.150, .205), (.150, .222), (.134, .222), (.128, .05), (0, .02)], (0.70, 0.58, 0.42, 1.0), 26, oval=1.35, smooth=False)
    for k in range(5):
        s.tube([(x + d / 2 + (.118 + .028 * (k + .5) / 5) * math.cos(a), pile + 1.35 * (.118 + .028 * (k + .5) / 5) * math.sin(a), z + .020 + k * .040) for a in [2 * math.pi * i / 24 for i in range(25)]], .010, (0.78, 0.66, 0.48, 1.0), 6)
    s.soft((x + d / 2, pile, z + .215), (.21, .30, .13), (0.82, 0.76, 0.70, 1.0), round=.5, wrinkle=.10, seed=3); s.emit(); return h


# ------------------------------------------------------------------ openings: her door, the closet
def panel_leaf(b, hinge, yaw, w, h, col, *, t=.036, rows=((.20, .62), (.86, .70), (1.66, .24)), cols=2, z0=.012, side=1):
    """a door leaf of raised panels on both faces, its hinge edge at `hinge` (x, y), running from it toward `yaw`"""
    c, s = math.cos(yaw), math.sin(yaw); at = lambda u, o, z: (hinge[0] + u * c - o * s, hinge[1] + u * s + o * c, z); b.box(at(w / 2, 0, z0 + h / 2), (w, t, h), col, yaw=yaw, cut=.003); st = .105 if cols > 1 else .06; pw = (w - st * (cols + 1)) / cols
    for z, ph in rows:
        for k in range(cols):
            u = st + pw / 2 + k * (pw + st)
            for e in (-1, 1):
                b.box(at(u, e * (t / 2 + .002), z0 + z + ph / 2), (pw, .012, ph), tint(col, .86), yaw=yaw); b.box(at(u, e * (t / 2 + .008), z0 + z + ph / 2), (pw - .045, .020, ph - .045), tint(col, 1.03), yaw=yaw, cut=.009)


def casing(b, axis, line, face, a0, a1, top, col, *, w=.080, t=.022):
    """the boards round a doorway on one face of a wall. axis 'X': the wall runs along x at y = line, its face looks toward `face` (+1/-1)"""
    o = line + face * t / 2; P = (lambda a, z: (a, o, z)) if axis == 'X' else (lambda a, z: (o, a, z)); S = (lambda a, z: (a, t, z)) if axis == 'X' else (lambda a, z: (t, a, z)); Q = (lambda a, z: (a, o + face * .006, z)) if axis == 'X' else (lambda a, z: (o + face * .006, a, z))
    for a, s in ((a0, -1), (a1, 1)):
        b.box(P(a + s * w / 2, top / 2), S(w, top), col, cut=.004); b.box(Q(a + s * (w - .012), top / 2), S(.024, top), col, cut=.004); b.box(P(a + s * w / 2, .075), S(w + .010, .15), tint(col, .97), cut=.004)
    b.box(P((a0 + a1) / 2, top + w / 2), S(a1 - a0 + 2 * w + .02, w), col, cut=.004); b.box(Q((a0 + a1) / 2, top + w - .008), S(a1 - a0 + 2 * w + .05, .026), col, cut=.004)


def knob(b, x, y, z, nx, ny, col=BRASS):
    kw = dict(pitch=math.pi / 2, yaw=math.atan2(ny, nx)); b.lathe((x, y, z), [(0, 0), (.032, 0), (.030, .008), (.012, .012), (.012, .034), (.027, .044), (.030, .060), (.020, .074), (0, .078)], col, 16, **kw)


def skirting(b, axis, line, face, a0, a1, col, *, h=.168):
    """a board with a rounded cap and a shoe at the floor"""
    for w, z, s in ((.020, h / 2, h), (.030, h - .008, .022), (.034, .011, .022)):
        o = line + face * w / 2; b.box(((a0 + a1) / 2, o, z) if axis == 'X' else (o, (a0 + a1) / 2, z), (a1 - a0, w, s) if axis == 'X' else (w, a1 - a0, s), col, cut=.003)


def closet(name, wall, y0, y1, *, top=2.05, deep=.64, thick=.20, wall_col=(0.80, 0.76, 0.84, 1.0), leaf=(0.93, 0.91, 0.88, 1.0), trim=(0.90, 0.88, 0.84, 1.0), ceil=2.6):
    """behind the opening y0..y1 in the east wall (its room face at x = wall): the recess, a shelf and a rod with her clothes, boxes
    above, shoes and a suitcase below. Bifold doors: the south pair closed, the north pair folded open into the room"""
    xi = wall + thick; xb = xi + deep; b = Bulk(name + '_Recess'); ym = (y0 + y1) / 2; ya, yb = y0 - .16, y1 + .16
    b.box((xb + .03, ym, ceil / 2), (.06, yb - ya + .12, ceil), wall_col); b.box(((xi + xb) / 2, ya - .03, ceil / 2), (deep, .06, ceil), wall_col); b.box(((xi + xb) / 2, yb + .03, ceil / 2), (deep, .06, ceil), wall_col); b.box(((xi + xb) / 2 - .02, ym, ceil + .03), (deep + .10, yb - ya + .12, .06), wall_col); b.box(((wall + xb) / 2 + .03, ym, -.05), (deep + thick - .06, yb - ya + .12, .10), (0.70, 0.58, 0.42, 1.0))
    for z, s in ((top + .012, (thick - .004, y1 - y0, .024)),):
        b.box((wall + thick / 2, ym, z), s, trim)
    for y in (y0 + .010, y1 - .010):
        b.box((wall + thick / 2, y, top / 2), (thick - .004, .020, top), trim)
    b.box((wall + .10, ym, top - .012), (.036, y1 - y0 - .04, .024), STEEL); casing(b, 'Y', wall, -1, y0, y1, top, trim); skirting(b, 'Y', xb, -1, ya, yb, trim); b.emit()
    d = Bulk(name + '_Bifold'); w = (y1 - y0 - .05) / 4; rows = ((.16, .80), (1.10, .80)); kw = dict(t=.030, rows=rows, cols=1); X = wall + .075; H = top - .045
    panel_leaf(d, (X, y0 + .024), math.pi / 2, w - .004, H, leaf, **kw); panel_leaf(d, (X, y0 + .026 + w), math.pi / 2, w - .004, H, leaf, **kw); a = math.radians(74); py = y1 - .024
    knob(d, X - .016, y0 + .026 + w * 1.35, .98, -1, 0, BRASS)
    q = (X - (w - .004) * math.sin(a), py - .022 - (w - .004) * math.cos(a)); panel_leaf(d, (X, py - .022), math.pi + math.pi / 2 - a, w - .004, H, leaf, **kw); panel_leaf(d, (q[0], q[1] - .036), math.pi / 2 - a + math.radians(-12), w - .004, H, leaf, **kw); d.emit()
    c = Bulk(name + '_Clothes'); R = random.Random(17); zr = 1.70; xr = xi + .30; c.tube([(xr, ya, zr), (xr, yb, zr)], .0165, STEEL, 10); y = ya + .07
    pal = [NAVY, (0.36, 0.60, 0.62, 1.0), (0.80, 0.78, 0.82, 1.0), (0.56, 0.34, 0.40, 1.0), DENIM, (0.88, 0.76, 0.60, 1.0), LAV, (0.30, 0.32, 0.30, 1.0), (0.92, 0.88, 0.86, 1.0), (0.44, 0.52, 0.40, 1.0)]; k = 0
    while y < yb - .05:
        long_ = R.choice((.62, .66, .70, .74, .98, 1.10)); hanging_side(c, xr, y, zr - .055, pal[(k * 3 + R.randrange(3)) % len(pal)], l=long_, w=R.uniform(.37, .43), t=R.uniform(.045, .085), seed=k); y += R.uniform(.066, .105); k += 1
        if k == 9: y += .16
    c.emit(); s = Bulk(name + '_Shelf_Things'); zs = 1.84; s.box((xi + .24, ym, zs), (.44, yb - ya, .024), trim, cut=.004); s.box((xb - .010, ym, zs - .06), (.020, yb - ya, .080), trim)
    comic_box(s, xi + .22, ya + .20, zs + .012, .20, .40, .28, 51, along='X', lid=True); comic_box(s, xi + .23, ya + .43, zs + .012, .20, .40, .28, 52, along='X', lid=True)
    for j, (dy, h, cl) in enumerate(((.72, .10, (0.80, 0.62, 0.52, 1.0)), (.72, .09, (0.62, 0.66, 0.72, 1.0)), (.72, .10, (0.86, 0.82, 0.72, 1.0)))):
        s.soft((xi + .22, ya + dy, zs + .065 + j * .092), (.32, .34, h), cl, round=.28, wrinkle=.05, seed=j)
    s.box((xi + .22, ya + 1.20, zs + .11), (.30, .44, .19), (0.76, 0.62, 0.44, 1.0), cut=.004); s.box((xi + .22, ya + 1.20, zs + .215), (.32, .46, .030), (0.80, 0.67, 0.50, 1.0), cut=.004); s.soft((xi + .24, ya + 1.60, zs + .10), (.30, .24, .17), LAV, round=.45, wrinkle=.09, seed=4)
    s.box((xb - .16, ya + .34, .30), (.24, .56, .56), (0.36, 0.44, 0.50, 1.0), cut=.030); s.box((xb - .285, ya + .34, .30), (.012, .57, .030), (0.24, 0.30, 0.34, 1.0)); s.tube([(xb - .30, ya + .24, .585), (xb - .30, ya + .27, .635), (xb - .30, ya + .41, .635), (xb - .30, ya + .44, .585)], .012, DARK, 7)
    s.box((xb - .18, y1 - .28, .075), (.34, .24, .13), (0.88, 0.60, 0.46, 1.0), cut=.004); s.box((xb - .18, y1 - .28, .150), (.35, .25, .030), (0.82, 0.54, 0.42, 1.0), cut=.004); s.box((xb - .19, y1 - .27, .225), (.33, .22, .11), (0.70, 0.72, 0.74, 1.0), cut=.004)
    sneaker(s, xi + .15, y1 - .62, .001, math.pi + .1, (0.40, 0.34, 0.30, 1.0)); sneaker(s, xi + .16, y1 - .75, .001, math.pi - .06, (0.40, 0.34, 0.30, 1.0), left=True)
    s.emit(); return k


def hanging_side(b, x, y, z, col, *, l=.7, w=.42, t=.06, seed=0):
    """a top or a dress on its hanger, on a rod that runs along y: its shoulders slope to both sides (along x), its edge folds in and out"""
    R = random.Random(seed * 7 + 1); q = [R.uniform(0, 6.28) for _ in range(4)]; N = 18; rings = []
    for v, hw, th in ((0, .05, .7), (.035, w * .24, .9), (.075, w * .42, 1.0), (.12, w * .50, 1.05), (.22, w * .47, 1.0), (.42, w * .45, .95), (.70, w * .47, 1.0), (1.0, w * .52, 1.12)):
        zz = z - (v if v < .2 else .12 + (v - .12) / .88 * (l - .12)); k = min(1, max(0, v - .1) * 2)
        rings.append([(x + hw * math.copysign(abs(math.cos(a)) ** .6, math.cos(a)), y + t / 2 * th * math.copysign(abs(math.sin(a)) ** .7, math.sin(a)) + k * (.012 * math.sin(7 * math.cos(a) * 2 + q[0]) + .008 * math.sin(math.cos(a) * 23 + q[1])), zz + .008 * math.sin(3 * a + q[2]) * k) for a in [2 * math.pi * i / N for i in range(N)]])
    b.loft(rings, col); b.tube([(x, y, z - .012), (x, y, z + .035), (x + .016, y, z + .062), (x + .002, y, z + .082), (x - .018, y, z + .070)], .0045, STEEL, 5)
    for s in (-1, 1):
        b.tube([(x + s * w * .44, y, z - .100), (x + s * w * .52, y + .01, z - .24), (x + s * w * .50, y - .006, z - .24 - min(.34, l * .45))], t * .42, tint(col, .92), 8)


# ------------------------------------------------------------------ plants and small things
def floor_plant(name, x, y, *, stand=.24, seed=2, potcol=(0.42, 0.72, 0.70, 1.0)):
    """a rubber plant on a three-legged stand: a stem that leans, big oval leaves in a rising spiral"""
    b = Bulk(name); w = (0.56, 0.42, 0.32, 1.0)
    for k in range(3):
        a = 2 * math.pi * k / 3 + .5; b.tube([(x + .185 * math.cos(a), y + .185 * math.sin(a), 0), (x + .135 * math.cos(a), y + .135 * math.sin(a), stand + .03)], .0155, w, 8)
    b.lathe((x, y, stand - .012), [(0, 0), (.150, 0), (.156, .012), (.150, .026), (0, .026)], w, 20); z = pot(b, x, y, stand + .014, .135, .22, potcol); R = random.Random(seed); stems = ((0, 0, .60, .10, .04), (.03, .02, .48, -.06, .10), (-.03, .01, .40, -.02, -.12))
    for sx, sy, h, lx, ly in stems:
        pts = [(x + sx + lx * t * t, y + sy + ly * t * t, z + h * t) for t in [i / 6 for i in range(7)]]; b.tube(pts, .0105, (0.40, 0.34, 0.24, 1.0), 7); n = int(h / .062)
        for i in range(n):
            t = .16 + .84 * i / (n - 1); az = i * 2.4 + sx * 40; p = (x + sx + lx * t * t, y + sy + ly * t * t, z + h * t); L = .20 * (1.12 - .45 * t) * R.uniform(.88, 1.1); q = (p[0] + .035 * math.cos(az), p[1] + .035 * math.sin(az), p[2] + .018); b.tube([p, q], .0055, LEAF2, 5); leaf(b, q, az, .55 + .55 * t, L, L * .56, R.choice((LEAF, LEAF2, tint(LEAF, 1.12))), droop=1.0 - .4 * t, fold=.22, thick=.005)
    b.emit()


def trailing_plant(b, x, y, z, *, edge='-Y', seed=5, r=.075, h=.11, col=CREAM, vines=6, fall=.55):
    """a pothos: heart leaves over the pot's rim, and vines that run to the board's edge and hang down from it"""
    s = pot(b, x, y, z, r, h, col); R = random.Random(seed); e = {'-Y': (0, -1), '+X': (1, 0), '-X': (-1, 0)}[edge]; a0 = math.atan2(e[1], e[0])
    for k in range(11):
        az = 2 * math.pi * k / 11 + R.uniform(-.2, .2); p = (x + .03 * math.cos(az), y + .03 * math.sin(az), s); q = (p[0] + .055 * math.cos(az), p[1] + .055 * math.sin(az), s + R.uniform(.05, .10)); b.tube([p, q], .0045, LEAF2, 5); leaf(b, q, az, .5, R.uniform(.085, .115), .085, R.choice((LEAF, LEAF2)), droop=1.3, fold=.2, heart=True)
    for k in range(vines):
        az = a0 + (k - (vines - 1) / 2) * .36; L = fall * R.uniform(.55, 1.1); p = [(x + r * .8 * math.cos(az), y + r * .8 * math.sin(az), s + .015), (x + r * 1.5 * math.cos(az), y + r * 1.5 * math.sin(az), s - .01)]; ox, oy = x + (r + .085) * math.cos(az), y + (r + .085) * math.sin(az)
        p += [(ox + .012 * math.sin(i * 1.3 + k), oy + .014 * math.cos(i * 1.1 + k), s - .04 - L * i / 7) for i in range(8)]; b.tube(p, .0055, LEAF2, 5)
        for i, q in enumerate(p[1:]):
            aa = a0 + (1.0 if i % 2 else -1.0) + R.uniform(-.3, .3); leaf(b, q, aa, -.15, R.uniform(.080, .105), .080, R.choice((LEAF, LEAF2)), droop=.9, fold=.18, heart=True, n=5)


def succulent(b, x, y, z, *, r=.045, seed=1, col=CLAY):
    s = pot(b, x, y, z, r, r * 1.5, col); R = random.Random(seed)
    for ring, (n, up, l) in enumerate(((8, .35, 1.25), (6, .75, 1.05), (4, 1.15, .8))):
        for k in range(n):
            leaf(b, (x, y, s), 2 * math.pi * k / n + ring * .4, up, r * l, r * .55, tint(LEAF2, 1 + .12 * ring), droop=-.5, fold=.35, thick=.006, n=4)


def mug(b, x, y, z, col, *, r=.040, h=.092, yaw=0.0, pens=0, seed=0):
    b.lathe((x, y, z), [(0, 0), (r * .92, 0), (r, .006), (r, h), (r - .005, h), (r - .006, .012), (0, .012)], col, 18); b.tube([(x + math.cos(yaw) * (r - .002 + .026 * math.sin(a)), y + math.sin(yaw) * (r - .002 + .026 * math.sin(a)), z + h * .5 - .030 * math.cos(a)) for a in [math.pi * i / 8 for i in range(9)]], .0065, col, 7); R = random.Random(seed)
    if not pens:
        b.lathe((x, y, z + h * .78), [(0, 0), (r - .007, 0), (0, .001)], (0.34, 0.22, 0.16, 1.0), 14)
    for k in range(pens):
        a = 2 * math.pi * k / pens + .4; c = R.choice(((0.20, 0.28, 0.60, 1.0), (0.92, 0.74, 0.28, 1.0), (0.80, 0.26, 0.28, 1.0), DARK, TEAL)); L = R.uniform(.145, .175); b.tube([(x + .012 * math.cos(a), y + .012 * math.sin(a), z + .014), (x + (.012 + L * .22) * math.cos(a), y + (.012 + L * .22) * math.sin(a), z + .014 + L * .97)], .0050, c, 6)


def papers(b, x, y, z, *, n=6, w=.216, l=.279, seed=0, yaw=0.0, cols=(PAPER, WHITE)):
    """a loose sheaf: sheets askew, the top ones curling at a corner"""
    R = random.Random(seed)
    for k in range(n):
        a = yaw + R.uniform(-.28, .28); dx, dy = R.uniform(-.018, .018), R.uniform(-.018, .018); c, s = math.cos(a), math.sin(a); cu = .016 if k == n - 1 else .003
        b.cloth(5, 6, lambda u, v: (x + dx + (u - .5) * w * c - (v - .5) * l * s, y + dy + (u - .5) * w * s + (v - .5) * l * c, z + .0022 + k * .0024 + cu * max(0, u + v - 1.35) ** 2 * 3), R.choice(cols), thick=.0018, cfn=(lambda u, v: tint(INK, 2.6) if k == n - 1 and .12 < u < .84 and int(v * 6) % 2 else PAPER))


def wall_hooks(name, wx, y, z, w):
    """a board with four pegs on the west wall, and what hangs from it: her dark hoodie, a denim jacket, a canvas bag"""
    b = Bulk(name + '_Board'); b.box((wx + .010, y, z), (.020, w, .085), (0.56, 0.42, 0.52, 1.0), cut=.006); ys = [y - w / 2 + w * (k + .5) / 4 for k in range(4)]
    for q in ys:
        b.tube([(wx + .018, q, z - .010), (wx + .055, q, z - .004), (wx + .072, q, z + .024)], .0095, BRASS, 8); b.ball((wx + .073, q, z + .028), .015, BRASS, rings=5, segments=8)
    b.emit(); h = Bulk(name + '_Hoodie'); garment(h, (wx, ys[0] + .02, z + .012), (1, 0), NAVY, w=.50, l=.70, d=.11, hood=True, seed=2, sleeves=.56, out=.055, trim=tint(NAVY, .75)); h.emit(); h = Bulk(name + '_Jacket'); garment(h, (wx, ys[2] - .01, z + .012), (1, 0), DENIM, w=.44, l=.58, d=.10, seed=5, sleeves=.52, out=.05, open_front=True, trim=tint(DENIM, .8)); h.emit()
    t = Bulk(name + '_Scarf'); q = ys[1] + .055; rose = (0.82, 0.52, 0.58, 1.0)
    for e, l, o in ((-1, .98, .128), (1, .80, .150)):
        t.cloth(8, 26, lambda u, v, e=e, l=l, o=o: (wx + o + .012 * math.sin(u * 13 + v * 5) - .02 * v, q + e * (.012 + .050 * smooth01(v * 3)) + (u - .5) * (.055 + .095 * smooth01(v * 2.4)) + .010 * math.sin(v * 7), z + .016 - v * l), rose, thick=.012, cfn=lambda u, v: CREAM if int(v * 26) % 7 in (3, 4) else rose)
        for k in range(6): p = (wx + o - .02, q + e * .062 + (k / 5 - .5) * .13, z + .016 - l); t.tube([(p[0], p[1], p[2] + .01), (p[0], p[1] + .003, p[2] - .055)], .0065, rose, 5)
    t.emit()
    t = Bulk(name + '_Tote'); q = ys[3] + .015; zb = z - .30
    for s in (-1, 1):
        t.cloth(3, 14, lambda u, v, s=s: (wx + .050 + s * .016 + (u - .5) * .004 + .030 * math.sin(math.pi * v) * (s > 0) * .3, q + math.cos(math.pi * v) * .085 * (1 - .75 * math.sin(math.pi * v)) + (u - .5) * .0, zb + (z + .010 - zb) * math.sin(math.pi * v) + (u - .5) * .030), (0.70, 0.60, 0.46, 1.0), thick=.008)
    t.soft((wx + .062, q, zb - .165), (.105, .32, .37), (0.86, 0.80, 0.66, 1.0), round=.30, wrinkle=.05, seed=6, segments=22, rings=12); t.emit()


def planks(name, x0, x1, y0, y1, through, *, w=.14, z=.0035, seed=6, pine=(0.78, 0.62, 0.38, 1.0), hole=None):
    """pine boards running east-west, 14 cm wide, the row through `through` counted in from the window; joints staggered, a gap round
    each, no two of quite one colour. hole = (x0, x1): what is left out of that one row"""
    b = Bulk(name); R = random.Random(seed); k0 = -int((through - w / 2 - y0) / w) - 1; y = through + k0 * w; third = -k0; i = 0
    while y - w / 2 < y1:
        a, e = max(y0, y - w / 2 + .0022), min(y1, y + w / 2 - .0022); x = x0 - R.uniform(0, 1.3)
        while x < x1 and e - a > .01:
            L = R.uniform(1.3, 2.6); p, q = max(x0, x), min(x1, x + L - .004); c = tint(pine, R.uniform(.86, 1.10)); c = (c[0], c[1] * R.uniform(.97, 1.02), c[2] * R.uniform(.92, 1.06), 1.0); x += L
            for p, q in ((p, min(q, hole[0])), (max(p, hole[1]), q)) if hole and i == third else ((p, q),):
                if q - p > .02: b.box(((p + q) / 2, (a + e) / 2, z - .004), (q - p, e - a, .008), c)
        y += w; i += 1
    b.emit()


def open_notebook(name, x, y, z, *, w=.165, l=.235, cover=(0.30, 0.44, 0.62, 1.0), coil='Spiral_Coil'):
    """the spiral notebook lying open: two leaves of pages that rise to the wire and fall away from it, lines of a fast cramped
    hand (no letters), the last line underlined twice, the wire's rings, a pen across it"""
    b = Bulk(name); b.box((x, y, z + .002), (2 * w + .022, l + .012, .004), cover, cut=.0015); R = random.Random(3); lens = [R.uniform(.55, .92) for _ in range(40)]
    for s in (-1, 1):
        rise = lambda u: .0135 * (1 - .55 * u) - .006 * smooth01((u - .75) / .25) + (.006 * smooth01((.10 - u) / .10) * 0)
        def cf(u, v, s=s):
            if u < .07 or u > .96 or v < .05 or v > .95: return PAPER
            k = int((v - .05) / .90 * 30); on = k % 2 == 0 and u > .10 and u < .12 + .80 * lens[(k + (20 if s > 0 else 0)) % 40]
            if s > 0 and k < 12: on = k in (9, 11) and .10 < u < .52
            return (0.20, 0.22, 0.42, 1.0) if on and int(u * 60) % 7 else PAPER
        b.cloth(18, 60, (lambda u, v, s=s: (x + s * (.010 + u * w), y + (v - .5) * l, z + .004 + rise(u))), PAPER, thick=.006, under=False, flip=s < 0, cfn=cf)
    b.tube([(x + .045, y - .085, z + .0245), (x + .135, y - .030, z + .0185)], .0048, DARK, 8); b.tube([(x + .135, y - .030, z + .0185), (x + .150, y - .021, z + .0175)], .003, BRASS, 6); b.emit(); c = Bulk(coil)
    for k in range(17):
        v = y - l / 2 + .012 + k * (l - .024) / 16; c.tube([(x + .0135 * math.cos(a), v, z + .0125 + .0115 * math.sin(a)) for a in [2 * math.pi * i / 9 for i in range(10)]], .0019, STEEL, 5)
    c.emit()


def wall_shelf(name, wall, y0, y1, z, *, d=.21, wood=(0.56, 0.42, 0.52, 1.0), seed=61):
    """one board on two iron brackets on the east wall (x = wall): books, a small robot of tin, a succulent, a jar"""
    b = Bulk(name); x = wall - d / 2; b.box((x, (y0 + y1) / 2, z), (d, y1 - y0, .026), wood, cut=.005)
    for y in (y0 + .14, y1 - .14):
        b.box((wall - .007, y, z - .10), (.014, .030, .20), IRON_, cut=.003); b.box((x + .01, y, z - .019), (d - .03, .030, .012), IRON_, cut=.003); b.tube([(wall - .012, y, z - .17), (wall - .07, y, z - .10), (wall - d + .035, y, z - .025)], .008, IRON_, 6)
    b.emit(); s = Bulk(name + '_Things'); t = z + .013; row_of_books(s, y0 + .03, y0 + .47, wall - d + .035, t, .27, seed, spine='-X', fill=.90, dmax=.16)
    ry = y0 + .57; tin = (0.60, 0.66, 0.70, 1.0)                  # a wind-up tin robot
    for e in (-1, 1):
        s.box((x, ry + e * .022, t + .025), (.040, .028, .050), tint(tin, .8), cut=.004); s.tube([(x, ry + e * .045, t + .115), (x - .010, ry + e * .062, t + .085), (x - .025, ry + e * .058, t + .062)], .009, tin, 7)
    s.box((x, ry, t + .088), (.052, .078, .076), tin, cut=.007); s.box((x, ry, t + .152), (.046, .050, .046), tint(tin, 1.12), cut=.007); s.box((x - .027, ry, t + .092), (.006, .044, .030), (0.84, 0.30, 0.26, 1.0)); s.tube([(x, ry, t + .172), (x, ry, t + .198)], .005, tin, 6); s.ball((x, ry, t + .202), .009, (0.84, 0.30, 0.26, 1.0), rings=5, segments=7)
    for e in (-1, 1):
        s.ball((x - .024, ry + e * .012, t + .156), .007, DARK, rings=4, segments=6)
    succulent(s, x, y0 + .72, t, r=.042, seed=4); s.lathe((x + .01, y1 - .10, t), [(0, 0), (.040, 0), (.044, .01), (.044, .085), (.030, .105), (.034, .112), (.034, .124), (0, .126)], (0.62, 0.78, 0.80, 1.0), 16); s.emit()


IRON_ = (0.22, 0.21, 0.23, 1.0)
SPACE = [(0, 0, 1, 1, (0.20, 0.22, 0.38, 1.0), 0), (.30, .42, .70, .72, (0.86, 0.60, 0.46, 1.0), .003), (.35, .72, .65, .77, (0.86, 0.60, 0.46, 1.0), .003), (.35, .37, .65, .42, (0.80, 0.52, 0.40, 1.0), .003), (.14, .545, .86, .585, (0.94, 0.86, 0.66, 1.0), .006), (.10, .08, .90, .15, (0.94, 0.90, 0.80, 1.0), .002), (.14, .86, .19, .895, WHITE, .002), (.76, .82, .80, .85, WHITE, .002), (.84, .30, .88, .33, WHITE, .002), (.18, .27, .22, .30, WHITE, .002)]
HERO = [(0, 0, 1, 1, (0.92, 0.80, 0.50, 1.0), 0), (0, 0, 1, .24, (0.36, 0.30, 0.44, 1.0), .001), (.06, .20, .20, .52, (0.44, 0.38, 0.52, 1.0), .002), (.24, .20, .36, .42, (0.40, 0.34, 0.48, 1.0), .002), (.74, .20, .92, .60, (0.44, 0.38, 0.52, 1.0), .002), (.40, .10, .49, .40, (0.30, 0.34, 0.60, 1.0), .005), (.53, .10, .62, .40, (0.30, 0.34, 0.60, 1.0), .005), (.38, .38, .64, .68, (0.72, 0.28, 0.30, 1.0), .005), (.45, .69, .57, .82, (0.84, 0.66, 0.54, 1.0), .005), (.26, .56, .39, .64, (0.72, 0.28, 0.30, 1.0), .004), (.63, .56, .76, .64, (0.72, 0.28, 0.30, 1.0), .004), (.10, .87, .90, .95, (0.72, 0.28, 0.30, 1.0), .002)]


def globe(b, x, y, z, r=.105):
    b.lathe((x, y, z), [(0, 0), (.075, 0), (.070, .014), (.018, .022), (.013, .055), (0, .055)], (0.50, 0.38, 0.30, 1.0), 18); c = (x, y, z + .060 + r); ti = .41
    b.tube([(c[0] + (r + .014) * math.cos(a) * 0, c[1] + (r + .014) * math.cos(a), c[2] + (r + .014) * math.sin(a)) for a in [-math.pi / 2 - ti + math.pi * i / 14 for i in range(15)]], .0068, BRASS, 7); n, m = 14, 22; V, F, C = [], [], []
    for i in range(n + 1):
        for j in range(m):
            p, q = math.pi * i / n, 2 * math.pi * j / m; land = math.sin(3 * q + 1.2 * math.sin(2 * p)) + math.sin(5 * p + q) + .6 * math.sin(7 * q) > .75; k = 1 + (.022 if land else 0); V.append((c[0] + r * k * math.sin(p) * math.cos(q), c[1] + r * k * math.sin(p) * math.sin(q), c[2] + r * k * math.cos(p)))
            if i < n: F.append([i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m]); C.append((0.62, 0.70, 0.46, 1.0) if land else (0.46, 0.66, 0.78, 1.0))
    b.raw(V, F, C, True)


def ceiling_stars(name, ceil, spots, *, col=(0.90, 0.95, 0.72, 1.0)):
    """the glow-in-the-dark stars of somebody's childhood, still stuck to the ceiling: (x, y, radius), each a centimetre thick, five
    points, its middle raised"""
    b = Bulk(name); R = random.Random(2)
    for x, y, r in spots:
        a0 = R.uniform(0, 6.28); n = 10; rim = [(x + (r if i % 2 == 0 else r * .46) * math.cos(a0 + math.pi * i / 5), y + (r if i % 2 == 0 else r * .46) * math.sin(a0 + math.pi * i / 5)) for i in range(n)]
        v = [(*p, ceil) for p in rim] + [(*p, ceil - .007) for p in rim] + [(x, y, ceil - .020)]; b.raw(v, _fix_winding(v, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [[n + i, n + (i + 1) % n, 2 * n] for i in range(n)], (x, y, ceil - .005)), col)
    b.emit()


def star_spots(x0, x1, y0, y1, step, seed, keep=()):
    """all over the ceiling, about one to every `step` metres each way, none in a row; keep = (x, y, r) to stay clear of"""
    R = random.Random(seed); out = []; n, m = int((x1 - x0) / step + .5), int((y1 - y0) / step + .5); u, v = (x1 - x0) / n, (y1 - y0) / m
    for i in range(n):
        for j in range(m):
            x, y, r = x0 + u * (i + R.uniform(.18, .82)), y0 + v * (j + R.uniform(.18, .82)), R.choice((.036, .046, .056, .072))
            if all(math.hypot(x - a, y - b) > c + r for a, b, c in keep): out.append((x, y, r))
    return out


def hall_table(name, x, y, *, w=.78, d=.25, h=.76, wood=(0.40, 0.30, 0.22, 1.0)):
    """the narrow table in the upstairs hall, its back to the south wall (y = that wall's face): a drawer, turned legs, a lamp, a bowl, the post"""
    b = Bulk(name); cy = y + d / 2
    for s in (-1, 1):
        for q in (y + .03, y + d - .03):
            b.lathe((x + s * (w / 2 - .035), q, 0), [(0, 0), (.015, 0), (.024, .05), (.018, .10), (.026, .30), (.020, .50), (.026, h - .14), (0, h - .14)], wood, 10)
    b.box((x, cy, h - .080), (w - .03, d - .03, .12), wood, cut=.004); b.box((x, y + d - .010, h - .082), (w * .5, .016, .085), tint(wood, 1.25), cut=.004); b.lathe((x, y + d - .004, h - .082), [(0, 0), (.008, 0), (.018, .016), (.014, .026), (0, .030)], BRASS, 10, roll=-math.pi / 2); b.box((x, cy, h - .012), (w + .03, d + .02, .024), wood, cut=.006); b.box((x, cy, .17), (w - .10, d - .06, .018), wood, cut=.004); b.emit()
    b = Bulk(name + '_Things'); lx = x - w / 2 + .14; b.lathe((lx, cy, h), [(0, 0), (.055, 0), (.050, .014), (.020, .030), (.040, .10), (.036, .16), (.014, .20), (.012, .25), (0, .25)], (0.80, 0.76, 0.66, 1.0), 16); b.lathe((lx, cy, h + .22), [(.125, 0), (.080, .18), (.075, .18), (.120, 0)], (0.94, 0.88, 0.74, 1.0), 20, loop=True); b.ball((lx, cy, h + .30), .028, (0.99, 0.94, 0.80, 1.0)); b.box((lx, cy, h + .385), (.155, .010, .010), BRASS); b.box((lx, cy, h + .385), (.010, .155, .010), BRASS)
    b.lathe((x + .12, cy, h), [(0, 0), (.040, 0), (.085, .045), (.080, .048), (.036, .010), (0, .010)], (0.56, 0.66, 0.68, 1.0), 20); b.box((x + .29, cy + .01, h + .012), (.15, .10, .024), PAPER, yaw=.25, cut=.002); b.box((x + .28, cy + .005, h + .028), (.16, .11, .004), WHITE, yaw=-.1); b.box((x - .04, cy, .179 + .055), (.30, .16, .11), (0.70, 0.58, 0.42, 1.0), cut=.012); b.emit()


def laundry_basket(name, x, y, z0=.006, *, yaw=0.0):
    """an oval willow basket of folded towels, on its way to the closet"""
    b = Bulk(name); col = (0.76, 0.64, 0.46, 1.0); m, n = 26, 9
    for k in range(n):
        q = .165 + .050 * k / n; b.lathe((x, y, z0 + .030 * k), [(q - .014, 0), (q + .006, .002), (q + .012, .015), (q + .006, .028), (q - .014, .030)], tint(col, .88 if k % 2 else 1.0), m, loop=True, oval=.70)
    b.lathe((x, y, z0), [(0, 0), (.165, 0), (.165, .014), (0, .014)], tint(col, .8), 28, oval=.70); b.lathe((x, y, z0 + .270), [(.196, 0), (.232, 0), (.236, .014), (.230, .028), (.196, .028)], tint(col, .82), m, loop=True, oval=.72)
    for s in (-1, 1): b.tube([(x + s * (.222 + .02 * math.sin(a)), y + .085 * math.cos(a), z0 + .285 + .065 * math.sin(a)) for a in [math.pi * i / 10 for i in range(11)]], .012, tint(col, .8), 7)
    for k, (dx, dz, c, w) in enumerate(((-.085, .22, (0.78, 0.84, 0.86, 1.0), .165), (.085, .215, (0.90, 0.86, 0.80, 1.0), .165), (-.080, .295, (0.86, 0.72, 0.72, 1.0), .160), (.080, .290, (0.70, 0.78, 0.70, 1.0), .155), (-.02, .362, (0.92, 0.90, 0.86, 1.0), .19))): b.soft((x + dx, y, z0 + dz), (w, .235, .070), c, round=.26, wrinkle=.03, seed=k, yaw=.06 * (k - 2))
    b.emit()


def headphones_on_peg(name, wall, y, z, col=(0.20, 0.21, 0.26, 1.0)):
    """the big headphones that go with the record player, over a peg on the east wall: a padded band, two cushioned cups, the coiled lead"""
    b = Bulk(name); X = wall - .058; b.lathe((wall - .001, y, z), [(0, 0), (.024, 0), (.022, .010), (.013, .014), (.013, .082), (.022, .088), (.020, .100), (0, .102)], BRASS, 14, pitch=-math.pi / 2); r = .088; zc = z - r + .006; arc = [math.pi * i / 18 for i in range(19)]
    b.tube([(X, y + r * math.cos(a), zc + r * math.sin(a)) for a in arc], .0155, col, 9); b.tube([(X, y + (r - .012) * math.cos(a), zc + (r - .012) * math.sin(a)) for a in arc[4:-4]], .0190, tint(col, 1.7), 9)
    for e in (-1, 1):
        b.tube([(X, y + e * r, zc + .004), (X, y + e * (r + .010), zc - .040), (X, y + e * (r + .004), zc - .075)], .0095, STEEL, 8); c = (X, y + e * (r - .012), zc - .078)
        b.lathe(c, [(0, 0), (.044, 0), (.047, .006), (.047, .022), (.036, .032), (0, .034)], col, 22, roll=-e * math.pi / 2); b.lathe(c, [(0, -.026), (.030, -.026), (.046, -.020), (.049, -.010), (.045, .0), (0, .0)], tint(col, 1.8), 22, roll=-e * math.pi / 2); b.lathe((c[0], c[1] + e * .034, c[2]), [(0, 0), (.020, 0), (.018, .004), (0, .004)], TEAL, 16, roll=-e * math.pi / 2)
    c = (X, y - r - .012, zc - .124); b.tube([(c[0] + .013 * math.cos(k * 1.05), c[1] + .013 * math.sin(k * 1.05), c[2] - k * .0050) for k in range(46)], .0045, col, 5); b.tube([(c[0], c[1], c[2] + .02), (c[0] + .013, c[1], c[2])], .0045, col, 5); b.tube([(c[0], c[1], c[2] - .228), (c[0], c[1], c[2] - .27)], .006, STEEL, 6); b.emit()


def calendar(b, c, face, w=.27, h=.44, pic=None):
    """two leaves hanging from one nail: a picture above, the days below as rows of squares (no numbers)"""
    s = {'+Y': 1, '-Y': -1}[face]; X, Y, Z = c; b.box((X, Y + s * .004, Z + h / 4), (w, .008, h / 2 - .004), WHITE); b.box((X, Y + s * .0075, Z + h / 4), (w - .03, .004, h / 2 - .034), (0.56, 0.70, 0.76, 1.0)); b.box((X, Y + s * .0100, Z + h / 4 - .050), (w - .03, .004, h * .16), (0.42, 0.54, 0.46, 1.0)); b.lathe((X + w * .20, Y + s * .0098, Z + h / 4 + .045), [(0, 0), (.024, 0), (.024, .004), (0, .004)], (0.96, 0.84, 0.52, 1.0), 16, roll=-s * math.pi / 2)
    b.cloth(3, 8, lambda u, v: (X + (u - .5) * w * -s, Y + s * (.010 + .018 * (1 - v) ** 2), Z - h / 2 + v * (h / 2 - .003)), WHITE, thick=.006, flip=False)
    for r in range(5):
        for k in range(7):
            v = 1 - (r + .5) / 5.6; b.box((X + (k - 3) * w * .132, Y + s * (.0125 + .018 * (1 - v) ** 2), Z - h / 2 + v * (h / 2 - .02)), (w * .112, .005, h * .074), (0.84, 0.88, 0.90, 1.0) if (r * 7 + k) % 9 else (0.90, 0.62, 0.62, 1.0))
    b.tube([(X - .03, Y + s * .006, Z + h / 2 - .004), (X, Y + s * .012, Z + h / 2 + .040), (X + .03, Y + s * .006, Z + h / 2 - .004)], .0040, DARK, 5); b.ball((X, Y + s * .010, Z + h / 2 + .042), .008, STEEL, rings=4, segments=7)


def poster_tubes(name, x, y):
    """a tall wire-bound bin of rolled posters and an umbrella, in the corner by the door"""
    b = Bulk(name); b.lathe((x, y, 0.004), [(0, 0), (.105, 0), (.125, .36), (.132, .37), (.132, .39), (.120, .39), (.100, .012), (0, .012)], (0.44, 0.34, 0.42, 1.0), 20)
    for z in (.09, .19, .29): b.lathe((x, y, z), [(.108 + z * .055, 0), (.117 + z * .055, .006), (.108 + z * .055, .012)], (0.62, 0.52, 0.58, 1.0), 20, loop=True)
    for k, (dx, dy, tx, ty, r, h, c) in enumerate(((-.045, .02, -.06, -.02, .030, .82, WHITE), (.04, .035, .07, -.03, .026, .70, (0.80, 0.86, 0.88, 1.0)), (.02, -.045, .015, -.06, .034, .92, (0.90, 0.84, 0.70, 1.0)), (-.02, .06, -.02, -.01, .022, .62, (0.86, 0.70, 0.72, 1.0)))):
        p, q = (x + dx, y + dy, .02), (x + dx + tx, y + dy + ty, h); b.tube([p, q], r, c, 12); d = _norm(tuple(q[i] - p[i] for i in range(3))); b.tube([q, tuple(q[i] + d[i] * .003 for i in range(3))], r * .62, tint(DARK, 1.6), 10); b.tube([tuple(p[i] + (q[i] - p[i]) * .78 for i in range(3)), tuple(p[i] + (q[i] - p[i]) * .80 for i in range(3))], r + .003, (0.82, 0.52, 0.58, 1.0), 12)
    b.emit()


def old_yard(prefix, P, G, seed=6):
    """what her grandmother keeps behind the house, as far down as the window sees it: washing on the line, two raised beds, a
    birdbath, a small shed, stepping stones. P: (u along the wall, v out from it, z over the ground) -> world; G: the outdoor kit"""
    b = Bulk(prefix + '_Yard'); W = lambda u, v, z=0.0: tuple(P(u, v, z)); wood = (0.58, 0.48, 0.37, 1.0); iron = (0.80, 0.80, 0.78, 1.0)
    for u in (.9, 5.3):                                          # the washing line's two posts
        b.tube([W(u, 6.9, -.1), W(u, 6.9, 1.98)], .042, iron, 8); b.box(W(u, 6.9, 1.95), (.07, 1.10, .07), iron, cut=.008); b.tube([W(u, 6.62, 1.93), W(u, 6.9, 1.60), W(u, 7.18, 1.93)], .018, iron, 6)
    sag = lambda t: 1.97 - .12 * 4 * t * (1 - t)
    for v in (6.45, 7.35): b.tube([W(.9 + 4.4 * i / 14, v, sag(i / 14)) for i in range(15)], .013, (0.86, 0.86, 0.84, 1.0), 5)
    R = random.Random(seed)
    for v, u0, w, h, c in ((6.45, 1.25, 1.75, 1.35, WHITE), (6.45, 3.20, .62, .95, (0.70, 0.80, 0.86, 1.0)), (6.45, 3.95, .62, .98, (0.88, 0.76, 0.62, 1.0)), (7.35, 1.6, 1.4, 1.2, (0.80, 0.72, 0.84, 1.0)), (7.35, 3.5, 1.2, 1.3, (0.92, 0.88, 0.80, 1.0))):
        q = R.uniform(0, 6); b.cloth(16, 8, lambda s, t, v=v, u0=u0, w=w, h=h, q=q: W(u0 + s * w, v + .075 * (1 - t) * math.sin(s * w * 7 + q) + .05 * (1 - t), sag((u0 + s * w - .9) / 4.4) + .012 - (1 - t) * h), c, thick=.02)
        for s in (.06, .5, .94): b.box(W(u0 + s * w, v, sag((u0 + s * w - .9) / 4.4) + .02), (.03, .05, .11), wood)
    for k, (u, v) in enumerate(((-2.9, 6.1), (-2.9, 7.55))):     # raised beds: boards, earth, plants on canes
        for e in (-1, 1): b.box(W(u, v + e * .48, .17), (2.3, .05, .36), wood, cut=.006); b.box(W(u + e * 1.13, v, .17), (.05, .92, .36), wood, cut=.006)
        b.box(W(u, v, .13), (2.2, .90, .34), (0.32, 0.24, 0.18, 1.0))
        for i in range(5):
            x = u - .90 + i * .45; h = R.uniform(.55, .95) if k == 0 else R.uniform(.22, .34); b.tube([W(x, v, .28), W(x + .02, v, .34 + h + .12)], .014, wood, 5) if k == 0 else None
            for j in range(9 if k == 0 else 7):
                a = R.uniform(0, 6.28); z = .32 + h * (j + .5) / 9; r = R.uniform(.10, .19) if k == 0 else .15; p = W(x, v, z); leaf(b, p, a, .5, r * 1.6, r * .9, R.choice((LEAF, LEAF2, tint(LEAF, .85))), droop=1.1, thick=.012, n=3)
            if k == 0:
                for j in range(3): a = R.uniform(0, 6.28); b.ball(W(x + .11 * math.cos(a), v + .11 * math.sin(a), .45 + .2 * j), .042, (0.80, 0.28, 0.20, 1.0), rings=5, segments=7)
    b.lathe(W(-.55, 7.5, 0), [(0, 0), (.20, 0), (.19, .06), (.08, .14), (.06, .45), (.09, .60), (.30, .70), (.34, .78), (.31, .78), (.24, .72), (0, .70)], (0.74, 0.73, 0.70, 1.0), 18)
    for k in range(7): b.lathe(W(-.35 + .16 * math.sin(k * 1.4), 3.6 + k * .62, -.03), [(0, 0), (.24, 0), (.23, .05), (0, .055)], (0.66, 0.65, 0.61, 1.0), 9, smooth=False, yaw=k)
    u, v, w, d, h = 9.6, 7.0, 2.6, 2.1, 1.95; s_col = (0.62, 0.66, 0.62, 1.0); b.box(W(u, v, h / 2), (w, d, h), s_col)          # the shed
    for k in range(9): b.box(W(u - w / 2 - .012, v, .12 + k * .215), (.03, d + .02, .020), tint(s_col, .8)); b.box(W(u, v - d / 2 - .012, .12 + k * .215), (w + .02, .03, .020), tint(s_col, .8))
    b.prism(W(u, v, h + .30), [(-d / 2 - .18, -.32), (d / 2 + .18, -.32), (d / 2 + .18, -.26), (0, .36), (-d / 2 - .18, -.26)], w + .36, (0.36, 0.33, 0.31, 1.0), 'X'); b.box(W(u - w / 2 - .03, v - .1, .92), (.05, .92, 1.80), (0.86, 0.84, 0.78, 1.0), cut=.01); b.box(W(u - w / 2 - .06, v + .22, .92), (.05, .05, .16), IRON_)
    for e in (-1, 1): b.box(W(u - w / 2 - .055, v - .1, .92 + e * .55), (.02, .92, .09), wood)
    b.box(W(u + .45, v - d / 2 - .03, 1.25), (.62, .05, .55), (0.90, 0.88, 0.84, 1.0)); b.box(W(u + .45, v - d / 2 - .05, 1.25), (.50, .04, .43), (0.34, 0.40, 0.46, 1.0)); b.emit()
    T = G.Shape(); at = lambda u, v: P(u, v, 0.0)[:2]; z0 = P(0, 0, 0.0)[2]
    G.make_live_oak('', *at(-6.8, 6.6), 4.3, spread=4.6, z0=z0, seed=seed + 3, detail=2, S=T); G.make_crape_myrtle('', *at(7.0, 7.6), 3.6, z0=z0, seed=seed + 4, detail=1, S=T)
    for i, (u, v, h) in enumerate(((10.5, 13, 5.6), (-9.5, 13.5, 6.0), (-27, 6, 6), (27, 5.5, 6), (-24, 13, 6.4), (29, 13, 6.4), (9, 33, 7.2), (-9, 33, 7.6), (28, 33, 7.2), (-29, 33, 7.6))): G.make_live_oak('', *at(u, v), h, z0=z0, seed=seed * 7 + i, detail=1 if i < 2 else .5 if v < 19 else 0, S=T)
    G.make_shrub_bed('', at(-12.6, 8.85), at(-5.2, 8.85), depth=1.1, z0=z0, seed=seed, out=(0, -1), S=T, tall=1.0); G.make_shrub_bed('', at(1.0, 8.85), at(7.6, 8.85), depth=.9, z0=z0, seed=seed + 2, out=(0, -1), S=T, tall=.8); T.emit(prefix + '_Trees')
