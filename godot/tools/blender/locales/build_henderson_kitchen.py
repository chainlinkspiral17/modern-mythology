"""Henderson Kitchen — vol6 placement script.

DRAFT 5 (pass 330, 2026-11-10) — THE HOUSE AROUND THE KITCHEN. The S
wall had a 2 m x 2 m open HOLE in it (x -1..1) straight onto the front
lawn: every establishing shot showed the street through it, "the
basement door opens" framed it, and three stair treads stood under the
front window. The text has a front door AND a kitchen doorway ("He
opens the front door quietly ... Jesse, at the kitchen doorway", ch22),
stairs up ("He goes up the stairs"), and a dining room nobody dines in
("the room where the small table that holds the lamp lives", ch23).
The house front (build_henderson_porch_front) is flat: the door, the
kitchen window east of it. So:

    x -10.05      -5.65     -3.25                    +3.25
      +-------------+---------+------------------------+   y 5.5 (back)
      |             |  stair  |  sink        stove     |
      |   DINING    |  up  ^  |                  fridge|
      |  lamp table |  HALL   |       table      bsmt >|
      |             =         =  <- kitchen doorway    |
      +---window----+--door---+---------window---------+   y 0 (front)

The S wall is closed with a wider front window; the kitchen doorway is
a cased opening in the W wall; the hall has the front door, the stair
up along the shared wall (a real flight into a dark well) and a back
door; the dining room across the hall is carpet, a chandelier with no
table under it, and the small table with the lamp.

DRAFT 6 (2026-12-24, the stand-in a painter paints over and a camera walks
through). The room keeps its furniture, its colours and its staging; what
was broken or missing is mended:
  * the wear, stain, scuff and ceiling-shadow plates were laid in the
    helpers' placeholder tint, pure black (black boards on the floor, a
    black band under the ceiling). The wear is in the floor's own colour now
  * the walls meet without grooves; the windows are sashes in the wall's
    thickness (no glints hanging in the opening), the one over the sink
    drawn up; the sink has basins; the pendant is a shade with a bulb in it;
    cords and thin rods are thick enough to be painted
  * the world outside is henderson_outside() (build_jesse_bedroom.py): the
    same back yard Jesse sees from upstairs, and Meadowlark Circle in front
    of the house: the porch, the live oak, the street and its lamps, the
    houses across, the water tower, the trees to the horizon
  * the stair's well is a papered wall with the landing's picture, not a
    dark box; the dining room has its chair rail
DRAFT 7 targets: the hall's outlets and a return-air grille; the upstairs
landing's opening into the hall Jesse's door stands on; cabinet doors ajar;
the porch build's front (henderson_porch_front) still puts its windows and
its garage elsewhere; the hood of the car in the drive in the scenes where
the text has it there."""
import math, os, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path: sys.path.insert(0, _HERE)
from build_jesse_bedroom import henderson_outside, sash_window, drape, soft_floor, square_edges, one, _hash, _noise, LEAF, GRASS as OUT_GRASS, CONCRETE as OUT_CONCRETE
# AUDIT: real kits  (tools/audit records this set through the real stage kits)
from _props.stage_kit import flat, shade, bx
from _props.furniture import make_table, make_chair
from _props.decor import make_hanging_coat   # (2026-12-21, pass 817)
from _props.detail import (make_wall_outlet, make_light_switch, make_cord_run, make_thermostat, make_threshold)
from _props import palette as P
from _props.geometry import make_blob, clear_scene, make_box, make_chamfer_box, make_cyl, make_soft_box, export_glb
from _props.structure import make_floor, make_wall, make_ceiling, make_crown_molding, make_wall_with_openings
from _props import kitchen_kit as K
# (2026-12-20) the Hendersons' range: the pack model in white enamel, not the kit's stainless
K.PACK_RANGE = {"src": "HouseAppliances/Prefabs/electricstove_01_E.tscn", "desat": 1.0, "tint": (2.4, 2.38, 2.3), "stretch": "box"}
from _props.geometry import make_lathe, make_tube, make_prism
from _props.store_fixtures import make_counter, make_counter_bullnose, make_register
from _props.shelving import make_snack_aisle, make_endcap
from _props.food_service import make_coffee_pots, make_donut_display
from _props.decor import make_wall_clock, make_floor_plant, make_faded_poster, make_calendar
from _props.safety import make_smoke_detector, make_hvac_vent, make_fluorescent_tube_fixture, make_ceiling_speaker

# 2026-09-25: the counter run and the stove stood at ROOM_D-0.45 — 0.55 m off the N wall in every kitchen from this template; ROOM_D-0.45 puts their backs on the wall face
ROOM_W = 6.5; ROOM_D = 5.5; CEIL = 2.6
# (pass 396) the SUPPER (the pot roast, the place settings, the table mug)
# is in the suppers only — vol 6 ch7 ("She sets the table for four" … "She
# sets it on the table") and ch23 ("Eileen has made a pot roast") — through
# the view henderson_kitchen_supper. It stood on the table in every chapter
# that uses this kitchen: ch3, ch14, ch20's morning coffee, ch22.
SUPPER = "__henderson_kitchen_supper"
PAL_WALL = {"wall": (0.92, 0.86, 0.74, 1.0), "baseboard": (0.42, 0.32, 0.22, 1.0)}
COL_FLOOR = (0.74, 0.58, 0.38, 1.0); COL_SEAM = (0.42, 0.30, 0.18, 1.0); COL_WOOD = (0.46, 0.34, 0.22, 1.0)
COL_ACCENT = (0.62, 0.42, 0.22, 1.0)
# the kitchen on the kit (2026-10-07): the Hendersons' oak and gold
# formica, not the Millers' white shaker
Y_BACK = ROOM_D - 0.10                 # the N wall's room face
TOP_Z = 0.94
SINK_X, RANGE_X = -ROOM_W/4.0, ROOM_W/4.0
OAK = (0.56, 0.42, 0.28, 1.0); OAK_DK = (0.42, 0.30, 0.20, 1.0)
FORMICA = (0.78, 0.66, 0.42, 1.0); FORMICA_EDGE = (0.62, 0.50, 0.30, 1.0)
BRASS = (0.70, 0.58, 0.30, 1.0); ALMOND = (0.90, 0.86, 0.76, 1.0)
# the house around the kitchen (draft 5)
W_X = -ROOM_W / 2.0                    # the shared kitchen / hall wall
DOOR_Y, DOOR_W, DOOR_H = 1.50, 1.10, 2.10   # the kitchen doorway (W wall)
HALL_X0 = -5.65                        # the hall's W wall line (hall 2.2 m clear)
HALL_CX = (HALL_X0 + W_X) / 2.0
DIN_X0, DIN_Y1 = -10.05, 4.70          # the dining room's W and N wall lines
DIN_DOOR_Y, DIN_DOOR_W = 1.80, 1.60    # hall -> dining cased opening
FWIN_X, FWIN_W, FWIN_H = 1.45, 1.50, 1.15   # the kitchen's front window
ST_X0, ST_X1, ST_Y0 = -4.30, W_X - 0.10, 2.30   # the stair up: its open side, the wall side, its foot
ST_N, ST_RISE, ST_RUN = 13, 2.70 / 13.0, 0.25
PAL_HALL = {"wall": (0.90, 0.85, 0.74, 1.0), "baseboard": (0.42, 0.32, 0.22, 1.0)}
PAL_DIN = {"wall": (0.70, 0.75, 0.66, 1.0), "baseboard": (0.90, 0.88, 0.82, 1.0)}
HALL_OAK = (0.60, 0.44, 0.27, 1.0); HALL_SEAM = (0.40, 0.28, 0.17, 1.0)
CARPET = (0.66, 0.60, 0.50, 1.0)
TRIM = (0.48, 0.36, 0.24, 1.0)
CASE = 0.08                            # a casing's bar: the rough opening is this much bigger a side

def _worn(paths, base, col=0.90, width=0.34, stains=()):
    """a floor's colour with the ways people walk in it: paler of nothing, darker where feet go, no edges"""
    def c(x, y):
        k = .975 + .05 * _noise(x * .9, y * .9, 6); d = 9.0
        for pts in paths:
            for (ax, ay), (bx_, by) in zip(pts, pts[1:]):
                L = (bx_ - ax) ** 2 + (by - ay) ** 2; t = max(0.0, min(1.0, ((x - ax) * (bx_ - ax) + (y - ay) * (by - ay)) / L)); d = min(d, math.hypot(x - ax - t * (bx_ - ax), y - ay - t * (by - ay)))
        f = max(0.0, 1.0 - (d / width) ** 2); k *= 1 - (1 - col) * f
        for sx, sy, r in stains: k *= 1 - .16 * max(0.0, 1 - math.hypot(x - sx, y - sy) / (r * (1.1 + .5 * _noise(x * 6, y * 6, 2))))
        return shade(base, k)
    return c


def build_shell():
    sq = square_edges(); sq.__enter__()
    make_floor("Floor", (0.0, ROOM_D/2.0, 0.0), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4,
               palette={"vinyl": COL_FLOOR, "seam": COL_SEAM})
    # the vinyl itself, worn door - table - sink - stove (draft 6: six black boards lay here)
    soft_floor("Floor_Vinyl", W_X + 0.10, -W_X - 0.10, 0.10, Y_BACK - 0.50, 0.10, 0.002,
               _worn([[(W_X, DOOR_Y), (-1.7, 1.75), (-1.0, 2.3)], [(-1.0, 3.2), (SINK_X, Y_BACK - 1.0), (0.0, Y_BACK - 1.25), (RANGE_X, Y_BACK - 1.0)]], COL_FLOOR,
                     stains=[(SINK_X + .1, 4.40, .24), (-W_X - 0.95, 3.0, .20)]))
    with one("Floor_Vinyl_Squares"):                               # its printed squares, a foot a side: the seams alone, a metre apart, read as giant tiles
        c = shade(COL_FLOOR, .82); x0, x1, y0, y1 = W_X + .10, -W_X - .10, .10, Y_BACK - .50
        for i in range(-9, 10):
            if i % 3: bx(f"x{i}", i / 3 - .007, i / 3 + .007, y0, y1, .001, .0035, c, chamfer=0.0)
        for i in range(-8, 8):
            y = ROOM_D / 2.0 + i / 3
            if i % 3 and y0 < y < y1: bx(f"y{i}", x0, x1, y - .007, y + .007, .001, .0035, c, chamfer=0.0)
    # the kitchen doorway (draft 5): a cased opening to the hall
    make_wall_with_openings("Wall_W", (W_X, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y',
              palette=PAL_WALL, baseboard_face_sign=+1, openings=[(DOOR_Y, (DOOR_H + CASE) / 2.0, DOOR_W + 2 * CASE, DOOR_H + CASE)])
    # the basement door's opening (2026-10-07: the wall was solid behind a
    # 2 cm dark card — the ch7 hinge opened onto plaster)
    make_wall_with_openings("Wall_E", (+ROOM_W/2.0, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y',
              palette=PAL_WALL, baseboard_face_sign=-1, openings=[(1.6, 1.025, 0.85, 2.05)])
    # the window over the sink (2026-10-07): "He stands at the kitchen
    # sink for a long minute ... Through the open window, the cicadas
    # are loud" (ch14) — the N wall was solid and the sink faced plaster
    make_wall_with_openings("Wall_N", (0.0, ROOM_D, 0), length=ROOM_W+0.4, height=CEIL, axis='X',
              palette=PAL_WALL, baseboard_face_sign=-1, openings=[(SINK_X, 1.67, 1.50, 1.06)])   # 2026-11-10: 1.50 x 1.06 (was 1.20 x 0.92)
    # the house FRONT (draft 5): one wall, the front window in it. It had
    # a 2 m open hole at x -1..1 onto the lawn with a lintel over it.
    make_wall_with_openings("Wall_S", (0.0, 0.0, 0), length=ROOM_W+0.4, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1,
                            openings=[(FWIN_X, 1.50, FWIN_W, FWIN_H)])
    make_ceiling("Ceil", (0.05, ROOM_D/2.0, CEIL), size_x=ROOM_W+0.3, size_y=ROOM_D+0.4, with_grid=False, with_stains=False)
    sq.__exit__()
    with one("Ceil_Vent"):                                         # the air register
        bx("v0", 1.90, 2.34, 3.70, 3.94, CEIL - .022, CEIL, (0.84, 0.82, 0.76, 1.0)); [bx(f"v{i+1}", 1.93, 2.31, 3.727 + i * .033, 3.746 + i * .033, CEIL - .036, CEIL - .02, (0.70, 0.68, 0.62, 1.0)) for i in range(6)]
    for nm, ax, length, wx, wy in [
            ("Crown_W", 'Y', ROOM_D, -ROOM_W/2.0+0.10, ROOM_D/2.0),
            ("Crown_E", 'Y', ROOM_D, +ROOM_W/2.0-0.10, ROOM_D/2.0),
            ("Crown_N", 'X', ROOM_W, 0.0, ROOM_D-0.10),
            ("Crown_S", 'X', ROOM_W, 0.0, +0.10)]:
        make_crown_molding(nm, wall_x=wx, wall_y=wy, length=length, axis=ax, ceil_z=CEIL, palette={"wood": COL_WOOD})

def build_counter():
    """The N run on the kitchen kit (2026-10-07): base cabinets wall to
    wall on the N wall's face, the sink under the window, a gap for the
    range, uppers either side of the window and clear of the clock.
    (It was make_counter — a store counter — and a chamfered box.)"""
    K.base_run("Counter", -ROOM_W/2.0 + 0.10, ROOM_W/2.0 - 0.10, Y_BACK, top_z=TOP_Z,
               body=OAK, top=FORMICA, edge=FORMICA_EDGE, pull=BRASS, rail=OAK_DK,
               gaps=[(SINK_X - 0.45, SINK_X + 0.45), (RANGE_X - 0.38, RANGE_X + 0.38)])
    build_sink()
    K.range_("Stove", RANGE_X, Y_BACK, TOP_Z)
    K.dishwasher("Dishwasher", SINK_X + 0.90, Y_BACK - 0.62, TOP_Z)
    for nm, a, b in (("Upper_W", -ROOM_W/2.0 + 0.10, SINK_X - 0.90),      # (2026-11-10: the uppers step back for a wider sink window)
                     ("Upper_Mid", SINK_X + 0.90, -0.30),
                     ("Upper_E", RANGE_X + 0.55, ROOM_W/2.0 - 0.10)):
        K.upper_run(nm, a, b, Y_BACK, z0=1.46, z1=2.20, body=OAK, pull=BRASS, rail=OAK_DK)
    # over the range: a short cupboard and the hood under it (draft 6: the wall there was bare plaster)
    K.upper_run("Upper_Hood", RANGE_X - 0.55, RANGE_X + 0.55, Y_BACK, z0=1.84, z1=2.20, body=OAK, pull=BRASS, rail=OAK_DK)
    with one("Range_Hood"):
        hd = ALMOND; a, b = RANGE_X - .38, RANGE_X + .38
        make_prism("h", (RANGE_X, Y_BACK, 0.0), [(0, 1.62), (-.46, 1.62), (-.46, 1.675), (-.31, 1.84), (0, 1.84)], b - a, hd, axis="X")
        bx("u", a + .04, b - .04, Y_BACK - .42, Y_BACK - .06, 1.612, 1.622, shade(hd, .62), chamfer=0.0); bx("t", a + .02, b - .02, Y_BACK - .468, Y_BACK - .458, 1.632, 1.663, shade(hd, .80), chamfer=0.0)
        [bx(f"k{q}", RANGE_X + .20 + q * .06, RANGE_X + .235 + q * .06, Y_BACK - .474, Y_BACK - .466, 1.638, 1.657, (0.20, 0.20, 0.20, 1.0), chamfer=0.0) for q in range(2)]
    K.backsplash("Splash", -ROOM_W/2.0 + 0.10, ROOM_W/2.0 - 0.10, Y_BACK, TOP_Z, 1.11, tile=ALMOND,
                 grout=(0.76, 0.72, 0.62, 1.0))
    make_box("Sink_Runner", (SINK_X, Y_BACK - 0.98, 0.006), (1.20, 0.60, 0.012), (0.42, 0.26, 0.20, 1.0))
    make_box("Sink_Runner_Band", (SINK_X, Y_BACK - 0.98, 0.0125), (1.10, 0.50, 0.004), (0.62, 0.44, 0.30, 1.0))
    # the open window over the sink: sash up, the screen in
    sash_window("Sink_Window", "N", Y_BACK, SINK_X, 1.14, 2.20, 1.50, (0.92, 0.90, 0.84, 1.0), lift=0.32, casing=0.085)
    # the kettle his mother uses and his father does not (ch20), on the
    # back left burner
    kx, ky = RANGE_X - 0.19, Y_BACK - 0.33 + 0.16
    make_lathe("Kettle", (kx, ky, TOP_Z), [(0.10, 0.0), (0.11, 0.04), (0.10, 0.12), (0.06, 0.17), (0.02, 0.18), (0.0, 0.18)],
               (0.22, 0.42, 0.40, 1.0), segments=14)
    make_tube("Kettle_Spout", [(kx + 0.09, ky, TOP_Z + 0.06), (kx + 0.15, ky, TOP_Z + 0.12), (kx + 0.18, ky, TOP_Z + 0.15)], 0.014, (0.22, 0.42, 0.40, 1.0))
    make_tube("Kettle_Handle", [(kx - 0.06, ky, TOP_Z + 0.16), (kx - 0.02, ky, TOP_Z + 0.24), (kx + 0.04, ky, TOP_Z + 0.16)], 0.010, (0.16, 0.14, 0.12, 1.0))

def build_sink():
    """The sink, in its own cabinet between the two runs: two basins with a bottom, a rim, the tap ("She's at the sink,
    drying her hands", ch3; "He stands at the kitchen sink for a long minute", ch14). It was a grey plate on the top."""
    steel, dk = (0.70, 0.72, 0.74, 1.0), (0.52, 0.54, 0.57, 1.0); a, b = SINK_X - .45, SINK_X + .45; y0 = Y_BACK - .62; yc = Y_BACK - .28; hw, hd = .40, .21
    with one("Sink_Base"):
        bx("k", a, b, y0 + .07, Y_BACK, 0, .10, (0.20, 0.20, 0.20, 1.0), chamfer=0.0); bx("f", a, b, y0, y0 + .02, .10, TOP_Z - .04, OAK, chamfer=0.0); bx("z", a, b, y0 + .02, Y_BACK, .10, .13, OAK_DK, chamfer=0.0)
        for q, x in enumerate((a + .225, b - .225)):
            bx(f"d{q}", x - .219, x + .219, y0 - .018, y0, .13, .71, OAK); bx(f"r{q}", x - .165, x + .165, y0 - .021, y0 - .018, .645, .695, OAK_DK, chamfer=0.0); bx(f"s{q}", x - .165, x + .165, y0 - .021, y0 - .018, .145, .195, OAK_DK, chamfer=0.0)
            bx(f"w{q}", x - .219, x + .219, y0 - .018, y0, .73, .88, OAK); X = x + (.165 if q == 0 else -.165); bx(f"p{q}", X - .006, X + .006, y0 - .034, y0 - .018, .49, .61, BRASS, chamfer=0.0)
    with one("Sink_Counter"):
        for q, (x0, x1, u, v) in enumerate(((a, b, y0 - .025, yc - hd), (a, b, yc + hd, Y_BACK), (a, SINK_X - hw, yc - hd, yc + hd), (SINK_X + hw, b, yc - hd, yc + hd))): bx(f"t{q}", x0, x1, u, v, TOP_Z - .04, TOP_Z, FORMICA, chamfer=0.0)
        bx("e", a, b, y0 - .028, y0 - .025, TOP_Z - .04, TOP_Z, FORMICA_EDGE, chamfer=0.0)
    with one("Sink_Rim"):
        for q, (x0, x1, u, v) in enumerate(((-hw - .022, hw + .022, -hd - .022, -hd + .010), (-hw - .022, hw + .022, hd - .010, hd + .022), (-hw - .022, -hw + .012, -hd + .010, hd - .010), (hw - .012, hw + .022, -hd + .010, hd - .010), (-.022, .022, -hd + .010, hd - .010))): bx(f"r{q}", SINK_X + x0, SINK_X + x1, yc + u, yc + v, TOP_Z - .012, TOP_Z + .007, steel, chamfer=0.0)
    for nm, x0, x1 in (("L", -hw, -.012), ("R", .012, hw)):
        with one(f"Sink_Basin_{nm}"):
            X0, X1, Y0, Y1, zb = SINK_X + x0, SINK_X + x1, yc - hd, yc + hd, TOP_Z - .20; t = .012
            bx("b", X0, X1, Y0, Y1, zb - t, zb, dk, chamfer=0.0); bx("w", X0, X0 + t, Y0, Y1, zb, TOP_Z - .010, steel, chamfer=0.0); bx("x", X1 - t, X1, Y0, Y1, zb, TOP_Z - .010, steel, chamfer=0.0); bx("y", X0 + t, X1 - t, Y0, Y0 + t, zb, TOP_Z - .010, shade(steel, .94), chamfer=0.0); bx("z", X0 + t, X1 - t, Y1 - t, Y1, zb, TOP_Z - .010, shade(steel, .94), chamfer=0.0)
            make_lathe("d", ((X0 + X1) / 2, yc, zb), [(0, 0), (.042, 0), (.042, .004), (.030, .005), (.026, .002), (0, .002)], (0.36, 0.37, 0.39, 1.0), segments=14)
    fy = Y_BACK - .05
    with one("Sink_Faucet"):
        bx("p", SINK_X - .12, SINK_X + .12, fy - .028, fy + .028, TOP_Z, TOP_Z + .016, steel); make_cyl("b", (SINK_X, fy, TOP_Z + .045), .024, .06, steel, segments=12)
        make_tube("s", [(SINK_X, fy, TOP_Z + .06), (SINK_X, fy, TOP_Z + .24), (SINK_X, fy - .03, TOP_Z + .295), (SINK_X, fy - .09, TOP_Z + .32), (SINK_X, fy - .15, TOP_Z + .300), (SINK_X, fy - .175, TOP_Z + .245)], .0135, steel, segments=10)
        for q in (-1, 1): make_cyl(f"h{q}", (SINK_X + q * .092, fy, TOP_Z + .034), .015, .04, steel, segments=10); make_tube(f"l{q}", [(SINK_X + q * .092, fy, TOP_Z + .056), (SINK_X + q * .150, fy - .03, TOP_Z + .062)], .010, steel, segments=8)


def build_table():
    tx, ty = 0.0, ROOM_D/2.0
    # DETAIL DRAFT 4 (2026-09-06): table + chairs through the furniture kit
    make_table("Table", tx, ty, w=1.20, d=0.80, h=0.76, wood=COL_WOOD)
    for ci, (cx, cy, yaw) in enumerate([(tx-0.80, ty, -1.5708), (tx+0.80, ty, 1.5708), (tx, ty-0.62, 0.0), (tx, ty+0.62, 3.1416)]):
        make_chair(f"Chair_{ci}", cx, cy, yaw=yaw, wood=COL_WOOD)

def build_clock():
    make_wall_clock("Clock", (0.0, 5.400, CEIL-0.50), frozen_hour=10, frozen_min=38, facing='-Y')

def build_fridge():
    # north of the basement door, not in front of it (2026-09-07: the
    # fridge stood square in the doorway and no lens could see the door)
    fx, fy = +ROOM_W/2.0 - 0.50, 3.0
    W_ = (0.86, 0.84, 0.80, 1.0)
    make_soft_box("Fridge_Body", (fx + .02, fy, 1.01), (0.66, 0.70, 1.96), W_, round=.07, rings=12, segments=20)
    make_box("Fridge_Body_Kick", (fx - .20, fy, .05), (0.24, 0.64, 0.10), (0.22, 0.22, 0.23, 1.0))
    for nm, z0, z1 in (("Bot", .12, 1.08), ("Top", 1.095, 1.985)):     # the fridge below, the freezer above, the dark line of the seal between
        make_soft_box(f"Fridge_Door{nm}", (fx - .335, fy, (z0 + z1) / 2), (0.055, 0.69, z1 - z0), W_, round=.10, rings=12, segments=20)
    for k, (z0, z1) in enumerate(((.62, 1.02), (1.15, 1.50))):
        make_tube(f"Fridge_Handle_{k}", [(fx - .36, fy - .27, z0), (fx - .405, fy - .27, z0 + .03), (fx - .405, fy - .27, z1 - .03), (fx - .36, fy - .27, z1)], .014, P.METAL_STEEL, segments=8)
    for mi in range(6):
        make_box(f"Magnet_{mi}", (fx-0.365, fy-0.16+mi*0.09, 1.66 + (0.0, .03, -.02, .02, -.03, .01)[mi]), (0.012, 0.06, 0.08), P.SNACK_TINTS[mi%len(P.SNACK_TINTS)])

    for k, (dy, dz, w, h, c) in enumerate(((-.10, 1.36, .13, .10, (0.56, 0.60, 0.62, 1.0)), (.06, 1.40, .10, .14, (0.64, 0.50, 0.38, 1.0)), (.21, 1.34, .13, .10, (0.42, 0.50, 0.42, 1.0)))):     # photographs under magnets
        with one(f"Magnet_Photo_{k}"): x = fx - .366; bx("p", x - .004, x + .004, fy + dy - w / 2, fy + dy + w / 2, dz - h / 2, dz + h / 2, (0.92, 0.90, 0.86, 1.0), chamfer=0.0); bx("q", x - .006, x, fy + dy - w / 2 + .008, fy + dy + w / 2 - .008, dz - h / 2 + .008, dz + h / 2 - .008, c, chamfer=0.0); bx("r", x - .007, x, fy + dy - .018, fy + dy + .018, dz - h / 2 + .008, dz + .012, shade(c, .45), chamfer=0.0); bx("m", x - .016, x, fy + dy - .012, fy + dy + .012, dz + h / 2 - .018, dz + h / 2 + .006, (0.70, 0.20, 0.16, 1.0), chamfer=0.0)

def build_dressing():
    """Counter + table + wall dressing for a working family kitchen."""
    cw_x = -ROOM_W/4.0; cw_y = ROOM_D-0.45
    make_coffee_pots("Coffee", (cw_x-1.0, cw_y+0.50, TOP_Z), pots=1)   # the kit puts a lone pot 0.5 in front of its anchor (2026-09-25)
    make_box("DishRack_Base", (cw_x+0.9, cw_y, TOP_Z+0.015), (0.34, 0.30, 0.03), P.METAL_STEEL)
    for ti in range(5):
        make_box(f"DishRack_Tine_{ti}", (cw_x+0.74+ti*0.06, cw_y, TOP_Z+0.11), (0.014, 0.24, 0.16), P.METAL_STEEL)
    # the calendar, north of the doorway (draft 5): its picture and its month, no lettering (its month was a black block)
    with one("Calendar_Body"):
        at = -ROOM_W/2.0 + 0.10; c = 3.30; bx("b", at, at + .008, c - .20, c + .20, 1.35, 1.85, (0.90, 0.87, 0.79, 1.0), chamfer=0.0); bx("p", at, at + .010, c - .18, c + .18, 1.62, 1.83, (0.56, 0.66, 0.70, 1.0), chamfer=0.0); bx("h", at, at + .012, c - .18, c + .18, 1.62, 1.70, (0.44, 0.50, 0.32, 1.0), chamfer=0.0); bx("t", at, at + .014, c - .10, c - .02, 1.67, 1.76, (0.30, 0.38, 0.26, 1.0), chamfer=0.0)
        bx("m", at, at + .011, c - .18, c + .18, 1.565, 1.60, (0.62, 0.30, 0.24, 1.0), chamfer=0.0); [bx(f"d{i}{j}", at, at + .010, c - .176 + .0505 * i, c - .176 + .0505 * i + .046, 1.375 + .037 * j, 1.375 + .037 * j + .032, (0.97, 0.95, 0.90, 1.0), chamfer=0.0) for i in range(7) for j in range(5) if (j, i) not in ((4, 0), (4, 1), (0, 5), (0, 6))]; make_cyl("n", (at + .010, c, 1.842), .009, .012, (0.40, 0.38, 0.36, 1.0), axis="X", segments=8)
    tx, ty = 0.0, ROOM_D/2.0
    # (pass 386) off the centre, where the pot roast stands now: by the
    # table's south-WEST corner, between the south and west settings. Not
    # the south-east: there it stood in the fork insert's sightline (the
    # lens looks in over that corner at the head setting)
    make_box("NapkinHolder", (tx - 0.27, ty - 0.27, 0.82), (0.14, 0.06, 0.12), (0.86, 0.84, 0.80, 1.0))
    make_cyl("Salt", (tx+0.27, ty+0.24, 0.81), 0.025, 0.10, (0.92, 0.92, 0.90, 1.0), segments=8)     # (pass 386) clear of the pot; on the top (0.76)
    make_cyl("Pepper", (tx+0.33, ty+0.24, 0.81), 0.025, 0.10, (0.28, 0.24, 0.22, 1.0), segments=8)
    make_floor_plant("Plant", (0.12, 0.52, 0.0), palette={"leaf": (0.36, 0.48, 0.30, 1.0), "pot": (0.60, 0.40, 0.26, 1.0)})

def build_ceiling_infra():
    # A night kitchen lit warm and low — dome + pendant, no tubes
    make_lathe("Ceiling_Dome", (0.0, 1.6, CEIL - 0.160), [(0, 0), (.07, .012), (.12, .045), (.155, .100), (.160, .145), (.172, .148), (.172, .160), (0, .160)], (0.96, 0.88, 0.68, 1.0), segments=20)
    make_cyl("Table_Pendant_Cord", (0.0, ROOM_D/2.0, CEIL-0.14), 0.012, 0.28, P.METAL_BLACK)
    make_lathe("Table_Pendant_Canopy", (0.0, ROOM_D/2.0, CEIL-0.035), [(0, 0), (.03, .002), (.060, .025), (.062, .035), (0, .035)], (0.60, 0.44, 0.28, 1.0), segments=16)
    make_lathe("Table_Pendant_Shade", (0.0, ROOM_D/2.0, CEIL-0.435), [(.180, 0.0), (.168, .040), (.110, .115), (.050, .150), (.030, .165), (0, .165), (0, .155), (.028, .153), (.046, .140), (.102, .107), (.158, .036), (.170, 0.0)], (0.60, 0.44, 0.28, 1.0), segments=24)
    make_blob("Table_Pendant_Bulb", (0.0, ROOM_D/2.0, CEIL-0.375), .036, (1.0, 0.95, 0.80, 1.0), noise=0, rings=7, segments=12, squash=1.2)
    make_smoke_detector("Smoke", (0.9, ROOM_D/2.0, CEIL))


def build_hero_props():
    """2026-08-03 hero-prop pass: the front kitchen window (the one
    the porch build lights from outside), THE BASEMENT DOOR (the
    ch7 hinge), the stair mouth, the oven face, the microwave, four
    place settings — the fourth, at the head, unset for eight days
    until tonight — and the coffee mugs."""
    wood = (0.48, 0.36, 0.24, 1.0)
    # Front window, S wall east of the doorway — matches the porch
    # build's lit window at x=+2.55
    # anchored on the wall's room face, built toward the room (2026-09-23: the glass was inside the wall)
    sash_window("Front_Window", "S", 0.10, FWIN_X, 1.50 - FWIN_H / 2.0, 1.50 + FWIN_H / 2.0, FWIN_W, (0.92, 0.90, 0.84, 1.0))
    # The basement door, E wall, dark stair void behind
    # the frame as a ring (it was a solid board the size of the door) and
    # the door CRACKED — 25 degrees into the kitchen, hinged at its north
    # jamb — onto a real stair going down
    from _props.structure import make_frame_ring
    from _props.geometry import make_rot_box
    import math
    make_frame_ring("Basement_Doorframe", (ROOM_W/2.0-0.04, 1.6, 1.08), (0.10, 1.00, 2.16), wood, bar=0.075)
    crack = math.radians(25.0)
    hx, hy = ROOM_W/2.0 - 0.07, 1.6 + 0.425
    dcx, dcy = hx - math.sin(crack) * 0.425, hy - math.cos(crack) * 0.425
    make_rot_box("Basement_Door", (dcx, dcy, 1.05), (0.05, 0.85, 2.05),
                 (0.52, 0.40, 0.28, 1.0), yaw=-crack)
    # two sunk panels on its kitchen face (draft 5: one flat slab of the
    # darkest brown in the room read as a black card in every low mood)
    nx_, ny_ = -math.cos(crack), math.sin(crack)
    for pn, pz, ph in (("Upper", 1.50, 0.86), ("Lower", 0.54, 0.76)):
        make_rot_box(f"Basement_Door_Panel_{pn}", (dcx + nx_ * 0.027, dcy + ny_ * 0.027, pz), (0.006, 0.60, ph),
                     (0.43, 0.32, 0.22, 1.0), yaw=-crack)
    make_cyl("Basement_Door_Knob", (hx - math.sin(crack) * 0.80 - 0.04, hy - math.cos(crack) * 0.80, 1.00), 0.03, 0.05,
             (0.70, 0.58, 0.30, 1.0), axis='X', segments=8)
    # THE STAIR DOWN: a landing, nine steps falling east into the dark,
    # the well's walls and ceiling, a dark end wall where the light gives out
    well = (0.30, 0.27, 0.24, 1.0); tread = (0.36, 0.28, 0.20, 1.0)
    wx0, wy0, wy1 = ROOM_W/2.0 + 0.10, 1.12, 2.08
    make_box("Basement_Landing", (wx0 + 0.25, 1.6, -0.03), (0.50, wy1 - wy0, 0.06), tread)
    for i in range(9):
        z = -0.19 * (i + 1)
        make_box(f"Basement_Step_{i}", (wx0 + 0.50 + 0.25 * (i + 0.5), 1.6, z - 0.03), (0.25, wy1 - wy0, 0.06), tread)
        make_box(f"Basement_Riser_{i}", (wx0 + 0.50 + 0.25 * i + 0.005, 1.6, z + 0.095), (0.01, wy1 - wy0, 0.19), well)
    span = 0.50 + 0.25 * 9
    for nm, y in (("S", wy0 - 0.05), ("N", wy1 + 0.05)):
        make_box(f"Basement_Well_{nm}", (wx0 + span / 2.0, y, (CEIL - 1.9) / 2.0), (span, 0.10, CEIL + 1.9), well)
    make_box("Basement_Well_Ceiling", (wx0 + span / 2.0, 1.6, 2.15), (span, wy1 - wy0, 0.10), well)
    make_box("Basement_Well_End", (wx0 + span + 0.05, 1.6, (CEIL - 1.9) / 2.0), (0.10, wy1 - wy0 + 0.20, CEIL + 1.9), (0.20, 0.18, 0.16, 1.0))
    make_box("Basement_Well_Floor", (wx0 + span - 0.20, 1.6, -1.90), (0.50, wy1 - wy0, 0.06), (0.24, 0.22, 0.20, 1.0))
    # the bare bulb on its long cord near the well's foot, lit low — what
    # little light comes up the stairs past the cracked door (ch7: "His
    # eyes adjust to the kitchen light")
    bx_ = wx0 + span - 0.35
    make_cyl("Basement_Bulb_Cord", (bx_, 1.6, (2.10 + 0.36) / 2.0), 0.012, 2.10 - 0.36, (0.10, 0.10, 0.10, 1.0), segments=4)
    make_cyl("Basement_Bulb_Socket", (bx_, 1.6, 0.34), 0.02, 0.05, (0.20, 0.18, 0.16, 1.0), segments=8)
    make_cyl("Basement_Bulb", (bx_, 1.6, 0.28), 0.035, 0.08, (1.0, 0.90, 0.66, 1.0), segments=8)
    with one("Basement_Handrail_Brackets"): [bx(f"b{i}", x - .015, x + .015, wy1 - .075, wy1, z - .035, z - .005, wood, chamfer=0.0) for i, (x, z) in enumerate(((wx0 + .60, .875 - .10), (wx0 + 1.60, .875 - .855), (wx0 + 2.40, .875 - 1.46)))]
    make_tube("Basement_Handrail", [(wx0 + 0.45, wy1 - 0.06, 0.88), (wx0 + span - 0.10, wy1 - 0.06, 0.88 - 1.71)], 0.02, wood)
    # (the stair up is the hall's now, draft 5 — three treads stood here
    # under the front window)
    # (the oven face is the kit range's own now, 2026-10-07)
    # Microwave, counter east end
    make_soft_box("Microwave", (0.15, Y_BACK-0.29, TOP_Z+0.155), (0.50, 0.36, 0.28), (0.30, 0.30, 0.32, 1.0), round=.10, rings=10, segments=18)
    with one("Microwave_Front"):
        y = Y_BACK - .470; bx("d", -.090, .275, y - .014, y + .010, TOP_Z + .030, TOP_Z + .282, (0.34, 0.34, 0.36, 1.0)); bx("w", -.055, .240, y - .018, y - .010, TOP_Z + .065, TOP_Z + .247, (0.12, 0.12, 0.14, 1.0), chamfer=0.0); bx("p", .285, .392, y - .010, y + .010, TOP_Z + .030, TOP_Z + .282, (0.22, 0.22, 0.24, 1.0)); bx("s", .300, .378, y - .014, y - .008, TOP_Z + .225, TOP_Z + .260, (0.16, 0.26, 0.24, 1.0), chamfer=0.0)
        [bx(f"b{i}{j}", .302 + .027 * i, .322 + .027 * i, y - .015, y - .008, TOP_Z + .055 + .038 * j, TOP_Z + .080 + .038 * j, (0.62, 0.62, 0.60, 1.0), chamfer=0.0) for i in range(3) for j in range(4)]; make_tube("h", [(.262, y - .012, TOP_Z + .06), (.262, y - .036, TOP_Z + .075), (.262, y - .036, TOP_Z + .237), (.262, y - .012, TOP_Z + .252)], .010, (0.62, 0.63, 0.65, 1.0), segments=8)
        [make_cyl(f"f{q}{u}", (.15 + q * .2, Y_BACK - .29 + u * .13, TOP_Z + .008), .018, .018, (0.14, 0.14, 0.15, 1.0), segments=8) for q in (-1, 1) for u in (-1, 1)]
    # ── THE POT ROAST · the chapter's hero object ──────────────
    # (2026-08-12, shot_marker_audit --props) [shot:insert pot_roast]
    # fires 3x in a MODEL CHAPTER — "Eileen has made a pot roast…
    # the pot roast Eileen has been making on Sunday nights since he
    # was three. She has not made it since April." It was never
    # modeled; the insert framed bare table.
    # It sits at the table's head, still in the enameled dutch oven
    # it was cooked in, lid off and leaning against its own base —
    # which is what "she made it tonight" looks like from the door.
    # (pass 386) in the MIDDLE of the table. At +0.22 its trivet lay on the
    # north place setting: the plate and the fork were inside it
    # (buried_flat_audit). The lid leans against it on the north-west.
    tx0, ty0 = 0.0, ROOM_D/2.0
    enamel = (0.62, 0.16, 0.14, 1.0)      # the old red enamel
    enamel_dk = (0.46, 0.11, 0.10, 1.0)
    cream = (0.90, 0.88, 0.82, 1.0)       # the chipped interior
    roast = (0.42, 0.24, 0.16, 1.0)
    gravy = (0.34, 0.20, 0.12, 1.0)
    carrot = (0.78, 0.42, 0.16, 1.0)
    tater = (0.80, 0.72, 0.52, 1.0)
    # Dutch oven: body, a proud rolled rim, two lug handles
    make_cyl("PotRoast_Pot" + SUPPER, (tx0, ty0, 0.855),
             0.155, 0.19, enamel, segments=16)
    # (pass 386) a RING: as a disc it lidded the pot — the gravy and the
    # vegetables lay under it
    from _props.geometry import make_lathe as _ring
    _ring("PotRoast_Pot_Rim" + SUPPER, (tx0, ty0, 0.937),
          [(0.146, 0.0), (0.166, 0.0), (0.166, 0.022), (0.146, 0.022)], enamel_dk, segments=20)
    make_cyl("PotRoast_Pot_Inner" + SUPPER, (tx0, ty0, 0.944),
             0.140, 0.010, cream, segments=16)
    for sgn in (-1, 1):
        make_box(("PotRoast_Lug_%d" % sgn) + SUPPER,
                 (tx0 + sgn * 0.175, ty0, 0.930),
                 (0.055, 0.085, 0.030), enamel_dk)
    # The roast itself, proud of the rim, with vegetables around it
    make_blob("PotRoast_Meat" + SUPPER, (tx0, ty0, 0.975), 0.105,
              roast, noise=0.16, seed=5, squash=0.62)
    make_cyl("PotRoast_Gravy" + SUPPER, (tx0, ty0, 0.950),
             0.132, 0.012, gravy, segments=14)
    for vi, (vx, vy) in enumerate(((-0.085, 0.055), (0.080, 0.040),
                                   (-0.050, -0.075), (0.065, -0.065))):
        col = carrot if vi % 2 == 0 else tater
        make_blob(("PotRoast_Veg_%d" % vi) + SUPPER,
                  (tx0 + vx, ty0 + vy, 0.962), 0.036,
                  col, noise=0.20, seed=11 + vi, squash=0.80)
    # The lid, OFF — leaning against the pot, which is the detail
    # that says it was served just now.
    make_cyl("PotRoast_Lid" + SUPPER, (tx0 - 0.235, ty0 + 0.20, 0.815),
             0.150, 0.030, enamel, segments=16)
    make_cyl("PotRoast_Lid_Knob" + SUPPER, (tx0 - 0.235, ty0 + 0.20, 0.845),
             0.024, 0.030, enamel_dk, segments=8)
    # A trivet under the pot — nobody puts a hot dutch oven on oak
    make_box("PotRoast_Trivet" + SUPPER, (tx0, ty0, 0.768),
             (0.36, 0.36, 0.016), (0.36, 0.28, 0.20, 1.0))

    # Four place settings — the head setting is the shot
    tx, ty = 0.0, ROOM_D/2.0
    # (pass 387) each fork lies to its OWN diner's left, pointing up the
    # table, and on the top (0.76): all four lay 15 cm west of their plate
    # whichever way the seat faced (the head's between its plate and the
    # pot, the west seat's on the table's edge), 8 mm in the air
    for si, (dx, dy) in enumerate(((-0.45, 0.0), (0.0, -0.32), (0.0, 0.32), (0.45, 0.0))):
        make_cyl(f"Setting_{si}_Plate" + SUPPER, (tx+dx, ty+dy, 0.7665), 0.11, 0.012, (0.90, 0.88, 0.84, 1.0), segments=12)
        if dx:      # the end seats face along x: the fork lies along x, on the diner's left
            fx, fy = dx, dy + (0.15 if dx < 0 else -0.15)
        else:       # the side seats face along y
            fx, fy = (-0.15 if dy < 0 else 0.15), dy
        # a FORK, not a bar: handle, shoulder and four tines pointing up the
        # table (it is the subject of ch7's close-up)
        steel = (0.80, 0.82, 0.84, 1.0)
        ux, uy = ((1.0 if dx < 0 else -1.0), 0.0) if dx else (0.0, (1.0 if dy < 0 else -1.0))   # toward the table's middle
        def _fk(nm, along, across, ln, wd, th=0.004):
            cx, cy = tx + fx + ux * along - uy * across, ty + fy + uy * along + ux * across
            sz = (ln, wd, th) if ux else (wd, ln, th)
            make_box(nm, (cx, cy, 0.7625), sz, steel)
        _fk(f"Setting_{si}_Fork" + SUPPER, -0.022, 0.0, 0.076, 0.010)              # the handle
        _fk(f"Setting_{si}_Fork_Head" + SUPPER, 0.025, 0.0, 0.018, 0.024)
        for k in range(4):
            _fk(f"Setting_{si}_Fork_Tine_{k}" + SUPPER, 0.047, -0.0105 + k * 0.007, 0.028, 0.0034)
    # Coffee mugs by the pot: three poured, one never drunk
    # (pass 387) the table's mug stood ON the head setting's fork and plate
    # rim, 1.5 cm into the top: above the plate on the diner's right now
    for mi, (mx, my) in enumerate(((-2.98, Y_BACK-0.20), (-2.36, Y_BACK-0.45), (0.36, ty+0.16))):   # on the counter, which is on the wall now (2026-09-25)
        make_cyl(f"Mug_{mi}" + ("" if mi < 2 else SUPPER), (mx, my, TOP_Z+0.045 if mi < 2 else 0.8055), 0.04, 0.09,
                 [(0.72, 0.30, 0.22, 1.0), (0.30, 0.40, 0.52, 1.0), (0.86, 0.82, 0.74, 1.0)][mi], segments=10)


def build_hero_props_2026_09():
    """HERO PROPS FOR THE BLIND CUES (shot_marker_audit, 2026-09-01).

    Seven distinct cues; pot (the pot roast), coffee (the pots on
    the counter) and door (the basement door) already have
    geometry — markers only. Built, on a table that is already
    set for four:

    - THE CONTACT PRINTS ("a small set of black-and-white
      photographs — the contact prints from this week's
      photography class"): a strip of six frames at the
      north-west corner.
    - THE LYRIC SHEET ("Jim has, on the table in front of him, a
      sheet of paper. Jesse ... recognizes the sheet of paper."):
      at the north-east corner beside the pot-roast lid.
    - (pass 597: the notebook and the Telecaster built here are gone —
      their cues play in jesse_bedroom.)
    """
    T = 0.76
    # ── THE CONTACT PRINTS · table NW corner ──
    # (pass 581) ch20_prints' table / ch22_foxhole's table: each sheet is its own night's
    make_box("Contact_Prints_Sheet__henderson_kitchen_prints", (-0.42, 3.05, T + 0.001), (0.20, 0.13, 0.002),
             (0.90, 0.88, 0.84, 1.0))
    for fi2 in range(6):
        make_box(f"Contact_Print_{fi2}__henderson_kitchen_prints", (-0.49 + (fi2 % 3) * 0.062, 3.02 + (fi2 // 3) * 0.06, T + 0.0025),
                 (0.050, 0.045, 0.001), (0.22, 0.22, 0.24, 1.0))
    # ── THE LYRIC SHEET · table NE corner ──
    make_box("Lyric_Sheet__henderson_kitchen_lyrics", (0.47, 3.05, T + 0.001), (0.15, 0.20, 0.002),
             (0.94, 0.93, 0.88, 1.0))
    make_box("Lyric_Sheet_Lines__henderson_kitchen_lyrics", (0.47, 3.08, T + 0.0025), (0.10, 0.10, 0.001),
             (0.40, 0.40, 0.44, 1.0))
    # ── (pass 597) 1:15 AM, vol6 ch22_sunday n6: "Jesse is at the kitchen table eating
    # enchiladas his mother heated for him before going up to bed" — his place, the
    # south side; view henderson_kitchen_night_late ──
    LP = "__henderson_kitchen_night_late"
    make_cyl("Late_Plate" + LP, (0.0, 2.52, T + 0.008), 0.115, 0.016, (0.93, 0.91, 0.86, 1.0), segments=16)
    for k in range(2):
        make_cyl(f"Late_Plate_Enchilada_{k}" + LP, (-0.01, 2.54 - k * 0.04, T + 0.033), 0.017, 0.12, (0.66, 0.22, 0.14, 1.0), axis='X', segments=8)
        make_box(f"Late_Plate_Enchilada_{k}_Cheese" + LP, (-0.01, 2.54 - k * 0.04, T + 0.051), (0.085, 0.016, 0.004), (0.97, 0.88, 0.56, 1.0))
    make_box("Late_Plate_Fork" + LP, (0.15, 2.52, T + 0.003), (0.02, 0.18, 0.004), (0.74, 0.75, 0.76, 1.0))
    make_cyl("Late_Plate_Glass" + LP, (0.22, 2.68, T + 0.055), 0.032, 0.11, (0.80, 0.88, 0.92, 0.35), segments=12)
    # (pass 597) NO notebook on this table and NO Telecaster by the doorway. Both were
    # built (2026-09-01) for `insert notebook` / `insert guitar`, cues that have only
    # ever played in his bedroom — "his Telecaster — the one in his bedroom" (ch14_
    # live_oak n108), "the small spiral notebook ... on Jesse's nightstand" (ch20_
    # prints n145) — and no kitchen line names either. They stood in every kitchen
    # scene; their two frames here were orphans.


def build_detail_2026_10():
    """DETAIL PASSES D2–D4 (pass 77, 2026-10-11 — lore/_SET_DETAIL_PLAYBOOK.md).
    D2: the traffic ribbon front door → table → sink, the stain at the sink's
    foot and the fridge's, the counter's kick scuff, the ceiling-shadow bands.
    D3: outlets over the counter (two), by the fridge and on the west wall,
    the switch by the front door, the thermostat, the fridge's cord. D4: the
    dish towel over the oven handle, a coffee ring on the table, the mail
    stacked off-square on the counter's end, a chair pushed back. The views
    past both windows were D5 already (make_view S/N). Draft N+1: the
    coffee maker's cord (the kit's anchor is a function local); a cabinet
    door ajar once the kitchen kit names its doors; the phone on the wall
    the Hendersons must have."""
    W = ROOM_W / 2.0
    # ── D2 ── (draft 6: the wear and the stains are in Floor_Vinyl's colour; the scuff and the ceiling's shadow
    # were black plates over the cabinets' kick and the top of two walls)
    # ── D3 ──
    make_wall_outlet("Outlet_Counter_W", (-0.60, ROOM_D), axis='X', face_sign=-1, z=1.10)
    make_wall_outlet("Outlet_Counter_E", (2.40, ROOM_D), axis='X', face_sign=-1, z=1.10)
    make_wall_outlet("Outlet_Fridge", (W, 3.60), axis='Y', face_sign=-1, z=0.30)
    make_wall_outlet("Outlet_W", (-W, 0.45), axis='Y', face_sign=1, z=0.30)
    make_light_switch("Switch_Door", (-W, DOOR_Y + DOOR_W / 2.0 + 0.22), axis='Y', face_sign=1, z=1.20)   # by the kitchen doorway
    make_thermostat("Thermostat", (-W, 2.75), axis='Y', face_sign=1, z=1.45)
    make_cord_run("Cord_Fridge", (W - 0.50 + 0.34, 3.32, 0.22), (W - 0.10, 3.60, 0.30), sag=0.04, radius=0.012)
    # ── D4 ──
    make_box("Oven_Towel", (RANGE_X, Y_BACK - 0.60 - 0.012, 0.76), (0.30, 0.02, 0.30), (0.56, 0.62, 0.70, 1.0))
    make_cyl("Table_Coffee_Ring", (0.22, 2.50, 0.7615), 0.045, 0.002, (0.48, 0.36, 0.22, 1.0), segments=12)   # (pass 387) clear of the head setting's fork
    for mi, (dx, dy, dz) in enumerate(((0.0, 0.0, 0.0), (0.03, -0.02, 0.004), (-0.02, 0.03, 0.008))):
        make_box(f"Mail_{mi}", (2.55 + dx, Y_BACK - 0.40 + dy, TOP_Z + 0.003 + dz), (0.24, 0.11, 0.004), ((0.92, 0.92, 0.88, 1.0), (0.86, 0.84, 0.78, 1.0), (0.94, 0.90, 0.80, 1.0))[mi])
    make_chair("Chair_Pushed", 1.35, 1.55, yaw=2.35, wood=COL_WOOD)


def _base(name, axis, line, a0, a1, sign, col):
    """A baseboard on a wall face the wall helper did not give one (the
    far side of a shared wall): 1.2 cm proud, like make_wall's."""
    off = sign * (0.10 + 0.006)
    if axis == 'Y':
        make_box(name, (line + off, (a0 + a1) / 2.0, 0.06), (0.012, a1 - a0, 0.12), col)
    else:
        make_box(name, ((a0 + a1) / 2.0, line + off, 0.06), (a1 - a0, 0.012, 0.12), col)


def _cased(prefix, axis, line, centre, width, height, col, depth=0.24, bar=CASE):
    """A cased opening. `width` x `height` is the CLEAR opening; the wall
    is cut `bar` bigger a side and the jambs and head line the cut, 2 cm
    proud of both faces."""
    for nm, c in (("A", centre - width / 2.0 - bar / 2.0), ("B", centre + width / 2.0 + bar / 2.0)):
        if axis == 'Y':
            make_box(f"{prefix}_Jamb_{nm}", (line, c, height / 2.0), (depth, bar, height), col)
        else:
            make_box(f"{prefix}_Jamb_{nm}", (c, line, height / 2.0), (bar, depth, height), col)
    if axis == 'Y':
        make_box(f"{prefix}_Head", (line, centre, height + bar / 2.0), (depth, width + 2 * bar, bar), col)
    else:
        make_box(f"{prefix}_Head", (centre, line, height + bar / 2.0), (width + 2 * bar, depth, bar), col)


def build_hall_2026_11():
    """THE FRONT HALL (draft 5). West of the kitchen, 2.2 m clear, the
    house's depth: the front door in the S wall, the kitchen doorway in
    its E wall, the dining room's opening across from it, the stair up
    along the shared wall ("He goes upstairs to shower. He comes down at
    six-twenty", ch7; "Eileen and Jim climb the stairs together", ch23),
    a back door at its N end."""
    hw = W_X - HALL_X0
    sq = square_edges(); sq.__enter__()
    make_floor("Hall_Floor", (HALL_CX - 0.15, ROOM_D / 2.0, 0.0), size_x=hw - 0.10, size_y=ROOM_D + 0.4,
               palette={"vinyl": HALL_OAK, "seam": HALL_SEAM}, style="plank", plank_axis='Y')
    make_wall_with_openings("Hall_Wall_W", (HALL_X0, ROOM_D / 2.0, 0), length=ROOM_D + 0.4, height=CEIL, axis='Y',
              palette=PAL_HALL, baseboard_face_sign=+1, openings=[(DIN_DOOR_Y, (DOOR_H + CASE) / 2.0, DIN_DOOR_W + 2 * CASE, DOOR_H + CASE)])
    fdx = HALL_CX
    make_wall_with_openings("Hall_Wall_S", (HALL_CX, 0.0, 0), length=hw - 0.20, height=CEIL, axis='X',
              palette=PAL_HALL, baseboard_face_sign=+1, openings=[(fdx, (2.08 + 0.06) / 2.0, 0.95 + 0.12, 2.08 + 0.06)])
    bdx = (HALL_X0 + 0.10 + ST_X0) / 2.0
    make_wall_with_openings("Hall_Wall_N", (HALL_CX, ROOM_D, 0), length=hw - 0.20, height=CEIL, axis='X',
              palette=PAL_HALL, baseboard_face_sign=-1, openings=[(bdx, (2.04 + 0.06) / 2.0, 0.80 + 0.12, 2.04 + 0.06)])
    soft_floor("Hall_Floor_Wear", HALL_X0 + 0.10, W_X - 0.10, 0.10, ROOM_D - 0.10, 0.15, 0.002, _worn([[(fdx, 0.3), (HALL_CX, 1.3), (W_X, DOOR_Y)], [(HALL_CX, 1.3), ((ST_X0 + ST_X1) / 2.0 - .3, 2.2)], [(HALL_CX, 1.4), (bdx, 5.2)]], HALL_OAK, col=0.88))
    # the hall side of the shared wall, south of the doorway
    _base("Hall_Base_E", 'Y', W_X, 0.10, DOOR_Y - DOOR_W / 2.0 - CASE, -1, PAL_HALL["baseboard"])
    # ceiling, with the stair's well left open
    well_y0 = ST_Y0 + 2 * ST_RUN
    make_ceiling("Hall_Ceil_S", (HALL_CX, (well_y0 - 0.2) / 2.0, CEIL), size_x=hw - 0.20, size_y=well_y0 + 0.2, with_grid=False, with_stains=False)
    make_ceiling("Hall_Ceil_N", ((HALL_X0 + ST_X0 - 0.10) / 2.0, (well_y0 + ROOM_D + 0.2) / 2.0, CEIL),
                 size_x=ST_X0 - 0.10 - HALL_X0, size_y=ROOM_D + 0.2 - well_y0, with_grid=False, with_stains=False)
    sq.__exit__()
    # the well above: the hall's paper going up into less light, a picture on the landing's wall (draft 6: a dark box)
    dark = (0.66, 0.61, 0.52, 1.0)
    wz = CEIL + 0.10 + 1.30
    make_box("Hall_Well_S", ((ST_X0 - 0.10 + W_X) / 2.0, well_y0 - 0.05, wz), (W_X - ST_X0 + 0.10, 0.10, 2.60), dark)
    make_box("Hall_Well_W", (ST_X0 - 0.15, (well_y0 + ROOM_D) / 2.0, wz), (0.10, ROOM_D - well_y0, 2.60), dark)
    make_box("Hall_Well_E", (W_X, (well_y0 + ROOM_D) / 2.0, wz - 0.05), (0.20, ROOM_D - well_y0 + 0.2, 2.70), dark, chamfer=0.0)
    make_box("Hall_Well_N", ((ST_X0 - 0.10 + W_X) / 2.0, ROOM_D, wz - 0.05), (W_X - ST_X0 + 0.30, 0.20, 2.70), dark, chamfer=0.0)
    make_box("Hall_Well_Cap", ((ST_X0 - 0.10 + W_X) / 2.0, (well_y0 + ROOM_D) / 2.0, CEIL + 2.75), (W_X - ST_X0 + 0.30, ROOM_D - well_y0 + 0.3, 0.10), (0.62, 0.60, 0.55, 1.0))
    with one("Hall_Well_Trim"):
        z = CEIL + 0.10; bx("a", ST_X0 - .10, W_X - .10, ROOM_D - .115, ROOM_D - .10, z, z + .12, PAL_HALL["baseboard"], chamfer=0.0); x0, x1 = ST_X0 + .28, W_X - .38; y = ROOM_D - .10
        bx("p", x0, x1, y - .014, y, 4.05, 4.50, (0.60, 0.66, 0.64, 1.0), chamfer=0.0); bx("q", x0, x1, y - .018, y, 4.05, 4.22, (0.42, 0.46, 0.30, 1.0), chamfer=0.0)
        for i, (a, b, c, d) in enumerate(((x0 - .04, x0, 4.01, 4.54), (x1, x1 + .04, 4.01, 4.54), (x0, x1, 4.01, 4.05), (x0, x1, 4.50, 4.54))): bx(f"f{i}", a, b, y - .032, y, c, d, TRIM)
    # THE STAIR UP: thirteen risers, oak treads on painted risers, solid
    # under (the closet's wall), a newel, a rail and a baluster a tread
    sx = (ST_X0 + ST_X1) / 2.0; sw = ST_X1 - ST_X0
    riser = (0.90, 0.87, 0.80, 1.0)
    for i in range(ST_N - 1):
        h = (i + 1) * ST_RISE
        y = ST_Y0 + (i + 0.5) * ST_RUN
        make_box(f"Hall_Stair_Step_{i}", (sx, y, (h - 0.03) / 2.0), (sw, ST_RUN, h - 0.03), riser)
        make_box(f"Hall_Stair_Tread_{i}", (sx, y - 0.012, h - 0.015), (sw, ST_RUN + 0.024, 0.03), HALL_OAK)
        make_box(f"Hall_Stair_Baluster_{i}", (ST_X0 + 0.03, y, h + 0.483), (0.03, 0.03, 0.966), riser)
    top_y = ST_Y0 + (ST_N - 1) * ST_RUN
    make_box("Hall_Stair_Landing", (sx, (top_y + ROOM_D - 0.10) / 2.0, 2.70 / 2.0), (sw, ROOM_D - 0.10 - top_y, 2.70), riser)
    make_box("Hall_Stair_Landing_Top", (sx, (top_y + ROOM_D - 0.10) / 2.0 - 0.012, 2.70 - 0.015), (sw, ROOM_D - 0.10 - top_y + 0.024, 0.03), HALL_OAK)
    make_box("Hall_Stair_Newel", (ST_X0 + 0.03, ST_Y0 - 0.06, 0.58), (0.10, 0.10, 1.16), TRIM)
    make_box("Hall_Stair_Newel_Cap", (ST_X0 + 0.03, ST_Y0 - 0.06, 1.18), (0.13, 0.13, 0.04), TRIM)
    slope = ST_RISE / ST_RUN
    make_tube("Hall_Stair_Rail", [(ST_X0 + 0.03, ST_Y0 - 0.06, 1.02), (ST_X0 + 0.03, top_y, 1.02 + (top_y - ST_Y0 + 0.06) * slope)], 0.025, TRIM)
    # the kitchen doorway's casing and its threshold, vinyl to oak
    _cased("Kitchen_Doorway", 'Y', W_X, DOOR_Y, DOOR_W, DOOR_H, TRIM)
    make_threshold("Kitchen_Doorway_Threshold", (W_X - 0.20, DOOR_Y, 0.0), width=DOOR_W, axis='Y')
    _cased("Dining_Opening", 'Y', HALL_X0, DIN_DOOR_Y, DIN_DOOR_W, DOOR_H, TRIM)
    make_threshold("Dining_Opening_Threshold", (HALL_X0 - 0.10, DIN_DOOR_Y, 0.0), width=DIN_DOOR_W, axis='Y')
    # THE FRONT DOOR ("He opens the front door quietly", ch22): six panels,
    # shut, its knob and deadbolt on the stair side
    door = (0.36, 0.22, 0.16, 1.0); door_dk = (0.28, 0.17, 0.12, 1.0)
    _cased("Front_Entry", 'X', 0.0, fdx, 0.95, 2.08, TRIM, bar=0.06)
    make_box("Front_Door", (fdx, 0.02, 1.04), (0.94, 0.05, 2.07), door)
    for pi, (px, pz, pw, ph) in enumerate(((-0.22, 1.62, 0.30, 0.56), (0.22, 1.62, 0.30, 0.56), (-0.22, 0.98, 0.30, 0.50),
                                           (0.22, 0.98, 0.30, 0.50), (-0.22, 0.38, 0.30, 0.46), (0.22, 0.38, 0.30, 0.46))):
        make_box(f"Front_Door_Panel_{pi}", (fdx + px, 0.048, pz), (pw, 0.008, ph), door_dk)
    make_cyl("Front_Door_Knob", (fdx + 0.38, 0.085, 1.00), 0.032, 0.07, BRASS, axis='Y', segments=10)
    make_cyl("Front_Door_Deadbolt", (fdx + 0.38, 0.060, 1.16), 0.026, 0.03, BRASS, axis='Y', segments=10)
    make_box("Hall_Mat", (fdx, 0.62, 0.006), (0.86, 0.56, 0.012), (0.30, 0.26, 0.22, 1.0))
    # the back door at the hall's N end, shut
    make_box("Hall_Back_Door", (bdx, ROOM_D - 0.02, 1.02), (0.79, 0.05, 2.03), (0.90, 0.87, 0.80, 1.0))
    _cased("Hall_Back_Entry", 'X', ROOM_D, bdx, 0.80, 2.04, TRIM, bar=0.06)
    make_cyl("Hall_Back_Door_Knob", (bdx - 0.30, ROOM_D - 0.08, 1.00), 0.03, 0.06, BRASS, axis='Y', segments=10)
    # hooks by the door: what a family hangs up coming in
    hy = 0.50
    make_box("Hall_Hook_Rail", (HALL_X0 + 0.115, hy, 1.62), (0.03, 0.70, 0.09), TRIM)
    for hi in range(4):
        make_cyl(f"Hall_Hook_{hi}", (HALL_X0 + 0.15, hy - 0.27 + hi * 0.18, 1.60), 0.012, 0.06, BRASS, axis='X', segments=6)
    # (pass 817) hung, not a slab: a flat dark board on a wall reads as a window
    make_hanging_coat("Hall_Coat_0", (HALL_X0 + 0.16, hy - 0.09, 1.60), (1.0, 0.0), (0.26, 0.32, 0.40, 1.0), length=0.74, width=0.34, seed=6)
    make_hanging_coat("Hall_Coat_1", (HALL_X0 + 0.16, hy + 0.27, 1.60), (1.0, 0.0), (0.52, 0.44, 0.30, 1.0), length=0.62, width=0.30,
                      depth=0.11, hood=True, seed=7)
    make_lathe("Hall_Ceiling_Dome", (HALL_CX, 1.40, CEIL - 0.130), [(0, 0), (.06, .010), (.11, .040), (.142, .085), (.146, .118), (.158, .120), (.158, .130), (0, .130)], (0.96, 0.90, 0.72, 1.0), segments=20)
    make_light_switch("Hall_Switch", (fdx + 0.80, 0.0), axis='X', face_sign=1, z=1.20)


def build_dining_2026_11():
    """THE DINING ROOM (draft 5): "We don't dine in the dining room. We
    dine here. The dining room has been, for fourteen years, the room
    where the small table that holds the lamp lives" (ch23). Carpet, a
    chandelier hung where a table would stand and nothing under it, the
    front window, and the small table with the lamp against the far
    wall — on the line of sight from the kitchen, through the doorway
    and across the hall. (The piano comes later than any scene here.)"""
    cx = (DIN_X0 + HALL_X0) / 2.0; w = HALL_X0 - DIN_X0
    make_box("Dining_Floor_Slab", (cx - 0.05, DIN_Y1 / 2.0, -0.05), (w - 0.10, DIN_Y1 + 0.4, 0.10), CARPET)
    lane = lambda x, y: shade(CARPET, (1.015 if int((x + 20.0) / 0.36) % 2 else .975) + .03 * _noise(x, y, 8))      # fourteen years of nobody: the vacuum's lanes
    soft_floor("Dining_Carpet", DIN_X0 + 0.10, HALL_X0 - 0.10, 0.10, DIN_Y1 - 0.10, 0.18, 0.001, lane)
    sq = square_edges(); sq.__enter__()
    make_wall("Dining_Wall_W", (DIN_X0, DIN_Y1 / 2.0, 0), length=DIN_Y1 + 0.4, height=CEIL, axis='Y', palette=PAL_DIN, baseboard_face_sign=+1)
    make_wall("Dining_Wall_N", (cx, DIN_Y1, 0), length=w - 0.20, height=CEIL, axis='X', palette=PAL_DIN, baseboard_face_sign=-1)
    dwx = cx - 0.10
    make_wall_with_openings("Dining_Wall_S", (cx, 0.0, 0), length=w - 0.20, height=CEIL, axis='X', palette=PAL_DIN, baseboard_face_sign=+1,
                            openings=[(dwx, 1.45, 1.80, 1.30)])
    # the dining room's face of the hall wall: its paint and its baseboard
    for nm, a0, a1 in (("S", 0.10, DIN_DOOR_Y - DIN_DOOR_W / 2.0 - CASE), ("N", DIN_DOOR_Y + DIN_DOOR_W / 2.0 + CASE, DIN_Y1 - 0.10)):
        make_box(f"Dining_Wall_E_Face_{nm}", (HALL_X0 - 0.104, (a0 + a1) / 2.0, CEIL / 2.0), (0.008, a1 - a0, CEIL), PAL_DIN["wall"])
        _base(f"Dining_Base_E_{nm}", 'Y', HALL_X0 - 0.008, a0, a1, -1, PAL_DIN["baseboard"])
    make_box("Dining_Wall_E_Face_Head", (HALL_X0 - 0.104, DIN_DOOR_Y, (DOOR_H + CASE + CEIL) / 2.0), (0.008, DIN_DOOR_W + 2 * CASE, CEIL - DOOR_H - CASE), PAL_DIN["wall"])
    make_ceiling("Dining_Ceil", (cx, DIN_Y1 / 2.0, CEIL), size_x=w + 0.2, size_y=DIN_Y1 + 0.4, with_grid=False, with_stains=False)
    sq.__exit__()
    sash_window("Dining_Window", "S", 0.10, dwx, 0.80, 2.10, 1.80, (0.90, 0.88, 0.82, 1.0))
    cc = (0.78, 0.72, 0.60, 1.0); zt = 2.28
    for nm, u0, u1, k in (("-1", dwx - 1.20, dwx - .62, -1), ("+1", dwx + .62, dwx + 1.20, 1)):
        with one(f"Dining_Curtain_Panel_{nm}"): drape("d", "S", 0.10, u0, u1, .06, zt - .01, cc, hold=.30, keep=k, folds=6); e = (u0 + .19) if k < 0 else (u1 - .19); make_soft_box("t", (e, .305, .86), (.40, .13, .06), shade(cc, .80), round=.35, rings=6, segments=12)
    with one("Dining_Curtain_Rod"): make_tube("r", [(dwx - 1.32, .27, zt), (dwx + 1.32, .27, zt)], .016, BRASS, segments=8); [make_blob(f"f{e}", (dwx + e * 1.34, .27, zt), .034, BRASS, noise=0, rings=6, segments=10, squash=1) for e in (-1, 1)]; [bx(f"b{e}", dwx + e * 1.26 - .012, dwx + e * 1.26 + .012, .10, .285, zt - .03, zt - .010, BRASS) for e in (-1, 1)]
    # the chair rail round it, and the panels under the rail
    with one("Dining_Chair_Rail"):
        wt = (0.90, 0.88, 0.82, 1.0); lo = shade(PAL_DIN["wall"], 1.10); A, B, C, D = DIN_X0 + .10, HALL_X0 - .108, .10, DIN_Y1 - .10
        for i, (sd, at, u, v) in enumerate((("W", A, C, D), ("N", D, A, B), ("S", C, A, dwx - 1.03), ("S", C, dwx + 1.03, B), ("E", B, C, DIN_DOOR_Y - DIN_DOOR_W / 2.0 - CASE), ("E", B, DIN_DOOR_Y + DIN_DOOR_W / 2.0 + CASE, D))):
            flat(f"r{i}", sd, at, u, v, 0, .030, .86, .925, wt, chamfer=0.0); n = max(1, int(round((v - u) / .95)))
            for k in range(n):
                a, b = u + (v - u) * k / n + .09, u + (v - u) * (k + 1) / n - .09
                if b - a > .15: [flat(f"p{i}{k}{q}", sd, at, *w, wt if q < 4 else lo, chamfer=0.0) for q, w in enumerate(((a, b, 0, .016, .74, .765), (a, b, 0, .016, .24, .265), (a, a + .025, 0, .016, .265, .74), (b - .025, b, 0, .016, .265, .74), (a + .025, b - .025, 0, .005, .265, .74)))]
    for nm, ax, length, wx, wy in (("Dining_Crown_W", 'Y', DIN_Y1 - 0.2, DIN_X0 + 0.10, DIN_Y1 / 2.0),
                                   ("Dining_Crown_N", 'X', w - 0.2, cx, DIN_Y1 - 0.10),
                                   ("Dining_Crown_S", 'X', w - 0.2, cx, 0.10)):
        make_crown_molding(nm, wall_x=wx, wall_y=wy, length=length, axis=ax, ceil_z=CEIL, palette={"wood": (0.90, 0.88, 0.82, 1.0)})
    # THE SMALL TABLE THAT HOLDS THE LAMP
    lx, ly = DIN_X0 + 0.46, 2.35
    make_table("Lamp_Table", lx, ly, w=0.50, d=0.62, h=0.68, wood=(0.38, 0.26, 0.18, 1.0))
    from _props.furniture import make_lamp
    make_lamp("Dining_Lamp", lx, ly, base_z=0.68, h=0.58)
    make_box("Lamp_Table_Doily", (lx, ly, 0.681), (0.30, 0.30, 0.002), (0.92, 0.90, 0.84, 1.0))
    make_cord_run("Dining_Lamp_Cord", (lx - 0.10, ly + 0.10, 0.70), (DIN_X0 + 0.11, ly + 0.55, 0.30), sag=0.20, radius=0.012)
    make_wall_outlet("Dining_Outlet_W", (DIN_X0, ly + 0.55), axis='Y', face_sign=1, z=0.30)
    # the chandelier over where a table would stand, and nothing under it
    hx, hy = cx, DIN_Y1 / 2.0
    make_cyl("Dining_Chandelier_Canopy", (hx, hy, CEIL - 0.02), 0.07, 0.04, BRASS, segments=10)
    make_cyl("Dining_Chandelier_Stem", (hx, hy, CEIL - 0.34), 0.016, 0.60, BRASS, segments=8)
    make_lathe("Dining_Chandelier_Body", (hx, hy, CEIL - 0.80), [(0.0, 0.0), (0.05, 0.02), (0.07, 0.08), (0.03, 0.14), (0.02, 0.18), (0.0, 0.18)], BRASS, segments=10)
    for ai in range(5):
        a = ai * 2.0 * math.pi / 5.0
        ex, ey = hx + math.cos(a) * 0.26, hy + math.sin(a) * 0.26
        make_tube(f"Dining_Chandelier_Arm_{ai}", [(hx + math.cos(a) * 0.05, hy + math.sin(a) * 0.05, CEIL - 0.74), (hx + math.cos(a) * 0.17, hy + math.sin(a) * 0.17, CEIL - 0.80), (ex, ey, CEIL - 0.74)], 0.012, BRASS)
        make_cyl(f"Dining_Chandelier_Cup_{ai}", (ex, ey, CEIL - 0.73), 0.022, 0.02, BRASS, segments=8)
        make_cyl(f"Dining_Chandelier_Candle_{ai}", (ex, ey, CEIL - 0.68), 0.014, 0.08, (0.90, 0.88, 0.80, 1.0), segments=6)
    # One air return low on the N wall.
    make_box("Dining_Return_Grille", (cx + 1.0, DIN_Y1 - 0.112, 0.28), (0.60, 0.024, 0.30), (0.86, 0.84, 0.78, 1.0))
    for gi in range(6):
        make_box(f"Dining_Return_Slat_{gi}", (cx + 1.0, DIN_Y1 - 0.126, 0.17 + gi * 0.045), (0.54, 0.006, 0.012), (0.66, 0.64, 0.60, 1.0))


def build_front_wall_2026_11():
    """What stands on the kitchen's closed front wall (draft 5): the
    oak sideboard a kitchen this size keeps under its long wall, a fruit
    bowl, the cookbooks — between the doorway corner and the window."""
    sx, sy = -1.15, 0.10 + 0.24
    make_chamfer_box("Sideboard_Body", (sx, sy, 0.47), (1.50, 0.46, 0.78), OAK)
    make_chamfer_box("Sideboard_Top", (sx, sy + 0.01, 0.875), (1.56, 0.50, 0.03), OAK_DK)
    for li, (lx_, ly_) in enumerate(((-0.70, -0.18), (0.70, -0.18), (-0.70, 0.18), (0.70, 0.18))):
        make_box(f"Sideboard_Foot_{li}", (sx + lx_, sy + ly_, 0.04), (0.05, 0.05, 0.08), OAK_DK)
    for di in range(3):
        dx = sx - 0.49 + di * 0.49
        make_box(f"Sideboard_Front_{di}", (dx, sy + 0.234, 0.45), (0.45, 0.008, 0.62), OAK_DK)
        make_cyl(f"Sideboard_Pull_{di}", (dx + (0.17 if di == 0 else -0.17), sy + 0.25, 0.60), 0.012, 0.025, BRASS, axis='Y', segments=6)
    make_lathe("Fruit_Bowl", (sx - 0.35, sy, 0.89), [(0.0, 0.0), (0.07, 0.0), (0.13, 0.05), (0.15, 0.08), (0.13, 0.08), (0.0, 0.066)], (0.86, 0.84, 0.78, 1.0), segments=14)
    for fi, (fx, fy, col) in enumerate(((-0.04, 0.02, (0.80, 0.22, 0.16, 1.0)), (0.05, -0.02, (0.86, 0.66, 0.20, 1.0)), (0.0, 0.06, (0.52, 0.62, 0.24, 1.0)))):
        make_blob(f"Fruit_{fi}", (sx - 0.35 + fx, sy + fy, 0.955), 0.042, col, noise=0.08, seed=30 + fi)
    for bi, (bw, col) in enumerate(((0.035, (0.62, 0.24, 0.20, 1.0)), (0.05, (0.88, 0.84, 0.72, 1.0)), (0.03, (0.26, 0.36, 0.44, 1.0)), (0.045, (0.70, 0.56, 0.30, 1.0)))):
        make_box(f"Cookbook_{bi}", (sx + 0.28 + sum((0.035, 0.05, 0.03, 0.045)[:bi]) + bw / 2.0, sy - 0.04, 0.89 + 0.12), (bw, 0.19, 0.24), col)
    make_box("Cookbook_End", (sx + 0.265, sy - 0.04, 0.89 + 0.075), (0.02, 0.14, 0.15), (0.30, 0.26, 0.22, 1.0))
    make_wall_outlet("Outlet_S", (0.55, 0.0), axis='X', face_sign=1, z=0.30)
    # over the sideboard: one wide picture, a red barn in a field (draft 6: a metre and a half of bare plaster)
    px0, px1, pz0, pz1 = sx - .42, sx + .42, 1.36, 1.86; y = 0.10
    with one("Sideboard_Picture"):
        F = lambda i, a, b, c, d, t, col: flat(f"p{i}", "S", y, px0 + a * (px1 - px0), px0 + b * (px1 - px0), 0, t, pz0 + c * (pz1 - pz0), pz0 + d * (pz1 - pz0), col, chamfer=0.0)
        F(0, 0, 1, 0, 1, .014, (0.64, 0.70, 0.72, 1.0)); F(1, 0, 1, 0, .40, .017, (0.60, 0.52, 0.28, 1.0)); F(2, 0, .30, .40, .52, .016, (0.34, 0.42, 0.28, 1.0)); F(3, .66, 1, .40, .48, .016, (0.36, 0.44, 0.30, 1.0))
        F(4, .40, .60, .30, .58, .020, (0.58, 0.18, 0.13, 1.0)); F(5, .47, .53, .30, .46, .023, (0.88, 0.85, 0.78, 1.0))
        make_prism("roof", (sx + .0, y + .012, pz0 + .58 * (pz1 - pz0)), [(-.105, 0), (.105, 0), (.06, .055), (0, .080), (-.06, .055)], .020, (0.36, 0.32, 0.30, 1.0), axis="Y")
    with one("Sideboard_Picture_Frame"):
        for i, (a, b, c, d) in enumerate(((px0 - .045, px0, pz0 - .045, pz1 + .045), (px1, px1 + .045, pz0 - .045, pz1 + .045), (px0, px1, pz0 - .045, pz0), (px0, px1, pz1, pz1 + .045))): flat(f"f{i}", "S", y, a, b, 0, .034, c, d, OAK_DK)
    # north of the fridge: a small wooden shelf of jars, and the bin
    ex, cy = -W_X - 0.10, 4.05
    with one("Jar_Shelf"):
        for i, z in enumerate((1.22, 1.55)): bx(f"s{i}", ex - .15, ex, cy - .36, cy + .36, z, z + .022, OAK); bx(f"l{i}", ex - .15, ex - .138, cy - .335, cy + .335, z + .05, z + .068, OAK_DK, chamfer=0.0)
        for i, v in enumerate((-.36, .335)): bx(f"e{i}", ex - .15, ex, cy + v, cy + v + .025, 1.14, 1.80, OAK)
        bx("b", ex - .012, ex, cy - .336, cy + .336, 1.16, 1.78, shade(OAK, .80), chamfer=0.0)
    jar = ((0.70, 0.38, 0.20, 1.0), (0.84, 0.76, 0.58, 1.0), (0.46, 0.34, 0.20, 1.0), (0.62, 0.62, 0.40, 1.0), (0.78, 0.60, 0.30, 1.0))
    with one("Jar_Shelf_Jars"):
        for i, z in enumerate((1.242, 1.572)):
            for j in range(5 - i):
                c = jar[(j * 2 + i) % 5]; h = .115 + .035 * ((j + i) % 3); r = .042 + .008 * ((j * 3 + i) % 2); v = cy - .27 + j * (.135 + .03 * i)
                make_lathe(f"j{i}{j}", (ex - .074, v, z), [(0, 0), (r, 0), (r + .003, .01), (r + .003, h - .03), (r - .010, h - .008), (0, h - .008)], c, segments=12); make_cyl(f"c{i}{j}", (ex - .074, v, z + h), r - .004, .020, (0.58, 0.46, 0.26, 1.0) if (i + j) % 2 else (0.72, 0.70, 0.66, 1.0), segments=12)
    make_lathe("Kitchen_Bin", (ex - .20, 3.93, 0.0), [(0, 0), (.130, 0), (.150, .02), (.165, .56), (.172, .58), (.165, .61), (.10, .66), (.03, .675), (0, .675)], (0.80, 0.77, 0.68, 1.0), segments=18)



def build_iced_tea_2026_12():
    """EILEEN'S ICED TEA (vol 6 ch6_jesse_bedroom n29-30; pass 705). "She
    makes a pitcher of iced tea, because making iced tea is the small steady
    thing she does when she does not, otherwise, know what to do, and because
    by the time the pitcher is full, the song will be over, and Jesse will come
    down for lunch". Only in henderson_kitchen_tea: the glass pitcher on the
    counter between the sink and the stove, full, a glass poured beside it,
    the long spoon in the pitcher.

    Draft N+1: the tea box and the sugar out; the ice tray from the freezer;
    Jesse's song from upstairs (the ceiling, the stair)."""
    T = "__henderson_kitchen_tea"
    px, py = -0.40, Y_BACK - 0.32
    glass = (0.86, 0.90, 0.92, 0.22)
    tea = (0.50, 0.24, 0.06, 1.0)     # strong, sun-tea dark: it read pale through the glass
    make_lathe("Tea_Pitcher_Glass" + T, (px, py, TOP_Z),
               [(0.0, 0.0), (0.075, 0.0), (0.080, 0.02), (0.078, 0.20), (0.070, 0.24), (0.0, 0.24)], glass, segments=16)
    make_lathe("Tea_Pitcher_Tea" + T, (px, py, TOP_Z + 0.006),
               [(0.0, 0.0), (0.070, 0.0), (0.073, 0.02), (0.071, 0.19), (0.0, 0.19)], tea, segments=16)
    make_box("Tea_Pitcher_Handle" + T, (px - 0.095, py, TOP_Z + 0.13), (0.022, 0.03, 0.16), glass)
    make_cyl("Tea_Pitcher_Spoon" + T, (px + 0.03, py + 0.02, TOP_Z + 0.21), 0.004, 0.30, (0.70, 0.70, 0.72, 1.0), segments=6)
    gx, gy = px + 0.20, py + 0.05
    make_lathe("Tea_Glass" + T, (gx, gy, TOP_Z),
               [(0.0, 0.0), (0.032, 0.0), (0.036, 0.12), (0.0, 0.12)], glass, segments=14)
    make_lathe("Tea_Glass_Tea" + T, (gx, gy, TOP_Z + 0.004),
               [(0.0, 0.0), (0.029, 0.0), (0.032, 0.09), (0.0, 0.09)], tea, segments=14)

def build_outside_2026_12():
    """Draft 6: what is outside. The back yard is the one Jesse's window looks down on (henderson_outside); in front,
    Meadowlark Circle: the porch, the walk, the drive, the live oak at the curb (ch14), the street, its lamps, the houses
    across it, the water tower to the south-east where build_meadowlark_circle.py has it, the next roofs, the trees."""
    GZ = -0.40; O = henderson_outside("View", -10.15, ROOM_D + 0.10, GZ, north=True, west=False, south=(-62.0, 84.0), drives=((15.2, 19.8),), across=((-24.3, -20.9), (-6.3, -2.9), (11.7, 15.1), (29.7, 33.1), (47.7, 51.1)))
    # what the sink window shows over the west fence: the neighbours' yard and the land behind it
    O.grass("Yard_1408", -22.5, -4.5, -8.0, 15.0, 1.5, z=-.01, col=shade(OUT_GRASS, 1.04)); O.grass("Side_Yard", -4.5, 0.0, -8.0, 0.0, .75, col=shade(OUT_GRASS, .94)); O.grass("Land_W", -110.0, -22.5, -90.0, 15.0, 7.0, z=-.03, col=shade(OUT_GRASS, .95)); O.grass("Land_NW", -110.0, -70.0, 15.0, 51.0, 8.0, z=-.03, col=shade(OUT_GRASS, .93))
    O.treeline("Treeline_W", [(-88.0, -92.0), (-90.0, -30.0), (-92.0, 30.0), (-88.0, 100.0)], seed=2, step=6.0)
    X = lambda x: x + 10.15; V = lambda v: -5.7 - v                 # the kitchen's x, and metres out from the house front
    B = lambda nm, x0, x1, v0, v1, z0, z1, c: O.box(nm, X(x0), X(x1), V(v1), V(v0), z0, z1, c)
    white = (0.88, 0.86, 0.80, 1.0); conc = OUT_CONCRETE
    with O.one("Porch"):
        B("pf", -6.10, -2.80, 0, 1.75, -.1, .36, shade(conc, .92)); [B(f"ps{i}", -5.35, -3.55, 1.75 + .30 * i, 2.05 + .30 * i, -.1, .24 - .12 * i, shade(conc, .98)) for i in range(2)]
        for x in (-5.95, -2.95): B(f"pp{x}", x - .06, x + .06, 1.55, 1.67, .36, 2.72, white); B(f"pb{x}", x - .09, x + .09, 1.52, 1.70, .36, .50, white); B(f"pc{x}", x - .09, x + .09, 1.52, 1.70, 2.62, 2.72, white)
        for a, b in ((-5.89, -5.40), (-3.50, -3.01)): B(f"pr{a}", a, b, 1.585, 1.635, 1.18, 1.24, white); B(f"pq{a}", a, b, 1.590, 1.630, .50, .55, white); [B(f"pt{a}{i}", a + (b - a) * (i + .5) / 4 - .015, a + (b - a) * (i + .5) / 4 + .015, 1.595, 1.625, .55, 1.18, white) for i in range(4)]
        B("ph", -6.15, -2.75, 0, 1.85, 2.72, 2.92, white); B("pk", -6.35, -2.55, 0, 2.05, 2.92, 3.0, (0.36, 0.31, 0.27, 1.0))
    with O.one("Front_Walk"): [B(f"fw{i}", -5.05, -3.85, 2.40 + 1.33 * i, 3.70 + 1.33 * i, -.08, .025, shade(conc, .90 + .12 * _hash(i, 4, 2))) for i in range(6)]
    with O.one("Drive"): [B(f"dr{i}{j}", 5.05 + 2.3 * j, 7.32 + 2.3 * j, 2.0 * i + .02, 2.0 * i + 1.98, -.08, .02, shade(conc, .84 + .10 * _hash(i, j, 7))) for i in range(6) for j in range(2)]
    with O.one("Eaves"): B("ef", -10.7, 9.9, -.05, .62, 3.12, 3.18, white); B("eg", -10.7, 9.9, .60, .66, 3.0, 3.24, white); O.box("eb", -.6, 20.0, -.05, .62, 3.12, 3.18, white); O.box("ec", -.6, 20.0, .60, .66, 3.0, 3.24, white)
    with O.one("Front_Shrubs"): [O.shrub(f"fs{i}", X(x), V(.75), .44, .80, seed=i + 40, col=shade(LEAF, .92 + .2 * _hash(i, 3))) for i, x in enumerate((-2.0, -.9, .2, 1.3, 2.4, 3.5, -7.4, -8.6))]
    O.tree("Live_Oak", X(-9.6), V(8.4), 9.2, 4.4, seed=21, near=2, col=(0.24, 0.35, 0.19, 1.0)); O.tree("Front_Tree", X(3.9), V(6.4), 4.4, 1.35, seed=24, near=1, col=(0.32, 0.42, 0.24, 1.0))
    with O.one("Mailbox"): B("mp", 4.36, 4.46, 10.0, 10.1, -.2, 1.05, (0.40, 0.32, 0.24, 1.0)); make_soft_box("mb", O.p(X(4.41), V(10.06), 1.17), (.20, .46, .22), (0.24, 0.26, 0.28, 1.0), round=.35, rings=8, segments=14); B("mf", 4.52, 4.54, 9.95, 9.99, 1.15, 1.36, (0.66, 0.20, 0.16, 1.0))
    for i, x in enumerate((11.4, -24.0, 44.0)): O.lamp(f"Lamp_Front_{i}", X(x), V(10.05), to=-1)
    for i, (x, hip, two) in enumerate(((-36.5, 1, 0), (-18.5, 0, 0), (-.5, 1, 0), (17.5, 0, 1), (35.5, 0, 0))):
        O.house(f"House_S{i}", X(x), V(35.1), 11.8, 8.2, "N", seed=(2, 4, 0, 3, 5)[i], fine=2 if 0 < i < 4 else 1, hip=bool(hip), lit=((6,), (6, 5), (7,), (4, 7, 9), (5,))[i], eave=5.7 if two else 2.9, sides="N"); g = x + .33 * 11.8; B(f"Drive_S{i}", g - 1.5, g + 1.5, 19.0, 31.0, -.06, .035, shade(conc, .95))
    for i, (x, v, h) in enumerate(((-28.0, 25.5, 7.4), (-10.5, 24.8, 6.6), (8.2, 25.6, 7.2), (26.4, 25.0, 6.8), (44.0, 26.0, 7.0), (-27.0, 44.0, 9.4), (-8.5, 45.0, 10.0), (9.5, 44.0, 9.0), (27.0, 45.5, 9.8), (45.0, 44.0, 9.2))): O.tree(f"Tree_S{i}", X(x), V(v), h, h * .35, seed=90 + i, near=1 if i in (1, 2) else 0)
    for i, (x, hip) in enumerate(((-27.0, 0), (-9.0, 1), (9.5, 0), (62.0, 1))): O.house(f"House_SS{i}", X(x), V(70.0), 11.6, 8.2, "S", seed=i + 2, fine=1, hip=bool(hip), lit=(1, 3), sides="N")
    O.house("House_Bulb", X(58.0), V(15.5), 10.0, 8.4, "S", seed=1, fine=1, hip=True, sides="W", lit=(9, 8)); make_cyl("View_Bulb", O.p(X(45.0), V(15.5), -.08), 9.0, .08, (0.29, 0.29, 0.31, 1.0), segments=36)
    # the water tower, sixty-two feet, behind the houses to the south-east
    with O.one("Water_Tower"):
        tx, tv = 45.0, 53.6; st = (0.72, 0.74, 0.76, 1.0); L = lambda a, z: O.p(X(tx) + (6.0 - .95 * z / 15.8) * math.cos(a), V(tv) + (6.0 - .95 * z / 15.8) * math.sin(a), z); A = [math.pi * (.25 + .5 * k) for k in range(4)]
        for k, a in enumerate(A):
            b = A[(k + 1) % 4]; make_tube(f"wl{k}", [L(a, 0), L(a, 15.8)], .30, st, segments=8); [make_tube(f"ws{k}{z}", [L(a, z), L(b, z)], .15, st, segments=6) for z in (5.4, 10.6)]
        c = O.p(X(tx), V(tv), 0); make_lathe("wr", c, [(.6, 0), (.55, 13.0), (0, 13.0)], st, segments=10); make_lathe("wt", (c[0], c[1], c[2] + 13.0), [(0, 0), (2.6, 0), (4.4, 1.2), (5.0, 2.6), (5.0, 6.4), (4.6, 7.1), (3.2, 7.6), (1.2, 7.95), (0, 8.05)], (0.86, 0.87, 0.86, 1.0), segments=24)
        make_lathe("wb", (c[0], c[1], c[2] + 16.6), [(5.0, 0), (5.07, .02), (5.07, 1.18), (5.0, 1.2)], (0.22, 0.38, 0.62, 1.0), segments=24, loop=True); make_lathe("wc", (c[0], c[1], c[2] + 15.6), [(5.0, 0), (5.7, 0), (5.7, .12), (5.0, .12)], (0.50, 0.52, 0.54, 1.0), segments=24, loop=True); make_lathe("wd", (c[0], c[1], c[2] + 16.6), [(5.6, 0), (5.7, 0), (5.7, .10), (5.6, .10)], (0.50, 0.52, 0.54, 1.0), segments=24, loop=True)
    O.treeline("Treeline_S", [(-88.0, -100.0), (-20.0, -103.0), (50.0, -101.0), (112.0, -98.0)], seed=15, step=6.0); O.treeline("Treeline_SE", [(100.0, -94.0), (98.0, -40.0), (94.0, 0.0)], seed=17, step=6.0); O.treeline("Treeline_SW", [(-74.0, -98.0), (-72.0, -50.0), (-74.0, -8.0)], seed=19, step=6.0)


def main():
    clear_scene()
    build_shell()
    build_hall_2026_11()
    build_dining_2026_11()
    build_front_wall_2026_11()
    build_counter()
    build_table()
    build_dressing()
    build_detail_2026_10()
    build_hero_props()
    build_clock()
    build_fridge()
    build_ceiling_infra()
    build_hero_props_2026_09()
    build_iced_tea_2026_12()
    build_outside_2026_12()
    # (2026-12-20) the POLY pack props (_props/pack_props.py): one mesh each, palette baked into Col
    from _props.pack_props import pack_prop, PACK_ROOT
    if os.path.isdir(os.path.join(PACK_ROOT, "HouseAppliances")):
        pack_prop("Fridge", "HouseAppliances/Prefabs/fridge_01_B.tscn", replace=["Fridge_Body", "Fridge_Door", "Fridge_Handle"], yaw=-90, align="back", stretch="box", desat=1.0, tint=(2.0, 1.97, 1.9))
        pack_prop("Microwave", "HouseAppliances/Prefabs/microwave_01_E.tscn", replace=["Microwave"], fit="width", align="back")
        pack_prop("Kettle", "HouseAppliances/Prefabs/kettle_01_A.tscn", replace=["Kettle"], fit="height", desat=1.0, tint=(0.7, 1.45, 1.35))
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/henderson_kitchen.glb"))
    print(f"\n[build_henderson_kitchen] exporting to {out}")
    export_glb(out)

if __name__ == "__main__":
    main()
