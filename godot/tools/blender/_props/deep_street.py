# _props/deep_street.py
# ════════════════════════════════════════════════════════════════
# STREET KIT (draft 1, 2026-12-25): the ground of an outdoor set, for the
# outside views of Volume 6 chapter 1 (the Kwik Stop, Cosmic Comics).
#
#   gone, colour      take parts of another builder's set out, or repaint them
#   join_inside       everything within a box becomes one mesh (and one of glass)
#   slab, kerb_run, kerb_corner, walk_run, crack, stain
#   garage_of, drive  where a house's garage opens, and the concrete from it over the walk to the road
#   signal            a traffic signal on its mast arm
#   word_on           a word in block letters on a wall or a sign, each letter one piece
#
# Everything draws into a deep_works Shape `s`; metres, Blender Z-up.
# ════════════════════════════════════════════════════════════════
import fnmatch
import math
import random

import bpy   # type: ignore

from .deep_works import (Shape, shade, STEEL, GREY, DARK, BLACK, WHITE, YELLOW)   # noqa: F401

TAR = (0.17, 0.17, 0.175, 1.0)
WALK = (0.68, 0.66, 0.61, 1.0)
KERB = (0.70, 0.68, 0.63, 1.0)


def gone(*pats):
    """take out every object whose name fits, and what hangs under it"""
    n = 0
    for o in list(bpy.data.objects):
        try:
            hit = any(fnmatch.fnmatch(o.name, p) for p in pats)
        except ReferenceError:
            continue
        if hit:
            for c in list(o.children_recursive) + [o]:
                bpy.data.objects.remove(c, do_unlink=True)
                n += 1
    return n


def colour(pat, col):
    """one colour for every mesh whose name fits"""
    for o in bpy.data.objects:
        if o.type == 'MESH' and fnmatch.fnmatch(o.name, pat):
            a = o.data.color_attributes.get("Col") or o.data.color_attributes[0]
            a.data.foreach_set("color", list(col) * len(a.data))


def slab(s, x0, x1, y0, y1, z0, z1, col, ch=0):
    s.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), col, ch=ch)


def join_inside(name, x, y, z1):
    """every mesh that lies wholly within x (a, b), y (a, b) and under z1 in one piece, its see-through parts in another: thousands of small
    things indoors are slow to load, and nobody walks in from an outside view"""
    from mathutils import Vector
    from .geometry import join_named
    solid, clear = [], []
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or not len(o.data.vertices):
            continue
        b = [o.matrix_world @ Vector(c) for c in o.bound_box]
        if min(v.x for v in b) > x[0] and max(v.x for v in b) < x[1] and min(v.y for v in b) > y[0] and max(v.y for v in b) < y[1] and max(v.z for v in b) < z1:
            (clear if o.data.color_attributes[0].data[0].color[3] < .98 else solid).append(o.name)
    if solid: join_named(name, solid)
    if clear: join_named(name + "_Glass", clear)


def kerb_run(s, along, at, k, a0, a1, dips=()):
    """a kerb and its gutter pan. along 'X' or 'Y', at: the kerb's street face, k: +1 when the walk lies to the north / east of it.
    dips (a, b): a drive comes over it there"""
    n = [a0] + [q for d in sorted(dips) for q in (d[0] - .7, d[0], d[1], d[1] + .7)] + [a1]
    n += [a0 + 6 * i for i in range(1, int((a1 - a0) / 6) + 1)]
    n = sorted(set(q for q in n if a0 <= q <= a1))

    def h(q):
        for a, b in dips:
            if a <= q <= b: return .03
            if a - .7 < q < a: return .03 + .12 * (a - q) / .7
            if b < q < b + .7: return .03 + .12 * (q - b) / .7
        return .15
    P = (lambda q, v, z: (q, at + k * v, z)) if along == 'X' else (lambda q, v, z: (at + k * v, q, z))
    rings = []
    for q in n:
        t = h(q)
        rings.append([P(q, -.45, -.12), P(q, -.45, .006), P(q, -.06, -.012), P(q, .0, t * .6), P(q, .035, t), P(q, .16, t), P(q, .16, -.12)])
    s.loft(rings, KERB)


def walk_run(s, along, v0, v1, a0, a1, seed, dips=(), bay=1.5):
    """a walk of slabs between v0 and v1 (across), a0 to a1 (along); over a drive it dips and is one pour"""
    r = random.Random(seed)
    n = max(1, int(round((a1 - a0) / bay)))
    L = (a1 - a0) / n
    for i in range(n):
        q = a0 + L * (i + .5)
        d = any(a - .3 < q < b + .3 for a, b in dips)
        z = (.045 if d else .14) + r.uniform(-.004, .004)
        c = shade(WALK, r.uniform(.93, 1.05))
        if along == 'X': s.box((q, (v0 + v1) / 2, z - .10), (L - .02, v1 - v0, .20), c, ch=.012)
        else: s.box(((v0 + v1) / 2, q, z - .10), (v1 - v0, L - .02, .20), c, ch=.012)


def garage_of(x, y, front, w, d, garage, wing=2.6, wing_w=6.2):
    """the middle of the garage door of deep_out.make_town_house(x, y, front, w=, d=, garage=), on the ground"""
    from .deep_out import _house_frame
    return _house_frame(x, y, 0., front)(((-1 if garage == 'L' else 1) * (w / 2 - wing_w / 2), d / 2 + wing, 0.))[:2]


def drive(s, along, a, b, at, w, z, seed=0, z0=-.2, bay=2.6, z_end=None, fall=.9):
    """a concrete drive in one run from a to b along 'X' or 'Y', its middle on `at`: two slabs abreast, joints between. No grass is left between
    a garage or a lot at a and the walk at b, whose own slabs dip there (walk_run, kerb_run: the same span in `dips`). z_end: its height at b,
    reached over the last `fall` metres; a lawn that lies higher than that has to leave them free"""
    r = random.Random(seed)
    sg = 1 if b > a else -1
    m = b if z_end is None else b - sg * fall
    n = max(1, int(round(abs(m - a) / bay)))
    runs = [(a + (m - a) * i / n, a + (m - a) * (i + 1) / n, z, z) for i in range(n)] + ([(m, b, z, z_end)] if z_end is not None else [])
    for q0, q1, h0, h1 in runs:
        e0, e1 = q0 + sg * .008 * (q0 != a), q1 - sg * .008 * (q1 != b and h0 == h1)
        for k in (-1, 1):
            c = shade(WALK, r.uniform(.97, 1.03))
            u0, u1 = at + k * .008, at + k * w / 2
            P = [(e0, u0, h0), (e1, u0, h1), (e1, u1, h1), (e0, u1, h0)]
            v = [(x, y, z0) for x, y, _ in P] + P
            if along == 'Y': v = [(y, x, h) for x, y, h in v]
            s.add(v, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], c)


def crack(s, x, y, a, L, z, seed, w=.05):
    """a sealed crack: a wandering, flat bead of tar"""
    r = random.Random(seed)
    P = [(x, y)]
    for _ in range(max(2, int(L / .7))):
        a += r.uniform(-.42, .42)
        P.append((P[-1][0] + .7 * math.cos(a), P[-1][1] + .7 * math.sin(a)))
    v = []
    for i, (px, py) in enumerate(P):
        q = P[min(i + 1, len(P) - 1)]
        o = P[max(i - 1, 0)]
        dx, dy = q[0] - o[0], q[1] - o[1]
        l = math.hypot(dx, dy) or 1
        hw = w * r.uniform(.35, .65)
        v += [(px - dy / l * hw, py + dx / l * hw, z), (px + dy / l * hw, py - dx / l * hw, z)]
    s.add(v, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(P) - 1)], TAR, closed=False)


def stain(s, x, y, r_, z, seed, col=(.30, .29, .27, 1.)):
    """an oil stain: a flat blot"""
    r = random.Random(seed)
    n = 14
    s.add([(x, y, z)] + [(x + math.cos(6.283 * i / n) * r_ * r.uniform(.7, 1.15), y + math.sin(6.283 * i / n) * r_ * r.uniform(.6, 1.0), z) for i in range(n)],
          [[0, i + 1, (i + 1) % n + 1] for i in range(n)], col, closed=False)


def kerb_corner(s, cx, cy, a0, r=2.0):
    """a street corner's kerb: a quarter turn about (cx, cy) from a0 degrees, low in the middle for wheelchairs"""
    R = []
    for i in range(7):
        t = math.radians(a0 + 15 * i)
        P = lambda v, z, t=t: (cx + math.cos(t) * (r - v), cy + math.sin(t) * (r - v), z)
        h = .045 if 2 <= i <= 4 else .15
        R.append([P(-.45, -.12), P(-.45, .004), P(-.06, -.012), P(0, h * .6), P(.035, h), P(.16, h), P(.16, -.12)])
    s.loft(R, KERB)


def signal(s, x, y, to, arm=5.4, heads=(3.4, 5.1)):
    """a signal pole with its mast arm reaching to `to` degrees, two heads looking back at the drivers it stands across from"""
    g = (.46, .47, .46, 1.)
    with s.at((x, y, 0), to):
        s.lathe([(0, -.2), (.34, -.2), (.34, .16), (.20, .18), (.20, .30), (.13, .32), (.095, 6.1), (0, 6.15)], g, 14)
        s.tube([(0, 0, 5.55), (.8, 0, 5.78), (arm * .55, 0, 5.92), (arm, 0, 5.98)], [.085, .075, .06, .045], g, 10)
        s.box((.0, .20, 1.30), (.26, .20, .44), g, ch=.02)
        s.box((0, .18, 1.06), (.11, .10, .18), YELLOW, ch=.01)
        for h in heads:
            zz = 5.72
            s.box((h, -.10, zz - .04), (.62, .035, 1.30), BLACK, ch=.01)                          # the back plate
            s.box((h, -.02, zz - .04), (.34, .22, 1.02), (.80, .64, .20, 1.), ch=.02)
            for j, c in enumerate(((.72, .16, .12, 1.), (.52, .40, .14, 1.), (.16, .34, .22, 1.))):
                q = zz + .28 - j * .32
                s.box((h, -.135, q), (.22, .03, .22), c, ch=.05)
                s.prism([(h + .145 * math.cos(a), q + .145 * math.sin(a)) for a in [math.pi * i / 8 for i in range(9)]] + [(h + .125 * math.cos(a), q + .125 * math.sin(a)) for a in [math.pi * i / 8 for i in range(8, -1, -1)]], .20, BLACK, 'y', (0, -.24, 0))


def _letter(ch, w=.70, s=.20, b=.19, q=.14):
    """a block letter one unit high: (width, outline, holes). The water tower's (deep_gallatin), and the ones KWIK STOP wants"""
    if ch == 'I': return s, [(0, 0), (s, 0), (s, 1), (0, 1)], []
    if ch == 'T': return w, [((w - s) / 2, 0), ((w + s) / 2, 0), ((w + s) / 2, 1 - b), (w, 1 - b), (w, 1), (0, 1), (0, 1 - b), ((w - s) / 2, 1 - b)], []
    if ch == 'W': return 1.0, [(.18, 0), (.38, 0), (.50, .48), (.62, 0), (.82, 0), (1.0, 1), (.80, 1), (.70, .34), (.58, .80), (.42, .80), (.30, .34), (.20, 1), (0, 1)], []
    if ch == 'S': return w, [(0, 0), (w - q, 0), (w, q), (w, .595 - q), (w - q, .595), (s, .595), (s, 1 - b), (w, 1 - b), (w, 1), (q, 1), (0, 1 - q), (0, .405 + q), (q, .405), (w - s, .405), (w - s, b), (0, b)], []
    if ch == 'P': return w, [(0, 0), (s, 0), (s, .36), (w - q, .36), (w, .36 + q), (w, 1 - q), (w - q, 1), (0, 1)], [[(s, .36 + b), (w - s, .36 + b), (w - s, 1 - b), (s, 1 - b)]]
    if ch == ' ': return .34, None, []
    from .deep_gallatin import _letter as tower
    q_ = tower(ch)
    return .88 if ch == 'M' else w, q_[0], q_[1]


def word_on(s, text, at, h, col, faces='S', t=.05, width=None, gap=.16):
    """`text` in block letters h high, centred on at (x, y, z of its middle) on a face that looks 'S' or 'N'. No two pieces lie on each other.
    width: draw it narrower or wider to that width"""
    L = [_letter(c) for c in text]
    W = (sum(g[0] for g in L) + gap * (len(L) - 1)) * h
    k = (width / W) if width else 1.0
    n = 1 if faces == 'S' else -1
    u = -W / 2
    for w, out, holes in L:
        if out:
            P = lambda r, u=u: [(u + a * h, b * h - h / 2) for a, b in r]
            s.panel(P(out), lambda a, b: (at[0] + n * a * k, at[1], at[2] + b), t, col, holes=[P(r) for r in holes], out=(0, -n, 0), lift=t, step=9.)
        u += (w + gap) * h
