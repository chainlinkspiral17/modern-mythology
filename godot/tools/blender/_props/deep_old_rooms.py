"""deep_old_rooms.py - ROOMS OF OLD WOODEN HOUSES (Volume 5), draft 1, 2027-01-01.

What the Roberts' house, the Iron Crow, Douglas's room and Joanna's house have in common: walls of boards whose paint has come away, sashes
in real openings, cased doorways, rough beams, panelled doors, and the small things that stand on every surface. All of it goes into a
deep_works Shape. Wall frames are deep_wreck.on_wall's: the room is toward -y, u runs to the right as you face the wall, z is up.
"""
import math, random
from .deep_works import Shape, shade, lerp
from . import deep_wreck as W
from .deep_desert import noise, smooth

BARE, BRASS, IRON, STEEL = (.46, .34, .23, 1), (.70, .54, .26, 1), (.13, .13, .135, 1), (.56, .57, .57, 1)
PAPER, GLASS = (.88, .85, .76, 1), (.80, .85, .84, .12)
CERAMIC = (.86, .83, .75, 1)


def free(a, b, cuts):
    """what is left of a..b outside the cuts [(p, q)]"""
    o, x = [], a
    for p, q in sorted(cuts):
        if p > x: o.append((x, min(p, b)))
        x = max(x, q)
    if x < b: o.append((x, b))
    return [(p, q) for p, q in o if q - p > .012]


def flake(s, u, z, ru, rz, col, y, seed=0, n=9):
    """a patch where the paint is gone: an uneven outline a hair proud of the face at y"""
    g = random.Random(seed); P = [(u + ru * g.uniform(.45, 1.) * math.cos(6.2832 * i / n), y - .0014, z + rz * g.uniform(.45, 1.) * math.sin(6.2832 * i / n)) for i in range(n)]
    s.add(P, [list(range(n))], col, closed=False)


def boards(s, u0, u1, z0, z1, holes=(), col=(.80, .76, .66, 1), h=.15, t=.018, seed=0, upright=False, vary=.05, chips=.5, bare=BARE, butt=2.6, gap=.007, odd=.25):
    """a boarded wall standing t proud of its core: boards of uneven width with a groove between them, butt joints, nail heads left out; paint
    gone in flakes along their edges. holes (u0, u1, z0, z1). upright: the boards stand"""
    g = random.Random(seed); A0, A1, B0, B1 = (z0, z1, u0, u1) if not upright else (u0, u1, z0, z1)        # A across the boards, B along them
    H = [(h_[2], h_[3], h_[0], h_[1]) if not upright else (h_[0], h_[1], h_[2], h_[3]) for h_ in holes]; a = A0
    while a < A1 - .02:
        w = h * g.uniform(1 - odd, 1 + odd); b = a + w
        if b > A1 - .05: b = A1
        E = sorted({a, b} | {e for q in H for e in q[:2] if a + .012 < e < b - .012})
        joints = [B0 + g.uniform(.3, butt)]
        while joints[-1] < B1: joints.append(joints[-1] + g.uniform(.6, 1.2) * butt)
        tone = shade(col, g.uniform(1 - vary, 1 + vary)); lift = g.uniform(0, .003)
        for p, q in zip(E, E[1:]):
            m = (p + q) / 2; runs = free(B0, B1, [x[2:] for x in H if x[0] < m < x[1]]); k0 = gap / 2 if p == a else 0.; k1 = gap / 2 if q == b else 0.
            for c, d in runs:
                J = [c] + [j for j in joints if c + .06 < j < d - .06] + [d]
                for i, (e, f) in enumerate(zip(J, J[1:])):
                    e += .0015 if i else 0; f -= .0015 if i < len(J) - 2 else 0; ce, le = (e + f) / 2, f - e; w_ = q - p - k0 - k1; ca = (p + k0 + q - k1) / 2
                    s.box((ca, -t / 2 - lift / 2, ce) if upright else (ce, -t / 2 - lift / 2, ca), (w_, t + lift, le) if upright else (le, t + lift, w_), tone, ch=.0031)
                    for j in range(int(le * chips * 2.2 + g.random())):
                        r, l = min(.016, w_ * g.uniform(.03, .13)), g.uniform(.010, .075); x = g.uniform(e + min(l, le / 2), f - min(l, le / 2)); y = g.choice((p + k0 + r * .9 + .003, q - k1 - r * .9 - .003, ca)); l = min(l, le / 2)
                        flake(s, *((y, x, r, l) if upright else (x, y, l, r)), shade(bare, g.uniform(.8, 1.2)), -t - lift, seed=g.randrange(1 << 30))
        a = b


def frame(s, u0, u1, z0, z1, y0, y1, b, col, foot=True, ch=.004):
    """what lines an opening, from y0 to y1 through the wall"""
    m, d = (y0 + y1) / 2, y1 - y0
    for u in (u0 + b / 2, u1 - b / 2): s.box((u, m, (z0 + z1) / 2), (b, d, z1 - z0), col, ch=ch)
    for z in ((z0 + b / 2, z1 - b / 2) if foot else (z1 - b / 2,)): s.box(((u0 + u1) / 2, m, z), (u1 - u0 - 2 * b, d, b), col, ch=ch)


def casing(s, u0, u1, z0, z1, col, w=.10, y=0., sill=None, head=.13, chips=3, seed=0):
    """plain old trim on the room's side of an opening (y: the wall's face): two boards, a wider head with a cap; sill: how far a stool stands
    out under a window"""
    g = random.Random(seed); zb = z0 if sill is None else z0 + .0
    for u in (u0 + .002, u1 - .002) if y < 0 else (): s.box((u, y / 2 - .004, (zb + z1) / 2), (.014, -y + .012, z1 - zb), col, ch=0)      # the return between the trim and the jamb
    if y < 0: s.box(((u0 + u1) / 2, y / 2 - .004, z1 - .002), (u1 - u0, -y + .012, .014), col, ch=0)
    for u in (u0 - w / 2 + .008, u1 + w / 2 - .008):
        s.box((u, y - .013, (zb + z1) / 2), (w, .026, z1 - zb), col, ch=.005)
        for _ in range(chips): zz = g.uniform(zb + .12, z1 - .12); flake(s, u + g.choice((-1, 1)) * w * .30, zz, w * .07, g.uniform(.01, .05), BARE, y - .026, g.randrange(1 << 30))
    s.box(((u0 + u1) / 2, y - .016, z1 + head / 2 - .006), (u1 - u0 + 2 * w + .03, .032, head), col, ch=.006); s.box(((u0 + u1) / 2, y - .027, z1 + head + .006), (u1 - u0 + 2 * w + .08, .058, .026), shade(col, 1.06), ch=.008)
    if sill is not None: s.box(((u0 + u1) / 2, y - sill / 2 + .05, z0 - .004), (u1 - u0 + 2 * w + .06, sill + .10, .036), shade(col, 1.04), ch=.009); s.box(((u0 + u1) / 2, y - .011, z0 - .072), (u1 - u0 + 2 * w - .03, .024, .10), col, ch=.005)


def sash(s, g, u0, u1, z0, z1, y0, y1, col, lights=(2, 2), lower=(1, 1), raised=0., b=.03, st=.046, glass=GLASS, lock=True):
    """a double-hung window in the opening u0..u1, z0..z1 of a wall that runs from y0 (room face) to y1: its box, the lower sash in front, the
    upper one behind it. s: wood, g: panes. lights / lower: panes across and up"""
    frame(s, u0, u1, z0, z1, y0 + .002, y1, b, col); a, c = u0 + b, u1 - b; zm = (z0 + z1) / 2; y = y0 + .045; B = shade(col, 1.06)
    for lo, hi, yy, (nx, nz) in ((z0 + b + raised, zm + .022 + raised, y, lower), (zm - .022, z1 - b, y + .042, lights)):
        frame(s, a, c, lo, hi, yy, yy + .034, st, B, ch=.005); ia, ic, jl, jh = a + st, c - st, lo + st, hi - st; g.box(((a + c) / 2, yy + .018, (lo + hi) / 2), (ic - ia + .008, .005, jh - jl + .008), glass, ch=0)
        for i in range(1, nx): s.box((lerp(ia, ic, i / nx), yy + .017, (jl + jh) / 2), (.020, .028, jh - jl), B, ch=.003)
        for j in range(1, nz): s.box(((ia + ic) / 2, yy + .017, lerp(jl, jh, j / nz)), (ic - ia, .028, .020), B, ch=.003)
    if lock: s.box(((a + c) / 2, y + .004, zm + raised + .030), (.05, .026, .016), BRASS, ch=.003); [s.box((lerp(a, c, k), y - .008, z0 + b + raised + .022), (.06, .016, .012), BRASS, ch=.003) for k in (.25, .75)]


def panel_door(s, w, h, col, t=.042, g=None, glazed=None, rows=((.10, .40), (.47, .93)), cols=2, knob=1, metal=BRASS, seed=0, chips=10, lock=True):
    """a stile-and-rail door standing on z 0, its hinge edge at u 0, running to +u, thickness about y 0. glazed = (from, to) share of its height
    with glass (panes into g). knob: the end it is on (1 far from the hinges)"""
    st = .105; G = random.Random(seed); c2 = shade(col, .92); R = sorted(list(rows) + ([glazed] if glazed else [])); zs = [0.] + [v * h for r in R for v in r] + [h]
    for u in (st / 2, w - st / 2): s.box((u, 0, h / 2), (st, t, h), col, ch=.004)
    for i in range(0, len(zs), 2): s.box((w / 2, 0, (zs[i] + zs[i + 1]) / 2), (w - 2 * st, t, zs[i + 1] - zs[i]), col, ch=.004)
    for r in R:
        a, b = r[0] * h, r[1] * h
        if r == glazed:
            g.box((w / 2, 0, (a + b) / 2), (w - 2 * st + .01, .005, b - a + .01), GLASS, ch=0); [frame(s, st, w - st, a, b, y - .006, y + .006, .016, shade(col, 1.06), ch=.003) for y in (-.014, .014)]; continue
        m = .09 if cols == 2 else 0.
        if cols == 2: s.box((w / 2, 0, (a + b) / 2), (m, t, b - a), col, ch=.004)
        for k in ((-1, 1) if cols == 2 else (0,)):
            pw = (w - 2 * st - m) / (2 if cols == 2 else 1); u = w / 2 + k * (pw + m) / 2; s.box((u, 0, (a + b) / 2), (pw + .006, .014, b - a + .006), c2, ch=0); [s.box((u, q * .010, (a + b) / 2), (pw - .07, .012, b - a - .07), shade(col, 1.03), ch=.005) for q in (-1, 1)]
    for _ in range(chips): q = G.choice((-1, 1)); u = G.choice((st * .4, w - st * .45)); P = (u, G.uniform(.08, h - .1), .009, G.uniform(.01, .05)); (flake(s, *P, BARE, -t / 2, G.randrange(1 << 30)) if q < 0 else None)
    u = w - .055 if knob > 0 else .055
    for q in (-1, 1):
        s.box((u, q * (t / 2 + .003), .98), (.048, .007, .17), metal, ch=.002); P = [(.011, 0), (.011, .020), (.026, .028), (.029, .043), (.022, .055), (0, .058)]; s.lathe(P if q > 0 else [(r, -v) for r, v in P][::-1], metal, 16, 'y', (u, q * (t / 2 + .004), 1.0))
    if lock: s.lathe([(0, -.024), (.018, -.022), (.022, 0), (0, 0)], metal, 14, 'y', (u, -t / 2, 1.20))
    for z in (.22, h / 2, h - .22): s.lathe([(.008, -.05), (.008, .05)], IRON, 8, 'z', (-.004, -t / 2 - .004, z))


def beam(s, a, b, w, h, col, seed=0, knots=5):
    """a reclaimed beam from a to b (its middle line): hewn, never quite straight, checks along it, old bolt holes"""
    from mathutils import Vector
    A, B = Vector(a), Vector(b); L = (B - A).length; d = (B - A) / L; yaw = math.degrees(math.atan2(d.y, d.x)); pitch = -math.degrees(math.asin(max(-1, min(1, d.z)))); g = random.Random(seed); n = max(4, int(L / .30)); q = .018
    with s.at(tuple((A + B) / 2), yaw, pitch):
        R = []
        for i in range(n + 1):
            x = -L / 2 + L * i / n; e = [(.006 * (noise(i * .9, k * 2.3, seed) - .5), .006 * (noise(i * .8, k * 3.1, seed + 5) - .5)) for k in range(8)]; hw, hh = w / 2, h / 2
            R.append([(x, u + e[k][0], v + e[k][1]) for k, (u, v) in enumerate(((-hw, -hh + q), (-hw + q, -hh), (hw - q, -hh), (hw, -hh + q), (hw, hh - q), (hw - q, hh), (-hw + q, hh), (-hw, hh - q)))])
        s.loft(R, col)
        for _ in range(int(L * knots)):
            k = g.choice((-1, 1, 0)); x, l = g.uniform(-L / 2 + .2, L / 2 - .2), g.uniform(.08, .42)
            if k: s.box((x, k * (w / 2 - .001), g.uniform(-h * .3, h * .3)), (l, .010, .006), shade(col, .6), pitch=g.uniform(-4, 4), ch=0)
            else: s.box((x, g.uniform(-w * .3, w * .3), -h / 2 + .001), (l, .006, .010), shade(col, .6), yaw=g.uniform(-4, 4), ch=0)


def jar(s, x, y, z, r=.045, h=.14, fill=None, lid=(.62, .58, .48, 1), full=.8, seed=0, glass=(.78, .83, .80, 1)):
    """a mason jar: what is in it shows as its own band; a screw lid with its ring"""
    f = fill or (.70, .62, .44, 1); t = .012 + (h * .76 - .012) * full
    s.lathe([(0, 0), (r * .86, 0), (r, .010), (r, t), (r, h * .76), (r * .74, h * .88), (r * .74, h * .90)], [glass, f, f, glass, glass, glass, glass], 16, 'z', (x, y, z)); s.lathe([(r * .80, 0), (r * .82, .002), (r * .82, h * .11), (r * .78, h * .125), (0, h * .125)], lid, 16, 'z', (x, y, z + h * .875))


def crock(s, x, y, z, r=.085, h=.19, col=(.70, .62, .48, 1), band=(.30, .36, .50, 1), lid=False):
    s.lathe([(0, 0), (r * .90, 0), (r * .97, .012), (r, h * .5), (r, h * .56), (r, h * .62), (r * .98, h * .9), (r * 1.06, h * .93), (r * 1.06, h), (r * .90, h), (r * .88, h * .2), (0, h * .18)], [col, col, col, band, band, col, col, col, col, shade(col, .7), shade(col, .6), shade(col, .6)], 22, 'z', (x, y, z))
    if lid: s.lathe([(r * .98, 0), (r * .98, .014), (r * .3, .030), (.018, .032), (.024, .05), (0, .058)], col, 20, 'z', (x, y, z + h))


def mug(s, x, y, z, col=CERAMIC, r=.043, h=.100, yaw=0., drink=(.20, .12, .07, 1), chip=False, full=.86):
    """a thick mug, hollow, with its handle; chip: a bite out of the lip"""
    n = 24; R = lambda rr, zz, c=0.: [(x + rr * math.cos(6.2832 * i / n), y + rr * math.sin(6.2832 * i / n), z + zz - (c * max(0., 1 - abs(i - 20) / 1.5))) for i in range(n)]; c = .013 if chip else 0.
    s.loft([R(r * .84, 0), R(r * .96, .006), R(r, .02), R(r, h * .96), R(r * .985, h, c), R(r * .90, h, c), R(r * .88, h * .9), R(r * .86, .012), R(r * .05, .010)], col); s.lathe([(0, h * full - .004), (r * .875, h * full - .004), (r * .875, h * full), (0, h * full)], drink, 20, 'z', (x, y, z))
    a = math.radians(yaw); s.tube([(x + (r * .96 + .030 * math.sin(t)) * math.cos(a), y + (r * .96 + .030 * math.sin(t)) * math.sin(a), z + h * .5 - .031 * math.cos(t)) for t in [.05 + 3.04 * i / 10 for i in range(11)]], .0062, col, 8)


def plate(s, x, y, z, r=.13, col=CERAMIC, tilt=None):
    """lying, or standing on its rim: tilt = (yaw, lean in degrees)"""
    P = [(0, 0), (r * .55, 0), (r * .60, .004), (r * .96, .018), (r, .021), (r * .98, .024), (r * .60, .010), (0, .006)]
    if tilt is None: s.lathe(P, col, 26, 'z', (x, y, z)); return
    with s.at((x, y, z + r), tilt[0]):
        with s.at((0, 0, 0), 0, roll=90 - tilt[1]): s.lathe(P, col, 26, 'z')


def candle(s, x, y, z, r=.026, h=.09, lit=True, col=(.86, .80, .66, 1), seed=0, drips=6):
    g = random.Random(seed); s.lathe([(0, 0), (r * 1.25, 0), (r * 1.1, .008), (r, .02), (r, h - .008), (r * .9, h), (r * .5, h - .005), (0, h - .006)], col, 14, 'z', (x, y, z))
    for i in range(drips): a = 6.283 * i / drips + g.random(); s.tube([(x + r * math.cos(a), y + r * math.sin(a), z + h - .006), (x + r * 1.04 * math.cos(a), y + r * 1.04 * math.sin(a), z + h * g.uniform(.25, .7))], [.005, .0075], col, 6)
    s.tube([(x, y, z + h - .008), (x + .001, y, z + h + .010)], .0016, (.12, .10, .09, 1), 5)
    if lit: s.lathe([(0, 0), (.0055, .005), (.0065, .012), (.003, .026), (0, .036)], (.98, .82, .42, 1), 10, 'z', (x, y, z + h + .004))


def drawers(s, u0, u1, z0, z1, y, col, n=1, metal=IRON, out=()):
    """n drawer fronts one over the other on a face that looks to -y; out: how far each stands open"""
    for i in range(n):
        a, b = lerp(z0, z1, i / n) + .006, lerp(z0, z1, (i + 1) / n) - .006; o = out[i] if i < len(out) else 0.; m = (u0 + u1) / 2
        s.box((m, y - .010 - o, (a + b) / 2), (u1 - u0 - .012, .022, b - a), col, ch=.005); s.box((m, y - .024 - o, (a + b) / 2), (u1 - u0 - .07, .008, b - a - .05), shade(col, 1.05), ch=.003)
        if o: [s.box((u, y - o / 2, (a + b) / 2), (.014, o, b - a - .03), BARE, ch=0) for u in (u0 + .02, u1 - .02)]; s.box((m, y - o / 2, a + .02), (u1 - u0 - .05, o, .010), BARE, ch=0)
        s.tube([(m - .045, y - .026 - o, (a + b) / 2 + .006), (m - .045, y - .046 - o, (a + b) / 2), (m + .045, y - .046 - o, (a + b) / 2), (m + .045, y - .026 - o, (a + b) / 2 + .006)], .0055, metal, 7)


def cupboard_door(s, u0, u1, z0, z1, col, y=0., knob=1, metal=IRON, seed=0, chips=4, pane=None):
    """a framed cupboard door lying on a face that looks to -y (y: that face). knob 1 right, -1 left"""
    g = random.Random(seed); m, c, w, h, b = (u0 + u1) / 2, (z0 + z1) / 2, u1 - u0 - .008, z1 - z0 - .008, .062
    for k in (-1, 1): s.box((m + k * (w / 2 - b / 2), y - .011, c), (b, .022, h), col, ch=.004); s.box((m, y - .011, c + k * (h / 2 - b / 2)), (w - 2 * b, .022, b), col, ch=.004)
    if pane is None: s.box((m, y - .005, c), (w - 2 * b + .004, .010, h - 2 * b + .004), shade(col, .93), ch=0); s.box((m, y - .012, c), (w - 2 * b - .05, .008, h - 2 * b - .05), shade(col, 1.02), ch=.003)
    else: pane.box((m, y - .010, c), (w - 2 * b + .01, .004, h - 2 * b + .01), GLASS, ch=0)
    for _ in range(chips): k = g.choice((-1, 1)); (flake(s, m + k * (w / 2 - b * .35), g.uniform(z0 + .06, z1 - .06), b * .28, g.uniform(.02, .08), BARE, y - .022, g.randrange(1 << 30)))
    s.lathe([(0, -.030), (.012, -.028), (.016, -.020), (.007, -.008), (.009, 0)], metal, 12, 'y', (m + knob * (w / 2 - b / 2), y - .022, c + (.18 * h if z0 < 1. else -.3 * h)))
    for z in (z0 + .09, z1 - .09): s.box((m - knob * (w / 2 - .002), y - .018, z), (.012, .016, .06), metal, ch=.002)


def hangwood(s, x, y, z, seed=0, k=1., col=(.60, .54, .46, 1)):
    """a sculpture of driftwood: silvered limbs pinned together so that they turn into something with a back and a neck"""
    from .deep_desert import root
    g = random.Random(seed); s.lathe([(0, 0), (.17 * k, 0), (.18 * k, .02), (.165 * k, .05), (0, .055)], (.34, .25, .17, 1), 18, 'z', (x, y, z))
    P = lambda L: [(x + a * k, y + b * k, z + c * k) for a, b, c in L]
    root(s, P([(.02, 0, .04), (.06, .02, .35), (-.03, .03, .68), (.05, 0, .95), (.20, -.02, 1.12), (.30, -.03, 1.06)]), .050 * k, .014 * k, col, seed)
    root(s, P([(-.05, .03, .04), (-.12, 0, .30), (-.02, -.04, .55), (-.20, 0, .80), (-.42, .03, .92)]), .040 * k, .010 * k, shade(col, .9), seed + 1)
    root(s, P([(.07, -.04, .04), (.15, -.06, .28), (.03, 0, .52), (.17, .06, .74)]), .034 * k, .010 * k, shade(col, 1.1), seed + 2)
    for i in range(5): a = g.uniform(0, 6.28); root(s, P([(0, 0, .5 + .08 * i), (.14 * math.cos(a), .14 * math.sin(a), .60 + .09 * i), (.30 * math.cos(a + .3), .30 * math.sin(a + .3), .58 + .12 * i)]), .018 * k, .006 * k, shade(col, g.uniform(.85, 1.15)), seed + 3 + i, n=6, fine=3)


def words(s, text, F, u, v, h, col=IRON, gap=.16, t=.0012, lift=.0008, out=None):
    """small hand-lettered words on a surface F(u, v), centred on u, feet at v: deep_gallatin's block letters and the ones it lacks. For mugs,
    jars and labels; only words the story gives"""
    from _props.deep_gallatin import _letter
    w, q = .70, .2; X = {'W': ([(0, 1), (.10, 0), (.30, 0), (.45, .50), (.60, 0), (.80, 0), (.90, 1), (.71, 1), (.67, .38), (.54, .78), (.36, .78), (.23, .38), (.19, 1)], []), 'L': ([(0, 0), (w, 0), (w, .19), (q, .19), (q, 1), (0, 1)], []), 'D': ([(0, 0), (.50, 0), (w, .2), (w, .8), (.50, 1), (0, 1)], [[(q, .19), (.42, .19), (.50, .28), (.50, .72), (.42, .81), (q, .81)]]), 'T': ([(.25, 0), (.45, 0), (.45, .81), (w, .81), (w, 1), (0, 1), (0, .81), (.25, .81)], []), 'V': ([(.25, 0), (.45, 0), (w, 1), (.49, 1), (.35, .36), (.21, 1), (0, 1)], []),
        'S': ([(0, .14), (.14, 0), (.56, 0), (w, .14), (w, .46), (.56, .595), (q, .595), (q, .81), (.50, .81), (.50, .70), (w, .70), (w, .86), (.56, 1), (.14, 1), (0, .86), (0, .54), (.14, .405), (.50, .405), (.50, .19), (q, .19), (q, .30), (0, .30)], []), "'": ([(0, .70), (.16, .70), (.20, 1), (0, 1)], [])}
    W = [{'W': .9, 'M': .88, ' ': .34, "'": .2}.get(c, w) for c in text]; x = u - h * (sum(W) + gap * (len(text) - 1)) / 2
    for c, k in zip(text, W):
        g = X.get(c) or _letter(c)
        if g: s.panel([(x + a * h, v + b * h) for a, b in g[0]], F, t, col, holes=[[(x + a * h, v + b * h) for a, b in r] for r in g[1]], lift=lift, out=out, step=h * .22)
        x += h * (k + gap)
