"""
build_nexcorp_gas_go.py
══════════════════════════════════════════════════════════════════
VOL 6 · NexCorp Gas & Go · Skip Donnelly's shift.

Across the intersection from the Kwik Stop. Per _VOL6_WIKI.md:
'Skip's shift. Across the intersection from the Kwik Stop. The
locker (#4, combination is Skip's ex-wife's birthday backward).'

Distinguishing notes from the Kwik Stop:
  · Smaller convenience footprint, BIGGER pump-canopy presence
    (visible through windows)
  · Employee locker room visible at back (#4 prominent)
  · NexCorp corporate-blue brand vs Kwik Stop's brand red
  · Skip's manager office at back-left
  · Less stocked, more transactional (gas station-first)

Footprint: 12m W × 9m D, single floor, ~3.0m ceiling.
Pumps + canopy outside visible through south window.

Run:
    blender --background --python build_nexcorp_gas_go.py

Output:
    godot/assets/3d/locales/nexcorp_gas_go.glb
"""

import bpy
import math
import os
import sys

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

OUTPUT_DIR  = "../../../assets/3d/locales"
OUTPUT_NAME = "nexcorp_gas_go.glb"


# ── Palette ──────────────────────────────────────────────────────
# NexCorp brand: corporate blue + white + dark grey institutional
COL_FLOOR_TILE      = (0.78, 0.74, 0.70, 1.0)
COL_FLOOR_GROUT     = (0.32, 0.30, 0.28, 1.0)
COL_WALL_WHITE      = (0.90, 0.92, 0.94, 1.0)
COL_WALL_NEXCORP    = (0.16, 0.32, 0.56, 1.0)   # NexCorp corporate blue
COL_CEILING_TILE    = (0.86, 0.88, 0.86, 1.0)
COL_GLASS           = (0.62, 0.78, 0.82, 0.55)
COL_METAL_STEEL     = (0.66, 0.68, 0.70, 1.0)
COL_METAL_BLACK     = (0.18, 0.16, 0.14, 1.0)
COL_LOCKER_GREY     = (0.42, 0.44, 0.48, 1.0)
COL_LOCKER_DOORSEAM = (0.32, 0.34, 0.38, 1.0)
COL_COUNTER_LAMINATE= (0.42, 0.40, 0.38, 1.0)
COL_COFFEE_BROWN    = (0.32, 0.18, 0.10, 1.0)
COL_PAPER           = (0.92, 0.88, 0.78, 1.0)

SNACK_TINTS = [
    (0.96, 0.32, 0.18, 1.0), (0.18, 0.62, 0.92, 1.0),
    (0.96, 0.86, 0.28, 1.0), (0.32, 0.78, 0.42, 1.0),
    (0.96, 0.46, 0.22, 1.0), (0.66, 0.32, 0.78, 1.0),
    (0.88, 0.88, 0.88, 1.0),
]

CEIL_Z = 3.00

# (2026-10-06) packaging, not primaries: a gas station's shelves read by
# their BRAND grammar — a bag with a band and a crimp, a tray of bars, a
# quart of oil with its cap — never by a solid saturated block
BRAND_TINTS = [
    (0.80, 0.18, 0.14, 1.0), (0.16, 0.30, 0.62, 1.0), (0.94, 0.74, 0.16, 1.0),
    (0.24, 0.50, 0.26, 1.0), (0.44, 0.20, 0.46, 1.0), (0.90, 0.46, 0.14, 1.0),
    (0.12, 0.12, 0.14, 1.0), (0.86, 0.84, 0.80, 1.0),
]
BAND_TINTS = [(0.96, 0.86, 0.30, 1.0), (0.96, 0.96, 0.94, 1.0), (0.82, 0.16, 0.14, 1.0), (0.14, 0.14, 0.16, 1.0)]


def clear_scene():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for mesh in list(bpy.data.meshes):
        bpy.data.meshes.remove(mesh, do_unlink=True)


def _finalize_mesh(name, verts, faces, base_color):
    mesh = bpy.data.meshes.new(name + "_mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    if not mesh.vertex_colors:
        mesh.vertex_colors.new(name="Col")
    layer = mesh.vertex_colors["Col"]
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            layer.data[li].color = base_color
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def _make_box_vendored(name, center, size, base_color, open_faces=None):
    open_faces = open_faces or set()
    cx, cy, cz = center
    sx, sy, sz = size
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    verts = [
        (cx-hx, cy-hy, cz-hz), (cx+hx, cy-hy, cz-hz),
        (cx+hx, cy+hy, cz-hz), (cx-hx, cy+hy, cz-hz),
        (cx-hx, cy-hy, cz+hz), (cx+hx, cy-hy, cz+hz),
        (cx+hx, cy+hy, cz+hz), (cx-hx, cy+hy, cz+hz),
    ]
    face_defs = [('-Z',(0,3,2,1)),('+Z',(4,5,6,7)),
                 ('-Y',(0,1,5,4)),('+Y',(2,3,7,6)),
                 ('-X',(3,0,4,7)),('+X',(1,2,6,5))]
    out_faces = [vids for tag, vids in face_defs if tag not in open_faces]
    return _finalize_mesh(name, verts, out_faces, base_color)


def make_box(name, center, size, base_color, open_faces=None):
    """DETAIL DRAFT 3 (2026-09-06): delegates to the shared
    _props.geometry.make_box so this set gets the auto-chamfer policy
    (prop-sized boxes get cut edges; walls, floors, plates stay as
    they were). The vendored flat-color box remains as the fallback
    when _props is not importable."""
    try:
        import sys as _sys, os as _os
        _bt = _os.path.dirname(_os.path.abspath(__file__))
        for _c in (_bt, _os.path.dirname(_bt)):
            if _os.path.isdir(_os.path.join(_c, "_props")) and _c not in _sys.path:
                _sys.path.insert(0, _c)
        from _props.geometry import make_box as _shared
    except Exception:
        return _make_box_vendored(name, center, size, base_color, open_faces)
    return _shared(name, center, size, base_color, open_faces)


def make_cyl(name, center, radius, height, base_color, segments=8, axis='Z'):
    cx, cy, cz = center
    h2 = height / 2.0
    verts = []
    for ring in (0, 1):
        z_off = -h2 if ring == 0 else h2
        for i in range(segments):
            ang = 2.0 * math.pi * i / segments
            a = math.cos(ang) * radius
            b = math.sin(ang) * radius
            if axis == 'Z':
                verts.append((cx + a, cy + b, cz + z_off))
            elif axis == 'Y':
                verts.append((cx + a, cy + z_off, cz + b))
            else:
                verts.append((cx + z_off, cy + a, cz + b))
    faces = []
    for i in range(segments):
        ni = (i + 1) % segments
        faces.append([i, ni, ni + segments, i + segments])
    faces.append(list(reversed(range(segments))))
    faces.append(list(range(segments, segments * 2)))
    return _finalize_mesh(name, verts, faces, base_color)


# ════════════════════════════════════════════════════════════════
# SHELL
# ════════════════════════════════════════════════════════════════
def build_shell():
    make_box("Floor", (0.0, 4.5, -0.05), (12.4, 9.4, 0.10), COL_FLOOR_TILE)
    # Grout grid
    for i in range(-5, 6):
        make_box(f"Floor_GroutX_{i}", (i*1.0, 4.5, 0.005),
                 (0.02, 9.4, 0.001), COL_FLOOR_GROUT)
    for j in range(0, 10):
        make_box(f"Floor_GroutY_{j}", (0.0, float(j), 0.005),
                 (12.4, 0.02, 0.001), COL_FLOOR_GROUT)
    # Walls
    for sgn, xpos in [(-1, -6.0), (+1, +6.0)]:
        make_box(f"Wall_X{sgn:+d}", (xpos, 4.5, CEIL_Z/2.0),
                 (0.20, 9.4, CEIL_Z), COL_WALL_WHITE)
    make_box("Wall_N", (0.0, 9.0, CEIL_Z/2.0),
             (12.4, 0.20, CEIL_Z), COL_WALL_WHITE)
    # South wall — door at center, brand-blue panel
    # (2026-10-06: the two picture windows were glass panes on SOLID
    # walls — the store could not see its own pumps. Cut.)
    from _props.structure import make_wall_with_openings
    make_wall_with_openings("Wall_S_W", (-3.80, 0.0, 0), length=4.40, height=CEIL_Z, axis='X',
                            palette={"wall": COL_WALL_NEXCORP, "baseboard": COL_METAL_BLACK},
                            baseboard_face_sign=+1, openings=[(-4.20, 1.65, 2.20, 1.40)])
    make_wall_with_openings("Wall_S_E", (+3.80, 0.0, 0), length=4.40, height=CEIL_Z, axis='X',
                            palette={"wall": COL_WALL_NEXCORP, "baseboard": COL_METAL_BLACK},
                            baseboard_face_sign=+1, openings=[(+4.20, 1.65, 2.20, 1.40)])
    make_box("Wall_S_AboveDoor", (0.0, 0.0, CEIL_Z - 0.30),
             (3.20, 0.20, 0.60), COL_WALL_NEXCORP)
    # Brand sign — NEXCORP letters on white panel on the south wall's ROOM
    # face (the view looks at it from inside). (2026-11-09) At y -0.02 /
    # -0.04 the panel and letters stood inside the 20 cm wall, like the
    # Kwik Stop's — never seen from either side.
    make_box("Brand_BG", (0.0, 0.10 + 0.02, 2.50), (3.00, 0.04, 0.36),
             (0.96, 0.96, 0.96, 1.0))
    make_box("Brand_Letters", (0.0, 0.10 + 0.0425, 2.50), (2.40, 0.005, 0.20),
             COL_WALL_NEXCORP)
    # Glass door + frame
    make_box("Door_Frame_T", (0.0, 0.0, 2.10), (3.00, 0.10, 0.08),
             COL_METAL_STEEL)
    make_box("Door_Frame_B", (0.0, 0.0, 0.04), (3.00, 0.10, 0.08),   # on the floor
             COL_METAL_STEEL)
    make_box("Door_Glass", (0.0, 0.0, 1.05), (2.80, 0.04, 2.00), COL_GLASS)
    # South-side picture windows showing the canopy + pumps
    for sgn, cx in [(-1, -4.20), (+1, +4.20)]:
        make_box(f"Window_S_{sgn:+d}", (cx, 0.0, 1.65),
                 (2.20, 0.012, 1.40), (0.70, 0.82, 0.86, 0.22))
        for k, (dx, w) in enumerate(((-1.06, 0.08), (1.06, 0.08), (0.0, 0.05))):
            make_box(f"Window_S_{sgn:+d}_Mullion_{k}", (cx + dx, 0.0, 1.65), (w, 0.10, 1.40), COL_METAL_STEEL)
        for k, z in enumerate((0.97, 2.33)):
            make_box(f"Window_S_{sgn:+d}_Rail_{k}", (cx, 0.0, z), (2.20, 0.10, 0.06), COL_METAL_STEEL)
        # the window decals: hours, the rewards card, a hiring sign
        make_box(f"Window_S_{sgn:+d}_Decal", (cx - 0.55 * sgn, 0.012, 1.20), (0.40, 0.003, 0.28),
                 (0.96, 0.96, 0.94, 1.0) if sgn < 0 else (0.94, 0.80, 0.20, 1.0))
    # Ceiling
    make_box("Ceiling", (0.0, 4.5, CEIL_Z + 0.05),
             (12.4, 9.4, 0.10), COL_CEILING_TILE)
    # Fluorescent fixtures (less than Kwik Stop — fewer aisles).
    # Back row at 5.3, not 6.0 — at 6.0 the east tube crossed the
    # office's glass partition corner.
    for j, ypos in enumerate([2.5, 5.3]):
        for i in range(-1, 2):
            xp = i * 2.4
            make_box(f"Tube_{j}_{i}", (xp, ypos, CEIL_Z - 0.03),   # against the ceiling (2026-09-22: 5 cm short)
                     (1.8, 0.40, 0.06), (0.96, 0.96, 0.92, 1.0))


# ════════════════════════════════════════════════════════════════
# COUNTER + REGISTER (Skip's post · along the EAST wall, by the front glass)
# ════════════════════════════════════════════════════════════════
# (2026-12-25, pass 856 · the user: "clerks don't have their back and the
# register open to most the store behind them. They're usually with their
# backs to the wall.") The counter ran along the front glass, Skip's side to
# the whole store and the register looking at the window. Now it runs N-S off
# the east wall: Skip stands between it and the wall, the cigarettes behind
# him, facing the door and the aisle; the east picture window is at his right
# hand, so "the counter window" (ch1 n10, n16) still shows him the pumps and
# the street, and the lot behind the car wash is still out of his sight.
CTR_X, CTR_Y = 4.40, 2.05        # the counter body's centre
CTR_LEN = 3.60                   # along Y: 0.25 .. 3.85, its south end 0.15 m off the front wall's face
CTR_BACK = CTR_X + 0.30          # the body's east face: Skip's side (his aisle is 1.2 m, to the wall at 5.90)
CTR_TOP = 1.07


def build_counter():
    cx, cy = CTR_X, CTR_Y
    make_box("Counter", (cx, cy, 0.50), (0.60, CTR_LEN, 1.00), COL_COUNTER_LAMINATE)
    make_box("Counter_Top", (cx - 0.05, cy, 1.04),      # the top overhangs the customer's side
             (0.70, CTR_LEN + 0.10, 0.06), COL_METAL_BLACK)
    # Register: the south end, by the window; its screen to Skip (east)
    ry = 1.30
    make_box("Register_Body", (cx + 0.05, ry, 1.23),   # on the top
             (0.40, 0.36, 0.32), (0.20, 0.20, 0.22, 1.0))
    make_box("Register_Display", (cx + 0.27, ry, 1.40),
             (0.04, 0.30, 0.10), (0.10, 0.32, 0.16, 1.0))
    # Fuel-pump controller (NexCorp distinctive — Kwik Stop doesn't have),
    # beside the register, its screen to Skip
    pcy = 2.55
    make_box("PumpController", (cx + 0.05, pcy, 1.27),   # on the top
             (0.40, 0.80, 0.40), (0.32, 0.34, 0.38, 1.0))
    make_box("PumpController_Screen", (cx + 0.27, pcy, 1.39),
             (0.04, 0.74, 0.20), (0.42, 0.62, 0.88, 1.0))
    # 8 pump-station status LEDs (a row, mostly green, one red), on the face Skip sees
    for i in range(8):
        led_col = (0.96, 0.18, 0.16, 1.0) if i == 3 else (0.32, 0.86, 0.42, 1.0)
        make_box(f"Pump_LED_{i}",
                 (cx + 0.2525, pcy - 0.30 + i * 0.08, 1.17),
                 (0.005, 0.04, 0.04), led_col)
    # Stool — Skip's side, in his aisle
    sx, sy = CTR_BACK + 0.42, 2.00
    make_cyl("Stool_Seat", (sx, sy, 0.66),
             0.16, 0.04, COL_LOCKER_GREY, segments=10)
    make_cyl("Stool_Post", (sx, sy, 0.34),
             0.030, 0.60, COL_METAL_BLACK)
    make_cyl("Stool_Base", (sx, sy, 0.02),   # on the floor
             0.20, 0.04, COL_METAL_BLACK, segments=8)
    # The cigarette wall: behind Skip, on the east wall (it stood on the north
    # wall, the far side of the store from the register, which no store does)
    cig_x = 5.79
    for sh in range(3):
        shz = 1.40 + sh * 0.42
        make_box(f"CigShelf_{sh}", (cig_x, cy, shz),
                 (0.22, 3.20, 0.02), (0.72, 0.60, 0.46, 1.0))
    # the tube over the counter (Tube_Counter_Practical in the .tscn is its light)
    make_box("Tube_Counter", (5.05, cy, CEIL_Z - 0.03), (0.40, 1.80, 0.06), (0.96, 0.96, 0.92, 1.0))


# ════════════════════════════════════════════════════════════════
# LOCKER ROOM (back-NW · Locker #4 is Skip's, canonical)
# ════════════════════════════════════════════════════════════════
def build_lockers():
    # Lockers along the west wall, back half, Y ∈ [5.5, 8.5].
    # Doors/handles/vents/plates sit at lx + offset (EAST face,
    # toward the room). They were authored at lx - offset — the
    # entire bank presented its back to the room with every front
    # detail buried inside the west wall.
    lx = -5.62
    for i in range(6):
        ly = 5.7 + i * 0.55
        # Body
        make_box(f"Locker_{i+1}_Body", (lx, ly, 1.00),
                 (0.50, 0.50, 1.80), COL_LOCKER_GREY)
        make_box(f"Locker_{i+1}_Kick", (lx, ly, 0.05), (0.46, 0.46, 0.10), COL_METAL_BLACK)   # (2026-09-23: the bank stood 10 cm up on nothing)
        # Door seam
        make_box(f"Locker_{i+1}_Door", (lx + 0.21, ly, 1.00),
                 (0.02, 0.48, 1.74), COL_LOCKER_DOORSEAM)
        # Handle
        make_box(f"Locker_{i+1}_Handle", (lx + 0.23, ly + 0.16, 1.00),
                 (0.02, 0.06, 0.06), COL_METAL_BLACK)
        # Vent grille
        for j in range(3):
            make_box(f"Locker_{i+1}_Vent_{j}",
                     (lx + 0.22 + 0.0331, ly, 1.70 + j * 0.08),
                     (0.005, 0.30, 0.02), COL_METAL_BLACK)
        # Number plate — #4 is Skip's, paint it brass instead of paper
        plate_col = (0.78, 0.62, 0.30, 1.0) if (i + 1) == 4 else COL_PAPER
        make_box(f"Locker_{i+1}_Plate", (lx + 0.22 + 0.0331, ly, 1.85),
                 (0.005, 0.18, 0.06), plate_col)
        # The combination lock on #4 (Skip's: ex-wife's birthday backward)
        if (i + 1) == 4:
            make_cyl(f"Locker_{i+1}_Lock", (lx + 0.24, ly - 0.04, 1.30),
                     0.04, 0.04, COL_METAL_BLACK, segments=10, axis='X')

    # Bench in front of lockers
    make_box("Locker_Bench_Seat", (lx + 0.6, 6.8, 0.40),
             (0.32, 2.50, 0.06), (0.42, 0.30, 0.18, 1.0))
    for sy in (-1, +1):
        make_box(f"Locker_Bench_Leg_{sy}",
                 (lx + 0.6, 6.8 + sy * 1.10, 0.20),
                 (0.32, 0.06, 0.40), (0.42, 0.30, 0.18, 1.0))
    # A spare uniform jacket hanging off the bench (NexCorp blue)
    make_box("Spare_Jacket", (lx + 0.48, 5.9, 0.65),
             (0.04, 0.30, 0.50), COL_WALL_NEXCORP)


# ════════════════════════════════════════════════════════════════
# MANAGER'S OFFICE (Skip's, back-east corner · glass partition)
# ════════════════════════════════════════════════════════════════
def build_office():
    # Glass partition wall — splits a small office at NE corner
    make_box("Office_PartW", (+3.0, 7.5, CEIL_Z/2.0),
             (0.10, 3.0, CEIL_Z), COL_GLASS)
    make_box("Office_PartN", (+4.5, 6.0, CEIL_Z/2.0),
             (3.0, 0.10, CEIL_Z), COL_GLASS)
    # Door cut at S of partition
    make_box("Office_Door", (+3.04, 6.5, 1.05),
             (0.04, 0.90, 2.10), (0.42, 0.30, 0.18, 1.0))
    # Desk
    dx, dy = 4.5, 8.5     # against Wall_N (y 9.0, inner face 8.9)
    make_box("Desk_Top", (dx, dy, 0.74),
             (1.40, 0.70, 0.04), (0.36, 0.26, 0.18, 1.0))
    for sx in (-1, +1):
        for sy in (-1, +1):
            make_cyl(f"Desk_Leg_{sx}_{sy}",
                     (dx + sx * 0.62, dy + sy * 0.30, 0.37),
                     0.020, 0.74, (0.24, 0.18, 0.12, 1.0))
    # Computer monitor (the schedule + the dispatch log live here)
    make_box("Monitor_Stand", (dx, dy + 0.16, 0.79), (0.16, 0.12, 0.06), (0.18, 0.18, 0.20, 1.0))   # (2026-09-22: the monitor hung 6 cm over the desk)
    make_box("Monitor_Body", (dx, dy + 0.16, 1.00),
             (0.50, 0.04, 0.36), (0.18, 0.18, 0.20, 1.0))
    make_box("Monitor_Screen", (dx, dy + 0.135, 1.00),
             (0.46, 0.001, 0.32), (0.16, 0.32, 0.56, 1.0))
    # Phone (Skip takes the dispatch calls here)
    from _props.objects import make_desk_phone
    make_desk_phone("Office_Phone", dx + 0.50, dy, 0.76, yaw=1.5708, body=(0.32, 0.30, 0.28, 1.0))   # (pass 458) a telephone, not a box
    # Office chair
    make_box("OfficeChair_Seat", (dx, dy - 0.40, 0.46),
             (0.46, 0.46, 0.08), (0.18, 0.16, 0.16, 1.0))
    # pedestal + base (2026-09-08: the seat hung in the air)
    make_cyl("OfficeChair_Post", (dx, dy - 0.40, 0.22), 0.03, 0.44, COL_METAL_BLACK, segments=8)
    make_cyl("OfficeChair_Base", (dx, dy - 0.40, 0.02), 0.28, 0.04, COL_METAL_BLACK, segments=12)
    make_box("OfficeChair_Back", (dx, dy - 0.62, 0.760),
             (0.46, 0.06, 0.50), (0.18, 0.16, 0.16, 1.0))
    # 4-drawer file cabinet (Skip's dispatch records)
    make_box("FileCab", (+5.62, 8.50, 0.80),
             (0.50, 0.60, 1.60), COL_METAL_BLACK)
    for i in range(4):
        dz = 0.30 + i * 0.36
        make_box(f"FileCab_Drawer_{i}", (+5.62, 8.20, dz),
                 (0.46, 0.02, 0.30), COL_LOCKER_GREY)
        make_box(f"FileCab_Handle_{i}", (+5.62, 8.18, dz),
                 (0.16, 0.04, 0.04), COL_METAL_BLACK)


# ════════════════════════════════════════════════════════════════
# AUTO-SUPPLY AISLE (one aisle, free-standing, E-W) + COFFEE
# ════════════════════════════════════════════════════════════════
def build_floor_props():
    # Single short aisle (gas station, not a grocery)
    ax, ay = -0.8, 4.0      # (2026-10-07: 0.86 m to the coffee bar at -1.0)
    make_box("Aisle_Base", (ax, ay, 0.10),
             (5.0, 0.80, 0.20), COL_COUNTER_LAMINATE)
    # Center spine panel the two shelf sides hang off (a real
    # gondola). The old "shelves" were built (5.0, 0.04, 0.30) —
    # thin VERTICAL walls, not shelf plates — so every product
    # floated, half-buried in a 30cm steel fin ("clipping through
    # each other at odd angles").
    make_box("Aisle_Spine", (ax, ay, 0.95), (5.0, 0.06, 1.50), COL_METAL_STEEL)
    for sh in range(3):
        shz = 0.50 + sh * 0.45
        for sy_sgn in (-1, +1):
            # Horizontal shelf plate, cantilevered off the spine
            make_box(f"Aisle_Shelf_{sh}_y{sy_sgn:+d}",
                     (ax, ay + sy_sgn * 0.21, shz),
                     (5.0, 0.36, 0.04), COL_METAL_STEEL)
    # Aisle top sign — corporate blue
    make_box("Aisle_Sign", (ax, ay, 2.30),
             (5.0, 0.10, 0.26), COL_WALL_NEXCORP)
    for e in (-1, 1):   # hung from the ceiling (2026-09-22: it hung on nothing)
        make_cyl(f"Aisle_Sign_Wire_{e:+d}", (ax + e * 2.0, ay, (2.43 + CEIL_Z) / 2.0), 0.006, CEIL_Z - 2.43, COL_METAL_STEEL, segments=4)

    # Coffee station, simpler than Kwik Stop (gas-station coffee)
    cfx = -5.0
    make_box("Coffee_Counter", (cfx, 3.5, 0.86),
             (1.20, 3.00, 0.04), COL_COUNTER_LAMINATE)
    make_box("Coffee_Base", (cfx, 3.5, 0.42),
             (1.20, 3.00, 0.84), COL_METAL_BLACK)
    # Two pots, no slurpees
    for i, tint in enumerate([(0.18, 0.10, 0.06, 1.0),
                              (0.42, 0.32, 0.20, 1.0)]):
        pot_y = 2.5 + i * 1.50
        make_cyl(f"Coffee_Pot_{i}", (cfx - 0.10, pot_y, 1.05),   # on its burner
                 0.10, 0.30, COL_GLASS, segments=8)
        make_cyl(f"Coffee_Liquid_{i}", (cfx - 0.10, pot_y, 1.00),
                 0.085, 0.20, tint, segments=8)
        make_cyl(f"Coffee_Burner_{i}", (cfx - 0.10, pot_y, 0.89),   # on the counter (2026-09-23: 2 cm over it)
                 0.13, 0.02, COL_METAL_BLACK, segments=8)
    # Cup stack
    for i in range(5):
        make_cyl(f"Coffee_Cup_{i}", (cfx + 0.25, 2.5, 0.90 + i * 0.04),
                 0.04, 0.04, (0.92, 0.86, 0.74, 1.0), segments=10)

    # Beer fridge (single door, smaller than Kwik Stop's wall of them).
    # North wall, between the locker room and Skip's office — it was
    # at (-5.5, 8.0), which is INSIDE the locker bank: lockers 5-6,
    # the bench end and the west wall all ran through its body.
    fx, fy = -3.6, 8.50   # its back on the N wall's face (2026-09-25: 15 cm off it)
    from _props.structure import make_case_shell   # make_box's delegate has put _props on the path
    # an open shell (2026-09-24: a solid body with the shelves and
    # six-packs inside it, behind a glass slab that renders opaque)
    make_case_shell("BeerFridge_Body", (fx, fy, 1.15),   # on the floor (2026-09-22: 5 cm up)
                    (1.00, 0.80, 2.30), (0.42, 0.42, 0.46, 1.0), open_face='-Y')
    for gi, (gx, gw) in enumerate(((-0.26, 0.03), (-0.19, 0.012))):
        make_box(f"BeerFridge_Glint_{gi}", (fx + gx, fy - 0.385, 1.15), (gw, 0.004, 2.26), (0.86, 0.90, 0.92, 1.0))
    # Visible six-packs
    for sh in range(4):
        shz = 0.30 + sh * 0.50
        make_box(f"BeerFridge_Shelf_{sh}",
                 (fx, fy + 0.005, shz),
                 (0.96, 0.75, 0.02), COL_METAL_STEEL)   # side to side, to the back panel
        for b in range(3):
            bx = fx - 0.30 + b * 0.30
            carton = BRAND_TINTS[(sh * 3 + b) % len(BRAND_TINTS)]
            make_box(f"BeerFridge_Sixpack_{sh}_{b}",
                     (bx, fy, shz + 0.01 + 0.065),   # a carrier of six cans (2026-10-06: was a 30 cm block)
                     (0.24, 0.16, 0.13), carton)
            make_box(f"BeerFridge_Sixpack_{sh}_{b}_Band", (bx, fy - 0.081, shz + 0.01 + 0.08), (0.24, 0.003, 0.04), (0.94, 0.92, 0.86, 1.0))
            for ci in range(6):
                make_cyl(f"BeerFridge_Sixpack_{sh}_{b}_Can_{ci}", (bx - 0.075 + (ci % 3) * 0.075, fy - 0.035 + (ci // 3) * 0.07, shz + 0.01 + 0.14),
                         0.032, 0.02, (0.76, 0.78, 0.80, 1.0), segments=8)

    # Restroom door — west wall, marked with M/W signs
    make_box("Restroom_Door", (-5.88, 1.4, 1.05),
             (0.04, 0.90, 2.10), (0.42, 0.30, 0.18, 1.0))
    make_box("Restroom_Sign", (-5.89, 1.4, 2.30),
             (0.02, 0.30, 0.10), (0.96, 0.96, 0.96, 1.0))


# ════════════════════════════════════════════════════════════════
# MERCHANDISE (2026-10-06 · vol 6 contact sheet: "toy blocks")
# ════════════════════════════════════════════════════════════════
def _merch_section(tag, kind, x0, front_y, sgn, z0, k):
    """One 0.48 m facing — the grammar lives in _props/merch.py now (it
    began here, 2026-10-06, and the shelving kit and the Kwik Stop share
    it). make_box's delegate has put _props on the path by this call."""
    from _props.merch import merch_section
    merch_section(tag, kind, x0, front_y, sgn, z0, k, width=0.48)


def build_merchandise_2026_10():
    """The aisle stocked as a gas station stocks it — snacks up top,
    candy and jerky at the hand, auto supply at the shins; price strips
    on every shelf edge; end caps; the water stacked at the counter end.
    Skip's counter: the lottery case, the impulse rack, his phone and
    his vape; the cigarette wall as packs; a roller grill by the coffee."""
    ax, ay = -0.8, 4.0      # (2026-10-07: 0.86 m to the coffee bar at -1.0)
    plan = {0: ("oil", "jug", "oil", "jug", "oil", "jug", "oil", "jug", "oil", "jug"),
            1: ("candy", "jerky", "candy", "nuts", "candy", "jerky", "candy", "nuts", "candy", "jerky"),
            2: ("chips", "chips", "tubes", "cookies", "chips", "chips", "tubes", "cookies", "chips", "chips")}
    for sh in range(3):
        shz = 0.50 + sh * 0.45
        top = shz + 0.02
        for sgn in (-1, +1):
            front_y = ay + sgn * 0.39
            for p, kind in enumerate(plan[sh] if sgn < 0 else tuple(reversed(plan[sh]))):
                x0 = ax - 2.48 + p * 0.50
                _merch_section(f"Aisle_Stock_{sh}_y{sgn:+d}_{p}", kind, x0, front_y, sgn, top, sh * 7 + p + (3 if sgn > 0 else 0))
            make_box(f"Aisle_Price_Strip_{sh}_y{sgn:+d}", (ax, front_y + sgn * 0.003, shz - 0.002), (5.0, 0.006, 0.04),
                     (0.94, 0.94, 0.92, 1.0))
            for p in range(10):
                make_box(f"Aisle_Price_Strip_{sh}_y{sgn:+d}_Tag_{p}", (ax - 2.30 + p * 0.50, front_y + sgn * 0.0065, shz - 0.002),
                         (0.05, 0.002, 0.028), (0.96, 0.84, 0.20, 1.0) if (p + sh) % 4 == 0 else (0.98, 0.98, 0.96, 1.0))
    # end panels and the water at the counter end
    for e in (-1, 1):
        make_box(f"Aisle_End_Panel_{e:+d}", (ax + e * 2.52, ay, 0.95), (0.04, 0.80, 1.70), COL_METAL_STEEL)
    for k in range(3):
        for j in range(2):
            make_box(f"Aisle_Endcap_Water_{k}_{j}", (ax + 2.78, ay - 0.15 + j * 0.30, 0.11 + k * 0.22), (0.40, 0.28, 0.22),
                     (0.70, 0.82, 0.92, 1.0))
            make_box(f"Aisle_Endcap_Water_{k}_{j}_Label", (ax + 2.981, ay - 0.15 + j * 0.30, 0.11 + k * 0.22), (0.003, 0.20, 0.08),
                     (0.16, 0.30, 0.62, 1.0))
    make_box("Aisle_Endcap_Water_Sign", (ax + 2.78, ay, 0.75), (0.36, 0.02, 0.18), (0.96, 0.86, 0.20, 1.0))

    # Skip's counter (top at 1.07; it runs N-S, the customer's face west,
    # his side east): the lottery case at its north end, the impulse rack on
    # the customer face, the tip jar by the register, his phone and his vape
    cx, cy = CTR_X, CTR_Y
    top = CTR_TOP
    make_box("Lottery_Case", (cx - 0.20, 3.45, top + 0.18), (0.24, 0.56, 0.36), (0.80, 0.86, 0.90, 1.0))
    for k in range(6):
        make_box(f"Lottery_Case_Roll_{k}", (cx - 0.32, 3.24 + k * 0.085, top + 0.18), (0.004, 0.07, 0.30),
                 BRAND_TINTS[(k * 3) % len(BRAND_TINTS)])
    make_box("Impulse_Rack", (cx - 0.33, cy, 0.60), (0.06, 1.10, 0.70), COL_METAL_BLACK)
    for r in range(3):
        for k in range(8):
            make_box(f"Impulse_Rack_Gum_{r}_{k}", (cx - 0.366, cy - 0.48 + k * 0.135, 0.38 + r * 0.22), (0.012, 0.11, 0.16),
                     BRAND_TINTS[(r * 5 + k) % len(BRAND_TINTS)])
    from _props.objects import make_smartphone
    make_smartphone("Skip_Phone", cx + 0.22, 1.85, (top + 0.004) - 0.004, state="lock", along="X", w=0.075, l=0.150)   # (pass 456) a phone, not a dark slab
    make_cyl("Skip_Vape", (cx + 0.20, 2.02, top + 0.009), 0.009, 0.11, (0.22, 0.24, 0.30, 1.0), axis='Y', segments=6)
    make_cyl("Skip_Vape_Tip", (cx + 0.20, 2.08, top + 0.009), 0.006, 0.02, (0.70, 0.72, 0.74, 1.0), axis='Y', segments=6)
    make_cyl("Tip_Jar", (cx - 0.18, 1.80, top + 0.08), 0.06, 0.16, (0.80, 0.86, 0.90, 1.0), segments=10)
    make_box("Tip_Jar_Label", (cx - 0.241, 1.80, top + 0.08), (0.002, 0.06, 0.04), (0.94, 0.92, 0.86, 1.0))

    # the cigarette wall as PACKS, by brand, behind Skip on the east wall
    cig_x, cig_y = 5.79, CTR_Y
    brands = ((0.96, 0.96, 0.94, 1.0), (0.82, 0.16, 0.14, 1.0), (0.86, 0.72, 0.36, 1.0), (0.22, 0.52, 0.32, 1.0),
              (0.16, 0.30, 0.62, 1.0), (0.12, 0.12, 0.14, 1.0))
    for sh in range(3):
        shz = 1.40 + sh * 0.42
        for k in range(26):
            py = cig_y - 1.50 + k * 0.12
            col = brands[(k // 4 + sh) % len(brands)]
            for r in range(2):
                make_box(f"CigShelf_{sh}_Pack_{k}_{r}", (cig_x - 0.05, py + r * 0.055, shz + 0.055), (0.025, 0.05, 0.09), col)
            make_box(f"CigShelf_{sh}_Pack_{k}_Cap", (cig_x - 0.0635, py + 0.0275, shz + 0.085), (0.002, 0.105, 0.03),
                     (0.94, 0.94, 0.92, 1.0) if col != (0.96, 0.96, 0.94, 1.0) else (0.82, 0.16, 0.14, 1.0))
    make_box("CigShelf_Header", (cig_x + 0.10, cig_y, 2.72), (0.02, 3.20, 0.18), COL_WALL_NEXCORP)

    # where the cigarettes stood (the north wall, between the locker room and
    # the office): a pair of reach-in drink coolers, as the back of a gas
    # station is — water, soda and energy drinks behind glass
    from _props.structure import make_case_shell
    for u, ux in enumerate((0.05, 1.10)):
        uy = 8.50
        make_case_shell(f"DrinkCooler_{u}_Body", (ux, uy, 1.15), (1.00, 0.80, 2.30), (0.42, 0.42, 0.46, 1.0), open_face='-Y')
        make_box(f"DrinkCooler_{u}_Glint", (ux - 0.26, uy - 0.385, 1.15), (0.03, 0.004, 2.26), (0.86, 0.90, 0.92, 1.0))
        make_box(f"DrinkCooler_{u}_Header", (ux, uy - 0.40, 2.24), (0.98, 0.004, 0.10), COL_WALL_NEXCORP)
        for sh in range(4):
            shz = 0.30 + sh * 0.48
            make_box(f"DrinkCooler_{u}_Shelf_{sh}", (ux, uy + 0.005, shz), (0.96, 0.75, 0.02), COL_METAL_STEEL)
            for b in range(5):
                bx = ux - 0.36 + b * 0.18
                tint = BRAND_TINTS[(u * 11 + sh * 5 + b) % len(BRAND_TINTS)]
                tall = 0.24 if (sh + b) % 3 else 0.16          # a bottle or a can
                make_cyl(f"DrinkCooler_{u}_Drink_{sh}_{b}", (bx, uy - 0.20, shz + 0.01 + tall / 2.0), 0.034, tall, tint, segments=8)
                make_cyl(f"DrinkCooler_{u}_Drink_{sh}_{b}_Cap", (bx, uy - 0.20, shz + 0.01 + tall + 0.008), 0.016, 0.016,
                         (0.94, 0.94, 0.92, 1.0), segments=6)

    # a roller grill by the coffee: eight rollers, five dogs
    gx, gy = -5.0, 4.55
    make_box("Roller_Grill_Base", (gx, gy, 0.94), (0.46, 0.40, 0.12), COL_METAL_STEEL)
    for k in range(8):
        make_cyl(f"Roller_Grill_Roller_{k}", (gx, gy - 0.16 + k * 0.045, 1.012), 0.014, 0.40, (0.78, 0.78, 0.76, 1.0),
                 axis='X', segments=6)
    for k in (1, 2, 4, 5, 7):
        make_cyl(f"Roller_Grill_Dog_{k}", (gx, gy - 0.16 + k * 0.045, 1.036), 0.012, 0.16, (0.70, 0.30, 0.20, 1.0),
                 axis='X', segments=6)
    make_box("Roller_Grill_Sneeze_Guard", (gx, gy, 1.16), (0.46, 0.40, 0.006), (0.80, 0.86, 0.90, 0.6))
    for e in (-1, 1):
        make_box(f"Roller_Grill_Sneeze_Guard_Post_{e:+d}", (gx + e * 0.22, gy + 0.18, 1.08), (0.015, 0.015, 0.16), COL_METAL_STEEL)


def build_skips_side_2026_10():
    """Skip's side of the counter and the east wall (2026-10-06: the
    preset looks over his shoulder and saw a bare black slab and a
    blank wall). Under the counter: open shelves with the bag rolls, the
    drop safe, the receipt rolls, his little cooler, the trash can; the
    fatigue mat he stands on. The east wall: the ice merchandiser, the
    ATM, the hiring poster."""
    back = CTR_BACK                             # the counter body's east face (pass 856: it runs N-S now)
    # on the floor against the body's back face (it is a solid box): the
    # case of bags at the window end, the drop safe with the receipt rolls on
    # it at the north end (Skip's way out of his aisle passes it: 0.92 m)
    make_box("Counter_Back_Bags_Case", (back + 0.10, 0.58, 0.065), (0.20, 0.50, 0.13), (0.94, 0.94, 0.92, 1.0))
    make_box("Counter_Back_Bags_Case_Logo", (back + 0.201, 0.58, 0.065), (0.003, 0.20, 0.08), COL_WALL_NEXCORP)
    make_box("Counter_Back_Safe", (back + 0.14, 3.58, 0.21), (0.28, 0.46, 0.42), (0.20, 0.20, 0.22, 1.0))
    make_cyl("Counter_Back_Safe_Dial", (back + 0.285, 3.58, 0.26), 0.035, 0.012, (0.70, 0.70, 0.68, 1.0), axis='X', segments=10)
    make_box("Counter_Back_Safe_Slot", (back + 0.282, 3.58, 0.38), (0.004, 0.24, 0.02), (0.08, 0.08, 0.09, 1.0))
    for k in range(4):
        make_cyl(f"Counter_Back_Safe_Receipt_Roll_{k}", (back + 0.14, 3.45 + k * 0.09, 0.46), 0.04, 0.08, (0.96, 0.96, 0.94, 1.0),
                 axis='X', segments=10)
    # his cooler against the east wall at the window end, the trash in the corner
    make_box("Skip_Cooler", (5.74, 1.00, 0.20), (0.32, 0.46, 0.40), (0.86, 0.22, 0.18, 1.0))
    make_box("Skip_Cooler_Lid", (5.74, 1.00, 0.415), (0.34, 0.48, 0.03), (0.94, 0.94, 0.92, 1.0))
    make_cyl("Skip_Cooler_Energy_Can", (5.74, 0.93, 0.49), 0.03, 0.12, (0.16, 0.16, 0.18, 1.0), segments=8)
    make_box("Skip_Fatigue_Mat", (back + 0.47, 2.10, 0.008), (0.70, 2.30, 0.016), (0.12, 0.12, 0.13, 1.0))
    make_cyl("Counter_Back_Trash", (5.66, 0.45, 0.28), 0.17, 0.56, (0.26, 0.28, 0.30, 1.0), segments=12)
    make_cyl("Counter_Back_Trash_Liner", (5.66, 0.45, 0.565), 0.175, 0.03, (0.10, 0.10, 0.10, 1.0), segments=12)
    # the east wall: the ice merchandiser by the door, the ATM, the poster
    # the ice merchandiser stands OUTSIDE by the door, as gas stations keep
    # it (2026-10-07: inside it left 0.38 m to the counter and 0.90 m to
    # the ATM); seen through the east picture window
    ix, iy = 2.45, -0.62
    make_box("Ice_Merchandiser", (ix, iy, 0.95), (1.30, 0.76, 1.90), (0.96, 0.96, 0.96, 1.0))
    make_box("Ice_Merchandiser_Band", (ix, iy - 0.381, 1.62), (1.30, 0.004, 0.34), (0.16, 0.40, 0.72, 1.0))
    make_box("Ice_Merchandiser_Lettering", (ix, iy - 0.384, 1.62), (0.70, 0.002, 0.20), (0.96, 0.96, 0.96, 1.0))
    for k in range(2):
        make_box(f"Ice_Merchandiser_Door_{k}", (ix - 0.32 + k * 0.64, iy - 0.381, 0.80), (0.60, 0.004, 1.10), (0.84, 0.88, 0.92, 1.0))
        make_box(f"Ice_Merchandiser_Handle_{k}", (ix - 0.08 + k * 0.16, iy - 0.40, 0.95), (0.03, 0.03, 0.30), COL_METAL_STEEL)
    # (pass 856) the ATM up the wall against the office, clear of Skip's way
    # out of his aisle; the hiring poster beside the counter's north end
    make_box("ATM_Body", (5.66, 5.62, 0.80), (0.48, 0.60, 1.60), (0.30, 0.32, 0.36, 1.0))
    make_box("ATM_Screen", (5.418, 5.62, 1.30), (0.004, 0.34, 0.24), (0.36, 0.56, 0.78, 1.0))
    make_box("ATM_Keypad", (5.38, 5.62, 1.05), (0.08, 0.30, 0.03), (0.60, 0.60, 0.62, 1.0))
    make_box("ATM_Topper", (5.66, 5.62, 1.70), (0.48, 0.60, 0.20), COL_WALL_NEXCORP)
    make_box("Hiring_Poster", (5.895, 4.45, 1.55), (0.006, 0.46, 0.62), (0.96, 0.92, 0.36, 1.0))
    make_box("Hiring_Poster_Header", (5.891, 4.45, 1.78), (0.002, 0.40, 0.10), COL_WALL_NEXCORP)


# ════════════════════════════════════════════════════════════════
# EXTERIOR HINT — pump canopy + 2 pumps visible through south window
# ════════════════════════════════════════════════════════════════
def build_pump_canopy():
    """THE FORECOURT (pass 493). "It has eight pumps and a car wash in the
    rear — the full automated tunnel kind" (vol6 ch1 n3), and the pickup
    "pulls around to the lot behind the car wash, which is technically for
    employee parking and which is not visible from the street or from the
    counter window" (n10). The canopy held two pumps and there was no car
    wash. Now: a canopy across the store's front, 21 x 8.8 m, its band in
    NexCorp blue, light panels under it, four concrete islands each with two
    dispensers (eight pumps) and a post at each end — the thermometer on the
    post nearest the door; and east of the forecourt the car wash, a 15 m
    tunnel running east-west with its entry arch, pay kiosk, brushes and
    dryer, its north wall the screen in front of the back pad where the
    pickup parks."""
    cy = -6.0                                   # the canopy's middle (y -1.6 .. -10.4)
    cx = -6.5                                   # x -17 .. 4: clear of the ice merchandiser's doors by the store door
    steel = (0.62, 0.62, 0.60, 1.0)
    make_box("Canopy_Roof", (cx, cy, 4.50), (21.0, 8.8, 0.30), (0.42, 0.44, 0.48, 1.0))
    make_box("Canopy_Band", (cx, cy - 4.45, 4.30), (21.2, 0.10, 0.40), COL_WALL_NEXCORP)
    make_box("Canopy_Band_N", (cx, cy + 4.45, 4.30), (21.2, 0.10, 0.40), COL_WALL_NEXCORP)
    for nm, bx in (("W", cx - 10.55), ("E", cx + 10.55)):
        make_box(f"Canopy_Band_{nm}", (bx, cy, 4.30), (0.10, 8.8, 0.40), COL_WALL_NEXCORP)
    xs = (-14.0, -9.0, -4.0, 1.0)               # the four islands
    for i, x in enumerate(xs):
        make_box(f"Island_{i}", (x, cy, 0.08), (1.10, 8.40, 0.16), (0.66, 0.66, 0.64, 1.0))
        for k, sy in enumerate((cy + 4.0, cy - 4.0)):
            make_cyl(f"Canopy_Post_{i}_{k}", (x, sy, 2.28), 0.20, 4.24, steel)
        for pj, py in enumerate((cy + 1.5, cy - 1.5)):
            n = f"Pump_{i}_{pj}"
            make_box(f"{n}_Body", (x, py, 0.16 + 0.95), (0.50, 1.00, 1.90), (0.32, 0.34, 0.38, 1.0))
            make_box(f"{n}_Topper", (x, py, 0.16 + 2.00), (0.54, 1.04, 0.20), COL_WALL_NEXCORP)
            for sd in (-1, 1):
                make_box(f"{n}_Display_{'W' if sd < 0 else 'E'}", (x + sd * 0.256, py + 0.18, 0.16 + 1.40), (0.012, 0.42, 0.28), (0.42, 0.62, 0.88, 1.0))
                make_box(f"{n}_Nozzle_{'W' if sd < 0 else 'E'}", (x + sd * 0.27, py - 0.28, 0.16 + 0.85), (0.04, 0.14, 0.20), COL_METAL_BLACK)
        for lj, ly in enumerate((cy + 1.5, cy - 1.5)):
            make_box(f"Canopy_Light_{i}_{lj}", (x, ly, 4.335), (0.70, 1.40, 0.03), (0.98, 0.96, 0.90, 1.0))
    make_box("Island_1_Bin", (xs[1], cy - 3.0, 0.16 + 0.40), (0.42, 0.42, 0.80), (0.20, 0.24, 0.30, 1.0))
    make_cyl("Island_1_Squeegee_Bucket", (xs[1], cy + 3.0, 0.16 + 0.30), 0.16, 0.60, (0.26, 0.40, 0.58, 1.0), segments=10)
    # Asphalt slab visible through window (the lot in front, under the canopy)
    make_box("Lot_Asphalt", (-5.75, -4.0, -0.05), (22.5, 5.0, 0.10), (0.20, 0.20, 0.22, 1.0))
    build_car_wash_2026_12()
    build_street_2026_10()


def build_car_wash_2026_12():
    """The car wash in the rear (pass 493): the automated tunnel, 15 m east-
    west, between the forecourt and the back pad (its north wall hides the
    pad from the street and the counter window)."""
    wx0, wx1, wy0, wy1, wh = 6.5, 21.5, -6.4, -2.2, 4.0
    mx, my, ln, dp = (wx0 + wx1) / 2.0, (wy0 + wy1) / 2.0, wx1 - wx0, wy1 - wy0
    wall = (0.88, 0.88, 0.86, 1.0)
    make_box("CarWash_Floor", (mx, my, -0.03), (ln, dp, 0.06), (0.36, 0.36, 0.38, 1.0))
    for nm, y in (("S", wy0 + 0.10), ("N", wy1 - 0.10)):
        make_box(f"CarWash_Wall_{nm}", (mx, y, wh / 2.0), (ln, 0.20, wh), wall)
        make_box(f"CarWash_Wall_{nm}_Band", (mx, y + (-0.11 if nm == "S" else 0.11), wh - 0.35), (ln, 0.02, 0.50), COL_WALL_NEXCORP)
    make_box("CarWash_Roof", (mx, my, wh + 0.10), (ln + 0.4, dp + 0.4, 0.20), (0.50, 0.52, 0.56, 1.0))
    # the entry arch at the west end: the sign band, the opening
    make_box("CarWash_Entry_Sign", (wx0 - 0.06, my, wh - 0.30), (0.12, dp, 0.60), COL_WALL_NEXCORP)
    make_box("CarWash_Entry_Sign_Text", (wx0 - 0.125, my, wh - 0.30), (0.01, dp * 0.6, 0.24), (0.94, 0.94, 0.92, 1.0))
    make_box("CarWash_Exit_Sign", (wx1 + 0.06, my, wh - 0.30), (0.12, dp, 0.60), COL_WALL_NEXCORP)
    # the pay kiosk at the entry
    make_box("CarWash_Kiosk_Post", (wx0 - 1.2, wy0 + 0.6, 0.60), (0.30, 0.30, 1.20), (0.40, 0.42, 0.46, 1.0))
    make_box("CarWash_Kiosk_Head", (wx0 - 1.2, wy0 + 0.6, 1.45), (0.50, 0.40, 0.60), COL_WALL_NEXCORP)
    make_box("CarWash_Kiosk_Screen", (wx0 - 1.2 + 0.26, wy0 + 0.6, 1.50), (0.01, 0.30, 0.22), (0.42, 0.62, 0.88, 1.0))
    # inside: the guide rail, two pairs of upright brushes, the top brush, the dryer arch
    make_box("CarWash_Guide_Rail", (mx, my - 0.70, 0.08), (ln - 1.0, 0.12, 0.16), (0.70, 0.70, 0.72, 1.0))
    for bi, bx in enumerate((wx0 + 3.5, wx0 + 6.5)):
        for sd, by in (("S", wy0 + 0.75), ("N", wy1 - 0.75)):
            make_cyl(f"CarWash_Brush_{bi}_{sd}", (bx, by, 1.45), 0.42, 2.50, ((0.22, 0.40, 0.78, 1.0) if bi == 0 else (0.80, 0.24, 0.22, 1.0)), segments=12)
            make_cyl(f"CarWash_Brush_{bi}_{sd}_Axle", (bx, by, 3.35), 0.06, 1.30, (0.60, 0.60, 0.62, 1.0), segments=6)   # up to the roof
    make_cyl("CarWash_Top_Brush", (wx0 + 9.5, my, 2.40), 0.40, dp - 1.0, (0.24, 0.56, 0.40, 1.0), axis='Y', segments=12)
    make_cyl("CarWash_Top_Brush_Axle", (wx0 + 9.5, my, 2.40), 0.06, dp - 0.4, (0.60, 0.60, 0.62, 1.0), axis='Y', segments=6)
    for k, (fy, fz, fw, fh) in enumerate(((wy0 + 0.35, 1.8, 0.30, 3.2), (wy1 - 0.35, 1.8, 0.30, 3.2))):
        make_box(f"CarWash_Dryer_Leg_{k}", (wx0 + 12.5, fy, fz), (0.40, fw, fh), (0.70, 0.70, 0.72, 1.0))
    make_box("CarWash_Dryer_Head", (wx0 + 12.5, my, 3.55), (0.60, dp - 0.4, 0.40), (0.70, 0.70, 0.72, 1.0))
    # the lot's east edge (the forecourt frame looked past the wash onto an
    # empty plain): a chain-link fence, a tire-and-lube shop on the next
    # parcel with its roll-up doors, a row of live oaks behind
    make_box("East_Lot_Ground", (32.0, -2.0, -0.05), (20.0, 26.0, 0.10), (0.30, 0.30, 0.31, 1.0))
    make_box("East_Fence", (22.6, -2.0, 0.90), (0.04, 22.0, 1.80), (0.62, 0.64, 0.66, 1.0))
    for k in range(12):
        make_cyl(f"East_Fence_Post_{k}", (22.6, -12.5 + k * 1.9, 0.95), 0.03, 1.90, (0.56, 0.58, 0.60, 1.0), segments=6)
    make_box("Lube_Shop", (33.0, 2.0, 2.6), (16.0, 10.0, 5.2), (0.84, 0.80, 0.70, 1.0))
    make_box("Lube_Shop_Fascia", (33.0, -3.05, 4.6), (16.2, 0.12, 0.9), (0.70, 0.16, 0.12, 1.0))
    for k in range(3):
        make_box(f"Lube_Shop_Door_{k}", (27.5 + k * 5.0, -3.04, 1.6), (3.6, 0.06, 3.2), (0.66, 0.68, 0.70, 1.0))
        for r in range(6):
            make_box(f"Lube_Shop_Door_{k}_Rib_{r}", (27.5 + k * 5.0, -3.075, 0.3 + r * 0.55), (3.6, 0.01, 0.04), (0.52, 0.54, 0.56, 1.0))
    from _props.trees import make_broadleaf
    for k in range(6):
        make_broadleaf(f"East_Oak_{k}", 24.0 + k * 4.5, 11.5 + (k % 2) * 1.5, 8.5, (0.30, 0.42, 0.24, 1.0), (0.36, 0.28, 0.20, 1.0), crown=0.42)


def build_street_2026_10():
    """What the south glass looks at (2026-10-06): the lot running out
    to Gallatin, the curb and the sidewalk, four lanes, the median with
    its palms, and across the intersection the Kwik Stop's red front —
    "Sam ... has been parked in the Kwik Stop lot for eleven minutes,
    watching the Gas & Go through her windshield"."""
    asphalt, line = (0.24, 0.24, 0.26, 1.0), (0.92, 0.90, 0.80, 1.0)
    make_box("Lot_Apron", (0.0, -10.0, -0.05), (34.0, 7.0, 0.10), asphalt)
    # (pass 493) the parking-stall stripes lay where the pump islands stand now
    # (pass 421) the lot's two driveways onto Gallatin: the curb and the walk
    # ran unbroken along the lot's whole front, so nothing could drive in
    # (the van's hand-off in this lot) — cut down to a 2 cm lip, a metre of
    # slope each side
    from _props.streets import make_cut_curb
    lot_ways = [(-16.0, -10.0), (8.0, 14.0)]
    make_cut_curb("Lot_Curb", -17.0, 17.0, -13.75, -13.45, -0.05, 0.17, lot_ways, lip=0.02, wing=1.0, color=(0.70, 0.70, 0.68, 1.0))
    make_cut_curb("Lot_Sidewalk", -17.0, 17.0, -15.5, -13.7, 0.0, 0.10, lot_ways, lip=0.02, wing=1.0, color=(0.74, 0.72, 0.68, 1.0))
    make_box("Gallatin_Road", (0.0, -22.0, -0.05), (80.0, 13.0, 0.10), asphalt)
    for k in range(10):
        make_box(f"Gallatin_Road_Dash_{k}", (-36.0 + k * 8.0, -18.8, 0.002), (3.0, 0.12, 0.004), line)
        make_box(f"Gallatin_Road_Dash_B_{k}", (-36.0 + k * 8.0, -25.2, 0.002), (3.0, 0.12, 0.004), line)
    make_box("Gallatin_Median", (0.0, -22.0, 0.10), (80.0, 2.2, 0.20), (0.40, 0.50, 0.28, 1.0))
    for k in range(6):
        px = -25.0 + k * 10.0
        make_cyl(f"Gallatin_Median_Palm_{k}_Trunk", (px, -22.0, 3.6), 0.20, 7.0, (0.52, 0.44, 0.36, 1.0), segments=8)
        for f in range(8):
            ang = f * math.pi / 4.0
            make_box(f"Gallatin_Median_Palm_{k}_Frond_{f}", (px + 0.9 * math.cos(ang), -22.0 + 0.9 * math.sin(ang), 7.2 - 0.2 * (f % 2)),
                     (1.6 if f % 2 == 0 else 0.6, 0.6 if f % 2 == 0 else 1.6, 0.05), (0.30, 0.46, 0.28, 1.0))
    # … and the Kwik Stop's two, across the road (Sam parks in that lot)
    make_cut_curb("Gallatin_Far_Sidewalk", -40.0, 40.0, -30.7, -28.5, 0.0, 0.10, [(-7.0, -1.0), (13.0, 19.0)],
                  lip=0.02, wing=1.0, color=(0.74, 0.72, 0.68, 1.0))
    # the Kwik Stop across the intersection: its lot, its red front, its canopy
    make_box("KwikStop_Lot", (6.0, -38.0, -0.05), (30.0, 14.0, 0.10), asphalt)
    make_box("KwikStop_Front_Wall", (6.0, -46.0, 2.0), (18.0, 0.4, 4.1), (0.90, 0.88, 0.84, 1.0))
    make_box("KwikStop_Front_Band", (6.0, -45.75, 3.55), (18.0, 0.1, 0.70), (0.78, 0.14, 0.12, 1.0))
    make_box("KwikStop_Front_Glass", (6.0, -45.79, 1.35), (12.0, 0.04, 1.90), (0.26, 0.32, 0.36, 1.0))
    make_box("KwikStop_Canopy_Roof", (6.0, -38.0, 4.6), (12.0, 6.0, 0.4), (0.92, 0.90, 0.86, 1.0))
    make_box("KwikStop_Canopy_Band", (6.0, -35.0, 4.4), (12.2, 0.12, 0.45), (0.78, 0.14, 0.12, 1.0))
    for sx in (1.0, 11.0):
        make_cyl(f"KwikStop_Canopy_Post_{sx:.0f}", (sx, -38.0, 2.2), 0.18, 4.4, (0.78, 0.78, 0.76, 1.0), segments=8)
    make_box("KwikStop_Sign_Pole", (-7.0, -33.0, 3.5), (0.3, 0.3, 7.0), (0.50, 0.50, 0.50, 1.0))
    make_box("KwikStop_Sign", (-7.0, -33.0, 6.6), (2.4, 0.3, 1.4), (0.78, 0.14, 0.12, 1.0))
    # Sam's Corolla in the Kwik Stop lot, nose to the street
    make_box("Corolla_Body", (-1.0, -36.0, 0.62), (1.76, 4.40, 0.70), (0.62, 0.64, 0.66, 1.0))
    make_box("Corolla_Cabin", (-1.0, -36.2, 1.20), (1.60, 2.20, 0.50), (0.24, 0.28, 0.30, 1.0))
    for k, (wx, wy) in enumerate(((-1.85, -34.6), (-0.15, -34.6), (-1.85, -37.4), (-0.15, -37.4))):
        make_cyl(f"Corolla_Wheel_{k}", (wx, wy, 0.32), 0.32, 0.22, (0.14, 0.14, 0.15, 1.0), axis='X', segments=10)
    # the houses past it, the sky line
    for k in range(5):
        make_box(f"Far_House_{k}", (-24.0 + k * 12.0, -60.0, 2.4), (9.0, 7.0, 4.8), (0.92, 0.88, 0.80, 1.0))
        make_box(f"Far_House_{k}_Roof", (-24.0 + k * 12.0, -60.0, 5.2), (9.6, 7.6, 0.8), (0.64, 0.34, 0.24, 1.0))
    for k in range(3):
        make_cyl(f"Street_Light_{k}_Pole", (-12.0 + k * 14.0, -15.2, 4.0), 0.10, 8.0, (0.50, 0.50, 0.52, 1.0), segments=6)
        make_box(f"Street_Light_{k}_Arm", (-12.0 + k * 14.0, -16.2, 7.9), (0.12, 2.0, 0.12), (0.50, 0.50, 0.52, 1.0))
        make_box(f"Street_Light_{k}_Head", (-12.0 + k * 14.0, -17.1, 7.8), (0.30, 0.60, 0.15), (0.40, 0.40, 0.42, 1.0))


# ════════════════════════════════════════════════════════════════
# EXPORT
# ════════════════════════════════════════════════════════════════
def export_glb():
    out_dir = os.path.normpath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), OUTPUT_DIR))
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, OUTPUT_NAME)
    print(f"\n[build_nexcorp_gas_go] exporting to {out_path}")
    # (pass 379) every closed shell wound inward is turned outward at this
    # last step: wheels, ferns, roofs, berms (see turn_closed_meshes_outward)
    from _props.geometry import turn_closed_meshes_outward
    turn_closed_meshes_outward()
    try:    # one mesh per stocked fixture (2026-10-07, _props.geometry.join_stock)
        from _props.geometry import join_stock
        join_stock()
    except Exception as _e:
        print("[join_stock] skipped:", _e)
    bpy.ops.object.select_all(action='SELECT')
    base = {'filepath': out_path, 'export_format': 'GLB',
            'use_selection': False, 'export_apply': True,
            'export_lights': False, 'export_cameras': False}
    rna = bpy.ops.export_scene.gltf.get_rna_type()
    legacy = {}
    if 'export_colors' in rna.properties: legacy['export_colors'] = True
    # vertex colours on EVERY exporter version (2026-09-24: newer glTF
    # exporters dropped `export_colors`; their default exports colours only
    # for meshes whose material reads them, and ours have no material —
    # the 09-24 sheet rendered 30 rebuilt rooms white). Mirrors
    # _props.geometry.gltf_color_kwargs.
    try:
        if 'ACTIVE' in [e.identifier for e in rna.properties['export_vertex_color'].enum_items]:
            legacy['export_vertex_color'] = 'ACTIVE'
    except Exception:
        pass
    if 'export_active_vertex_color_when_no_material' in rna.properties:
        legacy['export_active_vertex_color_when_no_material'] = True
    if 'export_normals' in rna.properties: legacy['export_normals'] = True
    try:
        bpy.ops.export_scene.gltf(**base, **legacy)
        try:   # COLOR_0 read-back + correction (2026-09-24 · the washed-white rooms)
            import sys as _s, os as _o
            _d = _o.path.dirname(_o.path.abspath(__file__))
            for _c in (_d, _o.path.dirname(_d)):
                if _o.path.isdir(_o.path.join(_c, "_props")) and _c not in _s.path:
                    _s.path.insert(0, _c)
            from _props.glb_colorfix import postfix as _colorfix
            _colorfix(base["filepath"], bpy)
        except Exception as _e:
            print("[glb_colorfix] skipped:", _e)
    except Exception as e:
        print(f"[build_nexcorp_gas_go] ✗ EXPORT FAILED: {e}")
        raise
    if os.path.exists(out_path):
        print(f"[build_nexcorp_gas_go] ✓ wrote {out_path} ({os.path.getsize(out_path)} bytes)")


def build_hero_props_2026_09():
    """HERO PROPS FOR THE BLIND CUES (shot_marker_audit, 2026-09-01).

    Five distinct cues; the phone cue aims at the existing
    Office_Phone (Skip's dispatch line). Built:

    - THE BLACK PICKUP ("a black pickup truck with Louisiana
      plates ... pulls around to the lot behind the car wash,
      which is ... not visible from the street or from the
      counter window"): on a back-lot pad north-east of the
      building — body, cab, tailgate, Louisiana plate, four
      wheels.
    - THE ENVELOPE ("a small manila envelope ... not sealed"):
      flat in the pickup's bed — the hand-off's residue.
    - THE THERMOMETER (stuck at 97 for three summers): a round
      dial + needle on the nearest canopy post.
    - THE FOLDER ("a folder on his workstation labeled
      PENDING — R"): manila folder + tab on the office desk.
    """
    black = (0.10, 0.10, 0.11, 1.0)
    manila = (0.82, 0.72, 0.50, 1.0)
    # ── THE BLACK PICKUP · back lot, NE of the building ──
    # (pass 372) the pad runs east under the van's space; the pickup is the
    # shared pickup in black (it was three boxes and four cylinders), nose
    # north, its tail and the Louisiana plate to the lot.
    make_box("Backlot_Pad", (9.5, 1.5, -0.03), (6.4, 7.0, 0.05),
             (0.40, 0.40, 0.41, 1.0))
    from _props.vehicles import make_car
    make_car("Pickup", 8.6, 1.6, 5.2, black, pickup=True, along="Y")
    make_box("Pickup_Plate_Louisiana", (8.6, -0.906, 0.62), (0.30, 0.008, 0.15),
             (0.86, 0.84, 0.76, 1.0))
    # ── THE ENVELOPE · flat in the bed ──
    # (pass 436) ON the bed floor (the kit pickup's deck, z0 + 1.04): at 1.0075 it lay
    # 3 cm inside the body, its picture with it (hero_art_placement COVERED 100 %)
    make_box("Pickup_Bed_Manila_Envelope", (8.6, 0.10, 1.0415), (0.24, 0.16, 0.003), manila)
    build_handoff_2026_11()
    # ── THE THERMOMETER · on the SW canopy post ──
    # (pass 493) the canopy's posts moved with its islands: the one nearest
    # the door is at x -4.0 now (it was -3.5)
    make_cyl("Lot_Thermometer", (-4.0, -1.78, 1.70), 0.09, 0.030,
             (0.92, 0.90, 0.85, 1.0), axis='Y', segments=10)
    make_box("Thermometer_Needle_97", (-4.03, -1.760, 1.72), (0.050, 0.006, 0.008),
             (0.80, 0.22, 0.18, 1.0))
    # ── THE FOLDER · PENDING — R, on the office desk (top 0.76) ──
    make_box("Pending_Folder", (4.05, 8.30, 0.766), (0.24, 0.32, 0.010), manila)   # ON the desk (2026-09-22: 0.6 m south of it)
    make_box("Pending_Folder_Tab", (3.92, 8.49, 0.7725), (0.060, 0.090, 0.003),
             (0.76, 0.64, 0.42, 1.0))


def build_handoff_2026_11():
    """THE HAND-OFF (pass 372, vol 6 ch1). "At 15:11, a white NexCorp
    Residential Solutions van enters the lot and parks next to the Louisiana
    pickup. Two men get out. They are wearing navy polo shirts with the
    NexCorp logo on the chest, khaki pants, work boots ... One of them taps
    twice on the driver's window." The chapter's event had no picture: the
    lot held the pickup alone from 15:04 to the end. The van and the two men
    exist in the view `nexcorp_gas_go_handoff` only (15:11 to 15:14); every
    part is suffixed, so the lot is the pickup's before and after.
    NEXT: the van's sliding door and roof rack; the men's logo patches; the
    car wash tunnel the lot is "behind" (the pad stands in open ground)."""
    HO = "__nexcorp_gas_go_handoff"
    white, navy, dark = (0.92, 0.92, 0.90, 1.0), (0.14, 0.20, 0.42, 1.0), (0.10, 0.11, 0.13, 1.0)
    vx, vy = 11.4, 1.5            # east of the pickup, nose north, a man's width between them
    make_box("NexVan_Cargo" + HO, (vx, vy - 0.70, 1.235), (1.95, 3.80, 1.63), white)
    make_box("NexVan_Cab" + HO, (vx, vy + 1.55, 1.16), (1.95, 0.70, 1.48), white)
    make_box("NexVan_Hood" + HO, (vx, vy + 2.25, 0.80), (1.90, 0.70, 0.76), white)
    make_box("NexVan_Windshield" + HO, (vx, vy + 1.905, 1.52), (1.70, 0.012, 0.60), dark)
    make_box("NexVan_Bumper" + HO, (vx, vy + 2.62, 0.52), (1.90, 0.08, 0.18), (0.30, 0.30, 0.32, 1.0))
    make_box("NexVan_Rear_Seam" + HO, (vx, vy - 2.606, 1.235), (0.02, 0.012, 1.50), (0.50, 0.50, 0.50, 1.0))
    for s, nm in ((-1, "W"), (1, "E")):
        make_box(f"NexVan_Cab_Glass_{nm}" + HO, (vx + s * 0.981, vy + 1.55, 1.50), (0.012, 0.52, 0.50), dark)
        make_box(f"NexVan_Band_{nm}" + HO, (vx + s * 0.981, vy - 0.70, 1.35), (0.012, 3.20, 0.30), navy)
        make_box(f"NexVan_Band_Mark_{nm}" + HO, (vx + s * 0.988, vy + 0.40, 1.35), (0.004, 0.36, 0.18), (0.90, 0.92, 0.96, 1.0))
        for k, wy in enumerate((vy + 1.75, vy - 1.75)):
            make_cyl(f"NexVan_Wheel_{nm}_{k}" + HO, (vx + s * 0.87, wy, 0.36), 0.36, 0.24, (0.16, 0.16, 0.17, 1.0), axis='X', segments=12)
    # the two men: one at the pickup driver's window (west), one between the vehicles
    import _props.figures as FIG
    names = [n for n in dir(FIG) if n.startswith("make_") and n not in ("make_standing_figure", "make_seated_figure")]
    orig = {n: getattr(FIG, n) for n in names}

    def suffixed(fn):
        def w(name, *a, **k):
            return fn(str(name) + HO, *a, **k)
        return w
    for n in names:
        setattr(FIG, n, suffixed(orig[n]))
    try:
        khaki = (0.66, 0.58, 0.42, 1.0)
        FIG.make_standing_figure("NexMan_Window", 7.22, 2.55, heading=math.pi / 2.0, coat=navy, pants=khaki, arms="front")
        FIG.make_standing_figure("NexMan_Between", 9.98, 2.10, heading=-math.pi / 2.0, coat=navy, pants=khaki, h=1.80)
    finally:
        for n in names:
            setattr(FIG, n, orig[n])


def main():
    clear_scene()
    build_shell()
    build_counter()
    build_lockers()
    build_office()
    build_floor_props()
    build_merchandise_2026_10()
    build_skips_side_2026_10()
    build_pump_canopy()
    build_hero_props_2026_09()
    export_glb()


if __name__ == "__main__":
    main()
