"""Centro Foods — the sales floor — vol 6 (Diego's night shift, inventory).

DRAFT 6 · AT SUPERMARKET SCALE (2026-10-07). The user: "Don't be afraid
to make spaces and floorplans bigger. Backgrounds always felt small and
claustrophobic." Drafts 1-5 put a supermarket — "she covers all twelve
aisles and the produce wet wall and the dairy case and the meat counter
and the back stockroom and the dock and the manager's office and the
break room" — in a 10 x 8 m box with two gondolas, and every pass since
had been shaving fixtures to make it walkable. This draft builds the
floor a Centro Foods on the edge of a New Auburn industrial corridor
actually has: 30 x 22 m under a 5.4 m open-structure ceiling (bar joists,
the main duct, fluorescent strips hung on wires over the lanes).

  · FRONT (south, the storefront): the entrance with its sliding doors
    and mats, the cart corral, two runs of storefront glass onto the lot;
    four checkout lanes with their lane lights (the five on lane 1's belt,
    Diego's backpack in the cubby behind it), the customer service desk.
  · PRODUCE (west front): "the produce wet wall" along the west wall —
    sloped misted racks of greens — and three produce islands, the
    hanging scale over the first; the wet-floor cone at the wet wall.
  · THE AISLES: six 9 m gondolas running front-to-back make Aisles 5-9
    (1.9 m lanes; Aisle Seven, canned vegetables, the centre lane), end
    caps on the south ends, a blade sign over every lane's mouth.
    "Diego parks the hand truck. He starts pulling cases of stewed
    tomatoes off the pallet and onto the lower shelf" — the pallet in
    Aisle Seven against the shelf, Russell's clipboard and Diego's phone
    and the chain-issued scanner on its load, the dented can leaking.
  · THE BACK (north): "the dairy case" — twelve reach-in doors, one
    "propped open with a milk crate because the lock has been sticking
    since July", Russell's thermometer on its inner face; the double flap
    doors to RECEIVING ("the corner from receiving into Aisle Seven") and
    the cardboard bale beside them; the meat counter's service case.
  · THE EAST SIDE: the deli (where Marisol works) and the bakery, the
    frozen bank of glass doors.
  · Outside the glass: the lot, the walk and curb, a parked car, the
    cart corral, a lamp post, the strip across.

Lanes are 1.9 m between gondolas, 1.8 m in the action alley in front of
the end caps, 2-4 m everywhere else; walkway_audit and case_access_audit
are floors, not targets.

DRAFT 7 (2026-11-29, pass 482): TWELVE AISLES — 48 m wide; Aisles 1-4 west
and 10-12 east, each gondola stocked by the aisle it faces (Aisle Seven:
canned vegetables one side, dry pasta the other; Aisle 4 cereal; Aisle 8
canned soup); two-digit blades; the produce side 10.4 m west with two more
islands and its own storefront run; the deli, bakery, frozen bank, service
desk and office 7.8 m east; six checkout lanes; THE PRODUCE COOLER, a
walk-in behind the produce side with Russell's thermometer inside its
door (it had been on the dairy door).
Draft 8 targets: the reach-in coolers' contents
by the merchandise grammar (still blocks); price-check signs and shelf
talkers; the manager's office window over the front; wear and D3 at the
new scale; aisles 1-4 and 10-12 implied past the frame edges.
"""
import os, sys, math
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path:
    sys.path.insert(0, _BT)
from _props import palette as P
from _props.geometry import (clear_scene, make_box, make_chamfer_box, make_cyl, make_lathe,
                             make_tube, make_rot_box, make_blob, export_glb)
from _props.objects import make_smartphone
from _props.structure import make_floor, make_wall, make_wall_with_openings, make_ceiling, make_frame_ring
from _props.store_fixtures import make_counter, make_register, make_credit_card_terminal
from _props.shelving import make_endcap
from _props.food_service import make_coffee_pots, make_donut_display
from _props.coolers_drinks import make_cooler_row
from _props.decor import make_wall_clock, make_calendar
from _props.merch import stock_gondola, merch_section

# DRAFT 7 (2026-11-29, pass 482) — TWELVE AISLES. "she covers all twelve
# aisles and the produce wet wall and the dairy case and the meat counter
# ..." (ch10): the floor held Aisles 5-9 and called the rest "implied past
# the frame edges". It is 48 m wide now: four gondolas west (Aisles 1-4),
# three east (10-12); the produce side moved 10.4 m west, the deli, the
# bakery, the frozen bank, the service desk and the office 7.8 m east.
# Aisles 5-9 stand where they stood (Aisle Seven, its pallet, its frames).
WEST_DX, EAST_DX = -10.4, 7.8
X0, X1, Y0, Y1 = -15.0 + WEST_DX, 15.0 + EAST_DX, 0.0, 22.0       # wall centre lines
XW, XE, YS, YN = X0 + 0.1, X1 - 0.1, 0.1, 21.9                    # wall room faces
XC = (X0 + X1) / 2.0
CEIL = 5.4
STRIP_Z = 3.9                                 # the fluorescent strips hang here
PAL_WALL = {"wall": (0.86, 0.86, 0.82, 1.0), "baseboard": (0.30, 0.30, 0.30, 1.0)}
COL_FLOOR = (0.80, 0.79, 0.74, 1.0); COL_SEAM = (0.56, 0.56, 0.52, 1.0)
COL_ACCENT = (0.24, 0.52, 0.34, 1.0)          # Centro green
STEEL = (0.62, 0.63, 0.64, 1.0)
DARK = (0.20, 0.20, 0.22, 1.0)
PAPER = (0.94, 0.93, 0.88, 1.0)

GONDOLA_XS = (-13.80, -11.20, -8.60, -6.00, -3.40, -0.80, 1.80, 4.40, 7.00, 9.60, 12.20, 14.80, 17.40)
G_Y0, G_Y1 = 7.50, 16.50                      # front-to-back runs
G_LEVELS = [0.34 + k * 0.40 for k in range(5)]
LANE_XS = [(a + b) / 2.0 for a, b in zip(GONDOLA_XS, GONDOLA_XS[1:])]   # aisles 1..12
AISLE_7_X = LANE_XS[6]
FAR_GONDOLAS = (0, 1, 2, 10, 11, 12)          # pass 483: stocked as blocks (see build_aisles)
# each gondola's two faces: (its EAST face — the aisle east of it, its WEST
# face — the aisle west of it), by the text where it names them
GONDOLA_PLANS = (("sauces", "chips"),        # g0: Aisle 1 (baking) | the produce lane
                 ("chips", "sauces"),         # Aisle 2 snacks | Aisle 1
                 ("candy", "chips"),          # Aisle 3 candy and cookies | 2
                 ("cereal", "candy"),         # Aisle 4 CEREAL ("BT is in cereal") | 3
                 ("grocery", "cereal"),       # Aisle 5 breakfast | 4
                 ("pasta", "grocery"),        # Aisle 6 rice and pasta | 5
                 ("canned", "pasta"),         # AISLE SEVEN canned vegetables ("stewed tomatoes") | 6
                 ("canned", "pasta"),         # Aisle 8 canned soup | AISLE SEVEN dry pasta ("Russell is in dry pasta")
                 ("sauces", "sauces"),        # Aisle 9 condiments | 8 sauces
                 ("drinks", "grocery"),       # Aisle 10 drinks | 9
                 ("auto", "drinks"),          # Aisle 11 household | 10
                 ("auto", "auto"),            # Aisle 12 | 11
                 ("chips", "auto"))           # the east lane | Aisle 12
COOLER_WALL_Y = 21.40                         # the reach-in doors' face
DAIRY_DOORS = [-15.0 + 2.0 + 0.66 + k * 1.32 for k in range(12)]   # behind Aisles 2-7, where it stood
PROPPED = 10                                  # the door with the milk crate
CHECK_XS = (3.0, 5.4, 7.8, 10.2, 12.6, 15.0)        # draft 7: six lanes for twelve aisles
CHECK_Y = 3.6
PC_X = -21.4                                  # the produce walk-in's door in the north wall (draft 7)


# ── the shell ──────────────────────────────────────────────────────
def build_shell():
    make_floor("Floor", (XC, (Y0 + Y1) / 2.0, 0.0), size_x=X1 - X0 + 0.4, size_y=Y1 - Y0 + 0.4,
               palette={"vinyl": COL_FLOOR, "seam": COL_SEAM})
    for j in range(1, int(Y1 - Y0)):
        make_box(f"Floor_Tile_Seam_{j}", (XC, Y0 + j, 0.0015), (X1 - X0, 0.015, 0.002), COL_SEAM)
    make_wall("Wall_W", (X0, (Y0 + Y1) / 2.0, 0), length=Y1 - Y0 + 0.4, height=CEIL, axis='Y',
              palette=PAL_WALL, baseboard_face_sign=+1)
    make_wall("Wall_E", (X1, (Y0 + Y1) / 2.0, 0), length=Y1 - Y0 + 0.4, height=CEIL, axis='Y',
              palette=PAL_WALL, baseboard_face_sign=-1)
    make_wall_with_openings("Wall_N", (XC, Y1, 0), length=X1 - X0 + 0.4, height=CEIL, axis='X', palette=PAL_WALL,
                            baseboard_face_sign=-1, openings=[(PC_X, 1.10, 1.30, 2.20), (5.0, 1.20, 1.80, 2.40)])
    make_wall_with_openings("Wall_S", (XC, Y0, 0), length=X1 - X0 + 0.4, height=CEIL, axis='X',
                            palette={"wall": (0.24, 0.50, 0.34, 1.0), "baseboard": DARK}, baseboard_face_sign=+1,
                            openings=[(-20.0, 1.90, 8.0, 1.80), (-8.5, 1.90, 9.0, 1.80), (0.0, 1.30, 2.60, 2.60), (8.0, 1.90, 6.0, 1.80)])
    make_ceiling("Ceil", (XC, (Y0 + Y1) / 2.0, CEIL), size_x=X1 - X0 + 0.4, size_y=Y1 - Y0 + 0.4, with_grid=False,
                 palette={"tile": (0.34, 0.35, 0.36, 1.0)})
    # the open structure: bar joists, the main duct, a sprinkler main
    for k in range(int((X1 - X0 - 3.0) / 2.25) + 1):
        x = X0 + 1.5 + k * 2.25
        make_box(f"Ceiling_Joist_{k}", (x, (Y0 + Y1) / 2.0, CEIL - 0.20), (0.08, Y1 - Y0, 0.40), (0.28, 0.29, 0.30, 1.0))
    make_cyl("Ceiling_Duct_Main", (XC, 11.0, CEIL - 0.85), 0.38, X1 - X0 - 1.0, (0.62, 0.64, 0.66, 1.0), axis='X', segments=12)
    for k, x in enumerate((-19.0, -9.0, -1.0, 7.0, 16.0)):
        make_cyl(f"Ceiling_Duct_Drop_{k}", (x, 11.0, CEIL - 0.335), 0.20, 0.67, (0.62, 0.64, 0.66, 1.0), segments=10)
    make_cyl("Ceiling_Sprinkler_Main", (XC, 6.0, CEIL - 0.45), 0.05, X1 - X0 - 1.0, (0.70, 0.18, 0.16, 1.0), axis='X', segments=6)
    # the storefront: glass in the two runs, mullions, the sliding doors
    for nm, cx, w in (("WW", -20.0, 8.0), ("W", -8.5, 9.0), ("E", 8.0, 6.0)):   # draft 7: a third run, the produce side's
        make_box(f"Storefront_{nm}_Glass", (cx, Y0, 1.90), (w, 0.012, 1.80), (0.70, 0.80, 0.84, 0.22))
        n = int(w / 1.5)
        for k in range(n + 1):
            make_box(f"Storefront_{nm}_Mullion_{k}", (cx - w / 2.0 + k * w / n, Y0, 1.90), (0.06, 0.12, 1.80), STEEL)
        for k, z in enumerate((1.0, 2.8)):
            make_box(f"Storefront_{nm}_Rail_{k}", (cx, Y0, z), (w, 0.12, 0.06), STEEL)
        if nm != "WW":
            make_box(f"Storefront_{nm}_Decal", (cx - w / 4.0, Y0 + 0.012, 2.30), (1.40, 0.003, 0.50), (0.94, 0.86, 0.30, 1.0))
    for sgn, nm in ((-1, "W"), (1, "E")):
        make_box(f"Entrance_Door_{nm}", (sgn * 0.95, Y0 - 0.06, 1.25), (1.0, 0.04, 2.40), (0.70, 0.80, 0.84, 0.30))
        make_box(f"Entrance_Door_{nm}_Frame", (sgn * 0.95, Y0 - 0.06, 2.47), (1.0, 0.06, 0.06), STEEL)
    make_box("Exit_Sign", (0.0, YS + 0.20, 2.95), (0.40, 0.06, 0.20), (0.94, 0.94, 0.90, 1.0))
    make_box("Exit_Sign_Letters", (0.0, YS + 0.168, 2.95), (0.28, 0.004, 0.10), (0.90, 0.16, 0.14, 1.0))
    make_cyl("Exit_Sign_Conduit", (0.0, YS + 0.20, (3.05 + CEIL) / 2.0), 0.008, CEIL - 3.05, (0.62, 0.62, 0.60, 1.0), segments=5)
    make_box("Entrance_Mat_Out", (0.0, -0.80, 0.008), (2.6, 1.20, 0.016), DARK)
    make_box("Entrance_Mat_In", (0.0, 0.90, 0.008), (2.6, 1.40, 0.016), DARK)
    make_box("Entrance_Sign", (0.0, -0.15, 3.60), (6.0, 0.08, 1.20), (0.94, 0.94, 0.90, 1.0))
    make_box("Entrance_Sign_Letters", (0.0, -0.195, 3.60), (4.6, 0.01, 0.62), COL_ACCENT)


# ── the front: checkouts, service desk, carts ─────────────────────
def _lane_light(prefix, x, y, n):
    make_cyl(f"{prefix}_Pole", (x, y, 1.10), 0.03, 2.20, STEEL, segments=8)
    make_box(f"{prefix}_Box", (x, y, 2.38), (0.30, 0.30, 0.36), (0.94, 0.94, 0.90, 1.0))
    make_box(f"{prefix}_Number", (x, y - 0.152, 2.38), (0.14, 0.004, 0.20), (0.18, 0.18, 0.20, 1.0))
    make_box(f"{prefix}_Number_Ink", (x + (0.03 if n % 2 else -0.03), y - 0.155, 2.38), (0.03, 0.002, 0.16), (0.94, 0.94, 0.90, 1.0))


def build_front():
    for k, cx in enumerate(CHECK_XS):
        top_z = make_counter(f"Checkout_{k}", (cx, CHECK_Y, 0.0), length=2.60, depth=0.90, height=0.90,
                             palette={"formica": (0.60, 0.64, 0.66, 1.0), "top": (0.24, 0.26, 0.28, 1.0),
                                      "kick": (0.24, 0.26, 0.28, 1.0)})
        make_box(f"Checkout_{k}_Belt", (cx - 0.05, CHECK_Y - 0.25, top_z + 0.015), (0.46, 1.80, 0.03), (0.12, 0.12, 0.14, 1.0))
        for gi in range(6):
            make_box(f"Checkout_{k}_Belt_Rib_{gi}", (cx - 0.05, CHECK_Y - 1.05 + gi * 0.32, top_z + 0.0305), (0.46, 0.02, 0.002),
                     (0.24, 0.24, 0.26, 1.0))
        make_register(f"Checkout_{k}_Register", (cx + 0.12, CHECK_Y + 0.95, top_z))
        make_credit_card_terminal(f"Checkout_{k}_CardTerm", (cx - 0.38, CHECK_Y + 0.75, top_z))
        make_box(f"Checkout_{k}_Scanner_Glass", (cx - 0.05, CHECK_Y + 0.62, top_z + 0.004), (0.30, 0.22, 0.006), (0.24, 0.36, 0.30, 1.0))
        # the bag carousel at the belt's end, the candy rack on the lane face
        make_cyl(f"Checkout_{k}_Bagger_Post", (cx + 0.10, CHECK_Y + 1.62, 0.50), 0.03, 1.00, STEEL, segments=8)
        make_cyl(f"Checkout_{k}_Bagger_Top", (cx + 0.10, CHECK_Y + 1.62, 1.02), 0.28, 0.03, STEEL, segments=12)
        for b in range(3):
            ang = b * 2.094
            make_box(f"Checkout_{k}_Bagger_Bag_{b}", (cx + 0.10 + 0.20 * math.cos(ang), CHECK_Y + 1.62 + 0.20 * math.sin(ang), 0.86),
                     (0.18, 0.18, 0.28), (0.94, 0.94, 0.92, 1.0))
        make_box(f"Checkout_{k}_Candy_Rack", (cx - 0.47, CHECK_Y - 0.60, 0.55), (0.04, 1.10, 1.10), DARK)
        for sh in range(4):
            make_box(f"Checkout_{k}_Candy_Rack_Shelf_{sh}", (cx - 0.55, CHECK_Y - 0.60, 0.14 + sh * 0.27), (0.12, 1.10, 0.02), STEEL)
            # the impulse stock by the merch grammar (2026-10-07: solid toy
            # blocks) — gum tubes, jerky, nuts, faced to the lane (-X),
            # authored along X and turned onto the rack's Y run
            from _props import merch as M
            px, py = cx - 0.55, CHECK_Y - 0.60
            M._ROT, M._LEAN = (px, py), True
            try:
                for si, kind in enumerate((("tubes", "jerky"), ("jerky", "nuts"), ("tubes", "tubes"), ("nuts", "jerky"))[sh]):
                    M.merch_section(f"Checkout_{k}_Candy_Rack_Stock_{sh}_{si}", kind, px - 0.55 + si * 0.55, py + 0.06, +1,
                                    0.14 + sh * 0.27 + 0.01, k * 7 + sh * 3 + si, width=0.55)
            finally:
                M._ROT, M._LEAN = None, False
        _lane_light(f"Checkout_{k}_Lane_Light", cx + 0.40, CHECK_Y - 1.45, k + 1)   # at the lane's entry, off the counter
    # THE FIVE on lane 1's belt; DIEGO'S BACKPACK in the cubby behind lane 1
    cx = CHECK_XS[0]
    # on the belt's ribs (2026-10-24: it sat at 0.933, 3 cm INSIDE the 0.96 top
    # make_counter returns — the insert montage showed a bare belt)
    make_box("Five_Dollar_Bill", (cx - 0.05, CHECK_Y - 0.40, top_z + 0.0305 + 0.0018), (0.156, 0.066, 0.0015), (0.62, 0.68, 0.56, 1.0))
    make_chamfer_box("Register_Cubby", (cx + 0.63, CHECK_Y + 0.30, 0.45), (0.36, 1.20, 0.90), (0.46, 0.42, 0.36, 1.0))
    make_chamfer_box("Register_Cubby_Backpack", (cx + 0.63, CHECK_Y + 0.10, 1.11), (0.30, 0.32, 0.42), (0.30, 0.36, 0.30, 1.0))
    # the customer service desk, east wall front
    sdx = XE - 1.6          # draft 7: the east wall moved 7.8 m east
    make_counter("Service_Desk", (sdx, 2.70, 0.0), length=3.20, depth=0.80, height=1.05,
                 palette={"formica": COL_ACCENT, "top": (0.24, 0.26, 0.28, 1.0), "kick": DARK})
    make_box("Service_Desk_Sign", (sdx, 3.75, 3.30), (0.06, 2.40, 0.50), (0.94, 0.94, 0.90, 1.0))
    for e in (-1, 1):
        make_cyl(f"Service_Desk_Sign_Wire_{e:+d}", (sdx, 3.75 + e * 1.0, (3.55 + CEIL) / 2.0), 0.006, CEIL - 3.55, STEEL, segments=4)
    make_box("Service_Desk_Sign_Letters", (sdx - 0.04, 3.75, 3.30), (0.01, 1.80, 0.22), COL_ACCENT)
    # the cart corral just inside the entrance, west
    for k in range(5):
        _cart(f"Cart_Corral_{k}", -3.40 + k * 0.20, 1.40)
    for b in range(5):
        make_box(f"Basket_Stack_{b}", (-1.95, 0.55, 0.05 + b * 0.10), (0.34, 0.24, 0.10), (0.62, 0.30, 0.24, 1.0))


def _cart(prefix, cx, cy):
    """A wire cart facing north (nested carts share the frame)."""
    wire = (0.72, 0.74, 0.78, 1.0)
    for zi, bz in enumerate((0.46, 0.60, 0.74)):
        w, d = 0.22 + zi * 0.02, 0.32 + zi * 0.02
        make_tube(f"{prefix}_Rail_{zi}", [(cx - w, cy - d, bz), (cx + w, cy - d, bz), (cx + w, cy + d, bz),
                                          (cx - w, cy + d, bz), (cx - w, cy - d, bz)], 0.006, wire, segments=5)
    for ci, (u, v) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        make_tube(f"{prefix}_Upright_{ci}", [(cx + u * 0.22, cy + v * 0.32, 0.44), (cx + u * 0.26, cy + v * 0.36, 0.80)], 0.007, wire, segments=5)
    make_box(f"{prefix}_Floor", (cx, cy, 0.45), (0.44, 0.62, 0.012), wire)
    for u in (-1, 1):
        make_tube(f"{prefix}_Leg_{u:+d}", [(cx + u * 0.20, cy - 0.28, 0.10), (cx + u * 0.20, cy - 0.28, 0.44),
                                           (cx + u * 0.20, cy + 0.28, 0.44), (cx + u * 0.20, cy + 0.28, 0.10)], 0.01, STEEL, segments=5)
    make_tube(f"{prefix}_Handle", [(cx - 0.26, cy - 0.36, 0.80), (cx - 0.26, cy - 0.42, 0.92), (cx + 0.26, cy - 0.42, 0.92),
                                   (cx + 0.26, cy - 0.36, 0.80)], 0.012, STEEL, segments=6)
    make_cyl(f"{prefix}_Grip", (cx, cy - 0.42, 0.92), 0.018, 0.30, (0.72, 0.20, 0.18, 1.0), axis='X', segments=8)
    for wi, (u, v) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        make_lathe(f"{prefix}_Caster_{wi}", (cx + u * 0.20, cy + v * 0.28, 0.0),
                   [(0.0, 0.0), (0.04, 0.005), (0.045, 0.06), (0.03, 0.09), (0.0, 0.10)], P.METAL_BLACK, segments=8)


# ── produce ────────────────────────────────────────────────────────
PRODUCE_COLS = [(0.82, 0.24, 0.20, 1.0), (0.92, 0.58, 0.20, 1.0), (0.86, 0.82, 0.32, 1.0),
                (0.36, 0.54, 0.28, 1.0), (0.62, 0.30, 0.42, 1.0), (0.94, 0.86, 0.40, 1.0)]


def _produce_island(prefix, cx, cy, seed):
    make_chamfer_box(f"{prefix}_Base", (cx, cy, 0.315), (2.40, 1.40, 0.63), (0.42, 0.30, 0.20, 1.0))
    make_box(f"{prefix}_Tier1", (cx, cy - 0.10, 0.66), (2.40, 1.20, 0.06), (0.52, 0.38, 0.26, 1.0))
    make_box(f"{prefix}_Tier2_Riser", (cx, cy + 0.30, 0.79), (2.40, 0.60, 0.20), (0.42, 0.30, 0.20, 1.0))
    make_box(f"{prefix}_Tier2", (cx, cy + 0.30, 0.92), (2.40, 0.60, 0.06), (0.52, 0.38, 0.26, 1.0))
    for gi in range(8):
        gx = cx - 1.05 + gi * 0.30
        col = PRODUCE_COLS[(gi + seed) % len(PRODUCE_COLS)]
        for kk in range(6):
            make_lathe(f"{prefix}_Fruit_{gi}_{kk}", (gx + (kk % 3) * 0.08 - 0.08, cy - 0.40 + (kk // 3) * 0.10, 0.69),
                       [(0.0, 0.0), (0.035, 0.008), (0.05, 0.035), (0.048, 0.065), (0.03, 0.085), (0.0, 0.09)], col, segments=6)
    for li in range(7):
        make_box(f"{prefix}_Greens_{li}", (cx - 0.95 + li * 0.32, cy + 0.30, 1.01), (0.22, 0.20, 0.12),
                 ((0.34, 0.50, 0.26, 1.0), (0.46, 0.60, 0.30, 1.0))[li % 2])
    make_box(f"{prefix}_Price_Card", (cx, cy - 0.705, 0.55), (0.30, 0.004, 0.14), PAPER)


def build_produce():
    # THE PRODUCE WET WALL — sloped misted racks along the west wall
    wx0 = XW
    make_box("Wet_Wall_Back", (wx0 + 0.05, 6.75, 1.40), (0.10, 9.5, 2.80), (0.20, 0.30, 0.24, 1.0))
    make_box("Wet_Wall_Base", (wx0 + 0.50, 6.75, 0.35), (0.90, 9.5, 0.70), (0.30, 0.32, 0.30, 1.0))
    for t, (depth, z) in enumerate(((0.90, 0.82), (0.62, 1.18), (0.36, 1.54))):
        make_box(f"Wet_Wall_Tier_{t}", (wx0 + 0.05 + depth / 2.0, 6.75, z), (depth, 9.4, 0.04), STEEL)
        gx = wx0 + 0.05 + depth - 0.17
        for k in range(30):
            make_box(f"Wet_Wall_Tier_{t}_Greens_{k}", (gx, 2.20 + k * 0.31, z + 0.07), (0.30, 0.26, 0.10),
                     ((0.30, 0.50, 0.26, 1.0), (0.42, 0.60, 0.30, 1.0), (0.56, 0.30, 0.42, 1.0), (0.36, 0.54, 0.22, 1.0))[(k + t) % 4])
    make_cyl("Wet_Wall_Mist_Bar", (wx0 + 0.30, 6.75, 2.68), 0.02, 9.4, STEEL, axis='Y', segments=6)
    make_box("Wet_Wall_Canopy", (wx0 + 0.45, 6.75, 2.75), (0.90, 9.5, 0.10), COL_ACCENT)
    make_box("Wet_Wall_Canopy_Lamp", (wx0 + 0.70, 6.75, 2.695), (0.10, 9.2, 0.02), (0.98, 0.96, 0.86, 1.0))
    # three islands, the hanging scale over the first
    # draft 7: the produce side 10.4 m west; two more islands across the
    # front of Aisles 1-3 (the produce floor runs to the entrance)
    for k, (cx, cy) in enumerate(((-21.4, 4.5), (-21.4, 8.6), (-18.0, 6.5), (-14.0, 4.0), (-10.6, 4.0))):
        _produce_island(f"Produce_Island_{k}", cx, cy, k * 3)
    sx, sy = -20.6, 4.5
    make_lathe("Produce_Scale_Body", (sx, sy, 1.47), [(0.12, 0.0), (0.13, 0.02), (0.13, 0.14), (0.10, 0.16), (0.0, 0.16)], STEEL, segments=12)
    make_cyl("Produce_Scale_Dial", (sx, sy - 0.132, 1.55), 0.09, 0.006, (0.92, 0.92, 0.88, 1.0), axis='Y', segments=14)
    make_tube("Produce_Scale_Rod", [(sx, sy, 1.63), (sx, sy, CEIL)], 0.008, STEEL, segments=5)
    make_lathe("Produce_Scale_Pan", (sx, sy, 1.30), [(0.0, 0.0), (0.16, 0.0), (0.18, 0.03), (0.16, 0.04), (0.0, 0.035)],
               (0.72, 0.74, 0.78, 1.0), segments=14)
    for ci2 in range(3):
        ang2 = ci2 * 2.094
        make_tube(f"Produce_Scale_Chain_{ci2}", [(sx + 0.15 * math.cos(ang2), sy + 0.15 * math.sin(ang2), 1.34), (sx, sy, 1.47)],
                  0.003, STEEL, segments=4)
    # bins of onions and potatoes under the storefront glass
    for k in range(4):
        bx = -23.6 + k * 1.02      # one row of bins, butted, under the produce side's glass
        make_box(f"Produce_Bin_{k}", (bx, 0.46, 0.35), (1.0, 0.70, 0.70), (0.52, 0.38, 0.24, 1.0))
        make_blob(f"Produce_Bin_{k}_Pile", (bx, 0.46, 0.72), 0.36, ((0.80, 0.62, 0.40, 1.0), (0.62, 0.46, 0.30, 1.0))[k % 2],
                  noise=0.15, seed=k, squash=0.45)
    # the wet-floor cone at the wet wall's misted edge
    make_chamfer_box("Cone_Base", (-23.3, 10.4, 0.02), (0.30, 0.30, 0.04), (0.96, 0.72, 0.20, 1.0), chamfer=0.01)
    make_lathe("Cone_Body", (-23.3, 10.4, 0.04), [(0.13, 0.0), (0.12, 0.05), (0.03, 0.62), (0.0, 0.64)], (0.96, 0.72, 0.20, 1.0), segments=12)
    make_box("Cone_Sign", (-23.3, 10.322, 0.36), (0.12, 0.002, 0.10), (0.16, 0.16, 0.18, 1.0))


# ── the aisles ─────────────────────────────────────────────────────
def _digit(prefix, x, y, z, n, h=0.30, col=(0.96, 0.96, 0.92, 1.0)):
    """A seven-segment numeral on a north/south-facing board (y = its face)."""
    segs = {0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg", 9: "abcfgd"}[n]
    w, t = h * 0.55, h * 0.12
    pos = {"a": (0, h / 2, True), "g": (0, 0, True), "d": (0, -h / 2, True),
           "f": (-w / 2, h / 4, False), "b": (w / 2, h / 4, False), "e": (-w / 2, -h / 4, False), "c": (w / 2, -h / 4, False)}
    for sgm in segs:
        dx, dz, horiz = pos[sgm]
        make_box(f"{prefix}_Seg_{sgm}", (x + dx, y, z + dz), (w, 0.004, t) if horiz else (t, 0.004, h / 2), col)


def build_aisles():
    for k, gx in enumerate(GONDOLA_XS):
        # the gondola's -1 face is its EAST face (the run is turned onto Y)
        # (pass 483) the outer six — Aisles 1-3 and 11-12, seen only across
        # the store — stocked as blocks: the widened floor had doubled the
        # primitives (1.2 M in its worst view, a 31 s load)
        stock_gondola(f"Aisle_{k}", (gx, (G_Y0 + G_Y1) / 2.0, 0.0), length=G_Y1 - G_Y0, levels=G_LEVELS,
                      plan=GONDOLA_PLANS[k], far=k in FAR_GONDOLAS, seed=k * 5, axis='Y', base_col=DARK, metal=STEEL, tag_col=PAPER, lean=True)
        # the end cap on the south end, faced to the action alley
        make_endcap(f"EndCap_{k}", (gx, G_Y0 - 0.42, 0.0), palette={"header": COL_ACCENT})
        # SHELF TALKERS (2026-10-07): the flags that stick out of the price
        # strips into the lane, read face-on by someone walking it — SALE
        # yellow, NEW red, Centro-value green — five a side, at eye level
        talkers = (((0.98, 0.86, 0.22, 1.0), (0.82, 0.16, 0.14, 1.0)), ((0.86, 0.20, 0.16, 1.0), (0.98, 0.98, 0.96, 1.0)),
                   ((0.96, 0.96, 0.92, 1.0), COL_ACCENT))
        for s_ in (-1, 1):
            for j in range(5):
                ty = G_Y0 + 1.1 + j * 1.75 + (0.45 if s_ > 0 else 0.0)
                lvl = G_LEVELS[2 + (j + k) % 2]
                fx = gx + s_ * 0.356                       # the price strip's face
                col, band = talkers[(j + k + (1 if s_ > 0 else 0)) % 3]
                make_box(f"Talker_{k}_{s_:+d}_{j}", (fx + s_ * 0.06, ty, lvl - 0.0625), (0.12, 0.004, 0.075), col)
                make_box(f"Talker_{k}_{s_:+d}_{j}_Band", (fx + s_ * 0.06, ty, lvl - 0.0125), (0.12, 0.004, 0.025), band)
    # a blade over every lane's mouth: the aisle number, a category strip
    for k, lx in enumerate(LANE_XS):
        n = 1 + k
        y = G_Y0 + 0.30
        make_box(f"Aisle_Blade_{n}", (lx, y, 3.30), (1.30, 0.05, 0.90), COL_ACCENT)
        for e in (-1, 1):
            make_cyl(f"Aisle_Blade_{n}_Wire_{e:+d}", (lx + e * 0.55, y, (3.75 + CEIL) / 2.0), 0.006, CEIL - 3.75, STEEL, segments=4)
        # two digits for 10-12: the tens on the reading side's left
        if n >= 10:
            _digit(f"Aisle_Blade_{n}_Digit_S", lx + 0.11, y - 0.027, 3.48, n % 10)
            _digit(f"Aisle_Blade_{n}_Digit_S_Tens", lx - 0.11, y - 0.027, 3.48, n // 10)
            _digit(f"Aisle_Blade_{n}_Digit_N", lx - 0.11, y + 0.027, 3.48, n % 10)
            _digit(f"Aisle_Blade_{n}_Digit_N_Tens", lx + 0.11, y + 0.027, 3.48, n // 10)
        else:
            _digit(f"Aisle_Blade_{n}_Digit_S", lx, y - 0.027, 3.48, n % 10)
            _digit(f"Aisle_Blade_{n}_Digit_N", lx, y + 0.027, 3.48, n % 10)
        for r in range(3):
            make_box(f"Aisle_Blade_{n}_Category_{r}", (lx, y - 0.027, 3.15 - r * 0.14), (1.10, 0.004, 0.08), PAPER)
    # the fluorescent strips over the lanes, hung on wires
    # (draft 7) named by the aisle they hang over ("The fluorescent over
    # Aisle Seven hums") — Fluorescent_Strip_A7 is Aisle Seven's
    strips = [(f"A{1 + k}", lx) for k, lx in enumerate(LANE_XS)] + [("W", GONDOLA_XS[0] - 1.3), ("E", GONDOLA_XS[-1] + 1.3)]
    for tag, lx in strips:
        make_box(f"Fluorescent_Strip_{tag}", (lx, (G_Y0 + G_Y1) / 2.0, STRIP_Z), (0.16, G_Y1 - G_Y0 - 0.4, 0.08), (0.94, 0.94, 0.90, 1.0))
        make_box(f"Fluorescent_Strip_{tag}_Lens", (lx, (G_Y0 + G_Y1) / 2.0, STRIP_Z - 0.045), (0.12, G_Y1 - G_Y0 - 0.5, 0.01), (0.99, 0.98, 0.92, 1.0))
        for e in (-1, 1):
            make_cyl(f"Fluorescent_Strip_{tag}_Wire_{e:+d}", (lx, (G_Y0 + G_Y1) / 2.0 + e * 3.8, (STRIP_Z + 0.04 + CEIL) / 2.0), 0.005,
                     CEIL - STRIP_Z - 0.04, STEEL, segments=4)
    for k, (x, y, ln) in enumerate(((-8.0, 3.2, 10.0), (6.6, 5.4, 9.0), (-6.0, 19.0, 14.0), (8.5, 18.6, 10.0), (-21.4, 13.5, 6.0),
                                    (3.4, 3.0, 6.0),     # over lanes 1–2 (2026-10-25: the five's insert sat in a dark pocket)
                                    # draft 7: the widened store's west produce, the east front, the deli side, the back west
                                    (-19.0, 3.2, 10.0), (15.0, 5.4, 6.0), (20.6, 12.0, 3.0), (-19.0, 19.0, 10.0))):
        make_box(f"Fluor_Run_{k}", (x, y, STRIP_Z), (ln, 0.16, 0.08), (0.94, 0.94, 0.90, 1.0))
        make_box(f"Fluor_Run_{k}_Lens", (x, y, STRIP_Z - 0.045), (ln - 0.1, 0.12, 0.01), (0.99, 0.98, 0.92, 1.0))
        for e in (-1, 1):
            make_cyl(f"Fluor_Run_{k}_Wire_{e:+d}", (x + e * (ln / 2.0 - 0.5), y, (STRIP_Z + 0.04 + CEIL) / 2.0), 0.005,
                     CEIL - STRIP_Z - 0.04, STEEL, segments=4)
    # THE PALLET in Aisle Seven, against the west gondola's face, the hand
    # truck parked behind it; the dented can leaking under 4F
    gx_w = GONDOLA_XS[6] + 0.35                  # Aisle Seven's west shelf face
    plx, ply = gx_w + 0.52, 11.60
    # (pass 455) it was one slab under one crate: nine "insert pallet" lines
    # framed a big box. A slatted pallet (_props.objects.make_pallet) and a
    # LOAD of cases — two tiers of six, taped and labelled, the top tier
    # "packed ... wrong" (ch10 n5): shifted off the lower one, "the centers
    # o[ff]" (ch16), one case turned. The clipboard stays on top (z 0.76).
    from _props.objects import make_pallet
    deck = make_pallet("Pallet", plx, ply, 0.0)
    kraft, kraft_dk, tape = (0.70, 0.57, 0.38, 1.0), (0.62, 0.49, 0.32, 1.0), (0.84, 0.78, 0.62, 1.0)
    ch = 0.300
    for tier, (ox, oy) in enumerate(((0.0, 0.0), (0.045, -0.06))):
        for cx_i in range(2):
            for cy_i in range(3):
                nm = f"Pallet_Load_Case_{tier}_{cx_i}_{cy_i}"
                bx = plx + ox - 0.225 + cx_i * 0.45
                by = ply + oy - 0.35 + cy_i * 0.35
                bz = deck + tier * (ch + 0.004) + ch / 2.0
                col = kraft if (tier + cx_i + cy_i) % 2 == 0 else kraft_dk
                make_box(nm, (bx, by, bz), (0.44, 0.34, ch), col)
                make_box(nm + "_Tape", (bx, by, bz + ch / 2.0 + 0.0015), (0.44, 0.05, 0.003), tape)
                if cx_i == 0:      # the aisle-side face: the red case label
                    make_box(nm + "_Label", (bx - 0.2215, by, bz + 0.02), (0.003, 0.20, 0.12), (0.80, 0.20, 0.16, 1.0))
    hx, hy = gx_w + 0.40, ply - 1.10
    make_rot_box("HandTruck_Frame", (hx, hy, 0.60), (0.40, 0.08, 1.20), (0.62, 0.28, 0.24, 1.0), roll=0.0)
    make_box("HandTruck_Toe", (hx, hy + 0.04, 0.04), (0.44, 0.30, 0.03), STEEL)
    for wi3, wx3 in enumerate((hx - 0.22, hx + 0.22)):
        make_lathe(f"HandTruck_Wheel_{wi3}", (wx3, hy - 0.05, 0.0), [(0.0, 0.0), (0.12, 0.0), (0.12, 0.05), (0.0, 0.05)],
                   P.METAL_BLACK, segments=10)
    top = 0.755     # the top tier's tape (pass 455: the load is cases now)
    make_box("Manager_Clipboard", (plx, ply - 0.15, top + 0.006), (0.240, 0.320, 0.012), (0.55, 0.42, 0.28, 1.0))
    make_box("Clipboard_Sheet", (plx, ply - 0.14, top + 0.0135), (0.210, 0.280, 0.002), (0.94, 0.93, 0.88, 1.0))
    make_box("Clipboard_Clip", (plx, ply - 0.295, top + 0.022), (0.060, 0.030, 0.020), STEEL)
    make_cyl("Manager_Pen", (plx + 0.06, ply - 0.08, top + 0.0195), 0.005, 0.130, (0.24, 0.28, 0.52, 1.0), axis='Y', segments=6)
    make_smartphone("Aisle_Phone", plx + 0.25, ply + 0.20, (top + 0.0055) - 0.0055, state="lock", along="Y", w=0.070, l=0.140)   # (pass 456) a phone, not a dark slab
    from _props.objects import make_scanner_gun
    make_scanner_gun("Chain_Scanner", plx - 0.20, ply + 0.30, top, yaw=3.14159)   # (pass 456) a scanner gun: it was a black block
    make_cyl("Dented_Can", (GONDOLA_XS[7] - 0.55, 9.40, 0.055), 0.05, 0.11, (0.84, 0.80, 0.70, 1.0), axis='X', segments=10)
    make_cyl("Can_Puddle", (GONDOLA_XS[7] - 0.62, 9.38, 0.006), 0.09, 0.005, (0.72, 0.68, 0.56, 1.0), segments=10)
    make_box("Wear_Lane_Seven", (AISLE_7_X, (G_Y0 + G_Y1) / 2.0, 0.0018), (0.70, G_Y1 - G_Y0, 0.002), (0.72, 0.71, 0.66, 1.0))


def _meat_tray(tag, tx, ty, z0, kind, k):
    """One steel tray (0.46 x 0.60) and its cut, a price tag on a pick at
    the tray's front. z0 = the case bed's top."""
    make_box(tag, (tx, ty, z0 + 0.01), (0.46, 0.60, 0.02), (0.74, 0.76, 0.78, 1.0))
    top = z0 + 0.02
    red, red_dk, fat = (0.70, 0.18, 0.16, 1.0), (0.56, 0.14, 0.12, 1.0), (0.94, 0.88, 0.80, 1.0)
    if kind == "steaks":
        for i in range(3):
            y = ty - 0.18 + i * 0.18
            make_chamfer_box(f"{tag}_Steak_{i}_Fat", (tx, y, top + 0.010), (0.30, 0.15, 0.020), fat, chamfer=0.008)
            make_chamfer_box(f"{tag}_Steak_{i}", (tx - 0.01, y, top + 0.026), (0.27, 0.13, 0.012), red if i % 2 else red_dk, chamfer=0.005)
    elif kind == "ground":
        for i in range(2):
            make_blob(f"{tag}_Ground_{i}", (tx, ty - 0.13 + i * 0.27, top + 0.03), 0.12, (0.78, 0.30, 0.30, 1.0),
                      noise=0.30, seed=40 + k + i, squash=0.30)
    elif kind == "chops":
        for i in range(4):
            y = ty - 0.21 + i * 0.14
            make_chamfer_box(f"{tag}_Chop_{i}", (tx + 0.02, y, top + 0.012), (0.24, 0.11, 0.024), (0.86, 0.56, 0.52, 1.0), chamfer=0.006)
            make_box(f"{tag}_Chop_{i}_Bone", (tx - 0.12, y, top + 0.014), (0.06, 0.03, 0.028), fat)
    elif kind == "chicken":
        for i in range(6):
            make_blob(f"{tag}_Chicken_{i}", (tx - 0.10 + (i % 2) * 0.20, ty - 0.18 + (i // 2) * 0.18, top + 0.03), 0.07,
                      (0.94, 0.80, 0.70, 1.0), noise=0.25, seed=60 + k + i, squash=0.50)
    elif kind == "links":
        for i in range(7):
            y = ty - 0.24 + i * 0.08
            for j in range(2):
                make_cyl(f"{tag}_Link_{i}_{j}", (tx - 0.09 + j * 0.18, y, top + 0.024), 0.024, 0.16,
                         (0.66, 0.36, 0.28, 1.0), axis='X', segments=8)
    elif kind == "roast":
        make_blob(f"{tag}_Roast", (tx, ty, top + 0.07), 0.14, red_dk, noise=0.18, seed=80 + k, squash=0.65)
        for i in range(3):
            make_box(f"{tag}_Roast_Twine_{i}", (tx - 0.08 + i * 0.08, ty, top + 0.07), (0.008, 0.26, 0.15), fat)
    # the price tag on its pick, at the tray's front
    make_cyl(f"{tag}_Tag_Pick", (tx + 0.15, ty - 0.27, top + 0.04), 0.003, 0.08, (0.92, 0.92, 0.90, 1.0), segments=4)
    make_box(f"{tag}_Tag", (tx + 0.15, ty - 0.275, top + 0.085), (0.08, 0.004, 0.05), (0.98, 0.98, 0.96, 1.0))
    make_box(f"{tag}_Tag_Price", (tx + 0.15, ty - 0.278, top + 0.08), (0.05, 0.002, 0.015), (0.80, 0.16, 0.14, 1.0))


# ── the back: dairy, receiving, meat ──────────────────────────────
def build_back():
    # the DAIRY case holds dairy (2026-10-07: it held beer six-packs and soda
    # cans) — gallons low, half-gallons, eggs and butter, yogurt and cheese
    make_cooler_row("Cooler", COOLER_WALL_Y, DAIRY_DOORS, cz=1.25, shelves=5, stock="dairy")
    # (2026-12-26: "Fix the signs") the department boards are as tall as the design on
    # their pictures: at 0.60 m the game cut the tops and feet off the letters
    make_box("Dairy_Sign", (DAIRY_DOORS[5], YN - 0.03, 3.30), (4.0, 0.06, 1.05), COL_ACCENT)
    make_box("Dairy_Sign_Letters", (DAIRY_DOORS[5], YN - 0.065, 3.30), (3.4, 0.01, 0.30), PAPER)
    # the propped door, its crate, Russell's thermometer on its inner face
    dx = DAIRY_DOORS[PROPPED]
    # hinged at the frame's west edge, swung 45 degrees into the aisle; the
    # crate at its free edge holds it there
    hx, hy = dx - 0.62, COOLER_WALL_Y + 0.04
    lx, ly = hx + 0.60 * 0.7071, hy - 0.60 * 0.7071
    make_rot_box("Cooler_Door_Leaf", (lx, ly, 1.25), (0.05, 1.20, 2.04), (0.82, 0.84, 0.86, 1.0), yaw=0.7854)
    make_box("Cooler_Door_Handle", (hx + 1.05 * 0.7071 - 0.03, hy - 1.05 * 0.7071 - 0.03, 1.25), (0.03, 0.03, 0.30), STEEL)
    make_box("Cooler_Door_Milk_Crate_Prop", (hx + 1.20 * 0.7071 + 0.10, hy - 1.20 * 0.7071 - 0.08, 0.14), (0.32, 0.32, 0.28),
             (0.30, 0.44, 0.62, 1.0))
    # (draft 7) Russell's thermometer is the PRODUCE cooler's ("The temperature
    # in the produce cooler is thirty-six degrees ... the thermometer Russell
    # mounted inside the cooler door", ch18): build_produce_cooler_2026_11
    make_lathe("Floor_Drain", (dx - 0.3, COOLER_WALL_Y - 1.20, 0.0), [(0.0, 0.0), (0.08, 0.0), (0.09, 0.006), (0.0, 0.008)],
               (0.36, 0.36, 0.38, 1.0), segments=12)
    # RECEIVING: the double flap doors, the sign, the bale beside them
    for sgn, nm in ((-1, "W"), (1, "E")):
        make_box(f"Receiving_Door_{nm}", (5.0 + sgn * 0.45, Y1, 1.15), (0.88, 0.04, 2.30), (0.20, 0.20, 0.22, 1.0))
        make_box(f"Receiving_Door_{nm}_Window", (5.0 + sgn * 0.45, Y1 - 0.025, 1.65), (0.30, 0.006, 0.40), (0.52, 0.60, 0.64, 1.0))
        make_box(f"Receiving_Door_{nm}_Kick", (5.0 + sgn * 0.45, Y1 - 0.025, 0.25), (0.80, 0.006, 0.40), STEEL)
    make_box("Receiving_Sign", (5.0, YN - 0.01, 2.70), (1.40, 0.02, 0.26), (0.94, 0.94, 0.90, 1.0))
    make_box("Receiving_Sign_Letters", (5.0, YN - 0.022, 2.70), (1.10, 0.004, 0.12), (0.80, 0.16, 0.14, 1.0))
    make_chamfer_box("Card_Bale", (3.30, YN - 0.34, 0.70), (0.90, 0.64, 1.40), (0.44, 0.48, 0.52, 1.0))
    make_box("Card_Bale_Lid", (3.30, YN - 0.34, 1.42), (0.86, 0.60, 0.05), STEEL)
    make_box("Card_Bale_Stack", (3.30, YN - 0.36, 0.90), (0.70, 0.50, 0.30), (0.66, 0.54, 0.36, 1.0))
    # (pass 467) "the cardboard bale at receiving": the baler was a plain
    # grey block (a wall in the close-up) with its cardboard hidden inside
    # it. Its chute, its door and handle, the control box, a warning label —
    # and THE BALE, strapped, on the floor beside it.
    by_ = YN - 0.34 - 0.32
    make_box("Card_Bale_Chute", (3.30, by_ - 0.006, 1.14), (0.70, 0.012, 0.26), (0.10, 0.10, 0.11, 1.0))
    make_box("Card_Bale_Chute_Cardboard", (3.30, by_ - 0.014, 1.08), (0.56, 0.010, 0.12), (0.70, 0.56, 0.36, 1.0))
    make_box("Card_Bale_Door", (3.30, by_ - 0.006, 0.50), (0.76, 0.012, 0.72), STEEL)
    make_box("Card_Bale_Door_Handle", (3.30, by_ - 0.024, 0.78), (0.32, 0.024, 0.034), (0.12, 0.12, 0.13, 1.0))
    make_box("Card_Bale_Control", (3.62, by_ - 0.020, 1.32), (0.13, 0.040, 0.10), (0.88, 0.74, 0.20, 1.0))
    make_box("Card_Bale_Control_Go", (3.59, by_ - 0.044, 1.32), (0.030, 0.010, 0.030), (0.20, 0.70, 0.30, 1.0))
    make_box("Card_Bale_Control_Stop", (3.65, by_ - 0.044, 1.32), (0.030, 0.010, 0.030), (0.84, 0.18, 0.16, 1.0))
    make_box("Card_Bale_Label", (2.98, by_ - 0.006, 1.32), (0.16, 0.012, 0.10), (0.94, 0.80, 0.16, 1.0))
    card = (0.66, 0.52, 0.32, 1.0)
    bx_, bby = 3.30, YN - 1.40      # on the floor in front of the baler door, where it drops (the dairy case stands to the west)
    make_box("Card_Bale_Bundle", (bx_, bby, 0.39), (0.80, 0.60, 0.76), card)
    for k in range(7):
        make_box(f"Card_Bale_Bundle_Layer_{k}", (bx_, bby - 0.305, 0.08 + k * 0.105), (0.80, 0.010, 0.012), (0.44, 0.34, 0.22, 1.0))
    for k, ox in enumerate((-0.22, 0.22)):
        make_box(f"Card_Bale_Bundle_Strap_{k}", (bx_ + ox, bby - 0.312, 0.39), (0.030, 0.010, 0.76), (0.14, 0.14, 0.15, 1.0))
        make_box(f"Card_Bale_Bundle_Strap_Top_{k}", (bx_ + ox, bby, 0.775), (0.030, 0.60, 0.010), (0.14, 0.14, 0.15, 1.0))
    # THE MEAT COUNTER: the service case along the north wall's east run
    mx0, mx1, my = 6.6, 13.2, 20.00
    make_chamfer_box("Meat_Case_Body", ((mx0 + mx1) / 2.0, my, 0.55), (mx1 - mx0, 1.10, 1.10), (0.86, 0.86, 0.84, 1.0))
    for e in range(5):
        make_box(f"Meat_Case_Glass_Post_{e}", (mx0 + 0.1 + e * (mx1 - mx0 - 0.2) / 4.0, my - 0.53, 1.36), (0.04, 0.04, 0.52), STEEL)
    make_box("Meat_Case_Glass_Rail", ((mx0 + mx1) / 2.0, my - 0.53, 1.635), (mx1 - mx0 - 0.1, 0.04, 0.03), STEEL)
    for gi, (gx, gw) in enumerate(((-2.5, 0.03), (-2.4, 0.012), (1.0, 0.02), (2.9, 0.03))):
        make_box(f"Meat_Case_Glint_{gi}", ((mx0 + mx1) / 2.0 + gx, my - 0.53, 1.36), (gw, 0.004, 0.52), (0.86, 0.90, 0.92, 1.0))
    # the case's white bed, and on it twelve steel trays of CUTS (2026-10-07:
    # they were twelve flat red slabs) — a tray reads by what is on it
    make_box("Meat_Case_Bed", ((mx0 + mx1) / 2.0, my, 1.105), (mx1 - mx0 - 0.08, 0.86, 0.01), (0.94, 0.94, 0.92, 1.0))
    kinds = ("steaks", "ground", "chops", "chicken", "links", "roast")
    for mi in range(12):
        tx = mx0 + 0.40 + mi * 0.53
        _meat_tray(f"Meat_Tray_{mi}", tx, my, 1.11, kinds[mi % len(kinds)], mi)
        if mi < 11:   # the parsley line between trays
            make_box(f"Meat_Parsley_{mi}", (tx + 0.265, my, 1.125), (0.05, 0.58, 0.03), (0.28, 0.52, 0.22, 1.0))
    make_box("Meat_Back_Counter", ((mx0 + mx1) / 2.0, YN - 0.30, 0.46), (mx1 - mx0, 0.55, 0.92), (0.72, 0.74, 0.76, 1.0))
    make_box("Meat_Sign", ((mx0 + mx1) / 2.0, YN - 0.03, 3.20), (3.8, 0.06, 1.04), (0.62, 0.18, 0.16, 1.0))
    make_box("Meat_Sign_Letters", ((mx0 + mx1) / 2.0, YN - 0.065, 3.20), (2.2, 0.01, 0.30), PAPER)
    make_wall_clock("Clock", (-2.0, YN, 3.10), frozen_hour=3, frozen_min=14, facing='-Y')


# ── the east side: deli, bakery, frozen ───────────────────────────
def build_east():
    # THE DELI: a service case faced west, the slicer counter behind it
    dx, dy0, dy1 = XE - 1.95, 7.6, 11.6       # draft 7: the east wall moved 7.8 m east
    make_chamfer_box("Deli_Case_Body", (dx, (dy0 + dy1) / 2.0, 0.55), (0.95, dy1 - dy0, 1.10), (0.86, 0.86, 0.84, 1.0))
    make_box("Deli_Case_Glass", (dx - 0.45, (dy0 + dy1) / 2.0, 1.30), (0.04, dy1 - dy0 - 0.1, 0.50), (0.55, 0.62, 0.66, 0.4))
    for k in range(8):
        make_box(f"Deli_Case_Tray_{k}", (dx, dy0 + 0.30 + k * 0.50, 1.13), (0.60, 0.42, 0.06),
                 ((0.90, 0.72, 0.62, 1.0), (0.94, 0.86, 0.56, 1.0), (0.72, 0.36, 0.30, 1.0))[k % 3])
    make_box("Deli_Back_Counter", (XE - 0.32, (dy0 + dy1) / 2.0, 0.46), (0.60, dy1 - dy0, 0.92), (0.72, 0.74, 0.76, 1.0))
    make_box("Deli_Slicer", (XE - 0.32, dy0 + 1.0, 1.05), (0.40, 0.50, 0.26), STEEL)
    make_cyl("Deli_Slicer_Blade", (XE - 0.48, dy0 + 1.0, 1.10), 0.15, 0.02, (0.84, 0.86, 0.88, 1.0), axis='X', segments=14)
    make_box("Deli_Scale", (XE - 0.32, dy0 + 2.4, 0.97), (0.34, 0.30, 0.10), (0.88, 0.88, 0.86, 1.0))
    make_box("Deli_Sign", (XE - 0.03, (dy0 + dy1) / 2.0, 3.20), (0.06, 3.4, 1.05), (0.80, 0.52, 0.20, 1.0))
    make_box("Deli_Sign_Letters", (XE - 0.065, (dy0 + dy1) / 2.0, 3.20), (0.01, 2.0, 0.30), PAPER)
    # the bakery: a pastry case, the bread racks and the coffee pots
    by0, by1 = 12.6, 15.0
    top_z = make_counter("Bakery_Counter", (XE - 1.9, (by0 + by1) / 2.0, 0.0), length=by1 - by0, depth=0.90, height=0.95,
                         palette={"formica": (0.74, 0.62, 0.42, 1.0), "top": (0.32, 0.22, 0.14, 1.0), "kick": (0.32, 0.22, 0.14, 1.0)})
    make_donut_display("Bakery_Donuts", (XE - 1.95, by0 + 0.80, top_z), tiers=3)
    make_coffee_pots("Bakery_Coffee", (XE - 1.95, by1 - 0.70, top_z), pots=3)
    make_box("Bakery_Sign", (XE - 0.03, (by0 + by1) / 2.0, 3.20), (0.06, 2.6, 0.60), (0.86, 0.62, 0.30, 1.0))
    # THE FROZEN BANK: glass doors along the east wall's north run, faced west
    fy0, fy1 = 16.0, 19.0
    make_chamfer_box("Frozen_Bank", (XE - 0.30, (fy0 + fy1) / 2.0, 1.10), (0.60, fy1 - fy0, 2.20), (0.80, 0.84, 0.88, 1.0))
    n = int((fy1 - fy0) / 0.75)
    for fi in range(n):
        fy = fy0 + 0.40 + fi * 0.75
        make_box(f"Frozen_Door_{fi}", (XE - 0.615, fy, 1.15), (0.03, 0.70, 1.80), (0.55, 0.62, 0.66, 0.4))
        make_box(f"Frozen_Door_{fi}_Handle", (XE - 0.645, fy + 0.28, 1.15), (0.03, 0.03, 0.40), STEEL)
        for r in range(4):
            make_box(f"Frozen_Door_{fi}_Boxes_{r}", (XE - 0.50, fy, 0.50 + r * 0.42), (0.18, 0.62, 0.22),
                     ((0.18, 0.30, 0.62, 1.0), (0.80, 0.18, 0.14, 1.0), (0.94, 0.74, 0.16, 1.0))[(fi + r) % 3])
    make_box("Frozen_Sign", (XE - 0.03, (fy0 + fy1) / 2.0, 3.20), (0.06, 3.0, 0.60), (0.24, 0.42, 0.70, 1.0))
    # the bread racks along the west wall's north run
    stock_gondola("Bread_Rack", (XW + 0.36, 16.5, 0.0), length=7.0, levels=G_LEVELS[:4], plan="bread", sides=(-1,),
                  axis='Y', seed=2, base_col=DARK, metal=STEEL, tag_col=PAPER, end_panels=True, lean=True)
    make_box("Bread_Sign", (XW + 0.03, 16.5, 3.20), (0.06, 3.0, 0.84), (0.80, 0.56, 0.30, 1.0))
    make_box("Produce_Sign", (-20.4, 6.5, 3.285), (4.0, 0.06, 0.93), COL_ACCENT)
    for e in (-1, 1):
        make_cyl(f"Produce_Sign_Wire_{e:+d}", (-20.4 + e * 1.8, 6.5, (3.75 + CEIL) / 2.0), 0.006, CEIL - 3.75, STEEL, segments=4)
    make_box("Produce_Sign_Letters", (-20.4, 6.465, 3.285), (2.6, 0.01, 0.34), PAPER)
    # the staff calendar on the east wall's face, faced into the store (-X)
    make_box("Calendar_Body", (XE - 0.003, 5.4, 1.70), (0.005, 0.35, 0.62), (0.78, 0.62, 0.46, 1.0))
    make_box("Calendar_Grid", (XE - 0.006, 5.4, 1.55), (0.001, 0.32, 0.26), PAPER)


# ── outside the glass ──────────────────────────────────────────────
def build_lot():
    from _props.detail import make_far_bands
    from _props.vehicles import make_car
    make_box("Lot_Asphalt", (XC, -9.0, -0.06), (80.0, 17.0, 0.10), (0.26, 0.26, 0.27, 1.0))
    make_box("Lot_Walk", (XC, -1.2, -0.03), (X1 - X0 + 4.0, 2.2, 0.06), (0.62, 0.60, 0.56, 1.0))
    make_box("Lot_Curb", (XC, -2.35, -0.05), (X1 - X0 + 4.0, 0.12, 0.14), (0.55, 0.53, 0.50, 1.0))
    # (pass 798) THE STALLS ARE 3.0 m (the user: "Parking spaces too tight"):
    # they were 2.7 m on centre, so neighbours stood 0.9 m apart, door to door.
    # Ten feet a stall, centred on Diego's (x -1.35, west of the walk's door);
    # every car sits in the middle of its own.
    STALL = 3.0
    def stall(k):
        return -1.35 + k * STALL
    for si in range(18):
        make_box(f"Lot_Stripe_{si}", (stall(-8) - STALL / 2.0 + si * STALL, -5.6, -0.008), (0.10, 5.0, 0.006), (0.86, 0.84, 0.72, 1.0))
    make_car("Lot_Car", stall(-2), -5.8, 4.5, (0.60, 0.60, 0.62, 1.0), along="Y", z0=-0.01, background=True)
    make_car("Lot_Car_2", stall(4), -5.6, 4.6, (0.30, 0.32, 0.40, 1.0), along="Y", z0=-0.01, background=True)
    # (pass 549) DIEGO'S TRUCK — "his truck, his red pickup" (vol6 ch9); "He
    # goes to his truck. He gets the paper towels — the half-roll he keeps in
    # the cab" (ch16 n98); "The Altima is in the team's parking row, three
    # spots over from Diego's truck". In the stall west of the walk's door.
    # (named without "diego": the closeup diego frame reads the cue word in part names)
    # (pass 561) BT'S ALTIMA — "The Altima is a 2017, beige" (vol6 ch18);
    # "The Altima is in the team's parking row, three spots over from Diego's
    # truck" — three stalls west of the pickup. Named without "bt" (the
    # closeup bt frame reads cue words in part names).
    make_car("Beige_Altima", stall(-3), -5.8, 4.85, (0.72, 0.64, 0.52, 1.0), along="Y", z0=-0.01)   # (pass 602) vehicle_cab.BEIGE: BT's Altima in one beige
    make_car("Red_Pickup_Truck", stall(0), -5.8, 5.3, (0.62, 0.14, 0.12, 1.0), pickup=True, along="Y", z0=-0.01)
    # (pass 797) THE NIGHT-TEAM ROW at 7:06 (vol6 ch10 n253): "his truck is the
    # second-to-last vehicle in the night-team row. Doug's pickup is on his
    # left. Marisol's minivan is on his right. Russell's Chevy is at the end."
    # Facing the row from the lane: Doug's pickup the stall west, Marisol's
    # minivan the stall east (the row's last), Russell's Chevy at the other end
    # past the Altima. Only in ch10's view, centro_lot_seven (NIGHT_TEAM_GROUPS):
    # ch16's eight o'clock lot keeps the empty stall its reverse frame stands in.
    # (Named without the owners — the closeup frames read cue words in part
    # names — but for Doug's: "Doug is at his pickup" is what `closeup doug`
    # frames in this view, so the pickup carries his name and is its subject.)
    make_car("Dougs_Pickup_Truck", stall(-1), -5.8, 5.4, (0.70, 0.66, 0.56, 1.0), pickup=True, along="Y", z0=-0.01)
    make_car("Silver_Minivan", stall(1), -5.7, 5.1, (0.58, 0.61, 0.66, 1.0), wagon=True, along="Y", z0=-0.01)
    make_car("Green_Chevy_Sedan", stall(-4), -5.8, 4.8, (0.20, 0.30, 0.25, 1.0), along="Y", z0=-0.01)
    for ci, cx2 in enumerate((stall(2) - 1.1, stall(2) + 1.1)):   # the cart corral fills a stall
        make_tube(f"Corral_Rail_{ci}", [(cx2, -4.0, 0.02), (cx2, -4.0, 0.95), (cx2, -7.0, 0.95), (cx2, -7.0, 0.02)], 0.02, STEEL, segments=6)
    make_box("Corral_Sign", (stall(2), -7.05, 1.12), (2.24, 0.04, 0.30), COL_ACCENT)
    for k, lx in enumerate((-18.0, 14.0)):
        make_lathe(f"Lot_Lamp_Post_{k}", (lx, -9.0, 0.0), [(0.16, 0.0), (0.10, 0.10), (0.07, 7.8), (0.08, 8.0), (0.0, 8.0)],
                   (0.30, 0.30, 0.32, 1.0), segments=8)
        make_box(f"Lot_Lamp_Head_{k}", (lx, -9.0, 8.05), (0.70, 0.30, 0.16), (0.30, 0.30, 0.32, 1.0))
    make_far_bands("Far", (0.46, 0.44, 0.42, 1.0), [(22.0, 46.0, 5.0, 0.85), (32.0, 52.0, 7.0, 0.7)], sides="S", cy=0.0, profile="roofline")


# ── the manager's office over the front (2026-10-07) ─────────────
OF_X0, OF_Y1, OF_Z = XE - 3.5, 2.30, 3.00    # office west edge, front face, floor top (draft 7: relative to the moved east wall)
HATCH_X1, HATCH_Y1 = XE - 1.0, 1.00          # the stair's hole in the slab


def build_office():
    """THE MANAGER'S OFFICE — "she covers ... the manager's office and the
    break room" — a mezzanine over the front's south-east corner, above
    the service desk: a slab on a column, its front wall cut for a window
    over the sales floor (the blinds half down, a lamp lit behind), and a
    steel ship's stair under the slab along the south wall, clear of the
    storefront glass and the desk's clerk side."""
    slab = (0.52, 0.53, 0.54, 1.0)
    office_wall = (0.84, 0.83, 0.78, 1.0)
    # the slab, with the hatch over the stair's top
    make_box("Office_Slab_N", ((OF_X0 + XE) / 2.0, (HATCH_Y1 + OF_Y1) / 2.0, OF_Z - 0.075), (XE - OF_X0, OF_Y1 - HATCH_Y1, 0.15), slab)
    make_box("Office_Slab_SE", ((HATCH_X1 + XE) / 2.0, (YS + HATCH_Y1) / 2.0, OF_Z - 0.075), (XE - HATCH_X1, HATCH_Y1 - YS, 0.15), slab)
    make_box("Office_Slab_Fascia", ((OF_X0 + XE) / 2.0, OF_Y1 + 0.02, OF_Z - 0.20), (XE - OF_X0, 0.04, 0.40), COL_ACCENT)
    make_box("Office_Column", (OF_X0 + 0.10, OF_Y1 - 0.10, (OF_Z - 0.15) / 2.0), (0.14, 0.14, OF_Z - 0.15), STEEL)
    make_box("Office_Column_Foot", (OF_X0 + 0.10, OF_Y1 - 0.10, 0.01), (0.24, 0.24, 0.02), STEEL)
    # the front wall: piers, the spandrel and the lintel round the window
    wx0, wx1, wz0, wz1 = OF_X0 + 0.50, XE - 0.50, OF_Z + 0.55, OF_Z + 1.75
    wy = OF_Y1 - 0.06
    for nm, a, b, z0, z1 in (("Pier_W", OF_X0, wx0, OF_Z, CEIL), ("Pier_E", wx1, XE, OF_Z, CEIL),
                             ("Spandrel", wx0, wx1, OF_Z, wz0), ("Lintel", wx0, wx1, wz1, CEIL)):
        make_box(f"Office_Wall_{nm}", ((a + b) / 2.0, wy, (z0 + z1) / 2.0), (b - a, 0.12, z1 - z0), office_wall)
    make_box("Office_Wall_W", (OF_X0 + 0.06, (YS + OF_Y1 - 0.12) / 2.0, (OF_Z + CEIL) / 2.0), (0.12, OF_Y1 - 0.12 - YS, CEIL - OF_Z), office_wall)
    # the window: a frame ring, the glass, the blinds half down
    make_frame_ring("Office_Window_Frame", ((wx0 + wx1) / 2.0, wy, (wz0 + wz1) / 2.0), (wx1 - wx0, 0.12, wz1 - wz0), STEEL, bar=0.05)
    make_box("Office_Window_Glass", ((wx0 + wx1) / 2.0, wy, (wz0 + wz1) / 2.0), (wx1 - wx0 - 0.10, 0.01, wz1 - wz0 - 0.10), (0.72, 0.80, 0.84, 0.25))
    make_box("Office_Blind_Head", ((wx0 + wx1) / 2.0, wy - 0.09, wz1 - 0.08), (wx1 - wx0 - 0.10, 0.06, 0.06), (0.90, 0.90, 0.86, 1.0))
    for k in range(9):
        make_box(f"Office_Blind_Slat_{k}", ((wx0 + wx1) / 2.0, wy - 0.09, wz1 - 0.14 - k * 0.055), (wx1 - wx0 - 0.12, 0.05, 0.008),
                 (0.92, 0.92, 0.88, 1.0))
    for e in (-1, 1):
        make_box(f"Office_Blind_Cord_{e:+d}", ((wx0 + wx1) / 2.0 + e * 0.9, wy - 0.09, wz1 - 0.36), (0.006, 0.006, 0.50), (0.92, 0.92, 0.88, 1.0))
    # inside: the desk, its chair, the monitor, the lamp, a file cabinet,
    # the corkboard of schedules on the back wall
    dx, dy = XE - 1.7, 0.95
    make_box("Office_Desk", (dx, dy, OF_Z + 0.375), (1.60, 0.70, 0.75), (0.46, 0.36, 0.26, 1.0))
    make_box("Office_Monitor", (dx - 0.30, dy - 0.15, OF_Z + 0.75 + 0.20), (0.50, 0.04, 0.32), (0.14, 0.14, 0.16, 1.0))
    make_box("Office_Monitor_Stand", (dx - 0.30, dy - 0.10, OF_Z + 0.75 + 0.03), (0.16, 0.12, 0.06), (0.14, 0.14, 0.16, 1.0))
    make_box("Office_Monitor_Screen", (dx - 0.30, dy - 0.172, OF_Z + 0.75 + 0.20), (0.46, 0.004, 0.28), (0.40, 0.56, 0.64, 1.0))
    make_cyl("Office_Lamp_Base", (dx + 0.55, dy + 0.10, OF_Z + 0.76), 0.07, 0.02, (0.20, 0.20, 0.22, 1.0), segments=8)
    make_cyl("Office_Lamp_Post", (dx + 0.55, dy + 0.10, OF_Z + 0.97), 0.012, 0.40, (0.20, 0.20, 0.22, 1.0), segments=6)
    make_cyl("Office_Lamp_Shade", (dx + 0.55, dy + 0.10, OF_Z + 1.20), 0.12, 0.12, (0.96, 0.86, 0.60, 1.0), segments=10)
    make_box("Office_Chair_Seat", (dx, dy + 0.62, OF_Z + 0.46), (0.48, 0.46, 0.08), (0.18, 0.18, 0.20, 1.0))
    make_box("Office_Chair_Base", (dx, dy + 0.62, OF_Z + 0.21), (0.08, 0.08, 0.42), (0.18, 0.18, 0.20, 1.0))
    make_box("Office_Chair_Back", (dx, dy + 0.86, OF_Z + 0.78), (0.46, 0.06, 0.56), (0.18, 0.18, 0.20, 1.0))
    make_box("Office_File_Cabinet", (XE - 0.28, 1.70, OF_Z + 0.66), (0.46, 0.60, 1.32), (0.56, 0.58, 0.58, 1.0))
    make_box("Office_Corkboard", ((dx + XE) / 2.0 - 0.2, YS + 0.015, OF_Z + 1.45), (1.20, 0.03, 0.80), (0.64, 0.48, 0.32, 1.0))
    for k in range(5):
        make_box(f"Office_Corkboard_Sheet_{k}", ((dx + XE) / 2.0 - 0.65 + k * 0.22, YS + 0.032, OF_Z + 1.45 + (0.12 if k % 2 else -0.10)),
                 (0.18, 0.004, 0.24), PAPER)
    # the hatch's guard rail on the office floor (open at the stair's head)
    for k, x in enumerate((XE - 2.6, XE - 1.8, HATCH_X1 - 0.03)):
        make_box(f"Office_Rail_Post_{k}", (x, HATCH_Y1 + 0.03, OF_Z + 0.50), (0.04, 0.04, 1.00), STEEL)
    rx0 = XE - 2.62
    make_box("Office_Rail_Top", ((rx0 + HATCH_X1) / 2.0, HATCH_Y1 + 0.03, OF_Z + 1.00), (HATCH_X1 - rx0, 0.05, 0.04), STEEL)
    make_box("Office_Rail_Mid", ((rx0 + HATCH_X1) / 2.0, HATCH_Y1 + 0.03, OF_Z + 0.50), (HATCH_X1 - rx0, 0.03, 0.03), STEEL)
    make_box("Office_Rail_E", (HATCH_X1 + 0.03, (YS + HATCH_Y1) / 2.0, OF_Z + 0.50), (0.04, HATCH_Y1 - YS, 1.00), STEEL)
    # the ship's stair: solid steps rising west along the south wall
    n = 17
    sx0, sx1 = XE - 0.2, XE - 3.28           # the first riser's face, the top step's far edge
    run = (sx0 - sx1) / n
    for i in range(n):
        h = OF_Z * (i + 1) / n
        x = sx0 - run * (i + 0.5)
        make_box(f"Office_Stair_Step_{i}", (x, (YS + HATCH_Y1 - 0.10) / 2.0, h / 2.0), (run, HATCH_Y1 - 0.10 - YS, h), (0.40, 0.41, 0.42, 1.0))
        make_box(f"Office_Stair_Nosing_{i}", (x + run / 2.0 - 0.015, (YS + HATCH_Y1 - 0.10) / 2.0, h - 0.005), (0.03, HATCH_Y1 - 0.10 - YS, 0.01),
                 (0.86, 0.74, 0.20, 1.0))
    ry = HATCH_Y1 - 0.10 - 0.02
    for k in range(3):                       # posts off the 1st, 9th and 16th steps
        i = (0, 8, 15)[k]
        x = sx0 - run * (i + 0.5)
        make_box(f"Office_Stair_Post_{k}", (x, ry, OF_Z * (i + 1) / n + 0.45), (0.04, 0.04, 0.90), STEEL)
    make_tube("Office_Stair_Rail", [(sx0 - run * 0.5, ry, OF_Z * 1 / n + 0.90), (sx0 - run * 15.5, ry, OF_Z * 16 / n + 0.90)], 0.02, STEEL)
    make_box("Office_Door_Sign", (XE - 0.70, wy + 0.065, OF_Z + 2.05), (0.60, 0.006, 0.18), PAPER)


# ── the produce cooler (draft 7) ──────────────────────────────────
def build_produce_cooler_2026_11():
    """THE PRODUCE COOLER. "The temperature in the produce cooler is
    thirty-six degrees. Diego knows this because the thermometer Russell
    mounted inside the cooler door — sometime in the past nine years —
    has been at thirty-six" (ch18); "He pulls the next case of romaine";
    "Russell ... has gone to the back to get the second box from the
    cooler". A walk-in behind the produce side: its insulated door standing
    open into the store, the strip curtain in the opening, the cases of
    greens on wire racks inside under its own light — and the dial on the
    door's inside face, on thirty-six. (The thermometer had been built on the
    dairy case's propped door.)"""
    panel, steel_lt = (0.88, 0.89, 0.88, 1.0), (0.74, 0.76, 0.78, 1.0)
    x0, x1, y0, y1, zt = PC_X - 2.0, PC_X + 2.0, Y1 + 0.10, Y1 + 3.60, 3.00
    # the box behind the wall: floor, walls, ceiling
    make_box("PC_Floor", ((x0 + x1) / 2.0, (y0 + y1) / 2.0, 0.01), (x1 - x0, y1 - y0, 0.02), (0.62, 0.63, 0.62, 1.0))
    make_box("PC_Wall_N", ((x0 + x1) / 2.0, y1 + 0.05, zt / 2.0), (x1 - x0 + 0.2, 0.10, zt), panel)
    for tag, xx in (("W", x0 - 0.05), ("E", x1 + 0.05)):
        make_box(f"PC_Wall_{tag}", (xx, (y0 + y1) / 2.0, zt / 2.0), (0.10, y1 - y0 + 0.2, zt), panel)
    make_box("PC_Ceiling", ((x0 + x1) / 2.0, (y0 + y1) / 2.0, zt + 0.05), (x1 - x0 + 0.2, y1 - y0 + 0.2, 0.10), panel)
    make_box("PC_Lamp", (PC_X, (y0 + y1) / 2.0, zt - 0.05), (0.30, 1.20, 0.08), (0.96, 0.98, 1.0, 1.0))
    # wire racks round three walls, cases of greens on them
    green_lab = ((0.30, 0.52, 0.28, 1.0), (0.44, 0.62, 0.30, 1.0), (0.56, 0.36, 0.44, 1.0))
    kraft = (0.70, 0.57, 0.38, 1.0)
    for rk, (cx, cy, L, along) in enumerate(((PC_X, y1 - 0.30, x1 - x0 - 0.4, 'X'), (x0 + 0.30, (y0 + y1) / 2.0 + 0.3, 2.2, 'Y'),
                                              (x1 - 0.30, (y0 + y1) / 2.0 + 0.3, 2.2, 'Y'))):
        sx, sy = (L, 0.46) if along == 'X' else (0.46, L)
        for lv, z in enumerate((0.30, 0.95, 1.60)):
            make_box(f"PC_Rack_{rk}_Shelf_{lv}", (cx, cy, z), (sx, sy, 0.03), steel_lt)
            n = int(L / 0.46)
            for c in range(n):
                off = -L / 2.0 + 0.23 + c * (L - 0.46) / max(1, n - 1)
                bx, by = (cx + off, cy) if along == 'X' else (cx, cy + off)
                make_box(f"PC_Case_{rk}_{lv}_{c}", (bx, by, z + 0.015 + 0.14), (0.40, 0.40, 0.28) if along == 'X' else (0.40, 0.40, 0.28), kraft)
                make_box(f"PC_Case_{rk}_{lv}_{c}_Label", (bx, by - (0.201 if along == 'X' else 0.0), z + 0.20) if along == 'X'
                         else (bx + (0.201 if rk == 1 else -0.201), by, z + 0.20),
                         (0.22, 0.004, 0.10) if along == 'X' else (0.004, 0.22, 0.10), green_lab[(c + lv + rk) % 3])
        for e in (-1, 1):
            for e2 in (-1, 1):
                px = cx + (e * (L / 2.0 - 0.02) if along == 'X' else e2 * 0.21)
                py = cy + (e2 * 0.21 if along == 'X' else e * (L / 2.0 - 0.02))
                make_box(f"PC_Rack_{rk}_Post_{e:+d}{e2:+d}", (px, py, 0.90), (0.03, 0.03, 1.80), steel_lt)
    # the frame round the opening on the store side, the strip curtain
    ow, oh = 1.30, 2.20
    for tag, xx in (("W", PC_X - ow / 2.0 - 0.05), ("E", PC_X + ow / 2.0 + 0.05)):
        make_box(f"PC_Door_Jamb_{tag}", (xx, YN - 0.03, oh / 2.0), (0.10, 0.06, oh), STEEL)
    make_box("PC_Door_Header", (PC_X, YN - 0.03, oh + 0.05), (ow + 0.20, 0.06, 0.10), STEEL)
    for k in range(8):
        make_box(f"PC_Strip_{k}", (PC_X - ow / 2.0 + 0.09 + k * (ow - 0.18) / 7.0, Y1, oh / 2.0 + 0.01), (0.20, 0.004, oh - 0.04),
                 (0.80, 0.86, 0.90, 0.30))
    # the insulated door, standing open into the store, hinged on the east
    # jamb; its inside face (the cooler side) faces west
    hx = PC_X + ow / 2.0
    lw, lt = ow - 0.06, 0.10
    lx, ly = hx + lt / 2.0, YN - 0.06 - lw / 2.0
    make_box("PC_Door_Leaf", (lx, ly, oh / 2.0), (lt, lw, oh - 0.04), panel)
    make_box("PC_Door_Leaf_Kick", (lx + lt / 2.0 + 0.003, ly, 0.20), (0.006, lw - 0.04, 0.36), STEEL)
    make_box("PC_Door_Leaf_Gasket", (lx - lt / 2.0 - 0.004, ly, oh / 2.0), (0.008, lw - 0.06, oh - 0.10), (0.20, 0.20, 0.22, 1.0))
    for k, hz in enumerate((0.35, oh - 0.40)):
        make_box(f"PC_Door_Hinge_{k}", (hx + 0.02, YN - 0.05, hz), (0.10, 0.06, 0.16), STEEL)
    # the walk-in latch on the outside face at the free end
    make_box("PC_Door_Latch", (lx + lt / 2.0 + 0.035, ly - lw / 2.0 + 0.14, 1.05), (0.06, 0.06, 0.26), STEEL)
    make_box("PC_Door_Latch_Arm", (lx + lt / 2.0 + 0.08, ly - lw / 2.0 + 0.14, 1.05), (0.04, 0.22, 0.04), STEEL)
    # RUSSELL'S THERMOMETER on the inside face: bezel, white face, ticks,
    # the blue cold band, the red needle on 36
    fx = lx - lt / 2.0 - 0.008            # the gasket's face
    tz, ty = 1.55, ly + 0.25
    make_cyl("Cooler_Thermometer_Bezel", (fx - 0.006, ty, tz), 0.066, 0.012, (0.16, 0.16, 0.18, 1.0), axis='X', segments=16)
    make_cyl("Cooler_Thermometer", (fx - 0.0135, ty, tz), 0.056, 0.004, (0.95, 0.94, 0.90, 1.0), axis='X', segments=16)
    for k in range(11):
        a_ = math.radians(-135.0 + k * 27.0)
        make_rot_box(f"Cooler_Thermometer_Tick_{k}", (fx - 0.0165, ty + 0.045 * math.sin(a_), tz + 0.045 * math.cos(a_)),
                     (0.002, 0.004, 0.012), (0.12, 0.12, 0.14, 1.0), roll=-a_)
    make_rot_box("Cooler_Thermometer_Cold_Band", (fx - 0.0165, ty - 0.024, tz + 0.024), (0.002, 0.026, 0.008), (0.22, 0.44, 0.80, 1.0), roll=0.7854)
    make_rot_box("Cooler_Thermometer_Needle", (fx - 0.0185, ty - 0.012, tz + 0.012), (0.002, 0.004, 0.036), (0.84, 0.18, 0.14, 1.0), roll=0.7854)
    make_cyl("Cooler_Thermometer_Hub", (fx - 0.0190, ty, tz), 0.006, 0.003, (0.16, 0.16, 0.18, 1.0), axis='X', segments=8)
    make_box("Cooler_Thermometer_Clip", (fx - 0.004, ty, tz + 0.075), (0.008, 0.03, 0.03), STEEL)


# ── Doug's stocking cart (pass 542) ───────────────────────────────
def build_dougs_cart_2026_12():
    """DOUG'S STOCKING CART. "In dairy, where the cooler door has been
    propped open with a milk crate ... Doug is restocking the half-gallons
    ... Half-gallon milk into the cooler ... He has, propped against the
    lower shelf where his break thermos sits, a paperback. The paperback is
    from 1976, a Penguin Classic edition of The Brothers Karamazov, with a
    spine that has been creased and re-creased so many times the title is
    mostly suggestion" (vol6 ch10 n58-64). Three lines on the paperback
    framed the cooler door. A two-shelf stocking cart parked along the dairy
    case west of the propped door, 0.95 m off the case doors (outside
    case_access_audit's zone): half-gallon crates up top, one already half
    worked; on the lower deck a full crate at the handle end and, at the
    east end, the green thermos (the break room's, same colour) with the
    Karamazov stood up in front of it, leaning on it, cover to the aisle. Draft 2 targets: the title "mostly suggestion" — a worn
    white crease field across the spine band; a carton in the crate's gap
    turned label-out (he front-faces them)."""
    CX, CY = -0.35, 20.20
    L, W = 1.20, 0.50
    DECK = (0.52, 0.54, 0.56, 1.0)
    for k, z in enumerate((0.20, 0.82)):
        make_box(f"Dougs_Cart_Deck_{k}", (CX, CY, z), (L, W, 0.03), DECK)
        for sgn in (-1, 1):
            make_box(f"Dougs_Cart_Deck_{k}_Lip_{sgn:+d}", (CX, CY + sgn * (W / 2.0 - 0.01), z + 0.03), (L, 0.02, 0.03), STEEL)
    for i, sx in enumerate((-1, 1)):
        for j, sy in enumerate((-1, 1)):
            px, py = CX + sx * (L / 2.0 - 0.02), CY + sy * (W / 2.0 - 0.02)
            make_box(f"Dougs_Cart_Post_{i}{j}", (px, py, 0.51), (0.03, 0.03, 0.62), STEEL)
            make_box(f"Dougs_Cart_Fork_{i}{j}", (px, py, 0.1425), (0.03, 0.05, 0.085), STEEL)
            make_cyl(f"Dougs_Cart_Caster_{i}{j}", (px, py, 0.05), 0.05, 0.04, (0.12, 0.12, 0.13, 1.0), axis='Y', segments=8)
    hx = CX - L / 2.0 - 0.02
    make_tube("Dougs_Cart_Handle", [(hx + 0.02, CY - 0.22, 0.82), (hx - 0.06, CY - 0.22, 1.05),
                                    (hx - 0.06, CY + 0.22, 1.05), (hx + 0.02, CY + 0.22, 0.82)], 0.014, STEEL, segments=6)
    CRATE = (0.30, 0.44, 0.62, 1.0)          # the propped door's crate colour

    def crate(nm, x, y, z0, missing=()):
        cs, ch = 0.33, 0.26
        make_box(f"{nm}_Floor", (x, y, z0 + 0.01), (cs, cs, 0.02), CRATE)
        for sgn in (-1, 1):
            make_box(f"{nm}_Wall_X{sgn:+d}", (x + sgn * (cs / 2.0 - 0.01), y, z0 + ch / 2.0), (0.02, cs, ch), CRATE)
            make_box(f"{nm}_Wall_Y{sgn:+d}", (x, y + sgn * (cs / 2.0 - 0.01), z0 + ch / 2.0), (cs - 0.04, 0.02, ch), CRATE)
        for a in range(3):
            for b in range(3):
                if (a, b) in missing:
                    continue
                ox, oy = x + (a - 1) * 0.098, y + (b - 1) * 0.098
                make_box(f"{nm}_Carton_{a}{b}", (ox, oy, z0 + 0.02 + 0.095), (0.092, 0.092, 0.19), (0.96, 0.95, 0.92, 1.0))
                make_box(f"{nm}_Carton_{a}{b}_Band", (ox, oy, z0 + 0.02 + 0.15), (0.094, 0.094, 0.045), (0.80, 0.18, 0.16, 1.0) if (a + b) % 2 else (0.22, 0.36, 0.70, 1.0))
                make_box(f"{nm}_Carton_{a}{b}_Gable", (ox, oy, z0 + 0.02 + 0.205), (0.092, 0.012, 0.03), (0.96, 0.95, 0.92, 1.0))
    top = 0.82 + 0.015
    low = 0.20 + 0.015
    crate("Dougs_Crate_Top_W", CX - 0.36, CY, top)
    crate("Dougs_Crate_Top_E", CX + 0.02, CY, top, missing=((2, 0), (2, 1), (2, 2), (1, 0)))
    crate("Dougs_Crate_Low_W", CX - 0.36, CY, low)
    # the thermos, on the lower deck's east end
    tx, ty = CX + 0.46, CY + 0.10
    make_cyl("Dougs_Cart_Thermos", (tx, ty, low + 0.13), 0.05, 0.26, (0.30, 0.42, 0.30, 1.0), segments=10)
    make_cyl("Dougs_Cart_Thermos_Cup", (tx, ty, low + 0.285), 0.052, 0.05, (0.22, 0.30, 0.22, 1.0), segments=10)
    # the Karamazov, stood up on the deck, cover to the aisle (south), its
    # head leaning back on the thermos (2 mm off it)
    bx, by = tx - 0.02, CY - 0.004
    bz = low + 0.10
    lean = -0.15
    cov = (0.30, 0.20, 0.18, 1.0)            # the break room's copy
    make_rot_box("Dougs_Paperback_Cover_Back", (bx, by + 0.035, bz), (0.130, 0.006, 0.198), cov, roll=lean)
    make_rot_box("Dougs_Paperback_Pages", (bx + 0.002, by + 0.017, bz), (0.124, 0.030, 0.190), (0.93, 0.90, 0.80, 1.0), roll=lean)
    make_rot_box("Dougs_Paperback", (bx, by - 0.001, bz), (0.130, 0.006, 0.198), cov, roll=lean)
    make_rot_box("Dougs_Paperback_Spine", (bx - 0.064, by + 0.017, bz), (0.008, 0.040, 0.198), cov, roll=lean)
    make_rot_box("Dougs_Paperback_Title", (bx, by - 0.006, bz + 0.040), (0.096, 0.004, 0.044), (0.86, 0.74, 0.36, 1.0), roll=lean)
    make_rot_box("Dougs_Paperback_Title_Line", (bx, by - 0.006, bz - 0.012), (0.080, 0.004, 0.010), (0.92, 0.88, 0.80, 1.0), roll=lean)
    make_rot_box("Dougs_Paperback_Penguin", (bx, by - 0.006, bz - 0.070), (0.024, 0.004, 0.024), (0.94, 0.56, 0.18, 1.0), roll=lean)


# (pass 797) parts that belong to one view: hung under an empty named
# `<Group>__<view>`; Background3D drops the empty (and the group) in every
# other view, and tools/audit/view_tags.py reads this table for the gates.
NIGHT_TEAM_GROUPS = (
    ("NightTeamRow__centro_lot_seven", ("Dougs_Pickup_Truck", "Silver_Minivan", "Green_Chevy_Sedan")),
)


def _group_tagged(groups):
    """Parent each group's parts under its tagged empty (Blender only; the
    audits' recorder has no scene, and records the parts as they are)."""
    try:
        import bpy
    except ImportError:
        return
    for empty_name, prefixes in groups:
        empty = bpy.data.objects.new(empty_name, None)
        bpy.context.scene.collection.objects.link(empty)
        for obj in list(bpy.data.objects):
            if obj is not empty and obj.parent is None and obj.name.startswith(prefixes):
                obj.parent = empty


def main():
    clear_scene()
    build_shell()
    build_front()
    build_produce()
    build_aisles()
    build_back()
    build_east()
    build_lot()
    build_office()
    build_produce_cooler_2026_11()
    build_dougs_cart_2026_12()
    _group_tagged(NIGHT_TEAM_GROUPS)
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/centro_grocery_aisle.glb"))
    print(f"\n[build_centro_grocery_aisle] exporting to {out}")
    # draft 2 (2026-12-20): POLY pack models, when the packs are on disk (see _props/pack_props.py)
    from _props import pack_props as PK
    if os.path.isdir(os.path.join(PK.PACK_ROOT, "TownCity")):
        PK.pack_cooler_pairs([f"Cooler_{i}" for i in range(12)])
    export_glb(out)


if __name__ == "__main__":
    main()
