"""houston_tower_plaza — vol 5 ch 11 (Justice): the downtown high-rise that
holds Anna Logue's studio and, three floors up, Erica Campbell's firm —
its plaza, its glass front and its lobby (draft 1, pass 797, 2026-12-19).

The chapter's last six lines played in Anna Logue's studio upstairs
(houston_design_studio), on her desk and monitors, while the text had left
the building three blocks back:
  "In the lobby of the high-rise three blocks back, an older man in a
   charcoal suit, smoking carefully outside the no smoking sign, watched a
   young Houston designer cross the plaza without recognizing him, and made
   a small ..." (n142)
  "He had come for somebody else, three floors up." (n144)
  "He stubbed the cigarette out. He went inside. The desk clerk waved him
   to the elevator." (n146)
  "Mr. D. Dean rode up to nine-fifteen." (n147)
Earlier the same morning: "There's a man in the lobby asking for you" ...
"Did building security let him up." ... "He's in the lobby. He left a card
with the desk. He said he'd wait until ten" (n49-55); Anna "if she squinted
at the building directory in the lobby" (n88). A Saturday: "Houston on
Saturday morning held its breath ... humid, expectant" (n9); she leaves
after ten (n132), "the three blocks to the coffee shop" (n139).
The floors are a knot the text has not settled, and this set does not
settle it: Erica's office is "twelve stories" up (vol 5 ch 10 n28), Anna's
is "three floors down from a law firm" (ch 11 n88), Dean "had come for
somebody else, three floors up" and "rode up to nine-fifteen" (n144, n147),
and in ch 20 Anna takes "the stairs, not the elevator, down nineteen
flights to the lobby" (n179). The tower is built tall enough for all of
them (33 storeys).
Ch 20 n179 walks Anna out of this lobby "into the Houston morning" — the
plaza, a Tuesday in late April, 10:47 AM (ch 20 n6, n170).
                       → houston_tower_plaza (the plaza, looking at the front)
                         houston_tower_lobby (inside, the desk and the elevators)

PROPOSED (not in the text): the revolving door and the steel canopy over
it; the granite plaza with raised planters of live oaks and their benches;
the ash urn a few metres out on the plaza (the cigarette is "stubbed out"
somewhere: an urn by a no-smoking sign is the downtown habit); the
security turnstiles between the desk and the elevator bank; the far
towers. The tower is greige — limestone and pale glass — to match "her
meticulously greige Houston high-rise office".

Built BIG (CLAUDE.md rule 5): the lobby 28 x 18 m and 8 m high, the plaza
62 x 26 m, a three-lane one-way street, towers across it and on both
flanks, the tower itself rising 130 m over the lobby, so no frame from
the plaza or the lobby finds a world edge.

Blender: x east, y north, z up; glTF -> Godot (x, z, -y). The glass
front runs along y 0 facing south onto the plaza (y -26..0); the lobby is
y 0..18; the street y -26..-48; the towers across it from y -50.

Draft 2 targets: Deck-verify the two wides and the inserts; the card Dean
left on the desk at insert scale (a roster picture slot, if the user wants
one); the directory board's lines legible as names at insert scale; the
plaza's heat-haze and a second hour (the Wheel chapter's dusk on the same
tower); Dean himself when the cast has a model.
"""
import os, sys, math
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import (clear_scene, make_box, make_cyl, make_blob, make_taper_cyl, make_rot_box,
                             make_lathe, join_stock, export_glb)
from _props.furniture import make_bench, make_stool
from _props.trees import make_broadleaf
from _props.vehicles import make_car

# the greige palette: limestone, travertine, pale glass, brushed steel
LIMESTONE = (0.80, 0.77, 0.71, 1.0)
LIMESTONE_DK = (0.68, 0.65, 0.59, 1.0)
GRANITE = (0.62, 0.60, 0.56, 1.0)
GRANITE_SEAM = (0.50, 0.48, 0.45, 1.0)
TRAVERTINE = (0.84, 0.81, 0.75, 1.0)
TRAV_SEAM = (0.72, 0.69, 0.63, 1.0)
STEEL = (0.70, 0.71, 0.72, 1.0)
STEEL_DK = (0.38, 0.39, 0.40, 1.0)
GLASS = (0.58, 0.68, 0.72, 0.22)
GLASS_FACADE = (0.42, 0.52, 0.56, 1.0)
MULLION = (0.56, 0.57, 0.58, 1.0)
DARK = (0.12, 0.12, 0.13, 1.0)
WALNUT = (0.36, 0.25, 0.17, 1.0)
LEATHER = (0.22, 0.19, 0.17, 1.0)
OAK_LEAF = (0.28, 0.38, 0.22, 1.0)
OAK_BARK = (0.30, 0.26, 0.22, 1.0)
SIGN_RED = (0.78, 0.12, 0.10, 1.0)
WHITE = (0.94, 0.94, 0.92, 1.0)

LW0, LW1 = -14.0, 14.0        # the lobby, x
LD = 18.0                     # the lobby, y 0..18
LH = 8.0                      # the lobby's height (double)
PLAZA_Y0 = -26.0              # the plaza runs y -26..0
STREET_Y0, STREET_Y1 = -30.0, -44.0


def _rng(seed):
    s = [seed & 0x7fffffff or 1]

    def r():
        s[0] = (s[0] * 1103515245 + 12345) & 0x7fffffff
        return s[0] / 0x7fffffff
    return r


# ── the lobby ────────────────────────────────────────────────────────
def build_lobby():
    """Travertine floor, the double-height volume, the elevator bank on the
    north wall, the desk, the directory, the turnstiles, the seating."""
    make_box("Lobby_Floor", (0.0, LD / 2.0, -0.05), (LW1 - LW0, LD, 0.10), TRAVERTINE)
    for k in range(1, 19):
        make_box(f"Lobby_Floor_Seam_Stock_X{k}", (LW0 + k * 1.5, LD / 2.0, 0.002), (0.010, LD, 0.004), TRAV_SEAM)
    for k in range(1, 12):
        make_box(f"Lobby_Floor_Seam_Stock_Y{k}", (0.0, k * 1.5, 0.002), (LW1 - LW0, 0.010, 0.004), TRAV_SEAM)
    make_box("Lobby_Ceiling", (0.0, LD / 2.0, LH + 0.05), (LW1 - LW0, LD, 0.10), (0.90, 0.89, 0.86, 1.0))
    # a slot of light along the ceiling, and the recessed downlights in a grid
    for k in range(3):
        make_box(f"Lobby_Ceiling_Slot_{k}", (0.0, 3.5 + k * 5.5, LH - 0.01), (24.0, 0.16, 0.02), (1.0, 0.97, 0.90, 1.0))
    for i in range(5):
        for j in range(3):
            make_cyl(f"Lobby_Downlight_Stock_{i}_{j}", (-10.0 + i * 5.0, 2.0 + j * 5.5, LH - 0.012), 0.16, 0.02,
                     (1.0, 0.96, 0.86, 1.0), segments=12)
    # the side walls: limestone panels with reveals
    for side, x in (("W", LW0 - 0.15), ("E", LW1 + 0.15)):
        make_box(f"Lobby_Wall_{side}", (x, LD / 2.0, LH / 2.0), (0.30, LD, LH), LIMESTONE)
        face = x + (0.151 if side == "W" else -0.151)
        for k in range(1, 6):
            make_box(f"Lobby_Wall_{side}_Reveal_Stock_{k}", (face, k * 3.0, LH / 2.0), (0.004, 0.02, LH), LIMESTONE_DK)
        for k in range(1, 4):
            make_box(f"Lobby_Wall_{side}_Course_Stock_{k}", (face, LD / 2.0, k * 2.0), (0.004, LD, 0.02), LIMESTONE_DK)
    # the north wall and its elevator bank: six stainless doors, an indicator over each
    make_box("Lobby_Wall_N", (0.0, LD + 0.15, LH / 2.0), (LW1 - LW0 + 0.6, 0.30, LH), LIMESTONE_DK)
    make_box("Elevator_Bank_Surround", (0.0, LD - 0.02, 1.70), (19.0, 0.04, 3.40), (0.56, 0.53, 0.48, 1.0))
    for k, ex in enumerate((-7.5, -4.5, -1.5, 1.5, 4.5, 7.5)):
        make_box(f"Elevator_{k}_Leaf", (ex, LD - 0.06, 1.30), (1.30, 0.04, 2.60), STEEL)
        make_box(f"Elevator_{k}_Seam", (ex, LD - 0.085, 1.30), (0.012, 0.02, 2.60), STEEL_DK)
        make_box(f"Elevator_{k}_Jamb", (ex, LD - 0.05, 1.35), (1.50, 0.03, 2.75), DARK)
        make_box(f"Elevator_{k}_Indicator", (ex, LD - 0.05, 3.00), (0.60, 0.03, 0.16), DARK)
        make_box(f"Elevator_{k}_Indicator_Lit", (ex + 0.12, LD - 0.07, 3.00), (0.10, 0.01, 0.08), (1.0, 0.72, 0.36, 1.0))
        if k % 2 == 0:
            make_box(f"Elevator_{k}_Call_Plate", (ex + 1.15, LD - 0.05, 1.10), (0.12, 0.03, 0.30), STEEL)
            make_cyl(f"Elevator_{k}_Call_Button", (ex + 1.15, LD - 0.07, 1.16), 0.025, 0.01, (1.0, 0.94, 0.82, 1.0), segments=10, axis='Y')
    # the building directory "in the lobby" (n88): a dark glass board on the west wall by the bank
    make_box("Directory_Board", (LW0 + 0.03, 14.5, 2.0), (0.06, 1.8, 2.2), DARK)
    for k in range(16):
        make_box(f"Directory_Line_Stock_{k}", (LW0 + 0.065, 14.5 - 0.25 * (k % 2), 2.85 - (k // 2) * 0.22),
                 (0.01, 0.55 + 0.25 * ((k * 7) % 3) / 2.0, 0.035), (0.92, 0.90, 0.84, 1.0))
    make_box("Directory_Header", (LW0 + 0.065, 14.5, 3.0), (0.01, 1.4, 0.06), (0.86, 0.76, 0.52, 1.0))
    # the desk: "He left a card with the desk" (n55); "The desk clerk waved him to the elevator" (n146)
    dy = 10.0
    make_box("Reception_Desk_Front", (0.0, dy - 0.45, 0.55), (6.0, 0.10, 1.10), WALNUT)
    make_box("Reception_Desk_Body", (0.0, dy, 0.50), (6.0, 0.80, 1.00), (0.30, 0.21, 0.14, 1.0))
    for s in (-1, 1):
        make_box(f"Reception_Desk_End_{s:+d}", (s * 3.0, dy, 0.55), (0.10, 1.00, 1.10), WALNUT)
    make_box("Reception_Desk_Transaction_Top", (0.0, dy - 0.42, 1.13), (6.2, 0.36, 0.05), TRAVERTINE)
    make_box("Reception_Desk_Work_Top", (0.0, dy + 0.12, 0.76), (5.8, 0.70, 0.04), (0.20, 0.18, 0.16, 1.0))
    for k, mx in enumerate((-1.6, 0.6)):
        make_box(f"Reception_Desk_Monitor_{k}", (mx, dy + 0.25, 1.02), (0.56, 0.04, 0.34), DARK)
        make_box(f"Reception_Desk_Monitor_{k}_Screen", (mx, dy + 0.228, 1.02), (0.50, 0.004, 0.28), (0.40, 0.54, 0.62, 1.0))
        make_box(f"Reception_Desk_Monitor_{k}_Stand", (mx, dy + 0.30, 0.83), (0.08, 0.08, 0.10), DARK)
    make_box("Reception_Desk_Phone", (1.6, dy + 0.05, 0.80), (0.22, 0.18, 0.05), DARK)
    make_box("Reception_Desk_Logbook", (-0.4, dy - 0.40, 1.165), (0.42, 0.30, 0.02), (0.18, 0.22, 0.34, 1.0))
    make_box("Reception_Desk_Pen", (-0.12, dy - 0.38, 1.18), (0.13, 0.010, 0.010), DARK)
    # the card he left, squared on the transaction top by the logbook
    make_box("Reception_Desk_Card", (0.35, dy - 0.44, 1.157), (0.089, 0.051, 0.002), (0.97, 0.96, 0.93, 1.0))
    for k, cx in enumerate((-1.0, 1.0)):
        make_stool(f"Reception_Stool_{k}", cx, dy + 0.85, h=0.66)
    # the turnstiles between the desk and the bank: steel pedestals, glass leaves
    for k in range(6):
        tx = -5.0 + k * 2.0
        make_box(f"Turnstile_{k}_Pedestal", (tx, 14.0, 0.50), (0.22, 1.4, 1.00), STEEL)
        make_box(f"Turnstile_{k}_Reader", (tx, 13.45, 1.005), (0.18, 0.16, 0.01), (0.20, 0.30, 0.34, 1.0))
        if k < 5:
            make_box(f"Turnstile_{k}_Leaf", (tx + 0.55, 14.0, 0.85), (0.70, 0.02, 0.70), GLASS)
    # seating by the glass, two planted ficus at the corners
    for k, (bx, yaw) in enumerate(((-8.0, 0.0), (8.0, 0.0))):
        make_box(f"Lobby_Bench_{k}_Seat", (bx, 3.0, 0.42), (3.0, 0.80, 0.12), LEATHER)
        make_box(f"Lobby_Bench_{k}_Base", (bx, 3.0, 0.18), (2.8, 0.60, 0.36), STEEL_DK)
    for k, (px, py) in enumerate(((-12.5, 16.5), (12.5, 16.5), (-12.5, 1.5), (12.5, 1.5))):
        make_cyl(f"Lobby_Planter_{k}", (px, py, 0.40), 0.50, 0.80, (0.30, 0.29, 0.28, 1.0), segments=16)
        make_cyl(f"Lobby_Planter_{k}_Soil", (px, py, 0.805), 0.46, 0.01, (0.20, 0.16, 0.12, 1.0), segments=16)
        make_taper_cyl(f"Lobby_Ficus_{k}_Trunk", (px, py, 1.45), 0.05, 0.035, 1.3, (0.42, 0.36, 0.28, 1.0), segments=7)
        for f in range(4):
            a = f * math.pi / 2.0 + k
            make_blob(f"Lobby_Ficus_{k}_Leaf_{f}", (px + 0.22 * math.cos(a), py + 0.22 * math.sin(a), 2.25 + 0.15 * (f % 2)),
                      0.42, (0.24, 0.40, 0.22, 1.0), noise=0.22, seed=900 + k * 5 + f, squash=0.8)


# ── the glass front, the revolving door, the canopy, the no smoking sign ──
def build_front():
    """The double-height glass front on y 0: mullions every 2 m, a transom,
    and in the middle a limestone ENTRY PORTAL: two full-height piers and a
    lintel between them, the revolving door and a swing door either side
    under it, glass above it. The steel canopy hangs off the portal.

    (pass 798) The user: "The awning supports don't look connected/can't be
    structurally attached to glass." Draft 1's piers stopped at the transom,
    the blade's back edge met the glass, and its two raking rods ran up
    into glazing at seven metres. The canopy now bolts to the lintel's
    face, and its tie rods run to steel anchor plates on the piers."""
    PIER_X0, PIER_X1 = 3.25, 3.95          # each pier's inner and outer face (x, mirrored)
    LINTEL_Z0, LINTEL_Z1 = 4.0, 4.9
    FACE_Y = -0.40                          # the portal's street face
    for k in range(15):
        x = LW0 + k * 2.0
        if abs(x) < PIER_X1:
            continue                        # the portal's bay has its own frame
        make_box(f"Front_Mullion_Stock_{k}", (x, 0.0, LH / 2.0), (0.08, 0.20, LH), MULLION)
    for side, sx in (("W", -1), ("E", 1)):
        xa, xb = PIER_X1, -LW0
        make_box(f"Front_Transom_{side}", (sx * (xa + xb) / 2.0, 0.0, 3.40), (xb - xa, 0.20, 0.10), MULLION)
    make_box("Front_Head", (0.0, 0.0, LH - 0.08), (LW1 - LW0, 0.26, 0.16), MULLION)
    make_box("Front_Sill", (0.0, 0.0, 0.04), (LW1 - LW0, 0.26, 0.08), STEEL_DK)
    for k in range(14):
        x = LW0 + 1.0 + k * 2.0
        if abs(x) < PIER_X1:
            continue
        make_box(f"Front_Glass_{k}", (x, 0.0, LH / 2.0), (1.9, 0.02, LH - 0.2), GLASS)
    # THE PORTAL: limestone piers from the sill to the head, the lintel between
    # them over the doors
    for s in (-1, 1):
        make_box(f"Entry_Pier_{s:+d}", (s * (PIER_X0 + PIER_X1) / 2.0, -0.15, (LH - 0.16) / 2.0),
                 (PIER_X1 - PIER_X0, 0.50, LH - 0.16), LIMESTONE)
    make_box("Entry_Lintel", (0.0, -0.15, (LINTEL_Z0 + LINTEL_Z1) / 2.0), (2.0 * PIER_X0, 0.50, LINTEL_Z1 - LINTEL_Z0), LIMESTONE)
    # in the bay: the transom over the doors, a clerestory strip under the
    # lintel, and three tall panes over it between two mullions
    make_box("Entry_Transom", (0.0, 0.0, 3.40), (2.0 * PIER_X0, 0.20, 0.10), MULLION)
    make_box("Entry_Clerestory_Glass", (0.0, 0.0, (3.45 + LINTEL_Z0) / 2.0), (2.0 * PIER_X0, 0.02, LINTEL_Z0 - 3.45), GLASS)
    pane_w = (2.0 * PIER_X0 - 2 * 0.08) / 3.0
    for i in range(3):
        cx = -PIER_X0 + pane_w / 2.0 + i * (pane_w + 0.08)
        make_box(f"Entry_Upper_Glass_{i}", (cx, 0.0, (LINTEL_Z1 + LH - 0.16) / 2.0), (pane_w, 0.02, LH - 0.16 - LINTEL_Z1), GLASS)
        if i < 2:
            mx = cx + pane_w / 2.0 + 0.04
            make_box(f"Entry_Mullion_{i}", (mx, 0.0, (LINTEL_Z1 + LH - 0.16) / 2.0), (0.08, 0.20, LH - 0.16 - LINTEL_Z1), MULLION)
    # the revolving door: a glass drum, four wings, a steel crown
    make_cyl("Revolving_Door_Drum_Glass", (0.0, 0.0, 1.20), 1.40, 2.40, GLASS, segments=24)
    make_cyl("Revolving_Door_Crown", (0.0, 0.0, 2.55), 1.46, 0.30, STEEL, segments=24)
    make_cyl("Revolving_Door_Floor", (0.0, 0.0, 0.01), 1.42, 0.02, STEEL_DK, segments=24)
    make_cyl("Revolving_Door_Post", (0.0, 0.0, 1.20), 0.05, 2.40, STEEL, segments=10)
    for w in range(4):
        a = math.pi / 4.0 + w * math.pi / 2.0
        make_rot_box(f"Revolving_Door_Wing_{w}", (0.70 * math.cos(a), 0.70 * math.sin(a), 1.20), (1.36, 0.03, 2.30), GLASS, yaw=a)
        make_rot_box(f"Revolving_Door_Wing_{w}_Rail", (0.70 * math.cos(a), 0.70 * math.sin(a), 1.05), (1.30, 0.05, 0.05), STEEL, yaw=a)
    # a swing door either side (x 1.7..3.25, up to the pier), a fixed side lite
    # between it and the drum, long steel pulls, and the glass up to the transom
    for s in (-1, 1):
        make_box(f"Swing_Door_{s:+d}_Glass", (s * 2.475, 0.0, 1.35), (1.53, 0.03, 2.70), GLASS)
        make_box(f"Swing_Door_{s:+d}_Pull", (s * 1.88, -0.035, 1.20), (0.04, 0.04, 1.10), STEEL)   # on the glass
        make_box(f"Swing_Door_{s:+d}_Rail", (s * 2.475, 0.0, 0.10), (1.53, 0.05, 0.20), STEEL)
        make_box(f"Swing_Door_{s:+d}_Stile", (s * 1.70, 0.0, 1.70), (0.06, 0.12, 3.40), MULLION)
        make_box(f"Side_Lite_{s:+d}", (s * 1.55, 0.0, 1.70), (0.28, 0.02, 3.35), GLASS)
        make_box(f"Swing_Door_{s:+d}_Over_Glass", (s * 2.475, 0.0, 3.05), (1.53, 0.02, 0.66), GLASS)
    # THE CANOPY: a steel blade 4 m out, its back edge bolted along the
    # lintel's face (a steel angle the length of it), its outer edge hung on
    # two tie rods from anchor plates on the piers' faces.
    blade_z = (LINTEL_Z0 + LINTEL_Z1) / 2.0         # mid-lintel
    reach = 4.0
    make_box("Canopy_Blade", (0.0, FACE_Y - reach / 2.0, blade_z), (2.0 * PIER_X1, reach, 0.18), STEEL)
    make_box("Canopy_Soffit", (0.0, FACE_Y - reach / 2.0, blade_z - 0.095), (2.0 * PIER_X1 - 0.1, reach - 0.1, 0.01), (0.86, 0.86, 0.84, 1.0))
    make_box("Canopy_Wall_Angle", (0.0, FACE_Y - 0.04, blade_z + 0.13), (2.0 * PIER_X1, 0.08, 0.08), STEEL_DK)
    edge_y, edge_z = FACE_Y - reach + 0.05, blade_z + 0.09
    anchor_z = 6.9
    run, rise = FACE_Y - edge_y, anchor_z - edge_z
    ang, length = math.atan2(rise, run), math.hypot(run, rise)
    for s in (-1, 1):
        rx = s * (PIER_X0 + PIER_X1) / 2.0
        # roll turns the rod's +y end (the pier end) up toward +z
        make_rot_box(f"Canopy_Rod_{s:+d}", (rx, (edge_y + FACE_Y) / 2.0, (edge_z + anchor_z) / 2.0), (0.05, length, 0.05), STEEL_DK, roll=ang)
        make_box(f"Canopy_Rod_{s:+d}_Anchor_Plate", (rx, FACE_Y - 0.015, anchor_z), (0.24, 0.03, 0.32), STEEL_DK)
        make_box(f"Canopy_Rod_{s:+d}_Clevis", (rx, edge_y, edge_z + 0.03), (0.10, 0.10, 0.06), STEEL_DK)
    for k in range(3):
        make_cyl(f"Canopy_Downlight_{k}", (-2.6 + k * 2.6, FACE_Y - 2.4, blade_z - 0.105), 0.10, 0.01, (1.0, 0.95, 0.84, 1.0), segments=10)
    # THE NO SMOKING SIGN (n142): a plaque on the east pier's face, at eye height.
    # A white plate, the red ring, the cigarette, the red bar across it, and
    # two lines of small print under it (no lettering: bars).
    px, py = 3.6, -0.41
    make_box("No_Smoking_Sign_Plate", (px, py, 1.55), (0.36, 0.012, 0.46), WHITE)
    make_cyl("No_Smoking_Sign_Ring", (px, py - 0.008, 1.62), 0.14, 0.004, SIGN_RED, segments=20, axis='Y')
    make_cyl("No_Smoking_Sign_Field", (px, py - 0.011, 1.62), 0.115, 0.004, WHITE, segments=20, axis='Y')
    make_box("No_Smoking_Sign_Cigarette", (px, py - 0.014, 1.62), (0.17, 0.004, 0.030), DARK)
    make_box("No_Smoking_Sign_Cigarette_Tip", (px + 0.075, py - 0.016, 1.62), (0.022, 0.004, 0.030), (0.90, 0.46, 0.20, 1.0))
    # the bar runs corner to corner across the ring: turned about the plate's
    # normal, the y axis (make_rot_box's pitch)
    make_rot_box("No_Smoking_Sign_Slash", (px, py - 0.020, 1.62), (0.25, 0.004, 0.026), SIGN_RED, pitch=0.785)
    for k in range(2):
        make_box(f"No_Smoking_Sign_Print_{k}", (px, py - 0.008, 1.42 - k * 0.05), (0.26 - k * 0.06, 0.004, 0.022), (0.20, 0.20, 0.20, 1.0))
    # the ash urn a few metres out on the plaza, beyond where the sign reaches
    ux, uy = 5.6, -6.4
    make_cyl("Ash_Urn_Body", (ux, uy, 0.42), 0.20, 0.84, STEEL, segments=16)
    make_cyl("Ash_Urn_Bowl", (ux, uy, 0.855), 0.18, 0.03, STEEL_DK, segments=16)
    make_cyl("Ash_Urn_Sand", (ux, uy, 0.868), 0.16, 0.005, (0.82, 0.78, 0.68, 1.0), segments=16)
    for k in range(3):
        a = 0.7 + k * 2.2
        make_rot_box(f"Ash_Urn_Butt_{k}", (ux + 0.07 * math.cos(a), uy + 0.07 * math.sin(a), 0.874), (0.035, 0.008, 0.008),
                     (0.94, 0.90, 0.80, 1.0), yaw=a)


# ── the tower over the lobby ─────────────────────────────────────────
def build_tower():
    """The tower rises from the lobby's roof: a limestone-framed curtain
    wall 32 m wide, 130 m tall, set back 1 m, its floors every 3.9 m."""
    tw, ty0, ty1, top = 32.0, -1.0, 24.0, 130.0
    make_box("Tower_Body", (0.0, (ty0 + ty1) / 2.0 + 0.5, (LH + top) / 2.0 + 0.2), (tw, ty1 - ty0, top - LH), GLASS_FACADE)
    make_box("Tower_Lobby_Roof_Edge", (0.0, -0.10, LH + 0.20), (LW1 - LW0 + 0.8, 0.60, 0.40), LIMESTONE)
    nfl = int((top - LH) / 3.9)
    for f in range(1, nfl):
        make_box(f"Tower_Spandrel_Stock_{f}", (0.0, ty0 + 0.46, LH + f * 3.9), (tw, 0.10, 0.90), LIMESTONE)
    for i in range(17):
        make_box(f"Tower_Fin_Stock_{i}", (-tw / 2.0 + i * tw / 16.0, ty0 + 0.40, (LH + top) / 2.0 + 0.2), (0.30, 0.22, top - LH), LIMESTONE_DK)
    make_box("Tower_Crown", (0.0, (ty0 + ty1) / 2.0 + 0.5, top + 2.5), (tw + 0.6, ty1 - ty0 + 0.6, 5.0), LIMESTONE)
    # the side faces read from the plaza's corners
    for s in (-1, 1):
        for f in range(1, nfl):
            make_box(f"Tower_Side_{s:+d}_Spandrel_Stock_{f}", (s * (tw / 2.0 + 0.04), (ty0 + ty1) / 2.0 + 0.5, LH + f * 3.9), (0.10, ty1 - ty0, 0.90), LIMESTONE)


# ── the plaza ────────────────────────────────────────────────────────
def build_plaza():
    """Granite paving 60 x 26 m, raised planters with live oaks and their
    benches, bollards at the street edge, the address plinth."""
    pw = 62.0
    make_box("Plaza_Paving", (0.0, PLAZA_Y0 / 2.0, -0.06), (pw, -PLAZA_Y0, 0.12), GRANITE)
    for k in range(1, 31):
        make_box(f"Plaza_Seam_Stock_X{k}", (-pw / 2.0 + k * 2.0, PLAZA_Y0 / 2.0, 0.002), (0.012, -PLAZA_Y0, 0.004), GRANITE_SEAM)
    for k in range(1, 13):
        make_box(f"Plaza_Seam_Stock_Y{k}", (0.0, -k * 2.0, 0.002), (pw, 0.012, 0.004), GRANITE_SEAM)
    # a darker band of paving along the front, the line of the drip edge
    make_box("Plaza_Front_Band", (0.0, -1.2, 0.003), (LW1 - LW0, 2.0, 0.006), (0.52, 0.50, 0.47, 1.0))
    # four raised planters, a live oak in each, a bench along each planter's inner side
    r = _rng(796)
    for k, (cx, cy) in enumerate(((-15.0, -9.0), (15.0, -9.0), (-15.0, -19.0), (15.0, -19.0))):
        make_box(f"Planter_{k}_Wall", (cx, cy, 0.30), (7.0, 4.0, 0.60), LIMESTONE)
        make_box(f"Planter_{k}_Cap", (cx, cy, 0.62), (7.2, 4.2, 0.06), LIMESTONE_DK)
        make_box(f"Planter_{k}_Soil", (cx, cy, 0.60), (6.6, 3.6, 0.02), (0.22, 0.18, 0.13, 1.0))
        for g in range(5):
            make_blob(f"Planter_{k}_Ground_{g}", (cx - 2.6 + g * 1.3, cy + (0.9 if g % 2 else -0.8), 0.66), 0.45,
                      (0.26, 0.38, 0.20, 1.0), noise=0.25, seed=800 + k * 7 + g, squash=0.40)
        make_broadleaf(f"Plaza_Oak_{k}", cx + (r() - 0.5), cy + (r() - 0.5) * 0.6, 9.0 + r() * 2.0, OAK_LEAF, OAK_BARK, crown=0.40)
        inner = -1 if cx > 0 else 1
        make_bench(f"Planter_{k}_Bench", cx + inner * 3.85, cy, length=3.2, yaw=math.pi / 2.0)
    # the street edge: a row of steel bollards and the kerbside planting strip
    for k in range(25):
        bx = -24.0 + k * 2.0
        make_cyl(f"Bollard_Stock_{k}", (bx, PLAZA_Y0 + 0.5, 0.45), 0.11, 0.90, STEEL, segments=10)
    # the address plinth: a granite block with a brushed steel band, no letters
    make_box("Address_Plinth", (-7.0, PLAZA_Y0 + 2.2, 0.55), (4.2, 0.70, 1.10), (0.36, 0.34, 0.32, 1.0))
    make_box("Address_Plinth_Band", (-7.0, PLAZA_Y0 + 1.84, 0.66), (3.6, 0.02, 0.22), STEEL)
    # a planted strip along each flank of the plaza against the neighbours
    for s in (-1, 1):
        make_box(f"Plaza_Flank_Bed_{s:+d}", (s * 29.0, PLAZA_Y0 / 2.0, 0.20), (2.0, -PLAZA_Y0 - 2.0, 0.40), LIMESTONE_DK)
        for g in range(8):
            make_blob(f"Plaza_Flank_Shrub_{s:+d}_{g}", (s * 29.0, -3.0 - g * 2.8, 0.62), 0.70, (0.24, 0.36, 0.20, 1.0),
                      noise=0.25, seed=860 + g + (10 if s > 0 else 0), squash=0.65)


# ── the street, the towers across it and on the flanks ───────────────
def _curtain_tower(prefix, cx, cy, w, d, h, glass, spand, faces="N"):
    """A downtown tower: a glass body, spandrels at every 3.6 m floor and
    mullions every 1.5 m on the face(s) toward the plaza, a lit storefront
    storey at the sidewalk."""
    make_box(f"{prefix}_Body", (cx, cy, h / 2.0), (w, d, h), glass)
    if "N" in faces:          # its north face looks at the plaza across the street
        fy = cy + d / 2.0 + 0.04
        for f in range(1, int(h / 3.6)):
            make_box(f"{prefix}_Spandrel_Stock_{f}", (cx, fy, 4.6 + (f - 1) * 3.6), (w, 0.10, 1.0), spand)
        n = int(w / 1.5)
        for i in range(n + 1):
            make_box(f"{prefix}_Mullion_Stock_{i}", (cx - w / 2.0 + 0.06 + i * (w - 0.12) / n, fy + 0.04, h / 2.0 + 2.0),
                     (0.12, 0.10, h - 4.0), (0.66, 0.68, 0.70, 1.0))
        make_box(f"{prefix}_Storefront", (cx, fy - 0.01, 1.8), (w - 1.0, 0.06, 3.6), (0.90, 0.86, 0.74, 1.0))   # on the face, from the sidewalk
        make_box(f"{prefix}_Canopy", (cx, fy + 0.56, 3.725), (w, 1.2, 0.25), (0.30, 0.30, 0.32, 1.0))   # on the storefront's head, 1.2 m out (clear of the street trees)
    for side in ("E", "W"):
        if side not in faces:
            continue
        sx = cx + (w / 2.0 + 0.04) * (1 if side == "E" else -1)
        for f in range(1, int(h / 3.6)):
            make_box(f"{prefix}_{side}_Spandrel_Stock_{f}", (sx, cy, 4.6 + (f - 1) * 3.6), (0.10, d, 1.0), spand)


def build_street_and_city():
    make_box("Sidewalk", (0.0, (PLAZA_Y0 + STREET_Y0) / 2.0, -0.04), (200.0, PLAZA_Y0 - STREET_Y0, 0.08), (0.72, 0.70, 0.66, 1.0))
    make_box("Kerb", (0.0, STREET_Y0 - 0.075, 0.03), (200.0, 0.15, 0.16), (0.78, 0.76, 0.72, 1.0))
    make_box("Street_Asphalt", (0.0, (STREET_Y0 + STREET_Y1) / 2.0, -0.10), (200.0, STREET_Y0 - STREET_Y1, 0.04), (0.20, 0.20, 0.21, 1.0))
    for lane in (1, 2):
        ly = STREET_Y0 - lane * (STREET_Y0 - STREET_Y1) / 3.0
        for k in range(14):
            make_box(f"Street_Dash_Stock_{lane}_{k}", (-65.0 + k * 10.0, ly, -0.077), (3.0, 0.12, 0.01), (0.92, 0.92, 0.88, 1.0))
    make_box("Kerb_Far", (0.0, STREET_Y1 - 0.075, 0.03), (200.0, 0.15, 0.16), (0.78, 0.76, 0.72, 1.0))
    make_box("Sidewalk_Far", (0.0, STREET_Y1 - 3.0, -0.04), (200.0, 6.0, 0.08), (0.70, 0.68, 0.64, 1.0))
    # street trees on the far sidewalk, and two cars: a Saturday morning, light traffic
    for k in range(7):
        make_broadleaf(f"Street_Tree_{k}", -42.0 + k * 14.0, STREET_Y1 - 1.0, 6.5, (0.30, 0.40, 0.24, 1.0), OAK_BARK, crown=0.36)
    make_car("Street_Car_0", -14.0, STREET_Y0 - 2.5, 4.6, (0.86, 0.86, 0.84, 1.0), along="X", z0=-0.08, background=True)
    make_car("Street_Car_1", 22.0, STREET_Y0 - 7.2, 4.8, (0.16, 0.20, 0.30, 1.0), along="X", z0=-0.08, background=True)
    # the towers across the street (their north faces toward the plaza)
    r = _rng(9796)
    x = -70.0
    k = 0
    palettes = (((0.36, 0.44, 0.48, 1.0), (0.80, 0.78, 0.72, 1.0)),
                ((0.26, 0.32, 0.36, 1.0), (0.58, 0.58, 0.58, 1.0)),
                ((0.46, 0.50, 0.50, 1.0), (0.86, 0.84, 0.78, 1.0)))
    while x < 70.0:
        w = 24.0 + r() * 10.0
        h = 55.0 + r() * 90.0
        glass, spand = palettes[k % 3]
        _curtain_tower(f"Tower_Across_{k}", x + w / 2.0, STREET_Y1 - 6.0 - 14.0, w, 28.0, h, glass, spand, faces="N")
        x += w + 5.0
        k += 1
    # the neighbours on the plaza's flanks: their walls close the plaza east and west
    for s, side in ((-1, "E"), (1, "W")):
        _curtain_tower(f"Tower_Flank_{'W' if s < 0 else 'E'}", s * 46.0, 0.0, 30.0, 56.0, 95.0 if s < 0 else 70.0,
                       palettes[1 if s < 0 else 2][0], palettes[1 if s < 0 else 2][1], faces=side)
        # their ground-floor colonnade on the plaza side
        for c in range(7):
            make_box(f"Tower_Flank_{'W' if s < 0 else 'E'}_Column_Stock_{c}", (s * 30.6, -24.0 + c * 7.0, 2.6), (0.6, 0.6, 5.2), LIMESTONE_DK)
    # behind the tower: more of downtown, so the lobby's glass never shows sky at street level
    for k2, (bx, by, w, d, h) in enumerate(((-40.0, 60.0, 30.0, 30.0, 110.0), (0.0, 70.0, 34.0, 30.0, 160.0),
                                           (42.0, 58.0, 28.0, 30.0, 90.0), (-80.0, 20.0, 30.0, 40.0, 70.0),
                                           (84.0, 16.0, 30.0, 40.0, 80.0), (-90.0, -70.0, 36.0, 30.0, 60.0),
                                           (90.0, -72.0, 36.0, 30.0, 75.0))):
        make_box(f"Downtown_Block_{k2}", (bx, by, h / 2.0), (w, d, h), palettes[k2 % 3][0])
    make_box("Ground_Far", (0.0, 0.0, -0.20), (420.0, 420.0, 0.10), (0.34, 0.33, 0.31, 1.0))


def main():
    clear_scene()
    build_lobby()
    build_front()
    build_tower()
    build_plaza()
    build_street_and_city()
    try:
        join_stock()
    except Exception as _e:
        print("[join_stock] skipped:", _e)
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                        "../../../assets/3d/locales/houston_tower_plaza.glb"))
    print(f"\n[build_houston_tower_plaza] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
