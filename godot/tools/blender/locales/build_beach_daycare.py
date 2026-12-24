"""Grandma Tulsa's crumbling Victorian beach home — vol 4 ch 6, "workinp", draft 1
(2026-12-24).

A plain staging set, painted over from many angles. Built from
vol4_story_workinp.json:
  node 6  "the southern California heat"; node 7 "kept the air conditioning
          circulating frigid inside the crumbling Victorian beach home."
  node 8  "The gates leading down to the front door came up to the boy's shoulders …
          His hand always came away flecked with yellow. A large, crude wooden cross
          hung on the front door. Sand blew up against the crack at the bottom."
  node 9  "down the foyer. She signed a piece of paper behind the front door. The boy
          took his shoes off and put them carefully in line with the rest."
  node 10 "down the hallway … the waxed wood floor. There was a room with old toys
          and a small library of large books. He continued down to the patio cordoned
          off with a fine cloth mesh. Children were playing in pots, burying seeds"
  node 20 "a sleeping mat … An oscillating fan shook steadily overhead, papers tacked
          to the wall rustled." node 21 "Grandma Tulsa sat rocking in a chair, doing
          cross stitch"; node 24 "a basket by her side"; "down below where the steps
          led up"
  node 26 "Grandma Tulsa unlocked the door … A storm of sand blew in"; node 28 "the
          door mat"; node 39 "the cracks in the floor"
  node 42 "pulling him into the kitchen."; 45 "Alex sat up next to the window looking
          out at Maine"; 47 "met Maine on the porch"; 48 "Yellow lines like paste
          squished down the picture window frames"; "put his plate on the counter."
  node 62 "a painting of a fisherman and his boy at the docks, putting fish on lines
          of string."
The look follows the four paintings of it (vol4_beach_daycare.jpg, _red, _kitchen,
_yellow): the bay of tall windows on the sand, peeling blue-green paper, the rocker,
the shelves, the farmhouse sink under a wide window. They are one set: only the light
and the window paint change, see the plans.

North (+y) is the sea. THE BIG ROOM x 0..9, y 0..7.5, with a bay of windows on the
north side; its own outer door is in the east wall (y 5.9) with steps down to the
sand. THE FOYER AND HALLWAY x -2.2..0 (front door in the south end). THE TOY ROOM
is x -7..-2.2, y 0..4.6; THE KITCHEN x -7.6..-2.2, y 4.8..9.6 with its window on the
PORCH (y 9.6..12.4), whose west half is the PATIO behind its mesh with the pots.
Floor z .9. The yellow gate and its path are at y -7.5.
NEXT (draft 2): the lunch table; upstairs.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_rot_box, make_tube, make_cyl, make_blob, make_soft_box, make_lathe, make_taper_cyl
from _props.stage_kit import *
from _props.stage_kit_b import *

Z, H = .9, 3.4
PAPER, TRIM, FLOORC, SAND, CEIL, WOOD, YEL, SIDE = (0.62, 0.72, 0.70, 1), (0.84, 0.80, 0.72, 1), (0.58, 0.40, 0.26, 1), (0.82, 0.73, 0.56, 1), (0.80, 0.76, 0.68, 1), (0.40, 0.25, 0.15, 1), (0.88, 0.72, 0.24, 1), (0.74, 0.70, 0.62, 1)
BAY = [(1.6, 7.5), (2.7, 9.0), (7.0, 9.0), (8.1, 7.5)]


def T(name, z0, z1, a, b, w, d, col):
    """a board between two plan points"""
    L = math.dist(a, b); make_rot_box(name, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (z0 + z1) / 2), (w or L, d, z1 - z0), col, yaw=math.atan2(b[1] - a[1], b[0] - a[0]))


def shell():
    E = dict(ext=SIDE, base=TRIM, t=.22, z=Z)
    room("Big", 0, 9, 0, 7.5, H, PAPER, FLOORC, CEIL, {"N": [(4.85, 0, H - .28, 6.5)], "E": [(5.9, 0, 2.15, 1.05), (2.6, .7, 2.6, 1.3)], "W": [(3.0, 0, 2.2, 1.1)]}, boards=.13, skip="W", **E)
    wall("Hall_East", "E", -2.2, -.18, 0, 9.6, H, PAPER, [(3.0, 0, 2.2, 1.1)], .18, TRIM, Z); wall("Hall_West", "W", -2.2, -.18, 0, 9.6, H, PAPER, [(2.3, 0, 2.2, 1.0), (7.0, 0, 2.2, 1.0)], .12, TRIM, Z)
    bx("Hall_Floor", -2.4, 0, -.22, 9.82, Z - .12, Z, FLOORC); bx("Hall_Ceiling", -2.4, .02, -.22, 9.82, Z + H, Z + H + .12, CEIL); wall("Hall_S", "S", -2.2, -.18, 0, 9.6, H, PAPER, [(-1.15, 0, 2.2, 1.05)], .22, TRIM, Z, SIDE); wall("Hall_N", "N", -2.2, -.18, 0, 9.6, H, PAPER, [(-1.15, 0, 2.2, 1.05)], .22, TRIM, Z, SIDE)
    room("Toys", -7, -2.32, 0, 4.6, H, (0.62, 0.55, 0.42, 1), FLOORC, CEIL, {"S": [(-4.7, .7, 2.6, 1.6)], "W": [(2.4, .7, 2.6, 1.3)]}, boards=.13, skip="E", **E)
    room("Kitchen", -7.6, -2.32, 4.82, 9.6, H, (0.80, 0.76, 0.66, 1), (0.66, 0.60, 0.50, 1), CEIL, {"N": [(-5.2, 1.02, 2.65, 3.6), (-2.95, 0, 2.15, .92)]}, skip="E", **E)
    for i in range(int(5.3 / .4)):
        for j in range(12): (bx(f"Kitchen_Tile_Stock_{i}_{j}", -7.6 + .4 * i, -7.2 + .4 * i, 4.82 + .4 * j, min(9.6, 5.22 + .4 * j), Z, Z + .004, (0.50, 0.44, 0.36, 1)) if (i + j) % 2 else None)
    # the bay
    for nm, z0, z1, g in (("Floor", Z - .12, Z, .12), ("Ceiling", Z + H - .30, Z + H - .20, .2), ("Foot", -.6, Z - .12, .02)): loft(f"Bay_{nm}", [[(1.6 - g, 7.45, z), (2.7 - g * .6, 9.0 + g, z), (7.0 + g * .6, 9.0 + g, z), (8.1 + g, 7.45, z)] for z in (z0, z1)], {"Floor": FLOORC, "Ceiling": CEIL, "Foot": SIDE}[nm]); loft("Bay_Roof", [[(1.2, 7.74, Z + H - .2), (2.5, 9.4, Z + H - .2), (7.2, 9.4, Z + H - .2), (8.5, 7.74, Z + H - .2)], [(1.9, 7.74, Z + H + .5), (3.0, 8.3, Z + H + .5), (6.7, 8.3, Z + H + .5), (7.8, 7.74, Z + H + .5)]], (0.36, 0.30, 0.26, 1))
    n = 0
    for i, (a, b, k) in enumerate(((BAY[0], BAY[1], 1), (BAY[1], BAY[2], 3), (BAY[2], BAY[3], 1))):
        q = lambda f: (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
        T(f"Bay_{i}_Low", Z, Z + .62, a, b, None, .16, TRIM); T(f"Bay_{i}_Sill", Z + .60, Z + .66, a, b, math.dist(a, b) + .05, .30, TRIM); T(f"Bay_{i}_High", Z + 2.78, Z + H - .28, a, b, None, .16, TRIM); [T(f"Bay_{i}_Panel_{j}", Z + .14, Z + .50, q((j + .12) / (k * 2)), q((j + .88) / (k * 2)), None, .20, shade(TRIM, .9)) for j in range(k * 2)]
        for j in range(k + 1): T(f"Bay_{i}_Post_{j}", Z + .6, Z + 2.8, q(j / k - .001), q(j / k + .001), .20 if j in (0, k) else .24, .20, TRIM)
        for j in range(k):
            f0, f1 = j / k + .10 / math.dist(a, b) + .01, (j + 1) / k - .10 / math.dist(a, b) - .01; u, v = q(f0), q(f1); W = math.dist(u, v)
            for nm, z0, z1 in (("B", .66, .73), ("M", 1.68, 1.75), ("T", 2.72, 2.79)): T(f"Bay_{i}{j}_Rail{nm}", Z + z0, Z + z1, u, v, W, .07, TRIM)
            for nm, p in (("L", (u, q(f0 + .001))), ("R", (q(f1 - .001), v))): T(f"Bay_{i}{j}_Stile{nm}", Z + .66, Z + 2.79, *p, .055, .07, TRIM)
            T(f"BayPane_{i}{j}_Glass", Z + .72, Z + 2.74, u, v, W - .04, .014, GLASS); c = q((f0 + f1) / 2)
            for s in (-1, 1):                                # thin curtains, tied back
                e = q((f0 if s < 0 else f1) - s * .0); x, y = e[0] + (c[0] - e[0]) * .16, e[1] + (c[1] - e[1]) * .16; nx, ny = -(b[1] - a[1]) / math.dist(a, b), (b[0] - a[0]) / math.dist(a, b); placed(lambda s=s, n=n: loft(f"BayCurtain_{n}", [[(-.16 * w, -.03, zz), (0, .045, zz), (.16 * w, -.02, zz), (.05, -.06, zz)] for zz, w in ((0, .9), (.75, .55), (1.4, 1.2), (2.1, 1.5))], (0.86, 0.84, 0.78, 1)), (x - nx * .20, y - ny * .20, Z + .68), yaw=math.atan2(b[1] - a[1], b[0] - a[0])); n += 1
        rod(f"Bay_{i}_Rod", (a[0] + .1, a[1] - .15, Z + 2.84), (b[0] - .1 * (i < 2), b[1] - .18, Z + 2.84), .016, WOOD, 8)
    window("Win_E", "E", 9, 2.6, Z + .7, Z + 2.6, 1.3, TRIM, 1, 2, t=.22, casing=.14); window("Win_ToyS", "S", 0, -4.7, Z + .7, Z + 2.6, 1.6, TRIM, 2, 2, t=.22, casing=.14); window("Win_ToyW", "W", -7, 2.4, Z + .7, Z + 2.6, 1.3, TRIM, 1, 2, t=.22, casing=.14)
    for k, c in enumerate((-6.4, -5.2, -4.0)): window(f"Win_Kitchen_{k}", "N", 9.6, c, Z + 1.02, Z + 2.65, 1.2 - .06, TRIM, 1, 2, t=.22, casing=.05, sill=.16)
    [bx(f"Win_Kitchen_Post_{k}", x - .06, x + .06, 9.56, 9.82, Z + 1.0, Z + 2.68, TRIM) for k, x in enumerate((-7.0 + .02, -5.8, -4.6, -3.4 - .02))]
    for nm, a in (("Big", (0, 9, 0, 7.5)), ("Hall", (-2.2, -.18, 0, 9.6)), ("Toys", (-7, -2.32, 0, 4.6))): [bx(f"Cornice_{nm}_{k}", *q, Z + H - .16, Z + H, TRIM) for k, q in enumerate(((a[0], a[1], a[2], a[2] + .10), (a[0], a[0] + .10, a[2], a[3]), (a[1] - .10, a[1], a[2], a[3])))]
    # casings of the open doorways, and the walls' torn paper
    for nm, x0, x1, c, w in (("BigDoor", -.20, .03, 3.0, 1.1), ("ToyDoor", -2.35, -2.17, 2.3, 1.0), ("KitDoor", -2.35, -2.17, 7.0, 1.0)):
        for k in (-1, 1): bx(f"{nm}_Case_{k}", x0, x1, c + k * w / 2 - (.13 if k < 0 else 0), c + k * w / 2 + (.13 if k > 0 else 0), Z, Z + 2.33, TRIM)
        bx(f"{nm}_Case_T", x0 - .01, x1 + .01, c - w / 2 - .16, c + w / 2 + .16, Z + 2.2, Z + 2.38, TRIM)
    rnd = random.Random(7)
    for i in range(26):
        s = "SEW"[i % 3]; at = {"S": 0, "E": 9, "W": .0}[s]; u = rnd.uniform(.4, 8.6) if s == "S" else rnd.uniform(.4, 7.0); zz = Z + rnd.uniform(.3, 3.0); w = rnd.uniform(.12, .42)
        if s == "W" and abs(u - 3.0) < .9 or s == "E" and (abs(u - 5.9) < .85 or abs(u - 2.6) < 1.0): continue
        flat(f"PaperTorn_{i}", s, at, u - w / 2, u + w / 2, 0, .006, zz, zz + w * rnd.uniform(.8, 2.2), (0.66, 0.62, 0.52, 1))


def doors():
    D = (0.78, 0.74, 0.66, 1)
    door("Sand_Door", "E", 9, 5.9, D, w=1.05, h=2.15, frame=TRIM, z=Z, t=.22, hinge=-1); make_tube("Sand_Door_Bolt", [(8.94, 5.55, Z + 1.18), (8.94, 5.43, Z + 1.18)], .014, STEEL); bx("Door_Mat", 8.1, 8.85, 5.45, 6.35, Z, Z + .025, (0.46, 0.36, 0.24, 1)); [loft(f"Sand_Drift_{i}", [[(x + r * math.cos(t) * 1.6, y + r * math.sin(t), z) for t in [math.tau * k / 14 for k in range(14)]] for r, z in ((q, Z), (q * .6, Z + q * .10), (q * .1, Z + q * .13))], SAND) for i, (x, y, q) in enumerate(((8.6, 6.5, .34), (8.75, 5.3, .28)))]
    # the front door: a large crude wooden cross on it, sand against its foot, the paper to sign behind it, the shoes in line
    door("Front_Door", "S", 0, -1.15, (0.36, 0.30, 0.26, 1), w=1.05, h=2.2, frame=TRIM, z=Z, t=.22); bx("Front_Door_Out", -1.67, -.63, -.20, -.12, Z, Z + 2.2, (0.36, 0.30, 0.26, 1)); make_rot_box("Front_Cross_V", (-1.15, -.25, Z + 1.35), (.12, .06, 1.15), (0.50, 0.36, 0.22, 1)); make_rot_box("Front_Cross_H", (-1.15, -.27, Z + 1.62), (.66, .06, .11), (0.46, 0.33, 0.20, 1), pitch=.04); loft("Front_Sand", [[(-1.15 + .9 * k * math.cos(t), -.30 + .34 * k * math.sin(t), z) for t in [math.tau * q / 16 for q in range(16)]] for k, z in ((1, Z - .06), (.7, Z + .03), (.15, Z + .06))], SAND); [bx(f"Front_Case_{k}", -1.15 + k * .60 - .08, -1.15 + k * .60 + .08, -.30, -.2, Z, Z + 2.4, TRIM) for k in (-1, 1)]; bx("Front_Case_T", -1.9, -.4, -.32, -.2, Z + 2.24, Z + 2.44, TRIM)
    table("SignIn_Table", -1.93, .72, .42, .75, .84, WOOD, leg=.045, z=Z); make_rot_box("SignIn_Board", (-1.93, .72, Z + .852), (.23, .32, .014), (0.50, 0.36, 0.22, 1), yaw=.08); make_rot_box("SignIn_Paper", (-1.93, .71, Z + .863), (.20, .28, .006), (0.90, 0.88, 0.82, 1), yaw=.08); rod("SignIn_Pen", (-1.86, .62, Z + .872), (-1.84, .76, Z + .872), .005, (0.16, 0.22, 0.46, 1))
    for i in range(9): x, y = -.36, 1.05 + .17 * i if i < 7 else 3.9 + .17 * (i - 7); c = SPINES[(i * 3) % 10]; [make_soft_box(f"Shoe_{i}{k}", (x - .03, y + k * .036, Z + .035), (.17, .065, .07), c, round=.5) for k in (-1, 1)]
    door("Hall_Back", "N", 9.6, -1.15, D, w=1.05, h=2.2, frame=TRIM, z=Z, t=.22, panels=False); door("Kitchen_Back", "N", 9.6, -2.95, D, w=.92, h=2.15, frame=TRIM, z=Z, t=.22)
    for i in range(4): make_soft_box(f"Coat_{i}", (-2.12, 3.6 + .30 * i, Z + 1.18), (.12, .24, .55), SPINES[(i * 2 + 1) % 10], round=.5)
    bx("Coat_Rail", -2.2, -2.16, 3.35, 4.75, Z + 1.44, Z + 1.54, WOOD)


def big_room():
    # the overhead fan with its lamp (the text: "An oscillating fan shook steadily overhead")
    x, y, z = 4.4, 4.0, Z + H; rod("Fan_Stem", (x, y, z), (x, y, z - .42), .025, WOOD, 8); make_cyl("Fan_Motor", (x, y, z - .50), .16, .18, WOOD, segments=18); make_lathe("Fan_Lamp", (x, y, z - .74), [(0, 0), (.10, .02), (.16, .10), (.12, .15), (0, .15)], (0.94, 0.90, 0.78, 1), segments=16)
    for i in range(5): a = .4 + i * math.tau / 5; c, s = math.cos(a), math.sin(a); loft(f"Fan_Blade_{i}", [[(x + c * r - s * w, y + s * r + c * w, z - .50 + .02), (x + c * r + s * w, y + s * r - c * w, z - .50 - .02), (x + c * r + s * w, y + s * r - c * w, z - .50 - .005), (x + c * r - s * w, y + s * r + c * w, z - .50 + .035)] for r, w in ((.16, .03), (.28, .07), (.85, .085), (.90, .06))], shade(WOOD, .85))
    # rush matting, sleeping mats with their blankets and pillows
    bx("Rush_Mat", 2.2, 6.6, 1.4, 4.4, Z, Z + .018, (0.66, 0.50, 0.32, 1)); [bx(f"Rush_Mat_Stock_{i}", 2.2, 6.6, 1.42 + .12 * i, 1.47 + .12 * i, Z + .018, Z + .024, (0.56, 0.42, 0.27, 1)) for i in range(25)]
    M = [(1.5, 5.3, .1, (0.62, 0.52, 0.58, 1)), (3.6, 6.6, .02, (0.40, 0.48, 0.60, 1)), (5.4, 6.7, -.05, (0.52, 0.58, 0.42, 1)), (6.9, 5.4, .55, (0.30, 0.38, 0.56, 1)), (3.0, 4.95, -.1, (0.66, 0.58, 0.48, 1)), (5.0, 5.15, .12, (0.58, 0.42, 0.40, 1)), (7.4, 2.9, 1.45, (0.36, 0.44, 0.52, 1))]
    for i, (x, y, a, c) in enumerate(M):
        make_soft_box(f"Mat_{i}", (x, y, Z + .07), (1.42, .68, .12), c, yaw=a, round=.15); u = (math.cos(a), math.sin(a)); make_soft_box(f"Mat_{i}_Pillow", (x + u[0] * .52, y + u[1] * .52, Z + .17), (.30, .46, .11), (0.82, 0.80, 0.76, 1), yaw=a, round=.5)
        if i % 3 == 0: make_soft_box(f"Mat_{i}_Blanket", (x - u[0] * .18, y - u[1] * .18, Z + .16), (.95, .72, .09), shade(SPINES[(i + 2) % 10], 1.2), yaw=a, round=.4)
        elif i % 3 == 1: heap(f"Mat_{i}_Blanket", x - u[0] * .4, y - u[1] * .4, .30, .17, [shade(SPINES[(i + 4) % 10], 1.2), shade(SPINES[(i + 4) % 10], 1.0)], seed=i, z=Z + .12, n=6)
    # the rocking chair, the cross stitch, the basket
    def rocker():
        W = (0.42, 0.24, 0.13, 1)
        for k in (-1, 1): make_tube(f"Rocker_Runner_{k:+d}", [(k * .26, v, .03 + .20 * (v / .55) ** 2 * .55) for v in (-.55, -.36, -.18, 0, .18, .36, .55, .66)], .022, W, segments=8); rod(f"Rocker_LegF_{k:+d}", (k * .26, -.24, .05), (k * .27, -.26, .62), .022, W, 8); rod(f"Rocker_LegB_{k:+d}", (k * .25, .24, .05), (k * .23, .36, 1.22), .022, W, 8); make_rot_box(f"Rocker_Arm_{k:+d}", (k * .28, .02, .64), (.075, .66, .03), W); rod(f"Rocker_Rung_{k:+d}", (k * .26, -.24, .22), (k * .25, .25, .22), .013, W)
        make_soft_box("Rocker_Seat", (0, 0, .40), (.54, .54, .05), W, round=.1); make_soft_box("Rocker_Cushion", (0, -.01, .45), (.48, .48, .08), (0.70, 0.52, 0.30, 1), round=.4); [rod(f"Rocker_Spindle_{i}", (-.18 + .06 * i, .25, .42), (-.17 + .057 * i, .355, 1.12), .010, W) for i in range(7)]; make_rot_box("Rocker_Crest", (0, .37, 1.18), (.54, .03, .14), W, roll=-.12); make_soft_box("Rocker_Quilt", (0, .335, .98), (.46, .09, .52), (0.62, 0.30, 0.26, 1), round=.4); make_rot_box("CrossStitch", (.02, -.04, .505), (.24, .24, .012), (0.88, 0.86, 0.78, 1), yaw=.4); make_tube("CrossStitch_Hoop", [(.02 + .13 * math.cos(t), -.04 + .13 * math.sin(t), .515) for t in [math.tau * i / 16 for i in range(17)]], .008, WOOD, segments=5); [make_rot_box(f"CrossStitch_X{i}", (.02 + .05 * (i - 1), -.04, .514), (.03, .03, .004), (0.62, 0.16, 0.14, 1), yaw=.78) for i in range(3)]
    placed(rocker, (1.05, 1.5, Z), yaw=2.3); make_lathe("Basket", (1.95, 1.0, Z), [(0, 0), (.17, 0), (.22, .24), (.19, .24), (.16, .05), (0, .05)], (0.62, 0.44, 0.26, 1), segments=16); [ball(f"Basket_Yarn_{i}", 1.95 + .08 * math.cos(i * 2.1), 1.0 + .08 * math.sin(i * 2.1), Z + .21, .075, SPINES[(i * 3) % 10], noise=.05) for i in range(4)]
    # low shelves, toys on them; the bookcase by the bay; the painting of the fisherman and his boy; papers tacked up
    for nm, x0, x1, y0, y1 in (("A", .02, .38, 4.0, 6.6), ("B", 8.62, 8.98, .3, 1.7), ("C", 8.62, 8.98, 3.5, 5.1)):
        W = (0.70, 0.58, 0.42, 1); bx(f"Low_{nm}_Top", x0, x1, y0, y1, Z + .84, Z + .88, W); bx(f"Low_{nm}_Mid", x0, x1, y0, y1, Z + .44, Z + .47, W); bx(f"Low_{nm}_Bot", x0, x1, y0, y1, Z + .05, Z + .09, W); n = int((y1 - y0) / .62); [bx(f"Low_{nm}_Div_{i}", x0, x1, y0 + (y1 - y0) * i / n - .015, y0 + (y1 - y0) * i / n + .015, Z, Z + .86, W) for i in range(n + 1)]; rnd = random.Random(len(nm) + int(y0 * 10))
        for i in range(n):
            for j, zz in enumerate((.09, .47)):
                a, b = y0 + (y1 - y0) * i / n + .05, y0 + (y1 - y0) * (i + 1) / n - .05; w = (i * 3 + j * 2 + int(y0)) % 4
                if w == 0: books(f"Low_{nm}_Books{i}{j}", x0 + .03, x1 - .03, a, b, Z + zz, i + j * 7, "Y", .32, .9)
                elif w == 1: bx(f"Low_{nm}_Bin_{i}{j}", x0 + .03, x1 - .02, a, b, Z + zz, Z + zz + .22, (0.62, 0.44, 0.26, 1)); [ball(f"Low_{nm}_BinToy_{i}{j}{q}", (x0 + x1) / 2, a + (b - a) * (q + .5) / 3, Z + zz + .23, .07, SPINES[rnd.randrange(10)]) for q in range(3)]
                elif w == 2: [bx(f"Low_{nm}_Block_{i}{j}{q}", (x0 + x1) / 2 - .05, (x0 + x1) / 2 + .05, a + .10 * q, a + .10 * q + .085, Z + zz, Z + zz + .09 + .09 * (q % 2), SPINES[(q + i) % 10]) for q in range(4)]
                else: [ball(f"Low_{nm}_Ball_{i}{j}{q}", (x0 + x1) / 2, a + .12 + .2 * q, Z + zz + .10, .10, SPINES[(q * 4 + i) % 10]) for q in range(2)]
    def bear(n, x, y, z, s, c, yaw): placed(lambda: [make_blob(f"{n}_Body", (0, 0, .16), .14, c, noise=0, squash=1.1, rings=7, segments=10), make_blob(f"{n}_Head", (0, -.02, .36), .11, c, noise=0, squash=.95, rings=7, segments=10), ball(f"{n}_Snout", 0, -.11, .34, .045, shade(c, 1.3))] + [ball(f"{n}_Ear{k}", k * .08, .0, .45, .035, c) for k in (-1, 1)] + [make_tube(f"{n}_Arm{k}", [(k * .12, -.02, .24), (k * .20, -.10, .14)], .042, c, segments=6) for k in (-1, 1)] + [make_tube(f"{n}_Leg{k}", [(k * .07, -.05, .06), (k * .12, -.22, .05)], .05, c, segments=6) for k in (-1, 1)], (x, y, z), yaw=yaw, s=s)
    bear("Bear", .22, 5.9, Z + .88, 1.0, (0.50, 0.34, 0.20, 1), 1.57); bear("BearB", .22, 5.45, Z + .88, .7, (0.66, 0.54, 0.38, 1), 1.4); bear("BearC", 3.0, 5.0, Z + .13, .7, (0.62, 0.58, 0.54, 1), .6); [make_cyl(f"RingToy_{i}", (.22, 4.5, Z + .91 + .045 * i), .10 - .014 * i, .042, SPINES[(i * 3) % 10], segments=14) for i in range(6)]
    S = (0.86, 0.82, 0.72, 1); X, Y, zz = 8.8, 1.1, Z + .88; loft("ToyBoat_Hull", [[(X - .02, Y - .20, zz + .09), (X + .02, Y - .20, zz + .09), (X + .01, Y - .19, zz + .03), (X - .01, Y - .19, zz + .03)], [(X - .06, Y, zz + .08), (X + .06, Y, zz + .08), (X + .03, Y, zz), (X - .03, Y, zz)], [(X - .05, Y + .17, zz + .09), (X + .05, Y + .17, zz + .09), (X + .03, Y + .16, zz + .01), (X - .03, Y + .16, zz + .01)]], (0.30, 0.38, 0.52, 1)); rod("ToyBoat_Mast", (X, Y, zz + .07), (X, Y, zz + .48), .008, WOOD); plate("ToyBoat_Sail", [(X, Y + .02, zz + .13), (X, Y + .19, zz + .13), (X, Y + .02, zz + .46)], .008, S); plate("ToyBoat_Jib", [(X, Y - .02, zz + .13), (X, Y - .18, zz + .12), (X, Y - .02, zz + .40)], .008, S); make_lathe("ToyLighthouse", (8.8, 4.7, Z + .88), [(0, 0), (.07, 0), (.045, .28), (.055, .29), (.055, .31), (.03, .32), (.03, .38), (0, .43)], (0.82, 0.30, 0.24, 1), segments=12); ball("Shell_A", 8.78, 4.2, Z + .92, .05, (0.88, 0.76, 0.66, 1), squash=.7)
    frame("Painting_Docks", "S", 0, 3.4, Z + 1.85, 1.7, 1.15, (0.52, 0.38, 0.18, 1), (0.36, 0.48, 0.54, 1)); F = lambda nm, u0, u1, z0, z1, c, d=.050: flat(f"Painting_Docks_{nm}", "S", 0, u0, u1, .042, d, Z + z0, Z + z1, c); F("Sky", 2.6, 4.2, 1.95, 2.37, (0.72, 0.70, 0.60, 1), .046); F("Dock", 2.6, 3.9, 1.36, 1.50, (0.42, 0.32, 0.22, 1)); [F(f"Pile{i}", 2.75 + .32 * i, 2.82 + .32 * i, 1.33, 1.42, (0.30, 0.23, 0.17, 1), .052) for i in range(4)]; F("Man", 3.05, 3.23, 1.50, 1.92, (0.28, 0.32, 0.40, 1)); F("ManHat", 3.03, 3.25, 1.92, 1.98, (0.70, 0.60, 0.40, 1)); F("Boy", 3.40, 3.52, 1.50, 1.76, (0.60, 0.30, 0.24, 1)); F("Line", 3.62, 3.95, 1.72, 1.735, (0.86, 0.84, 0.78, 1)); [F(f"Fish{i}", 3.66 + .09 * i, 3.70 + .09 * i, 1.60, 1.72, (0.70, 0.74, 0.76, 1)) for i in range(3)]; F("Mast", 3.98, 4.0, 1.7, 2.2, (0.30, 0.26, 0.22, 1))
    rnd = random.Random(3)
    for i in range(30):
        s, u = (("S", rnd.uniform(4.7, 8.5)) if i % 3 == 0 else ("W", rnd.uniform(3.9, 7.2)) if i % 3 == 1 else ("S", rnd.uniform(.3, 2.3))); zz = Z + rnd.uniform(1.15, 2.35); w, h = rnd.choice([(.22, .30), (.30, .22), (.26, .34)]); at = 0 if s == "S" else 0.0; flat(f"Drawing_{i}", s, at, u - w / 2, u + w / 2, .008, .014 + .006 * (i % 3), zz, zz + h, shade((0.90, 0.87, 0.78, 1), rnd.uniform(.9, 1.05))); c = SPINES[(i * 7) % 10]; flat(f"Drawing_{i}_Mark", s, at, u - w * .25, u + w * .22, .02, .030, zz + h * .3, zz + h * .72, shade(c, 1.5)); flat(f"Drawing_{i}_Sun", s, at, u + w * .10, u + w * .34, .02, .031, zz + h * .70, zz + h * .9, (0.92, 0.74, 0.24, 1))
    radiator("Radiator", "S", 0, 5.4, 6.8, h=.7); bx("AC_Unit", 9.0, 9.42, 2.12, 3.08, Z + .72, Z + 1.18, (0.74, 0.72, 0.66, 1)); bx("AC_Unit_Face", 8.86, 9.0, 2.12, 3.08, Z + .72, Z + 1.18, (0.80, 0.77, 0.70, 1)); [bx(f"AC_Slat_Stock_{i}", 8.845, 8.86, 2.18, 2.86, Z + .76 + .045 * i, Z + .785 + .045 * i, (0.50, 0.48, 0.44, 1)) for i in range(9)]
    make_rot_box("PictureBook_L", (4.52, 2.9, Z + .035), (.24, .32, .02), (0.88, 0.86, 0.78, 1), yaw=.3, pitch=.10); make_rot_box("PictureBook_R", (4.75, 2.97, Z + .035), (.24, .32, .02), (0.62, 0.72, 0.80, 1), yaw=.3, pitch=-.10)


def toy_room():
    bookcase("Library_A", "W", -7, .3, 1.6, Z + 2.2, WOOD, .34, 5, Z, 4); bookcase("Library_B", "W", -7, 3.2, 4.5, Z + 2.2, WOOD, .34, 5, Z, 9); [make_rot_box(f"BigBook_{i}", (-5.9 + .02 * i, 3.9, Z + .03 + .055 * i), (.42, .55, .05), SPINES[(i * 3 + 1) % 10], yaw=.1 * i) for i in range(5)]
    bx("ToyChest", -4.2, -2.9, 3.95, 4.5, Z, Z + .5, (0.34, 0.42, 0.46, 1)); make_rot_box("ToyChest_Lid", (-3.55, 4.52, Z + .78), (1.34, .05, .58), (0.38, 0.46, 0.50, 1)); [ball(f"ToyChest_Toy_{i}", -4.0 + .18 * i, 4.2, Z + .52 + .04 * (i % 2), .12, SPINES[(i * 3) % 10], noise=.1) for i in range(6)]
    def hobby():
        for k in (-1, 1): make_tube(f"Horse_Runner{k}", [(k * .16, v, .04 + .10 * (v / .5) ** 2) for v in (-.55, -.3, 0, .3, .55)], .025, (0.62, 0.22, 0.18, 1), segments=6); [rod(f"Horse_Leg{k}{v}", (k * .16, v * 1.2, .08), (k * .09, v, .46), .03, (0.72, 0.62, 0.46, 1), 7) for v in (-.28, .28)]
        make_soft_box("Horse_Body", (0, 0, .54), (.24, .74, .26), (0.76, 0.66, 0.50, 1), round=.6); make_tube("Horse_Neck", [(0, -.28, .60), (0, -.44, .86)], .09, (0.76, 0.66, 0.50, 1), segments=8); make_soft_box("Horse_Head", (0, -.56, .88), (.13, .30, .15), (0.76, 0.66, 0.50, 1), round=.5); make_tube("Horse_Mane", [(0, -.22, .70), (0, -.36, .92), (0, -.42, 1.0)], .035, (0.40, 0.24, 0.14, 1), segments=6); rod("Horse_Grip", (-.17, -.42, .84), (.17, -.42, .84), .014, WOOD); make_tube("Horse_Tail", [(0, .36, .60), (0, .50, .40)], .03, (0.40, 0.24, 0.14, 1), segments=6); make_soft_box("Horse_Saddle", (0, .04, .67), (.26, .30, .05), (0.52, 0.16, 0.14, 1), round=.4)
    placed(hobby, (-5.4, 1.5, Z), yaw=.8); rug("Toy_Rug", -6.0, -3.0, .9, 3.2, (0.56, 0.30, 0.24, 1), z=Z)
    for i in range(14): a = i * 2.4; make_rot_box(f"ToyBlock_{i}", (-3.9 + .5 * math.cos(a) * (i / 14 + .2), 1.6 + .5 * math.sin(a) * (i / 14 + .2), Z + .055 + (.09 if i > 10 else 0)), (.09, .09, .09), SPINES[i % 10], yaw=a)
    for i in range(6): make_soft_box(f"ToyTrain_{i}", (-4.9 + .22 * i, 2.7 + .05 * i, Z + .08), (.17, .10, .10), SPINES[(i * 2) % 10], yaw=.2, round=.15); [make_cyl(f"ToyTrain_{i}_Wheel{k}", (-4.9 + .22 * i + .05 * k, 2.65 + .05 * i, Z + .035), .025, .02, BLACK, axis="Y", segments=8) for k in (-1, 1)]
    armchair_ = lambda: armchair("ToyRoom_Chair", 0, 0, 0, (0.40, 0.42, 0.30, 1), WOOD); placed(armchair_, (-3.0, .9, Z), yaw=2.4, s=.92)


def kitchen():
    W, TOP = (0.82, 0.79, 0.70, 1), (0.46, 0.28, 0.15, 1); y = 9.6; bx("Base_Kick", -7.55, -3.5, y - .56, y, Z, Z + .10, (0.40, 0.36, 0.30, 1))
    for i, (a, b) in enumerate(((-7.58, -6.9), (-6.88, -6.2), (-4.2, -3.5))): bx(f"Base_{i}", a, b, y - .60, y, Z + .10, Z + .90, W); bx(f"Base_{i}_Door", a + .05, b - .05, y - .63, y - .60, Z + .14, Z + .66, shade(W, .95)); bx(f"Base_{i}_Drawer", a + .05, b - .05, y - .63, y - .60, Z + .70, Z + .87, shade(W, .95)); [ball(f"Base_{i}_Pull{q}", (a + b) / 2, y - .65, Z + zz, .02, (0.52, 0.42, 0.24, 1)) for q, zz in enumerate((.785, .60))]
    bx("Base_Sink", -6.18, -4.22, y - .58, y, Z + .10, Z + .64, W); [bx(f"Base_Sink_Door_{k}", -5.2 + k * .48 - .43, -5.2 + k * .48 + .43, y - .61, y - .58, Z + .14, Z + .60, shade(W, .95)) for k in (-1, 1)]
    bx("Counter_L", -7.6, -5.72, y - .66, y, Z + .90, Z + .95, TOP); bx("Counter_R", -4.68, -3.45, y - .66, y, Z + .90, Z + .95, TOP); bx("Counter_Back", -5.72, -4.68, y - .10, y, Z + .90, Z + .95, TOP); bx("Counter_End", -3.5, -3.45, y - .66, y, Z, Z + .9, W); bx("Counter_Splash", -7.6, -3.45, y - .02, y, Z + .95, Z + 1.0, TOP)
    P = (0.90, 0.89, 0.85, 1); [bx(f"Sink_{nm}", *a, P) for nm, a in (("Apron", (-5.72, -4.68, y - .70, y - .64, Z + .64, Z + .93)), ("Back", (-5.72, -4.68, y - .14, y - .10, Z + .68, Z + .93)), ("L", (-5.72, -5.67, y - .64, y - .14, Z + .68, Z + .93)), ("R", (-4.73, -4.68, y - .64, y - .14, Z + .68, Z + .93)), ("Floor", (-5.72, -4.68, y - .66, y - .10, Z + .64, Z + .69)))]; make_tube("Tap", [(-5.2, y - .06, Z + .95), (-5.2, y - .06, Z + 1.28), (-5.2, y - .12, Z + 1.36), (-5.2, y - .22, Z + 1.36), (-5.2, y - .27, Z + 1.28), (-5.2, y - .27, Z + 1.22)], .016, STEEL, segments=8); [rod(f"Tap_{k}", (-5.2 + k * .16, y - .06, Z + .95), (-5.2 + k * .16, y - .06, Z + 1.03), .014, STEEL) for k in (-1, 1)]; [rod(f"Tap_{k}_Cross", (-5.2 + k * .16 - .04, y - .06, Z + 1.03), (-5.2 + k * .16 + .04, y - .06, Z + 1.03), .010, STEEL) for k in (-1, 1)]; make_rot_box("Sink_Towel", (-5.45, y - .715, Z + .76), (.20, .02, .34), (0.70, 0.72, 0.76, 1))
    # the strawberry shortcake, the berries, the cream, the flowers, the spoons
    cx, cy = -6.35, y - .34; make_lathe("Cake_Stand", (cx, cy, Z + .95), [(0, 0), (.08, 0), (.03, .03), (.025, .10), (.16, .12), (.165, .135), (0, .135)], P, segments=20)
    for i, (r, z0, h, c) in enumerate(((.125, .135, .045, (0.86, 0.66, 0.36, 1)), (.13, .18, .025, P), (.125, .205, .045, (0.86, 0.66, 0.36, 1)), (.115, .25, .035, P))): make_cyl(f"Shortcake_{i}", (cx, cy, Z + .95 + z0 + h / 2), r, h, c, segments=20)
    make_blob("Shortcake_Cream", (cx, cy, Z + 1.27), .075, P, noise=.12, squash=.9); [make_taper_cyl(f"Strawberry_{i}", (cx + .10 * math.cos(i * .9), cy + .10 * math.sin(i * .9), Z + 1.255 if i % 2 else Z + 1.155), .024, .008, .045, (0.78, 0.12, 0.12, 1), segments=8) for i in range(7)]; bowl("Berry_Bowl", -6.92, y - .42, Z + .95, (0.62, 0.70, 0.76, 1), .13, .09); [ball(f"Berry_{i}", -6.92 + .075 * math.cos(i * 2.4) * (i > 1), y - .42 + .075 * math.sin(i * 2.4) * (i > 1), Z + 1.04 + .02 * (i < 2), .030, (0.78, 0.12, 0.12, 1), squash=1.1) for i in range(10)]
    make_lathe("Jug", (-7.3, y - .22, Z + .95), [(0, 0), (.07, 0), (.09, .08), (.06, .18), (.075, .22), (.065, .22), (.05, .17), (0, .1)], P, segments=14); [(rod(f"Daisy_Stem_{i}", (-7.3, y - .22, Z + 1.13), (-7.3 + .16 * math.cos(i * 2.4), y - .24 + .12 * math.sin(i * 2.4), Z + 1.34 + .05 * (i % 3)), .005, (0.26, 0.42, 0.20, 1), 5), make_cyl(f"Daisy_{i}", (-7.3 + .16 * math.cos(i * 2.4), y - .24 + .12 * math.sin(i * 2.4), Z + 1.345 + .05 * (i % 3)), .034, .012, (0.94, 0.93, 0.88, 1), segments=10), ball(f"Daisy_{i}_Eye", -7.3 + .16 * math.cos(i * 2.4), y - .24 + .12 * math.sin(i * 2.4), Z + 1.355 + .05 * (i % 3), .012, YEL)) for i in range(11)]
    make_cyl("Spoon_Crock", (-3.75, y - .24, Z + 1.03), .065, .16, P, segments=14); [rod(f"Spoon_{i}", (-3.75 + .02 * math.cos(i), y - .24 + .02 * math.sin(i), Z + 1.0), (-3.75 + .07 * math.cos(i * 1.3), y - .24 + .06 * math.sin(i * 1.3), Z + 1.30), .008, WOOD) for i in range(5)]; make_cyl("Cream_Can", (-6.0, y - .28, Z + 1.05), .03, .20, (0.70, 0.20, 0.18, 1), segments=12); make_cyl("Cream_Can_Tip", (-6.0, y - .28, Z + 1.17), .012, .05, P, segments=8)
    # the stool by the window, his plate, the table; stove, icebox, shelves of crockery
    make_cyl("Window_Stool_Seat", (-4.2, 8.55, Z + .64), .17, .04, WOOD, segments=18); [rod(f"Window_Stool_Leg_{i}", (-4.2 + .16 * math.cos(i * 1.571 + .78), 8.55 + .16 * math.sin(i * 1.571 + .78), Z), (-4.2 + .11 * math.cos(i * 1.571 + .78), 8.55 + .11 * math.sin(i * 1.571 + .78), Z + .63), .018, WOOD, 7) for i in range(4)]; make_cyl("Alex_Plate", (-4.05, y - .42, Z + .957), .10, .012, P, segments=18); make_cyl("Alex_Cake", (-4.05, y - .42, Z + .985), .05, .045, (0.86, 0.66, 0.36, 1), segments=12); rod("Alex_Spoon", (-4.14, y - .52, Z + .97), (-4.0, y - .47, Z + .975), .007, STEEL)
    table("Kitchen_Table", -5.0, 6.5, 1.5, .9, .75, WOOD, leg=.07, z=Z); from _props.furniture import make_chair
    [make_chair(f"Kitchen_Chair_{i}", x, yy, yaw=a, wood=TRIM, z0=Z) for i, (x, yy, a) in enumerate(((-5.4, 5.75, 0.0), (-4.5, 7.25, math.pi)))]; bowl("Fruit_Bowl", -5.0, 6.5, Z + .75, (0.72, 0.62, 0.44, 1), .17); [ball(f"Lemon_{i}", -5.0 + .07 * math.cos(i * 1.6), 6.5 + .07 * math.sin(i * 1.6), Z + .84, .042, YEL) for i in range(5)]
    bx("Stove_Body", -7.58, -6.95, 5.6, 6.4, Z, Z + .90, P); bx("Stove_Back", -7.6, -7.48, 5.6, 6.4, Z + .90, Z + 1.18, P); [make_cyl(f"Stove_Ring_{i}", (-7.40 + .28 * (i % 2), 5.8 + .4 * (i // 2), Z + .91), .10, .02, BLACK, segments=16) for i in range(4)]; bx("Stove_Door", -6.95, -6.93, 5.68, 6.32, Z + .18, Z + .68, shade(P, .9)); rod("Stove_Bar", (-6.90, 5.72, Z + .73), (-6.90, 6.28, Z + .73), .012, STEEL); make_soft_box("Icebox", (-7.24, 7.2, Z + .85), (.70, .74, 1.70), P, round=.12); bx("Icebox_Seam", -6.90, -6.885, 6.86, 7.54, Z + 1.24, Z + 1.255, (0.5, 0.5, 0.48, 1)); rod("Icebox_Pull", (-6.86, 6.95, Z + .95), (-6.86, 6.95, Z + 1.15), .014, STEEL)
    for i, zz in enumerate((1.45, 1.85, 2.25)): bx(f"Crockery_Shelf_{i}", -7.6, -7.32, 8.0, 9.4, Z + zz, Z + zz + .035, WOOD); [make_cyl(f"Crockery_{i}{j}", (-7.46, 8.15 + .22 * j, Z + zz + .075), .075, .08, (P, (0.40, 0.48, 0.58, 1))[(i + j) % 2], segments=12) for j in range(6)]
    bx("Kitchen_Shelf_S", -4.8, -3.0, 4.82, 5.1, Z + 1.5, Z + 1.54, WOOD); [make_cyl(f"Jar_{i}", (-4.65 + .21 * i, 4.96, Z + 1.64), .065, .19, SPINES[(i * 3 + 2) % 10], segments=12) for i in range(8)]


def outside():
    bx("Land", -60, 60, -60, 15, -.6, -.02, (0.72, 0.64, 0.50, 1)); rnd = random.Random(11)
    def hz(x, y): return (-.03 if y < 16 else -.03 - .040 * (y - 16)) + (.22 * abs(math.sin(x * .35 + 1) * math.sin(y * .45)) if 14 < y < 24 else 0)
    painted_ground("Beach", -80, 80, 15, 63, 1.0, hz, lambda x, y, z: shade(SAND if y < 48 else (0.60, 0.52, 0.42, 1), .94 + .08 * math.sin(x * 1.1) * math.sin(y * .8)), skirt=2); bx("Sea", -400, 400, 54, 700, -4, -1.72, (0.26, 0.44, 0.56, 1))
    for i in range(4): y = 53.5 + 5.5 * i; make_tube(f"Surf_{i}", [(x, y + .9 * math.sin(x * .13 + i * 2), -1.66 + .12 * i) for x in range(-80, 84, 5)], .26 + .13 * i, (0.88, 0.90, 0.90, 1), segments=6)
    # the porch across the back, its rail and posts; its west half meshed in: the patio with the children's pots
    bx("Porch_Floor", -7.8, 1.3, 9.82, 12.6, Z - .22, Z - .08, (0.60, 0.54, 0.44, 1)); [bx(f"Porch_Board_Stock_{i}", -7.8 + .16 * i - .006, -7.8 + .16 * i + .006, 9.82, 12.6, Z - .08, Z - .076, (0.42, 0.37, 0.30, 1)) for i in range(57)]; bx("Porch_Skirt", -7.8, 1.3, 12.5, 12.6, -.3, Z - .22, SIDE); loft("Porch_Roof", [[(x, 9.7, Z + 3.1), (x, 13.0, Z + 2.55), (x, 13.0, Z + 2.68), (x, 9.7, Z + 3.24)] for x in (-8.1, 1.5)], (0.36, 0.30, 0.26, 1)); bx("Porch_Beam", -7.8, 1.3, 12.36, 12.52, Z + 2.34, Z + 2.56, TRIM)
    for i, x in enumerate((-7.7, -5.45, -3.2, -.95, 1.2)): make_cyl(f"Porch_Post_{i}", (x, 12.44, Z + 1.15), .07, 2.46, TRIM, segments=12)
    for i, (a, b) in enumerate(((-7.7, -5.45), (-5.45, -3.2), (-.95, 1.2))):
        [bx(f"Porch_Rail_{i}_{z}", a, b, 12.40, 12.48, Z + z, Z + z + .07, TRIM) for z in (.05, .82)]; q = Batch(f"Porch_Balusters_{i}"); [q.box(a + (k + .5) * (b - a) / 15, 12.44, Z + .1, .035, .035, .74, TRIM) for k in range(15)]; q.done()
    [bx(f"Porch_Step_{i}", -3.0, -1.1, 12.6 + .32 * i, 12.94 + .32 * i, -.3, Z - .26 - .18 * i, TRIM) for i in range(4)]
    MESH = (0.84, 0.84, 0.78, .34); bx("Patio_Mesh_N", .0, 1.2, 12.42, 12.43, Z, Z + 2.34, MESH); bx("Patio_Mesh_E", 1.24, 1.25, 9.9, 12.44, Z, Z + 2.34, MESH); bx("Patio_Mesh_W", -.96, -.95, 10.9, 12.44, Z, Z + 2.34, MESH); bx("Patio_Mesh_N2", -.95, .0, 12.42, 12.43, Z, Z + 2.34, MESH); [rod(f"Patio_Mesh_Batten_{i}", (x, y, Z), (x, y, Z + 2.4), .018, TRIM) for i, (x, y) in enumerate(((.1, 12.43), (1.24, 11.2), (-.955, 10.9)))]
    for i in range(11):
        x, y = -.65 + .42 * (i % 4), 10.35 + .55 * (i // 4) + .1 * (i % 2); make_lathe(f"Pot_{i}", (x, y, Z - .08), [(0, 0), (.10, 0), (.15, .20), (.165, .20), (.165, .24), (.14, .24), (.13, .19), (0, .19)], (0.66, 0.36, 0.24, 1), segments=14); make_cyl(f"Pot_{i}_Earth", (x, y, Z + .115), .13, .02, (0.26, 0.18, 0.13, 1), segments=12); (rod(f"Pot_{i}_Sprout", (x, y, Z + .12), (x + .02, y, Z + .22), .007, (0.36, 0.52, 0.24, 1)) if i % 3 else None)
    make_rot_box("Trowel", (-.1, 11.9, Z - .06), (.24, .06, .02), STEEL, yaw=.5); make_lathe("WateringCan", (.85, 12.0, Z - .08), [(0, 0), (.12, 0), (.12, .20), (.08, .24), (0, .24)], (0.36, 0.52, 0.44, 1), segments=14); rod("WateringCan_Spout", (.75, 12.0, Z + .0), (.52, 12.0, Z + .22), .022, (0.36, 0.52, 0.44, 1))
    # Maine's paints and brushes, left on the porch under the windows
    [make_cyl(f"PaintCan_{i}", (x, y, Z + .04), .12, .24, (0.60, 0.60, 0.60, 1), segments=16) for i, (x, y) in enumerate(((-5.0, 10.35), (-4.65, 10.5), (-6.4, 10.3)))]; [make_cyl(f"PaintCan_{i}_Paint", (x, y, Z + .163), .108, .012, YEL, segments=16) for i, (x, y) in enumerate(((-5.0, 10.35), (-4.65, 10.5), (-6.4, 10.3)))]; make_rot_box("PaintBrush", (-4.82, 10.72, Z - .055), (.30, .05, .03), (0.60, 0.40, 0.22, 1), yaw=.6); make_rot_box("PaintBrush_Hair", (-4.66, 10.83, Z - .055), (.09, .08, .025), YEL, yaw=.6)
    # the steps down to the sand from the sand door; the fence he came to paint
    bx("Sand_Landing", 9.22, 10.4, 5.2, 6.6, Z - .22, Z - .08, (0.60, 0.54, 0.44, 1)); [bx(f"Sand_Step_{i}", 10.4 + .30 * i, 10.72 + .30 * i, 5.25, 6.55, -.2, Z - .26 - .18 * i, (0.60, 0.54, 0.44, 1)) for i in range(4)]; [rod(f"Sand_StepRail_{k}", (10.3, y, Z + .85), (11.5, y, .75), .03, TRIM, 8) for k, y in enumerate((5.22, 6.58))]; [rod(f"Sand_StepPost_{i}", (x, y, -.1), (x, y, zz), .035, TRIM, 8) for i, (x, y, zz) in enumerate(((10.3, 5.22, Z + .87), (10.3, 6.58, Z + .87), (11.5, 5.22, .77), (11.5, 6.58, .77)))]
    q = Batch("Dune_Fence"); [q.box(12.6 + .19 * i, 9.0 + 1.6 * math.sin(i * .05) + .04 * i, -.15, .09, .025, 1.05 + .10 * math.sin(i * 1.7), shade((0.74, 0.66, 0.50, 1), .85 + .1 * (i % 3)), pitch=.05 * math.sin(i * 1.3)) for i in range(70)]; [q.box(12.6 + .19 * 35, 10.4, z, .1, .02, .05, WOOD) for z in (.3,)]; q.done(); [make_tube(f"Dune_Fence_Wire_{k}", [(12.6 + .19 * i, 8.98 + 1.6 * math.sin(i * .05) + .04 * i, .25 + .45 * k) for i in range(0, 70, 5)], .012, (0.40, 0.36, 0.32, 1), segments=4) for k in (0, 1)]
    for i in range(60): x, y = rnd.uniform(-30, 34), rnd.uniform(14.5, 24); grass(f"DuneGrass_{i}", x, y, hz(x, y), rnd.uniform(.4, .8), .35, shade((0.52, 0.56, 0.32, 1), rnd.uniform(.8, 1.2)), 10, i)
    # the front: siding, gables, the path, the gate that comes up to the boy's shoulders, peeling yellow
    b = Batch("Front_Boards")
    for i in range(20):
        z = Z - .1 + .19 * i
        for a, e in (((-7.22, -5.6), (-3.8, -2.0), (-.3, 9.22)) if Z + .5 < z < Z + 2.55 else ((-7.22, -2.0), (-.3, 9.22)) if z < Z + 2.4 else ((-7.22, 9.22),)): b.box((a + e) / 2, -.24, z, e - a, .04 + .015 * (i % 2), .185, shade(SIDE, .94 + .06 * (i % 2)))
    b.done(); bx("Upper", -7.8, 9.3, -.2, 9.8, Z + H + .12, Z + H + 2.6, SIDE); loft("Upper_Roof", [[(x, -1.0, Z + H + 2.4), (x, 4.8, Z + H + 6.4), (x, 10.6, Z + H + 2.4), (x, 10.6, Z + H + 2.6), (x, 4.8, Z + H + 6.7), (x, -1.0, Z + H + 2.6)] for x in (-8.3, 9.8)], (0.36, 0.30, 0.26, 1)); make_cyl("Turret", (-5.6, .3, Z + H + 1.6), 2.0, 3.2, SIDE, segments=10); make_taper_cyl("Turret_Roof", (-5.6, .3, Z + H + 4.8), 2.4, .1, 3.2, (0.36, 0.30, 0.26, 1), segments=10); [bx(f"Upper_Win_{i}", x - .5, x + .5, -.28, -.18, Z + H + .7, Z + H + 2.1, (0.28, 0.36, 0.42, 1)) for i, x in enumerate((-.8, 2.6, 6.2))]; [bx(f"Upper_WinCase_{i}{k}", x + k * .57 - .07, x + k * .57 + .07, -.32, -.2, Z + H + .6, Z + H + 2.25, TRIM) for i, x in enumerate((-.8, 2.6, 6.2)) for k in (-1, 1)]
    bx("Stoop", -2.2, -.1, -1.5, -.22, -.2, Z - .02, (0.60, 0.54, 0.44, 1)); [bx(f"Stoop_Step_{i}", -2.0, -.3, -1.5 - .32 * (i + 1), -1.5 - .32 * i, -.2, Z - .22 - .2 * i, (0.60, 0.54, 0.44, 1)) for i in range(4)]; bx("Path", -1.9, -.4, -11, -2.6, -.1, .015, (0.70, 0.64, 0.54, 1)); q = Batch("Yellow_Fence"); Yb = shade(YEL, .92)
    for x0, x1, y in ((-8.5, -2.05, -7.5), (-.25, 9.5, -7.5)):
        n = int((x1 - x0) / .15); [q.box(x0 + .15 * i + .07, y, .04, .095, .03, .92 + .04 * (i % 2), Yb if (i * 7) % 5 else (0.62, 0.54, 0.40, 1)) for i in range(n)]; [q.box((x0 + x1) / 2, y + .04, z, x1 - x0, .04, .08, Yb) for z in (.22, .72)]
    for k, x in enumerate((-2.0, -.3)): q.box(x, -7.5, 0, .14, .14, 1.22, Yb); q.box(x, -7.5, 1.22, .20, .20, .05, Yb)
    for s in (-1, 1):                                        # the pair of gates, one standing open
        a = 0 if s < 0 else 1.1; ox = -1.93 if s < 0 else -.37; [q.box(ox + -s * (.10 + .12 * i) * math.cos(a), -7.5 + (.10 + .12 * i) * math.sin(a), .08, .09, .03, .98 + .10 * math.sin(i / 5 * math.pi), Yb if i != 3 else (0.62, 0.54, 0.40, 1), yaw=-s * a) for i in range(6)]; [q.box(ox - s * .40 * math.cos(a), -7.5 + .40 * math.sin(a) + .03, z, .76, .035, .08, Yb, yaw=-s * a) for z in (.24, .78)]
    q.done(); [ball(f"Chips_{i}", -1.2 + .8 * math.sin(i * 2.1), -7.2 + .5 * math.cos(i * 1.7), .02, .03, YEL, squash=.3) for i in range(12)]
    bx("Street", -80, 80, -19, -12, -.3, .0, (0.36, 0.35, 0.34, 1)); bx("Sidewalk", -80, 80, -12, -10.2, -.3, .10, (0.66, 0.62, 0.56, 1)); [palm(f"Palm_{i}", x, y, 0, h, seed=i) for i, (x, y, h) in enumerate(((3.4, 13.8, 9.5), (9.9, 12.6, 10.5), (-10.5, 13, 9), (12, -8.8, 11), (-11, -9, 10.5), (24, 15, 10), (-24, 14.5, 11)))]
    for i, (x, w, h, c) in enumerate(((19, 9, 6.5, (0.70, 0.52, 0.46, 1)), (31, 10, 5.5, (0.56, 0.62, 0.62, 1)), (-18, 9, 7, (0.72, 0.66, 0.50, 1)), (-31, 11, 5, (0.62, 0.56, 0.60, 1)))): bx(f"Neighbour_{i}", x - w / 2, x + w / 2, 0, 9, 0, h, c); loft(f"Neighbour_{i}_Roof", [[(q_, -.6, h - .1), (q_, 4.5, h + 2.6), (q_, 9.6, h - .1)] for q_ in (x - w / 2 - .4, x + w / 2 + .4)], (0.38, 0.32, 0.30, 1)); [bx(f"Neighbour_{i}_Win_{j}", x - 2.6 + 2.2 * j, x - 1.4 + 2.2 * j, 8.95, 9.06, 1.4, 2.9, (0.26, 0.34, 0.40, 1)) for j in range(3)]
    X, Y = 21, 40; zz = hz(21, 40); bx("Guard_Hut", X - 1.3, X + 1.3, Y - 1.2, Y + 1.2, zz + 2.2, zz + 4.3, (0.56, 0.70, 0.74, 1)); bx("Guard_Roof", X - 1.7, X + 1.7, Y - 1.6, Y + 1.6, zz + 4.3, zz + 4.45, TRIM); [beam(f"Guard_Leg_{a}{b_}", (X + a * 1.4, Y + b_ * 1.3, zz - .3), (X + a * 1.1, Y + b_ * 1.0, zz + 2.2), .14, .14, TRIM) for a in (-1, 1) for b_ in (-1, 1)]; beam("Guard_Ramp", (X, Y - 5.4, zz + .1), (X, Y - 1.2, zz + 2.2), .9, .10, TRIM)
    for i in range(8): make_blob(f"Point_{i}", (-190 + 26 * i, 330 - 22 * i, -4), 40 - 3.5 * i, (0.44, 0.44, 0.42, 1), noise=.14, seed=i, squash=.62, rings=6, segments=11)


def main():
    clear_scene(); shell(); doors(); big_room(); toy_room(); kitchen(); outside(); out("beach_daycare", gamma=.8)


if __name__ == "__main__": main()
