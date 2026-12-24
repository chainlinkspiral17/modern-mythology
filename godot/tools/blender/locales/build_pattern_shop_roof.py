"""The roof of the pattern shop — vol 8, chapters 12, 17, 19, 20 and 38, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from:
  vol8_ch12_shift_change 139  "he climbed the iron stair on the outside of the pattern shop
                             to the flat roof, with a stub of chalk, and sat on an upturned
                             bucket and counted the birds on the stacks. There were seven
                             stacks."
  same 141                   "The chalk marks went back across the tar in rows … faded to
                             nothing at the far edge"
  vol8_ch18_last_ghost 44    "the flat roof of a long low building"
  vol8_ch20_count 10, 11     "Below him in the yard the dead cranes … and the long roof of
                             the casting house, and the chained gate. Down on Tannery Street
                             a door opened"; 12 the first number "in the corner by the stair"
  same 153, 155              "On the seventh stack. The tall one. The one nearest the bend …
                             across the whole width of the yard"
  vol8_ch20_count_b 7, 20, 59  the pump, Tannery Street going up the slope, Cinder Row past
                             the rail yard, the church on its hill; the water-tower clock
  vol8_ch38_goodbyes_c 12    the rail-yard road, the signal box and the coal tipple
Laid out after vol8_pattern_shop_roof.jpg: the brick head-house on the left with the stair
beside it, the chimneys against the sky, the river's bend and the rail yard on the right,
vents and a skylight. The painting stands seven short chimneys on the parapet itself; the
text has seven tall stacks across the yard, and the set follows the text. Ravens are not
built: their number is the story, from none to sixty-eight.

The roof is x -13..13, y -4.5..4.5, its tar at z 0, the yard at -6.4. The yard, the stacks
and the casting house lie north (+y), the street, the pump and the town south, the hill with
the church north-west, the rail yard and the river's bend east.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_cyl, make_rot_box, make_tube, make_lathe, make_taper_cyl, make_prism
from _props.stage_kit import *
from _props.stage_kit_b import loft, placed, plate, rubble, pole_line, fence_wire, post_lamp, fir, sheet
from _props.stage_kit_c8 import *

TAR, BRICK, IR, SLATE, CHALK = (0.27, 0.27, 0.29, 1), (0.44, 0.29, 0.24, 1), (0.26, 0.26, 0.28, 1), (0.30, 0.31, 0.35, 1), (0.88, 0.88, 0.84, 1)
RX, RY, G = 13.0, 4.5, -6.4


def hill(x, y):
    """the land round the works: flat by the yard, Cinder Hill to the north-west, Tannery Street's slope to the south-west"""
    a = 24 * math.exp(-(((x + 74) / 34) ** 2 + ((y - 78) / 40) ** 2)); b = 9 * (1 / (1 + math.exp((x + 30) / 9))) * (1 / (1 + math.exp((y + 8) / 7))); c = 16 * (1 / (1 + math.exp(-(y - 150) / 14))) + 13 * (1 / (1 + math.exp((y + 130) / 14))); return G - .35 + a + b + c


def house(b, x, y, w, d, h, yaw, wall_c, lit=0, z=None):
    z = hill(x, y) if z is None else z; b.box(x, y, z - 1.5, w, d, h + 1.5, wall_c, yaw=yaw); b.roof(x, y, z + h, w + .5, d + .5, w * .34 if w < d else d * .34, SLATE, yaw=yaw); c, s = math.cos(yaw), math.sin(yaw); b.box(x + c * w * .3, y + s * w * .3, z + h + .6, .6, .6, 1.8, shade(BRICK, .9), yaw=yaw)
    for k in (-1, 1):
        for j in range(2 if h > 4 else 1): b.box(x + c * k * w * .24 - s * (-d / 2 - .03), y + s * k * w * .24 + c * (-d / 2 - .03), z + 1.0 + 2.3 * j, .8, .08, 1.1, (0.94, 0.74, 0.42, 1) if (lit >> (k > 0)) & 1 else (0.20, 0.22, 0.27, 1), yaw=yaw); b.box(x + c * k * w * .24 - s * (d / 2 + .03), y + s * k * w * .24 + c * (d / 2 + .03), z + 1.0 + 2.3 * j, .8, .08, 1.1, (0.94, 0.74, 0.42, 1) if lit & 1 else (0.20, 0.22, 0.27, 1), yaw=yaw)


def main():
    clear_scene(); rnd = random.Random(20)
    # the building under your feet and its tar
    bx("Shop_Body", -RX, RX, -RY, RY, G - .5, -.12, BRICK); bx("Roof_Tar", -RX + .3, RX - .3, -RY + .3, RY - .3, -.12, 0, TAR); t = Batch("Roof_Sheets")
    for i in range(18):
        for j in range(6): x, y = -RX + 1.05 + 1.40 * i, -RY + 1.0 + 1.42 * j; slab(t, x - .69, x + .69, y - .70, y + .70, 0, .010, shade(TAR, rnd.uniform(.88, 1.12)))
    t.done()
    for n, a in (("N", (-RX, RX, RY - .32, RY)), ("S1", (-9.0, RX, -RY, -RY + .32)), ("S2", (-RX, -10.4, -RY, -RY + .32)), ("E", (RX - .32, RX, -RY, RY)), ("W", (-RX, -RX + .32, -RY, RY))): h = .62 if n != "S1" else .40; bx(f"Parapet_{n}", *a, -.12, h, shade(BRICK, .92)); bx(f"Parapet_{n}_Cap", a[0] - .05, a[1] + .05, a[2] - .05, a[3] + .05, h, h + .09, (0.40, 0.38, 0.38, 1))
    w = Batch("Shop_Windows")
    for i in range(12):
        for s in (-1, 1): x = -11.9 + 2.16 * i; (None if (s < 0 and -11 < x < -8.5) else (slab(w, x - .55, x + .55, s * (RY + .05), s * RY, G + 1.2, G + 3.0, (0.22, 0.24, 0.28, 1)), slab(w, x - .55, x + .55, s * (RY + .05), s * RY, G + 3.9, G + 5.4, (0.22, 0.24, 0.28, 1)), slab(w, x - .65, x + .65, s * (RY + .10), s * RY, G + 1.05, G + 1.2, shade(BRICK, 1.3))))
    w.done()
    # the iron stair up the outside of the south wall, arriving at the gap in the parapet
    n = 26; x0, x1 = -9.3, -2.2
    for i in range(n): f = (i + .5) / n; x = x1 + (x0 - x1) * f; z = G + (0 - G) * (i + 1) / n; bx(f"Stair_Tread_{i}", x - .15, x + .15, -RY - 1.05, -RY - .10, z - .04, z, IR)
    bx("Stair_Landing", -10.45, x0 + .05, -RY - 1.05, -RY, -.05, .0, IR)
    for y in (-RY - 1.05, -RY - .10): beam(f"Stair_String_{y:.1f}", (x1 + .1, y, G + .05), (x0, y, -.12), .05, .24, IR)
    y = -RY - 1.05; beam("Stair_Rail", (x1 + .1, y, G + 1.1), (x0, y, .95), .04, .04, IR); [rod(f"Stair_Baluster_{i}", (x1 + (x0 - x1) * f, y, G - G * f), (x1 + (x0 - x1) * f, y, G - G * f + 1.0), .016, IR) for i, f in enumerate([k / 8 for k in range(9)])]; rod("Stair_LandRail", (x0, y, .95), (-10.45, y, .95), .022, IR); rod("Stair_LandRail2", (-10.45, y, .95), (-10.45, -RY, .95), .022, IR); [rod(f"Stair_LandPost_{i}", (-10.45, yy, -.05), (-10.45, yy, .95), .022, IR) for i, yy in enumerate((y, -RY))]; [rod(f"Stair_Leg_{i}", (x, -RY - 1.0, G), (x, -RY - 1.0, -.1 if i else -.05), .05, IR) for i, x in enumerate((-10.4, -9.2))]
    # the brick head-house (the hoist's), its shut door, its lamp bracket
    bx("Head_Body", -12.6, -9.9, .4, 3.9, 0, 2.9, BRICK); bricks("Head_BricksS", "N", .4, -12.6, -9.9, 0, 2.86, BRICK, [(-11.1, 0, 2.05, 1.05)], seed=1); bricks("Head_BricksE", "W", -9.9, .4, 3.9, 0, 2.86, BRICK, seed=2); bx("Head_Cap", -12.75, -9.75, .25, 4.05, 2.9, 3.06, (0.40, 0.38, 0.38, 1)); flat("Head_Door", "N", .4, -11.55, -10.65, 0, .05, .04, 2.02, (0.34, 0.36, 0.38, 1)); [flat(f"Head_DoorBar_{k}", "N", .4, -11.55, -10.65, .05, .075, z, z + .10, IR) for k, z in enumerate((.35, 1.6))]; [flat(f"Head_Case_{k}", "N", .4, a, b, 0, .08, 0, z, (0.40, 0.38, 0.38, 1)) for k, (a, b, z) in enumerate(((-11.66, -11.55, 2.14), (-10.65, -10.54, 2.14)))]; flat("Head_CaseT", "N", .4, -11.66, -10.54, 0, .08, 2.02, 2.14, (0.40, 0.38, 0.38, 1)); make_tube("Head_LampArm", [(-10.2, .38, 2.35), (-10.2, .10, 2.55), (-10.2, -.08, 2.42)], .018, IR, segments=6); make_lathe("Head_LampShade", (-10.2, -.08, 2.22), [(.17, 0), (.05, .14), (0, .16), (0, .13), (.04, .11), (.15, 0)], IR, segments=14); ball("Head_LampBulb", -10.2, -.08, 2.26, .045, BULB); make_cyl("Head_Flue", (-12.1, 3.3, 3.6), .28, 1.4, BRICK, segments=10)
    # vents, a skylight, puddles
    for i, (x, y) in enumerate(((-6.8, 3.1), (8.6, -2.9))): bx(f"Vent_{i}", x - .32, x + .32, y - .32, y + .32, 0, .62, IR); bx(f"Vent_{i}_Cap", x - .42, x + .42, y - .42, y + .42, .70, .78, shade(IR, 1.2)); [rod(f"Vent_{i}_{a}{c}", (x + a * .28, y + c * .28, .6), (x + a * .28, y + c * .28, .72), .015, IR) for a in (-1, 1) for c in (-1, 1)]
    make_cyl("PipeVent", (10.9, -1.2, .35), .11, .7, IR, segments=12); make_cyl("PipeVent_Cap", (10.9, -1.2, .76), .20, .10, IR, segments=12)
    loft("Skylight", [[(6.4, 1.0, .30), (9.2, 1.0, .30), (9.2, 3.2, .30), (6.4, 3.2, .30)], [(7.2, 2.0, .92), (8.4, 2.0, .92), (8.4, 2.2, .92), (7.2, 2.2, .92)]], (0.34, 0.38, 0.44, 1)); bx("Skylight_Curb", 6.3, 9.3, .9, 3.3, 0, .30, IR); [rod(f"Skylight_Bar_{i}", (6.4 + .56 * i, 1.0, .32), (7.2 + .24 * i, 2.0, .94), .02, IR) for i in range(6)]; [rod(f"Skylight_BarN_{i}", (6.4 + .56 * i, 3.2, .32), (7.2 + .24 * i, 2.2, .94), .02, IR) for i in range(6)]
    for i, (x, y, r) in enumerate(((-3.5, -2.6, .8), (2.2, 2.9, .7), (5.2, -2.7, .5))): loft(f"Puddle_{i}", [[(x + math.cos(math.tau * k / 14) * r * (1.5 + .3 * math.sin(k * 2.1)), y + math.sin(math.tau * k / 14) * r * (.6 + .15 * math.sin(k * 1.3)), z) for k in range(14)] for z in (.008, .014)], (0.44, 0.44, 0.52, 1))
    # the bucket he sits on, upside down, looking at the stacks; the chalk; the rows of numbers
    make_lathe("Bucket", (-1.2, .9, .010), [(0, 0), (.185, 0), (.185, .02), (.17, .03), (.135, .33), (.13, .345), (0, .345)], (0.52, 0.53, 0.54, 1), segments=20); make_tube("Bucket_Bail", [(-1.2 + .19 * math.cos(math.pi * k / 10), .9 - .19 - .05 * math.sin(math.pi * k / 10), .02) for k in range(11)], .008, IR, segments=5); rod("ChalkStub", (-.86, .72, .018), (-.81, .74, .018), .009, CHALK, 7); make_rot_box("ChalkRag", (-.75, 1.02, .016), (.18, .13, .010), (0.56, 0.52, 0.46, 1), yaw=.4)
    q = Batch("ChalkRows"); D = {"0": ((0, 1, 1, .1), (0, -1, 1, .1), (-1, 0, .1, 2), (1, 0, .1, 2)), "1": ((0, 0, .1, 2),), "2": ((0, 1, 1, .1), (1, .5, .1, 1), (0, 0, 1, .1), (-1, -.5, .1, 1), (0, -1, 1, .1)), "3": ((0, 1, 1, .1), (1, 0, .1, 2), (0, 0, 1, .1), (0, -1, 1, .1)), "4": ((-1, .5, .1, 1), (0, 0, 1, .1), (1, 0, .1, 2)), "6": ((-1, 0, .1, 2), (0, -1, 1, .1), (1, -.5, .1, 1), (0, 0, 1, .1))}
    for row in range(17):
        y = -3.55 + .43 * row; fade = max(.30, 1 - row * .045)
        for i in range(56):
            x = -8.7 + .36 * i + (rnd.random() - .5) * .06
            if x > 11.6 or math.hypot(x + 1.2, y - .9) < .55 or (6.0 < x < 9.6 and .6 < y < 3.6) or any(abs(x - a) < .7 and abs(y - b) < .7 for a, b in ((-6.8, 3.1), (8.6, -2.9), (10.9, -1.2))) or rnd.random() < .08 * row / 5: continue
            for j, ch in enumerate(rnd.choice(("40", "42", "31", "40", "36", "41", "30", "44"))):
                for a, b, ww, hh in D[ch]: q.box(x + .11 * j + a * .032, y + b * .052, .0105, .064 if ww == 1 else .012, .012 if hh == .1 else .052 * hh, .002, tuple(TAR[k] + (CHALK[k] - TAR[k]) * fade for k in range(3)) + (1,))
    for a, b, ww, hh in D["0"]: q.box(-9.35 + a * .06, -3.7 + b * .10, .0105, .13 if ww == 1 else .02, .02 if hh == .1 else .20, .003, shade(CHALK, .8))
    q.done()
    # the land, the river round its bend, the far hills
    from _props.geometry import make_heightfield
    painted_ground("Land", -150, 170, -170, 210, 5, lambda x, y: (hill(x, y) if not river(x, y) else G - 3.0), lambda x, y, z: shade((0.30, 0.31, 0.26, 1), .9 + .1 * math.sin(x * .3) * math.sin(y * .23)), skirt=3); bx("Water", -300, 400, -300, 400, G - 2.9, G - .75, (0.56, 0.50, 0.56, 1))
    for i, (x, y, r, h) in enumerate(((-60, 260, 90, 34), (60, 290, 100, 30), (170, 250, 90, 38), (240, 140, 80, 30), (250, 20, 80, 26), (-190, 170, 90, 36), (-200, 20, 80, 26), (-160, -140, 90, 24), (20, -240, 110, 26), (170, -170, 90, 28))): ball(f"FarHill_{i}", x, y, G - 6, r, shade((0.32, 0.33, 0.40, 1), .9 + .04 * (i % 5)), squash=h / r, noise=.10, seed=i)
    # the yard: plates and slag, dead cranes, the casting house's long roof, the seven stacks behind it, the gate
    bx("Yard", -48, 52, RY, 58, G - .3, G, (0.36, 0.34, 0.33, 1)); [bx(f"YardRail_{i}", -46, 50, 14.0 + i, 14.12 + i, G, G + .10, IR) for i in (0, 1.4, 9, 10.4)]
    bx("Casting_Body", -34, 38, 34, 52, G, G + 8.2, shade(BRICK, .8)); loft("Casting_Roof", [[(x, 33.4, G + 8.1), (x, 43, G + 12.4), (x, 52.6, G + 8.1), (x, 52.6, G + 7.9), (x, 33.4, G + 7.9)] for x in (-34.6, 38.6)], SLATE); [bx(f"Casting_Pier_{i}", -33.6 + 5.1 * i - .3, -33.6 + 5.1 * i + .3, 33.7, 34, G, G + 8.0, shade(BRICK, .65)) for i in range(15)]; bx("Casting_Ridge", -34.6, 38.6, 42.6, 43.4, G + 12.2, G + 12.8, shade(SLATE, .8)); bx("Casting_SmallDoor", -20.6, -19.4, 33.6, 33.75, G, G + 2.2, (0.22, 0.18, 0.16, 1)); bx("Casting_GreatDoor", 38, 38.7, 40.4, 45.8, G, G + 5.4, (0.24, 0.19, 0.16, 1))
    for i in range(7):
        x = -27 + 9.6 * i; h = (19, 21, 20, 22.5, 20.5, 22, 29)[i]; make_taper_cyl(f"Stack_{i}", (x, 56, G + h / 2), 1.65 if i < 6 else 2.0, 1.05 if i < 6 else 1.2, h, shade(BRICK, .82 + .05 * (i % 3)), segments=18); r = 1.05 if i < 6 else 1.2; make_lathe(f"Stack_{i}_Lip", (x, 56, G + h), [(0, 0), (r * 1.22, 0), (r * 1.28, .35), (r * 1.22, .7), (r * .8, .7), (r * .8, .3), (0, .3)], shade(BRICK, .7), segments=18); [make_cyl(f"Stack_{i}_Band{k}", (x, 56, G + h * f), (1.65 if i < 6 else 2.0) + (r - (1.65 if i < 6 else 2.0)) * f + .06, .22, IR, segments=18) for k, f in enumerate((.5, .72, .9))]; bx(f"Stack_{i}_Plinth", x - 2.1, x + 2.1, 53.9, 58.1, G, G + 4.0, shade(BRICK, .7))
    def crane():
        [beam(f"DeadCrane_Leg_{a}{c}", (a * 2.6, c * 1.8, 0), (a * 1.0, c * .9, 9), .26, .26, IR) for a in (-1, 1) for c in (-1, 1)]; [beam(f"DeadCrane_Tie_{a}{k}", (a * (2.6 - .5 * k), -1.8 + .3 * k, 3.0 * (k + 1) - .6), (a * (2.6 - .5 * k), 1.8 - .3 * k, 3.0 * (k + 1) - .6), .12, .12, IR) for a in (-1, 1) for k in range(2)]; bx("DeadCrane_Cab", -1.4, 1.4, -1.3, 1.3, 9, 11, (0.40, 0.30, 0.26, 1)); beam("DeadCrane_Jib", (0, 0, 10.8), (10, 1, 15.5), .4, .55, IR); beam("DeadCrane_Tail", (0, 0, 10.6), (-4.6, 0, 11.4), .5, .8, IR); rod("DeadCrane_Mast", (0, 0, 11), (0, 0, 14.2), .13, IR); rod("DeadCrane_Stay", (0, 0, 14), (9.6, 1, 15.4), .05, IR); rod("DeadCrane_Line", (9.8, 1, 15.3), (9.8, 1, 5.5), .05, IR); ball("DeadCrane_Hook", 9.8, 1, 5.3, .3, IR)
    placed(crane, (-27, 23, G), yaw=2.5, s=.82); placed(crane, (31, 27, G), yaw=.5, s=.82); placed(crane, (5, 24, G), yaw=-.3, s=.62); placed(lambda: rubble("Slag", 0, 0, 6, 2.6, [(0.28, 0.27, 0.27, 1), (0.36, 0.31, 0.29, 1)], n=44, size=.8), (40, 24, G)); placed(lambda: rubble("SlagB", 0, 0, 4, 1.7, [(0.28, 0.27, 0.27, 1), (0.36, 0.31, 0.29, 1)], n=30, size=.6), (6, 28, G))
    for s in (-1, 1): bx(f"Gate_Pier_{s:+d}", -44.6, -43.2, 9 + s * 3.4 - .6, 9 + s * 3.4 + .6, G, G + 4.2, BRICK); bx(f"Gate_PierCap_{s:+d}", -44.8, -43.0, 9 + s * 3.4 - .8, 9 + s * 3.4 + .8, G + 4.2, G + 4.5, (0.42, 0.40, 0.40, 1))
    [rod(f"Gate_Bar_{i}", (-43.9, 6.3 + .3 * i, G + .1), (-43.9, 6.3 + .3 * i, G + 3.4 + .3 * math.sin(math.pi * i / 18)), .035, IR) for i in range(19)]; [rod(f"Gate_Cross_{z}", (-43.9, 6.2, G + z), (-43.9, 11.8, G + z), .05, IR) for z in (.4, 2.0, 3.2)]; [bx(f"YardFence_{i}", -44.1, -43.8, a, b, G, G + 2.6, shade(BRICK, .8)) for i, (a, b) in enumerate(((-3.6, 5.2), (12.8, 58)))]
    # the street below the south side: cobbles, the pump, the doors; Tannery Street up its slope; Cinder Row past the rail yard
    bx("Street", -46, 40, -14.5, -RY, G - .3, G, (0.38, 0.36, 0.36, 1)); make_cyl("Pump", (-6.4, -9.6, G + .6), .16, 1.2, IR, segments=12); make_cyl("Pump_Cap", (-6.4, -9.6, G + 1.3), .22, .2, IR, segments=12); make_tube("Pump_Handle", [(-6.4, -9.6, G + 1.2), (-6.0, -9.3, G + 1.35), (-5.7, -9.1, G + .8)], .03, IR); bx("Pump_Trough", -7.4, -6.1, -10.6, -9.95, G, G + .45, (0.46, 0.44, 0.42, 1))
    h = Batch("Houses"); W = [(0.46, 0.38, 0.35, 1), (0.42, 0.40, 0.40, 1), (0.50, 0.44, 0.38, 1), (0.40, 0.33, 0.33, 1)]
    for i in range(11): house(h, -28 + 6.1 * i, -18.6, 5.6, 7, 5.0 + .4 * (i % 3), 0, W[i % 4], (i * 5) % 4)
    for i in range(12): f = i / 11; [house(h, -46 - 38 * f + s * 0, -10.5 - 26 * f + s * 8.5, 5.4, 6.5, 4.8 + .4 * (i % 2), .60, W[(i + s) % 4], (i * 3 + s) % 4) for s in (-1, 1)]
    for i in range(11): house(h, 26 + 7.0 * i, -42 - 1.2 * i, 5.8, 6.5, 4.6, -.17, W[(i + 1) % 4], (i * 7) % 4)
    for i in range(46): x, y = rnd.uniform(-70, 60), rnd.uniform(-100, -34); house(h, x, y, 5.6, 6.5, rnd.uniform(4.2, 5.8), rnd.choice((0, .3, -.2)), W[i % 4], i % 4) if not (18 < x < 60 and y > -52) else None
    h.done(); [post_lamp(f"StreetLamp_{i}", x, y, z, 4.2) for i, (x, y, z) in enumerate([(-20 + 13 * k, -14.0, G) for k in range(5)] + [(-50 - 11 * k, -13 - 7.6 * k, hill(-50 - 11 * k, -13 - 7.6 * k)) for k in range(4)])]
    # the water tower with its clock
    wx, wy = 26.0, -30.0; [beam(f"WaterTower_Leg_{a}{c}", (wx + a * 3.0, wy + c * 3.0, G), (wx + a * 2.0, wy + c * 2.0, G + 13), .32, .32, IR) for a in (-1, 1) for c in (-1, 1)]; make_lathe("WaterTower_Tank", (wx, wy, G + 13), [(0, 0), (3.1, .4), (3.1, 5.2), (3.4, 5.2), (.3, 7.4), (0, 7.5)], (0.42, 0.36, 0.34, 1), segments=20); make_cyl("WaterTower_Clock", (wx - 1.8, wy + 2.62, G + 15.8), 1.15, .20, (0.90, 0.88, 0.80, 1), axis="Y", segments=24); [rod(f"WaterTower_Hand_{k}", (wx - 1.8, wy + 2.76, G + 15.8), (wx - 1.8 + a, wy + 2.76, G + 15.8 + b), .05, IR) for k, (a, b) in enumerate(((0, -.6), (0, .95)))]; [rod(f"WaterTower_Ring_{z}", (wx - 2.7, wy + 2.7, G + z), (wx + 2.7, wy + 2.7, G + z), .08, IR) for z in (5, 9)]
    # Cinder Hill and its church
    cx, cy = -74, 74; cz = hill(cx, cy); bx("Church_Body", cx - 5, cx + 5, cy - 11, cy + 11, cz - 2, cz + 6, (0.44, 0.42, 0.44, 1)); loft("Church_Roof", [[(cx - 5.6, y, cz + 5.8), (cx + 5.6, y, cz + 5.8), (cx, y, cz + 11.4)] for y in (cy - 11.6, cy + 11.6)], SLATE); [bx(f"Church_Win_{i}", cx + 5, cx + 5.1, cy - 8.6 + 4.2 * i, cy - 7.4 + 4.2 * i, cz + 2, cz + 4.8, (0.92, 0.72, 0.42, 1)) for i in range(5)]; bx("Church_Door", cx - 1.4, cx + 1.4, cy - 11.15, cy - 11, cz, cz + 3.6, (0.30, 0.22, 0.16, 1)); [fir(f"Hill_Tree_{i}", cx + 16 * math.cos(i * 1.1), cy + 20 * math.sin(i * 1.1), hill(cx + 16 * math.cos(i * 1.1), cy + 20 * math.sin(i * 1.1)) - .3, 9, 2.6, seed=i) for i in range(6)]
    # the rail yard east: tracks to the bend, trucks, the signal box, the coal tipple
    for i in range(5): bx(f"Track_{i}", 54 + 3.4 * i, 54.15 + 3.4 * i, -34, 120, G - .1, G + .12, (0.46, 0.44, 0.46, 1)); bx(f"TrackB_{i}", 55.4 + 3.4 * i, 55.55 + 3.4 * i, -34, 120, G - .1, G + .12, (0.46, 0.44, 0.46, 1))
    bx("Track_Bed", 52.5, 71, -36, 122, G - .4, G - .05, (0.30, 0.28, 0.28, 1)); c = Batch("Trucks"); [(c.box(61.6, 2 + 8.4 * i, G + .7, 2.6, 7.6, 1.9, shade((0.42, 0.26, 0.20, 1), rnd.uniform(.8, 1.2))), c.box(61.6, 2 + 8.4 * i, G + .15, 2.0, 6.0, .55, IR)) for i in range(10)]; [(c.box(54.8, 34 + 8.4 * i, G + .7, 2.6, 7.6, 1.7, shade((0.34, 0.32, 0.32, 1), rnd.uniform(.8, 1.2))), c.box(54.8, 34 + 8.4 * i, G + .15, 2.0, 6.0, .55, IR)) for i in range(6)]; c.done()
    bx("Signal_Box", 74, 77, 26, 31, G + 2.6, G + 5.2, (0.50, 0.44, 0.36, 1)); bx("Signal_Base", 74.3, 76.7, 26.3, 30.7, G, G + 2.6, BRICK); bx("Signal_Roof", 73.5, 77.5, 25.5, 31.5, G + 5.2, G + 5.6, SLATE); [beam(f"Tipple_Leg_{a}{k}", (72.5 + 5 * a, 58 + 6 * k, G), (73.5 + 3 * a, 58 + 6 * k, G + 9), .4, .4, IR) for a in (0, 1) for k in range(3)]; bx("Tipple_Bin", 72, 78, 56, 72, G + 9, G + 13, (0.40, 0.34, 0.32, 1)); beam("Tipple_Chute", (72, 64, G + 9.6), (66, 64, G + 5), 1.4, .5, IR); pole_line("Poles", [(50.5, -30, G), (50.5, 6, G), (50.5, 44, G), (50.5, 84, G)], 9, 2.4)
    out("pattern_shop_roof", gamma=.80)


def river(x, y):
    """the river comes down the east side and bends away west behind the works"""
    e = 81 + 5 * math.sin(y * .03) if y < 96 else 81 + 5 * math.sin(96 * .03) - (y - 96) * .2; return (e < x < e + 44 and y < 128) or (104 + 6 * math.sin(x * .04) < y < 134 + 6 * math.sin(x * .04) and x < e + 44)


if __name__ == "__main__": main()
