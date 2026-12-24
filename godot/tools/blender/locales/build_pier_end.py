"""The end of the pier and the Gaunt Man's shed — vol 8, chapters 4, 6, 11 and 39, draft 1
(2026-12-24).

A plain staging set, painted over from many angles. Built from:
  vol8_ch4_man_who_pays 132, 133  "with the planks under his boots and the rail wet under his
                             hand, and behind him the pier went back toward a town … And in
                             front of him, at the very end, there was a shed, and a man"
  vol8_ch4_b 66, 67          "The chest is still shut"; "the lights of Front Street and the
                             dark glass house on the north hill and the chapel with its
                             round window"; 60 the strip of wood on its nail
  vol8_ch6_six_years_b 17    "at the end of the pier, past the Gaunt Man's shed … at the very
                             end where the rail stopped"
  vol8_ch9 102               the shed's door: "an old wooden door, gray with weather, with a
                             rusted latch"
  vol8_ch11_ariaster 8, 94   the sea end, "where nobody came from"; "the end of the breakwater,
                             where the copper fish turned in the wind"; the seawall and bench
  vol8_ch39_last_visit_b 122 "the sea end of the pier, where the planks go into the gray and
                             stop"
Laid out after vol8_pier_end.jpg: the shed across the end with its door open, crab pots and
a lamp on the left, bollards and a life ring on the right, the hill and the town on the right.
The painting makes the shed a shop called bait and supplies and the glass house a gabled
manor; the text has the Gaunt Man's shed with his chest and plain wood, and a house of glass,
and the set follows the text. The cat on the chest and the gulls are not built.

The pier runs north (+y) out to sea, planks at z 0, the water at -3.4; the last boards end at
y 4.2. The shed stands at x -3.9..-.9, y -3.8..-.4, the town back at y -95 and round the bay to
the east, the north hill at x 95.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_cyl, make_rot_box, make_tube, make_lathe, make_taper_cyl, make_soft_box, make_prism
from _props.stage_kit import *
from _props.stage_kit_b import loft, placed, plate, fir, sheet
from _props.stage_kit_c8 import *

PLANK, GREY, IR, SEA, W = (0.40, 0.36, 0.32, 1), (0.50, 0.49, 0.46, 1), (0.34, 0.29, 0.27, 1), (0.36, 0.44, 0.52, 1), -3.4


def town_house(b, x, y, z, w, d, h, yaw, col, lit):
    b.box(x, y, z, w, d, h, col, yaw=yaw); b.roof(x, y, z + h - .05, w + .7, d + .7, w * .30, (0.28, 0.30, 0.34, 1), yaw=yaw); c, s = math.cos(yaw), math.sin(yaw)
    for k in (-1, 1):
        for j in range(int(h // 2.8)): b.box(x + c * k * w * .25 - s * (d / 2 + .04), y + s * k * w * .25 + c * (d / 2 + .04), z + .9 + 2.7 * j, w * .24, .1, 1.3, (0.96, 0.78, 0.46, 1) if (lit + j + k) % 3 else (0.26, 0.30, 0.35, 1), yaw=yaw)


def main():
    clear_scene(); rnd = random.Random(4); X0, X1, Y0, Y1 = -4.2, 2.6, -8.6, 4.2; NX = 2.15                       # the wide end; the long pier is x -NX..NX
    b = Batch("Planks_End"); y = Y0
    while y < Y1: w = .23; b.box((X0 + X1) / 2 + rnd.uniform(-.03, .03), y + w / 2, -.10, X1 - X0 + rnd.uniform(0, .1), w - .018, .10, shade(PLANK, rnd.uniform(.80, 1.18))); y += w
    b.done(); b = Batch("Planks_Long"); y = -96
    while y < Y0 - .05: w = .23 if y > -30 else .46; b.box(rnd.uniform(-.03, .03) - .4, y + w / 2, -.10, 2 * NX + .2, w - .02, .10, shade(PLANK, rnd.uniform(.80, 1.18))); y += w
    b.done(); [bx(f"Stringer_{i}", x - .13, x + .13, -96, Y0 if abs(x + .4) < 2.3 and i < 3 else Y0, -.45, -.10, shade(PLANK, .7)) for i, x in enumerate((-2.3, -.4, 1.5))]; [bx(f"StringerE_{i}", x - .13, x + .13, Y0, Y1 - .05, -.45, -.10, shade(PLANK, .7)) for i, x in enumerate((-4.0, -1.8, .4, 2.4))]
    for i in range(18):
        y = -92 + 5.0 * i
        for x in (-2.35, 1.55): make_taper_cyl(f"Pile_{i}{x:+.1f}", (x, y, -2.6), .19, .17, 5.0, shade(PLANK, .72), segments=9)
        if y > -60: beam(f"PileX_{i}", (-2.35, y, -2.9), (1.55, y, -.6), .10, .16, shade(PLANK, .65))
    for i, (x, y) in enumerate([(x, y) for x in (-4.05, -.8, 2.45) for y in (-8.3, -4.2, -.1, 3.9)]): make_taper_cyl(f"PileE_{i}", (x, y, -2.6), .22, .19, 5.0, shade(PLANK, .72), segments=10)
    # the rail: three boards on posts, wet, stopping short at the sea end
    def fence(n, a, e, step=1.9):
        L = math.dist(a, e); m = max(1, round(L / step)); u = ((e[0] - a[0]) / L, (e[1] - a[1]) / L); yaw = math.atan2(u[1], u[0]); q = Batch(n)
        for i in range(m + 1): x, y = a[0] + u[0] * L * i / m, a[1] + u[1] * L * i / m; q.box(x, y, -.35, .14, .14, 1.42, shade(PLANK, .82 + .05 * (i % 3)), yaw=yaw)
        mx, my = (a[0] + e[0]) / 2, (a[1] + e[1]) / 2; q.box(mx, my, 1.05, L + .16, .20, .055, shade(PLANK, 1.08), yaw=yaw); q.box(mx, my, .62, L, .045, .14, shade(PLANK, .95), yaw=yaw); q.box(mx, my, .24, L, .045, .14, shade(PLANK, .90), yaw=yaw); q.done()
    fence("Rail_LongE", (NX - .45, -95), (NX - .45, Y0)); fence("Rail_LongW", (-NX - .35, -95), (-NX - .35, Y0)); fence("Rail_StepE", (NX - .45, Y0), (X1 - .08, Y0), .8); fence("Rail_StepW", (-NX - .35, Y0), (X0 + .08, Y0), 1.6); fence("Rail_E", (X1 - .08, Y0), (X1 - .08, 2.55)); fence("Rail_W", (X0 + .08, Y0), (X0 + .08, 2.55)); bx("SeaEnd_Kerb", X0, X1, Y1 - .16, Y1 - .02, 0, .14, shade(PLANK, .85))
    # the shed: weathered boards, a gable, its own old door standing open, one small window
    sx0, sx1, sy0, sy1, h = -3.9, -.9, -3.8, -.4, 2.35; dc = -2.05; wall("Shed_S", "S", sx0 + .08, sx1 - .08, sy0 + .08, sy1 - .08, h, GREY, [(dc, 0, 1.98, .92)], t=.08); wall("Shed_N", "N", sx0 + .08, sx1 - .08, sy0 + .08, sy1 - .08, h, GREY, t=.08); wall("Shed_E", "E", sx0 + .08, sx1 - .08, sy0 + .08, sy1 - .08, h, GREY, [(-2.1, 1.05, 1.65, .62)], t=.08); wall("Shed_W", "W", sx0 + .08, sx1 - .08, sy0 + .08, sy1 - .08, h, GREY, t=.08)
    q = Batch("Shed_Battens"); [slab(q, x - .022, x + .022, sy0 - .022, sy0, .02 if not dc - .5 < x < dc + .5 else 2.05, h, shade(GREY, .86)) for x in [sx0 + .2 * k for k in range(16)]]; [slab(q, x - .022, x + .022, sy1, sy1 + .022, .02, h, shade(GREY, .86)) for x in [sx0 + .2 * k for k in range(16)]]; [slab(q, sx1, sx1 + .022, y - .022, y + .022, .02 if not -2.45 < y < -1.75 else 1.72, h, shade(GREY, .86)) for y in [sy0 + .2 * k for k in range(18)]]; [slab(q, sx0 - .022, sx0, y - .022, y + .022, .02, h, shade(GREY, .86)) for y in [sy0 + .2 * k for k in range(18)]]; q.done()
    cx = (sx0 + sx1) / 2; [make_prism(f"Shed_Gable_{i}", (cx, y, h), [(sx0 - cx, 0), (sx1 - cx, 0), (0, .95)], .08, GREY, axis="Y") for i, y in enumerate((sy0 + .04, sy1 - .04))]; slopes("Shed_Roof", sx0, sx1, sy0 - .28, sy1 + .28, h, .95, (0.38, 0.37, 0.38, 1), .07, .26); [bx(f"Shed_Corner_{i}", x - .05, x + .05, y - .05, y + .05, 0, h, shade(GREY, 1.12)) for i, (x, y) in enumerate(((sx0, sy0), (sx1, sy0), (sx0, sy1), (sx1, sy1)))]
    [bx(f"Shed_DoorCase_{n}", a, e, sy0 - .035, sy0 + .09, z0, z1, shade(GREY, 1.12)) for n, a, e, z0, z1 in (("L", dc - .55, dc - .46, 0, 2.07), ("R", dc + .46, dc + .55, 0, 2.07), ("T", dc - .46, dc + .46, 1.98, 2.07))]
    def shed_door():
        [bx(f"GauntDoor_Board_{k}", .004 + .153 * k, .153 * (k + 1), -.02, .02, .03, 1.95, shade((0.55, 0.54, 0.51, 1), .88 + .07 * (k % 3))) for k in range(6)]; [bx(f"GauntDoor_Ledge_{k}", .05, .87, -.05, -.02, z, z + .13, shade(GREY, .9)) for k, z in enumerate((.32, 1.52))]; beam("GauntDoor_Brace", (.12, -.035, .45), (.80, -.035, 1.52), .03, .11, shade(GREY, .9)); bx("GauntDoor_Latch", .74, .88, -.065, -.045, 1.02, 1.10, (0.46, 0.26, 0.17, 1)); rod("GauntDoor_Bolt", (.70, -.07, 1.06), (.94, -.07, 1.06), .010, (0.46, 0.26, 0.17, 1)); [bx(f"GauntDoor_Hinge_{k}", -.03, .26, -.062, -.05, z, z + .05, (0.40, 0.24, 0.16, 1)) for k, z in enumerate((.36, 1.56))]
    placed(shed_door, (dc - .46, sy0 - .02, 0), yaw=math.radians(-128))
    [bx(f"Shed_WinCase_{n}", sx1 - .02, sx1 + .04, *a, shade(GREY, 1.12)) for n, a in (("L", (-2.49, -2.41, .97, 1.73)), ("R", (-1.79, -1.71, .97, 1.73)), ("T", (-2.41, -1.79, 1.65, 1.73)), ("B", (-2.41, -1.79, .97, 1.05)))]; bx("Shed_WinGlass", sx1 - .05, sx1 - .035, -2.41, -1.79, 1.05, 1.65, (0.62, 0.68, 0.66, .4)); bx("Shed_WinBar", sx1 - .06, sx1 - .025, -2.115, -2.085, 1.05, 1.65, shade(GREY, 1.12))
    # inside: the chest, plain wood on every wall, a stool, a stove, a lamp, the strip on its nail
    C = (0.42, 0.30, 0.20, 1); bx("Chest_Body", -2.65, -1.45, -1.25, -.62, 0, .48, C); make_prism("Chest_Lid", (-2.05, -.935, .48), [(-.315, 0), (.315, 0), (.27, .10), (.12, .17), (-.12, .17), (-.27, .10)], 1.20, shade(C, 1.1), axis="X"); [bx(f"Chest_Band_{k}", x - .035, x + .035, -1.265, -.605, 0, .50, IR) for k, x in enumerate((-2.42, -1.68))]; bx("Chest_Lock", -2.12, -1.98, -1.28, -1.25, .34, .50, BRASS)
    s = Batch("PlainWood"); [(slab(s, sx0 + .09, sx0 + .42, sy0 + .3, sy1 - .15, z - .03, z, shade(GREY, .9)), [s.box(sx0 + .26 + rnd.uniform(-.03, .03), sy0 + .42 + .125 * k, z, rnd.uniform(.20, .30), rnd.uniform(.05, .10), rnd.uniform(.05, .20), shade((0.62, 0.55, 0.45, 1), rnd.uniform(.7, 1.2)), yaw=rnd.uniform(-.25, .25)) for k in range(22)]) for z in (.55, 1.05, 1.55)]; [s.box(-1.15 + rnd.uniform(-.10, .10), -3.45 + .07 * k, .0, .05, .05, rnd.uniform(.9, 1.7), shade((0.60, 0.54, 0.46, 1), rnd.uniform(.7, 1.15)), roll=rnd.uniform(-.10, .10)) for k in range(12)]; s.done(); rod("Strip_Nail", (-2.9, sy1 - .09, 1.62), (-2.9, sy1 - .14, 1.63), .006, IR, 5); make_rot_box("Strip_OnNail", (-2.9, sy1 - .11, 1.44), (.06, .015, .38), (0.72, 0.64, 0.50, 1), pitch=.05)
    wood_stool("Shed_Stool", -2.9, -2.55, (0.44, 0.35, 0.26, 1), .48, .16); make_cyl("Stove", (-1.3, -2.55, .42), .17, .56, IR, segments=14); make_cyl("Stove_Pipe", (-1.3, -2.55, 1.95), .055, 2.6, IR, segments=9); make_cyl("Stove_Cowl", (-1.3, -2.55, 3.32), .10, .08, IR, segments=9); [rod(f"Stove_Leg_{k}", (-1.3 + .12 * math.cos(k * 2.09), -2.55 + .12 * math.sin(k * 2.09), 0), (-1.3 + .12 * math.cos(k * 2.09), -2.55 + .12 * math.sin(k * 2.09), .16), .015, IR) for k in range(3)]; pendant("Shed_Lamp", -2.3, -2.2, 1.98, 2.9, IR, .15)
    [slab_ for slab_ in ()]; bx("Shed_Floor", sx0 + .08, sx1 - .08, sy0 + .08, sy1 - .08, 0, .012, shade(PLANK, .8))
    # what stands about: pots, rope, a bench, bollards, a life ring, the lamps
    for i, (x, y, z, w) in enumerate(((-3.6, -7.6, 0, .1), (-3.55, -7.6, .36, -.05), (-3.6, -6.65, 0, .0), (-3.5, -5.7, 0, .15), (-3.55, -5.72, .36, .05), (-3.6, -4.75, 0, -.1))): crab_pot(f"CrabPot_{i}", x, y, z, .85, .62, .35, math.pi / 2 + w)
    [make_soft_box(f"Float_{i}", (-3.5 + .17 * (i % 3), -7.75 + .2 * (i // 3), .76), (.13, .13, .16), ((0.70, 0.32, 0.20, 1), (0.82, 0.74, 0.58, 1))[i % 2], round=.9) for i in range(5)]; coil("Rope_A", -2.55, -7.85, 0, .27, 5); coil("Rope_B", 1.85, -1.0, 0, .22, 4, (0.52, 0.46, 0.36, 1)); barrel("Barrel_A", -.50, -3.45, 0, .26, .74); barrel("Barrel_B", -.42, -2.80, 0, .23, .62)
    for i, y in enumerate((-6.0, .8)): make_lathe(f"Bollard_{i}", (2.10, y, 0), [(0, 0), (.21, 0), (.21, .62), (.12, .64), (.10, .84), (.20, .90), (.21, .97), (.16, 1.02), (0, 1.02)], IR, segments=16)
    for i, (x, y) in enumerate(((X0 + .08, -8.6), (X1 - .08, -8.6), (X1 - .08, 2.7), (X0 + .08, 2.7))): make_taper_cyl(f"HeadPost_{i}", (x, y, -.5), .17, .15, 4.0, shade(PLANK, .8), segments=10)
    make_tube("LifeRing", [(X1 - .24, -3.6 + .30 * math.cos(math.tau * k / 20), .62 + .30 * math.sin(math.tau * k / 20)) for k in range(21)], .062, (0.76, 0.30, 0.20, 1), segments=8); [make_tube(f"LifeRing_Band_{k}", [(X1 - .24, -3.6 + .30 * math.cos(a + d), .62 + .30 * math.sin(a + d)) for d in (-.10, 0, .10)], .068, WHITE, segments=8) for k, a in enumerate((.78, 2.36, 3.93, 5.5))]
    bx("PierBench_Seat", -2.25, -1.85, -13.4, -11.6, .42, .47, PLANK); [bx(f"PierBench_Leg_{k}", -2.22, -1.88, y, y + .10, 0, .42, shade(PLANK, .8)) for k, y in enumerate((-13.2, -11.9))]
    def lamp(n, x, y, k): make_taper_cyl(f"{n}_Post", (x, y, 1.75), .095, .075, 3.9, shade(PLANK, .85), segments=9); make_tube(f"{n}_Arm", [(x, y, 3.45), (x + k * .25, y, 3.72), (x + k * .62, y, 3.76), (x + k * .72, y, 3.58)], .022, IR, segments=6); make_lathe(f"{n}_Shade", (x + k * .72, y, 3.34), [(.24, 0), (.10, .14), (.04, .24), (0, .24), (0, .18), (.08, .11), (.22, 0)], (0.30, 0.38, 0.34, 1), segments=16); ball(f"{n}_Bulb", x + k * .72, y, 3.38, .055, BULB)
    lamp("Lamp_0", X0 + .30, -8.3, 1); [lamp(f"Lamp_{i + 1}", -2.35 if i % 2 else 1.60, -19 - 12 * i, 1 if i % 2 else -1) for i in range(6)]
    # the water, its swells; the breakwater with the copper fish
    painted_ground("Sea", -280, 300, -90, 420, 10, lambda x, y: W + .22 * math.sin(x * .11 + y * .06) * math.sin(y * .09), lambda x, y, z: shade(SEA, .92 + .10 * math.sin(x * .7 + y * .31)), skirt=4); r = Batch("Swells"); [r.box(rnd.uniform(-70, 60), rnd.uniform(-70, 90), W + .24, rnd.uniform(1.5, 5), .22, .02, shade(SEA, rnd.uniform(1.12, 1.3)), yaw=rnd.uniform(-.2, .3)) for _ in range(190)]; r.done()
    [rock(f"Breakwater_{i}", 30 + 1.6 * i, 30 + .55 * i + rnd.uniform(-.6, .6), W + .1, rnd.uniform(1.0, 1.7), (0.40, 0.39, 0.38, 1), seed=i) for i in range(26)]; make_taper_cyl("Fish_Pole", (31, 30.6, -.6), .10, .06, 5.0, IR, segments=8); K = (0.36, 0.54, 0.46, 1); loft("Fish_Body", [[(31 + u, 30.6 + math.cos(math.tau * k / 8) * .10, 2.15 + math.sin(math.tau * k / 8) * h) for k in range(8)] for u, h in ((-.62, .04), (-.35, .20), (.1, .26), (.5, .12), (.62, .05))], K); plate("Fish_Tail", [(31.58, 30.6, 2.15), (32.0, 30.6, 2.48), (31.9, 30.6, 2.15), (32.0, 30.6, 1.82)], .05, K)
    # the headlands and the rocks off to the west, the twisted horn
    for i, (x, y, r, h) in enumerate(((-190, 170, 50, 36), (-150, 215, 34, 22), (-110, 260, 26, 26))): ball(f"Headland_{i}", x, y, W - 6, r, (0.30, 0.36, 0.40, 1), squash=h / r, noise=.16, seed=i)
    loft("HornRock", [[(-62 + 9 * math.sin(z * .055) + math.cos(math.tau * k / 10 + z * .05) * r, 118 + math.sin(math.tau * k / 10 + z * .05) * r * .8, W + z) for k in range(10)] for z, r in ((-3, 15), (6, 11), (16, 8), (26, 5.5), (34, 3.2), (39, 1.0))], (0.32, 0.36, 0.40, 1)); [rock(f"Skerry_{i}", -44 + 8 * i, 110 + 6 * math.sin(i * 2), W, 3 - .3 * i, (0.32, 0.35, 0.38, 1), seed=40 + i) for i in range(4)]
    # the bay's shore bending round to the east: the seawall, Front Street, the north hill
    def shore(t): a = -1.62 + 1.75 * t; return 30 + 88 * math.cos(a), -18 + 86 * math.sin(a), a
    H = [(-1, 0), (8, 1.4), (26, 5), (52, 26), (78, 40), (120, 44), (170, 40)]
    sheet("Shore", [[(30 + (88 + d) * math.cos(a), -18 + (86 + d) * math.sin(a), W - 1 + (((W if d < 0 else -.2) + z * (.35 + .75 * math.exp(-((a + .42) / .55) ** 2))) - W + 1) * max(0, min(1, (a + 2.32) / .45)) * max(0, min(1, (.92 - a) / .4))) for d, z in H] for a in [-2.3 + .1 * k for k in range(33)]], lambda x, y, z, i, j: shade((0.30, 0.35, 0.30, 1) if j > 1 else (0.46, 0.46, 0.45, 1), .9 + .1 * math.sin(i * 1.7 + j)))
    sw = Batch("Seawall"); hs = Batch("FrontStreet"); cols = [(0.56, 0.52, 0.46, 1), (0.48, 0.52, 0.54, 1), (0.58, 0.44, 0.36, 1), (0.62, 0.60, 0.54, 1)]
    for i in range(60): x, y, a = shore(-.35 + 1.55 * i / 59); sw.box(x, y, W - 1, 1.0, 5.2, 3.8, (0.50, 0.49, 0.47, 1), yaw=a)
    for i in range(24): x, y, a = shore(-.12 + .92 * i / 23); k = 9.5 + 1.2 * (i % 2); town_house(hs, x + math.cos(a) * k, y + math.sin(a) * k, -.4, 7.2, 8.0, 5.6 + 1.4 * (i % 3), a + math.pi / 2, cols[i % 4], i)
    for i in range(20): x, y, a = shore(-.05 + .80 * i / 19); k = 27 + 4 * (i % 3); town_house(hs, x + math.cos(a) * k, y + math.sin(a) * k, 3.4 + (i % 3), 7, 7, 5.6, a + math.pi / 2, cols[(i + 1) % 4], i + 1)
    sw.done(); hs.done(); bx("PierFoot", -9, 9, -112, -94.5, W - 1, -.02, (0.50, 0.49, 0.47, 1))
    def glass_house():
        gx, gy, gz = 0.0, 0.0, 0.0; bx("GlassHouse_Rock", gx - 10, gx + 12, gy - 9, gy + 9, gz - 3, gz + .1, (0.44, 0.48, 0.45, 1)); bx("GlassHouse", gx - 8, gx + 8, gy - 7, gy + 7, gz, gz + 7.5, (0.44, 0.54, 0.62, 1)); g = Batch("GlassHouse_Bars"); [slab(g, gx - 8.15, gx - 7.95, gy - 7 + 2.33 * k - .14, gy - 7 + 2.33 * k + .14, gz, gz + 7.6, (0.24, 0.27, 0.30, 1)) for k in range(7)]; [slab(g, gx - 8 + 2.66 * k - .14, gx - 8 + 2.66 * k + .14, gy - 7.15, gy - 6.95, gz, gz + 7.6, (0.24, 0.27, 0.30, 1)) for k in range(7)]; [slab(g, gx - 8.2, gx + 8.2, gy - 7.2, gy + 7.2, gz + z, gz + z + .25, (0.24, 0.27, 0.30, 1)) for z in (0, 2.5, 5.0, 7.5)]; g.done(); bx("GlassHouse_Door", gx - 8.3, gx - 8.1, gy - 1.2, gy + .2, gz, gz + 2.6, (0.40, 0.29, 0.20, 1))
    placed(glass_house, (166, -78, 34.0), yaw=-.44, s=1.35)
    def chapel():
        px, py, pz = 0.0, 0.0, 0.0; bx("Chapel_Body", px - 5, px + 11, py - 5, py + 5, pz - 5, pz + 6, (0.62, 0.62, 0.60, 1)); loft("Chapel_Roof", [[(x, py - 5.6, pz + 5.8), (x, py + 5.6, pz + 5.8), (x, py, pz + 11)] for x in (px - 5.4, px + 11.4)], (0.30, 0.32, 0.36, 1)); make_cyl("Chapel_RoundWindow", (px - 5.1, py, pz + 5.4), 1.9, .3, (0.96, 0.76, 0.42, 1), axis="X", segments=24); [rod(f"Chapel_WindowBar_{k}", (px - 5.3, py + 1.9 * math.cos(k * .785), pz + 5.4 + 1.9 * math.sin(k * .785)), (px - 5.3, py - 1.9 * math.cos(k * .785), pz + 5.4 - 1.9 * math.sin(k * .785)), .09, (0.24, 0.27, 0.30, 1)) for k in range(4)]; bx("Chapel_Tower", px - 1, px + 3, py - 2, py + 2, pz + 8, pz + 15, (0.60, 0.60, 0.58, 1)); make_lathe("Chapel_Spire", (px + 1, py, pz + 15), [(0, 0), (2.9, 0), (0, 6)], (0.30, 0.32, 0.36, 1), segments=8)
    gx, gy, px, py = 166, -78, 121, -100; placed(chapel, (px, py, 12.0), yaw=-.69, s=1.1)
    for i in range(70):
        a = -1.35 + 1.75 * rnd.random(); d = rnd.uniform(48, 120); x, y = 30 + (88 + d) * math.cos(a), -18 + (86 + d) * math.sin(a); z = [zz for zz in (0,)][0]; q = d
        for (d0, z0), (d1, z1) in zip(H, H[1:]):
            if d0 <= q <= d1: z = (z0 + (z1 - z0) * (q - d0) / (d1 - d0)) * (.35 + .75 * math.exp(-((a + .42) / .55) ** 2)) - .2
        if math.hypot(x - gx, y - gy) > 22 and math.hypot(x - px, y - py) > 17 and not (math.hypot(x, y) < math.hypot(gx, gy) and abs(math.atan2(y, x) - math.atan2(gy, gx)) < .09): fir(f"HillFir_{i}", x, y, z - .5, rnd.uniform(9, 15), rnd.uniform(2.6, 3.8), (0.17, 0.25, 0.23, 1), seed=i)
    out("pier_end", gamma=.85)


if __name__ == "__main__": main()
