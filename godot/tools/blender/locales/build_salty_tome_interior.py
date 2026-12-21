"""salty_tome_interior — vol5-7 locale. THE SALTY TOME, a cramped
second-hand bookshop: floor-to-ceiling shelves packed spine-out, a
double-sided center gondola, a sales counter with an antique register
and stacked books, a reading nook (wing armchair + floor lamp + side
table on a rug), a rolling library ladder, a globe on a stand, a card
catalog, a hanging shop sign, and a front window. Warm tungsten light.

Rebuilt 2026-07-13 from the bare auto-generated template (which
shipped only two floor bins + a register counter + filing cabinets —
a stockroom mislabelled as a bookshop).
"""
import os, sys, math
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import palette as P
from _props.geometry import clear_scene, make_box, make_cyl, make_tube, make_lathe, make_rot_box, make_chamfer_box, export_glb
from _props.structure import make_floor, make_wall, make_ceiling, make_crown_molding, make_window, make_wall_with_openings
from _props.store_fixtures import make_counter, make_register
from _props.decor import make_wall_clock, make_floor_plant, make_faded_poster, make_calendar
from _props.safety import make_smoke_detector, make_hvac_vent
from _props.signage import make_hanging_banner
from _props.detail import (make_traffic_wear, make_floor_stain, make_scuff_band,
                           make_wall_tint_band, make_threshold, make_wall_outlet,
                           make_light_switch, make_cord_run)

ROOM_W = 8.0; ROOM_D = 6.0; CEIL = 2.8
# (pass 479) THE SHOP RUNS 12 m DEEP: the front wall stood at y 0, an 8 x 6 m
# office of a shop. It stands at FRONT_Y now (the user: "Build BIG"); the
# back half (y 0..6) keeps everything it had, the front half is new floor.
FRONT_Y = -6.0
SHOP_D = ROOM_D - FRONT_Y
SHOP_CY = (ROOM_D + FRONT_Y) / 2.0
PAL_WALL = {"wall": (0.80, 0.72, 0.58, 1.0), "baseboard": (0.42, 0.32, 0.22, 1.0)}
COL_FLOOR = (0.52, 0.40, 0.28, 1.0); COL_SEAM = (0.32, 0.22, 0.14, 1.0)
COL_WOOD = (0.42, 0.30, 0.20, 1.0); COL_WOOD_DK = (0.30, 0.20, 0.12, 1.0)
COL_LEATHER = (0.46, 0.28, 0.20, 1.0); COL_BRASS = (0.78, 0.62, 0.30, 1.0)
COL_GLASS = (0.78, 0.84, 0.86, 0.45); COL_LAMP = (0.98, 0.82, 0.52, 1.0)
COL_TEAL = (0.16, 0.34, 0.34, 1.0); COL_RUG = (0.52, 0.24, 0.20, 1.0)
COL_RUG_BORDER = (0.34, 0.16, 0.14, 1.0); COL_BLACK = (0.14, 0.12, 0.12, 1.0)

BOOK_SPINES = [(0.42, 0.16, 0.14, 1.0), (0.20, 0.30, 0.22, 1.0), (0.16, 0.22, 0.38, 1.0),
               (0.62, 0.50, 0.28, 1.0), (0.58, 0.44, 0.16, 1.0), (0.36, 0.20, 0.28, 1.0),
               (0.28, 0.34, 0.36, 1.0), (0.48, 0.34, 0.18, 1.0)]
BOOK_W = [0.05, 0.07, 0.045, 0.06, 0.055, 0.08, 0.05, 0.065]
BOOK_HF = [0.86, 0.78, 0.92, 0.72, 0.88, 0.80, 0.90, 0.76]


def make_bookshelf(prefix, anchor, *, run_len=4.0, height=2.2, depth=0.32,
                   shelves=5, axis='X', front_sign=-1, wood=COL_WOOD):
    """Wall bookcase packed spine-out. axis='X' runs E-W (books face
    ±Y per front_sign); axis='Y' runs N-S (books face ±X). anchor is
    the unit center at floor level (cx, cy, 0.0)."""
    cx, cy, bz = anchor
    shelf_gap = (height - 0.18) / shelves
    if axis == 'X':
        for sgn in (-1, +1):
            make_box(f"{prefix}_Post_{sgn:+d}", (cx + sgn*run_len/2.0, cy, bz+height/2.0),
                     (0.06, depth, height), wood)
        make_box(f"{prefix}_Top", (cx, cy, bz+height), (run_len, depth, 0.06), wood)
        make_box(f"{prefix}_Back", (cx, cy - front_sign*depth/2.0, bz+height/2.0),
                 (run_len, 0.02, height), wood)
        for sh in range(shelves):
            sz = bz + 0.10 + sh*shelf_gap
            make_box(f"{prefix}_Shelf_{sh}", (cx, cy, sz), (run_len-0.08, depth, 0.03), wood)
            n = int((run_len - 0.16) / 0.072)
            x = cx - run_len/2.0 + 0.10
            for bi in range(n):
                w = BOOK_W[(sh+bi) % len(BOOK_W)]
                if x + w > cx + run_len/2.0 - 0.10:
                    break
                bh = shelf_gap * BOOK_HF[(sh*2+bi) % len(BOOK_HF)]
                col = BOOK_SPINES[(sh*3+bi) % len(BOOK_SPINES)]
                make_box(f"{prefix}_Book_{sh}_{bi}",   # ON the shelf top, sz + 0.015 (2026-09-23: 1.5 cm over every shelf)
                         (x + w/2.0, cy + front_sign*(depth*0.12), sz + 0.015 + bh/2.0),
                         (w, depth*0.72, bh), col)
                x += w + 0.006
    else:  # axis == 'Y'
        for sgn in (-1, +1):
            make_box(f"{prefix}_Post_{sgn:+d}", (cx, cy + sgn*run_len/2.0, bz+height/2.0),
                     (depth, 0.06, height), wood)
        make_box(f"{prefix}_Top", (cx, cy, bz+height), (depth, run_len, 0.06), wood)
        make_box(f"{prefix}_Back", (cx - front_sign*depth/2.0, cy, bz+height/2.0),
                 (0.02, run_len, height), wood)
        for sh in range(shelves):
            sz = bz + 0.10 + sh*shelf_gap
            make_box(f"{prefix}_Shelf_{sh}", (cx, cy, sz), (depth, run_len-0.08, 0.03), wood)
            n = int((run_len - 0.16) / 0.072)
            y = cy - run_len/2.0 + 0.10
            for bi in range(n):
                w = BOOK_W[(sh+bi) % len(BOOK_W)]
                if y + w > cy + run_len/2.0 - 0.10:
                    break
                bh = shelf_gap * BOOK_HF[(sh*2+bi) % len(BOOK_HF)]
                col = BOOK_SPINES[(sh*3+bi) % len(BOOK_SPINES)]
                make_box(f"{prefix}_Book_{sh}_{bi}",
                         (cx + front_sign*(depth*0.12), y + w/2.0, sz + 0.015 + bh/2.0),
                         (depth*0.72, w, bh), col)
                y += w + 0.006


def build_shell():
    make_floor("Floor", (0.0, SHOP_CY, 0.0), size_x=ROOM_W+0.4, size_y=SHOP_D+0.4,
               palette={"vinyl": COL_FLOOR, "seam": COL_SEAM}, style="plank")
    for nm, x, bb in [("Wall_W", -ROOM_W/2.0, +1), ("Wall_E", +ROOM_W/2.0, -1)]:
        make_wall(nm, (x, SHOP_CY, 0), length=SHOP_D+0.4, height=CEIL, axis='Y',
                  palette=PAL_WALL, baseboard_face_sign=bb)
    # N wall split for the doorway into the back annex (x 2.4..3.4).
    make_wall("Wall_N_W", (-0.9, ROOM_D, 0), length=6.6, height=CEIL, axis='X',
              palette=PAL_WALL, baseboard_face_sign=-1)
    make_wall("Wall_N_E", (3.8, ROOM_D, 0), length=0.8, height=CEIL, axis='X',
              palette=PAL_WALL, baseboard_face_sign=-1)
    make_box("Wall_N_AboveDoor", (2.9, ROOM_D, CEIL-0.30), (1.0, 0.20, 0.60), PAL_WALL["wall"])
    # the shop front: a display window either side of the door ("Petra was at
    # the bookstore window, putting a book on the display"), low sills
    make_wall_with_openings("Wall_S_W", (-2.5, FRONT_Y, 0), length=3.0, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1, openings=[(-2.5, 1.45, 2.40, 1.70)])   # cut 2026-10-07: its window was a pane on a solid wall
    make_wall_with_openings("Wall_S_E", (+2.5, FRONT_Y, 0), length=3.0, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1, openings=[(2.5, 1.45, 2.40, 1.70)])
    make_box("Wall_S_AboveDoor", (0.0, FRONT_Y, CEIL-0.30), (2.0, 0.20, 0.60), PAL_WALL["wall"])
    # THE BELL OVER THE DOOR (2026-10-26 — "she looked at the bell over the
    # door for a long count"; "the bell rang at eleven-fifty-eight"): a brass
    # shop bell on a spring arm off the header's inside face
    # (the bell over the door is build_hero_props' Door_Bell; this one was its twin)
    make_ceiling("Ceil", (0.0, SHOP_CY, CEIL), size_x=ROOM_W+0.4, size_y=SHOP_D+0.4)
    for nm, ax, length, wx, wy in [("Crown_W", 'Y', SHOP_D, -ROOM_W/2.0+0.10, SHOP_CY),
                                    ("Crown_E", 'Y', SHOP_D, +ROOM_W/2.0-0.10, SHOP_CY),
                                    ("Crown_N", 'X', ROOM_W, 0.0, ROOM_D-0.10)]:
        make_crown_molding(nm, wall_x=wx, wall_y=wy, length=length, axis=ax,
                           ceil_z=CEIL, palette={"wood": COL_WOOD_DK})


def build_bookshelves():
    # N wall (E-W run, books face S)
    make_bookshelf("Shelf_N", (-0.6, ROOM_D-0.22, 0.0), run_len=5.6, height=2.4,
                   axis='X', front_sign=-1)
    # W wall (N-S run, books face E)
    make_bookshelf("Shelf_W", (-ROOM_W/2.0+0.22, 3.4, 0.0), run_len=3.6, height=2.4,
                   axis='Y', front_sign=+1)
    # E wall, north portion (N-S run, books face W) — S portion left for counter
    make_bookshelf("Shelf_E", (+ROOM_W/2.0-0.22, 4.6, 0.0), run_len=2.2, height=2.4,
                   axis='Y', front_sign=-1)
    # Double-sided center gondola (two back-to-back E-W units)
    make_bookshelf("Gondola_S", (-0.4, 2.95, 0.0), run_len=3.4, height=1.7,
                   axis='X', front_sign=-1)
    make_bookshelf("Gondola_N", (-0.4, 3.25, 0.0), run_len=3.4, height=1.7,
                   axis='X', front_sign=+1)


def build_rolling_ladder():
    # Rolling library ladder leaning on the N shelf
    lx, ly = -2.4, ROOM_D - 0.55
    for sgn in (-1, +1):
        make_box(f"Ladder_Rail_{sgn:+d}", (lx + sgn*0.16, ly, 1.25), (0.05, 0.05, 2.50), COL_WOOD_DK)
    for ri in range(6):
        make_cyl(f"Ladder_Rung_{ri}", (lx, ly, 0.30 + ri*0.42), 0.022, 0.32, COL_WOOD_DK, axis='X', segments=6)
    make_box("Ladder_TopHook", (lx, ly + 0.16, 2.45), (0.40, 0.30, 0.05), COL_BRASS)
    for sgn in (-1, +1):
        make_cyl(f"Ladder_Wheel_{sgn:+d}", (lx + sgn*0.16, ly - 0.08, 0.10), 0.06, 0.04,
                 COL_BLACK, axis='X', segments=10)


def build_sales_counter():
    cx, cy = +ROOM_W/2.0 - 1.4, 2.6
    top_z = make_counter("Counter", (cx, cy, 0.0), length=2.60, depth=0.70, height=0.95,
                         palette={"formica": COL_WOOD, "top": COL_WOOD_DK, "kick": COL_WOOD_DK})
    make_register("Register", (cx, cy + 0.70, top_z),
                  palette={"body": COL_BRASS, "keys": COL_WOOD_DK, "screen": (0.30, 0.22, 0.14, 1.0)})
    # Stacked books to be shelved + a service bell + a banker's lamp
    for si in range(4):
        make_box(f"CounterStack_{si}", (cx - 0.05, cy - 0.60, top_z + 0.03 + si*0.055),
                 (0.34, 0.24, 0.05), BOOK_SPINES[si % len(BOOK_SPINES)])
    # (pass 589) ONE bell, and bell-shaped. This was a 10 cm brass drum
    # (CounterBell); a later pass added a second, 6 cm drum (Brass_Bell) up the
    # counter for the line that names it ("the small brass bell on the counter",
    # vol7 ch8_aria n57) — two bells, and the second sat behind whatever stood
    # in front of it. Now the one turned hand bell, here; the aria views strip
    # it and lay Bell_Brass_Upended in its place.
    make_lathe("Brass_Bell", (cx - 0.10, cy - 1.00, top_z),
               [(0.0, 0.0), (0.036, 0.0), (0.035, 0.008), (0.029, 0.034), (0.017, 0.050), (0.007, 0.056),
                (0.007, 0.074), (0.011, 0.084), (0.011, 0.094), (0.0, 0.098)], COL_BRASS, segments=14)
    # Green banker's lamp
    make_cyl("DeskLamp_Base", (cx + 0.05, cy + 1.05, top_z + 0.03), 0.06, 0.04, COL_BRASS, segments=10)
    make_cyl("DeskLamp_Stem", (cx + 0.05, cy + 1.05, top_z + 0.14), 0.012, 0.20, COL_BRASS)
    make_box("DeskLamp_Shade", (cx + 0.05, cy + 1.05, top_z + 0.26), (0.26, 0.12, 0.06), COL_TEAL)
    make_box("DeskLamp_Glow", (cx + 0.05, cy + 1.05, top_z + 0.22), (0.22, 0.10, 0.02), COL_LAMP)


def build_reading_nook():
    nx, ny = -ROOM_W/2.0 + 1.1, 1.3
    # Rug
    make_box("Rug", (nx, ny, 0.006), (2.0, 2.0, 0.006), COL_RUG)
    make_box("Rug_Border", (nx, ny, 0.007), (1.7, 1.7, 0.004), COL_RUG_BORDER)
    # Wing armchair (facing E, into the room)
    ax, ay = nx - 0.1, ny
    make_box("Chair_Seat", (ax, ay, 0.40), (0.62, 0.60, 0.14), COL_LEATHER)
    make_box("Chair_Cushion", (ax, ay, 0.50), (0.54, 0.52, 0.10), COL_LEATHER)
    make_box("Chair_Back", (ax - 0.28, ay, 0.72), (0.12, 0.60, 0.62), COL_LEATHER)
    for sgn in (-1, +1):
        make_box(f"Chair_Arm_{sgn:+d}", (ax - 0.02, ay + sgn*0.32, 0.54), (0.44, 0.12, 0.22), COL_LEATHER)
        make_box(f"Chair_Wing_{sgn:+d}", (ax - 0.24, ay + sgn*0.30, 0.80), (0.14, 0.10, 0.30), COL_LEATHER)
    for lx, ly in [(-0.24, -0.24), (0.24, -0.24), (-0.24, 0.24), (0.24, 0.24)]:
        make_box(f"Chair_Leg_{lx:+.0f}_{ly:+.0f}", (ax + lx, ay + ly, 0.16), (0.06, 0.06, 0.32), COL_WOOD_DK)
    # Floor lamp beside the chair
    fx, fy = nx + 0.7, ny + 0.6
    make_cyl("FloorLamp_Base", (fx, fy, 0.03), 0.16, 0.05, COL_WOOD_DK, segments=12)
    make_cyl("FloorLamp_Pole", (fx, fy, 0.85), 0.02, 1.60, COL_BRASS)
    make_cyl("FloorLamp_Shade", (fx, fy, 1.66), 0.20, 0.24, (0.86, 0.74, 0.52, 1.0), segments=12)
    make_cyl("FloorLamp_Bulb", (fx, fy, 1.60), 0.06, 0.06, COL_LAMP, segments=8)
    # Side table with a book + a teacup
    tx, ty = nx + 0.5, ny - 0.5
    make_cyl("SideTable_Top", (tx, ty, 0.52), 0.26, 0.04, COL_WOOD, segments=14)
    make_cyl("SideTable_Post", (tx, ty, 0.27), 0.03, 0.50, COL_WOOD_DK)
    for sgn in (-1, +1):
        make_box(f"SideTable_Foot_{sgn:+d}", (tx + sgn*0.16, ty, 0.03), (0.30, 0.05, 0.04), COL_WOOD_DK)
    make_box("SideTable_Book", (tx, ty, 0.57), (0.20, 0.15, 0.04), BOOK_SPINES[2])
    make_cyl("SideTable_Cup", (tx + 0.10, ty + 0.08, 0.58), 0.04, 0.06, (0.90, 0.88, 0.82, 1.0), segments=10)


def build_globe_and_catalog():
    # Globe on a wooden tripod stand
    gx, gy = +0.8, 1.2
    for ai in range(3):
        ang = ai * (2.0*math.pi/3.0)
        make_box(f"Globe_Leg_{ai}", (gx + math.cos(ang)*0.16, gy + math.sin(ang)*0.16, 0.35),
                 (0.04, 0.04, 0.70), COL_WOOD_DK)
    make_cyl("Globe_Cradle", (gx, gy, 0.715), 0.18, 0.03, COL_WOOD_DK, segments=12)   # legs to globe (2026-09-23: the globe floated between its legs)
    make_cyl("Globe_Ring", (gx, gy, 0.86), 0.20, 0.02, COL_BRASS, axis='X', segments=16)
    for zi, r in enumerate([0.09, 0.13, 0.15, 0.15, 0.13, 0.09]):
        make_cyl(f"Globe_Sphere_{zi}", (gx, gy, 0.74 + zi*0.058), r, 0.058,
                 (0.36, 0.48, 0.56, 1.0), segments=14)
    # Card catalog cabinet near the counter
    cx, cy = +2.2, 1.1
    make_box("Catalog_Body", (cx, cy, 0.55), (0.90, 0.50, 1.10), COL_WOOD)
    make_box("Catalog_Top", (cx, cy, 1.12), (0.96, 0.56, 0.04), COL_WOOD_DK)
    for r in range(5):
        for c in range(3):
            dz = 0.20 + r*0.18
            dx = cx - 0.28 + c*0.28
            make_box(f"Catalog_Drawer_{r}_{c}", (dx, cy - 0.24, dz), (0.24, 0.02, 0.14), COL_WOOD_DK)
            make_box(f"Catalog_Label_{r}_{c}", (dx, cy - 0.252, dz + 0.02), (0.12, 0.005, 0.04), P.PAPER)
            make_cyl(f"Catalog_Pull_{r}_{c}", (dx, cy - 0.26, dz - 0.03), 0.012, 0.02, COL_BRASS, axis='Y', segments=6)


def build_ceiling_and_sign():
    for pi, px in enumerate([-2.4, 0.0, +2.4]):
        make_cyl(f"Pendant_Cord_{pi}", (px, 3.0, CEIL-0.25), 0.01, 0.50, COL_BLACK)   # to the ceiling (2026-09-22: 5 cm short)
        make_cyl(f"Pendant_Shade_{pi}", (px, 3.0, CEIL-0.57), 0.14, 0.14, COL_BRASS, segments=12)
        make_cyl(f"Pendant_Bulb_{pi}", (px, 3.0, CEIL-0.67), 0.05, 0.06, COL_LAMP, segments=8)
    make_smoke_detector("Smoke", (0.0, ROOM_D/2.0, CEIL))
    make_hvac_vent("Vent", (+2.0, 4.8, CEIL), width=1.00, depth=0.50, slats=5)
    # Hanging "THE SALTY TOME" shop sign near the entrance
    make_hanging_banner("SaltyTomeSign", (0.0, FRONT_Y + 1.4, CEIL), width=1.90, height=0.40,
                        bg_color=COL_TEAL, text_color=COL_BRASS)


def build_decor():
    make_wall_clock("Clock", (3.900, 1.2, 2.10), frozen_hour=5, frozen_min=10, facing='-X')
    make_calendar("Calendar", (-ROOM_W/2.0+0.1025, 5.4, 2.05))
    make_faded_poster("Poster", (+ROOM_W/2.0-0.05 - 0.0535, 5.6, 1.70), into_room=-1)
    make_floor_plant("Plant", (+ROOM_W/2.0-0.45, -0.75, 0.0),
                     palette={"leaf": (0.36, 0.46, 0.32, 1.0)})
    # Front window on the S-W wall segment
    # anchored on the wall's room face, built toward the room (2026-09-23: the glass was inside the wall)
    make_window("Window_Front", (-2.5, FRONT_Y + 0.10, 1.45), width=2.4, height=1.70, room_dir=+1, see_through=True)
    make_window("Window_Front_E", (2.5, FRONT_Y + 0.10, 1.45), width=2.4, height=1.70, room_dir=+1, see_through=True)


def build_back_annex_2026_08():
    """2026-08-03 tail pass — the back of the store the vol7 scenes
    live in: the KITCHENETTE (Petra's kettle, the clay mug from
    Margit's, four mugs, the table by the kitchenette window, the
    radiator, the cat asleep on its chair), Petra's BACK OFFICE
    behind its closed door (desk + phone + couch + coat hook), the
    BACK DOOR Lena unlocks from the alley — and the alley itself:
    dumpster, and the MURAL WALL with the painted face (ch14)."""
    AN_Y0, AN_Y1 = ROOM_D, 9.0
    # Annex floor + side walls + far (alley-side) wall with window
    # + back door.
    make_floor("Annex_Floor", (0.0, (AN_Y0+AN_Y1)/2.0, 0.0), size_x=ROOM_W+0.4, size_y=AN_Y1-AN_Y0,
               palette={"vinyl": (0.56, 0.46, 0.34, 1.0), "seam": COL_SEAM})
    for nm, x, bb in [("Annex_Wall_W", -ROOM_W/2.0, +1), ("Annex_Wall_E", +ROOM_W/2.0, -1)]:
        make_wall(nm, (x, (AN_Y0+AN_Y1)/2.0, 0), length=AN_Y1-AN_Y0, height=CEIL, axis='Y',
                  palette=PAL_WALL, baseboard_face_sign=bb)
    # Alley-side wall: back door at x=-3.3, kitchenette window at x=-1.6.
    make_wall("Annex_Wall_N_Wd", (-2.45, AN_Y1, 0), length=0.7, height=CEIL, axis='X',
              palette=PAL_WALL, baseboard_face_sign=-1)
    make_wall("Annex_Wall_N_Mid", (0.35, AN_Y1, 0), length=2.5, height=CEIL, axis='X',
              palette=PAL_WALL, baseboard_face_sign=-1)
    make_wall("Annex_Wall_N_E", (2.9, AN_Y1, 0), length=2.6, height=CEIL, axis='X',
              palette=PAL_WALL, baseboard_face_sign=-1)
    make_box("Annex_AboveBackDoor", (-3.3, AN_Y1, CEIL-0.30), (1.0, 0.20, 0.60), PAL_WALL["wall"])
    make_window("Annex_Window", (-1.6, AN_Y1-0.10, 1.55), width=1.10, height=1.15)
    make_box("Annex_AboveKWin", (-1.6, AN_Y1, CEIL-0.25), (1.2, 0.20, 0.50), PAL_WALL["wall"])
    make_ceiling("Annex_Ceil", (0.0, (AN_Y0+AN_Y1)/2.0, CEIL), size_x=ROOM_W+0.4, size_y=AN_Y1-AN_Y0)
    # The BACK DOOR (Lena's morning key) — mostly closed leaf.
    make_box("Back_Door", (-3.3, AN_Y1-0.06, 1.05), (0.95, 0.06, 2.10), (0.36, 0.28, 0.20, 1.0))
    make_cyl("Back_Door_Knob", (-3.0, AN_Y1-0.12, 1.02), 0.03, 0.04, COL_BRASS, segments=8)
    # Office partition at x=0.9: Petra behind the closed door.
    make_wall("Office_Part", (0.9, (AN_Y0+AN_Y1)/2.0, 0), length=AN_Y1-AN_Y0, height=CEIL, axis='Y',
              palette=PAL_WALL, baseboard_face_sign=-1)
    make_box("Office_Door", (0.84, AN_Y0+0.85, 1.05), (0.06, 0.90, 2.10), (0.42, 0.32, 0.22, 1.0))
    make_cyl("Office_Door_Knob", (0.78, AN_Y0+0.55, 1.02), 0.03, 0.04, COL_BRASS, segments=8)
    make_box("Office_Coat_Hook", (0.96, AN_Y0+1.9, 1.70), (0.05, 0.04, 0.05), COL_BRASS)
    make_box("Office_Coat", (1.00, AN_Y0+1.9, 1.25), (0.06, 0.38, 0.90), (0.30, 0.32, 0.38, 1.0))
    # Office: desk + phone + the couch.
    make_box("Office_Desk_Top", (2.7, 8.35, 0.74), (1.60, 0.70, 0.04), COL_WOOD)
    for oi, oxo in enumerate([-0.72, 0.72]):
        make_box(f"Office_Desk_Side_{oi}", (2.7+oxo, 8.35, 0.37), (0.06, 0.66, 0.72), COL_WOOD)
    make_box("Office_Phone_Base", (2.35, 8.30, 0.78), (0.20, 0.14, 0.07), COL_BLACK)
    make_box("Office_Phone_Handset", (2.35, 8.30, 0.85), (0.22, 0.06, 0.04), COL_BLACK)
    for pi2 in range(3):
        make_box(f"Office_Papers_{pi2}", (3.0-pi2*0.05, 8.32, 0.765+pi2*0.008), (0.22, 0.28, 0.008),
                 (0.90, 0.88, 0.82, 1.0))
    # the office couch — the kit sofa (2026-10-21, "still in the too boxy
    # phase"; it was three boxes): three seats, track arms, turned feet
    from _props.furniture import make_sofa
    make_sofa("Office_Couch", 2.9, 6.87, back="+Y", w=1.74, d=0.74, seats=3,
              color=(0.40, 0.30, 0.26, 1.0), cushion_col=(0.46, 0.35, 0.30, 1.0), arm="track",
              seat_h=0.44, back_h=0.86)
    # KITCHENETTE along the annex W + N walls.
    # out of the door's swing (2026-09-24, the user: doorways obstructed)
    make_box("Kitchenette_Counter", (-3.55, 6.960, 0.45), (0.60, 1.8, 0.90), COL_WOOD)
    make_box("Kitchenette_Counter_Top", (-3.55, 6.960, 0.92), (0.66, 1.9, 0.05), (0.72, 0.68, 0.60, 1.0))
    make_box("Kitch_Sink", (-3.55, 6.560, 0.9315), (0.40, 0.34, 0.03), (0.60, 0.62, 0.64, 1.0))   # (pass 386) 1.5 mm proud of the counter top
    make_cyl("Kitch_Faucet", (-3.72, 6.560, 1.05), 0.015, 0.20, (0.62, 0.64, 0.66, 1.0), segments=6)
    # Petra's KETTLE on a two-ring hob.
    make_box("Kitch_Hob", (-3.55, 7.410, 0.95), (0.44, 0.36, 0.04), COL_BLACK)
    make_cyl("Kettle_Body", (-3.55, 7.85, 1.06), 0.11, 0.16, (0.74, 0.76, 0.78, 1.0), segments=12)
    make_cyl("Kettle_Lid", (-3.55, 7.85, 1.16), 0.05, 0.04, (0.66, 0.68, 0.70, 1.0), segments=10)
    make_box("Kettle_Handle", (-3.55, 7.85, 1.19), (0.16, 0.03, 0.03), COL_BLACK)   # on the lid (2026-09-23: 2.5 cm over it)
    # Four mugs set out + the small clay mug from Margit's (2009).
    for mi in range(4):
        make_cyl(f"Mug_{mi}", (-3.40+0.14*(mi%2), 6.55+0.16*(mi//2), 0.99), 0.04, 0.09,
                 [(0.80, 0.78, 0.72, 1.0), (0.46, 0.56, 0.58, 1.0),
                  (0.62, 0.48, 0.36, 1.0), (0.70, 0.70, 0.66, 1.0)][mi], segments=8)
    make_cyl("Clay_Mug_Margits", (-3.62, 6.70, 1.00), 0.045, 0.10, (0.58, 0.38, 0.26, 1.0), segments=8)
    # The table by the kitchenette window + three chairs (Lena and
    # Cale sit, Kai stands by the door).
    make_box("Kitch_Table_Top", (-1.6, 7.660, 0.74), (0.95, 0.85, 0.04), COL_WOOD)
    for li3, (lxo, lyo) in enumerate([(-0.40, -0.35), (0.40, -0.35), (-0.40, 0.35), (0.40, 0.35)]):
        make_box(f"Kitch_Table_Leg_{li3}", (-1.6+lxo, 8.1+lyo - 0.440, 0.36), (0.05, 0.05, 0.72), COL_WOOD_DK)
    for ci3, (cxo, cyo, bxo) in enumerate([(-0.75, 0.0, -0.20), (0.75, 0.0, 0.20), (0.0, -0.75, 0.0)]):
        make_box(f"Kitch_Chair_{ci3}_Seat", (-1.6+cxo, 8.1+cyo - 0.440, 0.45), (0.42, 0.42, 0.05), COL_WOOD)
        # legs (2026-09-08)
        for lx_ in (-1, 1):
            for ly_ in (-1, 1):
                make_box(f"Kitch_Chair_{ci3}_Leg_{lx_:+d}_{ly_:+d}",
                         (-1.6+cxo + lx_ * 0.17, 8.1+cyo + ly_ * 0.17 - 0.440, 0.22),
                         (0.035, 0.035, 0.44), COL_WOOD)
        if ci3 < 2:
            make_box(f"Kitch_Chair_{ci3}_Back", (-1.6+cxo+bxo, 8.1+cyo - 0.440, 0.75), (0.05, 0.42, 0.55), COL_WOOD)
        else:
            make_box(f"Kitch_Chair_{ci3}_Back", (-1.6+cxo, 8.1+cyo-0.20 - 0.440, 0.75), (0.42, 0.05, 0.55), COL_WOOD)
    # Radiator under the kitchenette window.
    for ri2 in range(6):
        make_box(f"Radiator_Fin_{ri2}", (-2.05+ri2*0.18, AN_Y1-0.22, 0.31), (0.10, 0.16, 0.62),   # to the floor (2026-09-22: 12 cm up)
                 (0.72, 0.70, 0.66, 1.0))
    make_box("Radiator_Top", (-1.6, AN_Y1-0.22, 0.64), (1.10, 0.18, 0.04), (0.66, 0.64, 0.60, 1.0))
    # The CAT — Petra's old cat, asleep in a loaf on its own chair.
    make_box("Cat_Chair_Seat", (-0.5, 6.7, 0.42), (0.44, 0.44, 0.05), COL_WOOD)
    for lx_ in (-1, 1):   # legs (2026-09-22: the seat hung at 0.39)
        for ly_ in (-1, 1):
            make_box(f"Cat_Chair_Leg_{lx_:+d}_{ly_:+d}", (-0.5 + lx_ * 0.18, 6.7 + ly_ * 0.18, 0.20), (0.03, 0.03, 0.40), COL_WOOD)
    make_box("Cat_Chair_Back", (-0.28, 6.7, 0.72), (0.05, 0.44, 0.52), COL_WOOD)
    make_box("Cat_Cushion", (-0.5, 6.7, 0.47), (0.38, 0.38, 0.06), (0.52, 0.30, 0.26, 1.0))
    # (pass 457) a CAT (creatures.make_cat, loafed on the cushion) — she was
    # two grey boxes with box ears: "the cat ... was on her wool pillow on the
    # chair beside the radiator" (ch14_petra n6)
    from _props.creatures import make_cat
    make_cat("Cat_Loaf", -0.5, 6.7, 0.50, heading='-X', pose='loaf', scale=1.05)


def build_office_2026_10():
    """THE BACK OFFICE as a room to shoot (pass 67, 2026-10-11): x 0.9..4.0,
    y 6..9 behind the partition. "Petra was in the back office with the door
    closed" (ch8 Monday, the phone in mediation register); "The bookstore has
    a couch in the back office. Take it." / "Petra came in behind her with a
    wool blanket" (ch14). Draft 1: the desk lamp and the flush ceiling
    fixture (their practicals in the .tscn), the wool blanket folded on the
    couch's arm, the two-drawer filing cabinet, the rug, the pinboard, the
    wastebasket, the desk chair. Draft 2 targets: Petra's reading glasses on
    the papers; the ledger; a framed photo of the shop in 2009; the
    mediation-register phone as a cordless on its base; a transom over the
    door so the shop's light reaches in."""
    # the desk lamp on the desk's east end, the flush fixture over the room's middle
    make_lathe("Office_Desk_Lamp_Base", (3.30, 8.45, 0.76), [(0.09, 0.0), (0.09, 0.015), (0.04, 0.03), (0.02, 0.06)], COL_BRASS, segments=10)
    make_cyl("Office_Desk_Lamp_Stem", (3.30, 8.45, 0.96), 0.012, 0.34, COL_BRASS, segments=6)
    make_lathe("Office_Desk_Lamp_Shade", (3.30, 8.45, 1.10), [(0.03, 0.0), (0.11, 0.0), (0.14, 0.16), (0.0, 0.16)], (0.26, 0.40, 0.34, 1.0), segments=12)
    make_cyl("Office_Ceiling_Light", (2.45, 7.5, CEIL - 0.05), 0.17, 0.10, (0.94, 0.92, 0.86, 1.0), segments=14)
    # Petra's wool blanket folded on the couch's west arm
    # (2026-12-21, fit: it sat at z 0.34..0.49, 12 cm down inside the arm (top
    # 0.64) and the seat; now ON the arm, folded narrow to the arm's 0.16 m top
    # (0.40->0.20 wide, fold 0.36->0.18), z 0.40->0.69 and 0.475->0.765)
    make_box("Office_Blanket", (2.11, 6.85, 0.69), (0.20, 0.56, 0.12), (0.36, 0.30, 0.34, 1.0))
    make_box("Office_Blanket_Fold", (2.11, 6.85, 0.765), (0.18, 0.50, 0.03), (0.40, 0.33, 0.37, 1.0))
    # (pass 641) vol7 ch14_petra n94-95: "She lay down. Petra came in behind her with
    # a wool blanket and put it over her ... Lena lay on the couch. She closed her eyes."
    # The office view (that chapter's only) has the blanket spread the couch's length
    # over a body lying on the seat; it strips the folded one (Office_Blanket).
    from _props.geometry import make_soft_box as _msb, make_blob
    _W = "__salty_tome_office"
    _wool, _wool_dk = (0.36, 0.30, 0.34, 1.0), (0.31, 0.26, 0.30, 1.0)
    # (2026-12-21, fit: centred between the arms (x 2.95->2.90; it was 7 cm into
    # the +1 arm) and 0.50->0.44 deep, front edge kept, off the back cushions)
    _msb("Couch_Wool_Blanket" + _W, (2.90, 6.69, 0.56), (1.46, 0.44, 0.16), _wool, round=0.55, puff=0.3)
    # (2026-12-21) the drop falls against the cushions' front and over the
    # frame (z 0.20..0.54): it hung 2.5 cm in front of the couch with its hem
    # in the air once the blanket moved off the +1 arm (furniture_float)
    _msb("Couch_Wool_Blanket_Drop" + _W, (2.90, 6.50, 0.37), (1.40, 0.03, 0.34), _wool_dk, round=0.4)
    make_blob("Couch_Wool_Blanket_Shoulder" + _W, (3.38, 6.74, 0.62), 0.17, _wool, noise=0.05, seed=31, squash=0.62)
    make_blob("Couch_Wool_Blanket_Hip" + _W, (2.80, 6.72, 0.61), 0.18, _wool, noise=0.05, seed=37, squash=0.58)
    # the filing cabinet in the NE corner, the wastebasket, the rug, the desk chair
    make_box("Office_File_Cabinet", (3.72, 8.70, 0.36), (0.42, 0.56, 0.72), (0.44, 0.46, 0.44, 1.0))
    for di in range(2):
        make_box(f"Office_File_Drawer_{di}", (3.72, 8.405, 0.20 + di * 0.34), (0.38, 0.012, 0.30), (0.50, 0.52, 0.50, 1.0))
        make_box(f"Office_File_Pull_{di}", (3.72, 8.39, 0.30 + di * 0.34), (0.10, 0.02, 0.02), COL_BRASS)
    make_cyl("Office_Wastebasket", (1.25, 8.40, 0.15), 0.13, 0.30, (0.30, 0.32, 0.30, 1.0), segments=10)
    make_box("Office_Rug", (2.45, 7.55, 0.006), (1.80, 1.20, 0.012), (0.34, 0.30, 0.26, 1.0))
    make_box("Office_Chair_Seat", (2.7, 7.75, 0.45), (0.44, 0.44, 0.05), COL_WOOD)
    make_box("Office_Chair_Back", (2.7, 7.53, 0.75), (0.44, 0.05, 0.55), COL_WOOD)
    for lx_ in (-1, 1):
        for ly_ in (-1, 1):
            make_box(f"Office_Chair_Leg_{lx_:+d}_{ly_:+d}", (2.7 + lx_ * 0.18, 7.75 + ly_ * 0.18, 0.22), (0.035, 0.035, 0.44), COL_WOOD)
    # the pinboard over the desk: invoices, the calendar, a postcard
    make_box("Office_Pinboard", (2.7, 8.88, 1.55), (1.20, 0.03, 0.80), (0.60, 0.46, 0.30, 1.0))
    for pi_, (px, pz, pw, ph, col) in enumerate(((2.30, 1.65, 0.20, 0.26, (0.92, 0.90, 0.84, 1.0)), (2.62, 1.50, 0.22, 0.30, (0.90, 0.88, 0.80, 1.0)),
                                                 (2.98, 1.68, 0.24, 0.18, (0.60, 0.70, 0.76, 1.0)), (3.12, 1.42, 0.18, 0.24, (0.92, 0.90, 0.84, 1.0)))):
        make_box(f"Office_Pin_{pi_}", (px, 8.86, pz), (pw, 0.004, ph), col)


def build_alley_2026_08():
    """The alley behind the store: asphalt, the dumpster Petra reads
    beside, and the MURAL WALL with the three-foot painted face
    (vol7_ch14_figure)."""
    AL_Y0, AL_Y1 = 9.0, 12.0
    make_box("Alley_Asphalt", (0.0, (AL_Y0+AL_Y1)/2.0, -0.02), (ROOM_W+3.0, AL_Y1-AL_Y0, 0.04),
             (0.30, 0.30, 0.32, 1.0))
    # The mural wall — the facing building's brick flank.
    make_box("Mural_Wall", (0.0, AL_Y1, 1.60), (ROOM_W+3.0, 0.24, 3.60), (0.46, 0.30, 0.24, 1.0))
    # The FACE: ~0.9m across at head height, hair falling to waist
    # height (stacked paint planes proud of the brick).
    fx = -0.8
    for zi2, (r, col) in enumerate([(0.18, (0.78, 0.62, 0.50, 1.0)), (0.32, (0.80, 0.64, 0.52, 1.0)),
                                    (0.42, (0.82, 0.66, 0.54, 1.0)), (0.45, (0.82, 0.66, 0.54, 1.0)),
                                    (0.42, (0.80, 0.64, 0.52, 1.0)), (0.30, (0.78, 0.62, 0.50, 1.0))]):
        make_box(f"Face_Tone_{zi2}", (fx, AL_Y1-0.13, 2.30-zi2*0.18), (r*2.0, 0.02, 0.18), col)
    for ei3, exo in enumerate([-0.18, 0.18]):
        make_box(f"Face_Eye_{ei3}", (fx+exo, AL_Y1-0.145, 2.12), (0.10, 0.015, 0.05),
                 (0.20, 0.22, 0.26, 1.0))
    make_box("Face_Mouth", (fx, AL_Y1-0.145, 1.72), (0.16, 0.015, 0.035), (0.52, 0.30, 0.28, 1.0))
    # Hair: dark sheets from crown to waist height either side.
    for hi, (hxo, hw, hz, hh) in enumerate([(-0.55, 0.35, 1.65, 1.70), (0.55, 0.35, 1.65, 1.70),
                                            (0.0, 1.15, 2.48, 0.30)]):
        make_box(f"Face_Hair_{hi}", (fx+hxo, AL_Y1-0.14, hz), (hw, 0.02, hh), (0.16, 0.14, 0.16, 1.0))
    # The dumpster ("by my reading at the dumpster").
    make_box("Dumpster_Body", (2.4, 10.2, 0.65), (1.90, 1.00, 1.10), (0.20, 0.34, 0.28, 1.0))
    make_box("Dumpster_Lid", (2.4, 10.45, 1.24), (1.92, 0.55, 0.06), (0.16, 0.28, 0.23, 1.0))
    make_box("Dumpster_Lid_Open", (2.4, 9.85, 1.45), (1.92, 0.06, 0.55), (0.16, 0.28, 0.23, 1.0))
    for wi2, wxo in enumerate([-0.75, 0.75]):
        make_cyl(f"Dumpster_Wheel_{wi2}", (2.4+wxo, 10.2, 0.08), 0.07, 0.05, COL_BLACK,
                 axis='X', segments=8)
    # A milk crate reading-perch and a downspout for texture.
    from _props.objects import make_milk_crate
    make_milk_crate("Alley_Crate", 1.1, 10.6, 0.0, s=0.35, h=0.32, color=(0.62, 0.20, 0.16, 1.0))   # (pass 456) a crate, not a cube
    make_cyl("Downspout", (-3.9, 9.15, 1.40), 0.05, 2.80, (0.44, 0.44, 0.46, 1.0), segments=8)


def build_detail_pass_2026_08():
    """D2 surface breakup + a first D3 taste (set-detail playbook).
    Forty-one years of Petra: the shop's wear is deep and settled —
    the aisle path is nearly a groove, the kitchenette has poured
    ten thousand kettles, the alley is honest about the dumpster.
    D4 (use states) next."""
    wear = (0.46, 0.35, 0.24, 1.0)
    # The aisle groove: door -> counter -> the N doorway -> annex.
    make_traffic_wear("Wear_Aisle", [(0.0, FRONT_Y + 0.6), (0.0, 2.6), (2.0, 2.6)],
                      width=0.75, tint=wear)
    make_traffic_wear("Wear_ToBack", [(2.9, 3.4), (2.9, 6.6)],
                      width=0.65, tint=wear)
    # Kitchenette path: back door -> kettle -> the window table; and
    # the cat chair's patch (he is walked around, never moved).
    make_traffic_wear("Wear_Kitch", [(-3.3, 8.4), (-3.3, 7.4), (-1.9, 7.4)],
                      width=0.6, tint=(0.50, 0.41, 0.30, 1.0))
    make_floor_stain("Stain_Kettle", (-3.5, 7.85, ), radius=0.22,
                     tint=(0.48, 0.39, 0.28, 1.0))
    make_floor_stain("Stain_CatChair", (-0.5, 6.7), radius=0.40,
                     tint=(0.50, 0.42, 0.32, 1.0))
    # Reading-nook rug shadow (the rug has not moved since 2015).
    make_floor_stain("Stain_NookEdge", (-2.6, 1.3), radius=0.30, tint=wear)
    # Kick scuffs: sales counter + the back door's boot line.
    # the counter runs N-S (x 2.25..2.95, y 1.3..3.9); its customer face is the
    # WEST kick (2026-09-23: the band ran E-W 19 cm through the counter front)
    make_scuff_band("Scuff_Counter", (2.224, 2.6), length=2.5, axis='Y',
                    band_z=0.08, tint=(0.28, 0.20, 0.13, 1.0))
    make_scuff_band("Scuff_BackDoor", (-3.3, 8.90), length=0.9, axis='X',
                    band_z=0.09, tint=(0.26, 0.20, 0.14, 1.0))
    # Ceiling gather over the tall shelf walls.
    make_wall_tint_band("Band_W", (-ROOM_W/2.0+0.105, SHOP_CY, 0.0), length=SHOP_D - 0.6,
                        axis='Y', band_z=CEIL-0.16, tint=(0.72, 0.64, 0.50, 1.0))
    make_wall_tint_band("Band_E", (ROOM_W/2.0-0.105, SHOP_CY, 0.0), length=SHOP_D - 0.6,
                        axis='Y', band_z=CEIL-0.16, tint=(0.72, 0.64, 0.50, 1.0))
    # Thresholds at every door the scenes use.
    make_threshold("Threshold_Front", (0.0, FRONT_Y + 0.10), width=1.9, axis='X',
                   tint=(0.46, 0.32, 0.20, 1.0))
    make_threshold("Threshold_Annex", (2.9, ROOM_D), width=1.0, axis='X',
                   tint=(0.46, 0.32, 0.20, 1.0))
    make_threshold("Threshold_Back", (-3.3, 9.0), width=0.95, axis='X',
                   tint=(0.46, 0.32, 0.20, 1.0))
    # First infrastructure: switch by the door, the kitchenette
    # outlet the kettle cord actually reaches.
    make_light_switch("Switch_Front", (1.15, FRONT_Y), axis='X', face_sign=1, aged=True)
    make_wall_outlet("Outlet_Kitch", (-4.0, 7.6), axis='Y', face_sign=1, aged=True)
    make_cord_run("Cord_Kettle", (-3.55, 7.85, 0.98), (-3.89, 7.6, 0.30))
    # ── Alley truth ──
    make_floor_stain("Alley_Dumpster_Juice", (2.4, 9.65), radius=0.5,
                     tint=(0.22, 0.22, 0.22, 1.0))
    make_floor_stain("Alley_Puddle", (-1.2, 10.6), radius=0.45,
                     tint=(0.26, 0.27, 0.30, 1.0))
    # Downspout streak on the store's back wall + grime base band
    # along the mural wall.
    make_box("Alley_Downspout_Streak", (-3.9, 9.06, 1.30), (0.22, 0.02, 2.5),
             (0.36, 0.36, 0.36, 1.0))
    make_box("Alley_MuralWall_Grime", (0.0, 11.86, 0.25), (10.8, 0.02, 0.5),
             (0.34, 0.24, 0.20, 1.0))


def build_use_states_2026_08():
    """D3 remainder + D4 use states (set-detail playbook). The store
    mid-morning: Petra ON the phone behind her door, the four mugs
    actually poured, the hold shelf doing its slow work. Also lands
    the three commercial-report props draft 1 missed: the SLOW
    TERMINAL, the HOLD SHELF, the open LEDGER. D5/D6 next."""
    # ── Counter: the ledger open beside the register, the slow
    # terminal (a CRT that takes its time), the hold shelf below
    # with three tagged books waiting for their people ──
    # The counter runs N-S: x 2.2..3.0, y 1.25..3.95, top face 1.01,
    # the clerk to the east. (2026-09-22: this pass dressed an E-W
    # counter that isn't there — ledger, terminal and hold shelf all
    # hung beside the real one, on air.)
    cx, cy = ROOM_W/2.0 - 1.4, 2.6
    top = 1.01
    make_box("Ledger_Open_L", (cx - 0.18, cy - 0.15, top + 0.0075), (0.18, 0.26, 0.015), (0.90, 0.88, 0.80, 1.0))
    make_box("Ledger_Open_R", (cx + 0.01, cy - 0.15, top + 0.0075), (0.18, 0.26, 0.015), (0.90, 0.88, 0.80, 1.0))
    make_box("Ledger_Spine", (cx - 0.085, cy - 0.15, top + 0.014), (0.02, 0.26, 0.012), (0.36, 0.24, 0.16, 1.0))
    make_box("SlowTerminal_Body", (cx, cy + 0.25, top + 0.17), (0.40, 0.36, 0.34), (0.78, 0.75, 0.68, 1.0))
    make_box("SlowTerminal_Screen", (cx + 0.19, cy + 0.25, top + 0.19), (0.02, 0.30, 0.22), (0.16, 0.24, 0.18, 1.0))   # faces the clerk
    make_box("SlowTerminal_Cursor", (cx + 0.2025, cy + 0.16, top + 0.14), (0.005, 0.03, 0.02), (0.55, 0.85, 0.55, 1.0))
    make_box("SlowTerminal_Keyboard", (cx + 0.30, cy + 0.25, top + 0.0125), (0.14, 0.36, 0.025), (0.70, 0.67, 0.60, 1.0))
    # the hold shelf on the counter's east face, the books on it
    make_box("Hold_Shelf", (cx + 0.475, cy + 0.42, 0.59), (0.25, 1.35, 0.03), COL_WOOD_DK)
    for hi in range(3):
        make_box(f"Hold_Book_{hi}", (cx + 0.475, cy - 0.08 + hi * 0.35, 0.63),
                 (0.17, 0.24, 0.05), BOOK_SPINES[(hi * 2) % len(BOOK_SPINES)])
        make_box(f"Hold_Slip_{hi}", (cx + 0.555, cy - 0.08 + hi * 0.35, 0.6575),
                 (0.14, 0.06, 0.005), (0.94, 0.92, 0.84, 1.0))
    # ── Petra's office mid-call: handset OFF the cradle, coiled
    # cord to her ear-height, papers pushed to one side ──
    make_box("Office_Handset_InUse", (2.35, 8.05, 1.26), (0.06, 0.20, 0.05), COL_BLACK)   # at the cord's end (2026-09-22)
    # the cord: one line from the phone's base to the handset, the coil
    # rings riding it (2026-09-22: four rings hung 10 cm apart on nothing)
    make_tube("Office_PhoneCord", [(2.35, 8.26, 0.815), (2.35, 8.05, 1.235)], 0.010, COL_BLACK, segments=4)
    for ci in range(4):
        t_ = (ci + 0.5) / 4.0
        make_cyl(f"Office_PhoneCoil_{ci}", (2.35, 8.26 - 0.21 * t_, 0.815 + 0.42 * t_),
                 0.025, 0.03, COL_BLACK, segments=6)
    make_box("Office_Papers_Pushed", (3.25, 8.45, 0.775), (0.30, 0.24, 0.03), (0.88, 0.86, 0.80, 1.0))
    # ── The four mugs POURED (dark coffee discs) + the kettle just
    # set down off-center on the hob ──
    for mi in range(4):
        mx = -3.40 + 0.14 * (mi % 2)
        my = 6.55 + 0.16 * (mi // 2)
        make_cyl(f"Mug_{mi}_Coffee", (mx, my, 1.031), 0.033, 0.008, (0.24, 0.16, 0.10, 1.0), segments=8)   # in the rim (2026-09-22: 4 cm over it)
    make_cyl("Clay_Mug_Coffee", (-3.62, 6.70, 1.046), 0.038, 0.008, (0.26, 0.17, 0.11, 1.0), segments=8)
    # ── The reading nook mid-read: the side-table book now OPEN on
    # the chair arm, cushion dented (darker patch) ──
    make_box("Nook_Book_Open_L", (-3.08, 1.62, 0.655), (0.11, 0.16, 0.01), (0.90, 0.88, 0.80, 1.0))   # ON the chair arm (2026-09-22: 12 cm east of it)
    make_box("Nook_Book_Open_R", (-2.96, 1.62, 0.655), (0.11, 0.16, 0.01), (0.90, 0.88, 0.80, 1.0))
    make_box("Nook_Cushion_Dent", (-2.9, 1.3, 0.555), (0.36, 0.34, 0.015), (0.40, 0.24, 0.17, 1.0))
    # ── The alley crate as a reading perch: Petra's glasses folded
    # on it + the folded newspaper ("by my reading at the dumpster") ──
    make_box("Alley_Glasses_Bridge", (1.1, 10.55, 0.335), (0.09, 0.012, 0.008), (0.24, 0.22, 0.20, 1.0))
    for gi, gxo in enumerate([-0.05, 0.05]):
        make_cyl(f"Alley_Glasses_Lens_{gi}", (1.1 + gxo, 10.55, 0.333), 0.022, 0.005,
                 (0.70, 0.76, 0.78, 0.6), segments=8)
    make_box("Alley_Newspaper", (1.1, 10.72, 0.335), (0.22, 0.16, 0.012), (0.84, 0.82, 0.76, 1.0))
    make_box("Alley_Newspaper_Fold", (1.1, 10.72, 0.345), (0.22, 0.015, 0.008), (0.70, 0.68, 0.62, 1.0))


def build_beyond_glass_2026_08():
    """D5 · Hemlock Street through the front glass (set-detail
    playbook): sidewalk with joints, a parked car at the curb, the
    facing building with one lit window, a mailbox, a street tree.
    The alley (N) was dressed in the annex pass; this closes the
    last raw edge. D6 coverage rides in the tscn markers."""
    make_box("Hemlock_Sidewalk", (0.0, -7.60, -0.02), (14.0, 2.6, 0.04), (0.56, 0.55, 0.52, 1.0))
    for ji, jx in enumerate([-4.5, -1.5, 1.5, 4.5]):
        make_box(f"Hemlock_Joint_{ji}", (jx, -7.60, 0.005), (0.04, 2.6, 0.01), (0.44, 0.43, 0.40, 1.0))
    make_box("Hemlock_Asphalt", (0.0, -10.80, -0.02), (14.0, 3.8, 0.04), (0.27, 0.27, 0.29, 1.0))
    make_box("Hemlock_Centerline", (0.0, -10.80, 0.005), (12.5, 0.10, 0.01), (0.85, 0.76, 0.30, 1.0))
    # The parked car framed by the front window (x=-2.5 glass).
    make_box("Hemlock_Car_Body", (-2.7, -8.60, 0.55), (4.2, 1.75, 0.55), (0.30, 0.34, 0.30, 1.0))
    for wxo in (-1.4, 1.4):   # wheels (2026-09-22: the car hung 28 cm over the street)
        for sgn in (-1, 1):
            make_cyl(f"Hemlock_Car_Wheel_{wxo:+.1f}_{sgn:+d}", (-2.7 + wxo, -8.60 + sgn * 0.82, 0.30), 0.30, 0.20,
                     (0.10, 0.10, 0.11, 1.0), segments=10, axis='Y')
    make_box("Hemlock_Car_Cabin", (-3.0, -8.60, 1.02), (2.2, 1.6, 0.45), (0.30, 0.34, 0.30, 1.0))
    # Mailbox on the sidewalk + street tree between sightlines.
    make_box("Hemlock_Mailbox_Body", (2.6, -7.00, 1.05), (0.5, 0.4, 0.5), (0.22, 0.30, 0.46, 1.0))
    make_box("Hemlock_Mailbox_Leg", (2.6, -7.00, 0.4), (0.08, 0.08, 0.8), (0.30, 0.30, 0.32, 1.0))
    make_cyl("Hemlock_Tree_Trunk", (4.3, -7.40, 1.2), 0.12, 2.4, (0.30, 0.24, 0.18, 1.0), segments=8)
    # 2026-08-04: the street tree seen through the window had a BOX
    # crown. Blob now.
    from _props.geometry import make_blob
    make_blob("Hemlock_Tree_Crown", (4.3, -7.40, 3.3), 1.05,
              (0.16, 0.24, 0.15, 1.0), noise=0.22, seed=5, squash=0.9)
    # The facing building: facade band, one lit window (the town is
    # awake), a dark doorway.
    make_box("Hemlock_Across_Facade", (0.0, -13.60, 2.0), (13.0, 0.6, 4.0), (0.42, 0.36, 0.30, 1.0))
    make_box("Hemlock_Across_Win_Dark", (-3.0, -13.27, 1.6), (1.6, 0.06, 1.3), (0.14, 0.15, 0.18, 1.0))   # on the facade
    make_box("Hemlock_Across_Win_Lit", (1.8, -13.27, 1.6), (1.6, 0.06, 1.3), (0.88, 0.78, 0.52, 1.0))
    make_box("Hemlock_Across_Door", (-0.6, -13.25, 1.15), (0.95, 0.06, 2.3), (0.24, 0.20, 0.18, 1.0))


def build_hero_props_2026_09():
    """HERO PROPS FOR THE BLIND CUES (shot_marker_audit, 2026-09-01).

    Three distinct cues on the interior preset; the office phone
    exists (marker only). Built:

    - THE BELL OVER THE DOOR ("She looked at the bell over the
      door for a long count."): brass bell + clapper on a bracket
      at the front entry's transom, inside — the pit stop's
      door-bell grammar.
    - THE BRASS BELL ("She picked up the small brass bell on the
      counter and turned it over in her hand and set it back
      down."): on the counter south of the register.
    """
    brass = (0.72, 0.58, 0.28, 1.0)
    # (pass 479) a shop bell that reads as one: a brass bell 12 cm across on a
    # curled spring arm off the header (it was a 7 cm cylinder — in its own
    # close-up an orange dot on the wall)
    make_box("Door_Bell_Bracket", (0.30, FRONT_Y + 0.14, 2.45), (0.030, 0.080, 0.030),
             (0.40, 0.34, 0.26, 1.0))
    make_tube("Door_Bell_Spring", [(0.30, FRONT_Y + 0.175, 2.45), (0.30, FRONT_Y + 0.23, 2.47), (0.30, FRONT_Y + 0.27, 2.43),
                                   (0.30, FRONT_Y + 0.26, 2.385)], 0.006, (0.40, 0.34, 0.26, 1.0), segments=6)
    make_lathe("Door_Bell", (0.30, FRONT_Y + 0.26, 2.29), [(0.0, 0.0), (0.060, 0.0), (0.056, 0.012), (0.046, 0.055),
                                                           (0.026, 0.085), (0.010, 0.095), (0.0, 0.097)], brass, segments=16)
    make_cyl("Door_Bell_Clapper", (0.30, FRONT_Y + 0.26, 2.285), 0.012, 0.024,
             (0.30, 0.26, 0.20, 1.0), segments=8)
    # (pass 589) THE COUNTER ON MONDAY AFTERNOON (ch8_aria). "Tem ... pulled the
    # small stool Lena used when she was alone in the shop around to her side
    # and sat on it" (n49) — there was no stool. It stands behind the counter
    # (Counter_Stool_Home); in the aria views (st_aria) it is on the customer's
    # side, the brass bell lies "upended on the wood" (n57, n66) and "the cup
    # of cold coffee" stands in front of Tem (n66). Those two presets strip
    # the upright bell and the stool's home place.
    def _stool(nm, sx_, sy_):
        make_cyl(nm + "_Seat", (sx_, sy_, 0.60), 0.155, 0.04, COL_WOOD, segments=12)
        for li, (lx, ly) in enumerate(((-0.10, -0.10), (0.10, -0.10), (-0.10, 0.10), (0.10, 0.10))):
            make_box(nm + "_Leg_%d" % li, (sx_ + lx, sy_ + ly, 0.29), (0.03, 0.03, 0.58), COL_WOOD_DK)
        make_box(nm + "_Rung_X", (sx_, sy_ - 0.10, 0.20), (0.20, 0.02, 0.02), COL_WOOD_DK)
        make_box(nm + "_Rung_Y", (sx_ + 0.10, sy_, 0.24), (0.02, 0.20, 0.02), COL_WOOD_DK)
    _stool("Counter_Stool_Home", 3.42, 2.20)
    AR = "__st_aria"
    def _stool_tag(nm, sx_, sy_):
        make_cyl(nm + "_Seat" + AR, (sx_, sy_, 0.60), 0.155, 0.04, COL_WOOD, segments=12)
        for li, (lx, ly) in enumerate(((-0.10, -0.10), (0.10, -0.10), (-0.10, 0.10), (0.10, 0.10))):
            make_box(nm + "_Leg_%d" % li + AR, (sx_ + lx, sy_ + ly, 0.29), (0.03, 0.03, 0.58), COL_WOOD_DK)
        make_box(nm + "_Rung_X" + AR, (sx_, sy_ - 0.10, 0.20), (0.20, 0.02, 0.02), COL_WOOD_DK)
        make_box(nm + "_Rung_Y" + AR, (sx_ + 0.10, sy_, 0.24), (0.02, 0.20, 0.02), COL_WOOD_DK)
    _stool_tag("Tem_Stool", 1.95, 2.30)
    ctop = 1.0055
    # the bell on its side, mouth to the south, where the upright one stands
    # (2.50, 1.60): lip, body, shoulder, handle, knob about one level axis
    bz = ctop + 0.036
    for nm, by_, br, bl, bc in (("", 1.561, 0.036, 0.012, brass), ("_Body", 1.579, 0.031, 0.024, brass),
                                ("_Shoulder", 1.599, 0.020, 0.016, brass), ("_Handle", 1.630, 0.008, 0.046, (0.55, 0.44, 0.22, 1.0)),
                                ("_Knob", 1.657, 0.011, 0.010, (0.55, 0.44, 0.22, 1.0)),
                                ("_Mouth", 1.5545, 0.031, 0.002, (0.20, 0.15, 0.08, 1.0))):
        make_cyl("Bell_Brass_Upended" + nm + AR, (2.50, by_, bz), br, bl, bc, axis='Y', segments=12)
    make_lathe("Counter_Cup_Tem" + AR, (2.34, 2.22, ctop), [(0.034, 0.0), (0.039, 0.006), (0.041, 0.082), (0.043, 0.092), (0.037, 0.092), (0.0, 0.086)],
               (0.84, 0.82, 0.76, 1.0), segments=14)
    make_cyl("Counter_Cup_Tem_Coffee" + AR, (2.34, 2.22, ctop + 0.080), 0.035, 0.004, (0.20, 0.12, 0.07, 1.0), segments=14)


def build_alley_2026_09():
    """THE ALLEY, RE-HOMED (2026-09-01). Nine vol7 segments — the
    painting of the face (ch14), the crowd at the wall (ch20/21), the
    leaving — sat on the cabin_road backdrop; they now stage here, and
    the alley needed what those chapters hold:

    - THE STARFISH NEBULA on this wall (Lena's kitchen window looks
      down at it) and THE SUBSTRATE PATCH the face is painted INTO
      ("paint the face into the patch. Where the substrate has been
      eating"). The face bands already stand proud of the brick; the
      patch sits just behind them, the nebula behind that.
    - THE MILK CRATE at the foot of the wall ("She set the crate down
      beside the wall") with the brush in its jar of medium, the
      eighth-piece cedar, Kai's notebook; the canvas bag beside it.
    - THE FOUR BOWLS on the asphalt at the wall (ch21).
    - LENA'S HAND on the wall over the patch — a faint print, the
      residue grammar for hands.
    - THE CROW on the dumpster lid.
    - The laundromat's brick closing the far (east) end: "The alley
      has only the one entrance."
    """
    from _props.creatures import make_crow
    cedar = (0.55, 0.38, 0.26, 1.0); cedar_dk = (0.44, 0.30, 0.20, 1.0)
    AL_Y1 = 12.0
    # (pass 373) THE MURAL WAS INSIDE THE WALL. The brick's face is at
    # AL_Y1 - 0.12; the ground stood 1.5 cm BEHIND it, the violet and teal
    # bands 2 cm, the patch 1 mm — "the Starfish Nebula mural Lena had painted
    # across two months in the spring of 2050" was bare brick with a rose
    # block and a yellow square on it, in every alley frame since September.
    # Layers, each proud of the one behind: ground (its back on the brick),
    # the three bands, then the star and the patch; the face stands over all.
    # Named Field / Sweep (they were Ground / Band): the camera gates skip
    # parts called ground or band as terrain, so a frame of the mural read
    # as a frame of bare wall. The face's planes are Face_Tone_* for the same.
    make_box("Nebula_Field", (-0.8, AL_Y1 - 0.123, 1.85), (7.0, 0.006, 2.60), (0.13, 0.10, 0.26, 1.0))
    make_box("Nebula_Sweep_Violet", (-3.2, AL_Y1 - 0.128, 2.30), (2.6, 0.004, 0.9), (0.34, 0.20, 0.46, 1.0))
    make_box("Nebula_Sweep_Teal", (1.6, AL_Y1 - 0.128, 1.55), (2.4, 0.004, 1.0), (0.16, 0.38, 0.44, 1.0))
    make_box("Nebula_Sweep_Rose", (-2.4, AL_Y1 - 0.128, 1.10), (1.8, 0.004, 0.55), (0.62, 0.32, 0.42, 1.0))
    make_box("Nebula_Star_Core", (2.2, AL_Y1 - 0.132, 2.45), (0.34, 0.004, 0.34), (0.88, 0.84, 0.66, 1.0))
    # THE PATCH: "The patch was the size of her torso, maybe slightly
    # bigger"; "The substrate had eaten the paint and had not, in the eating,
    # touched the brick" — bare brick in the mural (it was a 2.2 m black
    # square), under the face in every view that has the face
    make_box("Substrate_Patch", (-0.8, AL_Y1 - 0.132, 1.80), (0.60, 0.004, 0.80), (0.52, 0.35, 0.28, 1.0))
    # Lena's hand on the wall over the patch
    make_box("Hand_Wall_Print", (-0.70, AL_Y1 - 0.136, 1.62), (0.09, 0.004, 0.11), (0.36, 0.26, 0.24, 1.0))
    # "She painted the curling of the hair in the bone black against the
    # brick": the brick the face and its hair are painted on (the hair's
    # dark sheets vanished into the nebula's dark ground once that showed).
    # A `Face_` part: it goes with the face (the patch view, 1997) and under
    # the face's picture.
    make_box("Face_Hair_Brick", (-0.8, AL_Y1 - 0.135, 1.715), (1.60, 0.002, 1.93), (0.50, 0.33, 0.26, 1.0))
    # the milk crate at the foot of the wall + what is on it
    from _props.objects import make_milk_crate
    # (pass 456) "the milk crate at the foot of the wall": a crate, not a cube.
    # (pass 604) THE LONG DAIRY CRATE, 0.50 x 0.36: ch20 stands FOUR of Olaf's bowls on
    # it ("arranged them on the crate in the order they had been at the bakery"), then
    # the cedar "at the center" and the notebook "beside the cedar". On the 0.35 m square
    # crate that row was four 9 cm cylinders — a third the size of the same bowls on
    # Hans's table three chapters back. The bowl keeps its size in every room
    # (_props/cedar_bowls; a picture is fitted to its hollow), so the crate is the long
    # one, built here (not in _props/objects: the square crate is in a dozen sets).
    def _long_crate(prefix, x, y, sx, sy, h, color=(0.20, 0.34, 0.60, 1.0)):
        hx, hy, t = sx / 2.0, sy / 2.0, 0.022
        for i, (ex, ey) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            make_box(f"{prefix}_Post_{i}", (x + ex * (hx - t / 2), y + ey * (hy - t / 2), h / 2.0), (t, t, h), color)
        for nm, z, hh in (("Rim", h - 0.018, 0.036), ("Band", h * 0.48, 0.030), ("Foot", 0.012, 0.024)):
            for e in (-1, 1):
                make_box(f"{prefix}_{nm}_X{e:+d}", (x, y + e * (hy - 0.007), z), (sx - 2 * t, 0.014, hh), color)
                make_box(f"{prefix}_{nm}_Y{e:+d}", (x + e * (hx - 0.007), y, z), (0.014, sy - 2 * t, hh), color)
        for k in range(4):
            off = -hx + t + (k + 0.5) * (sx - 2 * t) / 4
            for e in (-1, 1):
                make_box(f"{prefix}_Slat_X{e:+d}_{k}", (x + off, y + e * (hy - 0.007), h / 2.0), (0.020, 0.010, h - 0.05), color)
        for k in range(3):
            off = -hy + t + (k + 0.5) * (sy - 2 * t) / 3
            for e in (-1, 1):
                make_box(f"{prefix}_Slat_Y{e:+d}_{k}", (x + e * (hx - 0.007), y + off, h / 2.0), (0.010, 0.020, h - 0.05), color)
        for k in range(4):                       # upside down: the bottom's grid is the top
            off = -hy + t + (k + 0.5) * (sy - 2 * t) / 4
            make_box(f"{prefix}_Grid_X_{k}", (x, y + off, h - 0.008), (sx - 2 * t, 0.018, 0.012), color)
        for k in range(6):
            off = -hx + t + (k + 0.5) * (sx - 2 * t) / 6
            make_box(f"{prefix}_Grid_Y_{k}", (x + off, y, h - 0.008), (0.018, sy - 2 * t, 0.012), color)
    _long_crate("Wall_Crate", -1.6, 11.55, 0.50, 0.36, 0.32)
    make_cyl("Brush_Jar", (-1.70, 11.66, 0.375), 0.040, 0.11, (0.72, 0.76, 0.74, 0.6), segments=10)
    make_cyl("Paint_Brush", (-1.70, 11.66, 0.52), 0.007, 0.18, (0.62, 0.50, 0.32, 1.0), segments=6)
    make_box("Carved_Cedar", (-1.48, 11.66, 0.345), (0.07, 0.05, 0.05), cedar_dk)
    # (pass 604) at the crate's front-left corner: clear of the four bowls in ch20's views
    make_box("Kai_Notebook", (-1.785, 11.455, 0.326), (0.11, 0.15, 0.012), (0.30, 0.44, 0.58, 1.0))
    # (2026-12-21, fit: x -2.15 -> -2.46; Marina stands at -2.08 in the vigil and
    # leaving views and her legs went 0.17 into it; now between her and the small bowl)
    make_box("Canvas_Bag", (-2.46, 11.55, 0.09), (0.28, 0.20, 0.18), (0.62, 0.58, 0.48, 1.0))
    # the four bowls on the asphalt at the wall
    # (pass 603) THE SAME FOUR BOWLS as on the cabin's table and Hans's (_props/cedar_bowls,
    # pass 454): the spiral, the three totems, the flame-mark; the third is the palm-size
    # substrate-bowl. Here they were four brown drums — ch20's and ch21's `insert bowls`
    # looked at them. Untagged, as before: the views without them strip "Cedar_Bowl_".
    from _props.cedar_bowls import make_olaf_bowl
    # (2026-12-21, fit: bowl 0 (-2.9, 11.5) -> (-2.96, 11.63), bowl 1 (-3.25, 11.45)
    # -> (-3.25, 11.62), nearer the wall: Cale, Per, Bernie and Frog stand at
    # y 11.25 and their left shoes and legs went 3-8 cm into them; bowl 0 a step
    # west to stay clear of the small bowl)
    for bi, (bx, by, sc, slk) in enumerate(((-2.96, 11.63, 1.0, False), (-3.25, 11.62, 1.0, False),
                                            (-2.75, 11.72, 0.62, True), (-3.5, 11.7, 1.0, False))):
        make_olaf_bowl(f"Cedar_Bowl_{bi}", bx, by, 0.0, "", s=sc, slicker=slk)
    # the crow on the dumpster lid
    make_crow("Alley_Crow", 2.0, 10.45, 1.28, facing=-1.0)
    # the laundromat's brick closes the far end
    # (2026-10-09: the laundromat's end is its whole building now — build_alley_2026_10)
    make_box("Alley_Entrance_Curb", (-5.6, 10.5, 0.03), (0.30, 3.40, 0.10), (0.52, 0.52, 0.50, 1.0))


def build_alley_2026_10():
    """THE ALLEY, A PLACE (2026-10-09, the overnight run). Vol 7's climax
    happens here — thirty-five people at the wall, the face opening its
    eyes — and the alley was a strip of asphalt between a 3.6 m mural
    wall and the store's 2.8 m back wall, with sky over both and nothing
    past either end. From ch14/16/18/20/21:

    - the mural wall is a BUILDING: three storeys of brick over the mural,
      dark windows, a cornice;
    - the store side has its upper storey (the floor band over the annex,
      three windows, one lit behind a curtain), and building corners fill
      it to the entrance and to the laundromat;
    - "The far end of the alley was the brick wall of the laundromat ...
      There was no door in the laundromat's brick. There was no fire
      escape": the laundromat is a building that closes the alley, a
      downspout its only feature;
    - "the back-door light Petra had turned on at seven-thirty so the alley
      would not be dark": the wall lamp over her back door (its practical
      lights the night scenes);
    - "The puddles in the alley were the puddles": rain pools, a drain;
    - "She set the cup on a milk crate": the takeaway cup on the crate
      (the `insert coffee` cues cut to the kitchenette's mug before);
    - "with the alley behind them and the town in front": the street
      across the entrance — sidewalk, two lanes, the facades opposite.
    """
    brick = (0.42, 0.29, 0.23, 1.0); brick_dk = (0.36, 0.25, 0.20, 1.0)
    glass_dk = (0.16, 0.18, 0.22, 1.0); sill = (0.56, 0.54, 0.50, 1.0)
    # ── the mural building over the mural ──
    make_box("Mural_Bldg_Upper", (0.0, 12.94, 6.40), (ROOM_W + 3.0, 2.12, 6.0), brick)
    make_box("Mural_Bldg_Cornice", (0.0, 12.90, 9.50), (ROOM_W + 3.2, 2.24, 0.20), brick_dk)
    for fi, wz in enumerate((5.3, 7.9)):
        for wi, wx in enumerate((-4.0, -1.4, 1.4, 4.0)):
            make_box(f"Mural_Bldg_Win_{fi}_{wi}", (wx, 11.872, wz), (0.95, 0.012, 1.30), glass_dk)
            make_box(f"Mural_Bldg_Win_{fi}_{wi}_Sill", (wx, 11.84, wz - 0.69), (1.05, 0.08, 0.06), sill)
    # ── the store side: the floor band, the upper storey, its windows ──
    make_box("Store_Upper_Floorband", (0.0, 9.06, 2.85), (ROOM_W + 0.4, 0.12, 0.10), brick_dk)
    make_box("Store_Upper_Storey", (0.0, 7.56, 4.75), (ROOM_W + 0.4, 3.12, 3.70), brick)
    for wi, (wx, lit) in enumerate(((-2.4, False), (0.2, True), (2.8, False))):
        make_box(f"Store_Upper_Win_{wi}", (wx, 9.126, 4.65), (1.00, 0.012, 1.30), (0.86, 0.70, 0.42, 1.0) if lit else glass_dk)
        make_box(f"Store_Upper_Win_{wi}_Sill", (wx, 9.16, 3.96), (1.10, 0.08, 0.06), sill)
        if lit:
            for ci, cx in enumerate((wx - 0.38, wx + 0.38)):
                make_box(f"Store_Upper_Win_{wi}_Curtain_{ci}", (cx, 9.135, 4.65), (0.20, 0.008, 1.24), (0.72, 0.52, 0.42, 1.0))
    make_box("Alley_S_Bldg_W", (-4.90, 7.60, 3.30), (1.40, 3.00, 6.60), brick)
    make_box("Alley_S_Bldg_E", (4.85, 7.60, 3.30), (1.30, 3.00, 6.60), brick)
    # ── the laundromat closes the far end ──
    make_box("Laundromat_Bldg", (8.50, 10.50, 3.30), (6.0, 9.0, 6.60), (0.40, 0.28, 0.22, 1.0))
    make_box("Laundromat_Bldg_Cornice", (8.50, 10.50, 6.70), (6.0, 9.1, 0.20), brick_dk)
    make_tube("Laundromat_Downspout", [(5.46, 11.60, 6.55), (5.46, 11.60, 0.30), (5.30, 11.60, 0.12)], 0.05, (0.44, 0.44, 0.46, 1.0), segments=8)
    # (pass 472) "The far end of the alley was the brick wall of the
    # laundromat" (vol7 ch14_figure n39): the end wall was a brown slab —
    # the close-up showed a dark plane behind the dumpster. Its brick: mortar
    # courses every two bricks (0.15 m) and staggered head joints, on the
    # face the alley looks at (x 5.50), joined to one mesh.
    from _props.geometry import join_prefix
    mortar = (0.60, 0.55, 0.48, 1.0)
    y0, y1 = 9.20, 12.90
    for ri in range(31):
        z = 0.15 + ri * 0.15
        make_box(f"Laundromat_Brick_Course_{ri}", (5.4985, (y0 + y1) / 2.0, z), (0.003, y1 - y0, 0.012), mortar)
        off = 0.0 if ri % 2 == 0 else 0.225
        hy = y0 + 0.225 + off
        hj = 0
        while hy < y1 - 0.05:
            make_box(f"Laundromat_Brick_Head_{ri}_{hj}", (5.4985, hy, z + 0.075), (0.003, 0.012, 0.138), mortar)
            hy += 0.45; hj += 1
    join_prefix("Laundromat_Brick")
    # ── Petra's back-door light ──
    make_box("BackDoor_Lamp_Bracket", (-3.3, 9.20, 2.62), (0.06, 0.20, 0.06), COL_BLACK)
    make_lathe("BackDoor_Lamp", (-3.3, 9.30, 2.36), [(0.0, 0.0), (0.06, 0.0), (0.10, 0.10), (0.11, 0.18), (0.04, 0.24), (0.0, 0.25)],
               (0.94, 0.86, 0.62, 1.0), segments=12)
    # ── rain pools and the drain ──
    for pi, (px, py, pr) in enumerate(((-0.2, 10.3, 0.50), (2.9, 11.2, 0.36), (-4.0, 10.8, 0.62))):
        make_cyl(f"Alley_Rainpool_{pi}", (px, py, 0.002), pr, 0.004, (0.20, 0.21, 0.24, 1.0), segments=18)
    make_box("Alley_Drain", (0.9, 10.5, 0.003), (0.50, 0.50, 0.006), (0.12, 0.12, 0.13, 1.0))
    for bi in range(5):
        make_box(f"Alley_Drain_Bar_{bi}", (0.72 + bi * 0.09, 10.5, 0.008), (0.03, 0.46, 0.006), (0.30, 0.30, 0.32, 1.0))
    # ── the cup on the crate ──
    make_lathe("Alley_Coffee_Cup", (-1.47, 11.45, 0.32), [(0.035, 0.0), (0.045, 0.12), (0.048, 0.125), (0.048, 0.14), (0.0, 0.14)],
               (0.90, 0.88, 0.82, 1.0), segments=12)
    make_box("Alley_Coffee_Cup_Sleeve", (-1.47, 11.45, 0.385), (0.09, 0.09, 0.04), (0.56, 0.42, 0.28, 1.0))
    # ── the town in front of the entrance ──
    from _props.views import make_view
    make_view("View_W", "W", -5.6, 10.5, kind="street", seed=5)


def build_vigil_2026_11():
    """THE VIGIL AND THE LEAVING (passes 373-374, vol 7 ch20 "The Wall" and
    ch21). The volume's last morning fills this alley, and all of it played
    on empty asphalt:

      "People started arriving at six fifty-six. Petra came out the back
      door of the bookstore with a coffee thermos and four mugs. She set
      the thermos on the asphalt by the dumpster. ... Margaret came at six
      fifty-nine with two co-op workers ... Aud put her hand on Roy's arm
      ... Jameson came at seven-oh-three with Hannes. Wren came at
      seven-oh-five with her mother"
      "The town kept coming. By seven-fifteen the alley was — Tem
      registered, standing back — full. Perhaps thirty people. Perhaps
      more. ... The mechanic from old-Waldport. The woman who ran the
      bakery ... Three teenagers from the consolidated middle school. Two
      of the foundation's drone-tenders in wax canvas. Soren ... Bernie
      Lund ... Frog Petersen"
      "The crowd in the alley had been at the wall for nearly two hours
      when the leaving began. ... Marit was seated on the milk crate with
      her bowl in her lap. She had been seated since seven-fifty when Lena
      had brought her the crate from inside the bookstore."
      "The crowd had thinned to perhaps twelve people, mostly older
      townspeople who did not have shifts to return to. Hans had gone back
      to his van ... Greta was at the van's open back door arranging the
      empty brioche baskets in stacks."

    SIX VIEWS of the same alley, by the clock (the plain one stays the
    empty alley of ch14/16/18). Each part says which views it is in with one
    letter per view; T() turns that into the part's tag — the view's id, or
    a VIEW GROUP (Background3D.VIEW_GROUPS, checked at the end of this
    function: a part of three views overran Blender's 63-character names):
      r  salty_tome_arrive    ch20  6:43  "The seven of them got out": no figures (every one
                                          of the seven is walking in these lines — the portraits);
                                          the wagon and the trucks at the mouth, the FOUR bowls on
                                          the crate "in the order they had been at the bakery",
                                          the cedar, the notebook, Petra's thermos (pass 378)
      g  salty_tome_gather    ch20  6:59  sixteen at the wall, Petra among them
      v  salty_tome_vigil     ch20  7:15  thirty-six: the town behind them, Marit
                                          standing with her bowl, Marina at the crate
      a  salty_tome_leaving   ch21 10:45  the crowd after two hours: Marit seated on
                                          the second crate, Per behind her
      b  salty_tome_thinning  ch21 11:00  those who are still there; Roy's canvas bag
      c  salty_tome_twelve    ch21 11:30  "perhaps twelve", at the wall now; Greta and
                                          Hans at the van's open back door
    A figure the lines are still bringing in, or walking out, is left out of
    that view: the portrait is the picture of her. The half-circle in front
    of the face and the crate stays open.

    On Hemlock's side street past the entrance, in every crowd view: "Tem
    stood at the entrance of the alley with the wagon" — the wagon's tail at
    the alley's mouth, a pickup ahead of it and one behind, "Hans parked at
    the entrance behind the trucks".

    KNOT (flagged, not fixed): ch20 has Finn set the cedar bell-piece "on
    the crate beside the bowls"; ch21 has it "in Finn's coat pocket since
    Sunday afternoon". It is on the crate in g and v and gone from a on.

    NEXT (draft 3): the seven in the first 32 lines (r has only their things); each leave-taking as its own state (Roy and Aud stand at
    the wall 40 lines after they drive off; the van stays after "They drove
    back to the bakery"); Marina kneeling with her hand ON the bowl; Per's
    arm round Cale; mugs in hands; hoods and umbrellas for the rain; Finn's
    Toyota and Aud's car; ch20's first 32 lines still show ch21's bowls on
    the asphalt."""
    import _props.figures as FIG
    import _props.creatures as CRE
    import _props.vehicles as VEH
    from _props.geometry import make_blob
    VIEW = {"r": "salty_tome_arrive", "g": "salty_tome_gather", "v": "salty_tome_vigil",
            "a": "salty_tome_leaving", "b": "salty_tome_thinning", "c": "salty_tome_twelve"}
    used = set()

    def T(m):
        m = "".join(ch for ch in "rgvabc" if ch in m)
        used.add(m)
        # (pass 604) 6:59's view has a second state (salty_tome_gather_held, once Marit has
        # lifted her bowl): what is in "g" alone is in both — the group st_g
        if m == "g":
            return "__st_g"
        return "__" + (VIEW[m] if len(m) == 1 else "st_" + m)

    class _tagged:
        """Every part a _props helper makes inside the block takes the tag
        of the views `m` names (Background3D drops a tagged part elsewhere)."""
        def __init__(self, m):
            self.tag, self.saved = T(m), []

        def __enter__(self):
            for mod in (FIG, CRE, VEH):
                for n in dir(mod):
                    fn = getattr(mod, n)
                    if n.startswith("make_") and callable(fn) and getattr(fn, "__module__", None) != mod.__name__:
                        self.saved.append((mod, n, fn))
                        setattr(mod, n, (lambda f, t: (lambda name, *a, **k: f(str(name) + t, *a, **k)))(fn, self.tag))
            return self

        def __exit__(self, *exc):
            for mod, n, fn in self.saved:
                setattr(mod, n, fn)
            return False

    def face(x, y, k=0.75):
        # turned toward the face on the wall (heading 0 = +Y, the wall)
        return math.atan2(-0.8 - x, 12.6 - y) * k

    grey, white, brown, black = (0.60, 0.60, 0.60, 1.0), (0.86, 0.85, 0.82, 1.0), (0.24, 0.17, 0.12, 1.0), (0.10, 0.09, 0.09, 1.0)
    blond, red = (0.66, 0.54, 0.32, 1.0), (0.48, 0.22, 0.12, 1.0)
    skins = ((0.66, 0.52, 0.44, 1.0), (0.78, 0.64, 0.56, 1.0), (0.50, 0.36, 0.28, 1.0), (0.36, 0.25, 0.20, 1.0), (0.70, 0.56, 0.46, 1.0))
    wax = (0.62, 0.52, 0.32, 1.0)
    plum = (0.42, 0.26, 0.36, 1.0); wool = (0.44, 0.38, 0.32, 1.0)

    def stand(prefix, x, y, h, coat, hair, views, skin=0, heading=None, **kw):
        with _tagged(views):
            return FIG.make_standing_figure(prefix, x, y, heading=face(x, y) if heading is None else heading, h=h,
                                            coat=coat, hair=hair, skin=skins[skin % len(skins)], **kw)

    # ── the seven and the first arrivals, at the wall ──
    #    (name, x, y, height, coat, hair, the views, more)
    early = (
        ("Margaret", -4.30, 11.25, 1.66, (0.20, 0.36, 0.38, 1.0), grey, "gv", {}),
        ("CoopA", -3.85, 11.22, 1.78, (0.34, 0.36, 0.24, 1.0), black, "gv", {}),
        ("CoopB", -4.08, 10.72, 1.70, (0.50, 0.28, 0.18, 1.0), brown, "gv", {}),
        ("Cale", -3.25, 11.25, 1.74, (0.20, 0.20, 0.22, 1.0), brown, "gva", {}),
        ("Per", -2.80, 11.25, 1.84, (0.16, 0.20, 0.34, 1.0), blond, "gv", {}),
        ("Lena", -2.15, 10.95, 1.68, (0.48, 0.48, 0.50, 1.0), black, "gvabc", {"arms": "folded"}),
        ("Roy", 0.35, 11.25, 1.76, (0.42, 0.32, 0.22, 1.0), grey, "gvab", {}),
        ("Aud", 0.80, 11.22, 1.62, (0.18, 0.30, 0.24, 1.0), white, "gvab", {}),
        ("Finn", 1.30, 11.25, 1.80, (0.24, 0.28, 0.34, 1.0), brown, "gvabc", {}),
        ("Kai", 1.80, 11.30, 1.75, (0.20, 0.32, 0.50, 1.0), black, "gvabc", {}),
        ("Wren", 2.25, 11.45, 1.55, (0.78, 0.62, 0.20, 1.0), brown, "gv", {}),
        ("WrenMom", 2.78, 11.02, 1.66, (0.42, 0.18, 0.22, 1.0), brown, "gv", {}),
        ("Hans", 3.25, 11.30, 1.82, (0.76, 0.74, 0.70, 1.0), grey, "gva", {}),
        ("Greta", 3.70, 11.28, 1.64, (0.52, 0.30, 0.30, 1.0), blond, "gva", {}),
        ("Jameson", 4.20, 11.25, 1.80, (0.14, 0.14, 0.16, 1.0), black, "gvabc", {}),
        ("Hannes", 4.65, 11.25, 1.72, (0.36, 0.42, 0.50, 1.0), brown, "gvabc", {}),
    )
    for i, (nm, x, y, h, coat, hair, views, kw) in enumerate(early):
        stand("Vg_" + nm, x, y, h, coat, hair, views, skin=i, **kw)
    # "Finn at the wall with the crow on his shoulder" (it steps to Lena's arm at 11:30)
    fx, fy, fh, fs = 1.30, 11.25, face(1.30, 11.25), 1.80 / 1.72
    with _tagged("gvabc"):
        # on his LEFT shoulder, the alley's side (on the right his own head hid it from the south)
        CRE.make_crow("Vg_FinnCrow", fx - 0.23 * fs * math.cos(fh), fy + 0.23 * fs * math.sin(fh), 1.37 * fs,
                      facing=-1.0, scale=0.85)
    # "Petra stood at the wall." / "Petra at the back door of the bookstore with her arms crossed"
    stand("Vg_PetraW", -2.65, 10.72, 1.66, plum, grey, "g")
    stand("Vv_PetraD", -3.30, 9.55, 1.66, plum, grey, "va", heading=0.80, arms="folded")
    # ── MARIT. 7:15 "with her bowl held in both hands"; from 7:50 "seated on the milk crate
    #    with her bowl in her lap" (the crate "Lena had brought her ... from inside the bookstore"),
    #    Per behind her: "Per put his hand on her shoulder" ──
    cedar = (0.55, 0.38, 0.26, 1.0); cedar_dk = (0.44, 0.30, 0.20, 1.0); walnut = (0.34, 0.23, 0.16, 1.0)
    bx, by, bz = stand("Vv_Marit", -1.60, 11.03, 1.58, wool, white, "v", arms="front", stoop=0.10)
    # (pass 604) HER BOWL is Olaf's bowl (_props/cedar_bowls), the one that stood on the
    # cabin's table: it was a 9 cm cylinder in her hands and in her lap. Held out from
    # the chest by the bowl's own radius, the hands at its sides.
    from _props.cedar_bowls import make_olaf_bowl as _olaf
    _mh = face(-1.60, 11.03)
    _md = max(0.0, 0.25 - math.hypot(bx + 1.60, by - 11.03))
    _olaf("Vv_Marit_Bowl", bx + _md * math.sin(_mh), by + _md * math.cos(_mh), bz - 0.07, T("v")[2:], mark=False)
    from _props.objects import make_milk_crate
    make_milk_crate("Seat_Crate" + T("abc"), -0.95, 11.15, 0.0, s=0.35, h=0.32, color=(0.20, 0.42, 0.30, 1.0), upside_down=True)
    with _tagged("a"):
        lx, ly, lz = FIG.make_seated_figure("Va_Marit", -0.95, 11.15, heading=0.20, seat_h=0.32, h=1.58,
                                            coat=wool, hair=white, arms="lap")
    # on her thighs (the hands' height is 5 cm over them): "her bowl in her lap"
    lap = lz - 0.05 * (1.58 / 1.72)
    _olaf("Va_Marit_Bowl", lx, ly, lap, T("a")[2:], mark=False)
    stand("Va_Per", -0.95, 10.60, 1.84, (0.16, 0.20, 0.34, 1.0), blond, "a", heading=0.0, arms="front")
    # ── MARINA. 7:26 "She put her hand on her grandfather's bowl"; at 10:45 she is at the wall ──
    stand("Vv_Marina", -2.08, 11.55, 1.70, (0.46, 0.16, 0.18, 1.0), black, "v", heading=1.45, arms="front", stoop=0.45)
    stand("Va_Marina", -2.08, 11.50, 1.70, (0.46, 0.16, 0.18, 1.0), black, "a", heading=0.30)
    # ── the town behind them (7:15), thinning by the clock ──
    crowd = (
        ("Mechanic", -3.55, 10.45, 1.78, (0.22, 0.26, 0.34, 1.0), black, "va", {"pants": (0.22, 0.26, 0.34, 1.0)}),
        ("BakeryW", -3.05, 10.10, 1.62, (0.80, 0.76, 0.66, 1.0), red, "va", {}),
        ("Soren", -2.50, 10.22, 1.76, (0.30, 0.22, 0.16, 1.0), blond, "v", {}),
        ("Bernie", -1.88, 10.10, 1.74, (0.80, 0.66, 0.16, 1.0), grey, "vab", {}),
        ("Frog", -1.28, 10.05, 1.68, (0.30, 0.36, 0.26, 1.0), white, "vab", {"stoop": 0.18}),
        ("Teen1", -0.66, 10.10, 1.58, (0.62, 0.20, 0.20, 1.0), brown, "v", {}),
        ("Teen2", -0.14, 10.20, 1.63, (0.24, 0.24, 0.28, 1.0), black, "v", {}),
        ("Teen3", 0.22, 10.66, 1.52, (0.30, 0.50, 0.56, 1.0), blond, "v", {}),
        ("DroneA", -1.85, 9.52, 1.80, wax, brown, "va", {}),
        ("DroneB", -1.32, 9.60, 1.72, (0.56, 0.48, 0.30, 1.0), black, "va", {}),
        ("Row3A", -0.74, 9.50, 1.64, (0.36, 0.26, 0.44, 1.0), grey, "vab", {}),
        ("Row3B", -0.18, 9.62, 1.78, (0.44, 0.44, 0.46, 1.0), grey, "vab", {}),
        ("East1", 3.80, 10.45, 1.70, (0.26, 0.34, 0.30, 1.0), grey, "vab", {}),
        ("East2", 4.30, 10.20, 1.84, (0.18, 0.18, 0.20, 1.0), black, "v", {}),
        ("East3", 4.80, 10.50, 1.60, (0.60, 0.36, 0.28, 1.0), white, "vab", {}),
        ("East4", 3.85, 9.72, 1.74, (0.34, 0.30, 0.40, 1.0), white, "vab", {}),
        ("East5", 4.40, 9.58, 1.66, (0.70, 0.68, 0.62, 1.0), grey, "vab", {}),
    )
    look = {}
    for i, (nm, x, y, h, coat, hair, views, kw) in enumerate(crowd):
        stand("Vv_" + nm, x, y, h, coat, hair, views, skin=i + 2, **kw)
        look[nm] = (h, coat, hair, i + 2, kw)
    # ── 11:30: "The crowd had thinned to perhaps twelve people, mostly older townspeople" /
    #    "The remaining twelve townspeople at the wall": ten of them have come up to the wall
    #    (Jameson and Hannes never left it) ──
    for nm, x, y in (("Mechanic", -4.40, 11.25), ("BakeryW", -3.90, 11.22), ("Bernie", -3.40, 11.25), ("Frog", -2.90, 11.25),
                     ("Row3A", 0.35, 11.25), ("Row3B", 0.80, 11.22), ("East1", 2.30, 11.30), ("East3", 2.80, 11.28),
                     ("East4", 3.25, 11.30), ("East5", 3.70, 11.28)):
        h, coat, hair, sk, kw = look[nm]
        stand("Vw_" + nm, x, y, h, coat, hair, "c", skin=sk, **kw)
    # ── ON THE CRATE. The bakery's order: "Roy's at the right end, then Marit's, then the
    #    substrate-bowl, then Marina's grandfather's at the left". Marit takes hers at 7:10; Roy has
    #    his in the canvas bag by 10:45; Marina's is "wrapped in the cloth Marina had left it in". ──
    # (pass 604) THE BOWLS THEMSELVES (make_olaf_bowl: the spiral, the totems, the rim;
    # the substrate-bowl palm-size with its yellow slicker) in a STAGGERED row on the long
    # crate, right to left as the line gives them — every foot on the crate, no rim
    # through another. They were four 9 cm cylinders. All four are cedar: ch17_aria n9
    # says of Roy's "The bowl was cedar"; ch20 n15 calls it "the walnut one" (KNOT,
    # flagged in the roadmap, neither side changed).
    CR_X, CR_Y, CR_Z = -1.60, 11.55, 0.32
    spots = {"Roy": (0.198, -0.128), "Marit": (0.066, 0.128), "Substrate": (-0.066, -0.128), "Grandfather": (-0.198, 0.128)}

    def bowl(nm, views, s=1.0, slicker=False, tag=None):
        ox, oy = spots[nm]
        _olaf(f"Ch20_Bowl_{nm}", CR_X + ox, CR_Y + oy, CR_Z, tag or T(views)[2:], s=s, slicker=slicker)
    bowl("Grandfather", "rgva")
    bowl("Substrate", "rgvabc", s=0.62, slicker=True)
    # in the row until she lifts it: "She bent down. She picked up the bowl in both hands"
    # (ch20 n51, 7:10) — st_marit is the arrival and 6:59 up to that line; the views after
    # (salty_tome_gather_held on) do not have it
    bowl("Marit", "", tag="st_marit")
    bowl("Roy", "rgv")
    gx_, gy_ = CR_X + spots["Grandfather"][0], CR_Y + spots["Grandfather"][1]
    make_blob("Ch21_Bowl_Wrapped" + T("bc"), (gx_, gy_, CR_Z + 0.085), 0.135, (0.84, 0.80, 0.70, 1.0), noise=0.10, seed=4, squash=0.62)
    # "He set the cedar on the crate beside the bowls, at the center"
    make_lathe("Ch20_Cedar_Bell" + T("rgv"), (CR_X + 0.005, CR_Y - 0.012, CR_Z),
               [(0.0, 0.0), (0.032, 0.0), (0.030, 0.018), (0.020, 0.048), (0.012, 0.064), (0.0, 0.070)], cedar, segments=12)
    # (pass 604) TEM'S BOX, open on the asphalt beside the crate: "She lifted out the wooden
    # box with the four bowls. She brought the box to the milk crate. She knelt" (ch20 n12).
    # The bakery's box (build_hans_bakery_back_kitchen Table_Box: 0.50 x 0.32 x 0.20, its
    # wood and brass), the lid stood open on its hinge side. Nobody is said to move it
    # before the crowd goes: r, g, v.
    WB = T("rgv")
    wbx, wby = -1.13, 11.58
    box_wood, box_dk, box_brass = (0.52, 0.40, 0.28, 1.0), (0.40, 0.30, 0.20, 1.0), (0.62, 0.52, 0.30, 1.0)
    make_box("Wall_Box_Floor" + WB, (wbx, wby, 0.012), (0.32, 0.50, 0.024), box_dk)
    for e in (-1, 1):
        make_box(f"Wall_Box_Side_X{e:+d}" + WB, (wbx + e * 0.152, wby, 0.10), (0.016, 0.50, 0.20), box_wood)
        make_box(f"Wall_Box_Side_Y{e:+d}" + WB, (wbx, wby + e * 0.242, 0.10), (0.288, 0.016, 0.20), box_wood)
        make_box(f"Wall_Box_Handle_Y{e:+d}" + WB, (wbx, wby + e * 0.254, 0.13), (0.12, 0.008, 0.022), box_dk)
    make_box("Wall_Box_Lid" + WB, (wbx + 0.172, wby, 0.20 + 0.1675), (0.024, 0.515, 0.335), box_dk)
    make_box("Wall_Box_Clasp" + WB, (wbx - 0.164, wby, 0.165), (0.008, 0.045, 0.040), box_brass)
    # "He had Olaus's bowl in the canvas bag at his feet at the wall"
    make_box("Wall_Canvas_Bag" + T("ab"), (0.35, 11.64, 0.14), (0.34, 0.18, 0.28), (0.62, 0.58, 0.48, 1.0))
    make_box("Wall_Canvas_Bag_Strap" + T("ab"), (0.35, 11.64, 0.30), (0.04, 0.20, 0.04), (0.50, 0.46, 0.38, 1.0))
    # ── Petra's thermos and the four mugs, on the asphalt by the dumpster ──
    tm = T("rgvab")
    make_cyl("Alley_Thermos" + tm, (1.22, 9.92, 0.14), 0.050, 0.28, (0.16, 0.30, 0.24, 1.0), segments=12)
    make_cyl("Alley_Thermos_Cap" + tm, (1.22, 9.92, 0.305), 0.042, 0.05, (0.70, 0.72, 0.74, 1.0), segments=12)
    make_box("Alley_Thermos_Handle" + tm, (1.282, 9.92, 0.17), (0.024, 0.026, 0.14), COL_BLACK)
    for k, (mx, my, col) in enumerate(((1.02, 9.80, (0.86, 0.84, 0.78, 1.0)), (1.14, 9.70, (0.30, 0.42, 0.56, 1.0)),
                                       (1.34, 9.74, (0.86, 0.84, 0.78, 1.0)), (1.42, 9.90, (0.62, 0.34, 0.26, 1.0)))):
        make_cyl(f"Alley_Mug_{k}" + tm, (mx, my, 0.045), 0.040, 0.09, col, segments=12)
        make_box(f"Alley_Mug_{k}_Ear" + tm, (mx, my - 0.048, 0.045), (0.012, 0.022, 0.05), col)
    # ── "a basket of brioche Hans had baked yesterday and a basket of the morning's rye" ──
    wicker = (0.62, 0.48, 0.28, 1.0); cloth = (0.90, 0.88, 0.82, 1.0)
    tb = T("va")
    make_cyl("Alley_Basket_Brioche" + tb, (1.10, 10.62, 0.37), 0.15, 0.10, wicker, segments=14)
    make_box("Alley_Basket_Brioche_Cloth" + tb, (1.10, 10.62, 0.424), (0.22, 0.22, 0.008), cloth)
    for k, (ox, oy) in enumerate(((-0.055, -0.05), (0.06, -0.04), (-0.05, 0.06), (0.055, 0.065))):
        make_blob(f"Alley_Brioche_{k}" + T("v"), (1.10 + ox, 10.62 + oy, 0.462), 0.052, (0.80, 0.58, 0.26, 1.0),
                  noise=0.06, seed=k + 3, squash=0.75)
    make_cyl("Alley_Basket_Rye" + tb, (0.98, 10.16, 0.05), 0.16, 0.10, wicker, segments=14)
    make_box("Alley_Basket_Rye_Cloth" + tb, (0.98, 10.16, 0.104), (0.24, 0.24, 0.008), cloth)
    for k, (ox, oy) in enumerate(((-0.06, 0.0), (0.06, -0.03), (0.0, 0.07))):
        make_blob(f"Alley_Rye_Loaf_{k}" + T("v"), (0.98 + ox, 10.16 + oy, 0.150), 0.060, (0.40, 0.27, 0.17, 1.0),
                  noise=0.06, seed=k + 11, squash=0.70)
    # ── THE STREET PAST THE ENTRANCE (every crowd view; the views strip the street's two box
    #    cars). Noses north along the near curb: the wagon's tail at the alley's mouth. ──
    sx = -9.20
    with _tagged("rgvabc"):
        VEH.make_car("St_TruckA", sx, 18.6, 5.2, (0.52, 0.50, 0.46, 1.0), pickup=True, along="Y")
        VEH.make_car("St_Wagon", sx, 13.3, 4.4, (0.26, 0.34, 0.32, 1.0), hatch=True, along="Y")
        VEH.make_car("St_TruckB", sx, 7.9, 5.2, (0.16, 0.20, 0.30, 1.0), pickup=True, along="Y")
    # Hans's van: a cab, a cargo box open at the back (floor, sides, roof), the rear shut until
    # 11:30, then "the van's open back door" and the baskets "in stacks", the rye "wrapped in linen
    # on the wooden tray Greta used for transit"
    cream = (0.86, 0.82, 0.72, 1.0); vdark = (0.10, 0.11, 0.13, 1.0)
    vy, tv = 2.6, T("gvabc")
    tail = vy - 2.2
    make_box("St_Van_Floor" + tv, (sx, vy - 0.55, 0.50), (1.90, 3.30, 0.16), cream)
    make_box("St_Van_Roof" + tv, (sx, vy - 0.55, 2.00), (1.90, 3.30, 0.08), cream)
    for sg, nm in ((-1, "W"), (1, "E")):
        make_box(f"St_Van_Side_{nm}" + tv, (sx + sg * 0.93, vy - 0.55, 1.27), (0.04, 3.30, 1.38), cream)
        make_box(f"St_Van_Side_{nm}_Stripe" + tv, (sx + sg * 0.952, vy - 0.55, 1.20), (0.006, 2.80, 0.22), (0.46, 0.30, 0.20, 1.0))
        for k, wy in enumerate((vy + 1.45, vy - 1.45)):
            make_cyl(f"St_Van_Wheel_{nm}_{k}" + tv, (sx + sg * 0.86, wy, 0.36), 0.36, 0.24, (0.16, 0.16, 0.17, 1.0), axis='X', segments=12)
        make_box(f"St_Van_Cab_Glass_{nm}" + tv, (sx + sg * 0.952, vy + 1.45, 1.52), (0.006, 0.50, 0.46), vdark)
    make_box("St_Van_Bulkhead" + tv, (sx, vy + 1.08, 1.27), (1.82, 0.04, 1.38), cream)
    make_box("St_Van_Cab" + tv, (sx, vy + 1.45, 1.22), (1.90, 0.70, 1.60), cream)
    make_box("St_Van_Hood" + tv, (sx, vy + 2.05, 0.80), (1.86, 0.50, 0.76), cream)
    make_box("St_Van_Windshield" + tv, (sx, vy + 1.806, 1.56), (1.66, 0.012, 0.56), vdark)
    make_box("St_Van_Bumper" + tv, (sx, vy + 2.33, 0.52), (1.86, 0.06, 0.18), (0.30, 0.30, 0.32, 1.0))
    make_box("St_Van_Rear_Shut" + T("gvab"), (sx, tail - 0.02, 1.27), (1.82, 0.04, 1.38), cream)
    tc = T("c")
    for sg, nm in ((-1, "W"), (1, "E")):
        make_box(f"St_Van_Rear_Leaf_{nm}" + tc, (sx + sg * 0.93, tail - 0.47, 1.27), (0.04, 0.90, 1.38), cream)
    for k, (ox, n) in enumerate(((-0.52, 3), (-0.16, 2))):
        for j in range(n):
            make_cyl(f"St_Van_Basket_{k}_{j}" + tc, (sx + ox, tail + 0.30, 0.63 + j * 0.10), 0.15, 0.10, wicker, segments=14)
    make_box("St_Van_Rye_Tray" + tc, (sx + 0.30, tail + 0.30, 0.595), (0.50, 0.36, 0.03), (0.50, 0.38, 0.24, 1.0))
    for k in range(4):
        make_blob(f"St_Van_Rye_Loaf_{k}" + tc, (sx + 0.15 + (k % 2) * 0.30, tail + 0.21 + (k // 2) * 0.18, 0.66), 0.075,
                  (0.84, 0.80, 0.70, 1.0), noise=0.06, seed=k + 21, squash=0.62)
    # either side of the open back, so the tray shows between them from the sidewalk behind
    stand("Vw_Greta", sx - 0.55, tail - 0.70, 1.64, (0.52, 0.30, 0.30, 1.0), blond, "c", heading=0.25, arms="front")
    stand("Vw_Hans", sx + 0.65, tail - 0.90, 1.82, (0.76, 0.74, 0.70, 1.0), grey, "c", heading=-0.35, arms="front")
    # every group this function used must be in the engine's table, or its parts would be
    # in EVERY view of the set (a crowd in the alley of ch14)
    gd = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "scripts", "vn", "Background3D.gd"))
    src = open(gd, encoding="utf-8").read()
    # (pass 604: the list may run on past these — a view's twins join its groups)
    for m in sorted(used):
        if len(m) > 1:
            want = '"st_%s": [%s' % (m, ", ".join('"%s"' % VIEW[ch] for ch in m))
            assert want in src, "Background3D.VIEW_GROUPS lacks %s" % want
    for want in ('"st_g": ["salty_tome_gather", "salty_tome_gather_held"]', '"st_marit": ["salty_tome_arrive", "salty_tome_arrive_bowls", "salty_tome_gather"]'):
        assert want in src, "Background3D.VIEW_GROUPS lacks %s" % want


def build_browsing_floor_2026_10():
    """THE BROWSING FLOOR (2026-10-21, the Deck: "poorly arranged"). The shop
    floor held one gondola and a band of bare boards between it and the N
    shelves — a used bookshop with nothing to browse in its middle. A
    display table there, books face-up in staggered stacks with a few stood
    open on easels (the ones Petra is pushing this week), and by the entry
    lane a rack of the literary journals — the store's "large section of
    literary journals sent in from all over the world". Aisles stay >= 0.8 m."""
    import random as _r
    rnd = _r.Random(41)
    tx, ty = -0.40, 4.45
    make_box("Display_Table_Top", (tx, ty, 0.76), (1.70, 0.90, 0.05), COL_WOOD)
    make_box("Display_Table_Apron", (tx, ty, 0.69), (1.60, 0.80, 0.09), COL_WOOD_DK)
    for li, (lx, ly) in enumerate(((-0.78, -0.38), (0.78, -0.38), (-0.78, 0.38), (0.78, 0.38))):
        make_box(f"Display_Table_Leg_{li}", (tx + lx, ty + ly, 0.3225), (0.06, 0.06, 0.645), COL_WOOD_DK)
    k = 0
    for gx in (-0.55, -0.18, 0.19, 0.56):
        for gy in (-0.20, 0.20):
            n = rnd.choice((1, 2, 3, 4))
            z = 0.785
            for j in range(n):
                hgt = rnd.choice((0.025, 0.03, 0.04))
                make_box(f"Display_Book_{k}_{j}", (tx + gx + rnd.uniform(-0.02, 0.02), ty + gy + rnd.uniform(-0.02, 0.02), z + hgt / 2.0),
                         (0.17, 0.24, hgt), BOOK_SPINES[(k * 3 + j) % len(BOOK_SPINES)])
                z += hgt
            k += 1
    for ei, ex in enumerate((-0.70, 0.30)):   # two stood up on little wire easels
        make_box(f"Display_Easel_Book_{ei}", (tx + ex, ty + 0.36, 0.91), (0.17, 0.03, 0.24), BOOK_SPINES[(ei * 5 + 2) % len(BOOK_SPINES)])
        make_box(f"Display_Easel_Book_{ei}_Stand", (tx + ex, ty + 0.40, 0.84), (0.10, 0.06, 0.12), COL_BLACK)
    # the journals rack: a slanted three-tier magazine stand past the
    # counter's N end, facing the shop (by the entry lane it stood in the
    # establish's foreground, 1.5 m off the lens)
    rx, ry = 1.50, 4.55
    for sx in (-0.50, 0.50):
        make_box(f"Journal_Rack_Side_{sx:+.1f}", (rx + sx, ry, 0.65), (0.04, 0.40, 1.30), COL_WOOD_DK)
    for ti, tz in enumerate((0.35, 0.75, 1.15)):
        make_box(f"Journal_Rack_Shelf_{ti}", (rx, ry, tz), (0.96, 0.36, 0.03), COL_WOOD)
        make_box(f"Journal_Rack_Lip_{ti}", (rx, ry - 0.17, tz + 0.04), (0.96, 0.02, 0.06), COL_WOOD)
        for mi in range(4):
            make_rot_box(f"Journal_{ti}_{mi}", (rx - 0.33 + mi * 0.22, ry + 0.02, tz + 0.15), (0.20, 0.012, 0.27),
                         BOOK_SPINES[(ti * 4 + mi + 1) % len(BOOK_SPINES)], pitch=-0.25)


def build_front_half_2026_11():
    """THE FRONT HALF (pass 479). The shop ran 6 m deep, an office of a
    shop; it runs 12 m now (FRONT_Y). What a small-town second-hand shop
    keeps between its door and its counter: the walls shelved to the
    ceiling line both sides, a DISPLAY in each front window ("Petra was at
    the bookstore window, putting a book on the display" — books stood on
    little stands, a stack, the light on them), the new-arrivals shelf in
    the entry where everyone stops (pass 576: it was a table; the text has
    a shelf, and a small table by the window display, and a children's
    section with a carpet), a spinner of paperbacks and a bargain
    cart, an umbrella stand and a mat at the door for the coast's weather,
    three more pendants down the length. Lanes kept ~1 m+ between fixtures.
    NEXT: section boards with their names (the store's own categories, if
    the text gives them); a ladder rail along the front shelves; the
    building's upper floors seen from Hemlock (Lena's and Petra's
    apartments are above the shop)."""
    import random as _r
    rnd = _r.Random(479)
    fy = FRONT_Y
    make_bookshelf("Shelf_W_Front", (-ROOM_W/2.0+0.22, fy + 3.0, 0.0), run_len=5.2, height=2.4, axis='Y', front_sign=+1)
    make_bookshelf("Shelf_E_Front", (+ROOM_W/2.0-0.22, fy + 2.6, 0.0), run_len=4.4, height=2.4, axis='Y', front_sign=-1)
    # the window displays: a low platform inside each front window
    for side, wx in (("W", -2.5), ("E", 2.5)):
        make_box(f"Window_Display_{side}", (wx, fy + 0.55, 0.25), (2.2, 0.70, 0.50), COL_WOOD_DK)
        make_box(f"Window_Display_{side}_Cloth", (wx, fy + 0.55, 0.505), (2.1, 0.62, 0.01), (0.46, 0.22, 0.18, 1.0) if side == "W" else (0.22, 0.30, 0.36, 1.0))
        for k, bx in enumerate((-0.80, -0.38, 0.05, 0.48, 0.86)):
            if side == "W" and k >= 3:       # the cat's end of the display
                continue
            col = BOOK_SPINES[(k * 3 + (1 if side == "E" else 0)) % len(BOOK_SPINES)]
            if k == 2:                       # a stack in the middle
                z = 0.51
                for j in range(3):
                    make_box(f"Window_Display_{side}_Stack_{j}", (wx + bx, fy + 0.62, z + 0.02), (0.18, 0.25, 0.04), BOOK_SPINES[(j + 5) % len(BOOK_SPINES)])
                    z += 0.04
                continue
            make_box(f"Window_Display_{side}_Book_{k}", (wx + bx, fy + 0.50, 0.65), (0.17, 0.03, 0.26), col)
            make_box(f"Window_Display_{side}_Stand_{k}", (wx + bx, fy + 0.55, 0.555), (0.10, 0.08, 0.09), COL_BLACK)
    # PETRA'S CAT in the west display (ch8: "the cat ... was on the small
    # wool pillow in the front-window display where she always was"; "The
    # cat in the front window opened one eye and looked at Tem"). ch14's
    # morning has her on the kitchenette chair (Cat_Loaf); the ch8 kitchenette
    # view (salty_tome_kitchenette_monday) strips that one.
    from _props.creatures import make_cat
    make_box("WindowCat_Pillow", (-1.84, fy + 0.58, 0.535), (0.42, 0.40, 0.05), (0.66, 0.58, 0.46, 1.0))
    make_box("WindowCat_Pillow_Welt", (-1.84, fy + 0.58, 0.535), (0.44, 0.42, 0.012), (0.54, 0.46, 0.36, 1.0))
    make_cat("WindowCat_Loaf", -1.84, fy + 0.58, 0.56, heading='+Y', pose='loaf', scale=1.05)
    # (pass 576) THE NEW-ARRIVALS SHELF, by the text. Pass 479 put a
    # "new-arrivals table" in the entry; ch8_monday has "Edgar bought a book
    # from the new-arrivals shelf" (n61) and Roy "walked the new-arrivals
    # shelf, picking up two books and putting them down" (n99). A low
    # freestanding case in the entry, its face to the door, low enough that
    # the shop reads over it from the door (1.15 m).
    make_bookshelf("New_Arrivals_Shelf", (0.0, fy + 2.9, 0.0), run_len=1.80, height=1.15, depth=0.34, shelves=3, axis='X', front_sign=-1)
    # a few stood face-out on its top, the week's best
    for fi, fx in enumerate((-0.66, -0.26, 0.14)):
        make_rot_box(f"New_Arrivals_Shelf_Faceout_{fi}", (fx, fy + 2.93, 1.18 + 0.118), (0.16, 0.022, 0.235),
                     BOOK_SPINES[(fi * 4 + 2) % len(BOOK_SPINES)], pitch=-0.16)
        make_box(f"New_Arrivals_Shelf_Faceout_{fi}_Stand", (fx, fy + 2.99, 1.18 + 0.045), (0.09, 0.07, 0.09), COL_BLACK)
    # "He picked up the picture book the girl had not been allowed to take
    # and looked at the cover and put it down" (n100): the third of the
    # three, left on the shelf's end on the way out (Monday's shop only).
    make_rot_box("Picture_Book_Third__st_monday", (0.62, fy + 2.88, 1.18 + 0.009), (0.26, 0.21, 0.014), (0.86, 0.66, 0.22, 1.0), yaw=0.22)
    make_rot_box("Picture_Book_Third_Art__st_monday", (0.62, fy + 2.88, 1.18 + 0.017), (0.20, 0.15, 0.002), (0.24, 0.46, 0.62, 1.0), yaw=0.22)
    # THE SMALL TABLE BY THE WINDOW DISPLAY: "He set the wax canvas coat on
    # the small table by the window display" (ch8_monday n99); "She set the
    # tote bag on the table by the window display" (ch8_aria n66). Just
    # inside the east display, on the way from the door to the counter;
    # its top kept mostly clear, because people set things down on it.
    wtx, wty = 1.75, fy + 1.32
    make_box("Window_Table_Top", (wtx, wty, 0.71), (0.72, 0.48, 0.035), COL_WOOD)
    make_box("Window_Table_Apron", (wtx, wty, 0.655), (0.62, 0.38, 0.075), COL_WOOD_DK)
    for li, (lx, ly) in enumerate(((-0.31, -0.19), (0.31, -0.19), (-0.31, 0.19), (0.31, 0.19))):
        make_box(f"Window_Table_Leg_{li}", (wtx + lx, wty + ly, 0.309), (0.045, 0.045, 0.618), COL_WOOD_DK)
    for j, hgt in enumerate((0.03, 0.025)):
        make_rot_box(f"Window_Table_Book_{j}", (wtx + 0.22, wty + 0.08, 0.7275 + sum((0.03, 0.025)[:j]) + hgt / 2.0), (0.16, 0.23, hgt),
                     BOOK_SPINES[(j * 3 + 1) % len(BOOK_SPINES)], yaw=0.10 * (j + 1))
    # (pass 589) WHAT IS SET DOWN ON IT. Roy's coat from n99 to "He picked the
    # wax canvas off the table" (ch8_monday n135); Petra's tote from ch8_aria n66.
    wax, wax_dk = (0.56, 0.47, 0.30, 1.0), (0.46, 0.38, 0.24, 1.0)
    CT = "__salty_tome_interior_coat"
    tz = 0.7275
    make_chamfer_box("Window_Table_Coat" + CT, (wtx - 0.13, wty - 0.02, tz + 0.035), (0.44, 0.34, 0.07), wax, chamfer=0.02)
    make_chamfer_box("Window_Table_Coat_Fold" + CT, (wtx - 0.10, wty - 0.03, tz + 0.092), (0.36, 0.27, 0.045), wax_dk, chamfer=0.015)
    make_rot_box("Window_Table_Coat_Collar" + CT, (wtx - 0.06, wty + 0.09, tz + 0.122), (0.24, 0.06, 0.02), wax, yaw=0.12)
    make_box("Window_Table_Coat_Sleeve" + CT, (wtx - 0.365, wty - 0.04, tz - 0.115), (0.03, 0.11, 0.30), wax_dk)
    TT = "__salty_tome_interior_aria_tote"
    canvas = (0.78, 0.74, 0.62, 1.0)
    make_chamfer_box("Window_Table_Tote" + TT, (wtx - 0.14, wty - 0.02, tz + 0.13), (0.30, 0.12, 0.26), canvas, chamfer=0.02)
    make_box("Window_Table_Tote_Papers" + TT, (wtx - 0.14, wty - 0.02, tz + 0.268), (0.24, 0.07, 0.016), (0.90, 0.88, 0.80, 1.0))
    for hi, hy in enumerate((-0.062, 0.062)):
        make_tube("Window_Table_Tote_Strap_%d" % hi + TT, [(wtx - 0.22, wty - 0.02 + hy, tz + 0.255), (wtx - 0.19, wty - 0.02 + hy, tz + 0.33),
                                                             (wtx - 0.09, wty - 0.02 + hy, tz + 0.33), (wtx - 0.06, wty - 0.02 + hy, tz + 0.255)],
                  0.008, (0.62, 0.56, 0.42, 1.0), segments=5)
    # THE CHILDREN'S SECTION: "She walked the woman to the children's
    # section and they looked together. The girl pulled three books off the
    # shelf and sat down on the carpet with all three open in front of her"
    # (ch8_monday n65-66); "take your time, the carpet's clean". A low case
    # of picture books a four-year-old can reach, across a carpet from the
    # east wall's shelves, a floor cushion on it.
    ccx, ccy = 2.72, fy + 2.95
    make_box("Childrens_Carpet", (ccx, ccy, 0.008), (1.50, 1.70, 0.016), (0.24, 0.42, 0.44, 1.0))
    make_box("Childrens_Carpet_Border", (ccx, ccy, 0.0165), (1.30, 1.50, 0.003), (0.72, 0.60, 0.34, 1.0))
    make_box("Childrens_Carpet_Field", (ccx, ccy, 0.0185), (1.18, 1.38, 0.003), (0.26, 0.46, 0.48, 1.0))
    lcx, lcy = 2.93, fy + 1.98          # the low case, its face north to the carpet
    make_box("Childrens_Case_Back", (lcx, lcy - 0.14, 0.40), (1.30, 0.02, 0.80), COL_WOOD)
    for sgn in (-1, +1):
        make_box(f"Childrens_Case_Side_{sgn:+d}", (lcx + sgn * 0.64, lcy, 0.40), (0.03, 0.30, 0.80), COL_WOOD)
    make_box("Childrens_Case_Top", (lcx, lcy, 0.815), (1.34, 0.32, 0.03), COL_WOOD)
    picture = [(0.86, 0.30, 0.22, 1.0), (0.94, 0.76, 0.24, 1.0), (0.26, 0.56, 0.70, 1.0), (0.36, 0.62, 0.36, 1.0),
               (0.90, 0.52, 0.20, 1.0), (0.56, 0.34, 0.62, 1.0), (0.92, 0.88, 0.80, 1.0), (0.20, 0.36, 0.56, 1.0)]
    for sh, sz in enumerate((0.06, 0.43)):
        make_box(f"Childrens_Case_Shelf_{sh}", (lcx, lcy, sz), (1.25, 0.29, 0.025), COL_WOOD)
        x = lcx - 0.60
        bi = 0
        while x < lcx + 0.585:
            w = (0.012, 0.016, 0.010, 0.020, 0.014)[(sh * 2 + bi) % 5]     # picture books: thin, tall, bright
            bh = (0.30, 0.26, 0.33, 0.28, 0.31)[(sh + bi * 3) % 5]
            make_box(f"Childrens_Case_Book_{sh}_{bi}", (x + w / 2.0, lcy + 0.02, sz + 0.0125 + bh / 2.0), (w, 0.23, bh), picture[(sh * 3 + bi * 5) % len(picture)])
            x += w + 0.004
            bi += 1
    for fi, fx in enumerate((-0.40, 0.02, 0.42)):                           # three stood face-out on the top
        make_rot_box(f"Childrens_Case_Faceout_{fi}", (lcx + fx, lcy - 0.04, 0.83 + 0.135), (0.24, 0.016, 0.27), picture[(fi * 3 + 1) % len(picture)], pitch=-0.20)
        make_box(f"Childrens_Case_Faceout_{fi}_Art", (lcx + fx, lcy - 0.028, 0.83 + 0.150), (0.17, 0.003, 0.15), picture[(fi * 3 + 4) % len(picture)])
    make_chamfer_box("Childrens_Cushion", (ccx - 0.28, ccy + 0.34, 0.02 + 0.055), (0.46, 0.46, 0.11), (0.84, 0.58, 0.26, 1.0), chamfer=0.04)
    make_chamfer_box("Childrens_Stool", (ccx + 0.42, ccy - 0.30, 0.02 + 0.13), (0.30, 0.30, 0.26), COL_WOOD, chamfer=0.02)
    # a spinner of paperbacks and a bargain cart either side of the lane
    sx, sy = 2.35, fy + 4.6
    make_cyl("Spinner_Base", (sx, sy, 0.03), 0.28, 0.06, COL_BLACK, segments=12)
    make_cyl("Spinner_Post", (sx, sy, 0.85), 0.025, 1.60, COL_BLACK, segments=8)
    for ti, tz in enumerate((0.45, 0.85, 1.25)):
        make_cyl(f"Spinner_Tier_{ti}", (sx, sy, tz), 0.26, 0.30, (0.30, 0.30, 0.32, 1.0), segments=8)
        for bi in range(8):
            a = bi * math.pi / 4.0
            make_rot_box(f"Spinner_Book_{ti}_{bi}", (sx + 0.272 * math.cos(a), sy + 0.272 * math.sin(a), tz + 0.02), (0.11, 0.02, 0.17),
                         BOOK_SPINES[(ti * 8 + bi) % len(BOOK_SPINES)], yaw=a + math.pi / 2.0)
    cx, cy = -2.35, fy + 4.6
    make_box("Bargain_Cart_Body", (cx, cy, 0.62), (0.95, 0.48, 0.30), COL_WOOD)
    make_box("Bargain_Cart_Shelf", (cx, cy, 0.22), (0.74, 0.30, 0.03), COL_WOOD_DK)   # between the legs, not through them
    for wi, (wx_, wy_) in enumerate(((-0.40, -0.18), (0.40, -0.18), (-0.40, 0.18), (0.40, 0.18))):
        make_box(f"Bargain_Cart_Leg_{wi}", (cx + wx_, cy + wy_, 0.29), (0.04, 0.04, 0.46), COL_WOOD_DK)
        make_cyl(f"Bargain_Cart_Wheel_{wi}", (cx + wx_, cy + wy_, 0.04), 0.04, 0.03, COL_BLACK, axis='X', segments=8)
    for bi in range(9):
        make_rot_box(f"Bargain_Book_{bi}", (cx - 0.40 + bi * 0.10, cy, 0.86), (0.03, 0.18, 0.21), BOOK_SPINES[(bi * 2 + 1) % len(BOOK_SPINES)], roll=0.0, pitch=0.12)
    # the coast's weather at the door: a mat, an umbrella stand
    make_box("Door_Mat", (0.0, fy + 0.70, 0.006), (1.20, 0.70, 0.012), (0.26, 0.22, 0.18, 1.0))
    # (between the west display, which ends at x -1.40, and the door casing at -1.08)
    ux0, uy0 = -1.24, fy + 0.40
    make_cyl("Umbrella_Stand", (ux0, uy0, 0.25), 0.13, 0.50, (0.36, 0.34, 0.30, 1.0), segments=12)
    for ui, (ux, uy, uc) in enumerate(((-0.04, 0.02, (0.16, 0.20, 0.30, 1.0)), (0.05, -0.03, (0.30, 0.12, 0.12, 1.0)))):
        make_cyl(f"Umbrella_{ui}", (ux0 + ux, uy0 + uy, 0.58), 0.035, 0.66, uc, segments=8)
        make_tube(f"Umbrella_{ui}_Handle", [(ux0 + ux, uy0 + uy, 0.91), (ux0 + ux, uy0 + uy, 0.99), (ux0 + ux, uy0 + uy + 0.06, 1.02)],
                  0.012, (0.30, 0.22, 0.14, 1.0), segments=6)
    # the light down the length: three more pendants over the front half
    for pi, px in enumerate([-2.4, 0.0, +2.4]):
        make_cyl(f"Pendant_Front_Cord_{pi}", (px, fy + 3.0, CEIL-0.25), 0.01, 0.50, COL_BLACK)
        make_cyl(f"Pendant_Front_Shade_{pi}", (px, fy + 3.0, CEIL-0.57), 0.14, 0.14, COL_BRASS, segments=12)
        make_cyl(f"Pendant_Front_Bulb_{pi}", (px, fy + 3.0, CEIL-0.67), 0.05, 0.06, COL_LAMP, segments=8)


def build_shop_door_2026_11():
    """THE DOOR (pass 479). "She looked at the bell over the door for a long
    count"; "She came in at the bell"; "The bell rang as she came in" — and
    the shop front was a 2 m hole in the wall under the bell, no door in it.
    A shop door of the kind the bell is hung for: a glazed wood leaf hinged
    on the west mullion, swinging in under the bell's spring arm (its latch
    stile passes the bell at about twenty degrees open), a brass push bar
    across the glass on the inside, glazed sidelights over kick panels
    either side, the frame and the inside casing. The glass is faint
    (LocaleGlass) so Hemlock shows through it.
    NEXT: the reversed gilt name on the door glass; an OPEN card on a cord."""
    fy = FRONT_Y
    wood, wood_lt = COL_WOOD_DK, COL_WOOD
    glass = (0.80, 0.86, 0.88, 0.22)
    brass = COL_BRASS
    # the frame in the opening (x -1..1, to the header at 2.20)
    for s, nm in ((-1, "W"), (1, "E")):
        make_box(f"ShopDoor_Jamb_{nm}", (s * 0.97, fy, 1.10), (0.06, 0.20, 2.20), wood)
        make_box(f"ShopDoor_Mullion_{nm}", (s * 0.50, fy, 1.07), (0.06, 0.12, 2.14), wood)
        cx = s * 0.735
        make_box(f"ShopDoor_Kick_{nm}", (cx, fy, 0.225), (0.41, 0.06, 0.45), wood)
        make_box(f"ShopDoor_Kick_{nm}_Field", (cx, fy + 0.035, 0.225), (0.31, 0.010, 0.33), wood_lt)
        make_box(f"ShopDoor_Sill_{nm}", (cx, fy, 0.475), (0.41, 0.10, 0.05), wood)
        make_box(f"ShopDoor_Sidelight_{nm}", (cx, fy, 1.32), (0.41, 0.008, 1.64), glass)
    make_box("ShopDoor_Head", (0.0, fy, 2.17), (1.88, 0.20, 0.06), wood)
    # the leaf, shut: stiles, rails, the light between them
    lz = 0.01
    for s, nm in ((-1, "Hinge"), (1, "Latch")):
        make_box(f"ShopDoor_Leaf_Stile_{nm}", (s * 0.415, fy, lz + 1.055), (0.10, 0.045, 2.11), wood)
    make_box("ShopDoor_Leaf_Rail_Top", (0.0, fy, lz + 2.055), (0.73, 0.045, 0.11), wood)
    make_box("ShopDoor_Leaf_Rail_Bottom", (0.0, fy, lz + 0.165), (0.73, 0.045, 0.33), wood)
    make_box("ShopDoor_Leaf_Rail_Bottom_Field", (0.0, fy + 0.0275, lz + 0.165), (0.60, 0.010, 0.22), wood_lt)
    make_box("ShopDoor_Leaf_Light", (0.0, fy, lz + 1.165), (0.73, 0.008, 1.67), glass)
    # inside: the push bar across the glass on two standoffs, the thumb-turn
    make_box("ShopDoor_PushBar", (0.0, fy + 0.075, 1.05), (0.84, 0.024, 0.024), brass)
    for s, nm in ((-1, "W"), (1, "E")):     # standoffs on the stiles, not on the glass
        make_box(f"ShopDoor_PushBar_Post_{nm}", (s * 0.40, fy + 0.045, 1.05), (0.020, 0.045, 0.020), brass)
    make_box("ShopDoor_Lock_Rose", (0.415, fy + 0.0275, 1.22), (0.06, 0.010, 0.10), brass)
    make_box("ShopDoor_Lock_Turn", (0.415, fy + 0.040, 1.24), (0.014, 0.016, 0.040), brass)
    for k, zz in enumerate((0.22, 1.06, 1.90)):
        make_box(f"ShopDoor_Hinge_{k}", (-0.462, fy + 0.0255, zz), (0.016, 0.006, 0.10), (0.50, 0.48, 0.44, 1.0))
    # outside: the pull handle on the latch stile
    make_box("ShopDoor_Pull", (0.415, fy - 0.075, 1.05), (0.024, 0.024, 0.34), brass)
    for k, zz in enumerate((0.90, 1.20)):
        make_box(f"ShopDoor_Pull_Post_{k}", (0.415, fy - 0.045, zz), (0.020, 0.045, 0.020), brass)
    # the inside casing round the opening, on the wall's face
    cy = fy + 0.10 + 0.007
    for s, nm in ((-1, "W"), (1, "E")):
        make_box(f"ShopDoor_Casing_{nm}", (s * 1.04, cy, 1.145), (0.08, 0.014, 2.29), wood)
    make_box("ShopDoor_Casing_Head", (0.0, cy, 2.245), (2.16, 0.014, 0.09), wood)
    # (pass 576) THE DOOR SIGN: "She opened the front at nine. She turned the
    # CLOSED sign" (ch8_monday n59). A card on a cord inside the door's
    # light, hung from a hook on the top rail; the lettering is two Label3Ds
    # in the .tscn — OPEN to the street, CLOSED on the face the shop sees.
    # Monday's shop only: no other chapter says which way it hangs.
    tg = "__st_monday"     # (pass 589) Monday's shop in all its states (the view has twins now)
    sy_, sz_ = fy + 0.034, 1.50
    make_box("ShopDoor_Sign_Hook" + tg, (0.0, fy + 0.0315, 2.03), (0.022, 0.018, 0.022), brass)
    make_tube("ShopDoor_Sign_Cord" + tg, [(-0.12, sy_, sz_ + 0.075), (0.0, sy_, 2.03), (0.12, sy_, sz_ + 0.075)], 0.0025, (0.82, 0.78, 0.68, 1.0), segments=4)
    make_box("ShopDoor_Sign_Card" + tg, (0.0, sy_, sz_), (0.30, 0.006, 0.16), (0.93, 0.90, 0.82, 1.0))
    for k, (bx_, bz_, bw_, bh_) in enumerate(((0.0, 0.074, 0.29, 0.006), (0.0, -0.074, 0.29, 0.006), (-0.143, 0.0, 0.006, 0.15), (0.143, 0.0, 0.006, 0.15))):
        make_box(f"ShopDoor_Sign_Card_Rule_{k}" + tg, (bx_, sy_, sz_ + bz_), (bw_, 0.008, bh_), (0.46, 0.16, 0.14, 1.0))


def main():
    clear_scene()
    build_shell()
    build_bookshelves()
    build_rolling_ladder()
    build_sales_counter()
    build_reading_nook()
    build_globe_and_catalog()
    build_browsing_floor_2026_10()
    build_front_half_2026_11()
    build_shop_door_2026_11()
    build_ceiling_and_sign()
    build_decor()
    build_back_annex_2026_08()
    build_office_2026_10()
    build_alley_2026_08()
    build_detail_pass_2026_08()
    build_use_states_2026_08()
    build_beyond_glass_2026_08()
    build_hero_props_2026_09()
    build_alley_2026_09()
    build_alley_2026_10()
    build_vigil_2026_11()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/salty_tome_interior.glb"))
    print(f"\n[build_salty_tome_interior] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
