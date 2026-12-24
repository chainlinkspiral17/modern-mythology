"""The beach where the sand is blue — vol 4 ch 6, "paper cuts", draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol4_story_paper_cuts.json:
  node 29 "There is a beach I visit where the waves crash thick white and the sand is
          blue. Volcanic rock I pack in bags and take home with me. Only the locals
          know of this place and they tend to avoid it. When the sun hits the horizon
          you've never seen anything like it. I only wade out to my knees."
  node 30 "The kelp ropes around my ankles and black green crabs pump across the
          surface sideways. My sun-block lotion is orange and pink"
The look follows vol4_blue_sand_beach.jpg: black rock and kelp on wet blue sand, one
long breaker, a dark headland with firs on the left, sea stacks, the sun low.

North (+y) is the sea and the sunset. The waterline is about y 14, the breaker at
y 30; knee deep is y 19. The headland closes the west side, a lava shelf the east,
a bluff with driftwood the south. The bag of rock and the lotion lie at (1.2, -1.5).
Crabs are animals and are not here. Sea and foam stand still; the game moves them.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_rot_box, make_tube, make_cyl, make_blob, make_soft_box, make_lathe, make_taper_cyl
from _props.stage_kit import *
from _props.stage_kit_b import *

SANDC, ROCKC, FOAM, SEA, KELP = (0.12, 0.17, 0.32, 1), (0.15, 0.15, 0.17, 1), (0.93, 0.95, 0.97, 1), (0.17, 0.33, 0.42, 1), (0.36, 0.31, 0.10, 1)
def lump(x, y): return math.sin(x * .9 + math.sin(y * .7) * 1.3) * math.sin(y * 1.1 + 1.0) * .5 + math.sin(x * 2.3 + y * 1.7) * .25
def sm(a, b, v): v = max(0.0, min(1.0, (v - a) / (b - a))); return v * v * (3 - 2 * v)
def land(x, y):
    z = .75 - .054 * y if y < 26 else -.65 - .10 * (y - 26)
    z += .05 * math.sin(x * .22 + y * .5) + .03 * math.sin(y * 1.9 + x * .12)
    cliff = sm(-24, -44, x + 4.0 * math.sin(y * .16) + (y - 20) * .10 + 2.4 * lump(x * .3, y * .3)); z += cliff * (26 - .18 * max(0, y)) * (1 + .16 * lump(x * .25, y * .25)); z += sm(-15, -27, x + 2 * math.sin(y * .3)) * (1.5 + 1.1 * lump(x * .8, y * .8))
    z += sm(17, 25, x + 2.5 * math.sin(y * .25)) * (1.5 + 1.0 * lump(x * .7, y * .7)) + sm(34, 50, x + 3 * math.sin(y * .2)) * (9 + 3 * lump(x * .2, y * .2))
    return z + sm(-13, -26, y + 2.0 * math.sin(x * .2)) * (8.5 + 1.2 * lump(x * .4, y * .4))
def paint(x, y, z):
    flat_ = .75 - .054 * y if y < 26 else -.65; h = z - flat_; k = .97 + .03 * math.sin(x * 2.1) * math.sin(y * 1.7)
    if h < .45: return shade(SANDC, k * (.78 if y > 5 + 1.4 * math.sin(x * .3) else 1.12))
    if h > 7.5 and y < 60: return shade((0.17, 0.24, 0.15, 1), k)
    return shade(ROCKC, k * (1.0 + .25 * lump(x, y)))
CREST = lambda x: 30 + 1.7 * math.sin(x * .11) + .8 * math.sin(x * .31 + 1)
def sea(x, y):
    z = .0 + .05 * math.sin(x * .5 + y * .9); c = CREST(x); a = 1.0 + .22 * math.sin(x * .19 + 2); d = y - c
    z += 1.75 * a * (math.exp(-(d / 1.25) ** 2) if d < 0 else math.exp(-(d / 3.4) ** 2)); z += .55 * math.exp(-((y - 23.6 - 1.1 * math.sin(x * .16 + 1)) / .9) ** 2) + 1.0 * math.exp(-((y - 45 - 2 * math.sin(x * .09)) / 2.6) ** 2) + .5 * math.exp(-((y - 60) / 4) ** 2)
    return z * (1 if y > 17 else max(.1, (y - 12) / 5))
def seacol(x, y, z, i, j):
    d = y - CREST(x); n = math.sin(x * .55 + math.sin(y * 1.1) * 1.6) * math.sin(y * 2.6 + math.sin(x * .7) * 1.4)
    if -3.4 < d < .9 or y < 15.4 + .7 * math.sin(x * .45) or (abs(y - 23.6 - 1.1 * math.sin(x * .16 + 1)) < 1.0) or (y < 27 and n > .55): return shade(FOAM, .94 + .06 * n)
    return shade(SEA, (.85 if y > 34 else 1.1) + .12 * n + .10 * max(0, z))
def main():
    clear_scene(); rnd = random.Random(5); painted_ground("Land", -62, 62, -36, 44, .8, land, paint, skirt=3)
    xs = [-90 + 3.0 * i for i in range(17)] + [-42 + .5 * i for i in range(169)] + [45 + 3.0 * i for i in range(16)]; ys = [12.6 + .30 * i for i in range(110)] + [46 + 1.4 * i for i in range(19)] + [75, 90, 120, 200, 420]; sheet("Sea", [[(x if y < 100 else x * 5, y, sea(x, y)) for x in xs] for y in ys], seacol); bx("Sea_Bed", -90, 90, 44, 46, -6, -.8, SEA)
    b = Batch("Foam")                                         # the thick white: lumps along the crest and at the foot of it
    for i in range(900): x = rnd.uniform(-46, 46); t = rnd.random(); y = CREST(x) + .5 - 2.6 * t * t; r = rnd.uniform(.12, .34) * (1.2 - .5 * t); b.bush(x, y, sea(x, y) - .4 * r, r, r * rnd.uniform(1.0, 2.4), shade(FOAM, rnd.uniform(.9, 1.0)), n=7, yaw=rnd.random())
    for i in range(170): x = rnd.uniform(-46, 46); y = 23.4 + 1.1 * math.sin(x * .16 + 1) + rnd.uniform(-.6, .4); r = rnd.uniform(.15, .32); b.bush(x, y, sea(x, y) - .08, r, r, FOAM, yaw=rnd.random())
    for cx in (-19, -15, 21, 26):
        for i in range(34): a = rnd.uniform(0, math.tau); r = rnd.uniform(.12, .5); q = rnd.uniform(0, 2.6); b.bush(cx + q * math.cos(a), 25 + q * math.sin(a) * .6, .3 + rnd.uniform(0, 2.4) * (1 - q / 3), r, r * 1.4, FOAM, yaw=a)
    b.done()
    for i in range(6): y = 14.2 - 1.15 * i + .2 * (i % 2); make_tube(f"FoamLace_{i}", [(x, y + .55 * math.sin(x * .37 + i * 1.7) + .25 * math.sin(x * 1.1 + i), land(x, y + .55 * math.sin(x * .37 + i * 1.7) + .25 * math.sin(x * 1.1 + i)) + .012) for x in [-12 + .8 * k for k in range(33)]], .055 - .006 * i, FOAM, segments=5) if i < 4 else None
    R = [(-6.8, 7.5, 1.5), (-8.8, 9.5, 2.0), (-5.2, 9.6, 1.0), (-11, 6.4, 1.7), (-3.2, 11.2, .9), (-.9, 11.6, .7), (-13, 11, 2.4), (-10, 13.5, 1.6), (3.9, 12.4, .8), (8.4, 9.8, 1.1), (10.5, 11.5, 1.6), (14, 8.0, 1.5), (6.0, 2.4, .7), (6.9, 3.1, .45), (-5.6, -1.2, 1.1), (-6.7, -.2, .7), (-8, -5.5, 1.3), (12.5, -2, 1.2), (13.6, -.8, .8), (-1.8, 5.4, .55), (4.8, -8, 1.0), (-14, 17, 2.6), (16, 16.5, 2.2), (-18, 24, 4.0), (21, 25, 3.4), (5.4, 21.5, .9), (-7, 20.8, 1.2)]
    for i, (x, y, r) in enumerate(R):
        rock(f"Rock_{i}", x, y, land(x, y), r, shade(ROCKC, .9 + .06 * (i % 5)), seed=i, squash=.55)
        for k in range(3): a = i * 1.3 + k * 2.1; rock(f"Rock_{i}_{k}", x + r * .85 * math.cos(a), y + r * .8 * math.sin(a), land(x + r * .85 * math.cos(a), y + r * .8 * math.sin(a)), r * (.45 - .08 * k), shade(ROCKC, 1.0 + .07 * k), seed=i * 5 + k, squash=.6)
    for i in range(90): x, y = rnd.uniform(-14, 16), rnd.uniform(-10, 13); rock(f"Cobble_{i}", x, y, land(x, y) - .01, rnd.uniform(.05, .20), shade(ROCKC, rnd.uniform(.9, 1.5)), seed=i, squash=.55)
    def rope(n, pts, r=.028, seed=0):
        q = random.Random(seed); P = [(x, y, land(x, y) + r * .8) for x, y in pts]; make_tube(f"Kelp_{n}", P, r, shade(KELP, q.uniform(.8, 1.1)), segments=6)
        for i in range(1, len(P)):
            x, y, z = P[i]; a = q.uniform(0, math.tau); L = q.uniform(.55, 1.1); c, s = math.cos(a), math.sin(a); ball(f"Kelp_{n}_Bulb_{i}", x + .05 * c, y + .05 * s, z + .03, .045, shade(KELP, 1.15)); X = lambda t, w: (x + c * L * t - s * w, y + s * L * t + c * w); loft(f"Kelp_{n}_Blade_{i}", [[(*X(t, w), land(*X(t, w)) + .012), (*X(t, 0), land(*X(t, 0)) + .05 + .03 * math.sin(t * 9)), (*X(t, -w), land(*X(t, -w)) + .012), (*X(t, 0), land(*X(t, 0)) + .004)] for t, w in ((.05, .015), (.3, .085), (.65, .10), (1.0, .015))], shade(KELP, q.uniform(.75, 1.25)))
    for n in range(16):
        x, y = [(-5.5, 3.6), (-4.2, 2.6), (-3.0, 6.8), (-6.8, 5.2), (1.6, 6.6), (4.2, 8.4), (-2.0, 9.0), (7.5, 6.2), (-9, 2.4), (3.2, 1.6), (9.8, 5.0), (0.2, 10.4), (-1.2, 1.4), (11, 9.5), (-11.5, 3.0), (6.2, 11.2)][n]; a = .3 * math.sin(n * 2.2) + (.0 if n % 3 else 2.7); pts = []
        for i in range(11): pts.append((x, y)); a += .42 * math.sin(n + i * .9); x += .42 * math.cos(a); y += .42 * math.sin(a)
        rope(n, pts, .022 + .008 * (n % 3), n); [rope(f"{n}b", [(p[0] + .10 * math.sin(i), p[1] - .14 - .02 * i) for i, p in enumerate(pts[2:])], .018, n + 40) if n % 2 == 0 else None]
    # driftwood, the way down, the bag of volcanic rock and the orange and pink lotion
    for i, (x, y, L, a, r) in enumerate(((-3.5, -9.5, 5.5, .2, .20), (4.5, -10.4, 4.2, -.3, .16), (0, -11.2, 3.0, 1.1, .12), (9.5, -8.8, 3.6, .7, .15), (-10.5, -10.0, 4.4, -.5, .18))): c, s = math.cos(a), math.sin(a); make_tube(f"Driftwood_{i}", [(x + c * L * t, y + s * L * t + .15 * math.sin(t * 5), land(x + c * L * t, y + s * L * t) + r * .8 + .10 * t) for t in (-.5, -.2, .1, .5)], r, (0.56, 0.52, 0.48, 1), segments=8); [make_tube(f"Driftwood_{i}_Limb_{k}", [(x + c * L * t, y + s * L * t, land(x, y) + r), (x + c * L * t + .4 * s, y + s * L * t - .5 * c * k, land(x, y) + r + .45)], r * .35, (0.52, 0.48, 0.45, 1), segments=6) for k, t in ((1, .2), (-1, -.3))]
    for i in range(16): x, y = 2.5 + 1.2 * math.sin(i * .8), -13.0 - .72 * i; make_rot_box(f"WayDown_{i}", (x, y, land(x, y) + .02), (1.1, .30, .16), (0.44, 0.38, 0.32, 1), yaw=.12 * math.sin(i))
    zb = land(1.2, -1.5); loft("Bag", [[(1.2 + w * c, -1.5 + d * s, zb + h) for c, s in [(math.cos(math.tau * k / 14), math.sin(math.tau * k / 14)) for k in range(14)]] for w, d, h in ((.19, .13, -.01), (.25, .18, .08), (.25, .17, .22), (.21, .13, .33), (.17, .10, .30))], (0.66, 0.60, 0.48, 1)); [rock(f"Bag_Stone_{i}", 1.2 + .10 * math.cos(i * 2.1), -1.5 + .05 * math.sin(i * 2.1), zb + .30, .075, ROCKC, seed=i, squash=.8) for i in range(5)]; [make_tube(f"Bag_Handle_{k}", [(1.07, -1.5 + k * .10, zb + .31), (1.10, -1.5 + k * .16, zb + .46), (1.30, -1.5 + k * .16, zb + .46), (1.33, -1.5 + k * .10, zb + .31)], .012, (0.60, 0.54, 0.42, 1), segments=6) for k in (-1, 1)]; make_cyl("Lotion", (1.62, -1.35, land(1.62, -1.35) + .08), .032, .16, (0.94, 0.50, 0.18, 1), segments=12); make_cyl("Lotion_Cap", (1.62, -1.35, land(1.62, -1.35) + .18), .022, .045, (0.94, 0.46, 0.62, 1), segments=10); [rock(f"Pile_{i}", .72 + .10 * (i % 3), -1.25 + .10 * (i // 3), land(.8, -1.2) + .02, .07, shade(ROCKC, 1.2), seed=i + 60, squash=.7) for i in range(6)]
    for i in range(34): x, y = rnd.uniform(-56, -40), rnd.uniform(-24, 36); fir(f"Fir_{i}", x, y, land(x, y) - .3, rnd.uniform(8, 15), rnd.uniform(1.8, 2.8), seed=i)
    for i in range(16): x = -30 + 4.4 * i; y = -31 + 2 * math.sin(i * 2.3); fir(f"FirS_{i}", x, y, land(x, y) - .3, rnd.uniform(6, 11), rnd.uniform(1.6, 2.4), seed=i + 50)
    for i in range(70): x, y = rnd.uniform(-22, 26), rnd.uniform(-28, -17); grass(f"BluffGrass_{i}", x, y, land(x, y), rnd.uniform(.4, .8), .4, (0.40, 0.42, 0.22, 1), 9, i)
    for i, (x, y, r, s) in enumerate(((-62, 74, 16, .8), (-84, 120, 26, .7), (-34, 100, 6, 1.1), (-28, 104, 3.4, 1.0), (-120, 190, 44, .5), (58, 84, 8, .9), (64, 90, 4.5, 1.3))): make_blob(f"Stack_{i}", (x, y, r * s * .3), r, ROCKC, noise=.22, seed=i, squash=s, rings=8, segments=12)
    out("blue_sand_beach", gamma=.85)


if __name__ == "__main__": main()
