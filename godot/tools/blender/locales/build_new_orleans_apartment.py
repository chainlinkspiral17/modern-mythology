"""VOL 5 · New Orleans Apartment — French-Quarter style. Tall
shuttered windows, ceiling fan, four-poster bed, wrought-iron
balcony view, exposed brick.

DRAFT 3 (2026-09-19, lore/_VISUAL_PROGRAM.md §3 backgrounds pass, the
arcana primitive upgrade's third room; 2 VN placements + the Tower
board). LAYOUT the gates never reported: the ENTIRE shuttered-window
set — frames, glass, shutters, balcony bars — sat inside the south
wall's thickness (y -0.1..0.1) and could not be seen from the room;
the entry was a 3 m hole with no door; the bed's head posts stood in
the kitchenette; the ajar microwave door floated half a metre west
of the microwave; the sofa cushions sank 4 cm into the base and the
jacket into the back; the takeout sat in the sink; the bass ran into
the armoire and its amp; the game console sat half inside the TV
stand. The south wall is CUT around both windows (piers, spandrel,
lintel), the shutters fold against the piers inside, the iron rail
stands on a gallery deck outside, the door has jambs, a header and a
leaf; everything else moved onto what it stands on. PRIMITIVES: the
bed's posts turned with finials; the fan as stem, hub, light bowl;
the bass with neck, headstock, strings; the amp's grille and knobs.
WEAR personality (Jimmy's stalled week): the crash dent on his
cushion, the sofa-to-bed path, three ring stains and the ash dust on
the formica, the can ring by the TV. D3: the TV's, microwave's and
amp's cords. D5: the gallery deck and rail, the street three floors
down, the facade across. Scene: the fan-light practical below the
hub, not inside it.
Pass 496: the lace curtain as a rod, a hanging panel (ribs, folds, hem, a
rotted stain) and the half Jimmy pushed aside, the street through the gap.
Draft 4 targets: the sheer canopy as hanging panels; the brick wall's
mortar as a lathe-free grid; the balcony's scroll ironwork; the
transom over the door; the fridge (there is none); Deck: the preset
from the SE + establish_b.
"""
import os, sys, math
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import palette as P
from _props.objects import make_smartphone
from _props.geometry import clear_scene, make_box, make_cyl, make_chamfer_box, make_lathe, make_tube, make_rot_box, export_glb
from _props.structure import make_floor, make_wall, make_ceiling, make_crown_molding, make_wall_with_openings, make_window
from _props.decor import make_wall_clock, make_floor_plant, make_faded_poster, make_calendar
from _props.safety import make_smoke_detector
from _props.detail import (make_floor_stain, make_light_switch, make_threshold, make_traffic_wear, make_wall_outlet, make_wall_tint_band)
from _props.objects import make_can, make_bottle, make_plate
from _props.furniture import make_bed

PAL = {"wall": (0.92, 0.84, 0.66, 1.0), "baseboard": (0.42, 0.28, 0.18, 1.0)}
COL_FLOOR = (0.46, 0.32, 0.20, 1.0); COL_SEAM = (0.22, 0.14, 0.10, 1.0)
COL_BRICK = (0.62, 0.42, 0.34, 1.0); COL_BRICK_SEAM = (0.32, 0.22, 0.18, 1.0)
COL_WROUGHT = (0.16, 0.14, 0.14, 1.0); COL_SHUTTER = (0.42, 0.52, 0.36, 1.0)
COL_BED_WOOD = (0.32, 0.20, 0.14, 1.0); COL_LINEN = (0.92, 0.86, 0.78, 1.0)
ROOM_W = 7.0; ROOM_D = 6.0; CEIL = 3.40
# DRAFT 4 (2026-10-21, the Deck: "Certain interiors look poorly arranged and
# cramped"). The four-poster stood free in the middle of the one room, its
# head posts at the kitchenette counter, between the rented sofa and
# everything else ("He swung his legs off the sofa ... He stumbled toward
# the kitchenette"). The bed goes into its own room: an east wing through a
# doorway in the brick wall, with the armoire (whose doors had faced the
# wall). The main room is the sofa facing the TV, the kitchenette, the
# door and the tall windows — Jacob and Faust's video-game room in vol 1.
WING_X1, WING_Y0 = 7.30, 1.80      # the bedroom wing: x 3.5..7.3, y 1.8..6.0
BED_DOOR_Y = 3.35                   # its doorway in the E brick wall

from _props.structure import make_frame_ring   # (2026-10-07: the frame boards → rings)

def build_shell():
    make_floor("Floor", (0.0, ROOM_D/2.0, 0.0), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4, palette={"vinyl": COL_FLOOR, "seam": COL_SEAM}, style="plank")
    # East wall is brick
    make_wall_with_openings("Wall_E", (+ROOM_W/2.0, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y',
                            palette={"wall": COL_BRICK, "baseboard": COL_BRICK_SEAM}, baseboard_face_sign=-1,
                            openings=[(BED_DOOR_Y, 1.05, 0.90, 2.10)])
    for r in range(int(CEIL*4)):
        make_box(f"Wall_E_Brick_{r}", (+ROOM_W/2.0-0.04 - 0.0631, ROOM_D/2.0, r*0.25+0.12), (0.005, ROOM_D, 0.012), COL_BRICK_SEAM)
    make_wall("Wall_W", (-ROOM_W/2.0, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y', palette=PAL, baseboard_face_sign=+1)
    make_wall("Wall_N", (0.0, ROOM_D, 0), length=ROOM_W+0.4, height=CEIL, axis='X', palette=PAL, baseboard_face_sign=-1)
    # Draft 3: the south wall CUT around both windows (x ±2.5, 1.4 wide,
    # z 0.6..3.0) and narrowed to a 1 m door with a header
    for sgn, sx in ((-1, -2.5), (1, 2.5)):
        make_wall(f"Wall_S_{sgn:+d}_Pier_O", (sx + sgn * 0.85, 0.0, 0), length=0.30, height=CEIL, axis='X', palette=PAL, baseboard_face_sign=+1)
        make_wall(f"Wall_S_{sgn:+d}_Pier_I", (sx - sgn * 0.85, 0.0, 0), length=0.30, height=CEIL, axis='X', palette=PAL, baseboard_face_sign=+1)
        make_box(f"Wall_S_{sgn:+d}_Spandrel", (sx, 0.0, 0.30), (1.40, 0.20, 0.60), PAL["wall"])
        make_box(f"Wall_S_{sgn:+d}_Spandrel_Base", (sx, 0.106, 0.08), (1.40, 0.012, 0.16), PAL["baseboard"])   # on the wall face, 1.2 cm proud (2026-09-23: inside the wall)
        make_box(f"Wall_S_{sgn:+d}_Lintel", (sx, 0.0, 3.20), (1.40, 0.20, 0.40), PAL["wall"])
    make_wall("Wall_S_Jamb_W", (-1.0, 0.0, 0), length=1.0, height=CEIL, axis='X', palette=PAL, baseboard_face_sign=+1)
    make_wall("Wall_S_Jamb_E", (+1.0, 0.0, 0), length=1.0, height=CEIL, axis='X', palette=PAL, baseboard_face_sign=+1)
    make_box("Wall_S_AboveDoor", (0.0, 0.0, 2.95), (1.0, 0.20, 0.90), PAL["wall"])
    make_box("Front_Door", (-0.05, 0.06, 1.05), (0.95, 0.05, 2.10), (0.42, 0.30, 0.20, 1.0))
    make_cyl("Front_Door_Knob", (0.35, 0.10, 1.02), 0.03, 0.04, (0.86, 0.62, 0.28, 1.0), axis='Y', segments=8)
    make_ceiling("Ceil", (0.0, ROOM_D/2.0, CEIL), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4, palette={"tile": COL_LINEN}, with_grid=False)
    for nm, ax, length, wx, wy in [("Crown_W",'Y',ROOM_D,-ROOM_W/2.0+0.10,ROOM_D/2.0),("Crown_E",'Y',ROOM_D,+ROOM_W/2.0-0.10,ROOM_D/2.0),("Crown_N",'X',ROOM_W,0.0,ROOM_D-0.10),("Crown_S",'X',ROOM_W,0.0,+0.10)]:
        make_crown_molding(nm, wall_x=wx, wall_y=wy, length=length, axis=ax, ceil_z=CEIL, palette={"wood": (0.62, 0.42, 0.22, 1.0)})

def build_shuttered_windows():
    # Tall French windows in the cut openings; shutters folded against
    # the piers INSIDE; the iron rail on the gallery deck OUTSIDE (draft
    # 3 — the whole set used to sit inside the wall's thickness)
    for sgn, sx in [(-1, -2.50), (+1, +2.50)]:
        make_frame_ring(f"Window_{sgn:+d}_Frame", (sx, 0.0, 1.80), (1.40, 0.04, 2.40), (0.42, 0.32, 0.22, 1.0), bar=0.10)
        # (2026-10-29) grimy, not opaque: at 0.70 the warm glass was a flat yellow wash and the street beyond never showed
        make_box(f"Window_{sgn:+d}_Glass", (sx, -0.02, 1.80), (1.20, 0.005, 2.20), (0.84, 0.80, 0.66, 0.38))
        make_box(f"Window_{sgn:+d}_Mullion", (sx, -0.015, 1.80), (0.04, 0.02, 2.20), (0.42, 0.32, 0.22, 1.0))
        for shs in (-1, +1):
            make_box(f"Shutter_{sgn:+d}_{shs:+d}", (sx + shs*0.75, 0.13, 1.80), (0.10, 0.04, 2.20), COL_SHUTTER)
        # the gallery deck and its wrought rail
        make_box(f"Gallery_{sgn:+d}_Deck", (sx, -0.60, -0.02), (1.8, 0.70, 0.04), (0.30, 0.28, 0.26, 1.0))
        for ri in range(7):
            rx = sx - 0.42 + ri*0.14
            make_cyl(f"Balcony_{sgn:+d}_Bar_{ri}", (rx, -0.88, 0.62), 0.012, 1.24, COL_WROUGHT, axis='Z')
        make_tube(f"Balcony_{sgn:+d}_Rail", [(sx - 0.65, -0.88, 1.26), (sx + 0.65, -0.88, 1.26)], 0.02, COL_WROUGHT, segments=6)
        make_tube(f"Balcony_{sgn:+d}_Mid", [(sx - 0.65, -0.88, 0.62), (sx + 0.65, -0.88, 0.62)], 0.014, COL_WROUGHT, segments=6)


def build_bedroom_wing():
    """DRAFT 4 (2026-10-21): the bedroom, east through the brick wall —
    the floor, its walls and ceiling, the doorway's casing and its leaf
    swung open, a window onto the neighbour's brick three floors up."""
    x0, x1, y0, y1 = ROOM_W / 2.0, WING_X1, WING_Y0, ROOM_D
    make_floor("Wing_Floor", ((x0 + 0.2 + x1 + 0.2) / 2.0, (y0 - 0.2 + y1 + 0.2) / 2.0, 0.0),
               size_x=x1 - x0, size_y=y1 - y0 + 0.4, palette={"vinyl": COL_FLOOR, "seam": COL_SEAM}, style="plank")
    make_wall_with_openings("Wing_Wall_E", (x1, (y0 + y1) / 2.0, 0), length=y1 - y0 + 0.4, height=CEIL, axis='Y',
                            palette=PAL, baseboard_face_sign=-1, openings=[(4.40, 1.55, 1.00, 1.70)])
    for nm, y_, sg in (("Wing_Wall_N", y1, -1), ("Wing_Wall_S", y0, +1)):
        make_wall(nm, ((x0 + 0.1 + x1 + 0.1) / 2.0, y_, 0), length=x1 - x0, height=CEIL, axis='X',
                  palette=PAL, baseboard_face_sign=sg)
    make_ceiling("Wing_Ceil", ((x0 + 0.2 + x1 + 0.2) / 2.0, (y0 - 0.2 + y1 + 0.2) / 2.0, CEIL),
                 size_x=x1 - x0, size_y=y1 - y0 + 0.4, palette={"tile": COL_LINEN}, with_grid=False)
    trim = (0.30, 0.22, 0.16, 1.0)
    for nm, y_ in (("Bed_Door_Casing_S", BED_DOOR_Y - 0.495), ("Bed_Door_Casing_N", BED_DOOR_Y + 0.495)):
        make_box(nm, (x0 - 0.11, y_, 1.08), (0.02, 0.09, 2.16), trim)
    make_box("Bed_Door_Casing_Head", (x0 - 0.11, BED_DOOR_Y, 2.145), (0.02, 1.08, 0.09), trim)
    make_box("Bed_Door_Leaf", (x0 + 0.10 + 0.44, BED_DOOR_Y - 0.43, 1.06), (0.86, 0.04, 2.08), (0.46, 0.34, 0.24, 1.0))
    make_window("Bed_Window_E", (x1 - 0.10, 4.40, 1.55), width=0.90, height=1.60, axis='Y', room_dir=-1, see_through=True)
    for sg in (-1, 1):
        make_box(f"Bed_Window_E_Shutter_{sg:+d}", (x1 - 0.13, 4.40 + sg * 0.70, 1.55), (0.03, 0.42, 1.62), (0.30, 0.38, 0.32, 1.0))
    make_box("Out_E_Brick", (x1 + 2.2, 4.0, 1.0), (0.40, 10.0, 9.0), COL_BRICK)
    make_box("Out_E_Brick_LitWin", (x1 + 1.99, 4.9, 1.9), (0.02, 0.80, 1.10), (0.92, 0.78, 0.50, 1.0))


def build_bed():
    # draft 4 (2026-10-21): in the bedroom wing, its head on the wing's N
    # wall — it had stood free mid-room, its head posts at the kitchenette
    bx, by = 5.35, 4.90
    # Four-poster bed — the shared bed under the posts (2026-09-07)
    make_bed("Bed", bx, by, head="+Y", w=1.80, d=2.00, style="platform",
             frame_col=COL_BED_WOOD, mattress_col=COL_LINEN, sheet_col=COL_LINEN,
             blanket_col=(0.62, 0.42, 0.36, 1.0), pillow_col=P.PAPER, pillows=2, made=True, headboard=False)
    # 4 posts
    for sgn_x in (-1, +1):
        for sgn_y in (-1, +1):
            make_lathe(f"Bed_Post_{sgn_x:+d}_{sgn_y:+d}", (bx+sgn_x*0.90, by+sgn_y*1.00, 0.0),
                       [(0.045, 0.0), (0.05, 0.04), (0.036, 0.10), (0.04, 0.60), (0.05, 0.70), (0.036, 0.80), (0.036, 1.70), (0.045, 1.80), (0.04, 2.02)],
                       COL_BED_WOOD, segments=8)
            make_lathe(f"Bed_Finial_{sgn_x:+d}_{sgn_y:+d}", (bx+sgn_x*0.90, by+sgn_y*1.00, 2.08),
                       [(0.04, 0.0), (0.05, 0.05), (0.03, 0.10), (0.02, 0.14), (0.0, 0.17)], COL_BED_WOOD, segments=8)
    # Canopy frame (top rails)
    for sgn_y in (-1, +1):
        make_box(f"Bed_Canopy_X_{sgn_y:+d}", (bx, by+sgn_y*1.00, 2.05), (1.80, 0.06, 0.06), COL_BED_WOOD)
    for sgn_x in (-1, +1):
        make_box(f"Bed_Canopy_Y_{sgn_x:+d}", (bx+sgn_x*0.90, by, 2.05), (0.06, 2.00, 0.06), COL_BED_WOOD)
    # Sheer canopy curtains (drape)
    make_box("Bed_Canopy_Sheer", (bx, by + 1.00, 1.60), (1.90, 0.04, 0.90), (0.96, 0.92, 0.84, 0.55))   # (draft 3: at the head rail, not across the bed's middle)

def build_armoire():
    # draft 4 (2026-10-21): in the bedroom, its back on the wing's S wall,
    # its doors to the room (on the E wall its doors had faced the brick)
    ax, ay = 6.35, WING_Y0 + 0.10 + 0.25
    make_box("Armoire_Body", (ax, ay, 1.20), (1.40, 0.50, 2.40), COL_BED_WOOD)
    make_box("Armoire_Door_L", (ax-0.34, ay+0.27, 1.20), (0.66, 0.04, 2.30), (0.42, 0.30, 0.20, 1.0))
    make_box("Armoire_Door_R", (ax+0.34, ay+0.27, 1.20), (0.66, 0.04, 2.30), (0.42, 0.30, 0.20, 1.0))
    make_cyl("Armoire_KnobL", (ax-0.06, ay+0.30, 1.20), 0.025, 0.04, (0.86, 0.62, 0.28, 1.0), axis='Y')
    make_cyl("Armoire_KnobR", (ax+0.06, ay+0.30, 1.20), 0.025, 0.04, (0.86, 0.62, 0.28, 1.0), axis='Y')

def build_front_room_draft4():
    """DRAFT 4 (2026-10-21): with the bed in its own room the front room
    had a bare middle. It is a front room: the coffee table in front of
    the rented sofa (Jimmy's bottles and the pizza stay on the floor —
    "The floor felt sticky. Everything felt sticky."), a two-top with two
    chairs by the kitchenette where a man eats standing up, a floor lamp
    at the sofa's end."""
    from _props.furniture import make_table, make_chair, make_lamp
    wood = (0.40, 0.28, 0.18, 1.0)
    make_table("CoffeeTable", -0.90, 2.30, w=1.00, d=0.50, h=0.42, wood=wood)
    make_table("Kitchen_TwoTop", -1.95, 4.75, w=0.75, d=0.75, h=0.75, wood=wood)
    make_chair("Kitchen_Chair_S", -1.95, 4.12, yaw=0.0, wood=wood)
    make_chair("Kitchen_Chair_W", -2.58, 4.75, yaw=-math.pi / 2.0, wood=wood)
    make_lamp("Floor_Lamp", -2.75, 3.80, base_z=0.0, h=1.55, shade_col=(0.86, 0.76, 0.56, 1.0), body_col=(0.20, 0.18, 0.16, 1.0))
    # upper cabinets over the kitchenette (the plaster over it was bare),
    # one door hanging open on its hinge — nobody has closed it in a week
    cab = (0.50, 0.40, 0.30, 1.0)
    make_box("Kitchenette_Upper_Cabs", (-0.30, ROOM_D - 0.26, 1.90), (1.80, 0.32, 0.70), cab)
    make_box("Kitchenette_Upper_Door_W", (-0.75, ROOM_D - 0.43, 1.90), (0.86, 0.02, 0.66), (0.56, 0.45, 0.34, 1.0))
    a_ = 0.35
    make_rot_box("Kitchenette_Upper_Door_Ajar", (0.60 - 0.43 * math.cos(a_), ROOM_D - 0.43 - 0.43 * math.sin(a_), 1.90),
                 (0.86, 0.02, 0.66), (0.56, 0.45, 0.34, 1.0), yaw=a_)


def build_decor():
    make_wall_clock("Clock", (-3.400, 2.0, 2.10), frozen_hour=6, frozen_min=23, facing='+X')
    make_faded_poster("PosterW", (-3.3965, 1.0, 1.50), into_room=+1)
    make_floor_plant("Plant_S", (+2.50, 1.50, 0.0))
    # Ceiling fan
    cx, cy = 0.0, 3.0
    # (draft 3: stem, hub and light bowl as profiles; the practical sits
    # in the bowl)
    make_lathe("Fan_Stem", (cx, cy, CEIL-0.35), [(0.02, 0.0), (0.02, 0.30), (0.06, 0.32), (0.06, 0.35)], (0.42, 0.30, 0.20, 1.0), segments=8)
    make_lathe("Fan_Hub", (cx, cy, CEIL-0.47), [(0.10, 0.0), (0.18, 0.04), (0.18, 0.10), (0.12, 0.12)], (0.42, 0.30, 0.20, 1.0), segments=12)
    make_lathe("Fan_Light_Bowl", (cx, cy, CEIL-0.60), [(0.0, 0.0), (0.09, 0.02), (0.11, 0.10), (0.10, 0.13)], (0.96, 0.90, 0.72, 1.0), segments=12)
    for bi in range(4):
        import math
        ang = bi * 1.57
        bx_off = math.cos(ang) * 0.50
        by_off = math.sin(ang) * 0.50
        make_box(f"Fan_Blade_{bi}", (cx + bx_off, cy + by_off, CEIL-0.42), (0.80 if bi%2==0 else 0.10, 0.10 if bi%2==0 else 0.80, 0.02), (0.42, 0.30, 0.20, 1.0))

def build_ceiling_infra():
    make_smoke_detector("Smoke", (+1.5, 3.5, CEIL))

def build_hero_props():
    """2026-08-03 tail pass: the rented sofa Jimmy crashes on, the
    kitchenette monument to neglect (cloudy glasses, ashtray
    volcano, warm bourbon), the greasy microwave the Devil looks
    back from, the disintegrating lace curtain — and vol1's TV +
    console + bass for Jacob's place."""
    # The rented sofa, springs and all
    make_box("Rented_Sofa_Base", (-2.40, 2.40, 0.20), (0.90, 2.00, 0.40), (0.42, 0.36, 0.30, 1.0))   # on the floor (2026-09-24: 6 cm over it)
    make_box("Rented_Sofa_Back", (-2.80, 2.40, 0.66), (0.20, 2.00, 0.60), (0.38, 0.32, 0.27, 1.0))
    for cy in (1.95, 2.85):
        make_chamfer_box(f"Sofa_Cushion_{cy:.2f}", (-2.32, cy, 0.53), (0.72, 0.80, 0.14), (0.46, 0.40, 0.33, 1.0), chamfer=0.03)
    make_chamfer_box("Sofa_Blanket_Tangle", (-2.35, 1.80, 0.65), (0.70, 0.55, 0.10), (0.52, 0.44, 0.36, 1.0), chamfer=0.03)
    # Kitchenette, N wall: counter, sink of cloudy glasses, ashtray,
    # bourbon, microwave-mirror
    make_box("Kitchenette", (0.0, 5.60, 0.46), (2.4, 0.62, 0.92), (0.58, 0.54, 0.46, 1.0))
    make_box("Kitchenette_Formica", (0.0, 5.60, 0.94), (2.5, 0.68, 0.05), (0.72, 0.68, 0.58, 1.0))
    make_box("Kitchenette_Sink", (-0.6, 5.60, 0.95), (0.45, 0.40, 0.05), (0.44, 0.46, 0.47, 1.0))
    for gi in range(3):
        make_cyl(f"Cloudy_Glass_{gi}", (-0.72 + gi * 0.14, 5.55, 1.02), 0.03, 0.10,
                 (0.72, 0.74, 0.70, 0.6), segments=8)
    make_cyl("Ashtray_Volcano", (0.35, 5.50, 0.988), 0.07, 0.04, (0.30, 0.30, 0.32, 1.0), segments=10)
    make_box("Ash_Heap", (0.35, 5.50, 1.02), (0.08, 0.08, 0.035), (0.55, 0.53, 0.50, 1.0))
    # (pass 464) "the register was just the bourbon": a BOTTLE — shoulders,
    # neck, a dark cap, a cream label to the room, the level two fingers from
    # the bottom. It was an amber cylinder (a red tube under this light).
    from _props.objects import make_liquor_bottle
    make_liquor_bottle("Warm_Bourbon", 0.72, 5.62, 0.965, (0.62, 0.38, 0.14, 0.9), h=0.29, r=0.045)
    make_box("Warm_Bourbon_Label", (0.72, 5.62 - 0.047, 0.965 + 0.10), (0.066, 0.010, 0.085), (0.94, 0.90, 0.78, 1.0))
    make_box("Warm_Bourbon_Label_Band", (0.72, 5.62 - 0.053, 0.965 + 0.115), (0.066, 0.008, 0.016), (0.22, 0.16, 0.12, 1.0))
    # (pass 456) THE MICROWAVE. It was a grey box with a dark panel: the four
    # "insert microwave" lines ("He caught his reflection in the greasy
    # microwave door") framed a picture frame. Now the case, the
    # cavity, the control panel with its display, a keypad and the start bar,
    # the door (below) with a frame, a dark glass and a handle.
    make_box("Microwave_Greasy", (1.20, 5.60, 1.12), (0.50, 0.38, 0.30), (0.62, 0.60, 0.55, 1.0))
    make_box("Microwave_Cavity", (1.13, 5.405, 1.12), (0.36, 0.01, 0.24), (0.10, 0.10, 0.10, 1.0))
    make_box("Microwave_Panel", (1.385, 5.404, 1.12), (0.11, 0.012, 0.26), (0.20, 0.20, 0.22, 1.0))
    make_box("Microwave_Display", (1.385, 5.397, 1.215), (0.085, 0.003, 0.035), (0.30, 0.86, 0.52, 1.0))
    for _r in range(4):
        for _c in range(3):
            make_box(f"Microwave_Key_{_r}_{_c}", (1.358 + _c * 0.027, 5.397, 1.165 - _r * 0.030), (0.020, 0.003, 0.020), (0.78, 0.77, 0.72, 1.0))
    make_box("Microwave_Start", (1.385, 5.397, 1.035), (0.085, 0.003, 0.022), (0.86, 0.36, 0.20, 1.0))
    # The yellowed lace curtain over the W window (draft 3: inside the
    # room, between the shutters — it hung inside the wall).
    # (pass 496) "He wandered over to the window, pushing aside a yellowed
    # lace curtain that disintegrated slightly at his touch" (vol5 ch15): it
    # was one flat yellow sheet across the whole opening, so the insert read
    # as a yellow wall. Now a brass rod on two brackets; the hanging panel
    # with its ribs, folds, a darker hem and a water stain where it has
    # rotted; the rest PUSHED ASIDE, bunched at the east jamb, so the street
    # shows through the strip of glass he opened.
    LX, LY = -2.50, 0.20
    LACE = (0.88, 0.82, 0.62, 0.42)
    LACE_DK = (0.78, 0.70, 0.48, 0.62)
    make_cyl("Lace_Curtain_Rod", (LX, LY, 3.02), 0.012, 1.70, (0.62, 0.50, 0.30, 1.0), axis='X', segments=8)
    for sg in (-1, 1):
        make_box(f"Lace_Curtain_Rod_Bracket_{sg:+d}", (LX + sg * 0.82, 0.15, 3.02), (0.02, 0.10, 0.02), (0.62, 0.50, 0.30, 1.0))
    make_box("Lace_Curtain", (LX - 0.27, LY, 1.855), (0.90, 0.006, 2.31), LACE)
    for k in range(7):
        make_box(f"Lace_Curtain_Rib_{k}", (LX - 0.27, LY - 0.005, 1.00 + k * 0.30), (0.90, 0.003, 0.025), LACE_DK)
    for k in range(4):
        make_box(f"Lace_Curtain_Fold_{k}", (LX - 0.66 + k * 0.26, LY - 0.006, 1.855), (0.022, 0.004, 2.31), LACE_DK)
    make_box("Lace_Curtain_Hem", (LX - 0.27, LY - 0.005, 0.735), (0.90, 0.004, 0.07), LACE_DK)
    make_box("Lace_Curtain_Stain", (LX - 0.45, LY - 0.007, 0.95), (0.16, 0.003, 0.20), (0.62, 0.48, 0.28, 0.55))
    make_box("Lace_Curtain_Pushed", (LX + 0.60, LY, 1.855), (0.20, 0.05, 2.31), (0.86, 0.80, 0.60, 0.62))
    for k in range(3):
        make_cyl(f"Lace_Curtain_Pushed_Fold_{k}", (LX + 0.53 + k * 0.07, LY - 0.025, 1.855), 0.018, 2.30, (0.84, 0.78, 0.58, 0.70), axis='Z', segments=6)
    # vol1: TV + console + the bass in the corner
    make_box("TV", (2.80, 2.2, 0.95), (0.10, 0.85, 0.55), (0.12, 0.12, 0.14, 1.0))
    make_box("TV_Screen", (3.065, 2.2, 0.95), (0.02, 0.72, 0.44), (0.30, 0.36, 0.42, 1.0))   # on its stand, which moved to the wall (2026-09-25)
    make_box("TV_Stand", (3.125, 2.2, 0.34), (0.55, 0.90, 0.62), (0.36, 0.28, 0.20, 1.0))   # on the E wall's face (2026-09-25: 33 cm off it)
    make_box("Game_Console", (2.9550, 1.85, 0.686), (0.20, 0.28, 0.07), (0.22, 0.22, 0.26, 1.0))   # (draft 3: in front of the TV, not under it)
    for wi in range(2):
        make_box(f"Controller_Cord_{wi}", (2.5 - wi * 0.4, 2.0 + wi * 0.2, 0.005), (0.5, 0.02, 0.01), (0.14, 0.14, 0.16, 1.0))
    # (draft 3: the bass as a bass — body, neck, headstock, four strings —
    # north of the armoire it used to run into; the amp beyond it)
    make_chamfer_box("Bass_Body", (2.65, 4.55, 0.55), (0.14, 0.36, 0.50), (0.52, 0.22, 0.16, 1.0), chamfer=0.03)
    # its stand (2026-09-24: the bass stood 30 cm up on nothing)
    make_box("Bass_Stand_Base", (2.65, 4.55, 0.015), (0.30, 0.40, 0.03), (0.12, 0.12, 0.13, 1.0))
    for ui, uy in enumerate((4.42, 4.68)):
        make_box(f"Bass_Stand_Upright_{ui}", (2.65, uy, 0.17), (0.03, 0.03, 0.28), (0.12, 0.12, 0.13, 1.0))
    make_box("Bass_Neck", (2.65, 4.55, 1.25), (0.05, 0.07, 0.95), (0.30, 0.22, 0.14, 1.0))
    make_box("Bass_Headstock", (2.65, 4.55, 1.78), (0.05, 0.09, 0.14), (0.30, 0.22, 0.14, 1.0))
    for si_ in range(4):
        make_tube(f"Bass_String_{si_}", [(2.575, 4.52 + si_ * 0.02, 0.36), (2.62, 4.52 + si_ * 0.02, 1.72)], 0.002, (0.80, 0.80, 0.82, 1.0), segments=4)
    make_box("Bass_Amp", (2.60, 5.15, 0.25), (0.40, 0.35, 0.48), (0.16, 0.14, 0.13, 1.0))
    make_box("Bass_Amp_Grille", (2.60, 4.972, 0.20), (0.34, 0.006, 0.30), (0.22, 0.20, 0.18, 1.0))
    for ki_ in range(3):
        make_cyl(f"Bass_Amp_Knob_{ki_}", (2.50 + ki_ * 0.10, 4.972, 0.44), 0.012, 0.01, (0.70, 0.70, 0.72, 1.0), axis='Y', segments=6)



def build_detail_pass_2026_08():
    """D2 surface breakup + first D3 (adaptive template pass per
    lore/_SET_DETAIL_PLAYBOOK.md). Per-locale wear personality is
    the next pass."""
    wear = (COL_FLOOR[0] * 0.88, COL_FLOOR[1] * 0.88, COL_FLOOR[2] * 0.88, 1.0)
    make_traffic_wear("Wear_Entry", [(0.0, 0.6), (0.0, 2.6)], width=0.60, tint=wear)   # (draft 3: stops short of the bed's foot)
    make_floor_stain("Stain_WorkZone", (ROOM_W * 0.22, ROOM_D * 0.62), radius=0.24,
                     tint=(COL_FLOOR[0] * 0.82, COL_FLOOR[1] * 0.82, COL_FLOOR[2] * 0.82, 1.0))
    pw = PAL["wall"]
    band = (pw[0] * 0.90, pw[1] * 0.90, pw[2] * 0.88, 1.0)
    make_wall_tint_band("Band_W", (-ROOM_W / 2.0 + 0.105, ROOM_D / 2.0, 0.0),
                        length=ROOM_D - 0.4, axis='Y', band_z=CEIL - 0.16, tint=band)
    make_wall_tint_band("Band_E", (ROOM_W / 2.0 - 0.105, ROOM_D / 2.0, 0.0),
                        length=ROOM_D - 0.4, axis='Y', band_z=CEIL - 0.16, tint=band)
    make_threshold("Threshold_Entry", (0.0, 0.14), width=1.0, axis='X')
    make_light_switch("Switch_Entry", (1.15, 0.0), axis='X', face_sign=1, aged=True)
    make_wall_outlet("Outlet_W", (-ROOM_W / 2.0, ROOM_D * 0.35), axis='Y',
                     face_sign=1, aged=True)
    make_wall_outlet("Outlet_E", (ROOM_W / 2.0, ROOM_D * 0.70), axis='Y',
                     face_sign=-1, aged=True)


def build_use_states_d4():
    """D4 use states: takeout, cans, the microwave door ajar —
    Jimmy's week is visible on the surfaces."""
    # Takeout on the kitchenette: two containers, one lid off
    make_box("Takeout_A", (-0.15, 5.75, 0.99), (0.16, 0.16, 0.09),
             (0.92, 0.92, 0.88, 1.0))   # (draft 3: off the sink)
    make_box("Takeout_B", (-0.18, 5.52, 0.98), (0.16, 0.16, 0.07),
             (0.92, 0.92, 0.88, 1.0))
    make_box("Takeout_B_Lid", (0.04, 5.44, 0.9705), (0.17, 0.17, 0.01),   # (pass 386) on the formica (0.965), not 3 cm inside it
             (0.88, 0.88, 0.84, 1.0))
    # Microwave door ajar (a container open)
    # (draft 3: hinged at the microwave's west edge, swung 70° out —
    # it floated half a metre west of the microwave)
    # (pass 456) SHUT: "He caught his reflection in the greasy microwave door"
    # — swung 70 degrees out it showed its edge. A frame, the dark glass with
    # one smear of light across it, the handle bar.
    make_box("Microwave_Door", (1.13, 5.399, 1.12), (0.37, 0.012, 0.27), (0.46, 0.46, 0.44, 1.0))
    make_box("Microwave_Door_Glass", (1.12, 5.3915, 1.12), (0.27, 0.004, 0.19), (0.05, 0.06, 0.07, 1.0))
    make_rot_box("Microwave_Door_Glare", (1.07, 5.3885, 1.13), (0.035, 0.002, 0.20), (0.34, 0.38, 0.42, 1.0), roll=0.5)
    make_box("Microwave_Handle", (1.292, 5.385, 1.12), (0.018, 0.022, 0.22), (0.80, 0.80, 0.78, 1.0))
    # Cans: two standing on the TV stand, one on its side by the bin
    make_can("Can_TV_0", 2.945, 2.08, 0.66, (0.72, 0.20, 0.18, 1.0))
    make_can("Can_TV_1", 2.945, 2.30, 0.66, (0.72, 0.20, 0.18, 1.0))
    make_cyl("Can_Floor", (2.45, 1.15, 0.033), 0.033, 0.12,
             (0.66, 0.18, 0.16, 1.0), segments=8, axis='Y')
    make_cyl("Trash_Bin", (2.85, 0.75, 0.18), 0.14, 0.36,
             (0.30, 0.32, 0.34, 1.0), segments=10)
    make_box("Trash_Crumple_0", (2.62, 0.62, 0.03), (0.07, 0.07, 0.06),
             (0.88, 0.86, 0.80, 1.0))
    make_box("Trash_Crumple_1", (3.02, 0.95, 0.025), (0.06, 0.06, 0.05),
             (0.86, 0.84, 0.78, 1.0))
    # Jacket over the sofa back
    # (draft 3: OVER the back, one sleeve hanging on the seat side)
    make_chamfer_box("Sofa_Jacket", (-2.80, 2.15, 0.99), (0.36, 0.60, 0.06),
                     (0.26, 0.28, 0.34, 1.0), chamfer=0.02)
    make_rot_box("Sofa_Jacket_Sleeve", (-2.62, 2.35, 0.80), (0.08, 0.10, 0.40),
                 (0.26, 0.28, 0.34, 1.0), roll=0.3)

def build_hero_props_2026_09():
    """HERO PROPS FOR THE BLIND CUES (shot_marker_audit, 2026-09-01).

    THE PHONE ("The screen, when it came on, was not Antonio. The
    screen said Q. PAUL."): face-up on the rented sofa's far
    cushion, screen lit."""
    make_smartphone("Antonios_Phone", -2.32, 2.75, (0.6055) - 0.0055, state="call", along="Y", w=0.070, l=0.140)   # (pass 456) a phone, not a dark slab


def build_draft3_2026_09():
    """DRAFT 3 (2026-09-19) · Jimmy's week on the surfaces, the cords,
    the street below. No part name carries a cue word (microwave ·
    ceiling · fan · phone)."""
    wear = (COL_FLOOR[0] * 0.86, COL_FLOOR[1] * 0.86, COL_FLOOR[2] * 0.86, 1.0)
    cord = (0.16, 0.16, 0.18, 1.0)
    make_box("Wear_Crash_Dent", (-2.32, 1.95, 0.6015), (0.50, 0.50, 0.003), (0.40, 0.34, 0.28, 1.0))
    make_traffic_wear("Wear_Sofa_Bed", [(-1.6, 3.4), (1.0, 3.35), (3.2, 3.35)], width=0.55, tint=wear)   # sofa to the bedroom door (draft 4)
    for ri, (rx, ry) in enumerate(((-0.35, 5.70), (0.55, 5.72), (0.22, 5.42))):
        make_cyl(f"Wear_Ring_{ri}", (rx, ry, 0.966), 0.045, 0.002, (0.42, 0.34, 0.24, 1.0), segments=10)
    make_cyl("Wear_Ash", (0.35, 5.50, 0.9665), 0.12, 0.002, (0.52, 0.50, 0.48, 1.0), segments=12)
    make_cyl("Wear_Can_Ring", (2.45, 1.35, 0.007), 0.04, 0.002, (0.30, 0.20, 0.14, 1.0), segments=8)
    # D3
    make_wall_outlet("Outlet_E_2", (ROOM_W / 2.0, 1.55), axis='Y', face_sign=-1, z=0.30, aged=True)   # south of the TV stand, which is on the wall now (2026-09-25)
    # back off the TV, then down BEHIND the stand to the outlet
    # (2026-09-24: one diagonal ran through the stand)
    make_tube("Cord_1", [(2.85, 2.2, 0.75), (3.10, 2.2, 0.75)], 0.008, cord, segments=5)
    make_tube("Cord_1b", [(3.10, 1.72, 0.75), (3.10, 1.72, 0.30), (ROOM_W / 2.0 - 0.13, 1.55, 0.30)], 0.008, cord, segments=5)
    make_wall_outlet("Outlet_N_1", (1.5, ROOM_D), axis='X', face_sign=-1, z=1.15, aged=True)
    make_tube("Cord_2", [(1.44, 5.75, 1.05), (1.50, ROOM_D - 0.13, 1.15)], 0.008, cord, segments=5)
    make_tube("Cord_3", [(2.80, 5.00, 0.30), (ROOM_W / 2.0 - 0.13, 4.25, 0.30)], 0.008, cord, segments=5)
    # D5 · the street three floors down, the facade across
    make_box("Out_Street", (0.0, -6.0, -3.63), (20.0, 10.0, 0.05), (0.30, 0.30, 0.32, 1.0))
    make_box("Out_Sidewalk", (0.0, -1.8, -3.58), (20.0, 1.6, 0.06), (0.52, 0.50, 0.46, 1.0))
    make_box("Out_Facade", (0.0, -12.0, 1.4), (20.0, 0.4, 10.0), (0.62, 0.50, 0.40, 1.0))
    for gi in range(3):
        make_box(f"Out_Facade_Gallery_{gi}", (0.0, -11.6, -3.4 + gi * 3.4 + 3.2), (18.0, 0.6, 0.08), (0.14, 0.14, 0.15, 1.0))


def build_dumpster_fire_2026_10():
    """CHARACTER PASS (2026-10-03). The chapter: "a gumbo of stale
    bourbon, sweat, cheap perfume clinging to the rented sofa … The
    floor felt sticky. Everything felt sticky … The kitchenette. A
    monument to neglect. The sink full of cloudy glasses. An ashtray
    overflowing … A dumpster fire of a life." A sublet he crashed in:
    empties by the sofa, the pizza box, clothes on the floor, the
    duffel half unpacked at the bed's foot, the shoes kicked off at the
    door, the dishes, the pan, the second bottle, the mail, the
    cigarettes; the landlord's calendar, a Saints pennant on the brick,
    the cracked mirror, a votive on the TV stand, the sticky stain."""
    amber = (0.52, 0.32, 0.14, 0.85)
    paper = (0.90, 0.88, 0.82, 1.0)
    # ── by the sofa: empties, a can on its side, the pizza box
    make_bottle("Empty_0", -1.58, 2.05, 0.0, amber, h=0.26, r=0.035)
    make_bottle("Empty_1", -1.50, 2.32, 0.0, (0.30, 0.34, 0.26, 0.85), h=0.24, r=0.033)
    make_cyl("Empty_2_Side", (-1.70, 1.68, 0.035), 0.035, 0.24, amber, segments=8, axis='Y')
    make_cyl("Can_Side_2", (-1.45, 2.65, 0.033), 0.033, 0.12, (0.66, 0.18, 0.16, 1.0), segments=8, axis='X')
    make_box("Pizza_Box", (-1.40, 3.05, 0.02), (0.42, 0.42, 0.04), (0.74, 0.62, 0.42, 1.0))
    make_rot_box("Pizza_Box_Lid", (-1.40, 3.33, 0.215), (0.42, 0.42, 0.01), (0.70, 0.58, 0.40, 1.0), pitch=1.25)   # hinged at the box's north edge, its low end on the floor
    make_cyl("Pizza_Crust", (-1.30, 3.00, 0.048), 0.05, 0.015, (0.78, 0.60, 0.34, 1.0), segments=8)
    make_floor_stain("Sticky_Stain", (-1.62, 2.55), radius=0.16, tint=(0.44, 0.36, 0.26, 1.0))
    # ── clothes: a shirt, the jeans, a sock; the duffel at the bed's foot
    make_chamfer_box("Shirt_Floor", (-1.90, 3.75, 0.04), (0.42, 0.32, 0.08), (0.56, 0.50, 0.62, 1.0), chamfer=0.03)
    make_chamfer_box("Jeans_Floor", (-1.25, 3.95, 0.035), (0.62, 0.30, 0.07), (0.26, 0.30, 0.42, 1.0), chamfer=0.03)
    make_box("Sock_Floor", (-0.95, 3.72, 0.015), (0.08, 0.16, 0.03), (0.80, 0.80, 0.76, 1.0))
    make_chamfer_box("Duffel", (0.90, 2.60, 0.16), (0.62, 0.34, 0.32), (0.26, 0.28, 0.24, 1.0), chamfer=0.05)
    make_box("Duffel_Strap", (0.90, 2.60, 0.33), (0.40, 0.05, 0.02), (0.18, 0.18, 0.16, 1.0))
    make_chamfer_box("Duffel_Sleeve_Out", (1.26, 2.52, 0.05), (0.26, 0.14, 0.10), (0.62, 0.56, 0.44, 1.0), chamfer=0.03)
    make_box("Shoe_A", (0.42, 0.46, 0.05), (0.11, 0.30, 0.10), (0.16, 0.14, 0.12, 1.0))
    make_rot_box("Shoe_B", (0.60, 0.42, 0.06), (0.11, 0.30, 0.10), (0.16, 0.14, 0.12, 1.0), yaw=0.4)
    # ── the kitchenette's week: plates, the pan, the second bottle on its
    #    side, the mail, the cigarettes and the lighter
    for k in range(2):
        make_plate(f"Dirty_Plate_{k}", -0.30, 5.72, 0.965 + k * 0.014, (0.82, 0.80, 0.74, 1.0), r=0.11)
    make_box("Dirty_Plate_Smear", (-0.28, 5.72, 0.996), (0.08, 0.06, 0.002), (0.56, 0.40, 0.26, 1.0))
    make_cyl("Pan", (0.92, 5.78, 0.985), 0.12, 0.04, (0.20, 0.20, 0.22, 1.0), segments=12)
    make_cyl("Pan_Handle", (0.76, 5.78, 0.99), 0.012, 0.18, (0.20, 0.20, 0.22, 1.0), segments=6, axis='X')
    make_cyl("Second_Bottle_Side", (0.50, 5.33, 1.00), 0.035, 0.22, amber, segments=8, axis='X')
    make_cyl("Second_Bottle_Side_Neck", (0.50 + 0.145, 5.33, 1.00), 0.013, 0.07, amber, segments=8, axis='X')
    make_cyl("Second_Bottle_Side_Cap", (0.50 + 0.19, 5.33, 1.00), 0.016, 0.02, (0.18, 0.16, 0.14, 1.0), segments=8, axis='X')
    make_box("Second_Bottle_Side_Label", (0.48, 5.33 - 0.036, 1.00), (0.09, 0.010, 0.05), (0.94, 0.90, 0.78, 1.0))
    make_box("Mail_Pile", (-1.00, 5.50, 0.98), (0.20, 0.28, 0.03), paper)
    make_box("Mail_Pile_Red", (-0.98, 5.52, 0.998), (0.18, 0.10, 0.004), (0.80, 0.26, 0.22, 1.0))
    make_box("Cigarette_Pack", (-0.95, 5.76, 0.975), (0.055, 0.085, 0.02), (0.20, 0.42, 0.26, 1.0))
    make_box("Lighter", (-0.86, 5.70, 0.973), (0.025, 0.06, 0.012), (0.86, 0.28, 0.20, 1.0))
    make_cyl("Cloudy_Glass_3", (-0.88, 5.42, 1.02), 0.03, 0.10, (0.72, 0.74, 0.70, 0.6), segments=8)
    make_cyl("Cloudy_Glass_4_Side", (-0.40, 5.40, 0.995), 0.03, 0.10, (0.72, 0.74, 0.70, 0.6), segments=8, axis='Y')
    # ── the walls: the landlord's calendar, a Saints pennant on the
    #    brick, a cracked mirror; the votive on the TV stand
    make_calendar("Sublet_Calendar", (1.90, ROOM_D - 0.1, 1.70), axis='X')
    make_box("Pennant", (ROOM_W / 2.0 - 0.112, 1.20, 2.20), (0.006, 0.50, 0.18), (0.84, 0.70, 0.30, 1.0))
    make_box("Pennant_Stripe", (ROOM_W / 2.0 - 0.115, 1.03, 2.20), (0.004, 0.14, 0.18), (0.10, 0.10, 0.10, 1.0))
    make_box("Cracked_Mirror_Frame", (-ROOM_W / 2.0 + 0.112, 4.50, 1.60), (0.02, 0.44, 0.60), (0.30, 0.24, 0.18, 1.0))
    make_box("Cracked_Mirror_Glass", (-ROOM_W / 2.0 + 0.124, 4.50, 1.60), (0.004, 0.38, 0.54), (0.62, 0.66, 0.68, 1.0))
    make_rot_box("Mirror_Crack", (-ROOM_W / 2.0 + 0.127, 4.52, 1.62), (0.002, 0.006, 0.40), (0.30, 0.32, 0.34, 1.0), roll=0.5)
    make_cyl("Votive", (3.05, 2.55, 0.69), 0.03, 0.08, (0.86, 0.82, 0.74, 1.0), segments=8)
    make_box("Votive_Label", (3.018, 2.55, 0.69), (0.004, 0.04, 0.05), (0.40, 0.50, 0.70, 1.0))


def main():
    clear_scene(); build_shell(); build_shuttered_windows(); build_bedroom_wing(); build_bed(); build_front_room_draft4(); build_armoire(); build_decor(); build_ceiling_infra()
    build_hero_props()
    build_detail_pass_2026_08()
    build_use_states_d4()
    build_hero_props_2026_09()
    build_draft3_2026_09()
    build_dumpster_fire_2026_10()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../assets/3d/locales/new_orleans_apartment.glb"))
    print(f"\n[build_new_orleans_apartment] exporting to {out}")
    export_glb(out)

if __name__ == "__main__": main()
