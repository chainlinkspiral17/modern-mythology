"""Cosmic Comics — back-issue floor — vol6 placement script.

The vol6 showpiece comic shop (heavily used across the volume).
Enriched from a good-but-modest floor (2 comic bins + a spinner + a
register + a slab case + a pegwall + a standee, ~37 calls) to a dense
showpiece: THREE long spine-out comic-bin rows, a SECOND spinner rack,
a north-wall WALL OF BAGGED KEY ISSUES over a shelf of collectible
STATUES, a freestanding glass STATUE TOWER, floor stacks of back-issue
LONGBOXES, an enriched glass sales COUNTER with a grail slab under a
dome, a front WINDOW with a display, a checkerboard TILE floor, a
hanging COSMIC COMICS banner, and more posters. Room: door/S wall at
blender y=0, extends +Y; interior lands at godot -Z. Props kept inside
the 10.0 x 8.0 footprint.

DRAFT 4 (2026-09-18, lore/_VISUAL_PROGRAM.md §3): the spinner pockets
are U-wires, the grail dome is a dome, the bell a bell, the stool and
the new-arrivals table come from the kit, longboxes have lids with a
lip and a label; the shop's first WEAR pass (door→bins→register worn
into the tile, the counter's elbow strip, scuffs along the bin bases,
the stool's ring, tape ghosts on the glass); D3 (switch, the register's
cord, the corner CRT the blue fill has lit since the rig pass — now
built, plugged in, and glowing); D5 (sidewalk, curb, a parked car, a
streetlamp, the storefronts across). The .tscn gains the CRT's glow.

DRAFT 6 (2026-11-28, pass 481) — BUILD BIG, by the text: 16 m deep (it
was 10 x 8 for a floor that holds fifteen people); the counter at the
front east with its staff side (cubby, Rick's Sentinel shelf, the
under-shelf, thermos, bin, the register's cord to the east wall), the
case continuing its line; the new-arrivals wall (build_front_floor_2026_11)
and the indie rack as a double-sided gondola of face-out books on the
front floor; the back-issue rows, the manga wall (6 m), the YA shelf and
the Pokemon endcap in the back half; the office 8 m further back; four
banks of fluorescents; the purple bars only in the morning view
(cosmic_comics_interior_morning); the six keys and the COSMIC tab
hanging from the key in the front door's deadbolt (build_keys_2026_11).
DRAFT 7 targets: the back-issue boxes as boxes (comic-filled longboxes on
the bin tables, the dividers' tabs); the manga wall's spines read as
spines; customers with a pose; the walls less purple-dark (the post
stack + the purple paint read as one colour); the bench by the window in
a frame.

DRAFT 5 targets: the bins as real bins (a front lip, dividers that
read, comics at a lean); the key-wall bags as a lathe-less relief (a
raised rim); statues with a pose each; the pegwall's figures as
silhouettes; the checkerboard worn through at the door; Deck: the
sheet's establish at ten AM (the Galactus bars) and `insert dome`.
"""
import os, sys, math
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import palette as P
from _props.geometry import (clear_scene, make_box, make_chamfer_box, make_cyl, make_lathe,
                             make_tube, make_rot_box, export_glb)
from _props.furniture import make_stool, make_table
from _props.structure import make_floor, make_wall, make_ceiling, make_crown_molding, make_window, make_wall_with_openings
from _props.store_fixtures import make_counter, make_counter_bullnose, make_register
from _props.shelving import make_snack_aisle, make_endcap
from _props.food_service import make_coffee_pots, make_donut_display
from _props.signage import make_hanging_banner
from _props.decor import make_wall_clock, make_floor_plant, make_faded_poster, make_calendar
from _props.safety import make_smoke_detector, make_hvac_vent, make_fluorescent_tube_fixture, make_ceiling_speaker

HERO_COLS = [(0.72, 0.24, 0.22, 1.0), (0.26, 0.36, 0.62, 1.0), (0.30, 0.52, 0.34, 1.0),
             (0.62, 0.52, 0.22, 1.0), (0.52, 0.30, 0.52, 1.0), (0.24, 0.48, 0.56, 1.0)]

def make_mini_statue(prefix, anchor, *, h=0.34, body_col=None, accent_col=None):
    """A small collectible hero statue on a base: base disc + legs +
    torso + head + a raised arm + a cape accent. anchor=(cx, cy, base_z)."""
    body_col = body_col or HERO_COLS[0]
    accent_col = accent_col or (0.86, 0.78, 0.30, 1.0)
    cx, cy, bz = anchor
    make_cyl(f"{prefix}_Base", (cx, cy, bz+0.02), 0.09, 0.04, (0.16, 0.14, 0.18, 1.0), segments=10)
    make_box(f"{prefix}_Legs", (cx, cy, bz+0.04+h*0.22), (0.10, 0.08, h*0.44), body_col)
    make_box(f"{prefix}_Torso", (cx, cy, bz+0.04+h*0.62), (0.14, 0.10, h*0.40), accent_col)
    make_cyl(f"{prefix}_Head", (cx, cy, bz+0.04+h*0.92), 0.045, h*0.20, (0.72, 0.56, 0.46, 1.0), segments=8)
    make_box(f"{prefix}_Arm", (cx+0.10, cy, bz+0.04+h*0.78), (0.05, 0.05, h*0.34), body_col)
    make_box(f"{prefix}_Cape", (cx, cy+0.06, bz+0.04+h*0.60), (0.14, 0.03, h*0.50), body_col)

# DRAFT 6 (2026-11-28, pass 481) — BUILD BIG. It was a 10 x 8 m box for a
# shop with "fifteen people simultaneously" on its floor: the new arrivals,
# the back issues, the manga wall, the Pokemon section, the YA section, the
# bench by the window. A strip-mall bay runs deep: 16 m now, the counter at
# the FRONT ("Maya, at the counter, has the front of the shop"; "She crosses
# to the front"), the back-issue floor behind it, the office at the back.
ROOM_W = 10.0; ROOM_D = 16.0; CEIL = 2.8
# the counter group's move from the back (x 2.5, y 6.5) to the front east
CDX, CDY = 0.7, -2.1
# THE BIN ROWS (y, length, centre x). 2026-10-21, the Deck: "poorly arranged
# and cramped": the three rows stood at y 2.75 / 4.0 / 5.4 with 0.75 m and
# 0.9 m aisles between them — single file, sideways past a customer — and the
# New Arrivals table stood in the door's own lane. 1.4 m aisles now (CLAUDE.md:
# "1.4 m+ between store fixtures"); the back row is shorter so it clears the
# glass case.
ROWS = ((8.40, 5.0, -0.5), (10.30, 5.0, -0.5), (12.20, 5.0, -0.5))   # draft 6: the back-issue floor, the back half
PAL_WALL = {"wall": (0.42, 0.32, 0.46, 1.0), "baseboard": (0.18, 0.12, 0.20, 1.0)}
COL_FLOOR = (0.32, 0.28, 0.32, 1.0); COL_SEAM = (0.18, 0.16, 0.20, 1.0); COL_WOOD = (0.42, 0.30, 0.52, 1.0)
COL_ACCENT = (0.78, 0.42, 0.86, 1.0)

def build_shell():
    make_floor("Floor", (0.0, ROOM_D/2.0, 0.0), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4,
               palette={"vinyl": COL_FLOOR, "seam": COL_SEAM})
    for nm, x, bb in [("Wall_W", -ROOM_W/2.0, +1), ("Wall_E", +ROOM_W/2.0, -1)]:
        make_wall(nm, (x, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y',
                  palette=PAL_WALL, baseboard_face_sign=bb)
    # the back-office doorway is CUT (draft 5, 2026-10-09): it was a dark
    # box on a solid wall behind a solid frame board
    make_wall_with_openings("Wall_N", (0.0, ROOM_D, 0), length=ROOM_W+0.4, height=CEIL, axis='X',
                            palette=PAL_WALL, baseboard_face_sign=-1, openings=[(3.6, 1.025, 0.95, 2.05)])
    make_wall_with_openings("Wall_S_W", (-(ROOM_W/4.0+0.5), 0.0, 0), length=ROOM_W/2.0-1.0, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1, openings=[(-3.0, 1.55, 2.60, 1.50)])   # cut 2026-10-07: its window was a pane on a solid wall
    # the storefront's second display window (draft 5, 2026-10-09): a shop
    # front has glass both sides of its door; this half was solid plaster
    make_wall_with_openings("Wall_S_E", (+(ROOM_W/4.0+0.5), 0.0, 0), length=ROOM_W/2.0-1.0, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1, openings=[(3.0, 1.55, 2.60, 1.50)])
    make_box("Wall_S_AboveDoor", (0.0, 0.0, CEIL-0.30), (2.0, 0.20, 0.60), PAL_WALL["wall"])
    make_ceiling("Ceil", (0.0, ROOM_D/2.0, CEIL), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4)
    for nm, ax, length, wx, wy in [
            ("Crown_W", 'Y', ROOM_D, -ROOM_W/2.0+0.10, ROOM_D/2.0),
            ("Crown_E", 'Y', ROOM_D, +ROOM_W/2.0-0.10, ROOM_D/2.0),
            ("Crown_N", 'X', ROOM_W, 0.0, ROOM_D-0.10),
            ("Crown_S", 'X', ROOM_W, 0.0, +0.10)]:
        make_crown_molding(nm, wall_x=wx, wall_y=wy, length=length, axis=ax, ceil_z=CEIL, palette={"wood": COL_WOOD})

def build_bins():
    # Three long spine-out back-issue bin rows down the floor.
    for ji, (ay, row_w, row_x) in enumerate(ROWS):
        # Row 2 stops short of the register counter's footprint
        # (x 1.3-3.7 at y 6.0-7.0) — it used to run under it.
        make_box(f"Bin_{ji}_Base", (row_x, ay, 0.30), (row_w, 0.50, 0.60), (0.30, 0.22, 0.14, 1.0))
        make_box(f"Bin_{ji}_Label", (row_x, ay-0.26, 0.50), (row_w - 0.4, 0.02, 0.12), (0.86, 0.72, 0.32, 1.0))
        for di in range(11):
            make_box(f"Bin_{ji}_Div_{di}", (row_x - row_w/2.0 + di*(row_w/11.0), ay, 0.66), (0.02, 0.50, 0.12), P.METAL_STEEL)
        for ci in range(20):
            cx_pos = row_x - row_w/2.0 + 0.1 + (ci % 10) * (row_w - 0.2) / 10.0
            cy_off = -0.20 + (ci // 10) * 0.40
            tint = P.SNACK_TINTS[(ji + ci) % len(P.SNACK_TINTS)]
            make_box(f"Bin_{ji}_Comic_{ci}", (cx_pos, ay + cy_off, 0.70), (0.40, 0.04, 0.20), tint)

def build_second_spinner():
    # A second revolving spinner rack on the west floor.
    rx, ry = -1.5, 3.2      # draft 6: the front floor, west of the door's lane
    make_cyl("Spin2_Base", (rx, ry, 0.06), 0.46, 0.12, P.METAL_BLACK, segments=16)
    make_cyl("Spin2_Pole", (rx, ry, 0.98), 0.045, 1.84, P.METAL_STEEL, segments=8)
    for tier, tz in enumerate([0.66, 1.16, 1.66]):
        # (2026-09-22: a tier disc on the pole the pockets hang from — the
        # wire U's hung 20 cm out from the pole on nothing)
        make_cyl(f"Spin2_Tier_{tier}", (rx, ry, tz + 0.15), 0.40, 0.02, P.METAL_STEEL, segments=16)
        for pk in range(6):
            ang = pk * (2.0 * math.pi / 6.0) + tier * 0.4
            ox, oy = math.cos(ang) * 0.34, math.sin(ang) * 0.34
            # draft 4 (2026-09-18): a wire pocket is a U of wire, not a peg
            make_tube(f"Spin2_Wire_{tier}_{pk}", [(rx+ox*0.6, ry+oy*0.6, tz+0.15), (rx+ox*0.6, ry+oy*0.6, tz-0.14),
                                                 (rx+ox*1.05, ry+oy*1.05, tz-0.14), (rx+ox*1.05, ry+oy*1.05, tz-0.02)],
                      0.006, P.METAL_STEEL, segments=5)
            tint = P.SNACK_TINTS[(tier + pk + 2) % len(P.SNACK_TINTS)]
            make_box(f"Spin2_Comic_{tier}_{pk}", (rx+ox, ry+oy, tz+0.02), (0.22, 0.03, 0.30), tint)

def build_key_wall():
    # North-wall WALL OF BAGGED KEY ISSUES (cover-out grid) over a
    # header, with a lit shelf of collectible statues below it.
    cx = -2.0
    # (2026-12-17) 2.45 -> 2.54: the header ran 2.31..2.59 and the top row of
    # bags reaches 2.38 — it stood across the top 7 cm of eight key issues
    # (found with the pictures in: VnArtLookProbe read the band as a burn).
    # 2.40..2.68 now, clear of the bags and under the crown.
    make_box("KeyWall_Header", (cx, ROOM_D-0.11, 2.54), (3.8, 0.03, 0.28), COL_ACCENT)
    make_box("KeyWall_HeaderTxt", (cx, ROOM_D-0.125, 2.54), (2.8, 0.01, 0.14), P.PAPER)
    for r in range(3):
        for c in range(8):
            kx = cx - 1.75 + c * 0.50
            kz = 1.30 + r * 0.44
            tint = P.SNACK_TINTS[(r * 3 + c) % len(P.SNACK_TINTS)]
            make_box(f"Key_{r}_{c}_Bag", (kx, ROOM_D-0.10, kz), (0.36, 0.02, 0.40), (0.82, 0.86, 0.90, 0.4))
            make_box(f"Key_{r}_{c}_Cover", (kx, ROOM_D-0.115, kz), (0.30, 0.01, 0.34), tint)
    # Statue shelf below the key wall
    make_chamfer_box("StatShelf", (cx, ROOM_D-0.28, 1.02), (3.6, 0.36, 0.05), COL_WOOD)   # back edge on the wall (2026-09-22: 2 cm off it)
    for si in range(6):
        sx = cx - 1.5 + si * 0.6
        make_mini_statue(f"Statue_{si}", (sx, ROOM_D-0.30, 1.045), h=0.36,
                         body_col=HERO_COLS[si % len(HERO_COLS)],
                         accent_col=HERO_COLS[(si+3) % len(HERO_COLS)])

def build_statue_tower():
    # Freestanding glass statue tower near the entrance — three tiers.
    tx, ty = 1.55, 1.05   # east of the front door's swing (x to 0.95) — 2026-09-25: centred on the door it stood in its swing, and north of that it hit the new-arrivals table
    make_chamfer_box("Tower_Base", (tx, ty, 0.30), (0.90, 0.90, 0.60), COL_WOOD)
    # the glass runs 0.60..2.00 and the tiers sit 0.43 apart: a 0.34 figure stands
    # 0.39 from its shelf (the top tier's heads broke through the old 1.80 top —
    # the Deck, 2026-10-26: "figures sticking out through top of glass")
    make_box("Tower_Glass", (tx, ty, 1.30), (0.86, 0.86, 1.40), (0.70, 0.80, 0.92, 0.30))
    make_box("Tower_Cap", (tx, ty, 2.015), (0.90, 0.90, 0.03), COL_WOOD)
    for tier, tz in enumerate([0.64, 1.07, 1.50]):
        make_box(f"Tower_Shelf_{tier}", (tx, ty, tz), (0.84, 0.84, 0.03), (0.72, 0.74, 0.80, 1.0))
        for si in range(2):
            sx = tx - 0.22 + si * 0.44
            make_mini_statue(f"Tower_Statue_{tier}_{si}", (sx, ty, tz+0.02), h=0.34,
                             body_col=HERO_COLS[(tier*2+si) % len(HERO_COLS)],
                             accent_col=HERO_COLS[(tier*2+si+2) % len(HERO_COLS)])

def build_back_issues():
    # Floor stacks of cardboard back-issue longboxes (lidded).
    def longbox_stack(pfx, bx, by, n):
        for li in range(n):
            # (draft 6) on the floor — the bottom box stood 3 cm up
            make_chamfer_box(f"{pfx}_Box_{li}", (bx, by, 0.11 + li*0.24), (0.42, 0.74, 0.22), (0.72, 0.62, 0.44, 1.0), chamfer=0.008)
            make_chamfer_box(f"{pfx}_Lid_{li}", (bx, by, 0.22 + li*0.24), (0.44, 0.76, 0.03), (0.60, 0.50, 0.34, 1.0), chamfer=0.006)
            make_box(f"{pfx}_Lid_{li}_Label", (bx - 0.22 - 0.002, by, 0.11 + li*0.24), (0.002, 0.30, 0.10), (0.92, 0.90, 0.82, 1.0))
    # draft 6: the back corners (they stood in the front by the door)
    longbox_stack("LB_E0", ROOM_W/2.0-0.45, ROOM_D-1.30, 3)
    longbox_stack("LB_E1", ROOM_W/2.0-0.45, ROOM_D-0.52, 2)
    longbox_stack("LB_SW", -ROOM_W/2.0+0.70, 12.80, 3)

def build_register_counter():
    cx, cy = ROOM_W/4.0 + CDX, 6.5 + CDY      # draft 6: at the front, east of the door
    top_z = make_counter("Register", (cx, cy, 0.0), length=2.40, depth=1.00, height=0.95,
                         palette={"formica": (0.42, 0.30, 0.52, 1.0), "top": (0.18, 0.12, 0.20, 1.0), "kick": (0.18, 0.12, 0.20, 1.0)})
    make_counter_bullnose("Register", (cx-0.55, cy, top_z), length=2.40,
                          palette={"top": (0.18, 0.12, 0.20, 1.0)})
    make_register("RegisterMachine", (cx+0.30, cy-0.30, top_z))
    # (pass 462) "He returns to his book": Rick's paperback, open on the
    # counter by his stool — the cue had been landing on the window's books
    from _props.objects import make_notebook
    make_notebook("Paperback_Book", cx+0.28, cy+0.36, top_z, yaw=math.pi / 2.0, w=0.115, l=0.185, state="open",
                  cover=(0.72, 0.26, 0.18, 1.0), pen=False)
    # (draft 6) the shop keys are in the front door's lock: build_keys_2026_11
    # The GRAIL BOOK — a single high-grade slab under a glass dome, lit.
    # (pass 384) on the counter. `cx - 0.7` took the counter to run along X;
    # it runs along Y (1.0 m deep in X, x 1.95..3.05), so the dome and its
    # slab stood in the air 30 cm off the counter's west face
    # (overhang_audit: Grail_DomeBase 97 % off Register_Top).
    gx, gy = cx-0.25, cy+0.75
    make_box("Grail_Slab", (gx, gy, top_z+0.14), (0.20, 0.30, 0.03), (0.86, 0.42, 0.30, 1.0))
    make_box("Grail_Label", (gx, gy-0.13, top_z+0.20), (0.16, 0.02, 0.06), P.PAPER)
    make_lathe("Grail_Dome", (gx, gy, top_z+0.04),
               [(0.19, 0.0), (0.19, 0.20), (0.16, 0.26), (0.10, 0.29), (0.03, 0.30), (0.0, 0.30)],
               (0.72, 0.80, 0.92, 0.25), segments=16)   # draft 4: a dome, not a box of glass
    make_box("Grail_DomeBase", (gx, gy, top_z+0.02), (0.32, 0.42, 0.04), P.METAL_BLACK)
    # A glass display of graded slabs along the counter face (customer side)
    # (2026-09-22: on the counter's WEST face — make_counter's length runs
    # along Y, so the slabs sat in the air beyond its ends)
    for si in range(4):
        make_box(f"CounterSlab_{si}", (cx-0.51, cy-0.9+si*0.5, top_z-0.30), (0.02, 0.18, 0.26),
                 HERO_COLS[si % len(HERO_COLS)])

def build_rack():
    # Iconic revolving comic spinner instead of a flat wall slab: a
    # weighted base, a steel pole, and three tiers of radiating wire
    # pockets, each holding a colour-coded comic.
    rx, ry = -ROOM_W/2.0 + 1.1, ROOM_D - 1.3
    make_cyl("Spinner_Base", (rx, ry, 0.06), 0.46, 0.12, P.METAL_BLACK, segments=16)
    make_cyl("Spinner_Pole", (rx, ry, 0.98), 0.045, 1.84, P.METAL_STEEL, segments=8)
    for tier, tz in enumerate([0.66, 1.16, 1.66]):
        # (2026-09-22: a tier disc on the pole the pockets hang from — the
        # wire U's hung 20 cm out from the pole on nothing)
        make_cyl(f"Spinner_Tier_{tier}", (rx, ry, tz + 0.15), 0.40, 0.02, P.METAL_STEEL, segments=16)
        for pk in range(6):
            ang = pk * (2.0 * math.pi / 6.0) + tier * 0.4
            ox, oy = math.cos(ang) * 0.34, math.sin(ang) * 0.34
            # draft 4 (2026-09-18): a wire pocket is a U of wire, not a peg
            make_tube(f"Spinner_Wire_{tier}_{pk}", [(rx+ox*0.6, ry+oy*0.6, tz+0.15), (rx+ox*0.6, ry+oy*0.6, tz-0.14),
                                                 (rx+ox*1.05, ry+oy*1.05, tz-0.14), (rx+ox*1.05, ry+oy*1.05, tz-0.02)],
                      0.006, P.METAL_STEEL, segments=5)
            tint = P.SNACK_TINTS[(tier + pk) % len(P.SNACK_TINTS)]
            make_box(f"Spinner_Comic_{tier}_{pk}", (rx+ox, ry+oy, tz+0.02), (0.22, 0.03, 0.30), tint)

def build_posters():
    for pi, py in enumerate((7.0, 11.2, 13.4)):   # draft 6: clear of the new-arrivals wall and the YA shelf
        make_faded_poster(f"Poster_W_{pi}", (-ROOM_W/2.0+0.05 + 0.0535, py, 1.70), palette={"body": COL_ACCENT}, into_room=+1)
    # Two more posters flanking the counter on the east wall
    for pi, py in enumerate([6.6, 7.3]):   # (2026-10-09: the first hung behind the manga wall) · draft 6: between the counter's cubby and the manga wall
        make_faded_poster(f"Poster_E_{pi}", (ROOM_W/2.0-0.05 - 0.0535, py, 1.80),
                          palette={"body": HERO_COLS[pi % len(HERO_COLS)]}, into_room=-1)

def build_window():
    # Front display window on the SW south-wall segment.
    # anchored on the wall's room face, built toward the room (2026-09-23: the glass was inside the wall)
    make_window("Win_S", (-3.0, 0.10, 1.55), width=2.60, height=1.50, room_dir=+1, see_through=True, trim=False)   # a shopfront: the riser stands in it
    # Window display: a low riser with two statues + a hero poster behind
    make_box("WinRiser", (-3.0, 0.35, 0.55), (2.0, 0.50, 0.50), COL_WOOD)
    for si in range(2):
        make_mini_statue(f"WinStatue_{si}", (-3.5+si*1.0, 0.35, 0.80), h=0.42,
                         body_col=HERO_COLS[si], accent_col=HERO_COLS[si+2])
    # (pass 542) the hero poster (Hero Studio's picture, 1.6 x 0.9) is taped in
    # the EAST display window, above the graphic novels and west of the pull
    # list card: taped over this window it hid the painted Galactus. The
    # roster's apply centre moved with it.
    make_box("WinPoster", (2.75, 0.125, 1.75), (1.6, 0.01, 0.90), HERO_COLS[1])

def build_floor_tiles():
    # Checkerboard tile overlay — comic-shop floor.
    for i in range(int(ROOM_W)):
        for j in range(int(ROOM_D)):
            if (i + j) % 2 == 0:
                continue
            tx = -ROOM_W/2.0 + 0.5 + i
            ty = 0.5 + j
            make_box(f"Tile_{i}_{j}", (tx, ty, 0.006), (0.98, 0.98, 0.001), (0.22, 0.18, 0.26, 1.0))

def build_banner():
    make_hanging_banner("Banner", (0.0, 7.0, CEIL), width=3.60, height=0.44,
                        bg_color=(0.52, 0.26, 0.62, 1.0))

def build_drop():
    pass  # ceiling already added in build_shell

def build_ceiling_infra():
    # draft 6: four banks down the 16 m ("She turns off the back fluorescents
    # in sections, leaving the front bank for last")
    for j, ypos in enumerate((2.4, 5.6, 9.6, 13.4)):
        make_fluorescent_tube_fixture(f"Fluor_{j}", (-2.2, ypos, CEIL), length=1.40, width=0.34)
        make_fluorescent_tube_fixture(f"FluorB_{j}", (2.2, ypos, CEIL), length=1.40, width=0.34)
    make_smoke_detector("Smoke", (0.0, ROOM_D/2.0, CEIL))
    make_hvac_vent("HVAC", (-ROOM_W/4.0, ROOM_D-0.5, CEIL), width=0.80, depth=0.40)

def build_dressing():
    """Comic-shop flavour: a glass display case of graded slabs beside
    the register, an action-figure pegwall on the east wall, a cardboard
    standee, and a stool behind the counter."""
    # Glass display case beside the register
    # draft 6: the case continues the counter's line north (it stood in the floor)
    dx, dy = ROOM_W/4.0 + CDX, 6.5 + CDY + 1.92
    make_chamfer_box("Case_Body", (dx, dy, 0.45), (0.60, 1.20, 0.90), COL_WOOD)
    make_box("Case_Glass", (dx, dy, 1.06), (0.56, 1.16, 0.32), (0.70, 0.80, 0.92, 0.35))
    for gi in range(5):
        make_box(f"Case_Slab_{gi}", (dx, dy-0.48+gi*0.24, 0.96), (0.30, 0.16, 0.02),
                 P.SNACK_TINTS[gi % len(P.SNACK_TINTS)])
    # Action-figure pegwall, east wall (blister cards + figure bodies)
    for r in range(3):
        for c in range(4):
            px = ROOM_W/2.0 - 0.10; py = ROOM_D - 1.85 + c * 0.30; pz = 1.2 + r * 0.5   # draft 6: over the back longboxes (it hung behind the counter), clear of the corner CRT
            make_box(f"Peg_{r}_{c}_Card", (px, py, pz), (0.02, 0.22, 0.30), (0.86, 0.78, 0.42, 1.0))
            make_cyl(f"Peg_{r}_{c}_Fig", (px-0.08, py, pz), 0.05, 0.20,
                     P.SNACK_TINTS[(r + c) % len(P.SNACK_TINTS)], axis='X', segments=8)
    # Cardboard standee in the front SW corner, facing the door (2026-09-30:
    # in the SE corner it stood 0.9 m in front of the establish's lens, a
    # purple slab across a third of the frame; from the SW it reads as
    # the shop's, small and far on the frame's left)
    make_box("Standee_Board", (-ROOM_W/2.0 + 0.9, 0.9, 0.98), (0.55, 0.05, 1.92), COL_ACCENT)
    make_box("Standee_Foot", (-ROOM_W/2.0 + 0.9, 1.05, 0.03), (0.55, 0.30, 0.03), (0.30, 0.22, 0.14, 1.0))
    # Stool behind the register
    make_stool("Stool", 3.30 + CDX, 5.55 + CDY, h=0.60, wood=(0.30, 0.26, 0.30, 1.0))   # draft 4: the kit stool · draft 5: BEHIND the counter (it stood on the customer side)

def build_galactus_mural_2026_12():
    """THE PAINTED GALACTUS (pass 542). "Its front window features a
    painted mural of Galactus that the owner has been meaning to update
    since 2018 and has not" (vol6 ch1 n3); "the slanting ten-AM light
    coming through the painted Galactus on the front window" (ch12, ch21).
    It was a 2.5 x 1.4 translucent purple slab with two smaller slabs on
    it, and a 1.6 x 0.9 poster taped over the middle: from inside the shop
    the window read as a blue board. Now a figure painted on the glass,
    seen from the shop as the reverse of the street's view (the figure is
    symmetric): the purple helm with its two flaring side fins, the mauve
    face with the eyes and the hard mouth, the purple collar, the blue
    shoulders and chest with the purple emblem, both arms raised to the
    corners, hands open; clear glass between the shapes, so the ten-AM
    bars are the figure's light. Faded: the paint is eight years old.
    Draft 2 targets: the paint's age — a scraped corner, sun-bleached
    blue; the letters of the shop name arched over his head."""
    gx, gy = -3.0, 0.094
    PURPLE = (0.44, 0.24, 0.58, 0.82)
    PURPLE_DK = (0.30, 0.14, 0.42, 0.88)
    BLUE = (0.26, 0.38, 0.70, 0.78)
    FACE = (0.70, 0.56, 0.74, 0.86)
    INK = (0.10, 0.06, 0.14, 0.92)

    def coat(nm, layer, cx, cz, w, h, col, tilt=0.0):
        make_rot_box(f"Galactus_{nm}", (gx + cx, gy + 0.004 * layer, cz), (w, 0.004, h), col, pitch=tilt)
    # the body: shoulders, chest, the emblem
    coat("Shoulders", 0, 0.0, 1.22, 1.60, 0.30, BLUE)
    coat("Chest", 0, 0.0, 0.98, 0.92, 0.36, BLUE)
    coat("Emblem", 1, 0.0, 1.06, 0.34, 0.28, PURPLE)
    coat("Emblem_Mark", 2, 0.0, 1.06, 0.06, 0.20, PURPLE_DK)
    # the arms, raised to the corners, and the open hands
    for sgn in (-1, 1):
        coat(f"Arm_{sgn:+d}", 0, sgn * 0.93, 1.50, 0.16, 0.58, BLUE, tilt=sgn * 0.62)
        coat(f"Cuff_{sgn:+d}", 1, sgn * 1.07, 1.70, 0.20, 0.08, PURPLE, tilt=sgn * 0.62)
        coat(f"Hand_{sgn:+d}", 1, sgn * 1.13, 1.82, 0.14, 0.16, FACE)
    # the collar, the helm and its fins
    coat("Collar", 1, 0.0, 1.42, 0.70, 0.14, PURPLE)
    coat("Helm", 1, 0.0, 1.80, 0.64, 0.62, PURPLE)
    coat("Helm_Brow", 2, 0.0, 1.98, 0.50, 0.06, PURPLE_DK)
    for sgn in (-1, 1):
        coat(f"Helm_Fin_{sgn:+d}", 1, sgn * 0.40, 2.04, 0.12, 0.46, PURPLE, tilt=sgn * 0.32)
        coat(f"Helm_Fin_Edge_{sgn:+d}", 2, sgn * 0.425, 2.06, 0.03, 0.40, PURPLE_DK, tilt=sgn * 0.32)
    # the face, the eyes, the hard mouth
    coat("Face", 2, 0.0, 1.72, 0.36, 0.38, FACE)
    for sgn in (-1, 1):
        coat(f"Eye_{sgn:+d}", 3, sgn * 0.085, 1.80, 0.09, 0.025, INK)
    coat("Mouth", 3, 0.0, 1.62, 0.12, 0.018, INK)
    coat("Nose", 3, 0.0, 1.71, 0.018, 0.08, (0.56, 0.42, 0.60, 0.9))


def build_hero_props():
    """2026-08-03 hero-prop pass — the props the vol6 comics-floor
    scenes name. Frame: x -5..5, y 0 storefront .. 8 back wall."""
    brass = (0.74, 0.58, 0.28, 1.0)
    wood = (0.42, 0.30, 0.18, 1.0)
    # THE PAINTED GALACTUS on the front window + the purple bars it
    # lays across the floor in the ten-AM light
    # painted ON the glass (2026-09-22: the layers hung 2-5 cm off it)
    # (pass 542) the figure, not three slabs: build_galactus_mural_2026_12
    build_galactus_mural_2026_12()
    # draft 6: the bars are the MORNING's ("the slanting ten-AM light"; "The
    # Galactus light on the floor shifts as the morning sun moves") — laid only
    # in the morning view, slanting in from the window, long
    for bi, x0 in enumerate((-3.6, -3.1, -2.6, -2.1, -1.6)):
        L, th = 3.0, 0.293
        make_rot_box(f"Galactus_FloorBar_{bi}__cosmic_comics_interior_morning",
                     (x0 - math.sin(th) * L / 2.0, 0.15 + math.cos(th) * L / 2.0, 0.012),
                     (0.32, L, 0.006), (0.52, 0.32, 0.70, 0.40), yaw=th)
    # THE FRONT DOOR (pass 454). It was one 1.9 m slab with its glass buried
    # inside it, a brass box for a deadbolt and a grey bar for a chain: the
    # eleven "insert door" lines framed a dark panel. The text walks the
    # door — "front door deadbolt first, then the bottom lock, then the chain
    # inside" (ch12), "She pushes the door open" (ch21), "flips the CLOSED
    # sign", "The brass bell above the door" — so it is a shopfront door now:
    # a bronze frame in the 2.0 x 2.2 opening, a fixed sidelight west, the
    # glazed leaf east (hinged at the mullion, latching at the east jamb),
    # a pull bar, the deadbolt with its thumb-turn, the bottom lock, the
    # chain hanging from its jamb plate beside its slide, the card on its
    # string, the bell on its bracket over the leaf.
    # DRAFT 2 targets: the leaf OPEN on the lines somebody comes in; the
    # card turned (CLOSED / OPEN) by chapter once the art carries both faces.
    from _props.geometry import make_tube
    bronze = (0.20, 0.18, 0.17, 1.0)
    steel = (0.62, 0.64, 0.66, 1.0)
    glass = (0.45, 0.52, 0.60, 0.5)
    DY = 0.03
    for nm, fx in (("Jamb_W", -0.975), ("Jamb_E", 0.975), ("Mullion", 0.0)):
        make_box(f"Front_Door_{nm}", (fx, DY, 1.10), (0.05, 0.10, 2.20), bronze)
    make_box("Front_Door_Header", (0.0, DY, 2.17), (1.90, 0.10, 0.06), bronze)
    # the sidelight (west): glass over a low kick panel
    make_box("Front_Sidelight_Kick", (-0.4875, DY, 0.15), (0.925, 0.05, 0.30), bronze)
    make_box("Front_Sidelight_Glass", (-0.4875, DY, 1.22), (0.925, 0.012, 1.84), glass)
    # the leaf (east): stiles, rails, glass
    LX0, LX1 = 0.03, 0.945
    lc = (LX0 + LX1) / 2.0
    for nm, sx in (("Stile_Hinge", LX0 + 0.045), ("Stile_Latch", LX1 - 0.045)):
        make_box(f"Front_Door_{nm}", (sx, DY, 1.075), (0.09, 0.045, 2.11), bronze)
    make_box("Front_Door_Rail_Top", (lc, DY, 2.08), (LX1 - LX0 - 0.18, 0.045, 0.10), bronze)
    make_box("Front_Door_Rail_Bottom", (lc, DY, 0.14), (LX1 - LX0 - 0.18, 0.045, 0.24), bronze)
    make_box("Front_Door_Glass", (lc, DY, 1.145), (LX1 - LX0 - 0.18, 0.012, 1.77), glass)
    YF = DY + 0.0225          # the leaf's inside face
    # the pull bar, inside, on the latch stile
    LS = LX1 - 0.045          # the latch stile's centre line
    make_tube("Front_Door_Pull", [(LS, YF, 1.20), (LS, YF + 0.052, 1.18), (LS, YF + 0.052, 0.82), (LS, YF, 0.80)],
              0.012, steel, segments=6)
    # the deadbolt: brass rose on the latch stile, its thumb-turn across it
    make_cyl("Door_Deadbolt", (LX1 - 0.045, YF + 0.006, 1.34), 0.034, 0.012, brass, segments=12, axis='Y')
    make_box("Door_Deadbolt_Turn", (LX1 - 0.045, YF + 0.019, 1.34), (0.052, 0.014, 0.016), brass)
    # the bottom lock, on the bottom rail by the latch stile
    make_cyl("Door_BottomLock", (LX1 - 0.16, YF + 0.006, 0.14), 0.028, 0.012, brass, segments=12, axis='Y')
    make_box("Door_BottomLock_Turn", (LX1 - 0.16, YF + 0.019, 0.14), (0.014, 0.014, 0.044), brass)
    # the chain: its plate on the east jamb, the chain hanging, the slide on the stile
    make_box("Door_Chain_Plate", (0.975, DY + 0.056, 1.55), (0.04, 0.012, 0.09), steel)
    make_tube("Door_Chain", [(0.972, DY + 0.066, 1.55), (0.968, DY + 0.070, 1.44), (0.962, DY + 0.068, 1.33), (0.966, DY + 0.066, 1.27)],
              0.007, steel, segments=5)
    make_cyl("Door_Chain_Knob", (0.966, DY + 0.066, 1.255), 0.012, 0.02, steel, segments=8)
    make_box("Door_Chain_Slide", (LX1 - 0.075, YF + 0.006, 1.55), (0.13, 0.012, 0.034), steel)
    make_box("Door_Chain_Slide_Slot", (LX1 - 0.075, YF + 0.0125, 1.55), (0.10, 0.002, 0.010), bronze)
    # the OPEN / CLOSED card on its string, on the leaf's glass
    make_box("Open_Sign", (0.45, 0.055, 1.60), (0.30, 0.01, 0.20), (0.86, 0.82, 0.72, 1.0))
    make_box("Open_Sign_Text", (0.45, 0.06, 1.60), (0.22, 0.008, 0.09), (0.62, 0.20, 0.16, 1.0))
    make_tube("Open_Sign_String", [(0.33, 0.052, 1.70), (0.45, 0.050, 1.80), (0.57, 0.052, 1.70)], 0.003, (0.90, 0.88, 0.80, 1.0), segments=4)
    make_cyl("Open_Sign_Hook", (0.45, 0.046, 1.80), 0.016, 0.012, (0.90, 0.90, 0.88, 1.0), segments=8, axis='Y')
    # The brass bell above the door (1994 estate sale), over the leaf
    make_box("Bell_Bracket", (lc, 0.16, 2.40), (0.04, 0.14, 0.04), (0.20, 0.19, 0.20, 1.0))
    make_lathe("Brass_Bell", (lc, 0.24, 2.30), [(0.055, 0.0), (0.05, 0.01), (0.035, 0.05), (0.02, 0.075), (0.012, 0.085), (0.0, 0.085)], brass, segments=10)
    make_cyl("Brass_Bell_Clapper", (lc, 0.24, 2.29), 0.008, 0.03, (0.30, 0.26, 0.18, 1.0), segments=5)
    # Back-office doorway + the one-way mirror beside it (N wall)
    from _props.structure import make_frame_ring
    make_frame_ring("Office_Doorframe", (3.6, ROOM_D - 0.13, 1.05), (1.10, 0.06, 2.12), wood, bar=0.075)
    make_box("OneWay_Frame", (2.05, ROOM_D - 0.13, 1.70), (1.30, 0.06, 1.00), (0.30, 0.26, 0.22, 1.0))   # x = the office's mirror (2026-10-09)
    make_box("OneWay_Mirror", (2.05, ROOM_D - 0.165, 1.70), (1.20, 0.04, 0.90), (0.46, 0.52, 0.56, 1.0))
    # The small bench by the front window (Rick, 2018, for waiting kids)
    make_chamfer_box("Window_Bench", (-3.0, 1.05, 0.42), (1.60, 0.42, 0.06), wood)
    for lx in (-3.65, -2.35):
        make_chamfer_box(f"Window_Bench_Leg_{lx:.2f}", (lx, 1.05, 0.20), (0.08, 0.36, 0.40), (0.32, 0.22, 0.14, 1.0), chamfer=0.01)
    make_tube("Window_Bench_Stretcher", [(-3.65, 1.05, 0.12), (-2.35, 1.05, 0.12)], 0.014, (0.32, 0.22, 0.14, 1.0), segments=5)
    # Shelf under the register (the Speak & Spell + Maya's wallet
    # ride here) + the small waste bin
    make_box("Register_UnderShelf", (2.5 + CDX, 6.7 + CDY, 0.55), (2.20, 0.70, 0.04), wood)
    make_box("Register_Bin", (3.42 + CDX, 6.8 + CDY, 0.18), (0.30, 0.30, 0.36), (0.34, 0.36, 0.38, 1.0))
    # The floor census sections (draft 6: each its own place down the 16 m —
    # "three at the new arrivals shelf, four at the back issues, two at the
    # manga wall, two at the Pokemon section, two at the YA section, one at
    # the small bench by the front window"): the MANGA WALL the length of the
    # east wall behind the counter's case, the YA shelf on the west wall, the
    # Pokemon endcap on the middle row's west end, the indie rack on the
    # front floor beside the new-arrivals wall
    MY0, MY1 = 8.0, 14.0
    mlen = MY1 - MY0
    make_box("Manga_Wall", (4.80, (MY0 + MY1) / 2.0, 1.10), (0.20, mlen, 2.20), wood)
    for r_ in range(4):
        make_box(f"Manga_Board_{r_}", (4.55, (MY0 + MY1) / 2.0, 0.17 + r_ * 0.52), (0.28, mlen, 0.02), wood)
    for r in range(4):
        for c in range(19):
            make_box(f"Manga_{r}_{c}", (4.55, MY0 + 0.30 + c * 0.30, 0.35 + r * 0.52),
                     (0.16, 0.24, 0.34), [(0.86, 0.80, 0.72, 1.0), (0.74, 0.30, 0.30, 1.0),
                                          (0.30, 0.44, 0.62, 1.0)][(r + c) % 3])
    YY = 9.4
    make_chamfer_box("YA_Shelf", (-4.72, YY, 0.90), (0.30, 1.80, 1.80), wood)
    for r_ in range(3):
        make_box(f"YA_Board_{r_}", (-4.55, YY, 0.18 + r_ * 0.55), (0.28, 1.80, 0.02), wood)
    for r in range(3):
        for c in range(6):
            make_box(f"YA_{r}_{c}", (-4.55, YY - 0.78 + c * 0.28, 0.35 + r * 0.55),
                     (0.16, 0.22, 0.32), [(0.62, 0.24, 0.24, 1.0), (0.24, 0.42, 0.52, 1.0),
                                          (0.72, 0.62, 0.30, 1.0)][(r * 2 + c) % 3])
    px_, py_ = ROWS[1][2] - ROWS[1][1] / 2.0 - 0.255, ROWS[1][0]
    make_chamfer_box("Pokemon_Endcap", (px_, py_, 0.65), (0.45, 0.80, 1.30), (0.72, 0.20, 0.20, 1.0))
    make_box("Pokemon_Topper", (px_, py_, 1.38), (0.35, 0.60, 0.16), (0.94, 0.82, 0.24, 1.0))
    # the INDIE RACK (draft 6): a double-sided gondola of small-press books
    # face-out on sloped ledges both faces ("re-alphabetizing the indie rack";
    # "the spines of a short run of small-press books") — it was a plain box
    ix, iy = -2.2, 4.6
    RL = 1.40
    make_chamfer_box("Indie_Rack", (ix, iy, 0.70), (RL, 0.12, 1.40), wood)
    make_box("Indie_Rack_Base", (ix, iy, 0.08), (RL + 0.04, 0.56, 0.16), wood)
    for sgn, nm in ((-1, "S"), (1, "N")):
        for t in range(3):
            zt = 0.36 + t * 0.36
            make_box(f"Indie_Rack_Ledge_{nm}{t}", (ix, iy + sgn * 0.13, zt), (RL - 0.04, 0.14, 0.02), wood)
            make_box(f"Indie_Rack_Lip_{nm}{t}", (ix, iy + sgn * 0.195, zt + 0.03), (RL - 0.04, 0.01, 0.04), wood)
            for c in range(5):
                col = [(0.86, 0.80, 0.70, 1.0), (0.30, 0.30, 0.34, 1.0), (0.62, 0.26, 0.22, 1.0), (0.34, 0.50, 0.42, 1.0), (0.84, 0.66, 0.30, 1.0)][(t * 2 + c + (sgn > 0)) % 5]
                make_rot_box(f"Indie_Rack_Book_{nm}{t}_{c}", (ix - RL / 2.0 + 0.16 + c * (RL - 0.32) / 4.0, iy + sgn * 0.12, zt + 0.135),
                             (0.17, 0.012, 0.24), col, roll=-sgn * 0.18)
    for ti in range(3):
        make_box(f"Indie_Talker_{ti}", (ix - 0.45 + ti * 0.45, iy - 0.20, 0.36 + 0.36 + 0.03), (0.16, 0.004, 0.06),
                 (0.94, 0.90, 0.78, 1.0))
    # (2026-10-21: E of the entry lane, between the statue tower and the
    # first row — it stood in the door's own lane)
    nax, nay = 3.10, 1.72
    make_table("NewArrivals", nax, nay, w=1.40, d=0.80, h=0.43, wood=wood, top_col=wood)   # draft 4: the kit table (turned legs, apron, H-stretcher)
    for ci in range(6):
        make_box(f"NewArrivals_Comic_{ci}", (nax - 0.55 + (ci % 3) * 0.55, nay - 0.18 + (ci // 3) * 0.38, 0.445),
                 (0.30, 0.42, 0.01), [(0.74, 0.30, 0.30, 1.0), (0.30, 0.44, 0.62, 1.0),
                                      (0.86, 0.72, 0.28, 1.0)][ci % 3])


def build_landline_and_twenty_2026_08():
    """[shot:insert landline/phone] + [shot:insert twenty] fired
    against a shop with no phone and no bill. The landline is a
    counter phone by the register (a comics shop in this world
    keeps its landline); the twenty lies ON the till, mid-
    transaction — the shot is about the money changing hands."""
    cx, cy = ROOM_W/4.0 + CDX, 6.5 + CDY
    beige = (0.80, 0.76, 0.66, 1.0)
    # (pass 384) ON the counter. `cx - 0.85` took the counter to run along X
    # (it runs along Y: x 1.95..3.05), so the phone hung in the air 20 cm
    # off its west face and 5 cm low, held — for the support gate — only by
    # touching the grail's base, which was off the counter too. The cord is
    # a coil lying on the top now, not three posts.
    lx, ly, ltop = cx - 0.33, cy + 0.25, 1.01
    make_box("Landline_Base", (lx, ly, ltop + 0.03), (0.20, 0.15, 0.06), beige)
    make_box("Landline_Handset", (lx, ly, ltop + 0.0825), (0.19, 0.055, 0.045),
             (0.66, 0.62, 0.52, 1.0))
    make_box("Landline_Keypad", (lx + 0.03, ly + 0.04, ltop + 0.064), (0.08, 0.06, 0.008),
             (0.32, 0.30, 0.28, 1.0))
    for ci, (dx2, dy2) in enumerate(((0.115, 0.02), (0.135, 0.02), (0.155, 0.02))):
        make_cyl("Landline_Cord_%d" % ci, (lx + dx2, ly + dy2, ltop + 0.008),
                 0.012, 0.016, beige, segments=6)
    # beside the register, not under it (2026-09-22: the drawer sits on the counter now)
    make_box("Twenty_Bill", (cx - 0.42, cy - 0.42, 1.0115), (0.16, 0.068, 0.003),
             (0.55, 0.62, 0.52, 1.0))
    make_box("Twenty_Band", (cx - 0.42, cy - 0.42, 1.014), (0.05, 0.068, 0.002),
             (0.42, 0.50, 0.42, 1.0))


def build_hero_props_2026_09():
    """HERO PROPS FOR THE BLIND CUES (shot_marker_audit, 2026-09-01).

    Three cues; the landline exists (phone marker). Built: THE
    SPEAK & SPELL under the register ("She picks up the Speak &
    Spell from under the register") — body, key grid, display —
    tucked at the carcass's foot on the staff side (the
    under-shelf lives inside the solid counter body). Serves both cue spellings via the existing speakspell
    synonym.
    """
    # (pass 456) the toy itself, as in the back office (make_speak_spell)
    from _props.objects import make_speak_spell
    # (pass 468) ON "the shelf under the register" (vol 6 ch21), the part of the
    # under-shelf that stands out past the counter on the staff side — it lay
    # on the floor at the counter's foot, where no frame found it
    make_speak_spell("SpeakSpell", 3.30 + CDX, 6.50 + CDY, 0.57, yaw=-1.5708)


def build_draft4_2026_09():
    """DRAFT 4 (2026-09-18, lore/_VISUAL_PROGRAM.md §3; the shop carries
    12 placements, the back office 11 more). The shop had density and
    no history. WEAR: the path the door wears to the bins and the
    register, and the spur to the spinner; the counter's elbow-worn
    strip on the customer side; the stool's ring behind it; scuffs
    along every bin base; the door's push-plate patch; tape ghosts on
    the window glass where posters were. D3: the shop has wires — the
    switch by the door, the register's cord down the counter's back to
    its outlet, the CRT on a corner bracket (the Fill_CRTBlue light has
    lit an empty corner since the rig pass) with its own cord and
    screen glow. D5: the sidewalk, the curb, a parked car and the
    storefronts across the street, so the front window looks at a
    street and not the world's edge.
    """
    from _props.detail import make_traffic_wear, make_floor_stain, make_scuff_band, make_light_switch, make_wall_outlet, make_cord_run, make_far_bands
    from _props.vehicles import make_car
    tile_dk = (0.18, 0.15, 0.21, 1.0)
    wood_dk = (0.32, 0.22, 0.14, 1.0)
    # ── WEAR ──
    # the worn lines round the rows' ends (2026-10-21: they ran through a row)
    # draft 6: door -> the counter's face; door -> down the floor -> the
    # back issues -> the office door; the spur to the new-arrivals wall
    make_traffic_wear("Wear_Path_Entry_A", [(0.5, 0.6), (0.7, 2.6), (2.25, 3.9)], width=0.55, tint=tile_dk)
    make_traffic_wear("Wear_Path_B", [(0.7, 2.6), (0.6, 6.6), (2.6, 7.6), (2.6, 13.8), (3.6, 15.2)], width=0.50, tint=tile_dk)
    make_traffic_wear("Wear_Path_C", [(0.6, 6.6), (-3.6, 6.6), (-3.9, 4.8)], width=0.36, tint=tile_dk)
    make_box("Wear_Elbow_Strip", (ROOM_W/4.0 - 0.2 + CDX, 6.0 + CDY, 0.952), (1.40, 0.06, 0.004), (0.24, 0.18, 0.26, 1.0))
    make_floor_stain("Wear_Ring_Behind", (3.30 + CDX, 5.55 + CDY), radius=0.26, tint=tile_dk, segments=10)
    for ji, (ay, row_w, row_x) in enumerate(ROWS):
        make_scuff_band(f"Wear_Kick_Row_{ji}", (row_x, ay - 0.26), row_w - 0.3, axis='X', height=0.06, band_z=0.04, tint=(0.22, 0.16, 0.10, 1.0))
    make_box("Wear_Push_Plate", (0.90, 0.0535, 1.00), (0.085, 0.002, 0.30), (0.34, 0.31, 0.28, 1.0))   # (pass 454) the hand-worn patch, on the new leaf's latch stile behind the pull
    # (pass 542) the three tape ghosts sat on the old paint slab; the mural is a
    # figure with clear (open) window between its parts now, so they hung in air
    # ── D3 ──
    make_light_switch("Switch_Door", (1.30, 0.0), axis='X', face_sign=1, z=1.20, aged=True)
    # draft 6: the counter is at the front now — the register's cord down its
    # staff face, along the floor to the east wall's outlet
    rcx, rcy = ROOM_W/4.0 + CDX + 0.53, 6.5 + CDY - 0.30
    make_wall_outlet("Outlet_E_Counter", (ROOM_W/2.0, rcy), axis='Y', face_sign=-1, z=0.30, aged=True)
    make_cord_run("Cord_1A", (rcx, rcy, 0.94), (rcx, rcy, 0.012), sag=0.0)
    make_cord_run("Cord_1B", (rcx, rcy, 0.012), (ROOM_W/2.0 - 0.115, rcy, 0.012), sag=0.0)
    make_cord_run("Cord_1C", (ROOM_W/2.0 - 0.115, rcy, 0.012), (ROOM_W/2.0 - 0.115, rcy, 0.30), sag=0.0)
    # the CRT on its bracket in the NE corner, angled at the floor
    make_box("CRT_Bracket_Arm", (ROOM_W/2.0 - 0.30, ROOM_D - 0.30, 2.10), (0.40, 0.06, 0.06), P.METAL_BLACK)
    make_rot_box("CRT_Body", (ROOM_W/2.0 - 0.42, ROOM_D - 0.42, 2.02), (0.44, 0.40, 0.36), (0.30, 0.30, 0.32, 1.0), yaw=0.78, pitch=0.20)
    make_rot_box("CRT_Screen", (ROOM_W/2.0 - 0.58, ROOM_D - 0.58, 1.99), (0.34, 0.02, 0.28), (0.36, 0.52, 0.72, 1.0), yaw=0.78, pitch=0.20)
    make_wall_outlet("Outlet_E_1", (ROOM_W/2.0, ROOM_D - 0.60), axis='Y', face_sign=-1, z=2.30, aged=True)
    # up the E wall from the CRT's top corner to the outlet (2026-09-22:
    # the old run ended inside the CRT)
    make_cord_run("Cord_2", (ROOM_W/2.0 - 0.115, ROOM_D - 0.40, 2.245), (ROOM_W/2.0 - 0.115, ROOM_D - 0.58, 2.30), sag=0.0)
    # ── D5 · the street outside the front window ──
    make_box("Sidewalk", (0.0, -1.3, -0.06), (14.0, 2.4, 0.12), (0.62, 0.60, 0.56, 1.0))
    make_box("Curb", (0.0, -2.55, -0.08), (14.0, 0.12, 0.16), (0.55, 0.53, 0.50, 1.0))
    make_box("Street", (0.0, -7.0, -0.18), (18.0, 9.0, 0.08), (0.24, 0.24, 0.25, 1.0))
    make_car("Street_Car", -3.4, -3.9, 4.4, (0.52, 0.18, 0.16, 1.0), along="X", z0=-0.14, background=True)
    make_lathe("Streetlamp_Post", (4.6, -2.2, 0.0), [(0.10, 0.0), (0.07, 0.10), (0.05, 3.6), (0.06, 3.8), (0.0, 3.8)], (0.20, 0.20, 0.22, 1.0), segments=8)
    make_lathe("Streetlamp_Head", (4.6, -2.2, 3.75), [(0.0, 0.0), (0.10, 0.05), (0.14, 0.18), (0.0, 0.22)], (0.90, 0.86, 0.70, 1.0), segments=10)
    make_far_bands("Far", (0.44, 0.40, 0.38, 1.0), [(13.0, 12.0, 4.5, 0.85), (16.0, 14.0, 6.5, 0.7)], sides="S", cy=0.0, profile="roofline")


def build_draft5_2026_10():
    """DRAFT 5 (2026-10-09), from vol 6 ch 1/2/4/12/21.

    - THE BACK OFFICE, glimpsed. "Maya, at the back-office door, watches
      Curtis handle the first hour"; "The wanderer is at the doorway of the
      back office ... looking, specifically, at the shelf above the file
      cabinet"; "Rick was napping in the back office"; "Curtis is at the
      desk in the back office. The light is on." The doorway is cut; the
      leaf stands open against the office's east side; through it the
      file cabinet with the shelf above it, the desk and its lamp, and
      the couch Rick naps on.
    - THE STAFF SIDE. "Wren takes her bag to the small employee cubby
      behind the counter"; "He puts the Sentinel on the small shelf where
      Rick keeps his"; "He sets the thermos under the register".
    - THE BINS get their front and back lips and the Tuesday shelf-talkers
      ("He puts up the new shelf-talkers for the Tuesday rotation").
    """
    from _props.structure import make_wall as _mw
    wood = (0.42, 0.30, 0.18, 1.0)
    off_wall = (0.48, 0.44, 0.40, 1.0)
    # (the back office itself is build_back_office_2026_10: the real one,
    # not a glimpse — 2026-10-09)
    # ── the staff side ──
    # the employee cubby east of the office door, a bag in one hole
    # draft 6: on the EAST wall behind the counter (the counter came to the front)
    kx, ky = ROOM_W/2.0 - 0.10 - 0.18, 6.5 + CDY + 0.80
    make_chamfer_box("Cubby_Carcass", (kx, ky, 0.55), (0.36, 0.66, 1.10), wood, chamfer=0.008)
    for r in range(2):
        for c in range(2):
            make_box(f"Cubby_Hole_{r}_{c}", (kx - 0.181, ky - 0.16 + c * 0.32, 0.30 + r * 0.50), (0.004, 0.28, 0.42), (0.12, 0.10, 0.08, 1.0))
    make_chamfer_box("Cubby_Wren_Bag", (kx - 0.10, ky - 0.16, 0.70), (0.16, 0.26, 0.30), (0.62, 0.38, 0.30, 1.0), chamfer=0.03)
    # Rick's small shelf on the wall behind the register, the Sentinel folded on it, a mug
    shx, shy = ROOM_W/2.0 - 0.10 - 0.10, 6.5 + CDY - 0.55
    make_box("Register_Shelf", (shx, shy, 1.45), (0.20, 0.70, 0.03), wood)
    make_box("Register_Shelf_Sentinel", (shx, shy - 0.08, 1.475), (0.17, 0.30, 0.02), (0.86, 0.84, 0.78, 1.0))
    make_box("Register_Shelf_Sentinel_Masthead", (shx - 0.07, shy - 0.08, 1.4855), (0.03, 0.26, 0.002), (0.18, 0.18, 0.20, 1.0))
    make_lathe("Register_Shelf_Mug", (shx, shy + 0.25, 1.465), [(0.04, 0.0), (0.042, 0.01), (0.044, 0.10), (0.0, 0.095)], (0.82, 0.78, 0.70, 1.0), segments=10)
    # Curtis's thermos, under the register on the staff side
    make_lathe("Thermos", (3.20 + CDX, 6.85 + CDY - 0.12, 0.0), [(0.045, 0.0), (0.045, 0.24), (0.035, 0.27), (0.035, 0.31), (0.0, 0.31)], (0.24, 0.36, 0.30, 1.0), segments=12)
    # ── the bins' lips and Tuesday's shelf-talkers ──
    for ji, (ay, row_w, row_x) in enumerate(ROWS):
        for e, nm in ((-1, "F"), (1, "B")):
            make_box(f"Bin_{ji}_Lip_{nm}", (row_x, ay + e * 0.24, 0.65), (row_w, 0.02, 0.10), (0.34, 0.25, 0.16, 1.0))
        for ti in range(3):
            make_box(f"Bin_{ji}_Talker_{ti}", (row_x - row_w / 3.0 + ti * row_w / 3.0, ay - 0.252, 0.66), (0.16, 0.004, 0.08),
                     [(0.94, 0.90, 0.78, 1.0), (0.96, 0.84, 0.40, 1.0), (0.86, 0.94, 0.86, 1.0)][ti])


def build_back_office_2026_10():
    """THE BACK OFFICE, ONE SET WITH THE SHOP (2026-10-09). The office was
    two things: a separate 4.6 x 5.2 set (cosmic_comics_back_office, the
    preset five vol6 chapters play in) and a 2.8 m glimpse built behind
    this shop's doorway. They disagreed: different furniture, the one-way
    mirror on opposite sides of the door, and from the office set's
    doorway no shop at all ("Maya, at the back-office door, watches Curtis
    handle the first hour and a half from her doorway"). Now the office
    set's own builder functions run here, translated so its doorway IS
    this doorway (office (x, y) -> shop (x + 3.6, y + 8.0)) and prefixed
    BO_; the cosmic_comics_back_office preset loads this scene. One
    office, seen from both sides."""
    import build_cosmic_comics_back_office as BO
    from _props.plan import shifted
    DX, DY = 3.6, ROOM_D
    off_wall = (0.48, 0.44, 0.40, 1.0)
    W, D = BO.ROOM_W, BO.ROOM_D
    x0, x1, y1 = DX - W / 2.0, DX + W / 2.0, DY + D
    # the office's shell (its S wall is this shop's N wall)
    make_box("BO_Floor", (DX, DY + D / 2.0 + 0.05, -0.01), (W + 0.2, D - 0.1, 0.02), BO.COL_FLOOR)
    # the office's own 2.6 m ceiling (its bulb, vent and detector hang from it)
    make_box("BO_Ceil", (DX, DY + D / 2.0, BO.CEIL + 0.02), (W + 0.4, D, 0.04), (0.56, 0.54, 0.50, 1.0))
    make_wall("BO_Wall_W", (x0, DY + D / 2.0 + 0.05, 0), length=D - 0.1, height=CEIL, axis='Y', palette=BO.PAL_WALL, baseboard_face_sign=+1)
    make_wall("BO_Wall_E", (x1, DY + D / 2.0 + 0.05, 0), length=D - 0.1, height=CEIL, axis='Y', palette=BO.PAL_WALL, baseboard_face_sign=-1)
    make_wall("BO_Wall_N", (DX, y1, 0), length=W + 0.4, height=CEIL, axis='X', palette=BO.PAL_WALL, baseboard_face_sign=-1)
    with shifted(vars(BO), DX, DY, prefix="BO_", extra=("make_hvac_vent",)):
        BO.build_desk(); BO.build_filing(); BO.build_cal(); BO.build_bulb(); BO.build_ceiling_infra()
        BO.build_backoffice_detail(); BO.build_hero_props(); BO.build_hero_props_2026_09(); BO.build_draft4_2026_09()


def build_window_east_2026_10():
    """The east display window (draft 5): the glass, a riser with the
    month's graphic novels on stands, the PULL LIST card taped up."""
    make_window("Win_SE", (3.0, 0.10, 1.55), width=2.60, height=1.50, room_dir=+1, see_through=True, trim=False)
    make_box("WinRiser_E", (3.0, 0.35, 0.40), (2.0, 0.50, 0.80), COL_WOOD)
    for bi in range(4):
        bx = 2.25 + bi * 0.50
        make_rot_box(f"WinE_Book_{bi}", (bx, 0.40, 1.02), (0.30, 0.03, 0.40), HERO_COLS[(bi + 2) % len(HERO_COLS)], pitch=-0.20)
        make_box(f"WinE_Book_{bi}_Stand", (bx, 0.50, 0.84), (0.12, 0.10, 0.08), (0.20, 0.18, 0.22, 1.0))
    make_box("WinE_PullList_Card", (3.85, 0.1055, 1.95), (0.36, 0.01, 0.26), P.PAPER)
    make_box("WinE_PullList_Text", (3.85, 0.1105, 1.98), (0.28, 0.004, 0.05), (0.52, 0.26, 0.62, 1.0))


def build_keys_2026_11():
    """THE KEYS (draft 6). "There are six of them on the ring, plus the green
    plastic tab that says COSMIC in Rick's handwriting from sometime in the
    late 1990s. The keys are — front door, back door, register drawer, safe
    in the back office, long-box storage room, mailbox at the end of the
    strip. The mailbox key is the smallest. The safe key is the longest."
    (ch12) — "She has been at the door for forty seconds. ... She turns the
    key." The ring hangs from the key in the deadbolt's outside cylinder:
    the ring of three keys lay on the counter, read from no frame."""
    brass, steel, nickel = (0.74, 0.60, 0.30, 1.0), (0.66, 0.68, 0.70, 1.0), (0.80, 0.80, 0.78, 1.0)
    green = (0.20, 0.62, 0.30, 1.0)
    kx, face = 0.90, 0.0075            # the latch stile; the leaf's outside face
    make_cyl("Door_Deadbolt_Cyl_Out", (kx, face - 0.006, 1.34), 0.026, 0.012, brass, segments=12, axis='Y')
    make_box("Keys_Front_Shank", (kx, face - 0.018, 1.34), (0.003, 0.014, 0.008), brass)
    make_box("Keys_Front_Bow", (kx, face - 0.036, 1.338), (0.004, 0.024, 0.026), brass)
    # the ring through the bow's hole, hanging flat against the door (the keys
    # dangle in the door's plane: from outside, the faces, not the edges)
    rc_y, rc_z, rr = face - 0.034, 1.300, 0.032
    pts = [(kx + rr * math.sin(2 * math.pi * k / 16.0), rc_y, rc_z + rr * math.cos(2 * math.pi * k / 16.0)) for k in range(17)]
    make_tube("Keys_Ring", pts, 0.0022, steel, segments=5)
    # the other five keys and the tab, hung round the ring's lower arc
    hung = (("Back", 0.050, steel), ("Register", 0.046, nickel), ("Safe", 0.074, brass),
            ("Storage", 0.052, nickel), ("Mailbox", 0.038, steel))
    for k, (nm, L, col) in enumerate(hung):
        a = math.radians(128 + k * 26)          # round the bottom of the ring
        px, pz = kx + rr * math.sin(a), rc_z + rr * math.cos(a)
        phi = (k - 2) * 0.16                    # a small fan
        cx, cz = px - L / 2.0 * math.sin(phi), pz - L / 2.0 * math.cos(phi)
        make_rot_box(f"Keys_{nm}_Key", (cx, rc_y, cz), (0.012, 0.003, L), col, pitch=phi)
        make_rot_box(f"Keys_{nm}_Bow", (px - 0.010 * math.sin(phi), rc_y, pz - 0.010 * math.cos(phi)), (0.022, 0.0035, 0.020), col, pitch=phi)
    a = math.radians(180)
    px, pz = kx + rr * math.sin(a), rc_z + rr * math.cos(a)
    make_box("Keys_Tab_Cosmic", (px + 0.004, rc_y, pz - 0.030), (0.030, 0.003, 0.052), green)


def build_front_floor_2026_11():
    """THE NEW-ARRIVALS WALL (draft 6): "three at the new arrivals shelf";
    "The customer at the new-arrivals shelf nods"; "Maya is at the indie rack
    putting up the new-arrivals shelf-talkers". The week's books face-out on
    five sloped ledges down the front of the west wall, beside the indie rack."""
    wood = (0.42, 0.30, 0.18, 1.0)
    y0, y1 = 3.3, 6.4
    L = y1 - y0
    cy = (y0 + y1) / 2.0
    make_box("NewArrivals_Wall_Back", (-ROOM_W/2.0 + 0.12, cy, 1.10), (0.04, L, 2.20), wood)
    make_box("NewArrivals_Wall_Plinth", (-ROOM_W/2.0 + 0.28, cy, 0.12), (0.30, L, 0.24), wood)
    for sgn, yy in ((-1, y0), (1, y1)):
        make_box(f"NewArrivals_Wall_Side_{'S' if sgn < 0 else 'N'}", (-ROOM_W/2.0 + 0.27, yy - sgn * 0.015, 1.10), (0.34, 0.03, 2.20), wood)
    for t in range(5):
        zt = 0.40 + t * 0.36
        make_box(f"NewArrivals_Wall_Ledge_{t}", (-ROOM_W/2.0 + 0.21, cy, zt), (0.14, L - 0.06, 0.02), wood)
        make_box(f"NewArrivals_Wall_Lip_{t}", (-ROOM_W/2.0 + 0.275, cy, zt + 0.03), (0.01, L - 0.06, 0.04), wood)
        for c in range(8):
            col = HERO_COLS[(t * 3 + c) % len(HERO_COLS)] if (t + c) % 3 else P.SNACK_TINTS[(t + c) % len(P.SNACK_TINTS)]
            make_rot_box(f"NewArrivals_Wall_Book_{t}_{c}", (-ROOM_W/2.0 + 0.215, y0 + 0.22 + c * (L - 0.44) / 7.0, zt + 0.165),
                         (0.012, 0.22, 0.30), col, pitch=-0.18)
        # the week's shelf-talkers on the ledge lips
        if t in (1, 3):
            for c in (1, 5):
                make_box(f"NewArrivals_Wall_Talker_{t}_{c}", (-ROOM_W/2.0 + 0.283, y0 + 0.22 + c * (L - 0.44) / 7.0, zt + 0.03), (0.004, 0.14, 0.05), (0.96, 0.92, 0.74, 1.0))


def main():
    clear_scene()
    build_shell()
    build_floor_tiles()
    build_window()
    build_bins()
    build_register_counter()
    build_rack()
    build_second_spinner()
    build_key_wall()
    build_statue_tower()
    build_back_issues()
    build_posters()
    build_banner()
    build_drop()
    build_ceiling_infra()
    build_dressing()
    build_landline_and_twenty_2026_08()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/cosmic_comics_interior.glb"))
    print(f"\n[build_cosmic_comics_interior] exporting to {out}")
    build_hero_props()
    build_hero_props_2026_09()
    build_draft4_2026_09()
    build_draft5_2026_10()
    build_back_office_2026_10()
    build_window_east_2026_10()
    build_keys_2026_11()
    build_front_floor_2026_11()
    export_glb(out)

if __name__ == "__main__":
    main()
