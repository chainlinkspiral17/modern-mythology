"""VII · CHARIOT — Ember + Ash office. A second-floor business
office above a service garage in Lacombe. Antonio's place.

Three of four Chariot scenarios run here:
  hot_office             · 11:14 AM Tuesday · window AC half-capacity
  option_four            · 4:18 PM late day · silt at 5, Paul has
                           called 11 times, the older man on the
                           corner
  two_horses_one_wreck   · 1:47 PM lunch · the older man appears at
                           turn 2, the Corner Across threshold

Per the setup scene_descriptions, the office holds:
  · A window AC unit running at half capacity (south wall)
  · A bottle of bourbon on the desk (always)
  · The cypress beam (structural cypress crossing the ceiling —
    "the cypress beam is the cypress beam")
  · A back stair (Jimmy comes up it; the actual stair runs down
    to the crew + radio audible from below)
  · Antonio's desk (with rotary phone, voicemail machine showing
    a 2-digit counter, the bourbon, an ashtray, the rolodex)
  · A second window — the CORNER ACROSS — facing the street corner
    where the older man in the charcoal suit appears
  · A wall photograph of an early ember-and-ash crew (the
    historical anchor)
  · A radio downstairs (the crew's radio — only visible as a hint
    through the back stair opening)

COORDINATE FRAME (Blender → Godot):
    +X east   → +X
    +Y north  → -Z
    +Z up     → +Y
1 unit = 1 m. Footprint 6m × 5m, second floor (FLOOR_Z = 3.20).

Run:
    blender --background --python build_ember_ash_office.py
    (or ./run_cathedral.sh build_ember_ash_office.py)

Output: godot/assets/3d/locales/ember_ash_office.glb
"""
import os, sys, math
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import palette as P
from _props.geometry import clear_scene, make_box, make_cyl, make_tube, make_taper_cyl, export_glb
from _props.structure import make_floor, make_wall, make_ceiling, make_crown_molding, make_window
from _props.decor import make_wall_clock, make_faded_poster
from _props.safety import make_smoke_detector

# ── Palette ─────────────────────────────────────────────────────
PAL = {"wall": (0.82, 0.74, 0.58, 1.0), "baseboard": (0.36, 0.26, 0.16, 1.0)}
COL_FLOOR_OAK   = (0.46, 0.32, 0.20, 1.0)
COL_FLOOR_SEAM  = (0.32, 0.20, 0.10, 1.0)
COL_CYPRESS     = (0.74, 0.60, 0.42, 1.0)   # the cypress beam
COL_CYPRESS_DK  = (0.52, 0.40, 0.26, 1.0)
COL_DESK_TOP    = (0.30, 0.22, 0.14, 1.0)
COL_DESK_LEG    = (0.20, 0.14, 0.08, 1.0)
COL_LEATHER_OX  = (0.42, 0.22, 0.16, 1.0)
COL_PHONE       = (0.18, 0.16, 0.14, 1.0)
COL_PHONE_DIAL  = (0.30, 0.26, 0.20, 1.0)
COL_BOURBON_BTL = (0.32, 0.20, 0.12, 0.85)  # brown glass
COL_BOURBON_LIQ = (0.56, 0.32, 0.16, 1.0)
COL_VOICEMAIL   = (0.20, 0.18, 0.16, 1.0)
COL_VM_LED      = (0.96, 0.40, 0.18, 1.0)   # red LED
COL_VM_DIGIT    = (0.18, 0.96, 0.40, 1.0)   # mint LCD
COL_ASHTRAY     = (0.34, 0.30, 0.24, 1.0)
COL_PAPER       = (0.92, 0.88, 0.78, 1.0)
COL_ROLODEX     = (0.16, 0.14, 0.12, 1.0)
COL_AC_BODY     = (0.86, 0.84, 0.78, 1.0)
COL_AC_GRILLE   = (0.62, 0.62, 0.60, 1.0)
COL_BRASS       = (0.78, 0.62, 0.30, 1.0)
COL_RADIO_BODY  = (0.40, 0.30, 0.22, 1.0)

ROOM_W = 6.0; ROOM_D = 5.0; CEIL = 2.80
ALLEY_LAMP_Y = 14.47; ALLEY_LAMP_Z = 2.45   # the alley gooseneck lamp (y, height over the warehouse floor)


def build_shell():
    make_floor("Floor", (0.0, ROOM_D/2.0, 0.0), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4,
               palette={"vinyl": COL_FLOOR_OAK, "seam": COL_FLOOR_SEAM}, style="plank")
    for nm, x, bb in [("Wall_W", -ROOM_W/2.0, +1), ("Wall_E", +ROOM_W/2.0, -1)]:
        make_wall(nm, (x, ROOM_D/2.0, 0), length=ROOM_D+0.4, height=CEIL, axis='Y',
                  palette=PAL, baseboard_face_sign=bb)
    make_wall("Wall_N", (0.0, ROOM_D, 0), length=ROOM_W+0.4, height=CEIL, axis='X',
              palette=PAL, baseboard_face_sign=-1)
    # South wall split for the AC window opening
    make_wall("Wall_S_W", (-2.0, 0.0, 0), length=2.0, height=CEIL, axis='X',
              palette=PAL, baseboard_face_sign=+1)
    make_wall("Wall_S_E", (+2.0, 0.0, 0), length=2.0, height=CEIL, axis='X',
              palette=PAL, baseboard_face_sign=+1)
    make_ceiling("Ceil", (0.0, ROOM_D/2.0, CEIL), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4)
    # Crown molding on three walls (the south wall has the AC interrupting it)
    for nm, ax, length, wx, wy in [("Crown_W", 'Y', ROOM_D, -ROOM_W/2.0+0.10, ROOM_D/2.0),
                                    ("Crown_E", 'Y', ROOM_D, +ROOM_W/2.0-0.10, ROOM_D/2.0),
                                    ("Crown_N", 'X', ROOM_W, 0.0, ROOM_D-0.10)]:
        make_crown_molding(nm, wall_x=wx, wall_y=wy, length=length, axis=ax,
                           ceil_z=CEIL, palette={"wood": COL_CYPRESS_DK})


def build_the_cypress_beam():
    """The cypress beam crossing the ceiling — the canonical
    "cypress beam is the cypress beam" anchor."""
    # Single beam running E-W across the center of the ceiling.
    make_box("CypressBeam", (0.0, 2.6, CEIL - 0.18),
             (ROOM_W + 0.20, 0.26, 0.30), COL_CYPRESS)
    # Beam-end caps in slightly-darker cypress
    for sgn in (-1, +1):
        make_box("CypressBeam_Cap_%+d" % sgn,
                 (sgn * (ROOM_W / 2.0 + 0.08), 2.6, CEIL - 0.18),
                 (0.04, 0.30, 0.34), COL_CYPRESS_DK)
    # Two iron straps wrapping the beam
    for x_off in (-1.5, +1.5):
        make_box("CypressBeam_Strap_%.1f" % x_off,
                 (x_off, 2.6, CEIL - 0.18),
                 (0.04, 0.30, 0.34), (0.18, 0.16, 0.14, 1.0))


def build_window_ac():
    """The window AC unit on the south wall, half-capacity.
    Per setup_hot_office: "The window AC unit is doing the
    half-capacity thing." Bulky beige body sitting in the
    south wall opening between the two south wall segments."""
    ac_cx = 0.0
    ac_cy = 0.0
    ac_top_z = 1.30
    ac_w, ac_d, ac_h = 0.80, 0.50, 0.50
    # Body sits with a small portion outside the wall (south face)
    make_box("WindowAC_Body", (ac_cx, ac_cy, ac_top_z),
             (ac_w, ac_d, ac_h), COL_AC_BODY)
    # Front grille (north face, into the room)
    make_box("WindowAC_Grille", (ac_cx, ac_cy + ac_d/2.0 + 0.005, ac_top_z),
             (ac_w - 0.06, 0.01, ac_h - 0.06), COL_AC_GRILLE)
    # 6 horizontal louvers on the grille
    for li in range(6):
        make_box("WindowAC_Louver_%d" % li,
                 (ac_cx, ac_cy + ac_d/2.0 + 0.012, ac_top_z + 0.18 - li * 0.07),
                 (ac_w - 0.08, 0.003, 0.015),
                 (0.42, 0.40, 0.36, 1.0))
    # Two front control knobs
    for kx in (-0.16, +0.16):
        make_cyl("WindowAC_Knob_%.2f" % kx,
                 (ac_cx + kx, ac_cy + ac_d/2.0 + 0.012, ac_top_z + 0.04),
                 0.018, 0.025, COL_BRASS, segments=8, axis='Y')
    # The "half-capacity" tell — a piece of cardboard wedged in
    # the side gap. Reads as "the wall's air-leak shim."
    make_box("WindowAC_CardboardShim",
             (ac_cx + ac_w/2.0 + 0.02, ac_cy, ac_top_z),
             (0.04, ac_d - 0.04, ac_h - 0.10),
             (0.72, 0.58, 0.36, 1.0))   # cardboard tan
    # Window frame around the AC opening
    # Top lintel
    make_box("WindowAC_Lintel", (ac_cx, ac_cy + 0.04, ac_top_z + ac_h/2.0 + 0.06),
             (ac_w + 0.30, 0.20, 0.08), (0.34, 0.26, 0.18, 1.0))
    # Sill below
    make_box("WindowAC_Sill", (ac_cx, ac_cy + 0.04, ac_top_z - ac_h/2.0 - 0.04),
             (ac_w + 0.30, 0.20, 0.05), (0.34, 0.26, 0.18, 1.0))


def build_corner_across_window():
    """The second window — the CORNER ACROSS — east wall, looking
    onto the street corner where the older man in the charcoal
    suit appears (per setup_two_horses_one_wreck: "the older man
    in the charcoal suit appears on the corner at turn 2. ... The
    Corner Across threshold becomes visible when the man arrives.")
    """
    # Window on the east wall, mid-height
    # anchored on the wall's room face, built toward the room (2026-09-23: the glass was inside the wall)
    make_window("CornerAcross", (ROOM_W/2.0 - 0.10, 2.4, 1.40),
                width=1.20, height=1.20, axis='Y', trim=False)   # its own wood trim below; the radiator stands under it
    # Frame trim (warmer wood)
    # the trim on the wall face too (2026-09-23: inside the wall)
    make_box("CornerAcross_FrameTop", (ROOM_W/2.0 - 0.12, 2.4, 2.06),
             (0.04, 1.30, 0.08), (0.34, 0.26, 0.18, 1.0))
    make_box("CornerAcross_FrameBot", (ROOM_W/2.0 - 0.12, 2.4, 0.78),
             (0.04, 1.30, 0.08), (0.34, 0.26, 0.18, 1.0))
    # A small brass radiator under the window (the cool-side option
    # — radiator on east wall, AC on south wall)
    make_box("Radiator_Body", (ROOM_W/2.0 - 0.16, 2.4, 0.40),
             (0.18, 0.90, 0.80), (0.78, 0.62, 0.30, 1.0))
    # 6 radiator fins
    for fi in range(6):
        make_box("Radiator_Fin_%d" % fi,
                 (ROOM_W/2.0 - 0.16, 2.05 + fi * 0.14, 0.40),
                 (0.20, 0.02, 0.80), (0.62, 0.50, 0.24, 1.0))


def build_desk_and_props():
    """Antonio's desk · roughly center-north, facing south so he
    looks out the south wall AC. Holds the bourbon, rotary phone,
    voicemail machine, ashtray, rolodex, the day's papers.
    """
    desk_cx, desk_cy = -0.50, 3.20
    desk_top_z = 0.74
    desk_w, desk_d = 1.80, 0.90
    # Top
    make_box("Desk_Top", (desk_cx, desk_cy, desk_top_z),
             (desk_w, desk_d, 0.04), COL_DESK_TOP)
    # Two pedestals (drawers, left + right)
    for sgn in (-1, +1):
        make_box("Desk_Pedestal_%+d" % sgn,
                 (desk_cx + sgn * (desk_w/2.0 - 0.20), desk_cy, desk_top_z / 2.0),
                 (0.40, desk_d - 0.06, desk_top_z), COL_DESK_LEG)
        # Drawer pulls
        for di in range(3):
            make_box("Desk_Drawer_%+d_%d" % (sgn, di),
                     (desk_cx + sgn * (desk_w/2.0 - 0.20),
                      desk_cy - desk_d/2.0 + 0.02,
                      0.12 + di * 0.22),
                     (0.34, 0.005, 0.02),
                     COL_BRASS)
    # Modesty panel (back face, south side)
    make_box("Desk_Modesty",
             (desk_cx, desk_cy + desk_d/2.0 - 0.02, desk_top_z / 2.0),
             (desk_w - 0.06, 0.04, desk_top_z),
             COL_DESK_LEG)

    # ── The bottle of bourbon on the desk ──
    # setup_hot_office: "The bottle of bourbon is on the desk."
    bot_x = desk_cx + 0.30
    bot_y = desk_cy + 0.10
    # Bottle body (brown glass)
    make_cyl("Bourbon_Bottle_Body", (bot_x, bot_y, desk_top_z + 0.13),
             0.045, 0.22, COL_BOURBON_BTL, segments=10, axis='Z')
    # Liquid level (slightly less than full · 60%)
    make_cyl("Bourbon_Bottle_Liquid", (bot_x, bot_y, desk_top_z + 0.09),
             0.040, 0.13, COL_BOURBON_LIQ, segments=10, axis='Z')
    # Neck
    make_cyl("Bourbon_Bottle_Neck", (bot_x, bot_y, desk_top_z + 0.30),
             0.018, 0.10, COL_BOURBON_BTL, segments=8, axis='Z')
    # Label (cream paper around the body)
    make_cyl("Bourbon_Bottle_Label", (bot_x, bot_y, desk_top_z + 0.10),
             0.046, 0.08, COL_PAPER, segments=10, axis='Z')
    # Cap
    make_cyl("Bourbon_Bottle_Cap", (bot_x, bot_y, desk_top_z + 0.38),
             0.022, 0.04, (0.42, 0.32, 0.18, 1.0), segments=8, axis='Z')
    # A short glass next to the bottle
    make_cyl("Bourbon_Glass_Body", (bot_x + 0.14, bot_y, desk_top_z + 0.07),
             0.030, 0.10, (0.86, 0.86, 0.88, 0.55), segments=8, axis='Z')
    make_cyl("Bourbon_Glass_Liquid", (bot_x + 0.14, bot_y, desk_top_z + 0.05),
             0.026, 0.04, COL_BOURBON_LIQ, segments=8, axis='Z')

    # (pass 388) desk_top_z is the top's CENTRE (its surface is 0.02 up):
    # the phone, the voicemail box, the ashtray and the rolodex stood 2 cm
    # into the desk. Everything from here to the rolodex sits on DSURF.
    DSURF = desk_top_z + 0.02
    # ── Rotary phone (Q. Paul has called eleven times) ──
    ph_x, ph_y = desk_cx - 0.55, desk_cy - 0.10
    # Body (low rectangular base)
    make_box("Phone_Body", (ph_x, ph_y, DSURF + 0.04),
             (0.24, 0.22, 0.08), COL_PHONE)
    # Cradle for handset
    make_box("Phone_Cradle", (ph_x, ph_y + 0.04, DSURF + 0.10),
             (0.20, 0.10, 0.04), (0.22, 0.18, 0.16, 1.0))
    # Handset resting on cradle
    make_box("Phone_Handset", (ph_x, ph_y + 0.04, DSURF + 0.14),
             (0.22, 0.06, 0.04), COL_PHONE)
    # Rotary dial wheel (a low cylinder with a center spindle)
    make_cyl("Phone_RotaryWheel", (ph_x, ph_y - 0.06, DSURF + 0.085),
             0.075, 0.005, COL_PHONE_DIAL, segments=12, axis='Z')
    # Finger holes — 10 small darker boxes ringing the wheel
    for h in range(10):
        a = math.radians(36 * h - 90)
        hx = ph_x + 0.055 * math.cos(a)
        hy = ph_y - 0.06 + 0.055 * math.sin(a)
        make_cyl("Phone_FingerHole_%d" % h, (hx, hy, DSURF + 0.089),
                 0.008, 0.002, (0.16, 0.14, 0.12, 1.0), segments=4, axis='Z')
    # Center spindle
    make_cyl("Phone_Spindle", (ph_x, ph_y - 0.06, DSURF + 0.091),
             0.014, 0.003, COL_BRASS, segments=6, axis='Z')
    # Coiled handset cord (a few segments)
    for s in range(5):
        make_cyl("Phone_Cord_%d" % s,
                 (ph_x - 0.10, ph_y + 0.06 + s * 0.018, DSURF + 0.03 + s * 0.008),
                 0.010, 0.020, COL_PHONE, segments=4, axis='Z')

    # ── Voicemail machine with 2-digit counter ──
    # Setup_option_four says "eleven voicemails today, fourteen
    # yesterday" — the counter on the machine reads 11.
    vm_x, vm_y = desk_cx - 0.30, desk_cy - 0.18
    make_box("Voicemail_Body", (vm_x, vm_y, DSURF + 0.04),
             (0.22, 0.14, 0.08), COL_VOICEMAIL)
    # Red blinking LED (canon: "messages waiting")
    make_box("Voicemail_LED", (vm_x + 0.08, vm_y + 0.06, DSURF + 0.085),
             (0.012, 0.001, 0.012), COL_VM_LED)
    # Two-digit LCD counter on the front face — reads as "11"
    make_box("Voicemail_LCD_Bg", (vm_x - 0.04, vm_y - 0.071, DSURF + 0.060),
             (0.06, 0.001, 0.026), (0.20, 0.22, 0.20, 1.0))
    # Two darker segments forming a "11" (two vertical lines)
    for ci in (-0.015, +0.012):
        make_box("Voicemail_LCD_Digit_%.3f" % ci,
                 (vm_x - 0.04 + ci, vm_y - 0.072, DSURF + 0.060),
                 (0.005, 0.001, 0.020), COL_VM_DIGIT)
    # Cassette slot on top
    make_box("Voicemail_CassetteSlot", (vm_x, vm_y, DSURF + 0.082),
             (0.16, 0.10, 0.002), (0.10, 0.10, 0.10, 1.0))

    # ── Ashtray ──
    make_cyl("Ashtray_Body", (desk_cx + 0.65, desk_cy + 0.20, DSURF + 0.018),
             0.08, 0.035, COL_ASHTRAY, segments=12, axis='Z')
    make_cyl("Ashtray_Inside", (desk_cx + 0.65, desk_cy + 0.20, DSURF + 0.035),
             0.065, 0.005, (0.20, 0.18, 0.16, 1.0), segments=12, axis='Z')
    # A spent cigarette stubbed on the rim
    make_cyl("Ashtray_Butt", (desk_cx + 0.71, desk_cy + 0.22, DSURF + 0.036),
             0.005, 0.04, (0.92, 0.88, 0.74, 1.0), segments=4, axis='X')
    # Tiny ash trail
    make_cyl("Ashtray_Filter", (desk_cx + 0.69, desk_cy + 0.22, DSURF + 0.036),
             0.005, 0.012, (0.62, 0.50, 0.30, 1.0), segments=4, axis='X')

    # ── Rolodex ──
    rd_x, rd_y = desk_cx + 0.10, desk_cy + 0.22
    # Base
    make_box("Rolodex_Base", (rd_x, rd_y, DSURF + 0.022),
             (0.20, 0.12, 0.04), COL_ROLODEX)
    # Drum (cylinder, axis E-W)
    make_cyl("Rolodex_Drum", (rd_x, rd_y, DSURF + 0.080),
             0.060, 0.18, (0.92, 0.88, 0.78, 1.0), segments=10, axis='X')
    # Two side wheels
    for sgn in (-1, +1):
        make_cyl("Rolodex_Wheel_%+d" % sgn, (rd_x + sgn * 0.10, rd_y, DSURF + 0.080),
                 0.066, 0.010, COL_ROLODEX, segments=10, axis='X')
    # Top card visible (a cream rectangle on top of the drum)
    make_box("Rolodex_TopCard", (rd_x, rd_y, DSURF + 0.144),
             (0.16, 0.10, 0.0005), COL_PAPER)

    # ── Stack of papers (voicemail call logs etc.) ──
    for s in range(3):
        make_box("Desk_PaperStack_%d" % s,
                 (desk_cx + 0.50, desk_cy - 0.18, desk_top_z + 0.0225 + s * 0.004),   # (pass 386) desk_top_z is the top's centre: they lay inside it
                 (0.20, 0.28, 0.004),
                 (0.94, 0.90 - s * 0.02, 0.82 - s * 0.02, 1.0))


def build_office_chair():
    # Antonio's chair — facing south so he can see the AC + the
    # corner-across window in his peripheral vision.
    cx, cy = -0.50, 3.95   # north of the desk
    # Seat
    make_box("OfficeChair_Seat", (cx, cy, 0.48), (0.50, 0.50, 0.08), COL_LEATHER_OX)
    # Back
    make_box("OfficeChair_Back", (cx, cy + 0.22, 0.830), (0.50, 0.06, 0.60), COL_LEATHER_OX)
    # Central post
    make_cyl("OfficeChair_Post", (cx, cy, 0.24), 0.030, 0.44, COL_DESK_LEG, segments=6, axis='Z')
    # 5-star base
    for s in range(5):
        a = math.radians(72 * s)
        fx = cx + 0.24 * math.cos(a)
        fy = cy + 0.24 * math.sin(a)
        make_box("OfficeChair_Foot_%d" % s, (fx, fy, 0.04),
                 (0.08, 0.08, 0.06), COL_DESK_LEG)
        # the spoke from the post to the foot (2026-09-24: five feet and a
        # post that stopped 2 cm off the floor, none of them joined)
        make_tube("OfficeChair_Spoke_%d" % s, [(cx, cy, 0.05), (fx, fy, 0.05)], 0.018, COL_DESK_LEG, segments=5)


def build_back_stair_opening():
    """A square opening in the floor at the SW corner with a railing
    and the top of a staircase visible — Jimmy comes up this stair.
    The audible radio downstairs is implied by the opening.
    """
    op_cx, op_cy = -2.4, 1.0
    op_w, op_d = 0.90, 1.20
    # The opening — drawn as a darker floor patch (the stair down)
    make_box("BackStair_Opening", (op_cx, op_cy, -0.020),
             (op_w, op_d, 0.020),
             (0.10, 0.08, 0.06, 1.0))
    # Top step (visible as a slightly recessed darker step at the
    # opening's south edge)
    make_box("BackStair_TopStep", (op_cx, op_cy - op_d/2.0 + 0.10, -0.018),
             (op_w - 0.06, 0.20, 0.04),
             (0.34, 0.26, 0.18, 1.0))
    # Railing around three sides (open south so Jimmy can step up)
    rail_top_z = 0.96
    rail_thick = 0.04
    for nm, cx, cy, w, d in [
        ("BackStair_Rail_N", op_cx, op_cy + op_d/2.0 + 0.02, op_w + 0.10, rail_thick),
        ("BackStair_Rail_W", op_cx - op_w/2.0 - 0.02, op_cy + 0.06, rail_thick, op_d + 0.10),
        ("BackStair_Rail_E", op_cx + op_w/2.0 + 0.02, op_cy + 0.06, rail_thick, op_d + 0.10),
    ]:
        # Top rail
        make_box(nm + "_Top", (cx, cy, rail_top_z), (w, d, 0.04), COL_BRASS)
        # 4 vertical balusters under each rail
        for bi in range(4):
            if "_N" in nm:
                bx = op_cx - op_w/2.0 + bi * (op_w / 3.0)
                by = op_cy + op_d/2.0 + 0.02
            else:
                bx = cx
                by = op_cy - op_d/2.0 + bi * (op_d / 3.0)
            make_box(nm + "_Bal_%d" % bi, (bx, by, rail_top_z / 2.0),
                     (rail_thick, rail_thick, rail_top_z), COL_DESK_LEG)

    # A small radio at the floor level visible through the stair
    # opening · the crew's radio on a milk crate downstairs
    make_box("BackStair_Radio", (op_cx, op_cy, -0.18),
             (0.16, 0.12, 0.10), COL_RADIO_BODY)
    # The milk crate it sits on (visible silhouette)
    make_box("BackStair_MilkCrate", (op_cx, op_cy, -0.30),
             (0.30, 0.30, 0.22),
             (0.62, 0.20, 0.22, 1.0))   # dairy-red plastic


def build_wall_photo_and_clock():
    # Wall photograph of an early ember-and-ash crew on the north
    # wall (above the desk, behind Antonio's chair)
    make_box("CrewPhoto_Frame", (-0.50, ROOM_D - 0.12, 1.94),
             (0.72, 0.04, 0.50), COL_DESK_LEG)
    make_box("CrewPhoto_Mat", (-0.50, ROOM_D - 0.1425, 1.94),
             (0.66, 0.005, 0.44), COL_PAPER)
    # 5 darker rectangles · stylized crew members in the photo
    for ci in range(5):
        cx_off = -0.30 + ci * 0.15
        make_box("CrewPhoto_Person_%d" % ci,
                 (-0.50 + cx_off, ROOM_D - 0.1455, 1.94),
                 (0.06, 0.001, 0.16),
                 (0.38, 0.30, 0.22, 1.0))
    # Brass plaque under the photo
    make_box("CrewPhoto_Plaque", (-0.50, ROOM_D - 0.1015, 1.66),
             (0.36, 0.003, 0.04), COL_BRASS)

    # Wall clock — stopped at the canonical morning hour
    make_wall_clock("OfficeClock", (-2.900, 3.0, 2.10),
                    frozen_hour=11, frozen_min=14, facing='+X')


def build_guest_seating_and_filing():
    """Round out the office: two guest chairs (Jimmy / the older man
    come here) and a lateral filing cabinet against the west wall."""
    # Two guest chairs facing the desk (desk at cy=3.20; chairs south)
    for gi, gx in enumerate([-1.10, -0.10]):
        gy = 2.10
        make_box("Guest_%d_Seat" % gi, (gx, gy, 0.46), (0.46, 0.46, 0.06), COL_LEATHER_OX)
        make_box("Guest_%d_Back" % gi, (gx, gy - 0.22, 0.80), (0.46, 0.06, 0.62), COL_LEATHER_OX)
        for li, (lx, ly) in enumerate([(gx-0.19, gy-0.19), (gx+0.19, gy-0.19),
                                        (gx-0.19, gy+0.19), (gx+0.19, gy+0.19)]):
            make_box("Guest_%d_Leg_%d" % (gi, li), (lx, ly, 0.23),
                     (0.04, 0.04, 0.46), COL_DESK_LEG)
    # Lateral filing cabinet against the west wall
    fx, fy = -ROOM_W/2.0 + 0.32, 1.15
    make_box("Filing_Body", (fx, fy, 0.62), (0.50, 1.00, 1.24), (0.46, 0.42, 0.36, 1.0))
    for di in range(3):
        dz = 0.28 + di * 0.42
        make_box("Filing_Drawer_%d" % di, (fx + 0.24, fy, dz), (0.02, 0.90, 0.36),
                 (0.56, 0.52, 0.46, 1.0))
        make_box("Filing_Pull_%d" % di, (fx + 0.26, fy, dz), (0.02, 0.24, 0.03), COL_BRASS)
    # A stack of folders on top of the cabinet
    for si in range(3):
        make_box("Filing_Folder_%d" % si, (fx, fy - 0.10 + si*0.06, 1.26 + si*0.02),
                 (0.44, 0.34, 0.02), (0.72, 0.62, 0.42 - si*0.06, 1.0))
    # A small desk fan on the corner of the desk (blowing at the AC-hot room)
    fanx, fany = 0.30, 3.55
    make_cyl("DeskFan_Base", (fanx, fany, 0.78), 0.08, 0.04, COL_PHONE, segments=10, axis='Z')
    make_cyl("DeskFan_Post", (fanx, fany, 0.90), 0.02, 0.20, COL_PHONE, segments=6, axis='Z')
    make_cyl("DeskFan_Cage", (fanx, fany - 0.06, 1.02), 0.13, 0.06, COL_AC_GRILLE, segments=12, axis='Y')
    for bi in range(3):
        a = math.radians(120 * bi)
        make_box("DeskFan_Blade_%d" % bi,
                 (fanx + 0.05*math.cos(a), fany - 0.03, 1.02 + 0.05*math.sin(a)),
                 (0.09, 0.01, 0.04), (0.32, 0.30, 0.26, 1.0))


def build_ceiling_infra():
    make_smoke_detector("Smoke", (0.0, 1.5, CEIL))
    # Pendant light over the desk
    make_cyl("Pendant_Cord", (-0.50, 3.20, CEIL - 0.40),
             0.012, 0.80, (0.18, 0.16, 0.14, 1.0), segments=4, axis='Z')
    make_cyl("Pendant_Shade", (-0.50, 3.20, CEIL - 0.85),   # on the cord (2026-09-24: 11 cm under it)
             0.20, 0.10, (0.86, 0.78, 0.62, 1.0), segments=12, axis='Z')


def build_warehouse_2026_08():
    """THE WAREHOUSE BELOW (gauntlet FP draft 2, 2026-08-19).

    Six of the Chariot board's stations had no geometry — the
    office floated in a void. The board's own flavor text is the
    spec: "the warehouse below the office · exposed brick scarred
    with generations of graffiti · towering ceilings lost in
    shadow"; the kitchen rough-in "equipment ordered in march,
    arrived in june, wrong gauge for the gas line"; the salvage
    "reclaimed lumber, bricks pulled from a torn-down convent,
    copper pipe that turned out to be the wrong gauge"; the front
    stair, "the route clients will eventually take"; the Marigny
    sidewalk with its oaks and moss; and the corner across — "the
    streetlight, the dumpster shadow where the dark sedan parks."
    The sedan is NOT modeled; its absence is the point.

    Frame: the office (z 0..2.8) is a MEZZANINE box inside the
    warehouse volume; the warehouse floor — street level — is at
    z = -4.5.
    """
    WF = -4.5                      # warehouse floor z
    brick = (0.46, 0.32, 0.26, 1.0)
    brick_dk = (0.38, 0.26, 0.22, 1.0)
    slab = (0.40, 0.39, 0.37, 1.0)
    iron = (0.30, 0.26, 0.24, 1.0)
    rust = (0.48, 0.30, 0.22, 1.0)
    lumber = (0.56, 0.44, 0.30, 1.0)
    copper = (0.62, 0.38, 0.26, 1.0)
    # ── Shell · x -8..8, y 0..14, roof above the office roof ──
    make_box("WH_Slab", (0.0, 7.0, WF - 0.10), (16.6, 14.6, 0.20), slab)
    make_box("WH_Wall_W", (-8.0, 7.0, (WF + 4.2) / 2.0), (0.30, 14.0, 8.7), brick)
    make_box("WH_Wall_E", (8.0, 7.0, (WF + 4.2) / 2.0), (0.30, 14.0, 8.7), brick)
    make_box("WH_Wall_N", (0.0, 14.0, (WF + 4.2) / 2.0), (16.3, 0.30, 8.7), brick)
    # South wall carries the street face; a roll gate + man door.
    make_box("WH_Wall_S_W", (-5.2, -0.15, (WF + 4.2) / 2.0), (5.9, 0.30, 8.7), brick)
    make_box("WH_Wall_S_E", (5.2, -0.15, (WF + 4.2) / 2.0), (5.9, 0.30, 8.7), brick)
    make_box("WH_Wall_S_Header", (0.0, -0.15, 2.6), (4.6, 0.30, 3.2), brick)
    make_box("WH_RollGate", (0.0, -0.10, WF + 1.75), (4.4, 0.10, 3.5), iron)
    for gi in range(6):
        make_box("WH_RollGate_Rib_%d" % gi, (0.0, -0.04, WF + 0.45 + gi * 0.58),
                 (4.4, 0.02, 0.06), (0.24, 0.21, 0.20, 1.0))
    make_box("WH_Roof", (0.0, 7.0, 4.25), (16.6, 14.6, 0.25), (0.30, 0.28, 0.26, 1.0))
    # Clerestory band under the roof — the towering dark reads as
    # shadow with a thin light seam.
    for cw, cx2 in ((-1, -8.0), (1, 8.0)):
        make_box("WH_Clerestory_%+d" % cw, (cx2, 7.0, 3.55), (0.10, 12.0, 0.55),
                 (0.72, 0.70, 0.62, 0.55))
    # Graffiti strata on the brick — generations of it, low.
    for gi2, (gy, gw, gz2, col) in enumerate((
            (3.2, 2.6, WF + 1.3, (0.68, 0.30, 0.40, 1.0)),
            (6.8, 1.8, WF + 1.7, (0.30, 0.44, 0.62, 1.0)),
            (9.6, 3.1, WF + 1.1, (0.78, 0.66, 0.30, 1.0)),
            (12.0, 1.4, WF + 1.9, (0.40, 0.58, 0.36, 1.0)))):
        make_box("WH_Graffiti_W_%d" % gi2, (-7.83, gy, gz2), (0.02, gw, 0.85), col)
    for gi3, (gy3, gw3, col3) in enumerate((
            (4.6, 2.2, (0.62, 0.34, 0.52, 1.0)), (10.4, 2.8, (0.34, 0.36, 0.40, 1.0)))):
        make_box("WH_Graffiti_E_%d" % gi3, (7.83, gy3, WF + 1.5), (0.02, gw3, 0.9), col3)
    # ── Mezzanine support · steel posts under the office box ──
    for pi4, (px4, py4) in enumerate(((-2.8, 0.6), (2.8, 0.6), (-2.8, 4.6), (2.8, 4.6))):
        make_box("WH_MezzPost_%d" % pi4, (px4, py4, WF / 2.0), (0.24, 0.24, -WF), iron)
    make_box("WH_MezzDeck_Lip", (0.0, 2.5, -0.16), (6.8, 5.6, 0.12), iron)
    # ── FRONT STAIR · rusted iron, warehouse floor → office ──
    # Along the office's east flank; the client route.
    fs_x = 4.1
    n_steps = 12
    for si5 in range(n_steps):
        sz5 = WF + (si5 + 0.5) * (4.5 / n_steps)
        sy5 = 6.8 - si5 * 0.42
        make_box("FrontStair_Tread_%d" % si5, (fs_x, sy5, sz5), (1.0, 0.34, 0.05), rust)
    make_box("FrontStair_Stringer_W", (fs_x - 0.52, 4.5, WF / 2.0 + 0.2), (0.06, 5.4, 0.16), iron)
    make_box("FrontStair_Stringer_E", (fs_x + 0.52, 4.5, WF / 2.0 + 0.2), (0.06, 5.4, 0.16), iron)
    make_box("FrontStair_Rail", (fs_x + 0.55, 4.4, WF / 2.0 + 1.15), (0.04, 5.2, 0.05), rust)
    make_box("FrontStair_Landing", (fs_x, 1.8, -0.05), (1.2, 1.6, 0.10), iron)
    # ── SALVAGE PILES · NW quarter of the floor ──
    for li6, (lx6, ly6, lw6, ln6, lh6) in enumerate((
            (-5.8, 10.8, 0.5, 3.4, 0.55), (-5.1, 10.6, 0.45, 3.0, 0.38),
            (-6.3, 11.4, 0.4, 2.6, 0.30))):
        make_box("Salvage_Lumber_%d" % li6, (lx6, ly6, WF + lh6 / 2.0),
                 (lw6, ln6, lh6), lumber)
    # Convent bricks on a pallet, one course tumbled.
    make_box("Salvage_Pallet", (-5.6, 8.2, WF + 0.07), (1.3, 1.1, 0.14), lumber)
    make_box("Salvage_ConventBrick", (-5.6, 8.2, WF + 0.42), (1.1, 0.9, 0.56), brick_dk)
    make_box("Salvage_ConventBrick_Tumbled", (-4.8, 7.7, WF + 0.10), (0.5, 0.4, 0.20), brick_dk)
    # Copper pipe — the wrong gauge — bundled and leaning.
    for ci7 in range(4):
        make_cyl("Salvage_Copper_%d" % ci7, (-6.9 + ci7 * 0.10, 6.4, WF + 1.05),
                 0.035, 2.3, copper, segments=6)
    # ── KITCHEN ROUGH-IN · NE corner ──
    make_box("KitchenRough_Stub_N", (5.6, 13.4, WF + 0.60), (4.2, 0.12, 1.20), (0.82, 0.80, 0.76, 1.0))
    make_box("KitchenRough_Stub_E", (7.6, 12.0, WF + 0.60), (0.12, 2.8, 1.20), (0.82, 0.80, 0.76, 1.0))
    make_cyl("KitchenRough_GasLine", (6.2, 13.25, WF + 0.45), 0.03, 0.9, iron, segments=6, axis='Z')
    make_box("KitchenRough_GasCap", (6.2, 13.25, WF + 0.95), (0.10, 0.10, 0.08),
             (0.72, 0.20, 0.16, 1.0))
    for ki8, (kx8, ky8) in enumerate(((5.0, 12.2), (6.4, 11.6))):
        make_box("KitchenRough_Crate_%d" % ki8, (kx8, ky8, WF + 0.55), (1.1, 0.9, 1.10), lumber)
        make_box("KitchenRough_CrateLabel_%d" % ki8, (kx8, ky8 - 0.47, WF + 0.80),
                 (0.5, 0.01, 0.25), (0.90, 0.88, 0.82, 1.0))
    # ── BACK ALLEY · north of the shell ──
    make_box("Alley_Ground", (0.0, 15.6, WF - 0.09), (16.6, 3.0, 0.18), (0.30, 0.29, 0.28, 1.0))
    make_box("Alley_OppositeWall", (0.0, 17.2, WF + 3.0), (16.6, 0.25, 7.5), brick_dk)
    # (round 6) The door and its lamp were drawn INSIDE WH_Wall_N (y 13.85
    # .. 14.15): from the alley there was a bare wall and the lamp's light
    # sat in the brick. The door now has a leaf on each face, a frame on
    # the alley side, and the lamp is a gooseneck over it, out in the
    # alley (its practical: Prac_Alley_DoorLamp, at the bulb).
    al_y = 14.15                      # WH_Wall_N's alley face
    make_box("Alley_Door", (2.4, al_y + 0.04, WF + 1.05), (0.9, 0.08, 2.10), iron)
    make_box("Alley_Door_Inside", (2.4, 13.85 - 0.03, WF + 1.05), (0.9, 0.06, 2.10), iron)
    for fi, fx in enumerate((2.4 - 0.50, 2.4 + 0.50)):
        make_box("Alley_DoorFrame_%d" % fi, (fx, al_y + 0.05, WF + 1.10), (0.10, 0.10, 2.20), rust)
    make_box("Alley_DoorFrame_Head", (2.4, al_y + 0.05, WF + 2.25), (1.10, 0.10, 0.10), rust)
    make_box("Alley_Door_Bar", (2.4 + 0.28, al_y + 0.10, WF + 1.05), (0.04, 0.04, 0.24), rust)
    lz = WF + ALLEY_LAMP_Z
    make_box("Alley_DoorLamp_Plate", (2.4, al_y + 0.01, lz + 0.18), (0.14, 0.02, 0.14), iron)
    make_box("Alley_DoorLamp_Arm", (2.4, al_y + 0.17, lz + 0.18), (0.03, 0.30, 0.03), iron)
    make_box("Alley_DoorLamp_Drop", (2.4, ALLEY_LAMP_Y, lz + 0.11), (0.03, 0.03, 0.14), iron)
    make_taper_cyl("Alley_DoorLamp", (2.4, ALLEY_LAMP_Y, lz), 0.17, 0.05, 0.10,
                   (0.24, 0.34, 0.30, 1.0), segments=12)
    make_cyl("Alley_DoorLamp_Bulb", (2.4, ALLEY_LAMP_Y, lz - 0.06), 0.045, 0.06,
             (0.98, 0.88, 0.60, 1.0), segments=10)
    make_box("Alley_SmokeCrate", (3.4, 14.7, WF + 0.22), (0.5, 0.5, 0.44), lumber)
    make_cyl("Alley_ButtCan", (3.0, 14.5, WF + 0.30), 0.09, 0.60, iron, segments=8)
    # ── SIDEWALK + CORNER ACROSS · south, street level ──
    make_box("Sidewalk_Band", (0.0, -1.6, WF - 0.08), (16.6, 2.4, 0.16), (0.62, 0.60, 0.56, 1.0))
    make_box("Street_Band", (0.0, -5.2, WF - 0.12), (16.6, 4.8, 0.12), (0.22, 0.22, 0.23, 1.0))
    # Ancient oaks dripping moss (two, flanking).
    for oi9, ox9 in enumerate((-7.4, 6.5)):
        make_cyl("Oak_%d_Trunk" % oi9, (ox9, -1.5, WF + 1.6), 0.35, 3.2, (0.36, 0.28, 0.22, 1.0), segments=8)
        make_cyl("Oak_%d_Crown" % oi9, (ox9, -1.7, WF + 4.4), 2.6, 2.4, (0.30, 0.40, 0.24, 1.0), segments=10)
        make_box("Oak_%d_Moss_A" % oi9, (ox9 - 1.2, -2.4, WF + 2.9), (0.10, 0.16, 1.1), (0.52, 0.56, 0.42, 1.0))
        make_box("Oak_%d_Moss_B" % oi9, (ox9 + 1.0, -1.0, WF + 3.1), (0.10, 0.14, 0.9), (0.52, 0.56, 0.42, 1.0))
    # Wrought-iron balcony rusting into lacework, on the facade.
    make_box("Balcony_Deck", (-3.0, -0.55, 0.35), (3.6, 0.9, 0.08), iron)
    for bi10 in range(9):
        make_box("Balcony_Baluster_%d" % bi10, (-4.6 + bi10 * 0.4, -0.98, 0.85), (0.03, 0.03, 0.95), rust)
    make_box("Balcony_Rail", (-3.0, -0.98, 1.35), (3.7, 0.05, 0.05), rust)
    # THE CORNER ACROSS · streetlight + dumpster; the sedan absent.
    make_cyl("Corner_Streetlight_Pole", (-9.5, -6.8, WF + 2.6), 0.10, 5.2, iron, segments=8)
    make_box("Corner_Streetlight_Head", (-9.2, -6.8, WF + 5.1), (0.7, 0.25, 0.20), (0.92, 0.86, 0.62, 1.0))
    make_box("Corner_Dumpster", (-10.6, -5.6, WF + 0.65), (1.9, 1.1, 1.30), (0.24, 0.34, 0.30, 1.0))
    make_box("Corner_Dumpster_Lid", (-10.6, -5.6, WF + 1.34), (1.95, 1.15, 0.08), (0.20, 0.28, 0.26, 1.0))
    make_box("Corner_Curb", (-9.0, -4.1, WF - 0.02), (3.6, 0.5, 0.18), (0.58, 0.56, 0.52, 1.0))
    # The tripod work light by the salvage — a renovation's one
    # honest interior fixture, and the practical the scene needs.
    make_cyl("WorkLight_Leg_A", (-4.15, 6.65, WF + 0.55), 0.025, 1.10,
             (0.80, 0.62, 0.16, 1.0), segments=6)
    make_cyl("WorkLight_Leg_B", (-3.85, 6.70, WF + 0.55), 0.025, 1.10,
             (0.80, 0.62, 0.16, 1.0), segments=6)
    make_cyl("WorkLight_Leg_C", (-4.00, 6.95, WF + 0.55), 0.025, 1.10,
             (0.80, 0.62, 0.16, 1.0), segments=6)
    make_box("WorkLight_Head", (-4.0, 6.75, WF + 1.22), (0.34, 0.20, 0.24),
             (0.90, 0.86, 0.72, 1.0))
    make_box("WorkLight_Cage", (-4.0, 6.63, WF + 1.22), (0.30, 0.02, 0.20),
             (0.30, 0.28, 0.26, 1.0))



def build_warehouse_d2_2026_08():
    """D2 SURFACE BREAKUP for the warehouse (draft 2 of the set).

    A renovation floor wears BACKWARDS: concrete dust settles
    everywhere, so the traffic lines are the PALE-CLEAN part —
    boots clear the dust where work actually moves (gate → stair,
    stair → salvage, door → alley). Standing zones go the other
    way: sawdust builds up around the lumber, mortar dust around
    the brick pallet, and the roll gate's threshold carries the
    water stain of every rain that blew under it.
    """
    WF = -4.5
    dust = (0.52, 0.50, 0.47, 1.0)       # settled concrete dust
    cleared = (0.42, 0.41, 0.39, 1.0)    # slab where boots cleared it
    sawdust = (0.62, 0.52, 0.36, 1.0)
    mortar = (0.56, 0.50, 0.44, 1.0)
    rain = (0.30, 0.29, 0.28, 1.0)
    # The dust field: big soft patches of settle, heaviest in the
    # corners nobody works.
    for di2, (dx3, dy3, dr3) in enumerate((
            (-6.4, 12.6, 1.6), (6.6, 3.2, 1.4), (-6.2, 2.8, 1.3),
            (2.0, 12.6, 1.2), (-3.0, 12.0, 1.0))):
        make_cyl("WH_Dust_%d" % di2, (dx3, dy3, WF + 0.006), dr3, 0.004,
                 dust, segments=10)
    # The cleared lanes — where the work walks.
    from _props.detail import make_traffic_wear, make_floor_stain
    make_traffic_wear("WH_Lane_GateStair",
                      [(0.0, 1.0), (2.0, 3.5), (3.8, 6.0)],
                      width=0.9, floor_z=WF + 0.01, tint=cleared)
    make_traffic_wear("WH_Lane_Salvage",
                      [(2.5, 5.5), (-1.5, 7.0), (-4.8, 8.8)],
                      width=0.8, floor_z=WF + 0.01, tint=cleared)
    make_traffic_wear("WH_Lane_Alley",
                      [(1.5, 9.0), (2.3, 12.0), (2.4, 13.8)],
                      width=0.7, floor_z=WF + 0.01, tint=cleared)
    # Sawdust around the lumber; mortar dust around the pallet.
    make_floor_stain("WH_Sawdust", (-5.6, 10.6), radius=0.9,
                     floor_z=WF + 0.012, tint=sawdust, segments=10)
    make_floor_stain("WH_MortarDust", (-5.5, 8.1), radius=0.55,
                     floor_z=WF + 0.012, tint=mortar, segments=9)
    # The roll gate's rain line — a dark threshold band and two
    # finger stains reaching in where water found the slope.
    make_box("WH_RainBand", (0.0, 0.35, WF + 0.008), (4.6, 0.5, 0.005), rain)
    make_floor_stain("WH_RainFinger_A", (-1.2, 1.0), radius=0.35,
                     floor_z=WF + 0.007, tint=rain, segments=8)
    make_floor_stain("WH_RainFinger_B", (0.9, 1.2), radius=0.28,
                     floor_z=WF + 0.007, tint=rain, segments=8)
    # Wall tint: a damp-rise band at the brick base (old warehouse
    # walls wick), and the ghost line of a demolished partition —
    # a pale stripe across the slab where a wall stood for decades.
    for wname, wx3, wl in (("W", -7.82, 13.6), ("E", 7.82, 13.6)):
        make_box("WH_DampRise_%s" % wname, (wx3, 7.0, WF + 0.5),
                 (0.03, wl, 1.0), (0.40, 0.29, 0.24, 1.0))
    make_box("WH_GhostWall", (1.5, 8.6, WF + 0.005), (0.24, 6.8, 0.004),
             (0.58, 0.56, 0.52, 1.0))
    # Mezzanine kick scuffs where ladders and shoulders hit the
    # office box's underside edge.
    make_box("WH_Mezz_Scuff", (0.0, 0.55, -0.28), (5.6, 0.03, 0.14),
             (0.30, 0.27, 0.25, 1.0))


def main():
    clear_scene()
    build_shell()
    build_the_cypress_beam()
    build_window_ac()
    build_corner_across_window()
    build_desk_and_props()
    build_office_chair()
    build_guest_seating_and_filing()
    build_back_stair_opening()
    build_wall_photo_and_clock()
    build_ceiling_infra()
    build_warehouse_2026_08()
    build_warehouse_d2_2026_08()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                         "../../../assets/3d/locales/ember_ash_office.glb"))
    print(f"\n[build_ember_ash_office] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
