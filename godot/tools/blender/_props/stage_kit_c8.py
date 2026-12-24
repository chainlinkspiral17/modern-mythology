"""_props/stage_kit_c8.py — words for the plain staging sets of volume 8 (2026-12-24, draft 1).

Beside stage_kit.py and stage_kit_b.py: what the foundry town, the church, the
diner on the coast, the house on Larkspur Drive and the library of games need.
Same rules: Blender metres, x east, y north, z up; solid shapes, nothing
paper-thin. Things with a front (chairs, pews, cabinets) look to local +y at
yaw 0. A thing drawn into a Batch takes the batch as its first argument.
"""
import math, random
from .geometry import make_cyl, make_rot_box, make_tube, make_lathe, make_soft_box, make_prism, make_taper_cyl, make_blob
from .stage_kit import bx, rod, beam, shade, ball, flat, _in_wall, SPINES, GLASS, round_table
from .stage_kit_b import Batch as _Batch, loft, placed, plate

CHROME, IRON, BRASS, WHITE = (0.70, 0.72, 0.74, 1), (0.16, 0.16, 0.17, 1), (0.66, 0.51, 0.24, 1), (0.88, 0.87, 0.83, 1)
BULB, GLOW = (1.0, 0.90, 0.62, 1), (0.98, 0.76, 0.38, 1)


class Batch(_Batch):
    """stage_kit_b's Batch, its paint written the way _finalize_mesh writes it, so that a
    batch and a plain box given the same colour look the same"""
    def done(self):
        if not self.v: return None
        from .geometry import _finalize_mesh
        o = _finalize_mesh(self.name, self.v, self.f, (.5, .5, .5, 1))
        if o is None: return None
        layer = o.data.color_attributes.get("Col"); srgb = hasattr(layer.data[0], "color_srgb")
        for p, c in zip(o.data.polygons, self.c):
            for li in p.loop_indices:
                if srgb: layer.data[li].color_srgb = c
                else: layer.data[li].color = c
        return o


class plain:
    """with plain(): boxes keep their sharp edges, so that the pieces of one wall make one face"""
    def __enter__(self): from . import geometry as g; self.g, self.was = g, g.AUTO_CHAMFER; g.AUTO_CHAMFER = False
    def __exit__(self, *a): self.g.AUTO_CHAMFER = self.was


def turn(x, y, yaw, z=0.0):
    c, s = math.cos(yaw), math.sin(yaw); return lambda u, v, w=0.0: (x + u * c - v * s, y + u * s + v * c, z + w)


def slab(b, x0, x1, y0, y1, z0, z1, col):
    """six sides into a batch"""
    b.box((x0 + x1) / 2, (y0 + y1) / 2, z0, abs(x1 - x0), abs(y1 - y0), z1 - z0, col)


def hexa(b, p, q, col):
    """a solid between two like faces, wound outward whichever way they were given"""
    n = len(p); c = [sum(v[i] for v in list(p) + list(q)) / (2 * n) for i in range(3)]; u = [p[1][i] - p[0][i] for i in range(3)]; v = [p[2][i] - p[1][i] for i in range(3)]
    m = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); inward = sum(m[i] * (c[i] - p[0][i]) for i in range(3)) > 0
    b.hexa(p if inward else p[::-1], q if inward else q[::-1], col)


# ── arches and church windows ──────────────────────────────────────

def arch_pts(c, spring, top, w, pointed=True, n=8):
    """the curve of an arch from its left foot over the crown to its right foot, (along, z)"""
    h = w / 2.0; r = top - spring; out = []
    if pointed:
        R = (h * h + r * r) / (2 * h)                                                      # two arcs, each struck from the springing line
        left = [(c - h + R - R * math.cos(t), spring + R * math.sin(t)) for t in [math.asin(min(1, r / R)) * i / n for i in range(n + 1)]] if r >= h else [(c - h + h * i / n, spring + r * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]
        out = left + [(2 * c - u, z) for u, z in left[:-1][::-1]]
    else: out = [(c - h * math.cos(math.pi * i / (2 * n)), spring + r * math.sin(math.pi * i / (2 * n))) for i in range(2 * n + 1)]
    return out


def arch_fill(name, side, at, c, spring, top, w, col, t=0.2, pointed=True, d0=0.0):
    """closes the corners of a square hole of wall() above an arch: hole z1 must be `top`"""
    b = Batch(name); P = _in_wall(side, at); A = arch_pts(c, spring, top, w, pointed)
    for (u0, z0), (u1, z1) in zip(A, A[1:]):
        if top - min(z0, z1) < .004: continue
        q = lambda d: [P(u0, d, z0), P(u1, d, z1), P(u1, d, top + .002), P(u0, d, top + .002)]
        if abs(u1 - u0) > 1e-4: hexa(b, q(d0), q(-t), col)
    b.done()


def arch_trim(name, side, at, c, z0, spring, top, w, col, k=.14, out=.06, back=0.0, pointed=True, legs=True):
    """a moulding round an arched hole"""
    b = Batch(name); P = _in_wall(side, at); A = arch_pts(c, spring, top, w, pointed); m = ((c, spring))
    def push(u, z): d = math.hypot(u - c, z - spring) or 1; return (u + (u - c) / d * k, z + (z - spring) / d * k)
    for a, e in zip(A, A[1:]): p, q = push(*a), push(*e); f = lambda d: [P(a[0], d, a[1]), P(e[0], d, e[1]), P(q[0], d, q[1]), P(p[0], d, p[1])]; hexa(b, f(out), f(-back), col)
    if legs:
        for s in (-1, 1): f = lambda d: [P(c + s * w / 2, d, z0), P(c + s * (w / 2 + k), d, z0), P(c + s * (w / 2 + k), d, spring), P(c + s * w / 2, d, spring)]; hexa(b, f(out), f(-back), col)
    b.done()


def leaded(name, side, at, c, z0, spring, top, w, cols, lead=(0.12, 0.12, 0.14, 1), lights=1, t=0.2, pointed=True, rows=7, seed=0, bar=.05):
    """the glass of an arched window: coloured panes set in the hole, mullions, a bit of tracery"""
    rnd = random.Random(seed); P = _in_wall(side, at); A = arch_pts(c, spring, top, w, pointed, 6); b = Batch(f"{name}_Panes"); g = t * .55
    def roof(u):
        for (u0, za), (u1, zb) in zip(A, A[1:]):
            if u0 - 1e-6 <= u <= u1 + 1e-6: return za + (zb - za) * (u - u0) / max(1e-6, u1 - u0)
        return spring
    n = max(2, int(round(w / .22))); us = [c - w / 2 + w * i / n for i in range(n + 1)]; m = max(rows, int((top - z0) / .3)); zs = [z0 + (top - z0) * j / m for j in range(m + 1)]
    for i in range(n):
        for j in range(m):
            tl, tr = min(zs[j + 1], roof(us[i])), min(zs[j + 1], roof(us[i + 1]))
            if max(tl, tr) - zs[j] < .01: continue
            tl, tr = max(tl, zs[j] + .001), max(tr, zs[j] + .001); f = lambda d: [P(us[i], d, zs[j]), P(us[i + 1], d, zs[j]), P(us[i + 1], d, tr), P(us[i], d, tl)]; hexa(b, f(-g + .012), f(-g - .012), shade(cols[rnd.randrange(len(cols))], rnd.uniform(.85, 1.15)))
    b.done(); flat(f"{name}_Behind", side, at, c - w / 2, c + w / 2, -g - .05, -g - .03, spring - .05, top, shade(cols[0], .9))      # no daylight between glass and arch
    for i in range(1, lights): u = c - w / 2 + w * i / lights; flat(f"{name}_Mullion_{i}", side, at, u - bar, u + bar, -g - .06, -g + .06, z0, roof(u), lead)
    for j in range(1, 4): z = z0 + (spring - z0) * j / 4; flat(f"{name}_Bar_{j}", side, at, c - w / 2, c + w / 2, -g - .025, -g + .025, z - .015, z + .015, lead)
    if lights > 1:                                                                         # each light its own small arch, a ring above
        for i in range(lights): q = w / lights; make_tube(f"{name}_Head_{i}", [P(u, -g + .02, z) for u, z in arch_pts(c - w / 2 + q * (i + .5), spring - .1, spring + q * .55, q, True, 4)], bar * .8, lead, segments=5)
        r = min(.24 * w, (top - spring) * .30); zc = spring + (top - spring) * .55; make_tube(f"{name}_Eye", [P(c + r * math.cos(math.tau * k / 16), -g + .02, zc + r * math.sin(math.tau * k / 16)) for k in range(17)], bar * .7, lead, segments=5)


def truss(name, y, x0, x1, z, rise, col, w=.18, h=.24, king=True, collar=.45, braces=True):
    """an open roof truss across the room: tie beam, rafters, collar, king post"""
    c = (x0 + x1) / 2; bx(f"{name}_Tie", x0, x1, y - w / 2, y + w / 2, z, z + h, col)
    for s, e in ((-1, x0), (1, x1)):
        beam(f"{name}_Rafter_{s:+d}", (e, y, z + h * .6), (c, y, z + rise), w, h * .9, col)
        if braces: beam(f"{name}_Brace_{s:+d}", (c, y, z + h), (c + s * (x1 - x0) * .23, y, z + rise * .50), w * .7, h * .6, col); beam(f"{name}_Knee_{s:+d}", (e, y, z - .9), (e - s * .9, y, z + .02), w * .7, h * .6, col)
    if king: bx(f"{name}_King", c - w / 2, c + w / 2, y - w * .45, y + w * .45, z, z + rise, col)
    if collar: q = 1 - collar; bx(f"{name}_Collar", c - (x1 - x0) / 2 * q, c + (x1 - x0) / 2 * q, y - w * .35, y + w * .35, z + rise * collar - h * .3, z + rise * collar + h * .3, col)


def slopes(name, x0, x1, y0, y1, z, rise, col, t=.12, over=0.0, rafters=0, rcol=None, gable=None):
    """a pitched roof with its ridge along y, seen from under and from above"""
    c = (x0 + x1) / 2; e = rise / ((x1 - x0) / 2) * over
    for s, a in ((-1, x0), (1, x1)): b = Batch(f"{name}_{s:+d}"); q = lambda k: [(a + s * over, y0, z - e + k), (a + s * over, y1, z - e + k), (c, y1, z + rise + k), (c, y0, z + rise + k)]; hexa(b, q(0), q(t), col); b.done()
    for i in range(rafters):
        y = y0 + (y1 - y0) * (i + .5) / rafters
        for s, a in ((-1, x0), (1, x1)): beam(f"{name}_Raft_{i}{s:+d}", (a, y, z - .06), (c, y, z + rise - .06), .09, .12, rcol or shade(col, .7))
    if gable:
        for i, y in enumerate((y0, y1)): make_prism(f"{name}_Gable_{i}", (c, y + (-.1 if i == 0 else .1), z), [(x0 - c, 0), (x1 - c, 0), (0, rise)], .2, gable, axis="Y")


# ── seats and tables ───────────────────────────────────────────────

def chrome_chair(name, x, y, yaw, col, z=0.0, up=False):
    """a kitchen dinette chair on bent chrome legs. up=True: turned over, seat down on a table top at z"""
    def go():
        for s in (-1, 1):
            make_tube(f"{name}_Front_{s:+d}", [(s * .20, .23, 0), (s * .185, .17, .44)], .013, CHROME, segments=6)
            make_tube(f"{name}_Back_{s:+d}", [(s * .20, -.25, 0), (s * .185, -.19, .45), (s * .185, -.24, .86)], .013, CHROME, segments=6); rod(f"{name}_Side_{s:+d}", (s * .19, -.21, .20), (s * .19, .20, .20), .009, CHROME, 5)
        make_soft_box(f"{name}_Seat", (0, 0, .455), (.42, .42, .07), col, round=.35, puff=.05); make_rot_box(f"{name}_BackPad", (0, -.215, .72), (.40, .05, .30), col, roll=.10)
    if up: placed(go, (0, 0, 0), pitch=math.pi); placed_last(name, x, y, z, yaw, .49)
    else: placed(go, (x, y, z), yaw)


def placed_last(name, x, y, z, yaw, h):
    from .geometry import bpy
    if not bpy: return
    c, s = math.cos(yaw), math.sin(yaw)
    for o in bpy.data.objects:
        if o.name.startswith(name + "_"):
            for v in o.data.vertices: a, b, q = v.co; v.co = (x + a * c - b * s, y + a * s + b * c, z + h + q)
            o.data.update()


def wood_chair(name, x, y, yaw, col, z=0.0, up=False, seat=None):
    """a plain bentwood chair; up=True: turned over on a table whose top is at z"""
    def go():
        for s in (-1, 1): rod(f"{name}_Front_{s:+d}", (s * .19, .19, 0), (s * .17, .16, .43), .018, col, 7); make_tube(f"{name}_Back_{s:+d}", [(s * .20, -.22, 0), (s * .18, -.18, .44), (s * .17, -.24, .88)], .018, col, segments=7); rod(f"{name}_Side_{s:+d}", (s * .185, -.20, .20), (s * .18, .175, .20), .010, col, 5)
        rod(f"{name}_Cross", (-.185, .175, .24), (.185, .175, .24), .010, col, 5); make_soft_box(f"{name}_Seat", (0, -.01, .45), (.42, .41, .045), seat or col, round=.3)
        for k, zz in enumerate((.60, .72, .85)): make_rot_box(f"{name}_Slat_{k}", (0, -.205 - .06 * (zz - .5), zz), (.36, .022, .06), col, roll=.12)
    if up: placed(go, (0, 0, 0), pitch=math.pi); placed_last(name, x, y, z, yaw, .475)
    else: placed(go, (x, y, z), yaw)


def bar_stool(name, x, y, col, h=.76, r=.19, z=0.0):
    """a round diner stool on a chrome post"""
    make_lathe(name, (x, y, z), [(0, 0), (.20, 0), (.19, .03), (.05, .07), (.045, h - .14), (r * .9, h - .12), (r * .98, h - .10), (0, h - .10)], CHROME, segments=16); make_lathe(f"{name}_Pad", (x, y, z), [(0, h - .10), (r, h - .10), (r * 1.03, h - .05), (r * .9, h), (0, h + .01)], col, segments=16)
    make_tube(f"{name}_Ring", [(x + math.cos(math.tau * k / 14) * .15, y + math.sin(math.tau * k / 14) * .15, z + .22) for k in range(15)], .011, CHROME, segments=5)


def wood_stool(name, x, y, col, h=.70, r=.17, top=None):
    """four splayed legs, a round top, a ring"""
    make_lathe(f"{name}_Top", (x, y, h - .05), [(0, 0), (r, 0), (r * 1.05, .02), (r, .05), (0, .055)], top or col, segments=16)
    for k in range(4): a = math.pi / 4 + k * math.pi / 2; rod(f"{name}_Leg_{k}", (x + math.cos(a) * r * 1.25, y + math.sin(a) * r * 1.25, 0), (x + math.cos(a) * r * .72, y + math.sin(a) * r * .72, h - .04), .018, col, 7)
    make_tube(f"{name}_Ring", [(x + math.cos(math.tau * k / 14) * r * 1.02, y + math.sin(math.tau * k / 14) * r * 1.02, h * .36) for k in range(15)], .011, col, segments=5)


def pew(name, x, y, L, yaw=0.0, col=(0.36, 0.23, 0.15, 1), ends=None, panel=False, head=.0):
    """a church bench L long, its people facing local +y; (x, y) is the middle of the seat"""
    P = turn(x, y, yaw); e = ends or shade(col, .85); b = Batch(name); B = lambda u, v, z, w, d, h, c: b.box(*P(u, v, z), w, d, h, c, yaw=yaw)
    B(0, .02, .41, L, .40, .045, col); B(0, -.20, .30, L, .045, .56, shade(col, .95)); B(0, -.205, .86, L, .085, .05, col); B(0, .12, .12, L, .03, .29, shade(col, .8)); B(0, -.33, .52, L, .14, .025, col)
    if panel:
        n = max(2, int(L / .5))
        for k in range(n): B(-L / 2 + L * (k + .5) / n, -.235, .14, L / n * .78, .03, .62, shade(col, .8))
        B(0, -.21, .02, L, .05, .80, col)
    b.done()
    for s in (-1, 1): p = [(-.27, 0), (.24, 0), (.24, .40), (.20, .60), (-.04, .66), (-.10, .90 + head), (-.20, .98 + head), (-.30, .90 + head)]; placed(lambda: make_prism(f"{name}_End_{s:+d}", (0, 0, 0), p, .07, e, axis="X"), P(s * (L / 2 + .03), 0, 0), yaw)


def booth(name, x, y, w, yaw, col, wood, table=None, one=False, chairs=False, z=0.0):
    """a diner booth standing with its open side to local -y and its end wall at local y 0, two benches with a table between; w is the bench length out from the wall"""
    P = turn(x, y, yaw, z)
    for s in ((-1,) if one else (-1, 1)):
        make_rot_box(f"{name}_Plinth_{s:+d}", P(s * .82, -w / 2, .13), (.52, w, .26), wood, yaw=yaw); make_soft_box(f"{name}_Seat_{s:+d}", P(s * .80, -w / 2, .37), (.56, w - .02, .20), col, yaw=yaw, round=.25, puff=.05); make_rot_box(f"{name}_Shell_{s:+d}", P(s * 1.13, -w / 2, .54), (.08, w, 1.08), wood, yaw=yaw)
        n = max(3, int(w / .20))
        for k in range(n): make_soft_box(f"{name}_Roll_{s:+d}{k}", P(s * 1.05, -w * (k + .5) / n, .76), (.13, w / n * .98, .58), col, yaw=yaw, round=.4)
    if table: make_rot_box(f"{name}_Table_Top", P(0, -w / 2 + .02, .73), (.74, w - .08, .045), table, yaw=yaw); make_rot_box(f"{name}_Table_Edge", P(0, -w / 2 + .02, .725), (.76, w - .06, .03), CHROME, yaw=yaw); q = P(0, -w / 2, 0); make_cyl(f"{name}_Table_Post", (q[0], q[1], z + .36), .04, .70, IRON, segments=10); make_cyl(f"{name}_Table_Foot", (q[0], q[1], z + .02), .24, .04, IRON, segments=16)


# ── arcade cabinets ────────────────────────────────────────────────

def arcade(name, x, y, yaw, body, side, *, art=None, marquee=(0.30, 0.42, 0.50, 1), screen=(0.05, 0.07, 0.07, 1), panel=None, trim=None, w=.66, h=1.78, stick=(0.72, 0.16, 0.12, 1), buttons=3, seed=0, z=0.0):
    """an upright game cabinet looking to local +y, its back at y -.38. `art` is a list of (polygon in (y, z) metres, colour) on both side panels"""
    P = [(-.38, 0), (.32, 0), (.32, .10), (.36, .12), (.36, .82), (.47, .90), (.47, .98), (.15, 1.07), (.03, 1.52), (.24, 1.60), (.24, h), (-.34, h), (-.38, h - .05)]; trim = trim or shade(body, .6); panel = panel or shade(body, .75)
    def go():
        make_prism(f"{name}_Body", (0, 0, 0), [(-.36, .02), (.30, .02), (.33, .13), (.33, .81), (.44, .90), (.44, .95), (.10, 1.05), (-.03, 1.52), (.20, 1.62), (.22, h - .03), (-.33, h - .03), (-.36, h - .07)], w - .06, body, axis="X")
        for s in (-1, 1):
            make_prism(f"{name}_Side_{s:+d}", (s * (w / 2 - .015), 0, 0), P, .035, side, axis="X"); make_tube(f"{name}_Edge_{s:+d}", [(s * (w / 2 - .015), a, b) for a, b in P[2:] ], .014, trim, segments=5)
            for i, (poly, c) in enumerate(art or ()): make_prism(f"{name}_Art_{s:+d}{i}", (s * (w / 2 + .004 + .0015 * i), 0, 0), poly, .006, c, axis="X")
        a, b = (.10, 1.075), (-.02, 1.50); plate(f"{name}_Bezel", [(-w / 2 + .04, a[0] + .012, a[1]), (w / 2 - .04, a[0] + .012, a[1]), (w / 2 - .04, b[0] + .012, b[1]), (-w / 2 + .04, b[0] + .012, b[1])], .02, (0.07, 0.07, 0.08, 1))
        q = lambda f, d: (a[0] + (b[0] - a[0]) * f + d, a[1] + (b[1] - a[1]) * f); lo, hi = q(.12, .030), q(.90, .030); plate(f"{name}_Screen", [(-w / 2 + .10, *lo), (w / 2 - .10, *lo), (w / 2 - .10, *hi), (-w / 2 + .10, *hi)], .012, screen)
        bx(f"{name}_Marquee", -w / 2 + .03, w / 2 - .03, .19, .238, 1.625, h - .025, marquee); plate(f"{name}_Panel", [(-w / 2 + .03, .455, .935), (w / 2 - .03, .455, .935), (w / 2 - .03, .14, 1.055), (-w / 2 + .03, .14, 1.055)], .02, panel)
        t = lambda v: .955 + (.455 - v) * .381
        rod(f"{name}_Stick", (.13, .32, t(.32) - .02), (.13, .31, t(.32) + .085), .008, IRON); ball(f"{name}_StickBall", .13, .31, t(.32) + .10, .024, stick)
        for k in range(buttons): make_cyl(f"{name}_Button_{k}", (-.03 - .075 * k, .32 + .02 * (k % 2), t(.33) + .008), .019, .02, ((.72, .18, .14, 1), (.82, .70, .30, 1), (.30, .45, .62, 1))[k % 3], segments=10)
        bx(f"{name}_CoinDoor", -.15, .15, .325, .345, .20, .66, (0.10, 0.10, 0.11, 1))
        for k in (-1, 1): bx(f"{name}_Slot_{k:+d}", k * .065 - .035, k * .065 + .035, .343, .355, .48, .60, (0.44, 0.20, 0.10, 1))
        bx(f"{name}_CoinBox", -.13, .13, .343, .352, .22, .40, (0.15, 0.15, 0.16, 1))
    placed(go, (x, y, z), yaw)


# ── books, drawers ─────────────────────────────────────────────────

def book_row(b, P, u0, u1, d0, d1, z, h, rnd, cols=SPINES, coarse=1.0, fill=.96):
    """a row of spines into a batch; P(u, d, z) is a wall's own frame"""
    u = u0
    while u < u0 + (u1 - u0) * fill - .02:
        w = min(rnd.uniform(.03, .062) * coarse, u1 - u); hh = h * rnd.uniform(.70, .96); a, c = P(u + .002, d0, 0), P(u + w - .002, d1 - rnd.uniform(0, .02), 0); slab(b, min(a[0], c[0]), max(a[0], c[0]), min(a[1], c[1]), max(a[1], c[1]), z, z + hh, shade(cols[rnd.randrange(len(cols))], rnd.uniform(.8, 1.2))); u += w


def book_wall(name, side, at, u0, u1, z0, z1, col, bay=1.1, step=.36, depth=.34, seed=0, coarse=1.0, cornice=True, cols=SPINES):
    """a tall library wall: uprights, shelves and books, all in two meshes"""
    P = _in_wall(side, at); rnd = random.Random(seed + 11); b, k = Batch(f"{name}_Books"), Batch(f"{name}_Case")
    def F(ua, ub, da, db, za, zb, c): p, q = P(ua, da, 0), P(ub, db, 0); slab(k, min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1]), za, zb, c)
    n = max(1, round((u1 - u0) / bay)); w = (u1 - u0) / n; F(u0, u1, 0, .03, z0, z1, shade(col, .6)); m = max(1, int((z1 - z0 - .12) / step)); st = (z1 - z0 - .12) / m
    for i in range(n + 1): u = u0 + w * i; F(max(u0, u - .035), min(u1, u + .035), .03, depth + .03, z0, z1, col)
    F(u0, u1, .03, depth + .02, z0, z0 + .12, shade(col, .85))
    if cornice: F(u0, u1, .03, depth + .09, z1 - .05, z1 + .07, col)
    for j in range(m):
        z = z0 + .12 + st * j; F(u0, u1, .03, depth, z - .03, z, col)
        for i in range(n): book_row(b, P, u0 + w * i + .045, u0 + w * (i + 1) - .045, .05, depth - .03, z, st - .05, rnd, cols, coarse, rnd.uniform(.82, .99))
    b.done(); k.done()


def drawer_wall(name, side, at, u0, u1, z0, z1, col, bay=.9, step=.17, depth=.5, label=(0.74, 0.68, 0.54, 1), pull=BRASS, skip=()):
    """flat files or a card catalogue: drawer fronts with their pulls and a label each"""
    P = _in_wall(side, at); b = Batch(name)
    def F(ua, ub, da, db, za, zb, c): p, q = P(ua, da, 0), P(ub, db, 0); slab(b, min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1]), za, zb, c)
    n = max(1, round((u1 - u0) / bay)); w = (u1 - u0) / n; m = max(1, round((z1 - z0 - .10) / step)); st = (z1 - z0 - .10) / m; F(u0, u1, 0, depth, z0, z1, shade(col, .72))
    for i in range(n + 1): u = u0 + w * i; F(max(u0, u - .03), min(u1, u + .03), depth, depth + .035, z0, z1, shade(col, .9))
    for i in range(n):
        for j in range(m):
            a, e, z = u0 + w * i + .035, u0 + w * (i + 1) - .035, z0 + .09 + st * j; F(a, e, depth, depth + .022, z + .008, z + st - .008, shade(col, 1.0 + .05 * ((i * 3 + j) % 3 - 1)))
            c = (a + e) / 2; F(c - .055, c + .055, depth + .022, depth + .028, z + st * .32, z + st * .72, label)
            if w > .5:
                for s in (-1, 1): F(c + s * w * .33 - .045, c + s * w * .33 + .045, depth + .022, depth + .05, z + st * .42, z + st * .58, pull)
            else: F(c - .03, c + .03, depth + .022, depth + .05, z + st * .16, z + st * .27, pull)
    F(u0, u1, 0, depth + .06, z1, z1 + .04, col); b.done()


# ── lamps ──────────────────────────────────────────────────────────

def pendant(name, x, y, z, top, col, r=.20, glow=GLOW):
    """a hanging enamel shade: its rim at z, its cord up to `top`"""
    rod(f"{name}_Cord", (x, y, z + r * .8), (x, y, top), .010, IRON, 5); make_lathe(f"{name}_Shade", (x, y, z), [(r, 0), (r * .92, r * .25), (r * .3, r * .75), (r * .22, r), (0, r), (0, r * .9), (r * .2, r * .66), (r * .85, r * .18), (r * .93, 0)], col, segments=16, loop=False); ball(f"{name}_Bulb", x, y, z + r * .18, r * .30, glow)


def globe(name, x, y, z, r=.16, top=None, col=BULB, cap=BRASS):
    ball(name, x, y, z, r, col)
    make_cyl(f"{name}_Cap", (x, y, z + r), r * .42, r * .3, cap, segments=10)
    if top: rod(f"{name}_Rod", (x, y, z + r), (x, y, top), .012, cap, 5)


def oil_lamp(name, x, y, z, top=None, s=1.0, col=BRASS):
    """a hanging oil lantern: glass chimney in a brass cage; its foot at z"""
    make_lathe(f"{name}_Tank", (x, y, z), [(0, 0), (.05 * s, .01), (.12 * s, .07 * s), (.12 * s, .11 * s), (.06 * s, .16 * s), (0, .16 * s)], col, segments=12); make_lathe(f"{name}_Glass", (x, y, z + .16 * s), [(0, 0), (.06 * s, 0), (.105 * s, .10 * s), (.06 * s, .24 * s), (0, .24 * s)], GLOW, segments=12); make_lathe(f"{name}_Hood", (x, y, z + .40 * s), [(0, 0), (.13 * s, 0), (.05 * s, .07 * s), (0, .09 * s)], col, segments=12)
    for k in range(3): a = k * math.tau / 3 + .3; make_tube(f"{name}_Arm_{k}", [(x + math.cos(a) * .12 * s, y + math.sin(a) * .12 * s, z + .10 * s), (x + math.cos(a) * .15 * s, y + math.sin(a) * .15 * s, z + .32 * s), (x, y, z + .60 * s)], .008, col, segments=5)
    if top: rod(f"{name}_Chain", (x, y, z + .58 * s), (x, y, top), .010, IRON, 5)


def candles(name, pts, h=.20, r=.022, stick=BRASS, wax=(0.92, 0.88, 0.76, 1)):
    for i, (x, y, z) in enumerate(pts): k = h * (.8 + .4 * ((i * 7) % 5) / 5); make_lathe(f"{name}_Stick_{i}", (x, y, z), [(0, 0), (r * 2.2, 0), (r * 1.9, .02), (r * .6, .04), (r * .6, .10), (r * 1.7, .12), (0, .12)], stick, segments=10); make_cyl(f"{name}_Wax_{i}", (x, y, z + .12 + k / 2), r, k, wax, segments=8); make_lathe(f"{name}_Flame_{i}", (x, y, z + .125 + k), [(0, 0), (r * .55, .02), (0, .06)], (1.0, .84, .42, 1), segments=6)


# ── loose things ───────────────────────────────────────────────────

def coil(name, x, y, z, r=.24, turns=4, col=(0.60, 0.50, 0.34, 1), t=.022):
    n = 18 * turns; make_tube(name, [(x + math.cos(math.tau * k / 18) * (r - .010 * (k // 18)), y + math.sin(math.tau * k / 18) * (r - .010 * (k // 18)), z + t + 1.7 * t * k / 18) for k in range(n)], t, col, segments=5)


def barrel(name, x, y, z=0.0, r=.28, h=.80, col=(0.44, 0.33, 0.23, 1), hoop=(0.30, 0.27, 0.26, 1)):
    make_lathe(name, (x, y, z), [(0, 0), (r * .84, 0), (r, h * .5), (r * .84, h), (r * .76, h), (r * .76, h - .05), (0, h - .05)], col, segments=16)
    for k, f in enumerate((.12, .34, .66, .88)): q = r * (1 - .16 * abs(f - .5) * 2) + .008; make_cyl(f"{name}_Hoop_{k}", (x, y, z + h * f), q, .035, hoop, segments=16)


def crate(name, x, y, z, w, d, h, col, yaw=0.0, slats=3):
    b = Batch(name); P = turn(x, y, yaw, z); b.box(*P(0, 0, .01), w * .94, d * .94, h - .03, shade(col, .55), yaw=yaw)
    for k in range(slats):
        zz = h * k / slats + .008
        for s in (-1, 1): b.box(*P(0, s * (d / 2 - .01), zz), w, .02, h / slats - .02, shade(col, .95 + .05 * k), yaw=yaw); b.box(*P(s * (w / 2 - .01), 0, zz), .02, d, h / slats - .02, shade(col, .9 + .05 * k), yaw=yaw)
    for s in (-1, 1):
        for q in (-1, 1): b.box(*P(s * (w / 2 - .03), q * (d / 2 + .004), 0), .06, .02, h, col, yaw=yaw)
    b.done()


def crab_pot(name, x, y, z, w=.85, d=.60, h=.36, yaw=0.0, col=(0.38, 0.33, 0.25, 1), net=(0.24, 0.34, 0.33, 1)):
    P = turn(x, y, yaw, z); b = Batch(name); t = .035
    for u in (-1, 1):
        for v in (-1, 1): b.box(*P(u * (w / 2 - t / 2), v * (d / 2 - t / 2), 0), t, t, h, col, yaw=yaw)
    for zz in (0, h - t):
        for v in (-1, 1): b.box(*P(0, v * (d / 2 - t / 2), zz), w, t, t, col, yaw=yaw); b.box(*P(v * (w / 2 - t / 2), 0, zz), t, d, t, col, yaw=yaw)
    b.box(*P(0, 0, .04), w - .10, d - .10, h - .09, shade(net, .5), yaw=yaw)
    for k in range(1, 6):
        for v in (-1, 1): b.box(*P(-w / 2 + w * k / 6, v * (d / 2 - .02), .02), .012, .014, h - .04, net, yaw=yaw)
    for k in range(1, 5):
        for u in (-1, 1): b.box(*P(u * (w / 2 - .02), -d / 2 + d * k / 5, .02), .014, .012, h - .04, net, yaw=yaw)
        b.box(*P(0, -d / 2 + d * k / 5, h - .035), w, .012, .012, net, yaw=yaw)
    for k in (1, 2):
        for v in (-1, 1): b.box(*P(0, v * (d / 2 - .02), h * k / 3), w, .014, .012, net, yaw=yaw); b.box(*P(v * (w / 2 - .02), 0, h * k / 3), .014, d, .012, net, yaw=yaw)
    b.done()


def gull(name, x, y, z, yaw=0.0, s=1.0, fly=False, flap=.3):
    """a herring gull, beak to local +y; standing at z, or flying round z"""
    def go():
        g, w = (0.52, 0.55, 0.60, 1), (0.92, 0.92, 0.90, 1); o = 0 if fly else .17
        make_soft_box(f"{name}_Body", (0, 0, o), (.13, .36, .13), w, round=.9); ball(f"{name}_Head", 0, .19, o + (.03 if fly else .10), .055, w); rod(f"{name}_Beak", (0, .23, o + (.03 if fly else .095)), (0, .30, o + (.02 if fly else .08)), .012, (0.86, 0.66, 0.24, 1), 6)
        if fly:
            for k in (-1, 1): plate(f"{name}_WingA_{k:+d}", [(k * .05, .10, .03), (k * .34, .14, .03 + flap * .34), (k * .34, -.02, .03 + flap * .34), (k * .05, -.08, .03)], .02, g); plate(f"{name}_WingB_{k:+d}", [(k * .34, .14, .03 + flap * .34), (k * .70, .02, .03 + flap * .22), (k * .66, -.03, .03 + flap * .22), (k * .34, -.02, .03 + flap * .34)], .018, shade(g, .75))
        else:
            for k in (-1, 1): make_soft_box(f"{name}_Wing_{k:+d}", (k * .06, -.05, o + .03), (.05, .34, .10), g, round=.8); rod(f"{name}_Leg_{k:+d}", (k * .03, 0, 0), (k * .03, .01, .12), .008, (0.80, 0.56, 0.44, 1), 5)
        make_rot_box(f"{name}_Tail", (0, -.21, o), (.09, .12, .025), w)
    placed(go, (x, y, z), yaw, s=s)


def coat(name, x, y, z, yaw=0.0, col=(0.30, 0.27, 0.20, 1), h=.95, w=.42):
    """a coat on a hook: its collar at (x, y, z), hanging down against local y 0, out to -y"""
    P = turn(x, y, yaw, z); rings = []
    for zz, k, d in ((0, .20, .07), (-.10, .62, .13), (-.35, .80, .17), (-.70, .92, .18), (-h, 1.0, .20)):
        q = []
        for i in range(12): a = math.tau * i / 12; f = 1 + .12 * math.cos(a * 5 + zz * 3); q.append(P(math.cos(a) * w / 2 * k * f, -.02 - d / 2 + math.sin(a) * d / 2 * f, zz))
        rings.append(q)
    loft(name, rings[::-1], col); c = P(0, .0, .04); rod(f"{name}_Hook", P(0, .02, .05), P(0, -.10, .02), .012, IRON)
    for s in (-1, 1): make_tube(f"{name}_Sleeve_{s:+d}", [P(s * w * .30, -.12, -.10), P(s * w * .50, -.13, -.35), P(s * w * .52, -.12, -.66)], .055, shade(col, .92), segments=7)


def mug(name, x, y, z, col=WHITE, r=.040, h=.095, yaw=0.0):
    make_lathe(name, (x, y, z), [(0, 0), (r, 0), (r, h), (r * .85, h), (r * .82, h * .85), (0, h * .85)], col, segments=12); P = turn(x, y, yaw, z); make_tube(f"{name}_Ear", [P(r * .9, 0, h * .8), P(r * 1.7, 0, h * .72), P(r * 1.7, 0, h * .35), P(r * .9, 0, h * .22)], .007, col, segments=5)


def rail(name, pts, h=1.05, col=(0.36, 0.34, 0.33, 1), r=.024, step=1.6, mid=True, z=0.0, foot=True):
    """a pipe rail along points (x, y)"""
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / step))
        for zz in ((h, h * .52) if mid else (h,)): rod(f"{name}_Bar_{i}{zz:.2f}", (*a, z + zz), (*b, z + zz), r, col, 8)
        for k in range(n + (i == len(pts) - 2)): x, y = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n; rod(f"{name}_Post_{i}_{k}", (x, y, z - .02), (x, y, z + h), r, col, 8); (make_cyl(f"{name}_Foot_{i}_{k}", (x, y, z + .02), r * 2.4, .04, col, segments=8) if foot else None)


def chain(name, a, b, col=IRON, link=.10, r=.012):
    """a hanging chain of real links, thick enough to be seen"""
    L = math.dist(a, b); n = max(1, int(L / (link * .78))); d = [(q - p) / L for p, q in zip(a, b)]
    for i in range(n):
        t = (i + .5) * L / n; c = [p + k * t for p, k in zip(a, d)]; s = link * .30; u = (1, 0, 0) if i % 2 else (0, 1, 0)
        make_tube(f"{name}_Stock_{i}", [tuple(c[j] + u[j] * s * math.sin(q) + d[j] * link * .5 * math.cos(q) for j in range(3)) for q in [math.tau * k / 8 for k in range(9)]], r, col, segments=4)


def checker(name, x0, x1, y0, y1, cell, a, b, z=0.0, t=.004, diag=False):
    """a floor of two colours of tile over a floor already laid"""
    q = Batch(name); nx, ny = int(math.ceil((x1 - x0) / cell)), int(math.ceil((y1 - y0) / cell))
    for i in range(nx):
        for j in range(ny): slab(q, x0 + i * cell + .004, min(x1, x0 + (i + 1) * cell - .004), y0 + j * cell + .004, min(y1, y0 + (j + 1) * cell - .004), z, z + t, a if (i + j) % 2 else b)
    q.done()


def flags(name, x0, x1, y0, y1, cw, cd, col, z=0.0, t=.012, seed=0, gap=.015):
    """stone flags or concrete slabs laid in broken rows"""
    q = Batch(name); rnd = random.Random(seed); y = y0; j = 0
    while y < y1 - .05:
        d = cd * rnd.uniform(.85, 1.15); x = x0 - (cw * .5 if j % 2 else 0)
        while x < x1 - .02:
            w = cw * rnd.uniform(.75, 1.25); a, b = max(x0, x), min(x1, x + w)
            if b - a > .05: slab(q, a + gap / 2, b - gap / 2, y + gap / 2, min(y1, y + d) - gap / 2, z, z + t * rnd.uniform(.6, 1), shade(col, rnd.uniform(.86, 1.12)))
            x += w
        y += d; j += 1
    q.done()


def bricks(name, side, at, u0, u1, z0, z1, col, holes=(), w=.24, h=.085, d=.012, seed=0):
    """courses of brick stood just proud of a wall, cut round holes (along, z0, z1, width)"""
    q = Batch(name); P = _in_wall(side, at); rnd = random.Random(seed); z = z0; j = 0
    while z < z1 - .02:
        u = u0 - (w / 2 if j % 2 else 0); zb = min(z1, z + h - .010)
        while u < u1:
            a, b = max(u0, u), min(u1, u + w - .012)
            if b - a > .03 and not any(c - k / 2 - .01 < b and c + k / 2 + .01 > a and e0 < zb and e1 > z for c, e0, e1, k in holes): p, s = P(a, 0, 0), P(b, d, 0); slab(q, min(p[0], s[0]), max(p[0], s[0]), min(p[1], s[1]), max(p[1], s[1]), z, zb, shade(col, rnd.uniform(.78, 1.18)))
            u += w
        z += h; j += 1
    q.done()


def place_setting(b, x, y, z, yaw, plate_col=WHITE, edge=.03):
    """plate, fork and glass before somebody sitting at (x, y) at the table's edge and looking to local +y; the plate a thumb from the edge"""
    P = turn(x, y, yaw, z); r = .125
    b.cone(*P(0, edge + r, 0), r * .6, .012, plate_col, n=16, r1=r); b.cone(*P(0, edge + r, .012), r, .004, shade(plate_col, .92), n=16, r1=r * .98); b.cone(*P(0, edge + r, .0165), r * .66, .002, shade(plate_col, .86), n=16, r1=r * .64)
    b.box(*P(-.17, edge + .09, .001), .012, .17, .006, CHROME, yaw=yaw); b.box(*P(-.17, edge + .20, .001), .026, .05, .006, CHROME, yaw=yaw); b.cone(*P(.15, edge + .24, .001), .030, .12, (0.74, 0.80, 0.82, 1), n=10, r1=.036)


def clouds(name, x0, x1, y, z0, z1, col, n=8, seed=0):
    rnd = random.Random(seed)
    for i in range(n): ball(f"{name}_{i}", x0 + (x1 - x0) * (i + rnd.random()) / n, y + rnd.uniform(-3, 3), rnd.uniform(z0, z1), rnd.uniform(3, 7), col, squash=.35, noise=.15, seed=seed + i)


# ── more of volume 8: signs in neon, round windows, a telephone ────

NEON = {"O": [[(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)]], "P": [[(0, 0), (0, 1), (1, 1), (1, .5), (0, .5)]], "E": [[(1, 0), (0, 0), (0, 1), (1, 1)], [(0, .5), (.8, .5)]], "N": [[(0, 0), (0, 1), (1, 0), (1, 1)]]}


def neon(name, word, P, w, h, col, r=.011):
    """letters of glass tube; P(u, z) gives the place on the window, u running the way it is read"""
    k = w / len(word)
    for i, ch in enumerate(word):
        for j, st in enumerate(NEON[ch]): make_tube(f"{name}_{i}{ch}{j}", [P(k * i + k * .16 + a * k * .66, b * h) for a, b in st], r, col, segments=6)


def disc_fill(name, side, at, c, z, R, col, t=.2, n=24):
    """closes a square hole of wall() (width and height 2R) round a circle"""
    b = Batch(name); P = _in_wall(side, at)
    for i in range(n):
        a0, a1 = math.tau * i / n, math.tau * (i + 1) / n; p, q = (math.cos(a0) * R, math.sin(a0) * R), (math.cos(a1) * R, math.sin(a1) * R)
        def edge(v): m = max(abs(v[0]), abs(v[1])); return (v[0] / m * R * 1.001, v[1] / m * R * 1.001)
        s, e = edge(p), edge(q); f = lambda d: [P(c + u, d, z + v) for u, v in (p, q, e, s)]
        if max(math.dist(p, s), math.dist(q, e)) > .01:
            if math.dist(p, s) < .004: f = lambda d: [P(c + u, d, z + v) for u, v in (p, q, e)]
            elif math.dist(q, e) < .004: f = lambda d: [P(c + u, d, z + v) for u, v in (p, q, s)]
            hexa(b, f(0), f(-t), col)
    b.done()


def van(name, x, y, z, yaw, col, mark=None):
    """a big American work van, nose to local +y, 5.2 m long, a ladder on its roof"""
    def go():
        prof = [(-2.60, .45), (2.30, .45), (2.62, .60), (2.60, .95), (2.40, 1.18), (1.62, 1.30), (1.02, 1.98), (.70, 2.08), (-2.52, 2.08), (-2.60, 1.95)]
        loft(f"{name}_Body", [[(k * w, yy, zz) for yy, zz in prof] for k, w in ((-1, .98), (1, .98))], col); G = (0.18, 0.22, 0.27, 1); g = shade(col, .7)
        plate(f"{name}_Screen", [(-.82, 1.62, 1.335), (.82, 1.62, 1.335), (.76, 1.06, 1.955), (-.76, 1.06, 1.955)], .03, G)
        for k in (-1, 1):
            plate(f"{name}_DoorGlass_{k:+d}", [(k * .985, .42, 1.34), (k * .985, 1.42, 1.34), (k * .985, .98, 1.88), (k * .985, .42, 1.88)], .03, G); [bx(f"{name}_Seam_{k:+d}{i}", k * .975, k * .99, yy - .008, yy + .008, .55, 2.0, g) for i, yy in enumerate((.32, 1.5, -1.0))]; bx(f"{name}_Handle_{k:+d}", k * .98, k * 1.0, .40, .55, 1.14, 1.18, IRON); bx(f"{name}_Lamp_{k:+d}", k * .60, k * .90, 2.60, 2.635, .70, .90, (0.92, 0.90, 0.80, 1)); bx(f"{name}_Tail_{k:+d}", k * .82, k * .97, -2.63, -2.60, .80, 1.10, (0.62, 0.12, 0.10, 1)); bx(f"{name}_RearGlass_{k:+d}", k * .10, k * .84, -2.62, -2.60, 1.35, 1.85, G); make_tube(f"{name}_Mirror_{k:+d}", [(k * .98, 1.36, 1.32), (k * 1.18, 1.40, 1.36), (k * 1.18, 1.40, 1.60)], .02, IRON); bx(f"{name}_MirrorGlass_{k:+d}", k * 1.10, k * 1.26, 1.36, 1.41, 1.38, 1.62, IRON)
            if mark: bx(f"{name}_Mark_{k:+d}", k * .98, k * .992, -2.2, -.1, 1.36, 1.56, mark); bx(f"{name}_MarkB_{k:+d}", k * .98, k * .992, -1.9, -.4, 1.18, 1.27, mark)
            for yy in (-1.70, 1.62): make_cyl(f"{name}_Tyre_{k:+d}{yy:+.1f}", (k * .86, yy, .36), .36, .22, (0.11, 0.11, 0.11, 1), axis="X", segments=20); make_cyl(f"{name}_Hub_{k:+d}{yy:+.1f}", (k * .975, yy, .36), .20, .02, CHROME, axis="X", segments=14)
            rod(f"{name}_Ladder_{k:+d}", (k * .22 + .3, -2.7, 2.26), (k * .22 + .3, 1.0, 2.26), .025, CHROME)
        [rod(f"{name}_LadderRung_{i}", (.08, -2.5 + .3 * i, 2.26), (.52, -2.5 + .3 * i, 2.26), .014, CHROME) for i in range(12)]; [bx(f"{name}_Rack_{i}", -.9, .9, yy - .03, yy + .03, 2.08, 2.24, IRON) for i, yy in enumerate((-2.1, -.6, .4))]; bx(f"{name}_Grille", -.56, .56, 2.60, 2.63, .68, .92, IRON); bx(f"{name}_BumperF", -.98, .98, 2.60, 2.74, .42, .60, CHROME); bx(f"{name}_BumperR", -.98, .98, -2.76, -2.60, .42, .58, CHROME)
    placed(go, (x, y, z), yaw)
