"""The Pit Stop's back office, fitted to its first painting (angle 1 of plans/v6_pit_stop_office.json, 2026-12-25).

The painting came first; this file measures it. `ray`/`on` say where in the room a pixel of the 2048 x 1152 painting lies on a
given plane, seen from the camera it was painted from, so a thing is placed by the pixels it has in the picture and lands under
its own paint. The painter drew every upright upright, though that camera looks down a little: so the walls and the tall things
lean by a degree or three (`lean`), and with that the room is square again. Blender Z-up, metres.
Props the painting shows and `deep_backrooms.py` lacks: the plank desk with one pedestal, the green swivel chair on chrome, the
tall three-drawer cabinet, the strong box, the steel table with its towel, the slotted steel shelving, radio, cartons, blind."""
import math
from contextlib import contextmanager
from _props import deep_backrooms as D
from _props.deep_backrooms import Mass, PI, shade

W, H = 2048, 1152
AT = (.9, 1.58, -.45, -.173, .254, 64)                                            # the plan's angle 1; never moves
EYE = (AT[0], -AT[2], AT[1])
CHROME = (.62, .64, .66, 1); IRON = (.30, .34, .32, 1); GREEN = (.24, .33, .26, 1); GREEN_L = (.17, .28, .21, 1); RED = (.36, .17, .11, 1); GALV = (.53, .55, .57, 1); INK = (.10, .10, .11, 1); PAPER = (.80, .78, .70, 1); KRAFT = (.68, .53, .35, 1); FOAM = (.86, .87, .86, 1)


def ray(px, py):
    """the way a pixel looks, in the builder's axes"""
    ty = math.tan(math.radians(AT[5]) / 2); a, b = ((px + .5) / W * 2 - 1) * ty * W / H, (1 - (py + .5) / H * 2) * ty
    c, n, cp, sp = math.cos(AT[4]), math.sin(AT[4]), math.cos(AT[3]), math.sin(AT[3])
    y, z = b * cp + sp, b * sp - cp                                                # about X, then about Y; (a, b, -1) before
    gx, gz = a * c + z * n, -a * n + z * c
    return (gx, -gz, y)


def on(p, n, d):
    """where the pixel p meets the plane n . X = d"""
    r = ray(*p); k = (d - sum(a * b for a, b in zip(n, EYE))) / sum(a * b for a, b in zip(n, r)); return tuple(e + k * q for e, q in zip(EYE, r))


def level(p, z=0.0): return on(p, (0, 0, 1), z)
def north(p, y): return on(p, (0, 1, 0), y)
def side(p, x, lean=0.0): return on(p, (1, 0, -lean), x)                           # the plane x = x + lean * z


@contextmanager
def skew(m, o, ex, ey, ez):
    """a local frame whose axes need not be square"""
    was = m.R, m.t; m.R, m.t = tuple((ex[i], ey[i], ez[i]) for i in range(3)), tuple(o)
    try: yield m
    finally: m.R, m.t = was


def hexa(m, low, top, col):
    """a solid between two four-cornered rings"""
    m.loft([list(low), list(top)], col)


def slab(m, quad, z0, z1, col):
    """a flat four-cornered board; quad = (x, y) corners in turn"""
    hexa(m, [(x, y, z0) for x, y in quad], [(x, y, z1) for x, y in quad], col)


# ════════════════════════════════════════════════════════════════ the desk, the chair and what is on the desk
TOP = .925


def desk(yn):
    """one long top on a side panel and a three-drawer pedestal, the kneehole open to the wall behind"""
    b = yn - .02; m = Mass("Desk_Top"); fl, fr = (-.907, 3.942), (1.091, 4.106)
    m.loft([[(fl[0] + k, fl[1] + k, z), (fr[0] - k, fr[1] + k, z), (fr[0] + .01 - k, b - k, z), (fl[0] + k, b - k, z)] for z, k in ((TOP - .044, .004), (TOP - .038, 0), (TOP - .006, 0), (TOP, .005))], RED); m.done()
    u = TOP - .043; m = Mass("Desk_Body"); dk = shade(RED, .82)
    hexa(m, [(-.883, 3.990, 0), (-.838, 3.990, 0), (-.838, b - .02, 0), (-.883, b - .02, 0)], [(-.858, 3.990, u), (-.806, 3.990, u), (-.806, b - .02, u), (-.858, b - .02, u)], RED)      # the left side
    q = lambda x: 4.045 + (x + .81) * .085                                          # the apron under the top, a flat drawer either side of the knees
    hexa(m, [(-.806, q(-.806) + .012, u - .085), (.458, q(.458) + .012, u - .085), (.458, b - .06, u - .085), (-.806, b - .06, u - .085)], [(-.806, q(-.806) + .012, u), (.458, q(.458) + .012, u), (.458, b - .06, u), (-.806, b - .06, u)], dk)
    for x0, x1 in ((-.785, -.215), (-.195, .440)):
        hexa(m, [(x0, q(x0), u - .078), (x1, q(x1), u - .078), (x1, q(x1) + .02, u - .078), (x0, q(x0) + .02, u - .078)], [(x0, q(x0), u - .008), (x1, q(x1), u - .008), (x1, q(x1) + .02, u - .008), (x0, q(x0) + .02, u - .008)], RED)
        x = (x0 + x1) / 2; m.bx(x - .05, x + .05, q(x) - .012, q(x) + .004, u - .050, u - .038, CHROME, .003)
    y0, y1 = 4.196, 4.150; L, R0, R1 = .459, 1.113, 1.083; P = lambda x, z: (x - (R0 - R1) * z / .885 * (x - L) / (R0 - L), y0 + (y1 - y0) * (x - L) / (R0 - L))
    def ped(x0, x1, z0, z1, d0, d1, c): hexa(m, [(*P(x0, z0)[:1], P(x0, z0)[1] + d0, z0), (*P(x1, z0)[:1], P(x1, z0)[1] + d0, z0), (*P(x1, z0)[:1], d1, z0), (*P(x0, z0)[:1], d1, z0)], [(*P(x0, z1)[:1], P(x0, z1)[1] + d0, z1), (*P(x1, z1)[:1], P(x1, z1)[1] + d0, z1), (*P(x1, z1)[:1], d1, z1), (*P(x0, z1)[:1], d1, z1)], c)
    ped(L + .012, 1.000, .070, u, .012, b - .03, dk); ped(L, L + .045, 0, u, 0, b - .02, RED); ped(1.004, R0, 0, u, 0, b - .02, RED); ped(L + .045, 1.004, .028, .090, .006, b - .03, RED)
    for z0, z1, zp in ((.655, .822, .738), (.424, .602, .503), (.105, .364, .246)):
        ped(.512, .996, z0, z1, -.010, 4.23, shade(RED, 1.12)); x, y = P(.752, zp); y -= .010
        m.bx(x - .078, x + .078, y - .006, y + .002, zp - .026, zp + .026, CHROME, .004); m.bx(x - .066, x + .066, y - .0072, y - .004, zp - .012, zp + .017, (.62, .60, .52, 1), 0); m.bx(x - .070, x + .070, y - .016, y - .004, zp - .024, zp - .011, shade(CHROME, .8), .004)
    m.done()


def desk_things(yn):
    z = TOP; m = Mass("Lamp"); y = 4.50; p = lambda u, v: north((u, v), y)         # a jointed lamp, its base by the wall, its shade over the desk
    x = p(903, 550)[0]; m.lathe((x, y, z), [(.088, 0), (.090, .008), (.082, .020), (.040, .032), (.020, .040)], CHROME, 24)
    e = p(899, 458); m.cyl((x - .012, y, z + .03), (e[0], y, e[2]), .016, CHROME, 10); m.cyl((x - .030, y + .004, z + .06), (e[0] - .016, y + .004, e[2] - .05), .008, shade(CHROME, .8), 8); m.lathe((e[0], y - .022, e[2]), [(.020, 0), (.024, .006), (.024, .038), (.020, .044)], shade(CHROME, .7), 12, axis='Y')
    t = p(930, 446); c = p(935, 478); m.tube([(e[0], y, e[2]), (e[0] + .06, y, e[2] + .035), (t[0], y, t[2])], .012, CHROME, 8)
    with m.at(c[0], y, c[2], pitch=.10): m.lathe((0, 0, 0), [(.122, 0), (.126, .004), (.118, .030), (.092, .072), (.056, .100), (.034, .108), (.034, .172), (.026, .182), (0, .184)], CHROME, 26); m.lathe((0, 0, -.014), [(.008, 0), (.030, .010), (.036, .032), (.024, .050), (0, .052)], (1.0, .90, .66, 1), 14)
    m.done()
    m = Mass("Monitor"); y = 4.42; a, b = north((1013, 439), y), north((1154, 535), y); yb = 4.46    # a flat screen on its foot
    m.rbox(((a[0] + b[0]) / 2, y + .020, (a[2] + b[2]) / 2), (b[0] - a[0], .040, a[2] - b[2]), .008, INK, axis='Y', ch=.004); m.bx(a[0] + .022, b[0] - .022, y - .003, y + .001, b[2] + .034, a[2] - .022, (.10, .16, .36, 1), 0)
    x = (a[0] + b[0]) / 2 + .02; m.rbox((x - .02, y + .055, (a[2] + b[2]) / 2), (.34, .05, .24), .02, INK, axis='Y', ch=.015); m.bx(x - .045, x + .045, y + .012, y + .040, z + .02, b[2] + .06, INK, .004); m.rbox((x, y + .010, z + .010), (.27, .19, .018), .05, INK, ch=.006); m.done()
    m = Mass("Keyboard")
    with m.at(-.005, 4.255, z, yaw=.06):
        m.bx(-.225, .225, -.075, .075, 0, .018, INK, .005)
        for r in range(5): [m.bx(-.212 + k * .0285, -.212 + k * .0285 + .0245, -.066 + r * .027, -.066 + r * .027 + .023, .016, .026, (.17, .17, .18, 1), .003) for k in range(15)]
    m.done()
    m = Mass("Desk_Things")
    x, y = level((955, 545), z)[0] + .06, 4.52; x = north((955, 520), y)[0]; m.lathe((x, y, z), [(.048, 0), (.050, .004), (.050, .118), (.053, .120), (.053, .126), (.046, .126), (.045, .03), (0, .028)], (.24, .20, .18, 1), 18)
    for i, (ax, ay, L) in enumerate(((-.030, .004, .180), (-.012, -.012, .195), (.008, .010, .185), (.022, -.004, .200), (.034, .008, .180))): m.cyl((x + ax * .5, y + ay, z + .02), (x + ax * 1.25, y + ay * 1.4, z + L), .0062, ((.62, .50, .16, 1), INK, (.40, .14, .10, 1), INK, (.16, .18, .30, 1))[i], 8, ch=.001)
    a, b = north((975, 530), 4.55), north((1003, 542), 4.55)
    for k in range(5): m.bx(a[0] - .004 * (k % 2), b[0] + .004 * (k % 3), 4.47, 4.57, z + .013 * k, z + .013 * k + .011, shade(PAPER, .90 + .08 * (k % 2)), .002)
    a, b = north((1155, 531), 4.545), north((1177, 548), 4.545)
    for k in range(5): m.bx(a[0] + .004 * (k % 2), b[0] - .004 * (k % 3), 4.540, 4.630, z + .012 * k, z + .012 * k + .010, shade((.72, .66, .44, 1), .92 + .08 * (k % 2)), .002)
    a, b = north((1230, 543), 4.46), 0; m.rbox((a[0], 4.46, z + .035), (.052, .062, .070), .012, INK, axis='Y', ch=.004); m.lathe((a[0], 4.425, z + .044), [(.018, 0), (.020, .004), (.020, .030)], CHROME, 12, axis='Y')
    for px, py, w, d, yw in ((1195, 572, .085, .030, .4), (1172, 573, .060, .014, -.3)): q = level((px, py), z); _bar(m, q[0], q[1], z, w, d, yw)
    m.done()
    m = Mass("Walkie_Talkie"); y = 4.50; a, b = north((1195, 523), y), north((1215, 560), y); x = (a[0] + b[0]) / 2
    m.rbox((x, y, (z + a[2]) / 2), (b[0] - a[0], .045, a[2] - z), .010, INK, axis='Y', ch=.005); m.cyl((x - .024, y, a[2] - .005), (x - .026, y, north((1200, 491), y)[2]), .0085, INK, 8); m.lathe((x + .018, y, a[2] - .002), [(.012, 0), (.012, .018)], INK, 10); [m.bx(x - .024, x + .024, y - .0255, y - .021, z + .030 + k * .014, z + .036 + k * .014, (.24, .24, .25, 1), 0) for k in range(4)]; m.done()
    m = Mass("Tape_Dispenser"); y = 4.47; a, b = north((1241, 535), y), north((1308, 562), y); x0, x1 = a[0], b[0]
    m.prism([(x0, z), (x1, z), (x1, z + .105), (x1 - .05, z + .130), (x0 + .16, z + .100), (x0 + .05, z + .062), (x0, z + .050)], y - .055, y + .055, INK, 'Y'); c = north((1280, 536), y); m.lathe((c[0], y - .026, c[2]), [(.030, 0), (.066, .002), (.066, .050), (.030, .052)], (.66, .62, .50, 1), 22, axis='Y'); m.done()


def _bar(m, x, y, z, w, d, yaw):
    with m.at(x, y, z, yaw=yaw): m.bx(-w / 2, w / 2, -d / 2, d / 2, 0, .012, (.20, .19, .18, 1), .003)


def chair():
    """green hide, chrome: a back on two flat straps, a round-cornered seat in its rim, a post, five feet on castors"""
    m = Mass("Chair"); y = 3.56; X = lambda u, v: north((u, v), y)
    a, b, c, d = X(934, 548), X(1087, 546), X(1090, 668), X(937, 668); n = 7; F = []
    def rim(k, dy):                                                                # the back's outline: rounded corners, a crown in the top edge
        x0, x1, z0, z1 = a[0] + k, b[0] - k, c[2] + k, a[2] - k; r = .055; P = []
        for cx, cz, w0 in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, PI / 2), (x0 + r, z0 + r, PI), (x1 - r, z0 + r, 1.5 * PI)):
            for i in range(5): w = w0 + PI / 2 * i / 4; P.append((cx + r * math.cos(w), cz + r * math.sin(w)))
        return [(x + .006 * (z - z0), y + dy + .16 * ((x - (x0 + x1) / 2) ** 2) * -1 + .02 * (z1 - z), z + .018 * max(0, 1 - ((x - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2) * (z > z0 + .2)) for x, z in P]
    m.loft([rim(.020, -.030), rim(.004, -.022), rim(0, -.008), rim(0, .034), rim(.006, .050), rim(.024, .060)], GREEN)
    m.loft([rim(.030, -.0335), rim(.012, -.0300), rim(.020, -.0290), rim(.040, -.0325)], shade(GREEN, 1.25), close=True)                                              # the welt
    for u0, v0, u1, v1, s in ((945, 603, 946, 697, -1), (1072, 608, 1074, 704, 1)):
        p, q = X(u0, v0), X(u1, v1); x = p[0]; w = .024
        m.loft([[(x - w, yy, zz), (x + w, yy, zz), (x + w, yy + t, zz + tz), (x - w, yy + t, zz + tz)] for yy, zz, t, tz in ((y - .062, p[2], .016, 0), (y - .064, .640, .016, 0), (y - .060, .560, .016, .004), (y - .030, .512, .010, .014), (y + .060, .494, 0, .016), (y + .260, .490, 0, .016))], CHROME)
        for zz in (p[2] - .045, .700): m.lathe((x, y - .064, zz), [(.013, 0), (.013, -.006), (.008, -.009)][::-1], shade(CHROME, .7), 10, axis='Y')
    sx, sy = .020, 3.845; w, dd = .655, .520                                       # the seat
    m.loft([[(sx + u, sy + v, z) for u, v in D.rring(w - 2 * k, dd - 2 * k, .11, 5)] for z, k in ((.492, .012), (.496, .004), (.520, .004), (.524, .008))], CHROME)
    m.loft([[(sx + u, sy + v, z + .012 * (v > .1)) for u, v in D.rring(w - 2 * k, dd - 2 * k, .12, 5)] for z, k in ((.520, .010), (.530, .002), (.560, .000), (.580, .012), (.592, .045), (.596, .110))], GREEN)
    m.bx(-.13, .13, sy - .11, sy + .11, .455, .494, INK, .010); m.tube([(.10, sy - .05, .462), (.24, sy - .10, .462), (.330, sy - .13, .446)], .010, CHROME, 8); m.blob((.335, sy - .132, .445), .020, INK, 0, 0, 5, 8)
    hx, hy = .0, 3.831; m.cyl((hx, hy, .28), (hx, hy, .460), .024, CHROME, 14); m.cyl((hx, hy, .11), (hx, hy, .315), .036, shade(CHROME, .8), 16, ch=.005); m.lathe((hx, hy, .070), [(.040, 0), (.056, .010), (.056, .055), (.038, .066)], CHROME, 18)
    for q in ((930, 812), (963, 843), (1090, 838), (1086, 799), (972, 792)):
        x, yy, _ = level(q); L = math.hypot(x - hx, yy - hy); u, v = (x - hx) / L, (yy - hy) / L; s = .024
        m.loft([[(hx + u * r - v * s * k, hy + v * r + u * s * k, zz - th) for k, th in ((-1, .022), (1, .022), (1, .004), (.6, 0), (-.6, 0), (-1, .004))] for r, zz in ((.030, .134), (L * .5, .122), (L + .01, .100))], CHROME)
        m.cyl((x, yy, .098), (x, yy, .066), .011, shade(CHROME, .7), 8)
        for k in (-1, 1): cx, cy = x + u * .012 - v * .017 * k, yy + v * .012 + u * .017 * k; m.cyl((cx - v * .011, cy + u * .011, .037), (cx + v * .011, cy - u * .011, .037), .037, INK, 16, ch=.005)
        m.bx(x - .022, x + .022, yy - .022, yy + .022, .052, .080, INK, .006)
    m.done()
    m = Mass("Chair_Mat"); q = [level(p)[:2] for p in ((776, 838), (1188, 869), (1216, 795), (843, 770))]; slab(m, q, -.002, .010, (.22, .23, .21, 1)); m.done()


def basket():
    m = Mass("Wastebasket"); x, y = -1.058, 4.105; n = 30; R = []
    for z, r in ((0, .106), (.006, .110), (.030, .112), (.034, .118), (.050, .118), (.054, .113), (.470, .146), (.476, .154), (.500, .155)): R.append([(x + r * math.cos(2 * PI * k / n), y + r * math.sin(2 * PI * k / n), z) for k in range(n)])
    m.loft(R, GALV)
    for k in range(20): a = 2 * PI * (k + .5) / 20; m.tube([(x + r * math.cos(a), y + r * math.sin(a), z) for r, z in ((.114, .056), (.130, .27), (.146, .468))], .0045, shade(GALV, .86), 5)
    m.lathe((x, y, 0), [(.160, .440), (.166, .452), (.162, .500), (.166, .528), (.158, .540), (.144, .530), (.130, .400), (.0, .330)], (.44, .43, .40, 1), 26); m.done()      # the bag folded over its rim


# ════════════════════════════════════════════════════════════════ against the walls
def strongbox():
    """the iron safe under the window, its door to the room"""
    m = Mass("Floor_Safe"); lx, ly = .10, .07; o = (-1.402, 1.922, 0); d, w, h = .540, .465, .640   # its frame: u along the door (north), v into the box (west)
    with skew(m, o, (0, 1, 0), (-1, 0, 0), (lx, ly, 1)):
        m.loft([[(u, v, z) for u, v in ((k, k), (w - k, k), (w - k, d - k - .045 * z), (k, d - k - .045 * z))] for z, k in ((0, .006), (.008, 0), (h - .020, 0), (h - .006, .006), (h, .020))], IRON)
        m.bx(.022, w - .022, -.016, .004, .034, h - .040, shade(IRON, 1.12), .008)
        for z in (.120, .500): m.cyl((w - .012, -.012, z - .035), (w - .012, -.012, z + .035), .012, shade(IRON, .8), 10, ch=.003)
        a = side((354, 852), o[0], lx); u, z = a[1] - o[1] - ly * a[2], a[2]; m.lathe((u, -.014, z), [(.010, -.036), (.026, -.034), (.028, -.020), (.036, -.016), (.048, -.012), (.050, 0)], CHROME, 26, axis='Y')
        for k in range(12): q = 2 * PI * k / 12; m.bx(u + .041 * math.cos(q) - .002, u + .041 * math.cos(q) + .002, -.0290, -.0262, z + .041 * math.sin(q) - .002, z + .041 * math.sin(q) + .002, INK, 0)
        p, q = side((336, 916), o[0], lx), side((385, 893), o[0], lx); up, uq = p[1] - o[1] - ly * p[2], q[1] - o[1] - ly * q[2]; zz = (p[2] + q[2]) / 2; m.cyl((up, -.045, zz), (uq, -.045, zz), .011, CHROME, 12, ch=.003); m.cyl((up + .02, -.012, zz), (up + .02, -.046, zz), .013, CHROME, 12)
    m.done()


CX, CK = 1.826, -.093                                                             # the tall cabinet's front: x = CX + CK z


def cabinet():
    m = Mass("Filing_Tall"); y0, y1, h = 3.287, 4.461, 2.130; c = GREEN
    m.loft([[(CX + CK * z + k, y1 - k, z), (CX + CK * z + k, y0 + k, z), (2.215 + CK * z - k, y0 + k, z), (2.215 + CK * z - k, y1 - k, z)] for z, k in ((0, .012), (.012, 0), (h - .014, 0), (h, .010))], c)
    L = y1 - y0; F = lambda p: (lambda q: (y1 - q[1], q[2]))(side(p, CX, CK))
    with skew(m, (CX, y1, 0), (0, -1, 0), (1, 0, 0), (CK, 0, 1)):                  # u toward the door of the room, -v out into it
        cut = [h - .030] + [sum(F(p)[1] for p in q) / 2 for q in (((1478, 452), (1557, 455)), ((1480, 598), (1557, 640)), ((1481, 772), (1558, 890)))]
        cut[3] = .150
        for a, b in zip(cut, cut[1:]): m.bx(.022, L - .030, -.016, .004, b + .010, a - .008, shade(c, 1.10), .005)
        m.bx(.022, L - .030, -.008, .004, .030, cut[3] - .012, shade(c, .95), .004)
        for lab, pull in (((1510, 340), (1505, 405)), ((1511, 500), (1511, 566)), ((1514, 668), (1512, 730))):
            u, z = F(lab); m.bx(u - .085, u + .085, -.026, -.012, z - .055, z + .055, CHROME, .004); m.bx(u - .068, u + .068, -.0275, -.022, z - .038, z + .038, PAPER, 0)
            u, z = F(pull); m.bx(u - .125, u + .125, -.050, -.034, z - .018, z + .014, CHROME, .005); [m.bx(u + s * .11 - .012, u + s * .11 + .012, -.040, -.012, z - .012, z + .010, CHROME, .003) for s in (-1, 1)]
        for z in (.30, 1.00, 1.86): m.bx(L - .024, L - .006, -.014, .003, z - .045, z + .045, shade(c, .8), .003)
    m.done()
    m = Mass("Filing_Photos"); y = y0                                               # photographs and a note held to its end by magnets
    for i, (u0, v0, u1, v1, col) in enumerate(((1608, 266, 1656, 320, (.20, .22, .22, 1)), (1652, 249, 1705, 313, (.50, .50, .46, 1)), (1611, 318, 1679, 368, (.26, .27, .26, 1)), (1587, 368, 1645, 468, (.62, .60, .52, 1)), (1593, 491, 1693, 588, (.34, .34, .31, 1)))):
        a, b = north((u0, v0), y), north((u1, v1), y); t = .0035 + .0025 * (i % 3); m.bx(a[0], b[0], y - t, y + .001, b[2], a[2], col, 0); m.lathe(((a[0] + b[0]) / 2, y - t, a[2] - .018), [(.004, -.007), (.012, -.005), (.013, 0)], INK, 10, axis='Y')
    m.done()
    m = Mass("Filing_Boxes"); z = h + .001                                          # what is piled on top
    a, b = north((1505, 190), 3.85), north((1556, 230), 3.85); m.bx(a[0], b[0] + .10, 3.85, 4.15, z, a[2], shade(KRAFT, .9), .006)
    a, b = north((1556, 141), 3.50), north((1700, 185), 3.50); m.bx(a[0], b[0], 3.50, 3.80, z, a[2], KRAFT, .006); m.bx(a[0] - .004, b[0] + .004, 3.495, 3.805, a[2] - .060, a[2] + .002, shade(KRAFT, 1.1), .005)
    a, b = north((1598, 181), 3.31), north((1703, 201), 3.31); m.bx(a[0], b[0], 3.31, 3.485, z, a[2], PAPER, .005); m.bx(a[0] - .003, b[0] + .003, 3.306, 3.489, a[2] - .022, a[2], shade(PAPER, 1.06), .004); m.done()
    m = Mass("Carton_Floor"); c = shade(KRAFT, .85); a, b = level((1590, 985)), side((1590, 789), 1.850); k = -.045                                                        # by the cabinet, half under the table
    m.bx(1.850 + k, 2.150, 2.830, a[1], 0, b[2], c, .006); m.bx(1.846 + k, 2.154, 2.826, a[1] + .004, b[2] - .045, b[2] - .012, shade(c, 1.12), .004); m.done()


TZ = 1.0; TW = (1.740, 2.770, 1.640, 1.150)                                       # the steel table: its room side runs from (x, y) to (x, y)


def steel_table(xe):
    """a kitchen's steel table along the east wall: a turned-down lip, angle legs, a shelf below; cartons, plates, a coffee maker, mugs, a towel"""
    x0, y0, x1, y1 = TW; m = Mass("PartsShelf_Table"); q = [(x0, y0), (x1, y1), (xe, y1), (xe, y0 + .20)]; X = lambda y, k=0.0: x1 + (x0 - x1) * (y - y1) / (y0 - y1) + k
    slab(m, q, TZ - .014, TZ, GALV)
    m.loft([[(X(y0) + a, y0 + a * .2, z), (X(y1) + a, y1, z), (X(y1) + a + .012, y1, z), (X(y0) + a + .012, y0 + a * .2, z)] for z, a in ((TZ - .078, .004), (TZ - .012, 0), (TZ - .002, .004))], GALV)          # the lip toward the room
    hexa(m, [(x0, y0, TZ - .075), (xe, y0 + .20, TZ - .075), (xe, y0 + .188, TZ - .075), (x0 + .010, y0 - .012, TZ - .075)], [(x0, y0, TZ - .002), (xe, y0 + .20, TZ - .002), (xe, y0 + .188, TZ - .002), (x0 + .010, y0 - .012, TZ - .002)], GALV); m.bx(x1, xe, y1, y1 + .012, TZ - .075, TZ - .002, GALV, 0)
    for x, y in ((X(y0 - .03, .022), y0 - .060), (X(y1 + .06, .022), y1 + .030), (xe - .060, y0 + .10), (xe - .060, y1 + .030)): k = .105 if x < 2 and y > 2 else .045 if x < 2 else 0; hexa(m, [(x + k + u, y + v, .02) for u, v in ((0, 0), (.036, 0), (.036, .036), (0, .036))], [(x + u, y + v, TZ - .010) for u, v in ((0, 0), (.036, 0), (.036, .036), (0, .036))], shade(GALV, .9)); m.lathe((x + k + .018, y + .018, 0), [(.030, 0), (.030, .008), (.016, .022)], INK, 12)
    s = .500; slab(m, [(X(y0) + .012, y0 - .110), (X(y1) + .012, y1 + .015), (xe - .01, y1 + .015), (xe - .01, y0 + .04)], s - .042, s, shade(GALV, .92)); m.done()
    m = Mass("Table_Goods"); z = s                                                  # on the lower shelf: a carton, bowls in a stack, a crock
    a, b = side((1675, 785), 1.715), side((1745, 1062), 1.715); m.bx(1.715, 2.06, b[1], a[1] - .03, z, a[2], KRAFT, .006); m.bx(1.710, 2.064, b[1] - .004, a[1] - .026, a[2] - .05, a[2] - .012, shade(KRAFT, 1.12), .004)
    for k in range(7): m.lathe((1.835, 1.830, z + k * .026), [(.060, 0), (.066, .006), (.128, .044), (.132, .052), (.124, .052), (.060, .012), (0, .010)], shade(FOAM, .74 + .05 * (k % 2)), 26)
    for i, (y, h) in enumerate(((1.36, .30), (1.62, .26))): m.bx(1.90, 2.26, y - .11, y + .13, z, z + h, shade(KRAFT, (.92, 1.05)[i]), .006)
    m.done()
    m = Mass("Mug"); z = TZ
    for (px, py), r, h, yw in (((1920, 733), .058, .205, PI * .82), ((1862, 697), .050, .165, PI * .9)): x, y, _ = level((px, py - 4), z); D.cup(m, x, y + r * .8, z, r, h, FOAM, yaw=yw)
    x, y, _ = level((1812, 662), z); y -= .02
    for k in range(6): m.lathe((x, y, z + k * .013), [(.040, 0), (.056, .004), (.074, .014), (.076, .017), (.070, .017), (.040, .006), (0, .005)], shade(FOAM, .92 + .06 * (k % 2)), 22)
    m.done()
    m = Mass("Coffee"); x, y = 1.905, 1.850                                  # by the towel: a drip machine, its glass jug on the plate
    m.rbox((x + .02, y, z + .028), (.30, .235, .056), .05, INK, ch=.010); m.rbox((x + .125, y, z + .215), (.10, .220, .360), .03, INK, ch=.010); m.rbox((x + .01, y, z + .372), (.27, .220, .096), .05, INK, ch=.014); m.lathe((x - .030, y, z + .300), [(.050, 0), (.074, .014), (.080, .034)], INK, 20)
    m.lathe((x - .030, y, z + .058), [(.066, 0), (.082, .010), (.090, .070), (.080, .130), (.060, .166), (.058, .186), (.064, .196), (.052, .196), (.050, .170), (0, .110)], (.16, .10, .07, 1), 26, cols=[(.13, .07, .04, 1)] * 3 + [(.34, .33, .31, 1)] * 6); m.lathe((x - .030, y, z + .250), [(.060, 0), (.062, .006), (.052, .018), (0, .020)], INK, 20)
    m.tube([(x - .030, y + .056, z + .238), (x - .030, y + .118, z + .236), (x - .030, y + .134, z + .190), (x - .030, y + .118, z + .110), (x - .030, y + .086, z + .096)], .013, INK, 9); m.done()
    m = Mass("Towel"); th = .020; yb, ya = 1.870, 1.600; n = 8; P = []             # over the lip, thick, its stripes along its length
    xs = lambda y: X(y); drop = lambda j: .285 + .010 * math.sin(j * 1.9)
    prof = [(.27, .014), (.20, .016), (.12, .014), (.04, .016), (.004, .014), (-.016, .002), (-.022, -.030)] + [(-.024 - .005 * math.sin(k * 1.4), -.03 - .255 * k / 5) for k in range(1, 6)]
    for i, (dx, dz) in enumerate(prof): P.append([(xs(yb + (ya - yb) * j / n) + dx + .006 * math.sin(j * 1.7) * (i > 6), yb + (ya - yb) * j / n + .012 * math.sin(i * .7 + j) * (i > 5), z + dz + (.006 * math.sin(j * 1.3 + i * .9) if i < 5 else 0)) for j in range(n + 1)])
    m.sheet(P, th, (.70, .66, .58, 1), face=lambda i, j: (.46, .14, .13, 1) if j in (3, 5) else (.70, .66, .58, 1)); m.done()


def steel_shelves(xe):
    """slotted angle posts on the table, four boards with folded lips"""
    m = Mass("PartsShelf"); yn, ys = 2.900, 1.300; K = -.118; st = shade(GALV, .74); top = 2.70; xb = xe - .035
    X = lambda z: 2.066 + K * (z - 1.0)
    for y in (yn, ys):
        for s in (0, 1):
            f = (lambda z: X(z)) if not s else (lambda z: xb); w = .036 if not s else -.036
            for a, b in (((0, 0), (w, .005)), ((0, 0), (.005 if not s else -.005, -.036 if y == yn else .036))): lo = [(f(TZ) + u, y + v, TZ) for u, v in ((a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1]))]; m.loft([lo, [(p[0] - f(TZ) + f(top), p[1], top) for p in lo]], st)
        for k in range(26): z = 1.06 + k * .062; m.open([(X(z) + .012, y - .001, z - .013), (X(z) + .023, y - .001, z - .013), (X(z) + .023, y - .001, z + .013), (X(z) + .012, y - .001, z + .013)], [(0, 1, 2, 3)], INK, (0, -1, 0))
    for z, r in ((1.405, .030), (1.895, .036), (2.360, .0)):                         # a hand's breadth of rise toward the door, as painted
        q = [(X(z) - .004, yn + .050), (X(z) - .004, ys - .012), (xb + .02, ys - .012), (xb + .02, yn + .050)]; hz = lambda y: z + r * min(1, (yn - y) / .8)
        ring = lambda dz, k: [(q[0][0] + k, q[0][1] - k, hz(q[0][1]) + dz), (q[0][0] + k, yn - .8, hz(yn - .8) + dz), (q[1][0] + k, q[1][1] + k, hz(q[1][1]) + dz), (q[2][0] - k, q[2][1] + k, hz(q[2][1]) + dz), (q[2][0] - k, yn - .8, hz(yn - .8) + dz), (q[3][0] - k, q[3][1] - k, hz(q[3][1]) + dz)]
        m.loft([ring(-.056, .004), ring(-.050, 0), ring(-.004, 0), ring(0, .004)], GALV)
    m.bx(xb - .02, xb, ys, yn, 2.62, 2.66, st, .004); m.bx(X(2.6), X(2.6) + .02, ys, yn, 2.62, 2.66, st, .004)
    a, b = north((1672, 441), 2.850), north((1755, 468), 2.850); e = X(1.5) + .01; m.bx(a[0], e, 2.858, 2.950, b[2], b[2] + .012, GALV, .002); m.bx(a[0], e, 2.850, 2.861, b[2], a[2], GALV, .003); m.bx(a[0], a[0] + .010, 2.852, 2.950, b[2], a[2], GALV, .002)      # the little tray on its end
    for k in range(5): m.lathe((b[0] - .045, 2.906, b[2] + .014 + k * .030), [(.034, 0), (.046, .040), (.050, .044), (.044, .044), (.030, .006), (0, .004)], shade(FOAM, .85 + .05 * (k % 2)), 16)
    m.done()
    m = Mass("Shelf_Goods"); X = lambda z: 2.066 + K * (z - 1.0)
    z = 1.412; lab = ((.52, .12, .09, 1), (.50, .13, .10, 1))
    for i, (u0, u1) in enumerate(((1790, 1842), (1845, 1897))):                    # two tins of coffee, no name on them that can be read
        c = side(((u0 + u1) / 2, 440), 2.090); r = .066; D.can(m, c[0], c[1] - .01 * i, z + .006 * i, r, .238, shade(GALV, .8), lab[i], turn=PI * 1.0)
    a, b, c = side((1792, 322), 2.09), side((1862, 384), 2.09), side((1948, 322), 2.09)                                # two paper-wrapped packs on the tins
    for y0, y1, h, x in ((b[1] + .005, 2.955, a[2], 2.045), (c[1], b[1] - .005, c[2] + .02, 2.050)): m.soft((x + .11, (y0 + y1) / 2, (b[2] + h) / 2 + .012), (.22, y1 - y0, h - b[2] - .012), (.60, .56, .48, 1), .22, .06, seg=20)
    for y, w in ((2.70, .30), (2.36, .28)): m.bx(2.27, 2.39, y - w / 2, y + w / 2, z, z + .22, shade(KRAFT, .8), .006)
    with m.at(2.090, 2.375, z + .024, yaw=-PI / 2 + .02):                          # the radio, its speaker to the room
        w, h, d = .470, .236, .180; m.rbox((0, .09, h / 2 + .008), (w, d, h), .022, INK, axis='Y', ch=.010); m.rbox((0, .0005, h / 2 + .008), (w - .024, .010, h - .030), .016, shade(CHROME, .8), axis='Y', ch=.003)
        for k in range(11): m.bx(-.212, .040, -.0085, -.002, .034 + k * .0158, .043 + k * .0158, (.13, .12, .11, 1), 0)
        m.bx(.060, .212, -.007, -.002, .155, .215, (.62, .56, .40, 1), .002); m.lathe((.150, -.004, .085), [(.010, -.036), (.036, -.034), (.040, -.028), (.042, 0)], INK, 24, axis='Y'); m.lathe((.076, -.004, .060), [(.012, -.018), (.015, -.014), (.015, 0)], INK, 14, axis='Y')
        m.tube([(-.19, .09, h + .010), (-.19, .09, h + .020), (.19, .09, h + .020), (.19, .09, h + .010)], .010, INK, 8)
    for y in (2.02, 1.86, 1.70, 1.52): D.can(m, 2.18, y, z + .032, .070, .200, shade(GALV, .8), ((.24, .34, .26, 1), (.62, .50, .20, 1))[int(y * 50) % 2], turn=PI)
    a = level((1925, 592), TZ); D.can(m, 2.300, 2.720, TZ, .060, .180, shade(GALV, .8), (.50, .42, .18, 1), turn=PI)
    for i, y in enumerate((2.34, 2.18)): m.bx(2.20, 2.39, y - .065, y + .065, TZ, TZ + .24 - .05 * i, shade(KRAFT, .9 + .2 * i), .005)
    def clam(x, y, z, w=.250, l=.300, h=.080, yaw=0.0):                              # a foam box, its lid shut on its tray
        with m.at(x, y, z, yaw=yaw):
            m.loft([[(u, v, q) for u, v in D.rring(w - 2 * k, l - 2 * k, .025, 3)] for q, k in ((0, .030), (.004, .026), (h * .52, .004), (h * .54, 0), (h * .58, 0), (h * .60, .004), (h - .004, .028), (h, .034))], FOAM)
    z = 1.902
    for i, y in enumerate((2.785, 2.350, 1.920, 1.500)):
        for k in range((2, 2, 3, 2)[i]): clam(2.215 - .012 * k, y - .020 * k, z + .036 * min(1, (2.9 - y) / .8) + k * .136, .300, .395, .134, yaw=.05 * math.sin(i * 2 + k))
    z = 2.366
    for i, (y, w, h) in enumerate(((2.66, .34, .24), (2.22, .40, .20), (1.66, .46, .26))): m.bx(2.02, 2.36, y - w / 2, y + w / 2, z, z + h, shade(KRAFT, (.8, 1.0, .9)[i]), .006)
    m.done()


def framed_night(yn):
    """the diner at night in a long frame, a poster-thick calendar, the keys on their board, the speaker and its conduit"""
    m = Mass("Opening_Day_Photo"); x0, x1, z0, z1 = -.780, .508, 1.625, 2.350; b = .050; wood = (.30, .16, .09, 1)
    with m.at(0, yn, 0):
        for q in ((x0, x1, z0, z0 + b), (x0, x1, z1 - b, z1), (x0, x0 + b, z0, z1), (x1 - b, x1, z0, z1)): m.bx(q[0], q[1], -.032, 0, q[2], q[3], wood, .008)
        m.bx(x0 + .03, x1 - .03, -.014, 0, z0 + .03, z1 - .03, (.62, .56, .44, 1), 0); m.bx(x0 + .080, x1 - .080, -.0165, -.010, z0 + .080, z1 - .080, (.14, .13, .18, 1), 0)
        m.bx(x0 + .22, x1 - .22, -.0180, -.016, 1.80, 1.94, (.46, .28, .20, 1), 0); m.bx(x0 + .08, x1 - .08, -.0175, -.016, z0 + .080, 1.79, (.16, .14, .15, 1), 0)
    m.done()
    m = Mass("Calendar")
    with skew(m, (1.040 + .040 * 1.92, yn, 0), (1, 0, 0), (0, 1, 0), (-.040, 0, 1)):
        m.bx(-.195, .195, -.010, 0, 1.900, 2.266, (.34, .38, .32, 1), .001); m.bx(-.200, .200, -.016, -.002, 1.575, 1.925, PAPER, .001)
        for r in range(6): m.bx(-.18, .18, -.0168, -.0150, 1.61 + r * .043, 1.613 + r * .043, (.52, .50, .46, 1), 0)
        for r in range(8): m.bx(-.18 + r * .0514 - .0012, -.18 + r * .0514 + .0012, -.0168, -.0150, 1.61, 1.825, (.52, .50, .46, 1), 0)
        m.lathe((0, -.010, 2.250), [(.004, -.010), (.010, -.007), (.010, 0)], CHROME, 10, axis='Y')
    m.done()
    m = Mass("Key_Rack")
    with skew(m, (1.4785 + .070 * 1.59, yn, 0), (1, 0, 0), (0, 1, 0), (-.070, 0, 1)):
        m.bx(-.146, .146, -.022, 0, 1.318, 1.862, (.44, .26, .14, 1), .004)
        for i, x in enumerate((-.086, 0, .086)):
            for j, z in enumerate((1.815, 1.725, 1.640)):
                m.lathe((x, -.022, z), [(.006, -.022), (.011, -.018), (.008, -.012), (.008, 0)], CHROME, 10, axis='Y')
                if j == 2 or (i + j) % 2 == 0: m.ring((x, -.034, z - .022), .017, .0035, CHROME, 14, 5, 'Y'); m.bx(x - .010, x + .010, -.040, -.030, z - .118, z - .036, shade(CHROME, .8), .003); m.lathe((x, -.040, z - .052), [(.020, 0), (.022, .003), (.020, .008)], shade(CHROME, .8), 12, axis='Y')
    m.done()
    m = Mass("Wall_Speaker")
    with m.at(0, yn, 0):
        m.bx(1.283, 1.526, -.100, 0, 2.342, 2.592, (.22, .22, .20, 1), .010); m.lathe((1.404, -.100, 2.467), [(.012, -.003), (.030, -.004), (.034, -.001), (.086, -.002), (.092, -.008), (.100, -.008), (.104, 0)], (.15, .15, .14, 1), 28, axis='Y'); [m.lathe((1.404 + sx * .100, -.100, 2.467 + sz * .102), [(.006, -.004), (.008, 0)], CHROME, 8, axis='Y') for sx in (-1, 1) for sz in (-1, 1)]
    m.done()
    m = Mass("Wall_Wiring_N"); a, b = north((1458, 137), yn), north((1458, 492), yn)
    m.tube([(a[0] - .003, yn - .020, a[2] + .10), (b[0], yn - .020, b[2])], .017, (.46, .42, .34, 1), 8); [m.bx(a[0] + (b[0] - a[0]) * t - .030, a[0] + (b[0] - a[0]) * t + .030, yn - .012, yn, a[2] + (b[2] - a[2]) * t - .010, a[2] + (b[2] - a[2]) * t + .010, (.46, .42, .34, 1), .003) for t in (.12, .5, .88)]
    m.tube([(1.520, yn - .040, 2.500), (a[0] + .004, yn - .024, 2.500)], .013, (.46, .42, .34, 1), 8); a, b = north((1448, 488), yn), north((1470, 509), yn); m.bx(a[0], b[0], yn - .045, yn, b[2], a[2], (.50, .46, .38, 1), .005); m.done()


def pinned_quad(m, u0, z0, u1, z1, col, y, inside=None, tilt=0.0, k=0):
    """a paper by its corners on a board, a little proud of what is under it"""
    m.bx(u0, u1, y - .0045, y, z1, z0, col, 0)
    if inside: m.bx(u0 + .015, u1 - .015, y - .0060, y - .003, z1 + .035, z0 - .015, inside, 0)
    m.lathe(((u0 + u1) / 2, y - .004, z0 - .012), [(.004, -.010), (.0085, -.007), (.0085, 0)], ((.50, .14, .10, 1), CHROME, (.60, .48, .16, 1))[k % 3], 8, axis='Y')


def cork_and_clipboard(x0, lean, F):
    """F(pixel) -> (along the wall, up) on the west wall"""
    wood = (.36, .18, .09, 1); cork = (.50, .30, .15, 1); ky = .034
    with_ = lambda m: skew(m, (x0, -ky * 1.75, 0), (0, 1, 0), (-1, 0, 0), (lean, ky, 1)); U = lambda p: (F(p)[0] - ky * (F(p)[1] - 1.75), F(p)[1])
    m = Mass("Office_Corkboard"); a, b, z0, z1 = 2.826, 4.077, 1.231, 2.272; q = .038
    with with_(m):
        m.bx(a + .01, b - .01, -.018, 0, z0 + .01, z1 - .01, cork, 0)
        for r in ((a, b, z0, z0 + q), (a, b, z1 - q, z1), (a, a + q, z0, z1), (b - q, b, z0, z1)): m.bx(r[0], r[1], -.036, 0, r[2], r[3], wood, .006)
        P = ((433, 236, 482, 384, 0), (486, 237, 515, 293, 0), (527, 236, 559, 268, 1), (482, 297, 526, 427, 2), (529, 272, 628, 382, 9), (633, 292, 658, 362, 0), (437, 398, 463, 430, 4), (533, 382, 581, 416, 5), (586, 387, 631, 449, 0), (632, 392, 658, 439, 5), (549, 417, 584, 486, 4), (478, 443, 515, 519, 0), (593, 456, 611, 470, 4), (626, 442, 654, 485, 4))
        for i, (u0, v0, u1, v1, c) in enumerate(P):
            (p, zt), (r, zb) = U((u0, (v0 + v0 + (u1 - u0) * .22) / 2)), U((u1, v1)); r = max(r, p + .06)
            pinned_quad(m, p, zt, r, zb, {0: PAPER, 1: (.44, .48, .48, 1), 2: shade(PAPER, .92), 4: (.66, .58, .36, 1), 5: (.28, .42, .36, 1), 9: PAPER}[c], -.018 - .0020 * (i % 3), inside=(.16, .16, .16, 1) if c == 9 else None, k=i)
        for k, (du, L) in enumerate(((-.03, .20), (.015, .24), (.05, .17))):       # keys on a hook at its lower corner
            u, z = U((453, 440)); m.ring((u, -.034, z - .010), .022, .004, CHROME, 14, 5, 'Y') if k == 0 else None; m.bx(u + du - .009, u + du + .009, -.034 - .006 * k, -.028 - .006 * k, z - L, z - .03, shade(CHROME, .8), .002); m.lathe((u + du, -.036 - .006 * k, z - .06), [(.020, 0), (.022, .004), (.020, .008)], shade(CHROME, .8), 12, axis='Y')
    m.done()
    m = Mass("WorkOrders"); a, b, z0, z1 = 4.196, 4.536, 1.294, 2.016               # the long clipboard beside it
    with skew(m, (x0, 0, 0), (0, 1, 0), (-1, 0, 0), (lean, 0, 1)):
        m.bx(a, b, -.020, 0, z0, z1, wood, .004); m.bx(a + .075, b - .075, -.026, -.018, 1.475, 1.930, PAPER, 0); m.bx(a + .10, b - .10, -.034, -.018, 1.930, 1.975, CHROME, .004); m.bx(a + .07, b - .05, -.040, -.018, 1.385, 1.440, shade(CHROME, .7), .005); [m.cyl((a + .10 + k * .07, -.030, 1.41), (a + .10 + k * .07, -.066, 1.41), .009, CHROME, 8) for k in range(3)]
    m.done()
