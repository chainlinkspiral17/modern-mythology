"""Bernie's public housing unit — vol 5 prologue, draft 2 (2026-12-25).

Reads from vol5_prelude_arcana_ep08_autumn_crop.json ("This fall"):
  10 "her public housing unit … the small living space, or fiddle with her decade
      plus personal computer to keep it just barely relevant"
  11 "Bernie kept plants as pets, made her own minimal collage textured fabric
      artworks and dressed exclusively in sweat clothes. She aspired to quilting"
  12 "she was instead enjoying a book series introduced to her by a visiting author"
The unit is laid out after the painting the scene shows (vol5_prelude_ep08_autumn_crop.jpg):
the old computer on its desk at the left, a dark-framed window on red trees and brick towers,
the easy chair with a quilt begun, her pictures of cloth, the green sofa, plants on every
ledge. Draft 2: the plants leaf by leaf, the pictures sewn piece on piece, a kitchen, a hall and a
bedroom door that can be looked into; brick towers and red trees across the court.
Liza's hillside, which this file held in draft 1, has a builder of its own: build_liza_hillside.py.

The unit x -3.2..3.2, y 0..6.6 on the second floor (the court is at z -6). Plan: v5p_bernie_unit.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene
from _props.stage_kit import out
from _props.deep_works import Shape, shade
from _props import deep_in as I, deep_out as O, deep_plants as P, deep_textile as T
from _props.deep_den import *
from _props.deep_desert import noise
from _props.deep_suburb import sheet, ladder, turf, slabs

WALL, CEIL, OAKW, WALNUT, BASE = (.66, .60, .50, 1), (.70, .66, .57, 1), (.44, .28, .15, 1), (.25, .155, .09, 1), (.11, .11, .115, 1)
RUST, SAGE, CREAM, SLATE, PLUM, OCHRE, UMBER, TEAL = (.54, .19, .07, 1), (.20, .25, .16, 1), (.68, .60, .45, 1), (.13, .17, .20, 1), (.32, .10, .09, 1), (.58, .38, .13, 1), (.28, .17, .11, 1), (.13, .24, .24, 1)
CLOTH = [RUST, SAGE, CREAM, SLATE, PLUM, OCHRE, UMBER, TEAL]
X, D, H = 3.2, 6.6, 2.55


def unit():
    shell("Unit", -X, X, 0, D, H, WALL, {'N': [(-1.0, 2.1, .84, 2.44)], 'S': [(2.35, .92, 0, 2.05), (.55, .85, 0, 2.05)]}, trimc=BASE, ceil=CEIL, skirt=.10, rail=0, crown=False)
    s = Shape("Unit_Floor"); g = random.Random(2); s.box((0, D / 2, -.06), (2 * X + .5, D + .5, .12), (.40, .34, .27, 1), ch=0)                       # terrazzo, long polished, with brass strips
    for i in range(3): s.box((-X + 1.6 * (i + 1), D / 2, .0008), (.012, D, .003), (.52, .42, .24, 1), ch=0)
    for i in range(4): s.box((0, 1.32 * (i + 1), .0008), (2 * X, .012, .003), (.52, .42, .24, 1), ch=0)
    for i in range(1500):
        x, y, a, r = g.uniform(-X, X), g.uniform(0, D), g.uniform(0, 6), g.uniform(.006, .017); s.add([(x + r * math.cos(a + k * 1.5708) * (1 if k % 2 else .6), y + r * math.sin(a + k * 1.5708) * (1 if k % 2 else .6), .0012) for k in range(4)], [[0, 1, 2, 3]], g.choice(((.56, .50, .40, 1), (.24, .19, .15, 1), (.50, .36, .24, 1), (.33, .31, .29, 1))), closed=False)
    s.emit()
    # the window: dark metal, two double sashes; its sill wide enough for eight pots; the heater's long cover under it
    I.make_deep_window("Unit_Window", -1.0, D + .1, '-Y', w=2.1, h=1.60, z_mid=1.64, units=2, col=(.13, .115, .105, 1), stool=.05, glass=False, casing=False)
    s = Shape("Sill_And_Heater"); C = (.62, .57, .48, 1)
    s.box((-1.0, D - .12, .815), (2.5, .36, .05), (.42, .33, .25, 1), ch=.010); s.box((-1.0, D - .13, .42), (2.9, .24, .62), C, ch=.012); s.box((-1.0, D - .13, .05), (2.86, .20, .10), shade(C, .5), ch=0)
    for k in range(5):
        for j in range(4): s.box((-2.12 + .56 * k, D - .254, .60 + .030 * j), (.48, .012, .016), shade(C, .55), ch=0)
    for k in range(4): s.box((-1.84 + .56 * k, D - .252, .42), (.008, .008, .60), shade(C, .72), ch=0)
    s.box((.32, D - .256, .62), (.10, .012, .08), shade(C, .85), ch=.003); s.lathe([(0, -.03), (.018, -.028), (.02, 0)], BLACK, 12, 'y', (.32, D - .262, .62)); s.emit()
    I.make_curtain_pair("Curtains", -1.0, D, '-Y', w=2.35, z_top=2.47, z_bot=.92, off=.20, pane=.34, col=(.66, .57, .38, 1), rod_col=(.20, .15, .10, 1), folds=5, deep=.05, seed=4, over=.10)
    I.make_real_door("Hall_Door", 2.35, -.1, axis='X', hinge=1, swing=1, w=.92, h=2.05, col=(.40, .36, .30, 1), trim=(.30, .27, .23, 1)); I.make_real_door("Bed_Door", .55, -.1, axis='X', hinge=-1, swing=-1, open_deg=62, w=.85, h=2.05, col=(.62, .57, .47, 1), trim=(.50, .45, .37, 1))
    s = Shape("Hall_Door_Things"); [s.box((2.05, -.066 + .0, z), (.07, .03, .05), (.60, .52, .34, 1), ch=.005) for z in (1.22,)]; s.tube([(2.05, -.045, 1.22), (2.12, -.03, 1.15), (2.20, -.045, 1.215)], .003, (.6, .55, .4, 1), 5); s.lathe([(0, -.012), (.012, -.01), (.014, 0)], (.6, .55, .4, 1), 10, 'y', (2.35, -.055, 1.50)); s.emit()
    # what the bedroom door shows: the foot of a bed, a lamp left on
    s = Shape("Bedroom"); W = (.52, .46, .37, 1)
    s.box((.3, -3.1, 1.27), (3.4, .1, 2.6), W, ch=0); s.box((-1.35, -1.65, 1.27), (.1, 2.9, 2.6), W, ch=0); s.box((1.80, -1.65, 1.27), (.1, 2.9, 2.6), shade(W, .9), ch=0); s.box((.3, -1.65, 2.6), (3.4, 3.0, .1), CEIL, ch=0); s.box((.3, -1.65, -.06), (3.4, 3.0, .12), (.36, .31, .25, 1), ch=0)
    s.box((.05, -2.2, .30), (1.0, 1.7, .22), UMBER, ch=.01); [s.box((.05 + a, -2.2 + b, .10), (.06, .06, .2), WALNUT, ch=0) for a in (-.44, .44) for b in (-.78, .78)]; cushion(s, (.05, -2.2, .50), (1.0, 1.7, .20), CREAM, seed=3, r=.08, crown=.02); s.box((.05, -3.02, .62), (1.06, .05, 1.0), WALNUT, ch=.02)
    with s.at((.05, -1.95, 0)): drape(s, -.60, .60, [(-.62, .18), (-.61, .45), (-.55, .625), (-.2, .635), (.35, .635), (.42, .635)], SAGE, seed=5, folds=4, deep=.010, paint=T.patches([SAGE, OCHRE, CREAM, RUST], 6, 7, 3))
    s.box((1.05, -2.75, .27), (.40, .36, .54), WALNUT, ch=.01); lamp(s, 1.05, -2.75, .54, .42, (.42, .24, .13, 1), (.92, .78, .50, 1), .13, 'jug'); s.emit()
    s = Shape("Ceiling_Light"); s.lathe([(0, H - .13), (.10, H - .125), (.155, H - .09), (.17, H - .04), (.17, H - .02), (.19, H - .018), (.19, H)], [(.80, .74, .58, 1)] * 5 + [(.55, .45, .26, 1)] * 2, 28, c=(0, 2.9, 0)); s.emit()
    I.make_smoke_detector("Unit_Smoke", 1.5, 1.2, H)


def her_desk():
    I.make_real_desk("Desk", -X + .02, 4.45, '+X', w=1.42, d=.70, h=.75, col=OAKW, pedestal=1, seed=4); T_ = .753; B = (.62, .59, .50, 1)
    s = Shape("Old_Computer")
    with s.at((-X + .33, 4.66, T_), yaw=78): crt(s, B, .43, (.10, .13, .15, 1))
    with s.at((-X + .26, 5.02, T_), yaw=90): tower_pc(s, shade(B, .94), .45)
    with s.at((-X + .57, 4.50, T_), yaw=84): keyboard(s, .44, .16, shade(B, .97))
    s.lump((-X + .58, 4.86, T_ + .014), .034, B, k=.52, noise=0, n=12, m=6); s.box((-X + .56, 4.86, T_ + .003), (.22, .19, .005), SLATE, yaw=5, ch=0); cable(s, [(-X + .54, 4.87, T_ + .016), (-X + .40, 4.90, T_ + .02), (-X + .25, 4.86, T_ + .03)]); cable(s, [(-X + .06, 5.0, .9), (-X + .03, 5.22, .6), (-X + .04, 5.30, .2), (-X + .05, 5.45, .22)], .006); s.emit()
    s = Shape("Desk_Things"); mug(s, -X + .50, 5.10, T_, (.24, .25, .26, 1), r=.043, h=.10, yaw=120, drink=BLACK)
    for i in range(7): a = i * .9; s.rod((-X + .50 + .02 * math.cos(a), 5.10 + .02 * math.sin(a), T_ + .02), (-X + .50 + .045 * math.cos(a), 5.10 + .045 * math.sin(a), T_ + .185), .004, CLOTH[i % 8], 6)
    for i, c in enumerate((PLUM, CREAM, TEAL)): s.box((-X + .52, 4.08 + .01 * i, T_ + .018 + .034 * i), (.15, .22, .032), c, yaw=-6 + 9 * i, ch=.003); s.box((-X + .524, 4.08 + .01 * i, T_ + .018 + .034 * i), (.146, .21, .024), (.74, .68, .54, 1), yaw=-6 + 9 * i, ch=0)
    s.box((-X + .10, 4.02, T_ + .012), (.17, .22, .024), (.70, .66, .55, 1), yaw=90, ch=0); s.emit()
    I.make_real_chair("Desk_Chair", -X + 1.18, 4.40, math.radians(-78), col=(.24, .13, .07, 1), seat_col=(.13, .14, .16, 1), seed=2)
    I.make_real_bookcase("Tall_Shelves", -X, 5.92, '+X', w=.86, h=1.96, d=.32, shelves=6, col=(.30, .18, .10, 1), seed=3, fill=('books', 'books', 'mixed', 'books', 'books', 'books'))
    I.make_framed("Old_Picture", (-X, 3.35, 1.72), '+X', .34, .44, bar=.02, deep=.02, mat=.05, picture='landscape', col=(.36, .25, .13, 1), seed=5)


def seats():
    s = Shape("Easy_Chair"); c = (.72, 5.18, 0)
    with s.at(c, yaw=-14): easy(s, (.24, .19, .135, 1), (.30, .16, .08, 1), w=.80, d=.84, seed=6)
    s.emit()
    s = Shape("The_Quilt_Begun"); Q = T.patches([RUST, SLATE, CREAM, SAGE, OCHRE, PLUM, CREAM, UMBER], 7, 13, 4)
    with s.at(c, yaw=-14):
        drape(s, -.10, .33, [(-.52, .10), (-.47, .33), (-.43, .432), (-.30, .455), (-.02, .455), (.13, .47), (.20, .58), (.31, .80), (.36, .905), (.42, .92), (.47, .85), (.485, .62), (.49, .38)], CREAM, seed=3, th=.018, folds=2, paint=Q)
        with s.at((-.12, -.20, .43), yaw=20): rumple(s, .46, .40, .11, CREAM, seed=8, paint=lambda a, b: shade((.60, .54, .43, 1), .9 + .2 * noise(a * 9, b * 9, 2)))
    s.emit()
    s = Shape("Reading_Lamp"); x, y = 1.66, 5.90; s.lathe([(0, 0), (.15, 0), (.155, .012), (.13, .022), (.03, .035), (.013, .05), (.012, .75), (.018, .76), (.012, .77), (.011, 1.36), (.02, 1.37), (.02, 1.44), (0, 1.45)], (.14, .12, .10, 1), 20, c=(x, y, 0))
    s.lathe([(.235, 1.30), (.24, 1.31), (.165, 1.62), (.16, 1.62), (.23, 1.31)], (.80, .71, .53, 1), 32, c=(x, y, 0), loop=True); s.rod((x, y, 1.44), (x, y, 1.60), .006, (.4, .34, .2, 1), 6); [s.rod((x, y, 1.60), (x + .162 * math.cos(a), y + .162 * math.sin(a), 1.60), .004, (.4, .34, .2, 1), 4) for a in (0, 2.09, 4.19)]; s.lump((x, y, 1.48), .035, (.95, .85, .60, 1), noise=0, n=10, m=7); s.tube([(x, y - .14, .01), (x + .2, y + .1, .006), (x + .5, y + .5, .006), (x + .55, D - .02, .12)], .004, BLACK, 5); s.emit()
    s = Shape("Series_Table"); x, y = -.02, 5.42
    s.lathe([(0, .52), (.24, .52), (.25, .53), (.25, .545), (0, .545)], WALNUT, 28, c=(x, y, 0)); [s.tube([(x + .18 * math.cos(a), y + .18 * math.sin(a), .52), (x + .215 * math.cos(a), y + .215 * math.sin(a), 0)], [.015, .011], WALNUT, 8) for a in (.6, 2.17, 3.74, 5.31)]; [s.bar((x + .20 * math.cos(a), y + .20 * math.sin(a), .16), (x + .20 * math.cos(a + 1.5708), y + .20 * math.sin(a + 1.5708), .16), .014, .02, WALNUT) for a in (.6, 2.17, 3.74, 5.31)]
    for i, k in enumerate((PLUM, SLATE, OCHRE, TEAL, RUST)): yw = 14 * math.sin(i * 2.2) + 8; s.box((x - .05, y - .06, .545 + .013 + .026 * i), (.20, .135, .025), k, yaw=yw, ch=.002); s.box((x - .046, y - .058, .545 + .013 + .026 * i), (.197, .131, .018), (.72, .66, .51, 1), yaw=yw, ch=0)
    s.emit(); s = Shape("Series_Plant"); z = P.pot(s, x + .10, y + .08, .545, .07, .11); P.bushy(s, x + .10, y + .08, z, .20, .17, 46, 5, (.28, .42, .13, 1), .06); s.emit()
    s = Shape("Sofa")
    with s.at((X - .52, 3.30, 0), yaw=-90): sofa(s, 2.25, .98, 2, (.215, .22, .12, 1), seed=5)
    s.emit(); s = Shape("Sofa_Cushions")
    cushion(s, (X - .50, 3.98, .73), (.48, .48, .15), RUST, 4, r=.06, crown=.06, yaw=-68, roll=-62); cushion(s, (X - .60, 3.56, .69), (.42, .42, .14), (.40, .31, .19, 1), 7, r=.06, crown=.05, yaw=-98, roll=-58)
    g = random.Random(3)
    with s.at((X - .60, 3.56, .69), yaw=-98, roll=-58): [s.lump((g.uniform(-.17, .17), g.uniform(-.17, .17), .118 - 1.0 * 0), .018, SLATE, k=.35, noise=.2, seed=i, n=7, m=4) for i in range(26)]
    s.emit(); s = Shape("Knitted_Throw")
    with s.at((X - .52, 2.36, 0), yaw=180): T.knitted(s, -.30, .32, [(-.44, .50), (-.36, .53), (-.12, .545), (-.02, .66), (.08, .745), (.17, .735), (.23, .62), (.235, .35), (.24, .16)], (.40, .36, .32, 1), 2)
    s.emit()
    s = Shape("Rug")
    with s.at((.12, 3.10, .001), yaw=1.5): T.woven(s, 2.7, 2.1, ((.33, .12, .07, 1), (.40, .20, .10, 1), (.24, .15, .12, 1), (.30, .10, .09, 1), (.42, .32, .20, 1), (.20, .17, .16, 1)), 5)
    s.emit()
    s = Shape("Low_Table")
    with s.at((.70, 3.02, .013), yaw=88): low_table(s, 1.02, .54, .40, OAKW, shelf=True, boards=3)
    s.emit(); s = Shape("Low_Table_Things"); z = .415; mug(s, .60, 3.30, z, (.44, .22, .13, 1), yaw=200); open_book(s, .78, 2.94, z, w=.13, h=.20, yaw=100, col=TEAL)
    s.box((.62, 2.68, z + .011), (.24, .17, .020), (.34, .22, .13, 1), yaw=12, ch=.004); [s.lathe([(0, 0), (.018, 0), (.018, .004), (.012, .006), (.012, .034), (.018, .036), (.018, .04), (0, .04)], [CREAM, CREAM, CREAM, CLOTH[i], CLOTH[i], CREAM, CREAM, CREAM], 14, c=(.56 + .042 * i, 2.66 + .02 * (i % 2), z + .021)) for i in range(4)]
    with s.at((.90, 3.26, z + .004), yaw=30): s.tube([(-.055, .012, 0), (0, 0, .001), (.075, -.008, 0)], .004, (.62, .62, .62, 1), 6); s.tube([(-.055, -.012, 0), (0, 0, .002), (.075, .008, 0)], .004, (.62, .62, .62, 1), 6); [s.tube([(-.055 - .022 + .022 * math.cos(a), q + .014 * math.sin(a), 0) for a in [6.2832 * i / 12 for i in range(12)]], .004, RUST, 6, loop=True) for q in (.02, -.02)]
    s.emit()


def her_pictures():
    g = random.Random(4); s = Shape("Cloth_Sun_Over_Fields"); w, h = .98, 1.22
    F = [(T.disc(-.10, -.28, .165), RUST), ([(-w / 2 + .02, -h + .03), (.10, -h + .03), (.10, -.74), (-.20, -.80), (-w / 2 + .02, -.72)], UMBER), ([(-w / 2 + .02, -.715), (-.20, -.795), (.10, -.735), (.10, -.52), (-.18, -.62), (-w / 2 + .02, -.64)], OCHRE), ([(.105, -h + .03), (w / 2 - .02, -h + .03), (w / 2 - .02, -.90), (.105, -.90)], SAGE), ([(.105, -.895), (w / 2 - .02, -.895), (w / 2 - .02, -.63), (.105, -.63)], SLATE), ([(.105, -.625), (w / 2 - .02, -.625), (w / 2 - .02, -.44), (.105, -.50)], TEAL), ([(-w / 2 + .10, -h + .10), (-.06, -h + .10), (-.06, -.93), (-w / 2 + .10, -.90)], RUST)]
    with s.at((.88, D, 2.36)): T.hanging(s, w, h, CREAM, F, seed=2)
    s.emit(); s = Shape("Cloth_Leaf_Stem"); w, h = .42, .86; L = [([(-.006, -h + .08), (.006, -h + .08), (.004, -.12), (-.004, -.12)], SAGE)]
    for i in range(5): z = -h + .20 + .125 * i; L += [(T.petal(k * .006, z, math.pi / 2 - k * 1.0, .155 - .012 * i, .062), shade(SAGE, .8 + .1 * i)) for k in (-1, 1)]
    L.append((T.petal(0, -.14, math.pi / 2, .10, .05), SAGE))
    with s.at((1.92, D, 2.18)): T.hanging(s, w, h, (.58, .46, .30, 1), L, seed=5, fringe=0)
    s.emit(); s = Shape("Cloth_Arch"); w, h = .62, .86
    A = [(T.rect(-w / 2 + .02, w / 2 - .02, -h + .03, -.03, g), SLATE), ([(-.20, -h + .10), (.20, -h + .10)] + [(.20 * math.cos(a), -.42 + .24 * math.sin(a)) for a in [math.pi * i / 10 for i in range(11)]], CREAM), ([(-.12, -h + .10), (.12, -h + .10)] + [(.12 * math.cos(a), -.46 + .15 * math.sin(a)) for a in [math.pi * i / 8 for i in range(9)]], RUST), (T.rect(.21, w / 2 - .03, -h + .05, -.45, g), OCHRE), (T.rect(-w / 2 + .03, -.21, -h + .05, -.62, g), TEAL)]
    with on_wall(s, 'E', X):
        with s.at((-5.05, 0, 2.02)): T.hanging(s, w, h, CREAM, A, seed=6)
    s.emit(); s = Shape("Cloth_Patchwork"); w, h = 1.26, 1.16
    with on_wall(s, 'E', X):
        with s.at((-3.55, 0, 2.38)): T.hanging(s, w, h, UMBER, T.patchwork(w - .04, h - .04, 6, 6, [RUST, SLATE, CREAM, SAGE, OCHRE, UMBER, TEAL, PLUM, CREAM], 7, -.02), seed=7)
    s.emit(); s = Shape("Cloth_River"); w, h = .56, 1.12                                                    # by the kitchen: one blue line down through the browns
    R = [(T.rect(-w / 2 + .02, w / 2 - .02, -.55, -.03, g), OCHRE), (T.rect(-w / 2 + .02, w / 2 - .02, -h + .03, -.555, g), UMBER), ([(-.02, -.03), (.06, -.03), (.12, -.26), (.04, -.52), (-.10, -.74), (.02, -h + .03), (-.10, -h + .03), (-.20, -.76), (-.05, -.50), (.03, -.26)], TEAL), (T.disc(-.15, -.18, .06), CREAM)]
    with on_wall(s, 'W', -X):
        with s.at((2.72, 0, 2.18)): T.hanging(s, w, h, (.58, .46, .30, 1), R, seed=9)
    s.emit()


def her_plants():
    sill = .842
    for nm, x, y, z, r, h, c, k, f in (
        ("Spider", -1.86, D - .14, sill, .11, .17, P.CLAY, 'clay', lambda s, x, y, z: P.spider(s, x, y, z, .40, 60, 2)),
        ("Amaryllis", -1.36, D - .15, sill, .075, .13, P.CLAY, 'clay', lambda s, x, y, z: (P.bushy(s, x, y, z, .16, .12, 26, 3, P.GREEN, .075, 0), [P.leaf(s, (x, y, z + .14), i * 1.05, .10, .05, shade(RUST, 1. + .1 * (i % 3)), .6, 1., .2) for i in range(6)])),
        ("Rosette", -.98, D - .15, sill, .07, .07, (.56, .50, .40, 1), 'straight', lambda s, x, y, z: P.rosette(s, x, y, z, .075, 1)),
        ("Geranium", -.66, D - .15, sill, .075, .12, (.60, .57, .50, 1), 'round', lambda s, x, y, z: P.bushy(s, x, y, z, .13, .12, 34, 6, (.24, .38, .13, 1), .055, 9)),
        ("Croton", -.22, D - .14, sill, .095, .16, P.CLAY, 'clay', lambda s, x, y, z: (P.bushy(s, x, y, z, .30, .20, 52, 7, P.DARK, .10), P.pothos(s, x, y, z, .09, 4, 4, .55, -1.57, 1.6, P.GREEN, 0, .08))),
        ("Shelf_Pothos", -X + .18, 5.72, 1.965, .12, .16, (.40, .22, .13, 1), 'clay', lambda s, x, y, z: P.pothos(s, x, y, z, .12, 1, 10, 1.35, -.35, 2.6, P.LIME, 26, .10)),
        ("Shelf_Ivy", -X + .16, 6.16, 1.965, .09, .13, (.20, .25, .26, 1), 'round', lambda s, x, y, z: P.pothos(s, x, y, z, .10, 8, 5, .8, .2, 1.8, P.GREEN, 20, .075)),
        ("Desk_Pothos", -X + .15, 3.90, .755, .09, .14, (.60, .57, .50, 1), 'round', lambda s, x, y, z: P.pothos(s, x, y, z, .09, 5, 6, .62, -.9, 2.2, P.GREEN, 22, .085)),
        ("Philodendron", -2.28, 2.72, 0, .22, .36, P.CLAY, 'clay', lambda s, x, y, z: (P.broad(s, x, y, z, .80, 26, 2, (.20, .36, .13, 1), .25, .46), P.pothos(s, x, y, z, .20, 9, 5, .30, -.4, 3., P.LIME, 0, .10))),
        ("Window_Rubber", -2.42, 5.55 + .52, 0, .15, .30, (.46, .33, .19, 1), 'straight', lambda s, x, y, z: P.broad(s, x, y, z, .62, 16, 4, (.16, .30, .11, 1), .17, .26)),
        ("Monstera", 2.42, 6.18, .885, .15, .24, P.CLAY, 'clay', lambda s, x, y, z: P.monstera(s, x, y, z, .72, 13, 3, size=.33, spread=.40)),
        ("Fern", X - .22, 5.55, .885, .12, .19, (.62, .59, .52, 1), 'round', lambda s, x, y, z: P.bushy(s, x, y, z, .24, .24, 80, 8, (.24, .38, .14, 1), .085)),
        ("Shelf_Trailer", 2.02, 6.30, .885, .07, .11, (.40, .22, .13, 1), 'clay', lambda s, x, y, z: P.pothos(s, x, y, z, .07, 11, 5, .75, -1.9, 1.8, P.GREEN, 14, .07)),
        ("Snake", -.62, .30, .742, .10, .17, (.34, .40, .38, 1), 'straight', lambda s, x, y, z: P.snake(s, x, y, z, .56, 12, 3)),
        ("By_The_Sofa", 2.72, 1.72, 0, .19, .33, (.44, .24, .14, 1), 'clay', lambda s, x, y, z: P.broad(s, x, y, z, 1.02, 24, 9, (.17, .32, .12, 1), .23, .38, P.OVAL)),
        ("Fridge_Top", -X + .32, .42, 1.735, .08, .13, P.CLAY, 'clay', lambda s, x, y, z: P.pothos(s, x, y, z, .08, 14, 5, .6, .1, 1.6, P.LIME, 14, .08))):
        s = Shape("Plant_" + nm); q = P.pot(s, x, y, z, r, h, c, kind=k); f(s, x, y, q); s.emit()
    I.make_real_bookcase("Low_Shelves_N", 2.35, D, '-Y', w=1.0, h=.885, d=.30, shelves=2, col=WALNUT, seed=6, fill=('books', 'books')); I.make_real_bookcase("Low_Shelves_E", X, 5.50, '-X', w=.76, h=.885, d=.30, shelves=2, col=WALNUT, seed=9, fill=('mixed', 'books'))
    s = Shape("Watering_Can"); c = (-.30, D - .55, 0); C = (.24, .34, .30, 1); s.lathe([(0, 0), (.095, 0), (.10, .01), (.10, .17), (.07, .20), (.065, .20), (0, .19)], C, 22, c=c); s.tube([(c[0] - .09, c[1], .05), (c[0] - .20, c[1], .16), (c[0] - .27, c[1], .26)], [.017, .012, .010], C, 8); s.lathe([(0, 0), (.028, 0), (.018, .03), (0, .03)], C, 12, 'x', (c[0] - .29, c[1], .27)); s.tube([(c[0] + .06, c[1], .195), (c[0] + .15, c[1], .24), (c[0] + .16, c[1], .12), (c[0] + .098, c[1], .06)], .009, C, 7); s.emit()


def the_kitchen_side():
    s = Shape("Kitchenette")
    with s.at((-X, 1.18, 0), yaw=90): kitchen(s, 2.26, (.54, .48, .36, 1), (.36, .28, .20, 1), ('fridge', 'sink', 'stove'), uppers=True, seed=4, tile=(.60, .57, .48, 1), up=(1.45, 2.12))
    s.emit()
    # between the doors: a table for the library's books and her cloth; sweat clothes on the hooks
    s = Shape("Hall_Table")
    with s.at((-.95, .28, 0)): low_table(s, 1.10, .42, .74, OAKW, shelf=True, boards=3)
    s.emit(); I.make_books_stack("Library_Books", -1.26, .28, z0=.742, n=5, yaw=.2, seed=6); s = Shape("Folded_Cloth"); g = random.Random(8)
    for k, x in enumerate((-1.18, -.76)):
        z = .20
        for i in range(6 - k): h = g.uniform(.022, .04); cushion(s, (x + g.uniform(-.01, .01), .28, z + h / 2), (.34, .27, h), CLOTH[(i * 3 + k * 2) % 8], seed=i, r=.02, crown=.003, welt=False, yaw=g.uniform(-4, 4)); z += h + .004
    s.emit()
    I.make_coat_hooks("Hooks", (1.38, 0, 1.70), '+Y', w=.62, hooks=4, col=OAKW, hang=(('hoodie', 0, 3), ('hoodie', 2, 5), ('bag', 3, 1)), seed=4); I.make_shoes("House_Shoes", 1.42, .22, math.radians(90), kind='sneaker', col=(.50, .46, .42, 1), seed=3)
    I.make_framed("Family_Picture", (-.95, 0, 1.62), '+Y', .40, .32, bar=.02, deep=.02, mat=.04, picture='leaves', col=(.20, .13, .08, 1), seed=11)
    s = Shape("Wall_Switches"); [s.box((x, .006, 1.2), (.075, .012, .12), (.66, .62, .52, 1), ch=.003) for x in (1.76, .02)]; s.emit()


def outside_her_window():
    s = Shape("Court_Ground", 60); sheet(s, ladder(-70, 70, 4., 9.), [D + .5, 10, 14, 18, 22, 26, 30, 36, 44, 60, 90, 130], lambda x, y: -6 + .10 * noise(x * .2, y * .2, 3), lambda x, y: turf(x, y, 4, (.30, .32, .12, 1))); s.emit()
    s = Shape("Court_Paths"); slabs(s, -60, 60, 23.2, 25.6, -5.86, 2.4, seed=3); slabs(s, -7.2, -4.8, 7.2, 23.2, -5.86, 2.4, 'y', seed=4); slabs(s, 13, 15.2, 25.6, 40, -5.86, 2.4, 'y', seed=5)
    for x in (-10.5, 1.5, 8): [s.box((x, 22.3 + .14 * i, -5.42), (1.7, .11, .04), UMBER, ch=.004) for i in range(4)]; [s.box((x, 22.86, -5.22 + .14 * i), (1.7, .04, .11), UMBER, ch=.004) for i in range(3)]; [s.box((x + e, 22.5, -5.64), (.06, .5, .44), IRON, ch=.004) for e in (-.7, .7)]
    s.emit(); s = Shape("Court_Leaves"); g = random.Random(3); P.fallen(s, [(g.uniform(-26, 20), g.uniform(9, 30), -5.88) for _ in range(420)], 5, .16); s.emit()
    BR = ((.40, .22, .15, 1), (.36, .21, .16, 1), (.44, .27, .19, 1)); s = Shape("Brick_Towers")
    for i, (x, y, w, h) in enumerate(((-15.5, 40, 15, 24), (4.5, 48, 17, 30), (25, 43, 15, 21), (-37, 46, 16, 27), (46, 50, 17, 24))): block(s, x, y, w, 14, -6, h, BR[i % 3], seed=i + 3, floor=2.9, bay=2.5, lit=.10, glow=(.80, .64, .36, 1))
    s.emit(); s = Shape("Towers_Behind")
    for i in range(12): block(s, -88 + 16 * i, 78 + 9 * (i % 3), 13, 13, -6, 20 + 5 * (i * 7 % 4), tuple(.6 * BR[i % 3][k] + .4 * (.46, .44, .44)[k] for k in range(3)) + (1,), seed=i + 40, floor=2.9, bay=2.6, lit=.06, near=False)
    s.emit()
    for i, (x, y, h, k, d) in enumerate(((-4.6, 14.6, 9.6, 0, 2), (1.6, 17.0, 8.4, 1, 2), (-9.8, 17.5, 11.5, 1, 1), (7.4, 15.5, 10.5, 0, 1), (-1.4, 29.5, 9.5, 0, 1), (-18, 29, 11, 2, .5), (13, 30, 11.5, 1, .5), (-27, 22, 11, 0, .5), (20, 20, 11, 3, .5), (31, 30, 12, 0, .5))): P.oak(f"Red_Tree_{i}", x, y, -6, h, seed=i + 5, detail=d, kind=k)


def main():
    clear_scene(); unit(); her_desk(); seats(); her_pictures(); her_plants(); the_kitchen_side(); outside_her_window(); out("bernie_unit_and_hillside", gamma=.64)


if __name__ == "__main__": main()
