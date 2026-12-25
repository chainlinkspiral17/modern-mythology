"""deep_out.py - THE OUTDOORS OF HARMONY CREEK, deep enough to be painted from every side.

DRAFT 1 (2026-12-25). The painter sees a set as pale clay with dark edges. Whatever that
clay does not say, it invents, a different thing in each angle. So here a house is a real
Texas tract house of 1987 to 2005 with four real sides, a tree is a trunk that splits and
carries clumps with sky between them, and what lies outside a window runs from the wall
to the horizon.

  make_town_house   a house: thick roof with courses, barge boards that follow the slope, boxed
                    eaves, garage wing with its own gable, porch, recessed windows with curtains
                    on all four sides, doors, gutters, downpipes, chimney, vents, meters, AC
  make_live_oak / make_red_oak / make_crape_myrtle      detail 2 near (16k triangles), 1 (6k), .5 across a street (2k), 0 far (.4k)
  make_hedge / make_shrub / make_shrub_bed / make_grass_tufts
  make_board_fence / make_mailbox / make_street_lamp / make_hydrant / make_ac_unit
  make_roofs_far / make_treeline_far                    the next streets, the woods
  make_window_world      everything one window can see: 'front', 'back' or 'side'

HOUSE FRAME: you stand in front of the house and look at it. u runs to YOUR right, v out of the
house toward you, z up. garage='L' or 'R' is as YOU see it. front is '-Y' (it faces south), '+Y',
'+X', '-X', or a number: the direction it faces in degrees, counter-clockwise from +X.

Everything is one mesh per call (many colours in it), wound outward, deterministic (seed).
  from _props.deep_out import make_town_house, make_window_world
  make_window_world("View_Front", "N", 5.6, 0.0, "front", ground_z=-3.0, seed=4, win=(1.7, 1.48, 1.46))
"""
import math
import random

from . import geometry as G

BRICKS = ((0.62, 0.42, 0.34, 1.0), (0.70, 0.56, 0.46, 1.0), (0.56, 0.40, 0.34, 1.0), (0.74, 0.64, 0.54, 1.0), (0.60, 0.48, 0.42, 1.0))
SIDINGS = ((0.82, 0.78, 0.68, 1.0), (0.72, 0.72, 0.68, 1.0), (0.78, 0.72, 0.62, 1.0), (0.66, 0.68, 0.66, 1.0), (0.84, 0.80, 0.74, 1.0))
ROOFS = ((0.36, 0.32, 0.29, 1.0), (0.40, 0.36, 0.32, 1.0), (0.33, 0.32, 0.32, 1.0), (0.42, 0.35, 0.29, 1.0))
TRIM = (0.92, 0.90, 0.85, 1.0)
CONCRETE = (0.62, 0.61, 0.58, 1.0)
ASPHALT = (0.31, 0.31, 0.33, 1.0)
GRASS = (0.35, 0.46, 0.26, 1.0)
MULCH = (0.36, 0.27, 0.21, 1.0)
WOOD = (0.58, 0.48, 0.37, 1.0)
BARK = (0.36, 0.30, 0.25, 1.0)
LEAF = ((0.24, 0.36, 0.20, 1.0), (0.28, 0.40, 0.22, 1.0), (0.21, 0.32, 0.19, 1.0))
GLASS_DARK = (0.24, 0.28, 0.33, 1.0)
GLASS_LIT = (0.98, 0.84, 0.54, 1.0)
CURTAIN = (0.80, 0.78, 0.72, 1.0)
CURTAIN_LIT = (0.98, 0.88, 0.66, 1.0)
IRON = (0.20, 0.20, 0.22, 1.0)
GALV = (0.70, 0.71, 0.72, 1.0)
SHUTTERS = ((0.24, 0.30, 0.30, 1.0), (0.34, 0.24, 0.20, 1.0), (0.22, 0.26, 0.34, 1.0), (0.30, 0.32, 0.26, 1.0))
DOORS = ((0.42, 0.22, 0.18, 1.0), (0.26, 0.34, 0.36, 1.0), (0.40, 0.30, 0.22, 1.0), (0.24, 0.24, 0.26, 1.0))


def dim(c, k):
    return (min(1.0, c[0] * k), min(1.0, c[1] * k), min(1.0, c[2] * k), c[3] if len(c) > 3 else 1.0)


# ======================================================================
# A shape made of many parts in many colours: one mesh at the end
# ======================================================================
class Shape:
    """Parts are given in a frame of their own (T: local point -> world point); emit(name) makes one mesh."""

    def __init__(self, T=None, share=None):
        self.T = T or (lambda p: p)
        self.V, self.F, self.C, self.M = share or ([], [], [], set())        # M: faces shaded smooth

    def sub(self, P):
        """a frame inside this one: P takes a local point to this frame's point"""
        T = self.T
        return Shape(lambda p: T(P(p)), (self.V, self.F, self.C, self.M))

    def at(self, x, y, z=0.0, yaw=0.0):
        c, s = math.cos(yaw), math.sin(yaw)
        return self.sub(lambda p: (x + p[0] * c - p[1] * s, y + p[0] * s + p[1] * c, z + p[2]))

    # -- the two ways in
    def solid(self, verts, faces, cols, smooth=False):
        """a closed shell whose faces agree with each other: turned outward as a whole"""
        w = [self.T(p) for p in verts]
        n = float(len(w))
        cx, cy, cz = sum(p[0] for p in w) / n, sum(p[1] for p in w) / n, sum(p[2] for p in w) / n
        vol = 0.0
        for f in faces:
            a = w[f[0]]
            ax, ay, az = a[0] - cx, a[1] - cy, a[2] - cz
            for i in range(1, len(f) - 1):
                b, c = w[f[i]], w[f[i + 1]]
                bx, by, bz, dx, dy, dz = b[0] - cx, b[1] - cy, b[2] - cz, c[0] - cx, c[1] - cy, c[2] - cz
                vol += ax * (by * dz - bz * dy) + ay * (bz * dx - bx * dz) + az * (bx * dy - by * dx)
        self._put(w, faces, cols, vol < 0.0, smooth)

    def sheet(self, verts, faces, cols, out):
        """open faces, each turned toward `out` (a direction in this frame)"""
        w = [self.T(p) for p in verts]
        o, d = self.T((0.0, 0.0, 0.0)), self.T(out)
        o = (d[0] - o[0], d[1] - o[1], d[2] - o[2])
        F = []
        for f in faces:
            nx = ny = nz = 0.0
            for i in range(len(f)):
                a, b = w[f[i]], w[f[(i + 1) % len(f)]]
                nx += (a[1] - b[1]) * (a[2] + b[2])
                ny += (a[2] - b[2]) * (a[0] + b[0])
                nz += (a[0] - b[0]) * (a[1] + b[1])
            F.append(list(f) if nx * o[0] + ny * o[1] + nz * o[2] >= 0.0 else list(reversed(f)))
        self._put(w, F, cols, False)

    def _put(self, w, faces, cols, turn, smooth=False):
        b = len(self.V)
        self.V.extend(w)
        if smooth: self.M.update(range(len(self.F), len(self.F) + len(faces)))
        many = isinstance(cols, list)
        for k, f in enumerate(faces):
            self.F.append([b + i for i in (reversed(f) if turn else f)])
            self.C.append(cols[k] if many else cols)

    # -- solids
    def box(self, u0, u1, v0, v1, z0, z1, col, skip=()):
        if u0 > u1: u0, u1 = u1, u0
        if v0 > v1: v0, v1 = v1, v0
        if z0 > z1: z0, z1 = z1, z0
        p = [(u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0), (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)]
        f = {'-z': (0, 3, 2, 1), '+z': (4, 5, 6, 7), '-v': (0, 1, 5, 4), '+v': (2, 3, 7, 6), '-u': (3, 0, 4, 7), '+u': (1, 2, 6, 5)}
        self.solid(p, [list(q) for k, q in f.items() if k not in skip], col)

    def prism(self, poly, axis, a, b, col, side=None, ends=None):
        """poly in the plane across `axis` ('u': (v, z), 'v': (u, z), 'z': (u, v)) run from a to b. side: a colour per edge"""
        n = len(poly)
        pt = {'u': lambda p, q, t: (t, p, q), 'v': lambda p, q, t: (p, t, q), 'z': lambda p, q, t: (p, q, t)}[axis]
        V = [pt(p, q, a) for p, q in poly] + [pt(p, q, b) for p, q in poly]
        F = [list(reversed(range(n))), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
        C = [ends or col, ends or col] + [(side[i] if side else col) for i in range(n)]
        self.solid(V, F, C)

    def tube(self, path, r, col, seg=6):
        """a line with a thickness; r one radius, or one for each point"""
        rr = r if isinstance(r, (list, tuple)) else [r] * len(path)
        V, n = [], len(path)
        prev = None
        for i, p in enumerate(path):
            a, b = path[max(i - 1, 0)], path[min(i + 1, n - 1)]
            t = _unit((b[0] - a[0], b[1] - a[1], b[2] - a[2]))
            if prev is None:
                up = (0.0, 0.0, 1.0) if abs(t[2]) < 0.9 else (1.0, 0.0, 0.0)
                u = _unit(_cross(t, up))
            else:
                d = prev[0] * t[0] + prev[1] * t[1] + prev[2] * t[2]
                u = _unit((prev[0] - d * t[0], prev[1] - d * t[1], prev[2] - d * t[2]))
            prev = u
            w = _cross(u, t)
            for s in range(seg):
                th = 2.0 * math.pi * s / seg
                c, k = math.cos(th) * rr[i], math.sin(th) * rr[i]
                V.append((p[0] + u[0] * c + w[0] * k, p[1] + u[1] * c + w[1] * k, p[2] + u[2] * c + w[2] * k))
        F = [[i * seg + s, i * seg + (s + 1) % seg, (i + 1) * seg + (s + 1) % seg, (i + 1) * seg + s] for i in range(n - 1) for s in range(seg)]
        F += [list(reversed(range(seg))), [(n - 1) * seg + s for s in range(seg)]]
        w = [self.T(q) for q in V]                       # judged ring by ring: a bent tube has no middle
        # orient by the first ring's outward direction
        c0 = self.T(path[0])
        f = F[0]
        nrm = _cross(_sub(w[f[1]], w[f[0]]), _sub(w[f[3]], w[f[0]]))
        mid = ((w[f[0]][0] + w[f[1]][0]) / 2, (w[f[0]][1] + w[f[1]][1]) / 2, (w[f[0]][2] + w[f[1]][2]) / 2)
        o = _sub(mid, c0)
        self._put(w, F, col, nrm[0] * o[0] + nrm[1] * o[1] + nrm[2] * o[2] < 0.0, smooth=seg > 4)

    def lathe(self, u, v, z, prof, col, seg=12):
        """prof [(radius, height)] from the bottom to the top round the vertical through (u, v)"""
        V, R = [], []
        for r, h in prof:
            if r < 1e-6:
                R.append([len(V)]); V.append((u, v, z + h))
            else:
                R.append(list(range(len(V), len(V) + seg)))
                V.extend((u + r * math.cos(2 * math.pi * s / seg), v + r * math.sin(2 * math.pi * s / seg), z + h) for s in range(seg))
        F, C = [], []
        for k, (a, b) in enumerate(zip(R, R[1:])):
            c = col[k] if isinstance(col, list) else col
            for s in range(seg):
                q = (s + 1) % seg
                f = ([a[0], b[q], b[s]] if len(a) == 1 else [a[s], a[q], b[0]] if len(b) == 1 else [a[s], a[q], b[q], b[s]])
                if len(a) == 1 and len(b) == 1: continue
                F.append(f); C.append(c)
        if len(R[0]) > 1: F.append(list(reversed(R[0]))); C.append(col[0] if isinstance(col, list) else col)
        if len(R[-1]) > 1: F.append(list(R[-1])); C.append(col[-1] if isinstance(col, list) else col)
        self.solid(V, F, C)

    def cyl(self, u, v, z0, z1, r, col, seg=10):
        self.lathe(u, v, z0, [(r, 0.0), (r, z1 - z0)], col, seg)

    def blob(self, c, r, col, rnd, noise=0.2, fine=1, flat_below=None):
        """a lump: a ball of 20 (fine 0), 80 (1) or 320 (2) triangles, pushed about"""
        P, F = _ico(fine)
        rx, ry, rz = r if isinstance(r, (list, tuple)) else (r, r, r)
        V = []
        for p in P:
            k = 1.0 + (rnd.random() - 0.5) * 2.0 * noise
            z = c[2] + p[2] * rz * k
            V.append((c[0] + p[0] * rx * k, c[1] + p[1] * ry * k, z if flat_below is None else max(z, flat_below)))
        self.solid(V, F, col, smooth=True)                              # shared corners: a quarter of the file for a tree

    def emit(self, name):
        if G.bpy is None or not self.F: return None
        import array
        me = G.bpy.data.meshes.new(name + "_mesh")
        faces, cols, soft = [], [], []
        for q, (f, c) in enumerate(zip(self.F, self.C)):                # points that fell together (the hip where two slopes meet)
            g = []
            for i in f:
                if not g or (self.V[i] != self.V[g[-1]]): g.append(i)
            if len(g) > 1 and self.V[g[0]] == self.V[g[-1]]: g.pop()
            if len(g) >= 3: faces.append(g); cols.append(c); soft.append(q in self.M)
        me.from_pydata(self.V, [], faces)
        if hasattr(me, "vertex_colors"):
            layer = me.vertex_colors.new(name="Col") if not me.vertex_colors else me.vertex_colors["Col"]
        else:
            layer = me.color_attributes.new("Col", 'BYTE_COLOR', 'CORNER')
        flat = array.array('f')
        for f, c in zip(faces, cols):
            flat.extend((c[0], c[1], c[2], c[3] if len(c) > 3 else 1.0) * len(f))
        layer.data.foreach_set("color", flat)
        me.polygons.foreach_set("use_smooth", soft)
        try: me.color_attributes.active_color_name = "Col"
        except Exception: pass
        me.update()
        ob = G.bpy.data.objects.new(name, me)
        G.bpy.context.collection.objects.link(ob)
        return ob


def _sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _unit(a):
    l = math.sqrt(a[0] ** 2 + a[1] ** 2 + a[2] ** 2) or 1.0
    return (a[0] / l, a[1] / l, a[2] / l)


_ICO = {}


def _ico(n):
    if n in _ICO: return _ICO[n]
    if n == 0:
        t = (1 + 5 ** .5) / 2
        P = [_unit(p) for p in ((-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1))]
        F = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8],
             [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]
    else:
        P, F0 = _ico(n - 1)
        P, F, mid = list(P), [], {}

        def m(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid:
                mid[k] = len(P)
                P.append(_unit(((P[a][0] + P[b][0]) / 2, (P[a][1] + P[b][1]) / 2, (P[a][2] + P[b][2]) / 2)))
            return mid[k]
        for a, b, c in F0:
            x, y, z = m(a, b), m(b, c), m(c, a)
            F += [[a, x, z], [b, y, x], [c, z, y], [x, y, z]]
    _ICO[n] = (P, F)
    return _ICO[n]


def _facing(front):
    """the direction a house faces, in radians counter-clockwise from +X"""
    if isinstance(front, (int, float)): return math.radians(front)
    return math.radians({'+X': 0.0, '+Y': 90.0, '-X': 180.0, '-Y': -90.0}[front.upper()])


def _house_frame(cx, cy, z0, front):
    """(u right as you look at the front, v out toward you, z) -> world"""
    a = _facing(front)
    nx, ny = math.cos(a), math.sin(a)
    return lambda p: (cx - ny * p[0] + nx * p[1], cy + nx * p[0] + ny * p[1], z0 + p[2])


# ======================================================================
# HOUSES
# ======================================================================
def _window(S, a, zb, w, h, *, rnd, lit=False, detail=2, shutter=None, kind=None, trim=TRIM, deep=0.42):
    """a double-hung window in the wall frame S (a along the wall, o out of it, z): the hole's sides, the sash set back in
    it, the bars, and behind the glass a curtain half drawn, a blind half down or a sheer; then the dark or the lamp light"""
    a0, a1, z0, z1 = a - w / 2, a + w / 2, zb, zb + h
    back = GLASS_LIT if lit else GLASS_DARK
    cur = CURTAIN_LIT if lit else CURTAIN
    side = dim(trim, 0.86)
    S.sheet([(a0, 0, z0), (a0, -deep, z0), (a0, -deep, z1), (a0, 0, z1)], [[0, 1, 2, 3]], side, (1, 0, 0))
    S.sheet([(a1, 0, z0), (a1, -deep, z0), (a1, -deep, z1), (a1, 0, z1)], [[0, 1, 2, 3]], side, (-1, 0, 0))
    S.sheet([(a0, 0, z0), (a1, 0, z0), (a1, -deep, z0), (a0, -deep, z0)], [[0, 1, 2, 3]], side, (0, 0, 1))
    S.sheet([(a0, 0, z1), (a1, 0, z1), (a1, -deep, z1), (a0, -deep, z1)], [[0, 1, 2, 3]], side, (0, 0, -1))
    S.sheet([(a0, -deep, z0), (a1, -deep, z0), (a1, -deep, z1), (a0, -deep, z1)], [[0, 1, 2, 3]], back, (0, 1, 0))
    if detail == 0: return
    f, o0, o1 = 0.06, -0.13, -0.06                                   # the sash
    for q in ((a0, a0 + f, z0, z1), (a1 - f, a1, z0, z1), (a0 + f, a1 - f, z0, z0 + f), (a0 + f, a1 - f, z1 - f, z1)):
        S.box(q[0], q[1], o0, o1, q[2], q[3], trim, skip=('-v',))
    zm = (z0 + z1) / 2
    S.box(a0 + f, a1 - f, o0, o1 + 0.01, zm - 0.03, zm + 0.03, trim, skip=('-v', '-u', '+u'))         # where the sashes meet
    nv = max(1, int(round(w / 0.42)) - 1) if detail > 1 else (1 if w > 0.7 else 0)
    for k in range(nv):
        x = a0 + w * (k + 1) / (nv + 1)
        S.box(x - 0.014, x + 0.014, o0 + 0.01, o1 - 0.012, z0 + f, z1 - f, trim, skip=('-v', '-z', '+z'))
    if detail > 1:
        for z in ((z0 + zm) / 2, (zm + z1) / 2):
            S.box(a0 + f, a1 - f, o0 + 0.01, o1 - 0.012, z - 0.014, z + 0.014, trim, skip=('-v', '-u', '+u'))
    # what hangs behind it
    kind = kind or rnd.choice(('drapes', 'drapes', 'blind', 'sheer', 'blind'))
    if kind in ('drapes', 'sheer'):
        share = (0.30 + 0.08 * rnd.random()) if kind == 'drapes' else 0.5
        folds = 4 if detail > 1 else 2
        for sgn in (-1, 1):
            n = folds * 2
            x0 = a0 if sgn < 0 else a1
            pts = [(x0 - sgn * w * share * i / n, -0.24 + (0.035 if i % 2 else -0.035)) for i in range(n + 1)]
            V = [(x, y, z0 + 0.02) for x, y in pts] + [(x, y, z1) for x, y in pts]
            S.sheet(V, [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)], [cur if i % 2 else dim(cur, 0.86) for i in range(n)], (0, 1, 0))
    else:
        low = z0 + h * rnd.choice((0.35, 0.45, 0.58, 0.12))
        n = max(3, int((z1 - low) / (0.09 if detail > 1 else 0.2)))
        for i in range(n):
            z = z1 - (z1 - low) * (i + 1) / n
            t = (z1 - low) / n
            S.sheet([(a0 + 0.02, -0.20, z), (a1 - 0.02, -0.20, z), (a1 - 0.02, -0.235, z + t * .92), (a0 + 0.02, -0.235, z + t * .92)], [[0, 1, 2, 3]], cur, (0, 1, 0))
        S.box(a0 + 0.02, a1 - 0.02, -0.235, -0.19, low - 0.035, low, dim(cur, 0.9))
    # the trim on the wall: jambs, head with a cap, the sill
    t = 0.09
    for q in ((a0 - t, a0, z0 - 0.02, z1 + t), (a1, a1 + t, z0 - 0.02, z1 + t), (a0, a1, z1, z1 + t)):
        S.box(q[0], q[1], -0.02, 0.035, q[2], q[3], trim, skip=('-v',))
    if detail > 1: S.box(a0 - t - 0.03, a1 + t + 0.03, -0.02, 0.07, z1 + t, z1 + t + 0.05, trim, skip=('-v',))
    S.box(a0 - t - 0.04, a1 + t + 0.04, -0.06, 0.09, z0 - 0.08, z0, trim)
    if shutter:
        sw = min(0.42, w * 0.34)
        for sgn in (-1, 1):
            x = (a0 - t - 0.03 - sw) if sgn < 0 else (a1 + t + 0.03)
            S.box(x, x + sw, 0.0, 0.05, z0 - 0.04, z1 + 0.06, shutter, skip=('-v',))
            if detail > 1:
                for m0, m1 in ((z0 + 0.04, zm - 0.04), (zm + 0.04, z1 - 0.02)):
                    n = 6
                    for i in range(n):
                        z = m0 + (m1 - m0) * i / n
                        S.sheet([(x + 0.05, 0.085, z), (x + sw - 0.05, 0.085, z), (x + sw - 0.05, 0.052, z + (m1 - m0) / n), (x + 0.05, 0.052, z + (m1 - m0) / n)], [[0, 1, 2, 3]], dim(shutter, 1.25), (0, 1, 0))


def _wall(S, a0, a1, z0, z1, holes, style, col, detail, rnd, top=None):
    """a wall in the wall frame: courses of lap siding, or brick with a scatter of bricks standing out; holes [(a, zb, w, h)].
    top(a) -> z: the slope that cuts it off (a gable end)"""
    lap = 0.20 if detail > 1 else 0.40
    dark = dim(col, 0.70)

    def spans(z, z2):
        cut = sorted((h[0] - h[2] / 2, h[0] + h[2] / 2) for h in holes if h[1] < z2 - 1e-4 and h[1] + h[3] > z + 1e-4)
        x, out = a0, []
        for p, q in cut:
            if p > x + 1e-4: out.append((x, min(p, a1)))
            x = max(x, q)
        if x < a1 - 1e-4: out.append((x, a1))
        return out
    zs = {z0, z1}
    for h in holes: zs |= {max(z0, min(z1, h[1])), max(z0, min(z1, h[1] + h[3]))}
    if style == 'siding' and detail > 0:
        k = 1
        while z0 + k * lap < z1 - 0.02: zs.add(z0 + k * lap); k += 1
    zs = sorted(zs)
    for z, z2 in zip(zs, zs[1:]):
        if z2 - z < 1e-4: continue
        n = math.floor((z - z0) / lap + 1e-6)
        ob, ot = (0.022 * (1 - ((q - z0) / lap - n)) for q in (z, z2)) if style == 'siding' and detail > 0 else (0.0, 0.0)
        for x, x2 in spans(z, z2):
            S.sheet([(x, ob, z), (x2, ob, z), (x2, ot, z2), (x, ot, z2)], [[0, 1, 2, 3]], col, (0, 1, 0))
            if style == 'siding' and detail > 0 and abs((z - z0) / lap - n) < 1e-4 and z > z0:
                S.sheet([(x, ob, z), (x2, ob, z), (x2, 0.0, z - 0.024), (x, 0.0, z - 0.024)], [[0, 1, 2, 3]], dark, (0, 1, -.5))
    if style == 'brick' and detail > 1:
        area = (a1 - a0) * (z1 - z0)
        for _ in range(int(area * 0.55)):                           # little groups of bricks, as a draughtsman hints at a wall
            gx, gz = rnd.uniform(a0, a1 - 0.6), z0 + 0.081 * int(rnd.uniform(0, (z1 - z0) / 0.081 - 4))
            for r in range(rnd.choice((2, 3, 3))):
                for c in range(rnd.choice((1, 2, 2, 3))):
                    x = gx + c * 0.225 + (0.11 if r % 2 else 0.0)
                    z = gz + r * 0.081
                    if x + 0.21 > a1 or any(h[0] - h[2] / 2 - 0.12 < x + 0.21 and h[0] + h[2] / 2 + 0.12 > x and h[1] - 0.1 < z + 0.07 and h[1] + h[3] + 0.25 > z for h in holes): continue
                    S.box(x, x + 0.21, 0.0, 0.014, z, z + 0.066, dim(col, rnd.choice((0.80, 0.88, 1.12))), skip=('-v',))
    if style == 'brick' and detail > 0:                               # a course of standing bricks over each hole
        for h in holes:
            n = max(3, int(h[2] / 0.085)) if detail > 1 else 0
            z = h[1] + h[3] + 0.09
            if z + 0.2 > z1 or h[2] > 7: continue
            for i in range(n):
                x = h[0] - h[2] / 2 - 0.09 + (h[2] + 0.18) * i / n
                S.box(x + 0.008, x + (h[2] + 0.18) / n - 0.008, 0.0, 0.028, z, z + 0.19, dim(col, 0.90 if i % 2 else 1.06), skip=('-v',))


def _gable_wall(S, half, z0, p, style, col, detail, vent=True):
    """the triangle under a gable, in the wall frame, its middle at a = 0"""
    H = half * p
    lap = 0.20 if detail > 1 else 0.40
    if style == 'siding' and detail > 0:
        n = int(H / lap)
        for k in range(n + 1):
            z, z2 = k * lap, min(H, (k + 1) * lap)
            b, t = half - z / p, max(0.0, half - z2 / p)
            if b < 0.02: break
            S.sheet([(-b, 0.022, z0 + z), (b, 0.022, z0 + z), (t, 0.0, z0 + z2), (-t, 0.0, z0 + z2)], [[0, 1, 2, 3]], col, (0, 1, 0))
            S.sheet([(-b, 0.022, z0 + z), (b, 0.022, z0 + z), (b, 0.0, z0 + z - 0.024), (-b, 0.0, z0 + z - 0.024)], [[0, 1, 2, 3]], dim(col, 0.7), (0, 1, -.5))
    else:
        S.sheet([(-half, 0.0, z0), (half, 0.0, z0), (0.0, 0.0, z0 + H)], [[0, 1, 2]], col, (0, 1, 0))
    if vent and detail > 0:                                           # the louvre
        w, h, z = 0.27, 0.62, z0 + H * 0.42
        S.box(-w - 0.07, w + 0.07, 0.0, 0.05, z - 0.07, z + h + 0.07, TRIM, skip=('-v',))
        for i in range(5):
            q = z + h * i / 5
            S.sheet([(-w, 0.095, q), (w, 0.095, q), (w, 0.052, q + h / 5), (-w, 0.052, q + h / 5)], [[0, 1, 2, 3]], dim(TRIM, 0.72), (0, 1, 0))


def _roof_gable(S, half, H, p, s0, s1, col, detail, *, e=0.45, t=0.17, gut=True, rake=0.32, near_only=False, s_back=None):
    """a gable roof in the frame (across x, along s, z): two thick slabs with shingle courses, the ridge cap, the barge boards
    that follow the slope, fascia, boxed eave and gutter. Its lower face passes the walls' top (H) at x = half. s0..s1 are
    the WALLS' ends; the slabs run `rake` past them (near_only: only past s1)"""
    a, b = s0 - (0.0 if near_only else rake), s1 + rake
    R, xe = H + half * p, half + e
    n = max(3, int(round(xe / (0.30 if detail > 1 else 0.62)))) if detail else 1
    st = 0.028 if detail else 0.0
    top = lambda x: H + (half - x) * p + t
    dark = dim(col, 0.74)
    for sg in (-1, 1):
        poly, side = [(0.0, R), (sg * xe, H - e * p)], [dim(col, 0.6), TRIM]
        for k in range(n):
            x, x2 = xe * (1 - k / n), xe * (1 - (k + 1) / n)
            poly += [(sg * x, top(x) + st), (sg * x2, top(x2))]
            side += [dim(col, 0.94 + 0.10 * ((k * 7) % 3) / 2), dark]
        S.prism(poly, 'v', a, b, col, side=side, ends=TRIM)
        z = H - e * p
        S.box(sg * xe, sg * (xe + 0.035), a - 0.02, b + 0.02, z - 0.05, top(xe) + 0.005, TRIM)                       # fascia
        S.box(sg * half, sg * xe, max(a, s0 - 0.02), min(b, s1 + 0.02), z - 0.05, z - 0.02, dim(TRIM, 0.9))          # the boxed eave
        if gut: _gutter(S, sg * (xe + 0.035), a, b, z + 0.02, sg)
        for q, d in ((b, 1),) if near_only else ((b, 1), (a, -1)):                                                   # barge boards
            S.prism([(0.0, R + t - 0.0), (sg * (xe + 0.035), top(xe + 0.035)), (sg * (xe + 0.035), top(xe + 0.035) - 0.26), (0.0, R + t - 0.27)], 'v', q, q + d * 0.045, TRIM)
            if detail > 1: S.prism([(0.0, R + t + 0.045), (sg * (xe + 0.05), top(xe + 0.05) + 0.045), (sg * (xe + 0.05), top(xe + 0.05) - 0.02), (0.0, R + t - 0.02)], 'v', q + d * 0.045, q + d * 0.085, dim(TRIM, 0.92))
    c = 0.17
    S.prism([(-c, R + t - c * p + 0.02), (0.0, R + t + 0.01), (c, R + t - c * p + 0.02), (c, R + t - c * p + 0.07), (0.0, R + t + 0.075), (-c, R + t - c * p + 0.07)], 'v', a - 0.01, b + 0.01, dark)


def _gutter(S, x, a, b, z, sg):
    S.prism([(x, z), (x, z - 0.13), (x + sg * 0.08, z - 0.13), (x + sg * 0.125, z - 0.04), (x + sg * 0.125, z), (x + sg * 0.095, z), (x + sg * 0.085, z - 0.05), (x + sg * 0.02, z - 0.05)], 'v', a, b, dim(TRIM, 0.96))


def _roof_hip(S, u0, u1, v0, v1, H, p, col, detail, *, e=0.45, t=0.17, gut=True):
    """a hip roof over the walls u0..u1, v0..v1: one solid from the soffit up, its courses all the way round"""
    U0, U1, V0, V1 = u0 - e, u1 + e, v0 - e, v1 + e
    z0 = H - e * p
    half = min(U1 - U0, V1 - V0) / 2
    n = max(3, int(round(half / (0.30 if detail > 1 else 0.62)))) if detail else 1
    st = 0.028 if detail else 0.0
    rect = lambda i: (min(U0 + i, (U0 + U1) / 2), max(U1 - i, (U0 + U1) / 2), min(V0 + i, (V0 + V1) / 2), max(V1 - i, (V0 + V1) / 2))
    V, F, C = [], [], []

    def ring(r, z):
        b = len(V)
        V.extend([(r[0], r[2], z), (r[1], r[2], z), (r[1], r[3], z), (r[0], r[3], z)])
        return b
    lo = ring(rect(0.0), z0 - 0.05)
    F.append([lo + 3, lo + 2, lo + 1, lo]); C.append(dim(TRIM, 0.9))
    for k in range(n):
        i, j = half * k / n, half * (k + 1) / n
        a = ring(rect(i), z0 + t + i * p + st)
        for q in range(4): F.append([lo + q, lo + (q + 1) % 4, a + (q + 1) % 4, a + q]); C.append(TRIM if k == 0 else dim(col, 0.74))
        lo = ring(rect(j), z0 + t + j * p)
        for q in range(4): F.append([a + q, a + (q + 1) % 4, lo + (q + 1) % 4, lo + q]); C.append(dim(col, 0.94 + 0.10 * ((k * 5 + q) % 3) / 2))
    S.solid(V, F, C)
    r, zr = rect(half), z0 + t + half * p + 0.03
    caps = [((U0, V0), (r[0], r[2])), ((U1, V0), (r[1], r[2])), ((U1, V1), (r[1], r[3])), ((U0, V1), (r[0], r[3]))]
    for (x, y), (x2, y2) in caps:
        S.tube([(x, y, z0 + t + 0.02), (x2, y2, zr)], 0.075, dim(col, 0.74), 5)
    if abs(r[1] - r[0]) + abs(r[3] - r[2]) > 0.05: S.tube([(r[0], r[2], zr), (r[1], r[3], zr)], 0.085, dim(col, 0.74), 5)
    if gut:
        for sg, x in ((-1, U0), (1, U1)): _gutter(S, x, V0, V1, z0 + 0.02, sg)
        T = S.sub(lambda q: (q[1], q[0], q[2]))
        for sg, x in ((-1, V0), (1, V1)): _gutter(T, x, U0, U1, z0 + 0.02, sg)


def _downpipe(S, u, v, z_top, du=0.0, dv=0.0, kick=0.35):
    """from the gutter back to the wall, down it, and a kick at the foot. (du, dv) out of the wall"""
    S.tube([(u + du * 0.5, v + dv * 0.5, z_top), (u + du * 0.42, v + dv * 0.42, z_top - 0.12), (u + du * 0.10, v + dv * 0.10, z_top - 0.42), (u + du * 0.10, v + dv * 0.10, 0.28), (u + du * 0.18, v + dv * 0.18, 0.12), (u + du * (0.18 + kick), v + dv * (0.18 + kick), 0.06)], 0.045, dim(TRIM, 0.94), 4)


def _door(S, a, z0, w, h, col, detail, *, lite=False, side_lite=False, lit=False, glass=False):
    """a panelled door in its frame, set back in the wall (wall frame)"""
    a0, a1 = a - w / 2, a + w / 2
    if glass:                                                         # a sliding patio door: two big panes
        S.box(a0, a1, -0.12, -0.06, z0 + 0.0, z0 + h, GLASS_LIT if lit else GLASS_DARK)
        for x, x2, q, q2 in ((a0, a0 + .07, 0, h), (a1 - .07, a1, 0, h), (a - .05, a + .05, 0, h), (a0, a1, 0, .09), (a0, a1, h - .08, h)): S.box(x, x2, -0.07, -0.02, z0 + q, z0 + q2, TRIM)
        S.box(a - 0.12, a - 0.09, -0.03, 0.02, z0 + 0.95, z0 + 1.25, GALV)
        S.box(a0 + 0.08, a0 + w * 0.26, -0.058, -0.045, z0 + 0.10, z0 + h - 0.1, CURTAIN)
    else:
        S.box(a0, a1, -0.12, -0.07, z0, z0 + h, col)
        rows = ((0.18, 0.62), (0.98, 0.52), (1.62, 0.30)) if not lite else ((0.18, 0.62),)
        for zz, hh in rows if detail else ():
            for sgn in (-1, 1): S.box(a + sgn * w * 0.23 - w * 0.16, a + sgn * w * 0.23 + w * 0.16, -0.07, -0.045, z0 + zz, z0 + zz + hh, dim(col, 1.18), skip=('-v',))
        if lite: S.box(a - w * 0.32, a + w * 0.32, -0.072, -0.05, z0 + 0.98, z0 + 1.88, GLASS_LIT if lit else GLASS_DARK, skip=('-v',))
        S.blob((a + w * 0.40, -0.02, z0 + 0.98), 0.042, (0.74, 0.62, 0.36, 1.0), random.Random(1), 0.0, 1)
        S.box(a + w * 0.36, a + w * 0.44, -0.075, -0.04, z0 + 0.90, z0 + 1.18, (0.70, 0.60, 0.38, 1.0))
    t = 0.11
    for q in ((a0 - t, a0, z0, z0 + h + t), (a1, a1 + t, z0, z0 + h + t), (a0, a1, z0 + h, z0 + h + t)): S.box(q[0], q[1], -0.12, 0.04, q[2], q[3], TRIM)
    S.box(a0 - 0.02, a1 + 0.02, -0.12, 0.07, z0 - 0.03, z0 + 0.02, GALV)


def _garage_door(S, a, w, h, col, detail):
    """a sectional door: four rows of raised panels, the top row of little panes, deep in its frame (wall frame)"""
    a0, a1 = a - w / 2, a + w / 2
    S.box(a0, a1, -0.22, -0.16, 0.0, h, col)
    n = max(4, int(round(w / 0.62))) if detail > 1 else 4
    for r in range(4):
        z = h * r / 4
        S.box(a0, a1, -0.165, -0.148, z - 0.012, z + 0.012, dim(col, 0.62))
        for i in range(n):
            x, x2 = a0 + w * i / n + 0.07, a0 + w * (i + 1) / n - 0.07
            S.box(x, x2, -0.16, -0.125, z + 0.09, z + h / 4 - 0.08, (GLASS_DARK if r == 3 else dim(col, 1.06)), skip=('-v',))
            if r == 3 and detail > 1: S.box((x + x2) / 2 - 0.015, (x + x2) / 2 + 0.015, -0.125, -0.11, z + 0.09, z + h / 4 - 0.08, TRIM)
    S.box(a - 0.09, a + 0.09, -0.125, -0.09, 0.16, 0.20, IRON)
    t = 0.14
    for q in ((a0 - t, a0, 0.0, h + t), (a1, a1 + t, 0.0, h + t), (a0, a1, h, h + t)): S.box(q[0], q[1], -0.22, 0.04, q[2], q[3], TRIM)


def _lantern(S, a, z, lit):
    """a coach lamp on the wall"""
    S.box(a - 0.05, a + 0.05, 0.0, 0.03, z - 0.10, z + 0.12, IRON)
    S.box(a - 0.02, a + 0.02, 0.0, 0.13, z + 0.12, z + 0.15, IRON)
    S.lathe(a, 0.13, z - 0.17, [(0.03, 0.0), (0.055, 0.02), (0.075, 0.24), (0.085, 0.26), (0.03, 0.33), (0.0, 0.36)], [IRON, GLASS_LIT if lit else (0.80, 0.78, 0.70, 1.0), IRON, IRON, IRON], 6)


def _ac(S):
    """a condenser on its pad: the caged coil and the fan's guard"""
    S.box(-0.55, 0.55, -0.55, 0.55, 0.0, 0.09, CONCRETE)
    S.box(-0.40, 0.40, -0.40, 0.40, 0.09, 0.86, (0.66, 0.66, 0.62, 1.0))
    for i in range(6):
        z = 0.17 + i * 0.105
        S.box(-0.425, 0.425, -0.425, 0.425, z, z + 0.05, (0.50, 0.50, 0.48, 1.0))
    for su in (-1, 1):
        for sv in (-1, 1): S.box(su * 0.44 - 0.03, su * 0.44 + 0.03, sv * 0.44 - 0.03, sv * 0.44 + 0.03, 0.09, 0.90, (0.60, 0.60, 0.57, 1.0))
    S.box(-0.46, 0.46, -0.46, 0.46, 0.86, 0.92, (0.62, 0.62, 0.58, 1.0))
    S.lathe(0.0, 0.0, 0.90, [(0.34, 0.0), (0.34, 0.05), (0.30, 0.07), (0.29, 0.02), (0.10, 0.03), (0.09, 0.08), (0.0, 0.09)], [IRON, IRON, IRON, dim(IRON, 0.6), IRON, IRON], 14)
    S.tube([(0.40, 0.25, 0.30), (0.62, 0.25, 0.30), (0.75, 0.25, 0.45)], 0.035, (0.30, 0.30, 0.30, 1.0), 6)


def make_town_house(prefix, cx, cy, front="-Y", *, w=13.0, d=9.0, stories=1, wall=None, stone=None, roof=None, roof_kind="gable", garage="R",
                    porch=True, lit=(), back=True, z0=0.0, join=True, seed=None, detail=2, wing=2.6, wing_w=6.2, door=None, shutters=None,
                    chimney=True, windows=None, yard=True, door_at=None, porch_span=None, patio=True):
    """A Texas tract house. cx, cy: the middle of the MAIN BODY (w x d); the garage wing stands `wing` metres out of the front at
    the side `garage` ('L' / 'R' as you look at the front, or None). stories 1 or 2. wall: the siding's colour, stone: the brick's
    (the front of the ground floor and the wing). roof: its colour, roof_kind 'gable' (ridge along the front) or 'hip'.
    lit: names of windows with a lamp behind them, of F0 F1 (front, ground floor, left to right), U0 U1 U2 (front, upstairs),
    B0.. (back), BU0.., L0.., R0.. (sides), or 'all'. windows: {'U1': dict(w=1.7, h=1.48, u=..., zb=...)} overrides, None drops.
    door_at: the front door's u (default: beside the garage wing); then no F windows are made but those in `windows`.
    porch_span: (u0, u1) the porch roof covers (default: from the wing past the door). A window's dict may also hold side ('F' 'B'
    'L' 'R'), kind ('drapes' 'blind' 'sheer') and deep (how far in its back stands, 0.42).
    detail 2 near, 1 across the street, 0 far roofs. join: one object `prefix` (always so; kept for the caller's wishes).
    Returns a dict in world terms: door, garage_door, windows {name: (x, y, z)}, ridge_z, frame (house frame -> world)."""
    rnd = random.Random(seed if seed is not None else prefix)
    pick = lambda c, k: c[rnd.randrange(len(c))] if k is None else c[k % len(c)] if isinstance(k, int) else k
    wall, stone, roof = pick(SIDINGS, wall), pick(BRICKS, stone), pick(ROOFS, roof)
    sh = pick(SHUTTERS, shutters) if shutters is not False and (shutters is not None or rnd.random() < 0.6) else None
    dcol = pick(DOORS, door)
    S = Shape(_house_frame(cx, cy, z0, front))
    out = {'windows': {}, 'frame': S.T}
    H1, HU, B = 2.80, 2.60, 0.22                                       # ceilings; the slab's height over the ground
    e, p = 0.45, 0.58
    hu, hv = w / 2, d / 2
    two = stories >= 2
    P1 = B + H1                                                       # the ground floor's plate
    P2 = P1 + 0.32 + HU if two else P1
    gs = {'L': -1, 'R': 1}.get(garage)
    gc = gs * (hu - wing_w / 2) if gs else 0.0                        # the wing's middle
    g0, g1 = gc - wing_w / 2, gc + wing_w / 2
    gf = hv + wing
    ground = 'brick'
    det = detail
    on = lambda n: lit == 'all' or 'all' in lit or n in lit

    # the four walls as frames: a to the right as you look AT that wall from outside, o out of it
    WF = S.sub(lambda q: (q[0], hv + q[1], q[2]))
    WB = S.sub(lambda q: (-q[0], -hv - q[1], q[2]))
    WL = S.sub(lambda q: (-hu - q[1], q[0], q[2]))                    # a grows toward the front
    WR = S.sub(lambda q: (hu + q[1], -q[0], q[2]))
    GF = S.sub(lambda q: (gc + q[0], gf + q[1], q[2]))
    sides = {'F': (WF, hu), 'B': (WB, hu), 'L': (WL, hv), 'R': (WR, hv)}

    # -- where the windows go
    W = []                                                            # name, side, a, zb, w, h
    f0, f1 = (g1, hu) if gs == -1 else (-hu, g0) if gs == 1 else (-hu, hu)          # the front's open run
    L = f1 - f0
    door_a = door_at if door_at is not None else (f0 + 1.35 if gs == -1 else f1 - 1.35) if gs else -0.6
    if door_at is not None: pass
    elif gs:
        room = (door_a + 1.1, f1 - 0.5) if gs == -1 else (f0 + 0.5, door_a - 1.1)
        n = 2 if room[1] - room[0] > 3.9 else 1
        for i in range(n): W.append(('F%d' % i, 'F', room[0] + (room[1] - room[0]) * (i + .5) / n, B + 0.75, min(1.7, (room[1] - room[0]) / n - 0.5), 1.45))
    else:
        for i, a in enumerate((-hu + 1.9, -hu + 4.4, 2.2, hu - 1.9)[:4 if w > 11 else 3]):
            if abs(a - door_a) > 1.5: W.append(('F%d' % len(W), 'F', a, B + 0.75, 1.5, 1.45))
    W += [('B0', 'B', -hu + 1.7, B + 0.85, 1.4, 1.25), ('B1', 'B', hu - 1.8, B + 0.75, 1.6, 1.45), ('B2', 'B', hu - 4.2, B + 0.75, 1.3, 1.45)]
    W += [('L0', 'L', -d * 0.24, B + 0.85, 1.2, 1.25), ('R0', 'R', d * 0.24, B + 0.85, 1.2, 1.25)]
    if gs != -1: W.append(('L1', 'L', d * 0.26, B + 0.85, 1.2, 1.25))
    if gs != 1: W.append(('R1', 'R', -d * 0.26, B + 0.85, 1.2, 1.25))
    if two:
        zu = P1 + 0.32 + 0.72
        for i, a in enumerate((-hu + 1.9, 0.0, hu - 1.9)): W.append(('U%d' % i, 'F', a, zu, 1.3 if i != 1 else 1.0, 1.45))
        for i, a in enumerate((-hu + 2.0, 0.2, hu - 2.2)): W.append(('BU%d' % i, 'B', a, zu, 1.3 if i != 1 else 0.8, 1.35 if i != 1 else 0.9))
        W += [('LU0', 'L', 0.0, zu, 1.1, 1.35), ('RU0', 'R', 0.0, zu, 1.1, 1.35)]
    back_door = (0.4, 1.9)                                            # middle, width of the patio door
    if chimney and roof_kind == 'gable': ch = -gs if gs else 1
    else: ch = 0
    WW = {}
    for n, s, a, zb, ww, hh in W:
        o = (windows or {}).get(n, {})
        if o is None: continue
        WW[n] = [s, o.get('u', a), o.get('zb', zb), o.get('w', ww), o.get('h', hh), o.get('kind'), o.get('deep', .42)]
    if windows:
        for n, o in windows.items():
            if o and n not in WW: WW[n] = [o.get('side', 'F'), o['u'], o['zb'], o['w'], o['h'], o.get('kind'), o.get('deep', .42)]
    if ch: WW = {n: q for n, q in WW.items() if not (q[0] == ('R' if ch > 0 else 'L') and abs(q[1]) < 1.35 and not (windows and n in windows))}

    # -- walls
    def body(side, za, zb, style, col):
        F, half = sides[side]
        holes = [(q[1], q[2], q[3], q[4]) for q in WW.values() if q[0] == side and za - .01 <= q[2] < zb]
        if side == 'F' and za < 1: holes += [(door_a, B, 1.0, 2.1)] + ([(gc, 0.0, wing_w + 0.0, P1 + 1.0)] if gs else [])
        if side == 'B' and za < 1: holes += [(back_door[0], B, back_door[1], 2.1)]
        _wall(F, -half, half, za, zb, holes, style, col, det, rnd)
    S.box(-hu - 0.03, hu + 0.03, -hv - 0.03, hv + 0.03, -0.4, B, CONCRETE, skip=('-z',))
    lower = {'F': ('brick', stone), 'B': ('siding', wall), 'L': ('brick' if not two else 'siding', stone if not two else wall), 'R': ('brick' if not two else 'siding', stone if not two else wall)}
    for s in 'FBLR': body(s, B, P1, *lower[s])
    if two:
        for s in 'FBLR': body(s, P1, P2, 'siding', wall)
    for n, (s, a, zb, ww, hh, kd, dp) in WW.items():
        _window(sides[s][0], a, zb, ww, hh, rnd=rnd, lit=on(n), detail=min(det, 1) if s == 'B' else det, shutter=sh if s == 'F' else None, kind=kd, deep=dp)
        out['windows'][n] = sides[s][0].T((a, 0.0, zb + hh / 2))
    if det:                                                           # corner boards on siding, a belt between the floors
        for F, half in ((WF, hu), (WB, hu), (WL, hv), (WR, hv)):
            for sg in (-1, 1): F.box(sg * (half - 0.11), sg * (half + 0.035), -0.02, 0.035, P1 if two else B, P2, TRIM, skip=('-v',))
            if two and F is not WF:
                for sg in (-1, 1): F.box(sg * (half - 0.11), sg * (half + 0.035), -0.02, 0.035, B, P1, TRIM, skip=('-v',))
            if two: F.box(-half, half, 0.0, 0.05, P1 - 0.02, P1 + 0.22, TRIM, skip=('-v',))
            F.box(-half, half, 0.0, 0.04, P2 - 0.18, P2, TRIM, skip=('-v',))

    # -- the main roof
    if roof_kind == 'hip':
        _roof_hip(S, -hu, hu, -hv, hv, P2, p, roof, det, e=e)
        ridge = P2 + (min(hu, hv) + e) * p - e * p + 0.17
    else:
        T = S.sub(lambda q: (q[1], q[0], q[2]))                       # across = v, along = u
        _roof_gable(T, hv, P2, p, -hu, hu, roof, det, e=e)
        ridge = P2 + hv * p + 0.17
        for F in (WL, WR): _gable_wall(F, hv, P2, p, 'siding' if det else 'flat', wall, det)
    out['ridge_z'] = z0 + ridge

    # -- the garage wing: its own gable to the street
    if gs:
        gw = wing_w / 2
        outer, inner = gs, -gs
        for sg in (-1, 1):
            F = S.sub(lambda q, sg=sg: (gc + sg * (gw + q[1]), hv + q[0], q[2]))
            _wall(F, 0.0, wing, B, P1, [(wing * 0.5, B + 0.9, 0.8, 1.1)] if (sg == outer and wing > 2) else [], 'brick', stone, det, rnd)
            if sg == outer and wing > 2: _window(F, wing * 0.5, B + 0.9, 0.8, 1.1, rnd=rnd, detail=det)
        S.box(g0 - 0.03, g1 + 0.03, hv, gf + 0.03, -0.4, B - 0.16, CONCRETE, skip=('-z', '-v'))
        dw = min(4.9, wing_w - 1.1)
        _wall(GF, -gw, gw, 0.0, P1, [(0.0, 0.0, dw, 2.25)], 'brick', stone, det, rnd)
        _garage_door(GF, 0.0, dw, 2.25, dim(TRIM, 0.95), det)
        S.box(gc - dw / 2, gc + dw / 2, hv + 0.2, gf - 0.2, -0.05, 0.02, CONCRETE)
        _gable_wall(GF, gw, P1, p, 'siding', wall, det)
        if det:
            GF.box(-gw, gw, 0.0, 0.05, P1 - 0.06, P1 + 0.12, TRIM, skip=('-v',))
            for sg in (-1, 1): _lantern(GF, sg * (dw / 2 + 0.36), 1.85, on('G'))
        # the wing's ridge runs back into the main slope, or to the upper wall and stops there
        end = hv - 0.3 if two else hv + e - gw - 0.6
        T = S.sub(lambda q: (gc + q[0], q[1], q[2]))
        _roof_gable(T, gw, P1, p, end, gf, roof, det, e=0.38, near_only=True)
        if det:
            _downpipe(S, gc + outer * gw, gf - 0.25, P1 - 0.30, du=outer * 0.95)
        out['garage_door'] = GF.T((0.0, 0.0, 1.1))
    # -- the porch
    _door(WF, door_a, B, 1.0, 2.1, dcol, det, lite=True, lit=on('door'))
    out['door'] = WF.T((door_a, 0.0, B + 1.0))
    la = door_a + (0.86 if gs != 1 else -0.86)
    if det: _lantern(WF, la, B + 1.75, on('porch') or on('door'))
    out['lantern'] = WF.T((la, 0.30, B + 1.85))
    if porch:
        pd = min(1.9, wing - 0.35) if gs else 1.9
        pu0, pu1 = (door_a - 1.32, door_a + 1.55) if gs == -1 else (door_a - 1.55, door_a + 1.32) if gs == 1 else (door_a - 1.6, door_a + 1.6)
        if porch_span: pu0, pu1 = porch_span
        S.box(pu0, pu1, hv, hv + pd + 0.1, -0.4, B - 0.03, CONCRETE)
        S.box(door_a - 0.8, door_a + 0.8, hv + pd + 0.1, hv + pd + 0.5, -0.3, (B - 0.03) / 2, CONCRETE)
        S.box(door_a - 0.42, door_a + 0.42, hv + 0.16, hv + 0.70, B - 0.03, B, (0.40, 0.32, 0.24, 1.0))                 # the mat
        zb = B + 2.42
        if two or gs is None or True:
            # a shed roof on posts, under the first floor's belt: its high edge at the wall, low edge past the beam
            q0, q1 = (pu0, hu + 0.25) if gs == -1 else (-hu - 0.25, pu1) if gs == 1 else (pu0 - 0.25, pu1 + 0.25)
            if porch_span: q0, q1 = pu0 - 0.1, pu1 + 0.1
            elif not two: q0, q1 = pu0 - 0.1 if gs != -1 else pu0, pu1 + 0.1 if gs != 1 else pu1
            zh = zb + 0.24 + (pd + 0.45) * 0.36 if two else P1 + 0.10
            _shed_roof(S, q0, q1, hv, hv + pd + 0.42, zh, zb + 0.20, roof, det)
            S.box(q0 + 0.12, q1 - 0.12, hv + pd - 0.16, hv + pd, zb, zb + 0.24, TRIM)                                   # the beam
            us = [pu0 + 0.16, pu1 - 0.16] + [] if porch_span else [pu0 + 0.16, pu1 - 0.16] + ([q1 - 0.30] if gs == -1 and q1 - pu1 > 1.4 else [q0 + 0.30] if gs == 1 and pu0 - q0 > 1.4 else [])
            for u in us:
                S.box(u - 0.09, u + 0.09, hv + pd - 0.17, hv + pd + 0.01, 0.0, zb, TRIM)
                S.box(u - 0.17, u + 0.17, hv + pd - 0.25, hv + pd + 0.09, -0.2, 0.92, stone)                             # the brick foot
                S.box(u - 0.20, u + 0.20, hv + pd - 0.28, hv + pd + 0.12, 0.92, 0.98, TRIM)
                S.box(u - 0.14, u + 0.14, hv + pd - 0.22, hv + pd + 0.06, zb - 0.10, zb, TRIM)
    # -- the back: the patio door, its lamp, the slab, the grill's place left to the builder
    _door(WB, back_door[0], B, back_door[1], 2.1, dcol, det, glass=True, lit=on('patio'))
    if det:
        _lantern(WB, back_door[0] + 1.35, B + 1.85, on('patio'))
        if patio: S.box(-back_door[0] - 2.3, -back_door[0] + 2.3, -hv - 3.0, -hv, -0.3, B - 0.10, CONCRETE)
        S.box(-back_door[0] - 0.9, -back_door[0] + 0.9, -hv - 0.42, -hv, B - 0.10, B - 0.02, CONCRETE)
    # -- the chimney against the end wall
    if ch:
        F = WR if ch > 0 else WL
        b = stone
        F.box(-0.85, 0.85, 0.0, 0.72, -0.3, 2.3, b, skip=('-v', '-z'))
        F.prism([(-0.85, 2.3), (0.85, 2.3), (0.50, 2.95), (-0.50, 2.95)], 'v', 0.0, 0.72, b)
        F.box(-0.50, 0.50, 0.0, 0.72, 2.95, ridge + 0.75, b)
        for k, (g, h) in enumerate(((0.05, 0.12), (0.10, 0.12), (0.06, 0.08))): F.box(-0.50 - g, 0.50 + g, -g, 0.72 + g, ridge + 0.75 + 0.12 * k, ridge + 0.75 + 0.12 * k + h, dim(b, 0.92))
        F.box(-0.18, 0.18, 0.18, 0.54, ridge + 1.05, ridge + 1.32, (0.60, 0.42, 0.34, 1.0))
        F.box(-0.30, 0.30, 0.06, 0.66, ridge + 1.36, ridge + 1.42, IRON)
        for sg in (-1, 1): F.box(sg * 0.24 - .02, sg * 0.24 + .02, 0.10, 0.62, ridge + 1.05, ridge + 1.37, IRON)
        if det > 1: _bricks_box(F, -0.50, 0.50, 0.72, 2.95, ridge + 0.7, b, rnd); _bricks_box(F, -0.85, 0.85, 0.72, 0.1, 2.2, b, rnd)
    # -- the roof's small things, on the back slope and a stack or two to the front
    if det:
        zt = lambda v: P2 + (hv - abs(v)) * p + 0.17
        for u, v, r, h in ((hu * 0.45, -hv * 0.45, 0.055, 0.42), (hu * 0.20, -hv * 0.62, 0.045, 0.36), (-hu * 0.35, hv * 0.38, 0.05, 0.38)):
            S.lathe(u, v, zt(v) - 0.12, [(0.16, 0.0), (0.12, 0.14), (r, 0.18), (r, 0.18 + h), (0.0, 0.18 + h)], GALV, 8)
        S.lathe(-hu * 0.12, -hv * 0.34, zt(hv * 0.34) - 0.1, [(0.22, 0.0), (0.18, 0.18), (0.18, 0.34), (0.30, 0.44), (0.33, 0.58), (0.22, 0.74), (0.0, 0.80)], GALV, 12)
        for u, v in ((hu * 0.62, -hv * 0.30), (-hu * 0.55, -hv * 0.30)):
            S.box(u - 0.24, u + 0.24, v - 0.20, v + 0.22, zt(v) - 0.2, zt(v) + 0.17, dim(roof, 0.7))
        # downpipes: on the wall, front and back corners
        far = -gs if gs else 1
        ez = P2 - e * p - 0.02
        _downpipe(S, far * (hu - 0.12), hv, ez, dv=0.95)
        for sg in (-1, 1): _downpipe(S, sg * (hu - 0.12), -hv, ez, dv=-0.95)
        # the side with the meters and the condenser
        F = WR if (gs or 1) < 0 else WL
        if ch and F is (WR if ch > 0 else WL): F = WL if ch > 0 else WR
        F.box(-0.16, 0.16, 0.0, 0.13, 1.15, 1.75, (0.56, 0.57, 0.57, 1.0))
        F.lathe(0.0, 0.13, 1.38, [(0.09, 0.0), (0.09, 0.02), (0.0, 0.02)], GALV, 10)
        F.tube([(0.0, 0.07, 1.75), (0.0, 0.07, P1 + 0.3)], 0.035, GALV, 6)
        F.box(0.42, 0.70, 0.0, 0.10, 1.25, 1.65, (0.60, 0.60, 0.58, 1.0))
        if yard:
            _ac(F.sub(lambda q: (-1.7 + q[0], 0.95 + q[1], q[2])))
    S.emit(prefix)
    return out


def _bricks_box(F, a0, a1, o, z0, z1, col, rnd):
    for _ in range(int((a1 - a0) * (z1 - z0) * 2.2)):
        x, z = rnd.uniform(a0 + .02, a1 - 0.23), z0 + 0.081 * int(rnd.uniform(0, (z1 - z0) / 0.081 - 1))
        F.box(x, x + 0.21, o, o + 0.014, z, z + 0.066, dim(col, rnd.choice((0.8, 0.88, 1.12))), skip=('-v',))


def _shed_roof(S, u0, u1, v0, v1, z_hi, z_lo, col, detail, t=0.12):
    """a lean-to roof from the wall (v0) down to v1, with courses, fascia, gutter and closed ends"""
    n = max(2, int(round((v1 - v0) / (0.30 if detail > 1 else 0.62)))) if detail else 1
    st = 0.028 if detail else 0.0
    z = lambda k: z_lo + (z_hi - z_lo) * k / n
    poly, side = [(v0, z_hi - t), (v1, z_lo - t)], [dim(TRIM, 0.85), TRIM]
    for k in range(n):
        poly += [(v1 + (v0 - v1) * k / n, z(k) + st), (v1 + (v0 - v1) * (k + 1) / n, z(k + 1))]
        side += [dim(col, 0.94 + 0.10 * ((k * 7) % 3) / 2), dim(col, 0.74)]
    S.prism(poly, 'u', u0, u1, col, side=side, ends=TRIM)
    S.box(u0 - 0.02, u1 + 0.02, v1, v1 + 0.035, z_lo - t - 0.06, z_lo + 0.02, TRIM)
    for u, sg in ((u0, -1), (u1, 1)): S.prism([(v0, z_hi + 0.02), (v1 + 0.035, z_lo + 0.02), (v1 + 0.035, z_lo - 0.2), (v0, z_hi - 0.2)], 'u', u, u + sg * 0.04, TRIM)
    if detail:
        T = S.sub(lambda q: (q[1], q[0], q[2]))
        _gutter(T, v1 + 0.035, u0, u1, z_lo - 0.02, 1)
        S.box(u0, u1, v0, v0 + 0.05, z_hi - 0.02, z_hi + 0.10, GALV)


# ======================================================================
# GREEN THINGS
# ======================================================================
def _leaf_clump(S, c, r, rnd, detail, cols=LEAF, flat=0.72, fine=True):
    """a clump of leaves: many small lumps heaped on a core, none of them round, and sprigs that break the outline.
    detail 2 about 420 triangles, 1 about 190, .5 about 140, 0 a single lump of 80"""
    col = rnd.choice(cols)
    if detail == 0:
        S.blob(c, (r, r, r * flat), col, rnd, 0.26, 1 if fine else 0)
        return
    S.blob(c, (r * .74, r * .74, r * flat * .72), dim(col, .86), rnd, 0.22, 0)
    n = 15 if detail > 1 else 8 if detail >= 1 else 5
    for i in range(n):                                                 # spread evenly over the ball (a sunflower), then jostled
        z = 1.0 - (i + .5) * 1.62 / n
        a = i * 2.39996 + rnd.uniform(-.35, .35)
        q = math.sqrt(max(0.0, 1.0 - z * z))
        k = r * rnd.uniform(.30, .44) * (1.0 if detail > 1 else 1.30 if detail >= 1 else 1.5)
        d = r * rnd.uniform(.62, .80)
        S.blob((c[0] + math.cos(a) * q * d, c[1] + math.sin(a) * q * d, c[2] + z * d * flat), (k * rnd.uniform(.85, 1.25), k * rnd.uniform(.85, 1.25), k * rnd.uniform(.62, .85)), dim(col, rnd.uniform(.88, 1.16)), rnd, 0.30, 0)
    for _ in range(12 if detail > 1 else 4 if detail >= 1 else 0):
        th, ph = rnd.uniform(0, 2 * math.pi), math.asin(rnd.uniform(-0.5, 1.0))
        d = (math.cos(th) * math.cos(ph), math.sin(th) * math.cos(ph), math.sin(ph))
        b = (c[0] + d[0] * r * 0.86, c[1] + d[1] * r * 0.86, c[2] + d[2] * r * flat * 0.86)
        l, k = r * rnd.uniform(0.26, 0.44), r * rnd.uniform(0.07, 0.12)
        q = _unit((d[0] + rnd.uniform(-.7, .7), d[1] + rnd.uniform(-.7, .7), d[2] * 0.6 + rnd.uniform(-.5, .5)))
        u = _unit(_cross(q, (0.0, 0.0, 1.0) if abs(q[2]) < .9 else (1.0, 0.0, 0.0)))
        w = _cross(q, u)
        m = (b[0] + q[0] * l * .5, b[1] + q[1] * l * .5, b[2] + q[2] * l * .5)
        V = [b, (m[0] + u[0] * k, m[1] + u[1] * k, m[2] + u[2] * k), (m[0] - u[0] * k, m[1] - u[1] * k, m[2] - u[2] * k), (m[0] + w[0] * k * .5, m[1] + w[1] * k * .5, m[2] + w[2] * k * .5), (b[0] + q[0] * l, b[1] + q[1] * l, b[2] + q[2] * l)]
        S.solid(V, [[0, 1, 3], [0, 3, 2], [0, 2, 1], [4, 3, 1], [4, 2, 3], [4, 1, 2]], dim(col, rnd.uniform(0.85, 1.2)), smooth=True)


def _tree(prefix, x, y, z0, h, spread, seed, detail, style, bark=BARK, leaf=LEAF, S=None):
    rnd = random.Random(seed)
    own = S is None
    S = S or Shape()
    S = S.at(x, y, z0, rnd.uniform(0, 6.28))
    R = spread / 2
    seg = 8 if detail > 1 else 6 if detail else 4
    if style == 'live_oak': split, n, tr = h * rnd.uniform(0.20, 0.25), rnd.choice((4, 5)), 0.042 * h
    elif style == 'red_oak': split, n, tr = h * 0.30, 5, 0.022 * h
    else: split, n, tr = 0.12, 5, 0.013 * h                            # a crape myrtle: many stems from the ground
    tips = []
    lean = (rnd.uniform(-.04, .04) * h, rnd.uniform(-.04, .04) * h)
    if style != 'myrtle':
        S.tube([(0, 0, -0.25), (0, 0, 0.02), (lean[0] * .3, lean[1] * .3, split * 0.35), (lean[0] * .7, lean[1] * .7, split * 0.8), (lean[0], lean[1], split * 1.12)], [tr * 1.9, tr * 1.55, tr * 1.08, tr, tr * 1.05], bark, seg)
        if detail > 1:
            for k in range(5):                                         # the root flare
                a = 2 * math.pi * (k + rnd.uniform(-.2, .2)) / 5
                S.tube([(math.cos(a) * tr * .7, math.sin(a) * tr * .7, 0.30), (math.cos(a) * tr * 1.7, math.sin(a) * tr * 1.7, 0.09), (math.cos(a) * tr * 2.7, math.sin(a) * tr * 2.7, -0.06)], [tr * .5, tr * .38, tr * .16], bark, 5)
    for i in range(n):
        a = 2 * math.pi * (i + rnd.uniform(-.22, .22)) / n
        reach = R * rnd.uniform(0.62, 0.86)
        top = h * (rnd.uniform(0.60, 0.80) if style == 'live_oak' else rnd.uniform(0.62, 0.92) if style == 'red_oak' else rnd.uniform(0.70, 0.90))
        b = (lean[0], lean[1], split) if style != 'myrtle' else (math.cos(a) * 0.10, math.sin(a) * 0.10, -0.1)
        m = (b[0] + math.cos(a) * reach * 0.42, b[1] + math.sin(a) * reach * 0.42, b[2] + (top - b[2]) * (0.52 if style == 'live_oak' else 0.55))
        t = (b[0] + math.cos(a + .15) * reach, b[1] + math.sin(a + .15) * reach, top)
        r0 = tr * (0.62 if style != 'myrtle' else 1.0)
        S.tube([b, ((b[0] * .6 + m[0] * .4), (b[1] * .6 + m[1] * .4), b[2] + (m[2] - b[2]) * .52), m, ((m[0] + t[0]) / 2, (m[1] + t[1]) / 2, (m[2] + t[2]) / 2 + .02 * h), t], [r0, r0 * .82, r0 * .62, r0 * .42, r0 * .2], bark, seg - 2 if detail else 3)
        tips.append((t, 1.0))
        for sg in ((-1, 1) if detail >= 1 else (1,)):                       # each limb forks
            a2 = a + sg * rnd.uniform(0.45, 0.8)
            t2 = (m[0] + math.cos(a2) * reach * 0.55, m[1] + math.sin(a2) * reach * 0.55, m[2] + (h * 0.98 - m[2]) * rnd.uniform(0.25, 0.85))
            S.tube([m, ((m[0] + t2[0]) / 2, (m[1] + t2[1]) / 2, (m[2] + t2[2]) / 2 + .015 * h), t2], [r0 * .5, r0 * .34, r0 * .15], bark, max(3, seg - 3))
            tips.append((t2, 0.9))
    lead = (lean[0] * 1.3, lean[1] * 1.3, h * 0.80)
    if style != 'myrtle': S.tube([(lean[0], lean[1], split), (lean[0], lean[1], h * .5), lead], [tr * .7, tr * .42, tr * .15], bark, max(3, seg - 2))
    tips.append((lead, 1.0))
    if style == 'live_oak':                                            # the middle of the crown, or it is a ring seen from the side
        for i in range(3 if detail else 1):
            a = 2.1 * i + rnd.uniform(-.3, .3)
            tips.append(((lean[0] + math.cos(a) * R * .30, lean[1] + math.sin(a) * R * .30, h * rnd.uniform(.80, .90)), .9))
    k = R * (0.27 if style == 'live_oak' else 0.30 if style == 'red_oak' else 0.27) * (1.0 if detail >= 1 else 1.25 if detail else 1.3)
    for (t, q) in tips:
        for j in range(2 if detail >= 1 and style != 'myrtle' else 1):
            c = t if j == 0 else (t[0] + rnd.uniform(-1, 1) * k * 1.35, t[1] + rnd.uniform(-1, 1) * k * 1.35, t[2] + rnd.uniform(-.6, .9) * k)
            r = k * q * rnd.uniform(0.80, 1.12) * (1.0 if j == 0 else 0.80) * (1.25 if detail == 0 else 1.0)
            c = (c[0], c[1], min(c[2], h - r * 0.6))
            _leaf_clump(S, c, r, rnd, detail, leaf, fine=q == 1.0 and rnd.random() < .6)
            if style == 'myrtle' and detail and c[2] > h * .6:
                for _ in range(2):
                    f = (c[0] + rnd.uniform(-.6, .6) * r, c[1] + rnd.uniform(-.6, .6) * r, c[2] + r * .6)
                    S.lathe(f[0], f[1], f[2], [(0.03, 0.0), (0.085, 0.07), (0.05, 0.2), (0.0, 0.30)], (0.76, 0.36, 0.46, 1.0), 6)
    if own: S.emit(prefix)
    return S


def make_live_oak(prefix, x, y, h=8.0, *, spread=None, z0=0.0, seed=None, detail=2, S=None):
    """wide and low: a short thick trunk, four or five long limbs, a broad crown of clumps"""
    return _tree(prefix, x, y, z0, h, spread or h * 1.25, _seed(prefix, seed), detail, 'live_oak', S=S)


def make_red_oak(prefix, x, y, h=6.0, *, spread=None, z0=0.0, seed=None, detail=2, stakes=False, S=None):
    """a young red oak: a straight trunk, limbs going up, an egg-shaped crown"""
    T = _tree(prefix, x, y, z0, h, spread or h * 0.62, _seed(prefix, seed), detail, 'red_oak', S=S or Shape())
    if stakes:
        for sg in (-1, 1):
            T.tube([(sg * 0.55, 0, -0.2), (sg * 0.55, 0, 1.5)], 0.035, WOOD, 6)
            T.tube([(sg * 0.55, 0, 1.35), (0, 0, 1.45)], 0.018, IRON, 4)
    if S is None: T.emit(prefix)
    return T


def make_crape_myrtle(prefix, x, y, h=4.0, *, spread=None, z0=0.0, seed=None, detail=2, S=None):
    """many smooth stems from the ground, a vase of leaves, flower spikes on top"""
    return _tree(prefix, x, y, z0, h, spread or h * 0.75, _seed(prefix, seed), detail, 'myrtle', bark=(0.62, 0.52, 0.44, 1.0), leaf=((0.28, 0.40, 0.24, 1.0), (0.32, 0.42, 0.24, 1.0)), S=S)


def _seed(prefix, seed):
    import zlib
    return zlib.crc32(str(prefix).encode()) & 0xffffff if seed is None else seed


def make_shrub(prefix, x, y, r=0.5, h=0.8, *, z0=0.0, seed=None, detail=1, S=None, flowers=None):
    """a clipped or a loose bush: several clumps on the ground, not one ball"""
    rnd = random.Random(_seed(prefix, seed))
    own = S is None
    S = (S or Shape()).at(x, y, z0)
    for i in range(5 if detail else 3):
        a, q = i * 2.4 + rnd.uniform(-.4, .4), 0.0 if i == 0 else r * 0.52
        k = r * (0.72 if i == 0 else rnd.uniform(0.46, 0.62))
        _leaf_clump(S, (math.cos(a) * q, math.sin(a) * q, h - k * .9 if i == 0 else rnd.uniform(.42, .68) * h), k, rnd, (1 if detail > 1 else .5) if detail else 0, flat=max(.6, min(1.1, h / (2 * r))))
    S.blob((0, 0, h * .28), (r * .92, r * .92, h * .40), LEAF[2], rnd, .15, 1, flat_below=-.05)
    for _ in range(flowers or 0):
        a, q = rnd.uniform(0, 6.28), rnd.uniform(.2, .95) * r
        S.blob((math.cos(a) * q, math.sin(a) * q, h * (1.02 - .5 * (q / r) ** 2)), .055, (0.80, 0.42, 0.48, 1.0), rnd, .2, 0)
    if own: S.emit(prefix)


def make_hedge(prefix, p, q, *, w=0.7, h=0.9, z0=0.0, seed=None, detail=1, S=None):
    """a clipped hedge from p to q: a lumpy bank with leaves breaking its top edge"""
    rnd = random.Random(_seed(prefix, seed))
    own = S is None
    S = S or Shape()
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    n = max(1, int(round(L / (w * 0.72))))
    T = S.at(p[0], p[1], z0, math.atan2(q[1] - p[1], q[0] - p[0]))
    for i in range(n):
        u = L * (i + .5) / n
        T.blob((u, rnd.uniform(-.04, .04), h * .46), (L / n * .82, w * .52, h * rnd.uniform(.50, .57)), rnd.choice(LEAF), rnd, .13, 1 if detail else 0, flat_below=-.05)
        if detail:
            for _ in range(2): _leaf_clump(T, (u + rnd.uniform(-.3, .3), rnd.uniform(-.25, .25) * w, h * rnd.uniform(.72, .90)), w * rnd.uniform(.24, .34), rnd, .7)
    if own: S.emit(prefix)


def make_shrub_bed(prefix, p, q, *, depth=1.2, z0=0.0, seed=None, detail=1, out=(0, -1), S=None, tall=0.9):
    """a planting bed along a wall from p to q, running `depth` out of it: mulch with an edge of stones, shrubs of three sizes"""
    rnd = random.Random(_seed(prefix, seed))
    own = S is None
    S = S or Shape()
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    ex = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
    sg = 1.0 if (-ex[1] * out[0] + ex[0] * out[1]) > 0 else -1.0
    T = S.sub(lambda c: (p[0] + ex[0] * c[0] - ex[1] * c[1] * sg, p[1] + ex[1] * c[0] + ex[0] * c[1] * sg, z0 + c[2]))
    n = max(3, int(L / 0.9))
    edge = [(L * i / n, depth * (1.0 + 0.10 * math.sin(i * 1.7 + 1))) for i in range(n + 1)]
    T.prism([(0.0, 0.0)] + edge + [(L, 0.0)], 'z', -0.05, 0.07, MULCH)
    if detail:
        for i in range(int(L / 0.30)):
            u = (i + .5) * 0.30
            k = u / L * n
            j = min(n - 1, int(k))
            v = edge[j][1] + (edge[j + 1][1] - edge[j][1]) * (k - j)
            T.blob((u, v, .05), (.15, .11, .10), dim(CONCRETE, rnd.uniform(.8, 1.05)), rnd, .16, 1 if detail > 1 else 0, flat_below=-.02)
    u = .45
    while u < L - .3:
        r = rnd.uniform(.34, .52)
        kind = rnd.random()
        if kind < .7: make_shrub('%s_%d' % (prefix, int(u * 10)), u, depth * .42, r, rnd.uniform(.7, 1.0) * tall, z0=0.05, detail=detail, S=T, flowers=5 if kind < .2 and detail else 0)
        elif detail:                                                  # a clump of long blades
            for _ in range(16):
                a, k = rnd.uniform(0, 6.28), rnd.uniform(.35, .6) * tall
                T.tube([(u, depth * .45, .05), (u + math.cos(a) * k * .28, depth * .45 + math.sin(a) * k * .28, k * .8), (u + math.cos(a) * k * .62, depth * .45 + math.sin(a) * k * .62, k * .72)], [.022, .018, .006], LEAF[1], 3)
        u += r * 2 + rnd.uniform(.05, .45)
    if own: S.emit(prefix)


def scatter_tones(S, inside, box, n, z, col, *, seed=1, size=(.30, .85), k=(.93, 1.06)):
    """the unevenness of a big plain surface (asphalt, a mown lawn): n flat many-sided patches a hair over it, a few per cent
    lighter or darker. inside(x, y) says where. In clay they are a breath, enough that no two angles are filled differently"""
    rnd = random.Random(seed)
    for i in range(n):
        x, y = rnd.uniform(box[0], box[1]), rnd.uniform(box[2], box[3])
        a, b, t0, m = rnd.uniform(*size), rnd.uniform(*size), rnd.uniform(0, 6.28), 7
        P = []
        for j in range(m):
            t = 2 * math.pi * j / m
            u, v = a * math.cos(t) * rnd.uniform(.7, 1.15), b * math.sin(t) * rnd.uniform(.7, 1.15)
            P.append((x + u * math.cos(t0) - v * math.sin(t0), y + u * math.sin(t0) + v * math.cos(t0), z + .0004 * (i % 6)))
        if all(inside(q[0], q[1]) for q in P): S.sheet(P, [list(range(m))], dim(col, rnd.uniform(*k)), (0, 0, 1))


def make_grass_tufts(prefix, spots, *, h=0.055, seed=None, S=None, blades=7, wide=0.0040):
    """tufts of blades at [(x, y, z)] or [(x, y, z, size)]: only for what a camera sees from close by. Each blade bends over"""
    rnd = random.Random(_seed(prefix, seed))
    own = S is None
    S = S or Shape()
    for q in spots:
        x, y, z = q[:3]
        big = q[3] if len(q) > 3 else 1.0
        a0, col = rnd.uniform(0, 6.28), rnd.choice(((.36, .50, .26, 1.), (.31, .44, .23, 1.), (.40, .52, .28, 1.)))
        for i in range(blades):
            a, k = a0 + 6.28 * i / blades + rnd.uniform(-.4, .4), h * big * rnd.uniform(.6, 1.2)
            c, s = math.cos(a), math.sin(a)
            w = wide * (1 + .5 * big)
            r0, r1 = .003 + .014 * big * rnd.random(), .012 + k * rnd.uniform(.30, .75)
            P = [(x + c * r0 - s * w, y + s * r0 + c * w, z - .008), (x + c * r0 + s * w, y + s * r0 - c * w, z - .008), (x + c * r1, y + s * r1, z + k)]
            S.sheet(P, [[0, 1, 2]], col, (-c, -s, .5)); m = _unit((c * (k + .008), s * (k + .008), r0 - r1))
            S.sheet([(p[0] + m[0] * .0007, p[1] + m[1] * .0007, p[2] + m[2] * .0007) for p in P], [[0, 1, 2]], dim(col, .86), (c, s, -.5))
    if own: S.emit(prefix)


# ======================================================================
# FENCES, STREET THINGS
# ======================================================================
def make_board_fence(prefix, p, q, *, h=1.85, z0=0.0, seed=None, detail=2, S=None, rails='L', col=WOOD):
    """a board fence from p to q: dog-eared boards of uneven height with gaps between, posts and three rails on the side `rails`
    ('L' / 'R' of the way from p to q). detail 1: wider boards, 0: a plain sheet with posts"""
    rnd = random.Random(_seed(prefix, seed))
    own = S is None
    S = S or Shape()
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    sg = 1 if rails == 'L' else -1
    T = S.at(p[0], p[1], z0, math.atan2(q[1] - p[1], q[0] - p[0]))
    if detail == 0:
        T.box(0, L, -.02, .02, 0.0, h, col)
    else:
        bw = .15 if detail > 1 else .30
        n = max(1, int(round(L / bw)))
        for i in range(n):
            u, u2 = L * i / n, L * (i + 1) / n                         # they touch: a slit narrower than a pixel only flickers
            k = h + rnd.uniform(-.035, .025)
            o = (.010 if i % 2 else -.004) + rnd.uniform(-.003, .003)
            c = dim(col, rnd.uniform(.84, 1.12))
            if detail > 1: T.prism([(u - .004, .03), (u2 + .004, .03), (u2 + .004, k - .06), (u2 - .035, k), (u + .035, k), (u - .004, k - .06)], 'v', o - .013, o + .013, c)
            else: T.box(u, u2, o - .013, o + .013, .0, k, c, skip=('-z',))
        for z in ((.30, h * .52, h - .24) if detail > 1 else (h - .24,)): T.box(0, L, sg * .012, sg * .055, z - .045, z + .045, dim(col, .8))
    n = max(1, int(round(L / 2.4)))
    for i in range(n + 1):
        u = L * i / n
        T.box(u - .05, u + .05, sg * .03, sg * .13, -.2, h - .04, dim(col, .74))
    if own: S.emit(prefix)


def make_mailbox(prefix, x, y, face=-90.0, *, z0=0.0, col=(0.17, 0.18, 0.20, 1.0), post=(0.17, 0.18, 0.20, 1.0), flag=True, badge=True, S=None):
    """the HOA's mailbox: a square post with a base and a bracket, a real box with a round top, a door, a flag, a badge plate on
    its side. face: the direction its door looks, degrees counter-clockwise from +X (toward the street)"""
    own = S is None
    S = (S or Shape()).at(x, y, z0, math.radians(face))
    S.box(-.075, .075, -.075, .075, -.2, .12, post)
    S.box(-.045, .045, -.045, .045, .12, 1.02, post)
    S.box(-.20, .26, -.035, .035, .96, 1.02, post)
    S.tube([(.04, 0, .74), (.20, 0, .96)], .022, post, 5)
    r = .115
    prof = [(-r, 0.0), (r, 0.0), (r, .13)] + [(r * math.cos(a), .13 + r * math.sin(a)) for a in [math.pi * i / 8 for i in range(1, 8)]] + [(-r, .13)]
    T = S.at(0, 0, 1.02)
    T.prism(prof, 'u', -.24, .28, col)
    T.prism([(a * 1.10, b * 1.06 - .008) for a, b in prof], 'u', .28, .30, dim(col, 1.35))
    T.box(.30, .335, -.025, .025, .17, .20, GALV)
    if flag:
        T.box(-.02, .02, -r - .018, -r - .002, .09, .26, (.66, .16, .14, 1.))
        T.box(-.02, .11, -r - .018, -r - .002, .20, .27, (.66, .16, .14, 1.))
    if badge:
        for sg in (-1, 1): T.box(-.17 if sg > 0 else -.17, -.05, sg * r, sg * (r + .008), .04, .13, (.80, .82, .84, 1.))
    if own: S.emit(prefix)


def make_street_lamp(prefix, x, y, toward=90.0, *, h=6.2, z0=0.0, col=(0.24, 0.24, 0.26, 1.0), S=None, on=True):
    """a real street lamp: bolted base, tapered pole, a bent arm and a cobra head with its lens. toward: where the arm reaches"""
    own = S is None
    S = (S or Shape()).at(x, y, z0, math.radians(toward))
    S.lathe(0, 0, 0, [(.30, -.2), (.30, .06), (.24, .10)], CONCRETE, 12)
    S.box(-.17, .17, -.17, .17, .10, .135, col)
    for a in (-1, 1):
        for b in (-1, 1): S.cyl(a * .125, b * .125, .13, .19, .022, GALV, 6)
    S.lathe(0, 0, .13, [(.125, 0), (.125, .42), (.095, .50), (.085, 2.0), (.062, h - .55), (.075, h - .53), (.075, h - .45), (.05, h - .43), (0, h - .40)], col, 12)
    S.box(.10, .135, -.05, .05, .24, .46, dim(col, 1.4))
    S.tube([(0, 0, h - .72), (.35, 0, h - .22), (.85, 0, h - .02), (1.55, 0, h + .02)], [.040, .038, .034, .030], col, 8)
    T = S.at(0, 0, h)
    T.prism([(1.42, -.04), (2.14, -.07), (2.24, -.02), (2.10, .08), (1.72, .12), (1.44, .07)], 'v', -.15, .15, dim(col, 1.25))
    T.blob((1.86, 0, -.07), (.24, .13, .09), GLASS_LIT if on else (.82, .84, .80, 1.), random.Random(2), 0.0, 1)
    T.cyl(1.70, 0, .11, .20, .045, dim(col, .8), 8)
    if own: S.emit(prefix)


def make_hydrant(prefix, x, y, face=-90.0, *, z0=0.0, col=(0.72, 0.60, 0.22, 1.0), S=None):
    own = S is None
    S = (S or Shape()).at(x, y, z0, math.radians(face))
    S.lathe(0, 0, 0, [(.17, -.1), (.17, .05), (.115, .06), (.105, .46), (.15, .47), (.15, .52), (.125, .53), (.115, .62), (.07, .70), (.03, .72), (.03, .77), (0, .78)], col, 12)
    for sg in (-1, 1): S.prism([(.055 * math.cos(math.pi * i / 4), .36 + .055 * math.sin(math.pi * i / 4)) for i in range(8)], 'v', sg * .08, sg * .19, dim(col, .9))
    S.prism([(.085 * math.cos(math.pi * i / 5), .32 + .085 * math.sin(math.pi * i / 5)) for i in range(10)], 'u', .08, .21, dim(col, .9))
    if own: S.emit(prefix)


def make_ac_unit(prefix, x, y, yaw=0.0, *, z0=0.0, S=None):
    own = S is None
    S = (S or Shape())
    _ac(S.at(x, y, z0, yaw))
    if own: S.emit(prefix)


def make_treeline_far(prefix, p, q, h=9.0, *, deep=9.0, z0=0.0, seed=None, S=None, cols=((0.26, 0.33, 0.24, 1.0), (0.24, 0.30, 0.23, 1.0), (0.30, 0.36, 0.26, 1.0)), step=None, fine=1):
    """the woods: crowns shoulder to shoulder from p to q, a lower front row standing on the ground and a taller one behind it to
    the LEFT of the way from p to q"""
    rnd = random.Random(_seed(prefix, seed))
    own = S is None
    S = S or Shape()
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    T = S.at(p[0], p[1], z0, math.atan2(q[1] - p[1], q[0] - p[0]))
    n = max(2, int(L / (step or h * .52)))
    for row in (0, 1):
        for i in range(n + 1):
            u, v = L * (i + rnd.uniform(-.25, .25) + .5 * row) / n, deep * (.15 + .6 * row) + rnd.uniform(-.15, .15) * deep
            k = h * rnd.uniform(.72, 1.0) * (.80 if row == 0 else 1.12)
            c = rnd.choice(cols)
            r = h * rnd.uniform(.36, .46)
            T.blob((u, v, k * .40), (r * 1.05, r * .9, k * .44), dim(c, .92), rnd, .15, 0, flat_below=-.3)
            T.blob((u + rnd.uniform(-.25, .25) * r, v, k * .74), (r * .76, r * .7, k * .30), c, rnd, .18, fine if row == 0 else 0)
    if own: S.emit(prefix)


def make_roofs_far(prefix, spots, *, z0=0.0, seed=None, S=None):
    """the next streets: [(x, y, front, two storeys?[, 'front' | 'back'])] - whole houses at the coarsest detail, one mesh. The last
    word says which side anyone sees: the other then has no windows and no garage wing (half the triangles)"""
    rnd = random.Random(_seed(prefix, seed))
    own = S is None
    S = S or Shape()
    for i, spot in enumerate(spots):
        x, y, front, tall = spot[:4]
        seen = spot[4] if len(spot) > 4 else 'both'
        T = S.sub(_house_frame(x, y, z0, front))
        w, d = rnd.uniform(11, 14), rnd.uniform(8.5, 10)
        H = 5.9 if tall else 3.0
        wall, roof, stone = rnd.choice(SIDINGS), rnd.choice(ROOFS), rnd.choice(BRICKS)
        T.box(-w / 2, w / 2, -d / 2, d / 2, -.3, H, wall, skip=('-z', '+z'))
        hip = rnd.random() < .45
        if hip: _roof_hip(T, -w / 2, w / 2, -d / 2, d / 2, H, .58, roof, 1, gut=False)
        else:
            _roof_gable(T.sub(lambda q: (q[1], q[0], q[2])), d / 2, H, .58, -w / 2, w / 2, roof, 1, gut=False)
            for sg in (-1, 1): _gable_wall(T.sub(lambda q, sg=sg: (sg * (w / 2 + q[1]), -sg * q[0], q[2])), d / 2, H, .58, 'flat', wall, 0)
        for f in {'both': (1, -1), 'front': (1,), 'back': (-1,)}[seen]:
            for lv in range(2 if tall else 1):
                for a in (-.34, -.06, .20, .38):
                    u, z = a * w, .95 + 2.9 * lv
                    T.box(u - .68, u + .68, f * (d / 2 - .02), f * (d / 2 + .05), z - .08, z + 1.42, TRIM)
                    T.box(u - .58, u + .58, f * (d / 2 + .04), f * (d / 2 + .06), z, z + 1.32, GLASS_LIT if rnd.random() < .18 else GLASS_DARK)
                    T.box(u - .58, u + .58, f * (d / 2 + .05), f * (d / 2 + .08), z + .62, z + .69, TRIM)
        g = rnd.choice((-1, 1))
        T.box(-g * w * .28 - .4, -g * w * .28 + .4, -d * .22, -d * .22 + .6, H, H + d * .29 + 1.0, stone)
        if seen == 'back': continue
        T.box(g * w * .30 - 2.9, g * w * .30 + 2.9, d / 2, d / 2 + 2.4, -.3, 3.0, stone, skip=('-z', '+z'))
        _roof_gable(T.sub(lambda q: (g * w * .30 + q[0], q[1], q[2])), 2.9, 3.0, .58, d / 2 - 3.4, d / 2 + 2.4, roof, 1, gut=False, near_only=True)
        _gable_wall(T.sub(lambda q: (g * w * .30 + q[0], d / 2 + 2.4 + q[1], q[2])), 2.9, 3.0, .58, 'flat', wall, 0)
        T.box(g * w * .30 - 2.3, g * w * .30 + 2.3, d / 2 + 2.38, d / 2 + 2.45, 0, 2.2, dim(TRIM, .9))
    if own: S.emit(prefix)


# ======================================================================
# WHAT A WINDOW SEES
# ======================================================================
def make_window_world(prefix, side, wall_line, center, kind="front", *, ground_z=-0.15, seed=0, win=(1.6, 1.4, 1.5), outer=0.10, eave_z=None,
                      lawn=8.3, reach=88.0, own=True, lower_roof=False, lit=0.35, skip=()):
    """EVERYTHING a window of a room can see, from the ground at the house wall to the horizon, wide enough for a camera anywhere
    in a 5 m deep room.
      side 'N' 'S' 'E' 'W': the wall the window is in; wall_line, center: as _props.views.make_view
      kind 'front': lawn, walk at v = `lawn`, kerb, street, houses across, more roofs behind, trees, the woods
           'back':  patio, lawn, board fence at v = 9, the neighbours' backs, trees, roofs, the woods
           'side':  a strip of lawn, the fence, the neighbour's wall with its window 5 m off, and past its ends the street's houses
      ground_z: the ground under the room's floor (upstairs about -3.0). win: (width, height, middle height) of the window
      outer: how far the house's outer face stands from wall_line. eave_z: underside of the eave over the window (default 2.55 up)
      own: the house's own wall face, sill, eave and gutter as seen out of the window. lower_roof: the porch roof under an upstairs window
      skip: any of 'trees', 'lamp', 'cars', 'own', 'patio' when the builder makes its own
    v runs out of the wall, u along it (to the right as you look OUT). Returns {'walk': (v0, v1), 'street': (v0, v1), 'P': f(u, v, z above ground) -> world}"""
    s = side.upper()
    P = {'N': lambda q: (center + q[0], wall_line + q[1], ground_z + q[2]), 'S': lambda q: (center - q[0], wall_line - q[1], ground_z + q[2]),
         'E': lambda q: (wall_line + q[1], center - q[0], ground_z + q[2]), 'W': lambda q: (wall_line - q[1], center + q[0], ground_z + q[2])}[s]
    ang = {'N': 90.0, 'S': -90.0, 'E': 0.0, 'W': 180.0}[s]            # the direction out of the window
    rnd = random.Random(seed * 101 + 7)
    B = Shape(P)
    face = lambda a: ang + a                                           # a: degrees from "straight out", to the left
    toward, away = ang + 180.0, ang                                   # a house across faces us: toward

    def W(u, v): q = P((u, v, 0.0)); return q[0], q[1]
    lv = .30 if lower_roof else 0.0
    R = min(reach, 88.0)
    info = {'P': lambda u, v, z=0.0: P((u, v, z))}
    # the ground, out past the woods
    B.box(-150, 150, outer - .35, 160, -.30, -.02, dim(GRASS, .92))
    if kind == 'front':
        w0, w1, k1, s1 = lawn, lawn + 1.25, lawn + 1.45, lawn + 8.45
        info.update(walk=(w0, w1), street=(k1, s1), lawn=(outer, lawn))
        for a in range(-6, 6): _slabs(B, a * 18.0, a * 18.0 + 18.0, w0, w1, .05)
        B.box(-110, 110, w1, k1, -.2, .10, dim(CONCRETE, .92))
        B.box(-110, 110, k1, k1 + .38, -.2, .005, dim(CONCRETE, .86))
        B.box(-110, 110, k1 + .38, s1 - .38, -.2, -.012, ASPHALT)
        B.box(-110, 110, s1 - .38, s1, -.2, .005, dim(CONCRETE, .86))
        B.box(-110, 110, s1, s1 + .2, -.2, .10, dim(CONCRETE, .92))
        for a in range(-6, 6): _slabs(B, a * 18.0, a * 18.0 + 18.0, s1 + .2, s1 + 1.45, .05)
        hv = s1 + 1.45 + 10.5 + 4.5
        for i, u in enumerate((-36, -18, 0, 18, 36)):
            g = 'L' if i % 2 else 'R'
            x, y = W(u, hv)
            two = (i * 5 + seed) % 3 == 0
            names = [n for n in ('F0', 'F1', 'U0', 'U1', 'U2', 'porch') if rnd.random() < lit]
            make_town_house(f"{prefix}_House_{i}", x, y, toward, w=12.6, stories=2 if two else 1, roof_kind='hip' if two or i % 3 == 1 else 'gable', garage=g, lit=names, z0=ground_z, seed=seed * 13 + i, detail=1, yard=False)
            gu = u + (-1 if g == 'L' else 1) * (12.6 / 2 - 3.1)           # the garage wing's middle, as the window sees it
            _slabs(B, gu - 2.4, gu + 2.4, s1 + 1.45, hv - 4.5 - 2.6 + .1, .055, step=3.0)
            x, y = W(gu + 3.1, s1 + 1.7)
            make_mailbox(f"{prefix}_Mailbox_{i}", x, y, toward, z0=ground_z)
        spots = [(-54, hv, 0), (54, hv, 1), (-72, hv, 1), (72, hv, 0), (-64, hv + 24, 1), (-45, hv + 25, 0), (-27, hv + 24, 0), (-8, hv + 25, 1), (11, hv + 24, 0), (30, hv + 25, 0), (49, hv + 24, 1), (67, hv + 25, 0)]
        make_roofs_far(f"{prefix}_Roofs_Behind", [(*W(u, v), toward if v == hv else away, t, 'front' if v == hv else 'back') for u, v, t in spots], z0=ground_z, seed=seed)
        B.box(-110, 110, hv + 12.5, hv + 12.56, 0, 1.85, WOOD)
        if 'trees' not in skip:
            T = Shape()
            for i, (u, v, h) in enumerate(((-9.5, lawn * .60, 7.0), (12.5, lawn * .55, 6.4), (-31, lawn * .6, 7.5), (30, lawn * .6, 7.5), (-24.5, s1 + 6, 7.5), (8.5, s1 + 6.5, 6.5), (25, s1 + 5.5, 8), (-44, s1 + 6, 8), (45, s1 + 6, 7.5))):
                make_live_oak('', *W(u, v), h, z0=ground_z, seed=seed * 7 + i, detail=1 if v < s1 and abs(u) < 20 else .5, S=T)
            for i, (u, v, h) in enumerate(((-28, hv + 9, 10), (-9, hv + 9.5, 11), (9.5, hv + 9, 10), (27, hv + 9.5, 11), (45, hv + 9, 10), (-46, hv + 9, 11))): make_live_oak('', *W(u, v), h, z0=ground_z, seed=seed * 7 + 20 + i, detail=0, S=T)
            T.emit(f"{prefix}_Trees")
        if 'lamp' not in skip:
            for i, u in enumerate((-15.5, 16.5)): make_street_lamp(f"{prefix}_Street_Light_{i}", *W(u, s1 + .75), toward, z0=ground_z)
        far = hv + 36.0
    elif kind == 'back':
        fv = 9.0
        info.update(lawn=(outer, fv), fence=fv)
        make_board_fence(f"{prefix}_Fence", W(-13.0, fv), W(13.0, fv), z0=ground_z, seed=seed, detail=2, rails='R')
        F = Shape()
        for i, u in enumerate((-13.0, 13.0)): make_board_fence('', W(u, outer), W(u, fv), z0=ground_z, seed=seed + 1 + i, detail=2 if i else 2, S=F, rails='L')
        for a, b in ((-60, -13), (13, 60)): make_board_fence('', W(a, fv), W(b, fv), z0=ground_z, seed=seed + 9, detail=1, S=F, rails='R')
        for u in (-31, 31): make_board_fence('', W(u, outer), W(u, fv + 12), z0=ground_z, detail=1, S=F)
        F.emit(f"{prefix}_Fence_Sides")
        if 'patio' not in skip:
            _slabs(B, -2.4, 2.4, outer, 3.2, .06, step=1.6)
        for i, u in enumerate((-18.5, 0.5, 19)):
            x, y = W(u, fv + 9 + 4.5)
            two = (i + seed) % 3 == 1
            names = [n for n in ('B0', 'B1', 'B2', 'BU0', 'BU2', 'patio') if rnd.random() < lit]
            make_town_house(f"{prefix}_Neighbor_{i}", x, y, away, w=12.6, stories=2 if two else 1, roof_kind='hip' if two else 'gable', garage='L' if i % 2 else 'R', lit=names, z0=ground_z, seed=seed * 17 + i, detail=1)
        make_roofs_far(f"{prefix}_Roofs_Behind", [(*W(u, fv + 13.5), away, t, 'back') for u, t in ((-37, 1), (38, 0), (-56, 0), (57, 0))] + [(*W(u, fv + 45), toward, t, 'front') for u, t in ((-60, 0), (-41, 1), (-22, 0), (-3, 0), (16, 1), (35, 0), (54, 0))], z0=ground_z, seed=seed)
        if 'trees' not in skip:
            T = Shape()
            make_live_oak('', *W(-6.5, 5.6), 7.0, z0=ground_z, seed=seed + 3, detail=1, S=T)
            make_crape_myrtle('', *W(7.5, 7.0), 4.2, z0=ground_z, seed=seed + 4, detail=.5, S=T)
            for i, (u, v, h) in enumerate(((10, fv + 4, 9), (-14, fv + 4, 9.5), (-27, 6, 8), (27, 5.5, 8), (-27, fv + 4, 9), (29, fv + 4, 9), (9, fv + 24, 10), (-9, fv + 24, 11), (28, fv + 24, 10), (-29, fv + 24, 10))): make_live_oak('', *W(u, v), h, z0=ground_z, seed=seed * 7 + i, detail=.5 if v < fv + 10 else 0, S=T)
            make_shrub_bed('', W(-12.6, fv - .15), W(-1.5, fv - .15), depth=1.1, z0=ground_z, seed=seed, out=_dir(W, 0, -1), S=T, tall=1.0)
            T.emit(f"{prefix}_Trees")
        far = fv + 54.0
    else:
        nv = 5.6
        info.update(lawn=(outer, nv), fence=2.9)
        x, y = W(0.0, nv + 4.5 + 2.0)
        # the neighbour stands side on: its front looks the way ours does (to the left as we look out)
        make_town_house(f"{prefix}_Neighbor", x, y, ang + 90.0, w=13.0, d=9.0, stories=1 + (seed % 2), garage='L', lit=[n for n in ('L0', 'R0', 'R1', 'RU0', 'LU0') if rnd.random() < lit], z0=ground_z, seed=seed, detail=2, wall=None, roof_kind='gable' if seed % 2 == 0 else 'hip')
        make_board_fence(f"{prefix}_Fence", W(-1.5, 2.9), W(16.0, 2.9), z0=ground_z, seed=seed, detail=2, rails='R')
        F = Shape()
        make_board_fence('', W(-1.5, outer), W(-1.5, 2.9), z0=ground_z, seed=seed + 1, detail=2, S=F)
        make_board_fence('', W(16, outer), W(16, 40), z0=ground_z, seed=seed + 2, detail=1, S=F)
        F.emit(f"{prefix}_Fence_Sides")
        # the street in front (to the left) and the yards behind (to the right)
        _slabs(B, -17.2, -16.0, outer - .3, 110, .05, along='v')
        B.box(-17.4, -17.2, outer - .3, 110, -.2, .10, dim(CONCRETE, .92))
        B.box(-24.4, -17.4, outer - .3, 110, -.2, -.012, ASPHALT)
        B.box(-24.6, -24.4, outer - .3, 110, -.2, .10, dim(CONCRETE, .92))
        for i, v in enumerate((4, 22, 40, 58)):
            x, y = W(-40.5, v)
            make_town_house(f"{prefix}_House_{i}", x, y, ang - 90.0, w=12.6, stories=1 + (i == 1), roof_kind='hip' if i % 2 else 'gable', garage='R' if i % 2 else 'L', z0=ground_z, seed=seed * 3 + i, detail=1, lit=['F0'] if i == 2 else [], yard=False)
            if i: make_town_house(f"{prefix}_Row_{i}", *W(0.0, v + 5.5), ang + 90.0, w=13.0, stories=1 + (i == 2), roof_kind='hip' if i == 1 else 'gable', garage='L', z0=ground_z, seed=seed * 5 + i, detail=1, yard=False)
        make_roofs_far(f"{prefix}_Roofs_Behind", [(*W(34, v), ang - 90.0, t, 'back') for v, t in ((2, 0), (20, 1), (38, 0), (56, 0))], z0=ground_z, seed=seed)
        if 'trees' not in skip:
            T = Shape()
            for i, (u, v, h) in enumerate(((-11, 3.2, 7), (-11.5, 20, 7.5), (-29, 13, 8), (-29.5, 31, 8), (-11, 38, 8), (13, 9, 8.5), (18, 24, 9), (22, 3, 8.5), (19, 42, 9))): make_live_oak('', *W(u, v), h, z0=ground_z, seed=seed * 7 + i, detail=1 if i in (0, 5) else .5 if i < 7 else 0, S=T)
            T.emit(f"{prefix}_Trees")
        far = 70.0
    # the woods, all round what can be seen
    far = min(far, R - 12.0)
    T = Shape()
    make_treeline_far('', W(-76, far), W(76, far), 11.0, z0=ground_z, seed=seed + 40, S=T)
    make_treeline_far('', W(74, far), W(74, 2), 10.0, z0=ground_z, seed=seed + 41, S=T)
    make_treeline_far('', W(-74, 2), W(-74, far), 10.0, z0=ground_z, seed=seed + 42, S=T)
    T.emit(f"{prefix}_Treeline")
    B.emit(f"{prefix}_Ground")
    if own and 'own' not in skip: _own_wall(P, prefix, win, outer, -ground_z, (2.55 if eave_z is None else eave_z) - ground_z, lower_roof, seed)
    return info


def _dir(W, u, v):
    a, b = W(0, 0), W(u, v)
    return (b[0] - a[0], b[1] - a[1])


def _slabs(S, u0, u1, v0, v1, top, step=1.5, along='u'):
    """a concrete walk or drive with its joints: slabs with a 2 cm groove between"""
    a, b = (u0, u1) if along == 'u' else (v0, v1)
    n = max(1, int(round((b - a) / step)))
    for i in range(n):
        q, r = a + (b - a) * i / n + .010, a + (b - a) * (i + 1) / n - .010
        c = dim(CONCRETE, 1.0 + .05 * (((i * 7) % 5) - 2) / 2)
        if along == 'u': S.box(q, r, v0, v1, -.12, top, c, skip=('-z',))
        else: S.box(u0, u1, q, r, -.12, top, c, skip=('-z',))


def _own_wall(P, prefix, win, outer, floor, eave, lower_roof, seed):
    """the house's own outside round the window: the sill, the casing, the siding near it, the eave with its gutter over it, the porch
    roof under it. Heights here are above the ground; the room's floor is `floor` above it"""
    S = Shape(P)
    w, h, m = win
    z0, z1 = floor + m - h / 2, floor + m + h / 2
    S.box(-w / 2 - .14, w / 2 + .14, outer - .10, outer + .10, z0 - .09, z0 - .01, TRIM)
    for sg in (-1, 1): S.box(sg * (w / 2 + .01), sg * (w / 2 + .11), outer - .01, outer + .035, z0 - .01, z1 + .1, TRIM)
    S.box(-w / 2 - .11, w / 2 + .11, outer - .01, outer + .035, z1 + .01, z1 + .11, TRIM)
    # the eave: soffit, fascia, gutter, a strip of roof over it
    S.box(-7.5, 7.5, outer, outer + .47, eave, eave + .03, dim(TRIM, .92))
    S.box(-7.6, 7.6, outer + .45, outer + .49, eave - .03, eave + .22, TRIM)
    _gutter(S.sub(lambda q: (q[1], q[0], q[2])), outer + .49, -7.6, 7.6, eave + .16, 1)
    for u in (-6.4, 6.4): _downpipe(S, u, outer, eave + .1, dv=.95)
    if lower_roof:                                                      # what an upstairs window looks down on
        _shed_roof(S, -7.4, 7.4, outer, outer + 1.75, floor - .35, floor - .95, ROOFS[seed % 4], 2)
        for u in (-7.0, -3.4, 3.4, 7.0): S.box(u - .08, u + .08, outer + 1.45, outer + 1.61, 0, floor - 1.05, TRIM)
    else:
        T = Shape(P)
        make_shrub_bed('', (-6.0, outer + .02), (-w / 2 - .2, outer + .02), depth=1.0, seed=seed, out=(0, 1), S=T, tall=.75, detail=1) if floor < 1.2 else None
        make_shrub_bed('', (w / 2 + .2, outer + .02), (6.0, outer + .02), depth=1.0, seed=seed + 1, out=(0, 1), S=T, tall=.75, detail=1) if floor < 1.2 else None
        b, k = len(S.V), len(S.F)
        S.V.extend(T.V); S.F.extend([[b + i for i in f] for f in T.F]); S.C.extend(T.C); S.M.update(k + i for i in T.M)
    S.emit(f"{prefix}_Own_Wall")
