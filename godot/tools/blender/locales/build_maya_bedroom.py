"""Maya's Bedroom — vol6 — Maya Daigle (vol6_ch2: "Maya Daigle's Bedroom";
she lives with her grandmother Linda in the house on the cul-de-sac —
2026-10-09: this docstring had her as "Maya Miller (Chief Miller's
daughter)", which is Sam), a sharp, observant teenage girl. Distinct LAVENDER + teal palette and a
teen-girl prop set (vanity + round mirror + string lights, a bulletin
board of photos & concert tickets, a bookshelf of paperbacks, a record
player, plants, a patterned duvet + throw pillows, a hamper, a rug) so
the room reads unmistakably as HERS — not a reskin of Sam's.

DRAFT 4 (2026-09-18, lore/_VISUAL_PROGRAM.md §3): turned desk legs and
an apron, a real desk lamp (weighted base, bent arm, cone head, bulb),
pulls on the nightstand and vanity, perfume bottles as bottles, the
record player with a record on the platter and a tonearm, the crate
slotted, the hamper a basket with a lid, the fairy string strung; HER
DOOR (the opening had no leaf) with stickers; first WEAR; D3 switch,
outlets, five cords; D5 the backyard through the north window (the
shared `make_backyard_view`). The .tscn gains the fairy string's wash.

DRAFT 5 (2026-10-09): the upstairs — the hall outside her door and her
grandmother's room across it, where ch2 stages the closeup grandmother,
the hands and the shortwave on 1776 kHz (build_upstairs_2026_10).

DRAFT 6 targets: the corkboard's photos as photos; the bookshelf's
paperbacks at a lean; the vanity mirror's frame as a lathe ring; the
duvet's pattern (the teal band as a real stripe); the box fan's blades;
Deck: the sheet's establish at night and `insert floorboard`.
"""
import os, sys, math
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import palette as P
from _props.geometry import (clear_scene, make_box, make_chamfer_box, make_cyl, make_lathe,
                             make_tube, make_rot_box, export_glb)
from _props.furniture import make_bed, make_lamp
from _props.geometry import make_blob
from _props.structure import make_floor, make_wall, make_ceiling, make_crown_molding, make_window, make_wall_with_openings
from _props.store_fixtures import make_counter, make_counter_bullnose, make_register
from _props.shelving import make_snack_aisle, make_endcap
from _props.food_service import make_coffee_pots, make_donut_display
from _props.decor import make_wall_clock, make_floor_plant, make_faded_poster, make_calendar
from _props.safety import make_smoke_detector, make_hvac_vent, make_fluorescent_tube_fixture, make_ceiling_speaker

ROOM_W = 4.8; ROOM_D = 5.6; CEIL = 2.6
# Lavender walls, teal accent — cool, distinct from the boys' tan rooms.
PAL_WALL = {"wall": (0.74, 0.68, 0.86, 1.0), "baseboard": (0.50, 0.44, 0.62, 1.0)}
COL_FLOOR = (0.70, 0.60, 0.50, 1.0); COL_SEAM = (0.44, 0.34, 0.26, 1.0); COL_WOOD = (0.56, 0.42, 0.52, 1.0)
COL_ACCENT = (0.36, 0.72, 0.70, 1.0)     # teal
COL_DUVET = (0.60, 0.42, 0.72, 1.0)      # violet duvet
COL_DUVET2 = (0.42, 0.70, 0.68, 1.0)     # teal patterned band
COL_PILLOW = (0.94, 0.80, 0.86, 1.0)     # blush throw pillows

def build_shell():
    make_floor("Floor", (0.0, ROOM_D/2.0, 0.0), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4,
               palette={"vinyl": COL_FLOOR, "seam": COL_SEAM})
    for nm, x, bb in [("Wall_W", -ROOM_W/2.0, +1), ("Wall_E", +ROOM_W/2.0, -1)]:
        make_wall(nm, (x, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y',
                  palette=PAL_WALL, baseboard_face_sign=bb)
    make_wall_with_openings("Wall_N", (0.0, ROOM_D, 0), length=ROOM_W+0.4, height=CEIL, axis='X',
              palette=PAL_WALL, baseboard_face_sign=-1, openings=[(0.0, 1.60, 1.60, 1.30)])   # cut 2026-10-07: the window was a pane on a solid wall; 2026-11-10: 1.60 x 1.30 (was 1.20 x 1.00)
    make_wall("Wall_S_W", (-(ROOM_W/4.0+0.5), 0.0, 0), length=ROOM_W/2.0-1.0, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1)
    make_wall("Wall_S_E", (+(ROOM_W/4.0+0.5), 0.0, 0), length=ROOM_W/2.0-1.0, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1)
    make_box("Wall_S_AboveDoor", (0.0, 0.0, CEIL-0.30), (2.0, 0.20, 0.60), PAL_WALL["wall"])
    make_ceiling("Ceil", (0.0, ROOM_D/2.0, CEIL), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4,
                 with_grid=False, with_stains=False,
                 palette={"tile": (0.96, 0.93, 0.74, 1.0)})  # the pale yellow ceiling
    for nm, ax, length, wx, wy in [
            ("Crown_W", 'Y', ROOM_D, -ROOM_W/2.0+0.10, ROOM_D/2.0),
            ("Crown_E", 'Y', ROOM_D, +ROOM_W/2.0-0.10, ROOM_D/2.0),
            ("Crown_N", 'X', ROOM_W, 0.0, ROOM_D-0.10),
            ("Crown_S", 'X', ROOM_W, 0.0, +0.10)]:
        make_crown_molding(nm, wall_x=wx, wall_y=wy, length=length, axis=ax, ceil_z=CEIL, palette={"wood": COL_WOOD})

def build_bed():
    # Re-arranged (2026-07-15): bed pushed under the N window, headboard
    # against the N wall — frees the W wall for the vanity and reads
    # distinct from the shared -ROOM_W/4 side-wall twin. Keeps her
    # violet/teal duvet + throw pillows.
    # (pass 804) a full-length bed: d 1.86 gave a 1.72 m mattress, a child's.
    # 2.04 gives the twin's 1.90; the head stays where it was against the N wall
    BED_D = 2.04
    bx, by = 0.0, ROOM_D - 1.15 + 0.93 - BED_D / 2.0
    # the shared bed, violet duvet made (2026-09-07); the headboard stays
    from _props.furniture import make_bed
    # "frame" (open underneath): the loose floorboard, the envelope and
    # the photograph hide UNDER this bed and their inserts look under it
    make_bed("Bed", bx, by, head="+Y", w=1.24, d=BED_D, style="frame",
             frame_col=(0.52, 0.40, 0.50, 1.0), mattress_col=(0.92, 0.86, 0.84, 1.0),
             blanket_col=COL_DUVET, pillow_col=P.PAPER, pillows=2, made=True, headboard=True)
    # Throw pillows in front of the sleeping pillow
    hy = by + BED_D / 2.0                     # the head end
    make_chamfer_box("Bed_ThrowPillow_A", (bx-0.30, hy - 0.81, 0.67), (0.34, 0.34, 0.16), COL_PILLOW)
    make_chamfer_box("Bed_ThrowPillow_B", (bx+0.30, hy - 0.81, 0.67), (0.34, 0.34, 0.16), COL_ACCENT)

def build_desk_lamp():
    # end against the E wall face at 1.90 (2026-09-23: 6 cm into it)
    dx, dy = ROOM_W/2.0 - 0.60, 1.5   # end against the E wall; the bed owns the N wall (2026-09-07)
    # draft 4 (2026-09-18): chamfered top, apron, turned legs; the lamp
    # a weighted base, a bent arm, a cone head
    make_chamfer_box("Desk_Top", (dx, dy, 0.74), (1.00, 0.60, 0.04), COL_WOOD, chamfer=0.01)
    make_box("Desk_Apron_F", (dx, dy-0.27, 0.68), (0.88, 0.02, 0.08), (0.46, 0.34, 0.44, 1.0))
    for li in range(4):
        lx, ly = dx+(-0.44,+0.44,-0.44,+0.44)[li], dy+(-0.24,-0.24,+0.24,+0.24)[li]
        make_lathe(f"Desk_Leg_{li}", (lx, ly, 0.0), [(0.022, 0.0), (0.03, 0.05), (0.02, 0.10), (0.026, 0.30), (0.032, 0.40), (0.022, 0.55), (0.022, 0.68), (0.03, 0.72)], COL_WOOD, segments=8)
    make_lathe("Lamp_Base", (dx-0.30, dy+0.20, 0.76), [(0.07, 0.0), (0.065, 0.02), (0.03, 0.035), (0.012, 0.04), (0.0, 0.04)], P.METAL_BLACK, segments=10)
    make_tube("Lamp_Arm", [(dx-0.30, dy+0.20, 0.80), (dx-0.30, dy+0.20, 1.02), (dx-0.22, dy+0.20, 1.14)], 0.01, P.METAL_BLACK, segments=5)
    make_lathe("Lamp_Head", (dx-0.20, dy+0.20, 1.10), [(0.0, 0.0), (0.03, 0.0), (0.065, 0.10), (0.06, 0.11), (0.0, 0.11)], COL_ACCENT, segments=10)
    make_lathe("Lamp_Bulb", (dx-0.20, dy+0.20, 1.11), [(0.0, 0.0), (0.02, 0.005), (0.024, 0.03), (0.0, 0.05)], (0.98, 0.94, 0.80, 1.0), segments=8)
    # A laptop, open, on the desk
    # (pass 458) THE THINKPAD: keys, trackpad, the red dot, and the chat
    # window lit on its screen ("The message from F.T. sits at the top of
    # the chat window") — it was a grey slab and a pale-blue slab
    from _props.objects import make_laptop
    make_laptop("Laptop", dx+0.16, dy+0.06, 0.76, screen="chat")
    # A little stack of paperbacks
    for bi in range(3):
        make_box(f"Desk_Book_{bi}", (dx-0.36, dy-0.14+bi*0.05, 0.79+bi*0.05), (0.16, 0.24, 0.05),
                 P.SNACK_TINTS[bi%len(P.SNACK_TINTS)])

def build_posters():
    # HER west wall (2026-10-08): it carried the same three posters as
    # Sam's, the third half behind her corkboard — on the contact sheet
    # the two rooms were one room. A mandala tapestry in her lavender and
    # teal, hung by its rod, its fringe loose; the corkboard stays hers.
    wx = -ROOM_W/2.0 + 0.10 + 0.0025           # on the wall's face
    ty, tz, tw, th = 2.10, 1.62, 1.50, 1.10
    make_box("Tapestry_Body", (wx, ty, tz), (0.005, tw, th), (0.22, 0.38, 0.42, 1.0))
    for k, (r, col) in enumerate(((0.46, (0.66, 0.56, 0.78, 1.0)), (0.36, (0.92, 0.88, 0.78, 1.0)),
                                  (0.26, (0.30, 0.56, 0.58, 1.0)), (0.15, (0.82, 0.52, 0.58, 1.0)),
                                  (0.06, (0.96, 0.90, 0.70, 1.0)))):
        make_cyl(f"Tapestry_Ring_{k}", (wx + 0.0035 + 0.0021 * k, ty, tz), r, 0.002, col, axis='X', segments=20)
    for ci, (dy, dz) in enumerate(((-0.58, 0.40), (0.58, 0.40), (-0.58, -0.40), (0.58, -0.40))):
        make_cyl(f"Tapestry_Corner_{ci}", (wx + 0.0035, ty + dy, tz + dz), 0.08, 0.002, (0.66, 0.56, 0.78, 1.0), axis='X', segments=12)
    for e in (-1, 1):
        make_box(f"Tapestry_Border_{e:+d}", (wx + 0.0035, ty, tz + e * (th / 2.0 - 0.04)), (0.002, tw - 0.06, 0.03), (0.92, 0.88, 0.78, 1.0))
    make_cyl("Tapestry_Rod", (wx + 0.012, ty, tz + th / 2.0 + 0.012), 0.012, tw + 0.12, (0.52, 0.40, 0.28, 1.0), axis='Y', segments=8)
    for fi in range(14):
        make_box(f"Tapestry_Fringe_{fi}", (wx, ty - tw / 2.0 + 0.06 + fi * (tw - 0.12) / 13.0, tz - th / 2.0 - 0.035),
                 (0.004, 0.012, 0.07), (0.92, 0.88, 0.78, 1.0))

def build_rug():
    # pulled back off the loose board (2026-11-04): centred it covered the cavity
    # and the envelope, which no frame ever showed
    # (pass 580) THE FLOOR IS A STATE. The rug lay pulled back, the third
    # board lifted and the envelope showing in all ten scenes that play in
    # this room; only ch4_maya_floor has them so, and that scene has them in
    # order: "The rug has been pulled back ... The third board looks no
    # different from the others" (n4-5), the kitchen knife "on the floor
    # beside her" (n14), "The board lifts" (n16).
    #   mb_base   the room on every other night and day: the rug lying over
    #             the boards, nothing to see
    #   mb_floor  ch4, both halves: the rug pulled back, the knife
    #   maya_bedroom_floor_open  ch4 from n16: the board out, the cavity,
    #             the envelope, the photograph
    make_cyl("Rug__mb_base", (0.0, 2.75, 0.012), 1.20, 0.005, COL_ACCENT)
    make_cyl("Rug__mb_floor", (0.0, 1.95, 0.012), 1.20, 0.005, COL_ACCENT)

def build_win():
    # anchored on the wall's room face, built toward the room (2026-09-23: the glass was inside the wall)
    make_window("Window_N", (0.0, ROOM_D - 0.10, 1.60), width=1.60, height=1.30, see_through=True)   # 2026-11-10 ("look at windows, if they are too small"): was 1.20 x 1.00, head 2.00

def build_ceiling_infra():
    # A 1991 bedroom: one dome fixture, no shop tubes (lamp is the
    # scene light — "She turns off the lamp.")
    make_cyl("Ceiling_Dome", (0.0, 2.5, CEIL - 0.080), 0.16, 0.16, (0.96, 0.90, 0.72, 1.0), segments=12)
    make_smoke_detector("Smoke", (0.9, ROOM_D/2.0, CEIL))
    make_hvac_vent("HVAC", (-ROOM_W/4.0, ROOM_D-0.5, CEIL), width=0.80, depth=0.40)


def build_dressing():
    """Teen-girl dressing: a vanity with a ROUND mirror + trinket bottles,
    warm string lights along the north wall, a bulletin board of photos &
    concert tickets, a bookshelf of paperbacks, a record player on a
    crate, a hamper, and a floor plant."""
    # (pass 804) a full-length bed: d 1.86 gave a 1.72 m mattress, a child's.
    # 2.04 gives the twin's 1.90; the head stays where it was against the N wall
    BED_D = 2.04
    bx, by = 0.0, ROOM_D - 1.15 + 0.93 - BED_D / 2.0
    # Nightstand + alarm clock beside the bed
    nsx = bx + 0.95
    make_chamfer_box("Nightstand", (nsx, by+0.7, 0.28), (0.40, 0.40, 0.56), COL_WOOD)
    make_box("Clock", (nsx, by+0.7, 0.62), (0.15, 0.10, 0.10), P.METAL_BLACK)
    make_lathe("Nightstand_Pull", (nsx, by+0.7-0.205, 0.40), [(0.0, 0.0), (0.012, 0.0), (0.014, 0.01), (0.008, 0.02), (0.0, 0.02)], (0.66, 0.60, 0.42, 1.0), segments=8)
    # Vanity dresser against the east wall: body, three drawers, ROUND mirror
    vx = ROOM_W/2.0 - 0.35   # against the E wall face (2026-09-23: 5 cm into it)
    make_chamfer_box("Vanity_Body", (vx, ROOM_D-1.2, 0.42), (0.50, 0.90, 0.84), COL_WOOD)
    for di in range(3):
        make_box(f"Vanity_Drawer_{di}", (vx-0.26, ROOM_D-1.2, 0.24+di*0.24), (0.02, 0.80, 0.18), (0.44, 0.32, 0.42, 1.0))
        make_lathe(f"Vanity_Pull_{di}", (vx-0.27, ROOM_D-1.2, 0.23+di*0.24), [(0.0, 0.0), (0.012, 0.0), (0.014, 0.01), (0.008, 0.02), (0.0, 0.02)], (0.66, 0.60, 0.42, 1.0), segments=8)
    # hung on the wall over the vanity (2026-09-23: it stood in the air
    # 12 cm over the top and 20 cm off the wall)
    make_cyl("Vanity_Mirror", (ROOM_W/2.0 - 0.145, ROOM_D-1.2, 1.34), 0.34, 0.03, (0.80, 0.86, 0.92, 0.6), axis='X', segments=16)
    make_cyl("Vanity_MirrorFrame", (ROOM_W/2.0 - 0.115, ROOM_D-1.2, 1.34), 0.38, 0.03, COL_ACCENT, axis='X', segments=16)
    # Perfume/trinket bottles on the vanity top
    for ti, tc in enumerate([(0.86, 0.62, 0.72, 1.0), (0.62, 0.78, 0.86, 1.0), (0.92, 0.82, 0.42, 1.0)]):
        make_lathe(f"Trinket_{ti}", (vx-0.1, ROOM_D-1.5+ti*0.2, 0.84),
                   [(0.02, 0.0), (0.03, 0.01), (0.032, 0.06 + 0.01 * ti), (0.018, 0.09 + 0.01 * ti), (0.012, 0.11 + 0.01 * ti), (0.016, 0.125 + 0.01 * ti), (0.0, 0.13 + 0.01 * ti)],
                   tc, segments=8)
    # Bulletin board (cork) with a scatter of photos + concert tickets, west wall
    bbx = -ROOM_W/2.0 + 0.12   # on the wall's face (2026-10-09: the corkboard and its pins stood inside the wall)
    make_box("Corkboard", (bbx, ROOM_D-1.0, 1.55), (0.04, 1.10, 0.80), (0.62, 0.46, 0.30, 1.0))
    for pi in range(6):
        col = (0.90, 0.88, 0.82, 1.0) if pi % 2 == 0 else P.SNACK_TINTS[pi % len(P.SNACK_TINTS)]
        oy = ROOM_D-1.4 + (pi % 3) * 0.34
        oz = 1.30 + (pi // 3) * 0.36
        make_box(f"Pin_{pi}", (bbx+0.03, oy, oz), (0.01, 0.24, 0.18), col)
    # Bookshelf of paperbacks against the north wall
    shx = ROOM_W/2.0 - 0.9
    # (2026-09-08: was one solid block with the books INSIDE it —
    # now a carcass: back, sides, top, three boards the books sit on)
    make_box("Bookshelf_Back", (shx, ROOM_D-0.08, 0.90), (0.90, 0.02, 1.80), COL_WOOD)
    for sx_ in (-1, 1):
        make_box(f"Bookshelf_Side_{sx_:+d}", (shx + sx_ * 0.44, ROOM_D-0.20, 0.90), (0.02, 0.26, 1.80), COL_WOOD)
    make_box("Bookshelf_Top", (shx, ROOM_D-0.20, 1.79), (0.90, 0.26, 0.02), COL_WOOD)
    for r_ in range(3):
        make_box(f"Bookshelf_Board_{r_}", (shx, ROOM_D-0.20, 0.26 + r_*0.52), (0.86, 0.24, 0.02), COL_WOOD)
    # (2026-11-08, the Deck: "the books are poking through the shelf") the
    # row started at shx-0.42 with 0.10 books, so the first book ran 4 cm
    # through the left side and the row stopped short of the right. Now the
    # seven fit the inner width (0.86) with a 1.5 cm gap, each standing ON
    # its board at its own height
    heights = (0.30, 0.26, 0.28, 0.24, 0.29, 0.27, 0.25)
    for r in range(3):
        board_top = 0.26 + 0.01 + r * 0.52
        for c in range(7):
            h = heights[(c + r * 3) % 7]
            make_box(f"Book_{r}_{c}", (shx - 0.345 + c * 0.115, ROOM_D-0.22, board_top + h / 2.0),
                     (0.10, 0.20, h), P.SNACK_TINTS[(r*7+c) % len(P.SNACK_TINTS)])
    # Record player on a milk crate, SE
    rcx, rcy = ROOM_W/2.0-0.4, 0.8
    make_chamfer_box("Crate", (rcx, rcy, 0.24), (0.44, 0.44, 0.48), (0.42, 0.52, 0.62, 1.0), chamfer=0.01)
    for si2 in range(3):
        make_box(f"Crate_Slot_{si2}", (rcx - 0.222, rcy, 0.12 + si2 * 0.12), (0.004, 0.36, 0.05), (0.30, 0.38, 0.46, 1.0))
    make_chamfer_box("RecordPlayer", (rcx, rcy, 0.52), (0.42, 0.42, 0.10), P.METAL_BLACK, chamfer=0.008)
    make_cyl("RecordPlatter", (rcx, rcy, 0.58), 0.16, 0.01, (0.14, 0.14, 0.16, 1.0), segments=16)
    make_cyl("Record", (rcx, rcy, 0.588), 0.15, 0.003, (0.08, 0.08, 0.09, 1.0), segments=20)
    make_cyl("Record_Label", (rcx, rcy, 0.5905), 0.05, 0.002, (0.86, 0.62, 0.72, 1.0), segments=12)
    make_lathe("Tonearm_Pivot", (rcx + 0.17, rcy - 0.16, 0.57), [(0.02, 0.0), (0.02, 0.03), (0.0, 0.03)], P.METAL_STEEL, segments=8)
    make_tube("Tonearm", [(rcx + 0.17, rcy - 0.16, 0.605), (rcx + 0.05, rcy + 0.02, 0.60)], 0.005, P.METAL_STEEL, segments=5)
    # Wicker hamper, corner
    # against the W wall's face (2026-09-25: 12 cm off it)
    make_lathe("Hamper", (-ROOM_W/2.0+0.39, 0.6, 0.0), [(0.21, 0.0), (0.23, 0.02), (0.27, 0.62), (0.28, 0.66), (0.26, 0.68), (0.0, 0.66)], (0.74, 0.62, 0.44, 1.0), segments=12)
    make_lathe("Hamper_Lid", (-ROOM_W/2.0+0.5, 0.6, 0.68), [(0.29, 0.0), (0.29, 0.02), (0.20, 0.045), (0.0, 0.05)], (0.68, 0.56, 0.40, 1.0), segments=12)
    # Floor plant, SE corner
    # (2026-12-20, fit: was x ROOM_W/2-0.5, the pot stood 24 cm inside the record-player crate; now west of the crate, fronds clear of it)
    make_floor_plant("Plant", (ROOM_W/2.0-1.0, 0.7, 0.0), palette={"leaf": (0.40, 0.60, 0.42, 1.0), "pot": (0.42, 0.72, 0.70, 1.0)})
    # Warm string / fairy lights along the north wall
    for i in range(8):
        make_cyl(f"Fairy_{i}", (-1.4+i*0.4, ROOM_D-0.08, 2.44), 0.028, 0.028, (1.0, 0.84, 0.6, 1.0), segments=6)
        if i < 7:
            make_tube(f"Fairy_String_{i}", [(-1.4+i*0.4, ROOM_D-0.12, 2.45), (-1.2+i*0.4, ROOM_D-0.12, 2.41), (-1.0+i*0.4, ROOM_D-0.12, 2.45)], 0.003, (0.30, 0.30, 0.28, 1.0), segments=4)

def build_hero_props():
    """2026-08-03 hero-prop pass. THE LOOSE THIRD FLOORBOARD —
    counted in from the N window, under the pulled-back rug — with
    the shallow cavity and the sealed manila envelope (the whole of
    vol6_ch4_maya_floor). Cavity at y=3.30 so it's clear of the bed;
    the rug re-centres over it."""
    pine = (0.78, 0.62, 0.38, 1.0)       # worn honey pine
    pine_dk = (0.66, 0.52, 0.30, 1.0)
    # Countable plank seams running E-W, 0.14 m apart, over the slab
    n = int(5.0 / 0.14)
    for i in range(n):
        py = 0.07 + i * 0.14
        make_box(f"Plank_Seam_{i}", (0.0, py, 0.004), (4.0, 0.012, 0.004), pine_dk)
    make_box("Plank_Field", (0.0, 2.5, 0.002), (4.0, 5.0, 0.003), pine)
    # The loose board, lifted a crack at one end
    # (pass 580) …and SEATED, before she lifts it: "The third board looks no
    # different from the others" — a plank like its neighbours, a hair proud
    make_box("Floorboard_Third__maya_bedroom_floor", (0.0, 3.30, 0.0052), (0.90, 0.128, 0.0015), pine)
    make_box("Loose_Board__maya_bedroom_floor_open", (0.0, 3.50, 0.020), (0.90, 0.13, 0.018), pine_dk)   # set aside beside its hole (2026-11-04: it lay over the envelope)
    # The cavity + the envelope
    # (2026-09-24: the cavity and the envelope were INSIDE the floor slab,
    # under the plank field — never visible. The dark of the gap and the
    # envelope now lie on the planks, under the lifted board.)
    make_box("Cavity_Void__maya_bedroom_floor_open", (0.0, 3.30, 0.004), (0.42, 0.125, 0.001), (0.10, 0.08, 0.06, 1.0))
    make_box("Manila_Envelope__maya_bedroom_floor_open", (0.0, 3.30, 0.0075), (0.26, 0.11, 0.006), (0.92, 0.86, 0.66, 1.0))   # paler than the pine (2026-11-04: it vanished into the planks)
    # Rug re-centred so it covers the board when smoothed back
    # (the build's Rug cyl stays; this ring marks the pulled-back lip)
    make_cyl("Rug_Fold__mb_floor", (0.0, 2.75, 0.018), 0.40, 0.012, (0.72, 0.42, 0.44, 1.0), segments=14)
    # the kitchen knife her grandmother produced without comment, on the
    # boards beside where she kneels (n14) — a plain paring knife
    make_rot_box("Kitchen_Knife_Blade__mb_floor", (0.52, 3.12, 0.0075), (0.115, 0.020, 0.002), (0.78, 0.80, 0.82, 1.0), yaw=0.5)
    make_rot_box("Kitchen_Knife_Handle__mb_floor", (0.436, 3.074, 0.011), (0.085, 0.022, 0.014), (0.20, 0.16, 0.13, 1.0), yaw=0.5)
    # The box fan by the window ("The fan is on.")
    make_chamfer_box("Box_Fan", (-1.30, 4.40, 0.24), (0.44, 0.16, 0.44), (0.80, 0.78, 0.74, 1.0))
    make_cyl("Box_Fan_Grille", (-1.30, 4.31, 0.24), 0.17, 0.02, (0.30, 0.30, 0.32, 1.0), axis='Y', segments=12)
    # The spiral notebook on the desk + the packing-order supplies
    # ON the desk, at its free front edge (2026-09-23: the notebook and
    # the four supply packs stayed where the desk stood before 09-07 —
    # off its W end, in the air); the packs in a stack at the E end
    # (pass 466) "a spiral notebook open ... her rapid, cramped hand": OPEN,
    # two ruled pages filled, the wire coil down the gutter, a pen across it —
    # it was a closed blue slab the size of the books beside it
    from _props.objects import make_notebook
    # (at 1.50, 1.32 it lay UNDER the stack of books on the desk's west end:
    # no frame ever showed it. On the clear front strip, between the books
    # and the laptop.)
    make_notebook("Spiral_Notebook", 1.70, 1.325, 0.760, w=0.15, l=0.21, state="open", cover=(0.30, 0.44, 0.62, 1.0))
    for k in range(9):
        make_box(f"Spiral_Coil_{k}", (1.70, 1.325 - 0.092 + k * 0.023, 0.774), (0.016, 0.008, 0.012), (0.62, 0.64, 0.66, 1.0))
    # (pass 596) THE SCHOOL SUPPLIES are one night's (vol6 ch23_sleep n98-106, the
    # night before senior year): "the small box of school supplies her grandmother
    # bought her ... the small specific binder she uses, the small pack of pens she
    # likes, the index cards she has been using since freshman year, and a single
    # small new notebook she has been saving for the first day. She lays the
    # supplies out on the desk in the order she will pack them in the morning."
    # They were four coloured blocks stacked on the open spiral notebook, in every
    # scene this room is in. Now: binder, pens, cards, notebook in a row along the
    # desk's front, the emptied box on the floor beside it — view
    # maya_bedroom_supplies, which strips the books and the open notebook they
    # would lie on.
    SUP = "__maya_bedroom_supplies"
    dz0 = 0.76
    make_chamfer_box("Supplies_Binder" + SUP, (1.46, 1.39, dz0 + 0.020), (0.27, 0.31, 0.040), (0.28, 0.34, 0.46, 1.0), chamfer=0.006)
    make_box("Supplies_Binder_Spine" + SUP, (1.329, 1.39, dz0 + 0.020), (0.008, 0.31, 0.042), (0.20, 0.25, 0.35, 1.0))
    make_box("Supplies_Binder_Label" + SUP, (1.47, 1.46, dz0 + 0.0405), (0.14, 0.05, 0.001), (0.94, 0.92, 0.86, 1.0))
    make_box("Supplies_Pens_Card" + SUP, (1.665, 1.31, dz0 + 0.003), (0.070, 0.165, 0.006), (0.94, 0.93, 0.90, 1.0))
    for pi_, pc in enumerate(((0.16, 0.22, 0.52, 1.0), (0.16, 0.22, 0.52, 1.0), (0.10, 0.10, 0.12, 1.0), (0.10, 0.10, 0.12, 1.0))):
        make_box(f"Supplies_Pen_{pi_}" + SUP, (1.644 + pi_ * 0.014, 1.31, dz0 + 0.0105), (0.009, 0.140, 0.009), pc)
    make_chamfer_box("Supplies_Index_Cards" + SUP, (1.785, 1.30, dz0 + 0.015), (0.080, 0.127, 0.030), (0.95, 0.94, 0.90, 1.0), chamfer=0.003)
    make_box("Supplies_Index_Cards_Band" + SUP, (1.785, 1.30, dz0 + 0.0155), (0.082, 0.006, 0.031), (0.70, 0.56, 0.36, 1.0))
    make_box("Supplies_New_Notebook" + SUP, (1.935, 1.325, dz0 + 0.007), (0.135, 0.185, 0.014), (0.22, 0.44, 0.38, 1.0))
    for k in range(8):
        make_box(f"Supplies_New_Notebook_Coil_{k}" + SUP, (1.866, 1.325 - 0.077 + k * 0.022, dz0 + 0.008), (0.008, 0.006, 0.018), (0.62, 0.64, 0.66, 1.0))
    from _props.objects import make_open_box
    make_open_box("Supplies_Box" + SUP, 1.08, 1.50, 0.0, w=0.26, d=0.20, h=0.14, fill=0.12)
    # Phone on the nightstand
    make_box("Phone", (0.95, ROOM_D - 0.45, 0.585), (0.08, 0.15, 0.012), (0.12, 0.12, 0.14, 1.0))


def build_hero_props_2026_09():
    """HERO PROPS FOR THE BLIND CUES (shot_marker_audit, 2026-09-01).

    Four distinct cues. The floorboard station exists (Loose_Board
    + Cavity_Void + Manila_Envelope + Rug_Fold — a new SYNONYMS
    entry floorboards -> board lets the tools see it). Built:

    - THE PHOTOGRAPH (the dock at dusk, 1978, the charcoal suit):
      a small print lying on the rug beside the pulled-back fold,
      where it came out of the envelope.
    - THE HANDS ("Her grandmother's hand on her hand", in the
      dark): the duvet-crease residue grammar, two creases where
      they sat.
    """
    make_box("Dock_Photograph__maya_bedroom_floor_open", (0.30, 3.15, 0.0165), (0.110, 0.160, 0.001),
             (0.82, 0.80, 0.74, 1.0))
    make_box("Photograph_Border__maya_bedroom_floor_open", (0.30, 3.15, 0.0175), (0.094, 0.144, 0.0005),
             (0.35, 0.33, 0.30, 1.0))
    # (2026-10-09: the creases where they sat moved to her GRANDMOTHER's
    # bed — "Maya goes in. She sits on the edge of the bed. Her
    # grandmother takes her hand." — Linda's room is built now)
    make_box("Hands_Blanket_Crease_A", (-0.06, -4.15, 0.596), (0.16, 0.05, 0.012),
             (0.48, 0.42, 0.54, 1.0))
    make_box("Hands_Blanket_Crease_B", (-0.03, -4.03, 0.595), (0.05, 0.13, 0.010),
             (0.46, 0.40, 0.52, 1.0))


def build_draft4_2026_09():
    """DRAFT 4 (2026-09-18, lore/_VISUAL_PROGRAM.md §3; 10 placements).
    Her door (the shell had an opening and no leaf), the room's first
    WEAR (door to bed to desk; the rug's worn centre; the forearm patch
    at the desk; a scuff where the headboard meets the wall; scuffs at
    the bed's foot; pin holes on the corkboard), D3 (the switch by the
    door, outlets, and cords from the desk lamp, the laptop, the record
    player, the fairy lights and the box fan), D5 (the backyard the
    north window looks at: lawn, board fence, a tree, a roofline).
    """
    from _props.detail import make_traffic_wear, make_floor_stain, make_scuff_band, make_light_switch, make_wall_outlet, make_cord_run, make_backyard_view
    floor_dk = (0.58, 0.49, 0.40, 1.0)
    # (pass 804) a full-length bed: d 1.86 gave a 1.72 m mattress, a child's.
    # 2.04 gives the twin's 1.90; the head stays where it was against the N wall
    BED_D = 2.04
    bx, by = 0.0, ROOM_D - 1.15 + 0.93 - BED_D / 2.0
    dx, dy = ROOM_W/2.0 - 0.54, 1.5
    # ── her door in the south opening, with knob and frame ──
    make_box("Bedroom_Door", (0.0, 0.06, 1.02), (0.90, 0.05, 2.04), (0.90, 0.88, 0.86, 1.0))
    make_lathe("Bedroom_Door_Knob_Rose", (0.34, 0.09, 1.00), [(0.03, 0.0), (0.03, 0.01), (0.0, 0.01)], (0.66, 0.60, 0.42, 1.0), segments=8)
    make_cyl("Bedroom_Door_Knob", (0.34, 0.115, 1.00), 0.028, 0.04, (0.66, 0.60, 0.42, 1.0), axis='Y', segments=8)
    for sgn in (-1, 1):
        make_box(f"Bedroom_Door_Frame_{'W' if sgn < 0 else 'E'}", (0.49 * sgn, 0.06, 1.06), (0.07, 0.09, 2.12), (0.78, 0.74, 0.80, 1.0))
    for si, (sx_, sz_, sc_) in enumerate(((0.10, 1.30, (0.36, 0.72, 0.70, 1.0)), (0.22, 1.42, (0.86, 0.62, 0.72, 1.0)), (-0.15, 1.36, (0.92, 0.82, 0.42, 1.0)))):
        make_box(f"Sticker_{si}", (sx_, 0.087, sz_), (0.06, 0.002, 0.06), sc_)
    # ── WEAR ──
    make_traffic_wear("Wear_Path_Entry_A", [(0.0, 0.5), (-0.2, 1.6), (-0.4, 2.6), (-0.3, 3.0)], width=0.42, tint=floor_dk)
    make_traffic_wear("Wear_Path_B", [(-0.2, 2.6), (0.6, 2.0), (1.1, 1.6)], width=0.34, tint=floor_dk)
    make_floor_stain("Wear_Centre", (0.0, ROOM_D/2.0 - 0.2), radius=0.50, tint=(0.32, 0.64, 0.62, 1.0), segments=12)
    make_box("Wear_Forearm", (dx + 0.05, dy - 0.22, 0.762), (0.36, 0.09, 0.004), (0.62, 0.48, 0.58, 1.0))
    make_scuff_band("Wear_Wall_Rub", (bx, ROOM_D), 1.30, axis='X', height=0.10, band_z=0.95, tint=(0.66, 0.60, 0.78, 1.0))
    make_scuff_band("Wear_Kick_Foot", (bx, by - 0.93), 1.10, axis='X', height=0.05, band_z=0.06, tint=(0.44, 0.34, 0.42, 1.0))
    for hi, (hy, hz) in enumerate(((ROOM_D-1.25, 1.75), (ROOM_D-0.75, 1.30), (ROOM_D-1.0, 1.85))):
        make_cyl(f"Wear_PinHole_{hi}", (-ROOM_W/2.0 + 0.085 + 0.0186, hy, hz), 0.004, 0.006, (0.40, 0.28, 0.18, 1.0), axis='X', segments=4)
    # ── D3 ──
    make_light_switch("Switch_Door", (1.15, 0.0), axis='X', face_sign=1, z=1.20, aged=True)   # on the wall east of the door gap (2026-09-22: it hung in the doorway)
    make_wall_outlet("Outlet_E_1", (ROOM_W/2.0, 1.20), axis='Y', face_sign=-1, z=0.30, aged=True)
    make_cord_run("Cord_1", (dx-0.30, dy+0.20, 0.76), (ROOM_W/2.0 - 0.13, 1.20, 0.30), sag=0.06)
    make_cord_run("Cord_2", (dx+0.16, dy+0.18, 0.76), (ROOM_W/2.0 - 0.13, 1.20, 0.30), sag=0.04)
    make_wall_outlet("Outlet_S_1", (ROOM_W/2.0 - 0.6, 0.0), axis='X', face_sign=1, z=0.30, aged=True)
    make_cord_run("Cord_3", (ROOM_W/2.0-0.4, 0.8 + 0.21, 0.50), (ROOM_W/2.0 - 0.6, 0.13, 0.30), sag=0.04)
    make_wall_outlet("Outlet_N_1", (-1.62, ROOM_D), axis='X', face_sign=-1, z=0.30, aged=True)
    make_cord_run("Cord_4", (-1.42, ROOM_D - 0.08, 2.04), (-1.62, ROOM_D - 0.12, 0.30), sag=0.0)
    make_cord_run("Cord_5", (-1.30, 4.32, 0.06), (-1.62, ROOM_D - 0.12, 0.30), sag=0.02)
    # ── D5 · the backyard through the north window ──
    make_backyard_view("Yard", ROOM_D, span=6.0, tree=(-2.4, 3.2))



def build_door_infill_mayas_door_2026_09():
    """Bedroom_Door was narrower than its wall opening (the user, 2026-09-24:
    "doorways ... misaligned"): close the gap to the door and its frame."""
    make_wall("Wall_Fill_Bedroom_Door_W", (-0.762, 0.000, 0), length=0.475, height=2.000, axis='X', palette=PAL_WALL, baseboard_face_sign=+1)
    make_wall("Wall_Fill_Bedroom_Door_E", (0.762, 0.000, 0), length=0.475, height=2.000, axis='X', palette=PAL_WALL, baseboard_face_sign=+1)

def build_upstairs_2026_10():
    """DRAFT 5 (2026-10-09) · THE HALL AND HER GRANDMOTHER'S ROOM. vol6 ch2
    stages half its night across the hall: "She gets up. She crosses the
    hall. She opens her grandmother's bedroom door, quietly, just an
    inch." — [shot:closeup grandmother] "Her grandmother is awake in the
    dark." — [shot:insert hands] — "Why is there a radio in your room on
    1776 kHz." Those cues had nowhere to cut to. Now, S of Maya's door:
      - the upstairs hall (runner, the hall light, her grandfather's
        black-and-white photographs — "Your grandfather was a
        photographer" — and the stair rail going down at the E end);
      - Linda's room through its door, standing open: the made bed she
        sits on the edge of, the SHORTWAVE on the nightstand with its
        dial lit, the reading lamp and glasses, the dresser with his old
        camera and a framed print, the armchair by the W window over the
        dark yard."""
    wall = (0.80, 0.76, 0.66, 1.0)              # the rest of the house is not lavender
    pal = {"wall": wall, "baseboard": (0.46, 0.38, 0.30, 1.0)}
    wood = (0.40, 0.30, 0.22, 1.0)
    HY0, HY1 = -1.30, -0.10                     # hall faces (S, N)
    GY0, GY1 = -5.50, -1.50                     # Linda's room faces
    XW_, XE_ = -ROOM_W / 2.0 + 0.10, ROOM_W / 2.0 - 0.10
    # floors, walls, ceiling
    make_box("Hall_Floor", (-0.475, (HY0 + HY1) / 2.0 - 0.05, -0.01), (1.35 - XW_, HY1 - HY0 + 0.1, 0.02), (0.52, 0.40, 0.28, 1.0))
    make_box("Linda_Floor", (0.0, (GY0 + GY1) / 2.0, -0.01), (ROOM_W, GY1 - GY0 + 0.2, 0.02), (0.50, 0.40, 0.30, 1.0))
    make_ceiling("Upstairs_Ceil", (0.0, (GY0 + HY1) / 2.0 - 0.1, CEIL), size_x=ROOM_W + 0.4, size_y=HY1 - GY0 + 0.2,
                 with_grid=False, with_stains=False, palette={"tile": (0.90, 0.88, 0.82, 1.0)})
    for nm, x, bb in (("Hall_Wall_W", -ROOM_W / 2.0, +1), ("Hall_Wall_E", ROOM_W / 2.0, -1)):
        make_wall(nm, (x, (HY0 + HY1) / 2.0, 0), length=HY1 - HY0, height=CEIL, axis='Y', palette=pal, baseboard_face_sign=bb)
    gdoor = (0.70, 1.025, 0.85, 2.05)
    make_wall_with_openings("Linda_Wall_N", (0.0, HY0 - 0.10, 0), length=ROOM_W + 0.2, height=CEIL, axis='X',
                            palette=pal, baseboard_face_sign=-1, openings=[gdoor])
    win = (-3.40, 1.50, 1.00, 1.10)
    make_wall_with_openings("Linda_Wall_W", (-ROOM_W / 2.0, (GY0 + GY1) / 2.0, 0), length=GY1 - GY0, height=CEIL, axis='Y',
                            palette=pal, baseboard_face_sign=+1, openings=[win])
    make_wall("Linda_Wall_E", (ROOM_W / 2.0, (GY0 + GY1) / 2.0, 0), length=GY1 - GY0, height=CEIL, axis='Y', palette=pal, baseboard_face_sign=-1)
    make_wall("Linda_Wall_S", (0.0, GY0 - 0.10, 0), length=ROOM_W + 0.2, height=CEIL, axis='X', palette=pal, baseboard_face_sign=+1)
    # her door, standing open into her room (she is on the porch / awake)
    hx_, hy_ = gdoor[0] - gdoor[2] / 2.0 + 0.01, GY1 - 0.02
    a = math.radians(-72.0)
    make_rot_box("Linda_Door_Leaf", (hx_ + 0.40 * math.cos(a), hy_ + 0.40 * math.sin(a), 1.015), (0.80, 0.04, 2.02), (0.86, 0.84, 0.78, 1.0), yaw=a)
    for face, yy in (("Hall", HY0 + 0.01), ("Room", GY1 - 0.01)):
        for nm, x in (("A", gdoor[0] - gdoor[2] / 2.0 - 0.035), ("B", gdoor[0] + gdoor[2] / 2.0 + 0.035)):
            make_box(f"Linda_Door_Casing_{face}_{nm}", (x, yy, 1.06), (0.07, 0.02, 2.12), wood)
        make_box(f"Linda_Door_Casing_{face}_Head", (gdoor[0], yy, 2.085), (gdoor[2] + 0.14, 0.02, 0.07), wood)
    # ── the hall: runner, light, his photographs, the stair going down E ──
    make_box("Hall_Runner", (-0.6, (HY0 + HY1) / 2.0, 0.006), (2.6, 0.56, 0.008), (0.46, 0.22, 0.20, 1.0))
    make_cyl("Hall_Light", (-0.4, (HY0 + HY1) / 2.0, CEIL - 0.03), 0.14, 0.05, (0.94, 0.90, 0.78, 1.0), segments=12)
    for k, x in enumerate((-1.95, -1.35, -0.75)):
        make_box(f"Hall_Photo_{k}_Frame", (x, HY0 + 0.015, 1.55 + (0.06 if k % 2 else 0.0)), (0.34, 0.03, 0.40), (0.12, 0.12, 0.12, 1.0))
        make_box(f"Hall_Photo_{k}_Print", (x, HY0 + 0.032, 1.55 + (0.06 if k % 2 else 0.0)), (0.26, 0.004, 0.30), ((0.62, 0.62, 0.60, 1.0), (0.40, 0.40, 0.40, 1.0), (0.52, 0.52, 0.50, 1.0))[k])
    sx0 = 1.35
    # the stair going down E: solid steps on the well's floor (the riser
    # faces dark), the well's floor 1.2 m down
    sy0, sy1 = HY0 + 0.05, -0.25
    make_box("Stairwell_Floor", ((sx0 + XE_) / 2.0, (sy0 + sy1) / 2.0, -1.22), (XE_ - sx0, sy1 - sy0, 0.04), (0.18, 0.15, 0.12, 1.0))
    for k in range(4):
        top = -0.19 * (k + 1)
        make_box(f"Stair_Step_{k}", (sx0 + 0.13 + 0.25 * k, (sy0 + sy1) / 2.0, (top - 1.20) / 2.0), (0.25, sy1 - sy0, top + 1.20), (0.30, 0.24, 0.18, 1.0))
        make_box(f"Stair_Tread_{k}", (sx0 + 0.13 + 0.25 * k, (sy0 + sy1) / 2.0, top + 0.015), (0.26, sy1 - sy0, 0.03), wood)
    for k, y in enumerate((HY0 + 0.06, HY1 - 0.06)):
        make_box(f"Stair_Newel_{k}", (sx0, y, 0.55), (0.09, 0.09, 1.10), wood)
    make_box("Stair_Handrail", (sx0, (HY0 + HY1) / 2.0, 0.92), (0.06, HY1 - HY0 - 0.12, 0.05), wood)
    for k in range(8):
        make_box(f"Stair_Baluster_{k}", (sx0, HY0 + 0.20 + k * 0.115, 0.46), (0.03, 0.03, 0.87), (0.90, 0.88, 0.82, 1.0))
    # ── Linda's room ──
    make_bed("Linda_Bed", -0.60, -4.45, head="-Y", w=1.40, d=2.0, style="frame", frame_col=wood,
             blanket_col=(0.56, 0.50, 0.62, 1.0), pillows=2, made=True)
    # the nightstand with THE SHORTWAVE, its dial lit on 1776
    nx, ny = 0.45, GY0 + 0.21
    make_box("Linda_Nightstand", (nx, ny, 0.30), (0.46, 0.40, 0.60), wood)
    make_box("Linda_Nightstand_Drawer", (nx, ny + 0.205, 0.48), (0.38, 0.012, 0.14), (0.34, 0.26, 0.18, 1.0))
    make_box("Shortwave_Radio", (nx - 0.02, ny - 0.02, 0.71), (0.38, 0.18, 0.22), (0.24, 0.22, 0.20, 1.0))
    make_cyl("Shortwave_Dial", (nx + 0.06, ny + 0.072, 0.72), 0.055, 0.01, (1.0, 0.70, 0.30, 1.0), axis='Y', segments=14)
    make_box("Shortwave_Dial_Needle", (nx + 0.075, ny + 0.078, 0.72), (0.004, 0.003, 0.08), (0.80, 0.16, 0.12, 1.0))
    make_box("Shortwave_Grille", (nx - 0.11, ny + 0.071, 0.71), (0.13, 0.004, 0.16), (0.14, 0.12, 0.10, 1.0))
    make_cyl("Shortwave_Knob", (nx + 0.14, ny + 0.075, 0.66), 0.018, 0.02, (0.70, 0.66, 0.56, 1.0), axis='Y', segments=8)
    make_tube("Shortwave_Antenna", [(nx + 0.14, ny - 0.07, 0.82), (nx + 0.30, ny - 0.10, 1.38)], 0.005, (0.72, 0.72, 0.70, 1.0), segments=4)
    make_box("Reading_Glasses", (nx + 0.12, ny + 0.12, 0.605), (0.12, 0.04, 0.01), (0.20, 0.18, 0.16, 1.0))
    wx_ = -1.80
    make_box("Linda_Nightstand_W", (wx_, ny, 0.30), (0.46, 0.40, 0.60), wood)
    make_lamp("Linda_Lamp", wx_, ny - 0.04, base_z=0.60, h=0.48, shade_col=(0.90, 0.84, 0.70, 1.0))
    make_cyl("Linda_Water_Glass", (wx_ + 0.14, ny + 0.10, 0.65), 0.03, 0.10, (0.80, 0.84, 0.86, 0.6), segments=8)
    # the dresser on the E wall: his old camera, a framed print, a dish
    dx_, dy_ = XE_ - 0.24, -3.10
    make_box("Linda_Dresser", (dx_, dy_, 0.48), (0.46, 1.10, 0.96), wood)
    for k in range(3):
        make_box(f"Linda_Dresser_Drawer_{k}", (dx_ - 0.235, dy_, 0.22 + k * 0.28), (0.01, 1.0, 0.22), (0.34, 0.26, 0.18, 1.0))
    make_box("Old_Camera_Body", (dx_, dy_ - 0.25, 1.05), (0.10, 0.12, 0.18), (0.14, 0.13, 0.12, 1.0))
    make_cyl("Old_Camera_Lens", (dx_ - 0.07, dy_ - 0.25, 1.06), 0.035, 0.05, (0.10, 0.10, 0.10, 1.0), axis='X', segments=10)
    make_box("Framed_Print", (dx_ + 0.05, dy_ + 0.15, 1.10), (0.03, 0.26, 0.30), (0.12, 0.12, 0.12, 1.0))
    make_box("Framed_Print_Image", (dx_ + 0.033, dy_ + 0.15, 1.10), (0.004, 0.20, 0.24), (0.58, 0.58, 0.56, 1.0))
    make_lathe("Linda_Dish", (dx_, dy_ + 0.42, 0.96), [(0.0, 0.0), (0.05, 0.0), (0.08, 0.03), (0.07, 0.035), (0.0, 0.008)], (0.70, 0.66, 0.58, 1.0), segments=12)
    # the armchair by the W window, the cardigan over its arm
    ax_, ay_ = XW_ + 0.45, -2.30
    make_box("Linda_Armchair_Base", (ax_, ay_, 0.18), (0.74, 0.74, 0.36), (0.52, 0.44, 0.38, 1.0))
    make_box("Linda_Armchair_Cushion", (ax_ + 0.06, ay_, 0.41), (0.56, 0.50, 0.10), (0.58, 0.50, 0.44, 1.0))
    make_box("Linda_Armchair_Back", (ax_ - 0.29, ay_, 0.66), (0.16, 0.74, 0.60), (0.52, 0.44, 0.38, 1.0))
    for nm, oy in (("S", -0.31), ("N", 0.31)):
        make_box(f"Linda_Armchair_Arm_{nm}", (ax_ + 0.06, ay_ + oy, 0.46), (0.60, 0.12, 0.20), (0.52, 0.44, 0.38, 1.0))
    make_box("Linda_Cardigan", (ax_ + 0.06, ay_ + 0.31, 0.575), (0.40, 0.16, 0.03), (0.70, 0.62, 0.66, 1.0))
    # the W window: frame, glass, curtain; the dark yard and the fence past it
    wy, wz, ww, wh = win
    for nm, c, sz in (("Head", (-ROOM_W / 2.0, wy, wz + wh / 2.0 - 0.035), (0.10, ww, 0.07)),
                      ("Sill", (-ROOM_W / 2.0, wy, wz - wh / 2.0 + 0.035), (0.10, ww, 0.07)),
                      ("JambA", (-ROOM_W / 2.0, wy - ww / 2.0 + 0.035, wz), (0.10, 0.07, wh - 0.14)),
                      ("JambB", (-ROOM_W / 2.0, wy + ww / 2.0 - 0.035, wz), (0.10, 0.07, wh - 0.14))):
        make_box(f"Linda_Window_Frame_{nm}", c, sz, (0.86, 0.84, 0.78, 1.0))
    make_box("Linda_Window_Glass", (-ROOM_W / 2.0, wy, wz), (0.01, ww - 0.14, wh - 0.14), (0.40, 0.46, 0.56, 0.5))
    make_box("Linda_Window_Curtain", (XW_ + 0.06, wy - ww / 2.0 - 0.10, wz + 0.10), (0.05, 0.30, 1.40), (0.78, 0.74, 0.66, 1.0))
    make_box("Linda_Window_Rod", (XW_ + 0.06, wy, wz + wh / 2.0 + 0.10), (0.03, ww + 0.50, 0.02), (0.60, 0.56, 0.48, 1.0))
    for k, y in enumerate((wy - ww / 2.0 - 0.24, wy + ww / 2.0 + 0.24)):
        make_box(f"Linda_Window_Rod_Bracket_{k}", (XW_ + 0.03, y, wz + wh / 2.0 + 0.10), (0.06, 0.02, 0.02), (0.60, 0.56, 0.48, 1.0))
    make_box("Out_Yard_W", (-ROOM_W / 2.0 - 5.0, -3.4, -3.0), (10.0, 12.0, 0.05), (0.16, 0.20, 0.14, 1.0))
    make_box("Out_Fence_W", (-ROOM_W / 2.0 - 7.0, -3.4, -2.1), (0.08, 12.0, 1.8), (0.36, 0.30, 0.24, 1.0))
    make_blob("Out_Yard_Tree", (-ROOM_W / 2.0 - 4.5, -5.5, 1.6), 1.8, (0.12, 0.18, 0.14, 1.0), noise=0.22, seed=17, squash=0.9)
    make_cyl("Out_Yard_Tree_Trunk", (-ROOM_W / 2.0 - 4.5, -5.5, -1.2), 0.16, 3.6, (0.20, 0.16, 0.12, 1.0), segments=8)
    make_box("Linda_Rug", (-0.6, -2.80, 0.004), (2.0, 1.2, 0.008), (0.56, 0.42, 0.40, 1.0))
    make_cyl("Linda_Ceiling_Light", (0.0, -3.5, CEIL - 0.03), 0.16, 0.05, (0.94, 0.90, 0.78, 1.0), segments=12)


def main():
    clear_scene()
    build_shell()
    build_bed()
    build_desk_lamp()
    build_posters()
    build_rug()
    build_win()
    build_ceiling_infra()
    build_dressing()
    build_hero_props()
    build_hero_props_2026_09()
    build_draft4_2026_09()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/maya_bedroom.glb"))
    build_door_infill_mayas_door_2026_09()
    build_upstairs_2026_10()
    print(f"\n[build_maya_bedroom] exporting to {out}")
    export_glb(out)

if __name__ == "__main__":
    main()
