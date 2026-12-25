"""The street with the egg, morning — vol 3 ch 17, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol3_ch17_pulp_earthman.json:
  node 20 "the pink is going out of the sky. It is morning. Only morning."
  node 24 "He walks out of the tower … The children of the ruin are getting up … and
          going out into the morning"
  node 26 "The egg is where he left it under the fallen street sign, a street sign
          is all it is, knocked down in some storm with its cables still hanging.
          Dew on the hull. A bird has been at it."
It is the street of build_ruined_city.py after all: that builder's kerbs, plots,
sign and egg stand here unmoved, and on every plot where the boy saw a burnt
foundation there is an ordinary low building with its shutters down.
The look follows the painting (vol3_pulp_pod_street_dawn.jpg): puddles, storm
litter, palms, a low sun at the end of the road. The text puts the hospital in
Houston (vol3_ch5_md_anderson.json, "now · Houston"), so the towers are a flat
city's and no hills are built.
NEXT (draft 2): the hospital's own door at the south end.
"""
import math, os, random, sys
_H = os.path.dirname(os.path.abspath(__file__)); _BT = os.path.normpath(os.path.join(_H, ".."))
for _p in (_BT, _H):
    if _p not in sys.path: sys.path.insert(0, _p)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_soft_box, make_tube
from _props.stage_kit import *
from _props.stage_kit_b import *
import build_ruined_city as RC

WALLS = [(0.62, 0.54, 0.44, 1), (0.50, 0.34, 0.27, 1), (0.66, 0.62, 0.56, 1), (0.44, 0.46, 0.46, 1), (0.60, 0.47, 0.38, 1)]


def shop(k, s, y0, y1, h):
    """a low shop front on its plot: shutter or glass, a door, an awning, a parapet; upstairs windows if it is tall enough"""
    x0, x1 = (10.9, 25.9) if s > 0 else (-25.9, -10.9); at = 10.9 * s; side = "W" if s > 0 else "E"; c = WALLS[k % 5]; p = f"Shop_{k}"; face = lambda nm, u0, u1, d0, d1, z0, z1, col: bx(f"{p}_{nm}", min(at - s * d0, at - s * d1), max(at - s * d0, at - s * d1), u0, u1, z0, z1, col)
    bx(f"{p}_Body", min(at + s * .3, at + s * 15), max(at + s * .3, at + s * 15), y0, y1, -.2, h, c); face("Fascia", y0, y1, -.3, .10, 2.9, 3.6, shade(c, .8)); face("Parapet", y0 - .05, y1 + .05, -.35, .12, h - .1, h + .35, shade(c, .85)); face("Plinth", y0, y1, -.3, .04, -.1, .5, shade(c, .7))
    n = max(2, int((y1 - y0) / 4.6)); w = (y1 - y0) / n
    for i in range(n):
        a, b = y0 + w * i + .35, y0 + w * (i + 1) - .35; face(f"Pier_{i}", y0 + w * i, a, -.3, .06, .16, 2.9, c); (face(f"Pier_{n}", b, y1, -.3, .06, .16, 2.9, c) if i == n - 1 else face(f"PierB_{i}", b, y0 + w * (i + 1), -.3, .06, .16, 2.9, c)); d = b - 1.05
        face(f"Door_{i}", d, b, -.24, -.16, .16, 2.35, (0.30, 0.24, 0.20, 1)); face(f"DoorTop_{i}", d, b, -.24, -.16, 2.35, 2.9, (0.16, 0.18, 0.20, 1))
        if (i + k) % 2: [face(f"Shutter_{i}_Stock_{j}", a, d - .1, -.22, -.12 + .03 * (j % 2), .5 + .12 * j, .62 + .12 * j, (0.56, 0.57, 0.57, 1)) for j in range(20)]
        else: face(f"Glass_{i}", a, d - .1, -.24, -.18, .5, 2.9, (0.20, 0.25, 0.30, 1)); face(f"GlassBar_{i}", (a + d) / 2 - .04, (a + d) / 2 + .04, -.24, -.12, .5, 2.9, (0.62, 0.62, 0.60, 1)); face(f"GlassSill_{i}", a, d - .1, -.24, .02, .42, .5, (0.62, 0.62, 0.60, 1))
        if (i + k) % 3 != 1: z = 2.95; loft(f"{p}_Awning_{i}", [[(at, u, z), (at - s * 1.35, u, z - .55), (at - s * 1.35, u, z - .72), (at, u, z - .10)] for u in (a - .1, b + .1)], shade(((0.46, 0.18, 0.16, 1), (0.20, 0.32, 0.28, 1), (0.24, 0.28, 0.40, 1))[(i + k) % 3], 1.1))
        for j in range(int((h - 3.9) / 2.9)): z = 4.4 + 2.9 * j; face(f"Up_{i}{j}", (a + b) / 2 - .6, (a + b) / 2 + .6, -.05, .03, z, z + 1.6, (0.20, 0.25, 0.30, 1)); face(f"UpFrame_{i}{j}", (a + b) / 2 - .72, (a + b) / 2 + .72, -.05, .10, z - .12, z, shade(c, 1.15)); face(f"UpBar_{i}{j}", (a + b) / 2 - .03, (a + b) / 2 + .03, .0, .06, z, z + 1.6, (0.62, 0.62, 0.60, 1))


def main():
    clear_scene(); RC.ground_(False); RC.sign(); RC.egg(*RC.EGG); rnd = random.Random(31)
    for k, (s, y0, y1, h) in enumerate(RC.PLOTS): shop(k, s, y0, y1, h * .82)
    for i, (y0, y1) in enumerate(((60, 78), (80, 100), (64, 84), (86, 110))): s = -1 if i < 2 else 1; x0, x1 = sorted((10.9 * s, 25 * s)); bx(f"FarShop_{i}", x0, x1, y0, y1, 0, 7 + 2 * (i % 3), WALLS[i])
    # palms and street trees along the kerbs, lamps, a wire on poles
    for i, (s, y, h) in enumerate(((1, 14, 11), (1, 38, 12), (-1, 33, 12.5), (1, 58, 11), (-1, 54, 10.5), (-1, 74, 12), (1, 80, 12), (-1, -12, 11), (1, -24, 12))): palm(f"Palm_{i}", s * 9.0, y, .1, h, seed=i); bx(f"PalmPit_{i}", s * 9.0 - .6, s * 9.0 + .6, y - .6, y + .6, .155, .175, (0.30, 0.24, 0.18, 1))
    for i, (s, y) in enumerate(((-1, 13.5), (-1, 24), (1, 24), (1, 47), (-1, 64), (1, -11), (-1, -26))): tree(f"StreetTree_{i}", s * 9.1, y, 6.2 + i % 2, 2.1, z=.1, col=(0.26, 0.34, 0.20, 1), seed=i)
    for i, (s, y) in enumerate(((1, 10), (-1, 28), (1, 34), (-1, 48), (1, 62), (1, -14), (-1, -20))): street_lamp(f"Lamp_{i}", s * 7.6, y, .16, 8.6, 2.2, yaw=math.pi if s > 0 else 0.0)
    pole_line("Poles", [(-10.1, y, .16) for y in (-42, -10, 26, 60, 96)], h=9.6)
    for i, (x, y, w, c) in enumerate(((-5.9, 25, 0, (0.52, 0.53, 0.55, 1)), (5.9, 31, math.pi, (0.42, 0.18, 0.15, 1)), (5.9, 42, math.pi, (0.70, 0.70, 0.68, 1)), (-5.9, 47, 0, (0.24, 0.30, 0.38, 1)), (5.9, -13, math.pi, (0.30, 0.33, 0.34, 1)), (-5.9, -24, 0, (0.60, 0.56, 0.48, 1)))): car(f"Parked_{i}", x, y, 0, w, c)
    # what the storm left: puddles, a branch, leaves, broken kerb
    for i, (x, y, a, b) in enumerate(((2.6, 3.2, 2.6, 1.2), (4.2, 12.5, 2.0, 2.6), (-3.8, 1.0, 2.2, 1.0), (1.2, 17, 1.6, 3.6), (-4.6, 14.6, 1.3, 2.0), (3.8, 24, 1.4, 4), (.6, -9, 3.0, 1.2))):
        loft(f"Puddle_{i}", [[(x + math.cos(t) * a * (1 + .18 * math.sin(3 * t + i)), y + math.sin(t) * b * (1 + .15 * math.cos(2 * t + i)), z) for t in [math.tau * k / 22 for k in range(22)]] for z in (-.02, .008)], (0.46, 0.47, 0.54, 1))
    for i, (x, y, a, L) in enumerate(((-4.4, 6.0, .5, 2.6), (2.9, 6.6, 2.4, 1.9), (3.9, 13.6, 1.2, 2.2), (-2.6, 2.6, 2.9, 1.6), (6.0, 6.6, .2, 1.7))):
        c, s = math.cos(a), math.sin(a); make_tube(f"Branch_{i}", [(x, y, .06), (x + c * L * .5, y + s * L * .5, .16), (x + c * L, y + s * L, .05)], .045, (0.30, 0.24, 0.18, 1), segments=6)
        for j in range(6): t = .3 + .12 * j; q = a + (.7 if j % 2 else -.7); X, Y = x + c * L * t, y + s * L * t; make_tube(f"Branch_{i}_Twig_{j}", [(X, Y, .12), (X + math.cos(q) * .55, Y + math.sin(q) * .55, .14 + .05 * (j % 3))], .016, (0.30, 0.24, 0.18, 1), segments=5); ball(f"Branch_{i}_Leaf_{j}", X + math.cos(q) * .55, Y + math.sin(q) * .55, .13, .20, (0.30, 0.36, 0.20, 1), squash=.45, noise=.25, seed=j)
    b = Batch("Leaves_all"); [b.box(x, y, (.165 if abs(x) > 7.25 else .004), rnd.uniform(.08, .16), .07, .014, shade((0.40, 0.32, 0.18, 1), rnd.uniform(.7, 1.2)), yaw=rnd.uniform(0, 3)) for x, y in [(rnd.choice([-1, 1]) * abs(rnd.gauss(6.6, 2.0)), rnd.uniform(-10, 30)) for _ in range(420)]]; b.done()
    for i in range(12): make_rot_box(f"KerbBroken_{i}", (-6.6 + 1.0 * math.sin(i * 2.3), 5.0 + .9 * i * .5, .12), (.55, .34, .24), shade(RC.KERB, .9 + .02 * i), yaw=i, pitch=.3 * math.sin(i), roll=.2)
    for i, (x, y) in enumerate(((9.6, 7.6), (-9.7, 20.5))): make_cyl(f"Bin_{i}", (x, y, .62), .30, .92, (0.24, 0.30, 0.26, 1), segments=14); make_cyl(f"Bin_{i}_Lid", (x, y, 1.12), .33, .08, BLACK, segments=14)
    make_cyl("Hydrant", (8.0, 12.2, .46), .13, .62, (0.62, 0.18, 0.12, 1), segments=12); ball("Hydrant_Cap", 8.0, 12.2, .80, .15, (0.62, 0.18, 0.12, 1)); rod("Hydrant_Arms", (7.78, 12.2, .56), (8.22, 12.2, .56), .06, (0.62, 0.18, 0.12, 1), 8)
    # the city past the end of the road, flat land, the sun low at the end of it
    skyline("City_N", -70, 70, 118, 140, seed=5, hmin=10, hmax=46, col=(0.44, 0.42, 0.46, 1), z=-1, step=9); skyline("City_E", 60, 72, -40, 110, seed=6, hmin=8, hmax=24, col=(0.46, 0.44, 0.46, 1), z=-1, step=11, along="Y"); skyline("City_W", -78, -66, -40, 110, seed=7, hmin=8, hmax=30, col=(0.46, 0.44, 0.46, 1), z=-1, step=11, along="Y")
    bx("Tower_Hospital", -34, -6, -82, -60, -1, 44, (0.60, 0.58, 0.56, 1)); [bx(f"Tower_Hospital_Band_{i}", -34.1, -5.9, -60.1, -59.9, 2 + 3.4 * i, 3.6 + 3.4 * i, (0.26, 0.32, 0.38, 1)) for i in range(12)]
    out("pod_street_dawn", gamma=.62)


if __name__ == "__main__": main()
