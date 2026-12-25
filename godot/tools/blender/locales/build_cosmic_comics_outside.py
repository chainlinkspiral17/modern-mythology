# build_cosmic_comics_outside.py
# ════════════════════════════════════════════════════════════════
# COSMIC COMICS FROM OUTSIDE (draft 1, 2026-12-25): the strip mall on Linden,
# "wedged between the Sally Beauty and the Great Clips", a Sunday in June,
# 15:22 (vol 6 ch1). Andy: "Build all three" (outdoor views to open chapter
# 1 on); exteriors "need to be featured", "proper scale of the whole
# exterior. and landscape"; no palms, this is Texas.
#
# The shop is build_cosmic_comics_interior.py's, run as it stands and NOT
# changed: its fourteen angles are painted, and two of them look out of the
# front. So this file builds that set, keeps its front, its signs, its lot
# and its street where the painted windows have them, takes out what was only
# ever meant for a look through glass (flat neighbours, box cars, lumps for
# trees), and puts real shapes at the same places. New: the strip's roof and
# its back, shops with rooms behind their glass, the houses, the country.
#
# Blender: x east, y north, z up. The shop's front is at y -0.10 and faces
# south; Linden runs along y -31 .. -42. Exports cosmic_comics_outside.glb,
# which the plan v6_cosmic_comics_outside.json names with "glb".
# Next draft: the strip at dusk with its signs lit; carts; a van unloading.
# ════════════════════════════════════════════════════════════════
import math
import os
import random
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (_HERE, os.path.dirname(_HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import bpy                                                   # noqa: E402
import build_cosmic_comics_interior as C                     # noqa: E402
from _props import deep_gallatin as DG, deep_out as O, deep_works as W   # noqa: E402
from _props.deep_car import make_deep_car                    # noqa: E402
from _props.deep_street import (WALK, KERB, gone, slab, join_inside, kerb_run, kerb_corner, walk_run, crack, stain, word_on, garage_of, drive)   # noqa: E402
from _props.deep_works import (Shape, shade, STEEL, GREY, DARK, WHITE, CREAM, YELLOW, WOOD, GLASS)   # noqa: E402
from _props.geometry import export_glb                       # noqa: E402

LOT = (0.50, 0.49, 0.47, 1.0)          # "light grey" in the painted window
ROAD = (0.38, 0.375, 0.36, 1.0)
LAWN = (0.44, 0.50, 0.27, 1.0)
DRY = (0.56, 0.52, 0.34, 1.0)
LINE = (0.88, 0.87, 0.82, 1.0)
LINE_Y = (0.86, 0.71, 0.24, 1.0)
BACK = C.ROOM_D + 5.30                 # the strip's back wall, the alley's south edge
X0, X1 = -35.1, 27.0                   # the strip's two ends; the wing stands on from X1
WALLS = {'W3': (.76, .68, .57, 1.), 'W2': (.64, .52, .44, 1.), 'W1': (.74, .66, .56, 1.), 'E1': (.68, .58, .50, 1.), 'E2': (.64, .52, .44, 1.)}


def build_shop():
    if not isinstance(getattr(getattr(bpy, "app", None), "version", None), tuple):
        return                             # the audits' stand-in for Blender has no scene to take parts out of: they read the shop under its own name
    with C.stock_in_one():
        C.build_all()
    gone("Out_Unit_*", "Out_Wing_*", "Out_Car_*", "Street_Car*", "Out_Tree_*", "Out_Shrubs*", "Out_Wood_*", "Out_Roofs*", "Out_Houses*", "Out_Poles*", "Out_Across_*",
         "Out_Land", "Out_Lines*", "Out_Stains*", "Out_Stops*", "Out_Lot*", "Out_Verge*", "Out_TownWalk*", "Out_TownCurb*", "Out_Mouth*", "Street", "Out_Far*",
         "Out_Side*", "Out_Tables*", "Out_Mailbox*", "Out_Island*", "Out_Walk*", "Sidewalk", "Curb", "Streetlamp*", "Out_Lamp*", "Out_Bin*", "Front_Awning*", "Alley_*", "Galactus_FloorBar*",
         "Front_Sign_Letters", "Banner_Letters_*")
    # the shop's name, each letter one piece: Blender 4 fills the M of its own letters solid
    s = Shape("Front_Sign_Letters")
    word_on(s, "COSMIC COMICS", (0., -.10 - .22, 4.05), .54, (.38, .20, .45, 1.), 'S', t=.03, width=6.2, gap=.24)
    s.emit()
    s = Shape("Banner_Letters")
    for f, faces in ((-1, 'S'), (1, 'N')): word_on(s, "COSMIC COMICS", (0., 7.0 + f * .029, C.CEIL - .42), .20, (.97, .93, .80, 1.), faces, t=.014, gap=.24)
    s.emit()
    # the painted figure on the window was laid to be seen from the shop: its layers the other way about, for the street
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith("Galactus_"):
            y = sum((o.matrix_world @ v.co).y for v in o.data.vertices) / len(o.data.vertices)
            o.location.y += 2 * (.094 - y) - .030                    # and before the pane, not behind it
    join_inside("Shop_Indoors", (-5.25, 5.6), (.115, BACK + .05), 3.1)


# ════════════════════════════════════════════════════════════════
# THE GROUND
# ════════════════════════════════════════════════════════════════
M0, M1 = -4.8, 3.2                     # the lot's mouth onto Linden
SW0, SW1 = -46.5, -38.0                # the side street
LN, LS = -31.16, -42.20                # Linden's two kerbs
ALLEY = (BACK + 1.0, BACK + 6.6)       # where the alley comes out on the side street
# the houses round the strip: over the side street (their fronts), behind the alley's fence (their backs, on the lane their garages open to)
HOUSES = ((-58.0, -24.5, "+X"), (-58.4, -10.0, "+X"), (-58.0, 5.0, "+X"), (-58.4, 19.0, "+X"), (-58.0, 34.0, "+X"),
          (-24.0, BACK + 19.0, "+Y"), (-8.5, BACK + 19.6, "+Y"), (7.0, BACK + 19.0, "+Y"), (22.5, BACK + 19.6, "+Y"), (38.0, BACK + 19.0, "+Y"))
HOUSE_W, HOUSE_D, GARAGE = (12.0, 13.0), 8.6, ("L", "R")
DRIVE_W = 5.0
PARKED = (1,)                          # the house over the side street with a car out: it stands at the front door, and the drive is as wide as that
LANE = (BACK + 27.6, BACK + 32.8)


def garages(front):
    return [garage_of(x, y, f, HOUSE_W[f == "+Y"], HOUSE_D, GARAGE[k % 2]) for k, (x, y, f) in enumerate(HOUSES) if f == front]


def drives_west():
    """the span of every drive over the side street's west walk"""
    return tuple((min(g - DRIVE_W / 2, HOUSES[k][1] - 1.1), max(g + DRIVE_W / 2, HOUSES[k][1] + 1.1)) if k in PARKED else (g - DRIVE_W / 2, g + DRIVE_W / 2) for k, (_, g) in enumerate(garages("+X")))


def verge(x0, x1, y0, y1, gaps):
    """the strip of lawn along a walk, open where a drive comes through"""
    q = [y0] + [v for a, b in sorted(gaps) for v in (a - .01, b + .01)] + [y1]
    return tuple((x0, x1, q[i], q[i + 1], -.02) for i in range(0, len(q), 2) if q[i + 1] - q[i] > .05)


def build_ground():
    s = Shape("Ground_Country")
    for a in ((-420, 420, -480, -120, DRY), (-420, 420, 110, 420, DRY), (-420, -120, -120, 110, DRY), (120, 420, -120, 110, DRY), (-120, 120, -120, 110, LAWN)): slab(s, *a[:4], -.60, -.30, a[4])
    s.emit()
    s = Shape("Ground_Lawns")
    for i, a in enumerate(((SW1 + 1.6, -35.4, -29.4, ALLEY[0] - .02, -.02), (-35.4, M0 - .16, -29.4, -27.02, -.02), (M1 + .16, 38.4, -29.4, -27.02, -.02), (38.4, 100, -29.4, BACK + 40, -.02), (-35.4, 38.4, BACK + 7.6, BACK + 46, -.02),
                           (-100, SW0 - 2.62, -29.4, BACK + 46, -.02), (-100, 100, -90, -64.0, -.04), (SW1 + 1.6, -35.4, ALLEY[1] + .02, LANE[0] - .02, -.02), (SW1 + 1.6, -35.4, LANE[1] + .02, BACK + 40, -.02))
                          + verge(SW0 - 2.62, SW0 - 1.6, -29.4, BACK + 46, drives_west())):
        slab(s, *a[:4], -.40, a[4], shade(LAWN, 1. + .03 * math.sin((i if i < 7 else 0 if i < 9 else 5) * 2.3)))
    s.emit()
    s = Shape("Lot_Asphalt")
    slab(s, -35.2, 24.0, -27.0, -3.1, -.40, -.140, LOT)
    slab(s, M0, M1, -31.3, -26.9, -.40, -.136, shade(LOT, 1.03))
    slab(s, -35.2, 38.4, BACK, BACK + 7.5, -.40, -.05, shade(LOT, .93))                              # the alley
    slab(s, -60, 60, -51.0, -45.6, -.40, -.06, shade(LOT, .96))                                      # before the shops across the street
    s.emit()
    s = Shape("Alley_Apron")                                                                       # concrete from the alley over the walk to the side street
    drive(s, 'X', -35.18, SW1 + 1.65, sum(ALLEY) / 2, ALLEY[1] - ALLEY[0], -.049, seed=4, z0=-.35, bay=1.2, z_end=-.106)
    s.emit()
    s = Shape("Lot_Wear")
    for x0, x1, y0, y1, k in ((-11.8, -6.4, -12.4, -10.0, .83), (4.6, 8.4, -13.0, -11.0, .86), (-24.0, -19.4, -12.8, -9.6, .84), (14.0, 19.0, -26.0, -22.6, .86), (-3.6, .6, -27.8, -24.2, .87), (-20, -14, -26.4, -23.8, .85)):
        slab(s, x0, x1, y0, y1, -.20, -.1355 if y0 > -27 else -.1325, shade(LOT, k))
    slab(s, -8, -2.6, BACK + 2.4, BACK + 5.2, -.20, -.0455, shade(LOT, .78))
    for i, a in enumerate(((-33, -10.4, .05, 14), (-15, -13.2, -.1, 13), (2, -10.0, .1, 12), (13, -13.4, 0., 9), (-28, -23.2, .1, 12), (-6, -23.4, -.05, 14), (12, -24.6, .1, 9), (-20.4, -4.4, -1.4, 8), (9.6, -4.4, -1.5, 9), (-2.6, -4.2, -1.6, 7))):
        crack(s, *a, -.131, 60 + i)
    for i, (x, y) in enumerate(((-6.9, -6.4), (-12.4, -6.0), (4.0, -6.6), (9.4, -6.1), (-1.4, -6.3), (-9.6, -17.0), (6.6, -17.2), (14.8, -17.0), (-20.4, -6.1))): stain(s, x, y, .28 + .09 * (i % 3), -.1295 - .0003 * i, 30 + i)
    for i, a in enumerate(((-30, BACK + 3, .05, 14), (4, BACK + 4, .1, 12), (20, BACK + 2.6, -.05, 12))): crack(s, *a, -.044, 80 + i)
    s.emit()
    s = Shape("Lot_Paint")
    for k in range(20):
        x = -31.05 + 2.7 * k
        if x > 21.5: break
        slab(s, x - .05, x + .05, -8.4, -3.6, -.17, -.128, LINE)
        slab(s, x - .05, x + .05, -19.6, -14.8, -.17, -.128, LINE)
    slab(s, -31.05, 20.3, -19.70, -19.60, -.17, -.128, LINE)
    for i in range(6):                                                                                 # the hatched bay beside the ramp, before the shop's door
        y = -8.0 + i * .8
        s.add([(-1.25, y, -.128), (1.25, y + .55, -.128), (1.25, y + .70, -.128), (-1.25, y + .15, -.128)], [[0, 1, 2, 3]], LINE, closed=False)
    s.emit()
    s = Shape("Wheel_Stops")
    for k in range(19):
        x = -31.05 + 2.7 * k + 1.35
        if x > 21 or abs(x) < 1.4: continue
        s.prism([(-.075, -.14), (.075, -.14), (.055, -.035), (.035, -.01), (-.035, -.01), (-.055, -.035)], 1.75, shade(WALK, .97), 'x', (x, -3.95, 0))
    s.emit()
    # the strip's own walk: slabs three deep, its kerb with a ramp at the door, a low planted edge either side of it (as the painted window has it)
    s = Shape("Walk_Strip")
    r = random.Random(3)
    n = 41
    for i in range(n):
        for a, b in ((-1.10, -.02), (-2.42, -1.12), (-3.0, -2.44)):
            x = X0 + (X1 + 11.4 - X0) * (i + .5) / n
            if x > 27 and b < -1: continue
            s.box((x, (a + b) / 2, -.12 + r.uniform(-.003, .003)), ((X1 + 11.4 - X0) / n - .018, b - a - .004, .24), shade(WALK, r.uniform(.94, 1.05)), ch=.010)
    for i in range(19):
        for a, b in ((24.02, 25.4), (25.42, 26.98)): s.box(((a + b) / 2, -3.05 - 26.2 * (i + .5) / 19, -.12), (b - a - .01, 26.2 / 19 - .018, .24), shade(WALK, r.uniform(.94, 1.05)), ch=.010)
    s.emit()
    s = Shape("Lot_Kerbs")
    for x0, x1, y0, y1 in ((-35.2, -1.5, -3.16, -3.0), (1.5, 24.0, -3.16, -3.0), (23.86, 24.02, -29.4, -3.0), (-35.36, -35.2, -27.1, -3.0), (-35.36, M0 - .1, -27.16, -27.0), (M1 + .1, 24.0, -27.16, -27.0), (M0 - .16, M0, -29.4, -27.0), (M1, M1 + .16, -29.4, -27.0),
                           (-31.1, 20.9, -21.66, -21.5), (-31.1, 20.9, -19.92, -19.76), (-31.1, -30.94, -21.6, -19.8), (20.74, 20.9, -21.6, -19.8), (-35.3, 38.5, BACK + 7.42, BACK + 7.58), (38.3, 38.46, -29.4, BACK + 7.5)):
        slab(s, x0, x1, y0, y1, -.35, .012, KERB, ch=.02)
    s.prism([(-3.16, -.145), (-3.16, -.135), (-2.44, -.004), (-2.44, -.145)], 3.0, shade(WALK, 1.03), 'x', (0, 0, .006))
    s.box((0, -2.78, -.055), (1.5, .60, .012), (.66, .36, .24, 1.), roll=10.2, ch=0)
    s.emit()
    s = Shape("Planted_Edges")
    for x0, x1 in ((-4.9, -1.9), (1.9, 4.9), (-13.6, -9.2), (8.6, 13.4)):
        slab(s, x0, x1, -2.86, -2.30, -.05, .13, KERB, ch=.02); slab(s, x0 + .09, x1 - .09, -2.77, -2.39, -.05, .15, (.34, .26, .19, 1.))
    slab(s, -31.0, 20.8, -21.52, -19.88, -.30, .0, (.40, .31, .22, 1.))
    s.emit()
    for i, (x0, x1) in enumerate(((-4.8, -2.0), (2.0, 4.8), (-13.5, -9.3), (8.7, 13.3))): O.make_hedge("Edge_Hedge_%d" % i, (x0, -2.58), (x1, -2.58), w=.42, h=.46, z0=.10, seed=i)
    build_streets()


def build_streets():
    s = Shape("Roads")
    slab(s, -420, 420, LS, LN, -.45, -.17, ROAD)
    slab(s, SW0, SW1, LN - .01, 300, -.45, -.17, shade(ROAD, .98))
    s.emit()
    s = Shape("Road_Wear")
    for x0, x1, y0, y1, k in ((-18, -8, -35.6, -32.2, .85), (12, 26, -41.4, -38.4, .86), (-30, -24, -40.6, -37.4, .87), (-45.6, -42.4, -14, -2, .85)): slab(s, x0, x1, y0, y1, -.30, -.1655, shade(ROAD, k))
    for i, (x, y, a, L) in enumerate(((-34, -34.4, .03, 30), (4, -34.2, -.03, 28), (-20, -39.6, .03, 28), (14, -38.6, -.04, 26), (-42.4, -24, 1.55, 24), (-44.6, 2, 1.6, 20))): crack(s, x, y, a, L, -.163, 90 + i, w=.07)
    for x, y in ((-12.0, -34.0), (9.0, -39.6), (-42.0, -20.0)): DG.manhole(s, x, y, -.168)
    s.emit()
    s = Shape("Road_Paint")
    for a, b in ((-200, SW0 - 3), (SW1 + 3, 200)):
        for v in (-.13, .13): slab(s, a, b, -36.70 + v - .05, -36.70 + v + .05, -.2, -.160, LINE_Y)
    slab(s, SW0 + .4, (SW0 + SW1) / 2 - .2, LN + 2.2, LN + 2.7, -.2, -.160, LINE)
    for i in range(18): slab(s, (SW0 + SW1) / 2 - .06, (SW0 + SW1) / 2 + .06, LN + 4 + i * 6, LN + 7 + i * 6, -.2, -.160, LINE_Y)
    s.emit()
    # Linden's kerbs and walks: this kit's kerb stands on a road at 0, so the frame goes down with the road
    s = Shape("Kerbs")
    with s.at((0, 0, -.165)):
        kerb_run(s, 'X', LN, 1, SW1 + 2, 110, ((M0, M1),))
        kerb_run(s, 'X', LN, 1, -110, SW0 - 2)
        kerb_run(s, 'X', LS, -1, -110, 110, ((-34.5, -29.5), (24.5, 30.0)))
        kerb_run(s, 'Y', SW1, 1, LN + 2, 90, (ALLEY, LANE))
        kerb_run(s, 'Y', SW0, -1, LN + 2, 90, drives_west())
        kerb_corner(s, SW1 + 2, LN + 2, 180); kerb_corner(s, SW0 - 2, LN + 2, 270)
    s.emit()
    s = Shape("Walks")
    with s.at((0, 0, -.165)):
        walk_run(s, 'X', LN + .16, LN + 1.76, SW1 + 2, 100, 1, ((M0, M1),))
        walk_run(s, 'X', LN + .16, LN + 1.76, -100, SW0 - 2, 2)
        walk_run(s, 'X', LS - 3.4, LS - .16, -100, 100, 3, ((-34.5, -29.5), (24.5, 30.0)), bay=2.0)
        walk_run(s, 'Y', SW1 + .16, SW1 + 1.66, LN + 2, 80, 4, (ALLEY, LANE))
        walk_run(s, 'Y', SW0 - 1.66, SW0 - .16, LN + 2, 80, 5, drives_west())
        for cx, sx in ((SW1, 1), (SW0, -1)):
            v = [(cx + sx * 2, LN + 2)] + [(cx + sx * (2 - 1.84 * math.cos(math.radians(90 * i / 7))), LN + 2 - 1.84 * math.sin(math.radians(90 * i / 7))) for i in range(8)]
            s.prism(v, .20, shade(WALK, 1.02), 'z', (0, 0, .04))
            s.box((cx + sx * 1.12, LN + 1.12, .146), (.62, 1.22, .012), (.66, .36, .24, 1.), yaw=45 * sx, ch=0)
    slab(s, -60, 60, -53.2, -51.0, -.40, .04, shade(WALK, .98))
    s.emit()


# ════════════════════════════════════════════════════════════════
# THE STRIP
# ════════════════════════════════════════════════════════════════
def unit(name, at, yaw, w, h, wall, *, awning=None, sign=WHITE, kind='shelves', seed=1, z=0., door=.5, board=None):
    """a shop in a strip. Frame: the middle of its front at `at`, x to the right as you look at it, -y out to you. Real glass with a shallow
    room behind it: 'shelves' of small goods, 'chairs' before mirrors, 'tables', 'racks' of clothes, 'bare' (to let)"""
    r = random.Random(seed)
    s, g = Shape(name), Shape(name + "_Glass")
    trim, D = shade(wall, 1.16), 4.2
    hw, P, sill, head = w / 2, .46, .52, 2.72
    with s.at(at, yaw), g.at(at, yaw):
        for k in (-1, 1):
            s.box((k * (hw - P / 2), .20, z + h / 2 - .15), (P, .56, h + .3), wall, ch=.02)
            s.box((k * (hw - P / 2), .20, z + .25), (P + .07, .66, .50), shade(wall, .80), ch=.02)
            s.box((k * (hw - .16), D / 2 + .24, z + 1.4), (.12, D - .5, 3.2), (.80, .78, .73, 1.), ch=0)
        s.box((0, .24, z + (h + head) / 2), (w - .02, .44, h - head), wall, ch=.01)
        s.box((0, .20, z + h + .08), (w + .02, .72, .16), trim, ch=.03)
        s.box((0, -.02, z + head + .10), (w - 2 * P, .10, .18), trim, ch=.02)
        s.box((0, -.03, z + h - .32), (w - .02, .06, .12), trim, ch=.01)
        s.box((0, D, z + 1.5), (w - .3, .1, 3.2), (.78, .75, .69, 1.), ch=0); s.box((0, D / 2 + .1, z + .0), (w - .3, D - .3, .05), (.62, .58, .52, 1.), ch=0); s.box((0, D / 2 + .2, z + 2.98), (w - .3, D - .5, .08), (.90, .89, .85, 1.), ch=0)
        for i in range(max(2, int(w / 2.6))): s.box((-hw + (i + .5) * w / max(2, int(w / 2.6)), D * .55, z + 2.92), (1.1, .5, .05), (.98, .98, .94, 1.), ch=0)
        dx = -hw + P + (w - 2 * P) * door; d0, d1 = dx - .95, dx + .95
        for a, b in ((-hw + P, d0), (d1, hw - P)):
            if b - a < .4: continue
            m = (a + b) / 2
            s.box((m, .22, z + sill / 2), (b - a, .30, sill), shade(wall, .86), ch=.01); s.box((m, .18, z + sill + .03), (b - a, .42, .07), trim, ch=.015)
            g.box((m, .24, z + (sill + head) / 2), (b - a, .016, head - sill - .06), GLASS, ch=0)
            n = max(1, round((b - a) / 1.7))
            for k in range(n + 1): s.box((min(max(a + (b - a) * k / n, a + .035), b - .035), .24, z + (sill + head) / 2), (.07, .10, head - sill), (.42, .43, .45, 1.), ch=0)
            s.box((m, .24, z + head - .03), (b - a, .085, .07), (.42, .43, .45, 1.), ch=0); s.box((m, .24, z + sill + .09), (b - a, .085, .07), (.42, .43, .45, 1.), ch=0)
            for e in range(2 if b - a > 2 else 1):                                                 # a sheet or two stuck on the glass, plain shapes
                x = r.uniform(a + .4, m - .35) if e == 0 else r.uniform(m + .35, b - .4); q = z + r.uniform(1.2, 1.9); c = r.choice(((.90, .84, .66, 1.), (.84, .50, .40, 1.), (.52, .66, .74, 1.), WHITE)); s.box((x, .222, q), (r.uniform(.3, .6), .008, r.uniform(.35, .6)), c, ch=0)
        for k, x in ((-1, d0 + .05), (1, d1 - .05), (0, dx)): s.box((x, .24, z + (head - .4) / 2), (.09, .10, head - .4), (.42, .43, .45, 1.), ch=0)
        for q, t in ((head - .42, .09), (.10, .20), (head - .03, .07)): s.box((dx, .24, z + q), (1.9, .085, t), (.42, .43, .45, 1.), ch=0)
        s.box((dx, .11, z - .06), (1.9, .34, .10), shade(WALK, .92), ch=0)                         # the sill under the door: the walk stops at the wall's face
        g.box((dx, .24, z + 1.2), (1.8, .014, 2.1), GLASS, ch=0); g.box((dx, .24, z + head - .20), (1.8, .014, .32), GLASS, ch=0)
        for k in (-1, 1): s.bar((dx + k * .13, .15, z + .85), (dx + k * .13, .15, z + 1.45), .035, .035, STEEL); s.box((dx + k * .13, .19, z + 1.40), (.03, .08, .03), STEEL, ch=0); s.box((dx + k * .13, .19, z + .90), (.03, .08, .03), STEEL, ch=0)
        s.box((0, -.10, z + (3.18 + h - .5) / 2), (min(w * .74, w - 1.4), .22, h - .5 - 3.18), sign, ch=.03) if not awning else s.box((0, -.08, z + h - .86), (w * .55, .18, .74), sign, ch=.03)
        if board: s.box((0, -.215, z + (3.18 + h - .5) / 2), (min(w * .74, w - 1.4) - .2, .02, h - .5 - 3.18 - .2), board, ch=0)
        if awning:
            aw = w - 2 * P + .3
            s.prism([(-.06, 3.36), (-1.28, 2.86), (-1.28, 2.82), (-.06, 3.30)], aw, awning, 'x', (0, 0, z)); s.box((0, -1.27, z + 2.72), (aw, .03, .24), shade(awning, .82), ch=0)
            for k in range(int(aw / .5)): s.box((-aw / 2 + .25 + k * .5, -1.29, z + 2.72), (.22, .012, .23), shade(awning, 1.3), ch=0)
            for k in (-1, 1): s.bar((k * (aw / 2 - .1), 0, z + 2.80), (k * (aw / 2 - .1), -1.24, z + 2.82), .03, .03, STEEL)
        # what stands in the room
        for k in (-1, 1): s.box((k * (hw - P / 2), -.17, z + 2.40), (.16, .20, .30), DARK, ch=.03)
        if kind == 'shelves':
            for j in range(5):
                q = z + .35 + j * .45
                s.box((0, D - .25, q), (w - .6, .36, .04), (.86, .85, .80, 1.), ch=0)
                x = -hw + .5
                while x < hw - .5: v = r.uniform(.10, .30); e = r.uniform(.18, .30); s.box((x + v / 2, D - .25, q + .02 + e / 2), (v * .86, .22, e), r.choice(((.80, .42, .48, 1.), (.88, .80, .56, 1.), (.48, .60, .70, 1.), (.90, .88, .84, 1.), (.54, .42, .60, 1.), (.42, .56, .44, 1.))), ch=0); x += v + .03
            for k in (-1, 1): s.box((k * w * .22, D * .5, z + .70), (.7, 1.5, 1.4), (.84, .82, .76, 1.), ch=.02); [s.box((k * w * .22, D * .5, z + 1.45 + .001 * j), (.5, 1.3 - .3 * j, .12 + .10 * j), r.choice(((.80, .42, .48, 1.), (.48, .60, .70, 1.))), ch=0) for j in range(2)]
        elif kind == 'chairs':
            n = int((w - 1.4) / 1.5)
            for i in range(n):
                x = -hw + .9 + (w - 1.8) * (i + .5) / n
                s.box((x, D - .10, z + 1.55), (.80, .05, 1.10), (.62, .70, .74, 1.), ch=.01); s.box((x, D - .24, z + .86), (1.0, .34, .06), (.86, .85, .82, 1.), ch=.01); s.box((x, D - .30, z + .42), (.8, .3, .8), (.70, .68, .64, 1.), ch=.01)
                s.lathe([(0, 0), (.26, 0), (.26, .03), (.04, .05), (.04, .42), (0, .42)], STEEL, 12, 'z', (x, D - 1.35, z + .03)); s.box((x, D - 1.35, z + .52), (.52, .52, .14), DARK, ch=.05); s.box((x, D - 1.63, z + .86), (.50, .12, .60), DARK, ch=.04)
                for k in (-1, 1): s.box((x + k * .28, D - 1.33, z + .66), (.06, .40, .18), DARK, ch=.01)
            s.box((-hw + 1.7, 1.0, z + .55), (1.6, .5, 1.05), (.76, .70, .60, 1.), ch=.02)
        elif kind == 'tables':
            for i in range(int(w / 2.2)):
                x = -hw + 1.2 + i * 2.2
                s.lathe([(0, 0), (.24, 0), (.03, .05), (.03, .70), (.42, .71), (.42, .75), (0, .75)], (.80, .74, .64, 1.), 14, 'z', (x, 1.5, z)); [s.box((x + k * .62, 1.5, z + .45), (.38, .38, .05), WOOD, ch=0) for k in (-1, 1)]; [s.rod((x + k * .62 + a * .15, 1.5 + b * .15, z), (x + k * .62 + a * .15, 1.5 + b * .15, z + .45), .015, DARK, 6) for k in (-1, 1) for a in (-1, 1) for b in (-1, 1)]; [s.box((x + k * .80, 1.5, z + .70), (.04, .38, .50), WOOD, ch=0) for k in (-1, 1)]
            s.box((0, D - .8, z + .55), (w * .6, .6, 1.1), (.70, .52, .38, 1.), ch=.02); s.box((0, D - .1, z + 2.0), (w * .5, .05, .7), (.32, .36, .34, 1.), ch=0)
        elif kind == 'racks':
            for i in range(int(w / 2.4)):
                x = -hw + 1.3 + i * 2.4
                s.bar((x - .7, 1.8, z + 1.35), (x + .7, 1.8, z + 1.35), .03, .03, STEEL); [s.bar((x + k * .7, 1.8, z), (x + k * .7, 1.8, z + 1.35), .03, .03, STEEL) for k in (-1, 1)]
                for j in range(9): s.box((x - .6 + j * .15, 1.8, z + .95), (.09, .42, .72), r.choice(((.62, .40, .40, 1.), (.44, .50, .60, 1.), (.80, .76, .66, 1.), (.40, .46, .38, 1.), (.72, .60, .44, 1.))), ch=0)
        else:
            s.box((w * .2, 2.4, z + .4), (.5, .5, .8), (.70, .58, .42, 1.)); s.bar((-w * .2, 3.6, z), (-w * .2 + .3, 4.0, z + 2.0), .05, .05, WOOD)
    s.emit(); g.emit()


def build_strip():
    h = 5.0
    Y = -.10
    unit("Unit_W3", (-30.1, Y, 0), 0, 10.0, h, WALLS['W3'], sign=(.60, .40, .32, 1.), kind='racks', seed=3, door=.35)
    unit("Unit_W2", (-20.1, Y, 0), 0, 10.0, h, WALLS['W2'], sign=(.44, .50, .56, 1.), kind='bare', seed=4, door=.7)
    unit("Unit_Sally", (-10.1, Y, 0), 0, 9.98, h, WALLS['W1'], sign=(.93, .92, .88, 1.), kind='shelves', seed=5)
    unit("Unit_Clips", (10.1, Y, 0), 0, 9.98, h, WALLS['E1'], sign=(.93, .92, .88, 1.), kind='chairs', seed=6)
    unit("Unit_E2", (21.05, Y, 0), 0, 11.9, h, WALLS['E2'], sign=(.40, .46, .42, 1.), kind='racks', seed=7, door=.6)
    C.lettering("Unit_Sally_Letters", "SALLY BEAUTY", (-10.1, Y - .235, 3.84), .50, "S", (.62, .16, .24, 1.), thick=.03, fine=1)
    C.lettering("Unit_Clips_Letters", "GREAT CLIPS", (10.1, Y - .235, 3.84), .50, "S", (.16, .26, .46, 1.), thick=.03, fine=1)
    # the wing at the east end looks west over the lot: its middle has the cafe's awning and tables
    for k, (a, b, hh, awn, kind) in enumerate(((-11.6, -3.4, 5.0, None, 'shelves'), (-19.4, -11.6, 5.6, (.24, .42, .46, 1.), 'tables'), (-29.0, -19.4, 5.0, (.62, .30, .22, 1.), 'racks'))):
        c = ((.76, .68, .58, 1.), (.82, .72, .54, 1.), (.68, .58, .50, 1.))[k]
        unit("Wing_%d" % k, (X1, (a + b) / 2, 0), -90, b - a, hh, c, awning=awn, sign=((.54, .56, .60, 1.), (.86, .80, .62, 1.), (.34, .44, .54, 1.))[k], kind=kind, seed=20 + k, door=.35 + .2 * k)
    s = Shape("Strip_Body")
    roof, wall, cap = (.76, .74, .69, 1.), (.66, .60, .52, 1.), (.62, .58, .52, 1.)
    # behind the fronts: the mass, its flat roof below the parapet, the parapets, the party walls standing over it
    # (no two pieces share a face: a lower storey to 3.05, a band above it to 4.35, the parapets 2 cm proud of both)
    for a, b in ((X0, -5.1), (5.1, X1)): slab(s, a, b, 4.2, BACK, -.3, 3.05, wall)
    slab(s, X0, X1, .30, BACK, 3.05, 4.35, wall); slab(s, -5.1, 5.1, .11, .30, 3.10, 4.33, wall); slab(s, -5.1, 6.1, BACK - .12, BACK + .015, -.3, 3.05, wall)
    for a, b in ((-5.35, -5.11), (5.11, 5.35)): slab(s, a, b, .12, 4.2, -.3, 3.05, wall)
    slab(s, X1 + .5, X1 + 11.4, -29.0, -3.4, 3.05, 4.35, wall); slab(s, X1 + 4.2, X1 + 11.4, -29.0, -3.4, -.3, 3.05, wall)
    slab(s, X1 + .02, X1 + 11.4, -3.4, BACK, -.3, 4.35, wall)
    slab(s, X1 + .52, X1 + 4.2, -29.0, -28.88, -.3, 3.05, wall); slab(s, X0, X0 + .12, .52, 4.2, -.3, 3.05, wall)            # the two ends, beside the rooms
    slab(s, X0 + .1, X1 + 11.3, .4, BACK - .1, 4.30, 4.42, roof); slab(s, X1 + .4, X1 + 11.3, -28.9, .4, 4.30, 4.42, roof)
    for a in ((X0 - .02, X1 + 11.42, BACK - .25, BACK + .02), (X0 - .02, X0 + .25, .52, BACK - .25), (X1 + 11.15, X1 + 11.42, -28.75, BACK - .25), (X1 + .52, X1 + 11.42, -29.02, -28.75), (X1 - .02, X1 + .3, -3.38, -.16)): slab(s, *a, 4.2, 5.0, wall, ch=.01); slab(s, a[0] - .05, a[1] + .05, a[2] - .05, a[3] + .05, 5.0, 5.12, cap, ch=.02)
    for x in (-25.1, -15.1, -5.1, 5.1, 15.1): slab(s, x - .12, x + .12, .5, BACK - .2, 4.35, 4.72, shade(roof, .92)); slab(s, x - .16, x + .16, .5, BACK - .2, 4.72, 4.78, cap)
    for i in range(1, 9): slab(s, X0 + .3, X1 + 11.1, i * 2.4 - .03, i * 2.4 + .03, 4.41, 4.432, shade(roof, .86))
    for i in range(1, 11): slab(s, X1 + .5, X1 + 11.1, -28.8 + i * 2.5 - .03, -28.8 + i * 2.5 + .03, 4.41, 4.432, shade(roof, .86))
    s.box((X0 - .03, 10.8, 1.0), (.08, 21.0, .9), shade(wall, .84), ch=0)
    s.emit()
    s = Shape("Strip_Roof_Things")
    r = random.Random(5)
    for i, (x, y) in enumerate(((-31.0, 8.0), (-20.6, 11.0), (-10.4, 7.4), (-.8, 9.6), (3.0, 17.0), (10.6, 8.4), (21.4, 11.2), (33.0, -9.0), (32.6, -16.2), (33.0, -24.0), (33.6, 6.0))):
        z = 4.42
        s.box((x, y, z + .10), (2.2, 1.5, .20), shade(roof, .75)); s.box((x, y, z + .72), (2.1, 1.4, 1.04), (.70, .70, .67, 1.), ch=.03)
        for k in range(6): s.box((x - .30, y - .71, z + .38 + k * .13), (1.3, .02, .05), GREY, ch=0); s.box((x + 1.06, y, z + .38 + k * .13), (.02, 1.1, .05), GREY, ch=0)
        s.lathe([(0, 0), (.44, 0), (.44, .12), (.38, .12), (.38, .04), (0, .04)], (.44, .44, .43, 1.), 16, 'z', (x - .45, y, z + 1.24)); [s.bar((x - .45 - .42 * math.cos(a), y - .42 * math.sin(a), z + 1.35), (x - .45 + .42 * math.cos(a), y + .42 * math.sin(a), z + 1.35), .02, .02, STEEL) for a in (0, 1.05, 2.1)]
        s.tube([(x + 1.1, y + .3, z + .4), (x + 1.7, y + .3, z + .12), (x + 1.7, y + 3.0, z + .10)], .05, (.80, .79, .75, 1.), 7)
    for i in range(26): x, y = r.uniform(X0 + 1, X1 + 10), r.uniform(1.5, BACK - 1); hh = r.uniform(.3, .8); s.rod((x, y, 4.4), (x, y, 4.42 + hh), .06, (.50, .50, .48, 1.), 8); s.lathe([(0, 0), (.13, 0), (.10, .08), (0, .08)], DARK, 10, 'z', (x, y, 4.42))
    for x, y in ((-12.8, 15.6), (7.2, 4.4), (24.8, 4.0)): s.box((x, y, 4.60), (1.2, 1.2, .4), (.74, .74, .70, 1.), ch=.03); s.lathe([(0, 0), (.62, 0), (.5, .22), (0, .34)], (.88, .90, .90, 1.), 12, 'z', (x, y, 4.80))
    s.box((16.8, 18.0, 4.9), (.9, .9, 1.0), (.68, .66, .62, 1.)); s.lathe([(0, 0), (.36, 0), (.30, .5), (.42, .62), (0, .8)], (.60, .60, .58, 1.), 12, 'z', (16.8, 18.0, 5.4))
    s.emit()
    # the shop's own front, where a look from the walk finds nothing: jambs in the slits, a threshold, the awning on its rods
    s = Shape("Front_Finish")
    for x in (-5.0, 5.0): s.box((x, -.075, 1.5), (.30, .33, 3.1), (.60, .48, .40, 1.), ch=.01)                    # (the shop's ceiling and side walls come out to its front's own face)
    s.box((0, -.215, 2.84), (9.7, .06, .18), (.60, .48, .40, 1.), ch=.01)
    s.box((0, -.05, -.12), (9.7, .28, .26), shade(WALK, .8), ch=0)
    for x in (-3.0, 3.0): s.box((x, -.17, .806), (2.76, .25, .022), (.74, .70, .62, 1.), ch=0)
    aw = (.38, .20, .45, 1.)
    s.prism([(-.18, 3.18), (-1.42, 2.80), (-1.42, 2.76), (-.18, 3.12)], 9.8, aw, 'x', (0, 0, 0)); s.box((0, -1.41, 2.66), (9.8, .03, .24), shade(aw, .8), ch=0)
    for k in range(19): s.prism([(-.245, 0), (.245, 0), (.16, -.10), (0, -.14), (-.16, -.10)], .03, shade(aw, .8 if k % 2 else 1.25), 'y', (-4.65 + k * .517, -1.41, 2.56))
    for x in (-4.8, 0, 4.8): s.bar((x, -.18, 2.76), (x, -1.38, 2.77), .03, .03, STEEL)
    for x in (-4.62, 4.62): s.box((x, -.34, 3.36), (.10, .30, .10), DARK); s.box((x, -.52, 3.30), (.20, .20, .16), DARK, ch=.04)
    s.emit()


def build_back():
    """the alley behind the strip: "She goes out the back door ... She walks to her bike at the rack" (ch12)"""
    y = BACK
    s = Shape("Strip_Back")
    wall = (.66, .60, .52, 1.)
    s.box(((X0 + X1 + 11.4) / 2, y + .02, .45), (X1 + 11.4 - X0, .06, .9), shade(wall, .82), ch=0)
    for i in range(8): s.box((X0 + .2 + i * 10.3, y + .06, 2.3), (.34, .16, 5.0), shade(wall, 1.06), ch=.02)
    for x, c in ((4.8, (.40, .30, .44, 1.)), (-9.0, GREY), (-19.0, GREY), (-29.0, (.44, .38, .32, 1.)), (11.0, GREY), (20.6, (.36, .42, .40, 1.)), (32.0, GREY)):
        s.box((x, y + .05, 1.08), (1.26, .12, 2.24), shade(c, .7), ch=.01); s.box((x, y + .09, 1.06), (1.06, .10, 2.12), c, ch=.01); s.box((x + .40, y + .16, 1.0), (.14, .06, .05), STEEL, ch=0); s.box((x, y + .55, -.02), (1.6, .9, .10), WALK, ch=.01)
        s.box((x, y + .11, 2.62), (.26, .24, .18), DARK, ch=.03); s.box((x, y + .15, 2.525), (.20, .16, .03), (.95, .92, .80, 1.), ch=0)
    for x in (-26, -13.4, -3.0, 8.2, 17.4, 26.4):
        s.box((x, y + .13, 2.45), (.12, .12, 4.9), (.78, .75, .69, 1.), ch=.01); s.box((x, y + .15, 4.72), (.30, .22, .30), (.78, .75, .69, 1.), ch=.02); s.box((x, y + .28, .02), (.12, .30, .10), (.78, .75, .69, 1.), ch=.01)
    for x in (-23.4, -6.9, 14.0, 23.6):
        s.box((x, y + .095, 1.55), (.42, .20, .62), (.60, .62, .62, 1.), ch=.02); s.lathe([(0, 0), (.11, 0), (.11, .10), (0, .13)], (.74, .78, .80, 1.), 12, 'y', (x, y + .19, 1.62)); s.rod((x, y + .045, 1.80), (x, y + .045, 4.9), .035, STEEL, 7)
        s.tube([(x + .7, y + .10, 0), (x + .7, y + .10, .62), (x + .7, y + .34, .72), (x + .7, y + .34, .3)], .03, (.72, .66, .36, 1.), 7)
    for k in range(4): x = 1.0 + k * .62; s.tube([(x, y + .60, -.05), (x, y + .60, .66), (x, y + .72, .80), (x, y + 1.08, .80), (x, y + 1.20, .66), (x, y + 1.20, -.05)], .026, (.60, .61, .62, 1.), 8)
    for x, c in ((8.2, (.20, .36, .28, 1.)), (-15.6, (.24, .32, .44, 1.)), (28.4, (.20, .36, .28, 1.))):
        s.prism([(-.80, .02), (.80, .02), (.88, 1.02), (.88, 1.10), (-.88, 1.36), (-.88, 1.02)], 1.9, c, 'x', (x, y + 1.6, -.075))
        for k in (-1, 1): s.box((x + k * 1.0, y + 1.6, .72), (.10, 1.1, .16), shade(c, .8)); s.box((x + k * .48, y + 1.6, 1.185), (.92, 1.74, .04), DARK, roll=-8.4, ch=0)
        for j in range(5): s.box((x - .8 + j * .4, y + 2.50, .60), (.07, .05, .80), shade(c, .82), ch=0)
    for i, (x, q) in enumerate(((-10.6, 1.0), (-10.5, 1.02), (16.4, .9))): W.pallet(s, x, y + q + .02 * i, -.05 + .13 * (i == 1), yaw=4 * i)
    s.emit()
    O.make_board_fence("Alley_Fence", (X0, y + 7.9), (39.0, y + 7.9), h=1.9, z0=-.02, seed=6)
    O.make_board_fence("Alley_Fence_E", (39.0, y + 7.9), (39.0, -26.5), h=1.9, z0=-.02, seed=7, detail=1)


# ════════════════════════════════════════════════════════════════
# LAMPS, CARS, THE SHOPS ACROSS THE STREET
# ════════════════════════════════════════════════════════════════
def build_lot_things():
    s = Shape("Lot_Lamps")
    for x in (4.6, -14.2):
        y = -20.70
        s.lathe([(0, -.1), (.26, -.1), (.26, .62), (.22, .66), (0, .66)], shade(WALK, .97), 16, 'z', (x, y, 0)); s.lathe([(0, 0), (.16, 0), (.16, .04), (.09, .06), (.055, 6.1), (0, 6.12)], (.20, .20, .21, 1.), 12, 'z', (x, y, .66))
        for k in (-1, 1):
            s.tube([(x, y, 6.55), (x, y + k * .45, 6.72), (x, y + k * .86, 6.74)], .04, (.20, .20, .21, 1.), 8); s.box((x, y + k * 1.2, 6.74), (.40, .76, .15), (.22, .22, .23, 1.), ch=.04); s.box((x, y + k * 1.2, 6.655), (.30, .58, .03), (.94, .93, .86, 1.), ch=0)
    s.emit()
    r = random.Random(9)
    for k in range(17):
        x = -29.0 + k * 3.0 + r.uniform(-.5, .5)
        if min(abs(x + 14.2), abs(x - 4.6)) < .9: continue
        O.make_shrub("Island_Shrub_%d" % k, x, -20.7, r.uniform(.46, .62), r.uniform(.62, .86), z0=-.02, seed=k, detail=1, flowers=4 if k % 3 == 0 else 0)
    s = Shape("Walk_Things")
    s.box((23.0, -2.30, .98), (1.14, .46, 1.12), (.58, .59, .60, 1.), ch=.03); s.box((23.0, -2.30, .22), (.40, .30, .44), GREY)
    for a in range(4):
        for b in range(4): s.box((22.60 + b * .265, -2.54, .61 + a * .25), (.24, .02, .22), (.68, .69, .70, 1.), ch=.006)
    for x in (-6.4, 6.6, -16.4): s.lathe([(0, 0), (.24, 0), (.27, .06), (.27, .78), (.30, .80), (.30, .86), (.15, 1.04), (0, 1.06)], (.36, .32, .27, 1.), 18, 'z', (x, -2.35, 0))
    for x in (-8.3, 15.4):
        with s.at((x, -.95, 0), 180):
            for k in (-.7, .7): s.box((k, 0, .22), (.06, .42, .44), DARK, ch=.01); s.box((k, -.20, .62), (.06, .06, .44), DARK, ch=.01)
            for j in range(4): s.box((0, -.15 + j * .12, .46), (1.7, .09, .035), WOOD, ch=.006)
            for j in range(3): s.box((0, -.235, .60 + j * .12), (1.7, .03, .09), WOOD, ch=.006)
    for y in (-13.6, -17.2):                                                                             # the cafe's tables under the wing's awning
        s.lathe([(0, 0), (.24, 0), (.03, .05), (.03, .70), (.40, .71), (.40, .75), (0, .75)], (.84, .82, .76, 1.), 16, 'z', (25.4, y, 0))
        for k in (-1, 1): s.box((25.4, y + k * .72, .45), (.40, .40, .04), (.46, .30, .20, 1.), ch=.01); s.box((25.4, y + k * .91, .72), (.40, .03, .46), (.46, .30, .20, 1.), ch=.01); [s.rod((25.4 + a * .17, y + k * .72 + b * .16, 0), (25.4 + a * .17, y + k * .72 + b * .16, .44), .015, DARK, 6) for a in (-1, 1) for b in (-1, 1)]
    s.emit()
    z = -.14
    W.car("Car_Red_Sedan", (-8.10, -6.15, z), 90, (.50, .19, .17, 1.), kind='sedan')
    W.car("Car_Silver_Wagon", (5.40, -6.25, z), 90, (.66, .69, .72, 1.), kind='wagon')
    W.car("Car_White_Sedan", (-5.40, -17.2, z), -90, (.88, .88, .86, 1.), kind='sedan')
    W.car("Car_Dark_Sedan", (2.70, -17.1, z), 90, (.20, .22, .25, 1.), kind='sedan')
    W.pickup("Car_Pickup", (10.80, -17.0, z), -90, (.50, .45, .38, 1.), load=False)
    W.car("Car_Navy_Sedan", (-16.2, -6.10, z), 90, (.24, .31, .44, 1.), kind='sedan', step=.4)
    make_deep_car("Across_Car_0", -6.5, -48.4, 4.6, (.36, .22, .22, 1.), kind='sedan', along='X', z0=-.06)
    make_deep_car("Across_Car_1", 14.5, -48.3, 5.3, (.72, .71, .68, 1.), kind='pickup', along='-X', z0=-.06)
    make_deep_car("House_Car_0", -50.6, HOUSES[1][1], 4.7, (.62, .65, .68, 1.), kind='suv', along='X', z0=-.02)


def build_across():
    """the shops across Linden (the deli is one of them), at the heights and the colours the painted window has"""
    row = ((-58, -49, 4.6, (.72, .64, .54, 1.), None, 'racks'), (-49, -38, 5.4, (.60, .46, .38, 1.), (.32, .42, .36, 1.), 'bare'), (-30, -21, 4.8, (.78, .72, .62, 1.), (.66, .28, .22, 1.), 'shelves'), (-21, -12.5, 5.8, (.62, .42, .34, 1.), None, 'racks'),
           (-12.5, -5, 4.8, (.78, .70, .58, 1.), (.72, .40, .26, 1.), 'tables'), (-5, 4.5, 5.2, (.68, .50, .40, 1.), (.80, .62, .28, 1.), 'tables'), (4.5, 12.5, 6.2, (.76, .68, .58, 1.), None, 'shelves'), (12.5, 23.0, 4.8, (.58, .44, .38, 1.), (.66, .28, .22, 1.), 'racks'),
           (32, 42, 5.0, (.76, .70, .60, 1.), None, 'shelves'), (42, 53, 5.6, (.64, .52, .44, 1.), (.32, .42, .52, 1.), 'bare'))
    s = Shape("Across_Bodies")
    for k, (a, b, h, c, awn, kind) in enumerate(row):
        unit("Across_%d" % k, ((a + b) / 2, -53.2, .04), 180, b - a - .02, h, c, awning=awn, sign=((.84, .80, .68, 1.), (.40, .48, .54, 1.), (.72, .64, .46, 1.))[k % 3], kind=kind, seed=80 + k, door=.3 + .1 * (k % 5))
        slab(s, a, b, -66.0, -57.4, -.3, h - .5, shade(c, .92)); slab(s, a, b, -57.4, -53.65, 3.05, h - .5, shade(c, .92)); slab(s, a + .21, b - .21, -65.8, -53.7, h - .52, h - .42, (.72, .70, .65, 1.))
        for e in (0, 1):                                                                                 # the end walls beside the room
            slab(s, (a, b - .10)[e], (a + .10, b)[e], -57.4, -53.75, -.3, 3.05, shade(c, .92))
        for q in ((a, a + .2, -65.8, -53.65), (b - .2, b, -65.8, -53.65), (a, b, -66.0, -65.8)): slab(s, *q, h - .5, h, shade(c, .96)); slab(s, q[0] - .0, q[1] + .0, q[2], q[3], h, h + .10, shade(c, 1.12))
        m = a + (b - a) * (.3 + .1 * (k % 4)); s.box((m, -60.0, h + .10), (2.0, 1.4, 1.1), (.68, .68, .65, 1.), ch=.03); s.lathe([(0, 0), (.44, 0), (.44, .12), (0, .12)], GREY, 14, 'z', (m, -60.0, h + .65))
    s.emit()


# ════════════════════════════════════════════════════════════════
# HOUSES, POLES, TREES, THE COUNTRY
# ════════════════════════════════════════════════════════════════
ROOFS = ((.44, .31, .24, 1.), (.38, .32, .28, 1.), (.52, .33, .25, 1.), (.36, .33, .31, 1.))
SIDES = ((.80, .74, .62, 1.), (.74, .74, .68, 1.), (.78, .68, .58, 1.), (.84, .80, .72, 1.))


def build_country():
    for k, (x, y, front) in enumerate(HOUSES):
        O.make_town_house("House_%d" % k, x, y, front, w=HOUSE_W[front == "+Y"], d=HOUSE_D, wall=SIDES[k % 4], roof=ROOFS[k % 4], roof_kind=("gable", "hip")[k % 2], garage=GARAGE[k % 2], detail=1, z0=-.025, seed=k + 30, stories=1)
    # concrete from every garage door to its road: the drives over the side street's west walk, and the lane behind the second row
    s = Shape("House_Drives")
    for k, ((x, _), (a, b)) in enumerate(zip(garages("+X"), drives_west())): drive(s, 'X', x - .12, SW0 - 1.65, (a + b) / 2, b - a, -.002, seed=k, z0=-.3, z_end=-.106)
    for k, (x, y) in enumerate(garages("+Y")): drive(s, 'Y', y - .12, LANE[0] + .01, x, DRIVE_W, -.002, seed=k + 9, z0=-.3)
    drive(s, 'X', 48.0, SW1 + 1.65, sum(LANE) / 2, LANE[1] - LANE[0], -.008, seed=20, z0=-.3, bay=4.0, z_end=-.106)
    s.emit()
    O.make_board_fence("Fence_Lane", (SW1 + 3.0, LANE[1] + .6), (50, LANE[1] + .6), h=1.9, z0=-.04, seed=7, detail=1)
    r = random.Random(6)
    spots = []
    for y, f, side in ((BACK + 40, "+Y", 'back'), (BACK + 57, "+Y", 'back')): spots += [(max(x + r.uniform(-1, 1), -28.0), y, f, r.random() < .3, side) for x in range(-30, 90, 17)]
    for x, f, side in ((-78.0, "-X", 'back'), (-96.0, "+X", 'front')): spots += [(x, y + r.uniform(-1, 1), f, r.random() < .3, side) for y in range(-24, 80, 17)]
    for y, f, side in ((-78.0, "-Y", 'back'), (-96.0, "+Y", 'front')): spots += [(x + r.uniform(-1, 1), y, f, r.random() < .35, side) for x in range(-92, 96, 17)]
    for x, f, side in ((56.0, "+X", 'back'), (74.0, "+X", 'back'), (92.0, "-X", 'back')): spots += [(x, y, f, r.random() < .3, side) for y in (-20, -3, 14, 31, 48)]
    O.make_roofs_far("Next_Streets", spots, seed=9)
    O.make_board_fence("Fence_Across", (-94, -70.0), (94, -70.0), h=1.9, z0=-.04, seed=2, detail=1)
    s = Shape("Power_Poles")
    tips = [DG.pole(s, x, LS - 2.9, h=9.8, z=-.02, arms=1, can=i == 2, along='x', seed=40 + i) for i, x in enumerate((-96, -64, -34.0, -.6, 28.0, 62.0, 96.0))]
    for a, b in zip(tips, tips[1:]):
        for p, q in zip(a, b): DG.wire(s, p, q, sag=.7, r=.020, n=8)
    g = [DG.pole(s, 35.0 if i == 1 else x, BACK + 6.9, h=9.2, z=-.05, arms=1, can=i == 1, along='x', seed=50 + i) for i, x in enumerate((-33.0, 2.0, 37.6))]
    for a, b in zip(sorted(g, key=lambda t: t[0][0]), sorted(g, key=lambda t: t[0][0])[1:]):
        for p, q in zip(a, b): DG.wire(s, p, q, sag=.6, r=.020, n=8)
    s.emit()
    for i, (x, y, to) in enumerate(((-22.0, LN + 2.3, -90), (30.0, LN + 2.3, -90), (-60.0, LN + 2.3, -90), (12.0, LS - 3.0, 90), (64.0, LN + 2.3, -90))): O.make_street_lamp("Street_Lamp_%d" % i, x, y, to, h=8.0, z0=-.02, on=False)
    s = Shape("Street_Signs")
    DG.road_sign(s, SW1 + 1.9, LN + 2.0, 'street', 0, z=-.02); DG.road_sign(s, 40.0, LN + 2.2, 'plate', 90, z=-.02)
    s.emit()
    O.make_hydrant("Hydrant", 6.4, LN + 2.2, -90, z0=-.02)
    # trees: the verge, the ends, the far walk (the painted set's places), then the next streets and the woods all round
    for i, (x, y, h) in enumerate(((-24.0, -28.2, 6.8), (-8.6, -28.2, 6.4), (15.4, -28.2, 6.2), (-32.2, -28.2, 6.2))): O.make_live_oak("Live_Oak_%d" % i, x, y, h, detail=1, z0=-.03, seed=i + 2)
    for i, (x, y, h) in enumerate(((-15.6, -28.3, 4.4), (7.6, -28.2, 4.5), (21.6, -28.2, 4.3), (-36.4, -18.0, 4.6), (-36.4, -7.0, 4.4), (-36.4, 6.0, 4.6))): O.make_crape_myrtle("Crepe_Myrtle_%d" % i, x, y, h, detail=1, z0=-.03, seed=i + 5)
    for i, (x, y, h) in enumerate(((-49.4, -17.0, 7.4), (-49.2, -2.4, 7.8), (-49.6, 12.2, 7.2), (-49.2, 26.6, 7.6), (-16.4, BACK + 12.4, 8.4), (.2, BACK + 11.6, 7.8), (15.2, BACK + 12.4, 8.6), (30.4, BACK + 11.8, 8.0), (46.0, -14.0, 7.8), (45.4, 6.0, 8.4), (27.2, -57.0, 7.4), (-34.0, -58.0, 7.8))):
        O.make_live_oak("Street_Oak_%d" % i, x, y, h, detail=.5, z0=-.05, seed=i + 60)
    far = []
    for y in (BACK + 34.4, BACK + 48, BACK + 66): far += [(x + r.uniform(-4, 4), y + r.uniform(-3, 3) * (.15 if y < BACK + 40 else 1), r.uniform(7, 10)) for x in range(-32, 98, 13)]      # the first row behind the lane's fence, not on the lane
    for x in (-68, -87, -106): far += [(x + r.uniform(-3, 3), y + r.uniform(-4, 4), r.uniform(7, 10)) for y in range(-26, 88, 13)]
    for y in (-72, -87, -106): far += [(x + r.uniform(-4, 4), y + r.uniform(-3, 3), r.uniform(7, 10)) for x in range(-98, 98, 13)]
    for x in (48, 65, 83, 104): far += [(x + r.uniform(-3, 3), y + r.uniform(-4, 4), r.uniform(7, 10)) for y in range(-26, 60, 13)]
    DG.far_trees("Far_Trees", far, seed=4)
    for i, (p, q, h) in enumerate((((-124, -124), (124, -124), 10), ((124, 112), (-34, 112), 10), ((-50, 112), (-124, 112), 10), ((-124, 112), (-124, -28), 10), ((-124, -46), (-124, -124), 10), ((124, -124), (124, -46), 10), ((124, -28), (124, 112), 10))):
        O.make_treeline_far("Woods_%d" % i, p, q, h, z0=-.3, seed=i + 30, deep=12)
    for i, (p, q, h) in enumerate((((-300, -250), (300, -250), 15), ((300, 220), (-300, 220), 15), ((-260, 220), (-260, -250), 15), ((270, -250), (270, 220), 15))): O.make_treeline_far("Far_Woods_%d" % i, p, q, h, z0=-.4, seed=50 + i, deep=16, fine=0)
    r = random.Random(12)
    DG.weeds("Weeds", [(r.uniform(-35, -5.4), r.uniform(-29.2, -27.2), -.02, r.uniform(.7, 1.3)) for _ in range(40)] + [(r.uniform(3.6, 40), r.uniform(-29.2, -27.2), -.02, r.uniform(.7, 1.3)) for _ in range(44)] + [(r.uniform(-34, 38), BACK + 7.6 + r.uniform(0, .25), -.02, r.uniform(.8, 1.6)) for _ in range(50)]
             + [(-35.9 + r.uniform(-.6, .4), r.uniform(-26, 20), -.02, r.uniform(.7, 1.2)) for _ in range(24)], seed=3)
    DG.soften(("Live_Oak", "Crepe_Myrtle", "Street_Oak", "Woods", "Far_Woods", "Far_Trees", "Island_Shrub", "Edge_Hedge"))


def main():
    C.clear_scene()
    build_shop()
    build_ground()
    build_strip()
    build_back()
    build_lot_things()
    build_across()
    build_country()
    export_glb(os.path.join(_HERE, "../../../assets/3d/locales/cosmic_comics_outside.glb"))


if __name__ == "__main__":
    main()
