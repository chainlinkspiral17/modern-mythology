"""Jesse's Bedroom — vol6 — Jesse (the music kid). DARK/WARM palette
(plum-charcoal walls, amber accent) and a musician's prop set: a guitar
on a stand + a practice amp, a record-crate + turntable, headphones,
egg-crate acoustic foam on one wall, a bed (draft 5, 2026-10-10: "In his
bedroom he sits on the edge of the bed ... He puts the notebook on the
nightstand. He gets in bed" — drafts 1-4 had a futon on the floor), warm string lights, and lyric sheets pinned up — so it reads
unmistakably as Jesse's, not a reskin of Diego's."""
import os, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import palette as P
from _props.geometry import clear_scene, make_box, make_cyl, export_glb
from _props.objects import make_smartphone, make_electric_guitar
from _props.structure import make_floor, make_wall, make_ceiling, make_crown_molding, make_window, make_wall_with_openings
from _props.views import make_view
from _props.store_fixtures import make_counter, make_counter_bullnose, make_register
from _props.shelving import make_snack_aisle, make_endcap
from _props.food_service import make_coffee_pots, make_donut_display
from _props.decor import make_wall_clock, make_floor_plant, make_faded_poster, make_calendar
from _props.safety import make_smoke_detector, make_hvac_vent, make_fluorescent_tube_fixture, make_ceiling_speaker
from _props.furniture import make_bed

ROOM_W = 4.8; ROOM_D = 5.1; CEIL = 2.6
WIN_W = (3.05, 1.46, 1.60, 1.48)   # 2026-11-10: was 1.10 x 1.10, sill 0.95   # (along y, z, w, h) — the west window's cut
# Plum-charcoal walls, amber accent — dark and warm, a practice-space vibe.
PAL_WALL = {"wall": (0.34, 0.29, 0.33, 1.0), "baseboard": (0.20, 0.16, 0.18, 1.0)}
COL_FLOOR = (0.34, 0.28, 0.24, 1.0); COL_CARPET = (0.40, 0.36, 0.38, 1.0); COL_SEAM = (0.20, 0.16, 0.14, 1.0); COL_WOOD = (0.40, 0.30, 0.20, 1.0)
COL_ACCENT = (0.86, 0.56, 0.28, 1.0)     # warm amber
COL_FOAM = (0.22, 0.20, 0.22, 1.0)       # acoustic foam
COL_BLANKET = (0.52, 0.30, 0.28, 1.0)    # warm rust futon blanket

def build_shell():
    make_floor("Floor", (0.0, ROOM_D/2.0, 0.0), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4,
               palette={"vinyl": COL_CARPET, "seam": COL_CARPET})   # wall-to-wall carpet, no seams (2026-10-08: "puts the phone face-down on the carpet")
    # the W wall gets a window over the bed's foot (2026-10-21, the Deck:
    # "interiors need more windows"): the side yard and the neighbour's
    # roof. The N window stays THE window the prose opens ("Through the
    # open window, the cicadas are loud").
    make_wall_with_openings("Wall_W", (-ROOM_W/2.0, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y',
                            palette=PAL_WALL, baseboard_face_sign=+1, openings=[WIN_W])
    make_wall("Wall_E", (+ROOM_W/2.0, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y',
              palette=PAL_WALL, baseboard_face_sign=-1)
    make_wall_with_openings("Wall_N", (0.0, ROOM_D, 0), length=ROOM_W+0.4, height=CEIL, axis='X',
              palette=PAL_WALL, baseboard_face_sign=-1, openings=[(0.0, 1.60, 1.50, 1.30)])   # cut 2026-10-07: the window was a pane on a solid wall; 2026-11-10: 1.50 x 1.30 (was 1.20 x 1.00)
    make_wall("Wall_S_W", (-(ROOM_W/4.0+0.5), 0.0, 0), length=ROOM_W/2.0-1.0, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1)
    make_wall("Wall_S_E", (+(ROOM_W/4.0+0.5), 0.0, 0), length=ROOM_W/2.0-1.0, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1)
    make_box("Wall_S_AboveDoor", (0.0, 0.0, CEIL-0.30), (2.0, 0.20, 0.60), PAL_WALL["wall"])
    make_ceiling("Ceil", (0.0, ROOM_D/2.0, CEIL), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4, with_grid=False)
    for nm, ax, length, wx, wy in [
            ("Crown_W", 'Y', ROOM_D, -ROOM_W/2.0+0.10, ROOM_D/2.0),
            ("Crown_E", 'Y', ROOM_D, +ROOM_W/2.0-0.10, ROOM_D/2.0),
            ("Crown_N", 'X', ROOM_W, 0.0, ROOM_D-0.10),
            ("Crown_S", 'X', ROOM_W, 0.0, +0.10)]:
        make_crown_molding(nm, wall_x=wx, wall_y=wy, length=length, axis=ax, ceil_z=CEIL, palette={"wood": COL_WOOD})

def build_bed():
    # A twin on a frame (draft 5, 2026-10-10: "sits on the edge of the bed",
    # "sitting on the floor with his back against his bed" — not a futon).
    bx, by = -ROOM_W/4.0, ROOM_D - 0.15 - 0.92   # head to the N wall (2026-09-10)
    # the shared futon (2026-09-07: the pillow and blanket sat inside
    # the mattress)
    make_bed("Bed", bx, by, head="+Y", w=1.10, d=1.96, style="frame",
             frame_col=(0.28, 0.22, 0.18, 1.0), mattress_col=(0.72, 0.66, 0.60, 1.0),
             blanket_col=COL_BLANKET, pillow_col=(0.86, 0.78, 0.66, 1.0), pillows=1, made=True)

def build_desk_lamp():
    # Desk doubles as the turntable / gear bench.
    dx, dy = +ROOM_W/4.0, ROOM_D - 0.45   # 13 cm off the N wall (2026-09-07: it stood mid-room)
    make_box("Desk_Top", (dx, dy, 0.74), (1.00, 0.60, 0.04), COL_WOOD)
    for li in range(4):
        lx, ly = dx+(-0.44,+0.44,-0.44,+0.44)[li], dy+(-0.24,-0.24,+0.24,+0.24)[li]
        make_box(f"Desk_Leg_{li}", (lx, ly, 0.36), (0.04, 0.04, 0.72), COL_WOOD)
    make_box("Lamp_Base", (dx-0.30, dy+0.20, 0.78), (0.10, 0.10, 0.04), P.METAL_BLACK)
    make_cyl("Lamp_Arm", (dx-0.30, dy+0.20, 0.96), 0.012, 0.30, P.METAL_BLACK)
    # the head on the arm's top (2026-09-23: 10 cm off it and 1 cm over it)
    make_cyl("Lamp_Head", (dx-0.26, dy+0.20, 1.15), 0.06, 0.08, COL_ACCENT)
    # Turntable on the desk + a record on the platter
    make_box("Turntable", (dx+0.14, dy+0.02, 0.79), (0.42, 0.44, 0.08), P.METAL_BLACK)
    # on the deck (2026-09-23: 1.5 cm over it)
    make_cyl("Turntable_Platter", (dx+0.14, dy+0.02, 0.835), 0.16, 0.01, (0.14, 0.14, 0.16, 1.0), segments=16)
    make_cyl("Record_Spinning", (dx+0.14, dy+0.02 + 0.700 - 0.700, 0.843), 0.15, 0.006, (0.08, 0.08, 0.09, 1.0), segments=16)
    # Headphones resting on the desk edge (band + two cups)
    make_cyl("Headphone_Band", (dx-0.30, dy-0.14, 0.84), 0.10, 0.02, COL_ACCENT, axis='Y', segments=12)
    for hs in (-1, +1):
        make_cyl(f"Headphone_Cup_{hs:+d}", (dx-0.30, dy-0.14+hs*0.10, 0.80), 0.06, 0.06, P.METAL_BLACK, axis='Y', segments=10)

def build_posters():
    # Band posters along the west wall
    for pi in range(3):
        px = -ROOM_W/2.0+0.05
        py = (0.9, 1.75, 4.35)[pi]   # either side of the west window (2026-10-21)
        make_faded_poster(f"Poster_Band_{pi}", (px + 0.0535, py, 1.55), into_room=+1, kind="band")   # show bills (2026-10-08)

def build_win():
    # anchored on the wall's room face, built toward the room (2026-09-23: the glass was inside the wall)
    make_window("Window_N", (0.0, ROOM_D - 0.10, 1.60), width=1.50, height=1.30, see_through=True)   # 2026-11-10 ("look at windows, if they are too small"): was 1.20 x 1.00, head 2.00
    make_window("Window_W", (-ROOM_W/2.0 + 0.10, WIN_W[0], WIN_W[1]), width=WIN_W[2] - 0.10, height=WIN_W[3] - 0.10,
                axis='Y', room_dir=+1, see_through=True)
    from _props.structure import make_curtains
    make_curtains("Window_W_Curtain", (-ROOM_W/2.0 + 0.10, WIN_W[0], WIN_W[1]), width=WIN_W[2] - 0.10,
                  height=WIN_W[3] - 0.10, axis='Y', room_dir=+1, color=(0.30, 0.22, 0.26, 1.0), open_frac=0.26)

def build_ceiling_infra():
    # Teen bedroom: one warm ceiling fixture; the bedside lamp is
    # the scene light ("He turns off the lamp. / The room is dark.")
    make_cyl("Ceiling_Dome", (0.0, 2.25, CEIL - 0.070), 0.15, 0.14, (0.94, 0.88, 0.70, 1.0), segments=12)
    make_smoke_detector("Smoke", (0.8, 2.25, CEIL))


def build_dressing():
    """Musician's dressing: a guitar on a stand + a practice amp, a crate
    of records, warm string lights along the north wall, egg-crate foam on
    the east wall, lyric sheets pinned to the west wall, a dresser, and a
    corner plant (wires the imported make_floor_plant)."""
    bx, by = -ROOM_W/4.0, ROOM_D - 0.15 - 0.92   # head to the N wall (2026-09-10)
    make_box("Nightstand", (bx+0.95, by+0.7, 0.29), (0.40, 0.40, 0.58), COL_WOOD)
    make_box("Clock", (bx+1.06, by+0.84, 0.63), (0.15, 0.10, 0.10), P.METAL_BLACK)   # back corner, on the top (2026-09-23: 1 cm over it)
    # Guitar on an A-frame stand, SE corner
    # (pass 462) It stood in the SE corner FACING THE SOUTH WALL, its back to
    # the room, and its pickguard, plates and fretboard were 3 mm boxes that
    # drew black: the close-up was an orange slab. Now the shared guitar,
    # turned to face the room (west), every part 8 mm or thicker.
    #   THE TELECASTER (draft 5, 2026-10-10: the prose names it every time —
    #   "his Telecaster unplugged in his lap"): the single-cut slab in
    #   butterscotch, the black pickguard, the chrome control plate, the maple
    #   neck and its six-in-line headstock
    import math
    gx, gy = ROOM_W/2.0-0.40, 0.79
    make_electric_guitar("Guitar_Telecaster", gx, gy, 0.0, yaw=-math.pi / 2.0)
    # Practice amp next to the guitar
    ax, ay = ROOM_W/2.0-0.35, 1.7
    make_box("Amp_Cab", (ax, ay, 0.28), (0.44, 0.36, 0.56), (0.16, 0.14, 0.14, 1.0))
    make_cyl("Amp_Speaker", (ax-0.20, ay, 0.28), 0.14, 0.02, (0.28, 0.26, 0.26, 1.0), axis='X', segments=14)
    make_box("Amp_Panel", (ax, ay, 0.54), (0.44, 0.36, 0.06), COL_ACCENT)
    for ki in range(3):
        make_cyl(f"Amp_Knob_{ki}", (ax-0.14+ki*0.14, ay-0.20, 0.56), 0.02, 0.03, P.METAL_STEEL, segments=6)
    # Crate of records on the floor
    # out of the door's swing (2026-09-24, the user: doorways obstructed)
    # against the E wall south of the amp (2026-09-25: it stood 1.6 m off any wall, mid-floor)
    make_box("Record_Crate", (2.07, 1.200, 0.20), (0.46, 0.46, 0.40), COL_WOOD)
    for ri in range(5):
        make_box(f"Record_{ri}", (2.07, 0.42+ri*0.07 + 0.600, 0.24), (0.42, 0.02, 0.34), P.SNACK_TINTS[ri % len(P.SNACK_TINTS)])
    # Egg-crate acoustic foam grid on the east wall
    ex = ROOM_W/2.0 - 0.11   # on the wall's face (2026-10-09: 6 cm INSIDE the wall — the foam never showed)
    for r in range(4):
        for c in range(5):
            make_box(f"Foam_{r}_{c}", (ex, ROOM_D-1.9+c*0.34, 1.1+r*0.34), (0.02, 0.28, 0.28), COL_FOAM)
    # Lyric sheets pinned to the west wall
    for li in range(4):
        make_box(f"Lyric_{li}", (-ROOM_W/2.0+0.11, 0.7+(li%2)*0.5, 2.05-(li//2)*0.5), (0.02, 0.24, 0.30), (0.88, 0.84, 0.76, 1.0))
    # Dresser against the north-east wall
    make_box("Dresser", (ROOM_W/2.0-0.32, ROOM_D-0.55, 0.45), (0.44, 0.9, 0.90), COL_WOOD)   # in the NE corner on both faces (2026-09-25: 2 cm into the E wall, 5 cm into the N)
    for di in range(3):
        make_box(f"Dresser_Drawer_{di}", (ROOM_W/2.0-0.52, ROOM_D-0.5, 0.24+di*0.24), (0.02, 0.78, 0.16), (0.28, 0.20, 0.14, 1.0))
    # Warm string lights along the north wall
    for i in range(8):
        make_cyl(f"String_{i}", (-1.4+i*0.4, ROOM_D-0.08, 2.44), 0.028, 0.028, COL_ACCENT, segments=6)
    # Corner plant (wires the imported helper)
    # (2026-11-09) at the bed's foot, not its side: between the west wall
    # and the bed there is 0.56 m and the plant spreads 0.68 m — its leaves
    # ran through the bed deck
    make_floor_plant("Plant", (-ROOM_W/2.0+0.45, 2.60, 0.0), palette={"leaf": (0.34, 0.42, 0.28, 1.0), "pot": (0.50, 0.34, 0.22, 1.0)})

def build_hero_props():
    """2026-08-03 hero-prop pass: bedside lamp, the two notebooks
    (bridge lyrics + general songwriting) on the nightstand, the
    closed door (narrowed to bedroom width), the guitar case, the
    face-down phone, the carpet the phone lands on."""
    wood = (0.42, 0.30, 0.20, 1.0)
    # Bedside lamp on the nightstand (2026-09-23: the lamp and both
    # notebooks stayed at y 2.95 when the bed and nightstand moved to the
    # N wall on 09-10 — on nothing, 1.2 m from the table they belong on)
    make_cyl("Bedside_Lamp_Base", (-ROOM_W/4.0 + 0.83 + 0.08, ROOM_D - 0.25 + 0.08, 0.595),   # on the nightstand, room-relative (2026-09-24)
             0.07, 0.03, wood, segments=10)
    make_cyl("Bedside_Lamp_Post", (-ROOM_W/4.0 + 0.83 + 0.08, ROOM_D - 0.25 + 0.08, 0.71), 0.014, 0.20, (0.20, 0.19, 0.20, 1.0), segments=6)
    make_cyl("Bedside_Lamp_Shade", (-ROOM_W/4.0 + 0.83 + 0.08, ROOM_D - 0.25 + 0.08, 0.86), 0.10, 0.14, (0.86, 0.76, 0.58, 1.0), segments=10)
    # The bridge notebook + the songwriting notebook
    # the two notebooks stacked at the front of the top
    # (pass 475) ON the nightstand's top, in front of the lamp: they were at
    # (-0.08, 4.04), half a metre up beside the bed on nothing
    nlx, nly = -ROOM_W/4.0 + 0.83 - 0.09, ROOM_D - 0.25 - 0.07
    make_box("Bridge_Notebook", (nlx, nly, 0.5875), (0.15, 0.21, 0.015), (0.30, 0.44, 0.62, 1.0))
    make_box("Song_Notebook", (nlx + 0.02, nly + 0.01, 0.6025), (0.15, 0.21, 0.015), (0.62, 0.30, 0.26, 1.0))
    # Narrow the garage-sized S gap and hang the CLOSED door
    make_box("Door_Jamb_W", (-0.72, 0.0, 1.15), (0.56, 0.20, 2.30), PAL_WALL["wall"])
    make_box("Door_Jamb_E", (0.72, 0.0, 1.15), (0.56, 0.20, 2.30), PAL_WALL["wall"])
    make_box("Bedroom_Door", (0.0, 0.04, 1.02), (0.88, 0.05, 2.04), wood)
    make_cyl("Door_Knob", (0.32, 0.09, 1.00), 0.03, 0.04, (0.66, 0.52, 0.24, 1.0), axis='Y', segments=8)
    # Guitar case laid beside the stand
    # along the S wall between the record crate and the E wall (2026-09-23:
    # 25 cm into the S wall and under the guitar stand's legs)
    make_box("Guitar_Case", (1.33, 0.35, 0.08), (1.10, 0.45, 0.16), (0.16, 0.14, 0.13, 1.0))
    make_box("Guitar_Case_Ridge", (1.33, 0.35, 0.17), (0.92, 0.28, 0.03), (0.22, 0.19, 0.17, 1.0))
    # The carpet (the phone lands face-down on it) + the phone
    make_cyl("Carpet", (-0.4, 2.0, 0.010), 1.05, 0.008, (0.46, 0.40, 0.34, 1.0), segments=16)
    make_smartphone("Phone_Facedown", -0.55, 1.9, (0.024) - 0.006, state="text", along="Y", w=0.080, l=0.160)   # (pass 458) FACE-UP and lit: "His phone pings" (ch3 n8) comes before "He puts the phone face-down on the carpet"



def build_door_infill_bedroom_door_2026_09():
    """Bedroom_Door was narrower than its wall opening (the user, 2026-09-24:
    "doorways ... misaligned"): close the gap to the door and its frame."""
    make_wall("Wall_Fill_Bedroom_Door_W", (-0.720, 0.000, 0), length=0.560, height=2.000, axis='X', palette=PAL_WALL, baseboard_face_sign=+1)
    make_wall("Wall_Fill_Bedroom_Door_E", (0.720, 0.000, 0), length=0.560, height=2.000, axis='X', palette=PAL_WALL, baseboard_face_sign=+1)

def build_upstairs_hall_2026_11():
    """THE UPSTAIRS HALL (pass 488). "He goes upstairs. His parents' bedroom
    door is closed. The light under the door is off. His father snores in
    the cadence his father has snored in for as long as Jesse has known
    what snoring is." (vol6 ch14 n106), then "Jesse goes to his own room.
    He closes the door." His door opened onto nothing. The hall outside it
    runs east-west, 1.2 m wide: the stair rail and newel at the west end
    (he has come up), the runner, two family pictures, a nightlight at the
    baseboard, and at the east end his parents' door, closed, the gap
    under it dark."""
    wall = PAL_WALL
    hall = {"wall": (0.70, 0.66, 0.58, 1.0), "baseboard": (0.40, 0.32, 0.24, 1.0)}
    wood = (0.44, 0.32, 0.22, 1.0); wood_dk = (0.30, 0.22, 0.15, 1.0)
    HY0, HY1 = -1.40, -0.10            # the hall between its S wall's face and the bedroom wall
    make_floor("Hall_Floor", (0.0, (HY0 + HY1) / 2.0 - 0.05, 0.0), size_x=7.2, size_y=1.20,
               palette={"vinyl": (0.40, 0.30, 0.22, 1.0), "seam": (0.30, 0.22, 0.16, 1.0)}, style="plank")
    make_wall("Hall_Wall_S", (0.0, HY0 - 0.10, 0), length=7.6, height=CEIL, axis='X', palette=hall, baseboard_face_sign=+1)
    make_wall("Hall_Wall_E", (3.70, (HY0 + HY1) / 2.0, 0), length=1.50, height=CEIL, axis='Y', palette=hall, baseboard_face_sign=-1)
    make_wall("Hall_Wall_W", (-3.70, (HY0 + HY1) / 2.0, 0), length=1.50, height=CEIL, axis='Y', palette=hall, baseboard_face_sign=+1)
    for nm, cx in (("Hall_Wall_N_E", 3.05), ("Hall_Wall_N_W", -3.05)):   # from the bedroom's side walls (x 2.5) to the hall's ends
        make_wall(nm, (cx, 0.0, 0), length=1.10, height=CEIL, axis='X', palette=hall, baseboard_face_sign=-1)
    make_ceiling("Hall_Ceil", (0.0, (HY0 + HY1) / 2.0, CEIL), size_x=7.6, size_y=1.50, with_grid=False)
    make_cyl("Hall_Light_Dome", (0.6, (HY0 + HY1) / 2.0, CEIL - 0.034), 0.14, 0.07, (0.92, 0.90, 0.84, 1.0), segments=12)
    make_box("Hall_Runner", (0.2, (HY0 + HY1) / 2.0, 0.006), (5.6, 0.62, 0.008), (0.36, 0.22, 0.20, 1.0))
    # his parents' door at the east end, closed; the dark gap under it
    ex = 3.60 - 0.025
    door_paint, door_panel = (0.86, 0.84, 0.78, 1.0), (0.76, 0.74, 0.68, 1.0)   # the house's painted doors (stained, it read as a hole)
    make_box("Parents_Door", (ex, -0.75, 1.02), (0.05, 0.86, 2.04), door_paint)
    for k, (pz, ph) in enumerate(((0.55, 0.70), (1.50, 0.80))):
        make_box(f"Parents_Door_Panel_{k}", (ex - 0.028, -0.75, pz), (0.006, 0.62, ph), door_panel)
    for sgn in (-1, 1):
        make_box(f"Parents_Door_Casing_{'S' if sgn < 0 else 'N'}", (3.585, -0.75 + sgn * 0.47, 1.06), (0.03, 0.08, 2.12), (0.80, 0.78, 0.72, 1.0))
    make_box("Parents_Door_Casing_Head", (3.585, -0.75, 2.14), (0.03, 1.02, 0.08), (0.80, 0.78, 0.72, 1.0))
    make_cyl("Parents_Door_Knob", (ex - 0.045, -0.43, 1.00), 0.028, 0.04, (0.66, 0.52, 0.24, 1.0), axis='X', segments=8)
    make_box("Parents_Door_Gap", (ex - 0.026, -0.75, 0.008), (0.004, 0.80, 0.012), (0.03, 0.03, 0.03, 1.0))
    # the stair he came up: the newel and the rail at the west end
    make_box("Hall_Stair_Newel", (-2.90, -1.22, 0.55), (0.10, 0.10, 1.10), wood_dk)
    make_box("Hall_Stair_Rail", (-3.30, -1.22, 0.95), (0.80, 0.06, 0.06), wood_dk)
    for b in range(5):
        make_box(f"Hall_Stair_Baluster_{b}", (-3.60 + b * 0.16, -1.22, 0.46), (0.03, 0.03, 0.92), wood_dk)
    # two family pictures on the S wall; the nightlight at the baseboard
    for k, (fx, fz, fw, fh) in enumerate(((0.10, 1.55, 0.40, 0.30), (1.10, 1.50, 0.30, 0.40))):
        make_box(f"Hall_Photo_{k}_Frame", (fx, HY0 + 0.015, fz), (fw, 0.02, fh), wood_dk)
        make_box(f"Hall_Photo_{k}_Print", (fx, HY0 + 0.026, fz), (fw - 0.06, 0.003, fh - 0.06), (0.66, 0.58, 0.50, 1.0))
    make_box("Hall_Nightlight", (-0.80, HY0 + 0.02, 0.32), (0.06, 0.03, 0.08), (1.0, 0.86, 0.56, 1.0))


def main():
    clear_scene()
    build_shell()
    build_bed()
    build_desk_lamp()
    build_dressing()
    build_hero_props()
    build_posters()
    build_win()
    build_ceiling_infra()
    # what is outside the window (2026-10-07, _props/views.py)
    make_view("View_N", "N", ROOM_D, 0.0, kind="back", ground_z=-2.9, seed=2)   # upstairs at the Hendersons' on Magnolia
    make_view("View_W", "W", -ROOM_W/2.0, WIN_W[0], kind="side", ground_z=-2.9, seed=5)
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/jesse_bedroom.glb"))
    build_door_infill_bedroom_door_2026_09()
    build_upstairs_hall_2026_11()
    print(f"\n[build_jesse_bedroom] exporting to {out}")
    export_glb(out)

if __name__ == "__main__":
    main()
