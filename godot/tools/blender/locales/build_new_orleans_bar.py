"""Vol 5 · The Iron Crow, a bar in the Marigny, New Orleans. Draft 7 (2027-01-01): the deep build, replacing the box-built room of drafts 1-6.

Used by vol5_ch8_strength (Douglas in his corner booth), vol5_ch20_judgement, vol1_ch3_bar / _b (the Triumvirate at the chalk table) and
vol1_ch4_dream_bar. What the text says: "the bar TV. Muted"; "the buzzing neon of three different beer signs, two of which had been
advertising brands the bar no longer carried"; "His corner booth"; "the sticky tabletop"; "the grime was part of the offer"; "a tired-looking
woman ... behind the bar"; "The cheap vinyl sighed beneath him"; "He left the empty bottles on the table. He left a folded twenty under the
saltshaker"; "There's a bar in the Marigny called the Iron Crow"; "the chalk table"; "I didn't know they had pinball here. Yes. And Missile
Command, too."; "He walked out into the humid New Orleans night".

It keeps the old plan to the centimetre where a shot looks: 12.8 x 8.8 m, x -6.4..6.4, y .1..8.9 (Blender metres, y north, z 0 the floor, the walk
just under it), ceiling 3.9. The long bar on the north side with the back bar against the wall behind whoever tends it; the corner booth SW; pool
table in the middle; the chalk corner SE; machines along the west wall; a back hall with kegs in the NE. New: brick under failing plaster, a
pressed-tin ceiling, a mahogany back bar in three arches, and a street of the Marigny at night outside, with our own gallery over the walk.
Parts that lamps in the scene hang on keep their names (Pendant_0_Bulb, Pool_Lamp_Bulb, BeerNeon_0_Tube, ...).
Lettering: only IRON CROW over the bar, which is the book's. The beer signs are pictures in glass tube, no brands. Plan: v5_iron_crow_bar; it
leaves out of the paint what is handled: the folded twenty, the two empties, the saltshaker, Emily's purse (volume 1).
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
for _p in (_BT, os.path.dirname(os.path.abspath(__file__))):
    if _p not in sys.path: sys.path.insert(0, _p)
import bpy
from _props.geometry import clear_scene
from _props.stage_kit import out
from _props.deep_works import Shape, shade, lerp
from _props import deep_backrooms as B, deep_den as D, deep_in as I, deep_marigny as M, deep_out as O, deep_saloon as S, deep_wreck as W, deep_old_rooms as R, deep_works as WK
from _props.deep_desert import noise, smooth
from build_new_orleans_office import skin, creole, CW, SH, IRON, RUST

XW, XE, YS, YN, CEIL = -6.4, 6.4, .10, 8.90, 3.90
MAH, MAHL, DARK = (.34, .17, .10, 1), (.46, .25, .14, 1), (.20, .11, .075, 1)
PLAST, MORTAR = (.48, .22, .16, 1), (.46, .40, .34, 1)
BRASS, CHROME, IRN, BLACK, BONE = S.BRASS, S.CHROME, S.IRON, S.BLACK, S.BONE
VINYL, GREENV = S.VINYL, (.20, .28, .22, 1)
SW, SE, DOOR, TRAN = (-4.35, -2.45, 1.05, 2.75), (3.40, 5.30, 1.05, 2.75), (.66, 1.74, 0., 2.36), (.66, 1.74, 2.44, 2.92)
HALL = (7.35, 8.35, 0., 2.20)
WAIN = 1.22
neg = lambda h: (-h[1], -h[0], h[2], h[3])


def quad(h): a, b, c, d = h; c = c - .01 if c == 0 else c; return [(a, c), (b, c), (b, d), (a, d)]


def room():
    wins = {'S': [neg(h) for h in (SW, SE, DOOR, TRAN)], 'N': [], 'W': [], 'E': [neg(HALL)]}
    bare = {'S': [(-5.9, 3.2, .5, .42), (-2.0, 1.75, .36, .7), (2.35, 3.3, .8, .40), (6.05, 2.35, .30, .7), (-.1, 2.3, .5, .36)], 'N': [(5.45, 2.9, .75, .55), (-5.8, 3.1, .5, .5)], 'W': [(1.9, 3.25, .8, .35), (5.55, 2.9, .9, .6), (7.9, 2.6, .5, .7)], 'E': [(-3.4, 3.1, 1.0, .5), (-6.9, 3.2, .7, .42), (-1.2, 3.35, .6, .3), (-8.6, 1.9, .24, .6)]}
    for k, at, a, b in (('S', YS, -XE, -XW), ('N', YN, XW, XE), ('W', XW, YS, YN), ('E', XE, -YN, -YS)):
        s = Shape(f"Wall_{k}", 40); s.done = set()
        with W.on_wall(s, k, at):
            e = .2 if k in 'NS' else 0.; W.holed(s, a - e, b + e, -.3, CEIL + .12, .20, MORTAR, [quad(h) for h in wins[k]]); skin(s, a, b, WAIN, CEIL, wins[k], bare[k], col=PLAST, cell=.10, seed=ord(k))
        s.emit()
    # a tall wainscot of stained boards in frames, its cap worn by shoulders
    s = Shape("Wainscot", 40); ca = lambda h: (h[0] - .09, h[1] + .09)
    for k, at, a, b, cut in (('S', YS, -XE, -XW, [ca(neg(DOOR))]), ('N', YN, XW, -5.0, []), ('N', YN, 4.45, XE, []), ('W', XW, YS, YN, []), ('E', XE, -YN, -YS, [ca(neg(HALL))])):
        with W.on_wall(s, k, at):
            for p, q in R.free(a, b, cut):
                n = max(1, int(round((q - p) / .78))); w = (q - p) / n; s.box(((p + q) / 2, -.012, .60), (q - p, .024, 1.20), DARK, ch=0); s.box(((p + q) / 2, -.034, .10), (q - p, .030, .20), shade(DARK, .9), ch=.006); s.box(((p + q) / 2, -.036, 1.14), (q - p, .030, .12), MAH, ch=.005); s.box(((p + q) / 2, -.050, WAIN), (q - p, .085, .038), MAHL, ch=.010)
                for i in range(n + 1): s.box((min(max(p + w * i, p + .045), q - .045), -.034, .64), (.09, .028, .90), MAH, ch=.005)
                for i in range(n): s.box((p + w * (i + .5), -.032, .64), (w - .18, .022, .74), shade(MAH, .88 + .05 * (i % 4)), ch=.014)
    s.emit(); g = random.Random(5); f = Shape("Floor_Boards", 40); y = YS - .1
    while y < YN + .1:                                    # wide old boards, black with beer, pale where people walk
        w = g.uniform(.13, .19); x = XW - .1
        while x < XE + .1:
            e = min(XE + .1, x + g.uniform(1.4, 4.2)); cx, cy = (x + e) / 2, y + w / 2; worn = .34 * math.exp(-((cy - 5.55) / .45) ** 2) * (-5.2 < cx < 3.4) + .26 * math.exp(-((cx - 1.2) / .7) ** 2) * (cy < 5.5); f.box((cx, cy, -.018 + g.uniform(-.002, .002)), (e - x - .004, w - .007, .036), shade((.30, .20, .14, 1), g.uniform(.82, 1.1) + worn), ch=.0032); x = e
        y += w
    f.box((0, 4.5, -.14), (13.1, 9.2, .20), (.16, .11, .08, 1), ch=0); f.emit()
    c = Shape("Ceil_Tin", 40); S.tin_ceiling(c, XW + .16, XE - .16, YS + .16, YN - .16, CEIL - .002, skip={(3, 9), (12, 4), (13, 4), (17, 11)}); c.emit(); c = Shape("Ceil_Plane", 40); c.box((0, 4.5, CEIL + .10), (13.2, 9.2, .20), (.30, .26, .22, 1), ch=0); c.emit()
    c = Shape("Cornice", 40); cc = (.40, .34, .27, 1)
    for k, at, a, b in (('S', YS, -XE, -XW), ('N', YN, XW, XE), ('W', XW, YS, YN), ('E', XE, -YN, -YS)):
        with W.on_wall(c, k, at): c.prism([(0, CEIL), (-.18, CEIL), (-.18, CEIL - .03), (-.13, CEIL - .05), (-.08, CEIL - .11), (-.05, CEIL - .17), (-.05, CEIL - .22), (0, CEIL - .24)], b - a, cc, 'x', ((a + b) / 2, 0, 0)); [c.lump((a + .15 + .30 * i, -.10, CEIL - .085), .030, shade(cc, 1.1), noise=0, n=7, m=4) for i in range(int((b - a) / .30))]
    c.emit(); v = Shape("Ceiling_Duct", 40)               # an air duct someone hung across in the seventies
    v.lathe([(.17, -3.4), (.17, 3.4)], (.50, .50, .48, 1), 20, 'y', (4.75, 5.2, CEIL - .24)); [v.lathe([(.17, -.02), (.185, -.018), (.185, .018), (.17, .02)], (.46, .46, .44, 1), 20, 'y', (4.75, 2.2 + 1.0 * i, CEIL - .24)) for i in range(7)]; v.box((4.75, 1.9, CEIL - .24), (.40, .30, .30), (.50, .50, .48, 1), ch=.01); [v.box((4.75, 1.745, CEIL - .34 + .05 * i), (.34, .012, .018), (.36, .36, .35, 1), roll=30, ch=0) for i in range(5)]; [v.bar((4.75 + k * .19, y, CEIL - .24), (4.75 + k * .19, y, CEIL), .03, .006, IRN) for k in (-1, 1) for y in (3., 5., 7.)]; v.box((4.75, 8.72, CEIL - .24), (.46, .35, .44), (.40, .34, .27, 1), ch=.01); v.emit()


def front():
    """two sash windows, the street door with its glass and the light over it"""
    w, g = Shape("Front_Sashes", 40), Shape("Front_Sashes_Glass", 40); c = (.24, .15, .10, 1)
    for h in (SW, SE):
        with W.on_wall(w, 'S', YS), W.on_wall(g, 'S', YS): R.sash(w, g, *neg(h), 0., .20, c, (3, 2), (3, 2)); R.casing(w, *neg(h), c, w=.12, y=-.018, sill=.16, head=.16, chips=2, seed=int(h[0]))
    with W.on_wall(w, 'S', YS), W.on_wall(g, 'S', YS):
        a, b = neg(DOOR)[:2]; R.frame(w, a, b, 0., TRAN[3], -.0, .20, .05, c, foot=False); w.box(((a + b) / 2, .10, 2.40), (b - a, .20, .08), c, ch=.006); R.casing(w, a, b, 0., TRAN[3], c, w=.13, y=-.018, head=.16, chips=2, seed=9); g.box(((a + b) / 2, .10, 2.68), (b - a - .10, .006, .46), R.GLASS, ch=0); w.box(((a + b) / 2, .10, 2.68), (.028, .03, .48), c, ch=.003); w.box(((a + b) / 2, .11, .010), (b - a, .28, .032), (.40, .32, .22, 1), ch=.006)
    w.emit(); d = Shape("Front_Door", 40); x0, x1 = DOOR[0] + .052, DOOR[1] - .052
    with d.at((x1, .03, .03), 180), g.at((x1, .03, .03), 180): R.panel_door(d, x1 - x0, 2.31, (.26, .30, .24, 1), t=.05, g=g, glazed=(.38, .93), rows=((.05, .31),), cols=2, seed=4, chips=6, lock=False); d.box(((x1 - x0) / 2, -.030, .12), (x1 - x0 - .06, .006, .20), BRASS, ch=.002)
    for k in (.10, .86): d.box((DOOR[0] + .14 + .0 + k * .80 - .05, .075, 1.02), (.04, .05, .07), BRASS, ch=.006)
    d.tube([(DOOR[0] + .12, .105, 1.02), (DOOR[1] - .13, .105, 1.02)], .016, BRASS, 10); d.emit(); g.emit(); m = Shape("Front_Door_Mat", 50); m.box((1.20, .62, .010), (1.15, .76, .018), (.15, .14, .13, 1), ch=.005); [m.box((1.20, .30 + .065 * i, .020), (1.09, .034, .006), (.20, .19, .18, 1), ch=.002) for i in range(11)]; m.emit()
    # short curtains on brass rods over the lower sashes, and blinds rolled up above
    for i, h in enumerate((SW, SE)):
        s = Shape(f"Window_Cafe_Curtain_{i}", 60)
        with W.on_wall(s, 'S', YS):
            u0, u1, _, _ = neg(h); z = 1.78; s.tube([(u0 - .02, -.06, z), (u1 + .02, -.06, z)], .010, BRASS, 8); [s.lump((u, -.06, z), .020, BRASS, noise=0, n=9, m=6) for u in (u0 - .03, u1 + .03)]; [s.tube([(u, 0, z), (u, -.06, z)], .008, BRASS, 7) for u in (u0 + .04, u1 - .04)]
            for a, b in ((u0, u0 + .46), (u1 - .46, u1)): s.cloth(lambda p, q, a=a, b=b: (lerp(a, b, p), -.06 - .022 * math.sin(6.2832 * 5 * p + a) * (1.1 - .3 * q), lerp(1.12, z + .012, q)), 40, 8, .004, (.38, .12, .10, 1))
        s.emit()


# ── the bar ────────────────────────────────────────────────────────
BX0, BX1, BF, BB, BT = -5.0, 3.0, 6.25, 6.85, 1.12
def bar():
    s = Shape("Bar_Front", 40); L = BX1 - BX0; n = 9; w = L / n
    s.box(((BX0 + BX1) / 2, 6.56, .55), (L, .56, 1.02), DARK, ch=0); s.box(((BX0 + BX1) / 2, 6.265, .09), (L + .02, .04, .18), shade(DARK, .8), ch=.005); s.box(((BX0 + BX1) / 2, 6.255, .20), (L + .02, .05, .04), MAHL, ch=.010); s.box(((BX0 + BX1) / 2, 6.25, 1.00), (L + .02, .06, .11), MAHL, ch=.010)
    for i in range(n + 1): x = min(max(BX0 + w * i, BX0 + .05), BX1 - .05); s.box((x, 6.245, .60), (.12, .055, .74), MAH, ch=.006); [s.box((x + k * .028, 6.214, .60), (.018, .012, .60), MAHL, ch=.005) for k in (-1, 0, 1)]; s.prism([(6.25, .96), (6.12, .96), (6.13, .90), (6.19, .80), (6.215, .66), (6.25, .62)], .075, MAHL, 'x', (x, 0, 0))
    for i in range(n): x = BX0 + w * (i + .5); R.frame(s, x - w / 2 + .08, x + w / 2 - .08, .25, .93, 6.248, 6.272, .035, MAHL); s.box((x, 6.262, .59), (w - .26, .03, .50), shade(MAH, 1.05 - .05 * (i % 3)), ch=.020)
    for k, x in ((-1, BX0), (1, BX1)): R_ = 1; s.box((x + k * .012, 6.56, .55), (.03, .60, 1.02), MAH, ch=.006); s.box((x + k * .030, 6.56, .59), (.03, .34, .54), shade(MAH, 1.1), ch=.018)
    s.emit(); t = Shape("Bar_Top", 40); g = random.Random(3)   # mahogany, a rolled edge for elbows, rings all over it
    for i in range(4): t.box(((BX0 + BX1) / 2, 6.13 + .185 * i + .0925, BT - .025), (L + .10, .183, .050), shade(MAHL, (1.0, .92, 1.06, .95)[i]), ch=.002)
    t.tube([(BX0 - .06, 6.10, BT - .012), (BX1 + .06, 6.10, BT - .012)], .046, MAHL, 14); [t.tube([(x, 6.10, BT - .012), (x, 6.86, BT - .012)], .040, MAHL, 12) for x in (BX0 - .05, BX1 + .05)]
    t.emit(); r = Shape("Bar_Rings", 40)
    for i in range(26): x, y = g.uniform(BX0 + .2, BX1 - .2), g.uniform(6.2, 6.55); r.tube([(x + .036 * math.cos(a), y + .036 * math.sin(a), BT + .0012) for a in [6.2832 * j / 16 * g.uniform(.99, 1.) for j in range(g.choice((12, 16, 16)))]], .0016, shade(MAHL, .68), 4)
    r.emit(); s = Shape("Bar_FootRail", 40); s.tube([(BX0 - .02, 6.03, .20), (BX1 + .02, 6.03, .20)], .026, BRASS, 12); [s.lump((x, 6.03, .20), .032, BRASS, noise=0, n=10, m=7) for x in (BX0 - .03, BX1 + .03)]
    for i in range(6): x = lerp(BX0 + .3, BX1 - .3, i / 5); s.tube([(x, 6.03, .20), (x, 6.10, .13), (x, 6.25, .12)], .015, BRASS, 9); s.lathe([(0, -.01), (.04, -.008), (.04, 0), (0, 0)], BRASS, 12, 'y', (x, 6.245, .12))
    s.emit()
    u = Shape("Underbar", 40); ST = (.44, .45, .45, 1); [u.box((x, 7.06, .43), (.05, .48, .86), DARK, ch=.004) for x in (-4.93, 2.93)]; u.box((-1.0, 7.06, .43), (7.8, .42, .05), ST, ch=.004); u.box((-1.0, 7.06, .845), (7.8, .44, .03), ST, ch=.004); [u.box((x, 7.06, .42), (.03, .42, .84), ST, ch=0) for x in (-4.88, -3.4, -2.2, -1.0, .4, 1.6, 2.88)]; u.box((-1.6, 7.26, .80), (1.10, .05, .12), ST, ch=.004)
    u.box((-1.6, 7.05, .852), (.78, .32, .012), (.46, .48, .50, 1), ch=0); q = random.Random(4); [u.box((-1.6 + q.uniform(-.34, .34), 7.05 + q.uniform(-.13, .13), .868 + q.uniform(-.004, .012)), (.032, .032, .028), (.84, .89, .91, 1), yaw=q.uniform(0, 90), ch=.005) for _ in range(90)]
    for k, x in enumerate((1.0, .55)): u.box((x, 7.05, .858), (.38, .32, .012), (.30, .31, .32, 1), ch=0); u.tube([(x, 7.20, .86), (x, 7.20, 1.04), (x, 7.16, 1.09), (x, 7.10, 1.09), (x, 7.08, 1.05)], .012, CHROME, 9)
    for i in range(9): D.bottle(u, -2.10 + .125 * i, 7.335, .70, h=.30, r=.040, col=((.20, .30, .14, 1), (.78, .80, .76, 1), (.44, .24, .10, 1), (.70, .72, .70, 1))[i % 4], label=BONE)
    u.box((-1.6, 7.335, .68), (1.16, .11, .03), ST, ch=.004); u.box((-1.6, 7.395, .76), (1.16, .012, .10), ST, ch=.002); [u.lump((-3.9 + .3 * i, 7.06, .47 + .02), .06, c, noise=.1, seed=i, n=8, m=5) for i, c in enumerate(((.8, .72, .2, 1), (.4, .56, .2, 1), (.8, .72, .2, 1)))]
    for i in range(5): u.box((-4.4 + .36 * i, 7.06, .18), (.32, .36, .30), ((.52, .40, .26, 1), (.44, .34, .24, 1))[i % 2], ch=.006) if i < 3 else None
    u.emit(); m = Shape("Bar_Mat_Rubber", 50)
    for x in (-3.3, -.9, 1.5): m.box((x, 7.78, .010), (1.8, .62, .018), (.11, .11, .11, 1), ch=.004); [m.box((x - .82 + .18 * i, 7.78, .021), (.03, .56, .006), (.15, .15, .15, 1), ch=.002) for i in range(10)]
    m.emit()


def bar_things():
    t = Shape("Tap_Tower", 40)
    with t.at((-.70, 6.66, BT), 180): S.taps(t, n=5, w=.66)
    with t.at((1.95, 6.66, BT), 180): S.taps(t, n=3, w=.40)
    t.emit(); s = Shape("Bar_Things", 40); g = random.Random(7); z = BT + .001
    for i, x in enumerate((-4.0, -1.9, .3, 2.45)): D.ashtray(s, x, 6.27, z, r=.062, col=((.30, .22, .12, 1), (.56, .58, .56, 1))[i % 2], butts=4 + i, seed=i, smoke=False)
    for i, x in enumerate((-3.26, 1.20)):                  # napkins and straws in a caddy
        s.box((x, 6.63, z + .004), (.20, .13, .008), BLACK, ch=.002); s.box((x - .03, 6.63, z + .07), (.10, .10, .13), CHROME, ch=.008); s.box((x - .03, 6.578, z + .075), (.07, .006, .09), BONE, ch=0); s.lathe([(0, 0), (.026, 0), (.028, .09), (.025, .09), (.023, .01), (0, .008)], BLACK, 14, 'z', (x + .065, 6.63, z + .008)); [s.rod((x + .065 + .01 * math.cos(j), 6.63 + .01 * math.sin(j), z + .02), (x + .065 + .024 * math.cos(j), 6.63 + .024 * math.sin(j), z + .17), .0035, ((.76, .2, .16, 1), BONE)[j % 2], 5) for j in range(7)]
    for i, x in enumerate((-4.55, -2.75, -1.35, .10, .85, 2.2, 2.75)): s.lathe([(0, 0), (.046, 0), (.046, .004), (0, .004)], ((.66, .52, .34, 1), (.40, .16, .12, 1), (.72, .66, .50, 1))[i % 3], 18, 'z', (x, 6.22 + .02 * (i % 3), z))
    s.lathe([(0, 0), (.058, 0), (.062, .01), (.062, .15), (.054, .17), (.054, .18), (.048, .18), (.048, .16), (.056, .14), (.056, .012), (0, .010)], (.74, .80, .78, 1), 20, 'z', (.40, 6.62, z)); [s.box((.40 + g.uniform(-.02, .02), 6.62 + g.uniform(-.02, .02), z + .05 + .03 * j), (.05, .008, .07), (.44, .52, .36, 1), yaw=g.uniform(0, 180), pitch=g.uniform(-40, 40), ch=.001) for j in range(5)]
    for i in range(3): s.lathe([(0, 0), (.07, 0), (.10, .035), (.104, .042), (.096, .042), (.066, .008), (0, .006)], (.34, .22, .14, 1), 20, 'z', (-2.60, 6.30, z)) if i == 0 else None
    [s.lump((-2.60 + g.uniform(-.06, .06), 6.30 + g.uniform(-.06, .06), z + .034 + g.uniform(0, .012)), .012, (.74, .56, .32, 1), k=.8, noise=.1, seed=i, n=6, m=4) for i in range(28)]
    for x, y, h, c in ((1.20, 6.30, .23, (.36, .20, .08, 1)), (-3.72, 6.26, .23, (.36, .20, .08, 1)), (-3.62, 6.30, .23, (.20, .32, .14, 1))): D.bottle(s, x, y, z, h=h, r=.030, col=c, label=BONE)
    for x, y, f in ((-.10, 6.22, .7), (-4.42, 6.24, .25), (2.62, 6.26, .5)): pint(s, x, y, z, f)
    s.cloth(lambda a, b: (-2.05 + .34 * a + .02 * math.sin(b * 8), 6.50 + .20 * b + .015 * math.sin(a * 9), z + .010 + .018 * abs(math.sin(a * 6 + b * 3))), 12, 8, .006, (.74, .70, .60, 1), lambda a, b: (.40, .46, .56, 1) if .12 < b < .18 or .82 < b < .88 else None)
    s.box((-.70, 6.33, z + .005), (.62, .26, .012), (.12, .12, .12, 1), ch=.003); s.emit()
    for i in range(7): x = -4.40 + 1.15 * i; S.stool(f"Stool_{i}", x, 5.68 + .04 * ((i * 3) % 4 - 1), col=shade(VINYL, 1 - .05 * (i % 3)), seed=i, torn=i in (1, 4))
    # wine glasses upside down in a brass rack over the bar
    r = Shape("Glass_Rack", 40); [r.box((x, 6.55, 2.78), (.05, .44, .05), MAHL, ch=.006) for x in (-1.5, 1.5)]; r.box((0, 6.55, 2.82), (3.1, .46, .045), MAHL, ch=.008); [r.tube([(-1.48, 6.38 + .068 * i, 2.76), (1.48, 6.38 + .068 * i, 2.76)], .006, BRASS, 6) for i in range(6)]; [r.tube([(x, 6.55, 2.84), (x, 6.55, CEIL)], .010, BRASS, 7) for x in (-1.35, 1.35)]
    for i in range(22):
        for j in range(2):
            if (i * 5 + j * 3) % 7 == 0: continue
            x, y = -1.40 + .133 * i, 6.45 + .20 * j; r.lathe([(0, 0), (.034, 0), (.034, -.003), (.005, -.010), (.004, -.075), (.014, -.090), (.036, -.13), (.038, -.17), (.032, -.20), (.030, -.20), (.035, -.17), (.033, -.13), (.010, -.094), (0, -.092)][::-1], (.78, .83, .82, 1), 12, 'z', (x, y, 2.772))
    r.emit()
    for i, x in enumerate((-4.0, -2.4, 2.3)):             # three amber pendants
        p = Shape(f"Pendant_{i}_Shade", 40); p.tube([(x, 6.45, 2.50), (x, 6.45, CEIL)], .007, BLACK, 7); p.lathe([(0, 0), (.055, 0), (.05, -.03), (0, -.035)][::-1], BRASS, 16, 'z', (x, 6.45, CEIL)); p.lathe([(.022, 2.53), (.03, 2.50), (.045, 2.47), (.13, 2.38), (.165, 2.27), (.168, 2.27), (.135, 2.386), (.05, 2.48), (.036, 2.51), (.030, 2.54)][::-1], (.80, .46, .16, 1), 24, 'z', (x, 6.45, 0), loop=True); p.lathe([(.018, 2.40), (.022, 2.52), (.030, 2.535), (0, 2.55)], BRASS, 12, 'z', (x, 6.45, 0)); p.emit()
        b = Shape(f"Pendant_{i}_Bulb", 40); b.lathe([(0, 2.27), (.022, 2.28), (.030, 2.31), (.020, 2.36), (.014, 2.40), (0, 2.41)], (.98, .88, .62, 1), 14, 'z', (x, 6.45, 0)); b.emit()


def pint(s, x, y, z, full=.6, col=(.72, .46, .12, 1)):
    s.lathe([(0, 0), (.030, 0), (.032, .005), (.041, .145), (.0385, .145), (.0305, .010), (0, .010)], (.80, .84, .82, 1), 18, 'z', (x, y, z)); h = .012 + .125 * full; rr_ = lerp(.0300, .0378, h / .145); s.lathe([(0, .0105), (.0300, .0105), (rr_, h), (rr_ + .0001, h + .010), (0, h + .012)], [col, col, col, (.90, .86, .74, 1), (.90, .86, .74, 1)], 18, 'z', (x, y, z)) if full > .05 else None


def back_bar():
    """three arches of old mirror between turned columns, four steps of bottles lit from under, cupboards below"""
    s = Shape("BackBar_Cabinet", 40); x0, x1 = -5.0, 3.0; xm = (x0 + x1) / 2; n = 10; w = (x1 - x0) / n; yf = 8.34
    s.box((xm, 8.63, .46), (x1 - x0, .52, .92), DARK, ch=0); s.box((xm, 8.60, .945), (x1 - x0 + .06, .66, .05), MAHL, ch=.010); s.box((xm, yf + .01, .05), (x1 - x0, .04, .10), BLACK, ch=0)
    for i in range(n): a = x0 + w * i; (R.cupboard_door(s, a, a + w, .11, .68, MAH, yf, 1 if i % 2 == 0 else -1, BRASS, i), R.drawers(s, a, a + w, .70, .91, yf, MAH, metal=BRASS)) if i not in (3, 7) else R.drawers(s, a, a + w, .11, .91, yf, MAH, 4, metal=BRASS)
    s.emit(); c = Shape("BackBar_Arches", 40); gl = Shape("Bar_Mirror", 40); ax = (-4.72, -2.25, .25, 2.72); z0, z1 = .97, 2.62
    for x in ax:
        c.box((x, 8.72, 1.02), (.20, .24, .10), MAHL, ch=.008); c.lathe([(.060, 1.07), (.075, 1.09), (.060, 1.13), (.052, 1.16), (.056, 1.6), (.046, 2.30), (.060, 2.34), (.050, 2.37), (.085, 2.44), (.085, 2.47)], MAH, 20, 'z', (x, 8.68, 0)); c.box((x, 8.72, 2.53), (.22, .26, .12), MAHL, ch=.010); c.box((x, 8.84, 1.75), (.20, .08, 1.5), MAH, ch=.004)
        for k in range(8): a = 6.2832 * k / 8; c.tube([(x + .052 * math.cos(a), 8.68 + .052 * math.sin(a), 1.18), (x + .047 * math.cos(a + .6), 8.68 + .047 * math.sin(a + .6), 1.75), (x + .044 * math.cos(a + 1.2), 8.68 + .044 * math.sin(a + 1.2), 2.28)], .0065, MAHL, 5)
    for a, b in zip(ax, ax[1:]):
        m, hw = (a + b) / 2, (b - a) / 2 - .10; gl.box((m, 8.878, 1.72), (2 * hw + .1, .012, 1.52), (.30, .33, .33, 1), ch=0); P = [(m - hw, 2.16), (m - hw, 2.60), (m + hw, 2.60), (m + hw, 2.16)] + [(m + hw * math.cos(math.pi * i / 16), 2.16 + .34 * math.sin(math.pi * i / 16)) for i in range(17)][::1]
        for i in range(16): t0, t1 = math.pi * i / 16, math.pi * (i + 1) / 16; q = lambda t, e=0.: (m + (hw + e) * math.cos(t), 2.16 + (.34 + e) * math.sin(t)); c.add([(x, y, z) for y in (8.80, 8.868) for x, z in (q(t0), q(t1), (q(t1)[0], 2.60), (q(t0)[0], 2.60))], [[3, 2, 1, 0], [0, 1, 5, 4]], MAH, closed=False); c.bar((q(t0, .03)[0], 8.795, q(t0, .03)[1]), (q(t1, .03)[0], 8.795, q(t1, .03)[1]), .022, .045, MAHL, up=(0, 1, 0))
        c.prism([(m - .06, 2.46), (m + .06, 2.46), (m + .085, 2.66), (m - .085, 2.66)], .12, MAHL, 'y', (0, 8.76, 0))
    with W.on_wall(c, 'N', YN): W.cornice(c, ax[0] - .16, ax[-1] + .16, 2.86, MAHL, k=1.0, dent=.14)
    c.box(((ax[0] + ax[-1]) / 2, 8.76, 2.60), (ax[-1] - ax[0] + .2, .22, .04), MAH, ch=.006)
    for j, (z, d) in enumerate(((1.16, .40), (1.45, .28), (1.77, .17))):
        for a, b in zip(ax, ax[1:]): c.box(((a + b) / 2, 8.87 - d / 2, z), (b - a - .12, d, .028), MAHL, ch=.005); c.box(((a + b) / 2, 8.87 - d + .012, z + .022), (b - a - .12, .012, .014), BRASS, ch=.003)
        for x in [(p + q) / 2 + k * .62 for p, q in zip(ax, ax[1:]) for k in (-1, 1)]: c.box((x, 8.87 - d / 2, z - (.10 if j == 0 else .15)), (.03, d - .04, .17 if j == 0 else .28), MAH, ch=.004)
    c.emit(); gl.emit(); g = random.Random(12); C = ((.36, .18, .07, 1), (.60, .36, .12, 1), (.78, .80, .76, 1), (.20, .30, .14, 1), (.72, .56, .24, 1), (.48, .12, .09, 1), (.24, .30, .42, 1), (.16, .12, .10, 1)); LB = (BONE, (.70, .62, .44, 1), (.20, .18, .17, 1), (.56, .16, .12, 1), (.34, .42, .36, 1)); k = 0
    for j, (z, y) in enumerate(((1.175, 8.56), (1.465, 8.69), (1.785, 8.79))):
        b = Shape(f"BackBar_Bottles_{j}", 40)
        for a, e in zip(ax, ax[1:]):
            x = a + .15 + g.uniform(0, .03)
            while x < e - .14:
                h = g.uniform(.25, .33) if j < 2 else g.uniform(.24, .30); r = g.choice((.034, .038, .042, .046)); col = shade(g.choice(C), g.uniform(.85, 1.15)); x += r
                if g.random() > .06: D.bottle(b, x, y + g.uniform(-.012, .012), z, h=h, r=r, col=col, label=g.choice(LB), square=g.random() < .25)
                x += r + g.uniform(.012, .030)
        b.emit()
    t = Shape("BackBar_Things", 40); z = .971
    for i in range(14): pint(t, -4.55 + .10 * i, 8.45, z, 0.); pint(t, -4.50 + .10 * i, 8.55, z, 0.) if i % 5 else None
    for i in range(10): D.tumbler(t, .55 + .095 * i, 8.46, z, fill=0., r=.036, h=.085)
    t.box((-2.62, 8.48, z + .035), (.34, .26, .07), (.70, .68, .60, 1), ch=.006); [t.box((-2.62 + .002 * i, 8.48, z + .072 + .004 * i), (.30, .22, .003), BONE, yaw=i * 2 - 3, ch=0) for i in range(4)]; t.box((-3.02, 8.47, z + .05), (.16, .20, .10), (.18, .18, .19, 1), ch=.01); t.tube([(-3.02, 8.40, z + .10), (-3.05, 8.36, z + .16), (-2.95, 8.36, z + .16)], .012, (.14, .14, .15, 1), 7)
    D.lamp(t, -4.72 + .0, 8.44, z, h=.40, body=BRASS, paper=(.30, .46, .34, 1), r=.11); [t.lathe([(0, 0), (.05, 0), (.045, .02), (.018, .03), (.018, .06), (.05, .09), (.055, .15), (.05, .15), (.044, .095), (0, .07)], (.70, .58, .30, 1), 14, 'z', (-.75 + .22 * i, 8.47, z)) for i in range(3)]; t.emit()
    r = Shape("Register", 40)                              # an old brass till nobody has the heart to throw out
    with r.at((1.90, 8.62, .97), 0):
        w = .46; r.prism([(.20, 0), (-.26, 0), (-.26, .13), (-.20, .15), (-.12, .28), (-.02, .36), (.20, .36)], w, BRASS, 'x'); r.box((0, -.265, .065), (w - .05, .016, .09), shade(BRASS, 1.1), ch=.006); r.box((0, -.28, .065), (.08, .02, .02), IRN, ch=.004); [r.prism([(-.26, .13), (-.20, .15), (-.12, .28), (-.02, .36), (.20, .36), (.20, 0), (-.26, 0)], .012, shade(BRASS, .85), 'x', (k_ * (w / 2 + .004), 0, 0)) for k_ in (-1, 1)]
        for i in range(6):
            for j in range(4): y, z_ = lerp(-.215, -.135, j / 3), lerp(.155, .262, j / 3); r.rod((-.17 + .068 * i, y, z_), (-.17 + .068 * i, y - .035, z_ + .016), .005, CHROME, 6); r.lathe([(0, -.006), (.014, -.005), (.014, .003), (0, .003)], BONE if (i + j) % 4 else (.62, .18, .14, 1), 10, 'y', (-.17 + .068 * i, y - .036, z_ + .017))
        r.box((0, .08, .44), (w - .06, .14, .18), BRASS, ch=.014); r.box((0, .006, .44), (w - .14, .008, .10), (.20, .20, .19, 1), ch=0); r.prism([(-.18, .53), (.18, .53), (.10, .60), (0, .63), (-.10, .60)], .05, shade(BRASS, 1.1), 'y', (0, .08, 0)); [r.box((-.10 + .066 * i, 0., .44), (.044, .006, .07), BONE, ch=0) for i in range(4)]; r.tube([(w / 2 + .01, -.02, .14), (w / 2 + .05, -.02, .14), (w / 2 + .05, -.14, .22)], .009, IRN, 7); r.lump((w / 2 + .05, -.15, .225), .018, MAH, noise=0, n=9, m=6)
    r.emit()
    for i, (a, b) in enumerate(((-4.72, -2.25), (.25, 2.72), (-2.25, .25))):     # beads from some other Mardi Gras
        q = Shape(f"Beads_{i}", 60); cc = ((.44, .22, .50, 1), (.24, .50, .30, 1), (.80, .62, .22, 1))[i]; n = 46
        for j in range(n + 1): t_ = j / n; q.lump((lerp(a + .06, b - .06, t_), 8.63, 2.44 - (.30 + .05 * i) * 4 * t_ * (1 - t_)), .0135, cc, noise=0, n=7, m=4)
        q.tube([(lerp(a + .06, b - .06, t_ / 16), 8.63, 2.44 - (.30 + .05 * i) * 4 * t_ / 16 * (1 - t_ / 16)) for t_ in range(17)], .005, cc, 5); q.emit()


def over_bar():
    s = Shape("Bar_TV", 40); t = Shape("Bar_TV_Screen", 40); x, z = -3.20, 3.28
    with s.at((x, 8.74, z), 0, roll=9), t.at((x, 8.74, z), 0, roll=9):
        s.box((0, 0, 0), (1.24, .05, .72), (.08, .08, .085, 1), ch=.008); R.frame(s, -.62, .62, -.36, .36, -.034, -.022, .028, (.11, .11, .115, 1)); s.box((0, .045, -.05), (.60, .06, .40), (.10, .10, .105, 1), ch=.012); s.box((.0, -.036, -.345), (.05, .004, .010), (.4, .4, .42, 1), ch=0)
        D.mosaic(t, 1.18, .664, field, nx=132, nz=74, y=-.0285, z0=-.332)
    s.box((x, 8.85, z + .02), (.20, .09, .26), IRN, ch=.004); s.bar((x, 8.86, z), (x, 8.79, z), .08, .08, IRN); s.tube([(x + .30, 8.82, z - .30), (x + .36, 8.88, z - .5), (x + .36, 8.885, 2.90)], .008, BLACK, 6); s.emit(); t.emit()
    b = Shape("IronCrow_Box", 40); tb = Shape("IronCrow_Tube", 60); RED, AM = (.95, .20, .12, 1), (.98, .72, .30, 1)
    with W.on_wall(b, 'N', YN), W.on_wall(tb, 'N', YN):
        b.box((.42, -.030, 3.20), (2.36, .05, .60), (.10, .09, .09, 1), ch=.010); R.frame(b, -.76, 1.60, 2.90, 3.50, -.068, -.045, .03, MAH); S.neon_word(tb, "IRON CROW", .10, 3.07, .23, RED, y=-.085, w=.58, gap=.22, r=.0115)
        crow = [(-.62, 3.10), (-.50, 3.13), (-.40, 3.20), (-.28, 3.27), (-.20, 3.33), (-.13, 3.35), (-.08, 3.32), (.0, 3.305), (-.08, 3.285), (-.12, 3.22), (-.20, 3.14), (-.32, 3.09), (-.44, 3.085), (-.62, 3.055), (-.62, 3.10)]; tb.tube([(u, -.085, z_) for u, z_ in crow], .0115, AM, 8); tb.tube([(-.42, -.085, 3.19), (-.34, -.085, 3.15), (-.24, -.085, 3.17)], .010, AM, 7); [tb.tube([(u, -.085, 3.09), (u - .01, -.085, 3.0), (u + .05, -.085, 2.975)], .009, AM, 7) for u in (-.33, -.25)]; tb.lump((-.125, -.088, 3.315), .011, RED, noise=0, n=8, m=5); tb.tube([(-.66, -.085, 2.955), (1.50, -.085, 2.955)], .0105, RED, 8); [b.rod((u, -.05, 2.955), (u, -.085, 2.955), .006, BLACK, 5) for u in (-.6, .4, 1.4)]; [b.rod((u, -.05, z_), (u, -.085, z_), .006, BLACK, 5) for u, z_ in ((-.40, 3.20), (-.20, 3.14), (-.08, 3.32))]
    b.emit(); tb.emit(); m = B.Mass("Clock")
    with m.at(2.18, YN, 0, yaw=0): B.wall_clock(m, 0., 3.20, r=.21, hour=11.3, col=(.40, .26, .15, 1))
    m.done(); g = Shape("Gator_Head", 40)
    with W.on_wall(g, 'N', YN), g.at((3.85, 0, 3.10)): S.gator_head(g)
    g.emit(); c, gl = Shape("Cooler_Body", 40), Shape("Cooler_Glass", 40)
    with c.at((3.75, YN - .01, 0)), gl.at((3.75, YN - .01, 0)): S.cooler(c, gl, w=1.38)
    c.emit(); gl.emit(); l = Shape("Cooler_Light", 40); l.tube([(3.15, 8.38, 1.725), (4.35, 8.38, 1.725)], .012, (.84, .94, .98, 1), 8); l.emit()
    k = Shape("Cooler_Top", 40); [k.box((3.32 + .34 * i, 8.58, 1.93 + .13), (.32, .40, .26), ((.52, .40, .26, 1), (.60, .48, .32, 1), (.44, .34, .24, 1))[i % 3], yaw=(3, -4, 6)[i % 3], ch=.005) for i in range(3)]; k.emit()
    for i, (x, z_, w, h, pc) in enumerate(((4.95, 1.72, .34, .44, 'boat'), (5.42, 1.80, .40, .30, 'bayou'), (5.95, 1.68, .30, .40, 'flower'), (5.05, 2.26, .36, .28, 'landscape'), (5.55, 2.30, .30, .38, 'leaves'))): I.make_framed(f"Wall_Photo_N{i}", (x, YN - .018, z_), '-Y', w, h, bar=.026, deep=.02, mat=.03, picture=pc, col=((.26, .17, .11, 1), (.50, .38, .20, 1))[i % 2], seed=i + 3)


def field(u, v):
    """a muted game: green field in stripes, white lines, two clumps of men, a bar of score along the top, all of it a little torn"""
    if v > .88: return (.14, .16, .24) if not (.36 < u % 1 or -.42 < u < -.30) else (.62, .64, .70)
    n = noise(u * 26, v * 22, 3)
    if v > .74: return tuple(lerp(.16, .34, n) * k for k in (1., .92, 1.05))
    for cx, cv, c, a in ((-.16, .42, 0, 1), (-.105, .35, 1, -1), (-.21, .30, 0, 1), (.02, .46, 1, -1), (.08, .37, 0, 1), (.055, .28, 1, 1), (.20, .44, 1, -1), (.25, .32, 0, -1), (-.32, .40, 1, 1), (.33, .24, 0, 1)):
        x, y = (u - cx) * 1.78 * a, v - cv; J, P_, H = ((.84, .84, .80), (.84, .84, .80), (.74, .62, .30)) if c == 0 else ((.15, .14, .16), (.70, .58, .28), (.70, .58, .28))      # leaning, one leg forward
        if (x - .030) ** 2 + (y - .062) ** 2 < .0150 ** 2: return H
        if abs(x - .012 - .35 * y) < .020 and .006 < y < .052: return J
        if abs(y - .030 - .4 * x) < .009 and -.02 < x < .058: return J
        if -.050 < y < .008 and (abs(x - .012 + .30 * y) < .0085 or abs(x + .004 - .50 * y) < .0085): return P_
    if any(abs(u - k * (1.18 - .36 * v)) < .0035 for k in (-.38, -.19, 0., .19, .38)) or abs(v - .10) < .010: return (.78, .82, .76)
    if any(abs(u - k * (1.18 - .36 * v)) < .010 and abs(v - q) < .005 for k in [-.45 + .038 * i for i in range(25)] for q in (.30, .54)): return (.66, .72, .64)
    return ((.22, .46, .26) if int((u / (1.18 - .36 * v) + .5) * 10.5) % 2 else (.18, .40, .22))


# ── Douglas's corner ───────────────────────────────────────────────
def booth():
    s = Shape("Booth_Benches", 50)
    with s.at((-5.10, .125, 0), 180): S.booth(s, 1.96, col=VINYL, d=.64, ends=(True, False), seed=2, taped=(.35,), rolls=13)
    with s.at((-6.375, 1.52, 0), 90): S.booth(s, 2.44, col=VINYL, d=.64, ends=(False, True), seed=5, taped=(-.30, .55), rolls=16)
    s.emit(); t = Shape("Booth_Table", 40); x, y = -5.07, 1.34; T = (.40, .22, .12, 1)
    ring = lambda a, z: [(x + p, y + q, z) for p, q in S.rr(1.10 - 2 * a, .92 - 2 * a, .05)]; t.loft([ring(.02, .708), ring(0, .714), ring(0, .744), ring(.008, .750)], T); [t.box((x, y - .345 + .23 * i, .7505), (1.04, .226, .0012), shade(T, (1.06, .95, 1.1, .98)[i]), ch=0) for i in range(4)]; t.lathe([(0, 0), (.27, 0), (.275, .012), (.10, .045), (.055, .08), (.050, .60), (.09, .66), (.20, .70), (.20, .708), (0, .708)], IRN, 24, 'z', (x, y, 0)); t.emit()
    h = Shape("Booth_Table_Things", 40); z = .7515; g = random.Random(2)
    D.ashtray(h, x + .30, y - .22, z, r=.060, col=(.34, .22, .10, 1), butts=6, seed=3, smoke=False); h.box((x + .02, y - .375, z + .065), (.10, .09, .13), CHROME, ch=.008); h.box((x + .02, y - .328, z + .07), (.07, .006, .09), BONE, ch=0); D.bottle(h, x - .10, y - .38, z, h=.16, r=.020, col=(.66, .14, .08, 1), label=BONE); h.lathe([(0, 0), (.032, 0), (.036, .01), (.036, .07), (.033, .07), (.031, .012), (0, .01)], (.84, .52, .22, 1), 18, 'z', (x + .155, y - .37, z)); h.lathe([(0, .012), (.026, .012), (.026, .034), (0, .034)], (.92, .86, .70, 1), 14, 'z', (x + .155, y - .37, z)); h.lathe([(.004, .034), (.007, .045), (0, .064)], (.99, .84, .44, 1), 8, 'z', (x + .155, y - .37, z))
    for i in range(7): a, b = x + g.uniform(-.42, .42), y + g.uniform(-.25, .38); h.tube([(a + .034 * math.cos(q), b + .034 * math.sin(q), z) for q in [6.2832 * j / 16 for j in range(g.choice((11, 16)))]], .0014, shade(T, .66), 4)
    for a, b, r in ((-.34, -.06, .06), (-.30, .16, .05)): h.prism([(r * (1 + .25 * math.sin(3 * q)) * math.cos(q), r * .7 * math.sin(q)) for q in [6.2832 * j / 14 for j in range(14)]], .0012, shade(T, 1.3), 'z', (x + a, y + b, z))
    h.emit(); e = Shape("Empty_Bottle_0", 40); D.bottle(e, -5.33, 1.56, z, h=.235, r=.031, col=(.34, .18, .07, 1), label=BONE); e.emit(); e = Shape("Empty_Bottle_1", 40); D.bottle(e, -4.84, 1.50, z, h=.235, r=.031, col=(.34, .18, .07, 1), label=BONE); e.emit()
    e = Shape("Saltshaker", 40); e.lathe([(0, 0), (.018, 0), (.021, .01), (.017, .055), (.018, .058), (.018, .072), (.010, .080), (0, .081)], [(.86, .87, .84, 1)] * 4 + [CHROME] * 4, 14, 'z', (-4.95, 1.25, z)); e.emit(); e = Shape("Folded_Twenty", 40); e.box((-4.95, 1.25, z + .0006), (.078, .066, .001), (.52, .60, .46, 1), yaw=12, ch=0); e.emit()
    c = Shape("Booth_Sconce", 40); sh = Shape("Booth_Sconce_Shade", 40)
    with W.on_wall(c, 'W', XW), W.on_wall(sh, 'W', XW): u = 1.33; c.lathe([(0, -.03), (.05, -.026), (.065, -.01), (.065, 0), (0, 0)], BRASS, 18, 'y', (u, -.016, 1.78)); c.tube([(u, -.03, 1.78), (u, -.10, 1.75), (u, -.155, 1.77), (u, -.16, 1.82)], .009, BRASS, 8); c.lathe([(.02, 0), (.045, .012), (.045, .02), (0, .02)], BRASS, 14, 'z', (u, -.16, 1.82)); sh.lathe([(.045, 1.84), (.085, 1.89), (.098, 1.96), (.088, 2.03), (.083, 2.03), (.092, 1.96), (.080, 1.895), (.040, 1.845)], (.94, .74, .42, 1), 20, 'z', (u, -.16, 0), loop=True); sh.lathe([(0, 1.85), (.02, 1.86), (.026, 1.90), (0, 1.95)], (.99, .92, .70, 1), 12, 'z', (u, -.16, 0))
    c.emit(); sh.emit()
    for i, (k, at, u, z_, kind) in enumerate((('W', XW, 2.02, 2.44, 'fleur'), ('S', YS, 5.50, 2.42, 'bottle'), ('W', XW, 4.02, 2.52, 'pennant'))):
        b, t = Shape(f"BeerNeon_{i}_Box", 40), Shape(f"BeerNeon_{i}_Tube", 60)
        with W.on_wall(b, k, at), b.at((0, -.018, 0)), W.on_wall(t, k, at), t.at((0, -.018, 0)): w, h_ = S.neon_shape(b, t, kind, u, z_, k=1.15); b.tube([(u + w * .2, -.03, z_ - h_ / 2 + .04), (u + w * .26, -.02, z_ - h_ / 2 - .2), (u + w * .22, -.012, 1.30)], .006, BLACK, 6)
        b.emit(); t.emit()
    for i, (y_, z_, w, h_, pc) in enumerate(((.62, 1.66, .40, .32, 'boat'), (.60, 2.10, .30, .38, 'bayou'), (.58, 2.58, .36, .28, 'landscape'), (2.78, 1.74, .34, .44, 'flower'), (2.66, 2.30, .28, .34, 'leaves'), (1.33, 2.40, .34, .26, 'boat'))): I.make_framed(f"Booth_Photo_{i}", (XW + .016, y_, z_), '+X', w, h_, bar=.026, deep=.02, mat=.03, picture=pc, col=((.26, .17, .11, 1), (.50, .38, .20, 1))[i % 2], seed=i + 13)


def pool():
    S.pool_table("Pool", -.80, 3.0); S.pool_lamp("Pool_Lamp", -.80, 3.0, 1.68, CEIL - .01)
    s = Shape("Cue_Rack", 40)
    with W.on_wall(s, 'S', YS):
        u = 1.20; s.box((u, -.075, 1.80), (.72, .05, .09), MAHL, ch=.008); s.box((u, -.095, .44), (.72, .10, .05), MAHL, ch=.008); [s.box((u + k * .33, -.07, 1.12), (.05, .03, 1.40), MAH, ch=.006) for k in (-1, 1)]; s.box((u, -.058, 1.12), (.62, .014, 1.28), DARK, ch=0)
        for i in range(6):
            if i != 3: x = u - .25 + .10 * i; s.tube([(x, -.115, .466), (x, -.105, .95), (x, -.102, 1.86)], [.0155, .012, .007], ((.72, .54, .32, 1), (.60, .40, .22, 1), (.76, .60, .40, 1))[i % 3], 9); s.tube([(x, -.115, .468), (x, -.109, .74)], .0165, ((.16, .14, .14, 1), (.40, .12, .10, 1), (.18, .24, .36, 1))[i % 3], 9)
        s.prism([(0, 0), (.13, .22), (-.13, .22)], .02, MAHL, 'y', (u + .02, -.05, 2.02)); s.rod((u + .02, 0, 2.20), (u + .02, -.075, 2.20), .012, BRASS, 7); [s.lathe([(0, -.008), (.02, -.006), (.02, .006), (0, .008)], ((.16, .24, .5, 1), (.7, .2, .14, 1), BONE, (.2, .2, .2, 1))[i % 4], 10, 'y', (u - .24 + .034 * i, -.085, 1.925 - .0)) for i in range(0)]
    s.emit()
    for i, (k, at, x, z, w, h, pc) in enumerate((('S', YS, -.55, 2.5, .44, .34, 'bayou'), ('S', YS, -1.9, 2.95, .34, .26, 'boat'), ('S', YS, 2.5, 1.9, .40, .52, 'flower'), ('S', YS, 2.5, 2.5, .36, .28, 'landscape'), ('S', YS, -.5, 1.9, .30, .38, 'leaves'))): I.make_framed(f"Front_Photo_{i}", (x, YS + .016, z), '+Y', w, h, bar=.028, deep=.02, mat=.03, picture=pc, col=((.50, .38, .20, 1), (.26, .17, .11, 1))[i % 2], seed=i + 30)


def machines():
    P, g = Shape("Pinball_Body", 40), Shape("Pinball_Glass", 40)
    with P.at((-6.20, 3.36, 0), 90), g.at((-6.20, 3.36, 0), 90): S.pinball(P); S.pinball_glass(g)
    P.emit(); g.emit(); c = Shape("MissileCmd_Cab", 40)
    with c.at((XW + .035, 4.72, 0), 90): S.cabinet(c)
    c.emit(); c = Shape("Cig_Machine", 40)
    with c.at((XW + .055, 7.14, 0), 90): S.cig_machine(c)
    c.emit(); c = Shape("ATM", 40)
    with c.at((XW + .055, 8.18, 0), 90): S.cash_machine(c)
    c.emit(); j = Shape("Jukebox_Body", 50)
    with j.at((XE - .055, 3.95, 0), -90): S.jukebox(j)
    j.emit(); l = Shape("Jukebox_LightBar", 40); l.tube([(5.72, 3.74, .735), (5.72, 4.16, .735)], .012, (.98, .84, .50, 1), 8); l.emit()
    for i, (y, z, w, h, pc) in enumerate(((5.62, 1.80, .46, .58, 'flower'), (6.24, 1.72, .30, .38, 'leaves'), (6.22, 2.24, .38, .30, 'bayou'), (7.9, 2.06, .44, .34, 'boat'))): I.make_framed(f"West_Photo_{i}", (XW + .016, y, z), '+X', w, h, bar=.03, deep=.02, mat=.03, picture=pc, col=((.50, .38, .20, 1), (.26, .17, .11, 1))[i % 2], seed=i + 50)
    s = Shape("Stacked_Chairs_Rail", 40); s.box((-6.20, 5.90, .49), (.34, .90, .04), MAHL, ch=.008); [s.prism([(0, 0), (.28, 0), (.05, -.30), (0, -.30)], .03, MAH, 'y', (-6.375, 5.90 + k * .38, .47)) for k in (-1, 1)]; pint(s, -6.20, 5.72, .511, .1); D.ashtray(s, -6.18, 6.02, .511, r=.055, col=(.56, .58, .56, 1), butts=3, seed=9, smoke=False); s.emit()


# ── the chalk table ────────────────────────────────────────────────
def chalk_corner():
    s = Shape("Chalk_Benches", 50)
    with s.at((XE - .025, 1.72, 0), -90): S.booth(s, 2.92, col=GREENV, d=.62, ends=(True, False), seed=8, taped=(.5,), rolls=19)
    with s.at((5.16, .125, 0), 180): S.booth(s, 1.22, col=GREENV, d=.64, ends=(False, True), seed=9, rolls=8)
    s.emit(); t = Shape("Chalk_Table", 40); x, y, w, d = 5.09, 1.98, 1.08, 2.20; SL = (.16, .17, .17, 1)
    t.box((x, y, .722), (w, d, .05), MAHL, ch=.006); t.box((x, y, .7485), (w - .14, d - .14, .004), SL, ch=0); [t.box((x + k * (w / 2 - .035), y, .749), (.07, d, .008), MAH, ch=.003) for k in (-1, 1)]; [t.box((x, y + k * (d / 2 - .035), .749), (w - .14, .07, .008), MAH, ch=.003) for k in (-1, 1)]
    for k in (-1, 1): t.box((x, y + k * .80, .36), (.13, .13, .66), MAH, ch=.010); t.prism([(-.40, 0), (.40, 0), (.40, .05), (.12, .10), (-.12, .10), (-.40, .05)], .12, MAH, 'y', (x, y + k * .80, 0)); t.box((x, y + k * .80, .685), (.80, .09, .05), MAH, ch=.005)
    t.box((x, y, .30), (.05, 1.56, .10), MAH, ch=.006); t.emit()
    c = Shape("Chalk_Drawings", 40); Z_ = .7508; W_, Y_, P_ = (.86, .86, .82, 1), (.84, .74, .36, 1), (.80, .50, .52, 1); ln = lambda L, col, ww=.008: c.ribbon(L, ww, lambda a, b: (a, b, Z_), col, lift=.0003, t=.0005, out=(0, 0, 1)); circ = lambda a, b, r, k=14, t0=0., t1=6.2832: [(a + r * math.cos(lerp(t0, t1, i / k)), b + r * math.sin(lerp(t0, t1, i / k))) for i in range(k + 1)]
    ln(circ(5.27, 1.63, .17), W_); [ln(circ(5.27 + k * .06, 1.68, .014, 8), W_) for k in (-1, 1)]; ln(circ(5.27, 1.61, .085, 9, 3.5, 5.9), W_); ln([(5.19, 2.55), (5.15, 2.72), (5.19, 2.90), (5.23, 2.72), (5.19, 2.55)], Y_); [ln([(5.19 + k * .035, 2.62), (5.19 + k * .085, 2.55), (5.19 + k * .02, 2.58)], Y_) for k in (-1, 1)]; [ln([(5.16 + .03 * i, 2.52), (5.15 + .035 * i, 2.45)], P_) for i in range(3)]
    for a, b, r in ((4.80, 2.35, .05), (4.95, 2.46, .035), (4.72, 2.52, .04)): ln([(a + r * (1 if i % 2 == 0 else .42) * math.cos(math.pi * i / 5 + 1.57), b + r * (1 if i % 2 == 0 else .42) * math.sin(math.pi * i / 5 + 1.57)) for i in range(11)], Y_, .006)
    for i in range(6): L_ = .25 + .05 * ((i * 7) % 3); ln([(4.68 + L_ * j / 14, 1.16 + .05 * i + .010 * math.sin(j * 2.3 + i)) for j in range(15)], W_, .006)
    ln([(5.45, 1.10), (5.52, 1.20), (5.42, 1.30), (5.54, 1.40), (5.40, 1.50)], P_); [ln([(4.72 + .08 * i, 1.86), (4.72 + .08 * i, 2.10)], W_, .006) for i in range(4)]; [ln([(4.66, 1.90 + .08 * i), (5.02, 1.90 + .08 * i)], W_, .006) for i in range(3)]; c.emit()
    h = Shape("Chalk_Table_Things", 40); z = .7512
    pint(h, 4.79, 2.33 - .0, z, .55); pint(h, 5.43, 1.28, z, .35); [h.lathe([(0, 0), (.018, 0), (.020, .004), (.024, .060), (.021, .060), (.017, .012), (0, .012)], (.78, .83, .82, 1), 14, 'z', (4.74 + .04 * (i % 2), 1.58 + .085 * i, z)) for i in range(6)]; D.bottle(h, 5.45, 2.08, z, h=.235, r=.031, col=(.24, .36, .18, 1), label=BONE)
    [h.rod((5.42 + .03 * i, 2.62 + .012 * i, z + .006), (5.50 + .03 * i, 2.66 + .010 * i, z + .006), .006, (W_, Y_, P_, (.5, .66, .8, 1))[i], 7) for i in range(4)]; h.lathe([(0, 0), (.040, 0), (.040, .06), (.036, .06), (.036, .006), (0, .006)], (.44, .46, .44, 1), 18, 'z', (5.47, 2.93, z)); [h.rod((5.47 + .015 * math.cos(i * 1.3), 2.93 + .015 * math.sin(i * 1.3), z + .008), (5.47 + .026 * math.cos(i * 1.3), 2.93 + .026 * math.sin(i * 1.3), z + .095), .006, (W_, Y_, P_, (.5, .66, .8, 1))[i % 4], 7) for i in range(5)]; h.box((4.72, 2.86, z + .018), (.13, .05, .034), (.34, .30, .26, 1), yaw=30, ch=.006); h.emit()
    b = Shape("Chalk_Bench_W", 40); b.box((4.21, 2.03, .445), (.38, 1.90, .05), MAHL, ch=.008)
    for k in (-1, 1): b.prism([(-.17, 0), (-.10, 0), (-.04, .12), (.04, .12), (.10, 0), (.17, 0), (.14, .42), (-.14, .42)], .05, MAH, 'y', (4.21, 2.03 + k * .78, 0))
    b.box((4.21, 2.03, .24), (.04, 1.5, .10), MAH, ch=.006); b.emit()
    p = Shape("Emily_Purse", 40)
    with p.at((5.98, 2.70, .49), 82): p.loft([[(a * .13 * f, b * .055 * f2 - .0, z_) for a, b in [(math.copysign(abs(math.cos(q)) ** .6, math.cos(q)), math.copysign(abs(math.sin(q)) ** .6, math.sin(q))) for q in [6.2832 * i / 16 for i in range(16)]]] for z_, f, f2 in ((0, .92, 1.), (.02, 1., 1.15), (.10, .98, 1.05), (.17, .86, .55), (.185, .84, .40))], (.36, .18, .14, 1)); p.box((0, 0, .188), (.20, .016, .012), BRASS, ch=.003); p.tube([(-.09, 0, .18), (-.10, .03, .27), (0, .05, .33), (.10, .03, .27), (.09, 0, .18)], .006, (.30, .14, .11, 1), 7)
    p.emit(); l = Shape("Chalk_Lamp_Shade", 40); x, y = 5.09, 1.98; l.tube([(x, y, 2.0), (x, y, CEIL)], .007, BLACK, 7); l.lathe([(0, 0), (.055, 0), (.05, -.03), (0, -.035)][::-1], BRASS, 16, 'z', (x, y, CEIL)); l.lathe([(.022, 2.03), (.035, 2.0), (.05, 1.98), (.17, 1.90), (.225, 1.82), (.228, 1.82), (.176, 1.908), (.056, 1.99), (.04, 2.01), (.03, 2.04)][::-1], (.52, .14, .10, 1), 26, 'z', (x, y, 0), loop=True); l.lathe([(.018, 1.90), (.022, 2.02), (.030, 2.035), (0, 2.05)], BRASS, 12, 'z', (x, y, 0)); l.emit(); l = Shape("Chalk_Lamp_Bulb", 40); l.lathe([(0, 1.77), (.025, 1.78), (.034, 1.81), (.022, 1.86), (.015, 1.90), (0, 1.91)], (.98, .88, .62, 1), 14, 'z', (x, y, 0)); l.emit()
    for i, (k, at, o, u, z_, w_, h_, c_) in enumerate((('E', XE, 1, -2.90, 1.82, .36, .52, (.78, .62, .28, 1)), ('E', XE, 1, -2.38, 1.70, .28, .38, (.30, .38, .48, 1)), ('E', XE, 1, -1.86, 1.84, .34, .50, (.58, .18, .14, 1)), ('E', XE, 1, -1.32, 1.72, .26, .36, (.80, .76, .64, 1)), ('E', XE, 1, -.76, 1.86, .40, .30, (.36, .46, .34, 1)))):
        f = Shape(f"Chalk_Corner_Flyer_{i}", 40)           # gig posters, pictures only
        with W.on_wall(f, k, at), f.at((u, -.018, z_), 0, pitch=(-2, 3, 1, -3, 2)[i]): f.box((0, -.003, 0), (w_, .005, h_), c_, ch=.001); q = shade(c_, .55); f.prism([(w_ * .34 * math.cos(6.2832 * j / 14) * (1 if j % 2 else .5), h_ * .10 + w_ * .34 * math.sin(6.2832 * j / 14) * (1 if j % 2 else .5)) for j in range(14)], .003, q, 'y', (0, -.007, 0)) if i % 2 == 0 else f.lathe([(0, -.003), (w_ * .30, -.002), (w_ * .30, 0), (0, 0)], q, 20, 'y', (0, -.0055, h_ * .12)); [f.box((0, -.007, -h_ * .28 - .03 * j), (w_ * (.66 - .14 * j), .003, .010), q, ch=0) for j in range(3)]; [f.box((a * w_ * .45, -.007, b * h_ * .46), (.04, .004, .02), (.80, .78, .66, 1), yaw=0, pitch=30 * a * b, ch=0) for a in (-1, 1) for b in (-1, 1)]
        f.emit()
    b, t = Shape("Open_Neon_Box", 40), Shape("Open_Neon_Tube", 60)
    with W.on_wall(b, 'S', YS), W.on_wall(t, 'S', YS): S.neon_shape(b, t, 'glass', -4.85, 2.16, k=.95, y=-.11); [b.tube([(-4.85 + k * .17, -.02, 2.44), (-4.85 + k * .17, -.02, 2.76)], .006, IRN, 6) for k in (-1, 1)]
    b.emit(); t.emit()
    x, y = 2.80, 2.60; h = Shape("HighTop_Table", 40); h.lathe([(0, 1.02), (.35, 1.02), (.362, 1.03), (.362, 1.05), (.35, 1.06), (0, 1.06)], MAHL, 30, 'z', (x, y, 0)); h.lathe([(0, 0), (.26, 0), (.265, .012), (.10, .04), (.045, .08), (.040, .94), (.08, .98), (.20, 1.01), (.20, 1.02), (0, 1.02)], IRN, 24, 'z', (x, y, 0)); pint(h, 2.90, 2.60, 1.061, .15); h.lathe([(0, 0), (.046, 0), (.046, .004), (0, .004)], (.66, .52, .34, 1), 18, 'z', (2.70, 2.50, 1.061)); D.ashtray(h, 2.72, 2.72, 1.061, r=.055, col=(.34, .22, .10, 1), butts=3, seed=4, smoke=False); h.emit(); S.stool("HighTop_Stool_0", 2.80, 2.02, h=.78, col=GREENV, seed=11); S.stool("HighTop_Stool_1", 2.84, 3.20, h=.78, col=GREENV, seed=12, torn=True)


def east_side():
    """darts, the slate of drinks, and the hall to the back door"""
    s = Shape("Dartboard", 40)
    with W.on_wall(s, 'E', XE): s.box((-5.50, -.022, 1.73), (.94, .03, 1.02), (.18, .15, .13, 1), ch=.006); R.frame(s, -5.99, -5.01, 1.20, 2.26, -.045, -.018, .05, MAH)
    with W.on_wall(s, 'E', XE), s.at((-5.50, -.036, 0)): D.dartboard(s, z=1.73)
    with W.on_wall(s, 'E', XE):
        for u, z in ((-5.47, 1.80), (-5.60, 1.68), (-5.43, 1.62)): s.rod((u, -.07, z), (u + .01, -.16, z + .012), .004, CHROME, 6); s.rod((u + .004, -.10, z + .004), (u + .008, -.13, z + .008), .006, BRASS, 6); [s.box((u + .012, -.178, z + .014), (.032, .034, .0015) if k else (.0015, .034, .032), (.62, .16, .12, 1), ch=0) for k in (0, 1)]
    s.emit(); m = Shape("Oche_Tape", 40); m.box((4.02, 5.50, .0022), (.05, .62, .003), (.74, .70, .56, 1), ch=0); m.emit()
    b = Shape("Specials_Board", 40)                        # chalk that has been wiped too often to read
    with W.on_wall(b, 'E', XE):
        for u, z, w, h in ((-6.62, 2.05, .74, .92), (-6.20, 1.50, .0, .0)):
            if w: b.box((u, -.028, z), (w, .018, h), (.13, .15, .14, 1), ch=0); R.frame(b, u - w / 2 - .03, u + w / 2 + .03, z - h / 2 - .03, z + h / 2 + .03, -.05, -.018, .05, MAHL); b.box((u, -.055, z - h / 2 - .03), (w, .06, .02), MAHL, ch=.004); [b.ribbon([(u - w * .38 + (w * (.70 - .1 * (i % 3))) * j / 20, z + h * .36 - .13 * i + .016 * math.sin(j * 1.9 + i * 2)) for j in range(21)], .009, lambda a, c: (a, -.0375, c), ((.80, .80, .76, 1), (.80, .70, .38, 1), (.74, .46, .44, 1))[i % 3], lift=.0005, t=.0006, out=(0, -1, 0)) for i in range(6)]
        s2 = None
    b.emit()
    for i, (y, z, w, h, pc) in enumerate(((4.72, 1.78, .36, .28, 'boat'), (4.70, 2.24, .30, .38, 'flower'), (3.95, 2.20, .60, .44, 'bayou'), (3.28, 2.16, .30, .38, 'landscape'))): I.make_framed(f"East_Photo_{i}", (XE - .016, y, z), '-X', w, h, bar=.03, deep=.02, mat=.03, picture=pc, col=((.26, .17, .11, 1), (.50, .38, .20, 1))[i % 2], seed=i + 70)
    X0, X1, Y0, Y1, H = 6.6, 8.6, 6.9, 8.9, 3.0; c = (.50, .46, .38, 1); w = Shape("Hall_Walls", 40); dr = [(-8.31, -7.39, 0., 2.12)]; rd = [(7.19, 8.03, 0., 2.10)]
    for k, at, a, b_, hs in (('N', Y1, X0, X1, []), ('S', Y0, -X1, -X0, []), ('E', X1, -Y1, -Y0, [])):
        with W.on_wall(w, k, at): e = .2 if k in 'NS' else 0.; W.holed(w, a - e * (k != 'E'), b_ + e, -.3, H + .3, .20, shade(c, .9), []); [w.box((lerp(a, b_, (i + .5) / 10), -.010, H / 2), ((b_ - a) / 10 - .006, .018, H), shade(c, .94 + .03 * (i * 3 % 5)), ch=.003) for i in range(10)]; w.box(((a + b_) / 2, -.028, .08), (b_ - a, .018, .16), DARK, ch=.004)
    w.box((7.6, 7.9, H + .1), (2.2, 2.2, .2), (.44, .40, .34, 1), ch=0); w.emit(); f = Shape("Hall_Floor", 40); [f.box((6.5 + .305 * (i + .5), 6.9 + .2857 * (j + .5), -.012), (.300, .281, .026), ((.44, .42, .36, 1), (.20, .18, .17, 1))[(i + j) % 2], ch=.002) for i in range(7) for j in range(7)]; f.box((7.5, 7.9, -.13), (2.2, 2.1, .2), (.2, .18, .16, 1), ch=0); f.emit()
    j = Shape("Hall_Casings", 40)
    with W.on_wall(j, 'E', XE): R.frame(j, *neg(HALL), 0., .20, .03, MAH, foot=False); R.casing(j, *neg(HALL), MAH, w=.12, y=-.018, head=.16, chips=1, seed=5); j.box((-7.85, .10, .006), (1.0, .24, .020), (.40, .32, .22, 1), ch=.004)
    with W.on_wall(j, 'E', X1): R.casing(j, *dr[0], DARK, y=-.018, chips=0)
    with W.on_wall(j, 'N', Y1): R.casing(j, *rd[0], DARK, y=-.018, chips=0)
    j.emit(); d = Shape("Back_Door", 40)
    with d.at((X1 - .030, 8.31, .01), -90): d.box((.46, 0, 1.05), (.90, .045, 2.09), (.30, .34, .32, 1), ch=.006); [d.box((.46 + k * .0, -.024, z), (.74, .006, .78), (.33, .37, .35, 1), ch=.003) for k, z in ((0, .55), (0, 1.56))]; d.tube([(.08, -.085, 1.04), (.84, -.085, 1.04)], .018, CHROME, 9); [d.box((u, -.055, 1.04), (.08, .07, .09), CHROME, ch=.006) for u in (.09, .83)]; d.box((.46, -.025, .14), (.84, .006, .22), (.52, .52, .50, 1), ch=.002)
    d.emit(); d = Shape("Restroom_Door", 40)
    with d.at((7.21, Y1 - .030, .01), 0): R.panel_door(d, .80, 2.08, (.28, .36, .34, 1), t=.04, seed=8, chips=4, lock=False); d.lathe([(0, -.004), (.07, -.003), (.07, 0), (0, 0)], BRASS, 20, 'y', (.40, -.022, 1.60)); d.prism([(-.022, -.04), (.022, -.04), (.012, .012), (-.012, .012)], .004, BLACK, 'y', (.40, -.027, 1.60)); d.lump((.40, -.028, 1.632), .013, BLACK, noise=0, n=8, m=5)
    d.emit(); e = Shape("Exit_Sign", 40); e.box((X1 - .06, 7.85, 2.42), (.07, .40, .20), (.16, .16, .17, 1), ch=.006); e.box((X1 - .098, 7.85, 2.42), (.008, .35, .15), (.84, .18, .12, 1), ch=0); e.prism([(-.10, -.02), (.02, -.02), (.02, -.05), (.10, 0), (.02, .05), (.02, .02), (-.10, .02)], .004, BONE, 'x', (X1 - .104, 7.85, 2.42)); e.emit()
    k = Shape("Kegs", 40); S.keg(k, 6.92, 7.16, 0.); S.keg(k, 7.36, 7.14, 0.); S.keg(k, 6.94, 7.16, .60); S.keg(k, 7.82, 7.14, 0.); k.emit(); h = Shape("Hand_Truck", 40); [h.tube([(8.20 + q * .17, 6.98, .18), (8.20 + q * .17, 6.98, 1.10), (8.20 + q * .12, 7.01, 1.24), (8.20, 7.02, 1.28)], .014, (.60, .18, .12, 1), 8) for q in (-1, 1)]; [h.box((8.20, 6.98, z), (.34, .02, .03), (.60, .18, .12, 1), ch=.003) for z in (.35, .65, .95)]; h.box((8.20, 7.11, .025), (.38, .26, .012), (.50, .16, .11, 1), ch=.003); [h.lathe([(0, -.025), (.10, -.025), (.11, -.015), (.11, .015), (.10, .025), (0, .025)], BLACK, 18, 'x', (8.20 + q * .22, 6.99, .115)) for q in (-1, 1)]; h.emit()
    c_ = Shape("Hall_Crates", 40); [c_.box((8.34, 8.60, .16 + .30 * i), (.36, .44, .28), ((.52, .40, .26, 1), (.60, .48, .32, 1), (.36, .30, .44, 1))[i], yaw=(2, -5, 4)[i], ch=.006) for i in range(3)]; c_.emit(); b = Shape("Hall_Bulb", 40); b.lathe([(0, 2.70), (.022, 2.71), (.032, 2.75), (.018, 2.80), (.014, 2.83), (0, 2.83)], (.98, .92, .72, 1), 14, 'z', (7.60, 7.85, 0)); b.emit(); b = Shape("Hall_Bulb_Cord", 40); b.tube([(7.60, 7.85, 2.82), (7.60, 7.85, 3.0)], .006, BLACK, 6); b.lathe([(.016, 2.82), (.020, 2.86), (0, 2.88)], BRASS, 10, 'z', (7.60, 7.85, 0)); b.emit()
    for i, (x, y) in enumerate(((-3.60, 2.60), (3.20, 4.60))): I.make_ceiling_fan(f"Fan_{i}", x, y, CEIL - .01, blades=4, r=.72, drop=.42, blade_col=MAHL, metal=BRASS, phase=.3 + i, light=False); l = Shape(f"Fan_{i}_LightKit", 40); l.lathe([(0, -.16), (.05, -.155), (.10, -.12), (.115, -.07), (.09, -.02), (.05, 0), (0, 0)], [(.94, .84, .60, 1)] * 5 + [BRASS] * 2, 20, 'z', (x, y, CEIL - .01 - .42 - .13)); l.emit()
    w = B.Mass("Wall_Plates")
    with w.at(0, YS + .018, 0, yaw=math.pi): B.screw_plate(w, -2.02, 1.42)
    w.done()


# ── outside ────────────────────────────────────────────────────────
def outside():
    YF = -.14; row = [(-38.4, 9.0, 'gallery', 'brick'), (-29.6, 5.0, 'shotgun', 'siding'), (-22.0, 7.4, 'cottage', 'siding'), (-12.6, 9.4, 'gallery', 'brick'), (-4.4, 5.0, 'shotgun', 'siding'), (3.2, 8.4, 'balcony', 'brick'), (11.4, 5.0, 'shotgun', 'siding'), (18.2, 6.6, 'cottage', 'siding'), (27.2, 9.2, 'gallery', 'brick'), (37.4, 8.4, 'balcony', 'brick')]
    own = [(-38.0, 9., 'gallery', 'brick'), (-29.4, 5., 'shotgun', 'siding'), (-22.4, 7.4, 'cottage', 'siding'), (-12.9, 9.4, 'balcony', 'brick'), (14.6, 8.4, 'gallery', 'brick'), (22.6, 5., 'shotgun', 'siding'), (29.2, 5., 'shotgun', 'siding'), (38., 9., 'gallery', 'brick')]
    M.street(YF, -6.75, 8.95, 9.4, row, own, z=-.17, seed=1, cars=((5.6, 0, (.14, .16, .20, 1), 'sedan', 'X'), (-7.15, 0, (.46, .14, .11, 1), 'pickup', 'X'), (-2.0, 1, (.58, .56, .50, 1), 'sedan', '-X'), (13.5, 1, (.24, .34, .30, 1), 'sedan', 'X'), (-19., 1, (.34, .36, .40, 1), 'suv', '-X'), (24., 0, (.60, .58, .52, 1), 'sedan', 'X')), lamps=((-1.6, 0), (-20.5, 1), (18.6, 1), (30., 0), (-31., 0), (6.4, 1)), bins=((-5.6, 0), (9.4, 1)))
    o = bpy.data.objects.get("Out_Streetlight_0")
    if o: o.name = "Street_Lamp_Head"; o.data.name = "Street_Lamp_Head"
    # the house the bar is in: two floors of old brick, its gallery on iron posts over our stretch of walk
    creole("Out_Own_House", 1.10, YF + .02, '-Y', w=15.5, d=9.6, wall=CW[3], shut=SH[0], roof=(.34, .32, .31, 1), kind='gallery', style='brick', seed=4, det=1, z0=-.02, bays=5, iron=IRON, lit=()); M.hollow("Out_Own_House", 3.50)
    F = O.Shape(O._house_frame(0., YF + .01, -.02, '-Y')); H = [((h[0] + h[1]) / 2, h[2] + .02 if h[2] else 0., h[1] - h[0], h[3] - h[2] + (.02 if not h[2] else 0)) for h in (SW, SE, (DOOR[0], DOOR[1], 0., TRAN[3]))]; g = random.Random(6); O._wall(F, -6.66, 8.86, 0., 3.56, H, 'brick', CW[3], 2, g); tr = (.22, .30, .25, 1)
    for u, z, w, h in H: F.box(u - w / 2 - .10, u + w / 2 + .10, 0, .07, z + h, z + h + .16, tr, skip=('-v',)); [F.box(u + k * (w / 2 + .05) - .05, u + k * (w / 2 + .05) + .05, 0, .05, z, z + h, tr, skip=('-v',)) for k in (-1, 1)]; (F.box(u - w / 2 - .14, u + w / 2 + .14, 0, .12, z - .09, z, tr, skip=('-v',)) if z > .1 else None)
    for u in (SW[0], SE[0]): [F.box(u + k * .5 + (.95 if k > 0 else .95) - .0 + k * (.45 + .42) - .24, u + .95 + k * (1.37) + .24, .0, .05, 1.0, 2.84, shade(tr, 1.1)) for k in (-1, 1)]
    F.box(-6.7, 8.9, 0, .12, -.20, .10, (.44, .42, .38, 1)); F.emit("Out_Own_Front"); s = Shape("Out_Own_Backs", 40); s.box((1.1, 9.28, 1.8), (15.5, .34, 3.9), (.50, .28, .20, 1), ch=0); s.box((-6.72, 4.6, 1.8), (.14, 9.4, 3.9), (.50, .28, .20, 1), ch=0); s.box((8.90, 4.6, 1.8), (.14, 9.4, 3.9), (.50, .28, .20, 1), ch=0); s.box((7.7, 3.4, 1.8), (1.6, 6.4, 3.9), (.44, .26, .19, 1), ch=0); s.emit()
    w = Shape("Out_Walk_Bench", 40); [w.box((-3.4, -.62 - .11 * i, .44), (1.5, .09, .035), (.40, .28, .18, 1), ch=.005) for i in range(3)]; [w.box((-3.4, -.43, .62 + .13 * i), (1.5, .03, .09), (.40, .28, .18, 1), ch=.005) for i in range(2)]; [w.tube([(-3.4 + k * .62, -.43, .80), (-3.4 + k * .62, -.47, .42), (-3.4 + k * .62, -.84, .42), (-3.4 + k * .62, -.86, -.02)], .016, IRN, 8) for k in (-1, 1)]; [w.tube([(-3.4 + k * .62, -.47, .42), (-3.4 + k * .62, -.42, -.02)], .016, IRN, 8) for k in (-1, 1)]; w.lathe([(0, 0), (.13, 0), (.14, .01), (.13, .50), (.145, .52), (.12, .52), (.11, .46), (0, .46)], (.36, .36, .35, 1), 18, 'z', (.28, -.45, -.02)); w.emit()


def main():
    clear_scene(); outside(); room(); front(); bar(); bar_things(); back_bar(); over_bar(); booth(); pool(); machines(); chalk_corner(); east_side()
    out("new_orleans_bar", gamma=.66)


if __name__ == "__main__": main()
