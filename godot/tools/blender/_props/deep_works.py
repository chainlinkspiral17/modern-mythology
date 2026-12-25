# _props/deep_works.py
# ════════════════════════════════════════════════════════════════
# WORKS KIT (draft 1, 2026-12-24): vehicles, machines and building-site
# things with real parts, for the sets the painted backgrounds stand on.
# The painter sees a pale clay picture of the shapes only (hold.py), so a
# van has to be a van by its silhouette, gaps, arches and glass alone.
#
#   Shape            one mesh made of many solids, each wound outward by its
#                    own signed volume, a colour a face; frames nest (at())
#   body()           a car, van or pickup cab: two sides with cut arches and
#                    windows, one strip wrapped nose to tail over the top
#   van, car, pickup
#   excavator, dozer, skid_steer, dump_truck
#   site_trailer, toilet, light_tower, generator, dumpster
#   pipes, formwork, rebar, pallet, barrel, cone, sawhorse, spool
#   screen_fence, gate, chain_link, silt_fence, sign_board
#
# Every function takes its place on the ground as (x, y, z) and a yaw in
# DEGREES (0 = nose or front to +x, turning left), and names its meshes
# NAME, NAME_Glass, ... Units metres, Blender Z-up.
# Next draft: doors that open, a crane, tyre tread, hoses that sag.
# ════════════════════════════════════════════════════════════════
import math
import random
from contextlib import contextmanager
try:
    import bpy   # type: ignore
    from mathutils import Matrix, Vector   # type: ignore
    from mathutils.geometry import delaunay_2d_cdt   # type: ignore
except ImportError:
    bpy = None

WHITE = (0.93, 0.93, 0.91, 1.0)
CREAM = (0.86, 0.83, 0.74, 1.0)
BLACK = (0.09, 0.09, 0.10, 1.0)
RUBBER = (0.13, 0.13, 0.14, 1.0)
DARK = (0.20, 0.20, 0.22, 1.0)
GREY = (0.46, 0.47, 0.49, 1.0)
STEEL = (0.64, 0.66, 0.68, 1.0)
CHROME = (0.78, 0.80, 0.82, 1.0)
YELLOW = (0.93, 0.68, 0.13, 1.0)
AMBER = (0.95, 0.60, 0.20, 1.0)
RED = (0.74, 0.15, 0.12, 1.0)
BLUE = (0.16, 0.33, 0.58, 1.0)
ORANGE = (0.93, 0.44, 0.13, 1.0)
WOOD = (0.62, 0.48, 0.33, 1.0)
PLY = (0.74, 0.60, 0.40, 1.0)
RUST = (0.48, 0.28, 0.18, 1.0)
SCREEN = (0.17, 0.40, 0.25, 1.0)
GLASS = (0.40, 0.50, 0.55, 0.34)
LENS = (0.88, 0.90, 0.88, 1.0)
EARTH = (0.55, 0.38, 0.27, 1.0)


def shade(c, k):
    return (min(1.0, c[0] * k), min(1.0, c[1] * k), min(1.0, c[2] * k), c[3])


def lerp(a, b, t):
    return a + (b - a) * t


def curve(pts, x):
    """a smooth line through (x, y) points, flat past its ends"""
    if x <= pts[0][0]: return pts[0][1]
    if x >= pts[-1][0]: return pts[-1][1]
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        if x <= x1:
            h = x1 - x0; t = (x - x0) / h
            d = (y1 - y0) / h
            m0 = 0.5 * (d + (y0 - pts[i - 1][1]) / (x0 - pts[i - 1][0])) if i else d
            m1 = 0.5 * (d + (pts[i + 2][1] - y1) / (pts[i + 2][0] - x1)) if i + 2 < len(pts) else d
            if (y0 - pts[i - 1][1] if i else d) * d <= 0: m0 = 0.0
            if i + 2 < len(pts) and (pts[i + 2][1] - y1) * d <= 0: m1 = 0.0
            return ((2 * t ** 3 - 3 * t * t + 1) * y0 + (t ** 3 - 2 * t * t + t) * h * m0 + (3 * t * t - 2 * t ** 3) * y1 + (t ** 3 - t * t) * h * m1)
    return pts[-1][1]


def fillet(pts, r, n=4, closed=False):
    """round the corners of a 2D line: r is one radius or one a point"""
    out = []; N = len(pts)
    for i, p in enumerate(pts):
        R = r[i] if isinstance(r, (list, tuple)) else r
        if R <= 0 or (not closed and i in (0, N - 1)): out.append(p); continue
        a, b = pts[i - 1], pts[(i + 1) % N]
        u = (a[0] - p[0], a[1] - p[1]); v = (b[0] - p[0], b[1] - p[1]); lu, lv = math.hypot(*u), math.hypot(*v)
        k = min(R, .48 * lu, .48 * lv); A = (p[0] + u[0] / lu * k, p[1] + u[1] / lu * k); B = (p[0] + v[0] / lv * k, p[1] + v[1] / lv * k)
        for j in range(n + 1):
            t = j / n; out.append(((1 - t) ** 2 * A[0] + 2 * t * (1 - t) * p[0] + t * t * B[0], (1 - t) ** 2 * A[1] + 2 * t * (1 - t) * p[1] + t * t * B[1]))
    return out


def dense(pts, step, closed=True):
    out = []; N = len(pts)
    for i in range(N if closed else N - 1):
        a, b = pts[i], pts[(i + 1) % N]; L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(math.ceil(L / step - 1e-6)))
        out += [(lerp(a[0], b[0], k / n), lerp(a[1], b[1], k / n)) for k in range(n)]
    return out if closed else out + [pts[-1]]


def inside(p, poly):
    x, y = p; c = False; j = len(poly) - 1
    for i in range(len(poly)):
        (xi, yi), (xj, yj) = poly[i], poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi: c = not c
        j = i
    return c


def _far(p, poly, d):
    for i in range(len(poly)):
        (ax, ay), (bx, by) = poly[i - 1], poly[i]; L = (bx - ax) ** 2 + (by - ay) ** 2 or 1e-9
        t = max(0., min(1., ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / L))
        if (ax + t * (bx - ax) - p[0]) ** 2 + (ay + t * (by - ay) - p[1]) ** 2 < d * d: return False
    return True


class Shape:
    """many solids in one mesh. Frames: with s.at((x, y, z), yaw, pitch, roll): ... (degrees; roll about x, pitch about y, yaw about z)"""
    def __init__(self, name, angle=34.0):
        self.name, self.v, self.f, self.c, self.angle = name, [], [], [], angle
        self.M = [Matrix.Identity(4)]

    @contextmanager
    def at(self, p=(0, 0, 0), yaw=0., pitch=0., roll=0., k=(1, 1, 1)):
        m = Matrix.Translation(Vector(p)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(pitch), 4, 'Y') @ Matrix.Rotation(math.radians(roll), 4, 'X') @ Matrix.Diagonal((k[0], k[1], k[2], 1.0))
        self.M.append(self.M[-1] @ m)
        try: yield self
        finally: self.M.pop()

    def add(self, verts, faces, col, closed=True):
        """one solid, or a sheet (closed=False: wound as given). col: one colour, or one a face"""
        cols = col if isinstance(col, list) else [col] * len(faces)
        if closed:
            vol = 0.0
            for f in faces:
                a = verts[f[0]]
                for i in range(1, len(f) - 1):
                    b, c = verts[f[i]], verts[f[i + 1]]
                    vol += a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])
            if vol < 0: faces = [f[::-1] for f in faces]
        M = self.M[-1]
        if M.determinant() < 0: faces = [f[::-1] for f in faces]
        n = len(self.v); self.v += [tuple(M @ Vector(p)) for p in verts]; self.f += [[i + n for i in f] for f in faces]; self.c += cols

    # ── plain solids ──
    def box(self, c, s, col, yaw=0., pitch=0., roll=0., ch=None):
        """ch: how far the edges are cut back; by itself 6 % of the thinnest side, 3 cm at most"""
        h = [abs(x) / 2 for x in s]; ch = min(.03, .12 * min(h)) if ch is None else min(ch, .45 * min(h))
        with self.at(c, yaw, pitch, roll):
            if ch < .003:
                v = [(i * h[0], j * h[1], k * h[2]) for k in (-1, 1) for j in (-1, 1) for i in (-1, 1)]
                self.add(v, [[0, 2, 3, 1], [4, 5, 7, 6], [0, 1, 5, 4], [2, 6, 7, 3], [0, 4, 6, 2], [1, 3, 7, 5]], col); return
            a, b, d = h; n = ch; v = []; ix = {}
            for i in (-1, 1):
                for j in (-1, 1):
                    for k in (-1, 1):
                        ix[i, j, k, 0] = len(v); v.append((i * a, j * (b - n), k * (d - n)))
                        ix[i, j, k, 1] = len(v); v.append((i * (a - n), j * b, k * (d - n)))
                        ix[i, j, k, 2] = len(v); v.append((i * (a - n), j * (b - n), k * d))
            F = []
            for i in (-1, 1): F.append(([ix[i, -1, -1, 0], ix[i, 1, -1, 0], ix[i, 1, 1, 0], ix[i, -1, 1, 0]], (i, 0, 0)))
            for j in (-1, 1): F.append(([ix[-1, j, -1, 1], ix[1, j, -1, 1], ix[1, j, 1, 1], ix[-1, j, 1, 1]], (0, j, 0)))
            for k in (-1, 1): F.append(([ix[-1, -1, k, 2], ix[1, -1, k, 2], ix[1, 1, k, 2], ix[-1, 1, k, 2]], (0, 0, k)))
            for i in (-1, 1):
                for j in (-1, 1):
                    F.append(([ix[i, j, -1, 0], ix[i, j, 1, 0], ix[i, j, 1, 1], ix[i, j, -1, 1]], (i, j, 0)))
                    F.append(([ix[i, -1, j, 0], ix[i, 1, j, 0], ix[i, 1, j, 2], ix[i, -1, j, 2]], (i, 0, j)))
                    F.append(([ix[-1, i, j, 1], ix[1, i, j, 1], ix[1, i, j, 2], ix[-1, i, j, 2]], (0, i, j)))
                    for k in (-1, 1): F.append(([ix[i, j, k, 0], ix[i, j, k, 1], ix[i, j, k, 2]], (i, j, k)))
            out = []
            for f, w in F:
                p, q, r = (Vector(v[g]) for g in f[:3]); out.append(f if (q - p).cross(r - p).dot(Vector(w)) > 0 else f[::-1])
            self.add(v, out, col, closed=False)

    def bar(self, a, b, w, t, col, up=(0, 0, 1)):
        """a square bar from a to b, w wide and t thick (t along up)"""
        A, B = Vector(a), Vector(b); d = (B - A).normalized(); u = Vector(up); u = Vector((1, 0, 0)) if abs(d.dot(u)) > .98 else u; s = d.cross(u).normalized(); u = s.cross(d)
        v = [tuple(P + s * i * w / 2 + u * j * t / 2) for P in (A, B) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.add(v, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], col)

    def tube(self, path, r, col, n=8, loop=False):
        """a pipe along a path; r one radius or one a point; loop joins its ends"""
        P = [Vector(p) for p in path]; N = len(P); v = []; f = []; R = r if isinstance(r, (list, tuple)) else [r] * N; u = None
        for i, p in enumerate(P):
            t = ((P[(i + 1) % N] - P[i - 1]) if loop else (P[min(i + 1, N - 1)] - P[max(i - 1, 0)])).normalized()
            if u is None: a = Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0)); u = t.cross(a).normalized()
            else: u = (u - t * u.dot(t)); u = u.normalized() if u.length > 1e-6 else t.orthogonal().normalized()
            w = t.cross(u); v += [tuple(p + (u * math.cos(2 * math.pi * k / n) + w * math.sin(2 * math.pi * k / n)) * R[i]) for k in range(n)]
        for i in range(N if loop else N - 1):
            for k in range(n): a, b = i * n, ((i + 1) % N) * n; f.append([a + k, a + (k + 1) % n, b + (k + 1) % n, b + k])
        if not loop: f += [list(range(n))[::-1], list(range((N - 1) * n, N * n))]
        self.add(v, f, col)

    def rod(self, a, b, r, col, n=8, r2=None): self.tube([a, b], [r, r if r2 is None else r2], col, n)

    def prism(self, poly, w, col, axis='y', c=(0, 0, 0)):
        """a 2D outline w thick. axis y: (u, v) = (x, z); axis x: (y, z); axis z: (x, y)"""
        pt = {'y': lambda u, v, h: (c[0] + u, c[1] + h, c[2] + v), 'x': lambda u, v, h: (c[0] + h, c[1] + u, c[2] + v), 'z': lambda u, v, h: (c[0] + u, c[1] + v, c[2] + h)}[axis]; n = len(poly)
        self.add([pt(u, v, -w / 2) for u, v in poly] + [pt(u, v, w / 2) for u, v in poly], [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], col)

    def lathe(self, prof, col, n=20, axis='z', c=(0, 0, 0), loop=False):
        """(radius, along) points turned round an axis; col one colour or one a band"""
        pt = {'z': lambda a, b, h: (c[0] + a, c[1] + b, c[2] + h), 'y': lambda a, b, h: (c[0] + b, c[1] + h, c[2] + a), 'x': lambda a, b, h: (c[0] + h, c[1] + a, c[2] + b)}[axis]; v = []; R = []; f = []; C = []; cols = col if isinstance(col, list) else [col] * len(prof)
        for r, h in prof:
            if r < 1e-6: R.append([len(v)]); v.append(pt(0, 0, h))
            else: R.append(list(range(len(v), len(v) + n))); v += [pt(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), h) for k in range(n)]
        for i in range(len(R) if loop else len(R) - 1):
            a, b = R[i], R[(i + 1) % len(R)]
            for k in range(n):
                q = (k + 1) % n; g = [a[0], b[q], b[k]] if len(a) == 1 else [a[k], a[q], b[0]] if len(b) == 1 else [a[k], a[q], b[q], b[k]]
                if len(a) > 1 or len(b) > 1: f.append(g); C.append(cols[min(i, len(cols) - 1)])
        if not loop:
            if len(R[0]) > 1: f.append(R[0][::-1]); C.append(cols[0])
            if len(R[-1]) > 1: f.append(R[-1]); C.append(cols[-1])
        self.add(v, f, C)

    def loft(self, rings, col, caps=True):
        """rings of the same number of points, joined one to the next"""
        n = len(rings[0]); v = [p for r in rings for p in r]; f = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(rings) - 1) for k in range(n)]
        if caps: f += [list(range(n))[::-1], list(range((len(rings) - 1) * n, len(rings) * n))]
        self.add(v, f, col, closed=caps)

    # ── cut and bent sheets ──
    def panel(self, outline, F, t, col, holes=(), step=.2, out=None, lift=0., paint=None, grid=True):
        """a sheet of thickness t cut to a 2D outline with holes, bent by F(u, v) -> (x, y, z). out(p) or a vector says which side is
        outside; the sheet's outer face lies `lift` off F, the thickness goes in. t = 0: one skin only (glass). paint(u, v) -> colour or None"""
        O = dense(outline, step); H = [dense(h, step) for h in holes]; P = []; E = []
        for L in [O] + H: n = len(P); P += L; E += [(n + i, n + (i + 1) % len(L)) for i in range(len(L))]
        if grid:
            xs, ys = [p[0] for p in O], [p[1] for p in O]; nx, ny = int((max(xs) - min(xs)) / step), int((max(ys) - min(ys)) / step)
            for i in range(1, nx + 1):
                for j in range(1, ny + 1):
                    p = (min(xs) + (max(xs) - min(xs)) * i / (nx + 1), min(ys) + (max(ys) - min(ys)) * j / (ny + 1))
                    if inside(p, O) and _far(p, O, step * .45) and all(not inside(p, h) and _far(p, h, step * .45) for h in H): P.append(p)
        V, _, T = delaunay_2d_cdt([Vector(p) for p in P], E, [], 0, 1e-5)[:3]; V = [(p.x, p.y) for p in V]
        T = [list(f) for f in T]; T = [f for f in T if inside((sum(V[i][0] for i in f) / 3, sum(V[i][1] for i in f) / 3), O) and not any(inside((sum(V[i][0] for i in f) / 3, sum(V[i][1] for i in f) / 3), h) for h in H)]
        used = sorted({i for f in T for i in f}); m = {i: k for k, i in enumerate(used)}; V = [V[i] for i in used]; T = [[m[i] for i in f] for f in T]; e = 1e-3; A, B = [], []; turn = None
        for u, w in V:
            p = Vector(F(u, w)); du = Vector(F(u + e, w)) - Vector(F(u - e, w)); dw = Vector(F(u, w + e)) - Vector(F(u, w - e)); N = du.cross(dw); N = N.normalized() if N.length > 1e-12 else Vector((0, 0, 1)); g = out(p) if callable(out) else out
            if g is not None and N.dot(Vector(g)) < 0: N = -N; turn = True
            A.append(tuple(p + N * lift)); B.append(tuple(p + N * (lift - t)))
        cols = [(paint(sum(V[i][0] for i in f) / 3, sum(V[i][1] for i in f) / 3) if paint else None) or col for f in T]
        if turn: T = [f[::-1] for f in T]
        if t <= 0: self.add(A, T, cols, closed=False); return
        n = len(A); edge = {}
        for f in T:
            for i in range(3): a, b = f[i], f[(i + 1) % 3]; edge[(a, b)] = f
        rim = [(a, b) for (a, b) in edge if (b, a) not in edge]
        self.add(A + B, T + [[i + n for i in f[::-1]] for f in T] + [[b, a, a + n, b + n] for a, b in rim], cols + cols + [col] * len(rim))

    def ribbon(self, path, w, F, col, lift=.004, t=.02, out=None):
        """a strip of width w along a 2D path on the bent surface F: a gap, a trim, a line of paint"""
        N = len(path); L, R = [], []
        for i, p in enumerate(path):
            a, b = path[max(i - 1, 0)], path[min(i + 1, N - 1)]; d = (b[0] - a[0], b[1] - a[1]); k = math.hypot(*d) or 1.; n = (-d[1] / k * w / 2, d[0] / k * w / 2); L.append((p[0] + n[0], p[1] + n[1])); R.append((p[0] - n[0], p[1] - n[1]))
        e = 1e-3; ring = []
        for l, r in zip(L, R):
            q = []
            for u, v in (l, r):
                p = Vector(F(u, v)); du = Vector(F(u + e, v)) - Vector(F(u - e, v)); dv = Vector(F(u, v + e)) - Vector(F(u, v - e)); M = du.cross(dv).normalized(); g = out(p) if callable(out) else out
                if g is not None and M.dot(Vector(g)) < 0: M = -M
                q.append((p + M * lift, p + M * (lift - t)))
            ring.append([tuple(q[0][0]), tuple(q[1][0]), tuple(q[1][1]), tuple(q[0][1])])
        self.loft(ring, col)

    def cloth(self, fn, nu, nv, t, col, paint=None):
        """a hanging or lying sheet: fn(i / nu, j / nv) -> point, t thick; the thickness goes to the right of u x v"""
        A = [[Vector(fn(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]; n = (nu + 1) * (nv + 1); T, U = [], []
        for i in range(nu + 1):
            for j in range(nv + 1):
                a = A[min(i + 1, nu)][j] - A[max(i - 1, 0)][j]; b = A[i][min(j + 1, nv)] - A[i][max(j - 1, 0)]; N = a.cross(b); N = N.normalized() if N.length > 1e-9 else Vector((0, 0, 1)); T.append(tuple(A[i][j])); U.append(tuple(A[i][j] - N * t))
        q = lambda i, j: i * (nv + 1) + j; f, c = [], []
        for i in range(nu):
            for j in range(nv): f.append([q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)]); f.append([n + q(i, j + 1), n + q(i + 1, j + 1), n + q(i + 1, j), n + q(i, j)]); k = (paint((i + .5) / nu, (j + .5) / nv) if paint else None) or col; c += [k, k]
        for i in range(nu): f += [[q(i + 1, 0), q(i, 0), n + q(i, 0), n + q(i + 1, 0)], [q(i, nv), q(i + 1, nv), n + q(i + 1, nv), n + q(i, nv)]]; c += [col, col]
        for j in range(nv): f += [[q(0, j), q(0, j + 1), n + q(0, j + 1), n + q(0, j)], [q(nu, j + 1), q(nu, j), n + q(nu, j), n + q(nu, j + 1)]]; c += [col, col]
        self.add(T + U, f, c)

    def lump(self, c, r, col, k=1., noise=.2, seed=0, n=10, m=6, floor=None, rough=0.):
        """a rounded rough body: a sack, a heap, a stone. floor: nothing goes under it. rough: every point its own way (leaves)"""
        g = random.Random(seed); w = [(g.uniform(1, 3.4), g.uniform(1, 3.4), g.uniform(0, 6.3), g.uniform(.4, 1)) for _ in range(4)]; v = []
        def p(a, b):
            d = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))); q = 1 + noise * sum(s * math.sin(x * d.x * 2 + y * d.y * 2 + z + 2.1 * d.z) for x, y, z, s in w) / 2.2 + (g.uniform(-rough, rough) if rough else 0)
            o = (c[0] + d.x * r * q, c[1] + d.y * r * q, c[2] + d.z * r * k * q); return o if floor is None else (o[0], o[1], max(o[2], floor))
        v = [p(0, -math.pi / 2)] + [p(2 * math.pi * i / n, -math.pi / 2 + math.pi * j / m) for j in range(1, m) for i in range(n)] + [p(0, math.pi / 2)]; f = [[0, 1 + (i + 1) % n, 1 + i] for i in range(n)]
        for j in range(m - 2): f += [[1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j + 1) * n + (i + 1) % n, 1 + (j + 1) * n + i] for i in range(n)]
        e = len(v) - 1; f += [[e, 1 + (m - 2) * n + i, 1 + (m - 2) * n + (i + 1) % n] for i in range(n)]; self.add(v, f, col)

    def wheel(self, c, r, w, hub=STEEL, out=1, n=22, tyre=RUBBER, lug=0):
        """a tyre and its rim, axle along y, the dished face to +y (out=1) or -y"""
        k = r * .62; h = w / 2
        self.lathe([(k * .96, -h * .86), (r * .86, -h), (r * .97, -h * .82), (r, -h * .5), (r, h * .5), (r * .97, h * .82), (r * .86, h), (k * .96, h * .86)], tyre, n, 'y', c, loop=True)
        self.lathe([(0, -.55 * h), (k, -.55 * h), (k, .80 * h), (k * .88, .80 * h), (k * .80, .30 * h), (k * .42, .52 * h), (k * .34, .74 * h), (0, .78 * h)] if out > 0 else [(0, -.78 * h), (k * .34, -.74 * h), (k * .42, -.52 * h), (k * .80, -.30 * h), (k * .88, -.80 * h), (k, -.80 * h), (k, .55 * h), (0, .55 * h)], hub, n, 'y', c)
        for i in range(8 if n > 14 else 0):
            a = 2 * math.pi * i / 8; self.rod((c[0] + k * .62 * math.sin(a), c[1] + out * .36 * h, c[2] + k * .62 * math.cos(a)), (c[0] + k * .62 * math.sin(a), c[1] + out * .46 * h, c[2] + k * .62 * math.cos(a)), k * .115, BLACK, 6)
        for i in range(lug):
            a = 2 * math.pi * i / lug
            with self.at(c, pitch=math.degrees(a)): self.box((0, w * .22 * (1 if i % 2 else -1), r + .01), (r * .16, w * .52, .06), tyre, yaw=22 if i % 2 else -22, ch=0)

    def emit(self, parent=None):
        """writes the mesh; returns the object"""
        if bpy is None or not self.f: return None
        me = bpy.data.meshes.new(self.name + "_mesh"); me.from_pydata(self.v, [], self.f); me.update()
        if hasattr(me, "vertex_colors"): layer = me.vertex_colors.new(name="Col")
        else: layer = me.color_attributes.new("Col", 'BYTE_COLOR', 'CORNER')
        flat = []
        for p, c in zip(me.polygons, self.c): flat += list(c) * p.loop_total
        layer.data.foreach_set("color", flat)
        try: me.color_attributes.active_color_name = "Col"
        except Exception: pass
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        if hasattr(me, "use_auto_smooth"): me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(self.angle)
        elif hasattr(me, "set_sharp_from_angle"): me.set_sharp_from_angle(angle=math.radians(self.angle))
        o = bpy.data.objects.new(self.name, me); bpy.context.collection.objects.link(o); o["inward"] = 1      # every solid is wound already (geometry.turn_closed_meshes_outward leaves it)
        return o


# ════════════════════════════════════════════════════════════════
# CARS
# ════════════════════════════════════════════════════════════════
def arch(x, r, z0, zc, n=12):
    """a wheel arch in a sill line, from its front foot over to its back foot"""
    a0 = math.asin(max(-1, min(1, (z0 - zc) / r))); return [(x + r * math.cos(a), zc + r * math.sin(a)) for a in [lerp(a0, math.pi - a0, i / n) for i in range(n + 1)]]


class Body:
    """a car's skin. top: the (x, z) line from the nose's foot up over the roof to the tail's foot (corners rounded by the caller);
    sill: (x, z) from tail to nose along the bottom, arches cut in; wide: half width against z; nose: narrowing against x;
    crown: how far the middle of the top strip stands out from its edges, against the distance along it"""
    def __init__(self, s, g, top, sill, wide, nose, crown, t=.04, power=3.0):
        self.s, self.g, self.t, self.wide, self.nose, self.crown, self.pw = s, g, t, wide, nose, crown, power; self.top, self.sill = top, sill
        self.L = [0.]
        for a, b in zip(top, top[1:]): self.L.append(self.L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))

    def y(self, x, z): return curve(self.wide, z) * curve(self.nose, x)
    def side(self, k): return lambda x, z: (x, k * self.y(x, z), z)

    def on(self, d):
        d = max(0., min(self.L[-1], d))
        for i in range(len(self.L) - 1):
            if d <= self.L[i + 1]: t = (d - self.L[i]) / max(1e-9, self.L[i + 1] - self.L[i]); a, b = self.top[i], self.top[i + 1]; return lerp(a[0], b[0], t), lerp(a[1], b[1], t)
        return self.top[-1]

    def where(self, x, z):
        """the distance along the top line of its point nearest (x, z)"""
        return min((math.hypot(p[0] - x, p[1] - z), d) for d in [self.L[-1] * i / 800 for i in range(801)] for p in (self.on(d),))[1]

    def wrap(self, d, q):
        """the strip over the top: d along it, q from -1 (right) to 1 (left)"""
        x, z = self.on(d); a, b = self.on(d - .06), self.on(d + .06); n = (-(b[1] - a[1]), b[0] - a[0]); k = math.hypot(*n) or 1.; n = (-n[0] / k, -n[1] / k); y = self.y(x, z); c = curve(self.crown, d) * (1 - abs(q) ** self.pw)
        return (x + n[0] * c, q * y, z + n[1] * c)

    def up(self, p):
        return None

    def build(self, col, side_holes=(), top_holes=(), step=.16, paint=None, tpaint=None, inner=None):
        line = self.sill + self.top
        for k in (-1, 1):
            H = side_holes[0 if k < 0 else 1] if side_holes and isinstance(side_holes[0], (list, tuple)) and side_holes[0] and isinstance(side_holes[0][0], list) else side_holes
            self.s.panel(line, self.side(k), self.t, col, holes=H, step=step, out=(0, k, 0), paint=paint)
        W = 1.0; kq = .95; F = lambda u, v: self.wrap(u, v / kq); self.kq = kq
        cx = sum(p[0] for p in self.top) / len(self.top); cz = .7
        self.away = lambda p: (p[0] - cx, 0, p[2] - cz)
        self.F = F; self.s.panel([(0, -kq), (self.L[-1], -kq), (self.L[-1], kq), (0, kq)], F, self.t, col, holes=top_holes, step=step, out=self.away, paint=tpaint)

    def pane(self, hole, k=None, lift=-.018, col=GLASS): self.g.panel(hole, self.side(k) if k else self.F, 0, col, out=(0, k, 0) if k else self.away, lift=lift, step=.3)

    def seam(self, path, k=None, w=.016, col=BLACK, lift=.003, t=.012): self.s.ribbon(dense(path, .12, False), w, self.side(k) if k else self.F, col, lift=lift, t=t, out=(0, k, 0) if k else self.away)
    def plate(self, poly, col, k=None, lift=.010, t=.03, holes=()): self.s.panel(poly, self.side(k) if k else self.F, t, col, out=(0, k, 0) if k else self.away, lift=lift, step=.14, holes=holes)


def _seat(s, x, y, z, col=GREY, k=1.):
    """a front seat facing +x: cushion, back, headrest"""
    s.panel(fillet([(-.25, -.25), (.27, -.25), (.27, .25), (-.25, .25)], .08, 3, True), lambda u, v: (x + u, y + v, z + .42 - .03 * math.cos(u * 5) - .9 * v * v * .2), .16, col, step=.13, out=(0, 0, 1))
    with s.at((x - .20, y, z + .38), pitch=-14): s.panel(fillet([(-.25, 0), (.25, 0), (.22, .62), (-.22, .62)], .08, 3, True), lambda u, v: (.05 - .5 * u * u, u, v), .15, col, step=.13, out=(1, 0, 0)); s.box((-.02, 0, .74), (.10, .27, .19), col, ch=.04); s.rod((-.02, -.07, .58), (-.02, -.07, .70), .012, STEEL, 6); s.rod((-.02, .07, .58), (-.02, .07, .70), .012, STEEL, 6)
    s.box((x, y, z + .13), (.46, .40, .26), DARK); [s.box((x + .02, y + k * .13, z + .418), (.40, .016, .012), shade(col, .7), ch=0) for k in (-1, 1)]


def _wheel_in_hand(s, x, y, z, r=.19):
    with s.at((x, y, z), pitch=-62): s.tube([(r * math.cos(a), r * math.sin(a), 0) for a in [2 * math.pi * i / 18 for i in range(18)]], .017, BLACK, 7, loop=True); [s.bar((0, 0, -.02), (r * math.cos(a), r * math.sin(a), 0), .035, .018, BLACK) for a in (math.pi / 2, -math.pi / 2, math.pi)]; s.lathe([(0, .02), (.06, .015), (.065, -.03), (.03, -.05), (.03, -.32), (0, -.32)], BLACK, 12)


def _mirror(s, x, y, z, k, big=False, col=BLACK):
    """a door mirror on its two arms, k the side it stands on; the glass looks back"""
    h, w = (.34, .20) if big else (.15, .19)
    s.bar((x, y, z + h * .1), (x + .02, y + k * (.12 if big else .08), z + h * .3), .05, .035, col); s.bar((x, y, z + h * .55), (x + .02, y + k * (.12 if big else .08), z + h * .7), .05, .035, col)
    s.box((x + .02, y + k * (w / 2 + (.09 if big else .06)), z + h / 2), (.10, w, h), col, yaw=-k * 8, ch=.028); s.box((x - .034, y + k * (w / 2 + (.09 if big else .06)), z + h / 2), (.012, w * .82, h * .86), CHROME, yaw=-k * 8, ch=0)


def van(name, at, yaw=0., col=WHITE, band=BLUE, rack=True):
    """a full-size cargo van, 5.6 m: bonnet, raked windscreen, mirrors, a sliding door on the right, two doors behind, a cab with two
    seats, dash and wheel in front of a steel bulkhead; the band along its side stands where a firm's name would"""
    s, g = Shape(name), Shape(name + "_Glass"); f, r = 1.78, -1.62; R = .365
    with s.at(at, yaw), g.at(at, yaw):
        top = fillet([(2.62, .42), (2.70, .60), (2.66, 1.00), (2.42, 1.10), (1.86, 1.27), (1.04, 1.97), (.80, 2.01), (-2.55, 1.99), (-2.72, 1.86), (-2.76, .50), (-2.74, .44)], [0, .1, .10, .14, .05, .10, .2, .16, .12, .05, 0], 4)
        sill = [(-2.70, .42), (r - .58, .38)] + arch(r, .475, .37, R, 12)[::-1] + [(f - .60, .36)] + arch(f, .475, .37, R, 12)[::-1] + [(f + .60, .39)]
        b = Body(s, g, top, sill, [(.34, .955), (.60, .992), (1.05, 1.0), (1.28, .985), (1.60, .935), (1.88, .872), (2.02, .815)], [(-2.76, .972), (-2.4, 1.0), (1.8, 1.0), (2.3, .965), (2.70, .87)], [(0, .10), (.6, .12), (.85, .11), (1.4, .06), (1.95, .055), (2.9, .09), (3.6, .11), (6.0, .11), (6.6, .05), (8.2, .03)])
        win = [(.28, 1.31), (1.50, 1.31), (1.50, 1.36), (1.00, 1.83), (.28, 1.85)]; win = fillet(win, .05, 3, True)
        d0, d1 = b.where(1.86, 1.27), b.where(1.04, 1.97); ws = fillet([(d0 + .07, -.84), (d1 - .06, -.80), (d1 - .06, .80), (d0 + .07, .84)], .07, 3, True)
        n0, n1 = b.where(2.70, .74), b.where(2.655, .97); grille = fillet([(n0, -.47), (n1, -.47), (n1, .47), (n0, .47)], .04, 2, True)
        b.build(col, side_holes=[win], top_holes=[ws, grille])
        for k in (-1, 1): b.pane(win, k)
        b.pane(ws)
        # gaps: the bonnet, the cab doors, the sliding door and its rail (right), the back doors
        for k in (-1, 1):
            b.seam([(.17, 1.93), (.17, .46), (1.17, .46), (1.29, .74), (1.55, .98), (1.60, 1.25), (1.03, 1.90), (.17, 1.93)], k); b.plate(fillet([(.24, 1.09), (.42, 1.09), (.42, 1.14), (.24, 1.14)], .02, 2, True), BLACK, k, lift=.035, t=.045)
            b.seam([(.24, .80), (1.12, .80), (1.24, .90)], k, w=.022, col=shade(col, .84), lift=.007, t=.02); b.seam([(1.86, 1.06), (2.52, .92)], k, w=.020, col=shade(col, .84), lift=.007, t=.02); b.seam([(b.where(2.40, 1.11) - .0, k * .40), (d0 - .14, k * .52)], w=.026, col=shade(col, .84), lift=.008, t=.02)
            b.seam([(1.88, 1.20), (2.44, 1.03)], k); b.plate([(1.83, .98), (1.95, .98), (1.95, 1.03), (1.83, 1.03)], AMBER, k, lift=.012)
            for a in arch(f, .49, .37, R, 14), arch(r, .49, .37, R, 14): b.seam(a, k, w=.035, col=shade(col, .86), lift=.018, t=.03)
            b.seam([(-2.66, .62), (r - .60, .62)], k, w=.07, col=DARK, lift=.02, t=.03); b.seam([(r + .60, .62), (f - .62, .62)], k, w=.07, col=DARK, lift=.02, t=.03)
            b.plate(fillet([(-2.52, .93), (.08, .93), (.08, 1.24), (-2.52, 1.24)], .02, 2, True), band, k, lift=.009, t=.02)      # where the livery goes: a plain band
            for x0, x1 in ((-2.48, -1.20), (-1.06, .02)): p = fillet([(x0, 1.33), (x1, 1.33), (x1, 1.80), (x0, 1.80)], .07, 3, True); b.seam(p + [p[0]], k, w=.024, col=shade(col, .80), lift=.007, t=.02)
            b.plate(fillet([(-2.755, 1.05), (-2.60, 1.05), (-2.60, 1.62), (-2.755, 1.62)], .02, 2, True), RED, k, lift=.022, t=.05)
            s.tube([(x, k * (b.y(x, 1.985) + .012), z) for x, z in ((.90, 1.975), (.7, 2.0), (-2.5, 1.99), (-2.66, 1.93))], .017, shade(col, .85), 6)
        b.seam([(-1.12, 1.92), (-1.12, .46), (.09, .46), (.09, 1.92), (-1.12, 1.92)], -1); b.seam([(-2.62, 1.285), (-1.16, 1.285)], -1, w=.045, col=DARK); b.plate([(-.06, 1.02 + .06), (.04, 1.08), (.04, 1.24), (-.06, 1.24)], BLACK, -1, lift=.035, t=.045)
        b.plate(fillet([(-2.30, 1.02), (-2.10, 1.02), (-2.10, 1.20), (-2.30, 1.20)], .02, 2, True), shade(col, .9), 1, lift=.018, t=.02)
        b.seam([(b.where(2.42, 1.10) - .02, -.88), (b.where(2.42, 1.10) - .02, .88)], w=.018); e0, e1 = b.where(-2.72, 1.84), b.where(-2.76, .56)
        b.seam([(e0, 0), (e1, 0)], w=.02); [b.seam([(e0, .02 * k), (e0, k * .85), (e1, k * .85), (e1, 0)], w=.016) for k in (-1, 1)]; ez = lambda z: b.where(-2.745, z)
        for k in (-1, 1):
            p = fillet([(ez(1.74), k * .10), (ez(1.74), k * .72), (ez(1.12), k * .76), (ez(1.12), k * .10)], .06, 3, True); b.seam(p + [p[0]], w=.024, col=shade(col, .80), lift=.008, t=.02)
            for z in (.72, 1.60): s.box((-2.80, k * .80, z), (.05, .10, .07), shade(col, .8))
        s.box((-2.80, -.07, 1.02), (.06, .16, .06), BLACK); b.plate(fillet([(ez(.96), .16), (ez(.96), .62), (ez(.74), .62), (ez(.74), .16)], .02, 2, True), BLACK, lift=.012); b.plate([(ez(.93), .22), (ez(.93), .56), (ez(.77), .56), (ez(.77), .22)], CREAM, lift=.026, t=.02); s.box((-2.70, 0, 1.955), (.10, .34, .035), RED)
        # nose: the grille's bars, the lamps, the bumpers
        s.box((2.60, 0, .85), (.03, .98, .26), BLACK); [s.box((2.72 - .012 * i, 0, .775 + .05 * i), (.06, .92, .022), CHROME) for i in range(4)]; s.box((2.70, 0, .845), (.07, .16, .09), CHROME)
        for k in (-1, 1):
            q0, q1 = b.where(2.69, .715), b.where(2.65, .985); b.plate(fillet([(q0, k * .50), (q1, k * .50), (q1, k * .93), (q0, k * .93)], .03, 2, True), DARK, lift=.012, t=.05); b.plate(fillet([(q0 + .03, k * .53), (q1 - .025, k * .53), (q1 - .025, k * .80), (q0 + .03, k * .80)], .03, 2, True), LENS, lift=.034, t=.05); b.plate(fillet([(q0 + .03, k * .82), (q1 - .025, k * .82), (q1 - .025, k * .92), (q0 + .03, k * .92)], .02, 2, True), AMBER, lift=.030, t=.05)
        s.prism(fillet([(2.44, -.94), (2.76, -.80), (2.84, -.45), (2.86, 0), (2.84, .45), (2.76, .80), (2.44, .94), (2.40, .86), (2.60, .62), (2.60, -.62), (2.40, -.86)], .06, 2, True), .20, DARK, 'z', (0, 0, .56)); s.box((2.86, 0, .55), (.03, .34, .14), CREAM)
        s.box((-2.84, 0, .53), (.18, 1.86, .17), GREY, ch=.03); s.box((-2.86, 0, .625), (.20, 1.30, .025), BLACK, ch=0); [s.box((-2.70, k * .92, .53), (.24, .06, .17), GREY) for k in (-1, 1)]
        # under it
        s.box((-.05, 0, .39), (4.6, 1.20, .07), DARK, ch=0); [s.bar((-2.6, k * .42, .33), (2.4, k * .42, .33), .08, .12, BLACK) for k in (-1, 1)]; s.rod((r, -.8, R), (r, .8, R), .045, BLACK); s.rod((f, -.8, R), (f, .8, R), .04, BLACK); s.lump((r, 0, R), .15, BLACK, noise=.05); s.tube([(.4, -.3, .30), (-1.0, -.3, .29), (-2.5, -.55, .30), (-2.8, -.55, .30)], .03, RUST, 8); s.rod((-.3, .3, .30), (-.9, .3, .30), .10, RUST, 10)
        for x in (f, r):
            for k in (-1, 1): s.wheel((x, k * .855, R), R, .235, out=k); A = arch(x, .475, .36, R, 12); B = arch(x, .505, .36, R, 12); s.prism(A + B[::-1], .44, BLACK, 'y', (0, k * .73, 0)); s.box((x, k * .52, .60), (.95, .03, .52), BLACK, ch=0)
            for k in (-1, 1):
                if x == r: s.box((x - .50, k * .86, .27), (.025, .26, .24), BLACK, ch=0)
        # the cab: floor, bulkhead, dash, wheel, seats, the two mirrors and what lies about
        s.box((.92, 0, .52), (1.80, 1.76, .06), DARK, ch=0); s.panel([(-.80, .5), (.80, .5), (.90, .95), (.88, 1.28), (.80, 1.70), (.74, 1.90), (.40, 2.0), (-.40, 2.0), (-.74, 1.90), (-.80, 1.70), (-.88, 1.28), (-.90, .95)], lambda u, v: (.06, u, v), .04, GREY, step=.4, out=(1, 0, 0)); [s.box((.085, y, 1.2), (.03, .05, 1.3), shade(GREY, .8), ch=0) for y in (-.45, 0, .45)]
        _seat(s, .52, .44, .56); _seat(s, .52, -.44, .56); s.prism(fillet([(1.34, .72), (1.44, 1.10), (1.62, 1.19), (1.84, 1.19), (1.84, .60), (1.60, .60)], .05, 3, True), 1.72, DARK, 'y'); s.box((1.50, .44, 1.20), (.22, .40, .10), BLACK, ch=.03); s.box((1.402, 0, .985), (.03, .32, .19), BLACK, pitch=14.7); [s.lathe([(0, -.03), (.022, -.03), (.022, .0), (0, .0)], CHROME, 10, 'x', (1.385, y, .93)) for y in (-.11, .11)]; s.box((1.388, -.45, .925), (.022, .46, .21), GREY, pitch=14.7, ch=.01); s.box((1.372, -.45, 1.005), (.02, .10, .025), BLACK, pitch=14.7, ch=0); [s.box((1.428, y, 1.075), (.022, .14, .06), BLACK, pitch=14.7, ch=.008) for y in (-.72, -.24, .24, .72)]; [s.box((1.417, y, 1.06 + .018 * i), (.02, .12, .006), GREY, pitch=14.7, ch=0) for y in (-.72, -.24, .24, .72) for i in range(3)]
        _wheel_in_hand(s, 1.22, .44, 1.06); s.rod((1.44, .44, .98), (1.18, .44, 1.075), .03, BLACK); s.rod((1.36, .20, .92), (1.24, .08, 1.10), .014, BLACK, 6); s.box((.70, 0, .72), (.55, .26, .34), GREY, ch=.03); s.lathe([(0, 0), (.036, 0), (.044, .13), (0, .13)], WHITE, 10, 'z', (.86, .05, .89)); s.box((1.66, -.30, 1.21), (.22, .30, .03), PLY, yaw=12); s.box((1.13, 0, 1.80), (.03, .24, .07), BLACK); [s.box((1.00, k * .42, 1.915), (.17, .40, .025), CREAM, pitch=16) for k in (-1, 1)]
        for k in (-1, 1): s.panel(fillet([(.24, .60), (1.18, .60), (1.45, .95), (1.50, 1.28), (.24, 1.28)], .04, 2, True), lambda x, z, k=k: (x, k * (b.y(x, z) - .075), z), .04, GREY, step=.14, out=(0, -k, 0)); s.bar((.45, k * .87, 1.06), (1.05, k * .87, 1.10), .05, .06, BLACK); _mirror(s, 1.52, k * .975, 1.28, k, big=True); b.seam([(d0 + .10, k * .36 - .34), (d0 + .16, k * .36 + .30), (d0 + .20, k * .36 + .33)], w=.03, lift=.02, t=.025); b.seam([(d0 - .02, k * .36 - .34), (d0 + .11, k * .36 - .32)], w=.03, lift=.03, t=.04)
        if rack:                                       # the ladder rack the picture of the place has on it
            for x in (-2.3, -.95, .45): s.box((x, 0, 2.20), (.06, 1.62, .04), STEEL); [s.bar((x, k * .78, 2.01), (x, k * .76, 2.20), .05, .04, STEEL) for k in (-1, 1)]
            for k in (-1, 1): s.bar((-2.45, k * .72, 2.235), (.6, k * .72, 2.235), .045, .04, STEEL)
            for k in (.12, .50): s.bar((-2.75, k, 2.285), (.72, k, 2.285), .035, .07, AMBER)
            for i in range(11): s.rod((-2.6 + i * .32, .12, 2.285), (-2.6 + i * .32, .50, 2.285), .018, AMBER, 6)
            s.rod((-2.2, -.40, 2.27), (.55, -.40, 2.27), .055, CREAM, 10)
    return s.emit(), g.emit()


def car(name, at, yaw=0., col=(.45, .50, .56, 1.), kind='sedan', step=.16):
    """a parked car, 4.7 m: 'sedan', 'wagon' (an SUV) or 'old' (a long square saloon of the eighties). Seats and wheel inside. step: how fine its
    skin is cut (.16 near, .4 for one across the street: half the triangles)"""
    N = 22 if step < .2 else 14
    s, g = Shape(name), Shape(name + "_Glass"); K = {'sedan': (1.42, -1.38, .325, .92), 'wagon': (1.42, -1.38, .365, .94), 'old': (1.50, -1.42, .335, .93)}[kind]; f, r, R, hw = K
    if kind == 'sedan': T = [(2.24, .30), (2.32, .48), (2.26, .70), (1.92, .84), (1.02, .98), (.22, 1.40), (-.05, 1.44), (-.80, 1.42), (-1.62, 1.04), (-2.18, .99), (-2.32, .86), (-2.34, .46), (-2.26, .32)]; rr = [0, .1, .12, .2, .06, .16, .1, .2, .08, .10, .1, .1, 0]; belt, roof = .97, 1.44; W = [(.28, .86), (.50, .905), (.82, .895), (.98, .83), (1.25, .66), (1.44, .54)]
    elif kind == 'wagon': T = [(2.24, .36), (2.32, .55), (2.27, .88), (1.98, 1.00), (1.08, 1.14), (.40, 1.66), (.1, 1.71), (-1.75, 1.69), (-2.18, 1.12), (-2.28, .95), (-2.30, .50), (-2.22, .38)]; rr = [0, .1, .12, .15, .06, .14, .1, .14, .1, .1, .1, 0]; belt, roof = 1.13, 1.71; W = [(.32, .88), (.58, .925), (.98, .915), (1.14, .87), (1.45, .73), (1.70, .62)]
    else: T = [(2.42, .32), (2.46, .50), (2.44, .84), (2.36, .88), (.98, .98), (.42, 1.36), (.20, 1.40), (-.95, 1.39), (-1.38, 1.00), (-2.36, .94), (-2.42, .88), (-2.44, .46), (-2.38, .34)]; rr = [0, .04, .04, .06, .04, .08, .1, .08, .05, .06, .05, .04, 0]; belt, roof = .98, 1.40; W = [(.28, .87), (.45, .915), (.86, .915), (.97, .87), (1.2, .72), (1.40, .62)]
    with s.at(at, yaw), g.at(at, yaw):
        top = fillet(T, rr, 4); n, t = T[0][0], T[-1][0]; Z = R - .03; A = R + .085
        sill = [(t + .05, .30), (r - A - .12, .27)] + arch(r, A, .28, Z, 12)[::-1] + [(f - A - .12, .24)] + arch(f, A, .28, Z, 12)[::-1] + [(f + A + .12, .27)]
        cd = [(0, .10), (.5, .13), (1.0, .06), (2.0, .05), (2.4, .07), (3.2, .06), (4.4, .06), (5.3, .05), (6.2, .10), (7.2, .06)]; b = Body(s, g, top, sill, W, [(t - .1, .84), (t + .5, .985), (-.5, 1.), (.8, 1.), (n - .55, .97), (n + .1, .80)], cd)
        ct = [p for p in top]; C = next(p for p in T if p[1] > belt - .02 and p[0] > 0.3); a0, a1 = T[4], T[5]; z1 = roof - .10; ax = lambda z: lerp(a0[0], a1[0], (z - a0[1]) / (a1[1] - a0[1])) - .13; c0, c1 = (T[8], T[7]) if kind != 'wagon' else (T[8], T[7]); bx = lambda z: lerp(c0[0], c1[0], (z - c0[1]) / (c1[1] - c0[1])) + (.18 if kind != 'wagon' else .16)
        m = -.12; w1 = fillet([(m + .05, belt + .04), (ax(belt + .04), belt + .04), (ax(z1), z1), (m + .05, z1)], .04, 2, True); w2 = fillet([(m - .05, z1), (max(bx(z1), -1.0), z1), (max(bx(belt + .04), -1.02), belt + .04), (m - .05, belt + .04)], .04, 2, True); H = [w1, w2]
        if kind == 'wagon': H.append(fillet([(-1.12, z1), (bx(z1), z1), (bx(belt + .04), belt + .04), (-1.12, belt + .04)], .04, 2, True))
        d0, d1, e0, e1 = b.where(*a0), b.where(*a1), b.where(*c1), b.where(*c0); ws = fillet([(d0 + .05, -.82), (d1 - .04, -.80), (d1 - .04, .80), (d0 + .05, .82)], .06, 3, True); rw = fillet([(e0 + .05, -.76), (e1 - .05, -.78), (e1 - .05, .78), (e0 + .05, .76)], .06, 3, True); b.build(col, side_holes=H, top_holes=[ws, rw], step=step)
        for h in H: [b.pane(h, k) for k in (-1, 1)]
        b.pane(ws); b.pane(rw); q = lambda x, z: b.where(x, z)
        for k in (-1, 1):
            b.seam([(m, z1 + .03), (m, .34), (f - A - .16, .34), (f - A + .02, .62), (f - A + .06, belt - .03)], k); b.seam([(m, .34), (r + A + .10, .34), (r + A + .02, .62), (-1.04, belt - .02), (-1.04, z1)], k); [b.plate(fillet([(x, belt - .16), (x + .17, belt - .16), (x + .17, belt - .115), (x, belt - .115)], .015, 2, True), shade(col, .75), k, lift=.03, t=.04) for x in (m + .05, -1.00)]
            b.seam([(r - A - .3, .50), (r - A - .02, .50)], k, w=.05, col=shade(col, .7), lift=.012); b.seam([(r + A + .05, .50), (f - A - .05, .50)], k, w=.05, col=shade(col, .7), lift=.012); [b.seam(arch(x, A + .012, .28, Z, 12), k, w=.028, col=shade(col, .8), lift=.012, t=.02) for x in (f, r)]; _mirror(s, ax(belt) - .02, k * (b.y(.9, belt) + .0), belt + .02, k, col=col)
        lo, hi = (.58, .72) if kind != 'wagon' else (.70, .88); n0, n1 = q(n + .07, lo), q(n + .04, hi)
        for k in (-1, 1): b.plate(fillet([(n0, k * .46), (n1, k * .46), (n1, k * .92), (n0, k * .92)], .03, 2, True), LENS, lift=.014, t=.04); b.plate(fillet([(q(t - .05, hi + .10), k * .50), (q(t - .06, hi + .10), k * .93), (q(t - .07, lo + .05), k * .93), (q(t - .07, lo + .05), k * .50)], .02, 2, True), RED, lift=.014, t=.04)
        b.plate(fillet([(n0, -.40), (n1, -.40), (n1, .40), (n0, .40)], .03, 2, True), BLACK, lift=.010); [b.seam([(lerp(n0, n1, i), -.38), (lerp(n0, n1, i), .38)], w=.018, col=CHROME, lift=.022) for i in (.25, .5, .75)]; b.seam([(q(*T[3]), -.85), (q(*T[3]), .85)], w=.014) if kind != 'old' else None; b.plate([(q(t - .07, lo + .02), -.18), (q(t - .07, lo + .02), .18), (q(t - .07, lo - .12), .18), (q(t - .07, lo - .12), -.18)], CREAM, lift=.016)
        bz = .43 if kind != 'wagon' else .53
        for x in (n, t): u0, u1 = sorted((q(x, bz - .09), q(x, bz + .09))); b.plate(fillet([(u0, -.94), (u1, -.94), (u1, .94), (u0, .94)], .02, 2, True), CHROME if kind == 'old' else shade(col, .82), lift=.055, t=.09)
        s.box((0, 0, .29), (3.6, 1.2, .08), BLACK, ch=0)
        for x in (f, r):
            for k in (-1, 1): s.wheel((x, k * (hw - .125), R), R, .20, out=k, n=N); s.prism(arch(x, A, .27, Z, 10) + arch(x, A + .03, .27, Z, 10)[::-1], .34, BLACK, 'y', (0, k * .70, 0)); s.box((x, k * .55, .52), (.8, .03, .44), BLACK, ch=0)
        s.box((-.1, 0, .36), (2.5, 1.5, .05), DARK, ch=0); fl = .27 if kind != 'wagon' else .42; [_seat(s, .20, k * .37, fl) if N > 14 else s.box((.02, k * .37, fl + .56), (.18, .46, .80), GREY, pitch=-12, ch=.05) for k in (-1, 1)]; s.box((-.78, 0, fl + .32), (.50, 1.16, .24), GREY, ch=.05); s.box((-1.02, 0, fl + .66), (.16, 1.16, .56), GREY, pitch=-16, ch=.05); s.prism(fillet([(.72, .60), (.78, belt - .08), (.98, belt), (1.25, belt - .03), (1.25, .55)], .04, 2, True), 1.36, DARK, 'y'); _wheel_in_hand(s, .60, .37, belt - .02, .18); s.box((a1[0] - .02, 0, roof - .12), (.03, .22, .06), BLACK)
    return s.emit(), g.emit()


def pickup(name, at, yaw=0., col=(.36, .16, .14, 1.), load=True):
    """a regular pickup, 5.5 m, its bed open: a tool box behind the cab, a tailgate, a few things in the bed"""
    s, g = Shape(name), Shape(name + "_Glass"); f, r, R = 1.72, -1.62, .385; A = .485; Z = .36
    with s.at(at, yaw), g.at(at, yaw):
        T = [(2.62, .46), (2.70, .62), (2.68, 1.04), (2.56, 1.12), (1.40, 1.20), (.82, 1.74), (.62, 1.78), (-.38, 1.77), (-.52, 1.70), (-.56, 1.10), (-.56, .50)]; top = fillet(T, [0, .06, .06, .08, .05, .10, .1, .10, .06, .02, 0], 4); sill = [(-.56, .42), (f - A - .12, .40)] + arch(f, A, .40, Z, 12)[::-1] + [(f + A + .10, .42)]
        b = Body(s, g, top, sill, [(.38, .92), (.62, .97), (1.10, .965), (1.22, .93), (1.5, .80), (1.76, .69)], [(-.56, 1.), (1.4, 1.), (2.2, .98), (2.72, .92)], [(0, .06), (.6, .07), (.9, .05), (1.8, .05), (2.1, .06), (3.0, .06), (4.2, .02), (5.5, .0)])
        w = fillet([(-.36, 1.25), (1.12, 1.25), (.72, 1.64), (-.36, 1.64)], .05, 3, True); d0, d1 = b.where(1.40, 1.20), b.where(.82, 1.74); ws = fillet([(d0 + .06, -.83), (d1 - .05, -.80), (d1 - .05, .80), (d0 + .06, .83)], .06, 3, True); e0, e1 = b.where(-.54, 1.62), b.where(-.555, 1.28); rw = fillet([(e0, -.72), (e1, -.76), (e1, .76), (e0, .72)], .05, 3, True)
        b.build(col, side_holes=[w], top_holes=[ws, rw]); [b.pane(w, k) for k in (-1, 1)]; b.pane(ws); b.pane(rw)
        for k in (-1, 1):
            b.seam([(-.42, 1.70), (-.42, .50), (f - A - .12, .50), (f - A + .02, .78), (1.22, 1.16)], k); b.plate(fillet([(-.34, 1.04), (-.16, 1.04), (-.16, 1.09), (-.34, 1.09)], .015, 2, True), CHROME, k, lift=.032, t=.04); b.seam([(-.5, .72), (f - A - .04, .72)], k, w=.06, col=DARK, lift=.015); _mirror(s, 1.06, k * .945, 1.20, k, big=True)
            n0, n1 = b.where(2.70, .78), b.where(2.68, 1.02); b.plate(fillet([(n0, k * .56), (n1, k * .56), (n1, k * .93), (n0, k * .93)], .03, 2, True), LENS, lift=.014, t=.04)
            # the bed's side, with its arch, and the liner inside
            q = [(-2.62, .50), (r - A - .10, .46)] + arch(r, A, .46, Z, 12)[::-1] + [(-.62, .46), (-.62, 1.20), (-2.64, 1.20)]; s.panel(q, lambda x, z, k=k: (x, k * (b.y(-.5, z) - .005), z), .09, col, step=.22, out=(0, k, 0)); s.bar((-2.66, k * .935, 1.215), (-.60, k * .935, 1.215), .09, .035, BLACK); s.box((-2.64, k * .90, .98), (.06, .10, .34), RED)
            for x in (f, r): s.wheel((x, k * .855, R), R, .24, out=k); s.prism(arch(x, A, .38, Z, 10) + arch(x, A + .03, .38, Z, 10)[::-1], .40, BLACK, 'y', (0, k * .72, 0)); s.ribbon(arch(x, A + .015, .42, Z, 12), .035, lambda u, v, k=k: (u, k * b.y(-.5, v), v), BLACK, lift=.016, t=.03, out=(0, k, 0)); s.box((x, k * .50, .58), (.9, .03, .46), BLACK, ch=0)
        n0, n1 = b.where(2.70, .72), b.where(2.68, 1.03); b.plate(fillet([(n0, -.52), (n1, -.52), (n1, .52), (n0, .52)], .03, 2, True), BLACK, lift=.010); [b.seam([(lerp(n0, n1, i), -.50), (lerp(n0, n1, i), .50)], w=.03, col=CHROME, lift=.026) for i in (.2, .5, .8)]; b.seam([(b.where(2.56, 1.12), -.88), (b.where(2.56, 1.12), .88)], w=.016)
        s.box((2.74, 0, .56), (.16, 1.80, .22), CHROME, ch=.04); s.box((-2.75, 0, .56), (.18, 1.76, .18), CHROME, ch=.03); s.panel(fillet([(-.86, .66), (.86, .66), (.86, 1.20), (-.86, 1.20)], .03, 2, True), lambda u, v: (-2.66, u, v), .07, col, step=.4, out=(-1, 0, 0)); s.box((-2.68, 0, 1.08), (.03, .24, .07), BLACK); p = fillet([(-.60, .76), (.60, .76), (.60, .98), (-.60, .98)], .04, 2, True); s.ribbon(p + [p[0]], .025, lambda u, v: (-2.66, u, v), shade(col, .7), out=(-1, 0, 0))
        s.box((-1.62, 0, .63), (2.0, 1.72, .06), DARK, ch=0); s.box((-.62, 0, .92), (.05, 1.70, .58), col, ch=0); [s.box((r, k * .74, .74), (.92, .26, .22), DARK, ch=.04) for k in (-1, 1)]; [s.bar((-2.6, k * .42, .44), (2.4, k * .42, .44), .09, .13, BLACK) for k in (-1, 1)]; s.rod((r, -.8, R), (r, .8, R), .05, BLACK); s.rod((f, -.8, R), (f, .8, R), .04, BLACK)
        s.box((.35, 0, .52), (1.7, 1.7, .05), DARK, ch=0); s.box((.10, 0, .80), (.52, 1.30, .22), GREY, ch=.05); s.box((-.24, 0, 1.14), (.17, 1.30, .56), GREY, pitch=-12, ch=.05); s.prism(fillet([(1.00, .75), (1.06, 1.10), (1.24, 1.17), (1.40, 1.16), (1.40, .60)], .04, 2, True), 1.5, DARK, 'y'); _wheel_in_hand(s, .86, .40, 1.10)
        if load: s.prism(fillet([(-.97, 1.02), (-.68, 1.02), (-.68, 1.32), (-.97, 1.32)], .03, 2, True), 1.74, CHROME, 'y'); s.box((-1.7, .30, .80), (.60, .44, .30), BLUE, yaw=8); s.lump((-1.35, -.42, .82), .26, CREAM, k=.7, seed=4); s.bar((-2.55, -.60, .72), (-1.0, -.30, 1.34), .10, .05, WOOD); s.lathe([(0, 0), (.13, 0), (.16, .36), (.14, .36), (.12, .03), (0, .03)], ORANGE, 14, 'z', (-2.25, .35, .66))
    return s.emit(), g.emit()


# ════════════════════════════════════════════════════════════════
# MACHINES
# ════════════════════════════════════════════════════════════════
def ram(s, a, b, r, share=.56, col=YELLOW):
    """a hydraulic cylinder from a to b: the barrel, its gland, the bright rod, an eye at each end"""
    A, B = Vector(a), Vector(b); m = A.lerp(B, share); d = (B - A).normalized(); s.rod(a, tuple(m), r, col, 10); s.rod(tuple(m - d * .05), tuple(m + d * .03), r * 1.18, DARK, 10); s.rod(tuple(m), b, r * .55, CHROME, 8)
    for p in (a, b): s.rod((p[0], p[1] - r * 1.3, p[2]), (p[0], p[1] + r * 1.3, p[2]), r * 1.15, DARK, 10)


def _track(s, y, L, h, w, out, drive=-1, n=None, col=DARK):
    """a crawler track, its belt of shoes round an idler, a drive sprocket and road wheels, on its frame"""
    r = h / 2; c = L / 2 - r; P = 2 * (2 * c) + 2 * math.pi * r; n = n or int(P / .19)
    def pt(d):
        d %= P
        if d < 2 * c: return -c + d, 0., 0.
        d -= 2 * c
        if d < math.pi * r: a = d / r; return c + r * math.sin(a), r - r * math.cos(a), math.degrees(a)
        d -= math.pi * r
        if d < 2 * c: x = c - d; return x, 2 * r - .035 * math.sin(math.pi * d / (2 * c)) * (1 + .6 * math.sin(3 * math.pi * d / (2 * c))), 180.
        d -= 2 * c; a = math.pi + d / r; return -c + r * math.sin(a), r - r * math.cos(a), math.degrees(a)
    for i in range(n):
        x, z, a = pt(P * i / n)
        with s.at((x, y, z), pitch=-a): s.box((0, 0, .022), (P / n * .93, w, .04), col, ch=0); s.box((-.02, 0, -.004), (.03, w * .98, .05), col, ch=0); s.box((0, 0, .065), (P / n * .8, w * .30, .05), shade(col, .8), ch=0)
    s.box((0, y, r * 1.0), (2 * c, w * .55, r * .72), GREY, ch=.03); s.box((0, y + out * w * .30, r * 1.05), (2 * c * .8, .05, r * .34), shade(GREY, .8))
    for k in range(6): s.rod((-c + .42 + (2 * c - .84) * k / 5, y - w * .30, .20), (-c + .42 + (2 * c - .84) * k / 5, y + w * .30, .20), .115, DARK, 12)
    for k in (-.4, .4): s.rod((k * 2 * c * .7, y - w * .25, 2 * r - .15), (k * 2 * c * .7, y + w * .25, 2 * r - .15), .07, DARK, 10)
    for e in (-1, 1):
        s.lathe([(0, -w * .32), (r * .70, -w * .32), (r * .84, -w * .16), (r * .84, w * .16), (r * .70, w * .32), (0, w * .32)], GREY, 18, 'y', (e * c, y, r)); s.lathe([(0, w * .32), (r * .34, w * .32), (r * .30, w * .44), (0, w * .44)] if out > 0 else [(0, -w * .44), (r * .30, -w * .44), (r * .34, -w * .32), (0, -w * .32)], YELLOW if e == drive else DARK, 14, 'y', (e * c, y, r))
        for i in range(8 if e == drive else 0): a = i * math.pi / 4; s.rod((e * c + r * .54 * math.cos(a), y + out * w * .30, r + r * .54 * math.sin(a)), (e * c + r * .54 * math.cos(a), y + out * w * .345, r + r * .54 * math.sin(a)), r * .09, BLACK, 8)


def _cab(s, g, x0, x1, y0, y1, z0, z1, col=YELLOW, rake=.22, kick=.55):
    """a machine's glasshouse: corner posts, roof, glass all round down to `kick` of its height on the sides, a seat and levers inside"""
    w = .075; f = lambda z: x1 - rake * max(0, (z - z0) / (z1 - z0) - .35) / .65; zk = z0 + (z1 - z0) * kick * .55
    s.box(((x0 + x1) / 2, (y0 + y1) / 2, z0 + .04), (x1 - x0, y1 - y0, .08), DARK); s.panel(fillet([(x0 - .04, y0 - .05), (f(z1) + .14, y0 - .05), (f(z1) + .14, y1 + .05), (x0 - .04, y1 + .05)], .10, 3, True), lambda u, v: (u, v, z1 + .05 - .5 * (v - (y0 + y1) / 2) ** 2 * .2), .10, col, step=.3, out=(0, 0, 1))
    for y in (y0 + w / 2, y1 - w / 2):
        s.bar((x1 - w / 2, y, z0), (x1 - w / 2, y, z0 + (z1 - z0) * .35), w, w, DARK); s.bar((x1 - w / 2, y, z0 + (z1 - z0) * .35), (f(z1) - w / 2, y, z1), w, w, DARK); s.bar((x0 + w / 2, y, z0), (x0 + w / 2, y, z1), w, w, DARK); xm = lerp(x0, x1, .42); s.bar((xm, y, z0), (xm, y, z1), w * .9, w, DARK)
        s.box(((x0 + xm) / 2, y, (z0 + zk) / 2), (xm - x0, .05, zk - z0), col, ch=.015); s.box(((xm + x1) / 2, y, (z0 + zk) / 2 - .04), (x1 - xm - .02, .05, zk - z0 - .08), col, ch=.015); s.bar((x0, y, zk), (x1 - .02, y, zk), .05, .05, DARK)
        k = 1 if y > (y0 + y1) / 2 else -1; s.box((xm + .12, y + k * .05, zk - .08), (.14, .03, .05), BLACK, ch=0); g.add([(x0 + w, y, zk), (xm, y, zk), (xm, y, z1), (x0 + w, y, z1)], [[0, 1, 2, 3]], GLASS, closed=False); zz = z0 + (z1 - z0) * .35; zz = max(zz, zk); g.add([(xm, y, zk), (x1 - w, y, zk), (x1 - w, y, zz), (f(z1) - w, y, z1), (xm, y, z1)], [[0, 1, 2, 3, 4]], GLASS, closed=False)
    zz = z0 + (z1 - z0) * .35; g.add([(x1 - .03, y0 + w, z0 + .1), (x1 - .03, y1 - w, z0 + .1), (x1 - .03, y1 - w, zz), (x1 - .03, y0 + w, zz)], [[0, 1, 2, 3]], GLASS, closed=False); g.add([(x1 - .03, y0 + w, zz), (x1 - .03, y1 - w, zz), (f(z1) - .03, y1 - w, z1), (f(z1) - .03, y0 + w, z1)], [[0, 1, 2, 3]], GLASS, closed=False); s.bar((x1 - .035, y0, zz), (x1 - .035, y1, zz), .05, .05, DARK)
    s.box((x0 + .03, (y0 + y1) / 2, (z0 + zk + .15) / 2), (.05, y1 - y0, zk + .15 - z0), col, ch=.015); g.add([(x0 + .04, y0 + w, zk + .15), (x0 + .04, y1 - w, zk + .15), (x0 + .04, y1 - w, z1), (x0 + .04, y0 + w, z1)], [[0, 1, 2, 3]], GLASS, closed=False)
    ym = (y0 + y1) / 2; _seat(s, x0 + .48, ym, z0 + .02, DARK); [s.box((x0 + .66, ym + k * .34, z0 + .52), (.40, .11, .10), DARK) for k in (-1, 1)]; [s.rod((x0 + .82, ym + k * .34, z0 + .55), (x0 + .84, ym + k * .34, z0 + .82), .018, BLACK, 6) for k in (-1, 1)]; [s.rod((x0 + .84, ym + k * .34, z0 + .80), (x0 + .845, ym + k * .34, z0 + .90), .034, BLACK, 8) for k in (-1, 1)]; s.box((x1 - .28, ym + .22 * (1 if y1 > 0 else -1), z0 + .62), (.05, .22, .18), BLACK, yaw=14); [s.rod((x1 - .30, ym + k * .1, z0 + .08), (x1 - .24, ym + k * .1, z0 + .50), .015, BLACK, 6) for k in (-1, 1)]
    s.box((f(z1) + .06, y0 + .2, z1 + .16), (.09, .18, .12), LENS); s.box((f(z1) + .06, y1 - .2, z1 + .16), (.09, .18, .12), LENS); s.lathe([(0, 0), (.06, 0), (.055, .12), (0, .14)], AMBER, 10, 'z', (x0 + .15, ym, z1 + .10))


def _bucket(s, w, k=1., col=DARK, load=None):
    """an excavator's bucket hanging from its pin at the origin, its mouth to +x: curved back, side plates, lip and teeth"""
    P = [(.02, .06), (-.36, -.02), (-.60, -.34), (-.62, -.74), (-.40, -1.06), (-.02, -1.20), (.46, -1.14)]; P = fillet(P, .22, 4); P = [(x * k, z * k) for x, z in P]; t = .05
    n = []
    for i, p in enumerate(P): a, b = P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)]; d = math.hypot(b[0] - a[0], b[1] - a[1]); n.append((p[0] - (b[1] - a[1]) / d * t, p[1] + (b[0] - a[0]) / d * t))
    s.loft([[(p[0], -w / 2, p[1]), (p[0], w / 2, p[1]), (q[0], w / 2, q[1]), (q[0], -w / 2, q[1])] for p, q in zip(P, n)], col)
    for y in (-w / 2, w / 2): s.prism(P + [(.40 * k, -.62 * k), (.22 * k, -.16 * k)], .045, col, 'y', (0, y, 0)); s.bar((.24 * k, y, -.14 * k), (.50 * k, y, -1.13 * k), .07, .07, shade(col, .8))
    for i in range(5): y = (i - 2) * w * .22; s.loft([[(.40 * k, y - .055, -1.21 * k), (.40 * k, y + .055, -1.21 * k), (.40 * k, y + .055, -1.10 * k), (.40 * k, y - .055, -1.10 * k)], [(.70 * k, y - .03, -1.165 * k), (.70 * k, y + .03, -1.165 * k), (.70 * k, y + .03, -1.14 * k), (.70 * k, y - .03, -1.14 * k)]], STEEL)
    [s.box((-.02, y, .04), (.26, .05, .30), col) for y in (-.2, .2)]
    if load: s.lump((.0, 0, -.62 * k), w * .46, load, k=.95, noise=.16, seed=5)


def excavator(name, at, yaw=0., swing=35., boom=40., stick=-68., curl=30., col=YELLOW, load=EARTH, blade=False):
    """a 20-tonne excavator: crawler tracks, slewing house with engine, counterweight and rails, glazed cab on the left, gooseneck boom,
    stick, rams, linkage and toothed bucket. swing: the house against the tracks; boom, stick: degrees over the horizon; curl: the mouth up"""
    s, g = Shape(name), Shape(name + "_Glass")
    with s.at(at, yaw):
        for k in (-1, 1): _track(s, k * 1.12, 4.1, .92, .56, k)
        s.box((0, 0, .60), (1.5, 1.8, .34), GREY, ch=.06); [s.bar((x * .5, y * .4, .62), (x * 1.3, y * 1.0, .52), .34, .26, GREY) for x in (-1, 1) for y in (-1, 1)]; s.lathe([(0, .74), (.62, .74), (.66, .84), (.66, .96), (0, .96)], DARK, 26)
    with s.at(at, yaw + swing), g.at(at, yaw + swing):
        s.panel(fillet([(-2.25, -1.28), (1.35, -1.28), (1.35, 1.28), (-2.25, 1.28)], .30, 4, True), lambda u, v: (u, v, 1.17), .20, DARK, step=.6, out=(0, 0, 1))
        # the counterweight, rounded; the engine house; the side boxes
        cw = [(-1.45, -1.30), (-1.45, 1.30), (-2.15, 1.30), (-2.52, .85), (-2.64, .0), (-2.52, -.85), (-2.15, -1.30)]; cw = fillet(cw, .25, 3, True); s.loft([[(x * (1 if i else .985), y * (1 if i else .97), z) for x, y in cw] for i, z in enumerate((1.10, 1.22, 2.02))] + [[(x * .97 - .03, y * .95, 2.12) for x, y in cw]], shade(col, .55)); s.box((-2.655, 0, 1.55), (.03, .9, .14), DARK)
        s.box((-.72, -.10, 1.66), (1.55, 2.30, .92), col, ch=.07); s.box((-.62, -.05, 2.20), (1.25, 1.50, .20), col, ch=.07); s.box((.42, -.86, 1.62), (1.55, .80, .84), col, ch=.07); [s.box((-.72 + .13 * i, -1.262, 1.72), (.05, .03, .44), BLACK, ch=0) for i in range(-4, 5)]; [s.box((.42 + k * .36, -1.268, 1.64), (.64, .03, .62), shade(col, .88), ch=.012) for k in (-1, 1)]; s.box((.42, -1.29, 1.62), (.05, .03, .12), BLACK, ch=0)
        s.rod((-.95, -.55, 2.2), (-.95, -.55, 2.62), .07, DARK, 12); s.rod((-.95, -.55, 2.60), (-1.10, -.55, 2.74), .065, DARK, 12); s.lathe([(0, 0), (.13, 0), (.13, .22), (.16, .24), (.16, .30), (0, .32)], DARK, 14, 'z', (-.55, .38, 2.28))
        for P in ([(-.05, -1.20, 2.06), (-.05, -1.20, 2.62), (1.05, -1.20, 2.62), (1.05, -1.20, 2.06)], [(-1.45, -1.12, 2.10), (-1.45, -1.12, 2.58), (-.3, -1.12, 2.58), (-.3, -1.12, 2.10)], [(-1.55, 1.02, 2.12), (-1.55, 1.02, 2.58), (-.4, 1.02, 2.58), (-.4, 1.02, 2.12)]): s.tube(P, .022, YELLOW, 7)
        _cab(s, g, -.02, 1.42, .32, 1.27, 1.24, 2.98, col=col, rake=.18); s.box((1.42, .80, 1.10), (.28, .55, .05), DARK); [s.box((x, 1.30, .98), (.30, .05, .04), DARK) for x in (.4, .8)]
        # the arm
        by = -.22; [s.prism([(.35, 1.15), (1.10, 1.15), (.95, 1.95), (.70, 1.98)], .07, col, 'y', (0, by + k * .30, 0)) for k in (-1, 1)]
        with s.at((.78, by, 1.72), pitch=-boom):
            up = fillet([(-.16, .20), (1.95, 1.06), (2.75, 1.04), (4.95, .20), (5.26, .13)], [0, .5, .6, .2, 0], 4); lo = fillet([(5.28, -.13), (4.95, -.15), (2.65, .46), (1.95, .42), (.05, -.22), (-.18, -.10)], [0, .1, .4, .4, .1, 0], 3); s.prism(up + lo, .44, col, 'y'); [s.prism([(p[0], p[1] + .0) for p in fillet([(1.55, .66), (2.4, .98), (3.2, .72), (2.4, .56)], .12, 3, True)], .49, shade(col, .88), 'y')]
            for k in (-1, 1): s.rod((5.1, k * .20, 0), (5.1, k * .32, 0), .13, DARK, 12); s.rod((2.35, k * .20, .62), (2.35, k * .33, .62), .10, DARK, 12); s.tube([(.2, k * .10, .42), (1.95, k * .10, 1.13), (2.8, k * .10, 1.10), (4.3, k * .10, .54), (5.0, k * .10, .55)], .026, BLACK, 6)
            c, d = math.cos(math.radians(boom)), math.sin(math.radians(boom)); q = lambda X, Z: (c * (X - .78) + d * (Z - 1.72), -d * (X - .78) + c * (Z - 1.72)); a = q(1.30, 1.18); [ram(s, (a[0], k * .33, a[1]), (2.35, k * .33, .62), .085, col=col) for k in (-1, 1)]
            with s.at((5.10, 0, 0), pitch=boom - stick):
                st = fillet([(-.62, .30), (-.42, .50), (.30, .44), (2.55, .14), (2.72, .02), (2.60, -.12), (.25, -.22), (-.25, -.12)], [.08, .1, .3, .08, .08, .08, .2, .1], 3, True); s.prism(st, .34, col, 'y'); [s.box((-.02, k * .19, .0), (.40, .05, .40), col, ch=.02) for k in (-1, 1)]
                e = math.radians(stick - boom); ce, se = math.cos(e), math.sin(e); Q = lambda x, z: ((x - 5.10) * ce + z * se, -(x - 5.10) * se + z * ce); a = Q(2.55, 1.15); ram(s, (a[0], 0, a[1]), (-.48, 0, .40), .085, col=col);
                ram(s, (.10, 0, .52), (1.98, 0, .46), .070, col=col); [s.bar((1.98, k * .17, .46), (2.28, k * .17, .10), .05, .10, DARK) for k in (-1, 1)]
                b = math.radians(-stick - 90 + curl)
                with s.at((2.62, 0, 0), pitch=-math.degrees(b)): _bucket(s, 1.10, 1.02, load=load)
                l = (2.62 - .33 * math.cos(b) + .03 * math.sin(b), -.33 * math.sin(b) - .0 * math.cos(b)); [s.bar((1.98, k * .12, .46), (l[0], k * .12, l[1]), .05, .09, DARK) for k in (-1, 1)]
    return s.emit(), g.emit()


def dozer(name, at, yaw=0., lift=.0, col=YELLOW):
    """a crawler dozer: high tracks, bonnet and stack, glazed cab, a curved blade on its push arms, a ripper behind"""
    s, g = Shape(name), Shape(name + "_Glass")
    with s.at(at, yaw), g.at(at, yaw):
        for k in (-1, 1): _track(s, k * .98, 3.3, .98, .56, k); s.box((-.15, k * .98, 1.06), (2.2, .58, .05), col); s.box((-.75, k * .98, 1.30), (1.0, .50, .46), col, ch=.05)
        s.box((0, 0, .75), (2.6, 1.3, .62), GREY, ch=.06); s.panel(fillet([(.05, 1.02), (1.72, 1.02), (1.78, 1.88), (.05, 2.02)], [.02, .10, .16, .02], 4, True), lambda u, v: (u, .47 - .10 * max(0, v - 1.6), v), .94, col, step=.3, out=(0, 1, 0)); [s.box((1.785, 0, 1.18 + .09 * i), (.03, .72, .045), BLACK, ch=0) for i in range(8)]
        for k in (-1, 1): [s.box((.55 + .13 * i, k * .485, 1.42), (.05, .03, .40), BLACK, ch=0) for i in range(7)]; s.lathe([(0, 0), (.10, 0), (.10, .14), (0, .14)], LENS, 12, 'x', (1.72, k * .36, 2.0))
        s.rod((.95, .22, 1.90), (.95, .22, 2.62), .065, DARK, 12); s.rod((.95, .22, 2.60), (.86, .22, 2.74), .06, DARK, 12); s.lathe([(0, 0), (.12, 0), (.12, .26), (.15, .28), (.15, .34), (0, .36)], DARK, 12, 'z', (.55, -.22, 1.94))
        _cab(s, g, -1.15, .12, -.62, .62, 1.32, 3.02, col=col, rake=.06, kick=.45); s.box((-1.05, 0, 1.15), (.9, 1.3, .5), col, ch=.06)
        # the blade
        with s.at((2.42, 0, .06 + lift)):
            z = lambda i: 1.22 * i / 8; X = lambda i: .22 * (2 * i / 8 - .9) ** 2; s.loft([[(X(i), -1.68, z(i)), (X(i), 1.68, z(i)), (X(i) - .09, 1.68, z(i)), (X(i) - .09, -1.68, z(i))] for i in range(9)], col); s.box((X(0) + .02, 0, .03), (.05, 3.4, .22), STEEL, pitch=20); [s.prism([(-.12, 0), (.20, 0), (.05, .5), (.10, 1.22), (-.12, 1.22)], .05, col, 'y', (0, k * 1.70, 0)) for k in (-1, 1)]; [s.box((-.16, y, .62), (.10, .09, 1.05), col) for y in (-1.1, -.4, .4, 1.1)]; s.box((-.17, 0, .30), (.12, 3.1, .16), col)
        for k in (-1, 1): s.bar((-.2, k * 1.38, .55), (2.22, k * 1.38, .40 + lift), .13, .20, col); s.box((-.2, k * 1.30, .55), (.30, .22, .34), GREY); ram(s, (1.55, k * .55, 1.35), (2.28, k * .55, .92 + lift), .06, col=col); s.bar((1.2, k * 1.38, .50), (2.22, k * 1.38, 1.02 + lift), .08, .09, col)
        s.box((-1.75, 0, .72), (.34, .95, .42), col, ch=.04); s.box((-2.15, 0, .70), (.24, 1.9, .24), col, ch=.03); [s.bar((-1.75, k * .4, .80), (-2.15, k * .4, .74), .09, .13, col) for k in (-1, 1)]; [s.prism([(-.08, .55), (.08, .55), (.08, -.10), (.20, -.38), (.02, -.24), (-.08, -.05)], .08, DARK, 'y', (-2.15, y, .55)) for y in (-.75, 0, .75)]
    return s.emit(), g.emit()


def skid_steer(name, at, yaw=0., lift=8., col=(.90, .47, .13, 1.)):
    """a skid-steer loader: four lugged wheels, caged cab, lift arms over the sides, a bucket in front"""
    s, g = Shape(name), Shape(name + "_Glass")
    with s.at(at, yaw), g.at(at, yaw):
        for x in (.62, -.58):
            for k in (-1, 1): s.wheel((x, k * .74, .42), .42, .30, hub=CREAM, out=k, n=18, lug=16)
        s.prism(fillet([(-1.35, .38), (.95, .34), (1.05, .62), (.92, .92), (.10, 1.02), (-1.28, 1.24), (-1.42, 1.10)], [.06, .06, .08, .1, .1, .1, .06], 3, True), 1.12, col, 'y'); s.box((-1.38, 0, .80), (.12, 1.02, .62), DARK); [s.box((-1.445, 0, .60 + .07 * i), (.03, .8, .035), GREY, ch=0) for i in range(7)]; [s.box((-1.44, k * .44, 1.02), (.04, .13, .09), RED, ch=0) for k in (-1, 1)]
        for k in (-1, 1):                                   # cage: posts and bars either side
            y = k * .46; [s.bar(a, b, .06, .06, DARK) for a, b in (((.62, y, .95), (.50, y, 2.02)), ((.50, y, 2.02), (-.55, y, 2.02)), ((-.55, y, 2.02), (-.62, y, 1.05)), ((.60, y, 1.18), (-.60, y, 1.18)))]; [s.bar((lerp(.50, -.50, i / 6), y, 1.18), (lerp(.42, -.46, i / 6), y, 2.0), .03, .03, DARK) for i in range(1, 6)]; [s.bar((.56, y, z), (-.58, y, z), .03, .03, DARK) for z in (1.45, 1.72)]
        s.panel(fillet([(-.60, -.50), (.56, -.50), (.56, .50), (-.60, .50)], .06, 3, True), lambda u, v: (u, v, 2.09), .08, col, step=.6, out=(0, 0, 1)); s.box((-.60, 0, 1.55), (.05, .84, .85), DARK); _seat(s, -.18, 0, .72, BLACK, 1); s.box((-.1, 0, .92), (1.2, .84, .06), DARK); [s.rod((.28, k * .26, .95), (.24, k * .26, 1.42), .02, BLACK, 6) for k in (-1, 1)]; g.add([(.60, -.40, 1.1), (.60, .40, 1.1), (.50, .40, 1.98), (.50, -.40, 1.98)], [[0, 1, 2, 3]], GLASS, closed=False); [s.box((.53, k * .36, 2.17), (.08, .16, .10), LENS) for k in (-1, 1)]
        with s.at((-1.20, 0, 1.52), pitch=-lift):
            for k in (-1, 1): s.prism(fillet([(-.16, -.12), (-.10, .14), (1.75, .10), (2.12, -.22), (2.30, -1.02), (2.12, -1.06), (1.92, -.40), (1.60, -.12)], [.05, .08, .2, .15, .04, .04, .12, .1], 3, True), .13, col, 'y', (0, k * .66, 0))
            s.rod((2.06, -.66, -.66), (2.06, .66, -.66), .05, DARK, 10)
            with s.at((2.26, 0, -1.02), pitch=lift + 4):
                P = [(.02, .52), (-.02, .02), (.12, -.10), (.86, -.12)]; P = fillet(P, .16, 4); s.loft([[(x, -.88, z), (x, .88, z), (x - .02, .88, z - .05), (x - .02, -.88, z - .05)] for x, z in P], DARK); [s.prism(P + [(.30, .46)], .045, DARK, 'y', (0, k * .88, 0)) for k in (-1, 1)]; s.box((.90, 0, -.13), (.14, 1.78, .035), STEEL, ch=0); s.lump((.36, 0, .06), .46, EARTH, k=.55, noise=.12, seed=3, floor=-.09) if lift < 30 else None
        for k in (-1, 1): s.bar((-1.22, k * .56, 1.0), (-1.20, k * .60, 1.56), .16, .22, col); ram(s, (-.92, k * .58, .92), (-.25, k * .60, 1.50 + .012 * lift), .045, col=DARK)
    return s.emit(), g.emit()


def dump_truck(name, at, yaw=0., col=WHITE, bed=ORANGE, load=EARTH):
    """a three-axle tipper, 7.8 m, 3.1 m high: bonnet, cab, ribbed steel body with its load"""
    s, g = Shape(name), Shape(name + "_Glass"); R = .52
    with s.at(at, yaw), g.at(at, yaw):
        for k in (-1, 1): s.bar((-3.7, k * .42, .98), (3.7, k * .42, .98), .10, .26, BLACK)
        for x in (2.75, -1.55, -2.85):
            s.rod((x, -1.0, R), (x, 1.0, R), .08, BLACK)
            for k in (-1, 1): s.wheel((x, k * 1.02, R), R, .30, out=k, hub=CHROME, n=15); (s.wheel((x, k * .70, R), R, .28, out=k, hub=DARK, n=14) if x < 0 else None)
        F = lambda x, z: curve([(.6, 1.18), (1.5, 1.20), (2.0, 1.16), (2.9, 1.02)], z)
        s.prism(fillet([(3.78, .80), (3.82, 1.72), (3.60, 1.86), (2.15, 1.98), (2.15, .95)], [.06, .10, .14, .03, .02], 4, True), 1.30, col, 'y'); [s.prism([(p[0], p[1]) for p in arch(2.75, .72, .62, R, 10)] + [(2.05, .62), (2.02, 1.22), (3.60, 1.22), (3.62, .62)], .42, col, 'y', (0, k * .98, 0)) for k in (-1, 1)]; [s.box((3.83, 0, .98 + .095 * i), (.04, .92, .045), CHROME, ch=0) for i in range(8)]; s.box((3.92, 0, .66), (.22, 2.3, .30), CHROME, ch=.05); [s.box((3.66, k * .98, 1.06), (.10, .30, .20), LENS, ch=.03) for k in (-1, 1)]
        # the cab
        win = fillet([(1.10, 1.92), (1.98, 1.92), (1.86, 2.52), (1.10, 2.52)], .06, 3, True); out = [(.92, .82), (2.18, .82), (2.20, 1.86), (1.96, 2.62), (1.84, 2.72), (.92, 2.72)]; out = fillet(out, [.03, .03, .05, .08, .08, .05], 3, True)
        for k in (-1, 1): s.panel(out, lambda x, z, k=k: (x, k * F(x, z), z), .05, col, holes=[win], step=.3, out=(0, k, 0)); g.panel(win, lambda x, z, k=k: (x, k * (F(x, z) - .03), z), 0, GLASS, step=.6, out=(0, k, 0)); s.ribbon(dense([(1.02, 2.62), (1.02, .92), (2.10, .92), (2.12, 1.84)], .2, False), .02, lambda x, z, k=k: (x, k * F(x, z), z), BLACK, out=(0, k, 0)); s.box((1.16, k * 1.22, 1.72), (.14, .04, .04), BLACK, ch=0); _mirror(s, 2.02, k * 1.17, 1.98, k, big=True); s.rod((1.45, k * 1.02, .68), (.35, k * 1.02, .68), .27, CHROME, 16) if k > 0 else s.box((.95, k * 1.0, .70), (1.0, .36, .46), DARK); s.box((1.75, k * 1.14, .52), (.55, .20, .05), DARK)
        ws = fillet([(-.98, .05), (.98, .05), (.92, .64), (-.92, .64)], .05, 2, True); W = lambda u, v: (2.17 - .30 * v - .06 * u * u, u, 1.92 + v * .95); s.panel([(-1.16, -.08), (1.16, -.08), (1.02, .84), (-1.02, .84)], W, .05, col, holes=[ws], step=.3, out=(1, 0, .2)); g.panel(ws, W, 0, GLASS, lift=-.03, step=.6, out=(1, 0, .2)); s.panel(fillet([(.90, -1.07), (2.02, -1.07), (2.02, 1.07), (.90, 1.07)], .06, 2, True), lambda u, v: (u, v, 2.76 - .05 * v * v), .07, col, step=.4, out=(0, 0, 1)); s.box((.95, 0, 1.75), (.06, 2.1, 1.85), col); s.box((2.15, 0, 1.36), (.09, 2.26, 1.06), col); s.box((1.6, 0, .92), (1.2, 2.2, .10), DARK); [_seat(s, 1.32, k * .55, 1.0) for k in (-1, 1)]; s.box((2.0, 0, 1.75), (.30, 2.0, .28), DARK); _wheel_in_hand(s, 1.72, .55, 1.86, .23); [s.lathe([(0, 0), (.04, 0), (.035, .08), (0, .09)], AMBER, 8, 'z', (1.5, y, 2.76)) for y in (-.8, -.4, 0, .4, .8)]; s.rod((.72, -.98, .9), (.72, -.98, 3.05), .075, CHROME, 12)
        # the body
        zf, zt = 1.22, 2.55
        for k in (-1, 1): s.box((-1.75, k * 1.19, (zf + zt) / 2), (4.5, .07, zt - zf), bed, ch=0); [s.box((-3.9 + .72 * i, k * 1.25, (zf + zt) / 2), (.11, .10, zt - zf), shade(bed, .9), ch=.015) for i in range(7)]; s.box((-1.75, k * 1.23, zt), (4.6, .14, .10), shade(bed, .9)); s.box((-1.75, k * .42, zf - .12), (4.3, .12, .16), DARK)
        s.box((-1.75, 0, zf), (4.5, 2.40, .08), bed, ch=0); s.box((.50, 0, 2.05), (.08, 2.40, 1.70), bed, ch=0); s.box((.92, 0, 2.92), (.95, 2.44, .07), bed); s.box((-4.0, 0, 1.88), (.08, 2.36, 1.30), bed, pitch=3, ch=0); [s.box((-4.06, y, 1.88), (.09, .10, 1.28), shade(bed, .9), pitch=3) for y in (-1.0, -.35, .35, 1.0)]
        if load: s.lump((-1.0, 0, 2.05), 1.12, load, k=.8, noise=.14, seed=11, n=14, m=8); s.lump((-2.6, 0, 2.0), 1.10, load, k=.7, noise=.14, seed=12, n=14, m=8); s.box((-1.75, 0, 1.75), (4.3, 2.25, .95), load, ch=0)
        [s.box((-3.62, k * .88, .55), (.04, .62, .62), BLACK, ch=0) for k in (-1, 1)]; s.box((-4.0, 0, .86), (.10, 2.1, .16), DARK); [s.box((-4.06, k * .9, .87), (.04, .20, .10), RED, ch=0) for k in (-1, 1)]
    return s.emit(), g.emit()


# ════════════════════════════════════════════════════════════════
# THE SITE
# ════════════════════════════════════════════════════════════════
def site_trailer(name, at, yaw=0., L=10., W=3.0, col=WHITE, trim=GREY, skirt=True, n=4):
    """a site office trailer, its door and steps on the left side (+y): ribbed walls, sliding windows on every side with blinds half down,
    a table, shelves and a lamp inside, an air conditioner on its end, a tongue, a light and a mast on the roof"""
    s, g = Shape(name), Shape(name + "_Glass"); z0, z1 = .62, 3.02; h = W / 2; hl = L / 2; D = L * .12
    with s.at(at, yaw), g.at(at, yaw):
        def wall(F, w, holes, out, door=None):
            q = [(-w, z0), (w, z0), (w, z1), (-w, z1)]; H = [[(a - b, c), (a + b, c), (a + b, d), (a - b, d)] for a, b, c, d in holes] + ([[(door - .46, z0 + .06), (door + .46, z0 + .06), (door + .46, z0 + 2.12), (door - .46, z0 + 2.12)]] if door is not None else [])
            s.panel(q, F, .09, col, holes=H, step=1.2, out=out, grid=False); m = int(2 * w / .42)
            for i in range(m + 1):                              # the ribs of the sheet, broken by the openings
                u = lerp(-w + .03, w - .03, i / m); cuts = sorted([(c - .06, d + .06) for a, b, c, d in holes if a - b - .08 < u < a + b + .08] + ([(z0, z0 + 2.2)] if door is not None and abs(u - door) < .56 else [])); z = z0 + .10
                for c, d in cuts + [(z1 - .12, z1)]:
                    if c - z > .1: s.panel([(u - .025, z), (u + .025, z), (u + .025, c), (u - .025, c)], F, .03, shade(col, .92), lift=.022, out=out, step=3, grid=False)
                    z = max(z, d)
            for zz in (z0 + .05, z1 - .06): s.panel([(-w - .02, zz - .06), (w + .02, zz - .06), (w + .02, zz + .06), (-w - .02, zz + .06)], F, .05, trim, lift=.035, out=out, step=3, grid=False)
            for a, b, c, d in holes:
                for p in ([(a - b - .07, c - .07), (a + b + .07, c - .07), (a + b + .07, c), (a - b - .07, c)], [(a - b - .07, d), (a + b + .07, d), (a + b + .07, d + .07), (a - b - .07, d + .07)], [(a - b - .07, c), (a - b, c), (a - b, d), (a - b - .07, d)], [(a + b, c), (a + b + .07, c), (a + b + .07, d), (a + b, d)], [(a - .025, c), (a + .025, c), (a + .025, d), (a - .025, d)]): s.panel(p, F, .10, trim, lift=.04, out=out, step=3, grid=False)
                g.panel([(a - b, c), (a + b, c), (a + b, d), (a - b, d)], F, 0, GLASS, lift=-.05, out=out, step=3, grid=False); k = lerp(.25, .6, (a * 7.3) % 1.)
                for i in range(int((d - c) * k / .075)): z = d - .04 - i * .075; s.panel([(a - b + .02, z - .02), (a + b - .02, z - .02), (a + b - .02, z + .02), (a - b + .02, z + .02)], F, .02, CREAM, lift=-.10, out=out, step=3, grid=False)
        wins = [(lerp(-hl + 1.1, hl - 1.1, (i + .5) / n), .52, 1.55, 2.45) for i in range(n)]; door = lerp(-hl + 1.1, hl - 1.1, .5 if n % 2 == 0 else 0.33)
        wall(lambda u, v: (u, h, v), hl, [w for w in wins if abs(w[0] - door) > 1.05], (0, 1, 0), door); wall(lambda u, v: (u, -h, v), hl, wins, (0, -1, 0)); wall(lambda u, v: (hl, u, v), h, [(0, .50, 1.55, 2.45)], (1, 0, 0)); wall(lambda u, v: (-hl, u, v), h, [(-.72, .40, 1.55, 2.45)], (-1, 0, 0))
        s.loft([[(x, -h - .10, z1), (x, -h - .10, z1 + .10), (x, 0, z1 + .24), (x, h + .10, z1 + .10), (x, h + .10, z1)] for x in (-hl - .10, hl + .10)], shade(col, .88)); [s.box((lerp(-hl, hl, (i + .5) / 8), 0, z1 + .175), (.05, W * .98, .16), shade(col, .8), ch=.01) for i in range(8)]; s.box((0, 0, z0 + .02), (L - .1, W - .1, .14), WOOD, ch=0); s.box((0, 0, z1 - .03), (L - .12, W - .12, .04), CREAM, ch=0)
        # door, its window, canopy, lamp, and the steps up to it
        s.box((door, h - .03, z0 + 1.09), (.90, .05, 2.04), shade(col, .8)); s.box((door + .02, h + .005, z0 + 1.62), (.42, .03, .62), DARK); s.box((door + .02, h + .01, z0 + 1.62), (.36, .035, .56), (.55, .62, .66, 1.)); s.rod((door - .36, h + .06, z0 + 1.02), (door - .22, h + .06, z0 + 1.02), .02, BLACK); s.box((door, h + .42, z0 + 2.30), (1.3, .9, .05), trim, roll=-8); s.box((door + .75, h + .10, z0 + 2.05), (.14, .16, .20), LENS)
        for a, b in ((-.49, .06), (.49, .06)): s.box((door + a, h + .02, z0 + 1.09), (.07, .10, 2.16), trim)
        s.box((door, h + .02, z0 + 2.17), (1.05, .10, .08), trim); s.box((door, h + .62, z0 - .06), (1.3, 1.1, .08), WOOD)
        for i in range(3): s.box((door - .85 - .28 * i, h + .62, z0 - .06 - .16 * (i + 1)), (.30, 1.0, .05), WOOD); s.box((door - .85 - .28 * i, h + .62, (z0 - .22 - .16 * i) / 2 - .03), (.05, .9, max(.05, z0 - .28 - .16 * i)), shade(WOOD, .8), ch=0) if i < 2 else None
        for y in (h + .14, h + 1.13): s.box((door + .58, y, .27), (.10, .10, .56), WOOD, ch=0); s.box((door - .58, y, .27), (.10, .10, .56), WOOD, ch=0)
        s.tube([(door - .62, h + 1.15, z0), (door - .62, h + 1.15, z0 + .95), (door + .62, h + 1.15, z0 + .95), (door + .62, h + 1.15, z0)], .034, YELLOW, 7); s.tube([(door - .62, h + 1.15, z0 + .95), (door - 1.5, h + 1.15, z0 + .38), (door - 1.5, h + 1.15, 0)], .034, YELLOW, 7); s.rod((door - .62, h + 1.15, z0 + .48), (door + .62, h + 1.15, z0 + .48), .02, YELLOW)
        # the end: air conditioner, meter, tongue; under it blocks, wheels, a skirt of boards
        s.box((-hl - .26, .55, 1.75), (.42, .95, .95), shade(col, .9), ch=.03); [s.box((-hl - .485, .55, 1.40 + .085 * i), (.03, .78, .035), DARK, ch=0) for i in range(9)]; s.box((-hl - .10, .55, 1.20), (.18, .9, .08), STEEL); s.box((-hl - .07, -1.25, 1.35), (.16, .30, .46), GREY); s.rod((-hl - .08, -1.25, 1.55), (-hl - .08, -1.25, 4.1), .04, STEEL)
        [s.bar((hl, k * .8, .50), (hl + 1.25, 0, .46), .10, .14, DARK) for k in (-1, 1)]; s.rod((hl + 1.05, 0, .02), (hl + 1.05, 0, .82), .05, STEEL); s.box((hl + 1.05, 0, .03), (.30, .30, .05), WOOD); s.box((0, 0, .50), (L, 1.9, .16), DARK, ch=0)
        for x in (-.55, .45): [s.wheel((x, k * (h - .16), .36), .36, .22, out=k, n=16) for k in (-1, 1)]
        if skirt:
            for k in (-1, 1):
                for i in range(int(L / 1.2)):
                    x = -hl + 1.2 * (i + .5)
                    if abs(x) < 1.25 or (k > 0 and abs(x - door) < 1.9): continue
                    s.box((x, k * (h - .05), .33), (1.17, .03, .64), shade(col, .8), ch=0)
        else:
            for x in (-hl + .7, -hl * .4, hl * .4, hl - .7): [s.box((x, k * .9, .21), (.40, .40, .42), (.6, .6, .58, 1.)) for k in (-1, 1)]
        # inside, for whoever looks through the glass
        s.box((-hl + 2.0, -h + .55, z0 + .82), (2.2, .75, .05), WOOD); [s.box((-hl + 2.0 + k, -h + .55, z0 + .45), (.05, .70, .72), GREY) for k in (-1.05, 1.05)]; s.box((-hl + 1.7, -h + .40, z0 + 1.08), (.50, .06, .34), BLACK); s.box((-hl + 1.7, -h + .40, z0 + .88), (.2, .16, .08), BLACK); s.box((hl - 1.7, -h + .30, z0 + .98), (1.3, .42, 1.8), GREY); s.box((hl - 1.2, .2, z0 + .82), (1.0, 1.4, .05), PLY); [s.box((hl - 1.2 + a, .2 + b, z0 + .45), (.05, .05, .74), GREY, ch=0) for a in (-.45, .45) for b in (-.62, .62)]; [s.rod((hl - 1.35 + .1 * i, -.2 + .12 * i, z0 + .88), (hl - .95 + .06 * i, .5, z0 + .88), .03, CREAM, 8) for i in range(3)]; s.box((0, 0, z1 - .10), (1.2, .28, .08), LENS)
    return s.emit(), g.emit()


def toilet(name, at, yaw=0., col=(.22, .45, .62, 1.)):
    """a portable toilet, its door to +x"""
    s = Shape(name)
    with s.at(at, yaw):
        for y in (-.42, .42): s.box((0, y, .07), (1.24, .14, .14), DARK)
        s.box((0, 0, .18), (1.14, 1.14, .10), DARK); s.box((0, 0, 1.20), (1.04, 1.04, 1.98), col, ch=.05)
        for k in (-1, 1): [s.box((x * .50, k * .50, 1.20), (.11, .11, 2.02), shade(col, .8), ch=.02) for x in (-1, 1)]; [s.box((0, k * .525, z), (.78, .03, .52), shade(col, 1.15), ch=.012) for z in (.62, 1.22)]; [s.box((-.26 + .13 * i, k * .53, 1.86), (.07, .03, .20), BLACK, ch=0) for i in range(5)]
        s.box((.535, 0, 1.18), (.04, .80, 1.80), shade(col, 1.15), ch=.015); s.box((.56, 0, .72), (.03, .60, .62), col, ch=.012); s.box((.56, 0, 1.44), (.03, .60, .56), col, ch=.012); s.box((.58, .30, 1.12), (.04, .10, .15), WHITE); s.box((.58, .30, 1.12), (.06, .04, .05), RED); [s.rod((.55, -.42, z), (.55, -.42, z + .14), .025, DARK) for z in (.5, 1.2, 1.8)]
        s.panel(fillet([(-.58, -.58), (.58, -.58), (.58, .58), (-.58, .58)], .10, 3, True), lambda u, v: (u, v, 2.42 - .55 * (u * u + v * v) * .9), .12, WHITE, step=.2, out=(0, 0, 1)); s.rod((-.40, .40, .3), (-.40, .40, 2.72), .05, DARK, 10); s.lathe([(0, 0), (.08, 0), (.06, .06), (0, .07)], DARK, 10, 'z', (-.40, .40, 2.70))
    return s.emit()


def light_tower(name, at, yaw=0., h=7.6, turn=0., col=YELLOW, lit=True):
    """a towed light tower: generator box on two wheels, stabilisers, a mast in three stages, four lamps on a cross-bar"""
    s = Shape(name)
    with s.at(at, yaw):
        s.prism(fillet([(-.95, .48), (.85, .48), (.85, 1.18), (.62, 1.34), (-.80, 1.34), (-.95, 1.22)], .06, 3, True), 1.04, col, 'y'); [s.box((-.1 + k2 * .44, k * .53, .92), (.80, .03, .60), shade(col, .88), ch=.012) for k in (-1, 1) for k2 in (-1, 1)]; [s.box((-.72 + .10 * i, k * .55, 1.02), (.045, .025, .26), BLACK, ch=0) for k in (-1, 1) for i in range(5)]; s.box((.1, .56, .92), (.05, .04, .14), BLACK, ch=0); s.box((0, 0, .42), (2.1, .9, .12), DARK)
        for k in (-1, 1): s.wheel((-.1, k * .72, .31), .31, .18, out=k, n=18); A = arch(-.1, .40, .33, .31, 9); s.prism(A + [(p[0], p[1] + .035) for p in A][::-1], .24, DARK, 'y', (0, k * .72, 0)); s.bar((.85, k * .35, .45), (2.0, 0, .48), .08, .10, DARK)
        s.rod((1.85, 0, .05), (1.85, 0, .80), .035, STEEL); s.rod((1.85, -.06, .06), (1.85, .06, .06), .07, RUBBER, 12); s.lathe([(0, 0), (.08, 0), (.07, .09), (0, .10)], STEEL, 10, 'z', (2.02, 0, .50))
        for x, y in ((-.95, -1), (-.95, 1), (.75, -1), (.75, 1)): s.bar((x, y * .45, .45), (x, y * 1.35, .45), .07, .07, DARK); s.rod((x, y * 1.33, .03), (x, y * 1.33, .66), .03, STEEL); s.box((x, y * 1.33, .02), (.24, .24, .04), STEEL)
        z = .5
        for i, w in enumerate((.17, .13, .10)): t = z + (h - .5) / 3 + .25; s.box((-1.06, 0, (z + t) / 2), (w, w, t - z), STEEL, ch=.01); s.box((-1.06, 0, t), (w + .05, w + .05, .10), DARK) if i < 2 else None; z = t - .25
        s.tube([(-.98, .10, 1.4), (-.92, .13, 2.6), (-.96, .11, 4.2), (-.94, .12, 5.6), (-1.0, .09, h - .1)], .022, BLACK, 6)
        with s.at((-1.06, 0, h), turn):
            s.box((0, 0, .08), (.10, 1.9, .10), STEEL)
            for i in range(4):
                y = -.72 + .48 * i; s.box((.02, y, .20), (.05, .05, .20), DARK, ch=0)
                with s.at((.05, y, .42), pitch=24): s.box((0, 0, 0), (.20, .42, .32), DARK, ch=.04); s.box((.115, 0, 0), (.03, .35, .25), (1., .95, .80, 1.) if lit else LENS, ch=.01)
    return s.emit()


def drum(s, x, y, z, col, lid=True, r=.29, h=.88):
    """an oil drum with its two hoops"""
    s.lathe([(0, 0), (r, 0), (r, h * .30), (r + .016, h * .335), (r, h * .37), (r, h * .63), (r + .016, h * .665), (r, h * .70), (r, h), (r - .02, h), (r - .02, h - .025), (0, h - .025)], col, 14, 'z', (x, y, z))
    if lid: s.rod((x + r * .55, y, z + h - .03), (x + r * .55, y, z + h + .012), .035, DARK, 8)


def barrel_cone(s, x, y, z):
    """a traffic drum, orange with two pale bands, on its rubber foot"""
    s.lathe([(0, 0), (.36, 0), (.36, .06), (.29, .08), (.285, .34), (.27, .34), (.265, .50), (.255, .50), (.25, .66), (.24, .66), (.235, .80), (.225, .80), (.21, .98), (0, 1.0)], [BLACK, BLACK, BLACK, ORANGE, ORANGE, WHITE, WHITE, ORANGE, ORANGE, WHITE, WHITE, ORANGE, ORANGE], 12, 'z', (x, y, z)); s.box((x, y, z + 1.03), (.16, .04, .08), ORANGE)


def cone(s, x, y, z, k=1.):
    s.box((x, y, z + .02 * k), (.38 * k, .38 * k, .04 * k), BLACK, ch=0); s.lathe([(0, .04), (.14, .04), (.095, .32), (.10, .32), (.072, .50), (.066, .50), (.03, .72), (0, .72)], [ORANGE, ORANGE, WHITE, WHITE, ORANGE, ORANGE, ORANGE], 14, 'z', (x, y, z)) if k == 1 else None


def pallet(s, x, y, z, yaw=0., load=None, seed=0):
    """a wooden pallet, bare or loaded: 'sacks', 'blocks', 'boards'; returns nothing"""
    r = random.Random(seed)
    with s.at((x, y, z), yaw):
        for v in (-.54, 0, .54): s.box((0, v, .06), (1.2, .10, .08), WOOD, ch=0)
        for i in range(7): s.box((-.54 + .18 * i, 0, .115), (.12, 1.16, .025), shade(WOOD, r.uniform(.85, 1.1)), ch=0)
        [s.box((u, 0, .012), (.12, 1.16, .024), WOOD, ch=0) for u in (-.52, 0, .52)]
        if load == 'sacks':
            for l in range(4):
                for i in range(6): a = (i % 2, i // 2); s.lump(((a[0] - .5) * .56 + r.uniform(-.03, .03), (a[1] - 1) * .37, .20 + .13 * l), .30, shade(CREAM, r.uniform(.8, 1)), k=.26, noise=.10, seed=seed + l * 7 + i, n=8, m=4)
        elif load == 'blocks':
            for l in range(4):
                for i in range(3):
                    for j in range(5):
                        if l == 3 and (i + j) % 3 == 0: continue
                        s.box((-.40 + .40 * i, -.42 + .21 * j, .23 + .20 * l), (.385, .185, .19), shade((.66, .65, .62, 1.), r.uniform(.84, 1.08)), ch=0)
        elif load == 'boards':
            for l in range(5):
                for j in range(7): s.box((r.uniform(-.06, .06), -.48 + .16 * j, .16 + .055 * l), (2.4, .145, .045), shade(PLY, r.uniform(.8, 1.1)), ch=0)


def pipes(name, at, yaw=0., n=(5, 4, 3), r=.24, L=5.0, col=(.72, .73, .70, 1.), chocks=True):
    """a stack of open-ended pipes with their sockets, lying along x"""
    s = Shape(name); w = r * .13
    with s.at(at, yaw):
        for l, k in enumerate(n):
            for i in range(k):
                y = (i - (k - 1) / 2) * r * 2.12; z = r * 1.12 + .10 + l * r * 1.84; e = .12 * math.sin(i * 5 + l * 3); s.lathe([(r - w, -L / 2 + e), (r, -L / 2 + e), (r, L / 2 - .3 + e), (r * 1.13, L / 2 - .24 + e), (r * 1.13, L / 2 + e), (r * 1.02, L / 2 + e), (r - w, L / 2 - .2 + e)], shade(col, .92 + .06 * ((i + l) % 3)), 18, 'x', (0, y, z), loop=True)
        W = n[0] * r * 2.12
        for x in (-L * .3, L * .28): s.box((x, 0, .05), (.12, W + .5, .10), WOOD, ch=0); [s.prism([(-.10, 0), (.10, 0), (0, .20)] if k < 0 else [(-.10, 0), (.10, 0), (0, .20)], .12, WOOD, 'x', (x, k * (W / 2 + .06), .10)) for k in (-1, 1)] if chocks else None
    return s.emit()


def formwork(name, at, yaw=0., n=7):
    """concrete forms: framed ply panels leaning in a row against a rack, bundles of bar and a heap of props in front"""
    s = Shape(name)
    with s.at(at, yaw):
        for x in (-1.6, 1.6): s.bar((x, .55, 0), (x, -.10, 1.55), .09, .09, YELLOW); s.bar((x, -.75, 0), (x, -.10, 1.55), .09, .09, YELLOW); s.bar((x, -.5, .55), (x, .35, .55), .07, .07, YELLOW)
        s.bar((-1.75, -.10, 1.55), (1.75, -.10, 1.55), .09, .09, YELLOW)
        for i in range(n):
            with s.at((-.05 + .06 * math.sin(i * 4), .62 + .115 * i, .02), roll=16):
                s.box((0, 0, .80), (2.44, .025, 1.55), PLY, ch=0); [s.box((x, .055, .80), (.05, .07, 1.55), ORANGE, ch=0) for x in (-1.2, -.6, 0, .6, 1.2)]; [s.box((0, .055, z), (2.44, .07, .05), ORANGE, ch=0) for z in (.045, .80, 1.555)]
        for j in range(3): [s.rod((-1.9, -1.35 - .30 * j + .055 * (i % 4), .10 + .045 * (i // 4)), (2.3 + .1 * (i % 3), -1.35 - .30 * j + .055 * (i % 4), .10 + .045 * (i // 4)), .024, RUST, 6) for i in range(8)]
        [s.box((x, -1.6, .035), (.10, 1.1, .07), WOOD, ch=0) for x in (-1.4, .2, 1.7)]
    return s.emit()


def spool(s, x, y, z, yaw=0., r=.62, w=.75, flat=False):
    """a wooden cable reel with cable on it"""
    with s.at((x, y, z + (w / 2 if flat else r)), yaw, 0, 90 if flat else 0):
        for k in (-1, 1): s.lathe([(0, k * w / 2 - .03), (r, k * w / 2 - .03), (r, k * w / 2 + .03), (0, k * w / 2 + .03)], WOOD, 22, 'y'); s.lathe([(0, k * w / 2 + k * .03 - .012), (.11, k * w / 2 + k * .03 - .012), (.11, k * w / 2 + k * .03 + .012), (0, k * w / 2 + k * .03 + .012)], DARK, 12, 'y'); [s.box((0, k * (w / 2 + .045), 0), (.09, .03, r * 1.7), shade(WOOD, .85), pitch=a, ch=0) for a in (0, 90)]
        s.lathe([(0, -w / 2)] + [p for i in range(7) for p in ((r * .66, -w / 2 + w * (i + .1) / 7), (r * .72, -w / 2 + w * (i + .5) / 7), (r * .66, -w / 2 + w * (i + .9) / 7))] + [(0, w / 2)], BLACK, 20, 'y')


def sawhorse(s, x, y, z, yaw=0., boards=1, w=1.6):
    """a barricade: striped boards on two A legs"""
    with s.at((x, y, z), yaw):
        for k in (-1, 1): [s.bar((k * w * .38, e * .32, 0), (k * w * .38, e * .05, 1.02), .06, .05, CREAM) for e in (-1, 1)]; s.bar((k * w * .38, -.24, .28), (k * w * .38, .24, .28), .04, .05, CREAM)
        for b in range(boards):
            z1 = .92 - .30 * b; s.box((0, .085 + .055 * b, z1), (w, .03, .20), WHITE, ch=0); n = int(w / .20)
            for i in range(n): u = -w / 2 + w * (i + .5) / n; s.prism([(u - .085, -.10), (u - .02, -.10), (u + .085, .10), (u + .02, .10)], .012, ORANGE, 'y', (0, .106 + .055 * b, z1))
        [s.lathe([(0, 0), (.07, 0), (.07, .10), (.09, .12), (.09, .24), (.05, .29), (0, .30)], AMBER, 12, 'z', (k * w * .38, 0, 1.0)) for k in (-1, 1)] if boards > 1 else None


def generator(name, at, yaw=0., col=YELLOW):
    s = Shape(name)
    with s.at(at, yaw):
        s.box((0, 0, .72), (1.9, .95, 1.0), col, ch=.06); [s.box((-.72 + .12 * i, k * .485, .80), (.055, .03, .55), BLACK, ch=0) for k in (-1, 1) for i in range(6)]; [s.box((.45, k * .485, .74), (.70, .03, .78), shade(col, .88), ch=.012) for k in (-1, 1)]; s.box((0, 0, .15), (2.0, 1.0, .14), DARK); s.rod((-.6, .2, 1.2), (-.6, .2, 1.5), .05, DARK); s.wheel((-.2, .56, .24), .24, .14, n=14); s.wheel((-.2, -.56, .24), .24, .14, out=-1, n=14); s.bar((.95, 0, .15), (1.7, 0, .28), .08, .08, DARK); s.box((.98, .1, .85), (.03, .5, .4), BLACK); s.tube([(.1, 0, 1.22), (.1, 0, 1.34), (.5, 0, 1.34), (.5, 0, 1.22)], .025, DARK)
    return s.emit()


def dumpster(name, at, yaw=0., L=4.6, col=(.24, .40, .34, 1.), full=True):
    """an open roll-off container of rubble and boards"""
    s = Shape(name); r = random.Random(L)
    with s.at(at, yaw):
        q = lambda k: [(-L / 2, .22), (L / 2 - .2, .22), (L / 2, 1.50), (-L / 2, 1.50)]
        for k in (-1, 1): s.prism(q(k), .05, col, 'y', (0, k * 1.12, 0)); [s.box((-L / 2 + .3 + (L - .8) * i / 6, k * 1.18, .86), (.09, .09, 1.2), shade(col, .85), ch=.012) for i in range(7)]; s.bar((-L / 2, k * 1.17, 1.50), (L / 2, k * 1.17, 1.50), .12, .10, shade(col, .85)); s.bar((-L / 2, k * .5, .12), (L / 2 - .2, k * .5, .12), .10, .20, DARK)
        s.box((-L / 2 + .02, 0, .86), (.06, 2.24, 1.28), col); s.bar((L / 2 - .2, 0, .22), (L / 2, 0, 1.5), 2.24, .06, col, up=(1, 0, 0)); s.box((0, 0, .25), (L - .3, 2.2, .07), col, ch=0); [s.box((-L / 2 - .02, y, .86), (.06, .09, 1.24), shade(col, .85)) for y in (-.9, 0, .9)]
        if full:
            s.box((-.1, 0, .72), (L - .6, 2.1, .9), EARTH, ch=.1); [s.lump((r.uniform(-L * .38, L * .36), r.uniform(-.75, .75), 1.18), r.uniform(.24, .5), r.choice([EARTH, GREY, (.62, .60, .56, 1.)]), k=.6, seed=i, n=8, m=5) for i in range(14)]
            for i in range(9): a = r.uniform(-L * .35, L * .1); b = r.uniform(-.8, .8); s.bar((a, b, r.uniform(1.0, 1.3)), (a + r.uniform(1.2, 2.1), b + r.uniform(-.6, .6), r.uniform(1.35, 2.0)), .13, .045, r.choice([WOOD, PLY, shade(WOOD, .8)]))
    return s.emit()


# ════════════════════════════════════════════════════════════════
# FENCES
# ════════════════════════════════════════════════════════════════
def _run(p, q):
    d = (q[0] - p[0], q[1] - p[1]); L = math.hypot(*d); return L, (d[0] / L, d[1] / L), (-d[1] / L, d[0] / L)      # length, along, to the left


def mesh_wires(s, P, u0, u1, z0, z1, cell=.16, r=.008, col=STEEL):
    """chain link: P(u, v) -> point. The diamond is bigger and its wire thicker than the real one, so that it holds"""
    n0 = int(math.floor((u0 - (z1 - z0)) / cell)); n1 = int(math.ceil((u1 + (z1 - z0)) / cell))
    for i in range(n0, n1 + 1):
        for k in (1, -1):
            a, b = (i * cell, z0), (i * cell + k * (z1 - z0), z1); t0, t1 = 0., 1.; d = b[0] - a[0]
            for lim, sg in ((u0, 1), (u1, -1)):
                fa, fb = sg * (a[0] - lim), sg * (b[0] - lim)
                if fa < 0 and fb < 0: t0, t1 = 1., 0.; break
                if fa < 0: t0 = max(t0, fa / (fa - fb))
                elif fb < 0: t1 = min(t1, fa / (fa - fb))
            if t1 - t0 > .02: A = P(lerp(a[0], b[0], t0), lerp(z0, z1, t0)); B = P(lerp(a[0], b[0], t1), lerp(z0, z1, t1)); s.rod(A, B, r, col, 3)


def screen_fence(name, p, q, h=2.0, post=3.0, side=1, z=lambda x, y: 0., col=SCREEN, sag=(), seed=1, fine=1., cloth=True, links=False, brace=(True, True), skip=()):
    """chain link from p to q (x, y) with a green privacy screen tied on its left (side=1) or right (-1): capped posts, top rail, tension wire,
    ties and grommets, the cloth in folds between them. sag: (from, to, depth) in metres along it where the ties have gone and the
    cloth hangs down, the bare chain link showing. links: the wire drawn on its other side too, all along. z: the ground. fine: folds nearer (1) or farther (.4)"""
    s, c = Shape(name), Shape(name + "_Screen"); L, d, n = _run(p, q); k = side; r = random.Random(seed); N = max(1, int(round(L / post))); at = lambda u, o, v: (p[0] + d[0] * u + n[0] * o, p[1] + d[1] * u + n[1] * o, z(p[0] + d[0] * u, p[1] + d[1] * u) + v)
    for i in range(N + 1):
        if i in skip: continue
        u = L * i / N; end = i in (0, N); R = .048 if end else .036; far = fine < .6; s.rod(at(u, 0, -.3), at(u, 0, h + .02), R, STEEL, 6 if far else 10); s.lathe([(0, 0), (R * 1.25, 0), (R * 1.25, .04), (R * .6, .085), (0, .09)], CHROME, 6 if far else 10, 'z', at(u, 0, h + .01)); [s.rod(at(u, 0, v), at(u, 0, v + .03), R * 1.3, CHROME, 10) for v in ((.25, .65, 1.05, 1.45, 1.8) if end else ())]
    for i in range(N): a, b = L * i / N, L * (i + 1) / N; s.rod(at(a, 0, h), at(b, 0, h), .030, STEEL, 8 if fine > .6 else 5); s.rod(at(a, 0, .08), at(b, 0, .08), .014, STEEL, 5)
    for e, on in enumerate(brace):
        if on: u0, u1 = (0, L / N) if e == 0 else (L, L - L / N); s.rod(at(u0, 0, h * .52), at(u1, 0, h * .52), .024, STEEL, 8); s.rod(at(u0, 0, h * .52), at(u1, 0, .12), .012, STEEL, 5)
    if links:                                                         # against the cloth, where a wire is a line on it and not a hair in the air
        a = 0.
        for x0, x1, _ in sorted(sag) + [(L, L, 0)]: mesh_wires(s, lambda u, v: at(u, -k * .015, v), a, max(a + .01, x0 - .1), .08, h, cell=.26, r=.011); a = x1 + .1
    for a, b, _ in sag: mesh_wires(s, lambda u, v: at(u, -k * .015, v), max(0, a - .1), min(L, b + .1), .08, h, cell=.30, r=.017)
    if cloth:
        T = .5; w = [(r.uniform(.6, 1.6), r.uniform(0, 6)) for _ in range(5)]
        def drop(u): return sum(D * max(0., math.sin(math.pi * min(1, max(0, (u - a) / (b - a))))) ** .8 for a, b, D in sag)
        def loose(u): return sum(1. for a, b, D in sag if a < u < b)
        def F(i, j):
            u = L * i; t = u / T; f = t - math.floor(t + .5); dp = drop(u); lo = loose(u); top = h + .028 - .042 * math.sin(math.pi * abs(f)) * (1 - lo) - dp; v = 1 - j; zz = lerp(top, .10 + .025 * math.sin(u * 2.1), v)
            pf = (u / post) - math.floor(u / post); bulge = .075 * math.sin(math.pi * pf) * math.sin(math.pi * min(1, v * 1.02)) * (.6 + .4 * math.sin(u * .7 + seed)); fold = .038 * math.exp(-v * 1.1) * math.cos(2 * math.pi * t) + .045 * v * sum(math.sin(u * a * 4.2 + b + v * 1.2) for a, b in w) / 3 + .045 * lo * math.sin(u * 9 + v * 2) * (1 - v * .5)
            return at(u, k * (.050 + .035 + bulge + fold * fine + .06 * lo * (1 - v)), zz)
        nu = max(2, int(L / (.140 / max(.25, fine)))); c.cloth(F if k > 0 else (lambda i, j: F(1 - i, j)), nu, max(3, int(6 * max(.5, fine))), .022, col, paint=lambda i, j: shade(col, .75) if j < .9 / max(3, int(6 * max(.5, fine))) and fine > .6 else None)
        for i in range(int(L / T) + 1):
            u = i * T
            if u > L or loose(u): continue
            A = F(u / L, .035); s.rod((A[0] - n[0] * k * .02, A[1] - n[1] * k * .02, A[2]), (A[0] + n[0] * k * .012, A[1] + n[1] * k * .012, A[2]), .022, CHROME, 8); s.rod((A[0] + n[0] * k * .012, A[1] + n[1] * k * .012, A[2]), at(u, 0, h + .02), .010, BLACK, 4) if fine > .6 else None
    return s.emit(), c.emit() if cloth else None


def gate(name, at, yaw=0., w=3.4, h=2.0, open_=0., side=1, col=SCREEN, seed=2):
    """one gate leaf, hinged at `at` and running to its own +x: tube frame, middle bar, brace, screen on its left (side=1), a wheel under the free end,
    a drop bar. The chain is for whoever has two leaves (chain())"""
    s, c = Shape(name), Shape(name + "_Screen"); r = random.Random(seed); f = [(r.uniform(.7, 1.6), r.uniform(0, 6)) for _ in range(4)]
    with s.at(at, yaw + open_), c.at(at, yaw + open_):
        z0, z1 = .16, h - .04; s.tube([(.08, 0, z0), (w, 0, z0), (w, 0, z1), (.08, 0, z1)], .026, STEEL, 8, loop=True); s.rod((w / 2, 0, z0), (w / 2, 0, z1), .022, STEEL); s.rod((.08, 0, h * .52), (w, 0, h * .52), .020, STEEL); s.rod((.1, 0, z1 - .05), (w / 2, 0, h * .54), .013, STEEL, 5); s.rod((w - .02, 0, z1 - .05), (w / 2, 0, h * .54), .013, STEEL, 5)
        [s.rod((.0, 0, z), (.0, 0, z + .10), .045, CHROME, 10) for z in (.35, h - .35)]; [s.bar((0, 0, z + .05), (.10, 0, z + .05), .05, .05, CHROME) for z in (.35, h - .35)]
        s.wheel((w - .28, 0, .10), .10, .05, n=14); s.bar((w - .28, -.05, .10), (w - .28, -.05, .24), .05, .02, DARK); s.bar((w - .28, .05, .10), (w - .28, .05, .24), .05, .02, DARK); s.rod((w - .10, -side * .05, .02), (w - .10, -side * .05, 1.1), .016, STEEL); [s.box((w - .10, -side * .03, z), (.07, .08, .04), STEEL) for z in (.40, .95)]
        F = lambda i, j: (lerp(.10, w - .03, i), side * (.055 + .03 + .03 * math.sin(math.pi * i) * math.sin(math.pi * j) + .012 * sum(math.sin(i * w * a * 5 + b + j) for a, b in f) + .012 * math.cos(i * w / .5 * 2 * math.pi) * j), lerp(z0 + .03, z1 - .03 - .02 * abs(math.sin(math.pi * i * w / .5)), j)); m = int(w / .14)
        c.cloth((lambda i, j: F(i, 1 - j)) if side > 0 else (lambda i, j: F(i, j)), m, 8, .022, col, paint=lambda i, j: shade(col, .8) if j < .08 or j > .92 else None); [s.rod(F(i * .5 / w, .95), (F(i * .5 / w, .95)[0], F(i * .5 / w, .95)[1] + side * .014, F(i * .5 / w, .95)[2]), .022, CHROME, 8) for i in range(1, int(w / .5) + 1)]
    return s.emit(), c.emit()


def chain(s, pts, r=.030, col=STEEL):
    """a chain of links along a path of points"""
    P = [Vector(p) for p in pts]; k = 0
    for a, b in zip(P, P[1:]):
        n = max(1, int(round((b - a).length / (r * 2.1)))); d = (b - a) / n; t = d.normalized(); u = t.orthogonal().normalized(); w = t.cross(u)
        for i in range(n):
            o = a + d * (i + .5); e = u if k % 2 else w; k += 1; L = r * 1.45; s.tube([tuple(o + t * L * math.cos(x) + e * r * .72 * math.sin(x)) for x in [2 * math.pi * j / 10 for j in range(10)]], r * .24, col, 5, loop=True)


def padlock(s, x, y, z, yaw=0., k=1.):
    with s.at((x, y, z), yaw, k=(k, k, k)): s.box((0, 0, 0), (.075, .035, .065), (.78, .62, .28, 1.), ch=.008); s.tube([(-.024, 0, .03), (-.024, 0, .075), (-.012, 0, .092), (.012, 0, .092), (.024, 0, .075), (.024, 0, .03)], .008, CHROME, 8); s.rod((0, -.019, -.012), (0, .019, -.012), .008, BLACK, 8)


def sign_board(s, c, w, h, yaw, band=BLUE, rows=(.55, .8, .4), posts=False, col=WHITE):
    """a plain sign: a framed board with a coloured band across its head and pale bars where words would be; faces its own -y. No letters"""
    with s.at(c, yaw):
        s.box((0, 0, 0), (w, .03, h), col, ch=0); [s.box((0, 0, k * (h / 2 - .015)), (w + .03, .055, .035), GREY, ch=0) for k in (-1, 1)]; [s.box((k * (w / 2 - .0), 0, 0), (.035, .055, h), GREY, ch=0) for k in (-1, 1)]
        s.box((0, -.022, h * .29), (w - .08, .02, h * .30), band, ch=0); s.box((-w * .37, -.036, h * .29), (h * .20, .015, h * .20), col, ch=0); n = len(rows)
        for i, k in enumerate(rows): s.box((-w * .46 + w * .92 * k / 2, -.021, h * (.02 - .38 * (i + .5) / n)), (w * .92 * k, .014, h * .20 / n * 1.1), shade(GREY, .8), ch=0)
        if posts: [s.box((k * w * .42, .06, -h * .5 - .35), (.10, .09, h + 1.3), WOOD) for k in (-1, 1)]


def silt_fence(name, pts, z=lambda x, y: 0., h=.62, col=(.16, .16, .17, 1.), seed=3):
    """a knee-high black silt fence on wooden stakes, slack between them, its foot buried"""
    s = Shape(name); r = random.Random(seed)
    for p, q in zip(pts, pts[1:]):
        L, d, n = _run(p, q); N = max(1, int(round(L / 1.8))); at = lambda u, o, v: (p[0] + d[0] * u + n[0] * o, p[1] + d[1] * u + n[1] * o, z(p[0] + d[0] * u + n[0] * o, p[1] + d[1] * u + n[1] * o) + v); lean = [r.uniform(-.09, .09) for _ in range(N + 1)]; dip = [r.uniform(.05, .20) for _ in range(N)]
        for i in range(N + 1): u = L * i / N; s.bar(at(u, -.03, -.2), at(u, -.03 + lean[i], h + .12), .045, .045, WOOD)
        def F(a, b):
            u = a * L; i = min(N - 1, int(a * N)); f = a * N - i; o = lerp(lean[i], lean[i + 1], f); return at(u, o * b + .10 * math.sin(math.pi * f) * b * (1 - b) * 2 + .02, lerp(-.04, h - dip[i] * math.sin(math.pi * f), b))
        s.cloth(F, N * 4, 2, .02, col); s.tube([at(L * i / (N * 3), .10 + .03 * math.sin(i * 2.3), .0) for i in range(0, N * 3 + 1, 3)], .07, EARTH, 5)
    return s.emit()


def container(name, at, yaw=0., L=6.06, col=(.62, .66, .68, 1.)):
    """a shipping container for the tools: corrugated sides, corner posts and castings, its doors with their bars at the +x end"""
    s = Shape(name); W, H = 2.44, 2.59
    with s.at(at, yaw):
        def wave(n, d=.036): return [q for i in range(n) for q in ((i / n, 0.), ((i + .32) / n, 0.), ((i + .5) / n, d), ((i + .82) / n, d))] + [(1., 0.)]
        for k in (-1, 1): P = [(lerp(-L / 2 + .08, L / 2 - .08, a), k * (W / 2 - .05 + b)) for a, b in wave(int(L / .28))]; s.prism(P + [(x, k * (W / 2 - .09)) for x in (L / 2 - .08, -L / 2 + .08)], H - .34, col, 'z', (0, 0, H / 2)); [s.box((0, k * (W / 2 - .04), z), (L, .09, .13), shade(col, .9), ch=.01) for z in (.10, H - .06)]
        P = [(-L / 2 + .05 - b, lerp(-W / 2 + .08, W / 2 - .08, a)) for a, b in wave(8)]; s.prism(P + [(-L / 2 + .09, W / 2 - .08), (-L / 2 + .09, -W / 2 + .08)], H - .34, col, 'z', (0, 0, H / 2)); s.box((0, 0, H - .06), (L - .1, W - .1, .05), shade(col, 1.05), ch=0); s.box((0, 0, .12), (L - .1, W - .1, .08), DARK, ch=0)
        for x in (-1, 1):
            [s.box((x * (L / 2 - .05), k * (W / 2 - .05), H / 2), (.12, .12, H), shade(col, .9), ch=.01) for k in (-1, 1)]; [s.box((x * (L / 2 - .08), k * (W / 2 - .07), z), (.19, .18, .14), shade(col, .75), ch=.01) for k in (-1, 1) for z in (.07, H - .06)]; [s.box((x * (L / 2 - .05), 0, z), (.11, W, .13), shade(col, .9), ch=.01) for z in (.10, H - .06)]
        for k in (-1, 1): s.box((L / 2 - .01, k * .57, H / 2), (.05, 1.11, H - .32), col, ch=.01); [s.box((L / 2 + .02, k * .57, z), (.02, .98, .05), shade(col, .85), ch=0) for z in (.55, 1.05, 1.55, 2.05)]; [s.rod((L / 2 + .05, k * y, .16), (L / 2 + .05, k * y, H - .14), .022, STEEL, 8) for y in (.28, .82)]; [s.bar((L / 2 + .07, k * y, 1.12), (L / 2 + .07, k * (y + .24), 1.09), .025, .05, STEEL) for y in (.28, .60)]; [s.box((L / 2 + .02, k * (W / 2 - .06), z), (.05, .09, .14), STEEL, ch=0) for z in (.4, .95, 1.6, 2.2)]
    return s.emit()


def flood_pole(name, at, yaw=0., h=8.5, col=(.34, .27, .21, 1.)):
    """a site pole with two floodlights on a yoke"""
    s = Shape(name)
    with s.at(at, yaw):
        s.rod((0, 0, -.4), (0, 0, h), .13, col, 12, r2=.095); s.bar((0, -.80, h - .15), (0, .80, h - .15), .09, .09, STEEL); s.box((.16, 0, 1.6), (.16, .30, .44), GREY); s.rod((.13, .05, 1.8), (.10, .05, h - .3), .022, GREY, 6)
        for k in (-1, 1):
            with s.at((.04, k * .72, h + .08), k * 12, 22): s.box((.10, 0, 0), (.34, .50, .20), DARK, ch=.04); s.box((.13, 0, -.105), (.26, .42, .03), (1., .95, .80, 1.), ch=0); s.box((-.06, 0, -.10), (.06, .10, .22), STEEL)
    return s.emit()
