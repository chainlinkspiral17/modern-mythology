# build_kwik_stop_outside.py
# ════════════════════════════════════════════════════════════════
# THE KWIK STOP FROM OUTSIDE (draft 1, 2026-12-25): Linden and Gallatin on
# a Sunday in June, about a quarter to three (vol 6 ch1, "The Stranger").
#
# Andy: "Build all three" (outdoor views for chapter 1 to open on), and on
# exteriors: "need to be featured", "proper scale of the whole exterior. and
# landscape", "it has to be just right"; no palms, this is Texas.
#
# The shop itself is build_kwik_stop.py's, run as it stands and NOT changed:
# its seventeen angles are painted, and what its windows look out on is what
# this set must show from the other side. So this file
#   1  builds that set,
#   2  takes out the parts that belong to other scenes (the red Peugeot, the
#      tow truck, the NexCorp van) and the parts that were only ever meant to
#      be seen from indoors (box pumps, box cars, lumps for trees),
#   3  puts real shapes at the same places, and
#   4  adds what stands where no window looked: the streets with their kerbs,
#      signals, poles and wires, the houses, the Gas & Go over the crossing.
# The white sedan of ch1 n23 to 29 ("no front plate") is in its stall at the
# lot's edge, nose out to the lot.
#
# Blender: x east, y north, z up. The front door is at the origin and faces
# south. Exports assets/3d/locales/kwik_stop_outside.glb, which no preset of
# Background3D.gd names: the plan v6_kwik_stop_outside.json carries "glb".
# Next draft: the lot at dusk and by night, a bus stop, more in the yards.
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
import build_kwik_stop as K                                  # noqa: E402
from _props import deep_gallatin as DG, deep_out as O, deep_works as W   # noqa: E402
from _props.deep_car import make_deep_car                    # noqa: E402
from _props.geometry import export_glb                       # noqa: E402
from _props.deep_street import (TAR, WALK, KERB, gone, slab, join_inside, kerb_run, kerb_corner, walk_run, crack, stain, signal, word_on, garage_of, drive)   # noqa: E402
from _props.deep_works import (Shape, shade, STEEL, GREY, DARK, BLACK, WHITE, CREAM, YELLOW, RED, WOOD)   # noqa: E402

LOT = (0.47, 0.46, 0.43, 1.0)          # asphalt the sun has had for twenty years
ROAD = (0.38, 0.375, 0.36, 1.0)
LAWN = (0.44, 0.50, 0.27, 1.0)
DRY = (0.56, 0.52, 0.34, 1.0)
LINE = (0.86, 0.84, 0.76, 1.0)
LINE_Y = (0.86, 0.71, 0.24, 1.0)
NAVY = K.COL_BRAND_NAVY
SHOP_RED = K.COL_BRAND_RED
PALE = (0.88, 0.86, 0.80, 1.0)

# Linden runs east-west (y -20.3 .. -28.3), Gallatin north-south (x -22.5 .. -14.5)
LN, LS, GW, GE = -20.3, -28.3, -22.5, -14.5
CAN_Y = -13.5                          # the canopy's middle
DRIVES_L = ((-8.6, -1.6), (4.6, 11.6)) # the two drives from Linden
DRIVE_G = (-15.4, -9.2)                # the one from Gallatin
JOIN = (-13.4, -9.6)                   # the drive between this lot and the next one, through the planted strip
# the houses round the shop: over Gallatin (their fronts), behind the fence (their backs, on the lane their garages open to)
HOUSES = ((-42.0, -8.0, "+X"), (-42.6, 6.5, "+X"), (-42.0, 21.5, "+X"), (-42.4, 37.0, "+X"), (-4.0, 28.4, "+Y"), (11.0, 29.0, "+Y"), (26.5, 28.4, "+Y"), (41.5, 28.6, "+Y"))
HOUSE_W, HOUSE_D, GARAGE = (12.0, 13.0), 8.6, ("L", "R")      # over Gallatin and behind; every second one has its garage on the other side
DRIVE_W = 5.0
PARKED = (0, 2, 3)                     # the houses over Gallatin with a car out: it stands beside the garage's middle, at the front door, and the drive is as wide as that
LANE = (36.9, 42.1)                    # the lane behind the second row, from Gallatin east


def garages(front):
    return [garage_of(x, y, f, HOUSE_W[f == "+Y"], HOUSE_D, GARAGE[k % 2]) for k, (x, y, f) in enumerate(HOUSES) if f == front]


def drives_west():
    """the span of every drive over Gallatin's west walk"""
    return tuple((min(g - DRIVE_W / 2, HOUSES[k][1] - 1.1), max(g + DRIVE_W / 2, HOUSES[k][1] + 1.1)) if k in PARKED else (g - DRIVE_W / 2, g + DRIVE_W / 2) for k, (_, g) in enumerate(garages("+X")))


# ════════════════════════════════════════════════════════════════
# 1 and 2 · THE PAINTED SET, LESS WHAT IS NOT OUT HERE TODAY
# ════════════════════════════════════════════════════════════════
def build_shop():
    if not isinstance(getattr(getattr(bpy, "app", None), "version", None), tuple):
        return                             # the audits' stand-in for Blender has no scene to take parts out of: they read the shop under its own name
    for f in (K.build_shell, K.build_counter, K.build_harmony_banner, K.build_beer_cooler, K.build_coffee_station, K.build_snack_aisles,
              K.build_newspaper_stack, K.build_magazine_rack, K.build_floor_props, K.build_polish_pass, K.build_polish_pass_2,
              K.build_polish_pass_3, K.build_polish_pass_4, K.build_polish_pass_5, K.build_hero_props_2026_08, K.build_hero_props_2026_09,
              K.build_forecourt_world, K.build_window_table_2026_11, K.build_transom, K.build_clerk_side, K.build_southeast_corner,
              K.build_stock_room, K.build_store_outside, K.build_town_past_the_lot, K.build_far_view):
        f()
    # other scenes' things
    gone("*__kwik_stop*", "*__ks_*", "NexCorp_Van*", "Peugeot*", "TowTruck*", "ReporterSedan*")
    # what gets a real shape below, or lies differently out here
    gone("Car_*", "Truck_*", "Pump_*", "Canopy_*", "Island_*", "Pole_*", "Streetlamp_*", "Squeegee_*", "Town_Tree_*", "Town_House_*",
         "Town_Driveway*", "Town_Parked*", "GasGo_*", "Street_*", "Walk_Linden", "Walk_Gallatin", "Walk_Far_Side", "Curb_Street", "Curb_Asphalt_Edge",
         "Linden_Line_*", "Gallatin_Line_*", "ParkLine_*", "Lawn_Verges", "Ground_Field*", "Scrub_*", "Asphalt*", "East_Shop_Asphalt",
         "East_Shop_Line*", "South_Office_Asphalt", "South_Office_Line*", "South_Office_Lawn", "South_Office_Shrub*", "Walk_Paint", "Yard_Bin_Bag*",
         "Decal_Burger*", "Decal_Cigs*", "Decal_Lottery*", "Neon_OPEN*", "Neon_ATM*", "Neon_ICECOLD*", "Neon_BEER*")          # window signs that face indoors
    # the name over the walk: its strokes cross each other there (nobody indoors sees them); here each letter is one piece, on the same board
    import bmesh
    me = bpy.data.objects["Front_Fascia"].data
    bm = bmesh.new(); bm.from_mesh(me)
    old = {v for v in bm.verts if v.co.y < -1.052}
    more = list(old)
    while more:                                                                 # all of each stroke, its back on the board too
        for e in more.pop().link_edges:
            for v in e.verts:
                if v not in old: old.add(v); more.append(v)
    bmesh.ops.delete(bm, geom=list(old), context='VERTS')
    bm.to_mesh(me); bm.free()
    s = Shape("Front_Fascia_Letters")
    word_on(s, "KWIK STOP", (0, -1.05, 3.60), .50, SHOP_RED, 'S', width=K._letters_width("KWIK STOP", .52))
    s.emit()
    join_inside("Shop_Indoors", (-5.95, 9.95), (.105, 9.05), 3.2)


# ════════════════════════════════════════════════════════════════
# THE GROUND: lot, walks, streets
# ════════════════════════════════════════════════════════════════
def build_ground():
    s = Shape("Ground_Country")
    for a in ((-420, 420, -520, -90, DRY), (-420, 420, 90, 360, DRY), (-420, -120, -90, 90, DRY), (120, 420, -90, 90, DRY), (-120, 120, -90, 90, LAWN)):
        slab(s, *a[:4], -.40, -.16, a[4])
    s.emit()
    s = Shape("Ground_Lawns")
    for x0, x1, y0, y1, c in ((-13.0, -6.2, .05, 17.3, LAWN), (14.16, 18.24, -18.8, JOIN[0] - .02, LAWN), (14.16, 18.24, JOIN[1] + .02, 60, LAWN), (-13.0, 14.16, 17.4, 60, LAWN), (GE + 1.7, 90, -44, LS - 1.7, LAWN),
                              (-90, GW - 1.7, LN + 1.7, 60, LAWN), (42.6, 90, -18.8, 60, LAWN), (18.4, 42.6, 5.0, 60, LAWN)):
        slab(s, x0, x1, y0, y1, -.30, .06, shade(c, 1.0 + .03 * math.sin(x0 * 7 + y0)))
    s.emit()
    # ── the lot: the forecourt, the side, the yard (one level with the shop's own walk)
    s = Shape("Lot_Asphalt")
    slab(s, -13.0, 14.0, -18.8, -1.6, -.30, -.020, LOT)
    slab(s, -13.0, -6.5, -1.6, .05, -.30, -.020, LOT)
    slab(s, 6.1, 14.0, -1.6, 4.1, -.30, -.020, shade(LOT, .97))
    slab(s, 10.0, 14.0, 4.1, 9.3, -.30, -.020, shade(LOT, .97))
    slab(s, -8.0, 14.0, 9.3, 17.1, -.30, -.020, shade(LOT, .93))
    slab(s, 18.4, 42.4, -18.8, 4.8, -.30, -.020, shade(LOT, .95))                     # the neighbour's
    slab(s, 9.0, 31.0, -40.9, -32.6, -.30, .062, shade(LOT, .95))                     # the office's
    for a in ((12.2, 16.4, LS - 4.3, LS), (24.0, 28.2, LS - 4.3, LS)): slab(s, *a, -.30, .062, shade(LOT, .95))
    for a, b in DRIVES_L: slab(s, a, b, LN + 1.3, -18.6, -.30, -.016, shade(LOT, 1.03))
    s.emit()
    s = Shape("Lot_Wear")
    z = -.0155
    for x0, x1, y0, y1, k in ((-12.2, -8.4, -11.2, -8.3, .80), (7.4, 12.6, -10.6, -7.9, .84), (-2.0, 1.6, -9.0, -7.4, .82), (8.4, 13.4, -17.8, -15.6, .86), (3.0, 7.6, 12.0, 14.6, .84)):
        slab(s, x0, x1, y0, y1, -.10, z, shade(LOT, k))
    for i, a in enumerate(((-12.6, -9.0, .1, 9), (-4, -8.4, -.2, 8), (4.5, -7.6, .3, 8), (-12.4, -15.2, .5, 6), (12.8, -3, -1.7, 9), (10.6, -12, -1.2, 6), (-7.6, -2.4, -1.3, 5), (1.5, -18.2, 1.2, 4), (-9.6, -17.6, .9, 5),
                           (20, -8.6, .1, 10), (30, -12, -.2, 9), (38, -4, -1.6, 9), (-6, 11, .1, 9), (4, 15.8, .2, 8))):
        crack(s, *a, -.012, i)
    for i, (x, y) in enumerate(((-7.0, -4.9), (-4.2, -5.4), (4.2, -5.1), (9.8, -4.4), (-9.8, -4.7), (4.9, -13.2), (-5.0, -13.6), (-5.2, -11.8), (12.6, -5.0), (5.4, -16.0), (26, -7), (31.6, -6.4))):
        stain(s, x, y, .30 + .10 * (i % 3), -.0105 - .0004 * i, i)
    s.emit()
    s = Shape("Lot_Paint")
    for i in (-4, -3, -2, -1, 1, 2, 3, 4): slab(s, i * 2.8 - .05, i * 2.8 + .05, -6.9, -1.9, -.06, -.008, shade(LINE_Y, .97))
    for i in range(7): slab(s, 23.0 + i * 2.8, 23.1 + i * 2.8, -9.0, -4.2, -.06, -.008, LINE)
    for i in range(8): slab(s, 10.15 + i * 2.8, 10.25 + i * 2.8, -38.6, -34.6, -.02, .070, LINE)
    s.emit()
    s = Shape("Wheel_Stops")
    for i in (-3, -2, 2, 3):
        x = (i + (.5 if i > 0 else -.5)) * 2.8
        s.prism([(-.075, -.02), (.075, -.02), (.055, .085), (.035, .11), (-.035, .11), (-.055, .085)], 1.80, shade(WALK, .96), 'x', (x, -2.25, 0))
        for k in (-.7, .7): s.rod((x + k, -2.25, .10), (x + k, -2.25, .125), .018, DARK, 6)
    s.emit()
    # the walk along the shop front, three slabs deep, and its kerb
    s = Shape("Walk_Front")
    for i in range(9):
        x = -6.5 + 13.0 * i / 9
        s.box((x + .722, -.80, -.049), (1.425, 1.60, .11), shade(WALK, .95 + .03 * (i % 3)), ch=.010)
    s.box((0, -1.66, -.05), (13.0, .12, .13), KERB, ch=.02)
    s.emit()
    s = Shape("Lot_Kerbs")
    for x0, x1, y0, y1 in ((14.0, 14.16, -18.8, JOIN[0]), (14.0, 14.16, JOIN[1], 17.2), (18.24, 18.4, -18.8, JOIN[0]), (18.24, 18.4, JOIN[1], 4.96),
                           (14.0, 18.4, JOIN[0] - .16, JOIN[0]), (14.0, 18.4, JOIN[1], JOIN[1] + .16), (-8.16, -8.0, 9.3, 17.2), (-8.16, 14.16, 17.10, 17.26), (-13.16, -12.96, -8.6, .0), (-13.16, -6.45, -.10, .06),
                           (18.24, 42.6, 4.8, 4.96), (42.4, 42.56, -18.8, 4.96), (8.84, 31.16, -41.06, -40.9), (8.84, 9.0, -41.06, -32.6), (31.0, 31.16, -41.06, -32.6)):
        slab(s, x0, x1, y0, y1, -.20, .13, KERB, ch=.02)
    s.emit()
    s = Shape("Lots_Joined")                         # concrete from one lot to the next, no grass between
    drive(s, 'X', 14.0, 18.4, sum(JOIN) / 2, JOIN[1] - JOIN[0], -.012, seed=6, bay=2.2)
    s.emit()
    build_streets()


def build_streets():
    s = Shape("Roads")
    slab(s, -420, 420, LS, LN, -.30, -.012, ROAD)
    slab(s, GW, GE, LN, 260, -.30, -.012, shade(ROAD, .98))
    slab(s, GW, GE, -420, LS, -.30, -.012, shade(ROAD, .98))
    s.emit()
    s = Shape("Road_Wear")
    for x0, x1, y0, y1, k in ((-11, -4, -23.6, -21.2, .84), (22, 34, -27.6, -25.2, .86), (-21.8, -19.2, -8, 2, .85), (-17.6, -15.3, 14, 22, .87), (-44, -34, -23.4, -21.0, .85), (-17.8, -15.2, -48, -40, .86)):
        slab(s, x0, x1, y0, y1, -.10, -.0085, shade(ROAD, k))
    for i, (x, y, a, L) in enumerate(((-12, -24.0, .05, 22), (14, -22.0, -.05, 26), (12, -26.6, .04, 24), (-60, -24.6, .02, 30), (-18.2, -12, 1.55, 18), (-20.6, 8, 1.6, 20), (-16.4, -34, -1.55, 20), (-18, -20.6, -.9, 7), (-21, -26, .6, 6))):
        crack(s, x, y, a, L, -.0062, 40 + i, w=.07)
    for x, y in ((-16.2, -22.4), (3.0, -22.2), (-20.4, -2.0), (-20.2, -36.0), (34.0, -26.2)):
        DG.manhole(s, x, y, -.014)
    s.emit()
    s = Shape("Road_Paint")
    z0, z1 = -.05, -.004
    # the middle lines: two yellow ones, whole near the crossing, and dashes down Gallatin
    for a, b in ((-200, GW - 5.2), (GE + 5.2, 200)):
        for v in (-.13, .13): slab(s, a, b, -24.3 + v - .05, -24.3 + v + .05, z0, z1, LINE_Y)
    for a, b in ((LN + 5.2, 150), (-200, LS - 5.2)):
        for v in (-.13, .13): slab(s, -18.5 + v - .05, -18.5 + v + .05, a, b, z0, z1, LINE_Y)
    # stop bars and crossings on the four arms
    slab(s, GE + 4.3, GE + 4.8, -24.0, LN - .5, z0, z1, LINE)
    slab(s, GW - 4.8, GW - 4.3, LS + .5, -24.6, z0, z1, LINE)
    slab(s, -18.2, GE - .5, LS - 4.8, LS - 4.3, z0, z1, LINE)
    slab(s, GW + .5, -18.8, LN + 4.3, LN + 4.8, z0, z1, LINE)
    for i in range(8):
        y = LS + .75 + i * .95
        for x in (GE + 1.2, GW - 3.4): slab(s, x, x + 2.2, y, y + .5, z0, z1, LINE)
        x = GW + .75 + i * .95
        for y in (LN + 1.2, LS - 3.4): slab(s, x, x + .5, y, y + 2.2, z0, z1, LINE)
    s.emit()
    s = Shape("Kerbs")
    kerb_run(s, 'X', LN, 1, GE + 2.0, 120, DRIVES_L + ((22.0, 27.0), (34.0, 39.0)))
    kerb_run(s, 'X', LN, 1, -120, GW - 2.0)
    kerb_run(s, 'X', LS, -1, GE + 2.0, 120, ((12.2, 16.4), (24.0, 28.2)))
    kerb_run(s, 'X', LS, -1, -120, GW - 2.0, ((-31.5, -26.5), (-48, -43)))
    kerb_run(s, 'Y', GE, 1, LN + 2.0, 90, (DRIVE_G, LANE))
    kerb_run(s, 'Y', GW, -1, LN + 2.0, 90, drives_west())
    kerb_run(s, 'Y', GE, 1, -120, LS - 2.0)
    kerb_run(s, 'Y', GW, -1, -120, LS - 2.0, ((-41.0, -36.0),))
    # the four corners turn on a 2 m radius
    for cx, cy, a0 in ((GE + 2, LN + 2, 180), (GW - 2, LN + 2, 270), (GW - 2, LS - 2, 0), (GE + 2, LS - 2, 90)):
        kerb_corner(s, cx, cy, a0)
    s.emit()
    s = Shape("Walks")
    walk_run(s, 'X', LN + .16, LN + 1.60, GE + 2.0, 100, 1, DRIVES_L + ((22.0, 27.0), (34.0, 39.0)))
    walk_run(s, 'X', LN + .16, LN + 1.60, -100, GW - 2.0, 2)
    walk_run(s, 'X', LS - 1.60, LS - .16, GE + 2.0, 100, 3, ((12.2, 16.4), (24.0, 28.2)))
    walk_run(s, 'X', LS - 1.60, LS - .16, -100, GW - 2.0, 4, ((-31.5, -26.5), (-48, -43)))
    walk_run(s, 'Y', GE + .16, GE + 1.50, LN + 2.0, 80, 5, (DRIVE_G, LANE))
    walk_run(s, 'Y', GW - 1.60, GW - .16, LN + 2.0, 80, 6, drives_west())
    walk_run(s, 'Y', GE + .16, GE + 1.50, -100, LS - 2.0, 7)
    walk_run(s, 'Y', GW - 1.60, GW - .16, -100, LS - 2.0, 8, ((-41.0, -36.0),))
    for cx, cy, sx, sy in ((GE, LN, 1, 1), (GW, LN, -1, 1), (GW, LS, -1, -1), (GE, LS, 1, -1)):      # the corners' own slabs, with the ramp's tile
        n = 7
        v = [(cx + sx * 2, cy + sy * 2)] + [(cx + sx * (2 - 1.84 * math.cos(math.radians(90 * i / n))), cy + sy * (2 - 1.84 * math.sin(math.radians(90 * i / n)))) for i in range(n + 1)]
        s.prism(v, .20, shade(WALK, 1.02), 'z', (0, 0, .04))
        with s.at((cx + sx * 1.12, cy + sy * 1.12, .146), 45 if sx * sy > 0 else -45): s.box((0, 0, 0), (.62, 1.22, .012), (.66, .36, .24, 1.), ch=0)
    s.emit()
    s = Shape("Storm_Drains")
    with s.at((-10.6, LN, 0), 90): DG.storm_drain(s, 0, 0, 1)
    with s.at((-25.6, LS, 0), -90): DG.storm_drain(s, 0, 0, 1)
    s.emit()


# ════════════════════════════════════════════════════════════════
# THE FORECOURT
# ════════════════════════════════════════════════════════════════
def pump(s, x, y, z):
    """a two-sided pump, its faces to the west and the east where the cars stand: cabinet, head with its screen, three grades, the hoses in
    their boots, a lit topper"""
    with s.at((x, y, z)):
        s.box((0, 0, .06), (.66, 1.04, .12), DARK)
        s.box((0, 0, .60), (.50, .94, .98), WHITE, ch=.035)
        s.box((0, 0, .60), (.512, .62, .72), shade(PALE, .94), ch=.01)
        s.box((0, 0, 1.12), (.46, .90, .10), DARK)
        s.box((0, 0, 1.48), (.54, .98, .66), WHITE, ch=.05)
        s.box((0, 0, 1.90), (.40, .90, .22), NAVY, ch=.05)
        s.box((0, 0, 1.795), (.41, .91, .03), SHOP_RED, ch=0)
        for k in (-1, 1):
            f = k * .272
            s.box((f, 0, 1.62), (.02, .56, .26), DARK, ch=.01)                                        # the screen, its two rows of digits
            for j in (0, 1): s.box((k * .283, 0, 1.68 - j * .12), (.006, .40, .07), (.72, .78, .70, 1.), ch=0)
            for j in range(3): s.box((k * .278, -.27 + j * .27, 1.36), (.03, .20, .13), (YELLOW, (.86, .86, .84, 1.), (.40, .55, .40, 1.))[j], ch=.01)
            s.box((k * .278, .36, 1.62), (.03, .16, .24), GREY, ch=.01)                                # the card slot and keys
            s.box((k * .294, .36, 1.68), (.01, .10, .015), BLACK, ch=0)
            for a in range(3):
                for b in range(3): s.box((k * .294, .325 + a * .035, 1.60 - b * .035), (.01, .024, .024), WHITE, ch=0)
            s.box((k * .262, 0, .42), (.014, .50, .26), (.90, .86, .60, 1.), ch=0)                    # the notice low down
            for j, y0 in enumerate((-.30, 0., .30)):                                                    # nozzles in their boots, a hose each
                s.box((k * .285, y0, .98), (.09, .13, .26), BLACK, ch=.02)
                s.bar((k * .33, y0, .86), (k * .33, y0, 1.12), .045, .05, (.24, .30, .26, 1.) if j else DARK)
                s.tube([(k * .33, y0, 1.12), (k * .37, y0, 1.17), (k * .40, y0 + .01, 1.12)], .016, STEEL, 6)
                s.tube([(k * .33, y0, .86), (k * .42, y0 + .03, .62), (k * .47, y0 + .06, .36), (k * .44, y0 + .10, .24), (k * .38, y0 + .13, .40), (k * .34, y0 + .14, .90), (k * .31, y0 + .14, 1.22), (k * .27, y0 + .14, 1.26)], .018, BLACK, 7)


def build_forecourt():
    y, z = CAN_Y, 4.60
    s = Shape("Fuel_Canopy")                          # a flat deck on pale posts, navy band with the red line under it, as the painted window shows it
    slab(s, -6.85, 6.85, y - 3.85, y + 3.85, z + .04, z + .66, PALE)
    with s.at((0, y, 0)):
        R, n = .28, 4
        O4 = [(6.99 - R + R * math.cos(a), 3.99 - R + R * math.sin(a)) for a in [math.pi / 2 * i / n for i in range(n + 1)]]
        ring = O4 + [(-x, y_) for x, y_ in O4[::-1]] + [(-x, -y_) for x, y_ in O4] + [(x, -y_) for x, y_ in O4[::-1]]
        for a, b, c, g in ((z - .02, z + .10, PALE, 0), (z + .10, z + .20, SHOP_RED, .02), (z + .20, z + .68, NAVY, .0), (z + .68, z + .74, PALE, .03)):
            s.prism([(x * (1 + g / 7), q * (1 + g / 4)) for x, q in ring], b - a, c, 'z', (0, 0, (a + b) / 2))
        for i in range(-4, 5):                                                                            # the band's panel joints
            for k in (-1, 1): s.box((i * 1.5, k * 3.995, z + .44), (.02, .02, .46), shade(NAVY, .7), ch=0)
        for i in range(-2, 3):
            for k in (-1, 1): s.box((k * 6.995, i * 1.5, z + .44), (.02, .02, .46), shade(NAVY, .7), ch=0)
        for i in range(27): s.box((-6.5 + i * .5, 0, z - .035), (.03, 7.4, .04), shade(PALE, .86), ch=0)       # the soffit's ribs
        for lx in (-5.2, -1.75, 1.75, 5.2):
            for ly in (-2.0, 2.0):
                s.box((lx, ly, z - .05), (.62, .62, .06), WHITE, ch=.01)
                s.box((lx, ly, z - .085), (.46, .46, .02), (.98, .97, .90, 1.), ch=0)
        for k in range(3): s.box((-4.0 + 4.0 * k, .6, z + .72), (.5, .4, .30), GREY)                       # drains and a vent on the deck
    s.emit()
    s = Shape("Pump_Islands")
    for px in (-3.5, 3.5):
        c = [(px + .55 * math.cos(a), y + (2.65 if math.sin(a) >= 0 else -2.65) + .55 * math.sin(a)) for a in [2 * math.pi * i / 20 for i in range(20)]]
        s.prism(c, .17, shade(WALK, 1.0), 'z', (0, 0, .065))
        s.prism([(px + (a - px) * 1.05, y + (b - y) * 1.012) for a, b in c], .12, YELLOW, 'z', (0, 0, .04))
        for q in (-2.5, 2.5):
            s.box((px, y + q, .15 + 2.23), (.30, .30, 4.46), PALE, ch=.03)
            s.box((px, y + q, .32), (.42, .42, .34), GREY, ch=.02)
            s.box((px, y + q, 4.50), (.44, .44, .10), GREY, ch=.02)
            s.box((px + .17, y + q, 2.4), (.05, .08, 4.3), shade(PALE, .85), ch=0)
        for q in (-3.05, 3.05):                                                                           # hoops at both ends
            s.tube([(px - .34, y + q, .1), (px - .34, y + q, .72), (px - .25, y + q, .82), (px + .25, y + q, .82), (px + .34, y + q, .72), (px + .34, y + q, .1)], .045, YELLOW, 10)
        pump(s, px, y, .15)
        # the bin with the squeegee bucket on its side
        s.box((px, y + 1.55, .57), (.46, .46, .84), NAVY, ch=.04)
        s.lathe([(0, 0), (.25, 0), (.27, .05), (.20, .16), (0, .18)], DARK, 14, 'z', (px, y + 1.55, .99))
        s.box((px, y + 1.24, .68), (.30, .20, .24), (.30, .50, .66, 1.), ch=.02)
        s.bar((px + .05, y + 1.24, .75), (px + .10, y + 1.22, 1.35), .025, .025, WOOD)
    s.emit()
    s = Shape("Tank_Lids")                            # the fill caps of the tanks under the lot
    for i in range(3): DG.manhole(s, 9.4 + i * 1.1, -14.4, -.018, r=.30); s.lathe([(0, 0), (.26, 0), (.26, .008), (0, .01)], (RED, WHITE, YELLOW)[i], 18, 'z', (9.4 + i * 1.1, -14.4, -.004))
    s.emit()
    # the tanks' three vent pipes: up the shop's back wall, on the walk, strapped to it, clear of the doors and of where cars drive
    s = Shape("Tank_Vents")
    y, top = 9.29, 4.75
    for i in range(3):
        x = 6.75 + i * .22
        s.rod((x, y, -.02), (x, y, top), .036, (.80, .80, .78, 1.), 10)
        s.lathe([(0, 0), (.065, 0), (.065, .05), (0, .05)], (.62, .62, .60, 1.), 10, 'z', (x, y, .0))
        s.lathe([(0, 0), (.062, 0), (.062, .11), (.03, .15), (0, .15)], GREY, 10, 'z', (x, y, top))
    for z in (.75, 2.15, 3.30):
        s.box((6.97, 9.20, z), (.66, .10, .05), GREY, ch=0)
        s.box((6.97, y + .042, z), (.60, .012, .045), GREY, ch=0)
    s.emit()
    pole_sign()
    s = Shape("Lot_Lights")
    for x, q, to in ((-12.6, -7.7, 0.), (13.2, -7.6, 180.)):
        s.lathe([(0, -.3), (.26, -.3), (.26, .62), (.20, .66), (0, .66)], shade(WALK, .98), 14, 'z', (x, q, 0))
        s.lathe([(0, 0), (.15, 0), (.15, .04), (.09, .06), (.055, 6.6), (0, 6.62)], (.36, .35, .33, 1.), 10, 'z', (x, q, .66))
        with s.at((x, q, 7.2), to):
            s.bar((0, 0, 0), (1.15, 0, .10), .07, .07, (.36, .35, .33, 1.))
            s.box((1.45, 0, .09), (.74, .36, .15), (.40, .39, .37, 1.), ch=.03)
            s.box((1.45, 0, .005), (.56, .28, .03), (.94, .93, .86, 1.), ch=0)
    s.emit()


def build_front_trim():
    """what the shop front wants when you stand before it: a sill under the wall, steel jambs, corner boards, stickers and a neon ring that
    face the street (plain shapes: the words are the painter's to leave out)"""
    s = Shape("Front_Jambs")
    s.box((0, -.02, -.10), (12.36, .30, .24), shade(WALK, .8), ch=0)
    for k in (-1, 1):
        s.box((k * 1.56, -.115, 1.52), (.13, .05, 3.0), STEEL, ch=.01)
        s.box((k * 6.09, -.09, 1.52), (.16, .16, 3.08), CREAM, ch=.01)
    s.box((0, -.115, 2.47), (3.0, .05, .16), STEEL, ch=.01)
    s.emit()
    s = Shape("Front_Window_Signs")
    for x, z, w, h, c in ((-4.10, 1.62, .55, .40, (.92, .82, .34, 1.)), (-4.32, 1.12, .34, .30, WHITE), (-2.78, 1.24, .42, .44, (.90, .56, .26, 1.)), (4.22, 1.20, .46, .50, (.88, .86, .78, 1.)), (2.74, 1.06, .40, .28, (.36, .52, .66, 1.))):
        s.box((x, .089, z), (w, .008, h), c, ch=0)
        s.box((x, .083, z + h * .18), (w * .7, .006, h * .22), shade(c, .55), ch=0)
    for cx, c in ((-3.42, (.90, .40, .30, 1.)), (3.45, (.44, .62, .82, 1.))):
        s.tube([(cx + .40 * math.cos(a), .072, 1.93 + .19 * math.sin(a)) for a in [2 * math.pi * i / 20 for i in range(20)]], .014, c, 6, loop=True)
        s.tube([(cx - .24, .072, 1.93), (cx - .12, .072, 2.00), (cx, .072, 1.90), (cx + .12, .072, 2.00), (cx + .24, .072, 1.93)], .012, WHITE, 6)
    s.emit()


def pole_sign():
    """the shop's sign over the corner of Linden and Gallatin, two posts, both faces lettered; the prices under it as plain red bars"""
    x, y = -11.6, -17.2
    s = Shape("Corner_Sign")
    for k in (-1, 1):
        s.box((x + k * .95, y, 3.5), (.20, .20, 7.2), PALE, ch=.02)
        s.box((x + k * .95, y, .12), (.42, .42, .30), shade(WALK, .98), ch=.02)
    s.box((x, y, 6.55), (3.3, .42, 1.50), PALE, ch=.05)
    s.box((x, y, 6.55), (3.14, .44, 1.34), SHOP_RED, ch=.02)
    s.box((x, y, 5.88), (3.14, .445, .10), NAVY, ch=0)
    s.box((x, y, 4.98), (2.3, .36, 1.10), PALE, ch=.04)
    s.box((x, y, 4.98), (2.16, .38, .96), DARK, ch=.01)
    for f in (-1, 1):
        for j in range(3):
            q = 5.28 - j * .30
            s.box((x - f * .74, y + f * .195, q), (.42, .012, .16), ((.86, .86, .84, 1.), YELLOW, (.45, .62, .45, 1.))[j], ch=0)
            for d in range(3): s.box((x + f * (.02 + d * .30), y + f * .195, q), (.20, .012, .20), (.90, .24, .16, 1.), ch=0)
    s.emit()
    s = Shape("Corner_Sign_Letters")
    for f, faces in ((-1, 'S'), (1, 'N')): word_on(s, "KWIK STOP", (x, y + f * .22, 6.60), .50, CREAM, faces, width=2.72)
    s.emit()
    # the bed round its feet
    s = Shape("Corner_Bed")
    P = [(x + 1.9 * math.cos(a) * (1 if math.cos(a) > 0 else .72), y + 1.0 * math.sin(a)) for a in [2 * math.pi * i / 18 for i in range(18)]]
    s.prism(P, .30, KERB, 'z', (0, 0, .02))
    s.prism([(x + (a - x) * .90, y + (b - y) * .84) for a, b in P], .30, (.36, .27, .20, 1.), 'z', (0, 0, .05))
    s.emit()
    for i, (dx, dy, r, h) in enumerate(((-.55, .35, .42, .62), (.1, -.42, .40, .56), (.55, .30, .44, .66), (1.25, -.05, .40, .58), (-.95, -.25, .34, .50))):
        O.make_shrub("Corner_Shrub_%d" % i, x + dx, y + dy, r, h, z0=.16, seed=i, detail=1, flowers=5 if i % 2 else 0)


# ════════════════════════════════════════════════════════════════
# CARS (each stands where the painted window has one)
# ════════════════════════════════════════════════════════════════
def build_cars():
    ox, oy = K.REPORTER_SEDAN_XY
    W.car("Reporter_White_Sedan", (ox, oy, -.02), -90, (.90, .90, .88, 1.), kind='sedan')           # no front plate: the plate boxes come off below
    s = Shape("Reporter_White_Sedan_Rear_Plate")
    s.box((ox, oy + 2.352, .70), (.31, .03, .16), (.90, .89, .84, 1.), ch=0)
    s.emit()
    W.car("Customer_Dark_Sedan", (5.25, CAN_Y, -.02), 90, (.22, .22, .27, 1.), kind='sedan')
    W.pickup("Customer_Old_Pickup", (7.0, -4.6, -.02), 90, (.42, .37, .33, 1.), load=False)
    W.car("Neighbour_Wagon", (27.6, -6.6, -.02), 90, (.36, .40, .46, 1.), kind='wagon', step=.4)
    W.car("Neighbour_Sedan", (35.9, -6.7, -.02), -90, (.62, .60, .55, 1.), kind='sedan', step=.4)
    make_deep_car("Office_Car", 17.0, -36.6, 4.6, (.46, .22, .18, 1.), kind='sedan', along='Y', z0=.062)
    # in the drives and at the kerb of the houses over Gallatin
    make_deep_car("House_Car_0", -33.2, HOUSES[0][1], 4.7, (.64, .67, .70, 1.), kind='suv', along='-X', z0=.075)
    make_deep_car("House_Car_1", -33.4, HOUSES[2][1], 5.3, (.30, .34, .40, 1.), kind='pickup', along='-X', z0=.075)
    make_deep_car("House_Car_2", -33.0, HOUSES[3][1], 4.6, (.78, .76, .70, 1.), kind='sedan', along='-X', z0=.075)


# ════════════════════════════════════════════════════════════════
# POLES, WIRES, SIGNALS, LAMPS
# ════════════════════════════════════════════════════════════════
def build_street_things():
    s = Shape("Traffic_Signals")
    signal(s, GE + 1.05, LS - 1.05, 90)               # south-east corner: over Linden's eastbound lane, faces the west
    signal(s, GW - 1.05, LN + 1.05, -90)              # north-west: over the westbound lane, faces the east
    signal(s, GW - 1.05, LS - 1.05, 0)                # south-west: over Gallatin's southbound lane, faces the north
    signal(s, GE + 1.05, LN + 1.05, 180)              # north-east, by the lot: over the northbound lane, faces the south
    s.emit()
    s = Shape("Signal_Cabinet")
    s.box((GW - 2.6, LS - 2.4, .80), (.62, .74, 1.40), (.72, .73, .72, 1.), ch=.03); s.box((GW - 2.6, LS - 2.4, .06), (.80, .92, .16), WALK)
    s.emit()
    s = Shape("Power_Poles")
    tips = []
    for i, x in enumerate((-88, -52, -27.4, 8.0, 44.0, 80.0)):
        tips.append(DG.pole(s, x, LS - 2.3, h=10.2, z=0., arms=1, can=i in (3,), along='x', seed=i))
    for a, b in zip(tips, tips[1:]):
        for p, q in zip(a, b): DG.wire(s, p, q, sag=.8, r=.020, n=8)
    g = []
    for i, y in enumerate((-2.0, 34.0, 70.0)): g.append(DG.pole(s, GW - 2.4, y, h=9.8, z=0., arms=1, can=i == 0, along='y', seed=20 + i))
    for a, b in zip(g, g[1:]):
        for p, q in zip(a, b): DG.wire(s, p, q, sag=.8, r=.020, n=8)
    DG.wire(s, g[0][-1], (-6.0, 6.0, 3.9), sag=.9, r=.020, n=10)                                  # the shop's own line, over Gallatin
    s.emit()
    for i, (x, y, to) in enumerate(((22.0, LN + 2.0, -90), (56.0, LN + 2.0, -90), (30.0, LS - 2.0, 90), (-40.0, LN + 2.0, -90), (GE + 1.9, 26.0, 180), (GE + 1.9, -52.0, 180))):
        O.make_street_lamp("Street_Lamp_%d" % i, x, y, to, h=8.0, on=False)
    s = Shape("Street_Signs")
    DG.road_sign(s, GE + 1.75, LS - 2.4, 'street', 0, z=.05)
    DG.road_sign(s, 17.0, LN + 1.9, 'plate', 90, z=.05)
    DG.road_sign(s, GE + 1.9, 10.0, 'plate', 0, z=.05)
    s.emit()
    O.make_hydrant("Hydrant", 15.6, LN + 2.1, -90, z0=.06)
    # the row of news boxes and the bench at the walk belong to the shop (K has the racks): one bench on Linden
    s = Shape("Bench_Linden")
    with s.at((18.0 + .8, LN + 2.2, .06), 180):
        for k in (-.75, .75): s.box((k, 0, .22), (.07, .44, .44), WALK, ch=.01); s.box((k, -.20, .60), (.07, .07, .44), WALK, ch=.01)
        for j in range(4): s.box((0, -.15 + j * .12, .465), (1.8, .09, .04), WOOD, ch=.006)
        for j in range(3): s.box((0, -.235, .60 + j * .12), (1.8, .03, .09), WOOD, ch=.006)
    s.emit()


# ════════════════════════════════════════════════════════════════
# THE GAS & GO OVER THE CROSSING (what the painted window has at its place, as the Gas & Go's own set has it: white boards over a navy
# foot, a navy band; one sign with its name's shapes left plain, since this is not its scene)
# ════════════════════════════════════════════════════════════════
def build_gas_and_go():
    navy, white = (.13, .20, .36, 1.), (.90, .90, .88, 1.)
    s = Shape("GasGo_Lot")
    slab(s, -52, -24.2, -56, LS - 1.7, -.30, .02, shade(LOT, .98))
    for a, b in ((-31.5, -26.5), (-48, -43)): slab(s, a, b, LS - 1.8, LS - .2, -.30, .03, shade(LOT, 1.02))
    slab(s, GW - 1.8, GW - .2, -41, -36, -.30, .03, shade(LOT, 1.02)); slab(s, -24.4, GW - 1.5, -41, -36, -.30, .025, shade(LOT, 1.02))
    s.emit()
    s = Shape("GasGo_Shop")
    slab(s, -46, -30, -49, -39, 0, .75, navy)
    slab(s, -45.96, -30.04, -48.96, -39.04, .75, 4.5, white)
    for k in range(14): slab(s, -46.0, -30.0, -49.0, -39.0, .80 + k * .19, .815 + k * .19, shade(white, .84))
    slab(s, -46.12, -29.88, -49.12, -38.88, 3.45, 4.35, navy, ch=.02); slab(s, -46.2, -29.8, -49.2, -38.8, 4.35, 4.55, (.76, .76, .74, 1.), ch=.02)
    slab(s, -45.4, -30.6, -39.02, -38.95, .5, 3.1, (.70, .71, .70, 1.))
    for i in range(7):
        x = -45.2 + i * 2.1
        slab(s, x, x + 1.94, -39.0, -38.93, .62 if i != 3 else .06, 3.0, (.24, .31, .35, 1.))
    slab(s, -46.6, -29.4, -38.9, -37.4, 3.05, 3.25, white, ch=.02)
    slab(s, -41.0, -38.4, -45.4, -43.4, 4.6, 5.6, GREY, ch=.03)
    slab(s, -46.6, -29.4, -38.9, -37.3, .0, .12, WALK, ch=.02)
    for x in (-44, -41, -35, -32): s.lathe([(0, 0), (.08, 0), (.08, .95), (0, 1.0)], YELLOW, 10, 'z', (x, -37.0, 0))
    s.box((-31.4, -38.2, .72), (1.2, .8, 1.2), white, ch=.03)
    s.emit()
    s = Shape("GasGo_Fuel_Canopy")
    slab(s, -44, -28, -37.0 + .3, -31.0, 4.75, 5.55, white, ch=.05)
    slab(s, -44.05, -27.95, -36.75, -30.95, 5.0, 5.45, navy)
    for x in (-40.5, -31.5):
        slab(s, x - .7, x + .7, -36.0, -31.8, 0, .16, WALK, ch=.03)
        s.box((x, -34.9, 2.4), (.34, .34, 4.7), white, ch=.03); s.box((x, -32.4, 2.4), (.34, .34, 4.7), white, ch=.03)
        for q in (-34.2, -33.0):
            s.box((x, q, .95), (.5, .7, 1.6), white, ch=.04); s.box((x, q, 1.42), (.52, .5, .40), DARK, ch=.01); s.box((x, q, 1.90), (.44, .72, .26), navy, ch=.03)
    s.emit()
    s = Shape("GasGo_Car_Wash")
    slab(s, -51.8, -47.6, -54.0, -40.0, 0, .75, navy); slab(s, -51.75, -47.65, -53.95, -40.05, .75, 4.0, white); slab(s, -51.9, -47.5, -54.1, -39.9, 3.3, 4.05, navy, ch=.02)
    slab(s, -51.3, -48.1, -40.1, -39.95, .02, 3.0, (.12, .13, .15, 1.))
    for i in range(6): slab(s, -51.2 + i * .52, -50.76 + i * .52, -39.98, -39.9, 1.0, 3.0, (NAVY, (.80, .82, .82, 1.))[i % 2])
    s.emit()
    s = Shape("GasGo_Price_Sign")
    for k in (-.9, .9): s.box((-27.0 + k, -31.4, 3.0), (.2, .2, 6.2), white, ch=.02)
    s.box((-27.0, -31.4, 6.0), (2.9, .4, 1.3), navy, ch=.04); s.box((-27.0, -31.4, 4.6), (2.5, .36, 1.3), white, ch=.04)
    for f in (-1, 1):
        s.box((-27.0, -31.4 + f * .205, 6.0), (2.0, .02, .42), white, ch=0)
        for j in range(3): s.box((-27.6, -31.4 + f * .185, 5.0 - j * .38), (.7, .02, .2), shade(white, .7), ch=0); s.box((-26.55, -31.4 + f * .185, 5.0 - j * .38), (.8, .02, .24), DARK, ch=0)
    s.emit()
    make_deep_car("GasGo_Car_0", -33.9, -33.7, 4.6, (.70, .70, .68, 1.), kind='suv', along='X', z0=.02)
    make_deep_car("GasGo_Car_1", -43.4, -33.4, 4.7, (.26, .32, .44, 1.), kind='sedan', along='-X', z0=.02)
    make_deep_car("GasGo_Car_2", -26.6, -46.0, 5.3, (.54, .25, .20, 1.), kind='pickup', along='Y', z0=.02)


# ════════════════════════════════════════════════════════════════
# HOUSES, TREES, THE COUNTRY
# ════════════════════════════════════════════════════════════════
ROOF_BROWN = ((.44, .31, .24, 1.), (.38, .32, .28, 1.), (.52, .33, .25, 1.), (.36, .33, .31, 1.))
WALLS = ((.80, .74, .62, 1.), (.74, .74, .68, 1.), (.78, .68, .58, 1.), (.84, .80, .72, 1.))


def build_houses():
    # over Gallatin: their fronts. Behind the fence: their backs. Where the painted set has them.
    for k, (x, y, front) in enumerate(HOUSES):
        O.make_town_house("House_%d" % k, x, y, front, w=HOUSE_W[front == "+Y"], d=HOUSE_D, wall=WALLS[k % 4], roof=ROOF_BROWN[k % 4], roof_kind=("gable", "hip")[k % 2], garage=GARAGE[k % 2],
                          detail=1, z0=.052, seed=k + 3, stories=1)
    # concrete from every garage door to its road: the drives over Gallatin's west walk, and the lane behind the second row
    s = Shape("House_Drives")
    for k, ((x, _), (a, b)) in enumerate(zip(garages("+X"), drives_west())): drive(s, 'X', x - .12, GW - 1.59, (a + b) / 2, b - a, .078, seed=k, z_end=.064)
    for k, (x, y) in enumerate(garages("+Y")): drive(s, 'Y', y - .12, LANE[0] + .01, x, DRIVE_W, .078, seed=k + 9)
    drive(s, 'X', 66.0, GE + 1.49, sum(LANE) / 2, LANE[1] - LANE[0], .072, seed=20, bay=4.0, z_end=.064)
    s.emit()
    # the next streets: whole houses, coarser, their backs to us (a garage that faces us would want a road of its own here)
    r = random.Random(4)
    spots = []
    for y, f, side in ((49.0, "+Y", 'back'), (66.0, "+Y", 'back')):
        spots += [(max(x + r.uniform(-1, 1), -4.5), y, f, r.random() < .3, side) for x in range(-8, 90, 17)]        # off Gallatin's walk
    for x, f, side in ((-62.0, "-X", 'back'), (-80.0, "+X", 'front')):
        spots += [(x, y + r.uniform(-1, 1), f, r.random() < .3, side) for y in range(-10, 70, 17)]
    for y, f, side in ((-58.0, "-Y", 'back'), (-76.0, "-Y", 'back'), (-92.0, "-Y", 'back')):
        spots += [(x + r.uniform(-1, 1), y, f, r.random() < .3, side) for x in range(-4, 96, 17)]
    for y, f, side in ((-68.0, "-Y", 'back'), (-86.0, "-Y", 'back')):
        spots += [(x + r.uniform(-1, 1), y, f, r.random() < .3, side) for x in range(-96, -28, 17)]
    for x, f, side in ((62.0, "+X", 'back'), (80.0, "+X", 'back')):
        spots += [(x, y, f, False, side) for y in (-10, 7, 24)]
    O.make_roofs_far("Next_Streets", spots, seed=5)
    O.make_board_fence("Fence_South", (GE + 3.0, -50.5), (92, -50.5), h=1.9, seed=2)
    O.make_board_fence("Fence_Lane", (GE + 2.6, LANE[1] + .6), (92, LANE[1] + .6), h=1.9, seed=7, detail=1)
    O.make_board_fence("Fence_East", (43.5, 5.5), (43.5, 20.0), h=1.9, seed=3)


def build_trees():
    # near: the planted strip east of the lot, the corner, behind the shop (at the painted set's own places)
    for i, (x, y, h, d) in enumerate(((16.3, -15.6, 6.4, 1), (16.4, -7.6, 7.4, 1), (16.2, 1.2, 6.4, 1), (-10.6, 12.6, 7.8, 1), (18.6, 21.6, 8.6, 1), (3.6, 22.2, 8.4, 1), (-9.8, 23.0, 7.6, 1), (33.6, 21.8, 7.6, 1))):
        O.make_live_oak("Live_Oak_%d" % i, x, y, h, detail=d, z0=.03, seed=i + 1)
    for i, (x, y, h) in enumerate(((-10.5, 4.6, 4.3), (16.4, 9.0, 4.2), (16.4, 14.6, 4.0), (-26.2, LS - 3.4, 4.4), (32.6, -33.2, 4.4), (7.6, -34.0, 4.2))):
        O.make_crape_myrtle("Crepe_Myrtle_%d" % i, x, y, h, detail=1, z0=.03, seed=i + 1)
    for i, (x, y, h) in enumerate(((-31.0, -1.0, 6.6), (-30.4, 13.8, 7.4), (-31.2, 29.4, 7.0), (-49.8, -33.4, 7.0), (-25.4, -51.4, 7.6), (-6.0, -40.0, 8.0), (3.4, -44.6, 8.6), (36.4, -44.0, 8.4), (46.0, -12.0, 7.6), (45.4, 1.6, 8.2), (-51.0, 14.0, 9.0), (-50.6, 29.0, 9.0))):
        O.make_live_oak("Street_Oak_%d" % i, x, y, h, detail=.5, z0=0, seed=i + 40)
    r = random.Random(8)
    far = []
    for y in (57, 77): far += [(x + r.uniform(-4, 4), y + r.uniform(-3, 3), r.uniform(7, 10)) for x in range(-10, 96, 13)]
    for x in (-71, -92): far += [(x + r.uniform(-3, 3), y + r.uniform(-4, 4), r.uniform(7, 10)) for y in range(-14, 74, 13)]
    for y in (-67, -84, -101): far += [(x + r.uniform(-4, 4), y + r.uniform(-3, 3), r.uniform(7, 10)) for x in list(range(-98, -28, 13)) + list(range(-6, 98, 13))]
    for x in (54, 71, 92): far += [(x + r.uniform(-3, 3), y + r.uniform(-4, 4), r.uniform(7, 10)) for y in range(-14, 48, 13)]
    DG.far_trees("Far_Trees", far, seed=3)
    DG.soften(("Far_Trees",))
    # the woods all round, two depths; Gallatin and Linden go through them
    for i, (p, q, h) in enumerate((((-10, -122), (150, -122), 10), ((-150, -122), (-28, -122), 10), ((150, 96), (-10, 96), 10), ((-27, 96), (-150, 96), 10), ((-120, 96), (-120, -16), 10), ((-120, -34), (-120, -122), 10),
                                   ((124, -122), (124, -34), 10), ((124, -14), (124, 96), 10))):
        O.make_treeline_far("Woods_%d" % i, p, q, h, z0=-.2, seed=i, deep=12)
    for i, (p, q, h) in enumerate((((-10, -250), (320, -250), 15), ((-320, -250), (-46, -250), 15), ((320, 190), (-320, 190), 15), ((-260, 190), (-260, -250), 15), ((270, -250), (270, 190), 15))):
        O.make_treeline_far("Far_Woods_%d" % i, p, q, h, z0=-.3, seed=20 + i, deep=16, fine=0)
    O.make_hedge("Hedge_Office", (12.6, -41.3), (17.0, -41.3), h=.9, w=.8, z0=.05)
    O.make_hedge("Hedge_Office_1", (23.0, -41.3), (27.4, -41.3), h=.9, w=.8, z0=.05)
    r = random.Random(11)
    DG.weeds("Weeds", [(r.uniform(-13, -8.4), r.uniform(1, 17), .05, r.uniform(.7, 1.3)) for _ in range(40)]
             + [q for q in [(14.4 + r.random() * 3.6, r.uniform(-18.4, 17), .05, r.uniform(.7, 1.3)) for _ in range(50)] if not JOIN[0] - .4 < q[1] < JOIN[1] + .4]
             + [(r.uniform(-7.8, 13.8), 17.0 + r.uniform(-.05, .3), .0, r.uniform(.8, 1.5)) for _ in range(30)], seed=2)
    DG.soften(("Live_Oak", "Crepe_Myrtle", "Street_Oak", "Woods", "Far_Woods", "Corner_Shrub"))


def main():
    K.clear_scene()
    build_shop()
    build_ground()
    build_forecourt()
    build_front_trim()
    build_cars()
    build_street_things()
    build_gas_and_go()
    build_houses()
    build_trees()
    export_glb(os.path.join(_HERE, "../../../assets/3d/locales/kwik_stop_outside.glb"))


if __name__ == "__main__":
    main()
