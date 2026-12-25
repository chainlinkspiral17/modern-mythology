"""deep_backrooms: many-part props for small working rooms (a darkroom, a
diner's back office), each a few closed shells with real thickness.
Draft 1, 2026-12-25.

Why a second way to build: a room that survives being photographed, painted
and walked through needs hundreds of parts (tiles with bevels, drawer pulls,
papers that curl). One Blender object per part is slow to build and slow to
draw. A `Mass` collects coloured closed shells and becomes ONE mesh:

    m = Mass("WetBench")
    m.bx(x0, x1, y0, y1, z0, z1, col)            # a box by its extents, edges eased
    with m.at(x, y, z, yaw=.3): m.cyl(...)       # a local frame, nested as needed
    m.done()

Every shell is wound outward when it is added (by its signed volume), so
nothing is seen from its back. Blender axes: X east, Y north, Z up. Under the
geometry audits' recorder (no Blender) `done()` hands every shell to
`make_mesh` one by one, so that the gates see the parts.
"""
import math
import random
from contextlib import contextmanager
from . import geometry as G

try:
    import bpy   # type: ignore
except ImportError:
    bpy = None
REAL = isinstance(getattr(G, "__file__", None), str)             # False under the audits' stand-ins
PI = math.pi


def shade(c, k):
    return (min(1.0, c[0] * k), min(1.0, c[1] * k), min(1.0, c[2] * k), c[3] if len(c) > 3 else 1.0)


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3)) + (1.0,)


def _sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def _add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def _mul(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def _cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def _dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _unit(a):
    n = math.sqrt(_dot(a, a)) or 1.0
    return (a[0] / n, a[1] / n, a[2] / n)


def volume(verts, faces):
    vol = 0.0
    for f in faces:
        a = verts[f[0]]
        for i in range(1, len(f) - 1):
            vol += _dot(a, _cross(verts[f[i]], verts[f[i + 1]]))
    return vol


def rring(w, d, r, n=3):
    """A rounded rectangle, counter-clockwise, 4 * (n + 1) points."""
    r = min(r, w / 2 - 1e-4, d / 2 - 1e-4)
    out = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90.0 * i / n)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


class Mass:
    def __init__(self, name):
        self.name = name
        self.V, self.F, self.C, self.parts = [], [], [], []
        self.R, self.t = ((1, 0, 0), (0, 1, 0), (0, 0, 1)), (0.0, 0.0, 0.0)

    # ── frames ──
    @contextmanager
    def at(self, x=0.0, y=0.0, z=0.0, yaw=0.0, pitch=0.0, roll=0.0):
        """a local frame: roll about X, then pitch about Y, then yaw about Z"""
        was = self.R, self.t
        cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
        L = ((cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr),
             (sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr),
             (-sp, cp * sr, cp * cr))
        self.t = self.p((x, y, z))
        R = self.R
        self.R = tuple(tuple(sum(R[i][k] * L[k][j] for k in range(3)) for j in range(3)) for i in range(3))
        try:
            yield self
        finally:
            self.R, self.t = was

    def p(self, v):
        R, t = self.R, self.t
        return (R[0][0] * v[0] + R[0][1] * v[1] + R[0][2] * v[2] + t[0],
                R[1][0] * v[0] + R[1][1] * v[1] + R[1][2] * v[2] + t[1],
                R[2][0] * v[0] + R[2][1] * v[1] + R[2][2] * v[2] + t[2])

    # ── the two ways in ──
    def solid(self, verts, faces, col, cols=None):
        """a closed shell whose faces agree with each other"""
        W = [self.p(v) for v in verts]
        c = W[0]
        if volume([_sub(v, c) for v in W], faces) < 0:
            faces = [tuple(reversed(f)) for f in faces]
        self._put(W, faces, col, cols)

    def convex(self, verts, faces, col):
        """a convex shell, wound face by face from its middle"""
        W = [self.p(v) for v in verts]
        n = float(len(W))
        c = (sum(v[0] for v in W) / n, sum(v[1] for v in W) / n, sum(v[2] for v in W) / n)
        out = []
        for f in faces:
            a, b, d = W[f[0]], W[f[1]], W[f[2]]
            m = _mul((sum(W[i][0] for i in f), sum(W[i][1] for i in f), sum(W[i][2] for i in f)), 1.0 / len(f))
            out.append(tuple(f) if _dot(_cross(_sub(b, a), _sub(d, a)), _sub(m, c)) > 0 else tuple(reversed(f)))
        self._put(W, out, col, None)

    def open(self, verts, faces, col, toward, cols=None):
        """a marking: an open sheet that faces `toward` (a local direction), laid on something solid"""
        W = [self.p(v) for v in verts]
        d = _sub(self.p(toward), self.t)
        out = [tuple(f) if _dot(_cross(_sub(W[f[1]], W[f[0]]), _sub(W[f[2]], W[f[0]])), d) > 0 else tuple(reversed(f)) for f in faces]
        self._put(W, out, col, cols)

    def _put(self, W, faces, col, cols):
        b = len(self.V)
        self.parts.append((b, len(self.F), col))
        self.V += W
        self.F += [tuple(i + b for i in f) for f in faces]
        self.C += list(cols) if cols else [col] * len(faces)

    # ── shapes ──
    def bx(self, x0, x1, y0, y1, z0, z1, col, ch=None):
        """a box by its extents; `ch` cuts the edges (None: a little, 0: sharp)"""
        x0, x1, y0, y1, z0, z1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)
        lo = min(x1 - x0, y1 - y0, z1 - z0)
        c = min(0.012, 0.22 * lo) if ch is None else min(ch, 0.45 * lo)
        if c < 0.0012:
            V = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
            return self.convex(V, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], col)
        rings = []
        for z, k in ((z0, c), (z0 + c, 0.0), (z1 - c, 0.0), (z1, c)):
            q = c - k                      # the ring keeps its cut corners; the end rings draw in by c
            a = c
            rings.append([(x0 + k + a * .5, y0 + k, z), (x1 - k - a * .5, y0 + k, z), (x1 - k, y0 + k + a * .5, z), (x1 - k, y1 - k - a * .5, z),
                          (x1 - k - a * .5, y1 - k, z), (x0 + k + a * .5, y1 - k, z), (x0 + k, y1 - k - a * .5, z), (x0 + k, y0 + k + a * .5, z)])
        self.loft(rings, col)

    def box(self, c, s, col, ch=None):
        self.bx(c[0] - s[0] / 2, c[0] + s[0] / 2, c[1] - s[1] / 2, c[1] + s[1] / 2, c[2] - s[2] / 2, c[2] + s[2] / 2, col, ch)

    def loft(self, rings, col, close=False, caps=(True, True), cols=None):
        """rings of equal count, joined; ends capped (or the last joined to the first)"""
        n = len(rings[0])
        V = [v for r in rings for v in r]
        F, C = [], []
        pairs = list(range(len(rings) - 1)) + ([len(rings) - 1] if close else [])
        for i in pairs:
            a, b = i * n, ((i + 1) % len(rings)) * n
            for s in range(n):
                q = (s + 1) % n
                F.append((a + s, a + q, b + q, b + s))
                C.append(cols[i] if cols else col)
        if not close:
            if caps[0]: F.append(tuple(reversed(range(n)))); C.append(cols[0] if cols else col)
            if caps[1]: F.append(tuple(range((len(rings) - 1) * n, len(rings) * n))); C.append(cols[-1] if cols else col)
        self.solid(V, F, col, C)

    def rbox(self, c, s, r, col, n=3, ch=0.006, axis='Z'):
        """a box with its four uprights rounded (radius r) and its ends eased; `axis` is the way the uprights run"""
        w, d, h = {'Z': (s[0], s[1], s[2]), 'Y': (s[0], s[2], s[1]), 'X': (s[1], s[2], s[0])}[axis]
        ch = min(ch, h * .4, w * .2, d * .2)
        R = []
        for z, k in ((-h / 2, ch), (-h / 2 + ch, 0), (h / 2 - ch, 0), (h / 2, ch)):
            R.append([self._ax(c, u, v, z, axis) for u, v in rring(w - 2 * k, d - 2 * k, max(r - k, .001), n)])
        self.loft(R, col)

    @staticmethod
    def _ax(c, u, v, w, axis):
        if axis == 'Z': return (c[0] + u, c[1] + v, c[2] + w)
        if axis == 'Y': return (c[0] + u, c[1] + w, c[2] + v)
        return (c[0] + w, c[1] + u, c[2] + v)

    def cyl(self, a, b, r, col, seg=12, r1=None, ch=0.0):
        """a round bar from a to b (r at a, r1 at b)"""
        r1 = r if r1 is None else r1
        d = _unit(_sub(b, a))
        u = _unit(_cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)))
        v = _cross(d, u)
        ends = [(a, r), (b, r1)]
        if ch:
            ends = [(a, r - ch), (_add(a, _mul(d, ch)), r), (_sub(b, _mul(d, ch)), r1), (b, r1 - ch)]
        R = [[_add(p, _add(_mul(u, q * math.cos(2 * PI * s / seg)), _mul(v, q * math.sin(2 * PI * s / seg)))) for s in range(seg)] for p, q in ends]
        self.loft(R, col)

    def lathe(self, c, prof, col, seg=16, axis='Z', cols=None, a0=0.0):
        """a turned shape: prof [(radius, height), ...] from one end to the other; radii of 0 are lifted to 0.4 mm"""
        R = [[self._ax(c, max(r, 4e-4) * math.cos(a0 + 2 * PI * s / seg), max(r, 4e-4) * math.sin(a0 + 2 * PI * s / seg), h, axis) for s in range(seg)] for r, h in prof]
        self.loft(R, col, cols=cols)

    def ring(self, c, R, r, col, seg=20, sec=6, axis='Z', a0=0.0, a1=2 * PI):
        """a torus, or a bent rod when a1 - a0 is less than a full turn"""
        full = abs(a1 - a0 - 2 * PI) < 1e-6
        n = seg if full else seg + 1
        rings = []
        for i in range(n):
            a = a0 + (a1 - a0) * i / seg
            rings.append([self._ax(c, (R + r * math.cos(2 * PI * k / sec)) * math.cos(a), (R + r * math.cos(2 * PI * k / sec)) * math.sin(a), r * math.sin(2 * PI * k / sec), axis) for k in range(sec)])
        self.loft(rings, col, close=full)

    def tube(self, path, r, col, seg=8):
        """a hose, a wire, a bent pipe: a ring carried along the path without twisting"""
        n = len(path)
        T = [_unit(_sub(path[min(i + 1, n - 1)], path[max(i - 1, 0)])) for i in range(n)]
        u = _unit(_cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (1, 0, 0)))
        R = []
        for p, t in zip(path, T):
            u = _unit(_sub(u, _mul(t, _dot(u, t))))
            v = _cross(t, u)
            R.append([_add(p, _add(_mul(u, r * math.cos(2 * PI * s / seg)), _mul(v, r * math.sin(2 * PI * s / seg)))) for s in range(seg)])
        self.loft(R, col)

    def prism(self, poly, h0, h1, col, axis='Z', c=(0, 0, 0), ch=0.0):
        """a flat outline given thickness along `axis`; `ch` eases both faces of a convex outline"""
        if ch:
            n = float(len(poly)); mx, my = sum(p[0] for p in poly) / n, sum(p[1] for p in poly) / n
            far = max(math.hypot(p[0] - mx, p[1] - my) for p in poly); k = 1 - ch / far
            small = [(mx + (p[0] - mx) * k, my + (p[1] - my) * k) for p in poly]
            R = [[self._ax(c, u, v, h, axis) for u, v in q] for h, q in ((h0, small), (h0 + ch, poly), (h1 - ch, poly), (h1, small))]
        else:
            R = [[self._ax(c, u, v, h, axis) for u, v in poly] for h in (h0, h1)]
        self.loft(R, col)

    def soft(self, c, s, col, round=.35, puff=0.0, rings=8, seg=16):
        """a cushion: a box whose edges are round, its top and bottom swelling by `puff`"""
        e = max(.06, min(1.0, round)); hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
        f = lambda w: math.copysign(abs(math.cos(w)) ** e, math.cos(w))
        g = lambda w: math.copysign(abs(math.sin(w)) ** e, math.sin(w))
        R = []
        for i in range(rings + 1):
            v = -PI / 2 + PI * min(max(i, .12), rings - .12) / rings
            ring = []
            for j in range(seg):
                u = -PI + 2 * PI * j / seg
                x, y, z = hx * f(v) * f(u), hy * f(v) * g(u), hz * g(v)
                z *= 1 + puff * max(0, 1 - (x / hx) ** 2) * max(0, 1 - (y / hy) ** 2)
                ring.append((c[0] + x, c[1] + y, c[2] + z))
            R.append(ring)
        self.loft(R, col)

    def blob(self, c, r, col, noise=.2, seed=0, rings=6, seg=10, squash=1.0):
        rnd = random.Random(seed); R = []
        for i in range(rings + 1):
            v = PI * min(max(i, .15), rings - .15) / rings
            R.append([(c[0] + r * k * math.sin(v) * math.cos(a), c[1] + r * k * math.sin(v) * math.sin(a), c[2] - r * math.cos(v) * squash * (1 + (k - 1) * .5))
                      for a, k in ((2 * PI * j / seg, 1 + noise * (rnd.random() * 2 - 1)) for j in range(seg))])
        self.loft(R, col)

    def sheet(self, P, th, col, face=None, back=None):
        """cloth, paper, foil: a grid of points P[row][column] given thickness; `face(i, j)` colours the
        cells on the side the grid's normal points to (row x column)"""
        m, n = len(P), len(P[0]); N = []
        for i in range(m):
            for j in range(n):
                a = _sub(P[min(i + 1, m - 1)][j], P[max(i - 1, 0)][j]); b = _sub(P[i][min(j + 1, n - 1)], P[i][max(j - 1, 0)]); N.append(_unit(_cross(a, b)))
        V = [_add(P[i][j], _mul(N[i * n + j], th / 2)) for i in range(m) for j in range(n)] + [_sub(P[i][j], _mul(N[i * n + j], th / 2)) for i in range(m) for j in range(n)]
        k = m * n; F, C = [], []
        for i in range(m - 1):
            for j in range(n - 1):
                a, b, c, d = i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1
                F.append((a, b, c, d)); C.append(face(i, j) if face else col)
                F.append((k + d, k + c, k + b, k + a)); C.append(back or col)
        rim = [(0, j) for j in range(n)] + [(i, n - 1) for i in range(1, m)] + [(m - 1, j) for j in range(n - 2, -1, -1)] + [(i, 0) for i in range(m - 2, 0, -1)]
        for (a, b), (c, d) in zip(rim, rim[1:] + rim[:1]):
            p, q = a * n + b, c * n + d; F.append((p, q, k + q, k + p)); C.append(col)
        W = [self.p(v) for v in V]                          # wound by its own grid: a folded sheet's volume says nothing
        self._put(W, F, col, C)

    # ── the end ──
    def done(self):
        if not self.F:
            return None
        if not REAL:
            ends = self.parts[1:] + [(len(self.V), len(self.F), None)]
            for i, ((v0, f0, col), (v1, f1, _)) in enumerate(zip(self.parts, ends)):
                G.make_mesh("%s_%d" % (self.name, i), self.V[v0:v1], [tuple(k - v0 for k in f) for f in self.F[f0:f1]], col)
            return None
        me = bpy.data.meshes.new(self.name + "_mesh"); me.from_pydata(self.V, [], self.F); me.update()
        if hasattr(me, "vertex_colors"):
            layer = me.vertex_colors.new(name="Col")
        else:
            layer = me.color_attributes.new("Col", 'BYTE_COLOR', 'CORNER')
        flat = []
        for f, c in zip(self.F, self.C):
            flat += list(c if len(c) > 3 else tuple(c) + (1.0,)) * len(f)
        layer.data.foreach_set("color", flat)
        try: me.color_attributes.active_color_name = "Col"
        except Exception: pass
        ob = bpy.data.objects.new(self.name, me); bpy.context.collection.objects.link(ob)
        return ob


# ════════════════════════════════════════════════════════════════
# SURFACES
# ════════════════════════════════════════════════════════════════

def tiles(m, frame, w, h, col, *, pitch=.152, grout=.009, up=.009, bevel=.011, bed=None, holes=(), skip=(), crack=(), odd=.06, seed=0, off=(0.0, 0.0)):
    """Glazed tiles standing proud of their bed. `frame` = (x, y, z, yaw) puts local (u, 0, v) on the wall: u along it,
    v up it, local -y toward the room. For a floor use `floor_tiles`. holes: (u0, u1, v0, v1) left out; skip: tiles
    fallen off, as (column, row); crack: tiles cracked across."""
    rnd = random.Random(seed); bed = bed or (.70, .68, .58, 1)
    with m.at(*frame[:3], yaw=frame[3]):
        _tiles(m, w, h, col, pitch, grout, up, bevel, holes, skip, crack, odd, rnd, off, bed)


def _tiles(m, w, h, col, pitch, grout, up, bevel, holes, skip, crack, odd, rnd, off, bed):
    def cut(u0, u1, v0, v1):
        for a, b, c, d in holes:
            if u0 < b - .002 and u1 > a + .002 and v0 < d - .002 and v1 > c + .002:
                if a <= u0 and b >= u1 and c <= v0 and d >= v1: return None
                # trim the side that keeps most of the tile
                keep = [(a - u0, (u0, a, v0, v1)), (u1 - b, (b, u1, v0, v1)), (c - v0, (u0, u1, v0, c)), (v1 - d, (u0, u1, d, v1))]
                g, r = max(keep);
                if g < .03: return None
                u0, u1, v0, v1 = r
        return u0, u1, v0, v1
    def one(u0, u1, v0, v1, c, dy=0.0):
        g = grout / 2; b = min(bevel, (u1 - u0) * .3, (v1 - v0) * .3); a0, a1, b0, b1 = u0 + g, u1 - g, v0 + g, v1 - g
        if a1 - a0 < .012 or b1 - b0 < .012: return
        V = [(a0, 0, b0), (a1, 0, b0), (a1, 0, b1), (a0, 0, b1), (a0 + b, -up - dy, b0 + b), (a1 - b, -up - dy, b0 + b), (a1 - b, -up - dy, b1 - b), (a0 + b, -up - dy, b1 - b)]
        m.open(V, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], c, (0, -1, 0))
    i0, j0 = int(math.floor(-off[0] / pitch)), int(math.floor(-off[1] / pitch))
    for j in range(j0, int(math.ceil((h - off[1]) / pitch))):
        for i in range(i0, int(math.ceil((w - off[0]) / pitch))):
            u0, u1, v0, v1 = max(0, off[0] + i * pitch), min(w, off[0] + (i + 1) * pitch), max(0, off[1] + j * pitch), min(h, off[1] + (j + 1) * pitch)
            if u1 - u0 < .02 or v1 - v0 < .02: continue
            r = cut(u0, u1, v0, v1)
            if not r: continue
            u0, u1, v0, v1 = r; c = shade(col, 1 + odd * (rnd.random() * 2 - 1))
            if (i, j) in skip:                            # the bare bed with its trowel ridges
                for k in range(4): m.bx(u0 + .01, u1 - .01, -.004, .001, v0 + .022 + k * .032, v0 + .036 + k * .032, shade(bed, .8), 0)
                continue
            if (i, j) in crack:                           # two pieces, one a hair proud
                g = grout / 2; a0, a1, b0, b1 = u0 + g, u1 - g, v0 + g, v1 - g; p, q = a0 + (a1 - a0) * .28, a0 + (a1 - a0) * .72
                for poly, dy in (([(a0, b0), (p, b0), (p + .025, (b0 + b1) / 2 - .01), (q, b1), (a0, b1)], 0), ([(p + .008, b0), (a1, b0), (a1, b1), (q + .008, b1), (p + .033, (b0 + b1) / 2 - .01)], .004)):
                    m.prism([(x, z) for x, z in poly], -up - dy, 0, c, axis='Y')
                continue
            one(u0, u1, v0, v1, c)


def boards(m, frame, w, z0, z1, col, *, widths=(.10, .15, .20), up=.005, gap=.009, holes=(), seed=0, odd=.05):
    """grooved wall panelling: upright boards of mixed widths, a V between them. `frame` as for `tiles`; holes (u0, u1, v0, v1)"""
    rnd = random.Random(seed); u = 0.0
    with m.at(*frame[:3], yaw=frame[3]):
        while u < w - .02:
            b = min(w, u + rnd.choice(widths)); b = w if w - b < .05 else b; c = shade(col, 1 + odd * (rnd.random() * 2 - 1)); g = gap / 2
            runs = [(z0, z1)]
            for a, d, e, f in holes:
                if u < d - .004 and b > a + .004: runs = [q for (p0, p1) in runs for q in ((p0, min(p1, e)), (max(p0, f), p1)) if q[1] - q[0] > .02]
            for a, d in runs:
                V = [(u + g, 0, a), (b - g, 0, a), (b - g, 0, d), (u + g, 0, d), (u + g + .004, -up, a), (b - g - .004, -up, a), (b - g - .004, -up, d), (u + g + .004, -up, d)]
                m.open(V, [(4, 5, 6, 7), (1, 2, 6, 5), (3, 0, 4, 7), (0, 1, 5, 4), (2, 3, 7, 6)], c, (0, -1, 0))
            u = b


def camera_on_strap(m, x, z, *, y=0.0, col=(.10, .10, .11, 1), trim=(.72, .73, .75, 1)):
    """an old film camera hung by its strap on a hook at (x, z), wall facing the frame's -y"""
    zc = z - .34
    m.cyl((x, y, z), (x, y - .055, z + .012), .007, trim, 8)
    for s in (-1, 1): m.tube([(x + s * .004, y - .036, z + .010), (x + s * .040, y - .030, z - .06), (x + s * .074, y - .030, z - .20), (x + s * .076, y - .036, zc + .050)], .0085, (.22, .15, .10, 1), 6)
    m.rbox((x, y - .044, zc - .004), (.142, .050, .066), .016, col, axis='Z', ch=.004); m.rbox((x, y - .044, zc + .040), (.140, .046, .024), .014, trim, ch=.004); m.rbox((x, y - .044, zc - .040), (.140, .046, .010), .014, trim, ch=.003)
    m.prism([(-.028, .050), (.028, .050), (.018, .080), (-.018, .080)], -.066, -.022, trim, 'Y', c=(x, y, zc))
    for dx, r in ((-.050, .013), (.046, .011)): m.lathe((x + dx, y - .044, zc), [(r, .050), (r, .060), (r * .8, .064)], trim, 12)
    m.lathe((x - .004, y - .068, zc + .004), [(.031, 0), (.031, -.014), (.028, -.016), (.028, -.030), (.031, -.032), (.031, -.050), (.026, -.052), (.024, -.044), (0, -.040)], col, 20, axis='Y'); m.ring((x - .004, y - .100, zc + .004), .0305, .0025, trim, 20, 5, 'Y')


def trimmer(m, x, z, *, y=0.0, s=.32, col=(.40, .28, .17, 1)):
    """a guillotine paper trimmer hung on a wall facing the frame's -y: its board, the steel edge, the arm shut along it, the handle"""
    m.bx(x - s / 2, x + s / 2, y - .026, y - .004, z - s / 2, z + s / 2, (.56, .60, .52, 1), .006)
    for k in range(1, 8): m.bx(x - s / 2 + .01, x + s / 2 - .03, y - .0275, y - .025, z - s / 2 + k * s / 8 - .001, z - s / 2 + k * s / 8 + .001, (.36, .40, .34, 1), 0)
    for k in range(1, 7): m.bx(x - s / 2 + k * s / 8 - .001, x - s / 2 + k * s / 8 + .001, y - .0275, y - .025, z - s / 2 + .01, z + s / 2 - .01, (.36, .40, .34, 1), 0)
    m.bx(x - s / 2, x + s / 2, y - .040, y - .024, z + s / 2 - .030, z + s / 2 - .004, col, .004); m.bx(x + s / 2 - .012, x + s / 2 + .006, y - .034, y - .004, z - s / 2, z + s / 2, STEEL, .002)
    with m.at(x + s / 2 + .012, y - .024, z + s / 2 - .02, pitch=-.05): m.bx(-.006, .014, -.012, .008, -s * 1.02, .02, DARK, .004); m.cyl((.004, -.002, -s * 1.02), (.004, -.002, -s * 1.02 - .11), .013, col, 12, ch=.004)
    m.lathe((x + s / 2 + .014, y - .036, z + s / 2 - .02), [(.014, 0), (.015, -.004), (.010, -.010)], STEEL, 12, axis='Y')


def floor_tiles(m, x0, x1, y0, y1, z, col, **k):
    """the same tiles lying down: their faces at height z"""
    up = k.get('up', .006); k.setdefault('up', up)
    rnd = random.Random(k.pop('seed', 0))
    with m.at(x0, y0, z - up, roll=-PI / 2):              # local -y -> up, local z -> north
        a = dict(pitch=.2, grout=.010, up=up, bevel=.008, holes=(), skip=(), crack=(), odd=.06, off=(0, 0), bed=(.6, .58, .5, 1)); a.update(k)
        _tiles(m, x1 - x0, y1 - y0, col, a['pitch'], a['grout'], a['up'], a['bevel'], a['holes'], a['skip'], a['crack'], a['odd'], rnd, a['off'], a['bed'])


# ════════════════════════════════════════════════════════════════
# SMALL THINGS (each stands on z of its frame, its middle at x, y)
# ════════════════════════════════════════════════════════════════
BROWN = (.34, .17, .07, 1); PAPER = (.90, .88, .82, 1); STEEL = (.66, .67, .69, 1); DARK = (.12, .12, .13, 1); CARD = (.70, .55, .36, 1)
BLACK = (.07, .07, .08, 1); WHITE = (.90, .90, .88, 1); WOOD = (.42, .29, .18, 1); TIN = (.52, .53, .55, 1)


def bottle(m, x, y, z, r=.045, h=.22, col=BROWN, cap=BLACK, label=PAPER, turn=0.0, seg=14):
    """a chemist's round bottle: shoulder, neck, ribbed cap, a paper label wrapped round the front"""
    k = h
    m.lathe((x, y, z), [(r * .9, 0), (r, .006), (r, k * .62), (r * .93, k * .69), (r * .62, k * .78), (r * .40, k * .82), (r * .38, k * .88)], col, seg)
    m.lathe((x, y, z), [(r * .50, k * .87), (r * .54, k * .88), (r * .54, k * .985), (r * .48, k)], cap, seg)
    if label: wrap(m, x, y, z + k * .14, r + .0022, k * .36, label, turn, 2.3)


def wrap(m, x, y, z, r, h, col, turn=0.0, span=2.3, n=8, band=None):
    """a label round a bottle: a bent plate 2 mm thick"""
    P = [[(x + r * math.cos(turn - span / 2 + span * j / n), y + r * math.sin(turn - span / 2 + span * j / n), z + h * i / 3) for j in range(n + 1)] for i in range(4)]
    P = [list(reversed(row)) for row in P]
    m.sheet(P, .003, col, face=(lambda i, j: band if band and i == 1 else col))


def jug(m, x, y, z, s=1.0, col=(.86, .85, .80, 1), cap=(.60, .14, .10, 1), yaw=0.0, label=PAPER, fill=None):
    """a gallon jug with its handle standing off the shoulder"""
    with m.at(x, y, z, yaw=yaw):
        w = .15 * s; h = .29 * s
        R = [[(u, v, q) for u, v in rring(w * k, w * k, .04 * s * k, 3)] for q, k in ((0, .90), (.010 * s, 1), (h * .56, 1), (h * .66, .95), (h * .76, .74), (h * .84, .42), (h * .88, .34), (h * .91, .34))]
        m.loft(R, col)
        m.lathe((0, 0, h * .90), [(.024 * s, 0), (.026 * s, .003), (.026 * s, .024 * s), (.022 * s, .028 * s)], cap, 12)
        m.tube([(.018 * s, 0, h * .86), (.052 * s, 0, h * .87), (.078 * s, 0, h * .80), (.082 * s, 0, h * .68), (.074 * s, 0, h * .54)], .0095 * s, col, 7)
        if label: m.bx(-.050 * s, .050 * s, -w / 2 - .003, -w / 2 + .004, h * .16, h * .48, label, 0)


def accordion(m, x, y, z, r=.055, h=.22, col=(.16, .15, .14, 1)):
    """the collapsible darkroom bottle, pressed down to keep the air out"""
    prof = [(r * .9, 0)]; n = 6
    for i in range(n): prof += [(r, h * .68 * (i + .35) / n), (r * .84, h * .68 * (i + .95) / n)]
    prof += [(r * .8, h * .72), (r * .40, h * .82), (r * .38, h * .86), (r * .48, h * .87), (r * .48, h * .99), (r * .44, h)]
    m.lathe((x, y, z), prof, col, 14)


def graduate(m, x, y, z, r=.038, h=.20, col=(.80, .84, .84, 1), liquid=(.40, .30, .20, 1), marks=(.20, .22, .24, 1), turn=0.0):
    """a measuring graduate: flared foot, straight open barrel with a lip, its scale up the side"""
    m.lathe((x, y, z), [(r * 1.45, 0), (r * 1.45, .008), (r * 1.02, .016), (r, .024), (r, h * .97), (r * 1.10, h), (r * .96, h), (r * .88, h * .97), (r * .88, h * .55), (0, h * .55)], col, 16)
    m.lathe((x, y, z), [(0, h * .551), (r * .87, h * .552), (r * .87, h * .56), (0, h * .561)], liquid, 16)
    with m.at(x, y, z, yaw=turn):
        for i in range(7): m.bx(r * .97, r + .003, -.012 if i % 2 else -.018, .012 if i % 2 else .018, h * (.18 + .1 * i), h * (.18 + .1 * i) + .004, marks, 0)


def funnel(m, x, y, z, r=.07, col=(.72, .30, .16, 1), up=False):
    """a funnel; up: resting on its wide mouth, spout to the ceiling"""
    h = r * 2.0; P = [(r * .13, 0), (r * .18, h * .42), (r * .98, h * .94), (r, h), (r * .92, h), (r * .12, h * .46), (r * .07, 0)]
    if up: P = [(q, h - k) for q, k in reversed(P)]
    m.loft([[(x + q * math.cos(2 * PI * s / 16), y + q * math.sin(2 * PI * s / 16), z + k) for s in range(16)] for q, k in P], col, close=True)


def cup(m, x, y, z, r=.04, h=.095, col=(.82, .80, .74, 1), yaw=0.0, fill=(.14, .08, .05, 1)):
    """a thick diner mug with its handle"""
    m.lathe((x, y, z), [(r * .86, 0), (r, .008), (r, h * .5), (r * .97, h - .004), (r * .94, h), (r * .84, h), (r * .82, h - .012), (r * .82, h - .016), (0, h - .017)], col, 16, cols=[col] * 7 + [fill, fill])
    with m.at(x, y, z, yaw=yaw):
        m.tube([(r * .92, 0, h * .82), (r * 1.45, 0, h * .84), (r * 1.78, 0, h * .62), (r * 1.70, 0, h * .36), (r * .95, 0, h * .20)], .007, col, 7)


def carton(m, x, y, z, w, d, h, col=CARD, yaw=0.0, tape=(.80, .68, .46, 1), label=None, lid=True, open_=False, stuff=None, hand=True):
    """a shipping carton. Shut: two flaps meeting under a strip of tape; open: four flaps out, what is in it showing"""
    with m.at(x, y, z, yaw=yaw):
        t = .006
        if not open_:
            m.bx(-w / 2, w / 2, -d / 2, d / 2, 0, h - .006, col, .006)
            for s in (-1, 1): m.bx(-w / 2 + .002, w / 2 - .002, s * .0035, s * (d / 2 - .002), h - .010, h, shade(col, 1.06), .002)
            m.bx(-w / 2 - .003, w / 2 + .003, -.030, .030, h - .004, h + .004, tape, 0)
            for s in (-1, 1): m.bx(s * (w / 2 - .002), s * (w / 2 + .004), -.030, .030, h * .72, h + .003, tape, 0)
        else:
            for s in (-1, 1):
                m.bx(s * (w / 2 - t), s * w / 2, -d / 2, d / 2, 0, h, col, 0); m.bx(-w / 2 + t, w / 2 - t, s * (d / 2 - t), s * d / 2, 0, h, col, 0)
                with m.at(s * w / 2, 0, h, pitch=s * .62): m.bx(0 if s > 0 else -d * .42, d * .42 if s > 0 else 0, -d / 2 + .004, d / 2 - .004, -.004, .004, shade(col, 1.10), 0)
                with m.at(0, s * d / 2, h, roll=-s * .85): m.bx(-w / 2 + .004, w / 2 - .004, 0 if s > 0 else -d * .42, d * .42 if s > 0 else 0, -.004, .004, shade(col, 1.10), 0)
            m.bx(-w / 2 + t, w / 2 - t, -d / 2 + t, d / 2 - t, 0, .012, col, 0)
            if stuff: stuff(m, w - 2 * t, d - 2 * t, h)
        if label: m.bx(-w * .26, w * .26, -d / 2 - .003, -d / 2 + .002, h * .36, h * .70, label, 0)
        if hand:
            for s in (-1, 1): m.bx(s * (w / 2 - .003), s * (w / 2 + .0025), -.040, .040, h * .60, h * .60 + .024, shade(col, .45), 0)


def paperbox(m, x, y, z, w=.21, d=.26, h=.035, col=(.80, .62, .16, 1), yaw=0.0, band=(.16, .16, .18, 1)):
    """a box of photographic paper: a shallow lid over its tray, a band across it"""
    with m.at(x, y, z, yaw=yaw):
        m.bx(-w / 2 + .003, w / 2 - .003, -d / 2 + .003, d / 2 - .003, 0, h * .5, shade(col, .75), .002); m.bx(-w / 2, w / 2, -d / 2, d / 2, h * .30, h, col, .004)
        m.bx(-w / 2 - .001, w / 2 + .001, -d * .36, -d * .10, h * .34, h + .0015, band, 0)


def book(m, x, y, z, w, d, h, col, yaw=0.0, page=PAPER):
    """a book or a ledger lying down: covers past the pages, a round spine"""
    with m.at(x, y, z, yaw=yaw):
        m.bx(-w / 2, w / 2, -d / 2, d / 2, 0, .004, col, 0); m.bx(-w / 2, w / 2, -d / 2, d / 2, h - .004, h, col, 0)
        m.bx(-w / 2 + .004, w / 2 - .005, -d / 2 + .005, d / 2 - .005, .004, h - .004, page, 0); m.rbox((-w / 2 - .001, 0, h / 2), (.010, d, h), .004, shade(col, .85), 2, .002)


def spines(m, x0, x1, y_front, depth, z, hmax, seed=0, lean=True, cols=None, axis='X', kinds=('book', 'binder')):
    """a shelf's worth of books, ledgers and ring binders standing up, spines to `y_front` (the side of smaller y);
    every one a separate solid with its own height, the last few leaning"""
    rnd = random.Random(seed); x = x0; cols = cols or [(.44, .14, .12, 1), (.16, .22, .34, 1), (.20, .30, .20, 1), (.55, .43, .22, 1), (.15, .15, .17, 1), (.62, .58, .48, 1), (.36, .24, .16, 1)]
    while True:
        kind = rnd.choice(kinds); w = rnd.uniform(.028, .045) if kind == 'book' else rnd.uniform(.055, .075); h = hmax * (rnd.uniform(.70, .92) if kind == 'book' else rnd.uniform(.88, .97)); d = depth * (rnd.uniform(.72, .9) if kind == 'book' else .95)
        if x + w > x1: break
        c = shade(rnd.choice(cols), rnd.uniform(.85, 1.15)); t = lean and x + w * 2.4 > x1
        with m.at(x + (.02 if t else 0), y_front + rnd.uniform(0, .012), z, pitch=-.13 if t else 0):
            if kind == 'book':
                m.bx(0, w, 0, d, 0, h, c, .004); m.bx(.005, w - .005, .012, d + .001, h - .001, h + .001, PAPER, 0)
                for q in (.16, .82): m.bx(-.0005, w + .0005, -.003, .004, h * q, h * q + .012, shade(c, 1.5), 0)
            else:
                m.bx(0, w, 0, d, 0, h, c, .005); m.bx(.008, w - .008, .03, d + .001, h - .001, h + .001, PAPER, 0)
                m.bx(w * .16, w * .84, -.003, .004, h * .50, h * .86, PAPER, 0); m.ring((w / 2, -.0015, h * .20), .012, .0035, STEEL, 12, 5, 'Y')
        x += w + .003 + (.03 if t else 0)


def can(m, x, y, z, r=.078, h=.178, col=TIN, label=(.62, .18, .12, 1), turn=-PI / 2, seg=14, far=False):
    """a number-ten can: rolled rims, ribs above and below its paper label"""
    lab = label or col
    m.lathe((x, y, z), [(r * 1.02, 0), (r * 1.02, .010), (r * .965, .014), (r * .965, h * .22), (r * .995, h * .235), (r * .995, h * .90), (r * .965, h * .915), (r * .965, h - .014), (r * 1.02, h - .010), (r * 1.02, h - .001), (r * .94, h - .007)][::2 if far else 1], col, 10 if far else seg, cols=None if far else [col, col, col, lab, lab, lab, col, col, col, col])
    if label and not far: wrap(m, x, y, z + h * .40, r + .0010, h * .30, PAPER, turn, 1.2, 4)


def lined(m, w, d, z, n, col=(.45, .55, .68, 1), x0=None, x1=None, y1=None, th=.0008, sw=.0011):
    """faint rules on a page lying in the frame's xy plane"""
    y1 = d / 2 - .02 if y1 is None else y1
    for i in range(n):
        y = y1 - i * (y1 + d / 2 - .012) / max(1, n - 1)
        m.open([(-w / 2 + .004, y - sw / 2, z + th), (w / 2 - .004, y - sw / 2, z + th), (w / 2 - .004, y + sw / 2, z + th), (-w / 2 + .004, y + sw / 2, z + th)], [(0, 1, 2, 3)], col, (0, 0, 1))


def mark(m, poly, z, col):
    """a flat marking on a face that looks up the frame's z"""
    m.open([(x, y, z) for x, y in poly], [tuple(range(len(poly)))], col, (0, 0, 1))


def pin(m, x, z, y=0.0, col=(.70, .16, .12, 1), r=.007):
    """a push pin in a board that faces the frame's -y"""
    m.lathe((x, y, z), [(r, 0), (r * .9, -.003), (r * .55, -.006), (r * .6, -.012), (r * .95, -.016), (r * .85, -.019)], col, 8, axis='Y')


def pinned(m, x, z, w, h, col=PAPER, tilt=0.0, curl=.02, y=0.0, lines=0, pins=1, pic=None, seed=0, band=None):
    """a paper on a board facing the frame's -y: pinned at its head, its foot curling off the board. x, z = its head's middle."""
    rnd = random.Random(seed + int(abs(x) * 977) + int(z * 331)); n = 6; ca, sa = math.cos(tilt), math.sin(tilt); cur = curl * rnd.uniform(.6, 1.3); lift = .003
    def S(u, v, up=0.0):                                    # u across -.5...5, v down 0..1
        a, b = u * w, -v * h; return (x + a * ca - b * sa, y - lift - up - cur * v ** 2.2 * (1 + .5 * u), z + a * sa + b * ca)
    m.sheet([[S(-.5 + j / 4, i / n) for j in range(5)] for i in range(n + 1)], .0035, col)
    def strip(u0, u1, v0, v1, c, k=3):
        V = [S(u, v0 + (v1 - v0) * i / k, .0032) for i in range(k + 1) for u in (u0, u1)]; m.open(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(k)], c, (0, -1, 0))
    if band: strip(-.5, .5, .04, .16, band, 1)
    for i in range(lines): strip(-.40, .40 - .3 * rnd.random() * (i % 3 == 2), .22 + .70 * i / lines, .22 + .70 * i / lines + .035, shade(col, .45), 1)
    if pic: strip(-.42, .42, .10, .86, pic)
    for k in range(pins): pin(m, x + (0 if pins == 1 else (-.36 + .72 * k) * w), z - .012, y - .004, rnd.choice([(.70, .16, .12, 1), (.16, .30, .60, 1), (.86, .70, .20, 1), (.20, .46, .24, 1)]))


def frame(m, x, z, w, h, *, bar=.028, deep=.024, col=(.26, .18, .12, 1), mat=PAPER, inside=(.40, .40, .40, 1), y=0.0, pic=None):
    """a framed picture on a wall facing the frame's -y: four mitred bars with a step, a mat, the picture set back in it"""
    for sx, sz, L, t in ((0, 1, w, 0), (0, -1, w, 0), (1, 0, h, 1), (-1, 0, h, 1)):
        a = L / 2; b = a - bar
        poly = [(-a, 0), (a, 0), (b, -bar), (-b, -bar)]
        def P(u, v, d):
            if not t: return (x + u, y - d, z + sz * (h / 2 + v))
            return (x + sx * (w / 2 + v), y - d, z + u)
        R = [[P(u, v, 0) for u, v in poly], [P(u, v, deep * .85) for u, v in poly], [P(u * (1 - .10 * bar / a), v * .80 - bar * .10, deep) for u, v in poly]]
        m.loft(R, col)
    m.bx(x - w / 2 + bar * .8, x + w / 2 - bar * .8, y - deep * .42, y, z - h / 2 + bar * .8, z + h / 2 - bar * .8, mat, 0)
    k = min(w, h) * .13 + bar * .8; q = deep * .42 + .0015
    m.bx(x - w / 2 + k, x + w / 2 - k, y - q, y - .002, z - h / 2 + k, z + h / 2 - k, inside, 0)
    if pic: pic(m, x, y - q - .0012, z, w - 2 * k, h - 2 * k)


def drape(m, x, z, w, h, col, *, y=0.0, folds=4, deep=.03, th=.007, gather=.55, seed=0, foot=1.0, rows=9, edge=None, across=None):
    """cloth hanging from a hook or a rail on a wall facing the frame's -y: narrow and pleated at its head, wider at its foot.
    x, z = the head's middle; the back of the folds touches the wall"""
    rnd = random.Random(seed); ph = rnd.random() * 6; n = max(10, folds * 5); P = []
    for i in range(rows + 1):
        v = i / rows; ww = w * (gather + (foot - gather) * min(1, v * 1.5) ** .8); d = deep * (1.15 - .35 * v)
        row = []
        for j in range(n + 1):
            u = j / n - .5; f = .5 + .5 * math.sin(2 * PI * folds * (u + .5) + ph + .7 * v * math.sin(ph)); f += .18 * math.sin(2 * PI * folds * 2.3 * u + ph * 2 + v * 2)
            row.append((x + u * ww + .010 * math.sin(ph + v * 3), y - th - d * max(0, f) * (.6 + .4 * math.cos(u * 2)), z - v * h - .012 * math.sin(6 * u + ph) * v))
        P.append(row)
    m.sheet(P, th, col, face=(lambda i, j: edge if edge and i >= rows - 1 else col))


def apron(m, x, z, *, y=0.0, col=(.30, .31, .27, 1), tie=(.52, .48, .38, 1), w=.60, h=1.02, seed=1):
    """a work apron hung by its neck loop on a hook at (x, z), wall facing the frame's -y: bib, waist, a patch pocket, its ties hanging"""
    top = z - .235; rnd = random.Random(seed); ph = rnd.random() * 6; rows, n = 20, 18; P = []
    def half(v):                                             # the outline: a straight bib, the armholes, then the skirt
        if v < .22: return .130
        if v < .42: return .130 + (w / 2 * .92 - .130) * (1 - math.cos((v - .22) / .20 * PI)) / 2
        return w / 2 * (.92 + .08 * (v - .42) / .58)
    for i in range(rows + 1):
        v = i / rows; a = half(v); row = []
        for j in range(n + 1):
            u = j / n * 2 - 1; s = abs(u) * a
            sag = .020 + .030 * v * (.5 + .5 * math.sin(9.5 * s * (1 if u > 0 else 1.15) + ph)) + .016 * v * math.sin(5 * u + ph) + .022 * max(0, abs(u) - .55) * (1 - v)
            row.append((x + u * a * (1 - .05 * math.sin(v * PI)), y - sag, top - v * h - .012 * math.sin(3 * u + ph) * v))
        P.append(row)
    m.sheet(P, .007, col)
    m.sheet([[(p[0], p[1] - .008, p[2]) for p in P[i][1:-1]] for i in (0, 1)], .006, shade(col, 1.25))
    a, b = 5, 13; Q = [[(P[i][j][0], P[i][j][1] - .009 - (.012 if i == 9 and a < j < b else 0), P[i][j][2]) for j in range(a, b + 1)] for i in range(9, 14)]; m.sheet(Q, .007, shade(col, 1.18))           # the pocket, its mouth a little open
    for s in (-1, 1):
        m.tube([(x + s * .112, y - .030, top - .008), (x + s * .080, y - .034, top + .110), (x + s * .030, y - .036, z - .030), (x + s * .004, y - .034, z + .006)], .0095, tie, 7)
        q = P[8][0 if s < 0 else -1]; m.tube([(q[0], q[1], q[2]), (q[0] + s * .035, y - .030, q[2] - .06), (q[0] + s * .030, y - .024, q[2] - .22), (q[0] + s * .046, y - .022, q[2] - .40 - .06 * s)], .0085, tie, 7)


def shirt(m, x, z, *, y=0.0, col=(.30, .34, .42, 1), seed=2):
    """a work shirt hung by its collar on a hook at (x, z): slumped shoulders, sleeves with cuffs, the button band, a pocket"""
    rnd = random.Random(seed); ph = rnd.random() * 6; rows, n = 16, 20; P = []
    for i in range(rows + 1):
        v = i / rows; a = .055 + (.215 - .055) * min(1, v / .26) ** .75 + .012 * math.sin(v * 7); row = []
        for j in range(n + 1):
            u = j / n * 2 - 1; f = .5 + .5 * math.cos(3.5 * PI * u + ph * .2 + v)
            row.append((x + u * a, y - .018 - .060 * (1 - .6 * u * u) * (1 - .35 * v) - .024 * f * min(1, v * 2.5), z - .012 - v * .74 - .050 * u * u * min(1, v / .26) - .02 * (1 - abs(u)) * (v > .9)))
        P.append(row)
    m.sheet(P, .008, col)
    mid = n // 2; m.sheet([[(P[i][j][0], P[i][j][1] - .008, P[i][j][2]) for j in (mid - 1, mid, mid + 1)] for i in range(1, rows + 1)], .006, shade(col, 1.2))
    for i in range(2, rows, 3): q = P[i][mid]; m.lathe((q[0], q[1] - .011, q[2]), [(.008, .0), (.008, -.004), (.006, -.005)], (.86, .84, .78, 1), 10, axis='Y')
    m.sheet([[(P[i][j][0], P[i][j][1] - .008, P[i][j][2]) for j in range(mid + 3, mid + 8)] for i in range(5, 9)], .006, shade(col, 1.15))
    for s in (-1, 1):                                        # collar wing, sleeve, cuff
        m.sheet([[(x + s * .006, y - .080, z + .020), (x + s * .050, y - .066, z + .030), (x + s * .066, y - .030, z + .024)], [(x + s * .012, y - .100, z - .030), (x + s * .058, y - .094, z - .026), (x + s * .078, y - .050, z - .014)], [(x + s * .030, y - .104, z - .072), (x + s * .060, y - .098, z - .046), (x + s * .086, y - .054, z - .036)]], .009, shade(col, 1.15))
        R = []
        for k in range(12):
            t = k / 11; cx, cz = x + s * (.165 + .055 * math.sin(t * 1.6)), z - .150 - .56 * t; w, d = .058 - .016 * t + .005 * math.sin(k * 2.2), .036 - .008 * t + .006 * math.sin(k * 1.7 + 1)
            R.append([(cx + w * math.cos(2 * PI * q / 12), y - .046 + d * math.sin(2 * PI * q / 12), cz + .010 * math.sin(2 * PI * q / 12 + k)) for q in range(12)])
        m.loft(R, col); cx, cz = R[-1][0][0] - .045, z - .150 - .56
        m.loft([[(cx + .050 * k * math.cos(2 * PI * q / 12), y - .046 + .034 * k * math.sin(2 * PI * q / 12), cz + dz) for q in range(12)] for dz, k in ((.012, .98), (.010, 1.08), (-.050, 1.02), (-.052, .9))], shade(col, 1.15))


def towel_over(m, x0, x1, y_edge, z_top, front, back, col, *, th=.012, seed=0, stripe=None, up_y=1):
    """a towel over an edge that runs along x: flat on the top toward +y * up_y by `back`, down the front by `front`"""
    rnd = random.Random(seed); P = []; n = 8
    prof = [(up_y * back * (1 - k / 5), .007) for k in range(5)] + [(up_y * .012, .010), (-up_y * .010, .004)] + [(-up_y * (.014 + .006 * math.sin(k * 1.3)), -front * k / 7) for k in range(1, 8)]
    for i, (a, b) in enumerate(prof):
        P.append([(x0 + (x1 - x0) * j / n + (.010 * math.sin(j + i * .5) if i > 6 else 0), y_edge + a - up_y * (.010 * math.sin(j * 1.9 + seed) * max(0, i - 6) / 7 + (.004 if i > 6 else 0)), z_top + b + (.004 * math.sin(j * 1.7 + i) if i < 6 else -.012 * rnd.random() * (i == len(prof) - 1))) for j in range(n + 1)])
    m.sheet(P, th, col, face=(lambda i, j: stripe if stripe and i in (len(prof) - 3, 1) else col))


def crumple(m, x, y, z, r, col, seed=0):
    """a balled sheet of paper"""
    m.blob((x, y, z + r * .8), r, col, .34, seed, 5, 8, .85)


def hinge(m, x, y, z, col=STEEL, h=.08, axis='Z'):
    m.cyl((x, y, z - h / 2), (x, y, z + h / 2), .007, col, 8, ch=.002)
    for s in (-1, 1): m.lathe((x, y, z + s * h / 2), [(.005, -.002), (.0085, .001), (.005, .006 * s)], col, 8)


def knob(m, x, y, z, d=(0, -1), r=.027, col=(.70, .58, .28, 1)):
    """a door knob on a rose, standing off a door toward d (in plan)"""
    with m.at(x, y, z, yaw=math.atan2(d[1], d[0]) + PI / 2):  # local -y away from the door
        m.lathe((0, 0, 0), [(r * 1.25, 0), (r * 1.25, -.006), (r * .5, -.010), (r * .42, -.032), (r * .8, -.038), (r, -.050), (r * .96, -.064), (r * .5, -.071)], col, 16, axis='Y')


def screw_plate(m, x, z, w=.075, h=.115, col=(.86, .84, .78, 1), kind='switch', y=0.0, tape=None):
    """a light switch or an outlet on a wall facing the frame's -y"""
    m.bx(x - w / 2, x + w / 2, y - .008, y, z - h / 2, z + h / 2, col, .003)
    if kind == 'switch': m.bx(x - .010, x + .010, y - .012, y - .004, z - .020, z + .020, shade(col, .8), 0); m.bx(x - .006, x + .006, y - .026, y - .008, z + .001, z + .014, col, .002)
    else:
        for s in (-1, 1):
            m.lathe((x, y, z + s * .026), [(.018, -.004), (.018, -.012), (.016, -.013)], shade(col, .92), 12, axis='Y')
            for q in (-1, 1): m.bx(x + q * .007 - .0015, x + q * .007 + .0015, y - .0138, y - .010, z + s * .026 - .005, z + s * .026 + .006, BLACK, 0)
    if tape: m.bx(x - w * .30, x + w * .30, y - .030 if kind == 'switch' else y - .017, y - .004, z - h * .62, z + h * .62, tape, .003)


def panel_door(m, w, h, t, col, *, rows=((.10, .30), (.36, .60), (.66, .92)), cols_=2, stile=.11, sides=(-1, 1)):
    """a panelled door in the frame's xz plane, standing on z 0, middle at x 0, thickness about y 0. Panels are sunk 9 mm
    with a raised field, on both faces"""
    core = t - .020
    m.bx(-w / 2, w / 2, -core / 2, core / 2, 0, h, shade(col, .60), 0)
    xs = [(-w / 2 + stile, w / 2 - stile)] if cols_ == 1 else [(-w / 2 + stile, -.045), (.045, w / 2 - stile)]
    zs = [(a * h, b * h) for a, b in rows]
    for s in sides:
        y0, y1 = s * (core / 2 - .001), s * t / 2
        m.bx(-w / 2, -w / 2 + stile, y0, y1, 0, h, col, .003); m.bx(w / 2 - stile, w / 2, y0, y1, 0, h, col, .003)
        if cols_ == 2: m.bx(-.045, .045, y0, y1, zs[0][0], zs[-1][1], col, .003)
        edges = [0] + [q for z in zs for q in z] + [h]
        for a, b in zip(edges[::2], edges[1::2]): m.bx(-w / 2 + stile - .001, w / 2 - stile + .001, y0, y1, a, b, col, .003)
        for x0, x1 in xs:
            for a, b in zs:                                       # the raised field
                k = .028; m.loft([[(x, s * yy, z) for x, z in ((x0 + q, a + q), (x1 - q, a + q), (x1 - q, b - q), (x0 + q, b - q))] for yy, q in ((core / 2 - .002, .010), (core / 2 + .001, .010), (core / 2 + .008, k + .010))], col)


# ════════════════════════════════════════════════════════════════
# AN OFFICE BEHIND A DINER
# ════════════════════════════════════════════════════════════════
OAK_D = (.36, .24, .15, 1); OAK_L = (.46, .31, .19, 1); BRASS = (.72, .60, .32, 1); LEATHER = (.30, .16, .11, 1); GREEN_STEEL = (.46, .49, .44, 1)


def drawer_front(m, x0, x1, y, z0, z1, col, *, pull='bail', deep=.018, out=0.0, metal=BRASS):
    """a drawer's face standing at y (toward the frame's -y): a lipped board with a raised field and its pull"""
    y -= out; m.bx(x0, x1, y - deep, y, z0, z1, col, .004); k = .022
    if z1 - z0 > .09: m.loft([[(x, yy, z) for x, z in ((x0 + q, z0 + q), (x1 - q, z0 + q), (x1 - q, z1 - q), (x0 + q, z1 - q))] for yy, q in ((y - deep + .001, k), (y - deep - .003, k), (y - deep - .006, k + .012))], shade(col, 1.08))
    xm, zm = (x0 + x1) / 2, (z0 + z1) / 2; y -= deep + .006
    if pull == 'bail':
        for s in (-1, 1): m.lathe((xm + s * .042, y, zm + .008), [(.013, .002), (.013, -.003), (.007, -.008), (.007, -.014), (.004, -.016)], metal, 12, axis='Y')
        m.tube([(xm - .042, y - .013, zm + .008), (xm - .044, y - .018, zm - .012), (xm - .030, y - .021, zm - .026), (xm + .030, y - .021, zm - .026), (xm + .044, y - .018, zm - .012), (xm + .042, y - .013, zm + .008)], .0052, metal, 8)
    elif pull == 'cup': m.lathe((xm, y, zm), [(.034, .002), (.034, -.004), (.026, -.016), (.012, -.022), (0, -.023)], metal, 16, axis='Y')
    else: m.lathe((xm, y, zm), [(.010, .002), (.008, -.012), (.018, -.018), (.018, -.026), (.010, -.031)], metal, 14, axis='Y')


def kneehole_desk(m, x, y, *, w=1.72, d=.80, h=.765, ped=.47, col=OAK_D, top=OAK_L, ajar=.13):
    """THE DESK (its front toward the frame's -y): two pedestals of drawers on a plinth, a shallow drawer over the kneehole,
    a thick top with a moulded edge, panelled sides and back. Returns the ajar bottom drawer's middle on the right."""
    f, b = y - d / 2, y + d / 2; t = .036
    m.loft([[(x + sx * (w / 2 - k), y + sy * (d / 2 - k), z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, k in ((h - t, .012), (h - t + .010, .002), (h - .010, 0), (h - .003, .004), (h, .012))], top)
    m.bx(x - w / 2 + .02, x + w / 2 - .02, f + .03, b - .02, h - t - .022, h - t, shade(col, .9), .004)
    for s in (-1, 1):
        a0, a1 = x + s * (w / 2 - .03), x + s * (w / 2 - .03 - ped); x0, x1 = min(a0, a1), max(a0, a1)
        m.bx(x0, x1, f + .055, b - .025, .075, h - t - .02, col, .005); m.bx(x0 - .008, x1 + .008, f + .046, b - .018, 0, .080, shade(col, .8), .008)
        for sy, (ya, yb) in ((0, (f + .10, b - .07)),):                                    # the sunk panels of the outer side
            xs = a0; m.loft([[(xs + s * dx, yy, z) for yy, z in ((ya + q, .13 + q), (yb - q, .13 + q), (yb - q, h - .11 - q), (ya + q, h - .11 - q))] for dx, q in ((-.001, 0), (.010, .004), (.010, .030), (.003, .040))], shade(col, 1.06))
        zs = ((.092, .290), (.298, .456), (.464, .600), (.608, h - t - .028)) if s < 0 else ((.092, .330), (.338, .520), (.528, h - t - .028))
        for i, (za, zb) in enumerate(zs):
            o = ajar if (s > 0 and i == 0) else (.022 if (s < 0 and i == 2) else 0)
            if o > .05:                                                                    # an open drawer has sides, a floor and a dark inside
                for q in (x0 + .024, x1 - .036): m.bx(q, q + .012, f + .055 - o, f + .20, za + .012, zb - .030, shade(col, 1.25), .002)
                m.bx(x0 + .03, x1 - .03, f + .055 - o, f + .20, za + .014, za + .022, shade(col, 1.25), 0)
            drawer_front(m, x0 + .012, x1 - .012, f + .055, za, zb, shade(col, 1.12), out=o)
    k0, k1 = x - (w / 2 - .03 - ped), x + (w / 2 - .03 - ped)
    m.bx(k0, k1, f + .050, b - .06, h - t - .095, h - t - .022, col, .003); drawer_front(m, k0 + .010, k1 - .010, f + .050, h - t - .090, h - t - .026, shade(col, 1.12), pull='knob')
    m.bx(k0 - .01, k1 + .01, b - .060, b - .040, .12, h - t - .02, shade(col, .85), .004)
    for q in (k0, k1): m.prism([(0, 0), (.060, 0), (.012, -.060), (0, -.075)] if q == k0 else [(0, 0), (-.060, 0), (-.012, -.060), (0, -.075)], f + .058, f + .078, col, 'Y', c=(q, 0, h - t - .095))
    return (x + (w / 2 - .03) - ped / 2, f + .055 - ajar)


def swivel_chair(m, x, y, z=0.0, yaw=0.0, *, seat=.46, col=LEATHER, wood=OAK_D, patch=(.42, .27, .17, 1)):
    """THE CHAIR, reupholstered twice (it faces the frame's +y at yaw 0): a five-legged base on castors, the column and tilt iron,
    a stuffed seat with a welt, wooden arms, a buttoned leather back, a patch of another hide and tape on a split"""
    with m.at(x, y, z, yaw=yaw):
        m.lathe((0, 0, 0), [(.030, .075), (.052, .080), (.056, .120), (.040, .140), (.030, .150), (.030, .270), (.024, .272), (.024, .350)], STEEL, 18)
        for i in range(5):
            a = 2 * PI * i / 5 + .31; c, s_ = math.cos(a), math.sin(a)
            with m.at(0, 0, 0, yaw=a):
                R = [[(q, v * hw, zz + w_ * hh) for v, w_ in ((-1, -1), (1, -1), (.7, 1), (-.7, 1))] for q, hw, hh, zz in ((.030, .030, .026, .112), (.150, .026, .020, .104), (.285, .019, .014, .078))]
                m.loft(R, STEEL); m.cyl((.278, 0, .050), (.278, 0, .082), .009, STEEL, 8)
                with m.at(.278, 0, 0, yaw=1.1 + i * 1.3):
                    for q in (-1, 1): m.cyl((-.012, q * .008, .0265), (-.012, q * .024, .0265), .0265, DARK, 14, ch=.004)
                    m.bx(-.026, .014, -.0085, .0085, .028, .056, DARK, .004)
        m.bx(-.13, .13, -.15, .13, .345, .372, DARK, .008); m.rbox((0, 0, .385), (.46, .45, .028), .07, wood, ch=.006)
        for sx in (-1, 1): m.cyl((sx * .09, -.13, .352), (sx * .09, .11, .352), .012, STEEL, 8)
        m.soft((0, .005, seat - .010), (.485, .475, .125), col, .34, .16, 9, 24)
        R = [(u, v) for u, v in rring(.484, .474, .10, 4)]; m.loft([[(cx + (r * math.cos(b)) * cx / math.hypot(cx, cy), cy + (r * math.cos(b)) * cy / math.hypot(cx, cy), seat - .012 + r * math.sin(b)) for cx, cy in [(u, v)] for b in [2 * PI * k / 6 for k in range(6)] for r in (.0075,)] for u, v in R], shade(col, .7), close=True)
        # a patch let into the seat, stitched round; tape over a split
        P = [[(.02 + .17 * j / 4, -.10 + .15 * i / 4, seat + .0585 - .010 * ((.02 + .17 * j / 4) / .24) ** 2 * 2 - .008 * ((-.10 + .15 * i / 4) / .24) ** 2 * 2) for j in range(5)] for i in range(5)]
        m.sheet([list(reversed(r)) for r in P], .008, patch)
        with m.at(-.115, .10, seat + .054, yaw=.5, pitch=-.10): m.bx(-.085, .085, -.020, .020, -.004, .005, (.52, .52, .54, 1), 0)
        # arms: a bent wooden post and a rounded rest each side
        for sx in (-1, 1):
            m.tube([(sx * .205, -.02, .385), (sx * .268, -.02, .395), (sx * .282, -.02, .44), (sx * .278, -.02, .640)], .0155, wood, 10)
            m.loft([[(sx * .278 + u * hw, yy, .656 + w_ * hh) for u, w_ in ((-1, -.6), (-.6, -1), (.6, -1), (1, -.6), (1, .5), (.6, 1), (-.6, 1), (-1, .5))] for yy, hw, hh in ((-.185, .016, .010), (-.165, .024, .015), (.080, .028, .016), (.130, .024, .014), (.145, .014, .008))], wood)
        # the back: an iron up from the seat, a stuffed leather pad in a wooden frame, five buttons
        m.tube([(0, -.12, .358), (0, -.245, .362), (0, -.285, .42), (0, -.290, .62)], .017, STEEL, 10)
        with m.at(0, -.262, .800, roll=.12):
            m.rbox((0, -.026, 0), (.470, .030, .440), .090, wood, axis='Y', ch=.008); m.rbox((0, .012, 0), (.430, .070, .400), .080, col, axis='Y', ch=.026, n=4)
            for bx_, bz in ((-.115, .10), (.115, .10), (0, 0), (-.115, -.10), (.115, -.10)): m.lathe((bx_, .046, bz), [(.013, -.003), (.013, .001), (.008, .005)], shade(col, .6), 10, axis='Y')
            for a, b in (((-.115, .10), (0, 0)), ((.115, .10), (0, 0)), ((-.115, -.10), (0, 0)), ((.115, -.10), (0, 0))): m.cyl((a[0], .0475, a[1]), (b[0], .0475, b[1]), .0028, shade(col, .6), 5)
            m.bx(.10, .19, .046, .052, -.175, -.115, patch, 0)
            m.rbox((0, -.038, 0), (.400, .020, .370), .070, shade(col, 1.12), axis='Y', ch=.007)
            for k in range(26):                                      # brass tacks round it
                a = 2 * PI * k / 26; e = .55; u, v = math.copysign(abs(math.cos(a)) ** e, math.cos(a)) * .184, math.copysign(abs(math.sin(a)) ** e, math.sin(a)) * .169; m.lathe((u, -.047, v), [(.0075, .002), (.0070, -.002), (.0035, -.0045)], BRASS, 8, axis='Y')
            m.tube([(-.170, -.0485, .030), (-.05, -.0490, .012), (.06, -.0490, .020), (.170, -.0485, -.004)], .0034, shade(col, .6), 5)
            m.rbox((.075, -.049, -.085), (.130, .007, .095), .014, patch, axis='Y', ch=.002)
            for k in range(7): m.bx(.018 + k * .019, .026 + k * .019, -.0545, -.051, -.044, -.040, PAPER, 0); m.bx(.018 + k * .019, .026 + k * .019, -.0545, -.051, -.130, -.126, PAPER, 0)


def file_cabinet(m, x, y, *, w=.46, d=.62, h=1.32, n=4, col=GREEN_STEEL, open_=None, seed=0):
    """a steel filing cabinet, its front toward the frame's -y at y - d/2; `open_` = (drawer from the bottom, how far): folders in it"""
    f = y - d / 2; m.bx(x - w / 2, x + w / 2, f + .012, y + d / 2, .03, h, col, .008); m.bx(x - w / 2 + .02, x + w / 2 - .02, f + .04, y + d / 2 - .02, 0, .035, DARK, 0); q = (h - .075) / n; rnd = random.Random(seed)
    for i in range(n):
        z0, z1 = .050 + i * q + .006, .050 + (i + 1) * q - .004; o = open_[1] if open_ and open_[0] == i else (.010 if (i + seed) % 3 == 0 else 0); a, b = x - w / 2 + .018, x + w / 2 - .018; F = f - o
        m.bx(a, b, F - .010, F + .014, z0, z1, shade(col, 1.10), .005)
        zl = z1 - (z1 - z0) * .30                                    # the label holder, the grip under it, the lock on the top drawer
        for q_ in ((x - .048, x + .048, zl + .020, zl + .026), (x - .048, x + .048, zl - .026, zl - .020), (x - .048, x - .042, zl - .026, zl + .026), (x + .042, x + .048, zl - .026, zl + .026)): m.bx(q_[0], q_[1], F - .015, F - .008, q_[2], q_[3], STEEL, 0)
        m.bx(x - .042, x + .042, F - .0125, F - .009, zl - .020, zl + .020, PAPER, 0)
        m.prism([(0, .020), (-.022, .014), (-.028, -.002), (-.024, -.014), (-.018, -.012), (-.020, 0), (-.012, .008), (0, .010)], x - .060, x + .060, STEEL, 'X', c=(0, F - .009, zl - .070))
        if i == n - 1: m.lathe((x + w / 2 - .055, F - .010, z1 - .035), [(.012, 0), (.012, -.006), (.009, -.008)], STEEL, 12, axis='Y')
        if o > .05:
            for s in (a + .004, b - .012): m.bx(s, s + .008, F + .010, f + .10, z0 + .02, z0 + (z1 - z0) * .62, shade(col, .85), 0)
            m.bx(a + .004, b - .004, F + .010, f + .10, z0 + .015, z0 + .022, shade(col, .8), 0); k = F + .030; j = 0
            while k < f + .02:
                hh = z0 + (z1 - z0) * .84 + rnd.uniform(-.004, .010); c = ((.80, .68, .44, 1), (.76, .62, .38, 1), (.52, .60, .44, 1))[j % 3]; m.bx(a + .018, b - .018, k, k + .007, z0 + .024, hh, c, 0)
                t0 = a + .03 + (j % 3) * .11; m.bx(t0, t0 + .085, k, k + .007, hh, hh + .017, c, 0); k += .013 + rnd.uniform(0, .010); j += 1


def safe(m, x, y, *, w=.50, d=.50, h=.62, col=(.24, .27, .26, 1)):
    """the floor safe, its door toward the frame's -y: a stepped door, hinges, a dial, a three-spoked wheel, stub feet"""
    f = y - d / 2; m.rbox((x, y, .045 + (h - .045) / 2), (w, d, h - .045), .022, col, axis='Y', ch=.012)
    for sx in (-1, 1):
        for sy in (-1, 1): m.lathe((x + sx * (w / 2 - .07), y + sy * (d / 2 - .07), 0), [(.034, 0), (.036, .008), (.028, .050)], DARK, 12)
    z = .045 + (h - .045) / 2; m.rbox((x, f - .012, z), (w - .070, .036, h - .125), .018, shade(col, 1.18), axis='Y', ch=.008); m.rbox((x, f - .032, z), (w - .130, .012, h - .185), .014, shade(col, 1.32), axis='Y', ch=.005)
    for s in (-1, 1): m.cyl((x - w / 2 + .024, f - .018, z + s * .15 - .045), (x - w / 2 + .024, f - .018, z + s * .15 + .045), .016, shade(col, .8), 12, ch=.004)
    m.lathe((x + .015, f - .037, z + .085), [(.046, 0), (.048, -.004), (.048, -.010), (.036, -.013), (.030, -.020), (.030, -.034), (.022, -.038)], STEEL, 24, axis='Y')
    for k in range(12): a = 2 * PI * k / 12; m.bx(x + .015 + .042 * math.cos(a) - .002, x + .015 + .042 * math.cos(a) + .002, f - .049, f - .046, z + .085 + .042 * math.sin(a) - .002, z + .085 + .042 * math.sin(a) + .002, DARK, 0)
    m.cyl((x + .015, f - .036, z - .075), (x + .015, f - .078, z - .075), .012, STEEL, 12)
    for k in range(3): a = 2 * PI * k / 3 + .5; m.cyl((x + .015, f - .070, z - .075), (x + .015 + .078 * math.cos(a), f - .070, z - .075 + .078 * math.sin(a)), .0085, STEEL, 10, ch=.002); m.blob((x + .015 + .082 * math.cos(a), f - .070, z - .075 + .082 * math.sin(a)), .014, STEEL, 0, 0, 4, 10)


def adding_machine(m, x, y, z, yaw=0.0, col=(.74, .72, .64, 1)):
    """a printing calculator: a wedge of a case, rows of keys, the roll of tape on its back and the tape curling over"""
    with m.at(x, y, z, yaw=yaw):
        m.prism([(-.125, 0), (.115, 0), (.115, .075), (.040, .078), (-.110, .036), (-.125, .022)], -.110, .110, col, 'X', ch=0); m.prism([(.040, .078), (.112, .076), (.104, .098), (.050, .100)], -.096, .096, shade(col, .8), 'X')
        for r in range(4):
            for c in range(6):
                v = -.092 + r * .032; zz = .036 + (v + .110) * .28; big = c == 5
                with m.at(-.082 + c * .032, v, zz, roll=.27): m.bx(-.011, .011, -.011, .011, 0, .014, ((.90, .88, .82, 1), (.40, .40, .42, 1), (.66, .24, .18, 1))[1 if c in (0, 4) else (2 if big else 0)], .003)
        m.cyl((-.062, .098, .106), (.062, .098, .106), .030, PAPER, 18, ch=.002); m.sheet([[(sx * .030, .070 - .022 * t - .03 * max(0, t - 1.2), .100 + .040 * t - .030 * max(0, t - 1.0) ** 2 * 2) for sx in (-1, 0, 1)] for t in (0, .5, 1, 1.4, 1.8, 2.2)], .0035, PAPER)


def desk_phone(m, x, y, z, yaw=0.0, col=(.16, .16, .17, 1)):
    """a desk telephone: the wedge of its body, the handset across its cradle, the key pad, the coiled cord"""
    with m.at(x, y, z, yaw=yaw):
        m.prism([(-.105, 0), (.105, 0), (.105, .070), (.070, .082), (-.095, .030), (-.105, .020)], -.088, .088, col, 'X')
        for sx in (-1, 1): m.bx(sx * .078 - .010, sx * .078 + .010, .035, .098, .070, .096, col, .004)
        m.loft([[(q, .066 + u * w, .112 + v * hh + dz) for u, v in ((-1, -.6), (-.5, -1), (.5, -1), (1, -.6), (1, .6), (.5, 1), (-.5, 1), (-1, .6))] for q, w, hh, dz in ((-.112, .022, .012, -.010), (-.104, .029, .020, -.010), (-.070, .029, .020, -.008), (-.052, .020, .013, .004), (.052, .020, .013, .004), (.070, .029, .020, -.008), (.104, .029, .020, -.010), (.112, .022, .012, -.010))], shade(col, 1.25))
        for r in range(4):
            for c in range(3): v = -.078 + r * .024; m.bx(-.030 + c * .024 - .0085, -.030 + c * .024 + .0085, v - .0085, v + .0085, .034 + (v + .095) * .315, .043 + (v + .095) * .315, PAPER, .002)
        P = []                                                # the coiled cord, from the handset's end round to the body's side
        for k in range(100):
            t = k / 99; a = 2 * PI * 11 * t; cx, cy, cz = -.112 - .055 * math.sin(PI * t), .066 - .120 * t, .098 * (1 - t) ** 1.6 + .0135; P.append((cx + .0088 * math.cos(a), cy + .0030 * math.sin(a * .5), cz + .0088 * math.sin(a)))
        m.tube(P, .0042, col, 5)


def desk_lamp(m, x, y, z, yaw=0.0, col=(.18, .30, .24, 1), metal=BRASS, glow=(1.0, .92, .70, 1)):
    """a banker's gooseneck: a heavy foot, a bent stem, a bell shade with the bulb in it, tipped toward the frame's -y at yaw 0"""
    with m.at(x, y, z, yaw=yaw):
        m.lathe((0, 0, 0), [(.088, 0), (.090, .006), (.084, .018), (.040, .026), (.018, .034), (.014, .050)], metal, 24)
        P = [(0, 0, .03), (0, .004, .12), (0, .010, .24), (0, .004, .33), (0, -.030, .395), (0, -.080, .418), (0, -.122, .400)]; m.tube(P, .0115, metal, 10)
        m.lathe((.0, .050, .020), [(.010, 0), (.010, .010), (.007, .013)], DARK, 10)
        with m.at(0, -.128, .392, roll=-.42):
            m.lathe((0, 0, 0), [(.016, .020), (.024, .010), (.030, -.006), (.056, -.030), (.080, -.070), (.090, -.100), (.086, -.100), (.074, -.070), (.050, -.034), (.0, -.024)][::-1], col, 24); m.blob((0, 0, -.058), .026, glow, 0, 0, 6, 12)


def wall_clock(m, x, z, r=.15, *, y=0.0, col=(.20, .20, .21, 1), hour=6.3):
    """a round wall clock facing the frame's -y: a deep rim, a pale face, marks and hands"""
    m.lathe((x, y, z), [(r, 0), (r, -.030), (r * .97, -.042), (r * .90, -.044), (r * .87, -.034), (r * .86, -.022), (0, -.022)][::-1], col, 32, axis='Y', cols=[WHITE] + [col] * 5)
    for k in range(12):
        a = PI / 2 - 2 * PI * k / 12; L = .028 if k % 3 == 0 else .014
        with m.at(x + r * .74 * math.cos(a), y - .0225, z + r * .74 * math.sin(a), pitch=-a): m.bx(-L / 2, L / 2, -.003, 0, -.003, .003, BLACK, 0)
    for a, L, w in ((PI / 2 - 2 * PI * hour / 12, .50, .0048), (PI / 2 - 2 * PI * (hour % 1), .72, .0035)):
        with m.at(x, y - .025, z, pitch=-a): m.bx(-r * .12, r * L, -.004, 0, -w, w, BLACK, 0)
    m.lathe((x, y, z), [(.009, -.022), (.009, -.033), (.005, -.035)], BLACK, 12, axis='Y')


def time_clock(m, x, z, *, y=0.0, col=(.50, .52, .53, 1)):
    """the time recorder by the door: a steel case, its clock face behind a bezel, the card slot under it, a lock"""
    m.rbox((x, y - .075, z), (.25, .150, .33), .022, col, axis='Y', ch=.010); m.rbox((x, y - .150, z - .098), (.20, .060, .100), .014, shade(col, .8), axis='Y', ch=.008); m.bx(x - .055, x + .055, y - .182, y - .176, z - .078, z - .066, BLACK, 0); m.bx(x - .046, x + .046, y - .176, y - .150, z - .066, z + .010, PAPER, 0)
    with m.at(0, y - .148, 0): wall_clock(m, x, z + .080, .062, col=(.30, .30, .31, 1))
    m.lathe((x + .095, y - .148, z - .020), [(.010, 0), (.010, -.006), (.007, -.008)], STEEL, 10, axis='Y')


def card_rack(m, x, z, *, y=0.0, cols_=2, rows=7, col=(.36, .38, .37, 1), seed=1):
    """the rack of time cards: sloped pockets, most with a card standing in them"""
    w = .135 * cols_ + .02; h = rows * .072 + .05; rnd = random.Random(seed); m.bx(x - w / 2, x + w / 2, y - .012, y, z - h / 2, z + h / 2, col, .003)
    for s in (-1, 1): m.bx(x + s * w / 2 - .004, x + s * w / 2 + .004, y - .052, y, z - h / 2, z + h / 2, col, .002)
    for c in range(cols_):
        x0 = x - w / 2 + .010 + c * .135
        for r in range(rows):
            zz = z - h / 2 + .012 + r * .072; m.prism([(-.012, 0), (-.050, .006), (-.050, .034), (-.046, .034), (-.040, .008), (-.012, .004)], x0 + .004, x0 + .128, shade(col, 1.2), 'X', c=(0, y, zz))
            if rnd.random() < .78:
                with m.at(x0 + .066 + rnd.uniform(-.004, .004), y - .034, zz + .006, roll=-.12, pitch=rnd.uniform(-.03, .03)): m.bx(-.044, .044, -.003, .003, 0, .088 + rnd.uniform(-.006, .010), (PAPER, (.86, .80, .56, 1))[rnd.random() < .3], 0); m.bx(-.044, .044, -.0036, -.002, .062, .070, (.62, .24, .18, 1), 0)


def key_rack(m, x, z, *, y=0.0, n=6, col=OAK_L, seed=3):
    """a board of cup hooks, most with keys on a ring and a tag"""
    rnd = random.Random(seed); w = .052 * n + .05; m.bx(x - w / 2, x + w / 2, y - .020, y, z - .045, z + .045, col, .006)
    for i in range(n):
        q = x - w / 2 + .05 + i * .052; m.tube([(q, y - .018, z + .010), (q, y - .034, z + .010), (q, y - .040, z), (q, y - .034, z - .010), (q, y - .028, z - .006)], .0042, BRASS, 7)
        if rnd.random() < .8:
            m.ring((q, y - .035, z - .026), .016, .0028, STEEL, 14, 5, 'X')
            for k in range(rnd.choice((1, 2, 3))):
                with m.at(q, y - .034 + .004 * k, z - .040, pitch=.35 * (k - 1), roll=.06 * k): m.lathe((0, 0, -.010), [(.011, -.002), (.011, .002)], BRASS if k else STEEL, 10, axis='Y'); m.bx(-.0045, .0045, -.002, .002, -.056, -.018, BRASS if k else STEEL, 0); m.bx(.004, .008, -.002, .002, -.050, -.040, BRASS if k else STEEL, 0)
            if i % 2: m.bx(q - .014, q + .014, y - .043, y - .038, z - .098, z - .052, (.70, .22, .16, 1), .003)


def mop_bucket(m, x, y, yaw=0.0, col=(.80, .64, .16, 1)):
    """the yellow mop bucket on castors, its wringer, the mop standing in it with its strings over the edge"""
    with m.at(x, y, 0, yaw=yaw):
        R = [[(u, v, q) for u, v in rring(w, d, .06, 3)] for w, d, q in ((.30, .22, .06), (.33, .25, .075), (.42, .31, .36), (.45, .34, .365), (.45, .34, .385), (.41, .30, .385), (.39, .285, .345), (.39, .285, .340))]; m.loft(R, col, cols=[col] * 6 + [(.30, .30, .28, 1)])
        for sx in (-1, 1):
            for sy in (-1, 1): m.cyl((sx * .125, sy * .085 - .012, .032), (sx * .125, sy * .085 + .012, .032), .032, DARK, 14, ch=.004); m.bx(sx * .125 - .010, sx * .125 + .010, sy * .085 - .018, sy * .085 + .018, .045, .078, STEEL, .002)
        for k in (-1, 1): m.bx(.045, .215, k * .115 - .008, k * .115 + .008, .30, .57, shade(col, .85), .006)            # the wringer
        with m.at(.055, 0, .43, pitch=-.22): m.bx(-.010, .010, -.110, .110, -.12, .15, shade(col, .85), .005); [m.bx(-.018, -.008, -.095 + k * .032, -.082 + k * .032, -.10, .12, shade(col, .7), 0) for k in range(7)]
        with m.at(.200, 0, .43, pitch=.10): m.bx(-.010, .010, -.110, .110, -.12, .15, shade(col, .85), .005)
        m.cyl((.125, .125, .55), (.125, .150, .86), .012, STEEL, 10); m.cyl((.125, .150, .84), (.125, .156, .97), .017, (.62, .16, .12, 1), 10, ch=.004)
        m.cyl((-.10, 0, .33), (-.29, .06, 1.42), .0135, OAK_L, 10); m.lathe((-.10, 0, .30), [(.050, 0), (.056, .02), (.040, .10), (.020, .12)], (.46, .46, .44, 1), 14)
        rnd = random.Random(4)
        for k in range(18):
            a = 2 * PI * k / 18; out = -.225 if math.cos(a) < -.2 else .0; p0 = (-.10 + .038 * math.cos(a), .038 * math.sin(a), .37); r = rnd.uniform(.9, 1.15)
            m.tube([p0, (-.10 + .10 * math.cos(a) * r, .085 * math.sin(a) * r, .41), (-.10 + .13 * math.cos(a) * r, .105 * math.sin(a) * r, .375), (-.10 + (.15 if out == 0 else .155) * math.cos(a), .115 * math.sin(a), .33 if out == 0 else .30)], .0085, (.80, .78, .70, 1), 6)


def step_ladder(m, x, y, z0, h, yaw=0.0, lean=.14, col=(.70, .56, .36, 1), n=5):
    """a wooden step ladder folded and leaned back toward the frame's +y"""
    with m.at(x, y, z0, yaw=yaw, roll=-lean):
        for s in (-1, 1): m.bx(s * .19 - .011, s * .19 + .011, -.035, .035, 0, h, col, .003); m.bx(s * .165 - .010, s * .165 + .010, .040, .070, .04, h - .06, shade(col, .85), .003)
        for k in range(n): q = .22 + k * (h - .30) / (n - 1); m.bx(-.182, .182, -.045, .038, q, q + .022, col, .003)
        m.bx(-.215, .215, -.060, .072, h - .004, h + .020, col, .004)
        for k in (1, 3): q = .22 + k * (h - .30) / (n - 1); m.bx(-.158, .158, .046, .064, q - .05, q - .025, shade(col, .85), .002)


def fan(m, x, y, z, yaw=0.0, r=.20, col=(.44, .50, .50, 1)):
    """an old table fan facing the frame's -y: weighted foot, neck, motor, four blades in a wire cage"""
    with m.at(x, y, z, yaw=yaw):
        m.lathe((0, .02, 0), [(.092, 0), (.095, .010), (.080, .026), (.034, .036), (.020, .060), (.017, .130)], col, 20); c = r + .125
        m.lathe((0, 0, c), [(.0, .135), (.030, .130), (.052, .100), (.056, .050), (.050, .020), (.020, .010), (.014, -.020), (.0, -.022)][::-1], col, 16, axis='Y'); m.bx(-.016, .016, .020, .070, .125, c - .03, col, .005)
        for k in range(4):
            a = 2 * PI * k / 4 + .4; P = [[((.018 + (r * .82 - .018) * i / 4) * math.cos(a + (j / 4 - .5) * .95), .022 * (j / 4 - .5) * 2 - .018, c + (.018 + (r * .82 - .018) * i / 4) * math.sin(a + (j / 4 - .5) * .95)) for j in range(5)] for i in range(5)]; m.sheet(P, .0045, BRASS)
        for yy, q in ((-.062, .74), (-.040, 1), (.034, 1)): m.ring((0, yy, c), r * q, .0052, STEEL, 28, 6, 'Y')
        for k in range(14):
            a = 2 * PI * k / 14; e = (math.cos(a), math.sin(a)); m.tube([(.030 * e[0], -.074, c + .030 * e[1]), (r * .74 * e[0], -.062, c + r * .74 * e[1]), (r * e[0], -.040, c + r * e[1]), (r * e[0], .034, c + r * e[1]), (.058 * e[0], .060, c + .058 * e[1])], .0036, STEEL, 5)
        m.lathe((0, -.074, c), [(.0, -.008), (.032, -.005), (.034, .003), (.0, .004)], BRASS, 16, axis='Y')


def radio(m, x, y, z, yaw=0.0, col=(.60, .52, .40, 1)):
    """a shelf radio facing the frame's -y: rounded case, slatted speaker, dial, two knobs, an aerial"""
    with m.at(x, y, z, yaw=yaw):
        m.rbox((0, 0, .088), (.30, .115, .165), .024, col, axis='Y', ch=.008)
        for k in range(8): m.bx(-.130, .015, -.0625, -.055, .032 + k * .0155, .040 + k * .0155, shade(col, .45), 0)
        m.lathe((.085, -.056, .105), [(.040, 0), (.042, -.005), (.036, -.008), (.034, -.005), (0, -.005)][::-1], PAPER, 22, axis='Y'); m.bx(.083, .087, -.064, -.060, .085, .140, (.62, .16, .12, 1), 0)
        for dx in (.055, .115): m.lathe((dx, -.056, .038), [(.014, 0), (.015, -.004), (.013, -.017), (.010, -.019)], DARK, 14, axis='Y')
        m.cyl((-.12, .045, .168), (-.17, .045, .40), .0042, STEEL, 6)
        for s in (-.11, .11): m.bx(s - .014, s + .014, -.045, .045, 0, .008, DARK, 0)


def syrup_jug(m, x, y, z, s=1.0, yaw=0.0, col=(.44, .22, .09, 1), cap=(.86, .84, .78, 1)):
    jug(m, x, y, z, s, col, cap, yaw)


def napkin_pack(m, x, y, z, w=.17, d=.17, h=.10, yaw=0.0, col=PAPER, band=(.24, .38, .56, 1)):
    """a wrapped brick of napkins: a soft-edged block of folded layers, a band round it"""
    with m.at(x, y, z, yaw=yaw):
        for k in range(4): m.bx(-w / 2 + .003 * (k % 2), w / 2 - .003 * ((k + 1) % 2), -d / 2, d / 2, k * h / 4 + .001, (k + 1) * h / 4 - .001, shade(col, .96 + .03 * (k % 2)), .006)
        m.bx(-w / 2 - .003, w / 2 + .003, -d * .16, d * .16, -.0005 + .001, h + .003, band, 0)


def cup_sleeve(m, x, y, z, r=.040, L=.44, yaw=0.0, col=PAPER, lying=True, seed=0):
    """a long sleeve of paper cups in its plastic: rims showing every couple of centimetres"""
    n = int(L / .046); prof = [(r * .72, 0)]
    for k in range(n): q = L * (k + .3) / n; prof += [(r * .90, q), (r, q + .008), (r * .98, q + .018)]
    prof.append((r * .5, L)); 
    with m.at(x, y, z + (r if lying else 0), yaw=yaw, pitch=PI / 2 if lying else 0): m.lathe((0, 0, -L / 2 if lying else 0), prof, col, 12)


def hand_truck(m, x, y, yaw=0.0, lean=.20, col=(.62, .16, .12, 1), load=True):
    """a two-wheeled hand truck leaned back on the wall behind it (toward the frame's +y)"""
    with m.at(x, y, 0, yaw=yaw):
        with m.at(0, .06, .12, roll=-lean):
            for s in (-1, 1): m.tube([(s * .155, 0, -.10), (s * .155, 0, .85), (s * .135, .03, 1.05), (s * .10, .05, 1.10), (s * .02, .05, 1.10)], .0145, col, 10)
            for q in (.10, .34, .58, .82): m.bx(-.155, .155, -.010, .010, q - .016, q + .016, col, .004)
            m.bx(-.006, .006, -.012, .012, .10, .82, col, 0)
        for s in (-1, 1): m.cyl((s * .185, .10, .115), (s * .225, .10, .115), .115, DARK, 20, ch=.014); m.cyl((s * .182, .10, .115), (s * .229, .10, .115), .045, STEEL, 14, ch=.004)
        m.cyl((-.20, .10, .115), (.20, .10, .115), .011, STEEL, 10); m.bx(-.20, .20, -.22, .055, .004, .016, col, .003); m.bx(-.20, .20, .040, .056, .010, .15, col, .003)


def folding_chair(m, x, y, z0=0.0, yaw=0.0, lean=.16, col=(.52, .50, .44, 1)):
    """a steel folding chair, shut, leaned back toward the frame's +y"""
    with m.at(x, y, z0, yaw=yaw, roll=-lean):
        for s in (-1, 1): m.tube([(s * .20, -.012, .012), (s * .20, -.012, .80), (s * .17, -.012, .86), (s * .02, -.012, .87)], .0115, col, 9); m.tube([(s * .175, .018, .012), (s * .175, .018, .52)], .0115, shade(col, .8), 9); m.cyl((s * .20, -.012, 0), (s * .20, -.012, .030), .0155, DARK, 9); m.cyl((s * .175, .018, 0), (s * .175, .018, .030), .0155, DARK, 9)
        m.rbox((0, -.030, .40), (.350, .020, .340), .05, col, axis='Y', ch=.006); m.rbox((0, -.012, .74), (.355, .018, .150), .02, col, axis='Y', ch=.005); m.cyl((-.20, -.012, .16), (.20, -.012, .16), .009, col, 8); m.cyl((-.175, .018, .10), (.175, .018, .10), .009, shade(col, .8), 8)


# block letters: strokes on a 4 x 6 grid, enough for a list on a legal pad
_S = {
 'A': ((0, 0, 2, 6), (2, 6, 4, 0), (.8, 2.2, 3.2, 2.2)), 'B': ((0, 0, 0, 6), (0, 6, 3.4, 5.4), (3.4, 5.4, 3.4, 3.6), (3.4, 3.6, 0, 3.1), (0, 3.1, 4, 2.4), (4, 2.4, 4, .6), (4, .6, 0, 0)),
 'C': ((4, 5, 2.6, 6), (2.6, 6, .6, 5.2), (.6, 5.2, 0, 3), (0, 3, .6, .8), (.6, .8, 2.6, 0), (2.6, 0, 4, 1)), 'D': ((0, 0, 0, 6), (0, 6, 2.8, 5.4), (2.8, 5.4, 4, 3), (4, 3, 2.8, .6), (2.8, .6, 0, 0)),
 'E': ((0, 0, 0, 6), (0, 6, 4, 6), (0, 3.1, 3.2, 3.1), (0, 0, 4, 0)), 'F': ((0, 0, 0, 6), (0, 6, 4, 6), (0, 3.1, 3.2, 3.1)), 'G': ((4, 5, 2.4, 6), (2.4, 6, .4, 5), (.4, 5, 0, 3), (0, 3, .6, .7), (.6, .7, 2.6, 0), (2.6, 0, 4, 1), (4, 1, 4, 2.8), (4, 2.8, 2.4, 2.8)),
 'H': ((0, 0, 0, 6), (4, 0, 4, 6), (0, 3, 4, 3)), 'I': ((2, 0, 2, 6), (1, 6, 3, 6), (1, 0, 3, 0)), 'J': ((3.4, 6, 3.4, 1), (3.4, 1, 2, 0), (2, 0, .4, 1)), 'K': ((0, 0, 0, 6), (4, 6, 0, 2.6), (1.4, 3.8, 4, 0)), 'L': ((0, 6, 0, 0), (0, 0, 3.8, 0)),
 'M': ((0, 0, 0, 6), (0, 6, 2, 2.6), (2, 2.6, 4, 6), (4, 6, 4, 0)), 'N': ((0, 0, 0, 6), (0, 6, 4, 0), (4, 0, 4, 6)), 'O': ((2, 6, .3, 4.6), (.3, 4.6, .3, 1.4), (.3, 1.4, 2, 0), (2, 0, 3.7, 1.4), (3.7, 1.4, 3.7, 4.6), (3.7, 4.6, 2, 6)), 'P': ((0, 0, 0, 6), (0, 6, 3.8, 5.4), (3.8, 5.4, 3.8, 3.6), (3.8, 3.6, 0, 3)),
 'Q': ((2, 6, .3, 4.6), (.3, 4.6, .3, 1.4), (.3, 1.4, 2, 0), (2, 0, 3.7, 1.4), (3.7, 1.4, 3.7, 4.6), (3.7, 4.6, 2, 6), (2.4, 1.6, 4.2, -.4)), 'R': ((0, 0, 0, 6), (0, 6, 3.8, 5.4), (3.8, 5.4, 3.8, 3.6), (3.8, 3.6, 0, 3), (1.4, 3, 4, 0)), 'S': ((3.8, 5.2, 2, 6), (2, 6, .2, 4.8), (.2, 4.8, 1, 3.4), (1, 3.4, 3.4, 2.6), (3.4, 2.6, 3.8, 1), (3.8, 1, 2, 0), (2, 0, 0, .9)),
 'T': ((0, 6, 4, 6), (2, 6, 2, 0)), 'U': ((0, 6, 0, 1.2), (0, 1.2, 2, 0), (2, 0, 4, 1.2), (4, 1.2, 4, 6)), 'V': ((0, 6, 2, 0), (2, 0, 4, 6)), 'W': ((0, 6, 1, 0), (1, 0, 2, 3.8), (2, 3.8, 3, 0), (3, 0, 4, 6)), 'X': ((0, 0, 4, 6), (0, 6, 4, 0)), 'Y': ((0, 6, 2, 3), (4, 6, 2, 3), (2, 3, 2, 0)), 'Z': ((0, 6, 4, 6), (4, 6, 0, 0), (0, 0, 4, 0)),
 '.': ((1.4, 0, 2, 0),), "'": ((2, 6, 1.8, 4.6),), '(': ((3, 6.4, 1.6, 4.4), (1.6, 4.4, 1.6, 1.4), (1.6, 1.4, 3, -.5)), ')': ((1, 6.4, 2.4, 4.4), (2.4, 4.4, 2.4, 1.4), (2.4, 1.4, 1, -.5)),
}


def lettering(m, text, x, y, z, h=.0062, col=(.12, .14, .30, 1), sw=.0011, adv=.98, seed=0, wob=.10, strike=False):
    """block letters written by hand on a page lying in the frame's xy plane, their foot on y. Returns where the line ends."""
    rnd = random.Random(seed); k = h / 6; x0 = x
    for ch in text.upper():
        if ch == ' ': x += h * .62; continue
        dy, sl = rnd.uniform(-.04, .04) * h, rnd.uniform(.02, .10)
        for a, b, c, d in _S.get(ch, ()):
            p, q = (x + (a + b * sl + rnd.uniform(-wob, wob)) * k * .92, y + dy + b * k), (x + (c + d * sl + rnd.uniform(-wob, wob)) * k * .92, y + dy + d * k); L = math.hypot(q[0] - p[0], q[1] - p[1]) or 1; nx, ny = -(q[1] - p[1]) / L * sw / 2, (q[0] - p[0]) / L * sw / 2
            ex, ey = (q[0] - p[0]) / L * sw * .4, (q[1] - p[1]) / L * sw * .4; mark(m, [(p[0] - ex + nx, p[1] - ey + ny), (p[0] - ex - nx, p[1] - ey - ny), (q[0] + ex - nx, q[1] + ey - ny), (q[0] + ex + nx, q[1] + ey + ny)], z, col)
        x += h * (.36 if ch in ".'()" else .74) * adv
    if strike: mark(m, [(x0 - .002, y + h * .34), (x + .001, y + h * .52), (x + .001, y + h * .52 + sw * 1.2), (x0 - .002, y + h * .34 + sw * 1.2)], z + .0003, col)
    return x
