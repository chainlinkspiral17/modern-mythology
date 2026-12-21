"""meadowlark_circle — Harmony Creek Estates, Texas. vol6's bookends,
re-homed off louisiana_road (2026-09-01).

The prelude (vol6_ch0): "The sprinkler systems on Meadowlark Circle
come on at 6:12 ... lot by lot, traveling east down the block. Number
1402 goes first. Then 1408. Then 1414. Then 1420. Then 1428, which is
the Miller house, where the head on the left corner of the yard has a
hairline crack in the housing and throws water in a thin, surgical
arc that hits the sidewalk at a forty-degree angle and has, over the
past two summers, etched a faint grey stripe into the concrete." The
water tower "at the south end of Gallatin Avenue, behind the NexCorp
lot ... enclosed in a chain-link fence with green privacy screen ...
sixty-two feet tall ... HARMONY CREEK in blue block letters" with the
white NexCorp Residential Solutions van parked beside the fence.
The closing night (ch23): "The cul-de-sacs of the town ... hold. The
Geller porch light at the end of the Caldwell cul-de-sac is on. Don's
silhouette, at eleven-thirty, is at the window." The Monday-night coda
(ch2): "The streetlamps buzz at their subaudible frequency. A black
cat crosses Prairie View. In a white sedan parked at the curb, two
people ... take their shifts on a vigil."

Every "different cul-de-sac" of ch23 renders as this one — the town
is one shape repeated, which is the point of the chapter.

Coordinate frame: Blender Z-up. The street runs east-west along y=0
from past the frame at x=-80 to the bulb at x=+46 (r 9). Lots 1402..1428
line the north side west to east, 18 m apart (1414, the Hendersons, at
x=-2; Miller at 34), houses at y=19.5; three more face them on the south.
The Geller house closes the bulb's east end, facing west.
The water tower stands off to the south-east. glTF export remaps to
Godot (x, z, -y).

DRAFT 1 (2026-09-01): five north lots + three south, the Miller
cracked head and its etched stripe, sequential sprinkler fans, HOA
mailboxes, streetlamps, the end house with Don's lit window, the
white sedan at the curb, the black cat, the water tower + NexCorp
fence + van, far bands. Draft 2: garage-door variety, the Salinas
driveway car, the creek behind the Albertsons as a far band, rain
puddles for the storm chapter.
"""
import os, sys, math
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import palette as P
from _props.geometry import clear_scene, make_box, make_cyl, make_blob, make_lathe, make_prism, make_tube, make_rot_box, export_glb, join_prefix
from _props.detail import make_far_bands
from _props.vehicles import make_car
from _props.buildings import make_ranch_house
from _props.streets import (EdgePath, line_path, arc_path, join_paths, make_street_edge,
                            make_slab_between, make_flat_polygon, drive_lines)

ASPHALT = (0.30, 0.30, 0.32, 1.0)
CONCRETE = (0.62, 0.61, 0.58, 1.0)
LAWN = (0.34, 0.46, 0.26, 1.0)
LAWN_DRY = (0.48, 0.48, 0.30, 1.0)
HOUSE_COLS = [(0.86, 0.82, 0.72, 1.0), (0.74, 0.70, 0.62, 1.0), (0.82, 0.78, 0.70, 1.0),
              (0.68, 0.64, 0.58, 1.0), (0.80, 0.76, 0.66, 1.0), (0.78, 0.72, 0.62, 1.0),
              (0.72, 0.68, 0.60, 1.0), (0.84, 0.80, 0.70, 1.0)]
ROOF = (0.36, 0.30, 0.26, 1.0)
TRIM = (0.92, 0.90, 0.86, 1.0)
GLASS = (0.55, 0.62, 0.70, 0.55)
GLASS_LIT = (0.98, 0.86, 0.58, 0.9)
BULB_LIGHT = (1.0, 0.86, 0.58, 1.0)

BULB_X, BULB_R = 46.0, 9.0
# (2026-11-08, the Deck: "you made the neighborhood too claustrophobic";
# "the lawns are too tiny for texas lawns. texas lawns are sprawling";
# "there is a sprinkler in the middle of the sidewalk. they should be in
# lawns.") DRAFT 3 OF THE PLAN. Lots were 11 m apart with 10 m houses
# (a metre between neighbours) and 3.5 m of grass to the walk, and each
# lawn box ran 1.1 m over the sidewalk, so its sprinkler heads stood ON
# the walk. Now a Gulf-Coast tract lot: 18 m (59 ft) frontage, the house
# set back 10.5 m (34 ft) behind the sidewalk, the lawn the lot's full
# width from the walk's back edge to the house, every head inside it.
# The Henderson lot (1414) keeps its place, so its night scene stands;
# Miller (1428), the bulb and the Geller house move east with the lots.
HOUSE_Y = 19.5          # house centre off the street's centreline (was 12.5)
HOUSE_D = 8.0
WALK_BACK = 5.0         # the sidewalk's back edge (y 3.5 .. 5.0)
LOT_W = 18.0
FRONT_Y = HOUSE_Y - HOUSE_D / 2.0     # 15.5
STREET_X0 = -130.0      # the street runs on west past the frame, under the far tree band


FILLET_R = 6.0          # the curve that joins each straight curb to the bulb
HALF_W = 3.5            # the street's asphalt half-width
EDGE_D = 1.5            # curb face to the walk's back edge (curb 0.20 + walk 1.30)
DRIVE_TOP = 0.07        # flush with the walk (it was 0.03: every drive sank under the walk)
LAWN_TOP = 0.012


def _street_geometry():
    """The asphalt's edge, walked counter-clockwise: east along the south
    curb, round a fillet into the bulb, round the bulb, out through the
    north fillet and west along the north curb (pass 421)."""
    R, rf, hw = BULB_R, FILLET_R, HALF_W
    dx = math.sqrt((R + rf) ** 2 - (hw + rf) ** 2)
    xf = BULB_X - dx                                   # where the straight curb starts to turn
    a_t = math.degrees(math.atan2(hw + rf, dx))        # the fillet meets the bulb
    south_fillet = arc_path((xf, -(hw + rf)), rf, 90.0, a_t)
    bulb = arc_path((BULB_X, 0.0), R, -(180.0 - a_t), 180.0 - a_t)
    north_fillet = arc_path((xf, hw + rf), rf, -a_t, -90.0)
    return xf, south_fillet, bulb, north_fillet


XF, _SF, _BULB, _NF = _street_geometry()
EDGE = EdgePath(join_paths(line_path((STREET_X0, -HALF_W), (XF, -HALF_W)), _SF, _BULB, _NF,
                           line_path((XF, HALF_W), (STREET_X0, HALF_W))), out_right=True)


def walk_back_y(x, side):
    """The y of the walk's back edge at x, on the north (+1) or south (-1) side."""
    return EDGE.y_at_x(x, EDGE_D, side * 6.0)


def garage_x(hx, side):
    return hx + (10.0 / 2.0 - 1.9) * (1 if side > 0 else -1)   # make_ranch_house puts the garage at u = -W/2 + 1.9


def build_street():
    make_box("Ground_Far", (0.0, 0.0, -0.05), (700.0, 700.0, 0.02), (0.30, 0.34, 0.22, 1.0))
    # (pass 421, the user: "Curbs and driveways look broken or incomplete")
    # The street box stops where the curb starts to turn; the bulb and its
    # two fillets are one slab beyond it (the street box ran on under the
    # bulb's disc, the two coplanar). The curb and walk are ONE path round
    # the asphalt — straight, fillet, bulb, fillet, straight — with a curb
    # cut at every driveway mouth (they were straight boxes laid across
    # every mouth, and a ring of rotated boxes saw-toothed at its outer edge
    # that met the straight walk in a notch).
    make_box("Meadowlark_Asphalt", ((STREET_X0 + XF) / 2.0, 0.0, -0.03), (XF - STREET_X0, 2 * HALF_W, 0.06), ASPHALT)
    make_flat_polygon("Meadowlark_Bulb", join_paths(_SF, _BULB, _NF), 0.0, -0.06, ASPHALT)
    mouths = []
    for side, lots in ((+1, NORTH), (-1, SOUTH)):
        for _tag, hx in lots:
            gx = garage_x(hx, side)
            mouths.append(EDGE.mouth(gx - 1.6, gx + 1.6, side * 4.0))
    make_street_edge("Meadowlark", EDGE, mouths, walk_col=CONCRETE)
    # (pass 422) the concrete gutter pan in front of the curb face, 40 cm of
    # it round the whole street and across the drive mouths, a shade lighter
    # than the asphalt (the asphalt ran straight into the curb face)
    inner = EDGE.offset(-0.40)
    i = k = 0
    while i < len(EDGE.pts) - 1:
        j = min(i + 8, len(EDGE.pts) - 1)
        make_slab_between(f"Meadowlark_Gutter_{k}", inner[i:j + 1], EDGE.pts[i:j + 1], 0.004, -0.01,
                          (0.42, 0.42, 0.41, 1.0))
        i, k = j, k + 1
    # center-line dashes
    for i in range(int((BULB_X - BULB_R - STREET_X0) / 5.5)):
        make_box(f"Center_Dash_{i}", (STREET_X0 + 2.0 + i * 5.5, 0.0, 0.001), (2.0, 0.12, 0.01), (0.80, 0.78, 0.60, 1.0))
    # streetlamps that buzz at their subaudible frequency
    for li, lx in enumerate((-40.0, -4.0, 30.0)):
        steel = (0.30, 0.30, 0.32, 1.0)
        make_lathe(f"Streetlamp_{li}_Pole", (lx, -4.9, 0.0), [(0.16, 0.0), (0.16, 0.10), (0.10, 0.16), (0.09, 3.0), (0.07, 5.9), (0.06, 6.0)], steel, segments=10)
        make_tube(f"Streetlamp_{li}_Arm", [(lx, -4.9, 5.85), (lx, -4.4, 6.05), (lx, -3.9, 6.0)], 0.04, steel, segments=6)
        # cobra head: a profile (v along the arm, w up) extruded across
        make_prism(f"{'Streetlamp'}_{li}_Head", (lx, -3.7, 5.95), [(-0.30, -0.10), (0.30, -0.02), (0.34, 0.06), (0.10, 0.10), (-0.30, 0.04)], 0.34, steel, axis="X")
        make_box(f"Streetlamp_{li}_Lens", (lx, -3.72, 5.83), (0.30, 0.44, 0.03), (0.96, 0.92, 0.78, 1.0))
    # the black cat crossing Prairie View
    make_blob("Black_Cat_Body", (5.0, -1.4, 0.135), 0.20, (0.06, 0.06, 0.07, 1.0), noise=0.18, seed=7, squash=0.7)   # seated by its squashed height (2026-09-24: a blob's half-height is radius x squash)
    make_cyl("Black_Cat_Tail", (5.34, -1.4, 0.24), 0.02, 0.34, (0.06, 0.06, 0.07, 1.0), axis="X", segments=6)


def build_house(tag, hx, hy, facing, col, lit_window=False, porch_on=False, garage=True, lot_num=None):
    """A 1987-vintage single-story ranch (DETAIL DRAFT 1, 2026-09-05:
    through _props.buildings.make_ranch_house — gable with eaves and
    shingle courses, siding, trimmed windows with sills and shutters,
    a paneled door under a porch on turned posts, chimney, gutters,
    the garage with its paneled door). `facing` +1 = the front toward
    -Y (north lots face the street); -1 = toward +Y. The driveway runs
    from the garage to the curb, the lawn fills the setback, the HOA
    mailbox stands at the curb."""
    f = facing
    front = "-Y" if f > 0 else "+Y"
    W, D = 10.0, HOUSE_D
    front_y = hy - f * D / 2.0
    make_ranch_house(tag, hx, hy, front, col, ROOF, w=W, d=D, h=2.8, garage=garage,
                     lit=(False, True, False) if lit_window else (False, False, False), porch=True, shrubs=True,
                     apron=False)
    if garage:
        # (pass 421) from the walk's back edge to the garage slab, flush with
        # the walk: it began inside the walk 4 cm below it (so it vanished
        # under it) and the curb ran on across its mouth; the curb cut is
        # in build_street. Miller's runs into the fillet, so its front edge
        # follows the walk's curve.
        gx = garage_x(hx, f)
        front_ln, back_ln = drive_lines(EDGE, gx - 1.6, gx + 1.6, front_y - f * 0.2, f * 6.0)
        make_slab_between(f"{tag}_Driveway", front_ln, back_ln, DRIVE_TOP, 0.0, CONCRETE)
    # the lawn: the lot's whole frontage, from the sidewalk's back edge to
    # the house (it ran 1.1 m over the walk, 7 m wide); its front edge
    # follows the walk round the fillet (Miller's ran out over the bulb)
    xs = [hx - (LOT_W - 0.3) / 2.0 + (LOT_W - 0.3) * k / 24.0 for k in range(25)]
    make_slab_between(f"{tag}_Lawn", [(x, walk_back_y(x, f)) for x in xs], [(x, front_y) for x in xs],
                      LAWN_TOP, 0.0, LAWN)
    my = walk_back_y(hx + 5.2, f) + f * 0.1                 # just behind the walk (Miller's stood on the bulb)
    make_cyl(f"{tag}_Mailbox_Post", (hx + 5.2, my, 0.55), 0.05, 1.10, (0.30, 0.30, 0.32, 1.0), segments=6)
    make_box(f"{tag}_Mailbox", (hx + 5.2, my, 1.20), (0.22, 0.48, 0.24), (0.22, 0.26, 0.34, 1.0))
    if lot_num is not None:
        make_box(f"{tag}_Lot_Number", (hx + 5.2, my - f * 0.25, 1.20), (0.18, 0.004, 0.10), (0.92, 0.90, 0.86, 1.0))


NORTH = [("Lot1402", -38.0), ("Lot1408", -20.0), ("Lot1414", -2.0), ("Lot1420", 16.0), ("Miller", 34.0)]
SOUTH = [("Caldwell", -24.0), ("Salinas", -6.0), ("Kowalski", 12.0)]   # east of Kowalski: the NexCorp lot
GELLER_X = BULB_X + BULB_R + 1.5 + 8.0 + HOUSE_D / 2.0     # past the bulb's walk and its own lawn


def build_lots():
    # north side: 1402 .. 1428 west to east; Miller is 1428, nearest the bulb
    # (2026-11-08) 18 m lots; 1414 (the Hendersons) keeps x -2
    for i, (tag, hx) in enumerate(NORTH):
        build_house(tag, hx, HOUSE_Y, +1, HOUSE_COLS[i], lit_window=(tag == "Miller"), porch_on=False, lot_num=1402 + i * 6)
    for i, (tag, hx) in enumerate(SOUTH):
        build_house(tag, hx, -HOUSE_Y, -1, HOUSE_COLS[(5 + i) % len(HOUSE_COLS)], lit_window=(tag == "Salinas"),
                    porch_on=False, lot_num=None)
    # the car Sammy will drive to school, in the Salinas driveway
    # (2026-11-03) a car, not three boxes: make_car, backed in, nose to the street
    # (2026-11-08) on the drive (garage at hx - 3.1), its tail at the walk
    make_car("Salinas_Car", -6.0 - 3.1, -7.4, 4.4, (0.52, 0.56, 0.60, 1.0), along="Y", z0=DRIVE_TOP)
    # the Geller house at the END of the cul-de-sac, facing down the street
    # (west) across the bulb and its own lawn: porch light ON, Don at the
    # lit window. (It stood on the bulb's asphalt, facing south.)
    gx = GELLER_X
    make_ranch_house("Geller", gx, 0.0, "-X", HOUSE_COLS[3], ROOF, w=10.0, d=HOUSE_D, h=2.8, garage=False,
                     lit=(False, True, False), porch=True, shrubs=True)
    front_x = gx - HOUSE_D / 2.0
    lawn_x0 = BULB_X + BULB_R + 1.5
    make_box("Geller_Lawn", ((lawn_x0 + front_x) / 2.0, 0.0, 0.006), (front_x - lawn_x0, LOT_W - 0.3, 0.012), LAWN)
    make_box("Geller_Walk", ((lawn_x0 + front_x) / 2.0, 0.0, 0.035), (front_x - lawn_x0, 1.2, 0.07), CONCRETE)   # flush with the bulb's walk (pass 421: 4 cm below it)
    # standing at the lit window (u 0.8), against the glass from the porch
    # side: the house body is a solid box, so "inside" him was never seen
    # (on the porch slab, its top at 0.24)
    make_box("Don_Silhouette", (front_x - 0.30, 0.8, 0.69), (0.30, 0.40, 0.90), (0.10, 0.10, 0.12, 1.0))
    make_cyl("Don_Silhouette_Head", (front_x - 0.30, 0.8, 1.23), 0.11, 0.18, (0.10, 0.10, 0.12, 1.0), segments=8)
    make_cyl("Don_Water_Glass", (front_x - 0.485, 0.8, 1.09), 0.035, 0.09, (0.80, 0.86, 0.90, 0.7), segments=8)   # in his hand


def build_sprinklers():
    """6:12. Lot by lot, traveling east. Each fan: a wet sheet on the
    lawn and a translucent arc standing over it. The Miller head on
    the left corner is cracked: a thin surgical arc that reaches the
    sidewalk, and the grey stripe it has etched there."""
    # THREE impact heads per lawn (2026-09-24, the user: "more in a single
    # yard ... wider arcs ... the rotational chug-chug-chug"): the two
    # street corners of the grass (west of the driveway) each sweep a
    # wide quarter-plus, and one by the house throws a half circle back
    # toward the street. The ARC is in the name — _a<from>_<to>, degrees
    # counter-clockwise from +X (east) in the builder's frame — and
    # SprinklerFX steps each jet across it in impact-sprinkler ticks.
    # (The single heads stood a metre west of their lawns.)
    # (2026-11-08) the lawns are the lot's width and 10.5 m deep now; the
    # heads stand IN them (they stood on the sidewalk: the lawn box ran
    # over it), four to a lawn west of the drive plus one east of it
    for i, (_tag, hx) in enumerate(NORTH[:4]):
        gx0, gx1 = hx - LOT_W / 2.0 + 0.4, hx + 1.2     # the grass, west of the driveway
        gy0, gy1 = WALK_BACK + 0.15, FRONT_Y - 1.1       # walk to the shrub line
        heads = ((gx0 + 0.5, gy0 + 0.45, 0, 115),        # SW corner: east -> north
                 (gx1 - 0.5, gy0 + 0.45, 65, 180),       # SE corner: north -> west
                 (gx0 + 0.5, gy1 - 0.5, 270, 360),       # NW corner: south -> east
                 ((gx0 + gx1) / 2.0, gy1 - 0.45, 185, 355),   # by the house: toward the street
                 (hx + 6.8, gy0 + 0.45, 0, 180))         # the strip east of the drive
        for k, (sx, sy, a0, a1) in enumerate(heads):
            make_cyl(f"Sprinkler_Head_{i}_{k}_a{a0}_{a1}", (sx, sy, 0.042), 0.03, 0.06,
                     (0.24, 0.26, 0.24, 1.0), segments=6)
        # the grass the heads have been at since 6:12, a shade darker
        make_box(f"Sprinkler_Wet_{i}", ((gx0 + gx1) / 2.0, (gy0 + gy1) / 2.0, 0.013),
                 (gx1 - gx0 - 0.1, gy1 - gy0 - 0.1, 0.006), (0.28, 0.40, 0.24, 1.0))
        # the spray itself is PARTICLES, spawned at scene load by
        # SprinklerFX from every Sprinkler_Head_*
    # the Miller head, "on the left corner of the yard" (the west front
    # corner, as you face the house from the street), cracked housing —
    # in the grass, half a metre behind the walk it etches
    mx = NORTH[4][1] - LOT_W / 2.0 + 0.9
    make_cyl("Miller_Cracked_Head", (mx, WALK_BACK + 0.5, 0.03), 0.03, 0.06, (0.24, 0.26, 0.24, 1.0), segments=6)
    make_box("Miller_Sprinkler_Crack", (mx + 0.02, WALK_BACK + 0.5, 0.06), (0.012, 0.012, 0.02), (0.10, 0.10, 0.10, 1.0))
    # the surgical stream is a particle emitter too (Miller_Cracked_Head)
    make_box("Miller_Arc_Splash", (mx - 0.9, 4.25, 0.075), (0.60, 0.30, 0.004), (0.50, 0.52, 0.56, 1.0))
    make_box("Sidewalk_Etch_Stripe", (mx - 0.9, 4.25, 0.0715), (0.55, 0.10, 0.003), (0.46, 0.46, 0.44, 1.0))


def build_vigil():
    """The white sedan at the curb in the bulb — the reporter and the
    sunburned man, cold coffee from the same thermos."""
    # At the CURB of the bulb (2026-09-07 · it stood 4.4 m into the
    # asphalt — "cars don't park in the middle of streets"): the south
    # side of the bulb, running along X, nose toward the street.
    from _props.vehicles import bulb_park
    sx, sy = bulb_park(BULB_X, 0.0, BULB_R, 250.0, "X")
    make_car("White_Sedan", sx, sy, 4.3, (0.90, 0.90, 0.88, 1.0), along="X")
    make_cyl("Vigil_Thermos", (sx + 0.4, sy + 0.9, 1.30), 0.04, 0.22, (0.32, 0.34, 0.36, 1.0), segments=8)


def build_water_tower():
    """Sixty-two feet, HARMONY CREEK in blue block letters, the NexCorp
    lot's chain-link with green privacy screen at its base and the
    white Residential Solutions van parked beside the fence."""
    tx, ty = 46.0, -38.0
    make_box("Tower_Lot_Pad", (tx, ty, -0.02), (30.0, 26.0, 0.04), (0.40, 0.40, 0.41, 1.0))
    # (pass 434, the user: "Tank not connected to leg supports") the legs stood
    # plumb at r 3.2 and stopped at z 13.0, under a bowl that is 13.4 high there:
    # four posts under a floating tank. Now four raked columns, as the town
    # towers are built: from footings at r 6.0 up to the tank's equator (the
    # drum's foot, r 5.0 at z 15.6), into the drum just under the catwalk, with
    # two rings of struts and an X of tie rods in each bay
    steel = (0.72, 0.74, 0.76, 1.0)
    R0, Z0, R1, Z1 = 6.0, 0.30, 5.05, 15.78

    def leg_at(a, z):
        r = R0 + (R1 - R0) * (z - Z0) / (Z1 - Z0)
        return (tx + r * math.cos(a), ty + r * math.sin(a), z)
    angs = [li * math.pi / 2.0 + math.pi / 4.0 for li in range(4)]
    for li, a in enumerate(angs):
        make_tube(f"Water_Tower_Leg_{li}", [leg_at(a, Z0), leg_at(a, Z1)], 0.24, steel, segments=8)
        fx, fy, _fz = leg_at(a, Z0)
        make_box(f"Water_Tower_Footing_{li}", (fx, fy, 0.15), (1.0, 1.0, 0.30), (0.62, 0.62, 0.60, 1.0))
    levels = (Z0 + 0.9, 5.4, 10.6, 15.0)
    for li, a in enumerate(angs):
        b = angs[(li + 1) % 4]
        for si, z in enumerate(levels[1:3]):
            make_tube(f"Water_Tower_Brace_Strut_{li}_{si}", [leg_at(a, z), leg_at(b, z)], 0.09, steel, segments=6)
        for bi in range(3):
            za, zb = levels[bi], levels[bi + 1]
            make_tube(f"Water_Tower_Brace_Rod_{li}_{bi}_0", [leg_at(a, za), leg_at(b, zb)], 0.035, steel, segments=5)
            make_tube(f"Water_Tower_Brace_Rod_{li}_{bi}_1", [leg_at(b, za), leg_at(a, zb)], 0.035, steel, segments=5)
    # the bracing is one object (40 parts would be 40 draw calls in every view)
    join_prefix("Water_Tower_Brace")
    make_lathe("Water_Tower_Riser", (tx, ty, 0.0), [(0.62, 0.0), (0.55, 0.4), (0.55, 12.6), (0.9, 13.0)], (0.72, 0.74, 0.76, 1.0), segments=12)
    # the tank: a bowl bottom, a straight drum, a shallow domed cap and a finial
    make_lathe("Water_Tower_Tank", (tx, ty, 13.0), [(0.0, 0.0), (2.6, 0.0), (4.4, 1.2), (5.0, 2.6), (5.0, 6.4), (0.0, 6.4)], (0.86, 0.87, 0.86, 1.0), segments=24)
    make_lathe("Water_Tower_Cap", (tx, ty, 19.4), [(5.1, 0.0), (5.15, 0.14), (4.6, 0.7), (3.2, 1.2), (1.2, 1.55), (0.0, 1.65)], (0.78, 0.80, 0.80, 1.0), segments=24)
    make_lathe("Water_Tower_Finial", (tx, ty, 21.05), [(0.0, 0.0), (0.25, 0.0), (0.12, 0.3), (0.12, 0.9), (0.0, 1.0)], (0.62, 0.64, 0.66, 1.0), segments=8)
    make_lathe("Water_Tower_Band", (tx, ty, 16.6), [(5.02, 0.0), (5.06, 0.02), (5.06, 1.18), (5.02, 1.2)], (0.22, 0.38, 0.62, 1.0), segments=24, loop=True)
    make_lathe("Water_Tower_Catwalk", (tx, ty, 15.8), [(5.05, 0.0), (5.7, 0.0), (5.7, 0.08), (5.05, 0.08)], (0.50, 0.52, 0.54, 1.0), segments=24, loop=True)
    for ri in range(12):
        a = ri * math.pi / 6.0
        make_cyl(f"Water_Tower_Rail_{ri}", (tx + 5.6 * math.cos(a), ty + 5.6 * math.sin(a), 16.38), 0.02, 1.0, (0.50, 0.52, 0.54, 1.0), segments=5)
    make_lathe("Water_Tower_Rail_Ring", (tx, ty, 16.86), [(5.58, 0.0), (5.62, 0.02), (5.58, 0.04)], (0.50, 0.52, 0.54, 1.0), segments=24, loop=True)
    # the NexCorp lot fence with green privacy screen, the van beside it
    for fi, (fx, fy, fw, fd) in enumerate(((tx - 8.0, ty + 9.0, 16.0, 0.10), (tx - 16.0, ty + 1.0, 0.10, 16.0))):
        make_box(f"NexCorp_Fence_{fi}", (fx, fy, 1.1), (fw, fd, 2.2), (0.20, 0.34, 0.24, 1.0))
        make_box(f"NexCorp_Fence_Rail_{fi}", (fx, fy, 2.22), (fw + 0.1, fd + 0.06, 0.06), (0.62, 0.64, 0.66, 1.0))
    make_box("NexCorp_Van_Body", (tx - 12.5, ty + 12.0, 1.05), (2.10, 5.20, 1.60), (0.92, 0.92, 0.90, 1.0))
    make_box("NexCorp_Van_Windows", (tx - 12.5, ty + 12.5, 1.55), (2.14, 1.20, 0.50), (0.28, 0.32, 0.38, 1.0))
    make_box("NexCorp_Van_Stripe", (tx - 11.43, ty + 12.0, 0.85), (0.03, 4.40, 0.22), (0.20, 0.45, 0.48, 1.0))
    for wi, (wx, wy) in enumerate(((tx - 13.675, ty + 10.2), (tx - 11.325, ty + 10.2), (tx - 13.675, ty + 13.8), (tx - 11.325, ty + 13.8))):
        make_cyl(f"NexCorp_Van_Wheel_{wi}", (wx, wy, 0.36), 0.36, 0.25, (0.14, 0.14, 0.15, 1.0), axis="X", segments=10)


def build_horizon():
    make_far_bands("FarTrees", (0.20, 0.26, 0.16),
                   [(90.0, 120.0, 6.0, 0.90), (170.0, 180.0, 8.0, 0.72),
                    (300.0, 280.0, 10.0, 0.55), (500.0, 420.0, 12.0, 0.42)],
                   cx=0.0, cy=0.0, profile="roofline")
    # pack props draft 2 (2026-12-20): the next streets past the bulb, so the view
    # down the circle ends on roofs and crowns before the far band (no-op without packs)
    from _props.midground import make_midground
    for r, xr in enumerate((BULB_X + 34.0, BULB_X + 52.0)):
        make_midground(f"Mid_E{r}", (xr, -44.0 + r * 6.0), (xr, 44.0 + r * 6.0), face=-90.0,
                       step=14.0, seed=r, trees_per=1, green=(0.24, 0.36, 0.20))


def build_henderson_2026_09():
    """TWO HOUSES DOWN (vol6 ch5_garage 14+, ch5_miller_drive; re-homed
    off henderson_porch_front 2026-09-03). The Henderson house is lot
    1414. "Ben arrives first. He is in his truck. He parks at the curb.
    He does not pull into the driveway ... Sam arrives second. She is
    in the Corolla. She parks behind Ben's truck. Maya arrives third.
    She is on her bike ... She chains the bike to the light post at
    the end of the driveway." Then Miller: "He stops. He puts the
    patrol vehicle in park. He does not get out." — and from the
    garage, "its single open vent at the top of the door," the
    distorted Telecaster.
    """
    # Every street car at a CURB through curb_park (2026-09-07 Deck,
    # twice: "cars don't park in the middle of streets"). The road runs
    # along X at y 0, half-width 3.5; +1 is the north curb.
    from _props.vehicles import curb_park
    bt = curb_park(0.0, 3.5, "X", +1, -4.2)
    make_car("Ben_Truck", bt[0], bt[1], 5.6, (0.22, 0.34, 0.24, 1.0), pickup=True)
    co = curb_park(0.0, 3.5, "X", +1, -13.0)
    make_car("Corolla", co[0], co[1], 4.3, (0.60, 0.64, 0.68, 1.0))   # (pass 602) vehicle_cab.COROLLA: one paint for Sam's car
    pv = curb_park(0.0, 3.5, "X", -1, 5.0)
    make_car("Patrol_Vehicle", pv[0], pv[1], 4.9, (0.92, 0.92, 0.90, 1.0), light_bar=True)
    make_box("Patrol_Door_Stripe", (5.05, -1.635, 0.62), (2.4, 0.01, 0.30), (0.16, 0.22, 0.40, 1.0))   # on the car's street-side flank (2026-09-22: 4 m west of the car)
    # the light post at the end of the Henderson driveway, on the sidewalk edge
    make_cyl("Henderson_Light_Post", (3.4, 5.3, 1.57), 0.06, 3.14, (0.30, 0.30, 0.32, 1.0), segments=8)   # from the ground
    make_box("Henderson_Light_Post_Head", (3.4, 5.3, 3.24), (0.30, 0.30, 0.20), (0.96, 0.92, 0.78, 1.0))
    # Maya's bike, chained to the post, wet.
    # (pass 507) "Maya arrives third. She is on her bike" (ch5 n26-28): its
    # insert framed two black twelve-sided discs and four red sticks. A
    # bicycle: tyres and rims round the hubs, spokes, the diamond frame
    # (top, down and seat tubes, paired chain- and seat-stays, the fork), the
    # seatpost and saddle, stem, bars and grips, the chainring, cranks and
    # pedals. One object (join_prefix) — the street's draw calls stay put.
    import math as _m
    BX = 3.8
    RED = (0.62, 0.22, 0.24, 1.0)
    TYRE = (0.12, 0.12, 0.13, 1.0)
    STEEL = (0.62, 0.63, 0.66, 1.0)
    def _ring(name, cy, cz, r, tr, col, n=24):
        pts = [(BX, cy + r * _m.cos(2 * _m.pi * k / n), cz + r * _m.sin(2 * _m.pi * k / n)) for k in range(n + 1)]
        make_tube(name, pts, tr, col, segments=6)
    for wi, wy in enumerate((5.0, 6.05)):
        _ring(f"Maya_Bike_Tyre_{wi}", wy, 0.33, 0.305, 0.026, TYRE)
        _ring(f"Maya_Bike_Rim_{wi}", wy, 0.33, 0.272, 0.009, STEEL)
        make_cyl(f"Maya_Bike_Hub_{wi}", (BX, wy, 0.33), 0.022, 0.09, STEEL, axis="X", segments=10)
        for k in range(12):
            a = 2 * _m.pi * k / 12
            make_tube(f"Maya_Bike_Spoke_{wi}_{k}", [(BX, wy + 0.02 * _m.cos(a), 0.33 + 0.02 * _m.sin(a)),
                                                    (BX, wy + 0.268 * _m.cos(a), 0.33 + 0.268 * _m.sin(a))], 0.0025, STEEL, segments=3)
    R, BB, ST, HT, HB, F = (5.0, 0.33), (5.42, 0.30), (5.30, 0.86), (5.86, 0.86), (5.90, 0.64), (6.05, 0.33)
    def _tube(name, a, b, r=0.016, x=BX):
        make_tube(name, [(x, a[0], a[1]), (x, b[0], b[1])], r, RED, segments=8)
    _tube("Maya_Bike_Top_Tube", ST, HT)
    _tube("Maya_Bike_Down_Tube", HB, BB, r=0.019)
    _tube("Maya_Bike_Seat_Tube", BB, ST)
    _tube("Maya_Bike_Head_Tube", HB, HT, r=0.02)
    for sx, nm in ((-0.04, "L"), (0.04, "R")):
        _tube(f"Maya_Bike_Chainstay_{nm}", R, BB, r=0.010, x=BX + sx)
        _tube(f"Maya_Bike_Seatstay_{nm}", R, ST, r=0.009, x=BX + sx)
        _tube(f"Maya_Bike_Fork_{nm}", HB, F, r=0.011, x=BX + sx)
    make_tube("Maya_Bike_Seatpost", [(BX, 5.30, 0.86), (BX, 5.28, 0.94)], 0.012, STEEL, segments=8)
    make_box("Maya_Bike_Seat", (BX, 5.265, 0.955), (0.09, 0.22, 0.04), (0.14, 0.14, 0.15, 1.0))
    make_tube("Maya_Bike_Stem", [(BX, 5.86, 0.86), (BX, 5.88, 0.97)], 0.012, STEEL, segments=8)
    make_tube("Maya_Bike_Bars", [(BX - 0.22, 5.93, 0.99), (BX - 0.08, 5.90, 0.975), (BX + 0.08, 5.90, 0.975), (BX + 0.22, 5.93, 0.99)], 0.011, STEEL, segments=8)
    for sx, nm in ((-0.20, "L"), (0.20, "R")):
        make_cyl(f"Maya_Bike_Grip_{nm}", (BX + sx, 5.925, 0.988), 0.016, 0.09, (0.14, 0.14, 0.15, 1.0), axis="X", segments=8)
    make_cyl("Maya_Bike_Chainring", (BX + 0.045, BB[0], BB[1]), 0.085, 0.008, STEEL, axis="X", segments=16)
    for sx, sgn, nm in ((0.06, 1, "R"), (-0.06, -1, "L")):
        tip = (BB[0] + 0.10 * sgn, BB[1] - 0.12 * sgn)
        make_tube(f"Maya_Bike_Crank_{nm}", [(BX + sx, BB[0], BB[1]), (BX + sx, tip[0], tip[1])], 0.009, STEEL, segments=4)
        make_box(f"Maya_Bike_Pedal_{nm}", (BX + sx + 0.04 * (1 if sx > 0 else -1), tip[0], tip[1]), (0.08, 0.06, 0.02), (0.20, 0.20, 0.22, 1.0))
    join_prefix("Maya_Bike")
    make_box("Bike_Chain", (3.6, 5.30, 0.75), (0.34, 0.02, 0.02), (0.36, 0.36, 0.38, 1.0))
    # the garage door's single open vent at the top, the Telecaster light in it
    make_box("Henderson_Garage_Vent", (1.1, FRONT_Y - 0.065, 2.30), (0.60, 0.01, 0.10), (0.98, 0.86, 0.58, 1.0))   # on the garage header (2026-09-22: 4 cm off it)
    make_box("Henderson_Vent_Slats", (1.1, FRONT_Y - 0.073, 2.30), (0.56, 0.002, 0.08), (0.72, 0.62, 0.42, 1.0))
    # rain has mostly stopped: a puddle at the foot of the drive, the wet sheen on the truck's hood
    make_box("Driveway_Puddle", (1.5, 5.55, DRIVE_TOP + 0.0005), (1.6, 0.9, 0.001), (0.34, 0.36, 0.40, 1.0))   # on the drive's foot (pass 421: it lay across the walk, where the apron ramps now)
    # the pickup's hood rises 4 cm over 1.47 m toward the cab (vehicles.py
    # profile): the sheen is pitched with it (2026-09-25: flat at 0.98 it
    # lay 56 cm inside the body's box; the truck is at x -4.2, nose east)
    make_rot_box("Ben_Truck_Hood_Sheen", (-2.225, 2.4, 1.0012), (1.30, 1.2, 0.001), (0.30, 0.42, 0.34, 1.0), pitch=0.0272)


def build_home_cars_2026_11():
    """THE CARS AT HOME (2026-11-09, the user, of the opening shot: "all the
    cars need to be off the street, in their parking lots."). The prelude's
    street — Sunday, 06:12, the sprinklers — showed Ben's truck, the Corolla
    and the patrol vehicle at the Hendersons' curb and the vigil's white
    sedan in the bulb: the cars of a rainy night in chapter 5 and of the
    chapter 2 vigil, parked in every view of the street because the set had
    one state. Each now belongs to the views its text puts it in (VIEW_GROUPS
    below), and at dawn the cars are where their owners left them:
      the Miller drive   the Corolla ("The Corolla starts in the driveway",
                         ch11 / ch17; "his own daughter's Corolla", ch5)
      the Henderson drive  Jim's truck ("the driveway is where Jesse's
                         father parks", ch5; "His father's truck is in the
                         driveway", ch14)
      the Kowalski drive Ben's truck (his, ch5: "He is in his truck")
      1408, 1420         a neighbour's car each
    Nose in to the garage, 1.2 m off the door. Draft 2: the Chief's vehicle
    ("back in his truck in his own driveway", ch4 — the drive holds one car
    behind another only by blocking the walk); a Caldwell and a 1402 car for
    the views that look west; a second car in the two-car households.
    """
    north = dict(NORTH)
    south = dict(SOUTH)
    gx_n = lambda tag: north[tag] + 3.1          # build_house: the garage side of a north lot
    gx_s = lambda tag: south[tag] - 3.1
    make_car("Home_Corolla", gx_n("Miller"), 10.60, 4.3, (0.60, 0.64, 0.68, 1.0), along="Y", z0=DRIVE_TOP)
    make_car("Home_Jim_Truck", gx_n("Lot1414"), 10.30, 5.6, (0.20, 0.24, 0.32, 1.0), pickup=True, along="Y", z0=DRIVE_TOP)
    make_car("Home_1408_Car", gx_n("Lot1408"), 10.50, 4.5, (0.46, 0.16, 0.14, 1.0), along="Y", z0=DRIVE_TOP, background=True)
    make_car("Home_1420_Car", gx_n("Lot1420"), 10.70, 4.1, (0.30, 0.42, 0.52, 1.0), hatch=True, along="Y", z0=DRIVE_TOP, background=True)
    make_car("Home_Ben_Truck", gx_s("Kowalski"), -10.30, 5.6, (0.22, 0.34, 0.24, 1.0), pickup=True, along="-Y", z0=DRIVE_TOP)


# WHICH VIEW A CAR BELONGS TO. A group's parts hang under an empty named
# `<Group>__<preset>[__<preset>…]`; Background3D drops a tagged node (and so
# its group) for every preset it does not name (the Kwik Stop's Peugeot does
# the same). Names stay under Blender's 63 characters.
#   the curb at the Hendersons' — ch5's rainy night and its states (pass 627: not
#     the night street, whose chapters never park Ben or Sam there)
#   the vigil's white sedan — the night views, and ch4's storm (its
#     `insert sedan`); not the Sunday-dawn prelude
#   the cars at home — the dawn street and the storm
VIEW_GROUPS = (
    # (pass 619) a group name: the curb is in three views now (+ meadowlark_circle_henderson_ben,
    # ch5's "Ben arrives first", which strips the Corolla) and three names overran 63 characters
    ("Curb5__mc_curb", ("Ben_Truck", "Corolla", "Patrol_")),
    ("Vigil__meadowlark_circle_night__meadowlark_circle_storm", ("White_Sedan", "Vigil_Thermos")),
    ("AtHome__meadowlark_circle__meadowlark_circle_storm", ("Home_",)),
)


def _group_tagged(groups):
    """Parent each group's parts under its tagged empty (Blender only; the
    audits' recorder has no scene, and records the parts as they are)."""
    try:
        import bpy
        for empty_name, prefixes in groups:
            empty = bpy.data.objects.new(empty_name, None)
            bpy.context.scene.collection.objects.link(empty)
            for obj in list(bpy.data.objects):
                if obj is not empty and obj.parent is None and obj.name.startswith(prefixes):
                    obj.parent = empty
    except Exception:
        pass


def main():
    clear_scene()
    build_street()
    build_lots()
    build_sprinklers()
    build_vigil()
    build_water_tower()
    build_henderson_2026_09()
    build_home_cars_2026_11()
    build_horizon()
    _group_tagged(VIEW_GROUPS)
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/meadowlark_circle.glb"))
    print(f"\n[build_meadowlark_circle] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
