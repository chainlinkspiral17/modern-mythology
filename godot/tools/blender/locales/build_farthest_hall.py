"""The farthest hall, TIDE POOL and the Old Player's stool — vol 8, chapters 30 to 37,
draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from:
  vol8_ch30_new_inquiry 137  "the light on the screens was a single soft green on black,
                             and the cabinets were wood, real wood, with veneer peeling
                             at the corners and cigarette burns on the control panels"
  same 141, 143, 144         "at the very end, in the last hall, in the dark, there was
                             one cabinet with its screen lit"; "fake woodgrain with a
                             black-and-blue side panel … a marquee across the top with a
                             crab on it"; "A joystick worn to the bare metal. A single red
                             button. A coin slot with a sticker over it"
  same 164                   the Dreamer sits "on the floor beside his stool, with its
                             back against the next cabinet over"
  vol8_ch33_one_point 60     beside the red button "on the left, a smaller one, square,
                             white once, yellowed now"
  same 84, 100               "there was only one stool"; the readers stand "at the far end
                             of the farthest hall in the dark, a long way back, in rows"
  vol8_ch36_dreamer 8        "a tall wooden box with a crab painted on the top"
Laid out after vol8_farthest_hall.jpg: TIDE POOL near on the left, a checked floor, the
hall running off into the dark. The painting opens the left side on a porch rail and a
harbour with a lighthouse, puts stools at other cabinets and lights other screens; the
text has a hall inside a library without end, one stool, one lit screen. The set
follows the text: a wall on the left, the others dark.

Hall x -2.6..2.6, y 0 (the very end) .. 24, 3.3 m high; the next hall goes on beyond.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_cyl, make_rot_box, make_tube, make_lathe
from _props.stage_kit import *
from _props.stage_kit_b import Batch, placed, plate
from _props.stage_kit_c8 import *

WALL, WAINS, FL_A, FL_B = (0.34, 0.40, 0.36, 1), (0.34, 0.25, 0.18, 1), (0.52, 0.55, 0.48, 1), (0.27, 0.31, 0.28, 1)
WOODS = [(0.44, 0.29, 0.18, 1), (0.38, 0.24, 0.15, 1), (0.48, 0.33, 0.21, 1), (0.34, 0.23, 0.16, 1)]
BLUE, BLACKB, PHOS = (0.36, 0.47, 0.62, 1), (0.11, 0.13, 0.17, 1), (0.42, 0.90, 0.52, 1)
X, D, H = 2.6, 24.0, 3.3


def tide_pool():
    w = .66; k = w / 2
    wave = [([(-.38, .02), (.30, .02), (.30, .34), (.12, .44), (-.10, .30), (-.38, .46)], BLACKB), ([(-.38, 1.25), (-.16, 1.12), (.02, 1.30), (.0, 1.52), (.20, 1.62), (.20, 1.74), (-.36, 1.74)], BLACKB)]
    crab = [([(-.20, .72), (-.12, .84), (.06, .86), (.16, .76), (.10, .64), (-.12, .62)], BLACKB), ([(-.22, .86), (-.30, .98), (-.24, 1.08), (-.18, .98), (-.12, 1.04), (-.12, .92)], BLACKB), ([(.10, .86), (.14, .98), (.20, .92), (.26, 1.0), (.28, .86), (.20, .80)], BLACKB)]
    arcade("TidePool", -1.72, 2.55, 0, (0.46, 0.31, 0.19, 1), BLUE, art=wave + crab, marquee=(0.34, 0.50, 0.62, 1), screen=(0.05, 0.10, 0.07, 1), panel=(0.30, 0.22, 0.16, 1), trim=(0.62, 0.55, 0.42, 1), buttons=0, stick=CHROME)


def main():
    clear_scene(); rnd = random.Random(4)
    # the hall: wainscot, dark green plaster, pilasters every four metres, a coffered ceiling, tiles nobody has worn
    room("Hall", -X, X, 0, D, H, WALL, (0.30, 0.33, 0.30, 1), (0.28, 0.30, 0.28, 1), {"N": [(0, 0, 2.6, 2.4)]}, base=shade(WAINS, .8)); checker("Tiles", -X, X, 0, D, .52, FL_A, FL_B)
    for side, at, a0, a1 in (("W", -X, 0, D), ("E", X, 0, D), ("S", 0, -X, X), ("N", D, -X, -1.35), ("N", D, 1.35, X)): flat(f"Wains_{side}{a0:.0f}", side, at, a0, a1, 0, .035, .13, 1.0, WAINS); flat(f"WainsRail_{side}{a0:.0f}", side, at, a0, a1, 0, .06, 1.0, 1.07, shade(WAINS, .8)); flat(f"Cornice_{side}{a0:.0f}", side, at, a0, a1, 0, .12, H - .18, H, shade(WAINS, .75))
    for i in range(7):
        y = .15 + 3.95 * i
        for s in (-1, 1): bx(f"Pilaster_{i}{s:+d}", s * X, s * (X - .14), y - .14, y + .14, 0, H, shade(WAINS, .85))
        bx(f"Beam_{i}", -X, X, y - .10, y + .10, H - .24, H, shade(WAINS, .75))
    for n, a in (("L", (-1.35, -1.2, 0, 2.75)), ("R", (1.2, 1.35, 0, 2.75)), ("T", (-1.2, 1.2, 2.6, 2.75))): bx(f"Arch_{n}", a[0], a[1], D - .04, D + .24, a[2], a[3], shade(WAINS, .8))
    # the wall behind the very end: a plain panelled wall, and the last lamp
    for i in range(4): flat(f"EndPanel_{i}", "S", 0, -2.4 + 1.24 * i, -1.42 + 1.24 * i, 0, .03, 1.25, 2.95, shade(WALL, 1.08))
    # TIDE POOL, turned a little into the hall, and its one stool
    placed(tide_pool, (0, 0, 0))
    from _props.geometry import bpy
    if bpy:                                                                               # turn it about its own middle: front to the south-east
        a = math.radians(-112); c, s = math.cos(a), math.sin(a)
        def screen():
            q = lambda u, f: (u, .10 - .12 * f + .040, 1.075 + .425 * f)
            g = lambda n, pts, r=.0045: make_tube(f"TidePool_Glow_{n}", [q(*p) for p in pts], r, PHOS, segments=4)
            g("Sand", [(-.22, .24), (-.16, .22), (-.08, .25), (.02, .21), (.10, .24), (.22, .22)]); g("WeedL", [(-.20, .24), (-.18, .36), (-.21, .48), (-.18, .58)]); g("WeedR", [(.19, .23), (.17, .38), (.20, .50)]); g("RockR", [(.06, .23), (.09, .32), (.15, .33), (.18, .23)]); g("Body", [(-.04, .33), (-.02, .38), (.03, .38), (.05, .33), (.03, .29), (-.02, .29), (-.04, .33)], .007)
            for k in (-1, 1): g(f"Claw{k}", [(.005 + k * .04, .35), (.005 + k * .075, .41), (.005 + k * .06, .46), (.005 + k * .05, .43)]); g(f"LegA{k}", [(.005 + k * .04, .31), (.005 + k * .08, .29)]); g(f"LegB{k}", [(.005 + k * .035, .30), (.005 + k * .065, .26)])
            g("Star", [(.10, .66), (.12, .70), (.14, .66), (.12, .62), (.10, .66)]); g("Score", [(-.10, .85), (.10, .85)], .008); g("HighScore", [(-.07, .80), (.07, .80)], .005)
            lf = lambda n, p, c, x=0: plate(f"TidePool_Crab_{n}", [(x + u, .2385, z) for u, z in p], .008, c); O = (0.80, 0.42, 0.24, 1); lf("Shell", [(-.10, 1.68), (-.06, 1.715), (.06, 1.715), (.10, 1.68), (.05, 1.65), (-.05, 1.65)], O)
            for k in (-1, 1): lf(f"Claw{k}", [(k * .10, 1.69), (k * .16, 1.735), (k * .19, 1.70), (k * .13, 1.67)], O)
            bx("TidePool_RedButton", -.145, -.10, .285, .33, 1.00, 1.022, (0.76, 0.14, 0.12, 1)); bx("TidePool_TwoPlayers", -.058, -.03, .295, .323, 1.00, 1.017, (0.80, 0.74, 0.54, 1)); bx("TidePool_Sticker", -.055, .055, .352, .36, .615, .655, (0.78, 0.74, 0.60, 1)); bx("TidePool_BareMetal", .09, .17, .27, .36, 1.003, 1.010, CHROME); [bx(f"TidePool_Peel_{k:+d}", k * .335, k * .30, .30, .325, .02, .22, (0.66, 0.54, 0.38, 1)) for k in (-1, 1)]
        placed(screen, (-1.72, 2.55, 0))
        for o in bpy.data.objects:
            if o.name.startswith("TidePool"):
                for v in o.data.vertices: x, y = v.co.x + 1.72, v.co.y - 2.55; v.co.x, v.co.y = -1.72 + x * c - y * s, 2.55 + x * s + y * c
                o.data.update()
    wood_stool("Stool", -.80, 2.18, (0.44, 0.40, 0.36, 1), .66, .18, (0.34, 0.22, 0.17, 1))
    # the others: wood, dark, their veneer going; the next one over is within arm's reach
    ys = [3.78] + [4.86 + 1.02 * i for i in range(18)]; tint = [(0.30, 0.36, 0.42, 1), (0.42, 0.34, 0.26, 1), (0.32, 0.38, 0.30, 1), (0.44, 0.28, 0.24, 1)]
    for i, y in enumerate(ys):
        if any(abs(y - (.15 + 3.95 * j)) < .0 for j in range(7)) or y > 23.2: continue
        w = WOODS[i % 4]; arcade(f"Cab_W{i}", -2.12, y, -math.pi / 2, w, shade(w, .92), art=[([(-.30, .30), (.24, .30), (.24, .78), (-.30, .78)], shade(tint[i % 4], .8)), ([(-.24, 1.15), (-.02, 1.15), (-.06, 1.48), (-.24, 1.60)], tint[(i + 1) % 4])], marquee=tint[(i * 3 + 1) % 4], trim=shade(w, 1.35), buttons=1 + i % 2, h=1.70 + .05 * (i % 3), screen=(0.09, 0.13, 0.11, 1), stick=IRON)
    for i in range(21):
        y = 1.55 + 1.05 * i; w = WOODS[(i * 3 + 1) % 4]
        arcade(f"Cab_E{i}", 2.12, y, math.pi / 2, w, shade(w, .9), art=[([(-.32, .16), (.22, .16), (.26, .70), (-.32, .90)], tint[(i + 2) % 4])], marquee=tint[(i + 3) % 4], trim=shade(w, 1.35), buttons=1 + (i + 1) % 3, h=1.68 + .06 * (i % 2), screen=(0.09, 0.13, 0.11, 1), stick=IRON)
    # dim shades overhead, all the way back
    for i in range(6): pendant(f"Shade_{i}", 0, 2.2 + 3.95 * i, 2.55, H - .24, (0.30, 0.34, 0.30, 1), .20, (0.62, 0.60, 0.44, 1))
    # the hall before it: a colour or two more, just as dark
    bx("Next_Floor", -4, 4, D + .2, D + 16, -.12, 0, (0.28, 0.31, 0.29, 1)); checker("Next_Tiles", -4, 4, D + .2, D + 14, .52, FL_A, FL_B); bx("Next_Ceiling", -4, 4, D + .2, D + 16, H, H + .1, (0.24, 0.26, 0.24, 1)); bx("Next_W", -4.2, -4, D + .2, D + 16, 0, H, WALL); bx("Next_E", 4, 4.2, D + .2, D + 16, 0, H, WALL); bx("Next_N", -4, 4, D + 14, D + 14.2, 0, H, shade(WALL, .7)); bx("Next_Way", -1, 1, D + 13.95, D + 14, 0, 2.6, (0.10, 0.12, 0.12, 1))
    for i in range(11): y = D + 1.1 + 1.12 * i; [arcade(f"Next_{s:+d}{i}", s * 1.9, y, s * math.pi / 2, WOODS[(i + s) % 4], shade(tint[(i + s) % 4], .9), marquee=tint[i % 4], buttons=2) for s in (-1, 1)]
    bx("Next_SkinL", -4, -1.2, D + .2, D + .24, 0, H, WALL); bx("Next_SkinR", 1.2, 4, D + .2, D + .24, 0, H, WALL)
    out("farthest_hall", gamma=.72)


if __name__ == "__main__": main()
