"""XVIII · MOON — The Static Drive-In Snack Bar. Small concession
interior in the middle of the drive-in lot: popcorn machine,
soda fountain, candy case, ticket counter. Through the long window
on the N wall: the blank white drive-in screen looming, speaker
posts in the lot, an empty pickup or two — moonlit. Natalie's
sigils-in-static beat.
"""
import os, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import palette as P
from _props.geometry import clear_scene, make_box, make_cyl, export_glb
from _props.structure import make_floor, make_wall, make_ceiling, make_crown_molding
from _props.decor import make_wall_clock, make_faded_poster, make_floor_plant
from _props.safety import (make_smoke_detector, make_sprinkler,
                            make_fluorescent_tube_fixture)
from _props.food_service import make_donut_display
from _props.signage import make_hanging_banner

PAL = {"wall": (0.86, 0.84, 0.78, 1.0), "baseboard": (0.42, 0.38, 0.34, 1.0)}
COL_FLOOR_LINO = (0.78, 0.74, 0.66, 1.0); COL_SEAM = (0.42, 0.40, 0.36, 1.0)
COL_COUNTER = (0.86, 0.84, 0.78, 1.0); COL_COUNTER_TOP = (0.62, 0.18, 0.16, 1.0)
COL_POPCORN_RED = (0.86, 0.22, 0.20, 1.0); COL_POPCORN_YELLOW = (0.96, 0.86, 0.42, 1.0)
COL_GLASS = (0.78, 0.84, 0.86, 0.50); COL_NEON_MARQUEE = (0.96, 0.32, 0.42, 1.0)
COL_SCREEN_WHITE = (0.96, 0.96, 0.94, 1.0); COL_SKY_MOON = (0.10, 0.12, 0.22, 1.0)
COL_MOON_DISC = (0.92, 0.92, 0.84, 1.0); COL_ASPHALT = (0.16, 0.16, 0.18, 1.0)
COL_SODA_FOUNTAIN = (0.62, 0.66, 0.70, 1.0); COL_CANDY = (0.86, 0.74, 0.42, 1.0)

ROOM_W = 7.0; ROOM_D = 5.0; CEIL = 2.90


from _props.structure import make_frame_ring   # (2026-10-07: the frame boards → rings)

def build_shell():
    make_floor("Floor", (0.0, ROOM_D/2.0, 0.0), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4,
               palette={"vinyl": COL_FLOOR_LINO, "seam": COL_SEAM})
    for nm, x, bb in [("Wall_W", -ROOM_W/2.0, +1), ("Wall_E", +ROOM_W/2.0, -1)]:
        make_wall(nm, (x, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y',
                  palette=PAL, baseboard_face_sign=bb)
    make_wall("Wall_S", (0.0, 0.0, 0), length=ROOM_W+0.4, height=CEIL, axis='X',
              palette=PAL, baseboard_face_sign=+1)
    # N wall has a long window (the drive-in view)
    make_wall("Wall_N_W", (-2.80, ROOM_D, 0), length=1.40, height=CEIL, axis='X',
              palette=PAL, baseboard_face_sign=-1)
    make_wall("Wall_N_E", (+2.80, ROOM_D, 0), length=1.40, height=CEIL, axis='X',
              palette=PAL, baseboard_face_sign=-1)
    make_ceiling("Ceil", (0.0, ROOM_D/2.0, CEIL), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4)
    for nm, ax, length, wx, wy in [("Crown_W",'Y',ROOM_D,-ROOM_W/2.0+0.10,ROOM_D/2.0),
                                    ("Crown_E",'Y',ROOM_D,+ROOM_W/2.0-0.10,ROOM_D/2.0),
                                    ("Crown_S",'X',ROOM_W,0.0,+0.10)]:
        make_crown_molding(nm, wall_x=wx, wall_y=wy, length=length, axis=ax,
                           ceil_z=CEIL, palette={"wood": (0.42, 0.38, 0.34, 1.0)})


def build_picture_window_and_view():
    # Big horizontal window N — frame + glass.
    make_frame_ring("Window_Frame", (0.0, ROOM_D-0.04, 1.70), (4.20, 0.04, 1.40), COL_NEON_MARQUEE)   # wall to wall
    make_box("Window_Glass", (0.0, ROOM_D-0.06, 1.70), (4.00, 0.005, 1.30), COL_GLASS)
    # (2026-09-23) the wall under the sill and over the head: the
    # opening ran floor to ceiling around a 1.4 m window
    make_box("Wall_N_Sill", (0.0, ROOM_D, 0.50), (4.20, 0.20, 1.00), PAL["wall"])
    make_box("Wall_N_Header", (0.0, ROOM_D, (2.40 + CEIL) / 2.0), (4.20, 0.20, CEIL - 2.40), PAL["wall"])
    # ── Outside view (far back-plane) ────────────────────────────
    # Night sky backdrop
    make_box("Sky_BG", (0.0, ROOM_D + 16.0, 4.0), (40.0, 0.04, 10.0), COL_SKY_MOON)
    # Moon
    make_cyl("Moon", (-2.0, ROOM_D + 15.9, 6.5), 0.70, 0.04, COL_MOON_DISC, axis='Y', segments=20)
    # Massive blank drive-in screen — the iconic empty rectangle
    make_box("Screen_BG", (0.0, ROOM_D + 12.0, 4.5), (10.0, 0.30, 4.50), (0.22, 0.20, 0.22, 1.0))
    make_box("Screen_White", (0.0, ROOM_D + 11.85, 4.5), (9.20, 0.04, 4.20), COL_SCREEN_WHITE)
    # Screen support struts
    for sx in [-4.5, +4.5]:
        make_box(f"Screen_Strut_{sx:+.0f}", (sx, ROOM_D + 12.0, 1.20), (0.20, 0.30, 2.40),
                 (0.18, 0.16, 0.18, 1.0))
    # Asphalt lot
    make_box("Lot_Asphalt", (0.0, ROOM_D + 6.0, 0.02), (12.0, 9.0, 0.04), COL_ASPHALT)
    # Speaker posts — 6 of them in a grid
    for spi, (spx, spy) in enumerate([(-3.0, ROOM_D+2.0), (0.0, ROOM_D+2.0), (+3.0, ROOM_D+2.0),
                                       (-3.0, ROOM_D+5.0), (0.0, ROOM_D+5.0), (+3.0, ROOM_D+5.0)]):
        make_cyl(f"Speaker_Post_{spi}", (spx, spy, 0.70), 0.04, 1.40, P.METAL_BLACK)
        make_box(f"Speaker_Box_{spi}", (spx, spy, 1.50), (0.12, 0.12, 0.20), (0.32, 0.30, 0.30, 1.0))
    # A lone pickup at the front row
    px, py = -1.50, ROOM_D + 3.0
    make_box("Pickup_Body", (px, py, 0.62), (1.60, 0.80, 0.50), (0.42, 0.30, 0.30, 1.0))   # on its wheels
    make_box("Pickup_Cab", (px-0.20, py, 1.05), (0.80, 0.80, 0.40), (0.42, 0.30, 0.30, 1.0))
    make_box("Pickup_Bed", (px+0.60, py, 0.94), (0.60, 0.70, 0.30), (0.32, 0.22, 0.20, 1.0))
    for sgn_x in (-1, +1):
        for sgn_y in (-1, +1):
            make_cyl(f"Pickup_Wheel_{sgn_x:+d}_{sgn_y:+d}",
                     (px+sgn_x*0.62, py+sgn_y*0.34, 0.22), 0.18, 0.10, P.METAL_BLACK, axis='X')   # on the lot (2026-09-23: 8 cm over it)


def build_concession_counter():
    # L-shaped counter, opening toward S (visitors)
    # E section
    make_box("Counter_E_Top",  (+2.20, 3.20, 0.96), (1.40, 0.50, 0.04), COL_COUNTER_TOP)
    make_box("Counter_E_Body", (+2.20, 3.20, 0.47), (1.40, 0.50, 0.94), COL_COUNTER)   # up to its top (2026-09-23: 2 cm short)
    # W section
    make_box("Counter_W_Top",  (-1.60, 3.20, 0.96), (2.40, 0.50, 0.04), COL_COUNTER_TOP)
    make_box("Counter_W_Body", (-1.60, 3.20, 0.46), (2.40, 0.50, 0.92), COL_COUNTER)
    # Cash register on the W section
    make_box("Register_Body", (-2.20, 3.20, 1.10), (0.40, 0.40, 0.25), (0.32, 0.32, 0.36, 1.0))
    make_box("Register_Screen", (-2.20, 3.10, 1.26), (0.30, 0.005, 0.10), (0.18, 0.42, 0.34, 1.0))   # on the body
    make_box("Register_Drawer", (-2.20, 3.20, 0.86), (0.40, 0.40, 0.10), (0.32, 0.32, 0.36, 1.0))


def build_popcorn_machine():
    px, py = +1.00, 3.20
    make_box("Popcorn_Cart", (px, py, 0.50), (0.54, 0.54, 1.00), COL_POPCORN_RED)   # the cart under the machine (2026-09-08)
    make_box("Popcorn_Base", (px, py, 1.20), (0.50, 0.50, 0.40), COL_POPCORN_RED)
    make_box("Popcorn_Kettle_BG", (px, py, 1.60), (0.50, 0.50, 0.40), COL_POPCORN_RED)
    make_box("Popcorn_Window", (px, py-0.20 - 0.0531, 1.60), (0.42, 0.005, 0.36), COL_GLASS)
    # Kettle inside
    make_cyl("Popcorn_Kettle", (px, py, 1.70), 0.10, 0.20, P.METAL_BLACK, segments=10)
    # Striped peaked roof
    make_box("Popcorn_Roof_R", (px, py, 1.94), (0.50, 0.50, 0.08), COL_POPCORN_RED)
    make_box("Popcorn_Roof_Y", (px, py, 2.00), (0.40, 0.50, 0.06), COL_POPCORN_YELLOW)
    # A few popped kernels piled in the window
    for ki in range(8):
        kx = px + (ki % 4) * 0.08 - 0.15
        ky = py - 0.10
        kz = 1.50 + (ki // 4) * 0.05
        make_cyl(f"Popcorn_Kernel_{ki}", (kx, ky, kz), 0.03, 0.04, COL_POPCORN_YELLOW, segments=6)


def build_soda_fountain_and_candy():
    # Soda fountain on the W section of counter
    sx, sy = -0.80, 3.10
    make_box("SodaFountain_Base", (sx, sy, 1.10), (0.80, 0.40, 0.35), COL_SODA_FOUNTAIN)
    # 4 dispenser nozzles
    for ni in range(4):
        nx = sx - 0.30 + ni * 0.20
        make_cyl(f"Soda_Nozzle_{ni}", (nx, sy-0.16, 1.30), 0.04, 0.10, COL_NEON_MARQUEE)
        make_box(f"Soda_Tag_{ni}", (nx, sy-0.20, 1.40), (0.16, 0.005, 0.10),   # on its nozzle
                 [(0.86, 0.22, 0.20, 1.0), (0.32, 0.20, 0.16, 1.0),
                  (0.96, 0.86, 0.42, 1.0), (0.32, 0.48, 0.34, 1.0)][ni])
    # Ice / cup tower
    make_box("Cup_Tower", (sx-0.50, sy, 1.18), (0.10, 0.30, 0.40), P.PAPER)   # on Counter_W (2026-09-09: it hung in the gap between the counters)
    # Candy display case to the right (a 2-tier donut display reskinned)
    make_donut_display("Candy", (+2.20, 3.20, 0.98), tiers=2,   # on Counter_E (2026-09-23: in the gap between the counters)
                       palette={"glass": (0.78, 0.84, 0.86, 0.50),
                                "metal": (0.62, 0.66, 0.70, 1.0),
                                "donut": COL_CANDY})


def build_marquee_inside():
    # Hanging "SHOW STARTING" banner from the ceiling, near the S
    # entrance, so guests inside the snack bar can read it.
    make_hanging_banner("Banner_Show", (0.0, 1.2, CEIL), width=2.40, height=0.36,
                         bg_color=COL_NEON_MARQUEE, text_color=P.PAPER)


def build_ceiling_infra():
    for j, (xpos, ypos) in enumerate([(-1.5, 2.0), (+1.5, 2.0), (-1.5, 4.0), (+1.5, 4.0)]):
        make_fluorescent_tube_fixture(f"Fluor_{j}", (xpos, ypos, CEIL),
                                       length=1.00, width=0.30,
                                       palette={"diffuser": (1.00, 0.98, 0.92, 1.0)})
    make_smoke_detector("Smoke", (0.0, 2.5, CEIL))
    make_sprinkler("Spr_W", (-2.0, 2.5, CEIL))
    make_sprinkler("Spr_E", (+2.0, 2.5, CEIL))


def build_decor():
    make_wall_clock("Clock", (-3.400, 2.5, 2.30), frozen_hour=4, frozen_min=15, facing='+X')
    make_faded_poster("Poster_S", (-ROOM_W/2.0+0.05 + 0.0535, 0.8, 1.50), into_room=+1)
    make_floor_plant("Plant", (+ROOM_W/2.0-0.50, 0.50, 0.0), palette={"leaf": (0.40, 0.46, 0.30, 1.0)})


def build_moon_dressing():
    """Scene-description specifics from setup_between_features.json:
      · The blank-white screen visible through the picture window
        (between features) · already implied by the picture window
        view; add a slight grain wash overlay
      · The handheld camera in the apron pocket · a small camcorder
        sitting on the counter (the documentary is intruding)
      · Documentary materials · a stack of cassettes labeled with
        broadcast dates + a notebook with hand-drawn sigil sketches
      · The eight-row lot · already implied outside; add a single
        pair of brake-light pinpricks (a car backing out for
        concessions)
    """
    # The concession counters (Counter_W_Top: (-1.6, 3.2), 2.4 × 0.5,
    # top 0.98). West end, clear of the soda fountain and cup tower.
    # (2026-09-10: this pass had a counter at (0, -1.5) — open floor.)
    cc_x = -1.55        # between the register (x -2.4..-2.0) and the cup tower (-1.3)
    cc_y = 3.2
    counter_z = 0.98

    # Handheld camcorder on the counter (apron-pocket on the side)
    cam_x = cc_x - 0.40
    cam_y = cc_y - 0.10
    # Body
    make_box("MoonCam_Body",
             (cam_x, cam_y, counter_z + 0.04),
             (0.10, 0.16, 0.08),
             (0.18, 0.16, 0.14, 1.0))
    # Lens (small cylinder, dark)
    make_cyl("MoonCam_Lens",
             (cam_x, cam_y - 0.085, counter_z + 0.05),
             0.030, 0.05,
             (0.10, 0.08, 0.08, 1.0),
             segments=8, axis='Y')
    # Tape door + a "REC" red sticker
    make_box("MoonCam_RECSticker",
             (cam_x + 0.05, cam_y - 0.082, counter_z + 0.08),
             (0.018, 0.001, 0.014),
             (0.86, 0.18, 0.16, 1.0))
    # Flip-out viewfinder screen (a small open panel)
    make_box("MoonCam_Viewfinder",
             (cam_x - 0.07 + 0.0231, cam_y, counter_z + 0.06),
             (0.005, 0.06, 0.04),
             (0.62, 0.86, 0.74, 1.0))   # phosphor mint

    # Stack of cassettes labeled with broadcast dates
    for ci in range(5):
        make_box("MoonCassette_%d" % ci,
                 (cam_x + 0.20, cam_y + 0.10, counter_z + 0.012 + ci * 0.022),
                 (0.10, 0.06, 0.020),
                 (0.18, 0.16, 0.14, 1.0))
        # Cream label
        # (pass 371) on the SPINE: the label lay flat between this cassette
        # and the next ("labeled with broadcast dates" — unseen in a stack)
        make_box("MoonCassette_%d_Label" % ci,
                 (cam_x + 0.20, cam_y + 0.10 - 0.0305, counter_z + 0.012 + ci * 0.022),
                 (0.09, 0.001, 0.012),
                 (0.94, 0.90, 0.80, 1.0))

    # Notebook with sigil sketches (next to the camera)
    nb_x = cam_x + 0.20
    nb_y = cam_y - 0.10
    make_box("SigilNotebook_Cover",
             (nb_x, nb_y, counter_z + 0.014),
             (0.16, 0.20, 0.014),
             (0.32, 0.22, 0.14, 1.0))
    # Open page
    make_box("SigilNotebook_Page",
             (nb_x + 0.08, nb_y, counter_z + 0.022),
             (0.15, 0.18, 0.001),
             (0.94, 0.90, 0.80, 1.0))
    # Three small sigil shapes (boxes + a circle each, dark ink)
    for si, (dx, dy) in enumerate([(-0.04, +0.04), (+0.04, +0.04), (0.0, -0.04)]):
        make_box("SigilNotebook_Sigil_%d_Bar" % si,
                 (nb_x + 0.08 + dx, nb_y + dy, counter_z + 0.023),
                 (0.030, 0.001, 0.008),
                 (0.18, 0.14, 0.10, 1.0))
        make_cyl("SigilNotebook_Sigil_%d_Ring" % si,
                 (nb_x + 0.08 + dx, nb_y + dy, counter_z + 0.024),
                 0.014, 0.0005,
                 (0.18, 0.14, 0.10, 1.0),
                 segments=8, axis='Z')


def build_moon_wave2_props():
    """Named props from setup_pre_dusk_projection_setup.json and
    setup_close_out_last_car.json.

    pre_dusk_projection_setup (7:14 PM · before doors):
      · Ollie's note taped to the booth door · 'DO NOT ENTER ·
        SETUP DONE · O.'
      · Natalie's turkey-and-provolone sandwich in the mini-fridge
        (a small wrapped rectangle visible through the open door)
      · Two folding chairs on the lot_porch (Ollie's + Natalie's)
      · The marquee lit early with tonight's double bill

    close_out_last_car (1:14 AM · last car in row three space six):
      · The maroon Cutlass Ciera in the lot outside the concession
      · Natalie's notebook open on the counter with 3 pages of
        Black Narcissus sigils
      · The pen on the counter beside the notebook (dangerously
        near her hand)
      · The concession's flashlight ready under the counter
    """
    concession_x = 0.0
    counter_z = 0.98   # Counter_W's top (2026-09-23: 0.90)

    # ── pre_dusk_projection_setup ──────────────────────────────

    # Ollie's note taped to the booth door · a small folded paper
    # (booth door approx at (-2.50, +2.00))
    # (2026-09-23) no booth door was ever built — "approx at (-2.5, 2.0)"
    # was open floor. Taped to the counter's customer face instead.
    note_x = -2.50
    note_y = +2.964
    note_z = 0.60
    make_box("Ollies_Note_Paper",
             (note_x, note_y - 0.015, note_z),
             (0.10, 0.001, 0.06),
             (0.94, 0.90, 0.80, 1.0))
    # Text lines
    for li in range(3):
        make_box("Ollies_Note_Line_%d" % li,
                 (note_x, note_y - 0.016, note_z + 0.02 - li * 0.016),
                 (0.08, 0.0005, 0.003),
                 (0.20, 0.16, 0.12, 1.0))
    # Masking tape at the top corners
    for tx in (-0.04, +0.04):
        make_box("Ollies_Note_Tape_%d" % int(tx*100),
                 (note_x + tx, note_y - 0.014, note_z + 0.028),
                 (0.024, 0.001, 0.010),
                 (0.94, 0.88, 0.72, 0.80))

    # Mini-fridge with the sandwich (Natalie's turkey-and-provolone)
    fridge_x = -0.90
    fridge_y = +0.28   # its back on the S wall's face (2026-09-23: at -0.20 it stood in the south wall; 2026-09-25: at 0.45 it stood 17 cm off it)
    # (2026-12-20, fit: the body was one solid 0.36 box and the sandwich sat
    # buried in it 0.06 deep — "visible through the open door" could never be
    # seen. The same 0.36 x 0.36 x 0.72 outline, now a shell open on the door's
    # (E) side: back, two sides, top, a compressor plinth, and a wire shelf at
    # z 0.39 under the sandwich)
    fcol = (0.86, 0.86, 0.88, 1.0)
    make_box("MiniFridge_Body_Back", (fridge_x - 0.165, fridge_y, 0.36), (0.03, 0.36, 0.72), fcol)
    for nm, sgn in (("S", -1), ("N", 1)):
        make_box(f"MiniFridge_Body_Side_{nm}", (fridge_x + 0.015, fridge_y + sgn * 0.165, 0.36), (0.33, 0.03, 0.72), fcol)
    make_box("MiniFridge_Body_Top", (fridge_x + 0.015, fridge_y, 0.705), (0.33, 0.30, 0.03), fcol)
    make_box("MiniFridge_Body_Plinth", (fridge_x + 0.015, fridge_y, 0.03), (0.33, 0.30, 0.06), fcol)
    make_box("MiniFridge_Body_Shelf", (fridge_x + 0.005, fridge_y, 0.3825), (0.31, 0.30, 0.015), (0.70, 0.70, 0.72, 1.0))
    # Fridge door (slightly ajar · off-axis)
    make_box("MiniFridge_Door",
             (fridge_x + 0.20, fridge_y - 0.16, 0.36),
             (0.02, 0.36, 0.72),
             (0.82, 0.82, 0.84, 1.0))
    # Sandwich · wrapped in wax paper (visible through the ajar door)
    make_box("Natalie_Sandwich",
             (fridge_x, fridge_y, 0.42),
             (0.12, 0.08, 0.06),
             (0.94, 0.92, 0.86, 1.0))
    # Rye edge visible at the top
    make_box("Natalie_Sandwich_Rye",
             (fridge_x, fridge_y, 0.46),
             (0.12, 0.08, 0.008),
             (0.62, 0.48, 0.28, 1.0))

    # Two folding chairs on the lot porch (Ollie's + Natalie's)
    porch_x = 0.0
    porch_y = -3.20    # outside the concession, on the porch
    for ci, dx in enumerate([-0.30, +0.30]):
        make_box("PorchChair_%d_Seat" % ci,
                 (porch_x + dx, porch_y, 0.44),
                 (0.32, 0.32, 0.04),
                 (0.62, 0.62, 0.64, 1.0))
        make_box("PorchChair_%d_Back" % ci,
                 (porch_x + dx, porch_y - 0.14, 0.65),
                 (0.32, 0.06, 0.36),
                 (0.62, 0.62, 0.64, 1.0))
        for (lx, ly) in [(-0.14, -0.14), (+0.14, -0.14),
                          (-0.14, +0.14), (+0.14, +0.14)]:
            make_cyl("PorchChair_%d_Leg_%d_%d" % (ci, int(lx*100), int(ly*100)),
                     (porch_x + dx + lx, porch_y + ly, 0.22),
                     0.008, 0.44,
                     (0.42, 0.42, 0.44, 1.0), segments=4, axis='Z')

    # ── close_out_last_car ─────────────────────────────────────

    # The maroon Cutlass Ciera in the lot at row three space six
    # (parked outside the picture window · row three is 2 rows in)
    ciera_x = +2.40
    ciera_y = -4.60
    ciera_z = 0.50
    # Body (long sedan)
    make_box("Ciera_Body",
             (ciera_x, ciera_y, ciera_z),
             (0.90, 1.80, 0.60),
             (0.42, 0.16, 0.14, 1.0))    # maroon
    # Roof (narrower)
    make_box("Ciera_Roof",
             (ciera_x, ciera_y - 0.10, ciera_z + 0.34),
             (0.86, 1.20, 0.10),
             (0.42, 0.16, 0.14, 1.0))
    # Windshield (front)
    make_box("Ciera_Windshield",
             (ciera_x, ciera_y + 0.50, ciera_z + 0.32),
             (0.80, 0.02, 0.28),
             (0.14, 0.16, 0.20, 0.55))
    # Rear window
    make_box("Ciera_RearWindow",
             (ciera_x, ciera_y - 0.72, ciera_z + 0.32),
             (0.80, 0.02, 0.28),
             (0.14, 0.16, 0.20, 0.55))
    # Bent front bumper (canonical detail from RH_003 · the bumper
    # is bent because Charles backed into a post at the Piggly Wiggly)
    make_box("Ciera_BentBumper",
             (ciera_x - 0.24, ciera_y + 0.86, ciera_z - 0.20),
             (0.30, 0.10, 0.06),
             (0.32, 0.10, 0.08, 1.0))    # darker, dented
    # Four wheels
    for wy in (-0.60, +0.60):
        for wx in (-0.40, +0.40):
            make_cyl("Ciera_Wheel_%d_%d" % (int(wx*100), int(wy*100)),
                     (ciera_x + wx, ciera_y + wy, 0.22),
                     0.24, 0.14,
                     (0.10, 0.08, 0.08, 1.0), segments=10, axis='X')

    # (2026-09-23) Natalie's notebook was a second copy of SigilNotebook
    # (build_moon_dressing), drawn at y -0.60 outside the building. The
    # pen lies beside the real one; the copy is gone.
    nb_x, nb_y = -1.75, 3.00

    # The pen on the counter beside the notebook · her hand is
    # dangerously near it. Modeled as a slim cylinder still capped.
    make_cyl("Natalie_Pen_Barrel",
             (nb_x + 0.20, nb_y, counter_z + 0.014),
             0.005, 0.14,
             (0.14, 0.16, 0.44, 1.0), segments=4, axis='Y')
    # Metal clip
    make_box("Natalie_Pen_Clip",
             (nb_x + 0.20, nb_y + 0.06, counter_z + 0.020),
             (0.008, 0.02, 0.001),
             (0.62, 0.62, 0.64, 1.0))

    # The concession's flashlight under the counter (a stubby
    # cylinder representing the '80s aluminum flashlight)
    # (2026-09-10: it sat at (-0.3, -0.4, 0.66) — mid-floor, a metre
    # from any counter; now on Counter_W's top beside the camcorder)
    make_cyl("Concession_Flashlight_Body",
             (-2.55, 3.05, 0.98 + 0.03),
             0.030, 0.20,
             (0.62, 0.62, 0.60, 1.0), segments=8, axis='Y')
    # Lens end
    make_cyl("Concession_Flashlight_Lens",
             (-2.55, 3.05 - 0.11, 0.98 + 0.03),
             0.036, 0.02,
             (0.86, 0.86, 0.62, 1.0), segments=8, axis='Y')


def main():
    clear_scene()
    build_shell()
    build_picture_window_and_view()
    build_concession_counter()
    build_popcorn_machine()
    build_soda_fountain_and_candy()
    build_marquee_inside()
    build_ceiling_infra()
    build_decor()
    build_moon_dressing()
    build_moon_wave2_props()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                         "../../../assets/3d/locales/static_drive_in.glb"))
    print(f"\n[build_static_drive_in] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
