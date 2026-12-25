"""The roof of the room, the field and the lit hill — vol 2 ch 11, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol2_ch11_the_room.json:
  node 11 "From the roof the field ran down to the road the way it always had, the
          second house off to the left with its windows gone. Past the road it was
          wrong. Where the woods should have gone up dark there was a hill lit top to
          bottom, little lights stacked on little lights like the barrios from our
          apartment in Caracas, and somewhere down in it a car honked twice."
  node 12 "Then he climbed back in through the window and I went in after him."
  node 14-18, the room behind the window: "On the nightstand where my clock radio
          used to sit there was a stick of grey plastic about as long as a pencil";
          "those wood plank blinds my grandmother hung"; "On the hook behind the door
          … there was something yellow, a kid's size, wet"
This is the farmhouse of build_small_wood_farmhouse.py as the room in Dean's house
makes it (yellowed boards, dark shingles, the narrator's room upstairs with its
window in the north wall), but what lies past the road is not Small Wood, so it is
a set of its own. The look follows the painting (vol2_room_roof_dusk.jpg).

North is +y and is the way they look. The wall with the window is y 0 (the window
at x 1.0, sill z 4.35); the lower roof runs from it down to the eave at y 5.2,
x -7..6.5; the second house is at (-21, 27); the road crosses at y 62, 7 m lower;
the hill of lights goes up behind it to about 70 m.
NEXT (draft 2): how the hill meets the real woods at its edges.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_rot_box, make_tube, make_cyl, make_blob, make_soft_box
from _props.stage_kit import *
from _props.stage_kit_b import *

SIDING, TRIM, SHINGLE, FIELD, GREYW = (0.72, 0.66, 0.48, 1), (0.82, 0.79, 0.70, 1), (0.20, 0.19, 0.21, 1), (0.40, 0.35, 0.19, 1), (0.54, 0.51, 0.47, 1)
RZ0, RZ1, EY = 3.95, 2.35, 5.2                            # the lower roof at the wall, at the eave
WC, WS, WT, WW = 1.0, 4.45, 5.85, 1.25                    # the window: middle, sill, top, width
def roof_z(y): return RZ0 + (RZ1 - RZ0) * y / EY


def height(x, y):
    z = -7.0 * min(1, max(0, y - 4) / 54) ** 1.15 + .22 * math.sin(x * .16 + 1) * math.sin(y * .13) * min(1, max(0, y - 7) / 8)
    if 56 < y < 68: z = -7.0 + .02 * abs(y - 62)
    if y > 68: d = y - 68; z = -7.0 + 74 * (1 - math.exp(-(d / 78) ** 1.5)) * (.55 + .45 * math.exp(-((x - 46) / 95) ** 2)) + 1.6 * math.sin(x * .09) * math.sin(y * .07) * min(1, d / 30)
    if x < -60: z -= (-60 - x) * .12
    return z


def tint(x, y, z):
    n = .88 + .18 * abs(math.sin(x * .9 + 1) * math.sin(y * .7))
    if y > 68: return shade((0.20, 0.20, 0.17, 1), n)
    return shade(FIELD if math.sin(x * .24) * math.sin(y * .2 + 1) > -.4 else (0.30, 0.31, 0.16, 1), n)


def the_house():
    b = Batch("Wall_Boards"); bx("Wall_Core_L", -7.4, WC - WW / 2, -.2, -.06, 2.2, 8.0, SIDING); bx("Wall_Core_R", WC + WW / 2, 7.4, -.2, -.06, 2.2, 8.0, SIDING); bx("Wall_Core_B", WC - WW / 2, WC + WW / 2, -.2, -.06, 2.2, WS, SIDING); bx("Wall_Core_T", WC - WW / 2, WC + WW / 2, -.2, -.06, WT, 8.0, SIDING)
    for i in range(23):
        z = 3.70 + .185 * i; z1 = z + .185
        for a, e in (((-7.4, WC - WW / 2 - .12), (WC + WW / 2 + .12, 7.4)) if z1 > WS - .05 and z < WT + .1 else ((-7.4, 7.4),)): b.box((a + e) / 2, -.04, z, e - a, .06, .18, shade(SIDING, 1.0 if i % 2 else .92), pitch=.05)
    b.done()
    for nm, a in (("L", (WC - WW / 2 - .12, WC - WW / 2, WS - .06, WT + .12)), ("R", (WC + WW / 2, WC + WW / 2 + .12, WS - .06, WT + .12)), ("T", (WC - WW / 2, WC + WW / 2, WT, WT + .12)), ("B", (WC - WW / 2 - .18, WC + WW / 2 + .18, WS - .08, WS))): bx(f"Window_{nm}", a[0], a[1], -.20, .06 if nm != "B" else .12, a[2], a[3], TRIM)
    mid = (WS + WT) / 2                                       # the lower sash is pushed up: that is the way in and out
    for nm, y, z0 in (("Upper", -.10, mid), ("Raised", -.15, mid - .10)): [bx(f"Sash_{nm}_{q}", *a, y - .02, y + .02, *e, TRIM) for q, (a, e) in enumerate((((WC - WW / 2, WC + WW / 2), (z0, z0 + .05)), ((WC - WW / 2, WC + WW / 2), (z0 + .65, z0 + .70)), ((WC - WW / 2, WC - WW / 2 + .05), (z0, z0 + .7)), ((WC + WW / 2 - .05, WC + WW / 2), (z0, z0 + .7)), ((WC - .02, WC + .02), (z0, z0 + .7))))]; bx(f"Sash_{nm}_Glass", WC - WW / 2 + .04, WC + WW / 2 - .04, y - .008, y + .008, z0 + .04, z0 + .66, GLASS)
    # the upper roof over it, its eave and gutter
    loft("Upper_Roof", [[(x, .75, 7.05), (x, -5.0, 10.6), (x, -5.0, 10.8), (x, .75, 7.25)] for x in (-8, 8)], SHINGLE); bx("Upper_Soffit", -8, 8, 0, .72, 7.0, 7.06, TRIM); bx("Upper_Fascia", -8, 8, .72, .78, 6.98, 7.26, TRIM); bx("Upper_Gutter", -8, 8, .78, .90, 7.08, 7.20, GREYW); make_tube("Downpipe", [(-6.9, .84, 7.1), (-6.9, .10, 6.8), (-6.9, .10, 4.0), (-6.9, .4, 3.9)], .045, GREYW, segments=8)
    # the lower roof they stand on, course by course of shingles
    loft("Lower_Roof", [[(x, -.1, RZ0 - .0), (x, EY, RZ1), (x, EY, RZ1 - .22), (x, -.1, RZ0 - .22)] for x in (-7.4, 7.0)], shade(SHINGLE, .8)); s = Batch("Shingles"); rnd = random.Random(3); a = math.atan2(RZ1 - RZ0, EY)
    for j in range(24):
        y = .06 + .217 * j; x = -7.4 - (.16 if j % 2 else 0)
        while x < 7.0:
            w = .33; x0, x1 = max(-7.4, x), min(7.0, x + w)
            if x1 - x0 > .05: s.box((x0 + x1) / 2, y + .11, roof_z(y + .11) + .004, x1 - x0 - .012, .25, .022, shade(SHINGLE, rnd.uniform(.82, 1.35)), pitch=a + .06)
            x += w
    s.done(); bx("Lower_Fascia", -7.4, 7.0, EY, EY + .05, RZ1 - .24, RZ1 + .02, TRIM); make_tube("Lower_Gutter", [(-7.5, EY + .12, RZ1 - .04), (7.1, EY + .12, RZ1 - .08)], .075, GREYW, segments=8); [beam(f"Lower_Barge_{k}", (x, 0, RZ0 - .05), (x, EY, RZ1 - .05), .06, .26, TRIM) for k, x in enumerate((-7.44, 7.04))]
    bx("Flashing", -7.4, 7.4, -.05, .12, RZ0 - .06, RZ0 + .03, GREYW); bx("Under_Wall", -7.2, 6.8, EY - 1.0, EY - .8, -.3, RZ1 - .1, SIDING); [bx(f"Under_Side_{k}", x - .1, x + .1, 0, EY - .8, -.3, 3.0, SIDING) for k, x in enumerate((-7.1, 6.7))]; bx("House_Body", -7.4, 7.4, -9.8, -5.2, -.3, 8, SIDING); [bx(f"House_Side_{k}", x - .1, x + .1, -5.3, -.1, -.3, 8, SIDING) for k, x in enumerate((-7.3, 7.3))]
    make_cyl("VentPipe", (-4.2, 2.0, roof_z(2.0) + .22), .055, .60, (0.42, 0.42, 0.44, 1), segments=12); make_cyl("VentPipe_Boot", (-4.2, 2.0, roof_z(2.0) + .02), .12, .06, (0.30, 0.30, 0.32, 1), segments=12); bx("Chimney", 4.6, 5.4, 1.4, 2.3, 2.6, 6.2, (0.44, 0.24, 0.18, 1)); bx("Chimney_Cap", 4.5, 5.5, 1.3, 2.4, 6.2, 6.32, GREYW); [bx(f"Chimney_Joint_Stock_{i}", 4.59, 5.41, 1.39, 2.31, 3.3 + .16 * i, 3.312 + .16 * i, (0.34, 0.26, 0.22, 1)) for i in range(18)]
    make_blob("Roof_Moss_A", (-2.4, 4.6, roof_z(4.6)), .5, (0.30, 0.36, 0.16, 1), noise=.3, seed=1, squash=.08); make_blob("Roof_Moss_B", (3.4, 3.9, roof_z(3.9)), .4, (0.30, 0.36, 0.16, 1), noise=.3, seed=2, squash=.08)
    # the end of the room one sees through the window
    FZ = 3.55; W = (0.66, 0.60, 0.50, 1); bx("Room_Floor", -1.9, 3.9, -4.6, -.2, FZ - .1, FZ, (0.36, 0.28, 0.22, 1)); bx("Room_Ceiling", -1.9, 3.9, -4.6, -.2, 6.15, 6.25, (0.70, 0.66, 0.58, 1)); [bx(f"Room_Wall_{nm}", *q, FZ, 6.2, W) for nm, q in (("S", (-1.9, 3.9, -4.7, -4.6)), ("E", (3.9, 4.0, -4.7, -.2)), ("W", (-2.0, -1.9, -4.7, -.2)))]; [bx(f"Room_WallN_{k}", a, e, -.26, -.2, FZ, 6.2, W) for k, (a, e) in enumerate(((-1.9, WC - WW / 2 - .1), (WC + WW / 2 + .1, 3.9)))]; bx("Room_WallN_Under", WC - WW / 2 - .1, WC + WW / 2 + .1, -.26, -.2, FZ, WS - .02, W); bx("Room_WallN_Over", WC - WW / 2 - .1, WC + WW / 2 + .1, -.26, -.2, WT + .1, 6.2, W)
    bl = Batch("PlankBlinds"); [bl.box(WC, -.32, WT - .02 - .045 * i, WW + .1, .055, .012, (0.44, 0.30, 0.18, 1), pitch=.5) for i in range(12)]; bl.box(WC, -.32, WT + .03, WW + .12, .07, .05, (0.36, 0.24, 0.15, 1)); bl.done(); [rod(f"PlankBlinds_Cord_{k}", (WC + k * .45, -.33, WT), (WC + k * .45, -.33, WS + .5), .006, TRIM) for k in (-1, 1)]
    bx("Bed_Frame", -1.7, .35, -3.9, -2.8, FZ, FZ + .30, (0.34, 0.24, 0.17, 1)); make_soft_box("Bed_Mattress", (-.68, -3.35, FZ + .42), (2.0, 1.05, .22), (0.74, 0.72, 0.66, 1), round=.25); make_soft_box("Bed_Cover", (-.4, -3.35, FZ + .53), (1.35, 1.12, .10), (0.26, 0.32, 0.42, 1), round=.3); make_soft_box("Bed_Pillow", (-1.4, -3.35, FZ + .60), (.42, .66, .14), (0.80, 0.78, 0.72, 1), round=.5); table("Nightstand", -1.5, -2.4, .45, .45, .58, (0.40, 0.28, 0.19, 1), leg=.05, z=FZ); make_rot_box("GreyStick", (-1.48, -2.4, FZ + .59), (.18, .016, .014), (0.56, 0.57, 0.58, 1), yaw=.6)
    bx("Door", 2.9, 3.75, -4.60, -4.55, FZ, FZ + 2.05, (0.60, 0.52, 0.42, 1)); make_soft_box("YellowRaincoat", (3.3, -4.46, FZ + 1.35), (.36, .14, .62), (0.88, 0.70, 0.14, 1), round=.45); [make_tube(f"YellowRaincoat_Sleeve_{k}", [(3.3 + k * .16, -4.45, FZ + 1.55), (3.3 + k * .24, -4.43, FZ + 1.18)], .055, (0.84, 0.66, 0.12, 1), segments=7) for k in (-1, 1)]; ball("YellowRaincoat_Hood", 3.3, -4.46, FZ + 1.68, .11, (0.88, 0.70, 0.14, 1))


def second_house():
    """off to the left, its windows gone"""
    x0, x1, y0, y1 = -26, -17, 23.5, 31; z = -2.7; D = (0.07, 0.07, 0.08, 1); H = 3.0; C = (0.58, 0.55, 0.49, 1)
    bx("SH_Body", x0 + .25, x1 - .25, y0 + .25, y1 - .25, z - 2, z + 5.0, D); b = Batch("SH_Boards"); rnd = random.Random(7); wins = {"S": [(-24, .9, 2.3), (-21.5, .9, 2.3), (-19, .9, 2.3)], "E": [(25.4, .9, 2.3), (29, .9, 2.3), (27.25, 4.0, 5.3)], "N": [], "W": []}
    for i in range(27):
        zz = z - .3 + .22 * i
        for s, u0, u1 in (("S", x0, x1), ("N", x0, x1), ("E", y0, y1), ("W", y0, y1)):
            if s in "SN" and zz > z + H + .1: continue
            a0, a1 = (u0, u1) if s in "SN" else ((u0, u1) if zz < z + H + .1 else (u0 + (zz - z - H) * 1.12, u1 - (zz - z - H) * 1.12)); cuts = sorted((c - .55, c + .55) for c, p, q in wins[s] if p < zz - z + .11 < q); u = a0
            for p, q in cuts + [(a1, a1)]:
                if p - u > .1 and rnd.random() > .02: m, L = (u + p) / 2, p - u; col = shade(C, rnd.uniform(.78, 1.12)); (b.box(m, y0 if s == "S" else y1, zz, L, .08, .21, col) if s in "SN" else b.box(x1 if s == "E" else x0, m, zz, .08, L, .21, col))
                u = max(u, q)
    b.done()
    for s in "SE":
        for k, (c, p, q) in enumerate(wins[s]):
            for nm, u0, u1, a, e in (("L", c - .62, c - .52, p - .05, q + .1), ("R", c + .52, c + .62, p - .05, q + .1), ("T", c - .62, c + .62, q, q + .12), ("B", c - .66, c + .66, p - .10, p)): bx(f"SH_Win_{s}{k}_{nm}", *((u0, u1, y0 - .08, y0 + .05) if s == "S" else (x1 - .05, x1 + .08, u0, u1)), z + a, z + e, TRIM)
            (bx(f"SH_Win_{s}{k}_Bar", *((c - .03, c + .03, y0 - .02, y0 + .02) if s == "S" else (x1 - .02, x1 + .02, c - .03, c + .03)), z + p + .7, z + q, GREYW) if k % 2 else None)
    loft("SH_Roof", [[(x, y0 - .5, z + H - .1), (x, (y0 + y1) / 2, z + H + 3.45), (x, y1 + .5, z + H - .1), (x, y1 + .5, z + H + .1), (x, (y0 + y1) / 2, z + H + 3.68), (x, y0 - .5, z + H + .1)] for x in (x0 - .5, x1 + .5)], (0.28, 0.25, 0.24, 1)); bx("SH_Chimney", -22.4, -21.6, 26.6, 27.6, z + 5, z + 7.9, (0.40, 0.24, 0.19, 1))
    bx("SH_Porch", x1, x1 + 1.8, 24, 30.5, z - 1.5, z - .1, GREYW); [bush(f"SH_Bramble_{i}", x1 + 1.6 + 1.3 * math.sin(i), 22 + 1.6 * i, 1.0, 1.3, height(-15, 25) - .2, (0.24, 0.27, 0.15, 1), i) for i in range(7)]


def hill_of_lights():
    """past the road: small houses stacked on small houses, every one with its light"""
    rnd = random.Random(41); b, L = Batch("Hill_Houses"), Batch("Hill_Lights"); COL = [(0.42, 0.28, 0.22, 1), (0.46, 0.36, 0.26, 1), (0.30, 0.34, 0.38, 1), (0.50, 0.42, 0.34, 1), (0.36, 0.30, 0.30, 1), (0.44, 0.26, 0.28, 1)]
    for j in range(25):
        y = 73 + 4.6 * j; x = -46 + 2.0 * math.sin(j)
        while x < 128:
            w = rnd.uniform(3.2, 5.6); X = x + w / 2; Y = y + rnd.uniform(-1.3, 1.3); z = height(X, Y); keep = math.exp(-((X - 44) / 74) ** 4)
            if rnd.random() < .93 * keep + .02 and not (math.sin(X * .11 + j * .35) > .965):
                h = rnd.choice([2.6, 2.6, 5.0, 5.2, 7.6]); c = shade(rnd.choice(COL), rnd.uniform(.75, 1.2)); b.box(X, Y, z - 2.6, w - .12, 4.3, h + 2.6, c); b.box(X, Y, z + h, w + .1, 4.6, .14, shade(c, .6)); (b.cone(X + .8, Y, z + h + .14, .5, .9, (0.22, 0.28, 0.36, 1), 8, r1=.5) if rnd.random() < .3 else None)
                for f in range(int(h / 2.5)):
                    for u in (-.27, .27):
                        if rnd.random() < .62: L.box(X + u * w, Y - 2.2, z + .7 + 2.5 * f, .85, .10, 1.05, (1.0, rnd.uniform(.66, .86), rnd.uniform(.32, .52), 1))
                if rnd.random() < .4: L.box(X - w / 2, Y - 2.4, z + 2.7, .26, .26, .26, (1.0, .90, .66, 1))
            x += w + .1
    b.done(); L.done()
    for i in range(9): pts = [(-30 + 17 * i + 6 * math.sin(t * 1.4 + i), 74 + 13 * t) for t in range(9)]; make_tube(f"Hill_Stair_{i}", [(x, y, height(x, y) + .25) for x, y in pts], .55, (0.52, 0.46, 0.38, 1), segments=5)
    for i in range(7): x = -24 + 21 * i; [make_cyl(f"Hill_Mast_{i}", (x, 104 + 9 * (i % 3), height(x, 104 + 9 * (i % 3)) + 5), .10, 10, (0.24, 0.22, 0.22, 1), segments=6)]; L2 = ball(f"Hill_Mast_{i}_Lamp", x, 104 + 9 * (i % 3), height(x, 104 + 9 * (i % 3)) + 10, .5, (1.0, .92, .72, 1))


def main():
    clear_scene(); rnd = random.Random(19); the_house(); second_house()
    painted_ground("Field", -80, 80, 4, 68, 1.6, height, tint, skirt=8); painted_ground("Hill", -140, 180, 68, 208, 5.0, height, tint, skirt=8); painted_ground("Field_W", -200, -80, 4, 68, 8.0, height, tint, skirt=8); painted_ground("Field_E", 80, 200, 4, 68, 8.0, height, tint, skirt=8); bx("Yard", -200, 200, -120, 4.2, -1, -.12, (0.30, 0.32, 0.17, 1)); bx("Hill_W", -400, -140, 68, 300, -40, -12, (0.24, 0.27, 0.28, 1))
    bx("Road", -200, 200, 58.6, 65.4, -7.4, -6.82, (0.24, 0.24, 0.26, 1)); [bx(f"Road_Dash_Stock_{i}", -90 + 6 * i, -87 + 6 * i, 61.93, 62.07, -6.82, -6.80, (0.74, 0.64, 0.28, 1)) for i in range(32)]; pole_line("Poles", [(-66 + 33 * i, 57.0, height(-66 + 33 * i, 57)) for i in range(6)], h=9)
    fence_wire("RoadFence", [(x, 54.5, height(x, 54.5)) for x in range(-60, 64, 4)], h=1.2, strands=3)
    g = Batch("Field_Grass")
    for i in range(6500): x, y = rnd.uniform(-34, 36), 6 + 46 * rnd.random() ** 1.4; g.cone(x, y, height(x, y) - .04, rnd.uniform(.06, .13), rnd.uniform(.35, .85), shade((0.48, 0.42, 0.22, 1), rnd.uniform(.6, 1.25)), 4, yaw=i)
    g.done()
    for i in range(34): x, y = rnd.uniform(-34, 40), rnd.uniform(12, 52); (bush(f"FieldBush_{i}", x, y, rnd.uniform(.7, 1.7), rnd.uniform(.9, 1.9), height(x, y) - .1, shade((0.22, 0.26, 0.14, 1), rnd.uniform(.8, 1.2)), i) if not (-29 < x < -13 and 20 < y < 34) else None)
    for i, (x, y, h) in enumerate(((-11, 8, 5), (12, 9, 6), (17, 13, 7), (-33, 16, 9), (-36, 26, 11), (-31, 38, 10), (34, 20, 10), (39, 34, 12), (30, 47, 9), (-16, 44, 7))): tree(f"Alder_{i}", x, y, h, h * .33, height(x, y), (0.24, 0.27, 0.15, 1), seed=i)
    for i, (x, y, h, r) in enumerate(((22, 7, 16, 3), (27, 12, 18, 3.2), (-40, 9, 17, 3), (46, 22, 17, 3.2), (50, 40, 16, 3), (-48, 34, 16, 3), (-54, 48, 15, 3), (56, 53, 15, 3), (-44, 52, 13, 2.6))): fir(f"Fir_{i}", x, y, height(x, y), h, r, seed=i)
    for i in range(24): x = -70 - 5 * (i % 12); y = 70 + 6 * (i // 2 % 6); fir(f"Wood_{i}", x, y, height(x, y) - .5, 13 + 2 * (i % 4), 3, seed=i + 30)
    hill_of_lights(); out("room_roof", gamma=.68)


if __name__ == "__main__": main()
