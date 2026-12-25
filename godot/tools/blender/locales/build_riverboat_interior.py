"""
build_riverboat_interior.py
══════════════════════════════════════════════════════════════════
VOL 5 · CHAPTER 3 · The Empress · D'Ambrosio's riverboat INTERIOR.

The floating palace of fusion confusion — three decks, two faces.
The upper deck is Dante's helm office (the architect's leaded
window overlooking the dining floor). The main deck is the public
face: dining room, bar, private dining, kitchen, maitre d' stand.
The lower deck is "the empire under the empire" — catering office,
card room, back room, staff locker room, staff exit.

Board has 13 station spaces + 3 thresholds (per
resources/games/locations/riverboat_interior.json):

  Upper deck:
    HELM              Dante's office (desk, bottle cabinet, leaded
                      window, photo of his wife, brass clock)
    OFFICE STAIRCASE  iron stair down to the dining room

  Main deck:
    MAÎTRE D' STAND   reservation book, pencil, 1971 candy dish
    MAIN DINING ROOM  twelve tables, the brunch floor
    PRIVATE DINING    fine-dining partition, twelve covers max
    TABLE 17          corner booth at the deepest window (Quentin
                      Paul's Sunday court)
    SAMMY'S BAR       16 stools, bar back since '83
    THE PASS          plates, heat lamp, ticket spike
    KITCHEN           Hector's two-station line, hollandaise rail,
                      walk-in, dish pit, radio on milk crate

  Lower deck:
    BACK CORRIDOR     time clock, coat rack, bulletin board, schedule
    CATERING OFFICE   desk, phone, eight-year filing cabinet
    THE CARD ROOM     green-felt 5-stud table, regular's chairs
    THE BACK ROOM     high-stakes table — door has no sign
    STAFF LOCKER ROOM lockers (Sammy's nameplate at the end)

  Thresholds:
    SIDE DOOR         river-facing, discreet exit
    STAFF EXIT        back of lower deck, the walkway
    GANGWAY           plank from boat to dock, public way

PASS 143 (2026-10-22): THE LIGHT WELL. "He stood near the helm and
surveyed the dining room from the upper deck, through the small leaded
window" (vol5 ch4) — the window looked onto the upper deck's solid
planking. The dining room now rises two storeys south of the helm
(ATRIUM): the main ceiling and the upper deck cut, a cased beam round the
cut, an iron balustrade with a brass cap on the upper deck, the bar
partition carried up as the well's east side, the S chandelier on a long
drop from the upper ceiling. The helm's south wall is closed under and
over the window, and the helm is panelled (chair rail + raised panels).
NEXT: the office stair still passes through the upper slab (cut it its own
hole, give it a landing and a door in the helm's south wall); the
gauntlet's UpperFloor collision box still spans the well; a preset for
"[shot:insert window]" from the glass looking down; the upper deck south
of the well is bare planking (stacked banquet chairs, the spare linen).

PASS 2026-12-25 (Andy: "for the emperor, his desk should really be on the
other side of the room facing the window, and the window is looking out over
the river and city"; "Having the dining room window behind him would work"):
the desk stands in the north half (HELM_DESK_Y) and Dante sits facing a wide
river window in the helm's north wall (RIVER_WIN); the leaded window over the
dining room is across the room at his back. Outside the river window: a narrow
gallery with a rail, and the river; the boat's upper works end there
(OPEN_N), so nothing stands between the glass and the water. The father's
clock and the wife's photograph hang on the same wall, left and right of it.

COORDINATE FRAME (Blender → Godot):
    +X east  → +X
    +Y north → -Z
    +Z up    → +Y
1 unit = 1m. Boat is moored E-W along the river; bow at +Y north.
Hull X ∈ [-6, +6], Y ∈ [-12, +12]. Decks stacked:
    Lower deck floor Z=0,  ceiling Z=+2.4
    Main deck floor  Z=+2.5, ceiling Z=+5.0
    Upper deck floor Z=+5.1, ceiling Z=+7.6

Run:
    blender --background --python build_riverboat_interior.py
    (or ./run_cathedral.sh build_riverboat_interior.py)

Output:
    godot/assets/3d/locales/riverboat_interior.glb
"""

import bpy
import math
import os
import sys

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

OUTPUT_DIR  = "../../../assets/3d/locales"
OUTPUT_NAME = "riverboat_interior.glb"


# ── Palette ──────────────────────────────────────────────────────
# Sixty-year-old riverboat restaurant: brass + dark wood + worn
# red velvet + Sunday-light through leaded glass.
COL_HULL_OUTER    = (0.86, 0.78, 0.62, 1.0)   # cream clapboard
COL_HULL_TRIM     = (0.62, 0.20, 0.18, 1.0)   # red trim band
COL_DECK_PLANK    = (0.42, 0.30, 0.18, 1.0)   # dark hardwood
COL_DECK_PLANK_LT = (0.52, 0.40, 0.24, 1.0)
COL_WALL_PAPER    = (0.78, 0.66, 0.42, 1.0)   # gold damask
COL_WALL_DARK     = (0.32, 0.20, 0.14, 1.0)   # mahogany wainscot
COL_WALL_RED      = (0.46, 0.18, 0.16, 1.0)   # private dining red
COL_WALL_GREEN    = (0.24, 0.34, 0.26, 1.0)   # card-room felt-adjacent
COL_CEILING       = (0.62, 0.46, 0.26, 1.0)   # stamped tin ceiling
COL_CARPET_RED    = (0.46, 0.14, 0.12, 1.0)
COL_CARPET_DARK   = (0.28, 0.10, 0.10, 1.0)

COL_BRASS         = (0.78, 0.58, 0.22, 1.0)
COL_BRASS_DARK    = (0.52, 0.38, 0.16, 1.0)
COL_STEEL         = (0.62, 0.66, 0.70, 1.0)
COL_BLACK         = (0.14, 0.12, 0.12, 1.0)
COL_WHITE         = (0.94, 0.92, 0.86, 1.0)

COL_VELVET_RED    = (0.62, 0.18, 0.18, 1.0)
COL_LEATHER_OX    = (0.42, 0.26, 0.20, 1.0)
COL_LEATHER_BLACK = (0.18, 0.16, 0.16, 1.0)
COL_LINEN         = (0.94, 0.90, 0.84, 1.0)
COL_FELT_GREEN    = (0.18, 0.40, 0.24, 1.0)

COL_WINDOW_GLASS  = (0.62, 0.78, 0.82, 0.85)
COL_LEAD_CAME     = (0.30, 0.30, 0.32, 1.0)
COL_LEADED_GLASS  = (0.46, 0.38, 0.26, 0.45)  # (2026-10-02: old glass, warm — and GLASS: LocaleGlass turns the alpha into transparency at load, the dining room shows through)
COL_BOTTLE_BROWN  = (0.42, 0.22, 0.10, 1.0)
COL_BOTTLE_GREEN  = (0.18, 0.32, 0.20, 1.0)
COL_BOTTLE_CLEAR  = (0.62, 0.74, 0.78, 0.70)
COL_PAPER         = (0.92, 0.88, 0.78, 1.0)
COL_PAPER_AGED    = (0.84, 0.78, 0.66, 1.0)

COL_BRASS_PAINT = (0.62, 0.46, 0.22, 1.0)
COL_NUMERAL     = (0.78, 0.62, 0.30, 1.0)
COL_PLATE       = (0.46, 0.36, 0.20, 1.0)


# ── Geometry helpers ─────────────────────────────────────────────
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
            else:
                verts.append((cx + z_off, cy + a, cz + b))
    faces = []
    for i in range(segments):
        ni = (i + 1) % segments
        faces.append([i, ni, ni + segments, i + segments])
    faces.append(list(reversed(range(segments))))
    faces.append(list(range(segments, segments * 2)))
    return _finalize_mesh(name, verts, faces, base_color)


def make_sphere_low(name, center, radius, base_color, rings=3, segments=8):
    # Low-poly UV sphere (the helm door knob calls this — it was
    # never defined, which crashed the whole build at main()).
    cx, cy, cz = center
    verts = [(cx, cy, cz + radius)]
    for r in range(1, rings):
        phi = math.pi * r / rings
        rr = radius * math.sin(phi)
        zh = radius * math.cos(phi)
        for s in range(segments):
            ang = 2.0 * math.pi * s / segments
            verts.append((cx + rr * math.cos(ang),
                          cy + rr * math.sin(ang), cz + zh))
    verts.append((cx, cy, cz - radius))
    faces = []
    for s in range(segments):
        faces.append([0, 1 + s, 1 + (s + 1) % segments])
    for r in range(rings - 2):
        base = 1 + r * segments
        nxt = base + segments
        for s in range(segments):
            faces.append([base + s, nxt + s,
                          nxt + (s + 1) % segments, base + (s + 1) % segments])
    last = len(verts) - 1
    base = 1 + (rings - 2) * segments
    for s in range(segments):
        faces.append([last, base + (s + 1) % segments, base + s])
    return _finalize_mesh(name, verts, faces, base_color)


# ── Gauntlet station marker ──────────────────────────────────────
def gauntlet_marker(label, cx, cy, cz, w, d, numeral):
    """Brass-stencil rectangle painted onto the deck at height cz +
    a small numeral plate. Same style as cathedral + bungalow."""
    z = cz + 0.010   # plates ON the deck (2026-09-22: 1.25 cm over it)
    if label == "Z_StaffExit":
        z = cz + 0.0225   # (pass 386) the outside walkway is a 2 cm slab over cz: its plate lay inside it
    for sgn in (-1, +1):
        make_box(f"{label}_outline_x{sgn:+d}",
                 (cx + sgn * w / 2, cy, z),
                 (0.06, d, 0.004), COL_BRASS_PAINT)
        make_box(f"{label}_outline_y{sgn:+d}",
                 (cx, cy + sgn * d / 2, z),
                 (w, 0.06, 0.004), COL_BRASS_PAINT)
    make_box(f"{label}_plate",
             (cx, cy - d / 2 + 0.18, z + 0.001),
             (0.42, 0.14, 0.003), COL_PLATE)
    make_box(f"{label}_numeral",
             (cx, cy - d / 2 + 0.18, z + 0.002),
             (0.30, 0.09, 0.002), COL_NUMERAL)


# ════════════════════════════════════════════════════════════════
# DECK ELEVATIONS
# ════════════════════════════════════════════════════════════════
LOWER_FLOOR_Z = 0.00
LOWER_CEIL_Z  = 2.40
MAIN_FLOOR_Z  = 2.50
MAIN_CEIL_Z   = 5.00
UPPER_FLOOR_Z = 5.10
UPPER_CEIL_Z  = 7.60

HULL_X_W = -6.0
HULL_X_E = +6.0
HULL_Y_S = -12.0
HULL_Y_N = +12.0
# the main deck's stairwell (x0, x1, y0, y1) over MD_StairsDown's treads
STAIR_HOLE = (-5.1, -3.9, -9.66, -7.20)
# the light well (x0, x1, y0, y1) cut through the main ceiling and the upper
# deck south of the helm (2026-10-22, pass 143): the architect's leaded
# window "overlooking the dining room" looked onto a solid deck slab — the
# helm saw a plank floor. Now the dining room rises two storeys there, the
# chandelier hangs from the upper ceiling, the iron stair drops through it.
HELM_DESK_Y = 0.90                  # the desk's middle; his chair 0.9 south of it, both facing north
RIVER_WIN = (-1.85, 1.85, 0.46, 2.18)   # x0, x1, sill and head over the helm's floor
OPEN_N = 4.30                       # north of this the upper deck is open air
ATRIUM = (-3.6, 1.9, -6.6, -3.10)   # E edge: the bar partition (x 2.0) runs up to the upper ceiling


def _slab_with_hole(name, z_center, thick, color, hole, y_n=None):
    """A deck-wide slab (the hull's 12 x 24) with a rectangular hole."""
    hx0, hx1, hy0, hy1 = hole
    for nm, (x0, x1, y0, y1) in (("S", (HULL_X_W, HULL_X_E, HULL_Y_S, hy0)),
                                 ("N", (HULL_X_W, HULL_X_E, hy1, HULL_Y_N if y_n is None else y_n)),
                                 ("W", (HULL_X_W, hx0, hy0, hy1)),
                                 ("E", (hx1, HULL_X_E, hy0, hy1))):
        make_box(f"{name}_{nm}" if nm != "N" else name, ((x0 + x1) / 2.0, (y0 + y1) / 2.0, z_center),
                 (x1 - x0, y1 - y0, thick), color)


# ════════════════════════════════════════════════════════════════
# HULL + DECKS
# ════════════════════════════════════════════════════════════════
def build_hull_and_decks():
    """Outer hull walls + the three deck slabs + stamped tin
    ceilings. The hull is a simple rectangular box, not the
    riverboat shape from build_riverfront (that's the EXTERIOR
    GLB; this is the inside view)."""
    # Hull outer walls — clapboard cream, run the full height
    full_h = UPPER_CEIL_Z
    # E + W walls
    for sgn, xpos in [(-1, HULL_X_W), (+1, HULL_X_E)]:
        make_box(f"Hull_Wall_X{sgn:+d}",
                 (xpos, (OPEN_N + HULL_Y_S) / 2.0, full_h / 2.0),
                 (0.20, OPEN_N - HULL_Y_S, full_h), COL_HULL_OUTER)
        make_box(f"Hull_Bow_Wall_X{sgn:+d}",
                 (xpos, (OPEN_N + HULL_Y_N) / 2.0, UPPER_FLOOR_Z / 2.0),
                 (0.20, HULL_Y_N - OPEN_N, UPPER_FLOOR_Z), COL_HULL_OUTER)
    # N + S walls
    for sgn, ypos in [(-1, HULL_Y_S), (+1, HULL_Y_N)]:
        h = full_h if sgn < 0 else UPPER_FLOOR_Z
        make_box(f"Hull_Wall_Y{sgn:+d}" if sgn < 0 else "Hull_Bow_Wall_Y+1",
                 (0.0, ypos, h / 2.0),
                 (12.4, 0.20, h), COL_HULL_OUTER)
    # Red trim band on the hull exterior at each deck waterline
    for z in (MAIN_FLOOR_Z, UPPER_FLOOR_Z):
        for sgn, xpos in [(-1, HULL_X_W), (+1, HULL_X_E)]:
            make_box(f"Hull_TrimX{sgn:+d}_Z{int(z*10)}",
                     (xpos + sgn * 0.11, 0.0, z),
                     (0.04, 24.2, 0.16), COL_HULL_TRIM)
        for sgn, ypos in [(-1, HULL_Y_S), (+1, HULL_Y_N)]:
            make_box(f"Hull_TrimY{sgn:+d}_Z{int(z*10)}",
                     (0.0, ypos + sgn * 0.11, z),
                     (12.4, 0.04, 0.16), COL_HULL_TRIM)

    # Deck slabs — lower, main, upper
    for label, zf, color in [
        ("LowerFloor", LOWER_FLOOR_Z,  COL_DECK_PLANK_LT),
        ("MainFloor",  MAIN_FLOOR_Z,   COL_DECK_PLANK),
        ("UpperFloor", UPPER_FLOOR_Z,  COL_DECK_PLANK_LT),
    ]:
        if label == "UpperFloor":
            _slab_with_hole(f"Hull_{label}", zf - 0.05, 0.10, color, ATRIUM, OPEN_N)
        elif label != "MainFloor":
            make_box(f"Hull_{label}",
                     (0.0, 0.0, zf - 0.05),
                     (12.0, 24.0, 0.10), color)
        else:
            # the stairwell down (build_maitre_d's MD_StairsDown) is a
            # HOLE in the main deck (2026-09-23: the deck was one slab and
            # the top tread stood through it; a dark decal inside the slab
            # stood in for the opening)
            hx0, hx1, hy0, hy1 = STAIR_HOLE
            make_box("Hull_MainFloor", ((hx1 + HULL_X_E) / 2.0, 0.0, zf - 0.05),
                     (HULL_X_E - hx1, 24.0, 0.10), color)
            for nm, (x0, x1, y0, y1) in (("S", (HULL_X_W, hx1, HULL_Y_S, hy0)),
                                         ("N", (HULL_X_W, hx1, hy1, HULL_Y_N)),
                                         ("Mid", (HULL_X_W, hx0, hy0, hy1))):
                make_box(f"Hull_MainFloor_W{nm}", ((x0 + x1) / 2.0, (y0 + y1) / 2.0, zf - 0.05),
                         (x1 - x0, y1 - y0, 0.10), color)
        # Plank seams (running E-W)
        for i in range(-5, 6):
            y = i * 2.0
            if label == "UpperFloor" and y > OPEN_N:
                continue
            if label == "UpperFloor" and ATRIUM[2] < y < ATRIUM[3]:
                for k, (x0, x1) in enumerate(((HULL_X_W, ATRIUM[0]), (ATRIUM[1], HULL_X_E))):
                    make_box(f"Hull_{label}_Seam_{i}_{k}", ((x0 + x1) / 2.0, y, zf + 0.0006),
                             (x1 - x0, 0.01, 0.001), (0.20, 0.14, 0.08, 1.0))
                continue
            if label == "MainFloor" and STAIR_HOLE[2] < y < STAIR_HOLE[3]:
                # split round the stairwell
                for k, (x0, x1) in enumerate(((HULL_X_W, STAIR_HOLE[0]), (STAIR_HOLE[1], HULL_X_E))):
                    make_box(f"Hull_{label}_Seam_{i}_{k}",
                             ((x0 + x1) / 2.0, y, zf + 0.0006),   # on the deck (it floated 12 mm up)
                             (x1 - x0, 0.01, 0.001),
                             (0.20, 0.14, 0.08, 1.0))
                continue
            make_box(f"Hull_{label}_Seam_{i}",
                     (0.0, y, zf + 0.0006),   # on the deck (it floated 12 mm up)
                     (12.0, 0.01, 0.001),
                     (0.20, 0.14, 0.08, 1.0))

    # Stamped-tin ceilings (visible under each upper floor)
    for label, zc in [
        ("LowerCeil", LOWER_CEIL_Z),
        ("MainCeil",  MAIN_CEIL_Z),
        ("UpperCeil", UPPER_CEIL_Z),
    ]:
        # (2026-10-29) The helm's tin is darker: Dante's walnut office under
        # the light ochre of the dining room's tin read as a glowing orange
        # lid over a black room (the VN establish's brightest surface).
        ceil_col = (0.34, 0.25, 0.15, 1.0) if label == "UpperCeil" else COL_CEILING
        tile_col = (0.44, 0.34, 0.20, 1.0) if label == "UpperCeil" else (0.74, 0.56, 0.30, 1.0)
        if label == "MainCeil":
            _slab_with_hole(f"Hull_{label}", zc + 0.05, 0.10, ceil_col, ATRIUM)
        elif label == "UpperCeil":
            make_box(f"Hull_{label}", (0.0, (OPEN_N + HULL_Y_S) / 2.0, zc + 0.05), (12.0, OPEN_N - HULL_Y_S, 0.10), ceil_col)
        else:
            make_box(f"Hull_{label}",
                     (0.0, 0.0, zc + 0.05),
                     (12.0, 24.0, 0.10), ceil_col)
        # Tin stamp pattern (subtle raised tiles)
        for i in range(-2, 3):
            for j in range(-5, 6):
                if label == "MainCeil" and (i * 1.6 + 0.7 > ATRIUM[0] and i * 1.6 - 0.7 < ATRIUM[1]
                                            and j * 1.6 + 0.7 > ATRIUM[2] and j * 1.6 - 0.7 < ATRIUM[3]):
                    continue
                if label == "UpperCeil" and j * 1.6 + 0.7 > OPEN_N:
                    continue
                # UNDER the ceiling's face (2026-09-24: at zc + 0.02 all 165
                # tiles sat inside the 10 cm slab — the tin never showed)
                make_box(f"Hull_{label}_Tile_{i}_{j}",
                         (i * 1.6, j * 1.6, zc - 0.003),
                         (1.40, 1.40, 0.005),
                         tile_col)


# ════════════════════════════════════════════════════════════════
# MAIN-DECK PARTITIONS
# ════════════════════════════════════════════════════════════════
#
# Looking down at MAIN deck (Z=2.5–5.0):
#
#   Y=+12 ┌──────────────────────┐
#         │                      │
#         │   KITCHEN            │  Y=+6 to +12
#         │                      │
#         ├──── THE PASS ────────┤  Y=+5.5 (counter)
#         │ PRIVATE   │          │
#         │ DINING    │          │  Y=+1 to +5
#         │           │ SAMMY'S  │
#         ├───────────┤  BAR     │
#         │           │ (east    │
#         │ MAIN      │  wall)   │  Y=-6 to +1
#         │ DINING    │          │
#         │ + TABLE17 │          │
#         │ (NW)      │          │
#         ├───────────┴──────────┤  Y=-7
#         │  MAITRE D' STAND     │  Y=-9
#         │  + STAIRS DOWN/UP    │
#         │  (gangway south)     │
#   Y=-12 └──────────────────────┘
#
def build_main_deck_partitions():
    # Wall between Sammy's bar (east half) and dining (west half),
    # running N-S at X=+2, from Y=-7 to Y=+5 (door at Y=-2)
    make_box("MD_Wall_Bar_S", (+2.0, -4.5, MAIN_FLOOR_Z + 1.3),
             (0.20, 5.0, 2.50), COL_WALL_DARK)
    make_box("MD_Wall_Bar_N", (+2.0, +2.5, MAIN_FLOOR_Z + 1.3),
             (0.20, 5.0, 2.50), COL_WALL_DARK)
    # Header above the doorway
    make_box("MD_Wall_Bar_Above", (+2.0, -2.0, MAIN_FLOOR_Z + 2.30),
             (0.20, 2.0, 0.50), COL_WALL_DARK)

    # Wall between private dining (west of partition) and main
    # dining at Y=+1, X=-6 to +2
    make_box("MD_Wall_PD_W", (-4.0, +1.0, MAIN_FLOOR_Z + 1.3),
             (4.0, 0.20, 2.50), COL_WALL_RED)
    # Header above an arched opening (passes through)
    make_box("MD_Wall_PD_E_Above", (-1.5, +1.0, MAIN_FLOOR_Z + 2.30),
             (1.0, 0.20, 0.50), COL_WALL_RED)
    make_box("MD_Wall_PD_E", (-0.5, +1.0, MAIN_FLOOR_Z + 1.3),
             (1.0, 0.20, 2.50), COL_WALL_RED)

    # Pass wall — between kitchen (Y=+5.5 to +12) and main dining
    # Bar is east, so the pass is the cutout in this wall at +0 to +2
    make_box("MD_Wall_Pass_W", (-3.5, +5.5, MAIN_FLOOR_Z + 1.3),
             (5.0, 0.20, 2.50), COL_WALL_DARK)
    make_box("MD_Wall_Pass_E", (+4.5, +5.5, MAIN_FLOOR_Z + 1.3),
             (3.0, 0.20, 2.50), COL_WALL_DARK)
    # The pass itself — open at counter height; we build a counter
    # (2026-09-22: the counter hung in the opening touching neither
    # wall, on nothing; the plates and spike sat 5 cm above it)
    make_box("MD_Pass_HalfWall", (+1.0, +5.5, MAIN_FLOOR_Z + 0.50),
             (4.0, 0.20, 1.00), COL_WALL_DARK)
    make_box("MD_Pass_Counter", (+1.0, +5.5, MAIN_FLOOR_Z + 1.05),
             (4.0, 0.24, 0.10), COL_STEEL)
    # Header above the pass opening
    make_box("MD_Pass_Above", (+1.5, +5.5, MAIN_FLOOR_Z + 2.30),
             (2.0, 0.20, 0.50), COL_WALL_DARK)

    # Wall between maitre d' / vestibule (Y=-7 to -12) and main
    # dining (Y > -7). Maitre d' stand wall at Y=-7
    make_box("MD_Wall_MaitreD_W", (-4.0, -7.0, MAIN_FLOOR_Z + 1.3),
             (4.0, 0.20, 2.50), COL_WALL_PAPER)
    make_box("MD_Wall_MaitreD_E", (+4.0, -7.0, MAIN_FLOOR_Z + 1.3),
             (4.0, 0.20, 2.50), COL_WALL_PAPER)
    # Center opening — the entryway

    # Carpet on the main dining floor (red — the boat's livery)
    make_box("MD_Carpet_Dining",
             (-0.95, -3.0, MAIN_FLOOR_Z + 0.014),
             (9.9, 8.0, 0.008), COL_CARPET_RED)   # to the hull's inner face (2026-09-23: 10 cm into it)
    make_box("MD_Carpet_PrivateDining",
             (-4.0, +3.0, MAIN_FLOOR_Z + 0.014),
             (3.0, 4.0, 0.008), COL_CARPET_DARK)


# ════════════════════════════════════════════════════════════════
# STATION · MAÎTRE D' STAND
# Reservation book, pencil with worn eraser, 1971 candy dish.
# ════════════════════════════════════════════════════════════════
def build_maitre_d():
    cx, cy, cz = 0.0, -8.5, MAIN_FLOOR_Z
    gauntlet_marker("Z_MaitreD", cx, cy, cz, 2.4, 1.8, "III")

    # The stand — tall lectern style, walnut-look
    make_box("MaitreD_Stand_Body",
             (cx, cy, cz + 0.62),
             (1.20, 0.50, 1.24), COL_WALL_DARK)
    make_box("MaitreD_Stand_Top",
             (cx, cy, cz + 1.28),
             (1.30, 0.60, 0.06), COL_DECK_PLANK)
    # Reservation book on top
    make_box("MaitreD_ResBook",
             (cx - 0.30, cy, cz + 1.32),
             (0.32, 0.42, 0.04), COL_LEATHER_OX)
    # Open page (a paper sheet)
    make_box("MaitreD_ResBook_Page",
             (cx - 0.30, cy - 0.05, cz + 1.346),
             (0.28, 0.34, 0.002), COL_PAPER_AGED)
    # Pencil — short stub
    make_cyl("MaitreD_Pencil",
             (cx + 0.05, cy + 0.12, cz + 1.318),   # on the stand top
             0.008, 0.16,
             (0.78, 0.62, 0.30, 1.0), segments=6, axis='X')
    # 1971 candy dish — vintage cut crystal, half full
    make_cyl("MaitreD_CandyDish",
             (cx + 0.40, cy, cz + 1.32),
             0.10, 0.04, (0.84, 0.92, 0.96, 0.7), segments=12)
    # Candies inside (assorted)
    for i, tint in enumerate([(0.96, 0.32, 0.32, 1.0),
                              (0.32, 0.78, 0.62, 1.0),
                              (0.96, 0.84, 0.32, 1.0),
                              (0.62, 0.42, 0.84, 1.0)]):
        ang = i * 1.57
        make_box(f"MaitreD_Candy_{i}",
                 (cx + 0.40 + math.cos(ang) * 0.04,
                  cy + math.sin(ang) * 0.04, cz + 1.35),
                 (0.022, 0.022, 0.012), tint)
    # Brass clock behind the stand — (pass 475) there is no wall there (it
    # hung in the air 24 cm under the ceiling): a station clock hung from the
    # ceiling on two brass rods
    make_cyl("MaitreD_Wallclock",
             (cx, cy - 0.40, cz + 2.10),
             0.16, 0.04, COL_BRASS, segments=12, axis='Y')
    for rk, rdx in enumerate((-0.06, 0.06)):
        make_cyl(f"MaitreD_Wallclock_Rod_{rk}", (cx + rdx, cy - 0.40, (cz + 2.25 + 5.0) / 2.0), 0.006, 5.0 - (cz + 2.25) + 0.005,
                 COL_BRASS, segments=5)

    # ── Stairs UP to helm (the office staircase station marker
    # also goes here — combined entry zone)
    # An iron spiral stair just east of the maitre d'
    stair_x, stair_y = +3.5, -9.5
    # Spiral central post
    make_cyl("MD_StairsUp_Post",
             (stair_x, stair_y, cz + 1.3),
             0.10, 2.60, COL_BLACK)
    # Treads — winding upward
    for i in range(10):
        ang = i * 0.6
        tx = stair_x + math.cos(ang) * 0.70
        ty = stair_y + math.sin(ang) * 0.70
        tz = cz + 0.06 + i * 0.26
        # a RADIAL plank from the post (2026-09-09: squares floating at r 0.7)
        from _props.geometry import make_rot_box
        make_rot_box(f"MD_StairsUp_Tread_{i}",
                     (stair_x + math.cos(ang) * 0.55, stair_y + math.sin(ang) * 0.55, tz),
                     (1.00, 0.50, 0.04), COL_DECK_PLANK, yaw=ang)
    # Iron railing
    # rail post OUTSIDE the tread sweep (treads reach r ≈ 1.05 at their
    # corners; the old post at r 0.68 ran up through tread 1)
    make_cyl("MD_StairsUp_Rail",
             (stair_x + 1.12 * math.cos(0.3), stair_y + 1.12 * math.sin(0.3), cz + 1.4),
             0.025, 2.30, COL_BLACK)

    # ── Stairs DOWN to lower deck (catering office etc.) ──
    # Behind the maitre d' wall, a stair down at west side
    sdx, sdy = -4.5, -9.5
    # (the opening is a real hole in Hull_MainFloor now — STAIR_HOLE)
    for i in range(8):
        # Linear straight stair going north as you descend
        tx = sdx
        ty = sdy + i * 0.30
        # solid steps down to the lower floor (cz - 2.5) — 2026-09-09:
        # they were 4 cm slabs with 26 cm of air between them
        top_i = cz - i * 0.30 - 0.03
        st_h = top_i - (cz - 2.5)
        make_box(f"MD_StairsDown_Tread_{i}",
                 (tx, ty, (top_i + cz - 2.5) / 2.0),
                 (1.10, 0.32, st_h), COL_DECK_PLANK)
    # Railing
    for sgn in (-1, +1):
        make_box(f"MD_StairsDown_Rail_X{sgn:+d}",
                 (sdx + sgn * 0.50, sdy + 0.90, cz - 0.50),
                 (0.04, 2.20, 0.04), COL_BRASS_DARK)


# ════════════════════════════════════════════════════════════════
# STATION · MAIN DINING ROOM (12 tables, brunch floor)
# ════════════════════════════════════════════════════════════════
def build_main_dining():
    gauntlet_marker("Z_MainDining", -1.0, -3.0, MAIN_FLOOR_Z, 3.6, 2.4, "III")

    # 12 tables in a 4 × 3 grid, with chairs
    table_positions = []
    for j in range(3):
        for i in range(4):
            tx = -4.0 + i * 2.0
            ty = -5.5 + j * 2.0
            # Skip the NW corner — that's where Table 17 lives
            # (NW = (-4, -1.5))
            if (i, j) == (0, 2):
                continue
            table_positions.append((tx, ty, f"T_{i}_{j}"))

    for tx, ty, label in table_positions:
        cz = MAIN_FLOOR_Z + 0.78
        # Top
        make_cyl(f"MD_Dining_{label}_Top",
                 (tx, ty, cz),
                 0.55, 0.04, COL_LINEN, segments=10)
        # Pedestal
        make_cyl(f"MD_Dining_{label}_Pedestal",
                 (tx, ty, cz - 0.39),
                 0.06, 0.74, COL_DECK_PLANK)
        # Base
        make_cyl(f"MD_Dining_{label}_Base",
                 (tx, ty, cz - 0.75),
                 0.30, 0.04, COL_DECK_PLANK, segments=10)
        # Two chairs flanking each table
        for sgn in (-1, +1):
            cy_pos = ty + sgn * 0.80
            make_box(f"MD_Dining_{label}_Chair_{sgn}_Seat",
                     (tx, cy_pos, MAIN_FLOOR_Z + 0.46),
                     (0.42, 0.42, 0.04), COL_VELVET_RED)
            make_box(f"MD_Dining_{label}_Chair_{sgn}_Back",
                     (tx, cy_pos + sgn * 0.20, MAIN_FLOOR_Z + 0.82),
                     (0.42, 0.04, 0.70), COL_WALL_DARK)
            for sx in (-1, +1):
                for sy in (-1, +1):
                    make_cyl(
                        f"MD_Dining_{label}_Chair_{sgn}_Leg_{sx}_{sy}",
                        (tx + sx * 0.17,
                         cy_pos + sy * 0.17,
                         MAIN_FLOOR_Z + 0.23),
                        0.018, 0.46, COL_WALL_DARK)
        # A wineglass on each table (the brunch crowd)
        make_cyl(f"MD_Dining_{label}_Wineglass",
                 (tx + 0.10, ty, MAIN_FLOOR_Z + 0.90),
                 0.04, 0.18,
                 (0.86, 0.92, 0.94, 0.4), segments=10)

    # Two crystal chandeliers down the center axis
    for j, cy_pos in enumerate([-4.5, -1.5]):
        cx = 0.0
        make_cyl(f"MD_Chandelier_{j}_Core",
                 (cx, cy_pos, MAIN_CEIL_Z - 0.50),
                 0.16, 0.40, COL_BRASS)
        # the rod to the ceiling + the ring the crystals hang from
        # (2026-09-22: core 30 cm under the ceiling, crystals 20 cm off it)
        if ATRIUM[2] < cy_pos < ATRIUM[3]:     # in the light well: a long drop from the upper ceiling
            make_cyl(f"MD_Chandelier_{j}_Rod",
                     (cx, cy_pos, (MAIN_CEIL_Z - 0.30 + UPPER_CEIL_Z) / 2.0),
                     0.014, UPPER_CEIL_Z - MAIN_CEIL_Z + 0.30, COL_BRASS, segments=6)
            make_cyl(f"MD_Chandelier_{j}_Canopy", (cx, cy_pos, UPPER_CEIL_Z - 0.03), 0.10, 0.06, COL_BRASS, segments=10)
        else:
            make_cyl(f"MD_Chandelier_{j}_Rod",
                     (cx, cy_pos, MAIN_CEIL_Z - 0.15),
                     0.02, 0.30, COL_BRASS, segments=6)
        make_cyl(f"MD_Chandelier_{j}_Ring",
                 (cx, cy_pos, MAIN_CEIL_Z - 0.56),
                 0.39, 0.02, COL_BRASS, segments=12)
        # Hanging crystals
        for i in range(8):
            ang = i * (math.pi / 4)
            crx = cx + math.cos(ang) * 0.36
            cry = cy_pos + math.sin(ang) * 0.36
            make_cyl(f"MD_Chandelier_{j}_Crystal_{i}",
                     (crx, cry, MAIN_CEIL_Z - 0.65),
                     0.025, 0.16,
                     (0.96, 0.96, 0.98, 0.7), segments=6)

    # Side door — river-facing, on the EAST wall behind the bar
    # area. We just paint a door visible on the east wall.
    # (Bar is at X=+2 to +6; east wall at +6)
    make_box("MD_SideDoor",
             (HULL_X_E - 0.12, -3.0, MAIN_FLOOR_Z + 1.05),
             (0.04, 1.20, 2.10), COL_WALL_DARK)
    make_box("MD_SideDoor_Knob",
             (HULL_X_E - 0.14, -3.0 + 0.50, MAIN_FLOOR_Z + 1.05),
             (0.04, 0.04, 0.04), COL_BRASS)
    # Side door frame
    make_box("MD_SideDoor_FrameT",
             (HULL_X_E - 0.12, -3.0, MAIN_FLOOR_Z + 2.16),
             (0.04, 1.30, 0.10), COL_BRASS_DARK)


# ════════════════════════════════════════════════════════════════
# STATION · TABLE 17
# Corner booth at the deepest window — Quentin Paul's Sunday court
# ════════════════════════════════════════════════════════════════
def build_table_17():
    cx, cy = -4.5, -1.5
    cz = MAIN_FLOOR_Z
    gauntlet_marker("Z_Table17", cx, cy, cz, 2.0, 2.0, "III")

    # Corner booth — L-shaped bench backed against the west and
    # north walls. The "deepest window" is at the NW corner.
    # Bench against west wall (Y-running)
    make_box("T17_BenchW_Plinth",
             (-5.6, -1.5, cz + 0.205),
             (0.46, 1.76, 0.41), COL_WALL_DARK)   # (2026-09-22: the seats hung at 0.41)
    make_box("T17_BenchW_Seat",
             (-5.6, -1.5, cz + 0.46),
             (0.50, 1.80, 0.10), COL_VELVET_RED)
    make_box("T17_BenchW_Back",
             (-5.85, -1.5, cz + 1.0),
             (0.10, 1.80, 1.10), COL_WALL_DARK)
    # Bench against north wall (X-running)
    make_box("T17_BenchN_Plinth",
             (-4.5, +0.55, cz + 0.205),
             (1.76, 0.46, 0.41), COL_WALL_DARK)
    make_box("T17_BenchN_Seat",
             (-4.5, +0.55, cz + 0.46),   # meets its back at y 0.80
             (1.80, 0.50, 0.10), COL_VELVET_RED)
    make_box("T17_BenchN_Back",
             (-4.5, +0.85, cz + 1.0),
             (1.80, 0.10, 1.10), COL_WALL_DARK)
    # The table
    make_box("T17_Table_Top",
             (-4.5, -0.7, cz + 0.78),
             (1.00, 1.20, 0.04), COL_LINEN)
    make_cyl("T17_Table_Pedestal",
             (-4.5, -0.7, cz + 0.39),
             0.08, 0.74, COL_DECK_PLANK)
    # Tablecloth bunched at one corner
    make_box("T17_Tablecloth",
             (-4.50, -0.40, cz + 0.81),
             (0.80, 0.60, 0.004), COL_LINEN)
    # Brass tableside lamp (the boat detail Dante never cheaped on)
    make_cyl("T17_Lamp_Base",
             (-4.15, -1.0, cz + 0.83),    # ON the table top (2026-09-22: it straddled the edge)
             0.05, 0.06, COL_BRASS)
    make_cyl("T17_Lamp_Pole",
             (-4.15, -1.0, cz + 0.975),
             0.012, 0.23, COL_BRASS)
    make_cyl("T17_Lamp_Shade",
             (-4.15, -1.0, cz + 1.16),
             0.10, 0.14,
             (0.92, 0.78, 0.46, 1.0), segments=10)
    # Window — the "deepest window" overlooking the muddy divide
    make_box("T17_DeepWindow",
             (HULL_X_W + 0.12, -0.5, cz + 1.6),
             (0.04, 1.40, 1.30), COL_LEADED_GLASS)
    # Leaded-glass lattice (vertical mullions)
    for i in range(3):
        my = -0.5 - 0.55 + i * 0.55
        make_box(f"T17_DeepWindow_MullV_{i}",
                 (HULL_X_W + 0.123, my, cz + 1.6),
                 (0.02, 0.04, 1.30), COL_BRASS_DARK)
    # Horizontal mullion
    make_box("T17_DeepWindow_MullH",
             (HULL_X_W + 0.123, -0.5, cz + 1.6),
             (0.02, 1.40, 0.04), COL_BRASS_DARK)
    # Window frame
    make_box("T17_DeepWindow_FrameT",
             (HULL_X_W + 0.122, -0.5, cz + 2.26),
             (0.02, 1.50, 0.06), COL_WALL_DARK)


# ════════════════════════════════════════════════════════════════
# STATION · SAMMY'S BAR
# 16 stools, bar back, brass rail, the boat's bar
# ════════════════════════════════════════════════════════════════
def build_sammys_bar():
    cx, cy = +4.5, 0.0
    cz = MAIN_FLOOR_Z
    gauntlet_marker("Z_SammysBar", cx, cy, cz, 2.4, 6.0, "III")

    # Bar counter — runs north-south along east wall, length ~10m
    bar_x, bar_y, bar_zh = +4.5, 0.0, 1.10
    make_box("Bar_Counter",
             (bar_x, bar_y, cz + bar_zh),
             (0.70, 10.0, 0.10), COL_DECK_PLANK)
    # Brass foot rail
    make_cyl("Bar_FootRail",
             (bar_x - 0.36, bar_y, cz + 0.20),   # against the front panel
             0.025, 9.80, COL_BRASS, segments=8, axis='Y')
    # Bar front panel
    make_box("Bar_Front",
             (bar_x - 0.33, bar_y, cz + 0.52),   # on the deck, under the counter's edge (2026-09-22: 4 cm in front of it)
             (0.05, 9.80, 1.04), COL_WALL_DARK)
    # 16 stools
    for i in range(16):
        sy = -4.7 + i * 0.62
        make_cyl(f"Bar_Stool_{i}_Seat",
                 (bar_x - 0.95, sy, cz + 0.66),
                 0.18, 0.04, COL_LEATHER_OX, segments=10)
        make_cyl(f"Bar_Stool_{i}_Post",
                 (bar_x - 0.95, sy, cz + 0.33),
                 0.04, 0.62, COL_BRASS)
        make_cyl(f"Bar_Stool_{i}_Base",
                 (bar_x - 0.95, sy, cz + 0.02),
                 0.20, 0.04, COL_BRASS, segments=8)
    # Back-bar shelving against east wall
    # (2026-09-23: the back bar was one solid 2 m block standing 50 cm
    # off the deck, with the mirror on its face and all three shelves
    # and sixty bottles INSIDE it — behind the mirror; and it ran across
    # the side door. Now: a low cabinet on the deck against the hull, a
    # mirror panel on the hull above it, open shelves in front of the
    # mirror; the run starts N of the side door's frame.)
    bb_y0, bb_y1 = -2.30, bar_y + 4.50
    bb_cy, bb_len = (bb_y0 + bb_y1) / 2.0, bb_y1 - bb_y0
    make_box("Bar_BackBar_Body",
             (HULL_X_E - 0.30, bb_cy, cz + 0.50),
             (0.40, bb_len, 1.00), COL_WALL_DARK)
    make_box("Bar_BackBar_Panel",
             (HULL_X_E - 0.12, bb_cy, cz + 1.75),
             (0.04, bb_len, 1.50), COL_WALL_DARK)
    # Mirror across the back bar
    make_box("Bar_BackBar_Mirror",
             (HULL_X_E - 0.15, bb_cy, cz + 1.75),
             (0.02, bb_len - 0.40, 1.40),
             (0.92, 0.94, 0.96, 1.0))
    # Liquor bottles across 3 shelves, in front of the mirror
    n_b = int((bb_len - 0.40) / 0.42)
    for sh in range(3):
        shz = cz + 1.10 + sh * 0.42
        # Shelf plank
        make_box(f"Bar_BackBar_Shelf_{sh}",
                 (HULL_X_E - 0.26, bb_cy, shz - 0.01),
                 (0.20, bb_len - 0.40, 0.02), COL_DECK_PLANK)
        for b in range(n_b):
            by_pos = bb_y0 + 0.40 + b * 0.42
            col = [COL_BOTTLE_BROWN, COL_BOTTLE_GREEN,
                   COL_BOTTLE_CLEAR][b % 3]
            make_cyl(f"Bar_Bottle_{sh}_{b}",
                     (HULL_X_E - 0.26, by_pos, shz + 0.15),
                     0.04, 0.30, col, segments=6)
            # Cap
            make_cyl(f"Bar_BottleCap_{sh}_{b}",
                     (HULL_X_E - 0.26, by_pos, shz + 0.32),
                     0.025, 0.04, COL_BRASS_DARK, segments=6)
    # Tap handle row at the counter's south end
    for i in range(5):
        tx = bar_x + 0.10
        ty = bar_y - 4.5 + i * 0.30
        make_cyl(f"Bar_Tap_{i}_Tower",
                 (tx, ty, cz + bar_zh + 0.20),   # from the counter to the handle (2026-09-22)
                 0.030, 0.30, COL_BRASS, segments=8)
        make_box(f"Bar_Tap_{i}_Handle",
                 (tx, ty, cz + bar_zh + 0.40),
                 (0.04, 0.18, 0.10),
                 [(0.78, 0.16, 0.16, 1.0),
                  (0.16, 0.42, 0.62, 1.0),
                  (0.42, 0.30, 0.18, 1.0)][i % 3])
    # Cash register — central
    # on the counter's back edge (2026-09-23: it stood inside the old
    # solid back bar; the back bar's shelves own that face now)
    make_box("Bar_Register_Drawer",
             (bar_x + 0.14, bar_y + 3.0, cz + 1.20),
             (0.36, 0.50, 0.10), COL_DECK_PLANK)
    make_box("Bar_Register_Body",
             (bar_x + 0.16, bar_y + 3.0, cz + 1.45),
             (0.30, 0.40, 0.40),
             (0.30, 0.20, 0.14, 1.0))


# ════════════════════════════════════════════════════════════════
# STATION · THE PASS
# Plates handed through, heat lamp, ticket spike
# ════════════════════════════════════════════════════════════════
def build_the_pass():
    cx, cy = +1.5, +5.5
    cz = MAIN_FLOOR_Z
    gauntlet_marker("Z_ThePass", cx, cy, cz, 2.0, 1.0, "III")

    # Heat lamp above the pass (already have pass counter from
    # partitions; we add the LAMP + ticket spike + plates)
    make_box("Pass_HeatLamp_Mount",
             (cx, cy, cz + 2.20),
             (1.40, 0.10, 0.10), COL_BLACK)
    for i, dx in enumerate([-0.5, 0.0, +0.5]):
        make_cyl(f"Pass_HeatLamp_{i}_Bulb",
                 (cx + dx, cy, cz + 2.10),
                 0.06, 0.10, (1.00, 0.62, 0.32, 1.0),
                 segments=8, axis='Z')
        make_cyl(f"Pass_HeatLamp_{i}_Shade",
                 (cx + dx, cy, cz + 2.18),
                 0.10, 0.08, (0.42, 0.30, 0.20, 1.0),
                 segments=8, axis='Z')
    # Ticket spike on the pass counter
    make_cyl("Pass_TicketSpike_Base",
             (cx - 0.80, cy - 0.04, cz + 1.12),   # on the counter's top (1.10)
             0.04, 0.04, COL_BRASS)
    make_cyl("Pass_TicketSpike_Pin",
             (cx - 0.80, cy - 0.04, cz + 1.24),
             0.006, 0.20, COL_STEEL)
    # Stacked dinner tickets impaled
    for i in range(8):
        make_box(f"Pass_Ticket_{i}",
                 (cx - 0.80, cy - 0.04, cz + 1.142 + i * 0.014),
                 (0.10, 0.14, 0.004), COL_PAPER)
    # Plates on the pass — 3 plates ready to go
    for i, dx in enumerate([-0.3, +0.0, +0.3]):
        make_cyl(f"Pass_Plate_{i}",
                 (cx + dx, cy, cz + 1.11),
                 0.14, 0.02, COL_WHITE, segments=12)
        # Food blob — abstract earth color
        make_cyl(f"Pass_PlateFood_{i}",
                 (cx + dx, cy - 0.02, cz + 1.13),
                 0.10, 0.018,
                 [(0.78, 0.62, 0.32, 1.0),
                  (0.42, 0.20, 0.14, 1.0),
                  (0.86, 0.78, 0.42, 1.0)][i % 3], segments=8)


# ════════════════════════════════════════════════════════════════
# STATION · KITCHEN
# Hector's two-station line, dish pit, walk-in, milk-crate radio
# ════════════════════════════════════════════════════════════════
def build_kitchen():
    cx, cy = 0.0, +9.0
    cz = MAIN_FLOOR_Z
    gauntlet_marker("Z_Kitchen", cx, cy, cz, 4.0, 2.4, "III")

    # Stainless line — two stations, run E-W along Y=+8
    line_y = +8.0
    make_box("Kit_Line",
             (0.0, line_y, cz + 0.475),   # deck to the top slab (2026-09-22: 5 cm up)
             (8.0, 0.80, 0.95), COL_STEEL)
    make_box("Kit_LineTop",
             (0.0, line_y, cz + 0.97),
             (8.0, 0.84, 0.04), COL_STEEL)
    # Two flat-top burner sections
    for sx, station in [(-1.5, "Left"), (+1.5, "Right")]:
        make_box(f"Kit_FlatTop_{station}",
                 (sx, line_y, cz + 0.99),
                 (2.0, 0.50, 0.02), (0.18, 0.18, 0.20, 1.0))
        # Visible heating grid
        for i in range(-2, 3):
            make_box(f"Kit_FlatTop_{station}_Grid_{i}",
                     (sx + i * 0.36, line_y, cz + 1.00),
                     (0.04, 0.40, 0.005),
                     (0.32, 0.20, 0.10, 1.0))
    # Hood vent over the line
    make_box("Kit_Hood",
             (0.0, line_y - 0.30, cz + 2.30),
             (8.4, 1.40, 0.50), COL_STEEL)
    make_box("Kit_Hood_Trim",
             (0.0, line_y - 0.95, cz + 2.10),
             (8.4, 0.04, 0.20), COL_BRASS_DARK)
    # Cutting board on the line
    make_box("Kit_CuttingBoard",
             (0.5, line_y + 0.20, cz + 1.00),
             (0.50, 0.30, 0.04), COL_DECK_PLANK_LT)
    # Stand mixer (the hollandaise rail tool)
    make_box("Kit_Mixer_Body",
             (+2.8, line_y + 0.15, cz + 1.18),
             (0.32, 0.40, 0.40), (0.92, 0.88, 0.74, 1.0))
    make_box("Kit_Mixer_Head",
             (+2.8, line_y + 0.30, cz + 1.48),
             (0.30, 0.20, 0.20), (0.86, 0.82, 0.68, 1.0))

    # Walk-in cooler — west end, big metal door
    make_box("Kit_Walkin_Body",
             (-5.0, +9.5, cz + 1.25),
             (1.80, 1.80, 2.50), COL_STEEL)   # up to the deck above (2026-09-23: 10 cm through it)
    make_box("Kit_Walkin_Door",
             (-5.0, +8.65, cz + 1.10),
             (1.00, 0.08, 2.10), (0.74, 0.76, 0.78, 1.0))
    make_box("Kit_Walkin_Handle",
             (-5.30, +8.61, cz + 1.10),
             (0.06, 0.04, 0.20), COL_BRASS_DARK)

    # Dish pit — east end
    make_box("Kit_DishPit_Counter",
             (+4.5, +9.5, cz + 0.78),
             (1.80, 1.80, 0.06), COL_STEEL)
    make_box("Kit_DishPit_Body",
             (+4.5, +9.5, cz + 0.40),
             (1.80, 1.80, 0.80), COL_STEEL)
    # Two basins
    for sx in (-1, +1):
        make_box(f"Kit_DishPit_Basin_{sx}",
                 (+4.5 + sx * 0.42, +9.5, cz + 0.74),
                 (0.62, 1.20, 0.30), (0.32, 0.32, 0.34, 1.0))
    # Sprayer hose
    make_cyl("Kit_DishPit_Sprayer_Pole",
             (+4.0, +9.5, cz + 1.00),
             0.020, 0.40, COL_STEEL)
    make_cyl("Kit_DishPit_Sprayer_Nozzle",
             (+4.0, +9.5, cz + 1.20),
             0.04, 0.08, COL_BRASS_DARK, segments=6)
    # Stack of plates ready
    for i in range(8):
        make_cyl(f"Kit_DishPit_PlateStack_{i}",
                 (+5.4, +9.5, cz + 0.82 + i * 0.02),   # on the counter (0.81)
                 0.14, 0.02, COL_WHITE, segments=10)

    # Milk-crate radio — on the floor near the line
    make_box("Kit_MilkCrate",
             (+3.4, +8.7, cz + 0.16),
             (0.34, 0.34, 0.32), (0.62, 0.20, 0.18, 1.0))
    # Slot pattern (just decorative cutouts via darker color)
    for i in range(3):
        for j in range(3):
            make_box(f"Kit_MilkCrate_Slot_{i}_{j}",
                     (+3.4 - 0.10 + i * 0.10,
                      +8.7 - 0.17 + 0.001,
                      cz + 0.16 - 0.10 + j * 0.10),
                     (0.04, 0.001, 0.04),
                     (0.32, 0.10, 0.10, 1.0))
    # Radio on top of the crate
    make_box("Kit_Radio_Body",
             (+3.4, +8.7, cz + 0.40),
             (0.30, 0.22, 0.14), (0.22, 0.18, 0.16, 1.0))
    make_cyl("Kit_Radio_Knob_L",
             (+3.30, +8.59, cz + 0.40),
             0.020, 0.020, COL_BRASS, segments=6, axis='Y')
    make_cyl("Kit_Radio_Knob_R",
             (+3.50, +8.59, cz + 0.40),
             0.020, 0.020, COL_BRASS, segments=6, axis='Y')
    # LED display (red)
    make_box("Kit_Radio_LED",
             (+3.4, +8.59, cz + 0.46),
             (0.10, 0.005, 0.020), (0.96, 0.32, 0.20, 1.0))


# ════════════════════════════════════════════════════════════════
# STATION · PRIVATE DINING (twelve covers maximum, prix fixe)
# ════════════════════════════════════════════════════════════════
def build_private_dining():
    cx, cy = -4.0, +3.0
    cz = MAIN_FLOOR_Z
    gauntlet_marker("Z_PrivateDining", cx, cy, cz, 3.0, 3.0, "III")

    # Long table, 12 covers max (3×4 or 6 per side × 2 + ends)
    pt_x, pt_y, pt_zh = -4.0, +3.0, 0.78
    make_box("PD_Table_Top",
             (pt_x, pt_y, cz + pt_zh),
             (1.20, 3.20, 0.04), COL_LINEN)
    make_box("PD_Table_Skirt",
             (pt_x, pt_y, cz + 0.40),
             (1.10, 3.10, 0.74), COL_WALL_DARK)
    # 6 chairs per side
    for sgn in (-1, +1):
        for j in range(6):
            cy_pos = pt_y - 1.30 + j * 0.52
            cx_pos = pt_x + sgn * 0.84
            make_box(f"PD_Chair_{sgn}_{j}_Seat",
                     (cx_pos, cy_pos, cz + 0.46),
                     (0.42, 0.42, 0.04), COL_VELVET_RED)
            # legs (2026-09-08)
            for lx_ in (-1, 1):
                for ly_ in (-1, 1):
                    make_box(f"PD_Chair_{sgn}_{j}_Leg_{lx_:+d}_{ly_:+d}",
                             (cx_pos + lx_ * 0.17, cy_pos + ly_ * 0.17, cz + 0.23),
                             (0.035, 0.035, 0.46), COL_WALL_DARK)
            make_box(f"PD_Chair_{sgn}_{j}_Back",
                     (cx_pos + sgn * 0.20, cy_pos,
                      cz + 0.82),
                     (0.04, 0.42, 0.70), COL_WALL_DARK)
    # Place settings — 12 plates + glasses
    for sgn in (-1, +1):
        for j in range(6):
            cy_pos = pt_y - 1.30 + j * 0.52
            pl_x = pt_x + sgn * 0.50
            make_cyl(f"PD_Plate_{sgn}_{j}",
                     (pl_x, cy_pos, cz + pt_zh + 0.022),
                     0.12, 0.012, COL_WHITE, segments=10)
            make_cyl(f"PD_Wineglass_{sgn}_{j}",
                     (pl_x - sgn * 0.10, cy_pos + 0.16,
                      cz + pt_zh + 0.10),
                     0.035, 0.16,
                     (0.86, 0.92, 0.94, 0.4), segments=8)
    # Chandelier above
    make_cyl("PD_Chandelier_Core",
             (pt_x, pt_y, MAIN_CEIL_Z - 0.60),
             0.20, 0.40, COL_BRASS)
    make_cyl("PD_Chandelier_Rod",
             (pt_x, pt_y, MAIN_CEIL_Z - 0.20),
             0.02, 0.40, COL_BRASS, segments=6)   # to the ceiling (2026-09-22)
    make_cyl("PD_Chandelier_Ring",
             (pt_x, pt_y, MAIN_CEIL_Z - 0.68),
             0.45, 0.02, COL_BRASS, segments=12)  # the crystals' ring
    for i in range(8):
        ang = i * math.pi / 4
        crx = pt_x + math.cos(ang) * 0.42
        cry = pt_y + math.sin(ang) * 0.42
        make_cyl(f"PD_Chandelier_Crystal_{i}",
                 (crx, cry, MAIN_CEIL_Z - 0.78),
                 0.030, 0.18,
                 (0.96, 0.96, 0.98, 0.7), segments=6)
    # Sideboard with brass candelabra
    make_box("PD_Sideboard",
             (-5.6, +3.0, cz + 0.45),
             (0.50, 1.40, 0.90), COL_WALL_DARK)
    make_box("PD_Sideboard_Top",
             (-5.6, +3.0, cz + 0.92),
             (0.50, 1.40, 0.04), COL_DECK_PLANK_LT)
    # Brass candelabra
    make_cyl("PD_Candelabra_Base",
             (-5.6, +3.0, cz + 0.96),
             0.08, 0.04, COL_BRASS)
    make_cyl("PD_Candelabra_Stem",
             (-5.6, +3.0, cz + 1.18),
             0.020, 0.40, COL_BRASS)
    make_cyl("PD_Candelabra_Ring",   # the arms' ring the holders sit in (2026-09-22)
             (-5.6, +3.0, cz + 1.39),
             0.17, 0.02, COL_BRASS, segments=8)
    for i in range(3):
        ang = i * (2 * math.pi / 3)
        cdx = -5.6 + math.cos(ang) * 0.14
        cdy = +3.0 + math.sin(ang) * 0.14
        make_cyl(f"PD_Candelabra_Arm_{i}_Holder",
                 (cdx, cdy, cz + 1.42),
                 0.025, 0.04, COL_BRASS)
        # Candle
        make_cyl(f"PD_Candelabra_Arm_{i}_Candle",
                 (cdx, cdy, cz + 1.52),
                 0.012, 0.16, COL_LINEN, segments=6)


# ════════════════════════════════════════════════════════════════
# STATION · HELM (Dante's office, upper deck)
# Desk, file cabinet with bottle, leaded window over dining room,
# wife's photo, brass clock from his father's office.
# ════════════════════════════════════════════════════════════════
CLOCK_X = -2.62
PHOTO_X = 2.55
DESK_DY = HELM_DESK_Y + 1.5          # how far the desk moved from where its things were first placed


def build_river_window(cz):
    """The helm's north wall: a wide river window, four tall lights between
    slim mahogany mullions, a deep sill; and outside it the gallery and its rail."""
    x0, x1, sill, head = RIVER_WIN
    wood = (0.40, 0.27, 0.16, 1.0)
    for nm, a, b in (("W", -3.55, x0), ("E", x1, 3.55)):
        make_box(f"Helm_NorthPart_{nm}", ((a + b) / 2.0, 3.0, cz + 1.25), (b - a, 0.10, 2.40), COL_WALL_DARK)
    make_box("Helm_NorthPart_Sill", (0.0, 3.0, cz + 0.025 + sill / 2.0), (x1 - x0, 0.10, sill - 0.05), COL_WALL_DARK)
    make_box("Helm_NorthPart_Head", (0.0, 3.0, (cz + head + UPPER_CEIL_Z) / 2.0), (x1 - x0, 0.10, UPPER_CEIL_Z - cz - head), COL_WALL_DARK)
    make_box("Helm_RiverWindow_Glass", (0.0, 3.0, cz + (sill + head) / 2.0), (x1 - x0, 0.02, head - sill), (0.40, 0.50, 0.58, 0.16))
    n = 4
    for i in range(n + 1):
        wide = 0.10 if i in (0, n) else 0.055
        make_box(f"Helm_RiverWindow_Mull_{i}", (x0 + (x1 - x0) * i / n + (0.05 if i == 0 else -0.05 if i == n else 0.0), 2.99, cz + (sill + head) / 2.0), (wide, 0.12, head - sill), wood)
    make_box("Helm_RiverWindow_Transom", (0.0, 2.99, cz + head - 0.38), (x1 - x0, 0.10, 0.045), wood)
    make_box("Helm_RiverWindow_Board", (0.0, 2.88, cz + sill + 0.02), (x1 - x0 + 0.24, 0.24, 0.04), wood)
    for nm, x in (("W", x0 - 0.05), ("E", x1 + 0.05)):
        make_box(f"Helm_RiverWindow_Casing_{nm}", (x, 2.935, cz + (sill + head) / 2.0), (0.12, 0.03, head - sill + 0.12), wood)
    make_box("Helm_RiverWindow_Casing_Head", (0.0, 2.93, cz + head + 0.06), (x1 - x0 + 0.34, 0.04, 0.13), wood)
    # outside: the gallery's rail
    pale = (0.70, 0.66, 0.58, 1.0)
    y = OPEN_N - 0.10
    for i in range(13):
        x = -5.9 + i * 11.8 / 12
        make_box(f"Bow_Rail_Post_{i}", (x, y, cz + 0.48), (0.05, 0.05, 0.96), pale)
    for k, z in enumerate((0.16, 0.42, 0.68)):
        make_cyl(f"Bow_Rail_Bar_{k}", (0.0, y, cz + z), 0.014, 11.8, pale, segments=8, axis='X')
    make_box("Bow_Rail_Cap", (0.0, y, cz + 0.98), (11.9, 0.09, 0.05), pale)
    # what the game sees out there while the office is not painted yet: dark water, the far bank and its lamps.
    # Named Hull_Bow_*, so the painting set leaves them out (it has the whole river: splat/stages/river_from_helm.json)
    make_box("Hull_Bow_Water", (0.0, 64.4, cz + 0.02), (190.0, 120.0, 0.03), (0.035, 0.05, 0.065, 1.0))
    make_box("Hull_Bow_Quay", (-41.0, 64.4, cz + 0.30), (62.0, 120.0, 0.60), (0.06, 0.055, 0.05, 1.0))
    make_box("Hull_Bow_Far_Bank", (0.0, 124.0, cz + 2.2), (190.0, 1.0, 4.4), (0.03, 0.035, 0.03, 1.0))
    for i, (x, h, w) in enumerate(((-31, 9.5, 4), (-17, 6.0, 7), (-6, 7.5, 6), (7, 11.0, 5), (16, 6.5, 8), (34, 7.0, 9))):
        make_box(f"Hull_Bow_Town_{i}", (float(x), 122.0, cz + h / 2.0), (float(w), 2.0, h), (0.05, 0.045, 0.04, 1.0))
    lamp = (1.0, 0.72, 0.34, 1.0)
    for i, (x, d, h) in enumerate(((-34, 119, 3.1), (-27, 119, 2.2), (-19, 119, 3.4), (-13, 119, 2.0), (-8, 119, 4.2), (-2, 119, 2.3), (4, 119, 2.9),
                                   (7, 119, 6.6), (12, 119, 2.1), (18, 119, 3.6), (25, 119, 2.4), (33, 119, 3.0), (-12, 40, 3.3), (-14, 62, 3.2), (-16, 86, 3.2))):
        make_box(f"Hull_Bow_Lamp_{i}", (float(x), float(d), cz + h), (0.42 if d > 100 else 0.24, 0.1, 0.42 if d > 100 else 0.24), lamp)
        if x > -10 or d > 100:
            make_box(f"Hull_Bow_Glint_{i}", (float(x), d - 16.0, cz + 0.045), (0.36, 26.0, 0.01), (0.34, 0.22, 0.10, 1.0))


def build_helm():
    cx, cy = 0.0, +0.0
    cz = UPPER_FLOOR_Z
    gauntlet_marker("Z_Helm", cx, cy, cz, 3.4, 2.6, "III")

    # Upper deck is smaller — a single rectangular office. We add
    # interior walls reducing it to the helm room only.
    # West wall partition (Y goes -4 to +4)
    make_box("Helm_WestPart",
             (-3.5, 0.0, cz + 1.25),
             (0.10, 6.0, 2.40), COL_WALL_DARK)
    make_box("Helm_EastPart",
             (+3.5, 0.0, cz + 1.25),
             (0.10, 6.0, 2.40), COL_WALL_DARK)
    build_river_window(cz)
    # South wall has the leaded window overlooking the dining
    make_box("Helm_SouthPart_W",
             (-2.5, -3.0, cz + 1.25),
             (2.10, 0.10, 2.40), COL_WALL_DARK)
    make_box("Helm_SouthPart_E",
             (+2.5, -3.0, cz + 1.25),
             (2.10, 0.10, 2.40), COL_WALL_DARK)

    # The architect's LEADED WINDOW overlooking the dining room
    # (2026-09-22: 2.5 m of glass in a 2.9 m opening — 20 cm of air each side)
    make_box("Helm_LeadedWindow",
             (0.0, -3.0, cz + 1.40),
             (2.90, 0.06, 1.40), COL_LEADED_GLASS)
    # Leaded lattice — diamond pattern (just N-S + E-W lines)
    # (2026-10-02: a leaded window reads by its LATTICE — 2 cm cames at 50 cm
    # vanished in the painter; 3.5 cm at 25 cm, and the lead's grey, not brass)
    for i in range(-5, 6):
        make_box(f"Helm_LWindow_MullV_{i}",
                 (i * 0.25, -3.0, cz + 1.40),
                 (0.035, 0.09, 1.40), COL_LEAD_CAME)   # proud of the 6 cm pane both sides
    for j in range(-2, 3):
        make_box(f"Helm_LWindow_MullH_{j}",
                 (0.0, -3.0, cz + 1.40 + j * 0.28),
                 (2.90, 0.09, 0.035), COL_LEAD_CAME)
    make_box("Helm_LWindow_Frame_T",
             (0.0, -3.0, cz + 2.16),
             (2.90, 0.06, 0.10), COL_WALL_DARK)
    make_box("Helm_LWindow_Frame_B",
             (0.0, -3.0, cz + 0.64),
             (2.90, 0.06, 0.10), COL_WALL_DARK)

    # Carpet — oxblood, the helm's only soft surface
    make_box("Helm_Carpet",
             (0.0, 0.0, cz + 0.014),
             (6.4, 5.6, 0.008), (0.42, 0.16, 0.14, 1.0))

    # The desk — heavy mahogany; he sits south of it and faces the river window
    dk_x, dk_y = 0.0, HELM_DESK_Y
    make_box("Helm_Desk_Top",
             (dk_x, dk_y, cz + 0.78),
             (2.00, 1.00, 0.06), COL_WALL_DARK)
    make_box("Helm_Desk_Skirt",
             (dk_x, dk_y, cz + 0.37),
             (1.90, 0.92, 0.76), (0.30, 0.20, 0.14, 1.0))   # reaches the top (2026-09-22: 2 cm short)
    # Desk drawers
    for sgn in (-1, +1):
        make_box(f"Helm_Desk_Drawer_{sgn}",
                 (dk_x + sgn * 0.78, dk_y, cz + 0.36),
                 (0.06, 0.86, 0.30), (0.42, 0.30, 0.18, 1.0))
    # Brass desk lamp
    make_cyl("Helm_DeskLamp_Base",
             (dk_x - 0.60, dk_y - 0.30, cz + 0.84),
             0.07, 0.04, COL_BRASS)
    make_cyl("Helm_DeskLamp_Pole",
             (dk_x - 0.60, dk_y - 0.30, cz + 0.97),
             0.014, 0.26, COL_BRASS)
    make_cyl("Helm_DeskLamp_Shade",
             (dk_x - 0.60, dk_y - 0.30, cz + 1.16),
             0.10, 0.14, (0.92, 0.78, 0.46, 1.0), segments=10)
    # (2026-10-19) No photograph on the desk: "the photograph of his wife on
    # the wall opposite the desk" (ch4) — build_emperor_props hangs it. The
    # desk copy stood in the card insert's line of sight.
    # The brass clock from Dante's father's office — on the wall
    make_cyl("Helm_FathersClock",
             (CLOCK_X, +2.95, cz + 1.80),
             0.24, 0.06, COL_BRASS, segments=12, axis='Y')
    # Clock face inside
    make_cyl("Helm_FathersClock_Face",
             (CLOCK_X, +2.91, cz + 1.80),
             0.20, 0.005, COL_LINEN, segments=12, axis='Y')
    # Hands
    make_box("Helm_FathersClock_HandH",
             (CLOCK_X, +2.90, cz + 1.83),
             (0.04, 0.001, 0.10), COL_BLACK)
    make_box("Helm_FathersClock_HandM",
             (CLOCK_X, +2.90, cz + 1.78),
             (0.02, 0.001, 0.16), COL_BLACK)

    # File cabinet — with the bottle. East wall.
    make_box("Helm_FileCab_Body",
             (+3.0, +2.0, cz + 0.62),
             (0.50, 0.50, 1.24), COL_WALL_DARK)
    # 3 drawer fronts
    for i in range(3):
        dz = cz + 0.18 + i * 0.42
        make_box(f"Helm_FileCab_Drawer_{i}",
                 (+3.0, +1.74, dz),
                 (0.42, 0.02, 0.36), (0.42, 0.30, 0.18, 1.0))
        make_box(f"Helm_FileCab_Pull_{i}",
                 (+3.0, +1.72, dz),
                 (0.16, 0.04, 0.04), COL_BRASS)
    # The bottle on top of the cabinet (the canon detail)
    make_cyl("Helm_FileCab_Bottle",
             (+3.0, +2.0, cz + 1.34),
             0.05, 0.20, COL_BOTTLE_BROWN, segments=8)
    make_cyl("Helm_FileCab_Bottle_Cap",
             (+3.0, +2.0, cz + 1.46),
             0.04, 0.04, COL_BRASS_DARK, segments=8)
    # Glass next to the bottle
    make_cyl("Helm_FileCab_Glass",
             (+2.78, +2.0, cz + 1.28),
             0.04, 0.08, (0.86, 0.92, 0.94, 0.5), segments=10)
    # A brass wall sconce over the cabinet, on the east partition's face
    # (2026-09-24: the bourbon corner had no light near it — the desk
    # lamp is 5 m off — and the insert on Dante's bottle rendered black;
    # a practical needs a fixture to come from)
    make_box("Helm_Sconce_Plate", (+3.44, +2.0, cz + 1.85), (0.02, 0.10, 0.16), COL_BRASS)
    make_box("Helm_Sconce_Arm", (+3.39, +2.0, cz + 1.85), (0.08, 0.02, 0.02), COL_BRASS)
    make_cyl("Helm_Sconce_Shade", (+3.29, +2.0, cz + 1.83), 0.06, 0.10,
             (0.92, 0.70, 0.40, 1.0), segments=10)

    # Office chair behind the desk
    ch_x, ch_y = 0.0, HELM_DESK_Y - 0.90
    make_box("Helm_OfficeChair_Seat",
             (ch_x, ch_y, cz + 0.50),
             (0.50, 0.50, 0.10), COL_LEATHER_OX)
    make_box("Helm_OfficeChair_Back",
             (ch_x, ch_y - 0.22, cz + 1.10),
             (0.50, 0.10, 0.90), COL_LEATHER_OX)
    make_cyl("Helm_OfficeChair_Post",
             (ch_x, ch_y, cz + 0.28),
             0.04, 0.50, COL_BLACK)
    # 5-prong base
    for i in range(5):
        ang = i * (2 * math.pi / 5)
        make_box(f"Helm_OfficeChair_Prong_{i}",
                 (ch_x + math.cos(ang) * 0.20,
                  ch_y + math.sin(ang) * 0.20,
                  cz + 0.04),
                 (0.32, 0.06, 0.04), COL_BLACK)

    # Books on a small shelf behind the desk
    make_box("Helm_BookShelf",
             (-3.30, -2.0, cz + 1.50),   # on the west partition (2026-09-22: 30 cm off it)
             (0.30, 1.20, 0.04), COL_WALL_DARK)
    for i in range(6):
        col = [COL_LEATHER_OX, COL_LEATHER_BLACK, COL_BRASS_DARK,
               COL_WALL_DARK][i % 4]
        make_box(f"Helm_Book_{i}",
                 (-3.30, -2.0 - 0.40 + i * 0.16, cz + 1.64),
                 (0.20, 0.12, 0.24), col)


# ════════════════════════════════════════════════════════════════
# STATION · OFFICE STAIRCASE
# The iron stair from helm down to dining room (architect's pride)
# ════════════════════════════════════════════════════════════════
def build_office_staircase():
    cx, cy = +3.0, -3.0
    cz = UPPER_FLOOR_Z
    gauntlet_marker("Z_OfficeStaircase", cx, cy, cz, 1.6, 1.6, "III")

    # Cutout in the upper floor where the stair drops — a darker
    # square so the floor reads as having an opening
    make_box("OS_FloorCutout",
             (cx, cy, cz - 0.06),
             (1.20, 1.40, 0.04), (0.06, 0.04, 0.04, 1.0))
    # Iron stair treads — straight stair descending south
    for i in range(10):
        tz = cz - i * 0.26
        ty = cy + 0.60 - i * 0.30
        make_box(f"OS_Tread_{i}",
                 (cx, ty, tz),
                 (1.00, 0.32, 0.04), (0.20, 0.20, 0.22, 1.0))
        # Stringer (the iron side rail beam)
        for sgn in (-1, +1):
            make_box(f"OS_Stringer_{i}_{sgn}",
                     (cx + sgn * 0.50, ty, tz - 0.16),   # under the tread's edge (2026-09-22: 3 cm outside it)
                     (0.04, 0.32, 0.32), COL_BLACK)
    # Iron railing (a continuous rail on both sides)
    for sgn in (-1, +1):
        # Top rail
        make_cyl(f"OS_RailTop_{sgn}",
                 (cx + sgn * 0.53, cy - 1.0, cz - 1.0),
                 0.024, 3.20, COL_BLACK, segments=6, axis='Y')
        # Vertical balusters
        for i in range(8):
            by_pos = cy + 0.60 - i * 0.40
            b_h = 0.90 if i == 7 else 0.80   # the last one reaches the rail (2026-09-22)
            make_cyl(f"OS_Baluster_{sgn}_{i}",
                     (cx + sgn * 0.53, by_pos,
                      cz - i * 0.26 + b_h / 2.0 - 0.10),
                     0.012, b_h, COL_BLACK)


# ════════════════════════════════════════════════════════════════
# THE LIGHT WELL + THE HELM'S PANELLING (2026-10-22, pass 143)
# ════════════════════════════════════════════════════════════════
def build_light_well():
    """The well's edges (a cased beam under the cut, an iron balustrade
    with a brass cap round the three open sides on the upper deck), the
    helm's south wall closed under and over the leaded window (the cut
    left a 60 cm slot under its sill straight down to the dining room),
    and the helm panelled: a chair rail and raised panels below it on all
    four walls (the walls were one dark plane each)."""
    cz = UPPER_FLOOR_Z
    x0, x1, y0, y1 = ATRIUM
    beam = (0.34, 0.24, 0.15, 1.0)
    iron = (0.16, 0.15, 0.15, 1.0)
    cap = (0.74, 0.58, 0.28, 1.0)
    # the cased beam round the cut, under the deck
    for nm, y in (("S", y0 - 0.08), ("N", y1 + 0.08)):
        make_box(f"Well_Beam_{nm}", ((x0 - 0.16 + x1) / 2.0, y, MAIN_CEIL_Z - 0.13), (x1 - x0 + 0.16, 0.16, 0.26), beam)
    make_box("Well_Beam_W", (x0 - 0.08, (y0 + y1) / 2.0, MAIN_CEIL_Z - 0.13), (0.16, y1 - y0, 0.26), beam)
    # the E side is the bar partition carried up to the upper ceiling
    make_box("Well_Wall_E", (x1 + 0.10, (y0 + y1) / 2.0, (MAIN_CEIL_Z + 0.05 + UPPER_CEIL_Z) / 2.0),
             (0.20, y1 - y0, UPPER_CEIL_Z - MAIN_CEIL_Z - 0.05), COL_WALL_DARK)
    make_box("Well_Wall_E_Cornice", (x1 - 0.03, (y0 + y1) / 2.0, UPPER_CEIL_Z - 0.10), (0.06, y1 - y0, 0.12), beam)
    # the balustrade on the upper deck: S and W sides (N is the helm wall, E the partition)
    runs = (("S", (x0, y0 - 0.05), (x1, y0 - 0.05)), ("W", (x0 - 0.05, y0), (x0 - 0.05, y1)))
    for nm, (ax, ay), (bx, by) in runs:
        L = math.hypot(bx - ax, by - ay)
        along_x = abs(bx - ax) > 0.01
        n = max(2, int(round(L / 0.12)))
        for k in range(n + 1):
            t = k / n
            px, py = ax + (bx - ax) * t, ay + (by - ay) * t
            if k % 8 == 0 or k == n:
                make_box(f"Well_Rail_{nm}_Post_{k}", (px, py, cz + 0.50), (0.07, 0.07, 1.00), iron)
            else:
                make_cyl(f"Well_Rail_{nm}_Baluster_{k}", (px, py, cz + 0.47), 0.010, 0.86, iron, segments=6)
        mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
        make_box(f"Well_Rail_{nm}_Shoe", (mx, my, cz + 0.03), ((L + 0.07) if along_x else 0.06, 0.06 if along_x else (L + 0.07), 0.06), iron)
        make_box(f"Well_Rail_{nm}_Cap", (mx, my, cz + 1.02), ((L + 0.09) if along_x else 0.08, 0.08 if along_x else (L + 0.09), 0.04), cap)
    # the helm's south wall closed under the sill and over the head
    make_box("Helm_SouthPart_Sill", (0.0, -3.0, (cz + cz + 0.59) / 2.0), (2.90, 0.10, 0.59), COL_WALL_DARK)
    make_box("Helm_SouthPart_Head", (0.0, -3.0, (cz + 2.21 + UPPER_CEIL_Z) / 2.0), (2.90, 0.10, UPPER_CEIL_Z - cz - 2.21), COL_WALL_DARK)
    # the panelling: chair rail at 0.92, raised panels under it
    rail = (0.44, 0.30, 0.18, 1.0)
    panel = (0.36, 0.25, 0.16, 1.0)
    walls = (  # name, axis, fixed coordinate (the face), into-room sign, start, end, skips
        ("W", 'Y', -3.45, +1, -2.95, 2.95, ()),
        ("E", 'Y', +3.45, -1, -2.95, 2.95, ((-2.88, -1.92),)),
        ("N", 'X', +2.95, -1, -3.45, 3.45, ((RIVER_WIN[0] - 0.14, RIVER_WIN[1] + 0.14),)),
        ("S", 'X', -2.95, +1, -3.45, 3.45, ((-1.50, 1.50), (1.72, 2.68))),
    )
    for nm, ax, f, d, a, b, skips in walls:
        segs, cur = [], a
        for s0, s1 in skips:
            segs.append((cur, s0)); cur = s1
        segs.append((cur, b))
        for si, (u0, u1) in enumerate(segs):
            L = u1 - u0
            if L < 0.2:
                continue
            uc = (u0 + u1) / 2.0
            def P(u, off):
                return (f + d * off, u, None) if ax == 'Y' else (u, f + d * off, None)
            def B(name, u, off, z, su, st, sz, col):
                px, py, _ = P(u, off)
                make_box(name, (px, py, z), (st, su, sz) if ax == 'Y' else (su, st, sz), col)
            B(f"Helm_Wainscot_{nm}{si}_Rail", uc, 0.02, cz + 0.92, L, 0.04, 0.07, rail)
            n = max(1, int(round(L / 0.70)))
            w = L / n
            for k in range(n):
                B(f"Helm_Wainscot_{nm}{si}_Panel_{k}", u0 + w * (k + 0.5), 0.008, cz + 0.50, w - 0.14, 0.016, 0.56, panel)


# ════════════════════════════════════════════════════════════════
# LOWER DECK — CATERING OFFICE, CARD ROOM, BACK ROOM,
# STAFF LOCKER ROOM, BACK CORRIDOR
# ════════════════════════════════════════════════════════════════
def build_lower_deck_partitions():
    """The lower deck is 'the empire under the empire' — a tight
    corridor connecting tiny purpose-built rooms."""
    cz = LOWER_FLOOR_Z
    # ── BACK CORRIDOR runs E-W along Y=+2 (north section)
    # Wall between corridor (north) and the rooms (south)
    # 3 doors cut: catering office, card room, back room
    # Corridor north wall is the hull at Y=+12 (not built here)
    # Corridor south wall pieces
    # both end pieces stop at the hull's inner face (2026-09-23: 10 cm into it)
    make_box("LD_Corr_S_W", (-3.95, +2.0, cz + 1.20),
             (3.9, 0.10, 2.30), COL_WALL_PAPER)
    make_box("LD_Corr_S_C", (+1.0, +2.0, cz + 1.20),
             (2.0, 0.10, 2.30), COL_WALL_PAPER)
    make_box("LD_Corr_S_E", (+4.55, +2.0, cz + 1.20),
             (2.7, 0.10, 2.30), COL_WALL_PAPER)
    # Above-door headers (3 doorways)
    for dx in [-1.5, +2.5, +5.4]:
        make_box(f"LD_Corr_AboveDoor_{int(dx*10)}",
                 (dx, +2.0, cz + 2.20),
                 (1.0, 0.10, 0.30), COL_WALL_PAPER)

    # Catering office (west) — walls at X=-3 dividing it from card room
    make_box("LD_CatOf_E_Wall_S", (-3.0, -2.0, cz + 1.20),
             (0.10, 6.0, 2.30), COL_WALL_PAPER)
    # Card room (center) — walls at X=+1.5 dividing from back room
    make_box("LD_Card_E_Wall_S", (+1.5, -2.0, cz + 1.20),
             (0.10, 6.0, 2.30), COL_WALL_PAPER)
    # Back room (east center) — walls at X=+4.0 dividing from
    # staff locker
    make_box("LD_Back_E_Wall_S", (+4.0, -2.0, cz + 1.20),
             (0.10, 6.0, 2.30), COL_WALL_PAPER)
    # Staff locker room — east of X=+4
    # Staff exit south wall — already the hull
    # Wall between rooms (Y=-5 to +2) and staff exit corridor
    # (south, Y<-5)
    make_box("LD_Rooms_S_Wall", (0.0, -5.0, cz + 1.20),
             (12.0, 0.10, 2.30), COL_WALL_PAPER)
    # Cut for staff exit doorway at Y=-5, X=+5
    # (skip a 1.2m segment — handled by NOT building that piece)
    # actually rebuild with gap:
    # We rebuild it as 2 segments:
    # Remove the big single wall added above by overwriting — but
    # we already added it. For visual purposes here we just paint a
    # door on top. (Cleaner pass later.)

    # Lower deck carpet — dark + utilitarian
    make_box("LD_Carpet",
             (0.0, -1.5, cz + 0.013),
             (11.8, 7.0, 0.008), COL_CARPET_DARK)
    # Corridor floor (more institutional vinyl)
    make_box("LD_Corr_Floor",
             (0.0, +6.0, cz + 0.013),
             (11.8, 5.0, 0.008), (0.42, 0.40, 0.38, 1.0))


def build_back_corridor():
    """Time clock, coat rack, bulletin board, schedule, door to
    side door."""
    cx, cy = 0.0, +6.0
    cz = LOWER_FLOOR_Z
    gauntlet_marker("Z_BackCorridor", cx, cy, cz, 4.0, 2.0, "III")

    # Time clock — east wall at Y=+5 (south side of corridor)
    # (2026-09-22: the clock hung 15 cm off the wall, its display and
    # slot 4 cm off the clock, the rack 15 cm under it on nothing)
    make_box("BC_TimeClock_Body",
             (+5.75, +5.5, cz + 1.50),
             (0.30, 0.20, 0.40), COL_BLACK)
    # Display
    make_box("BC_TimeClock_Display",
             (+5.59, +5.5, cz + 1.60),
             (0.020, 0.16, 0.16),
             (0.32, 0.96, 0.42, 1.0))
    # Slot
    make_box("BC_TimeClock_Slot",
             (+5.59, +5.5, cz + 1.40),
             (0.020, 0.10, 0.020), COL_LINEN)
    # Card rack below (with time cards), on the wall
    make_box("BC_TimeCard_Rack",
             (+5.81, +5.5, cz + 0.95),
             (0.18, 0.40, 0.40),
             (0.42, 0.30, 0.18, 1.0))
    for i in range(8):
        make_box(f"BC_TimeCard_{i}",
                 (+5.73, +5.5 - 0.18 + i * 0.04, cz + 1.10),   # in the rack
                 (0.006, 0.04, 0.20), COL_PAPER)

    # Coat rack — east-center
    make_box("BC_CoatRack_Base",
             (+1.0, +5.4, cz + 0.04),
             (0.40, 0.10, 0.08), COL_BLACK)
    make_cyl("BC_CoatRack_Pole",
             (+1.0, +5.4, cz + 1.00),
             0.030, 1.90, COL_BLACK)
    # Hook arms
    # (2026-09-22: the hooks were vertical pegs 15 cm out from the
    # pole, in the air; the coats hung 25 cm under them)
    for i in range(4):
        ang = i * (math.pi / 2)
        hx = +1.0 + math.cos(ang) * 0.11
        hy = +5.4 + math.sin(ang) * 0.11
        make_cyl(f"BC_CoatRack_Hook_{i}",
                 (hx, hy, cz + 1.80),
                 0.012, 0.22, COL_BRASS_DARK, segments=4,
                 axis='X' if i % 2 == 0 else 'Y')
    # 2 coats hanging on it
    for i in range(2):
        col = [COL_VELVET_RED, COL_LEATHER_BLACK][i]
        ang = i * (math.pi / 2)
        cx_pos = +1.0 + math.cos(ang) * 0.18
        cy_pos = +5.4 + math.sin(ang) * 0.18
        # (pass 818) hung off its hook arm, not a slab
        from _props.decor import make_hanging_coat
        nx_, ny_ = math.cos(ang), math.sin(ang)
        make_hanging_coat(f"BC_Coat_{i}", (1.0 + nx_ * 0.20, 5.4 + ny_ * 0.20, cz + 1.80), (nx_, ny_), col,
                          length=0.90, width=0.28, sleeves=False, seed=30 + i)

    # Bulletin board — west wall
    # (2026-09-22: the board hung 0.5 m off the hull wall, and the
    # notices' y was computed from its x — they hung at y -5.9..-4.9,
    # in the catering office, on nothing)
    make_box("BC_Bulletin_Board",
             (-5.88, +6.0, cz + 1.60),
             (0.04, 1.40, 0.90), (0.62, 0.46, 0.28, 1.0))
    make_box("BC_Bulletin_Frame",
             (-5.89, +6.0, cz + 1.60),
             (0.02, 1.50, 1.00), COL_WALL_DARK)
    # Schedule + notices (paper rectangles pinned)
    for i in range(8):
        col_i = i % 4
        row_i = i // 4
        py = +6.0 - 0.51 + col_i * 0.34
        pz = cz + 1.30 + row_i * 0.36
        make_box(f"BC_Notice_{i}",
                 (-5.8575, py, pz),
                 (0.005, 0.22, 0.22), COL_PAPER)
    # Big "SCHEDULE" sheet center
    make_box("BC_Schedule",
             (-5.8575, +6.0, cz + 1.75),
             (0.005, 0.42, 0.50), COL_PAPER_AGED)


def build_catering_office():
    """Catering desk, phone (ringing), 8-year filing cabinet."""
    cx, cy = -4.5, -1.5
    cz = LOWER_FLOOR_Z
    gauntlet_marker("Z_CateringOffice", cx, cy, cz, 2.4, 2.4, "III")

    # Desk — small office desk
    dk_x, dk_y = -4.5, -1.0
    make_box("Cat_Desk_Top",
             (dk_x, dk_y, cz + 0.74),
             (1.40, 0.70, 0.04), COL_WALL_DARK)
    for sx in (-1, +1):
        for sy in (-1, +1):
            make_cyl(f"Cat_Desk_Leg_{sx}_{sy}",
                     (dk_x + sx * 0.62, dk_y + sy * 0.30,
                      cz + 0.37),
                     0.022, 0.74, (0.32, 0.22, 0.14, 1.0))
    # Phone — beige rotary on the desk (it's ringing)
    make_box("Cat_Phone_Body",
             (dk_x + 0.40, dk_y - 0.10, cz + 0.81),    # (pass 388) on the desk (cz + 0.76), not 3 cm in it
             (0.20, 0.30, 0.10), (0.92, 0.86, 0.74, 1.0))
    make_box("Cat_Phone_Handset",
             (dk_x + 0.40, dk_y - 0.10, cz + 0.88),
             (0.10, 0.30, 0.04), (0.86, 0.78, 0.66, 1.0))
    # Spiral cord
    for i in range(4):
        zoff = i * 0.025
        make_cyl(f"Cat_Phone_Cord_{i}",
                 (dk_x + 0.40, dk_y - 0.26, cz + 0.83 + zoff),
                 0.012, 0.02,
                 (0.62, 0.52, 0.38, 1.0), segments=6, axis='Y')
    # Paperwork — stacked + dated entries
    for i in range(3):
        make_box(f"Cat_Paper_Stack_{i}",
                 (dk_x - 0.30, dk_y, cz + 0.766 + i * 0.012),
                 (0.20, 0.28, 0.012), COL_PAPER_AGED)
    # File cabinet — 4 drawer, holds 8 years of contracts
    make_box("Cat_FileCab_Body",
             (-5.50, -2.5, cz + 0.80),
             (0.50, 0.60, 1.60), COL_BLACK)
    for i in range(4):
        dz = cz + 0.30 + i * 0.36
        make_box(f"Cat_FileCab_Drawer_{i}",
                 (-5.50, -2.20, dz),
                 (0.46, 0.02, 0.30), (0.32, 0.30, 0.32, 1.0))
        make_box(f"Cat_FileCab_Handle_{i}",
                 (-5.50, -2.18, dz),
                 (0.20, 0.04, 0.04), COL_BRASS_DARK)
    # Labels on each drawer (decades of contracts)
    for i, year in enumerate(['16-17', '18-19', '20-21', '22-24']):
        # Just decorative box
        make_box(f"Cat_FileCab_Label_{i}",
                 (-5.49, -2.18, cz + 0.36 + i * 0.36),
                 (0.001, 0.10, 0.04), COL_PAPER_AGED)
    # A wall calendar
    make_box("Cat_WallCalendar",
             (-5.89, -1.0, cz + 1.70),
             (0.02, 0.50, 0.60), COL_PAPER)
    # An office chair
    make_box("Cat_OfficeChair_Seat",
             (-4.5, -1.7, cz + 0.46),
             (0.46, 0.46, 0.08), COL_LEATHER_BLACK)
    make_box("Cat_OfficeChair_Back",
             (-4.5, -1.92, cz + 0.82),
             (0.46, 0.06, 0.66), COL_LEATHER_BLACK)
    make_cyl("Cat_OfficeChair_Post",
             (-4.5, -1.7, cz + 0.26),
             0.030, 0.40, COL_BLACK)
    make_cyl("Cat_OfficeChair_Base",   # (2026-09-22: the post began 6 cm up)
             (-4.5, -1.7, cz + 0.03),
             0.25, 0.06, COL_BLACK, segments=10)


def build_card_room():
    """Saturday-night 5-card stud, green felt, regulars' chairs.
    Felt is original (since the seventies)."""
    cx, cy = -1.0, -1.0
    cz = LOWER_FLOOR_Z
    gauntlet_marker("Z_CardRoom", cx, cy, cz, 2.4, 2.4, "III")

    # Round felt table
    tb_x, tb_y = -1.0, -1.0
    make_cyl("Card_Table_Top",
             (tb_x, tb_y, cz + 0.75),
             0.90, 0.04, COL_FELT_GREEN, segments=16)
    # Rail around the table (oxblood leather). (pass 386) A RING: it was a
    # solid disc 0.94 m across laid over the whole felt — the "round felt
    # table" was a leather lid, and the deck and the chips lay inside it.
    from _props.geometry import make_lathe as _ring
    _ring("Card_Table_Rail", (tb_x, tb_y, cz + 0.77),
          [(0.86, 0.0), (0.94, 0.0), (0.94, 0.04), (0.86, 0.04)], COL_LEATHER_OX, segments=24)
    # Pedestal
    make_cyl("Card_Table_Pedestal",
             (tb_x, tb_y, cz + 0.36),
             0.14, 0.74, COL_WALL_DARK)
    # 4-prong base (poker table with stable footing)
    for i in range(4):
        ang = i * (math.pi / 2)
        make_box(f"Card_Table_Prong_{i}",
                 (tb_x + math.cos(ang) * 0.30,
                  tb_y + math.sin(ang) * 0.30,
                  cz + 0.04),
                 (0.50, 0.10, 0.06), COL_WALL_DARK)
    # 5 chairs around the table
    for i in range(5):
        ang = i * (2 * math.pi / 5) + math.pi / 2
        ch_x = tb_x + math.cos(ang) * 1.30
        ch_y = tb_y + math.sin(ang) * 1.30
        make_box(f"Card_Chair_{i}_Seat",
                 (ch_x, ch_y, cz + 0.46),
                 (0.42, 0.42, 0.08), COL_LEATHER_OX)
        for lx_ in (-1, 1):   # legs (2026-09-22: the seats hung at 0.42)
            for ly_ in (-1, 1):
                make_box(f"Card_Chair_{i}_Leg_{lx_:+d}_{ly_:+d}",
                         (ch_x + lx_ * 0.17, ch_y + ly_ * 0.17, cz + 0.21),
                         (0.035, 0.035, 0.42), COL_WALL_DARK)
        # Back on the OUTSIDE of the ring — the player faces the table
        # (2026-09-07: the sign was flipped and every chair faced away)
        bk_dx = math.cos(ang) * 0.22
        bk_dy = math.sin(ang) * 0.22
        make_box(f"Card_Chair_{i}_Back",
                 (ch_x + bk_dx, ch_y + bk_dy, cz + 0.90),   # from the seat's top
                 (0.42, 0.06, 0.80), COL_WALL_DARK)
    # Cards + chips on the table
    # Card deck
    make_box("Card_Deck_Stack",
             (tb_x, tb_y, cz + 0.78),      # on the felt (its top is cz + 0.77)
             (0.06, 0.10, 0.02), COL_LINEN)
    # 5 chip stacks
    for i in range(5):
        ang = i * (2 * math.pi / 5) + math.pi / 4
        stk_x = tb_x + math.cos(ang) * 0.45
        stk_y = tb_y + math.sin(ang) * 0.45
        for j in range(6):
            col = [(0.92, 0.92, 0.92, 1.0),
                   (0.62, 0.18, 0.18, 1.0),
                   (0.18, 0.32, 0.62, 1.0)][i % 3]
            make_cyl(f"Card_Chip_{i}_{j}",
                     (stk_x, stk_y, cz + 0.774 + j * 0.008),   # stacked on the felt
                     0.020, 0.008, col, segments=8)
    # Pendant lamp over table (low, intimate)
    make_box("Card_Pendant_Cord",
             (tb_x, tb_y, cz + 1.89),   # shade top to the ceiling (2026-09-22: 60 cm short)
             (0.02, 0.02, 1.02), COL_BLACK)
    make_cyl("Card_Pendant_Shade",
             (tb_x, tb_y, cz + 1.30),
             0.30, 0.16, (0.42, 0.30, 0.18, 1.0), segments=10)


def build_back_room():
    """High-stakes table, by invitation only, no sign on the door."""
    cx, cy = +2.5, -1.0
    cz = LOWER_FLOOR_Z
    gauntlet_marker("Z_BackRoom", cx, cy, cz, 2.4, 2.4, "III")

    # Smaller felt table (more private) — different green
    tb_x, tb_y = +2.5, -1.0
    make_cyl("Back_Table_Top",
             (tb_x, tb_y, cz + 0.75),
             0.80, 0.04, (0.22, 0.42, 0.30, 1.0), segments=14)
    # (pass 386) a ring, as the card table's: the disc covered the felt and the cash
    from _props.geometry import make_lathe as _ring
    _ring("Back_Table_Rail", (tb_x, tb_y, cz + 0.77),
          [(0.76, 0.0), (0.84, 0.0), (0.84, 0.04), (0.76, 0.04)], COL_LEATHER_BLACK, segments=24)
    make_cyl("Back_Table_Pedestal",
             (tb_x, tb_y, cz + 0.36),
             0.14, 0.74, COL_WALL_DARK)
    # 4 chairs (smaller room)
    for i in range(4):
        ang = i * (math.pi / 2) + math.pi / 4
        ch_x = tb_x + math.cos(ang) * 1.20
        ch_y = tb_y + math.sin(ang) * 1.20
        make_box(f"Back_Chair_{i}_Seat",
                 (ch_x, ch_y, cz + 0.46),
                 (0.42, 0.42, 0.08), COL_LEATHER_BLACK)
        # legs (2026-09-08)
        for lx_ in (-1, 1):
            for ly_ in (-1, 1):
                make_box(f"Back_Chair_{i}_Leg_{lx_:+d}_{ly_:+d}",
                         (ch_x + lx_ * 0.17, ch_y + ly_ * 0.17, cz + 0.22),
                         (0.035, 0.035, 0.44), COL_LEATHER_BLACK)
        bk_dx = -math.cos(ang) * 0.22
        bk_dy = -math.sin(ang) * 0.22
        make_box(f"Back_Chair_{i}_Back",
                 (ch_x + bk_dx, ch_y + bk_dy, cz + 0.96),
                 (0.42, 0.06, 0.80), (0.16, 0.14, 0.14, 1.0))
    # Huge stack of $100s in the middle (the high-stakes feel)
    for i in range(10):
        make_box(f"Back_Cash_Stack_{i}",
                 (tb_x, tb_y, cz + 0.773 + i * 0.006),     # stacked on the felt
                 (0.16, 0.06, 0.006), (0.42, 0.62, 0.42, 1.0))
    # Black-shaded pendant (more intimate, more shadow)
    make_box("Back_Pendant_Cord",
             (tb_x, tb_y, cz + 1.89),   # shade top to the ceiling (2026-09-22)
             (0.02, 0.02, 1.02), COL_BLACK)
    make_cyl("Back_Pendant_Shade",
             (tb_x, tb_y, cz + 1.30),
             0.28, 0.16, COL_BLACK, segments=10)
    # The door — NO SIGN (just the door, all dark wood, no markings)
    make_box("Back_Door",
             (+2.5, +2.04, cz + 1.05),
             (0.90, 0.04, 2.10), (0.20, 0.14, 0.10, 1.0))
    # Brass knob
    make_box("Back_Door_Knob",
             (+2.95, +2.06, cz + 1.05),
             (0.04, 0.04, 0.04), COL_BRASS_DARK)


def build_staff_locker_room():
    """Lockers (Sammy's nameplate at the end since '83), bench."""
    cx, cy = +5.0, -1.0
    cz = LOWER_FLOOR_Z
    gauntlet_marker("Z_StaffLocker", cx, cy, cz, 1.8, 2.4, "III")

    # 8 lockers in a row along the east wall
    for i in range(8):
        lz = cz + 1.00
        lx = HULL_X_E - 0.30
        ly = -4.0 + i * 0.50
        make_box(f"SL_Locker_{i}_Body",
                 (lx, ly, lz),
                 (0.40, 0.42, 1.90), (0.42, 0.46, 0.52, 1.0))
        # Door + handle
        make_box(f"SL_Locker_{i}_DoorSeam",
                 (lx - 0.21, ly, lz),
                 (0.02, 0.40, 1.80), (0.30, 0.32, 0.36, 1.0))
        make_box(f"SL_Locker_{i}_Handle",
                 (lx - 0.23, ly + 0.12, lz),
                 (0.02, 0.06, 0.06), COL_BRASS_DARK)
        # Vent grille on door
        for j in range(3):
            make_box(f"SL_Locker_{i}_Vent_{j}",
                     (lx - 0.22, ly, lz + 0.60 + j * 0.08),
                     (0.005, 0.20, 0.02), COL_BLACK)
        # Nameplate (small label)
        col = COL_BRASS if i == 7 else COL_PAPER_AGED
        make_box(f"SL_Locker_{i}_Plate",
                 (lx - 0.22, ly, lz + 0.85),
                 (0.005, 0.20, 0.06), col)
    # Sammy's nameplate (the brass one, locker 7 = "the end")
    # Already painted brass above. Add a small detail on top.
    make_box("SL_Sammy_NameDetail",
             (HULL_X_E - 0.52, -4.0 + 7 * 0.50, cz + 1.85),
             (0.005, 0.12, 0.02), COL_BLACK)

    # Bench in the center where staff change shoes
    bn_x, bn_y = +4.5, -1.0
    make_box("SL_Bench_Seat",
             (bn_x, bn_y, cz + 0.40),
             (0.30, 1.80, 0.06), COL_DECK_PLANK)
    for sy in (-1, +1):
        make_box(f"SL_Bench_Leg_{sy}",
                 (bn_x, bn_y + sy * 0.80, cz + 0.20),
                 (0.30, 0.06, 0.40), COL_DECK_PLANK)

    # A pair of shoes on the bench (the canon ones change shoes)
    for i in range(2):
        make_box(f"SL_Shoes_{i}_Sole",
                 (bn_x, bn_y + 0.40 + i * 0.16, cz + 0.45),
                 (0.10, 0.12, 0.04), COL_LEATHER_BLACK)
        make_box(f"SL_Shoes_{i}_Upper",
                 (bn_x, bn_y + 0.40 + i * 0.16, cz + 0.51),
                 (0.10, 0.10, 0.08), COL_LEATHER_BLACK)


# ════════════════════════════════════════════════════════════════
# THRESHOLDS · STAFF EXIT + GANGWAY (SIDE DOOR painted earlier)
# ════════════════════════════════════════════════════════════════
def build_staff_exit():
    cx, cy = +5.0, -5.5
    cz = LOWER_FLOOR_Z
    gauntlet_marker("Z_StaffExit", cx, cy, cz, 1.6, 1.0, "III")
    # Door on south wall
    make_box("StaffExit_Door",
             (+5.0, -5.04, cz + 1.05),
             (1.00, 0.06, 2.10), COL_WALL_DARK)
    make_box("StaffExit_Door_Knob",
             (+5.40, -5.01, cz + 1.05),
             (0.04, 0.04, 0.04), COL_BRASS_DARK)
    # EXIT sign (the only painted text)
    make_box("StaffExit_ExitSign",
             (+5.0, -5.05, cz + 2.30),
             (0.50, 0.005, 0.16), (0.96, 0.20, 0.20, 1.0))
    # Small walkway (a hint of the back walkway outside)
    make_box("StaffExit_OutsideWalkway",
             (+5.0, -6.2, cz + 0.01),
             (1.40, 1.40, 0.02), (0.42, 0.40, 0.38, 1.0))


def build_gangway():
    cx, cy = 0.0, -11.0
    cz = MAIN_FLOOR_Z
    gauntlet_marker("Z_Gangway", cx, cy, cz, 3.0, 1.6, "III")

    # Gangway — the plank from boat to dock. We build a sloped
    # rectangle going from the boat's south edge down to a small
    # dock platform.
    # Boat south door (the entrance from gangway)
    make_box("GW_BoatDoor",
             (0.0, HULL_Y_S + 0.04, cz + 1.05),
             (1.20, 0.04, 2.10), COL_WALL_DARK)
    make_box("GW_BoatDoor_FrameT",
             (0.0, HULL_Y_S, cz + 2.18),
             (1.40, 0.20, 0.12), COL_BRASS_DARK)
    # The gangway plank — slanted from boat (cz) down to dock
    # (cz - 1.0)
    # Simulate via a flat box (we don't rotate the mesh, just slope
    # visual with the plank's center between boat + dock)
    gw_len = 3.0
    # (pass 475) THE GANGWAY SLOPES from the boat's door down to the dock: it
    # was a level plank 40 cm over the dock platform, and the platform hung in
    # the air on nothing (support_audit, once "Dock" had to be dock-sized and
    # touching something). A ramp, its posts standing on what they stand on,
    # the rope rails sloping between the post tops, the platform on piles.
    from _props.geometry import make_rot_box as _mrb, make_tube as _mt
    dock_top = cz - 0.75
    z_boat, z_dock = cz - 0.25, dock_top + 0.05
    ramp_a = math.atan2(z_boat - z_dock, gw_len)
    _mrb("GW_Plank", (0.0, HULL_Y_S - gw_len / 2.0, (z_boat + z_dock) / 2.0),
         (1.40, math.hypot(gw_len, z_boat - z_dock), 0.10), COL_DECK_PLANK, roll=ramp_a)
    for sgn_x in (-1, +1):
        # the boat-end posts as they were; the dock-end posts on the platform
        make_cyl(f"GW_Post_x{sgn_x}_y1", (sgn_x * 0.70, HULL_Y_S - 0.10, cz + 0.30), 0.040, 1.40, COL_BRASS_DARK)
        make_cyl(f"GW_Post_x{sgn_x}_y-1", (sgn_x * 0.70, HULL_Y_S - gw_len, dock_top + 0.60), 0.040, 1.20, COL_BRASS_DARK)
        _mt(f"GW_Rope_{sgn_x}", [(sgn_x * 0.70, HULL_Y_S - 0.10, cz + 0.95),
                                (sgn_x * 0.70, HULL_Y_S - gw_len / 2.0, (cz + 0.95 + dock_top + 1.15) / 2.0 - 0.06),
                                (sgn_x * 0.70, HULL_Y_S - gw_len, dock_top + 1.15)], 0.025, (0.62, 0.46, 0.20, 1.0), segments=6)
    # Small dock platform at the far end, on four piles into the water
    make_box("GW_DockPlatform",
             (0.0, HULL_Y_S - gw_len - 0.50, cz - 0.80),
             (3.0, 1.0, 0.10), COL_DECK_PLANK_LT)
    for pi_, (px_, py_) in enumerate(((-1.35, -0.10), (1.35, -0.10), (-1.35, -0.90), (1.35, -0.90))):
        make_cyl(f"GW_Dock_Pile_{pi_}", (px_, HULL_Y_S - gw_len + py_, (cz - 0.85 - 0.6) / 2.0), 0.07, cz - 0.85 + 0.6,
                 (0.36, 0.28, 0.20, 1.0), segments=8)


# ════════════════════════════════════════════════════════════════
# EXPORT
# ════════════════════════════════════════════════════════════════
def export_glb():
    out_dir = os.path.normpath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     OUTPUT_DIR))
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, OUTPUT_NAME)

    print(f"\n[build_riverboat_interior] exporting to {out_path}")
    print(f"[build_riverboat_interior] scene objects: "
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
        print(f"[build_riverboat_interior] export result: {result}")
    except Exception as e:
        print(f"[build_riverboat_interior] ✗ EXPORT FAILED: {e}")
        import traceback
        traceback.print_exc()
        raise

    if os.path.exists(out_path):
        size = os.path.getsize(out_path)
        print(f"[build_riverboat_interior] ✓ wrote {out_path} "
              f"({size} bytes)")


def build_empress_dressing():
    """Scene-description specifics from the Empress scenarios
    (static_bloom, the_back_room_calls, when_youre_ready) that the
    generic builders don't cover. Always present in the GLB.

    Adds:
      · A brass "14" plaque on the canonical Table 14 (when_youre_ready:
        "Dean is arriving at Table 14 turn 2"). Picks the T_2_1 table
        in the 4x3 grid — middle of the room, the natural "first
        Dean arrives" reveal table.
      · An envelope on the maître d' stand (the_back_room_calls:
        "Dante has handed you the envelope at the maître d' stand").
      · An intercom box at Sammy's bar (when_youre_ready: "The
        intercom to Dante's helm is available at Sammy's bar").
      · A small "saturday regulars" placard on the card-room door
        (the_back_room_calls: "the card room is hosting Saturday's
        regulars on what should have been a Friday-quiet night").
    """
    # ── Brass "14" plaque on Table T_2_1 ──
    # T_2_1 from build_main_dining: tx = -4.0 + 2 * 2.0 = 0.0, ty = -5.5 + 1 * 2.0 = -3.5
    t14_x = 0.0
    t14_y = -3.5
    table_top_z = MAIN_FLOOR_Z + 0.74   # approximate dining table top
    # Brass plaque at the table edge facing the dining-room aisle (south face)
    make_box("Table_14_Plaque",
             (t14_x, t14_y - 0.52, table_top_z + 0.02),
             (0.14, 0.005, 0.08),
             (0.74, 0.62, 0.32, 1.0))   # brass
    # Engraved "14" — two darker slots side-by-side
    make_box("Table_14_Digit_1",
             (t14_x - 0.03, t14_y - 0.508, table_top_z + 0.02),
             (0.018, 0.005, 0.04),
             (0.20, 0.16, 0.10, 1.0))
    make_box("Table_14_Digit_4",
             (t14_x + 0.03, t14_y - 0.508, table_top_z + 0.02),
             (0.028, 0.005, 0.04),
             (0.20, 0.16, 0.10, 1.0))
    # ── Reserved card standing on the table (Dean's arrival, turn 2) ──
    make_box("Table_14_ReservedCard_Tent",
             (t14_x - 0.18, t14_y - 0.08, table_top_z + 0.05),
             (0.16, 0.10, 0.10),
             (0.94, 0.90, 0.84, 1.0))   # cream cardstock
    make_box("Table_14_ReservedCard_TextStrip",
             (t14_x - 0.18, t14_y - 0.131, table_top_z + 0.07),
             (0.12, 0.003, 0.018),
             (0.22, 0.18, 0.14, 1.0))   # printed "RESERVED" text strip

    # ── Envelope on the maître d' stand ──
    # Stand is at (0.0, -8.5), top at z = MAIN_FLOOR_Z + 1.31.
    md_x, md_y = 0.0, -8.5
    md_top_z = MAIN_FLOOR_Z + 1.31
    # Manila envelope (slightly off-center, leaning against the
    # reservation book at the east side of the stand top)
    make_box("MaitreD_Envelope_Body",
             (md_x + 0.20, md_y, md_top_z + 0.012),
             (0.26, 0.18, 0.018),
             (0.78, 0.68, 0.46, 1.0))   # manila kraft
    # Wax seal (small red circle on the front)
    make_cyl("MaitreD_Envelope_Seal",
             (md_x + 0.24, md_y, md_top_z + 0.024),
             0.018, 0.004,
             (0.62, 0.18, 0.18, 1.0),
             segments=8, axis='Z')
    # Address line (a thin dark strip — handwritten address)
    make_box("MaitreD_Envelope_AddressLine",
             (md_x + 0.18, md_y, md_top_z + 0.024),
             (0.16, 0.16, 0.0005),
             (0.20, 0.18, 0.14, 1.0))

    # ── Intercom box at Sammy's bar ──
    # Sammy's bar is the east half of the main deck (positive X).
    # Mount the intercom on the bar's east-facing back wall at
    # bartender eye height.
    # (2026-09-23: the box sat 9 cm inside the hull, then inside the back
    # bar, turned to face a wall. It hangs on the hull's inner face S of
    # the side door now, facing the bartender, -X.)
    int_x = HULL_X_E - 0.10     # the hull's inner face
    int_y = -4.20
    int_z = MAIN_FLOOR_Z + 1.42
    # Body
    make_box("Sammy_Intercom_Body",
             (int_x - 0.03, int_y, int_z),
             (0.06, 0.18, 0.24),
             (0.30, 0.26, 0.20, 1.0))   # bakelite brown
    # Speaker grille (mesh-effect via a slightly lighter inset box)
    make_box("Sammy_Intercom_Speaker",
             (int_x - 0.0625, int_y, int_z + 0.05),
             (0.005, 0.14, 0.10),
             (0.18, 0.16, 0.14, 1.0))
    # Press-to-talk button (brass)
    make_cyl("Sammy_Intercom_PTT",
             (int_x - 0.066, int_y, int_z - 0.07),
             0.020, 0.012,
             (0.74, 0.62, 0.32, 1.0),
             segments=8, axis='X')
    # Brass "HELM" plaque under the button
    make_box("Sammy_Intercom_HelmPlaque",
             (int_x - 0.0615, int_y, int_z - 0.10),
             (0.003, 0.08, 0.020),
             (0.74, 0.62, 0.32, 1.0))

    # ── "SATURDAY REGULARS" placard on the card-room door ──
    # Card room is below decks (lower deck). The card-room door
    # gets a small cream cardstock placard.
    # Approximate door location — adjust as build_card_room evolves.
    # The card room's doorway is at (-1.5, +2.0) in the corridor's
    # south wall; the placard sits beside it on the corridor side.
    # (2026-09-22: it hung at (2.5, -8.5) — past the lower deck's
    # south rooms, on nothing)
    placard_x = -2.3
    placard_y = +2.05   # the wall's north face
    placard_z = LOWER_FLOOR_Z
    make_box("CardRoom_Placard",
             (placard_x, placard_y + 0.0025, placard_z + 1.60),
             (0.18, 0.005, 0.10),
             (0.92, 0.88, 0.72, 1.0))   # cream cardstock
    # Three dark text lines on the placard
    for tl in range(3):
        make_box("CardRoom_Placard_TextLine_%d" % tl,
                 (placard_x, placard_y + 0.0065, placard_z + 1.64 - tl * 0.02),
                 (0.14, 0.003, 0.006),
                 (0.22, 0.18, 0.14, 1.0))


def build_emperor_props():
    """2026-08-03 hero-prop pass: the brass ashtray with the bent
    edge (his father's — the card is held over it), the lighter,
    Dean's folded note + the hundred weighted on it at Table 14,
    the helm office door; the wife's photograph moves to the wall
    OPPOSITE the desk (canon: "the photograph he had not replaced
    in twenty-three years")."""
    brass = (0.74, 0.58, 0.28, 1.0)
    # The ashtray, desk corner, one rim segment bent
    make_cyl("Helm_Ashtray", (0.80, -1.15 + DESK_DY, 5.905), 0.07, 0.03, brass, segments=12)
    make_box("Helm_Ashtray_Bent", (0.86, -1.10 + DESK_DY, 5.925), (0.035, 0.02, 0.015), (0.60, 0.46, 0.22, 1.0))
    make_box("Helm_Lighter", (0.68, -1.22 + DESK_DY, 5.905), (0.03, 0.05, 0.02), (0.55, 0.57, 0.58, 1.0))
    # Dean's note + the hundred, Table 14 (main deck)
    # (pass 386) ON Table 14 (its top is at 3.30): at 3.264 the note and the
    # hundred lay 3 cm inside the table — never drawn
    # the folded note shows past the bill that weights it (it was smaller than the bill)
    make_box("Dean_Note", (0.15, -3.42, 3.3025), (0.11, 0.15, 0.004), (0.90, 0.88, 0.80, 1.0))
    make_box("Dean_Hundred", (0.15, -3.42, 3.3063), (0.156, 0.066, 0.003), (0.62, 0.66, 0.54, 1.0))
    # The office door at the helm's south partition — in its W half (2026-10-30:
    # in the E half the outside stair came up through its clearance)
    make_box("Helm_Office_Door", (-2.2, -2.95, 6.10), (0.86, 0.06, 1.98), (0.34, 0.24, 0.16, 1.0))
    make_cyl("Helm_Office_Knob", (-1.88, -2.90, 6.05), 0.03, 0.04, brass, axis='Y', segments=8)
    # its casing and two raised panels, so the door reads against the
    # partition's same dark wood (2026-10-30)
    for i, x in enumerate((-2.67, -1.73)):
        make_box(f"Helm_Office_Door_Casing_{i}", (x, -2.905, 6.11), (0.08, 0.03, 2.04), (0.52, 0.38, 0.24, 1.0))
    make_box("Helm_Office_Door_Casing_Head", (-2.2, -2.905, 7.15), (1.02, 0.03, 0.08), (0.52, 0.38, 0.24, 1.0))
    for i, z in enumerate((5.62, 6.56)):
        make_box(f"Helm_Office_Door_Panel_{i}", (-2.2, -2.91, z), (0.60, 0.012, 0.74), (0.44, 0.32, 0.21, 1.0))
    # The photograph on the wall OPPOSITE the desk (north partition). The
    # frame is Helm_WallFrame_* (2026-10-19) so the hero art's hide rule for
    # Helm_WifePhoto_Wall leaves it standing.
    make_box("Helm_WallFrame_WifePhoto", (PHOTO_X, 2.94, 6.80), (0.40, 0.02, 0.50), (0.30, 0.22, 0.14, 1.0))
    make_box("Helm_WifePhoto_Wall", (PHOTO_X, 2.93, 6.80), (0.32, 0.015, 0.42), (0.72, 0.68, 0.58, 1.0))
    # (2026-10-29) A brass sconce between the office door and the side
    # door, on the south partition: Sammy knocks at the office door and
    # Dean leaves by the side door, and the corner had no fixture — the
    # door insert rendered as a dark wall. Practical_Helm_DoorSconce
    # (riverboat_interior.tscn) is its light. (2026-10-30: it went W with the
    # office door.)
    make_box("Helm_DoorSconce_Plate", (-2.88, -2.96, 6.95), (0.10, 0.02, 0.16), brass)
    make_box("Helm_DoorSconce_Arm", (-2.88, -2.91, 6.95), (0.02, 0.08, 0.02), brass)
    make_cyl("Helm_DoorSconce_Shade", (-2.88, -2.84, 6.93), 0.06, 0.10, (0.92, 0.70, 0.40, 1.0), segments=10)
    # (2026-10-29) The two things ch4 names at the desk that were not on it:
    # "He still received them [the papers]. He used them, mostly, to wrap
    # fish." — the week's papers, folded and unread, at the desk's west
    # end; and the phone Antonio calls on "the first Sunday of an
    # even-numbered month" — a black desk set at his right hand. The text
    # pass had sent both inserts to the catering office on the lower deck.
    top = 5.91
    newsprint = (0.80, 0.78, 0.72, 1.0)
    for i, (dx, dy) in enumerate(((0.0, 0.0), (0.02, -0.01), (-0.015, 0.02), (0.01, 0.01))):
        make_box(f"Helm_Paper_Stack_{i}", (-0.42 + dx, -1.28 + DESK_DY + dy, top + 0.006 + i * 0.012),
                 (0.30, 0.42, 0.011), newsprint)
    # The masthead and two column rules on the top paper
    make_box("Helm_Paper_Masthead", (-0.41, -1.15 + DESK_DY, top + 0.048), (0.24, 0.05, 0.002),
             (0.16, 0.15, 0.14, 1.0))
    for j, ox in enumerate((-0.07, 0.03)):
        make_box(f"Helm_Paper_Column_{j}", (-0.41 + ox, -1.32 + DESK_DY, top + 0.048), (0.06, 0.22, 0.002),
                 (0.46, 0.45, 0.42, 1.0))
    # The telephone — black, heavy, the handset in its cradle
    black = (0.06, 0.06, 0.07, 1.0)
    px, py = 0.40, -1.30 + DESK_DY
    make_box("Helm_Phone_Base", (px, py, top + 0.035), (0.20, 0.23, 0.07), black)
    # the cradle and handset at the back, the dial facing his chair (-y)
    make_box("Helm_Phone_Cradle", (px, py + 0.05, top + 0.085), (0.16, 0.05, 0.03), black)
    make_box("Helm_Phone_Handset", (px, py + 0.05, top + 0.115), (0.24, 0.05, 0.035), black)
    for sgn in (-1, 1):
        make_box(f"Helm_Phone_Handset_End_{sgn}", (px + sgn * 0.11, py + 0.05, top + 0.10),
                 (0.06, 0.07, 0.05), black)
    make_cyl("Helm_Phone_Dial", (px, py - 0.06, top + 0.075), 0.06, 0.008, (0.84, 0.82, 0.76, 1.0), segments=12)
    make_cyl("Helm_Phone_Dial_Hub", (px, py - 0.06, top + 0.081), 0.02, 0.006, black, segments=8)


def main():
    clear_scene()
    build_hull_and_decks()
    build_main_deck_partitions()
    build_maitre_d()
    build_main_dining()
    build_table_17()
    build_sammys_bar()
    build_the_pass()
    build_kitchen()
    build_private_dining()
    build_helm()
    build_office_staircase()
    build_light_well()
    build_lower_deck_partitions()
    build_back_corridor()
    build_catering_office()
    build_card_room()
    build_back_room()
    build_staff_locker_room()
    build_staff_exit()
    build_gangway()
    # Scene-description specifics from the Empress scenarios — the
    # Table 14 brass plaque + reserved card, the manila envelope on
    # the maître d' stand, the intercom to Dante's helm at Sammy's
    # bar, the Saturday-regulars placard on the card-room door.
    build_empress_dressing()
    # Scene-description specifics from the Emperor scenarios — the
    # brass railing around the helm balcony, the helm-side intercom
    # to Sammy, Paul's calling card on the desk square to the corner,
    # the SIDE DOOR threshold Dean uses on the way out.
    build_emperor_dressing()
    # (2026-10-29) defined 2026-08-03 and never called until now: the
    # ashtray, lighter, Dean's note, office door and the wife's photograph
    # (plus the desk's papers and phone) had never been built.
    build_emperor_props()
    export_glb()


def build_emperor_dressing():
    """Scene-description specifics from the Emperor scenarios
    (six_weeks_apart / the_friday_helm / times_calling_card) all
    set in the helm. Always present in the GLB.

    Adds:
      · A brass railing along the helm's south edge — the architect's
        pride that setup_the_friday_helm names as "the wrong brass."
        Three vertical posts + horizontal top rail in a slightly-
        wrong tarnished brass color, just inside the leaded window.
      · A helm-side intercom (counterpart to the one at Sammy's bar
        added in build_empress_dressing). Bakelite-brown housing
        mounted to the west partition near the desk, with a brass
        "DINING" plaque (vs the bar's "HELM" plaque).
      · Paul's calling card on the desk, square to the southeast
        corner — setup_six_weeks_apart: "The card is on the desk
        from last Friday, square to the corner."
      · The SIDE DOOR — a small interior door in the helm's east
        wall at the south end (setup_times_calling_card: "The SIDE
        DOOR threshold opens — Dean uses it on the way out, and
        Dante can leap through it after.")
    """
    cz = UPPER_FLOOR_Z

    # ── Brass railing along the south edge ──
    # Just inside the leaded window (which is at y=-3.0). The rail
    # is the architect's "wrong brass" — slightly tarnished.
    rail_y = -2.65
    rail_top_z = cz + 1.05
    BRASS_WRONG = (0.62, 0.50, 0.28, 1.0)   # the wrong brass — duller, greenish
    # 3 vertical posts (west, center, east)
    for x in (-1.6, 0.0, +1.6):
        make_cyl("Helm_BrassRail_Post_%s" % str(int(x*10)),
                 (x, rail_y, rail_top_z / 2.0 + cz / 2.0),
                 0.020, rail_top_z - cz,
                 BRASS_WRONG, segments=6, axis='Z')
    # Horizontal top rail
    make_cyl("Helm_BrassRail_Top",
             (0.0, rail_y, rail_top_z),
             0.022, 3.40,
             BRASS_WRONG, segments=6, axis='X')
    # Mid rail (slightly thinner, lower)
    make_cyl("Helm_BrassRail_Mid",
             (0.0, rail_y, rail_top_z - 0.32),
             0.014, 3.40,
             BRASS_WRONG, segments=6, axis='X')

    # ── Helm-side intercom (counterpart to Sammy's) ──
    # Mounted on the west partition wall near the desk at eye height.
    int_x = -3.42   # ON the west partition's face (-3.45); 2026-09-22: 7 cm off it
    int_y = HELM_DESK_Y - 0.55
    int_z = cz + 1.42
    make_box("Helm_Intercom_Body",
             (int_x, int_y, int_z),
             (0.06, 0.18, 0.24),
             (0.30, 0.26, 0.20, 1.0))   # bakelite brown
    make_box("Helm_Intercom_Speaker",
             (int_x + 0.031, int_y, int_z + 0.05),
             (0.005, 0.14, 0.10),
             (0.18, 0.16, 0.14, 1.0))
    make_cyl("Helm_Intercom_PTT",
             (int_x + 0.031, int_y, int_z - 0.07),
             0.020, 0.012,
             (0.74, 0.62, 0.32, 1.0),
             segments=8, axis='X')
    # Brass "DINING" plaque under the button (helm calls the dining room)
    make_box("Helm_Intercom_DiningPlaque",
             (int_x + 0.031, int_y, int_z - 0.10),
             (0.003, 0.10, 0.020),
             (0.74, 0.62, 0.32, 1.0))

    # ── The calling card on the desk, square to the corner ──
    # (2026-10-19: it is Dean's — "The card — Mr. D. Dean. Consulting."
    # (ch20); the comment said Paul's. Its two lines are a Label3D in
    # riverboat_interior.tscn, Helm_CallingCard_Lettering; the card's long
    # side now runs N-S so the card insert, looking east, reads it.)
    # The helm desk is roughly at (0.0, -2.0, cz+0.74). "Square to
    # the corner" means aligned with the SE corner of the desk top.
    # build_helm's desk: (0.0, -1.5), top 2.00 x 1.00, top face cz + 0.81
    # (2026-09-22: the card sat at y -2.3, past the desk's south edge, at
    # the height of the top's underside)
    desk_cx = 0.0
    desk_cy = HELM_DESK_Y
    desk_top_z = cz + 0.81
    # Pick the SE corner (positive X, negative Y) of the desk.
    card_x = desk_cx + 0.85
    card_y = desk_cy - 0.38
    # Card body — cream cardstock, dead-square to the corner
    make_box("Helm_CallingCard_Body",
             (card_x, card_y, desk_top_z + 0.001),
             (0.06, 0.10, 0.002),
             (0.94, 0.90, 0.84, 1.0))

    # ── SIDE DOOR · interior door in the east wall, south end ──
    # The east partition is at +3.5. A narrow door cut into it at
    # the south end. We can't cut a hole in the existing wall box
    # so we just add the door fixture geometry on top of the wall.
    door_x = +3.45   # just inside the east partition
    door_y = -2.4    # south end of the helm
    door_w, door_h = 0.86, 1.90
    # Door body (slightly different wood vs the partition)
    make_box("Helm_SideDoor_Body",
             (door_x, door_y, cz + door_h / 2.0),
             (0.04, door_w, door_h),
             (0.28, 0.20, 0.14, 1.0))   # darker walnut
    # Door panel inset (recessed panel decoration)
    make_box("Helm_SideDoor_Panel",
             (door_x - 0.025, door_y, cz + door_h / 2.0),
             (0.005, door_w - 0.14, door_h - 0.30),
             (0.22, 0.16, 0.10, 1.0))
    # Brass knob (the right brass — contrast with the railing)
    BRASS_RIGHT = (0.86, 0.72, 0.42, 1.0)
    make_sphere_low("Helm_SideDoor_Knob",
                    (door_x - 0.045, door_y + door_w/2.0 - 0.10, cz + 1.00),
                    0.030,
                    BRASS_RIGHT, rings=2, segments=8)
    # Strike plate
    make_box("Helm_SideDoor_Strike",
             (door_x - 0.022, door_y + door_w/2.0 - 0.10, cz + 1.00),
             (0.003, 0.10, 0.15),
             BRASS_RIGHT)
    # Brass "SIDE" plate above the door
    make_box("Helm_SideDoor_LintelPlate",      # (pass 475) on the wall's face (2 cm off it)
             (door_x - 0.0015, door_y, cz + door_h + 0.05),
             (0.003, 0.20, 0.06),
             BRASS_RIGHT)


if __name__ == "__main__":
    main()
