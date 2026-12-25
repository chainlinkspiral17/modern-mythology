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

DRAFT 7 (2026-12-25), for the painted 3D backgrounds. Andy on the Volume 6
prologue: "need a deeper build. they break too easily." The painter sees
only pale clay (tools/splat/angle_tool.py blocking), so everything is
now known by its shape: _props/deep_maya.py (cloth with folds and hems,
books, leaves, woven willow) and the shared kit deep_out.py / deep_in.py.
What the text gives this room and house, read again for this draft:
  - UPSTAIRS: "She crosses the hall" (ch2), "I'll walk up with you",
    "Maya goes downstairs" (ch4), "the upstairs window is lit" (ch5). So
    the north window looks DOWN on the back yard, 2.95 m below.
  - "the original 1991 pine, worn to a soft honey color" (ch4): boards,
    each its own; the row the third board lies in is a row of its own.
  - the prologue: cross-legged on her bed, a spiral notebook, 6:16; "a
    list, because lists are the only way I can think": the piles of
    filled notebooks. ch1, ch6: she lies "on top of the bedspread": the
    spread is drawn up, creased where she sits. The ThinkPad on the desk;
    the phone on the nightstand (ch14); "The fan is on" (ch23); the pale
    yellow ceiling (ch6, ch21); her grandfather's framed prints "around
    this house" (ch4). The radio is her GRANDMOTHER'S, downstairs in ch2,
    in her bedroom in ch4 and ch5: Maya has none, so none stands here.
Moved: the record player from the desk's sitting side to the south wall
(a chair has room now), the floor plant from under the preset camera to
the north-west corner. New: the closet in the east wall (2.12 to 3.62),
the chair and her cardigan, the low shelf under the tapestry, the coat
pegs, the wall shelf over the desk, a ceiling fan over the old dome.
Taken out: the wear patches and tints on the floor (they read as mats).

DRAFT 8 (2026-12-25): fitted to the eight pictures that are painted
already. They were painted over the first, simple set (draft 5), so the
paintings lead and this set stands where they have things; most of what
draft 7 added and they do not show is out again (the closet, the low and
the wall shelf, the chair, the stars, the curtains, the piles of filled
notebooks, the ceiling fan). New shapes: _props/fit_maya.py. Read off the
paintings with the cameras of tools/splat/plans/v6_maya_bedroom.json:
  - the bed, its rail and headboard, the quilt, the plaid throw and the
    pillows (painting 1); the nightstand, the bookcase and the row over
    it (1); the dresser (1 and 8); the round mirror and the strip of
    snapshots (2); the desk, laptop, tub and the corner's pictures (3);
    the narrow bookcase, the hamper and the pegs by the door (5); the
    cork board, the hook rail, the record player on its crate, the box
    fan and the fan's empty shell (6); door, notes and lampshade (2, 5).
  - the comic-book giant hangs on BOTH long walls: the paintings show a
    cloth on each, so there are two spots. The west one is wider than
    painting 1 has it, because painting 6 has its south edge 20 cm nearer
    the cork board: 6 paints that border, 1 the rest.
  - her door is SHUT now, as painted; the hall behind it still stands.
  - outside: roofs and trees lower, to the painted skyline. The paintings
    have palms there; the set has none (a Texas suburb).
Where the paintings disagree the loser's patch is on the skip list,
tools/splat/fixes/v6_maya_bedroom.json. Paintings 4 and 7 are skipped
whole: no camera matches them. The best one solved from the pictures
still misses by 55 (4) and 35 (7) points in the middle at 2048 wide.

DRAFT 9 (2026-12-25): the same fit, corrected after looking at the paint on
the set at the game's own fineness.
  - bed: the west post of its foot, the headboard and the ledge stood 10 to 20
    points off painting 1 (at 2048 wide); they are moved in.
  - the jointed wooden hand of painting 2 stands on the dresser (its paint
    lay on the wall behind); the army jacket on the tub is a draped cloth,
    the lamp's stem one curve, a small box with a drawer on the dresser.
  - the desk: its top 2 cm higher and its outline within 10 points of
    painting 3 (it was 21 off); books, laptop, lamp and mug moved with it. The
    mug has two handles and is crammed with pencils, as painted (their paint
    lay on the wall behind).
  - skip list: what one painting laid on the wall behind another's things is
    out (the desk of painting 8, the cork board and the cloth's edge of
    painting 5, the crate, the corner's pictures and the outlet of painting
    6, the corner's pictures of painting 2).
  - the plan is cut to the 8 painted angles and 6 new ones; "once" and "more"
    name the room as it is painted. No palms outside: oaks, pecans, houses.

DRAFT 10 targets: look at the 6 new angles once they are painted, and take
painting 1's panes off the yard then (its far things are a haze with palms);
the west side of the bed, the desk's underside and the wall round the scarf
have no paint until then; a real hollow under the third board (it is still a
dark sheet on the planks); her bed slept in for ch14, ch21 and ch23; Linda's
room to the same depth; a figure's sitting dent that follows her pose; the
filled notebooks back in one place where no painting looks, if a scene needs
them.
"""
import os, sys, math
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import palette as P
from _props.geometry import (clear_scene, make_box, make_chamfer_box, make_cyl, make_lathe,
                             make_tube, make_rot_box, make_blob, export_glb)
from _props.furniture import make_bed, make_lamp
from _props.structure import make_wall, make_ceiling, make_crown_molding, make_window, make_wall_with_openings
from _props.safety import make_smoke_detector, make_hvac_vent
from _props import geometry as GEO
from _props import deep_maya as M, fit_maya as F, deep_out as DO

ROOM_W = 4.8; ROOM_D = 5.6; CEIL = 2.6
FACE_W, FACE_E, FACE_N, FACE_S = -ROOM_W / 2.0 + 0.10, ROOM_W / 2.0 - 0.10, ROOM_D - 0.10, 0.10     # the walls' room faces
GROUND = -3.30                           # the yard: this room is upstairs
# Lavender walls, teal accent: cool, distinct from the boys' tan rooms.
PAL_WALL = {"wall": (0.60, 0.57, 0.65, 1.0), "baseboard": (0.47, 0.43, 0.49, 1.0)}      # as painted: a greyed lavender, its woodwork a shade deeper
TRIM = (0.86, 0.83, 0.88, 1.0)
COL_WOOD = (0.56, 0.42, 0.52, 1.0)
COL_ACCENT = (0.36, 0.72, 0.70, 1.0)     # teal
PINE = (0.60, 0.42, 0.29, 1.0)           # the honey pine, as brown as it is painted
DOOR_X, DOOR_W, DOOR_H = -0.015, 0.90, 2.17   # her door in the south wall, as painted
DESK_TOP = 0.778                         # as high as painting 3 has it
THIRD = 3.30                             # the third board in from the window: the middle of its row


def drop_parts(*prefixes):
    """take out parts a shared helper made that the painter only breaks on (the window's two hairline glints)"""
    try:
        import bpy
        for o in list(bpy.data.objects):
            if o.name.startswith(prefixes): bpy.data.objects.remove(o, do_unlink=True)
    except ImportError:
        pass


def build_shell():
    GEO.AUTO_CHAMFER = False             # a wall is cut round its openings into pieces: their eased edges drew seams across it
    # the dark between the boards, and the boards
    make_box("Floor_Slab", (0.0, ROOM_D / 2.0 + 0.05, -0.05), (ROOM_W + 0.2, ROOM_D + 0.1, 0.10), (0.24, 0.17, 0.14, 1.0))
    M.planks("Plank_Field", FACE_W, FACE_E, FACE_S, FACE_N, THIRD, pine=PINE)
    make_wall("Wall_W", (-ROOM_W / 2.0, ROOM_D / 2.0, 0), length=ROOM_D + 0.4, height=CEIL, axis='Y', palette=PAL_WALL, baseboard_face_sign=+1)
    make_wall("Wall_E", (ROOM_W / 2.0, ROOM_D / 2.0, 0), length=ROOM_D + 0.4, height=CEIL, axis='Y', palette=PAL_WALL, baseboard_face_sign=-1)
    make_wall_with_openings("Wall_N", (0.0, ROOM_D, 0), length=ROOM_W + 0.4, height=CEIL, axis='X',
              palette=PAL_WALL, baseboard_face_sign=-1, openings=[(0.0, 1.60, 1.60, 1.30)])
    make_wall_with_openings("Wall_S", (0.0, 0.0, 0), length=ROOM_W + 0.4, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1, openings=[(DOOR_X, DOOR_H / 2, DOOR_W, DOOR_H)])
    make_ceiling("Ceil", (0.0, ROOM_D/2.0, CEIL), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4,
                 with_grid=False, with_stains=False,
                 palette={"tile": (0.80, 0.75, 0.62, 1.0)})  # the pale yellow ceiling (ch6, ch21)
    for nm, ax, length, wx, wy in [
            ("Crown_W", 'Y', ROOM_D, -ROOM_W/2.0+0.10, ROOM_D/2.0),
            ("Crown_E", 'Y', ROOM_D, +ROOM_W/2.0-0.10, ROOM_D/2.0),
            ("Crown_N", 'X', ROOM_W, 0.0, ROOM_D-0.10),
            ("Crown_S", 'X', ROOM_W, 0.0, +0.10)]:
        make_crown_molding(nm, wall_x=wx, wall_y=wy, length=length, axis=ax, ceil_z=CEIL, palette={"wood": (0.48, 0.42, 0.52, 1.0)})
    GEO.AUTO_CHAMFER = True
    b = M.Bulk("Skirting_Boards"); c = PAL_WALL["baseboard"]
    M.skirting(b, 'Y', FACE_W, 1, FACE_S, FACE_N, c); M.skirting(b, 'X', FACE_N, -1, FACE_W, FACE_E, c); M.skirting(b, 'Y', FACE_E, -1, FACE_S, FACE_N, c)
    M.skirting(b, 'X', FACE_S, 1, FACE_W, DOOR_X - DOOR_W / 2 - .07, c); M.skirting(b, 'X', FACE_S, 1, DOOR_X + DOOR_W / 2 + .07, FACE_E, c)
    # the south wall is boarded beside the door: two battens to the ceiling and a rail across to the casing
    w = tuple(k * .92 for k in PAL_WALL["wall"][:3]) + (1.0,)
    for x in (.985, -.990): b.box((x, FACE_S + .008, CEIL / 2 + .07), (.046, .016, CEIL - .16), w, cut=.003)
    for x0, x1 in ((DOOR_X + DOOR_W / 2 + .07, .965), (-.970, DOOR_X - DOOR_W / 2 - .07)): b.box(((x0 + x1) / 2, FACE_S + .008, 2.195), (x1 - x0, .016, .036), w, cut=.003)
    b.emit()


def build_bed():
    # bed under the N window since 2026-07-15; its foot stays clear of the third board
    F.bed("Bed", foot=3.32)


def build_desk():
    F.desk("Desk", 1.327, FACE_E, 1.190, 1.795, DESK_TOP); F.desk_lamp(1.515, 1.682, DESK_TOP)
    # THE THINKPAD: "The message from F.T. sits at the top of the chat window" (pass 458)
    from _props.objects import make_laptop
    make_laptop("Laptop", 1.905, 1.555, DESK_TOP, screen="chat")
    F.desk_things(DESK_TOP); F.tub("Storage_Tub")            # "her rapid, cramped hand": the notebook lies open on her books


def build_walls():
    """what hangs on her walls, where the paintings have it (a0, a1, z0, z1 on the wall; read off with work/bin/spot.py). The comic-book
    giant hangs on both long walls: the paintings show a cloth on each."""
    W, E, N, S = ('W', FACE_W), ('E', FACE_E), ('N', FACE_N), ('S', FACE_S); k = (0.13, 0.11, 0.18, 1.0); v = (0.36, 0.20, 0.38, 1.0); bl = (0.18, 0.28, 0.40, 1.0)
    giant = lambda u, q: v if (abs(u - .5) < .20 and .12 < q < .92 and abs(u - .5) > .05 * (1 - q)) or (q > .74 and abs(u - .5) < .42) else (bl if (u * 7 + q * 5) % 3 < .8 else k)
    F.cloth_hanging("Tapestry_Body", W, ((2.875, 2.53), (4.90, 2.46), (4.775, .545), (2.755, .560)), k, giant, seed=1)
    F.cloth_hanging("Tapestry_East", E, ((2.84, 2.38), (1.57, 2.46), (1.64, .775), (2.90, .760)), k, giant, seed=2)
    c4 = lambda c: (*c, 1.0)
    F.corkboard("Corkboard", W, 1.635, 2.490, 1.165, 2.165, notes=[(a, b, c, d, c4(q)) for a, b, c, d, q in (
        (1.70, 1.81, 1.89, 2.10, (.22, .30, .36)), (1.92, 2.05, 1.77, 1.99, (.22, .26, .32)), (2.13, 2.34, 1.71, 2.01, (.56, .50, .54)), (1.69, 1.79, 1.50, 1.70, (.54, .48, .50)), (1.94, 2.19, 1.28, 1.64, (.12, .13, .22)), (2.22, 2.33, 1.44, 1.64, (.42, .36, .40)), (1.70, 1.82, 1.27, 1.46, (.36, .34, .38)), (2.08, 2.23, 1.20, 1.34, (.56, .50, .52)), (1.83, 1.93, 1.34, 1.46, (.20, .26, .34)))])
    b = M.Bulk("Hook_Rail"); y0, y1 = 1.33, 2.50; b.box((FACE_W + .013, (y0 + y1) / 2, 1.158), (.026, y1 - y0, .034), (0.50, 0.40, 0.42, 1.0), cut=.004)
    for y in (1.42, 1.535, 1.64, 1.795, 1.93, 2.06, 2.195, 2.33, 2.455): b.box((FACE_W + .007, y, 1.075), (.014, .020, .075), M.BRASS, cut=.003); b.tube([(FACE_W + .012, y, 1.050), (FACE_W + .036, y, 1.046), (FACE_W + .042, y, 1.066)], .006, M.BRASS, 6)
    for y, z, d in ((2.06, 1.04, .13), (2.195, 1.04, .33), (2.33, 1.04, .38)):       # beads and a pendant on the hooks
        w = .012 + .09 * d; b.tube([(FACE_W + .040, y - w * math.cos(math.pi * i / 14), z + .008 - d * math.sin(math.pi * i / 14) ** .8) for i in range(15)], .0085, (0.22, 0.17, 0.18, 1.0), 6); b.ball((FACE_W + .040, y, z - d - .012), .017, (0.22, 0.17, 0.18, 1.0), rings=5, segments=8)
    b.emit(); b = M.Bulk("Hook_Scarf"); cs = (0.17, 0.15, 0.22, 1.0)
    b.loft([[(FACE_W + .045 + d * math.sin(a) + .012 * math.sin(3 * a + z * 9), 1.80 + o + w * math.cos(a), z) for a in [2 * math.pi * i / 18 for i in range(18)]] for z, w, d, o in ((1.085, .020, .018, 0), (1.04, .040, .030, 0), (.92, .058, .036, .0), (.72, .078, .040, .005), (.50, .092, .042, .005), (.36, .105, .040, .0), (.27, .115, .030, -.01))], cs); b.emit()
    b = M.Bulk("Wall_Pictures_W"); PICS = {
        'W6': [(2.17, 2.295, 2.265, 2.42, (.30, .22, .29)), (2.52, 2.66, 2.29, 2.575, (.29, .23, .28)), (2.68, 2.85, 2.29, 2.55, (.31, .24, .31)), (2.66, 2.81, 2.01, 2.215, (.32, .28, .30)), (2.495, 2.61, 1.955, 2.13, (.35, .29, .35)), (2.65, 2.795, 1.70, 1.875, (.29, .24, .33)), (2.50, 2.60, 1.595, 1.785, (.30, .24, .32)), (2.63, 2.78, 1.34, 1.66, (.26, .24, .30)), (2.495, 2.595, 1.28, 1.55, (.27, .25, .33)), (2.635, 2.75, 1.045, 1.24, (.59, .53, .55)), (2.56, 2.73, .60, .98, (.45, .30, .30))],
        'W1': [(4.90, 5.19, 1.665, 2.195, (.29, .24, .31)), (4.865, 5.115, 1.185, 1.565, (.30, .25, .32)), (5.27, 5.40, 1.285, 1.49, (.53, .45, .54)), (4.94, 5.11, .695, .98, (.24, .21, .28))],
        'W5': [(.36, .905, 1.515, 2.29, (.19, .15, .20)), (1.00, 1.245, 1.28, 1.93, (.27, .23, .31)), (.41, .59, .96, 1.42, (.26, .22, .28)), (.60, .735, 1.10, 1.43, (.32, .29, .36)), (1.04, 1.23, .785, 1.225, (.32, .23, .28))],
        'E2': [(4.67, 5.00, 1.445, 2.28, (.27, .24, .32)), (4.41, 4.63, 1.73, 2.25, (.29, .22, .30)), (4.67, 4.98, 1.04, 1.43, (.32, .29, .37)), (2.90, 3.16, 1.835, 2.28, (.21, .19, .23)), (2.94, 3.11, 1.445, 1.75, (.37, .30, .35)), (2.915, 3.11, 1.09, 1.43, (.36, .34, .42))],
        'E3': [(1.38, 1.535, 1.53, 1.81, (.34, .30, .36)), (1.50, 1.61, 1.27, 1.48, (.34, .29, .35)), (.885, 1.00, 2.05, 2.30, (.25, .22, .26)), (.595, .875, 1.99, 2.30, (.27, .25, .30)), (.245, .55, 1.885, 2.17, (.24, .20, .28)), (.70, .82, 1.717, 1.955, (.26, .23, .27)), (.44, .663, 1.627, 1.84, (.33, .30, .37)), (.22, .36, 1.665, 1.873, (.24, .21, .26)), (.678, .826, 1.43, 1.677, (.26, .25, .31)), (.175, .617, 1.16, 1.612, (.38, .31, .36)), (.70, .89, 1.17, 1.42, (.42, .35, .41)), (.56, .69, 1.015, 1.155, (.37, .31, .36))],
        'S3': [(1.60, 1.955, 1.54, 1.97, (.19, .18, .24)), (1.35, 1.535, 1.32, 1.68, (.36, .30, .36)), (1.555, 1.715, 1.265, 1.535, (.28, .23, .26)), (1.80, 1.935, 1.24, 1.46, (.37, .32, .37)), (1.67, 1.79, 1.055, 1.262, (.24, .20, .21))],
        'N1': [(-2.11, -1.94, 1.53, 1.88, (.23, .19, .24)), (-2.01, -1.83, 1.16, 1.47, (.23, .20, .24)), (-1.93, -1.86, 1.55, 1.70, (.38, .32, .41)), (-1.435, -1.325, 1.53, 1.715, (.28, .24, .30)), (-1.445, -1.33, 1.20, 1.413, (.28, .26, .32)), (.655, .78, .56, .73, (.30, .25, .32)), (.81, .96, .61, .74, (.34, .30, .31)), (1.05, 1.22, 2.155, 2.33, (.21, .18, .24)), (1.045, 1.13, 1.93, 2.12, (.23, .21, .29)), (1.145, 1.24, 1.93, 2.12, (.33, .31, .38)), (1.27, 1.64, 1.955, 2.33, (.25, .18, .26)), (1.69, 2.02, 1.975, 2.365, (.24, .19, .24))]}
    for y, z, r, c in ((1.515, 2.112, .100, (.23, .19, .27, 1.0)), (1.505, 1.315, .086, (.32, .28, .37, 1.0))): F.disc(b, W, y, z, r, c)
    for key, wall in (('W', W), ('E', E), ('S', S), ('N', N)):
        if key != 'W': b = M.Bulk("Wall_Pictures_" + key)
        for n in PICS:
            if n[0] == key:
                for a0, a1, z0, z1, c in PICS[n]: F.card(b, wall, a0, a1, z0, z1, c4(c))
        b.emit()
    # the east wall: the round mirror over the dresser, her strip of cork with snapshots, the bead hooks under it
    y, z, r = 3.975, 1.495, .385; f = M.Bulk("Vanity_MirrorFrame"); m = 44; prof = [(0, 0), (0, .034), (.010, .046), (.030, .046), (.040, .030), (.040, 0)]; V = [(FACE_E - o, y + (r + q) * math.cos(a), z + (r + q) * 1.09 * math.sin(a)) for q, o in prof for a in [2 * math.pi * i / m for i in range(m)]]
    f.raw(V, [[q * m + i, q * m + (i + 1) % m, ((q + 1) % 6) * m + (i + 1) % m, ((q + 1) % 6) * m + i][::-1] for q in range(6) for i in range(m)], (0.44, 0.32, 0.30, 1.0), True); f.emit()
    g = M.Bulk("Vanity_Mirror"); g.prism((FACE_E - .010, y, z), [((r + .005) * math.cos(a), (r + .005) * 1.09 * math.sin(a)) for a in [2 * math.pi * i / m for i in range(m)]], .016, (0.52, 0.52, 0.60, 1.0), 'X'); g.emit()
    F.corkboard("Corkstrip", E, 3.20, 3.565, 1.013, 2.017, notes=[(a, b_, c, d, c4(q)) for a, b_, c, d, q in ((3.43, 3.53, 1.72, 1.94, (.30, .26, .30)), (3.33, 3.42, 1.76, 1.94, (.34, .30, .34)), (3.24, 3.32, 1.72, 1.92, (.30, .28, .34)), (3.43, 3.53, 1.42, 1.64, (.34, .30, .34)), (3.33, 3.42, 1.50, 1.70, (.40, .34, .38)), (3.24, 3.32, 1.46, 1.66, (.30, .26, .30)), (3.41, 3.53, 1.10, 1.32, (.36, .32, .36)), (3.26, 3.38, 1.14, 1.38, (.40, .36, .40)))], bar=.024, deep=.030)
    b = M.Bulk("Bead_Hooks"); b.box((FACE_E - .013, 3.005, 1.035), (.026, .215, .032), (0.46, 0.34, 0.28, 1.0), cut=.004)
    for q, d in ((3.075, .36), (3.02, .30), (2.955, .44)):
        w = .010 + .05 * d; b.tube([(FACE_E - .030, q - w * math.cos(math.pi * i / 12), 1.03 - d * math.sin(math.pi * i / 12) ** .8) for i in range(13)], .0075, (0.36, 0.26, 0.22, 1.0), 6)
    b.emit()
    # by the door: her black jacket and the canvas bag, on two wooden pegs
    b = M.Bulk("Pegs_Board")
    for x in (-.815, -1.150): b.box((x, FACE_S + .011, 1.775), (.085, .022, .085), (0.46, 0.34, 0.28, 1.0), cut=.004); b.tube([(x - .045, FACE_S + .02, 1.80), (x - .045, FACE_S + .06, 1.805), (x - .045, FACE_S + .07, 1.825)], .008, M.BRASS, 7)
    b.emit(); b = M.Bulk("Pegs_Jacket"); b.loft([[(x + w * math.cos(a), FACE_S + .062 + d * math.sin(a) + .010 * math.sin(4 * a + z * 7), z) for a in [2 * math.pi * i / 20 for i in range(20)]] for z, x, w, d in ((1.835, -.905, .022, .020), (1.79, -.905, .045, .040), (1.66, -.905, .085, .055), (1.45, -.895, .125, .058), (1.20, -.885, .160, .058), (.96, -.880, .185, .056), (.86, -.895, .170, .054), (.70, -.950, .100, .050), (.555, -.945, .070, .044))], (0.17, 0.16, 0.20, 1.0)); b.emit()
    b = M.Bulk("Pegs_Tote"); zt = 1.365; bag = (0.46, 0.38, 0.38, 1.0); b.soft((-1.265, FACE_S + .055, 1.120), (.285, .075, .490), bag, round=.16, segments=22, rings=12, roll=0, pitch=.03); b.box((-1.262, FACE_S + .0945, 1.10), (.215, .003, .36), (0.18, 0.16, 0.18, 1.0), pitch=.03)
    for e in (-1, 1): b.cloth(3, 10, lambda u, v, e=e: (-1.265 + e * .085 * (1 - v) + (.075 - .012 * e) * v + (u - .5) * .022, FACE_S + .060 + .012 * v, zt - .02 + v * .455), (0.34, 0.22, 0.18, 1.0), thick=.010, flip=True)
    b.emit()


def build_rug():
    # (pass 580) THE FLOOR IS A STATE:
    #   mb_base   the room on every other night and day: the rug over the boards, nothing to see
    #   mb_floor  ch4, both halves: the rug pulled back, the knife
    #   maya_bedroom_floor_open  ch4 from n16: the board out, the cavity, the envelope, the photograph
    F.rug("Rug__mb_base", -1.62, 1.66, .56, 3.42)
    F.rug("Rug__mb_floor", -1.62, 1.66, .56, 3.42, fold=2.86)


def build_win():
    c = (0.62, 0.57, 0.62, 1.0)
    make_window("Window_N", (0.0, FACE_N, 1.60), width=1.60, height=1.30, see_through=True, palette={"frame": c, "casing": c}); drop_parts("Window_N_Glint")
    make_box("Window_N_Glass", (0.0, ROOM_D + 0.03, 1.60), (1.60, 0.006, 1.30), (0.80, 0.88, 0.92, 0.10))
    b = M.Bulk("Window_N_Reveal")
    for s in (-1, 1):
        b.box((s * 0.79, ROOM_D + 0.01, 1.60), (0.024, 0.18, 1.30), c); b.box((0.0, ROOM_D + 0.01, 1.60 + s * 0.64), (1.60, 0.18, 0.024), c)
    for x, w in ((-.742, .120), (-.388, .066), (-.285, .030), (-.208, .034), (.408, .092)): b.box((x, FACE_N - .038, 1.60), (w, .062, 1.28), c)            # stiles and uprights as heavy as painted, the thin one beside the west one
    b.box((0.0, FACE_N - .038, 1.020), (1.60, .062, .070), c)
    b.box((0.0, FACE_N - .020, 2.372), (2.02, .044, .050), c, cut=.004); b.emit()
    # wooden blinds, drawn up under the head: a stack of slats and three hanging a little open, the pull cord at the east end
    b = M.Bulk("Window_N_Blinds"); y = FACE_N - .112; w = (0.60, 0.55, 0.58, 1.0); b.box((0.010, y, 2.262), (1.68, .055, .045), w, cut=.004)
    b.box((0.010, y + .006, 2.152), (1.65, .036, .180), M.tint(w, .85))
    for k in range(6): b.box((0.010, y - .004, 2.226 - k * .025), (1.66, .050, .014), w, cut=.004)
    b.box((0.010, y, 2.066), (1.66, .050, .026), w, cut=.004); b.tube([(.745, y - .03, 2.24), (.750, y - .032, 1.5), (.742, y - .03, 1.05)], .0062, w, 6); b.lathe((.742, y - .03, .985), [(0, 0), (.011, .006), (.012, .035), (.005, .070), (0, .070)], M.BRASS, 10); b.emit()
    # on the sill: two pots and a snapshot at its west end, a creeper that hangs down past the bed; little bottles at the east end
    z = FACE_N * 0 + .902; b = M.Bulk("Sill_Things"); F.pot(b, -.785, 5.415, z, .062, .098, (0.20, 0.38, 0.42, 1.0)); F.lump(b, (-.785, 5.415, z + .205), (.105, .060, .125), M.LEAF2, 3, .26); F.pot(b, -.600, 5.420, z, .050, .110, (0.50, 0.32, 0.28, 1.0)); F.lump(b, (-.600, 5.420, z + .230), (.085, .055, .130), M.tint(M.LEAF2, 1.1), 4, .28)
    M.framed(b, (-.462, 5.435, z + .082), .105, .160, '-Y', bar=.014, deep=.022, mat=0, col=(0.36, 0.24, 0.20, 1.0), pic=[(0, 0, 1, 1, (0.34, 0.28, 0.32, 1.0), 0)])
    for x, r, h in ((.565, .020, .055), (.605, .014, .085), (.665, .018, .060)): b.lathe((x, 5.42, z), [(0, 0), (r, 0), (r, h * .6), (r * .4, h * .75), (r * .4, h), (0, h)], (0.30, 0.42, 0.50, 1.0), 12)
    b.emit(); b = M.Bulk("Sill_Creeper"); F.ivy(b, [(-1.000, 5.405, 1.120, .130, .075, .150), (-1.065, 5.400, .930, .120, .070, .150), (-1.075, 5.395, .740, .085, .060, .150), (-1.060, 5.400, .560, .060, .045, .120)], seed=31, away=(0, -1)); b.emit()


def build_ceiling_infra():
    # "The fan is on" (ch23) is the box fan's; on the ceiling her drum lampshade, as in the first set
    make_cyl("Ceiling_Dome", (0.0, 2.5, CEIL - 0.080), 0.16, 0.16, (0.62, 0.54, 0.54, 1.0), segments=28)
    make_smoke_detector("Smoke", (0.93, 2.83, CEIL)); make_hvac_vent("HVAC", (-1.255, 5.175, CEIL), width=0.86, depth=0.44, palette={"frame": (0.56, 0.50, 0.54, 1.0), "slat": (0.24, 0.21, 0.24, 1.0)})
    # the globe lights, each where the paintings light one: over the window, round the east wall, over the door
    z = 2.44; y = FACE_N - .045
    n = [(-1.43, 2.390), (-.965, 2.431), (-.568, 2.424), (-.354, 2.399), (-.187, 2.439), (.212, 2.422), (.415, 2.396), (.604, 2.433), (1.008, 2.430), (1.381, 2.436), (1.80, 2.45)]
    k = F.globes("FairyN", [(x, y, q) for x, q in n], [(-1.55, y + .02, 2.45)] + [(x + e, y + .015, q + .040 + (.012 if e else 0)) for x, q in n for e in (0, .09)] + [(2.20, y + .015, 2.50)])
    e = [(5.30, 2.52), (5.00, 2.51), (4.725, 2.52), (4.269, 2.52), (3.965, 2.53), (3.712, 2.53), (3.511, 2.53), (3.286, 2.525), (3.072, 2.53), (2.864, 2.525), (2.626, 2.52), (2.372, 2.512), (2.098, 2.52), (1.875, 2.513), (1.628, 2.515), (1.407, 2.501), (1.147, 2.515), (.915, 2.505), (.698, 2.488), (.432, 2.486), (.211, 2.476)]; x = FACE_E - .045
    k = F.globes("FairyE", [(x, a, c) for a, c in e], [(x + .015, a + d, c + .040 + (.012 if d else 0)) for a, c in e for d in (0, -.07)], first=k)
    q = [(1.996, 2.472), (1.701, 2.489), (1.339, 2.479), (.996, 2.483), (.698, 2.483), (.383, 2.494), (.073, 2.503), (-.203, 2.512), (-.510, 2.517), (-.814, 2.520), (-1.088, 2.519), (-1.314, 2.522), (-1.515, 2.525), (-1.783, 2.528)]; y = FACE_S + .045
    F.globes("FairyS", [(a, y, c) for a, c in q], [(a + d, y - .015, c + .040 + (.012 if d else 0)) for a, c in q for d in (0, -.08)], first=k)


def build_dressing():
    """The nightstand, the dresser, the bookcases, the crate and the fans, the hamper, the hanging plants."""
    F.nightstand("Nightstand", 0.765, 1.145, 4.95, 5.31, .555); b = M.Bulk("Clock"); b.box((.955, 5.045, .612), (.190, .085, .095), M.DARK, cut=.010); b.box((.955, 5.001, .612), (.150, .004, .060), (0.24, 0.20, 0.22, 1.0)); b.box((.985, 5.000, .5605), (.24, .06, .008), (0.40, 0.32, 0.34, 1.0), cut=.002); b.lathe((1.100, 5.055, .555), [(0, 0), (.028, 0), (.032, .06), (.028, .06), (.026, .01), (0, .01)], (0.46, 0.38, 0.40, 1.0), 14); b.emit()
    make_chamfer_box("Phone", (.905, 5.165, .5615), (.078, .155, .011), (0.12, 0.12, 0.14, 1.0), chamfer=.003)        # "with her phone on the nightstand" (ch14)
    F.dresser("Vanity", FACE_E, 3.880, 4.830); F.dresser_things(FACE_E - .25, 4.365, .84); F.wooden_hand(2.205, 4.470, .84)
    F.bookcase_n("Bookshelf", 1.062, 1.970, FACE_N, 5.22, 1.82, (.322, .722, 1.075, 1.448))
    F.bookcase_sw("Corner_Bookcase", -2.115, -1.555, FACE_S, .42, 2.08); F.hamper("Hamper", -2.032, .830)
    F.milk_crate("Crate", -2.235, -1.775, 4.825, 5.430, .475); F.fan_shell("Fan_Shell", -1.275, 4.440, .16); F.box_fan("Box_Fan", -2.215, 3.075, .49, .575, .115)
    F.hanging_pot("Plant", -1.525, 5.370, 2.245, [(-1.530, 5.365, 2.295, .285, .105, .130), (-1.535, 5.385, 2.090, .250, .095, .150), (-1.540, 5.400, 1.870, .200, .080, .160), (-1.540, 5.415, 1.640, .150, .070, .160), (-1.535, 5.425, 1.410, .115, .055, .150), (-1.540, 5.435, 1.190, .085, .045, .150), (-1.545, 5.445, .960, .055, .035, .150)], seed=41, away=(0, -1))
    F.hanging_pot("Plant_SE", 2.175, 1.195, 1.870, [(2.175, 1.215, 1.905, .215, .095, .115), (2.200, 1.215, 1.700, .195, .080, .150), (2.215, 1.210, 1.480, .175, .068, .160), (2.225, 1.210, 1.270, .125, .058, .150), (2.235, 1.200, 1.080, .070, .045, .130)], r=.092, h=.185, seed=43, away=(-1, 0))


def build_hero_props():
    """THE LOOSE THIRD FLOORBOARD, counted in from the N window, under the pulled-back rug, with the shallow cavity and the
    sealed manila envelope (the whole of vol6_ch4_maya_floor); the school supplies of ch23."""
    pine = PINE; pine_dk = (0.50, 0.35, 0.23, 1.0)
    # The loose board, lifted a crack at one end
    # (pass 580) …and SEATED, before she lifts it: "The third board looks no
    # different from the others" — a plank like its neighbours, a hair proud
    make_box("Floorboard_Third__maya_bedroom_floor", (0.0, 3.30, 0.0052), (0.90, 0.128, 0.0015), pine)
    make_box("Loose_Board__maya_bedroom_floor_open", (-0.28, 3.125, 0.020), (0.90, 0.13, 0.018), pine_dk)   # set aside beside its hole, on the room's side (the painted bed's boxes stand behind it)
    # The cavity + the envelope
    # (2026-09-24: the cavity and the envelope were INSIDE the floor slab,
    # under the plank field — never visible. The dark of the gap and the
    # envelope now lie on the planks, under the lifted board.)
    make_box("Cavity_Void__maya_bedroom_floor_open", (0.0, 3.30, 0.004), (0.42, 0.125, 0.001), (0.10, 0.08, 0.06, 1.0))
    make_box("Manila_Envelope__maya_bedroom_floor_open", (0.0, 3.30, 0.0075), (0.26, 0.11, 0.006), (0.92, 0.86, 0.66, 1.0))   # paler than the pine (2026-11-04: it vanished into the planks)
    # the kitchen knife her grandmother produced without comment, on the
    # boards beside where she kneels (n14) — a plain paring knife
    make_rot_box("Kitchen_Knife_Blade__mb_floor", (0.52, 3.12, 0.0075), (0.115, 0.020, 0.002), (0.78, 0.80, 0.82, 1.0), yaw=0.5)
    make_rot_box("Kitchen_Knife_Handle__mb_floor", (0.436, 3.074, 0.011), (0.085, 0.022, 0.014), (0.20, 0.16, 0.13, 1.0), yaw=0.5)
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
    dz0 = DESK_TOP
    make_chamfer_box("Supplies_Binder" + SUP, (1.46, 1.39, dz0 + 0.020), (0.27, 0.31, 0.040), (0.28, 0.34, 0.46, 1.0), chamfer=0.006)
    make_box("Supplies_Binder_Spine" + SUP, (1.329, 1.39, dz0 + 0.020), (0.008, 0.31, 0.042), (0.20, 0.25, 0.35, 1.0))
    make_box("Supplies_Binder_Label" + SUP, (1.47, 1.46, dz0 + 0.0405), (0.14, 0.05, 0.001), (0.94, 0.92, 0.86, 1.0))
    make_box("Supplies_Pens_Card" + SUP, (1.665, 1.31, dz0 + 0.003), (0.070, 0.165, 0.006), (0.94, 0.93, 0.90, 1.0))
    for pi_, pc in enumerate(((0.16, 0.22, 0.52, 1.0), (0.16, 0.22, 0.52, 1.0), (0.10, 0.10, 0.12, 1.0), (0.10, 0.10, 0.12, 1.0))):
        make_box(f"Supplies_Pen_{pi_}" + SUP, (1.644 + pi_ * 0.014, 1.31, dz0 + 0.0105), (0.009, 0.140, 0.009), pc)
    make_chamfer_box("Supplies_Index_Cards" + SUP, (1.773, 1.30, dz0 + 0.015), (0.080, 0.127, 0.030), (0.95, 0.94, 0.90, 1.0), chamfer=0.003)
    make_box("Supplies_Index_Cards_Band" + SUP, (1.773, 1.30, dz0 + 0.0155), (0.082, 0.006, 0.031), (0.70, 0.56, 0.36, 1.0))
    make_box("Supplies_New_Notebook" + SUP, (1.895, 1.325, dz0 + 0.007), (0.135, 0.185, 0.014), (0.22, 0.44, 0.38, 1.0))
    for k in range(8):
        make_box(f"Supplies_New_Notebook_Coil_{k}" + SUP, (1.826, 1.325 - 0.077 + k * 0.022, dz0 + 0.008), (0.008, 0.006, 0.018), (0.62, 0.64, 0.66, 1.0))
    from _props.objects import make_open_box
    make_open_box("Supplies_Box" + SUP, 1.08, 1.50, 0.0, w=0.26, d=0.20, h=0.14, fill=0.12)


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


def build_door():
    """HER DOOR, shut, as in the paintings: a leaf of upright boards painted a worn grey, a brass knob, three paper notes on her side of
    it; casing on both faces, the hall behind it for ch2."""
    b = M.Bulk("Bedroom_Entry_Trim"); c = (0.54, 0.49, 0.52, 1.0); x0, x1 = DOOR_X - DOOR_W / 2, DOOR_X + DOOR_W / 2
    for s, x in ((-1, x0), (1, x1)): b.box((x + s * .035, FACE_S + .014, DOOR_H / 2 + .02), (.078, .028, DOOR_H + .04), c, cut=.004); b.box((x - s * .008, 0.0, DOOR_H / 2), (.018, .200, DOOR_H), c)
    b.box((DOOR_X, FACE_S + .015, DOOR_H + .072), (DOOR_W + .16, .030, .086), c, cut=.004); b.box((DOOR_X, FACE_S + .019, DOOR_H + .118), (DOOR_W + .20, .042, .022), c, cut=.004); b.box((DOOR_X, 0.0, DOOR_H + .006), (DOOR_W, .200, .018), c)
    M.casing(b, 'X', -0.10, -1, x0, x1, DOOR_H, (0.46, 0.38, 0.30, 1.0)); b.box((DOOR_X, 0.0, .004), (DOOR_W, .21, .020), (0.40, 0.28, 0.20, 1.0), cut=.004); b.emit()
    b = M.Bulk("Bedroom_Door"); d = (0.56, 0.51, 0.52, 1.0); n = 7; w = (DOOR_W - .02) / n
    for k in range(n): b.box((x0 + .010 + w * (k + .5), .060, DOOR_H / 2 + .008), (w - .003, .040, DOOR_H - .020), M.tint(d, (1.0, .97, 1.02)[k % 3]), cut=.003)
    b.box((DOOR_X, .058, DOOR_H / 2 + .008), (DOOR_W - .03, .034, DOOR_H - .03), M.tint(d, .8)); b.emit()
    b = M.Bulk("Bedroom_Door_Knob"); M.knob(b, .345, .080, .992, 0, 1); M.knob(b, .345, .040, .992, 0, -1); b.emit()
    for k, (x, z, c, y) in enumerate(((.195, 1.503, (0.62, 0.34, 0.44, 1.0), .02), (.052, 1.365, (0.34, 0.56, 0.56, 1.0), -.02), (-.175, 1.465, (0.68, 0.54, 0.32, 1.0), .03))): b = M.Bulk("Sticker_%d" % k); b.box((x, .084, z), (.088, .010, .088), c, pitch=y); b.emit()


def build_electrics():
    """the switch by the door, the outlets, the cords (Draft 4's D3)"""
    from _props.detail import make_light_switch, make_wall_outlet
    make_light_switch("Switch_Door", (1.155, 0.0), axis='X', face_sign=1, z=1.21, aged=True)
    make_wall_outlet("Outlet_S_1", (1.790, 0.0), axis='X', face_sign=1, z=0.31, aged=True); make_wall_outlet("Outlet_W_1", (-ROOM_W / 2.0, 4.150), axis='Y', face_sign=1, z=0.36, aged=True); make_wall_outlet("Outlet_N_1", (-1.600, ROOM_D), axis='X', face_sign=-1, z=0.62, aged=True)
    b = M.Bulk("Cords"); k = (0.16, 0.15, 0.18, 1.0)
    b.tube([(-2.14, 3.52, .06), (-2.24, 3.72, .010), (-2.22, 4.02, .010), (-2.26, 4.12, .012), (-2.285, 4.15, .32)], .0065, k, 6); b.tube([(-1.84, 5.38, .53), (-1.76, 5.47, .20), (-1.68, 5.485, .30), (-1.60, 5.485, .58)], .0065, k, 6)
    b.tube([(1.79, .12, .30), (1.80, .14, .20), (1.90, .16, .012), (2.18, .30, .012), (2.24, .90, .012), (2.28, 1.30, .30), (2.286, 1.45, .74)], .0065, k, 6); b.emit()


def build_outside():
    """past the north window: the back yard a storey down, the board fence, the neighbours' backs, trees, roofs, the woods"""
    w = DO.make_window_world("View_Back", "N", ROOM_D, 0.0, "back", ground_z=GROUND, seed=8, win=(1.60, 1.30, 1.60), eave_z=CEIL + 0.10, skip=("trees", "patio"))
    M.old_yard("View_Back", w["P"], DO)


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
    gdoor = (0.70, 1.025, 0.85, 2.05); GEO.AUTO_CHAMFER = False
    make_wall_with_openings("Linda_Wall_N", (0.0, HY0 - 0.10, 0), length=ROOM_W + 0.2, height=CEIL, axis='X',
                            palette=pal, baseboard_face_sign=-1, openings=[gdoor])
    win = (-3.40, 1.50, 1.00, 1.10)
    make_wall_with_openings("Linda_Wall_W", (-ROOM_W / 2.0, (GY0 + GY1) / 2.0, 0), length=GY1 - GY0, height=CEIL, axis='Y',
                            palette=pal, baseboard_face_sign=+1, openings=[win])
    make_wall("Linda_Wall_E", (ROOM_W / 2.0, (GY0 + GY1) / 2.0, 0), length=GY1 - GY0, height=CEIL, axis='Y', palette=pal, baseboard_face_sign=-1)
    make_wall("Linda_Wall_S", (0.0, GY0 - 0.10, 0), length=ROOM_W + 0.2, height=CEIL, axis='X', palette=pal, baseboard_face_sign=+1)
    GEO.AUTO_CHAMFER = True
    # her door, standing open into her room (she is on the porch / awake)
    hx_, hy_ = gdoor[0] - gdoor[2] / 2.0 + 0.01, GY1 - 0.02
    a = math.radians(-72.0)
    b = M.Bulk("Linda_Doorleaf"); M.panel_leaf(b, (hx_ + .012, hy_), a, .815, 2.01, (0.86, 0.84, 0.78, 1.0)); q = (hx_ + .012 + .755 * math.cos(a), hy_ + .755 * math.sin(a))
    for e in (-1, 1): M.knob(b, q[0] - math.sin(a) * .018 * e, q[1] + math.cos(a) * .018 * e, .98, -math.sin(a) * e, math.cos(a) * e)
    b.emit()
    # ── the hall: boards, runner, light, his photographs, the table, the post, a basket of towels, the bathroom door ──
    M.planks("Hall_Boards", XW_, 1.35, HY0, HY1, -0.70, seed=9, pine=(0.62, 0.47, 0.32, 1.0))
    b = M.Bulk("Hall_Runner"); x0, x1, ym = -2.0, 1.15, (HY0 + HY1) / 2.0
    b.cloth(48, 16, lambda u, v: (x0 + u * (x1 - x0), ym + (v - .5) * .62 + .012 * math.sin(u * 7), .0155 + .0035 * math.sin(u * 60) * math.sin(v * 9)), (0.46, 0.22, 0.20, 1.0), thick=.011, under=False, cfn=lambda u, v: (0.78, 0.66, 0.46, 1.0) if .06 < v < .12 or .88 < v < .94 else ((0.26, 0.30, 0.38, 1.0) if .12 < v < .20 or .80 < v < .88 else ((0.72, 0.58, 0.40, 1.0) if abs(((u * 12) % 1) - .5) + abs(v - .5) * 1.2 < .20 else (0.50, 0.24, 0.22, 1.0)))); b.emit()
    b = M.Bulk("Hall_Light"); b.lathe((-0.4, ym, CEIL - 0.115), [(0, 0), (.07, .010), (.125, .045), (.145, .085), (0, .085)], (0.96, 0.92, 0.80, 1.0), 20); b.lathe((-0.4, ym, CEIL - 0.035), [(0, 0), (.160, 0), (.165, .035), (0, .035)], M.BRASS, 20); b.lathe((-0.4, ym, CEIL - 0.135), [(0, 0), (.012, .004), (.010, .022), (0, .024)], M.BRASS, 8); b.emit()
    for k, x in enumerate((-1.95, -1.35, -0.75, -0.13)):         # (three of them take a hero picture, .26 x .30, 3.2 cm off the wall: the frames keep that)
        b, q = M.Bulk(f"Hall_Photo_{k}_Frame"), M.Bulk(f"Hall_Photo_{k}_Print"); w, h = ((.35, .39), (.35, .39), (.35, .39), (.46, .36))[k]
        M.framed(b, (x, HY0, (1.55, 1.61, 1.55, 1.58)[k]), w, h, '+Y', pic=M.PHOTOS[(3, 1, 2, 0)[k]], bar=.030, deep=.030, mat=.026, into=q); b.emit(); q.emit()
    M.hall_table("Hall_Table", -1.10, HY0); M.laundry_basket("Laundry_Basket", -0.14, HY0 + 0.24)
    c = pal["baseboard"]; b = M.Bulk("Hall_Trim"); M.skirting(b, 'X', HY0, 1, XW_, gdoor[0] - gdoor[2] / 2 - .08, c); M.skirting(b, 'X', HY1, -1, XW_, -0.55, c); M.skirting(b, 'X', HY1, -1, 0.55, 1.35, c)
    M.casing(b, 'Y', XW_, 1, -1.10, -0.34, 2.04, c); M.casing(b, 'X', HY0, 1, gdoor[0] - gdoor[2] / 2, gdoor[0] + gdoor[2] / 2, gdoor[3], c); M.casing(b, 'X', GY1, -1, gdoor[0] - gdoor[2] / 2, gdoor[0] + gdoor[2] / 2, gdoor[3], c)
    for sg in (-1, 1): b.box((gdoor[0] + sg * (gdoor[2] / 2 - .010), HY0 - .10, gdoor[3] / 2), (.020, .206, gdoor[3]), c)
    for a0, a1 in ((XW_, gdoor[0] - gdoor[2] / 2 - .08), (gdoor[0] + gdoor[2] / 2 + .08, 1.35)):          # a chair rail round the hall
        b.box(((a0 + a1) / 2, HY0 + .011, .94), (a1 - a0, .022, .062), c, cut=.006); b.box(((a0 + a1) / 2, HY0 + .017, .975), (a1 - a0, .034, .016), c, cut=.004)
    b.box((XW_ + .011, HY0 + .10, .94), (.022, .12, .062), c, cut=.004); b.box((gdoor[0], HY0 - .10, gdoor[3] - .010), (gdoor[2], .206, .020), c); b.box((gdoor[0], HY0 - .10, .004), (gdoor[2], .21, .018), wood); b.emit()
    b = M.Bulk("Bathroom_Doorleaf"); M.panel_leaf(b, (XW_ + .022, -1.095), math.pi / 2, .750, 2.01, (0.84, 0.82, 0.76, 1.0)); M.knob(b, XW_ + .042, -.41, .98, 1, 0); b.emit()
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
    M.dresser("Linda_Dresser", XE_, dy_, w=1.10, d=.46, h=.96, wood=wood, out=(0.0, .018, 0.0))
    M.planks("Linda_Boards", XW_, XE_, GY0, GY1, -3.5, seed=12, pine=(0.60, 0.47, 0.34, 1.0))
    b = M.Bulk("Linda_Wall_Things"); M.framed(b, (1.34, GY0, 1.58), .62, .48, '+Y', pic=M.PHOTOS[0]); M.framed(b, (XE_, dy_, 1.72), .56, .70, '-X', bar=.045, deep=.035, mat=0, col=(0.52, 0.40, 0.26, 1.0), pic=[(0, 0, 1, 1, (0.80, 0.86, 0.90, 1.0), 0)]); M.framed(b, (XE_, -4.55, 1.62), .36, .44, '-X', pic=M.PHOTOS[1])
    b.soft((1.42, GY0 + .30, .23), (1.02, .46, .46), (0.50, 0.38, 0.28, 1.0), round=.10); b.box((1.42, GY0 + .30, .47), (1.06, .50, .04), (0.44, 0.33, 0.24, 1.0), cut=.008); b.soft((1.30, GY0 + .30, .545), (.52, .38, .11), (0.74, 0.66, 0.72, 1.0), round=.30, wrinkle=.05); b.soft((1.30, GY0 + .30, .640), (.48, .36, .08), (0.62, 0.72, 0.70, 1.0), round=.30, wrinkle=.05); b.emit()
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
    build_desk()
    build_walls()
    build_rug()
    build_win()
    build_ceiling_infra()
    build_dressing()
    build_hero_props()
    build_hero_props_2026_09()
    build_door()
    build_electrics()
    build_outside()
    build_upstairs_2026_10()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/maya_bedroom.glb"))
    print(f"\n[build_maya_bedroom] exporting to {out}")
    export_glb(out)

if __name__ == "__main__":
    main()
