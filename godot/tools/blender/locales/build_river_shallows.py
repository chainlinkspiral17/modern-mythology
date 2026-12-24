"""The river shallows at golden hour — vol 5 prologue, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol5_prelude_arcana_liar_king.json:
  node 6  "Agile child hands feel through bottom silt … tiny body fighting small
          splashing waves at the river’s edge."
  node 9  "making my way to the jetty by way of Rooster’s Perch"
  node 12 "up against the setting golden hour sun"
  node 16 "flames dance across broken water glimmer"
  node 20 "The frog throws his cigarette into the mudflat … dispersing nesting
          oystercatchers, whimbrel and snipe."
Laid out after the painting the scene shows (vol5_prelude_river_shallows.jpg): a
mudflat of ripples and pools running out into a wide river, a grassy bank and
trees on the left, the old jetty standing out from it, the far shore low across
the water. The sun is over the water: +Y here (call it west).
The wreck of the Minstral's Green, a little way along this bank, is its own set
(graustark_wreck / v5_steamship_wreck). The birds are not built: they move.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_blob, make_tube, make_taper_cyl
from _props.stage_kit import *

MUD, WET, SILT, GRASS, WATER = (0.46, 0.36, 0.26, 1), (0.36, 0.30, 0.25, 1), (0.56, 0.46, 0.34, 1), (0.46, 0.46, 0.24, 1), (0.56, 0.60, 0.62, 1)
PILE, PLANK = (0.30, 0.25, 0.21, 1), (0.42, 0.36, 0.30, 1)


def shore(x):
    """where the dry bank begins, on the south; on the left it comes round and runs out north"""
    return -5.5 + 0.8 * math.sin(x * .21) - .5 * math.sin(x * .5 + 1)


def height(x, y):
    d = min(y - shore(x), (x + 13.5 + 1.2 * math.sin(y * .23)) * 1.0)       # metres out from the bank
    if d < 0: return min(2.6, .42 + .20 * -d + .06 * math.sin(x * 1.7 + y)) if d > -9 else 2.25 + .3 * math.sin(x * .3) * math.cos(y * .25)
    bars = .10 * math.sin(y * 1.55 + .8 * math.sin(x * .42) + .25 * x) + .05 * math.sin(y * .7 - x * .31 + 2) + .025 * math.sin(x * 1.9 + y * .6)
    return max(-1.6, .42 - .070 * d + bars * min(1.0, d * .35)) if d < 15 else max(-1.6, -.63 - .1 * (d - 15))


def main():
    clear_scene(); rnd = random.Random(2)
    def tint(x, y, z):
        d = min(y - shore(x), x + 13.5 + 1.2 * math.sin(y * .23))
        if d < -1.2: return shade(GRASS, .9 + .12 * math.sin(x * 2 + y * 3))
        return shade(SILT if z > .16 else MUD if z > .05 else WET, .95 + .06 * math.sin(x * 5 + y * 2))
    painted_ground("Shore", -34, 34, -20, 24, .5, height, tint, skirt=3.0)
    bx("Water_River", -80, 80, -8, 90, -1.8, 0.0, WATER)
    # small waves coming in: long low lips of water, each lying on the water
    for i in range(9):
        y = 1.4 + 1.55 * i + .3 * math.sin(i * 2.1); x0 = -9 + 2.6 * ((i * 5) % 4); L = 8 + 3 * ((i * 3) % 4)
        pts = [(x0 + L * t / 14, y + .45 * math.sin(x0 + t * .55 + i), -.032 + .012 * math.sin(t * .22 * math.pi)) for t in range(15)]; make_tube(f"Wave_{i}", pts, .055, shade(WATER, 1.25), segments=6)
    # the old jetty: out from the left bank across the view
    y = 19.0; x0, x1 = -19.0, 2.4
    k = 0; x = x0
    while x <= x1 + .1:
        for dy in (-.95, .95):
            top = 1.75 + (.35 if k % 3 == 0 else 0) - (.5 if x > 0 else 0); make_taper_cyl(f"Jetty_Pile_{k}_{dy:+.0f}", (x, y + dy, (top - 1.8) / 2), .15, .12, top + 1.8, PILE, segments=8)
        beam(f"Jetty_Cross_{k}", (x, y - 1.15, 1.18), (x, y + 1.15, 1.18), .16, .2, PILE); beam(f"Jetty_Brace_{k}", (x, y - .95, .15), (x, y + .95, 1.1), .08, .14, PILE); x += 2.14; k += 1
    for dy in (-.8, .8): bx(f"Jetty_Stringer_{dy:+.1f}", x0 - 2.5, -.2, y + dy - .09, y + dy + .09, 1.28, 1.48, PILE)
    n = int((-.2 - x0 + 2.4) / .27)
    for i in range(n):
        if i in (31, 32, 47, 58, 59, 60, 66): continue           # boards gone
        make_rot_box(f"Jetty_Stock_Board_{i}", (x0 - 2.4 + i * .27, y, 1.51), (.23, 2.15 + rnd.uniform(-.1, .12), .055), shade(PLANK, rnd.uniform(.85, 1.15)), yaw=rnd.uniform(-.03, .03))
    for i, (x, dy, h) in enumerate(((4.6, .2, 1.5), (5.6, -.7, 1.0), (7.2, .3, 1.75), (8.3, -.2, .7))): make_taper_cyl(f"Jetty_Lost_Pile_{i}", (x, y + dy, (h - 1.8) / 2), .15, .11, h + 1.8, PILE, segments=8)
    # the bank on the left and behind: tussocks, reeds, bushes, trees
    for i in range(60):
        x, y = rnd.uniform(-22, 16), rnd.uniform(-14, 16); d = min(y - shore(x), x + 13.5 + 1.2 * math.sin(y * .23))
        if -5 < d < 1.0: grass(f"Bank_Grass_{i}", x, y, height(x, y), rnd.uniform(.45, .85), .3, shade(GRASS, 1.1), 9, i)
    for i in range(16): x, y = rnd.uniform(-15.5, -12.8), rnd.uniform(-4, 14); grass(f"Reeds_{i}", x, y, height(x, y), rnd.uniform(1.0, 1.5), .35, (0.46, 0.44, 0.24, 1), 9, i + 80)
    for i, (x, y, h, r) in enumerate(((-24, 12, 7.5, 3.0), (-29, 18, 9, 3.6), (-27, 5, 8, 3.2), (-31, -3, 9, 3.5), (-22, -11, 7, 2.8), (-10, -16, 8.5, 3.2), (3, -17.5, 7.5, 3.0), (13, -15, 9, 3.4), (24, -13, 8, 3.2), (-30, 25, 8, 3.2))): tree(f"BankTree_{i}", x, y, h, r, z=height(x, y) if y < 24 else 1.6, col=(0.32, 0.36, 0.20, 1), seed=i)
    for i, (x, y, r) in enumerate(((-18, 8, 1.2), (-19.5, 13, 1.5), (-20, -1, 1.4), (-16.5, -8.5, 1.1), (-4, -11, 1.2), (8, -10.5, 1.3), (17, -10, 1.5))): bush(f"BankBush_{i}", x, y, r, r * 1.2, z=height(x, y) - .1, col=(0.34, 0.38, 0.22, 1), seed=i)
    # stones and shells of mud on the flat, a drowned log to sit on, a root
    for i in range(46):
        x, y = rnd.uniform(-12, 13), rnd.uniform(-5.5, 6.5); r = rnd.choice([.07, .09, .12, .16, .24]); rock(f"Stone_{i}", x, y, height(x, y), r, shade((0.36, 0.31, 0.27, 1), rnd.uniform(.8, 1.2)), seed=i)
    make_tube("Driftwood_Log", [(-5.4, -3.9, .47), (-4.4, -3.5, .52), (-3.3, -3.25, .50), (-2.2, -2.75, .42)], .19, (0.50, 0.44, 0.37, 1), segments=10)
    for i, (a, b) in enumerate((((-5.3, -3.9, .5), (-5.9, -3.5, 1.05)), ((-5.35, -3.95, .5), (-6.0, -4.4, .85)), ((-3.6, -3.3, .55), (-3.3, -3.8, 1.0)))): make_tube(f"Driftwood_Limb_{i}", [a, tuple((p + q) / 2 + .05 for p, q in zip(a, b)), b], .055, (0.50, 0.44, 0.37, 1), segments=7)
    make_tube("Root_Snag", [(5.2, 1.6, -.1), (5.5, 1.9, .35), (6.2, 2.0, .55), (6.6, 2.5, .85)], .07, PILE, segments=7); make_tube("Root_Snag_B", [(5.6, 1.9, .36), (5.5, 2.5, .62), (5.0, 2.8, .7)], .045, PILE, segments=6)
    # the far shore, low
    bx("FarShore", -80, 80, 43, 60, -1, 1.0, (0.36, 0.34, 0.26, 1))
    for i in range(50): x = -68 + 2.8 * i; ball(f"FarTrees_{i}", x, 45.5 + 1.5 * math.sin(i * 1.7), 1.2, 2.4 + .9 * math.sin(i * 2.3), (0.30, 0.32, 0.24, 1), squash=.9, noise=.15, seed=i)
    out("river_shallows")


if __name__ == "__main__": main()
