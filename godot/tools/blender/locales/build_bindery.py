"""The Bindery — vol6 placement script.

A narrow used-bookshop storefront on Live Oak Street, New Auburn,
four blocks off the interstate exit. Canon (vol6 ch2): the front
window has books "arranged in the lazy attractive chaos of a bookshop
that has stopped trying to sell its books"; the bell over the door is
lower and mellower than Cosmic's; Hal (sixties, white beard, Hawaiian
shirt) reads behind the counter; the Borges section is "third shelf
down, back left, past the Bolaño."

Hero features: the two long walls of tall bookcases with book rows in
a muted spine palette, the counter mid-shop on the east side (register,
book stacks, reading lamp), a low center island of display tables
making a single aisle, the front display window with its stacked
books, three pendant lamps down the aisle, a rolling ladder against
the west shelves, and the Borges corner back-left with a small shelf
sign.

Coordinate frame: Blender Z-up. y=0 is the storefront (south) wall
with window + door; +Y runs back into the shop; walls at x=±ROOM_W/2.
glTF export remaps to Godot (x, z, -y).
"""
import math
import os, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import palette as P
from _props.geometry import clear_scene, make_box, make_cyl, make_tube, export_glb
from _props.vehicles import make_car
from _props.detail import make_far_bands
from _props.structure import make_floor, make_wall, make_ceiling

# ── Narrow-storefront footprint ──
ROOM_W = 4.2      # x ∈ [-2.1, 2.1]
ROOM_D = 9.0      # y ∈ [0, 9.0]  (storefront at y=0)
CEIL = 3.2        # old commercial ceiling, tall

COL_WALL = (0.55, 0.48, 0.38, 1.0)      # aged ochre plaster
COL_BASE = (0.30, 0.24, 0.17, 1.0)
COL_FLOOR = (0.38, 0.27, 0.16, 1.0)     # worn oak boards
COL_SEAM = (0.28, 0.20, 0.12, 1.0)
COL_CEIL = (0.42, 0.38, 0.32, 1.0)      # old tin-look ceiling
COL_CASE = (0.26, 0.18, 0.11, 1.0)      # dark walnut casework
COL_CASE_LT = (0.34, 0.24, 0.15, 1.0)
COL_COUNTER = (0.30, 0.21, 0.13, 1.0)
COL_RUG = (0.36, 0.16, 0.14, 1.0)       # worn red runner
COL_RUG_EDGE = (0.24, 0.11, 0.10, 1.0)
COL_GLASS = (0.55, 0.62, 0.66, 0.35)
COL_FRAME = (0.16, 0.14, 0.12, 1.0)     # storefront framing, near-black
COL_BRASS = (0.66, 0.52, 0.24, 1.0)
COL_LAMP = (1.00, 0.86, 0.55, 1.0)      # warm bulb — blooms via glow
COL_SHADE = (0.28, 0.30, 0.22, 1.0)     # green pendant shade
COL_PAPER = (0.82, 0.78, 0.68, 1.0)
COL_SIGN = (0.86, 0.82, 0.72, 1.0)

# Muted spine palette — cycled deterministically so every shelf reads
# as many books without ever repeating an obvious pattern.
SPINES = [
    (0.48, 0.20, 0.16, 1.0), (0.22, 0.30, 0.24, 1.0), (0.60, 0.52, 0.36, 1.0),
    (0.24, 0.22, 0.34, 1.0), (0.55, 0.38, 0.20, 1.0), (0.30, 0.14, 0.12, 1.0),
    (0.42, 0.44, 0.46, 1.0), (0.18, 0.24, 0.30, 1.0), (0.62, 0.58, 0.50, 1.0),
    (0.36, 0.28, 0.18, 1.0), (0.50, 0.30, 0.30, 1.0), (0.26, 0.34, 0.20, 1.0),
]


def _book_run(prefix, x, y0, y1, z, *, axis='Y', lean_slot=3, seed=0, h_max=9.0):
    """A run of book spines filling [y0,y1] along Y (or [x0,x1] along X
    when axis='X' — then x is the fixed y). Every `lean_slot`-th slot
    is a gap or a leaning book so rows read hand-shelved."""
    span = (y1 - y0)
    n = max(3, int(span / 0.055))
    w = span / n
    for i in range(n):
        k = (i * 7 + seed * 5) % len(SPINES)
        if (i + seed) % (lean_slot * 4) == lean_slot:
            continue  # a gap — somebody bought one
        h = min(h_max, 0.19 + 0.055 * ((i * 3 + seed) % 4))
        d = 0.14 + 0.02 * ((i + seed) % 3)
        cy = y0 + w * (i + 0.5)
        if axis == 'Y':
            make_box(f"{prefix}_{i}", (x, cy, z + h / 2.0), (d, w * 0.82, h), SPINES[k])
        else:
            make_box(f"{prefix}_{i}", (cy, x, z + h / 2.0), (w * 0.82, d, h), SPINES[k])


def build_shell():
    make_floor("Floor", (0.0, ROOM_D / 2.0, 0.0), size_x=ROOM_W + 0.4,
               size_y=ROOM_D + 0.4, palette={"vinyl": COL_FLOOR, "seam": COL_SEAM}, style="plank")
    pal = {"wall": COL_WALL, "baseboard": COL_BASE}
    for nm, x, bb in [("Wall_W", -ROOM_W / 2.0, +1), ("Wall_E", +ROOM_W / 2.0, -1)]:
        make_wall(nm, (x, ROOM_D / 2.0, 0), length=ROOM_D + 0.4, height=CEIL,
                  axis='Y', palette=pal, baseboard_face_sign=bb)
    make_wall("Wall_N", (0.0, ROOM_D, 0), length=ROOM_W + 0.4, height=CEIL,
              axis='X', palette=pal, baseboard_face_sign=-1)
    make_ceiling("Ceil", (0.0, ROOM_D / 2.0, CEIL), size_x=ROOM_W + 0.4,
                 size_y=ROOM_D + 0.4, with_grid=False, with_stains=False,
                 palette={"tile": COL_CEIL})
    # Worn red runner down the aisle
    make_box("Rug", (-0.35, 4.4, 0.008), (1.1, 6.4, 0.012), COL_RUG)
    make_box("Rug_Edge_S", (-0.35, 1.25, 0.012), (1.1, 0.10, 0.008), COL_RUG_EDGE)
    make_box("Rug_Edge_N", (-0.35, 7.55, 0.012), (1.1, 0.10, 0.008), COL_RUG_EDGE)


def build_storefront():
    """South wall: big display window (west of center) + glazed door
    (east) + the low mellow bell + window display of stacked books."""
    # Framing posts
    for fx in (-ROOM_W / 2.0, -0.05, 1.05, ROOM_W / 2.0):
        make_box(f"Front_Post_{fx:+.2f}", (fx, 0.0, CEIL / 2.0), (0.14, 0.16, CEIL), COL_FRAME)
    # Header + sill
    make_box("Front_Header", (0.0, 0.0, CEIL - 0.20), (ROOM_W + 0.2, 0.16, 0.40), COL_FRAME)
    make_box("Front_Sill", (-1.08, 0.0, 0.42), (1.95, 0.16, 0.08), COL_FRAME)
    make_box("Front_Knee", (-1.08, 0.0, 0.20), (1.95, 0.14, 0.40), COL_CASE)
    # Display window glass (west bay)
    make_box("Front_Glass", (-1.08, 0.0, 1.70), (1.90, 0.03, 2.15), COL_GLASS)
    # Glazed door (east bay), ajar slightly inward
    make_box("Door", (0.55, 0.10, 1.05), (0.90, 0.05, 2.10), COL_FRAME)
    make_box("Door_Glass", (0.55, 0.10, 1.35), (0.66, 0.02, 1.30), COL_GLASS)
    make_cyl("Door_Knob", (0.90, 0.14, 1.02), 0.035, 0.04, COL_BRASS, segments=8, axis='Y')
    # The bell — small brass dome over the door (lower, mellower)
    # the bell's spring arm stands ON the door's top rail (2026-09-22: both hung 20 cm over it)
    make_cyl("Door_Bell", (0.55, 0.16, 2.17), 0.05, 0.06, COL_BRASS, segments=8)
    make_box("Door_Bell_Arm", (0.55, 0.13, 2.12), (0.03, 0.10, 0.04), COL_FRAME)
    # ── Window display: the lazy attractive chaos ──
    make_box("Display_Deck", (-1.08, 0.55, 0.50), (1.85, 0.85, 0.06), COL_CASE_LT)
    stacks = [(-1.70, 0.45, 4), (-1.30, 0.70, 6), (-0.85, 0.40, 3), (-0.50, 0.62, 5)]
    for si, (sx, sy, count) in enumerate(stacks):
        for b in range(count):
            k = (si * 5 + b * 3) % len(SPINES)
            make_box(f"WinStack_{si}_{b}",
                     (sx + 0.012 * ((b * 7) % 3 - 1), 0.30 + sy * 0.5 + 0.0,
                      0.55 + b * 0.045),
                     (0.30 - 0.02 * (b % 2), 0.22, 0.042), SPINES[k])
    # One book standing open on top of the tallest stack
    # the open book lies on window stack 1 (2026-09-22: 14 cm over it)
    make_box("WinOpen_L", (-1.36, 0.62, 0.711), (0.14, 0.20, 0.01), COL_PAPER)
    make_box("WinOpen_R", (-1.22, 0.62, 0.711), (0.14, 0.20, 0.01), COL_PAPER)


def build_wall_cases():
    """Tall bookcases the length of both side walls, broken into bays.
    The Borges section is the back-left (NW) bay, marked by its sign."""
    z_shelves = [0.25, 0.72, 1.19, 1.66, 2.13, 2.60]
    for side, wx in (("W", -ROOM_W / 2.0 + 0.24), ("E", ROOM_W / 2.0 - 0.24)):
        y_start = 1.3 if side == "W" else 2.9   # east side leaves room for counter
        bays = int((ROOM_D - 0.4 - y_start) / 1.9)
        for b in range(bays):
            y0 = y_start + b * 1.9
            y1 = min(y0 + 1.8, ROOM_D - 0.3)
            cy = (y0 + y1) / 2.0
            # verticals + back panel
            make_box(f"Case_{side}{b}_Back", (wx + (-0.15 if side == "W" else 0.15), cy,      # against the wall (2026-12-24: it stood in front of the books)
                     1.45), (0.04, y1 - y0, 2.9), COL_CASE)
            for yy in (y0, y1):
                make_box(f"Case_{side}{b}_V_{yy:.1f}", (wx, yy, 1.45),
                         (0.34, 0.05, 2.9), COL_CASE)
            make_box(f"Case_{side}{b}_Top", (wx, cy, 2.92), (0.36, y1 - y0, 0.05), COL_CASE)
            for zi, z in enumerate(z_shelves):
                make_box(f"Case_{side}{b}_S{zi}", (wx, cy, z), (0.32, y1 - y0 - 0.08, 0.035),
                         COL_CASE_LT)
                # books on every shelf except the very top of some bays
                if zi < 5 or (b + zi) % 2 == 0:
                    # (2026-11-09) the top shelf's books fit under the case
                    # top (12 of them stood 3 cm through it)
                    _book_run(f"Books_{side}{b}_{zi}", wx, y0 + 0.08, y1 - 0.08,
                              z + 0.02, seed=b * 6 + zi + (0 if side == "W" else 3),
                              h_max=(2.92 - 0.025) - (z + 0.02) - 0.012)
    # Borges sign — back-left bay, third shelf down (canon)
    # on Case_W2's front face (2026-09-22: it hung in the open at y 7.8 where no case stands)
    make_box("Borges_Sign", (-1.695, 6.0, 2.11),   # on shelf S4's front edge
             (0.02, 0.34, 0.10), COL_SIGN)
    # North wall case (behind the back of the shop) — solid books
    make_box("Case_N_Back", (0.0, ROOM_D - 0.10, 1.45), (ROOM_W - 0.5, 0.04, 2.9), COL_CASE)
    for zi, z in enumerate([0.25, 0.72, 1.19, 1.66, 2.13, 2.60]):
        make_box(f"Case_N_S{zi}", (0.0, ROOM_D - 0.28, z), (ROOM_W - 0.6, 0.32, 0.035),
                 COL_CASE_LT)
        _book_run(f"Books_N_{zi}", ROOM_D - 0.28, -ROOM_W / 2.0 + 0.4,
                  ROOM_W / 2.0 - 0.4, z + 0.02, axis='X', seed=20 + zi)


def build_counter():
    """Hal's counter on the east side, mid-shop: register, book stacks,
    the reading lamp, his stool behind."""
    cx, cy = 1.35, 1.9
    make_box("Counter_Top", (cx, cy, 0.98), (1.3, 0.7, 0.06), COL_COUNTER)
    make_box("Counter_Front", (cx - 0.62, cy, 0.48), (0.05, 0.7, 0.96), COL_CASE)
    make_box("Counter_Side_S", (cx, cy - 0.33, 0.48), (1.25, 0.05, 0.96), COL_CASE)
    make_box("Counter_Side_N", (cx, cy + 0.33, 0.48), (1.25, 0.05, 0.96), COL_CASE)
    # Register — old mechanical, brass-toned
    make_box("Register", (cx + 0.25, cy - 0.05, 1.16), (0.36, 0.30, 0.28), COL_FRAME)
    make_box("Register_Keys", (cx + 0.18, cy - 0.12, 1.28), (0.20, 0.14, 0.05), COL_BRASS)
    # Stacks of books being priced
    for b in range(5):
        k = (b * 7 + 2) % len(SPINES)
        make_box(f"CounterStack_{b}", (cx - 0.25, cy + 0.18, 1.03 + b * 0.045),
                 (0.26, 0.20, 0.042), SPINES[k])
    # Hal's open hardcover, face-down on the counter
    make_box("Hal_Book", (cx - 0.05, cy - 0.18, 1.02), (0.22, 0.16, 0.03),
             (0.50, 0.30, 0.30, 1.0))
    # Brass reading lamp with a green shade
    make_cyl("CLamp_Post", (cx + 0.48, cy + 0.20, 1.14), 0.015, 0.28, COL_BRASS, segments=6)
    make_box("CLamp_Shade", (cx + 0.42, cy + 0.20, 1.30), (0.24, 0.14, 0.09), COL_SHADE)
    make_box("CLamp_Bulb", (cx + 0.42, cy + 0.20, 1.26), (0.16, 0.08, 0.02), COL_LAMP)
    # Stool behind the counter (east)
    make_cyl("Stool_Seat", (cx + 0.45, cy + 0.62, 0.62), 0.17, 0.05, COL_CASE_LT, segments=10)
    for li in range(3):
        ang = li * 2.09
        make_cyl(f"Stool_Leg_{li}", (cx + 0.45 + 0.11 * math.cos(ang),
                 cy + 0.62 + 0.11 * math.sin(ang), 0.30), 0.015, 0.60, COL_FRAME, segments=5)


def build_center_tables():
    """Two low display tables forming the aisle's east edge, stacked
    with face-up books; plus the rolling ladder and a box of unsorted
    paperbacks on the floor."""
    for ti, ty in enumerate((3.9, 6.1)):
        make_box(f"Table_{ti}_Top", (0.75, ty, 0.72), (0.9, 1.4, 0.05), COL_CASE_LT)
        for lx, ly in ((0.4, ty - 0.6), (1.1, ty - 0.6), (0.4, ty + 0.6), (1.1, ty + 0.6)):
            make_box(f"Table_{ti}_Leg_{lx:.1f}_{ly:.1f}", (lx, ly, 0.36),
                     (0.05, 0.05, 0.72), COL_CASE)
        # face-up books in loose rows
        for r in range(3):
            for c in range(4):
                k = (ti * 11 + r * 5 + c * 3) % len(SPINES)
                make_box(f"Table_{ti}_Bk_{r}_{c}",
                         (0.45 + c * 0.21, ty - 0.5 + r * 0.5 + 0.03 * ((c + r) % 2),
                          0.7575 + 0.012 * ((c * 3 + r) % 2)),   # on the top (2026-09-22: 1.3 cm over it)
                         (0.17, 0.24, 0.025), SPINES[k])
    # Rolling ladder leaning on the west cases
    make_box("Ladder_Rail_L", (-1.72, 5.6, 1.45), (0.05, 0.05, 2.75), COL_CASE)
    make_box("Ladder_Rail_R", (-1.72, 6.0, 1.45), (0.05, 0.05, 2.75), COL_CASE)
    for s in range(7):
        make_box(f"Ladder_Rung_{s}", (-1.72, 5.8, 0.35 + s * 0.38), (0.04, 0.42, 0.04),
                 COL_CASE_LT)
    make_cyl("Ladder_Brass_Rail", (-1.55, 4.9, 2.95), 0.02, 3.4, COL_BRASS,
             segments=6, axis='Y')
    # three brackets from the case tops out to the rail (2026-09-22: it hung 11 cm off them)
    for bi_, by_ in enumerate((3.4, 5.0, 6.4)):
        make_box(f"Ladder_Brass_Bracket_{bi_}", (-1.62, by_, 2.955), (0.20, 0.03, 0.02), COL_BRASS)
    # Box of unsorted paperbacks by the counter
    # out of the door's swing (2026-09-24, the user: doorways obstructed)
    make_box("SortBox", (0.45, 1.280, 0.16), (0.42, 0.34, 0.30), (0.52, 0.40, 0.26, 1.0),
             open_faces={"+Z"})
    for b in range(6):
        k = (b * 5 + 1) % len(SPINES)
        make_box(f"SortBox_Bk_{b}", (0.34 + 0.07 * (b % 3), 1.05 + 0.05 * (b % 2) + 0.180,
                 0.20 + b * 0.03), (0.18, 0.13, 0.028), SPINES[k])


def build_pendants():
    """Three pendant lamps down the aisle — the practicals the tscn
    Omnis sit on. Warm bulbs under green metal shades."""
    for pi, py in enumerate((2.2, 4.6, 7.0)):
        make_box(f"Pendant_{pi}_Cord", (-0.35, py, CEIL - 0.28), (0.02, 0.02, 0.56), COL_FRAME)
        make_cyl(f"Pendant_{pi}_Shade", (-0.35, py, CEIL - 0.62), 0.17, 0.14, COL_SHADE,
                 segments=12)
        make_cyl(f"Pendant_{pi}_Bulb", (-0.35, py, CEIL - 0.70), 0.055, 0.08, COL_LAMP,
                 segments=8)


def build_hero_props_2026_09():
    """HERO PROPS FOR THE BLIND CUES (shot_marker_audit, 2026-09-01).

    THE ENVELOPE ("An envelope falls out. Plain. Sealed. Nothing
    written on the outside.") on the floor in front of the book
    table; THE CROW ("Overhead, a crow flies. ... simply a crow")
    perched on a ledge over the storefront, outside."""
    from _props.creatures import make_crow
    # (pass 469) "Plain. Sealed. Nothing written on the outside": face down,
    # so the sealed flap's V and the side seams show; 8 mm thick, which is
    # what a sealed letter's worth of envelope reads as from standing height
    # (the 3 mm card drew as two pale squares)
    from _props.geometry import make_rot_box
    EN, SEAM = (0.92, 0.90, 0.84, 1.0), (0.74, 0.72, 0.66, 1.0)
    ex_, ey_ = 0.75, 2.95
    make_box("Plain_Envelope", (ex_, ey_, 0.004), (0.22, 0.11, 0.008), EN)
    for k, sg in enumerate((-1, 1)):
        make_rot_box(f"Plain_Envelope_Flap_{k}", (ex_ + sg * 0.054, ey_ + 0.016, 0.0085), (0.122, 0.006, 0.002), SEAM, yaw=-sg * 0.46)
        make_rot_box(f"Plain_Envelope_Seam_{k}", (ex_ + sg * 0.062, ey_ - 0.030, 0.0085), (0.096, 0.004, 0.002), SEAM, yaw=sg * 0.62)
    make_box("Storefront_Ledge", (0.0, -0.14, 2.60), (1.20, 0.15, 0.08), (0.34, 0.30, 0.26, 1.0))
    make_crow("Bindery_Crow", 0.0, -0.14, 2.64, facing=-1.0)


def build_street_2026_12():
    """(pass 616) THE STREET OUTSIDE — the shop had nothing past its front wall.
    Vol 6 ch2: "The Bindery occupies a narrow storefront on Live Oak Street,
    four blocks off the interstate exit"; "As she crosses the parking lot to
    her bike ... she glances back at the shop's front window"; "Maya can see
    through the glass, at the counter"; "She mounts her bike. She rides back
    toward Harmony Creek" (n36-41) played inside the shop, and the front
    window looked out on nothing. Built big and untagged (the window sees
    it from inside): the facade over the storefront with its sign band, a
    row of four neighbouring storefronts as solid blocks, the sidewalk, a
    head-in lot of stalls one curb down, two parked cars, lot poles, Maya's
    bike at a staple rack by the door, Live Oak Street past the lot and a
    low skyline. Coordinates as the shop: y < 0 is outside, the floor at
    z 0 is the sidewalk's level; the lot is 15 cm down."""
    brick, brick_dk = (0.52, 0.36, 0.28, 1.0), (0.40, 0.28, 0.22, 1.0)
    concrete, asphalt, stripe = (0.62, 0.60, 0.56, 1.0), (0.20, 0.20, 0.21, 1.0), (0.86, 0.86, 0.80, 1.0)
    glass_dk = (0.18, 0.22, 0.26, 1.0)
    # the facade over the storefront, and its sign band (lettering is the picture's job)
    make_box("Facade_Parapet", (0.0, -0.05, CEIL + 0.60), (ROOM_W + 0.40, 0.20, 1.20), brick)
    make_box("Facade_Sign_Board", (0.0, -0.17, CEIL + 0.42), (2.60, 0.04, 0.50), (0.18, 0.26, 0.22, 1.0))
    make_box("Facade_Sign_Border", (0.0, -0.195, CEIL + 0.42), (2.66, 0.01, 0.56), COL_SIGN)
    make_box("Facade_Sign_Field", (0.0, -0.20, CEIL + 0.42), (2.50, 0.01, 0.40), (0.18, 0.26, 0.22, 1.0))
    make_box("Facade_Coping", (0.0, -0.05, CEIL + 1.23), (ROOM_W + 0.50, 0.28, 0.06), brick_dk)
    # the row: two storefronts each side, solid blocks as deep as the shop
    nbrs = (("W0", -5.25, (0.66, 0.58, 0.46, 1.0), (0.42, 0.20, 0.18, 1.0)),
            ("W1", -11.25, (0.50, 0.46, 0.44, 1.0), (0.20, 0.32, 0.40, 1.0)),
            ("E0", 5.25, (0.58, 0.42, 0.32, 1.0), (0.26, 0.36, 0.24, 1.0)),
            ("E1", 11.25, (0.70, 0.66, 0.56, 1.0), (0.46, 0.36, 0.18, 1.0)))
    for nm, cx, wall, awn in nbrs:
        make_box(f"Row_{nm}_Block", (cx, 4.5, 2.2), (5.90, 9.0, 4.40), wall)
        make_box(f"Row_{nm}_Window", (cx - 0.55, -0.015, 1.45), (3.60, 0.03, 1.90), glass_dk)
        make_box(f"Row_{nm}_Sill", (cx - 0.55, -0.05, 0.46), (3.70, 0.10, 0.08), brick_dk)
        make_box(f"Row_{nm}_Door", (cx + 2.05, -0.015, 1.10), (0.95, 0.03, 2.20), glass_dk)
        make_box(f"Row_{nm}_Door_Frame", (cx + 2.05, -0.035, 2.24), (1.05, 0.04, 0.08), COL_FRAME)
        make_box(f"Row_{nm}_Sign", (cx, -0.02, 3.55), (4.60, 0.04, 0.55), (wall[0] * 0.6, wall[1] * 0.6, wall[2] * 0.6, 1.0))
        make_box(f"Row_{nm}_Awning", (cx - 0.20, -0.60, 2.78), (5.00, 1.20, 0.08), awn)
        make_box(f"Row_{nm}_Awning_Valance", (cx - 0.20, -1.19, 2.66), (5.00, 0.02, 0.22), awn)
    # the sidewalk (the shop floor's level), its curb, and the lot one curb down
    make_box("Sidewalk", (0.0, -1.32, -0.075), (28.6, 2.64, 0.15), concrete)
    for k in range(1, 11):
        make_box(f"Sidewalk_Joint_{k}", (-14.3 + k * 2.6, -1.32, 0.001), (0.02, 2.60, 0.002), (0.48, 0.47, 0.44, 1.0))
    make_box("Curb_Face", (0.0, -2.66, -0.075), (28.6, 0.04, 0.15), (0.54, 0.52, 0.48, 1.0))
    make_box("Lot_Asphalt", (0.0, -10.4, -0.20), (40.0, 15.4, 0.10), asphalt)
    for k in range(10):
        sx = -12.6 + k * 2.8
        make_box(f"Lot_Stall_Line_{k}", (sx, -5.20, -0.148), (0.10, 4.80, 0.004), stripe)
        if k < 9:
            make_box(f"Lot_Wheel_Stop_{k}", (sx + 1.4, -3.15, -0.10), (1.60, 0.16, 0.10), concrete)
    make_box("Lot_Drive_Line", (0.0, -12.5, -0.148), (26.0, 0.10, 0.004), stripe)
    make_car("Lot_Car_W", -8.4, -5.30, 4.4, (0.52, 0.18, 0.16, 1.0), along="Y", z0=-0.15, background=True)
    make_car("Lot_Car_E", 7.0, -5.40, 5.2, (0.70, 0.70, 0.68, 1.0), pickup=True, along="Y", z0=-0.15, background=True)
    for k, px in enumerate((-9.0, 9.0)):
        make_cyl(f"Lot_Pole_{k}", (px, -13.6, 3.35), 0.09, 7.0, (0.40, 0.40, 0.42, 1.0), segments=8)
        make_box(f"Lot_Pole_{k}_Head", (px, -13.25, 6.80), (0.30, 0.80, 0.16), (0.30, 0.30, 0.32, 1.0))
        make_box(f"Lot_Pole_{k}_Lens", (px, -13.0, 6.71), (0.24, 0.40, 0.02), (0.92, 0.86, 0.70, 1.0))
    # Live Oak Street, past the lot
    make_box("Street_Curb", (0.0, -18.15, -0.12), (60.0, 0.30, 0.16), concrete)
    make_box("Street_Asphalt", (0.0, -22.5, -0.24), (60.0, 8.4, 0.10), (0.17, 0.17, 0.18, 1.0))
    for k in range(12):
        make_box(f"Street_Center_Dash_{k}", (-27.0 + k * 5.0, -22.5, -0.188), (2.4, 0.12, 0.004), (0.86, 0.74, 0.22, 1.0))
    make_box("Street_Far_Walk", (0.0, -28.0, -0.12), (60.0, 2.6, 0.16), concrete)
    make_box("Ground_Beyond", (0.0, -40.0, -0.26), (120.0, 22.0, 0.10), (0.36, 0.38, 0.26, 1.0))
    make_far_bands("Bindery_Far", (0.48, 0.44, 0.38, 1.0), [(34.0, 46.0, 6.0, 1.0), (52.0, 70.0, 10.0, 0.80)],
                   sides="SEW", cx=0.0, cy=-12.0, profile="roofline", corners=True)
    # the staple rack by the door and Maya's bike in it ("her bike has been, since her
    # arrival, her full transportation stack")
    rx, ry = 1.75, -1.05
    steel = (0.56, 0.56, 0.56, 1.0)
    make_tube("Bike_Rack", [(rx - 0.40, ry, 0.0), (rx - 0.40, ry, 0.80), (rx + 0.40, ry, 0.80), (rx + 0.40, ry, 0.0)], 0.025, steel, segments=6)
    bike, tire = (0.26, 0.42, 0.36, 1.0), (0.10, 0.10, 0.10, 1.0)
    by = ry - 0.12
    rw = 0.33
    for nm, x in (("Rear", rx - 0.50), ("Front", rx + 0.52)):
        make_cyl(f"Maya_Bike_Wheel_{nm}", (x, by, rw), rw, 0.035, tire, segments=18, axis='Y')
        make_cyl(f"Maya_Bike_Wheel_{nm}_Rim", (x, by, rw), rw - 0.04, 0.04, (0.66, 0.66, 0.64, 1.0), segments=18, axis='Y')
        make_cyl(f"Maya_Bike_Wheel_{nm}_Hub", (x, by, rw), 0.04, 0.10, steel, segments=8, axis='Y')
    bb, seat, head = (rx - 0.04, by, 0.30), (rx - 0.18, by, 0.80), (rx + 0.44, by, 0.84)
    make_tube("Maya_Bike_Frame_Seat", [bb, seat], 0.016, bike)
    make_tube("Maya_Bike_Frame_Down", [bb, (rx + 0.41, by, 0.72)], 0.018, bike)
    make_tube("Maya_Bike_Frame_Top", [seat, head], 0.016, bike)
    make_tube("Maya_Bike_Frame_Stay", [bb, (rx - 0.50, by, rw)], 0.012, bike)
    make_tube("Maya_Bike_Frame_SeatStay", [seat, (rx - 0.50, by, rw)], 0.011, bike)
    make_tube("Maya_Bike_Frame_Fork", [head, (rx + 0.52, by, rw)], 0.014, bike)
    make_tube("Maya_Bike_Seatpost", [seat, (rx - 0.21, by, 0.90)], 0.012, steel)
    make_box("Maya_Bike_Saddle", (rx - 0.22, by, 0.925), (0.26, 0.10, 0.05), (0.14, 0.12, 0.10, 1.0))
    make_tube("Maya_Bike_Stem", [head, (rx + 0.45, by, 0.98)], 0.013, steel)
    make_cyl("Maya_Bike_Handlebar", (rx + 0.45, by, 0.99), 0.012, 0.46, steel, segments=6, axis='Y')


def main():
    clear_scene()
    build_shell()
    build_storefront()
    build_wall_cases()
    build_counter()
    build_center_tables()
    build_pendants()
    build_hero_props_2026_09()
    build_street_2026_12()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/bindery.glb"))
    print(f"\n[build_bindery] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
