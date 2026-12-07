"""cabin_road — the road to Tem's cabin, Oregon coast (vol7's ~20
road scenes, split off louisiana_road 2026-08-03: the prose is "the
switchbacks above the third creek crossing where the asphalt gave
out and the gravel started," Sitka stands, alders, cedars — nothing
a Louisiana swamp road can play).

Hero features: the asphalt-to-gravel transition line, the creek
crossing (culvert pipe under the roadbed, water band, mossed
stones), the switchback bend climbing away right, dense Sitka
spruce + cedar walls with alder lightening the lower story, the
clearing gap ahead where the cabin's smoke would hang, roadside
ferns, a leaning mile marker, coastal mist.

Coordinate frame: Blender Z-up. y=0 south (camera, downhill end);
+Y climbs north: asphalt → transition (y≈6) → gravel → creek
crossing (y≈10) → switchback bend (y≈15, road curves east) →
treewall/clearing gap. Grade suggested by raising the far roadbed.
glTF export remaps to Godot (x, z, -y).

Vantage wired in Background3D.CAMERA_PRESETS:
  cabin_road — on the asphalt looking N up the climb: transition
  line, creek, the bend, the Sitka walls.

DRAFT 3 (2026-09-19, lore/_VISUAL_PROGRAM.md §3 backgrounds pass, 8
placements). The stand was already draft-4 trees; the ROAD was not.
  · the gravel climbs on a continuous GRADE — four road prisms whose
    tops slope (0.06 → 1.05 m over y 6..20), the bend and the upper
    run yawed north-east — instead of four stepped slabs with 20–40 cm
    risers between them;
  · the culvert sits at creek level (pipe centre z 0, half below the
    duff, water through it) under the fill, with a concrete headwall
    at each mouth and a delineator post on each shoulder; the rust
    fan below the west mouth on the creek bed;
  · the creek stones are noise blobs with moss-cap blobs, not boxes;
  · the ferns are the kit's sword ferns (make_fern: arching blade
    prisms round a crown) — ten of them, not six stacks of bars;
  · the mile marker LEANS (a rot box) and wears a cap; the county's
    PAVEMENT ENDS diamond on a post at the transition;
  · exterior WEAR on the grade: the parking fan and the washboard
    strips as sheets that FOLLOW the slope (prisms), the wet band
    where the culvert crossing sweats, puddles standing in the tire
    lines on the asphalt, a fallen alder branch on the west shoulder.
Draft 4 targets: an embankment (fill slopes) either side of the
crossing so the culvert headwalls have a bank to stand in; the ditch
along the east shoulder (make_ditch_field); bark on the near Sitka
trunks (a lathe with ridges); a second mile marker down the asphalt;
the drone worker's shadow on the gravel; Deck: shot_establish_b from
the bend and the preset from the asphalt, for the grade's read.
"""
import os, sys, contextlib
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
_LOC = os.path.dirname(os.path.abspath(__file__))
if _LOC not in sys.path: sys.path.insert(0, _LOC)
from _props.geometry import clear_scene, make_box, make_cyl, make_blob, make_lathe, make_prism, make_rot_box, make_tube, export_glb, shade_smooth

COL_ASPHALT = (0.24, 0.24, 0.25, 1.0)   # wet coastal asphalt
COL_GRAVEL = (0.52, 0.48, 0.42, 1.0)
COL_GRAVEL_DK = (0.44, 0.40, 0.35, 1.0)
COL_SHOULDER = (0.36, 0.34, 0.28, 1.0)
COL_FERN = (0.24, 0.40, 0.24, 1.0)
COL_MOSS = (0.28, 0.42, 0.24, 1.0)
COL_SITKA = (0.12, 0.22, 0.16, 1.0)     # dense dark conifer
COL_SITKA_LT = (0.16, 0.28, 0.19, 1.0)
COL_CEDAR = (0.18, 0.30, 0.18, 1.0)
COL_ALDER = (0.38, 0.48, 0.30, 1.0)     # lighter lower story
COL_TRUNK = (0.30, 0.24, 0.18, 1.0)
COL_ALDER_BARK = (0.62, 0.62, 0.58, 1.0)
COL_CREEK = (0.30, 0.38, 0.40, 1.0)
COL_CREEK_FOAM = (0.72, 0.76, 0.76, 1.0)
COL_CULVERT = (0.46, 0.46, 0.44, 1.0)
COL_MIST = (0.72, 0.76, 0.76, 0.35)
COL_SKY = (0.66, 0.70, 0.70, 1.0)       # coastal gray-bright


# The grade: the gravel's top surface along y (piecewise linear).
GRADE = ((6.0, 0.06), (10.0, 0.32), (14.0, 0.55))
ROAD_T = 0.10   # fill thickness under the running surface


def z_top(y):
    for (y0, z0), (y1, z1) in zip(GRADE, GRADE[1:]):
        if y0 <= y <= y1:
            return z0 + (z1 - z0) * (y - y0) / (y1 - y0)
    return GRADE[0][1] if y < GRADE[0][0] else GRADE[-1][1]


def road_prism(name, y0, y1, ztop0, ztop1, cx, width, col, yaw=0.0):
    """A road section as a prism along X: its top slopes from ztop0
    at y0 to ztop1 at y1, ROAD_T thick. Consecutive sections share
    their edge z, so the climb has no risers."""
    cy = (y0 + y1) / 2.0
    h = (y1 - y0) / 2.0
    poly = [(-h, ztop0 - ROAD_T), (h, ztop1 - ROAD_T), (h, ztop1), (-h, ztop0)]
    make_prism(name, (cx, cy, 0.0), poly, width, col, axis="X", yaw=yaw)


def road_sheet(name, y0, y1, cx, width, col, lift=0.004, thick=0.006):
    """A wear sheet that FOLLOWS the grade: a thin parallelogram prism
    riding `lift` above the surface between y0 and y1 (a flat disc
    on a 6 % slope floats at one edge and sinks at the other)."""
    cy = (y0 + y1) / 2.0
    h = (y1 - y0) / 2.0
    a, b = z_top(y0) + lift, z_top(y1) + lift
    make_prism(name, (cx, cy, 0.0), [(-h, a), (h, b), (h, b + thick), (-h, a + thick)], width, col, axis="X")


def build_road():
    # GROUND (2026-08-09): full forest-floor plane under everything —
    # the road used to float in a void past the tree trunks. Oregon
    # duff: dark red-brown, unlike louisiana's green swamp floor.
    make_box("Forest_Floor", (0.0, 60.0, -0.012), (300.0, 420.0, 0.02),
             (0.16, 0.13, 0.10, 1.0))
    # Asphalt approach runs BEHIND the camera too — the road arrives
    # from somewhere (was a 6m stub starting at the lens).
    make_box("Asphalt", (0.0, -27.0, 0.0), (4.6, 66.0, 0.06), COL_ASPHALT)
    make_box("Asphalt_Patch", (0.6, 4.6, 0.035), (1.2, 0.9, 0.02), (0.20, 0.20, 0.21, 1.0))
    # THE TRANSITION — where the asphalt gives out
    make_box("Transition_Lip", (0.0, 5.9625, 0.045), (4.6, 0.075, 0.03), COL_GRAVEL_DK)   # up to the gravel's edge at y 6.0, not over it (2026-09-24)
    # DRAFT 3: the gravel climbs on a continuous grade (road_prism) —
    # four slabs stepped 20–40 cm at each joint until now.
    road_prism("Gravel_0", 6.0, 10.0, z_top(6.0), z_top(10.0), 0.0, 4.4, COL_GRAVEL)
    road_prism("Gravel_1", 10.0, 14.0, z_top(10.0), z_top(14.0), 0.4, 4.2, COL_GRAVEL)
    # The switchback: the bend swings east and up (yawed prisms; the
    # yaw is negative so +Y turns toward +X)
    # The bend's near end meets Gravel_1's far end (0.4, 14.0); the
    # upper run starts where the bend ends. sin/cos of the yaw place
    # the centres along the heading.
    sn, cs = 0.4794, 0.8776
    road_prism("Gravel_Bend", 14.0 + 1.8 * cs - 1.8, 14.0 + 1.8 * cs + 1.8, 0.55, 0.82, 0.4 + 1.8 * sn, 5.0, COL_GRAVEL_DK, yaw=-0.50)
    # (the prism's y-span is only its length; the centre carries it)
    road_prism("Gravel_Upper", 14.0 + 3.6 * cs + 1.6 * cs - 1.6, 14.0 + 3.6 * cs + 1.6 * cs + 1.6, 0.82, 1.05,
               0.4 + 3.6 * sn + 1.6 * sn, 4.4, COL_GRAVEL, yaw=-0.50)
    # Soft shoulders (to the crossing; the headwalls take over there)
    for sx in (-2.6, 2.6):
        make_box(f"Shoulder_{sx:+.1f}", (sx, 4.75, 0.02), (0.8, 9.5, 0.05), COL_SHOULDER)


def build_creek():
    """The creek crossing at y≈10: water band under the roadbed,
    culvert mouths both sides, mossed stones. DRAFT 3: the pipe at
    creek level (centre z 0) with a headwall each side; the stones
    are blobs."""
    make_box("Creek_W", (-6.0, 10.0, 0.02), (6.0, 1.6, 0.05), COL_CREEK)
    make_box("Creek_E", (6.0, 10.0, 0.02), (6.0, 1.6, 0.05), COL_CREEK)
    make_box("Creek_Foam_W", (-4.2, 10.15, 0.06), (1.2, 0.5, 0.02), COL_CREEK_FOAM)
    make_box("Creek_Foam_E", (3.9, 10.2, 0.06), (1.0, 0.4, 0.02), COL_CREEK_FOAM)
    for sgn in (-1, 1):
        make_cyl(f"Culvert_{sgn:+d}", (sgn * 2.55, 10.0, 0.0), 0.28, 0.7, COL_CULVERT,
                 segments=10, axis='X')
        make_box(f"Culvert_Headwall_{sgn:+d}", (sgn * 2.92, 10.0, 0.25), (0.14, 1.30, 0.75), (0.56, 0.56, 0.53, 1.0))
        make_box(f"Culvert_Headwall_Cap_{sgn:+d}", (sgn * 2.92, 10.0, 0.645), (0.18, 1.34, 0.04), (0.60, 0.60, 0.57, 1.0))
    stones = [(-3.6, 9.4, 0.30), (-4.8, 10.5, 0.42), (3.4, 9.6, 0.34), (4.6, 10.6, 0.28)]
    for i, (px, py, s) in enumerate(stones):
        make_blob(f"Creek_Stone_{i}", (px, py, s * 0.42), s * 0.72, (0.44, 0.44, 0.42, 1.0),
                  noise=0.22, seed=41 + i, squash=0.72)
        make_blob(f"Creek_Stone_{i}_Moss", (px + 0.04, py - 0.03, s * 0.80), s * 0.52, COL_MOSS,
                  noise=0.18, seed=61 + i, squash=0.35)


def _conifer(prefix, px, py, h, col):
    # 2026-08-04: was three stacked CUBES on a pole — a Minecraft
    # tree on the game's Oregon road. Now a real spruce silhouette
    # (tapered trunk + stacked cones) from _props.trees.
    from _props.trees import make_conifer
    make_conifer(prefix, px, py, h, col, COL_TRUNK)


def build_forest():
    """The Sitka stand: tall dark walls both sides, cedar mixed in,
    alder lightening the road edge, ferns at the shoulders."""
    west = [(-4.5, 2.0, 7.5), (-5.5, 5.5, 9.0), (-4.8, 8.0, 8.0), (-5.8, 12.0, 9.5),
            (-4.6, 15.0, 8.5), (-6.5, 18.0, 10.0), (-7.5, 8.5, 9.0), (-8.0, 14.0, 10.0)]
    east = [(4.6, 1.5, 8.0), (5.6, 4.5, 9.5), (4.9, 7.5, 8.5), (6.0, 12.5, 9.0),
            (7.5, 9.0, 10.0), (8.2, 15.5, 9.5), (7.0, 20.0, 10.5), (-0.6, 20.2, 9.0)]
    for i, (px, py, h) in enumerate(west):
        _conifer(f"SitkaW_{i}", px, py, h, COL_SITKA if i % 3 else COL_CEDAR)
    for i, (px, py, h) in enumerate(east):
        _conifer(f"SitkaE_{i}", px, py, h, COL_SITKA_LT if i % 3 else COL_SITKA)
    # Alders at the road edge: pale trunks, light crowns
    for i, (px, py) in enumerate([(-3.2, 4.0), (3.3, 6.5), (-3.4, 13.0), (3.0, 12.0)]):
        # 2026-08-04: alder crowns were cylinders (the sitkas got
        # real silhouettes earlier the same day; these were missed in
        # the same file). Broadleaf now — pale trunk kept via look.
        from _props.trees import make_broadleaf
        make_broadleaf(f"Alder_{i}", px, py, 4.4, COL_ALDER,
                       COL_ALDER_BARK, crown=0.30)
    # Ferns along the shoulders
    # DRAFT 3: the kit's sword ferns (arching blade prisms round a
    # crown); ten along both shoulders, the near ones larger. Off the
    # shoulder slabs (x beyond ±3.0) so the crowns stand on the duff.
    from _props.trees import make_fern
    ferns = [(-3.35, 1.5, 0.62), (3.35, 3.0, 0.58), (-3.4, 7.2, 0.55), (3.5, 8.4, 0.5),
             (-3.5, 11.6, 0.52), (3.3, 13.2, 0.48), (-3.45, 4.6, 0.5), (3.45, 0.6, 0.6),
             (-3.6, 13.9, 0.46), (3.6, 5.8, 0.54)]
    for i, (px, py, fh) in enumerate(ferns):
        make_fern(f"Fern_{i}", px, py, h=fh, col=COL_FERN if i % 2 else (0.20, 0.36, 0.22, 1.0))
    # Leaning mile marker at the transition (DRAFT 3: it leans — a rot
    # box rolled 7° toward the road — and wears a cap)
    make_rot_box("Mile_Marker", (-2.65, 6.0, 0.545), (0.08, 0.08, 1.00), (0.86, 0.86, 0.82, 1.0), roll=0.12)
    make_rot_box("Mile_Marker_Band", (-2.65, 6.0, 0.86), (0.09, 0.09, 0.12), (0.26, 0.44, 0.30, 1.0), roll=0.12)
    make_rot_box("Mile_Marker_Cap", (-2.65, 6.0, 1.05), (0.10, 0.10, 0.03), (0.80, 0.80, 0.76, 1.0), roll=0.12)


def build_atmosphere():
    """Coastal mist hanging in the stand + the clearing gap ahead."""
    # (pass 379) the mist was two boxes: a glass crate across the road at
    # 14 m and another behind it, hard edges and all (read by render while
    # checking the winding sweep). Mist has no edges: a low bank lying on
    # the creek, drifts between the trunks either side, thin veils deeper
    # in the stand ("The mist on the cedars", ch21) — flattened blobs at
    # half the old alpha, so they add up only where they overlap.
    mist = [  # (x, y, z, radius, squash, alpha)
        (-0.5, 10.2, 0.55, 3.6, 0.16, 0.20),   # lying on the creek
        (2.2, 11.0, 0.70, 2.8, 0.18, 0.18),
        (-5.5, 13.5, 1.30, 3.4, 0.30, 0.18),   # between the trunks, west
        (5.8, 14.5, 1.50, 3.6, 0.30, 0.18),    # east
        (-1.0, 17.0, 1.10, 4.2, 0.22, 0.16),   # across the road, deeper
        (3.0, 20.0, 2.40, 4.6, 0.30, 0.16),
        (-6.5, 21.0, 3.20, 4.0, 0.34, 0.14),   # up in the boughs
        (7.0, 23.0, 3.80, 4.4, 0.34, 0.14),
        (0.5, 25.0, 2.00, 5.5, 0.30, 0.16),    # the far veil before the bend
    ]
    for k, (mx, my, mz, mr, msq, ma) in enumerate(mist):
        shade_smooth(make_blob(f"Mist_{k}", (mx, my, mz), mr, COL_MIST[:3] + (ma,),
                               noise=0.24, seed=40 + k, squash=msq, rings=6, segments=12))
    # The clearing gap — a lighter break in the treewall where the
    # road disappears toward the cabin
    # (pass 478) the "clearing glow" was a pale 3.4 x 5 m panel standing
    # across the road's end — it read as a sign board. The road now runs on
    # past the bend into the stand (build_stand_2026_11); the gap is the
    # corridor of sky over it.
    # (Sky wall deleted 2026-08-04 — it stood between the camera
    # and the new far bands, occluding the horizon it faked.
    # The sky is the .tscn environment's job.)


def build_drones_2026_08():
    """ONEIRONAUTICS WORK-DRONES (user 2026-08-12: "the drones in
    land of milk and honey factor in heavily").

    Canon this stages: "The drones came in off the bluff in the last
    hour before dawn" (ch2) and "The salal had been pruned back from
    the trail edges; the cuts were fresh. The foundation's drones
    had been..." (ch12). So the road shows BOTH — the machines
    themselves in the air over the stand, and the evidence of their
    work along the shoulder, which is the part a walker notices.
    """
    from _props.drones import make_drone_flight, make_drone

    # A skein coming in over the stand, off the bluff (west), holding
    # north up the climb. High and small: three amber eyes above the
    # treeline, the way Lena registers them — always somewhere.
    make_drone_flight("Drone_Skein", -6.0, 26.0, 13.5, n=3,
                      spread=11.0, climb=2.2)
    # One working low over the shoulder brush, arm deployed — this is
    # the one the player can actually read as a machine.
    # Over the ROAD, not in the Sitka stand (the audit caught it
    # 1.27m inside SitkaE_3 once composite props began
    # recording): the shoulder ends at x=3.2, trees start past it.
    make_drone("Drone_Worker", 1.9, 12.5, 5.1, arm_down=True)

    # THE EVIDENCE: fresh-cut salal stubs where the drones pruned the
    # trail edge back. Pale cut faces against the dark leaf mass —
    # tiny, but it is the detail the prose actually describes.
    for i, (sx, sy) in enumerate(((3.05, 6.0), (3.15, 8.4), (3.0, 10.9),
                                  (-3.05, 7.2), (-3.15, 12.9),
                                  (-3.0, 15.4))):
        make_box(f"SalalCut_{i}_Mass", (sx, sy, 0.34),
                 (0.55, 0.85, 0.68), COL_FERN)
        # the sheared plane, lighter — a fresh cut reads as a highlight
        make_box(f"SalalCut_{i}_Face", (sx, sy, 0.685),
                 (0.52, 0.80, 0.02), (0.52, 0.60, 0.38, 1.0))
        make_box(f"SalalCut_{i}_Trim", (sx + (0.30 if sx > 0 else -0.30),
                                        sy - 0.25, 0.09),
                 (0.34, 0.40, 0.14), (0.34, 0.42, 0.26, 1.0))


def build_road_history_2026_08():
    """D2 · the road's history (queued in the cabin ledger row).

    A dead-end forest road to one cabin wears in a specific way:
    almost nobody drives it, so the asphalt keeps its centerline
    only in FRAGMENTS (the county painted it once, in the
    eighties, and never came back); the two tire lines are
    darker where the same one truck has run for decades; the
    gravel turn gets a compacted fan and one old oil shadow where
    Tem parks; and the forest works constantly at the margins —
    needle drift over the shoulder edges, moss in the asphalt
    seam, the culvert's rust fan below its mouth.
    """
    line_paint = (0.72, 0.68, 0.52, 1.0)   # decades-old yellow
    tire = (0.155, 0.155, 0.165, 1.0)      # lane lines, darker
    needle = (0.30, 0.22, 0.14, 1.0)
    moss = (0.26, 0.34, 0.20, 1.0)
    oil = (0.10, 0.10, 0.11, 1.0)
    rust = (0.42, 0.26, 0.16, 1.0)
    # Centerline fragments — five short pieces of what was a line.
    for fi, (fy, fl) in enumerate(((-22.0, 1.8), (-14.5, 1.1), (-6.0, 2.2),
                                   (0.5, 0.8), (4.2, 1.4))):
        make_box("Road_LineFrag_%d" % fi, (0.02, fy, 0.033), (0.10, fl, 0.004),
                 line_paint)
    # The two tire lines: one truck, decades. They swing with the
    # road toward the gravel bend.
    for sgn in (-1, 1):
        make_box("Road_TireLine_%+d_A" % sgn, (sgn * 0.80, -12.0, 0.032),
                 (0.34, 34.0, 0.004), tire)
        make_box("Road_TireLine_%+d_B" % sgn, (sgn * 0.80 + 0.25, 5.1, 0.033),
                 (0.34, 1.7, 0.004), tire)
        # (DRAFT 3: the ruts continue up the gravel as sheets on the
        # grade — the old 4.5 m boxes lay buried inside the fill)
        road_sheet("Gravel_Rut_%+d" % sgn, 6.2, 13.6, sgn * 0.80 + 0.22, 0.34, COL_GRAVEL_DK, lift=0.003, thick=0.005)
    # The parking fan at the gravel turn + the one oil shadow.
    # (DRAFT 3: sheets that follow the grade — a flat disc on the
    # slope floated at one edge and sank at the other)
    road_sheet("Gravel_ParkFan", 10.1, 13.0, 0.3, 2.8, (0.44, 0.40, 0.36, 1.0), lift=0.004)
    make_cyl("Gravel_OilShadow", (0.45, 11.8, z_top(11.8) + 0.014 + 0.1161), 0.28, 0.006, oil, segments=8)
    # Needle drift over the shoulder edges — the forest reclaiming.
    for ni, (nx, ny, nl) in enumerate(((2.9, -2.0, 7.0), (-2.9, 2.5, 6.0),
                                       (2.85, -16.0, 8.0), (-2.85, -12.0, 5.0))):
        make_box("Road_NeedleDrift_%d" % ni, (nx, ny, 0.035), (0.55, nl, 0.012),
                 needle)
    # Moss in the asphalt's center seam on the darkest stretch.
    make_box("Road_MossSeam", (0.0, -18.0, 0.034), (0.06, 6.0, 0.006), moss)
    # The culvert's rust fan below its west mouth, on the creek bed.
    make_box("Culvert_RustFan", (-3.28, 10.05, 0.051), (0.5, 0.65, 0.01), rust)


def build_draft3_2026_09():
    """DRAFT 3 (2026-09-19) · the road's furniture and its wear on the
    grade — see the module docstring."""
    white = (0.90, 0.90, 0.86, 1.0)
    # PAVEMENT ENDS: the county's diamond on a steel post, east
    # shoulder, forty metres of warning it never needed
    make_lathe("RoadSign_Post", (2.85, 3.6, 0.045), [(0.035, 0.0), (0.035, 2.0), (0.0, 2.0)], (0.42, 0.42, 0.44, 1.0), segments=8)
    make_rot_box("RoadSign_Face", (2.85, 3.6, 1.72), (0.62, 0.02, 0.62), (0.84, 0.70, 0.18, 1.0), roll=0.0, pitch=0.0, yaw=0.0)
    make_box("RoadSign_Rim", (2.85, 3.585, 1.72), (0.50, 0.005, 0.50), (0.20, 0.18, 0.12, 1.0))
    # Delineator posts at the crossing, one each shoulder
    # (the east one stands NORTH of the crossing: at 9.1 it stood
    # between shot_insert_stones and its stone)
    for sgn, dy, dz in ((-1, 9.1, 0.045), (1, 10.9, 0.0)):
        make_lathe(f"Delineator_{sgn:+d}", (sgn * 2.7, dy, dz), [(0.03, 0.0), (0.03, 1.10), (0.036, 1.10), (0.036, 1.22), (0.0, 1.22)], white, segments=7)
        make_box(f"Delineator_Band_{sgn:+d}", (sgn * 2.7 - sgn * 0.036, dy, dz + 1.02), (0.008, 0.06, 0.07), (0.90, 0.46, 0.14, 1.0))
    # WEAR on the grade: washboard where the trucks brake for the bend,
    # the wet band where the crossing sweats through the fill
    for wi in range(5):
        road_sheet(f"Gravel_Washboard_{wi}", 12.3 + wi * 0.34, 12.42 + wi * 0.34, 0.4, 3.6, COL_GRAVEL_DK, lift=0.009, thick=0.008)
    road_sheet("Gravel_Wet_Band", 9.55, 10.45, 0.0, 4.3, (0.40, 0.37, 0.32, 1.0), lift=0.005)
    # Puddles standing in the tire lines on the wet asphalt
    for pi, (px, py, pr) in enumerate(((-0.8, -9.0, 0.36), (0.85, -3.0, 0.30), (-0.75, 2.4, 0.40), (0.8, -17.5, 0.34))):
        make_cyl(f"Road_Puddle_{pi}", (px, py, 0.037), pr, 0.004, (0.50, 0.54, 0.56, 1.0), segments=10)
    # A fallen alder branch on the west shoulder, bark pale, the
    # break end raw
    make_tube("Branch_West", [(-3.05, 2.2, 0.10), (-2.75, 2.9, 0.09), (-2.6, 3.5, 0.13)], 0.045, COL_ALDER_BARK, segments=6)
    make_tube("Branch_West_Fork", [(-2.75, 2.9, 0.09), (-2.95, 3.3, 0.16)], 0.025, COL_ALDER_BARK, segments=5)


FT_X, FT_Y, FT_DZ = -3.7, -8.2, 0.05     # Finn's truck: cab origin on the pull-out, how high the pad lifts it
# (pass 602) ONE TRUCK, ONE PAINT. Finn's Toyota is grey-green in the cabin's clearing
# (build_cabin_interior Toyota_Truck) and at Board Lords' curb, and was a sun-faded RED here
# and outside Lena's window — the same truck in two colours, a cut apart. The text gives it
# none ("an older Toyota that had belonged to Finn's grandfather"). The clearing's, which
# thirty scenes see, wins. (The names keep "RED": other files import them.)
FINN_RED = (0.44, 0.48, 0.42, 1.0)
FINN_RED_DK = (0.34, 0.37, 0.32, 1.0)


def build_finn_truck_2026_10():
    """FINN'S TRUCK (2026-10-09). vol7 ch2: "The truck was an older Toyota
    that had belonged to Finn's grandfather" ... "the radio in the back of
    the truck — the shortwave receiver from his grandfather — turned
    itself on ... The hum came through the canvas of the duffel" ...
    "He stopped the truck on the small gravel shoulder at the bend of the
    road where the alders thinned ... looking through the windshield at
    the rain coming down through the alders. The crow on the dashboard
    tilted its head at him ... He put the duffel back on the seat beside
    the crow." That cab rendered in Ben's green pickup on a Texas
    turnout (vehicle_cab), and Finn's duffel rode in Ben's truck through
    every vol6 scene. Now the truck is here, on a gravel pull-out off the
    approach BEHIND the road preset's camera (the cabin_road scenes do
    not see it), looking up the road at the transition, the crossing and
    the stand. Its cab is vehicle_cab's run through plan.shifted in
    Finn's colours; the duffel, the cloth, the charred wood and the
    shortwave's antenna on the seat, the crow on the dash, rain on the
    glass. Preset `cabin_road_truck`; its markers are suffixed.
    (It faces uphill — shifted does not rotate; draft 2: turn it.)"""
    import build_vehicle_cab as VC
    from _props.plan import shifted
    from _props.creatures import make_crow
    tx, ty, dz = FT_X, FT_Y, FT_DZ
    # the pull-out: gravel off the asphalt's west edge, a puddle in it
    make_box("Pullout_Gravel", (tx - 0.1, ty - 0.4, 0.025), (2.9, 8.6, 0.05), COL_GRAVEL)
    make_box("Pullout_Puddle", (tx + 0.9, ty + 4.0, 0.0505), (0.9, 0.6, 0.001), (0.36, 0.40, 0.44, 1.0))
    with shifted(vars(VC), tx, ty, prefix="FinnTruck_", dz=dz, extra=("make_blob", "make_wedge"),
                 TRUCK_GREEN=FINN_RED, TRUCK_GREEN_DK=FINN_RED_DK, SEAT=(0.36, 0.32, 0.28, 1.0),
                 SEAT_DK=(0.28, 0.25, 0.22, 1.0)):
        VC.build_truck_exterior()
        VC.build_cab_shell()
        VC.build_dash()
        VC.build_seats()
        # (pass 590) the duffel on the passenger seat. VC.build_finn_duffel()
        # also laid the cloth open with the wood on it, in every scene the cab
        # is in; the text unwraps it once: "He pulled the duffel onto his lap.
        # He unwrapped the cloth ... He wrapped it back in the cloth" (ch2_morning
        # n157-159). The cloth and the wood are that view's (cabin_road_truck_wood).
        VC.make_box("Duffel", (0.50, 0.15, 1.035), (0.34, 0.26, 0.21), (0.32, 0.36, 0.30, 1.0))
        VC.make_box("Duffel_Strap", (0.50, 0.15, 1.1425), (0.36, 0.05, 0.005), (0.24, 0.26, 0.22, 1.0))
        WD = "__cabin_road_truck_wood"
        VC.make_box("Duffel_Cloth" + WD, (0.50, 0.15, 1.147), (0.22, 0.18, 0.004), (0.78, 0.74, 0.66, 1.0))
        VC.make_box("Charred_Wood" + WD, (0.50, 0.15, 1.162), (0.076, 0.028, 0.026), (0.10, 0.08, 0.07, 1.0))
        VC.make_box("Charred_Wood_Ember_Line" + WD, (0.50, 0.15, 1.1755), (0.05, 0.004, 0.001), (0.36, 0.20, 0.10, 1.0))
        # the shortwave in the duffel: its antenna out of the zip, a knob at the opening
        VC.make_tube("Shortwave_Radio_Antenna", [(0.58, 0.20, 1.14), (0.62, 0.24, 1.32), (0.66, 0.27, 1.46)], 0.004, (0.70, 0.70, 0.72, 1.0), segments=4)
        VC.make_box("Shortwave_Radio_Corner", (0.60, 0.20, 1.138), (0.10, 0.06, 0.012), (0.20, 0.18, 0.16, 1.0))
        VC.make_cyl("Shortwave_Radio_Knob", (0.56, 0.205, 1.148), 0.012, 0.01, (0.80, 0.78, 0.70, 1.0), segments=8)
        # rain on the windshield, outside the glass
        import random as _r
        rnd = _r.Random(7)
        for i in range(34):
            VC.make_box(f"Rain_Streak_{i}", (rnd.uniform(-0.82, 0.82), 1.5785, rnd.uniform(1.24, 1.66)), (0.005, 0.002, rnd.uniform(0.04, 0.14)), (0.80, 0.86, 0.92, 0.45))
    make_crow("FinnTruck_Crow", tx + 0.32, ty + 1.24, 1.18 + dz + 0.002, facing=1.0, scale=0.75)
    # the alders thinning round the pull-out, a Sitka behind
    from _props.trees import make_broadleaf, make_fern
    for i, (px, py) in enumerate(((-6.4, -11.5), (-6.8, -6.0), (2.9, -9.5), (3.2, -4.0))):
        make_broadleaf(f"Alder_Pullout_{i}", px, py, 4.2, COL_ALDER, COL_ALDER_BARK, crown=0.30)
    for i, (px, py, h) in enumerate(((-8.5, -14.0, 9.0), (-9.0, -4.5, 8.5), (5.8, -12.0, 9.5), (5.4, -2.5, 8.0))):
        _conifer(f"Sitka_Pullout_{i}", px, py, h, COL_SITKA if i % 2 else COL_CEDAR)
    for i, (px, py, fh) in enumerate(((-5.6, -3.6, 0.5), (-5.7, -12.8, 0.55), (2.8, -7.0, 0.5))):
        make_fern(f"Fern_Pullout_{i}", px, py, h=fh, col=COL_FERN)


KAI_COL = (0.20, 0.27, 0.40, 1.0)        # (pass 590/602) the text gives Kai's truck no make or colour: a dark blue, so it is
KAI_COL_DK = (0.14, 0.19, 0.29, 1.0)     # neither Finn's grey-green nor the red Ford in the clearing


@contextlib.contextmanager
def _suffixed(g, suffix, skip=()):
    """Inside a `shifted` block: every make_* in `g` gets `suffix` on its
    part name (a view tag), and a part whose name starts with one of
    `skip` is not built."""
    saved = {n: f for n, f in g.items() if n.startswith("make_") and callable(f)}

    def wrap(f):
        def w(name, *a, **k):
            if name.startswith(tuple(skip)):
                return None
            return f(name + suffix, *a, **k)
        return w
    for n, f in saved.items():
        g[n] = wrap(f)
    try:
        yield
    finally:
        g.update(saved)


def build_kai_truck_2026_12():
    """KAI'S TRUCK (pass 590). The cab view was built for vol7 ch2 — Finn's
    grandfather's Toyota, the crow on the dashboard, the duffel and the
    shortwave on the seat — and three other drives were staged in it:
    - ch5_cabin n94-116 IS Finn's truck ("Finn's truck was at the curb. They
      got in. The crow stayed on Finn's shoulder") with Kai in the passenger
      seat: preset cabin_road_truck_two strips the dash crow and the duffel.
    - ch10_cabin n37-75: "Per's wooden box was on the bench seat between them
      in the truck. Kai drove." Forty lines of Per's confession with Finn's
      crow on the dash.
    - ch16_eight n108-110: "They went down to Kai's truck ... Kai turned the
      engine ... as the headlights pushed through."
    So Kai's truck stands on the same pull-out, its parts tagged ct_kai
    (cabin_road_truck_kai, _kai_night; those presets strip FinnTruck_): the
    same cab run again in another paint, a BENCH for the two buckets and the
    console, no phone cradle, nothing in the bed, and — by day, ch10 — Per's
    box on the bench between them ("about a foot long and six inches deep,
    with a hinged lid. The box was old", ch10_cabin n24).
    Draft N+1: the truck is parked for every line of a drive; the make (the
    text names none) is the cab's."""
    import build_vehicle_cab as VC
    from _props.plan import shifted
    tx, ty, dz = FT_X, FT_Y, FT_DZ
    g = vars(VC)
    seat, seat_dk = (0.30, 0.31, 0.33, 1.0), (0.23, 0.24, 0.26, 1.0)
    with shifted(g, tx, ty, prefix="KaiTruck_", dz=dz, extra=("make_blob", "make_wedge"),
                 TRUCK_GREEN=KAI_COL, TRUCK_GREEN_DK=KAI_COL_DK, SEAT=seat, SEAT_DK=seat_dk):
        with _suffixed(g, "__ct_kai", skip=("Phone", "Cooler", "Bed_Rope", "Truck_Toolbox")):
            VC.build_truck_exterior()
            VC.build_cab_shell()
            VC.build_dash()
            VC.make_chamfer_box("Bench_Base", (0.0, 0.15, 0.67), (1.54, 0.55, 0.42), seat, chamfer=0.05)
            VC.make_chamfer_box("Bench_Back", (0.0, -0.18, 1.23), (1.54, 0.12, 0.70), seat, chamfer=0.04)
            VC.make_box("Bench_Bolster", (0.0, 0.15, 0.905), (1.54, 0.55, 0.05), seat_dk)
            for sgn, nm in ((-1, "Driver"), (1, "Passenger")):
                VC.make_box(f"Bench_Headrest_{nm}", (sgn * 0.46, -0.18, 1.645), (0.28, 0.10, 0.13), seat_dk)
                VC.make_cyl(f"Bench_Headrest_Post_{nm}", (sgn * 0.46, -0.18, 1.585), 0.008, 0.01, VC.CHROME, segments=6)
                VC.make_box(f"Seatbelt_Buckle_{nm}", (sgn * 0.20, 0.05, 0.955), (0.04, 0.10, 0.05), (0.14, 0.14, 0.15, 1.0))
            VC.make_chamfer_box("Rear_Bench_Base", (0.0, -0.90, 0.66), (1.70, 0.50, 0.40), seat, chamfer=0.05)
            VC.make_chamfer_box("Rear_Bench_Back", (0.0, -1.21, 1.21), (1.70, 0.12, 0.70), seat, chamfer=0.04)
            VC.make_box("Rear_Bench_Bolster", (0.0, -0.90, 0.885), (1.70, 0.50, 0.05), seat_dk)
            # a bench has no console: the shift is on the column
            VC.make_cyl("Column_Shift_Arm", (-0.36, 0.86, 1.005), 0.007, 0.17, VC.CHROME, axis="X", segments=6)
            VC.make_cyl("Column_Shift_Knob", (-0.265, 0.86, 1.005), 0.016, 0.03, (0.16, 0.15, 0.14, 1.0), axis="X", segments=8)
            import random as _r
            rnd = _r.Random(11)
            for i in range(34):
                VC.make_box(f"Rain_Streak_{i}", (rnd.uniform(-0.82, 0.82), 1.5785, rnd.uniform(1.24, 1.66)), (0.005, 0.002, rnd.uniform(0.04, 0.14)), (0.80, 0.86, 0.92, 0.45))
        # Per's box, by day (ch10): on the bench between them
        PB = "__cabin_road_truck_kai"
        # (pass 603) THE SAME BOX as on the bench by Hans's back door, where he picks it up
        # twenty lines earlier (build_hans_bakery_back_kitchen.build_pers_box_2026_08: body
        # the lid a hair proud, its wood and brass). Pass 590 built a
        # wider, darker one of its own.
        wood, wood_dk, brass = (0.52, 0.40, 0.28, 1.0), (0.40, 0.30, 0.20, 1.0), (0.62, 0.52, 0.30, 1.0)
        # (pass 604) at the size the bowl fits in: 0.305 long, 0.27 wide, 0.155 deep.
        VC.make_box("Per_Box" + PB, (0.0, 0.17, 0.93 + 0.0775), (0.27, 0.305, 0.155), wood)
        VC.make_box("Per_Box_Lid" + PB, (0.0, 0.17, 0.93 + 0.155 + 0.011), (0.28, 0.315, 0.022), wood_dk)
        for hi, hy in enumerate((-0.08, 0.08)):
            VC.make_box(f"Per_Box_Hinge_{hi}" + PB, (-0.142, 0.17 + hy, 0.93 + 0.150), (0.014, 0.030, 0.020), brass)
        VC.make_box("Per_Box_Clasp" + PB, (0.140, 0.17, 0.93 + 0.132), (0.010, 0.035, 0.030), brass)


def main():
    clear_scene()
    build_road()
    build_creek()
    build_forest()
    build_atmosphere()
    build_drones_2026_08()
    build_road_history_2026_08()
    build_draft3_2026_09()
    build_finn_truck_2026_10()
    build_kai_truck_2026_12()
    build_stand_2026_11()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/cabin_road.glb"))
    print(f"\n[build_cabin_road] exporting to {out}")
    build_horizon_2026_08()
    export_glb(out)



def build_stand_2026_11():
    """THE STAND (pass 478, draft 4 of the forest). The prose is a Sitka
    stand — "dense Sitka spruce + cedar walls", "The mist on the cedars"
    (ch21) — and the road climbs through it to the clearing. The stand was
    sixteen trees 7.5-10.5 m tall, one deep each side: past their trunks a
    flat plain and the horizon showed, the far bands 7 m high under it all.
    Now the stand is rows deep: mature Sitka and cedar 24-36 m out to ~45 m
    from the road both sides, young hemlock and spruce in the gaps (crowns
    from ~1.5 m), salal and huckleberry under them — pruned back from the
    road's edge ("The salal had been pruned back from the road", ch12) —
    and the gravel runs on past the bend into the trees.
    NEXT: moss on the near trunks; nurse logs; the canopy's light shafts
    on a misty morning (ch17 dawn)."""
    import math, random
    from _props.trees import make_conifer
    from _props.geometry import join_prefix
    rnd = random.Random(478)
    sn, cs = 0.4794, 0.8776
    # the road runs on past the bend, rising into the stand
    road_prism("Gravel_Upper_2", 14.0 + 12.8 * cs - 6.0, 14.0 + 12.8 * cs + 6.0, 1.05, 1.50, 0.4 + 12.8 * sn, 4.4, COL_GRAVEL, yaw=-0.50)
    path = [(0.0, -64.0), (0.0, 14.0), (0.4 + 5.2 * sn, 14.0 + 5.2 * cs), (0.4 + 18.8 * sn, 14.0 + 18.8 * cs), (0.4 + 40.0 * sn, 14.0 + 40.0 * cs)]

    def d_road(x, y):
        best = 1e9
        for (ax, ay), (bx, by) in zip(path, path[1:]):
            dx, dy = bx - ax, by - ay
            t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
            best = min(best, math.hypot(x - (ax + dx * t), y - (ay + dy * t)))
        return best
    keep_out = [(-6.6, -13.6, -1.0, -2.6),           # Finn's pull-out and its truck
                (-9.5, 8.6, 9.5, 11.4)]              # the creek
    # the skein over the stand off the bluff (west, y ~26, 13.5 m up, spread
    # ~9 m) and the drones over the road
    drones = [(dx_, dy_) for dx_ in range(-21, 9, 3) for dy_ in (22.0, 26.0, 30.0)] + [(0.0, 12.0), (2.0, 6.0)]
    # the trees already standing at the road's edges (build_forest, the pull-out)
    standing = [(-4.5, 2.0), (-5.5, 5.5), (-4.8, 8.0), (-5.8, 12.0), (-4.6, 15.0), (-6.5, 18.0), (-7.5, 8.5), (-8.0, 14.0),
                (4.6, 1.5), (5.6, 4.5), (4.9, 7.5), (6.0, 12.5), (7.5, 9.0), (8.2, 15.5), (7.0, 20.0), (-0.6, 20.2),
                (-3.2, 4.0), (3.3, 6.5), (-3.4, 13.0), (3.0, 12.0), (-6.4, -11.5), (-6.8, -6.0), (2.9, -9.5), (3.2, -4.0),
                (-8.5, -14.0), (-9.0, -4.5), (5.8, -12.0), (5.4, -2.5)]

    def clear(x, y, r_crown, road_gap):
        if d_road(x, y) < road_gap or abs(y) > 58.0 - r_crown or abs(x) > 62.0 - r_crown:
            return False                                 # (the far bands' first ring stands at 75 m)
        if any(x0 - r_crown < x < x1 + r_crown and y0 - r_crown < y < y1 + r_crown for (x0, y0, x1, y1) in keep_out):
            return False
        if any(math.hypot(x - dx_, y - dy_) < r_crown + 4.0 for dx_, dy_ in drones):
            return False
        if any(math.hypot(x - sx_, y - sy_) < r_crown + 3.5 for sx_, sy_ in standing):
            return False
        return True
    n = 0
    for gy in range(-62, 64, 7):
        for gx in range(-46, 47, 7):
            x, y = gx + rnd.uniform(-2.5, 2.5), gy + rnd.uniform(-2.5, 2.5)
            h = rnd.uniform(24.0, 36.0)
            if not clear(x, y, 0.32 * h, 8.5):
                continue
            make_conifer(f"Stand_Tree_{n}", x, y, h, (COL_SITKA, COL_SITKA_LT, COL_CEDAR)[n % 3], COL_TRUNK)
            n += 1
    m = 0
    for i in range(170):
        x, y = rnd.uniform(-40.0, 40.0), rnd.uniform(-62.0, 62.0)
        h = rnd.uniform(4.0, 9.0)
        if not clear(x, y, 0.36 * h, 5.0):
            continue
        make_conifer(f"Stand_Young_{m}", x, y, h, ((0.17, 0.28, 0.19, 1.0), (0.20, 0.32, 0.21, 1.0))[m % 2], COL_TRUNK, skirt=0.36)
        m += 1
    k = 0
    for i in range(220):
        x, y = rnd.uniform(-34.0, 34.0), rnd.uniform(-62.0, 62.0)
        r = rnd.uniform(0.7, 1.6)
        dr = d_road(x, y)
        if dr < 3.6 + r or not clear(x, y, r, 0.0):
            continue
        make_blob(f"Stand_Salal_{k}", (x, y, r * 0.42 - 0.05), r, ((0.20, 0.32, 0.20, 1.0), (0.24, 0.36, 0.22, 1.0), (0.17, 0.27, 0.18, 1.0))[k % 3],
                  noise=0.3, seed=4780 + k, rings=4, segments=8, squash=0.6)
        k += 1
    for pfx in ("Stand_Tree", "Stand_Young", "Stand_Salal"):
        join_prefix(pfx)


def build_horizon_2026_08():
    """STUMP HUNT (locale_geometry_audit): view stopped at 22m. The
    Oregon coast road now runs into receding Sitka ridgelines on
    every side until the marine fog takes them."""
    from _props.detail import make_far_bands
    # (pass 478) forest height: at 7-18 m the bands sat under the stand's
    # crowns and the plain showed between every trunk
    make_far_bands("FarSitka", COL_SITKA,
                   [(75.0, 85.0, 26.0, 0.90), (140.0, 130.0, 30.0, 0.74),
                    (260.0, 200.0, 34.0, 0.58), (450.0, 320.0, 38.0, 0.44),
                    (760.0, 480.0, 42.0, 0.34)], profile="treeline")


if __name__ == "__main__":
    main()
