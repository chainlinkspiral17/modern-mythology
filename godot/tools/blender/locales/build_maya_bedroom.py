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

DRAFT 8 targets: a real hollow under the third board (it is still a dark
sheet on the planks); her bed slept in for ch14, ch21 and ch23; Linda's
room to the same depth; a figure's sitting dent that follows her pose.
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
from _props import deep_maya as M, deep_in as DI, deep_out as DO

ROOM_W = 4.8; ROOM_D = 5.6; CEIL = 2.6
FACE_W, FACE_E, FACE_N, FACE_S = -ROOM_W / 2.0 + 0.10, ROOM_W / 2.0 - 0.10, ROOM_D - 0.10, 0.10     # the walls' room faces
GROUND = -2.95                           # the yard: this room is upstairs
# Lavender walls, teal accent: cool, distinct from the boys' tan rooms.
PAL_WALL = {"wall": (0.74, 0.68, 0.86, 1.0), "baseboard": (0.50, 0.44, 0.62, 1.0)}
TRIM = (0.86, 0.83, 0.88, 1.0)
COL_WOOD = (0.56, 0.42, 0.52, 1.0)
COL_ACCENT = (0.36, 0.72, 0.70, 1.0)     # teal
PINE = (0.78, 0.62, 0.38, 1.0)           # worn honey pine
CLOSET = (2.12, 3.62)                    # the closet's opening in the east wall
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
    make_box("Floor_Slab", (0.0, ROOM_D / 2.0 + 0.05, -0.05), (ROOM_W + 0.2, ROOM_D + 0.1, 0.10), (0.30, 0.22, 0.15, 1.0))
    M.planks("Plank_Field", FACE_W, FACE_E, FACE_S, FACE_N, THIRD, pine=PINE)
    make_wall("Wall_W", (-ROOM_W / 2.0, ROOM_D / 2.0, 0), length=ROOM_D + 0.4, height=CEIL, axis='Y', palette=PAL_WALL, baseboard_face_sign=+1)
    make_wall_with_openings("Wall_E", (ROOM_W / 2.0, ROOM_D / 2.0, 0), length=ROOM_D + 0.4, height=CEIL, axis='Y', palette=PAL_WALL, baseboard_face_sign=-1,
                            openings=[((CLOSET[0] + CLOSET[1]) / 2.0, 1.025, CLOSET[1] - CLOSET[0], 2.05)])
    make_wall_with_openings("Wall_N", (0.0, ROOM_D, 0), length=ROOM_W + 0.4, height=CEIL, axis='X',
              palette=PAL_WALL, baseboard_face_sign=-1, openings=[(0.0, 1.60, 1.60, 1.30)])
    make_wall_with_openings("Wall_S", (0.0, 0.0, 0), length=ROOM_W + 0.4, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1, openings=[(0.0, 1.02, 0.94, 2.04)])
    make_ceiling("Ceil", (0.0, ROOM_D/2.0, CEIL), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4,
                 with_grid=False, with_stains=False,
                 palette={"tile": (0.96, 0.93, 0.74, 1.0)})  # the pale yellow ceiling
    for nm, ax, length, wx, wy in [
            ("Crown_W", 'Y', ROOM_D, -ROOM_W/2.0+0.10, ROOM_D/2.0),
            ("Crown_E", 'Y', ROOM_D, +ROOM_W/2.0-0.10, ROOM_D/2.0),
            ("Crown_N", 'X', ROOM_W, 0.0, ROOM_D-0.10),
            ("Crown_S", 'X', ROOM_W, 0.0, +0.10)]:
        make_crown_molding(nm, wall_x=wx, wall_y=wy, length=length, axis=ax, ceil_z=CEIL, palette={"wood": COL_WOOD})
    GEO.AUTO_CHAMFER = True
    b = M.Bulk("Skirting_Boards"); c = PAL_WALL["baseboard"]
    M.skirting(b, 'Y', FACE_W, 1, FACE_S, FACE_N, c); M.skirting(b, 'X', FACE_N, -1, FACE_W, FACE_E, c)
    M.skirting(b, 'Y', FACE_E, -1, FACE_S, CLOSET[0] - 0.08, c); M.skirting(b, 'Y', FACE_E, -1, CLOSET[1] + 0.08, FACE_N, c)
    M.skirting(b, 'X', FACE_S, 1, FACE_W, -0.55, c); M.skirting(b, 'X', FACE_S, 1, 0.55, FACE_E, c); b.emit()


def build_bed():
    # bed under the N window since 2026-07-15; its foot stays clear of the third board
    B = M.bed("Bed", x=0.0, foot=3.40, head=5.262, half=0.55)
    M.bed_pillows("Bed", B, x=0.0, head=5.262)
    b = M.Bulk("Bed_Top_Things"); z = 0.592                    # what a morning's writing leaves on the spread
    b.soft((0.40, 4.33, z + .016), (.21, .085, .055), M.BLUSH, yaw=.5, round=.45); b.tube([(0.305, 4.305, z + .030), (0.40, 4.350, z + .045), (0.485, 4.385, z + .030)], .0045, M.STEEL, 5); M.papers(b, 0.30, 4.16, z + .006, n=5, w=.127, l=.076, seed=5, yaw=.5); b.emit()
    # under it: two flat boxes and a pair of slippers kicked in (the frame is open underneath)
    u = M.Bulk("Under_Bed")
    for y, x, c in ((4.72, -0.20, (0.80, 0.84, 0.86, 1.0)), (4.16, 0.14, (0.76, 0.62, 0.44, 1.0))):
        u.box((x, y, 0.070), (0.62, 0.42, 0.125), c, cut=.010); u.box((x, y, 0.140), (0.65, 0.45, 0.022), M.tint(c, 1.1), cut=.006)
    u.emit()


def build_desk():
    dx, dy = FACE_E - 0.50, 1.5          # its end against the E wall; the sitter faces north
    M.desk("Desk", dx, dy, wood=COL_WOOD); M.desk_lamp(1.46, 1.69, 0.76)
    # THE THINKPAD: "The message from F.T. sits at the top of the chat window" (pass 458)
    from _props.objects import make_laptop
    make_laptop("Laptop", dx + 0.16, dy + 0.06, 0.76, screen="chat")
    b = M.Bulk("Desk_Book_Pile"); M.pile_of_books(b, 1.655, 1.665, 0.760, 4, 71, w=.215, d=.150); b.emit()
    M.open_notebook("Spiral_Notebook", 1.685, 1.335, 0.760)         # "her rapid, cramped hand"
    b = M.Bulk("Desk_Things"); M.mug(b, 2.215, 1.725, 0.760, COL_ACCENT, pens=7, seed=3); M.mug(b, 2.215, 1.605, 0.760, M.BLUSH, yaw=2.6)
    M.papers(b, 2.170, 1.365, 0.760, n=6, w=.185, l=.250, seed=8); b.box((1.375, 1.285, 0.768), (.076, .076, .016), (0.96, 0.88, 0.46, 1.0), yaw=.3, cut=.002); b.emit()
    L = M.chair("Desk_Chair", 1.60, 0.80, 0.30); M.cardigan_on_chair("Desk_Chair_Cardigan", L)
    M.wall_shelf("Desk_Shelf", FACE_E, 0.98, 1.92, 1.44)
    # her lists, stuck up over the desk
    b = M.Bulk("Desk_Lists"); R = __import__("random").Random(9)
    for k, (y, z, w, h) in enumerate(((1.30, 1.12, .125, .076), (1.455, 1.135, .076, .125), (1.60, 1.11, .125, .076), (1.31, 1.225, .076, .076), (1.62, 1.215, .10, .10), (1.76, 1.15, .125, .076))):
        a = R.uniform(-.10, .10); c = (M.PAPER, (0.96, 0.88, 0.46, 1.0), (0.80, 0.90, 0.92, 1.0))[k % 3]
        b.cloth(8, 10, lambda u, v, y=y, z=z, w=w, h=h, a=a: (FACE_E - .004 - .016 * (1 - v) ** 2, y + (u - .5) * w * math.cos(a) - (v - .5) * h * math.sin(a), z + (u - .5) * w * math.sin(a) + (v - .5) * h * math.cos(a)), c, thick=.003, flip=True,
                cfn=lambda u, v, c=c, k=k: M.INK if int(v * 10) % 2 and .12 < u < (.86 if int(v * 5 + k) % 3 else .5) and .1 < v < .9 else c)
    b.emit()
    # the paper basket at the desk's end
    b = M.Bulk("Waste_Basket"); x, y = 1.135, 1.86
    b.lathe((x, y, 0.0), [(0, 0), (.100, 0), (.130, .26), (.136, .265), (.136, .282), (.124, .282), (.096, .012), (0, .012)], (0.36, 0.40, 0.48, 1.0), 22)
    for k in range(5):
        b.tube([(x + (.104 + .026 * (z / .27)) * math.cos(a), y + (.104 + .026 * (z / .27)) * math.sin(a), z) for z in (.05 + .045 * k,) for a in [2 * math.pi * i / 22 for i in range(23)]], .0055, (0.30, 0.34, 0.42, 1.0), 5)
    for k, (u, v, z) in enumerate(((-.04, .03, .20), (.045, .02, .21), (.0, -.05, .20), (.01, .02, .27))):
        b.ball((x + u, y + v, z), .046, M.PAPER, noise=.22, seed=k + 3, rings=6, segments=8, smooth=False)
    b.ball((x - .22, y - .10, .036), .036, M.PAPER, noise=.24, seed=11, rings=6, segments=8, smooth=False); b.emit()


def build_walls():
    # HER west wall: the mandala in her lavender and teal hangs from its rod by loops; the corkboard; between them her pegs
    M.tapestry("Tapestry", FACE_W, 2.10, 1.62, 1.50, 1.10)
    M.wall_hooks("Pegs", FACE_W, 3.42, 1.73, 0.92)
    M.corkboard("Cork_Board", FACE_W, ROOM_D - 1.0, 1.55)
    M.round_mirror("Vanity_Mirror", FACE_E, ROOM_D - 1.2, 1.36)
    # her grandfather's black-and-white prints: "the framed prints her grandfather had left around this house" (ch4)
    b = M.Bulk("Grandfather_Prints"); M.framed(b, (-1.70, FACE_N, 1.83), .56, .44, '-Y', pic=M.PHOTOS[0]); M.framed(b, (-1.52, FACE_N, 1.36), .34, .42, '-Y', pic=M.PHOTOS[1]); M.framed(b, (FACE_E, 1.36, 2.00), .72, .50, '-X', pic=M.PHOTOS[3]); M.framed(b, (FACE_E, 0.52, 2.06), .34, .34, '-X', pic=M.PHOTOS[1], tilt=-.02); b.emit()
    # south wall: two comic-shop prints without a word on them, and a small one
    b = M.Bulk("Posters"); M.framed(b, (1.78, FACE_S, 1.76), .62, .86, '+Y', bar=.026, mat=.0, pic=M.SPACE, col=(0.24, 0.22, 0.28, 1.0)); M.framed(b, (-1.42, FACE_S, 1.66), .56, .82, '+Y', bar=.026, mat=.0, pic=M.HERO, col=(0.24, 0.22, 0.28, 1.0)); M.framed(b, (0.90, FACE_S, 1.72), .30, .38, '+Y', pic=M.PHOTOS[2], tilt=.03); M.calendar(b, (0.93, FACE_S, 1.10), '+Y')
    for z, k in ((1.36, 0), (1.76, 1)):              # two record sleeves in frames by the hamper
        M.framed(b, (FACE_W, 0.64, z), .345, .345, '+X', bar=.016, deep=.022, mat=0, col=(0.24, 0.22, 0.28, 1.0), pic=([(0, 0, 1, 1, (0.86, 0.60, 0.46, 1.0), 0), (.12, .12, .88, .88, (0.92, 0.80, 0.56, 1.0), .002), (.30, .30, .70, .70, (0.44, 0.34, 0.52, 1.0), .004)], [(0, 0, 1, 1, (0.30, 0.44, 0.52, 1.0), 0), (.08, .18, .92, .30, M.CREAM, .002), (.08, .40, .70, .52, M.BLUSH, .003), (.08, .62, .50, .74, M.CREAM, .002)])[k])
    b.emit(); M.headphones_on_peg("Headphones", FACE_E, 0.54, 1.62)
    M.poster_tubes("Poster_Tubes", -0.92, 0.30)


def build_rug():
    # (pass 580) THE FLOOR IS A STATE:
    #   mb_base   the room on every other night and day: the rug over the boards, nothing to see
    #   mb_floor  ch4, both halves: the rug pulled back, the knife
    #   maya_bedroom_floor_open  ch4 from n16: the board out, the cavity, the envelope, the photograph
    M.rag_rug("Rug__mb_base", 0.0, 2.58, 1.30, 1.02)
    M.rag_rug("Rug__mb_floor", 0.0, 2.58, 1.30, 1.02, fold=2.86)


def build_win():
    make_window("Window_N", (0.0, FACE_N, 1.60), width=1.60, height=1.30, see_through=True, palette={"frame": (0.88, 0.87, 0.84, 1.0)}); drop_parts("Window_N_Glint")
    make_box("Window_N_Glass", (0.0, ROOM_D + 0.03, 1.60), (1.60, 0.006, 1.30), (0.80, 0.88, 0.92, 0.10))
    b = M.Bulk("Window_N_Reveal"); c = (0.88, 0.87, 0.84, 1.0)          # the wall's thickness round the sash
    for s in (-1, 1):
        b.box((s * 0.79, ROOM_D + 0.01, 1.60), (0.024, 0.18, 1.30), c); b.box((0.0, ROOM_D + 0.01, 1.60 + s * 0.64), (1.60, 0.18, 0.024), c)
    b.box((0.0, FACE_N - 0.080, 1.632), (.070, .030, .020), M.BRASS, cut=.004); b.emit()
    # a roller shade a third down, its bar and its pull
    b = M.Bulk("Window_N_Shade"); y = FACE_N - 0.120; b.tube([(-0.80, y, 2.235), (0.80, y, 2.235)], .024, M.CREAM, 12)
    b.cloth(30, 10, lambda u, v: (-0.775 + u * 1.55, y - .024 + .005 * math.sin(u * 9 + 2) * v, 2.235 - v * .315), M.CREAM, thick=.006, flip=False, cfn=lambda u, v: M.LAV if .80 < v < .90 else M.CREAM); b.tube([(-0.775, y - .026, 1.918), (0.775, y - .026, 1.918)], .0125, M.tint(M.CREAM, .88), 8)
    b.tube([(0, y - .028, 1.915), (0, y - .030, 1.862)], .0045, M.CREAM, 5); b.tube([(.019 * math.cos(a), y - .030, 1.842 + .019 * math.sin(a)) for a in [2 * math.pi * i / 12 for i in range(13)]], .0055, M.CREAM, 6); b.emit()
    b = M.Bulk("Curtain_Rod"); y = FACE_N - 0.110; b.tube([(-1.24, y, 2.405), (1.13, y, 2.405)], .0155, (0.30, 0.27, 0.30, 1.0), 10)
    for x, e in ((-1.24, -1), (1.13, 1)):
        b.ball((x + e * .020, y, 2.405), .030, (0.30, 0.27, 0.30, 1.0)); b.box((x - e * .06, FACE_N - 0.050, 2.395), (.022, .11, .026), (0.30, 0.27, 0.30, 1.0), cut=.003)
    b.emit(); c = (0.72, 0.62, 0.80, 1.0)
    M.curtain("Curtain_W", -1.20, -0.74, y, 2.420, 0.74, c, folds=5, seed=1, hem=M.CREAM); M.curtain("Curtain_E", 0.74, 1.10, y, 2.420, 0.74, c, folds=4, seed=2, hem=M.CREAM)
    b = M.Bulk("Sill_Things"); M.succulent(b, -0.50, 5.435, 0.900, r=.040, seed=1); M.succulent(b, -0.36, 5.440, 0.900, r=.032, seed=2, col=COL_ACCENT)
    b.lathe((0.42, 5.435, 0.900), [(0, 0), (.032, 0), (.036, .01), (.036, .10), (.022, .125), (.024, .142), (0, .142)], (0.60, 0.74, 0.70, 1.0), 16); b.tube([(0.42, 5.435, 1.03), (0.425, 5.43, 1.14), (0.44, 5.42, 1.22)], .0045, M.LEAF2, 5)
    for k in range(4): M.leaf(b, (0.425 + .004 * k, 5.43 - .003 * k, 1.12 + .03 * k), 2.4 * k + 1, .6, .085, .045, M.LEAF, droop=.8)
    b.emit()


def build_ceiling_infra():
    # "The fan is on" (ch23) is the box fan's; over the old dome hangs the ceiling fan every upstairs in this town has
    M.ceiling_fan("Ceiling_Fan", 0.0, 2.45, CEIL)
    make_smoke_detector("Smoke", (0.9, ROOM_D / 2.0 + 1.0, CEIL)); make_hvac_vent("HVAC", (-ROOM_W / 4.0, ROOM_D - 0.55, CEIL), width=0.60, depth=0.30)
    # the globe lights: along the north wall, on round the west wall over the tapestry
    z = 2.485; k = M.fairy("Fairy", [(x, FACE_N - 0.055, z) for x in (2.22, 1.48, 0.74, 0.0, -0.74, -1.48, -2.20)], 2, sag=.060, seed=4)
    M.fairy("Fairy", [(FACE_W + 0.055, y, z) for y in (5.42, 4.62, 3.82, 3.02, 2.22, 1.42, 0.62)], 2, sag=.10, seed=5, first=k)
    M.fairy("FairyS", [(x, FACE_S + 0.055, z) for x in (2.22, 1.34, 0.45, -0.45, -1.34, -2.22)], 3, sag=.14, seed=8)
    M.fairy("FairyE", [(FACE_E - 0.055, y, z) for y in (5.42, 4.50, 3.58, 2.66, 1.74, 0.82)], 3, sag=.15, seed=6)
    M.ceiling_stars("Ceiling_Stars", CEIL, M.star_spots(FACE_W + .15, FACE_E - .15, FACE_S + .15, FACE_N - .15, .43, 5, keep=((0.0, 2.45, .18), (0.9, 3.8, .14), (-1.2, 5.05, .42))))


def build_dressing():
    """The vanity and its mirror, the nightstand, the bookcase, the closet, the hamper, the plants, what lies about."""
    nx, ny = 0.95, 5.06
    M.nightstand("Nightstand", nx, ny, wood=COL_WOOD); b = M.Bulk("Clock"); b.box((nx - .105, ny + .080, .605), (.135, .085, .080), M.DARK, cut=.012); b.box((nx - .105, ny + .036, .607), (.108, .006, .050), (0.34, 0.12, 0.12, 1.0)); b.box((nx - .105, ny + .080, .650), (.050, .020, .010), M.tint(M.DARK, 2.0), cut=.003); b.emit()
    make_chamfer_box("Phone", (nx - .105, ny - .090, .5665), (.078, .155, .011), (0.12, 0.12, 0.14, 1.0), chamfer=.003)        # "with her phone on the nightstand" (ch14)
    M.bedside_lamp("Nightstand_Lamp", nx + .095, ny + .085, .560); b = M.Bulk("Nightstand_Notebooks"); M.spiral_notebook(b, nx + .085, ny - .100, .560, (0.56, 0.34, 0.40, 1.0), w=.15, l=.21, yaw=.12); M.spiral_notebook(b, nx + .080, ny - .095, .5745, (0.24, 0.40, 0.38, 1.0), w=.15, l=.21, yaw=-.10); b.emit()
    M.dresser("Vanity", FACE_E, ROOM_D - 1.2, wood=COL_WOOD); M.dresser_top("Vanity_Top", FACE_E - .25, ROOM_D - 1.2, .84)
    top = M.bookcase("Bookshelf", 1.17, FACE_E - 0.015, FACE_N, 1.92, .30, 100, wood=COL_WOOD)
    b = M.Bulk("Bookshelf_Top_Things"); M.trailing_plant(b, 1.36, FACE_N - .185, top + .002); M.globe(b, 1.72, FACE_N - .16, top + .002); z = M.pile_of_books(b, 2.08, FACE_N - .16, top + .002, 5, 44, w=.25); b.emit()
    M.closet("Closet", FACE_E, *CLOSET, wall_col=(0.82, 0.79, 0.86, 1.0), trim=TRIM, leaf=(0.90, 0.88, 0.92, 1.0), ceil=CEIL)
    M.record_player("RecordPlayer", FACE_E - 0.27, FACE_S + 0.265, yaw=math.pi)
    M.hamper("Hamper", FACE_W + 0.40, 0.56); M.floor_plant("Plant", FACE_W + 0.34, FACE_N - 0.36)
    M.box_fan("Box_Fan", -1.28, 4.42, yaw=0.30)
    y0, y1 = 1.34, 2.76; h = M.low_shelf("Low_Shelf", FACE_W, y0, y1); b = M.Bulk("Low_Shelf_Top"); x = FACE_W
    M.pile_of_books(b, x + .17, y0 + .17, h, 5, 81, w=.23, yaw=.2); M.succulent(b, x + .17, y0 + .17, h + .135, r=.050, seed=7, col=M.CREAM)
    for k, (dy, w, hh, pic) in enumerate(((.47, .19, .27, M.HERO), (.69, .19, .27, M.SPACE), (.90, .19, .27, M.HERO))):       # three comics leaning on the wall, faces out
        q = M.Bulk("tmp"); M.framed(q, (0.0, 0.0, hh / 2), w, hh, '+X', bar=.007, deep=.010, mat=0, pic=pic, col=M.WHITE); a = -.20; b.raw([(x + .075 + p[0] * math.cos(a) + p[2] * math.sin(a), y0 + dy + p[1], h + .002 - p[0] * math.sin(a) + p[2] * math.cos(a)) for p in q.v], q.f, q.c)
    M.mug(b, x + .20, y1 - .36, h, M.LAV, yaw=1.0, pens=5, seed=9); b.lathe((x + .16, y1 - .17, h), [(0, 0), (.055, 0), (.060, .012), (.060, .085), (.052, .085), (.050, .070), (0, .070)], (0.86, 0.74, 0.62, 1.0), 18); b.tube([(x + .16, y1 - .17, h + .068), (x + .162, y1 - .168, h + .092)], .004, M.DARK, 5); b.emit()
    # her filled notebooks, in piles along the wall under the board; the school bag; shoes; what she had on
    b = M.Bulk("Notebook_Piles"); R = __import__("random").Random(14); cols = [(0.30, 0.44, 0.62, 1.0), (0.56, 0.34, 0.40, 1.0), (0.24, 0.40, 0.38, 1.0), (0.20, 0.21, 0.26, 1.0), (0.86, 0.72, 0.36, 1.0), (0.66, 0.56, 0.78, 1.0), (0.80, 0.42, 0.34, 1.0)]
    for y, n in ((4.10, 13), (4.38, 21), (4.67, 9)):
        z = .004
        for k in range(n):
            M.spiral_notebook(b, FACE_W + .165 + R.uniform(-.014, .014), y + R.uniform(-.012, .012), z, R.choice(cols), yaw=math.pi / 2 + R.uniform(-.16, .16)); z += .0148
    b.emit()
    M.backpack("School_Bag", FACE_W + 0.20, 3.13, .004, 0.12); b = M.Bulk("Shoes"); M.sneaker(b, FACE_W + .20, 3.60, .004, 0.10, M.NAVY); M.sneaker(b, FACE_W + .19, 3.73, .004, -0.02, M.NAVY, left=True); M.sneaker(b, 0.92, 3.42, .004, 2.3, (0.72, 0.30, 0.32, 1.0)); M.sneaker(b, 1.09, 3.60, .004, 1.6, (0.72, 0.30, 0.32, 1.0), left=True); b.emit()
    b = M.Bulk("Clothes_On_Floor"); M.heap(b, -1.02, 3.78, .004, M.DENIM, 3, r=.25, h=.10, yaw=.6); M.heap(b, -0.90, 3.90, .045, (0.86, 0.80, 0.66, 1.0), 8, r=.17, h=.09, yaw=2.0); b.emit()
    b = M.Bulk("Floor_Cushion"); b.pillow((-1.30, 1.78, .115), (.62, .62, .22), (0.82, 0.52, 0.58, 1.0), yaw=.35, seed=12, pipe=M.CREAM, dent=.045, n=18); M.book(b, -1.27, 1.80, .204, .022, .17, .25, M.BOOKS[3], flat=True, yaw=.8); b.emit()
    b = M.Bulk("Bedside_Books"); M.pile_of_books(b, -0.86, 5.08, .004, 7, 95, w=.24, yaw=.3); M.mug(b, -0.88, 5.07, .195, M.CREAM, yaw=3.6); b.emit()


def build_hero_props():
    """THE LOOSE THIRD FLOORBOARD, counted in from the N window, under the pulled-back rug, with the shallow cavity and the
    sealed manila envelope (the whole of vol6_ch4_maya_floor); the school supplies of ch23."""
    pine = PINE; pine_dk = (0.66, 0.52, 0.30, 1.0)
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
    """HER DOOR, standing open on the upstairs hall: a panelled leaf hinged on the west jamb, stickers on her side of it, her
    robe on its hook; jambs, casing on both faces, the sill board."""
    b = M.Bulk("Bedroom_Entry_Trim"); c = (0.80, 0.77, 0.83, 1.0)
    M.casing(b, 'X', FACE_S, 1, -0.47, 0.47, 2.04, c); M.casing(b, 'X', -0.10, -1, -0.47, 0.47, 2.04, (0.46, 0.38, 0.30, 1.0))
    for s in (-1, 1):
        b.box((s * 0.460, 0.0, 1.02), (0.022, 0.206, 2.04), c); b.box((s * 0.443, -0.012, 1.01), (0.014, 0.040, 2.02), c)
    b.box((0.0, 0.0, 2.030), (0.94, 0.206, 0.022), c); b.box((0.0, 0.0, 0.004), (0.94, 0.21, 0.020), (0.52, 0.40, 0.28, 1.0), cut=.004); b.emit()
    a = math.radians(98.0); hx, hy = -0.430, FACE_S + 0.018; leaf = (0.90, 0.88, 0.86, 1.0)
    b = M.Bulk("Bedroom_Doorleaf"); M.panel_leaf(b, (hx, hy), a, 0.855, 2.005, leaf); ux, uy, nx, ny = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)       # n: her side of the leaf
    for z in (0.25, 1.05, 1.80):
        b.tube([(hx - .012, hy - .004, z - .045), (hx - .012, hy - .004, z + .045)], .009, M.BRASS, 8)
    b.emit(); b = M.Bulk("Bedroom_Door_Knob"); kx, ky = hx + ux * .795, hy + uy * .795
    for e in (-1, 1): M.knob(b, kx + nx * .018 * e, ky + ny * .018 * e, 0.98, nx * e, ny * e)
    b.emit(); at = lambda u, o, z: (hx + ux * u + nx * o, hy + uy * u + ny * o, z)
    for k, (u, z, c, r) in enumerate(((.30, 1.30, COL_ACCENT, .045), (.52, 1.42, (0.86, 0.62, 0.72, 1.0), .055), (.62, 1.24, (0.92, 0.82, 0.42, 1.0), .040))):
        b = M.Bulk("Sticker_%d" % k); n = 24; star = k != 1; b.lathe(at(u, .030, z), [(0, 0), (r, 0), (r, .004), (0, .004)], c, 20, pitch=math.pi / 2, yaw=a + math.pi / 2, smooth=False); b.emit()
    b = M.Bulk("Robe_Hook"); b.box(at(.43, .024, 1.79), (.12, .014, .040), M.BRASS, yaw=a, cut=.004); b.tube([at(.43, .028, 1.785), at(.43, .070, 1.790), at(.43, .078, 1.815)], .009, M.BRASS, 8); b.emit()
    b = M.Bulk("Robe_On_Hook"); M.garment(b, at(.43, .012, 1.790), (nx, ny), (0.60, 0.74, 0.74, 1.0), w=.50, l=1.16, d=.11, seed=11, sleeves=.55, out=.050, open_front=True); b.tube([at(.24, .150, .98), at(.43, .185, .955), at(.62, .150, .98)], .013, (0.52, 0.66, 0.66, 1.0), 8); b.tube([at(.47, .180, .955), at(.485, .172, .80), at(.48, .165, .66)], .011, (0.52, 0.66, 0.66, 1.0), 7); b.emit()


def build_electrics():
    """the switch by the door, the outlets, the cords (Draft 4's D3), a power strip under the desk"""
    from _props.detail import make_light_switch, make_wall_outlet, make_cord_run
    make_light_switch("Switch_Door", (0.68, 0.0), axis='X', face_sign=1, z=1.20, aged=True)
    make_wall_outlet("Outlet_E_1", (ROOM_W/2.0, 1.20), axis='Y', face_sign=-1, z=0.30, aged=True); make_wall_outlet("Outlet_S_1", (1.60, 0.0), axis='X', face_sign=1, z=0.30, aged=True); make_wall_outlet("Outlet_N_1", (-1.62, ROOM_D), axis='X', face_sign=-1, z=0.30, aged=True)
    b = M.Bulk("Cords"); k = (0.20, 0.20, 0.22, 1.0)
    b.box((2.16, 1.66, .026), (.075, .30, .042), M.WHITE, cut=.006); b.tube([(2.16, 1.51, .026), (2.18, 1.36, .012), (2.24, 1.24, .05), (2.285, 1.205, .29)], .0065, M.WHITE, 6)
    b.tube([(1.46, 1.765, .775), (1.47, 1.835, .70), (1.62, 1.86, .30), (1.95, 1.80, .03), (2.14, 1.72, .045)], .0065, k, 6); b.tube([(2.00, 1.76, .775), (2.02, 1.84, .70), (2.10, 1.84, .22), (2.16, 1.62, .055)], .0065, k, 6)
    b.tube([(-2.255, 5.455, 2.47), (-2.262, 5.462, 1.4), (-2.262, 5.462, .34), (-2.10, 5.470, .19), (-1.72, 5.476, .20), (-1.62, 5.480, .28)], .0065, (0.22, 0.24, 0.24, 1.0), 6); b.tube([(-1.24, 4.50, .10), (-1.30, 4.80, .012), (-1.52, 5.20, .012), (-1.61, 5.40, .012), (-1.63, 5.478, .27)], .0065, k, 6)
    b.tube([(1.86, .16, .52), (1.72, .135, .30), (1.62, .125, .28)], .0065, k, 6); b.tube([(1.06, 5.26, .575), (1.12, 5.33, .30), (1.12, 5.46, .03)], .0065, k, 6); b.emit()


def build_outside():
    """past the north window: the back yard a storey down, the board fence, the neighbours' backs, trees, roofs, the woods"""
    w = DO.make_window_world("View_Back", "N", ROOM_D, 0.0, "back", ground_z=GROUND, seed=6, win=(1.60, 1.30, 1.60), eave_z=CEIL + 0.10, skip=("trees", "patio"))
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
