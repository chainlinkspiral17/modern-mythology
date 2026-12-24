"""The vacant lot with the stump — vol 4, "video tests", short scene 1, draft 1
(2026-12-24).

A plain staging set, painted over from many angles. Built from vol4_video_tests.json:
  node 10 "A young woman is accompanied by her imaginary friend, strolling through a
          vacant lot. The Imaginary Friend is a cloud of colorful images and strange
          particle effects."
  node 11 "They stop near a stump, the young woman sits and takes a picture of her
          friend. He shyly retreats from her viewfinder."
  node 15 "He casually drifts about, setting down feet, landing on the ground."
The look follows vol4_vacant_lot_dusk.jpg: knee-high weeds, a broad old stump, a
chain-link fence, power poles, low sheds and a brick block, a water tower against a low
sun, big trees on the left.

The stump stands at (0, 0) and is a seat, .52 high. North (+y) is the sunset side with
the fence at y 27 and the sheds behind it; the street the lot is entered from is the
south side (y -16), its fence half down. The clearing the friend lands in is north-east
of the stump, about (2.6, 2.4).
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_rot_box, make_tube, make_cyl, make_blob, make_soft_box, make_lathe, make_taper_cyl
from _props.stage_kit import *
from _props.stage_kit_b import *

def land(x, y): return .10 * math.sin(x * .33) * math.sin(y * .27 + 1) + .05 * math.sin(x * 1.1 + y * .8) + (.16 * math.exp(-(x * x + y * y) / 3.5))
def bare(x, y): return min((x - 1.7) ** 2 / 7 + (y - 1.4) ** 2 / 5, abs(y - .22 * x + 5.2 + .6 * math.sin(x * .3)) * .9, ((x + 1.4) ** 2 + (y + 2.6) ** 2) / 4)
def paint(x, y, z): k = .97 + .03 * math.sin(x * 2.3) * math.sin(y * 1.9); return shade((0.50, 0.42, 0.33, 1) if bare(x, y) < 1.1 else (0.42, 0.42, 0.24, 1), k)
def shed(n, x0, x1, y0, h, col, roof, win=3, lit=False):
    d = 9; bx(f"{n}_Body", x0, x1, y0, y0 + d, -.3, h, col); loft(f"{n}_Roof", [[(x, y0 - .4, h - .05), (x, y0 + d / 2, h + 1.4), (x, y0 + d + .4, h - .05), (x, y0 + d + .4, h - .2), (x, y0 - .4, h - .2)] for x in (x0 - .4, x1 + .4)], roof) if roof else bx(f"{n}_Parapet", x0 - .1, x1 + .1, y0 - .1, y0 + .25, h, h + .5, shade(col, .9)); w = (x1 - x0) / (win + 1)
    for i in range(win): u = x0 + w * (i + 1); bx(f"{n}_WinFrame_{i}", u - .65, u + .65, y0 - .07, y0, 1.0, 2.3, shade(col, 1.25)); bx(f"{n}_Win_{i}", u - .55, u + .55, y0 - .10, y0 - .06, 1.1, 2.2, (0.96, 0.78, 0.44, 1) if lit and i == 1 else (0.20, 0.23, 0.27, 1)); bx(f"{n}_WinBar_{i}", u - .03, u + .03, y0 - .12, y0 - .09, 1.1, 2.2, shade(col, 1.25))
    bx(f"{n}_Door", x0 + .5, x0 + 1.5, y0 - .08, y0, 0, 2.1, shade(col, .6))
def main():
    clear_scene(); rnd = random.Random(8); painted_ground("Ground", -34, 34, -16, 46, .8, land, paint, skirt=1); bx("Land", -160, 160, -80, 190, -1.2, -.32, (0.38, 0.38, 0.24, 1))
    # the stump: broad, grey, ringed, with roots; and its axe-cut lip
    B = (0.68, 0.61, 0.53, 1); n = 30; w = [1 + .06 * math.sin(k * 1.9) + .05 * math.sin(k * 3.1 + 1) for k in range(n)]; loft("Stump", [[(math.cos(math.tau * k / n) * r * (1 + (w[k] - 1) * g), math.sin(math.tau * k / n) * r * (1 + (w[k] - 1) * g), z) for k in range(n)] for r, z, g in ((1.02, -.10, 2.6), (.86, .10, 2.2), (.74, .30, 1.6), (.70, .60, 1.2), (.70, .675, 1.0), (.66, .69, 1.0))], B); make_cyl("Stump_Top", (0, 0, .69), .64, .02, (0.72, 0.60, 0.44, 1), segments=30); [make_tube(f"Stump_Ring_{i}", [(r * math.cos(t), r * math.sin(t), .702) for t in [math.tau * q / 24 for q in range(25)]], .006, (0.52, 0.40, 0.28, 1), segments=4) for i, r in enumerate((.10, .20, .30, .40, .49, .57))]; rod("Stump_Crack", (.05, .05, .702), (.58, .22, .702), .012, (0.24, 0.18, 0.13, 1))
    for i in range(9): a = i * .698 + .2 * math.sin(i * 2); L = 1.25 + .45 * math.sin(i * 1.7); loft(f"Stump_Root_{i}", [[(math.cos(a) * r - math.sin(a) * u * q, math.sin(a) * r + math.cos(a) * u * q, land(math.cos(a) * r, math.sin(a) * r) - .08 + z) for u, z in ((-1, 0), (-.55, zt), (.55, zt), (1, 0))] for r, q, zt in ((.55, .20, .50), (.85, .16, .26), (1.15, .11, .15), (L + .35, .04, .05))], shade(B, .85 + .05 * (i % 4)))
    # weeds: thick away from the bare earth
    C = [(0.44, 0.48, 0.24, 1), (0.56, 0.50, 0.28, 1), (0.34, 0.42, 0.22, 1), (0.62, 0.54, 0.34, 1)]; k = 0
    b = Batch("Weeds")
    while k < 8500:
        x, y = rnd.uniform(-25, 25), rnd.uniform(-15.5, 27); q = bare(x, y)
        if q < 1.0 or x * x + y * y < 1.3 or (math.hypot(x, y) > 14 and rnd.random() < .45): continue
        h = rnd.uniform(.28, .85) * (1 if q > 2.2 else .55); b.cone(x, y, land(x, y) - .02, rnd.uniform(.02, .045), h, shade(C[rnd.randrange(4)], rnd.uniform(.8, 1.2)), n=4, yaw=rnd.random() * 3); k += 1
    for i in range(620):
        x, y = rnd.uniform(-24, 24), rnd.uniform(-15, 27)
        if bare(x, y) > 1.5 and x * x + y * y > 1.8: b.bush(x, y, land(x, y) - .03, rnd.uniform(.10, .30), rnd.uniform(.12, .38), shade(C[rnd.randrange(3)], rnd.uniform(.75, 1.1)), n=6, yaw=rnd.random())
    b.done()
    for i, (x, y) in enumerate(((-2.4, .8), (-3.4, -1.0), (-1.9, 2.8), (4.8, -1.2), (5.6, 3.8), (-5.2, 3.6), (1.0, 6.0), (7.2, .6), (-7, -2.8), (3.6, -7.0), (-3.4, 7.4), (8.6, 7.2), (-9.4, 5.5), (-.8, -7.4), (10.5, -5), (-6.4, 10))):       # the tall ones, with their heads
        z = land(x, y); H = 1.1 + .35 * math.sin(i * 2.7)
        for j in range(5): a = j * 1.26 + i; X, Y = x + .34 * math.cos(a), y + .34 * math.sin(a); hh = H * (.75 + .06 * j); make_tube(f"TallWeed_{i}_{j}", [(x + .1 * math.cos(a), y + .1 * math.sin(a), z - .03), (x + .2 * math.cos(a), y + .2 * math.sin(a), z + hh * .55), (X, Y, z + hh)], .012, C[(i + j) % 3], segments=5); (ball(f"TallWeed_{i}_{j}_Head", X, Y, z + hh, .075, (0.86, 0.84, 0.74, 1), squash=.45) if i % 2 else make_taper_cyl(f"TallWeed_{i}_{j}_Spike", (X, Y, z + hh + .08), .035, .006, .34, C[(i + 1) % 4], segments=6)); [ball(f"TallWeed_{i}_{j}_Leaf_{q}", x + (.1 + .1 * q) * math.cos(a) + .05, y + (.1 + .1 * q) * math.sin(a), z + hh * (.3 + .25 * q), .07, C[j % 3], squash=.4) for q in range(2)]
    for i in range(70):
        x, y = rnd.uniform(-12, 14), rnd.uniform(-11, 12)
        if x * x + y * y > 1.6: rock(f"Stone_{i}", x, y, land(x, y), rnd.uniform(.04, .13), (0.56, 0.52, 0.47, 1), seed=i)
    for i, (x, y, s) in enumerate(((-4.6, -5.2, 1), (6.4, -3.8, .8))): make_rot_box(f"OldSlab_{i}", (x, y, land(x, y) + .06), (1.5 * s, 1.0 * s, .16), (0.60, 0.58, 0.54, 1), yaw=.5 + i, pitch=.05)
    make_lathe("OldTyre", (8.2, 3.2, land(8.2, 3.2)), [(.20, .02), (.31, 0), (.34, .09), (.31, .19), (.20, .17), (.20, .02)], TYRE, segments=18)
    # the fence all round, down at the south where people cut through
    chain_link("Fence_N", (-26, 27), (26, 27), 1.9, -.05, mesh=.36); chain_link("Fence_W", (-26, -13), (-26, 27), 1.9, -.05, mesh=.36); chain_link("Fence_E", (26, 27), (26, -13), 1.9, -.05, mesh=.36); chain_link("Fence_SW", (-26, -13), (-4.5, -13), 1.9, -.05, mesh=.36); chain_link("Fence_SE", (3.0, -13), (26, -13), 1.9, -.05, mesh=.36); placed(lambda: chain_link("Fence_Fallen", (0, 0), (6, 0), 1.9, 0, mesh=.36), (-4.2, -12.8, .14), pitch=1.45, yaw=.1)
    for i in range(24): u = -26 + 2.2 * i; bush(f"FenceBush_N{i}", u, 26.2 + .3 * math.sin(i), .6, .9, 0, (0.30, 0.36, 0.20, 1), i) if i % 3 else None
    for i in range(16): bush(f"FenceBush_W{i}", -25.2, -12 + 2.5 * i, .7, 1.1, 0, (0.28, 0.35, 0.20, 1), i + 30); (bush(f"FenceBush_E{i}", 25.3, -12 + 2.5 * i, .6, .9, 0, (0.34, 0.38, 0.20, 1), i + 60) if i % 2 else None)
    for i, (x, y, h) in enumerate(((-29, 24, 13), (-33, 30, 15), (-30, 14, 12), (-28.5, 6, 11), (-31, -3, 13), (-20, 41, 12), (-8, 47, 10), (-13, 43, 11), (20, 48, 9), (29, 20, 9), (30, 8, 10), (31, -4, 11), (-30, -12, 12), (13, 50, 9), (29, -14, 9))): tree(f"Tree_{i}", x, y, h, h * .34, col=(0.24, 0.30, 0.16, 1), seed=i)
    pole_line("Poles", [(-40, 33, 0), (-15.5, 32, 0), (7, 32, 0), (29, 32, 0), (52, 33, 0)], 9.5, 2.2)
    shed("Shed_A", -24, -13, 36, 3.6, (0.70, 0.68, 0.62, 1), (0.46, 0.44, 0.44, 1)); shed("Brick", -9, 6, 37, 5.2, (0.52, 0.28, 0.22, 1), None, 5, True); shed("Shed_B", 8, 19, 38, 3.2, (0.66, 0.66, 0.62, 1), (0.50, 0.46, 0.42, 1)); shed("Block", 21, 33, 35, 4.4, (0.76, 0.75, 0.72, 1), None, 2)
    def tower():
        [beam(f"WaterTower_Leg_{a}{c}", (a * 3.4, c * 3.4, 0), (a * 2.2, c * 2.2, 14), .30, .30, (0.40, 0.38, 0.38, 1)) for a in (-1, 1) for c in (-1, 1)]
        for z, q in ((4.6, 3.0), (9.4, 2.6)): [beam(f"WaterTower_Ring_{z}{i}", (a * q, c * q, z), (a2 * q, c2 * q, z), .16, .16, (0.40, 0.38, 0.38, 1)) for i, (a, c, a2, c2) in enumerate(((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)))]
        make_cyl("WaterTower_Pipe", (0, 0, 7), .35, 14, (0.44, 0.42, 0.42, 1)); make_lathe("WaterTower_Tank", (0, 0, 13.6), [(0, 0), (2.6, .6), (3.3, 1.2), (3.3, 5.0), (3.6, 5.0), (.3, 6.9), (0, 7.0)], (0.62, 0.60, 0.58, 1), segments=20)
    placed(tower, (24, 46, -.3))
    skyline("Town", -90, 90, 84, 96, seed=4, hmin=4, hmax=9, col=(0.42, 0.38, 0.38, 1), z=-.3, step=9); [ball(f"Treeline_{i}", -88 + 9 * i, 76 + 5 * math.sin(i), 2.5, 5.5, (0.22, 0.26, 0.16, 1), squash=.9, noise=.15, seed=i) for i in range(20)]
    # the street side
    bx("Sidewalk", -60, 60, -18.6, -16, -.4, .06, (0.62, 0.60, 0.56, 1)); bx("Road", -60, 60, -27, -18.6, -.5, -.06, (0.30, 0.30, 0.31, 1)); [bx(f"RoadDash_{i}", -58 + 6 * i, -55.5 + 6 * i, -22.9, -22.75, -.06, -.05, (0.78, 0.70, 0.36, 1)) for i in range(20)]; bx("Sidewalk_S", -60, 60, -30, -27, -.4, .06, (0.62, 0.60, 0.56, 1))
    def far():
        for i, (x0, x1, h, c, r) in enumerate(((-34, -21, 3.6, (0.64, 0.60, 0.52, 1), (0.40, 0.36, 0.34, 1)), (-18, -7, 5.8, (0.54, 0.32, 0.24, 1), None), (-4, 8, 3.4, (0.58, 0.64, 0.64, 1), (0.44, 0.40, 0.38, 1)), (11, 24, 4.6, (0.70, 0.66, 0.56, 1), None), (27, 40, 3.6, (0.60, 0.54, 0.50, 1), (0.36, 0.34, 0.36, 1)))): shed(f"South_{i}", x0, x1, 0, h, c, r, 4, i % 2 == 0)
    placed(far, (3, -32, 0), yaw=math.pi); street_lamp("StreetLamp", 9, -16.6, 0, 7.5, 1.8, yaw=-math.pi / 2); pole_line("PolesS", [(-34, -30.4, 0), (-10, -30.4, 0), (14, -30.4, 0), (38, -30.4, 0)], 9, 2.2)
    out("vacant_lot", gamma=.8)


if __name__ == "__main__": main()
