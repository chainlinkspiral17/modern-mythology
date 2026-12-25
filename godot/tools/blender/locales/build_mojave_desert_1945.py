"""The Mojave, the fence and the box — vol 3 ch 13, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol3_ch10_notes_from_the_underground.json:
  node 60 "The experiment. With the boys in the desert. We drive out one afternoon."
  node 61 "There is a box empty of explosives they've gone through. I bury a
          newspaper, a novel, and a toy soldier by a fence. I think I can find my
          way back."
  node 62 "I quiz myself on what I know of the 1940s."
The look follows the painting (vol3_mojave_desert_1945.jpg): a dirt track, a dark
1940s sedan, a wire fence running off, sage and creosote, burnt hills, high sun.
The painting has only the box and a hole; the newspaper, the novel and the toy
soldier are set beside the hole here, waiting to go in. The boys are not built;
their experiment left a scorched patch and a small launching rail, PROPOSED (the
text says only explosives).

The hole is at (0, 0), the fence passes north-south at x 1.1, the track is on the
west (x about -9), the car at (-8.2, 6.5). The land is nearly flat to the hills.
NEXT (draft 2): nothing named is missing.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_cyl, make_rot_box, make_tube, make_blob, make_soft_box, make_lathe
from _props.stage_kit import *
from _props.stage_kit_b import *

SAND, TRACK, DUG, SAGE, PINE = (0.72, 0.55, 0.38, 1), (0.80, 0.66, 0.49, 1), (0.52, 0.34, 0.22, 1), (0.46, 0.47, 0.33, 1), (0.60, 0.43, 0.26, 1)


def track_x(y): return -9.0 + 2.6 * math.sin(y * .045 + .2) + max(0, y - 18) * .22


def height(x, y):
    z = .22 * math.sin(x * .17 + 1) * math.sin(y * .13) + .07 * math.sin(x * .9 + y * .4) * math.sin(y * .8)
    z *= min(1, math.hypot(x, y) / 5); u = abs(abs(x - track_x(y)) - .78); z -= .07 * math.exp(-(u / .22) ** 2)
    r = math.hypot(x + .05, y); z += -.52 * math.exp(-(r / .36) ** 4) + .16 * math.exp(-((r - .78) / .26) ** 2) * (1.2 if x > -.3 else .45)
    return z


def tint(x, y, z):
    r = math.hypot(x, y); n = .94 + .09 * math.sin(x * 2.1 + 1) * math.sin(y * 1.7)
    if r < 1.15: return shade(DUG, n)
    if math.hypot(x + 5.5, y + 6.5) < 1.7 + .3 * math.sin(math.atan2(y + 6.5, x + 5.5) * 5): return (0.24, 0.20, 0.17, 1)
    if abs(x - track_x(y)) < 1.5: return shade(TRACK, n)
    return shade(SAND, n)


def main():
    clear_scene(); rnd = random.Random(6)
    painted_ground("Ground_Near", -14, 10, -14, 14, .25, height, tint, skirt=2); G = lambda x, y: height(x, y)

    for nm, a in (("N", (-90, 90, 14, 130)), ("S", (-90, 90, -70, -14)), ("W", (-90, -14, -14, 14)), ("E", (10, 90, -14, 14))): painted_ground(f"Ground_{nm}", *a, 2.0, lambda x, y: height(x, y) - .03, tint, skirt=3)
    # the fence: rough posts, barbed wire, the nearest post a big square one by the hole
    pts = [(1.1 + .02 * math.sin(i * 2), -26 + 3.4 * i + (.0 if i != 7 else -.6), 0) for i in range(30)]; pts = [(x, y, G(x, y)) for x, y, z in pts]
    fence_wire("Fence", pts, h=1.32, strands=3, col=(0.42, 0.31, 0.22, 1), r=.065, wire=.010)
    bx("Fence_Corner", .92, 1.20, .30, .58, -.4, 1.72, (0.44, 0.32, 0.22, 1)); [make_tube(f"Fence_Wrap_{k}", [(1.06 + math.cos(t) * .20, .44 + math.sin(t) * .20, .29 + .475 * k) for t in [i * math.tau / 10 for i in range(11)]], .010, (.36, .34, .33, 1), segments=4) for k in range(3)]
    for i, (x, y, z) in enumerate(pts[4:14]):
        for k in range(3):
            for j in range(9): t = (j + .5) / 9; yy = y + 3.4 * t; make_rot_box(f"Barb_Stock_{i}_{k}_{j}", (x, yy, z + 1.32 * (.22 + .36 * k) - .025), (.05, .008, .035), (.36, .34, .33, 1), yaw=.8)
    # the box, empty, on its side with its lid beside it
    c = (-1.75, 1.15); a = .35; z = G(*c); P = lambda u, v: (c[0] + u * math.cos(a) - v * math.sin(a), c[1] + u * math.sin(a) + v * math.cos(a)); B = lambda nm, u, v, w, s, cc=PINE: make_rot_box(f"ExplosivesBox_{nm}", (*P(u, v), z + w), s, cc, yaw=a)
    B("Bottom", 0, .22, .22, (.74, .025, .44)); [B(f"Side_{k:+d}", k * .36, 0, .22, (.025, .44, .44), shade(PINE, .9)) for k in (-1, 1)]; B("Low", 0, 0, .015, (.74, .44, .028)); B("Top", 0, 0, .428, (.74, .44, .026), shade(PINE, 1.1)); [B(f"Batten_{k:+d}{q}", k * .385, q, .22, (.03, .06, .44), shade(PINE, .8)) for k in (-1, 1) for q in (-.17, .17)]; B("Dark", 0, .20, .22, (.68, .01, .38), (0.24, 0.16, 0.10, 1)); B("Straw", .05, .02, .045, (.52, .3, .035), (0.70, 0.58, 0.32, 1))
    make_rot_box("ExplosivesBox_Lid", (-2.55, .35, G(-2.55, .35) + .05), (.76, .46, .025), PINE, yaw=1.2, pitch=.09); [make_rot_box(f"ExplosivesBox_Lid_Batten_{k}", (-2.55 + .24 * k * math.cos(1.2), .35 + .24 * k * math.sin(1.2), G(-2.55, .35) + .078), (.06, .44, .025), shade(PINE, .8), yaw=1.2, pitch=.09) for k in (-1, 1)]; make_rot_box("CrowBar", (-1.2, .55, G(-1.2, .55) + .02), (.62, .028, .028), RUST, yaw=2.0)
    # what is going into the ground: a newspaper, a novel, a toy soldier; the shovel stands in the heap
    x, y = -.62, -.62; z = G(x, y); make_rot_box("Newspaper_Lower", (x, y, z + .025), (.38, .29, .022), (0.80, 0.77, 0.68, 1), yaw=.3); make_rot_box("Newspaper_Upper", (x + .01, y + .01, z + .05), (.37, .28, .018), (0.86, 0.83, 0.74, 1), yaw=.36, roll=.05); [make_rot_box(f"Newspaper_Column_{i}", (x - .13 + .085 * i, y - .01 + .025 * i, z + .066), (.06, .16, .004), (0.42, 0.40, 0.36, 1), yaw=.36) for i in range(4)]; make_rot_box("Newspaper_Head", (x - .03, y + .115, z + .066), (.30, .035, .004), (0.24, 0.23, 0.21, 1), yaw=.36)
    make_rot_box("Novel_Pages", (x + .06, y - .32, z + .035), (.125, .185, .036), (0.86, 0.80, 0.66, 1), yaw=-.35); [make_rot_box(f"Novel_Cover_{k}", (x + .06, y - .32, z + zz), (.135, .195, .006), (0.58, 0.18, 0.13, 1), yaw=-.35) for k, zz in enumerate((.014, .057))]; make_rot_box("Novel_Spine", (x + .06 - .066 * math.cos(-.35), y - .32 - .066 * math.sin(-.35), z + .035), (.008, .195, .046), (0.50, 0.14, 0.11, 1), yaw=-.35)
    sx, sy = x + .33, y - .10; z = G(sx, sy) + .012; T = (0.30, 0.38, 0.22, 1); make_cyl("ToySoldier_Base", (sx, sy, z), .030, .012, T, segments=10); [rod(f"ToySoldier_Leg_{k}", (sx + k * .012, sy, z), (sx + k * .007, sy, z + .042), .007, T) for k in (-1, 1)]; make_soft_box("ToySoldier_Body", (sx, sy, z + .062), (.030, .020, .044), T, round=.5); ball("ToySoldier_Head", sx, sy, z + .095, .012, (0.78, 0.58, 0.44, 1)); ball("ToySoldier_Helmet", sx, sy, z + .101, .0155, T, squash=.7); rod("ToySoldier_Rifle", (sx - .024, sy - .014, z + .055), (sx + .036, sy - .020, z + .092), .0035, (0.20, 0.16, 0.12, 1)); rod("ToySoldier_Arm", (sx + .015, sy, z + .075), (sx + .010, sy - .018, z + .072), .006, T)
    hx, hy = .62, -.42; z = G(hx, hy); rod("Shovel_Shaft", (hx, hy, z + .05), (hx + .40, hy + .28, z + 1.22), .017, (0.58, 0.42, 0.26, 1), 8); make_rot_box("Shovel_Blade", (hx - .03, hy - .02, z + .02), (.20, .30, .02), STEEL, yaw=.6, pitch=1.0); rod("Shovel_Grip", (hx + .34, hy + .36, z + 1.24), (hx + .46, hy + .20, z + 1.24), .018, (0.58, 0.42, 0.26, 1), 8)
    # the boys' experiment: a scorched ring with a rail, sandbags, a coil of wire
    X, Y = -5.5, -6.5; z = G(X, Y); make_rot_box("Rail_Foot", (X, Y, z + .05), (.7, .7, .08), (0.30, 0.24, 0.19, 1), yaw=.4); [rod(f"Rail_Leg_{i}", (X + .55 * math.cos(i * 2.1), Y + .55 * math.sin(i * 2.1), z), (X, Y, z + 1.0), .022, STEEL) for i in range(3)]; rod("Rail_Guide", (X, Y, z + .08), (X + .12, Y, z + 1.9), .03, STEEL, 8)
    for i in range(11): a = 1.0 + .23 * i; [make_soft_box(f"Sandbag_{i}_{k}", (X + 3.3 * math.cos(a + .1 * k), Y + 3.3 * math.sin(a + .1 * k), G(X + 3.3 * math.cos(a), Y + 3.3 * math.sin(a)) + .10 + .17 * k), (.36, .62, .20), (0.64, 0.55, 0.40, 1), yaw=a, round=.5) for k in range(3 if 2 < i < 9 else 2)]
    make_tube("Wire_Lead", [(X, Y, z + .10), (X + 1.0, Y + 1.2, G(X + 1, Y + 1.2) + .02), (X + .9, Y + 2.6, G(X + .9, Y + 2.6) + .02), (X + 1.6, Y + 3.9, G(X + 1.6, Y + 3.9) + .02)], .010, BLACK); make_lathe("Wire_Reel", (X + 1.7, Y + 4.1, G(X + 1.7, Y + 4.1)), [(0, 0), (.16, 0), (.16, .02), (.07, .03), (.07, .17), (.16, .18), (.16, .20), (0, .20)], (0.50, 0.36, 0.22, 1), segments=14)
    car("Sedan", -8.4, 6.4, G(-8.4, 6.4) - .03, 2.72, (0.16, 0.20, 0.24, 1), old=True, L=4.9)
    # what grows: creosote and sage, thick near, thinner far; stones
    for i in range(170):
        q = i < 105; x, y = (rnd.uniform(-22, 16), rnd.uniform(-16, 26)) if q else (rnd.uniform(-60, 60), rnd.uniform(26, 75))
        if abs(x - track_x(y)) < 1.9 or math.hypot(x, y) < 1.9 or math.hypot(x + 1.75, y - 1.15) < 1.4 or math.hypot(x + 2.55, y - .35) < .9 or abs(x - 1.1) < .55 or math.hypot(x + 5.5, y + 6.5) < 4.2 or math.hypot(x + 8.2, y - 6.4) < 3.2: continue
        z = G(x, y) - .03; h = rnd.uniform(.45, 1.15); c = shade(SAGE if rnd.random() < .6 else (0.62, 0.55, 0.32, 1), rnd.uniform(.75, 1.2)); ball(f"Sage_{i}_Heart", x, y, z + h * .34, h * .46, shade(c, .75), squash=.72, noise=.3, seed=i)
        for k in range(16 if q else 0): a = k * 2.399; e = .35 + .65 * ((k * 7) % 10) / 10; make_tube(f"Sage_{i}_Stock_{k}", [(x + math.cos(a) * .06, y + math.sin(a) * .06, z), (x + math.cos(a) * h * .34 * e, y + math.sin(a) * h * .34 * e, z + h * .55), (x + math.cos(a) * h * .66 * e, y + math.sin(a) * h * .66 * e, z + h * (1.05 - .4 * e))], .014, shade(c, rnd.uniform(.85, 1.3)), segments=4)
    far = Batch("FarScrub"); [far.bush(x, y, -.1, rnd.uniform(.5, 1.0), rnd.uniform(.5, 1.1), shade(SAGE, rnd.uniform(.7, 1.2)), 6) for x, y in [(rnd.uniform(-88, 88), rnd.uniform(-60, 125)) for _ in range(900)] if abs(x - track_x(y)) > 2.5 and not (-24 < x < 18 and -18 < y < 28)]; [far.box(x, y, G(x, y) - .02, s, s * .8, s * .6, shade((0.56, 0.44, 0.34, 1), rnd.uniform(.8, 1.2)), yaw=rnd.uniform(0, 3)) for x, y, s in [(rnd.uniform(-13, 10), rnd.uniform(-13, 14), rnd.choice([.05, .08, .13, .2])) for _ in range(420)] if math.hypot(x, y) > .9]; far.done()
    for i in range(6): a = i * 1.05; [ball(f"Yucca_{i}_{k}", *(lambda X, Y: (X + .2 * math.cos(k * 2.4), Y + .2 * math.sin(k * 2.4), G(X, Y) + 1.0 + .5 * k))(-26 + 9 * i, 24 + 5 * math.sin(a * 3)), .55, (0.34, 0.38, 0.24, 1), noise=.35, seed=i + k) for k in range(3)]; X, Y = -26 + 9 * i, 24 + 5 * math.sin(a * 3); make_tube(f"Yucca_{i}_Trunk", [(X, Y, G(X, Y) - .1), (X + .1, Y, G(X, Y) + 2.0)], .13, (0.40, 0.32, 0.25, 1))
    for i in range(26):                                      # burnt red hills near, blue ranges behind
        a = -1.7 + .136 * i; r = 118; make_blob(f"Hills_{i}", (math.sin(a) * r, math.cos(a) * r, -3), 13 + 7 * abs(math.sin(i * 1.7)), shade((0.52, 0.32, 0.24, 1), .85 + .1 * (i % 3)), noise=.22, seed=i, squash=.55, rings=6, segments=10); r = 190; make_blob(f"Range_{i}", (math.sin(a) * r, math.cos(a) * r, -6), 30 + 9 * abs(math.sin(i * 2.3)), (0.48, 0.52, 0.64, 1), noise=.16, seed=i + 40, squash=.52, rings=6, segments=10)
    out("mojave_desert_1945", gamma=.75)


if __name__ == "__main__": main()
