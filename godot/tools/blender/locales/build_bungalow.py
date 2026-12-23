"""
build_bungalow.py
══════════════════════════════════════════════════════════════════
VOL 5 · CHAPTER 2 · The Priestess · Elicia Duchane's bungalow.

A small one-bedroom Westbrook-side bungalow with a converted
laundry-alcove studio for her show. The 10 named stations from
resources/games/locations/elicia_bungalow.json are built into the
walkable footprint:

  LIVING ROOM        cardboard boxes along the wall, side table
                     with the Whispers script page, warped floor
  THE STUDIO         converted laundry alcove, overhead light,
                     mic boom, Anya's chair
  THE EDITING DESK   laptop, two external drives, headphones, cold
                     coffee
  THE BOOKSHELF      thrift tarot decks, mirror shard, framing
                     books, cookie box
  THE KITCHEN        teacup, basil plant (dying), listing kettle
  THE BEDROOM        unmade bed, dresser with face-down picture,
                     laundry pile
  THE BATHROOM       mirror over sink, medicine cabinet
  THE STORAGE CLOSET five boxes of Pomegranate Hour material
                     (behind the studio)
  THE PORCH          two wicker chairs (one missing left arm),
                     ashtray, unhung wind chime
  THE BACK YARD      dying garden, rosemary bush, basil bed +
                     tomatoes (against canon, second August)

Thresholds:
  FRONT DOOR  south side, screen + storm, sticky latch, WELCOME mat
  BACK GATE   onto the alley, hinges complain
  ROOF        kitchen fire escape ladder up; flat roof, the
              wide-shot vantage on dusk Graustark

COORDINATE FRAME (Blender → Godot):
    +X east   → +X
    +Y north  → -Z
    +Z up     → +Y
1 unit = 1 m. Bungalow footprint is +X ∈ [-5, +5], +Y ∈ [0, +6];
front porch hangs out at Y ∈ [-2.5, 0]; back yard at Y ∈ [+6, +10].

Run:
    blender --background --python build_bungalow.py
    (or ./run_cathedral.sh build_bungalow.py)

Output:
    godot/assets/3d/locales/bungalow.glb

DRAFT N+1 · LIVING ROOM + STUDIO (2026-09-19, lore/_VISUAL_PROGRAM.md
§3 backgrounds pass, the arcana primitive upgrade's fifth room; 2 VN
placements + the Priestess board). Scoped to the two stations the
preset and the cast markers stage. LAYOUT the gates never reported:
two floor lamps shared one set of object names (LR_FloorLamp_*);
the closed laptop and the coffee cup sat INSIDE Anya's CRT case; a
second drive stack hung half off the desk's north edge; a box stack
stood inside the reading chair; both book bundles sat in the floor
lamp's base; Anya's chair faced AWAY from the mic. PRIMITIVES (the
shared _props kit, imported into this vendored builder): the reading
chair as chamfered cushions with rolled arms; the side table from
the kit; both floor lamps as profiles (weighted base, pole, flared
shade); Anya's chair from the kit, facing the mic; the studio can
light, the mic capsule and pop filter, the headphone cups and band,
the coffee cup as profiles; the boom arm a tube. WEAR (the chair you
sat in too long): the seat's dent and the arm's shine, the feet
patch before it, Anya's floor patch, the desk's elbow strip. D3: the
floor lamp's cord to a south-wall outlet, a power strip under the
desk with the reel's cord.
Draft N+2 targets: the kitchen and bedroom stations by the same
method; the porch's wicker as woven lathes; the string lights' cord
as one catenary tube; Deck: the preset + the cast markers' frames.
"""

import bpy
import math
import os
import sys

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

OUTPUT_DIR  = "../../../assets/3d/locales"
OUTPUT_NAME = "bungalow.glb"

# The shared primitive kit (2026-09-19): this builder vendors its own
# make_box/make_cyl for the recorder; the profiles come from _props.
_BT = os.path.normpath(os.path.join(_SCRIPT_DIR, ".."))
if _BT not in sys.path:
    sys.path.insert(0, _BT)
from _props.geometry import make_lathe, make_tube, make_chamfer_box
from _props.objects import make_smartphone
from _props.furniture import make_table, make_chair
from _props.detail import make_floor_stain, make_wall_outlet


# ── Palette ──────────────────────────────────────────────────────
# Westbrook bungalow: warm hardwood, soft creams, pale teals — a
# space made habitable by accumulation, not by design.
COL_FLOOR_WOOD  = (0.46, 0.32, 0.20, 1.0)   # warped hardwood
COL_FLOOR_TILE  = (0.78, 0.72, 0.62, 1.0)   # bathroom + kitchen tile
COL_WALL_CREAM  = (0.92, 0.86, 0.72, 1.0)   # interior walls
COL_WALL_TEAL   = (0.62, 0.74, 0.72, 1.0)   # bedroom accent
COL_WALL_OUTER  = (0.86, 0.74, 0.58, 1.0)   # exterior siding
COL_TRIM_WHITE  = (0.95, 0.92, 0.88, 1.0)
COL_CEILING     = (0.88, 0.84, 0.78, 1.0)
COL_DOOR        = (0.40, 0.28, 0.18, 1.0)
COL_DOORFRAME   = (0.32, 0.22, 0.14, 1.0)
COL_WINDOW_GLASS = (0.58, 0.74, 0.82, 0.85)
COL_WINDOW_FRAME = (0.30, 0.20, 0.12, 1.0)

COL_FABRIC_LINEN  = (0.86, 0.80, 0.66, 1.0)
COL_FABRIC_SHEET  = (0.74, 0.78, 0.84, 1.0)
COL_FABRIC_RUG    = (0.62, 0.42, 0.36, 1.0)
COL_WICKER        = (0.72, 0.58, 0.34, 1.0)

COL_METAL_BRASS = (0.78, 0.62, 0.30, 1.0)
COL_METAL_STEEL = (0.62, 0.66, 0.70, 1.0)
COL_METAL_BLACK = (0.16, 0.14, 0.14, 1.0)

COL_CARDBOARD   = (0.72, 0.58, 0.36, 1.0)
COL_PAPER       = (0.92, 0.88, 0.78, 1.0)
COL_PAPER_DARK  = (0.78, 0.70, 0.54, 1.0)
COL_BOOK_RED    = (0.62, 0.20, 0.18, 1.0)
COL_BOOK_BLUE   = (0.22, 0.32, 0.52, 1.0)
COL_BOOK_GREEN  = (0.26, 0.40, 0.28, 1.0)
COL_BOOK_BLACK  = (0.18, 0.16, 0.18, 1.0)

COL_GREEN_LEAF  = (0.32, 0.52, 0.26, 1.0)
COL_GREEN_DYING = (0.50, 0.46, 0.22, 1.0)   # the basil
COL_GREEN_HERB  = (0.28, 0.40, 0.22, 1.0)   # rosemary
COL_SOIL        = (0.22, 0.16, 0.10, 1.0)
COL_TOMATO      = (0.72, 0.18, 0.16, 1.0)

COL_BRASS_PAINT = (0.62, 0.46, 0.22, 1.0)   # gauntlet floor stencil
COL_NUMERAL     = (0.78, 0.62, 0.30, 1.0)
COL_PLATE       = (0.46, 0.36, 0.20, 1.0)

# Tarot-deck box tints (the bookshelf)
TAROT_TINTS = [
    (0.62, 0.20, 0.36, 1.0),
    (0.22, 0.36, 0.52, 1.0),
    (0.42, 0.32, 0.56, 1.0),
    (0.30, 0.46, 0.36, 1.0),
    (0.78, 0.62, 0.30, 1.0),
]


# ── Geometry helpers (vendored from build_riverfront.py) ──────────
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
    hx, hy, hz = sx/2, sy/2, sz/2
    verts = [
        (cx-hx, cy-hy, cz-hz), (cx+hx, cy-hy, cz-hz),
        (cx+hx, cy+hy, cz-hz), (cx-hx, cy+hy, cz-hz),
        (cx-hx, cy-hy, cz+hz), (cx+hx, cy-hy, cz+hz),
        (cx+hx, cy+hy, cz+hz), (cx-hx, cy+hy, cz+hz),
    ]
    face_defs = [
        ('-Z', (0,3,2,1)), ('+Z', (4,5,6,7)),
        ('-Y', (0,1,5,4)), ('+Y', (2,3,7,6)),
        ('-X', (3,0,4,7)), ('+X', (1,2,6,5)),
    ]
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


def make_cyl(name, center, radius, height, base_color,
             segments=8, axis='Z'):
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
            else:  # 'X'
                verts.append((cx + z_off, cy + a, cz + b))
    faces = []
    for i in range(segments):
        ni = (i + 1) % segments
        faces.append([i, ni, ni + segments, i + segments])
    faces.append(list(reversed(range(segments))))
    faces.append(list(range(segments, segments * 2)))
    return _finalize_mesh(name, verts, faces, base_color)


def make_prism(name, center, size, base_color):
    """Triangular prism (roof peak running along Y)."""
    cx, cy, cz = center
    sx, sy, sz = size
    hx, hy, hz = sx/2, sy/2, sz/2
    verts = [
        (cx-hx, cy-hy, cz-hz), (cx+hx, cy-hy, cz-hz),
        (cx+hx, cy+hy, cz-hz), (cx-hx, cy+hy, cz-hz),
        (cx,    cy-hy, cz+hz), (cx,    cy+hy, cz+hz),
    ]
    faces = [
        [0, 1, 2, 3],          # bottom
        [0, 4, 1],             # south end
        [2, 5, 3],             # north end
        [0, 3, 5, 4],          # west slope
        [1, 4, 5, 2],          # east slope
    ]
    return _finalize_mesh(name, verts, faces, base_color)


# ── Gauntlet station marker ──────────────────────────────────────
def gauntlet_marker(label, cx, cy, w, d, numeral, floor_top=0.015):
    """Paint a brass-stencil rectangle on the floor + a numeral
    plate. Mirrors build_cathedral_interior._zone_marker style so
    the two locations read as the same gauntlet system."""
    # (pass 386) ON the floor that is there: 0.008 is inside the hardwood
    # (its top is 0.015) and 9 cm under the porch deck — every stencil,
    # plate and numeral of the eleven zones was buried.
    Z_PAINT = floor_top + 0.003
    for sgn in (-1, +1):
        make_box(f"{label}_outline_x{sgn:+d}",
                 (cx + sgn * w / 2, cy, Z_PAINT),
                 (0.06, d, 0.005), COL_BRASS_PAINT)
        make_box(f"{label}_outline_y{sgn:+d}",
                 (cx, cy + sgn * d / 2, Z_PAINT),
                 (w, 0.06, 0.005), COL_BRASS_PAINT)
    make_box(f"{label}_plate",
             (cx, cy - d / 2 + 0.18, Z_PAINT + 0.001),
             (0.42, 0.14, 0.004), COL_PLATE)
    make_box(f"{label}_numeral",
             (cx, cy - d / 2 + 0.18, Z_PAINT + 0.0015),
             (0.30, 0.09, 0.002), COL_NUMERAL)


# ════════════════════════════════════════════════════════════════
# BUILDING SHELL
# ════════════════════════════════════════════════════════════════
INTERIOR_X_W = -5.0   # west wall
INTERIOR_X_E =  5.0   # east wall
INTERIOR_Y_S =  0.0   # south (front) wall
INTERIOR_Y_N =  6.0   # north (back) wall
CEIL_Z       =  2.70  # interior ceiling
ROOF_Z       =  3.20  # exterior flat-roof top (accessible)


def _wall_cut(name, axis, fixed, a0, a1, holes, h=2.70, t=0.20):
    """A wall run from a0 to a1 along `axis` (at `fixed` across it), built as
    piers, sills and headers round rectangular holes (u0, u1, z0, z1)."""
    def box(nm, u0, u1, z0, z1):
        if u1 - u0 < 1e-3 or z1 - z0 < 1e-3:
            return
        c = (u0 + u1) / 2.0
        if axis == 'X':
            make_box(nm, (c, fixed, (z0 + z1) / 2.0), (u1 - u0, t, z1 - z0), COL_WALL_OUTER)
        else:
            make_box(nm, (fixed, c, (z0 + z1) / 2.0), (t, u1 - u0, z1 - z0), COL_WALL_OUTER)
    cur = a0
    for i, (u0, u1, z0, z1) in enumerate(sorted(holes)):
        box(f"{name}_Pier_{i}", cur, u0, 0.0, h)
        box(f"{name}_Sill_{i}", u0, u1, 0.0, z0)
        box(f"{name}_Head_{i}", u0, u1, z1, h)
        cur = u1
    box(f"{name}_Pier_{len(holes)}", cur, a1, 0.0, h)


def build_shell():
    """Slab floor + four exterior walls + flat roof. The roof is
    accessible — flat with a low parapet so the ROOF threshold
    station works as a walkable vantage."""
    # Slab — concrete-coloured underbase + hardwood deck on top
    make_box("Slab",
             (0.0, (INTERIOR_Y_S + INTERIOR_Y_N) / 2.0, -0.05),
             (10.4, 6.4, 0.10), (0.42, 0.40, 0.38, 1.0))
    make_box("Floor_Hardwood",
             (0.0, (INTERIOR_Y_S + INTERIOR_Y_N) / 2.0, 0.005),
             (10.0, 6.0, 0.02), COL_FLOOR_WOOD)
    # Plank seams — running east-west, so the warp reads
    for i in range(-2, 3):
        y = (INTERIOR_Y_S + INTERIOR_Y_N) / 2.0 + i * 1.0
        make_box(f"Floor_Seam_{i}",
                 (0.0, y, 0.012), (10.0, 0.01, 0.001),
                 (0.32, 0.22, 0.14, 1.0))

    # Exterior walls — east/west/north/south
    # South wall has front-door opening
    # (2026-10-09) the window walls are CUT: the six windows stood inside
    # solid wall boxes — invisible from inside and out
    # (2026-11-18) the living-room window is cut where the living room is:
    # it stood at x -3.05..-1.95 with the bathroom partition (x -2.5) through
    # its middle, half of it lighting the bath. Now centred on the reading
    # chair that faces it, the wall running on to the door's frame.
    _wall_cut("Wall_S_W", 'X', INTERIOR_Y_S, -5.0, -0.8, [(-2.20, -1.10, 1.00, 2.00)])
    _wall_cut("Wall_S_E", 'X', INTERIOR_Y_S, +1.8, +5.0, [(2.45, 3.55, 1.00, 2.00)])
    make_box("Wall_S_AboveDoor", (0.0, INTERIOR_Y_S, 2.50),
             (1.6, 0.20, 0.40), COL_WALL_OUTER)
    # the front door is 1.6 m with its frame; the opening was 3.6 m —
    # a metre of open air each side (2026-09-24, the user: "doorways ...
    # misaligned"): close it to the frame
    for fs in (1,):   # the west fill is Wall_S_W's last pier now (2026-11-18)
        make_box(f"Wall_S_DoorFill_{fs:+d}", (fs * 1.30, INTERIOR_Y_S, 1.35),
                 (1.00, 0.20, 2.70), COL_WALL_OUTER)
    # North wall has the back-door (kitchen → yard) cutout
    make_box("Wall_N_W", (-3.4, INTERIOR_Y_N, 1.35),
             (3.2, 0.20, 2.70), COL_WALL_OUTER)
    _wall_cut("Wall_N_E", 'X', INTERIOR_Y_N, +1.8, +5.0, [(2.15, 3.45, 1.10, 2.00)])
    make_box("Wall_N_AboveDoor", (0.0, INTERIOR_Y_N, 2.50),
             (1.6, 0.20, 0.40), COL_WALL_OUTER)
    # the back door, likewise (2026-09-24: 3.6 m opening, 1.6 m door)
    for fs in (-1, 1):
        make_box(f"Wall_N_DoorFill_{fs:+d}", (fs * 1.30, INTERIOR_Y_N, 1.35),
                 (1.00, 0.20, 2.70), COL_WALL_OUTER)
    # East/West walls — full height, no cuts
    _wall_cut("Wall_E", 'Y', INTERIOR_X_E, 0.0, 6.0, [(1.35, 2.25, 1.25, 2.05)])
    _wall_cut("Wall_W", 'Y', INTERIOR_X_W, 0.0, 6.0, [(0.75, 1.25, 1.65, 2.05), (3.90, 5.10, 1.10, 2.00)])

    # Front door + back door
    make_box("FrontDoor", (0.0, INTERIOR_Y_S - 0.04, 1.05),
             (1.40, 0.04, 2.10), COL_DOOR)
    make_box("FrontDoor_Frame_T", (0.0, INTERIOR_Y_S, 2.20),   # door top to the wall above (2026-09-23: 2 cm and 6 cm gaps)
             (1.60, 0.22, 0.20), COL_DOORFRAME)
    # Screen door overlay (paler, in front)
    make_box("FrontDoor_Screen", (0.0, INTERIOR_Y_S - 0.10, 1.05),
             (1.40, 0.02, 2.10), (0.62, 0.60, 0.52, 0.6))
    # Sticky latch — brass knob with a notable extrusion
    make_cyl("FrontDoor_Latch",
             (0.55, INTERIOR_Y_S - 0.10, 1.05), 0.06, 0.06,
             COL_METAL_BRASS, segments=8, axis='Y')

    make_box("BackDoor", (0.0, INTERIOR_Y_N + 0.04, 1.05),
             (1.40, 0.04, 2.10), COL_DOOR)
    make_box("BackDoor_Frame_T", (0.0, INTERIOR_Y_N, 2.20),
             (1.60, 0.22, 0.20), COL_DOORFRAME)

    # WELCOME mat — outside the front door, cursive
    # on the porch deck's top at 0.10 (2026-09-25: the mat lay inside the deck slab)
    make_box("WelcomeMat",
             (0.0, INTERIOR_Y_S - 0.90, 0.110),
             (1.20, 0.80, 0.02), COL_FABRIC_RUG)
    make_box("WelcomeMat_Letters",
             (0.0, INTERIOR_Y_S - 0.90, 0.1216),
             (0.80, 0.18, 0.002), COL_TRIM_WHITE)

    # Windows — south wall (living room), east wall (studio),
    # west wall (bedroom + bathroom), north wall (kitchen)
    for wx, wy, label in [(-1.65, INTERIOR_Y_S, "Win_LR"),
                          (+3.0, INTERIOR_Y_S, "Win_Studio_S")]:
        make_box(label, (wx, wy, 1.50), (1.10, 0.06, 1.00),
                 COL_WINDOW_GLASS)
        make_box(label + "_Frame_T", (wx, wy, 2.05),
                 (1.20, 0.06, 0.08), COL_WINDOW_FRAME)
        make_box(label + "_Frame_B", (wx, wy, 0.95),
                 (1.20, 0.06, 0.08), COL_WINDOW_FRAME)
    # Studio east window (the room is on the east side)
    make_box("Win_Studio_E", (INTERIOR_X_E, +1.8, 1.65),
             (0.06, 0.90, 0.80), COL_WINDOW_GLASS)
    # Kitchen north window (where the basil dies)
    make_box("Win_Kitchen", (+2.8, INTERIOR_Y_N, 1.55),
             (1.30, 0.06, 0.90), COL_WINDOW_GLASS)
    make_box("Win_Kitchen_FrameT", (+2.8, INTERIOR_Y_N, 2.05),
             (1.40, 0.06, 0.08), COL_WINDOW_FRAME)
    make_box("Win_Kitchen_FrameB", (+2.8, INTERIOR_Y_N, 1.05),
             (1.40, 0.06, 0.08), COL_WINDOW_FRAME)
    # Bedroom west window
    make_box("Win_Bedroom", (INTERIOR_X_W, +4.5, 1.55),
             (0.06, 1.20, 0.90), COL_WINDOW_GLASS)
    # Bathroom small frosted west window
    make_box("Win_Bathroom", (INTERIOR_X_W, +1.0, 1.85),
             (0.06, 0.50, 0.40), (0.80, 0.84, 0.82, 0.7))

    # Ceiling — single slab; we cut a small notch where the studio's
    # overhead light hangs but otherwise this is one piece
    make_box("Ceiling",
             (0.0, (INTERIOR_Y_S + INTERIOR_Y_N) / 2.0, CEIL_Z),
             (10.0, 6.0, 0.10), COL_CEILING)
    # Flat roof above (player walks on this when on the ROOF)
    make_box("Roof_Slab",
             (0.0, (INTERIOR_Y_S + INTERIOR_Y_N) / 2.0, ROOF_Z),
             (10.4, 6.4, 0.10), (0.32, 0.24, 0.18, 1.0))
    # Low parapet around the roof so the player has a visual edge
    for sgn in (-1, +1):
        make_box(f"Roof_Parapet_E{sgn:+d}",
                 (INTERIOR_X_E * sgn + sgn * 0.1,
                  3.0, ROOF_Z + 0.30),
                 (0.20, 6.5, 0.50), (0.62, 0.52, 0.38, 1.0))
    for sgn, y_pos in [(-1, INTERIOR_Y_S - 0.1),
                       (+1, INTERIOR_Y_N + 0.1)]:
        make_box(f"Roof_Parapet_NS{sgn:+d}",
                 (0.0, y_pos, ROOF_Z + 0.30),
                 (10.5, 0.20, 0.50), (0.62, 0.52, 0.38, 1.0))


# ════════════════════════════════════════════════════════════════
# INTERIOR PARTITIONS — divide the interior into rooms
# ════════════════════════════════════════════════════════════════
#
# Floor plan (looking down, +Y north):
#
#   Y=+6  ┌────────────────────────────────────┐  back yard above
#         │ BEDROOM         │   KITCHEN        │
#   Y=+3  ├───────────┬─────┴──────────────────┤
#         │ BATH      │ STORAGE       │ STUDIO │
#         │           │ CLOSET        │ +ED    │
#   Y=+1.5├───────────┤               │ DESK   │
#         │           │ LIVING ROOM   │        │
#         │ (corridor)│ + BOOKSHELF   │        │
#   Y=0   └───────────┴───────────────┴────────┘  front porch below
#         X=-5   X=-2.5         X=+1.5      X=+5
#
def build_partitions():
    """Interior partitions splitting the bungalow's 10m × 6m
    footprint into seven rooms. Wall thickness 0.10m. Each wall
    is named so future passes can move/break them."""
    # ── East-west mid-wall at Y=+3 splitting front and back of house
    # Run W-end to start of kitchen-bedroom door opening
    make_box("Wall_Mid_S_W", (-3.0, +3.0, 1.35),
             (4.0, 0.10, 2.70), COL_WALL_CREAM)
    # Door opening between living room and bedroom corridor — 0.9m
    # cut at X=-1
    make_box("Wall_Mid_S_Mid", (-0.5, +3.0, 1.35),
             (0.0, 0.10, 2.70), COL_WALL_CREAM)
    # E section
    make_box("Wall_Mid_S_E", (+2.0, +3.0, 1.35),
             (5.0, 0.10, 2.70), COL_WALL_CREAM)
    # Above-door header for symmetry — covers bedroom passage
    make_box("Wall_Mid_S_Above_Bed", (-1.0, +3.0, 2.45),
             (1.0, 0.10, 0.50), COL_WALL_CREAM)

    # ── North-south wall at X=-2.5 splitting bathroom from corridor
    make_box("Wall_NS_Bath", (-2.5, +0.75, 1.35),
             (0.10, 1.50, 2.70), COL_WALL_CREAM)
    # Bathroom door at Y=+2.0 (0.8m wide gap)
    make_box("Wall_NS_Bath_Above_Door", (-2.5, +1.95, 2.40),
             (0.10, 0.10, 0.60), COL_WALL_CREAM)
    # Continues up to Y=+3
    make_box("Wall_NS_Bath_Top", (-2.5, +2.40, 1.35),
             (0.10, 0.10, 2.70), COL_WALL_CREAM)

    # ── North-south wall at X=+1.5 splitting living room from studio
    # Door cut at Y=+1.5 (1.0m wide)
    make_box("Wall_NS_Studio_S", (+1.5, +0.5, 1.35),
             (0.10, 1.00, 2.70), COL_WALL_CREAM)
    make_box("Wall_NS_Studio_N", (+1.5, +2.5, 1.35),
             (0.10, 1.00, 2.70), COL_WALL_CREAM)
    make_box("Wall_NS_Studio_AboveDoor", (+1.5, +1.5, 2.45),
             (0.10, 1.00, 0.50), COL_WALL_CREAM)

    # ── (2026-10-05) The "storage closet" walls are gone. Two stub walls
    # (x -1.0 and y +1.0) cut the living room into an L round a closet,
    # and the closet's slatted door stood IN the living room -> studio
    # doorway (x +1.5, y 1-2) — the doorway Elicia "paused in". The
    # Pomegranate Hour boxes stay where they were, a stack in the living
    # room; the gauntlet's `the_storage_closet` space (0.4, 1.6) stands
    # beside them.

    # ── Bedroom accent wall — paint a darker teal on bedroom side
    make_box("BedroomAccentWall_N",
             (-3.0, INTERIOR_Y_N - 0.11, 1.35),
             (4.0, 0.02, 2.70), COL_WALL_TEAL)

    # ── Bathroom + kitchen tile floors override hardwood
    make_box("Bathroom_Tile",
             (-3.75, +0.75, 0.013),
             (2.50, 1.50, 0.010), COL_FLOOR_TILE)
    make_box("Kitchen_Tile",
             (+1.95, +4.5, 0.013),
             (6.10, 3.00, 0.010), COL_FLOOR_TILE)
    # Grout lines on kitchen tile — subtle grid
    for i in range(-3, 4):
        x = +1.95 + i * 0.80
        make_box(f"Kitchen_Grout_X_{i}",
                 (x, +4.5, 0.015), (0.005, 3.00, 0.001),
                 (0.42, 0.36, 0.28, 1.0))
    for i in range(-1, 3):
        y = +4.5 + i * 0.80
        make_box(f"Kitchen_Grout_Y_{i}",
                 (+1.95, y, 0.015), (6.10, 0.005, 0.001),
                 (0.42, 0.36, 0.28, 1.0))


# ════════════════════════════════════════════════════════════════
# STATION I · THE LIVING ROOM
# Cardboard boxes along the east wall, warped hardwood, side table
# with the Whispers script page. Two years half-packed.
# ════════════════════════════════════════════════════════════════
LIVING_CX, LIVING_CY = -0.5, +1.6


def build_living_room():
    gauntlet_marker("Z_LivingRoom", LIVING_CX, LIVING_CY, 3.4, 2.2, "II")

    # ── Cardboard moving boxes stacked along the (north partition)
    # of the living room — staggered heights, taped + labeled
    boxes = [
        # (x, y, w, d, h, label_color, label_text_present)
        (-0.2, +2.6, 0.50, 0.50, 0.50, True),
        (+0.4, +2.6, 0.50, 0.45, 0.50, False),
        (+1.0, +2.6, 0.55, 0.50, 0.50, True),
        (-0.2, +2.6, 0.50, 0.45, 0.40),   # stacked on first
        (+0.4, +2.6, 0.50, 0.40, 0.40),
    ]
    # (pass 466) "Cardboard boxes gaped like hungry mouths ... half-filled
    # with the detritus of a two-year stint": three boxes OPEN, flaps out,
    # the detritus the next line lists lying in them (the tarot decks, the
    # camera lenses "like detached insect eyes", the hard drives); one box
    # taped shut with a smaller one on it. They were five closed slabs.
    from _props.objects import make_open_box
    z = 0.25
    yb = 2.40                                    # off the partition, so the back flaps clear it
    t1 = make_open_box("LR_Box_1", -0.2, yb, 0.0, w=0.50, d=0.50, h=0.46, color=COL_CARDBOARD, fill=0.55, angles=(1.25, 0.95, 0.35, 1.15))
    for k, (ox, oy, col) in enumerate(((-0.10, -0.08, (0.50, 0.20, 0.40, 1.0)), (0.06, 0.02, (0.20, 0.34, 0.56, 1.0)), (-0.04, 0.12, (0.72, 0.56, 0.20, 1.0)))):
        make_box(f"LR_Box_1_Deck_{k}", (-0.2 + ox, yb + oy, t1 + 0.016), (0.075, 0.125, 0.032), col)
    make_box("LR_Box_1_Deck_Wine", (-0.14, yb + 0.02, t1 + 0.036), (0.05, 0.06, 0.008), (0.46, 0.12, 0.18, 1.0))
    make_box("LR_Box_2", (+0.42, +2.62, z), (0.50, 0.45, 0.50), COL_CARDBOARD)
    make_box("LR_Box_4", (+0.42, +2.64, z + 0.45), (0.46, 0.42, 0.40), COL_CARDBOARD)
    make_box("LR_Box_Tape_0", (+0.42, +2.64, z + 0.45 + 0.20 + 0.004), (0.06, 0.40, 0.008), COL_PAPER)
    make_box("LR_Box_Label_0", (+0.42 - 0.12, +2.62 - 0.229, z + 0.10), (0.16, 0.008, 0.06), COL_PAPER)
    t3 = make_open_box("LR_Box_3", +1.00, yb, 0.0, w=0.50, d=0.50, h=0.46, color=COL_CARDBOARD, fill=0.5, angles=(1.30, 0.4, 1.52, 0.6))
    for k, (ox, oy) in enumerate(((-0.12, -0.08), (0.02, 0.10))):
        make_cyl(f"LR_Box_3_Lens_{k}", (1.00 + ox, yb + oy, t3 + 0.045), 0.045, 0.09, (0.12, 0.12, 0.13, 1.0), segments=12)
        make_cyl(f"LR_Box_3_Lens_{k}_Glass", (1.00 + ox, yb + oy, t3 + 0.094), 0.034, 0.008, (0.40, 0.52, 0.66, 1.0), segments=12)
    for k, (ox, oy) in enumerate(((0.14, -0.10), (0.15, 0.06))):
        make_box(f"LR_Box_3_Drive_{k}", (1.00 + ox, yb + oy, t3 + 0.015 + k * 0.03), (0.11, 0.15, 0.030), (0.62, 0.63, 0.66, 1.0))
    make_box("LR_Box_3_Drive_LED", (1.00 + 0.15, yb + 0.06 - 0.078, t3 + 0.050), (0.012, 0.008, 0.008), (0.30, 0.80, 0.50, 1.0))
    t5 = make_open_box("LR_Box_5", -0.86, yb, 0.0, w=0.55, d=0.45, h=0.40, color=COL_CARDBOARD, fill=0.6, angles=(1.25, 1.2, 0.7, 0.9))
    make_box("LR_Box_5_Scripts", (-0.90, yb, t5 + 0.02), (0.22, 0.29, 0.04), (0.93, 0.91, 0.84, 1.0))
    make_box("LR_Box_5_Folder", (-0.74, yb + 0.02, t5 + 0.012), (0.24, 0.31, 0.024), (0.72, 0.56, 0.30, 1.0))

    # ── Side table next to the (south, facing the window) seating —
    # with the Whispers script page on it
    # (2026-12-18) at the chair's west arm, against the partition: it stood at
    # (-2.2, 1.8), square in the bathroom door's gap (y 1.6-2.4), so the door
    # opened onto a table; everything on it moved with it (one metre south)
    table_x, table_y = -2.22, +0.80
    # (draft N+1: the kit table — turned legs, an apron; same top height)
    make_table("LR_SideTable", table_x, table_y, w=0.40, d=0.40, h=0.635, wood=(0.36, 0.24, 0.16, 1.0), top_col=(0.46, 0.32, 0.22, 1.0))
    # The Whispers script page — single sheet on top
    make_box("LR_ScriptPage",
             (table_x + 0.04, table_y + 0.05, 0.638),
             (0.21, 0.27, 0.003), COL_PAPER)
    # (pass 456) the face-down phone that lay here was invented, and against
    # the text: "Her phone, on the kitchen counter, buzzed. She did not look
    # at it" (ch2_b n5) — it is on the kitchen counter now (build_kitchen).
    # THE PLASTER (2026-11-18): "The walls were crumbling. Not just the
    # bungalow's plaster — which was atrocious". Over the window's east
    # corner, where a house settles: a hole where a plate of plaster has
    # let go and the lath shows, its rim ragged and loose, cracks running
    # down to the window's corner and up to the ceiling, the wallpaper
    # peeling off the edge, the crumbs still on the floor under it. (It was
    # a peel strip on the bathroom partition's end, seen edge-on.)
    FY = INTERIOR_Y_S + 0.10            # the south wall's inside face
    COL_PLASTER = (0.80, 0.76, 0.66, 1.0)
    COL_CRACK = (0.28, 0.24, 0.20, 1.0)
    make_box("LR_Plaster_Hole", (-1.10, FY + 0.002, 2.37), (0.36, 0.004, 0.30), (0.26, 0.20, 0.15, 1.0))
    # the lath, not a grille: strips of uneven length, two snapped short, the
    # plaster keys still squeezed between some (pass 438 render: five even
    # slats in a dark box read as a vent)
    for k, (x0, x1, dz) in enumerate(((-1.27, -0.97, 0.004), (-1.22, -0.93, -0.003), (-1.27, -1.09, 0.002),
                                      (-1.25, -0.94, -0.004), (-1.16, -0.93, 0.003))):
        make_box(f"LR_Plaster_Lath_{k}", ((x0 + x1) / 2.0, FY + 0.008, 2.25 + k * 0.06 + dz),
                 (x1 - x0, 0.008, 0.033 - 0.002 * (k % 2)), (0.50 - 0.03 * (k % 3), 0.38 - 0.02 * (k % 2), 0.24, 1.0))
    for k, (kx, kz) in enumerate(((-1.18, 2.282), (-1.02, 2.343), (-1.20, 2.40), (-1.06, 2.46), (-0.99, 2.283))):
        make_box(f"LR_Plaster_Key_{k}", (kx, FY + 0.006, kz), (0.035, 0.008, 0.022), COL_PLASTER)
    for k, (cx, cz, w, h) in enumerate(((-1.30, 2.30, 0.05, 0.10), (-1.24, 2.545, 0.12, 0.04),
                                        (-0.96, 2.54, 0.10, 0.035), (-0.90, 2.40, 0.04, 0.14),
                                        (-1.05, 2.205, 0.14, 0.03), (-1.27, 2.215, 0.06, 0.03),
                                        # the edge ragged: a lip hanging into the hole, a corner
                                        # still holding, a bite out of the bottom
                                        (-1.13, 2.505, 0.07, 0.045), (-1.265, 2.47, 0.04, 0.06),
                                        (-0.94, 2.25, 0.05, 0.06), (-1.17, 2.235, 0.05, 0.035))):
        make_box(f"LR_Plaster_Rim_{k}", (cx, FY + 0.008, cz), (w, 0.016, h), COL_PLASTER)
    # the cracks, jagged: (x0, z0, x1, z1) runs, each a vertical then a level step
    for k, (x0, z0, x1, z1) in enumerate(((-0.95, 2.20, -0.99, 2.14), (-0.99, 2.14, -1.03, 2.095),
                                          (-1.26, 2.53, -1.31, 2.58), (-1.31, 2.58, -1.38, 2.64),
                                          (-1.38, 2.64, -1.42, 2.70), (-0.90, 2.46, -0.87, 2.51),
                                          (-0.87, 2.51, -0.85, 2.57))):
        make_box(f"LR_Plaster_Crack_{k}_V", (x0, FY + 0.0015, (z0 + z1) / 2.0), (0.006, 0.003, abs(z1 - z0) + 0.006), COL_CRACK)
        make_box(f"LR_Plaster_Crack_{k}_H", ((x0 + x1) / 2.0, FY + 0.0015, z1), (abs(x1 - x0) + 0.006, 0.003, 0.006), COL_CRACK)
    # the wallpaper letting go at the hole's west edge, its foot curled out
    make_box("LR_Wallpaper_Peel", (-1.40, FY + 0.006, 2.33), (0.10, 0.012, 0.42), (0.72, 0.66, 0.52, 1.0))
    make_box("LR_Wallpaper_Peel_Curl", (-1.40, FY + 0.05, 2.118), (0.10, 0.08, 0.012), (0.78, 0.72, 0.58, 1.0))
    # what fell: dust and crumbs on the boards under it
    make_box("LR_Plaster_Dust", (-1.08, FY + 0.10, 0.0165), (0.34, 0.16, 0.003), (0.70, 0.66, 0.58, 1.0))
    for k, (cx, cy, sz) in enumerate(((-1.20, 0.16, 0.040), (-1.02, 0.22, 0.030), (-0.94, 0.15, 0.025),
                                      (-1.12, 0.27, 0.022), (-0.88, 0.25, 0.035), (-1.28, 0.24, 0.020))):
        make_box(f"LR_Plaster_Crumb_{k}", (cx, cy, 0.018 + sz * 0.3), (sz, sz * 0.8, sz * 0.6), COL_PLASTER)
    # A red ink scribble across it (Elicia's notes)
    make_box("LR_ScriptPage_Mark",
             (table_x - 0.04, table_y + 0.02, 0.640),
             (0.08, 0.18, 0.001), COL_BOOK_RED)

    # ── Reading chair — a single tired armchair facing the south
    # window. The chair you sat in too long, in '23.
    ch_x, ch_y = -1.6, +0.8
    # (draft N+1: chamfered cushions, rolled arms — the chair you sat
    # in too long has a dent, see build_lr_studio_draft_2026_09)
    make_chamfer_box("LR_Chair_Base", (ch_x, ch_y, 0.17), (0.70, 0.65, 0.34), (0.42, 0.32, 0.26, 1.0), chamfer=0.02)   # to the floor (2026-09-23: 10 cm up)
    make_chamfer_box("LR_Chair_Seat", (ch_x, ch_y - 0.03, 0.42), (0.62, 0.56, 0.16), (0.52, 0.40, 0.32, 1.0), chamfer=0.04)
    make_chamfer_box("LR_Chair_Back", (ch_x, ch_y + 0.30, 0.95), (0.70, 0.12, 0.90), (0.52, 0.40, 0.32, 1.0), chamfer=0.04)
    for side, sx in (("L", -0.32), ("R", 0.32)):
        make_chamfer_box(f"LR_Chair_Arm{side}", (ch_x + sx, ch_y - 0.02, 0.62), (0.10, 0.62, 0.22), (0.42, 0.32, 0.26, 1.0), chamfer=0.02)
        make_cyl(f"LR_Chair_Arm{side}_Roll", (ch_x + sx, ch_y - 0.02, 0.76), 0.06, 0.62, (0.42, 0.32, 0.26, 1.0), segments=10, axis='Y')

    # ── Floor lamp behind the chair (draft N+1: a weighted base, the
    # pole, a flared shade — as profiles)
    make_lathe("LR_FloorLamp_Base", (ch_x + 0.50, ch_y - 0.30, 0.0), [(0.13, 0.0), (0.13, 0.03), (0.06, 0.05), (0.02, 0.06), (0.018, 0.08)], COL_METAL_BLACK, segments=10)
    make_cyl("LR_FloorLamp_Pole",
             (ch_x + 0.50, ch_y - 0.30, 0.80),
             0.018, 1.46, COL_METAL_BLACK)
    make_lathe("LR_FloorLamp_Shade", (ch_x + 0.50, ch_y - 0.30, 1.51), [(0.12, 0.0), (0.18, 0.28), (0.0, 0.28)], (0.92, 0.84, 0.66, 1.0), segments=12)
    make_lathe("LR_FloorLamp_Bulb", (ch_x + 0.50, ch_y - 0.30, 1.56), [(0.0, 0.0), (0.03, 0.02), (0.03, 0.06), (0.0, 0.08)], (0.98, 0.94, 0.80, 1.0), segments=8)

    # ── Warped-floor hint — a single plank pushed up slightly
    # (the warp the flavor mentions)
    make_box("LR_FloorWarp",
             (-1.0, +1.6, 0.030),
             (0.18, 1.40, 0.025), (0.36, 0.24, 0.14, 1.0))


# ════════════════════════════════════════════════════════════════
# STATION · THE STUDIO  +  STATION · THE EDITING DESK
# Converted laundry alcove. Overhead light, mic boom, Anya's chair.
# Editing desk inside: laptop, two external drives, headphones,
# coffee cup with one cold inch.
# ════════════════════════════════════════════════════════════════
STUDIO_CX, STUDIO_CY = +3.2, +1.8


def build_studio_and_editing_desk():
    gauntlet_marker("Z_Studio", STUDIO_CX - 0.4, STUDIO_CY + 0.6, 1.6, 1.2, "II")
    gauntlet_marker("Z_EditingDesk", STUDIO_CX + 0.5, STUDIO_CY - 0.6, 1.2, 1.0, "II")

    # ── Overhead light bracket (the "powerful overhead light") ──
    # Big can light slung from the ceiling on a frame
    make_box("Studio_LightBracket",
             (STUDIO_CX, STUDIO_CY + 0.4, CEIL_Z - 0.05),
             (0.80, 0.60, 0.04), COL_METAL_BLACK)
    make_lathe("Studio_OverheadLight", (STUDIO_CX, STUDIO_CY + 0.4, CEIL_Z - 0.45), [(0.24, 0.0), (0.22, 0.03), (0.20, 0.36), (0.20, 0.38), (0.0, 0.38)], COL_METAL_STEEL, segments=12)
    # Bright bulb visible inside
    make_box("Studio_OverheadBulb",
             (STUDIO_CX, STUDIO_CY + 0.4, CEIL_Z - 0.42),
             (0.30, 0.30, 0.04), (0.98, 0.94, 0.78, 1.0))

    # ── Microphone boom — the small mic boom on a stand ──
    boom_x, boom_y = STUDIO_CX - 0.5, STUDIO_CY + 0.5
    make_cyl("Studio_BoomStand_Base",
             (boom_x, boom_y, 0.02),
             0.20, 0.04, COL_METAL_BLACK)
    make_cyl("Studio_BoomStand_Pole",
             (boom_x, boom_y, 0.90),
             0.018, 1.70, COL_METAL_BLACK)
    # Horizontal arm
    make_tube("Studio_BoomStand_Arm", [(boom_x, boom_y, 1.72), (boom_x + 0.66, boom_y, 1.70)], 0.012, COL_METAL_BLACK, segments=6)
    # Cardioid mic — a capsule profile, its mesh head (draft N+1)
    make_lathe("Studio_Mic", (boom_x + 0.62, boom_y, 1.57), [(0.02, 0.0), (0.035, 0.02), (0.04, 0.16), (0.045, 0.18), (0.05, 0.22), (0.05, 0.28), (0.03, 0.31), (0.0, 0.31)], COL_METAL_BLACK, segments=10)
    make_lathe("Studio_Mic_Mesh", (boom_x + 0.62, boom_y, 1.79), [(0.05, 0.0), (0.052, 0.06), (0.03, 0.09), (0.0, 0.10)], (0.32, 0.30, 0.30, 1.0), segments=10)
    # Pop filter — a hoop on a gooseneck (draft N+1)
    make_tube("Studio_PopFilter_Neck", [(boom_x + 0.62, boom_y - 0.02, 1.62), (boom_x + 0.58, boom_y - 0.10, 1.68), (boom_x + 0.55, boom_y - 0.14, 1.74)], 0.006, COL_METAL_BLACK, segments=5)
    make_cyl("Studio_PopFilter",
             (boom_x + 0.55, boom_y - 0.14, 1.74),
             0.06, 0.008, (0.18, 0.16, 0.16, 1.0), segments=12, axis='Y')

    # ── Anya's chair — a director's-style chair facing the mic ──
    ay_x, ay_y = STUDIO_CX - 0.48, STUDIO_CY - 0.4   # clear of the closet door (2026-09-24)
    # (draft N+1: the kit chair, FACING the mic to its north — the old
    # back was on the mic's side; the closed laptop rests on its seat)
    make_chair("Studio_AnyaChair", ay_x, ay_y, yaw=0.0, wood=(0.36, 0.20, 0.14, 1.0), seat_col=(0.36, 0.20, 0.14, 1.0), w=0.46, seat_h=0.50)

    # ── EDITING DESK — desk along the studio's east wall ──
    desk_x, desk_y = STUDIO_CX + 0.5, STUDIO_CY - 0.5
    make_box("Studio_Desk_Top",
             (desk_x, desk_y, 0.72),
             (1.40, 0.65, 0.04), (0.36, 0.26, 0.18, 1.0))
    for sx in (-1, +1):
        for sy in (-1, +1):
            make_cyl(f"Studio_Desk_Leg_{sx}_{sy}",
                     (desk_x + sx * 0.62, desk_y + sy * 0.28, 0.36),
                     0.020, 0.72, (0.24, 0.18, 0.12, 1.0))
    # Laptop — CLOSED, pushed to the left front corner. The desk
    # center now belongs to the Priestess CRT pair + master reel;
    # the open laptop stood inside Anya's monitor case.
    # (draft N+1: on Anya's chair seat — on the desk's "left front
    # corner" it still sat inside Anya's CRT case)
    make_box("Studio_Laptop_Base",
             (ay_x, ay_y - 0.02, 0.535),
             (0.40, 0.30, 0.02), COL_METAL_STEEL)
    make_box("Studio_Laptop_Lid",
             (ay_x, ay_y - 0.02, 0.553),
             (0.40, 0.30, 0.014), COL_METAL_STEEL)
    # Amber sleep LED on the lid's front edge
    make_box("Studio_Laptop_SleepLED",
             (ay_x, ay_y - 0.165, 0.549),
             (0.02, 0.004, 0.006), (0.92, 0.70, 0.28, 1.0))
    # Two external drives — stacked, humming
    make_box("Studio_HD_1",
             (desk_x + 0.48, desk_y, 0.762),
             (0.16, 0.22, 0.04), (0.20, 0.20, 0.22, 1.0))
    make_box("Studio_HD_2",
             (desk_x + 0.48, desk_y, 0.808),
             (0.16, 0.22, 0.04), (0.20, 0.20, 0.22, 1.0))
    # Tiny green activity LEDs on each
    make_box("Studio_HD_LED1",
             (desk_x + 0.55, desk_y + 0.10, 0.762 + 0.020),
             (0.012, 0.012, 0.004), (0.32, 0.98, 0.40, 1.0))
    make_box("Studio_HD_LED2",
             (desk_x + 0.55, desk_y + 0.10, 0.808 + 0.020),
             (0.012, 0.012, 0.004), (0.32, 0.98, 0.40, 1.0))
    # Closed-back headphones — drape on the desk corner
    # (headphones moved to the right front corner — the old left
    # spot is under Anya's CRT now)
    # (draft N+1: cups as profiles, the band an arc between them)
    for side, hx in (("L", desk_x + 0.50), ("R", desk_x + 0.64)):
        make_lathe(f"Studio_HP_Cup{side}", (hx, desk_y - 0.26, 0.74), [(0.0, 0.0), (0.06, 0.0), (0.07, 0.02), (0.065, 0.05), (0.04, 0.06), (0.0, 0.06)], (0.10, 0.10, 0.12, 1.0), segments=10)
    make_tube("Studio_HP_Band", [(desk_x + 0.50, desk_y - 0.26, 0.80), (desk_x + 0.52, desk_y - 0.26, 0.90), (desk_x + 0.57, desk_y - 0.26, 0.94), (desk_x + 0.62, desk_y - 0.26, 0.90), (desk_x + 0.64, desk_y - 0.26, 0.80)], 0.012, (0.14, 0.14, 0.18, 1.0), segments=6)
    # Coffee cup with cold inch (draft N+1: west of the CRT it sat in)
    make_lathe("Studio_CoffeeCup", (desk_x - 0.62, desk_y - 0.27, 0.74), [(0.0, 0.0), (0.035, 0.0), (0.045, 0.10), (0.0, 0.10)], COL_TRIM_WHITE, segments=10)
    make_cyl("Studio_CoffeeContents",
             (desk_x - 0.62, desk_y - 0.27, 0.77),
             0.038, 0.02, (0.20, 0.10, 0.06, 1.0), segments=10)
    # Studio acoustic foam panel on the east wall
    make_box("Studio_FoamPanel_1",
             (INTERIOR_X_E - 0.12, STUDIO_CY + 0.7, 1.60),
             (0.04, 1.20, 0.80), (0.30, 0.30, 0.32, 1.0))


# ════════════════════════════════════════════════════════════════
# STATION · THE BOOKSHELF
# Thrift tarot decks (one sticky with wine), mirror shard, framing
# books, hauntology books, doc-turn books, half-eaten cookies.
# ════════════════════════════════════════════════════════════════
BOOK_CX, BOOK_CY = +1.0, +2.6


def build_bookshelf():
    gauntlet_marker("Z_Bookshelf", BOOK_CX, BOOK_CY, 1.5, 0.7, "II")

    # ── Bookshelf — mounted against the studio's west wall (which
    # is the partition between living room and studio)
    sh_x = +1.4   # just west of the studio partition
    # 0.90m long against the partition's NORTH segment (y 2.0-3.0);
    # the old 1.50m shelf at y=+2.6 ran 0.35 through the y=+3.0
    # mid-wall into the bedroom.
    sh_y = +2.48
    shelf_h = 1.80
    # (2026-10-09) a carcass — back, sides, top — not a solid block: the
    # tarot decks and the books stood INSIDE it
    make_box("Bookshelf_Back", (sh_x + 0.09, sh_y, shelf_h / 2.0), (0.02, 0.90, shelf_h), (0.38, 0.26, 0.18, 1.0))
    for e, sgn in (("S", -1), ("N", 1)):
        make_box(f"Bookshelf_Side_{e}", (sh_x, sh_y + sgn * 0.44, shelf_h / 2.0), (0.20, 0.02, shelf_h), (0.38, 0.26, 0.18, 1.0))
    make_box("Bookshelf_Top", (sh_x, sh_y, shelf_h - 0.01), (0.20, 0.90, 0.02), (0.38, 0.26, 0.18, 1.0))
    # 4 horizontal shelves
    for i in range(4):
        sz = 0.18 + i * 0.45
        make_box(f"Bookshelf_Plate_{i}",
                 (sh_x - 0.02, sh_y, sz),
                 (0.18, 0.88, 0.025), (0.42, 0.30, 0.20, 1.0))

    # Shelf 0 (lowest) — thrift tarot deck boxes (5 colors)
    for i, tint in enumerate(TAROT_TINTS):
        bx_y = sh_y - 0.38 + i * 0.19
        make_box(f"Bookshelf_TarotDeck_{i}",
                 (sh_x - 0.02, bx_y, 0.18 + 0.06),
                 (0.10, 0.13, 0.08), tint)
    # One of them sticky with spilled wine — dark drip mark
    make_box("Bookshelf_TarotDeck_WineStain",
             (sh_x - 0.07, sh_y - 0.30, 0.18 + 0.001 + 0.0126),
             (0.07, 0.09, 0.001), (0.32, 0.08, 0.12, 1.0))

    # Shelf 1 — framing books (chunky textbooks)
    shelf_1_z = 0.18 + 1 * 0.45 + 0.13
    book_colors = [COL_BOOK_BLUE, COL_BOOK_RED, COL_BOOK_GREEN,
                   COL_BOOK_BLACK, COL_BOOK_BLUE, COL_BOOK_RED]
    for i, col in enumerate(book_colors):
        bx_y = sh_y - 0.35 + i * 0.14
        make_box(f"Bookshelf_S1_Book_{i}",
                 (sh_x - 0.04, bx_y, shelf_1_z),
                 (0.14, 0.18, 0.26), col)

    # Shelf 2 — hauntology + doc-turn books, leaning sideways
    shelf_2_z = 0.18 + 2 * 0.45 + 0.13
    book_colors_2 = [COL_BOOK_BLACK, COL_BOOK_RED, COL_BOOK_GREEN,
                     COL_BOOK_BLUE, COL_BOOK_BLACK]
    for i, col in enumerate(book_colors_2):
        bx_y = sh_y - 0.32 + i * 0.16
        # Tilt every other one slightly using slightly different
        # heights to suggest a lean
        h = 0.24 if i % 2 == 0 else 0.20
        make_box(f"Bookshelf_S2_Book_{i}",
                 (sh_x - 0.04, bx_y, shelf_2_z),
                 (0.12, 0.16, h), col)
    # A book lying flat across the others (the latest reading)
    make_box("Bookshelf_S2_FlatBook",
             (sh_x - 0.06, sh_y + 0.30, shelf_2_z),
             (0.16, 0.22, 0.04), COL_BOOK_BLUE)

    # Shelf 3 (top) — mirror shard + cookie box, lying ON the plate (2026-10-09:
    # at +0.13, a book's half-height, they floated once the solid frame went)
    shelf_3_z = 0.18 + 3 * 0.45 + 0.0125
    # Mirror shard — angular, slightly off-axis
    # (pass 465) "a cracked mirror shard she kept there as a paperweight": a
    # long jagged triangle of mirror on a short stack of pages, a crack
    # across it and a glint — it was a pale rectangle with a steel block on
    # it (a light switch in the close-up)
    mx_, my_ = sh_x - 0.06, sh_y - 0.28
    make_box("Bookshelf_Shard_Pages", (mx_, my_, shelf_3_z + 0.010), (0.16, 0.26, 0.020), (0.93, 0.90, 0.80, 1.0))
    glass = (0.62, 0.74, 0.84, 1.0)
    for k, (oy, w_) in enumerate(((-0.090, 0.110), (-0.040, 0.086), (0.010, 0.060), (0.058, 0.036), (0.098, 0.016))):
        make_box("Bookshelf_MirrorShard" if k == 0 else f"Bookshelf_MirrorShard_{k}",
                 (mx_ - 0.004 * k, my_ + oy, shelf_3_z + 0.025), (w_, 0.052 if k < 4 else 0.034, 0.010), glass)
    make_box("Bookshelf_MirrorShard_Crack", (mx_, my_ - 0.045, shelf_3_z + 0.034), (0.080, 0.008, 0.008), (0.18, 0.22, 0.28, 1.0))
    make_box("Bookshelf_MirrorShard_Glint", (mx_ + 0.022, my_ - 0.070, shelf_3_z + 0.034), (0.012, 0.070, 0.008), (0.94, 0.97, 0.99, 1.0))
    # Half-eaten cookie box ("nice cookies somebody gave you")
    make_box("Bookshelf_CookieBox",
             (sh_x - 0.05, sh_y + 0.20, shelf_3_z + 0.04),
             (0.14, 0.20, 0.08), (0.78, 0.62, 0.34, 1.0))
    make_box("Bookshelf_CookieBox_Lid",
             (sh_x - 0.05, sh_y + 0.10, shelf_3_z + 0.085),
             (0.14, 0.10, 0.004), (0.62, 0.46, 0.22, 1.0))
    # Two visible cookies inside
    for i in range(2):
        make_cyl(f"Bookshelf_Cookie_{i}",
                 (sh_x - 0.05, sh_y + 0.24 + i * 0.04,
                  shelf_3_z + 0.058),
                 0.030, 0.012, (0.78, 0.62, 0.42, 1.0), segments=10)


# ════════════════════════════════════════════════════════════════
# STATION · THE KITCHEN
# Teacup (mother's), basil plant on windowsill (dying), kettle
# that boils to one side (the listing burner).
# ════════════════════════════════════════════════════════════════
KIT_CX, KIT_CY = +2.5, +4.5


def build_kitchen():
    gauntlet_marker("Z_Kitchen", KIT_CX, KIT_CY, 3.6, 2.4, "II")

    # ── Counter along the north wall ──
    counter_y = INTERIOR_Y_N - 0.40
    # (2026-09-08: the run stops at x 4.0 — the fridge stands at the
    # east end of the counter, not inside it)
    # the run starts EAST of the back door ((2026-09-24, the user: "doorways obstructed") — it ran across
    # half the doorway from x 0)
    make_box("Kitchen_Counter",
             (+2.375, counter_y, 0.90),
             (3.25, 0.60, 0.06), COL_TRIM_WHITE)
    # (pass 456) HER PHONE, buzzing: "Her phone, on the kitchen counter,
    # buzzed ... It would be Philip, or Mackenzie, or both" (ch2_b n5, n11, n47)
    make_smartphone("Kitchen_Phone", 2.45, counter_y - 0.12, 0.93, state="call", along="X")
    # Counter base cabinets
    make_box("Kitchen_BaseCabinet",
             (+2.375, counter_y, 0.42),
             (3.25, 0.55, 0.84), (0.62, 0.46, 0.30, 1.0))
    # Cabinet door splits
    for i in range(-1, 2):
        x = +2.0 + i * 1.0
        make_box(f"Kitchen_CabSeam_{i}",
                 (x, counter_y - 0.28, 0.42),
                 (0.012, 0.01, 0.80), (0.20, 0.14, 0.10, 1.0))
    # Sink — recessed into the counter
    make_box("Kitchen_SinkBasin",
             (+1.6, counter_y - 0.04, 0.84),
             (0.50, 0.36, 0.10), COL_METAL_STEEL)
    make_cyl("Kitchen_Faucet",
             (+1.6, counter_y + 0.16, 1.03),   # on the counter
             0.016, 0.20, COL_METAL_BRASS, segments=8)
    make_box("Kitchen_FaucetHandle",
             (+1.6, counter_y + 0.18, 1.15),
             (0.10, 0.04, 0.04), COL_METAL_BRASS)
    # Stovetop — 4 burners, one listing (slightly off-center)
    make_box("Kitchen_Stove",
             (+3.4, counter_y, 0.95),
             (0.80, 0.55, 0.04), (0.12, 0.12, 0.14, 1.0))
    for i, (bx, by) in enumerate([(+3.2, counter_y - 0.12),
                                   (+3.6, counter_y - 0.12),
                                   (+3.2, counter_y + 0.12),
                                   (+3.6, counter_y + 0.12)]):
        make_cyl(f"Kitchen_Burner_{i}",
                 (bx, by, 0.972),
                 0.10, 0.006, (0.16, 0.14, 0.14, 1.0), segments=10)
    # Kettle — sits on the listing burner (slightly tilted via
    # rotated position rather than mesh rotation)
    kx, ky = +3.6 + 0.04, counter_y + 0.12 - 0.04  # offset = list
    make_cyl("Kitchen_Kettle_Body",
             (kx, ky, 1.035),   # on the burner (2026-09-23: 1.5 cm over it)
             0.10, 0.12, (0.18, 0.18, 0.22, 1.0), segments=10)
    make_cyl("Kitchen_Kettle_Top",
             (kx, ky, 1.115),
             0.08, 0.04, (0.22, 0.22, 0.26, 1.0), segments=10)
    # Spout
    make_cyl("Kitchen_Kettle_Spout",
             (kx + 0.10, ky, 1.10),
             0.020, 0.10, (0.18, 0.18, 0.22, 1.0),
             segments=6, axis='X')

    # ── Refrigerator — east end of counter run
    make_box("Kitchen_Fridge",
             (+4.5, counter_y, 0.95),
             (0.80, 0.65, 1.80), (0.92, 0.90, 0.86, 1.0))
    make_box("Kitchen_Fridge_DoorSeam",
             (+4.5, counter_y - 0.33, 1.10),
             (0.78, 0.01, 0.10), (0.62, 0.58, 0.54, 1.0))
    # Magnets + receipt
    make_box("Kitchen_Fridge_Receipt",
             (+4.5, counter_y - 0.335, 1.20),
             (0.10, 0.001, 0.16), COL_PAPER)
    make_box("Kitchen_Fridge_Magnet1",
             (+4.4, counter_y - 0.335, 1.35),
             (0.04, 0.004, 0.03), COL_BOOK_RED)
    make_box("Kitchen_Fridge_Magnet2",
             (+4.6, counter_y - 0.335, 1.45),
             (0.04, 0.004, 0.03), COL_BOOK_BLUE)

    # ── Upper cabinets ──
    make_box("Kitchen_UpperCab",   # east of the back door, like the counter (2026-09-24)
             (+2.875, counter_y + 0.04, 1.95),
             (4.25, 0.40, 0.70), (0.78, 0.62, 0.46, 1.0))

    # ── Basil plant on the windowsill (THE one that's dying) ──
    bsl_x = +2.8  # under the kitchen window
    bsl_y = INTERIOR_Y_N - 0.16
    make_cyl("Kitchen_BasilPot",
             (bsl_x, bsl_y, 0.99),
             0.09, 0.10, (0.62, 0.40, 0.30, 1.0), segments=10)
    # Leaves — dying / yellow-green
    for i in range(5):
        ang = i * 1.257
        lx = bsl_x + math.cos(ang) * 0.05
        ly = bsl_y + math.sin(ang) * 0.04
        make_box(f"Kitchen_BasilLeaf_{i}",
                 (lx, ly, 1.10 + i * 0.02),
                 (0.06, 0.06, 0.02), COL_GREEN_DYING)
    # The basil's main stem
    make_cyl("Kitchen_BasilStem",
             (bsl_x, bsl_y, 1.06),
             0.008, 0.16, (0.40, 0.32, 0.16, 1.0), segments=4)

    # ── Mother's teacup — sits on the counter near the sink ──
    # (picked up and put down three times this week)
    tc_x, tc_y = +2.1, counter_y + 0.10
    # (pass 487) her mother's cup, not a ten-sided can: a footed bowl that
    # flares to a gold rim, a band of painted roses, a loop handle, on its
    # saucer (vol5 ch2 n7 frames it now)
    china = (0.95, 0.92, 0.88, 1.0)
    make_cyl("Kitchen_Teacup_Saucer",
             (tc_x, tc_y, 0.932),
             0.064, 0.006, (0.90, 0.86, 0.82, 1.0), segments=16)
    make_lathe("Kitchen_Teacup_Saucer_Rim", (tc_x, tc_y, 0.9345), [(0.060, 0.0), (0.0648, 0.0), (0.0648, 0.0025), (0.060, 0.0025)],
               (0.84, 0.68, 0.30, 1.0), segments=16, loop=True)   # a ring (a disc gilded the whole saucer)
    make_lathe("Kitchen_Teacup_Body", (tc_x, tc_y, 0.935),
               [(0.022, 0.0), (0.024, 0.006), (0.030, 0.016), (0.040, 0.034), (0.046, 0.050), (0.048, 0.058), (0.042, 0.056), (0.0, 0.050)],
               china, segments=16)
    make_lathe("Kitchen_Teacup_Rim", (tc_x, tc_y, 0.935 + 0.0555), [(0.0455, 0.0), (0.0490, 0.0), (0.0490, 0.0035), (0.0455, 0.0035)],
               (0.84, 0.68, 0.30, 1.0), segments=16, loop=True)
    make_lathe("Kitchen_Teacup_Roses", (tc_x, tc_y, 0.935 + 0.036), [(0.0418, 0.0), (0.0448, 0.0), (0.0448, 0.008), (0.0418, 0.008)],
               (0.86, 0.52, 0.58, 1.0), segments=16, loop=True)
    make_tube("Kitchen_Teacup_Handle", [(tc_x + 0.040, tc_y, 0.982), (tc_x + 0.060, tc_y, 0.980), (tc_x + 0.063, tc_y, 0.966),
                                        (tc_x + 0.054, tc_y, 0.956), (tc_x + 0.034, tc_y, 0.957)], 0.004, china)
    # Steam rising — a few tiny rising boxes
    for i in range(3):
        make_box(f"Kitchen_Teacup_Steam_{i}",   # named as steam, so the support gate reads it as vapour
                 (tc_x + (i - 1) * 0.02, tc_y, 1.04 + i * 0.04),
                 (0.012, 0.012, 0.015), (0.96, 0.96, 0.96, 0.6))

    # ── Small dining table in the kitchen area
    dt_x, dt_y = +2.5, +3.8
    make_box("Kitchen_DiningTable_Top",
             (dt_x, dt_y, 0.74),
             (1.20, 0.80, 0.04), (0.46, 0.32, 0.20, 1.0))
    for sx in (-1, +1):
        for sy in (-1, +1):
            make_cyl(f"Kitchen_DiningTable_Leg_{sx}_{sy}",
                     (dt_x + sx * 0.50, dt_y + sy * 0.32, 0.37),
                     0.024, 0.74, (0.32, 0.22, 0.14, 1.0))
    # One chair
    for sgn in (-1, +1):
        cy_pos = dt_y + sgn * 0.60
        make_box(f"Kitchen_Chair_{sgn}_Seat",
                 (dt_x, cy_pos, 0.46),
                 (0.42, 0.42, 0.04), (0.46, 0.32, 0.20, 1.0))
        make_box(f"Kitchen_Chair_{sgn}_Back",
                 (dt_x, cy_pos + sgn * 0.20, 0.78),
                 (0.42, 0.04, 0.60), (0.46, 0.32, 0.20, 1.0))
        for sx in (-1, +1):
            for sy in (-1, +1):
                make_cyl(f"Kitchen_Chair_{sgn}_Leg_{sx}_{sy}",
                         (dt_x + sx * 0.17, cy_pos + sy * 0.17, 0.23),
                         0.018, 0.46, (0.32, 0.22, 0.14, 1.0))

    # ── Fire escape ladder up to roof — on the east kitchen wall ──
    fe_x = INTERIOR_X_E - 0.06
    fe_y = +4.5
    make_box("Kitchen_FireEscape_Rail_L",
             (fe_x, fe_y - 0.25, (CEIL_Z + ROOF_Z) / 2.0 + 0.4),
             (0.04, 0.04, 4.00), COL_METAL_BLACK)
    make_box("Kitchen_FireEscape_Rail_R",
             (fe_x, fe_y + 0.25, (CEIL_Z + ROOF_Z) / 2.0 + 0.4),
             (0.04, 0.04, 4.00), COL_METAL_BLACK)
    for i in range(9):
        rz = 0.20 + i * 0.36
        make_box(f"Kitchen_FireEscape_Rung_{i}",
                 (fe_x, fe_y, rz),
                 (0.04, 0.50, 0.025), COL_METAL_BLACK)


# ════════════════════════════════════════════════════════════════
# STATION · THE BEDROOM
# Unmade bed, dresser with face-down picture, laundry pile.
# ════════════════════════════════════════════════════════════════
BED_CX, BED_CY = -3.0, +4.5


def build_bedroom():
    gauntlet_marker("Z_Bedroom", BED_CX, BED_CY, 3.4, 2.4, "II")

    # ── Bed — queen-size, unmade. Headboard against the north wall
    bd_x, bd_y = -3.0, +4.7
    # the shared bed, unmade — blanket heaped, one pillow (2026-09-07)
    from _props.furniture import make_bed
    make_bed("Bedroom_Bed", bd_x, bd_y, head="+Y", w=1.50, d=2.00, style="frame",
             frame_col=(0.36, 0.24, 0.16, 1.0), mattress_col=(0.92, 0.86, 0.74, 1.0),
             blanket_col=COL_FABRIC_SHEET, pillow_col=COL_TRIM_WHITE, pillows=1, made=False, headboard=False)
    make_box("Bedroom_Bed_Headboard",
             (bd_x, bd_y + 0.99, 0.725),   # floor to 1.45, against the mattress (2026-09-23: it hung 11 cm over the legs)
             (1.50, 0.10, 1.45), (0.32, 0.22, 0.14, 1.0))

    # ── Dresser — against the WEST wall, drawers facing EAST into the
    #    aisle beside the bed. (2026-10-02, the Deck: "her room still
    #    isn't designed practically, the wardrobe/drawer at the foot of
    #    the bed can't open" — it sat at the bed's foot with its drawers
    #    14 cm from the mid-wall at Y=3.) 71 cm of floor between the
    #    drawer fronts and the bed's west edge.
    dr_x, dr_y = -4.63, +3.95      # back face 2 cm off the wall (the overlap gate caught it 7 cm in)
    make_box("Bedroom_Dresser_Body",
             (dr_x, dr_y, 0.50),
             (0.50, 1.40, 1.00), (0.32, 0.20, 0.14, 1.0))
    # Drawers (3 drawers, on the east face)
    for i in range(3):
        dz = 0.20 + i * 0.30
        make_box(f"Bedroom_Dresser_Drawer_{i}_Front",
                 (dr_x + 0.26, dr_y, dz),
                 (0.02, 1.32, 0.24), (0.40, 0.28, 0.18, 1.0))
        make_box(f"Bedroom_Dresser_Knob_{i}_L",
                 (dr_x + 0.27, dr_y - 0.30, dz),
                 (0.02, 0.04, 0.04), COL_METAL_BRASS)
        make_box(f"Bedroom_Dresser_Knob_{i}_R",
                 (dr_x + 0.27, dr_y + 0.30, dz),
                 (0.02, 0.04, 0.04), COL_METAL_BRASS)
    # The face-down picture (on the dresser's north end)
    make_box("Bedroom_Dresser_Picture",
             (dr_x, dr_y + 0.30, 1.005),
             (0.16, 0.22, 0.012), (0.32, 0.22, 0.14, 1.0))
    # Back of frame visible (face down)
    make_box("Bedroom_Dresser_PictureBack",
             (dr_x, dr_y + 0.30, 1.013),
             (0.14, 0.20, 0.002), (0.22, 0.16, 0.10, 1.0))

    # ── Laundry pile (MrMyst's last visit) — corner of the room
    lp_x, lp_y = -4.6, +5.5
    # Several small fabric chunks piled
    for i in range(6):
        ang = i * 1.05
        lx = lp_x + math.cos(ang) * 0.10
        ly = lp_y + math.sin(ang) * 0.08
        h = 0.10 + (i % 3) * 0.05
        tint = [COL_FABRIC_LINEN, COL_FABRIC_SHEET,
                (0.62, 0.32, 0.30, 1.0)][i % 3]
        make_box(f"Bedroom_Laundry_{i}",
                 (lx, ly, 0.05 + i * 0.04),
                 (0.30, 0.24, h), tint)

    # ── Bedside lamp on the dresser
    make_cyl("Bedroom_LampBase",
             (dr_x, dr_y - 0.45, 1.02),   # on the dresser's south end (2026-09-23: 2 cm over it)
             0.06, 0.04, COL_METAL_BRASS)
    make_cyl("Bedroom_LampPole",
             (dr_x, dr_y - 0.45, 1.14),
             0.012, 0.20, COL_METAL_BRASS)
    make_cyl("Bedroom_LampShade",
             (dr_x, dr_y - 0.45, 1.31),   # on the pole (2026-09-23: 3 cm down it)
             0.08, 0.14, (0.86, 0.78, 0.62, 1.0), segments=10)


# ════════════════════════════════════════════════════════════════
# STATION · THE BATHROOM
# Mirror over sink (whole — not the shard), medicine cabinet w/
# expired prescription. Small, west-side off the corridor.
# ════════════════════════════════════════════════════════════════
BATH_CX, BATH_CY = -3.75, +0.75


def build_bathroom():
    gauntlet_marker("Z_Bathroom", BATH_CX, BATH_CY, 1.8, 1.0, "II")

    # ── Sink + vanity (west wall)
    sn_x = INTERIOR_X_W + 0.40
    sn_y = +0.75
    make_box("Bathroom_Vanity",
             (sn_x, sn_y, 0.42),
             (0.60, 1.10, 0.84), (0.92, 0.86, 0.72, 1.0))
    make_box("Bathroom_Counter",
             (sn_x, sn_y, 0.86),
             (0.62, 1.12, 0.04), COL_TRIM_WHITE)
    make_box("Bathroom_SinkBasin",
             (sn_x, sn_y, 0.84),
             (0.40, 0.36, 0.06), COL_TRIM_WHITE)
    make_cyl("Bathroom_Faucet",
             (sn_x + 0.10, sn_y - 0.18, 0.96),
             0.014, 0.16, COL_METAL_BRASS, segments=8)
    # Mirror over sink (the WHOLE one)
    make_box("Bathroom_Mirror",
             (INTERIOR_X_W + 0.12, sn_y, 1.45),
             (0.04, 0.80, 0.70), (0.94, 0.96, 0.98, 1.0))
    make_box("Bathroom_Mirror_Frame",
             (INTERIOR_X_W + 0.11, sn_y, 1.45),
             (0.02, 0.84, 0.74), (0.42, 0.32, 0.20, 1.0))

    # Medicine cabinet (built into the wall behind/above the mirror)
    make_box("Bathroom_MedCab",
             (INTERIOR_X_W + 0.10, sn_y + 0.55, 1.50),
             (0.20, 0.30, 0.60), (0.32, 0.22, 0.14, 1.0))
    # Visible inside — an empty prescription bottle on the shelf
    # (a slightly orange tinted cylinder)
    make_cyl("Bathroom_Rx",
             (INTERIOR_X_W + 0.16, sn_y + 0.55, 1.46),
             0.020, 0.08, (0.78, 0.42, 0.22, 1.0), segments=8)

    # Toilet — south side of bathroom
    tlt_x, tlt_y = -3.50, +0.25   # (2026-12-20, fit: was x -2.95, the bowl stood 30 cm inside the tub; now 5 cm west of it, still on the south side)
    make_box("Bathroom_Toilet_Tank",
             (tlt_x, tlt_y, 0.795),
             (0.40, 0.20, 0.59), COL_TRIM_WHITE)      # down onto the bowl
    make_box("Bathroom_Toilet_Bowl",
             (tlt_x, tlt_y + 0.30, 0.32),
             (0.40, 0.50, 0.36), COL_TRIM_WHITE)
    # (2026-12-21) the pedestal: the bowl's foot stood 12 cm over the tile with
    # nothing under it (support_audit, once the audits measured this house again)
    make_box("Bathroom_Toilet_Pedestal", (tlt_x, tlt_y + 0.32, 0.018 + 0.061), (0.24, 0.32, 0.122), COL_TRIM_WHITE)

    # Tub — full east side of bathroom
    tb_x, tb_y = -2.9, +1.10   # clear of the bath partition (2026-09-24: 10 cm into it)
    make_box("Bathroom_Tub_Body",
             (tb_x, tb_y, 0.30),
             (0.70, 1.20, 0.60), COL_TRIM_WHITE)
    make_box("Bathroom_Tub_Interior",
             (tb_x, tb_y, 0.38),
             (0.55, 1.05, 0.48), (0.84, 0.82, 0.80, 1.0))

    # Towel
    make_box("Bathroom_Towel",
             (sn_x, sn_y + 0.45, 0.89),   # folded on the counter's top (2026-09-22: 20 cm over it)
             (0.20, 0.30, 0.02), (0.42, 0.62, 0.66, 1.0))


# ════════════════════════════════════════════════════════════════
# STATION · THE STORAGE CLOSET
# 5 boxes of Pomegranate Hour material. Closed since November.
# Behind the studio (south of studio, north of front porch).
# ════════════════════════════════════════════════════════════════
CL_CX, CL_CY = +0.4, +1.5


def build_storage_closet():
    gauntlet_marker("Z_StorageCloset", CL_CX, CL_CY, 1.8, 1.6, "II")

    # ── 5 stacked boxes, dusty, labeled POMEGRANATE HOUR ──
    bx_y = +1.5
    layout = [
        (-0.5, +1.3, 0.45, 0.45, 0.50),   # floor to 0.50, under the top row (2026-09-23: 2.5 cm up, 5 cm under it)
        (+0.0, +1.3, 0.45, 0.45, 0.50),
        (+0.5, +1.3, 0.45, 0.45, 0.50),
        (-0.2, +1.3, 0.45, 0.40, 0.40),   # stacked on row 1
        (+0.3, +1.3, 0.40, 0.40, 0.40),
    ]
    z_offsets = [0.25, 0.25, 0.25, 0.70, 0.70]
    for i, ((px, py, w, d, h), z) in enumerate(zip(layout, z_offsets)):
        make_box(f"Closet_PHBox_{i}",
                 (px, py, z), (w, d, h),
                 (0.62, 0.50, 0.32, 1.0))   # darker than living-room boxes (dust)
        # Tape strip on lid
        make_box(f"Closet_PHBox_{i}_Tape",
                 (px, py, z + h / 2 + 0.001),
                 (0.06, d - 0.10, 0.002), COL_PAPER)
        # Faded label
        make_box(f"Closet_PHBox_{i}_Label",
                 (px - 0.16, py - d / 2 - 0.001, z),
                 (0.20, 0.001, 0.06), COL_PAPER_DARK)
    # A few hard drives stacked on top of the boxes
    for i in range(3):
        make_box(f"Closet_HD_{i}",
                 (+0.2, +1.4, 0.918 + i * 0.03),   # on box 4's lid tape (2026-09-22: 3 cm of air)
                 (0.15, 0.20, 0.03), (0.20, 0.20, 0.22, 1.0))
    # Cassette tapes — a small pile
    for i in range(5):
        make_box(f"Closet_Tape_{i}",
                 (-0.40 + i * 0.08, +1.45, 0.910),   # on box 3's lid
                 (0.07, 0.10, 0.014), (0.18, 0.16, 0.16, 1.0))
    # A disc case — the never-finished pilot episode
    make_box("Closet_DiscCase",
             (+0.42, +1.40, 0.910),   # on box 4's lid (2026-09-22: it hung past the boxes at y 1.7)
             (0.13, 0.14, 0.014), (0.10, 0.10, 0.12, 1.0))
    make_box("Closet_DiscCase_Label",
             (+0.42, +1.40, 0.9175),
             (0.10, 0.10, 0.001), COL_PAPER)

    # (the slatted closet door that closed the studio doorway: removed
    # 2026-10-05 with the closet's walls — the doorway is open)


# ════════════════════════════════════════════════════════════════
# STATION · THE PORCH
# 2 wicker chairs (one missing left arm), ashtray, unhung wind
# chime. Front of bungalow, south of front door.
# ════════════════════════════════════════════════════════════════
PORCH_CX, PORCH_CY = 0.0, -1.2


def build_porch():
    # Porch deck
    make_box("Porch_Deck",
             (0.0, -1.2, 0.05),
             (8.0, 2.4, 0.10), (0.42, 0.30, 0.18, 1.0))
    # Porch deck planks
    for i in range(-3, 4):
        x = i * 1.0
        make_box(f"Porch_Plank_{i}",
                 (x, -1.2, 0.105),
                 (0.05, 2.40, 0.01), (0.28, 0.20, 0.12, 1.0))
    # Porch roof (covered porch — supports drop down)
    make_box("Porch_Roof",
             (0.0, -1.2, 2.60),
             (8.4, 2.6, 0.08), COL_WALL_OUTER)
    # Porch roof slope (front edge slightly lower)
    make_box("Porch_Roof_FrontEdge",
             (0.0, -2.40, 2.40),
             (8.6, 0.06, 0.30), (0.42, 0.32, 0.22, 1.0))
    # Porch posts
    for x in (-3.8, +3.8):
        make_box(f"Porch_Post_{int(x*10)}",
                 (x, -2.30, 1.30),
                 (0.16, 0.16, 2.60), COL_DOORFRAME)

    # Gauntlet marker on porch
    gauntlet_marker("Z_Porch", PORCH_CX, PORCH_CY, 2.4, 1.6, "II", floor_top=0.10)

    # ── Two wicker chairs, one missing left arm ──
    # Chair A (west — has both arms)
    ax, ay = -1.6, -1.4
    make_box("Porch_ChairA_Seat",
             (ax, ay, 0.42),
             (0.55, 0.55, 0.06), COL_WICKER)
    make_box("Porch_ChairA_Back",
             (ax, ay + 0.24, 0.82),
             (0.55, 0.06, 0.70), COL_WICKER)
    make_box("Porch_ChairA_ArmL",
             (ax - 0.28, ay, 0.62),
             (0.05, 0.50, 0.30), COL_WICKER)
    make_box("Porch_ChairA_ArmR",
             (ax + 0.28, ay, 0.62),
             (0.05, 0.50, 0.30), COL_WICKER)
    for sx in (-1, +1):
        for sy in (-1, +1):
            make_cyl(f"Porch_ChairA_Leg_{sx}_{sy}",
                     (ax + sx * 0.22, ay + sy * 0.22, 0.21),
                     0.018, 0.42, (0.42, 0.32, 0.20, 1.0))
    # Chair B (east — MISSING LEFT ARM)
    bx, by = +1.4, -1.4
    make_box("Porch_ChairB_Seat",
             (bx, by, 0.42),
             (0.55, 0.55, 0.06), COL_WICKER)
    make_box("Porch_ChairB_Back",
             (bx, by + 0.24, 0.82),
             (0.55, 0.06, 0.70), COL_WICKER)
    # NOTE: only right arm. The flavor's "missing left arm" — the
    # left arm rest is gone (the snapped wicker).
    make_box("Porch_ChairB_ArmR",
             (bx + 0.28, by, 0.62),
             (0.05, 0.50, 0.30), COL_WICKER)
    # A broken stump where the left arm used to be
    make_box("Porch_ChairB_ArmL_Broken",
             (bx - 0.28, by + 0.16, 0.62),
             (0.05, 0.08, 0.10), (0.46, 0.32, 0.20, 1.0))
    for sx in (-1, +1):
        for sy in (-1, +1):
            make_cyl(f"Porch_ChairB_Leg_{sx}_{sy}",
                     (bx + sx * 0.22, by + sy * 0.22, 0.21),
                     0.018, 0.42, (0.42, 0.32, 0.20, 1.0))

    # ── Ashtray on a small side table between the chairs ──
    st_x, st_y = +0.0, -1.4
    # 2026-08 tail pass: the WATERING CAN by the porch steps.
    make_cyl("Porch_WateringCan_Body", (2.6, -1.7, 0.20), 0.14, 0.28, (0.42, 0.52, 0.44, 1.0), segments=10)
    make_cyl("Porch_WateringCan_Spout", (2.82, -1.62, 0.24), 0.02, 0.30, (0.38, 0.48, 0.40, 1.0),
             axis='X', segments=6)
    make_box("Porch_WateringCan_Handle", (2.6, -1.85, 0.34), (0.12, 0.02, 0.03), (0.38, 0.48, 0.40, 1.0))
    make_cyl("Porch_SideTable_Top",
             (st_x, st_y, 0.56),
             0.20, 0.02, (0.32, 0.22, 0.14, 1.0))
    make_cyl("Porch_SideTable_Pedestal",
             (st_x, st_y, 0.28),
             0.05, 0.50, (0.42, 0.30, 0.18, 1.0))
    # Ashtray itself — small glass dish, EMPTY
    make_cyl("Porch_Ashtray",
             (st_x, st_y, 0.58),
             0.08, 0.014, (0.78, 0.82, 0.86, 0.6), segments=10)

    # ── Wind chime — UNHUNG, lying coiled on the porch floor by
    # the east post (the flavor: "have not, in two years, hung")
    wc_x, wc_y = +3.4, -1.8
    make_box("Porch_WindChime_Hub",
             (wc_x, wc_y, 0.12),
             (0.10, 0.10, 0.04), (0.62, 0.46, 0.22, 1.0))
    # Coiled string (folded)
    for i in range(4):
        make_box(f"Porch_WindChime_Pipe_{i}",
                 (wc_x + i * 0.04 - 0.06, wc_y - 0.10, 0.10),
                 (0.02, 0.18, 0.04), COL_METAL_BRASS)


# ════════════════════════════════════════════════════════════════
# STATION · THE BACK YARD
# Dying garden, rosemary (alive), basil bed with tomatoes (against
# canon — second August in a row).
# ════════════════════════════════════════════════════════════════
YARD_CX, YARD_CY = 0.0, +8.0


def build_back_yard():
    # Yard ground
    make_box("Yard_Ground",
             (0.0, +8.0, -0.02),
             (10.0, 4.0, 0.04), (0.36, 0.40, 0.22, 1.0))
    # Patchier dying turf — overlapping darker patches
    for i in range(6):
        ang = i * 1.05
        yx = math.cos(ang) * 3.0
        yy = +7.5 + math.sin(ang) * 1.2
        make_box(f"Yard_PatchDying_{i}",
                 (yx, yy, 0.0025),                 # (pass 386) on the lawn: at -0.01 the dying patches were under it
                 (1.20, 0.80, 0.004), (0.48, 0.44, 0.22, 1.0))
    # Back fence
    make_box("Yard_Fence_N",
             (0.0, +10.0, 0.85),
             (10.0, 0.08, 1.70), (0.62, 0.46, 0.28, 1.0))
    for i in range(-4, 5):
        x = i * 1.0
        make_box(f"Yard_FencePost_{i}",
                 (x, +10.0, 0.85),
                 (0.10, 0.10, 1.80), (0.42, 0.30, 0.18, 1.0))
    # Side fences (east/west)
    for sgn in (-1, +1):
        make_box(f"Yard_Fence_E{sgn:+d}",
                 (sgn * 5.0, +8.0, 0.85),
                 (0.08, 4.0, 1.70), (0.62, 0.46, 0.28, 1.0))

    # Gauntlet marker
    gauntlet_marker("Z_BackYard", YARD_CX, YARD_CY, 3.0, 2.0, "II", floor_top=0.0)   # the lawn

    # ── Rosemary bush (alive, scruffy) ──
    rsm_x, rsm_y = +3.2, +7.6
    for i in range(7):
        ang = i * 0.90
        lx = rsm_x + math.cos(ang) * 0.18
        ly = rsm_y + math.sin(ang) * 0.16
        make_box(f"Yard_Rosemary_Bunch_{i}",
                 (lx, ly, 0.16),
                 (0.18, 0.18, 0.30), COL_GREEN_HERB)
    # Woody stem at center
    make_cyl("Yard_Rosemary_Stem",
             (rsm_x, rsm_y, 0.10),
             0.04, 0.20, (0.32, 0.22, 0.14, 1.0), segments=6)

    # ── Basil bed (against canon, second August in a row,
    # planted tomatoes here too) ──
    # Raised bed frame
    bb_x, bb_y = -2.8, +7.6
    for sgn, axis in [(-1, 'x'), (+1, 'x'), (-1, 'y'), (+1, 'y')]:
        if axis == 'x':
            make_box(f"Yard_BasilBed_Frame_x{sgn:+d}",
                     (bb_x + sgn * 0.80, bb_y, 0.10),
                     (0.05, 1.40, 0.20), (0.42, 0.30, 0.18, 1.0))
        else:
            make_box(f"Yard_BasilBed_Frame_y{sgn:+d}",
                     (bb_x, bb_y + sgn * 0.70, 0.10),
                     (1.65, 0.05, 0.20), (0.42, 0.30, 0.18, 1.0))
    # Soil inside
    make_box("Yard_BasilBed_Soil",
             (bb_x, bb_y, 0.06),
             (1.50, 1.30, 0.10), COL_SOIL)
    # Basil plants (the canon row — yard ones look HEALTHIER than
    # the kitchen one)
    for i in range(4):
        bx2 = bb_x - 0.60 + i * 0.40
        # Tuft of leaves
        for j in range(4):
            ang = j * 1.57
            lx = bx2 + math.cos(ang) * 0.06
            ly = bb_y - 0.25 + math.sin(ang) * 0.05
            make_box(f"Yard_BasilBed_Leaf_{i}_{j}",
                     (lx, ly, 0.20),
                     (0.06, 0.06, 0.04), COL_GREEN_LEAF)
        # Stem
        make_cyl(f"Yard_BasilBed_Stem_{i}",
                 (bx2, bb_y - 0.25, 0.14),
                 0.008, 0.10, (0.30, 0.22, 0.14, 1.0), segments=4)
    # Tomato cage(s) — 2 cages with one fruit each, against canon
    for i in range(2):
        tc_x = bb_x - 0.40 + i * 0.80
        tc_y = bb_y + 0.20
        # 3-ring tomato cage frame
        for ring_z in (0.20, 0.40, 0.60):
            for j in range(6):
                ang = j * 1.047
                px = tc_x + math.cos(ang) * 0.16
                py = tc_y + math.sin(ang) * 0.16
                # Hexagonal vertical posts at this ring
                if ring_z == 0.20:
                    make_cyl(f"Yard_TomatoCage_{i}_Post_{j}",
                             (px, py, 0.40), 0.005, 0.80,
                             COL_METAL_STEEL, segments=4)
            # ring itself
            make_cyl(f"Yard_TomatoCage_{i}_Ring_{ring_z}",
                     (tc_x, tc_y, ring_z), 0.18, 0.01,
                     COL_METAL_STEEL, segments=10)
        # The single tomato — bright red
        make_cyl(f"Yard_Tomato_{i}",
                 (tc_x, tc_y + 0.04, 0.36),
                 0.05, 0.08, COL_TOMATO, segments=10)
        # Plant body — green leaves around the cage
        for j in range(3):
            make_box(f"Yard_TomatoLeaves_{i}_{j}",
                     (tc_x + (j - 1) * 0.10, tc_y, 0.36),
                     (0.10, 0.20, 0.18), COL_GREEN_LEAF)

    # ── Back gate — west end of fence ──
    make_box("Yard_BackGate",
             (-4.4, +10.0, 0.85),
             (0.80, 0.06, 1.50), (0.42, 0.30, 0.18, 1.0))
    make_box("Yard_BackGate_Hinge",
             (-4.04, +10.04, 1.20),
             (0.04, 0.10, 0.08), COL_METAL_BLACK)
    # Sign on gate (the welcome mat counterpart — none here)

    # A single bird-bath in the center of the back yard
    make_cyl("Yard_BirdBath_Base",
             (0.0, +8.5, 0.20),
             0.10, 0.40, (0.62, 0.60, 0.56, 1.0))
    make_cyl("Yard_BirdBath_Bowl",
             (0.0, +8.5, 0.42),   # on the pedestal (2026-09-22: 4 cm up)
             0.32, 0.04, (0.74, 0.72, 0.66, 1.0), segments=12)
    # Water in the bowl
    make_cyl("Yard_BirdBath_Water",
             (0.0, +8.5, 0.45),
             0.28, 0.01, (0.42, 0.58, 0.66, 0.8), segments=12)


# ════════════════════════════════════════════════════════════════
# THRESHOLDS — front door already built in shell. Roof access.
# ════════════════════════════════════════════════════════════════
def build_roof_features():
    """Mark the ROOF threshold and add a small skylight + chimney
    on the flat roof so the player has things to read up there."""
    # (pass 386) ON THE ROOF. It was painted at floor height — under the
    # hardwood of the room below — and has never been on the roof.
    gauntlet_marker("Z_Roof", -1.0, +1.0, 2.0, 1.5, "II", floor_top=ROOF_Z + 0.05)
    # Skylight — a glass panel over the kitchen
    make_box("Roof_Skylight_Frame",
             (+2.8, +4.0, ROOF_Z + 0.10),
             (1.00, 1.20, 0.06), COL_METAL_BLACK)
    make_box("Roof_Skylight_Glass",
             (+2.8, +4.0, ROOF_Z + 0.13),
             (0.88, 1.08, 0.02), (0.42, 0.58, 0.74, 0.75))
    # Chimney
    make_box("Roof_Chimney_Body",
             (-3.0, +3.5, ROOF_Z + 0.50),
             (0.50, 0.40, 1.00), (0.48, 0.36, 0.28, 1.0))
    make_box("Roof_Chimney_Cap",
             (-3.0, +3.5, ROOF_Z + 1.04),
             (0.58, 0.48, 0.04), (0.32, 0.24, 0.18, 1.0))
    # Solar panel — small one, dirty (Elicia's '21 install)
    make_box("Roof_SolarPanel",
             (-1.5, +4.0, ROOF_Z + 0.18),
             (1.40, 1.00, 0.04), (0.18, 0.20, 0.30, 1.0))
    # A folding chair Elicia leaves up here (the wide-shot vantage)
    fc_x, fc_y = +1.0, +1.5
    make_box("Roof_FoldChair_Seat",
             (fc_x, fc_y, ROOF_Z + 0.50),
             (0.42, 0.42, 0.04), (0.42, 0.30, 0.18, 1.0))
    make_box("Roof_FoldChair_Back",
             (fc_x, fc_y + 0.20, ROOF_Z + 0.85),
             (0.42, 0.04, 0.66), (0.42, 0.30, 0.18, 1.0))
    for sx in (-1, +1):
        for sy in (-1, +1):
            make_cyl(f"Roof_FoldChair_Leg_{sx}_{sy}",
                     (fc_x + sx * 0.18, fc_y + sy * 0.18,
                      ROOF_Z + 0.25),
                     0.014, 0.50, COL_METAL_BLACK)


# ════════════════════════════════════════════════════════════════
# EXPORT
# ════════════════════════════════════════════════════════════════
def export_glb():
    out_dir = os.path.normpath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     OUTPUT_DIR))
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, OUTPUT_NAME)

    print(f"\n[build_bungalow] exporting to {out_path}")
    print(f"[build_bungalow] scene objects: "
          f"{len(bpy.context.scene.objects)}")

    # (pass 379) every closed shell wound inward is turned outward at this
    # last step: wheels, ferns, roofs, berms (see turn_closed_meshes_outward)
    from _props.geometry import turn_closed_meshes_outward
    turn_closed_meshes_outward()
    bpy.ops.object.select_all(action='SELECT')
    base = {
        'filepath': out_path, 'export_format': 'GLB',
        'use_selection': False, 'export_apply': True,
        'export_lights': False, 'export_cameras': False,
    }
    rna = bpy.ops.export_scene.gltf.get_rna_type()
    legacy = {}
    if 'export_colors' in rna.properties:
        legacy['export_colors'] = True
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
    if 'export_normals' in rna.properties:
        legacy['export_normals'] = True

    try:
        result = bpy.ops.export_scene.gltf(**base, **legacy)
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
        print(f"[build_bungalow] export result: {result}")
    except Exception as e:
        print(f"[build_bungalow] ✗ EXPORT FAILED: {e}")
        import traceback
        traceback.print_exc()
        raise

    if os.path.exists(out_path):
        size = os.path.getsize(out_path)
        print(f"[build_bungalow] ✓ wrote {out_path} ({size} bytes)")


def build_priestess_dressing():
    """Scene-description specifics from the Priestess scenarios
    (broken_glass_fractal, packing, the_comforting_void) that the
    generic builders don't cover. Always present in the GLB.

    Adds:
      · The CRT monitor on the editing desk showing Anya (broken_glass:
        "Anya is on the editing screen"). Beige case + dark screen
        + a small face-silhouette on the screen to anchor "Anya".
      · A second smaller monitor next to it showing John's email window
        (broken_glass: "John's email window is open"). Two CRTs side
        by side on the editing desk.
      · The Master Reel — a reel-to-reel tape deck on the editing
        desk (broken_glass / comforting_void: "Master Reel at 2/3").
      · A pager / phone on the desk with a printed text stream (broken_
        glass: "Mackenzie has been on text for an hour").
      · The basil plant getting two visibly-yellow leaves stuck
        on (broken_glass: "two yellow leaves"). Adds two small
        yellow-green box "leaves" to the existing dying-basil
        in the kitchen window.
      · A small wall-mounted PH-tapes label on the storage closet
        door (the_comforting_void: "the PH tapes are pullable from
        this scenario").
    """
    # ── Editing desk location (matches build_studio_and_editing_desk).
    desk_cx = STUDIO_CX + 0.5
    desk_cy = STUDIO_CY - 0.6
    desk_top_z = 0.74

    # ── Two CRT monitors side by side ──
    # Left (the bigger one) — Anya's editing screen
    anya_cx = desk_cx - 0.32
    anya_cy = desk_cy - 0.04
    # Beige case body
    make_box("Priestess_AnyaMonitor_Case",
             (anya_cx, anya_cy, desk_top_z + 0.18),
             (0.38, 0.36, 0.36),
             (0.86, 0.82, 0.74, 1.0))   # period-correct beige
    # Dark glass screen (slightly forward of the case)
    make_box("Priestess_AnyaMonitor_Screen",
             (anya_cx, anya_cy - 0.18, desk_top_z + 0.20),
             (0.30, 0.02, 0.24),
             (0.10, 0.10, 0.12, 1.0))
    # Anya's face — a small silhouette on the screen. A peach-toned
    # oval-ish box for the face + two dark dots for eyes.
    make_box("Priestess_AnyaMonitor_Face",
             (anya_cx, anya_cy - 0.181 - 0.0121, desk_top_z + 0.21),
             (0.14, 0.005, 0.16),
             (0.72, 0.60, 0.48, 1.0))
    for sgn in (-1, +1):
        make_box("Priestess_AnyaMonitor_Eye_%+d" % sgn,
                 (anya_cx + sgn * 0.025, anya_cy - 0.182, desk_top_z + 0.24),
                 (0.014, 0.003, 0.014),
                 (0.18, 0.12, 0.10, 1.0))
    # Hint of a microphone pickup at the bottom of the screen
    make_box("Priestess_AnyaMonitor_MicHint",
             (anya_cx, anya_cy - 0.182 - 0.0101, desk_top_z + 0.15),
             (0.04, 0.003, 0.014),
             (0.32, 0.28, 0.22, 1.0))

    # Right (the smaller one) — John's email window
    john_cx = desk_cx + 0.28
    john_cy = desk_cy - 0.04
    make_box("Priestess_JohnMonitor_Case",
             (john_cx, john_cy, desk_top_z + 0.14),
             (0.28, 0.28, 0.28),
             (0.86, 0.82, 0.74, 1.0))
    make_box("Priestess_JohnMonitor_Screen",
             (john_cx, john_cy - 0.14, desk_top_z + 0.16),
             (0.22, 0.02, 0.18),
             (0.10, 0.10, 0.12, 1.0))
    # Email window — white panel with two text-line strips
    make_box("Priestess_JohnMonitor_EmailBg",
             (john_cx, john_cy - 0.141 - 0.0111, desk_top_z + 0.16),
             (0.18, 0.003, 0.13),
             (0.92, 0.92, 0.88, 1.0))
    for line in range(3):
        make_box("Priestess_JohnMonitor_EmailLine_%d" % line,
                 (john_cx, john_cy - 0.142, desk_top_z + 0.20 - line * 0.025),
                 (0.13, 0.003, 0.006),
                 (0.18, 0.18, 0.18, 1.0))

    # ── The Master Reel — reel-to-reel deck ──
    reel_cx = desk_cx - 0.04
    reel_cy = desk_cy + 0.30
    # Body
    make_box("Priestess_MasterReel_Body",
             (reel_cx, reel_cy, desk_top_z + 0.10),
             (0.46, 0.34, 0.20),
             (0.20, 0.18, 0.16, 1.0))
    # Two reel disks on top
    for sgn in (-1, +1):
        make_cyl("Priestess_MasterReel_Disk_%+d" % sgn,
                 (reel_cx + sgn * 0.14, reel_cy, desk_top_z + 0.22),
                 0.080, 0.020,
                 (0.78, 0.62, 0.42, 1.0),
                 segments=12, axis='Z')
        # Center spindle hub
        make_cyl("Priestess_MasterReel_Hub_%+d" % sgn,
                 (reel_cx + sgn * 0.14, reel_cy, desk_top_z + 0.232),
                 0.018, 0.012, COL_METAL_BLACK,
                 segments=6, axis='Z')
    # Small VU meter on the front face (cream rectangle)
    make_box("Priestess_MasterReel_VU",
             (reel_cx, reel_cy - 0.171, desk_top_z + 0.14),
             (0.12, 0.003, 0.06),
             (0.92, 0.88, 0.78, 1.0))

    # ── Pager + printed text stream (Mackenzie's hour of texts) ──
    pager_x = desk_cx + 0.18
    pager_y = desk_cy + 0.20
    # Pager body (small black brick)
    make_box("Priestess_Pager_Body",
             (pager_x, pager_y, desk_top_z + 0.012),
             (0.06, 0.10, 0.024),
             (0.10, 0.10, 0.12, 1.0))
    # Tiny LCD strip
    make_box("Priestess_Pager_LCD",
             (pager_x, pager_y, desk_top_z + 0.025),
             (0.05, 0.06, 0.002),
             (0.62, 0.86, 0.68, 1.0))   # phosphor-mint LCD
    # Printed text scroll spilling off the desk
    for s in range(4):
        make_box("Priestess_TextScroll_%d" % s,
                 (pager_x - 0.10, pager_y + 0.08 + s * 0.04, desk_top_z + 0.005),
                 (0.10, 0.04, 0.003),
                 (0.94, 0.92, 0.86, 1.0))
        # A thin black text line on each printed strip
        make_box("Priestess_TextScroll_Line_%d" % s,
                 (pager_x - 0.10, pager_y + 0.08 + s * 0.04, desk_top_z + 0.0065),
                 (0.08, 0.03, 0.0005),
                 (0.20, 0.18, 0.16, 1.0))

    # ── Two yellow leaves on the kitchen basil ──
    # The basil's existing geometry uses COL_GREEN_DYING. Two small
    # yellow-tinted boxes stuck on as the canonical "two yellow leaves."
    # The kitchen window where the basil dies — approximate location
    # from comments.
    basil_x = +2.8                  # THE basil (Kitchen_BasilPot): under the kitchen window
    basil_y = INTERIOR_Y_N - 0.16   # (2026-09-10: the fallen leaves were at (2.6, 1.4) — mid-kitchen floor)
    basil_z = 1.04                  # the pot's rim
    for li, (lx_off, ly_off, lz_off) in enumerate([
        (+0.04, +0.02, +0.106),   # on the stem's tip (2026-09-23: 2.4 cm off the plant)
        (-0.03, -0.02, +0.14),
    ]):
        make_box("Priestess_BasilYellowLeaf_%d" % li,
                 (basil_x + lx_off, basil_y + ly_off, basil_z + lz_off),
                 (0.05, 0.025, 0.012),
                 (0.86, 0.78, 0.32, 1.0))   # autumn-yellow

    # ── PH tapes label, masking tape on the front of the top Pomegranate
    # Hour box (2026-10-05: it was on the closet door, removed with the
    # closet; Closet_PHBox_3 at (-0.2, 1.3), its front face y 1.10)
    make_box("Priestess_PHTapes_Label", (-0.20, 1.0975, 0.80), (0.18, 0.005, 0.06),
             (0.92, 0.88, 0.72, 1.0))   # cream masking tape
    make_box("Priestess_PHTapes_Letters", (-0.20, 1.0945, 0.80), (0.14, 0.003, 0.012),
             (0.22, 0.18, 0.14, 1.0))




def build_packing_dressing():
    """Asset-improvement pass (2026-07-11): the living strip read as
    bare wall + one chair. Adds the mid-move clutter the Priestess
    prose lives in: a braided rug, taped box stacks, framed photos
    leaning face-to-wall, a rolled rug, packing tape on the side
    table, and a floor lamp beside the chair (its glow is an
    OmniLight3D in bungalow.tscn)."""
    cardboard = (0.55, 0.42, 0.26, 1.0)
    tape      = (0.72, 0.62, 0.40, 1.0)
    # Braided rug under the living strip
    # (pass 386) ON the floor (the hardwood's top is 0.015): at 0.008 the
    # braided rug lay inside the boards, only its inner ring showing
    make_cyl("LR_Rug", (-1.7, 1.35, 0.0215), 0.85, 0.012,
             (0.40, 0.28, 0.22, 1.0), segments=14)
    make_cyl("LR_Rug_Ring", (-1.7, 1.35, 0.0305), 0.62, 0.008,
             (0.30, 0.20, 0.18, 1.0), segments=14)
    # Two more box stacks south of the chair (by the front window)
    # (draft N+1: north of the chair by the west wall — at (-1.55, 0.45)
    # the stack stood inside the reading chair)
    make_box("LR_Box_6", (-1.25, 2.55, 0.24), (0.48, 0.42, 0.48), cardboard)
    make_box("LR_Box_7", (-1.25, 2.55, 0.66), (0.42, 0.38, 0.36), cardboard)
    make_box("LR_Box_7_Tape", (-1.25, 2.55, 0.845), (0.44, 0.10, 0.012), tape)
    make_box("LR_Box_8", (-2.15, 2.55, 0.21), (0.44, 0.40, 0.42), cardboard)
    # Framed photos leaning face-to-wall (west wall, packed away)
    for i in range(3):
        make_box(f"LR_Frame_{i}", (-2.42 + i * 0.035, 2.30 + i * 0.06, 0.28),
                 (0.03, 0.42 - i * 0.06, 0.55 - i * 0.08),
                 (0.30 + i * 0.05, 0.24 + i * 0.04, 0.18, 1.0))
    # Rolled rug leaning in the SW corner (2026-12-18: into the corner and
    # 1.1 m, clear of the first poster's lower edge at 1.18)
    make_cyl("LR_RolledRug", (-2.36, 0.20, 0.55), 0.11, 1.1,
             (0.46, 0.34, 0.24, 1.0), segments=8)
    # Packing tape roll + marker on the side table
    # (2026-12-18) with the side table, a metre south (out of the bathroom door's gap)
    make_cyl("LR_TapeRoll", (-2.27, 0.72, 0.67), 0.06, 0.04, tape, segments=8)
    make_box("LR_Marker", (-2.07, 0.85, 0.655), (0.12, 0.03, 0.025),
             (0.12, 0.12, 0.14, 1.0))
    # Floor lamp beside the chair (glow = FloorLampGlow in the tscn)
    # (draft N+1: its own names — it shared LR_FloorLamp_* with the
    # chair's lamp — and a profile)
    # (2026-12-18, the Deck: "pictures not being visible") at (-2.3, 0.9) it
    # stood 13 cm off the west wall square in front of Elicia's two film
    # posters (y 0.52-0.98 and 1.15-1.55): its shade and pole crossed both,
    # in the room and in the LOOK. Behind the chair's NW corner now, half a
    # metre off the wall, clear of the posters and short of the side table.
    lx, ly = -1.88, 1.44
    make_lathe("LR_FloorLamp2_Base", (lx, ly, 0.0), [(0.16, 0.0), (0.16, 0.03), (0.07, 0.05), (0.022, 0.06), (0.02, 0.08)], (0.20, 0.18, 0.16, 1.0), segments=10)
    make_cyl("LR_FloorLamp2_Pole", (lx, ly, 0.76), 0.02, 1.36,
             (0.26, 0.22, 0.18, 1.0), segments=6)
    make_lathe("LR_FloorLamp2_Shade", (lx, ly, 1.44), [(0.10, 0.0), (0.16, 0.24), (0.0, 0.24)], (0.88, 0.76, 0.52, 1.0), segments=12)




def build_filmmaker_dressing():
    """Asset pass 2 (user: 'not just boxes'). Compound props that say
    ELICIA specifically: her camera on a tripod and a ring light in
    the studio pocket, wine bottles by the kitchen counter's tarot
    corner, sagging string lights along the living wall (glow =
    StringLightsGlow omni in bungalow.tscn), and two film posters on
    the bathroom partition — face-level color-block art, not crates."""
    import math as _m
    black = (0.14, 0.14, 0.15, 1.0)
    alu   = (0.55, 0.56, 0.58, 1.0)
    # ── Camera tripod (splayed legs + hub + camera + lens) ──
    tx, ty = 2.35, 0.72
    for i in range(3):
        a = i * 2.094 + 0.5
        lx, ly = tx + 0.20 * _m.cos(a), ty + 0.20 * _m.sin(a)
        make_cyl(f"Tripod_Leg_{i}", (lx, ly, 0.55), 0.016, 1.10, alu, segments=5)
        make_cyl(f"Tripod_Foot_{i}", (lx, ly, 0.015), 0.035, 0.03, black, segments=5)
    make_cyl("Tripod_Hub", (tx, ty, 1.12), 0.22, 0.06, black, segments=6)   # a plate the three legs meet (2026-09-22: a puck between them)
    make_box("Tripod_CamBody", (tx, ty, 1.22), (0.24, 0.16, 0.14), black)
    make_cyl("Tripod_CamLens", (tx, ty - 0.14, 1.22), 0.05, 0.10,
             (0.10, 0.10, 0.12, 1.0), segments=8, axis='Y')
    make_cyl("Tripod_CamLensGlass", (tx, ty - 0.195, 1.22), 0.038, 0.01,
             (0.28, 0.34, 0.44, 1.0), segments=8, axis='Y')
    # ── Ring light on a stand beside it ──
    rx, ry = 2.85, 0.78
    make_cyl("RingLight_Base", (rx, ry, 0.02), 0.14, 0.04, black, segments=8)
    make_cyl("RingLight_Pole", (rx, ry, 0.72), 0.015, 1.40, alu, segments=5)
    make_cyl("RingLight_Ring", (rx, ry - 0.03, 1.48), 0.24, 0.045,
             (0.95, 0.92, 0.82, 1.0), segments=12, axis='Y')
    make_cyl("RingLight_RingHole", (rx, ry - 0.033, 1.48), 0.16, 0.052,
             (0.20, 0.20, 0.22, 1.0), segments=12, axis='Y')
    # ── Wine bottles at the counter's tarot corner ──
    # (2026-09-24: the counter now starts at x 0.75, east of the back door)
    for i, (bx, col) in enumerate([(0.90, (0.16, 0.26, 0.18, 1.0)),
                                   (1.07, (0.30, 0.16, 0.12, 1.0)),
                                   (1.25, (0.18, 0.28, 0.20, 1.0))]):
        by = 5.55 + 0.08 * (i % 2)
        make_cyl(f"WineBottle_{i}", (bx, by, 1.07), 0.045, 0.28, col, segments=7)
        make_cyl(f"WineBottle_{i}_Neck", (bx, by, 1.26), 0.016, 0.11, col, segments=6)
        make_cyl(f"WineBottle_{i}_Foil", (bx, by, 1.315), 0.018, 0.025,
                 (0.55, 0.20, 0.18, 1.0) if i != 1 else (0.60, 0.55, 0.30, 1.0),
                 segments=6)
    # ── String lights sagging along the living wall (glow in tscn) ──
    # (2026-09-22: eight level cord stubs each touched only its higher
    # bulb, and the string hung 4 cm off the wall — one sagging cord
    # now, hooked to the bath partition at one end and the south wall
    # at the other)
    n_bulb = 9
    pts = []
    for i in range(n_bulb):
        t = i / float(n_bulb - 1)
        ly = 0.35 + t * 2.5
        lz = 2.32 - 0.28 * _m.sin(_m.pi * t)
        pts.append((-2.38, ly, lz))
        make_cyl(f"StringLight_Bulb_{i}", (-2.38, ly, lz - 0.035), 0.028, 0.055,
                 (0.96, 0.86, 0.55, 1.0), segments=5)
    make_tube("StringLight_Cord", pts, 0.006, (0.10, 0.10, 0.10, 1.0), segments=3)
    make_cyl("StringLight_Hook_0", (-2.42, 0.35, 2.32), 0.006, 0.07, (0.30, 0.30, 0.32, 1.0), segments=4, axis='X')
    make_cyl("StringLight_Hook_1", (-2.38, 2.90, 2.32), 0.006, 0.10, (0.30, 0.30, 0.32, 1.0), segments=4, axis='Y')
    # ── Two film posters on the bathroom partition (east face) ──
    # (2026-12-18, the Deck: "those posters aren't positioned right at all
    # on the wall") the partition (Wall_NS_Bath) runs y 0-1.5, its face clear
    # from the south wall's 0.10; the second poster ran to 1.55, past the
    # wall's end into the bathroom door's gap, the first hung lower than the
    # second, and the floor lamp stood in front of both. Now both inside the
    # face with their tops level at 1.92 m, a hand's gap between them, the
    # lamp behind the chair and the rolled rug in the corner.
    posters = [
        (0.52, 1.55, 0.46, 0.66, [(0.16, 0.10, 0.22, 1.0), (0.72, 0.30, 0.20, 1.0),
                                  (0.88, 0.78, 0.52, 1.0)]),
        (1.10, 1.63, 0.40, 0.58, [(0.10, 0.16, 0.20, 1.0), (0.30, 0.55, 0.60, 1.0),
                                  (0.85, 0.85, 0.80, 1.0)]),
    ]
    for pi, (py, pz, w, h, cols) in enumerate(posters):
        make_box(f"Poster_{pi}_Bg", (-2.435, py, pz), (0.012, w, h), cols[0])
        make_box(f"Poster_{pi}_Band", (-2.428, py, pz - h * 0.18), (0.012, w * 0.86, h * 0.30), cols[1])
        make_box(f"Poster_{pi}_Sun", (-2.428, py + w * 0.18, pz + h * 0.26), (0.012, w * 0.30, h * 0.20), cols[2])
        make_box(f"Poster_{pi}_Title", (-2.426, py, pz + h * 0.40), (0.012, w * 0.70, 0.035), cols[2])




def build_desk_tech_and_tea():
    """Asset pass 3: the humming hard drives from the prose (a
    staggered stack with status LEDs and a cable run off the desk
    edge), a fanned tarot spread on the side table, and the
    mother's teacup — handle and saucer, mid-abandonment."""
    dz = 0.74
    # Hard-drive stack, staggered, with LEDs
    # (draft N+1: on the floor under the desk's east end — at (4.18,
    # 1.62) the stack hung half off the desk's north edge)
    for i, (ox, oy) in enumerate([(0.0, 0.0), (0.03, -0.02), (-0.02, 0.03)]):
        hz = 0.033 + i * 0.075
        make_box(f"Desk_HDD_{i}", (4.15 + ox, 1.20 + oy, hz),
                 (0.13, 0.21, 0.065), (0.16 + 0.03 * i, 0.17, 0.19, 1.0))
        make_box(f"Desk_HDD_{i}_LED", (4.085 + ox, 1.11 + oy, hz),
                 (0.012, 0.012, 0.012),
                 (0.30, 0.85, 0.40, 1.0) if i != 1 else (0.90, 0.60, 0.20, 1.0))
    # Cable run: segments draping off the desk edge
    for i, (cx, cy, cz, ln, ax) in enumerate([
            (4.05, 1.50, dz + 0.02, 0.30, 'Y'),
            (4.05, 1.28, dz - 0.10, 0.22, 'Z'),
            (4.02, 1.28, dz - 0.30, 0.24, 'Z')]):
        make_cyl(f"Desk_Cable_{i}", (cx, cy, cz), 0.010, ln,
                 (0.10, 0.10, 0.11, 1.0), segments=4, axis=ax)
    # Fanned tarot spread on the side table
    for i in range(5):
        make_box(f"SideTable_Tarot_{i}",
                 (-2.34 + i * 0.055, 0.78 + 0.02 * (i % 3), 0.652 + i * 0.0015),
                 (0.075, 0.115, 0.002),
                 (0.80, 0.74, 0.58, 1.0) if i % 2 else (0.36, 0.22, 0.40, 1.0))
    # The teacup + saucer
    make_cyl("SideTable_Saucer", (-2.10, 0.68, 0.648), 0.055, 0.008,
             (0.90, 0.88, 0.82, 1.0), segments=10)
    make_cyl("SideTable_Teacup", (-2.10, 0.68, 0.678), 0.035, 0.05,
             (0.92, 0.90, 0.86, 1.0), segments=8)
    make_box("SideTable_Teacup_Handle", (-2.055, 0.68, 0.678),
             (0.014, 0.018, 0.035), (0.92, 0.90, 0.86, 1.0))
    make_cyl("SideTable_Tea", (-2.10, 0.68, 0.7066), 0.028, 0.006,
             (0.36, 0.24, 0.14, 1.0), segments=8)




def build_books_and_curtains():
    """Asset pass 4: twine-tied book bundles waiting by the door
    (the packing continues) and gathered curtains on the front
    window with a brass rod."""
    twine = (0.68, 0.58, 0.38, 1.0)
    # Two book bundles near the front door
    # (draft N+1: east of the chair's lamp — at (-1.15, 0.40) the first
    # bundle sat in the lamp's base)
    for b, (bx, by) in enumerate([(-0.95, 0.40), (-1.05, 0.85)]):   # clear of the front door (2026-09-24, the user: "doorways obstructed")
        for i in range(3):
            make_box(f"BookBundle_{b}_{i}",
                     (bx + 0.015 * (i % 2), by - 0.012 * (i % 2), 0.045 + i * 0.09),
                     (0.30 - 0.02 * i, 0.22, 0.085),
                     [(0.42, 0.26, 0.20, 1.0), (0.24, 0.30, 0.38, 1.0),
                      (0.50, 0.44, 0.30, 1.0)][(b + i) % 3])
        make_cyl(f"BookBundle_{b}_TwineY", (bx, by, 0.145), 0.008, 0.24,
                 twine, segments=4, axis='Y')
        make_cyl(f"BookBundle_{b}_TwineX", (bx, by, 0.15), 0.008, 0.32,
                 twine, segments=4, axis='X')
    # Front window curtains (Window_SE at x=+2.0, y=0, z 1.4)
    make_cyl("Curtain_Rod", (2.0, 0.10, 2.12), 0.018, 1.5,
             (0.55, 0.42, 0.22, 1.0), segments=6, axis='X')
    for sgn in (-1, +1):
        make_cyl("Curtain_Finial_%+d" % sgn, (2.0 + sgn * 0.76, 0.10, 2.12),
                 0.035, 0.05, (0.55, 0.42, 0.22, 1.0), segments=6, axis='X')
        make_box("Curtain_Drape_%+d" % sgn, (2.0 + sgn * 0.62, 0.12, 1.42),
                 (0.20, 0.09, 1.36), (0.58, 0.48, 0.42, 1.0))
        make_box("Curtain_Fold_%+d" % sgn, (2.0 + sgn * 0.55, 0.155, 1.42),
                 (0.07, 0.05, 1.30), (0.50, 0.41, 0.36, 1.0))
    make_box("Curtain_Valance", (2.0, 0.13, 2.00), (1.44, 0.08, 0.22),
             (0.54, 0.44, 0.38, 1.0))


def build_lr_studio_draft_2026_09():
    """DRAFT N+1 (2026-09-19) · the wear of the two staged stations and
    their cords. No part name carries a cue word (boxes · script ·
    page · phone · mirror · shard · basil · screen)."""
    floor_dk = (COL_FLOOR_WOOD[0] * 0.84, COL_FLOOR_WOOD[1] * 0.84, COL_FLOOR_WOOD[2] * 0.84, 1.0)
    cord = (0.16, 0.16, 0.18, 1.0)
    ch_x, ch_y = -1.6, +0.8
    # the chair you sat in too long: the seat's dent, the right arm's
    # shine, the feet patch before it
    make_box("Wear_Chair_Dent", (ch_x + 0.05, ch_y - 0.05, 0.5015), (0.36, 0.34, 0.003), (0.44, 0.34, 0.27, 1.0))
    make_box("Wear_Arm_Shine", (ch_x + 0.32, ch_y - 0.10, 0.8215), (0.08, 0.30, 0.003), (0.50, 0.40, 0.33, 1.0))
    make_floor_stain("Wear_Feet", (ch_x, ch_y - 0.55), radius=0.22, floor_z=0.02, tint=floor_dk, segments=10)
    make_floor_stain("Wear_Anya", (STUDIO_CX - 0.6, STUDIO_CY - 0.75), radius=0.22, floor_z=0.015, tint=floor_dk, segments=10)   # (pass 386) the floor's top, not its underside
    make_box("Wear_Elbow", (STUDIO_CX + 0.5, STUDIO_CY - 0.80, 0.7415), (1.10, 0.05, 0.003), (0.30, 0.22, 0.15, 1.0))
    # D3 · the chair lamp's cord: along the floor east, then to the
    # south-wall outlet (two straight runs — the recorder boxes a
    # diagonal by its whole span)
    make_wall_outlet("Outlet_S_1", (-0.55, INTERIOR_Y_S), axis='X', face_sign=1, z=0.30, aged=True)
    make_tube("Cord_1a", [(ch_x + 0.62, ch_y - 0.25, 0.04), (-0.55, ch_y - 0.25, 0.04)], 0.008, cord, segments=5)
    make_tube("Cord_1b", [(-0.55, ch_y - 0.25, 0.04), (-0.55, INTERIOR_Y_S + 0.115, 0.30)], 0.008, cord, segments=5)
    # the power strip under the editing desk, the reel's cord to it
    make_box("Power_Strip", (STUDIO_CX + 0.5, STUDIO_CY - 0.25, 0.02), (0.30, 0.06, 0.04), (0.86, 0.86, 0.84, 1.0))
    make_tube("Cord_2", [(STUDIO_CX + 0.46, STUDIO_CY + 0.14, 0.76), (STUDIO_CX + 0.46, STUDIO_CY + 0.14, 0.06)], 0.008, cord, segments=5)
    make_tube("Cord_2b", [(STUDIO_CX + 0.46, STUDIO_CY + 0.14, 0.06), (STUDIO_CX + 0.46, STUDIO_CY - 0.22, 0.04)], 0.008, cord, segments=5)


def main():
    clear_scene()
    build_shell()
    build_partitions()
    build_living_room()
    build_studio_and_editing_desk()
    build_bookshelf()
    build_kitchen()
    build_bedroom()
    build_bathroom()
    build_storage_closet()
    build_porch()
    build_back_yard()
    build_roof_features()
    # Scene-description specifics from the Priestess scenarios —
    # Anya's monitor, John's email window, the Master Reel, the
    # pager + Mackenzie's text scroll, the basil's two yellow
    # leaves, PH-tapes label on the storage closet door.
    build_priestess_dressing()
    build_packing_dressing()
    build_filmmaker_dressing()
    build_desk_tech_and_tea()
    build_books_and_curtains()
    build_lr_studio_draft_2026_09()
    export_glb()


if __name__ == "__main__":
    main()
