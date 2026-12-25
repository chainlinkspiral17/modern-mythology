"""Sam's Bedroom — vol6 — SAM MILLER, upstairs at 1428 Meadowlark Circle
(Chief Miller's daughter; she works the Kwik Stop eight to four and
drives the Corolla).

DRAFT 5 (2026-10-09, the overnight run): THE WRONG PERSON. Drafts 1-4
dressed this as "Sam (the kid protagonist; into Cosmic Comics and video
games) ... boyish ... his door": a captain's bed, comic longboxes, a CRT
and a console, a skateboard, stickers on HIS door. Every scene that uses
the preset (vol6 ch0, ch1, ch3, ch4, ch5, ch6, ch15) is Sam Miller's:
  "She looks around her cornflower blue bedroom. The fan is still going.
   The fan still clicks on the third rotation, then the sixth, then the
   ninth." · "She is at her desk now, in her pajamas, with the lamp on
   against the grey of the storm. She is making a list ... WEDNESDAY
   LIST." · "She crosses to the window. She looks out at the cul-de-sac
   ... The NexCorp logo on the mailbox" · "Outside, the cracked
   sprinkler head throws its angled jet across the sidewalk" · "Sam's
   phone, on her dresser, buzzes." · "She wakes at 03:04. She writes the
   dream down." · "She goes to the closet. She gets dressed for work."
Rebuilt as hers:
  - cornflower-blue walls, white trim, a light carpet;
  - THE FAN: a five-blade ceiling fan with its light kit and pull chain;
  - the window on the cul-de-sac (sheers and drapes), and past it, two
    floors down, the front lawn with THE CRACKED SPRINKLER throwing its
    arc onto the sidewalk's grey stripe, the street, the houses across,
    the mailboxes with the NexCorp logo;
  - the bed with the nightstand, the lamp, the dream notebook;
  - the desk with the lamp, the legal pad (the WEDNESDAY LIST), the
    corkboard over it (the shift schedule, a photo strip);
  - the dresser with her phone, the mirror, the Kwik Stop name tag;
  - the closet, the Kwik Stop polo hanging on its door for the morning;
  - a bookshelf, a laundry basket, a rug, her door.
Coordinate frame: Blender Z-up. y=0 is the door (S) wall; the window is
in the N wall over the cul-de-sac. glTF export remaps to Godot (x, z, -y).

DRAFT 6 (2026-12-25): DEEP ENOUGH TO BE PAINTED. Andy, of the volume 6
prologue: "the vol 6 prologue locales are going to need a deeper build. they
break too easily." The painter sees only the shapes, as pale clay, so every
shape is a thing now (the shared kit _props/deep_in.py), and the room is
lived in:
  - the bed she has just been lying in (ch0: "She lies on her back", then
    "She sits up"): the quilt thrown back in a diagonal, the sheet creased,
    a dent in her pillow; a panelled headboard, box spring, slats;
  - the closet is a room of its own behind a cut opening, one door slid
    back: clothes on a rail, boxes, shoes; the work polo on its hanger;
  - panelling round the lower walls, a panelled ceiling with a coved
    crown, boards on the floor (draft 5 had chosen a carpet; no scene names
    one, and a bare carpet is a hole in the picture), a sash window with a
    stool and an apron, curtains with folds, a dresser with one drawer not
    quite shut, the mirror with things tucked in its frame, a desk with
    drawers, the corkboard thick with what she keeps ("It's evidence");
  - things on every wall and in every corner; no flat tints on the floor;
  - outside, one floor down (it said two): the porch roof under the window,
    her lawn, the walk with the sprinkler, the street and its round end to
    the left (the Miller lot is the one nearest the bulb in
    build_meadowlark_circle.py, and this window looks south at the street,
    so east is to the left), houses, roofs, woods, the water tower.
HER DOOR IS SHUT, because the text shuts it: ch1 "Upstairs. Door shut.", ch2
"at her desk with the door shut", ch9 "a daughter's bedroom door at the top
of the stairs that has been, all summer, closed". ch1 plays in this same view
as the prologue. Only ch5 finds it open for a page (sam_bedroom_night), and
then "She closes the door behind her." LANDING_OPEN_DEG > 0 builds it ajar
with the landing, the stairwell's railing and the hall behind it, for the day
that page has a view of its own.
Her phone stays on the dresser (ch6, ch7: "face-up on her dresser"; the
prologue's phone insert looks there too): one phone, not two.

DRAFT 7 (2026-12-25): FITTED TO THE PICTURES ANDY HAS PAINTED. Eight angles were painted over draft 5's simple set. The
paintings stay, so the set stands where they have things (plan v6_sam_bedroom, its first eight cameras; paint that belongs nowhere is on
the skip list, tools/splat/fixes/v6_sam_bedroom.json):
  - every piece measured out of the paintings by ray and by triangulation. Where two disagree angle 1 wins, then the one that sees it best;
  - the ceiling 16 cm higher, taller doors, the window's head at 2.40 under a blind, dark curtains on a black rod;
  - dark wood: a low bed on posts, dresser, desk, bookcase; a carpet again; a narrow side door by the dresser with a shirt over it;
  - out: draft 6's panelling, coffers, open closet, low shelf, box fan, cartons, peg rail, photo lines and the water tower;
  - thin layers (posters, papers) stand 7 mm apart, because the painted set keeps places in steps of 3 mm;
  - across the street low gabled houses, 12 m deeper in their lots, with trees behind: the painted skyline.
The work polo stays red here as the older drafts have it; the paintings show a navy one with a star on it. No scene gives its colour.

Draft 8 targets: the bed's foot and the desk are a middle between paintings that put them up to 40 cm apart, so their edges carry some
wrong paint; the fan's blades turning (Fan_Blades is a part of its own); her figure in the bed for the asleep views; the flat hero cards
of the bed print, the curtains and the window retired (tools/meshy_roster.json: they hang where draft 5 had those things); a view of its
own for ch5's open door.
"""
import math
import os, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import geometry as GEO
from _props import deep_in as D
from _props import deep_out as O
from _props import deep_works as WK
from _props.objects import make_smartphone
from _props.geometry import clear_scene, make_box, make_cyl, make_lathe, make_tube, make_rot_box, export_glb
from _props.structure import make_wall, make_wall_with_openings
from _props.detail import make_light_switch, make_wall_outlet

ROOM_W = 4.8; ROOM_D = 5.6; CEIL = 2.76      # was 2.60: angles 1, 2, 4 and 8 paint the crown 15 to 30 cm higher
XW, XE, YS, YN = -ROOM_W / 2.0 + 0.10, ROOM_W / 2.0 - 0.10, 0.10, ROOM_D - 0.10     # the walls' faces
PAL_WALL = {"wall": (0.50, 0.62, 0.86, 1.0), "baseboard": (0.92, 0.92, 0.90, 1.0)}   # cornflower blue, white trim
COL_CARPET = (0.62, 0.57, 0.50, 1.0)
COL_WOOD = (0.36, 0.23, 0.14, 1.0); COL_WOOD_DK = (0.26, 0.16, 0.10, 1.0)      # the dark wood every painting has
COL_NAVY = (0.17, 0.19, 0.27, 1.0); COL_CHECK = (0.30, 0.32, 0.40, 1.0)
COL_OAK = (0.66, 0.52, 0.36, 1.0); COL_OAK_DK = (0.54, 0.42, 0.28, 1.0)
COL_WHITE = (0.92, 0.92, 0.90, 1.0)
COL_BEDDING = (0.90, 0.90, 0.88, 1.0); COL_QUILT = (0.22, 0.25, 0.36, 1.0)
COL_KWIK = (0.78, 0.18, 0.16, 1.0)       # the Kwik Stop red
DOOR = (1.235, 1.18, 0.91, 2.36)          # x, z middle, width, height
WIN = (0.0, 1.5875, 1.65, 1.625)            # 2026-11-10 ("look at windows, if they are too small"): was 1.30 x 1.10, sill 0.95; its head at 2.40 now, as painted
CLOSET = (0.98, 1.05, 1.20, 2.10)        # y, z middle, width, height
SIDE = (0.865, 1.620)                    # the narrow door on the W wall: y from, to (its casing)
DESK = (2.00, 3.42, 0.82, 0.58)          # y from, to, height, depth
NIGHT = (-2.10, 4.675)                    # the nightstand
GROUND = -3.40                           # the lawn, one floor down
LANDING_OPEN_DEG = 0.0                   # her door is shut in the text (see above); 30 builds the landing behind it


def build_shell():
    make_box("Subfloor_Slab", (0.0, ROOM_D / 2.0, -0.066), (ROOM_W + 0.4, ROOM_D + 0.4, 0.10), (0.40, 0.32, 0.24, 1.0))
    make_box("Carpet", (0.0, ROOM_D / 2.0, -0.008), (ROOM_W + 0.4, ROOM_D + 0.4, 0.016), COL_CARPET)      # a carpet, wall to wall: angles 1, 3 and 5 paint one
    GEO.AUTO_CHAMFER = False                        # the piers of a cut wall meet flush: a cut edge drew a groove over every door
    make_wall("Wall_W", (-ROOM_W / 2.0, ROOM_D / 2.0, 0), length=ROOM_D + 0.4, height=CEIL, axis='Y', palette=PAL_WALL, with_baseboard=False)
    make_wall("Wall_E", (ROOM_W / 2.0, ROOM_D / 2.0, 0), length=ROOM_D + 0.4, height=CEIL, axis='Y', palette=PAL_WALL, with_baseboard=False)
    make_wall_with_openings("Wall_N", (0.0, ROOM_D, 0), length=ROOM_W + 0.4, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=0, openings=[WIN])
    make_wall_with_openings("Wall_S", (0.0, 0.0, 0), length=ROOM_W + 0.4, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=0, openings=[DOOR])
    GEO.AUTO_CHAMFER = True
    make_box("Ceil_Slab", (0.0, ROOM_D / 2.0, CEIL + 0.05), (ROOM_W + 0.4, ROOM_D + 0.4, 0.10), (0.94, 0.94, 0.92, 1.0))
    D.make_crown("Room", [((XW, YS), (XW, YN), '+X'), ((XE, YS), (XE, YN), '-X'), ((XW, YN), (XE, YN), '-Y'), ((XW, YS), (XE, YS), '+Y')], CEIL, col=COL_WHITE)
    dx, dw = DOOR[0], DOOR[2] / 2.0 + 0.080
    c0, c1 = CLOSET[0] - CLOSET[2] / 2.0 - 0.080, CLOSET[0] + CLOSET[2] / 2.0 + 0.080
    D.make_skirting("Room", [((XW, YS), (dx - dw, YS), '+Y'), ((dx + dw, YS), (XE, YS), '+Y'), ((XE, YS), (XE, c0), '-X'), ((XE, c1), (XE, YN), '-X'),
                             ((XW, YS), (XW, SIDE[0]), '+X'), ((XW, SIDE[1]), (XW, YN), '+X'), ((XW, YN), (XE, YN), '-Y')], h=0.140, t=0.020, col=COL_WHITE)
    # her door: a six-panel leaf in a deep casing, shut
    D.make_real_door("Bedroom_Door", dx, 0.0, axis='X', hinge=1, swing=1, open_deg=LANDING_OPEN_DEG, w=DOOR[2], h=DOOR[3], col=COL_WHITE)
    if LANDING_OPEN_DEG > 0:
        D.make_landing("Landing", dx, 0.0, '-Y')
    else:
        make_box("Bedroom_Door_Beyond", (dx, -0.11, DOOR[3] / 2.0), (DOOR[2] + 0.10, 0.02, DOOR[3] + 0.06), (0.80, 0.78, 0.72, 1.0))     # the landing's side: nothing shows round a shut door
    make_light_switch("Switch_Door", (0.575, 0.0), axis='X', face_sign=1, z=1.44)
    build_side_door()


def build_side_door():
    """The narrow door the paintings have on the W wall by the corner: a white leaf in its casing, its lower part a board of dark
    wood with a ledge, a navy work shirt on a hanger over it (angles 1, 4, 5, 7 and 8 all show it)."""
    y0, y1, h = SIDE[0], SIDE[1], 2.50
    S = D.Solid(D.frame_to(XW, (y0 + y1) / 2.0, '+X'))
    w = y1 - y0
    for sx in (-1, 1):
        S.box((sx * (w / 2 - 0.045), 0.015, h / 2), (0.090, 0.030, h), COL_WHITE, 0.004)
    S.box((0, 0.018, h - 0.050), (w + 0.03, 0.036, 0.100), COL_WHITE, 0.005)
    S.box((0, 0.008, (h - 0.10) / 2), (w - 0.17, 0.016, h - 0.10), (0.88, 0.88, 0.86, 1.0))
    S.emit("Side_Door_Casing")
    B = D.Solid(D.frame_to(XW, (y0 + y1) / 2.0, '+X'))
    B.box((0, 0.020, 0.56), (w - 0.18, 0.040, 1.12), COL_WOOD, 0.004)
    B.box((0, 0.030, 1.135), (w - 0.17, 0.060, 0.030), COL_WOOD_DK, 0.004)
    B.emit("Side_Door_Lower_Board")
    hang_shirt("Side_Door_Shirt", XW + 0.080, 1.130, 2.340, '+X', w=0.550, sleeve=0.530, drop=1.010, col=COL_NAVY)


def hang_shirt(name, x, y, z, out, w=0.60, sleeve=0.42, drop=0.95, col=(0.2, 0.2, 0.28, 1.0), seed=1):
    """A polo shirt flat on its hanger, front to the room: (x, y, z) the hook's top. One closed outline, 5 cm deep, so that a painted
    shirt lies on it: the collar, sloping shoulders, short sleeves standing off, a body that widens a little to the hem."""
    S = D.Solid(D.frame_to(x, y, out))
    zt = z - 0.105                                  # the collar's top
    hw = w / 2.0
    n = 16
    body = hw * 0.70
    rings = []
    lo = z - drop
    for zz, b, d in [(zt, 0.060, 0.020), (zt - 0.040, 0.100, 0.028), (zt - 0.085, hw * 0.52, 0.032), (zt - 0.14, body, 0.036), (zt - 0.34, body * 0.97, 0.038), ((zt + lo) / 2 - 0.08, body * 0.97, 0.038), (lo + 0.12, body * 1.02, 0.040), (lo, body * 1.03, 0.038)]:
        rings.append([(b * math.copysign(abs(math.cos(t)) ** 0.6, math.cos(t)), d * math.sin(t) * (1.0 + 0.10 * math.sin(6 * t + 5 * zz)), zz) for t in [2 * math.pi * k / n for k in range(n)]])
    S.loft(rings, col)
    for sg in (-1, 1):                              # the sleeves
        S.limb([(sg * hw * 0.34, 0.0, zt - 0.105), (sg * hw * 0.60, 0.004, zt - 0.215), (sg * (hw - 0.072), 0.006, zt - sleeve + 0.03)], [(0.045, 0.024), (0.066, 0.032), (0.072, 0.032)], col, 12, flat=(0, 1, 0))
        S.box((sg * 0.050, 0.030, zt - 0.028), (0.080, 0.014, 0.046), D._tint(col, 0.85), 0.004, pitch=sg * 0.45)
    S.limb([(-hw * 0.52, -0.004, zt - 0.070), (0, -0.004, zt + 0.006), (hw * 0.52, -0.004, zt - 0.070)], (0.012, 0.012), COL_WOOD, 6)
    S.tube([(0, -0.004, zt), (0, -0.004, zt + 0.045), (0.022, -0.004, zt + 0.070), (0.006, -0.004, zt + 0.098), (-0.016, -0.004, zt + 0.082)], 0.007, D.IRON, 6)
    S.emit(name)


def build_fan():
    """THE FAN — "The fan still clicks on the third rotation." The canopy, the downrod, the motor, five blades on their
    irons, the bowl of the light, the pull chains. Where angle 1 paints it, to a few pixels: blades 2.28 up, 0.82 long, turned -26.7 degrees."""
    fx, fy = 0.025, 2.90
    S = D.Solid(lambda p: (fx + p[0], fy + p[1], p[2]))
    met = (0.20, 0.17, 0.15, 1.0)
    S.lathe((0, 0, 0), [(0.0, CEIL - 0.110), (0.030, CEIL - 0.110), (0.060, CEIL - 0.085), (0.085, CEIL - 0.030), (0.088, CEIL), (0.0, CEIL)], met, 20, 'Z', True)
    S.lathe((0, 0, 0), [(0.0, 2.44), (0.017, 2.44), (0.017, CEIL - 0.10), (0.0, CEIL - 0.10)], met, 12)
    S.lathe((0, 0, 0), [(0.0, 2.255), (0.085, 2.255), (0.105, 2.275), (0.138, 2.300), (0.146, 2.330), (0.146, 2.395), (0.125, 2.430), (0.060, 2.448), (0.030, 2.475), (0.0, 2.475)], met, 28, 'Z', True)
    S.lathe((0, 0, 0), [(0.0, 2.125), (0.045, 2.130), (0.095, 2.155), (0.126, 2.200), (0.132, 2.245), (0.110, 2.262), (0.0, 2.262)], (0.97, 0.95, 0.88, 1.0), 24, 'Z', True)
    S.lathe((0, 0, 0), [(0.0, 2.092), (0.010, 2.098), (0.014, 2.112), (0.020, 2.122), (0.0, 2.130)], met, 12)
    for u, v, z0 in ((0.018, 0.02, 1.90), (-0.022, -0.02, 1.96)):
        S.tube([(u, v, 2.12), (u, v, z0)], 0.0050, D.BRASS, 6)
        S.lathe((u, v, z0 - 0.030), [(0.0, 0.0), (0.012, 0.006), (0.013, 0.022), (0.0, 0.036)], met, 8)
    S.emit("Fan_Fan_Body")
    B = D.Solid(lambda p: (fx + p[0], fy + p[1], p[2]))
    zb, r = 2.285, 0.82
    for k in range(5):
        a = math.radians(-26.7) + 2 * math.pi * k / 5
        ca, sa, cp, sp = math.cos(a), math.sin(a), math.cos(0.20), math.sin(0.20)
        Pt = lambda l, b, h, ca=ca, sa=sa: (l * ca - (b * cp - h * sp) * sa, l * sa + (b * cp - h * sp) * ca, zb + b * sp + h * cp)
        out = [(0.215, -0.050), (0.260, -0.060), (r * 0.70, -0.070), (r - 0.050, -0.074), (r - 0.012, -0.060), (r, -0.030), (r, 0.030), (r - 0.012, 0.060), (r - 0.050, 0.074), (r * 0.70, 0.070), (0.260, 0.060), (0.215, 0.050)]
        n = len(out)
        B.add([Pt(l, b, -0.012) for l, b in out] + [Pt(l, b, 0.012) for l, b in out], [list(reversed(range(n))), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], COL_WOOD_DK)
        B.limb([(0.100 * ca, 0.100 * sa, zb + 0.010), Pt(0.230, 0, -0.018), Pt(0.300, 0, -0.017)], [(0.022, 0.011), (0.028, 0.009), (0.036, 0.007)], met, 8, smooth=False)
    B.emit("Fan_Blades")


def build_window():
    """The window on the cul-de-sac, a blind drawn a third down in its head, dark checked curtains; past it, one floor down, the street."""
    wx, wz, ww, wh = WIN
    z0, z1 = wz - wh / 2.0, wz + wh / 2.0
    S = D.Solid(D.frame_to(wx, ROOM_D, '-Y'))       # v: into the room from the wall's middle; the wall's face is at 0.10
    f = 0.045
    for sx in (-1, 1):
        S.box((sx * (ww / 2 - f / 2), 0.0, wz), (f, 0.202, wh), COL_WHITE)
        S.box((sx * (ww / 2 - 0.004), 0.111, (z0 + z1) / 2), (0.086, 0.024, wh + 0.02), COL_WHITE, 0.004)
    S.box((0, 0.0, z1 - f / 2), (ww - 2 * f, 0.202, f), COL_WHITE)
    S.box((0, -0.02, z0 + f / 2), (ww - 2 * f, 0.160, f), COL_WHITE)
    S.box((0, -0.010, wz), (0.074, 0.070, wh - 2 * f), COL_WHITE, 0.004)
    for sx in (-1, 1):                              # the meeting rail
        S.box((sx * (ww / 4 - 0.004), -0.012, 1.530), (ww / 2 - f - 0.036, 0.040, 0.046), COL_WHITE, 0.004)
    S.box((0, 0.114, z1 + 0.022), (ww + 0.080, 0.028, 0.110), COL_WHITE, 0.004)
    S.box((0, 0.120, z1 + 0.084), (ww + 0.12, 0.040, 0.022), COL_WHITE, 0.004)
    S.box((0, 0.150, z0 - 0.034), (ww + 0.18, 0.200, 0.036), COL_WHITE, 0.008)
    S.box((0, 0.112, z0 - 0.092), (ww + 0.10, 0.024, 0.080), COL_WHITE, 0.004)
    S.emit("Window_Frame")
    G_ = D.Solid(D.frame_to(wx, ROOM_D, '-Y'))
    G_.box((0, -0.016, wz), (ww - 2 * f - 0.004, 0.006, wh - 2 * f - 0.004), (0.62, 0.70, 0.78, 0.45))
    G_.emit("Window_Glass")
    B = D.Solid(D.frame_to(wx, ROOM_D, '-Y'))       # the blind: a head box, closed slats, the bottom rail
    zb = 2.155
    B.box((0, 0.055, z1 - f - 0.022), (ww - 2 * f - 0.012, 0.050, 0.044), COL_WHITE, 0.004)
    n = 7
    for k in range(n):
        zz = zb + 0.030 + (z1 - f - 0.050 - zb - 0.030) * (k + 0.5) / n
        B.box((0, 0.055, zz), (ww - 2 * f - 0.020, 0.010, (z1 - f - 0.050 - zb - 0.030) / n + 0.006), (0.84, 0.84, 0.82, 1.0), 0.0, roll=0.30)
    B.box((0, 0.055, zb + 0.014), (ww - 2 * f - 0.018, 0.030, 0.028), COL_WHITE, 0.004)
    B.emit("Window_Blind")
    D.make_curtain_pair("Window", wx, YN, '-Y', w=1.70, z_top=2.575, z_bot=0.215, off=0.200, pane=0.390, over=0.320, folds=5, deep=0.036, col=(0.20, 0.22, 0.31, 1.0), rod_col=(0.17, 0.15, 0.14, 1.0),
                        names=("Curtain_Drape_E", "Curtain_Drape_W"), seed=4)     # (the kit's left hand is the room's east)
    build_street()


def build_street():
    """What she looks down on: "Outside, the busted sprinkler head flicks its crooked little jet across the sidewalk."
    u runs to the right as she looks out, v away from the house."""
    g = GROUND
    lawn = 8.3
    # the paintings have low houses with gables across the street, their ridges near the horizon: the kit's five stand deeper in
    # their lots here (12 m), and the two tall ones are made low
    kit = O.make_town_house

    def one_storey(prefix, cx, cy, *q, **k):
        k.update(stories=1, roof_kind='gable')
        return kit(prefix, cx, cy + 12.0, *q, **k)
    O.make_town_house = one_storey
    try:
        w = O.make_window_world("View_Front", "N", ROOM_D, 0.0, "front", ground_z=g, seed=4, win=(WIN[2], WIN[3], WIN[1]), outer=0.10, lower_roof=True, lawn=lawn, reach=88.0, skip=('lamp', 'trees'))
    finally:
        O.make_town_house = kit
    P = w['P']
    s0, s1 = w['street']
    # the street's round end, to the left: the Miller house is the lot nearest it
    bu, bv, r = -11.0, (s0 + s1) / 2.0, 7.6
    S = O.Shape(lambda q: P(*q))
    ring = lambda rr, a0, a1, n: [(bu + rr * math.cos(a0 + (a1 - a0) * k / n), bv + rr * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
    S2 = D.Solid(lambda q: P(*q))
    S2.prism(ring(r, 0.0, 2 * math.pi, 40)[:-1], -0.10, 0.075, (0.31, 0.31, 0.33, 1.0))
    a = math.asin(3.35 / r)
    for ra, rb, zt, n, col in ((r, r + 0.42, 0.10, 44, (0.56, 0.55, 0.52, 1.0)), (r + 0.42, r + 0.60, 0.19, 44, (0.62, 0.61, 0.58, 1.0)), (r + 0.60, r + 1.80, 0.13, 26, (0.64, 0.63, 0.60, 1.0))):
        ii, oo = ring(ra, a, 2 * math.pi - a, n), ring(rb, a, 2 * math.pi - a, n)
        for k in range(n):
            e = 0.0 if n == 44 else 0.03 / (rb - ra)
            S2.prism([ii[k], oo[k], oo[k + 1], ii[k + 1]], -0.10, zt, D._tint(col, 1.0 + 0.05 * (((k * 7) % 5) - 2) / 2.0))
    # past the round end the street stops: grass, the end house's drive
    S2.box((bu - r - 1.75 - 45.0, bv, 0.0), (90.0, 13.0, 0.15), (0.33, 0.44, 0.25, 1.0))
    S2.box((bu - r - 1.6 - 3.0, bv - 2.6, 0.05), (7.0, 4.6, 0.12), (0.62, 0.61, 0.58, 1.0))
    S2.emit("View_Front_Round_End_Ground")
    x, y, _z = P(bu - r - 1.8 - 11.5, bv, 0.0)
    ex, ey, _z = P(bu, bv, 0.0)
    O.make_town_house("View_Front_End_House", x, y, math.degrees(math.atan2(ey - y, ex - x)), w=13.0, stories=1, roof_kind='gable', garage='L', lit=['porch'], z0=g + 0.05, seed=91, detail=1, yard=False)
    T = O.Shape()
    for i, (u, v, h) in enumerate(((bu - r - 5.5, bv + 5.6, 7.0), (bu - 4.2, bv - r - 3.6, 6.0))):
        q = P(u, v, 0.0)
        O.make_red_oak('', q[0], q[1], h, z0=g, seed=60 + i, detail=.5, S=T)
    T.emit("View_Front_Round_End_Trees")
    for i, (u, v) in enumerate(((bu - r * 0.35, bv + r + 1.25), (15.5, s1 + 0.75))):
        q = P(u, v, 0.0)
        O.make_street_lamp("View_Front_Street_Light_%d" % i, q[0], q[1], -90.0, z0=g)
    build_lawn(P, lawn)
    # THE BUSTED SPRINKLER: on the corner of her lawn that is the left one from the street, so the right one from up here;
    # the head leans, its jet goes over the walk in a thin crooked arc, the walk is wet and striped where it lands
    su, sv = 2.35, lawn - 1.45        # near enough to the house that shot_insert_sprinklers sees it under the window's middle rail
    H = D.Solid(lambda q: P(*q))
    H.lathe((su, sv, 0.0), [(0.0, 0.0), (0.085, 0.0), (0.085, 0.030), (0.042, 0.040), (0.036, 0.120), (0.052, 0.130), (0.052, 0.185), (0.030, 0.205), (0.0, 0.205)], (0.22, 0.24, 0.22, 1.0), 14)
    H.box((su - 0.045, sv + 0.02, 0.165), (0.055, 0.028, 0.030), (0.30, 0.32, 0.30, 1.0), 0.004, yaw=0.7, pitch=0.3)
    H.box((su + 0.050, sv, 0.150), (0.012, 0.030, 0.060), (0.70, 0.70, 0.66, 1.0), roll=0.3)
    H.emit("Sprinkler_Head")
    path = []
    for k in range(15):
        t = k / 14.0
        path.append(P(su - 0.06 - 1.55 * t, sv + 0.04 + 1.62 * t, 0.17 + 3.5 * t * (1 - t) * 0.40 + 0.035 * math.sin(7 * t) - 0.13 * t))
    J = D.Solid()
    J.limb(path, [(0.016 + 0.030 * k / 14.0, 0.016 + 0.024 * k / 14.0) for k in range(15)], (0.84, 0.90, 0.94, 1.0), 7, wob=0.16, rng=__import__('random').Random(5))
    J.emit("Sprinkler_Jet")
    W = D.Solid(lambda q: P(*q))
    q0 = (su - 1.62, sv + 1.66)
    for k in range(9):                              # drops thrown off the end of it
        an = k * 2.399
        W.lathe((q0[0] + 0.24 * math.sqrt(k / 9.0) * math.cos(an), q0[1] + 0.20 * math.sqrt(k / 9.0) * math.sin(an), 0.052), [(0.0, 0.0), (0.026, 0.004), (0.020, 0.030 + 0.012 * (k % 3)), (0.0, 0.052 + 0.016 * (k % 3))], (0.84, 0.90, 0.94, 1.0), 7)
    W.emit("Sprinkler_Splash")
    W = D.Solid(lambda q: P(*q))
    W.prism([(q0[0] + (0.42 + 0.07 * math.sin(3 * an_) + 0.05 * math.sin(5 * an_ + 1)) * math.cos(an_), min(lawn + 1.24, max(lawn + 0.01, q0[1] + (0.46 + 0.06 * math.sin(4 * an_)) * math.sin(an_)))) for an_ in [2 * math.pi * k / 22 for k in range(22)]], 0.040, 0.062, (0.40, 0.40, 0.40, 1.0))
    W.emit("Sidewalk_Stripe")
    # the trees where the paintings have them: crowns behind the roofs, one before the houses; (the water tower of draft 6 stood in
    # the painted sky and is gone)
    T = O.Shape()
    for i, (u, v, h) in enumerate(((-47, 55.0, 10.0), (-34, 54.0, 8.8), (-21.5, 54.0, 10.2), (-10.5, 54.0, 8.6), (1.8, 54.0, 8.8), (8.6, 54.5, 8.6), (14.0, 54.0, 9.0), (26.0, 54.0, 9.2), (38, 54.5, 9.6), (51, 55.0, 9.4))):
        q = P(u, v, 0.0)
        O.make_live_oak('', q[0], q[1], h, z0=g, seed=48 + i, detail=0, S=T, spread=h * 0.95)
    for i, (u, v, h) in enumerate(((12.5, 4.6, 6.2), (-13.0, 5.0, 6.6))):
        q = P(u, v, 0.0)
        O.make_red_oak('', q[0], q[1], h, z0=g, seed=28 + i, detail=.5, S=T)
    T.emit("View_Front_Trees")
    L = D.Solid(lambda q: P(*q))                    # their drives, on to the garages
    for i, u in enumerate((-36, -18, 0, 18, 36)):
        gu = u + (-1 if i % 2 else 1) * (12.6 / 2 - 3.1)
        L.box((gu, 31.5, 0.010), (4.8, 13.4, 0.09), (0.60, 0.59, 0.56, 1.0))
    L.emit("View_Front_Drives_Slabs")


def build_lawn(P, lawn):
    """Her own front yard, from above: the drive with the Corolla on it ("the Corolla starts in the driveway"), to the left
    because the drive is on the east side of the lot; the path from the porch, the mower's stripes, a bed with a crape myrtle,
    a hose nobody rolled up."""
    L = D.Solid(lambda q: P(*q))
    con = (0.64, 0.63, 0.60, 1.0)
    for k in range(5):                              # the drive, in five pours
        v0 = 1.9 + (lawn - 1.9) * k / 5.0
        L.box((-4.95, v0 + (lawn - 1.9) / 10.0, 0.010), (4.60, (lawn - 1.9) / 5.0 - 0.02, 0.09), D._tint(con, 0.97 + 0.02 * (k % 3)))
    L.box((-4.95, lawn + 1.45 + 0.02, 0.030), (4.60, 0.50, 0.10), con)
    for k in range(7):                              # the path from the porch step to the walk
        v0 = 1.9 + (lawn - 1.9) * k / 7.0
        L.box((-0.95, v0 + (lawn - 1.9) / 14.0, 0.015), (1.12, (lawn - 1.9) / 7.0 - 0.025, 0.09), D._tint(con, 1.0 - 0.02 * ((k * 5) % 3)))
    L.emit("Front_Yard_Concrete_Slabs")
    G_ = D.Solid(lambda q: P(*q))
    for i, (u0, u1) in enumerate(((-2.62, -1.54), (-0.36, 9.2))):       # the mower's stripes
        n = max(2, int(round((u1 - u0) / 0.56)))
        for k in range(n):
            a, b = u0 + (u1 - u0) * k / n, u0 + (u1 - u0) * (k + 1) / n
            G_.box(((a + b) / 2, (2.0 + lawn - 0.06) / 2, 0.0), (b - a - 0.02, lawn - 0.06 - 2.0, 0.050 if k % 2 else 0.034), D._tint((0.35, 0.46, 0.26, 1.0), 1.07 if k % 2 else 0.93))
    G_.emit("Front_Yard_Grass")
    B = D.Solid(lambda q: P(*q))
    bu_, bv_ = 4.75, 5.05
    rr = __import__('random').Random(12)
    for k in range(18):                             # a ring of edging stones round the bed
        a = 2 * math.pi * k / 18
        B.box((bu_ + 1.12 * math.cos(a), bv_ + 0.92 * math.sin(a), 0.075), (0.30, 0.15, 0.13), D._tint((0.66, 0.60, 0.52, 1.0), rr.uniform(0.88, 1.08)), 0.02, yaw=a + math.pi / 2)
    B.prism([(bu_ + 1.08 * math.cos(2 * math.pi * k / 20), bv_ + 0.88 * math.sin(2 * math.pi * k / 20)) for k in range(20)], 0.0, 0.085, (0.36, 0.27, 0.21, 1.0))
    hose = [(0.55, 2.2), (0.75, 3.4), (1.30, 4.2), (2.10, 4.4), (2.55, 5.0), (2.10, 5.7), (1.35, 5.8), (0.85, 6.3), (1.05, 6.9)]
    path = []
    for i in range(len(hose) - 1):                  # Catmull-Rom through the loops
        p0, p1, p2, p3 = hose[max(0, i - 1)], hose[i], hose[i + 1], hose[min(len(hose) - 1, i + 2)]
        for q in range(5):
            t = q / 5.0
            path.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in range(2)) + (0.055,))
    B.tube(path, 0.030, (0.30, 0.46, 0.34, 1.0), 6)
    B.limb([path[-1], (path[-1][0] + 0.06, path[-1][1] + 0.22, 0.06)], (0.045, 0.045), D.BRASS, 8)
    B.emit("Front_Yard_Bed_Stones_Hose")
    T = O.Shape()
    q = P(bu_, bv_, 0.0)
    O.make_crape_myrtle('', q[0], q[1], 2.9, z0=GROUND + 0.05, seed=7, detail=.5, S=T)
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.3
        q = P(bu_ + 0.68 * math.cos(a), bv_ + 0.54 * math.sin(a), 0.0)
        O.make_shrub('', q[0], q[1], 0.26, 0.34, z0=GROUND + 0.06, seed=30 + k, detail=.5, S=T, flowers=5)
    T.emit("Front_Yard_Bush")
    x, y, z = P(-4.55, 5.15, 0.055)
    WK.car("Front_Yard_Corolla", (x, y, z), 90.0, col=(0.60, 0.64, 0.68, 1.0), kind='sedan', step=.4)


def _hump(t, k=0.10):
    """0 at the edges of 0..1, 1 inside"""
    return D._smooth(t / k) * D._smooth((1.0 - t) / k)


def build_bed():
    """The bed she lay awake in, head to the W wall: a low frame of dark wood on square posts, a plank headboard, white sheets, two
    pillows against the head, a navy quilt and a checked blanket thrown back over the foot. The outlines are the paintings'; the
    folds are left to the paint."""
    x0, x1, y0, y1 = XW + 0.02, -0.040, 2.910, 4.390    # head, foot, near (S) side, far side
    skew = 0.22                                     # the paintings set the far corner of the foot further out than the near one: a little of that
    W = D.Solid()
    ym = (y0 + y1) / 2.0
    W.box((XW + 0.055, (2.56 + 4.46) / 2, 0.765), (0.050, 4.46 - 2.56 - 0.12, 0.83), COL_WOOD, 0.004)          # the headboard's planks
    for k in range(2):
        W.box((XW + 0.083, 3.51, 0.80 + 0.21 * k), (0.012, 1.76, 0.012), COL_WOOD_DK)
    for y in (2.60, 4.42):
        W.box((XW + 0.060, y, 0.61), (0.100, 0.085, 1.22), COL_WOOD, 0.006)
    xf = lambda y: x1 + skew * (y - y0) / (y1 - y0)
    for y in (y0 + 0.020, y1 - 0.020):              # the side rails
        W.box(((x0 + xf(y)) / 2, y, 0.265), (xf(y) - x0 - 0.06, 0.045, 0.200), COL_WOOD, 0.006)
    W.prism([(xf(y0) - 0.068, y0 + 0.05), (xf(y0) - 0.022, y0 + 0.05), (xf(y1) - 0.022, y1 - 0.05), (xf(y1) - 0.068, y1 - 0.05)], 0.165, 0.365, COL_WOOD)
    for y in (y0 + 0.030, y1 - 0.030):
        W.box((xf(y) - 0.045, y, 0.195), (0.100, 0.100, 0.390), COL_WOOD, 0.006)
    W.box(((x0 + x1) / 2, ym, 0.20), (x1 - x0 - 0.10, y1 - y0 - 0.10, 0.030), COL_WOOD_DK)                      # the slats, as one board
    W.emit("Bed_Frame")
    M = D.Solid()
    M.box(((x0 + 0.06 + x1 - 0.16) / 2, ym, 0.440), (x1 - x0 - 0.22, y1 - y0 - 0.12, 0.300), COL_BEDDING, 0.050)
    M.emit("Bed_Mattress")
    # one cloth after another: the grid runs from the near hem over the bed to the far hem
    FO = D.Folds(5, 16, (-1.7, 0.1, 2.8, 4.4), amp=0.020, width=0.075, length=(0.25, 0.8), angle=1.2, spread=0.8)

    def cloth(name, xa, xb, top, hem_n, hem_f, col, th=0.018, foot=None, n=30, seed=0, out=0.030):
        P_ = []
        for i in range(n + 1):
            s = i / float(n)
            drop = 0.0
            if foot is not None and s > 0.86:       # the last part falls over the foot
                q = (s - 0.86) / 0.14
                x = xb + 0.085 * D._smooth(q * 1.6)
                drop = q
            else:
                x = xa + (xb - xa) * (s / 0.86 if foot is not None else s)
            row = []
            hn = hem_n + 0.030 * math.sin(7.0 * x + seed)
            hf = hem_f + 0.030 * math.sin(6.0 * x + 1 + seed)
            for j in range(35):
                t = j / 34.0
                if t < 0.18:                        # up the near side
                    q = t / 0.18
                    y, zc = y0 - out - 0.012 * math.sin(9.0 * x + 2 * q), None
                    zt_ = top(x, y0 + 0.02)
                    z = hn + (zt_ - 0.045 - hn) * q
                elif t > 0.82:
                    q = (1.0 - t) / 0.18
                    y = y1 + out + 0.012 * math.sin(8.0 * x + 2 * q)
                    zt_ = top(x, y1 - 0.02)
                    z = hf + (zt_ - 0.045 - hf) * q
                else:
                    q = (t - 0.18) / 0.64
                    y = y0 - out * 0.55 + (y1 - y0 + 1.1 * out) * q
                    z = top(x, y) + FO(x, y) * _hump(q, 0.12)
                if drop > 0.0:
                    z = z + (min(z, foot) - z) * D._smooth(drop)
                row.append((x + skew * D._smooth((x + 1.3) / 1.2) * (y - y0) / (y1 - y0), y, z))
            P_.append(row)
        S = D.Solid()
        S.sheet(P_, th, col)
        S.emit(name)
    cloth("Bed_Sheet", -2.02, -1.02, lambda x, y: 0.610 + 0.020 * math.sin(3.0 * y + 2 * x), 0.350, 0.370, COL_BEDDING, seed=1, out=0.004)
    qt = lambda x, y: 0.630 + 0.125 * D._smooth((x + 1.50) / 0.55) * D._smooth((y - 2.92) / 0.45) * D._smooth((4.46 - y) / 0.32) + 0.045 * D._smooth((x + 1.50) / 0.30) - 0.070 * D._smooth((x + 0.50) / 0.30)
    cloth("Bed_Quilt", -1.46, -0.215, qt, 0.345, 0.330, COL_QUILT, th=0.026, foot=0.375, seed=2, out=0.016)
    # the pillows, propped on the headboard
    C = D.Solid()
    for k, (y, cx, cz) in enumerate(((3.245, -1.925, 0.760), (3.925, -1.905, 0.755))):
        ca, sa = math.cos(0.46), math.sin(0.46)     # each leans back: its local v runs up toward the headboard
        L = D.Solid(lambda p, y=y, cx=cx, cz=cz: (cx - p[1] * ca + p[2] * sa, y + p[0], cz + p[1] * sa + p[2] * ca))
        D._pillow(L, 0.0, 0.0, -0.075, 0.760, 0.540, 0.175, __import__('random').Random(5 + k), COL_BEDDING, dent=0.25, n=14)
        C.v, C.f, C.c, C.s = C.v + L.v, C.f + [[i + len(C.v) for i in q] for q in L.f], C.c + L.c, C.s + L.s
    C.emit("Bed_Pillows")
    # the nightstand
    ny = NIGHT[1]
    top = 0.680
    B = D.Solid(D.frame_to(XW, ny, '+X'))           # two drawers, a small one over a deep one, down to the floor
    B.box((0, 0.175, 0.355), (0.370, 0.330, 0.590), COL_WOOD, 0.004)
    B.box((0, 0.182, top - 0.016), (0.410, 0.364, 0.032), COL_WOOD, 0.006)
    for sx in (-1, 1):
        for v in (0.035, 0.315):
            B.box((sx * 0.163, v, 0.032), (0.045, 0.045, 0.064), COL_WOOD_DK)
    for z0, z1 in ((0.095, 0.420), (0.445, 0.625)):
        B.box((0, 0.3445, (z0 + z1) / 2), (0.325, 0.014, z1 - z0), COL_WOOD_DK, 0.003)
        B.limb([(-0.055, 0.366, (z0 + z1) / 2 + 0.02), (0.055, 0.366, (z0 + z1) / 2 + 0.02)], (0.008, 0.008), D.IRON, 8)
    B.emit("Nightstand")
    lamp("Bedside_Lamp", -2.115, 4.705, top, h=0.615, r=0.160, r1=0.102, zs=0.362, body=(0.62, 0.58, 0.52, 1.0))
    nx = XW + 0.265
    N = D.Solid(D.frame_yaw(nx, 4.580, 0.0, top))
    N.box((0, 0, 0.0015), (0.15, 0.21, 0.003), (0.30, 0.42, 0.62, 1.0), 0.0)
    N.box((0.002, 0, 0.0100), (0.142, 0.200, 0.0145), D.PAPER)
    N.box((0, 0, 0.0187), (0.15, 0.21, 0.003), (0.30, 0.42, 0.62, 1.0), 0.0)
    N.emit("Dream_Notebook")
    N = D.Solid()
    N.limb([(nx - 0.015, 4.51, top + 0.0255), (nx + 0.015, 4.645, top + 0.0255)], (0.0055, 0.0055), (0.12, 0.12, 0.14, 1.0), 8)
    N.emit("Dream_Notebook_Pen")
    N = D.Solid()                                   # a steel bottle, a small clock
    N.lathe((-2.005, 4.825, top), [(0.0, 0.0), (0.040, 0.0), (0.042, 0.010), (0.042, 0.190), (0.026, 0.215), (0.030, 0.222), (0.030, 0.258), (0.0, 0.262)], (0.13, 0.13, 0.14, 1.0), 16, 'Z', True)
    N.emit("Bedside_Water")
    N = D.Solid()
    N.box((-2.235, 4.555, top + 0.040), (0.050, 0.100, 0.075), (0.13, 0.13, 0.14, 1.0), 0.012)
    N.emit("Bedside_Clock")
    make_wall_outlet("Outlet_Bed", (-ROOM_W / 2.0, 2.375), axis='Y', face_sign=1, z=0.39)


def lamp(name, x, y, z, h=0.52, r=0.17, r1=0.11, zs=0.30, body=(0.30, 0.24, 0.20, 1.0), shade=(0.94, 0.90, 0.80, 1.0)):
    """A table lamp as the paintings have both: a foot, a turned stem, a wide cone of a shade from zs to h over the table."""
    S = D.Solid(lambda p: (x + p[0], y + p[1], z + p[2]))
    S.lathe((0, 0, 0), [(0.0, 0.0), (0.082, 0.0), (0.085, 0.014), (0.060, 0.030), (0.026, 0.045), (0.022, 0.080), (0.036, 0.110), (0.036, zs * 0.70), (0.020, zs * 0.85), (0.014, zs + 0.05), (0.014, h - 0.03), (0.0, h - 0.03)], body, 16, 'Z', True)
    S.lathe((0, 0, 0), [(r, zs), (r1, h), (r1 - 0.010, h), (r - 0.012, zs)], shade, 30, 'Z', True)
    S.lathe((0, 0, 0), [(0.0, h - 0.030), (r1 - 0.006, h - 0.030), (r1 - 0.006, h - 0.020), (0.0, h - 0.020)], shade, 20)
    S.emit(name)


def build_desk():
    """The desk on the E wall: a plain old table with one drawer, the lamp, the legal pad with the WEDNESDAY LIST, the laptop, pens;
    the corkboard over it, the shelf over that with the plant that hangs down past both, the chair with her denim jacket."""
    y0, y1, h, d = DESK
    dy = (y0 + y1) / 2.0
    S = D.Solid(D.frame_to(XE, dy, '-X'))
    w = y1 - y0
    S.box((0, d / 2, h - 0.018), (w, d, 0.036), COL_WOOD, 0.006)
    for sx in (-1, 1):
        for v in (0.050, d - 0.050):
            S.box((sx * (w / 2 - 0.055), v, (h - 0.036) / 2), (0.060, 0.060, h - 0.036), COL_WOOD_DK, 0.005)
        S.box((sx * (w / 2 - 0.055), d / 2, h - 0.095), (0.024, d - 0.16, 0.120), COL_WOOD_DK)
    S.box((0, 0.045, h - 0.095), (w - 0.17, 0.022, 0.120), COL_WOOD_DK)
    # (u runs to the N here) the drawer hangs at the S end
    S.box((-w / 2 + 0.085 + 0.27, d / 2 + 0.010, h - 0.110), (0.54, d - 0.075, 0.148), COL_WOOD_DK, 0.004)
    S.box((-w / 2 + 0.085 + 0.27, d - 0.024, h - 0.108), (0.47, 0.020, 0.110), COL_WOOD, 0.004)
    S.limb([(-w / 2 + 0.285, d + 0.006, h - 0.108), (-w / 2 + 0.425, d + 0.006, h - 0.108)], (0.008, 0.008), D.IRON, 8)
    S.box((w / 2 - 0.085 - (w - 0.71) / 2, d - 0.060, h - 0.075), (w - 0.71 - 0.01, 0.022, 0.078), COL_WOOD_DK)
    S.emit("Desk_Desk")
    chair(1.560, 2.725, 0.24)
    lamp("Desk_Lamp", XE - 0.150, 3.180, h, h=0.520, r=0.155, r1=0.098, zs=0.290)
    dx = XE - 0.30
    P = D.Solid(D.frame_yaw(dx - 0.06, 2.65, 0.0, h))
    P.box((0, 0, 0.0040), (0.22, 0.30, 0.0080), (0.96, 0.90, 0.44, 1.0), 0.001)
    P.box((0, 0.142, 0.0052), (0.222, 0.018, 0.0104), (0.62, 0.30, 0.24, 1.0), 0.001)
    P.emit("Legal_Pad")
    # the top sheet: WEDNESDAY LIST in block capitals, the items under it
    # (pass 581) written on the Wednesday of ch4_sam_list, and only there on the pad
    make_box("Wednesday_List_Header__sam_bedroom_list", (dx - 0.06, 2.53, h + 0.0085), (0.16, 0.03, 0.001), (0.12, 0.12, 0.16, 1.0))
    for k in range(5):
        make_box(f"Wednesday_List_Line_{k}__sam_bedroom_list", (dx - 0.06, 2.59 + k * 0.045, h + 0.0085), (0.17, 0.008, 0.001), (0.20, 0.22, 0.40, 1.0))
    N = D.Solid()
    N.limb([(dx + 0.09, 2.60, h + 0.0065), (dx + 0.115, 2.74, h + 0.0065)], (0.0065, 0.0065), (0.12, 0.14, 0.30, 1.0), 8)
    N.emit("Desk_Pen")
    N = D.Solid()
    N.lathe((XE - 0.110, 2.700, h), [(0.0, 0.0), (0.048, 0.0), (0.050, 0.004), (0.050, 0.120), (0.044, 0.120), (0.044, 0.020), (0.0, 0.020)], (0.14, 0.17, 0.24, 1.0), 16)
    for a in range(5):
        N.limb([(XE - 0.110 + 0.010 * math.cos(a * 1.3), 2.700 + 0.010 * math.sin(a * 1.3), h + 0.022), (XE - 0.110 + 0.040 * math.cos(a * 1.3), 2.700 + 0.040 * math.sin(a * 1.3), h + 0.185 + 0.012 * (a % 3))], (0.006, 0.006), COL_WOOD, 6)
    N.emit("Desk_Mug_Pens")
    N = D.Solid()                                   # the laptop shut at the S end, a small photograph, a steel bottle, a box of odds
    N.box((XE - 0.255, 2.270, h + 0.011), (0.250, 0.350, 0.022), (0.20, 0.21, 0.23, 1.0), 0.004)
    N.box((XE - 0.055, 2.370, h + 0.070), (0.022, 0.150, 0.135), COL_WOOD_DK, 0.004, roll=0.0)
    N.lathe((XE - 0.075, 2.130, h), [(0.0, 0.0), (0.040, 0.0), (0.042, 0.010), (0.042, 0.180), (0.026, 0.205), (0.030, 0.212), (0.030, 0.246), (0.0, 0.250)], (0.16, 0.15, 0.14, 1.0), 16, 'Z', True)
    N.box((XE - 0.085, 2.885, h + 0.028), (0.080, 0.120, 0.056), (0.20, 0.17, 0.15, 1.0), 0.006)
    N.emit("Desk_Things")
    # the corkboard: what she keeps, flat: the paint has the papers
    B = D.Solid(D.frame_to(XE, (2.13 + 3.23) / 2.0, '-X', (1.32 + 2.12) / 2.0))
    bw, bh = 3.23 - 2.13, 2.12 - 1.32
    B.box((0, 0.009, 0), (bw - 0.04, 0.018, bh - 0.04), (0.62, 0.47, 0.32, 1.0))
    frame(B, bw, bh, COL_OAK_DK, 0.036, 0.028)
    B.emit("Corkboard_Frame")
    A = D.Solid(D.frame_to(XE, (2.13 + 3.23) / 2.0, '-X', (1.32 + 2.12) / 2.0))
    papers(A, bw, bh, 21, 13)
    A.emit("Corkboard_Pinned_Papers")
    make_wall_outlet("Outlet_Desk", (ROOM_W / 2.0, 3.200), axis='Y', face_sign=-1, z=0.40)
    # (pass 489) THE SHELF ABOVE THE DESK. "Yours. The blue bedroom. The shelf
    # above the desk. Where the bayou photograph is." / "She places it on the
    # shelf above her desk, beside her grandmother's bayou photograph and the
    # cracked mirror shard she had, in mid-July, found in the parking lot of
    # the Kwik Stop" (ch9 n84, n86). A painted board on two brackets over the
    # corkboard; the photograph in its frame leaning on the wall. The shard
    # and the notebook only in October (sam_bedroom_ch9).
    sz = 2.200                                      # its top
    S = D.Solid(D.frame_to(XE, 2.765, '-X'))
    S.box((0, 0.110, sz - 0.015), (1.190, 0.220, 0.030), COL_WHITE, 0.004)
    for u in (-0.470, 0.400):
        S.box((u, 0.075, sz - 0.045), (0.036, 0.150, 0.030), COL_WHITE, 0.004)
        S.box((u, 0.016, sz - 0.085), (0.036, 0.032, 0.110), COL_WHITE, 0.004)
    S.emit("Desk_Shelf")
    N = D.Solid()
    x = 2.665
    for k, (t, hh) in enumerate(((0.040, 0.230), (0.032, 0.240), (0.044, 0.225), (0.030, 0.240), (0.038, 0.235), (0.042, 0.228), (0.034, 0.238))):
        N.box((XE - 0.080, x + t / 2, sz + hh / 2), (0.135, t - 0.002, hh), D.SPINES[(k * 3 + 1) % len(D.SPINES)], 0.003)
        x += t
    N.emit("Desk_Shelf_Books")
    th = 0.14                                       # the bayou photograph: a dark frame leaning on the wall, still water and a tree
    ct, st = math.cos(th), math.sin(th)
    F = D.Solid(lambda p, f=D.frame_to(XE, 2.475, '-X', sz + 0.001): f((p[0], 0.052 + p[1] * ct - (p[2] + 0.120) * st, (p[2] + 0.120) * ct + p[1] * st)))
    I = D.Solid(F.xf)
    D._frame(F, 0.320, 0.240, 0.0, COL_OAK_DK, 0.028, 0.020, 0.0, 'bayou', __import__('random').Random(12), inside=I)
    F.emit("Bayou_Photo_Frame")
    I.emit("Bayou_Photo_Print")
    C = D.Solid(lambda p: (XE - 0.115 + p[0], 2.115 + p[1], sz + p[2]))      # her cap, hooked over the shelf's end
    C.lathe((0, 0, -0.045), [(0.0, 0.0), (0.095, 0.0), (0.100, 0.030), (0.088, 0.085), (0.050, 0.125), (0.0, 0.135)], (0.16, 0.16, 0.19, 1.0), 16, 'Z', True)
    C.prism([(-0.075, -0.075), (0.075, -0.075), (0.060, -0.150), (0.0, -0.170), (-0.060, -0.150)], -0.050, -0.032, (0.16, 0.16, 0.19, 1.0))
    C.emit("Desk_Shelf_Cap")
    trailing_plant("Desk_Shelf_Plant", XE - 0.105, 3.115, sz, pot=0.072, pot_h=0.150, crown=(0.17, 0.27, 0.27), seed=4,
                   falls=[[(XE - 0.075, 3.330, 2.20), (XE - 0.060, 3.390, 1.90), (XE - 0.055, 3.370, 1.55), (XE - 0.070, 3.420, 1.20), (XE - 0.080, 3.450, 0.86)],
                          [(XE - 0.070, 3.250, 2.17), (XE - 0.065, 3.230, 1.85), (XE - 0.065, 3.270, 1.50), (XE - 0.060, 3.300, 1.18)],
                          [(XE - 0.060, 3.420, 2.15), (XE - 0.050, 3.460, 1.75), (XE - 0.050, 3.470, 1.35), (XE - 0.055, 3.500, 0.98), (XE - 0.055, 3.500, 0.66)],
                          [(XE - 0.075, 3.160, 2.18), (XE - 0.070, 3.120, 1.98), (XE - 0.065, 3.130, 1.78)]])
    T = "__sam_bedroom_ch9"
    # the shard: a jagged silvered triangle leaning on the books (two
    # overlapping slivers), its back's dark paint showing at the broken edge
    silver = (0.88, 0.92, 0.96, 1.0)
    sy, sx = 2.71, XE - 0.170
    make_rot_box("Mirror_Shard" + T, (sx, sy, sz + 0.040), (0.006, 0.075, 0.075), silver, yaw=0.0, roll=0.75)
    make_rot_box("Mirror_Shard_Sliver" + T, (sx, sy + 0.045, sz + 0.026), (0.006, 0.050, 0.046), silver, roll=-0.40)
    make_rot_box("Mirror_Shard_Back" + T, (sx + 0.005, sy, sz + 0.040), (0.003, 0.079, 0.079), (0.20, 0.20, 0.22, 1.0), roll=0.75)
    # the notebook stands against the books: the plant has the shelf's end now
    make_box("Oct_Notebook" + T, (XE - 0.158, 2.865, sz + 0.105), (0.012, 0.15, 0.21), (0.30, 0.30, 0.34, 1.0))
    make_box("Oct_Notebook_Page" + T, (XE - 0.1646, 2.870, sz + 0.105), (0.001, 0.13, 0.19), (0.94, 0.94, 0.90, 1.0))
    make_cyl("Oct_Notebook_Coil" + T, (XE - 0.160, 2.788, sz + 0.105), 0.006, 0.20, (0.70, 0.70, 0.72, 1.0), axis='Z', segments=6)


def chair(x, y, yaw=0.0):
    """The desk chair as painted: square posts, a high back of four flat slats between two rails, a checked cushion, a denim jacket over it.
    The back stands to the W, the seat to the desk."""
    W = D.Solid(D.frame_yaw(x, y, -yaw))
    hw, hd, sh, bh = 0.230, 0.225, 0.450, 1.015
    for sy in (-1, 1):
        W.limb([(-hd + 0.02, sy * (hw - 0.020), 0.0), (-hd + 0.025, sy * (hw - 0.020), sh), (-hd - 0.045, sy * (hw - 0.020), bh)], (0.024, 0.024), COL_WOOD, 4, smooth=False)
        W.box((hd - 0.030, sy * (hw - 0.026), sh / 2 - 0.01), (0.042, 0.042, sh - 0.02), COL_WOOD, 0.004)
        W.box((0.0, sy * (hw - 0.024), 0.200), (2 * hd - 0.06, 0.020, 0.030), COL_WOOD_DK)
        W.box((0.0, sy * (hw - 0.024), sh - 0.045), (2 * hd - 0.06, 0.022, 0.060), COL_WOOD_DK)
    W.box((hd - 0.030, 0, 0.255), (0.020, 2 * hw - 0.09, 0.030), COL_WOOD_DK)
    W.box((-hd + 0.022, 0, 0.255), (0.020, 2 * hw - 0.08, 0.030), COL_WOOD_DK)
    W.box((hd - 0.030, 0, sh - 0.045), (0.022, 2 * hw - 0.09, 0.060), COL_WOOD_DK)
    W.box((0, 0, sh - 0.010), (2 * hd, 2 * hw - 0.005, 0.030), COL_WOOD, 0.006)
    lean = lambda z: -hd + 0.025 - 0.070 * (z - sh) / (bh - sh)
    W.box((lean(bh - 0.055), 0, bh - 0.055), (0.024, 2 * hw - 0.07, 0.090), COL_WOOD, 0.004, roll=0.0, pitch=-0.12)
    W.box((lean(0.560), 0, 0.560), (0.022, 2 * hw - 0.07, 0.045), COL_WOOD, 0.003)
    for k in range(4):
        W.limb([(lean(0.560), -0.117 + 0.078 * k, 0.560), (lean(bh - 0.09), -0.117 + 0.078 * k, bh - 0.09)], (0.019, 0.009), COL_WOOD, 6, flat=(1, 0, 0), smooth=False)
    W.emit("Desk_Chair")
    C = D.Solid(D.frame_yaw(x, y, -yaw))
    C.box((0.010, 0, sh + 0.024), (2 * hd - 0.03, 2 * hw - 0.03, 0.046), COL_CHECK, 0.018)
    C.emit("Desk_Chair_Cushion")
    # the jacket: a cloth over the top rail, long down the back
    J = D.Solid(D.frame_yaw(x, y, -yaw))
    yc, wj = -0.010, 0.150
    g = []
    prof = [(lean(0.62) + 0.030, 0.620), (lean(0.72) + 0.031, 0.720), (lean(0.86) + 0.031, 0.860), (lean(bh) + 0.032, bh - 0.040), (lean(bh) + 0.026, bh + 0.000), (lean(bh), bh + 0.014), (lean(bh) - 0.026, bh + 0.000), (lean(bh) - 0.034, bh - 0.050), (lean(0.85) - 0.037, 0.850), (lean(0.70) - 0.042, 0.700), (lean(0.55) - 0.046, 0.550), (lean(0.42) - 0.048, 0.440)]
    for i in range(13):
        s = -1.0 + 2.0 * i / 12.0
        row = []
        for j, (px, pz) in enumerate(prof):
            k = D._smooth((bh - pz) / 0.30)
            f = (0.010 * math.sin(4.2 * s + 1.0) + 0.006 * math.sin(9.0 * s + pz * 6)) * k
            row.append((px + (f if j < 6 else -abs(f)), yc + s * wj * (1.0 + 0.10 * k), pz + (0.018 * math.sin(3 * s + 1) if j in (0, 11) else 0.0)))
        g.append(row)
    J.sheet(g, 0.020, COL_NAVY)
    J.emit("Desk_Chair_Hoodie")


def frame(S, w, h, col, bar=0.03, deep=0.028):
    """four bars round (0, 0) in the plane of a frame_to"""
    for sx in (-1, 1):
        S.box((sx * (w / 2 - bar / 2), deep / 2, 0), (bar, deep, h), col, 0.004)
        S.box((0, deep / 2, sx * (h / 2 - bar / 2)), (w - 2 * bar, deep, bar), col, 0.004)


def papers(S, w, h, n, seed):
    """papers and snapshots pinned on a board, 3 mm off it and off one another (for the chapters that show the set unpainted)"""
    r = __import__('random').Random(seed)
    cols = ((0.93, 0.92, 0.87, 1.0), (0.90, 0.88, 0.80, 1.0), (0.30, 0.34, 0.40, 1.0), (0.93, 0.92, 0.87, 1.0), (0.42, 0.40, 0.38, 1.0), (0.80, 0.70, 0.50, 1.0))
    nx = max(2, int(round(w / 0.17)))
    for k in range(n):
        i, j = k % nx, k // nx
        nz = max(1, (n + nx - 1) // nx)
        a, b = r.uniform(0.10, 0.15), min(0.20, h / nz - 0.03) * r.uniform(0.75, 1.0)
        S.box((-w / 2 + 0.07 + (w - 0.14) * (i + 0.5) / nx, 0.0225, h / 2 - 0.05 - (h - 0.10) * (j + 0.5) / nz), (a, 0.009, b), cols[r.randrange(6)], 0.0, pitch=r.uniform(-0.05, 0.05))


def poster(name, point, out, w, h, col, col2, t=0.010):
    """a sheet a centimetre thick (thick enough to have an edge), a darker field with a paler border"""
    S = D.Solid(D.frame_to(point[0], point[1], out, point[2]))
    S.box((0, t / 2, 0), (w, t, h), (0.86, 0.85, 0.82, 1.0), 0.001)
    S.box((0, t + 0.0035, h * 0.16), (w - 0.024, 0.0070, h * 0.68 - 0.024), col)
    S.box((0, t + 0.0035, -h * 0.34), (w - 0.024, 0.0070, h * 0.32 - 0.004), col2)
    S.emit(name)


def trailing_plant(name, x, y, z, pot=0.075, pot_h=0.16, crown=(0.22, 0.26, 0.30), seed=1, falls=(), L=0.095, pot_col=(0.80, 0.79, 0.76, 1.0)):
    """A pot with a loose head of heart-shaped leaves and long stems that fall past what it stands on: crown = how far the head
    reaches (x, y, up), falls = the stems' own ways down."""
    rng = __import__('random').Random(seed)
    S = D.Solid()
    S.lathe((x, y, z), [(0.0, 0.0), (pot * 0.70, 0.0), (pot * 0.94, pot_h * 0.86), (pot, pot_h * 0.88), (pot, pot_h), (pot * 0.86, pot_h), (pot * 0.84, pot_h * 0.90), (0.0, pot_h * 0.90)], pot_col, 18)
    dk = (0.24, 0.32, 0.20, 1.0)
    # a dark core, so that the head is no sieve
    m = 20
    lump = lambda q, j: 1.0 + 0.10 * math.sin(3 * 2 * math.pi * q / m + j) + 0.07 * math.sin(5 * 2 * math.pi * q / m + 2 * j)
    S.loft([[(min(x + crown[0] * 0.80 * k_ * lump(q, j) * math.cos(2 * math.pi * q / m), XE - 0.012), min(y + crown[1] * 0.80 * k_ * lump(q, j) * math.sin(2 * math.pi * q / m), YN - 0.012), z + pot_h * 0.9 + crown[2] * zz) for q in range(m)] for j, (k_, zz) in enumerate(((0.40, -0.02), (0.92, 0.10), (1.0, 0.36), (0.78, 0.62), (0.40, 0.80), (0.08, 0.86)))], dk)
    for q in range(46):
        a = q * 2.399
        up = math.asin(rng.uniform(-0.15, 0.98))
        k_ = rng.uniform(0.92, 1.06)
        p = (x + crown[0] * k_ * math.cos(up) * math.cos(a) * 0.78, y + crown[1] * k_ * math.cos(up) * math.sin(a) * 0.78, z + pot_h * 0.9 + crown[2] * (0.24 + 0.62 * k_ * math.sin(up)))
        p = (min(p[0], XE - 0.02), min(p[1], YN - 0.02), p[2])
        D._leaf(S, p, a + rng.uniform(-0.5, 0.5), rng.uniform(-0.9, 0.2), L * rng.uniform(0.8, 1.2), rng)
    for f in falls:
        path = [(x, y, z + pot_h)]
        for i in range(len(f) - 1):
            for k in range(6):
                t = k / 6.0
                path.append(tuple(f[i][j] + (f[i + 1][j] - f[i][j]) * t + 0.010 * math.sin(3.1 * (i + t) + j * 2) for j in range(3)))
        path.append(f[-1])
        n = len(path)
        S.limb(path, [(0.050 * min(1.0, 0.35 + k / 5.0, 0.45 + (n - 1 - k) / 6.0) * (1.0 + 0.22 * math.sin(2.1 * k)), 0.016) for k in range(n)], dk, 8, flat=(0.0, 1.0, 0.0) if abs(x) < 2.0 else (1.0, 0.0, 0.0))
        for k, p in enumerate(path[2:]):
            D._leaf(S, p, k * 2.1 + rng.uniform(-0.5, 0.5), rng.uniform(-1.1, -0.5), L * rng.uniform(0.75, 1.05), rng)
    S.emit(name)


def build_dresser_closet():
    """The dresser on the S wall (her phone on it, the mirror over it, the name tag), the closet's four narrow doors on the E wall,
    shut, the work polo on a hanger in front of them."""
    ddx, ddy = -1.145, YS + 0.26
    h = 1.070
    D.make_real_dresser("Dresser", ddx, YS, '+Y', w=1.36, d=0.48, h=h, cols=2, rows=3, col=COL_WOOD, open_=None, seed=5)
    make_smartphone("Nightstand_Phone", ddx + 0.165, ddy + 0.06, h, state="lock", along="Y", w=0.072, l=0.145)   # (pass 456) a phone, not a dark slab
    K = D.Solid(D.frame_yaw(ddx - 0.10, ddy + 0.10, 0.15, h + 0.001))
    K.box((0, 0, 0.0035), (0.080, 0.028, 0.006), COL_KWIK, 0.0015)
    K.box((0, 0.002, 0.0072), (0.050, 0.010, 0.0016), (0.96, 0.94, 0.88, 1.0))
    K.emit("Kwik_Name_Tag")
    make_lathe("Dresser_Dish", (ddx - 0.22, ddy + 0.02, h + 0.001), [(0.0, 0.0), (0.050, 0.0), (0.082, 0.026), (0.086, 0.034), (0.076, 0.032), (0.046, 0.010), (0.0, 0.008)], (0.42, 0.28, 0.20, 1.0), segments=20)
    K = D.Solid(D.frame_yaw(ddx - 0.22, ddy + 0.02, 0.4, h + 0.013))
    K.ring((0.0, 0.0, 0.006), 0.017, 0.0040, (0.76, 0.76, 0.74, 1.0), 14, 5)
    for a in (0.3, 1.3, -0.8):                      # two keys and the fob
        c, s = math.cos(a), math.sin(a)
        K.limb([(0.012 * c, 0.012 * s, 0.007), (0.030 * c, 0.030 * s, 0.008)], (0.011, 0.0030), (0.72, 0.70, 0.62, 1.0), 8)
        K.limb([(0.028 * c, 0.028 * s, 0.008), (0.062 * c, 0.062 * s, 0.013)], (0.0050, 0.0030), (0.72, 0.70, 0.62, 1.0), 6)
    K.emit("Car_Keys")
    K = D.Solid()                                   # a black speaker on two books, a jar
    K.box((-0.695, YS + 0.215, h + 0.016), (0.300, 0.170, 0.030), (0.70, 0.66, 0.58, 1.0), 0.003)
    K.lathe((-0.845, YS + 0.215, h + 0.078), [(0.0, 0.0), (0.040, 0.0), (0.046, 0.010), (0.046, 0.290), (0.040, 0.300), (0.0, 0.300)], (0.10, 0.10, 0.11, 1.0), 14, 'X', True)
    K.lathe((-1.475, YS + 0.190, h), [(0.0, 0.0), (0.030, 0.0), (0.032, 0.075), (0.022, 0.085), (0.022, 0.105), (0.0, 0.105)], (0.30, 0.20, 0.14, 1.0), 12, 'Z', True)
    K.emit("Dresser_Things")
    trailing_plant("Dresser_Plant", -1.645, YS + 0.235, h, pot=0.092, pot_h=0.170, crown=(0.235, 0.185, 0.300), seed=9, L=0.110)
    mz, mw, mh = (1.325 + 2.190) / 2.0, 0.940, 2.190 - 1.325
    M = D.Solid(D.frame_to(-1.140, YS, '+Y', mz))
    frame(M, mw, mh, COL_WOOD, 0.066, 0.034)
    M.emit("Dresser_Mirror_Frame")
    M = D.Solid(D.frame_to(-1.140, YS, '+Y', mz))
    M.box((0, 0.010, 0), (mw - 0.12, 0.012, mh - 0.12), (0.62, 0.68, 0.76, 1.0))
    M.emit("Dresser_Mirror")
    M = D.Solid(D.frame_to(-1.140, YS, '+Y', mz))   # snapshots tucked in its frame
    for u, z, w, hh, col in ((0.335, -0.215, 0.120, 0.085, (0.40, 0.42, 0.40, 1.0)), (0.345, -0.315, 0.150, 0.095, (0.34, 0.36, 0.40, 1.0)), (-0.330, -0.300, 0.120, 0.120, (0.30, 0.34, 0.40, 1.0))):
        M.box((u, 0.0205, z), (w, 0.009, hh), col)
    M.emit("Dresser_Mirror_Photo")
    # the closet on the E wall: four leaves with raised panels in a casing, shut
    cy, cw, ch = CLOSET[0], CLOSET[2], CLOSET[3]
    S = D.Solid(D.frame_to(XE, cy, '-X'))
    for sx in (-1, 1):
        S.box((sx * (cw / 2 + 0.040), 0.014, ch / 2), (0.080, 0.028, ch), COL_WHITE, 0.004)
    S.box((0, 0.018, ch + 0.045), (cw + 0.22, 0.036, 0.090), COL_WHITE, 0.005)
    S.emit("Closet_Casing")
    S = D.Solid(D.frame_to(XE, cy, '-X'))
    lw = cw / 4.0
    for k in range(4):
        u = -cw / 2 + lw * (k + 0.5)
        S.box((u, 0.009, ch / 2), (lw - 0.008, 0.018, ch - 0.012), COL_WHITE, 0.003)
        for z0, z1 in ((0.16, 0.86), (0.98, 1.62), (1.74, ch - 0.14)):
            S.box((u, 0.0195, (z0 + z1) / 2), (lw - 0.110, 0.009, z1 - z0), (0.88, 0.88, 0.86, 1.0), 0.003)
    S.emit("Closet_Doors")
    hang_shirt("Kwik_Polo", XE - 0.085, 1.160, 2.085, '-X', w=0.680, sleeve=0.475, drop=1.015, col=COL_KWIK)
    L = D.Solid(D.frame_to(XE - 0.126, 1.160, '-X', 1.745))
    L.box((0.105, 0.0, 0), (0.070, 0.006, 0.080), (0.96, 0.92, 0.80, 1.0), 0.001)
    L.emit("Kwik_Polo_Logo")
    D.make_basket("Laundry", -2.105, YS + 0.215, r=0.150, h=0.68, col=(0.86, 0.86, 0.84, 1.0), seed=3, name="Laundry_Basket")
    # the waste bin by the desk
    B = D.Solid(lambda p: (2.010 + p[0], 1.850 + p[1], p[2]))
    B.lathe((0, 0, 0), [(0.0, 0.0), (0.105, 0.0), (0.112, 0.010), (0.140, 0.345), (0.147, 0.350), (0.147, 0.362), (0.134, 0.362), (0.128, 0.300), (0.0, 0.300)], (0.30, 0.31, 0.33, 1.0), 24)
    for k in range(6):
        a = k * 2.399
        B.lathe((0.050 * math.cos(a) * (k > 0), 0.050 * math.sin(a) * (k > 0), 0.290), [(0.0, 0.0), (0.040, 0.012), (0.046, 0.040), (0.030, 0.068), (0.0, 0.078)], (0.88, 0.87, 0.84, 1.0), 6)
    B.emit("Waste_Bin")


def build_bookshelf():
    """The bookcase on the N wall E of the window: dark wood, five shelves, paperbacks and a few prizes, the plant on top that hangs down its
    W side, a picture beside it. The books stand in one plane 4 cm behind the edges: the paint has their spines."""
    x0, x1, h, d = 1.310, 2.085, 1.980, 0.300
    S = D.Solid()
    yb, yf = YN - 0.002, YN - d
    for x in (x0 + 0.014, x1 - 0.014):
        S.box((x, (yb + yf) / 2, h / 2), (0.028, d - 0.002, h), COL_WOOD, 0.004)
    S.box(((x0 + x1) / 2, yb - 0.008, h / 2), (x1 - x0 - 0.04, 0.012, h - 0.02), COL_WOOD_DK)
    zs = (0.075, 0.405, 0.795, 1.190, 1.600)
    for z in zs + (h,):
        S.box(((x0 + x1) / 2, (yb + yf) / 2, z - 0.014), (x1 - x0 - 0.050 if z < h else x1 - x0 + 0.02, d - 0.010 if z < h else d + 0.012, 0.028), COL_WOOD, 0.004)
    S.box(((x0 + x1) / 2, yf + 0.014, 0.030), (x1 - x0 - 0.05, 0.020, 0.060), COL_WOOD)
    S.emit("Bookshelf_Bookcase")
    rr = __import__('random').Random(8)
    B = D.Solid()
    full = (0.62, 0.86, 0.84, 0.90, 0.40)           # from the bottom: how much of the shelf books fill
    for k, z in enumerate(zs):
        x, end = x0 + 0.034, x0 + 0.034 + (x1 - x0 - 0.070) * (full[k] if k != 0 else 0.95)
        while x < end - 0.02:
            t = rr.uniform(0.026, 0.044)
            hh = min(rr.choice((0.235, 0.250, 0.262, 0.275)), (zs + (h,))[k + 1] - z - 0.075)
            B.box((x + t / 2, yf + 0.040 + 0.080, z + hh / 2), (t - 0.0016, 0.160, hh), D.SPINES[rr.randrange(len(D.SPINES))], 0.002)
            x += t
    B.emit("Bookshelf_Books_Stock_")
    T = D.Solid()                                   # on the free ends: a toy truck and a picture, a pair of antlers on a block, a ball, a cup
    z = zs[4]
    T.box((1.700, yf + 0.110, z + 0.045), (0.190, 0.080, 0.050), (0.50, 0.40, 0.32, 1.0), 0.010)
    T.box((1.680, yf + 0.110, z + 0.086), (0.095, 0.076, 0.045), (0.50, 0.40, 0.32, 1.0), 0.012)
    for u in (-0.060, 0.060):
        T.lathe((1.700 + u, yf + 0.066, z + 0.024), [(0.0, 0.0), (0.023, 0.0), (0.023, 0.088), (0.0, 0.088)], (0.12, 0.12, 0.13, 1.0), 12, 'Y')
    T.box((1.935, yf + 0.150, z + 0.115), (0.225, 0.018, 0.225), COL_WOOD_DK, 0.003, roll=0.0)
    T.box((1.935, yf + 0.138, z + 0.115), (0.185, 0.016, 0.185), (0.46, 0.50, 0.54, 1.0))
    z = zs[3]
    T.box((1.990, yf + 0.110, z + 0.022), (0.110, 0.080, 0.044), COL_WOOD_DK, 0.004)
    T.lathe((1.990, yf + 0.110, z + 0.044), [(0.0, 0.0), (0.030, 0.01), (0.026, 0.080), (0.012, 0.110), (0.0, 0.115)], (0.80, 0.74, 0.62, 1.0), 10, 'Z', True)
    for sg in (-1, 1):
        T.limb([(1.990, yf + 0.110, z + 0.140), (1.990 + sg * 0.045, yf + 0.110, z + 0.175), (1.990 + sg * 0.050, yf + 0.110, z + 0.245)], (0.010, 0.010), (0.80, 0.74, 0.62, 1.0), 6)
    z = zs[2]
    T.lathe((1.965, yf + 0.110, z), [(0.0, 0.0), (0.045, 0.010), (0.066, 0.045), (0.066, 0.078), (0.045, 0.112), (0.0, 0.124)], (0.80, 0.76, 0.68, 1.0), 16, 'Z', True)
    z = zs[1]
    T.lathe((2.010, yf + 0.100, z), [(0.0, 0.0), (0.036, 0.0), (0.036, 0.040), (0.012, 0.050), (0.012, 0.100), (0.036, 0.150), (0.034, 0.200), (0.0, 0.200)], D.BRASS, 12, 'Z', True)
    T.emit("Bookshelf_Things")
    F = D.Solid(lambda p: (1.905 + p[0], YN - 0.110 + p[1] - 0.16 * p[2], h + p[2]))
    for sx in (-1, 1):
        F.box((sx * 0.1150, 0, 0.115), (0.024, 0.022, 0.230), COL_WOOD_DK, 0.003)
        F.box((0, 0, 0.115 + sx * 0.103), (0.210, 0.022, 0.024), COL_WOOD_DK, 0.003)
    F.box((0, 0.004, 0.115), (0.215, 0.008, 0.190), (0.46, 0.50, 0.54, 1.0))
    F.emit("Bookshelf_Top_Frame")
    trailing_plant("Plant", 1.500, YN - 0.170, h, pot=0.095, pot_h=0.230, crown=(0.300, 0.190, 0.280), seed=21, pot_col=(0.78, 0.76, 0.72, 1.0),
                   falls=[[(1.265, yf + 0.080, 2.160), (1.215, yf + 0.060, 1.900), (1.200, yf + 0.070, 1.550), (1.215, yf + 0.060, 1.200), (1.235, yf + 0.050, 0.880), (1.245, yf + 0.050, 0.620)],
                          [(1.300, yf - 0.030, 2.120), (1.240, yf - 0.015, 1.880), (1.235, yf - 0.010, 1.600), (1.250, yf - 0.010, 1.350)],
                          [(1.250, yf + 0.170, 2.140), (1.205, yf + 0.180, 1.820), (1.215, yf + 0.170, 1.480), (1.225, yf + 0.150, 1.080), (1.235, yf + 0.140, 0.780)],
                          [(1.560, yf - 0.035, 2.110), (1.555, yf - 0.035, 1.930), (1.545, yf - 0.030, 1.790)]])


def build_walls():
    """What hangs on the walls, each once, where the paintings have it."""
    dusk, land = (0.42, 0.40, 0.50, 1.0), (0.18, 0.20, 0.22, 1.0)
    # W wall: the big print of the river at dusk, three small ones under it, the pin board over the bed
    poster("Bed_Print_Frame", (XW, 2.235, 2.045), '+X', 0.860, 0.830, dusk, land)
    poster("Wall_W_Snapshot_A", (XW, 1.925, 1.405), '+X', 0.115, 0.290, dusk, land)
    poster("Wall_W_Snapshot_B", (XW, 2.205, 1.365), '+X', 0.345, 0.450, (0.46, 0.46, 0.46, 1.0), land)
    poster("Wall_W_Snapshot_C", (XW, 2.605, 1.415), '+X', 0.220, 0.295, (0.16, 0.16, 0.18, 1.0), land)
    B = D.Solid(D.frame_to(XW, 3.450, '+X', 1.805))
    B.box((0, 0.009, 0), (0.740, 0.018, 0.590), (0.62, 0.47, 0.32, 1.0))
    frame(B, 0.775, 0.625, COL_WOOD, 0.030, 0.026)
    papers(B, 0.775, 0.625, 10, 5)
    B.emit("Wall_W_Pinboard")
    make_light_switch("Switch_Side_Door", (-ROOM_W / 2.0, 1.660), axis='Y', face_sign=1, z=1.46)
    # N wall: the framed map of the state
    M = D.Solid(D.frame_to(-1.845, YN, '-Y', 1.695))
    frame(M, 0.850, 1.010, COL_WOOD_DK, 0.026, 0.026)
    M.box((0, 0.008, 0), (0.810, 0.014, 0.970), (0.70, 0.62, 0.46, 1.0))
    M.prism([(-0.02, 0.36), (0.13, 0.36), (0.13, 0.12), (0.30, 0.08), (0.32, -0.12), (0.16, -0.24), (0.08, -0.40), (-0.02, -0.36), (-0.08, -0.18), (-0.17, -0.20), (-0.30, 0.02), (-0.02, 0.04)][::-1], 0.0150, 0.0225, (0.62, 0.52, 0.36, 1.0), 'Y')
    M.emit("Wall_N_Map")
    # E wall N of the desk: two prints over one another, a dark one beside them
    poster("Wall_E_Print_A", (XE, 4.190, 2.035), '-X', 0.480, 0.530, dusk, land)
    poster("Wall_E_Print_B", (XE, 4.190, 1.535), '-X', 0.470, 0.365, (0.46, 0.46, 0.46, 1.0), land)
    poster("Wall_E_Print_C", (XE, 4.760, 1.535), '-X', 0.430, 0.630, (0.16, 0.16, 0.18, 1.0), land)


def build_floor_things():
    """The rug half under the bed, and what lies on the floor in angle 1."""
    R = D.Solid()
    R.prism([(-1.09, 2.09), (0.77, 2.38), (1.01, 4.28), (-0.85, 3.99)], -0.004, 0.014, (0.29, 0.31, 0.37, 1.0))
    R.emit("Rug")
    D.make_shoes("Bed", -1.815, 2.045, 0.55, kind='sneaker', col=(0.13, 0.13, 0.15, 1.0), seed=2, name="Bed_Slippers")
    H = D.Solid()                                   # a shirt dropped by the bed: a low crumpled mound
    D._crumple(H, -0.640, 2.610, 0.010, 0.290, 0.200, 0.115, COL_NAVY, 9, 0.35)
    H.emit("Floor_Shirt_Garment")
    B = D.Solid(D.frame_yaw(0.215, 3.010, 0.25, 0.0140))
    B.box((0, 0, 0.040), (0.290, 0.200, 0.080), (0.50, 0.40, 0.30, 1.0), 0.004)
    B.box((0, 0, 0.066), (0.296, 0.206, 0.028), (0.54, 0.44, 0.33, 1.0), 0.004)
    B.emit("Floor_Flat_Box")


def main():
    clear_scene()
    build_shell()
    build_fan()
    build_window()
    build_bed()
    build_desk()
    build_dresser_closet()
    build_bookshelf()
    build_walls()
    build_floor_things()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/sam_bedroom.glb"))
    print(f"\n[build_sam_bedroom] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
