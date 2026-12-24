"""The casting house, its floor and its pit — vol 8, chapters 12 to 20, draft 1 (2026-12-24).

A plain staging set, painted over from many angles; two plans use it (the floor, the pit).
Built from:
  vol8_ch12_shift_change 30, 31  "The furnaces stood in a row down the length of the shed,
                             five of them, numbered in white paint gone the color of milk
                             teeth. Above them the ladle rails ran off into the dark of the
                             roof. The roof leaked at the north end, and the water came down
                             in a fine thread"; 126 it "had worn a dish in the floor plate
                             the size of a coin"
  same 33                    a dial at each furnace; the log "hung by its string from a hook
                             at number five"
  same 46                    the pit "below the floor at the south end, past number five … A
                             long rectangle sunk in the ground, ten feet down, with iron
                             ladders at each corner"; 58 marks scratched on its wall with a
                             nail; vol8_ch12_b 43 "the cold brick" of it
  same 63, 67                the steps of number two
  vol8_ch16_ilse_b 22, 37, 38  "the great doors at the end of the casting house"; "At the
                             south end, past the pit, the wall … was brick, old brick,
                             black"; the crack "from the floor to about the height of a
                             child's head"
  vol8_ch17_pour_b 66, 77, 85  the charging door; "the big ladle on the rail"; the wheel; the
                             runner and the first mold
  vol8_ch20_count 140        "there were no windows in the casting house"
Laid out after vol8_casting_house_floor.jpg (number 1 near on the left, 5 far, a door on the
river at the end) and vol8_casting_house_pit.jpg (the pit, its rail, the open end). The
paintings light every hearth and give the shed windows; the text has dead iron (until number
two is lit once) and no windows, and the set follows the text. The gray men are not built.

Shed x -9..9, y 0 (south) .. 46 (north), eaves at 9 m. Furnaces along the east side, 1 at
the north. Pit x -3.4..3.4, y 5..17, 3.05 m deep. The great doors stand open in the south
wall; the small door is in the west wall, across from number five.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_cyl, make_rot_box, make_tube, make_lathe, make_taper_cyl, make_prism, make_soft_box
from _props.stage_kit import *
from _props.stage_kit_b import loft, placed, plate, wheel, rubble, fir
from _props.stage_kit_c8 import *

BRICK, IR, RUSTY, PLATE, WHITEP = (0.33, 0.25, 0.22, 1), (0.31, 0.30, 0.31, 1), (0.42, 0.29, 0.22, 1), (0.40, 0.38, 0.37, 1), (0.84, 0.80, 0.66, 1)
X, D, H = 9.0, 46.0, 9.0
P0, P1, PX, PZ = 5.0, 17.0, 3.4, -3.05
FY = [41.0, 35.6, 30.2, 24.8, 19.6]
DIGIT = {1: [[(-.10, .24), (0, .34), (0, -.34)], [(-.13, -.34), (.13, -.34)]], 2: [[(-.17, .20), (-.08, .33), (.09, .33), (.17, .18), (.12, .02), (-.18, -.34), (.19, -.34)]], 3: [[(-.16, .27), (0, .34), (.14, .24), (.12, .06), (-.03, .01), (.14, -.08), (.15, -.26), (0, -.35), (-.17, -.26)]], 4: [[(.08, -.34), (.08, .34), (-.19, -.12), (.19, -.12)]], 5: [[(.16, .33), (-.13, .33), (-.15, .04), (.03, .09), (.17, -.05), (.14, -.26), (-.01, -.35), (-.17, -.26)]]}


def furnace(n, y):
    """one dead furnace: its belly, throat, dial, steps, stack; it faces west"""
    N = f"Furnace{n}"; fx = 4.6; b = Batch(N); w = 1.9
    slab(b, fx, X, y - w, y + w, 0, .55, shade(IR, .8)); slab(b, fx + .15, X, y - w + .12, y + w - .12, .55, 4.3, IR); slab(b, fx + .05, X, y - w + .02, y + w - .02, 4.3, 4.62, shade(IR, .85)); slab(b, fx + .9, X - .3, y - 1.3, y + 1.3, 4.62, 6.0, shade(IR, .93))
    for z in (.95, 3.05): slab(b, fx + .08, X, y - w + .05, y + w - .05, z, z + .16, shade(IR, .78))
    for s in (-1, 1): slab(b, fx + .06, fx + .2, y + s * (w - .28), y + s * (w - .06), .55, 4.3, shade(IR, .78))
    for z in (.62, 1.03, 3.13, 4.46):                                                    # rivets, every one
        for k in range(11): slab(b, fx + .0, fx + .09, y - w + .25 + .34 * k - .025, y - w + .25 + .34 * k + .025, z - .025, z + .025, shade(IR, 1.2))
    b.done(); make_cyl(f"{N}_Dome", (6.9, y, 5.2), 1.15, 2.4, shade(IR, 1.05), axis="Y", segments=18); make_taper_cyl(f"{N}_Stack", (7.2, y, 9.4), .85, .60, 7.4, shade(RUSTY, .85), segments=16); make_cyl(f"{N}_Collar", (7.2, y, 7.2), .92, .22, IR, segments=16)
    # the throat: an arch, black inside, its charging door hung to the side
    A = arch_pts(y, 1.75, 2.45, 1.5, False, 6); h = Batch(f"{N}_Throat")
    for (u0, z0), (u1, z1) in zip(A, A[1:]): hexa(h, [(fx - .02, u0, z0), (fx - .02, u1, z1), (fx - .02, y + (u1 - y) * 1.32, 1.75 + (z1 - 1.75) * 1.40), (fx - .02, y + (u0 - y) * 1.32, 1.75 + (z0 - 1.75) * 1.40)], [(fx + .25, u0, z0), (fx + .25, u1, z1), (fx + .25, y + (u1 - y) * 1.32, 1.75 + (z1 - 1.75) * 1.40), (fx + .25, y + (u0 - y) * 1.32, 1.75 + (z0 - 1.75) * 1.40)], BRICK)
    for s in (-1, 1): slab(h, fx - .02, fx + .25, min(y + s * .75, y + s * .99), max(y + s * .75, y + s * .99), .85, 1.75, BRICK)
    slab(h, fx - .10, fx + .3, y - 1.05, y + 1.05, .72, .87, shade(IR, 1.1)); h.done()
    make_prism(f"{N}_Black", (fx + .135, y, 0), [(u - y, z) for u, z in ([(y - .75, .86)] + A + [(y + .75, .86)])][::-1], .06, (0.05, 0.05, 0.06, 1), axis="X"); bx(f"{N}_CharDoor", fx - .10, fx - .02, y + 1.12, y + 1.78, .95, 2.05, shade(RUSTY, .9)); [bx(f"{N}_CharBar_{k}", fx - .13, fx - .10, y + 1.08, y + 1.82, z, z + .07, IR) for k, z in enumerate((1.15, 1.78))]
    # the number, the dial at reading height, the bail rail
    for i, st in enumerate(DIGIT[n]): make_tube(f"{N}_Number_{i}", [(fx + .10, y - u * 1.15, 3.72 + v * 1.15) for u, v in st], .05, WHITEP, segments=6)
    make_cyl(f"{N}_Dial_Pipe", (fx + .02, y - 1.35, 1.55), .035, .5, BRASS, axis="X", segments=8); make_cyl(f"{N}_Dial", (fx - .16, y - 1.35, 1.55), .15, .10, BRASS, axis="X", segments=22); make_cyl(f"{N}_Dial_Face", (fx - .215, y - 1.35, 1.55), .125, .015, (0.90, 0.88, 0.80, 1), axis="X", segments=22); rod(f"{N}_Dial_Needle", (fx - .228, y - 1.35, 1.55), (fx - .228, y - 1.29, 1.47), .006, (0.1, 0.1, 0.1, 1), 5)
    for k in range(3): bx(f"{N}_Step_{k}", fx - 1.05 + .33 * k, fx, y - .85, y + .85, .20 * k, .20 * (k + 1), shade(PLATE, 1.0 + .06 * k))
    for s in (-1, 1): rod(f"{N}_StepRail_{s:+d}", (fx - 1.0, y + s * .92, .95), (fx - .02, y + s * .92, 1.35), .025, IR); rod(f"{N}_StepPost_{s:+d}", (fx - 1.0, y + s * .92, 0), (fx - 1.0, y + s * .92, .95), .025, IR)


def ladle(name, x, y, z, rail_z):
    """the big ladle on its rail: bucket, lip, bail, wheel, trolley"""
    make_lathe(f"{name}_Bucket", (x, y, z), [(0, 0), (.62, 0), (.70, .06), (.86, 1.25), (.92, 1.27), (.92, 1.36), (.78, 1.36), (.60, .12), (0, .12)], RUSTY, segments=22); [make_cyl(f"{name}_Band_{k}", (x, y, z + q), r, .10, shade(IR, .9), segments=22) for k, (q, r) in enumerate(((.35, .765), (.95, .855)))]
    make_tube(f"{name}_Bail", [(x, y - 1.0, z + .85), (x, y - 1.0, z + 1.9), (x, y - .35, z + 2.35), (x, y + .35, z + 2.35), (x, y + 1.0, z + 1.9), (x, y + 1.0, z + .85)], .06, IR, segments=8); rod(f"{name}_Trunnion", (x, y - 1.08, z + .85), (x, y + 1.08, z + .85), .07, IR, 8)
    make_tube(f"{name}_Wheel", [(x + .42 * math.cos(math.tau * k / 20), y - 1.16, z + .85 + .42 * math.sin(math.tau * k / 20)) for k in range(21)], .030, shade(IR, 1.3), segments=6); [rod(f"{name}_WheelSpoke_{k}", (x, y - 1.16, z + .85), (x + .42 * math.cos(k * 1.047), y - 1.16, z + .85 + .42 * math.sin(k * 1.047)), .018, IR) for k in range(6)]
    for s in (-1, 1): chain(f"{name}_Chain_{s:+d}", (x, y + s * .12, z + 2.35), (x, y + s * .12, rail_z - .2), IR, .22, .024)
    bx(f"{name}_Trolley", x - .75, x + .75, y - .35, y + .35, rail_z - .05, rail_z + .28, RUSTY); [make_cyl(f"{name}_TrolleyWheel_{a}{c}", (x + a * .7, y + c * .25, rail_z + .42), .16, .10, IR, axis="X", segments=12) for a in (-1, 1) for c in (-1, 1)]


def main():
    clear_scene(); rnd = random.Random(12)
    # the floor of iron plates round the pit
    for n, a in (("N", (-X, X, P1, D)), ("S", (-X, X, 0, P0)), ("W", (-X, -PX, P0, P1)), ("E", (PX, X, P0, P1))): bx(f"Floor_{n}", *a, -.30, 0, PLATE)
    f = Batch("FloorPlates")
    for i in range(12):
        for j in range(31):
            x0, y0 = -X + 1.5 * i, 1.5 * j; x1, y1 = x0 + 1.5, min(D, y0 + 1.5)
            if x1 > -PX + .01 and x0 < PX - .01 and y1 > P0 + .01 and y0 < P1 - .01: continue
            slab(f, x0 + .015, x1 - .015, y0 + .015, y1 - .015, 0, .012, shade(PLATE, rnd.uniform(.86, 1.12)))
    f.done(); make_cyl("LeakDish", (-2.4, 42.6, .013), .06, .006, (0.16, 0.17, 0.19, 1), segments=14); make_cyl("LeakWet", (-2.4, 42.6, .0125), .50, .004, shade(PLATE, .6), segments=20); rod("LeakThread", (-2.4, 42.6, .02), (-2.4, 42.6, 11.1), .012, (0.76, 0.82, 0.88, 1), 5)
    # the pit: brick walls, a ladder at each corner, the scratched marks, two rails, the molds by the south wall
    K = shade(BRICK, 1.35); bx("Pit_Floor", -PX - .4, PX + .4, P0 - .4, P1 + .4, PZ - .2, PZ, (0.36, 0.34, 0.33, 1)); wall("Pit_Wall_N", "N", -PX, PX, P0, P1, -PZ - .30, K, t=.4, z=PZ); wall("Pit_Wall_S", "S", -PX, PX, P0, P1, -PZ - .30, K, t=.4, z=PZ); wall("Pit_Wall_W", "W", -PX, PX, P0, P1, -PZ - .30, K, t=.4, z=PZ); wall("Pit_Wall_E", "E", -PX, PX, P0, P1, -PZ - .30, K, t=.4, z=PZ)
    for s, at, a, e in (("N", P1, -PX, PX), ("S", P0, -PX, PX), ("W", -PX, P0, P1), ("E", PX, P0, P1)): bricks(f"Pit_Bricks_{s}", s, at, a, e, PZ, -.02, K, w=.44, h=.17, d=.012, seed=ord(s)); flat(f"Pit_Curb_{s}", s, at, a, e, -.32, .0, -.14, .05, shade(IR, 1.1))
    for sx in (-1, 1):
        for nm, y, q in (("N", P1, -1), ("S", P0, 1)):
            lx = sx * (PX - .55); [rod(f"Ladder_{nm}{sx:+d}_Stile{k:+d}", (lx + k * .22, y + q * .14, PZ), (lx + k * .22, y + q * .14, .95), .026, IR, 7) for k in (-1, 1)]; [rod(f"Ladder_{nm}{sx:+d}_Rung{k}", (lx - .22, y + q * .14, PZ + .25 + .29 * k), (lx + .22, y + q * .14, PZ + .25 + .29 * k), .018, IR) for k in range(11)]; [rod(f"Ladder_{nm}{sx:+d}_Hook{k:+d}", (lx + k * .22, y + q * .14, .95), (lx + k * .22, y - q * .25, .95), .022, IR) for k in (-1, 1)]
    m = Batch("Pit_NailMarks"); [m.box(-PX + .014, 14.6 - .115 * i, PZ + 1.40 + .012 * math.sin(i * 1.7), .008, .014, .10 + .04 * (i % 5 == 0), (0.72, 0.68, 0.62, 1)) for i in range(26)]; [m.box(-PX + .014, 14.6 - .09 * i, PZ + 1.16, .008, .012, .06, (0.72, 0.68, 0.62, 1)) for i in range(14)]; m.done()
    for s in (-1, 1): [bx(f"Pit_Rail_{s:+d}{k}", s * 2.15 + k * .30 - .03, s * 2.15 + k * .30 + .03, P0 + .1, P1 - .1, PZ, PZ + .09, IR) for k in (-1, 1)]; [bx(f"Pit_Tie_{s:+d}{i}", s * 2.15 - .45, s * 2.15 + .45, P0 + .4 + .85 * i - .07, P0 + .4 + .85 * i + .07, PZ, PZ + .04, (0.30, 0.24, 0.20, 1)) for i in range(14)]
    for i in range(3): crate(f"Mold_{i}", -.95 + .95 * i, P0 + .62, PZ, .78, .85, .62 if i != 1 else .80, (0.40, 0.33, 0.27, 1), 0, 2)
    b = Batch("Runner"); slab(b, -.30, .30, P1 + .32, P1 + 3.6, .012, .10, shade(BRICK, 1.5)); [slab(b, s * .30, s * .44, P1 - .5, P1 + 3.6, .012, .30, shade(BRICK, 1.3)) for s in (-1, 1)]; slab(b, -.30, .30, P1 - .5, P1 + .32, .06, .12, shade(BRICK, 1.5)); b.done()          # the runner to the lip, open at the north side
    rail("PitRail_W", [(-PX - .35, P1 + .2), (-PX - .35, P0 - .35)], 1.02, IR, .028, 2.0); rail("PitRail_E", [(PX + .35, P1 + .2), (PX + .35, P0 - .35)], 1.02, IR, .028, 2.0); rail("PitRail_S", [(-PX - .35, P0 - .35), (PX + .35, P0 - .35)], 1.02, IR, .028, 1.8)
    # the walls: brick, no windows; the crack; the great doors open; the small door
    gd = (1.4, 0, 5.4, 5.6); wall("Wall_S", "S", -X, X, 0, D, H, BRICK, [gd], t=.45); wall("Wall_N", "N", -X, X, 0, D, H, BRICK, t=.45); wall("Wall_E", "E", -X, X, 0, D, H, BRICK, t=.45); wall("Wall_W", "W", -X, X, 0, D, H, BRICK, [(21.5, 0, 2.1, 1.0)], t=.45)
    bricks("Bricks_S", "S", 0, -X, X, 0, 4.2, shade(BRICK, 1.12), [gd, (-6.2, 0, 1.24, .10)], w=.36, h=.125, seed=1); bricks("Bricks_W", "W", -X, 0, 24, 0, 2.6, shade(BRICK, 1.12), [(21.5, 0, 2.2, 1.2)], w=.5, h=.17, seed=2); bricks("Bricks_N", "N", D, -X, X, 0, 5.0, shade(BRICK, 1.12), w=.5, h=.17, seed=3)
    make_prism("Crack", (-6.2, .018, 0), [(-.065, 0), (.070, 0), (.045, .36), (.085, .62), (.025, .98), (.014, 1.24), (-.016, 1.10), (-.045, .74), (-.005, .50), (-.070, .22)], .02, (0.03, 0.03, 0.04, 1), axis="Y")
    [bx(f"Eave_{s:+d}", s * X, s * (X + .45), -.45, D + .45, H, H + .50, BRICK) for s in (-1, 1)]; [bx(f"GableFoot_{i}", -X, X, a, a + .45, H, H + .36, BRICK) for i, a in enumerate((-.45, D))]
    make_prism("Gable_S", (0, -.22, H + .34), [(-X - .4, 0), (X + .4, 0), (0, 4.3)], .45, BRICK, axis="Y"); make_prism("Gable_N", (0, D + .22, H + .34), [(-X - .4, 0), (X + .4, 0), (0, 4.3)], .45, BRICK, axis="Y")
    W = (0.38, 0.31, 0.26, 1)
    for s in (-1, 1):                                                                     # the leaves folded back outside
        e = 1.4 + s * 2.8; bx(f"GreatDoor_{s:+d}", min(e, e + s * .12), max(e, e + s * .12), -3.2, -.45, .05, 5.3, W); [bx(f"GreatDoor_{s:+d}_Bar{k}", min(e - s * .04, e), max(e - s * .04, e), -3.15, -.5, z, z + .22, shade(W, .7)) for k, z in enumerate((.6, 2.6, 4.6))]
    bx("GreatDoor_Lintel", -1.6, 4.4, -.5, .06, 5.4, 5.75, IR); [bx(f"GreatDoor_Post_{s:+d}", 1.4 + s * 2.8 - .10, 1.4 + s * 2.8 + .10, -.48, .06, 0, 5.4, IR) for s in (-1, 1)]
    door("SmallDoor", "W", -X, 21.5, W, w=1.0, h=2.1, frame=IR, t=.45, panels=False, knob=IR); [flat(f"SmallDoor_Bar_{k}", "W", -X, 21.05, 21.95, -.05, -.02, z, z + .12, IR) for k, z in enumerate((.4, 1.65))]
    # columns, trusses, roof, the ladle rails off into the dark
    for i in range(9):
        y = 1.6 + 5.35 * i
        for s in (-1, 1):
            x = s * (X - .30)
            if s > 0 and any(abs(y - q) < 2.1 for q in FY): x = X - .15
            bx(f"Column_{i}{s:+d}", x - .15, x + .15, y - .17, y + .17, 0, H, RUSTY); bx(f"Column_{i}{s:+d}_Web", x - .20, x + .20, y - .05, y + .05, 0, H, shade(RUSTY, .8)); bx(f"Column_{i}{s:+d}_Foot", x - .32, x + .32, y - .34, y + .34, 0, .16, IR)
        bx(f"Truss_{i}_Tie", -X, X, y - .10, y + .10, H - .02, H + .24, RUSTY)
        for s in (-1, 1): beam(f"Truss_{i}_Rafter{s:+d}", (s * X, y, H + .2), (0, y, H + 4.1), .18, .24, RUSTY); [beam(f"Truss_{i}_Web{s:+d}{k}", (s * u, y, H + .1), (s * v, y, H + 4.1 * (1 - v / X)), .10, .12, shade(RUSTY, .85)) for k, (u, v) in enumerate(((6.4, 7.0), (6.4, 4.2), (3.2, 4.2), (3.2, .3)))]
        for s in (-1, 1): beam(f"Truss_{i}_Knee{s:+d}", (s * (X - .3), y, H - 1.5), (s * (X - 1.8), y, H), .12, .16, RUSTY)
    slopes("Roof", -X - .4, X + .4, -.4, D + .4, H + .30, 4.25, (0.24, 0.23, 0.25, 1), .14); [beam(f"Purlin_{s:+d}{k}", (s * X * (1 - q), 0, H + .28 + 4.2 * q), (s * X * (1 - q), D, H + .28 + 4.2 * q), .10, .12, shade(RUSTY, .7)) for s in (-1, 1) for k, q in enumerate((.2, .45, .7, .95))]
    RZ = 7.35
    for x in (-1.35, 1.35):
        bx(f"LadleRail_{x:+.1f}", x - .13, x + .13, .3, D - .3, RZ + .22, RZ + .30, IR); bx(f"LadleRail_{x:+.1f}_Web", x - .035, x + .035, .3, D - .3, RZ - .18, RZ + .22, IR); bx(f"LadleRail_{x:+.1f}_Foot", x - .13, x + .13, .3, D - .3, RZ - .24, RZ - .18, IR)
        [rod(f"LadleRail_{x:+.1f}_Hang{i}", (x, 1.6 + 5.35 * i, RZ + .28), (x, 1.6 + 5.35 * i, H + .1), .045, IR, 6) for i in range(9)]
    ladle("Ladle", 0, 19.4, 2.3, RZ); ladle("LadleSmall", 0, 36.5, 4.3, RZ)
    for i, (x, y, z) in enumerate(((-1.35, 13.0, 2.6), (1.35, 7.0, 1.7), (-1.35, 28.0, 2.0), (-1.35, 33.4, 3.0))): chain(f"HangChain_{i}", (x, y, z), (x, y, RZ - .2), IR, .22, .022); make_tube(f"HangHook_{i}", [(x, y, z), (x, y, z - .12), (x + .10, y, z - .24), (x, y, z - .34), (x - .11, y, z - .24)], .026, IR, segments=6)
    for n, y in zip((1, 2, 3, 4, 5), FY): furnace(n, y)
    # the log on its string at number five, the pencil with it
    hy = FY[4] - 1.72; make_tube("Log_Hook", [(4.72, hy, 2.05), (4.42, hy, 2.05), (4.38, hy, 1.99), (4.42, hy, 1.94)], .016, IR, segments=6); rod("Log_String", (4.42, hy, 1.96), (4.42, hy, 1.60), .007, (0.78, 0.72, 0.58, 1), 5); bx("Log_Cover", 4.34, 4.50, hy - .13, hy + .13, 1.22, 1.60, (0.34, 0.24, 0.18, 1)); bx("Log_Pages", 4.36, 4.48, hy - .135, hy + .12, 1.235, 1.585, (0.80, 0.74, 0.60, 1)); rod("Log_PencilString", (4.42, hy - .05, 1.60), (4.36, hy - .16, 1.22), .004, (0.78, 0.72, 0.58, 1), 4); rod("Log_Pencil", (4.36, hy - .16, 1.22), (4.36, hy - .16, 1.08), .008, (0.74, 0.58, 0.24, 1), 6)
    # what stands about: ingots, a skip on its rails, shovels, a bench with a coat above it
    for i, (x, y, n) in enumerate(((-7.6, 9.5, 5), (-7.5, 13.2, 4), (6.9, 2.2, 5), (6.6, 12.6, 4), (-7.7, 30.5, 4))):
        b = Batch(f"Ingots_{i}"); [b.box(x - .55 + .56 * (k % 3) + .10 * (j % 2), y - .55 + .62 * (k // 3) + .06 * j, .012 + .27 * j, .50, .54, .26, shade((0.40, 0.38, 0.38, 1), rnd.uniform(.75, 1.15)), yaw=rnd.uniform(-.08, .08)) for j in range(n) for k in range(6) if j < n - 1 or k % 2]; b.done()
    for k in (-1, 1): bx(f"TramRail_{k:+d}", -5.6 + k * .35 - .03, -5.6 + k * .35 + .03, .5, D - 1, .012, .07, IR)
    [bx(f"TramTie_{i}", -6.15, -5.05, .8 + 1.1 * i, 1.0 + 1.1 * i, .012, .03, (0.32, 0.26, 0.21, 1)) for i in range(40)]
    def skip():
        loft("Skip_Body", [[(-.55, -.95, .45), (.55, -.95, .45), (.55, .95, .45), (-.55, .95, .45)], [(-.72, -1.15, 1.15), (.72, -1.15, 1.15), (.72, 1.15, 1.15), (-.72, 1.15, 1.15)]], RUSTY); bx("Skip_Load", -.62, .62, -1.0, 1.0, 1.12, 1.20, (0.16, 0.15, 0.15, 1)); [wheel(f"Skip_Wheel_{a}{c}", a * .36, c * .6, .28, .22, .09, IR) for a in (-1, 1) for c in (-1, 1)]; bx("Skip_Frame", -.42, .42, -1.0, 1.0, .36, .46, IR)
    placed(skip, (-5.6, 26.3, 0)); placed(lambda: rubble("Coke", 0, 0, .9, .5, [(0.17, 0.16, 0.17, 1), (0.22, 0.20, 0.20, 1)], n=26, size=.16), (-7.4, 25.6, 0))
    bx("Bench_Top", -8.7, -8.0, 39.5, 42.9, .82, .90, (0.44, 0.33, 0.24, 1)); [bx(f"Bench_Leg_{i}", x - .05, x + .05, y - .05, y + .05, 0, .82, (0.36, 0.27, 0.20, 1)) for i, (x, y) in enumerate(((-8.1, 39.6), (-8.1, 42.8), (-8.6, 39.6), (-8.6, 42.8), (-8.1, 41.2)))]; mug("Bench_Mug", -8.2, 41.9, .90); crate("Bench_Box", -8.35, 40.4, 0, .6, .5, .42, (0.42, 0.32, 0.23, 1)); coat("OldCoat", -X + .02, 43.5, 1.95, math.pi / 2, (0.32, 0.27, 0.20, 1), 1.05)
    for k in range(4): y = 32.9 - .30 * k; rod(f"Shovel_{k}", (4.35, y, .1), (4.72, y + .05, 1.55), .018, (0.46, 0.35, 0.24, 1)); make_rot_box(f"Shovel_{k}_Blade", (4.30, y, .16), (.03, .24, .32), IR, pitch=.24)
    for i in range(5): pendant(f"DeadShade_{i}", -3.2, 4.3 + 10.7 * i, 6.3, H + .1, shade(IR, 1.1), .26, (0.56, 0.54, 0.48, 1))
    # outside the great doors: the yard, dead cranes, slag, the gate far off, the river and the church on its hill
    bx("Yard", -60, 60, -64, 0, -.4, -.06, (0.30, 0.28, 0.27, 1)); bx("River", -160, 160, -130, -64, -3, -2.2, (0.30, 0.25, 0.22, 1)); bx("FarBank", -160, 160, -220, -130, -3, -1.0, (0.20, 0.22, 0.20, 1))
    def crane():
        [beam(f"DeadCrane_Leg_{a}{c}", (a * 2.6, c * 1.6, 0), (a * 1.0, c * .9, 11), .28, .28, RUSTY) for a in (-1, 1) for c in (-1, 1)]; bx("DeadCrane_Cab", -1.5, 1.5, -1.3, 1.3, 11, 13, shade(RUSTY, .8)); beam("DeadCrane_Jib", (0, 0, 12.6), (11, 2, 18), .5, .6, RUSTY); beam("DeadCrane_Tail", (0, 0, 12.6), (-5, -1, 13.4), .5, .8, RUSTY); rod("DeadCrane_Line", (10.8, 2, 17.8), (10.8, 2, 7), .05, IR); rod("DeadCrane_Stay", (0, 0, 16), (10.5, 2, 17.8), .06, IR); rod("DeadCrane_Mast", (0, 0, 13), (0, 0, 16), .14, IR)
    placed(crane, (-7, -34, 0), yaw=.5); placed(crane, (15, -50, 0), yaw=2.4); rubble("Slag", -11, -14, 5.5, 2.4, [(0.26, 0.24, 0.24, 1), (0.34, 0.28, 0.26, 1)], n=40, size=.7); rubble("Slag2", 12.5, -20, 6, 2.0, [(0.26, 0.24, 0.24, 1), (0.32, 0.27, 0.25, 1)], n=40, size=.7)
    loft("CinderHill", [[(-55 + 100 * t, y, z) for t, z in ((0, -1), (.2, 6), (.45, 15), (.6, 16), (.8, 8), (1, -1))] for y in (-150, -200)], (0.23, 0.25, 0.24, 1)); bx("Hill_Church", -4, 4, -168, -154, 14, 21, (0.36, 0.34, 0.36, 1)); loft("Hill_ChurchRoof", [[(-4.6, y, 20.8), (4.6, y, 20.8), (0, y, 27)] for y in (-153.4, -168.6)], (0.24, 0.24, 0.28, 1)); [bx(f"Hill_ChurchWin_{k}", -3 + 2.6 * k, -2.2 + 2.6 * k, -154, -153.8, 16, 19, (0.92, 0.70, 0.36, 1)) for k in range(3)]
    h = Batch("Hill_Houses")
    for i in range(34): x = -58 + 3.6 * i + rnd.uniform(-1, 1); z = -1 + max(0, 6 * math.exp(-((x + 2) / 26) ** 2)) * rnd.uniform(.2, 1.2); y = -136 - rnd.uniform(0, 10); h.box(x, y, z - 1, 3.0, 4, 4.2, shade((0.32, 0.29, 0.31, 1), rnd.uniform(.8, 1.2))); h.roof(x, y, z + 3.2, 3.4, 4.6, 1.8, (0.22, 0.21, 0.25, 1)); h.box(x + .3, y + 2.05, z + .8, .7, .1, .9, (0.94, 0.72, 0.38, 1) if i % 3 else (0.2, 0.2, 0.24, 1))
    h.done(); [fir(f"HillTree_{i}", -46 + 7.5 * i, -146 - (i % 3) * 3, 1 + 9 * math.exp(-((-46 + 7.5 * i) / 24) ** 2), 7, 2, seed=i) for i in range(13)]
    out("casting_house", gamma=.55)


if __name__ == "__main__": main()
