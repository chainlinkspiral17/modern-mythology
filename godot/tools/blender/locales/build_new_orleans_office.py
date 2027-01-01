"""Vol 5 · Antonio's office above what will be Ember & Ash: the Marigny, New Orleans. Draft 5 (2027-01-01): every part of it solid.

Used by vol5_ch5_hierophant § III, vol5_ch7_chariot and vol5_ch20_judgement. What their text says of the place:
"climbing the rusted iron stair to the cramped office above what would, eventually, be Ember & Ash"; "The office was twelve feet by ten. He
could pace it in eight strides. ... The carpet under the route showed the path"; "the window air-conditioning unit Jimmy had installed";
"dropped the rolled architectural plans, picked up the half-empty bottle of bourbon from the file cabinet"; "He put the phone face-down on
the desk"; "The warehouse below the office: exposed brick scarred with generations of graffiti prayers and curses. Towering ceilings lost in
shadow. The floor littered with salvaged materials"; "a section of reclaimed cypress beam ... not going up straight"; "He stood at the small
leaded window of the office and looked out at the neighborhood ... ancient oaks dripping Spanish moss ... Wrought iron balconies rusting into
lacework"; "Across the street, an older man ... was leaning against a streetlight, smoking. He wore a charcoal suit"; "the dark sedan he had
parked carefully in the shadow of the dumpster".

The room keeps draft 4's measures (12 x 10 ft, x -1.73..1.73, y .10..2.95, ceiling 2.75) and the names its shots look for (Cell_Phone,
Bourbon_Bottle, Chipped_Glass, Plans_Roll_0/1, AC_Unit, Leaded_Window_*, Front_Door, Back_Door, Jimmy_Coffee_*, Cypress_Beam, WH_*,
File_Cabinet, Hard_Hat, Pacing_Carpet, Out_Streetlight_*, Out_Charcoal_Suit_Man, Out_Sedan, Out_Dumpster). Round it, all of it built:
  south  a street of the Marigny a storey down: galleried houses, shotguns, a corner shop, oaks with moss, both ways to a far wood;
  west   the front door's glass, the iron stair down into a yard behind a spear fence;
  east   the back door standing open on a landing, the back stair, a store room with its own window;
  north  through the lookout the whole warehouse, its windows and its back door on a yard with the next street behind it.
Blender metres, y north, z 0 the office floor; the ground is at -3.6. The man by the lamp is a stand-in for the shots: the plan leaves him out
of the paintings. No lettering anywhere. Plan: v5_new_orleans_office.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
for _p in (_BT, os.path.dirname(os.path.abspath(__file__))):
    if _p not in sys.path: sys.path.insert(0, _p)
import bpy
from _props.geometry import clear_scene
from _props.stage_kit import out
from _props.deep_works import Shape, shade, lerp
from _props import deep_backrooms as B, deep_den as D, deep_gallatin as G, deep_graustark as K, deep_in as I, deep_out as O, deep_wreck as W, deep_works as WK
from _props.deep_desert import noise, smooth

Z = -3.6                                                  # the street and the warehouse floor
CEIL, TOP = 2.75, 5.6
YARD = Z + .13                                            # the yard beside the building, level with the walk
XW, XE, YS, YN = -1.73, 1.73, .10, 2.95                   # the room's faces
AC, LEAD, LOOK, DW, DE = -.90, .85, -.35, .75, 2.35       # the middles of its openings
DESK, DT = (.05, 2.05), .785

PLASTER, MORTAR = (.74, .64, .48, 1), (.52, .45, .38, 1)
BRICKS = ((.56, .29, .20, 1), (.50, .25, .18, 1), (.62, .36, .25, 1), (.44, .24, .19, 1), (.60, .42, .32, 1))
WOOD, WOODD, PALE = (.40, .27, .17, 1), (.25, .16, .10, 1), (.62, .48, .32, 1)
IRON, RUST, BRASS = (.12, .12, .13, 1), (.36, .19, .11, 1), (.74, .56, .26, 1)
PAPER, BLUE = (.90, .87, .79, 1), (.60, .70, .82, 1)
GLASS = (.80, .84, .82, .10)
STEEL = (.55, .56, .56, 1)


# ── walls ──────────────────────────────────────────────────────────
def skin(s, u0, u1, z0, z1, holes, bare, col=PLASTER, t=.016, cell=.05, seed=0):
    """plaster on a wall frame (the room toward -y): a coat `t` thick with ragged holes (u, z, ru, rz) where it has come off, and the bricks
    in them, each one standing out of the mortar by its own few millimetres"""
    def cuts(a, b, E):
        E = sorted({a, b} | {e for e in E if a < e < b}); L = []
        for p, q in zip(E, E[1:]): n = max(1, round((q - p) / cell)); L += [p + (q - p) * i / n for i in range(n)]
        return L + [b]
    X, Y = cuts(u0, u1, [e for h in holes for e in h[:2]]), cuts(z0, z1, [e for h in holes for e in h[2:]])
    inhole = lambda u, z: any(h[0] < u < h[1] and h[2] < z < h[3] for h in holes)
    def f(u, z):
        w = .55 * (noise(u * 5.3, z * 5.3, seed + 3) - .5) + .30 * (noise(u * 15, z * 15, seed + 9) - .5)
        return min([math.hypot((u - a) / p, (z - b) / q) - 1. + w for a, b, p, q in bare] or [9.])
    V = {(i, j): f(u, z) for i, u in enumerate(X) for j, z in enumerate(Y)}
    def tone(u, z): k = .88 + .20 * noise(u * 1.1, z * 1.1, seed) + .07 * noise(u * 7, z * 7, seed + 1); d = .10 * max(0., 1 - f(u, z) / .35); return shade(col, k - d - .10 * smooth(1.0, 0., z))
    for i in range(len(X) - 1):
        for j in range(len(Y) - 1):
            cu, cz = (X[i] + X[i + 1]) / 2, (Y[j] + Y[j + 1]) / 2
            if inhole(cu, cz): continue
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; P, rim = [], []
            for a, b in zip(q, q[1:] + q[:1]):
                fa, fb = V[a], V[b]; pa, pb = (X[a[0]], Y[a[1]]), (X[b[0]], Y[b[1]])
                if fa > 0: P.append(pa)
                if (fa > 0) != (fb > 0): k = fa / (fa - fb); c = (lerp(pa[0], pb[0], k), lerp(pa[1], pb[1], k)); P.append(c); rim.append((c, fa > 0))
            if len(P) < 3: continue
            s.add([(u, -t, z) for u, z in P], [list(range(len(P)))], tone(cu, cz), closed=False)
            if len(rim) == 2: a, b = (rim[0][0], rim[1][0]) if rim[0][1] else (rim[1][0], rim[0][0]); s.add([(a[0], -t, a[1]), (a[0], .004, a[1]), (b[0], .004, b[1]), (b[0], -t, b[1])], [[0, 1, 2, 3]], shade(col, 1.12), closed=False)
    g = random.Random(seed + 77); h, L = .075, .225
    for a, b, p, q in bare:
        for j in range(int((b - q * 1.5) / h) - 1, int((b + q * 1.5) / h) + 2):
            for i in range(int((a - p * 1.5) / L) - 1, int((a + p * 1.5) / L) + 2):
                c, z = (i + (.5 if j % 2 else 0)) * L + L / 2, j * h + h / 2; lo, hi = max(c - L / 2 + .006, u0), min(c + L / 2 - .006, u1)
                if hi - lo < .04 or z - h / 2 < z0 or z + h / 2 > z1 or any(hi > H[0] - .005 and lo < H[1] + .005 and z + h / 2 > H[2] and z - h / 2 < H[3] for H in holes): continue
                if min(f(lo, z), f(c, z), f(hi, z), f(c, z + .03), f(c, z - .03)) > .10 or (round(c, 3), round(z, 3)) in s.done: continue
                s.done.add((round(c, 3), round(z, 3))); s.box(((lo + hi) / 2, -g.uniform(.001, .008) + .01, z), (hi - lo, .03, h - .012), shade(g.choice(BRICKS), g.uniform(.8, 1.15)), ch=.003)


def room():
    wins = {'S': [(AC - .39, AC + .39, .81, 1.79), (LEAD - .35, LEAD + .35, .94, 2.0)], 'N': [(LOOK - .70, LOOK + .70, 1.0, 1.90)], 'W': [(DW - .43, DW + .43, 0., 2.08)], 'E': [(DE - .40, DE + .40, 0., 2.08)]}
    bare = {'S': [(-.05, .50, .36, .34), (.05, 1.62, .15, .30), (1.50, 2.30, .34, .30), (-1.55, .25, .30, .36), (-1.50, 2.42, .22, .16)], 'N': [(1.15, 1.75, .36, .50), (1.55, .45, .34, .42), (-1.45, 2.25, .36, .34), (.2, .52, .30, .20)],
            'W': [(1.42, .42, .25, .40), (2.45, 2.42, .40, .22), (.20, 2.38, .22, .30), (1.50, 1.90, .16, .34)], 'E': [(1.20, .55, .30, .42), (.45, 2.05, .34, .42), (2.86, 1.2, .14, .5), (1.62, 2.40, .30, .20)]}
    F = {'S': (YS, .345), 'N': (YN, .295), 'W': (XW, .245), 'E': (XE, .245)}
    for k, (at, t) in F.items():
        f = (lambda q: q) if k in 'NW' else (lambda q: -q); lo, hi = (XW, XE) if k in 'NS' else (YS, YN); a, b = sorted((f(lo), f(hi)))
        H = [tuple(sorted((f(p), f(q)))) + (z0, z1) for p, q, z0, z1 in wins[k]]
        s = Shape(f"Wall_{k}", 40); s.done = set()
        with W.on_wall(s, k, at):
            e = .24 if k in 'NS' else 0.; W.holed(s, a - e, b + e, -.35, CEIL + .1, t, MORTAR, [[(p, z0 - (.01 if z0 == 0 else 0)), (q, z0 - (.01 if z0 == 0 else 0)), (q, z1), (p, z1)] for p, q, z0, z1 in H])
            skin(s, a, b, 0., CEIL, H, [(f(u), z, p, q) for u, z, p, q in bare[k]], seed=ord(k))
        s.emit()
    s = Shape("Floor_Slab"); s.box((0, (YS + YN) / 2, -.16), (XE - XW + .46, YN - YS + .5, .28), WOODD, ch=0); s.emit()
    I.make_plank_floor("Floor", XW, YS, XE, YN, along='X', w=.125, col=(.46, .32, .20, 1), seed=4, vary=.16)
    I.make_board_ceiling("Ceiling", XW, YS, XE, YN, CEIL, along='X', w=.11, col=(.76, .70, .58, 1), vary=.07, seed=3)
    s = Shape("Ceiling_Slab"); s.box((0, (YS + YN) / 2, CEIL + .10), (XE - XW + .46, YN - YS + .5, .19), (.60, .54, .44, 1), ch=0); s.emit()
    sk = (.30, .21, .14, 1); runs = [((XW, YS), (XE, YS), '+Y'), ((XW, YN), (XE, YN), '-Y'), ((XW, DW + .53), (XW, YN), '+X'), ((XW, YS), (XW, DW - .53), '+X'), ((XE, YS), (XE, DE - .50), '-X'), ((XE, DE + .50), (XE, YN), '-X')]
    off = {'+Y': (0, .016), '-Y': (0, -.016), '+X': (.016, 0), '-X': (-.016, 0)}; mv = lambda r: tuple((p[0] + off[r[2]][0], p[1] + off[r[2]][1]) for p in r[:2]) + (r[2],)
    I.make_skirting("Room", [mv(r) for r in runs], h=.17, t=.020, col=sk); I.make_crown("Room", [mv(r) for r in (((XW, YS), (XE, YS), '+Y'), ((XW, YN), (XE, YN), '-Y'), ((XW, YS), (XW, YN), '+X'), ((XE, YS), (XE, YN), '-X'))], CEIL, d=.06, h=.08, col=sk)


def frame(s, u0, u1, z0, z1, y0, y1, b, col):
    """a window or door frame lining an opening: two posts, a head, a foot, from y0 to y1 through the wall"""
    m, d = (y0 + y1) / 2, y1 - y0
    for u in (u0 + b / 2, u1 - b / 2): s.box((u, m, (z0 + z1) / 2), (b, d, z1 - z0), col, ch=.004)
    for z in (z0 + b / 2, z1 - b / 2): s.box(((u0 + u1) / 2, m, z), (u1 - u0 - 2 * b, d, b), col, ch=.004)


def casing(s, u0, u1, z0, z1, col, w=.095, sill=.10, door=False):
    """trim on the room's side of an opening: a stool and apron under a window"""
    y = -.016
    for u in (u0 - w / 2 + .008, u1 + w / 2 - .008): s.box((u, y - .013, (z0 + z1) / 2), (w, .026, z1 - z0), col, ch=.006); s.box((u, y - .019, (z0 + z1) / 2), (w * .4, .034, z1 - z0), shade(col, 1.08), ch=.008)
    s.box(((u0 + u1) / 2, y - .016, z1 + .06), (u1 - u0 + 2 * w + .01, .032, .13), col, ch=.007); s.box(((u0 + u1) / 2, y - .026, z1 + .133), (u1 - u0 + 2 * w + .07, .056, .026), shade(col, 1.1), ch=.008)
    if not door: s.box(((u0 + u1) / 2, y - sill / 2 + .12, z0 - .002), (u1 - u0 + 2 * w + .05, sill + .24, .038), shade(col, 1.06), ch=.010); s.box(((u0 + u1) / 2, y - .011, z0 - .07), (u1 - u0 + 2 * w - .02, .024, .10), col, ch=.006)


def ac_window():
    s = Shape("AC_Sash"); g = Shape("AC_Sash_Pane"); col = (.34, .25, .17, 1)
    with W.on_wall(s, 'S', YS):
        with W.on_wall(g, 'S', YS):
            a, b = -AC - .39, -AC + .39; frame(s, a, b, .81, 1.79, .02, .28, .032, col); casing(s, a, b, .81, 1.79, col)
            # the lower sash raised onto the unit, the upper one behind it
            for z0, z1, y in ((1.235, 1.56, .10), (1.50, 1.758, .145)):
                frame(s, a + .032, b - .032, z0, z1, y, y + .036, .045, shade(col, 1.1)); g.box((-AC, y + .018, (z0 + z1) / 2), (.63, .005, z1 - z0 - .088), GLASS, ch=0)
            s.lathe([(.016, 0), (.018, .008), (.010, .016), (0, .018)], BRASS, 10, 'z', (-AC, .095, 1.56))
    s.emit(); g.emit()
    s = Shape("AC_Unit"); c = (.74, .71, .62, 1); z = .842
    with s.at((AC, YS, z)):                               # its front to the room, +y
        s.box((0, -.18, .195), (.60, .72, .385), c, ch=.012); s.box((0, .188, .195), (.625, .05, .40), shade(c, 1.06), ch=.014)
        s.box((-.075, .206, .185), (.42, .03, .31), (.16, .16, .15, 1), ch=0)
        for i in range(13): s.box((-.075, .224, .048 + .0228 * i), (.42, .026, .010), shade(c, .9), roll=28, ch=0)
        for i in range(5): s.box((-.265 + .095 * i, .231, .185), (.008, .010, .30), shade(c, .86), ch=0)
        s.box((.225, .216, .185), (.115, .012, .31), (.30, .29, .27, 1), ch=.003)
        for zz in (.27, .16): s.lathe([(.030, 0), (.030, .008), (.022, .010), (.020, .026), (0, .027)], (.16, .16, .16, 1), 16, 'y', (.225, .222, zz)); s.box((.225, .250, zz + .006), (.006, .006, .028), PAPER, ch=0)
        s.box((.225, .224, .075), (.07, .006, .035), BRASS, ch=0)
        for k in (-1, 1):                                 # the folded side curtains
            for i in range(5): s.box((k * (.308 + .012 * i), -.02 + (.012 if i % 2 else 0), .20), (.010, .03, .385), (.22, .22, .21, 1), ch=0)
        for i in range(9): s.box((0, -.545, .05 + .035 * i), (.54, .012, .012), shade(c, .7), ch=0)
        for k in (-1, 1): s.bar((k * .2, -.52, -.01), (k * .2, -.36, -.30), .03, .02, RUST)
        s.box((.0, .2145, .392), (.55, .003, .02), (.70, .72, .68, 1), ch=0)           # the silver tape Jimmy sealed it with
        s.tube([(-.22, .20, .01), (-.24, .235, -.10), (-.34, .09, -.36), (-.50, .05, -.52)], .0055, (.20, .19, .17, 1), 6)
    s.emit()
    s = Shape("AC_Drip_Pan"); s.lathe([(0, .004), (.15, .004), (.158, .010), (.172, .062), (.180, .062), (.164, .0), (0, 0)], STEEL, 24, 'z', (AC + .02, .36, .014)); s.lathe([(0, .030), (.158, .030), (.158, .034), (0, .034)], (.36, .42, .42, 1), 24, 'z', (AC + .02, .36, .014)); s.emit()


def leaded_window():
    col = (.33, .23, .15, 1); s, g, c = Shape("Leaded_Window_Frame"), Shape("Leaded_Window_Pane"), Shape("Leaded_Window_Cames"); u, w, z0, z1 = -LEAD, .70, .94, 2.0; a, b = u - w / 2, u + w / 2
    with W.on_wall(s, 'S', YS), W.on_wall(g, 'S', YS), W.on_wall(c, 'S', YS):
        frame(s, a, b, z0, z1, .16, .33, .045, col); casing(s, a, b, z0, z1, col, sill=.07); s.box((u, .10, z0 + .008), (w - .01, .17, .018), shade(col, 1.15), ch=.004)
        frame(s, a + .045, b - .045, z0 + .045, z1 - .045, .215, .255, .042, shade(col, 1.15)); ia, ib, ja, jb = a + .087, b - .087, z0 + .087, z1 - .087; g.box((u, .235, (ja + jb) / 2), (ib - ia + .01, .005, jb - ja + .01), GLASS, ch=0)
        LD = (.17, .17, .17, 1); zd = jb - .30; bar = lambda p, q: [c.bar((p[0], .235 + o, p[1]), (q[0], .235 + o, q[1]), .010, .006, LD, up=(0, 1, 0)) for o in (-.0055, .0055)]
        for i in (1, 2): x = lerp(ia, ib, i / 3); bar((x, ja), (x, zd))
        for i in (1, 2, 3): q = lerp(ja, zd, i / 3); bar((ia, q), (ib, q))
        for i in range(3):                                # diamonds over the plain panes
            x0, x1 = lerp(ia, ib, i / 3), lerp(ia, ib, (i + 1) / 3); m = (x0 + x1) / 2
            for k in range(2): y0, y1 = zd + .15 * k, zd + .15 * (k + 1); n = (y0 + y1) / 2; [bar(p, q) for p, q in (((x0, n), (m, y0)), ((m, y0), (x1, n)), ((x1, n), (m, y1)), ((m, y1), (x0, n)))]
        for z in (1.18, 1.76): c.box((b - .066, .212, z), (.020, .012, .07), BRASS, ch=.002)
        c.box((a + .066, .206, 1.46), (.024, .016, .09), BRASS, ch=.003); c.tube([(a + .066, .198, 1.46), (a + .066, .172, 1.46), (a + .070, .168, 1.38)], .006, BRASS, 7)
        # what has collected on its sill
        s.box((u - .10, .075, z0 + .0325), (.46, .026, .030), (.72, .58, .18, 1), yaw=4, ch=.003); s.lathe([(.008, -.05), (.008, .05)], (.50, .74, .34, 1), 8, 'x', (u - .10, .066, z0 + .049)) ; s.lathe([(0, 0), (.032, 0), (.034, .004), (.034, .078), (.031, .078), (.031, .01), (0, .01)], (.62, .64, .62, 1), 16, 'z', (u + .24, .09, z0 + .017))
        for i, t in enumerate((-9, 5, 14)): s.tube([(u + .24 + .003 * i, .09, z0 + .03), (u + .24 + .18 * math.sin(math.radians(t)), .09 - .01 * i, z0 + .19)], .0036, ((.80, .60, .16, 1), (.56, .18, .14, 1), (.30, .28, .26, 1))[i], 6)
    s.emit(); g.emit(); c.emit()


def lookout():
    col = (.33, .23, .15, 1); s, g = Shape("Lookout_Frame"), Shape("Lookout_Pane"); a, b = LOOK - .70, LOOK + .70
    with W.on_wall(s, 'N', YN), W.on_wall(g, 'N', YN):
        frame(s, a, b, 1.0, 1.90, .0, .296, .034, col); casing(s, a, b, 1.0, 1.90, col, sill=.05)
        for k in (0, 1): p, q = a + .034 + .666 * k, a + .70 + .666 * k; frame(s, p, q, 1.034, 1.866, .13 + .04 * k, .168 + .04 * k, .048, shade(col, 1.12)); g.box(((p + q) / 2, .149 + .04 * k, 1.45), (.58, .005, .745), (.84, .86, .82, .07), ch=0); s.box(((p + q) / 2, .149 + .04 * k, 1.45), (.016, .020, .74), shade(col, 1.12), ch=.002); s.box(((p + q) / 2, .149 + .04 * k, 1.45), (.57, .020, .016), shade(col, 1.12), ch=.002)
        s.box((LOOK, .30, 1.90), (1.7, .05, .16), IRON, ch=.004)
    s.emit(); g.emit()


def doors():
    col = (.27, .33, .29, 1); tr = (.30, .21, .14, 1)
    # the front door: panels below, wired glass above, three locks
    s, g = Shape("Front_Door"), Shape("Front_Door_Glass"); t = Shape("Front_Door_Casing")
    with W.on_wall(s, 'W', XW), W.on_wall(g, 'W', XW), W.on_wall(t, 'W', XW):
        a, b = DW - .43, DW + .43; frame(t, a, b, -.03, 2.08, .0, .245, .032, tr); casing(t, a, b, 0, 2.08, tr, door=True); t.box((DW, .12, .004), (.80, .24, .022), BRASS, ch=.004)
        y = .10; w0, w1 = a + .037, b - .037
        for u in (w0 + .055, w1 - .055): s.box((u, y, 1.03), (.11, .044, 2.0), col, ch=.005)
        for z, h in ((.13, .20), (.90, .12), (1.98, .10)): s.box((DW, y, z), (w1 - w0 - .22, .044, h), col, ch=.005)
        s.box((DW, y, .535), (.10, .044, .61), col, ch=.005)
        for k in (-1, 1): s.box((DW + k * .168, y, .535), (.245, .018, .63), shade(col, .9), ch=0); [s.box((DW + k * .168, y + o, .535), (.17, .014, .54), shade(col, 1.06), ch=.006) for o in (-.010, .010)]
        g.box((DW, y, 1.445), (.57, .006, .975), (.78, .84, .80, .12), ch=0)
        for i in range(8): s.box((DW - .245 + .07 * i, y - .004, 1.445), (.0022, .0022, .97), IRON, ch=0)
        for i in range(13): s.box((DW, y - .004, .99 + .076 * i), (.565, .0022, .0022), IRON, ch=0)
        for o in (-1, 1): [s.box((DW + k * .285, y + o * .016, 1.445), (.018, .014, .97), shade(col, 1.1), ch=.003) for k in (-1, 1)]; [s.box((DW, y + o * .016, z), (.56, .014, .018), shade(col, 1.1), ch=.003) for z in (.968, 1.922)]
        kx = w1 - .055
        for o in (-1, 1): s.box((kx, y + o * .025, 1.02), (.05, .007, .17), BRASS, ch=.002); s.lathe([(.012, 0), (.012, .022), (.028, .030), (.031, .045), (.024, .058), (0, .062)] if o > 0 else [(0, -.062), (.024, -.058), (.031, -.045), (.028, -.030), (.012, -.022), (.012, 0)], BRASS, 16, 'y', (kx, y + o * .026, 1.02))
        s.lathe([(0, -.040), (.020, -.038), (.026, -.022), (.026, 0)], BRASS, 14, 'y', (kx, y - .022, 1.24)); s.box((kx - .02, y - .030, 1.52), (.13, .016, .045), STEEL, ch=.003); s.lathe([(.008, -.05), (.008, .05)], STEEL, 8, 'x', (kx - .02, y - .042, 1.52))
        for z in (.28, 1.05, 1.82): s.lathe([(.008, -.05), (.008, .05)], IRON, 8, 'z', (w0 - .004, y - .028, z))
    s.emit(); g.emit(); t.emit()
    # the back door stands open on its stair
    I.make_real_door("Back_Door", XE + .1225, DE, axis='Y', hinge=-1, swing=1, open_deg=82., w=.80, h=2.08, wall_t=.245 + .02, col=(.46, .40, .30, 1), trim=tr, knob_col=BRASS, style='four', casing=(True, True))


def antonio_desk():
    x, y = DESK; m = B.Mass("Desk")
    with m.at(x, y, 0, yaw=math.pi): B.kneehole_desk(m, 0, 0, w=1.40, d=.70, h=DT, ped=.38, col=(.30, .18, .11, 1), top=(.46, .29, .17, 1), ajar=.06)
    m.done(); m = B.Mass("Desk_Chair"); B.swivel_chair(m, x + .06, 2.60, yaw=math.pi + .22, col=(.32, .20, .14, 1)); m.done()
    I.make_real_chair("Visitor_Chair", -.42, 1.30, .18, col=(.40, .27, .17, 1), cushion=False, seed=4)
    m = B.Mass("Lamp"); B.desk_lamp(m, x - .50, y + .17, DT, yaw=.9, col=(.66, .50, .24, 1), metal=BRASS); m.done()
    # the plans he has open: sheets on sheets, one corner turned up, held down by what was at hand
    s = Shape("Plans_Open"); INK = (.34, .44, .60, 1)
    def sheet(cx, cy, w, h, yaw, z, seed, lines=True, curl=.05):
        g = random.Random(seed)
        with s.at((cx, cy, z), yaw):
            f = lambda a, b: ((a - .5) * w, (b - .5) * h, .002 + curl * (smooth(.80, 1., a) ** 2 * (.5 + .5 * b) + smooth(.14, 0., a) ** 2 * (1 - b) * .7)); s.cloth(f, 14, 8, .0012, PAPER)
            if not lines: return
            L = lambda a0, b0, a1, b1, k=.0022: s.add([(f(a, b)[0] + (k if b0 != b1 else 0) * q, f(a, b)[1] + (k if a0 != a1 else 0) * q, f(a, b)[2] + .0016) for a, b, q in ((a0, b0, -1), (a1, b1, -1), (a1, b1, 1), (a0, b0, 1))], [[0, 1, 2, 3] if a0 != a1 else [3, 2, 1, 0]], INK, closed=False)
            for e in (.06, .09): L(.16, e, .78, e); L(.16, 1 - e, .78, 1 - e)
            for a0, b0, a1, b1 in ((.20, .20, .58, .20), (.20, .78, .58, .78), (.20, .20, .20, .78), (.58, .20, .58, .78), (.33, .20, .33, .55), (.20, .55, .46, .55), (.46, .55, .46, .78), (.58, .40, .74, .40), (.74, .20, .74, .78), (.58, .78, .74, .78), (.58, .20, .74, .20)): L(a0, b0, a1, b1, .0034)
            for i in range(9): a = g.uniform(.22, .7); b = g.uniform(.24, .7); L(a, b, a + g.uniform(.02, .05), b, .0016)
            for i in range(6): L(.62, .24 + .025 * i, .72, .24 + .025 * i, .0012)
    sheet(x + .02, y - .02, .84, .56, 3, DT + .001, 5, False, .03); sheet(x - .03, y - .03, .80, .54, -5, DT + .004, 6, True, .055); s.emit()
    for i, (rx, ry, yw, c) in enumerate(((x - .22, y - .265, 3, PAPER), (x - .18, y - .18, -4, BLUE))):
        s = Shape(f"Plans_Roll_{i}")
        with s.at((rx, ry, DT + .043 + .004 * i), yw):
            s.cloth(lambda a, b: ((a - .5) * .74, (.040 - .018 * b) * math.cos(b * 15.5), (.040 - .018 * b) * math.sin(b * 15.5)), 2, 44, .0014, c); s.lathe([(.0415, -.012), (.0425, -.012), (.0425, .012), (.0415, .012)], (.66, .24, .18, 1), 22, 'x', (.09, 0, 0), loop=True)
        s.emit()
    # the phone, face up
    s = Shape("Cell_Phone")
    with s.at((x + .31, y - .10, DT + .008), -14): p = WK.fillet([(-.037, -.076), (.037, -.076), (.037, .076), (-.037, .076)], .010, 4, True); s.prism(p, .0085, (.10, .10, .11, 1), 'z', (0, 0, .0045)); s.prism([(a * .93, b * .965) for a, b in p], .0006, (.16, .22, .30, 1), 'z', (0, 0, .0091)); s.prism([(a * .40, .046 + b * .18) for a, b in p], .0005, (.34, .52, .60, 1), 'z', (0, 0, .0096)); [s.lathe([(0, 0), (.008, 0), (.008, .0006), (0, .0006)], c, 12, 'z', (a, -.046, .0094)) for a, c in ((-.018, (.70, .22, .18, 1)), (.018, (.26, .60, .34, 1)))]
    s.emit()
    bx, by = x - .24, y + .16; s = Shape("Bourbon_Bottle"); D.bottle(s, bx, by, DT, h=.29, r=.047, col=(.44, .23, .08, 1), label=(.84, .78, .62, 1), fill=.5); s.emit()
    s = Shape("Chipped_Glass")
    with s.at((bx + .145, by - .07, DT)):
        n = 20; rim = [.090 - (.014 * max(0., 1 - abs(i - 4) / 1.6)) for i in range(n)]; R = lambda r, z: [(r * math.cos(6.2832 * i / n), r * math.sin(6.2832 * i / n), z[i] if isinstance(z, list) else z) for i in range(n)]
        s.loft([R(.033, 0), R(.036, .004), R(.039, .05), R(.0405, rim), R(.0375, rim), R(.034, .016), R(.004, .014)], (.78, .82, .80, .42)); s.lathe([(0, .0165), (.0335, .0165), (.0352, .032), (0, .032)], (.54, .28, .08, .85), 20)
        for i in range(10): a = .628 * i; s.box((.0385 * math.cos(a), .0385 * math.sin(a), .030), (.004, .010, .036), (.86, .90, .88, .5), yaw=math.degrees(a), ch=.001)
    s.emit()
    for i, (cx, cy) in enumerate(((x + .55, y - .22), (x + .635, y - .12))):
        s = Shape(f"Jimmy_Coffee_{i}"); s.lathe([(0, 0), (.029, 0), (.030, .003), (.040, .118), (.0425, .118), (.0425, .124), (.040, .128), (.037, .134), (.006, .134), (0, .133)], [(.90, .88, .82, 1)] * 3 + [(.24, .22, .21, 1)] * 6, 22, 'z', (cx, cy, DT)); s.lathe([(.0345, .045), (.0362, .045), (.0398, .090), (.0381, .090)], (.62, .46, .30, 1), 22, 'z', (cx, cy, DT), loop=True); s.emit()
    s = Shape("Desk_Things")
    with s.at((x + .50, y + .20, DT), 8): D.laptop(s, tilt=2., col=(.34, .35, .36, 1)) if False else [s.box((0, 0, .010), (.33, .23, .018), (.34, .35, .36, 1), ch=.006), s.box((.01, .0, .0235), (.215, .28, .008), PAPER, yaw=12, ch=0), s.box((-.01, .01, .0305), (.215, .28, .005), (.86, .80, .56, 1), yaw=-7, ch=0)]
    s.lathe([(0, 0), (.036, 0), (.038, .004), (.040, .098), (.037, .098), (.035, .01), (0, .01)], (.30, .34, .32, 1), 18, 'z', (x + .28, y + .25, DT)); g = random.Random(5)
    for i in range(6): a = i * 1.05; s.tube([(x + .28 + .012 * math.cos(a), y + .25 + .012 * math.sin(a), DT + .012), (x + .28 + .042 * math.cos(a), y + .25 + .042 * math.sin(a), DT + .15 + .02 * g.random())], .0038, g.choice(((.80, .60, .16, 1), (.20, .24, .40, 1), (.56, .18, .14, 1), (.22, .22, .22, 1))), 6)
    with s.at((x + .36, y - .25, DT), 20): s.lathe([(0, -.022), (.036, -.022), (.040, -.017), (.040, .017), (.036, .022), (0, .022)], (.84, .66, .14, 1), 20, 'y', (0, 0, .041)); s.box((.048, 0, .008), (.04, .020, .003), (.84, .78, .40, 1), ch=0); s.lathe([(0, -.024), (.018, -.024), (.018, .024), (0, .024)], IRON, 14, 'y', (0, 0, .041))
    with s.at((x - .56, y - .10, DT), 74): s.box((0, 0, .006), (.30, .028, .010), (.78, .62, .34, 1), ch=.002)
    D.ashtray(s, x + .03, y + .27, DT, r=.06, butts=4, smoke=False) if 'smoke' in D.ashtray.__code__.co_varnames else None; s.emit()


def cabinet():
    m = B.Mass("File_Cabinet")
    with m.at(XE - .33, .62, 0, yaw=-math.pi / 2): B.file_cabinet(m, 0, 0, col=(.40, .43, .38, 1), open_=(2, .20), seed=3)
    m.done(); s = Shape("Hard_Hat"); c = (.90, .70, .16, 1)
    with s.at((XE - .37, .66, 1.325), 24):
        R = lambda a, b, z: [(a * math.cos(6.2832 * i / 28), b * math.sin(6.2832 * i / 28), z) for i in range(28)]; s.loft([R(.118, .142, .018), R(.116, .140, .05), R(.104, .124, .095), R(.074, .088, .128), R(.03, .036, .143)], c)
        s.loft([[(p[0] * (1.13 if p[0] > -.02 else 1.05) + (.03 if p[0] > .03 else 0), p[1] * 1.08, z) for p in R(.118, .142, 0)] for z in (.010, .020)], shade(c, .95))
        for k in (-1, 0, 1): s.tube([(.108 - abs(k) * .01, k * .045, .060), (.088, k * .042, .108), (.03, k * .036, .142), (-.04, k * .036, .140), (-.092, k * .042, .102), (-.108 + abs(k) * .01, k * .045, .05)], .0075, shade(c, 1.05), 7)
    s.emit()
    s = Shape("Cabinet_Things"); g = random.Random(8)
    for i, c in enumerate(((.60, .46, .28, 1), PAPER, (.34, .42, .50, 1), (.72, .66, .44, 1))): s.box((XE - .17, .50 + .004 * i, 1.327 + .016 * i), (.26, .20, .014), c, yaw=g.uniform(-6, 6), ch=.002)
    s.emit()


def paper_wall():
    wd = (.34, .24, .16, 1)
    I.make_pinboard("Permit", (XW + .016, 2.25, 1.65), '+X', w=1.00, h=.78, seed=12, papers=19, name="Permit_Board", pinned_name="Permits")
    m = B.Mass("Pinned_Papers"); g = random.Random(21); C = (PAPER, (.88, .82, .62, 1), (.72, .78, .84, 1), (.84, .84, .80, 1))
    with m.at(0, YN - .016, 0):                           # north wall, to the right of the lookout: elevations and photographs
        for i, (x, z, w, h) in enumerate(((.66, 2.10, .30, .22), (.92, 2.02, .20, .28), (.63, 1.80, .21, .28), (.86, 1.66, .15, .11), (.90, 1.50, .13, .17), (-1.30, 1.80, .21, .28), (-1.52, 1.62, .15, .21), (-1.28, 1.44, .17, .12))): B.pinned(m, x, z, w, h, col=C[i % 4], tilt=g.uniform(-.07, .07), lines=0 if h < .2 else 7, pins=2 if w > .25 else 1, seed=i)
    with m.at(0, YS + .016, 0, yaw=math.pi):              # south wall, on the pier and by the cabinet
        for i, (x, z, w, h) in enumerate(((-.12, 1.72, .15, .11), (.08, 1.60, .13, .17), (.10, 1.36, .21, .28), (-.14, 1.44, .17, .12), (-.10, 1.20, .14, .10), (-1.49, 1.86, .21, .28), (-1.42, 1.62, .15, .11))): B.pinned(m, x, z, w, h, col=C[(i + 1) % 4], tilt=g.uniform(-.09, .09), lines=0 if h < .2 else 6, seed=i + 20)
    with m.at(XW + .016, 0, 0, yaw=math.pi / 2): B.screw_plate(m, 1.30, 1.18); B.screw_plate(m, 1.62, .34, kind='outlet')
    with m.at(0, YS + .016, 0, yaw=math.pi): B.screw_plate(m, 1.50, .36, kind='outlet'); B.wall_clock(m, .0, 2.22, hour=1.2)
    with m.at(0, YN - .016, 0): B.screw_plate(m, -.98, .36, kind='outlet')
    m.done()
    for i, (y, w, h, pic) in enumerate(((.47, .24, .30, 'leaves'), (.80, .22, .28, 'boat'))): I.make_framed(f"Licence_{i}", (XE - .016, y, 1.90 + .05 * i), '-X', w, h, bar=.022, deep=.018, mat=.02, picture=pic, col=wd, seed=i + 3)
    s = Shape("Site_Calendar")
    with W.on_wall(s, 'E', XE - .016):
        u = -1.45; s.box((u, -.006, 1.55), (.34, .012, .50), (.72, .56, .38, 1), ch=.002); s.box((u, -.0135, 1.68), (.32, .004, .22), (.36, .50, .52, 1), ch=0); s.prism([(u - .16, 1.60), (u - .02, 1.66), (u + .05, 1.62), (u + .16, 1.68), (u + .16, 1.571), (u - .16, 1.571)], .003, (.30, .40, .26, 1), 'y', (0, -.017, 0)); s.cloth(lambda a, b: (u + (a - .5) * .32, -.014 - .012 * (1 - b) ** 2, 1.315 + .235 * b), 4, 5, .001, PAPER)
        for r in range(5): [s.box((u - .132 + .044 * c, -.0165 - .010 * ((4 - r) / 5 if False else (r + .5) / 5) ** 2 - .001, 1.515 - .042 * r), (.034, .0015, .030), (.80, .76, .66, 1) if r * 7 + c < 12 else (.84, .82, .76, 1), ch=0) for c in range(7)]
        s.lathe([(0, -.012), (.006, -.010), (.004, 0)], BRASS, 8, 'y', (u, -.012, 1.785))
    s.emit()


def floor_things():
    # the runner, worn through where he paces
    s = Shape("Pacing_Carpet"); L, w, x0, y0 = 2.50, .56, -1.47, .80
    def pat(i, j):
        u, v = i * L, j * w; e = min(v, w - v, u, L - u); c = (.36, .15, .13, 1)
        if e < .03: c = (.16, .17, .22, 1)
        elif e < .075: c = (.62, .48, .30, 1) if int(u / .05 + v / .05) % 2 else (.42, .18, .15, 1)
        elif e < .095: c = (.16, .17, .22, 1)
        elif (abs((u % .30) - .15) / .15 + abs(v - w / 2) / .13) < 1: c = (.58, .44, .28, 1) if (abs((u % .30) - .15) / .15 + abs(v - w / 2) / .13) > .55 else (.20, .22, .30, 1)
        k = smooth(.17, .05, abs(v - w / 2 + .02 * math.sin(u * 3))) * (.55 + .5 * noise(u * 4, v * 9, 4)); t = (.52, .44, .36, 1); return tuple(lerp(a, b, k * .8) for a, b in zip(c, t))
    s.cloth(lambda a, b: (x0 + L * a, y0 - w / 2 + w * b + .008 * math.sin(a * 9), .014 + .005 * max(0., math.sin(a * 23 + b * 3)) * smooth(0, .2, b) + .03 * smooth(.97, 1., a) * (1 - b)), 100, 22, .010, (.36, .15, .13, 1), paint=pat); g = random.Random(4)
    for e, x in ((-1, x0), (1, x0 + L)):
        for i in range(36): v = y0 - w / 2 + w * (i + .5) / 36; s.bar((x - e * .004, v, .010), (x + e * g.uniform(.03, .05), v + g.uniform(-.008, .008), .004), .008, .004, (.66, .58, .44, 1))
    s.emit()
    I.make_box_fan("Box_Fan", LEAD - .02, .315, .12, w=.50, d=.13, col=(.72, .70, .62, 1), name="Box_Fan")
    m = B.Mass("Fixture_Boxes"); B.carton(m, -1.40, 2.64, 0, .46, .38, .42, yaw=.03, label=PAPER); B.carton(m, -1.43, 2.66, .425, .40, .34, .32, yaw=-.14, open_=True, stuff=None); B.carton(m, .98, 2.72, 0, .36, .30, .30, yaw=.20, label=PAPER); m.done()
    s = Shape("Fixture_In_Box"); c = BRASS                # the brass arm of a wall light and its glass, in crumpled paper
    for i in range(7): D.crumpled(s, -1.43 + .10 * math.cos(i * .9), 2.66 + .09 * math.sin(i * .9), .64, r=.05, seed=i, col=(.80, .76, .66, 1))
    s.tube([(-1.47, 2.66, .66), (-1.46, 2.66, .80), (-1.40, 2.66, .86), (-1.34, 2.66, .82)], .009, c, 8); s.lathe([(.02, 0), (.06, .03), (.07, .08), (.05, .10), (.048, .10), (.066, .08), (.056, .034), (.016, .006)], (.88, .86, .78, 1), 18, 'z', (-1.34, 2.66, .74), loop=True); s.emit()
    s = Shape("Sample_Boards"); g = random.Random(14)     # tiles, brick slips, stained cypress, leaning on the wall under the permits
    for i, (y, h) in enumerate(((1.86, .80), (1.92, .74), (1.98, .66))):
        with s.at((XW + .15 + .045 * i, y, 0), 0, pitch=-9.5): s.box((0, 0, h / 2), (.018, .46, h), (.80, .74, .62, 1), ch=.002)
    with s.at((XW + .24, 1.98, 0), 0, pitch=-9.5):
        for r in range(3):
            for c in range(3): s.box((.016, -.145 + .145 * c, .12 + .19 * r), (.014, .125, .165), (BRICKS[c], shade(WOOD, .8 + .3 * c), ((.62, .68, .62, 1), (.28, .36, .42, 1), (.78, .72, .58, 1))[c])[r], ch=.003)
    for i, (x, y, l) in enumerate(((1.585, 1.06, 1.25), (1.62, 1.12, 1.05), (1.555, 1.13, 1.42))):      # more rolls standing in the corner behind the door
        with s.at((x, y, 0), 0, pitch=2. + i, roll=-3. + 2 * i): s.cloth(lambda a, b: ((.034 - .014 * b) * math.cos(b * 15), (.034 - .014 * b) * math.sin(b * 15), .0 + l * a), 1, 40, .0014, (PAPER, BLUE, (.84, .78, .64, 1))[i])
    s.emit()
    s = Shape("Waste_Bin"); c = (.34, .36, .34, 1); X, Y = .93, 2.28 - .02
    s.lathe([(0, .0), (.105, 0), (.108, .006), (.135, .30), (.142, .305), (.140, .312), (.130, .305), (.102, .012), (0, .012)], c, 24, 'z', (X, Y, 0)); [D.crumpled(s, X + .05 * math.cos(i * 2.2), Y + .05 * math.sin(i * 2.2), .15 + .035 * i, r=.045, seed=i + 3, col=PAPER) for i in range(5)]; D.crumpled(s, X - .25, Y - .22, 0., r=.035, seed=19, col=PAPER); s.emit()
    I.make_ceiling_fan("Ceiling_Fan", 0., 1.45, CEIL, blades=4, r=.60, drop=.30, blade_col=(.34, .23, .15, 1), metal=(.40, .31, .18, 1))
    s = Shape("Cords"); c = (.16, .15, .14, 1)
    D.cable(s, [(-.47, 2.32, DT + .012), (-.62, 2.44, DT + .006), (-.68, 2.47, .70), (-.80, 2.80, .06), (-.96, 2.90, .10), (-.98, YN - .05, .36)], .004, c); D.cable(s, [(-1.44, .17, .30), (-1.50, YS + .03, .36)], .005, c); D.cable(s, [(.62, .33, .03), (.45, .22, .006), (-.3, .17, .006), (-1.35, .17, .006), (-1.52, .15, .2), (-1.50, YS + .03, .34)], .004, c)
    s.tube([(-1.47, YN - .034, .42), (-1.47, YN - .034, CEIL - .07)], .011, STEEL, 8); s.tube([(XW + .034, 1.30, 1.24), (XW + .034, 1.30, CEIL - .07)], .011, STEEL, 8); [s.box((-1.47, YN - .026, z), (.05, .022, .018), STEEL, ch=.002) for z in (.9, 1.7, 2.4)]; s.emit()


# ── what the back door opens on ────────────────────────────────────
def back_stair():
    BR = (.56, .40, .31, 1); x0, x1 = XE + .245, 7.0; s = Shape("Back_Hall_Walls", 40)
    for k, at, a, b, H, t in (('S', YS, -x1, -x0, [[(-5.15, .85), (-4.05, .85), (-4.05, 2.25), (-5.15, 2.25)]], .34), ('N', YN, x0, x1, [], .29), ('E', x1, -YN, -YS, [], .2)):
        with W.on_wall(s, k, at): W.holed(s, a, b, Z, CEIL, t, MORTAR, H)
    for (k, at, a, b), hs in zip((('S', YS, -x1, -x0), ('N', YN, x0, x1), ('E', x1, -YN, -YS)), ([(-5.15, -4.05, .85, 2.25)], [], [])):      # limewashed brick, every course of it
        g = random.Random(ord(k))
        with W.on_wall(s, k, at):
            for j in range(-46, 36):
                z = j * .077 + .038; u = a - (.12 if j % 2 else 0)
                while u < b:
                    p, q = max(a, u), min(b, u + .24); u += .24
                    if q - p < .05 or any(q > h[0] and p < h[1] and z + .04 > h[2] and z - .04 < h[3] for h in hs) or abs(z + .12) < .20: continue
                    s.box(((p + q) / 2, .004, z), (q - p - .012, .024, .064), shade(BR, g.uniform(.86, 1.12)), ch=0)
    with W.on_wall(s, 'W', x0 - .245): pass
    s.box((x0 - .004, (YS + YN) / 2, Z / 2 - .17), (.02, YN - YS, -Z - .34), MORTAR, ch=0)
    s.box(((x0 + x1) / 2, (YS + YN) / 2, CEIL + .1), (x1 - x0 + .2, YN - YS + .2, .2), (.60, .54, .44, 1), ch=0); s.emit()
    f = Shape("Back_Hall_Floor"); WX0, WX1, WY0 = 3.20, 6.95, 1.88       # the well
    for i in range(23):
        y = YS + (YN - YS) * (i + .5) / 23; e = WX0 if y > WY0 else x1; f.box(((x0 - .24 + e) / 2, y, -.03), (e - x0 + .24, (YN - YS) / 23 - .005, .035), shade((.48, .36, .24, 1), .85 + .03 * (i * 7 % 9)), ch=.002)
    f.box(((x0 + WX0) / 2, (YS + YN) / 2, -.13), (WX0 - x0, YN - YS, .17), WOODD, ch=0); f.box(((WX0 + x1) / 2, (YS + WY0) / 2, -.13), (x1 - WX0, WY0 - YS, .17), WOODD, ch=0); f.box(((x0 + x1) / 2, (YS + YN) / 2, Z - .04), (x1 - x0, YN - YS, .08), (.40, .37, .33, 1), ch=0)
    n = 18; rise, run = -Z / n, 3.55 / n
    for i in range(n): f.box((WX0 + run * (i + .5), (WY0 + YN) / 2 + .03, -rise * (i + 1) + .018), (run + .03, YN - WY0 - .10, .036), shade((.46, .34, .23, 1), .9 + .02 * (i % 5)), ch=.006); f.box((WX0 + run * i + .008, (WY0 + YN) / 2 + .03, -rise * (i + .5)), (.018, YN - WY0 - .10, rise), (.62, .56, .44, 1), ch=0)
    for y in (WY0 + .05, YN - .04): f.bar((WX0 - .02, y, -.16), (WX0 + run * n, y, Z + .05), .035, .28, (.34, .25, .17, 1))
    f.emit(); r = Shape("Back_Hall_Rail"); c = (.36, .26, .17, 1)
    for x in (WX0 - .04, 5.0, WX1 - .05): r.box((x, WY0 - .03, .50), (.075, .075, 1.02), c, ch=.006); r.lump((x, WY0 - .03, 1.05), .045, c, noise=0, n=10, m=6)
    r.bar((WX0, WY0 - .03, .93), (WX1 - .05, WY0 - .03, .93), .06, .045, shade(c, 1.15)); r.bar((WX0, WY0 - .03, .12), (WX1 - .05, WY0 - .03, .12), .05, .035, c)
    for i in range(27): r.box((WX0 + .08 + .135 * i, WY0 - .03, .52), (.026, .026, .80), c, ch=.003)
    r.tube([(WX0 + .05, YN - .07, .86), (WX0 + run * n, YN - .07, Z + .90)], .021, shade(c, 1.15), 8); [r.bar((WX0 + run * k, YN, .78 - rise * k), (WX0 + run * k, YN - .07, .85 - rise * k), .02, .012, IRON) for k in (2, 8, 14)]; r.emit()
    s, g = Shape("Back_Hall_Window"), Shape("Back_Hall_Window_Glass")
    with W.on_wall(s, 'S', YS), W.on_wall(g, 'S', YS):
        frame(s, -5.15, -4.05, .85, 2.25, .10, .30, .04, (.34, .25, .17, 1))
        for z0, z1, y in ((.89, 1.57, .14), (1.53, 2.21, .19)): frame(s, -5.11, -4.09, z0, z1, y, y + .036, .05, (.40, .30, .20, 1)); g.box((-4.60, y + .018, (z0 + z1) / 2), (.93, .005, z1 - z0 - .09), GLASS, ch=0); s.box((-4.60, y + .018, (z0 + z1) / 2), (.022, .03, z1 - z0 - .09), (.40, .30, .20, 1), ch=.002)
    s.emit(); g.emit()
    # what is kept there: salvaged sashes, paint, a mop, his jacket
    s = Shape("Back_Hall_Things"); q = random.Random(9)
    for i in range(4):
        with s.at((3.42 + .065 * i, YS + .09, 0), 90, pitch=0, roll=0):
            with s.at((.0, 0, 0), 0, pitch=-8.): h = 1.1 + .12 * i; [s.box((-.02, v, h / 2), (.036, .06, h), shade(PALE, .8 + .1 * i), ch=.004) for v in (-.34, .34)]; [s.box((-.02, 0, z), (.036, .62, .05), shade(PALE, .8 + .1 * i), ch=.004) for z in (.05, h * .5, h - .03)]
    for i, (x, y, z) in enumerate(((5.75, .30, 0), (6.02, .32, 0), (6.30, .28, 0), (5.88, .31, .215), (6.16, .30, .215))): c = ((.62, .60, .54, 1), (.44, .48, .46, 1), (.66, .50, .28, 1))[i % 3]; s.lathe([(0, .0), (.10, 0), (.103, .005), (.103, .190), (.108, .194), (.108, .202), (.085, .204), (.083, .196), (0, .196)], c, 20, 'z', (x, y, z))
    s.box((6.60, .55, .40), (.62, .70, .80), (.58, .44, .28, 1), ch=.006); s.box((6.60, .55, .815), (.66, .74, .025), (.50, .38, .24, 1), ch=.004); [s.box((6.285, .55, z), (.012, .70, .09), (.66, .52, .34, 1), ch=.003) for z in (.08, .40, .72)]
    s.box((6.58, .52, .93), (.40, .30, .20), (.66, .52, .34, 1), yaw=12, ch=.004)
    for i in range(4): s.box((2.58, YN - .035, 1.72), (.52, .024, .09), WOOD, ch=.004) if i == 0 else s.tube([(2.30 + .14 * i, YN - .05, 1.72), (2.30 + .14 * i, YN - .10, 1.70), (2.30 + .14 * i, YN - .115, 1.74)], .006, BRASS, 6)
    s.emit(); I.make_garment("Back_Hall_Jacket", 2.58, YN - .108, 1.735, '-Y', 'coat', col=(.30, .24, .17, 1), seed=6, name="Back_Hall_Jacket")
    s = Shape("Back_Hall_Bulb"); s.tube([(3.0, 1.45, CEIL), (3.0, 1.45, CEIL - .42)], .004, (.14, .13, .12, 1), 5); s.lathe([(0, -.13), (.022, -.12), (.031, -.09), (.026, -.06), (.016, -.04), (.018, 0), (0, 0)], (.96, .88, .66, 1), 14, 'z', (3.0, 1.45, CEIL - .41)); s.emit()


# ── what the front door opens on: the iron stair, the yard ─────────
def front_stair():
    Z = YARD; s = Shape("Front_Stair", 40); g = random.Random(6); R = lambda: shade(RUST, g.uniform(.75, 1.25)); xl, xr, y0, y1 = -3.20, XW - .25, .18, 1.38
    def grate(xa, xb, z):                                 # bar grating in an angle-iron frame
        for y in (y0, y1): s.box(((xa + xb) / 2, y, z - .025), (xb - xa, .012, .06), R(), ch=0)
        for x in (xa, xb): s.box((x, (y0 + y1) / 2, z - .025), (.012, y1 - y0, .06), R(), ch=0)
        n = max(3, int((xb - xa) / .032)); [s.box((lerp(xa, xb, (i + .5) / n), (y0 + y1) / 2, z - .016), (.006, y1 - y0 - .01, .030), R(), ch=0) for i in range(n)]; [s.box(((xa + xb) / 2, lerp(y0, y1, k), z - .006), (xb - xa - .01, .007, .008), R(), ch=0) for k in (.12, .31, .5, .69, .88)]
    grate(xl, xr, 0.); n = 17; rise = -Z / (n + 1); run = .215
    for i in range(n): x = xl - run * (i + .5); grate(x - .12, x + .115, -rise * (i + 1))
    xe = xl - run * n - .05
    for y in (y0 - .012, y1 + .012):
        s.bar((xl + .05, y, -.07), (xe, y, Z + .10), .014, .24, RUST); s.bar((xl, y, -.09), (xr, y, -.09), .014, .20, RUST)
        P = [(xr + .0 if y > 1 else xr, y, .98), (xl, y, .98), (xe + .1, y, Z + 1.05), (xe - .05, y, Z + 1.02)]; s.tube(P, .020, shade(RUST, 1.1), 8); s.tube([(a, b, c - .46) for a, b, c in P[:3]], .013, RUST, 7)
        for k in range(8): a = k / 7; x, z = lerp(xl, xe + .1, a), lerp(0., Z + .07, a); s.tube([(x, y, z - .12), (x, y, z + .98)], .014, RUST, 7)
        s.tube([(xr - .05, y, -.1), (xr - .05, y, .98)], .014, RUST, 7); s.tube([(xr - .65, y, -.1), (xr - .65, y, .98)], .014, RUST, 7)
        for i in range(8): x = lerp(xl, xr - .05, (i + .5) / 8); s.box((x, y, .44), (.010, .010, 1.05), RUST, ch=0)
    for x, y in ((xl + .05, y0 - .03), (xl + .05, y1 + .03)): s.box((x, y, Z / 2 - .05), (.09, .09, -Z - .1), R(), ch=.01); s.box((x, y, Z + .015), (.24, .24, .03), RUST, ch=.003)
    s.bar((xl + .05, y0 - .03, Z + .6), (xl + .05, y1 + .03, -.3), .05, .012, RUST); s.emit()
    # the yard: brick paving, weeds in it, a fence to the street with its gate, what was left there
    s = Shape("Yard_Ground", 60); s.box((-4.62, 1.30, Z - .02), (5.3, 3.3, .04), (.36, .31, .26, 1), ch=0); g = random.Random(8)
    for i in range(47):
        for j in range(14):
            x, y = -7.18 + .11 * i + .055, -.28 + .23 * j + (.115 if i % 2 else 0) + .1
            if y < 2.92 and -7.22 < x < -1.99: s.box((x, y, Z + .008 + .004 * g.random()), (.100, .215, .03), shade(g.choice(BRICKS), g.uniform(.72, 1.0)), ch=0)
    s.emit(); w = Shape("Yard_Weeds", 60)
    for i in range(34): x, y = g.uniform(-7.1, -2.1), g.choice((g.uniform(-.2, .1), g.uniform(2.6, 2.9), g.uniform(-.2, 2.9))); [w.bar((x, y, Z), (x + .16 * math.cos(a + i), y + .16 * math.sin(a + i), Z + g.uniform(.12, .34)), .016, .004, g.choice(K.LEAVES)) for a in (0, 1.3, 2.6, 3.9, 5.2)]
    K.bush(w, -2.6, 2.45, Z, .5, .8, seed=5); K.bush(w, -6.75, 2.35, Z, .6, 1.1, seed=8, flowers=(.78, .34, .40, 1)); w.emit()
    s = Shape("Yard_Fence"); K.iron_fence(s, (-7.15, -.18), (XW - .30, -.18), Z, h=1.9, step=.13, post=1.75); s.emit()
    s = Shape("Yard_Things")
    for i, (x, y) in enumerate(((-5.9, 2.55), (-5.35, 2.60))): WK.drum(s, x, y, Z + .02, ((.30, .36, .34, 1), (.44, .24, .14, 1))[i], lid=i == 0)
    WK.pallet(s, -4.35, 2.25, Z + .02, 4, load='blocks', seed=4); s.emit()


# ── our own building from outside ──────────────────────────────────
def facade():
    g = random.Random(12); col, tr = (.52, .29, .21, 1), (.70, .64, .52, 1); H = lambda z: z - Z
    F = O.Shape(O._house_frame(0., YS - .35, Z, '-Y')); a, b = XW - .245, 7.2
    gr = [(.05, 0, 2.5, 2.75), (4.55, 0, 2.5, 2.75)]; up = [(AC, H(.81), .78, .98), (LEAD, H(.94), .70, 1.06), (4.60, H(.85), 1.10, 1.40)]
    O._wall(F, a, b, 0, H(TOP), gr + up, 'brick', col, 2, g)
    for u, z, w, h in up: F.box(u - w / 2 - .12, u + w / 2 + .12, 0., .09, z - .12, z, tr, skip=('-v',)); F.box(u - w / 2 - .14, u + w / 2 + .14, 0., .06, z + h, z + h + .22, tr, skip=('-v',))
    for u, z, w, h in gr:
        F.box(u - w / 2, u + w / 2, -.36, -.30, 0, h, (.20, .25, .22, 1)); F.box(u - w / 2 - .18, u + w / 2 + .18, 0, .10, h, h + .30, tr, skip=('-v',)); [F.box(u - w / 2 + w * i / 12 + .006, u - w / 2 + w * (i + 1) / 12 - .006, -.30, -.27, .04, h - .02, shade((.25, .32, .28, 1), g.uniform(.85, 1.15))) for i in range(12)]; [F.box(u - w / 2 + .05, u + w / 2 - .05, -.27, -.25, z_, z_ + .12, IRON) for z_ in (.5, 2.1)]; F.sheet([(u - w / 2, 0, 0), (u - w / 2, -.36, 0), (u - w / 2, -.36, h), (u - w / 2, 0, h)], [[0, 1, 2, 3]], shade(col, .9), (1, 0, 0)); F.sheet([(u + w / 2, 0, 0), (u + w / 2, -.36, 0), (u + w / 2, -.36, h), (u + w / 2, 0, h)], [[0, 1, 2, 3]], shade(col, .9), (-1, 0, 0)); F.sheet([(u - w / 2, 0, h), (u + w / 2, 0, h), (u + w / 2, -.36, h), (u - w / 2, -.36, h)], [[0, 1, 2, 3]], shade(col, .8), (0, 0, -1))
    F.box(a - .02, b + .02, 0, .14, H(TOP) - .5, H(TOP) - .32, tr, skip=('-v',)); F.box(a - .04, b + .04, -.3, .2, H(TOP), H(TOP) + .1, tr); [F.box(u, u + .16, 0, .12, H(TOP) - .78, H(TOP) - .5, shade(col, 1.12), skip=('-v',)) for u in [a + .2 + .42 * i for i in range(21)]]; F.box(a, b, 0, .07, 3.05, 3.2, tr, skip=('-v',))
    F.emit("Out_Facade_Street")
    F = O.Shape(O._house_frame(XW - .25, 0., Z, '-X')); O._wall(F, -YN, .25, 0, H(TOP), [(-DW, H(0.), .86, 2.08)], 'brick', shade(col, .95), 2, g); F.box(-DW - .6, -DW + .6, 0, .08, H(2.12), H(2.34), tr, skip=('-v',)); F.emit("Out_Facade_Yard")
    F = O.Shape(O._house_frame(0., YN, Z, '-Y')); O._wall(F, -7.2, XW - .25, 0, H(TOP), [], 'brick', shade(col, .9), 2, g); F.box(-7.2, XW - .25, 0, .12, H(TOP) - .1, H(TOP) + .1, tr, skip=('-v',)); F.emit("Out_Facade_Warehouse")
    s = Shape("Out_Roof", 40); s.box((2.61, 1.5, TOP - .08), (9.2, 3.0, .12), (.24, .24, .24, 1), ch=0); [s.box(((xa + xb) / 2, (ya + yb) / 2, TOP + .25), (xb - xa, yb - ya, .10), (.26, .26, .25, 1), ch=0) for xa, xb, ya, yb in ((-7.2, 7.2, YN, 8.38), (-7.2, 7.2, 10.42, 16.25), (-7.2, -4.13, 8.38, 10.42), (-2.47, 2.47, 8.38, 10.42), (4.13, 7.2, 8.38, 10.42))]
    s.emit()
    for k, x in ((-1, -7.27), (1, 7.27)):
        F = O.Shape(O._house_frame(x, 0., Z, '-X' if k < 0 else '+X')); u = lambda q: -q if k < 0 else q; lo, hi = sorted((u(YN if k < 0 else -.25), u(16.27))); hs = [(u(c), 3.3, 2.0, 3.4) for c in (5.6, 9.6, 13.6)]; O._wall(F, lo, hi, 0, H(TOP) + .5, hs, 'brick', shade(col, .92), 1, g)
        for c, z, w, h in hs: F.box(c - w / 2 - .1, c + w / 2 + .1, 0, .08, z - .14, z, tr, skip=('-v',))
        F.emit(f"Out_Side_{'W' if k < 0 else 'E'}")
    F = O.Shape(O._house_frame(0., 16.27, Z, '+Y')); hs = [(4.5, 2.2, 2.6, 4.4), (-4.5, 2.2, 2.6, 4.4), (0., 0., 3.2, 3.5), (0., 4.6, 3.2, 2.2)]; O._wall(F, -7.27, 7.27, 0, H(TOP) + .5, hs, 'brick', shade(col, .92), 2, g); F.emit("Out_Back")


# ── the warehouse ──────────────────────────────────────────────────
def scrawl(s, u, z, size, col, seed, n=5, w=.05, lift=.006):
    """what people sprayed on a wall frame, none of it letters: crosses in rays, eyes, hearts, crowns, flames, stars; n=0: a line of looping
    hand that runs along and says nothing"""
    g = random.Random(seed); x = u; C = lambda cx, cz, r, a0=0., a1=6.2832, k=14, f=1.: [(cx + r * math.cos(lerp(a0, a1, i / k)), cz + r * f * math.sin(lerp(a0, a1, i / k))) for i in range(k + 1)]
    def put(P, ww=w, j=[0]): j[0] += 1; s.ribbon([(x + p * size, z + q * size) for p, q in P], ww, lambda a_, b_: (a_, 0, b_), col, lift=lift + .0004 * (j[0] % 5), t=.004, out=(0, -1, 0))
    if n == 0:
        L = 5.5; P = [(t_ * L / 90 + .22 * math.sin(t_ * .9), .5 + (.30 + .16 * math.sin(t_ * .23 + seed)) * math.cos(t_ * .9)) for t_ in range(91)]; put(P); return
    for i in range(n):
        k = (seed + i * 5) % 7
        if k == 0: put([(.5, 0), (.5, 1)]); put([(.18, .66), (.82, .66)]); [put([(.5 + .34 * math.cos(a), .66 + .34 * math.sin(a)), (.5 + .52 * math.cos(a), .66 + .52 * math.sin(a))], w * .6) for a in (.5, 1.05, 2.1, 2.65, 3.7, 5.7)]
        elif k == 1: put([(0, .5)] + [(t_ / 10, .5 + .30 * math.sin(math.pi * t_ / 10)) for t_ in range(1, 11)]); put([(0, .5)] + [(t_ / 10, .5 - .30 * math.sin(math.pi * t_ / 10)) for t_ in range(1, 11)]); put(C(.5, .5, .15)); [put([(.5 + d, .84), (.5 + d * 1.5, 1.05)], w * .6) for d in (-.3, -.1, .1, .3)]
        elif k == 2: put([(.5, .05), (.12, .45), (.05, .7), (.2, .9), (.4, .88), (.5, .72), (.6, .88), (.8, .9), (.95, .7), (.88, .45), (.5, .05)]); put([(-.1, .25), (1.1, .78)], w * .7)
        elif k == 3: put([(.05, .2), (0, .8), (.25, .5), (.5, .95), (.75, .5), (1, .8), (.95, .2), (.05, .2)]); [put(C(a, b, .05, k=8), w * .6) for a, b in ((0, .88), (.5, 1.03), (1, .88))]
        elif k == 4: put([(.5, 0), (.2, .15), (.12, .42), (.3, .62), (.28, .85), (.46, .68), (.55, 1.05), (.7, .7), (.84, .78), (.9, .4), (.78, .12), (.5, 0)]); put([(.5, .08), (.38, .28), (.5, .5), (.62, .28), (.5, .08)], w * .7)
        elif k == 5: put([(.5 + .5 * math.cos(1.5708 + 2.5133 * j), .5 + .5 * math.sin(1.5708 + 2.5133 * j)) for j in range(6)])
        else: put([(.5 + .045 * j * math.cos(j * .62), .5 + .045 * j * math.sin(j * .62)) for j in range(1, 12)]); put([(.9, .2), (1.0, .0)], w * .6)
        for _ in range(2): q = g.uniform(.2, .8); s.box((x + q * size, -lift / 2, z + .1 * size - size * .2), (w * .2, lift, size * g.uniform(.2, .5)), col, ch=0)
        x += size * 1.22


def warehouse():
    x0, x1, y0, y1 = -7.0, 7.0, YN + .30, 16.0; BRK = (.50, .29, .21, 1); g = random.Random(41); H = TOP - Z
    WIN = {'W': [(5.6, 3.3, 2.0, 3.4), (9.6, 3.3, 2.0, 3.4), (13.6, 3.3, 2.0, 3.4)], 'E': [(5.6, 3.3, 2.0, 3.4), (9.6, 3.3, 2.0, 3.4), (13.6, 3.3, 2.0, 3.4)], 'N': [(-4.5, 2.2, 2.6, 4.4), (4.5, 2.2, 2.6, 4.4), (0., 0., 3.2, 3.5), (0., 4.6, 3.2, 2.2)]}
    def side(k): return {'W': ('+X', x0, 0., -1), 'E': ('-X', x1, 0., 1), 'N': ('-Y', 0., y1, 1), 'S': ('+Y', 0., y0, -1)}[k]
    for k in 'WENS':
        fr, cx, cy, sg = side(k); F = O.Shape(O._house_frame(cx, cy, Z, fr)); a, b = (y0, y1) if k in 'WE' else (x0, x1)
        u = (lambda q: q) if k == 'N' else (lambda q: -q) if k in 'SE' else (lambda q: q); lo, hi = sorted((u(a), u(b)))
        hs = [(u(c), z, w, h) for c, z, w, h in WIN.get(k, [])] if k != 'S' else [(u(LOOK), 1.0 - Z, 1.40, .90)]
        O._wall(F, lo, hi, 0, H + .22, hs, 'brick', shade(BRK, .92 if k in 'NS' else 1.), 2, g)
        for (c, z, w, h) in hs if k != 'S' else ():                          # deep sides, a steel sash, a stone sill
            for e in (-1, 1): F.sheet([(c + e * w / 2, 0, z), (c + e * w / 2, -.26, z), (c + e * w / 2, -.26, z + h), (c + e * w / 2, 0, z + h)], [[0, 1, 2, 3]], shade(BRK, .9), (-e, 0, 0))
            F.sheet([(c - w / 2, 0, z + h), (c + w / 2, 0, z + h), (c + w / 2, -.26, z + h), (c - w / 2, -.26, z + h)], [[0, 1, 2, 3]], shade(BRK, .75), (0, 0, -1))
            if z > 0:
                F.box(c - w / 2 - .1, c + w / 2 + .1, -.26, .06, z - .14, z, (.60, .56, .48, 1)); nx, nz = int(w / .5), int(h / .55)
                for i in range(nx + 1): q = lerp(c - w / 2 + .02, c + w / 2 - .02, i / nx); F.box(q - .018, q + .018, -.20, -.15, z, z + h, (.20, .24, .22, 1))
                for j in range(nz + 1): q = lerp(z + .02, z + h - .02, j / nz); F.box(c - w / 2, c + w / 2, -.195, -.155, q - .016, q + .016, (.20, .24, .22, 1))
        for c in ((y0 + .6, 7.6, 11.6, y1 - .5) if k in 'WE' else (-6.4, -2.35, 2.35, 6.4) if k == 'N' else ()): F.box(u(c) - .32, u(c) + .32, 0, .16, 0, H - .9, shade(BRK, 1.06), skip=('-v',)); F.box(u(c) - .38, u(c) + .38, 0, .22, H - .9, H - .7, (.60, .54, .44, 1), skip=('-v',))
        F.emit(f"WH_Wall_{k}")
    gl = Shape("WH_Window_Glass"); r = random.Random(3)
    for k in 'WEN':
        for c, z, w, h in WIN[k]:
            if z == 0: continue
            nx, nz = int(w / .5), int(h / .55)
            for i in range(nx):
                for j in range(nz):
                    if r.random() < .07: continue
                    a, b = c - w / 2 + w * (i + .5) / nx, Z + z + h * (j + .5) / nz; d = .175; p = {'W': (x0 - d, a, b), 'E': (x1 + d, a, b), 'N': (a, y1 + d, b)}[k]; gl.box(p, (.005, w / nx, h / nz) if k in 'WE' else (w / nx, .005, h / nz), (.70, .76, .74, .16) if r.random() < .8 else (.62, .62, .54, .45), ch=0)
    gl.emit()
    # paint on the brick: layer over layer
    s = Shape("WH_Graffiti", 60); cs = ((.70, .20, .26, 1), (.18, .42, .62, 1), (.84, .68, .18, 1), (.88, .86, .80, 1), (.16, .16, .17, 1), (.30, .52, .32, 1), (.52, .30, .56, 1), (.80, .44, .16, 1))
    with W.on_wall(s, 'W', x0 + .005, Z):
        for i, (u, z, q, c, n, w) in enumerate(((4.2, 1.5, 1.3, 0, 2, .12), (4.2, .9, .5, 3, 0, .035), (8.0, 1.6, 1.25, 1, 2, .11), (8.1, .8, .6, 4, 0, .045), (12.0, 1.5, 1.3, 5, 2, .12), (12.1, .7, .55, 3, 0, .035), (4.4, .35, .45, 2, 4, .035), (8.2, .3, .4, 7, 4, .04))): scrawl(s, u, z, q, cs[c], 10 + i, n, w, .005 + .0006 * i)
    with W.on_wall(s, 'E', x1 - .005, Z):
        for i, (u, z, q, c, n, w) in enumerate(((-7.3, 1.6, 1.3, 2, 2, .12), (-11.3, 1.5, 1.35, 6, 2, .12), (-7.3, .7, .6, 3, 0, .04), (-15.2, 1.6, 1.2, 1, 2, .11), (-11.2, .6, .55, 4, 0, .035), (-15.3, .6, .6, 0, 0, .045), (-7.2, .25, .4, 7, 5, .035))): scrawl(s, u, z, q, cs[c], 40 + i, n, w, .005 + .0006 * i)
    with W.on_wall(s, 'N', y1 - .005, Z):
        for i, (u, z, q, c, n, w) in enumerate(((-5.9, .9, 1.1, 5, 2, .10), (3.2, .9, 1.1, 0, 2, .10), (3.1, .3, .45, 3, 0, .03), (-5.9, .2, .5, 2, 0, .03))): scrawl(s, u, z, q, cs[c], 70 + i, n, w, .005 + .0006 * i)
    s.emit()
    # the floor: old concrete in bays, patched; the roof: king-post trusses, purlins, boards, two skylights
    s = Shape("WH_Ground_Floor", 40)
    for i in range(4):
        for j in range(4): s.box((x0 + 3.5 * (i + .5), lerp(y0, y1, (j + .5) / 4), Z - .05), (3.5 - .012, (y1 - y0) / 4 - .012, .10), shade((.47, .45, .41, 1), g.uniform(.88, 1.08)), ch=.004)
    s.box((0, (y0 + y1) / 2, Z - .09), (14, y1 - y0, .06), (.24, .23, .21, 1), ch=0); s.emit()
    s = Shape("WH_Roof", 40); T = (.26, .20, .15, 1)
    for y in (5.2, 8.0, 10.8, 13.6):
        s.box((0, y, TOP - 1.10), (14, .20, .28), T, ch=.02); [s.bar((k * 6.95, y, TOP - 1.05), (0, y, TOP + .02), .18, .22, T) for k in (-1, 1)]; s.box((0, y, TOP - .50), (.20, .20, 1.05), T, ch=.02)
        for k in (-1, 1): s.bar((k * .1, y, TOP - .92), (k * 3.3, y, TOP - .56), .14, .14, shade(T, 1.1)); s.rod((k * 3.4, y, TOP - .98), (k * 3.4, y, TOP - .5), .016, IRON, 6); s.box((k * 6.75, y, TOP - 1.30), (.5, .18, .14), shade(T, .9), ch=.01); s.box((k * .01, y + k * .115, TOP - 1.10), (.5, .014, .24), IRON, ch=0)
    SK = ((-3.3, 9.4), (3.3, 9.4))
    for i in range(33):
        y = lerp(y0, y1, (i + .5) / 33)
        for xa, xb in ((x0, x1),) if not any(abs(y - q) < 1.0 for _, q in SK) else ((x0, -4.1), (-2.5, 2.5), (4.1, x1)): s.box(((xa + xb) / 2, y, TOP + .16), (xb - xa, (y1 - y0) / 33 - .012, .04), shade((.34, .27, .20, 1), g.uniform(.8, 1.15)), ch=0)
    for x in (-5.8, -4.3, -2.3, -.8, .8, 2.3, 4.3, 5.8): s.box((x, (y0 + y1) / 2, TOP + .08), (.10, y1 - y0, .12), shade(T, 1.1), ch=0)
    for x, y in SK: [s.box((x + k * .80, y, TOP + .25), (.05, 2.0, .25), STEEL, ch=0) for k in (-1, 0, 1)]; [s.box((x, y + k * .98, TOP + .25), (1.6, .05, .25), STEEL, ch=0) for k in (-1, 1)]
    s.emit(); s = Shape("WH_Skylight_Glass"); [s.box((x, y, TOP + .36), (1.62, 2.0, .01), (.80, .84, .82, .35), ch=0) for x, y in SK]; s.emit()
    # the great doors to the back: one leaf shut, one rolled aside
    s = Shape("WH_Back_Doors"); c = (.30, .36, .33, 1); s.rod((-3.6, y1 - .14, Z + 3.62), (1.7, y1 - .14, Z + 3.62), .035, IRON, 8)
    for u in (-2.55, -.80 + 1.66):
        for i in range(8): s.box((u - .74 + .21 * i, y1 - .14, Z + 1.77), (.20, .05, 3.5), shade(c, g.uniform(.85, 1.15)), ch=.004)
        for z in (.35, 1.8, 3.3): s.box((u, y1 - .185, Z + z), (1.66, .04, .16), shade(c, .85), ch=.005)
        s.bar((u - .75, y1 - .185, Z + .42), (u + .75, y1 - .185, Z + 1.74), .14, .035, shade(c, .85)); [s.box((u + k * .55, y1 - .14, Z + 3.58), (.06, .03, .30), IRON, ch=0) for k in (-1, 1)]
    s.emit()


def beam_and_crew():
    # THE CYPRESS BEAM on its two hoists, one end higher than the other
    s = Shape("Cypress_Beam", 50); g = random.Random(17); c = (.58, .42, .27, 1); L = 6.0
    with s.at((.4, 8.45, Z + 3.35), 2.5, pitch=3.4):
        R = [[(-L / 2 + L * i / 24, a * (.165 + .012 * noise(i * .6, a * 3, 2)) + .02 * math.sin(i * .35), b * (.18 + .014 * noise(i * .5, b * 3, 5)) + .015 * math.sin(i * .22)) for a, b in ((-1, -.8), (-.8, -1), (.8, -1), (1, -.8), (1, .1), (1, .8), (.8, 1), (-.8, 1), (-1, .8), (-1, .1))] for i in range(25)]; s.loft(R, c)
        for i in range(70): u, k = g.uniform(-2.9, 2.9), g.choice((-1, 1)); s.box((u, k * .172, g.uniform(-.12, .12)), (g.uniform(.1, .5), .016, .010), shade(c, .72), pitch=g.uniform(-4, 4), ch=0)
        for u in (-1.9, -.5, 1.1, 2.3): s.box((u, -.175, 0), (.22, .016, .13), (.20, .14, .09, 1), ch=0); s.box((u + .02, .0, .186), (.10, .14, .016), (.20, .14, .09, 1), ch=0); s.rod((u + .3, -.20, .05), (u + .3, -.16, .05), .014, RUST, 6)
    s.emit(); q = math.radians(3.4)
    for k, e in enumerate((-1, 1)):
        x = .4 + e * 2.35; z = Z + 3.35 - e * math.tan(q) * 2.35; y = 8.45 + e * .10; s = Shape(f"Cypress_Beam_Hoist_{k}"); s.tube([(x, y - .19, z - .20), (x, y - .20, z + .2), (x, y, z + .46), (x, y + .20, z + .2), (x, y + .19, z - .20)], .020, (.66, .56, .30, 1), 7); s.tube([(x, y + .19, z - .20), (x, y - .19, z - .20)], .020, (.66, .56, .30, 1), 7)
        s.tube([(x + .03 * math.cos(a), y, z + .49 + .04 * math.sin(a)) for a in [.5 + 5.2 * i / 10 for i in range(11)]] + [(x, y, z + .66)], .012, IRON, 6); s.box((x, y, z + .74), (.20, .17, .26), (.76, .58, .12, 1), ch=.03); s.lathe([(0, -.11), (.10, -.10), (.11, -.02), (.11, .02), (.10, .10), (0, .11)], (.66, .48, .10, 1), 18, 'y', (x, y, z + .76)); hz = TOP - 1.43; s.box((x, 9.4, TOP - 1.325), (.014, 3.5, .17), RUST, ch=0); [s.box((x, 9.4, TOP - 1.325 + o), (.13, 3.5, .016), RUST, ch=0) for o in (-.085, .077)]      # an old joist slung under two trusses takes the hoists
        def chain(xa, ya, za, zb):
            n = int((zb - za) / .075); [s.tube([(xa + (.016 * math.cos(a) if i % 2 else 0), ya + (0 if i % 2 else .016 * math.cos(a)), za + .075 * i + .037 + .042 * math.sin(a)) for a in [6.2832 * j / 8 for j in range(8)]], .0055, IRON, 4, loop=True) for i in range(n)]
        chain(x, y, z + .88, hz); chain(x + .07, y + .09, Z + 1.1, z + .7); chain(x - .07, y + .09, Z + 1.1, z + .7); s.box((x, y, hz + .01), (.09, .40, .05), IRON, ch=.005); s.emit()
    bx = .4
    for k, e in enumerate((-1, 1)):                       # an A ladder at each end
        s = Shape(f"Ladder_{k}"); c = (.72, .60, .36, 1)
        with s.at((bx + e * 2.95, 8.55, Z), 90 + 8 * e):
            for f in (-1, 1):
                for v in (-.25, .25): s.bar((f * .62, v * 1.15, 0), (f * .06, v * .8, 2.9), .04, .075, c if f > 0 else shade(c, .85))
                for i in range(1, 9 if f > 0 else 4): h = (.33 if f > 0 else .9) * i; a = h / 2.9; s.box((f * lerp(.62, .06, a), 0, h), (.09 if f > 0 else .04, lerp(.56, .40, a), .025), shade(c, .9), ch=.004)
            s.box((0, 0, 2.92), (.26, .46, .03), c, ch=.006); [s.bar((-.38, v, 1.2), (.38, v, 1.2), .015, .004, STEEL) for v in (-.25, .25)]
        s.emit()
    # the crew's table on sawhorses: radio, cooler, cut list, saw; they are out on their lunch
    s = Shape("Sawhorses"); c = (.66, .52, .34, 1)
    for x in (1.75, 3.15): s.box((x, 6.3, Z + .77), (.09, .95, .09), c, ch=.005); [s.bar((x + a * .24, 6.3 + b * .40, Z), (x + a * .03, 6.3 + b * .30, Z + .76), .07, .035, c) for a in (-1, 1) for b in (-1, 1)]; [s.bar((x - .17, 6.3 + b * .375, Z + .28), (x + .17, 6.3 + b * .375, Z + .28), .05, .02, c) for b in (-1, 1)]
    for i in range(4): s.box((2.45, 6.00 + .20 * i, Z + .835), (2.2, .192, .038), shade((.70, .56, .38, 1), .88 + .07 * (i % 3)), yaw=.4 * (i - 1.5), ch=.003)
    s.emit(); m = B.Mass("Crew_Radio")
    with m.at(0, 0, Z + .856): B.radio(m, 2.05, 6.38, 0, yaw=.2, col=(.28, .29, .31, 1))
    m.done(); s = Shape("Crew_Lunch")
    s.box((2.95, 6.30, Z + .965), (.44, .28, .22), (.72, .19, .17, 1), ch=.03); s.box((2.95, 6.30, Z + 1.095), (.46, .30, .045), (.88, .86, .80, 1), ch=.015); s.tube([(2.74, 6.15, Z + 1.06), (2.74, 6.13, Z + 1.14), (3.16, 6.13, Z + 1.14), (3.16, 6.15, Z + 1.06)], .012, (.86, .84, .80, 1), 6)
    with s.at((2.42, 6.18, Z + .855), 24): s.box((0, .05, .05), (.30, .10, .09), (.80, .44, .14, 1), ch=.02); s.lathe([(.088, -.012), (.092, -.012), (.092, .012), (.088, .012)], STEEL, 22, 'x', (-.10, -.02, .062)); s.tube([(.12, .05, .08), (.06, .05, .16), (-.06, .05, .155), (-.10, .05, .10)], .016, IRON, 7)
    for i, (x, y) in enumerate(((2.60, 6.52), (2.69, 6.58), (1.70, 6.12))): s.lathe([(0, 0), (.028, 0), (.033, .008), (.033, .108), (.027, .120), (0, .119)], ((.70, .16, .14, 1), (.78, .78, .76, 1), (.20, .36, .58, 1))[i], 16, 'z', (x, y, Z + .855))
    for i, (x, y) in enumerate(((1.1, 5.2), (1.75, 5.05), (3.6, 5.3))): s.lathe([(.15, 0), (.155, .01), (.145, .36), (.155, .37), (.15, .385), (.135, .375), (.135, .36), (0, .36)], ((.84, .82, .76, 1), (.80, .46, .14, 1), (.84, .82, .76, 1))[i], 22, 'z', (x, y, Z))
    D.crumpled(s, 1.9, 5.5, Z, r=.06, seed=3, col=(.80, .80, .80, 1)); s.box((2.0, 5.3, Z + .12), (.16, .11, .24), (.64, .50, .32, 1), yaw=20, ch=.01); s.emit()
    s = Shape("Work_Light"); X, Y = 4.15, 8.9; [s.tube([(X, Y, Z + .95), (X + .55 * math.cos(a), Y + .55 * math.sin(a), Z + .02)], .014, (.80, .60, .12, 1), 7) for a in (.4, 2.5, 4.6)]; s.tube([(X, Y, Z + .6), (X, Y, Z + 1.95)], .016, STEEL, 8); s.box((X, Y, Z + 1.95), (.70, .04, .04), (.80, .60, .12, 1), ch=.004)
    for k in (-1, 1):
        with s.at((X + k * .24, Y - .02, Z + 2.07), 14 * k + 25, roll=12): s.box((0, .02, 0), (.27, .10, .21), (.84, .64, .12, 1), ch=.02); s.box((0, -.034, 0), (.24, .01, .18), (.98, .92, .72, 1), ch=0); [s.box((u, -.043, 0), (.005, .022, .20), STEEL, ch=0) for u in (-.08, 0, .08)]
    s.tube([(X, Y, Z + 1.9), (X + .1, Y + .2, Z + .5), (X + .6, Y + .4, Z + .012), (5.6, 10.5, Z + .012), (6.9, 11.0, Z + .012)], .008, (.82, .44, .12, 1), 6); s.emit()


def salvage():
    g = random.Random(23); s = Shape("Salvage_Doors"); cs = ((.40, .46, .42, 1), (.52, .38, .24, 1), (.66, .60, .48, 1), (.30, .36, .44, 1), (.48, .24, .18, 1), (.58, .50, .36, 1))
    for i, c in enumerate(cs):                            # old doors leaning in a row on the west wall, shutters after them
        with s.at((-6.60 + .085 * i, 4.55 + .05 * i, Z), 90): 
            with s.at((0, 0, 0), 0, roll=-9): W.louvre_door(s, 0, .84 + .03 * (i % 3), 2.0 + .07 * (i % 4), c)
    for i in range(5):
        with s.at((-6.62 + .07 * i, 6.55, Z), 90):
            with s.at((0, 0, 0), 0, roll=-7): h = 2.3; c = shade((.24, .38, .32, 1), .8 + .1 * i); [s.box((u, 0, h / 2), (.055, .034, h), c, ch=.003) for u in (-.22, .22)]; [s.box((0, 0, z), (.40, .034, .08), c, ch=.003) for z in (.06, h / 2, h - .05)]; [s.box((0, 0, .15 + .062 * j), (.39, .040, .010), shade(c, 1.1), roll=32, ch=0) for j in range(33) if abs(.15 + .062 * j - h / 2) > .06]
    s.emit(); s = Shape("Salvage_Planks")
    for l in range(6):
        for j in range(5 - (l > 4)): s.box((-4.0 + g.uniform(-.2, .2), 11.6 + .21 * j, Z + .12 + .062 * l), (g.uniform(2.9, 3.9), .195, .045), shade(g.choice(((.52, .40, .28, 1), (.44, .32, .22, 1), (.60, .48, .36, 1))), g.uniform(.8, 1.15)), yaw=g.uniform(-1.5, 1.5), ch=.004)
        if l < 5: [s.box((u, 12.0, Z + .149 + .062 * l), (.05, 1.1, .016), PALE, ch=0) for u in (-5.1, -3.9, -2.8)]
    [s.box((u, 12.0, Z + .05), (.10, 1.15, .10), WOODD, ch=.005) for u in (-5.1, -3.9, -2.8)]
    for i in range(9): s.bar((-1.0 + .16 * i, 15.1 + .05 * (i % 3), Z), (-1.4 + .16 * i - 1.0, 15.78, Z + 3.0 + .2 * (i % 4)), .19, .045, shade((.50, .38, .26, 1), .8 + .05 * (i * 5 % 7))) if i < 0 else None
    s.emit(); s = Shape("Salvage_Tub", 50); c = (.90, .88, .82, 1)
    with s.at((4.5, 12.5, Z), 24):
        E = lambda a, b, z, d=0.: [(a * math.cos(t) * (1.12 if math.cos(t) > 0 else 1.) + d, b * math.sin(t), z + (.09 * max(0., math.cos(t)) ** 2 if z > .5 else 0)) for t in [6.2832 * i / 30 for i in range(30)]]
        s.loft([E(.40, .22, .17), E(.58, .30, .22), E(.68, .345, .40), E(.72, .365, .60), E(.76, .40, .615), E(.77, .41, .635), E(.75, .39, .65), E(.70, .345, .635), E(.655, .325, .42), E(.55, .27, .25), E(.36, .18, .205)], c)
        for a, b in ((-.42, -.2), (-.42, .2), (.46, -.2), (.46, .2)): s.tube([(a, b, .22), (a * 1.1, b * 1.25, .16), (a * 1.05, b * 1.2, .07), (a * 1.16, b * 1.36, .025)], [.035, .045, .03, .045], (.62, .46, .22, 1), 8)
    s.emit(); m = B.Mass("Salvage_Crates")
    for i, (x, y, z, w) in enumerate(((5.5, 4.6, 0, .62), (6.25, 4.7, 0, .70), (5.75, 4.65, .50, .60), (6.3, 5.5, 0, .62))): B.carton(m, x, y, Z + z, w, .52, .50, yaw=g.uniform(-.15, .15), col=(.60, .48, .32, 1), open_=i == 3)
    m.done(); s = Shape("Salvage_Iron")                   # balcony panels, columns, mantels, bricks on pallets, a claw of pipe
    for i in range(4):
        with s.at((6.55 - .09 * i, 8.0 + .06 * i, Z), 90):
            with s.at((0, 0, 0), 0, roll=8): lace(s, -.75, .75, .02, .95, RUST if i % 2 else IRON)
    for i in range(3): s.lathe([(.10, 0), (.10, .18), (.075, .22), (.062, .4), (.058, 2.6), (.085, 2.66), (.12, 2.8), (.12, 2.9)], ((.32, .34, .32, 1), RUST, (.40, .40, .36, 1))[i], 16, 'y', (5.0 + .27 * i, 13.0, Z + .12)) if i < 2 else None
    for x, y, w_ in ((-3.2, 14.9, 'blocks'), (3.9, 14.6, None), (-5.6, 14.4, 'sacks')): WK.pallet(s, x, y, Z, g.uniform(-8, 8), load=w_, seed=int(x * 3 + 20))
    for l in range(7):
        for a in range(4):
            for b in range(8):
                if l == 6 and (a + b) % 3: continue
                s.box((3.9 - .40 + .26 * a + (.02 if l % 2 else 0), 14.6 - .42 + .12 * b, Z + .165 + .07 * l), (.23, .108, .064), shade(g.choice(BRICKS), g.uniform(.8, 1.1)), ch=0)
    for i, y in enumerate((10.1, 10.35)):                 # two mantelpieces against the east wall
        with s.at((6.66 - .16 * i, y + .5, Z), -90):
            with s.at((0, 0, 0), 0, roll=-5): c = ((.78, .74, .64, 1), (.34, .24, .16, 1))[i]; [s.box((u, 0, .55), (.24, .10, 1.10), c, ch=.012) for u in (-.68, .68)]; s.box((0, 0, 1.16), (1.62, .12, .26), c, ch=.012); s.box((0, -.03, 1.32), (1.80, .22, .05), shade(c, 1.08), ch=.012); [s.box((u, -.06, .55), (.12, .03, .86), shade(c, .9), ch=.01) for u in (-.68, .68)]
    for i in range(7): s.rod((-6.7 + .1 * (i % 4), 8.2, Z + .06 + .09 * (i // 4)), (-6.68 + .1 * (i % 4), 11.2, Z + .06 + .09 * (i // 4)), .042, ((.50, .30, .18, 1), STEEL)[i % 2], 10)
    s.emit(); s = Shape("Rubble", 40)
    for i in range(70): a = g.uniform(0, 6.28); d = abs(g.gauss(0, .55)); s.lump((-1.9 + d * math.cos(a) * 1.3, 14.2 + d * math.sin(a), Z + .02 + .3 * max(0., 1 - d)), g.uniform(.04, .12), g.choice(BRICKS + (PLASTER, MORTAR)), k=.8, noise=.3, seed=i, n=6, m=4)
    s.lump((-1.9, 14.2, Z), .9, (.52, .44, .36, 1), k=.35, noise=.2, seed=4, n=18, m=8, floor=Z - .01); s.emit()
    litter()


def litter():
    """the rest of what they have carried in, close under the lookout and down the middle"""
    g = random.Random(61); s = Shape("Salvage_Radiators")
    for i, (x, y, yw, n) in enumerate(((-4.3, 4.0, 4, 14), (-4.2, 4.42, -3, 11), (-2.6, 4.1, 8, 9))):
        with s.at((x, y, Z), yw): D.radiator(s, n=n, h=.72, col=((.66, .64, .58, 1), (.52, .34, .24, 1), (.60, .62, .58, 1))[i])
    s.emit(); s = Shape("Salvage_Windows")                # old sashes flat on battens, their glass in them
    for i in range(6):
        with s.at((-2.4 + g.uniform(-.06, .06), 7.1 + g.uniform(-.06, .06), Z + .07 + .058 * i), 12 + g.uniform(-4, 4)):
            c = shade(((.80, .78, .70, 1), (.36, .44, .40, 1), (.60, .46, .32, 1))[i % 3], g.uniform(.85, 1.1)); [s.box((u, 0, 0), (.07, 1.5, .045), c, ch=.004) for u in (-.42, .42)]; [s.box((0, v, 0), (.80, .07 if abs(v) > .5 else .03, .045), c, ch=.004) for v in (-.72, -.24, .24, .72)]; s.box((0, 0, 0), (.03, 1.42, .04), c, ch=.003); s.box((0, 0, 0), (.80, 1.42, .004), (.50, .58, .58, 1), ch=0)
    s.box((-2.4, 6.7, Z + .022), (1.0, .06, .044), PALE, ch=0); s.box((-2.4, 7.5, Z + .022), (1.0, .06, .044), PALE, ch=0); s.emit()
    s = Shape("Salvage_Spool", 40); X, Y = -.6, 11.2
    for k in (0., .62): s.lathe([(.06, k), (.52, k), (.52, k + .05), (.06, k + .05)], (.60, .47, .31, 1), 28, 'z', (X, Y, Z), loop=True)
    s.lathe([(.20, .05), (.34, .07), (.35, .30), (.34, .58), (.20, .62)], (.14, .14, .15, 1), 24, 'z', (X, Y, Z)); [s.ring if False else s.tube([(X + .355 * math.cos(a), Y + .355 * math.sin(a), Z + .09 + .05 * j) for a in [6.2832 * i / 20 for i in range(20)]], .022, (.12, .12, .13, 1), 5, loop=True) for j in range(10)]; s.emit()
    s = Shape("Salvage_Bar", 40); c = (.36, .22, .13, 1)  # the front of an old bar, waiting to be one again
    with s.at((1.9, 11.9, Z), -7):
        s.box((0, 0, .50), (3.6, .55, .98), c, ch=.01); s.box((0, -.02, 1.02), (3.8, .78, .07), shade(c, 1.25), ch=.02); s.box((0, -.30, .07), (3.64, .08, .14), shade(c, .8), ch=.01)
        for i in range(6): u = -1.5 + .6 * i; s.box((u, -.285, .56), (.50, .03, .70), shade(c, 1.15), ch=.008); s.box((u, -.302, .56), (.36, .03, .54), shade(c, .9), ch=.010)
        for i in range(7): s.lathe([(.05, .14), (.045, .18), (.03, .24), (.036, .55), (.03, .86), (.05, .92), (.055, .97)], shade(c, 1.2), 12, 'z', (-1.8 + .6 * i, -.33, 0))
        D.drape(s, .35, 1.55, [(-.47, .46), (-.44, .80), (-.42, 1.04), (-.30, 1.075), (.0, 1.08), (.30, 1.075), (.40, 1.04), (.42, .7)], (.62, .58, .48, 1), seed=3, th=.01)
    s.emit(); s = Shape("Loose_Bricks", 40)
    for i in range(60): a, d = g.uniform(0, 6.28), abs(g.gauss(0, .5)); s.box((.9 + d * math.cos(a) * 1.4, 3.95 + abs(d * math.sin(a)) * .8, Z + .036 + .07 * max(0, int(2.6 - d * 3.2))), (.22, .105, .068), shade(g.choice(BRICKS), g.uniform(.8, 1.15)), yaw=g.uniform(0, 180), ch=.004)
    for i in range(16): a, d = g.uniform(0, 6.28), g.uniform(.5, 1.5); D.crumpled(s, -.2 + d * math.cos(a), 9.6 + d * math.sin(a), Z, r=g.uniform(.03, .07), seed=i, col=g.choice((PAPER, (.70, .58, .40, 1), (.60, .62, .62, 1))))
    for i in range(14): x, y = g.uniform(-5, 5), g.uniform(4.5, 14.5); s.box((x, y, Z + .012), (g.uniform(.3, .9), g.uniform(.05, .12), .022), shade(PALE, g.uniform(.7, 1.2)), yaw=g.uniform(0, 180), ch=.002)
    for i, (x, y) in enumerate(((4.9, 7.4), (5.35, 7.55), (5.1, 7.95))): WK.drum(s, x, y, Z, ((.28, .36, .42, 1), (.46, .26, .15, 1), (.40, .42, .38, 1))[i])
    for i in range(7): s.lump((-5.9 + .42 * (i % 3) + g.uniform(-.05, .05), 9.1 + .38 * (i // 3 % 2), Z + .11 + .20 * (i // 6 + (1 if i == 5 else 0))), .27, shade((.74, .70, .60, 1), g.uniform(.85, 1.1)), k=.42, noise=.10, seed=i, n=12, m=6)
    s.emit(); s = Shape("Salvage_Chandelier"); X, Y, H0 = -3.6, 9.4, Z + .46      # taken down and set in its crate
    for x in (-.5, .5): [s.box((X + x, Y, Z + .04 + .14 * j), (.03, 1.0, .10), PALE, ch=.003) for j in range(3)]
    for y in (-.5, .5): [s.box((X, Y + y, Z + .04 + .14 * j), (1.0, .03, .10), PALE, ch=.003) for j in range(3)]
    [s.box((X + a * .47, Y + b * .47, Z + .20), (.05, .05, .40), PALE, ch=.003) for a in (-1, 1) for b in (-1, 1)]; s.lathe([(0, -.46), (.06, -.38), (.03, -.25), (.08, -.12), (.10, 0), (.05, .10), (.03, .25), (.06, .32), (.02, .40), (0, .41)], BRASS, 14, 'z', (X, Y, H0))
    for i in range(8): a = .7854 * i; C = lambda r, z: (X + r * math.cos(a), Y + r * math.sin(a), H0 + z); s.tube([C(.06, .0), C(.20, -.10), (C(.36, -.06)), C(.42, .06)], .012, BRASS, 6); s.lathe([(0, 0), (.045, .01), (.05, .025), (.014, .025), (.014, .12), (0, .12)], (.90, .86, .74, 1), 10, 'z', C(.42, .06))
    s.emit()


# ── the street ─────────────────────────────────────────────────────
def lace(s, u0, u1, z0, z1, col, y=0., r=.009, fine=True):
    """a panel of cast-iron lace in a frame across x: a ring, four leaves and a heart to each bay, between two rails"""
    n = max(1, int(round((u1 - u0) / .36))); w = (u1 - u0) / n; h = z1 - z0; m = (z0 + z1) / 2
    for z in (z0, z1, z0 + h * .12, z1 - h * .12): s.box(((u0 + u1) / 2, y, z), (u1 - u0, .022, .022), col, ch=0)
    for i in range(n + 1): s.box((u0 + w * i, y, m), (.018, .018, h), col, ch=0)
    for i in range(n):
        c = u0 + w * (i + .5); q = h * .76; R = min(w, q) * .20; C = lambda a0, a1, cx, cz, rr, k=7: [(cx + rr * math.cos(lerp(a0, a1, j / k)), y, cz + rr * math.sin(lerp(a0, a1, j / k))) for j in range(k + 1)]
        s.tube(C(0, 6.0, c, m, R, 9), r, col, 4)
        for e in (-1, 1):
            for f in (-1, 1): s.tube([(c + e * R * .7, y, m + f * R * .7), (c + e * w * .30, y, m + f * q * .20), (c + e * w * .42, y, m + f * q * .34), (c + e * w * .26, y, m + f * q * .46), (c + e * w * .10, y, m + f * q * .36), (c + e * w * .20, y, m + f * q * .28)], r, col, 4)
            if fine: s.tube([(c, y, m + e * R), (c, y, m + e * q * .5)], r, col, 4)


HOUSES = []
CW = ((.78, .66, .46, 1), (.56, .64, .60, 1), (.80, .76, .66, 1), (.66, .46, .40, 1), (.50, .58, .66, 1), (.84, .74, .58, 1), (.62, .66, .52, 1), (.74, .56, .44, 1))
SH = ((.16, .30, .24, 1), (.22, .30, .38, 1), (.34, .18, .14, 1), (.18, .22, .20, 1), (.28, .38, .30, 1))


def creole(name, cx, front_y, fr, *, w=8., d=11., wall=CW[0], shut=SH[0], roof=K.ROOFS[0], trim=K.WHITE, kind='gallery', style='brick', seed=1, det=2, z0=.15, bays=None, iron=IRON, lit=()):
    """a house of the old faubourgs, its front at the back of the walk: tall shuttered doors, and
    gallery  two floors, an iron gallery on posts over the walk        balcony  two floors, a narrow balcony on brackets
    shotgun  one raised floor, a deep eave on sawn brackets, a gable    cottage  one floor and a garret, its roof sloping to the street"""
    g = random.Random(seed); sg = 1 if fr == '+Y' else -1; S = O.Shape(O._house_frame(cx, front_y - sg * d / 2, z0, fr)); hu, hv = w / 2, d / 2; dim = O.dim; two = kind in ('gallery', 'balcony'); B0 = .55 if not two else .22; F1 = 3.55; HW = B0 + (F1 * 2 if two else 3.5)
    WF = S.sub(lambda q: (q[0], hv + q[1], q[2])); WB = S.sub(lambda q: (-q[0], -hv - q[1], q[2])); WL = S.sub(lambda q: (-hu - q[1], q[0], q[2])); WR = S.sub(lambda q: (hu + q[1], -q[0], q[2]))
    n = bays or (2 if w < 5.5 else 3 if w < 7.5 else 4); us = [-hu + w * (i + .5) / n for i in range(n)]; dh = 2.65; fl = [B0] + ([B0 + F1] if two else [])
    holes = [(u, z + .02, .98, dh) for z in fl for u in us]; side = [(-hv + d * (i + .5) / 3, z + .75, .95, 1.75) for i in range(3) for z in fl]
    O._wall(WF, -hu, hu, 0, HW, holes, style, wall, det, g)
    for f, h in ((WL, hv), (WR, hv), (WB, hu)): hs = [(a * (1. if h == hv else hu / hv), b, c, e) for a, b, c, e in side]; O._wall(f, -h, h, 0, HW, hs, style, dim(wall, .95), min(det, 1), g); [O._window(f, *q, rnd=g, detail=min(det, 1), trim=trim, shutter=shut if det else None) for q in hs]
    for i, (u, z, ww, h) in enumerate(holes):            # French doors: glass above, a panel below, shutters back or shut
        o = -.14; L = (i * 7 + seed) % 5; sh = L in (1, 4); WF.box(u - ww / 2, u + ww / 2, o - .5, o - .45, z, z + h, (.66, .50, .26, 1) if i in lit else (.13, .13, .13, 1)); WF.box(u - ww / 2, u + ww / 2, o - .45, .05, z - .05, z, trim); [WF.sheet([(u + e * ww / 2, 0, z), (u + e * ww / 2, o - .45, z), (u + e * ww / 2, o - .45, z + h), (u + e * ww / 2, 0, z + h)], [[0, 1, 2, 3]], dim(trim, .8), (-e, 0, 0)) for e in (-1, 1)]; WF.sheet([(u - ww / 2, 0, z + h), (u + ww / 2, 0, z + h), (u + ww / 2, o - .45, z + h), (u - ww / 2, o - .45, z + h)], [[0, 1, 2, 3]], dim(trim, .7), (0, 0, -1))
        if not sh:
            for e in (-1, 1): a = u + e * ww / 4; [WF.box(a + k * (ww / 4 - .035) - .035, a + k * (ww / 4 - .035) + .035, o - .03, o + .02, z, z + h, trim) for k in (-1, 1)]; WF.box(a - ww / 4, a + ww / 4, o - .02, o + .015, z, z + .72, trim); [WF.box(a - ww / 4, a + ww / 4, o - .02, o + .015, q_, q_ + .05, trim) for q_ in (z + h * .5, z + h * .74, z + h - .06)]; WF.box(a - ww / 4 + .05, a + ww / 4 - .05, o - .02, o - .01, z + .7, z + h - .05, (.24, .28, .30, 1))
        for e in (-1, 1):
            a = u + e * (ww / 4 if sh else ww * .75 + .03); v = (-.06, -.01) if sh else (.0, .055)
            if not sh and (abs(a) + ww / 4 > hu): continue
            WF.box(a - ww / 4 + .01, a + ww / 4 - .01, v[0], v[1] - .012, z + .02, z + h - .02, shut); [WF.box(a + k * (ww / 4 - .05) - .035, a + k * (ww / 4 - .05) + .035, v[0], v[1], z + .02, z + h - .02, dim(shut, 1.1)) for k in (-1, 1)]; [WF.box(a - ww / 4 + .05, a + ww / 4 - .05, v[0], v[1], q_, q_ + .08, dim(shut, 1.1)) for q_ in (z + .02, z + h * .48, z + h - .10)]
            if det > 1: [WF.box(a - ww / 4 + .06, a + ww / 4 - .06, v[1] - .020, v[1] - .004, z + .14 + .085 * j, z + .17 + .085 * j, dim(shut, 1.25)) for j in range(int((h - .3) / .085)) if abs(.14 + .085 * j - h * .48) > .08]
        WF.box(u - ww / 2 - .10, u + ww / 2 + .10, 0, .07, z + h, z + h + .16, trim, skip=('-v',)); WF.box(u - ww / 2 - .14, u + ww / 2 + .14, 0, .11, z + h + .16, z + h + .21, trim, skip=('-v',))
        if z < 1 and i % 2 == (0 if n < 4 else seed % 2): [WF.box(u - .55, u + .55, 0, .30 * (k + 1), 0, B0 * (1 - k / 2) if B0 < .4 else B0 - .18 * k, (.62, .58, .50, 1)) for k in range(1 if B0 < .4 else 3)]
    for u in (-hu, hu - .22): WF.box(u, u + .22, 0, .05, 0, HW, trim, skip=('-v',))
    P = Shape(name + "_Iron", 40); T = WF; cv = lambda u, o, z: T.T((u, o, z))
    if kind in ('gallery', 'balcony'):
        pd = 2.10 if kind == 'gallery' else .95; zf = B0 + F1; WF.box(-hu, hu, .0, pd, zf - .16, zf - .04, O.WOOD); WF.box(-hu, hu, pd - .03, pd + .01, zf - .24, zf - .02, iron); ps = [-hu + .06 + (w - .12) * i / n for i in range(n + 1)]
        o = P.sub_frame = None; L_ = lambda a, b, za, zb, v: lace_on(P, T, a, b, za, zb, v, iron, det)
        for a, b in zip(ps, ps[1:]): L_(a, b, zf - .03, zf + .98, pd - .03)
        for u in (ps[0], ps[-1]): lace_on(P, T, .06, pd - .05, zf + .02, zf + .98, u, iron, 0, across=True)
        if kind == 'gallery':
            zt = zf + 2.85; WF.box(-hu - .1, hu + .1, 0, pd + .12, zt + .10, zt + .18, roof)
            for u in ps: P.tube([cv(u, pd - .05, 0), cv(u, pd - .05, zt + .1)], .038, iron, 7); P.tube([cv(u, pd - .05, 0), cv(u, pd - .05, .28)], .065, iron, 7)
            for a, b in zip(ps, ps[1:]):
                for zz in (zf - .22, zt + .08): L_(a, b, zz - .30, zz, pd - .05)
            [WF.box(u - .04, u + .04, 0, pd, zt - .02, zt + .10, trim) for u in ps]
        else:
            for u in ps: P.tube([cv(u, .02, zf - .75), cv(u, .30, zf - .62), cv(u, pd - .25, zf - .34), cv(u, pd - .05, zf - .2)], .018, iron, 5); P.tube([cv(u, .03, zf - .25), cv(u, .22, zf - .36), cv(u, .30, zf - .50)], .012, iron, 5)
    top = HW
    if two or kind == 'cottage':
        WF.box(-hu - .04, hu + .04, 0, .16, HW - .34, HW - .18, trim, skip=('-v',)); WF.box(-hu - .06, hu + .06, 0, .26, HW - .18, HW, trim, skip=('-v',)); n_ = int(w / .45) if det else 0; [WF.box(-hu + w * (i + .5) / n_ - .06, -hu + w * (i + .5) / n_ + .06, 0, .13, HW - .55, HW - .34, trim, skip=('-v',)) for i in range(n_)]
        p = .62; O._roof_gable(S.sub(lambda q: (q[1], q[0], q[2])), hv, HW, p, -hu, hu, roof, det, e=.40 if kind != 'cottage' else .75); [O._gable_wall(f, hv, HW, p, style, dim(wall, .95), det) for f in (WL, WR)]; top = HW + hv * p
        for u in ((-hu * .42, hu * .42) if w > 7 else (0.,)):   # dormers
            v = hv * .55; zr = HW + (hv - v) * p; S.box(u - .55, u + .55, v - 1.6, v, zr - .3, zr + 1.25, wall); DF = S.sub(lambda q, u=u, v=v: (u + q[0], v + q[1], q[2])); O._window(DF, 0, zr + .10, .74, 1.0, rnd=g, detail=min(det, 1), trim=trim, deep=.02) if False else (DF.box(-.40, .40, 0, .05, zr + .08, zr + 1.10, trim), DF.box(-.32, .32, .05, .055, zr + .15, zr + 1.03, (.20, .24, .26, 1)), DF.box(-.02, .02, .05, .07, zr + .15, zr + 1.03, trim), DF.box(-.32, .32, .05, .07, zr + .57, zr + .61, trim)); [S.prism([(u - .72, zr + 1.18), (u, zr + 1.72), (u + .72, zr + 1.18), (u + .72, zr + 1.25), (u, zr + 1.80), (u - .72, zr + 1.25)], 'v', v - 1.9, v + .18, roof)]; S.prism([(u - .55, zr + 1.2), (u + .55, zr + 1.2), (u, zr + 1.66)], 'v', v - 1.5, v - .02, wall)
    else:
        p = .72; O._roof_gable(S, hu, HW, p, -hv, hv, roof, det, e=.38); [O._gable_wall(f, hu, HW, p, 'siding', wall, det) for f in (WF, WB)]; top = HW + hu * p; ze = B0 + dh + .42
        O._shed_roof(S, -hu - .3, hu + .3, hv, hv + 1.15, ze + .42, ze, roof, det); DF = WF; DF.box(-.42, .42, 0, .06, HW + .45, HW + 1.35, trim); DF.box(-.34, .34, .06, .065, HW + .52, HW + 1.28, (.20, .24, .26, 1)); DF.box(-.02, .02, .06, .08, HW + .5, HW + 1.3, trim)
        for u in [-hu + .05 + (w - .1) * i / n for i in range(n + 1)]: S.prism([(hv + .02, ze + .02), (hv + .98, ze + .02), (hv + .90, ze - .12), (hv + .45, ze - .30), (hv + .22, ze - .62), (hv + .10, ze - .95), (hv + .02, ze - 1.0)], 'u', u - .035, u + .035, trim)
    for u, v in ((-hu * .6, -hv * .25), (hu * .55, hv * .1))[:1 + (w > 7)]: S.box(u - .34, u + .34, v - .30, v + .30, HW, top + .9, (.50, .30, .22, 1)); S.box(u - .41, u + .41, v - .37, v + .37, top + .9, top + 1.05, (.44, .27, .20, 1)); [S.lathe(u + k * .15, v, top + 1.05, [(.10, 0), (.085, .28), (0, .28)], (.62, .40, .30, 1), 8) for k in (-1, 1)]
    S.emit(name); P.emit()


def lace_on(P, F, a, b, za, zb, v, col, det, across=False):
    """lace() carried onto a house's front (or, across, along its side)"""
    q = Shape("tmp"); lace(q, a, b, za, zb, col, fine=det > 1, r=.011) if det > 1 else None
    if det < 2:
        q.box(((a + b) / 2, 0, zb), (b - a, .03, .03), col, ch=0); q.box(((a + b) / 2, 0, za), (b - a, .03, .03), col, ch=0); n = max(1, int((b - a) / .16)); [q.box((a + (b - a) * (i + .5) / n, 0, (za + zb) / 2), (.018, .018, zb - za), col, ch=0) for i in range(n)]
    o = len(P.v); P.v += [F.T((v, p[0], p[2])) if across else F.T((p[0], v, p[2])) for p in q.v]; P.f += [[i + o for i in f] for f in q.f]; P.c += q.c


def street():
    """ground at 0 here; everything made in this function goes down a storey at its end"""
    had = set(bpy.data.objects); T = K.Town("Out_Town", -175., 175., -190., 190.); DG = (.25, .31, .14, 1); KN, KF = YS - .35 - K.W - .05, -9.55; KR = K.ROOFS
    X = [(-175., -115.), (-107.5, -52.5), (-45., 44.5), (52., 112.), (119.5, 175.)]; L = lambda **k: dict(k)
    near = T.block("Out_Home", *X[2], KN, 66., detail=1, seed=3, cell=2.2, base=DG, lots={'N': [L(at=a, wall=K.WALLS[i], roof=KR[i % 4], car='LR'[i % 2], w=9.5, width=15., detail=1, fence=('picket', 'iron', None)[i % 3]) for i, a in enumerate((-36., -20., -3., 14., 31.))]})
    far = T.block("Out_Across", *X[2], -76., KF, detail=1, seed=4, cell=2.4, base=DG, lots={'S': [L(at=a, wall=K.WALLS[i + 2], roof=KR[i % 4], car='RL'[i % 2], w=9.5, width=15., detail=0) for i, a in enumerate((-36., -18., 0., 18., 34.))]})
    for i, j in ((1, 0), (3, 0), (1, 1), (3, 1)):
        y0, y1 = ((KN, 66.), (-76., KF))[j]; ks = 'S' if j == 0 else 'N'; T.block(f"Out_Side_{i}{j}", *X[i], y0, y1, detail=1, seed=10 + i * 2 + j, cell=4., base=DG, lots={'E' if i == 1 else 'W': [L(at=a, wall=K.WALLS[(k + i) % 7], roof=KR[k % 4], car='L', w=9.5, width=15., detail=0) for k, a in enumerate((y0 + 24, y0 + 42))]})
    for i in (0, 4): [T.block(f"Out_Far_{i}{j}", *X[i], *((KN, 66.), (-76., KF))[j], detail=0, seed=20 + i + j, cell=8., base=DG, lots={}) for j in (0, 1)]
    for i in range(5): T.block(f"Out_North_{i}", *X[i], 73.5, 190., detail=0, seed=30 + i, cell=9., base=DG, lots={'S': [L(at=a, wall=K.WALLS[k % 7], roof=KR[k % 4], car=None, w=9.5, width=15., detail=0) for k, a in enumerate((X[i][0] + 14, X[i][0] + 32))] if i in (1, 2, 3) else []}); T.block(f"Out_South_{i}", *X[i], -190., -83.5, detail=0, seed=40 + i, cell=9., base=DG, lots={'N': [L(at=a, wall=K.WALLS[(k + 3) % 7], roof=KR[k % 4], car=None, w=9.5, width=15., detail=0) for k, a in enumerate((X[i][0] + 14, X[i][0] + 32))] if i in (1, 2, 3) else []})
    yh = KF - K.W - .06; yn = KN + K.W + .06                # the fronts across the street, and on our side
    K.VOID[:] = [lambda x, y, z: -7.5 < x < 7.5 and YS - .6 < y < 16.6 and z < 9.8]
    # across: x of the middle, width, kind
    ROW = [(-37.6, 9.0, 'balcony', 'brick'), (-29.4, 5.0, 'shotgun', 'siding'), (-22.8, 5.0, 'shotgun', 'siding'), (-13.9, 9.6, 'gallery', 'brick'), (-5.6, 5.0, 'shotgun', 'siding'), (2.9, 9.0, 'gallery', 'brick'), (11.7, 6.4, 'cottage', 'siding'), (19.4, 6.6, 'balcony', 'brick'), (26.6, 5.0, 'shotgun', 'siding')]
    for i, (x, w, k, st) in enumerate(ROW): creole(f"Out_House_{i}", x, yh, '+Y', w=w, d=11. if k != 'shotgun' else 14., wall=CW[(3, 5, 1, 2, 4, 0, 6, 7, 1)[i]], shut=SH[(0, 2, 3, 0, 1, 2, 4, 3, 0)[i]], roof=KR[i % 4], kind=k, style=st, seed=i + 2, det=2 if abs(x - 2) < 24 else 1, iron=(IRON, RUST, (.16, .22, .20, 1))[i % 3], lit=(1,) if i % 3 == 0 else ())
    K.shop("Out_Corner_Shop", 37.2, yh - 7., '+Y', w=12., d=14., stories=2, col=K.BRICK[3], step=1, detail=1, seed=5)
    OWN = [(-38.5, 10., 'gallery', 'brick'), (-29.5, 5., 'shotgun', 'siding'), (-22.6, 7.4, 'cottage', 'siding'), (-13.3, 9.4, 'balcony', 'brick'), (13.3, 8.4, 'gallery', 'brick'), (21.0, 5., 'shotgun', 'siding'), (27.6, 5., 'shotgun', 'siding'), (36.4, 10., 'gallery', 'brick')]
    for i, (x, w, k, st) in enumerate(OWN): creole(f"Out_Near_House_{i}", x, yn, '-Y', w=w, d=12., wall=CW[(i * 3 + 4) % 8], shut=SH[(i * 2) % 5], roof=KR[(i + 2) % 4], kind=k, style=st, seed=i + 30, det=2 if i == 3 else 1 if 8 < abs(x) < 30 else 1, iron=(RUST, IRON)[i % 2])
    for b, (xa, xb) in enumerate(((-105., -55.), (54.5, 110.))):   # both ends of the street go on
        for q, (fy, fr) in enumerate(((yh, '+Y'), (yn, '-Y'))):
            x = xa + 4; i = 0
            while x < xb - 3: w = (5., 8., 5., 9.)[(i + b + q) % 4]; creole(f"Out_End_{b}{q}{i}", x + w / 2, fy, fr, w=w, d=11., wall=CW[(i * 3 + b + q) % 8], shut=SH[(i + q) % 5], roof=KR[(i + b) % 4], kind=('shotgun', 'gallery', 'shotgun', 'balcony')[(i + b + q) % 4], style='siding' if w < 6 else 'brick', seed=60 + i + 10 * q + 20 * b, det=0); x += w + 1.6; i += 1
    T.build(cracks=[(-3., -6., 20, 5), (5., -5., 70, 4), (12., -7.5, -10, 6)])
    import bmesh; me = bpy.data.objects["Out_Town_Asphalt"].data; bm = bmesh.new(); bm.from_mesh(me)        # no road under the building
    for ax, q in ((0, -7.25), (0, 7.25), (1, KN + .2), (1, 16.)):
        ls = min({round(v.co[ax], 3) for v in bm.verts}, key=lambda c: abs(c - q))
        for v in bm.verts:
            if abs(v.co[ax] - ls) < .002: v.co[ax] = q
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if -7.26 < f.calc_center_median().x < 7.26 and KN < f.calc_center_median().y < 16.01], context='FACES'); bm.to_mesh(me); bm.free()
    me = bpy.data.objects["Out_Town_Lawns"].data; bm = bmesh.new(); bm.from_mesh(me)
    for ax, q in ((0, -7.5), (0, 7.5), (1, 30.1)):
        ls = sorted({round(v.co[ax], 3) for v in bm.verts if (-45 < v.co.x < 44.5 and KN < v.co.y < 66)}, key=lambda c: abs(c - q))[0]
        for v in bm.verts:
            if abs(v.co[ax] - ls) < .002 and -45 < v.co.x < 44.5 and KN < v.co.y < 66: v.co[ax] = q
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if -7.51 < f.calc_center_median().x < 7.51 and KN < f.calc_center_median().y < 30.11], context='FACES'); bm.to_mesh(me); bm.free()
    # a brick banquette under our windows, oaks out of their square beds, moss on them
    for i, (x, y, h, sp, d) in enumerate(((-12.4, KF - .95, 11.5, 8.5, 2), (13.6, KF - .95, 10.5, 8., 2), (-27., KF - 1., 12., 9., 1), (23.5, KF - 1., 11., 8., 1), (-17., KN + .95, 11., 7.5, 1), (17.6, KN + .95, 11., 7.5, 1), (33., KN + 1., 11., 8., 1), (-41., KN + 1., 11., 8., 1), (-62., KF - 1., 12., 9., 0), (-80., KN + 1., 12., 9., 0), (62., KN + 1., 12., 9., 0), (78., KF - 1., 12., 9., 0), (96., KN + 1., 12., 9., 0), (-98., KF - 1., 12., 9., 0))): K.live_oak(f"Out_Oak_{i}", x, y, .12, h=h, spread=sp, r=.48, seed=70 + i, detail=d, moss=1.5)
    g = random.Random(5)
    for i, (x, y) in enumerate(((-11., 26.), (4., 30.), (13., 24.), (-24., 30.), (27., 32.), (-6., 44.), (16., 46.), (-15., -34.), (6., -38.), (22., -33.), (-32., -36.))): K.live_oak(f"Out_Yard_Oak_{i}", x, y, .12, h=g.uniform(8, 12), spread=g.uniform(5, 8), r=.4, seed=100 + i, detail=1 if y > 0 and abs(x) < 15 else 0, moss=1.)
    for i in range(40):
        x, y = g.uniform(-170, 170), g.choice((g.uniform(78, 185), g.uniform(-185, -88)))
        if any(abs(x - q) < 7 for q in (-111, -49, 48, 116)): continue
        K.live_oak(f"Out_Far_Oak_{i}", x, y, .1, h=g.uniform(9, 14), spread=g.uniform(6, 9), r=.45, seed=200 + i, detail=0)
    from _props.deep_river import wood_edge
    w = Shape("Out_Far_Wood", 60)
    for i in range(6):
        for y in (192., -192.): wood_edge(w, (-180 + 60 * i, y), (-120 + 60 * i, y), h=15., deep=10., seed=i + int(y), fine=False, gap=2.)
        for x in (-178., 178.): wood_edge(w, (x, -190 + 64 * i), (x, -126 + 64 * i), h=15., deep=10., seed=20 + i + int(x), fine=False, gap=2.)
    w.emit()
    # the lamp across the street, and the man who leans on it
    s = Shape("Out_Streetlight_Pole"); x, y = 2.45, KF - .42; K.park_lamp(s, x, y, .15, h=4.3); s.emit()
    for i, (a, b) in enumerate(((-20.5, KF - .42), (21., KF - .42), (-8.4, KN + .42), (30., KN + .42))): s = Shape(f"Out_Streetlight_{i}"); K.park_lamp(s, a, b, .15, h=4.3); s.emit()
    from human_sculpt import human_figure
    human_figure("Out_Charcoal_Suit_Man", base_x=x - .34, base_y=y + .04, base_z=.155, scale=1., facing='+Y', body_type='male_tall', skin_color=(.72, .58, .48, 1), hair_color=(.66, .64, .62, 1), jacket_color=(.22, .22, .24, 1), pants_color=(.22, .22, .24, 1), shoe_color=(.08, .08, .08, 1))
    from _props.deep_car import make_deep_car
    make_deep_car("Out_Sedan", -4.3, KF + 1.06, 4.75, (.09, .10, .12, 1), kind='sedan', along='X', plate=False)
    for i, (a, b, c, k, al) in enumerate(((11.8, KF + 1.06, (.44, .16, .13, 1), 'sedan', '-X'), (-16.6, KF + 1.06, (.56, .55, .50, 1), 'sedan', 'X'), (15., KN - 1.06, (.30, .38, .44, 1), 'pickup', '-X'), (-22., KN - 1.06, (.62, .60, .54, 1), 'sedan', 'X'), (25., KF + 1.06, (.24, .32, .28, 1), 'sedan', 'X'))): make_deep_car(f"Out_Car_{i}", a, b, 4.7, c, kind=k, along=al, plate=False)
    WK.dumpster("Out_Dumpster", (-9.6, KF + 1.28, 0.), 0., L=4.4, col=(.20, .34, .27, 1))
    s = Shape("Out_Poles", 40); P = [G.pole(s, a, KF - .5, h=9., z=.1, along='x', can=i == 1, seed=i) for i, a in enumerate((-54., -18.4, 15.3, 47.5))]
    for a, b in zip(P, P[1:]): [G.wire(s, p, q, sag=.5, r=.014, n=8) for p, q in zip(a, b)]
    for i, (a, b) in enumerate(((-1.6, KN + .9), (13.5, KF - .9), (-26., KF - .9))): G.bin_(s, a, b, 10 * i, z=.15)
    O.make_hydrant("Out_Hydrant", 5.6, KN + .55, z0=.15) ; s.emit()
    # behind the warehouse: a yard of crushed shell, a board fence, the crew's truck, a table
    s = Shape("Out_Back_Yard", 50); s.box((0, 23.2, .09), (15.2, 13.6, .16), (.60, .57, .50, 1), ch=0); s.box((0, 17.2, .175), (3.4, 2.0, .05), (.50, .48, .44, 1), ch=.01); q = random.Random(2)
    for i in range(260): s.lump((q.uniform(-7.4, 7.4), q.uniform(16.6, 29.8), .172), q.uniform(.03, .08), shade((.66, .63, .56, 1), q.uniform(.8, 1.1)), k=.4, noise=.3, seed=i, n=5, m=3)
    for a, b in (((-7.6, 16.6), (-7.6, 30.)), ((-7.6, 30.), (7.6, 30.)), ((7.6, 30.), (7.6, 16.6))):
        n = int(math.dist(a, b) / .19); al = a[0] == b[0]
        for i in range(n): x, y = lerp(a[0], b[0], (i + .5) / n), lerp(a[1], b[1], (i + .5) / n); s.box((x, y, 1.05), (.022, .178, 1.9) if al else (.178, .022, 1.9), shade((.46, .40, .33, 1), q.uniform(.8, 1.2)), ch=0)
        for z in (.5, 1.65): s.bar((a[0] * .995, a[1] - .05, z), (b[0] * .995, b[1] - .05, z), .09, .04, (.40, .34, .27, 1))
    for i in range(3): s.box((3.4 + .0, 20.2 + .16 * i, .92), (1.9, .15, .04), (.56, .42, .28, 1), ch=.004)
    for k in (-1, 1): s.bar((3.4 + k * .7, 19.9, .16), (3.4 + k * .7, 20.5, .9), .08, .04, (.50, .38, .26, 1)); s.bar((3.4 + k * .7, 20.8, .16), (3.4 + k * .7, 20.2, .9), .08, .04, (.50, .38, .26, 1)); s.box((3.4, 20.36 + k * .62, .58), (1.9, .24, .04), (.56, .42, .28, 1), ch=.004); s.bar((3.4 + k * .7, 19.7, .54), (3.4 + k * .7, 21.0, .54), .08, .04, (.50, .38, .26, 1))
    s.emit(); make_deep_car("Out_Crew_Truck", -3.2, 23.6, 5.4, (.58, .57, .52, 1), kind='pickup', along='Y', z0=.17, plate=False); K.small_tree("Out_Fig", 5.6, 27.2, .15, h=4.6, spread=2.2, seed=9, detail=1)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o not in had:
            for v in o.data.vertices: v.co.z += Z


def main():
    clear_scene(); street(); room(); ac_window(); leaded_window(); lookout(); doors(); antonio_desk(); cabinet(); paper_wall(); floor_things(); back_stair(); front_stair(); facade(); warehouse(); beam_and_crew(); salvage()
    out("new_orleans_office", gamma=.66)


if __name__ == "__main__": main()
