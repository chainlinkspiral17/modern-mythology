"""deep_in.py: what a lived-in ROOM is made of, deep enough to be painted (2026-12-24, shared kit, first draft).

The painter sees every set as pale clay with dark outlines (no colours): a thing must be known by its shape and its
creases alone. These are furniture and soft goods with real parts, real folds, backs, undersides and insides.
Every piece is ONE mesh per material (few draw calls) with its own colour on every face.

Frame: Blender Z-up, metres. (x, y) is the middle of the thing on the floor unless said otherwise. Directions are world
directions as strings: '+X', '-X', '+Y', '-Y'. `seed` picks another arrangement of folds, books, clothes.
A wall point (x, y, z) lies ON THE WALL'S FACE (what the room sees; walls here are 0.20 thick, so 0.10 off the centre
line). `out` = the direction the thing faces, away from that wall, into the room.

    make_real_bed(prefix, x, y, head, w=1.40, d=2.00, frame='panel'|'slat'|'padded'|'metal', state='made'|'slept'|'pushed',
                  up='+Y' (the side the sleeper gets out at), pillows=2, quilt='squares'|'duvet'|'channel', ...) -> dict(top=, pillow=, at=)
    make_real_door(prefix, x, y, axis='X', hinge=-1|1, swing='+Y', open_deg=0, w=.86, h=2.08, wall_t=.20)   (x, y) = middle of the opening, on the wall's centre line
    make_hall_stub(prefix, x, y, out='-Y', wall_t=.20, a0=-3, a1=3, width=1.1, ...)     the hall behind that door
    make_real_closet(prefix, x, y, out='+X', w=1.4, depth=.62, doors='sliding'|'bifold'|'none', open_=.55, ...)   out = into the closet
    make_real_bookcase(prefix, x, y, out, w, h, d, ...)   make_real_dresser(prefix, x, y, out, w, d, h, cols, rows, ...)
    make_real_desk(prefix, x, y, out, w, d, ...)          make_real_nightstand(prefix, x, y, out, ...)
    make_clothes_heap(prefix, x, y, r, h)                 make_cloth_over(prefix, x, y, z, along, kind, ...)
    make_framed(prefix, (x, y, z), out, w, h, picture=)   make_wall_shelf(prefix, (x, y, z), out, w, d, things=)
    make_basket / make_shoes / make_books_stack / make_ceiling_fan / make_floor_register / make_skirting / make_rug /
    make_curtain_pair / make_backpack / make_pinboard / make_table_lamp / make_real_chair / make_smoke_detector / make_things
Everything is seeded and deterministic. Built on _props/geometry.py.
"""
import math
import random
from .geometry import make_mesh

try:
    import bpy   # type: ignore
except ImportError:
    bpy = None

WHITE = (0.92, 0.92, 0.90, 1.0)
OAK = (0.66, 0.52, 0.36, 1.0)
OAK_DK = (0.52, 0.40, 0.27, 1.0)
WALNUT = (0.40, 0.29, 0.20, 1.0)
BRASS = (0.72, 0.62, 0.38, 1.0)
IRON = (0.24, 0.24, 0.26, 1.0)
CREAM = (0.90, 0.87, 0.79, 1.0)
PAPER = (0.95, 0.94, 0.90, 1.0)
DARK = (0.13, 0.12, 0.13, 1.0)
CLOTHES = ((0.30, 0.38, 0.55, 1.0), (0.78, 0.74, 0.68, 1.0), (0.62, 0.30, 0.30, 1.0), (0.34, 0.42, 0.36, 1.0), (0.85, 0.80, 0.55, 1.0),
           (0.45, 0.45, 0.50, 1.0), (0.88, 0.88, 0.88, 1.0), (0.70, 0.52, 0.60, 1.0), (0.24, 0.26, 0.32, 1.0), (0.60, 0.68, 0.76, 1.0))
SPINES = ((0.55, 0.22, 0.20, 1.0), (0.22, 0.32, 0.46, 1.0), (0.86, 0.80, 0.66, 1.0), (0.28, 0.42, 0.32, 1.0), (0.84, 0.66, 0.30, 1.0), (0.38, 0.28, 0.40, 1.0),
          (0.88, 0.88, 0.86, 1.0), (0.20, 0.20, 0.22, 1.0), (0.62, 0.44, 0.34, 1.0), (0.44, 0.58, 0.62, 1.0))
_DIR = {'+X': (1.0, 0.0), '-X': (-1.0, 0.0), '+Y': (0.0, 1.0), '-Y': (0.0, -1.0)}


def _tint(c, k):
    return (min(1.0, c[0] * k), min(1.0, c[1] * k), min(1.0, c[2] * k), c[3])


def frame_to(x, y, out, z0=0.0):
    """Local -> world: v runs along `out` (away from the wall), u to the RIGHT of someone who stands with the back to the
    wall and looks along `out`... that is u = out turned a quarter clockwise; z up. Used by every piece here."""
    ox, oy = _DIR[out] if isinstance(out, str) else out
    ux, uy = oy, -ox
    return lambda p: (x + p[0] * ux + p[1] * ox, y + p[0] * uy + p[1] * oy, z0 + p[2])


def frame_yaw(x, y, yaw, z0=0.0):
    c, s = math.cos(yaw), math.sin(yaw)
    return lambda p: (x + p[0] * c - p[1] * s, y + p[0] * s + p[1] * c, z0 + p[2])


# ════════════════════════════════════════════════════════════════ many closed parts in one mesh
def _vol(v, faces):
    t = 0.0
    for f in faces:
        x0, y0, z0 = v[f[0]]
        for i in range(1, len(f) - 1):
            x1, y1, z1 = v[f[i]]
            x2, y2, z2 = v[f[i + 1]]
            t += x0 * (y1 * z2 - z1 * y2) - y0 * (x1 * z2 - z1 * x2) + z0 * (x1 * y2 - y1 * x2)
    return t


def _sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def _add(a, b, k=1.0): return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)
def _cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _unit(a):
    l = math.sqrt(a[0] ** 2 + a[1] ** 2 + a[2] ** 2) or 1.0
    return (a[0] / l, a[1] / l, a[2] / l)


def _smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


# (copies of geometry.py's generators, so that the audits, which stand in for that module, still see real shapes)
def _gen_lathe(center, profile, segments, loop=False):
    """profile: [(radius, z_offset), ...] bottom→top, z relative to
    center z. A zero radius at an end closes it to a point. loop=True
    joins the last ring back to the first (a torus — a steering
    wheel, a footring, a tire from a section profile) and skips the
    caps."""
    cx, cy, cz = center
    rings = []
    verts = []
    for (r, dz) in profile:
        if r <= 1e-6:
            rings.append([len(verts)])
            verts.append((cx, cy, cz + dz))
        else:
            ring = []
            for s in range(segments):
                th = 2.0 * math.pi * s / segments
                ring.append(len(verts))
                verts.append((cx + r * math.cos(th), cy + r * math.sin(th), cz + dz))
            rings.append(ring)
    faces = []
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            for s in range(segments):
                faces.append([a[0], b[(s + 1) % segments], b[s]])
        elif len(b) == 1:
            for s in range(segments):
                faces.append([a[s], a[(s + 1) % segments], b[0]])
        else:
            for s in range(segments):
                ns = (s + 1) % segments
                faces.append([a[s], a[ns], b[ns], b[s]])
    if loop and len(rings[0]) > 1 and len(rings[-1]) > 1:
        a, b = rings[-1], rings[0]
        for s in range(segments):
            ns = (s + 1) % segments
            faces.append([a[s], a[ns], b[ns], b[s]])
        return verts, faces
    # caps where the profile starts / ends open
    if len(rings[0]) > 1:
        faces.append(list(reversed(rings[0])))
    if len(rings[-1]) > 1:
        faces.append(list(rings[-1]))
    return verts, faces


def _gen_tube(path, radius, segments):
    """Sweep a `segments`-gon ring along the polyline `path`."""
    def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
    def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
    def mul(a, k): return (a[0] * k, a[1] * k, a[2] * k)
    def norm(a):
        l = math.sqrt(a[0] ** 2 + a[1] ** 2 + a[2] ** 2) or 1.0
        return (a[0] / l, a[1] / l, a[2] / l)
    def cross(a, b):
        return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    verts, rings = [], []
    n = len(path)
    for i, p in enumerate(path):
        t = norm(sub(path[min(i + 1, n - 1)], path[max(i - 1, 0)]))
        up = (0.0, 0.0, 1.0) if abs(t[2]) < 0.9 else (1.0, 0.0, 0.0)
        u = norm(cross(t, up))
        v = cross(u, t)
        ring = []
        for s in range(segments):
            th = 2.0 * math.pi * s / segments
            off = add(mul(u, radius * math.cos(th)), mul(v, radius * math.sin(th)))
            ring.append(len(verts))
            verts.append(add(p, off))
        rings.append(ring)
    faces = []
    for a, b in zip(rings, rings[1:]):
        for s in range(segments):
            ns = (s + 1) % segments
            faces.append([a[s], a[ns], b[ns], b[s]])
    faces.append(list(reversed(rings[0])))
    faces.append(list(rings[-1]))
    # (2026-11-01) the ring turns from u toward v = u x t, i.e. round -t,
    # so every face above winds INWARD; reversed, all of them face out
    return verts, [list(reversed(f)) for f in faces]


def _rot3(verts, center, yaw, pitch, roll):
    cx, cy, cz = center
    cy_, sy_ = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    cr, sr = math.cos(roll), math.sin(roll)
    out = []
    for (x, y, z) in verts:
        dx, dy, dz = x - cx, y - cy, z - cz
        # roll about local X, pitch about local Y, yaw about Z
        dy, dz = dy * cr - dz * sr, dy * sr + dz * cr
        dx, dz = dx * cp + dz * sp, -dx * sp + dz * cp
        dx, dy = dx * cy_ - dy * sy_, dx * sy_ + dy * cy_
        out.append((cx + dx, cy + dy, cz + dz))
    return out


class Solid:
    """Gathers closed parts, each wound outward by its own volume, each face with its colour; emit() makes the mesh."""

    def __init__(self, xf=None):
        self.v, self.f, self.c, self.s = [], [], [], []
        self.xf = xf or (lambda p: p)

    def add(self, verts, faces, col, smooth=False):
        verts = [self.xf(p) for p in verts]
        flip = _vol(verts, faces) < 0.0
        n = len(self.v)
        self.v += verts
        self.f += [[i + n for i in (reversed(f) if flip else f)] for f in faces]
        self.c += list(col) if isinstance(col[0], (tuple, list)) else [col] * len(faces)
        self.s += [smooth] * len(faces)

    def convex(self, verts, faces, col):
        n = float(len(verts))
        m = (sum(p[0] for p in verts) / n, sum(p[1] for p in verts) / n, sum(p[2] for p in verts) / n)
        out = []
        for f in faces:
            a, b, c = verts[f[0]], verts[f[1]], verts[f[2]]
            nn = _cross(_sub(b, a), _sub(c, a))
            mid = (sum(verts[i][0] for i in f) / len(f), sum(verts[i][1] for i in f) / len(f), sum(verts[i][2] for i in f) / len(f))
            d = _sub(mid, m)
            out.append(f if nn[0] * d[0] + nn[1] * d[1] + nn[2] * d[2] >= 0 else list(reversed(f)))
        self.add(verts, out, col)

    def box(self, c, size, col, bev=0.0, yaw=0.0, pitch=0.0, roll=0.0):
        hx, hy, hz = abs(size[0]) / 2.0, abs(size[1]) / 2.0, abs(size[2]) / 2.0
        b = min(bev, 0.45 * min(hx, hy, hz))
        V, F = [], []
        if b <= 1e-5:
            V = [(sx * hx, sy * hy, sz * hz) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
            F = [[0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]]
        else:
            idx = {}
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz in (-1, 1):
                        for ax in range(3):
                            p = [sx * (hx - b), sy * (hy - b), sz * (hz - b)]
                            p[ax] += (sx, sy, sz)[ax] * b
                            idx[(sx, sy, sz, ax)] = len(V)
                            V.append(tuple(p))
                        F.append([idx[(sx, sy, sz, k)] for k in range(3)])
            for ax in range(3):
                o1, o2 = [k for k in range(3) if k != ax]
                for s in (-1, 1):
                    q = []
                    for (a, b_) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                        k = [0, 0, 0]
                        k[ax], k[o1], k[o2] = s, a, b_
                        q.append(idx[(k[0], k[1], k[2], ax)])
                    F.append(q)
                for a in (-1, 1):
                    for b_ in (-1, 1):
                        q = []
                        for (s, w) in ((-1, o1), (1, o1), (1, o2), (-1, o2)):
                            k = [0, 0, 0]
                            k[ax], k[o1], k[o2] = s, a, b_
                            q.append(idx[(k[0], k[1], k[2], w)])
                        F.append(q)
        V = [(c[0] + p[0], c[1] + p[1], c[2] + p[2]) for p in _rot3(V, (0.0, 0.0, 0.0), yaw, pitch, roll)]
        self.convex(V, F, col)

    def lathe(self, c, profile, col, seg=12, axis='Z', smooth=False):
        V, F = _gen_lathe((0.0, 0.0, 0.0), profile, seg)
        if axis == 'X':
            V = [(p[2], p[0], p[1]) for p in V]
        elif axis == 'Y':
            V = [(p[1], p[2], p[0]) for p in V]
        self.add([_add(c, p) for p in V], F, col, smooth)

    def ring(self, c, R, r, col, seg=14, sec=6, axis='Z', sx=1.0, sy=1.0):
        V, F = _gen_lathe((0.0, 0.0, 0.0), [(R + r * math.cos(2 * math.pi * k / sec), r * math.sin(2 * math.pi * k / sec)) for k in range(sec)], seg, True)
        V = [(p[0] * sx, p[1] * sy, p[2]) for p in V]
        if axis == 'X':
            V = [(p[2], p[0], p[1]) for p in V]
        elif axis == 'Y':
            V = [(p[1], p[2], p[0]) for p in V]
        self.add([_add(c, p) for p in V], F, col)

    def prism(self, poly, h0, h1, col, axis='Z', at=(0.0, 0.0, 0.0), top=1.0):
        """poly [(a, b)] in the plane across `axis` (Z: x, y; X: y, z; Y: x, z), from h0 to h1; `top` scales the far end."""
        pt = {'Z': lambda a, b, h: (a, b, h), 'X': lambda a, b, h: (h, a, b), 'Y': lambda a, b, h: (a, h, b)}[axis]
        n = len(poly)
        ma, mb = sum(p[0] for p in poly) / n, sum(p[1] for p in poly) / n
        V = [_add(at, pt(a, b, h0)) for a, b in poly] + [_add(at, pt(ma + (a - ma) * top, mb + (b - mb) * top, h1)) for a, b in poly]
        F = [list(reversed(range(n))), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
        self.add(V, F, col)

    def tube(self, path, r, col, seg=6, smooth=False):
        V, F = _gen_tube(path, r, seg)
        self.add(V, F, col, smooth)

    def limb(self, path, radii, col, seg=10, flat=(0.0, 0.0, 1.0), smooth=True, wob=0.0, rng=None):
        """A tube whose section changes: radii [(across, along `flat`)] per point. Sleeves, trouser legs, straps."""
        n, V = len(path), []
        ph = rng.random() * 6.0 if rng else 0.0
        for i, p in enumerate(path):
            t = _unit(_sub(path[min(i + 1, n - 1)], path[max(i - 1, 0)]))
            a = _cross(t, flat)
            a = _unit(a) if abs(a[0]) + abs(a[1]) + abs(a[2]) > 1e-4 else (1.0, 0.0, 0.0)
            b = _cross(a, t)
            ra, rb = radii[i] if isinstance(radii, list) else radii
            for k in range(seg):
                th = 2 * math.pi * k / seg
                w = 1.0 + wob * math.sin(3 * th + ph + i * 1.7)
                V.append(_add(_add(p, a, ra * w * math.cos(th)), b, rb * w * math.sin(th)))
        F = [[i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k] for i in range(n - 1) for k in range(seg)]
        self.add(V, F + [list(reversed(range(seg))), list(range((n - 1) * seg, n * seg))], col, smooth)

    def loft(self, rings, col, smooth=True, caps=(True, True)):
        """Closed rings of the same number of points, one after another, capped at both ends."""
        m, V = len(rings[0]), [p for r in rings for p in r]
        F = [[i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k] for i in range(len(rings) - 1) for k in range(m)]
        F.append(list(reversed(range(m))))
        F.append(list(range((len(rings) - 1) * m, len(rings) * m)))
        self.add(V, F, col, smooth)

    def sheet(self, P, th, col, under=None, smooth=True, paint=None, under_paint=None):
        """A cloth from a grid of points P[i][j], `th` thick: two faces and a rim. paint(i, j) -> colour of a cell's upper side."""
        a, b = len(P), len(P[0])
        N = [[None] * b for _ in range(a)]
        for i in range(a):
            for j in range(b):
                N[i][j] = _unit(_cross(_sub(P[min(i + 1, a - 1)][j], P[max(i - 1, 0)][j]), _sub(P[i][min(j + 1, b - 1)], P[i][max(j - 1, 0)])))
        V = [_add(P[i][j], N[i][j], th / 2.0) for i in range(a) for j in range(b)] + [_add(P[i][j], N[i][j], -th / 2.0) for i in range(a) for j in range(b)]
        o, F, C = a * b, [], []
        under = under or col
        for i in range(a - 1):
            for j in range(b - 1):
                q = [i * b + j, (i + 1) * b + j, (i + 1) * b + j + 1, i * b + j + 1]
                F.append(q)
                C.append(paint(i, j) if paint else col)
                F.append([k + o for k in reversed(q)])
                C.append(under_paint(i, j) if under_paint else under)
        rim = [i * b for i in range(a)] + [(a - 1) * b + j for j in range(1, b)] + [i * b + b - 1 for i in range(a - 2, -1, -1)] + [j for j in range(b - 2, 0, -1)]
        for k in range(len(rim)):
            p, q = rim[k], rim[(k + 1) % len(rim)]
            F.append([q, p, p + o, q + o])
            C.append(col)
        self.add(V, F, C, smooth)

    def emit(self, name):
        if not self.f:
            return None
        o = make_mesh(name, self.v, self.f, self.c[0])
        if bpy is None or o is None:
            return o
        try:
            old = o.data
            me = bpy.data.meshes.new(name + "_mesh")
            me.from_pydata(self.v, [], self.f)
            me.update()
            if hasattr(me, "vertex_colors"):
                lay = me.vertex_colors.new(name="Col")
            else:
                lay = me.color_attributes.new("Col", 'BYTE_COLOR', 'CORNER')
            flat = []
            for f, c in zip(self.f, self.c):
                flat += list(c) * len(f)
            lay.data.foreach_set("color", flat)
            me.polygons.foreach_set("use_smooth", self.s)
            try:
                me.color_attributes.active_color_name = "Col"
            except Exception:
                pass
            o.data = me
            bpy.data.meshes.remove(old)
        except (AttributeError, TypeError):
            pass                                    # an audit's stand-in for bpy: make_mesh has been recorded
        return o


# ════════════════════════════════════════════════════════════════ folds
class Folds:
    """A cloth's creases: ridges along random lines, long and tapering, deterministic."""

    def __init__(self, seed, n, area, amp=0.018, width=0.045, length=(0.3, 0.9), angle=None, spread=0.6):
        r = random.Random(seed)
        self.k = []
        for _ in range(n):
            a = (angle if angle is not None else r.uniform(0, math.pi)) + r.uniform(-spread, spread)
            self.k.append((r.uniform(area[0], area[1]), r.uniform(area[2], area[3]), math.cos(a), math.sin(a), r.uniform(*length), amp * r.uniform(0.5, 1.2), width * r.uniform(0.6, 1.4)))

    def __call__(self, u, v):
        h = 0.0
        for x, y, c, s, L, A, W in self.k:
            t = (u - x) * c + (v - y) * s
            d = -(u - x) * s + (v - y) * c + 0.06 * math.sin(3.0 * t)
            e = 1.0 - abs(t) / L
            if e > 0.0:
                h += A * min(1.0, 2.0 * e) / (1.0 + (d / W) ** 2) ** 2
        return h


# ════════════════════════════════════════════════════════════════ beds
_BED_YAW = {'-Y': 0.0, '-X': -math.pi / 2.0, '+Y': math.pi, '+X': math.pi / 2.0}


def _pillow(S, u, v, z, w, d, t, rng, col, dent=0.5, yaw=0.0, tip=0.0, open_end=1, n=18):
    """One stuffed pillow in its case: ears at the corners, a head's dent, the case's cuff open at one end."""
    c, s = math.cos(yaw), math.sin(yaw)
    F = Folds(rng.random() * 1e6, 9, (-w / 2, w / 2, -d / 2, d / 2), amp=0.012, width=0.022, length=(0.10, 0.26))
    dx, dy = rng.uniform(-0.10, 0.10) * w, rng.uniform(-0.06, 0.10) * d

    def out(a, b, h):
        return (u + a * c - b * s, v + a * s + b * c, z + t * 0.5 + h + b * math.sin(tip))
    top, bot = [], []
    for i in range(n + 1):
        rt, rb = [], []
        for j in range(n + 1):
            p, q = -1.0 + 2.0 * i / n, -1.0 + 2.0 * j / n
            p, q = math.sin(p * math.pi / 2), math.sin(q * math.pi / 2)
            a = w / 2.0 * p * (1.0 - 0.07 * (1.0 - q * q))
            b = d / 2.0 * q * (1.0 - 0.10 * (1.0 - p * p))
            k = (max(0.0, 1.0 - p ** 4) * max(0.0, 1.0 - q ** 4)) ** 0.42
            h = t * 0.5 * k
            g = math.exp(-((a - dx) / (0.24 * w)) ** 2 - ((b - dy) / (0.26 * d)) ** 2)
            rt.append(out(a, b, h * (1.0 - dent * g) + 0.004 + k * F(a, b)))
            rb.append(out(a, b, -t * 0.5 * k ** 0.6 * 0.96))
        top.append(rt)
        bot.append(rb)
    m = n + 1
    V = [p for r in top for p in r]
    rim = [(i, 0) for i in range(m)] + [(n, j) for j in range(1, m)] + [(i, n) for i in range(n - 1, -1, -1)] + [(0, j) for j in range(n - 1, 0, -1)]
    edge = set(rim)
    idx = {}
    for i in range(m):
        for j in range(m):
            if (i, j) in edge:
                idx[(i, j)] = i * m + j
            else:
                idx[(i, j)] = len(V)
                V.append(bot[i][j])
    FF = []
    for i in range(n):
        for j in range(n):
            FF.append([i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1])
            FF.append([idx[(i, j)], idx[(i, j + 1)], idx[(i + 1, j + 1)], idx[(i + 1, j)]])
    S.add(V, FF, col, True)
    # the case's cuff: a flat sleeve past the pillow, its mouth open, a hem's ridge round it
    e = open_end
    ring = []
    for step, (go, sq) in enumerate(((-0.05, 0.62), (0.0, 0.50), (0.035, 0.40), (0.075, 0.34), (0.070, 0.24), (0.02, 0.20))):
        r = []
        for k in range(20):
            th = 2 * math.pi * k / 20
            b = d * 0.455 * math.copysign(abs(math.cos(th)) ** 0.7, math.cos(th)) * (1.0 if step < 4 else 0.96)
            h = t * 0.5 * sq * math.sin(th) * (1.0 + 0.35 * math.sin(3 * th + step * 0.3))
            r.append(out(e * (w / 2.0 + go) * 1.0, b, h))
        ring.append(r)
    S.loft(ring, _tint(col, 0.97))


def _bed_drape(hw, y1, top, R0, floor, R1=None):
    """(a, b, h, k) cloth coordinates over a bed -> a point: flat on top, round the edge, down the side, out on the floor.
    R0 = how far it stands off the sides, R1 = off the foot (clear of a footboard)."""
    R1 = R1 or R0

    def f(a, b, h, hang=0.0):
        oa, ob = max(0.0, abs(a) - hw), max(0.0, b - y1)
        l = math.hypot(oa, ob)
        sg = 1.0 if a >= 0 else -1.0
        ex, ey = max(-hw, min(hw, a)), min(b, y1)
        if l <= 1e-9:
            return (ex, ey, top + h)
        dx, dy = sg * oa / l, ob / l
        R = R0 + (R1 - R0) * _smooth(1.6 * ob / l)
        q = R * math.pi / 2.0
        if l < q:
            th = l / R
            o, z = (R + h) * math.sin(th), top - R + (R + h) * math.cos(th)
        else:
            o, z = R + h + hang * min(1.0, (l - q) / 0.25), top - R - (l - q)
        lo = floor + 0.012 + max(0.0, h)
        if z < lo:
            o += (lo - z) * 0.85
            z = lo + abs(hang) * 0.5
        return (ex + dx * o, ey + dy * o, z)
    return f


def _edge_s(a, b, hw, y1):
    oa, ob = max(0.0, abs(a) - hw), max(0.0, b - y1)
    if oa <= 0 and ob <= 0:
        return b
    phi = math.atan2(ob, oa)
    return min(b, y1) + 0.30 * phi + (hw - min(abs(a), hw))


def make_real_bed(prefix, x, y, head, *, w=1.40, d=2.00, frame='panel', state='made', up=None, pillows=2, quilt='squares', seed=1, z0=0.0,
                  wood=OAK, sheet_col=(0.90, 0.90, 0.88, 1.0), quilt_col=(0.58, 0.68, 0.88, 1.0), quilt_col2=None, under_col=None, under_col2=None, pillow_col=None,
                  mattress_col=(0.90, 0.89, 0.85, 1.0), top=0.60, head_h=1.08, foot_h=0.50, footboard=True, blanket=True, blanket_col=(0.74, 0.70, 0.62, 1.0), drop=0.34):
    """A bed someone sleeps in. (x, y) the middle; `head` the side its headboard stands at; `up` the side the sleeper gets out at.
    state 'made': the quilt square, its top turned down over the sheet; 'slept': thrown back in a diagonal, the sheet creased and
    dented; 'pushed': shoved off to the far side, half on the floor. Returns dict(top, pillow (world), xf (local frame), far, near)."""
    yaw = _BED_YAW[head]
    xf = frame_yaw(x, y, yaw, z0)                # local: u across, v from the head (-d/2) to the foot (+d/2)
    ux, uy = math.cos(yaw), math.sin(yaw)
    near = 1.0
    if up:
        near = 1.0 if _DIR[up][0] * ux + _DIR[up][1] * uy >= 0 else -1.0
    rng = random.Random(seed * 7919 + 13)
    hw, y0, y1 = w / 2.0, -d / 2.0, d / 2.0
    under_col = under_col or _tint(sheet_col, 0.98)
    pillow_col = pillow_col or sheet_col
    quilt_col2 = quilt_col2 or _tint(quilt_col, 1.22)
    dk = _tint(wood, 0.82)
    # ── the frame
    S = Solid(xf)
    rt, rh = 0.030, 0.16                          # the side rails: thickness, height
    rz = 0.27
    metal = frame == 'metal'
    if metal:
        for e, hh in ((-1, head_h), (1, foot_h + 0.12)):
            v = e * (d / 2 + 0.03)
            for sx in (-1, 1):
                S.tube([(sx * (hw + 0.03), v, 0.0), (sx * (hw + 0.03), v, hh - 0.12), (sx * (hw - 0.01), v, hh - 0.04), (sx * (hw - 0.09), v, hh)], 0.020, wood, 8)
            S.tube([(-(hw - 0.09), v, hh), (hw - 0.09, v, hh)], 0.020, wood, 8)
            S.tube([(-(hw + 0.03), v, 0.34), (hw + 0.03, v, 0.34)], 0.016, wood, 8)
            n = max(4, int(w / 0.17))
            for k in range(1, n):
                u = -hw + w * k / n
                S.tube([(u, v, 0.34), (u, v, hh)], 0.011, wood, 6)
    else:
        for e, hh in ((-1, head_h), (1, foot_h)):
            if e > 0 and not footboard:
                for sx in (-1, 1):
                    S.box((sx * (hw - 0.02), y1 - 0.02, 0.10), (0.07, 0.07, 0.20), wood, 0.008)
                S.box((0.0, y1 + rt / 2 + 0.012, rz), (w + 0.06, rt, rh), wood, 0.006)
                continue
            v = e * (d / 2 + 0.045)
            for sx in (-1, 1):                    # the posts, a cap on each
                S.box((sx * (hw + 0.005), v, (hh - 0.03) / 2), (0.075, 0.075, hh - 0.03), wood, 0.010)
                S.box((sx * (hw + 0.005), v, hh - 0.012), (0.095, 0.095, 0.030), dk, 0.010)
            in_w = w - 0.065
            S.box((0, v, hh - 0.075), (in_w, 0.045, 0.11), wood, 0.010)          # top rail
            S.box((0, v, 0.30), (in_w, 0.040, 0.13), wood, 0.008)                 # low rail
            z_a, z_b = 0.365, hh - 0.13
            if z_b - z_a > 0.05:
                if frame == 'slat':
                    n = max(5, int(in_w / 0.135))
                    for k in range(n):
                        S.box((-in_w / 2 + in_w * (k + 0.5) / n, v, (z_a + z_b) / 2), (in_w / n * 0.56, 0.022, z_b - z_a + 0.03), wood, 0.005)
                else:                              # raised panels between stiles, both faces
                    n = 3 if w > 1.15 else 2
                    S.box((0, v, (z_a + z_b) / 2), (in_w, 0.016, z_b - z_a + 0.03), dk)
                    for k in range(n + 1):
                        S.box((-in_w / 2 + in_w * k / n + (0.022 if k == 0 else -0.022 if k == n else 0), v, (z_a + z_b) / 2), (0.045, 0.036, z_b - z_a + 0.03), wood, 0.004)
                    for k in range(n):
                        cu, pw, ph = -in_w / 2 + in_w * (k + 0.5) / n, in_w / n - 0.115, z_b - z_a - 0.06
                        if ph > 0.05:
                            for fs in (-1, 1):
                                S.prism([(cu - pw / 2, (z_a + z_b) / 2 - ph / 2), (cu + pw / 2, (z_a + z_b) / 2 - ph / 2), (cu + pw / 2, (z_a + z_b) / 2 + ph / 2), (cu - pw / 2, (z_a + z_b) / 2 + ph / 2)],
                                        v + fs * 0.006, v + fs * 0.020, wood, 'Y', top=0.86)
    if frame == 'padded':
        S.v, S.f, S.c, S.s = [], [], [], []
        for sx in (-1, 1):
            for v in (y0 + 0.05, y1 - 0.05):
                S.lathe((sx * (hw - 0.05), v, 0.0), [(0.020, 0.0), (0.030, 0.19)], wood, 10)
        S.box((0, y1 + 0.03, rz), (w + 0.09, 0.05, rh), sheet_col, 0.02)
        S.emit(prefix + "_Frame_Legs")
        H = Solid(xf)
        n, m = max(4, int(w / 0.22)), 3
        H.box((0, y0 - 0.075, (0.14 + head_h) / 2), (w + 0.09, 0.07, head_h - 0.14), quilt_col, 0.025)
        for i in range(n):
            for j in range(m):
                cw, ch = (w + 0.05) / n, (head_h - top + 0.10) / m
                H.prism([(-0.5 * cw + 0.008, -0.5 * ch + 0.008), (0.5 * cw - 0.008, -0.5 * ch + 0.008), (0.5 * cw - 0.008, 0.5 * ch - 0.008), (-0.5 * cw + 0.008, 0.5 * ch - 0.008)],
                        0.0, 0.035, quilt_col, 'Y', at=(-(w + 0.05) / 2 + cw * (i + 0.5), y0 - 0.042, top - 0.12 + ch * (j + 0.5)), top=0.62)
        for sx in (-1, 1):
            H.box((sx * (hw + 0.025), 0, rz), (0.05, d + 0.02, rh), quilt_col, 0.02)
        H.emit(prefix + "_Upholstery_Frame")
    else:
        for sx in (-1, 1):
            S.box((sx * (hw + 0.020), 0.0, rz), (rt, d + 0.02, rh), wood, 0.006)
        for k in range(7):                        # the slats under the box spring, seen from below
            S.box((0.0, y0 + 0.12 + (d - 0.24) * k / 6, 0.200), (w + 0.01, 0.07, 0.018), dk)
        S.emit(prefix + ("_Frame_Steel" if metal else "_Headboard_Frame"))
    # ── box spring and mattress
    M = Solid(xf)
    M.box((0, 0, 0.300), (w - 0.012, d - 0.012, 0.175), _tint(mattress_col, 0.92), 0.022)
    mt, mb = top - 0.012, 0.392
    M.box((0, 0, (mt + mb) / 2), (w - 0.004, d - 0.004, mt - mb), mattress_col, 0.045)
    for z in (mb + 0.02, mt - 0.02):              # the piping round it
        pts = [(-hw + 0.03, y0, z), (hw - 0.03, y0, z), (hw, y0 + 0.03, z), (hw, y1 - 0.03, z), (hw - 0.03, y1, z), (-hw + 0.03, y1, z), (-hw, y1 - 0.03, z), (-hw, y0 + 0.03, z), (-hw + 0.03, y0, z)]
        M.tube(pts, 0.008, _tint(mattress_col, 0.86), 5)
    M.emit(prefix + "_Mattress")
    # ── the fitted sheet, creased where someone lay
    slept = state != 'made'
    lie = near * 0.10 * w
    C = Folds(seed + 5, 26 if slept else 6, (-hw, hw, y0, y1), amp=0.012 if slept else 0.004, width=0.020, length=(0.12, 0.55), angle=0.35, spread=1.1)

    def sheet_h(a, b):
        h = 0.006 + C(a, b) * _smooth((hw - abs(a)) / 0.08 + 0.3)
        if slept:
            body = math.exp(-((a - lie) / 0.20) ** 2) * _smooth((b - y0 - 0.30) / 0.2) * _smooth((y1 - 0.10 - b) / 0.5)
            hip = math.exp(-((a - lie) / 0.22) ** 2 - ((b - y0 - 1.05) / 0.26) ** 2)
            h += 0.014 - 0.012 * body - 0.012 * hip
        return h
    SH = Solid(xf)
    na, nb = 34, 46
    dr = _bed_drape(hw, y1, top, 0.035, -9.0)
    grid = []
    for i in range(na + 1):
        a = -(hw + 0.20) + (w + 0.40) * i / na
        row = []
        for j in range(nb + 1):
            b = y0 + 0.01 + (d + 0.18) * j / nb
            row.append(dr(a, b, sheet_h(a, b) if abs(a) <= hw and b <= y1 else 0.006 + 0.004 * math.sin(38 * _edge_s(a, b, hw, y1)) * min(1.0, (max(abs(a) - hw, b - y1)) / 0.1)))
        grid.append(row)
    SH.sheet(grid, 0.010, sheet_col)
    SH.emit(prefix + "_Sheet")
    # ── the quilt
    D = Solid(xf)
    th = 0.030 if quilt == 'duvet' else 0.022
    sq = 0.20
    W2 = w + 2 * drop                             # the cloth's own width and length
    bt = y0 + 0.46                                # where its top edge lies on the bed when it is made
    L = (y1 - bt) + drop + (0.28 if state == 'made' else 0.10)
    far = -near
    R = 0.050
    dr = _bed_drape(hw, y1, top + 0.012, R, 0.0, 0.105 if (footboard and frame != 'padded') or metal else None)
    na, nb = max(30, int(W2 / 0.046)), max(30, int(L / 0.046))
    F1 = Folds(seed + 11, 16 if slept else 7, (-hw, hw, y0 + 0.3, y1), amp=0.030 if slept else 0.012, width=0.055, length=(0.25, 0.80))
    ph1, ph2 = rng.uniform(0, 6), rng.uniform(0, 6)

    def pad(ca, cb):
        """the stitching: squares, or channels, or a duvet's big soft pockets"""
        if quilt == 'channel':
            return 0.012 * abs(math.sin(math.pi * cb / 0.12)) ** 0.6
        s = 0.34 if quilt == 'duvet' else sq
        k = abs(math.sin(math.pi * ca / s)) * abs(math.sin(math.pi * cb / s))
        return (0.030 if quilt == 'duvet' else 0.013) * k ** 0.45
    if state == 'slept':                          # the line it is thrown back along: from her side's foot end up to the far pillow
        nx, ny = near * 0.80, -0.60
        px, py = near * (-0.02 * w), y0 + 0.95
    else:
        nx, ny, px, py = 0.0, -1.0, 0.0, bt + 0.26

    def lay(ca, cb):
        """cloth coordinates (ca across, cb from its top edge) -> the point"""
        p = pad(ca, cb)
        if state == 'pushed':
            q = W2 / 2 + far * ca                 # 0 at the near hem ... W2 at the far hem
            q = W2 - q                            # 0 at the far hem
            ov = 0.90
            b = bt - 0.10 + cb * 0.94 + 0.10 * math.sin(2.2 * q + ph1)
            if q <= ov:
                a = far * (hw + ov - q)
            else:
                k = 0.42 + 0.20 * _smooth((cb - 0.3) / 1.2)
                a = far * (hw - (q - ov) * k)
            h = 0.022 + p
            on = _smooth((q - ov + 0.12) / 0.2)
            h += on * (0.050 * (0.5 + 0.5 * math.sin(2 * math.pi * q / 0.23 + 1.3 * math.sin(2.0 * cb + ph2)))) + F1(a if abs(a) < hw else hw, b) * 0.8
            hang = 0.035 * (1 + math.sin(2 * math.pi * _edge_s(a, b, hw, y1) / 0.21 + ph1))
            return dr(a, b, h, hang)
        a, b = ca, bt + cb
        s = (a - px) * nx + (b - py) * ny
        lift = 0.0
        r = 0.032 if state == 'made' else 0.045
        if s > 0.0:
            arc = math.pi * r
            if s < arc:
                g = r * math.sin(s / r)
                lift = r * (1 - math.cos(s / r))
            else:
                g = -(s - arc)
                lift = 2 * r + (0.035 * math.sin(3.4 * s + ph1) ** 2 if slept else 0.0)
            a, b = a - s * nx + g * nx, b - s * ny + g * ny
        ripple = 0.0
        if slept:                                 # pushed up folds along the fold line
            ripple = 0.030 * math.exp(-(s / 0.30) ** 2) * (0.5 + 0.5 * math.sin(2 * math.pi * ((a - px) * -ny + (b - py) * nx) / 0.26 + ph2))
        h = 0.014 + (p if s < 0 else 1.15 * p) + F1(a, b) * _smooth((hw + 0.03 - abs(a)) / 0.10 + 0.2) + lift + ripple
        sd = _edge_s(a, b, hw, y1)
        hang = (0.026 if state == 'made' else 0.038) * (1 + math.sin(2 * math.pi * sd / 0.27 + ph1 + 0.7 * math.sin(3 * sd)))
        return dr(a, b, h, hang)
    P, UV = [], []
    for i in range(na + 1):
        ca = -W2 / 2 + W2 * i / na
        row = []
        for j in range(nb + 1):
            cb = L * j / nb
            hem = 1.0 + 0.012 * math.sin(9 * ca + ph1) if j == nb else 1.0
            row.append(lay(ca, cb * hem))
        P.append(row)

    def paint(i, j):
        ca, cb = -W2 / 2 + W2 * (i + 0.5) / na, L * (j + 0.5) / nb
        if quilt == 'squares' and (int(math.floor(ca / sq)) + int(math.floor(cb / sq))) % 2 == 0:
            return quilt_col2
        return quilt_col
    # which way the sheet's upper side comes out depends on the grid's handedness: cross(d/di, d/dj) = +z here
    lining = (lambda i, j: under_col2 if int(math.floor((-W2 / 2 + W2 * (i + 0.5) / na) / 0.095)) % 3 == 0 else under_col) if under_col2 else None      # a striped lining
    D.sheet(P, th, quilt_col, under=under_col, paint=paint, under_paint=lining)
    D.emit(prefix + ("_Quilt" if quilt != 'duvet' else "_Duvet"))
    # ── a second blanket folded over the foot
    if blanket and state == 'made':
        B = Solid(xf)
        dr2 = _bed_drape(hw, y1 + 9, top + 0.055, R + 0.02, 0.0)
        for lay_ in range(2):
            g = []
            for i in range(37):
                a = -(hw + 0.24 - 0.02 * lay_) + (w + 0.48 - 0.04 * lay_) * i / 36
                g.append([dr2(a, y1 - 0.62 + 0.50 * j / 9 + 0.008 * math.sin(7 * a + ph2), 0.012 + lay_ * 0.020 + 0.006 * math.sin(11 * a + 3 * j + lay_), 0.012 * (1 + math.sin(17 * (y1 - 0.62 + 0.05 * j)))) for j in range(10)])
            B.sheet(g, 0.016, blanket_col)
        B.emit(prefix + "_Blanket")
    # ── pillows
    PL = Solid(xf)
    pw, pd, pt = (min(0.70, (w - 0.06) / pillows) if pillows > 1 else min(0.72, w - 0.14)), 0.46, 0.150
    ps = []
    for k in range(pillows):
        cu = (0.0 if pillows == 1 else (-1 if k == 0 else 1) * (w / 4.0 + 0.005))
        mine = (cu * near >= 0)
        if state == 'made':
            _pillow(PL, cu, y0 + 0.27, top + 0.004, pw, pd, pt, rng, pillow_col, dent=0.12, yaw=rng.uniform(-0.03, 0.03), tip=-0.10, open_end=1 if cu >= 0 else -1)
        else:
            _pillow(PL, cu + rng.uniform(-0.01, 0.02), y0 + 0.28 + (0.03 if mine else 0.0), top + 0.012, pw, pd, pt * (0.92 if mine else 1.0), rng, pillow_col,
                    dent=0.62 if mine else 0.20, yaw=rng.uniform(0.06, 0.14) * (1 if mine else -0.5), tip=-0.06, open_end=1 if cu >= 0 else -1)
        ps.append(xf((cu, y0 + 0.28, top + pt)))
    PL.emit(prefix + "_Pillows")
    return {'top': z0 + top + 0.04, 'pillow': ps, 'xf': xf, 'near': near, 'w': w, 'd': d}


# ════════════════════════════════════════════════════════════════ doors, and what is behind them
def _panel_leaf(S, w, h, t, col, style='six', knob=1, knob_col=BRASS, hinge_u=-1):
    """A panelled leaf standing in the plane v = 0, u from -w/2 to w/2, z from 0 to h, the same on both sides."""
    dk = _tint(col, 0.94)
    S.box((0, 0, h / 2), (w - 0.02, t * 0.46, h - 0.02), dk)
    st = min(0.115, w * 0.19)
    if style == 'six':
        rows = [(0.235, 0.80), (0.93, 1.62), (1.745, h - 0.115)]
        rails = [(0.0, 0.235), (0.80, 0.93), (1.62, 1.745), (h - 0.115, h)]
        cols = 2
    elif style == 'two':
        rows, rails, cols = [(0.235, 0.86), (1.02, h - 0.12)], [(0.0, 0.235), (0.86, 1.02), (h - 0.12, h)], 1
    else:
        rows, rails, cols = [], [(0.0, 0.10), (h - 0.05, h)], 1
    if style == 'flush':
        S.box((0, 0, h / 2), (w, t, h), col, 0.004)
    else:
        for sx in (-1, 1):
            S.box((sx * (w / 2 - st / 2), 0, h / 2), (st, t, h), col, 0.005)
        for z0, z1 in rails:
            S.box((0, 0, (z0 + z1) / 2), (w - 2 * st + 0.004, t * 0.98, z1 - z0), col, 0.005)
        if cols == 2:
            for z0, z1 in rows:
                S.box((0, 0, (z0 + z1) / 2), (st * 0.95, t * 0.98, z1 - z0 + 0.004), col, 0.005)
        for z0, z1 in rows:
            for k in range(cols):
                a0 = -w / 2 + st if k == 0 else st * 0.475
                a1 = (w / 2 - st if k == cols - 1 else -st * 0.475)
                m = 0.024
                q = [(a0 + m, z0 + m), (a1 - m, z0 + m), (a1 - m, z1 - m), (a0 + m, z1 - m)]
                for fs in (-1, 1):
                    S.prism(q, fs * t * 0.20, fs * t * 0.44, col, 'Y', top=0.80 if a1 - a0 < 0.5 else 0.88)
    if knob:
        ku = -hinge_u * (w / 2 - 0.065)
        for fs in (-1, 1):
            S.lathe((ku, fs * t / 2, 0.98), [(0.0, 0.0), (0.034, 0.0), (0.034, fs * 0.006), (0.014, fs * 0.010), (0.014, fs * 0.032), (0.030, fs * 0.040), (0.033, fs * 0.055), (0.024, fs * 0.068), (0.0, fs * 0.070)], knob_col, 14, 'Y', True)
    for z in (0.22, 1.04, h - 0.22):               # the hinges: a knuckle and its leaves
        for fs in (1,):
            S.lathe((hinge_u * (w / 2 + 0.006), fs * (t / 2 + 0.004), z - 0.045), [(0.0, 0.0), (0.010, 0.0), (0.010, 0.09), (0.0, 0.09)], knob_col, 8)


def _casing(S, w, h, out0, side, col, cw=0.085, head=0.115, foot=True):
    """Door or window trim on one wall face: two profiled legs on plinth blocks and a head with a cap. v = out0 is the
    face, `side` = +1 / -1 the way it stands off it."""
    for sx in (-1, 1):
        u = sx * (w / 2 + cw / 2 - 0.004)
        S.box((u, out0 + side * 0.010, h / 2), (cw, 0.020, h), col, 0.004)
        S.box((u + sx * cw * 0.30, out0 + side * 0.016, h / 2), (cw * 0.34, 0.032, h), col, 0.006)
        if foot:
            S.box((u + sx * 0.002, out0 + side * 0.018, 0.085), (cw + 0.012, 0.036, 0.17), col, 0.005)
    W = w + 2 * cw + 0.004
    S.box((0, out0 + side * 0.012, h + head / 2 - 0.002), (W, 0.024, head), col, 0.004)
    S.box((0, out0 + side * 0.022, h + 0.012), (W + 0.02, 0.044, 0.022), col, 0.005)
    S.box((0, out0 + side * 0.028, h + head + 0.010), (W + 0.05, 0.056, 0.026), col, 0.006)


def make_real_door(prefix, x, y, *, axis='X', hinge=-1, swing=1, open_deg=0.0, w=0.86, h=2.08, wall_t=0.20, z0=0.0,
                   col=WHITE, trim=None, knob_col=BRASS, style='six', casing=(True, True), leaf=True, tag=''):
    """A door in a CUT opening of a wall: (x, y) the middle of the opening on the wall's centre line, `axis` the way the wall
    runs. hinge -1 / +1: which end of the opening (along +axis) it hangs at. swing +1 / -1: the side of the wall it opens to
    (along the other axis). Six-panel leaf (both faces), knob, hinges, jamb with a stop, deep casing on both faces of the wall.
    Returns the leaf's free edge (x, y)."""
    trim = trim or col
    n = (0.0, 1.0) if axis == 'X' else (1.0, 0.0)
    out = (n[0] * swing, n[1] * swing)             # local v runs to the side it opens to
    xf = frame_to(x, y, out, z0)
    ux = xf((1.0, 0.0, 0.0))
    along = (ux[0] - x) if axis == 'X' else (ux[1] - y)
    hu = hinge * (1.0 if along > 0 else -1.0)      # the hinge's end in the local frame
    T = Solid(xf)
    jt = 0.024
    for sx in (-1, 1):                             # the jamb lining and the stop the leaf shuts against
        T.box((sx * (w / 2 - jt / 2), 0, h / 2), (jt, wall_t + 0.004, h), trim)
        T.box((sx * (w / 2 - jt - 0.006), wall_t / 2 - 0.062, h / 2), (0.014, 0.034, h - jt), trim)
    T.box((0, 0, h - jt / 2), (w - 2 * jt, wall_t + 0.004, jt), trim)
    T.box((0, wall_t / 2 - 0.062, h - jt - 0.006), (w - 2 * jt, 0.034, 0.014), trim)
    T.box((0, 0, 0.006), (w - 2 * jt, wall_t - 0.02, 0.012), _tint(OAK, 0.9), 0.003)        # the threshold
    if casing[0]:
        _casing(T, w, h, wall_t / 2, 1, trim)
    if casing[1]:
        _casing(T, w, h, -wall_t / 2, -1, trim)
    T.emit(prefix + "_Casing" + tag)
    if not leaf:
        return None
    lw, lh, lt = w - 2 * jt - 0.006, h - jt - 0.014, 0.040
    a = math.radians(open_deg) * (-hu)
    c, s = math.cos(a), math.sin(a)
    pu, pv = hu * (w / 2 - jt - 0.003), wall_t / 2 - lt / 2 + 0.002
    L = Solid(lambda p: xf((pu + (p[0] - hu * lw / 2) * c - p[1] * s, pv + (p[0] - hu * lw / 2) * s + p[1] * c, 0.012 + p[2])))
    _panel_leaf(L, lw, lh, lt, col, style, 1, knob_col, hu)
    L.emit(prefix + "_Leaf" + tag)
    return xf((pu - hu * lw * c, pv - hu * lw * s, 0.0))[:2]


def _picture(S, w, h, v, kind, rng):
    """What is in a frame, in low relief so that the painter sees a picture and not a hole. v = its plane, facing +v."""
    def flat(q, d, c, k=0.0):
        S.prism(q, v + k, v + k + d, c, 'Y')
    if kind == 'landscape':
        flat([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], 0.003, (0.78, 0.84, 0.88, 1.0))
        for k, (z, c) in enumerate(((0.10, (0.56, 0.64, 0.62, 1.0)), (-0.06, (0.46, 0.56, 0.40, 1.0)), (-0.24, (0.34, 0.42, 0.26, 1.0)))):
            pts = [(-w / 2 + w * i / 8, h * (z + 0.07 * math.sin(i * (0.7 + 0.2 * k) + rng.random() * 0.4 + 2 * k))) for i in range(9)]
            flat([(-w / 2, -h / 2)] + [(w / 2, -h / 2)] + list(reversed(pts)), 0.002, c, 0.003 + 0.002 * k)
        S.lathe((w * 0.22, v + 0.004, h * 0.27), [(0.0, 0.0), (0.07 * min(w, h), 0.0), (0.07 * min(w, h), 0.002), (0.0, 0.002)], (0.96, 0.86, 0.62, 1.0), 14, 'Y')
    elif kind == 'flower':
        flat([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], 0.003, (0.92, 0.90, 0.84, 1.0))
        for k in range(3):
            u0, zt = (k - 1) * w * 0.17, h * (0.16 + 0.10 * (k % 2))
            S.tube([(u0 * 0.3, v + 0.005, -h * 0.38), (u0 * 0.8, v + 0.005, -h * 0.05), (u0, v + 0.005, zt)], 0.004, (0.36, 0.48, 0.32, 1.0), 5)
            for q in range(6):
                a = q * math.pi / 3
                S.lathe((u0 + 0.055 * h * math.cos(a), v + 0.004, zt + 0.055 * h * math.sin(a)), [(0.0, 0.0), (0.038 * h, 0.0), (0.030 * h, 0.004), (0.0, 0.004)], ((0.82, 0.52, 0.50, 1.0), (0.86, 0.72, 0.42, 1.0), (0.60, 0.58, 0.78, 1.0))[k], 8, 'Y')
    elif kind == 'boat':
        flat([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], 0.003, (0.84, 0.86, 0.84, 1.0))
        flat([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, -h * 0.14), (-w / 2, -h * 0.14)], 0.002, (0.42, 0.54, 0.60, 1.0), 0.003)
        flat([(-w * 0.20, -h * 0.12), (w * 0.02, -h * 0.20), (w * 0.24, -h * 0.12)], 0.003, (0.46, 0.30, 0.22, 1.0), 0.005)
        flat([(0.0, -h * 0.09), (w * 0.18, -h * 0.09), (0.0, h * 0.32)], 0.003, (0.96, 0.95, 0.90, 1.0), 0.005)
        flat([(-w * 0.02, -h * 0.09), (-w * 0.02, h * 0.24), (-w * 0.14, -h * 0.09)], 0.003, (0.90, 0.88, 0.82, 1.0), 0.005)
    elif kind == 'bayou':                          # still water, a far bank, two cypresses with their knees and hanging moss, what they drop on the water
        flat([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], 0.003, (0.62, 0.66, 0.60, 1.0))
        flat([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, -h * 0.04), (-w / 2, -h * 0.04)], 0.002, (0.30, 0.36, 0.34, 1.0), 0.003)
        flat([(-w / 2, -h * 0.05), (w / 2, -h * 0.05)] + [(w / 2 - w * i / 9, h * (0.07 + 0.05 * math.sin(i * 1.9) + 0.03 * math.sin(i * 4.1))) for i in range(10)], 0.002, (0.36, 0.42, 0.34, 1.0), 0.004)
        for u0, k in ((-0.20, 1.0), (0.24, 0.72)):
            u0 *= w
            flat([(u0 - 0.085 * w * k, -h * 0.14 * k), (u0 + 0.085 * w * k, -h * 0.14 * k), (u0 + 0.030 * w * k, h * 0.02), (u0 + 0.020 * w * k, h * 0.46), (u0 - 0.020 * w * k, h * 0.46), (u0 - 0.030 * w * k, h * 0.02)], 0.003, (0.24, 0.24, 0.20, 1.0), 0.006)
            for sg in (-1, 1):                     # a bare limb, moss hanging from it in long threads
                q = [(u0, h * 0.25), (u0 + sg * 0.21 * w * k, h * 0.335), (u0 + sg * 0.21 * w * k, h * 0.355), (u0, h * 0.29)]
                flat(q if sg > 0 else q[::-1], 0.002, (0.24, 0.24, 0.20, 1.0), 0.0065)
                for j, (t, L) in enumerate(((0.30, 0.17), (0.48, 0.26), (0.66, 0.15), (0.84, 0.21), (0.98, 0.12))):
                    um, zt = u0 + sg * 0.21 * w * k * t, h * (0.262 + 0.085 * t)
                    flat([(um - 0.009 * w, zt), (um - 0.004 * w, zt - h * L * k), (um + 0.003 * w, zt - h * L * k * 0.92), (um + 0.010 * w, zt)], 0.002, (0.34, 0.38, 0.30, 1.0), 0.007)
            flat([(u0 + 0.115 * w * k * math.cos(2 * math.pi * i / 12) * (1 + 0.18 * math.sin(3 * i)), h * 0.425 + 0.07 * h * math.sin(2 * math.pi * i / 12) * (1 + 0.15 * math.cos(4 * i))) for i in range(12)], 0.002, (0.30, 0.36, 0.26, 1.0), 0.0085)
            flat([(u0 - 0.03 * w * k, -h * 0.40), (u0 + 0.03 * w * k, -h * 0.40), (u0 + 0.05 * w * k, -h * 0.16), (u0 - 0.05 * w * k, -h * 0.16)], 0.001, (0.22, 0.26, 0.24, 1.0), 0.005)
    elif kind == 'leaves':
        flat([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], 0.003, (0.94, 0.93, 0.88, 1.0))
        S.tube([(0, v + 0.005, -h * 0.40), (w * 0.03, v + 0.005, 0), (0, v + 0.005, h * 0.36)], 0.004, (0.34, 0.44, 0.34, 1.0), 5)
        for k in range(7):
            z, sg = -h * 0.28 + h * 0.10 * k, 1 if k % 2 else -1
            L = w * 0.26
            flat([(0, z), (sg * L * 0.45, z + h * 0.01), (sg * L, z + h * 0.10), (sg * L * 0.5, z + h * 0.10)][::sg], 0.003, (0.42, 0.54, 0.42, 1.0), 0.004)
    else:                                          # 'abstract': three bold shapes
        flat([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], 0.003, (0.90, 0.86, 0.78, 1.0))
        for k, c in enumerate(((0.78, 0.48, 0.36, 1.0), (0.36, 0.46, 0.56, 1.0), (0.84, 0.70, 0.42, 1.0))):
            S.lathe(((k - 1) * w * 0.17, v + 0.003 + 0.002 * k, h * (0.12 - 0.13 * k)), [(0.0, 0.0), (0.20 * min(w, h), 0.0), (0.20 * min(w, h), 0.003), (0.0, 0.003)], c, 18, 'Y')


def _frame(S, w, h, v, col, bar=0.045, deep=0.030, mat=0.05, picture='landscape', rng=None, mat_col=PAPER, inside=None):
    """A moulded picture frame standing off v (its back) toward +v; (0, 0) the middle; mitred corners; picture recessed."""
    rng = rng or random.Random(int(w * 1000 + h * 77))
    prof = [(0.0, 0.0), (0.0, deep * 0.72), (bar * 0.20, deep), (bar * 0.48, deep * 0.80), (bar * 0.70, deep * 0.86), (bar, deep * 0.45), (bar, 0.0)]
    V = []
    for o, p in prof:
        V += [(-w / 2 + o, v + p, -h / 2 + o), (w / 2 - o, v + p, -h / 2 + o), (w / 2 - o, v + p, h / 2 - o), (-w / 2 + o, v + p, h / 2 - o)]
    n = len(prof)
    F = [[i * 4 + k, i * 4 + (k + 1) % 4, ((i + 1) % n) * 4 + (k + 1) % 4, ((i + 1) % n) * 4 + k] for i in range(n) for k in range(4)]
    S.add(V, F, col)
    iw, ih = w - 2 * bar + 0.004, h - 2 * bar + 0.004
    S = inside or S
    S.box((0, v + 0.004, 0), (iw, 0.008, ih), mat_col)
    if picture == 'mirror':
        S.box((0, v + 0.010, 0), (iw - 0.002, 0.004, ih - 0.002), (0.70, 0.76, 0.82, 1.0))
        return
    _picture(S, max(0.04, iw - 2 * mat), max(0.04, ih - 2 * mat), v + 0.008, picture, rng)


def make_framed(prefix, point, out, w, h, *, bar=0.045, deep=0.030, mat=0.05, picture='landscape', col=WALNUT, seed=1, tilt=0.0, name=None, picture_name=None):
    """A framed picture on a wall: point (x, y, z) = its middle on the wall's face, `out` into the room. picture: landscape, flower,
    boat, bayou, leaves, abstract, mirror. picture_name = what is in the frame as a mesh of its own (a hero picture hides it by name)."""
    xf = frame_to(point[0], point[1], out, point[2])
    c, s = math.cos(tilt), math.sin(tilt)
    S = Solid(lambda p: xf((p[0] * c - p[2] * s, p[1], p[0] * s + p[2] * c)))
    I = Solid(S.xf) if picture_name else None
    _frame(S, w, h, 0.001, col, bar, deep, mat, picture, random.Random(seed), inside=I)
    if I:
        I.emit(picture_name)
    return S.emit(name or prefix + "_Frame")


def _skirt(S, a, b, out, h=0.115, t=0.018, col=WHITE):
    """A profiled baseboard from a to b (x, y) with its back on that line, standing off toward `out`."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    if L < 0.02:
        return
    d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    prof = [(0, 0), (t + 0.008, 0), (t + 0.008, 0.016), (t, 0.024), (t, h - 0.030), (t * 0.62, h - 0.018), (t * 0.62, h - 0.006), (t * 0.3, h), (0, h)]
    V = []
    for e in (a, b):
        V += [(e[0] + out[0] * p, e[1] + out[1] * p, z) for p, z in prof]
    n = len(prof)
    S.add(V, [list(reversed(range(n))), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], col)


def make_skirting(prefix, runs, *, h=0.115, t=0.018, col=WHITE, z0=0.0):
    """Profiled baseboards in one mesh. runs: [((x0, y0), (x1, y1), out)] with the line on the wall's face, `out` into the room; leave gaps at doors."""
    S = Solid(lambda p: (p[0], p[1], z0 + p[2]))
    for a, b, out in runs:
        _skirt(S, a, b, _DIR[out] if isinstance(out, str) else out, h, t, col)
    return S.emit(prefix + "_Baseboard")


def _ceiling_light(S, u, v, z, r=0.17, metal=BRASS):
    S.lathe((u, v, z), [(0.0, 0.0), (r * 0.55, 0.0), (r * 0.60, -0.030), (r * 0.30, -0.040), (0.0, -0.040)][::-1], metal, 18)
    S.lathe((u, v, z), [(0.0, -0.150), (r * 0.30, -0.146), (r * 0.72, -0.118), (r * 0.98, -0.070), (r, -0.036), (r * 0.6, -0.030), (0.0, -0.030)], (0.96, 0.94, 0.88, 1.0), 18)
    S.lathe((u, v, z), [(0.0, -0.178), (0.010, -0.172), (0.016, -0.160), (0.010, -0.148), (0.0, -0.146)], metal, 10)


def make_hall_stub(prefix, x, y, out, *, wall_t=0.20, a0=-3.0, a1=3.0, width=1.10, ceil=2.44, door_w=0.86, door_h=2.08, wall_col=(0.87, 0.84, 0.77, 1.0), floor_col=(0.62, 0.50, 0.36, 1.0),
                   trim=WHITE, runner=True, across=(0.95,), near=(), pictures=3, table=-0.95, basket=None, lamp=True, end='wall', open_across=None, seed=3, plank=True):
    """The hallway behind a door: (x, y) = the middle of that door's opening on its wall's centre line; `out` = away from the
    room, into the hall. It runs along the wall from a0 to a1 (metres from the door, along the hall's own u: to the RIGHT of
    someone who walks out of the room), `width` wide, with floor, walls, ceiling, baseboards, framed pictures, a runner, a
    small table with a lamp and a bowl (table = its u, None for none), a laundry basket (basket = its u), a ceiling light, and
    other doors: across = their u on the far wall, near = on the room's side. open_across = u of a doorway left open on the
    far wall, with a piece of a dim room behind it. end = 'wall' or 'window' (at a1)."""
    xf = frame_to(x, y, out)
    rng = random.Random(seed * 31 + 7)
    vn, vf = wall_t / 2, wall_t / 2 + width
    S = Solid(xf)
    L = a1 - a0
    S.box(((a0 + a1) / 2, (vn + vf) / 2, -0.05), (L + 0.30, width + 0.30, 0.10), _tint(floor_col, 0.8))
    S.emit(prefix + "_Hall_Base_Slab_Dark")
    B = Solid(xf)
    if plank:                                      # boards along the hall, each a finger's breadth proud of its joint
        n = max(4, int(width / 0.125))
        for k in range(n):
            pw, u, first = width / n, a0, True
            while u < a1 - 1e-6:
                ln = min(a1 - u, (rng.uniform(0.3, 1.1) if first else rng.uniform(1.0, 1.7)))
                if a1 - u - ln < 0.25:
                    ln = a1 - u
                B.box((u + ln / 2, vn + pw * (k + 0.5), 0.0), (ln - 0.005, pw - 0.006, 0.012), _tint(floor_col, rng.uniform(0.90, 1.08)))
                u, first = u + ln, False
    B.emit(prefix + "_Hall_Floor")
    W = Solid(xf)

    def wall(v, side, doors):
        """a wall face at v, seen from `side`; doors [(u, w, h)] are cut out"""
        t = 0.02 if side > 0 else 0.10
        vc = v - side * t / 2 + side * (0.004 if side > 0 else 0.0)
        cuts = sorted((u - w_ / 2, u + w_ / 2, h_) for u, w_, h_ in doors)
        u = a0
        for c0, c1, ch in cuts:
            if c0 > u:
                W.box(((u + c0) / 2, vc, ceil / 2), (c0 - u, t, ceil), wall_col)
            W.box(((c0 + c1) / 2, vc, (ch + ceil) / 2), (c1 - c0, t, ceil - ch), wall_col)
            u = c1
        if a1 > u:
            W.box(((u + a1) / 2, vc, ceil / 2), (a1 - u, t, ceil), wall_col)
    far_doors = [(u, door_w, door_h) for u in across]
    if open_across is not None:
        far_doors = [d_ for d_ in far_doors if abs(d_[0] - open_across) > 0.1] + [(open_across, door_w, door_h)]
    near_doors = [(0.0, door_w, door_h)] + [(u, door_w, door_h) for u in near]
    wall(vn, 1, near_doors)
    wall(vf, -1, far_doors)
    for u, s in ((a0, 1), (a1, -1)):
        if u == a1 and end == 'window':
            W.box((u + 0.05, (vn + vf) / 2, 0.45), (0.10, width + 0.2, 0.90), wall_col)
            W.box((u + 0.05, (vn + vf) / 2, (2.02 + ceil) / 2), (0.10, width + 0.2, ceil - 2.02), wall_col)
            for sg in (-1, 1):
                W.box((u + 0.05, (vn + vf) / 2 + sg * (0.36 + (width / 2 + 0.1 - 0.36) / 2), 1.46), (0.10, width / 2 + 0.1 - 0.36, 1.12), wall_col)
        else:
            W.box((u - s * 0.05, (vn + vf) / 2, ceil / 2), (0.10, width + 0.2, ceil), wall_col)
    W.box(((a0 + a1) / 2, (vn + vf) / 2, ceil + 0.05), (L + 0.2, width + 0.24, 0.10), (0.94, 0.94, 0.92, 1.0))
    W.emit(prefix + "_Hall_Wall")
    T = Solid(xf)
    def runs(doors):
        u, r = a0, []
        for c in sorted(doors):
            r.append((u, c[0] - c[1] / 2 - 0.09))
            u = c[0] + c[1] / 2 + 0.09
        return r + [(u, a1)]
    for u0, u1 in runs(near_doors):
        _skirt(T, (u0, vn + 0.004), (u1, vn + 0.004), (0, 1), col=trim)
    for u0, u1 in runs(far_doors):
        _skirt(T, (u0, vf), (u1, vf), (0, -1), col=trim)
    _skirt(T, (a0, vn), (a0, vf), (1, 0), col=trim)
    _skirt(T, (a1, vn), (a1, vf), (-1, 0), col=trim)
    if end == 'window':
        for sg in (-1, 1):
            T.box((a1 - 0.012, (vn + vf) / 2 + sg * 0.40, 1.46), (0.030, 0.09, 1.30), trim, 0.006)
            T.box((a1 - 0.012, (vn + vf) / 2, 1.46 + sg * 0.60), (0.034, 0.89, 0.09), trim, 0.006)
        T.box((a1 + 0.04, (vn + vf) / 2, 1.46), (0.05, 0.72, 0.04), trim)
        T.box((a1 + 0.04, (vn + vf) / 2, 1.46), (0.05, 0.03, 1.12), trim)
        T.box((a1 - 0.05, (vn + vf) / 2, 0.88), (0.12, 0.94, 0.035), trim, 0.008)
    T.emit(prefix + "_Hall_Baseboard")
    for k, u in enumerate(across):
        if open_across is None or abs(u - open_across) > 0.1:
            _shut_door(xf, prefix + f"_Hall_Door_{k}", u, vf, -1, door_w, door_h, trim)
    for k, u in enumerate(near):
        _shut_door(xf, prefix + f"_Hall_Near_Door_{k}", u, vn + 0.004, 1, door_w, door_h, trim)
    if open_across is not None:                    # a doorway and what is through it: a dim room, a chest, a lamp, a window's shape
        O = Solid(xf)
        _casing(O, door_w, door_h, 0.0, -1, trim)
        O.v = [p for p in O.v]
        O2 = Solid(lambda p: xf((p[0] + open_across, p[1] + vf, p[2])))
        _casing(O2, door_w, door_h, 0.0, -1, trim)
        for sx in (-1, 1):
            O2.box((sx * (door_w / 2 - 0.012), 0.05, door_h / 2), (0.024, 0.10, door_h), trim)
        O2.box((0, 0.05, door_h - 0.012), (door_w, 0.10, 0.024), trim)
        O2.emit(prefix + "_Hall_Open_Casing")
        R = Solid(lambda p: xf((p[0] + open_across, p[1] + vf + 0.10, p[2])))
        R.box((0, 1.4, -0.03), (3.2, 2.8, 0.06), _tint(floor_col, 0.92))
        R.box((0, 2.85, ceil / 2), (3.2, 0.10, ceil), _tint(wall_col, 0.94))
        for sx in (-1, 1):
            R.box((sx * 1.65, 1.4, ceil / 2), (0.10, 3.0, ceil), _tint(wall_col, 0.90))
        R.box((0, 1.4, ceil + 0.05), (3.3, 3.0, 0.10), WHITE)
        R.emit(prefix + "_Hall_Room_Wall")
        make_real_dresser(prefix + "_Hall_Room_Dresser", *xf((open_across + 0.10, vf + 0.10 + 2.80 - 0.0, 0))[:2], _opp(out), w=1.0, d=0.45, h=0.80, cols=2, rows=3, seed=seed + 4)
        make_framed(prefix + "_Hall_Room_Picture", xf((open_across + 0.10, vf + 0.10 + 2.80, 1.45)), _opp(out), 0.62, 0.48, picture='flower', seed=seed)
    P = Solid(xf)
    busy = [d_[0] for d_ in far_doors]
    spots, u = [], a0 + 0.55
    while u < a1 - 0.35 and len(spots) < pictures:
        if all(abs(u - b) > 0.80 for b in busy):
            spots.append(u)
            u += 0.62
        else:
            u += 0.14
    P = Solid()
    for k, u in enumerate(spots):
        fw, fh = ((0.34, 0.42), (0.44, 0.34), (0.30, 0.38))[k % 3]
        fx = frame_to(*xf((u, vf - 0.001, 0))[:2], _opp(out), 1.52 + 0.05 * (k % 2))
        Q = Solid(fx)
        _frame(Q, fw, fh, 0.0, (WALNUT, WHITE, OAK_DK)[k % 3], 0.036, 0.030, 0.035, ('leaves', 'landscape', 'flower', 'boat')[(k + seed) % 4], rng)
        n0 = len(P.v)
        P.v += Q.v; P.f += [[i + n0 for i in f] for f in Q.f]; P.c += Q.c; P.s += Q.s
    P.emit(prefix + "_Hall_Frame")
    if runner:
        make_rug(prefix + "_Hall_Rug", *xf(((a0 + a1) / 2, (vn + vf) / 2, 0))[:2], (L - 0.9) if abs(_DIR[out][1]) > 0.5 else 0.66, 0.66 if abs(_DIR[out][1]) > 0.5 else (L - 0.9), z0=0.006, col=(0.56, 0.36, 0.32, 1.0), seed=seed, corner=None)
    if table is not None:
        H = Solid(lambda p: xf((p[0] + table, vf - 0.03 - p[1], p[2])))      # local v from the far wall back into the hall
        H.box((0, 0.13, 0.755), (0.70, 0.27, 0.028), WALNUT, 0.008)
        H.box((0, 0.13, 0.680), (0.62, 0.21, 0.11), _tint(WALNUT, 0.9), 0.004)
        H.box((0, 0.246, 0.680), (0.26, 0.018, 0.075), WALNUT, 0.006)
        H.lathe((0, 0.255, 0.680), [(0.0, 0.0), (0.008, 0.0), (0.014, 0.016), (0.0, 0.022)], BRASS, 8, 'Y')
        for sx in (-1, 1):
            for v in (0.045, 0.215):
                H.lathe((sx * 0.29, v, 0.0), [(0.012, 0.0), (0.018, 0.03), (0.012, 0.08), (0.017, 0.40), (0.022, 0.52), (0.016, 0.56), (0.022, 0.63)], WALNUT, 8)
        H.box((0, 0.13, 0.20), (0.60, 0.20, 0.022), WALNUT, 0.005)
        H.emit(prefix + "_Hall_Table")
        O = Solid(lambda p: xf((p[0] + table, vf - 0.03 - p[1], p[2])))
        _lamp(O, -0.20, 0.12, 0.769, 0.40)
        _thing(O, 'bowl', 0.12, 0.15, 0.769, rng)
        _thing(O, 'photo', 0.24, 0.08, 0.769, rng, face=1)
        _thing(O, 'basket', -0.10, 0.13, 0.211, rng)
        _thing(O, 'books', 0.17, 0.13, 0.211, rng)
        O.emit(prefix + "_Hall_Things")
    if basket is not None:
        make_basket(prefix + "_Hall_Basket", *xf((basket, vf - 0.27, 0))[:2], r=0.20, h=0.42, clothes=True, seed=seed + 2)
    if lamp:
        C = Solid(xf)
        for u in ((a0 + a1) / 2 + 0.4,) if L < 4.5 else (a0 + L * 0.27, a0 + L * 0.77):
            _ceiling_light(C, u, (vn + vf) / 2, ceil)
        C.box((a0 + L * 0.52, (vn + vf) / 2, ceil - 0.012), (0.36, 0.36, 0.024), WHITE, 0.006)         # the return-air grille
        for k in range(7):
            C.box((a0 + L * 0.52, (vn + vf) / 2 - 0.135 + 0.045 * k, ceil - 0.028), (0.30, 0.020, 0.012), _tint(WHITE, 0.82))
        C.emit(prefix + "_Hall_Light")
    return xf


def _opp(out):
    return {'+X': '-X', '-X': '+X', '+Y': '-Y', '-Y': '+Y'}[out]


def _shut_door(xf, name, u, v, side, w, h, col):
    """a shut door on a wall face (nothing cut): the casing and a leaf sunk 1 cm behind the trim"""
    S = Solid(lambda p: xf((p[0] + u, v + p[1], p[2])))
    _casing(S, w, h, 0.0, side, col)
    S.emit(name + "_Casing")
    L = Solid(lambda p: xf((p[0] + u, v + side * 0.004 + p[1], p[2] + 0.01)))
    _panel_leaf(L, w - 0.01, h - 0.015, 0.030, col)
    L.emit(name + "_Leaf")


# ════════════════════════════════════════════════════════════════ clothes
def _garment(S, kind, u, v, z, col, rng, turn=0.0, hanger=True, hw_col=IRON):
    """A garment on a hanger: the rail runs along u at height z, the garment hangs ACROSS it (its width along v), turned by
    `turn`. kinds: shirt, polo, tee, hoodie, dress, coat, trousers, skirt."""
    c, s = math.cos(turn), math.sin(turn)

    def P(a, b, h):                                # a: through the cloth (along the rail), b: across the shoulders, h: up
        return (u + a * c - b * s, v + a * s + b * c, z + h)
    ph = rng.random() * 6.28
    if hanger:
        S.tube([P(0, 0, -0.105), P(0, 0, -0.035), P(0, 0.020, -0.005), P(0, 0.022, 0.020), P(0, 0.0, 0.033), P(0, -0.020, 0.018)], 0.0055, hw_col, 6)
        S.limb([P(0, -0.20, -0.165), P(0, -0.10, -0.120), P(0, 0, -0.100), P(0, 0.10, -0.120), P(0, 0.20, -0.165)], (0.009, 0.013), (0.56, 0.42, 0.28, 1.0), 6, wob=0.0)
    if kind == 'trousers':
        L = 0.62 + rng.uniform(0, 0.08)
        S.tube([P(0, -0.19, -0.165), P(0, 0.19, -0.165)], 0.010, (0.56, 0.42, 0.28, 1.0), 6)
        for sd in (-1, 1):                         # folded over the bar: a front fall and a back fall
            g = [[P(sd * (0.018 + 0.006 * math.sin(3 * i + ph) * j / 9 + 0.010 * j / 9), -0.17 + 0.34 * i / 10, -0.150 - (L if sd > 0 else L * 0.86) * j / 9) for j in range(10)] for i in range(11)]
            S.sheet(g, 0.018, col)
        g = [[P(0.030 * math.sin(math.pi * (j / 6 - 0.5)), -0.17 + 0.34 * i / 10, -0.152 + 0.022 * math.cos(math.pi * (j / 6 - 0.5))) for j in range(7)] for i in range(11)]
        S.sheet(g, 0.012, col)
        return
    if kind == 'skirt':
        rows, half = ((0.0, 0.16, 0.030), (0.10, 0.17, 0.040), (0.35, 0.20, 0.050), (0.60, 0.24, 0.062)), 0.16
        z_top = -0.155
    else:
        long = {'shirt': 0.74, 'polo': 0.68, 'tee': 0.64, 'hoodie': 0.66, 'dress': 1.04, 'coat': 1.02}.get(kind, 0.70) * rng.uniform(0.96, 1.05)
        th = {'hoodie': 0.055, 'coat': 0.062, 'dress': 0.030}.get(kind, 0.034)
        half = {'coat': 0.235, 'hoodie': 0.235, 'dress': 0.185}.get(kind, 0.220)
        z_top = -0.075
        waist = {'dress': 0.70}.get(kind, 0.96)
        flare = {'dress': 1.55, 'coat': 1.10}.get(kind, 1.00)
        rows = [(0.0, 0.055, 0.022), (0.015, 0.085, 0.034), (0.050, half * 0.62, th * 0.8), (0.105, half, th), (0.20, half * 1.0, th * 1.15),
                (long * 0.42, half * waist * 0.98, th * 1.05), (long * 0.62, half * (waist * 0.5 + flare * 0.5), th * 1.2), (long * 0.82, half * flare * 0.96, th * 1.35), (long, half * flare, th * 1.45)]
    m = 28
    rings = []
    zl = rows[-1][0]
    for d, hb, ha in rows:
        r = []
        k = _smooth((d - 0.10) / 0.45)
        for q in range(m):
            t = 2 * math.pi * q / m
            sb, ca_ = math.copysign(abs(math.cos(t)) ** 0.75, math.cos(t)), math.sin(t)
            fold = 1.0 + 0.55 * k * math.sin(5 * t + ph + 1.2 * d) * abs(ca_)
            sag = 0.0 if d > 0.12 else -0.10 * abs(sb) * min(1.0, d / 0.05) * 0.35
            r.append(P(ha * ca_ * fold, hb * sb, z_top - d + sag + (0.010 * math.sin(3 * t + ph) if d == zl else 0.0)))
        rings.append(r)
    S.loft(rings, col)
    if kind == 'skirt':
        S.box(P(0, 0, z_top - 0.015), (0.07, 0.33, 0.04), _tint(col, 0.8), 0.008, yaw=turn)
        return
    slen = {'polo': 0.22, 'tee': 0.20, 'dress': 0.0, 'coat': 0.60, 'hoodie': 0.58}.get(kind, 0.56)
    r0 = {'coat': 0.075, 'hoodie': 0.072}.get(kind, 0.064)
    if slen:
        for sg in (-1, 1):
            n = 7
            path, rad = [], []
            for i in range(n):
                f = i / (n - 1.0)
                path.append(P(0.012 * math.sin(3 * f + ph), sg * (half * 0.86 + 0.055 * _smooth(f * 2.4) + 0.010 * math.sin(5 * f + ph)), z_top - 0.075 - slen * f))
                rad.append((r0 * (1.0 - 0.30 * f) * (1 + 0.07 * math.sin(9 * f + ph)), r0 * (0.62 - 0.12 * f)))
            S.limb(path, rad, col, 10, flat=(c, s, 0.0), wob=0.10, rng=rng)
            if kind in ('hoodie', 'coat', 'shirt'):
                S.limb([path[-1], _add(path[-1], (0, 0, -0.045))], (r0 * 0.60, r0 * 0.46), _tint(col, 0.86), 10, flat=(c, s, 0.0))
            else:
                S.limb([_add(path[-1], (0, 0, 0.012)), _add(path[-1], (0, 0, -0.012))], (r0 * 0.76, r0 * 0.56), _tint(col, 0.84), 10, flat=(c, s, 0.0))
    dk = _tint(col, 0.82)
    if kind in ('shirt', 'polo'):                  # the collar's two wings and the placket
        for sg in (-1, 1):
            S.box(P(0.030, sg * 0.040, z_top - 0.020), (0.016, 0.075, 0.050), dk, 0.004, yaw=turn, roll=sg * 0.55)
        S.box(P(0.0, 0, z_top + 0.002), (0.050, 0.110, 0.034), dk, 0.010, yaw=turn)
        S.box(P(0.040, 0, z_top - (0.12 if kind == 'polo' else 0.36)), (0.010, 0.032, 0.16 if kind == 'polo' else 0.60), dk, 0.002, yaw=turn)
    elif kind == 'hoodie':
        S.lathe(P(-0.030, 0, z_top - 0.10), [(0.0, 0.0), (0.075, 0.01), (0.105, 0.06), (0.095, 0.12), (0.060, 0.14), (0.05, 0.10), (0.0, 0.08)], dk, 12, 'Z', True)
        S.box(P(0.070, 0, z_top - 0.46), (0.020, 0.26, 0.15), dk, 0.008, yaw=turn)
        for sg in (-1, 1):
            S.tube([P(0.055, sg * 0.030, z_top - 0.05), P(0.072, sg * 0.036, z_top - 0.16), P(0.074, sg * 0.032, z_top - 0.24)], 0.0055, PAPER, 5)
    elif kind == 'coat':
        for sg in (-1, 1):
            S.box(P(0.052, sg * 0.060, z_top - 0.14), (0.016, 0.085, 0.24), dk, 0.005, yaw=turn, roll=sg * 0.30)
            S.box(P(0.080, sg * 0.130, z_top - 0.62), (0.014, 0.13, 0.05), dk, 0.004, yaw=turn)
        for k in range(3):
            S.lathe(P(0.080, 0.02, z_top - 0.36 - 0.14 * k), [(0.0, -0.006), (0.014, -0.004), (0.014, 0.004), (0.0, 0.006)], DARK, 8, 'X')
    else:
        S.limb([P(0, -0.075, z_top - 0.002), P(0.028, 0, z_top - 0.036), P(0, 0.075, z_top - 0.002)], (0.012, 0.014), dk, 6, wob=0.0)


def _clothes_rail(S, C, u0, u1, v, z, rng, kinds, gap=0.095, rail_col=(0.76, 0.76, 0.78, 1.0), empty=2):
    """a rail from u0 to u1 with clothes on it, some gaps, a couple of empty hangers"""
    S.tube([(u0, v, z), (u1, v, z)], 0.016, rail_col, 10)
    for u in (u0 + 0.004, u1 - 0.004):
        S.lathe((u, v, z), [(0.0, -0.008), (0.030, -0.008), (0.030, 0.008), (0.0, 0.008)], rail_col, 12, 'X')
    u, k = u0 + 0.10, 0
    while u < u1 - 0.08:
        kind = kinds[k % len(kinds)]
        _garment(C, kind, u, v, z + 0.016 - 0.033, CLOTHES[(k * 3 + rng.randrange(3)) % len(CLOTHES)], rng, turn=rng.uniform(-0.16, 0.16))
        u += gap * rng.uniform(0.85, 1.25) + {'coat': 0.045, 'hoodie': 0.035}.get(kind, 0.0) + (0.13 if rng.random() < 0.13 else 0.0)
        k += 1


def make_garment(prefix, x, y, z, out, kind, *, col=None, seed=1, flat_to_wall=True, name=None):
    """One garment on its hanger, hung on a hook on a wall or on a door's top edge: (x, y, z) the hook. Its front faces `out`."""
    rng = random.Random(seed)
    xf = frame_to(x, y, out)
    S = Solid(xf)
    _garment(S, kind, 0.0, 0.055 if flat_to_wall else 0.0, z, col or CLOTHES[seed % len(CLOTHES)], rng, turn=math.pi / 2)
    return S.emit(name or prefix + "_Garment")


def _crumple(S, u, v, z, rx, ry, h, col, seed, yaw=0.0, n=22):
    """A dropped piece of cloth: a low mound of sharp folds with a wandering outline, closed underneath."""
    r = random.Random(seed)
    F = Folds(seed + 3, 9, (-rx, rx, -ry, ry), amp=min(0.040, h * 0.26), width=0.034, length=(rx * 0.5, rx * 1.4))
    ph = [r.uniform(0, 6.28) for _ in range(4)]
    c, s = math.cos(yaw), math.sin(yaw)
    rings = 9
    V, FF = [], []

    def at(t, k):
        e = 1.0 + 0.13 * math.sin(2 * t + ph[0]) + 0.09 * math.sin(3 * t + ph[1]) + 0.06 * math.sin(7 * t + ph[2])
        a, b = rx * e * k * math.cos(t), ry * e * k * math.sin(t)
        return a, b
    for q in range(rings + 1):
        k = q / float(rings)
        for i in range(n):
            t = 2 * math.pi * i / n
            a, b = at(t, k)
            hh = h * (1.0 - k ** 2.4) ** 0.7 * (0.90 + 0.10 * k * math.sin(3 * t + ph[3])) + F(a, b) * (1.0 - k ** 5)
            V.append((u + a * c - b * s, v + a * s + b * c, z + 0.012 * (1 if q == rings else 1) + max(0.0, hh)))
    base = len(V)
    for i in range(n):
        t = 2 * math.pi * i / n
        a, b = at(t, 0.97)
        V.append((u + a * c - b * s, v + a * s + b * c, z))
    for q in range(rings):
        for i in range(n):
            j = (i + 1) % n
            FF.append([q * n + i, q * n + j, (q + 1) * n + j, (q + 1) * n + i])
    for i in range(n):
        j = (i + 1) % n
        FF.append([rings * n + i, rings * n + j, base + j, base + i])
    FF.append([base + i for i in range(n)])
    FF.append([i for i in reversed(range(n))])
    S.add(V, FF, col, True)


def _jeans(S, u, v, z, yaw, col, rng, lie=0.0):
    """A pair of jeans dropped in a pile: the waistband standing open, one leg doubled back over the other. Never two legs
    lying straight out: with a shirt beside them that reads as somebody on the floor."""
    c, s = math.cos(yaw), math.sin(yaw)
    P = lambda a, b, h: (u + a * c - b * s, v + a * s + b * c, z + h)
    r = [(0.100, 0.058), (0.096, 0.056), (0.088, 0.052), (0.084, 0.064), (0.078, 0.050), (0.076, 0.044), (0.078, 0.040)]
    one = [P(0.02, -0.075, 0.070), P(0.14, -0.105, 0.066), P(0.27, -0.090, 0.064), P(0.345, 0.010, 0.080), P(0.265, 0.110, 0.075), P(0.140, 0.165, 0.060), P(0.030, 0.215, 0.045)]
    two = [P(0.02, 0.075, 0.100), P(0.12, 0.060, 0.130), P(0.22, -0.030, 0.158), P(0.235, -0.150, 0.150), P(0.170, -0.245, 0.092), P(0.075, -0.290, 0.055), P(-0.030, -0.300, 0.045)]
    for path in (one, two):
        S.limb(path, r, col, 12, wob=0.12, rng=rng)
        d = _sub(path[-1], path[-2])
        k = 0.022 / (math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2) or 1.0)
        S.limb([_add(path[-1], d, -k), _add(path[-1], d, k)], (0.083, 0.045), _tint(col, 1.22), 12)
    S.limb([P(-0.11, 0, 0.088), P(-0.01, 0, 0.088), P(0.08, 0, 0.080)], [(0.178, 0.078), (0.178, 0.076), (0.165, 0.066)], col, 16, wob=0.07, rng=rng)
    S.limb([P(-0.142, 0, 0.094), P(-0.105, 0, 0.092)], [(0.186, 0.088), (0.186, 0.086)], _tint(col, 0.78), 16)


def _tee_flat(S, u, v, z, yaw, col, rng, long_=False):
    """A shirt thrown down: its body in folds, two sleeves flung out, the neck's ring."""
    c, s = math.cos(yaw), math.sin(yaw)
    P = lambda a, b, h: (u + a * c - b * s, v + a * s + b * c, z + h)
    F = Folds(rng.random() * 1e6, 12, (-0.32, 0.32, -0.24, 0.24), amp=0.030, width=0.028, length=(0.12, 0.40))
    g = [[P(-0.30 + 0.60 * i / 16, (-0.23 + 0.46 * j / 12) * (1.0 + 0.10 * math.sin(4 * i / 16.0 * 3)), 0.018 + F(-0.30 + 0.60 * i / 16, -0.23 + 0.46 * j / 12)) for j in range(13)] for i in range(17)]
    S.sheet(g, 0.014, col)
    for sg in (-1, 1):
        L = 0.46 if long_ else 0.17
        path = [P(-0.20, sg * 0.20, 0.035), P(-0.20 + 0.10 * L, sg * (0.24 + L * 0.35), 0.040), P(-0.20 + 0.50 * L, sg * (0.25 + L * 0.62), 0.034), P(-0.20 + 0.95 * L, sg * (0.24 + L * 0.66), 0.030)]
        S.limb(path, [(0.085, 0.032), (0.078, 0.034), (0.068, 0.030), (0.062, 0.026)], col, 10, wob=0.12, rng=rng)
    S.limb([P(-0.31, 0, 0.032), P(-0.285, 0, 0.034)], [(0.082, 0.026), (0.088, 0.030)], _tint(col, 0.8), 12)


def make_clothes_heap(prefix, x, y, *, r=0.40, h=0.24, z0=0.0, seed=1, jeans=True, name=None):
    """A heap of worn clothes on the floor: crumpled things over one another, a pair of jeans doubled over, a shirt, a
    sock. (x, y) the middle; it reaches about r + 0.20 m."""
    rng = random.Random(seed * 101 + 5)
    S = Solid(lambda p: (x + p[0], y + p[1], z0 + p[2]))
    a0 = rng.uniform(0, 6.28)
    q = lambda k, a: (r * k * math.cos(a0 + a), r * k * math.sin(a0 + a))
    _crumple(S, 0.0, 0.0, 0.0, r * 0.92, r * 0.78, h * 0.50, CLOTHES[(seed + 1) % 10], seed + 21, a0 + 0.6)
    x1, y1 = q(0.62, 2.3)
    _tee_flat(S, x1, y1, 0.012, a0 + 1.0, CLOTHES[(seed + 6) % 10], rng, False)
    x1, y1 = q(0.55, 4.2)
    _crumple(S, x1, y1, 0.0, r * 0.52, r * 0.46, h * 0.46, CLOTHES[(seed + 7) % 10], seed + 41, a0)
    if jeans:
        x1, y1 = q(0.16, 0.4)
        _jeans(S, x1, y1, h * 0.26, a0 + 0.4, CLOTHES[0], rng)
    x1, y1 = q(0.30, 3.3)
    _crumple(S, x1, y1, h * 0.36, r * 0.50, r * 0.42, h * 0.48, CLOTHES[(seed + 2) % 10], seed + 33, a0 + 1.7)
    a = a0 + 5.3                                   # a sock, on its own
    S.limb([(r * 1.10 * math.cos(a), r * 1.10 * math.sin(a), 0.030), (r * 1.30 * math.cos(a + 0.05), r * 1.30 * math.sin(a + 0.05), 0.032), (r * 1.42 * math.cos(a + 0.25), r * 1.42 * math.sin(a + 0.25), 0.030)],
           [(0.040, 0.026), (0.044, 0.028), (0.036, 0.024)], PAPER, 8, wob=0.12, rng=rng)
    return S.emit(name or prefix + "_Clothes_Heap_Garment")


def _hood(S, P, col, rng):
    """A hood hanging down a back: a soft pouch, wide at the neck, its rim falling in a curve in front of the hollow.
    P(across, out from the back, up) -> point; (0, 0, 0) the middle of the neck."""
    ph = rng.uniform(0, 6.28)
    rows = ((0.0, 0.118, 0.018, 0.012), (-0.035, 0.132, 0.034, 0.028), (-0.090, 0.138, 0.048, 0.040), (-0.150, 0.124, 0.052, 0.044), (-0.205, 0.094, 0.044, 0.036), (-0.245, 0.052, 0.028, 0.024), (-0.262, 0.018, 0.012, 0.016))
    S.loft([[P(hw * math.cos(t) * (1 + 0.03 * math.sin(3 * t + ph)), o + d * math.sin(t) * (1 + 0.22 * math.sin(4 * t + ph + 9 * z)), z + 0.010 * math.sin(2 * t + ph)) for t in [2 * math.pi * q / 22 for q in range(22)]] for z, hw, d, o in rows], col)
    for k, (dip, o, r) in enumerate(((0.085, 0.066, 0.016), (0.125, 0.082, 0.012))):       # the rim, and a fold under it
        S.limb([P(-0.126 * math.cos(math.pi * i / 10.0), 0.012 + o * math.sin(math.pi * i / 10.0), -0.004 - dip * math.sin(math.pi * i / 10.0)) for i in range(11)], (r, r * 0.8), _tint(col, 0.90 - 0.04 * k), 8, wob=0.06, rng=rng)


def make_cloth_over(prefix, x, y, z, along, *, kind='hoodie', bar=0.04, w=0.40, front=0.50, back=0.30, face=None, col=None, seed=1, name=None):
    """A garment thrown over a chair's back, a bed's foot, a rail: (x, y, z) the middle of the bar's TOP edge, `along` 'X' or
    'Y' the way the bar runs, `bar` its thickness; `face` the side the long fall hangs on. kinds: hoodie, shirt, jeans, towel, robe."""
    rng = random.Random(seed * 37 + 11)
    out = face or ('+Y' if along == 'X' else '+X')
    xf = frame_to(x, y, out)
    col = col or CLOTHES[seed % len(CLOTHES)]
    S = Solid(xf)
    ph = rng.uniform(0, 6.28)
    R = bar / 2 + 0.014
    n, m = 34, 26
    FO = Folds(seed + 71, 9, (-w / 2, w / 2, 0.0, front), amp=0.016, width=0.030, length=(0.10, 0.34), angle=1.3, spread=0.9)
    total = front + back + math.pi * R
    G_ = []
    for i in range(m + 1):
        t = -1.0 + 2.0 * i / m
        row = []
        for j in range(n + 1):
            q = total * j / n
            if q < back:
                d, v0, z_ = back - q, -R, z - (back - q)
            elif q < back + math.pi * R:
                a = (q - back) / R
                d, v0, z_ = 0.0, -R * math.cos(a), z + 0.008 + R * math.sin(a) - 0.0
            else:
                d = q - back - math.pi * R
                v0, z_ = R, z - d
            k = _smooth(d / 0.30)
            wide = w / 2 * (0.86 + 0.16 * k + 0.03 * math.sin(6 * d + ph))
            f = k * (0.024 * math.sin(2.7 * math.pi * t + ph + 1.4 * d) + 0.013 * math.sin(5.3 * t + 1.7 * ph - 3.0 * d)) + FO(t * w / 2, d) * _smooth(d / 0.06)
            sg = 1 if v0 > 0 else -1
            row.append((t * wide, v0 + (sg * (abs(f) + 0.012 * k) if d > 0 else 0.0), z_ + (0.012 * math.sin(5 * t + ph) if j in (0, n) else 0.0) + (0.006 * math.sin(8 * t + ph) if d == 0 else 0.0)))
        G_.append(row)
    S.sheet(G_, 0.016, col)
    if kind in ('hoodie', 'shirt', 'robe'):
        for sg in (-1, 1):
            L = 0.52
            path = [(sg * w * 0.42, -R * 0.2, z + 0.010), (sg * (w * 0.50 + 0.020), 0.030, z - 0.07), (sg * (w * 0.50 + 0.030), 0.050, z - 0.24), (sg * (w * 0.50 + 0.015), 0.046, z - 0.40), (sg * (w * 0.50 + 0.022), 0.040, z - L)]
            S.limb(path, [(0.060, 0.030), (0.062, 0.040), (0.054, 0.036), (0.048, 0.034), (0.044, 0.030)], col, 10, flat=(0, 1, 0), wob=0.10, rng=rng)
            S.limb([path[-1], _add(path[-1], (0, 0, -0.045))], (0.040, 0.028), _tint(col, 0.84), 10, flat=(0, 1, 0))
        if kind == 'hoodie':
            _hood(S, lambda a, b, c_: (a, R + 0.022 + b, z - 0.015 + c_), _tint(col, 0.92), rng)
        else:
            S.limb([(-0.085, R + 0.010, z - 0.030), (0.0, R + 0.030, z - 0.065), (0.085, R + 0.010, z - 0.030)], (0.018, 0.016), _tint(col, 0.8), 8)
    elif kind == 'jeans':
        S.box((0, R + 0.052, z - front * 0.55), (0.012, 0.010, front * 0.80), _tint(col, 0.75))
        S.box((0, -R - 0.045, z - back + 0.025), (w * 0.94, 0.022, 0.045), _tint(col, 0.75), 0.006)
    elif kind == 'towel':
        for dz in (0.05, 0.08):
            S.box((0, R + 0.040, z - front + dz), (w * 0.98, 0.030, 0.012), _tint(col, 0.75), 0.003)
    return S.emit(name or prefix + "_Garment")


# ════════════════════════════════════════════════════════════════ shoes, bags, baskets
def _shoe(S, u, v, z, yaw, kind, side, col, rng, tip=0.0):
    """One shoe, its toe along +u. kinds: sneaker, boot, flat, slipper."""
    c, s = math.cos(yaw), math.sin(yaw)
    ct, st = math.cos(tip), math.sin(tip)

    def P(a, b, h):
        b, h = b * ct - h * st, b * st + h * ct
        return (u + a * c - b * s, v + a * s + b * c, z + h + (0.048 * abs(st)))
    L = 0.27
    prof = [(-0.135, 0.020, 0.0), (-0.120, 0.034, 0.004 * side), (-0.080, 0.038, 0.003 * side), (-0.02, 0.034, -0.003 * side), (0.04, 0.042, 0.003 * side), (0.09, 0.046, 0.006 * side), (0.120, 0.036, 0.010 * side), (0.137, 0.016, 0.012 * side)]
    sole = (0.90, 0.89, 0.86, 1.0) if kind == 'sneaker' else _tint(col, 0.6)
    m = 14
    sh = 0.026 if kind in ('sneaker', 'boot') else 0.012
    out = [(a, o - w_) for a, w_, o in prof] + [(a, o + w_) for a, w_, o in reversed(prof)]
    V = [P(a, b * 1.06, 0.0) for a, b in out] + [P(a, b * 1.06, sh) for a, b in out]
    n = len(out)
    S.add(V, [list(reversed(range(n))), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], sole)
    if kind == 'slipper':
        rings = [[P(a, o + w_ * math.cos(math.pi * q / (m - 1)), sh * 0.8 + h_ * math.sin(math.pi * q / (m - 1))) for q in range(m)] for (a, w_, o), h_ in zip(prof[3:], (0.052, 0.050, 0.044, 0.036, 0.018))]
        S.loft(rings, col)
        return
    hs = {'sneaker': (0.066, 0.082, 0.086, 0.078, 0.066, 0.052, 0.040, 0.022), 'boot': (0.085, 0.098, 0.098, 0.088, 0.070, 0.056, 0.046, 0.026), 'flat': (0.044, 0.050, 0.046, 0.036, 0.034, 0.032, 0.028, 0.016)}[kind]
    rings = [[P(a, o + w_ * math.copysign(abs(math.cos(math.pi * q / (m - 1))) ** 0.8, math.cos(math.pi * q / (m - 1))), sh * 0.8 + (h_ - sh * 0.4) * max(0.0, math.sin(math.pi * q / (m - 1))) ** 0.7) for q in range(m)] for (a, w_, o), h_ in zip(prof, hs)]
    S.loft(rings, col)
    top = max(hs) + sh * 0.4
    if kind == 'boot':
        r = [[P(-0.072 + 0.052 * math.cos(t) * k, 0.036 * math.sin(t) * k, hh) for t in [2 * math.pi * q / 14 for q in range(14)]] for hh, k in ((0.07, 1.02), (0.13, 1.0), (0.19, 1.06), (0.225, 1.12), (0.215, 0.92), (0.13, 0.80))]
        S.loft(r, col)
    else:                                          # the collar's padded ring and the dark inside it
        r = [[P(-0.068 + (0.052 * k) * math.cos(t), (0.030 * k) * math.sin(t), hh + 0.010 * math.cos(t) * -1) for t in [2 * math.pi * q / 14 for q in range(14)]] for hh, k in ((top - 0.030, 1.10), (top, 1.16), (top + 0.010, 1.0), (top, 0.86), (top - 0.018, 0.80))]
        S.loft(r, _tint(col, 0.75), True)
    if kind != 'flat':
        S.box(P(-0.004, 0, top + 0.012), (0.060, 0.040, 0.010), _tint(col, 0.85), 0.003, yaw=yaw, pitch=0.75)
        for k in range(4):
            a, hh = 0.002 + 0.024 * k, (0.092, 0.086, 0.079, 0.072)[k] + (0.012 if kind == 'boot' else 0.0)
            S.tube([P(a, -0.024, hh - 0.010), P(a + 0.004, 0, hh + 0.001), P(a, 0.024, hh - 0.010)], 0.0042, PAPER, 5)


def make_shoes(prefix, x, y, yaw=0.0, *, kind='sneaker', col=None, seed=1, z0=0.0, tossed=False, name=None):
    """A pair of shoes, toes along `yaw`; tossed = one of them turned and lying on its side."""
    rng = random.Random(seed * 17 + 3)
    col = col or CLOTHES[(seed * 3) % len(CLOTHES)]
    S = Solid(lambda p: (x + p[0], y + p[1], z0 + p[2]))
    c, s = math.cos(yaw), math.sin(yaw)
    for sd in (-1, 1):
        off = sd * 0.058 * (1.5 if tossed else 1.0)
        toss = tossed and sd > 0
        _shoe(S, -off * s + (0.07 * c if toss else rng.uniform(-0.01, 0.02) * c), off * c + (0.07 * s if toss else 0.0), 0.0, yaw + (0.75 if toss else rng.uniform(-0.09, 0.09)), kind, sd, col, rng, tip=1.35 if toss else 0.0)
    return S.emit(name or prefix + "_Shoes")


def make_basket(prefix, x, y, *, r=0.21, h=0.42, z0=0.0, square=False, clothes=True, col=(0.72, 0.58, 0.40, 1.0), seed=1, full=1.0, name=None):
    """A woven laundry basket: bands of weave, a rolled rim, two handles, a hollow inside; clothes heaped out of it, a sleeve over the edge."""
    rng = random.Random(seed * 53 + 1)
    S = Solid(lambda p: (x + p[0], y + p[1], z0 + p[2]))
    m = 28

    def ring(rr, z, wob=0.0, ph=0.0):
        out = []
        for q in range(m):
            t = 2 * math.pi * q / m
            k = 1.0 + wob * (1 if (q + int(ph)) % 2 else -1)
            e = 1.0 if not square else 1.0 / max(abs(math.cos(t)), abs(math.sin(t))) ** 0.72
            out.append((rr * k * e * math.cos(t) * (1.25 if square else 1.0), rr * k * e * math.sin(t), z))
        return out
    rows = 9
    rs = [ring(r * 0.80, 0.0)]
    for k in range(rows):
        f = (k + 0.5) / rows
        for e in (-0.30, 0.30):
            rs.append(ring(r * (0.82 + 0.18 * f), h * (f + e / rows), 0.022, k))
    rs += [ring(r * 1.02, h * 0.985), ring(r * 1.055, h), ring(r * 1.02, h * 1.03), ring(r * 0.95, h * 1.0), ring(r * 0.90, h * 0.80), ring(r * 0.80, 0.03)]
    S.loft(rs, col, smooth=False)
    for sg in (-1, 1):
        S.tube([(sg * r * 1.0 * (1.25 if square else 1.0), -0.07, h * 0.99), (sg * r * 1.08 * (1.25 if square else 1.0), -0.055, h * 1.10), (sg * r * 1.10 * (1.25 if square else 1.0), 0.0, h * 1.13), (sg * r * 1.08 * (1.25 if square else 1.0), 0.055, h * 1.10), (sg * r * 1.0 * (1.25 if square else 1.0), 0.07, h * 0.99)], 0.011, _tint(col, 0.86), 6)
    S.emit(name or prefix + "_Basket")
    if clothes:
        C = Solid(lambda p: (x + p[0], y + p[1], z0 + p[2]))
        zt = h * (0.70 + 0.14 * full)
        _crumple(C, 0, 0, h * 0.45, r * 0.84, r * 0.84, h * 0.45, CLOTHES[(seed + 4) % 10], seed + 1)
        _crumple(C, r * 0.20, -r * 0.10, zt, r * 0.66, r * 0.60, 0.13, CLOTHES[(seed + 1) % 10], seed + 2, 1.0)
        _crumple(C, -r * 0.28, r * 0.22, zt + 0.02, r * 0.52, r * 0.50, 0.12, CLOTHES[(seed + 6) % 10], seed + 3, 2.0)
        a = rng.uniform(0, 6.28)
        cx, sx = math.cos(a), math.sin(a)
        k = 1.25 if square else 1.0
        C.limb([(cx * r * 0.45, sx * r * 0.45, zt + 0.10), (cx * r * 0.95 * k, sx * r * 0.95, h * 1.09), (cx * (r * 1.12 * k + 0.012), sx * (r * 1.12 + 0.012), h * 0.98), (cx * (r * 1.10 * k + 0.016), sx * (r * 1.10 + 0.016), h * 0.72), (cx * (r * 1.06 * k + 0.018), sx * (r * 1.06 + 0.018), h * 0.52)],
               [(0.062, 0.030), (0.060, 0.026), (0.056, 0.024), (0.050, 0.026), (0.046, 0.022)], CLOTHES[(seed + 1) % 10], 10, flat=(cx, sx, 0.3), wob=0.10, rng=rng)
        C.emit((name or prefix + "_Basket") + "_Garment")


def make_backpack(prefix, x, y, yaw=0.0, *, z0=0.0, col=(0.30, 0.36, 0.46, 1.0), lean=0.16, seed=1, z_scale=1.0, name=None):
    """A school bag standing on the floor, leaning back (its straps' side along -v of yaw): body, front pocket, side pocket with
    a bottle, zips, a haul loop, two padded straps lying down behind and beside."""
    rng = random.Random(seed)
    c, s, cl, sl = math.cos(yaw), math.sin(yaw), math.cos(lean), math.sin(lean)

    def xf(p):
        a, b, h = p
        b, h = b * cl - h * sl, b * sl + h * cl
        return (x + a * c - b * s, y + a * s + b * c, z0 + max(0.0, h) * z_scale)
    S = Solid(xf)
    dk = _tint(col, 0.78)

    def body(hw, dp, z_a, z_b, b0, co, pw=0.35, puff=0.0):
        r = []
        for k in range(12):
            f = k / 11.0
            e = (1 - abs(2 * f - 1) ** 6) ** 0.5
            wv = 1.0 + 0.02 * math.sin(9 * f + rng.random())
            r.append([(hw * (0.72 + 0.28 * e) * math.copysign(abs(math.cos(t)) ** pw, math.cos(t)) * wv, b0 + dp * (0.35 + 0.65 * e) * math.copysign(abs(math.sin(t)) ** pw, math.sin(t)) * (1 + puff * math.sin(5 * f)), z_a + (z_b - z_a) * f) for t in [2 * math.pi * q / 24 for q in range(24)]])
        S.loft(r, co)
    body(0.155, 0.080, 0.0, 0.46, 0.0, col, puff=0.05)
    body(0.120, 0.042, 0.035, 0.250, 0.100, dk, puff=0.08)
    body(0.105, 0.022, 0.290, 0.385, 0.080, dk)
    for z in (0.235, 0.372):
        S.tube([(-0.105, 0.128 if z < 0.3 else 0.098, z), (0.105, 0.128 if z < 0.3 else 0.098, z)], 0.006, BRASS, 5)
    S.tube([(-0.150, 0.03, 0.10), (-0.158, 0.03, 0.34), (-0.100, 0.03, 0.445), (0.100, 0.03, 0.445), (0.158, 0.03, 0.34), (0.150, 0.03, 0.10)], 0.007, dk, 5)
    S.tube([(-0.035, -0.01, 0.452), (-0.028, -0.01, 0.490), (0.028, -0.01, 0.490), (0.035, -0.01, 0.452)], 0.009, dk, 6)
    S.lathe((0.185, 0.0, 0.02), [(0.0, 0.0), (0.034, 0.0), (0.036, 0.13), (0.030, 0.13), (0.0, 0.10)], dk, 12)
    S.lathe((0.185, 0.0, 0.035), [(0.0, 0.0), (0.028, 0.0), (0.028, 0.16), (0.014, 0.185), (0.016, 0.215), (0.0, 0.215)], (0.72, 0.80, 0.84, 1.0), 12)
    for sg in (-1, 1):
        S.limb([(sg * 0.075, -0.075, 0.43), (sg * 0.095, -0.125, 0.33), (sg * 0.105, -0.120, 0.18), (sg * 0.125, -0.085, 0.06), (sg * 0.130, -0.055, 0.02)], [(0.034, 0.011), (0.036, 0.013), (0.030, 0.010), (0.012, 0.006), (0.012, 0.006)], dk, 8, flat=(0, 1, 0))
    return S.emit(name or prefix + "_Backpack")


# ════════════════════════════════════════════════════════════════ books and small things
def _book(S, a, b, z, t, h, d, col, lean=0.0, axis='u'):
    """One book standing on z: spine toward -b... its thickness t along a, height h, depth d; boards round a page block; leaning by `lean` along a."""
    c, s = math.cos(lean), math.sin(lean)
    P = lambda p: (a + p[0] * c + p[2] * s, b + p[1], z + (-p[0] * s if s < 0 else (t - p[0]) * s * 0.0 + p[0] * -s + t * abs(s)) + p[2] * c)
    k = min(0.004, t * 0.2)
    T = Solid(P)
    T.box((k / 2, 0, h / 2), (k, d, h), col)
    T.box((t - k / 2, 0, h / 2), (k, d, h), col)
    T.box((t / 2, -d / 2 + 0.002, h / 2), (t + 0.002, 0.005, h), col)
    T.box((t / 2, 0.002, h / 2), (t - 2 * k, d - 0.010, h - 0.010), PAPER)
    n = len(S.v)
    S.v += [S.xf(p) for p in T.v]
    S.f += [[i + n for i in f] for f in T.f]
    S.c += T.c
    S.s += T.s


def _book_row(S, a0, a1, b, z, h_max, d, rng, full=1.0):
    """A row of books from a0 to a1, spines toward -v ... some lean, some gaps. Returns where it stopped."""
    a = a0
    while a < a0 + (a1 - a0) * full - 0.03:
        t = rng.choice((0.018, 0.024, 0.030, 0.036, 0.044))
        h = min(h_max, rng.choice((0.18, 0.20, 0.215, 0.235, 0.26)))
        dd = min(d, rng.uniform(0.13, 0.19))
        if a + t > a1:
            break
        _book(S, a, b - d / 2 + dd / 2 + rng.uniform(0.0, 0.018), z, t, h, dd, rng.choice(SPINES))
        a += t + 0.0012
    if a < a1 - 0.09:                              # the last one leans on the row
        t, h = 0.026, min(h_max, 0.21)
        _book(S, a + 0.055, b - d / 2 + 0.085, z, t, h, 0.15, rng.choice(SPINES), lean=-0.24)
        a += 0.055 + t + 0.01
    return a


def _book_pile(S, a, b, z, n, rng, w=0.21, d=0.15, yaw=0.0):
    """Books lying flat on one another, each turned a little."""
    for k in range(n):
        t = rng.uniform(0.018, 0.042)
        ww, dd, yw = w * rng.uniform(0.85, 1.1), d * rng.uniform(0.88, 1.1), yaw + rng.uniform(-0.22, 0.22)
        col = rng.choice(SPINES)
        S.box((a, b, z + 0.002), (ww, dd, 0.004), col, yaw=yw)
        S.box((a, b, z + t - 0.002), (ww, dd, 0.004), col, yaw=yw)
        S.box((a, b, z + t / 2), (ww - 0.012, dd - 0.012, t - 0.008), PAPER, yaw=yw)
        c, s = math.cos(yw), math.sin(yw)
        S.box((a + s * (dd / 2 - 0.002), b - c * (dd / 2 - 0.002), z + t / 2), (ww, 0.005, t), col, yaw=yw)
        z += t + 0.0008
    return z


def make_books_stack(prefix, x, y, *, z0=0.0, n=6, w=0.23, d=0.17, yaw=0.0, seed=1, name=None):
    """A pile of books lying flat (boards, pages, spines), each turned a little on the one below."""
    S = Solid()
    _book_pile(S, x, y, z0, n, random.Random(seed * 13 + 2), w, d, yaw)
    return S.emit(name or prefix + "_Books")


def _lamp(S, u, v, z, h=0.46, body=(0.80, 0.78, 0.70, 1.0), shade=(0.94, 0.92, 0.84, 1.0), r=0.15):
    """A table lamp: a turned body, a stem, a pleated shade open below and above, the bulb in it."""
    S.lathe((u, v, z), [(0.0, 0.0), (0.075, 0.0), (0.078, 0.012), (0.060, 0.024), (0.030, 0.034), (0.055, 0.075), (0.066, 0.115), (0.052, h * 0.40), (0.022, h * 0.47), (0.026, h * 0.50), (0.013, h * 0.52), (0.013, h * 0.72), (0.0, h * 0.72)], body, 16, 'Z', True)
    m = 32
    z0, z1 = h * 0.56, h
    r0, r1 = r, r * 0.62
    rg = []
    for rr, zz in ((r0, z0), (r0 * 0.60 + r1 * 0.40, z0 + (z1 - z0) * 0.40), (r1, z1), (r1 - 0.008, z1), (r0 * 0.60 + r1 * 0.40 - 0.008, z0 + (z1 - z0) * 0.40), (r0 - 0.008, z0)):
        rg.append([(u + rr * (1 + 0.012 * (-1) ** q) * math.cos(2 * math.pi * q / m), v + rr * (1 + 0.012 * (-1) ** q) * math.sin(2 * math.pi * q / m), z + zz) for q in range(m)])
    V = [p for g in rg for p in g]
    S.add(V, [[i * m + k, i * m + (k + 1) % m, ((i + 1) % 6) * m + (k + 1) % m, ((i + 1) % 6) * m + k] for i in range(6) for k in range(m)], shade)
    for rr, zz in ((r0, z0 + 0.006), (r1, z1 - 0.006)):
        S.ring((u, v, z + zz), rr, 0.005, _tint(shade, 0.85), 24, 5)
    S.lathe((u, v, z + h * 0.70), [(0.0, 0.0), (0.014, 0.0), (0.030, 0.045), (0.026, 0.070), (0.0, 0.085)], (0.98, 0.95, 0.86, 1.0), 10, 'Z', True)


def make_table_lamp(prefix, x, y, z, *, h=0.46, body=(0.80, 0.78, 0.70, 1.0), shade=(0.94, 0.92, 0.84, 1.0), r=0.15, name=None):
    S = Solid()
    _lamp(S, x, y, z, h, body, shade, r)
    return S.emit(name or prefix + "_Lamp")


THINGS = ('jar', 'box', 'bottle', 'photo', 'mug', 'candle', 'books', 'tissue', 'clock', 'brush', 'bowl', 'plant', 'bear', 'globe', 'cup', 'speaker', 'basket', 'vase', 'shell', 'glass', 'camera', 'tin')


def _thing(S, kind, u, v, z, rng, face=-1, k=1.0):
    """One small household thing on a surface at z. face = the v-sign its front looks to."""
    c = rng.choice(CLOTHES)
    if kind == 'jar':
        S.lathe((u, v, z), [(0.0, 0.0), (0.038 * k, 0.0), (0.042 * k, 0.010), (0.042 * k, 0.078 * k), (0.030 * k, 0.090 * k), (0.030 * k, 0.098 * k), (0.036 * k, 0.098 * k), (0.036 * k, 0.116 * k), (0.0, 0.116 * k)], (0.80, 0.82, 0.80, 1.0), 14)
    elif kind == 'tin':
        S.lathe((u, v, z), [(0.0, 0.0), (0.045 * k, 0.0), (0.045 * k, 0.050 * k), (0.048 * k, 0.050 * k), (0.048 * k, 0.066 * k), (0.0, 0.068 * k)], c, 16)
    elif kind == 'box':
        w, d, h = rng.uniform(0.14, 0.22) * k, rng.uniform(0.10, 0.15) * k, rng.uniform(0.07, 0.12) * k
        S.box((u, v, z + h * 0.36), (w, d, h * 0.72), c, 0.004)
        S.box((u, v, z + h * 0.86), (w + 0.008, d + 0.008, h * 0.28), _tint(c, 0.86), 0.004)
    elif kind == 'bottle':
        S.lathe((u, v, z), [(0.0, 0.0), (0.028 * k, 0.0), (0.030 * k, 0.008), (0.030 * k, 0.095 * k), (0.012 * k, 0.118 * k), (0.012 * k, 0.130 * k), (0.017 * k, 0.130 * k), (0.017 * k, 0.158 * k), (0.0, 0.160 * k)], c, 12)
    elif kind == 'glass':
        S.lathe((u, v, z), [(0.0, 0.0), (0.030 * k, 0.0), (0.036 * k, 0.115 * k), (0.032 * k, 0.115 * k), (0.028 * k, 0.012), (0.0, 0.010)], (0.84, 0.88, 0.90, 1.0), 14)
        S.lathe((u, v, z), [(0.0, 0.013), (0.0285 * k, 0.013), (0.0315 * k, 0.075 * k), (0.0, 0.075 * k)], (0.70, 0.78, 0.82, 1.0), 12)
    elif kind == 'photo':                          # a small standing frame with its strut
        w, h = rng.choice(((0.13, 0.17), (0.17, 0.13), (0.11, 0.14)))
        w, h, t = w * k, h * k, 0.20
        ct, st = math.cos(t), math.sin(t)
        f = 1 if face > 0 else -1
        F_ = Solid(lambda p: (u + p[0] * f, v + f * (p[1] * ct - (p[2] + h / 2) * st + 0.03), z + 0.002 + (p[2] + h / 2) * ct + p[1] * st))
        _frame(F_, w, h, 0.0, rng.choice((WALNUT, WHITE, BRASS, OAK_DK)), 0.018, 0.016, 0.012, rng.choice(('landscape', 'flower', 'boat')), rng)
        F_.box((0, -0.028, -h * 0.20), (0.030, 0.006, h * 0.62), DARK, pitch=0.0, roll=-0.30)
        n = len(S.v)
        S.v += [S.xf(p) for p in F_.v]; S.f += [[i + n for i in q] for q in F_.f]; S.c += F_.c; S.s += F_.s
    elif kind in ('mug', 'cup'):
        S.lathe((u, v, z), [(0.0, 0.0), (0.036 * k, 0.0), (0.040 * k, 0.012), (0.040 * k, 0.092 * k), (0.035 * k, 0.092 * k), (0.034 * k, 0.016), (0.0, 0.014)], c, 16)
        a = rng.uniform(0, 6.28)
        S.tube([(u + (0.036 + 0.026 * math.sin(t)) * k * math.cos(a), v + (0.036 + 0.026 * math.sin(t)) * k * math.sin(a), z + (0.048 - 0.026 * math.cos(t)) * k) for t in [math.pi * q / 6 for q in range(7)]], 0.0055 * k, c, 6)
        if kind == 'cup':                          # pens in it
            for q in range(5):
                a, e = q * 1.26, rng.uniform(0.010, 0.026)
                S.tube([(u + 0.012 * math.cos(a), v + 0.012 * math.sin(a), z + 0.02), (u + (0.018 + e) * math.cos(a), v + (0.018 + e) * math.sin(a), z + rng.uniform(0.145, 0.175))], 0.0050, rng.choice(SPINES), 6)
    elif kind == 'candle':
        S.lathe((u, v, z), [(0.0, 0.0), (0.040 * k, 0.0), (0.040 * k, 0.085 * k), (0.036 * k, 0.085 * k), (0.036 * k, 0.062 * k), (0.0, 0.060 * k)], CREAM, 14)
        S.tube([(u, v, z + 0.058 * k), (u + 0.002, v, z + 0.080 * k)], 0.003, DARK, 5)
    elif kind == 'books':
        zt = _book_pile(S, u, v, z, 3, rng, 0.19 * k, 0.14 * k)
    elif kind == 'tissue':
        S.box((u, v, z + 0.045), (0.12, 0.12, 0.09), c, 0.006)
        S.lathe((u, v, z + 0.088), [(0.0, 0.0), (0.022, 0.0), (0.034, 0.030), (0.020, 0.055), (0.0, 0.075)], PAPER, 7)
    elif kind == 'clock':                          # a small bedside clock: a case, a bezel, hands, two feet
        S.lathe((u, v - 0.022, z + 0.052), [(0.0, 0.0), (0.046, 0.0), (0.050, 0.010), (0.050, 0.038), (0.044, 0.044), (0.0, 0.044)], c, 20, 'Y')
        f = face
        S.lathe((u, v + (0.022 if f > 0 else -0.022), z + 0.052), [(0.0, 0.0), (0.040, 0.0), (0.040, f * 0.003), (0.0, f * 0.003)], PAPER, 18, 'Y')
        S.box((u + 0.007, v + f * 0.027, z + 0.060), (0.004, 0.003, 0.024), DARK, roll=0.0, pitch=0.6)
        S.box((u - 0.004, v + f * 0.027, z + 0.066), (0.0035, 0.003, 0.032), DARK, pitch=-0.2)
        for sg in (-1, 1):
            S.lathe((u + sg * 0.028, v, z), [(0.0, 0.0), (0.006, 0.0), (0.008, 0.014), (0.0, 0.016)], IRON, 8)
    elif kind == 'brush':                          # a hairbrush on its back
        S.limb([(u - 0.10, v, z + 0.014), (u - 0.02, v, z + 0.012), (u + 0.02, v, z + 0.014), (u + 0.06, v, z + 0.016), (u + 0.11, v, z + 0.014)], [(0.008, 0.007), (0.010, 0.008), (0.026, 0.010), (0.032, 0.012), (0.012, 0.007)], c, 10)
        S.box((u + 0.055, v, z + 0.032), (0.080, 0.040, 0.018), DARK, 0.004)
    elif kind == 'bowl':
        S.lathe((u, v, z), [(0.0, 0.0), (0.040 * k, 0.0), (0.082 * k, 0.040 * k), (0.086 * k, 0.050 * k), (0.078 * k, 0.050 * k), (0.038 * k, 0.012), (0.0, 0.010)], c, 20)
        S.ring((u + 0.015, v + 0.01, z + 0.022), 0.017, 0.004, BRASS, 12, 5)
        S.box((u - 0.020, v - 0.006, z + 0.026), (0.055, 0.016, 0.006), BRASS, 0.001, yaw=0.8, pitch=0.2)
    elif kind == 'plant':
        _plant(S, u, v, z, rng, k)
    elif kind == 'bear':                           # a stuffed bear, sitting
        fur, f = (0.62, 0.46, 0.32, 1.0), face
        S.lathe((u, v, z), [(0.0, 0.0), (0.050 * k, 0.004), (0.066 * k, 0.045 * k), (0.054 * k, 0.095 * k), (0.028 * k, 0.118 * k), (0.0, 0.120 * k)], fur, 14, 'Z', True)
        S.lathe((u, v + f * 0.008, z + 0.112 * k), [(0.0, 0.0), (0.036 * k, 0.012 * k), (0.048 * k, 0.045 * k), (0.036 * k, 0.078 * k), (0.0, 0.092 * k)], fur, 14, 'Z', True)
        S.lathe((u, v + f * 0.040 * k, z + 0.150 * k), [(0.0, 0.0), (0.022 * k, f * 0.004), (0.016 * k, f * 0.020 * k), (0.0, f * 0.024 * k)], _tint(fur, 1.25), 10, 'Y', True)
        for sg in (-1, 1):
            S.lathe((u + sg * 0.038 * k, v - 0.008, z + 0.196 * k), [(0.0, 0.0), (0.017 * k, 0.0), (0.017 * k, 0.014), (0.0, 0.016)], fur, 10, 'Y', True)
            S.limb([(u + sg * 0.050 * k, v, z + 0.095 * k), (u + sg * 0.078 * k, v + f * 0.020 * k, z + 0.065 * k), (u + sg * 0.080 * k, v + f * 0.048 * k, z + 0.040 * k)], (0.020 * k, 0.020 * k), fur, 8)
            S.limb([(u + sg * 0.036 * k, v + f * 0.030 * k, z + 0.024 * k), (u + sg * 0.052 * k, v + f * 0.080 * k, z + 0.024 * k), (u + sg * 0.056 * k, v + f * 0.105 * k, z + 0.028 * k)], [(0.024 * k, 0.023 * k), (0.022 * k, 0.022 * k), (0.026 * k, 0.027 * k)], fur, 8)
    elif kind == 'globe':
        S.lathe((u, v, z), [(0.0, 0.0), (0.060, 0.0), (0.056, 0.012), (0.012, 0.022), (0.010, 0.050), (0.0, 0.050)], WALNUT, 14)
        S.lathe((u, v, z + 0.046), [(0.0, 0.0)] + [(0.075 * math.sin(math.pi * q / 9), 0.075 - 0.075 * math.cos(math.pi * q / 9)) for q in range(1, 9)] + [(0.0, 0.150)], (0.50, 0.62, 0.70, 1.0), 18, 'Z', True)
        S.tube([(u + 0.084 * math.sin(math.pi * q / 9), v, z + 0.121 - 0.084 * math.cos(math.pi * q / 9)) for q in range(10)], 0.006, BRASS, 6)
    elif kind == 'speaker':
        S.box((u, v, z + 0.075), (0.10, 0.10, 0.15), (0.20, 0.20, 0.22, 1.0), 0.010)
        S.lathe((u, v + face * 0.050, z + 0.058), [(0.0, 0.0), (0.036, 0.0), (0.036, face * 0.006), (0.028, face * 0.007), (0.012, face * 0.002), (0.0, face * 0.004)], IRON, 14, 'Y')
        S.lathe((u, v + face * 0.050, z + 0.118), [(0.0, 0.0), (0.014, 0.0), (0.014, face * 0.005), (0.0, face * 0.005)], IRON, 10, 'Y')
    elif kind == 'basket':
        S.loft([[(u + 0.105 * k * r_ * math.copysign(abs(math.cos(t)) ** 0.5, math.cos(t)), v + 0.075 * k * r_ * math.copysign(abs(math.sin(t)) ** 0.5, math.sin(t)), z + zz) for t in [2 * math.pi * q / 24 for q in range(24)]]
                for r_, zz in ((0.86, 0.0), (0.93, 0.02), (0.90, 0.025), (0.96, 0.045), (0.93, 0.05), (0.99, 0.07), (0.96, 0.075), (1.03, 0.095), (1.05, 0.105), (0.98, 0.108), (0.90, 0.09), (0.82, 0.02))], (0.70, 0.56, 0.38, 1.0), smooth=False)
    elif kind == 'vase':
        S.lathe((u, v, z), [(0.0, 0.0), (0.032 * k, 0.0), (0.050 * k, 0.050 * k), (0.046 * k, 0.090 * k), (0.022 * k, 0.130 * k), (0.028 * k, 0.150 * k), (0.022 * k, 0.150 * k), (0.016 * k, 0.12 * k), (0.0, 0.11 * k)], c, 16, 'Z', True)
    elif kind == 'shell':
        S.lathe((u, v, z), [(0.0, 0.0), (0.040, 0.004), (0.030, 0.020), (0.020, 0.032), (0.0, 0.044)], (0.90, 0.82, 0.74, 1.0), 9)
    elif kind == 'camera':
        S.box((u, v, z + 0.036), (0.125, 0.045, 0.072), DARK, 0.006)
        S.box((u, v, z + 0.080), (0.045, 0.036, 0.018), IRON, 0.004)
        S.lathe((u, v + face * 0.022, z + 0.034), [(0.0, 0.0), (0.030, 0.0), (0.030, face * 0.030), (0.024, face * 0.030), (0.020, face * 0.022), (0.0, face * 0.022)], IRON, 16, 'Y')


def _plant(S, u, v, z, rng, k=1.0, trail=False, pot=(0.80, 0.56, 0.42, 1.0)):
    """A potted plant of real leaves: a tapering pot with a rim, soil, stems, pointed leaves with a fold down the middle."""
    S.lathe((u, v, z), [(0.0, 0.0), (0.050 * k, 0.0), (0.066 * k, 0.090 * k), (0.074 * k, 0.090 * k), (0.076 * k, 0.115 * k), (0.066 * k, 0.115 * k), (0.062 * k, 0.098 * k), (0.0, 0.098 * k)], pot, 16)
    n = 15
    for q in range(n):
        a = q * 2.399 + rng.uniform(-0.2, 0.2)
        up = rng.uniform(0.35, 1.15)
        L = rng.uniform(0.10, 0.17) * k
        x0, y0, z0 = u + 0.015 * k * math.cos(a), v + 0.015 * k * math.sin(a), z + 0.095 * k
        tip = (x0 + L * math.cos(up) * math.cos(a), y0 + L * math.cos(up) * math.sin(a), z0 + L * math.sin(up))
        S.tube([(x0, y0, z0), tip], 0.0035 * k, (0.40, 0.48, 0.28, 1.0), 4)
        _leaf(S, tip, a, up - 0.75, rng.uniform(0.085, 0.13) * k, rng)
    if trail:                                      # stems that hang down over the edge, leaves along them
        for q in range(6):
            a = q * 1.05 + 0.3
            p = [(u + 0.055 * k * math.cos(a), v + 0.055 * k * math.sin(a), z + 0.105 * k), (u + 0.110 * k * math.cos(a), v + 0.110 * k * math.sin(a), z + 0.090 * k)]
            for j in range(1, 5 + q % 3):
                p.append((u + (0.128 + 0.010 * j) * k * math.cos(a + 0.06 * j), v + (0.128 + 0.010 * j) * k * math.sin(a + 0.06 * j), z + (0.090 - 0.075 * j) * k))
            S.tube(p, 0.0035 * k, (0.40, 0.48, 0.28, 1.0), 4)
            for j, pt in enumerate(p[1:]):
                _leaf(S, pt, a + (0.9 if j % 2 else -0.9), -0.5, 0.075 * k, rng)


def _leaf(S, at, a, up, L, rng, col=None):
    """a pointed leaf, folded along its rib, 3 mm thick"""
    col = col or rng.choice(((0.36, 0.50, 0.30, 1.0), (0.42, 0.56, 0.34, 1.0), (0.30, 0.44, 0.28, 1.0)))
    ca, sa, cu, su = math.cos(a), math.sin(a), math.cos(up), math.sin(up)
    prof = ((0.0, 0.05), (0.18, 0.62), (0.42, 1.0), (0.70, 0.72), (1.0, 0.04))
    W = L * 0.30
    g = []
    for t, w in prof:
        droop = -0.30 * L * t * t
        row = []
        for s_ in (-1, 0, 1):
            b, h = s_ * W * w, (0.22 * W * w if s_ else 0.0) + droop
            f = L * t
            row.append((at[0] + (f * cu - h * su) * ca - b * sa, at[1] + (f * cu - h * su) * sa + b * ca, at[2] + f * su + h * cu))
        g.append(row)
    S.sheet(g, 0.004, col, smooth=False)


def make_things(prefix, x, y, z, items, *, seed=1, out='+Y', name=None):
    """Small things standing on a surface at height z round (x, y): items [(kind, u, v)] or [(kind, u, v, scale)], u to the
    right of someone who has the wall at the back and looks along `out`, v along `out`. Kinds: THINGS."""
    S = Solid(frame_to(x, y, out))
    rng = random.Random(seed * 71 + 9)
    for it in items:
        _thing(S, it[0], it[1], it[2], z, rng, face=1, k=it[3] if len(it) > 3 else 1.0)
    return S.emit(name or prefix + "_Things")


# ════════════════════════════════════════════════════════════════ furniture
def make_real_closet(prefix, x, y, out, *, w=1.40, depth=0.62, h=2.06, wall_t=0.20, ceil=2.44, inner=0.12, doors='sliding', open_=0.55, open_end=1, col=WHITE, trim=None, wall_col=(0.88, 0.87, 0.83, 1.0),
                     floor_col=(0.70, 0.66, 0.58, 1.0), kinds=('shirt', 'dress', 'polo', 'hoodie', 'shirt', 'coat', 'tee', 'skirt', 'trousers', 'dress'), seed=1, shell=True, boxes=True, shoes=True, side='both'):
    """A closet behind an opening CUT in the wall: (x, y) the middle of the opening on the wall's centre line, `out` = away from
    the room, into the closet. doors 'sliding' (two leaves on two tracks), 'bifold' (two pairs), 'none'; open_ = the share of the
    opening that stands open, at the end open_end (+1 = to the right of someone looking in). Inside, `inner` m wider than the opening on both
    sides: its own floor, walls, ceiling, a rail of clothes, a shelf of boxes and folded things, shoes and a bin on the floor."""
    trim = trim or col
    rng = random.Random(seed * 211 + 3)
    xf = frame_to(x, y, out)
    f0, f1 = wall_t / 2, wall_t / 2 + depth
    W = w + 2 * inner
    if shell:
        S = Solid(xf)
        S.box((0, (f0 + f1) / 2, -0.03), (W + 0.12, depth + 0.12, 0.06), floor_col)
        S.emit(prefix + "_Inside_Carpet")
        S = Solid(xf)
        S.box((0, f1 + 0.03, ceil / 2), (W + 0.12, 0.06, ceil), wall_col)
        for sx in (-1, 1):
            S.box((sx * (W / 2 + 0.03), (f0 + f1) / 2, ceil / 2), (0.06, depth, ceil), wall_col)
        S.box((0, (f0 + f1) / 2, ceil + 0.03), (W + 0.12, depth + 0.12, 0.06), wall_col)
        S.box((0, f0 + 0.006, (h + ceil) / 2), (W, 0.012, ceil - h), wall_col)
        S.emit(prefix + "_Inside_Wall")
        S = Solid(xf)
        _skirt(S, (-W / 2, f1), (W / 2, f1), (0, -1), 0.08, 0.014, trim)
        for sx in (-1, 1):
            _skirt(S, (sx * W / 2, f0), (sx * W / 2, f1), (-sx, 0), 0.08, 0.014, trim)
        S.emit(prefix + "_Inside_Baseboard")
    T = Solid(xf)
    for sx in (-1, 1):
        T.box((sx * (w / 2 - 0.010), 0, h / 2), (0.020, wall_t + 0.004, h), trim)
    T.box((0, 0, h - 0.010), (w - 0.04, wall_t + 0.004, 0.020), trim)
    _casing(T, w, h, -wall_t / 2, -1, trim)
    T.box((0, 0.0, h - 0.045), (w - 0.04, 0.085, 0.050), _tint(trim, 0.9), 0.004)          # the track's valance
    T.box((0, 0.0, 0.006), (w - 0.04, 0.080, 0.012), (0.70, 0.70, 0.72, 1.0), 0.003)
    T.emit(prefix + "_Casing")
    lh = h - 0.085
    if doors == 'sliding':
        lw = w / 2 + 0.02
        for k in range(2):
            D = Solid(xf)
            shut = -open_end * (w / 2 - 0.02 - lw / 2)             # the end that stays shut
            u = shut + open_end * (0.045 * k + (1.0 - min(1.0, open_ * 2.0)) * (w - 0.04 - lw) * k)
            v = -0.022 if k == 0 else 0.020
            L = Solid(lambda p, u=u, v=v: xf((p[0] + u, p[1] + v, p[2] + 0.014)))
            _panel_leaf(L, lw, lh, 0.030, col, 'two', 0)
            for sg in (-1, 1):
                L.ring((sg * (lw / 2 - 0.055), -0.016, 0.98), 0.030, 0.005, BRASS, 16, 6, 'Y')
            L.emit(prefix + f"_Door_Leaf_{k}")
    elif doors == 'bifold':
        lw = (w - 0.048) / 4.0
        for e in (-1, 1):
            wide_open = (e == open_end)
            a = math.radians(78.0 if wide_open else 9.0) if open_ > 0 else 0.0
            L = Solid(xf)
            pu, pv = e * (w / 2 - 0.022), -0.004
            c, s = math.cos(a), math.sin(a)
            for k in range(2):
                # leaf 0 turns from the jamb into the room, leaf 1 comes back to the track
                def lx(p, k=k):
                    q = (p[0] * (-e) + lw / 2)
                    if k == 0:
                        return xf((pu - e * (q * c - p[1] * s), pv - q * s - p[1] * c, p[2] + 0.014))
                    return xf((pu - e * (lw * c + q * c + p[1] * s), pv - lw * s + q * s - p[1] * c, p[2] + 0.014))
                M = Solid(lx)
                _panel_leaf(M, lw - 0.006, lh, 0.026, col, 'two', 0)
                if k == 0:
                    M.lathe((e * (-lw / 2 + 0.030) * 1.0, 0.013, 0.98), [(0.0, 0.0), (0.008, 0.0), (0.017, 0.016), (0.012, 0.026), (0.0, 0.028)], BRASS, 10, 'Y')
                    M.lathe((e * (-lw / 2 + 0.030) * 1.0, -0.013, 0.98), [(0.0, 0.0), (0.008, 0.0), (0.017, -0.016), (0.012, -0.026), (0.0, -0.028)], BRASS, 10, 'Y')
                n = len(L.v)
                L.v += M.v; L.f += [[i + n for i in q] for q in M.f]; L.c += M.c; L.s += M.s
            L.emit(prefix + f"_Door_Leaf_{0 if e < 0 else 1}")
    # inside: the shelf, the rail, the clothes
    zr = 1.66
    S = Solid(xf)
    S.box((0, f1 - 0.17, zr + 0.085), (W - 0.004, 0.33, 0.022), trim, 0.003)
    for sx in (-1, 1):
        S.box((sx * (W / 2 - 0.010), f1 - 0.17, zr + 0.04), (0.018, 0.33, 0.07), trim)
    S.box((0, f1 - 0.010, zr + 0.04), (W - 0.04, 0.018, 0.07), trim)
    S.emit(prefix + "_Inside_Shelf")
    R, C = Solid(xf), Solid(xf)
    _clothes_rail(R, C, -W / 2 + 0.002, W / 2 - 0.002, f1 - 0.29, zr, rng, kinds)
    R.emit(prefix + "_Inside_Rail_Steel")
    C.emit(prefix + "_Inside_Garment")
    if boxes:
        B = Solid(xf)
        u, zz = -W / 2 + 0.04, zr + 0.096
        k = 0
        while u < W / 2 - 0.24:
            t = (k + seed) % 4
            bw = (0.36, 0.30, 0.34, 0.26)[t]
            if u + bw > W / 2 - 0.02:
                break
            c0 = CLOTHES[(k * 2 + seed) % 10]
            if t in (0, 2):                        # shoe boxes and a lidded box, two high
                zq = zz
                for j in range(2 if t == 0 else 1):
                    bh = 0.125 if t == 0 else 0.22
                    B.box((u + bw / 2 + rng.uniform(-0.01, 0.01), f1 - 0.17, zq + bh * 0.42), (bw - 0.03, 0.28, bh * 0.84), c0, 0.004, yaw=rng.uniform(-0.05, 0.05))
                    B.box((u + bw / 2, f1 - 0.17, zq + bh * 0.88), (bw - 0.018, 0.292, bh * 0.24), _tint(c0, 0.85), 0.004)
                    zq += bh + 0.002
            elif t == 1:                           # folded jumpers
                zq = zz
                for j in range(4):
                    cj = CLOTHES[(k + j * 3 + 1) % 10]
                    hh = rng.uniform(0.045, 0.060)
                    B.loft([[(u + bw / 2 + (bw * 0.46 * r_) * math.copysign(abs(math.cos(a)) ** 0.35, math.cos(a)), f1 - 0.17 + 0.14 * r_ * math.copysign(abs(math.sin(a)) ** 0.35, math.sin(a)), zq + q_) for a in [2 * math.pi * i / 20 for i in range(20)]]
                            for r_, q_ in ((0.90, 0.0), (1.0, hh * 0.25), (0.97, hh * 0.5), (1.0, hh * 0.75), (0.90, hh))], cj)
                    zq += hh
            else:
                _thing(B, 'basket', u + bw / 2, f1 - 0.17, zz, rng, k=1.25)
            u += bw + rng.uniform(0.01, 0.05)
            k += 1
        B.emit(prefix + "_Inside_Boxes")
    if shoes:
        H = Solid(xf)
        u, k = -W / 2 + 0.16, 0
        while u < W / 2 - 0.40:
            for sd in (-1, 1):
                _shoe(H, u + sd * 0.055 + rng.uniform(-0.008, 0.008), f0 + 0.24 + rng.uniform(-0.03, 0.03), 0.0, -math.pi / 2 + rng.uniform(-0.12, 0.12), ('sneaker', 'boot', 'flat')[k % 3], sd, CLOTHES[(k * 3 + seed) % 10], rng)
            u += rng.uniform(0.25, 0.31)
            k += 1
        H.box((W / 2 - 0.20, f1 - 0.24, 0.15), (0.32, 0.40, 0.30), (0.76, 0.62, 0.44, 1.0), 0.006)        # a carton in the corner, its flaps up
        for sg in (-1, 1):
            H.box((W / 2 - 0.20 + sg * 0.18, f1 - 0.24, 0.345), (0.010, 0.38, 0.11), (0.70, 0.56, 0.38, 1.0), pitch=sg * 0.45)
        H.emit(prefix + "_Inside_Shoes")
    return xf


def make_real_bookcase(prefix, x, y, out, *, w=0.80, h=1.60, d=0.30, shelves=4, col=WHITE, seed=1, z0=0.0, fill=None, top_things=(), back=True):
    """A bookcase: (x, y) the middle of its BACK on the wall's face, `out` into the room. Sides, back, a plinth, a cornice, shelves
    that carry leaning rows of books, flat piles, baskets, framed photos, a jar; fill = one word per shelf from the bottom:
    'books', 'mixed', 'boxes', 'things'. Returns the height of its top."""
    rng = random.Random(seed * 97 + 41)
    xf = frame_to(x, y, out, z0)
    S = Solid(xf)
    t = 0.022
    if back:
        S.box((0, 0.008, h / 2), (w - 0.01, 0.012, h - 0.02), _tint(col, 0.93))
    for sx in (-1, 1):
        S.box((sx * (w / 2 - t / 2), d / 2 + 0.002, h / 2), (t, d, h), col, 0.003)
        S.box((sx * (w / 2 - 0.020), d + 0.006, h / 2), (0.040, 0.012, h - 0.01), col, 0.003)
    S.box((0, d - 0.03, 0.040), (w - 2 * t, 0.022, 0.080), col)
    S.box((0, d / 2 + 0.010, h + 0.012), (w + 0.040, d + 0.040, 0.028), col, 0.006)
    S.box((0, d / 2 + 0.006, h - 0.010), (w + 0.012, d + 0.018, 0.022), _tint(col, 0.94), 0.004)
    z_lo = 0.080
    gap = (h - 0.02 - z_lo) / shelves
    zs = [z_lo + k * gap for k in range(shelves)]
    for z in zs:
        S.box((0, d / 2 + 0.006, z), (w - 2 * t, d - 0.016, 0.022), col, 0.003)
    S.emit(prefix + "_Bookcase")
    B = Solid(xf)
    fill = fill or ('boxes', 'books', 'mixed', 'books', 'things', 'mixed')
    L, Rr = -w / 2 + t + 0.012, w / 2 - t - 0.012
    # books show their spines to the room: _book has its spine at -v, so a turned frame
    K = Solid(lambda p: xf((-p[0], d - p[1], p[2])))
    for k, z in enumerate(zs):
        zz = z + 0.0115
        hm = gap - 0.045
        what = fill[k % len(fill)]
        m = d * 0.50
        if what == 'books':
            e = _book_row(K, L, Rr, d * 0.42, zz, hm, d - 0.05, rng, 0.99)
        elif what == 'mixed':
            e = _book_row(K, L, L + (Rr - L) * 0.56, d * 0.42, zz, hm, d - 0.05, rng)
            _book_pile(B, L + (Rr - L) * 0.16 + 0.04, m, zz, 3, rng, 0.20, 0.15)
            if hm > 0.24:
                _thing(B, 'tin', L + (Rr - L) * 0.16 + 0.04, m, zz + 0.115, rng, 1, 0.8)
        elif what == 'boxes':
            u = L + 0.005
            for q, c0 in enumerate((CLOTHES[1], CLOTHES[9], CLOTHES[4])):
                bw = (Rr - L - 0.03) / 3
                bh = min(hm, 0.20)
                B.box((u + bw / 2, m, zz + bh / 2), (bw - 0.012, d - 0.06, bh), c0, 0.010)
                B.box((u + bw / 2, d - 0.026, zz + bh * 0.62), (bw * 0.40, 0.010, 0.030), _tint(c0, 0.7), 0.003)
                u += bw + 0.008
        else:
            kinds = ['photo', 'bear', 'jar', 'globe', 'books', 'shell', 'camera', 'candle']
            u, q = L + 0.09, seed
            while u < Rr - 0.06:
                kd = kinds[q % len(kinds)]
                _thing(B, kd, u, m, zz, rng, 1, min(1.0, hm / 0.21) if kd in ('bear',) else 1.0)
                u += {'photo': 0.20, 'bear': 0.21, 'globe': 0.21, 'books': 0.23, 'camera': 0.17}.get(kd, 0.13)
                q += 1
    n = len(B.v)
    B.v += K.v; B.f += [[i + n for i in f] for f in K.f]; B.c += K.c; B.s += K.s
    B.emit(prefix + "_Books")
    if top_things:
        make_things(prefix + "_Top", *xf((0, d / 2, 0))[:2], z0 + h + 0.026, list(top_things), seed=seed, out=out)
    return z0 + h + 0.026


def _drawer_front(S, u, z, w, h, v, col, pull, rng, pull_col=BRASS, out=0.0):
    """A drawer's front standing `out` from the case, its field raised, one or two pulls; when it is out, the box behind it."""
    S.box((u, v + out + 0.010, z), (w, 0.020, h), col, 0.005)
    S.prism([(u - w / 2 + 0.022, z - h / 2 + 0.022), (u + w / 2 - 0.022, z - h / 2 + 0.022), (u + w / 2 - 0.022, z + h / 2 - 0.022), (u - w / 2 + 0.022, z + h / 2 - 0.022)], v + out + 0.018, v + out + 0.026, col, 'Y', top=0.95)
    us = (u,) if w < 0.42 else (u - w * 0.27, u + w * 0.27)
    for pu in us:
        if pull == 'knob':
            S.lathe((pu, v + out + 0.024, z), [(0.0, 0.0), (0.008, 0.0), (0.008, 0.012), (0.018, 0.018), (0.019, 0.026), (0.012, 0.033), (0.0, 0.034)], pull_col, 12, 'Y', True)
        else:
            S.tube([(pu - 0.048, v + out + 0.024, z), (pu - 0.046, v + out + 0.046, z - 0.004), (pu, v + out + 0.050, z - 0.012), (pu + 0.046, v + out + 0.046, z - 0.004), (pu + 0.048, v + out + 0.024, z)], 0.0065, pull_col, 6)
            for sg in (-1, 1):
                S.lathe((pu + sg * 0.048, v + out + 0.024, z), [(0.0, 0.0), (0.013, 0.0), (0.010, 0.005), (0.0, 0.006)], pull_col, 8, 'Y')
    if out > 0.004:
        in_ = 0.30
        S.box((u, v + out - in_ / 2, z - h / 2 + 0.018), (w - 0.05, in_, 0.010), OAK, 0.0)
        for sg in (-1, 1):
            S.box((u + sg * (w / 2 - 0.030), v + out - in_ / 2, z - 0.012), (0.012, in_, h - 0.050), OAK, 0.0)


def make_real_dresser(prefix, x, y, out, *, w=1.10, d=0.48, h=0.92, cols=2, rows=3, col=WHITE, top_col=None, pull='bail', pull_col=BRASS, open_=(1, 2, 0.085), spill=True, seed=1, z0=0.0, things=()):
    """A chest of drawers: (x, y) the middle of its BACK on the wall's face. A case with a gap round every drawer, an overhanging
    top, a shaped plinth on feet, real pulls; open_ = (col, row from the bottom, how far) one drawer not quite shut, a garment
    caught in it. things = [(kind, u, v)] on the top. Returns the height of the top."""
    rng = random.Random(seed * 19 + 23)
    xf = frame_to(x, y, out, z0)
    S = Solid(xf)
    top_col = top_col or col
    zf, zt = 0.10, h - 0.030
    dd = d - 0.030
    S.box((0, dd / 2 + 0.002, (zf + zt) / 2), (w - 0.006, dd - 0.004, zt - zf), _tint(col, 0.70))
    for sx in (-1, 1):
        S.box((sx * (w / 2 - 0.013), d / 2 - 0.012, (zf + zt) / 2), (0.026, d - 0.018, zt - zf), col, 0.004)
        for v in (0.035, d - 0.045):
            S.lathe((sx * (w / 2 - 0.045), v, 0.0), [(0.016, 0.0), (0.024, 0.020), (0.030, 0.060), (0.034, zf)], col, 10)
    S.box((0, d - 0.030, zf + 0.020), (w - 0.05, 0.024, 0.050), col, 0.004)
    S.box((0, d / 2 + 0.004, zt + 0.014), (w + 0.030, d + 0.022, 0.030), top_col, 0.008)
    S.box((0, d / 2 - 0.004, zt - 0.008), (w + 0.008, d - 0.002, 0.014), col, 0.003)
    iw, z_a, z_b = w - 0.060, zf + 0.050, zt - 0.018
    cw, rh = iw / cols, (z_b - z_a) / rows
    for c in range(cols):
        for r in range(rows):
            o = open_[2] if open_ and (c, r) == (open_[0], open_[1]) else 0.0
            _drawer_front(S, -iw / 2 + cw * (c + 0.5), z_a + rh * (r + 0.5), cw - 0.012, rh - 0.012, dd - 0.004, col, pull, rng, pull_col, o)
    S.emit(prefix + "_Dresser")
    if open_ and spill:
        C = Solid(xf)
        u, z = -iw / 2 + cw * (open_[0] + 0.5), z_a + rh * (open_[1] + 1.0) - 0.012
        o, v = open_[2], dd - 0.004
        _crumple(C, u, v + o * 0.45, z - 0.040, cw * 0.30, max(0.03, o * 0.40), 0.045, CLOTHES[(seed + 6) % 10], seed + 4)
        a = u + cw * 0.12
        C.limb([(a, v + o * 0.4, z - 0.012), (a + 0.005, v + o + 0.012, z + 0.010), (a + 0.010, v + o + 0.040, z - 0.030), (a + 0.014, v + o + 0.042, z - 0.110), (a + 0.006, v + o + 0.044, z - 0.175)],
               [(0.050, 0.016), (0.050, 0.014), (0.046, 0.014), (0.042, 0.016), (0.040, 0.013)], CLOTHES[(seed + 6) % 10], 10, flat=(0, 1, 0), wob=0.10, rng=rng)
        C.emit(prefix + "_Dresser_Garment")
    if things:
        make_things(prefix + "_Dresser", *xf((0, 0, 0))[:2], z0 + h, [(t[0], t[1], t[2]) + tuple(t[3:]) for t in things], seed=seed, out=out)
    return z0 + h


def make_real_nightstand(prefix, x, y, out, *, w=0.46, d=0.40, h=0.60, col=WHITE, pull='knob', pull_col=BRASS, seed=1, z0=0.0, shelf_books=3, ajar=0.030):
    """A nightstand: (x, y) the middle of its BACK on the wall's face. Turned legs, one drawer (ajar a finger), an open shelf below
    with a few books and a box of tissues. Returns the height of its top."""
    rng = random.Random(seed * 29 + 1)
    xf = frame_to(x, y, out, z0)
    S = Solid(xf)
    for sx in (-1, 1):
        for v in (0.030, d - 0.030):
            S.box((sx * (w / 2 - 0.026), v, h / 2 - 0.012), (0.038, 0.038, h - 0.024), col, 0.005)
        S.box((sx * (w / 2 - 0.022), d / 2, h - 0.11), (0.016, d - 0.07, 0.17), col)
        S.box((sx * (w / 2 - 0.026), d / 2, 0.165), (0.018, d - 0.07, 0.030), col)
    S.box((0, 0.020, h - 0.11), (w - 0.07, 0.014, 0.17), col)
    S.box((0, d / 2, h - 0.200), (w - 0.06, d - 0.05, 0.014), col)
    S.box((0, d / 2, 0.175), (w - 0.05, d - 0.03, 0.020), col, 0.003)
    S.box((0, d / 2 + 0.004, h - 0.012), (w + 0.026, d + 0.020, 0.026), col, 0.007)
    _drawer_front(S, 0, h - 0.110, w - 0.096, 0.142, d - 0.032, col, pull, rng, pull_col, ajar)
    S.emit(prefix + "_Nightstand")
    if shelf_books:
        B = Solid(xf)
        _book_pile(B, -0.06, d / 2, 0.186, shelf_books, rng, 0.21, 0.15)
        _thing(B, 'tissue', 0.105, d / 2 + 0.02, 0.186, rng)
        B.emit(prefix + "_Nightstand_Books")
    return z0 + h + 0.001


def make_real_desk(prefix, x, y, out, *, w=1.24, d=0.60, h=0.76, col=OAK, dark=None, pedestal=1, pull='knob', pull_col=BRASS, seed=1, z0=0.0, gap=0.0):
    """A writing desk: (x, y) the middle of its BACK. A top with a rounded edge, an apron, a pedestal of three drawers at one end
    (pedestal +1 = the right-hand end of someone standing with the back to the wall, -1 the other, 0 none), a pencil drawer over
    the knees, two square tapered legs at the other end, a modesty panel. Returns the height of the top."""
    rng = random.Random(seed * 43 + 1)
    dark = dark or _tint(col, 0.84)
    xf = frame_to(x, y, out, z0)
    S = Solid(xf)
    S.box((0, d / 2 + gap, h - 0.016), (w, d, 0.032), col, 0.010)
    S.box((0, d / 2 + gap, h - 0.040), (w - 0.03, d - 0.03, 0.018), dark, 0.004)
    legs = [(sx, v) for sx in ((-1, 1) if not pedestal else (-pedestal,)) for v in (0.045, d - 0.045)]
    for sx, v in legs:
        S.prism([(-0.024, -0.024), (0.024, -0.024), (0.024, 0.024), (-0.024, 0.024)], h - 0.048, 0.0, dark, 'Z', at=(sx * (w / 2 - 0.045), v + gap, 0), top=0.72)
    kn0, kn1 = -w / 2 + 0.07, w / 2 - 0.07
    if pedestal:
        pw = min(0.36, w * 0.32)
        pu = pedestal * (w / 2 - pw / 2 - 0.020)
        S.box((pu, d / 2 + gap - 0.006, 0.05 + (h - 0.10) / 2), (pw, d - 0.070, h - 0.10), dark, 0.004)
        S.box((pu, d / 2 + gap - 0.02, 0.025), (pw - 0.03, d - 0.12, 0.05), _tint(dark, 0.7))
        zz = 0.070
        for k, hh in enumerate((0.255, 0.170, 0.150)):
            _drawer_front(S, pu, zz + hh / 2, pw - 0.022, hh, d - 0.046 + gap, col, pull, rng, pull_col, 0.045 if k == 1 else 0.0)
            zz += hh + 0.012
        if pedestal > 0:
            kn1 = pu - pw / 2
        else:
            kn0 = pu + pw / 2
    km, kw = (kn0 + kn1) / 2, kn1 - kn0
    S.box((km, d - 0.050 + gap, h - 0.088), (kw, 0.018, 0.080), dark)
    _drawer_front(S, km, h - 0.094, kw * 0.66, 0.062, d - 0.044 + gap, col, pull, rng, pull_col, 0.0)
    S.box((km, 0.030 + gap, h * 0.60), (kw + 0.04, 0.016, h * 0.50), dark, 0.003)
    for sx in ((-1, 1) if not pedestal else (-pedestal,)):
        S.box((sx * (w / 2 - 0.045), d / 2 + gap, h - 0.088), (0.018, d - 0.12, 0.080), dark)
    S.emit(prefix + "_Desk")
    return z0 + h


def make_real_chair(prefix, x, y, yaw=0.0, *, col=OAK, seat_col=None, w=0.43, seat_h=0.45, back_h=0.92, cushion=True, seed=1):
    """A side chair, its back at -v of yaw (someone sitting looks along +v): splayed legs, stretchers, a dished seat, a raked back
    of five flat slats under a curved crest, a tied cushion."""
    xf = frame_yaw(x, y, yaw)
    S = Solid(xf)
    hw = w / 2
    for sx in (-1, 1):
        S.limb([(sx * (hw - 0.05), hw - 0.05, seat_h - 0.02), (sx * (hw - 0.035), hw - 0.035, seat_h * 0.5), (sx * (hw - 0.015), hw - 0.015, 0.0)], [(0.020, 0.020), (0.024, 0.024), (0.015, 0.015)], col, 10)
        S.limb([(sx * (hw - 0.05), -hw + 0.05, seat_h - 0.02), (sx * (hw - 0.035), -hw + 0.03, seat_h * 0.5), (sx * (hw - 0.015), -hw - 0.005, 0.0)], [(0.020, 0.020), (0.024, 0.024), (0.015, 0.015)], col, 10)
        S.limb([(sx * (hw - 0.034), hw - 0.034, seat_h * 0.42), (sx * (hw - 0.034), -hw + 0.024, seat_h * 0.42)], (0.012, 0.012), col, 8)
        S.limb([(sx * (hw - 0.045), -hw + 0.045, seat_h - 0.01), (sx * (hw - 0.035), -hw + 0.010, seat_h + 0.22), (sx * (hw - 0.030), -hw - 0.040, back_h - 0.05)], [(0.019, 0.019), (0.018, 0.018), (0.014, 0.016)], col, 10)
    S.limb([(-(hw - 0.034), 0.0, seat_h * 0.42), (hw - 0.034, 0.0, seat_h * 0.42)], (0.012, 0.012), col, 8)
    S.box((0, 0, seat_h - 0.018), (w, w, 0.036), col, 0.014)
    for sg in range(5):
        u = (-2 + sg) * (w * 0.165)
        S.limb([(u, -hw + 0.040, seat_h - 0.01), (u, -hw + 0.012, seat_h + 0.22), (u, -hw - 0.034, back_h - 0.05)], (0.017, 0.007), col, 8, flat=(0, 1, 0))
    cr = [(-hw - 0.005 + (w + 0.01) * i / 8.0, -hw - 0.036 - 0.018 * math.sin(math.pi * i / 8.0), back_h - 0.045 + 0.012 * math.sin(math.pi * i / 8.0)) for i in range(9)]
    S.limb(cr, (0.040, 0.012), col, 8, flat=(0, 1, 0), smooth=False)
    S.emit(prefix + "_Chair")
    if cushion:
        C = Solid(xf)
        _pillow(C, 0.0, 0.0, seat_h + 0.001, w * 0.90, w * 0.90, 0.060, random.Random(seed), seat_col or CLOTHES[9], dent=0.35, n=12)
        C.v, C.f, C.c, C.s = C.v, C.f, C.c, C.s
        C.emit(prefix + "_Chair_Cushion")
    return seat_h


def make_wall_shelf(prefix, point, out, *, w=0.80, d=0.20, t=0.028, col=WHITE, things=(), seed=1, brackets=True, books=0, drop=0.17):
    """A shelf on two curved brackets: point (x, y, z) = the middle of its back edge ON the wall's face, z the TOP of the board. things [(kind, u, v)]; books = how many metres of books from the left end."""
    xf = frame_to(point[0], point[1], out, point[2])
    S = Solid(xf)
    S.box((0, d / 2 + 0.001, -t / 2), (w, d, t), col, 0.006)
    if brackets:
        for sx in (-1, 1):
            u = sx * (w / 2 - 0.10)
            S.box((u, 0.010, -t - drop / 2), (0.028, 0.018, drop), col, 0.004)
            S.limb([(u, 0.012, -t - drop * 0.88), (u, 0.05, -t - drop * 0.56), (u, d * 0.55, -t - drop * 0.26), (u, d * 0.84, -t - 0.012)], (0.010, 0.012), col, 8, smooth=True)
            S.box((u, d * 0.46, -t - 0.008), (0.028, d * 0.86, 0.016), col, 0.003)
    S.emit(prefix + "_Shelf")
    if books:
        rng = random.Random(seed * 3 + 77)
        K = Solid(lambda p: xf((-p[0], d - p[1], p[2])))
        _book_row(K, w / 2 - 0.03 - books, w / 2 - 0.03, d * 0.45, 0.0, 0.24, d - 0.02, rng)
        K.emit(prefix + "_Shelf_Books")
    if things:
        make_things(prefix + "_Shelf", point[0], point[1], point[2], list(things), seed=seed, out=out)


def make_pinboard(prefix, point, out, *, w=1.00, h=0.66, seed=1, col=OAK_DK, cork=(0.72, 0.57, 0.40, 1.0), papers=16, string=True, name=None, pinned_name=None):
    """A framed corkboard thick with things pinned over one another: sheets with a curled corner, photographs with a white border,
    a strip of small photos, cards, a ticket, a ribbon, a string from pin to pin. Nothing on it can be read."""
    rng = random.Random(seed * 61 + 7)
    xf = frame_to(point[0], point[1], out, point[2])
    S = Solid(xf)
    bar, V = 0.034, []
    for o, p in ((0.0, 0.0), (0.0, 0.030), (0.010, 0.034), (bar, 0.028), (bar, 0.0)):
        V += [(-w / 2 + o, p, -h / 2 + o), (w / 2 - o, p, -h / 2 + o), (w / 2 - o, p, h / 2 - o), (-w / 2 + o, p, h / 2 - o)]
    S.add(V, [[i * 4 + k, i * 4 + (k + 1) % 4, ((i + 1) % 5) * 4 + (k + 1) % 4, ((i + 1) % 5) * 4 + k] for i in range(5) for k in range(4)], col)
    S.box((0, 0.008, 0), (w - 2 * bar + 0.004, 0.016, h - 2 * bar + 0.004), cork)
    S.emit(name or prefix + "_Corkboard")
    P = Solid(xf)
    pins = []
    W, H = w / 2 - bar - 0.01, h / 2 - bar - 0.01
    lv = 0.017
    kinds = ['sheet', 'sheet', 'photo', 'card', 'photo', 'sheet', 'strip', 'note', 'photo', 'card', 'note', 'ticket', 'photo', 'note', 'sheet', 'card', 'note', 'photo', 'ticket', 'note']
    ncol = max(2, int(round(math.sqrt(papers * W / H))))
    nrow = int(math.ceil(papers / float(ncol)))
    order = [(c_, r_) for r_ in range(nrow) for c_ in range(ncol)]
    rng.shuffle(order)
    for k in range(papers):
        kd = kinds[k % len(kinds)]
        pw, ph = {'sheet': (0.216, 0.279), 'photo': (0.152, 0.108), 'card': (0.140, 0.108), 'strip': (0.052, 0.200), 'note': (0.076, 0.076), 'ticket': (0.120, 0.050)}[kd]
        if kd == 'photo' and k % 3 == 1:
            pw, ph = ph, pw
        gc, gr = order[k % len(order)]
        cx = -W + 2 * W * (gc + 0.5 + rng.uniform(-0.26, 0.26) + (0.25 if gr % 2 else -0.15)) / ncol
        cz = -H + 2 * H * (gr + 0.5 + rng.uniform(-0.22, 0.22)) / nrow
        cx, cz = max(-W + pw / 2, min(W - pw / 2, cx)), max(-H + ph / 2, min(H - ph / 2, cz))
        a = rng.uniform(-0.13, 0.13)
        c, s = math.cos(a), math.sin(a)
        lv += 0.0011
        cl = rng.uniform(0.006, 0.016) if kd in ('sheet', 'note', 'card') else 0.002
        co = {'sheet': PAPER, 'photo': (0.96, 0.96, 0.94, 1.0), 'card': rng.choice(CLOTHES), 'strip': (0.90, 0.90, 0.88, 1.0), 'note': rng.choice(((0.96, 0.90, 0.52, 1.0), (0.94, 0.72, 0.74, 1.0), (0.68, 0.84, 0.76, 1.0))), 'ticket': (0.88, 0.80, 0.62, 1.0)}[kd]

        def Q(p, q, o, cx=cx, cz=cz, c=c, s=s):
            return (cx + p * c - q * s, o, cz + p * s + q * c)
        g = []
        for i in range(6):
            row = []
            for j in range(6):
                p, q = pw * (i / 5.0 - 0.5), ph * (0.5 - j / 5.0)
                bend = cl * ((j / 5.0) ** 2) * (0.6 + 0.8 * abs(i / 5.0 - 0.3)) + 0.004 * math.exp(-((i - 2.5) / 2.0) ** 2) * (j == 0) * 0
                row.append(Q(p, q, lv + bend))
            g.append(row)
        P.sheet(g, 0.0016, co, smooth=False)
        if kd == 'photo':                          # the picture inside its white border: a bit of sky, land, a shape
            P.sheet([[Q((pw - 0.018) * (i / 3.0 - 0.5), (ph - 0.018) * (0.5 - j / 3.0), lv + 0.0016 + cl * (j / 3.0) ** 2) for j in range(4)] for i in range(4)], 0.0012, rng.choice(((0.46, 0.52, 0.58, 1.0), (0.44, 0.50, 0.40, 1.0), (0.60, 0.46, 0.38, 1.0))), smooth=False)
            P.lathe(Q(pw * 0.12, ph * 0.08, lv + 0.003), [(0.0, 0.0), (0.020, 0.0), (0.020, 0.0012), (0.0, 0.0012)], (0.86, 0.82, 0.70, 1.0), 10, 'Y')
        elif kd == 'strip':
            for q in range(4):
                P.box(Q(0, 0.074 - 0.049 * q, lv + 0.0022), (0.040, 0.0016, 0.040), (0.36, 0.34, 0.34, 1.0), roll=0.0, pitch=-a)
        elif kd == 'sheet':                        # ruled marks, never words
            for q in range(7):
                P.box(Q(-0.010 * (q % 2), 0.095 - 0.026 * q, lv + 0.0016 + cl * (0.16 + 0.093 * q) ** 2 * 0.8), (0.150 - 0.030 * (q % 3), 0.0014, 0.006), (0.60, 0.60, 0.62, 1.0), pitch=-a)
        pin = Q(0, ph / 2 - 0.012, lv + 0.002)
        pins.append(pin)
        P.lathe(pin, [(0.0, 0.0), (0.0065, 0.0), (0.0045, 0.006), (0.0075, 0.012), (0.0, 0.015)], rng.choice(((0.80, 0.24, 0.20, 1.0), (0.24, 0.40, 0.62, 1.0), (0.90, 0.78, 0.30, 1.0), (0.92, 0.92, 0.92, 1.0))), 9, 'Y')
    if string and len(pins) > 6:
        path = [pins[0], pins[3], pins[7], pins[2]]
        for a_, b_ in zip(path, path[1:]):
            P.tube([(a_[0], a_[1] + 0.010, a_[2]), ((a_[0] + b_[0]) / 2, max(a_[1], b_[1]) + 0.012, (a_[2] + b_[2]) / 2 - 0.012), (b_[0], b_[1] + 0.010, b_[2])], 0.0022, (0.72, 0.26, 0.24, 1.0), 5)
    P.lathe((W * 0.80, lv + 0.004, H * 0.55), [(0.0, 0.0), (0.036, 0.0), (0.036, 0.004), (0.022, 0.007), (0.0, 0.007)], (0.30, 0.44, 0.66, 1.0), 16, 'Y')          # a rosette and its two tails
    for sg in (-1, 1):
        P.box((W * 0.80 + sg * 0.013, lv + 0.004, H * 0.55 - 0.070), (0.018, 0.003, 0.100), (0.30, 0.44, 0.66, 1.0), pitch=sg * 0.10)
    P.emit(pinned_name or prefix + "_Pinned_Paper")


def make_ceiling_fan(prefix, x, y, ceil, *, blades=5, r=0.66, drop=0.30, blade_t=0.025, blade_col=OAK, metal=WHITE, phase=0.21, light=True, chain=True, pitch=0.21, join=True):
    """A ceiling fan with its blades on irons: canopy, downrod, a two-step motor, `blades` paddles 2.5 cm thick, pitched, a glass bowl
    light with a finial, two pull chains of beads. Returns the height of the blades. Parts: <prefix>_Blades is apart, so it can turn."""
    S = Solid(lambda p: (x + p[0], y + p[1], ceil + p[2]))
    S.lathe((0, 0, 0), [(0.0, -0.085), (0.024, -0.085), (0.046, -0.070), (0.078, -0.030), (0.084, 0.0), (0.0, 0.0)], metal, 20, 'Z', True)
    S.lathe((0, 0, 0), [(0.0, -drop), (0.016, -drop), (0.016, -0.075), (0.0, -0.075)], metal, 12)
    S.lathe((0, 0, -drop), [(0.0, -0.135), (0.088, -0.135), (0.100, -0.115), (0.150, -0.100), (0.158, -0.080), (0.158, -0.040), (0.140, -0.018), (0.080, 0.0), (0.036, 0.018), (0.030, 0.045), (0.0, 0.045)], metal, 28, 'Z', True)
    zb = -drop - 0.112
    B = Solid(lambda p: (x + p[0], y + p[1], ceil + p[2]))
    for k in range(blades):
        a = phase + 2 * math.pi * k / blades
        ca, sa, cp, sp = math.cos(a), math.sin(a), math.cos(pitch), math.sin(pitch)

        def Pt(l, b, h, ca=ca, sa=sa, zb=zb):
            b2, h2 = b * cp - h * sp, b * sp + h * cp
            return (l * ca - b2 * sa, l * sa + b2 * ca, zb + h2)
        out = [(0.215, -0.050), (0.260, -0.062), (r * 0.70, -0.070), (r - 0.050, -0.074), (r - 0.012, -0.060), (r, -0.030), (r, 0.030), (r - 0.012, 0.060), (r - 0.050, 0.074), (r * 0.70, 0.070), (0.260, 0.062), (0.215, 0.050)]
        n = len(out)
        V = [Pt(l, b, -blade_t / 2) for l, b in out] + [Pt(l, b, blade_t / 2) for l, b in out]
        B.add(V, [list(reversed(range(n))), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], blade_col)
        # the iron: an arm from the motor that forks onto the blade
        S.limb([(0.120 * ca, 0.120 * sa, zb + 0.012), (0.175 * ca, 0.175 * sa, zb - 0.004), Pt(0.230, 0, -blade_t / 2 - 0.008), Pt(0.300, 0, -blade_t / 2 - 0.007)], [(0.020, 0.010), (0.016, 0.009), (0.030, 0.008), (0.036, 0.007)], metal, 8, smooth=False)
        for sg in (-1, 1):
            S.lathe(Pt(0.262, sg * 0.026, -blade_t / 2 - 0.010), [(0.0, -0.005), (0.008, -0.004), (0.008, 0.004), (0.0, 0.004)], metal, 8)
    B.emit(prefix + "_Blades")
    zl = -drop - 0.135
    if light:
        S.lathe((0, 0, zl), [(0.0, -0.022), (0.082, -0.022), (0.110, -0.010), (0.096, 0.004), (0.0, 0.004)], metal, 24, 'Z', True)
        S.lathe((0, 0, zl), [(0.0, -0.118), (0.040, -0.114), (0.088, -0.092), (0.118, -0.056), (0.124, -0.020), (0.0, -0.020)], (0.97, 0.95, 0.88, 1.0), 24, 'Z', True)
        S.lathe((0, 0, zl), [(0.0, -0.146), (0.010, -0.140), (0.012, -0.128), (0.018, -0.120), (0.0, -0.112)], metal, 12)
    if chain:
        for u, L, off in ((0.085, 0.24, 0.02), (-0.070, 0.18, -0.05)):
            z1 = zl - 0.012
            for q in range(int(L / 0.012)):
                S.lathe((u * 1.32, off, z1 - 0.012 * q), [(0.0, -0.0055), (0.0050, 0.0), (0.0, 0.0055)], BRASS, 5)
            S.lathe((u * 1.32, off, z1 - L - 0.030), [(0.0, 0.0), (0.011, 0.006), (0.013, 0.018), (0.006, 0.032), (0.0, 0.036)], BRASS, 10)
    S.emit(prefix + "_Fan_Body")
    return ceil + zb


def make_floor_register(prefix, x, y, along='X', *, w=0.32, d=0.14, z0=0.0, col=(0.62, 0.58, 0.50, 1.0), wall=None):
    """A heating register: a bevelled frame with louvres over a dark hollow. On the floor by default; wall = (point (x, y, z), out)
    or 'ceiling' with z0 = the ceiling's height puts the same grille there."""
    if wall == 'ceiling':
        c, s = (1, 0) if along == 'X' else (0, 1)
        xf = lambda p: (x + p[0] * c - p[1] * s, y + p[0] * s + p[1] * c, z0 - p[2])
    elif wall:
        f = frame_to(wall[0][0], wall[0][1], wall[1], wall[0][2])
        xf = lambda p: f((p[0], p[2], p[1]))
    else:
        c, s = (1, 0) if along == 'X' else (0, 1)
        xf = lambda p: (x + p[0] * c - p[1] * s, y + p[0] * s + p[1] * c, z0 + p[2])
    S = Solid(xf)
    bar, V = 0.022, []
    for o, h in ((0.0, 0.0), (0.004, 0.012), (bar, 0.016), (bar, 0.0)):
        V += [(-w / 2 + o, -d / 2 + o, h), (w / 2 - o, -d / 2 + o, h), (w / 2 - o, d / 2 - o, h), (-w / 2 + o, d / 2 - o, h)]
    S.add(V, [[i * 4 + k, i * 4 + (k + 1) % 4, ((i + 1) % 4) * 4 + (k + 1) % 4, ((i + 1) % 4) * 4 + k] for i in range(4) for k in range(4)], col)
    S.box((0, 0, 0.0015), (w - 2 * bar, d - 2 * bar, 0.003), DARK)
    n = max(4, int((w - 2 * bar) / 0.026))
    for k in range(n):
        S.box((-w / 2 + bar + (w - 2 * bar) * (k + 0.5) / n, 0, 0.0085), (0.012, d - 2 * bar + 0.002, 0.011), col, 0.0, pitch=0.35)
    S.box((0, 0, 0.0095), (w - 2 * bar, 0.012, 0.012), col)
    return S.emit(prefix + "_Vent_Grille")


def make_smoke_detector(prefix, x, y, ceil, *, r=0.066):
    S = Solid(lambda p: (x + p[0], y + p[1], ceil + p[2]))
    S.lathe((0, 0, 0), [(0.0, -0.044), (r * 0.52, -0.044), (r * 0.62, -0.036), (r * 0.62, -0.031), (r * 0.94, -0.028), (r, -0.016), (r, 0.0), (0.0, 0.0)], WHITE, 24)
    for k in range(10):
        a = k * math.pi / 5
        S.box((r * 0.80 * math.cos(a), r * 0.80 * math.sin(a), -0.030), (0.016, 0.005, 0.006), _tint(WHITE, 0.6), yaw=a)
    S.lathe((0.016, 0.010, -0.044), [(0.0, -0.003), (0.006, -0.002), (0.006, 0.0), (0.0, 0.0)], (0.70, 0.20, 0.18, 1.0), 8)
    return S.emit(prefix + "_Smoke_Alarm")


def make_rug(prefix, x, y, w, d, *, z0=0.0, t=0.020, col=(0.40, 0.48, 0.66, 1.0), col2=None, fringe=True, corner=0, border=True, seed=1, name=None):
    """A rug 2 cm thick: a surface that rolls a little, a border, a fringe of tassels at the two short ends, one corner turned
    over (corner 0..3 = (-,-), (+,-), (+,+), (-,+); None = none). (x, y) the middle, w along X, d along Y."""
    rng = random.Random(seed * 7 + 5)
    col2 = col2 or _tint(col, 1.45)
    S = Solid(lambda p: (x + p[0], y + p[1], z0 + p[2]))
    na, nb = max(10, int(w / 0.07)), max(10, int(d / 0.07))
    F = Folds(seed + 9, 5, (-w / 2, w / 2, -d / 2, d / 2), amp=0.010, width=0.07, length=(0.25, 0.7))
    sg = None if corner is None else ((-1, -1), (1, -1), (1, 1), (-1, 1))[corner]
    fold = 0.30 * min(w, d) ** 0.5 * 0.62
    P = []
    for i in range(na + 1):
        row = []
        for j in range(nb + 1):
            a, b = -w / 2 + w * i / na, -d / 2 + d * j / nb
            e = min(w / 2 - abs(a), d / 2 - abs(b))
            h = t / 2 + 0.0005 + F(a, b) * _smooth(e / 0.12)
            if sg:                                 # the corner rolled over along a diagonal
                nx, ny = sg[0] * 0.7071, sg[1] * 0.7071
                s_ = (a * nx + b * ny) - ((w / 2 + d / 2) * 0.7071 - fold)
                if s_ > 0:
                    r = 0.024
                    arc = math.pi * r
                    g = r * math.sin(s_ / r) if s_ < arc else -(s_ - arc)
                    h += r * (1 - math.cos(min(s_, arc) / r))
                    a, b = a + (g - s_) * nx, b + (g - s_) * ny
            row.append((a, b, h))
        P.append(row)

    def paint(i, j):
        a, b = -w / 2 + w * (i + 0.5) / na, -d / 2 + d * (j + 0.5) / nb
        e = min(w / 2 - abs(a), d / 2 - abs(b))
        if border and 0.07 < e < 0.15:
            return col2
        q = (abs(a) / max(0.2, w * 0.22) + abs(b) / max(0.2, d * 0.22))
        return col2 if border and 0.75 < q < 1.0 else col
    S.sheet(P, t, col, under=_tint(col, 0.7), smooth=False, paint=paint)
    if fringe:
        ends = (0, 1)
        alongx = w >= d                            # the fringe hangs off the short ends
        L = d if alongx else w
        n = int(L / 0.030)
        for e in ends:
            for k in range(n):
                q = -L / 2 + L * (k + 0.5) / n
                o = (w if alongx else d) / 2
                a, b = ((1 if e else -1) * o, q) if alongx else (q, (1 if e else -1) * o)
                if sg and a * sg[0] > 0 and b * sg[1] > 0 and (a * sg[0] + b * sg[1]) * 0.7071 > (w / 2 + d / 2) * 0.7071 - fold - 0.02:
                    continue
                o1 = (1 if e else -1) * rng.uniform(0.045, 0.060)
                j_ = rng.uniform(-0.008, 0.008)
                p0, p1 = ((a - (1 if e else -1) * 0.004, b, 0.009), (a + o1, b + j_, 0.005)) if alongx else ((a, b - (1 if e else -1) * 0.004, 0.009), (a + j_, b + o1, 0.005))
                S.limb([p0, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0.009), p1], [(0.006, 0.006), (0.008, 0.007), (0.010, 0.005)], CREAM, 5, wob=0.0, smooth=False)
    return S.emit(name or prefix + "_Rug")


def make_curtain_pair(prefix, x, y, out, *, w=1.70, z_top=2.20, z_bot=0.06, off=0.09, pane=0.46, col=(0.90, 0.88, 0.82, 1.0), rod_col=(0.62, 0.50, 0.32, 1.0), folds=6, deep=0.050, wind=0.0, seed=1, tied=(False, False), sides=(True, True), over=0.22, names=None):
    """A pair of curtains: (x, y) the middle of the window ON the wall's face, `out` into the room, w the window's width. A 3 cm rod
    with finials on brackets `off` from the wall, rings, two cloths of deep folds from the rings to the hem; pane = the width each covers,
    from `over` outside the window inward; tied = drawn back to the side by a band at waist height. wind 0..1 bellies them into the room."""
    rng = random.Random(seed * 41 + 3)
    xf = frame_to(x, y, out)
    R = Solid(xf)
    half = w / 2 + over + 0.06
    R.tube([(-half, off, z_top), (half, off, z_top)], 0.015, rod_col, 12)
    for sg in (-1, 1):
        R.lathe((sg * half, off, z_top), [(0.0, -0.004 * sg), (0.020, 0.0), (0.020, sg * 0.012), (0.012, sg * 0.020), (0.026, sg * 0.040), (0.028, sg * 0.056), (0.014, sg * 0.078), (0.0, sg * 0.084)], rod_col, 14, 'X', True)
        R.tube([(sg * (half - 0.05), 0.0, z_top - 0.025), (sg * (half - 0.05), off * 0.6, z_top - 0.028), (sg * (half - 0.05), off, z_top - 0.012)], 0.010, rod_col, 7)
        R.lathe((sg * (half - 0.05), 0.0, z_top - 0.025), [(0.0, 0.0), (0.028, 0.0), (0.024, 0.008), (0.0, 0.010)], rod_col, 12, 'Y')
    C = Solid(xf)
    Cs = []
    for e, sg in enumerate((-1, 1)):
        if not sides[e]:
            continue
        ph = rng.uniform(0, 6.28)
        u_out, u_in = sg * (w / 2 + over), sg * (w / 2 + over - pane)
        H = z_top - 0.040 - z_bot
        n, m = folds * 8, 26
        P = []
        for i in range(n + 1):
            t = i / float(n)
            row = []
            for j in range(m + 1):
                q = j / float(m)
                z = z_top - 0.040 - H * q
                gather = 1.0
                pull = 0.0
                if tied[e]:
                    k = (z_top - z) / (z_top - 0.98)
                    gather = 1.0 - 0.62 * math.exp(-((z - 0.98) / 0.24) ** 2) - (0.10 * _smooth(k))
                a = 0.55 + 0.45 * _smooth(q / 0.10) + 0.25 * q
                f = 2 * math.pi * folds * t + ph
                w_ = u_out + (u_in - u_out) * t * gather + 0.010 * math.sin(3 * q + f)
                v = off + deep * a * (0.55 + 0.45 * gather) * math.sin(f + 0.5 * math.sin(2.2 * q + ph)) + 0.010 * math.sin(2 * f + 3 * q) * q
                v += wind * 0.20 * math.sin(math.pi * min(1.0, q * 1.1)) * (0.4 + 0.6 * t)
                v = max(0.016, v)
                row.append((w_, v, z + (0.008 * math.sin(f * 0.5) if j == m else 0.0)))
            P.append(row if sg < 0 else row)
        if sg > 0:
            P = P[::-1]
        c0 = Solid(xf)
        c0.sheet(P, 0.010, col, under=_tint(col, 0.94))
        for t in range(folds + 1):                 # the rings, each on its own fold
            uu = u_out + (u_in - u_out) * t / folds
            R.ring((uu, off, z_top - 0.004), 0.024, 0.0045, rod_col, 14, 5, 'X')
        if tied[e]:
            uu = u_out + (u_in - u_out) * 0.5 * 0.40
            c0.ring((uu, off, 0.98), pane * 0.23, 0.020, _tint(col, 0.8), 18, 6, 'Z', 1.0, 0.42)
        nm = (names[e] if names else prefix + ("_Curtain_Drape_W" if e == 0 else "_Curtain_Drape_E"))
        Cs.append(c0.emit(nm))
    R.emit(prefix + "_Curtain_Rod")
    return Cs


# ════════════════════════════════════════════════════════════════ the room's own woodwork
def _run(S, a, b, out, prof, col):
    """a moulding from a to b (x, y): prof [(off the wall, height)]"""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    if L < 0.02:
        return
    V = []
    for e in (a, b):
        V += [(e[0] + out[0] * p, e[1] + out[1] * p, z) for p, z in prof]
    n = len(prof)
    S.add(V, [list(reversed(range(n))), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], col)


def make_crown(prefix, runs, ceil, *, d=0.075, h=0.095, col=WHITE):
    """A coved crown moulding. runs as make_skirting's: [((x0, y0), (x1, y1), out)]."""
    S = Solid()
    prof = [(0, ceil), (0, ceil - h), (0.012, ceil - h), (0.014, ceil - h + 0.014), (0.024, ceil - h + 0.020), (0.036, ceil - 0.050), (0.052, ceil - 0.030), (d - 0.012, ceil - 0.020), (d - 0.010, ceil - 0.010), (d, ceil - 0.008), (d, ceil)]
    for a, b, out in runs:
        _run(S, a, b, _DIR[out] if isinstance(out, str) else out, prof, col)
    return S.emit(prefix + "_Crown")


def make_wainscot(prefix, runs, *, h=0.92, step=0.42, z0=0.10, col=WHITE, t=0.014, fields=True):
    """Panelling round the lower wall: uprights about `step` apart, a raised bevelled field in each bay, a rail with a cap. runs as
    make_skirting's; put the skirting on the same runs moved off the wall by `t`, or let its back sit in the panel."""
    S = Solid()
    for a, b, out in runs:
        o = _DIR[out] if isinstance(out, str) else out
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 0.05:
            continue
        d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        _run(S, a, b, o, [(0, z0 - 0.02), (t * 0.45, z0 - 0.02), (t * 0.45, h - 0.02), (0, h - 0.02)], _tint(col, 0.97))
        _run(S, a, b, o, [(0, h - 0.095), (t + 0.004, h - 0.095), (t + 0.004, h - 0.010), (t + 0.026, h - 0.004), (t + 0.030, h + 0.012), (t + 0.020, h + 0.020), (0, h + 0.020)], col)
        n = max(1, int(round(L / step)))
        for k in range(n + 1):
            q = min(max(L * k / n, 0.030), L - 0.030)
            c0, c1 = q - 0.030, q + 0.030
            _run(S, (a[0] + d[0] * c0, a[1] + d[1] * c0), (a[0] + d[0] * c1, a[1] + d[1] * c1), o, [(0, z0), (t + 0.002, z0), (t + 0.002, h - 0.08), (0, h - 0.08)], col)
            q1 = min(max(L * (k + 1) / n, 0.030), L - 0.030)
            if fields and k < n and q1 - q > 0.20:         # the field: a bevel up to a flat face, 5 cm in from the uprights
                zb = z0 + (0.075 if z0 < 0.2 else 0.05)
                e0, e1, f0, f1 = q + 0.075, q1 - 0.075, zb, h - 0.140
                P = lambda c_, z_, v_: (a[0] + d[0] * c_ + o[0] * v_, a[1] + d[1] * c_ + o[1] * v_, z_)
                m = 0.030
                V = [P(e0, f0, 0.004), P(e1, f0, 0.004), P(e1, f1, 0.004), P(e0, f1, 0.004), P(e0, f0, t), P(e1, f0, t), P(e1, f1, t), P(e0, f1, t),
                     P(e0 + m, f0 + m, t + 0.008), P(e1 - m, f0 + m, t + 0.008), P(e1 - m, f1 - m, t + 0.008), P(e0 + m, f1 - m, t + 0.008)]
                S.add(V, [[3, 2, 1, 0], [8, 9, 10, 11]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)] + [[4 + i, 4 + (i + 1) % 4, 8 + (i + 1) % 4, 8 + i] for i in range(4)], col)
    return S.emit(prefix + "_Wainscot_Panelling")


def make_deep_window(prefix, x, y, out, *, w, h, z_mid, wall_t=0.20, units=2, col=WHITE, stool=0.12, raised=0.0, glass=True, casing=True, muntins=0, names=None):
    """A double-hung window in a CUT opening: (x, y) the middle of the opening on the wall's centre line, `out` = into the room.
    `units` sashes side by side; each has an upper sash set back and a lower sash in front of it (raised by `raised` m), a sash lock;
    a deep casing, a stool with horns and an apron. Glass is <prefix>_Glass, one pane, see-through."""
    xf = frame_to(x, y, out, z_mid)
    S = Solid(xf)
    f = wall_t / 2
    b = 0.030
    for sx in (-1, 1):
        S.box((sx * (w / 2 - b / 2), 0, 0), (b, wall_t + 0.002, h), col)
    S.box((0, 0, h / 2 - b / 2), (w - 2 * b, wall_t + 0.002, b), col)
    S.box((0, -0.03, -h / 2 + b / 2), (w - 2 * b, wall_t - 0.05, b), col)
    iw = w - 2 * b
    mw = 0.060
    uw = (iw - mw * (units - 1)) / units
    for k in range(units - 1):
        S.box((-iw / 2 + uw * (k + 1) + mw * (k + 0.5), 0.010, 0), (mw, wall_t - 0.03, h - 2 * b), col, 0.004)
    zlo, zhi = -h / 2 + b, h / 2 - b
    zm = (zlo + zhi) / 2
    st = 0.046
    for k in range(units):
        u0 = -iw / 2 + (uw + mw) * k
        um = u0 + uw / 2
        for v, a0, a1 in ((-0.028, zm - 0.020, zhi), (0.012, zlo + raised, zm + 0.024 + raised)):
            for sx in (-1, 1):
                S.box((um + sx * (uw / 2 - st / 2), v, (a0 + a1) / 2), (st, 0.034, a1 - a0), col, 0.004)
            S.box((um, v, a1 - 0.020), (uw - 2 * st + 0.002, 0.034, 0.040), col, 0.004)
            S.box((um, v, a0 + (0.034 if v > 0 else 0.020)), (uw - 2 * st + 0.002, 0.034, 0.068 if v > 0 else 0.040), col, 0.004)
            for q in range(muntins):
                S.box((um - uw / 2 + st + (uw - 2 * st) * (q + 1) / (muntins + 1), v, (a0 + a1) / 2), (0.022, 0.026, a1 - a0 - 0.06), col)
        S.box((um, 0.026, zm + 0.040 + raised), (0.050, 0.020, 0.014), BRASS, 0.003)
        S.box((um + 0.010, 0.036, zm + 0.050 + raised), (0.012, 0.034, 0.010), BRASS, 0.002)
        for sx in (-1, 1):
            S.box((um + sx * uw * 0.22, 0.036, zlo + 0.030 + raised), (0.060, 0.016, 0.012), BRASS, 0.003)
    if casing:
        cw = 0.090
        for sx in (-1, 1):
            u = sx * (w / 2 + cw / 2 - 0.004)
            S.box((u, f + 0.010, -0.0), (cw, 0.020, h + 0.002), col, 0.004)
            S.box((u + sx * cw * 0.30, f + 0.016, 0), (cw * 0.34, 0.032, h + 0.002), col, 0.006)
        W = w + 2 * cw + 0.004
        S.box((0, f + 0.012, h / 2 + 0.056), (W, 0.024, 0.114), col, 0.004)
        S.box((0, f + 0.022, h / 2 + 0.010), (W + 0.02, 0.044, 0.022), col, 0.005)
        S.box((0, f + 0.028, h / 2 + 0.122), (W + 0.05, 0.056, 0.026), col, 0.006)
        S.box((0, f + 0.010, -h / 2 - 0.072), (W - 0.02, 0.020, 0.085), col, 0.005)
        S.box((0, (f + stool) / 2 + 0.005 - 0.010, -h / 2 - 0.004), (w - 0.004, f + stool - 0.01, 0.032), col, 0.006)
        S.box((0, f + stool / 2, -h / 2 - 0.004), (W + 0.05, stool, 0.034), col, 0.010)
    S.emit((names or {}).get('frame', prefix + "_Window_Frame"))
    if glass:
        P = Solid(xf)
        P.box((0, -0.008, 0), (iw - 0.004, 0.006, h - 2 * b - 0.004), (0.62, 0.70, 0.78, 0.45))
        P.emit((names or {}).get('glass', prefix + "_Glass"))


def make_coat_hooks(prefix, point, out, *, w=0.70, hooks=4, col=OAK, hang=(('hoodie', 0, 0), ('coat', 2, 3)), seed=1):
    """A peg rail on a wall with clothes hung on it by the neck: point = its middle on the wall's face; hang = (kind, which hook,
    which of CLOTHES). kinds: any garment, 'bag' (a cloth tote), 'cap'."""
    xf = frame_to(point[0], point[1], out, point[2])
    rng = random.Random(seed * 5 + 9)
    S = Solid(xf)
    S.box((0, 0.012, 0), (w, 0.024, 0.090), col, 0.008)
    us = [-w / 2 + w * (k + 0.5) / hooks for k in range(hooks)]
    for u in us:
        S.lathe((u, 0.024, 0.0), [(0.0, 0.0), (0.016, 0.0), (0.012, 0.006), (0.0, 0.007)], IRON, 10, 'Y')
        S.limb([(u, 0.026, 0.0), (u, 0.060, 0.006), (u, 0.078, 0.036)], [(0.007, 0.007), (0.007, 0.007), (0.010, 0.010)], IRON, 7)
        S.limb([(u, 0.026, -0.022), (u, 0.050, -0.034), (u, 0.062, -0.016)], [(0.006, 0.006), (0.006, 0.006), (0.009, 0.009)], IRON, 7)
    S.emit(prefix + "_Coat_Hooks")
    C = Solid(xf)
    for kind, k, c in hang:
        u, col_ = us[k % hooks], CLOTHES[c % 10]
        if kind == 'bag':
            C.limb([(u, 0.074, 0.010), (u - 0.035, 0.074, -0.10), (u - 0.095, 0.070, -0.28)], (0.013, 0.005), col_, 8)
            C.limb([(u, 0.080, 0.010), (u + 0.035, 0.080, -0.10), (u + 0.095, 0.076, -0.28)], (0.013, 0.005), col_, 8)
            C.loft([[(u + 0.165 * r_ * math.copysign(abs(math.cos(t)) ** 0.5, math.cos(t)) * (1 + 0.03 * math.sin(3 * t + q)), 0.070 + th * math.sin(t) * (1 + 0.25 * math.sin(4 * t + 5 * q)), z) for t in [2 * math.pi * i / 24 for i in range(24)]]
                    for q, (r_, th, z) in enumerate(((0.80, 0.020, -0.66), (0.97, 0.046, -0.62), (1.0, 0.056, -0.50), (1.0, 0.045, -0.38), (0.98, 0.028, -0.27), (0.94, 0.018, -0.275), (0.93, 0.024, -0.34)))], col_)
        elif kind == 'cap':
            C.lathe((u, 0.085, -0.055), [(0.0, 0.085), (0.040, 0.078), (0.075, 0.050), (0.088, 0.0), (0.080, 0.0), (0.060, 0.050), (0.0, 0.070)][::-1], col_, 16, 'Z', True)
            C.limb([(u - 0.055, 0.150, -0.060), (u, 0.195, -0.075), (u + 0.055, 0.150, -0.060)], (0.010, 0.030), _tint(col_, 0.8), 8, flat=(0, 1, 0))
        else:                                      # hung by its loop: the shoulders fall in, the back to the wall
            T = Solid(lambda p, u=u: xf((u + p[0], 0.080 + p[1], p[2])))
            _garment(T, kind, 0.0, 0.0, 0.085, col_, rng, turn=math.pi / 2 + rng.uniform(-0.10, 0.10), hanger=False)
            for i, p in enumerate(T.v):            # keep it off the wall
                pass
            n = len(C.v)
            C.v += T.v; C.f += [[i + n for i in f] for f in T.f]; C.c += T.c; C.s += T.s
    C.emit(prefix + "_Hung_Garment")


def make_carton(prefix, x, y, yaw=0.0, *, w=0.42, d=0.34, h=0.32, z0=0.0, col=(0.72, 0.58, 0.40, 1.0), open_=False, fill='books', seed=1, name=None):
    """A cardboard box: a strip of tape and a hand-hole, or open with its four flaps out and things standing in it."""
    rng = random.Random(seed * 23 + 1)
    S = Solid(frame_yaw(x, y, yaw, z0))
    t = 0.008
    if not open_:
        S.box((0, 0, h / 2), (w, d, h), col, 0.004)
        S.box((0, 0, h + 0.0012), (w * 0.99, 0.055, 0.0024), _tint(col, 1.22))
        S.box((0, 0, h + 0.0008), (w * 0.99, 0.004, 0.004), _tint(col, 0.6))
        for sg in (-1, 1):
            S.box((sg * (w / 2 + 0.0008), 0, h * 0.72), (0.0024, 0.085, 0.026), _tint(col, 0.55))
    else:
        for sg in (-1, 1):
            S.box((sg * (w / 2 - t / 2), 0, h / 2), (t, d, h), col)
            S.box((0, sg * (d / 2 - t / 2), h / 2), (w - 2 * t, t, h), col)
            S.box((sg * (w / 2 + 0.048), 0, h + 0.020), (0.110, d - 0.01, 0.006), _tint(col, 1.06), pitch=-sg * 0.45)
            S.box((0, sg * (d / 2 + 0.055), h - 0.020), (w - 0.01, 0.120, 0.006), _tint(col, 1.06), roll=-sg * 0.42)
        S.box((0, 0, 0.004), (w - 2 * t, d - 2 * t, 0.008), col)
        S.box((0, 0, h * 0.45), (w - 0.03, d - 0.03, 0.01), _tint(col, 0.6))
        if fill == 'books':
            a = -w / 2 + 0.02
            while a < w / 2 - 0.06:
                tt = rng.uniform(0.02, 0.04)
                _book(S, a, rng.uniform(-0.02, 0.02), h * 0.46, tt, rng.uniform(0.17, 0.22), d - 0.08, rng.choice(SPINES), lean=rng.uniform(-0.05, 0.02))
                a += tt + 0.004
        else:
            _crumple(S, 0.0, 0.0, h * 0.46, w * 0.40, d * 0.40, h * 0.62, CLOTHES[(seed + 2) % 10], seed + 5)
            _thing(S, 'bear', w * 0.10, 0.0, h * 0.80, rng, -1, 1.1)
    return S.emit(name or prefix + "_Cardboard_Carton")


def make_open_book(prefix, x, y, yaw=0.0, *, z0=0.0, w=0.21, h=0.28, t=0.016, face_down=False, col=(0.40, 0.48, 0.60, 1.0), seed=1, name=None):
    """A book left open: two swelling blocks of pages on its boards, or lying face down like a little roof."""
    S = Solid(frame_yaw(x, y, yaw, z0))
    n = 8
    if face_down:
        for sg in (-1, 1):
            S.sheet([[(sg * w * i / n, -h / 2 + h * j / 2.0, 0.006 + 0.045 * (1 - i / float(n)) ** 1.3) for j in range(3)] for i in range(n + 1)][::sg], 0.008, col, smooth=False)
            S.sheet([[(sg * (0.006 + (w - 0.012) * i / n), -h / 2 + 0.005 + (h - 0.010) * j / 2.0, 0.001 + 0.036 * (1 - i / float(n)) ** 1.3) for j in range(3)] for i in range(n + 1)][::sg], 0.006, PAPER, smooth=False)
        return S.emit(name or prefix + "_Open_Book")
    for sg in (-1, 1):
        S.box((sg * (w / 2 + 0.002), 0, 0.002), (w + 0.004, h + 0.008, 0.004), col)
        top = [(sg * w * i / n, 0.004 + t * (0.35 + 0.65 * math.sin(math.pi * min(1.0, 0.16 + 0.84 * i / n)) ** 0.6)) for i in range(n + 1)]
        poly = [(0.0, 0.004)] + [(sg * w, 0.004)] + top[::-1]
        S.prism(poly, -h / 2, h / 2, PAPER, 'Y')
        for k in range(6):                         # lines and a picture, no words
            S.box((sg * w * 0.52, h * 0.36 - 0.026 * k - (0.10 if sg > 0 else 0.0), 0.004 + t * 1.01), (w * (0.62 - 0.1 * (k % 3)), 0.007, 0.0018), (0.62, 0.62, 0.64, 1.0))
    S.box((w * 0.52, h * 0.30, 0.004 + t * 1.01), (w * 0.62, h * 0.22, 0.0020), (0.56, 0.62, 0.60, 1.0))
    return S.emit(name or prefix + "_Open_Book")


def make_plank_floor(prefix, x0, y0, x1, y1, *, along='Y', w=0.145, z0=0.0, col=(0.62, 0.50, 0.36, 1.0), seed=1, vary=0.09, name=None):
    """A floor of real boards from (x0, y0) to (x1, y1): each its own length and shade, a 6 mm groove between them, the tops at z0
    (lay it over a slab whose top is at z0 - 0.02)."""
    rng = random.Random(seed * 3 + 41)
    S = Solid()
    a0, a1, b0, b1 = (y0, y1, x0, x1) if along == 'Y' else (x0, x1, y0, y1)
    n = max(1, int(round((b1 - b0) / w)))
    pw = (b1 - b0) / n
    for k in range(n):
        u, first = a0, True
        while u < a1 - 1e-6:
            ln = min(a1 - u, rng.uniform(0.35, 1.2) if first else rng.uniform(1.0, 1.9))
            if a1 - u - ln < 0.30:
                ln = a1 - u
            c = ((u + ln / 2), b0 + pw * (k + 0.5))
            t = _tint(col, 1.0 + rng.uniform(-vary, vary))
            S.box((c[1], c[0], z0 - 0.008) if along == 'Y' else (c[0], c[1], z0 - 0.008), (pw - 0.006, ln - 0.005, 0.016) if along == 'Y' else (ln - 0.005, pw - 0.006, 0.016), t, 0.0)
            u, first = u + ln, False
    return S.emit(name or prefix + "_Plank_Floor")


def make_board_ceiling(prefix, x0, y0, x1, y1, ceil, *, along='Y', w=0.24, col=(0.94, 0.94, 0.92, 1.0), t=0.014, vary=0.03, seed=1, name=None):
    """A painted board ceiling: boards `w` wide with a bevelled groove between them, their faces at `ceil` (the slab above them)."""
    rng = random.Random(seed * 3 + 43)
    S = Solid()
    b0, b1 = (x0, x1) if along == 'Y' else (y0, y1)
    n = max(1, int(round((b1 - b0) / w)))
    pw = (b1 - b0) / n
    g = 0.012
    for k in range(n):
        q = b0 + pw * k
        prof = [(q, ceil + t), (q + pw, ceil + t), (q + pw, ceil + g), (q + pw - g, ceil), (q + g, ceil), (q, ceil + g)]
        c = _tint(col, 1.0 - rng.uniform(0.0, vary) * (1 if k % 2 else 0.4))
        dkc = _tint(c, 0.72)
        c = [c, c, c, dkc, dkc, c, dkc, dkc]       # caps, then the six sides in the profile's order: the groove's cheeks are in shadow
        if along == 'Y':
            S.prism(prof, y0, y1, c, 'Y')
        else:
            S.prism(prof, x0, x1, c, 'X')
    return S.emit(name or prefix + "_Ceil_Lining")


def make_photo_line(prefix, a, b, out, *, sag=0.10, n=9, seed=1, cord=0.0045, size=(0.105, 0.125), clips=True):
    """Photographs pegged along a cord that hangs between two hooks on a wall: a, b = (x, y, z) on the wall's face."""
    rng = random.Random(seed * 47 + 3)
    o = _DIR[out]
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    P = lambda q, off, z: (a[0] + d[0] * q + o[0] * off, a[1] + d[1] * q + o[1] * off, z)
    zc = lambda q: a[2] + (b[2] - a[2]) * q / L - sag * (1 - (2 * q / L - 1) ** 2)
    S = Solid()
    S.tube([P(L * i / 24.0, 0.016, zc(L * i / 24.0)) for i in range(25)], cord, (0.80, 0.76, 0.66, 1.0), 6)
    for q, z in ((0.0, a[2]), (L, b[2])):
        S.box(P(q, 0.010, z + 0.004), (0.022, 0.022, 0.030), BRASS, 0.004)
    for k in range(n):
        q = L * (k + 0.75 + rng.uniform(-0.12, 0.12)) / (n + 0.5)
        w, h = size if k % 4 else (size[1] * 1.15, size[0])
        t = rng.uniform(-0.09, 0.09)
        z = zc(q)
        c, s = math.cos(t), math.sin(t)
        F = Solid(lambda p: P(q + p[0] * c - p[2] * s, 0.020 + p[1], z + 0.012 + p[0] * s + p[2] * c))
        cl = rng.uniform(0.004, 0.014)
        F.sheet([[(w * (i / 3.0 - 0.5), cl * (j / 4.0) ** 2, -h * j / 4.0) for j in range(5)] for i in range(4)], 0.0022, (0.95, 0.95, 0.92, 1.0), smooth=False)
        co = rng.choice(((0.46, 0.52, 0.58, 1.0), (0.44, 0.50, 0.40, 1.0), (0.62, 0.48, 0.40, 1.0), (0.56, 0.46, 0.54, 1.0), (0.70, 0.62, 0.46, 1.0)))
        F.sheet([[((w - 0.018) * (i / 3.0 - 0.5), 0.0022 + cl * ((0.010 + (h - 0.034) * j / 4.0) / h) ** 2, -0.010 - (h - 0.034) * j / 4.0) for j in range(5)] for i in range(4)], 0.0016, co, smooth=False)
        F.lathe((w * 0.08, 0.0036 + cl * 0.2, -h * 0.42), [(0.0, 0.0), (0.017, 0.0), (0.017, 0.0014), (0.0, 0.0014)], _tint(co, 1.45), 10, 'Y')
        if clips:
            F.box((0.0, 0.004, -0.010), (0.011, 0.014, 0.046), (0.78, 0.64, 0.44, 1.0), 0.002)
        i0 = len(S.v)
        S.v += F.v; S.f += [[i + i0 for i in f] for f in F.f]; S.c += F.c; S.s += F.s
    return S.emit(prefix + "_Photo_Line")


def make_landing(prefix, x, y, out, *, wall_t=0.20, ceil=2.60, a0=-3.4, a1=2.1, depth=1.15, well=(-2.9, 0.75), well_w=1.05, wall_col=(0.87, 0.84, 0.77, 1.0), floor_col=(0.62, 0.50, 0.36, 1.0), seed=4, drop=2.9):
    """The upstairs landing behind a bedroom door: (x, y) the middle of the door's opening on its wall's centre line, `out` = away
    from the room. A strip of floor `depth` wide along the wall from a0 to a1 (u: to the right of someone walking out), past it the
    stairwell with a railing of balusters, the flight going down along the far wall, pictures climbing with it, doors at both ends."""
    xf = frame_to(x, y, out)
    rng = random.Random(seed)
    vn, ve = wall_t / 2, wall_t / 2 + depth
    vf = ve + well_w
    w0, w1 = well
    S = Solid(xf)
    S.box(((a0 + a1) / 2, (vn + ve) / 2, -0.12), (a1 - a0, depth, 0.20), WHITE)
    S.box(((w1 + a1) / 2, (ve + vf) / 2, -0.12), (a1 - w1, well_w, 0.20), WHITE)
    S.emit(prefix + "_Slab_Base")
    F = Solid(xf)
    def boards(u0, u1, v0, v1):
        n = max(1, int(round((v1 - v0) / 0.13)))
        for k in range(n):
            u = u0
            while u < u1 - 1e-6:
                ln = min(u1 - u, rng.uniform(0.8, 1.6))
                ln = u1 - u if u1 - u - ln < 0.3 else ln
                F.box((u + ln / 2, v0 + (v1 - v0) * (k + 0.5) / n, -0.008), (ln - 0.005, (v1 - v0) / n - 0.006, 0.016), _tint(floor_col, rng.uniform(0.91, 1.08)))
                u += ln
    boards(a0, a1, vn, ve)
    boards(w1, a1, ve, vf)
    F.emit(prefix + "_Plank_Floor")
    W = Solid(xf)
    lo = -drop
    for u0, u1 in ((a0, -0.43), (0.43, a1)):
        W.box(((u0 + u1) / 2, vn - 0.006, ceil / 2), (u1 - u0, 0.02, ceil), wall_col)
    W.box((0, vn - 0.006, (2.08 + ceil) / 2), (0.86, 0.02, ceil - 2.08), wall_col)
    W.box(((a0 + a1) / 2, vf + 0.05, (lo + ceil) / 2), (a1 - a0 + 0.2, 0.10, ceil - lo), wall_col)
    W.box((a0 - 0.05, (vn + vf) / 2, (lo + ceil) / 2), (0.10, vf - vn, ceil - lo), wall_col)
    W.box((a1 + 0.05, (vn + vf) / 2, ceil / 2), (0.10, vf - vn, ceil), wall_col)
    W.box(((w0 + w1) / 2, ve - 0.02, (lo - 0.02) / 2), (w1 - a0, 0.02, -lo - 0.02), wall_col)
    W.box(((a0 + a1) / 2, (vn + vf) / 2, ceil + 0.05), (a1 - a0 + 0.2, vf - vn + 0.2, 0.10), (0.94, 0.94, 0.92, 1.0))
    W.box(((a0 + a1) / 2, (vn + vf) / 2, lo - 0.05), (a1 - a0 + 0.2, vf - vn + 0.2, 0.10), floor_col)
    W.emit(prefix + "_Wall")
    R = Solid(xf)                                  # the flight: down from w1 toward a0 along the far wall
    n = int(round(drop / 0.19))
    run = 0.262
    for k in range(1, n):
        u, z = w1 - run * (k - 0.5), -drop * k / n
        if u - run / 2 < a0:
            break
        R.box((u - 0.012, (ve + vf) / 2, z - 0.016), (run + 0.030, well_w - 0.02, 0.032), floor_col, 0.006)
        R.box((u + run / 2 - 0.010, (ve + vf) / 2, z + drop / n / 2 - 0.014), (0.020, well_w - 0.02, drop / n - 0.03), WHITE)
    R.emit(prefix + "_Stairs")
    B = Solid(xf)                                  # the railing round the well, the handrail on the wall
    def post(u, v):
        B.box((u, v, 0.50), (0.085, 0.085, 1.00), WHITE, 0.008)
        B.box((u, v, 1.012), (0.110, 0.110, 0.030), WHITE, 0.010)
        B.lathe((u, v, 1.025), [(0.0, 0.0), (0.030, 0.0), (0.045, 0.030), (0.034, 0.066), (0.0, 0.078)], WHITE, 14, 'Z', True)
    def rail(p, q):
        B.limb([(p[0], p[1], 0.925), (q[0], q[1], 0.925)], (0.032, 0.026), WALNUT, 10, smooth=False)
        B.box(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0.075), (abs(q[0] - p[0]) + 0.05, abs(q[1] - p[1]) + 0.05, 0.040), WHITE, 0.004)
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        m = max(2, int(L / 0.115))
        for k in range(1, m):
            t = k / float(m)
            B.lathe((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, 0.090), [(0.0, 0.0), (0.017, 0.0), (0.017, 0.10), (0.011, 0.13), (0.019, 0.22), (0.021, 0.30), (0.012, 0.50), (0.010, 0.64), (0.016, 0.67), (0.016, 0.82), (0.0, 0.82)], WHITE, 8)
    pe = ve + 0.02
    post(w1, pe); post((w0 + w1) / 2, pe); post(a0 + 0.06, pe)
    rail((w1, pe), ((w0 + w1) / 2, pe)); rail(((w0 + w1) / 2, pe), (a0 + 0.06, pe))
    n0 = (w1 - 0.1, vf - 0.075, 0.88)
    n1 = (max(a0 + 0.1, w1 - 0.1 - 3.6), vf - 0.075, 0.88 - drop / n / run * min(3.6, w1 - 0.2 - a0))
    B.limb([n0, n1], (0.026, 0.026), WALNUT, 10)
    for t in (0.08, 0.5, 0.92):
        q = tuple(n0[i] + (n1[i] - n0[i]) * t for i in range(3))
        B.tube([(q[0], vf, q[2] - 0.05), (q[0], vf - 0.05, q[2] - 0.05), (q[0], vf - 0.075, q[2] - 0.01)], 0.008, BRASS, 6)
    B.emit(prefix + "_Railing_Baluster")
    P = Solid()                                    # pictures that go down with the stairs, on the far wall
    for k in range(4):
        u = w1 - 0.55 - 0.78 * k
        fx = frame_to(*xf((u, vf, 0))[:2], _opp(out), 1.52 - 0.40 * k)
        Q = Solid(fx)
        _frame(Q, (0.44, 0.36, 0.48, 0.36)[k], (0.36, 0.46, 0.38, 0.46)[k], 0.0, (WALNUT, WHITE, OAK_DK, BRASS)[k], 0.036, 0.030, 0.036, ('landscape', 'flower', 'boat', 'leaves')[k], rng)
        i0 = len(P.v)
        P.v += Q.v; P.f += [[i + i0 for i in f] for f in Q.f]; P.c += Q.c; P.s += Q.s
    P.emit(prefix + "_Picture_Frames")
    T = Solid(xf)
    for q in (((a0, vn + 0.004), (-0.52, vn + 0.004), (0, 1)), ((0.52, vn + 0.004), (a1, vn + 0.004), (0, 1)), ((w1, vf), (a1, vf), (0, -1)), ((a0, vn), (a0, ve), (1, 0)), ((a1, vn), (a1, vf), (-1, 0))):
        _skirt(T, *q)
    T.emit(prefix + "_Baseboard")
    # a door at the end of the landing (her parents' room), a chest with a lamp under a mirror past the stairhead
    e = Solid(lambda p: xf((a0 + p[1], (vn + ve) / 2 - p[0], p[2])))
    _casing(e, 0.78, 2.06, 0.0, 1, WHITE)
    e.emit(prefix + "_End_Door_Casing")
    e = Solid(lambda p: xf((a0 + 0.006 + p[1], (vn + ve) / 2 - p[0], p[2] + 0.01)))
    _panel_leaf(e, 0.77, 2.045, 0.030, WHITE)
    e.emit(prefix + "_End_Door_Leaf")
    C = Solid(xf)
    _ceiling_light(C, 0.55, (vn + ve) / 2, ceil)
    C.emit(prefix + "_Ceiling_Light")
    make_real_dresser(prefix + "_Chest", *xf((1.42, vf, 0))[:2], _opp(out), w=0.84, d=0.38, h=0.82, cols=1, rows=3, open_=None, seed=seed)
    Q = Solid(frame_to(*xf((1.42, vf, 0))[:2], _opp(out), 0.82))
    _lamp(Q, -0.24, 0.17, 0.0, 0.42)
    _thing(Q, 'bowl', 0.16, 0.20, 0.0, rng)
    _thing(Q, 'photo', 0.30, 0.11, 0.0, rng, face=1)
    Q.emit(prefix + "_Chest_Lamp_Things")
    make_framed(prefix + "_Mirror", xf((1.42, vf, 1.62)), _opp(out), 0.60, 0.74, mat=0.0, picture='mirror', col=OAK_DK)
    make_rug(prefix + "_Runner", *xf(((a0 + a1) / 2, (vn + ve) / 2 + 0.06, 0))[:2], 3.6 if abs(_DIR[out][1]) > 0.5 else 0.62, 0.62 if abs(_DIR[out][1]) > 0.5 else 3.6, col=(0.56, 0.36, 0.32, 1.0), corner=None, seed=seed)


def make_box_fan(prefix, x, y, yaw=0.0, *, z0=0.0, w=0.54, d=0.13, col=(0.88, 0.88, 0.86, 1.0), name=None):
    """A box fan standing on the floor (its front along +v of yaw): a square case, a round mouth behind a grille of rings and
    spokes on both faces, five blades, a knob, a handle, two feet."""
    S = Solid(frame_yaw(x, y, yaw, z0))
    h = w
    c = h / 2 + 0.035
    t = 0.040
    for sx in (-1, 1):
        S.box((sx * (w / 2 - t / 2), 0, c), (t, d, h), col, 0.012)
        S.box((0, 0, c + sx * (h / 2 - t / 2)), (w - 2 * t, d, t), col, 0.010)
        S.box((sx * w * 0.32, 0, 0.018), (0.050, d + 0.12, 0.036), _tint(col, 0.8), 0.008)
    r = w / 2 - t - 0.004
    for k in range(4):                             # the case's corners, so the mouth is round
        a = math.pi / 4 + k * math.pi / 2
        q = [(r * math.cos(a - math.pi / 4 + math.pi / 2 * i / 8), r * math.sin(a - math.pi / 4 + math.pi / 2 * i / 8)) for i in range(9)]
        m = w / 2 - t * 0.6
        q += [(m * math.copysign(1, math.cos(a)), m * math.copysign(1, math.sin(a)))]
        S.prism(q, -d * 0.36, d * 0.36, _tint(col, 0.95), 'Y', at=(0, 0, c))
    for fs in (-1, 1):
        for k in range(4):
            S.ring((0, fs * d * 0.42, c), r * (0.24 + 0.25 * k), 0.0065, col, 28, 5, 'Y')
        for k in range(8):
            a = k * math.pi / 4 + 0.2
            S.tube([(0.03 * math.cos(a), fs * d * 0.42, c + 0.03 * math.sin(a)), (r * math.cos(a), fs * d * 0.42, c + r * math.sin(a))], 0.0060, col, 5)
        S.lathe((0, fs * d * 0.42, c), [(0.0, 0.0), (0.042, 0.0), (0.036, fs * 0.012), (0.0, fs * 0.014)], _tint(col, 0.8), 14, 'Y')
    for k in range(5):
        a = 2 * math.pi * k / 5
        g = []
        for i in range(5):
            rr = 0.045 + (r * 0.90 - 0.045) * i / 4.0
            half = 0.30 + 0.16 * math.sin(math.pi * i / 4.0)
            g.append([(rr * math.cos(a + half * (j / 2.0 - 0.5) * 2), 0.030 * (j - 1) * (0.6 + 0.2 * i / 4), c + rr * math.sin(a + half * (j / 2.0 - 0.5) * 2)) for j in range(3)])
        S.sheet(g, 0.006, (0.52, 0.56, 0.60, 1.0), smooth=False)
    S.lathe((0, 0, c), [(0.0, -0.035), (0.045, -0.035), (0.045, 0.035), (0.0, 0.035)], (0.45, 0.48, 0.52, 1.0), 14, 'Y')
    S.lathe((w * 0.34, d / 2, c + h / 2 - t / 2), [(0.0, 0.0), (0.015, 0.0), (0.013, 0.016), (0.0, 0.018)], DARK, 12, 'Y')
    S.tube([(-0.07, 0, c + h / 2 - 0.004), (-0.06, 0, c + h / 2 + 0.028), (0.06, 0, c + h / 2 + 0.028), (0.07, 0, c + h / 2 - 0.004)], 0.009, _tint(col, 0.8), 6)
    return S.emit(name or prefix + "_Box_Fan")


def make_panelled_ceiling(prefix, x0, y0, x1, y1, ceil, *, center=None, dx=0.66, dy=0.90, col=(0.94, 0.94, 0.92, 1.0), w=0.085, deep=0.032, skip_r=0.0, name=None):
    """A flat white ceiling divided by moulded ribs: about dx by dy a panel, a panel's middle at `center` (where the fan hangs)."""
    S = Solid()
    cx, cy = center or ((x0 + x1) / 2, (y0 + y1) / 2)
    S.box(((x0 + x1) / 2, (y0 + y1) / 2, ceil + 0.006), (x1 - x0, y1 - y0, 0.012), col)
    def rib(a, b, across):
        h = w / 2
        prof = [(-h, 0.0), (-h, -0.006), (-h * 0.72, -0.010), (-h * 0.34, -deep), (h * 0.34, -deep), (h * 0.72, -0.010), (h, -0.006), (h, 0.0)]
        side = [_tint(col, 0.90)] * 2 + [col, _tint(col, 0.86), _tint(col, 0.86), col, _tint(col, 0.86), _tint(col, 0.86), col, col]
        S.prism([(across + p, ceil + q) for p, q in prof], a, b, side, 'Y')
    xs, k = [], 0
    while cx + dx * (k + 0.5) < x1 - 0.12:
        xs.append(cx + dx * (k + 0.5)); k += 1
    k = 0
    while cx - dx * (k + 0.5) > x0 + 0.12:
        xs.append(cx - dx * (k + 0.5)); k += 1
    for x in xs:
        rib(y0, y1, x)
    ys, k = [], 0
    while cy + dy * (k + 0.5) < y1 - 0.12:
        ys.append(cy + dy * (k + 0.5)); k += 1
    k = 0
    while cy - dy * (k + 0.5) > y0 + 0.12:
        ys.append(cy - dy * (k + 0.5)); k += 1
    T = Solid(lambda p: (p[1], p[0], p[2]))        # the cross ribs, a hair shallower so that no two faces share a plane
    S, keep = T, S
    deep_, deep = deep, deep * 0.90
    for y in ys:
        rib(x0, x1, y)
    n = len(keep.v)
    keep.v += T.v; keep.f += [[i + n for i in f] for f in T.f]; keep.c += T.c; keep.s += T.s
    return keep.emit(name or prefix + "_Ceil_Panels")
