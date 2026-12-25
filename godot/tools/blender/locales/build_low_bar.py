"""The shadiest bar in the most expensive part of town — vol 5 prologue, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol5_prelude_arcana_john_bar.json:
  node 6 "They go to the shadiest bar in the most expensive part of town. The
          drinks are, would you believe it, overpriced, the seats are leather,
          and the lights are as low as they can possibly go."
  node 7 "Smoke doesn’t hang or linger, it clings like a wild city cat forced to
          the highest gargoyle"
  node 6, 21 a mix of coworkers and best friends: seats for a party round tables.
Laid out after the painting the scene shows (vol5_prelude_low_bar.jpg): the long
bar and its lit bottles on the right, tufted leather booths on the left, club
chairs at small round tables, tall windows at the far end.
Room x -5.6..5.6, y 0..15, 3.4 m high. The street door is in the south wall.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, make_cyl, make_rot_box, make_lathe, make_soft_box, make_tube, make_blob
from _props.stage_kit import *

PANEL, PANEL_DK, BRASS = (0.24, 0.15, 0.11, 1), (0.16, 0.10, 0.08, 1), (0.64, 0.48, 0.22, 1)
LEATHER, LEATHER_BK, GLOW = (0.30, 0.13, 0.08, 1), (0.16, 0.13, 0.12, 1), (0.98, 0.72, 0.34, 1)
X, D, H = 5.6, 15.0, 3.4


def candle(name, x, y, z):
    make_lathe(name, (x, y, z), [(0, 0), (.04, 0), (.048, .05), (.042, .09), (0, .09)], (0.92, 0.55, 0.22, 1), segments=12)


def club_chair(name, x, y, yaw):
    c, s = math.cos(yaw), math.sin(yaw); P = lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, z)
    make_soft_box(f"{name}_Seat", P(0, -.03, .33), (.56, .60, .26), LEATHER, yaw=yaw, round=.25, puff=.08)
    for k in range(9):                                    # the tub back, a ring of upright pads
        a = math.radians(-20 + 220 * k / 8); make_soft_box(f"{name}_Tub_{k}", P(math.cos(a) * .36, math.sin(a) * .34 + .02, .42 + .06 * math.sin(max(0, a))), (.12, .24, .62 + .12 * math.sin(max(0, a))), LEATHER, yaw=yaw + a, round=.3)
    for u in (-.24, .24):
        for v in (-.24, .24): make_cyl(f"{name}_Leg_{u:+.0f}{v:+.0f}{u}{v}", P(u, v, .10), .022, .20, PANEL_DK, segments=8)


def booth(name, y0, y1):
    """a U of tufted leather against the west wall, open to the room"""
    x0 = -X; d = 1.95
    def pad(nm, a, b, c, dd): 
        cx, cy = (a + b) / 2, (c + dd) / 2; make_soft_box(f"{name}_{nm}_Seat", (cx, cy, .33), (b - a, dd - c, .26), LEATHER, round=.16, puff=.05)
    bx(f"{name}_Plinth_W", x0, x0 + .60, y0, y1, 0, .22, PANEL_DK); bx(f"{name}_Plinth_S", x0 + .6, x0 + d, y0 + .08, y0 + .62, 0, .22, PANEL_DK); bx(f"{name}_Plinth_N", x0 + .6, x0 + d, y1 - .62, y1 - .08, 0, .22, PANEL_DK)
    pad("W", x0 + .16, x0 + .70, y0 + .1, y1 - .1); pad("S", x0 + .66, x0 + d, y0 + .14, y0 + .66); pad("N", x0 + .66, x0 + d, y1 - .66, y1 - .14)
    n = int((y1 - y0) / .27)
    for i in range(n): w = (y1 - y0) / n; make_soft_box(f"{name}_Tuft_W_{i}", (x0 + .11, y0 + w * (i + .5), .84), (.22, w * .99, .82), LEATHER, round=.35)
    m = int(d / .27)
    for i in range(m):
        w = d / m
        for nm, y in (("S", y0 + .06), ("N", y1 - .06)): make_soft_box(f"{name}_Tuft_{nm}_{i}", (x0 + w * (i + .5), y, .76 if i > m - 3 else .84), (w * .99, .20, .66 if i > m - 3 else .82), LEATHER, round=.35)
    round_table(f"{name}_Table", x0 + 1.42, (y0 + y1) / 2, .50, .62, PANEL, BRASS); candle(f"{name}_Candle", x0 + 1.50, (y0 + y1) / 2 + .1, .62); tumbler(f"{name}_Glass", x0 + 1.25, (y0 + y1) / 2 - .16, .62, (.80, .50, .20, .8)); tumbler(f"{name}_Glass_B", x0 + 1.62, (y0 + y1) / 2 - .22, .62, (.80, .50, .20, .8))


def main():
    clear_scene()
    wn = [(-3.7, .35, 3.0, 1.9), (0.0, .35, 3.0, 2.9), (3.7, .35, 3.0, 1.9)]
    room("Bar", -X, X, 0, D, H, PANEL, (0.24, 0.15, 0.11, 1), shade(PANEL, 1.15), {"N": wn, "S": [(1.6, 0, 2.3, 1.1)]}, base=PANEL_DK, boards=.16, seam=(.14, .09, .07, 1))
    for i, (c, a, b, w) in enumerate(wn):
        window(f"Win_{i}", "N", D, c, a, b, w, PANEL_DK, cols=3 if w > 2 else 2, rows=2)
        for k in (-1, 1): curtain(f"Drape_{i}{k:+d}", "N", D, c + k * (w / 2 + .05) - .26, c + k * (w / 2 + .05) + .26, .02, 3.18, (0.20, 0.09, 0.08, 1), folds=4, depth=.07)
    # wainscot, rails and pilasters: the panelling of a room with money in it
    for side, at, a0, a1 in (("W", -X, 0, D), ("E", X, 0, D), ("S", 0, -X, 1.0), ("S", 0, 2.2, X)):
        n = max(1, int((a1 - a0) / 1.25)); w = (a1 - a0) / n
        for i in range(n):
            u = a0 + i * w
            flat(f"Pilaster_{side}_{a0:.0f}_{i}", side, at, u, u + .14, 0, .07, 0, H, PANEL_DK)
            for z0, z1 in ((.25, .95), (1.15, 2.85)): flat(f"Panel_{side}_{a0:.0f}_{i}_{z0}", side, at, u + .26, u + w - .12, 0, .03, z0, z1, shade(PANEL, 1.18))
        flat(f"Rail_{side}_{a0:.0f}", side, at, a0, a1, 0, .06, 1.0, 1.08, PANEL_DK); flat(f"Cornice_{side}_{a0:.0f}", side, at, a0, a1, 0, .16, H - .26, H, PANEL_DK)
    flat("Cornice_N", "N", D, -X, X, 0, .16, H - .2, H, PANEL_DK)
    for i in range(4): bx(f"CeilingBeam_Y{i}", -4.2 + 2.8 * i - .11, -4.2 + 2.8 * i + .11, 0, D, H - .16, H, PANEL_DK)
    for i in range(6): bx(f"CeilingBeam_X{i}", -X, X, 1.3 + 2.5 * i - .11, 1.3 + 2.5 * i + .11, H - .16, H, PANEL_DK)
    door("StreetDoor", "S", 0, 1.6, PANEL_DK, w=1.1, h=2.3, frame=BRASS)
    # the bar, y 3..12.4
    b0, b1 = 3.0, 12.4
    bx("Bar_Body", 3.02, 3.55, b0, b1, 0, 1.04, PANEL); bx("Bar_Top", 2.76, 3.66, b0 - .1, b1 + .1, 1.04, 1.11, PANEL_DK); bx("Bar_Kick", 2.98, 3.02, b0, b1, 0, .12, PANEL_DK); bx("Bar_UnderGlow", 2.90, 3.02, b0 + .1, b1 - .1, 1.0, 1.035, GLOW)
    bx("Bar_Return", 3.55, X, b1 - .5, b1, 0, 1.04, PANEL); bx("Bar_Return_Top", 3.60, X, b1 - .62, b1 + .1, 1.04, 1.11, PANEL_DK)
    for i in range(10): bx(f"Bar_Panel_{i}", 2.985, 3.02, b0 + .12 + .93 * i, b0 + .92 + .93 * i, .2, .92, shade(PANEL, 1.2))
    rod("Bar_FootRail", (2.80, b0, .20), (2.80, b1, .20), .028, BRASS)
    for i in range(8): rod(f"Bar_FootRail_Post_{i}", (2.80, b0 + .3 + 1.26 * i, .20), (3.02, b0 + .3 + 1.26 * i, .20), .014, BRASS)
    for i in range(9):
        y = b0 + .65 + 1.02 * i; n = f"Stool_{i}"; make_lathe(n, (2.38, y, 0), [(0, 0), (.23, 0), (.22, .03), (.035, .07), (.035, .66), (.20, .70), (.225, .76), (.21, .82), (0, .84)], LEATHER, segments=16)
        for k in range(7): a = math.radians(105 + 150 * k / 6); make_soft_box(f"{n}_Back_{k}", (2.38 + math.cos(a) * .22, y + math.sin(a) * .22, .96), (.05, .12, .34), LEATHER_BK, yaw=a, round=.3)
        make_tube(f"{n}_Ring", [(2.38 + math.cos(t * math.tau / 16) * .17, y + math.sin(t * math.tau / 16) * .17, .27) for t in range(17)], .013, BRASS)
    # the back bar: cupboards, a mirror, four lit shelves of bottles between pilasters
    bx("BackBar_Base", 5.02, X, b0, b1 - .7, 0, .98, PANEL); bx("BackBar_Counter", 4.98, X, b0, b1 - .7, .98, 1.03, PANEL_DK); bx("BackBar_Mirror", 5.50, X, b0, b1 - .7, 1.03, 2.85, (0.46, 0.36, 0.26, 1)); bx("BackBar_Hood", 5.05, X, b0, b1 - .7, 2.85, H - .1, PANEL_DK)
    posts = [b0 + (b1 - .7 - b0) * i / 5 for i in range(6)]
    for i, y in enumerate(posts): bx(f"BackBar_Post_{i}", 5.12, X, y - .08, y + .08, 1.03, 2.85, PANEL_DK)
    rnd = random.Random(3); tints = [(.62, .34, .12, 1), (.74, .50, .20, 1), (.24, .34, .20, 1), (.70, .62, .44, 1), (.46, .18, .10, 1)]
    for s, z in enumerate((1.03, 1.52, 1.96, 2.40)):
        if s: bx(f"BackBar_Shelf_{s}", 5.22, X, b0, b1 - .7, z - .035, z, PANEL); bx(f"BackBar_Glow_{s}", 5.46, 5.50, b0 + .1, b1 - .8, z, z + .05, GLOW)
        y = b0 + .18
        while y < b1 - .85:
            if all(abs(y - p) > .13 for p in posts) and rnd.random() < .92: bottle(f"BackBar_Stock_{s}_{y:.2f}", 5.33, y, z, rnd.choice(tints), h=rnd.uniform(.25, .35), r=.043)
            y += .115
    for i, y in enumerate((4.1, 6.3, 8.4, 10.7)): candle(f"Bar_Candle_{i}", 3.35, y, 1.11); tumbler(f"Bar_Glass_{i}", 3.02, y + .5, 1.11, (.80, .50, .20, .8))
    # the booths, the club chairs
    for i, (a, b) in enumerate(((1.2, 4.0), (4.6, 7.4), (8.0, 10.8))): booth(f"Booth_{i}", a, b)
    bx("Side_Table", -5.55, -5.05, .35, .85, 0, .66, PANEL_DK); table_lamp("Side_Lamp", -5.30, .60, .66, .62, (.96, .66, .34, 1), BRASS)
    for t, (x, y, turn) in enumerate(((-.9, 12.6, .3), (2.5, 13.9, 1.1), (-4.0, 12.9, -.4), (-.3, 2.3, .5))):
        round_table(f"Lounge_Table_{t}", x, y, .38, .58, PANEL, BRASS); candle(f"Lounge_Candle_{t}", x, y, .58)
        for k in range(2 if t in (1, 3) else 3): a = turn + k * math.tau / (2 if t in (1, 3) else 3); club_chair(f"Lounge_Chair_{t}{k}", x + math.cos(a) * .92, y + math.sin(a) * .92, a - math.pi / 2)
    for i, y in enumerate((3.195, 6.945, 9.445)): frame(f"Picture_W{i}", "W", -X, y, 2.05, .95, .80, BRASS, (0.22, 0.20, 0.18, 1))
    frame("Picture_S", "S", 0, -2.23, 2.05, 1.02, 1.1, BRASS, (0.22, 0.20, 0.18, 1))
    for i, (side, at, u) in enumerate((("W", -X, 4.3), ("W", -X, 7.7), ("W", -X, 11.2), ("S", 0, -.6), ("S", 0, 3.4))):
        P = lambda d, z: {"W": (at + d, u, z), "S": (u, at + d, z)}[side]
        rod(f"Sconce_{i}_Arm", P(.05, 1.95), P(.17, 2.0), .014, BRASS); make_lathe(f"Sconce_{i}_Shade", P(.17, 2.0), [(.085, 0), (.055, .16), (.045, .16), (.075, 0)], (.92, .60, .30, 1), segments=14, loop=True); ball(f"Sconce_{i}_Bulb", *P(.17, 2.06), .028, GLOW)
    make_cyl("Ceiling_Rose", (.0, 7.4, H - .10), .9, .12, BRASS, segments=28); make_lathe("Ceiling_Lamp", (0, 7.4, H - .42), [(0, 0), (.35, .05), (.62, .18), (.66, .27), (0, .27)], (.80, .46, .20, 1), segments=24)
    rug("Runner", -1.5, 1.1, 3.6, 11.0, (0.34, 0.15, 0.12, 1), (0.20, 0.10, 0.08, 1)); plant("Palm", -5.0, 14.3, h=1.9, r=.65, pot=PANEL_DK, leaf=(.18, .26, .16, 1), seed=2)
    make_tube("Coat_Stand", [(4.9, .7, 0), (4.9, .7, 1.8)], .025, PANEL_DK, segments=8); make_cyl("Coat_Stand_Foot", (4.9, .7, .02), .24, .04, PANEL_DK, segments=14)
    for k in range(5): a = k * math.tau / 5; rod(f"Coat_Stand_Hook_{k}", (4.9, .7, 1.7), (4.9 + math.cos(a) * .18, .7 + math.sin(a) * .18, 1.82), .012, BRASS)
    # outside: the lit towers of the dear end of town
    skyline("Town", -40, 40, D + 24, D + 30, seed=5, hmin=9, hmax=30, col=(0.20, 0.20, 0.25, 1), z=-10, step=6, lit=(0.86, 0.66, 0.36, 1)); bx("Town_Street", -60, 60, D + 4, D + 60, -10.2, -10, (0.16, 0.16, 0.18, 1))
    out("low_bar", gamma=.55)


if __name__ == "__main__": main()
