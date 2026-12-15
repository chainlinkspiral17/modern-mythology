"""board_lords_interior — Kai's SKATEBOARD shop on Main (vol7).

REBUILT 2026-08-03 hero-prop pass: the previous build was a
board-GAME store (gondolas of boxed games, dice case, demo table) —
a wrong-shop read of the name. All five vol7 scenes are a skate
shop: "He cleaned the glass on the deck wall" · "Kai took the board
to the back bench, turned on the work lamp" · "Woke the lathe" ·
"the small drawer under the register where he kept the pieces of
paper" · "The three kids sat on the small bench against the front
window that Kai kept for parents waiting on repairs" · "pulled the
kettle out from under the counter… put it on the small electric
burner" · Devon's old desk in the back office with two boxes of
bearings.

Frame: Blender Z-up, y=0 south storefront wall (Main — the
laundromat's sanderling mural across the street), +Y to the back
wall at y=7, x=±4.5, ceiling 2.8. glTF export remaps to Godot
(x, z, -y).

DRAFT 3 (2026-09-19, lore/_VISUAL_PROGRAM.md §3 backgrounds pass; this
scene serves board_lords_interior AND the main_street preset — 15
placements together). Kit furniture (Devon's chair, the counter stool,
the parents' bench); the kettle as a profile with spout and bail on a
coil burner; the work lamp as a clamp, two arms and a cone; the lathe
with a tailstock, tool rest, motor and belt cover and its shavings;
the decks chamfered (a kicked nose is not a plank); pegs under the
parts; the wheels as wheels; the bearings boxes with one flap open;
the front door's push bar and kick plate. THE STREET: Finn's truck is
the kit pickup in the parking lane (it stood on the sidewalk); the
far facade runs the block (30 m) with a corner building each end,
the bookstore window, two parked cars at the far curb, a second
streetlamp, three rain puddles on Main; the near streetlamp on the
sidewalk, not the road. LAYOUT fixes: the repair bench's east end
inside the counter, the office partition through the counter's back,
the wheel bin in the east wall, the bearings boxes in Devon's chair,
the truck on the sidewalk. WEAR: the entry path, two roll-in wheel
lines from the door, three sit patches on the parents' bench, Kai's
stand spot at the deck-wall glass, the kid-height smudge on the front
window, the counter's elbow strip, the bench top's scars. D3: the
door switch, two outlets, cords from the lathe and the lamp, the
EXIT sign over the alley door (lit).
Draft 4 targets: trucks + wheels under three wall decks (complete
boards); a griptape sheet roll; the register's cord; a bell on a
spring over the door; the awning's valance scallops; the laundromat's
interior glow through its window at dusk; Deck: main_street preset +
shot_establish_b for the street's depth.
"""
import os, sys
import math as _cm
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import palette as P
from _props.geometry import clear_scene, make_box, make_chamfer_box, make_cyl, make_lathe, make_tube, make_rot_box, make_blob, export_glb
from _props.furniture import make_chair, make_stool, make_bench
import _props.drones as _DRN
from _props.view_tags import Views as _Views
_VT = _Views("bl", {"m": "bl_mid"})
from _props.charred_wood import make_hexagon
from _props.detail import make_traffic_wear, make_floor_stain, make_light_switch, make_wall_outlet
from _props.vehicles import make_car
from _props.structure import make_floor, make_wall, make_ceiling, make_window, make_wall_with_openings
from _props.store_fixtures import make_counter, make_register
from _props.decor import make_wall_clock, make_floor_plant, make_faded_poster
from _props.safety import make_smoke_detector, make_hvac_vent, make_fluorescent_tube_fixture

ROOM_W = 9.0; ROOM_D = 7.6; CEIL = 2.8   # 2026-09-25: 7.0 → 7.6 so the back office (north of the register's back at y 5.93) holds the alley door's swing AND Devon's desk
PAL_WALL = {"wall": (0.50, 0.46, 0.42, 1.0), "baseboard": (0.24, 0.20, 0.16, 1.0)}
COL_FLOOR = (0.44, 0.34, 0.24, 1.0); COL_SEAM = (0.28, 0.20, 0.14, 1.0)
COL_WOOD = (0.42, 0.30, 0.18, 1.0)
COL_STEEL = (0.58, 0.60, 0.62, 1.0)
COL_GLASS = (0.80, 0.86, 0.90, 0.35)   # daylight in the pane — nothing is transparent here, and shot_insert_door read black off the old dark slab (2026-09-25)
OFFICE_X0, OFFICE_Y1 = 1.3, 10.8   # draft 5: the back office is a ROOM north of the shop (x 1.3 .. 4.5, y ROOM_D .. 10.8)
CROW_X = 4.3   # the kit pickup's cab centre (rear glass 3.61 .. windshield 5.02, recorded)
# Deck graphics — a mixed wall of boards
DECK_TINTS = [(0.72, 0.26, 0.22, 1.0), (0.26, 0.44, 0.62, 1.0), (0.86, 0.72, 0.26, 1.0),
              (0.30, 0.52, 0.36, 1.0), (0.56, 0.34, 0.60, 1.0), (0.88, 0.86, 0.80, 1.0),
              (0.20, 0.22, 0.26, 1.0), (0.80, 0.48, 0.24, 1.0)]


def build_shell():
    make_floor("Floor", (0.0, ROOM_D/2.0, 0.0), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4,
               palette={"vinyl": COL_FLOOR, "seam": COL_SEAM}, style="plank")
    make_wall("Wall_W", (-ROOM_W/2.0, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y', palette=PAL_WALL, baseboard_face_sign=+1)
    # (draft 5) the E wall runs on past the N wall: it is the back office's too
    make_wall("Wall_E", (+ROOM_W/2.0, OFFICE_Y1/2.0, 0), length=OFFICE_Y1+0.4, height=CEIL, axis='Y', palette=PAL_WALL, baseboard_face_sign=-1)
    # Back wall with a gap for the alley door (x ~ +3.4)
    make_wall("Wall_N_W", (-1.0, ROOM_D, 0), length=7.0, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=-1)
    make_box("Wall_N_E", (4.15, ROOM_D, CEIL/2.0), (0.9, 0.20, CEIL), PAL_WALL["wall"])
    make_box("Wall_N_AboveAlley", (3.10, ROOM_D, CEIL-0.30), (1.2, 0.20, 0.60), PAL_WALL["wall"])   # x 2.5..3.7, wall to wall (2026-09-25)
    # the opening under it is 2.5..3.7 and the leaf 2.70..3.60: the wall
    # closes the 20 cm and 10 cm of daylight either side and the 15 cm
    # over the leaf (2026-09-25, doorway_audit OPENING)
    make_wall("Alley_Door_Fill_W", (2.60, ROOM_D, 0), length=0.20, height=CEIL-0.60, axis='X', palette=PAL_WALL, baseboard_face_sign=-1)
    make_wall("Alley_Door_Fill_E", (3.65, ROOM_D, 0), length=0.10, height=CEIL-0.60, axis='X', palette=PAL_WALL, baseboard_face_sign=-1)
    make_box("Alley_Door_Header", (3.15, ROOM_D, 2.125), (0.90, 0.20, 0.15), PAL_WALL["wall"])
    make_wall_with_openings("Wall_S_W", (-(ROOM_W/4.0+0.5), 0.0, 0), length=ROOM_W/2.0-1.0, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1, openings=[(-2.75, 1.55, 2.60, 1.50)])   # cut 2026-10-07: its window was a pane on a solid wall
    make_wall("Wall_S_E", (+(ROOM_W/4.0+0.5), 0.0, 0), length=ROOM_W/2.0-1.0, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1)
    make_box("Wall_S_AboveDoor", (0.0, 0.0, CEIL-0.30), (2.0, 0.20, 0.60), PAL_WALL["wall"])
    make_ceiling("Ceil", (0.0, ROOM_D/2.0, CEIL), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4)
    # (draft 5) THE OFFICE DOOR — "Kai came in two minutes later. Kai closed
    # the door behind him." It was "the alley door": the office was a nook
    # behind a partition and this opening led outside. The alley door is in
    # the office's own N wall now (build_office).
    make_box("Office_Door", (3.15, ROOM_D-0.04, 1.03), (0.90, 0.05, 2.05), (0.40, 0.32, 0.24, 1.0))
    make_cyl("Office_Door_Knob", (2.80, ROOM_D-0.085, 1.02), 0.028, 0.04, COL_STEEL, axis='Y', segments=8)
    # Front door: bell + reversible OPEN/CLOSED + the taped note.
    # DRAFT 5 (2026-11-10): a GLAZED storefront pair. The door was one
    # 1.9 m slab with a "glass" panel laid on its face, so the glass showed
    # the slab: "At eleven-oh-six the bell over the door rang" played on a
    # navy rectangle, and a shop on Main had no Main in its door. Two
    # leaves in a frame, real glass (alpha), the street through it. The
    # panes keep the old slab's two faces (y 0.02 / 0.055), so the OPEN
    # card, the taped note and the street-side CLOSED card still sit on
    # glass and their art rows have not moved.
    frame = (0.26, 0.25, 0.26, 1.0)
    for e, ex in (("W", -0.97), ("E", 0.97)):
        make_box(f"Front_Door_Jamb_{e}", (ex, 0.0, 1.10), (0.06, 0.22, 2.20), frame)
    for e, lx in (("W", -0.47), ("E", 0.47)):                 # each leaf 0.94 wide, x 0 .. +-0.94
        for se, sx in (("In", lx - 0.435), ("Out", lx + 0.435)):
            make_box(f"Front_Door_{e}_Stile_{se}", (sx, 0.0375, 1.10), (0.07, 0.035, 2.16), frame)
        make_box(f"Front_Door_{e}_Rail_Top", (lx, 0.0375, 2.13), (0.80, 0.035, 0.10), frame)
        make_box(f"Front_Door_{e}_Rail_Bottom", (lx, 0.0375, 0.15), (0.80, 0.035, 0.26), frame)
        make_box(f"Front_Door_Glass_{e}", (lx, 0.0375, 1.18), (0.80, 0.035, 1.80), (0.72, 0.80, 0.86, 0.22))
    # (2026-09-22: the bell hangs from a bracket under the header — it
    # floated over the door with nothing holding it)
    make_box("Door_Bell_Bracket", (0.0, 0.16, 2.44), (0.03, 0.12, 0.12), (0.22, 0.20, 0.18, 1.0))
    # (draft 4) a turned brass bell on a coiled spring — "The bell rang"
    make_tube("Door_Bell_Spring", [(0.012 * _cm.sin(t * 1.2), 0.16 + 0.012 * _cm.cos(t * 1.2), 2.38 - t * 0.0055) for t in range(14)],
              0.003, (0.60, 0.60, 0.58, 1.0), segments=4)
    make_lathe("Door_Bell", (0.0, 0.16, 2.225), [(0.05, 0.0), (0.046, 0.01), (0.032, 0.045), (0.018, 0.068), (0.010, 0.078), (0.0, 0.078)],
               (0.74, 0.58, 0.28, 1.0), segments=12)
    make_cyl("Door_Bell_Clapper", (0.0, 0.16, 2.22), 0.007, 0.03, (0.30, 0.26, 0.18, 1.0), segments=5)
    # (draft 3) the push bar and the kick plate
    # (draft 5: a push bar and a kick plate on each leaf, stile to stile)
    for e, lx in (("W", -0.47), ("E", 0.47)):
        # (named for what they are, not "door": the nearest part with the cue's
        # word in it is what marker_aim judges the door shot against)
        make_tube(f"Front_Push_Bar_{e}", [(lx - 0.40, 0.085, 1.02), (lx + 0.40, 0.085, 1.02)], 0.016, COL_STEEL, segments=6)
        for pe, bx in (("In", lx - 0.435), ("Out", lx + 0.435)):
            make_box(f"Front_Push_Bar_{e}_Post_{pe}", (bx, 0.07, 1.02), (0.03, 0.03, 0.03), COL_STEEL)
        make_box(f"Front_Kick_Plate_{e}", (lx, 0.058, 0.15), (0.78, 0.006, 0.22), COL_STEEL)
    make_box("Open_Sign", (0.35, 0.06, 1.55), (0.24, 0.01, 0.16), (0.86, 0.82, 0.72, 1.0))
    # (pass 412) "He wrote a note on a piece of register paper and taped it to
    # the inside of the door above the sign" (ch10_per n65) — "still on the
    # door" Saturday until "He pulled it off" (ch16_shop n8): bl_note
    make_box("Taped_Note__bl_note", (0.35, 0.06, 1.74), (0.14, 0.008, 0.10), (0.94, 0.92, 0.84, 1.0))


def build_deck_wall():
    """The glass-fronted DECK WALL along the west side — the thing
    Kai cleans the glass on."""
    make_box("DeckWall_Back", (-4.44, 3.8, 1.30), (0.06, 4.4, 2.30), (0.30, 0.26, 0.22, 1.0))
    # (2026-10-22: 13 a row, shoulder to shoulder — at 7 a row, 62 cm apart,
    # the wall read as a sparse gallery, not a shop's wall of decks)
    for r in range(2):
        for c in range(13):
            dy = 1.82 + c * 0.33
            dz = 0.85 + r * 1.05
            tint = DECK_TINTS[(r * 5 + c * 3) % len(DECK_TINTS)]
            make_chamfer_box(f"Deck_{r}_{c}", (-4.385, dy, dz), (0.05, 0.22, 0.82), tint, chamfer=0.03)   # (pass 475) flat on the backboard (it hung 2.5 cm off it)
            make_box(f"Deck_{r}_{c}_Stripe", (-4.355, dy, dz + 0.15), (0.04, 0.18, 0.10),
                     DECK_TINTS[(r * 5 + c * 3 + 2) % len(DECK_TINTS)])
    # The glass front Kai cleans — its frame on two end posts, the glass
    # itself as two glints (2026-09-24: a 4.3 x 2.2 m "glass" slab — this
    # pipeline has no alpha, so it rendered as a lavender wall over every
    # deck; the insert_decks / insert_deckwall frames were one flat colour)
    for pe, py_ in (("S", 1.625), ("N", 5.975)):
        make_box(f"DeckWall_Glass_Post_{pe}", (-4.10, py_, 1.225), (0.05, 0.05, 2.45), COL_STEEL)
    make_box("DeckWall_Glass_Frame_T", (-4.10, 3.8, 2.42), (0.05, 4.30, 0.06), COL_STEEL)
    make_box("DeckWall_Glass_Frame_B", (-4.10, 3.8, 0.18), (0.05, 4.30, 0.06), COL_STEEL)
    for gi, (gy, gw) in enumerate(((2.3, 0.03), (2.45, 0.012), (4.9, 0.02))):
        make_box(f"DeckWall_Glint_{gi}", (-4.10, gy, 1.30), (0.004, gw, 2.18), (0.86, 0.90, 0.92, 1.0))


def build_counter():
    """Sales counter, the stool behind it, the small drawer under
    the register, the kettle + electric burner underneath."""
    # make_counter's `depth` is the X extent, `length` the Y —
    # so length>depth built this counter ROTATED 90 DEGREES:
    # a narrow face against the wall and the run jutting into
    # the room. Swapped 2026-08-12 (same bug as the New
    # Orleans bar and the pit stop's lunch counter).
    # out of the door's swing (2026-09-24, the user: doorways obstructed)
    # (draft 5: the counter is NAMED the counter. It was "Register", so
    # [shot:insert counter] resolved to the only part with the word in it —
    # the stool behind it — and three lines "at the counter" played on a wall.)
    top_z = make_counter("Counter", (2.25, 5.380, 0.0), length=1.00, depth=2.40, height=0.95,
                         palette={"formica": (0.52, 0.42, 0.30, 1.0),
                                  "top": (0.30, 0.22, 0.14, 1.0), "kick": (0.24, 0.18, 0.12, 1.0)})
    make_register("Register", (2.6, 5.280, top_z), operator='+Y')   # (pass 453) Devon stands north of it, by the back office
    # The small drawer under the register (the pieces of paper live here)
    make_box("Register_Drawer", (1.75, 4.900, 0.72), (0.40, 0.02, 0.14), (0.34, 0.24, 0.16, 1.0))
    make_box("Register_Drawer_Pull", (1.75, 4.880, 0.72), (0.10, 0.015, 0.03), COL_STEEL)
    # The stool behind the counter
    # (draft 3: the kit stool — turned legs, a foot ring)
    make_stool("Till_Stool", 2.25, 6.15, h=0.72, wood=COL_WOOD)
    # Kettle on its small electric burner, the low shelf at the
    # counter's west end (draft 3: a profile with spout + bail, a coil)
    make_box("Under_Shelf", (0.75, 5.5, 0.28), (0.60, 0.60, 0.03), COL_WOOD)
    make_box("Electric_Burner", (0.75, 5.5, 0.325), (0.26, 0.26, 0.06), (0.22, 0.22, 0.24, 1.0))
    make_lathe("Electric_Burner_Coil", (0.75, 5.5, 0.358), [(0.075, 0.0), (0.085, 0.006), (0.075, 0.012)], (0.30, 0.28, 0.28, 1.0), segments=14, loop=True)
    make_lathe("Kettle", (0.75, 5.5, 0.365), [(0.0, 0.0), (0.085, 0.0), (0.095, 0.05), (0.09, 0.13), (0.06, 0.17), (0.035, 0.175), (0.035, 0.19), (0.0, 0.19)], COL_STEEL, segments=12)
    make_tube("Kettle_Spout", [(0.83, 5.5, 0.45), (0.90, 5.5, 0.52), (0.93, 5.5, 0.56)], 0.012, COL_STEEL, segments=6)
    make_tube("Kettle_Bail", [(0.75, 5.44, 0.53), (0.75, 5.46, 0.62), (0.75, 5.54, 0.62), (0.75, 5.56, 0.53)], 0.008, (0.18, 0.17, 0.16, 1.0), segments=5)


def build_repair_back():
    """The back of the shop: repair bench + work lamp + the lathe,
    each with its own light — 'turned on the back light over the
    repair bench.'"""
    # (draft 3: the bench at x -0.2 — its east end sat 5 cm inside the
    # counter's west end)
    bx = -0.2
    make_chamfer_box("Repair_Bench", (bx, 6.2, 0.45), (2.20, 0.70, 0.90), COL_WOOD)
    make_chamfer_box("Repair_Bench_Top", (bx, 6.2, 0.92), (2.26, 0.76, 0.05), (0.32, 0.24, 0.16, 1.0))
    # A board mid-repair on the bench, trucks off
    make_box("Repair_Board", (bx + 0.15, 6.15, 0.96), (0.80, 0.22, 0.03), DECK_TINTS[1])   # on the bench
    make_box("Repair_Truck_Loose", (bx - 0.45, 6.3, 0.975), (0.16, 0.10, 0.06), COL_STEEL)
    # the bench vise at the east end, the top's scars
    make_box("Repair_Vise_Body", (bx + 0.95, 6.02, 1.00), (0.16, 0.14, 0.11), (0.28, 0.30, 0.32, 1.0))
    make_box("Repair_Vise_Jaw", (bx + 0.95, 5.90, 1.00), (0.16, 0.05, 0.11), (0.28, 0.30, 0.32, 1.0))
    make_cyl("Repair_Vise_Screw", (bx + 0.95, 5.815, 1.00), 0.012, 0.12, COL_STEEL, axis='Y', segments=6)
    for si, (sx, sy, sl, syaw) in enumerate(((bx - 0.6, 6.05, 0.30, 0.3), (bx + 0.4, 6.40, 0.22, -0.5), (bx - 0.1, 6.45, 0.18, 1.1))):
        make_rot_box(f"Wear_Bench_Scar_{si}", (sx, sy, 0.9465), (sl, 0.012, 0.003), (0.22, 0.16, 0.10, 1.0), yaw=syaw)
    # The clamp work lamp (draft 3: a clamp at the bench's back edge,
    # two arms with an elbow, a cone head — the head where its
    # practical already is)
    make_box("Work_Lamp_Clamp", (bx, 6.56, 0.98), (0.06, 0.08, 0.10), (0.20, 0.19, 0.20, 1.0))
    make_tube("Work_Lamp_Arm", [(bx, 6.56, 1.03), (bx + 0.05, 6.50, 1.45), (bx, 6.30, 1.72)], 0.012, (0.20, 0.19, 0.20, 1.0), segments=6)
    make_lathe("Work_Lamp_Head", (bx, 6.25, 1.52), [(0.03, 0.0), (0.035, 0.05), (0.09, 0.16), (0.0, 0.16)], (0.96, 0.86, 0.55, 1.0), segments=10)
    # The single small tube over the bench (its own light)
    make_fluorescent_tube_fixture("Bench_Light", (bx, 6.2, CEIL), length=1.00, width=0.20)
    # The lathe, west of the bench against the N wall (draft 3: a
    # tailstock, a tool rest, the motor under the bed with its belt
    # cover, shavings on the floor)
    make_chamfer_box("Lathe_Bed", (-2.6, 6.35, 1.00), (1.40, 0.40, 0.25), COL_STEEL)
    for lx in (-3.15, -2.05):
        make_box(f"Lathe_Leg_{lx:.2f}", (lx, 6.35, 0.45), (0.14, 0.34, 0.90), (0.30, 0.32, 0.34, 1.0))
    make_cyl("Lathe_Head", (-3.05, 6.35, 1.20), 0.14, 0.24, (0.30, 0.32, 0.34, 1.0), axis='X', segments=10)
    make_cyl("Lathe_Stock", (-2.5, 6.35, 1.18), 0.05, 0.70, COL_WOOD, axis='X', segments=8)
    make_box("Lathe_Tailstock", (-2.05, 6.35, 1.20), (0.14, 0.16, 0.16), (0.30, 0.32, 0.34, 1.0))
    make_cyl("Lathe_Tail_Centre", (-2.16, 6.35, 1.18), 0.012, 0.10, COL_STEEL, axis='X', segments=6)
    make_box("Lathe_Tool_Rest", (-2.55, 6.14, 1.16), (0.30, 0.03, 0.02), (0.30, 0.32, 0.34, 1.0))
    make_box("Lathe_Tool_Rest_Post", (-2.55, 6.14, 1.05), (0.03, 0.03, 0.20), (0.30, 0.32, 0.34, 1.0))   # on the bed (2026-09-22)
    make_box("Lathe_Motor", (-2.85, 6.35, 0.45), (0.28, 0.24, 0.24), (0.24, 0.24, 0.26, 1.0))
    make_box("Lathe_Belt_Cover", (-3.05, 6.35, 0.80), (0.10, 0.14, 0.50), (0.30, 0.32, 0.34, 1.0))
    # (a shallow lathed mound: the recorder boxes a blob by its full
    # radius, squash or not, so a squashed blob on a floor is a clip)
    make_lathe("Lathe_Shavings", (-2.45, 6.05, 0.004), [(0.0, 0.0), (0.24, 0.0), (0.21, 0.02), (0.13, 0.045), (0.0, 0.06)], (0.70, 0.56, 0.36, 1.0), segments=10)
    for ci in range(4):
        make_tube(f"Lathe_Curl_{ci}", [(-2.7 + ci * 0.16, 5.92 + (ci % 2) * 0.07, 0.01), (-2.66 + ci * 0.16, 5.97 + (ci % 2) * 0.07, 0.04), (-2.6 + ci * 0.16, 5.93 + (ci % 2) * 0.07, 0.02)], 0.006, (0.78, 0.64, 0.42, 1.0), segments=4)


def build_office():
    """THE BACK OFFICE (ch12_kai, 66 lines): "The back office was the back
    office. Devon's old desk against the wall, a chair Devon had also left,
    two cardboard boxes of bearings on the floor. Finn sat at the chair. He
    took the cloth out of the bag. He laid the hexagon on the desk. Kai came
    in two minutes later. Kai closed the door behind him ... Kai sat down on
    the box of bearings."

    DRAFT 5 (2026-11-10; CLAUDE.md "build big"). It was a 1.9 x 1.4 m nook
    behind a partition with no door, the camera's back against a wall, and
    the hexagon lay on the SHOP's counter. It is a room now: 3.1 x 3.1,
    north of the shop through the door in the N wall; the desk on the E
    wall with the hexagon on it, Devon's chair, the two boxes where Kai
    sits within reach of the desk, a parts shelf, the alley door in its own
    N wall ("He went around to the back. He pulled the truck out of the
    alley")."""
    import math as _m
    ox0, ox1, oy0, oy1 = OFFICE_X0, ROOM_W/2.0, ROOM_D, OFFICE_Y1
    cx = (ox0 + ox1) / 2.0
    fy0, fy1 = oy0 + 0.2, oy1 + 0.1                # its floor and ceiling start past the shop's (no shared strip)
    fcy, fd = (fy0 + fy1) / 2.0, fy1 - fy0
    make_floor("Office_Floor", (cx, fcy, 0.0), size_x=ox1 - ox0 + 0.2, size_y=fd,
               palette={"vinyl": COL_FLOOR, "seam": COL_SEAM}, style="plank")
    make_wall("Office_Wall_W", (ox0, (oy0 + oy1) / 2.0 + 0.1, 0), length=oy1 - oy0 + 0.2, height=CEIL, axis='Y', palette=PAL_WALL, baseboard_face_sign=+1)
    make_wall_with_openings("Office_Wall_N", (cx, oy1, 0), length=ox1 - ox0 + 0.4, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=-1,
                            openings=[(2.25, 1.05, 0.95, 2.10)])
    make_ceiling("Office_Ceil", (cx, fcy, CEIL), size_x=ox1 - ox0 + 0.2, size_y=fd, with_grid=False, with_stains=True)
    # the alley door: a steel leaf, closed, its bar
    make_box("Alley_Door", (2.25, oy1 - 0.04, 1.05), (0.95, 0.05, 2.10), (0.34, 0.36, 0.38, 1.0))
    make_box("Alley_Door_Bar", (2.25, oy1 - 0.08, 1.02), (0.70, 0.03, 0.05), COL_STEEL)
    # ── Devon's old desk against the E wall, its drawers to the room ──
    dx, dy = ox1 - 0.10 - 0.40, 9.30               # 0.75 deep, 1.40 long
    make_chamfer_box("Devon_Desk", (dx, dy, 0.37), (0.75, 1.40, 0.74), COL_WOOD)
    for k, ky in enumerate((dy - 0.40, dy + 0.40)):
        make_box(f"Devon_Desk_Drawer_{k}", (dx - 0.385, ky, 0.55), (0.02, 0.40, 0.14), (0.34, 0.24, 0.16, 1.0))
        make_box(f"Devon_Desk_Drawer_{k}_Pull", (dx - 0.4025, ky, 0.55), (0.015, 0.10, 0.03), COL_STEEL)
    # the chair Devon also left, facing the desk
    make_chair("Devon_Chair", dx - 0.80, dy, yaw=-_m.pi / 2.0, wood=COL_WOOD, w=0.42)
    # the gooseneck lamp at the desk's north end
    make_cyl("Devon_Desk_Lamp_Base", (dx + 0.18, dy + 0.52, 0.755), 0.07, 0.03, COL_STEEL, segments=10)
    make_box("Devon_Desk_Lamp_Arm", (dx + 0.18, dy + 0.52, 0.92), (0.02, 0.02, 0.30), COL_STEEL)
    make_box("Devon_Desk_Lamp_Head", (dx + 0.10, dy + 0.44, 1.08), (0.14, 0.12, 0.08), (0.30, 0.30, 0.32, 1.0))
    make_box("Devon_Desk_Lamp_Bulb", (dx + 0.10, dy + 0.44, 1.035), (0.08, 0.07, 0.01), (1.0, 0.92, 0.72, 1.0))
    # ── THE HEXAGON on its cloth, on the desk ("He laid the hexagon on the desk") ──
    # (pass 400) vol 7 ch12, the back office only (board_lords_office); one
    # look in every room (_props/charred_wood), ~25 cm across ("about ten
    # inches") — it was drawn twice that here, on a cloth 0.6 m wide.
    top = 0.74
    hx0, hy0 = dx - 0.02, dy - 0.10
    make_box("Hexagon_Cloth__board_lords_office", (hx0, hy0, top + 0.004), (0.46, 0.36, 0.008), (0.82, 0.78, 0.70, 1.0))
    make_hexagon(hx0, hy0, top + 0.008, tag="board_lords_office", aria=(-0.17, -0.12), aria_yaw=-0.35)
    # ── the two cardboard boxes of bearings, on the floor by the desk's
    # north end (Kai sits on one and looks at the hexagon) ──
    for bi, bx in enumerate((3.00, 3.42)):
        make_box(f"Bearings_Box_{bi}", (bx, oy1 - 0.10 - 0.20, 0.16), (0.34, 0.28, 0.32), (0.60, 0.48, 0.32, 1.0))
    make_rot_box("Bearings_Box_1_Flap", (3.42, oy1 - 0.10 - 0.36, 0.33), (0.34, 0.14, 0.008), (0.64, 0.52, 0.36, 1.0), roll=1.1)
    make_box("Bearings_Box_0_Label", (3.00, oy1 - 0.10 - 0.342, 0.18), (0.16, 0.004, 0.10), (0.92, 0.90, 0.84, 1.0))
    # the bare bulb over the room
    make_cyl("Office_Bulb_Cord", (2.90, 9.20, CEIL - 0.15), 0.006, 0.30, (0.20, 0.20, 0.22, 1.0), segments=4)
    make_lathe("Office_Bulb", (2.90, 9.20, CEIL - 0.40), [(0.015, 0.0), (0.03, 0.03), (0.035, 0.08), (0.02, 0.10), (0.0, 0.10)], (1.0, 0.92, 0.72, 1.0), segments=8)
    # ── a parts shelf on the W wall: four steel shelves, boxed wheels and trucks ──
    sx, sy0, sy1 = ox0 + 0.10 + 0.21, 8.45, 9.85
    for k, (px, py) in enumerate(((sx - 0.19, sy0), (sx + 0.19, sy0), (sx - 0.19, sy1), (sx + 0.19, sy1))):
        make_box(f"Office_Shelf_Post_{k}", (px, py, 0.95), (0.03, 0.03, 1.90), COL_STEEL)
    for k, sz in enumerate((0.25, 0.75, 1.25, 1.75)):
        make_box(f"Office_Shelf_{k}", (sx, (sy0 + sy1) / 2.0, sz), (0.41, sy1 - sy0 + 0.03, 0.025), COL_STEEL)
        for b in range(4):
            col = ((0.62, 0.50, 0.34, 1.0), (0.30, 0.34, 0.44, 1.0), (0.66, 0.30, 0.24, 1.0), (0.82, 0.78, 0.66, 1.0))[(k + b) % 4]
            make_box(f"Office_Shelf_{k}_Box_{b}", (sx, sy0 + 0.20 + b * 0.33, sz + 0.0125 + 0.09), (0.30, 0.26, 0.18), col)
    # ── the tool board on the N wall over the boxes (D2: the wall behind
    # Kai's seat was bare plaster) ──
    by = oy1 - 0.10
    make_box("Tool_Board", (3.62, by - 0.008, 1.55), (1.40, 0.016, 0.80), (0.66, 0.54, 0.36, 1.0))
    for k, (tx, tz) in enumerate(((3.08, 1.72), (3.34, 1.72), (3.60, 1.72))):       # three skate tools: a T
        make_box(f"Tool_T_{k}_Bar", (tx, by - 0.026, tz + 0.06), (0.16, 0.02, 0.03), COL_STEEL)
        make_box(f"Tool_T_{k}_Stem", (tx, by - 0.026, tz - 0.035), (0.03, 0.02, 0.16), COL_STEEL)
    for k, tx in enumerate((3.86, 3.98, 4.10, 4.22)):                              # wrenches, short to long
        make_box(f"Tool_Wrench_{k}", (tx, by - 0.022, 1.74 - k * 0.02), (0.03, 0.012, 0.18 + k * 0.04), COL_STEEL)
    for k, tx in enumerate((3.10, 3.42)):                                           # rolls of grip tape on a rod
        make_cyl(f"Tool_Grip_Roll_{k}", (tx, by - 0.066, 1.34), 0.05, 0.24, (0.10, 0.10, 0.11, 1.0), axis='X', segments=10)
    make_cyl("Tool_Grip_Rod", (3.26, by - 0.066, 1.34), 0.008, 0.70, COL_STEEL, axis='X', segments=6)
    for k, tx in enumerate((2.94, 3.58)):
        make_box(f"Tool_Grip_Rod_Bracket_{k}", (tx, by - 0.041, 1.34), (0.02, 0.05, 0.03), COL_STEEL)
    for k, tx in enumerate((3.86, 4.06, 4.26)):                                     # spare trucks on pegs
        make_box(f"Tool_Truck_{k}", (tx, by - 0.04, 1.34), (0.15, 0.048, 0.05), (0.50, 0.52, 0.55, 1.0))
    # a mat inside the alley door, the light switch by the office door
    make_box("Office_Mat", (2.25, oy1 - 0.10 - 0.42, 0.008), (0.80, 0.55, 0.016), (0.26, 0.24, 0.22, 1.0))
    make_light_switch("Office_Switch", (2.48, oy0), axis='X', face_sign=1, z=1.25, aged=True)
    # ── behind the counter, where the nook was: a stock shelf on the E wall ──
    kx, ky0, ky1 = ox1 - 0.10 - 0.21, 6.35, 7.25
    for k, (px, py) in enumerate(((kx - 0.19, ky0), (kx + 0.19, ky0), (kx - 0.19, ky1), (kx + 0.19, ky1))):
        make_box(f"Stock_Shelf_Post_{k}", (px, py, 0.85), (0.03, 0.03, 1.70), COL_STEEL)
    for k, sz in enumerate((0.30, 0.85, 1.40)):
        make_box(f"Stock_Shelf_{k}", (kx, (ky0 + ky1) / 2.0, sz), (0.41, ky1 - ky0 + 0.03, 0.025), COL_STEEL)
        for b in range(3):
            make_box(f"Stock_Shelf_{k}_Box_{b}", (kx, ky0 + 0.16 + b * 0.29, sz + 0.0125 + 0.08), (0.30, 0.24, 0.16), DECK_TINTS[(k * 3 + b) % len(DECK_TINTS)])


def build_retail():
    """Small-parts retail: bearings/trucks/wheels/wax pegwall on the
    E wall, plus the waiting bench under the front window."""
    make_box("Parts_Pegboard", (4.375, 4.0, 1.35), (0.05, 2.00, 0.95), (0.62, 0.56, 0.46, 1.0))
    for r in range(3):
        for c in range(5):
            py = 3.2 + c * 0.40
            pz = 1.05 + r * 0.30
            make_box(f"Part_{r}_{c}", (4.315, py, pz), (0.07, 0.16, 0.14),
                     [(0.72, 0.26, 0.22, 1.0), COL_STEEL, (0.86, 0.72, 0.26, 1.0)][(r + c) % 3])
            make_cyl(f"Parts_Peg_{r}_{c}", (4.33, py, pz + 0.09), 0.005, 0.05, COL_STEEL, axis='X', segments=5)
    # Wheels in a low bin (draft 3: the bin off the east wall; the
    # wheels as wheels — rounded edges, a bearing seat)
    make_chamfer_box("Wheel_Bin", (4.1, 2.4, 0.275), (0.55, 0.55, 0.55), COL_WOOD)   # on the floor
    for wi in range(4):
        make_lathe(f"Wheel_{wi}", (4.0 + (wi % 2) * 0.18, 2.3 + (wi // 2) * 0.18, 0.545),   # on the bin (2026-09-22: 7 cm over it)
                   [(0.03, 0.0), (0.06, 0.0), (0.07, 0.012), (0.07, 0.078), (0.06, 0.09), (0.03, 0.09), (0.03, 0.0)],
                   (0.92, 0.88, 0.66, 1.0), segments=12)
    # Front window + the parents' bench under it (NO staged board
    # games — the mural across Main does the window's work)
    # anchored on the wall's room face, built toward the room (2026-09-23: the glass was inside the wall)
    make_window("Win_S", (-2.75, 0.10, 1.55), width=2.60, height=1.50, room_dir=+1, see_through=True)
    # (draft 3: the kit bench)
    make_bench("Wait_Bench", -2.75, 0.55, length=1.80, wood=COL_WOOD, h=0.45)


def build_decor():
    make_wall_clock("Clock", (0.0, ROOM_D - 0.100, CEIL-0.45), frozen_hour=10, frozen_min=5, facing='-Y')   # on the N wall's face (2026-09-25: literal 6.9 floated when the room grew)
    make_floor_plant("Plant", (-4.0, 0.8, 0.0),
                     palette={"leaf": (0.36, 0.48, 0.30, 1.0), "pot": (0.66, 0.40, 0.26, 1.0)})
    for pi, py in enumerate((1.5, 2.6)):
        make_faded_poster(f"Poster_E_{pi}", (ROOM_W/2.0-0.05 - 0.0535, py, 1.55), into_room=-1)
    make_smoke_detector("Smoke", (0.0, ROOM_D/2.0, CEIL))
    make_hvac_vent("HVAC", (-2.0, ROOM_D-0.5, CEIL), width=0.80, depth=0.40)
    # Shop lighting: two tubes over the retail floor (a shop earns
    # them; the bench has its own)
    for j, ypos in enumerate((1.8, 4.0)):
        make_fluorescent_tube_fixture(f"Fluor_{j}", (0.0, ypos, CEIL), length=1.40, width=0.34)


def build_hero_props():
    """The prose-anchored objects (2026-08-31 wave · 5 blind cue ids):

    · THE SANDERLING MURAL + THE PATCH — Janet Halfmoon's thirty-foot
      sanderling on the brick wall ACROSS Main, seen through Win_S.
      Built at the ch10 state: the center patch has taken most of the
      body and, this week, the head ("mostly a flat black shape with
      a beak and one foot"). The street ground plane rides along so
      the far facade doesn't float (ground-plane rule).
    · THE HEXAGON — Olaf's eight cedar pieces on a cloth on the
      counter: six in the ring, the face in the center, the AR I A
      piece beside (ch12: Kai sits on the bearings box and looks).
    · THE BREAD — Hans's Wednesday rye on its board, one cut slice
      (ch10: "The bread was good. The bread was always good.")
    · THE PHONE — Kai's phone face-up on the counter (the patch
      photos, Tem's midnight message).
    """
    # ── Main street + the far facade (through the front window) ──
    # (draft 3: the road ends at the curbs — y -8.0..-2.3; it used to run
    # under both sidewalks, so a car at the curb read as mid-lane)
    make_box("Main_Street", (0.0, -5.15, -0.03), (30.0, 5.7, 0.06),
             (0.30, 0.30, 0.32, 1.0))
    make_box("Main_Sidewalk_Near", (0.0, -1.10, 0.02), (30.0, 1.80, 0.10),
             (0.55, 0.54, 0.50, 1.0))
    make_box("Main_Curb_Near", (0.0, -2.15, 0.03), (30.0, 0.30, 0.12),
             (0.52, 0.52, 0.50, 1.0))
    make_box("Main_Sidewalk_Far", (0.0, -8.45, 0.02), (30.0, 0.90, 0.10),
             (0.55, 0.54, 0.50, 1.0))
    make_box("Across_Facade", (0.0, -9.05, 2.20), (18.0, 0.25, 4.40),
             (0.46, 0.32, 0.26, 1.0))
    # the mural panel: beach bands, then the bird, then the substrate's patch
    make_box("Sanderling_Mural_Sky", (-2.75, -8.90, 2.55), (6.0, 0.06, 1.30),
             (0.72, 0.76, 0.78, 1.0))
    make_box("Sanderling_Mural_Wet", (-2.75, -8.90, 1.62), (6.0, 0.06, 0.60),
             (0.56, 0.62, 0.64, 1.0))
    make_box("Sanderling_Mural_Sand", (-2.75, -8.90, 1.02), (6.0, 0.06, 0.65),
             (0.74, 0.68, 0.56, 1.0))
    make_chamfer_box("Sanderling_Body__bl_bird", (-3.30, -8.845, 1.80), (1.60, 0.05, 0.78),
                     (0.88, 0.87, 0.84, 1.0))
    make_chamfer_box("Sanderling_Head__bl_bird", (-2.32, -8.845, 2.24), (0.46, 0.05, 0.42),
                     (0.88, 0.87, 0.84, 1.0))
    make_box("Sanderling_Beak__bl_bird", (-1.98, -8.85, 2.22), (0.30, 0.04, 0.07),
             (0.28, 0.26, 0.24, 1.0))
    make_box("Sanderling_Leg__bl_bird", (-3.05, -8.85, 1.22), (0.06, 0.04, 0.44),
             (0.30, 0.28, 0.26, 1.0))
    # the patch · "a hole in the wall that opened onto nothing", "at its
    # edges, a small shimmer" · body first, the head this week. (2026-11-08)
    # IN FRONT of the bird it ate: at y -8.855 its face stood 2 cm behind
    # the sanderling's (front -8.82), so the bird showed through the hole.
    # LocaleVoid makes it a void at load (unlit black, a far starfield, the
    # shimmer at its rim); the builder colour is only the fallback.
    make_box("Mural_Patch__bl_mid", (-3.30, -8.805, 1.80), (1.15, 0.03, 1.02),
             (0.0, 0.0, 0.0, 1.0))
    make_box("Mural_Patch_Head__bl_mid", (-2.32, -8.805, 2.24), (0.52, 0.03, 0.46),
             (0.0, 0.0, 0.0, 1.0))
    # (pass 407) THE PATCH BY CHAPTER. The two above are the ch9-ch12 state
    # (the base views: "taken the head this week"). Earlier, ch2-ch6: "about
    # three feet on a side, in the center of the sanderling's body. The bird's
    # head and tail and feet were intact." In ch16 it has stopped, and "The
    # sanderling's bird-shape was gone. The brick under the patch was bare."
    make_box("Mural_Patch_Small__bl_early", (-3.30, -8.805, 1.80), (0.92, 0.03, 0.92), (0.0, 0.0, 0.0, 1.0))
    # ch16: the bird is gone (bl_bird leaves the late views). The bare brick
    # itself is not drawn: a panel there stood in front of the beach-band
    # pictures (FACES-IN) — a late-state picture of the wall is the way.

    # ── the counter still life ──
    # (pass 386) the counter's SURFACE. 0.95 is the underside of its 6 cm
    # top: the bread board, the knife, the bearings tray and the phone lay
    # wholly inside the slab, the loaf and the bearing sets up to their
    # waists in it (buried_flat_audit).
    top = 1.01
    # (pass 412) Hans's bread: "Hans came in with bread wrapped in the cloth …
    # He set it on the counter" (ch9_tuesday n54), "He had bread in the cloth"
    # (ch10_per n13) — on the counter from those lines on only: bl_bread
    make_box("Bread_Board__bl_bread", (1.45, 5.35, top + 0.015), (0.46, 0.32, 0.03),
             (0.56, 0.42, 0.26, 1.0))
    # (pass 457) a LOAF with a cut end and two slices — it was a brown brick
    from _props.objects import make_loaf, make_smartphone
    make_loaf("Bread_Loaf__bl_bread", 1.36, 5.38, top + 0.03, along="X", length=0.24, r=0.085, crust=(0.74, 0.54, 0.28, 1.0))
    make_box("Bread_Knife__bl_bread", (1.45, 5.18, top + 0.035), (0.34, 0.035, 0.012),
             COL_STEEL)

    # (draft 5: the hexagon is on Devon's desk in the back office, where the
    # text lays it — build_office.) In its place, what three shop lines cut
    # to ("a man ... who needed bearings"): the bearings for sale, a tray of
    # boxed sets by the register. [shot:insert bearings] used to show Devon's
    # two cartons in the office.
    make_box("Bearings_Tray", (3.10, 5.20, top + 0.01), (0.44, 0.30, 0.02), (0.30, 0.22, 0.14, 1.0))
    for bi in range(8):
        make_box(f"Bearings_Set_{bi}", (2.95 + (bi % 4) * 0.10, 5.13 + (bi // 4) * 0.14, top + 0.045), (0.08, 0.11, 0.05),
                 DECK_TINTS[(bi * 3 + 1) % len(DECK_TINTS)])
    make_smartphone("Shop_Phone", 1.90, 5.78, top, state="text", along="X", w=0.075, l=0.16)   # (pass 457) "At eight-fifteen Lena texted"


def build_main_street_2026_09():
    """MAIN STREET, SMOLVUD (re-homing pass, 2026-09-01). Eight vol7
    segments walk this block on a road backdrop; the interior builder
    already carries Main + the mural. This gives the street a face
    from the sidewalk side: Board Lords' awning and sign, the CLOSED
    sign in the door, the laundromat door + window and the shoe-repair
    window flanking the mural on the far facade, a streetlamp at the
    curb, Finn's truck at the curb (ch5: "Finn's truck was at the
    curb"). Presets: main_street (sidewalk, looking across).
    Draft 2: the Daily Grind's corner four blocks down as a far band,
    rain puddles on Main, the bookstore window.
    """
    # Board Lords' front: awning + sign on the parapet, CLOSED sign
    make_box("Shop_Awning", (0.0, -0.62, 2.55), (4.0, 1.00, 0.06), (0.30, 0.34, 0.42, 1.0))
    for ai, ax in enumerate((-1.85, 1.85)):
        make_box(f"Shop_Awning_Arm_{ai}", (ax, -0.60, 2.50), (0.04, 1.02, 0.04), (0.20, 0.20, 0.22, 1.0))   # reaches the wall face and the awning
    # (2026-11-08, the Deck: "sign text not visible, cutting through roof")
    # the walls stop at CEIL (2.8) and the roof slab overhangs the front by
    # 0.2, but the sign spans 2.60..3.10 — the roof cut through its letters.
    # The parapet the comment above always meant: the front rises past the
    # roof, covering its overhang, and the sign hangs on its face.
    make_box("Facade_Parapet", (0.0, -0.05, CEIL + 0.30), (ROOM_W + 0.4, 0.30, 0.70), PAL_WALL["wall"])
    make_box("Facade_Parapet_Cap", (0.0, -0.05, CEIL + 0.665), (ROOM_W + 0.5, 0.36, 0.04), (0.50, 0.46, 0.42, 1.0))
    make_box("Shop_Sign", (0.0, -0.23, 2.95), (2.40, 0.06, 0.50), (0.22, 0.18, 0.16, 1.0))
    make_box("Shop_Sign_Letters", (0.0, -0.265, 2.95), (2.00, 0.01, 0.22), (0.88, 0.80, 0.52, 1.0))
    make_box("Closed_Sign", (0.55, 0.014, 1.35), (0.22, 0.008, 0.14), (0.90, 0.88, 0.82, 1.0))   # on the door glass, street side
    # the far facade's breaks: laundromat (east of the mural), shoe repair (west)
    make_box("Laundromat_Door", (2.4, -8.92, 1.05), (0.95, 0.04, 2.10), (0.66, 0.64, 0.60, 1.0))
    make_box("Laundromat_Window", (4.2, -8.92, 1.55), (2.00, 0.03, 1.40), (0.55, 0.62, 0.66, 0.6))
    make_box("Laundromat_Sign", (3.3, -8.90, 3.05), (3.60, 0.04, 0.50), (0.24, 0.40, 0.52, 1.0))
    make_box("Shoe_Repair_Window", (-6.0, -8.92, 1.50), (1.40, 0.03, 1.30), (0.50, 0.46, 0.40, 0.6))
    make_box("Shoe_Repair_Sign", (-6.0, -8.90, 2.85), (1.60, 0.04, 0.40), (0.42, 0.30, 0.22, 1.0))
    # streetlamp on the near sidewalk (draft 3: it stood in the road,
    # just off the curb), a lathed base, the arm as a tube
    make_lathe("Streetlamp_Pole", (-4.0, -1.6, 0.07), [(0.14, 0.0), (0.14, 0.06), (0.08, 0.10), (0.06, 0.6), (0.05, 4.3), (0.0, 4.3)], (0.28, 0.28, 0.30, 1.0), segments=8)
    make_tube("Streetlamp_Arm", [(-4.0, -1.6, 4.30), (-3.7, -1.6, 4.36), (-3.3, -1.6, 4.36)], 0.03, (0.28, 0.28, 0.30, 1.0), segments=6)
    make_box("Streetlamp_Head", (-3.2, -1.6, 4.25), (0.40, 0.22, 0.14), (0.92, 0.88, 0.72, 1.0))
    # (pass 407) a pickup at the curb — Kai's in ch5 ("Your truck's at the
    # shop"); Finn's is "in your parking lot" (ch12). Was: Finn's truck in the
    # parking lane along Main (draft 3: the kit
    # pickup; the 09-07 move to "the curb" put the old box body on the
    # sidewalk, y -2.15..-0.35 — the sidewalk is -2.0..-0.2)
    make_car("Toyota_Truck", 4.6, -3.25, 4.9, (0.44, 0.48, 0.42, 1.0), pickup=True, along="X")
    # (pass 407) no crow on the cab roof: "The crow stayed on Finn's shoulder"
    # (ch5) — and on the road (ch2), at Finn's (ch9), on the dashboard (ch12).
    # ── draft 3 · the block ──
    # the far facade's corner buildings (taller, other brick), the
    # bookstore window west of the shoe repair
    make_box("Across_Corner_W", (-12.0, -9.10, 2.75), (6.0, 0.35, 5.50), (0.52, 0.40, 0.34, 1.0))
    make_box("Across_Corner_E", (12.0, -9.10, 2.60), (6.0, 0.35, 5.20), (0.40, 0.36, 0.34, 1.0))
    make_box("Across_Corner_W_Cornice", (-12.0, -8.90, 5.40), (6.2, 0.10, 0.20), (0.62, 0.50, 0.42, 1.0))
    make_box("Bookstore_Window", (-8.0, -8.92, 1.45), (1.60, 0.03, 1.30), (0.42, 0.36, 0.30, 0.6))
    make_box("Bookstore_Sign", (-8.0, -8.90, 2.70), (1.80, 0.04, 0.40), (0.26, 0.22, 0.30, 1.0))
    for ci, (cx_, col_) in enumerate(((-6.8, (0.30, 0.32, 0.36, 1.0)), (9.2, (0.62, 0.20, 0.16, 1.0)))):
        make_car(f"Far_Car_{ci}", cx_, -7.0, 4.3, col_, along="X")
    make_lathe("Streetlamp_Far_Pole", (6.0, -8.3, 0.07), [(0.14, 0.0), (0.14, 0.06), (0.08, 0.10), (0.06, 0.6), (0.05, 4.3), (0.0, 4.3)], (0.28, 0.28, 0.30, 1.0), segments=8)
    make_tube("Streetlamp_Far_Arm", [(6.0, -8.3, 4.30), (6.0, -8.0, 4.36), (6.0, -7.6, 4.36)], 0.03, (0.28, 0.28, 0.30, 1.0), segments=6)
    make_box("Streetlamp_Far_Head", (6.0, -7.5, 4.25), (0.22, 0.40, 0.14), (0.92, 0.88, 0.72, 1.0))
    for pi_, (px_, py_, pr_) in enumerate(((-3.0, -5.5, 0.7), (2.2, -6.6, 0.55), (-7.5, -3.6, 0.8))):
        make_cyl(f"Main_Puddle_{pi_}", (px_, py_, 0.003), pr_, 0.004, (0.30, 0.32, 0.36, 1.0), segments=20)   # (draft 4) dark wet, not pale discs


def build_draft3_2026_09():
    """DRAFT 3 (2026-09-19) · wear and infrastructure — see the module
    docstring. Names carry none of the scene's cue words (deck · door ·
    lathe · bread · hexagon · phone · sanderling · patch · note ·
    window · crow)."""
    floor_dk = (0.38, 0.29, 0.20, 1.0)
    make_traffic_wear("Wear_Path_Entry", [(0.0, 0.4), (0.0, 3.0), (1.8, 3.0), (1.8, 4.6)], width=0.55, tint=floor_dk)
    make_traffic_wear("Wear_Path_Back", [(-0.6, 4.6), (-0.6, 5.5)], width=0.45, tint=floor_dk)
    # two roll-in wheel lines from the door (kids ride in)
    for ri, rx in enumerate((-0.09, 0.09)):
        make_box(f"Wear_Roll_{ri}", (rx + 0.5, 1.7, 0.012), (0.03, 2.6, 0.003), (0.30, 0.23, 0.16, 1.0))
    # three sit patches on the parents' bench, Kai's stand spot at the
    # deck-wall glass, the smudge at kid height on the front window
    for si, sx in enumerate((-3.35, -2.75, -2.15)):
        make_box(f"Wear_Sit_{si}", (sx, 0.55, 0.4515), (0.42, 0.30, 0.003), (0.36, 0.26, 0.16, 1.0))
    make_floor_stain("Wear_Stand_Glass", (-3.75, 3.8), radius=0.30, tint=floor_dk, segments=10)
    make_box("Wear_Win_Smudge", (-2.75, 0.104, 1.05), (1.40, 0.004, 0.10), (0.62, 0.66, 0.68, 0.5))
    make_box("Wear_Elbow", (2.25, 5.03, 0.9479), (2.20, 0.06, 0.003), (0.24, 0.17, 0.11, 1.0))
    # D3
    make_light_switch("Switch_1", (1.15, 0.0), axis='X', face_sign=1, z=1.25, aged=True)
    make_wall_outlet("Outlet_N_1", (-2.4, ROOM_D), axis='X', face_sign=-1, z=0.35, aged=True)
    make_tube("Cord_1", [(-2.85, 6.47, 0.35), (-2.4, ROOM_D - 0.14, 0.35)], 0.008, (0.16, 0.16, 0.18, 1.0), segments=5)
    make_wall_outlet("Outlet_N_2", (-0.6, ROOM_D), axis='X', face_sign=-1, z=1.10, aged=True)
    make_tube("Cord_2", [(-0.23, 6.60, 0.98), (-0.6, ROOM_D - 0.14, 1.10)], 0.008, (0.16, 0.16, 0.18, 1.0), segments=5)
    # the EXIT sign over the alley door (its practical is in the tscn)
    make_box("Exit_Sign", (3.15, ROOM_D - 0.13, 2.62), (0.32, 0.06, 0.16), (0.30, 0.10, 0.08, 1.0))   # on the wall (2026-09-22: 3 cm off it)
    make_box("Exit_Sign_Face", (3.15, ROOM_D - 0.162, 2.62), (0.26, 0.004, 0.10), (0.96, 0.30, 0.22, 1.0))



def build_draft4_2026_10():
    """DRAFT 4 (2026-10-09, the overnight run), from vol 7 ch 2/5/9/10/12/16.

    The retail floor was empty linoleum between the deck wall and the
    counter. A skate shop's floor:
    - THE RACK of complete boards ("The board was in the rack. The rack
      was full. The board was on the bottom.") — a floor rack, boards
      standing on their tails, trucks and wheels on, the customers'
      repairs among the stock;
    - the NEW DECKS on the wall behind the counter ("Kai went to the wall
      behind the counter where the new decks were") — the office
      partition's face, Lena's Tide Pool Geometries run among them;
    - a rounder of hoodies on the floor's east side;
    - the counter's things: Devon's chipped Tidewater mug, the small
      wooden box under the counter Jameson's tokens went into;
    - a roll of griptape on the repair bench;
    - across Main, the drone at the laundromat's downspout ("The drone
      over the laundromat was, this morning, fixing a downspout").
    """
    from _props.drones import make_drone
    steel_dk = (0.30, 0.32, 0.34, 1.0)
    urethane = (0.92, 0.88, 0.66, 1.0)
    # ── the rack ──
    rx0, rx1, ry = -2.40, -0.60, 3.40
    make_box("Board_Rack_Base", ((rx0 + rx1) / 2.0, ry, 0.025), (rx1 - rx0, 0.45, 0.05), COL_WOOD)
    for ui, ux in enumerate((rx0 + 0.025, rx1 - 0.025)):
        make_box(f"Board_Rack_Upright_{ui}", (ux, ry + 0.13, 0.4575), (0.05, 0.05, 0.815), COL_WOOD)
    # (pass 475) the boards stand on the base and lean on the rail: they hung
    # 2 cm over the base and 3 cm short of a rail above their tops
    make_box("Board_Rack_Rail", ((rx0 + rx1) / 2.0, ry + 0.13, 0.84), (rx1 - rx0, 0.05, 0.05), COL_WOOD)
    for bi in range(7):
        bx = rx0 + 0.18 + bi * 0.24
        tint = DECK_TINTS[(bi * 3 + 1) % len(DECK_TINTS)]
        make_chamfer_box(f"Rack_Board_{bi}_Deck", (bx, ry + 0.11, 0.455), (0.20, 0.015, 0.80), tint, chamfer=0.006)
        make_box(f"Rack_Board_{bi}_Grip", (bx, ry + 0.1015, 0.455), (0.18, 0.002, 0.76), (0.12, 0.12, 0.13, 1.0))
        for ti, tz in enumerate((0.185, 0.725)):
            make_box(f"Rack_Board_{bi}_Truck_{ti}", (bx, ry + 0.135, tz), (0.16, 0.035, 0.04), steel_dk)
            for wi, wx in enumerate((-0.09, 0.09)):
                make_cyl(f"Rack_Board_{bi}_Wheel_{ti}_{wi}", (bx + wx, ry + 0.165, tz), 0.026, 0.028, urethane, axis='X', segments=10)
    # (pass 407) no cracked Tess in the rack: Mateo's board comes in "under his
    # arm" (ch9) and goes home with him ("Mateo had the board"; he skates it, ch16).
    # ── the new decks behind the counter (draft 5: on the N wall — the
    # partition they hung on is gone with the office nook) ──
    ny = ROOM_D - 0.10 - 0.015
    for di in range(6):
        dx = 1.00 + di * 0.28
        tint = (0.24, 0.26, 0.28, 1.0) if di in (2, 3) else DECK_TINTS[(di * 5 + 2) % len(DECK_TINTS)]
        make_chamfer_box(f"NewDeck_{di}", (dx, ny, 1.55), (0.22, 0.03, 0.82), tint, chamfer=0.01)
        if di in (2, 3):   # Lena's Tide Pool Geometries: long black curves on a deep gray ground
            make_box(f"NewDeck_{di}_Line", (dx, ny - 0.017, 1.55), (0.02, 0.004, 0.70), (0.06, 0.06, 0.07, 1.0))
        make_box(f"NewDeck_{di}_Peg", (dx, ny, 1.975), (0.04, 0.03, 0.03), COL_STEEL)
    # ── the hoodie rounder ──
    hx, hy = 1.30, 2.40
    make_lathe("Rounder_Base", (hx, hy, 0.0), [(0.32, 0.0), (0.30, 0.04), (0.05, 0.06), (0.0, 0.06)], COL_STEEL, segments=14)
    make_cyl("Rounder_Pole", (hx, hy, 0.68), 0.02, 1.24, COL_STEEL, segments=8)
    make_lathe("Rounder_Ring", (hx, hy, 1.30), [(0.52, 0.0), (0.55, 0.015), (0.52, 0.03), (0.49, 0.015)], COL_STEEL, segments=24, loop=True)
    for ki in range(4):
        a = ki * _cm.pi / 2.0
        make_tube(f"Rounder_Spoke_{ki}", [(hx, hy, 1.30), (hx + 0.52 * _cm.cos(a), hy + 0.52 * _cm.sin(a), 1.30)], 0.008, COL_STEEL, segments=4)
    hood = [(0.20, 0.22, 0.26, 1.0), (0.52, 0.18, 0.16, 1.0), (0.30, 0.40, 0.30, 1.0), (0.78, 0.74, 0.66, 1.0)]
    for si in range(8):
        a = si * _cm.pi / 4.0 + 0.2
        make_chamfer_box(f"Rounder_Shirt_{si}", (hx + 0.56 * _cm.cos(a), hy + 0.56 * _cm.sin(a), 0.97), (0.08, 0.40, 0.62),
                         hood[si % 4], chamfer=0.03, yaw=a)
        # its hanger: the hook over the ring, the shoulders into the hood
        make_tube(f"Rounder_Shirt_{si}_Hanger", [(hx + 0.52 * _cm.cos(a), hy + 0.52 * _cm.sin(a), 1.33),
                                                 (hx + 0.56 * _cm.cos(a), hy + 0.56 * _cm.sin(a), 1.32),
                                                 (hx + 0.56 * _cm.cos(a), hy + 0.56 * _cm.sin(a), 1.25)], 0.005, COL_STEEL, segments=4)
    # ── the counter's things ──
    # (pass 386) on the counter's surface (1.01): it stood 6 cm into the top
    make_lathe("Tidewater_Mug", (1.55, 5.10, 1.01), [(0.040, 0.0), (0.043, 0.01), (0.045, 0.10), (0.0, 0.095)], (0.88, 0.86, 0.80, 1.0), segments=12)
    make_box("Tidewater_Mug_Chip", (1.55 - 0.044, 5.10, 1.105), (0.008, 0.02, 0.012), (0.70, 0.56, 0.40, 1.0))
    make_box("Tidewater_Mug_Band", (1.55, 5.10, 1.06), (0.092, 0.092, 0.012), (0.24, 0.40, 0.52, 1.0))
    make_box("Token_Box", (0.52, 5.66, 0.33), (0.16, 0.10, 0.07), (0.50, 0.34, 0.20, 1.0))
    make_box("Token_Box_Lid", (0.52, 5.66, 0.37), (0.17, 0.11, 0.01), (0.42, 0.28, 0.16, 1.0))
    # ── griptape on the repair bench ──
    make_cyl("Griptape_Roll", (-1.05, 6.40, 1.005), 0.06, 0.26, (0.10, 0.10, 0.11, 1.0), axis='X', segments=12)
    make_box("Griptape_Sheet", (-0.85, 6.02, 0.948), (0.24, 0.40, 0.003), (0.12, 0.12, 0.13, 1.0))
    # ── across Main: the laundromat's downspout and the drone at it ──
    make_tube("Laundromat_Downspout", [(5.6, -8.88, 4.35), (5.6, -8.88, 0.30), (5.6, -8.70, 0.14)], 0.05, (0.46, 0.46, 0.46, 1.0), segments=8)
    # (pass 407) on the base views (ch9-ch12) only: the downspout "had come off
    # in the wind on Sunday night" (ch9), so not in ch2 or ch5; gone by ch16
    with _VT.tagged("m", _DRN):
        make_drone("Drone_Laundromat", 5.6, -8.15, 3.30, arm_down=True)




def build_jameson_deck():
    """JAMESON'S BROKEN DECK (vol 7 ch2_morning; pass 702). "Jameson laid the
    broken deck on the counter — a clean snap across the middle, the wood
    bright at the break. Kai picked up the front half and turned it over. /
    The graphics on the bottom were a piece by Lena — ... the Octopus Garden
    series, a hundred decks total, of which Jameson's was, by the small
    numbered stamp at the tail, deck number forty-one." Then (n106) "He set it
    on the counter beside the broken deck. The new deck's graphics were a work
    in the same hand ... long curving black lines on a deep gray ground" and
    (n113) Jameson takes both away.

    On the counter's customer edge: the tail half grip up, the front half
    turned over (Lena's octopus up), the bright plies at both broken ends
    (views board_lords_interior_early_deck + _decks, group bl_brk); the new
    deck from the March run beside them (board_lords_interior_early_decks).

    Draft N+1: the stamp's "41" as lettering; the octopus as a figure (a
    mantle and curling arms, not three blobs); the forty tokens Kai puts in
    the box under the counter (n114)."""
    top = 1.01                      # make_counter: base + height + 0.06
    grip = (0.10, 0.10, 0.11, 1.0)
    ply = (0.88, 0.76, 0.54, 1.0)   # "the wood bright at the break"
    ply_dk = (0.46, 0.34, 0.22, 1.0)
    T = "__bl_brk"
    # the tail half, grip up, its broken end to the east
    ax, ay, hl, w, th = 1.40, 4.94, 0.40, 0.21, 0.013   # south of Devon's Tidewater mug (1.55, 5.10)
    make_box("Jameson_Deck_Tail_Ply" + T, (ax, ay, top + th / 2.0), (hl, w, th), ply_dk)
    make_box("Jameson_Deck_Tail_Grip" + T, (ax - 0.005, ay, top + th + 0.0008), (hl - 0.03, w - 0.012, 0.0016), grip)
    make_box("Jameson_Deck_Tail_Break" + T, (ax + hl / 2.0 + 0.002, ay, top + th / 2.0), (0.004, w - 0.004, th - 0.002), ply)
    make_rot_box("Jameson_Deck_Tail_Kick" + T, (ax - hl / 2.0 - 0.055, ay, top + 0.035), (0.12, w, th), ply_dk, pitch=0.45)   # pitch + lifts the -x (outer) end
    # the front half, turned over: Lena's Octopus Garden up, the stamp at the
    # break end (the tail's numbering rides the other half; the stamp is a
    # small dark square), angled a little where Kai set it back down
    bx, by, yaw = 1.92, 5.06, 0.18
    make_rot_box("Jameson_Deck_Front_Ply" + T, (bx, by, top + th / 2.0), (hl, w, th), ply_dk, yaw=yaw)
    make_rot_box("Jameson_Deck_Front_Art" + T, (bx, by, top + th + 0.0008), (hl - 0.02, w - 0.01, 0.0016), (0.10, 0.34, 0.40, 1.0), yaw=yaw)
    import math as _m
    cyaw, syaw = _m.cos(yaw), _m.sin(yaw)

    def at(u, v, z):
        return (bx + u * cyaw - v * syaw, by + u * syaw + v * cyaw, z)
    for k, (u, v, r, col) in enumerate(((0.04, 0.01, 0.060, (0.92, 0.46, 0.22, 1.0)),
                                        (-0.08, -0.04, 0.030, (0.92, 0.46, 0.22, 1.0)),
                                        (-0.12, 0.05, 0.026, (0.56, 0.30, 0.60, 1.0)),
                                        (0.13, -0.05, 0.022, (0.56, 0.30, 0.60, 1.0)))):
        make_cyl(f"Jameson_Deck_Front_Octo_{k}" + T, at(u, v, top + th + 0.0022), r, 0.0012, col, segments=12)
    for k, (u, v, ln, a) in enumerate(((-0.02, -0.06, 0.12, 0.5), (-0.05, 0.05, 0.10, -0.6), (0.10, 0.06, 0.08, 0.9))):
        make_rot_box(f"Jameson_Deck_Front_Arm_{k}" + T, at(u, v, top + th + 0.0024), (ln, 0.010, 0.0012),
                     (0.92, 0.46, 0.22, 1.0), yaw=yaw + a)
    make_rot_box("Jameson_Deck_Front_Break" + T, at(-hl / 2.0 - 0.002, 0.0, top + th / 2.0), (0.004, w - 0.004, th - 0.002), ply, yaw=yaw)
    make_rot_box("Jameson_Deck_Front_Stamp" + T, at(-hl / 2.0 + 0.04, 0.06, top + th + 0.0024), (0.022, 0.016, 0.0012),
                 (0.08, 0.08, 0.09, 1.0), yaw=yaw)
    # the new deck (n106), the Tide Pool Geometry run: graphic up, along the
    # counter north of the halves
    N = "__board_lords_interior_early_decks"
    nx, ny, L = 1.75, 5.36, 0.80
    make_box("New_Deck_Ply" + N, (nx, ny, top + th / 2.0), (L - 0.16, w, th), ply_dk)
    make_box("New_Deck_Art" + N, (nx, ny, top + th + 0.0008), (L - 0.18, w - 0.01, 0.0016), (0.28, 0.29, 0.30, 1.0))
    for sgn in (-1, 1):
        make_rot_box(f"New_Deck_Kick_{'E' if sgn > 0 else 'W'}" + N, (nx + sgn * ((L - 0.16) / 2.0 + 0.054), ny, top + 0.035),
                     (0.12, w, th), ply_dk, pitch=-sgn * 0.45)
    for k, (u, v, ln, a) in enumerate(((-0.18, 0.03, 0.22, 0.25), (-0.02, -0.04, 0.26, -0.20),
                                       (0.14, 0.02, 0.20, 0.35), (0.06, 0.06, 0.14, -0.55))):
        make_rot_box(f"New_Deck_Line_{k}" + N, (nx + u, ny + v, top + th + 0.0024), (ln, 0.006, 0.0012),
                     (0.04, 0.04, 0.05, 1.0), yaw=a)


def main():
    clear_scene()
    build_shell()
    build_deck_wall()
    build_counter()
    build_jameson_deck()
    build_repair_back()
    build_office()
    build_retail()
    build_hero_props()
    build_main_street_2026_09()
    build_decor()
    build_draft3_2026_09()
    build_draft4_2026_10()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/board_lords_interior.glb"))
    print(f"\n[build_board_lords_interior] exporting to {out}")
    export_glb(out)

if __name__ == "__main__":
    main()
