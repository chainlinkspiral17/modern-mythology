"""Chief Miller's garage — vol6 — 1428 Meadowlark Circle, Harmony Creek Estates.

Canon (vol6 ch1, Sunday 17:02, June): "Her dad's in the garage on the phone,
talking low. When the Corolla pulls in he looks up ... and the phone disappears
into his chest pocket like a magic trick." "She gets out and goes past him into
the house, smiling too hard. She can feel him watching her back all the way to
the door." ch4: "In the mudroom, the sounds of him putting the uniform back on.
Then the garage door, humming up, and down."

DRAFT 2 (2026-12-24, the splat pass: Andy — "break too easily", "windows are
just paintings and the scenes outside don't extend as they should as 3D
spaces", "Build BIG"). Draft 1 was a closed 5.4 x 5.6 m box with a gap over a
shut door, five sticks for tools and square stains. Now:
  * a true two-car garage, 7.1 x 7.2 x 2.80 m. It grew WEST and NORTH, away from
    the camera: the E wall (the bench) and the door wall (y 0) stand where they
    stood, so the two close-up frames keep their numbers.
  * the big sectional door is UP: four sections under the ceiling on their
    tracks, the torsion springs, the opener and its rail; Sam's Corolla has its
    nose in the W bay's mouth; the drive, the lawn, the bulb of Meadowlark
    Circle, the Kowalski and Salinas houses, the Gellers', the NexCorp lot's
    green-screened fence, the van and the water tower are where
    build_meadowlark_circle.py has them (street_view() is drawn in THAT set's
    coordinates and moved here in one piece).
  * W wall: the steel shelving, then the step and the open door into the
    MUDROOM of _props/miller_kitchen.py (the bench, his uniform on its hook) and
    a slice of the kitchen past it.
  * N wall: the one window that set shows in the garage's back wall, onto the
    back yard with the kitchen's porch and its wicker chair; the chest freezer
    under it, the water heater and the furnace on their stand with the duct.
  * E wall: the bench under a pegboard of shaped tools, the red tool chest, a
    tall steel cabinet, the ladder; the push mower in the NE corner.
Draft 3 should: put tape and mud on the drywall as paint, not as strips; give
the Corolla an interior behind real glass; add the Chief's own truck (ch5, ch8:
"her father's truck") when a scene parks it here; a shut-door twin for ch4's
"garage door, humming up, and down".

Coordinate frame: Blender Z-up, metres. Room x XW..XE, y 0 (the big door, S,
the street) .. YN (the back yard), floor z 0. glTF remaps to Godot (x, z, -y).
"""
# AUDIT: real kits  (tools/audit records this set through the real stage kits)
import os, sys, math, random
from contextlib import contextmanager
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import buildings as BLD
from _props import stage_kit as SK
from _props import stage_kit_b as SB
from _props.geometry import (clear_scene, make_box, make_cyl, make_tube, make_lathe, make_prism, make_chamfer_box, make_blob,
                             make_rot_box, make_taper_cyl, join_named, export_glb, bpy)
from _props import geometry as GEO
from _props.stage_kit import bx, rod, beam, shade, flat
from _props.streets import (EdgePath, line_path, arc_path, join_paths, make_street_edge, make_slab_between,
                            make_flat_polygon, drive_lines)

# ── the room ───────────────────────────────────────────────────────
XW, XE, YS, YN, CEIL = -4.5, 2.6, 0.0, 7.2, 2.80
DX0, DX1, DH = -3.42, 1.52, 2.15            # the big door's opening (16 ft)
DCX = (DX0 + DX1) / 2.0                     # -0.95
HD_Y, HD_W, HZ, HH = 6.08, 0.90, 0.30, 2.06  # the door to the house: y, width, its floor's height, the leaf's
WIN_X, WIN_Z0, WIN_Z1, WIN_W = -2.20, 1.20, 2.10, 1.15
GZ = -0.12                                  # the street's asphalt, below the slab
# this set in build_meadowlark_circle's frame: its garage door is at (37.1, 15.5)
MOVE = (-38.05, -15.5, GZ)

FLOOR = (0.56, 0.55, 0.53, 1.0)
STAIN = (0.445, 0.44, 0.425, 1.0)
WALL = (0.76, 0.73, 0.66, 1.0)
TAPE = (0.81, 0.785, 0.72, 1.0)
CEILC = (0.86, 0.84, 0.79, 1.0)
KERB = (0.62, 0.61, 0.58, 1.0)
PINE = (0.70, 0.56, 0.38, 1.0)
SIDING = (0.80, 0.76, 0.66, 1.0)            # build_meadowlark_circle HOUSE_COLS[4], the Miller house
SIDING_DK = (0.66, 0.62, 0.54, 1.0)
ROOF = (0.36, 0.30, 0.26, 1.0)
TRIM = (0.92, 0.90, 0.86, 1.0)
DOORC = (0.84, 0.82, 0.78, 1.0)
DOOR_RIB = (0.74, 0.725, 0.69, 1.0)
STEEL = (0.60, 0.62, 0.64, 1.0)
STEEL_DK = (0.34, 0.35, 0.38, 1.0)
DARK = (0.13, 0.13, 0.14, 1.0)
RUBBER = (0.15, 0.15, 0.16, 1.0)
BENCH = (0.58, 0.43, 0.27, 1.0)
BENCH_DK = (0.42, 0.30, 0.19, 1.0)
PEG = (0.72, 0.59, 0.41, 1.0)
RED = (0.62, 0.17, 0.14, 1.0)
BLUE = (0.24, 0.36, 0.56, 1.0)
CARD = (0.68, 0.54, 0.37, 1.0)
CARD_DK = (0.56, 0.43, 0.29, 1.0)
WHITE = (0.88, 0.88, 0.85, 1.0)
PAPER = (0.92, 0.90, 0.84, 1.0)
COPPER = (0.72, 0.42, 0.26, 1.0)
COROLLA = (0.60, 0.64, 0.68, 1.0)           # vehicle_cab.COROLLA: one paint for Sam's car
GRASS = (0.36, 0.48, 0.26, 1.0)
ASPHALT = (0.34, 0.34, 0.35, 1.0)
CONC = (0.66, 0.65, 0.61, 1.0)
CREAM = (0.93, 0.90, 0.82, 1.0)             # the house's own walls (_props/miller_kitchen PAL)
H_TRIM = (0.94, 0.93, 0.89, 1.0)
OAK = (0.62, 0.46, 0.30, 1.0)
CAB = (0.90, 0.89, 0.85, 1.0)
GLOW = (1.0, 0.95, 0.80, 1.0)


@contextmanager
def one(name):
    """everything made inside becomes ONE mesh called `name` (one draw call)"""
    before = {o.name for o in bpy.data.objects} if bpy else set()
    yield
    if bpy:
        join_named(name, [o.name for o in bpy.data.objects if o.name not in before])


def make_soft_box(name, center, size, col, yaw=0.0, round=0.3, puff=0.0, rings=None, segments=None):
    """geometry.make_soft_box with only the points a thing this size shows: a crisp one needs its corners, a round one its curve"""
    r, g = (8, 8) if round < 0.25 else (6, 12)
    return GEO.make_soft_box(name, center, size, col, yaw=yaw, round=round, puff=puff, rings=rings or r, segments=segments or g)


def blot(name, x, y, r, col, seed=0, z=0.0, stretch=1.0):
    """a stain: a flat patch with an uneven outline"""
    rnd = random.Random(seed); n = 26
    k = [rnd.uniform(0.50, 1.25) for _ in range(n)]
    k = [(k[i - 1] + 2 * k[i] + k[(i + 1) % n]) / 4.0 + 0.10 * math.sin(3 * math.tau * i / n + seed) for i in range(n)]
    make_flat_polygon(name, [(x + math.cos(math.tau * i / n) * r * k[i], y + math.sin(math.tau * i / n) * r * k[i] * stretch) for i in range(n)],
                      z + 0.003, z - 0.01, col)


# ════════════════════════════════════════════════════════════════
# THE SHELL
# ════════════════════════════════════════════════════════════════

def build_shell():
    bx("Floor_Slab", XW - 0.2, XE + 0.2, YS - 0.2, YN + 0.2, -0.32, 0.0, FLOOR)
    with one("Floor_Seams"):                                     # the saw-cut joints of a poured slab
        for i, x in enumerate((-2.73, DCX, 0.83)):
            bx(f"Floor_SeamX_{i}", x - 0.009, x + 0.009, YS - 0.2, YN, -0.01, 0.002, shade(FLOOR, 0.62))
        for i, y in enumerate((2.4, 4.8)):
            bx(f"Floor_SeamY_{i}", XW, XE, y - 0.009, y + 0.009, -0.01, 0.003, shade(FLOOR, 0.62))
    blot("Stain_0", -2.15, 2.15, 0.36, STAIN, 3)                 # under where the engine stands when she parks inside
    blot("Stain_1", -1.85, 2.72, 0.15, shade(STAIN, 1.08), 5)
    blot("Stain_2", 0.35, 1.75, 0.22, shade(STAIN, 1.10), 8, stretch=1.5)
    with one("Floor_Drips"):                                     # drips and rings, small, where a floor like this has them
        for i, (x, y, r) in enumerate(((-2.45, 1.70, 0.05), (-2.62, 2.45, 0.035), (-1.66, 1.95, 0.045), (0.72, 2.18, 0.05), (0.10, 1.52, 0.035), (1.30, 3.95, 0.045), (1.44, 3.80, 0.03), (-0.55, 5.70, 0.05), (1.10, 5.25, 0.04), (-3.40, 5.05, 0.04))): blot(f"Drip_{i}", x, y, r, shade(STAIN, 1.06), 20 + i)
    with one("Floor_Tyre_Marks"):                                # faint tracks where the cars roll in and out: they wander and taper away
        for k, x in enumerate((-2.93, -1.37)):
            rnd = random.Random(k); L, R = [], []
            for i in range(13):
                t = i / 12.0; y = -0.18 + t * (3.3 - 0.5 * k); w = 0.080 * (1.0 - t) ** 0.6 * rnd.uniform(0.75, 1.15) + 0.004; q = x + 0.05 * math.sin(t * 3.0 + k)
                L.append((q - w, y)); R.append((q + w * rnd.uniform(0.8, 1.1), y))
            make_slab_between(f"Mark_{k}", L, R, 0.0015, -0.01, shade(FLOOR, 0.93))
    with one("Wall_W"): SK.wall("Wall_W", "W", XW, XE, YS, YN, CEIL, WALL, holes=[(HD_Y, HZ, HZ + HH + 0.02, HD_W + 0.04)], ext=CREAM)
    with one("Wall_N"): SK.wall("Wall_N", "N", XW, XE, YS, YN, CEIL, WALL, holes=[(WIN_X, WIN_Z0, WIN_Z1, WIN_W)], ext=SIDING)
    with one("Wall_E"): SK.wall("Wall_E", "E", XW, XE, YS, YN, CEIL, WALL, ext=SIDING)
    with one("Wall_S"): SK.wall("Wall_S", "S", XW, XE, YS, YN, CEIL, WALL, holes=[(DCX, 0.0, DH, DX1 - DX0)], ext=SIDING)
    bx("Ceil_Plane", XW - 0.2, XE + 0.2, YS - 0.2, YN + 0.2, CEIL, CEIL + 0.14, CEILC)

    with one("Wall_Kerb"):                                       # the concrete kerb the framing stands on
        k0 = dict(d0=0.0, d1=0.03, z0=0.0, z1=0.17, col=KERB)
        flat("K0", "W", XW, YS, HD_Y - 0.66, **k0); flat("K1", "W", XW, HD_Y + 0.66, YN, **k0)
        flat("K2", "N", YN, XW, XE, **k0); flat("K3", "E", XE, YS, YN, **k0)
        flat("K4", "S", YS, XW, DX0 - 0.13, **k0); flat("K5", "S", YS, DX1 + 0.13, XE, **k0)
    with one("Wall_Seams"):                                      # the taped joints of the drywall, 4 ft apart, and the one between the courses
        t = dict(d0=-0.004, d1=0.003, col=TAPE); th = dict(d0=-0.004, d1=0.0055, col=TAPE)
        for y in (1.22, 2.44, 3.66, 4.88): flat("V", "W", XW, y - 0.05, y + 0.05, z0=0.17, z1=CEIL, **t)
        for y in (1.10, 2.32, 3.54, 4.76, 5.98): flat("V", "E", XE, y - 0.05, y + 0.05, z0=0.17, z1=CEIL, **t)
        for x in (-3.28, 0.80, 2.02): flat("V", "N", YN, x - 0.05, x + 0.05, z0=0.17, z1=CEIL, **t)
        for x in (WIN_X - WIN_W / 2.0, WIN_X + WIN_W / 2.0): flat("V", "N", YN, x - 0.045, x + 0.045, z0=0.17, z1=WIN_Z0 - 0.05, **t); flat("V", "N", YN, x - 0.045, x + 0.045, z0=WIN_Z1 + 0.05, z1=CEIL, **t)
        for y in (HD_Y - 0.47, HD_Y + 0.47): flat("V", "W", XW, y - 0.045, y + 0.045, z0=2.40, z1=CEIL, **t)
        for x in (DX0, DX1): flat("V", "S", YS, x - 0.045, x + 0.045, z0=DH + 0.2, z1=CEIL, **t)
        for u0, u1 in ((YS, HD_Y - 0.60), (HD_Y + 0.60, YN)): flat("H", "W", XW, u0, u1, z0=1.40, z1=1.50, **th)
        flat("H", "E", XE, YS, YN, z0=1.40, z1=1.50, **th)
        for u0, u1 in ((XW, WIN_X - 0.70), (WIN_X + 0.70, XE)): flat("H", "N", YN, u0, u1, z0=1.40, z1=1.50, **th)
        flat("H", "S", YS, XW, DX0 - 0.13, z0=1.40, z1=1.50, **th); flat("H", "S", YS, DX1 + 0.13, XE, z0=1.40, z1=1.50, **th)
        for y in (3.05, 4.27, 5.49, 6.71): bx("C", XW, XE, y - 0.05, y + 0.05, CEIL - 0.003, CEIL + 0.004, shade(CEILC, 1.04))
        for x in (-2.06, 0.38): bx("C", x - 0.05, x + 0.05, YS, YN, CEIL - 0.0055, CEIL + 0.004, shade(CEILC, 1.04))
    with one("Attic_Hatch"):                                     # behind the opener, with its pull
        hx0, hx1, hy0, hy1 = -1.36, -0.62, 4.50, 5.86
        bx("Leaf", hx0, hx1, hy0, hy1, CEIL - 0.012, CEIL + 0.01, shade(CEILC, 0.95))
        for a, b, c, d in ((hx0 - 0.08, hx0, hy0 - 0.08, hy1 + 0.08), (hx1, hx1 + 0.08, hy0 - 0.08, hy1 + 0.08), (hx0, hx1, hy0 - 0.08, hy0), (hx0, hx1, hy1, hy1 + 0.08)):
            bx("Case", a, b, c, d, CEIL - 0.03, CEIL + 0.01, TRIM)
        rod("Pull", (-0.99, 4.62, CEIL), (-0.99, 4.62, CEIL - 0.34), 0.011, PAPER); make_taper_cyl("Pull_Knob", (-0.99, 4.62, CEIL - 0.37), 0.028, 0.016, 0.07, PINE, segments=10)
    make_lathe("Smoke_Detector", (-2.2, 6.0, CEIL - 0.045), [(0.0, 0.0), (0.05, 0.0), (0.07, 0.02), (0.07, 0.045), (0.0, 0.045)], WHITE, segments=16)


def build_big_door():
    """The sectional door, UP: its inside face hangs over the bay. Track: up the
    jambs, round a 34 cm bend at the head, back level under the ceiling."""
    R, YT, ZT = 0.34, 0.09, 2.12
    arc = [(YT + R - R * math.cos(a), ZT + R * math.sin(a)) for a in [math.radians(15 * k) for k in range(7)]]
    zh = ZT + R                                                  # 2.46, the level run
    # each section's lower and upper hinge line (y, z): the bottom one still lies in the bend
    rail = [(0.0933, 2.167), (0.547, zh), (1.087, zh), (1.627, zh), (2.167, zh)]
    hw = 2.50
    for i in range(4):
        (ya, za), (yb, zb) = rail[i], rail[i + 1]
        def go(i=i):
            with one(f"GarageDoor_Panel_{i}"):
                bx("P", -hw, hw, 0.003, 0.537, -0.022, 0.026, DOORC, chamfer=0.006)
                for v in (0.018, 0.462): bx("Rail", -hw + 0.01, hw - 0.01, v, v + 0.06, -0.036, -0.02, DOOR_RIB, chamfer=0.0)
                for k in range(9):
                    c = -hw + 0.05 + k * (2 * hw - 0.10) / 8.0; w = 0.05 if k in (0, 8) else 0.032
                    bx("Stile", c - w, c + w, 0.078, 0.462, -0.034, -0.02, DOOR_RIB, chamfer=0.0)
                    if i < 3: make_box("Hinge", (c, 0.54, -0.040), (0.055, 0.13, 0.018), STEEL, chamfer=0.0)
                if i == 0: bx("Seal", -hw, hw, -0.045, 0.01, -0.028, 0.028, RUBBER)
            if i == 3:
                for k in range(4):
                    c = -1.86 + k * 1.24
                    with one(f"GarageDoor_Lite_{k}"):
                        bx("F", c - 0.42, c + 0.42, 0.13, 0.41, -0.044, -0.03, DOORC); bx("G", c - 0.37, c + 0.37, 0.17, 0.37, -0.050, -0.03, (0.56, 0.64, 0.68, 1.0), chamfer=0.0)
        SB.placed(go, (DCX, ya, za), pitch=math.atan2(zb - za, yb - ya))
    for sg, nm in ((-1, "L"), (1, "R")):
        x = DCX + sg * 2.565
        with one(f"GarageDoor_Track_{nm}"):
            bx("Up", x - 0.03, x + 0.03, YT - 0.03, YT + 0.03, 0.02, ZT, STEEL, chamfer=0.006)
            for a, b in zip(arc, arc[1:]): beam("Bend", (x, a[0], a[1]), (x, b[0] + 0.002, b[1]), 0.06, 0.06, STEEL)
            bx("Back", x - 0.03, x + 0.03, YT + R, 2.98, zh - 0.03, zh + 0.03, STEEL, chamfer=0.006)
            bx("Stop", x - 0.05, x + 0.05, 2.95, 3.0, zh - 0.05, zh + 0.05, STEEL_DK)
            for z in (0.35, 0.95, 1.55, 2.02): bx("Bracket", x - 0.05, x + 0.05, 0.03, YT, z - 0.03, z + 0.03, STEEL_DK)
            for y in (1.55, 2.90): bx("Hanger", x - 0.02, x + 0.02, y - 0.02, y + 0.02, zh, CEIL, STEEL, chamfer=0.0)
            beam("Brace", (x, 2.90, zh + 0.03), (x, 2.45, CEIL), 0.03, 0.03, STEEL)
            for yy, zz in rail: make_cyl("Roller", (x - sg * 0.04, yy, zz), 0.026, 0.07, STEEL_DK, segments=10, axis="X")
            bx("Eye", x - 0.045, x + 0.045, YT + 0.03, YT + 0.09, 0.12, 0.20, DARK)
            u = sorted((DCX + sg * 2.47, DCX + sg * 2.64)); bx("Jamb", u[0], u[1], -0.001, 0.035, 0.0, DH + 0.16, PINE, chamfer=0.0)   # the board the track is bolted to
    with one("GarageDoor_Head"):
        bx("Head", DCX - 2.64, DCX + 2.64, -0.001, 0.036, DH, DH + 0.24, PINE, chamfer=0.0)
        bx("Pad", DCX - 0.10, DCX + 0.10, -0.001, 0.036, DH + 0.24, CEIL, PINE, chamfer=0.0)
    with one("GarageDoor_Springs"):
        ys, zs = 0.115, 2.635
        make_cyl("Shaft", (DCX, ys, zs), 0.016, 5.22, STEEL, segments=8, axis="X")
        bx("Mid", DCX - 0.03, DCX + 0.03, 0.03, ys + 0.03, zs - 0.09, zs + 0.09, STEEL_DK)
        for sg in (-1, 1):
            for k in range(13): make_cyl("Coil", (DCX + sg * (0.10 + k * 0.067), ys, zs), 0.043 if k % 2 else 0.036, 0.068, STEEL_DK, segments=8, axis="X")
            make_cyl("Cone", (DCX + sg * 0.99, ys, zs), 0.05, 0.06, STEEL, segments=10, axis="X")
            make_cyl("Drum", (DCX + sg * 2.52, ys, zs), 0.068, 0.10, STEEL, segments=14, axis="X")
            bx("End", DCX + sg * 2.60 - 0.02, DCX + sg * 2.60 + 0.02, 0.0, ys + 0.03, zs - 0.12, zs + 0.06, STEEL_DK)
    with one("GarageDoor_Opener"):
        x = DCX
        beam("Rail", (x, 0.036, 2.745), (x, 3.42, 2.69), 0.045, 0.05, STEEL)
        make_chamfer_box("Motor", (x, 3.62, 2.625), (0.34, 0.46, 0.18), (0.80, 0.80, 0.78, 1.0), chamfer=0.03)
        make_soft_box("Lamp", (x, 3.62, 2.525), (0.28, 0.36, 0.06), (0.98, 0.95, 0.84, 1.0), round=0.4)
        bx("Trim", x - 0.172, x + 0.172, 3.80, 3.86, 2.56, 2.69, DARK)
        for sx in (-0.14, 0.14):
            for y in (3.48, 3.76): bx("Strap", x + sx - 0.014, x + sx + 0.014, y - 0.014, y + 0.014, 2.70, CEIL, STEEL, chamfer=0.0)
        bx("Trolley", x - 0.05, x + 0.05, 2.36, 2.56, 2.655, 2.70, STEEL_DK)
        beam("Arm", (x, 2.40, 2.67), (x, 2.13, 2.485), 0.035, 0.03, STEEL)
        bx("Foot", x - 0.05, x + 0.05, 2.04, 2.16, 2.482, 2.51, STEEL_DK)
        rod("Cord", (x, 2.50, 2.66), (x, 2.50, 2.14), 0.011, RED); make_cyl("Handle", (x, 2.50, 2.12), 0.018, 0.12, RED, segments=8, axis="X")


# ════════════════════════════════════════════════════════════════
# THE HOUSE DOOR, THE MUDROOM, THE KITCHEN PAST IT
# ════════════════════════════════════════════════════════════════

def build_house_door():
    y0, y1 = HD_Y - HD_W / 2.0 - 0.02, HD_Y + HD_W / 2.0 + 0.02
    with one("House_Step"):                                      # one deep step, then the sill
        bx("Step", XW, XW + 0.80, HD_Y - 0.66, HD_Y + 0.66, 0.0, 0.15, CONC)
        bx("Mat", XW + 0.12, XW + 0.70, HD_Y - 0.44, HD_Y + 0.44, 0.148, 0.166, (0.27, 0.25, 0.23, 1.0))
        for k in range(6): bx("MatRib", XW + 0.17 + k * 0.095, XW + 0.20 + k * 0.095, HD_Y - 0.40, HD_Y + 0.40, 0.16, 0.172, (0.36, 0.33, 0.30, 1.0), chamfer=0.0)
        bx("Nose", XW + 0.77, XW + 0.812, HD_Y - 0.66, HD_Y + 0.66, 0.11, 0.156, STEEL)
    with one("House_Door_Frame"):
        z1 = HZ + HH + 0.02
        for a, b in ((y0 - 0.09, y0 + 0.014), (y1 - 0.014, y1 + 0.09)): flat("CaseV", "W", XW, a, b, 0.0, 0.022, 0.155, z1 + 0.09, TRIM)
        flat("CaseH", "W", XW, y0 + 0.014, y1 - 0.014, 0.0, 0.022, z1 - 0.014, z1 + 0.09, TRIM)
        for a, b in ((y0, y0 + 0.02), (y1 - 0.02, y1)): bx("Jamb", XW - 0.215, XW + 0.004, a, b, HZ, z1, TRIM, chamfer=0.0)
        bx("JambH", XW - 0.215, XW + 0.004, y0, y1, z1 - 0.02, z1, TRIM, chamfer=0.0)
        bx("Sill", XW - 0.21, XW + 0.05, y0, y1, HZ - 0.03, HZ + 0.015, STEEL)
        bx("Kick", XW - 0.002, XW + 0.012, y0 + 0.02, y1 - 0.02, 0.15, HZ - 0.03, shade(TRIM, 0.9), chamfer=0.0)
        for a, b in ((y0 - 0.09, y0 + 0.014), (y1 - 0.014, y1 + 0.09)): bx("CaseInV", XW - 0.224, XW - 0.2, a, b, HZ, z1 + 0.08, H_TRIM, chamfer=0.0)
        bx("CaseInH", XW - 0.224, XW - 0.2, y0 + 0.014, y1 - 0.014, z1 - 0.014, z1 + 0.08, H_TRIM, chamfer=0.0)

        bx("HingeStop", XW - 0.262, XW - 0.2, y0 - 0.01, y0 + 0.0225, HZ, z1, TRIM, chamfer=0.0)       # no crack of light behind the open leaf

    def leaf():                                                  # hinge at the origin, the leaf along +y
        with one("House_Door"):
            bx("Leaf", -0.022, 0.022, 0.0, 0.88, 0.0, 2.04, CAB, chamfer=0.004)
            for sx in (-1, 1):
                for a in (0.12, 0.49):
                    for z0, z1 in ((0.22, 0.88), (1.10, 1.88)): x = sx * 0.024; bx("Panel", x - 0.008, x + 0.008, a, a + 0.27, z0, z1, shade(CAB, 0.90), chamfer=0.0)
                make_cyl("Rose", (sx * 0.03, 0.81, 0.96), 0.032, 0.02, STEEL, segments=12, axis="X"); make_blob("Knob", (sx * 0.07, 0.81, 0.96), 0.032, STEEL, noise=0.0, squash=1.0, rings=6, segments=10)
                make_cyl("Bolt", (sx * 0.03, 0.81, 1.10), 0.028, 0.03, STEEL, segments=12, axis="X")
            for z in (0.25, 1.02, 1.80): make_cyl("Hinge", (0.028, 0.0, z), 0.014, 0.10, STEEL, segments=8)
    SB.placed(leaf, (XW - 0.235, y0 + 0.045, HZ + 0.012), yaw=math.radians(96))   # swung into the mudroom, a little past square


def build_mudroom():
    """_props/miller_kitchen.build_mudroom, seen from its other door: 2.2 x 2.7 m,
    tile, the bench and the hooks on the street side, the cased doorway to the
    kitchen straight across. (That kit draws the street NORTH; the street set and
    this one draw it south, so the plan is mirrored.)"""
    x0, x1, y0, y1, z, h = -6.9, XW - 0.2, 4.45, 7.15, HZ, 2.45
    tile = (0.58, 0.575, 0.55, 1.0)
    bx("Mud_Floor", x0 - 0.2, x1, y0 - 0.1, y1 + 0.1, z - 0.10, z, tile)
    with one("Mud_Floor_Joints"):
        for k in range(1, 5): bx("J", x0 + k * 0.44 - 0.006, x0 + k * 0.44 + 0.006, y0, y1, z - 0.01, z + 0.002, shade(tile, 0.75))
        for k in range(1, 6): bx("J", x0, x1, y0 + k * 0.45 - 0.006, y0 + k * 0.45 + 0.006, z - 0.01, z + 0.002, shade(tile, 0.75))
    bx("Mud_Wall_S", x0 - 0.2, x1, y0 - 0.1, y0, z, z + h, CREAM); bx("Mud_Wall_N", x0 - 0.2, x1, y1, y1 + 0.1, z, z + h, CREAM)
    with one("Mud_Wall_W"): SK.wall("Mud_Wall_W", "W", x0, x1, y0, y1, h, CREAM, holes=[(HD_Y, 0.0, 2.10, 0.92)], z=z)
    bx("Mud_Ceil", x0 - 0.2, x1, y0 - 0.1, y1 + 0.1, z + h, z + h + 0.1, (0.96, 0.95, 0.92, 1.0))
    with one("Mud_Trim"):
        for a, b in ((y0, HD_Y - 0.55), (HD_Y + 0.55, y1)): bx("Base", x0, x0 + 0.014, a, b, z, z + 0.13, H_TRIM, chamfer=0.0)
        bx("Base", x0, x1, y1 - 0.014, y1, z, z + 0.13, H_TRIM, chamfer=0.0)
        for s in (-1, 1): bx("Case", x0, x0 + 0.024, HD_Y + s * 0.50 - 0.045, HD_Y + s * 0.50 + 0.045, z, z + 2.10, H_TRIM, chamfer=0.0)
        bx("CaseH", x0, x0 + 0.024, HD_Y - 0.545, HD_Y + 0.545, z + 2.10, z + 2.20, H_TRIM, chamfer=0.0)
        for s in (-1, 1): bx("Jamb", x0 - 0.202, x0 + 0.002, HD_Y + s * 0.45 - 0.012, HD_Y + s * 0.45 + 0.012, z, z + 2.10, H_TRIM, chamfer=0.0)
        bx("Switch", x0, x0 + 0.012, HD_Y + 0.62, HD_Y + 0.74, z + 1.12, z + 1.26, H_TRIM); bx("Toggle", x0 + 0.01, x0 + 0.03, HD_Y + 0.665, HD_Y + 0.695, z + 1.17, z + 1.21, H_TRIM)
    cx = (x0 + x1) / 2.0
    with one("Mud_Flushmount"):
        make_cyl("B", (cx, 5.8, z + h - 0.015), 0.17, 0.03, STEEL, segments=18); make_soft_box("G", (cx, 5.8, z + h - 0.07), (0.28, 0.28, 0.10), GLOW, round=0.9)
    with one("Mud_Bench"):
        bx("Seat", cx - 0.75, cx + 0.75, y0, y0 + 0.42, z + 0.44, z + 0.48, OAK)
        for u in (-0.75, 0.0, 0.71): bx("End", cx + u, cx + u + 0.04, y0 + 0.02, y0 + 0.40, z, z + 0.44, CAB)
        bx("Shelf", cx - 0.72, cx + 0.72, y0 + 0.02, y0 + 0.38, z + 0.11, z + 0.13, CAB)
        bx("Back", cx - 0.75, cx + 0.75, y0, y0 + 0.024, z + 0.48, z + 1.62, CAB)
        for k in range(6): bx("Bead", cx - 0.62 + k * 0.24, cx - 0.605 + k * 0.24, y0 + 0.02, y0 + 0.03, z + 0.50, z + 1.55, shade(CAB, 0.85), chamfer=0.0)
        bx("HookRail", cx - 0.75, cx + 0.75, y0 + 0.02, y0 + 0.045, z + 1.56, z + 1.66, BENCH_DK)
        for k in range(5): make_cyl("Hook", (cx - 0.60 + k * 0.30, y0 + 0.08, z + 1.60), 0.013, 0.09, STEEL, segments=8, axis="Y")
        bx("Top", cx - 0.75, cx + 0.75, y0, y0 + 0.30, z + 1.86, z + 1.89, CAB)
        make_soft_box("Basket", (cx - 0.35, y0 + 0.16, z + 2.0), (0.40, 0.26, 0.22), OAK, round=0.2)
    navy = (0.14, 0.18, 0.30, 1.0)
    with one("Mud_Uniform"):                                     # the shirt on its hanger, the duty belt beside it
        sx, sy, st = cx - 0.32, y0 + 0.13, z + 1.55
        SB.loft("Shirt", [[(sx + a * w, sy + b * d, st - q) for a, b in ((-1, 0), (-0.7, 1), (0, 1.15), (0.7, 1), (1, 0), (0.7, -1), (0, -1), (-0.7, -1))]
                          for q, w, d in ((0.0, 0.06, 0.035), (0.05, 0.16, 0.05), (0.10, 0.225, 0.055), (0.40, 0.20, 0.06), (0.74, 0.215, 0.06))], navy)
        for s in (-1, 1): make_tube("Sleeve", [(sx + s * 0.19, sy, st - 0.09), (sx + s * 0.27, sy, st - 0.24), (sx + s * 0.28, sy, st - 0.36)], 0.055, navy, segments=8)
        bx("Badge", sx + 0.07, sx + 0.12, sy + 0.05, sy + 0.075, st - 0.24, st - 0.18, (0.80, 0.70, 0.36, 1.0))
        bx("Hanger", sx - 0.02, sx + 0.02, sy - 0.05, sy + 0.02, st - 0.02, st + 0.07, STEEL)
        make_tube("Belt", [(cx + 0.30 + 0.10 * math.sin(a), y0 + 0.10, z + 1.28 - 0.30 * math.cos(a)) for a in [math.tau * k / 14 for k in range(15)]], 0.022, DARK, segments=6)
        make_soft_box("Holster", (cx + 0.33, y0 + 0.12, z + 0.95), (0.09, 0.08, 0.20), DARK, round=0.3)
    make_soft_box("Mud_Rain_Coat", (cx + 0.62, y0 + 0.13, z + 1.18), (0.34, 0.16, 0.86), (0.28, 0.32, 0.24, 1.0), round=0.35)
    with one("Mud_Boots"):
        for u in (-0.42, -0.25):
            make_soft_box("Foot", (cx + u, y0 + 0.22, z + 0.18), (0.11, 0.30, 0.10), DARK, round=0.4, rings=5, segments=8); make_soft_box("Shaft", (cx + u, y0 + 0.13, z + 0.28), (0.11, 0.12, 0.22), DARK, round=0.4, rings=5, segments=8)
        for u in (0.20, 0.36): make_soft_box("Sneaker", (cx + u, y0 + 0.20, z + 0.17), (0.10, 0.27, 0.10), WHITE, round=0.4, rings=5, segments=8)
    with one("Mud_Wall_Shelf"):                                  # what the garage sees through the open door: a shelf on the back wall, a broom under it
        bx("S", x0 + 0.25, x0 + 1.25, y1 - 0.24, y1, z + 1.52, z + 1.55, OAK)
        for u in (0.35, 1.12): bx("B", x0 + u, x0 + u + 0.03, y1 - 0.20, y1, z + 1.34, z + 1.52, OAK)
        for u, w, hh, c in ((0.38, 0.13, 0.27, (0.30, 0.44, 0.62, 1.0)), (0.56, 0.11, 0.22, WHITE), (0.74, 0.16, 0.18, (0.80, 0.74, 0.60, 1.0)), (0.98, 0.20, 0.13, OAK)):
            make_soft_box("J", (x0 + u + w / 2.0, y1 - 0.12, z + 1.55 + hh / 2.0), (w, 0.15, hh), c, round=0.25)
        rod("Broom", (x0 + 1.05, y1 - 0.03, z + 1.30), (x0 + 1.05, y1 - 0.03, z + 0.26), 0.014, PINE); make_prism("Head", (x0 + 1.05, y1 - 0.045, z + 0.05), [(-0.05, 0.22), (0.05, 0.22), (0.15, 0.0), (-0.15, 0.0)], 0.07, (0.78, 0.66, 0.38, 1.0), axis="Y")
    make_rot_box("Mud_Doormat", (x1 - 0.55, HD_Y + 0.10, z + 0.008), (0.50, 0.78, 0.016), (0.34, 0.30, 0.25, 1.0))

    # the kitchen past the doorway, as much of it as two doorways in line show
    kx0, kx1, ky0, ky1 = -13.4, x0 - 0.2, 4.45, 9.6
    wood = (0.66, 0.50, 0.34, 1.0)
    bx("House_Kitchen_Floor", kx0, kx1, ky0, ky1, z - 0.1, z, wood)
    with one("House_Kitchen_Boards"):
        for k in range(1, 26): bx("B", kx0, kx1, ky0 + k * 0.2 - 0.005, ky0 + k * 0.2 + 0.005, z - 0.01, z + 0.002, shade(wood, 0.78), chamfer=0.0)
    with one("House_Kitchen_Shell"):
        bx("W", kx0 - 0.2, kx0, ky0, ky1, z, z + h, CREAM); bx("N", kx0, kx1, ky1, ky1 + 0.1, z, z + h, CREAM); bx("S", kx0, kx1, ky0 - 0.1, ky0, z, z + h, CREAM)
        bx("C", kx0, kx1, ky0, ky1, z + h, z + h + 0.1, (0.96, 0.95, 0.92, 1.0)); bx("EN", kx1, kx1 + 0.1, y1 + 0.1, ky1, z, z + h, CREAM)
        bx("Base", kx0, kx0 + 0.014, ky0, ky1, z, z + 0.13, H_TRIM, chamfer=0.0)
        for s in (-1, 1): bx("CaseO", kx1 - 0.024, kx1, HD_Y + s * 0.50 - 0.045, HD_Y + s * 0.50 + 0.045, z, z + 2.10, H_TRIM, chamfer=0.0)
    with one("House_Kitchen_Run"):                               # the shaker run on the street side, its uppers, the stone top
        bx("Lower", kx0, kx1 - 0.3, ky0, ky0 + 0.60, z + 0.10, z + 0.88, CAB); bx("Kick", kx0, kx1 - 0.3, ky0, ky0 + 0.52, z, z + 0.10, shade(CAB, 0.5)); bx("Top", kx0, kx1 - 0.27, ky0, ky0 + 0.64, z + 0.88, z + 0.92, (0.50, 0.50, 0.50, 1.0))
        bx("Upper", kx0, kx1 - 0.3, ky0, ky0 + 0.34, z + 1.42, z + 2.20, CAB)
        for k in range(12):
            u = kx0 + 0.04 + k * 0.49; bx("D", u, u + 0.44, ky0 + 0.60, ky0 + 0.618, z + 0.14, z + 0.84, shade(CAB, 0.94)); bx("DU", u, u + 0.44, ky0 + 0.34, ky0 + 0.358, z + 1.45, z + 2.17, shade(CAB, 0.94))
            bx("H", u + 0.38, u + 0.40, ky0 + 0.61, ky0 + 0.645, z + 0.64, z + 0.80, STEEL)
    with one("House_Kitchen_Island"):
        bx("B", -12.6, -11.0, 6.1, 7.0, z, z + 0.88, (0.46, 0.50, 0.54, 1.0)); bx("T", -12.7, -10.9, 6.0, 7.25, z + 0.88, z + 0.92, (0.80, 0.79, 0.76, 1.0))
        for x in (-11.5, -12.2):
            make_cyl("Seat", (x, 7.55, z + 0.64), 0.17, 0.05, OAK, segments=14)
            for a in (0.8, 2.36, 3.93, 5.5): rod("L", (x + math.cos(a) * 0.08, 7.55 + math.sin(a) * 0.08, z + 0.62), (x + math.cos(a) * 0.19, 7.55 + math.sin(a) * 0.19, z), 0.015, STEEL_DK)
    with one("House_Kitchen_Table"):
        tx, ty = -9.0, 7.95
        make_cyl("Top", (tx, ty, z + 0.74), 0.62, 0.04, OAK, segments=24); make_cyl("Post", (tx, ty, z + 0.36), 0.05, 0.72, shade(OAK, 0.7), segments=10); make_lathe("Foot", (tx, ty, z), [(0.0, 0.0), (0.38, 0.0), (0.37, 0.03), (0.06, 0.08), (0.0, 0.08)], shade(OAK, 0.7), segments=16)
        def chair():
            bx("S", -0.21, 0.21, -0.21, 0.21, 0.43, 0.46, OAK)
            for sx in (-0.18, 0.18): rod("F", (sx, -0.18, 0.0), (sx, -0.18, 0.44), 0.018, OAK); rod("Bk", (sx, 0.19, 0.0), (sx, 0.22, 0.92), 0.018, OAK)
            for zz in (0.62, 0.76, 0.88): bx("R", -0.19, 0.19, 0.195, 0.222, zz, zz + 0.05, OAK)
        for a in (0.4, 4.0): SB.placed(chair, (tx + math.cos(a) * 0.82, ty + math.sin(a) * 0.82, z), yaw=a - math.pi / 2.0)


# ════════════════════════════════════════════════════════════════
# THE WEST WALL: STEEL SHELVING, THE BICYCLE
# ════════════════════════════════════════════════════════════════

def tote(x, y, z, d, w, h, col, lid, label=True):
    """a lidded storage tote: a tapered tub, a lipped lid, clips; w runs along the shelf (y); its front looks east"""
    SB.loft("Tub", [[(x + a * d / 2.0 * k, y + b * w / 2.0 * k, z + zz) for a, b in ((-1, -0.9), (-0.9, -1), (0.9, -1), (1, -0.9), (1, 0.9), (0.9, 1), (-0.9, 1), (-1, 0.9))] for zz, k in ((0.0, 0.88), (h * 0.86, 0.96), (h * 0.86, 1.0), (h * 0.92, 1.0))], col)
    bx("Lid", x - d / 2.0 - 0.008, x + d / 2.0 + 0.008, y - w / 2.0 - 0.008, y + w / 2.0 + 0.008, z + h * 0.90, z + h * 0.965, lid); bx("LidT", x - d / 2.0 + 0.03, x + d / 2.0 - 0.03, y - w / 2.0 + 0.03, y + w / 2.0 - 0.03, z + h * 0.96, z + h, lid)
    for s in (-1, 1): bx("Clip", x + d / 2.0 - 0.006, x + d / 2.0 + 0.018, y + s * w * 0.32 - 0.03, y + s * w * 0.32 + 0.03, z + h * 0.72, z + h * 0.92, shade(lid, 0.7), chamfer=0.0)
    if label: bx("Label", x + d * 0.44, x + d * 0.48 + 0.004, y - 0.075, y + 0.075, z + h * 0.34, z + h * 0.60, PAPER, chamfer=0.0)


def carton(x, y, z, d, w, h, col=CARD, label=True):
    """a taped cardboard box and its label"""
    bx("Box", x - d / 2.0, x + d / 2.0, y - w / 2.0, y + w / 2.0, z, z + h, col, chamfer=0.008)
    bx("Tape", x - d / 2.0 - 0.002, x + d / 2.0 + 0.002, y - 0.03, y + 0.03, z + h - 0.09, z + h + 0.003, shade(col, 1.16), chamfer=0.0)
    if label: bx("Label", x + d / 2.0 - 0.004, x + d / 2.0 + 0.003, y - w * 0.36, y - w * 0.06, z + h * 0.28, z + h * 0.58, PAPER, chamfer=0.0)


def paint_can(x, y, z, r, h, col, drip=None):
    make_lathe("Can", (x, y, z), [(0.0, 0.0), (r, 0.0), (r, h * 0.93), (r * 1.05, h), (r * 0.90, h), (r * 0.88, h * 0.965), (0.0, h * 0.965)], STEEL, segments=11)
    make_lathe("Wrap", (x, y, z), [(r - 0.01, h * 0.10), (r + 0.002, h * 0.10), (r + 0.002, h * 0.82), (r - 0.01, h * 0.82)], col, segments=11, loop=True)
    if drip: bx("Drip", x + r - 0.02, x + r + 0.006, y - 0.018, y + 0.022, z + h * 0.50, z + h * 0.95, drip)


def open_bin(x, y, z, d, w, h, col, seed=0):
    """a stacking parts bin, its front cut low, something in it, a label on its lip"""
    make_prism("Bin", (x, y, z), [(-d / 2.0, 0.0), (d / 2.0, 0.0), (d / 2.0, h * 0.42), (d * 0.36, h * 0.55), (d * 0.22, h), (-d / 2.0, h)], w, col, axis="Y")
    bx("In", x - d / 2.0 + 0.02, x + d * 0.22 - 0.01, y - w / 2.0 + 0.015, y + w / 2.0 - 0.015, z + h - 0.01, z + h + 0.004, shade(col, 0.35), chamfer=0.0)
    rnd = random.Random(seed)
    for k in range(5): make_rot_box("Bits", (x - d * 0.32 + k * d * 0.10, y + rnd.uniform(-0.28, 0.28) * w, z + h + 0.004), (0.10, 0.045, 0.040), (STEEL, PINE, STEEL_DK, CARD_DK)[(seed + k) % 4], yaw=rnd.uniform(0, 3), pitch=rnd.uniform(-0.4, 0.4))
    bx("Label", x + d / 2.0 - 0.003, x + d / 2.0 + 0.004, y - w * 0.32, y + w * 0.32, z + h * 0.10, z + h * 0.32, PAPER, chamfer=0.0)


def build_shelving():
    x0, x1 = XW + 0.035, XW + 0.505                                # 47 cm deep, clear of the kerb
    cx = (x0 + x1) / 2.0
    units = ((1.06, 2.84), (2.90, 4.68))
    decks = (0.13, 0.62, 1.08, 1.52, 1.98)
    with one("Shelf_Posts"):
        for u, (a, b) in enumerate(units):
            for y in (a, b - 0.04):
                for x in (x0, x1 - 0.04): bx(f"Shelf_Post_{u}", x, x + 0.04, y, y + 0.04, 0.0, 2.30, STEEL_DK, chamfer=0.004)
                for z0, z1 in ((0.2, 1.0), (1.1, 1.9)): beam("EndX", (x0 + 0.02, y + 0.02, z0), (x1 - 0.02, y + 0.02, z1), 0.022, 0.022, STEEL_DK)
            for p, q in ((0.3, 1.9), (1.9, 0.3)): beam("BackX", (x0 + 0.012, a + 0.04, p), (x0 + 0.012, b - 0.04, q), 0.022, 0.024, STEEL_DK)
    for i, z in enumerate(decks):
        with one(f"Shelf_Deck_{i}"):
            for a, b in units:
                bx("Deck", x0 + 0.004, x1 - 0.004, a + 0.005, b - 0.005, z - 0.024, z, STEEL, chamfer=0.004); bx("Lip", x1 - 0.006, x1 + 0.008, a + 0.04, b - 0.04, z - 0.045, z + 0.004, shade(STEEL, 0.86), chamfer=0.003)
    grey, tub = (0.46, 0.48, 0.50, 1.0), (0.62, 0.64, 0.64, 1.0)
    with one("Shelf_Bins_0"):                                    # the floor row: the heavy totes, sacks of lawn feed, two gallon jugs
        z = decks[0]
        for k, y in enumerate((1.40, 1.97, 2.52)): tote(cx, y, z, 0.42, 0.52, 0.38, grey if k != 1 else BLUE, (0.20, 0.28, 0.42, 1.0) if k != 1 else DARK)
        tote(cx, 3.28, z, 0.42, 0.60, 0.40, tub, BLUE)
        for k in range(2): make_soft_box("Sack", (cx, 3.98, z + 0.075 + k * 0.145), (0.44, 0.62, 0.15), ((0.36, 0.50, 0.30, 1.0), (0.82, 0.78, 0.66, 1.0))[k], round=0.45)
        for k, y in enumerate((4.40, 4.555)): make_lathe("Jug", (cx + 0.05, y, z), [(0.0, 0.0), (0.066, 0.0), (0.07, 0.03), (0.07, 0.18), (0.03, 0.25), (0.022, 0.29), (0.0, 0.29)], ((0.20, 0.34, 0.58, 1.0), (0.84, 0.70, 0.22, 1.0))[k], segments=12)
    with one("Shelf_Paint"):                                     # gallons two high, quarts, a tray and its roller
        z = decks[1]; ivory, slate = (0.80, 0.76, 0.66, 1.0), (0.34, 0.42, 0.52, 1.0)
        for k in range(5): paint_can(cx + 0.06 * (-1) ** k, 1.24 + k * 0.195, z, 0.083, 0.19, (WHITE, ivory, (0.72, 0.30, 0.22, 1.0), WHITE, slate)[k], (ivory, None, None, (0.62, 0.66, 0.60, 1.0), None)[k])
        for k in range(2): paint_can(cx + 0.02, 1.34 + k * 0.40, z + 0.19, 0.083, 0.19, (WHITE, ivory)[k])
        for k in range(3): paint_can(cx + 0.10, 2.24 + k * 0.13, z, 0.054, 0.125, ((0.24, 0.40, 0.30, 1.0), WHITE, (0.30, 0.24, 0.20, 1.0))[k])
        make_prism("Tray", (cx - 0.02, 2.69, z), [(-0.17, 0.0), (0.17, 0.0), (0.19, 0.10), (-0.17, 0.03)], 0.24, STEEL, axis="Y")
        make_cyl("Roller", (cx + 0.0, 2.69, z + 0.10), 0.032, 0.21, PAPER, segments=10, axis="Y")
    with one("Shelf_Bins_1"):                                    # the labelled bins, one size, in a row: an orderly man's
        z = decks[1]
        for k in range(6): open_bin(cx + 0.02, 3.075 + k * 0.285, z, 0.40, 0.262, 0.235, BLUE if k % 3 else RED, k)
        z = decks[2]
        for k in range(6): open_bin(cx + 0.02, 1.235 + k * 0.285, z, 0.40, 0.262, 0.235, BLUE if (k + 1) % 4 else (0.74, 0.62, 0.24, 1.0), 10 + k)
    with one("Shelf_Boxes"):
        z = decks[2]
        carton(cx, 3.24, z, 0.42, 0.56, 0.33); carton(cx - 0.01, 3.80, z, 0.40, 0.46, 0.26, CARD_DK); carton(cx + 0.02, 3.79, z + 0.26, 0.30, 0.34, 0.12, CARD, False)
        carton(cx, 4.34, z, 0.42, 0.52, 0.35)
        z = decks[3]; c = (0.86, 0.84, 0.78, 1.0)
        for y in (1.30, 1.70, 2.10, 2.50):                       # file boxes with lids and hand holes
            bx("File", cx - 0.20, cx + 0.20, y - 0.16, y + 0.16, z, z + 0.25, c, chamfer=0.006); bx("FLid", cx - 0.21, cx + 0.21, y - 0.17, y + 0.17, z + 0.20, z + 0.27, shade(c, 0.93), chamfer=0.006)
            make_soft_box("Hole", (cx + 0.20, y, z + 0.155), (0.012, 0.09, 0.03), shade(c, 0.45), round=0.6, rings=6, segments=8); bx("FLabel", cx + 0.196, cx + 0.204, y - 0.08, y + 0.08, z + 0.05, z + 0.11, PAPER, chamfer=0.0)
        z = decks[4]
        carton(cx, 1.44, z, 0.44, 0.60, 0.36); carton(cx - 0.02, 2.02, z, 0.40, 0.44, 0.30, CARD_DK)
    with one("Shelf_Bins_2"):
        z = decks[3]
        tote(cx, 3.22, z, 0.42, 0.52, 0.34, tub, RED); tote(cx, 3.78, z, 0.42, 0.52, 0.34, grey, BLUE); tote(cx, 4.35, z, 0.42, 0.54, 0.34, tub, BLUE)
        z = decks[4]
        tote(cx, 2.54, z, 0.42, 0.48, 0.32, (0.24, 0.40, 0.30, 1.0), RED, False)
        tote(cx, 4.32, z, 0.42, 0.56, 0.34, grey, DARK)
    with one("Shelf_Camping"):                                   # two rolled sleeping bags and a suitcase on top
        z = decks[4]
        for y, c in ((3.08, (0.30, 0.42, 0.34, 1.0)), (3.35, (0.52, 0.30, 0.20, 1.0))):
            make_cyl("Roll", (cx, y, z + 0.125), 0.125, 0.40, c, segments=16, axis="X"); make_cyl("Core", (cx + 0.004, y, z + 0.125), 0.07, 0.405, shade(c, 0.7), segments=12, axis="X")
            for u in (-0.10, 0.10): make_cyl("Strap", (cx + u, y, z + 0.125), 0.129, 0.03, DARK, segments=16, axis="X")
        make_chamfer_box("Case", (cx, 3.76, z + 0.24), (0.20, 0.44, 0.48), (0.30, 0.26, 0.24, 1.0), chamfer=0.05); bx("Grip", cx + 0.09, cx + 0.125, 3.68, 3.84, z + 0.25, z + 0.28, DARK)


def build_bicycle():
    """a grown man's hybrid leaning on the shelving's front posts, its wheels in line (nose toward the big door)"""
    def go():                                                    # along y, nose -y, upright, ground at 0
        fr, tyre = (0.22, 0.34, 0.54, 1.0), RUBBER
        W = ((-0.53, "Front"), (0.52, "Rear")); r = 0.335
        with one("Bike_Wheels"):
            for wy, nm in W:
                ring = lambda rr: [(0.0, wy + rr * math.cos(math.tau * k / 24), 0.345 + rr * math.sin(math.tau * k / 24)) for k in range(25)]
                make_tube(f"Bike_Wheel_{nm}", ring(r - 0.01), 0.024, tyre, segments=6); make_tube("Rim", ring(r - 0.042), 0.014, STEEL, segments=5)
                make_cyl(f"Bike_Hub_{nm}", (0, wy, 0.345), 0.028, 0.11, STEEL, segments=12, axis="X")
                for k in range(9): a = math.tau * k / 9.0 + 0.2; rod("Spoke", (0, wy, 0.345), (0, wy + math.cos(a) * 0.295, 0.345 + math.sin(a) * 0.295), 0.009, shade(STEEL, 0.9), 5)
        with one("Bike_Frame"):
            BB, ST, HT, HB, F, Rr = (0.07, 0.31), (0.20, 0.83), (-0.36, 0.86), (-0.40, 0.68), (-0.53, 0.345), (0.52, 0.345)
            t = lambda a, b, rr, x=0.0, c=fr: rod("T", (x, a[0], a[1]), (x, b[0], b[1]), rr, c, 8)
            t(ST, HT, 0.019); t(HB, BB, 0.023); t(BB, ST, 0.020); t(HB, (-0.345, 0.91), 0.024)
            for s in (-1, 1): t(Rr, BB, 0.012, s * 0.05); t(Rr, ST, 0.011, s * 0.045); t(HB, F, 0.014, s * 0.045)
            bx("Crown", -0.06, 0.06, -0.425, -0.375, 0.65, 0.69, fr)
            t(ST, (0.235, 0.98), 0.015, 0.0, STEEL_DK); t((-0.345, 0.91), (-0.36, 1.0), 0.016, 0.0, STEEL_DK)
            make_cyl("Ring", (0.055, BB[0], BB[1]), 0.095, 0.014, STEEL_DK, segments=20, axis="X"); make_cyl("Cog", (0.055, Rr[0], Rr[1]), 0.045, 0.03, STEEL_DK, segments=14, axis="X")
            for z in (0.092, -0.092): rod("Chain", (0.055, BB[0], BB[1] + z), (0.055, Rr[0], Rr[1] + z * 0.45), 0.009, DARK, 5)
            for s in (-1, 1): a = (BB[0] - s * 0.10, BB[1] - s * 0.13); t(BB, a, 0.012, s * 0.085, STEEL); u = sorted((s * 0.085, s * 0.19)); bx("Pedal", u[0], u[1], a[0] - 0.045, a[0] + 0.045, a[1] - 0.014, a[1] + 0.014, DARK)
        make_prism("Bike_Seat", (0, 0.24, 1.0), [(-0.035, -0.15), (0.035, -0.15), (0.05, 0.0), (0.085, 0.10), (0.07, 0.14), (-0.07, 0.14), (-0.085, 0.10), (-0.05, 0.0)], 0.055, DARK)
        with one("Bike_Bars"):
            make_tube("B", [(-0.31, -0.30, 1.03), (-0.12, -0.37, 1.01), (0.12, -0.37, 1.01), (0.31, -0.30, 1.03)], 0.014, STEEL_DK, segments=8)
            for s in (-1, 1): rod("Grip", (s * 0.20, -0.335, 1.02), (s * 0.315, -0.298, 1.031), 0.019, DARK, 8); rod("Lever", (s * 0.17, -0.36, 1.005), (s * 0.27, -0.365, 0.995), 0.009, STEEL, 5)
        with one("Bike_Mudguards"):
            for wy, nm in W:
                a0 = (0.35 if nm == "Front" else -0.3); make_tube("G", [(0, wy + (r + 0.035) * math.cos(a0 + k * 0.30), 0.345 + (r + 0.035) * math.sin(a0 + k * 0.30)) for k in range(9)], 0.017, fr, segments=6)
    with one("Bike"): SB.placed(go, (XW + 0.86, 2.05, 0.0), roll=-0.085)


# ════════════════════════════════════════════════════════════════
# THE EAST WALL: THE BENCH, THE PEGBOARD, THE CHEST
# ════════════════════════════════════════════════════════════════
BX0, BY0, BY1, BZ = 1.94, 1.25, 4.95, 0.92                       # the bench's front edge, its ends, its top


def build_workbench():
    x1 = XE - 0.005
    with one("Bench_Top"):                                       # four planks and a lip at the wall
        for k in range(4):
            w = (x1 - BX0) / 4.0; bx("Plank", BX0 + k * w, BX0 + (k + 1) * w - 0.003, BY0, BY1, BZ - 0.055, BZ, shade(BENCH, (1.0, 0.94, 1.04, 0.97)[k]), chamfer=0.004)
        bx("Backsplash", x1 - 0.022, x1, BY0, BY1, BZ, BZ + 0.11, BENCH_DK)
    with one("Bench_Frame"):
        for y in (BY0 + 0.06, (BY0 + BY1) / 2.0 - 0.045, BY1 - 0.15):
            for x in (BX0 + 0.05, x1 - 0.12): bx("Bench_Leg", x, x + 0.09, y, y + 0.09, 0.0, BZ - 0.055, BENCH_DK, chamfer=0.006)
            bx("Stretcher", BX0 + 0.06, x1 - 0.04, y + 0.02, y + 0.07, 0.20, 0.27, BENCH_DK); bx("Head", BX0 + 0.06, x1 - 0.04, y + 0.02, y + 0.07, BZ - 0.14, BZ - 0.055, BENCH_DK)
        bx("Bench_Lip", BX0 + 0.03, BX0 + 0.06, BY0 + 0.04, BY1 - 0.04, BZ - 0.19, BZ - 0.055, BENCH_DK)
    bx("Bench_LowShelf", BX0 + 0.08, x1 - 0.03, BY0 + 0.08, BY1 - 0.08, 0.27, 0.295, shade(BENCH, 0.86), chamfer=0.004)
    with one("Bench_Drawers"):
        for y in (1.98, 2.46, 3.36, 3.84):
            bx("Front", BX0 + 0.012, BX0 + 0.034, y - 0.215, y + 0.215, BZ - 0.20, BZ - 0.066, BENCH); bx("Box", BX0 + 0.034, BX0 + 0.42, y - 0.19, y + 0.19, BZ - 0.18, BZ - 0.08, BENCH_DK)
            make_tube("Pull", [(BX0 + 0.014, y - 0.06, BZ - 0.135), (BX0 - 0.018, y - 0.045, BZ - 0.135), (BX0 - 0.018, y + 0.045, BZ - 0.135), (BX0 + 0.014, y + 0.06, BZ - 0.135)], 0.0085, STEEL, segments=6)

    # the vise: a turned base, the fixed jaw with its anvil, the slide, the moving jaw, the screw and its bar
    iron, vy = (0.26, 0.34, 0.42, 1.0), 1.62
    with one("Vise_Body"):
        make_lathe("Base", (BX0 + 0.17, vy, BZ), [(0.0, 0.0), (0.12, 0.0), (0.12, 0.022), (0.07, 0.035), (0.06, 0.055), (0.0, 0.055)], iron, segments=18)
        make_prism("Fixed", (BX0 + 0.17, vy, BZ + 0.05), [(-0.07, 0.0), (0.10, 0.0), (0.15, 0.05), (0.15, 0.095), (0.03, 0.10), (0.0, 0.165), (-0.075, 0.165), (-0.075, 0.09)], 0.13, iron, axis="Y")
        bx("Slide", BX0 - 0.12, BX0 + 0.14, vy - 0.032, vy + 0.032, BZ + 0.075, BZ + 0.125, STEEL_DK)
        bx("Plate", BX0 + 0.083, BX0 + 0.097, vy - 0.075, vy + 0.075, BZ + 0.165, BZ + 0.215, STEEL)
    with one("Vise_Jaw"):
        make_prism("Moving", (BX0, vy, BZ + 0.05), [(-0.10, 0.02), (0.0, 0.02), (0.02, 0.10), (0.045, 0.10), (0.045, 0.165), (-0.02, 0.165), (-0.10, 0.09)], 0.13, iron, axis="Y")
        bx("Plate", BX0 + 0.043, BX0 + 0.057, vy - 0.075, vy + 0.075, BZ + 0.165, BZ + 0.215, STEEL)
        make_cyl("Screw", (BX0 - 0.14, vy, BZ + 0.10), 0.020, 0.12, STEEL, segments=10, axis="X"); rod("Bar", (BX0 - 0.185, vy - 0.12, BZ + 0.10), (BX0 - 0.185, vy + 0.12, BZ + 0.10), 0.010, STEEL, 8)
        for s in (-1, 1): make_blob("Ball", (BX0 - 0.185, vy + s * 0.125, BZ + 0.10), 0.017, STEEL, noise=0.0, squash=1.0, rings=6, segments=8)

    for k in range(3):                                           # coffee cans of screws
        y, c = 4.36 - k * 0.20, ((0.60, 0.16, 0.13, 1.0), (0.22, 0.30, 0.50, 1.0), (0.60, 0.16, 0.13, 1.0))[k]
        with one(f"Jar_{k}"):
            x = 2.43 - 0.03 * (k % 2)
            make_lathe("Can", (x, y, BZ), [(0.0, 0.0), (0.066, 0.0), (0.066, 0.155), (0.069, 0.16), (0.060, 0.16), (0.058, 0.135), (0.0, 0.135)], c, segments=14)
            for zz in (0.035, 0.125): make_lathe("Band", (x, y, BZ + zz), [(0.0655, 0.0), (0.0685, 0.004), (0.0685, 0.014), (0.0655, 0.018)], shade(c, 1.35), segments=14, loop=True)
            rnd = random.Random(k)
            for q in range(7): make_rot_box("Screw", (x + rnd.uniform(-0.035, 0.035), y + rnd.uniform(-0.035, 0.035), BZ + 0.142), (0.05, 0.012, 0.012), STEEL if q % 3 else (0.66, 0.54, 0.28, 1.0), yaw=rnd.uniform(0, 3), pitch=rnd.uniform(-0.4, 0.4))
    with one("ShopRag"):
        make_soft_box("R", (2.18, 3.02, BZ + 0.017), (0.26, 0.20, 0.034), RED, yaw=0.18, round=0.35); make_soft_box("R2", (2.20, 3.03, BZ + 0.042), (0.24, 0.10, 0.022), shade(RED, 1.12), yaw=0.18, round=0.4)
    with one("Bench_Radio"):                                     # a carrying-handle portable, its dial and speaker, the aerial folded along the top
        rx, ry, c = 2.44, 2.62, (0.24, 0.24, 0.26, 1.0)
        make_chamfer_box("Body", (rx, ry, BZ + 0.10), (0.11, 0.34, 0.19), c, chamfer=0.018); bx("Face", rx - 0.063, rx - 0.05, ry - 0.155, ry + 0.155, BZ + 0.02, BZ + 0.18, STEEL)
        make_cyl("Speaker", (rx - 0.066, ry + 0.075, BZ + 0.085), 0.058, 0.012, DARK, segments=18, axis="X"); make_cyl("Cone", (rx - 0.073, ry + 0.075, BZ + 0.085), 0.024, 0.008, STEEL_DK, segments=12, axis="X")
        bx("Dial", rx - 0.069, rx - 0.06, ry - 0.14, ry - 0.005, BZ + 0.115, BZ + 0.155, (0.92, 0.84, 0.58, 1.0)); bx("Needle", rx - 0.073, rx - 0.066, ry - 0.08, ry - 0.072, BZ + 0.115, BZ + 0.155, RED)
        for q in range(3): make_cyl("Knob", (rx - 0.074, ry - 0.115 + q * 0.045, BZ + 0.06), 0.015, 0.022, DARK, segments=12, axis="X")
        make_tube("Handle", [(rx, ry - 0.15, BZ + 0.18), (rx, ry - 0.14, BZ + 0.235), (rx, ry + 0.14, BZ + 0.235), (rx, ry + 0.15, BZ + 0.18)], 0.011, DARK, segments=6); rod("Aerial", (rx + 0.035, ry - 0.15, BZ + 0.20), (rx + 0.035, ry + 0.15, BZ + 0.205), 0.008, STEEL, 6)
    with one("Bench_Parts_Cabinet"):                             # the little drawers
        c = (0.34, 0.36, 0.40, 1.0); y0 = 4.52
        bx("Case", 2.38, 2.575, y0, y0 + 0.36, BZ, BZ + 0.40, c)
        for r in range(6):
            for q in range(4):
                a = y0 + 0.018 + q * 0.082; bx("D", 2.366, 2.385, a, a + 0.076, BZ + 0.02 + r * 0.062, BZ + 0.074 + r * 0.062, (0.74, 0.78, 0.78, 1.0), chamfer=0.0); bx("P", 2.356, 2.368, a + 0.022, a + 0.054, BZ + 0.036 + r * 0.062, BZ + 0.046 + r * 0.062, (0.56, 0.60, 0.60, 1.0), chamfer=0.0)
    with one("Bench_Grinder"):
        gx, gy = 2.36, 2.14
        bx("Foot", gx - 0.08, gx + 0.08, gy - 0.09, gy + 0.09, BZ, BZ + 0.03, STEEL_DK); make_cyl("Motor", (gx, gy, BZ + 0.115), 0.068, 0.20, (0.26, 0.40, 0.34, 1.0), segments=18, axis="Y")
        bx("Neck", gx - 0.04, gx + 0.04, gy - 0.06, gy + 0.06, BZ + 0.025, BZ + 0.08, STEEL_DK)
        for s in (-1, 1):
            make_cyl("Wheel", (gx, gy + s * 0.145, BZ + 0.115), 0.076, 0.030, (0.62, 0.60, 0.56, 1.0), segments=20, axis="Y"); make_cyl("Guard", (gx + 0.012, gy + s * 0.145, BZ + 0.12), 0.088, 0.022, STEEL_DK, segments=20, axis="Y"); make_cyl("Nut", (gx, gy + s * 0.168, BZ + 0.115), 0.016, 0.018, STEEL, segments=8, axis="Y")
            bx("Rest", gx - 0.12, gx - 0.07, gy + s * 0.145 - 0.025, gy + s * 0.145 + 0.025, BZ + 0.085, BZ + 0.10, STEEL); rod("Spindle", (gx, gy, BZ + 0.115), (gx, gy + s * 0.15, BZ + 0.115), 0.014, STEEL_DK, 8); bx("RestArm", gx - 0.075, gx - 0.03, gy + s * 0.118 - 0.012, gy + s * 0.118 + 0.022, BZ + 0.088, BZ + 0.098, STEEL_DK)
    with one("Bench_Drill"):                                     # standing in its charger
        dx, dy, c = 2.42, 3.66, (0.80, 0.62, 0.16, 1.0)
        bx("Charger", dx - 0.07, dx + 0.07, dy - 0.06, dy + 0.06, BZ, BZ + 0.05, DARK); bx("Pack", dx - 0.05, dx + 0.05, dy - 0.038, dy + 0.038, BZ + 0.05, BZ + 0.10, DARK)
        make_prism("Grip", (dx, dy, BZ + 0.10), [(-0.03, 0.0), (0.025, 0.0), (0.045, 0.11), (-0.015, 0.11)], 0.042, c, axis="Y")
        make_cyl("Body", (dx - 0.01, dy, BZ + 0.235), 0.036, 0.17, c, segments=14, axis="X"); make_cyl("Chuck", (dx - 0.12, dy, BZ + 0.235), 0.021, 0.06, DARK, segments=12, axis="X"); rod("Bit", (dx - 0.14, dy, BZ + 0.235), (dx - 0.20, dy, BZ + 0.235), 0.008, STEEL, 6)
    with one("Bench_Mug"):
        c = (0.24, 0.34, 0.44, 1.0); make_lathe("M", (2.12, 3.44, BZ), [(0.0, 0.0), (0.038, 0.0), (0.041, 0.095), (0.034, 0.095), (0.032, 0.02), (0.0, 0.02)], c, segments=16)
        make_cyl("Coffee", (2.12, 3.44, BZ + 0.075), 0.0335, 0.006, (0.24, 0.15, 0.09, 1.0), segments=16); make_tube("H", [(2.08, 3.44, BZ + 0.078), (2.055, 3.44, BZ + 0.07), (2.052, 3.44, BZ + 0.035), (2.084, 3.44, BZ + 0.022)], 0.0085, c, segments=6)
    with one("Bench_Lamp"):                                      # the arm lamp clamped to the back edge
        lx, ly, c = 2.52, 3.22, (0.28, 0.42, 0.36, 1.0)
        bx("Clamp", lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, BZ, BZ + 0.09, DARK); make_tube("Arm", [(lx, ly, BZ + 0.08), (lx - 0.03, ly + 0.04, BZ + 0.42), (lx - 0.22, ly - 0.02, BZ + 0.66)], 0.013, c, segments=8)
        def hood(): make_lathe("Shade", (0, 0, -0.16), [(0.095, 0.0), (0.085, 0.05), (0.045, 0.12), (0.035, 0.17), (0.0, 0.17), (0.0, 0.15), (0.03, 0.10), (0.075, 0.045), (0.086, 0.0)], c, segments=18); make_blob("Bulb", (0, 0, -0.10), 0.034, GLOW, noise=0.0, rings=6, segments=10)
        SB.placed(hood, (lx - 0.24, ly - 0.025, BZ + 0.68), roll=0.35)
    with one("Bench_Notepad"):
        make_rot_box("Pad", (2.14, 3.98, BZ + 0.008), (0.21, 0.15, 0.016), (0.90, 0.84, 0.52, 1.0), yaw=0.15); make_rot_box("Pencil", (2.13, 4.10, BZ + 0.008), (0.17, 0.013, 0.013), (0.80, 0.60, 0.18, 1.0), yaw=0.5)
        make_soft_box("Tape", (2.16, 4.60, BZ + 0.037), (0.075, 0.075, 0.074), (0.82, 0.66, 0.16, 1.0), round=0.35)

    # under the bench: the steel toolbox, the cooler, the saw's case, a crate of rags, the shop vacuum
    z = 0.295
    with one("Under_Toolbox"):
        bx("Box", 2.06, 2.30, 1.48, 1.98, z, z + 0.17, STEEL_DK); make_prism("Lid", (2.18, 1.73, z + 0.17), [(-0.12, 0.0), (0.12, 0.0), (0.09, 0.055), (-0.09, 0.055)], 0.50, shade(STEEL_DK, 1.15), axis="Y")
        make_tube("Grip", [(2.18, 1.64, z + 0.225), (2.18, 1.65, z + 0.262), (2.18, 1.81, z + 0.262), (2.18, 1.82, z + 0.225)], 0.010, STEEL, segments=6); bx("Latch", 2.052, 2.064, 1.70, 1.76, z + 0.12, z + 0.19, STEEL)
    with one("Cooler"):
        make_soft_box("B", (2.26, 2.52, z + 0.145), (0.34, 0.56, 0.29), RED, round=0.14); make_soft_box("L", (2.26, 2.52, z + 0.31), (0.355, 0.575, 0.075), WHITE, round=0.2)
        for s in (-1, 1): make_tube("H", [(2.16, 2.52 + s * 0.285, z + 0.24), (2.16, 2.52 + s * 0.31, z + 0.19), (2.36, 2.52 + s * 0.31, z + 0.19), (2.36, 2.52 + s * 0.285, z + 0.24)], 0.011, WHITE, segments=6)
    with one("Under_Saw_Case"):
        make_chamfer_box("C", (2.27, 3.30, z + 0.15), (0.24, 0.42, 0.30), (0.26, 0.32, 0.30, 1.0), chamfer=0.03); bx("S", 2.140, 2.40, 3.085, 3.515, z + 0.14, z + 0.155, DARK); make_tube("G", [(2.15, 3.23, z + 0.29), (2.12, 3.24, z + 0.32), (2.12, 3.36, z + 0.32), (2.15, 3.37, z + 0.29)], 0.011, DARK, segments=6)
    with one("Under_Crate"):
        for zz in (0.0, 0.10, 0.20):
            for a, b, c, d in ((2.08, 2.10, 3.60, 4.02), (2.42, 2.44, 3.60, 4.02), (2.10, 2.42, 3.60, 3.62), (2.10, 2.42, 4.00, 4.02)): bx("F", a, b, c, d, z + zz, z + zz + 0.08, PINE, chamfer=0.0)
        for a in (2.10, 2.40):
            for c in (3.62, 3.98): bx("Post", a, a + 0.02, c, c + 0.02, z, z + 0.28, shade(PINE, 0.9), chamfer=0.0)
        bx("Bot", 2.09, 2.43, 3.61, 4.01, z, z + 0.02, shade(PINE, 0.8))
        for k in range(4): make_soft_box("Rag", (2.19 + 0.13 * (k % 2), 3.72 + 0.06 * k, z + 0.24 + 0.02 * (k % 2)), (0.16, 0.15, 0.14), (WHITE, (0.70, 0.62, 0.52, 1.0), (0.42, 0.50, 0.58, 1.0), RED)[k], round=0.6, yaw=0.5 * k)
    with one("Under_Shop_Vac"):
        vx, vy = 2.26, 4.44
        make_lathe("Tub", (vx, vy, z), [(0.0, 0.04), (0.15, 0.04), (0.17, 0.08), (0.18, 0.28), (0.0, 0.28)], (0.72, 0.72, 0.70, 1.0), segments=20); make_lathe("Head", (vx, vy, z + 0.28), [(0.0, 0.0), (0.19, 0.0), (0.19, 0.04), (0.13, 0.09), (0.10, 0.13), (0.0, 0.14)], (0.22, 0.32, 0.50, 1.0), segments=20)
        for k in range(4): a = 0.8 + k * math.pi / 2.0; make_blob("Castor", (vx + math.cos(a) * 0.15, vy + math.sin(a) * 0.15, z + 0.028), 0.028, DARK, noise=0.0, squash=1.0, rings=6, segments=8)
        make_tube("Hose", [(vx - 0.17, vy, z + 0.20), (vx - 0.21, vy + 0.03, z + 0.22), (vx - 0.19, vy + 0.14, z + 0.27), (vx - 0.06, vy + 0.21, z + 0.31), (vx + 0.10, vy + 0.19, z + 0.33)], 0.022, DARK, segments=8)
    with one("Bench_Mat"):                                       # a ribbed rubber mat where he stands to work
        bx("M", 1.24, 1.84, 3.10, 4.72, 0.0, 0.014, (0.20, 0.20, 0.21, 1.0), chamfer=0.006)
        for k in range(9): bx("Rib", 1.27, 1.81, 3.17 + k * 0.175, 3.25 + k * 0.175, 0.012, 0.018, (0.26, 0.26, 0.27, 1.0), chamfer=0.0)
    with one("Shop_Stool"):                                      # a turned seat on four splayed legs, drawn up to the bench
        sx, sy = 1.60, 2.72
        make_lathe("Seat", (sx, sy, 0.63), [(0.0, 0.0), (0.155, 0.0), (0.175, 0.015), (0.175, 0.035), (0.155, 0.048), (0.0, 0.04)], BENCH, segments=22)
        legs = [(math.cos(a), math.sin(a)) for a in (0.785, 2.356, 3.927, 5.498)]
        for c, s in legs: rod("Leg", (sx + c * 0.10, sy + s * 0.10, 0.635), (sx + c * 0.21, sy + s * 0.21, 0.0), 0.017, BENCH_DK, 8)
        for k in range(4): a, b = legs[k], legs[(k + 1) % 4]; h = 0.22 + 0.05 * (k % 2); q = 0.21 - 0.11 * h / 0.635; rod("Rung", (sx + a[0] * q, sy + a[1] * q, h), (sx + b[0] * q, sy + b[1] * q, h), 0.012, BENCH_DK, 6)


def build_pegboard():
    """The board in its frame and what hangs on it, every tool cut to its own
    outline and set against the board. u runs along the wall (y), v up (z)."""
    y0, y1, z0, z1 = 1.38, 4.86, 1.14, 2.26
    F = XE - 0.035                                               # the board's face
    with one("Pegboard"):
        bx("Board", F, XE, y0, y1, z0, z1, PEG, chamfer=0.0)
        for a, b, c, d in ((y0 - 0.04, y1 + 0.04, z0 - 0.045, z0), (y0 - 0.04, y1 + 0.04, z1, z1 + 0.045), (y0 - 0.04, y0, z0, z1), (y1, y1 + 0.04, z0, z1)): bx("Frame", F - 0.014, XE, a, b, c, d, BENCH_DK, chamfer=0.004)
        for y in (2.54, 3.70): bx("Joint", F - 0.004, F + 0.01, y - 0.006, y + 0.006, z0, z1, shade(PEG, 0.7), chamfer=0.0)

    def cut(u, v, poly, col, t=0.026, nm="P"):                   # an outline, `t` thick, on the board
        make_prism(nm, (F - t / 2.0 + 0.002, u, v), poly, t, col, axis="X")

    def rect(u, v, du, dv, col, t=0.024, nm="R"):
        bx(nm, F - t, F + 0.002, u - du, u + du, v - dv, v + dv, col, chamfer=0.004 if min(du, dv, t) > 0.012 else 0.0)

    wood, grip = (0.70, 0.50, 0.30, 1.0), (0.80, 0.58, 0.14, 1.0)
    with one("Tool_0"):                                          # two handsaws, a hacksaw
        for k, (u, v) in enumerate(((4.42, 2.03), (4.38, 1.82))):
            s = 1.0 - 0.12 * k; cut(u, v, [(-0.40 * s, 0.035), (-0.40 * s, -0.01), (0.12, -0.085), (0.14, 0.055)], STEEL, 0.014, "Blade")
            cut(u + 0.20, v - 0.005, [(-0.075, -0.08), (0.0, -0.09), (0.06, -0.075), (0.075, 0.03), (0.05, 0.075), (-0.02, 0.07), (-0.07, 0.05)], wood, 0.034, "Handle"); cut(u + 0.212, v - 0.01, [(-0.022, -0.045), (0.022, -0.04), (0.028, 0.03), (-0.014, 0.035)], PEG, 0.037, "Hole")
        make_tube("Hacksaw", [(F - 0.014, 4.10, 1.53), (F - 0.014, 4.10, 1.63), (F - 0.014, 4.44, 1.63), (F - 0.014, 4.46, 1.53)], 0.0105, STEEL_DK, segments=6); rect(4.28, 1.527, 0.18, 0.010, STEEL, 0.018); cut(4.50, 1.55, [(-0.03, -0.07), (0.02, -0.075), (0.04, 0.05), (-0.03, 0.08)], RED, 0.034)
    with one("Tool_1"):                                          # hammers and a mallet
        for k, (u, h, c) in enumerate(((3.86, 0.33, wood), (3.70, 0.31, (0.20, 0.30, 0.48, 1.0)), (3.55, 0.28, wood))):
            v = 1.96
            cut(u, v, [(-0.014, 0.0), (0.014, 0.0), (0.017, -h * 0.55), (0.020, -h), (-0.020, -h), (-0.017, -h * 0.55)], c, 0.030, "Haft")
            if k < 2: cut(u, v + 0.012, [(-0.070, 0.024), (-0.05, -0.010), (-0.02, -0.020), (0.03, -0.022), (0.036, -0.026), (0.062, -0.026), (0.062, 0.026), (0.036, 0.026), (0.02, 0.020), (-0.04, 0.020)], STEEL_DK, 0.036, "Head")
            else: rect(u, v + 0.02, 0.060, 0.040, DARK, 0.060, "Mallet")
    with one("Tool_2"):                                          # the four-foot level along the top, the framing square, a chalk line
        rect(3.02, 2.185, 0.60, 0.032, (0.82, 0.66, 0.16, 1.0), 0.030, "Level")
        for u in (2.55, 3.02, 3.49): rect(u, 2.185, 0.040, 0.016, (0.72, 0.86, 0.50, 1.0), 0.033, "Vial")
        cut(3.27, 1.52, [(-0.22, 0.52), (-0.22, -0.04), (0.16, -0.04), (0.16, 0.01), (-0.17, 0.01), (-0.17, 0.52)], STEEL, 0.014, "Square")
        make_soft_box("Chalk", (F - 0.026, 3.33, 1.68), (0.05, 0.065, 0.13), BLUE, round=0.4)
    with one("Tool_3"):                                          # pliers, snips, cutters: two handles and a nose each
        for k in range(5):
            u, v, c, s = 2.92 - k * 0.135, 2.00, (RED, BLUE, RED, grip, DARK)[k], (1.0, 1.0, 0.85, 1.15, 0.8)[k]
            for q in (-1, 1): cut(u, v, [(q * 0.004, -0.01), (q * 0.022, -0.02), (q * 0.042 * s, -0.12 * s), (q * 0.036 * s, -0.17 * s), (q * 0.016 * s, -0.165 * s), (q * 0.020 * s, -0.10 * s), (q * -0.004, -0.03)], c, 0.028, "Handle")
            cut(u, v, [(-0.026, -0.022), (0.026, -0.022), (0.030, 0.012), (0.012, 0.075 * s), (-0.012, 0.075 * s), (-0.030, 0.012)], STEEL_DK, 0.030, "Nose")
    with one("Tool_4"):                                          # the wrenches in order of size, then two adjustables
        for k in range(9):
            u, L, w = 2.92 - k * 0.077, 0.29 - k * 0.018, 0.021 - k * 0.0008; v = 1.72
            cut(u, v, [(-w * 0.62, -0.02), (w * 0.62, -0.02), (w * 0.62, -L + 0.02), (-w * 0.62, -L + 0.02)], STEEL, 0.018, "Shank"); make_cyl("Ring", (F - 0.010, u, v - L), w * 1.25, 0.022, STEEL, segments=12, axis="X"); cut(u, v, [(-w * 1.5, -0.028), (w * 1.5, -0.028), (w * 1.6, 0.012), (w * 0.8, 0.032), (w * 0.4, 0.0), (-w * 0.4, 0.0), (-w * 0.8, 0.032), (-w * 1.6, 0.012)], STEEL, 0.022, "Jaw")
        for k, u in enumerate((2.14, 2.01)):
            L = 0.27 - k * 0.05; cut(u, 1.72, [(-0.017, 0.0), (0.017, 0.0), (0.013, -L), (-0.013, -L)], STEEL_DK, 0.022, "Shank"); cut(u, 1.72, [(-0.03, -0.02), (0.03, -0.02), (0.045, 0.03), (0.03, 0.065), (0.012, 0.06), (0.012, 0.025), (-0.015, 0.025), (-0.018, 0.07), (-0.035, 0.05)], STEEL_DK, 0.028, "Jaw")
    with one("Tool_5"):                                          # the screwdriver rack and the chisels
        rect(3.74, 1.475, 0.27, 0.018, wood, 0.060, "Rack")
        for k in range(8):
            u, c = 3.51 + k * 0.066, (RED, grip, RED, grip, BLUE, (0.86, 0.44, 0.12, 1.0), wood, wood)[k]
            make_cyl("Handle", (F - 0.032, u, 1.535), 0.0165, 0.10, c, segments=10); rect(u, 1.40, 0.008 if k < 6 else 0.013, 0.065 - 0.005 * (k % 3), STEEL, 0.040, "Shaft")
    with one("Tool_6"):                                          # bar clamps hung in a row, a crowbar, a pipe wrench
        for k in range(4):
            u, L = 1.80 - k * 0.095, 0.66 - 0.08 * k; v = 2.16
            rect(u, v - L / 2.0, 0.011, L / 2.0, STEEL, 0.020, "Bar")
            for zz in (-0.01, -L * 0.52): cut(u, v + zz, [(-0.014, -0.028), (0.014, -0.028), (0.014, 0.028), (-0.014, 0.028)], RED, 0.085, "Jaw")
            make_cyl("Handle", (F - 0.05, u, v - L * 0.52 - 0.075), 0.015, 0.10, wood, segments=10)
        make_tube("Crowbar", [(F - 0.013, 2.30, 2.09), (F - 0.013, 2.265, 2.125), (F - 0.013, 2.23, 2.09), (F - 0.013, 2.23, 1.88), (F - 0.013, 2.23, 1.80)], 0.0115, BLUE, segments=6)
        cut(2.12, 2.10, [(-0.018, 0.0), (0.018, 0.0), (0.014, -0.28), (-0.014, -0.28)], RED, 0.026, "Pipe"); cut(2.12, 2.10, [(-0.03, -0.03), (0.04, -0.03), (0.05, 0.04), (-0.035, 0.05), (-0.035, 0.025), (0.015, 0.012), (-0.03, 0.0)], STEEL_DK, 0.032, "PipeJaw")
    with one("Tool_Shelf"):                                      # a short shelf at the board's foot: sprays, a roll of tape
        bx("S", F - 0.12, F + 0.004, 1.44, 2.02, 1.185, 1.205, BENCH)
        for u in (1.48, 1.96): make_prism("B", (F - 0.055, u, 1.185), [(-0.055, 0.0), (0.056, 0.0), (0.056, -0.04)], 0.022, BENCH_DK, axis="Y")
        for k, c in enumerate(((0.24, 0.34, 0.58, 1.0), (0.84, 0.72, 0.20, 1.0), WHITE, RED)):
            u = 1.52 + k * 0.085; make_lathe("Spray", (F - 0.062, u, 1.205), [(0.0, 0.0), (0.030, 0.0), (0.030, 0.145), (0.020, 0.16), (0.020, 0.19), (0.0, 0.19)], c, segments=12); make_lathe("Cap", (F - 0.062, u, 1.365), [(0.0, 0.0), (0.0225, 0.0), (0.0225, 0.038), (0.0, 0.038)], shade(c, 0.6), segments=12)
        make_cyl("TapeRoll", (F - 0.06, 1.90, 1.255), 0.05, 0.045, STEEL, segments=18, axis="X")


def build_tool_chest():
    """The rolling cabinet and the top box on it, drawers facing the room (west)."""
    x0, x1, y0, y1 = 2.10, 2.56, 0.30, 1.06
    with one("ToolChest"):
        for x in (x0 + 0.07, x1 - 0.07):
            for y in (y0 + 0.09, y1 - 0.09): make_cyl("ToolChest_Caster", (x, y, 0.062), 0.062, 0.035, RUBBER, segments=14, axis="X"); bx("Fork", x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0.09, 0.145, STEEL_DK)
        bx("Cab", x0, x1, y0, y1, 0.14, 0.93, RED, chamfer=0.014); bx("Mat", x0 - 0.008, x1 + 0.006, y0 - 0.008, y1 + 0.008, 0.925, 0.945, DARK)
        bx("Top", x0 + 0.03, x1, y0 + 0.02, y1 - 0.02, 0.945, 1.32, RED, chamfer=0.014); bx("Lid", x0 + 0.015, x1 + 0.004, y0 + 0.008, y1 - 0.008, 1.30, 1.375, shade(RED, 1.10), chamfer=0.018)
        def drawer(x, z0, z1, a, b):
            bx("Drawer", x - 0.014, x + 0.004, a, b, z0 + 0.005, z1 - 0.005, shade(RED, 0.90), chamfer=0.0); bx("Pull", x - 0.034, x - 0.010, a + 0.03, b - 0.03, z1 - 0.030, z1 - 0.010, STEEL, chamfer=0.005)
        for za, zb in ((0.18, 0.40), (0.40, 0.58), (0.58, 0.71), (0.71, 0.81), (0.81, 0.90)): drawer(x0, za, zb, y0 + 0.03, y1 - 0.03)
        for za, zb in ((0.96, 1.08), (1.08, 1.18)): drawer(x0 + 0.03, za, zb, y0 + 0.05, y1 - 0.05)
        for a, b in ((y0 + 0.05, (y0 + y1) / 2.0 - 0.005), ((y0 + y1) / 2.0 + 0.005, y1 - 0.05)): drawer(x0 + 0.03, 1.18, 1.275, a, b)
        make_tube("Push", [(x0 + 0.08, y1, 0.84), (x0 + 0.08, y1 + 0.055, 0.84), (x1 - 0.08, y1 + 0.055, 0.84), (x1 - 0.08, y1, 0.84)], 0.014, STEEL, segments=8)
        make_cyl("Lock", (x0 + 0.012, y1 - 0.09, 1.338), 0.014, 0.014, STEEL, segments=10, axis="X")
    with one("ToolChest_Case"):                                  # a socket case and gloves on top
        make_chamfer_box("C", (2.36, 0.58, 1.41), (0.26, 0.36, 0.07), (0.22, 0.24, 0.27, 1.0), chamfer=0.012); bx("H", 2.215, 2.235, 0.52, 0.64, 1.40, 1.42, STEEL)
        for k in range(2): make_soft_box("Glove", (2.33 + 0.05 * k, 0.90, 1.392 + k * 0.028), (0.24, 0.11, 0.032), (0.74, 0.62, 0.40, 1.0), round=0.5, yaw=0.25 * k)
    with one("Wall_Clock"):                                      # two minutes past five
        cy, cz, x = 0.72, 2.02, XE
        make_cyl("Rim", (x - 0.018, cy, cz), 0.155, 0.036, DARK, segments=28, axis="X"); make_cyl("Face", (x - 0.028, cy, cz), 0.138, 0.028, PAPER, segments=28, axis="X")
        def hand(a, L, w, c, q):                                 # a clockwise from twelve; facing east the eye's right is south (-y)
            d = (-math.sin(a), math.cos(a)); p = (d[1], -d[0]); f = lambda r, s: (cy + d[0] * r + p[0] * s, cz + d[1] * r + p[1] * s)
            pts = [f(-0.02, w), f(L, w * 0.6), f(L, -w * 0.6), f(-0.02, -w)]; SB.loft("Hand", [[(x - 0.040 - q, u, v) for u, v in pts], [(x - 0.048 - q, u, v) for u, v in pts]], c)
        for k in range(12): a = math.tau * k / 12; make_rot_box("Tick", (x - 0.042, cy - math.sin(a) * 0.118, cz + math.cos(a) * 0.118), (0.006, 0.010, 0.024), DARK, roll=a)
        hand(math.tau * (5 + 2 / 60.0) / 12.0, 0.072, 0.009, DARK, 0.0); hand(math.tau * 2 / 60.0, 0.108, 0.007, DARK, 0.006); make_cyl("Pin", (x - 0.048, cy, cz), 0.010, 0.016, RED, segments=10, axis="X")
    with one("Fire_Extinguisher"):                               # on the door's east pier
        ex, ey = 1.92, 0.10
        make_lathe("E", (ex, ey, 1.02), [(0.0, 0.0), (0.060, 0.0), (0.066, 0.02), (0.066, 0.33), (0.045, 0.385), (0.022, 0.40), (0.022, 0.43), (0.0, 0.43)], (0.76, 0.12, 0.10, 1.0), segments=18); bx("Lever", ex - 0.09, ex + 0.03, ey - 0.014, ey + 0.014, 1.455, 1.475, DARK); bx("Lever2", ex - 0.08, ex + 0.03, ey - 0.014, ey + 0.014, 1.492, 1.508, DARK); bx("Valve", ex - 0.02, ex + 0.03, ey - 0.018, ey + 0.018, 1.44, 1.50, STEEL)
        make_tube("Hose", [(ex + 0.03, ey, 1.47), (ex + 0.085, ey, 1.44), (ex + 0.085, ey, 1.20), (ex + 0.075, ey, 1.12)], 0.013, DARK, segments=6); bx("Label", ex - 0.045, ex + 0.045, ey + 0.05, ey + 0.071, 1.13, 1.27, PAPER, chamfer=0.004); bx("Bracket", ex - 0.05, ex + 0.05, 0.0, 0.05, 1.10, 1.30, STEEL_DK)
    with one("Outlets"):
        for side, at, u, z in (("E", XE, 1.18, 1.08), ("E", XE, 5.04, 1.08), ("N", YN, 0.98, 1.08), ("W", XW, 4.86, 0.46), ("S", YS, 2.36, 1.08)):
            flat("Plate", side, at, u - 0.04, u + 0.04, 0.0, 0.012, z - 0.06, z + 0.06, WHITE)
            for s in (-1, 1): flat("Sock", side, at, u - 0.018, u + 0.018, 0.01, 0.016, z + s * 0.026 - 0.014, z + s * 0.026 + 0.014, shade(WHITE, 0.72), chamfer=0.0)


def build_east_end():
    """Past the bench: the tall steel cabinet, the step-ladder folded in the corner, the hose and the cords."""
    x0, x1, y0, y1, h, c = XE - 0.50, XE - 0.035, 5.14, 6.06, 1.86, (0.40, 0.44, 0.45, 1.0)
    with one("Steel_Cabinet"):
        bx("Case", x0, x1, y0, y1, 0.05, h, c, chamfer=0.010); bx("Kick", x0 + 0.03, x1, y0 + 0.02, y1 - 0.02, 0.0, 0.05, DARK)
        ym = (y0 + y1) / 2.0
        for a, b in ((y0 + 0.015, ym - 0.004), (ym + 0.004, y1 - 0.015)):
            bx("Door", x0 - 0.016, x0 + 0.004, a, b, 0.08, h - 0.03, shade(c, 1.07), chamfer=0.005)
            for k in range(4): bx("Louvre", x0 - 0.022, x0 - 0.012, a + 0.10, b - 0.10, h - 0.22 - k * 0.030, h - 0.206 - k * 0.030, shade(c, 0.62), chamfer=0.0)
        bx("Handle", x0 - 0.042, x0 - 0.014, ym + 0.030, ym + 0.055, 0.92, 1.08, STEEL); make_cyl("Lock", (x0 - 0.02, ym + 0.042, 1.13), 0.013, 0.014, STEEL, segments=10, axis="X")
    with one("Steel_Cabinet_Top"):
        carton(2.33, 5.40, h, 0.38, 0.44, 0.28, CARD, False); make_chamfer_box("Case", (2.33, 5.84, h + 0.10), (0.36, 0.34, 0.20), (0.24, 0.30, 0.38, 1.0), chamfer=0.03); bx("Hd", 2.13, 2.15, 5.78, 5.90, h + 0.10, h + 0.13, DARK)

    def ladder():                                                # folded, feet at 0, against a wall at y 0 behind it: rails up z, width along x
        al, yel = (0.70, 0.71, 0.72, 1.0), (0.80, 0.60, 0.14, 1.0); H = 1.95
        for s in (-1, 1): beam("Rail", (s * 0.24, 0.10, 0.0), (s * 0.17, 0.04, H), 0.028, 0.060, yel); beam("Back", (s * 0.23, 0.02, 0.0), (s * 0.165, 0.005, H - 0.10), 0.024, 0.030, yel); u = sorted((s * 0.24 - 0.03, s * 0.24 + 0.03)); bx("Foot", u[0], u[1], 0.06, 0.14, 0.0, 0.035, DARK)
        for k in range(6): z = 0.27 + k * 0.285; w = 0.235 - 0.036 * z; y = 0.10 - 0.031 * z; bx("Tread", -w, w, y - 0.045, y + 0.040, z - 0.013, z + 0.013, al)
        bx("Cap", -0.20, 0.20, -0.03, 0.10, H - 0.02, H + 0.05, RED)
        for z in (0.6, 1.2): bx("RearBar", -0.20, 0.20, 0.004, 0.028, z, z + 0.028, al)
    with one("Step_Ladder"):
        SB.placed(ladder, (XE - 0.055, 6.60, 0.0), yaw=math.radians(90))
    with one("Hung_Cords"):                                      # a hose and two extension cords coiled on their hooks, the back wall's east end
        def coil(x, z, r, n, col, t):
            for k in range(n):
                q = r - 0.012 * (k % 3); sq = 1.18 + 0.04 * k
                make_tube("Coil", [(x + q * math.sin(a) + 0.01 * k, YN - 0.035 - 0.022 * (k % 3) - 0.010 * (k // 3), z - q * sq * math.cos(a) - q * 0.55) for a in [math.tau * j / 15 for j in range(16)]], t, col if k % 2 else shade(col, 1.12), segments=5)
            make_cyl("Hook", (x, YN - 0.05, z + r * 0.50), 0.014, 0.10, STEEL, segments=8, axis="Y"); bx("Pad", x - 0.05, x + 0.05, YN - 0.015, YN, z + r * 0.40, z + r * 0.62, STEEL_DK)
        coil(1.18, 1.86, 0.20, 5, (0.24, 0.42, 0.28, 1.0), 0.017); coil(1.72, 1.90, 0.135, 3, (0.84, 0.42, 0.12, 1.0), 0.0125); coil(2.08, 1.90, 0.13, 3, (0.84, 0.42, 0.12, 1.0), 0.0125)


def build_mower():
    """A push mower: a stamped deck, the engine and its shroud on it, the bag behind, the handle."""
    def go():                                                    # nose toward -y, ground at 0
        blk = DARK
        with one("Mower_Deck"):
            SB.loft("Deck", [[(math.cos(a) * w * (1.0 + 0.10 * abs(math.sin(2 * a))), math.sin(a) * d - 0.02, z) for a in [math.tau * k / 20 for k in range(20)]] for z, w, d in ((0.085, 0.27, 0.33), (0.18, 0.27, 0.33), (0.225, 0.235, 0.29), (0.235, 0.12, 0.14))], RED)
            make_lathe("Skirt", (0, -0.02, 0.07), [(0.0, 0.0), (0.24, 0.0), (0.24, 0.03), (0.0, 0.03)], blk, segments=18)
            bx("Chute", 0.20, 0.34, -0.10, 0.10, 0.09, 0.19, blk)
        with one("Mower_Engine"):
            make_lathe("Shroud", (0, -0.06, 0.23), [(0.0, 0.0), (0.14, 0.0), (0.15, 0.05), (0.15, 0.10), (0.11, 0.15), (0.0, 0.165)], blk, segments=20); make_lathe("Grate", (0, -0.06, 0.39), [(0.0, 0.0), (0.075, 0.0), (0.07, 0.018), (0.0, 0.018)], STEEL, segments=16)
            make_chamfer_box("Tank", (0.14, 0.02, 0.31), (0.12, 0.17, 0.12), WHITE, chamfer=0.02); make_cyl("Cap", (0.15, 0.03, 0.385), 0.028, 0.03, blk, segments=12); make_chamfer_box("Filter", (-0.16, -0.10, 0.31), (0.08, 0.12, 0.10), STEEL_DK, chamfer=0.015)
            make_cyl("Muffler", (0.02, -0.24, 0.29), 0.040, 0.10, STEEL, segments=12, axis="X"); rod("Starter", (0.0, 0.05, 0.36), (0.10, 0.36, 0.52), 0.010, blk, 5)
        with one("Mower_Wheels"):
            for s in (-1, 1):
                for y, r in ((-0.30, 0.095), (0.27, 0.115)): make_cyl("Mower_Wheel", (s * 0.31, y, r), r, 0.052, RUBBER, segments=18, axis="X"); make_cyl("Hub", (s * 0.315, y, r), r * 0.58, 0.056, (0.74, 0.74, 0.72, 1.0), segments=14, axis="X")
            for y, r in ((-0.30, 0.095), (0.27, 0.115)): rod("Axle", (-0.31, y, 0.082), (0.31, y, 0.082), 0.011, STEEL_DK, 6)
        with one("Mower_Handle"):
            for s in (-1, 1): make_tube("Mower_Handle_Rail", [(s * 0.22, 0.26, 0.17), (s * 0.23, 0.52, 0.56), (s * 0.23, 0.78, 0.96)], 0.0135, STEEL_DK, segments=8); make_cyl("Knob", (s * 0.245, 0.52, 0.56), 0.026, 0.035, blk, segments=10, axis="X")
            make_tube("Top", [(-0.23, 0.77, 0.945), (-0.19, 0.82, 1.02), (0.19, 0.82, 1.02), (0.23, 0.77, 0.945)], 0.0165, blk, segments=8); make_tube("Bail", [(-0.21, 0.74, 0.92), (-0.17, 0.765, 1.01), (0.17, 0.765, 1.01), (0.21, 0.74, 0.92)], 0.0095, RED, segments=6)
        with one("Mower_Bag"):
            make_soft_box("Bag", (0, 0.50, 0.33), (0.38, 0.46, 0.34), (0.22, 0.23, 0.24, 1.0), round=0.35); bx("BagTop", -0.18, 0.18, 0.30, 0.68, 0.47, 0.50, (0.32, 0.33, 0.34, 1.0))
    with one("Mower"): SB.placed(go, (1.42, 6.12, 0.0), yaw=math.radians(-12))


# ════════════════════════════════════════════════════════════════
# THE NORTH WALL: THE WINDOW, THE FREEZER, THE HEATER, THE FURNACE
# ════════════════════════════════════════════════════════════════

def build_north_wall():
    with one("Rear_Window"):                                     # a sash whose rails run between its stiles, casing, a stool and its apron
        l, r, b, t, y = WIN_X - WIN_W / 2.0, WIN_X + WIN_W / 2.0, WIN_Z0, WIN_Z1, YN + 0.10
        w = lambda x0, x1, z0, z1, d=0.035, col=TRIM: bx("S", x0, x1, y - d, y + d, z0, z1, col, chamfer=0.0)
        w(l - 0.005, l + 0.055, b - 0.005, t + 0.005); w(r - 0.055, r + 0.005, b - 0.005, t + 0.005); w(l + 0.055, r - 0.055, b - 0.005, b + 0.06); w(l + 0.055, r - 0.055, t - 0.055, t + 0.005)
        w(WIN_X - 0.022, WIN_X + 0.022, b + 0.06, t - 0.055, 0.026); m = (b + t) / 2.0; w(l + 0.055, WIN_X - 0.022, m - 0.024, m + 0.024, 0.030); w(WIN_X + 0.022, r - 0.055, m - 0.024, m + 0.024, 0.030)
        for a, c in ((l - 0.10, l + 0.004), (r - 0.004, r + 0.10)): flat("Case", "N", YN, a, c, -0.004, 0.028, b, t + 0.10, TRIM)
        flat("CaseT", "N", YN, l + 0.004, r - 0.004, -0.004, 0.028, t - 0.004, t + 0.10, TRIM)
        for a, c in ((l - 0.001, l + 0.012), (r - 0.012, r + 0.001)): bx("Reveal", a, c, YN + 0.001, YN + 0.199, b, t, TRIM, chamfer=0.0)
        bx("RevealT", l + 0.012, r - 0.012, YN + 0.001, YN + 0.199, t - 0.012, t + 0.001, TRIM, chamfer=0.0)
        bx("Stool", l - 0.13, r + 0.13, YN - 0.085, YN + 0.068, b - 0.034, b + 0.003, TRIM, chamfer=0.006); flat("Apron", "N", YN, l - 0.10, r + 0.10, -0.004, 0.022, b - 0.115, b - 0.034, TRIM)
        make_prism("Latch", (WIN_X, y - 0.030, m + 0.024), [(-0.03, 0.0), (0.03, 0.0), (0.012, 0.022), (-0.012, 0.022)], 0.022, STEEL, axis="Y")
    bx("Rear_Window_Glass", WIN_X - WIN_W / 2.0 + 0.05, WIN_X + WIN_W / 2.0 - 0.05, YN + 0.093, YN + 0.107, WIN_Z0 + 0.05, WIN_Z1 - 0.05, SK.GLASS, chamfer=0.0)
    with one("Freezer"):
        x0, x1, y0, y1 = WIN_X - 0.60, WIN_X + 0.60, 6.48, 7.13
        for x in (x0 + 0.05, x1 - 0.11): bx("Foot", x, x + 0.06, y0 + 0.04, y1 - 0.04, 0.0, 0.05, DARK)
        make_soft_box("Body", ((x0 + x1) / 2.0, (y0 + y1) / 2.0, 0.42), (x1 - x0, y1 - y0, 0.78), WHITE, round=0.07); bx("Gasket", x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, 0.795, 0.825, STEEL_DK)
        make_soft_box("Lid", ((x0 + x1) / 2.0, (y0 + y1) / 2.0, 0.862), (x1 - x0 + 0.02, y1 - y0 + 0.02, 0.09), (0.92, 0.92, 0.90, 1.0), round=0.10)
        bx("Freezer_Handle", WIN_X - 0.13, WIN_X + 0.13, y0 - 0.032, y0 + 0.01, 0.83, 0.865, STEEL); bx("Vent", x1 - 0.32, x1 - 0.08, y0 - 0.006, y0 + 0.02, 0.09, 0.20, STEEL_DK)
        for k in range(4): bx("Slat", x1 - 0.31, x1 - 0.09, y0 - 0.012, y0 - 0.002, 0.105 + k * 0.024, 0.115 + k * 0.024, WHITE, chamfer=0.0)
        make_cyl("Lamp", (x0 + 0.12, y0 - 0.002, 0.14), 0.012, 0.014, (0.30, 0.62, 0.32, 1.0), segments=10, axis="Y")
    with one("Freezer_Top_Things"):                              # folded moving blankets
        for k, c in enumerate(((0.30, 0.38, 0.50, 1.0), (0.52, 0.48, 0.42, 1.0), (0.30, 0.38, 0.50, 1.0))): make_soft_box("Blanket", (WIN_X + 0.30 + 0.01 * (k % 2), 6.84, 0.935 + k * 0.052), (0.44, 0.36, 0.055), c, round=0.4)

    px0, px1, py0, ph = -1.32, 0.74, 6.30, 0.46
    with one("Utility_Stand"):                                   # both stand off the floor on a boxed platform, as the code asks in a garage
        c = shade(PINE, 0.92)
        bx("Deck", px0, px1, py0, YN, ph - 0.035, ph, PINE); bx("Front", px0 + 0.02, px1 - 0.02, py0 + 0.02, py0 + 0.045, 0.0, ph - 0.035, c); bx("L", px0 + 0.02, px0 + 0.045, py0 + 0.04, YN, 0.0, ph - 0.035, c); bx("R", px1 - 0.045, px1 - 0.02, py0 + 0.04, YN, 0.0, ph - 0.035, c)
        for x in (px0 + 0.02, -0.32, px1 - 0.10): bx("Post", x, x + 0.08, py0 + 0.005, py0 + 0.03, 0.0, ph - 0.035, PINE)
        bx("Grille", -0.12, 0.54, py0 + 0.004, py0 + 0.024, 0.07, 0.37, WHITE)
        for k in range(8): bx("Slat", -0.09, 0.51, py0 - 0.004, py0 + 0.008, 0.095 + k * 0.032, 0.111 + k * 0.032, shade(WHITE, 0.70), chamfer=0.0)
    wx, wy, brass = -0.84, 6.78, (0.78, 0.64, 0.30, 1.0)
    with one("WaterHeater"):
        make_lathe("Pan", (wx, wy, ph), [(0.0, 0.0), (0.32, 0.0), (0.33, 0.045), (0.315, 0.045), (0.305, 0.012), (0.0, 0.012)], STEEL, segments=26)
        make_lathe("Tank", (wx, wy, ph + 0.012), [(0.0, 0.0), (0.262, 0.0), (0.272, 0.02), (0.272, 0.30), (0.276, 0.305), (0.276, 0.325), (0.272, 0.33), (0.272, 1.32), (0.255, 1.36), (0.0, 1.38)], (0.84, 0.83, 0.79, 1.0), segments=26)
        bx("Label", wx - 0.10, wx + 0.10, wy - 0.285, wy - 0.25, ph + 0.78, ph + 1.08, (0.86, 0.78, 0.30, 1.0)); bx("Label2", wx - 0.08, wx + 0.08, wy - 0.291, wy - 0.27, ph + 0.90, ph + 1.05, PAPER, chamfer=0.0)
        make_chamfer_box("Valve", (wx, wy - 0.30, ph + 0.24), (0.13, 0.08, 0.13), STEEL_DK, chamfer=0.015); make_cyl("Dial", (wx, wy - 0.345, ph + 0.245), 0.034, 0.024, RED, segments=14, axis="Y"); bx("Door", wx - 0.09, wx + 0.09, wy - 0.288, wy - 0.25, ph + 0.05, ph + 0.14, STEEL); make_cyl("Drain", (wx + 0.13, wy - 0.27, ph + 0.10), 0.014, 0.07, brass, segments=8, axis="Y")
    with one("WaterHeater_Pipes"):
        zt = ph + 1.38
        make_lathe("WaterHeater_Top", (wx, wy, zt), [(0.0, 0.0), (0.09, 0.0), (0.075, 0.05), (0.05, 0.09), (0.0, 0.09)], STEEL, segments=16); make_cyl("WaterHeater_Flue", (wx, wy, (zt + 0.06 + CEIL) / 2.0), 0.050, CEIL - zt - 0.06, STEEL, segments=16); make_lathe("Collar", (wx, wy, CEIL - 0.03), [(0.0, 0.0), (0.10, 0.0), (0.10, 0.03), (0.0, 0.03)], STEEL, segments=18)
        for s in (-1, 1):
            x = wx + s * 0.15; make_tube("Pipe", [(x, wy + 0.05, zt - 0.03), (x, wy + 0.05, zt + 0.42), (x, YN + 0.01, zt + 0.42)], 0.0145, COPPER, segments=8); make_cyl("Nut", (x, wy + 0.05, zt + 0.03), 0.024, 0.05, STEEL, segments=8); make_cyl("Stub", (x, YN - 0.01, zt + 0.42), 0.032, 0.02, STEEL, segments=12, axis="Y")
        make_cyl("Stop", (wx + 0.15, wy + 0.05, zt + 0.22), 0.026, 0.05, brass, segments=10); bx("Lever", wx + 0.14, wx + 0.24, wy + 0.04, wy + 0.06, zt + 0.235, zt + 0.25, RED)
        make_tube("Relief", [(wx + 0.26, wy + 0.02, ph + 1.18), (wx + 0.33, wy + 0.02, ph + 1.18), (wx + 0.33, wy + 0.02, ph + 0.05)], 0.0135, COPPER, segments=8)
        make_soft_box("Expansion", (wx - 0.15, wy + 0.27, zt + 0.24), (0.20, 0.20, 0.30), (0.24, 0.36, 0.56, 1.0), round=0.6)
        make_tube("Gas", [(wx, wy - 0.30, ph + 0.18), (wx - 0.20, wy - 0.30, ph + 0.18), (wx - 0.36, wy - 0.10, ph + 0.18), (wx - 0.36, YN - 0.05, ph + 0.18), (wx - 0.36, YN - 0.05, CEIL)], 0.0155, DARK, segments=8); bx("Cock", wx - 0.39, wx - 0.33, YN - 0.09, YN - 0.02, ph + 0.52, ph + 0.60, (0.82, 0.68, 0.18, 1.0))
    fx0, fx1, fy0, fy1, fz = -0.10, 0.50, 6.42, 7.12, ph + 1.24
    grey, gal = (0.66, 0.67, 0.66, 1.0), (0.70, 0.72, 0.73, 1.0)
    with one("Furnace"):
        bx("Cab", fx0, fx1, fy0, fy1, ph, fz, grey, chamfer=0.012)
        for z0, z1 in ((ph + 0.03, ph + 0.56), (ph + 0.60, fz - 0.03)): bx("Furnace_Panel", fx0 + 0.02, fx1 - 0.02, fy0 - 0.018, fy0 + 0.004, z0, z1, shade(grey, 1.08), chamfer=0.006)
        for k in range(7): bx("Furnace_Vent", fx0 + 0.09, fx1 - 0.09, fy0 - 0.026, fy0 - 0.014, ph + 0.90 + k * 0.032, ph + 0.916 + k * 0.032, STEEL_DK, chamfer=0.0)
        bx("Badge", fx0 + 0.06, fx0 + 0.18, fy0 - 0.026, fy0 - 0.014, fz - 0.11, fz - 0.07, BLUE); bx("Latch", fx0 + 0.27, fx0 + 0.33, fy0 - 0.030, fy0 - 0.014, ph + 0.50, ph + 0.53, DARK); make_cyl("Sight", (fx1 - 0.12, fy0 - 0.02, ph + 0.76), 0.026, 0.018, DARK, segments=14, axis="Y")
        bx("Filter", fx1 - 0.002, fx1 + 0.05, fy0 + 0.04, fy1 - 0.06, ph + 0.06, ph + 0.12, STEEL_DK)
    with one("Furnace_Ducts"):                                   # the plenum to the ceiling, the trunk west along the back wall to the house, its bands
        q = lambda a, b, c, d, z: [(a, c, z), (b, c, z), (b, d, z), (a, d, z)]
        SB.loft("Plenum", [q(fx0 + 0.02, fx1 - 0.02, fy0 + 0.06, fy1 - 0.02, fz), q(fx0 + 0.02, fx1 - 0.02, fy0 + 0.06, fy1 - 0.02, fz + 0.28), q(fx0 + 0.06, fx1 - 0.06, fy0 + 0.20, YN - 0.02, CEIL - 0.36), q(fx0 + 0.06, fx1 - 0.06, fy0 + 0.20, YN - 0.02, CEIL)], gal)
        for z in (fz + 0.005, fz + 0.27): bx("Band", fx0 + 0.008, fx1 - 0.008, fy0 + 0.048, fy1 - 0.008, z, z + 0.022, shade(gal, 0.82))
        bx("Trunk", XW, fx0 + 0.08, YN - 0.46, YN - 0.02, CEIL - 0.34, CEIL - 0.03, gal, chamfer=0.008)
        for x in (-4.0, -3.2, -2.4, -1.6, -0.55): bx("Seam", x - 0.018, x + 0.018, YN - 0.474, YN - 0.01, CEIL - 0.354, CEIL - 0.02, shade(gal, 0.84), chamfer=0.004)
        for x in (-3.6, -2.0, -1.1): bx("Strap", x - 0.02, x + 0.02, YN - 0.47, YN - 0.012, CEIL - 0.348, CEIL, shade(gal, 0.7), chamfer=0.0)
        make_tube("Flue", [(fx1 - 0.10, fy0 + 0.12, fz - 0.01), (fx1 - 0.10, fy0 + 0.12, fz + 0.34), (fx1 + 0.14, fy0 + 0.12, fz + 0.60), (fx1 + 0.14, fy0 + 0.12, CEIL)], 0.05, STEEL, segments=14); make_lathe("Collar", (fx1 + 0.14, fy0 + 0.12, CEIL - 0.03), [(0.0, 0.0), (0.10, 0.0), (0.10, 0.03), (0.0, 0.03)], STEEL, segments=18)
        make_tube("Gas", [(fx1, fy0 + 0.10, ph + 0.70), (fx1 + 0.09, fy0 + 0.10, ph + 0.70), (fx1 + 0.09, YN - 0.05, ph + 0.70), (fx1 + 0.09, YN - 0.05, CEIL)], 0.0155, DARK, segments=8)
    with one("Breaker_Panel"):                                   # on the back wall between the house door and the window
        x0, x1 = -3.98, -3.60
        flat("Box", "N", YN, x0, x1, 0.0, 0.06, 1.06, 1.80, (0.50, 0.53, 0.54, 1.0)); flat("Door", "N", YN, x0 + 0.025, x1 - 0.025, 0.055, 0.075, 1.10, 1.76, (0.58, 0.61, 0.62, 1.0)); flat("Latch", "N", YN, x1 - 0.07, x1 - 0.045, 0.07, 0.085, 1.40, 1.46, DARK)
        for x in (-3.88, -3.79, -3.70): make_cyl("Conduit", (x, YN - 0.032, (1.80 + CEIL - 0.34) / 2.0), 0.0135, CEIL - 0.34 - 1.80, STEEL, segments=8)
    with one("House_Door_Switches"):                             # the light switch, the opener's button, the key hooks: beside the door
        flat("Plate", "W", XW, 5.16, 5.28, 0.0, 0.012, 1.40, 1.52, WHITE)
        for y in (5.185, 5.235): flat("Tog", "W", XW, y, y + 0.022, 0.01, 0.03, 1.445, 1.475, WHITE, chamfer=0.0)
        flat("Button", "W", XW, 5.18, 5.26, 0.0, 0.022, 1.60, 1.72, WHITE); make_cyl("Push", (XW + 0.026, 5.22, 1.66), 0.022, 0.014, (0.34, 0.50, 0.70, 1.0), segments=14, axis="X")
        flat("KeyRail", "W", XW, 4.96, 5.44, 0.0, 0.022, 1.86, 1.94, PINE)
        for k, c in enumerate((brass, STEEL, RED, STEEL)):
            y = 5.02 + k * 0.12; make_cyl("Hook", (XW + 0.035, y, 1.895), 0.009, 0.05, STEEL, segments=8, axis="X")
            if k != 2: bx("Key", XW + 0.028, XW + 0.048, y - 0.016, y + 0.016, 1.80, 1.88, c)


# ════════════════════════════════════════════════════════════════
# THE DOOR WALL'S WEST PIER: LONG TOOLS, THE BIN; THE LIGHTS
# ════════════════════════════════════════════════════════════════

def build_long_tools():
    with one("Garden_Tools"):
        ash, grn, y = (0.72, 0.56, 0.36, 1.0), (0.30, 0.46, 0.30, 1.0), 0.036
        bx("Rail", XW + 0.10, DX0 - 0.20, 0.0, 0.026, 1.60, 1.68, PINE)
        xs = (-4.32, -4.13, -3.95, -3.78)
        for k, x in enumerate(xs):
            rod("Shaft", (x, y, (0.52, 0.52, 0.50, 0.40)[k]), (x, y, (1.76, 1.68, 1.78, 1.72)[k]), 0.0155, ash if k != 1 else (0.24, 0.30, 0.26, 1.0), 8)
            for s in (-1, 1): bx("Peg", x + s * 0.028 - 0.009, x + s * 0.028 + 0.009, 0.02, 0.075, 1.63, 1.65, STEEL_DK)
        # the leaf rake, the spade, the hoe, the push broom: heads down
        x = xs[0]; SB.loft("Rake", [[(x - 0.02, 0.022, 0.56), (x + 0.02, 0.022, 0.56), (x + 0.02, 0.048, 0.56), (x - 0.02, 0.048, 0.56)], [(x - 0.15, 0.022, 0.24), (x + 0.15, 0.022, 0.24), (x + 0.15, 0.044, 0.24), (x - 0.15, 0.044, 0.24)], [(x - 0.16, 0.05, 0.19), (x + 0.16, 0.05, 0.19), (x + 0.16, 0.07, 0.19), (x - 0.16, 0.07, 0.19)]], grn)
        for k in range(7): u = -0.12 + k * 0.040; bx("Gap", x + u - 0.006, x + u + 0.006, 0.042, 0.055, 0.21, 0.34, shade(grn, 0.45), chamfer=0.0)
        x = xs[1]; make_prism("Blade", (x, 0.036, 0.36), [(-0.09, 0.17), (0.09, 0.17), (0.095, -0.02), (0.05, -0.13), (0.0, -0.16), (-0.05, -0.13), (-0.095, -0.02)], 0.024, STEEL_DK, axis="Y"); make_tube("D", [(x - 0.05, y, 1.78), (x - 0.055, y, 1.71), (x, y, 1.66), (x + 0.055, y, 1.71), (x + 0.05, y, 1.78), (x - 0.05, y, 1.78)], 0.013, (0.24, 0.30, 0.26, 1.0), segments=6)
        x = xs[2]; bx("HoeNeck", x - 0.012, x + 0.012, 0.03, 0.10, 0.46, 0.54, STEEL_DK); bx("Hoe", x - 0.075, x + 0.075, 0.075, 0.10, 0.36, 0.50, STEEL)
        x = xs[3]; bx("BroomHead", x - 0.15, x + 0.15, 0.012, 0.075, 0.34, 0.40, BENCH); make_prism("Bristle", (x, 0.044, 0.26), [(-0.145, 0.08), (0.145, 0.08), (0.155, -0.01), (-0.155, -0.01)], 0.055, (0.26, 0.22, 0.18, 1.0), axis="Y")
    with one("Garbage_Can"):
        gx, gy = -4.08, 0.50; c = (0.26, 0.32, 0.30, 1.0)
        make_lathe("Can", (gx, gy, 0.0), [(0.0, 0.0), (0.20, 0.0), (0.215, 0.03), (0.255, 0.62), (0.27, 0.63), (0.27, 0.66), (0.0, 0.66)], c, segments=18)
        for z, r in ((0.18, 0.2265), (0.40, 0.2415)): make_lathe("Rib", (gx, gy, z), [(r - 0.006, 0.0), (r + 0.010, 0.006), (r + 0.010, 0.022), (r - 0.004, 0.028)], shade(c, 1.12), segments=18, loop=True)
        make_lathe("Lid", (gx, gy, 0.655), [(0.0, 0.0), (0.285, 0.0), (0.285, 0.03), (0.20, 0.075), (0.0, 0.095)], shade(c, 1.12), segments=18); make_tube("Grip", [(gx - 0.07, gy, 0.735), (gx - 0.06, gy, 0.785), (gx + 0.06, gy, 0.785), (gx + 0.07, gy, 0.735)], 0.012, shade(c, 0.7), segments=6)
        for s in (-1, 1): bx("Ear", gx + s * 0.262 - 0.025, gx + s * 0.262 + 0.025, gy - 0.05, gy + 0.05, 0.54, 0.57, shade(c, 0.8))


def build_shoplight():
    """Two twin-tube fluorescents on short chains: one over the clear bay, one over the shelving's aisle."""
    for tag, lx, ly in (("", 0.75, 3.95), ("W_", -2.95, 4.75)):
        z = CEIL - 0.24
        with one(f"ShopLight_{tag}Body"):
            make_prism("B", (lx, ly, z), [(-0.13, -0.035), (0.13, -0.035), (0.06, 0.045), (-0.06, 0.045)], 1.30, (0.86, 0.87, 0.86, 1.0), axis="Y")
            for s in (-1, 1):
                bx("Cap", lx - 0.135, lx + 0.135, ly + s * 0.65 - 0.012, ly + s * 0.65 + 0.012, z - 0.062, z + 0.048, STEEL)
                rod("ShopLight_Chain", (lx, ly + s * 0.50, z + 0.04), (lx, ly + s * 0.50, CEIL), 0.012, STEEL_DK, 6); make_cyl("Rose", (lx, ly + s * 0.50, CEIL - 0.008), 0.03, 0.016, STEEL, segments=10)
        for s, nm in ((-1, "L"), (1, "R")): make_cyl(f"ShopLight_{tag}Tube_{nm}", (lx + s * 0.058, ly, z - 0.052), 0.019, 1.26, (0.96, 0.97, 0.98, 1.0), segments=10, axis="Y")
    with one("Ceiling_Conduit"):                                 # from the back wall to the lights and the opener
        c = CEIL - 0.0145
        for path in ([(-2.95, 6.74, c), (-2.95, 5.45, c)], [(-2.95, 6.20, c), (0.75, 6.20, c), (0.75, 4.65, c)], [(-0.44, 6.20, c), (-0.44, 3.62, c), (-0.72, 3.62, c)]): make_tube("A", path, 0.0135, STEEL, segments=6)
        for x, y in ((-2.95, 5.42), (-2.95, 6.20), (0.75, 4.62), (-0.44, 6.20), (-0.74, 3.62)): make_cyl("J", (x, y, CEIL - 0.022), 0.055, 0.044, STEEL, segments=12)


# ════════════════════════════════════════════════════════════════
# SAM'S COROLLA
# ════════════════════════════════════════════════════════════════

def build_corolla():
    """The old silver-blue sedan with its nose just in the west bay. 4.4 x 1.72 x
    1.45 m: one skin with real wheel wells, a glasshouse with its panes set on
    its own curve, lamps that wrap the corners. Nose to +y, ground at z 0."""
    col, dk, trim = COROLLA, shade(COROLLA, 0.62), (0.22, 0.23, 0.25, 1.0)
    glass = (0.17, 0.21, 0.25, 1.0)
    AX, RW = (1.33, -1.27), 0.31

    def go():
        lo = [(-2.10, 0.34), (-1.66, 0.27)]
        for c in (AX[1], AX[0]):
            lo += [(c - 0.37 * math.cos(math.radians(a)), 0.30 + 0.37 * math.sin(math.radians(a))) for a in (0, 25, 50, 75, 105, 130, 155, 180)]
            lo += [(-0.88, 0.215), (0.94, 0.215)] if c == AX[1] else [(1.72, 0.25), (2.07, 0.26)]
        up = [(2.165, 0.38), (2.20, 0.52), (2.17, 0.64), (2.08, 0.72), (1.70, 0.825), (1.30, 0.885), (1.00, 0.925), (0.20, 0.945), (-0.80, 0.960), (-1.42, 0.985), (-1.90, 0.985), (-2.10, 0.945), (-2.185, 0.82), (-2.20, 0.60), (-2.17, 0.44)]
        arch = {j for j, (u, z) in enumerate(lo) for c in AX if abs(math.hypot(u - c, z - 0.30) - 0.37) < 1e-6}
        def ring(x, drop, nose, shut, rise=0.0, foot=0.0):
            f = lambda u: u if abs(u) < 1.75 else math.copysign(1.75 + (abs(u) - 1.75) * nose, u)
            P = [(x, f(u), (0.235 if (shut and j in arch) else z + foot)) for j, (u, z) in enumerate(lo)]
            return P + [(x, f(u), z - drop * min(1.0, max(0.0, (z - 0.50) / 0.35)) + rise * (1.0 if z > 0.7 else 0.0)) for u, z in up]
        half = [ring(0.860, 0.165, 0.45, False, foot=0.03), ring(0.840, 0.085, 0.62, False), ring(0.775, 0.030, 0.80, False), ring(0.605, 0.008, 0.93, False), ring(0.600, 0.008, 0.93, True), ring(0.30, 0.0, 0.99, True, 0.012), ring(0.0, 0.0, 1.0, True, 0.018)]
        SB.loft("Skin", half + [[(-p[0], p[1], p[2]) for p in r] for r in half[-2::-1]], col)
        bx("Pan", -0.60, 0.60, -1.98, 1.96, 0.17, 0.30, DARK)
        def drop_at(x): return next((a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(DROP, DROP[1:]) if x <= b[0]), DROP[-1][1])
        DROP = ((0.0, 0.0), (0.30, 0.0), (0.605, 0.008), (0.775, 0.030), (0.84, 0.085), (0.86, 0.165))
        def skin(x, z, end):                                     # the y of the nose's (1) or the tail's (-1) skin at x and height z
            k = lambda T: next((a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(T, T[1:]) if x <= b[0]), T[-1][1])
            nose, drop = k(((0.0, 1.0), (0.30, 0.99), (0.605, 0.93), (0.775, 0.80), (0.84, 0.62), (0.86, 0.45))), drop_at(x)
            prof = [(2.07, 0.26)] + up[:5] if end > 0 else [(-2.10, 0.34)] + up[:9:-1]
            Q = [(math.copysign(1.75 + (abs(u) - 1.75) * nose, u) if abs(u) > 1.75 else u, h - drop * min(1.0, max(0.0, (h - 0.50) / 0.35))) for u, h in prof]
            for (u0, h0), (u1, h1) in zip(Q, Q[1:]):
                if h0 <= z <= h1: return u0 + (u1 - u0) * (z - h0) / (h1 - h0)
            return Q[-1][0]

        # the glasshouse: rings up from the belt to the roof
        H = ((0.88, 1.07, -1.56, 0.775), (1.10, 0.735, -1.33, 0.710), (1.30, 0.41, -1.08, 0.632), (1.395, 0.17, -0.86, 0.565), (1.435, -0.06, -0.62, 0.44), (1.448, -0.25, -0.45, 0.20))
        def hz(z):
            for a, b in zip(H, H[1:]):
                if z <= b[0]: t = (z - a[0]) / (b[0] - a[0]); return [p + (q - p) * t for p, q in zip(a[1:], b[1:])]
            return H[-1][1:]
        def at(z, s, o=0.0):                                     # s 0..1 round the plan, from the windscreen's middle down the right side to the backlight's middle
            f, r, w = hz(z); P = [(0.0, f + 0.045), (w * 0.52, f + 0.028), (w * 0.86, f - 0.030), (w, f - 0.16), (w * 1.015, (f + r) / 2.0), (w, r + 0.16), (w * 0.86, r + 0.030), (w * 0.52, r - 0.028), (0.0, r - 0.045)]
            q = min(7.9999, max(0.0, s * 8.0)); i = int(q); t = q - i; x, y = (P[i][k] + (P[i + 1][k] - P[i][k]) * t for k in (0, 1))
            m = (f + r) / 2.0; d = (x, (y - m) * (0.35 if 2.5 < q < 5.5 else 1.0)); L = math.hypot(*d) or 1.0; return (x + d[0] / L * o, y + d[1] / L * o, z)
        cab = []
        for z, *_ in H:
            r = [at(z, k / 8.0) for k in range(9)]; cab.append(r + [(-x, y, zz) for x, y, zz in r[-2:0:-1]])
        SB.loft("Cab", cab, col)

        def pane(nm, s0, s1, z0, z1, m=1, c=glass, o=0.012):     # a pane laid on the glasshouse, bent where it bends; m=-1 the left side
            zs = [z0] + [h[0] for h in H if z0 + 0.01 < h[0] < z1 - 0.01] + [z1]
            ss = [s0] + [k / 8.0 for k in range(1, 8) if s0 + 0.004 < k / 8.0 < s1 - 0.004] + [s1]
            st = []
            for a in ss: st.append([(m * x, y, z) for x, y, z in [at(z, a, o) for z in zs] + [at(z, a, -0.02) for z in zs[::-1]]])
            SB.loft(nm, st, c)
        for m in (1, -1):
            pane("Windscreen", 0.0, 0.262, 0.955, 1.325, m, glass, 0.020); pane("Backlight", 0.745, 1.0, 1.03, 1.325, m, glass, 0.020)
            pane("FrontPane", 0.402, 0.500, 0.985, 1.300, m); pane("RearPane", 0.516, 0.612, 0.985, 1.300, m)
            pane("Quarter", 0.376, 0.396, 0.985, 1.10, m, trim)
            pane("Gutter", 0.27, 0.735, 1.325, 1.345, m, dk, 0.010); pane("Belt", 0.36, 0.64, 0.955, 0.978, m, trim, 0.030)
        for s in (-1, 1): rod("Wiper", (s * 0.30 + 0.16, at(0.955, 0.07, 0.03)[1], 0.962), (s * 0.30 - 0.22, at(0.985, 0.06, 0.03)[1] + 0.004, 0.995), 0.0075, DARK, 5)

        # the flanks: door cuts, handles, the rubbing strip, sills, mirrors
        for m in (-1, 1):
            X = m * 0.862
            def fl(nm, a, b, z0, z1, c, t=0.004): bx(nm, X - m * 0.004, X + m * t, a, b, z0, z1, c, chamfer=0.0 if t < 0.01 else 0.004)
            for a in (0.885, -0.085): fl("Cut", a - 0.007, a + 0.007, 0.27, 0.80, DARK)
            fl("CutR", -0.835, -0.821, 0.56, 0.80, DARK); fl("Cut0", -0.82, 0.885, 0.262, 0.274, DARK)
            fl("Strip", -0.84, 0.87, 0.475, 0.530, trim, 0.016)
            for a in (0.02, -0.80): fl("Handle", a, a + 0.15, 0.715, 0.750, dk, 0.024)
            make_soft_box("Mirror", (m * 0.965, 0.80, 0.975), (0.17, 0.085, 0.125), col, round=0.45); bx("MirrorArm", m * 0.76, m * 0.91, 0.78, 0.83, 0.925, 0.96, trim); bx("MirrorGlass", m * 0.965 - 0.062, m * 0.965 + 0.062, 0.752, 0.764, 0.930, 1.020, (0.62, 0.68, 0.72, 1.0))
            def lamp(nm, st, c, end=1, o=0.013):                 # stations (x, z low, z high) across the nose (end 1) or the tail (-1), set on the skin and bent where it bends; the last may give its own y on the flank
                face = []
                for p, q in zip(st, st[1:] + st[-1:]):
                    face.append(p)
                    for r in (0.30, 0.605, 0.775, 0.84):
                        if p[0] + 0.01 < r < q[0] - 0.01: t = (r - p[0]) / (q[0] - p[0]); face.append((r, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t))
                rr = []
                for x, za, zb, *yy in face:
                    d = drop_at(x); bend = (0.52, 0.64) if end > 0 else (0.60, 0.82)
                    zs = [za] + sorted(min(zb - 0.002, max(za + 0.002, h - d * min(1.0, max(0.0, (h - 0.50) / 0.35)) + 0.001 * i)) for i, h in enumerate(bend)) + [zb]
                    f = (lambda z: yy[0]) if yy else (lambda z: skin(x, z, end) + end * o)
                    rr.append([(m * x, f(z), z) for z in zs] + [(m * max(0.0, x - 0.045), f(z) - end * 0.05, z) for z in zs[::-1]])
                SB.loft(nm, rr, c)
            white = (0.88, 0.89, 0.86, 1.0)
            lamp("Head", ((0.36, 0.575, 0.650), (0.50, 0.570, 0.675), (0.66, 0.570, 0.695), (0.79, 0.585, 0.690), (0.840, 0.600, 0.680), (0.868, 0.610, 0.675, 1.945), (0.874, 0.622, 0.668, 1.85)), white)
            lamp("Amber", ((0.800, 0.535, 0.572), (0.840, 0.548, 0.588), (0.868, 0.560, 0.598, 1.945), (0.873, 0.568, 0.606, 1.88)), (0.86, 0.54, 0.18, 1.0))
            lamp("Mouth", ((0.0, 0.295, 0.390), (0.30, 0.295, 0.390), (0.52, 0.300, 0.385), (0.64, 0.315, 0.370)), DARK)
            lamp("Grille", ((0.0, 0.570, 0.645), (0.20, 0.570, 0.645), (0.31, 0.580, 0.640)), DARK); lamp("GrilleBar", ((0.0, 0.600, 0.614), (0.20, 0.600, 0.614), (0.295, 0.602, 0.614)), STEEL, 1, 0.018)
            lamp("Tail", ((0.44, 0.665, 0.840), (0.62, 0.660, 0.845), (0.76, 0.665, 0.835), (0.840, 0.680, 0.800), (0.868, 0.690, 0.775, -1.945), (0.874, 0.700, 0.760, -1.85)), (0.60, 0.10, 0.08, 1.0), -1); lamp("Reverse", ((0.47, 0.725, 0.770), (0.62, 0.725, 0.770)), (0.86, 0.84, 0.78, 1.0), -1, 0.020)
        # the emblem, the blank plates, the tail's bumper line and its pipe
        make_soft_box("Emblem", (0.0, skin(0.0, 0.607, 1) + 0.018, 0.607), (0.105, 0.022, 0.062), STEEL, round=0.9); bx("PlateF", -0.155, 0.155, 2.17, 2.222, 0.415, 0.545, WHITE)
        bx("PlateR", -0.155, 0.155, -2.216, -2.17, 0.690, 0.835, WHITE); bx("BumperR", -0.60, 0.60, -2.206, -2.15, 0.470, 0.515, trim); bx("BootLine", -0.62, 0.62, -2.206, -2.150, 0.625, 0.638, dk, chamfer=0.0); rod("Exhaust", (-0.46, -1.95, 0.26), (-0.46, -2.22, 0.25), 0.026, STEEL_DK, 10)
        for m in (-1, 1):                                        # wheels: tyre, a dished cover with seven slots
            for c in AX:
                x = m * 0.755; make_cyl("Tyre", (x, c, RW), RW, 0.19, RUBBER, segments=22, axis="X"); make_cyl("Wall", (x + m * 0.004, c, RW), RW * 0.90, 0.190, shade(RUBBER, 1.25), segments=22, axis="X"); make_cyl("Cover", (x + m * 0.012, c, RW), RW * 0.68, 0.190, (0.64, 0.65, 0.66, 1.0), segments=20, axis="X"); make_cyl("Boss", (x + m * 0.020, c, RW), RW * 0.20, 0.190, (0.72, 0.73, 0.74, 1.0), segments=14, axis="X")
                for k in range(7): a = math.tau * k / 7.0 + c; make_rot_box("Slot", (x + m * 0.108, c + math.cos(a) * RW * 0.48, RW + math.sin(a) * RW * 0.48), (0.006, 0.085, 0.042), DARK, roll=a)
                make_cyl("Well", (m * 0.63, c, 0.33), 0.355, 0.05, DARK, segments=14, axis="X")
    with one("Corolla"):
        SB.placed(go, (-2.17, -1.76, GZ + 0.07))


# ════════════════════════════════════════════════════════════════
# THE HOUSE FROM OUTSIDE, THE BACK YARD
# ════════════════════════════════════════════════════════════════

def lap(axis, line, a0, a1, z0, z1, out, step=0.19, col=SIDING_DK, holes=()):
    """lap siding's shadow lines on a wall face: axis "X" (a wall along x at y=line) or "Y"; out = +1/-1 the way it faces; holes (a, b, z0, z1)"""
    z = z0 + step; d = (line - 0.004, line + 0.010) if out > 0 else (line - 0.010, line + 0.004)
    while z < z1 - 0.02:
        cur = a0
        for a, b in sorted((max(p, a0), min(q, a1)) for p, q, c, e in holes if c < z < e and q > a0 and p < a1) + [(a1, a1)]:
            if a - cur > 0.03: bx("Lap", *((cur, a) + d if axis == "X" else d + (cur, a)), z - 0.012, z + 0.012, col, chamfer=0.0)
            cur = max(cur, b)
        z += step


def out_window(axis, line, c, z0, z1, w, out, lit=False, shutters=True, plain=False):
    """a window as the street sees it, set on a wall face; plain: trim and pane alone, for the far streets"""
    def b(a0, a1, d0, d1, za, zb, col): e = (line + out * d0, line + out * d1); bx("Win", *((a0, a1) + e if axis == "X" else e + (a0, a1)), za, zb, col, chamfer=0.0)
    b(c - w / 2.0 - 0.09, c + w / 2.0 + 0.09, -0.01, 0.035, z0 - 0.09, z1 + 0.09, TRIM); b(c - w / 2.0, c + w / 2.0, 0.0, 0.042, z0, z1, (0.88, 0.76, 0.52, 1.0) if lit else (0.32, 0.38, 0.42, 1.0))
    if plain: return
    b(c - 0.022, c + 0.022, 0.0, 0.056, z0, z1, TRIM); b(c - w / 2.0, c + w / 2.0, 0.0, 0.056, (z0 + z1) / 2.0 - 0.022, (z0 + z1) / 2.0 + 0.022, TRIM); b(c - w / 2.0 - 0.13, c + w / 2.0 + 0.13, 0.0, 0.10, z0 - 0.13, z0 - 0.08, TRIM)
    if shutters:
        for s in (-1, 1): m = c + s * (w / 2.0 + 0.28); b(m - 0.17, m + 0.17, -0.01, 0.045, z0 - 0.09, z1 + 0.09, (0.30, 0.34, 0.36, 1.0))


def build_house_outside():
    """The Miller house round the garage: the garage's own front and gable, the
    house front set back from it, the kitchen's east wall and the porch behind."""
    gx0, gx1, fy, ze = XW - 0.2, XE + 0.2, YS - 0.2, CEIL + 0.14
    with one("House_Garage_Front"):
        lap("X", fy, gx0, gx1, -0.05, ze, -1, holes=[(DX0 - 0.16, DX1 + 0.16, -1.0, DH + 0.22)])
        for a, b in ((DX0 - 0.14, DX0), (DX1, DX1 + 0.14)): bx("CaseV", a, b, fy - 0.035, fy + 0.01, -0.05, DH + 0.20, TRIM)
        bx("CaseH", DX0, DX1, fy - 0.035, fy + 0.01, DH, DH + 0.20, TRIM); bx("CaseCap", DX0 - 0.18, DX1 + 0.18, fy - 0.07, fy, DH + 0.20, DH + 0.24, TRIM)
        for x in (gx0, gx1 - 0.10): bx("Corner", x, x + 0.10, fy - 0.022, fy + 0.01, -0.12, ze, TRIM)
        for a, b in ((DX0 - 0.002, DX0 + 0.018), (DX1 - 0.018, DX1 + 0.002)): bx("Reveal", a, b, fy, YS + 0.001, 0.0, DH, TRIM, chamfer=0.0)
        bx("RevealH", DX0, DX1, fy, YS + 0.001, DH - 0.018, DH + 0.002, TRIM, chamfer=0.0)
        for x in (DX0 - 0.52, DX1 + 0.62):                       # a coach lamp either side
            bx("Plate", x - 0.055, x + 0.055, fy - 0.03, fy, 1.70, 1.98, DARK); bx("Arm", x - 0.018, x + 0.018, fy - 0.14, fy - 0.01, 1.955, 1.99, DARK)
            make_lathe("Lamp", (x, fy - 0.13, 1.68), [(0.0, 0.0), (0.045, 0.0), (0.070, 0.20), (0.0, 0.20)], (0.92, 0.86, 0.70, 1.0), segments=6); make_lathe("Cap", (x, fy - 0.13, 1.88), [(0.0, 0.0), (0.095, 0.0), (0.03, 0.075), (0.0, 0.075)], DARK, segments=6); make_lathe("Foot", (x, fy - 0.13, 1.655), [(0.0, 0.0), (0.03, 0.0), (0.055, 0.027), (0.0, 0.027)], DARK, segments=6)
    with one("House_Garage_Side"):
        bx("W", gx0 - 0.03, gx0, fy, 4.35, -0.12, ze, SIDING, chamfer=0.0); lap("Y", gx0 - 0.03, fy, 4.35, -0.05, ze, -1); lap("Y", gx1, fy, YN + 0.2, -0.05, ze, 1); lap("X", YN + 0.2, gx0, gx1, -0.05, ze, 1, holes=[(WIN_X - 0.68, WIN_X + 0.68, WIN_Z0 - 0.1, WIN_Z1 + 0.1)])
        for a, b in ((WIN_X - WIN_W / 2.0 - 0.09, WIN_X - WIN_W / 2.0), (WIN_X + WIN_W / 2.0, WIN_X + WIN_W / 2.0 + 0.09)): bx("CaseV", a, b, YN + 0.19, YN + 0.235, WIN_Z0 - 0.02, WIN_Z1 + 0.09, TRIM)
        bx("CaseT", WIN_X - WIN_W / 2.0, WIN_X + WIN_W / 2.0, YN + 0.19, YN + 0.235, WIN_Z1, WIN_Z1 + 0.09, TRIM); bx("CaseB", WIN_X - WIN_W / 2.0 - 0.12, WIN_X + WIN_W / 2.0 + 0.12, YN + 0.12, YN + 0.27, WIN_Z0 - 0.07, WIN_Z0, TRIM)
    with one("House_Garage_Roof"):                               # a gable to the street, its boards, a louvred vent
        cx, hw, rise, my = (gx0 + gx1) / 2.0, (gx1 - gx0) / 2.0, 1.75, (YS + YN) / 2.0; L = YN + 1.3; z0 = -0.45 * rise / (hw + 0.45)
        make_prism("Gable", (cx, my, ze), [(-hw, 0.0), (hw, 0.0), (0.0, rise * hw / (hw + 0.45))], YN + 0.4, SIDING, axis="Y")
        for s in (-1, 1):
            make_prism("Slope", (cx, my, ze), [(s * (hw + 0.45), z0 + 0.02), (0.0, rise + 0.02), (0.0, rise + 0.14), (s * (hw + 0.45), z0 + 0.12)], L, ROOF, axis="Y")
            for k in range(1, 7): t = k / 7.0; make_box("Course", (cx + s * (hw + 0.45) * (1.0 - t), my, ze + z0 + (rise - z0) * t + 0.115), (0.05, L, 0.03), shade(ROOF, 0.82), chamfer=0.0)
            for y in (-0.65, YN + 0.62): beam("Rake", (cx + s * (hw + 0.45), y, ze + z0 + 0.02), (cx, y, ze + rise + 0.02), 0.04, 0.17, TRIM)
            bx("Gutter", cx + s * (hw + 0.45), cx + s * (hw + 0.55), -0.65, YN + 0.65, ze + z0 - 0.02, ze + z0 + 0.08, TRIM)
        bx("Vent", cx - 0.32, cx + 0.32, fy - 0.03, fy + 0.01, ze + 0.45, ze + 1.02, TRIM)
        for k in range(5): bx("VSlat", cx - 0.27, cx + 0.27, fy - 0.045, fy - 0.02, ze + 0.51 + k * 0.095, ze + 0.55 + k * 0.095, shade(TRIM, 0.62), chamfer=0.0)
        for k in range(1, 8):
            zz = 0.19 * k; w = hw * (1.0 - zz / (rise * hw / (hw + 0.45))) - 0.05
            for a, b in (((-w, -0.36), (0.36, w)) if 0.40 < zz < 1.06 else ((-w, w),)):
                if b - a > 0.1: bx("Lap", cx + a, cx + b, fy - 0.010, fy + 0.004, ze + zz - 0.012, ze + zz + 0.012, SIDING_DK, chamfer=0.0)

    hx0, hy, ky, xk = -13.6, 4.35, 16.4, -7.0                    # the house: its west end, its front line, its back, the kitchen's east face
    with one("House_Front"):
        bx("Wall", hx0, gx0, hy - 0.12, hy, -0.12, 2.95, SIDING, chamfer=0.0); lap("X", hy - 0.12, hx0, gx0, -0.05, 2.95, -1, holes=[(-12.0, -11.0, -1, 2.6), (-10.2, -7.8, 0.95, 2.4), (-7.5, -5.7, 0.95, 2.4)])
        out_window("X", hy - 0.12, -9.0, 1.12, 2.22, 1.40, -1); out_window("X", hy - 0.12, -5.95, 1.12, 2.22, 1.30, -1, shutters=False)
        bx("DoorCase", -11.98, -11.02, hy - 0.16, hy - 0.10, 0.18, 2.42, TRIM); bx("Door", -11.90, -11.10, hy - 0.185, hy - 0.14, 0.20, 2.32, (0.36, 0.24, 0.18, 1.0))
        for x in (-11.82, -11.46):
            for a, b in ((0.40, 1.05), (1.25, 2.12)): bx("DPanel", x, x + 0.28, hy - 0.20, hy - 0.18, a, b, (0.28, 0.18, 0.13, 1.0))
        bx("Porch", -12.7, -10.3, hy - 1.75, hy - 0.12, -0.12, 0.16, CONC); bx("PorchStep", -12.1, -10.9, hy - 2.1, hy - 1.7, -0.12, 0.03, CONC); bx("PorchRoof", -12.9, -10.1, hy - 1.95, hy, 2.62, 2.78, TRIM)
        for x in (-12.55, -10.45): make_lathe("Post", (x, hy - 1.6, 0.16), [(0.0, 0.0), (0.08, 0.0), (0.08, 0.14), (0.055, 0.20), (0.055, 2.30), (0.08, 2.36), (0.08, 2.46), (0.0, 2.46)], TRIM, segments=10)
        bx("Path", -11.95, gx0 + 1.0, hy - 5.8, hy - 4.8, -0.14, -0.085, CONC); bx("Path2", -11.95, -11.05, hy - 4.8, hy - 2.0, -0.14, -0.085, CONC)
    with one("House_Back"):                                      # the kitchen's east wall (its window, the back door), seen from the garage's back window
        bx("Wall", xk - 0.2, xk, 7.4, ky, -0.12, 2.95, SIDING, chamfer=0.0); lap("Y", xk, 7.4, ky, -0.05, 2.95, 1, holes=[(7.9, 9.4, 1.0, 2.4), (10.0, 11.0, -1, 2.5)])
        out_window("Y", xk, 8.65, 1.18, 2.22, 1.30, 1, lit=True, shutters=False)
        bx("BDoorCase", xk - 0.01, xk + 0.03, 10.02, 11.0, 0.14, 2.40, TRIM); bx("BDoor", xk, xk + 0.05, 10.10, 10.92, 0.16, 2.30, CAB); bx("BGlass", xk + 0.04, xk + 0.06, 10.24, 10.78, 1.18, 2.12, (0.36, 0.42, 0.46, 1.0)); bx("BPanel", xk + 0.045, xk + 0.058, 10.24, 10.78, 0.34, 1.02, shade(CAB, 0.9))
        bx("End", hx0, xk, ky - 0.2, ky, -0.12, 2.95, SIDING, chamfer=0.0); bx("EndW", hx0 - 0.02, hx0 + 0.18, hy, ky, -0.12, 2.95, SIDING, chamfer=0.0); bx("Corner", xk - 0.10, xk + 0.02, ky - 0.10, ky + 0.02, -0.12, 2.95, TRIM)
        bx("PorchSlab", xk, xk + 2.4, 9.1, 12.1, -0.14, 0.02, CONC)
    with one("House_Roof"):                                      # ridge along the street over the front, a wing back over the kitchen
        z = 2.95; w = gx0 - hx0 + 0.9
        make_prism("Main", ((hx0 + gx0) / 2.0, 0, 0), [(3.75, z - 0.08), (13.0, z - 0.08), (13.0, z + 0.06), (8.4, z + 1.95), (3.75, z + 0.06)], w, ROOF, axis="X"); bx("Fascia", hx0 - 0.45, gx0 + 0.45, 3.66, 3.76, z - 0.14, z + 0.06, TRIM)
        make_prism("Wing", ((hx0 + xk) / 2.0, 14.0, 0), [(-3.75, z - 0.08), (3.75, z - 0.08), (3.75, z + 0.06), (0.0, z + 1.5), (-3.75, z + 0.06)], 5.8, ROOF, axis="Y"); bx("FasciaE", xk + 0.42, xk + 0.50, 7.6, 16.9, z - 0.14, z + 0.06, TRIM)
        for k in range(1, 6): t = k / 6.0; bx("Course", hx0 - 0.45, gx0 + 0.45, 3.75 + 4.65 * t - 0.03, 3.75 + 4.65 * t + 0.03, z + 0.05 + 1.89 * t - 0.01, z + 0.05 + 1.89 * t + 0.03, shade(ROOF, 0.82), chamfer=0.0)
        bx("Chimney", -9.8, -9.0, 10.6, 11.4, z, z + 2.7, (0.46, 0.32, 0.26, 1.0)); bx("ChCap", -9.9, -8.9, 10.5, 11.5, z + 2.7, z + 2.8, (0.38, 0.27, 0.22, 1.0))
    with one("Porch_Wicker"):                                    # "the back porch with the wicker chair" (ch15, ch22), its little table
        wk, wd = (0.76, 0.64, 0.44, 1.0), (0.62, 0.50, 0.32, 1.0); x, y = -5.75, 9.95
        make_soft_box("Seat", (x, y, 0.38), (0.60, 0.60, 0.10), wk, round=0.3, rings=5, segments=8); make_soft_box("Cushion", (x + 0.01, y, 0.47), (0.52, 0.52, 0.10), (0.56, 0.62, 0.52, 1.0), round=0.4, rings=5, segments=8); make_soft_box("Back", (x - 0.29, y, 0.72), (0.10, 0.64, 0.66), wd, round=0.35, rings=5, segments=8)
        for s in (-1, 1):
            make_soft_box("Arm", (x, y + s * 0.31, 0.60), (0.60, 0.09, 0.09), wd, round=0.5, rings=5, segments=8); rod("ArmPost", (x + 0.27, y + s * 0.31, 0.36), (x + 0.27, y + s * 0.31, 0.58), 0.022, wd, 8)
            for q in (-1, 1): rod("Leg", (x + q * 0.25, y + s * 0.27, 0.36), (x + q * 0.27, y + s * 0.29, 0.02), 0.022, wd, 8)
        make_cyl("Table", (-5.55, 10.85, 0.47), 0.24, 0.035, wd, segments=18)
        for a in (0.5, 2.6, 4.7): rod("TLeg", (-5.55 + math.cos(a) * 0.05, 10.85 + math.sin(a) * 0.05, 0.46), (-5.55 + math.cos(a) * 0.18, 10.85 + math.sin(a) * 0.18, 0.02), 0.018, wd, 6)


def board_fence(name, axis, line, a0, a1, out, h=1.80, z=GZ):
    """a board fence with posts and rails, 4 cm thick, a dark line at every joint"""
    c = (0.62, 0.52, 0.40, 1.0)
    with one(name):
        def f(u0, u1, d0, d1, z0, z1, k): bx("F", *((u0, u1, line + d0, line + d1) if axis == "X" else (line + d0, line + d1, u0, u1)), z + z0, z + z1, k, chamfer=0.0)
        n = int((a1 - a0) / 0.64); w = (a1 - a0) / n
        for k in range(n): f(a0 + k * w + 0.006, a0 + (k + 1) * w - 0.006, -0.02, 0.02, 0.04, h + 0.03 * math.sin(k * 1.7), shade(c, random.Random(k * 7 + n).uniform(0.90, 1.08)))
        f(a0, a1, -0.008, 0.008, 0.05, h - 0.06, shade(c, 0.45))
        for zz in (0.35, 1.45): f(a0, a1, out * 0.02, out * 0.06, zz, zz + 0.09, shade(c, 0.85))
        for k in range(int((a1 - a0) / 2.4) + 1): u = min(a1 - 0.05, a0 + 0.05 + k * 2.4); f(u - 0.05, u + 0.05, out * 0.02, out * 0.12, 0.0, h + 0.10, shade(c, 0.78))


def far_house(name, x, y, yaw, w=12.0, d=8.5, h=2.8, col=0, garage=True, z=GZ, plain=False):
    """a tract house for the next streets: a gable with eaves, trimmed windows, a door under a hood, a garage. Front to -y, then turned.
    plain: what is left of one 60 m off"""
    c = [(0.86, 0.82, 0.72, 1.0), (0.74, 0.70, 0.62, 1.0), (0.82, 0.78, 0.70, 1.0), (0.68, 0.64, 0.58, 1.0), (0.80, 0.70, 0.58, 1.0)][col % 5]; rf = shade(ROOF, (1.0, 0.86, 1.14)[col % 3])
    def go():
        F = -d / 2.0; p = lambda *a: bx("H", *a, chamfer=0.0)
        p(-w / 2.0, w / 2.0, F, -F, 0.0, h, c)
        make_prism("Roof", (0, 0, 0), [(F - 0.5, h - 0.12), (-F + 0.5, h - 0.12), (-F + 0.5, h + 0.06), (0.0, h + d * 0.27), (F - 0.5, h + 0.06)], w + 0.9, rf, axis="X")
        for s in (-1, 1): p(-w / 2.0 - 0.45, w / 2.0 + 0.45, s * (0.52 - F) - 0.035, s * (0.52 - F) + 0.035, h - 0.14, h + 0.08, TRIM)
        if not plain:
            p(-w / 2.0 - 0.05, w / 2.0 + 0.05, F - 0.05, -F + 0.05, 0.0, 0.22, CONC)
            for k in range(1, 5):
                t = k / 5.0; zz = h + 0.06 + (d * 0.27 - 0.06) * t
                for s in (-1, 1): p(-w / 2.0 - 0.45, w / 2.0 + 0.45, s * (0.5 - F) * (1 - t) - 0.03, s * (0.5 - F) * (1 - t) + 0.03, zz - 0.01, zz + 0.03, shade(rf, 0.8))
        g = w / 2.0 - 2.4 if garage else 99.0
        for u in (-w / 2.0 + 1.7, -w / 2.0 + 4.1, w / 2.0 - 1.8):
            if u < g - 1.6: out_window("X", F, u, 0.95, 2.10, 1.35, -1, shutters=(col % 2 == 0), plain=plain)
        for u in (-w * 0.28, w * 0.05, w * 0.32): out_window("X", -F, u, 0.95, 2.10, 1.30, 1, shutters=False, plain=plain)
        for s in (-1, 1): out_window("Y", s * w / 2.0, 0.4, 0.95, 2.10, 1.10, s, shutters=False, plain=plain)
        dx = -w / 2.0 + 6.0; p(dx - 0.45, dx + 0.45, F - 0.05, F, 0.15, 2.2, ((0.42, 0.28, 0.20, 1.0), (0.28, 0.36, 0.38, 1.0), (0.50, 0.20, 0.16, 1.0))[col % 3]); p(dx - 1.0, dx + 1.0, F - 1.3, F, 2.45, 2.60, rf)
        if not plain:
            p(dx - 1.0, dx + 1.0, F - 1.3, F, 0.0, 0.15, CONC)
            for s in (-0.9, 0.9): p(dx + s - 0.06, dx + s + 0.06, F - 1.25, F - 1.13, 0.15, 2.45, TRIM)
        if garage:
            p(g - 1.5, g + 1.5, F - 0.03, F + 0.01, 0.0, 2.35, TRIM); p(g - 1.36, g + 1.36, F - 0.05, F, 0.02, 2.20, (0.88, 0.86, 0.82, 1.0))
            for k in (() if plain else (1, 2, 3)): p(g - 1.36, g + 1.36, F - 0.06, F - 0.04, 0.54 * k, 0.54 * k + 0.03, (0.68, 0.66, 0.62, 1.0))
        p(-w * 0.28, -w * 0.28 + 0.7, 0.5, 1.2, h + 0.5, h + d * 0.27 + 0.9, (0.46, 0.32, 0.26, 1.0))
    with one(name): SB.placed(go, (x, y, z), yaw=yaw)


def leafy(name, x, y, h, r, col=(0.30, 0.42, 0.22, 1.0), seed=0, z=GZ, bark=(0.38, 0.30, 0.23, 1.0), near=False, lobes=6):
    """a shade tree: a flared trunk, limbs that go up into the crown, lobes of leaf round it in three greens; near: more of each"""
    rnd = random.Random(seed + 11)
    with one(name):
        t = 0.018 * h + 0.08; make_lathe("Trunk", (x, y, z), [(0.0, -0.05), (t * 1.7, -0.05), (t * 1.15, 0.22), (t, h * 0.18), (t * 0.8, h * 0.42), (0.0, h * 0.46)] if near else [(t * 1.5, -0.05), (t, h * 0.12), (0.0, h * 0.5)], bark, segments=9 if near else 6)
        for k in range(4 if near else 0): a = k * 1.571 + rnd.uniform(-0.4, 0.4); c, s = math.cos(a), math.sin(a); make_tube("Limb", [(x, y, z + h * 0.30), (x + c * r * 0.30, y + s * r * 0.30, z + h * 0.46), (x + c * r * 0.55, y + s * r * 0.55, z + h * 0.60)], t * 0.42, bark, segments=6)
        for k in range(9 if near else lobes):
            a = k * 2.399; q = r * (0.0 if k == 0 else 0.42 + 0.16 * (k % 3)); zz = z + h * (0.80 if k == 0 else 0.56 + 0.10 * (k % 3) + rnd.uniform(-0.03, 0.03))
            make_blob("Lobe", (x + math.cos(a) * q, y + math.sin(a) * q, zz), r * rnd.uniform(0.44, 0.60) * (1.0 if near else 1.12), shade(col, (1.0, 1.14, 0.86)[k % 3]), noise=0.20, seed=seed * 17 + k, rings=6 if near else 5, segments=10 if near else 7, squash=0.80)


def shrubs(name, pts, col=(0.26, 0.38, 0.22, 1.0), z=GZ):
    with one(name):
        for k, (x, y, r, h) in enumerate(pts): make_blob("S", (x, y, z + h * 0.48), r, shade(col, (1.0, 1.12, 0.9)[k % 3]), noise=0.16, seed=k * 5 + 3, rings=5, segments=9, squash=h * 0.52 / r)


def tree_band(name, cx, cy, R, h0, h1, col, seed=0, crowns=60):
    """a ring of far trees all round, crown by crown: each is four faces wide, round at the top, its shoulders dipping behind the next one's"""
    rnd = random.Random(seed); n = crowns * 4; hs = [rnd.uniform(0, 1) for _ in range(crowns)]; big = [0.5 + 0.5 * math.sin(math.tau * k * 5 / crowns + seed) for k in range(crowns)]
    bow, out = (0.70, 0.93, 1.0, 0.93), (0.0, 0.8, 1.0, 0.8); rows = []
    for zf in (-0.06, 0.62, 1.0):
        row = []
        for k in range(n + 1):
            c, q = divmod(k % n, 4); a = math.tau * (k % n) / n; h = h0 + (h1 - h0) * (0.6 * hs[c] + 0.4 * big[c]); lean = 0.0 if zf < 1.0 else 1.6
            r = R - out[q] * 2.6 + lean + (hs[c] - 0.5) * 0.05 * R; row.append((cx + math.cos(a) * r, cy + math.sin(a) * r, GZ + (h * zf * (bow[q] if zf > 0.5 else 1.0) if zf > 0 else -0.6)))
        rows.append(row)
    tone = [rnd.uniform(0.82, 1.12) for _ in range(crowns)]
    lin = lambda c: tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c[:3]) + (1.0,)          # sheet() writes its colours in linear light, every other maker in display values
    SB.sheet(name, rows, lambda x, y, z, i, j: lin(shade(col, tone[j // 4] * (0.74 + 0.20 * i) * (1.0, 1.05, 0.98, 0.92)[j % 4])), flip=True)


def build_back_yard():
    bx("Out_Yard_Lawn", -34.0, 3.4, 7.3, 25.4, GZ - 0.10, GZ + 0.012, GRASS); bx("Out_Side_Lawn", XE + 0.2, 3.4, 1.2, 7.4, GZ - 0.10, GZ + 0.012, shade(GRASS, 0.97))
    board_fence("Out_Fence_E", "Y", 3.4, 1.2, 25.4, -1); board_fence("Out_Fence_N", "X", 25.4, -34.0, 3.4, -1)
    with one("Out_AC_Unit"):                                     # the condenser by the garage's back wall
        x, y = 0.9, 8.15; bx("Pad", x - 0.50, x + 0.50, y - 0.48, y + 0.48, GZ, GZ + 0.09, CONC); bx("Case", x - 0.40, x + 0.40, y - 0.38, y + 0.38, GZ + 0.09, GZ + 0.86, (0.66, 0.66, 0.62, 1.0)); make_cyl("Fan", (x, y, GZ + 0.87), 0.31, 0.03, DARK, segments=20)
        for k in range(8): bx("Fin", x - 0.41, x + 0.41, y - 0.39, y + 0.39, GZ + 0.17 + k * 0.085, GZ + 0.20 + k * 0.085, (0.48, 0.48, 0.46, 1.0), chamfer=0.0)
    with one("Out_Yard_Bed"):                                    # a bed along the back fence
        bx("Soil", -20.0, 2.4, 24.0, 25.3, GZ, GZ + 0.05, (0.34, 0.26, 0.20, 1.0)); bx("Edge", -20.0, 2.4, 23.92, 24.0, GZ, GZ + 0.09, CONC)
    shrubs("Out_Yard_Shrubs", [(-18.0 + k * 1.9, 24.65, 0.62 + 0.10 * (k % 3), 0.95 + 0.25 * (k % 2)) for k in range(2, 11)])
    leafy("Out_Yard_Myrtle", -8.6, 20.6, 4.6, 1.9, (0.66, 0.38, 0.48, 1.0), 7, bark=(0.60, 0.50, 0.42, 1.0), near=True); leafy("Out_Yard_Oak", 0.2, 19.2, 7.5, 2.9, (0.30, 0.42, 0.22, 1.0), 4, near=True)
    # over the fences: the neighbours, their trees, the next street's roofs
    for k, (x, y, c) in enumerate(((-14.0, 37.0, 1), (4.5, 37.5, 2), (23.0, 36.5, 4), (-33.0, 37.2, 3))): far_house(f"Out_N_House_{k}", x, y, math.pi, col=c, plain=(k != 1))
    with one("Out_N_Far_Houses"):
        for k in range(6): far_house(f"NF_{k}", -52.0 + k * 19.0, 61.0 + 1.5 * (k % 2), 0.0, col=k + 2, plain=True)
    far_house("Out_NE_House", 12.8, 11.0, -math.pi / 2.0, col=0, garage=False, plain=True)
    with one("Out_N_Trees"):
      for k, (x, y, h, r) in enumerate(((-24.0, 30.0, 8.0, 3.0), (-4.5, 30.5, 9.0, 3.4), (13.5, 30.0, 8.5, 3.1), (-14.0, 49.0, 9.5, 3.6), (6.0, 50.0, 10.0, 3.8), (28.0, 49.0, 9.0, 3.5), (-34.0, 50.0, 9.0, 3.4), (9.0, 22.5, 7.0, 2.6))): leafy(f"NT_{k}", x, y, h, r, (0.28, 0.39, 0.21, 1.0) if k % 2 else (0.32, 0.43, 0.23, 1.0), 20 + k, lobes=4)


# ════════════════════════════════════════════════════════════════
# MEADOWLARK CIRCLE, in build_meadowlark_circle.py's own coordinates
# ════════════════════════════════════════════════════════════════
M_NORTH = [("Lot1414", -2.0), ("Lot1420", 14.0), ("Miller", 34.0)]
M_SOUTH = [("Caldwell", -24.0), ("Salinas", -6.0), ("Kowalski", 12.0)]


def street_view():
    BX, BR, FR, HW, ED, X0 = 46.0, 9.0, 6.0, 3.5, 1.5, -70.0
    dx = math.sqrt((BR + FR) ** 2 - (HW + FR) ** 2); xf = BX - dx; at = math.degrees(math.atan2(HW + FR, dx))
    sf, nf = arc_path((xf, -(HW + FR)), FR, 90.0, at, 7.0), arc_path((xf, HW + FR), FR, -at, -90.0, 7.0); bulb = arc_path((BX, 0.0), BR, -(180.0 - at), 180.0 - at, 6.0)
    edge = EdgePath(join_paths(line_path((X0, -HW), (xf, -HW)), sf, bulb, nf, line_path((xf, HW), (X0, HW))), out_right=True)
    back = lambda x, s: edge.y_at_x(x, ED, s * 6.0)
    gx = lambda hx, s: hx + 3.1 * s
    bx("Out_Ground_Far", -260.0, 260.0, -260.0, 260.0, -0.22, -0.16, (0.34, 0.42, 0.24, 1.0), chamfer=0.0)
    bx("Out_Grass", X0, 96.0, -72.0, 15.0, -0.17, -0.012, shade(GRASS, 0.96), chamfer=0.0)
    with one("Out_Street"):
        bx("Asphalt", X0, xf, -HW, HW, -0.06, 0.0, ASPHALT, chamfer=0.0); make_flat_polygon("Bulb", join_paths(sf, bulb, nf), 0.0, -0.06, ASPHALT)
        for k, (x, y, r) in enumerate(((44.0, 2.4, 0.9), (49.5, -2.0, 0.7), (31.0, -1.2, 0.6))): blot("Patch", x, y, r, shade(ASPHALT, 0.86), 40 + k)
    MX0, MX1 = 34.55, 39.65                                      # the Millers' drive, two cars wide (this set's door)
    mouths = [edge.mouth(MX0, MX1, 6.0)] + [edge.mouth(gx(h, s) - 1.6, gx(h, s) + 1.6, s * 4.0) for s, L in ((1, M_NORTH[:-1]), (-1, M_SOUTH)) for _, h in L]
    with one("Out_Curb_And_Walk"):
        make_street_edge("E", edge, mouths, walk_col=CONC)
        inner = edge.offset(-0.40); i = 0
        while i < len(edge.pts) - 1: j = min(i + 8, len(edge.pts) - 1); make_slab_between("Gutter", inner[i:j + 1], edge.pts[i:j + 1], 0.004, -0.01, (0.50, 0.50, 0.48, 1.0)); i = j
        for k in range(int(edge.length / 1.5)):                  # the walk's joints, every metre and a half
            s = k * 1.5; p = edge.point_at(s); q = edge.point_at(min(edge.length, s + 0.02)); d = math.hypot(q[0] - p[0], q[1] - p[1]) or 1.0; n = ((q[1] - p[1]) / d, -(q[0] - p[0]) / d)
            if 16.0 < p[0] and not any(m and m[0] - 0.8 < s < m[1] + 0.8 for m in mouths): make_rot_box("Joint", (p[0] + n[0] * 0.86, p[1] + n[1] * 0.86, 0.0705), (1.24, 0.016, 0.004), shade(CONC, 0.72), yaw=math.atan2(n[1], n[0]))
    # the Millers' own: the drive with its joints, the lawn, the beds, the mailbox, the cracked sprinkler and its stripe
    with one("Out_Driveway"):
        xs = [MX0 + (MX1 - MX0) * k / 10.0 for k in range(11)]; make_slab_between("D", [(x, back(x, 1)) for x in xs], [(x, 15.31) for x in xs], 0.07, -0.02, CONC)
        for y in (9.9, 12.6): bx("JX", MX0, MX1, y - 0.010, y + 0.010, 0.06, 0.0725, shade(CONC, 0.70), chamfer=0.0)
        bx("JY", 37.09, 37.11, back(37.1, 1) + 0.02, 15.3, 0.06, 0.0725, shade(CONC, 0.70), chamfer=0.0); blot("Oil", 35.95, 13.4, 0.30, shade(CONC, 0.80), 61, 0.07); blot("Oil2", 38.4, 12.0, 0.22, shade(CONC, 0.84), 62, 0.07)
    lawn = shade(GRASS, 1.04)
    def lot(tag, a, b, s, fy):
        xs = [a + (b - a) * k / 20.0 for k in range(21)]; make_slab_between(f"Out_{tag}_Lawn", [(x, back(x, s)) for x in xs], [(x, fy) for x in xs], 0.012, -0.05, lawn)
    lot("Miller", 25.1, 43.6, 1, 20.0)
    soil = (0.34, 0.26, 0.20, 1.0)
    with one("Out_Miller_Bed"):
        bx("Soil", 39.9, 41.2, 14.1, 15.3, 0.0, 0.05, soil); bx("Edge", 39.85, 41.25, 14.02, 14.1, 0.0, 0.09, CONC); bx("Soil2", 27.8, 33.2, 18.9, 19.7, 0.0, 0.05, soil); bx("Edge2", 27.8, 33.2, 18.82, 18.9, 0.0, 0.09, CONC)
    shrubs("Out_Miller_Shrubs", [(40.30, 14.70, 0.40, 0.80), (40.95, 14.72, 0.34, 0.66), (28.3, 19.3, 0.40, 0.75), (29.2, 19.3, 0.44, 0.85), (30.1, 19.3, 0.40, 0.75), (31.0, 19.3, 0.44, 0.85), (31.9, 19.3, 0.40, 0.75), (32.7, 19.3, 0.40, 0.8)], z=0.02)
    with one("Out_Miller_Mailbox"):
        x = 40.75; y = back(x, 1) + 0.28; bx("Post", x - 0.05, x + 0.05, y - 0.05, y + 0.05, 0.0, 1.08, (0.30, 0.30, 0.32, 1.0)); make_prism("Box", (x, y, 1.08), [(-0.11, 0.0), (0.11, 0.0), (0.11, 0.13), (0.075, 0.21), (0.0, 0.24), (-0.075, 0.21), (-0.11, 0.13)], 0.48, (0.22, 0.26, 0.34, 1.0), axis="Y"); bx("Flag", x + 0.11, x + 0.135, y - 0.02, y + 0.12, 1.20, 1.25, RED)
    make_cyl("Miller_Cracked_Head", (25.9, 5.5, 0.04), 0.035, 0.08, (0.24, 0.26, 0.24, 1.0), segments=8); bx("Sidewalk_Etch_Stripe", 24.7, 25.3, 4.19, 4.31, 0.06, 0.0725, (0.48, 0.48, 0.46, 1.0), chamfer=0.0)
    leafy("Out_Miller_Tree", 29.4, 10.6, 6.2, 2.4, (0.31, 0.43, 0.23, 1.0), 3, z=0.0, near=True)

    # the houses that face each other here: opaque panes (they are 25 m off), each house one mesh
    keep = BLD.GLASS, BLD.GLASS_LIT; BLD.GLASS, BLD.GLASS_LIT = (0.34, 0.40, 0.44, 1.0), (0.86, 0.76, 0.54, 1.0)
    def rakes(cx, cy):                                           # make_ranch_house's gable boards lie LEVEL, half way up the roof, and stick out either side of it: raked ones instead
        for o in ([o for o in bpy.data.objects if "_Gable_Trim_" in o.name] if bpy else []): bpy.data.objects.remove(o, do_unlink=True)
        for sx in (-1, 1):
            for sy in (-1, 1): beam("Rake", (cx + sx * 5.47, cy + sy * 4.55, 2.87), (cx + sx * 5.47, cy, 5.13), 0.05, 0.18, TRIM)
    ranch = dict(w=10.0, d=8.0, h=2.8, lit=(False, False, False), porch=True, shrubs=True)
    for k, (tag, hx) in enumerate(M_SOUTH):
        if tag != "Kowalski": far_house(f"Out_{tag}_House", hx, -19.5, math.pi, w=10.0, d=8.0, col=3 - k, z=0.0, plain=(k == 0))   # 55 and 75 m down the block
        else:
          with one(f"Out_{tag}_House"): BLD.make_ranch_house(tag, hx, -19.5, "+Y", ((0.72, 0.68, 0.60, 1.0), (0.78, 0.72, 0.62, 1.0), (0.84, 0.80, 0.70, 1.0))[k], shade(ROOF, (1.1, 0.9, 1.0)[k]), garage=True, apron=False, **ranch); rakes(hx, -19.5)
        g = gx(hx, -1); f, b = drive_lines(edge, g - 1.6, g + 1.6, -15.7, -6.0); make_slab_between(f"Out_{tag}_Driveway", f, b, 0.07, 0.0, CONC); lot(tag, hx - 8.85, hx + 8.85, -1, -15.5)
        with one(f"Out_{tag}_Mailbox"): bx("P", hx + 5.15, hx + 5.25, -5.2, -5.1, 0.0, 1.08, (0.30, 0.30, 0.32, 1.0)); bx("B", hx + 5.09, hx + 5.31, -5.39, -4.91, 1.08, 1.32, (0.22, 0.26, 0.34, 1.0))
    far_house("Out_Lot1420_House", 14.0, 19.5, 0.0, w=10.0, d=8.0, col=3, z=0.0, plain=True)
    f, b = drive_lines(edge, 15.5, 18.7, 15.7, 6.0); make_slab_between("Out_Lot1420_Driveway", f, b, 0.07, 0.0, CONC); lot("Lot1420", 5.1, 22.9, 1, 15.5)
    with one("Out_Geller_House"): far_house("GH", 68.5, 0.0, -math.pi / 2.0, w=10.0, d=8.0, col=3, garage=False, z=0.0)
    BLD.GLASS, BLD.GLASS_LIT = keep
    with one("Out_Geller_Ground"): bx("L", 56.5, 64.5, -9.0, 9.0, -0.02, 0.012, lawn, chamfer=0.0); bx("W", 56.5, 64.5, -0.6, 0.6, 0.0, 0.07, CONC, chamfer=0.0)
    # NexCorp's lot across the way: the fence with its green screen, the white van, the water tower behind it
    with one("Out_NexCorp_Fence"):
        rl, gn = (0.66, 0.68, 0.70, 1.0), (0.20, 0.36, 0.26, 1.0)
        for ax, line, a, b in (("X", -29.0, 30.0, 62.0), ("Y", 30.0, -52.0, -29.0)):
            def f(u0, u1, d, z0, z1, k): bx("F", *((u0, u1, line - d, line + d) if ax == "X" else (line - d, line + d, u0, u1)), z0, z1, k, chamfer=0.0)
            n = int((b - a) / 3.0); st = (b - a) / n
            for k in range(n): f(a + k * st + 0.04, a + (k + 1) * st - 0.04, 0.02, 0.06, 1.98, shade(gn, (1.0, 0.92, 1.07)[k % 3]))
            for k in range(n + 1): f(a + k * st - 0.04, a + k * st + 0.04, 0.045, -0.05, 2.28, rl)
            f(a, b, 0.03, 2.14, 2.20, rl); f(a, b, 0.012, 1.98, 2.15, (0.60, 0.62, 0.64, 1.0)); f(a, b, 0.03, 0.03, 0.08, rl)
    bx("Out_NexCorp_Lot", 30.0, 62.0, -52.0, -29.0, -0.10, 0.0, (0.46, 0.455, 0.43, 1.0), chamfer=0.0)
    def van():                                                   # nose to +y
        prof = ((-2.6, 0.42), (2.58, 0.42), (2.66, 0.62), (2.60, 1.02), (1.85, 1.22), (1.10, 2.02), (0.80, 2.12), (-2.5, 2.14), (-2.62, 2.02)); pn = (0.24, 0.28, 0.32, 1.0)
        SB.loft("Van", [[(m * k, y, 0.42 + (z - 0.42) * t) for y, z in prof] for m, k, t in ((-1, 0.98, 0.94), (-1, 0.90, 1.0), (1, 0.90, 1.0), (1, 0.98, 0.94))], (0.92, 0.92, 0.90, 1.0))
        SB.plate("Screen", [(-0.80, 1.80, 1.30), (0.80, 1.80, 1.30), (0.72, 1.18, 1.98), (-0.72, 1.18, 1.98)], 0.04, pn); bx("Under", -0.8, 0.8, -2.4, 2.4, 0.25, 0.45, DARK)
        for m in (-1, 1):
            bx("Side", m * 0.93, m * 0.99, 0.35, 1.30, 1.25, 1.80, pn); bx("Stripe", m * 0.95, m * 0.995, -2.4, 2.3, 0.78, 0.96, (0.20, 0.45, 0.48, 1.0))
            for y in (-1.6, 1.65): SB.wheel("Wheel", m * 0.88, y, 0.36, 0.36, 0.24)
    with one("Out_NexCorp_Van"): SB.placed(van, (33.5, -26.6, 0.0), yaw=math.radians(-90))
    with one("Out_Water_Tower"):                                 # sixty-two feet; the sibling set's numbers
        tx, ty, st, rl = 46.0, -40.0, (0.72, 0.74, 0.76, 1.0), (0.50, 0.52, 0.54, 1.0); L4 = [k * math.pi / 2.0 + math.pi / 4.0 for k in range(4)]
        def leg(a, z): r = 6.0 - 0.95 * (z - 0.3) / 15.48; return (tx + r * math.cos(a), ty + r * math.sin(a), z)
        lv = (1.2, 5.4, 10.6, 15.0)
        for k, a in enumerate(L4):
            b = L4[(k + 1) % 4]; make_tube("Leg", [leg(a, 0.0), leg(a, 15.78)], 0.26, st, segments=10); p = leg(a, 0.3); bx("Foot", p[0] - 0.5, p[0] + 0.5, p[1] - 0.5, p[1] + 0.5, 0.0, 0.30, CONC)
            for z in (5.4, 10.6): make_tube("Strut", [leg(a, z), leg(b, z)], 0.11, st, segments=6)
            for z0, z1 in zip(lv, lv[1:]): make_tube("Rod", [leg(a, z0), leg(b, z1)], 0.055, st, segments=5); make_tube("Rod", [leg(b, z0), leg(a, z1)], 0.055, st, segments=5)
        make_lathe("Riser", (tx, ty, 0.0), [(0.0, 0.0), (0.65, 0.0), (0.58, 0.4), (0.58, 12.6), (0.95, 13.1), (0.0, 13.1)], st, segments=14); make_lathe("Tank", (tx, ty, 13.0), [(0.0, 0.0), (2.6, 0.0), (4.4, 1.2), (5.0, 2.6), (5.0, 6.4), (4.55, 7.1), (3.2, 7.6), (1.2, 7.95), (0.0, 8.05)], (0.88, 0.89, 0.88, 1.0), segments=28)
        make_lathe("Band", (tx, ty, 16.6), [(4.9, 0.0), (5.07, 0.02), (5.07, 1.18), (4.9, 1.2)], (0.22, 0.38, 0.62, 1.0), segments=28, loop=True); make_lathe("Walk", (tx, ty, 15.8), [(4.95, 0.0), (5.75, 0.0), (5.75, 0.12), (4.95, 0.12)], rl, segments=28, loop=True)
        ringp = lambda a, z: (tx + 5.65 * math.cos(a), ty + 5.65 * math.sin(a), z)
        for k in range(14): rod("Rail", ringp(math.tau * k / 14, 15.9), ringp(math.tau * k / 14, 16.9), 0.035, rl, 4)
        make_tube("RailTop", [ringp(math.tau * k / 28, 16.9) for k in range(29)], 0.04, rl, segments=5); make_lathe("Finial", (tx, ty, 21.0), [(0.0, 0.0), (0.25, 0.0), (0.12, 0.3), (0.12, 0.9), (0.0, 1.0)], st, segments=8)
    for k, lx in enumerate((-4.0, 30.0)):                        # the streetlamps
        with one(f"Out_Streetlamp_{k}"):
            s = (0.34, 0.35, 0.36, 1.0); make_lathe("Pole", (lx, -5.3, 0.0), [(0.0, 0.0), (0.16, 0.0), (0.16, 0.10), (0.10, 0.16), (0.09, 3.0), (0.07, 5.9), (0.0, 5.95)], s, segments=10); make_tube("Arm", [(lx, -5.3, 5.80), (lx, -4.6, 6.05), (lx, -3.9, 6.0)], 0.045, s, segments=8); make_prism("Head", (lx, -3.7, 5.95), [(-0.30, -0.10), (0.30, -0.02), (0.34, 0.06), (0.10, 0.10), (-0.30, 0.04)], 0.34, s, axis="X"); bx("Lens", lx - 0.13, lx + 0.13, -3.92, -3.50, 5.82, 5.86, (0.96, 0.92, 0.78, 1.0))
    # the next streets: roofs and crowns in layers, then the far trees
    H = math.pi / 2.0
    for k, (x, y, yw, c) in enumerate(((-22.0, -46.0, math.pi, 0), (-3.0, -47.0, math.pi, 2), (15.5, -46.0, math.pi, 1), (72.0, -30.0, -H, 4), (77.0, -50.0, -H, 0), (70.0, 24.0, -H, 1), (88.0, 2.0, H, 3), (89.0, -20.0, H, 2), (88.0, 22.0, H, 0))): far_house(f"Out_Next_{k}", x, y, yw, col=c, z=0.0, plain=(k != 2))
    with one("Out_Far_Houses"):
        for k in range(8): far_house(f"FH_{k}", -42.0 + k * 18.5, -70.0 - 2.0 * (k % 2), 0.0 if k % 2 else math.pi, col=k + 1, z=0.0, plain=True)
    trees = ((-15.2, -10.5, 6.5, 2.4), (3.0, -10.2, 6.0, 2.3), (20.8, -11.5, 7.0, 2.7), (22.5, -27.0, 8.5, 3.3), (2.6, -30.0, 8.0, 3.0), (-14.5, -30.5, 9.0, 3.4), (26.0, -36.5, 9.0, 3.3), (66.0, -27.5, 8.0, 3.1), (62.5, -12.5, 6.0, 2.3), (60.8, 12.8, 6.8, 2.5), (49.0, 14.5, 6.2, 2.3), (78.0, 10.0, 9.0, 3.4), (79.5, -9.0, 9.0, 3.5),
             (-32.0, -55.0, 10.0, 3.8), (-8.0, -57.0, 9.0, 3.5), (8.0, -59.0, 10.0, 3.9), (26.0, -58.0, 10.5, 4.0), (39.0, -60.0, 10.0, 3.9), (54.0, -59.0, 11.0, 4.2), (68.0, -61.0, 10.0, 3.8), (84.0, -58.0, 10.0, 3.8), (21.5, 10.5, 6.0, 2.3))
    for nm, a, b in (("Out_S_Trees_Near", 0, 13), ("Out_S_Trees_Far", 13, 99)):
        with one(nm):
            for k, (x, y, h, r) in enumerate(trees):
                if a <= k < b: leafy(f"ST_{k}", x, y, h, r, ((0.30, 0.42, 0.22, 1.0), (0.27, 0.38, 0.21, 1.0), (0.34, 0.44, 0.24, 1.0))[k % 3], 50 + k, z=0.0, lobes=5 if b == 13 else 4)


def build_outside():
    SB.placed(street_view, MOVE)
    build_back_yard()
    # rings of far trees round the garage: they close the horizon whichever way a door or a window looks
    for nm, R, h0, h1, c, sd, n in (("Near", 84.0, 6.0, 9.5, (0.28, 0.38, 0.21, 1.0), 1, 58), ("Mid", 112.0, 9.0, 12.5, (0.33, 0.42, 0.28, 1.0), 2, 64), ("Far", 146.0, 12.5, 16.0, (0.41, 0.49, 0.39, 1.0), 3, 70)): tree_band(f"Out_Trees_{nm}", -1.0, -8.0, R, h0, h1, c, sd, n)


def main():
    clear_scene()
    build_shell()
    build_big_door()
    build_house_door()
    GEO.AUTO_CHAMFER = False                                     # rooms seen through a door, houses seen across a lawn: plain edges
    build_mudroom()
    GEO.AUTO_CHAMFER = True
    build_shelving()
    build_bicycle()
    build_workbench()
    build_pegboard()
    build_tool_chest()
    build_east_end()
    build_mower()
    build_north_wall()
    build_long_tools()
    build_shoplight()
    build_corolla()
    GEO.AUTO_CHAMFER = False
    build_house_outside()
    build_outside()
    GEO.AUTO_CHAMFER = True
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/miller_garage.glb"))
    print(f"\n[build_miller_garage] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
