"""deep_ramos_cloth.py — the cloth of the Ramos house, hung and dropped by Blender's own cloth solver (2026-12-24).

A quilt that is an oval cushion or a shirt that is a slab says nothing to a painter who sees only the shape. The pieces
here are real sheets and garments let fall on the real furniture. The builders read the points (deep_ramos.points): the
first build on a machine runs this for each piece it needs and keeps it in cloth_made/, which is not in git. By hand:

    blender -b --python godot/tools/blender/_props/deep_ramos_cloth.py -- --to FILE.npz [name ...]

Every piece is in its own small frame (metres, z up), given beside its maker. Numbers that must agree with the builders
(the bed, the chair, the bag, the chest) are the constants at the top.
"""
import math, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); STORE = os.path.join(HERE, 'cloth_made', 'all.npz')
TWIN_L, TWIN_W, TWIN_TOP = 1.88, 0.90, 0.56            # Diego's mattress: along x (head -x), across y, its top
DBL_L, DBL_W, DBL_TOP = 2.02, 1.42, 0.60               # Graciela's: across x, along y (head +y)
BAG_L, BAG_R = 0.66, 0.175                             # the duffel: along x


# ── meshes ───────────────────────────────────────────────────────────────────
def grid(nu, nv, fn):
    v = np.array([fn(i / (nu - 1), j / (nv - 1)) for i in range(nu) for j in range(nv)], float)
    return v, [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)]


def box(c, s):
    x, y, z = c; a, b, d = [q / 2.0 for q in s]
    return np.array([(x + i * a, y + j * b, z + k * d) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]), [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def pad(c, s, r=0.05, n=9, dent=None):
    """a mattress: a slab with a round shoulder, cut fine enough to take a dent (x, y, radius, depth)"""
    x, y, z = c; a, b, d = [q / 2.0 for q in s]; V = []; m = 26; U = np.linspace(-1, 1, m)
    def top(u, v):
        ex, ey = max(0.0, abs(u) * a - (a - r)), max(0.0, abs(v) * b - (b - r)); q = min(1.0, math.hypot(ex, ey) / r); h = z + d - r * (1 - math.sqrt(max(0.0, 1 - q * q)))
        if dent: h -= dent[3] * math.exp(-(((x + u * a - dent[0]) ** 2 + (y + v * b - dent[1]) ** 2) / dent[2] ** 2))
        return h
    V = [(x + u * a, y + v * b, top(u, v)) for u in U for v in U] + [(x + u * a, y + v * b, z - d) for u in U for v in U]; F = []
    for i in range(m - 1):
        for j in range(m - 1): k = i * m + j; F += [(k, k + m, k + m + 1, k + 1), (k + m * m, k + 1 + m * m, k + m + 1 + m * m, k + m + m * m)]
    for i in range(m - 1):
        for p, q in ((i * m, (i + 1) * m), ((i + 1) * m + m - 1, i * m + m - 1), (i + 1, i), ((m - 1) * m + i, (m - 1) * m + i + 1)): F.append((p, p + m * m, q + m * m, q))
    return np.array(V), F


def bar(p, q, r, n=8):
    p, q = np.array(p, float), np.array(q, float); t = (q - p) / np.linalg.norm(q - p); u = np.cross(t, (0, 0, 1) if abs(t[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); w = np.cross(u, t)
    V = [c + r * (math.cos(a) * u + math.sin(a) * w) for c in (p, q) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    return np.array(V), [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))]


def garment(w=.52, h=.70, sl=.56, sw=.17, neck=.17, step=.034, deep=.05, flare=0.0, slope=52.0, front=0):
    """a shirt laid out flat: front and back sewn at the sides, the shoulders and along the sleeves, open at the neck, the
    hem and the cuffs. x across, z up from the hem, the front at -y"""
    nx, nz = int(round((w / 2 + sl) / step)), int(round(h / step)); bx, sz, nk = int(round(w / 2 / step)), max(2, int(round(sw / step))), int(round(neck / 2 / step))
    cell = lambda i, k: (0 <= k < nz) and ((-bx <= i < bx) or (nz - sz - 1 <= k < nz - 1 and -nx <= i < nx)) and not (k == nz - 1 and -nk <= i < nk)
    C = [(i, k) for i in range(-nx, nx) for k in range(nz) if cell(i, k)]; num = {}
    for i, k in C:
        for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)): num[(i + a, k + b)] = num.get((i + a, k + b), 0) + 1
    def open_(i, k):
        if k == 0: return abs(i) < bx                                              # the hem
        if abs(i) == nx: return nz - sz - 1 < k < nz - 1                              # the cuffs
        return abs(i) < nk and k >= nz - 1 or (abs(i) < nk and k == nz - 1)            # the neck
    V, idx = [], {}
    for (i, k), c in sorted(num.items()):
        x, z = i * step, k * step; body = min(1.0, max(0.0, 1 - (abs(x) / (w / 2 + .01)) ** 4)) if abs(i) <= bx else 0.0; arm = 1 - abs((k - (nz - sz / 2 - 1)) / (sz / 2 + .01)) ** 3 if abs(i) > bx - 1 else 0.0
        d = max(.012, deep * max(body ** .5, .55 * max(0.0, arm) ** .5)); x *= 1 + flare * (1 - k / nz) if abs(i) <= bx else 1.0; z -= .22 * max(0.0, min(abs(x), w / 2) - neck / 2) * max(0.0, 1 - (nz - k) * step / .30)
        if abs(i) > bx:                                                           # the sleeve is cut hanging, not held out
            t, r, zs = math.radians(slope) * min(1.0, (abs(i) - bx) / 2.0), abs(x) - w / 2, (nz - 1) * step - .02; dz = z - zs; x, z = math.copysign(w / 2 + r * math.cos(t) + dz * math.sin(t), x), zs - r * math.sin(t) + dz * math.cos(t)
        if c < 4 and not open_(i, k): idx[(i, k, 0)] = idx[(i, k, 1)] = len(V); V.append((x, 0.0, z))
        else:
            for s in (0, 1): idx[(i, k, s)] = len(V); V.append((x, -d if s == 0 else d, z))
    F = []
    for i, k in C:                                                                # front: this many cells left out down its middle (a jacket undone)
        q = [(i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1)]
        if not (front and -front <= i < front): F.append(tuple(idx[(a, b, 0)] for a, b in q))
        F.append(tuple(idx[(a, b, 1)] for a, b in q[::-1]))
    F = [f for f in F if len(set(f)) == 4]; used = sorted({i for f in F for i in f}); new = {o: n for n, o in enumerate(used)}
    return np.array([V[i] for i in used], float), [tuple(new[i] for i in f) for f in F]


def turn(v, yaw=0., pitch=0., roll=0., at=(0, 0, 0)):
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    M = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]]) @ np.array([[cp, 0, sp], [0, 1, 0], [-sp, 0, cp]]) @ np.array([[1, 0, 0], [0, cr, -sr], [0, sr, cr]]); return np.asarray(v) @ M.T + np.array(at)


# ── the solver ───────────────────────────────────────────────────────────────
def curves(action):
    """the curves of an action. Blender 5 took Action.fcurves away: they lie in the action's layers now (2026-12-25: her room stopped on Andy's Blender 5, and built here on 4)"""
    return list(action.fcurves) if hasattr(action, 'fcurves') else [c for l in action.layers for s in l.strips for b in s.channelbags for c in b.fcurves]


def sim(v, f, cols, pins=None, frames=70, release=None, mass=.3, tension=25, shear=8, bend=3, damp=5, air=1., selfd=.012, dist=.008, fric=25, quality=6, press=0.):
    """pins: {vertex: [(frame, (x, y, z)), ...]} held (and carried) until `release`"""
    import bpy
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    def obj(name, vv, ff):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in vv], [], [tuple(int(i) for i in q) for q in ff]); me.update(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
    sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = frames; sc.frame_set(1)
    for i, (cv, cf) in enumerate(cols):
        c = obj('col%d' % i, cv, cf); c.modifiers.new('c', 'COLLISION'); c.collision.thickness_outer = dist; c.collision.cloth_friction = fric; c.collision.damping = .6
    o = obj('cloth', v, f)
    if pins:
        o.shape_key_add(name='Basis'); ids = sorted(pins); g = o.vertex_groups.new(name='pin'); g.add([int(i) for i in ids], 1.0, 'REPLACE'); fr = sorted({k for p in pins.values() for k, _ in p}); keys = []
        for k in fr:
            s = o.shape_key_add(name='k%d' % k); s.slider_max = 1; keys.append(s)
            for i in ids:
                for kk, xyz in pins[i]:
                    if kk == k: s.data[int(i)].co = xyz
        for j, (k, s) in enumerate(zip(fr, keys)):
            s.value = 0; s.keyframe_insert('value', frame=1 if j == 0 else fr[j - 1]); s.value = 1; s.keyframe_insert('value', frame=k)
            if j + 1 < len(fr): s.value = 0; s.keyframe_insert('value', frame=fr[j + 1])
        if fr:
            for fc in curves(o.data.shape_keys.animation_data.action):
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    m = o.modifiers.new('cl', 'CLOTH'); s = m.settings; s.quality = quality; s.mass = mass; s.tension_stiffness = s.compression_stiffness = tension; s.shear_stiffness = shear; s.bending_stiffness = bend; s.air_damping = air; s.tension_damping = s.compression_damping = damp
    if press: s.use_pressure = True; s.uniform_pressure_force = press
    if pins:
        s.vertex_group_mass = 'pin'; s.pin_stiffness = 1
        if release: s.keyframe_insert('pin_stiffness', frame=release - 1); s.pin_stiffness = 0; s.keyframe_insert('pin_stiffness', frame=release)
    c = m.collision_settings; c.distance_min = dist; c.use_self_collision = selfd > 0; c.self_distance_min = max(selfd, .001); c.collision_quality = 4; c.self_friction = 5; m.point_cache.frame_end = frames
    for k in range(1, frames + 1): sc.frame_set(k)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); return np.array([x.co[:] for x in e.vertices])


def soften(P, F, n=1, k=.5):
    """take the solver's jitter out: each point toward the middle of its neighbours"""
    a = np.array([(q[i], q[(i + 1) % len(q)]) for q in F for i in range(len(q))]); a = np.unique(np.sort(a, 1), axis=0); P = P.copy()
    for _ in range(n):
        s = np.zeros_like(P); c = np.zeros((len(P), 1)); np.add.at(s, a[:, 0], P[a[:, 1]]); np.add.at(s, a[:, 1], P[a[:, 0]]); np.add.at(c, a[:, 0], 1); np.add.at(c, a[:, 1], 1); P += k * (s / np.maximum(c, 1) - P)
    return P


GROUND = box((0, 0, -.05), (6, 6, .1)); MADE = {}


def kept(name):
    if name in MADE: return MADE[name]
    P, F = globals()[name](); P = soften(P, F, SOFT.get(name, 1), .45); MADE[name] = (P, F); return MADE[name]


# ── the pieces ───────────────────────────────────────────────────────────────
def bed_sheet():
    """Diego's top sheet, pushed to the far side (+y) and left: head at -x, the bed's middle at 0, 0, the floor at 0"""
    L, W0, nu, nv = 1.62, 1.50, 54, 50; v, f = grid(nu, nv, lambda a, b: (-.66 + L * a, -.45 + W0 * b, TWIN_TOP + .02 + .02 * math.sin(b * 26 + 3 * a) + .012 * math.sin(a * 17 + 5 * b)))
    pins = {}; jm = int(round(.88 / W0 * (nv - 1)))
    for i in range(nu):
        a = i / (nu - 1); g = .50 * (1 - a) + .60 * a + .07 * math.sin(a * 8 + .5) + .035 * math.sin(a * 19 + 1)
        for j in (0, 1, jm):
            x, y, z = v[i * nv + j]; y2 = y if j == jm else .43 - g + (.030 if j else 0); xs = x * .93 + .04 * math.sin(a * 12 + (2 if j == jm else 0))
            pins[i * nv + j] = [(30, (xs, y2, TWIN_TOP + (.02 if j == jm else .09))), (40, (xs, y2, TWIN_TOP + .02))]
    return sim(v, f, [pad((0, 0, TWIN_TOP - .10), (TWIN_L, TWIN_W, .20)), GROUND, box((0, 0, .15), (1.96, 1.0, .30))], pins, 90, 41, bend=2.5), f


def bed_blanket():
    """the blanket gone with the sheet, heavier, slid off toward the foot and over the far side"""
    L, W0, nu, nv = 1.25, 1.55, 40, 46; S = kept('bed_sheet'); v, f = grid(nu, nv, lambda a, b: (-.16 + L * a, -.40 + W0 * b, TWIN_TOP + .30 + .05 * b + .02 * math.sin(b * 20 + 3 * a) + .012 * math.sin(a * 15 + 5 * b)))
    pins = {}; jm = int(round(.84 / W0 * (nv - 1)))
    for i in range(nu):
        a = i / (nu - 1); g = .30 * (1 - a) + .66 * a + .06 * math.sin(a * 7 + 1.5) + .03 * math.sin(a * 17)
        for j in (0, 1, jm):
            x, y, z = v[i * nv + j]; y2 = y + .02 if j == jm else .45 - g + (.034 if j else 0); xs = x * .95 + .04 * math.sin(a * 11 + (2 if j == jm else 0))
            pins[i * nv + j] = [(28, (xs, y2, TWIN_TOP + (.22 if j == jm else .20))), (40, (xs, y2, TWIN_TOP + (.13 if j == jm else .10)))]
    return sim(v, f, [pad((0, 0, TWIN_TOP - .10), (TWIN_L, TWIN_W, .20)), GROUND, box((0, 0, .15), (1.96, 1.0, .30)), S], pins, 130, 41, bend=1.2, mass=.55, dist=.012, selfd=.016), f


def bag_shell(nx=30, nt=42, open_=.16, info=False):
    """the duffel before it slumps: a tube along x slit along its top, sewn shut for the last hand's breadth at each end, a
    round panel at both ends. Returns v, f and the rows of the two lips"""
    V, F, idx = [], [], {}; lips = [[], []]
    for i in range(nx + 1):
        x = -BAG_L / 2 + BAG_L * i / nx; e = min(1.0, min(i, nx - i) / 4.0); gap = open_ * e / BAG_R / 2
        for j in range(nt + 1):
            if e == 0 and j == nt: idx[(i, j)] = idx[(i, 0)]; continue
            a = math.pi / 2 + gap + (2 * math.pi - 2 * gap) * j / nt; idx[(i, j)] = len(V); V.append((x, BAG_R * math.cos(a), BAG_R + .012 + BAG_R * math.sin(a)))
        if e > 0: lips[0].append(idx[(i, 0)]); lips[1].append(idx[(i, nt)])
    for i in range(nx):
        for j in range(nt): F.append((idx[(i, j)], idx[(i + 1, j)], idx[(i + 1, j + 1)], idx[(i, j + 1)]))
    for i, s in ((0, -1), (nx, 1)):
        ring = [idx[(i, j)] for j in range(nt)]
        for r in (.72, .42, .14):
            new = []
            for j in range(nt): p = V[ring[j]]; a = math.pi / 2 + 2 * math.pi * j / nt; new.append(len(V)); V.append((p[0], BAG_R * r * math.cos(a), BAG_R + .012 + BAG_R * r * math.sin(a)))
            for j in range(nt): q = (ring[j], new[j], new[(j + 1) % nt], ring[(j + 1) % nt]); F.append(q if s > 0 else q[::-1])
            ring = new
        F.append(tuple(ring) if s > 0 else tuple(ring[::-1]))
    return (V, F, lips, idx, (nx, nt)) if info else (np.array(V, float), F, lips)


def bag():
    """the green duffel, unzipped, half full, let go: along x, its front (the pocket side) at -y, the floor at 0"""
    v, f, lips = bag_shell(); pins = {}
    for s, row in ((-1, lips[0]), (1, lips[1])):
        for k, i in enumerate(row):
            x, y, z = v[i]; a = k / (len(row) - 1.0); w = math.sin(math.pi * a) ** .7; pins[i] = [(24, (x * .95, s * (.05 + .13 * w + .015 * math.sin(9 * a + s)), z - .05 * w)), (34, (x * .93, s * (.05 + .145 * w + .015 * math.sin(9 * a + s)), z - .11 * w))]
    full = pad((0, 0, .10), (.50, .235, .17), r=.07); full2 = pad((-.10, .0, .19), (.28, .19, .05), r=.03)
    return sim(v, f, [GROUND, full, full2], pins, 75, 35, bend=30, mass=.5, tension=40, shear=20, dist=.008, selfd=.010, fric=40), f


def bag_shirt():
    """the third shirt, half in the bag: its hem inside by the +x end, the rest over the front lip and down to the floor"""
    v, f = garment(.48, .62, .19, .16, step=.034, deep=.014, slope=30.0); v[:, 0] *= .50 + .12 * np.sin(v[:, 2] * 9); v[:, 1] += .020 * np.sin(v[:, 0] * 60) + .012 * np.sin(v[:, 2] * 25); v = turn(v, yaw=.16, roll=math.pi / 2 - .10, at=(.17, .125, .33))
    B = kept('bag'); return sim(v, f, [GROUND, pad((0, 0, .12), (.50, .235, .20), r=.07), B], None, 95, bend=.8, dist=.008, selfd=.009, fric=60), f


def chair_coat():
    """a zip jacket, undone, hung by its shoulders on a chair's back: the rail (0.42 wide, its top at 0) inside it, the back of the
    jacket at +y, the seat 0.45 under at -y"""
    v, f = garment(.50, .64, .54, .17, step=.034, deep=.055, slope=80.0, front=1); v = v + np.array([0, 0, -.64 + .050]); m = (v[:, 1] < -.004); v[m, 0] *= 1.0 + .10 * np.clip((-.1 - v[m, 2]) / .5, 0, 1); v[:, 1] += .010 * np.sin(v[:, 0] * 30 + v[:, 2] * 5)
    return sim(v, f, [box((0, 0, -.035), (.40, .030, .07)), box((-.18, 0, -.25), (.032, .030, .5)), box((.18, 0, -.25), (.032, .030, .5)), box((0, -.21, -.47), (.42, .42, .04)), box((0, 0, -.96), (3, 3, .1))], None, 110, bend=.8, mass=.45, dist=.008, selfd=.010, fric=40), f


HANG = [bar((-.20, 0, -.075), (0, 0, .0), .009), bar((.20, 0, -.075), (0, 0, .0), .009), bar((-.20, 0, -.075), (.20, 0, -.075), .006)]


def _hung(w, h, sl, sw, seed, deep=.06, flare=0., neck=.15, bend=2.):
    v, f = garment(w, h, sl, sw, neck=neck, step=.042, deep=deep, flare=flare); v = v + np.array([0, 0, -h + .02]); r = np.random.RandomState(seed); v[:, 1] += .008 * np.sin(v[:, 0] * 31 + r.rand() * 6) + .008 * np.sin(v[:, 2] * 17 + r.rand() * 6); v[:, 0] *= .90 + .06 * r.rand()
    top = sorted(range(len(v)), key=lambda i: abs(abs(v[i, 0]) - neck / 2) + 2 * abs(v[i, 2] - v[:, 2].max()))[:6]
    return sim(v, f, HANG, {i: [(5, tuple(v[i])), (9, (v[i, 0], v[i, 1] * .5, .012 - .3 * abs(v[i, 0])))] for i in top}, 70, bend=bend, dist=.006, selfd=.010), f


def hung_shirt(): """on a hanger, its hook's root at 0, 0, 0"""; return _hung(.50, .70, .54, .15, 1)
def hung_tee(): return _hung(.50, .66, .18, .17, 2)
def hung_dress(): return _hung(.44, 1.05, .17, .16, 3, deep=.07, flare=.35)
def hung_dress_b(): return _hung(.42, 1.12, .46, .14, 4, deep=.08, flare=.45)
def hung_blouse(): return _hung(.46, .64, .40, .14, 5)


def basket_walls(w=.52, d=.36, h=.30):
    """an open laundry basket: its floor and four leaning walls, as solids"""
    V, F = [], []; o = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for (k, z, t) in ((.42, .012, 0), (.5, h, 0), (.5, h, .02), (.42, .035, .02)): V += [(sx * (w * k - t), sy * (d * k - t), z) for sx, sy in o]
    for r in range(3): F += [(r * 4 + j, r * 4 + (j + 1) % 4, r * 4 + 4 + (j + 1) % 4, r * 4 + 4 + j) for j in range(4)]
    return np.array(V, float), F + [(12, 13, 14, 15), (3, 2, 1, 0)]


def _drop(at, yaw, roll, before, w=.5, h=.66, sl=.2, sheet=None, bend=1.5, frames=60):
    if sheet: v, f = grid(int(sheet[0] / .034), int(sheet[1] / .034), lambda a, b: ((a - .5) * sheet[0], (b - .5) * sheet[1], 0)); v = turn(v, yaw, 0, roll, at)
    else: v, f = garment(w, h, sl, .17, step=.038, deep=.014); v = turn(v - np.array([0, 0, h / 2]), yaw, 0, math.pi / 2 + roll, at)
    r = np.random.RandomState(int(at[2] * 1000)); v[:, 2] += .02 * np.sin(v[:, 0] * 21 + r.rand() * 6) + .02 * np.sin(v[:, 1] * 17 + r.rand() * 6); c = v.mean(0); v[:, :2] = c[:2] + (v[:, :2] - c[:2]) * .86
    return sim(v, f, [GROUND, basket_walls()] + before, None, frames, bend=bend, dist=.008, selfd=.012), f


def wash_a(): """the washing in the basket, bottom first (the basket's middle at 0, 0)"""; return _drop((0, 0, .42), .3, 0, [])
def wash_b(): return _drop((.05, -.03, .50), -.5, .1, [kept('wash_a')], sheet=(.62, .80))
def wash_c(): return _drop((-.10, -.08, .55), 1.1, -.1, [kept('wash_a'), kept('wash_b')], sl=.5)


def floor_tee(): """a T-shirt dropped on the floor"""; v, f = garment(.50, .64, .19, .16, step=.036, deep=.014); v = turn(v - np.array([0, 0, .32]), .4, 0, math.pi / 2 - .5, (0, 0, .34)); v[:, 0] *= .85; v[:, 2] += .03 * np.sin(v[:, 0] * 18) + .02 * np.sin(v[:, 1] * 23); return sim(v, f, [GROUND], None, 60, bend=1.5), f


def woven_blanket():
    """the woven blanket on Graciela's bed, turned back short of the pillows, pressed down and dragged into creases where she sits at
    its +x edge; the bed's middle at 0, 0, head at +y"""
    W0, L, nu, nv = 2.16, 1.80, 66, 58
    def at(a, b):
        x, y = (a - .5) * W0, -1.20 + L * b; r = math.hypot(x - .60, y + .28); k = math.exp(-(r / .55) ** 2); t = math.atan2(y + .28, x - .60)
        return x, y, DBL_TOP + .060 + .022 * k * math.sin(9 * t + 3 * r) + .012 * math.sin(a * 23 + 5 * b) * math.sin(b * 6 + 1) + .010 * math.sin(b * 27 + 4 * a) * (abs(x) > .45)
    v, f = grid(nu, nv, at); v[:, 0] *= .985; v[:, 1] = -.30 + (v[:, 1] + .30) * .985
    return sim(v, f, [pad((0, 0, DBL_TOP - .12), (DBL_W, DBL_L, .24), r=.05, dent=(.60, -.28, .24, .07)), box((0, 0, .17), (1.55, 2.12, .34)), GROUND], None, 85, bend=1.0, mass=.40, dist=.010, selfd=.012, fric=60), f


def rocker_afghan():
    """the crocheted afghan thrown over the rocker's back: the crest rail along x at 0, 0, 0 (0.54 wide), the seat side at -y; it
    hangs lower behind (+y)"""
    v, f = grid(36, 44, lambda a, b: ((a - .5) * .80 + .05 + .04 * (b - .5), (b - .45) * 1.10, .035 + .012 * math.sin(a * 15) + .008 * math.sin(b * 21 + 3 * a)))
    rail = box((0, 0, -.030), (.56, .05, .06)); back = turn(box((0, 0, 0), (.52, .035, .62))[0], roll=.17, at=(0, -.055, -.33)), box((0, 0, 0), (1, 1, 1))[1]; hold = [i for i in range(len(v)) if abs(v[i, 1]) < .02 and abs(v[i, 0]) < .26]
    return sim(v, f, [rail, back, box((0, -.30, -.62), (.54, .50, .08)), box((0, 0, -1.08), (3, 3, .1))], {i: [(6, (v[i, 0] * .97, v[i, 1], .012)), (40, (v[i, 0] * .95, v[i, 1], .012))] for i in hold}, 95, 60, bend=2.5, mass=.45, dist=.010, selfd=.012, fric=70), f


def altar_cloth():
    """the embroidered cloth over the altar chest: the chest's top (0.40 deep in x, 0.90 along y) at z 0, the wall at +x"""
    v, f = grid(26, 54, lambda a, b: (-.40 + .58 * a, (b - .5) * 1.36, .02 + .006 * math.sin(b * 25 + 4 * a)))
    return sim(v, f, [pad((0, 0, -.20), (.42, .92, .40), r=.012), box((.27, 0, 0), (.10, 3, 3))], None, 70, bend=1.2, dist=.006, selfd=.010), f


def door_robe():
    """a cotton robe hung by its collar on the hook behind the door: the hook at 0, 0, 0, the door at +y"""
    v, f = garment(.56, 1.06, .50, .20, neck=.18, step=.042, deep=.07, flare=.12, slope=62.0); v = v + np.array([0, -.10, -1.06 + .03]); top = sorted(range(len(v)), key=lambda i: abs(v[i, 0]) + abs(v[i, 2] - v[:, 2].max()) * 2)[:5]
    pins = {i: [(20, (v[i, 0] * .25, -.035, -.005))] for i in top}
    return sim(v, f, [box((0, .05, -.6), (.9, .08, 2.4))], pins, 85, bend=3, mass=.4, dist=.008, selfd=.012), f


PIECES = [bed_sheet, bed_blanket, bag, bag_shirt, chair_coat, hung_shirt, hung_tee, hung_blouse, hung_dress, hung_dress_b, wash_a, wash_b, wash_c, floor_tee, woven_blanket, rocker_afghan, altar_cloth, door_robe]

SOFT = dict(bed_sheet=2, bed_blanket=4, bag=3, chair_coat=2, woven_blanket=1, rocker_afghan=2)      # how many times the solver's jitter is ironed out


def bake(names, store):
    have = {}; os.makedirs(os.path.dirname(os.path.abspath(store)), exist_ok=True)
    for p in PIECES:
        if names and p.__name__ not in names: continue
        t = time.time(); P, F = p(); P = soften(P, F, SOFT.get(p.__name__, 1), .45); MADE[p.__name__] = (P, F); have[p.__name__ + '_P'] = np.round(P * 1e4).astype(np.int32 if np.abs(P).max() > 3.2 else np.int16)
        n = max(len(q) for q in F); have[p.__name__ + '_F'] = np.array([list(q) + [-1] * (n - len(q)) for q in F], np.int16); print('[cloth] %-14s %5d points %.0f s, z %.2f .. %.2f' % (p.__name__, len(P), time.time() - t, P[:, 2].min(), P[:, 2].max()), flush=True)
    np.savez_compressed(store + '.part.npz', **have); os.replace(store + '.part.npz', store)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; to = STORE
    if '--to' in args: i = args.index('--to'); to = args[i + 1]; del args[i:i + 2]
    bake(args, to)
