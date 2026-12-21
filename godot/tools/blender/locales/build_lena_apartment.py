"""lena_apartment — vol7's home base, rebuilt from the prose
(2026-08-03 hero-prop pass; it had shipped as a dorm room).

Canon (21 vol7 scenes): a small one-bedroom on Hemlock. The kitchen
window over the sink looks onto the alley and the Starfish Nebula
mural; the front window looks DOWN onto the street; the small round
oak table from the seventies wobbles on one leg and its four chairs
are not a matched set; the couch keeps a wool blanket folded over
its back; the chair by the window has a small wooden side table
(the Estuary 7 beat happens on it); four hooks by the door hold
four coats; the deadbolt gets locked for the first time in three
years at the end of ch7; the ceiling has three water stains Lena
refuses to paint over; the bedroom closes behind its own door.

DRAFT 4 (2026-09-17, lore/_VISUAL_PROGRAM.md §3): the primitive
upgrade — the kettle, faucet, coffee cone, grinder hopper, stove knobs,
table pedestal, side-table post and nightstand pull are lathes and
tubes; the couch and window chair are chamfered upholstery with rolled
arms on turned feet; the fridge has its seam, pull and a photo under a
magnet. D3: this home has wires — switch, outlets, and cords from the
heater, the fairy lights, the fridge and the new floor lamp (the
gooseneck the dressing pass named). Bedroom wear: her side of the bed.
The .tscn loses the dorm-era desk-lamp practical (no lamp stood there)
and gains the floor lamp, the fairy string and the alley's sodium
through the kitchen window.

DRAFT 5 targets: the bookshelf as real shelves with books of unequal
height and one lying flat; the kitchen counter's cabinet doors and a
drawer; the radiator itself under its pipe; the front window's blind;
the four chairs' woods told apart by more than colour (one with a
cushion tied on); Deck: the contact sheet's `insert easel` under
morning_bright, and whether the mural reads through the sink window.

DRAFT 5 (2026-10-09, the overnight run): THE BIGGER ROOM — 7 x 6.6 (see
the constants): the bedroom closed by its own east wall, the fridge out
of the front window, the table off the counter, the slippers inside the
bedroom. Its draft 6 targets are the old draft 5's (the bookshelf as real
shelves, the counter's cabinet doors, the radiator, the front window's
blind, the chairs' cushion) plus: the main room's new floor between the
table and the nook wants a second rug or a plant; the bedroom's empty
east half (a dresser, her clothes on the chair).

DRAFT 8 (2026-11-10): what the text names and the room lacked — the
bathroom door, the kitchen's doors and drawers and its shelf and cabinet,
the bedroom closet with the crack over it, a dresser, the sketchbook, the
boots, the apron, the unused lamp, a radiator on the pipe; one thermostat;
five of her studies pinned to the walls; the alley's wall, floor and near
wall below the kitchen window. Its draft 9 targets are in
build_draft8_2026_11's docstring.

Coordinate frame: Blender Z-up, y=0 front (Hemlock) wall with the
door, +Y into the apartment, walls x=±3.5, back wall y=6.6, ceiling
2.6 (2026-10-09: was ±2.5 and 5.0). Kitchen along the W wall; bedroom nook behind a partition at
y=3.05; front room center/east. glTF export remaps to Godot
(x, z, -y).
"""
import os, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.furniture import make_chair, make_lamp, make_bed, make_sofa
from _props.objects import make_smartphone
from _props import palette as P
from _props.geometry import (clear_scene, make_box, make_cyl, make_lathe, make_chamfer_box,
                             make_tube, make_rot_box, make_soft_box, export_glb)
from _props.views import make_view
from _props.structure import make_floor, make_wall, make_ceiling, make_window, make_wall_with_openings, make_curtains
from _props.decor import make_floor_plant, make_faded_poster
from _props.safety import make_smoke_detector
from _props.plan import shifted
from _props.charred_wood import make_hexagon

ROOM_W = 7.0; ROOM_D = 6.6; CEIL = 2.6
NOOK_WIN_X = (0.75, 2.35)                 # (2026-10-21) the couch nook's back windows
BED_WIN_X = -1.32                         # (pass 578) the bedroom's window, in the N wall over the nightstand
# THE BIGGER ROOM (2026-10-09, the overnight run; CLAUDE.md rule 5): it was
# 5 x 5 m — 25 m2 for a kitchen, a table for four, a couch nook, a window
# chair, an easel and a bedroom — the table jammed against the counter,
# the fridge standing in front of the front window, the bedroom open to
# the couch. It is 7 x 6.6 now; each group moves RIGIDLY with the old
# constants (_props/plan.py `shifted`):
#   kitchen + easel (-1, 0) · table (-0.3, +0.3) · window chair (+0.25, +0.3)
#   fridge + radiator (+1, 0) · bedroom (-1, +1.6) behind the partition at
#   y 3.6, closed now by its own east wall · couch nook (+0.3, +0.95) ·
#   the bookshelf on the E wall (+1, +0.95)
OLD_W = 5.0; OLD_D = 5.0
PAL_WALL = {"wall": (0.96, 0.86, 0.78, 1.0), "baseboard": (0.62, 0.46, 0.30, 1.0)}
COL_FLOOR = (0.74, 0.58, 0.38, 1.0); COL_SEAM = (0.42, 0.30, 0.18, 1.0)
COL_WOOD = (0.46, 0.34, 0.22, 1.0)
COL_OAK = (0.58, 0.42, 0.24, 1.0)
COL_ACCENT = (0.86, 0.62, 0.62, 1.0)
COL_GLASS = (0.45, 0.52, 0.60, 0.5)
COL_FRAME = (0.34, 0.28, 0.22, 1.0)
COL_STEEL = (0.60, 0.62, 0.63, 1.0)
COL_COUNTER = (0.52, 0.48, 0.42, 1.0)
# The four chairs are not a matched set — four different woods
CHAIR_WOODS = [(0.46, 0.34, 0.22, 1.0), (0.56, 0.44, 0.30, 1.0),
               (0.38, 0.26, 0.18, 1.0), (0.50, 0.36, 0.28, 1.0)]


def build_shell():
    make_floor("Floor", (0.0, ROOM_D/2.0, 0.0), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4,
               palette={"vinyl": COL_FLOOR, "seam": COL_SEAM})
    # (2026-10-07) Wall_W out of the loop: its window is cut
    make_wall_with_openings("Wall_W", (-ROOM_W/2.0, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y', palette=PAL_WALL, baseboard_face_sign=+1, openings=[(1.20, 1.60, 1.50, 1.30)])   # 2026-11-10 ("look at windows, if they are too small"): was 1.10 x 1.10
    make_wall("Wall_E", (+ROOM_W/2.0, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y', palette=PAL_WALL, baseboard_face_sign=-1)
    # (2026-10-21, the Deck: "interiors need more windows" / "too boxy") the
    # couch nook's back wall — the blank wall seen through the cased opening
    # from the door — opens on the back of the block: a pair of windows
    make_wall_with_openings("Wall_N", (0.0, ROOM_D, 0), length=ROOM_W+0.4, height=CEIL, axis='X', palette=PAL_WALL,
                            baseboard_face_sign=-1, openings=[(BED_WIN_X, 1.55, 0.76, 1.10), (NOOK_WIN_X[0], 1.50, 0.95, 1.30), (NOOK_WIN_X[1], 1.50, 0.95, 1.30)])
    for k, wx in enumerate(NOOK_WIN_X):
        make_window(f"Nook_Window_{k}", (wx, ROOM_D - 0.10, 1.50), width=0.95, height=1.30, see_through=True)
        make_curtains(f"Nook_Curtain_{k}", (wx, ROOM_D - 0.10, 1.50), width=0.95, height=1.30,
                      color=(0.82, 0.78, 0.66, 1.0), open_frac=0.32, drop=0.12)
    # (pass 578) THE BEDROOM'S WINDOW. "The bedroom at six was gray with the
    # rain-light, the same gray it had been every morning of the last week"
    # (vol7 ch8_monday n7): the bedroom had no window — two solid walls and a
    # partition. In the N wall east of the bed, over the nightstand, onto the
    # back of the block like the nook's pair.
    make_window("Bedroom_Window", (BED_WIN_X, ROOM_D - 0.10, 1.55), width=0.76, height=1.10, see_through=True)
    make_curtains("Bedroom_Curtain", (BED_WIN_X, ROOM_D - 0.10, 1.55), width=0.76, height=1.10,
                  color=(0.80, 0.74, 0.70, 1.0), open_frac=0.55, drop=0.10,
                  reach=(0.20, 0.10))   # (2026-12-20, fit: the E panel and the rod ran into the bedroom's E wall)
    make_wall("Wall_S_W", (-(ROOM_W/4.0+0.5), 0.0, 0), length=ROOM_W/2.0-1.0, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1)
    make_wall_with_openings("Wall_S_E", (+(ROOM_W/4.0+0.5), 0.0, 0), length=ROOM_W/2.0-1.0, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1, openings=[(2.05, 1.50, 1.60, 1.44)])   # 2026-11-10: was 1.00 x 1.20   # (2026-10-09: +0.25, clear of the fridge) cut 2026-10-07: its window was a pane on a solid wall
    make_box("Wall_S_AboveDoor", (0.0, 0.0, CEIL-0.30), (2.0, 0.20, 0.60), PAL_WALL["wall"])
    make_ceiling("Ceil", (0.0, ROOM_D/2.0, CEIL), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4, with_grid=False)
    # The front door itself, ajar-closed in the opening, with the
    # deadbolt ("She had not, in three years, locked the deadbolt")
    # east of centre so its swing (x -0.15..0.75) clears the kitchen table (2026-09-25)
    make_box("Front_Door", (0.30, 0.06, 1.02), (0.90, 0.05, 2.04), COL_WOOD)
    # the S wall's opening is x -1.0..1.0 under Wall_S_AboveDoor; the leaf
    # fills 0.9 of it — the wall closes the rest (2026-09-25: 55 cm of
    # daylight either side of the door)
    make_wall("Wall_S_DoorFill_W", (-0.575, 0.0, 0), length=0.85, height=2.0, axis='X', palette=PAL_WALL, baseboard_face_sign=+1)
    make_wall("Wall_S_DoorFill_E", (0.875, 0.0, 0), length=0.25, height=2.0, axis='X', palette=PAL_WALL, baseboard_face_sign=+1)
    make_cyl("Door_Knob", (0.34, 0.10, 1.00), 0.035, 0.04, (0.66, 0.52, 0.24, 1.0), axis='Y', segments=8)
    make_box("Deadbolt", (0.34, 0.10, 1.22), (0.06, 0.03, 0.10), (0.74, 0.60, 0.30, 1.0))
    # (2026-11-08) the entry's flush-mount: "Lena turned the deadbolt" (vol7
    # ch7, a held beat) cut to a black door 5 m from the floor lamp. The
    # tscn's Entry_Flushmount light hangs from this fixture.
    make_cyl("Entry_Flushmount_Base", (0.30, 0.90, CEIL - 0.015), 0.16, 0.03, COL_FRAME, segments=14)
    make_cyl("Entry_Flushmount_Glow", (0.30, 0.90, CEIL - 0.055), 0.13, 0.05, (1.0, 0.92, 0.74, 1.0), segments=14)
    # Four hooks — and ONE coat, hers: the row "had, in three years, never had
    # more than one coat on it at a time. Four hooks, four coats" (ch8, when
    # the three come in). (pass 403) the other three are ch8's (la_coats4).
    # (pass 605) COATS, not planks: each was one 16 cm box on hooks 20 cm apart, and
    # "she pulled on the boots and the coat" (ch8_monday n17) cut to a dark slat seen
    # edge-on. Hooks 36 cm apart; a coat is its gathered shoulders on the hook, the
    # body flaring to the hem, two hanging sleeves, the collar and the front opening.
    for i, hx in enumerate((-2.42, -2.06, -1.70, -1.34)):   # (2026-09-22: three of four hung in the door gap; Wall_S_W is x -2.5..-1.0)
        make_cyl(f"Coat_Hook_{i}", (hx, 0.10, 1.70), 0.015, 0.06, COL_FRAME, axis='Y', segments=6)
        coat_cols = [(0.30, 0.34, 0.40, 1.0), (0.44, 0.30, 0.22, 1.0),
                     (0.26, 0.36, 0.30, 1.0), (0.52, 0.44, 0.30, 1.0)]
        cc = coat_cols[i]
        dk = (cc[0] * 0.72, cc[1] * 0.72, cc[2] * 0.72, 1.0)
        CT = "__la_coats4" if i else ""
        make_chamfer_box(f"Coat_{i}_Shoulders" + CT, (hx, 0.165, 1.62), (0.26, 0.09, 0.12), cc, chamfer=0.03)
        make_chamfer_box(f"Coat_{i}_Body" + CT, (hx, 0.165, 1.27), (0.30, 0.10, 0.62), cc, chamfer=0.025)
        make_chamfer_box(f"Coat_{i}_Hem" + CT, (hx, 0.165, 0.985), (0.32, 0.105, 0.09), cc, chamfer=0.02)
        make_chamfer_box(f"Coat_{i}_Collar" + CT, (hx, 0.175, 1.70), (0.16, 0.075, 0.07), dk, chamfer=0.02)
        for se in (-1, 1):
            make_chamfer_box(f"Coat_{i}_Sleeve_{'W' if se < 0 else 'E'}" + CT, (hx + se * 0.150, 0.172, 1.30), (0.05, 0.075, 0.56), dk, chamfer=0.015)
        make_box(f"Coat_{i}_Front_Opening" + CT, (hx, 0.2165, 1.27), (0.008, 0.003, 0.60), dk)
        for bk in range(3):
            make_cyl(f"Coat_{i}_Button_{bk}" + CT, (hx + 0.022, 0.2175, 1.48 - bk * 0.17), 0.009, 0.004, (0.14, 0.13, 0.12, 1.0), axis='Y', segments=6)
    # Bedroom partition at y=3.6 (2026-10-09: 3.05 — the bedroom is 2.8 m
    # deep now) with its own door at x -1.30; west of the door the wall to
    # the W wall, east of it a mullion, then the CASED OPENING to the couch
    # nook across to the E wall's post
    PY = 3.60
    make_wall("Bedroom_Part_W", ((-ROOM_W/2.0 - 1.75) / 2.0, PY, 0), length=ROOM_W/2.0 - 1.75,
              height=CEIL, axis='X', palette=PAL_WALL)
    make_box("Bedroom_Part_E", (-0.725, PY, CEIL/2.0), (0.25, 0.16, CEIL), PAL_WALL["wall"])
    make_box("Bedroom_Part_Header", (-1.30, PY, CEIL-0.25), (0.90, 0.16, 0.50), PAL_WALL["wall"])
    # (2026-10-21) the partition west of the nook's opening runs on to the
    # kitchen's new E wall, so the kitchen does not open into the nook
    make_box("Bedroom_Part_E2", (-0.32, PY, (CEIL-0.5)/2.0), (0.56, 0.16, CEIL-0.5), PAL_WALL["wall"])
    ox0, ox1 = -0.04, ROOM_W/2.0 - 0.25
    make_box("Bedroom_Part_Header_E", ((ox0 + ox1) / 2.0, PY, CEIL-0.25), (ox1 - ox0, 0.16, 0.50), PAL_WALL["wall"])
    make_box("Bedroom_Part_Post_E", (ROOM_W/2.0 - 0.125, PY, (CEIL-0.5)/2.0), (0.25, 0.16, CEIL-0.5), PAL_WALL["wall"])
    make_box("Bedroom_Part_Casing_W", (ox0, PY, (CEIL-0.5)/2.0), (0.04, 0.20, CEIL-0.5), COL_WOOD)
    make_box("Bedroom_Part_Casing_E", (ox1, PY, (CEIL-0.5)/2.0), (0.04, 0.20, CEIL-0.5), COL_WOOD)
    make_box("Bedroom_Part_Casing_Top", ((ox0 + ox1) / 2.0, PY, CEIL-0.52), (ox1 - ox0 + 0.04, 0.20, 0.06), COL_WOOD)
    # the bedroom's EAST wall (2026-10-09): the bed and the couch nook were
    # one open room behind the partition — "the bedroom closes behind its
    # own door" — from the mullion to the N wall
    make_wall("Bedroom_Wall_E", (-0.725, (PY + 0.08 + ROOM_D - 0.10) / 2.0, 0), length=ROOM_D - 0.10 - PY - 0.08,
              height=CEIL, axis='Y', palette=PAL_WALL)
    make_box("Bedroom_Door", (-1.30, PY - 0.03, 1.02), (0.86, 0.04, 2.04), COL_WOOD)
    # THE KITCHEN'S OWN WALL (2026-10-21, the Deck: "poorly arranged"; canon:
    # "She came into the kitchen and stopped at the doorway" · "they moved
    # back to the front room"). Kitchen and front room were one floor; a
    # partition at x -0.10 now runs from the S wall (by the front door's W
    # jamb) to the bedroom partition, with a wide CASED DOORWAY in its middle
    # — the doorway Tem stops at, coming from the bedroom — through which the
    # front room still sees the table, the counter and the mural window.
    # (no N stub: the two establishes, from the nook and from the kitchen,
    # look through the doorway's N end; the bedroom partition is its N jamb)
    # (and the S stub is a pier: at 1.0 m wide it blanked the left third of
    # the establish and hid the mural window — the opening is the room's
    # edge: a pier, two casings, the header across)
    KX, KD0, KD1 = -0.10, 0.52, PY - 0.08    # the wall's line; the doorway's S and N edges
    make_box("Kitchen_Wall_S", (KX, (0.10 + KD0) / 2.0, CEIL/2.0), (0.12, KD0 - 0.10, CEIL), PAL_WALL["wall"])
    make_box("Kitchen_Wall_Header", (KX, (KD0 + KD1) / 2.0, (2.12 + CEIL) / 2.0), (0.12, KD1 - KD0, CEIL - 2.12), PAL_WALL["wall"])
    for nm, y_ in (("Kitchen_Door_Casing_S", KD0 + 0.02), ("Kitchen_Door_Casing_N", KD1 - 0.02)):
        make_box(nm, (KX, y_, 1.06), (0.16, 0.04, 2.12), COL_WOOD)
    make_box("Kitchen_Door_Casing_Top", (KX, (KD0 + KD1) / 2.0, 2.14), (0.16, KD1 - KD0, 0.04), COL_WOOD)
    for nm, y0_, y1_ in (("Kitchen_Wall_S_Base", 0.10, KD0),):
        for sg in (-1, 1):
            make_box(f"{nm}_{sg:+d}", (KX + sg * 0.066, (y0_ + y1_) / 2.0, 0.08), (0.012, y1_ - y0_, 0.16), PAL_WALL["baseboard"])
    with shifted(globals(), 0.3, 0.95, ROOM_W=OLD_W, ROOM_D=OLD_D):   # over the couch nook
        # The three ceiling water stains ("proof her upstairs neighbor's
        # bathtub leaked... painting them over would be a lie")
        for i, (sx, sy, sr) in enumerate(((0.40, 3.55, 0.22), (0.62, 3.78, 0.14), (0.48, 3.98, 0.10))):
            make_cyl(f"Ceil_Stain_{i}", (sx, sy, CEIL-0.005), sr, 0.004,
                     (0.78, 0.70, 0.58, 1.0), segments=12)


def build_kitchen():
    """W wall: counter + sink under the alley window, stove, fridge
    at the SW corner end, dish drainer, kettle, braided rug."""
    with shifted(globals(), -1.0, 0.0, ROOM_W=OLD_W, ROOM_D=OLD_D):   # the kitchen run on the W wall
        # The window over the sink → the alley + the Starfish Nebula mural
        # anchored on the wall's room face, built toward the room (2026-09-23: the glass was inside the wall)
        make_window("Kitchen_Window", (-ROOM_W/2.0 + 0.10, 1.20, 1.60), width=1.50, height=1.30, axis='Y', room_dir=+1, see_through=True)
        # the kitchen's ceiling dome over the counter run (2026-10-26: the night
        # preset lit the room from the floor lamp alone; "Lena cut more bread" at
        # past nine was a black counter) — authored in the run's shifted frame
        make_cyl("Kitchen_Ceiling_Dome_Base", (-2.10, 2.00, CEIL - 0.010), 0.14, 0.03, (0.72, 0.70, 0.66, 1.0), segments=16)
        make_lathe("Kitchen_Ceiling_Dome", (-2.10, 2.00, CEIL - 0.125), [(0.0, 0.0), (0.12, 0.0), (0.135, 0.05), (0.12, 0.09), (0.0, 0.105)],
                   (0.94, 0.92, 0.86, 1.0), segments=16)
        # Counter run (2026-09-23: the whole run — counter, sink, stove,
        # kettle, grinder — stood 10 cm inside the W wall; shifted out 0.10)
        make_box("Counter_Body", (-2.10, 1.40, 0.44), (0.60, 2.00, 0.88), COL_WOOD)
        make_box("Counter_Top", (-2.10, 1.40, 0.90), (0.64, 2.06, 0.05), COL_COUNTER)
        make_box("Sink_Bowl", (-2.14, 1.30, 0.905), (0.42, 0.44, 0.05), (0.42, 0.44, 0.45, 1.0))
        # draft 4 (2026-09-17): the faucet is a gooseneck, not a post
        make_lathe("Faucet_Base", (-2.27, 1.30, 0.93), [(0.035, 0.0), (0.03, 0.01), (0.02, 0.02), (0.02, 0.06)], COL_STEEL, segments=8)
        make_tube("Faucet", [(-2.27, 1.30, 0.98), (-2.27, 1.30, 1.16), (-2.23, 1.30, 1.22), (-2.16, 1.30, 1.22), (-2.11, 1.30, 1.17), (-2.10, 1.30, 1.12)],
                  0.014, COL_STEEL, segments=6)
        make_cyl("Faucet_Handle", (-2.27, 1.365, 1.00), 0.008, 0.06, COL_STEEL, axis='Y', segments=5)
        # Dish drainer beside the sink
        make_box("Dish_Drainer", (-2.10, 1.82, 0.945), (0.34, 0.28, 0.06), COL_STEEL)
        make_box("Drainer_Plate", (-2.10, 1.82, 1.00), (0.03, 0.20, 0.16), (0.86, 0.82, 0.74, 1.0))
        # Stove at the counter's S end, kettle on it
        make_chamfer_box("Stove_Body", (-2.08, 0.50, 0.44), (0.62, 0.62, 0.88), (0.82, 0.80, 0.76, 1.0), chamfer=0.01)
        make_box("Stove_Top", (-2.08, 0.50, 0.895), (0.60, 0.60, 0.03), (0.22, 0.22, 0.24, 1.0))
        for bi, (ox, oy) in enumerate(((-0.15, -0.15), (0.15, -0.15), (-0.15, 0.15), (0.15, 0.15))):
            make_cyl(f"Burner_{bi}", (-2.08+ox, 0.50+oy, 0.9305), 0.09, 0.01,   # (pass 386) on the top (0.925): they were inside it
                     (0.14, 0.14, 0.15, 1.0), segments=10)
        # draft 4: the stove's face — four knobs, the oven door's seam and
        # its towel bar, the kettle a turned body with a spout and bail
        for ki in range(4):
            make_lathe(f"Stove_Knob_{ki}", (-2.08 - 0.21 + ki * 0.14, 0.50 - 0.312, 0.80),
                       [(0.0, 0.0), (0.02, 0.0), (0.022, 0.012), (0.014, 0.02), (0.0, 0.02)],
                       (0.16, 0.16, 0.17, 1.0), segments=8)
        make_box("Stove_Oven_Seam", (-2.08, 0.50 - 0.312, 0.66), (0.54, 0.004, 0.006), (0.60, 0.58, 0.55, 1.0))
        make_tube("Stove_Oven_Bar", [(-2.32, 0.50 - 0.322, 0.60), (-1.84, 0.50 - 0.322, 0.60)], 0.012, COL_STEEL, segments=6)
        make_lathe("Kettle", (-1.93, 0.35, 0.91),
                   [(0.06, 0.0), (0.10, 0.02), (0.105, 0.09), (0.08, 0.14), (0.05, 0.16), (0.055, 0.175), (0.02, 0.19), (0.0, 0.19)],
                   COL_STEEL, segments=12)
        make_tube("Kettle_Spout", [(-2.02, 0.35, 0.97), (-2.06, 0.35, 1.02), (-2.08, 0.35, 1.07)], 0.012, COL_STEEL, segments=6)
        make_tube("Kettle_Handle", [(-1.87, 0.35, 1.06), (-1.86, 0.35, 1.13), (-1.93, 0.35, 1.16), (-2.00, 0.35, 1.13), (-1.99, 0.35, 1.06)],
                  0.008, (0.20, 0.18, 0.16, 1.0), segments=5)
        # Cast iron pan hanging by the stove; hand grinder + cone on top
        # flat against the wall over the stove (2026-09-23: edge-on, half in
        # the wall, and in front of the window once it showed)
        make_cyl("CastIron_Pan", (-2.385, 0.50, 1.35), 0.14, 0.03, (0.16, 0.16, 0.17, 1.0), axis='X', segments=12)
        make_tube("CastIron_Pan_Handle", [(-2.385, 0.50, 1.49), (-2.385, 0.50, 1.62)], 0.012, (0.16, 0.16, 0.17, 1.0), segments=5)
        make_chamfer_box("Coffee_Grinder", (-2.18, 2.28, 1.00), (0.10, 0.10, 0.16), COL_WOOD, chamfer=0.006)
        make_lathe("Coffee_Grinder_Hopper", (-2.18, 2.28, 1.08), [(0.03, 0.0), (0.045, 0.02), (0.045, 0.03), (0.0, 0.03)], COL_STEEL, segments=8)
        make_tube("Coffee_Grinder_Crank", [(-2.18, 2.28, 1.11), (-2.18, 2.28, 1.14), (-2.12, 2.28, 1.14), (-2.12, 2.28, 1.17)], 0.005, COL_STEEL, segments=5)
        make_lathe("Coffee_Cone", (-2.02, 2.28, 0.925), [(0.025, 0.0), (0.03, 0.005), (0.062, 0.085), (0.064, 0.09), (0.0, 0.09)],
                   (0.86, 0.82, 0.74, 1.0), segments=10)
    # Fridge ("four eggs in the carton on the second shelf") — a door seam,
    # a chamfered pull, one photo under a magnet. (2026-10-21, the Deck:
    # "poorly arranged": it stood in the FRONT ROOM's SE corner beside the
    # front window, across the apartment from the kitchen; now at the N end
    # of the kitchen run, its door to the kitchen, between the counter and
    # the bedroom partition.)
    fx, fy = -ROOM_W/2.0 + 0.11 + 0.33, 2.80
    make_chamfer_box("Fridge", (fx, fy, 0.90), (0.66, 0.66, 1.80), (0.88, 0.86, 0.82, 1.0), chamfer=0.012)
    make_box("Fridge_Door_Seam", (fx + 0.335, fy, 1.20), (0.004, 0.62, 0.006), (0.66, 0.64, 0.60, 1.0))
    make_chamfer_box("Fridge_Handle", (fx + 0.35, fy + 0.25, 1.10), (0.03, 0.04, 0.60), COL_STEEL, chamfer=0.008)
    make_box("Fridge_Photo", (fx + 0.335, fy - 0.10, 1.52), (0.003, 0.10, 0.075), (0.72, 0.66, 0.58, 1.0))
    make_cyl("Fridge_Magnet", (fx + 0.338, fy - 0.10, 1.565), 0.012, 0.004, (0.20, 0.32, 0.30, 1.0), axis='X', segments=8)
    with shifted(globals(), -1.0, 0.0, ROOM_W=OLD_W, ROOM_D=OLD_D):   # at the sink
        # Braided rag rug in front of the sink
        make_cyl("Sink_Rug", (-1.85, 1.35, 0.010), 0.42, 0.006, COL_ACCENT, segments=14)
        make_cyl("Sink_Rug_Ring", (-1.85, 1.35, 0.013), 0.30, 0.005, (0.66, 0.44, 0.40, 1.0), segments=14)


def build_kitchen_table():
    """The small round oak table from the seventies — wobble in one
    leg — and four chairs that are not a matched set. The hexagon
    gets laid out here in ch12; four people eat here in ch8."""
    with shifted(globals(), -0.3, 0.3, ROOM_W=OLD_W, ROOM_D=OLD_D):   # off the counter it was jammed against
        tx, ty = -0.80, 1.26
        # out of the door's swing (2026-09-24, the user: doorways obstructed;
        # 2026-09-25: the north chair still reached 2.44 — the door's zone
        # starts at 2.12; the south chair's back is now 2 cm off the S wall)
        make_cyl("Table_Top", (tx, ty - 0.150, 0.745), 0.55, 0.045, COL_OAK, segments=16)
        # draft 4: a seventies turned pedestal — the collar under the top,
        # the swell, the ring, the flare into the foot
        make_lathe("Table_Pedestal", (tx, ty - 0.150, 0.055),
                   [(0.11, 0.0), (0.075, 0.03), (0.065, 0.16), (0.085, 0.28), (0.065, 0.40), (0.06, 0.52),
                    (0.075, 0.58), (0.06, 0.62), (0.13, 0.665), (0.13, 0.67)],
                   COL_OAK, segments=12)
        # Four feet — one shorter: the wobble
        for fi, ang_off in enumerate(((0.30, 0.0), (-0.30, 0.0), (0.0, 0.30), (0.0, -0.30))):
            h = 0.055 if fi != 2 else 0.047   # the wobbling leg
            make_chamfer_box(f"Table_Foot_{fi}", (tx+ang_off[0], ty+ang_off[1] - 0.150, h/2.0),
                             (0.34 if ang_off[1]==0.0 else 0.10,
                              0.10 if ang_off[1]==0.0 else 0.34, h), COL_OAK, chamfer=0.012)
        # Four mismatched chairs
        # 0.78 m out, at the table (2026-09-23: at 1.0 m chair 0 stood in the counter)
        # the fourth chair sits at the NE diagonal, not east: east of the
        # table is the front door's swing (2026-09-25)
        for ci, (cx, cy) in enumerate(((tx-0.78, ty), (tx+0.55, ty+0.55), (tx, ty-0.78), (tx, ty+0.78))):
            wood = CHAIR_WOODS[ci]
            back_dx = -0.20 if cx < tx else (0.20 if cx > tx else 0.0)
            back_dy = -0.20 if cy < ty else (0.20 if cy > ty else 0.0)
            import math as _mm
            make_chair(f"KChair_{ci}", cx, cy - 0.150, yaw=_mm.atan2(back_dx, -back_dy) if (back_dx or back_dy) else 0.0, wood=wood, w=0.42)
        # (pass 494) "He took the wool sweater off and hung it over the back of
        # the kitchen chair." (vol7 ch8_kitchen n6): Kai's sweater over the
        # west chair's top rail, through supper and the night (__la_sweater)
        T = "__la_sweater"
        wool, wool_dk = (0.40, 0.52, 0.64, 1.0), (0.32, 0.42, 0.52, 1.0)
        rx, ry = tx - 0.78 - 0.185, ty - 0.150
        make_box("Kai_Sweater_Fold" + T, (rx, ry, 0.925), (0.09, 0.40, 0.04), wool)
        make_box("Kai_Sweater_Front" + T, (rx + 0.035, ry, 0.765), (0.02, 0.38, 0.30), wool)
        make_box("Kai_Sweater_Back" + T, (rx - 0.040, ry, 0.715), (0.02, 0.40, 0.40), wool)
        for sk, sy in enumerate((-0.15, 0.15)):
            make_box(f"Kai_Sweater_Sleeve_{sk}" + T, (rx - 0.058, ry + sy, 0.66), (0.02, 0.08, 0.42), wool_dk)
            make_box(f"Kai_Sweater_Cuff_{sk}" + T, (rx - 0.058, ry + sy, 0.465), (0.022, 0.082, 0.04), wool_dk)


def build_front_room():
    """Couch + wool blanket, the chair by the window with its side
    table, the front window down onto Hemlock."""
    # The front window (Wall_S_E) — "she went to the front window
    # and looked down"
    # anchored on the wall's room face, built toward the room (2026-09-23: the glass was inside the wall)
    make_window("Front_Window", (2.05, 0.10, 1.50), width=1.60, height=1.44, room_dir=+1, see_through=True)
    with shifted(globals(), 0.3, 0.95, ROOM_W=OLD_W, ROOM_D=OLD_D):   # the couch nook
        # Couch against the partition's east reach, facing south — its west
        # end at 0.17, clear of the bedroom door's swing (x to 0.08) and
        # its east end 3 cm off the shelf (2026-09-25: at 0.70 it reached -0.25)
        sx, sy = 1.12, 3.60
        # draft 5 (2026-10-21, the Deck: "still in the too boxy phase"): the
        # kit sofa — soft frame, rolled arms, two stuffed seat cushions and
        # two back cushions on turned feet (draft 4 was chamfered slabs)
        make_sofa("Couch", sx, sy + 0.01, back="+Y", w=1.92, d=0.88, seats=2,
                  color=(0.40, 0.36, 0.30, 1.0), cushion_col=(0.48, 0.44, 0.38, 1.0), leg_col=COL_WOOD,
                  arm="roll", seat_h=0.46, back_h=0.86)
        # The wool blanket, folded over the back
        # (pass 577: folded there in every view but ch3's morning, when Tem has slept under it)
        make_chamfer_box("Wool_Blanket__la_folded", (sx-0.30, sy+0.36, 0.89), (0.70, 0.24, 0.06), (0.56, 0.40, 0.30, 1.0), chamfer=0.015)
    with shifted(globals(), 0.25, 0.3, ROOM_W=OLD_W, ROOM_D=OLD_D):   # by the front window
        # The chair by the window + the small wooden side table (the
        # Estuary 7 beat happens on this table)
        wchair = (0.36, 0.42, 0.38, 1.0)
        wchair_dk = (0.33, 0.38, 0.34, 1.0)
        for fi, (fx, fy) in enumerate(((1.40, 1.30), (2.00, 1.30), (1.40, 1.90), (2.00, 1.90))):
            make_lathe(f"WChair_Foot_{fi}", (fx, fy, 0.0), [(0.03, 0.0), (0.035, 0.03), (0.025, 0.06), (0.03, 0.09)], COL_WOOD, segments=8)
        make_chamfer_box("WChair_Base", (1.70, 1.60, 0.27), (0.72, 0.72, 0.36), wchair, chamfer=0.03)
        make_chamfer_box("WChair_Cushion", (1.70, 1.56, 0.485), (0.52, 0.50, 0.07), wchair, chamfer=0.025)
        make_chamfer_box("WChair_Back", (1.70, 1.94, 0.66), (0.72, 0.20, 0.62), wchair_dk, chamfer=0.04)
        for ax in (1.36, 2.04):
            make_chamfer_box(f"WChair_Arm_{ax:.2f}", (ax, 1.60, 0.52), (0.14, 0.70, 0.36), wchair_dk, chamfer=0.03)
            make_cyl(f"WChair_ArmRoll_{ax:.2f}", (ax, 1.56, 0.68), 0.068, 0.58, wchair_dk, axis='Y', segments=10)
        make_cyl("Side_Table_Top", (1.40, 0.95, 0.52), 0.28, 0.04, COL_WOOD, segments=12)
        make_lathe("Side_Table_Post", (1.40, 0.95, 0.0),
                   [(0.14, 0.0), (0.12, 0.025), (0.05, 0.045), (0.04, 0.16), (0.055, 0.24), (0.035, 0.34), (0.045, 0.46), (0.07, 0.50)],
                   COL_WOOD, segments=10)
    with shifted(globals(), 1.0, 0.0, ROOM_W=OLD_W, ROOM_D=OLD_D):   # the SE corner
        # Radiator pipe in the SE corner (the one that clicks)
        make_cyl("Radiator_Pipe", (2.38, 0.25, 1.30), 0.04, 2.55, (0.60, 0.56, 0.50, 1.0), segments=8)


def build_bedroom():
    """Behind the partition: the bed (kept from the old build), the
    nightstand, the thermostat that reads 61, two posters."""
    with shifted(globals(), -1.0, 1.6, ROOM_W=OLD_W, ROOM_D=OLD_D):   # behind the partition, against the W and N walls
        # The bed is 1.94 long and the bedroom is 1.95 deep behind
        # the y=3.05 partition — at ROOM_D-1.15 its footboard
        # crossed into the partition. Pushed to the north wall.
        # 2026-09-25: at bx -1.0 the bed's foot stood across the bedroom
        # door's swing; against the W wall now (its east edge at -0.75 is
        # the partition's end, where the door opening starts)
        bx, by = -1.5, ROOM_D - 1.15   # (2026-10-09: the bed's head and headboard stood 8 cm into the N wall)
        # the shared bed, rose duvet made up (2026-09-07); her head- and footboards stay
        make_bed("Bed", bx, by, head="+Y", w=1.50, d=1.94, style="frame",
                 frame_col=(0.42, 0.30, 0.20, 1.0), mattress_col=(0.92, 0.86, 0.78, 1.0),
                 blanket_col=(0.72, 0.46, 0.52, 1.0), pillow_col=(0.98, 0.94, 0.90, 1.0), pillows=2, made=True, headboard=False,
                 blanket=False)
        # (pass 578) THE BED'S COVERS ARE A STATE. Three chapters open in this
        # bed (ch3_apartment n5, ch8_monday n6-11, interlude ii) and played on
        # the front room, over a bed made up with its duvet folded to the foot.
        #   la_made   every view of the front room: the rose duvet made up
        #             (the same four parts make_bed laid, to the millimetre)
        #   lb_slept  the two bedroom views: the duvet slept under, turned
        #             back on Lena's side (the east: "Her sketchbook is on the
        #             bedside table", and the nightstand stands east)
        #   lena_apartment_bedroom_tem  Monday: "Tem on her back beside her
        #             ... The wool blanket pulled up to Tem's collarbone" —
        #             the wool blanket off the couch, over a sleeper's length
        #             on the west side. The bedding, not a body: the cast is
        #             the portraits', and her hair and skin are theirs.
        rose, rose_lt = (0.72, 0.46, 0.52, 1.0), (0.84, 0.70, 0.72, 1.0)
        top_ = 0.55
        M = "__la_made"
        make_soft_box("Bed_Blanket" + M, (bx, by - 0.34, top_ + 0.02), (1.44, 1.08, 0.04), rose, round=0.35, puff=0.4)
        make_cyl("Bed_Blanket_Roll" + M, (bx, by + 0.23, top_ + 0.06), 0.035, 1.42, rose, axis='X', segments=8)
        for sgn in (-1, 1):
            make_soft_box(f"Bed_Blanket_Drop_{sgn:+d}" + M, (bx + sgn * 0.725, by - 0.34, top_ - 0.084), (0.03, 1.08, 0.19), rose, round=0.4)
        #   lena_apartment_bedroom_night  ch3_studio n67, two-something: she
        #             is IN it — the duvet over both sides, her length under
        #             it on the east (lb_bed: the west half, all three views)
        Z = "__lb_slept"
        make_soft_box("Bed_Duvet_West__lb_bed", (bx - 0.26, by - 0.20, top_ + 0.025), (0.92, 1.38, 0.05), rose, round=0.35, puff=0.4)
        N_ = "__lena_apartment_bedroom_night"
        make_soft_box("Bed_Duvet_East" + N_, (bx + 0.46, by - 0.20, top_ + 0.025), (0.52, 1.38, 0.05), rose, round=0.35, puff=0.3)
        make_soft_box("Bed_Duvet_East_Length" + N_, (bx + 0.44, by - 0.22, top_ + 0.105), (0.40, 1.26, 0.14), rose, round=0.55, puff=0.2)
        make_soft_box("Bed_Duvet_Drop_E" + N_, (bx + 0.725, by - 0.20, top_ - 0.084), (0.03, 1.38, 0.19), rose, round=0.4)
        # her side thrown back toward the foot: the doubled band, lining up, and its rolled lip
        make_soft_box("Bed_Duvet_East_Foot" + Z, (bx + 0.46, by - 0.495, top_ + 0.025), (0.52, 0.79, 0.05), rose, round=0.35, puff=0.3)
        make_soft_box("Bed_Duvet_East_Fold" + Z, (bx + 0.46, by - 0.24, top_ + 0.085), (0.52, 0.30, 0.07), rose_lt, round=0.5, puff=0.2)
        make_cyl("Bed_Duvet_East_Fold_Lip" + Z, (bx + 0.46, by - 0.09, top_ + 0.085), 0.040, 0.50, rose, axis='X', segments=8)
        make_soft_box("Bed_Duvet_Drop_W__lb_bed", (bx - 0.725, by - 0.20, top_ - 0.084), (0.03, 1.38, 0.19), rose, round=0.4)
        make_soft_box("Bed_Duvet_Drop_E" + Z, (bx + 0.725, by - 0.495, top_ - 0.084), (0.03, 0.79, 0.19), rose, round=0.4)
        W = "__lb_tem"   # (pass 635) group: bedroom_tem + its night twin (Background3D.VIEW_GROUPS)
        wool, wool_dk = (0.56, 0.40, 0.30, 1.0), (0.48, 0.33, 0.25, 1.0)
        # (its top edge stops at the pillow's foot: "pulled up to Tem's collarbone")
        make_soft_box("Bed_Wool_Blanket" + W, (bx - 0.34, by - 0.24, top_ + 0.068), (0.80, 1.30, 0.036), wool, round=0.3, puff=0.3)
        make_soft_box("Bed_Wool_Blanket_Length" + W, (bx - 0.36, by - 0.22, top_ + 0.13), (0.42, 1.24, 0.15), wool, round=0.55, puff=0.2)
        make_soft_box("Bed_Wool_Blanket_Feet" + W, (bx - 0.36, by - 0.80, top_ + 0.165), (0.26, 0.16, 0.10), wool, round=0.6)
        make_cyl("Bed_Wool_Blanket_Hem" + W, (bx - 0.34, by + 0.41, top_ + 0.10), 0.022, 0.78, wool_dk, axis='X', segments=8)
        make_chamfer_box("Bed_Headboard", (bx, by+1.01, 0.66), (1.54, 0.08, 0.66), (0.40, 0.28, 0.18, 1.0), chamfer=0.012)
        make_chamfer_box("Bed_Footboard", (bx, by-0.98, 0.42), (1.54, 0.08, 0.34), (0.40, 0.28, 0.18, 1.0), chamfer=0.012)
        # (pass 403) no charcoal on the duvet: interlude ii — "Her thigh has
        # charcoal on it in the shape of three letters … There is no charcoal
        # in the apartment." The letters are on HER, from nowhere; residue here
        # was charcoal in the apartment.
        make_chamfer_box("Nightstand", (bx+0.95, by+0.7, 0.30), (0.42, 0.42, 0.60), COL_WOOD, chamfer=0.01)
        make_box("Nightstand_Drawer_Seam", (bx+0.95, by+0.7-0.212, 0.44), (0.34, 0.004, 0.006), (0.34, 0.24, 0.16, 1.0))
        make_lathe("Nightstand_Pull", (bx+0.95, by+0.7-0.215, 0.36), [(0.0, 0.0), (0.012, 0.0), (0.014, 0.01), (0.008, 0.02), (0.0, 0.02)],
                   (0.66, 0.52, 0.24, 1.0), segments=8)
        make_box("Clock", (bx+0.95, by+0.7, 0.66), (0.16, 0.10, 0.10), P.METAL_BLACK)
        # Thermostat above the bed (reads 61)
        # (pass 473) "The thermostat above the bed read sixty-one" (ch3_apartment
        # n5): a beige box. The round dial thermostat on its wall plate, the
        # ring, the small display — its "61" a Label3D in lena_apartment.tscn
        # (Thermostat_Reading)
        make_box("Thermostat_Plate", (bx, ROOM_D-0.11, 1.85), (0.13, 0.02, 0.13), (0.86, 0.84, 0.80, 1.0))
        make_cyl("Thermostat", (bx, ROOM_D-0.135, 1.85), 0.050, 0.03, (0.90, 0.88, 0.84, 1.0), axis='Y', segments=20)
        make_cyl("Thermostat_Ring", (bx, ROOM_D-0.153, 1.85), 0.044, 0.006, (0.70, 0.68, 0.64, 1.0), axis='Y', segments=20)
        make_box("Thermostat_Display", (bx, ROOM_D-0.157, 1.862), (0.044, 0.004, 0.022), (0.16, 0.20, 0.18, 1.0))
    with shifted(globals(), -1.0, 0.55, ROOM_W=OLD_W, ROOM_D=OLD_D):   # by the bedroom door
        # The small side table just OUTSIDE the bedroom door (Kai's cup)
        make_box("Hall_Table", (-1.05, 2.78, 0.34), (0.36, 0.30, 0.68), COL_WOOD)   # west of the door, on the partition (2026-09-25: it stood in the door's swing)
    with shifted(globals(), -1.0, 1.6, ROOM_W=OLD_W, ROOM_D=OLD_D):   # the bedroom's W wall
        # Posters on the W wall, bedroom side
        for pi, py in enumerate((3.55, 4.35)):
            make_faded_poster(f"Poster_W_{pi}", (-ROOM_W/2.0+0.05 + 0.0535, py, 1.50), into_room=+1)
    with shifted(globals(), 0.0, 0.55, ROOM_W=OLD_W, ROOM_D=OLD_D):   # by the nook's opening
        # Space heater by the bedroom doorway
        make_chamfer_box("Space_Heater", (1.05, 2.90, 0.18), (0.30, 0.16, 0.36), (0.80, 0.78, 0.74, 1.0), chamfer=0.01)
        make_box("Heater_Grille", (1.05, 3.00, 0.18), (0.24, 0.02, 0.26), (0.94, 0.60, 0.34, 1.0))
        for si in range(5):
            make_box(f"Heater_Grille_Slat_{si}", (1.05, 3.012, 0.08 + si * 0.05), (0.24, 0.004, 0.012), (0.72, 0.70, 0.66, 1.0))
        make_lathe("Space_Heater_Dial", (1.05 + 0.10, 2.90 - 0.085, 0.30), [(0.0, 0.0), (0.02, 0.0), (0.02, 0.01), (0.0, 0.01)],
                   (0.30, 0.30, 0.32, 1.0), segments=8)


def build_dressing():
    """Bookshelf, plant, string lights, center rug — the parts of
    the old build the prose supports, kept."""
    BOOK_COLS = [(0.62, 0.24, 0.24, 1.0), (0.24, 0.42, 0.52, 1.0),
                 (0.72, 0.62, 0.30, 1.0), (0.30, 0.46, 0.34, 1.0)]
    with shifted(globals(), 1.0, 0.95, ROOM_W=OLD_W, ROOM_D=OLD_D):   # the nook's E wall
        shx = ROOM_W/2.0 - 0.25   # against the E wall face (2026-09-23: 5 cm into it)
        # (2026-10-09) a CARCASS — back, sides, top, four boards — not a
        # solid box: the 24 books stood INSIDE it, so the shelf read as a
        # plain block. Books of unequal height, one lying flat (draft-5 target).
        make_box("Shelf_Back", (shx+0.14, ROOM_D-1.2, 0.90), (0.02, 1.00, 1.80), COL_WOOD)
        for e, sy in (("S", ROOM_D-1.69), ("N", ROOM_D-0.71)):
            make_box(f"Shelf_Side_{e}", (shx, sy, 0.90), (0.30, 0.02, 1.80), COL_WOOD)
        make_box("Shelf_Top", (shx, ROOM_D-1.2, 1.79), (0.30, 1.00, 0.02), COL_WOOD)
        heights = (0.26, 0.22, 0.25, 0.20, 0.24, 0.27)
        for r in range(4):
            zb = 0.21 + r * 0.42
            make_box(f"Shelf_Board_{r}", (shx, ROOM_D-1.2, zb), (0.28, 0.96, 0.02), COL_WOOD)
            for c in range(6):
                if r == 3 and c >= 4:
                    continue
                hb = heights[(r * 2 + c) % 6]
                make_box(f"Shelf_Book_{r}_{c}", (shx-0.03, ROOM_D-1.62+c*0.15, zb + 0.01 + hb/2.0),
                         (0.22, 0.12, hb), BOOK_COLS[(r+c) % 4])
        make_box("Shelf_Book_Flat", (shx-0.03, ROOM_D-0.92, 0.21 + 3*0.42 + 0.01 + 0.025), (0.22, 0.26, 0.05), BOOK_COLS[1])
    with shifted(globals(), 0.3, 0.95, ROOM_W=OLD_W, ROOM_D=OLD_D):   # the nook
        make_floor_plant("Plant", (1.60, ROOM_D-0.45, 0.0),   # NE corner, west of the shelf (2026-09-25: the bed moved onto its old spot)
                         palette={"leaf": (0.36, 0.48, 0.30, 1.0), "pot": (0.66, 0.40, 0.26, 1.0)})
    with shifted(globals(), 1.4, 1.6, ROOM_W=OLD_W, ROOM_D=OLD_D):   # over the nook, on the N wall (the bedroom wall would cut the old run)
        for i in range(9):
            make_cyl(f"Fairy_{i}", (-1.6+i*0.4, ROOM_D-0.08, 2.10), 0.03, 0.03,
                     (1.0, 0.82, 0.5, 1.0), segments=6)
    make_cyl("Rug", (0.8, 2.5, 0.012), 0.95, 0.005, COL_ACCENT)   # (2026-10-09: the floor's widened middle)
    # No fluorescents: this home lights by kettle, gooseneck and the
    # laundromat's orange spill (mood strata carry the rest)
    make_smoke_detector("Smoke", (0.9, ROOM_D/2.0, CEIL))


def build_canvas_2026_08():
    """LENA'S WORKING CANVAS (shot_marker_audit --props, 2026-08-12):
    [shot:insert canvas] fires on this locale and there was no canvas
    — she is the volume's zine artist and her apartment had nothing
    of her work in it.

    An A-frame easel in the light of the west window with a
    half-finished board on it: gessoed ground, a blocked-in shape,
    and the edge she has not decided about yet. Paint is stacked
    where a working painter stacks it — on the floor beside the
    easel, not in a tidy box.
    """
    # (2026-10-21) the easel moves to the front room's SE corner, in the
    # front window's light where the fridge stood (beside "the radiator pipe
    # in the corner"); at the kitchen's N end it crowded the counter
    with shifted(globals(), 4.5, -0.85, ROOM_W=OLD_W, ROOM_D=OLD_D):   # the front window's light
        pine = (0.68, 0.56, 0.38, 1.0)
        pine_dk = (0.52, 0.42, 0.28, 1.0)
        gesso = (0.90, 0.88, 0.82, 1.0)
        block = (0.36, 0.46, 0.52, 1.0)      # the blocked-in shape
        block_dk = (0.24, 0.32, 0.40, 1.0)
        ex, ey = -1.45, 2.35                 # in the west window's light, clear of the counter (2026-09-23: a leg through its top)
        # Easel: two front legs splayed, one back leg, a mast, a tray
        for sgn in (-1, 1):
            make_box("Easel_Leg_%d" % sgn, (ex + sgn * 0.30, ey - 0.10, 0.72),
                     (0.045, 0.045, 1.44), pine)
        make_box("Easel_BackLeg", (ex, ey + 0.34, 0.70),
                 (0.045, 0.045, 1.40), pine_dk)
        make_box("Easel_Mast", (ex, ey - 0.10, 1.05), (0.05, 0.05, 0.90), pine)
        make_box("Easel_Tray", (ex, ey - 0.16, 0.86), (0.72, 0.09, 0.035), pine_dk)
        make_box("Easel_TrayLip", (ex, ey - 0.20, 0.885), (0.72, 0.018, 0.030), pine)
        # The board on the tray, leaning back with the mast
        make_box("Canvas_Board", (ex, ey - 0.09, 1.20), (0.60, 0.022, 0.72), gesso)
        make_box("Canvas_Edge_T", (ex, ey - 0.10, 1.555), (0.62, 0.030, 0.028), pine_dk)
        make_box("Canvas_Edge_B", (ex, ey - 0.10, 0.845), (0.62, 0.030, 0.028), pine_dk)
        # What is ON it: a blocked-in headland shape, unfinished at the
        # right edge — the painting is in progress, which is the point.
        make_box("Canvas_Block", (ex - 0.09, ey - 0.102, 1.13),
                 (0.34, 0.004, 0.40), block)
        make_box("Canvas_Block_Dk", (ex - 0.14, ey - 0.104, 1.01),
                 (0.22, 0.004, 0.16), block_dk)
        make_box("Canvas_Horizon", (ex, ey - 0.104, 1.28),
                 (0.56, 0.004, 0.012), block_dk)
        # Brushes in a jar on the tray + a rag over the tray lip
        make_cyl("Canvas_Jar", (ex + 0.24, ey - 0.15, 0.945),
                 0.045, 0.13, (0.72, 0.76, 0.74, 0.65), segments=10)
        for bi, bo in enumerate((-0.012, 0.0, 0.014)):
            make_cyl("Canvas_Brush_%d" % bi, (ex + 0.24 + bo, ey - 0.15, 1.055),
                     0.006, 0.20, (0.62, 0.50, 0.32, 1.0), segments=6)
        make_box("Canvas_Rag", (ex - 0.26, ey - 0.20, 0.865),
                 (0.16, 0.05, 0.10), (0.74, 0.70, 0.62, 1.0))
        # Paint tubes stacked on the floor where a working painter keeps
        # them — squeezed flat, capped, not in a box.
        for ti, (tx2, ty2, col) in enumerate((
                (ex - 0.34, ey - 0.30, (0.72, 0.24, 0.20, 1.0)),
                (ex - 0.28, ey - 0.36, (0.24, 0.34, 0.52, 1.0)),
                (ex - 0.38, ey - 0.40, (0.86, 0.80, 0.42, 1.0)),
                (ex - 0.24, ey - 0.28, (0.30, 0.36, 0.28, 1.0)))):
            make_cyl("Canvas_Tube_%d" % ti, (tx2, ty2, 0.022),
                     0.018, 0.11, col, segments=6, axis='Y')
            make_cyl("Canvas_TubeCap_%d" % ti, (tx2, ty2 - 0.062, 0.022),
                     0.012, 0.02, (0.30, 0.30, 0.32, 1.0), segments=6, axis='Y')
        # A finished board leaning face-in against the wall — the ones
        # she is not looking at today.


    # the finished boards lean face-in against the S wall by the easel, on
    # the floor (2026-10-21: they leaned on the old corner's wall)
    make_box("Canvas_Stack_A", (2.95, 0.125, 0.34), (0.52, 0.030, 0.68), (0.52, 0.42, 0.28, 1.0))
    make_box("Canvas_Stack_B", (2.92, 0.155, 0.30), (0.44, 0.026, 0.60), (0.90, 0.88, 0.82, 1.0))

def build_starfish_nebula_2026_08():
    """THE STARFISH NEBULA AND THE FOUR PATCHES (--props, 2026-08).

    Canon: "She sat at the kitchen table with the cup and looked
    through the window at the alley and at the Starfish Nebula and
    at the four patches and did not, this evening, do anything
    about any of it." The mural is on the alley wall OUTSIDE her
    kitchen window (west, x = -2.5); somebody painted over parts of
    it in four rectangles of almost-but-not-the-mural's color, and
    the patches are the wound the chapter keeps touching.
    """
    wx = -ROOM_W/2.0 - 2.6           # the alley wall, 2.6m across
    brick = (0.44, 0.30, 0.24, 1.0)
    deep = (0.13, 0.10, 0.26, 1.0)   # nebula ground
    violet = (0.34, 0.20, 0.46, 1.0)
    teal = (0.16, 0.38, 0.44, 1.0)
    rose = (0.62, 0.32, 0.42, 1.0)
    star = (0.88, 0.84, 0.66, 1.0)
    patch = (0.41, 0.33, 0.28, 1.0)  # almost the brick, not quite
    # The wall itself, running past the window frame both ways.
    # (2026-11-10, EDGES) The apartment is upstairs ("He went up the stairs.
    # He knocked.") and the wall stopped at the apartment's floor level, 6.5 m
    # long: from the sink the eye went under it and round it into the void.
    # It is the building opposite now — from the alley's floor, 3.2 m down,
    # to a storey above the window, north to the back of the block — and the
    # alley has a floor and Lena's own building a wall below her window.
    # (The alley opens on Hemlock at y 0: nothing of it runs south into the
    # street the front window looks down on.)
    make_box("Nebula_AlleyWall", (wx, 5.475, 0.70), (0.15, 14.85, 8.2), brick)          # y -1.95 .. 12.9
    make_box("Alley_Floor", ((wx + (-ROOM_W/2.0 - 0.10)) / 2.0, 6.45, -3.225), (2.6, 12.9, 0.05), (0.26, 0.26, 0.27, 1.0))
    make_box("Alley_NearWall", (-ROOM_W/2.0 - 0.16, 6.45, -1.72), (0.10, 12.9, 3.36), (0.40, 0.28, 0.23, 1.0))
    make_box("Alley_Floor_Runnel", (wx + 1.30, 6.45, -3.197), (0.22, 12.9, 0.006), (0.18, 0.18, 0.20, 1.0))   # the wet centre drain line
    # The mural ground and its bands, proud of the wall by paint.
    make_box("Nebula_Ground", (wx + 0.083, 1.30, 1.70), (0.012, 3.6, 2.2), deep)
    make_box("Nebula_Band_Violet", (wx + 0.090, 0.75, 1.95), (0.010, 1.9, 0.85), violet)
    make_box("Nebula_Band_Teal", (wx + 0.090, 1.95, 1.45), (0.010, 1.7, 0.95), teal)
    make_box("Nebula_Band_Rose", (wx + 0.095, 1.35, 2.25), (0.008, 1.2, 0.55), rose)
    # The starfish: a center and five arms, staggered boxes.
    make_box("Nebula_Star_Core", (wx + 0.100, 1.30, 1.75), (0.007, 0.34, 0.34), star)
    for ai, (dy, dz, w, h) in enumerate((
            (0.0, 0.42, 0.16, 0.55), (0.40, 0.16, 0.48, 0.16),
            (-0.40, 0.16, 0.48, 0.16), (0.26, -0.34, 0.20, 0.48),
            (-0.26, -0.34, 0.20, 0.48))):
        make_box("Nebula_Star_Arm_%d" % ai,
                 (wx + 0.100, 1.30 + dy, 1.75 + dz), (0.007, w, h), star)
    # THE FOUR PATCHES · rectangles of almost-right paint, each a
    # little differently wrong, one visibly newer than the rest.
    for pi, (py, pz, w, h, col) in enumerate((
            (0.55, 2.30, 0.55, 0.40, patch),
            (2.30, 1.15, 0.48, 0.55, (0.38, 0.31, 0.27, 1.0)),
            (1.85, 2.35, 0.40, 0.35, (0.44, 0.35, 0.29, 1.0)),
            (0.85, 0.95, 0.50, 0.45, (0.48, 0.38, 0.31, 1.0)))):
        make_box("Nebula_Patch_%d" % (pi + 1), (wx + 0.105, py, pz),
                 (0.006, w, h), col)


def build_wear_personality_2026_08():
    """WHOSE FEET, WHOSE SPILLS (wear-personality pass 2, 2026-08-19).

    Lena's wear against Olaf's: the cabin remembers one man's
    decades; this apartment remembers three years of ONE woman who
    makes things, keeps the heat at sixty-one, and suddenly hosts
    three guests. Her wear is pigment and coffee; the crowding is
    too new to mark the floor, so it shows in the OBJECTS instead
    (a flattened cushion, a folded floor blanket).
    """
    import _props.detail as _det   # module lookups, so `shifted` can wrap them (2026-10-09)
    floor_dk = (0.33, 0.29, 0.24, 1.0)
    coffee = (0.36, 0.25, 0.15, 1.0)
    # ── HER THREE YEARS ────────────────────────────────────────
    # One narrow path: door → kitchen → the easel light → bedroom.
    # A person alone walks a thinner line than a family.
    _det.make_traffic_wear("Wear_Lena_Path",
                      [(0.5, 0.8), (-0.4, 2.3), (-1.9, 2.6), (-2.4, 2.4)],   # (2026-10-09: door, round the table, to the easel)
                      width=0.38, tint=floor_dk)
    _det.make_traffic_wear("Wear_Lena_Path_Bed",
                      [(-1.9, 2.6), (-1.4, 3.0), (-1.3, 3.45)],   # to the bedroom door
                      width=0.34, tint=floor_dk)
    with shifted(globals(), -1.0, 0.0, ROOM_W=OLD_W, ROOM_D=OLD_D):   # the counter and the easel
        # THE CONE AND THE KETTLE · she "worked the cone and the
        # kettle" — the cone lives at one spot on the counter: a ring
        # of rings, and a drip line down the counter face.
        for ri, (rx, ry, rr) in enumerate(((-2.14, 1.02, 0.055), (-2.24, 1.10, 0.045),
                                           (-2.18, 0.94, 0.038))):
            make_cyl("Wear_ConeRing_%d" % ri, (rx, ry, 0.928), rr, 0.003, coffee, segments=8)
        _det.make_scuff_band("Wear_Counter_Drip", (-1.86, 1.05), 0.5, axis='Y',
                        height=0.14, band_z=0.62, tint=(0.30, 0.22, 0.14, 1.0))
    with shifted(globals(), 4.5, -0.85, ROOM_W=OLD_W, ROOM_D=OLD_D):   # with the easel (2026-10-21)
        # ── THE ARTIST'S FLOOR · around the easel (-1.72, 2.35) ──
        # Paint lands where work happens: a constellation of small
        # hard-edged drips in HER palette (the nebula's colors — she
        # mixes what she paints with), plus one solvent bloom.
        for di, (dx, dy, dr, col) in enumerate((
                (-1.45, 2.05, 0.030, (0.34, 0.20, 0.46, 1.0)),
                (-1.95, 2.10, 0.024, (0.16, 0.38, 0.44, 1.0)),
                (-1.60, 2.62, 0.036, (0.62, 0.32, 0.42, 1.0)),
                (-2.05, 2.50, 0.020, (0.88, 0.84, 0.66, 1.0)),
                (-1.30, 2.40, 0.026, (0.13, 0.10, 0.26, 1.0)))):
            make_cyl("Wear_PaintDrip_%d" % di, (dx, dy, 0.007), dr, 0.004, col, segments=6)
        _det.make_floor_stain("Wear_SolventBloom", (-1.80, 2.75), radius=0.14,
                         tint=(0.38, 0.35, 0.30, 1.0), segments=9)
    # (pass 403) no charcoal smudge on the wall: "There is no charcoal in the
    # apartment" (interlude ii).
    # ── SIXTY-ONE DEGREES ──────────────────────────────────────
    # The thermostat reads what it reads; the draft towel at the
    # door base is how a cold apartment answers its own door.
    # (2026-11-10) the second thermostat that stood on the front room's E wall
    # is gone: "The thermostat above the bed read sixty-one" (ch3) — there is
    # one, in the bedroom, and the `insert thermostat` marker frames it now.
    make_box("Wear_DraftTowel", (0.60, 0.14, 0.035), (0.85, 0.14, 0.07),
             (0.55, 0.50, 0.42, 1.0))
    # ── THE CROWDING (weeks, so: objects, not floor) ───────────
    with shifted(globals(), 0.3, 0.95, ROOM_W=OLD_W, ROOM_D=OLD_D):   # the couch
        # Finn's end of the couch: one cushion sits lower and prouder
        # at the front edge than its twin.
        # (couch sits at (1.12, 3.60) since 2026-09-25; first placement floated in front
        # of it and hit the partition — the flat sits ON Finn's cushion)
        make_box("Wear_Cushion_Flat", (0.67, 3.51, 0.545), (0.74, 0.58, 0.030),
                 (0.45, 0.41, 0.35, 1.0))
    with shifted(globals(), 0.6, 0.55, ROOM_W=OLD_W, ROOM_D=OLD_D):   # by the nook's opening
        # Kai's floor bed, folded by the couch arm — ch10's morning only
        # (pass 403): he "had not, in three years, slept on the floor" before.
        make_box("Wear_FloorBed_Folded__lena_apartment_night_ch10", (1.55, 2.55, 0.09), (0.55, 0.42, 0.18),
                 (0.50, 0.44, 0.36, 1.0))
        make_box("Wear_FloorBed_Pillow__lena_apartment_night_ch10", (1.55, 2.55, 0.225), (0.42, 0.30, 0.09),
                 (0.82, 0.78, 0.70, 1.0))
    # (pass 484) KAI'S FLOOR BED, LAID OUT — ch10 from waking until "He stood
    # up. He folded the blanket" (n18): "He had put the braided rag rug from
    # in front of the sink under his hip and a rolled-up sweater under his
    # neck and the wool blanket Lena had pulled from the closet over the rest
    # of him." In front of the couch, along it. The ch10_floor view strips
    # the sink's rug (it is here).
    T = "__lena_apartment_night_ch10_floor"
    make_cyl("Kai_Floorbed_Rug" + T, (1.62, 3.18, 0.006), 0.42, 0.006, COL_ACCENT, segments=14)
    make_cyl("Kai_Floorbed_Rug_Ring" + T, (1.62, 3.18, 0.0105), 0.30, 0.005, (0.66, 0.44, 0.40, 1.0), segments=14)
    wool, wool_dk = (0.80, 0.74, 0.62, 1.0), (0.70, 0.64, 0.52, 1.0)   # oatmeal wool: the dark one vanished on the floor
    from _props.geometry import make_rot_box as _mrb
    _mrb("Kai_Floorbed_Blanket" + T, (1.78, 3.22, 0.030), (1.30, 0.95, 0.020), wool, yaw=0.06)
    _mrb("Kai_Floorbed_Blanket_Turned" + T, (1.20, 3.10, 0.048), (0.42, 0.98, 0.022), wool_dk, yaw=0.10)   # thrown back at the head end
    _mrb("Kai_Floorbed_Blanket_Ruck" + T, (2.20, 3.26, 0.050), (0.30, 0.80, 0.026), wool_dk, yaw=0.04)
    for k in range(3):
        _mrb(f"Kai_Floorbed_Blanket_Stripe_{k}" + T, (1.62 + k * 0.34, 3.22, 0.041), (0.04, 0.92, 0.002), (0.62, 0.20, 0.18, 1.0), yaw=0.06)
    make_cyl("Kai_Floorbed_Sweater" + T, (0.78, 3.14, 0.075), 0.075, 0.46, (0.40, 0.52, 0.64, 1.0), segments=10, axis='Y')


def build_hero_props_2026_09():
    """HERO PROPS FOR THE BLIND CUES (shot_marker_audit, 2026-09-01).

    Nine distinct insert cues fire on this locale with no marker and
    (for most) no geometry. The apartment is where vol7 keeps its
    smallest, heaviest objects, and none of them were in the room:

    - THE ESTUARY 7 STICK (ch7/ch8 six-oclock): "she had pulled the
      Estuary 7 stick out of her inside coat pocket and set it on
      the small wooden side table by the chair" — the waxed-paper
      sleeve, the stick's end proud of it, Ines Rocha's white label.
    - THE HEXAGON (ch12_lena): "He laid the eight pieces on her
      kitchen table in the configuration he had assembled them in:
      six in the ring, the cedar face in the center, the AR I A
      piece beside." Cloth, ring, face, ARIA piece — and THE EIGHTH
      PIECE ("She picked up the eighth piece. She held it in her
      palm") as its own palm-sized cedar block on the cloth.
    - THE LETTER TO JORGEN (ch6 sunday/cale_opening): "a sheet of
      paper and a pen the ink in which had dried. She got up and
      found another. She came back and wrote Jorgen at the top of
      the page" — sheet, the dead pen, the second pen, the cup.
      One prop serves both the paper and letter cues.
    - LENA'S PHONE (ch6): Tem's twelve-fourteen message.
    - THE BREAD (ch7 six-oclock): "the sound in the apartment was
      Kai cutting bread on the small wooden board" — board, loaf,
      cut slice, knife, at the counter.
    - THE BOWL (ch8 the_table): "She pushed the bowl an inch away
      from her" — one bowl at the east place, an inch off true.
    (The deadbolt cue aims at the Deadbolt the 2026-08 pass built.)

    Draft note: this is co-staging — ch6, ch7, ch8 and ch12 objects
    share one tabletop, separated so nothing clips. Draft N+1 could
    key hero props to chapter flags the way the mural patch states
    would want, once locales know which scene is looking at them.
    """
    waxpaper = (0.88, 0.84, 0.72, 1.0)
    cedar = (0.55, 0.38, 0.26, 1.0)
    cedar_dk = (0.44, 0.30, 0.20, 1.0)
    cloth_col = (0.78, 0.74, 0.64, 1.0)
    paper_col = (0.94, 0.92, 0.86, 1.0)

    with shifted(globals(), 0.25, 0.3, ROOM_W=OLD_W, ROOM_D=OLD_D):   # the window side table
        # ── HER PHONE · the side table (1.40, 0.95), top 0.54 ──
        # (pass 403) "Lena looked at her phone on the side table" (ch8). The
        # Estuary 7 stick lay here in every chapter; the text keeps it in her
        # coat — "in the inside pocket of the coat hanging on the hook by the
        # door" (ch8) — and lays it here once, in a memory.
        # (pass 414) so it lies here in the two views whose lines go to it:
        # ch6's morning ("reached for her phone") and ch7-8's night (la_phone)
        make_smartphone("Lena_Phone__la_phone", 1.40, 0.95, (0.546) - 0.006, state="text", along="Y", w=0.070, l=0.140)   # (pass 456) a phone, not a dark slab

    # (pass 400) the hexagon itself: _props/charred_wood (outside the shift,
    # so its place is given shifted: the cloth's centre, (-0.90, 0.85) + (-0.3, 0.3))
    make_hexagon(-1.20, 1.15, 0.772, tag="lena_apartment_hexagon", aria=(0.155, -0.145))
    with shifted(globals(), -0.3, 0.3, ROOM_W=OLD_W, ROOM_D=OLD_D):   # the table
        # ── THE HEXAGON · kitchen table north half, tabletop 0.7675 ──
        # (pass 400) vol 7 ch12 only — "He laid the eight pieces on her
        # kitchen table" — the view lena_apartment_hexagon. It lay here in
        # every chapter of the room, with a ninth piece ("Eighth_Piece")
        # beside the centre one, which IS the eighth. And it hung off the
        # table's north edge (the cloth at y 1.90-2.26, the top ending at
        # 1.96): the south half, clear of the letter, the cup, the phone.
        hx, hy = -0.90, 0.85
        make_box("Hexagon_Cloth__lena_apartment_hexagon", (hx, hy, 0.770), (0.40, 0.36, 0.004), cloth_col)

        # ── THE LETTER TO JORGEN · table south-east, one sheet ──
        # (pass 403) ch6's Sunday only: she "slid the sheet with the one word
        # into the kitchen drawer" before she left.
        make_box("Letter_Paper__lena_apartment_letter", (-0.55, 1.35, 0.769), (0.21, 0.28, 0.003), paper_col)
        make_box("Letter_Name_Line__lena_apartment_letter", (-0.55, 1.46, 0.771), (0.12, 0.010, 0.001),
                 (0.30, 0.30, 0.34, 1.0))
        make_cyl("Letter_Pen_Dry__lena_apartment_letter", (-0.42, 1.28, 0.7735), 0.005, 0.13,
                 (0.24, 0.24, 0.28, 1.0), axis='Y', segments=6)
        make_cyl("Letter_Pen_Second__lena_apartment_letter", (-0.46, 1.44, 0.7735), 0.005, 0.13,
                 (0.52, 0.30, 0.24, 1.0), axis='Y', segments=6)
        make_cyl("Letter_Coffee_Cup__lena_apartment_letter", (-0.76, 1.30, 0.813), 0.040, 0.088,
                 (0.86, 0.82, 0.76, 1.0), segments=10)


    with shifted(globals(), -1.0, 0.0, ROOM_W=OLD_W, ROOM_D=OLD_D):   # the counter
        # ── THE BREAD · counter between drainer and grinder ──
        make_box("Bread_Board__la_bread", (-2.14, 2.08, 0.935), (0.30, 0.20, 0.018), COL_WOOD)
        # (pass 456) a LOAF: it was a tan brick. A round-topped crust (two
        # lathes on their side would need a helper: a low lathe dome over a
        # base), its cut face pale, and two slices fallen from it.
        make_chamfer_box("Bread_Loaf__la_bread", (-2.19, 2.10, 0.966), (0.150, 0.100, 0.044), (0.66, 0.44, 0.22, 1.0), chamfer=0.014)
        make_cyl("Bread_Loaf_Crown__la_bread", (-2.19, 2.10, 0.986), 0.050, 0.150, (0.72, 0.50, 0.26, 1.0), segments=12, axis='X')
        make_cyl("Bread_Loaf_Face__la_bread", (-2.113, 2.10, 0.984), 0.046, 0.003, (0.93, 0.86, 0.68, 1.0), segments=12, axis='X')
        make_box("Bread_Loaf_Face_Low__la_bread", (-2.111, 2.10, 0.965), (0.008, 0.088, 0.040), (0.93, 0.86, 0.68, 1.0))   # 8 mm: a 3 mm box chamfered to nothing and drew black
        for _si, (_sx, _sy, _sz) in enumerate(((-2.050, 2.055, 0.951), (-2.045, 2.125, 0.963))):
            make_cyl(f"Bread_Slice_{_si}__la_bread", (_sx, _sy, _sz), 0.046, 0.012, (0.93, 0.86, 0.68, 1.0), segments=12)
            make_cyl(f"Bread_Slice_{_si}_Crust__la_bread", (_sx, _sy, _sz - 0.0005), 0.050, 0.010, (0.72, 0.50, 0.26, 1.0), segments=12)
        make_box("Bread_Knife__la_bread", (-2.10, 1.99, 0.947), (0.190, 0.024, 0.006), COL_STEEL)
        make_box("Bread_Knife_Handle__la_bread", (-1.985, 1.99, 0.947), (0.040, 0.028, 0.014), COL_WOOD)

    with shifted(globals(), -0.3, 0.3, ROOM_W=OLD_W, ROOM_D=OLD_D):   # the table
        # ── THE BOWLS · ch8's supper (pass 403): "found four bowls and four
        # spoons in the second drawer down, and set the table" — one bowl at
        # one place, in every chapter, before. Tem's (west, across from
        # Lena's) "pushed … an inch away from her". The table centre is
        # (-0.80, 1.11) in this block's frame.
        for k, (px, py, dx, dy) in enumerate(((-0.80, 1.43, 0.0, 0.0), (-0.48, 1.11, 0.0, 0.0),
                                              (-0.80, 0.79, 0.0, 0.0), (-1.12, 1.11, 0.025, 0.0))):
            make_cyl(f"Table_Place_Bowl_{k}__lena_apartment_supper", (px + dx, py + dy, 0.790), 0.075, 0.044,
                     (0.58, 0.52, 0.46, 1.0), segments=12)
            make_cyl(f"Table_Place_Bowl_{k}_Inner__lena_apartment_supper", (px + dx, py + dy, 0.8145), 0.058, 0.005,
                     (0.42, 0.36, 0.30, 1.0), segments=12)
            sx, sy = (px + 0.11, py) if abs(px + 0.80) < 0.01 else (px, py + 0.11)
            make_box(f"Table_Place_Spoon_{k}__lena_apartment_supper", (sx, sy, 0.7695),
                     (0.016, 0.15, 0.004) if abs(px + 0.80) < 0.01 else (0.15, 0.016, 0.004), (0.72, 0.72, 0.74, 1.0))


def build_draft4_2026_09():
    """DRAFT 4 (2026-09-17, the visual program's second background
    pass — lore/_VISUAL_PROGRAM.md §3; lena_apartment carries 23
    placements). Two things the ledger asked for and one it did not:

    D3 · THIS HOME HAS WIRES. The apartment ran on a desk lamp
    practical left over from the dorm-era build, floating where no
    lamp stands. Now: the switch beside the door, outlets at 0.30 on
    the walls a renter gets, and every electric thing plugged into
    one — the space heater, the fairy lights, the fridge, and the
    floor lamp she reads by beside the couch (the gooseneck the
    dressing pass named and never built). Its bulb is the room's
    warm practical; the fairy string and the laundromat's sodium
    through the kitchen window are the other two.

    BEDROOM WEAR. Three years on ONE side of a shared bed: the duvet
    dips on her side, the nightstand carries her cup's ring, her
    slippers are where her feet leave the bed. The other side is
    made and flat — the crowding is new (the floor bed says so) and
    the bed has not learned it yet.
    """
    from _props.detail import make_wall_outlet, make_light_switch, make_cord_run
    # (2026-10-09: the 7 x 6.6 plan's own coordinates — the lamp moved with
    # the couch nook, its outlets with the E wall)
    # ── the floor lamp, east of the couch, cord to the E wall ──
    make_lamp("Floor_Lamp", 2.18, 4.90, base_z=0.0, h=1.45, shade_col=(0.90, 0.84, 0.70, 1.0))
    make_wall_outlet("Outlet_E_1", (ROOM_W / 2.0, 3.95), axis='Y', face_sign=-1, z=0.30, aged=True)
    # round the bookshelf, not through it (2026-09-23)
    make_cord_run("Cord_1", (2.22, 4.90, 0.03), (2.25, 4.05, 0.03), sag=0.0)
    make_cord_run("Cord_1b", (2.25, 4.05, 0.03), (ROOM_W / 2.0 - 0.13, 3.95, 0.30), sag=0.02)
    # ── the switch by the door (S wall, east of the door) ──
    make_light_switch("Switch_Door", (1.15, 0.0), axis='X', face_sign=1, z=1.20, aged=True)   # on Wall_S_E (the opening runs x -1..1)
    # ── the space heater's cord to the E wall ──
    # (2026-11-10: north of the bathroom door's casing, which ends at 3.16)
    make_wall_outlet("Outlet_E_2", (ROOM_W / 2.0, 3.33), axis='Y', face_sign=-1, z=0.30, aged=True)
    make_cord_run("Cord_2", (1.21, 3.45, 0.10), (ROOM_W / 2.0 - 0.13, 3.33, 0.30), sag=0.04)
    # ── the fairy lights' cord down the N wall's east end ──
    make_wall_outlet("Outlet_E_3", (ROOM_W / 2.0, 6.20), axis='Y', face_sign=-1, z=0.30, aged=True)
    make_cord_run("Cord_3", (3.02, ROOM_D - 0.10, 2.05), (ROOM_W / 2.0 - 0.13, 6.20, 0.30), sag=0.0)
    # ── the fridge, plugged in behind its own north flank (the kitchen's N end) ──
    make_wall_outlet("Outlet_W_4", (-ROOM_W / 2.0, 3.30), axis='Y', face_sign=1, z=0.30, aged=True)
    make_cord_run("Cord_4", (-ROOM_W / 2.0 + 0.30, 3.14, 0.12), (-ROOM_W / 2.0 + 0.13, 3.30, 0.30), sag=0.0)
    # ── one over the counter with nothing in it (the grinder is a hand grinder) ──
    make_wall_outlet("Outlet_W_1", (-ROOM_W / 2.0, 2.05), axis='Y', face_sign=1, z=1.10, aged=True)
    # ── BEDROOM WEAR · her side of the bed ──
    bx, by = -2.5, ROOM_D - 1.15   # the bed against the W wall (2026-10-09: the bigger room)
    make_chamfer_box("Wear_HerSide", (bx - 0.36, by + 0.05, 0.5935), (0.56, 0.95, 0.004), (0.66, 0.42, 0.48, 1.0), chamfer=0.002)
    make_cyl("Wear_CupRing_N", (bx + 1.02, by + 0.60, 0.603), 0.040, 0.003, (0.36, 0.25, 0.15, 1.0), segments=10)
    # her slippers at the foot of the bed, her side — INSIDE the bedroom
    # now (2026-10-09: at y 2.85 they stood outside the old partition)
    make_rot_box("Slipper_L", (-2.75, 4.45, 0.03), (0.10, 0.26, 0.06), (0.52, 0.40, 0.36, 1.0), yaw=0.22)
    make_rot_box("Slipper_R", (-2.61, 4.43, 0.03), (0.10, 0.26, 0.06), (0.52, 0.40, 0.36, 1.0), yaw=-0.12)


def build_draft8_2026_11():
    """DRAFT 8 (2026-11-10, the backgrounds queue: 941 lines play here on 645
    parts) — WHAT THE TEXT NAMES AND THE ROOM LACKED, AND HER WALLS.

    Read from the twenty scenes that play here, not from the builder:
      the bathroom   "Tem went into the bathroom at six-forty. The shower
                     came on" (ch10); "a spare toothbrush in the bathroom in
                     the small drawer" (ch7) — there was no bathroom door.
                     One now, on the front room's E wall.
      the kitchen    "He pulled the cone filter down from the shelf above the
                     stove and the bag of the dark French from the cabinet"
                     (ch10); "four bowls and four spoons in the second drawer
                     down" (ch8); "slid the sheet with the one word into the
                     kitchen drawer" (ch6). The counter was one brown slab
                     with no doors, no drawers, no shelf, no cabinet.
      the bedroom    "the small crack in the ceiling above the closet"
                     (ch8 Monday); "Her sketchbook is on the bedside table
                     ... The pencils are in the drawer" (interlude ii). No
                     closet, no crack, no sketchbook; and nowhere to keep
                     clothes — a dresser.
      by the door    "The boots were by the door, the apron was over the back
                     of the kitchen chair" (ch12).
      the hall table "the side table outside the bedroom where Lena kept the
                     lamp she did not use" (ch10) — the table had no lamp.
      the radiator   "the small click of the radiator pipe in the corner"
                     (ch3) — the pipe ran to nothing.
      the thermostat one, above the bed (ch3); the second on the E wall is
                     removed.
    HER WALLS. She painted a thirty-foot mural and "had been making the
    octopus her whole life", and every wall of her home was a bare plane.
    Five studies are pinned up — each a paper sheet with tape at its corners
    and a roster art row (lena_apartment_study_*): the octopus, the kite of
    starfish, a tide pool, the mural's colour study, a card of swatches.
    EDGES: the alley (build_starfish_nebula).

    NOT DONE, on purpose: the front window's blind (the draft-6 target) —
    it would stripe the generated street view the window now carries.

    DRAFT 9 targets: the bathroom behind its door, for the day a scene goes
    in (one wall of tile, the mirror cabinet with "the small drawer"); the
    stair landing outside the front door for "He went up the stairs. He
    knocked" / "They came up the stairwell two at a time"; the D2 pass
    proper — the walls are still one flat peach each: a picture rail, the
    paint a tone darker below it, the ceiling's own tone; the two faded
    posters in the bedroom as pictures; D4 on the counter (a cup in the
    drainer, the butter dish from ch6); a camera in the bedroom doorway for
    the Monday morning; the window chair is still slabs — the kit's armchair
    when there is one; and Deck: do the five studies read at the sizes they
    hang at, or should the octopus be bigger?
    """
    from _props.furniture import make_lamp as _lamp
    paint = (0.62, 0.68, 0.58, 1.0)          # the kitchen's old sage enamel
    paint_dk = (0.50, 0.56, 0.47, 1.0)
    china = (0.86, 0.84, 0.78, 1.0)
    paper = (0.93, 0.91, 0.84, 1.0)
    tape = (0.86, 0.80, 0.62, 1.0)
    iron = (0.80, 0.78, 0.72, 1.0)

    # ── THE KITCHEN'S FRONTS · the counter's face is x -2.80, y 0.81 .. 2.40 ──
    fx = -2.80
    make_box("Counter_ToeKick", (fx + 0.003, 1.605, 0.05), (0.006, 1.59, 0.10), (0.14, 0.11, 0.09, 1.0))
    # under the sink: a pair of doors; south of them a narrow one; a drawer
    # stack; a last door by the fridge
    for nm, y0, y1 in (("Counter_Door_S", 0.83, 1.06), ("Counter_Door_Basin_L", 1.08, 1.29),
                       ("Counter_Door_Basin_R", 1.31, 1.52), ("Counter_Door_N", 2.00, 2.38)):
        make_box(nm, (fx + 0.008, (y0 + y1) / 2.0, 0.49), (0.016, y1 - y0, 0.70), paint)
        make_box(nm + "_Panel", (fx + 0.0165, (y0 + y1) / 2.0, 0.49), (0.002, y1 - y0 - 0.07, 0.60), paint_dk)
        ky = y1 - 0.045 if nm.endswith(("_S", "_L")) else y0 + 0.045
        make_cyl(nm + "_Knob", (fx + 0.027, ky, 0.76), 0.013, 0.02, china, axis='X', segments=8)
    for k, zc in enumerate((0.74, 0.56, 0.38, 0.20)):          # top drawer first
        out = 0.075 if k == 1 else 0.0      # "the second drawer down", left a hand's width open
        make_box(f"Counter_Drawer_{k}", (fx + 0.008 + out, 1.77, zc), (0.016, 0.40, 0.16), paint)
        make_cyl(f"Counter_Drawer_{k}_Knob", (fx + 0.027 + out, 1.77, zc), 0.013, 0.02, china, axis='X', segments=8)
        if out:
            # the open drawer's box, and the four spoons' handles in it
            make_box(f"Counter_Drawer_{k}_Side_S", (fx + out / 2.0, 1.585, zc - 0.01), (out, 0.012, 0.12), COL_WOOD)
            make_box(f"Counter_Drawer_{k}_Side_N", (fx + out / 2.0, 1.955, zc - 0.01), (out, 0.012, 0.12), COL_WOOD)
            make_box(f"Counter_Drawer_{k}_Floor", (fx + out / 2.0, 1.77, zc - 0.066), (out, 0.36, 0.008), COL_WOOD)
            for si in range(4):
                make_box(f"Drawer_Spoon_{si}", (fx + 0.040, 1.66 + si * 0.035, zc - 0.058), (0.060, 0.012, 0.006), COL_STEEL)
    # the cabinet the coffee lives in, on the wall between the window and the fridge
    # (2026-12-20, fit: y 2.20→2.29, width 0.44→0.32 — it ran 0.06 into the
    # window's N frame side; now y 2.13..2.45, clear of the casing (to 2.125)
    # and short of the fridge (from 2.47); door 0.40→0.28, panel 0.33→0.21)
    make_box("Upper_Cabinet", (-3.25, 2.29, 1.80), (0.30, 0.32, 0.70), paint)
    make_box("Upper_Cabinet_Door", (-3.092, 2.29, 1.80), (0.016, 0.28, 0.66), paint)
    make_box("Upper_Cabinet_Door_Panel", (-3.083, 2.29, 1.80), (0.002, 0.21, 0.57), paint_dk)
    make_cyl("Upper_Cabinet_Knob", (-3.073, 2.18, 1.53), 0.013, 0.02, china, axis='X', segments=8)
    # the shelf above the stove: the filters, the spare cone, a tea tin
    make_box("Stove_Shelf", (-3.29, 0.50, 1.80), (0.22, 0.66, 0.025), COL_WOOD)
    for k, sy in enumerate((0.24, 0.76)):
        make_box(f"Stove_Shelf_Bracket_{k}", (-3.31, sy, 1.725), (0.18, 0.02, 0.125), COL_FRAME)
    make_box("Stove_Shelf_Filters", (-3.30, 0.34, 1.8625), (0.13, 0.14, 0.10), (0.90, 0.86, 0.74, 1.0))
    make_box("Stove_Shelf_Filters_Label", (-3.234, 0.34, 1.8625), (0.002, 0.10, 0.05), (0.44, 0.30, 0.22, 1.0))
    make_lathe("Stove_Shelf_Cone", (-3.28, 0.54, 1.8125), [(0.025, 0.0), (0.03, 0.005), (0.062, 0.085), (0.064, 0.09), (0.0, 0.09)],
               (0.80, 0.78, 0.72, 1.0), segments=10)
    make_cyl("Stove_Shelf_Tin", (-3.30, 0.72, 1.8725), 0.045, 0.12, (0.30, 0.40, 0.44, 1.0), segments=10)

    # ── the apron over the back of the kitchen chair — ch12 only (pass 403):
    #    "the apron was over the back of the kitchen chair" (KChair_0: its back rail
    #    is at x -2.06, y 1.20 .. 1.62, top 0.905) ──
    apron = (0.22, 0.26, 0.34, 1.0)
    make_box("Apron_Out__lena_apartment_hexagon", (-2.085, 1.41, 0.67), (0.012, 0.30, 0.48), apron)
    make_box("Apron_Over__lena_apartment_hexagon", (-2.058, 1.41, 0.913), (0.066, 0.30, 0.012), apron)
    make_box("Apron_In__lena_apartment_hexagon", (-2.020, 1.41, 0.81), (0.012, 0.30, 0.20), apron)
    make_box("Apron_String__lena_apartment_hexagon", (-2.085, 1.585, 0.50), (0.012, 0.012, 0.30), (0.74, 0.70, 0.62, 1.0))

    # ── the boots by the door, on their tray, west of the leaf's swing ──
    make_box("Boot_Tray", (-0.64, 0.29, 0.006), (0.44, 0.36, 0.012), (0.20, 0.20, 0.21, 1.0))
    for k, bx in enumerate((-0.73, -0.56)):
        make_chamfer_box(f"Boot_{k}_Foot", (bx, 0.275, 0.057), (0.10, 0.27, 0.09), (0.26, 0.19, 0.14, 1.0), chamfer=0.02)
        make_chamfer_box(f"Boot_{k}_Shaft", (bx, 0.195, 0.20), (0.095, 0.11, 0.20), (0.26, 0.19, 0.14, 1.0), chamfer=0.015)
        make_box(f"Boot_{k}_Sole", (bx, 0.275, 0.006 + 0.012), (0.105, 0.275, 0.012), (0.10, 0.09, 0.08, 1.0))

    # ── the lamp she does not use, on the table outside the bedroom ──
    _lamp("Hall_Lamp", -2.08, 3.31, base_z=0.68, h=0.40, shade_col=(0.80, 0.74, 0.60, 1.0))

    # ── THE BATHROOM DOOR · the front room's E wall (its face x 3.40), leaf y 2.30 .. 3.10 ──
    ex = ROOM_W / 2.0 - 0.10
    for nm, jy in (("Bath_Door_Jamb_S", 2.265), ("Bath_Door_Jamb_N", 3.135)):
        make_box(nm, (ex - 0.015, jy, 1.05), (0.03, 0.07, 2.10), COL_WOOD)
    make_box("Bath_Door_Head", (ex - 0.015, 2.70, 2.14), (0.03, 0.94, 0.08), COL_WOOD)
    make_box("Bath_Door", (ex - 0.010, 2.70, 1.02), (0.02, 0.80, 2.04), (0.84, 0.80, 0.72, 1.0))
    for k, (py, pz, ph) in enumerate(((2.51, 1.50, 0.78), (2.89, 1.50, 0.78), (2.51, 0.55, 0.62), (2.89, 0.55, 0.62))):
        make_box(f"Bath_Door_Panel_{k}", (ex - 0.021, py, pz), (0.002, 0.28, ph), (0.76, 0.72, 0.64, 1.0))
    make_cyl("Bath_Door_Knob", (ex - 0.045, 2.39, 1.00), 0.03, 0.05, (0.66, 0.52, 0.24, 1.0), axis='X', segments=8)
    make_box("Bath_Door_Threshold", (ex - 0.03, 2.70, 0.008), (0.06, 0.80, 0.016), (0.50, 0.38, 0.26, 1.0))
    make_box("Bath_Door_Light", (ex - 0.004, 2.70, 0.019), (0.008, 0.76, 0.006), (0.98, 0.92, 0.74, 1.0))   # the line of light under it

    # ── THE RADIATOR under the front window (the corner's pipe is the building's riser) ──
    for k in range(10):
        make_chamfer_box(f"Radiator_Fin_{k}", (1.64 + k * 0.08, 0.20, 0.40), (0.05, 0.13, 0.56), iron, chamfer=0.012)
    for k, rx in enumerate((1.64, 2.36)):
        make_box(f"Radiator_Foot_{k}", (rx, 0.20, 0.06), (0.04, 0.10, 0.12), iron)
    # the header and the return the columns are cast onto (they hung in the air between the two feet)
    make_box("Radiator_Rail_Bottom", (2.00, 0.20, 0.14), (0.77, 0.08, 0.05), iron)
    make_box("Radiator_Rail_Top", (2.00, 0.20, 0.66), (0.77, 0.08, 0.05), iron)
    make_cyl("Radiator_Valve", (2.44, 0.20, 0.20), 0.025, 0.07, (0.60, 0.50, 0.30, 1.0), axis='X', segments=8)
    # its supply goes down through the floor at the valve (a run along the
    # baseboard to the corner pipe crossed in front of the leaning boards)
    make_tube("Radiator_Supply", [(2.44, 0.20, 0.20), (2.475, 0.20, 0.17), (2.48, 0.20, 0.10), (2.48, 0.20, 0.0)], 0.016,
              (0.60, 0.56, 0.50, 1.0), segments=6)
    make_cyl("Radiator_Supply_Collar", (2.48, 0.20, 0.008), 0.035, 0.016, (0.60, 0.56, 0.50, 1.0), segments=10)

    # ── THE BEDROOM ──
    # the closet: a door in the bedroom's E wall, the closet itself boxed into
    # the dead corner of the nook behind the partition's stub
    wx_ = -0.725                                   # Bedroom_Wall_E's line (0.20 thick)
    make_box("Closet_Wall_E", (-0.05, 4.175, CEIL / 2.0), (0.10, 0.95, CEIL), PAL_WALL["wall"])
    make_box("Closet_Wall_N", (-0.3625, 4.60, CEIL / 2.0), (0.525, 0.10, CEIL), PAL_WALL["wall"])
    make_box("Closet_Wall_E_Base", (0.006, 4.175, 0.08), (0.012, 0.95, 0.16), PAL_WALL["baseboard"])
    make_box("Closet_Wall_N_Base", (-0.3125, 4.656, 0.08), (0.625, 0.012, 0.16), PAL_WALL["baseboard"])
    # (the leaf is y 3.76 .. 4.38: clear of the bed's footboard at 4.43)
    for nm, jy in (("Closet_Door_Jamb_S", 3.735), ("Closet_Door_Jamb_N", 4.405)):
        make_box(nm, (wx_ - 0.115, jy, 1.03), (0.03, 0.05, 2.06), COL_WOOD)
    make_box("Closet_Door_Head", (wx_ - 0.115, 4.07, 2.10), (0.03, 0.72, 0.08), COL_WOOD)
    make_box("Closet_Door", (wx_ - 0.110, 4.07, 1.01), (0.02, 0.62, 2.02), (0.84, 0.80, 0.72, 1.0))
    for k, pz in enumerate((1.50, 0.55)):
        make_box(f"Closet_Door_Panel_{k}", (wx_ - 0.121, 4.07, pz), (0.002, 0.46, 0.78 if k == 0 else 0.62), (0.76, 0.72, 0.64, 1.0))
    make_cyl("Closet_Door_Knob", (wx_ - 0.145, 4.31, 1.00), 0.03, 0.05, (0.66, 0.52, 0.24, 1.0), axis='X', segments=8)
    # "the small crack in the ceiling above the closet that the upstairs
    # neighbor's bathtub had made in 2050"
    for k, (cx_, cy_, ln, yw) in enumerate(((-0.98, 4.02, 0.26, 0.35), (-1.21, 4.13, 0.24, 0.62), (-1.40, 4.29, 0.22, 0.20), (-1.58, 4.34, 0.16, 0.85))):
        make_rot_box(f"Ceil_Crack_{k}", (cx_, cy_, CEIL - 0.004), (ln, 0.008, 0.003), (0.46, 0.40, 0.34, 1.0), yaw=yw)
    # the dresser on the E wall, her clothes folded on it
    make_chamfer_box("Dresser", (-1.035, 5.20, 0.39), (0.40, 0.90, 0.78), COL_WOOD, chamfer=0.012)
    make_box("Dresser_Top", (-1.035, 5.20, 0.79), (0.43, 0.94, 0.02), COL_OAK)
    for k, zc in enumerate((0.62, 0.38, 0.14)):
        make_box(f"Dresser_Drawer_{k}", (-1.240, 5.20, zc), (0.010, 0.84, 0.20), (0.50, 0.37, 0.24, 1.0))
        for j, ky in enumerate((4.98, 5.42)):
            make_cyl(f"Dresser_Pull_{k}_{j}", (-1.254, ky, zc), 0.013, 0.018, (0.66, 0.52, 0.24, 1.0), axis='X', segments=8)
    make_chamfer_box("Dresser_Folded_Sweater", (-1.03, 5.44, 0.835), (0.30, 0.32, 0.07), (0.34, 0.40, 0.46, 1.0), chamfer=0.02)
    make_chamfer_box("Dresser_Folded_Shirt", (-1.03, 5.44, 0.895), (0.28, 0.30, 0.05), (0.78, 0.72, 0.62, 1.0), chamfer=0.015)
    make_cyl("Dresser_Dish", (-1.04, 4.92, 0.808), 0.06, 0.016, china, segments=10)
    # her sketchbook on the bedside table, where she left it; one pencil
    make_box("Sketchbook", (-1.63, 6.02, 0.609), (0.17, 0.13, 0.018), (0.16, 0.16, 0.18, 1.0))
    make_box("Sketchbook_Pages", (-1.63, 6.02, 0.609), (0.172, 0.124, 0.012), paper)
    make_cyl("Sketchbook_Pencil", (-1.60, 6.03, 0.622), 0.004, 0.15, (0.80, 0.66, 0.24, 1.0), axis='Y', segments=6)

    # ── HER WALLS · five studies pinned up (each has a roster art row) ──
    def study(nm, center, w, h, facing, mark):
        """a sheet of paper flat on a wall, tape at its corners, a blocked
        mark on it until its picture is generated"""
        ax = 0 if facing in ("+x", "-x") else 1
        sg = 1.0 if facing[0] == "+" else -1.0
        def sz(t, a, b):            # (thickness, across, up) → box size
            return (t, a, b) if ax == 0 else (a, t, b)
        def at(off_n, off_a, off_z):
            c = list(center)
            c[ax] += sg * off_n
            c[1 - ax] += off_a
            c[2] += off_z
            return tuple(c)
        make_box(nm, at(0.002, 0.0, 0.0), sz(0.004, w, h), paper)
        make_box(nm + "_Mark", at(0.0045, 0.0, 0.0), sz(0.001, w * 0.62, h * 0.58), mark)
        for k, (sa, sz_) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
            make_box(f"{nm}_Tape_{k}", at(0.0052, sa * (w / 2.0 - 0.012), sz_ * (h / 2.0 - 0.010)), sz(0.001, 0.040, 0.022), tape)
    # over the hall table, on the wall the bedroom door is in (its S face y 3.50)
    study("Study_Octopus", (-2.50, 3.50, 1.56), 0.34, 0.46, "-y", (0.24, 0.18, 0.34, 1.0))
    study("Study_Kite", (-2.10, 3.50, 1.70), 0.32, 0.22, "-y", (0.86, 0.80, 0.62, 1.0))
    study("Study_Tidepool", (-2.08, 3.50, 1.40), 0.28, 0.30, "-y", (0.18, 0.40, 0.44, 1.0))
    # the nook's W wall (the bedroom wall's east face, x -0.625): the mural's colour study
    study("Study_Mural", (-0.625, 5.55, 1.56), 0.92, 0.42, "+x", (0.13, 0.10, 0.26, 1.0))
    # the E wall, between the easel's corner and the bathroom door: the swatch card
    study("Study_Swatches", (ex, 1.98, 1.52), 0.22, 0.30, "-x", (0.62, 0.32, 0.42, 1.0))


def build_couch_morning_2026_12():
    """THE COUCH ON CH3'S MORNING (pass 577, vol7 ch3_apartment). "Tem was on
    the couch under the wool blanket Lena kept folded over the back. She was
    awake but not sitting up" (n8); "A nod against the pillow" (n11); "She
    set Tem's on the end table beside the couch and took her own to the
    chair across from her" (n14). The couch was a bare couch with the
    blanket folded on its back, `insert pillow` framed the BED's pillows in
    the next room, and `insert table` the window chair's side table: there
    was no end table.
      · the END TABLE beside the couch — furniture, in every view — between
        the couch's east arm and the bookshelf;
      · in ch3's view (`lena_apartment_couch`): a bed pillow at the west
        arm, the blanket slept under and pushed back along the seat, one
        corner fallen to the floor, and Tem's cup on the end table. The
        folded blanket on the back is `__la_folded` (every other view).
    NEXT: "Tem stood. She folded the wool blanket and put it back over the
    couch" (n~200) — the folded state for the chapter's last lines; Lena's
    cup "on the floor beside her chair"."""
    T = "__lena_apartment_couch"
    wood = COL_WOOD
    # the end table (world coordinates: the couch runs x 0.45..2.40, y 4.12..5.00)
    ex, ey = 2.74, 4.52
    make_box("Couch_End_Table_Top", (ex, ey, 0.535), (0.44, 0.44, 0.03), wood)
    make_box("Couch_End_Table_Apron", (ex, ey, 0.495), (0.38, 0.38, 0.05), wood)
    make_box("Couch_End_Table_Shelf", (ex, ey, 0.17), (0.38, 0.38, 0.02), wood)
    for li, (lx, ly) in enumerate(((-0.19, -0.19), (0.19, -0.19), (-0.19, 0.19), (0.19, 0.19))):
        make_box(f"Couch_End_Table_Leg_{li}", (ex + lx, ey + ly, 0.26), (0.035, 0.035, 0.52), wood)
    for bi, (bw, bh, bc) in enumerate(((0.21, 0.035, (0.30, 0.34, 0.44, 1.0)), (0.19, 0.028, (0.62, 0.50, 0.32, 1.0)))):
        make_box(f"Couch_End_Table_Book_{bi}", (ex + 0.02, ey + 0.03, 0.18 + sum((0.035, 0.028)[:bi]) + bh / 2.0), (bw, 0.27, bh), bc)
    # Tem's cup on it (ch3's morning)
    stone = (0.82, 0.80, 0.74, 1.0)
    make_lathe("Couch_End_Table_Cup" + T, (ex - 0.07, ey - 0.06, 0.55),
               [(0.034, 0.0), (0.039, 0.006), (0.041, 0.082), (0.043, 0.092), (0.037, 0.092), (0.0, 0.086)], stone, segments=14)
    make_cyl("Couch_End_Table_Cup_Coffee" + T, (ex - 0.07, ey - 0.06, 0.55 + 0.082), 0.035, 0.004, (0.20, 0.12, 0.07, 1.0), segments=14)
    make_tube("Couch_End_Table_Cup_Handle" + T,
              [(ex - 0.07 - 0.040, ey - 0.06, 0.55 + 0.070), (ex - 0.07 - 0.064, ey - 0.06, 0.55 + 0.060),
               (ex - 0.07 - 0.064, ey - 0.06, 0.55 + 0.034), (ex - 0.07 - 0.040, ey - 0.06, 0.55 + 0.024)], 0.006, stone, segments=6)
    # the pillow at the west arm (her head), dented
    seat = 0.47
    make_chamfer_box("Couch_Pillow" + T, (0.905, 4.46, seat + 0.065), (0.42, 0.60, 0.13), (0.90, 0.88, 0.82, 1.0), chamfer=0.05)
    make_chamfer_box("Couch_Pillow_Dent" + T, (0.93, 4.44, seat + 0.128), (0.22, 0.26, 0.012), (0.84, 0.82, 0.76, 1.0), chamfer=0.005)
    # the wool blanket: slept under, pushed back along the seat when she sat up
    wool, wool_dk = (0.56, 0.40, 0.30, 1.0), (0.48, 0.33, 0.25, 1.0)
    make_chamfer_box("Couch_Blanket_Spread" + T, (1.66, 4.4475, seat + 0.020), (1.00, 0.705, 0.040), wool, chamfer=0.015)
    make_chamfer_box("Couch_Blanket_Ruck_0" + T, (1.28, 4.46, seat + 0.070), (0.20, 0.62, 0.070), wool, chamfer=0.03)
    make_chamfer_box("Couch_Blanket_Ruck_1" + T, (1.50, 4.50, seat + 0.060), (0.16, 0.50, 0.045), wool_dk, chamfer=0.02)
    make_rot_box("Couch_Blanket_Fold" + T, (1.92, 4.42, seat + 0.050), (0.34, 0.52, 0.022), wool_dk, yaw=0.30)
    make_box("Couch_Blanket_Fall" + T, (1.74, 4.1025, 0.254), (0.78, 0.015, 0.468), wool)
    make_box("Couch_Blanket_Fall_Stripe" + T, (1.74, 4.0935, 0.16), (0.78, 0.004, 0.035), (0.80, 0.72, 0.56, 1.0))
    make_rot_box("Couch_Blanket_Trail" + T, (1.80, 3.985, 0.011), (0.46, 0.24, 0.022), wool, yaw=0.12)


def build_finn_truck_hemlock_2026_11():
    """FINN'S TRUCK ON HEMLOCK (pass 425). vol7 ch8_six_oclock: "At
    five-forty-eight she heard Finn's truck on Hemlock" (n10); "She went to
    the front window and looked down. Three of them got out" (n11); "The crow
    was, this time, not on Finn's shoulder. The crow had stayed at the truck"
    (n12). The street the front window looks down on had two box cars and a
    gap; the truck now stands in the gap below the window, at the near curb
    nose-first with the traffic, in Finn's colours (cabin_road's older
    Toyota), the crow on its cab roof — while the three are here
    (la_coats4: the arrival, supper, the night they stay). Named Hemlock_Truck:
    a part named for Finn is judged as his portrait's subject (marker_aim)."""
    from _props import vehicles as _veh
    from _props import creatures as _cr
    from _props.view_tags import Views
    from _props.geometry import join_prefix
    finn_red = (0.44, 0.48, 0.42, 1.0)        # build_cabin_road.FINN_RED — (pass 602) the grey-green of the clearing's Toyota, not red
    tx, ty, gz = 1.50, -3.62, -3.20           # under the front window; Hemlock's asphalt top
    V = Views("la", {"c": "la_coats4"})
    with V.tagged("c", _veh, _cr):
        # the near curb's face at y -2.52: the tires 4 cm off it
        _veh.make_car("Hemlock_Truck", tx, ty, 4.40, finn_red, pickup=True, along="-X", z0=gz)
        # on the cab roof (nose at -x: the cab's roof spans u 2.2-3.35 .. 2.2-2.40)
        _cr.make_crow("Truck_Crow", tx + 0.68, ty + 0.10, gz + 1.70, facing=1.0)
    V.check()
    join_prefix("Hemlock_Truck")
    join_prefix("Truck_Crow")


def main():
    clear_scene()
    build_shell()
    build_kitchen()
    build_kitchen_table()
    build_front_room()
    build_bedroom()
    build_dressing()
    build_canvas_2026_08()
    build_starfish_nebula_2026_08()
    build_wear_personality_2026_08()
    build_hero_props_2026_09()
    build_draft4_2026_09()
    build_draft8_2026_11()
    build_couch_morning_2026_12()
    build_finn_truck_hemlock_2026_11()
    # what is outside the window (2026-10-07, _props/views.py)
    make_view("View_S", "S", 0.0, 2.00, kind="street", ground_z=-3.2, seed=11,   # Hemlock, one floor down
              parked=(-4.6, 5.4))     # (pass 425) the space under the window: Finn's truck (la_coats4)
    make_view("View_N", "N", ROOM_D, 1.55, kind="back", ground_z=-3.2, seed=6)       # (2026-10-21) the back of the block
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/lena_apartment.glb"))
    print(f"\n[build_lena_apartment] exporting to {out}")
    # draft 2 (2026-12-20): POLY pack models, when the packs are on disk (see _props/pack_props.py)
    from _props import pack_props as PK
    if os.path.isdir(os.path.join(PK.PACK_ROOT, "HouseAppliances")):
        PK.pack_prop("Fridge_Pack", "HouseAppliances/Prefabs/fridge_01_B.tscn", replace=['Fridge$', 'Fridge_Door_Seam'],
                     also_remove=['Fridge_Handle'], face=["Fridge_Handle"],
                     stretch="box", desat=1.0, match_colour=True, inset=0.012)
    export_glb(out)


if __name__ == "__main__":
    main()
