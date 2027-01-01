"""St. Jude's Acadian Church on its Sunday: vol 5 chapter 5, The Hierophant, draft 1 (2027-01-01).

Reads from vol5_ch5_hierophant.json, nodes 0 to 33: heat coming off the asphalt, the church steps, Maya's lemonade on its table, a trash
can, the sidewalk, "a long black car idling by the curb". Nothing else is named, so nothing here carries a word.
It stands where the town's model (build_graustark.py) has it, in the same metres, and is shaped after the one painting of it that is in
use (v5_st_jude, angle 1): the stone church with its slate roof and stepped steeple, the stair up the tower's side to the loft door, the
saint in his niche, the low stone rectory with the great oak behind it, the young tree, the white table, the sign, two dark cars, the wooden
houses behind their pickets, brick shops down the street. The parts that no painting shows are built like the rest: four sides of everything,
a nave with its pews behind the open doors, streets on every hand to a wood at 400 m.
The crossing of the two streets lies at (-180, 171.5); Blender metres, y north. Plan: v5_st_jude.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene
from _props.stage_kit import out
from _props.deep_works import Shape, shade, lerp, car
from _props import deep_gallatin as G, deep_out as O, deep_graustark as K
from _props.deep_desert import great_tree, smooth, noise
from _props.deep_river import _moss, wood_edge, leafy
from _props.deep_suburb import slabs

STONE, PLASTER, TRIMS = (.66, .60, .48, 1), (.72, .66, .53, 1), (.74, .69, .57, 1)
SLATE, WOODD, IRON = (.27, .28, .31, 1), (.24, .15, .09, 1), K.IRON
GLASS = ((.20, .32, .52, 1), (.60, .20, .16, 1), (.74, .56, .20, 1), (.24, .42, .30, 1), (.44, .24, .44, 1), (.72, .70, .58, 1))
X0, X1, Y0, Y1 = -208., -192., 186., 214.                 # the nave
T0, T1, TY = -202.5, -197.5, 182.4                        # the tower's sides and front
FL, EV, RG = .5, 9.0, 13.0                                # the floor, the eaves, the ridge


def pointed(u, w, z0, sp, n=8):
    """the outline of a pointed opening; its head is struck from the two springings"""
    h = w / 2; L = [(u - h, z0), (u + h, z0)]
    L += [(u - h + w * math.cos(t), sp + w * math.sin(t)) for t in [math.pi / 3 * i / n for i in range(n + 1)]]
    return L + [(u + h - w * math.cos(t), sp + w * math.sin(t)) for t in [math.pi / 3 * i / n for i in range(n - 1, -1, -1)]]


def wall(s, out_, holes=(), t=.5, col=PLASTER): s.panel(out_, lambda a, b: (a, 0, b), t, col, holes=[list(h) for h in holes], step=9., out=(0, -1, 0), grid=False)


def hood(s, u, w, z0, sp, k=.18, o=.09, col=TRIMS, foot=True):
    """the moulding round a pointed opening"""
    a, b = pointed(u, w, z0, sp)[1:] + [(u - w / 2, z0)], None; c = (u, sp + .1)
    def off(p, d):
        if p[1] <= sp + 1e-6: return (p[0] + (d if p[0] > u else -d), p[1])
        q = (u - w / 2, sp) if p[0] >= u else (u + w / 2, sp); L = math.dist(p, q); return (p[0] + (p[0] - q[0]) / L * d if abs(p[0] - u) > 1e-6 else u, p[1] + ((p[1] - q[1]) / L * d if abs(p[0] - u) > 1e-6 else d * 1.16))
    for p, q in zip(a, a[1:]): s.prism([p, q, off(q, k), off(p, k)], o, col, 'y', (0, -o / 2, 0)); s.prism([off(p, k * .45), off(q, k * .45), off(q, k * .8), off(p, k * .8)], o * .5, shade(col, 1.06), 'y', (0, -o * 1.25, 0))
    if foot: [s.box((u + e * (w / 2 + k / 2), -o / 2 - .01, sp), (k + .07, o + .06, .16), shade(col, .94), ch=.01) for e in (-1, 1)]


def stained(s, u, w, z0, sp, y=.22, cols=4, seed=0, trace=True):
    """leaded glass in a pointed opening: stone mullion, iron bars, small panes each its own colour"""
    g = random.Random(seed); P = pointed(u, w, z0, sp, 12); top = sp + w * .866; dw, dz = w / cols, w / cols * 1.25; n = int((top - z0) / dz) + 1
    def half(z): return w / 2 if z <= sp else max(0., w * math.cos(math.asin(min(1., (z - sp) / w))) - w / 2)
    for j in range(n):
        za, zb = z0 + dz * j, min(top, z0 + dz * (j + 1))
        for i in range(cols):
            a, b = u - w / 2 + dw * i, u - w / 2 + dw * (i + 1); h = half((za + zb) / 2); a, b = max(a, u - h), min(b, u + h)
            if b - a < .03: continue
            edge = i in (0, cols - 1) or j == 0; c = shade(GLASS[0] if edge else g.choice(GLASS), g.uniform(.8, 1.25)); s.box(((a + b) / 2, y, (za + zb) / 2), (b - a - .022, .016, zb - za - .022), c, ch=0); s.box(((a + b) / 2, y + .075, (za + zb) / 2), (b - a - .022, .016, zb - za - .022), c, ch=0)
    s.panel(P, lambda a, b: (a, y + .03, b), .012, (.08, .08, .09, 1), step=9., out=(0, -1, 0), grid=False)
    if trace: s.box((u, y - .05, (z0 + sp + w * .4) / 2), (.09, .12, sp + w * .4 - z0), TRIMS, ch=.01); s.box((u, y - .04, lerp(z0, sp, .5)), (w, .05, .05), IRON, ch=0); s.box((u, y - .04, sp), (w, .05, .05), IRON, ch=0); s.tube([(u + .22 * w * math.cos(a), y - .05, sp + .42 * w + .22 * w * math.sin(a)) for a in [math.pi * i / 8 for i in range(16)]], .045, TRIMS, 6, loop=True)
    s.box((u, -.08, z0 - .07), (w + .36, .36, .14), TRIMS, ch=.015)


def leaf_door(s, w, h, col=WOODD, yaw=0., p=(0, 0, 0), hinge=-1):
    """one heavy plank leaf with iron straps, hinged at p; w runs to +x"""
    with s.at(p, yaw):
        for i in range(5): s.box((w * (i + .5) / 5, 0, h / 2), (w / 5 - .008, .06, h - .02), shade(col, (1., 1.14, .9, 1.08, .96)[i]), ch=.006)
        for z in (h * .14, h * .5, h * .86):
            for k in (-1, 1): s.box((w / 2 - .04, k * .036, z), (w - .12, .014, .07), IRON, ch=0)
        for k in (-1, 1): s.tube([(w - .12 + .05 * math.cos(a), k * .06, h * .44 + .06 * math.sin(a)) for a in [6.283 * i / 10 for i in range(10)]], .010, IRON, 5, loop=True)


def church():
    g = random.Random(3); xc = -200.; hw = (X1 - X0) / 2
    s = Shape("StJude_Walls", 40); sides = ((X0, (Y0 + Y1) / 2, -90, 1), (X1, (Y0 + Y1) / 2, 90, -1)); WY = (189.7, 195.1, 201.2); BY = (187.0, 192.4, 198.1, 204.3, 211.4)
    for x, y, yaw, k in sides:
        with s.at((x, y, 0), yaw):
            L = (Y1 - Y0) / 2; us = [-(q - y) * k for q in WY]; H = [pointed(u, 1.4, 3.6, 6.4) for u in us]; wall(s, [(.5 - L, -.3), (L - .5, -.3), (L - .5, EV), (.5 - L, EV)], H); cut = [(u - .9, u + .9, 3.4, 7.9) for u in us] + [(-(q - y) * k - .55, -(q - y) * k + .55, 0, 8.6) for q in BY]
            K.courses(s, -L, L, 1.0, EV - .35, PLASTER, cut, seed=int(x) % 7, h=.68, L=1.6); s.box((0, -.10, .45), (2 * L + .2, .36, 1.1), STONE, ch=.03); s.box((0, -.13, 1.04), (2 * L + .24, .30, .10), TRIMS, ch=.02); s.box((0, -.10, EV - .17), (2 * L + .1, .26, .26), TRIMS, ch=.02)
            for i, u in enumerate(us): hood(s, u, 1.4, 3.6, 6.4); stained(s, u, 1.4, 3.6, 6.4, seed=i + int(yaw))
            for q in BY:
                u = -(q - y) * k
                for a, b, d in ((.0, 3.2, .72), (3.2, 6.4, .50), (6.4, 8.1, .30)): s.box((u, -d / 2, (a + b) / 2), (.86 if d > .6 else .74, d, b - a), shade(PLASTER, 1.04), ch=.02); s.prism([(-d, b), (0, b), (0, b + .34), (-d, b + .04)], .90 if d > .6 else .78, TRIMS, 'x', (u, 0, 0))
    # the front and back gables
    gable = lambda a, b: [(a, -.3), (b, -.3), (b, EV), (0, RG - .12), (a, EV)]
    with s.at((xc, Y0, 0)):
        wall(s, gable(-hw, hw), [pointed(0, 1.9, FL, 3.0)]); K.courses(s, -hw, -2.55, 1.0, EV - .3, PLASTER, seed=3, h=.68, L=1.6); K.courses(s, 2.55, hw, 1.0, EV - .3, PLASTER, seed=4, h=.68, L=1.6)
        for k in (-1, 1): s.box((k * 5.3, -.10, .45), (5.5, .36, 1.1), STONE, ch=.03); s.box((k * 5.3, -.13, 1.04), (5.5, .30, .10), TRIMS, ch=.02); s.box((k * 7.55, -.25, 4.2), (.9, .5, 8.6), shade(PLASTER, 1.04), ch=.02); s.prism([(-.5, 8.5), (0, 8.5), (0, 8.95), (-.5, 8.55)], .96, TRIMS, 'x', (k * 7.55, 0, 0))
    with s.at((xc, Y1, 0), 180):
        wall(s, gable(-hw, hw), [pointed(0, 3.4, 4.2, 7.0)]); K.courses(s, -hw, hw, 1.0, EV - .3, PLASTER, [(-2.1, 2.1, 4.0, 11)], seed=5, h=.68, L=1.6); hood(s, 0, 3.4, 4.2, 7.0, .24, .12); stained(s, 0, 3.4, 4.2, 7.0, cols=8, seed=9); s.box((0, -.10, .45), (2 * hw + .2, .36, 1.1), STONE, ch=.03); s.box((0, -.13, 1.04), (2 * hw + .2, .30, .10), TRIMS, ch=.02)
        for k in (-1, 1): s.box((k * 7.55, -.25, 4.2), (.9, .5, 8.6), shade(PLASTER, 1.04), ch=.02); s.box((k * 4.9, -.03, 1.5), (1.1, .10, 2.1), shade(TRIMS, .9), ch=.01) if k > 0 else None
    s.emit()
    # the slate roof
    s = Shape("StJude_Roof", 30); e = .55; yA, yB = Y0 - .35, Y1 + .45; p = (RG - EV) / hw; L = math.hypot(hw + e, (hw + e) * p); n = 27
    for k in (-1, 1):
        A = (xc + k * (hw + e), EV - e * p + .20); B = (xc, RG + .20); s.prism([A, B, (B[0], B[1] - .30), (A[0], A[1] - .20)], yB - yA, shade(SLATE, .7), 'y', (0, (yA + yB) / 2, 0))
        nx, nz = (B[1] - A[1]) / L * k, -(B[0] - A[0]) / L * k
        for i in range(n):
            a, b = [(A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t) for t in (i / n, (i + 1.06) / n)]; m = 13
            for j in range(m): w = (yB - yA) / m; yy = yA + w * (j + .5); s.prism([a, b, (b[0] + nx * .006, b[1] + nz * .006), (a[0] + nx * .036, a[1] + nz * .036)], w - .01, shade(SLATE, g.uniform(.80, 1.18)), 'y', (0, yy, 0))
        for q in (yA, yB): s.bar((A[0], q, A[1] - .06), (B[0], q, B[1] - .06), .14, .34, TRIMS)
        s.box((A[0] + k * .05, (yA + yB) / 2, A[1] - .07), (.13, yB - yA, .15), (.36, .36, .34, 1), ch=.02)
        for q in (190.6, 207.8): s.tube([(A[0] + k * .04, q, A[1] - .1), (X0 - .05 if k < 0 else X1 + .05, q, EV - .7), (X0 - .05 if k < 0 else X1 + .05, q, .1)], .055, (.34, .34, .32, 1), 7)
    s.box((xc, (yA + yB) / 2, RG + .22), (.36, yB - yA, .12), shade(SLATE, .8), ch=.03); s.box((xc, Y1 + .1, RG + .9), (.10, .10, 1.3), TRIMS, ch=.01); s.box((xc, Y1 + .1, RG + 1.15), (.70, .10, .10), TRIMS, ch=.01); s.emit()
    tower(g); nave(g)


def tower(g):
    xc, yc = -200., (TY + Y0) / 2; s = Shape("StJude_Tower", 40); H = 12.5; HW = 2.5; LZ = 2.3
    with s.at((xc, TY, 0)):                                            # its front: the great door, the round window
        R = .92; wall(s, [(-HW, -.3), (HW, -.3), (HW, H), (-HW, H)], [pointed(0, 2.0, FL, 3.3), [(R * math.cos(6.2832 * i / 24), 9.6 + R * math.sin(6.2832 * i / 24)) for i in range(24)]]); K.courses(s, -HW, HW, 1.0, H - .3, PLASTER, [(-1.3, 1.3, 0, 5.4), (-1.25, 1.25, 8.3, 10.9)], seed=6, h=.68, L=1.5); hood(s, 0, 2.0, FL, 3.3, .24, .12)
        for r, a in ((R + .10, .10), (R * .38, .045)): s.tube([(r * math.cos(6.2832 * i / 28), -.04 if r > R else .15, 9.6 + r * math.sin(6.2832 * i / 28)) for i in range(28)], a, TRIMS, 7, loop=True)
        for i in range(8): a = 6.2832 * i / 8; s.bar((R * .38 * math.cos(a), .15, 9.6 + R * .38 * math.sin(a)), (R * math.cos(a), .15, 9.6 + R * math.sin(a)), .06, .08, TRIMS, up=(0, 1, 0)); b = a + .3927; s.lathe([(0, 0), (R * .24, 0), (R * .24, .015), (0, .015)], GLASS[i % 5], 10, 'y', (R * .68 * math.cos(b), .21, 9.6 + R * .68 * math.sin(b)))
        s.lathe([(0, .225), (R, .225), (R, .24), (0, .24)], (.20, .18, .24, 1), 24, 'y', (0, 0, 9.6)); s.lathe([(0, .2), (R * .34, .2), (R * .34, .22), (0, .22)], GLASS[2], 12, 'y', (0, 0, 9.6))
    with s.at((T0, yc, 0), -90):                                       # west: the loft door over its stair, the saint in his niche
        u = -(183.78 - yc); v = -(185.34 - yc); D = (Y0 - TY) / 2; n = pointed(v, .62, 2.25, 4.15, 6); wall(s, [(-D, -.3), (D - .5, -.3), (D - .5, H), (-D, H)], [pointed(u, 1.6, LZ, 5.1), n]); K.courses(s, -D, D, 1.0, H - .3, PLASTER, [(u - 1.05, u + 1.05, 0, 6.8), (v - .48, v + .48, 1.9, 5.0)], seed=7, h=.68, L=1.5); hood(s, u, 1.6, LZ, 5.1, .22, .12); hood(s, v, .62, 2.25, 4.15, .10, .07, foot=False)
        s.panel(n, lambda a, b: (a, .34, b), .1, shade(PLASTER, .8), step=9., out=(0, -1, 0), grid=False); s.box((v, .05, 2.16), (.82, .46, .18), TRIMS, ch=.02)
        with s.at((v, .14, 2.27)): s.loft([[(r * 1.15 * math.cos(6.2832 * i / 14) * (1 + .07 * (i % 2)), r * .8 * math.sin(6.2832 * i / 14), z) for i in range(14)] for r, z in ((.20, 0), (.19, .25), (.165, .75), (.17, 1.05), (.19, 1.25), (.11, 1.36), (.06, 1.40))], shade(TRIMS, 1.06)); s.lump((0, -.01, 1.50), .095, shade(TRIMS, 1.05), k=1.25, noise=.05, n=12, m=8); [s.tube([(k * .17, -.02, 1.22), (k * .19, -.11, 1.0), (k * .04, -.18, 1.06)], [.055, .05, .035], shade(TRIMS, 1.02), 7) for k in (-1, 1)]; s.tube([(.16, -.12, .05), (.13, -.15, 1.45)], .012, TRIMS, 6)
        s.panel(pointed(u, 1.5, 5.05, 5.1), lambda a, b: (a, .22, b), .05, WOODD, step=9., out=(0, -1, 0), grid=False); s.box((u, .20, 5.07), (1.6, .12, .12), TRIMS, ch=.01); leaf_door(s, .78, 2.72, p=(u - .78, .22, LZ), yaw=0); leaf_door(s, .78, 2.72, p=(u + .78, .24, LZ), yaw=118)
    with s.at((T1, yc, 0), 90): D = (Y0 - TY) / 2; wall(s, [(.5 - D, -.3), (D, -.3), (D, H), (.5 - D, H)], [pointed(0, .8, 3.6, 6.0)]); K.courses(s, -D, D, 1.0, H - .3, PLASTER, [(-.6, .6, 3.4, 6.9)], seed=8, h=.68, L=1.5); hood(s, 0, .8, 3.6, 6.0, .14, .08); stained(s, 0, .8, 3.6, 6.0, cols=3, seed=4, trace=False)
    with s.at((xc, Y0, 0), 180): wall(s, [(-HW, EV - .5), (HW, EV - .5), (HW, H), (-HW, H)], t=.4)
    for k in (-1, 1):
        s.box((xc + k * 1.95, TY - .10, .5), (1.2, .30, 1.0), STONE, ch=.03)
        for z_, z, d in ((0, 3.4, .46), (3.4, 7.2, .30)): s.box((xc + k * 2.2, TY - d / 2, (z_ + z) / 2), (.62, d, z - z_), shade(PLASTER, 1.05), ch=.02); s.prism([(-d, z), (0, z), (0, z + .5), (-d, z + .05)], .66, TRIMS, 'x', (xc + k * 2.2, TY, 0))
    # what the door stands open to: the porch under the tower, and beside it the stair to the loft
    s.box((xc, yc, FL - .15), (4.0, 2.7, .3), (.44, .38, .32, 1), ch=0); s.box((xc, yc, 5.75), (4.0, 2.7, .2), (.50, .42, .30, 1), ch=0); [s.box((xc, TY + .5 + .5 * i, 5.58), (4.0, .12, .16), WOODD, ch=0) for i in range(6)]
    s.box((-201.14, yc, 3.1), (.08, 2.7, 5.2), shade(PLASTER, .95), ch=0); s.box((-201.6, 183.9, LZ - .1), (.86, 2.2, .2), (.40, .30, .20, 1), ch=0); [s.box((-201.6, 184.7 + .14 * i, LZ + .10 + .22 * i), (.82, .16, .05), (.42, .31, .20, 1), ch=0) for i in range(8)]
    for k in (-1, 1): leaf_door(s, .97, 2.78, p=(xc + k * .97, TY + .30, FL), yaw=90 + k * 14 if k > 0 else 90 - 14)
    s.panel(pointed(0, 1.9, 3.28, 3.3), lambda a, b: (xc + a, TY + .30, b), .04, GLASS[0], step=9., out=(0, -1, 0), grid=False); s.box((xc, TY + .28, 3.3), (2.0, .14, .12), TRIMS, ch=.01); [s.bar((xc, TY + .27, 3.3), (xc + 1.5 * math.cos(a), TY + .27, 3.3 + 1.5 * math.sin(a)), .05, .05, TRIMS, up=(0, 1, 0)) for a in (1.0, 1.5708, 2.14)]
    s.lathe([(.26, 0), (.26, .05), (.10, .12), (.08, .70), (.24, .84), (.28, .98), (.24, .98), (.20, .88), (0, .86)], TRIMS, 16, c=(-198.55, 185.1, FL))         # the stoup
    # the string course, the bell stage, the stepped spire, the cross
    for z, a in ((7.9, .10), (H - .05, .16)): s.box((xc, yc, z), (5.0 + 2 * a, 3.6 + 2 * a, .20), TRIMS, ch=.03)
    s.box((xc, yc, H + .02), (4.9, 3.5, .2), TRIMS, ch=0); b = 1.72
    for yaw in (0, 90, 180, 270):
        with s.at((xc, yc, 0), yaw):
            with s.at((0, -b, 0)):
                q = b - .28 * (yaw % 180 > 0); wall(s, [(-q, H), (q, H), (q, 14.5), (-q, 14.5)], [[(-.52, 12.9), (.52, 12.9), (.52, 14.1), (-.52, 14.1)]], t=.28); s.box((0, -.05, 12.84), (1.3, .2, .12), TRIMS, ch=.01); s.box((0, -.04, 14.18), (1.3, .16, .14), TRIMS, ch=.01)
                for i in range(4): s.box((-.39 + .26 * i, .10, 13.5), (.04, .04, 1.2), IRON, ch=0)
                s.box((0, .10, 13.5), (1.04, .04, .04), IRON, ch=0)
    s.lathe([(0, .62), (.12, .62), (.16, .52), (.20, .2), (.30, .04), (.34, 0), (.30, 0), (.16, .25), (0, .5)], (.50, .38, .18, 1), 20, c=(xc, yc, 13.15)); s.rod((xc - 1.5, yc, 13.85), (xc + 1.5, yc, 13.85), .06, WOODD, 8); s.box((xc, yc, 14.56), (3.8, 3.8, .16), TRIMS, ch=.03); z = 14.62
    for i, h in enumerate((1.5, 1.2, .8)):
        a = 2.4 - .6 * i; s.box((xc, yc, z + h / 2), (a, a, h), shade(PLASTER, .97), ch=.02); s.box((xc, yc, z + h - .04), (a + .20, a + .20, .13), TRIMS, ch=.03); [s.box((xc + e * a * .5 * math.cos(q), yc + e * a * .5 * math.sin(q), z + h * .48), (.34 if q else .05, .05 if q else .34, h * .5), shade(PLASTER, .72), ch=0) for q in (0, math.pi / 2) for e in (-1, 1)] if i < 2 else None; z += h
    s.lathe([(.66, 0), (.52, .06), (.14, .42), (.12, .5), (0, .5)], TRIMS, 4, c=(xc, yc, z - .0)); s.box((xc, yc, z + .95), (.12, .12, 1.4), IRON, ch=.02); s.box((xc, yc, z + 1.25), (.80, .12, .12), IRON, ch=.02); [s.lump((xc + a, yc, z + 1.25 + b_), .075, IRON, noise=0, n=8, m=6) for a, b_ in ((-.42, 0), (.42, 0), (0, .42))]; s.emit()


def nave(g):
    xc = -200.; s = Shape("StJude_Nave", 40); WT = (.78, .74, .64, 1); OAK = (.34, .21, .12, 1)
    s.box((xc, (Y0 + Y1) / 2, FL - .16), (15.0, 27.0, .32), (.42, .33, .25, 1), ch=0); s.box((xc, 196.3, FL + .008), (1.5, 20.4, .016), (.46, .12, .10, 1), ch=0)
    for k in (-1, 1): s.prism([(k * .05, RG - .55), (k * 7.5, EV - .10), (k * 7.5, EV - .22), (k * .05, RG - .67)], 27.0, (.58, .47, .32, 1), 'y', (xc, (Y0 + Y1) / 2, 0))
    for i in range(7):
        y = Y0 + 2.4 + 3.9 * i; s.box((xc, y, EV - .2), (15.0, .22, .26), OAK, ch=.01); s.box((xc, y, (EV + RG - .7) / 2), (.20, .20, RG - EV - .6), OAK, ch=.01)
        for k in (-1, 1): s.bar((xc + k * 7.4, y, EV - .25), (xc, y, RG - .80), .22, .24, OAK); s.bar((xc + k * 3.6, y, EV - .1), (xc + k * 2.0, y, EV + 2.5), .16, .16, OAK); s.tube([(xc + k * 7.45, y, EV - 2.0), (xc + k * 7.0, y, EV - .9), (xc + k * 5.8, y, EV - .3)], .10, OAK, 6)
    for i in range(3): y = 190.5 + 6.2 * i; s.rod((xc, y, EV - .3), (xc, y, 6.1), .014, IRON, 5); s.lathe([(.05, .55), (.30, .40), (.34, .10), (.24, 0), (.20, 0), (.28, .12), (.26, .36), (0, .5)], (.86, .74, .48, 1), 14, c=(xc, y, 5.6))
    for i in range(13):                                                # the pews
        y = 189.4 + 1.2 * i
        for k in (-1, 1):
            a, b = xc + k * 1.05, xc + k * 6.9; m, L = (a + b) / 2, abs(b - a); s.box((m, y, FL + .44), (L, .40, .04), OAK, ch=.006); s.box((m, y - .22, FL + .68), (L, .035, .46), shade(OAK, 1.08), ch=.006, roll=8); s.box((m, y - .26, FL + .93), (L, .07, .05), shade(OAK, 1.1), ch=.01); s.box((m, y + .05, FL + .22), (L, .03, .40), shade(OAK, .8), ch=0)
            for q in (a, b): s.prism([(-.30, 0), (.24, 0), (.24, .5), (.12, .62), (-.12, .66), (-.22, 1.06), (-.32, 1.06)], .07, shade(OAK, .95), 'x', (q, y, FL))
    s.box((xc, 210.0, FL + .10), (14.9, 7.0, .2), (.50, .42, .33, 1), ch=0); s.box((xc, 210.5, FL + .28), (9.0, 5.6, .18), (.52, .44, .34, 1), ch=0); z = FL + .37
    s.box((xc, 211.2, z + .5), (2.6, .9, 1.0), TRIMS, ch=.02); s.box((xc, 211.2, z + 1.03), (2.9, 1.08, .07), WT, ch=.01); s.box((xc, 210.65, z + .80), (2.7, .02, .46), WT, ch=0); [(s.rod((xc + e, 211.25, z + 1.06), (xc + e, 211.25, z + 1.42), .022, (.62, .48, .20, 1), 8), s.rod((xc + e, 211.25, z + 1.42), (xc + e, 211.25, z + 1.66), .016, WT, 8)) for e in (-1.1, -.8, .8, 1.1)]; s.box((xc, 213.2, z + 1.2), (3.4, .5, 2.4), shade(OAK, 1.1), ch=.02); s.box((xc, 213.1, z + 1.9), (.5, .5, .6), (.64, .50, .22, 1), ch=.02)
    s.box((xc - 3.2, 207.6, z + .55), (.7, .5, 1.1), OAK, ch=.02); s.prism([(-.3, 1.08), (.3, 1.22), (.3, 1.28), (-.3, 1.14)], .8, OAK, 'x', (xc - 3.2, 207.6, z)); [(s.box((xc + e, 207.0, FL + .70), (4.6, .07, .07), OAK, ch=.01), [s.box((xc + e - 2.2 + .4 * i, 207.0, FL + .45), (.05, .05, .5), OAK, ch=0) for i in range(12)]) for e in (-4.9, 4.9)]
    s.emit()


def porch():
    """the portico on its two columns, the steps to the walk, and the stone stair up to the loft door"""
    s = Shape("StJude_Porch", 40); x0, x1, y0, y1 = -203., -197., 179.4, TY; xc = -200.
    s.box((xc, (y0 + y1) / 2, FL / 2 - .15), (6.0, 3.0, FL + .3), STONE, ch=.03); slabs(s, x0 + .1, x1 - .1, y0 + .1, y1, FL + .012, 1.45, 'x', STONE, 3, t=.07)
    for i, (z, w) in enumerate(((.333, 6.0), (.167, 6.7))): s.box((xc, y0 - .25 - .5 * i, z / 2 - .05), (w, .52, z + .1), shade(STONE, 1.05 - .05 * i), ch=.025)
    for k in (-1, 1):
        x, y = xc + k * 2.4, 179.85; s.box((x, y, FL + .07), (.78, .78, .14), TRIMS, ch=.02); s.lathe([(.36, .14), (.38, .20), (.33, .27), (.29, .31), (.285, .5), (.285, 1.6), (.245, 3.45), (.27, 3.48), (.27, 3.53), (.245, 3.56), (.25, 3.64), (.35, 3.76), (0, 3.76)], TRIMS, 22, c=(x, y, FL)); s.box((x, y, FL + 3.83), (.74, .74, .14), TRIMS, ch=.02); s.box((x, TY - .10, FL + 1.95), (.5, .2, 3.9), TRIMS, ch=.02)
    s.box((xc, (y0 + y1) / 2, 4.575), (6.1, 3.1, .35), TRIMS, ch=.02); s.box((xc, (y0 + y1) / 2 - .05, 4.80), (6.4, 3.3, .12), TRIMS, ch=.03); s.box((xc, (y0 + y1) / 2, 5.0), (6.1, 3.0, .30), shade(PLASTER, 1.03), ch=.02); s.box((xc, (y0 + y1) / 2 - .05, 5.18), (6.3, 3.2, .09), TRIMS, ch=.02); [s.box((xc + k * 2.75, y0 + .30, 5.36), (.72, .72, .34), TRIMS, ch=.03) for k in (-1, 1)]
    s.rod((xc, 181., 4.4), (xc, 181., 3.95), .012, IRON, 5)
    with s.at((xc, 181., 3.35)):
        s.lathe([(0, .62), (.03, .60), (.05, .52), (.20, .42), (.20, .40), (0, .40)], IRON, 6); s.lathe([(0, 0), (.12, 0), (.13, .03), (0, .03)], IRON, 6); s.lathe([(0, .06), (.05, .06), (.05, .26), (.02, .32), (0, .32)], (.94, .80, .48, 1), 8)
        for i in range(6): a = 6.2832 * i / 6; s.rod((.12 * math.cos(a), .12 * math.sin(a), .02), (.19 * math.cos(a), .19 * math.sin(a), .41), .010, IRON, 4)
    for k in (-1, 1):                                                  # an iron rail beside the front steps, a fern in a pot by each column
        x = xc + k * 1.35; s.tube([(x, 181.0, FL), (x, 181.0, FL + .9), (x, y0 + .1, FL + .9), (x, y0 - .85, .92), (x, y0 - .85, 0)], .022, IRON, 7); [s.rod((x, q, a), (x, q, a + .9 - .02), .011, IRON, 5) for q, a in ((180.6, FL), (180.2, FL), (179.8, FL), (179.15, .33), (178.75, .15))]
        px, py = xc + k * 1.95, 181.75; s.lathe([(.17, 0), (.20, .05), (.29, .40), (.31, .44), (.27, .46), (0, .42)], (.58, .34, .22, 1), 16, c=(px, py, FL))
        for i in range(22): a = 2.4 * i; r = .22 + .30 * ((i * 5) % 7) / 7; s.tube([(px, py, FL + .42), (px + r * .6 * math.cos(a), py + r * .6 * math.sin(a), FL + .95 - r * .2), (px + r * 1.35 * math.cos(a), py + r * 1.35 * math.sin(a), FL + .62)], (.02, .055, .006), shade((.24, .36, .15, 1), .85 + .05 * (i % 7)), 4)
    s.emit()
    s = Shape("StJude_Loft_Stair", 40); a, b = -204.6, -203.06; LZ, yt, yb, n = 2.3, 182.72, 179.72, 10; m = (a + b) / 2
    s.box(((a + T0) / 2, (yt + 185.0) / 2, LZ / 2 - .15), (T0 - a, 185.0 - yt, LZ + .3), STONE, ch=.03)
    for i in range(n): z = LZ * (n - i) / (n + 1); y = yt - (yt - yb) * (i + .5) / n; s.box((m, y - .01, z / 2 - .1), (b - a - .02, (yt - yb) / n + .03, z + .2), shade(STONE, 1.06 if i % 2 else .98), ch=.015)
    with s.at((a, (yt + 185.0) / 2, 0), -90): K.courses(s, -(185.0 - yt) / 2, (185.0 - yt) / 2, .05, LZ - .05, STONE, seed=3, h=.45, L=1.0)
    s.box((a - .02 + (T0 - a) / 2, (yt + 185.) / 2, LZ + .03), (T0 - a + .06, 185. - yt + .06, .07), TRIMS, ch=.02)
    for x in (a + .07, b - .07):
        top = [(x, yt - .06, LZ + .95), (x, yb + .05, .98)]; s.tube(([(a + .07, 184.9, LZ), (a + .07, 184.9, LZ + .95)] if x < m else [(x, yt - .06, LZ)]) + top + [(x, yb + .05, 0)], .024, IRON, 7); N = 17
        for i in range(1, N): t = i / N; y = lerp(yt - .06, yb + .05, t); z = LZ * (n - int((yt - y) / (yt - yb) * n)) / (n + 1); s.rod((x, y, max(0, z)), (x, y, lerp(LZ + .95, .98, t)), .010, IRON, 4)
    [s.rod((a + .07, yt + .18 * i, LZ), (a + .07, yt + .18 * i, LZ + .95), .010, IRON, 4) for i in range(1, 13)]; s.emit()


def rectory():
    x0, x1, y0, y1 = -221., -213., 192., 200.; H = 3.45; rnd = random.Random(5); S = O.Shape(O._house_frame(-217, 196, 0, '-Y')); D4 = ((0, 4.), (1, 4.), (2, 4.), (3, 4.)); CT = (.58, .52, .42, 1)
    F = [S.sub(lambda q: (q[0], 4 + q[1], q[2])), S.sub(lambda q: (-q[0], -4 - q[1], q[2])), S.sub(lambda q: (-4 - q[1], q[0], q[2])), S.sub(lambda q: (4 + q[1], -q[0], q[2]))]; W = [[(-2.48, 1.25, 1.27, .95), (2.3, 1.25, 1.1, .95)], [(-2., 1.3, 1.1, 1.), (1.8, 1.3, 1.1, 1.)], [(-1.8, 1.3, 1.1, 1.), (1.9, 1.3, 1.1, 1.)], [(1.9, 1.3, 1.1, 1.)]]; dr = (.0, .12, 1.0, 2.1)
    for i, f in enumerate(F): hs = W[i] + ([dr] if i == 0 else []); O._wall(f, -4, 4, -.3, H, hs, 'stone', PLASTER, 2, rnd); [O._window(f, *q, rnd=rnd, detail=2, trim=TRIMS, lit=i == 0 and q[0] < 0) for q in hs if q is not dr]
    O._door(F[0], *dr[:1], dr[1], dr[2], dr[3], WOODD, 2); F[0].box(-.75, .75, 0, .9, -.2, .11, STONE); S.emit("Rectory_Walls")
    s = Shape("Rectory_Stone", 40)
    for i, (x, y, yaw) in enumerate(((-217, y0, 0), (-217, y1, 180), (x0, 196, -90), (x1, 196, 90))):
        with s.at((x, y, 0), yaw): hs = [(a - w / 2 - .14, a + w / 2 + .14, b - .1, b + h + .12) for a, b, w, h in W[i] + ([dr] if i == 0 else [])]; K.courses(s, -4, 4, .0, .95, STONE, hs, h=.32, L=.7, seed=i, proud=.05, skip=.1); K.courses(s, -4, 4, .97, H - .1, PLASTER, hs, h=.62, L=1.3, seed=i + 5)
    s.box((-217, 196, H + .06), (8.3, 8.3, .18), TRIMS, ch=.03); s.box((-217, 196, H + .22), (8.7, 8.7, .16), TRIMS, ch=.03); r = random.Random(4); n = 14
    for i in range(n):
        for j in range(9): w, d = 8.8 / 9, 8.8 / n; s.box((-221.4 + w * (j + .5), 191.6 + d * (i + .5), H + .33 + .012 * ((i + j) % 2)), (w - .015, d - .01, .07), shade(SLATE, r.uniform(.85, 1.15)), ch=0)
    s.box((-215, 198, H + .9), (.8, .6, 1.3), shade(STONE, .9), ch=.02); s.box((-215, 198, H + 1.6), (.95, .75, .12), TRIMS, ch=.02); s.emit()


def grounds(z):
    """what stands on the church's own lawn. z(x, y): the ground"""
    g = random.Random(9); s = Shape("StJude_Table", 40); a = -6.; WH = (.90, .88, .82, 1)
    with s.at((-206.05, 183.55, z(-206, 183.5)), -32):                 # the lemonade table under its white cloth
        L, D, H = 2.5, .78, .76; s.box((0, 0, H - .02), (L, D, .04), WH, ch=0)
        for yaw, l, o in ((0, L, D / 2), (180, L, D / 2), (90, D, L / 2), (-90, D, L / 2)):
            with s.at((0, 0, 0), yaw): n = int(l / .16) * 2; pts = [(-l / 2 + l * i / n, -o - (.045 if i % 2 else .0)) for i in range(n + 1)]; s.add([(x, y, H) for x, y in [(p[0], -o) for p in pts]] + [(x, y - .03, .07 + .02 * (i % 3)) for i, (x, y) in enumerate(pts)], [[i, n + 1 + i, n + 2 + i, i + 1] for i in range(n)], [shade(WH, 1. if i % 2 else .88) for i in range(n)], closed=False)
        s.lathe([(0, 0), (.10, 0), (.115, .03), (.115, .24), (.09, .28), (.09, .30), (.10, .31), (.08, .31), (.08, .28), (.10, .23), (0, .22)], (.86, .80, .44, 1), 18, c=(-.35, .05, H)); s.tube([(-.24, .05, H + .25), (-.14, .05, H + .2), (-.16, .05, H + .08), (-.24, .05, H + .06)], .012, (.86, .84, .76, 1), 6); s.lathe([(0, 0), (.13, 0), (.14, .36), (.12, .38), (0, .38)], (.62, .58, .48, 1), 16, c=(.55, .12, H)); s.rod((.55, -.02, H + .06), (.55, -.08, H + .06), .016, (.3, .3, .3, 1), 6)
        for i in range(9): s.lathe([(0, 0), (.026, 0), (.034, .09), (.030, .09), (0, .06)], (.90, .86, .72, 1), 10, c=(-.05 + .09 * (i % 5), -.18 + .10 * (i // 5), H))
        s.lathe([(0, 0), (.14, 0), (.15, .05), (.12, .05), (0, .02)], (.40, .28, .16, 1), 14, c=(-.85, .0, H)); [s.lump((-.85 + .06 * math.cos(2.1 * i), .06 * math.sin(2.1 * i), H + .07 + .03 * (i == 3)), .038, (.84, .74, .16, 1), noise=.05, seed=i, n=10, m=7) for i in range(4)]
        for k in (-1, 1): s.lathe([(0, 0), (.06, 0), (.08, .12), (.05, .18), (.06, .20), (0, .17)], (.52, .58, .58, 1), 12, c=(k * 1.05, .15, H)); [leafy(s, (k * 1.05 + .09 * math.cos(2.1 * i), .15 + .09 * math.sin(2.1 * i), H + .30), .09, (.86, .84, .78, 1) if i < 2 else (.26, .38, .16, 1), i, n=4, sprigs=2) for i in range(3)]
    s.emit()
    s = Shape("StJude_Sign", 40); x0, x1, y = -206.85, -204.95, 178.08; zg = z(-206, 178.1); DK = (.16, .12, .09, 1)
    for x in (x0, x1): s.box((x, y, zg + .72), (.11, .11, 1.64), DK, ch=.01); s.prism([(-.08, 0), (.08, 0), (0, .09)], .16, DK, 'y', (x, y, zg + 1.54))
    for k in (-1, 1): s.box(((x0 + x1) / 2, y + k * .018, zg + .98), (x1 - x0 - .1, .03, .84), (.44, .33, .22, 1), ch=.005); [s.box(((x0 + x1) / 2, y + k * .036, zg + .98 + e), (x1 - x0 - .1, .012, .05), DK, ch=0) for e in (-.42, .42)]
    s.emit()
    s = Shape("StJude_Pillar", 40); x, y = -213., 180.9; zg = z(x, y); s.box((x, y, zg + .18), (.82, .82, .44), STONE, ch=.03); s.box((x, y, zg + .44), (.66, .66, .12), TRIMS, ch=.03); s.box((x, y, zg + 2.15), (.50, .50, 3.4), TRIMS, ch=.035); s.box((x, y, zg + 3.86), (.66, .66, .12), TRIMS, ch=.03); s.box((x, y, zg + 3.98), (.80, .80, .14), TRIMS, ch=.03); s.lathe([(.44, 0), (0, .26)], TRIMS, 4, c=(x, y, zg + 4.05)); s.emit()
    s = Shape("StJude_Iron_Fence", 40); [K.iron_fence(s, p, q, z(*p) - .02) for p, q in (((-212.9, 191.9), (-212.9, 187.4)), ((-212.9, 187.4), (-208.9, 187.4)), ((-191.8, 187.4), (-186.9, 187.4)), ((-186.9, 187.4), (-186.9, 216.)), ((-223.2, 192.2), (-223.2, 216.)), ((-223.2, 216.), (-186.9, 216.)), ((-221.1, 192.2), (-223.2, 192.2)))]; s.emit()
    s = Shape("StJude_Path", 40); slabs(s, -217.85, -216.25, 177.46, 191.2, lambda x, y: .185 if y > 178 else .15, 1.5, 'y', K.WALK, 2); slabs(s, -216.23, -204.9, 181.7, 183.0, .185, 1.5, 'x', K.WALK, 3); slabs(s, -203.5, -196.5, 177.46, 178.42, .155, 1.75, 'x', K.WALK, 4); s.emit()
    s = Shape("StJude_Beds", 60); WF = (.88, .86, .80, 1)
    for i, (x, y, r, h, f) in enumerate(((-214.6, 184.2, .7, .8, WF), (-213.5, 184.5, .75, .85, WF), (-212.4, 184.9, .7, .75, WF), (-211.6, 185.3, .6, .7, None), (-214.3, 179.3, .75, .95, None), (-213.2, 179.5, .8, 1.0, None), (-212., 179.4, .8, 1.05, None), (-210.9, 179.3, .7, .9, None), (-214.1, 181.9 - .9, .6, .7, None), (-220.3, 190.9, .75, 1.1, None), (-219.2, 190.7, .7, .9, WF), (-218.5, 190.5, .5, .6, None), (-215.4, 190.9, .8, 1.35, None), (-214.2, 190.9, .85, 1.5, None), (-213.3, 190.5, .6, .9, None), (-222., 193.5, .8, 1.2, None), (-222.1, 196., .7, 1.0, None), (-208.9, 188.4, .6, .9, None), (-209., 190.6, .6, 1.1, WF), (-209., 194., .6, .9, None), (-209., 199.5, .7, 1.2, None), (-209.1, 206.5, .8, 1.3, None),
                                          (-191., 188.5, .6, .9, WF), (-191., 193.8, .7, 1.1, None), (-191., 200.5, .7, 1.0, None), (-191., 207., .8, 1.3, WF), (-194., 184.9, .7, .9, WF), (-195.2, 184.9, .7, 1.0, None), (-196.3, 181.6, .55, .9, None), (-196.2, 180.3, .55, .8, WF), (-205.7, 185.3, .4, .7, WF), (-206.8, 185.2, .55, .9, None))): K.bush(s, x, y, z(x, y) - .03, r, h, seed=i, flowers=f)
    s.emit()
    s = Shape("StJude_Small_Things", 40); x, y = -194.7, 178.3; zg = z(x, y); s.lathe([(0, 0), (.24, 0), (.24, .05), (.27, .80), (.29, .82), (.29, .86), (.25, .86), (.25, .7), (0, .7)], (.18, .22, .20, 1), 18, c=(x, y, zg)); [s.box((x + .262 * math.cos(a), y + .262 * math.sin(a), zg + .44), (.02, .05, .66), (.24, .29, .26, 1), yaw=math.degrees(a), ch=0) for a in [6.2832 * i / 14 for i in range(14)]]
    K.park_bench(s, -189.2, 183.6, z(-189, 183.6), 90, seed=2, missing=None); G.garden_chair(s, -207.6, 185.1, -60, z(-207, 185)); O.make_hydrant("Hydrant", -188.2, 176.2, -90., z0=.14); s.emit()
    # the trees: the great oak behind the rectory, drawn up on a longer trunk; the young tree on the lawn; two more on the far side
    import bpy
    wd, lv = Shape("Great_Oak_Wood", 60), Shape("Great_Oak_Leaves", 60); ox, oy, h, UP = -214.3, 203.6, 17.5, 3.6; tips = great_tree(wd, lv, ox, oy, .1, h=h, spread=15., r=1.18, seed=12, bark=(.30, .23, .17, 1), leaf=K.LEAVES, gold=.04); fork = h * .24; up = lambda q: UP * smooth(.8, fork, q)
    for q in (wd, lv): q.v = [(a, b, c + up(c)) for a, b, c in q.v]
    K.prune(wd).emit(); K.prune(lv).emit(); m = Shape("Great_Oak_Moss", 60); k = 0
    for p, d, lev in tips:
        q = math.hypot(p[0] - ox, p[1] - oy)
        for i in range(2 if q > 7 else 1):
            a = g.uniform(0, 6.28); r = g.uniform(.2, 1.3); _moss(m, p[0] + r * math.cos(a), p[1] + r * math.sin(a), p[2] + up(p[2]) - .55, g.uniform(1.0, 3.2), g.uniform(.10, .17), k, K.MOSS); k += 1
    K.prune(m).emit()
    K.small_tree("Lawn_Tree", -210.4, 186.2, z(-210.4, 186.2), h=8.6, spread=3.6, r=.19, seed=4, detail=2)
    K.live_oak("East_Oak", -187.6, 191.5, .1, h=12.5, spread=8.2, r=.62, seed=21, detail=2)
    K.live_oak("Back_Oak_0", -193., 224., .1, h=14., spread=10., r=.75, seed=22, detail=1); K.live_oak("Back_Oak_1", -207., 231., .1, h=13., spread=10., r=.7, seed=23, detail=1); K.live_oak("West_Oak", -226.8, 207., .1, h=11., spread=6.8, r=.5, seed=24, detail=1); K.small_tree("West_Tree", -224.4, 189.5, .12, h=6.6, spread=2.8, r=.15, seed=7, detail=2); K.small_tree("Church_Cypress", -195.4, 217.6, .12, h=7., spread=2.2, r=.14, seed=8, detail=1)


def streets():
    """the town round the church: the crossing, four blocks at hand, the next ones behind them, a wood round it all"""
    g = random.Random(17); B, KW, KR, KB = [], K.WALLS, K.ROOFS, K.BRICK; T = K.Town("Town", -560., 210., -200., 540.)
    xs = [(-560., -348.5), (-341.5, -265.5), (-258.5, -184.), (-176., -95.5), (-88.5, -7.5), (-.5, 210.)]; ys = [(-200., 6.5), (13.5, 86.5), (93.5, 168.), (175., 258.5), (265.5, 341.5), (348.5, 540.)]
    near = {}
    near[2, 3] = T.block("Church_Block", *xs[2], *ys[3], detail=1, seed=3, cell=1.5, lots={'S': [dict(at=-243.5, back=8.8, hip=True, wall=KW[2], fence='picket', car='L', width=21, detail=2)], 'N': [dict(at=a, wall=KW[i], roof=KR[i % 4], fence=('picket', None, 'hedge', 'mesh')[i], car='LRLR'[i], house=('cottage', 'bungalow')[i % 2], width=18) for i, a in enumerate((-247., -228.5, -210., -192.5))], 'W': [dict(at=229., wall=KW[4], car='R', width=18)]})
    near[2, 2] = T.block("South_Block", *xs[2], *ys[2], detail=2, seed=4, cell=2., lots={'N': [dict(at=-195., back=10., wall=KW[0], roof=KR[2], turned=True, fence='picket', car='L', width=19.), dict(at=-214.5, back=11., wall=KW[3], roof=KR[0], hip=True, fence='picket', car='L', width=18., shut=(.20, .22, .30, 1)), dict(at=-232.5, back=9.5, wall=KW[1], fence='hedge', house='bungalow', kind='gable', car='R', width=16., detail=2), dict(at=-248.5, back=10., wall=KW[5], roof=KR[1], fence='mesh', car='L', w=9., width=14.)],
                                                                                             'E': [dict(at=139., wall=KW[6], roof=KR[1], car='R', fence='picket', width=17), dict(at=119., house='bungalow', wall=KW[2], car='L', width=17)], 'S': [dict(at=a, wall=KW[(i * 3) % 7], roof=KR[i % 4], car='LR'[i % 2], house=('bungalow', 'cottage')[i % 2], detail=1, width=18) for i, a in enumerate((-246., -228., -210., -193.))], 'W': [dict(at=130., wall=KW[3], car='L', detail=1, width=17)]})
    near[3, 3] = T.block("East_Block", *xs[3], *ys[3], detail=2, seed=5, cell=2.6, lots={'S': [dict(at=-165.5, back=9.5, wall=KW[3], roof=KR[2], fence='iron', car=None, turned=True, width=15.), dict(at=-149.6, house='shop', back=2.62, w=10., stories=2, col=KB[0], step=1), dict(at=-139.5, house='shop', back=2.62, w=9.8, col=KB[3], canopy=True, step=2), dict(at=-129., house='shop', back=2.62, w=11., stories=2, col=KB[2], awning=(.46, .20, .15, 1)), dict(at=-118.4, house='shop', back=2.62, w=9.8, col=KB[1], step=1, awning=(.50, .42, .26, 1)), dict(at=-106., house='shop', back=2.62, w=14., col=KB[0], stories=1, detail=1)],
                                                                                            'W': [dict(at=204., wall=KW[5], roof=KR[1], car='R', fence='picket', width=17), dict(at=222., house='bungalow', wall=KW[1], car='L', fence=None, width=16), dict(at=241., wall=KW[0], car='R', width=17, detail=1)], 'N': [dict(at=a, house=('bungalow', 'cottage')[i % 2], wall=KW[(i * 2) % 7], car='LR'[i % 2], detail=1, width=18) for i, a in enumerate((-162., -143., -124., -106.))]})
    near[3, 2] = T.block("Shop_Block", *xs[3], *ys[2], detail=2, seed=6, cell=2.6, lots={'W': [dict(at=160.1, house='shop', back=4., w=10.2, d=14., stories=2, col=KB[0], step=0, awning=(.34, .38, .38, 1), side_bays=4), dict(at=148.9, house='shop', back=4., w=11., col=KB[1], canopy=True, step=1), dict(at=138., house='shop', back=4., w=9.6, col=KB[3], step=2, awning=(.24, .34, .28, 1)), dict(at=120., wall=KW[4], car='R', fence='picket', width=17), dict(at=103., house='bungalow', wall=KW[6], car='L', width=15)],
                                                                                            'N': [dict(at=-151.6, house='shop', back=2.62, w=10.4, d=13., stories=2, col=KB[2], step=2, awning=(.46, .20, .15, 1)), dict(at=-141.2, house='shop', back=2.62, w=9.6, col=KB[3]), dict(at=-131., house='shop', back=2.62, w=10., stories=2, col=KB[1], canopy=True), dict(at=-119.9, house='shop', back=2.62, w=11.4, col=KB[0], step=1, detail=1), dict(at=-107.5, house='shop', back=2.62, w=12., stories=2, col=KB[2], detail=1)], 'S': [dict(at=a, house=('bungalow', 'cottage')[i % 2], wall=KW[(i * 2 + 1) % 7], car='LR'[i % 2], detail=1, width=18) for i, a in enumerate((-162., -143., -124., -106.))]})
    def ring(i, j, det):
        (a, b), (c, d) = xs[i], ys[j]; L = {}; n = 0
        for k, p, q in (('S', a, b), ('N', a, b), ('W', c, d), ('E', c, d)):
            if (k == 'S' and j == 0) or (k == 'N' and j == 5) or (k == 'W' and i == 0) or (k == 'E' and i == 5): continue
            if i in (0, 5) and k in 'SN': p, q = (q - 85, q) if i == 0 else (p, p + 85)
            if j in (0, 5) and k in 'WE': p, q = (q - 85, q) if j == 0 else (p, p + 85)
            if k in 'WE': p += 22; q -= 22
            m = int((q - p) / (19. if det else 21.)); shops = j in (2, 3) and i >= 4 and k == ('N' if j == 2 else 'S')
            for e in range(m):
                u = p + (q - p) * (e + .5) / m; n += 1
                if g.random() < (.0 if det else .12): continue
                L.setdefault(k, []).append(dict(at=u, house='shop', back=2.62, w=g.uniform(9, 14), stories=g.choice((1, 2)), col=g.choice(KB), detail=0, step=g.choice((0, 1, 2))) if shops else dict(at=u, house=g.choice(('cottage', 'bungalow', 'bungalow')), wall=g.choice(KW), roof=g.choice(KR), car=g.choice('LR'), hip=False, detail=det, back=g.uniform(8.5, 11.), width=18) | ({}))
        return L
    for i in range(6):
        for j in range(6):
            if (i, j) in near: continue
            mx, my = (max(xs[i][0], min(-195, xs[i][1])) + 195, max(ys[j][0], min(175, ys[j][1])) - 175); L = ring(i, j, 0)
            for ls in L.values():
                for q in ls: q.pop('hip', None) if q['house'] != 'cottage' else None
            T.block(f"Block_{i}{j}", *xs[i], *ys[j], detail=0, seed=i * 10 + j + 7, cell=14., lots=L)
    c = g.uniform
    T.build(lines=[((-341, 171.5), (-187.5, 171.5)), ((-172.5, 171.5), (-95, 171.5)), ((-89, 171.5), (-8, 171.5)), ((-180, 265), (-180, 179)), ((-180, 164), (-180, 94)), ((-180, 86), (-180, 14)), ((-180, 269), (-180, 341))], cracks=[(c(-250, -120), c(168.8, 174.2), c(-.3, .3), c(4, 11)) for _ in range(16)] + [(c(-183, -177), c(120, 240), 1.57 + c(-.3, .3), c(4, 9)) for _ in range(9)])
    return near


def round_about(near):
    g = random.Random(29); z = near[2, 2].z
    # trees of the blocks at hand
    K.live_oak("South_Oak", -204.6, 153., .1, h=13., spread=9.2, r=.85, seed=31, detail=2); K.live_oak("South_Oak_1", -223.6, 156.5, .1, h=11.5, spread=7.6, r=.6, seed=32, detail=1); K.live_oak("South_Oak_2", -186.9 - 1.5, 127.5, .1, h=12, spread=7.6, r=.6, seed=33, detail=1); K.small_tree("South_Tree", -188.6, 161.4, .12, h=5.4, spread=2.3, r=.12, seed=34, detail=2); K.small_tree("South_Tree_1", -241.3, 160.2, .12, h=5., spread=2., seed=35, detail=1)
    K.live_oak("East_Oak_1", -174. + 2.2, 191.5 + 3.5, .1, h=14., spread=6.8, r=.6, seed=36, detail=1); K.small_tree("East_Tree", -158.2, 180.6, .12, h=6.4, spread=2.5, r=.14, seed=37, detail=2); K.live_oak("East_Oak_2", -152., 205., .1, h=14., spread=9., r=.7, seed=38, detail=1); K.live_oak("East_Oak_3", -128., 212., .1, h=13., spread=9., seed=39, detail=1); K.live_oak("Shop_Oak", -150., 133., .1, h=13., spread=9., seed=40, detail=1); K.live_oak("Shop_Oak_1", -122., 128., .1, h=12., spread=8.5, seed=41, detail=1)
    for i, (x, y, h) in enumerate(((-232., 135., 12), (-212., 131., 11), (-248., 122., 12), (-238., 236., 12), (-250., 206., 12), (-224., 240., 13), (-194., 241.5, 11), (-160., 232., 12), (-112., 232., 12), (-106., 140., 11), (-165., 112., 11), (-188.5, 103., 10))): K.live_oak(f"Yard_Oak_{i}", x, y, .1, h=h, spread=h * .66, r=.5, seed=50 + i, detail=1 if i < 7 else 0)
    for i, (x, y, f) in enumerate(((-205., 139.5, '+Y'), (-226.5, 141., '-X'), (-246., 136., '+Y'), (-235., 246. - 9, '-Y'), (-217., 243. - 4, '-Y'), (-163., 212., '-X'), (-158., 128., '-X'))): K.shed(f"Yard_Shed_{i}", x, y, f, seed=i, z0=.14, col=(K.WALLS + ((.50, .42, .32, 1),))[(i * 3) % 8])
    s, M, F = Shape("Far_Oaks_Wood", 60), Shape("Far_Oaks_Moss", 60), 0
    for i in range(150):                                               # single trees of the next blocks
        a, r = g.uniform(0, 6.283), g.uniform(105, 310); x, y = -195 + r * math.cos(a), 175 + r * math.sin(a); on = lambda v, L: any(abs(v - c) < 7. for c in L)
        if on(x, (-345, -262, -180, -92, -4)) or on(y, (10, 90, 171.5, 262, 345)) or x > 160 or not -560 < x: continue
        K.live_oak(f"Far_Oak_{F}", x, y, .1, h=g.uniform(9, 14), spread=g.uniform(6, 9), r=.45, seed=100 + i, detail=0); F += 1
    w = Shape("Far_Wood", 60); GR = ((.24, .31, .18, 1), (.28, .34, .20, 1), (.22, .29, .18, 1)); P = [(-195 + 345 * math.cos(a), 175 + 330 * math.sin(a)) for a in [6.2832 * i / 20 for i in range(20)]]
    for i in range(20):
        p, q = P[i], P[(i + 1) % 20]; wood_edge(w, q, p, h=15., deep=14., seed=i, cols=GR, fine=False, gap=1.5)
    w.emit(); G.water_tower("Water_Tower", 34., 154., 0., R=4.6); K.unletter("Water_Tower")
    # cars: the long black one at the kerb, one before it, one behind, a few down the street
    K.limousine("Long_Black_Car", (-206.3, 173.82, 0.), 0.); car("Dark_Car_Corner", (-189.72, 173.95, 0.), 0., col=(.10, .07, .07, 1), kind='old'); car("Dark_Car_West", (-223.55, 173.86, 0.), 0., col=(.05, .05, .06, 1), kind='old')
    from _props.deep_car import make_deep_car
    for i, (x, y, c, k, al) in enumerate(((-240., 169.2, (.40, .44, .42, 1), 'sedan', '-X'), (-158., 173.8, (.44, .40, .32, 1), 'sedan', 'X'), (-136., 173.8, (.30, .14, .11, 1), 'pickup', 'X'), (-146., 169.2, (.20, .26, .30, 1), 'sedan', '-X'), (-118., 169.2, (.60, .58, .52, 1), 'suv', '-X'), (-177.1, 142., (.42, .30, .18, 1), 'sedan', 'Y'), (-182.9, 214., (.24, .30, .26, 1), 'sedan', '-Y'), (-70., 173.8, (.34, .36, .40, 1), 'sedan', 'X'))): make_deep_car(f"Street_Car_{i}", x, y, 4.7, c, kind=k, along=al, z0=0.)
    for i, (b, k) in enumerate(((near[2, 2], 'N'), (near[2, 2], 'E'), (near[3, 3], 'W'), (near[2, 3], 'N'))):
        for j, q in enumerate(b.lots[k]):
            if 'parked' in q and (i + j) % 2 == 0: x, y = q['parked']; make_deep_car(f"Drive_Car_{i}{j}", x, y, 4.6, ((.30, .32, .36, 1), (.46, .16, .12, 1), (.58, .55, .48, 1))[(i + j) % 3], kind=('sedan', 'pickup', 'sedan')[j % 3], along='Y' if k in 'NS' else 'X', z0=.19)
    # poles along the south walk, a goose-neck lamp, the wires, poles on the cross street
    s = Shape("Poles", 40); L = []
    for i, x in enumerate((-300., -270.5, -237., -195.4, -170.6, -138., -101., -66., -32., 2.)): L.append(G.pole(s, x, 164.3 if -184 > x > -258 else 164.3, h=8.9, z=.1, along='x', can=i in (2, 4), seed=i))
    for a, b in zip(L, L[1:]): [G.wire(s, p, q, sag=.5, r=.016, n=8) for p, q in zip(a, b)]
    N = [G.pole(s, -174.6, y, h=9., z=.1, along='y', seed=40 + i) for i, y in enumerate((94. + 1, 130., 182., 218., 255.))]
    for a, b in zip(N, N[1:]): [G.wire(s, p, q, sag=.5, r=.016, n=8) for p, q in zip(a, b)]
    for x, y, d, h in ((-201.3, 164.25, 1, 9.2), (-187.2, 176.9 + .45, -1, 7.5), (-150., 164.9, 1, 8.), (-236., 177.3, -1, 8.), (-120., 177.9, -1, 8.)):
        s.rod((x, y, -.2), (x, y, h), .12, (.28, .22, .17, 1), 10, r2=.085); s.tube([(x, y, h - .7), (x, y + d * .5, h - .35), (x, y + d * 1.5, h - .3), (x, y + d * 1.95, h - .5), (x, y + d * 2.0, h - .75)], .028, IRON, 8); s.lathe([(0, .30), (.05, .28), (.07, .18), (.24, .04), (.26, 0), (.20, 0), (.06, .14), (0, .14)], (.30, .34, .32, 1), 16, c=(x, y + d * 2.0, h - 1.05)); s.lump((x, y + d * 2., h - 1.0), .075, (.96, .88, .62, 1), noise=0, n=10, m=7)
    s.emit(); r = Shape("Street_Signs", 40); G.road_sign(r, -186.9, 165.3, 'plate', 90., z=.12); G.road_sign(r, -173.2, 177.8, 'plate', -90., z=.12); r.emit()


def inside_church(x, y, z):
    if T0 - .1 < x < T1 + .1 and TY - .1 < y < Y0 + .1 and z < 14: return True
    return X0 - .1 < x < X1 + .1 and Y0 - .1 < y < Y1 + .1 and z < EV + (RG - EV) * (1 - abs(x + 200) / 8) + .25 or -221.2 < x < -212.8 and 191.8 < y < 200.2 and z < 3.9


def main():
    K.VOID[:] = [inside_church]; clear_scene(); near = streets(); church(); porch(); rectory(); grounds(near[2, 3].z); round_about(near); out("st_jude_sunday", gamma=.66)


if __name__ == "__main__": main()
