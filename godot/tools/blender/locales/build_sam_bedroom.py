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

Draft 7 targets: the fan's blades turning (they are a part of their own now,
Fan_Blades); her figure in the bed for the asleep views (the quilt over her);
the sprinkler's wet walk at 6:12; a view of its own for ch5's open door; the
hero pictures of the curtains and of the window retired (flat cards over what
is now cloth and a street: tools/meshy_roster.json, sam_bedroom_curtain_1..3
and sam_bedroom_window).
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

ROOM_W = 4.8; ROOM_D = 5.6; CEIL = 2.6
XW, XE, YS, YN = -ROOM_W / 2.0 + 0.10, ROOM_W / 2.0 - 0.10, 0.10, ROOM_D - 0.10     # the walls' faces
PAL_WALL = {"wall": (0.50, 0.62, 0.86, 1.0), "baseboard": (0.92, 0.92, 0.90, 1.0)}   # cornflower blue, white trim
COL_BOARDS = (0.66, 0.55, 0.41, 1.0)      # light oak boards
COL_OAK = (0.66, 0.52, 0.36, 1.0); COL_OAK_DK = (0.54, 0.42, 0.28, 1.0)
COL_WHITE = (0.92, 0.92, 0.90, 1.0)
COL_BEDDING = (0.90, 0.90, 0.88, 1.0); COL_QUILT = (0.58, 0.68, 0.88, 1.0)
COL_KWIK = (0.78, 0.18, 0.16, 1.0)       # the Kwik Stop red
DOOR = (1.30, 1.04, 0.86, 2.08)          # x, z middle, width, height
WIN = (0.0, 1.46, 1.70, 1.48)            # 2026-11-10 ("look at windows, if they are too small"): was 1.30 x 1.10, sill 0.95
CLOSET = (1.05, 1.03, 1.20, 2.06)        # y, z middle, width, height
GROUND = -2.90                           # the lawn, one floor down
LANDING_OPEN_DEG = 0.0                   # her door is shut in the text (see above); 30 builds the landing behind it


def _runs(gap_window=False):
    """the walls' runs at the floor, with gaps at the door and the closet (and, higher up, at the window)"""
    dx, dw = DOOR[0], DOOR[2] / 2.0 + 0.080
    cy, cw = CLOSET[0], CLOSET[2] / 2.0 + 0.080
    r = [((XW, YS), (dx - dw, YS), '+Y'), ((dx + dw, YS), (XE, YS), '+Y'),
         ((XE, YS), (XE, cy - cw), '-X'), ((XE, cy + cw), (XE, YN), '-X'),
         ((XW, YS), (XW, YN), '+X')]
    if gap_window:
        ww = WIN[2] / 2.0 + 0.085
        return r + [((XW, YN), (-ww, YN), '-Y'), ((ww, YN), (XE, YN), '-Y')]
    return r + [((XW, YN), (XE, YN), '-Y')]


def build_shell():
    make_box("Subfloor_Slab", (0.0, ROOM_D / 2.0, -0.066), (ROOM_W + 0.4, ROOM_D + 0.4, 0.10), (0.40, 0.32, 0.24, 1.0))
    D.make_plank_floor("Room", XW, YS, XE, YN, along='Y', w=0.150, col=COL_BOARDS, seed=6)
    make_box("Closet_Threshold", (ROOM_W / 2.0, CLOSET[0], -0.008), (0.20, CLOSET[2], 0.016), COL_BOARDS)
    GEO.AUTO_CHAMFER = False                        # the piers of a cut wall meet flush: a cut edge drew a groove over every door
    make_wall("Wall_W", (-ROOM_W / 2.0, ROOM_D / 2.0, 0), length=ROOM_D + 0.4, height=CEIL, axis='Y', palette=PAL_WALL, with_baseboard=False)
    make_wall_with_openings("Wall_E", (ROOM_W / 2.0, ROOM_D / 2.0, 0), length=ROOM_D + 0.4, height=CEIL, axis='Y', palette=PAL_WALL, baseboard_face_sign=0, openings=[CLOSET])
    make_wall_with_openings("Wall_N", (0.0, ROOM_D, 0), length=ROOM_W + 0.4, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=0, openings=[WIN])
    make_wall_with_openings("Wall_S", (0.0, 0.0, 0), length=ROOM_W + 0.4, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=0, openings=[DOOR])
    GEO.AUTO_CHAMFER = True
    make_box("Ceil_Slab", (0.0, ROOM_D / 2.0, CEIL + 0.05), (ROOM_W + 0.4, ROOM_D + 0.4, 0.10), (0.94, 0.94, 0.92, 1.0))
    D.make_panelled_ceiling("Room", XW, YS, XE, YN, CEIL, center=(0.0, 2.9), dx=1.10, dy=1.30, w=0.15, deep=0.055)
    D.make_crown("Room", [((XW, YS), (XW, YN), '+X'), ((XE, YS), (XE, YN), '-X'), ((XW, YN), (XE, YN), '-Y'), ((XW, YS), (XE, YS), '+Y')], CEIL, col=COL_WHITE)
    D.make_wainscot("Room", _runs(True), h=1.02, step=0.40, col=COL_WHITE)
    ww = WIN[2] / 2.0 + 0.085
    D.make_wainscot("Room_Under_Window", [((-ww, YN), (ww, YN), '-Y')], h=WIN[1] - WIN[3] / 2.0 - 0.140, step=0.42, col=COL_WHITE)
    D.make_skirting("Room", _runs(), h=0.125, t=0.022, col=COL_WHITE)
    # her door: a six-panel leaf in a deep casing, shut
    dx = DOOR[0]
    D.make_real_door("Bedroom_Door", dx, 0.0, axis='X', hinge=1, swing=1, open_deg=LANDING_OPEN_DEG, w=DOOR[2], h=DOOR[3], col=COL_WHITE)
    if LANDING_OPEN_DEG > 0:
        D.make_landing("Landing", dx, 0.0, '-Y')
    else:
        make_box("Bedroom_Door_Beyond", (dx, -0.11, 1.05), (DOOR[2] + 0.10, 0.02, 2.14), (0.80, 0.78, 0.72, 1.0))     # the landing's side: nothing shows round a shut door
    make_light_switch("Switch_Door", (dx - 0.62, 0.0), axis='X', face_sign=1, z=1.20)
    # the ceiling: a plaster ring round the fan, the air vent by the window, the smoke alarm inside the door
    D.make_floor_register("Ceiling", 1.10, 4.20, 'X', w=0.40, d=0.22, z0=CEIL, col=COL_WHITE, wall='ceiling')
    D.make_smoke_detector("Room", 1.10, 1.50, CEIL)
    D.make_floor_register("Floor", 0.10, 5.16, 'X', w=0.34, d=0.14, z0=0.0)


def build_fan():
    """THE FAN — "The fan still clicks on the third rotation." The canopy, the downrod, the motor, five blades on their
    irons, the bowl of the light, the pull chains."""
    fx, fy = 0.0, 2.9
    M = D.Solid(lambda p: (fx + p[0], fy + p[1], CEIL + p[2]))
    M.lathe((0, 0, 0), [(0.0, -0.022), (0.100, -0.022), (0.130, -0.014), (0.180, -0.016), (0.205, -0.030), (0.230, -0.030), (0.250, -0.012), (0.272, -0.008), (0.276, 0.0), (0.0, 0.0)], (0.94, 0.94, 0.92, 1.0), 40)
    M.emit("Fan_Ceiling_Medallion")
    D.make_ceiling_fan("Fan", fx, fy, CEIL - 0.018, r=0.70, drop=0.28, blade_col=COL_OAK, metal=COL_WHITE, phase=math.radians(12.0))


def build_window():
    """The window on the cul-de-sac and the curtains; past it, one floor down, the street."""
    wx, wz, ww, wh = WIN
    D.make_deep_window("Window", wx, ROOM_D, '-Y', w=ww, h=wh, z_mid=wz, units=2, col=COL_WHITE, stool=0.115,
                       names={'frame': "Window_Frame", 'glass': "Window_Glass"})
    D.make_curtain_pair("Window", wx, YN, '-Y', w=ww, z_top=wz + wh / 2.0 + 0.165, z_bot=0.035, off=0.225, pane=0.44, over=0.33, folds=5, deep=0.040, col=(0.88, 0.86, 0.80, 1.0),
                        names=("Curtain_Drape_E", "Curtain_Drape_W"), seed=4)     # (the kit's left hand is the room's east)
    # the sheer, drawn aside behind the east drape, its hem on the stool
    S = D.Solid(D.frame_to(wx, YN, '-Y'))
    n, m = 40, 14
    z1, z0 = wz + wh / 2.0 + 0.10, wz - wh / 2.0 + 0.030
    S.sheet([[(-ww / 2.0 - 0.02 + 0.40 * i / n, 0.088 + 0.014 * math.sin(2 * math.pi * 7 * i / n + 0.6 * j / m), z1 - (z1 - z0) * j / m) for j in range(m + 1)] for i in range(n + 1)], 0.007, (0.96, 0.96, 0.94, 1.0))
    S.emit("Curtain_Sheer")
    # small things on the stool
    D.make_things("Window_Stool", 0.0, YN, wz - wh / 2.0 + 0.013, [('plant', -0.30, 0.062, 0.62), ('candle', 0.34, 0.060, 0.8), ('shell', 0.20, 0.062, 0.8)], seed=8, out='-Y')
    build_street()


def build_street():
    """What she looks down on: "Outside, the busted sprinkler head flicks its crooked little jet across the sidewalk."
    u runs to the right as she looks out, v away from the house."""
    g = GROUND
    lawn = 8.3
    w = O.make_window_world("View_Front", "N", ROOM_D, 0.0, "front", ground_z=g, seed=4, win=(WIN[2], WIN[3], WIN[1]), outer=0.10, lower_roof=True, lawn=lawn, reach=88.0, skip=('lamp',))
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
    su, sv = 2.35, lawn - 0.55
    H = D.Solid(lambda q: P(*q))
    H.lathe((su, sv, 0.0), [(0.0, 0.0), (0.085, 0.0), (0.085, 0.030), (0.042, 0.040), (0.036, 0.120), (0.052, 0.130), (0.052, 0.185), (0.030, 0.205), (0.0, 0.205)], (0.22, 0.24, 0.22, 1.0), 14)
    H.box((su - 0.045, sv + 0.02, 0.165), (0.055, 0.028, 0.030), (0.30, 0.32, 0.30, 1.0), 0.004, yaw=0.7, pitch=0.3)
    H.box((su + 0.050, sv, 0.150), (0.012, 0.030, 0.060), (0.70, 0.70, 0.66, 1.0), roll=0.3)
    H.emit("Sprinkler_Head")
    path = []
    for k in range(15):
        t = k / 14.0
        path.append(P(su - 0.06 - 1.55 * t, sv + 0.04 + 1.62 * t, 0.17 + 3.5 * t * (1 - t) * 0.42 * 2.0 + 0.035 * math.sin(7 * t) - 0.13 * t))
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
    # the water tower over the roofs: sixty-two feet, a drum on four raked legs
    make_tower(P)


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


def make_tower(P):
    tu, tv = -18.5, 57.5
    T = D.Solid(lambda q: P(tu + q[0], tv + q[1], q[2]))
    st, tk = (0.72, 0.74, 0.76, 1.0), (0.86, 0.87, 0.86, 1.0)
    leg = lambda a, z: ((6.0 - 0.95 * z / 15.6) * math.cos(a), (6.0 - 0.95 * z / 15.6) * math.sin(a), z)
    an = [math.pi / 4 + k * math.pi / 2 for k in range(4)]
    for k, a in enumerate(an):
        b = an[(k + 1) % 4]
        T.tube([leg(a, 0.0), leg(a, 15.7)], 0.30, st, 8)
        for z in (5.2, 10.4):
            T.tube([leg(a, z), leg(b, z)], 0.13, st, 6)
        for z0, z1 in ((0.3, 5.2), (5.2, 10.4), (10.4, 15.0)):
            T.tube([leg(a, z0), leg(b, z1)], 0.07, st, 5)
            T.tube([leg(b, z0), leg(a, z1)], 0.07, st, 5)
    T.lathe((0, 0, 0), [(0.0, 0.0), (0.70, 0.0), (0.60, 0.5), (0.60, 12.8), (0.9, 13.2), (0.0, 13.2)], st, 14)
    T.lathe((0, 0, 0), [(0.0, 12.9), (2.6, 13.0), (4.4, 14.2), (5.0, 15.6), (5.0, 19.4), (4.6, 20.1), (3.2, 20.6), (1.2, 20.95), (0.0, 21.05)], tk, 30, 'Z', True)
    T.lathe((0, 0, 0), [(4.9, 15.5), (5.9, 15.5), (5.9, 15.62), (4.9, 15.62)], st, 30)
    for z in (16.1, 16.6):
        T.ring((0, 0, z), 5.8, 0.05, st, 30, 5)
    for k in range(20):
        a = k * math.pi / 10
        T.box((5.8 * math.cos(a), 5.8 * math.sin(a), 16.05), (0.08, 0.08, 1.1), st)
    T.tube([(5.15, 0.0, 0.0), (5.15, 0.0, 20.0)], 0.16, st, 6)
    T.lathe((0, 0, 21.0), [(0.0, 0.0), (0.25, 0.0), (0.14, 0.3), (0.14, 1.0), (0.0, 1.1)], st, 8)
    T.emit("View_Front_Water_Tower")


def build_bed():
    """The bed she lay awake in, head to the W wall; the nightstand with the lamp and the dream notebook ("She wakes at
    03:04. She writes the dream down.")."""
    bx, by = XW + 1.095, 3.55
    D.make_real_bed("Bed", bx, by, '-X', w=1.40, d=2.00, frame='panel', state='slept', up='-Y', pillows=2, quilt='squares', seed=3, wood=COL_OAK,
                    sheet_col=COL_BEDDING, quilt_col=COL_QUILT, quilt_col2=(0.84, 0.86, 0.90, 1.0), under_col=(0.90, 0.88, 0.83, 1.0), under_col2=(0.70, 0.75, 0.84, 1.0), head_h=1.16, foot_h=0.52)
    nx, ny = XW + 0.25, by + 0.95
    top = D.make_real_nightstand("Bedside", XW, ny, '+X', w=0.46, d=0.44, h=0.599, col=COL_WHITE, seed=2)
    D.make_table_lamp("Bedside_Lamp", nx - 0.05, ny + 0.06, top, h=0.46, name="Bedside_Lamp")
    N = D.Solid(D.frame_yaw(nx + 0.06, ny - 0.10, 0.0, top))
    N.box((0, 0, 0.0015), (0.15, 0.21, 0.003), (0.30, 0.42, 0.62, 1.0), 0.0)
    N.box((0.002, 0, 0.0070), (0.142, 0.200, 0.0085), D.PAPER)
    N.box((0, 0, 0.0127), (0.15, 0.21, 0.003), (0.30, 0.42, 0.62, 1.0), 0.0)
    for k in range(12):                             # its wire spine
        N.ring((-0.075, -0.093 + 0.0169 * k, 0.0072), 0.0092, 0.0014, (0.74, 0.74, 0.76, 1.0), 10, 4, 'Y')
    N.emit("Dream_Notebook")
    N = D.Solid()
    N.limb([(nx + 0.045, ny - 0.17, top + 0.0195), (nx + 0.075, ny - 0.035, top + 0.0195)], (0.0050, 0.0050), (0.12, 0.12, 0.14, 1.0), 8)
    N.limb([(nx + 0.048, ny - 0.157, top + 0.0255), (nx + 0.057, ny - 0.115, top + 0.0255)], (0.0022, 0.0016), D.BRASS, 5)
    N.emit("Dream_Notebook_Pen")
    D.make_things("Bedside", XW, ny, top, [('glass', -0.145, 0.335)], seed=3, out='+X', name="Bedside_Water")
    make_wall_outlet("Outlet_Bed", (-ROOM_W / 2.0, ny + 0.33), axis='Y', face_sign=1, z=0.30)
    make_tube("Bedside_Lamp_Cord", [(nx - 0.05, ny + 0.14, top + 0.010), (nx - 0.08, ny + 0.225, top + 0.012), (nx - 0.09, ny + 0.262, top - 0.05), (XW + 0.05, ny + 0.30, 0.42), (XW + 0.045, ny + 0.33, 0.315)], 0.006, (0.86, 0.86, 0.84, 1.0), segments=6)
    D.make_shoes("Bed", bx + 0.62, by - 1.06, 0.25, kind='slipper', col=(0.86, 0.66, 0.72, 1.0), seed=2, name="Bed_Slippers")
    D.make_books_stack("Bed_Floor", XW + 0.24, by - 0.95, n=5, w=0.22, d=0.16, yaw=1.3, seed=4)
    # over the bed: the print (a hero picture hangs there: its centre and size stay), two small frames beside it
    D.make_framed("Bed_Print", (XW, by, 1.62), '+X', 0.70, 0.52, bar=0.050, deep=0.030, mat=0.0, picture='landscape', col=COL_OAK_DK, seed=3, name="Bed_Print_Frame", picture_name="Bed_Print_Image")
    D.make_framed("Wall_W_Small_A", (XW, by + 0.80, 1.74), '+X', 0.30, 0.38, bar=0.032, mat=0.040, picture='leaves', col=COL_WHITE, seed=5)
    D.make_framed("Wall_W_Small_B", (XW, by - 0.70, 1.70), '+X', 0.34, 0.28, bar=0.032, mat=0.035, picture='boat', col=D.WALNUT, seed=6)


def build_on_bed():
    """What lay on the bed with her: a paperback face down, a small cushion, a stuffed rabbit pushed to the wall side."""
    top = 0.625
    D.make_open_book("Bed_Paperback", -1.42, 3.12, 1.9, z0=top + 0.012, w=0.12, h=0.18, face_down=True, col=(0.62, 0.34, 0.28, 1.0), seed=5)
    C = D.Solid(D.frame_yaw(-1.60, 3.92, 0.5))
    D._pillow(C, 0.0, 0.0, 0.748, 0.36, 0.30, 0.12, __import__('random').Random(31), (0.86, 0.72, 0.44, 1.0), dent=0.25, tip=0.25, n=12)
    C.emit("Bed_Small_Cushion")


def build_desk():
    """The desk on the E wall: the lamp, the legal pad with the WEDNESDAY LIST, pens, the corkboard over it, the shelf over that."""
    dx, dy = XE - 0.30, 2.70
    D.make_real_desk("Desk", XE, dy, '-X', w=1.24, d=0.60, h=0.76, col=COL_OAK, pedestal=1, seed=3)
    D.make_real_chair("Desk", dx - 0.64, dy + 0.05, -math.pi / 2.0 + 0.10, col=COL_OAK, seat_col=COL_QUILT, w=0.43)
    D.make_cloth_over("Desk_Chair_Hoodie", dx - 0.64 - 0.262, dy + 0.025, 0.925, 'Y', kind='hoodie', bar=0.045, w=0.40, front=0.46, back=0.26, face='-X', col=(0.45, 0.47, 0.54, 1.0), seed=6)
    D.make_table_lamp("Desk_Lamp", dx + 0.12, dy + 0.42, 0.76, h=0.48, shade=(0.30, 0.42, 0.66, 1.0), name="Desk_Lamp")
    P = D.Solid(D.frame_yaw(dx - 0.06, dy - 0.05, 0.0, 0.760))
    P.box((0, 0, 0.0040), (0.22, 0.30, 0.0080), (0.96, 0.90, 0.44, 1.0), 0.001)
    P.box((0, 0.142, 0.0052), (0.222, 0.018, 0.0104), (0.62, 0.30, 0.24, 1.0), 0.001)
    P.emit("Legal_Pad")
    # the top sheet: WEDNESDAY LIST in block capitals, the items under it
    # (pass 581) written on the Wednesday of ch4_sam_list, and only there on the pad
    make_box("Wednesday_List_Header__sam_bedroom_list", (dx - 0.06, dy - 0.17, 0.7685), (0.16, 0.03, 0.001), (0.12, 0.12, 0.16, 1.0))
    for k in range(5):
        make_box(f"Wednesday_List_Line_{k}__sam_bedroom_list", (dx - 0.06, dy - 0.11 + k * 0.045, 0.7685), (0.17, 0.008, 0.001), (0.20, 0.22, 0.40, 1.0))
    N = D.Solid()
    N.limb([(dx + 0.09, dy - 0.10, 0.7655), (dx + 0.115, dy + 0.04, 0.7655)], (0.0055, 0.0055), (0.12, 0.14, 0.30, 1.0), 8)
    N.emit("Desk_Pen")
    D.make_things("Desk", XE, dy, 0.76, [('cup', -0.455, 0.14)], seed=5, out='-X', name="Desk_Mug_Pens")
    D.make_things("Desk", XE, dy, 0.76, [('books', -0.26, 0.13), ('photo', 0.13, 0.11), ('mug', 0.24, 0.40, 0.95), ('speaker', 0.56, 0.12, 0.9), ('tissue', -0.50, 0.38)], seed=9, out='-X')
    # the corkboard: the Kwik Stop shift schedule, a photo strip, a ticket stub, all she keeps, pinned over one another
    # (2026-11-08) 12 cm higher: at 1.55 the desk lamp's shade stood across the board's lower corner from the desk chair
    cz = 1.67
    D.make_pinboard("Corkboard", (XE, dy, cz), '-X', w=1.06, h=0.72, seed=4, papers=24, string=False, name="Corkboard_Frame", pinned_name="Corkboard_Pinned_Papers")
    make_wall_outlet("Outlet_Desk", (ROOM_W / 2.0, dy + 0.95), axis='Y', face_sign=-1, z=0.30)
    # (pass 489) THE SHELF ABOVE THE DESK. "Yours. The blue bedroom. The shelf
    # above the desk. Where the bayou photograph is." / "She places it on the
    # shelf above her desk, beside her grandmother's bayou photograph and the
    # cracked mirror shard she had, in mid-July, found in the parking lot of
    # the Kwik Stop" (ch9 n84, n86). A painted board on two brackets over the
    # corkboard; the photograph in its frame leaning on the wall. The shard
    # and the notebook only in October (sam_bedroom_ch9).
    sz = 2.13
    D.make_wall_shelf("Desk", (XE, dy, sz + 0.0125), '-X', w=1.16, d=0.22, t=0.026, drop=0.075, col=COL_WHITE, things=[('plant', -0.49, 0.11, 0.70), ('tin', 0.50, 0.10, 0.9)], seed=11)
    th = 0.14                                       # the bayou photograph: a dark frame leaning on the wall, still water and a tree
    ct, st = math.cos(th), math.sin(th)
    F = D.Solid(lambda p, f=D.frame_to(XE, dy - 0.24, '-X', sz + 0.0135): f((p[0], 0.046 + p[1] * ct - (p[2] + 0.105) * st, (p[2] + 0.105) * ct + p[1] * st)))
    I = D.Solid(F.xf)
    D._frame(F, 0.26, 0.21, 0.0, COL_OAK_DK, 0.028, 0.020, 0.0, 'bayou', __import__('random').Random(12), inside=I)
    F.emit("Bayou_Photo_Frame")
    I.emit("Bayou_Photo_Print")
    T = "__sam_bedroom_ch9"
    # the shard: a jagged silvered triangle leaning on the wall (two
    # overlapping slivers), its back's dark paint showing at the broken edge
    silver = (0.88, 0.92, 0.96, 1.0)
    make_rot_box("Mirror_Shard" + T, (XE - 0.075, dy + 0.01, sz + 0.0125 + 0.040), (0.006, 0.075, 0.075), silver, yaw=0.0, roll=0.75)
    make_rot_box("Mirror_Shard_Sliver" + T, (XE - 0.075, dy + 0.055, sz + 0.0125 + 0.026), (0.006, 0.050, 0.046), silver, roll=-0.40)
    make_rot_box("Mirror_Shard_Back" + T, (XE - 0.070, dy + 0.01, sz + 0.0125 + 0.040), (0.003, 0.079, 0.079), (0.20, 0.20, 0.22, 1.0), roll=0.75)
    make_box("Oct_Notebook" + T, (XE - 0.11, dy + 0.30, sz + 0.0125 + 0.006), (0.15, 0.21, 0.012), (0.30, 0.30, 0.34, 1.0))
    make_box("Oct_Notebook_Page" + T, (XE - 0.11, dy + 0.30, sz + 0.0125 + 0.0125), (0.13, 0.19, 0.001), (0.94, 0.94, 0.90, 1.0))
    make_cyl("Oct_Notebook_Coil" + T, (XE - 0.19, dy + 0.30, sz + 0.0125 + 0.008), 0.006, 0.20, (0.70, 0.70, 0.72, 1.0), axis='Y', segments=6)


def build_dresser_closet():
    """The dresser by the door (her phone on it, the mirror, the name tag), the closet with one door slid back and the
    work polo hanging in front of the other."""
    ddx, ddy = -1.15, YS + 0.26
    D.make_real_dresser("Dresser", ddx, YS, '+Y', w=1.10, d=0.48, h=0.92, cols=2, rows=3, col=COL_WHITE, open_=(0, 2, 0.085), seed=5)
    make_smartphone("Nightstand_Phone", ddx + 0.25, ddy + 0.05, (0.9255) - 0.0055, state="lock", along="Y", w=0.072, l=0.145)   # (pass 456) a phone, not a dark slab
    K = D.Solid(D.frame_yaw(ddx - 0.10, ddy + 0.10, 0.15, 0.921))
    K.box((0, 0, 0.0035), (0.080, 0.028, 0.006), COL_KWIK, 0.0015)
    K.box((0, 0.002, 0.0072), (0.050, 0.010, 0.0016), (0.96, 0.94, 0.88, 1.0))
    K.box((0, 0.012, 0.010), (0.030, 0.006, 0.010), D.BRASS, 0.001)
    K.emit("Kwik_Name_Tag")
    make_lathe("Dresser_Dish", (ddx - 0.32, ddy + 0.02, 0.921), [(0.0, 0.0), (0.050, 0.0), (0.082, 0.026), (0.086, 0.034), (0.076, 0.032), (0.046, 0.010), (0.0, 0.008)], (0.80, 0.76, 0.86, 1.0), segments=20)
    K = D.Solid(D.frame_yaw(ddx - 0.32, ddy + 0.02, 0.4, 0.933))
    K.ring((0.0, 0.0, 0.006), 0.017, 0.0026, (0.76, 0.76, 0.74, 1.0), 14, 5)
    for a in (0.3, 1.3, -0.8):                      # two keys and the fob
        c, s = math.cos(a), math.sin(a)
        K.limb([(0.012 * c, 0.012 * s, 0.007), (0.030 * c, 0.030 * s, 0.008)], (0.011, 0.0022), (0.72, 0.70, 0.62, 1.0), 8)
        K.limb([(0.028 * c, 0.028 * s, 0.008), (0.062 * c, 0.062 * s, 0.013)], (0.0042, 0.0020), (0.72, 0.70, 0.62, 1.0), 6)
    K.emit("Car_Keys")
    D.make_things("Dresser", ddx, YS, 0.920, [('photo', 0.42, 0.11), ('bottle', -0.04, 0.10), ('jar', 0.06, 0.13, 0.9), ('bottle', 0.135, 0.09, 0.8), ('brush', 0.425, 0.365), ('tin', 0.065, 0.375, 0.9), ('candle', -0.46, 0.13), ('tissue', -0.27, 0.12)], seed=14, out='+Y')
    mz = 1.44
    D.make_framed("Dresser_Mirror", (ddx, YS, mz), '+Y', 0.86, 0.76, bar=0.060, deep=0.034, mat=0.0, picture='mirror', col=COL_WHITE, name="Dresser_Mirror_Frame", picture_name="Dresser_Mirror")
    B = D.Solid(D.frame_to(ddx, YS, '+Y', mz))      # its two glazing bars
    B.box((0, 0.024, 0), (0.026, 0.022, 0.645), COL_WHITE, 0.005)
    B.box((0, 0.024, 0), (0.745, 0.020, 0.026), COL_WHITE, 0.005)
    B.emit("Dresser_Mirror_Bars")
    # tucked in the mirror's frame: snapshots, a card, a ticket, a string of beads over the corner
    M = D.Solid(D.frame_to(ddx, YS, '+Y', mz))
    for k, (u, z, w, h, a, col) in enumerate(((-0.335, 0.170, 0.100, 0.130, 0.10, (0.86, 0.80, 0.70, 1.0)), (-0.345, 0.020, 0.090, 0.090, -0.14, (0.60, 0.70, 0.78, 1.0)), (-0.330, -0.130, 0.105, 0.075, 0.06, (0.78, 0.62, 0.60, 1.0)),
                                              (0.330, 0.290, 0.075, 0.110, -0.12, (0.72, 0.78, 0.66, 1.0)), (0.150, -0.305, 0.130, 0.060, 0.05, (0.90, 0.84, 0.60, 1.0)))):
        M.box((u, 0.032 + 0.0015 * k, z), (w, 0.0022, h), (0.95, 0.95, 0.92, 1.0), 0.0, pitch=a, roll=0.06)
        M.box((u, 0.0335 + 0.0015 * k, z + 0.004), (w - 0.016, 0.0016, h - 0.024), col, 0.0, pitch=a, roll=0.06)
    for k in range(30):
        t = k / 29.0
        an = math.pi * t
        M.lathe((0.395 - 0.045 * math.cos(an * 2) * 0.5, 0.044 + 0.004 * (k % 2), 0.375 - 0.30 * math.sin(an) - 0.02), [(0.0, -0.0075), (0.0075, 0.0), (0.0, 0.0075)], ((0.80, 0.36, 0.42, 1.0), (0.90, 0.86, 0.74, 1.0), (0.36, 0.52, 0.66, 1.0))[k % 3], 6)
    M.emit("Dresser_Mirror_Photo")
    # the closet: cut into the E wall's S end
    cy = CLOSET[0]
    D.make_real_closet("Closet", ROOM_W / 2.0, cy, '+X', w=CLOSET[2], h=CLOSET[3], depth=0.64, ceil=CEIL - 0.10, inner=0.16, doors='sliding', open_=0.50, open_end=1, col=COL_WHITE, seed=3)
    # the work polo, on its hanger in front of the shut leaf, hooked over the casing's head
    hx, hy, hz = XE - 0.105, cy + 0.30, CLOSET[3] + 0.118
    H = D.Solid()
    H.limb([(XE - 0.030, hy, hz + 0.026), (hx + 0.034, hy, hz + 0.030), (hx + 0.012, hy, hz + 0.022), (hx, hy, hz + 0.030)], (0.010, 0.004), D.IRON, 6, flat=(0, 0, 1))
    H.emit("Kwik_Polo_Hanger")
    D.make_garment("Kwik", hx, hy, hz, '-X', 'polo', col=COL_KWIK, seed=7, flat_to_wall=False, name="Kwik_Polo")
    L = D.Solid(D.frame_to(hx - 0.036, hy, '-X', hz - 0.290))
    L.box((0.085, 0.004, 0), (0.075, 0.006, 0.048), (0.96, 0.92, 0.80, 1.0), 0.001)
    L.emit("Kwik_Polo_Logo")
    # the laundry basket between the closet and the desk
    D.make_basket("Laundry", XE - 0.29, 1.875, r=0.180, h=0.44, col=(0.86, 0.86, 0.84, 1.0), seed=3, name="Laundry_Basket")


def build_bookshelf():
    """The bookshelf on the N wall E of the window (paperbacks, the yearbooks, a plant on top), and the low one on the W
    wall with her boxes in it."""
    bx = 1.70
    top = D.make_real_bookcase("Bookshelf", bx, YN, '-Y', w=0.86, h=1.60, d=0.30, shelves=4, col=COL_WHITE, seed=2, fill=('boxes', 'books', 'mixed', 'books'))
    P = D.Solid()
    D._plant(P, bx - 0.10, YN - 0.15, top, __import__('random').Random(21), 1.35, trail=True, pot=(0.86, 0.80, 0.72, 1.0))
    P.emit("Plant")
    D.make_things("Bookshelf_Top", bx, YN, top, [('box', -0.27, 0.15), ('bear', 0.31, 0.15, 0.95)], seed=6, out='-Y')
    low = D.make_real_bookcase("Low_Shelf", XW, 1.42, '+X', w=1.04, h=0.78, d=0.33, shelves=2, col=COL_WHITE, seed=7, fill=('boxes', 'mixed'),
                               top_things=[('globe', 0.40, 0.0), ('books', 0.10, 0.0), ('photo', -0.14, -0.05), ('jar', -0.27, 0.02), ('bear', -0.42, 0.0, 1.0)])
    D.make_framed("Wall_W_Group_A", (XW, 1.72, 1.62), '+X', 0.42, 0.54, bar=0.040, mat=0.055, picture='flower', col=COL_OAK_DK, seed=8)
    D.make_framed("Wall_W_Group_B", (XW, 1.26, 1.76), '+X', 0.32, 0.26, bar=0.032, mat=0.035, picture='abstract', col=COL_WHITE, seed=9)
    D.make_framed("Wall_W_Group_C", (XW, 1.26, 1.44), '+X', 0.32, 0.26, bar=0.032, mat=0.035, picture='landscape', col=D.WALNUT, seed=10)
    D.make_framed("Wall_W_Group_D", (XW, 0.84, 1.62), '+X', 0.30, 0.40, bar=0.032, mat=0.045, picture='leaves', col=COL_OAK, seed=13)


def build_clutter():
    """What a seventeen-year-old's room has on its floor and its other walls."""
    # by the door: a peg rail with a jacket, a hoodie, a tote, a cap; the school bag and shoes under it
    D.make_coat_hooks("By_Door", (0.12, YS, 1.74), '+Y', w=0.86, hooks=4, col=COL_OAK, hang=(('hoodie', 0, 5), ('bag', 1, 1), ('shirt', 3, 3)), seed=4)
    D.make_backpack("School", 0.02, YS + 0.165, 0.10, col=(0.30, 0.36, 0.46, 1.0), seed=3)
    D.make_shoes("Work", 0.42, YS + 0.27, -math.pi / 2.0 - 0.1 + math.pi, kind='sneaker', col=(0.24, 0.26, 0.32, 1.0), seed=3)
    # rolled posters in a tall basket in the SW corner
    D.make_basket("Poster", XW + 0.24, YS + 0.27, r=0.145, h=0.36, clothes=False, seed=5)
    R = D.Solid()
    for k, (du, dv, l, r, lx, ly) in enumerate(((0.03, 0.02, 0.86, 0.034, 0.05, 0.04), (-0.05, -0.03, 0.74, 0.028, -0.04, 0.02), (0.01, -0.07, 0.95, 0.024, 0.02, -0.03), (-0.04, 0.055, 0.66, 0.030, -0.06, 0.07))):
        x0, y0 = XW + 0.24 + du, YS + 0.27 + dv
        p0, p1 = (x0, y0, 0.03), (x0 + lx, y0 + ly, l)
        R.limb([p0, p1], (r, r), ((0.94, 0.93, 0.88, 1.0), (0.80, 0.84, 0.86, 1.0), (0.90, 0.84, 0.74, 1.0), (0.94, 0.93, 0.90, 1.0))[k], 14)
        R.limb([(x0 + lx * 0.985, y0 + ly * 0.985, l + 0.0005), (x0 + lx, y0 + ly, l + 0.004)], (r * 0.62, r * 0.62), D.DARK, 12)
    R.emit("Poster_Rolls_Paper")
    # a heap of worn clothes at the foot of the low shelf, shoes kicked off, a rug with a turned corner
    D.make_clothes_heap("Floor", -1.18, 2.02, r=0.30, h=0.24, seed=3)
    D.make_shoes("Floor", 0.98, 1.42, 2.3, kind='sneaker', col=(0.86, 0.84, 0.80, 1.0), seed=6, tossed=True)
    D.make_rug("Floor", 0.34, 2.86, 1.45, 1.95, col=(0.40, 0.48, 0.66, 1.0), corner=1, seed=2, name="Rug")
    D.make_box_fan("Floor", 2.10, 3.70, math.pi / 2.0 + 0.12)
    D.make_open_book("Floor_A", 0.66, 4.22, 0.45, col=(0.46, 0.30, 0.28, 1.0), seed=2)
    D.make_open_book("Floor_B", 0.12, 4.42, -0.35, face_down=True, col=(0.30, 0.42, 0.52, 1.0), seed=3)
    D.make_books_stack("Floor_Window", 0.98, 4.60, n=4, w=0.24, d=0.18, yaw=0.9, seed=12)
    # the E wall past the desk: a big print, boxes and books on the floor, a small shelf
    D.make_framed("Wall_E_Print", (XE, 4.30, 1.66), '-X', 0.62, 0.84, bar=0.045, mat=0.060, picture='flower', col=COL_WHITE, seed=15)
    D.make_carton("Box_A", 1.98, 4.42, 0.10, w=0.46, d=0.38, h=0.34, seed=2)
    D.make_carton("Box_B", 1.99, 4.40, -0.12, w=0.38, d=0.30, h=0.24, z0=0.3435, open_=True, fill='clothes', seed=5)
    D.make_books_stack("Box", 1.66, 4.62, n=6, w=0.23, d=0.17, yaw=0.5, seed=8)
    D.make_framed("Wall_E_Small_A", (XE, 3.60, 1.93), '-X', 0.30, 0.24, bar=0.032, mat=0.030, picture='landscape', col=D.WALNUT, seed=22)
    D.make_framed("Wall_E_Small_B", (XE, 3.60, 1.58), '-X', 0.26, 0.34, bar=0.032, mat=0.035, picture='leaves', col=COL_OAK, seed=23)
    D.make_framed("Wall_E_Small_C", (XE, 4.92, 1.84), '-X', 0.34, 0.28, bar=0.032, mat=0.035, picture='abstract', col=COL_OAK_DK, seed=24)
    D.make_framed("Wall_E_Small_D", (XE, 4.92, 1.44), '-X', 0.28, 0.36, bar=0.032, mat=0.035, picture='boat', col=COL_WHITE, seed=25)
    # snapshots pegged on cords, high on three walls
    D.make_photo_line("Wall_W_A", (XW, 0.50, 2.32), (XW, 2.40, 2.30), '+X', sag=0.10, n=9, seed=2)
    D.make_photo_line("Wall_W_B", (XW, 2.62, 2.30), (XW, 5.10, 2.33), '+X', sag=0.12, n=11, seed=3)
    D.make_photo_line("Wall_E", (XE, 3.42, 2.32), (XE, 5.34, 2.30), '-X', sag=0.09, n=8, seed=4)
    D.make_framed("Wall_W_Small_C", (XW, 5.00, 1.58), '+X', 0.40, 0.50, bar=0.038, mat=0.050, picture='abstract', col=COL_OAK, seed=26)
    # a shelf over the mirror with old things on it
    D.make_wall_shelf("Wall_S", (-1.15, YS, 2.10), '+Y', w=1.00, d=0.19, col=COL_WHITE, seed=9, drop=0.11, things=[('box', -0.36, 0.09), ('bear', -0.12, 0.09, 1.15), ('vase', 0.10, 0.09), ('photo', 0.25, 0.07), ('tin', 0.41, 0.09)])
    D.make_rug("Door", 1.28, 0.56, 0.74, 0.48, col=(0.62, 0.58, 0.50, 1.0), corner=None, seed=5, name="Rug_Door")
    # the N wall between the bed and the window; the S wall over the door side
    D.make_framed("Wall_N_Small", (-1.76, YN, 1.62), '-Y', 0.34, 0.44, bar=0.034, mat=0.045, picture='boat', col=COL_OAK, seed=17)
    D.make_framed("Wall_S_Small", (0.12, YS, 2.10), '+Y', 0.46, 0.30, bar=0.034, mat=0.040, picture='landscape', col=COL_WHITE, seed=18)


def main():
    clear_scene()
    build_shell()
    build_fan()
    build_window()
    build_bed()
    build_on_bed()
    build_desk()
    build_dresser_closet()
    build_bookshelf()
    build_clutter()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/sam_bedroom.glb"))
    print(f"\n[build_sam_bedroom] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
