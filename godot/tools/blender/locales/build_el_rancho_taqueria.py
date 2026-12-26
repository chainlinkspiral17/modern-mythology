"""el_rancho_taqueria — El Rancho, the taqueria (vols 5-7).

2026-08-03 tail pass: the round pedestal 2-tops (where group scenes
stage) are replaced with the LONG BOOTH + two square 6-tops the
prose seats; added the DRIVE-THRU window on the E wall with its
speaker box and the taped "SPEAKER BROKE — PULL FORWARD" sign, the
tip jar, the counter's yellow order pad, and the sauce-packet box.
"""
import os, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import palette as P
from _props.geometry import clear_scene, make_box, make_cyl, export_glb
from _props.structure import make_floor, make_wall, make_ceiling, make_crown_molding, make_window, make_case_shell
from _props.store_fixtures import make_counter, make_counter_bullnose, make_register
from _props.shelving import make_snack_aisle, make_endcap
from _props.food_service import make_coffee_pots
from _props.decor import make_wall_clock, make_floor_plant, make_faded_poster, make_calendar
from _props.safety import make_smoke_detector, make_hvac_vent, make_fluorescent_tube_fixture
from _props.objects import make_bottle

# DRAFT 3 (2026-10-21, the Deck: "Certain interiors look poorly arranged and
# cramped"; room_crowding_audit: 43% of the floor filled, under half of it
# walkable). 7 x 6 m held a long booth with loose chairs, two six-tops whose
# facing chairs stood 20 cm apart, the register, the salsa station and the
# drive-thru — and the prose seats a team in it ("The Vinton team — twenty
# kids — pulls in"; "Coach Guidry has the long booth at the back"; "The
# drive-thru is at the back"; "Coach K and Eileen are in the booth across
# from Coach Guidry"). The room is 10 x 9 now: the long booth across the
# BACK wall with a bench facing it across the table, the kids' two six-tops
# in the SW corner, two-tops along the E wall under the neon, the register
# back right with an open lane to it from the door, the salsa station by
# the door, the drive-thru window at the back behind the counter.
ROOM_W = 10.0; ROOM_D = 9.0; CEIL = 2.8
DT_Y = ROOM_D - 1.15     # the drive-thru window's centre on the E wall
PAL_WALL = {"wall":(0.96,0.84,0.62,1.0),"baseboard":(0.62,0.42,0.22,1.0)}
COL_FLOOR = (0.62,0.46,0.30,1.0); COL_SEAM = (0.32,0.22,0.14,1.0); COL_WOOD = (0.42,0.30,0.18,1.0)
COL_ACCENT = (0.78,0.42,0.22,1.0)

from _props.structure import make_wall_with_openings   # (2026-10-07)

from _props.structure import make_frame_ring   # (2026-10-07: the frame boards → rings)

from _props.views import make_view   # (2026-10-07)
from _props.geometry import make_rot_box

def build_shell():
    make_floor("Floor", (0.0, ROOM_D/2.0, 0.0), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4,
               palette={"vinyl": COL_FLOOR, "seam": COL_SEAM})
    # (2026-10-07, window_backing_audit) the loop unrolled: Wall_E is cut
    make_wall("Wall_W", (-ROOM_W/2.0, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y', palette=PAL_WALL, baseboard_face_sign=+1)
    make_wall_with_openings("Wall_E", (+ROOM_W/2.0, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y', palette=PAL_WALL, baseboard_face_sign=-1, openings=[(DT_Y, 1.450, 0.600, 1.040)])
    make_wall("Wall_N", (0.0, ROOM_D, 0), length=ROOM_W+0.4, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=-1)
    make_wall("Wall_S_W", (-(ROOM_W/4.0+0.5), 0.0, 0), length=ROOM_W/2.0-1.0, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1)
    make_wall("Wall_S_E", (+(ROOM_W/4.0+0.5), 0.0, 0), length=ROOM_W/2.0-1.0, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1)
    make_box("Wall_S_AboveDoor", (0.0, 0.0, CEIL-0.30), (2.0, 0.20, 0.60), PAL_WALL["wall"])
    make_ceiling("Ceil", (0.0, ROOM_D/2.0, CEIL), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4)

def build_register_counter():
    # make_counter's `depth` is the X extent, `length` the Y —
    # so length>depth built this counter ROTATED 90 DEGREES:
    # a narrow face against the wall and the run jutting into
    # the room. Swapped 2026-08-12 (same bug as the New
    # Orleans bar and the pit stop's lunch counter).
    top_z = make_counter("Register", (ROOM_W/4.0, ROOM_D-1.5, 0.0), length=1.00, depth=2.40, height=0.95,
                         palette={"formica": COL_WOOD, "top": (0.18, 0.12, 0.20, 1.0), "kick": (0.18, 0.12, 0.20, 1.0)})
    make_register("RegisterMachine", (ROOM_W/4.0, ROOM_D-1.5-0.30, top_z), operator='+Y')   # (pass 453) the cashier is on the wall side
    # Chip warmer on the counter — metal case, warm lamp, tortilla chips.
    cx, cy = ROOM_W/4.0-0.85, ROOM_D-1.5
    # an open shell on the counter top, the lamp under its lid, chips on
    # its floor (2026-09-24: a solid body with the chips inside it)
    make_case_shell("ChipWarmer_Body", (cx, cy, top_z+0.20), (0.46,0.46,0.40), P.METAL_STEEL, open_face='-X')   # on the top (the kit's top_z is the true top since 2026-09-23)
    for gi, (gy, gw) in enumerate(((-0.12, 0.02), (-0.06, 0.01))):
        make_box(f"ChipWarmer_Glint_{gi}", (cx-0.21, cy+gy, top_z+0.20), (0.004, gw, 0.36), (0.86, 0.90, 0.92, 1.0))
    make_box("ChipWarmer_Lamp", (cx, cy, top_z+0.365), (0.42,0.42,0.03), (1.0,0.78,0.32,1.0))
    for i in range(3):
        make_box(f"Chips_{i}", (cx-0.12+i*0.12, cy, top_z+0.09), (0.08,0.32,0.14), (0.92,0.78,0.42,1.0))
    # Tip jar by the register (a few coins + folded bills).
    jx, jy = ROOM_W/4.0+0.55, ROOM_D-1.85
    make_cyl("TipJar", (jx, jy, top_z+0.09), 0.055, 0.18, (0.80, 0.86, 0.88, 0.55), segments=10)
    make_box("TipJar_Bills", (jx, jy, top_z+0.06), (0.07, 0.05, 0.05), (0.55, 0.62, 0.48, 1.0))
    make_box("TipJar_Label", (jx, jy-0.055, top_z+0.10), (0.07, 0.005, 0.05), (0.94, 0.92, 0.84, 1.0))
    # The yellow order pad + pen by the register.
    make_box("Order_Pad", (ROOM_W/4.0+0.35, ROOM_D-1.25, top_z+0.012), (0.15, 0.21, 0.012), (0.94, 0.88, 0.42, 1.0))
    make_cyl("Order_Pen", (ROOM_W/4.0+0.50, ROOM_D-1.20, top_z+0.007), 0.007, 0.13, (0.20, 0.24, 0.40, 1.0), axis='Y', segments=6)
    # Cardboard sauce-packet box at the counter's end.
    make_box("Sauce_Box", (ROOM_W/4.0+0.95, ROOM_D-1.5, top_z+0.07), (0.30, 0.24, 0.13), (0.62, 0.50, 0.34, 1.0))
    for si2 in range(6):
        make_box(f"Sauce_Packet_{si2}", (ROOM_W/4.0+0.86+0.06*(si2%3), ROOM_D-1.56+0.07*(si2//3), top_z+0.145),
                 (0.05, 0.06, 0.012), (0.70, 0.18, 0.12, 1.0))

def build_menu_board():
    mx, my, mz = ROOM_W/4.0, ROOM_D-0.12, 2.05   # on the wall's face (2026-10-09: the menu board stood inside the wall)
    make_box("MenuBoard_Frame", (mx, my+0.01, mz), (2.34, 0.02, 1.02), P.METAL_STEEL)
    make_box("MenuBoard", (mx, my, mz), (2.24, 0.04, 0.92), (0.14,0.13,0.12,1.0))
    row_cols = [(0.98,0.86,0.44,1.0),(0.92,0.62,0.28,1.0),(0.86,0.44,0.30,1.0),(0.72,0.82,0.60,1.0)]
    for col_i in range(2):
        for row in range(4):
            make_box(f"Menu_{col_i}_{row}", (mx-0.55+col_i*1.10, my-0.0225, mz+0.28-row*0.18),
                     (0.80, 0.005, 0.05), row_cols[row])

def build_salsa_station():
    sx, sy = 3.00, 0.55   # against the S wall east of the door (draft 3; it stood where the long booth goes)
    make_box("Salsa_Table", (sx, sy, 0.45), (1.10, 0.62, 0.06), COL_WOOD)
    for k,(ox,oy) in enumerate([(-0.46,-0.24),(0.46,-0.24),(-0.46,0.24),(0.46,0.24)]):
        make_box(f"Salsa_Leg_{k}", (sx+ox, sy+oy, 0.21), (0.05,0.05,0.42), COL_WOOD)   # to the floor (2026-09-24: 3 cm short)
    salsa_cols = [(0.72,0.20,0.16,1.0),(0.36,0.52,0.24,1.0),(0.86,0.62,0.24,1.0)]
    for i in range(3):
        px = sx-0.34+i*0.34
        make_box(f"SalsaPan_{i}", (px, sy-0.05, 0.53), (0.26,0.32,0.10), P.METAL_STEEL)
        make_box(f"Salsa_{i}", (px, sy-0.05, 0.58), (0.22,0.28,0.03), salsa_cols[i])
    for i,col in enumerate([(0.86,0.22,0.16,1.0),(0.86,0.72,0.20,1.0),(0.36,0.46,0.24,1.0)]):
        # Hot-sauce bottles line the table's FRONT edge, clear of
        # the salsa pans (bottle 1 stood in salsa 2).
        make_bottle(f"Bottle_{i}", sx + 0.40, sy + 0.22 + i * 0.06, 0.48,   # on the table top (2026-09-24: 2 cm over it)
                    col, h=0.16, r=0.026)
    make_box("Napkins", (sx-0.40, sy+0.22, 0.54), (0.16,0.10,0.12), P.METAL_STEEL)

def _make_table(prefix, cx, cy):
    make_cyl(f"{prefix}_Top", (cx, cy, 0.74), 0.42, 0.05, COL_WOOD, segments=12)
    make_cyl(f"{prefix}_Column", (cx, cy, 0.38), 0.06, 0.68, P.METAL_BLACK)
    make_cyl(f"{prefix}_Base", (cx, cy, 0.03), 0.30, 0.05, P.METAL_BLACK, segments=12)
    for ci, ox in enumerate((-0.66, 0.66)):
        chx, chy = cx+ox, cy
        make_box(f"{prefix}_Ch{ci}_Seat", (chx, chy, 0.45), (0.38,0.38,0.05), COL_ACCENT)
        bx = chx + (-0.17 if ox < 0 else 0.17)
        make_box(f"{prefix}_Ch{ci}_Back", (bx, chy, 0.68), (0.04,0.38,0.44), COL_ACCENT)
        for k,(lx,ly) in enumerate([(-0.15,-0.15),(0.15,-0.15),(-0.15,0.15),(0.15,0.15)]):
            make_box(f"{prefix}_Ch{ci}_Leg_{k}", (chx+lx, chy+ly, 0.22), (0.04,0.04,0.42), P.METAL_BLACK)

def build_tables():
    """Draft 3: the LONG BOOTH across the back wall — the vinyl bench on
    the wall, the long table, and a bench with its own back facing it, so
    a party sits across from each other ("Coach K, across the booth"); the
    two SIX-TOPS in the SW corner (the Vinton kids "in the corner"); two
    café two-tops along the E wall under the neon. The middle of the room
    is the lane from the door to the register."""
    # ── the long booth, back wall, W of the register's queue
    bL, bR = -ROOM_W/2.0 + 0.25, -0.90
    bc, blen = (bL + bR) / 2.0, bR - bL
    wy = ROOM_D - 0.10                   # the N wall's face
    make_box("LongBooth_Back", (bc, wy - 0.05, 0.80), (blen, 0.10, 0.85), COL_ACCENT)
    make_box("LongBooth_Seat", (bc, wy - 0.33, 0.44), (blen, 0.46, 0.10), COL_ACCENT)
    make_box("LongBooth_Base", (bc, wy - 0.33, 0.20), (blen - 0.05, 0.44, 0.38), (0.40, 0.22, 0.12, 1.0))
    make_box("LongBooth_Table", (bc, wy - 0.94, 0.74), (blen - 0.20, 0.70, 0.05), COL_WOOD)
    for li, lxo in enumerate((-1.45, 0.0, 1.45)):
        make_box(f"LongBooth_TLeg_{li}", (bc + lxo, wy - 0.94, 0.36), (0.06, 0.06, 0.72), P.METAL_BLACK)
    make_box("LongBooth_Bench_Seat", (bc, wy - 1.56, 0.44), (blen - 0.20, 0.46, 0.10), COL_ACCENT)
    make_box("LongBooth_Bench_Base", (bc, wy - 1.56, 0.20), (blen - 0.25, 0.44, 0.38), (0.40, 0.22, 0.12, 1.0))
    make_box("LongBooth_Bench_Back", (bc, wy - 1.84, 0.80), (blen - 0.20, 0.10, 0.85), COL_ACCENT)
    # ── the two six-tops, SW corner
    for ti,(tx,ty) in enumerate([(-3.0, 2.2), (-3.0, 4.8)]):
        make_box(f"SixTop_{ti}_Top", (tx, ty, 0.74), (1.60, 0.90, 0.05), COL_WOOD)
        for li2,(lxo,lyo) in enumerate([(-0.70,-0.38),(0.70,-0.38),(-0.70,0.38),(0.70,0.38)]):
            make_box(f"SixTop_{ti}_Leg_{li2}", (tx+lxo, ty+lyo, 0.36), (0.06, 0.06, 0.72), P.METAL_BLACK)
        for ci2,(cxo,cyo,along_x) in enumerate([(-0.50,-0.75,True),(0.50,-0.75,True),
                                                (-0.50,0.75,True),(0.50,0.75,True),
                                                (-1.05,0.0,False),(1.05,0.0,False)]):
            make_box(f"SixTop_{ti}_Ch{ci2}_Seat", (tx+cxo, ty+cyo, 0.45), (0.38, 0.38, 0.05), COL_ACCENT)
            # legs (2026-09-08)
            for lx_ in (-1, 1):
                for ly_ in (-1, 1):
                    make_box(f"SixTop_{ti}_Ch{ci2}_Leg_{lx_:+d}_{ly_:+d}",
                             (tx+cxo + lx_ * 0.15, ty+cyo + ly_ * 0.15, 0.22),
                             (0.035, 0.035, 0.44), P.METAL_BLACK)
            if along_x:
                byo = 0.17 if cyo > 0 else -0.17
                make_box(f"SixTop_{ti}_Ch{ci2}_Back", (tx+cxo, ty+cyo+byo, 0.68), (0.38, 0.04, 0.44), COL_ACCENT)
            else:
                bxo = 0.17 if cxo > 0 else -0.17
                make_box(f"SixTop_{ti}_Ch{ci2}_Back", (tx+cxo+bxo, ty+cyo, 0.68), (0.04, 0.38, 0.44), COL_ACCENT)
        # Sauce caddy + napkins on each six-top.
        make_box(f"SixTop_{ti}_Caddy", (tx, ty+0.15, 0.80), (0.16, 0.12, 0.10), (0.72, 0.20, 0.14, 1.0))
        make_box(f"SixTop_{ti}_Napkins", (tx-0.20, ty-0.10, 0.815), (0.13, 0.06, 0.10), P.METAL_STEEL)
    # ── two café two-tops along the E wall, under the neon
    for k, ty in enumerate((2.70, 5.10)):
        _make_table(f"TwoTop_{k}", ROOM_W/2.0 - 1.15, ty)


def build_drive_thru_2026_08():
    """The DRIVE-THRU on the E wall: sliding service window, the
    outside speaker box, and the taped SPEAKER BROKE sign (the
    order everyone yells through the window instead)."""
    wx = ROOM_W/2.0 - 0.10
    # X-thin window (E wall — hand-built; make_window is Y-axis only).
    make_frame_ring("DriveThru_Frame", (wx, DT_Y - 0.25, 1.45), (0.08, 1.30, 1.20), (0.55, 0.55, 0.58, 1.0))
    make_box("DriveThru_Glass", (wx+0.01, DT_Y, 1.45), (0.03, 0.60, 1.04), (0.62, 0.72, 0.76, 0.6))
    make_box("DriveThru_Slide", (wx+0.02, DT_Y - 0.55, 1.45), (0.03, 0.55, 1.04), (0.58, 0.68, 0.72, 0.7))
    make_box("DriveThru_Sill", (wx-0.10, DT_Y - 0.25, 0.86), (0.30, 1.40, 0.05), (0.66, 0.62, 0.56, 1.0))
    # Interior headset hook + ticket spike at the window.
    make_cyl("DriveThru_Headset_Hook", (wx+0.13, DT_Y + 0.30, 1.65), 0.02, 0.06, P.METAL_STEEL, axis='X', segments=6)   # on the wall's inner face (2026-09-22: it was outside the wall)
    make_cyl("DriveThru_Ticket_Spike", (wx-0.16, DT_Y - 0.60, 0.92), 0.006, 0.12, P.METAL_STEEL)
    # Outside: the speaker box on a post + the taped sign.
    make_cyl("Speaker_Post", (ROOM_W/2.0+1.2, DT_Y - 1.65, 0.60), 0.04, 1.20, P.METAL_BLACK)
    make_box("Speaker_Box", (ROOM_W/2.0+1.2, DT_Y - 1.65, 1.35), (0.34, 0.24, 0.44), (0.30, 0.30, 0.32, 1.0))
    make_box("Speaker_Grille", (ROOM_W/2.0+1.06, DT_Y - 1.65, 1.40), (0.02, 0.16, 0.20), (0.16, 0.16, 0.18, 1.0))
    make_box("Speaker_Broke_Sign", (ROOM_W/2.0+1.04, DT_Y - 1.65, 1.12), (0.015, 0.20, 0.14), (0.94, 0.92, 0.84, 1.0))
    make_box("Speaker_Sign_Tape", (ROOM_W/2.0+1.03, DT_Y - 1.65, 1.20), (0.012, 0.10, 0.02), (0.75, 0.72, 0.60, 1.0))
    # Asphalt lane strip under the window.
    make_box("DriveThru_Lane", (ROOM_W/2.0+1.5, DT_Y - 0.65, -0.02), (2.6, 5.5, 0.04), (0.30, 0.30, 0.32, 1.0))

def build_neon_sign():
    sx = ROOM_W/2.0-0.145; sy = ROOM_D/2.0; sz = 2.0   # the neon off the wall's face (2026-10-09: inside the wall)
    pink=(0.96,0.24,0.62,1.0); cyan=(0.30,0.82,0.92,1.0); amber=(1.0,0.72,0.28,1.0)
    make_box("Neon_Board", (sx+0.03, sy, sz), (0.03, 1.80, 0.92), (0.10,0.08,0.10,1.0))
    make_cyl("Neon_Top", (sx, sy, sz+0.38), 0.02, 1.70, pink, axis='Y')
    make_cyl("Neon_Bot", (sx, sy, sz-0.38), 0.02, 1.70, pink, axis='Y')
    make_cyl("Neon_L", (sx, sy-0.85, sz), 0.02, 0.76, pink, axis='Z')
    make_cyl("Neon_R", (sx, sy+0.85, sz), 0.02, 0.76, pink, axis='Z')
    for i in range(5):
        make_cyl(f"Neon_TxtA_{i}", (sx, sy-0.60+i*0.30, sz+0.12), 0.015, 0.22, cyan, axis='Z')
    for i in range(6):
        make_cyl(f"Neon_TxtB_{i}", (sx, sy-0.70+i*0.28, sz-0.14), 0.015, 0.18, amber, axis='Z')

def build_string_lights():
    for strand in range(2):
        sy = ROOM_D*(0.32+strand*0.34)
        make_box(f"Festoon_Wire_{strand}", (0.0, sy, CEIL-0.12), (ROOM_W-0.6, 0.01, 0.01), P.METAL_BLACK)
        for e in (-1, 1):   # drops from the ceiling at the wire's ends (2026-09-22: it hung on nothing)
            make_cyl(f"Festoon_Drop_{strand}_{e:+d}", (e * (ROOM_W/2.0 - 0.35), sy, CEIL-0.06), 0.005, 0.12, P.METAL_BLACK, segments=4)
        span = ROOM_W-0.8
        for b in range(9):
            bx = -span/2.0 + b*(span/8.0)
            make_cyl(f"Festoon_Bulb_{strand}_{b}", (bx, sy, CEIL-0.165), 0.035, 0.08, (1.0,0.82,0.5,1.0))   # on the wire

def build_ceiling_infra():
    for j in range(2):
        ypos = ROOM_D * (0.30 + j * 0.40)
        make_fluorescent_tube_fixture(f"Fluor_{j}", (0.0, ypos, CEIL), length=1.40, width=0.34)
    make_smoke_detector("Smoke", (0.0, ROOM_D/2.0, CEIL))

def build_exterior_2026_10():
    """THE OUTSIDE (2026-10-10). vol6 ch16: "TAQUERIA EL RANCHO in red paint
    on a yellow building, with the small image of a steer's head on the
    side of the building under the sign, faded by twenty-some Texas summers
    into the small orange that red paint becomes ... The drive-thru is at
    the back ... BT pulls into the drive-thru lane ... He parks in the small
    lot at the side of the building, in the spot under the steer's head."
    The whole segment happens outside, in the car — and it played on the
    dining room. The building gets its yellow skin and its parapet, the
    red sign over the front, the faded steer's head painted on the W side
    over the lot, the lot with its stripes, BT's beige Altima in the spot
    under the head, the pole light; the drive-thru lane already runs past
    the E window. Preset `el_rancho_drive_thru`."""
    yel = (0.90, 0.74, 0.30, 1.0); red = (0.78, 0.18, 0.14, 1.0); faded = (0.88, 0.50, 0.26, 1.0)
    ox = ROOM_W / 2.0 + 0.11            # the walls' outer faces (+0.01 proud)
    H = CEIL + 0.70                     # the parapet's top
    # the yellow skin, cut round the door and the drive-thru window
    make_box("Facade_Skin_W", (-ox, ROOM_D / 2.0, H / 2.0), (0.02, ROOM_D + 0.44, H), yel)
    make_box("Facade_Skin_N", (0.0, ROOM_D + 0.11, H / 2.0), (ROOM_W + 0.44, 0.02, H), yel)
    for i, (x0, x1) in enumerate(((-ROOM_W / 2.0 - 0.12, -1.0), (1.0, ROOM_W / 2.0 + 0.12))):
        make_box(f"Facade_Skin_S_{i}", ((x0 + x1) / 2.0, -0.11, H / 2.0), (x1 - x0, 0.02, H), yel)
    make_box("Facade_Skin_S_Head", (0.0, -0.11, (2.2 + H) / 2.0), (2.0, 0.02, H - 2.2), yel)
    for i, (y0, y1, z0, z1) in enumerate(((-0.22, DT_Y - 0.30, 0.0, H), (DT_Y + 0.30, ROOM_D + 0.22, 0.0, H), (DT_Y - 0.30, DT_Y + 0.30, 0.0, 0.93), (DT_Y - 0.30, DT_Y + 0.30, 1.97, H))):
        make_box(f"Facade_Skin_E_{i}", (ox, (y0 + y1) / 2.0, (z0 + z1) / 2.0), (0.02, y1 - y0, z1 - z0), yel)
    make_box("Roof_Slab", (0.0, ROOM_D / 2.0, CEIL + 0.18), (ROOM_W + 0.40, ROOM_D + 0.40, 0.16), (0.40, 0.38, 0.36, 1.0))
    make_box("Parapet_Cap_S", (0.0, -0.13, H + 0.03), (ROOM_W + 0.48, 0.06, 0.06), (0.86, 0.84, 0.80, 1.0))
    # the sign over the front: red letters on the yellow, a board above the parapet
    # (2026-12-26: "Fix the signs") the board is its picture's shape, 21:9: at 5.6 x 1.1 m
    # the game cut TAQUERIA in half
    make_box("Sign_Board", (0.0, -0.16, H + 1.015), (4.4, 0.08, 1.89), yel)
    make_box("Sign_Board_Legs", (0.0, -0.16, H + 0.03), (4.0, 0.06, 0.06), (0.30, 0.30, 0.32, 1.0))
    for i in range(8):
        make_box(f"Sign_Taqueria_Letter_{i}", (-1.68 + i * 0.48, -0.205, H + 1.47), (0.34, 0.01, 0.42), red)
    for i in range(9):
        make_box(f"Sign_El_Rancho_Letter_{i}", (-1.92 + i * 0.48, -0.205, H + 0.72), (0.36, 0.01, 0.56), red)
    # the steer's head on the W side, under a painted name — faded to orange
    hx, hy, hz = -ox - 0.012, 3.0, 1.75
    make_box("Steer_Head_Painted_Face", (hx, hy, hz), (0.004, 0.62, 0.72), faded)
    make_box("Steer_Head_Painted_Muzzle", (hx, hy, hz - 0.46), (0.004, 0.40, 0.26), faded)
    for s in (-1, 1):
        make_rot_box(f"Steer_Head_Painted_Horn_{s:+d}", (hx, hy + s * 0.60, hz + 0.40), (0.004, 0.70, 0.12), faded, roll=-s * 0.35)
        make_box(f"Steer_Head_Painted_Eye_{s:+d}", (hx - 0.001, hy + s * 0.15, hz + 0.08), (0.004, 0.08, 0.08), (0.36, 0.20, 0.14, 1.0))
    for i in range(9):
        # (2026-11-09) under the roof slab's overhang (its underside 2.90),
        # not into it: at hz + 1.12 the top 12 cm of every letter was inside
        make_box(f"Steer_Wall_Name_Letter_{i}", (hx, hy - 1.6 + i * 0.40, hz + 0.95), (0.004, 0.28, 0.30), (0.86, 0.36, 0.22, 1.0))
    # the side lot under the head, its stripes, BT's Altima in the spot, the pole light
    make_box("Lot_Asphalt", (-ox - 5.0, ROOM_D / 2.0, -0.02), (10.0, ROOM_D + 6.0, 0.04), (0.30, 0.30, 0.32, 1.0))
    for i, y in enumerate((0.6, 1.8 + 0.6, 4.2, 5.4)):
        make_box(f"Lot_Stripe_{i}", (-ox - 2.9, y, 0.001), (5.0, 0.10, 0.004), (0.86, 0.86, 0.80, 1.0))
    make_box("Lot_Wheel_Stop", (-ox - 0.75, hy, 0.06), (0.20, 1.60, 0.12), (0.70, 0.68, 0.62, 1.0))
    from _props.vehicles import make_car
    make_car("BT_Altima", -ox - 3.15, hy, 4.7, (0.72, 0.64, 0.52, 1.0), along="X", z0=0.0)
    make_cyl("Lot_Pole", (-ox - 8.5, 7.5, 3.0), 0.08, 6.0, (0.30, 0.30, 0.32, 1.0), segments=8)
    make_box("Lot_Pole_Head", (-ox - 8.0, 7.5, 5.95), (1.00, 0.36, 0.16), (0.30, 0.30, 0.32, 1.0))
    make_box("Lot_Pole_Lamp", (-ox - 7.8, 7.5, 5.86), (0.60, 0.28, 0.02), (0.98, 0.88, 0.62, 1.0))


def main():
    clear_scene()
    build_shell()
    build_register_counter()
    build_menu_board()
    build_salsa_station()
    build_tables()
    build_drive_thru_2026_08()
    build_neon_sign()
    build_string_lights()
    build_ceiling_infra()
    build_exterior_2026_10()
    # what is outside the window (2026-10-07, _props/views.py)
    make_view("View_E", "E", ROOM_W/2.0, DT_Y, kind="street", ground_z=0.0, seed=29)   # the drive-thru lane, the road past it
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/el_rancho_taqueria.glb"))
    print(f"\n[build_el_rancho_taqueria] exporting to {out}")
    export_glb(out)

if __name__ == "__main__":
    main()
