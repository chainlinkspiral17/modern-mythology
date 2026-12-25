"""The brothers' house, a very late round — vol 5 prologue, draft 2 (2026-12-25).

Reads from vol5_prelude_arcana_ep01_umbra.json:
  8  "In the beginning there were five of us, sitting around with far too much time
      on our hands, brainstorming, shooting the shit, lots of games"
  11 "My brother, Niles … was now having to bunk it with me."
  13 "a casual remark Martin made over a very late round of smoke and scotch"
  15 "Reading a book, poking around on the tubes"
  24 "We laughed and drank more, far more than we possibly should have"
So: a front room late at night with five seats round one low table, the bottle, five glasses,
smoke, games in piles, books, a computer in the corner, and Niles's bedding on the sofa.
Laid out after the painting the scene shows (vol5_prelude_ep01_umbra.jpg): shelves on the
left, a red leather chair, the lamp, the sofa under dark windows, two wooden chairs with
their backs to us. The text names no city; the lit blocks outside are the painting's.
Draft 2: every seat upholstered, real sashes and a street of blocks behind them, a kitchen
beyond the opening. Room x -4..4, y 0..6.8, 2.9 m high; Blender metres, y north.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene
from _props.stage_kit import out
from _props.deep_works import Shape, shade
from _props import deep_in as I
from _props.deep_den import *

WALL, FLOOR, CEIL, TRIM = (.50, .41, .30, 1), (.34, .23, .15, 1), (.60, .53, .42, 1), (.30, .20, .13, 1)
LEATHER, OLIVE = (.46, .17, .10, 1), (.35, .34, .22, 1)
RED, NAVY, CREAM = (.46, .16, .13, 1), (.13, .15, .20, 1), (.70, .62, .46, 1)
X, D, H = 4.0, 6.8, 2.9
WINS = [(.45, 1.2), (1.95, 1.2), (3.30, .95)]


def shapes(*names): return [Shape(n) for n in names]


def the_room():
    shell("Room", -X, X, 0, D, H, WALL, {'N': [(c, w, .80, 2.36) for c, w in WINS], 'S': [(2.6, 1.0, 0, 2.12)], 'E': [(1.2, 1.5, 0, 2.2)]}, trimc=TRIM, ceil=CEIL)
    I.make_plank_floor("Room", -X - .1, -.1, X + .1, D + .1, along='Y', w=.12, col=FLOOR, seed=3, vary=.14, name="Floor")
    s = Shape("Floor_Under"); s.box((.05, D / 2, -.10), (2 * X + .5, D + .4, .12), (.12, .09, .07, 1), ch=0); s.box((X + 1.8, 1.2, -.09), (3.5, 4.0, .12), (.12, .09, .07, 1), ch=0); s.emit()
    for i, (c, w) in enumerate(WINS): I.make_deep_window(f"Win_{i}", c, D + .1, '-Y', w=w, h=1.56, z_mid=1.58, units=1, col=TRIM, raised=.22 if i == 1 else 0., glass=False)
    I.make_real_door("Front_Door", 2.6, -.1, axis='X', w=1.0, h=2.12, col=(.34, .22, .14, 1), trim=TRIM)
    s = Shape("Ceiling_Rose"); rose(s, .2, 3.6, H, shade(CEIL, 1.05)); s.emit()
    s = Shape("Kitchen_Opening")
    for k in (-1, 1):
        for x in (X - .012, X + .212): s.box((x, 1.2 + k * .80, 1.12), (.03, .11, 2.24), TRIM, ch=.008)
        s.box((X + .1, 1.2 + k * .742, 1.1), (.2, .018, 2.2), TRIM, ch=0)
    for x in (X - .012, X + .212): s.box((x, 1.2, 2.28), (.036, 1.78, .14), TRIM, ch=.010)
    s.box((X + .1, 1.2, 2.192), (.2, 1.5, .018), TRIM, ch=0); s.emit()
    # curtains nobody has drawn
    for i, (c, w) in enumerate(((.45, 1.25), (1.95, 1.25), (3.20, .95))): I.make_curtain_pair(f"Curtain_{i}", c, D, '-Y', w=w, z_top=2.52, z_bot=.30 if i < 2 else .10, off=.13, pane=.24, col=(.40, .26, .17, 1), rod_col=TRIM, folds=4, deep=.045, seed=i + 2, over=.12)
    s = Shape("Radiator")
    with s.at((X - .15, 4.95, 0), yaw=-90): radiator(s, 15, .66, (.58, .52, .42, 1))
    s.emit()


def shelves():
    I.make_real_bookcase("Shelves_A", -X, 4.18, '+X', w=1.46, h=2.32, d=.32, shelves=6, col=WOOD_DK, seed=1, fill=('mixed', 'books', 'books', 'mixed', 'books', 'books'))
    I.make_real_bookcase("Shelves_B", -X, 5.80, '+X', w=1.62, h=2.32, d=.32, shelves=6, col=WOOD_DK, seed=2, fill=('books', 'mixed', 'books', 'books', 'mixed', 'books'))
    # the low one by the door: what they have played, in boxes; the records on it
    s, g = shapes("Games_Shelf", "Game_Boxes")
    with s.at((-X, 1.95, 0), yaw=90):
        for x in (-.76, 0, .76): s.box((x, -.17, .52), (.03, .34, 1.04), WOOD_DK, ch=.004)
        for z in (.07, .55, 1.045): s.box((0, -.175, z), (1.58, .36, .03), shade(WOOD_DK, 1.1), ch=.005)
        s.box((0, -.01, .52), (1.52, .015, 1.0), shade(WOOD_DK, .7), ch=0); s.box((0, -.32, .025), (1.52, .02, .05), WOOD_DK, ch=0)
        with g.at((0, 0, 0)):
            for k, (u, z, hs) in enumerate(((-.38, .086, (.075, .06, .055, .07, .05)), (.38, .086, (.05, .05, .09, .06)), (-.38, .566, (.06, .07, .045, .05, .065, .05)), (.38, .566, (.09, .055, .06)))):
                with g.at((0, 0, 0)):
                    with g.at((-X, 1.95, 0), yaw=90):
                        with g.at((u, -.335, z)): game_boxes(g, .60, .30, hs, seed=k + 3)
    s.emit(); g.emit()
    s = Shape("Record_Player")
    with s.at((-X + .18, 2.32, 1.06), yaw=90):
        s.box((0, 0, .055), (.44, .34, .09), (.24, .17, .12, 1), ch=.008); s.lathe([(0, .10), (.150, .10), (.152, .112), (.148, .116), (.05, .1175), (0, .1175)], BLACK, 30, c=(-.045, 0, 0)); s.lathe([(0, .1176), (.050, .1176), (.050, .119), (0, .119)], RED, 20, c=(-.045, 0, 0)); s.rod((-.045, 0, .118), (-.045, 0, .128), .003, BRASS, 6)
        s.lathe([(.026, .10), (.026, .125), (.018, .135), (0, .135)], (.6, .6, .6, 1), 12, c=(.165, .11, 0)); s.tube([(.165, .11, .138), (.165, -.06, .135), (.10, -.10, .124)], .0045, (.72, .72, .70, 1), 6); s.box((.095, -.104, .122), (.03, .016, .010), BLACK, ch=0)
        for i in (0, 1): s.lathe([(.012, .10), (.012, .112), (0, .112)], BRASS, 10, c=(.14 + .045 * i, -.135, 0))
        with s.at((0, .172, .10), roll=-68): s.box((0, -.17, .02), (.44, .34, .004), (.55, .58, .60, .4), ch=0)
    s.emit()
    s = Shape("Records_Leaning")
    for i in range(7): s.box((-X + .06 + .008 * i, 1.55 + .012 * i, 1.06 + .155), (.006, .31, .31), SPINE[(i * 3 + 1) % 10], pitch=9, ch=0)
    s.emit()
    I.make_books_stack("Shelf_Stack", -X + .20, 2.62, z0=1.06, n=4, yaw=.4, seed=5)
    from _props import deep_kitchen as K
    from _props.deep_maya import Bulk, trailing_plant, floor_plant
    b = Bulk("Shelf_Plant"); trailing_plant(b, -X + .16, 5.60, 2.335, edge='+X', seed=3, r=.085, h=.13, vines=7, fall=.8); trailing_plant(b, -X + .16, 3.70, 2.335, edge='+X', seed=9, r=.07, h=.11, vines=5, fall=.5); b.emit()
    floor_plant("Corner_Plant", 3.62, 6.36, stand=.28, seed=4, potcol=(.44, .24, .15, 1))


def seats():
    red = lambda a, b: plaid(a, b, (.44, .20, .15, 1), NAVY, CREAM)
    s = Shape("Leather_Chair")
    with s.at((-1.98, 5.30, 0), yaw=38): club(s, LEATHER, seed=2)
    s.emit()
    s = Shape("Leather_Chair_Throw")
    with s.at((-1.98, 5.30, 0), yaw=38): drape(s, -.36, .02, [(-.02, .455), (.08, .46), (.165, .55), (.215, .74), (.27, .885), (.36, .90), (.455, .84), (.475, .66), (.48, .50)], (.44, .20, .15, 1), seed=1, th=.013, folds=2, paint=red, fringe=.05)
    s.emit()
    s = Shape("Sofa")
    with s.at((1.28, 5.92, 0)): sofa(s, 2.55, 1.0, 2, OLIVE, seed=4)
    s.emit()
    # Niles sleeps here: the blanket pushed to one end, a bed pillow, a sheet half off
    s = Shape("Niles_Bedding")
    with s.at((1.98, 5.70, 0)): rumple(s, 1.05, .74, .22, (.26, .33, .35, 1), seed=5, lie=lambda x, y: .485)
    with s.at((1.30, 5.92, 0)): drape(s, .20, 1.02, [(-.12, .52), (-.40, .505), (-.525, .47), (-.545, .33), (-.55, .12)], (.70, .67, .58, 1), seed=7, folds=4, deep=.012)
    cushion(s, (.62, 5.98, .60), (.62, .42, .14), (.80, .77, .68, 1), 3, r=.12, crown=.05, yaw=14, roll=-24)
    cushion(s, (2.16, 6.05, .70), (.44, .44, .12), (.52, .22, .13, 1), 8, r=.06, crown=.05, yaw=-9, roll=-60)
    s.emit()
    s = Shape("Wood_Chair")
    with s.at((-1.42, 2.36, 0), yaw=142): easy(s, (.20, .20, .19, 1), WOOD, seed=2)
    s.emit()
    s = Shape("Wood_Chair_Throw")
    with s.at((-1.42, 2.36, 0), yaw=142): drape(s, -.33, .20, [(.05, .60), (.17, .74), (.235, .885), (.30, .90), (.36, .85), (.375, .66), (.375, .42), (.38, .30)], (.44, .20, .15, 1), seed=4, folds=3, paint=lambda a, b: plaid(a, b, (.20, .26, .24, 1), (.42, .17, .13, 1), CREAM, 5, 11), fringe=.06)
    s.emit()
    I.make_real_chair("Kitchen_Chair", 1.40, 2.36, math.radians(22), col=(.42, .24, .14, 1), cushion=False, seed=3)
    s = Shape("Floor_Cushion"); cushion(s, (2.62, 4.46, .095), (.66, .62, .16), (.50, .24, .14, 1), 5, r=.12, crown=.05, yaw=12, dent=.04); cushion(s, (2.70, 4.54, .27), (.50, .48, .12), (.26, .28, .32, 1), 6, r=.09, crown=.045, yaw=-16, dent=.02); s.emit()


def the_table():
    T = .43
    s = Shape("Low_Table")
    with s.at((.18, 3.78, 0), yaw=-3): low_table(s, 1.55, .92, T, WOOD, boards=5)
    s.emit()
    s = Shape("Table_Under"); 
    with s.at((-.22, 3.80, .163), yaw=6): game_boxes(s, .46, .34, (.055, .06), seed=9)
    s.emit(); I.make_books_stack("Under_Books", .62, 3.78, z0=.163, n=4, yaw=.2, seed=8)
    s = Shape("Scotch"); bottle(s, -.02, 4.02, T, .295, .050, (.36, .17, .05, 1), square=True, label=(.78, .68, .46, 1)); s.emit()
    s = Shape("Scotch_Dead"); bottle(s, .82, 4.10, T, .29, .046, (.20, .24, .14, 1), label=(.70, .64, .50, 1)); s.emit()
    for i, (x, y, f) in enumerate(((-.42, 4.05, .35), (-.40, 3.50, .5), (.44, 3.46, .22), (.80, 3.66, .4), (.50, 4.08, .55))): s = Shape(f"Glass_{i}"); tumbler(s, x, y, T, f); s.emit()
    s = Shape("Ashtray"); ashtray(s, .20, 3.80, T, .082, (.36, .34, .31, 1), 11, seed=4); s.emit()
    s = Shape("Cards"); cards(s, -.08, 3.52, T, 13, seed=2, spread=.13); s.emit()
    s = Shape("Table_Book"); open_book(s, .62, 3.86, T, .125, .20, yaw=24, col=(.17, .25, .36, 1)); s.emit()
    s = Shape("Matches"); s.box((.05, 3.66, T + .008), (.055, .036, .015), (.72, .60, .36, 1), yaw=35, ch=.001); s.box((.33, 3.97, T + .011), (.056, .088, .021), (.70, .66, .58, 1), yaw=-18, ch=.002); s.emit()
    s = Shape("Dice")
    for i, (x, y) in enumerate(((.02, 3.40), (.06, 3.43))): s.box((x, y, T + .0085), (.017, .017, .017), PAPER, yaw=20 + 50 * i, ch=.002)
    s.emit()
    s = Shape("Floor_Glasses"); bottle(s, 1.10, 3.05, .021, .23, .033, (.22, .14, .06, 1), label=(.62, .22, .16, 1)); bottle(s, 1.22, 3.16, .021, .23, .033, (.22, .14, .06, 1), label=(.62, .22, .16, 1)); s.emit()
    # beside the sofa: the one lamp
    s = Shape("End_Table")
    with s.at((-.52, 6.28, 0)):
        s.lathe([(0, .56), (.27, .56), (.285, .572), (.285, .585), (.27, .60), (0, .60)], WOOD_DK, 28); s.lathe([(.0, .20), (.20, .20), (.21, .21), (.20, .222), (0, .222)], WOOD_DK, 24)
        for i in range(3): a = 2.094 * i + .5; s.tube([(.25 * math.cos(a), .25 * math.sin(a), 0), (.19 * math.cos(a), .19 * math.sin(a), .30), (.20 * math.cos(a), .20 * math.sin(a), .56)], [.013, .018, .016], WOOD_DK, 8)
    s.emit()
    s = Shape("Lamp"); lamp(s, -.54, 6.32, .60, .68, (.44, .30, .16, 1), (.94, .76, .42, 1), .215, 'urn'); cable(s, [(-.54, 6.40, .605), (-.54, 6.56, .59), (-.54, 6.60, .3), (-.50, 6.62, .02), (-.36, 6.76, .012), (-.34, 6.79, .25)]); s.emit()
    I.make_books_stack("End_Books", -.44, 6.13, z0=.222, n=5, yaw=.3, seed=3)
    s = Shape("End_Mug"); mug(s, -.38, 6.16, .60, (.32, .38, .40, 1), yaw=200); s.emit()


def computer():
    I.make_real_desk("Computer_Desk", -2.45, .0, '+Y', w=1.42, d=.64, h=.75, col=WOOD, seed=4)
    s = Shape("Computer_Screen")
    with s.at((-2.55, .36, .752), yaw=172): crt(s, (.62, .58, .48, 1))
    s.emit()
    s = Shape("Computer")
    with s.at((-1.42, .30, 0), yaw=180): tower_pc(s, (.62, .58, .48, 1))
    with s.at((-2.52, .53 + .02, .752), yaw=176): keyboard(s, .42, .15, (.62, .58, .48, 1))
    s.lathe([(0, .752), (.028, .752), (.030, .765), (.018, .784), (0, .786)], (.62, .58, .48, 1), 12, c=(-2.20, .54, 0)); cable(s, [(-2.20, .50, .765), (-2.16, .36, .756), (-2.10, .12, .756), (-2.08, .02, .74)], .003)
    cable(s, [(-2.5, .14, .80), (-2.3, .05, .74), (-1.9, .03, .30), (-1.5, .05, .20)]); s.emit()
    I.make_real_chair("Desk_Chair", -2.38, 1.12, math.radians(194), col=(.30, .20, .13, 1), cushion=True, seat_col=(.34, .33, .26, 1), seed=6)
    I.make_books_stack("Desk_Books", -3.00, .26, z0=.752, n=5, yaw=.15, seed=12); s = Shape("Desk_Mug"); mug(s, -2.02, .44, .752, (.56, .24, .16, 1), yaw=60); s.emit()
    I.make_pinboard("Pins", (-2.5, 0, 1.72), '+Y', w=1.15, h=.72, seed=4, col=WOOD_DK)


def by_the_door():
    I.make_coat_hooks("Coats", (1.42, 0, 1.70), '+Y', w=.85, hooks=4, col=TRIM, hang=(('coat', 0, 1), ('hoodie', 1, 4), ('coat', 3, 8)), seed=4)
    I.make_shoes("Shoes_A", 1.75, .30, 1.4, kind='sneaker', seed=2); I.make_shoes("Shoes_B", 3.45, .42, 2.2, kind='sneaker', col=(.24, .20, .17, 1), seed=5, tossed=True)
    # Martin's duffel, Yves's suitcase
    s = Shape("Duffel")
    with s.at((.55, .50, .0), yaw=8):
        s.loft([[(x, y * k, .17 + z * k) for y, z in _rr_(.36, .32)] for x, k in ((-.50, .55), (-.485, .86), (-.44, 1), (-.2, 1.03), (.05, .97), (.25, 1.03), (.44, 1), (.485, .86), (.50, .55))], (.30, .31, .20, 1))
        for x in (-.24, .24): s.tube([(x, .185 * math.cos(a), .17 + .175 * math.sin(a)) for a in [math.pi * 2 * i / 16 for i in range(16)]], .010, (.22, .22, .15, 1), 5, loop=True)
        s.tube([(-.24, -.05, .345), (-.20, -.07, .43), (0, -.09, .47), (.20, -.07, .43), (.24, -.05, .345)], .013, (.22, .22, .15, 1), 7); s.bar((-.42, 0, .338), (.42, 0, .338), .018, .010, BRASS)
    s.emit()
    s = Shape("Suitcase")
    with s.at((-.38, .20, 0), yaw=4, pitch=0, roll=4):
        s.box((0, 0, .34), (.46, .20, .62), (.20, .22, .27, 1), ch=.028)
        for z in (.12, .22, .46, .56): s.box((0, -.0, z), (.468, .206, .022), (.15, .16, .20, 1), ch=.004)
        for x in (-.18, .18): s.lathe([(0, -.014), (.028, -.012), (.028, .012), (0, .014)], BLACK, 12, 'x', (x, -.07, .028)); s.lathe([(0, -.014), (.028, -.012), (.028, .012), (0, .014)], BLACK, 12, 'x', (x, .07, .028))
        for x in (-.09, .09): s.rod((x, .06, .65), (x, .06, .98), .007, (.6, .6, .6, 1), 7)
        s.bar((-.11, .06, .985), (.11, .06, .985), .026, .026, BLACK)
    s.emit()
    I.make_framed("Picture_N", (-1.42, D, 1.90), '-Y', .52, .74, picture='landscape', col=WOOD_DK, seed=2); I.make_framed("Picture_N2", (-2.35, D, 1.92), '-Y', .80, .58, picture='boat', col=(.36, .26, .14, 1), seed=5, tilt=.02)
    I.make_framed("Picture_E", (X, 4.05, 1.80), '-X', .62, .82, picture='abstract', col=WOOD_DK, seed=7); I.make_framed("Picture_E2", (X, 6.30, 1.70), '-X', .42, .54, picture='leaves', col=(.36, .26, .14, 1), seed=9); I.make_framed("Picture_S", (.05, 0, 1.76), '+Y', .70, .50, picture='bayou', col=WOOD_DK, seed=11)


def games_corner():
    """by the radiator: a game nobody finished"""
    s = Shape("Game_Table")
    with s.at((3.02, 2.98, 0), yaw=20): round_table(s, .47, .73, (.40, .27, .17, 1))
    s.emit()
    s = Shape("Board_Game")
    with s.at((3.02, 2.98, .73), yaw=33): board_game(s, .44, seed=5)
    s.emit()
    s = Shape("Folding_Chairs")
    with s.at((3.42, 3.66, 0), yaw=-28): folding_chair(s)
    with s.at((2.36, 2.46, 0), yaw=118): folding_chair(s)
    s.emit()
    s = Shape("Dartboard")
    with on_wall(s, 'E', X):
        with s.at((-2.42, 0, 0)): dartboard(s, 1.72)
    s.emit()
    s = Shape("Guitar")
    with s.at((-X + .20, .78, 0), yaw=78, roll=-9): guitar(s)
    s.emit()


def _rr_(w, d): from _props.deep_den import _rr; return _rr(w, d, .13, 4)


def the_kitchen():
    k0, k1 = X + .2, X + 3.5
    shell("Kitchen", k0, k1, -.6, 3.1, H, shade(WALL, 1.22), {'E': [(1.5, .9, 1.12, 2.1)]}, t=.12, trimc=TRIM, ceil=CEIL, sides='NSE', rail=0)
    s = Shape("Kitchen_Floor"); n = 11
    for i in range(n):
        for j in range(12): s.box((k0 - .1 + .306 * (i + .5), -.6 + .309 * (j + .5), -.012), (.302, .305, .024), (.52, .46, .34, 1) if (i + j) % 2 else (.22, .20, .18, 1), ch=0)
    s.emit()
    I.make_deep_window("Kitchen_Win", k1 + .06, 1.5, '-X', w=.9, h=.98, z_mid=1.61, wall_t=.12, units=1, col=TRIM, glass=False)
    s = Shape("Kitchen_Units")
    with s.at((k1, 1.25, 0), yaw=-90): kitchen(s, 3.6, (.44, .36, .24, 1), (.30, .24, .18, 1), ('fridge', 'drawer', 'sink', 'stove', 'door'), uppers=False, seed=3)
    s.emit()
    s = Shape("Kitchen_Things")
    with s.at((k1, 1.25, 0), yaw=-90):
        kettle(s, .70, -.17, .93, yaw=30); pan(s, .98, -.44, .93, .12, .05, (.24, .24, .25, 1), yaw=-60)
        for i, (u, v) in enumerate(((-.95, -.20), (-.82, -.17), (-.70, -.24), (-.88, -.36))): bottle(s, u, v, .90, (.31, .27, .29, .24)[i], .038, ((.20, .26, .14, 1), (.30, .18, .08, 1), (.66, .70, .68, 1), (.26, .30, .18, 1))[i])
        for i in range(5): s.lathe([(0, 0), (.06, 0), (.12, .018), (.122, .022), (.06, .006), (0, .006)], (.78, .74, .64, 1), 22, c=(-.30, -.32, .90 + .008 * i))
        s.box((1.42, -.22, 1.02), (.26, .34, .24), (.56, .44, .28, 1), ch=.004)
    s.emit()
    s = Shape("Kitchen_Light"); s.lathe([(0, H - .02), (.06, H - .02), (.06, H), (0, H)], BRASS, 16, c=(k0 + 1.4, 1.2, 0)); s.rod((k0 + 1.4, 1.2, 2.25), (k0 + 1.4, 1.2, H), .006, BLACK, 6); s.lathe([(.05, 2.27), (.19, 2.12), (.195, 2.115), (.055, 2.262)], (.80, .74, .58, 1), 24, c=(k0 + 1.4, 1.2, 0), loop=True); s.lump((k0 + 1.4, 1.2, 2.16), .045, (.95, .90, .74, 1), k=1.1, noise=0); s.emit()


def main():
    clear_scene(); the_room(); shelves(); seats(); the_table(); computer(); by_the_door(); the_kitchen()
    s = Shape("Rug")
    with s.at((.1, 3.75, 0)): carpet(s, 4.3, 3.1, ((.36, .12, .08, 1), (.58, .42, .22, 1), (.13, .13, .18, 1), (.50, .20, .12, 1), (.58, .42, .22, 1), (.24, .28, .22, 1)), seed=4)
    s.emit()
    games_corner()
    city("Blocks", -46, 50, D + 15, -12.5, seed=41, near=(11., 21.), rows=4)
    s = Shape("Blocks_East")
    with s.at((X + 16, 1.5, 0), yaw=-90): block(s, 0, 0, 22, 12, -12.5, 19, (.26, .20, .18, 1), seed=9, lit=.25, fire=True)
    s.emit()
    out("umbra_house", gamma=.60)


if __name__ == "__main__": main()
