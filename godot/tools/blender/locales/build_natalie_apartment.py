"""RELOCATED (canon): Simons, Gulf Coast parish walk-up — not San Francisco.
VOL 5 · Natalie's Apartment — Empress chapter (vol5_ch3).

PLACEMENT SCRIPT (uses _props/* library).

Canon: Natalie's small one-bedroom in San Francisco. Empress beat:
where John and Natalie made the choice. Used in 3 vol5 scenes
across chapters 3 + Empress cameos.

Footprint:
  Interior X ∈ [-3.5, +3.5], Y ∈ [0, +5.5], ceiling Z=2.60
  Front door south centre
  Living-area south half (sofa, coffee table, bookshelf)
  Kitchenette north-west (counter, sink, fridge)
  Bed nook north-east, low partition wall
  Tall window west wall — afternoon sun

Run:
    blender --background --python build_natalie_apartment.py

Output:
    godot/assets/3d/locales/natalie_apartment.glb

DRAFT 3 (2026-09-19, lore/_VISUAL_PROGRAM.md §3 backgrounds pass — the
first arcana set of the primitive upgrade; 3 VN placements + the
Empress board). LAYOUT the gates never reported: the sofa and coffee
table sat IN the front door's swing (the entry wear line ran through
the sofa); the scarf lamp floated 0.6 m in the air (no table under
it); the twilight quilt floated in the east half over nothing; the
record lay INSIDE the turntable's plinth; the record sleeve stood
half off the stand's top edge; the tarot deck and both dealt cards
lay under the sofa and the low table; the desk chair's seat ran into
the bookshelf; the coffee pots overlapped the phone. The living set
moved east and north out of the doorway, the reading rug and low
table north behind it, the bookshelf up the east wall, the quilt
folded over the sofa's arm, the lamp onto a side table. PRIMITIVES:
the sofa as chamfered cushions with rolled arms; the coffee table
and side table from the kit; the writing chair a kit chair; the desk
on turned legs; the nightstand lamp and scarf lamp as kit lamps; the
faucet a gooseneck; the kettle a profile; the platter, spindle and
tonearm as profiles. WEAR: her end of the sofa, the kettle path from
the rug to the counter, the desk's edge, the stove-front drip. D3:
the turntable's cord, the scarf lamp's cord, the kettle-side outlet.
D5: past the west window the neighbour's brick wall with one lit
window and the live oak's canopy; past the south-east window the
parish street, a far facade and its lamp. Scene: the free-floating
Practical_Lamp (nothing at 1.6, 1.6) becomes the under-cabinet
light's practical; shot_insert_deck re-aimed at the moved deck.
DRAFT 4 (2026-10-09): the futon (it was a sofa); the coat hook and
coat, the closet, THE SPARE CORNER (stove-to-bed nook: boxes, rug, the
record crate) Judgement clears for a crib; Hanged's dance shoes, leaning
book stacks and herb teacups; Moon's low candle (+ practical) and a deck
fanned on the floor — build_draft4_2026_10.
DRAFT 5 (2026-10-21, the Deck: "Certain interiors look poorly arranged
and cramped"; room_crowding_audit had it the tightest well-played room —
44% of the floor filled, under half of it walkable). The room as the
prose arranges it: the futon on the E wall FACING the window, the low
reading table in front of it ("the cards on the table in front of her"),
the rug running west to "the record player in the corner" (SW, where the
fridge stood by the front door), the fridge in the kitchen run, the
bookshelf on the S wall, the spare corner NE. The bed nook leaves the
living room: an east wing holds the bedroom (bed, nightstand lamp, the
closet, a curtained back window) through an open doorway, and "the
bathroom door", shut. The coffee table 11 cm off the futon's slats is
gone. Floor 66 m² (was 44), 35% filled, 59% walkable; markers re-aimed.
PASS 365 (2026-11-13): the night deck insert read as a black block — the
deck's stack is card-cream with a worn lavender back; the night preset has
the text's "stray beam of streetlight" across the rug (scene light).
Next: slat shadows ruling the beam; the Wheel of Fortune face-down on top.
Draft 6 targets: the crib corner as a variant; the bedroom's own preset
(the bed, "she went to sleep"); a uniform on the bathroom door's back;
from draft 4's list: the L-counter's corner as one piece; the fridge's
seam, magnets and a photo; the blinds' cord; a second bookshelf row of
objects (a photo, a candle) so the shelf is hers; Deck: establish_b from
the kitchen across the new arrangement.
"""
import os, sys, math
_BLENDER_TOOLS = os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BLENDER_TOOLS not in sys.path:
    sys.path.insert(0, _BLENDER_TOOLS)

from _props import palette as P
from _props.decor import make_hanging_coat   # (2026-12-21, pass 817)
from _props.objects import make_smartphone
from _props.geometry import clear_scene, make_box, make_cyl, make_chamfer_box, make_lathe, make_tube, make_blob, make_rot_box, make_soft_box, export_glb
from _props.furniture import make_table, make_chair, make_lamp
from _props.structure import (make_wall_with_openings, 
    make_floor, make_wall, make_ceiling, make_window,
    make_crown_molding, make_door_hinges,
)
from _props.store_fixtures import make_counter, make_counter_bullnose
from _props.food_service import make_coffee_pots
from _props.decor import (
    make_wall_clock, make_floor_plant, make_faded_poster,
)
from _props.safety import (
    make_smoke_detector, make_hvac_vent, make_fluorescent_tube_fixture,
)
from _props.detail import (make_floor_stain, make_traffic_wear, make_wall_outlet, make_wall_tint_band, make_scuff_band)
from _props.objects import make_mug


# Natalie's apartment palette — soft cream walls, warm wood floor,
# muted rose accents (her signature color), dusty teal couch.
PAL_APT_WALL = {
    "wall":      (0.92, 0.88, 0.82, 1.0),    # warm cream
    "baseboard": (0.62, 0.46, 0.30, 1.0),
}
PAL_APT_COUNTER = {
    "formica": (0.86, 0.78, 0.62, 1.0),       # honey laminate
    "top":     (0.32, 0.22, 0.16, 1.0),       # dark walnut
    "kick":    (0.32, 0.22, 0.16, 1.0),
}
COL_FLOOR_OAK     = (0.74, 0.58, 0.38, 1.0)
COL_FLOOR_OAK_SM  = (0.42, 0.30, 0.18, 1.0)
COL_COUCH_TEAL    = (0.42, 0.56, 0.58, 1.0)
COL_COUCH_TRIM    = (0.28, 0.38, 0.42, 1.0)
COL_ACCENT_ROSE   = (0.86, 0.62, 0.62, 1.0)
COL_WOOD_TRIM     = (0.46, 0.34, 0.22, 1.0)
COL_BED_LINEN     = (0.92, 0.86, 0.78, 1.0)
COL_BED_FRAME     = (0.36, 0.28, 0.20, 1.0)
COL_BOOK_SPINES   = [
    (0.62, 0.32, 0.30, 1.0),
    (0.42, 0.52, 0.62, 1.0),
    (0.56, 0.48, 0.32, 1.0),
    (0.32, 0.42, 0.32, 1.0),
    (0.74, 0.58, 0.30, 1.0),
    (0.42, 0.32, 0.42, 1.0),
]

ROOM_W = 7.0
ROOM_D = 5.5
CEIL_Z = 2.60
# DRAFT 5 (2026-10-21, the Deck: "Certain interiors look poorly arranged
# and cramped") · the room as the prose arranges it: the futon on the E
# wall FACING the window, "the small low table she used for readings" in
# front of it ("the cards on the table in front of her"), the rug running
# west from it — "the worn patch of rug between the futon and the record
# player" — to "the record player in the corner" (SW). Draft 3 had the futon
# facing the front wall with a coffee table 11 cm from its slats and the
# reading table BEHIND it. The bed leaves the room for its own bedroom in an
# east wing, beside "the bathroom door".
SOFA_X, SOFA_Y = 2.98, 2.55        # the futon's centre; it faces -X (west)
LOW_X, LOW_Y = 1.95, 2.55          # the low reading table, in front of it
RUG_X, RUG_Y = 1.00, 2.55
SHELF_Y = 0.30                     # the bookshelf, its back on the S wall
WING_X1 = 7.30                     # the east wing's outer wall (bedroom + bath)
BATH_DOOR_Y, BED_DOOR_Y = 1.00, 4.65


def F(u, v, z):
    """The futon's local frame: u along it (world +y), v toward its back
    (world +x, the E wall)."""
    return (SOFA_X + v, SOFA_Y + u, z)


def FS(a, b, h):
    """A size given (along the futon, front-to-back, tall) in world axes."""
    return (b, a, h)


def build_shell():
    make_floor("Floor", (0.0, ROOM_D / 2.0, 0.0),
               size_x=ROOM_W + 0.4, size_y=ROOM_D + 0.4,
               palette={"vinyl": COL_FLOOR_OAK, "seam": COL_FLOOR_OAK_SM}, style="plank")
    # (2026-10-03: the walls behind the windows are CUT — they were solid)
    make_wall_with_openings("Wall_W", (-ROOM_W / 2.0, ROOM_D / 2.0, 0),
              length=ROOM_D + 0.4, height=CEIL_Z, axis='Y',
              palette=PAL_APT_WALL, baseboard_face_sign=+1,
              openings=[(2.5, 1.45, 1.70, 1.70)])
    # the E wall: the bathroom door (closed) and the bedroom doorway
    make_wall_with_openings("Wall_E", (+ROOM_W / 2.0, ROOM_D / 2.0, 0),
              length=ROOM_D + 0.4, height=CEIL_Z, axis='Y',
              palette=PAL_APT_WALL, baseboard_face_sign=-1,
              openings=[(BATH_DOOR_Y, 1.025, 0.80, 2.05), (BED_DOOR_Y, 1.025, 0.90, 2.05)])
    make_wall("Wall_N", (0.0, ROOM_D, 0),
              length=ROOM_W + 0.4, height=CEIL_Z, axis='X',
              palette=PAL_APT_WALL, baseboard_face_sign=-1)
    make_wall("Wall_S_W", (-2.30, 0.0, 0),   # to the door edge the hinges mark (2026-09-23: 40 cm short)
              length=2.40, height=CEIL_Z, axis='X',
              palette=PAL_APT_WALL, baseboard_face_sign=+1)
    make_wall_with_openings("Wall_S_E", (+2.30, 0.0, 0),
              length=2.40, height=CEIL_Z, axis='X',
              palette=PAL_APT_WALL, baseboard_face_sign=+1,
              openings=[(2.0, 1.40, 1.40, 1.20)])
    # the opening is x -1.10..1.10 and the leaf -1.10..-0.20: the wall
    # closes the 1.3 m of daylight east of it, under Wall_S_AboveDoor
    # (2026-09-25, doorway_audit OPENING)
    make_wall("Wall_S_DoorFill_E", (0.45, 0.0, 0),
              length=1.30, height=CEIL_Z - 0.60, axis='X',
              palette=PAL_APT_WALL, baseboard_face_sign=+1)
    make_box("Wall_S_AboveDoor", (0.0, 0.0, CEIL_Z - 0.30),
             (3.00, 0.20, 0.60), PAL_APT_WALL["wall"])
    make_ceiling("Ceil", (0.0, ROOM_D / 2.0, CEIL_Z),
                 size_x=ROOM_W + 0.4, size_y=ROOM_D + 0.4, with_grid=False)
    for nm, ax, length, wx, wy in [
            ("Crown_W", 'Y', ROOM_D, -ROOM_W / 2.0 + 0.10, ROOM_D / 2.0),
            ("Crown_E", 'Y', ROOM_D, +ROOM_W / 2.0 - 0.10, ROOM_D / 2.0),
            ("Crown_N", 'X', ROOM_W, 0.0, ROOM_D - 0.10),
            ("Crown_S", 'X', ROOM_W, 0.0, +0.10)]:
        make_crown_molding(nm, wall_x=wx, wall_y=wy,
                           length=length, axis=ax, ceil_z=CEIL_Z,
                           palette={"wood": COL_WOOD_TRIM})
    # Tall west window (afternoon sun)
    # on the wall's room face, glass in front of the frame (2026-09-24: frame and glass
    # were offset from the wall's CENTRE line — inside the wall, never visible)
    # (2026-10-03: the frame was a solid plate behind the glass — four bars)
    for nm, fy, fz, sy, sz in (("Window_W_Frame_T", 2.5, 2.32, 1.80, 0.06), ("Window_W_Frame_B", 2.5, 0.58, 1.80, 0.06),
                               ("Window_W_Frame_S", 1.63, 1.45, 0.06, 1.80), ("Window_W_Frame_N", 3.37, 1.45, 0.06, 1.80),
                               ("Window_W_Mullion", 2.5, 1.45, 0.04, 1.70)):
        make_box(nm, (-ROOM_W / 2.0 + 0.12, fy, fz), (0.04, sy, sz), P.METAL_STEEL)
    make_box("Window_W_Glass", (-ROOM_W / 2.0 + 0.1425, 2.5, 1.45),
             (0.005, 1.70, 1.70), P.GLASS_WARM)
    # South window beside door
    # anchored on the wall's room face, built toward the room (2026-09-23: the glass was inside the wall)
    make_window("Window_SE", (+2.00, 0.10, 1.40),
                width=1.40, height=1.20, room_dir=+1)
    # Door hinges
    make_door_hinges("FrontDoor_Hinge", edge_x=-1.10, edge_y=0.0,
                     edge_z_centers=[0.30, 1.05, 1.80], axis='X')


def build_living_room():
    # Sofa — faces south to the coffee table and the door (draft 3:
    # chamfered cushions, rolled arms; moved east + north out of the
    # door's swing)
    sx, sy = SOFA_X, SOFA_Y
    # DRAFT 4 (2026-10-09): THE FUTON — "Nicola had slept, immediately, on
    # the futon, under the twilight-colored quilt" (Moon). Drafts 1-3 built
    # a teal sofa: now a low slatted wood frame, the teal mattress folded
    # into seat and back, wooden arms.
    make_chamfer_box("Sofa_Base", F(0.0, 0.0, 0.14), FS(1.80, 0.80, 0.28), COL_BED_FRAME, chamfer=0.01)
    for si in range(5):
        make_box(f"Futon_Front_Slat_{si}", F(-0.72 + si * 0.36, -0.405, 0.14), FS(0.26, 0.012, 0.20), COL_WOOD_TRIM)
    # (2026-10-21, "still in the too boxy phase") the futon mattress is a
    # soft fold — rounded by a share of itself, stuffed — not two slabs
    make_soft_box("Futon_Seat_Cushion", F(0.0, -0.04, 0.355), FS(1.72, 0.70, 0.17), COL_COUCH_TEAL, round=0.30, puff=0.12)
    make_soft_box("Sofa_Back", F(0.0, 0.30, 0.74), FS(1.72, 0.18, 0.62), COL_COUCH_TEAL, round=0.30, puff=0.06)
    for ti, tz in enumerate((0.58, 0.88)):
        make_box(f"Futon_Back_Rail_{ti}", F(0.0, 0.385, tz), FS(1.72, 0.03, 0.06), COL_BED_FRAME)
    for ci, cx in enumerate((-0.43, 0.43)):
        make_box(f"Futon_Tuft_{ci}", F(cx, -0.04, 0.4415), (0.04, 0.04, 0.003), COL_COUCH_TRIM)
    for cs in (-1, +1):
        make_box(f"Sofa_Arm_{cs:+d}", F(cs * 0.94, 0.0, 0.3575), FS(0.16, 0.80, 0.715), COL_BED_FRAME)
        make_box(f"Futon_Arm_Cap_{cs:+d}", F(cs * 0.94, 0.0, 0.725), FS(0.18, 0.84, 0.02), COL_WOOD_TRIM)
    # Throw pillows (rose accent), leaning on the back
    # (2026-12-21, fit: pillow 1 sat 11 cm into the hall cat's loaf at the
    # spot Nicola slept (natalie_apartment_cat); pillows 1 and 2 slide toward
    # the +u arm, +0.30->+0.45 and +0.70->+0.73)
    for pi, px in enumerate([-0.50, +0.45, +0.73]):
        make_soft_box(f"Sofa_Pillow_{pi}", F(px, 0.10, 0.53), (0.30, 0.20, 0.18), COL_ACCENT_ROSE,
                      yaw=math.pi / 2.0 + (-0.12, 0.08, -0.05)[pi], round=0.55, puff=0.25)   # on the cushions
    # (draft 5: no coffee table — the low reading table stands in front of
    # the futon; her tea cools on its corner)
    make_cyl("Mug", (LOW_X - 0.18, LOW_Y - 0.18, 0.32), 0.05, 0.10, COL_ACCENT_ROSE)
    # Bookshelf (draft 5: on the S wall west of the door, its back on the
    # wall's face — the E wall is the futon's now)
    sx2 = -2.55
    make_box("Bookshelf_Side_L", (sx2 - 0.36, SHELF_Y, 1.00),
             (0.04, 0.36, 2.00), COL_BED_FRAME)
    make_box("Bookshelf_Side_R", (sx2 + 0.36, SHELF_Y, 1.00),
             (0.04, 0.36, 2.00), COL_BED_FRAME)
    for shf in range(5):
        sz = 0.20 + shf * 0.42
        make_box(f"Bookshelf_Shelf_{shf}", (sx2, SHELF_Y, sz),
                 (0.76, 0.36, 0.02), COL_BED_FRAME)
        for bi in range(6):
            bx = sx2 - 0.30 + bi * 0.12
            spine = COL_BOOK_SPINES[(shf * 2 + bi) % len(COL_BOOK_SPINES)]
            make_box(f"Bookshelf_Book_{shf}_{bi}",
                     (bx, SHELF_Y, sz + 0.16),
                     (0.10, 0.28, 0.30), spine)


def build_kitchenette():
    # Small kitchenette north-west — L-shaped counter
    top_z = make_counter("Kitchen_W", (-3.0, 4.20, 0.0),
                         length=1.80, depth=0.70, height=0.92,
                         palette=PAL_APT_COUNTER)
    # Sink
    make_box("Kitchen_Sink", (-3.0, 4.20, 0.86),
             (0.50, 0.40, 0.12), P.METAL_STEEL)
    make_tube("Kitchen_Faucet", [(-3.18, 4.20, top_z), (-3.18, 4.20, top_z + 0.24), (-3.06, 4.20, top_z + 0.30), (-2.96, 4.20, top_z + 0.22)], 0.014, P.METAL_STEEL, segments=6)
    make_lathe("Kitchen_Faucet_Base", (-3.18, 4.20, top_z), [(0.03, 0.0), (0.03, 0.02), (0.018, 0.03), (0.0, 0.03)], P.METAL_STEEL, segments=8)
    # Counter run east — under fridge
    make_box("Kitchen_Counter_N", (-1.50, 5.050, 0.46),
             (2.40, 0.70, 0.92), PAL_APT_COUNTER["formica"])
    # (2026-10-02: the slab was centred ON top_z, so it stood 0.95..1.01 while
    # the west counter's top is 0.92..0.98 — the phone and the mug were inside it)
    make_box("Kitchen_Counter_N_Top", (-1.50, 5.050, top_z - 0.03),
             (2.50, 0.80, 0.06), PAL_APT_COUNTER["top"])
    # Stove
    make_box("Stove_Body", (0.05, 5.050, 0.46),
             (0.70, 0.70, 0.92), (0.86, 0.84, 0.80, 1.0))
    make_box("Stove_Top", (0.05, 5.05, 0.94),
             (0.70, 0.70, 0.04), P.METAL_BLACK)
    for bi, (bx, by) in enumerate([
            (-0.15, 4.90), (0.25, 4.90), (-0.15, 5.20), (0.25, 5.20)]):
        make_cyl(f"Stove_Burner_{bi}", (bx, by, 0.96),
                 0.08, 0.02, P.METAL_STEEL)
    # Coffee pots on the counter
    make_coffee_pots("Coffee", (-2.35, 5.30, top_z), pots=1)   # (draft 3: west, off the phone) (2026-12-20, fit: y 5.20 -> 5.30, the burner hung 5 cm, and the brewer's front post 12 cm, off the counter top's front edge at 4.65)
    # Fridge — east end of counter run
    # (draft 5: on the N wall east of the stove, in the kitchen run — it
    # stood in the SW corner by the front door, where the record player goes)
    make_box("Fridge_Body", (0.80, 5.050, 1.00),
             (0.70, 0.70, 2.00), (0.86, 0.84, 0.80, 1.0))
    # (pass 464) "the quiet hum of the ancient refrigerator" / "The fridge
    # cycled": a body with one 10 cm handle read as a blank wall with a light
    # switch. The freezer door over the fridge door, a long handle on each,
    # the kick grille, a round-shouldered top, magnets and a note.
    fy_ = 4.70
    make_box("Fridge_Handle", (0.52, fy_ - 0.026, 1.02), (0.03, 0.04, 0.62), P.METAL_STEEL)
    make_box("Fridge_Handle_Freezer", (0.52, fy_ - 0.026, 1.72), (0.03, 0.04, 0.28), P.METAL_STEEL)
    make_box("Fridge_Door_Seam", (0.80, fy_ - 0.006, 1.49), (0.70, 0.012, 0.016), (0.40, 0.40, 0.40, 1.0))
    make_box("Fridge_Kick_Grille", (0.80, fy_ - 0.006, 0.06), (0.64, 0.012, 0.09), (0.22, 0.22, 0.24, 1.0))
    for k in range(5):
        make_box(f"Fridge_Kick_Slot_{k}", (0.56 + k * 0.12, fy_ - 0.016, 0.06), (0.08, 0.010, 0.016), (0.50, 0.50, 0.52, 1.0))
    make_box("Fridge_Badge", (1.02, fy_ - 0.006, 1.90), (0.12, 0.012, 0.03), (0.70, 0.70, 0.72, 1.0))
    make_box("Fridge_Note", (0.90, fy_ - 0.006, 1.22), (0.11, 0.012, 0.14), (0.96, 0.94, 0.80, 1.0))
    for k in range(3):
        make_box(f"Fridge_Note_Line_{k}", (0.90, fy_ - 0.015, 1.25 - k * 0.03), (0.08, 0.008, 0.008), (0.30, 0.30, 0.36, 1.0))
    for k, (mx_, mz_, col) in enumerate(((0.90, 1.30, (0.86, 0.22, 0.20, 1.0)), (0.72, 1.14, (0.24, 0.50, 0.80, 1.0)), (1.02, 0.98, (0.94, 0.78, 0.24, 1.0)))):
        make_box(f"Fridge_Magnet_{k}", (mx_, fy_ - 0.016, mz_), (0.032, 0.012, 0.032), col)


def build_east_wing():
    """DRAFT 5 (2026-10-21): the bedroom and the bathroom, east through the
    E wall — a one-bedroom, not a bed behind a partition in the living room
    (the nook took the NE quarter of the only room). The bathroom door stays
    shut ("She hung the uniform on the back of the bathroom door"); the
    bedroom's doorway stands open on the bed, the nightstand lamp and the
    closet ("Walked to the closet")."""
    from _props.furniture import make_bed
    from _props.views import make_view
    x0, x1 = ROOM_W / 2.0, WING_X1
    pal_oak = {"vinyl": COL_FLOOR_OAK, "seam": COL_FLOOR_OAK_SM}
    make_floor("Wing_Floor", ((x0 + 0.2 + x1 + 0.2) / 2.0, ROOM_D / 2.0, 0.0),
               size_x=x1 - x0, size_y=ROOM_D + 0.4, palette=pal_oak, style="plank")
    make_wall("Wing_Wall_E", (x1, ROOM_D / 2.0, 0), length=ROOM_D + 0.4, height=CEIL_Z, axis='Y',
              palette=PAL_APT_WALL, baseboard_face_sign=-1)
    nx = (x0 + 0.2 + x1 + 0.1) / 2.0
    make_wall_with_openings("Wing_Wall_N", (nx, ROOM_D, 0), length=x1 - x0 - 0.1, height=CEIL_Z, axis='X',
                            palette=PAL_APT_WALL, baseboard_face_sign=-1, openings=[(6.0, 1.46, 1.50, 1.48)])   # 2026-11-10 ("look at windows, if they are too small"): was 1.10 x 1.20
    make_wall("Wing_Wall_S", (nx, 0.0, 0), length=x1 - x0 - 0.1, height=CEIL_Z, axis='X',
              palette=PAL_APT_WALL, baseboard_face_sign=+1)
    make_wall("Wing_Wall_Bath", ((x0 + 0.1 + x1 - 0.1) / 2.0, 2.20, 0), length=x1 - x0 - 0.2, height=CEIL_Z, axis='X',
              palette=PAL_APT_WALL, baseboard_face_sign=+1)
    make_ceiling("Wing_Ceil", ((x0 + 0.2 + x1 + 0.2) / 2.0, ROOM_D / 2.0, CEIL_Z), size_x=x1 - x0,
                 size_y=ROOM_D + 0.4, with_grid=False)
    door_col = (0.86, 0.82, 0.74, 1.0)
    # THE BATHROOM DOOR, shut, its casing on the living-room side
    make_box("Bath_Door", (x0, BATH_DOOR_Y, 1.02), (0.05, 0.78, 2.03), door_col)
    make_cyl("Bath_Door_Knob", (x0 - 0.06, BATH_DOOR_Y - 0.30, 0.98), 0.025, 0.05, (0.72, 0.62, 0.36, 1.0), axis='X', segments=8)
    for nm, y_, ln in (("Bath_Door_Casing_S", BATH_DOOR_Y - 0.445, 2.10), ("Bath_Door_Casing_N", BATH_DOOR_Y + 0.445, 2.10)):
        make_box(nm, (x0 - 0.11, y_, ln / 2.0), (0.02, 0.09, ln), COL_WOOD_TRIM)
    make_box("Bath_Door_Casing_Head", (x0 - 0.11, BATH_DOOR_Y, 2.095), (0.02, 0.98, 0.09), COL_WOOD_TRIM)
    # THE BEDROOM DOORWAY, its door swung open against the bath wall's side
    for nm, y_, ln in (("Bed_Door_Casing_S", BED_DOOR_Y - 0.495, 2.10), ("Bed_Door_Casing_N", BED_DOOR_Y + 0.495, 2.10)):
        make_box(nm, (x0 - 0.11, y_, ln / 2.0), (0.02, 0.09, ln), COL_WOOD_TRIM)
    make_box("Bed_Door_Casing_Head", (x0 - 0.11, BED_DOOR_Y, 2.095), (0.02, 1.08, 0.09), COL_WOOD_TRIM)
    make_box("Bed_Door_Leaf", (x0 + 0.10 + 0.44, BED_DOOR_Y - 0.43, 1.045), (0.86, 0.04, 2.01), door_col)
    # the bed, its head on the wing's E wall; the nightstand and its lamp
    bx, by = 6.24, 3.85
    make_bed("Bed", bx, by, head="+X", w=1.50, d=1.90, style="platform",
             frame_col=COL_BED_FRAME, mattress_col=COL_BED_LINEN, sheet_col=COL_BED_LINEN,
             blanket_col=COL_ACCENT_ROSE, pillow_col=P.PAPER, pillows=2, made=True, headboard=False)
    make_box("Nightstand", (6.98, 4.93, 0.36), (0.36, 0.40, 0.72), COL_WOOD_TRIM)
    make_lamp("Nightstand_Lamp", 6.98, 4.93, base_z=0.72, h=0.50, shade_col=COL_BED_LINEN, body_col=P.METAL_BLACK)
    # a low dresser on the bath wall, a rug by the bed
    make_chamfer_box("Bedroom_Dresser", (4.70, 2.535, 0.42), (1.10, 0.45, 0.84), COL_BED_FRAME, chamfer=0.02)
    for di in range(3):
        make_box(f"Bedroom_Dresser_Drawer_{di}", (4.70, 2.765, 0.16 + di * 0.26), (1.00, 0.012, 0.20), COL_WOOD_TRIM)
    make_box("Bedroom_Rug", (4.65, 3.55, 0.012), (1.00, 1.30, 0.02), (0.48, 0.38, 0.42, 1.0))
    # the closet, on the bedroom's N wall
    make_box("Closet_Door", (4.55, ROOM_D - 0.125, 1.00), (0.70, 0.05, 2.00), door_col)
    make_box("Closet_Door_Casing", (4.55, ROOM_D - 0.105, 2.04), (0.80, 0.02, 0.08), COL_WOOD_TRIM)
    # THE UNIFORM (ch12: "She hung the uniform on the back of the bathroom
    # door, where it would air out overnight") — on an over-door hook, on the
    # face the room can see (the door is shut; its back is the bathroom's)
    maroon = (0.50, 0.14, 0.22, 1.0)
    make_box("Bath_Door_Hook", (x0 - 0.04, BATH_DOOR_Y + 0.05, 1.97), (0.03, 0.05, 0.12), (0.62, 0.62, 0.60, 1.0))
    make_chamfer_box("Bath_Door_Uniform_Dress", (x0 - 0.060, BATH_DOOR_Y + 0.05, 1.43), (0.07, 0.40, 0.98), maroon, chamfer=0.02)
    make_box("Bath_Door_Uniform_Collar", (x0 - 0.099, BATH_DOOR_Y + 0.05, 1.85), (0.008, 0.22, 0.10), (0.94, 0.90, 0.84, 1.0))
    make_box("Bath_Door_Uniform_Name_Tag", (x0 - 0.099, BATH_DOOR_Y - 0.06, 1.66), (0.008, 0.07, 0.025), (0.94, 0.90, 0.84, 1.0))
    for si, sy_ in enumerate((-0.22, 0.22)):
        make_chamfer_box(f"Bath_Door_Uniform_Sleeve_{si}", (x0 - 0.060, BATH_DOOR_Y + 0.05 + sy_, 1.70), (0.06, 0.09, 0.36), (0.46, 0.12, 0.20, 1.0), chamfer=0.02)
    make_cyl("Closet_Door_Knob", (4.80, ROOM_D - 0.17, 0.98), 0.025, 0.04, (0.72, 0.62, 0.36, 1.0), axis='Y', segments=8)
    # the bedroom's window onto the back, curtained
    make_window("Bed_Window_N", (6.0, ROOM_D - 0.10, 1.46), width=1.40, height=1.38, see_through=True)
    from _props.structure import make_curtains
    make_curtains("Bed_Window_N_Curtain", (6.0, ROOM_D - 0.10, 1.46), width=1.40, height=1.38,
                  color=(0.72, 0.56, 0.58, 1.0), open_frac=0.28)
    make_view("View_Bed_N", "N", ROOM_D, 6.0, kind="back", ground_z=0.0, span=12.0, seed=8)


def build_decor():
    # clear of the window (2026-09-24: once the clock faced the room it overlapped it)
    make_wall_clock("Clock", (-3.400, 3.65, 2.10),
                    frozen_hour=4, frozen_min=22, facing='+X')
    make_faded_poster("Poster_W", (-3.3965, 1.15, 1.40), into_room=+1)
    make_faded_poster("Poster_E", (3.3965, SOFA_Y, 1.58),   # over the futon (draft 5)
                      palette={"body": COL_ACCENT_ROSE}, into_room=-1)
    make_floor_plant("Plant", (5.25, 5.02, 0.0),   # the bedroom, between the closet and the window (draft 5)
                     palette={"leaf": (0.42, 0.56, 0.42, 1.0)})


def build_ceiling_infra():
    # Candle-and-lamp apartment: no tubes; the under-cabinet strip,
    # the scarf lamp and the blinds' moonlight carry the room
    make_smoke_detector("Smoke", (0.0, 3.0, CEIL_Z))
    make_hvac_vent("HVAC", (-1.0, 5.0, CEIL_Z), width=0.60, depth=0.30)


def build_hero_props():
    """2026-08-03 tail pass: THE DUAL 1219 record player, the
    windowsill (the Hanged Man lives on it), the kettle, the rug +
    the low reading table + fanned cards, the under-cabinet light
    (the apartment's you're-welcome lamp), the futon quilt, the
    step-stool, the scarf lamp, the blinds."""
    # The Dual turntable on its stand, "the record player in the corner"
    # (draft 5: the SW corner, the far end of the rug from the futon)
    make_box("Turntable_Stand", (-3.00, 1.20, 0.30), (0.50, 0.42, 0.60), (0.46, 0.33, 0.21, 1.0))   # (draft 6: lighter — the Dual was a black cut-out in the night view)
    make_box("Turntable_Plinth", (-3.00, 1.20, 0.66), (0.42, 0.36, 0.10), (0.56, 0.40, 0.24, 1.0))
    # (draft 3: platter, spindle, tonearm pivot + arm as profiles)
    make_lathe("Turntable_Platter", (-3.03, 1.20, 0.71), [(0.0, 0.0), (0.15, 0.0), (0.155, 0.02), (0.14, 0.03), (0.0, 0.03)], (0.66, 0.67, 0.68, 1.0), segments=14)
    make_cyl("Turntable_Spindle", (-3.03, 1.20, 0.755), 0.004, 0.03, (0.60, 0.62, 0.63, 1.0), segments=6)
    make_lathe("Turntable_Pivot", (-2.84, 1.33, 0.71), [(0.025, 0.0), (0.025, 0.05), (0.0, 0.05)], (0.60, 0.62, 0.63, 1.0), segments=8)
    make_tube("Turntable_Tonearm", [(-2.84, 1.33, 0.765), (-2.90, 1.28, 0.765), (-3.00, 1.16, 0.752)], 0.006, (0.60, 0.62, 0.63, 1.0), segments=5)
    # The windowsill + the Hanged Man face-up on it
    make_box("W_Sill", (-3.32, 2.5, 0.55), (0.16, 1.90, 0.05), (0.42, 0.30, 0.20, 1.0))
    make_box("HangedMan_Card", (-3.32, 2.20, 0.585), (0.10, 0.07, 0.002), (0.86, 0.82, 0.70, 1.0))
    make_box("HangedMan_Figure", (-3.32, 2.20, 0.587), (0.03, 0.045, 0.002), (0.30, 0.34, 0.52, 1.0))
    # The kettle on the front burner
    make_lathe("Kettle", (-0.68, 4.95, 0.98), [(0.0, 0.0), (0.085, 0.0), (0.095, 0.05), (0.09, 0.13), (0.06, 0.16), (0.035, 0.165), (0.035, 0.18), (0.0, 0.18)], (0.62, 0.64, 0.65, 1.0), segments=12)
    make_tube("Kettle_Spout", [(-0.60, 4.95, 1.06), (-0.53, 4.95, 1.13), (-0.50, 4.95, 1.17)], 0.012, (0.62, 0.64, 0.65, 1.0), segments=6)
    make_tube("Kettle_Bail", [(-0.68, 4.89, 1.14), (-0.68, 4.91, 1.23), (-0.68, 4.99, 1.23), (-0.68, 5.01, 1.14)], 0.008, (0.18, 0.17, 0.16, 1.0), segments=5)
    # The worn rug + the low reading table (daytime footstool) +
    # fanned cards
    # (draft 3: the rug + low table north of the sofa's back, y 2.9)
    make_box("Reading_Rug", (RUG_X, RUG_Y, 0.012), (2.20, 1.80, 0.02), (0.46, 0.34, 0.30, 1.0))
    # (pass 464) "her stage was now the worn patch of rug between the futon
    # and the record player": the rug gets a border and a medallion so the
    # bare place READS as wear — the pile gone to the pale backing in an
    # uneven oval where her feet turn
    make_box("Rug_Worn_Patch", (RUG_X - 0.80, RUG_Y, 0.026), (0.62, 0.46, 0.008), (0.70, 0.62, 0.52, 1.0))
    make_box("Rug_Worn_Patch_B", (RUG_X - 0.72, RUG_Y + 0.10, 0.026), (0.40, 0.58, 0.008), (0.70, 0.62, 0.52, 1.0))
    make_box("Rug_Worn_Patch_Core", (RUG_X - 0.78, RUG_Y + 0.02, 0.034), (0.26, 0.24, 0.008), (0.78, 0.72, 0.62, 1.0))
    bord = (0.36, 0.14, 0.16, 1.0)
    for nm, ox, oy, sx_, sy_ in (("S", 0.0, -0.80, 2.00, 0.08), ("N", 0.0, 0.80, 2.00, 0.08), ("W", -1.00, 0.0, 0.08, 1.52), ("E", 1.00, 0.0, 0.08, 1.52)):
        make_box(f"Reading_Rug_Border_{nm}", (RUG_X + ox, RUG_Y + oy, 0.026), (sx_, sy_, 0.008), bord)
    make_box("Low_Table", (LOW_X, LOW_Y, 0.146), (0.55, 0.55, 0.248), (0.42, 0.30, 0.20, 1.0))   # a footstool block ON the rug (2026-09-23: a top on nothing)
    for ci in range(5):
        make_box(f"Fanned_Card_{ci}", (LOW_X - 0.15 + ci * 0.09, LOW_Y + 0.02 * (ci % 2), 0.276),
                 (0.07, 0.11, 0.002), (0.86, 0.82, 0.70, 1.0))
    # Upper cabinets + THE under-cabinet light
    make_box("Upper_Cabs", (-1.50, 5.23, 1.85), (2.40, 0.34, 0.70), (0.42, 0.32, 0.24, 1.0))   # on the N wall (2026-09-23: 5 cm off it)
    make_box("UnderCab_Light", (-1.50, 5.09, 1.49), (2.30, 0.06, 0.03), (0.98, 0.90, 0.70, 1.0))
    # Futon-ify: the twilight quilt over the sofa/futon
    # (draft 3: folded over the sofa's east arm — it floated in the air
    # at (2.1, 2.4) with nothing under it)
    make_chamfer_box("Twilight_Quilt", F(0.94, 0.0, 0.78), FS(0.34, 0.60, 0.09), (0.34, 0.30, 0.50, 1.0), chamfer=0.03)
    # Step-stool by the bookshelf, the scarf lamp ON a side table (it
    # floated at z 0.6), the blinds
    # (draft 5: the stool by the bookshelf; the side table and its scarf
    # lamp at the futon's N end, by the E outlet)
    make_box("Step_Stool", (-3.20, 0.36, 0.16), (0.36, 0.30, 0.32), (0.46, 0.34, 0.22, 1.0))
    make_table("Side_Table", 3.10, 3.84, w=0.45, d=0.45, h=0.60, wood=(0.36, 0.26, 0.17, 1.0))
    make_lamp("Scarf_Lamp", 3.10, 3.84, base_z=0.60, h=0.55, shade_col=(0.62, 0.34, 0.44, 0.9), body_col=(0.30, 0.22, 0.14, 1.0))
    make_rot_box("Draped_Scarf", (3.17, 3.79, 1.05), (0.20, 0.16, 0.04), (0.56, 0.28, 0.40, 1.0), yaw=0.4, roll=0.25)
    for bi in range(8):
        make_box(f"Blind_Slat_{bi}", (-3.42, 2.5, 0.80 + bi * 0.14), (0.02, 1.80, 0.03), (0.72, 0.70, 0.64, 1.0))   # in the window (2026-09-23: 13 cm into the room)



def build_detail_pass_2026_08():
    """D2 surface breakup + first D3 (adaptive template pass per
    lore/_SET_DETAIL_PLAYBOOK.md). Per-locale wear personality is
    the next pass."""
    wear = (COL_FLOOR_OAK[0] * 0.88, COL_FLOOR_OAK[1] * 0.88, COL_FLOOR_OAK[2] * 0.88, 1.0)
    # (draft 3: the door's own step-in, then the aisle west of the sofa
    # north to the kitchen — the old line ran through the sofa)
    make_traffic_wear("Wear_Entry", [(-0.65, 0.35), (-0.65, 0.9)], width=0.75, tint=wear)
    make_traffic_wear("Wear_Aisle", [(-1.0, 0.9), (-1.0, 1.9)], width=0.5, tint=wear)
    make_floor_stain("Stain_WorkZone", (-1.50, 4.35), radius=0.24,   # in front of the counter (draft 5)
                     tint=(COL_FLOOR_OAK[0] * 0.82, COL_FLOOR_OAK[1] * 0.82, COL_FLOOR_OAK[2] * 0.82, 1.0))
    pw = PAL_APT_WALL["wall"]
    band = (pw[0] * 0.90, pw[1] * 0.90, pw[2] * 0.88, 1.0)
    make_wall_tint_band("Band_W", (-ROOM_W / 2.0 + 0.105, ROOM_D / 2.0, 0.0),
                        length=ROOM_D - 0.4, axis='Y', band_z=CEIL_Z - 0.16, tint=band)
    make_wall_tint_band("Band_E", (ROOM_W / 2.0 - 0.105, ROOM_D / 2.0, 0.0),
                        length=ROOM_D - 0.4, axis='Y', band_z=CEIL_Z - 0.16, tint=band)
    make_wall_outlet("Outlet_W", (-ROOM_W / 2.0, 1.225), axis='Y',   # behind the turntable (draft 5)
                     face_sign=1, aged=True)
    make_wall_outlet("Outlet_E", (ROOM_W / 2.0, ROOM_D * 0.70), axis='Y',
                     face_sign=-1, aged=True)


def build_use_states_d4():
    """D4 use states: the record playing, the reading half-dealt,
    the mug with its ring. A room used at 2am."""
    # (draft 3: the record ON the platter — it lay inside the plinth;
    # the sleeve flat on the floor by the stand — it stood half off it)
    make_cyl("Turntable_Record", (-3.03, 1.2, 0.7425), 0.15, 0.005,
             (0.10, 0.10, 0.11, 1.0), segments=12)
    make_box("Record_Sleeve", (-2.55, 1.20, 0.014), (0.30, 0.30, 0.004),
             (0.50, 0.30, 0.24, 1.0))
    # Tarot: two cards face-up on the rug beside the low table, the
    # deck stacked off-square (draft 3: they lay under the sofa)
    make_box("Tarot_Card_A", (RUG_X - 0.60, RUG_Y - 0.35, 0.024), (0.07, 0.12, 0.004),
             (0.88, 0.84, 0.72, 1.0))
    make_box("Tarot_Card_B", (RUG_X - 0.45, RUG_Y - 0.50, 0.024), (0.07, 0.12, 0.004),
             (0.88, 0.84, 0.72, 1.0))
    # (pass 365) the stack reads as cards: cream edges, a worn lavender back on
    # top — it was one dark purple slab, a black block on the night rug
    make_box("Tarot_Deck", (RUG_X - 0.80, RUG_Y - 0.55, 0.037), (0.075, 0.125, 0.03),
             (0.80, 0.76, 0.66, 1.0))
    make_box("Tarot_Deck_Skew", (RUG_X - 0.795, RUG_Y - 0.555, 0.057), (0.075, 0.125, 0.012),
             (0.52, 0.42, 0.60, 1.0))
    # Coffee mug on the kitchen counter + the ring it left earlier
    make_mug("Counter_Mug", -1.2, 4.95, 0.98, (0.62, 0.28, 0.24, 1.0))
    make_cyl("Counter_MugRing", (-0.95, 4.90, 0.981), 0.045, 0.002,
             (0.38, 0.30, 0.24, 1.0), segments=10)
    # Blanket half-slid off the sofa
    make_chamfer_box("Sofa_Blanket", F(-0.45, -0.05, 0.47), FS(0.55, 0.42, 0.06),
                     (0.46, 0.36, 0.30, 1.0), chamfer=0.02)
    make_chamfer_box("Sofa_Blanket_Drape", F(-0.75, -0.25, 0.22), FS(0.25, 0.30, 0.30),
                     (0.44, 0.34, 0.28, 1.0), chamfer=0.03)

def build_hero_props_2026_09():
    """HERO PROPS FOR THE BLIND CUES (shot_marker_audit, 2026-09-01).

    Four distinct cues; the Tarot_Deck exists (marker only). Built:

    - THE DOOR: FrontDoor_Hinges existed WITHOUT A DOOR — the
      apartment door Nicola knocks at now hangs on them, with its
      knob and chain plate.
    - THE DESK ("She sat at her desk and opened, for the first
      time in three years, the little spiral notebook she had
      used for dream-journaling"): a small writing desk under the
      SE window with the dream journal open on it, a pen, and a
      chair facing it.
    - NATALIE'S PHONE ("Her phone, on the kitchen counter, rang"):
      face-up on the north counter, clear of the mug.
    """
    wood = (0.46, 0.34, 0.24, 1.0)
    wood_dk = (0.38, 0.28, 0.19, 1.0)
    # ── THE DOOR · hung on the existing hinges (x -1.10) ──
    # (pass 545) SHUT in the room's two views; natalie_apartment_night_open
    # (ch18 n78-123, Miriam at the door) swings it in: build_door_open_2026_12
    # (pass 703) a group: the cat (pass 631) and gale twins lost the door —
    # the tag that listed every view overran Blender's 63-character names
    SHUT = "__na_shut"
    make_box("Front_Door" + SHUT, (-0.65, 0.06, 1.05), (0.90, 0.05, 2.10),
             (0.52, 0.40, 0.28, 1.0))
    make_cyl("Front_Door_Knob" + SHUT, (-0.30, 0.105, 1.02), 0.030, 0.040,
             (0.66, 0.56, 0.34, 1.0), axis='Y', segments=8)
    make_box("Front_Door_Chain_Plate" + SHUT, (-0.36, 0.09, 1.45), (0.060, 0.010, 0.030),
             (0.62, 0.62, 0.60, 1.0))
    # ── THE DESK · under the SE window ──
    make_box("Writing_Desk_Top", (1.75, 0.70, 0.74), (0.90, 0.50, 0.04), wood)
    for li2, (lx2, ly2) in enumerate(((1.35, 0.50), (2.15, 0.50),
                                      (1.35, 0.90), (2.15, 0.90))):
        make_lathe(f"Writing_Desk_Leg_{li2}", (lx2, ly2, 0.0), [(0.024, 0.0), (0.028, 0.03), (0.02, 0.08), (0.022, 0.45), (0.03, 0.52), (0.022, 0.60), (0.025, 0.72)], wood_dk, segments=8)
    make_box("Writing_Desk_Apron", (1.75, 0.70, 0.70), (0.82, 0.42, 0.04), wood_dk)
    make_box("Dream_Journal", (1.60, 0.70, 0.766), (0.150, 0.200, 0.012),
             (0.62, 0.54, 0.38, 1.0))
    make_box("Dream_Journal_Wire", (1.516, 0.70, 0.767), (0.010, 0.200, 0.014),
             (0.55, 0.56, 0.58, 1.0))
    make_cyl("Journal_Pen", (1.87, 0.62, 0.7655), 0.005, 0.130,
             (0.24, 0.24, 0.28, 1.0), axis='Y', segments=6)
    # (draft 3: the kit chair, facing the desk; named without the cue
    # word so the desk insert keeps the desk)
    make_chair("Writing_Chair", 1.75, 1.25, yaw=3.14159, wood=wood, w=0.40)
    # ── NATALIE'S PHONE · kitchen counter north (top 0.98) ──
    # (2026-10-02: "Natalies_Phone" carried the closeup-natalie cue word)
    # its screen lit: it rings (ch12) — the phone was a black slab on a dark counter
    # (pass 542) at night it RINGS: "Her phone, on the kitchen counter, rang
    # ... The screen said NICOLA G." (ch12 n66-73) — the incoming-call
    # screen (name bar, red and green buttons); on the lock screen at fov 24
    # its rim and dim wallpaper read as a paperback. By day, the lock screen.
    make_smartphone("Her_Phone__natalie_apartment_night", -1.85, 5.05, (0.9855) - 0.0055, state="call", along="Y", w=0.070, l=0.140)
    make_smartphone("Her_Phone__na_lock", -1.85, 5.05, (0.9855) - 0.0055, state="lock", along="Y", w=0.070, l=0.140)   # (pass 456) a phone, not a dark slab


def build_draft3_2026_09():
    """DRAFT 3 (2026-09-19) · wear personality, cords, both windows'
    outsides. No part name carries a cue word (record · player · card
    · deck · phone · door · desk)."""
    wear = (COL_FLOOR_OAK[0] * 0.86, COL_FLOOR_OAK[1] * 0.86, COL_FLOOR_OAK[2] * 0.86, 1.0)
    cord = (0.16, 0.16, 0.18, 1.0)
    # WEAR · her end of the sofa (the west cushion, the reading end),
    # the kettle path from the rug north to the counter, the desk's
    # edge, the stove-front drip
    make_box("Wear_Her_Seat", F(-0.44, -0.04, 0.4415), FS(0.50, 0.44, 0.003), (0.36, 0.48, 0.50, 1.0))
    make_traffic_wear("Wear_Kettle", [(-0.30, 3.60), (-0.68, 4.45)], width=0.5, tint=wear)   # off the rug to the stove
    make_box("Wear_Desk_Edge", (1.75, 0.47, 0.7615), (0.70, 0.05, 0.003), (0.38, 0.28, 0.19, 1.0))
    make_scuff_band("Wear_Stove_Drip", (0.05, 5.05 - 0.356), 0.40, axis='X', height=0.10, band_z=0.55, tint=(0.62, 0.58, 0.52, 1.0))
    # D3 · the turntable's cord to Outlet_W, the scarf lamp's cord to a
    # south-wall outlet, the kettle-side outlet above the counter
    # over the stand's top and down its west face (2026-09-23: a diagonal through the stand)
    make_tube("Cord_1A", [(-3.10, 1.22, 0.61), (-3.265, 1.22, 0.61)], 0.008, cord, segments=5)
    make_tube("Cord_1B", [(-3.265, 1.22, 0.61), (-3.265, 1.225, 0.30)], 0.008, cord, segments=5)
    make_tube("Cord_1C", [(-3.265, 1.225, 0.30), (-3.385, 1.225, 0.30)], 0.008, cord, segments=5)
    make_wall_outlet("Outlet_S_1", (1.60, 0.0), axis='X', face_sign=1, z=0.30, aged=True)
    make_tube("Cord_2", [(3.16, 3.86, 0.60), (3.385, 3.85, 0.30)], 0.008, cord, segments=5)   # the scarf lamp to Outlet_E
    make_wall_outlet("Outlet_N_1", (-0.90, ROOM_D), axis='X', face_sign=-1, z=1.15, aged=True)
    make_tube("Cord_3", [(-0.62, 5.02, 1.00), (-0.90, ROOM_D - 0.13, 1.15)], 0.008, cord, segments=5)
    # D5 · past the west window: the neighbour's brick wall, one lit
    # window, the live oak's canopy over the gap; past the SE window:
    # the parish street, a far facade, its lamp
    make_box("Out_W_Ground", (-6.0, 2.75, -0.03), (5.0, 9.0, 0.05), (0.30, 0.30, 0.28, 1.0))
    make_box("Out_W_Wall", (-8.0, 2.75, 3.0), (0.4, 12.0, 6.0), (0.46, 0.32, 0.26, 1.0))
    make_box("Out_W_LitWin", (-7.78, 3.4, 1.6), (0.02, 1.0, 1.2), (0.96, 0.82, 0.52, 1.0))
    make_lathe("Out_W_Oak_Trunk", (-6.2, 4.6, 0.0), [(0.30, 0.0), (0.24, 2.0), (0.18, 3.4), (0.0, 3.4)], (0.30, 0.24, 0.18, 1.0), segments=8)
    make_blob("Out_W_Oak_Canopy", (-6.2, 4.4, 4.6), 2.6, (0.24, 0.34, 0.22, 1.0), noise=0.22, seed=17, squash=0.7)
    # (pass 545) the ground in three, round the stairwell below the front
    # door's landing (x -1.40..0.10, y to -3.9: build_door_open_2026_12)
    make_box("Out_S_Ground", (-4.70, -4.0, -0.03), (6.60, 7.0, 0.05), (0.30, 0.30, 0.32, 1.0))
    make_box("Out_S_Ground_E", (4.05, -4.0, -0.03), (7.90, 7.0, 0.05), (0.30, 0.30, 0.32, 1.0))
    make_box("Out_S_Ground_S", (-0.65, -5.70, -0.03), (1.50, 3.60, 0.05), (0.30, 0.30, 0.32, 1.0))
    make_box("Out_S_Facade", (0.0, -8.0, 2.4), (16.0, 0.4, 4.8), (0.52, 0.46, 0.40, 1.0))
    make_lathe("Out_S_Lamp_Pole", (3.2, -3.2, 0.0), [(0.12, 0.0), (0.06, 0.1), (0.05, 3.6), (0.0, 3.6)], (0.28, 0.28, 0.30, 1.0), segments=8)
    make_lathe("Out_S_Lamp_Globe", (3.2, -3.2, 3.6), [(0.0, 0.0), (0.16, 0.06), (0.14, 0.28), (0.0, 0.32)], (0.98, 0.88, 0.66, 1.0), segments=10)


def build_draft4_2026_10():
    """DRAFT 4 (2026-10-09) — the things the prose puts in the room that
    the set did not have. Judgement: "Natalie took off her coat. Hung it
    on the hook. Walked to the closet. Began ... clearing the spare corner
    — the one she had kept, for ten years, as a storage space for things
    she had not, strictly, needed — to make room for a crib." Hanged:
    "a nest woven from discarded dance shoes soft as moth wings, stacks
    of books leaning at precarious Borgesian angles, chipped porcelain
    teacups holding dried herbs, and tarot decks fanned out on the floor
    like fallen leaves." Moon: "the candle she had lit at midnight
    burning low", on the rug among the cards."""
    rose_pale = (0.92, 0.80, 0.78, 1.0)
    porcelain = (0.92, 0.90, 0.86, 1.0)
    # the coat hook by the door and her coat on it
    make_box("Coat_Hook_Rail", (-1.60, 0.115, 1.70), (0.50, 0.03, 0.08), COL_WOOD_TRIM)
    for hi, hx in enumerate((-1.75, -1.45)):
        make_cyl(f"Coat_Hook_{hi}", (hx, 0.16, 1.70), 0.012, 0.06, P.METAL_BLACK, axis='Y', segments=6)
    # (pass 817) hung, not a slab: a flat dark board on a wall reads as a window
    make_hanging_coat("Her_Coat", (-1.75, 0.16, 1.70), (0.0, 1.0), (0.30, 0.28, 0.34, 1.0), length=0.90, width=0.44, seed=4)
    # her work shoes under it, and the soft dance shoes kicked off in the aisle
    for si, (sx_, sy_) in enumerate(((-1.85, 0.30), (-1.66, 0.32))):
        make_chamfer_box(f"Work_Shoe_{si}", (sx_, sy_, 0.04), (0.10, 0.26, 0.08), P.METAL_BLACK, chamfer=0.02)
    for si, (sx_, sy_, yaw) in enumerate(((-1.30, 1.50, 0.5), (-1.15, 1.66, -0.3))):
        make_rot_box(f"Dance_Shoe_{si}", (sx_, sy_, 0.025), (0.08, 0.22, 0.05), rose_pale, yaw=yaw)
    # (the closet is in the bedroom now — build_east_wing)
    # THE SPARE CORNER: the room's NE corner past the fridge, ten years of
    # storage (draft 5: the bed nook it shared is the bedroom now)
    for bi, (bx, by, bz, w, d, h) in enumerate(((1.75, 5.05, 0.20, 0.55, 0.50, 0.40), (1.77, 5.05, 0.60, 0.50, 0.46, 0.40),
                                               (2.17, 5.12, 0.18, 0.30, 0.42, 0.36))):
        make_box(f"Spare_Box_{bi}", (bx, by, bz), (w, d, h), (0.66, 0.54, 0.40, 1.0))
        make_box(f"Spare_Box_{bi}_Tape", (bx, by, bz + h / 2.0 + 0.001), (0.05, d, 0.002), (0.80, 0.72, 0.56, 1.0))
    make_cyl("Spare_Rolled_Rug", (1.80, 4.72, 0.08), 0.08, 0.80, (0.50, 0.36, 0.40, 1.0), axis='X', segments=10)
    make_box("Spare_Record_Crate", (2.17, 5.12, 0.47), (0.32, 0.40, 0.22), (0.46, 0.36, 0.24, 1.0))
    # chipped teacups with dried herbs on the windowsill, past the Hanged Man
    for ti, ty in enumerate((2.70, 2.92, 3.14)):
        make_lathe(f"Herb_Teacup_{ti}", (-3.32, ty, 0.575), [(0.0, 0.0), (0.025, 0.0), (0.03, 0.01), (0.042, 0.055), (0.0, 0.055)], porcelain, segments=10)
        make_blob(f"Herb_Teacup_{ti}_Herbs", (-3.32, ty, 0.632), 0.034, [(0.46, 0.50, 0.32, 1.0), (0.52, 0.44, 0.40, 1.0), (0.40, 0.46, 0.30, 1.0)][ti], noise=0.4, seed=11 + ti, squash=0.5)
    # stacks of books leaning beside the bookshelf
    for bi in range(6):
        make_box(f"Floor_Books_A_{bi}", (-2.02, 0.64, 0.03 + bi * 0.055), (0.26 - (bi % 2) * 0.03, 0.20, 0.05), COL_BOOK_SPINES[bi % len(COL_BOOK_SPINES)])
    for bi in range(5):
        make_rot_box(f"Floor_Books_B_{bi}", (-2.62 + bi * 0.012, 0.74, 0.03 + bi * 0.054), (0.24, 0.18, 0.05), COL_BOOK_SPINES[(bi + 3) % len(COL_BOOK_SPINES)], yaw=0.12 * bi)
    # the candle burned low on the rug, the second deck fanned on the floor
    make_cyl("Rug_Candle_Saucer", (RUG_X + 0.48, RUG_Y - 0.40, 0.026), 0.06, 0.008, porcelain, segments=12)
    make_cyl("Rug_Candle", (RUG_X + 0.48, RUG_Y - 0.40, 0.055), 0.03, 0.05, (0.94, 0.90, 0.80, 1.0), segments=10)
    make_cyl("Rug_Candle_Wick", (RUG_X + 0.48, RUG_Y - 0.40, 0.086), 0.002, 0.012, P.METAL_BLACK, segments=4)
    for ci in range(7):
        a = -0.9 + ci * 0.3
        make_rot_box(f"Floor_Fan_Card_{ci}", (RUG_X + 0.35 + 0.10 * math.sin(a), RUG_Y + 0.35 + 0.10 * math.cos(a), 0.0235 + ci * 0.0006), (0.07, 0.11, 0.0008), (0.86, 0.82, 0.70, 1.0), yaw=-a)


def build_door_open_2026_12():
    """THE DOOR OPEN (pass 545). "She opened the apartment door. She stepped
    back into the middle of the room ... Then feet, climbing the narrow
    stair ... A figure arrived at the landing" (vol5 ch18 n78-82); "Miriam
    set her canvas bag down at the door" (n96); "Natalie locked the door
    behind them" (n123). The door stood shut in every view and the doorway
    opened on nothing. The view natalie_apartment_night_open (a twin of the
    night, cued [view:] at n78 and back at n124) swings the leaf out onto
    the landing on its hinges, and the landing is built behind it for every
    view: a 1.3 m stair hall, the landing a metre deep, the narrow stair
    dropping away south, its rail and newel, a bare bulb (its light is the
    twin view's, in the .tscn). Draft 2 targets: the stair's lower flight
    and the street door at its foot; the chain hanging loose on the open
    leaf; the bulb's glow on the landing's ceiling."""
    OPEN = "__natalie_apartment_night_open"
    door = (0.52, 0.40, 0.28, 1.0)
    # out onto the landing, 95 degrees, back against the stair hall's west
    # wall: swung in, it stood in the room's establish frame and Natalie's
    # closeup, and flat against the room's wall it would hit her coat
    th = math.radians(-95.0)
    hx, hy, L = -1.10, -0.06, 0.90
    cx, cy = hx + math.cos(th) * L / 2.0, hy + math.sin(th) * L / 2.0
    make_rot_box("Front_Door_Open" + OPEN, (cx, cy, 1.05), (L, 0.05, 2.10), door, yaw=th)
    kx, ky = hx + math.cos(th) * 0.78 + 0.045 * math.sin(th), hy + math.sin(th) * 0.78 - 0.045 * math.cos(th)
    make_cyl("Front_Door_Open_Knob" + OPEN, (kx, ky, 1.02), 0.030, 0.040, (0.66, 0.56, 0.34, 1.0), axis='X', segments=8)
    # ── the stair hall: x -1.40..0.10, from the wall's outer face south ──
    hall_wall = (0.60, 0.56, 0.48, 1.0)
    floor_c = (0.36, 0.28, 0.20, 1.0)
    tread = (0.40, 0.31, 0.22, 1.0)
    nose = (0.30, 0.23, 0.16, 1.0)
    X0, X1, Y_IN, Y_END = -1.40, 0.10, -0.10, -3.90
    make_box("Landing_Floor", ((X0 + X1) / 2.0, -0.50, -0.02), (X1 - X0, 1.00, 0.04), floor_c)   # under the threshold to the stair's head
    make_box("Landing_Wall_W", (X0 - 0.05, (Y_IN + Y_END) / 2.0, 0.10), (0.10, Y_IN - Y_END, 5.00), hall_wall)
    make_box("Landing_Wall_E", (X1 + 0.05, (Y_IN + Y_END) / 2.0, 0.10), (0.10, Y_IN - Y_END, 5.00), hall_wall)
    make_box("Landing_Wall_S", ((X0 + X1) / 2.0, Y_END - 0.05, 0.10), (X1 - X0 + 0.20, 0.10, 5.00), hall_wall)
    make_box("Landing_Ceiling", ((X0 + X1) / 2.0, (Y_IN + Y_END) / 2.0, 2.65), (X1 - X0 + 0.20, Y_IN - Y_END, 0.10), (0.70, 0.68, 0.62, 1.0))
    # the narrow stair, dropping south from the landing's edge
    for k in range(12):
        top = -0.18 * (k + 1)
        y0 = -1.0 - 0.24 * k
        make_box(f"Landing_Stair_Step_{k}", ((X0 + X1) / 2.0, y0 - 0.12, top - 0.09), (X1 - X0, 0.24, 0.18), tread)
        make_box(f"Landing_Stair_Nose_{k}", ((X0 + X1) / 2.0, y0 - 0.012, top - 0.012), (X1 - X0, 0.024, 0.024), nose)
    make_box("Landing_Stair_Foot", ((X0 + X1) / 2.0, (-1.0 - 0.24 * 12 + Y_END) / 2.0, -2.18), (X1 - X0, -1.0 - 0.24 * 12 - Y_END, 0.04), floor_c)
    # the rail on the east wall and the newel at the landing's edge
    rail = (0.34, 0.26, 0.18, 1.0)
    make_tube("Landing_Stair_Rail", [(X1 - 0.06, -1.0, 0.90), (X1 - 0.06, -1.0 - 0.24 * 12, 0.90 - 0.18 * 12)], 0.022, rail, segments=6)
    for k in (0, 1):
        make_box(f"Landing_Stair_Rail_Bracket_{k}", (X1 - 0.02, -1.4 - k * 1.6, 0.87 - (0.4 + k * 1.6) * 0.75), (0.06, 0.03, 0.03), (0.30, 0.30, 0.32, 1.0))
    make_box("Landing_Newel", (X1 - 0.08, -1.0, 0.48), (0.09, 0.09, 0.96), rail)
    make_box("Landing_Newel_Cap", (X1 - 0.08, -1.0, 0.98), (0.12, 0.12, 0.04), rail)
    # the bare bulb over the landing
    make_box("Landing_Bulb_Base", ((X0 + X1) / 2.0, -0.55, 2.585), (0.10, 0.10, 0.03), (0.86, 0.84, 0.80, 1.0))
    make_cyl("Landing_Bulb", ((X0 + X1) / 2.0, -0.55, 2.525), 0.035, 0.09, (1.00, 0.92, 0.70, 1.0), segments=8)


def build_borges_2026_12():
    """THE BORGES (pass 549). "The book she had been reading — a slim volume
    of Borges, dog-eared and annotated with cryptic symbols only she
    understood — lay open on the floor. Time forks perpetually toward
    innumerable futures." (vol5 ch12 n63). Open face-up on the floorboards
    between the futon and the low table, at the futon's north end where she
    curled up (n62): the dark cover, the two page blocks splayed up off the
    spine, lines of type, her red marks in the margins, a dog-eared corner.
    Draft 2 targets: the title on its spine as hero art (the user
    generates); a pencil beside it."""
    bx, by, th = 2.38, 3.22, math.radians(24.0)
    c_, s_ = math.cos(th), math.sin(th)

    def W(u, v):
        return (bx + u * c_ - v * s_, by + u * s_ + v * c_)

    cover = (0.18, 0.26, 0.36, 1.0)
    page = (0.92, 0.88, 0.78, 1.0)
    ink = (0.22, 0.20, 0.20, 1.0)
    red = (0.70, 0.16, 0.14, 1.0)
    x, y = W(0.0, 0.0)
    make_rot_box("Borges_Book_Cover", (x, y, 0.003), (0.272, 0.205, 0.006), cover, yaw=th)
    for side, sg in (("L", -1), ("R", 1)):
        x, y = W(sg * 0.066, 0.0)
        make_rot_box(f"Borges_Book_Page_{side}", (x, y, 0.0135), (0.126, 0.196, 0.015), page, yaw=th, pitch=-sg * 0.07)
        for li in range(5):
            x, y = W(sg * 0.068, 0.062 - li * 0.030)
            make_rot_box(f"Borges_Book_Line_{side}_{li}", (x, y, 0.0215 + 0.004 * (0.5 if sg > 0 else 0.5)), (0.088 - 0.01 * (li % 2), 0.004, 0.001), ink, yaw=th)
    for mi, (u, v) in enumerate(((0.118, 0.030), (-0.120, -0.040), (0.112, -0.070))):
        x, y = W(u, v)
        make_rot_box(f"Borges_Book_Mark_{mi}", (x, y, 0.0225), (0.010, 0.018, 0.001), red, yaw=th + 0.6)
    x, y = W(0.110, 0.080)
    make_rot_box("Borges_Book_Dog_Ear", (x, y, 0.0225), (0.026, 0.026, 0.002), (0.82, 0.78, 0.68, 1.0), yaw=th + math.radians(45))


def build_cat_2026_12():
    """(pass 631) "The cat from down the hall had, at some point in the past four
    hours, let itself in through the window and was asleep on the futon in the exact
    spot Nicola had slept. Natalie did not, this morning, evict it" (Moon n192) —
    and "went to sleep on the rug beside the cat" (n196). A grey loaf on the
    futon's seat (top z 0.45), only in natalie_apartment_cat (n192 on)."""
    from _props.creatures import make_cat
    make_cat("Hall_Cat__natalie_apartment_cat", 2.94, 2.72, 0.45, heading='-X', pose='loaf', scale=1.15)



def build_gale_2026_12():
    """THE GALE (vol 5 ch20 n153-156; pass 703). "The tarot cards scattered
    across her floor flew upward as if caught in a gale. Spinning. Revealing
    every face at once — Hanged Man, ..." · "The Hanged Man card — the one she
    had taken with her to the county line ... spun once in the air at shoulder
    height, and settled, face-up, on the low reading table". Only in
    natalie_apartment_gale (`Gale_Aloft_*`: in the air by design, support_audit's
    "aloft"), which strips the floor's cards (Tarot_Card_*,
    Floor_Fan_Card_*): forty cards in the air over the rug, tumbling at
    every angle — faces and lavender backs, a colour plate on the faces — and
    the Hanged Man at shoulder height by the low table, face to the room.

    Draft N+1: motion (the cards are still; a slow spin is a per-part
    animation this pipeline does not have); the faces' figures; the record
    player's corner and the window's light caught on them."""
    import random as _r
    rnd = _r.Random(1153)
    G = "__natalie_apartment_gale"
    face = (0.88, 0.84, 0.72, 1.0)
    back = (0.56, 0.50, 0.66, 1.0)
    arts = ((0.62, 0.22, 0.20, 1.0), (0.22, 0.34, 0.58, 1.0), (0.74, 0.60, 0.22, 1.0),
            (0.30, 0.48, 0.32, 1.0), (0.46, 0.26, 0.50, 1.0))
    for ci in range(40):
        a = rnd.uniform(0.0, 2.0 * math.pi)
        r = rnd.uniform(0.15, 1.15)
        x = RUG_X + 0.25 + r * math.cos(a)
        y = RUG_Y + 0.75 * r * math.sin(a)
        z = rnd.uniform(0.40, 1.85)
        yaw, pitch, roll = rnd.uniform(-3.1, 3.1), rnd.uniform(-1.3, 1.3), rnd.uniform(-1.3, 1.3)
        up = ci % 3 != 2          # two in three show a face
        make_rot_box(f"Gale_Aloft_Tarot_{ci}" + G, (x, y, z), (0.07, 0.12, 0.002), face if up else back,
                     yaw=yaw, pitch=pitch, roll=roll)
        if up:
            # the art plate rides the card's face: offset along the card's normal
            n = _card_normal(yaw, pitch, roll)
            make_rot_box(f"Gale_Aloft_Tarot_{ci}_Art" + G, (x + n[0] * 0.0016, y + n[1] * 0.0016, z + n[2] * 0.0016),
                         (0.052, 0.080, 0.0008), arts[ci % len(arts)], yaw=yaw, pitch=pitch, roll=roll)
    # the Hanged Man at shoulder height by the low table, face to the room's
    # southwest (the insert's lens): an inverted figure, a halo
    hx, hy, hz = LOW_X - 0.25, LOW_Y - 0.05, 1.40
    yaw, pitch, roll = math.atan2(1.1, -0.9) + 0.35, 0.0, 0.30   # turned off the wall's plane, tipped: in the air
    def on_face(u, w):
        d = _turn((u, 0.0016, w), yaw, pitch, roll)   # local +y faces the lens
        return (hx + d[0], hy + d[1], hz + d[2])
    make_rot_box("Gale_Aloft_HangedMan_Card" + G, (hx, hy, hz), (0.075, 0.002, 0.125), face, yaw=yaw, pitch=pitch, roll=roll)
    for nm, (u, w), size, col in (("Figure", (0.0, -0.008), (0.012, 0.0008, 0.060), (0.24, 0.30, 0.52, 1.0)),
                                  ("Halo", (0.0, -0.045), (0.024, 0.0008, 0.024), (0.92, 0.76, 0.26, 1.0)),
                                  ("Bar", (0.0, 0.040), (0.050, 0.0008, 0.008), (0.40, 0.30, 0.20, 1.0))):   # the gallows bar ("Beam" reads as a building member to support_audit)
        make_rot_box(f"Gale_Aloft_HangedMan_Card_{nm}" + G, on_face(u, w), size, col, yaw=yaw, pitch=pitch, roll=roll)


def _turn(v, yaw, pitch, roll):
    """A local offset turned as make_rot_box turns its box (_props.geometry
    _rot3: roll about X, pitch about Y, yaw about Z). Local, not imported:
    the audits record this builder under stubs, and an import of a private
    helper stopped the recording at the first card (pass 703)."""
    x, y, z = v
    y, z = y * math.cos(roll) - z * math.sin(roll), y * math.sin(roll) + z * math.cos(roll)
    x, z = x * math.cos(pitch) + z * math.sin(pitch), -x * math.sin(pitch) + z * math.cos(pitch)
    x, y = x * math.cos(yaw) - y * math.sin(yaw), x * math.sin(yaw) + y * math.cos(yaw)
    return (x, y, z)


def _card_normal(yaw, pitch, roll):
    """The local +Z of a make_rot_box under (yaw, pitch, roll)."""
    return _turn((0.0, 0.0, 1.0), yaw, pitch, roll)


def main():
    clear_scene()
    build_shell()
    build_living_room()
    build_kitchenette()
    build_east_wing()
    build_decor()
    build_ceiling_infra()
    out_path = os.path.normpath(os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/natalie_apartment.glb"))
    print(f"\n[build_natalie_apartment] exporting to {out_path}")
    build_hero_props()
    build_hero_props_2026_09()
    build_detail_pass_2026_08()
    build_use_states_d4()
    build_draft3_2026_09()
    build_draft4_2026_10()
    build_door_open_2026_12()
    build_borges_2026_12()
    build_cat_2026_12()
    build_gale_2026_12()
    # draft 2 (2026-12-20): POLY pack models, when the packs are on disk (see _props/pack_props.py)
    from _props import pack_props as PK
    if os.path.isdir(os.path.join(PK.PACK_ROOT, "HouseAppliances")):
        PK.pack_prop("Fridge_Pack", "HouseAppliances/Prefabs/fridge_01_B.tscn", replace=['Fridge_Body', 'Fridge_Door_Seam', 'Fridge_Kick', 'Fridge_Badge'],
                     also_remove=['Fridge_Handle'], face=["Fridge_Handle"],
                     stretch="box", desat=1.0, match_colour=True, inset=0.012)
    export_glb(out_path)


if __name__ == "__main__":
    main()
