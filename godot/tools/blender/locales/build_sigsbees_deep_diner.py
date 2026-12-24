"""Mark's diner with the city in miniature, Sigsbee's Deep — vol 5 prologue, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol5_prelude_arcana_ep18_sigsbees_deep.json:
  6 "The city in miniature at Sigsbee’s Deep."
  7 "Mark devotes most evenings in the latter half of his life on the
     micro-sculpture. Most folk jest if he’d have spent as much time keeping up
     the diner, business would be booming."
  8 "Graustark in tiny relief is an oddity curio-tourists have delighted in for
     years, as its scope has grown beyond even the conventional limits of reality."
The city is Graustark: the river, and "casinos just across the bridge"
(vol5_prelude_arcana_john_bar.json node 13). Laid out after the painting the
scene shows (vol5_prelude_ep18_sigsbees_deep.jpg): the model fills the room on
its trestles, the little town on the left bank, the lift bridge, the lit towers
on the right, a painted marsh sky behind it, his work bench and lamps back left,
one booth and a table still in use in front.
Not the diner of the other chapters, and not Frasier's model city
(vol5_ch0_model_city, stages/model_city.json), which is a different one.
Room x -8..8, y 0..14, 3.2 m high; street windows south.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_lathe, make_soft_box, make_tube, make_blob, make_prism, make_gable
from _props.stage_kit import *

WALL, WOOD, WOOD_DK, PINE, RED, CHROME = (0.52, 0.42, 0.30, 1), (0.42, 0.29, 0.19, 1), (0.28, 0.19, 0.13, 1), (0.64, 0.48, 0.30, 1), (0.58, 0.16, 0.14, 1), (0.68, 0.68, 0.68, 1)
FLOOR, CEIL, TOP, LAMP = (0.40, 0.34, 0.28, 1), (0.60, 0.54, 0.44, 1), (0.80, 0.74, 0.62, 1), (1.0, 0.88, 0.60, 1)
X, D, H = 8.0, 14.0, 3.2
TX0, TX1, TY0, TY1, TZ = -3.6, 7.6, 5.2, 13.2, .86            # the city's table


def gooseneck(name, x, y, z, tx, ty):
    d = math.hypot(tx - x, ty - y); u = ((tx - x) / d, (ty - y) / d); make_cyl(f"{name}_Base", (x, y, z + .015), .08, .03, WOOD_DK, segments=14)
    e = (x + u[0] * .32, y + u[1] * .32, z + .62); make_tube(f"{name}_Arm", [(x, y, z), (x - u[0] * .10, y - u[1] * .10, z + .38), e], .012, CHROME); make_lathe(f"{name}_Shade", (e[0] + u[0] * .05, e[1] + u[1] * .05, z + .48), [(.12, 0), (.045, .13), (.02, .15), (.03, .13), (.105, 0)], (0.24, 0.30, 0.26, 1), segments=14, loop=True); ball(f"{name}_Bulb", e[0] + u[0] * .05, e[1] + u[1] * .05, z + .53, .032, LAMP)


def river(y):
    """the middle of the little river at y, and half its width"""
    t = (y - TY0) / (TY1 - TY0); return 2.6 + 1.1 * math.sin(t * 3.3 - .4), .80 + .28 * math.sin(t * 5 + 1)


def city():
    # the trestles, the boards, the apron, the drawers of parts under it
    bx("City_Board", TX0, TX1, TY0, TY1, TZ - .06, TZ - .02, PINE)
    for nm, a in (("S", (TX0 - .04, TX1 + .04, TY0 - .04, TY0)), ("N", (TX0 - .04, TX1 + .04, TY1, TY1 + .04)), ("W", (TX0 - .04, TX0, TY0, TY1)), ("E", (TX1, TX1 + .04, TY0, TY1))): bx(f"City_Rim_{nm}", *a, TZ - .16, TZ + .03, WOOD)
    for i in range(7):
        for j in range(5): x, y = TX0 + .15 + (TX1 - TX0 - .3) * i / 6, TY0 + .12 + (TY1 - TY0 - .24) * j / 4; bx(f"City_Leg_{i}{j}", x - .05, x + .05, y - .05, y + .05, 0, TZ - .06, WOOD)
    for i in range(7): x = TX0 + .15 + (TX1 - TX0 - .3) * i / 6; bx(f"City_Bearer_{i}", x - .04, x + .04, TY0, TY1, TZ - .16, TZ - .06, WOOD)
    for i, (x, y) in enumerate(((-2.4, 5.9), (.2, 5.8), (2.4, 6.1), (5.4, 5.9))): bx(f"City_Crate_{i}", x - .35, x + .35, y - .25, y + .25, 0, .42 + .06 * (i % 2), shade(WOOD, .9 + .1 * i))
    # the land and the river let into it
    n = 24; dy = (TY1 - TY0) / n
    for i in range(n):
        y = TY0 + dy * i; c, w = river(y + dy / 2); bx(f"City_Land_Stock_W{i}", TX0, c - w, y, y + dy, TZ - .02, TZ + .012, (0.34, 0.36, 0.24, 1), chamfer=0); bx(f"City_Land_Stock_E{i}", c + w, TX1, y, y + dy, TZ - .02, TZ + .012, (0.36, 0.34, 0.28, 1), chamfer=0); bx(f"City_Bank_Stock_{i}", c - w, c + w, y, y + dy, TZ - .02, TZ - .012, (0.20, 0.28, 0.34, 1), chamfer=0)
    rnd = random.Random(14); k = 0
    streets_x = [TX0 + .52 * i for i in range(1, 22)]; streets_y = [TY0 + .60 * j for j in range(1, 14)]
    for x in streets_x: 
        for i in range(n):
            y = TY0 + dy * i; c, w = river(y + dy / 2)
            if abs(x - c) > w + .05: bx(f"City_Street_Stock_X{x:.1f}_{i}", x - .035, x + .035, y, y + dy, TZ + .012, TZ + .015, (0.42, 0.40, 0.38, 1), chamfer=0)
    for y in streets_y:
        c, w = river(y); bx(f"City_Street_Stock_W{y:.1f}", TX0, c - w, y - .03, y + .03, TZ + .012, TZ + .015, (0.42, 0.40, 0.38, 1), chamfer=0); bx(f"City_Street_Stock_E{y:.1f}", c + w, TX1, y - .03, y + .03, TZ + .012, TZ + .015, (0.42, 0.40, 0.38, 1), chamfer=0)
    walls = [(0.72, 0.62, 0.48, 1), (0.60, 0.40, 0.30, 1), (0.80, 0.74, 0.62, 1), (0.50, 0.48, 0.44, 1), (0.66, 0.52, 0.38, 1)]; roofs = [(0.34, 0.26, 0.22, 1), (0.42, 0.32, 0.26, 1), (0.30, 0.32, 0.34, 1)]
    for i in range(-1, 22):
        for j in range(-1, 13):
            for q in range(4):
                x = TX0 + .52 * (i + 1) + .15 + .22 * (q % 2); y = TY0 + .60 * (j + 1) + .17 + .26 * (q // 2)
                if x > TX1 - .08 or y > TY1 - .08: continue
                c, w = river(y)
                if abs(x - c) < w + .12 or rnd.random() < .10: continue
                far = (y - TY0) / (TY1 - TY0); z = TZ + .012
                if x > c:                              # across the bridge: the towers, tallest in the middle
                    core = math.exp(-((x - c - 1.7) ** 2) / 1.4 - ((y - 9.6) ** 2) / 5.0); h = .07 + .62 * core * rnd.uniform(.5, 1.15); s = rnd.uniform(.07, .10); col = rnd.choice([(0.76, 0.62, 0.36, 1), (0.62, 0.42, 0.56, 1), (0.52, 0.56, 0.62, 1), (0.80, 0.70, 0.50, 1)]); bx(f"City_Tower_Stock_{k}", x - s, x + s, y - s, y + s, z, z + h, col, chamfer=0)
                    if h > .3: bx(f"City_Tower_Stock_{k}t", x - s * .6, x + s * .6, y - s * .6, y + s * .6, z + h, z + h + .05, shade(col, 1.2), chamfer=0); bx(f"City_Tower_Stock_{k}m", x - .005, x + .005, y - .005, y + .005, z + h + .05, z + h + .15, CHROME, chamfer=0)
                    elif h > .16 : pass
                else:                                  # the town: little gabled houses, some brick blocks by the water
                    near = x > c - w - .9; h = rnd.uniform(.12, .24) if near and rnd.random() < .6 else rnd.uniform(.05, .08); s, t = rnd.uniform(.065, .095), rnd.uniform(.055, .085); col = rnd.choice(walls); bx(f"City_House_Stock_{k}", x - s, x + s, y - t, y + t, z, z + h, col, chamfer=0)
                    if h < .1: make_gable(f"City_Roof_Stock_{k}", (x, y, z + h + .022), (2 * s + .02, 2 * t + .02, .045), rnd.choice(roofs))
                    if rnd.random() < .45: make_blob(f"City_TreeTop_Stock_{k}", (x + .11, y + .10, z + .055), .042, (0.26, 0.36, 0.18, 1), noise=.1, seed=k % 9, rings=4, segments=6)
                k += 1
    # the lift bridge and the long low one, boats, the refinery at the near corner
    y = 8.9; c, w = river(y); a, b = c - w - .35, c + w + .35; z = TZ + .13
    bx("City_Bridge_Deck", a, b, y - .055, y + .055, z, z + .02, (0.34, 0.32, 0.30, 1))
    for s in (-.055, .055):
        bx(f"City_Bridge_Chord{s}", a + .3, b - .3, y + s - .006, y + s + .006, z + .15, z + .165, CHROME); m = 14
        for i in range(m): u = a + .3 + (b - a - .6) * i / m; v = u + (b - a - .6) / m; rod(f"City_Bridge_Web{s}_{i}", (u, y + s, z + .01 if i % 2 else z + .16), (v, y + s, z + .16 if i % 2 else z + .01), .005, CHROME, 4)
    for u in (c - .32, c + .32): bx(f"City_Bridge_Tower_{u:.1f}", u - .03, u + .03, y - .07, y + .07, TZ - .012, z + .42, (0.40, 0.42, 0.44, 1))
    bx("City_Bridge_Head", c - .32, c + .32, y - .05, y + .05, z + .36, z + .39, (0.40, 0.42, 0.44, 1))
    for u in (a + .35, b - .35): bx(f"City_Bridge_Pier_{u:.1f}", u - .04, u + .04, y - .06, y + .06, TZ - .012, z, (0.50, 0.48, 0.44, 1))
    y = 6.4; c, w = river(y); bx("City_LowBridge", c - w - .2, c + w + .2, y - .05, y + .05, TZ + .06, TZ + .08, (0.46, 0.44, 0.42, 1)); [bx(f"City_LowBridge_Pier_{i}", c - w + .3 * i - .015, c - w + .3 * i + .015, y - .04, y + .04, TZ - .012, TZ + .06, (0.46, 0.44, 0.42, 1)) for i in range(int(2 * w / .3) + 1)]
    for i, (yy, off) in enumerate(((7.4, -.3), (10.4, .25), (11.6, -.2), (5.7, .3))): c, w = river(yy); make_rot_box(f"City_Boat_{i}", (c + off, yy, TZ + .006), (.06, .26, .035), (0.84, 0.82, 0.76, 1), yaw=.15 * i); make_rot_box(f"City_Boat_{i}_House", (c + off, yy - .03, TZ + .04), (.045, .12, .035), (0.74, 0.70, 0.62, 1), yaw=.15 * i)
    for i in range(6): make_cyl(f"City_Tank_{i}", (6.4 + .2 * (i % 3), 5.55 + .24 * (i // 3), TZ + .05), .08, .08, (0.82, 0.80, 0.76, 1), segments=14)
    for i in range(3): make_cyl(f"City_Stack_{i}", (7.15, 5.5 + .2 * i, TZ + .16), .02, .30, (0.6, 0.6, 0.6, 1), segments=8)
    for i, (x, y, tx, ty) in enumerate(((-3.9, 10.6, -2, 10), (-3.95, 6.4, -2, 7), (2.4, 13.42, 2.4, 11), (7.72, 9.0, 5, 9))): gooseneck(f"City_Lamp_{i}", x, y, TZ + .03 - .05, tx, ty); bx(f"City_Lamp_{i}_Shelf", x - .14, x + .14, y - .14, y + .14, TZ - .06, TZ - .02, WOOD)


def diner():
    wins = [(-5.4, .95, 2.4, 2.9), (-1.2, .95, 2.4, 2.9), (5.6, .95, 2.4, 2.9)]
    room("Room", -X, X, 0, D, H, WALL, FLOOR, CEIL, {"S": wins + [(2.4, 0, 2.15, 1.0)], "N": [(-5.6, 1.15, 2.35, 2.2)], "W": [(6.4, 0, 2.1, .9), (3.2, 1.0, 2.0, 2.2)]}, base=WOOD_DK, boards=.0)
    for i in range(16):
        for j in range(14):
            if (i + j) % 2: bx(f"Room_Floor_Stock_{i}{j}", -X + i, -X + i + 1, j, j + 1, 0, .003, shade(FLOOR, .72), chamfer=0)
    for i, (c, a, b, w) in enumerate(wins): window(f"Win_S{i}", "S", 0, c, a, b, w, WOOD_DK, cols=3, rows=1)
    window("Win_N", "N", D, -5.6, 1.15, 2.35, 2.2, WOOD_DK, cols=2, rows=1); [make_rot_box(f"Win_N_Blind_Stock_{k}", (-5.6, D - .06, 2.32 - .06 * k), (2.2, .045, .006), (0.50, 0.44, 0.36, 1), roll=.6) for k in range(11)]
    door("Street_Door", "S", 0, 2.4, WOOD_DK, w=1.0, h=2.15, panels=False); flat("Street_Door_Glass", "S", 0, 2.05, 2.75, -.05, -.035, .9, 1.95, (0.40, 0.46, 0.52, 1)); door("Kitchen_Door", "W", -X, 6.4, WOOD, w=.9, h=2.1, panels=False); flat("Kitchen_Door_Lite", "W", -X, 6.25, 6.55, -.05, -.035, 1.45, 1.8, (0.70, 0.66, 0.54, 1))
    flat("Wainscot_W", "W", -X, 0, 5.9, 0, .03, 0, 1.0, WOOD); flat("Wainscot_W2", "W", -X, 6.95, D, 0, .03, 0, 1.0, WOOD); flat("Wainscot_N", "N", D, -X, -3.7, 0, .03, 0, 1.0, WOOD)
    # the painted sky round the back of the city
    flat("Backdrop_N", "N", D, -3.5, X, 0, .05, .2, 3.05, (0.46, 0.44, 0.50, 1)); flat("Backdrop_E", "E", X, 4.6, D, 0, .05, .2, 3.05, (0.46, 0.44, 0.50, 1)); flat("Backdrop_N_Marsh", "N", D, -3.5, X, .05, .06, .2, 1.45, (0.36, 0.38, 0.26, 1)); flat("Backdrop_E_Marsh", "E", X, 4.6, D, .05, .06, .2, 1.45, (0.36, 0.38, 0.26, 1))
    for i in range(7): u = -2.6 + 1.6 * i; make_soft_box(f"Backdrop_Cloud_{i}", (u, D - .055, 2.2 + .28 * (i % 3)), (1.5, .03, .24), (0.60, 0.50, 0.50, 1), round=.9)
    flat("Backdrop_Cap_N", "N", D, -3.5, X, 0, .09, 3.05, 3.12, WOOD_DK); flat("Backdrop_Cap_E", "E", X, 4.6, D, 0, .09, 3.05, 3.12, WOOD_DK)
    # his bench: north-west corner; shelves of paint and parts over it
    bx("Bench_Top", -X, -7.15, 8.2, 13.2, .86, .91, PINE); [bx(f"Bench_Leg_{i}", x - .04, x + .04, y - .04, y + .04, 0, .86, WOOD) for i, (x, y) in enumerate(((-7.22, 8.3), (-7.22, 10.7), (-7.22, 13.1), (-7.9, 8.3), (-7.9, 13.1)))]; bx("Bench_Shelf", -X, -7.3, 8.3, 13.1, .28, .31, WOOD); rnd = random.Random(3)
    for r, z in enumerate((1.35, 1.72, 2.09)):
        bx(f"Parts_Shelf_{r}", -X, -7.72, 8.6, 12.9, z, z + .025, WOOD); y = 8.7
        while y < 12.8:
            if rnd.random() < .85: make_cyl(f"Parts_Stock_{r}_{y:.2f}", (-7.86, y, z + .025 + .05), .035, .10 + .04 * rnd.random(), rnd.choice(SPINES), segments=8)
            y += .11
    for k, y in enumerate((8.65, 10.7, 12.85)): bx(f"Parts_Upright_{k}", -X, -7.74, y - .02, y + .02, 1.1, 2.3, WOOD)
    gooseneck("Bench_Lamp_A", -7.75, 9.2, .91, -7.2, 9.6); gooseneck("Bench_Lamp_B", -7.75, 12.0, .91, -7.2, 11.6)
    for i in range(6): bx(f"Bench_House_{i}", -7.55 + .12 * (i % 2), -7.45 + .12 * (i % 2), 9.8 + .22 * i, 9.94 + .22 * i, .91, .98 + .04 * (i % 3), (0.70, 0.58, 0.44, 1))
    make_cyl("Bench_Brushes_Jar", (-7.8, 10.4, .97), .05, .12, (0.70, 0.76, 0.76, .5), segments=12); [rod(f"Bench_Brush_{i}", (-7.8, 10.4, .93), (-7.83 + .03 * i, 10.36 + .03 * i, 1.17), .005, PINE, 4) for i in range(4)]; bx("Bench_Vise", -7.35, -7.18, 12.6, 12.85, .91, 1.08, (0.36, 0.40, 0.46, 1)); [bx(f"Bench_Bin_{i}", -7.85, -7.4, 8.4 + .8 * i, 9.05 + .8 * i, .31, .62, shade(WOOD, .8 + .12 * (i % 3))) for i in range(6)]
    make_lathe("Bench_Stool", (-6.75, 10.6, 0), [(0, 0), (.20, 0), (.19, .03), (.03, .07), (.03, .60), (.17, .64), (.18, .70), (0, .71)], RED, segments=16)
    # the diner that is left: the counter and its stools by the kitchen hatch, two booths, tables pushed up to the city
    bx("Counter_Body", -6.35, -5.85, .9, 5.3, 0, .95, WOOD); bx("Counter_Top", -6.50, -5.65, .8, 5.4, .95, 1.0, TOP); bx("Counter_Edge", -5.66, -5.63, .8, 5.4, .955, .995, CHROME); [bx(f"Counter_Panel_{i}", -5.86, -5.83, 1.0 + .86 * i, 1.72 + .86 * i, .15, .85, RED) for i in range(5)]; rod("Counter_FootRail", (-5.66, .9, .2), (-5.66, 5.3, .2), .02, CHROME)
    for i in range(5): make_lathe(f"Counter_Stool_{i}", (-5.2, 1.35 + .85 * i, 0), [(0, 0), (.19, 0), (.18, .03), (.035, .07), (.035, .66), (.19, .68), (.19, .70), (.18, .76), (0, .77)], RED, segments=18); make_cyl(f"Counter_Stool_{i}_Band", (-5.2, 1.35 + .85 * i, .69), .196, .025, CHROME, segments=18)
    bx("BackCounter", -X, -7.45, .3, 5.5, 0, .92, WOOD); bx("BackCounter_Top", -X, -7.40, .3, 5.5, .92, .96, CHROME); flat("Hatch_Sill", "W", -X, 2.05, 4.35, -.2, .16, .96, 1.0, CHROME); bx("Kitchen_Dark", -9.4, -8.25, 1.6, 4.8, .3, 2.4, (0.30, 0.27, 0.23, 1)) ; [flat(f"Hatch_Case_{i}", "W", -X, *a, 0, .03, *b, WOOD_DK) for i, (a, b) in enumerate((((2.0, 2.1), (1.0, 2.1)), ((4.3, 4.4), (1.0, 2.1)), ((2.0, 4.4), (2.0, 2.1))))]
    bx("Coffee_Maker", -7.95, -7.55, .7, 1.1, .96, 1.42, (0.26, 0.26, 0.28, 1)); bx("Pie_Case", -7.9, -7.5, 4.6, 5.3, .96, 1.36, (0.80, 0.84, 0.84, .35)); [make_cyl(f"Pie_{i}", (-7.7, 4.95, 1.0 + .16 * i), .15, .05, (0.70, 0.48, 0.24, 1), segments=16) for i in range(2)]; bx("Register", -6.3, -5.92, 4.75, 5.15, 1.0, 1.26, (0.34, 0.30, 0.28, 1))
    def booth(nm, x, y):
        for k in (-1, 1):
            yy = y; xx = x + k * .98; bx(f"{nm}_Plinth{k:+d}", xx - .25, xx + .25, yy - .68, yy + .68, 0, .30, WOOD_DK); make_soft_box(f"{nm}_Seat{k:+d}", (xx - k * .03, yy, .39), (.54, 1.36, .18), RED, round=.2); make_soft_box(f"{nm}_Back{k:+d}", (xx + k * .22, yy, .76), (.16, 1.40, .74), RED, round=.25)
        bx(f"{nm}_Table", x - .52, x + .52, y - .68, y + .62, .72, .76, TOP); bx(f"{nm}_Table_Edge", x - .535, x + .535, y + .62, y + .635, .722, .758, CHROME); make_cyl(f"{nm}_Post", (x, y, .36), .045, .72, CHROME, segments=12); make_cyl(f"{nm}_Foot", (x, y, .015), .28, .03, CHROME, segments=16)
        bx(f"{nm}_Napkins", x - .08, x + .02, y - .56, y - .44, .76, .90, CHROME); bottle(f"{nm}_Ketchup", x + .10, y - .52, .76, (0.66, 0.14, 0.10, 1), h=.19, r=.032); make_cyl(f"{nm}_Salt", (x + .20, y - .50, .80), .02, .08, (0.9, 0.9, 0.86, 1), segments=8); make_cyl(f"{nm}_Mug", (x - .26, y + .1, .805), .042, .09, (0.88, 0.85, 0.78, 1), segments=12)
    booth("Booth_A", -2.2, .78); booth("Booth_B", 5.6, .78)
    table("Loose_Table", .7, 3.35, 1.5, .95, .76, TOP, leg=.05, yaw=.06)
    from _props.furniture import make_chair
    for i, (x, y, a) in enumerate(((.3, 2.55, 0.1), (1.35, 4.15, math.pi), (4.1, 3.3, 1.2), (-3.4, 3.7, .4))): make_chair(f"Chair_{i}", x, y, yaw=a, wood=WOOD_DK, seat_col=RED)
    bx("Loose_Napkins", .28, .38, 3.2, 3.32, .76, .90, CHROME); bottle("Loose_Ketchup", .5, 3.2, .76, (0.66, 0.14, 0.10, 1), h=.19, r=.032); make_cyl("Loose_Mug", (.95, 3.5, .805), .042, .09, (0.88, 0.85, 0.78, 1), segments=12)
    make_lathe("Viewer_Stool", (2.7, 4.6, 0), [(0, 0), (.19, 0), (.18, .03), (.03, .07), (.03, .60), (.18, .64), (.18, .70), (0, .71)], WOOD, segments=16)
    [make_rot_box(f"Rope_Post_{i}", (x, 4.75, .5), (.05, .05, 1.0), WOOD_DK) for i, x in enumerate((-3.2, -.8, 3.9, 6.9))]; [make_tube(f"Rope_{i}", catenary((a, 4.75, .95), (b, 4.75, .95), .18), .018, (0.62, 0.50, 0.32, 1)) for i, (a, b) in enumerate(((-3.2, -.8), (3.9, 6.9)))]
    for i, (x, y) in enumerate(((-6.1, 2.2), (-6.1, 4.2), (-2.2, .9), (5.6, .9), (.7, 3.35))):
        rod(f"Pendant_{i}_Cord", (x, y, H), (x, y, 2.35), .008, WOOD_DK, 5); make_lathe(f"Pendant_{i}_Shade", (x, y, 2.14), [(.19, 0), (.05, .20), (.03, .20), (.17, 0)], (0.42, 0.18, 0.14, 1), segments=16, loop=True); ball(f"Pendant_{i}_Bulb", x, y, 2.19, .04, LAMP)
    for i in range(4): bx(f"Ceiling_Beam_{i}", -X, X, 2.2 + 3.2 * i, 2.42 + 3.2 * i, H - .2, H, WOOD_DK)
    for i, y in enumerate((9.0, 10.8, 12.6)): frame(f"Photo_{i}", "W", -X, y, 2.68, .5, .38, WOOD_DK, (0.60, 0.56, 0.48, 1)) 
    frame("Map_N", "N", D, -7.4, 2.0, .7, .9, WOOD_DK, (0.72, 0.68, 0.54, 1))
    bx("Street_Ground", -50, 50, -50, -.25, -.3, -.12, (0.26, 0.26, 0.27, 1)); bx("Street_Walk", -30, 30, -2.4, -.2, -.12, -.02, (0.46, 0.45, 0.42, 1)); skyline("Street_Row", -34, 34, -24, -20, seed=9, hmin=4, hmax=9, col=(0.40, 0.32, 0.28, 1), z=-.2, step=7, lit=(0.80, 0.62, 0.34, 1)); bx("Yard_Back", -30, 30, D + .2, D + 40, -.3, -.12, (0.24, 0.26, 0.20, 1))


def main():
    clear_scene(); diner(); city(); out("sigsbees_deep_diner", gamma=.75)


if __name__ == "__main__": main()
