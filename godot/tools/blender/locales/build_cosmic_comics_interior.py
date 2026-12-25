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
DRAFT 7 (2026-12-24/25) — BUILT TO BE PAINTED: the angles in
tools/splat/plans/v6_cosmic_comics.json photograph this set and a painter's
picture is laid on it, so nothing may hover, end early or be made up twice.
Bins, spinners, shelves and manga spines as real stock; a shelf of old toys
down both long walls; the counter's staff side; the pile; no two posters
alike (build_posters); the strip mall's lot, Linden and the shops across it at
true size with a curb cut a car can use (build_outside_2026_12); the office
as an L of two rooms; the alley behind the service door.
DRAFT 8 targets: customers with a pose; the cars' cabins from nearer; covers
with a drawing each instead of a colour; the wing's units furnished inside.

DRAFT 7's targets, as draft 6 set them: the back-issue boxes as boxes (comic-filled longboxes on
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
                             make_tube, make_rot_box, make_prism, make_taper_cyl, make_blob, make_soft_box,
                             make_mesh, join_prefix, export_glb, bpy)
if bpy is not None and not isinstance(getattr(getattr(bpy, "app", None), "version", None), tuple):
    bpy = None      # the audits run this file with a stand-in for Blender
from _props.furniture import make_stool, make_table
from _props.structure import make_floor, make_wall, make_ceiling, make_crown_molding, make_window, make_wall_with_openings
from _props.store_fixtures import make_counter, make_counter_bullnose, make_register
from _props.shelving import make_snack_aisle, make_endcap
from _props.food_service import make_coffee_pots, make_donut_display
from _props.signage import make_hanging_banner
from _props.decor import make_wall_clock, make_floor_plant, make_faded_poster, make_calendar
from _props.safety import make_smoke_detector, make_hvac_vent, make_fluorescent_tube_fixture, make_ceiling_speaker

# AUDIT: real kits  (tools/audit records this set through the real stage kits)
HERO_COLS = [(0.72, 0.24, 0.22, 1.0), (0.26, 0.36, 0.62, 1.0), (0.30, 0.52, 0.34, 1.0),
             (0.62, 0.52, 0.22, 1.0), (0.52, 0.30, 0.52, 1.0), (0.24, 0.48, 0.56, 1.0)]

# ── DRAFT 7's own small tools ─────────────────────────────────────

def bx(name, x0, x1, y0, y1, z0, z1, col, **kw):
    """a box by its six sides"""
    kw.setdefault("chamfer", 0.0)
    return make_box(name, ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), col, **kw)


def tone(c, k):
    return tuple(max(0.0, min(1.0, v * k)) for v in c[:3]) + (c[3] if len(c) > 3 else 1.0,)


def blend(a, b, t):
    return tuple(a[i] * (1.0 - t) + b[i] * t for i in range(3)) + (1.0,)


def rnd(*k):
    """0..1, the same every build"""
    h = 2166136261
    for v in k:
        h = ((h ^ (int(v * 1000) & 0xffffffff)) * 16777619) & 0xffffffff
        h ^= h >> 13
    return ((h * 2654435761) & 0xffffffff) / 4294967296.0


def paint(o, colour):
    """a colour for every corner of a mesh: colour(x, y, z)"""
    if o is None or bpy is None:
        return o
    me = o.data
    layer = colour_layer(me)
    for p in me.polygons:
        for li, vi in zip(p.loop_indices, p.vertices):
            layer.data[li].color = colour(*me.vertices[vi].co)
    return o


def colour_layer(me):
    """the layer geometry.py writes to, by the same door: the new API's `color`
    is linear, the old one's is what the palettes mean, and a floor painted
    through the wrong one came out two shades too pale"""
    return me.vertex_colors["Col"] if hasattr(me, "vertex_colors") else me.color_attributes.get("Col")


def lettering(name, text, centre, height, faces, col, thick=0.008, fine=2):
    """solid block letters standing out of a board. `faces`: the way they look, N S E W.
    Only words the text or this set already has."""
    if bpy is None or not hasattr(bpy.data, "curves"):
        return None
    cu = bpy.data.curves.new(name + "_curve", 'FONT')
    cu.body, cu.align_x, cu.align_y, cu.size = text, 'CENTER', 'CENTER', 1.0
    cu.extrude, cu.resolution_u = 0.5, fine
    cu.offset = 0.012
    ob = bpy.data.objects.new(name + "_tmp", cu)
    bpy.context.collection.objects.link(ob)
    me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    vs = [tuple(v.co) for v in me.vertices]
    fs = [list(p.vertices) for p in me.polygons]
    ys = [v[1] for v in vs]
    k = height / (max(ys) - min(ys)); mid = (max(ys) + min(ys)) / 2.0
    xs = [v[0] for v in vs]; mx = (max(xs) + min(xs)) / 2.0
    out = {"S": ((1, 0), (0, -1)), "N": ((-1, 0), (0, 1)), "E": ((0, 1), (1, 0)), "W": ((0, -1), (-1, 0))}[faces]
    (rx, ry), (nx, ny) = out
    pts = []
    for x, y, z in vs:
        u, v, d = (x - mx) * k, (y - mid) * k, z * thick
        pts.append((centre[0] + rx * u + nx * d, centre[1] + ry * u + ny * d, centre[2] + v))
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(cu, do_unlink=True)
    from _props.geometry import _finalize_mesh
    return _finalize_mesh(name, pts, fs, col)


def drop(prefix):
    """take away parts a shared helper made that this set does better without"""
    if bpy is None or not hasattr(bpy.data, "objects"):
        return
    for o in [o for o in bpy.data.objects if o.name.startswith(prefix)]:
        bpy.data.objects.remove(o, do_unlink=True)


def make_mini_statue(prefix, anchor, *, h=0.34, body_col=None, accent_col=None):
    """A small collectible figure on a base (nobody's likeness): boots, legs
    apart, a chest wider than the waist, arms with an elbow, a head, a cape
    that hangs in the round. Draft 7: it was a stack of six boxes. Each is one
    mesh (`<prefix>_Fig_Stock`), still under the prefix the hero props hide."""
    body_col = body_col or HERO_COLS[0]
    accent_col = accent_col or (0.86, 0.78, 0.30, 1.0)
    cx, cy, bz = anchor
    seed = sum(ord(c) * (i + 1) for i, c in enumerate(prefix)) % 7
    make_cyl(f"{prefix}_Base", (cx, cy, bz + 0.02), 0.095, 0.04, (0.16, 0.14, 0.18, 1.0), segments=14)
    N = f"{prefix}_Fig_Stock_"
    z0 = bz + 0.04
    lean = (seed - 3) * 0.010
    hip, waist, chest, neck = z0 + 0.44 * h, z0 + 0.52 * h, z0 + 0.74 * h, z0 + 0.82 * h
    for sg in (-1, 1):
        fx = cx + sg * 0.036
        make_tube(N + f"Leg{sg:+d}", [(fx + sg * 0.012, cy - 0.006 * seed * sg, z0), (fx + sg * 0.004, cy, z0 + 0.22 * h), (cx + sg * 0.020, cy, hip + 0.01)], 0.021, body_col, segments=6)
        make_tube(N + f"Boot{sg:+d}", [(fx + sg * 0.012, cy - 0.030 - 0.006 * seed * sg, z0 + 0.011), (fx + sg * 0.012, cy - 0.004 * seed * sg, z0 + 0.018), (fx + sg * 0.010, cy, z0 + 0.13 * h)], 0.024, accent_col, segments=6)
    make_lathe(N + "Trunk", (cx + lean * 0.5, cy, hip - 0.012), [(0.0, 0.0), (0.040, 0.0), (0.034, waist - hip), (0.058, chest - hip), (0.050, neck - hip), (0.018, neck - hip + 0.016), (0.0, neck - hip + 0.016)], body_col, segments=8)
    make_lathe(N + "Belt", (cx + lean * 0.5, cy, waist - 0.012), [(0.0, 0.0), (0.039, 0.0), (0.039, 0.016), (0.0, 0.016)], accent_col, segments=8)
    make_blob(N + "Head", (cx + lean, cy, neck + 0.070 * h + 0.022), 0.033, (0.72, 0.56, 0.46, 1.0), noise=0.0, rings=5, segments=8, squash=1.15)
    make_blob(N + "Hood", (cx + lean, cy + 0.008, neck + 0.070 * h + 0.030), 0.035, body_col if seed % 2 else accent_col, noise=0.0, rings=5, segments=8, squash=1.0)
    for sg in (-1, 1):
        sh = (cx + lean * 0.5 + sg * 0.060, cy, chest + 0.010)
        if (seed + (sg > 0)) % 3 == 0:      # a fist raised
            path = [sh, (sh[0] + sg * 0.040, cy - 0.010, chest + 0.09 * h), (sh[0] + sg * 0.030, cy - 0.020, chest + 0.32 * h)]
        elif (seed + (sg > 0)) % 3 == 1:    # a hand on the hip
            path = [sh, (sh[0] + sg * 0.045, cy + 0.004, waist + 0.10 * h), (cx + sg * 0.044, cy - 0.012, waist)]
        else:                                # an arm forward
            path = [sh, (sh[0] + sg * 0.022, cy - 0.020, waist + 0.10 * h), (sh[0] + sg * 0.004, cy - 0.075, waist + 0.12 * h)]
        make_tube(N + f"Arm{sg:+d}", path, 0.016, body_col, segments=5)
        make_blob(N + f"Fist{sg:+d}", path[-1], 0.020, accent_col, noise=0.0, rings=4, segments=6, squash=1.0)
    if seed % 3 != 2:                        # the cape: a bent slab from the shoulders to the calves
        pts = []
        for zt, w, d in ((neck - 0.004, 0.052, 0.030), (waist, 0.070, 0.052), (z0 + 0.16 * h, 0.088, 0.074)):
            for u in (-1.0, -0.5, 0.0, 0.5, 1.0):
                pts.append((cx + u * w, cy + d + 0.014 * (1 - u * u), zt))
        back = [(x, y + 0.012, z) for x, y, z in pts]
        n = len(pts); F = []
        for r in range(2):
            for c in range(4):
                q = [r * 5 + c, r * 5 + c + 1, r * 5 + c + 6, r * 5 + c + 5]
                F += [q, [v + n for v in q[::-1]]]
        rim = [0, 1, 2, 3, 4, 9, 14, 13, 12, 11, 10, 5]
        F += [[a_, a_ + n, b_ + n, b_] for a_, b_ in zip(rim, rim[1:] + rim[:1])]
        make_mesh(N + "Cape", pts + back, F, tone(accent_col, 0.9))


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
    make_floor("Floor", (0.0, ROOM_D/2.0 - 0.075, 0.0), size_x=ROOM_W+0.4, size_y=ROOM_D+0.25,   # to the back wall's middle: the office's floor starts there
               palette={"vinyl": COL_FLOOR, "seam": COL_SEAM})
    for nm, x, bb in [("Wall_W", -ROOM_W/2.0, +1), ("Wall_E", +ROOM_W/2.0, -1)]:
        make_wall(nm, (x, ROOM_D/2.0 - 0.05, 0), length=ROOM_D+0.3, height=CEIL, axis='Y',   # to the back wall's far face: a purple stub of it stood out in the office
                  palette=PAL_WALL, baseboard_face_sign=bb)
    # the back-office doorway is CUT (draft 5, 2026-10-09): it was a dark
    # box on a solid wall behind a solid frame board
    make_wall_with_openings("Wall_N", (0.0, ROOM_D, 0), length=ROOM_W+0.4, height=CEIL, axis='X',
                            palette=PAL_WALL, baseboard_face_sign=-1,
                            openings=[(3.6, 1.025, 0.95, 2.05), (2.05, 1.70, 1.10, 0.85)])   # draft 7: the one-way mirror's hole
    # draft 7: the shop's E wall ends at x 5.1, the office's stands at 5.9: the
    # back wall stopped at 5.2 and left the office's corner open to the sky
    bx("Wall_N_Return", 5.19, 6.0, ROOM_D - 0.10, ROOM_D + 0.10, 0.0, CEIL, PAL_WALL["wall"])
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

BOARD = (0.90, 0.88, 0.82, 1.0)          # a bagged comic's white backing board
KRAFT, KRAFT_DK = (0.72, 0.60, 0.42, 1.0), (0.58, 0.47, 0.32, 1.0)
BIN_WOOD, BIN_WOOD_DK = (0.40, 0.29, 0.18, 1.0), (0.26, 0.18, 0.11, 1.0)
STOCK_COLS = HERO_COLS + [(0.92, 0.62, 0.28, 1.0), (0.78, 0.42, 0.22, 1.0), (0.94, 0.82, 0.52, 1.0), (0.86, 0.66, 0.34, 1.0), (0.42, 0.52, 0.56, 1.0), (0.56, 0.58, 0.42, 1.0), (0.34, 0.42, 0.54, 1.0)]


def longbox_end(N, x0, x1, yf, sg, z0, h, k):
    """the short end of a cardboard longbox, its lid, its label and its hand hole; yf the face, sg the way it looks"""
    m = (x0 + x1) / 2.0
    bx(N + f"L{k}", m - 0.055, m + 0.055, yf, yf + sg * 0.004, z0 + h * 0.18, z0 + h * 0.50, (0.93, 0.91, 0.84, 1.0))
    bx(N + f"H{k}", m - 0.040, m + 0.040, yf, yf + sg * 0.004, z0 + h * 0.62, z0 + h * 0.74, (0.24, 0.18, 0.12, 1.0))


def build_bins():
    """THE BACK ISSUES (draft 7). Each row: a wooden trough on a plinth with
    end panels and posts, full of bagged comics front to back with the white
    divider cards standing out of them, and a shelf of lidded longboxes under
    it, their labelled ends to both aisles. It was a solid brown block with
    ten loose cards in a groove. The front and back comics (Bin_j_Comic_k)
    keep their places: pictures are laid on them. The row's body is moved
    0.19 m west under them: the first one hung over the row's end."""
    for ji, (ay, row_w, row_x) in enumerate(ROWS):
        bxc = row_x - 0.19
        x0, x1 = bxc - row_w / 2.0, bxc + row_w / 2.0
        N = f"Bin_{ji}_Wood_Stock_"
        make_box(f"Bin_{ji}_Base", (bxc, ay, 0.51), (row_w, 0.50, 0.18), BIN_WOOD, chamfer=0.0)
        bx(N + "Plinth", x0 + 0.03, x1 - 0.03, ay - 0.23, ay + 0.23, 0.0, 0.10, BIN_WOOD_DK)
        bx(N + "Back", x0, x1, ay - 0.012, ay + 0.012, 0.10, 0.42, BIN_WOOD_DK)
        for k, px in enumerate((x0 - 0.02, x0 + row_w / 3.0, x0 + 2.0 * row_w / 3.0, x1 + 0.02)):
            end = k in (0, 3)
            hw = 0.02 if end else 0.018
            bx(N + f"Post_{k}", px - hw, px + hw, ay - (0.268 if end else 0.250), ay + (0.268 if end else 0.250), 0.0, 0.76 if end else 0.42, BIN_WOOD if end else BIN_WOOD_DK)
        bx(N + "LipF", x0, x1, ay - 0.255, ay - 0.225, 0.60, 0.70, tone(BIN_WOOD, 0.88)); bx(N + "LipB", x0, x1, ay + 0.225, ay + 0.255, 0.60, 0.70, tone(BIN_WOOD, 0.88))
        make_box(f"Bin_{ji}_Label", (bxc, ay - 0.258, 0.50), (row_w - 0.10, 0.016, 0.12), (0.86, 0.72, 0.32, 1.0))
        make_box(f"Bin_{ji}_LabelB", (bxc, ay + 0.258, 0.50), (row_w - 0.10, 0.016, 0.12), (0.86, 0.72, 0.32, 1.0))
        # the longboxes on the shelf under the trough, ends out both ways
        n = 18
        for k in range(n):
            w = (row_w - 0.20) / n
            a = x0 + 0.10 + k * w
            if any(abs(a + w / 2.0 - p) < w * 0.45 for p in (x0 + row_w / 3.0, x0 + 2.0 * row_w / 3.0)):
                continue                                   # the posts stand here
            c = tone(KRAFT, 0.88 + 0.22 * rnd(ji, k)) if rnd(ji, k, 5) > 0.22 else tone(BOARD, 0.92)
            for sg in (-1, 1):
                d = 0.235 - 0.02 * rnd(ji, k, sg + 3)
                bx(f"Bin_{ji}_Boxes_Stock_{k}{sg:+d}", a + 0.008, a + w - 0.008, ay + sg * 0.014, ay + sg * d, 0.10, 0.355, c, open_faces={'-Z', '-Y' if sg > 0 else '+Y'})
                bx(f"Bin_{ji}_Boxes_Stock_{k}{sg:+d}Lid", a + 0.002, a + w - 0.002, ay + sg * 0.014, ay + sg * (d + 0.008), 0.335, 0.385, tone(c, 0.86))
                longbox_end(f"Bin_{ji}_Boxes_Stock_{k}{sg:+d}", a, a + w, ay + sg * d, sg, 0.10, 0.25, k)
        # the comics: a run of bagged books front to back between each pair of
        # face-out ones, their top edges white with the covers' colours
        for k in range(10):
            cx_pos = row_x - row_w / 2.0 + 0.1 + k * (row_w - 0.2) / 10.0
            for q in range(8):               # pushed forward: the book at the back shows its cover over the gap
                yq = ay - 0.158 + q * 0.0287
                divider = (q + k * 5 + ji * 3) % 7 == 3
                hgt = 0.262 if divider else 0.165 + 0.045 * rnd(ji, k, q)
                ww = 0.36 if divider else 0.33 + 0.05 * rnd(ji, k, q, 2)
                col = (0.95, 0.94, 0.90, 1.0) if divider else (tone(BOARD, 0.86 + 0.14 * rnd(k, q, ji)) if rnd(ji, k, q, 7) < 0.55 else STOCK_COLS[int(rnd(ji, k, q, 9) * len(STOCK_COLS)) % len(STOCK_COLS)])
                off = 0.02 * (rnd(ji, k, q, 4) - 0.5)
                bx(f"Bin_{ji}_Run_Stock_{k}_{q}", cx_pos + off - ww / 2.0, cx_pos + off + ww / 2.0, yq, yq + 0.0245, 0.60, 0.60 + hgt, col, open_faces={'-Z'})
            bx(f"Bin_{ji}_Run_Stock_{k}_Div", cx_pos + 0.215, cx_pos + 0.235, ay - 0.225, ay + 0.225, 0.60, 0.72, tone(P.METAL_STEEL, 0.9))
        for ci in range(20):
            cx_pos = row_x - row_w/2.0 + 0.1 + (ci % 10) * (row_w - 0.2) / 10.0
            cy_off = -0.20 + (ci // 10) * 0.40
            tint = P.SNACK_TINTS[(ji + ci) % len(P.SNACK_TINTS)]
            make_box(f"Bin_{ji}_Comic_{ci}", (cx_pos, ay + cy_off, 0.70), (0.40, 0.04, 0.20), tint, chamfer=0.0)


def spinner(pre, rx, ry, shift):
    """a revolving wire rack: a weighted foot, the pole, three drums of pockets
    with a stack of comics in each. The front book of every pocket keeps its
    place (a picture is laid on it); draft 7 gave the rack its drum, its rims
    and wire thick enough to paint, and the books behind the front one."""
    make_lathe(f"{pre}_Base", (rx, ry, 0.0), [(0.0, 0.0), (0.46, 0.0), (0.46, 0.05), (0.40, 0.09), (0.10, 0.12), (0.0, 0.12)], P.METAL_BLACK, segments=22)
    make_cyl(f"{pre}_Pole", (rx, ry, 0.98), 0.045, 1.84, P.METAL_STEEL, segments=10)
    make_lathe(f"{pre}_Cap", (rx, ry, 1.89), [(0.0, 0.0), (0.16, 0.0), (0.16, 0.03), (0.05, 0.07), (0.0, 0.07)], P.METAL_BLACK, segments=16)
    W = f"{pre}_Wire_Stock_"
    for tier, tz in enumerate([0.66, 1.16, 1.66]):
        make_cyl(f"{pre}_Tier_{tier}", (rx, ry, tz + 0.18), 0.30, 0.02, tone(P.METAL_STEEL, 0.9), segments=20)
        make_cyl(W + f"Drum{tier}", (rx, ry, tz + 0.01), 0.155, 0.34, tone(P.METAL_STEEL, 0.55), segments=14)
        for pk in range(6):
            ang = pk * (2.0 * math.pi / 6.0) + tier * 0.4
            ox, oy = math.cos(ang) * 0.34, math.sin(ang) * 0.34
            # the pocket: a floor and a front bar, held to the drum by two arms
            bx(W + f"Tray{tier}{pk}", rx + ox - 0.125, rx + ox + 0.125, ry + oy - 0.035, ry + oy + 0.075, tz - 0.158, tz - 0.136, P.METAL_STEEL)
            bx(W + f"Bar{tier}{pk}", rx + ox - 0.125, rx + ox + 0.125, ry + oy - 0.045, ry + oy - 0.025, tz - 0.158, tz - 0.118, P.METAL_STEEL)
            for u in (-0.09, 0.09):
                make_tube(W + f"Arm{tier}{pk}{u:+.1f}", [(rx + ox * 0.40, ry + oy * 0.40, tz - 0.147), (rx + ox + u, ry + oy + 0.02, tz - 0.147)], 0.011, P.METAL_STEEL, segments=5)
            for q in range(2):
                c = STOCK_COLS[int(rnd(tier, pk, q, shift) * len(STOCK_COLS)) % len(STOCK_COLS)]
                bx(f"{pre}_Books_Stock_{tier}{pk}{q}", rx + ox - 0.105 + 0.01 * q, rx + ox + 0.105 + 0.01 * q, ry + oy + 0.018 + q * 0.027, ry + oy + 0.042 + q * 0.027, tz - 0.136, tz + 0.19 + 0.02 * rnd(tier, pk, q), c)
            tint = P.SNACK_TINTS[(tier + pk + shift) % len(P.SNACK_TINTS)]
            make_box(f"{pre}_Comic_{tier}_{pk}", (rx+ox, ry+oy, tz+0.02), (0.22, 0.03, 0.30), tint, chamfer=0.0)


def build_second_spinner():
    # A second revolving spinner rack on the west floor.
    spinner("Spin2", -1.5, 3.2, 2)      # draft 6: the front floor, west of the door's lane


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
    # draft 7: a cabinet with a frame, a plinth, a door and clear glass: it was
    # one milky block of glass on a block
    tx, ty = 1.55, 1.05   # east of the front door's swing (x to 0.95) — 2026-09-25: centred on the door it stood in its swing, and north of that it hit the new-arrivals table
    dark = tone(COL_WOOD, 0.62)
    make_box("Tower_Kick", (tx, ty, 0.05), (0.80, 0.80, 0.10), dark)
    make_chamfer_box("Tower_Base", (tx, ty, 0.35), (0.90, 0.90, 0.50), COL_WOOD, chamfer=0.012)
    for nm, (dx, dy), (sx, sy) in (("W", (-0.455, 0), (0.012, 0.66)), ("E", (0.455, 0), (0.012, 0.66)), ("S", (0, -0.455), (0.66, 0.012)), ("N", (0, 0.455), (0.66, 0.012))):
        make_box(f"Tower_Base_Panel_{nm}", (tx + dx, ty + dy, 0.35), (sx, sy, 0.32), tone(COL_WOOD, 0.84))
    # the glass runs 0.60..2.00 and the tiers sit 0.43 apart: a 0.34 figure stands
    # 0.39 from its shelf (the top tier's heads broke through the old 1.80 top —
    # the Deck, 2026-10-26: "figures sticking out through top of glass")
    make_box("Tower_Glass", (tx, ty, 1.30), (0.86, 0.86, 1.39), (0.80, 0.88, 0.94, 0.10))
    for ex in (-1, 1):
        for ey in (-1, 1):
            bx(f"Tower_Frame_Stock_P{ex}{ey}", tx + ex * 0.45 - (0.035 if ex > 0 else 0), tx + ex * 0.45 + (0.035 if ex < 0 else 0), ty + ey * 0.45 - (0.035 if ey > 0 else 0), ty + ey * 0.45 + (0.035 if ey < 0 else 0), 0.60, 2.0, dark)
    make_chamfer_box("Tower_Cap", (tx, ty, 2.03), (0.94, 0.94, 0.06), COL_WOOD, chamfer=0.012)
    make_box("Tower_Lock", (tx + 0.40, ty + 0.456, 1.25), (0.03, 0.012, 0.05), P.METAL_STEEL)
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
    """THE COUNTER, both its sides (draft 7). It was a solid block a metre deep
    with a shelf run through it that stuck out in front of the customer; the
    side Rick and Maya work at was a blank face. Now a customer's front in
    panels with a foot rail, and on the staff side an open carcass: the shelf
    under the register (the Speak & Spell, the subscription binder), the bags
    and boards, the waste bin and Curtis's thermos in its bays."""
    cx, cy = ROOM_W/4.0 + CDX, 6.5 + CDY      # draft 6: at the front, east of the door
    lilac, dark = (0.42, 0.30, 0.52, 1.0), (0.18, 0.12, 0.20, 1.0)
    xw, xe, y0, y1 = cx - 0.50, cx + 0.50, cy - 1.20, cy + 1.20
    top_z = 1.01
    bx("Register_Front", xw, xw + 0.05, y0, y1, 0.0, 0.95, lilac)
    bx("Register_End_S", xw + 0.05, xe, y0, y0 + 0.05, 0.0, 0.95, lilac); bx("Register_End_N", xw + 0.05, xe, y1 - 0.05, y1, 0.0, 0.95, lilac)
    make_box("Register_Top", (cx, cy, 0.98), (1.10, 2.50, 0.06), dark)
    make_box("Register_Kick", (cx - 0.51, cy, 0.10), (0.02, 2.40, 0.20), dark)
    make_counter_bullnose("Register", (cx-0.55, cy, top_z), length=2.40, palette={"top": dark})
    N = "Register_Panels_Stock_"
    for k in range(4):                      # the front's panels, between the slabs' hangers
        a = y0 + 0.05 + k * 0.585
        bx(N + f"R{k}T", xw - 0.014, xw, a, a + 0.545, 0.88, 0.94, tone(lilac, 0.80)); bx(N + f"R{k}B", xw - 0.014, xw, a, a + 0.545, 0.22, 0.28, tone(lilac, 0.80))
        bx(N + f"R{k}L", xw - 0.014, xw, a, a + 0.05, 0.28, 0.88, tone(lilac, 0.80)); bx(N + f"R{k}R", xw - 0.014, xw, a + 0.495, a + 0.545, 0.28, 0.88, tone(lilac, 0.80))
    for e, yy in (("S", y0), ("N", y1)):
        sg = -1 if e == "S" else 1
        bx(N + f"End{e}T", xw + 0.10, xe - 0.05, yy, yy + sg * 0.012, 0.84, 0.90, tone(lilac, 0.80)); bx(N + f"End{e}B", xw + 0.10, xe - 0.05, yy, yy + sg * 0.012, 0.10, 0.16, tone(lilac, 0.80))
    make_tube("Register_FootRail", [(xw - 0.10, y0 + 0.10, 0.17), (xw - 0.10, y1 - 0.10, 0.17)], 0.018, (0.62, 0.50, 0.28, 1.0), segments=8)
    for k in range(3):
        make_tube(f"Register_FootRail_Bracket_{k}", [(xw - 0.10, y0 + 0.30 + k * 0.90, 0.17), (xw, y0 + 0.30 + k * 0.90, 0.17)], 0.014, (0.50, 0.40, 0.22, 1.0), segments=6)
    # the staff side
    wood = (0.42, 0.30, 0.18, 1.0)
    inner = tone(wood, 0.72)
    bx("Register_Inside_Stock_Floor", xw + 0.05, xe - 0.03, y0 + 0.05, y1 - 0.05, 0.06, 0.10, inner); bx("Register_Inside_Stock_Toe", xw + 0.05, xe - 0.10, y0 + 0.05, y1 - 0.05, 0.0, 0.06, dark)
    bx("Register_Inside_Stock_Back", xw + 0.05, xw + 0.07, y0 + 0.05, y1 - 0.05, 0.10, 0.95, inner)
    for k, yy in enumerate((cy - 0.42, cy + 0.42)):
        bx(f"Register_Inside_Stock_Part{k}", xw + 0.07, xe - 0.01, yy - 0.0125, yy + 0.0125, 0.10, 0.95, wood)
    bx("Register_UnderShelf", xw + 0.07, xe - 0.02, y0 + 0.05, y1 - 0.05, 0.53, 0.57, wood)
    bx("Register_Inside_Stock_Apron", xe - 0.03, xe, y0 + 0.05, y1 - 0.05, 0.89, 0.95, wood)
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
    # draft 7: the slab leans on an easel to the customer; it lay in the air 10 cm over the base
    make_rot_box("Grail_Slab", (gx - 0.01, gy, top_z + 0.155), (0.03, 0.17, 0.22), (0.86, 0.42, 0.30, 1.0), pitch=0.20)
    make_rot_box("Grail_Label", (gx - 0.006, gy, top_z + 0.245), (0.034, 0.15, 0.036), P.PAPER, pitch=0.20)
    make_rot_box("Grail_Easel", (gx + 0.045, gy, top_z + 0.10), (0.02, 0.06, 0.16), P.METAL_BLACK, pitch=-0.42)
    make_lathe("Grail_Dome", (gx, gy, top_z+0.04),
               [(0.155, 0.0), (0.155, 0.20), (0.135, 0.255), (0.085, 0.285), (0.03, 0.295), (0.0, 0.295)],
               (0.80, 0.88, 0.94, 0.12), segments=20)   # draft 4: a dome, not a box of glass
    make_lathe("Grail_DomeBase", (gx, gy, top_z), [(0.0, 0.0), (0.19, 0.0), (0.19, 0.025), (0.165, 0.04), (0.0, 0.04)], P.METAL_BLACK, segments=22)
    # A glass display of graded slabs along the counter face (customer side)
    # (2026-09-22: on the counter's WEST face — make_counter's length runs
    # along Y, so the slabs sat in the air beyond its ends)
    for si in range(4):
        yy = cy - 0.8775 + si * 0.585
        make_box(f"CounterSlab_{si}", (cx-0.515, yy, 0.60), (0.03, 0.18, 0.26), HERO_COLS[si % len(HERO_COLS)])
        make_box(f"CounterSlab_{si}_Tag", (cx-0.532, yy, 0.705), (0.006, 0.15, 0.036), P.PAPER)
        make_box(f"CounterSlab_{si}_Ledge", (cx-0.525, yy, 0.46), (0.05, 0.22, 0.02), tone(lilac, 0.6))
    # ── what lies on it: a stack of paper bags, tape, pens, the card reader
    for q in range(4):
        make_rot_box(f"Counter_Bags_Stock_{q}", (cx + 0.26, cy - 0.93, top_z + 0.008 + q * 0.014), (0.20, 0.30, 0.013), tone((0.74, 0.60, 0.42, 1.0), 0.92 + 0.05 * q), yaw=0.05 * (q - 1.5))
    make_chamfer_box("Counter_Tape_Body", (cx + 0.02, cy - 1.02, top_z + 0.035), (0.16, 0.065, 0.07), (0.16, 0.16, 0.18, 1.0), chamfer=0.015)
    make_cyl("Counter_Tape_Roll", (cx + 0.01, cy - 1.02, top_z + 0.075), 0.036, 0.024, (0.88, 0.86, 0.76, 1.0), axis='Y', segments=14)
    make_lathe("Counter_PenCup", (cx - 0.12, cy - 0.86, top_z), [(0.0, 0.0), (0.040, 0.0), (0.042, 0.10), (0.034, 0.10), (0.034, 0.02), (0.0, 0.02)], (0.30, 0.50, 0.52, 1.0), segments=12)
    for q, c in enumerate(((0.14, 0.16, 0.30, 1.0), (0.70, 0.18, 0.16, 1.0), (0.12, 0.12, 0.12, 1.0))):
        make_tube(f"Counter_Pens_Stock_{q}", [(cx - 0.12 + 0.012 * (q - 1), cy - 0.86, top_z + 0.03), (cx - 0.12 + 0.032 * (q - 1), cy - 0.86 + 0.012 * (q % 2), top_z + 0.165)], 0.008, c, segments=5)
    make_prism("Counter_CardReader", (cx - 0.30, cy - 0.78, top_z), [(-0.07, 0.0), (0.07, 0.0), (0.07, 0.07), (-0.07, 0.025)], 0.09, (0.22, 0.23, 0.26, 1.0), axis='X')
    # ── what is under it, in the staff side's bays
    for q in range(3):
        bx(f"Register_Bays_Stock_Bags{q}", xe - 0.36, xe - 0.08, y0 + 0.10, y0 + 0.62, 0.57 + q * 0.075, 0.57 + q * 0.075 + 0.066, tone((0.74, 0.60, 0.42, 1.0), 0.86 + 0.10 * (q % 2)))
    for q in range(5):
        c = (0.92, 0.91, 0.88, 1.0) if q % 2 else (0.80, 0.84, 0.88, 1.0)
        bx(f"Register_Bays_Stock_Boards{q}", xe - 0.32, xe - 0.06, y0 + 0.12 + q * 0.10, y0 + 0.20 + q * 0.10, 0.10, 0.38 + 0.02 * (q % 3), c)
    # "The list is in the binder under the register" (ch12)
    make_rot_box("Register_Binder", (xe - 0.20, cy + 0.26, 0.60), (0.29, 0.08, 0.06), (0.20, 0.28, 0.46, 1.0), yaw=0.0)
    make_rot_box("Register_Binder_B", (xe - 0.22, cy + 0.26, 0.66), (0.27, 0.075, 0.055), (0.62, 0.26, 0.22, 1.0), yaw=0.03)
    for q in range(4):
        bx(f"Register_Bays_Stock_Rolls{q}", xe - 0.30 + 0.085 * (q % 2), xe - 0.225 + 0.085 * (q % 2), cy - 0.34 + 0.09 * (q // 2), cy - 0.265 + 0.09 * (q // 2), 0.10, 0.19, (0.94, 0.93, 0.90, 1.0))
    bx("Register_Bays_Stock_Tin", xe - 0.30, xe - 0.08, cy + 0.02, cy + 0.34, 0.10, 0.22, (0.34, 0.42, 0.40, 1.0)); bx("Register_Bays_Stock_TinLid", xe - 0.31, xe - 0.07, cy + 0.01, cy + 0.35, 0.22, 0.245, (0.28, 0.35, 0.34, 1.0))

def build_rack():
    # the first spinner, in the back west corner
    spinner("Spinner", -ROOM_W/2.0 + 1.1, ROOM_D - 1.3, 0)


def wall_picture(N, at, faces, w, h, field, shapes, frame=None, lead="Body"):
    """a poster or a framed print on a wall: a sheet with a white margin, a
    field of one colour and a few big flat shapes standing 3 mm off each other,
    all closed. `at` the middle, on the wall's face; `faces` the way it looks.
    shapes: (points, layer, colour), points in metres from the middle, right
    and up as one stands in front of it, counter-clockwise."""
    (rx, ry), (nx, ny) = {"S": ((1, 0), (0, -1)), "N": ((-1, 0), (0, 1)), "E": ((0, 1), (1, 0)), "W": ((0, -1), (-1, 0))}[faces]
    def slab(nm, pts, d0, d1, col):
        n = len(pts)
        V = [(at[0] + rx * u + nx * d, at[1] + ry * u + ny * d, at[2] + v) for d in (d1, d0) for u, v in pts]
        make_mesh(nm, V, [list(range(n)), list(range(n, 2 * n))[::-1]] + [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)], col)
    box = lambda a_, b_: [(-a_, -b_), (a_, -b_), (a_, b_), (-a_, b_)]
    d = 0.006
    if frame:
        slab(f"{N}_Frame", box(w / 2 + 0.035, h / 2 + 0.035), 0.0, 0.030, frame); d = 0.036
    slab(f"{N}_{lead}", box(w / 2, h / 2), 0.0, d, (0.93, 0.91, 0.85, 1.0))
    slab(f"{N}_Field", box(w / 2 - 0.03, h / 2 - 0.03), d, d + 0.003, field)
    for k, (pts, layer, col) in enumerate(shapes):
        slab(f"{N}_Art_Stock_{k}", pts, d + 0.003 * layer, d + 0.003 * layer + 0.003, col)


def oval(u, v, r, rv=None, n=20, a0=0.0, a1=360.0, tilt=0.0):
    """points round an oval, or round a part of it, turned by `tilt` degrees"""
    rv = r if rv is None else rv
    full = abs(a1 - a0) >= 360.0
    ct, st = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    out = []
    for k in range(n if full else n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n)
        x, y = r * math.cos(a), rv * math.sin(a)
        out.append((u + x * ct - y * st, v + x * st + y * ct))
    return out


def build_posters():
    """THE POSTERS, no two alike (2026-12-24: the painter hung the same one
    three times: "multiple galactus posters"). They came from the shared
    helper, which had drawn three of the five as the same striped show bill.
    Each now has one big shape of its own on a colour of its own; none is
    anybody's character, none has a word on it."""
    CREAM, INK = (0.95, 0.90, 0.76, 1.0), (0.09, 0.08, 0.12, 1.0)
    W, E = -ROOM_W / 2.0 + 0.10, ROOM_W / 2.0 - 0.10
    # W, by the new arrivals: an orange planet with a wide ring, on deep teal
    ORANGE, RING = (0.93, 0.52, 0.20, 1.0), (0.97, 0.86, 0.60, 1.0)
    wall_picture("Poster_W_0", (W, 7.0, 1.62), "E", 0.60, 0.80, (0.06, 0.28, 0.32, 1.0), [
        (oval(0.0, 0.03, 0.235, 0.075, 28, tilt=18.0), 1, RING), (oval(0.0, 0.03, 0.185, 0.047, 28, tilt=18.0), 2, (0.06, 0.28, 0.32, 1.0)),
        (oval(0.0, 0.03, 0.135), 3, ORANGE), (oval(0.0, 0.03, 0.235, 0.075, 16, 188.0, 352.0, tilt=18.0) + oval(0.0, 0.03, 0.185, 0.047, 16, 188.0, 352.0, tilt=18.0)[::-1], 4, RING)]
        + [(oval(u, v, r, n=8), 1, CREAM) for u, v, r in ((-0.17, 0.29, 0.013), (0.13, 0.31, 0.010), (0.19, -0.22, 0.013), (-0.12, -0.27, 0.016), (0.03, -0.32, 0.009), (-0.21, 0.13, 0.009))])
    # W, over the trades: a red rocket going up past a cream moon, on night blue
    RED = (0.82, 0.20, 0.16, 1.0)
    wall_picture("Poster_W_1", (W, 11.2, 1.65), "E", 0.60, 0.80, (0.13, 0.17, 0.42, 1.0), [
        (oval(-0.06, 0.12, 0.185), 1, CREAM),
        ([(-0.045, -0.10), (-0.13, -0.25), (-0.13, -0.17), (-0.055, 0.02)][::-1], 2, tone(RED, 0.7)), ([(0.045, -0.10), (0.13, -0.25), (0.13, -0.17), (0.055, 0.02)], 2, tone(RED, 0.7)),
        ([(-0.045, -0.18), (0.045, -0.18), (0.068, -0.02), (0.060, 0.14), (0.030, 0.25), (0.0, 0.31), (-0.030, 0.25), (-0.060, 0.14), (-0.068, -0.02)], 3, RED),
        (oval(0.0, 0.10, 0.030, n=12), 4, (0.60, 0.82, 0.88, 1.0)), ([(-0.045, -0.19), (0.0, -0.35), (0.045, -0.19)], 3, (0.97, 0.74, 0.24, 1.0))])
    # W, the back corner: a black city with lit windows under a big white moon, on violet red
    town = [(-0.27, 0.05), (-0.18, 0.13), (-0.10, -0.02), (-0.02, 0.21), (0.07, 0.03), (0.15, 0.10), (0.27, -0.05)]
    sky, x = [(-0.27, -0.37), (0.27, -0.37)], 0.27
    for (u0, _v), (_u, v) in zip(town[-2::-1], town[:0:-1]):
        sky += [(x, v - 0.06), (u0, v - 0.06)]; x = u0
    wall_picture("Poster_W_2", (W, 13.4, 1.62), "E", 0.60, 0.80, (0.62, 0.16, 0.34, 1.0),
        [(oval(0.09, 0.17, 0.155), 1, CREAM), (sky, 2, INK)] + [([(u, v), (u + 0.026, v), (u + 0.026, v + 0.036), (u, v + 0.036)], 3, (0.98, 0.80, 0.30, 1.0)) for u, v in ((-0.235, -0.03), (-0.235, -0.18), (-0.155, -0.12), (-0.155, -0.27), (-0.075, 0.06), (-0.075, -0.09), (-0.075, -0.24), (0.005, -0.14), (0.005, -0.29), (0.095, -0.03), (0.095, -0.19), (0.195, -0.17), (0.195, -0.30))])
    # E, by the counter: a square green robot's head with one round eye, on pink
    GREEN = (0.22, 0.50, 0.36, 1.0)
    wall_picture("Poster_E_0", (E, 6.6, 1.62), "W", 0.60, 0.80, (0.92, 0.55, 0.60, 1.0), [
        ([(-0.115, 0.17), (-0.090, 0.17), (-0.135, 0.30), (-0.160, 0.30)], 1, INK), ([(0.090, 0.17), (0.115, 0.17), (0.160, 0.30), (0.135, 0.30)], 1, INK), (oval(-0.147, 0.305, 0.026, n=10), 2, (0.96, 0.80, 0.30, 1.0)), (oval(0.147, 0.305, 0.026, n=10), 2, (0.96, 0.80, 0.30, 1.0)),
        ([(-0.27, -0.37), (0.27, -0.37), (0.20, -0.22), (-0.20, -0.22)], 1, tone(GREEN, 0.7)), ([(-0.19, -0.20), (0.19, -0.20), (0.19, 0.14), (0.15, 0.18), (-0.15, 0.18), (-0.19, 0.14)], 1, GREEN),
        (oval(0.0, 0.05, 0.092), 2, CREAM), (oval(0.0, 0.05, 0.045, n=14), 3, INK)]
        + [([(-0.12 + 0.052 * k, -0.155), (-0.088 + 0.052 * k, -0.155), (-0.088 + 0.052 * k, -0.095), (-0.12 + 0.052 * k, -0.095)], 2, INK) for k in range(5)])
    # E, next to it: three black hills and a flying saucer with its beam, on yellow
    wall_picture("Poster_E_1", (E, 7.3, 1.62), "W", 0.60, 0.80, (0.93, 0.74, 0.26, 1.0), [
        ([(-0.045, 0.14), (-0.17, -0.24), (0.13, -0.24), (0.045, 0.14)], 1, (0.99, 0.93, 0.70, 1.0)),
        ([(-0.27, -0.37), (0.27, -0.37), (0.27, -0.16), (0.16, -0.23), (0.03, -0.13), (-0.10, -0.24), (-0.20, -0.15), (-0.27, -0.21)], 2, INK),
        (oval(0.0, 0.22, 0.075, 0.075, 12, 0.0, 180.0), 1, (0.56, 0.78, 0.82, 1.0)), (oval(0.0, 0.18, 0.205, 0.050, 24), 2, (0.40, 0.42, 0.48, 1.0))]
        + [(oval(-0.13 + 0.065 * k, 0.172, 0.013, n=8), 3, RED) for k in range(5)])


def build_window():
    # Front display window on the SW south-wall segment.
    # anchored on the wall's room face, built toward the room (2026-09-23: the glass was inside the wall)
    make_window("Win_S", (-3.0, 0.10, 1.55), width=2.60, height=1.50, room_dir=+1, see_through=True, trim=False)   # a shopfront: the riser stands in it
    drop("Win_S_Glint")                     # two slivers of white hanging in front of the mullions
    # draft 7: the pane itself, behind the paint: the mural is painted ON something
    make_box("Win_S_Glass", (-3.0, 0.084, 1.55), (2.60, 0.008, 1.50), (0.72, 0.80, 0.84, 0.14))
    # Window display: a low riser with two statues + a hero poster behind
    make_box("WinRiser", (-3.0, 0.35, 0.54), (2.0, 0.50, 0.48), COL_WOOD)
    # draft 7: it hung 30 cm over the floor: a plinth under it, a face board and a top
    bx("WinRiser_Plinth", -3.94, -2.06, 0.11, 0.54, 0.0, 0.30, tone(COL_WOOD, 0.60))
    make_chamfer_box("WinRiser_Top", (-3.0, 0.355, 0.79), (2.06, 0.53, 0.02), tone(COL_WOOD, 1.15), chamfer=0.004)
    for k in range(3):
        bx(f"WinRiser_Panel_Stock_{k}", -3.94 + k * 0.64, -3.94 + k * 0.64 + 0.60, 0.60, 0.612, 0.36, 0.72, tone(COL_WOOD, 0.84))
    for si in range(2):
        make_mini_statue(f"WinStatue_{si}", (-3.5+si*1.0, 0.35, 0.80), h=0.42,
                         body_col=HERO_COLS[si], accent_col=HERO_COLS[si+2])
    # (pass 542) the hero poster (Hero Studio's picture, 1.6 x 0.9) is taped in
    # the EAST display window, above the graphic novels and west of the pull
    # list card: taped over this window it hid the painted Galactus. The
    # roster's apply centre moved with it.
    # draft 7: it was a blank blue board, the largest one in the room. The
    # stand-in under the game's own picture: three small people in space suits
    # on the red rim of a moon, a huge pale green planet rising behind them.
    SUIT = (0.95, 0.93, 0.88, 1.0)
    people = []
    for u, k in ((-0.30, 1.0), (-0.13, 0.86), (0.10, 1.06)):
        v = -0.235 + 0.02 * (u > 0)
        people += [([(u - 0.034 * k, v), (u - 0.008 * k, v), (u, v + 0.075 * k), (u + 0.008 * k, v), (u + 0.034 * k, v), (u + 0.040 * k, v + 0.165 * k), (u - 0.040 * k, v + 0.165 * k)], 4, SUIT),
                   (oval(u, v + 0.200 * k, 0.040 * k, n=12), 4, SUIT), (oval(u + 0.006, v + 0.202 * k, 0.024 * k, n=10), 5, (0.94, 0.62, 0.20, 1.0))]
    wall_picture("WinPoster", (2.75, 0.118, 1.75), "N", 1.60, 0.90, HERO_COLS[1], [
        (oval(0.20, -0.05, 0.36, n=32), 1, (0.66, 0.84, 0.66, 1.0)), (oval(0.20, -0.05, 0.36, n=18, a0=200.0, a1=340.0) + oval(0.20, 0.03, 0.34, 0.33, n=18, a0=205.0, a1=335.0)[::-1], 2, (0.44, 0.66, 0.52, 1.0)),
        ([(-0.77, -0.42), (0.77, -0.42), (0.77, -0.33), (0.45, -0.25), (0.05, -0.205), (-0.35, -0.225), (-0.77, -0.33)], 3, (0.74, 0.26, 0.18, 1.0)),
        (oval(-0.52, 0.24, 0.045, n=12), 1, SUIT), (oval(-0.34, 0.34, 0.012, n=8), 1, SUIT), (oval(-0.62, 0.02, 0.012, n=8), 1, SUIT), (oval(-0.12, 0.28, 0.010, n=8), 1, SUIT), (oval(0.66, 0.31, 0.014, n=8), 1, SUIT)] + people, lead="Sheet")


# where the feet go: door -> the counter's face; door -> down the floor ->
# the back issues -> the office door; the spur to the new arrivals; the staff
# lane behind the counter and Rick's stool; the lanes between the bins
WORN = (([(0.45, 0.2), (0.6, 2.4), (2.1, 3.9)], 0.62), ([(0.6, 2.4), (0.6, 7.0), (2.6, 8.2), (2.7, 13.6), (3.6, 15.7)], 0.55),
        ([(0.6, 6.9), (-3.4, 6.9), (-3.9, 4.8)], 0.45), ([(4.1, 2.6), (4.15, 5.6)], 0.42), ([(2.4, 9.35), (-3.2, 9.35)], 0.42),
        ([(2.4, 11.25), (-3.2, 11.25)], 0.42), ([(0.6, 7.0), (-3.6, 7.4), (-4.0, 9.6)], 0.40))


def _worn(x, y):
    """0 a floor as it was laid .. 1 walked to the grey, its edge uneven"""
    best = 0.0
    for path, w in WORN:
        for (ax, ay), (bx_, by_) in zip(path, path[1:]):
            dx, dy = bx_ - ax, by_ - ay
            t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
            d = math.hypot(x - ax - t * dx, y - ay - t * dy)
            k = 1.0 - d / (w * (0.85 + 0.45 * rnd(round(x * 4), round(y * 4))))
            best = max(best, k)
    return max(0.0, min(1.0, best * 1.6))


def build_floor_tiles():
    """The checkerboard, one mesh (draft 7). It was eighty separate metre-square
    plates with the wear laid over them as hard black and grey boards; the
    tiles are half a metre now and the wear is IN them: the lanes people walk
    are paler and greyer with a soft uneven edge, dirt darkens the feet of the
    walls, one tile in eleven is a shade off."""
    A, B, GREY = (0.33, 0.29, 0.34, 1.0), (0.20, 0.165, 0.24, 1.0), (0.47, 0.44, 0.46, 1.0)
    c = 0.25
    nx, ny = int(round((ROOM_W - 0.2) / c)) + 1, int(round((ROOM_D - 0.2) / c)) + 1
    xs = [-ROOM_W / 2.0 + 0.1 + (ROOM_W - 0.2) * i / (nx - 1) for i in range(nx)]
    ys = [0.1 + (ROOM_D - 0.2) * j / (ny - 1) for j in range(ny)]
    verts, faces, cols = [], [], []
    for j in range(ny - 1):
        for i in range(nx - 1):
            q = len(verts)
            verts += [(xs[i], ys[j], 0.007), (xs[i + 1], ys[j], 0.007), (xs[i + 1], ys[j + 1], 0.007), (xs[i], ys[j + 1], 0.007)]
            faces.append([q, q + 1, q + 2, q + 3])
            ti, tj = int((xs[i] + 5.0) / 0.5 + 0.01), int(ys[j] / 0.5 + 0.01)
            base = tone(A if (ti + tj) % 2 else B, 0.93 + 0.10 * rnd(ti, tj) - (0.10 if rnd(ti, tj, 3) < 0.09 else 0.0))
            for x, y, _z in verts[-4:]:
                w = _worn(x, y)
                edge = min(x + 4.9, 4.9 - x, y - 0.1, 15.9 - y)
                k = 1.0 - 0.28 * max(0.0, 1.0 - edge / 0.45) * (0.6 + 0.4 * rnd(round(x * 4), round(y * 4), 2))
                cols.append(tone(blend(base, GREY, 0.42 * w), k))
    o = make_mesh("Tile_Floor", verts, faces, A, center=(0.0, ROOM_D / 2.0, -5.0))
    if o is not None and bpy is not None:
        layer = colour_layer(o.data)
        for p in o.data.polygons:
            for li, vi in zip(p.loop_indices, p.vertices):
                layer.data[li].color = cols[vi]
    # the threshold in the doorway, a worn aluminium saddle
    make_prism("Front_Threshold", (0.0, 0.0, 0.0), [(-0.13, 0.0), (0.13, 0.0), (0.09, 0.018), (-0.09, 0.018)], 1.98, (0.52, 0.52, 0.52, 1.0), axis='X')
    # the mat inside the door
    make_box("Front_Mat_Edge", (0.42, 0.98, 0.014), (1.30, 0.92, 0.012), (0.10, 0.10, 0.11, 1.0))
    make_box("Front_Mat", (0.42, 0.98, 0.018), (1.18, 0.80, 0.014), (0.22, 0.19, 0.22, 1.0))
    for k in range(9):
        bx(f"Front_Mat_Rib_Stock_{k}", -0.15, 0.99, 0.61 + k * 0.089, 0.65 + k * 0.089, 0.024, 0.030, (0.16, 0.14, 0.16, 1.0))


def build_banner():
    # the hanging COSMIC COMICS banner, lettered on both faces (draft 7: two
    # hairline cables and a blank strip on its back)
    cy, cz, bg = 7.0, CEIL - 0.42, (0.52, 0.26, 0.62, 1.0)
    for cs in (-1, 1):
        make_tube(f"Banner_Cable_{cs:+d}", [(cs * 1.44, cy, CEIL), (cs * 1.44, cy, cz + 0.20)], 0.012, P.METAL_STEEL, segments=6)
    make_chamfer_box("Banner_BG", (0.0, cy, cz), (3.60, 0.04, 0.44), bg, chamfer=0.008)
    for sg in (-1, 1):
        make_box("Banner_TextStrip" + ("" if sg > 0 else "_S"), (0.0, cy + sg * 0.024, cz), (3.36, 0.010, 0.32), tone(bg, 0.62))
        lettering("Banner_Letters_" + ("N" if sg > 0 else "S"), "COSMIC COMICS", (0.0, cy + sg * 0.034, cz), 0.20, "N" if sg > 0 else "S", (0.97, 0.93, 0.80, 1.0), thick=0.014)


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

def fig(N, at, h, body, accent):
    """a four-inch figure: enough to read as one on a card"""
    x, y, z = at
    for sg in (-1, 1):
        bx(N + f"l{sg:+d}", x - 0.012, x + 0.012, y + sg * 0.017 - 0.011, y + sg * 0.017 + 0.011, z, z + h * 0.46, body)
        bx(N + f"a{sg:+d}", x - 0.010, x + 0.010, y + sg * 0.043 - 0.009, y + sg * 0.043 + 0.009, z + h * (0.40 if sg > 0 else 0.62), z + h * (0.78 if sg > 0 else 1.02), body)
    make_prism(N + "t", (x, y, z + h * 0.60), [(-0.022, -h * 0.15), (0.022, -h * 0.15), (0.036, h * 0.18), (-0.036, h * 0.18)], 0.028, accent, axis='X')
    make_blob(N + "h", (x, y, z + h * 0.90), 0.021, (0.74, 0.58, 0.48, 1.0), noise=0.0, rings=4, segments=7, squash=1.15)


def build_standee(x, y, yaw):
    """a life-size cardboard cut-out of a caped nobody, on its easel foot"""
    c, s_ = math.cos(yaw), math.sin(yaw)          # yaw: the way it looks, from +x round to +y
    def P_(u, d):                                  # u across it, d out of its face
        return (x - s_ * u + c * d, y + c * u + s_ * d)
    def layer(nm, pts, d, col, th=0.02):
        n = len(pts); V = [(*P_(u, d), z) for u, z in pts] + [(*P_(u, d + th), z) for u, z in pts]
        F = [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
        make_mesh(nm, V, F, col)
    outline = [(-0.22, 0.04), (0.22, 0.04), (0.24, 0.50), (0.30, 0.95), (0.33, 1.30), (0.25, 1.52), (0.12, 1.60), (0.13, 1.80), (0.06, 1.90), (-0.06, 1.90), (-0.13, 1.80), (-0.12, 1.60), (-0.25, 1.52), (-0.33, 1.30), (-0.30, 0.95), (-0.24, 0.50)]
    layer("Standee_Board", outline, 0.0, COL_ACCENT)
    layer("Standee_Cape", [(-0.18, 0.12), (0.18, 0.12), (0.26, 0.95), (0.22, 1.48), (-0.22, 1.48), (-0.26, 0.95)], 0.020, (0.52, 0.18, 0.22, 1.0), 0.010)
    for sg in (-1, 1):
        q = [(sg * 0.02, 0.86), (sg * 0.02 + sg * 0.115, 0.86), (sg * 0.155, 0.10), (sg * 0.05, 0.10)]
        layer(f"Standee_Leg_{sg:+d}", q if sg > 0 else q[::-1], 0.030, (0.24, 0.32, 0.56, 1.0), 0.010)
        q = [(sg * 0.165, 1.44), (sg * 0.225, 1.38), (sg * 0.275, 1.12), (sg * 0.13, 0.94), (sg * 0.12, 1.00), (sg * 0.205, 1.14)]
        layer(f"Standee_Arm_{sg:+d}", q if sg > 0 else q[::-1], 0.042, (0.24, 0.32, 0.56, 1.0), 0.010)
    layer("Standee_Chest", [(-0.12, 0.86), (0.12, 0.86), (0.175, 1.42), (0.09, 1.50), (-0.09, 1.50), (-0.175, 1.42)], 0.030, (0.28, 0.38, 0.64, 1.0), 0.012)
    layer("Standee_Mark", [(-0.06, 1.24), (0.0, 1.16), (0.06, 1.24), (0.0, 1.36)], 0.042, (0.92, 0.80, 0.36, 1.0), 0.008)
    layer("Standee_Belt", [(-0.13, 0.84), (0.13, 0.84), (0.13, 0.91), (-0.13, 0.91)], 0.042, (0.92, 0.80, 0.36, 1.0), 0.008)
    layer("Standee_Head", [(-0.075, 1.60), (0.0, 1.55), (0.075, 1.60), (0.085, 1.74), (0.045, 1.83), (-0.045, 1.83), (-0.085, 1.74)], 0.030, (0.74, 0.58, 0.48, 1.0), 0.012)
    layer("Standee_Mask", [(-0.085, 1.69), (0.085, 1.69), (0.088, 1.76), (0.045, 1.835), (-0.045, 1.835), (-0.088, 1.76)], 0.042, (0.24, 0.32, 0.56, 1.0), 0.008)
    fx, fy = P_(0.0, -0.13)
    make_rot_box("Standee_Foot", (*P_(0.0, 0.0), 0.02), (0.36, 0.52, 0.04), (0.30, 0.22, 0.14, 1.0), yaw=yaw)
    make_rot_box("Standee_Easel", (fx, fy, 0.52), (0.03, 0.18, 1.02), (0.56, 0.46, 0.32, 1.0), yaw=yaw, pitch=0.24)


def build_dressing():
    """Comic-shop flavour: a glass display case of graded slabs beside
    the register, an action-figure pegwall on the east wall, a cardboard
    standee, and a stool behind the counter."""
    # Glass display case beside the register
    # draft 6: the case continues the counter's line north (it stood in the floor)
    dx, dy = ROOM_W/4.0 + CDX, 6.5 + CDY + 1.92
    make_chamfer_box("Case_Body", (dx, dy, 0.49), (0.60, 1.20, 0.82), COL_WOOD, chamfer=0.01)
    bx("Case_Kick", dx - 0.27, dx + 0.27, dy - 0.57, dy + 0.57, 0.0, 0.08, tone(COL_WOOD, 0.5))
    for sg in (-1, 1):
        for k in range(2):
            bx(f"Case_Panel_Stock_{sg:+d}{k}", dx + sg * 0.300, dx + sg * 0.314, dy - 0.56 + k * 0.57, dy - 0.01 + k * 0.57, 0.16, 0.82, tone(COL_WOOD, 0.84))
        bx(f"Case_Panel_Stock_End{sg:+d}", dx - 0.24, dx + 0.24, dy + sg * 0.600, dy + sg * 0.612, 0.16, 0.82, tone(COL_WOOD, 0.84))
    make_box("Case_Glass", (dx, dy, 1.06), (0.56, 1.16, 0.31), (0.80, 0.88, 0.94, 0.10))
    for ex in (-1, 1):
        for ey in (-1, 1):
            bx(f"Case_Frame_Stock_P{ex}{ey}", dx + ex * 0.29 - 0.0125, dx + ex * 0.29 + 0.0125, dy + ey * 0.59 - 0.0125, dy + ey * 0.59 + 0.0125, 0.90, 1.22, P.METAL_STEEL)
        bx(f"Case_Frame_Stock_L{ex}", dx + ex * 0.29 - 0.0125, dx + ex * 0.29 + 0.0125, dy - 0.60, dy + 0.60, 1.21, 1.235, P.METAL_STEEL)
        bx(f"Case_Frame_Stock_S{ex}", dx - 0.30, dx + 0.30, dy + ex * 0.59 - 0.0125, dy + ex * 0.59 + 0.0125, 1.21, 1.235, P.METAL_STEEL)
    make_box("Case_Felt", (dx, dy, 0.906), (0.54, 1.14, 0.012), (0.16, 0.12, 0.20, 1.0))
    for gi in range(5):
        make_rot_box(f"Case_Slab_{gi}", (dx, dy-0.46+gi*0.23, 0.985), (0.30, 0.20, 0.025), P.SNACK_TINTS[gi % len(P.SNACK_TINTS)], roll=0.62)
        make_rot_box(f"Case_Slab_{gi}_Tag", (dx, dy-0.46+gi*0.23+0.062, 1.040), (0.28, 0.045, 0.027), P.PAPER, roll=0.62)
        bx(f"Case_Slab_Rest_Stock_{gi}", dx - 0.12, dx + 0.12, dy-0.46+gi*0.23 + 0.03, dy-0.46+gi*0.23 + 0.05, 0.91, 1.0, (0.10, 0.09, 0.12, 1.0))
    # Action-figure pegwall, east wall (blister cards + figure bodies)
    # draft 7: a pegboard behind them, the figures standing in their blisters:
    # they were cylinders lying on their sides, sticking out of the cards
    bx("PegWall_Board", ROOM_W/2.0 - 0.112, ROOM_W/2.0 - 0.10, ROOM_D - 2.06, ROOM_D - 0.80, 0.98, 2.44, (0.58, 0.50, 0.40, 1.0))
    for r in range(3):
        for c in range(4):
            px = ROOM_W/2.0 - 0.10; py = ROOM_D - 1.85 + c * 0.30; pz = 1.2 + r * 0.5   # draft 6: over the back longboxes (it hung behind the counter), clear of the corner CRT
            make_box(f"Peg_{r}_{c}_Card", (px - 0.024, py, pz), (0.024, 0.22, 0.32), HERO_COLS[(r * 4 + c) % 6] if (r + c) % 2 else (0.86, 0.78, 0.42, 1.0))
            fig(f"PegWall_Figs_Stock_{r}{c}", (px - 0.075, py, pz - 0.125), 0.20, P.SNACK_TINTS[(r + c) % len(P.SNACK_TINTS)], HERO_COLS[(r + 2 * c) % 6])
            bx(f"PegWall_Figs_Stock_{r}{c}T", px - 0.105, px - 0.036, py - 0.07, py + 0.07, pz - 0.145, pz - 0.125, (0.90, 0.90, 0.88, 1.0))
            bx(f"PegWall_Figs_Stock_{r}{c}B", px - 0.040, px - 0.036, py - 0.09, py + 0.09, pz + 0.095, pz + 0.14, (0.96, 0.94, 0.88, 1.0))
    # Cardboard standee in the front SW corner, facing the door (2026-09-30:
    # in the SE corner it stood 0.9 m in front of the establish's lens, a
    # purple slab across a third of the frame; from the SW it reads as
    # the shop's, small and far on the frame's left)
    # draft 7: a cut-out figure turned to the door; it was a purple board seen edge-on
    build_standee(-ROOM_W/2.0 + 0.62, 0.82, 1.15)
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
    # draft 7: OPAQUE. The paint had an alpha of 0.8, so the game and the splat
    # tool took it for glass: the painter's Galactus landed on whatever stood
    # behind the window. The shapes, their places and colours are as they were.
    PURPLE = (0.44, 0.24, 0.58, 1.0)
    PURPLE_DK = (0.30, 0.14, 0.42, 1.0)
    BLUE = (0.26, 0.38, 0.70, 1.0)
    FACE = (0.70, 0.56, 0.74, 1.0)
    INK = (0.10, 0.06, 0.14, 1.0)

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
    coat("Nose", 3, 0.0, 1.71, 0.018, 0.08, (0.56, 0.42, 0.60, 1.0))


def case_of_spines(N, xb, sg, y0, y1, h, dp, shelves, wood, seed, vol=0.205, faces=0.12):
    """a bookcase on an E/W wall: xb its back, sg the way it looks (+1 east), full of thin books"""
    f = lambda d: xb + sg * d
    hid = {'-Z', '-X' if sg > 0 else '+X'}       # a book's foot and its back are never seen
    def b(nm, d0, d1, a, c, z0, z1, col):
        bx(nm, min(f(d0), f(d1)), max(f(d0), f(d1)), a, c, z0, z1, col, **({"open_faces": hid} if "_Books_" in nm else {}))
    W = f"{N}_Case_Stock_"
    b(W + "Plinth", 0.0, dp - 0.03, y0, y1, 0.0, 0.10, tone(wood, 0.6))
    n_up = max(1, int(round((y1 - y0) / 1.5)))
    for k in range(n_up + 1):
        yy = y0 + (y1 - y0) * k / n_up
        a, c = (yy, yy + 0.03) if k == 0 else ((yy - 0.03, yy) if k == n_up else (yy - 0.012, yy + 0.012))
        b(W + f"Up{k}", 0.0, dp, a, c, 0.10, h, wood)
    b(W + "Top", 0.0, dp + 0.02, y0 - 0.01, y1 + 0.01, h - 0.03, h + 0.02, tone(wood, 1.1))
    b(W + "Head", dp - 0.02, dp, y0 + 0.03, y1 - 0.03, h - 0.11, h - 0.03, tone(wood, 0.9))
    step = (h - 0.13 - 0.10) / shelves
    for r in range(shelves):
        z = 0.10 + r * step
        b(W + f"Shelf{r}", 0.0, dp - 0.02, y0 + 0.02, y1 - 0.02, z, z + 0.022, wood)
        for k in range(n_up):
            u, e = y0 + (y1 - y0) * k / n_up + 0.03, y0 + (y1 - y0) * (k + 1) / n_up - 0.03
            run = 0
            while u < e - 0.02:
                q = int((u - y0) * 1000)
                if rnd(seed, r, k, run) < faces and u + 0.15 < e:      # one turned face out
                    c = STOCK_COLS[int(rnd(seed, r, k, run, 1) * len(STOCK_COLS)) % len(STOCK_COLS)]
                    b(f"{N}_Books_Stock_{r}_{k}_{q}", dp - 0.075, dp - 0.050, u, u + 0.135, z + 0.022, z + 0.022 + vol, c)
                    b(f"{N}_Books_Stock_{r}_{k}_{q}t", dp - 0.050, dp - 0.046, u + 0.012, u + 0.123, z + 0.022 + vol * 0.74, z + 0.022 + vol * 0.92, (0.95, 0.92, 0.84, 1.0))
                    b(f"{N}_Books_Stock_{r}_{k}_{q}b", 0.03, dp - 0.080, u, u + 0.135, z + 0.022, z + 0.022 + vol * 0.96, tone(BOARD, 0.8))
                    u += 0.150
                else:                                                   # a series, volume by volume
                    m = 5 + int(rnd(seed, r, k, run, 2) * 9)
                    c = STOCK_COLS[int(rnd(seed, r, k, run, 3) * len(STOCK_COLS)) % len(STOCK_COLS)] if rnd(seed, r, k, run, 4) > 0.30 else tone(BOARD, 0.95)
                    a0 = u
                    for v in range(m):
                        w = 0.036 + 0.010 * rnd(seed, r, k, run)
                        if u + w > e:
                            break
                        d1 = dp - 0.055 - 0.012 * rnd(seed, r, k, run, v)
                        b(f"{N}_Books_Stock_{r}_{k}_{int(u * 1000)}", 0.03, d1, u, u + w - 0.003, z + 0.022, z + 0.022 + vol * (0.985 + 0.015 * rnd(v, run)), tone(c, 0.90 + 0.16 * rnd(seed, run, v)))
                        u += w
                    if u - a0 > 0.06:                                   # the band across the run
                        b(f"{N}_Books_Stock_{r}_{k}_{q}band", dp - 0.075, dp - 0.050, a0, u - 0.003, z + 0.022 + vol * 0.14, z + 0.022 + vol * 0.27, (0.95, 0.93, 0.88, 1.0) if c[0] + c[1] + c[2] < 2.2 else (0.70, 0.24, 0.24, 1.0))
                run += 1
                if rnd(seed, r, k, run, 6) < 0.10:
                    u += 0.05                                           # a gap somebody bought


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
    glass = (0.70, 0.78, 0.84, 0.16)       # draft 7: clear (0.5 was a grey board)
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
              0.011, steel, segments=6)
    make_cyl("Door_Chain_Knob", (0.966, DY + 0.066, 1.255), 0.012, 0.02, steel, segments=8)
    make_box("Door_Chain_Slide", (LX1 - 0.075, YF + 0.006, 1.55), (0.13, 0.012, 0.034), steel)
    make_box("Door_Chain_Slide_Slot", (LX1 - 0.075, YF + 0.0125, 1.55), (0.10, 0.002, 0.010), bronze)
    # the OPEN / CLOSED card on its string, on the leaf's glass
    make_box("Open_Sign", (0.45, 0.055, 1.60), (0.30, 0.01, 0.20), (0.86, 0.82, 0.72, 1.0))
    make_box("Open_Sign_Text", (0.45, 0.06, 1.60), (0.22, 0.008, 0.09), (0.62, 0.20, 0.16, 1.0))
    lettering("Open_Sign_Text_Words", "OPEN", (0.45, 0.0665, 1.60), 0.060, "N", (0.95, 0.92, 0.82, 1.0), thick=0.004)
    make_tube("Open_Sign_String", [(0.33, 0.052, 1.70), (0.45, 0.050, 1.80), (0.57, 0.052, 1.70)], 0.010, (0.90, 0.88, 0.80, 1.0), segments=5)
    make_cyl("Open_Sign_Hook", (0.45, 0.046, 1.80), 0.016, 0.012, (0.90, 0.90, 0.88, 1.0), segments=8, axis='Y')
    # The brass bell above the door (1994 estate sale), over the leaf
    make_box("Bell_Bracket", (lc, 0.16, 2.40), (0.04, 0.14, 0.04), (0.20, 0.19, 0.20, 1.0))
    make_lathe("Brass_Bell", (lc, 0.24, 2.30), [(0.055, 0.0), (0.05, 0.01), (0.035, 0.05), (0.02, 0.075), (0.012, 0.085), (0.0, 0.085)], brass, segments=10)
    make_cyl("Brass_Bell_Clapper", (lc, 0.24, 2.29), 0.008, 0.03, (0.30, 0.26, 0.18, 1.0), segments=5)
    # Back-office doorway + the one-way mirror beside it (N wall)
    # draft 7: casings on both faces and a lining through the wall, no bar
    # across the floor; the mirror is a real opening: from the shop a mirror,
    # from the office you look through it at the floor (its one face is drawn
    # from the shop's side only), as a one-way glass does
    for face, sg, nm, col in ((ROOM_D - 0.10, -1, "", wood), (ROOM_D + 0.13, 1, "_BO", (0.42, 0.32, 0.22, 1.0))):
        f0, f1 = sorted((face, face + sg * 0.03))
        for e, x0_ in (("JambA", 3.05), ("JambB", 4.06)):
            bx(f"Office_Doorframe{nm}_{e}", x0_, x0_ + 0.09, f0, f1, 0.0, 2.14, col)
        bx(f"Office_Doorframe{nm}_Head", 3.05, 4.15, f0, f1, 2.04, 2.15, col)
        fr = (0.30, 0.26, 0.22, 1.0)
        for e, a0, a1, z0, z1 in (("L", 1.42, 1.52, 1.20, 2.20), ("R", 2.58, 2.68, 1.20, 2.20), ("B", 1.52, 2.58, 1.20, 1.29), ("T", 1.52, 2.58, 2.11, 2.20)):
            bx(f"OneWay_Frame{nm}_{e}", a0, a1, f0 - (0.02 if sg < 0 else 0.0), f1 + (0.02 if sg > 0 else 0.0), z0, z1, fr)
    lin = tone(wood, 0.8)
    for e, x0_ in (("W", 3.125), ("E", 4.060)):
        bx(f"Office_Door_Lining_{e}", x0_, x0_ + 0.015, ROOM_D - 0.10, ROOM_D + 0.13, 0.0, 2.05, lin)
    bx("Office_Door_Lining_T", 3.125, 4.075, ROOM_D - 0.10, ROOM_D + 0.13, 2.035, 2.05, lin)
    bx("Office_Door_Saddle", 3.125, 4.075, ROOM_D - 0.11, ROOM_D + 0.14, 0.0, 0.012, (0.46, 0.36, 0.24, 1.0))
    make_mesh("OneWay_Mirror", [(1.50, ROOM_D - 0.09, 1.27), (2.60, ROOM_D - 0.09, 1.27), (2.60, ROOM_D - 0.09, 2.13), (1.50, ROOM_D - 0.09, 2.13)],
              [[0, 1, 2, 3]], (0.46, 0.52, 0.56, 1.0), center=(2.05, ROOM_D + 1.0, 1.70))
    # The small bench by the front window (Rick, 2018, for waiting kids)
    make_chamfer_box("Window_Bench", (-3.0, 1.05, 0.42), (1.60, 0.42, 0.06), wood)
    for lx in (-3.65, -2.35):
        make_chamfer_box(f"Window_Bench_Leg_{lx:.2f}", (lx, 1.05, 0.20), (0.08, 0.36, 0.40), (0.32, 0.22, 0.14, 1.0), chamfer=0.01)
    make_tube("Window_Bench_Stretcher", [(-3.65, 1.05, 0.12), (-2.35, 1.05, 0.12)], 0.014, (0.32, 0.22, 0.14, 1.0), segments=5)
    # (the shelf under the register is the counter's own now: build_register_counter)
    # the small waste bin ("the bag-and-board waste from the bin under the register")
    make_lathe("Register_Bin", (2.5 + CDX + 0.28, 6.5 + CDY + 0.80, 0.10), [(0.0, 0.0), (0.115, 0.0), (0.145, 0.36), (0.150, 0.36), (0.150, 0.375), (0.130, 0.375), (0.105, 0.03), (0.0, 0.03)], (0.34, 0.36, 0.38, 1.0), segments=16)
    for q in range(4):
        make_rot_box(f"Register_Bin_Waste_Stock_{q}", (2.5 + CDX + 0.28 + 0.05 * math.cos(q * 2.1), 6.5 + CDY + 0.80 + 0.05 * math.sin(q * 2.1), 0.42 + 0.02 * q), (0.12, 0.14, 0.016), (0.92, 0.91, 0.88, 1.0), yaw=q * 0.9, pitch=0.5 - 0.3 * q, roll=0.4)
    # The floor census sections (draft 6: each its own place down the 16 m —
    # "three at the new arrivals shelf, four at the back issues, two at the
    # manga wall, two at the Pokemon section, two at the YA section, one at
    # the small bench by the front window"): the MANGA WALL the length of the
    # east wall behind the counter's case, the YA shelf on the west wall, the
    # Pokemon endcap on the middle row's west end, the indie rack on the
    # front floor beside the new-arrivals wall
    MY0, MY1 = 8.0, 14.0
    mlen = MY1 - MY0
    # draft 7: spines. Runs of ten to twenty volumes of one series, a band of
    # white low on each, a book turned face out here and there; the case has
    # sides, a plinth and a cornice (it was blocks a hand wide on open planks)
    make_box("Manga_Wall", (4.885, (MY0 + MY1) / 2.0, 1.10), (0.03, mlen, 2.20), tone(wood, 0.8))
    case_of_spines("Manga", 4.87, -1, MY0, MY1, 2.20, 0.30, 7, wood, 11, vol=0.205)
    YY = 9.4
    make_box("YA_Shelf", (-4.885, YY, 0.90), (0.03, 1.80, 1.80), tone(wood, 0.8))
    case_of_spines("YA", -4.87, 1, YY - 0.90, YY + 0.90, 1.80, 0.32, 5, wood, 23, vol=0.225, faces=0.35)
    px_, py_ = ROWS[1][2] - ROWS[1][1] / 2.0 - 0.255, ROWS[1][0]
    # draft 7: a stand with shelves on its aisle side, stocked: card packs in
    # their trays, tins, and plush on the top shelf ("the one buying the
    # Pokemon plush for her grandson") — round soft animals, nobody's design.
    # It was a red block with a yellow lid.
    px_ -= 0.21                              # (with the row's body: draft 7 set that under its comics)
    red, yel = (0.72, 0.20, 0.20, 1.0), (0.94, 0.82, 0.24, 1.0)
    make_chamfer_box("Pokemon_Endcap", (px_ + 0.19, py_, 0.70), (0.07, 0.80, 1.40), red, chamfer=0.01)
    bx("Pokemon_Endcap_Print", px_ + 0.225, px_ + 0.233, py_ - 0.33, py_ + 0.33, 0.82, 1.34, tone(red, 1.25)); bx("Pokemon_Endcap_Print_B", px_ + 0.233, px_ + 0.239, py_ - 0.33, py_ + 0.33, 1.02, 1.12, yel)
    bx("Pokemon_Frame_Stock_Base", px_ - 0.225, px_ + 0.155, py_ - 0.40, py_ + 0.40, 0.0, 0.14, tone(red, 0.7))
    for sg in (-1, 1):
        make_prism(f"Pokemon_Frame_Stock_Side{sg:+d}", (px_, py_ + sg * 0.385, 0.0), [(-0.225, 0.14), (0.155, 0.14), (0.155, 1.40), (0.02, 1.40), (-0.225, 0.62)], 0.03, red, axis='Y')
    make_chamfer_box("Pokemon_Topper", (px_ + 0.09, py_, 1.50), (0.26, 0.84, 0.20), yel, chamfer=0.02)
    bx("Pokemon_Topper_Band", px_ - 0.050, px_ - 0.038, py_ - 0.36, py_ + 0.36, 1.45, 1.55, (0.24, 0.36, 0.66, 1.0))
    for t, (zt, dp) in enumerate(((0.14, 0.36), (0.50, 0.36), (0.80, 0.28), (1.08, 0.21))):
        if t: bx(f"Pokemon_Frame_Stock_Shelf{t}", px_ + 0.155 - dp, px_ + 0.155, py_ - 0.37, py_ + 0.37, zt - 0.025, zt, tone(red, 0.8))
        xb = px_ + 0.155 - dp
        if t == 0:
            for q in range(2):
                y_ = py_ - 0.19 + q * 0.37
                make_blob(f"Pokemon_Plush_Stock_{q}b", (xb + 0.17, y_, zt + 0.115), 0.125, ((0.95, 0.82, 0.36, 1.0), (0.52, 0.72, 0.78, 1.0))[q], noise=0.03, rings=7, segments=10, squash=0.92)
                make_blob(f"Pokemon_Plush_Stock_{q}h", (xb + 0.12, y_, zt + 0.255), 0.085, ((0.95, 0.82, 0.36, 1.0), (0.52, 0.72, 0.78, 1.0))[q], noise=0.02, rings=6, segments=10, squash=0.92)
                for sg in (-1, 1):
                    make_blob(f"Pokemon_Plush_Stock_{q}e{sg:+d}", (xb + 0.13, y_ + sg * 0.055, zt + 0.335), 0.034, ((0.80, 0.62, 0.24, 1.0), (0.38, 0.56, 0.66, 1.0))[q], noise=0.0, rings=5, segments=7, squash=1.5)
        elif t < 3:
            for q in range(5):
                c = HERO_COLS[(t * 2 + q) % 6]
                y_ = py_ - 0.30 + q * 0.15
                bx(f"Pokemon_Packs_Stock_{t}{q}", xb + 0.02, xb + 0.20, y_ - 0.062, y_ + 0.062, zt, zt + 0.055, tone(c, 0.8))
                for k in range(3):
                    make_rot_box(f"Pokemon_Packs_Stock_{t}{q}{k}", (xb + 0.05 + k * 0.045, y_, zt + 0.105), (0.022, 0.108, 0.155), tone(c, 1.0 + 0.12 * k), pitch=-0.16)
        else:
            for q in range(3):
                bx(f"Pokemon_Packs_Stock_{t}{q}", xb + 0.03, xb + 0.17, py_ - 0.31 + q * 0.21, py_ - 0.13 + q * 0.21, zt, zt + 0.21 - 0.03 * (q % 2), HERO_COLS[(q * 2 + 1) % 6])
                bx(f"Pokemon_Packs_Stock_{t}{q}L", xb + 0.024, xb + 0.03, py_ - 0.29 + q * 0.21, py_ - 0.15 + q * 0.21, zt + 0.05, zt + 0.13, yel)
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
                             (0.17, 0.022, 0.24), col, roll=-sgn * 0.18)
    for ti in range(3):
        make_box(f"Indie_Talker_{ti}", (ix - 0.45 + ti * 0.45, iy - 0.206, 0.36 + 0.36 + 0.03), (0.16, 0.012, 0.06),
                 (0.94, 0.90, 0.78, 1.0))
    # (2026-10-21: E of the entry lane, between the statue tower and the
    # first row — it stood in the door's own lane)
    nax, nay = 3.10, 1.72
    make_table("NewArrivals", nax, nay, w=1.40, d=0.80, h=0.43, wood=wood, top_col=wood)   # draft 4: the kit table (turned legs, apron, H-stretcher)
    for ci in range(6):
        make_box(f"NewArrivals_Comic_{ci}", (nax - 0.55 + (ci % 3) * 0.55, nay - 0.18 + (ci // 3) * 0.38, 0.4475),
                 (0.28, 0.36, 0.035), [(0.74, 0.30, 0.30, 1.0), (0.30, 0.44, 0.62, 1.0),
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
    # draft 7: a desk telephone, a wedge with its keys, the receiver across its
    # left on two rests, the cord coiled down to the counter. Its front is to
    # the south: Rick on his stool reads its keys, and so do the two frames
    # that look at it from the shop. Three boxes before.
    yw = -math.pi / 2.0
    L_ = lambda u, v, z: (lx + v, ly - u, ltop + z)          # u to the front, v to the right of who sits there... z up
    make_prism("Landline_Base", (lx, ly, ltop), [(-0.105, 0.0), (0.105, 0.0), (0.105, 0.030), (-0.060, 0.075), (-0.105, 0.075)], 0.21, beige, axis='Y', yaw=yw)
    tilt = math.atan2(0.045, 0.165)
    make_rot_box("Landline_Keypad", L_(0.030, 0.040, 0.0525), (0.105, 0.085, 0.006), (0.32, 0.30, 0.28, 1.0), yaw=yw, pitch=tilt)
    for r in range(4):
        for c in range(3):
            make_rot_box(f"Landline_Keys_Stock_{r}{c}", L_(-0.009 + r * 0.026, 0.014 + c * 0.026, 0.0645 - r * 0.0071), (0.018, 0.018, 0.008), (0.93, 0.91, 0.84, 1.0), yaw=yw, pitch=tilt)
    hs = (0.70, 0.66, 0.56, 1.0)
    make_tube("Landline_Handset", [L_(-0.085, -0.062, 0.098), L_(-0.050, -0.062, 0.112), L_(0.035, -0.062, 0.096), L_(0.075, -0.062, 0.066)], 0.017, hs, segments=8)
    make_rot_box("Landline_Handset_Ear", L_(-0.080, -0.062, 0.088), (0.052, 0.050, 0.030), hs, yaw=yw)
    make_rot_box("Landline_Handset_Mouth", L_(0.070, -0.062, 0.056), (0.052, 0.050, 0.030), hs, yaw=yw, pitch=tilt)
    coil = [L_(0.095, -0.075, 0.045)]
    for k in range(13):
        coil.append(L_(0.095 - 0.012 * k, -0.118 - 0.010 * math.sin(k * 2.6), 0.012 + 0.008 * (1 + math.cos(k * 2.6)) * (0.5 if k > 1 else 1.5)))
    make_tube("Landline_Cord_0", coil, 0.010, beige, segments=6)
    make_tube("Landline_Cord_1", [L_(-0.10, 0.05, 0.012), L_(-0.150, 0.075, 0.012), L_(-0.165, 0.130, 0.012), L_(-0.140, 0.180, 0.006)], 0.010, beige, segments=6)
    make_cyl("Landline_Grommet", L_(-0.140, 0.185, 0.003), 0.026, 0.006, (0.10, 0.09, 0.11, 1.0), segments=12)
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
    make_speak_spell("SpeakSpell", 2.80 + CDX, 6.50 + CDY, 0.57, yaw=-1.5708)   # draft 7: ON the shelf, inside the counter (it lay on a plank out in the lane); the .tscn's frames moved 0.5 m with it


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
    from _props.detail import make_traffic_wear, make_floor_stain, make_scuff_band, make_light_switch, make_wall_outlet, make_cord_run
    tile_dk = (0.18, 0.15, 0.21, 1.0)
    wood_dk = (0.32, 0.22, 0.14, 1.0)
    # ── WEAR ──
    # draft 7: the walked lanes and the stool's ring are IN the floor's tiles
    # now (build_floor_tiles); they were flat boards laid over them, black
    # where two crossed. The elbow strip lies ON the counter's customer edge.
    make_mesh("Wear_Elbow_Strip", [(2.68, 3.42, 1.0112), (2.79, 3.55, 1.0112), (2.76, 3.95, 1.0112), (2.82, 4.30, 1.0112), (2.77, 4.42, 1.0112), (2.68, 4.50, 1.0112)],
              [[0, 1, 2, 3, 4, 5]], (0.27, 0.20, 0.29, 1.0), center=(2.75, 4.0, 0.0))
    for ji, (ay, row_w, row_x) in enumerate(ROWS):
        make_scuff_band(f"Wear_Kick_Row_{ji}", (row_x - 0.19, ay - 0.236), row_w - 0.3, axis='X', height=0.06, band_z=0.04, tint=(0.18, 0.13, 0.08, 1.0))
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
    # D5, the street outside, is build_outside_2026_12 (draft 7)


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
    # draft 7: four open holes in a carcass (they were dark patches on a block)
    x_w, x_e = kx - 0.18, kx + 0.18
    bx("Cubby_Carcass", x_e - 0.02, x_e, ky - 0.33, ky + 0.33, 0.0, 1.10, tone(wood, 0.7))
    for k, yy in enumerate((ky - 0.33, ky - 0.0125, ky + 0.305)):
        bx(f"Cubby_Case_Stock_U{k}", x_w, x_e - 0.02, yy, yy + 0.025, 0.0, 1.10, wood)
    for k, zz in enumerate((0.0, 0.08, 0.565, 1.075)):
        bx(f"Cubby_Shelf_{k}", x_w + (0.02 if k == 0 else 0.0), x_e - 0.02, ky - 0.33, ky + 0.33, zz, zz + (0.08 if k == 0 else 0.03), tone(wood, 0.6) if k == 0 else wood)
    make_soft_box("Cubby_Wren_Bag", (kx - 0.03, ky - 0.165, 0.71), (0.24, 0.25, 0.23), (0.62, 0.38, 0.30, 1.0), round=0.4)
    make_tube("Cubby_Wren_Bag_Strap", [(kx - 0.10, ky - 0.24, 0.78), (kx - 0.15, ky - 0.20, 0.90), (kx - 0.15, ky - 0.13, 0.90), (kx - 0.10, ky - 0.09, 0.78)], 0.012, (0.50, 0.30, 0.24, 1.0), segments=6)
    make_soft_box("Cubby_Jacket", (kx - 0.02, ky + 0.16, 0.65), (0.26, 0.26, 0.11), (0.34, 0.40, 0.50, 1.0), round=0.5, puff=0.1)
    for q in range(3):
        bx(f"Cubby_Things_Stock_{q}", x_w + 0.04, x_e - 0.05, ky - 0.28 + 0.01 * q, ky - 0.06 - 0.01 * q, 0.11 + q * 0.075, 0.18 + q * 0.075, (KRAFT, (0.30, 0.36, 0.44, 1.0), KRAFT_DK)[q])
    make_lathe("Cubby_Bottle", (kx - 0.02, ky + 0.16, 0.11), [(0.0, 0.0), (0.036, 0.0), (0.036, 0.17), (0.018, 0.20), (0.020, 0.235), (0.0, 0.235)], (0.24, 0.44, 0.52, 1.0), segments=10)
    # Rick's small shelf on the wall behind the register, the Sentinel folded on it, a mug
    shx, shy = ROOM_W/2.0 - 0.10 - 0.10, 6.5 + CDY - 0.55
    make_box("Register_Shelf", (shx, shy, 1.45), (0.20, 0.70, 0.03), wood)
    make_box("Register_Shelf_Sentinel", (shx, shy - 0.08, 1.475), (0.17, 0.30, 0.02), (0.86, 0.84, 0.78, 1.0))
    make_box("Register_Shelf_Sentinel_Masthead", (shx - 0.07, shy - 0.08, 1.4855), (0.03, 0.26, 0.002), (0.18, 0.18, 0.20, 1.0))
    make_lathe("Register_Shelf_Mug", (shx, shy + 0.25, 1.465), [(0.04, 0.0), (0.042, 0.01), (0.044, 0.10), (0.0, 0.095)], (0.82, 0.78, 0.70, 1.0), segments=10)
    # Curtis's thermos, under the register on the staff side
    # draft 7: on the counter's shelf, the north bay (it stood on the floor out in the lane)
    make_lathe("Thermos", (2.80 + CDX, 7.12 + CDY, 0.57), [(0.045, 0.0), (0.045, 0.24), (0.035, 0.27), (0.035, 0.31), (0.0, 0.31)], (0.24, 0.36, 0.30, 1.0), segments=12)
    # ── Tuesday's shelf-talkers on the bins' lips (the lips are build_bins') ──
    for ji, (ay, row_w, row_x) in enumerate(ROWS):
        for ti in range(3):
            make_box(f"Bin_{ji}_Talker_{ti}", (row_x - row_w / 3.0 + ti * row_w / 3.0, ay - 0.262, 0.66), (0.16, 0.012, 0.08),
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
    _here = os.path.dirname(os.path.abspath(__file__))      # Blender doesn't put a script's own folder on the path
    if _here not in sys.path: sys.path.insert(0, _here)
    import build_cosmic_comics_back_office as BO
    from _props.plan import shifted
    DX, DY = 3.6, ROOM_D
    # draft 7: the office's own shell comes with it (BO.build_rooms): two rooms
    # in an L, the service door's opening, the arch, the mirror's hole
    with shifted(vars(BO), DX, DY, prefix="BO_", extra=("make_hvac_vent",), extra_paths=("make_mesh",)):
        BO.build_rooms()
        BO.build_desk(); BO.build_filing(); BO.build_cal(); BO.build_bulb(); BO.build_ceiling_infra()
        BO.build_backoffice_detail(); BO.build_storage_leg(); BO.build_hero_props(); BO.build_hero_props_2026_09(); BO.build_draft4_2026_09()


def build_window_east_2026_10():
    """The east display window (draft 5): the glass, a riser with the
    month's graphic novels on stands, the PULL LIST card taped up."""
    make_window("Win_SE", (3.0, 0.10, 1.55), width=2.60, height=1.50, room_dir=+1, see_through=True, trim=False)
    drop("Win_SE_Glint")                    # two white slivers hanging in front of the poster (draft 7)
    make_box("Win_SE_Glass", (3.0, 0.084, 1.55), (2.60, 0.008, 1.50), (0.72, 0.80, 0.84, 0.14))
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


# ════════════════════════════════════════════════════════════════
# DRAFT 7 (2026-12-24): the walls, the counter's back, the pile, the world
# ════════════════════════════════════════════════════════════════

def toy_run(N, at, u, z, depth, items, seed, sg, along='Y'):
    """boxed toys, tins, busts, books lying flat, in a row on a shelf. `at` the
    wall face, sg the way the shelf looks (+1 = +x / +y), items = the run's end"""
    k = 0
    def b(nm, d0, d1, a, c, z0, z1, col):
        p, q = sorted((at + sg * d0, at + sg * d1))
        if along == 'Y': bx(nm, p, q, a, c, z0, z1, col, open_faces={'-Z', '-X' if sg > 0 else '+X'})
        else: bx(nm, a, c, p, q, z0, z1, col, open_faces={'-Z', '-Y' if sg > 0 else '+Y'})
    def pt(d, a, zz):
        return (at + sg * d, a, zz) if along == 'Y' else (a, at + sg * d, zz)
    while u < items - 0.12:
        r = rnd(seed, k)
        c = HERO_COLS[int(rnd(seed, k, 1) * 6) % 6]
        c = tone(c, 0.85 + 0.35 * rnd(seed, k, 2))
        if r < 0.42:                                    # a boxed toy, a window in its face
            w, h = 0.17 + 0.12 * rnd(seed, k, 3), 0.21 + 0.12 * rnd(seed, k, 4)
            b(f"{N}_Toys_Stock_{k}", 0.03, depth - 0.03, u, u + w, z, z + h, c)
            b(f"{N}_Toys_Stock_{k}w", depth - 0.030, depth - 0.022, u + 0.025, u + w - 0.025, z + 0.035, z + h * 0.66, tone(c, 0.38))
            b(f"{N}_Toys_Stock_{k}t", depth - 0.030, depth - 0.020, u + 0.02, u + w - 0.02, z + h * 0.74, z + h * 0.93, (0.95, 0.90, 0.74, 1.0))
            make_blob(f"{N}_Toys_Stock_{k}f", pt(depth - 0.028, u + w / 2.0, z + h * 0.44), 0.030, tone(HERO_COLS[(k + 3) % 6], 1.3), noise=0.0, rings=4, segments=6, squash=1.3)
        elif r < 0.60:                                  # a longbox, end out
            w = 0.21
            b(f"{N}_Toys_Stock_{k}", 0.01, depth - 0.02, u, u + w, z, z + 0.245, tone(KRAFT, 0.95)); b(f"{N}_Toys_Stock_{k}l", 0.005, depth - 0.012, u - 0.005, u + w + 0.005, z + 0.225, z + 0.275, tone(KRAFT, 0.82))
            b(f"{N}_Toys_Stock_{k}t", depth - 0.02, depth - 0.014, u + 0.05, u + w - 0.05, z + 0.05, z + 0.12, BOARD); b(f"{N}_Toys_Stock_{k}h", depth - 0.02, depth - 0.015, u + 0.065, u + w - 0.065, z + 0.155, z + 0.18, (0.24, 0.18, 0.12, 1.0))
        elif r < 0.74:                                  # a lunchbox
            w = 0.21
            p0, p1 = pt(depth * 0.35, u + w / 2.0, z + 0.085), 0
            make_box(f"{N}_Toys_Stock_{k}", p0, (0.11, w, 0.17) if along == 'Y' else (w, 0.11, 0.17), c, chamfer=0.018)
            b(f"{N}_Toys_Stock_{k}t", depth * 0.35 + 0.053, depth * 0.35 + 0.061, u + 0.03, u + w - 0.03, z + 0.035, z + 0.135, tone(HERO_COLS[(k + 2) % 6], 1.25))
            make_tube(f"{N}_Toys_Stock_{k}h", [pt(depth * 0.35, u + w / 2.0 - 0.05, z + 0.165), pt(depth * 0.35, u + w / 2.0 - 0.035, z + 0.205), pt(depth * 0.35, u + w / 2.0 + 0.035, z + 0.205), pt(depth * 0.35, u + w / 2.0 + 0.05, z + 0.165)], 0.011, P.METAL_BLACK, segments=5)
        elif r < 0.86:                                  # a bust on a plinth
            w = 0.18
            x_, y_, _ = pt(depth * 0.45, u + w / 2.0, z)
            make_lathe(f"{N}_Toys_Stock_{k}", (x_, y_, z), [(0.0, 0.0), (0.065, 0.0), (0.060, 0.02), (0.036, 0.04), (0.034, 0.07), (0.075, 0.11), (0.080, 0.15), (0.045, 0.185), (0.030, 0.20), (0.0, 0.20)], c, segments=10)
            make_blob(f"{N}_Toys_Stock_{k}f", (x_, y_, z + 0.245), 0.046, tone(c, 1.2), noise=0.0, rings=6, segments=9, squash=1.2)
        else:                                           # books lying in a pile
            w = 0.26
            for q in range(4):
                j = 0.012 * rnd(seed, k, q)
                b(f"{N}_Toys_Stock_{k}{q}", 0.03 + j, depth - 0.03 - j, u + j, u + w - j * 2, z + q * 0.036, z + q * 0.036 + 0.034, tone(HERO_COLS[(k + q) % 6], 0.9 + 0.1 * (q % 3)))
        u += w + (0.02 + 0.05 * rnd(seed, k, 5) if rnd(seed, k, 6) > 0.16 else 0.30)
        k += 1


def high_shelf(N, at, sg, y0, y1, seed, depth=0.29, z=2.28):
    """the shelf that runs over everything, with its brackets, full of what doesn't sell"""
    a, b_ = sorted((at, at + sg * depth))
    bx(f"{N}_Board", a, b_, y0, y1, z - 0.03, z, tone(COL_WOOD, 0.9))
    lip = at + sg * depth
    bx(f"{N}_Lip", min(lip, lip + sg * 0.018), max(lip, lip + sg * 0.018), y0, y1, z - 0.045, z + 0.02, tone(COL_WOOD, 1.25))
    n = max(2, int((y1 - y0) / 1.25))
    for k in range(n + 1):
        yy = y0 + 0.06 + (y1 - y0 - 0.12) * k / n
        make_prism(f"{N}_Bracket_Stock_{k}", (at, yy, z - 0.03), [(0.0, 0.0), (sg * 0.24, 0.0), (sg * 0.24, -0.02), (sg * 0.03, -0.19), (0.0, -0.19)] if sg < 0 else [(0.0, 0.0), (0.0, -0.19), (0.03, -0.19), (0.24, -0.02), (0.24, 0.0)], 0.026, tone(COL_WOOD, 0.62), axis='Y')
    toy_run(N, at, y0 + 0.05, z, depth, y1 - 0.02, seed, sg)


def slatwall(N, at, sg, y0, y1, z0, z1, col):
    """the grooved panel shops hang things on: boards with a dark groove between them"""
    a, b_ = sorted((at, at + sg * 0.012))
    bx(f"{N}_Back", a, b_, y0, y1, z0, z1, tone(col, 0.55))
    n = int(round((z1 - z0) / 0.152)); h = (z1 - z0) / n
    p, q = sorted((at + sg * 0.012, at + sg * 0.034))
    for k in range(n):
        bx(f"{N}_Slats_Stock_{k}", p, q, y0, y1, z0 + k * h + 0.010, z0 + (k + 1) * h - 0.010, tone(col, 0.97 + 0.06 * (k % 2)))
    for e, yy in (("A", y0 - 0.03), ("B", y1)):
        a, b_ = sorted((at, at + sg * 0.045)); bx(f"{N}_Slats_Stock_E{e}", a, b_, yy, yy + 0.03, z0 - 0.03, z1 + 0.03, tone(col, 0.8))
    for e, zz in (("B", z0 - 0.03), ("T", z1)):
        a, b_ = sorted((at, at + sg * 0.045)); bx(f"{N}_Slats_Stock_E{e}", a, b_, y0, y1, zz, zz + 0.03, tone(col, 0.8))


def build_walls_2026_12():
    """THE WALLS. They were bare purple from floor to ceiling wherever no rack
    stood, and the painter made up something new on them from every angle. Now
    a shelf at 2.28 m runs down both long walls with thirty years of toys on
    it; the front corners, the wall behind the counter and the back wall carry
    what a shop hangs there."""
    BIRCH = (0.62, 0.54, 0.44, 1.0)
    W, E, N_ = -ROOM_W / 2.0 + 0.10, ROOM_W / 2.0 - 0.10, ROOM_D - 0.10
    high_shelf("HighShelf_W", W, 1, 0.45, 13.75, 5)
    high_shelf("HighShelf_E", E, -1, 2.30, 13.85, 9)
    # ── the west front corner, past the painted window
    slatwall("Slat_W", W, 1, 1.45, 3.10, 0.34, 2.08, BIRCH)
    f = W + 0.034
    for r, zz in enumerate((1.80, 1.42)):              # carded toys on hooks
        for c in range(6):
            y_ = 1.60 + c * 0.265
            col = HERO_COLS[(r * 2 + c) % 6]
            make_tube(f"Slat_W_Hang_Stock_{r}{c}k", [(f, y_, zz + 0.145), (f + 0.13, y_, zz + 0.150)], 0.010, P.METAL_STEEL, segments=5)
            for q in range(2):
                bx(f"Slat_W_Hang_Stock_{r}{c}{q}", f + 0.012 + q * 0.040, f + 0.036 + q * 0.040, y_ - 0.085, y_ + 0.085, zz - 0.135, zz + 0.135, col if q else tone(col, 0.7))
            bx(f"Slat_W_Hang_Stock_{r}{c}b", f + 0.076, f + 0.110, y_ - 0.058, y_ + 0.058, zz - 0.115, zz + 0.030, (0.88, 0.90, 0.92, 1.0))
            bx(f"Slat_W_Hang_Stock_{r}{c}t", f + 0.076, f + 0.081, y_ - 0.070, y_ + 0.070, zz + 0.060, zz + 0.110, (0.96, 0.92, 0.78, 1.0))
    for r, zz in enumerate((0.96, 0.56)):               # two shelves of games and boxed sets
        bx(f"Slat_W_Ledge_{r}", f, f + 0.26, 1.48, 3.07, zz - 0.022, zz, tone(BIRCH, 0.8))
        toy_run(f"Slat_W_L{r}", f, 1.52, zz, 0.25, 3.05, 41 + r, 1)
    # the pay-by-the-door side: a cork board of flyers, a framed print under the shelf
    bx("Cork_W_Board", W, W + 0.022, 0.42, 1.22, 1.22, 2.02, (0.60, 0.46, 0.30, 1.0))
    for e, a0, a1, z0, z1 in (("L", 0.38, 0.42, 1.18, 2.06), ("R", 1.22, 1.26, 1.18, 2.06), ("B", 0.42, 1.22, 1.18, 1.22), ("T", 0.42, 1.22, 2.02, 2.06)):
        bx(f"Cork_W_Frame_Stock_{e}", W, W + 0.036, a0, a1, z0, z1, (0.30, 0.22, 0.15, 1.0))
    papers("Cork_W", W + 0.022, 1, 0.45, 1.19, 1.25, 1.99, 3)
    # ── the west wall past the new arrivals: low shelf of trades under the poster
    case_of_spines("Trades", W, 1, 10.90, 12.30, 1.12, 0.24, 3, (0.42, 0.30, 0.18, 1.0), 31, vol=0.255, faces=0.30)
    toy_run("Trades_Top", W, 10.95, 1.14, 0.22, 12.28, 71, 1)
    # ── the east front corner: the shop's cork board, a fire extinguisher
    bx("Cork_E_Board", E - 0.022, E, 0.55, 1.95, 1.12, 2.02, (0.60, 0.46, 0.30, 1.0))
    for e, a0, a1, z0, z1 in (("L", 0.51, 0.55, 1.08, 2.06), ("R", 1.95, 1.99, 1.08, 2.06), ("B", 0.55, 1.95, 1.08, 1.12), ("T", 0.55, 1.95, 2.02, 2.06)):
        bx(f"Cork_E_Frame_Stock_{e}", E - 0.036, E, a0, a1, z0, z1, (0.30, 0.22, 0.15, 1.0))
    papers("Cork_E", E - 0.022, -1, 0.58, 1.92, 1.15, 1.99, 8)
    make_lathe("Extinguisher_Body", (E - 0.085, 0.28, 0.98), [(0.0, 0.0), (0.062, 0.0), (0.066, 0.02), (0.066, 0.33), (0.050, 0.38), (0.022, 0.40), (0.022, 0.43), (0.0, 0.43)], (0.74, 0.14, 0.12, 1.0), segments=14)
    make_box("Extinguisher_Valve", (E - 0.10, 0.28, 1.43), (0.12, 0.030, 0.045), P.METAL_BLACK); make_tube("Extinguisher_Hose", [(E - 0.16, 0.28, 1.43), (E - 0.175, 0.24, 1.34), (E - 0.165, 0.21, 1.14)], 0.013, P.METAL_BLACK, segments=6)
    make_box("Extinguisher_Bracket", (E - 0.012, 0.28, 1.20), (0.024, 0.09, 0.26), P.METAL_STEEL); make_box("Extinguisher_Label", (E - 0.153, 0.28, 1.17), (0.006, 0.07, 0.12), P.PAPER)
    # ── the back wall between the key issues and the mirror: a clock, two prints
    make_lathe_y("Shop_Clock", (0.65, N_, 2.26), [(0.0, 0.0), (0.17, 0.0), (0.17, 0.045), (0.150, 0.050), (0.150, 0.032), (0.0, 0.032)], (0.16, 0.14, 0.18, 1.0), 26)
    make_lathe_y("Shop_Clock_Face", (0.65, N_ - 0.030, 2.26), [(0.0, 0.0), (0.150, 0.0), (0.150, 0.006), (0.0, 0.006)], (0.94, 0.92, 0.86, 1.0), 26)
    for k in range(12):
        a = math.pi * k / 6.0
        make_rot_box(f"Shop_Clock_Ticks_Stock_{k}", (0.65 + 0.125 * math.sin(a), N_ - 0.038, 2.26 + 0.125 * math.cos(a)), (0.012, 0.006, 0.030 if k % 3 == 0 else 0.018), (0.14, 0.12, 0.14, 1.0), pitch=a)
    for nm, a, L in (("H", 4.9, 0.075), ("M", 1.2, 0.110)):
        make_rot_box(f"Shop_Clock_Hands_Stock_{nm}", (0.65 + L / 2.0 * math.sin(a), N_ - 0.043, 2.26 + L / 2.0 * math.cos(a)), (0.014, 0.006, L), (0.14, 0.12, 0.14, 1.0), pitch=a)
    # a framed page of comic panels (shapes only), and a framed diver's helmet
    x_, k = 0.28, 0
    bx(f"Print_N_{k}_Frame", x_ - 0.27, x_ + 0.27, N_ - 0.035, N_, 1.22, 1.98, (0.14, 0.12, 0.14, 1.0))
    bx(f"Print_N_{k}_Mat", x_ - 0.235, x_ + 0.235, N_ - 0.041, N_ - 0.035, 1.255, 1.945, (0.92, 0.90, 0.84, 1.0))
    for q, (u0, u1, z0, z1) in enumerate(((-0.18, 0.18, 1.72, 1.88), (-0.18, -0.02, 1.52, 1.70), (0.0, 0.18, 1.52, 1.70), (-0.18, 0.18, 1.32, 1.50))):
        bx(f"Print_N_{k}_Panels_Stock_{q}", x_ + u0, x_ + u1, N_ - 0.047, N_ - 0.041, z0, z1, HERO_COLS[(q * 4) % 6])
    BRASS, SEA = (0.82, 0.62, 0.26, 1.0), (0.10, 0.36, 0.46, 1.0)
    wall_picture("Print_N_1", (0.98, N_, 1.60), "S", 0.47, 0.69, SEA, [
        ([(-0.205, -0.315), (0.205, -0.315), (0.15, -0.15), (-0.15, -0.15)], 1, tone(BRASS, 0.7)), (oval(0.0, 0.02, 0.150, 0.165, 24), 2, BRASS), (oval(0.0, 0.01, 0.092, n=20), 3, tone(BRASS, 0.55)), (oval(0.0, 0.01, 0.074, n=20), 4, (0.74, 0.88, 0.88, 1.0)),
        (oval(0.12, 0.25, 0.022, n=10), 1, (0.80, 0.92, 0.92, 1.0)), (oval(0.155, 0.19, 0.014, n=8), 1, (0.80, 0.92, 0.92, 1.0))], frame=(0.86, 0.84, 0.78, 1.0))


def make_lathe_y(name, at, prof, col, seg):
    """a turned thing standing out of a north wall (its axis along -y)"""
    x, y, z = at
    V, F, n = [], [], len(prof)
    for s_ in range(seg):
        a = 2.0 * math.pi * s_ / seg
        V += [(x + r * math.cos(a), y - d, z + r * math.sin(a)) for r, d in prof]
    for s_ in range(seg):
        t = (s_ + 1) % seg
        for k in range(n - 1):
            q = [s_ * n + k, t * n + k, t * n + k + 1, s_ * n + k + 1]
            if prof[k][0] < 1e-6: q = [q[0], q[2], q[3]]
            elif prof[k + 1][0] < 1e-6: q = [q[0], q[1], q[2]]
            F.append(q)
    return make_mesh(name, V, F, col, center=(x, y - max(d for _, d in prof) * 0.4, z))


def papers(N, at, sg, y0, y1, z0, z1, seed):
    """flyers pinned to a board, edges overlapping, a block of colour and grey lines on each: nothing to read"""
    k = 0
    zz = z1
    while zz - z0 > 0.16:
        u = y0 + 0.02 * rnd(seed, k)
        rowh = 0.0
        while u < y1 - 0.12:
            w, h = (0.21, 0.27) if rnd(seed, k, 1) > 0.35 else (0.14, 0.18)
            if u + w > y1 or zz - h < z0 - 0.01:
                w, h = 0.13, 0.16
                if u + w > y1: break
            d = 0.0035 * (1 + k % 3)
            c = [(0.94, 0.92, 0.86, 1.0), (0.95, 0.85, 0.52, 1.0), (0.72, 0.84, 0.88, 1.0), (0.92, 0.72, 0.68, 1.0), (0.78, 0.86, 0.70, 1.0)][int(rnd(seed, k, 2) * 5) % 5]
            dz = 0.02 * rnd(seed, k, 3)
            a, b_ = sorted((at, at + sg * d)); bx(f"{N}_Papers_Stock_{k}", a, b_, u, u + w, zz - dz - h, zz - dz, c)
            a, b_ = sorted((at + sg * d, at + sg * (d + 0.003)))
            bx(f"{N}_Papers_Stock_{k}p", a, b_, u + 0.02, u + w - 0.02, zz - dz - h * 0.56, zz - dz - 0.025, HERO_COLS[int(rnd(seed, k, 4) * 6) % 6])
            for q in range(2):
                bx(f"{N}_Papers_Stock_{k}l{q}", a, b_, u + 0.02, u + w - 0.03 - 0.04 * q, zz - dz - h * (0.68 + 0.13 * q) - 0.007, zz - dz - h * (0.68 + 0.13 * q) + 0.007, (0.42, 0.40, 0.42, 1.0))
            make_box(f"{N}_Papers_Stock_{k}n", (at + sg * (d + 0.008), u + w / 2.0, zz - dz - 0.014), (0.012, 0.016, 0.016), HERO_COLS[k % 6], chamfer=0.0)
            u += w + 0.012 + 0.03 * rnd(seed, k, 5); rowh = max(rowh, h); k += 1
        zz -= (rowh or 0.2) + 0.025


def build_behind_counter_2026_12():
    """RICK'S SIDE. The wall he sits against: the pull boxes ("Subscriptions get
    pulled Wednesday morning"), a cabinet with the bags and boards, the good
    books bagged on the wall over the staff's cubby. Shallow all of it: the
    lane behind the counter keeps its metre."""
    E = ROOM_W / 2.0 - 0.10
    wood, BIRCH = (0.42, 0.30, 0.18, 1.0), (0.62, 0.54, 0.44, 1.0)
    slatwall("Slat_E", E, -1, 2.24, 6.24, 1.18, 2.08, BIRCH)
    f = E - 0.034
    # the pull boxes: 4 x 3 pigeonholes, a bundle in most, a name card (blank) on each lip
    y0, y1, z0, z1, dp = 2.32, 3.36, 1.24, 2.04, 0.21
    bx("PullBoxes_Back", f - 0.012, f, y0, y1, z0, z1, tone(wood, 0.6))
    for k in range(5):
        yy = y0 + (y1 - y0) * k / 4.0
        bx(f"PullBoxes_Case_Stock_U{k}", f - dp, f - 0.012, yy - 0.010, yy + 0.010, z0 - 0.01, z1 + 0.01, wood)
    for r in range(4):
        zz = z0 + (z1 - z0) * r / 3.0
        bx(f"PullBoxes_Case_Stock_S{r}", f - dp + 0.004, f - 0.012, y0, y1, zz - 0.010, zz + 0.010, wood)
        if r == 3: break
        for c in range(4):
            yy = y0 + 0.02 + c * (y1 - y0) / 4.0
            if rnd(r, c, 77) > 0.14:
                m = 2 + int(rnd(r, c, 78) * 5)
                for q in range(m):
                    bx(f"PullBoxes_Books_Stock_{r}{c}{q}", f - dp + 0.03 + 0.012 * rnd(r, c, q), f - 0.014, yy + 0.008 + q * 0.031, yy + 0.035 + q * 0.031, zz + 0.010, zz + 0.195 + 0.02 * rnd(q, c, r), STOCK_COLS[int(rnd(r, c, q, 5) * len(STOCK_COLS)) % len(STOCK_COLS)] if q % 2 else BOARD)
            bx(f"PullBoxes_Cards_Stock_{r}{c}", f - dp - 0.010, f - dp, yy + 0.05, yy + 0.19, zz - 0.022, zz + 0.022, (0.95, 0.93, 0.84, 1.0))
    # the cabinet under them, two doors, the bag stock and the label printer on it
    x0 = E - 0.36
    make_box("BackCab_Body", (E - 0.17, 2.74, 0.47), (0.34, 0.98, 0.82), tone(COL_WOOD, 0.80), chamfer=0.006)
    bx("BackCab_Kick", x0 + 0.04, E, 2.26, 3.22, 0.0, 0.06, tone(COL_WOOD, 0.4)); make_box("BackCab_Top", (E - 0.18, 2.74, 0.895), (0.38, 1.02, 0.03), (0.18, 0.12, 0.20, 1.0), chamfer=0.006)
    for q in range(2):
        a = 2.275 + q * 0.475
        bx(f"BackCab_Doors_Stock_{q}", E - 0.356, E - 0.34, a, a + 0.455, 0.10, 0.85, COL_WOOD); bx(f"BackCab_Doors_Stock_{q}p", E - 0.364, E - 0.356, a + 0.06, a + 0.395, 0.17, 0.78, tone(COL_WOOD, 0.88))
        make_tube(f"BackCab_Pulls_Stock_{q}", [(E - 0.356, a + (0.41 if q == 0 else 0.045), 0.52), (E - 0.385, a + (0.41 if q == 0 else 0.045), 0.54), (E - 0.385, a + (0.41 if q == 0 else 0.045), 0.64), (E - 0.356, a + (0.41 if q == 0 else 0.045), 0.66)], 0.010, P.METAL_STEEL, segments=6)
    for q in range(5):
        make_rot_box(f"BackCab_Bags_Stock_{q}", (E - 0.17, 2.48, 0.925 + q * 0.030), (0.22, 0.30, 0.028), (0.90, 0.90, 0.88, 1.0) if q % 2 else (0.80, 0.86, 0.90, 1.0), yaw=0.06 * (rnd(q, 9) - 0.5))
    make_chamfer_box("BackCab_Printer", (E - 0.17, 2.98, 0.985), (0.24, 0.28, 0.15), (0.76, 0.75, 0.72, 1.0), chamfer=0.02)
    bx("BackCab_Printer_Slot", E - 0.294, E - 0.288, 2.88, 3.08, 0.96, 0.98, (0.16, 0.16, 0.18, 1.0)); make_rot_box("BackCab_Printer_Paper", (E - 0.33, 2.98, 0.95), (0.10, 0.17, 0.006), (0.95, 0.94, 0.90, 1.0), pitch=0.45)
    # the wall books over the cubby: bagged, face out on two ledges
    for r in range(2):
        zz = 1.30 + r * 0.40
        bx(f"WallBooks_Ledge_Stock_{r}", f - 0.055, f, 4.32, 6.18, zz - 0.02, zz, tone(BIRCH, 0.75)); bx(f"WallBooks_Ledge_Stock_{r}l", f - 0.064, f - 0.055, 4.32, 6.18, zz - 0.02, zz + 0.022, tone(BIRCH, 0.75))
        for c in range(8):
            y_ = 4.44 + c * 0.232
            col = HERO_COLS[(r * 3 + c * 2) % 6] if (r + c) % 3 else P.SNACK_TINTS[(r + c) % len(P.SNACK_TINTS)]
            make_rot_box(f"WallBooks_Bags_Stock_{r}{c}", (f - 0.026, y_, zz + 0.155), (0.022, 0.20, 0.31), (0.88, 0.90, 0.92, 1.0), pitch=0.05)
            make_rot_box(f"WallBooks_Covers_Stock_{r}{c}", (f - 0.040, y_, zz + 0.145), (0.010, 0.172, 0.262), col, pitch=0.05)
            make_rot_box(f"WallBooks_Covers_Stock_{r}{c}t", (f - 0.043, y_, zz + 0.240), (0.010, 0.150, 0.040), (0.96, 0.92, 0.80, 1.0), pitch=0.05)
            make_box(f"WallBooks_Covers_Stock_{r}{c}p", (f - 0.068, y_ + 0.05, zz + 0.002), (0.006, 0.05, 0.030), (0.97, 0.90, 0.46, 1.0), chamfer=0.0)


def build_the_pile_2026_12():
    """THE DO NOT SORT YET PILE. "Maya Daigle is in the back, going through the
    DO NOT SORT YET pile" (ch1). A folding table at the back wall beside the
    mirror and the office door, comics heaped on it unsorted, two open
    longboxes, more under it, and the words on a flap of cardboard."""
    x0, x1, y0, y1, h = 0.05, 1.32, 15.14, 15.84, 0.74
    bx("Pile_Table_Top", x0, x1, y0, y1, h - 0.035, h, (0.70, 0.68, 0.64, 1.0), chamfer=0.008); bx("Pile_Table_Edge", x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, h - 0.065, h - 0.035, (0.40, 0.40, 0.42, 1.0))
    for ex in (x0 + 0.12, x1 - 0.12):
        make_tube(f"Pile_Table_Legs_Stock_{ex:.2f}", [(ex, y0 + 0.08, 0.0), (ex, y0 + 0.08, h - 0.05)], 0.014, (0.40, 0.40, 0.42, 1.0), segments=6); make_tube(f"Pile_Table_Legs_Stock_{ex:.2f}b", [(ex, y1 - 0.08, 0.0), (ex, y1 - 0.08, h - 0.05)], 0.014, (0.40, 0.40, 0.42, 1.0), segments=6)
        make_tube(f"Pile_Table_Legs_Stock_{ex:.2f}c", [(ex, y0 + 0.08, 0.16), (ex, y1 - 0.08, 0.16)], 0.012, (0.40, 0.40, 0.42, 1.0), segments=6)
    k = 0
    for (cx, cy, m) in ((0.24, 15.35, 9), (0.40, 15.60, 12), (0.60, 15.32, 6), (0.98, 15.30, 5)):
        for q in range(m):
            c = STOCK_COLS[int(rnd(k, 61) * len(STOCK_COLS)) % len(STOCK_COLS)] if rnd(k, 62) > 0.4 else BOARD
            make_rot_box(f"Pile_Heap_Stock_{k}", (cx + 0.05 * (rnd(k, 63) - 0.5), cy + 0.05 * (rnd(k, 64) - 0.5), h + 0.009 + q * 0.0185), (0.18, 0.27, 0.018), tone(c, 0.9 + 0.15 * rnd(k, 65)), yaw=0.7 * (rnd(k, 66) - 0.5) + (0.0 if m > 8 else 0.5))
            k += 1
    open_longbox("Pile_Box_A", 0.93, 15.62, h, 0.0, 91, long_x=True)
    open_longbox("Pile_Box_B", 0.36, 15.48, 0.0, 0.0, 92); open_longbox("Pile_Box_C", 0.98, 15.48, 0.0, 0.0, 93)
    # the sign: a flap torn off a carton, standing against the box
    make_rot_box("Pile_Sign", (0.93, 15.475, h + 0.150), (0.54, 0.016, 0.24), (0.80, 0.68, 0.48, 1.0), roll=-0.10)
    lettering("Pile_Sign_Words", "DO NOT\nSORT YET", (0.93, 15.462, h + 0.150), 0.155, "S", (0.12, 0.10, 0.12, 1.0), thick=0.008)


def open_longbox(N, x, y, z, yaw, seed, long_x=False, L=0.66, col=None, fill=0.94):
    """a cardboard longbox with its lid off, comics standing in it"""
    col = col or KRAFT
    w, h, t = 0.21, 0.265, 0.014
    def b(nm, u0, u1, v0, v1, z0, z1, c):          # u along its length
        if long_x: bx(nm, x + u0, x + u1, y + v0, y + v1, z + z0, z + z1, c)
        else: bx(nm, x + v0, x + v1, y + u0, y + u1, z + z0, z + z1, c)
    S = f"{N}_Card_Stock_"
    b(S + "F", -L / 2, L / 2, -w / 2, w / 2, 0.0, 0.012, col)
    for e, sg in (("A", -1), ("B", 1)):
        a, c = sorted((sg * L / 2, sg * (L / 2 - t))); b(S + "E" + e, a, c, -w / 2, w / 2, 0.012, h, col)
        a, c = sorted((sg * w / 2, sg * (w / 2 - t))); b(S + "S" + e, -L / 2 + t, L / 2 - t, a, c, 0.012, h, tone(col, 0.92))
        a, c = sorted((sg * L / 2, sg * (L / 2 + 0.004))); b(S + "H" + e, a, c, -0.04, 0.04, h * 0.66, h * 0.78, (0.24, 0.18, 0.12, 1.0)); b(S + "L" + e, a, c, -0.06, 0.06, h * 0.22, h * 0.50, BOARD)
    u = -L / 2 + 0.03; k = 0
    while u < -L / 2 + (L - 0.06) * fill:
        c = STOCK_COLS[int(rnd(seed, k) * len(STOCK_COLS)) % len(STOCK_COLS)] if rnd(seed, k, 1) > 0.5 else BOARD
        b(f"{N}_Books_Stock_{k}", u, u + 0.022, -w / 2 + 0.022, w / 2 - 0.022, 0.014, h * (0.93 + 0.13 * rnd(seed, k, 2)), tone(c, 0.86 + 0.2 * rnd(seed, k, 3)))
        u += 0.026; k += 1


# ── the world outside the glass ────────────────────────────────────

class _Face:
    """a building's front: u along it (east or north), d out of it, z up"""
    def __init__(self, looks, line):
        self.k, self.line = looks, line

    def p(self, u, d):
        return {"N": (u, self.line + d), "S": (u, self.line - d), "E": (self.line + d, u), "W": (self.line - d, u)}[self.k]

    def box(self, nm, u0, u1, d0, d1, z0, z1, col):
        a, b_ = self.p(u0, d0), self.p(u1, d1)
        return bx(nm, min(a[0], b_[0]), max(a[0], b_[0]), min(a[1], b_[1]), max(a[1], b_[1]), z0, z1, col)

    def slope(self, nm, u0, u1, d0, z0, d1, z1, t, col):
        """an awning: a slab from (d0, z0) down to (d1, z1), t thick, closed at its ends"""
        s_ = 1.0 if self.k in "NE" else -1.0
        poly = [(s_ * d0, z0), (s_ * d1, z1), (s_ * d1, z1 - t), (s_ * d0, z0 - t)]
        m = (u0 + u1) / 2.0
        c = (m, self.line, 0.0) if self.k in "NS" else (self.line, m, 0.0)
        return make_prism(nm, c, poly, abs(u1 - u0), col, axis='X' if self.k in "NS" else 'Y')


GLASS_FAR = ((0.20, 0.26, 0.31, 1.0), (0.26, 0.32, 0.36, 1.0), (0.32, 0.36, 0.36, 1.0))


def shop_unit(F, N, u0, u1, h, wall, trim, seed, gz=0.0, depth=11.0, awning=None, sign=None, door=0.5):
    """one unit of a strip: piers, a stall riser, glass set back with its bars, a
    door, a sign panel (blank), a parapet with its cap, its flank and roof, a
    machine on the roof. One mesh (`<N>_Stock`)."""
    S = f"{N}_Stock_"
    w = u1 - u0
    sill, head = gz + 0.55, gz + 2.70
    F.box(S + "Mass", u0, u1, -depth, -0.60, gz - 0.3, h - 0.55, tone(wall, 0.92))
    F.box(S + "In", u0, u1, -0.60, -0.42, gz - 0.3, head, (0.13, 0.13, 0.15, 1.0))
    F.box(S + "Head", u0, u1, -0.60, 0.0, head, h, wall)
    for e, a, b_ in (("a", u0, u0 + 0.42), ("b", u1 - 0.42, u1)):
        F.box(S + "Pier" + e, a, b_, -0.60, 0.06, gz - 0.3, h, tone(wall, 1.05)); F.box(S + "PierF" + e, a - 0.03, b_ + 0.03, -0.10, 0.10, gz - 0.3, gz + 0.45, trim)
    F.box(S + "Cap", u0 - 0.02, u1 + 0.02, -0.66, 0.12, h, h + 0.16, trim)
    F.box(S + "Band", u0 + 0.42, u1 - 0.42, 0.0, 0.05, head + 0.02, head + 0.20, trim)
    du = u0 + 0.42 + (w - 0.84) * door
    d0, d1 = max(u0 + 0.5, du - 0.55), min(u1 - 0.5, du + 0.55)
    a = u0 + 0.42
    for e, (p, q) in enumerate(((a, d0), (d1, u1 - 0.42))):
        if q - p < 0.3: continue
        F.box(S + f"Riser{e}", p, q, -0.42, -0.16, gz - 0.3, sill, tone(wall, 0.84)); F.box(S + f"Glass{e}", p, q, -0.36, -0.30, sill, head, GLASS_FAR[(seed + e) % 3])
        F.box(S + f"Sill{e}", p, q, -0.42, -0.12, sill, sill + 0.06, trim)
        n = max(1, int((q - p) / 1.6))
        for k in range(n + 1):
            x_ = p + (q - p) * k / n; F.box(S + f"Bar{e}{k}", max(p, x_ - 0.035), min(q, x_ + 0.035), -0.36, -0.24, sill, head, (0.30, 0.30, 0.32, 1.0))
        F.box(S + f"Tran{e}", p, q, -0.34, -0.25, head - 0.52, head - 0.46, (0.30, 0.30, 0.32, 1.0))
        for k in range(int((q - p) / 0.9)):                       # posters and lamps in the window: shapes only
            if rnd(seed, e, k) > 0.45: continue
            F.box(S + f"Show{e}{k}", p + 0.2 + k * 0.9, p + 0.2 + k * 0.9 + 0.35 + 0.3 * rnd(seed, k), -0.30, -0.28, sill + 0.2 + 0.4 * rnd(k, seed), sill + 0.9 + 0.5 * rnd(k, seed, 2), HERO_COLS[(seed + k) % 6] if k % 2 else (0.86, 0.80, 0.62, 1.0))
    F.box(S + "Door", d0 + 0.06, d1 - 0.06, -0.36, -0.30, gz + 0.08, head - 0.50, tone(GLASS_FAR[seed % 3], 0.8))
    for e, (p, q, z0, z1) in enumerate(((d0, d0 + 0.10, gz, head), (d1 - 0.10, d1, gz, head), (d0, d1, head - 0.52, head - 0.42), (d0, d1, gz, gz + 0.22))):
        F.box(S + f"DoorF{e}", p, q, -0.42, -0.24, z0, z1, (0.26, 0.26, 0.28, 1.0))
    F.box(S + "DoorG", d0, d1, -0.36, -0.30, head - 0.42, head, GLASS_FAR[(seed + 1) % 3])
    if sign:
        F.box(S + "Sign", u0 + w * 0.16, u1 - w * 0.16, 0.0, 0.16, head + 0.42, min(h - 0.25, head + 1.22), sign); F.box(S + "SignF", u0 + w * 0.16 + 0.08, u1 - w * 0.16 - 0.08, 0.16, 0.19, head + 0.50, min(h - 0.33, head + 1.14), tone(sign, 1.25))
    if awning:
        F.slope(S + "Awn", u0 + 0.35, u1 - 0.35, 0.02, head + 0.30, 1.25, head - 0.22, 0.10, awning); F.box(S + "AwnV", u0 + 0.35, u1 - 0.35, 1.19, 1.25, head - 0.46, head - 0.26, tone(awning, 0.8))
    if rnd(seed, 40) > 0.3:
        m = u0 + w * (0.3 + 0.4 * rnd(seed, 41)); F.box(S + "AC", m - 0.9, m + 0.9, -5.2, -3.6, h - 0.55, h + 0.75, (0.66, 0.67, 0.66, 1.0)); F.box(S + "AC2", m - 0.6, m + 0.6, -4.9, -3.9, h + 0.75, h + 0.95, (0.44, 0.45, 0.46, 1.0))


def far_tree(N, x, y, h, r, z=0.0, col=(0.30, 0.42, 0.22, 1.0), seed=0):
    make_taper_cyl(f"{N}_Trunk", (x, y, z + h * 0.33 - 0.1), 0.035 * h + 0.05, 0.020 * h, h * 0.66 + 0.2, (0.36, 0.29, 0.23, 1.0), segments=7)
    for i in range(4):
        a = i * 2.094 + seed; q = r * (0.0 if i == 0 else 0.52)
        make_blob(f"{N}_Crown{i}", (x + math.cos(a) * q, y + math.sin(a) * q, z + h * (0.80 if i == 0 else 0.56 + 0.05 * i)), r * (0.66 if i == 0 else 0.54 + 0.12 * rnd(seed, i)), tone(col, 0.84 + 0.30 * rnd(seed, i, 2)), noise=0.16, seed=seed * 7 + i, rings=5, segments=8, squash=0.82)


def far_house(F, N, u0, u1, d, h, wall, seed, gz=-0.2, door=True):
    """a house at the end of the view: a hipless roof with real eaves, windows in
    their trims, a garage. The kit's own has nine hundred triangles; these are
    sixty metres off and there are a dozen."""
    ROOF = tone((0.40, 0.35, 0.31, 1.0), 0.85 + 0.3 * rnd(seed, 1)); TRIM = (0.90, 0.88, 0.82, 1.0)
    w, S, m = u1 - u0, f"{N}_Stock_{seed}", (u0 + u1) / 2.0
    F.box(S + "W", u0, u1, -8.0, 0.0, gz - 0.2, gz + h, wall)
    rh = 2.1
    c = (m, F.line, 0.0) if F.k in "NS" else (F.line, m, 0.0)
    s_ = 1.0 if F.k in "NE" else -1.0
    make_prism(S + "R", c, [(s_ * 0.55, gz + h - 0.08), (s_ * 0.55, gz + h + 0.08), (s_ * -4.0, gz + h + rh), (s_ * -8.55, gz + h + 0.08), (s_ * -8.55, gz + h - 0.08)], w + 0.9, ROOF, axis='X' if F.k in "NS" else 'Y')
    F.box(S + "F", u0 - 0.45, u1 + 0.45, 0.50, 0.58, gz + h - 0.14, gz + h + 0.10, TRIM)
    F.box(S + "C", u0 + w * 0.76, u0 + w * 0.76 + 0.7, -5.6, -4.9, gz + h, gz + h + rh + 0.7, (0.50, 0.35, 0.29, 1.0))
    if door:
        F.box(S + "G", u1 - 3.3, u1 - 0.7, -0.02, 0.04, gz, gz + 2.2, TRIM); F.box(S + "D", m - 0.5, m + 0.5, -0.02, 0.05, gz, gz + 2.1, tone(HERO_COLS[seed % 6], 0.7)); F.box(S + "P", m - 1.1, m + 1.1, 0.0, 1.4, gz + 2.35, gz + 2.5, ROOF)
        for sg in (-1, 1): F.box(S + f"Q{sg}", m + sg * 1.0 - 0.06, m + sg * 1.0 + 0.06, 1.22, 1.34, gz, gz + 2.35, TRIM)
    for r in range(2 if h > 4.5 else 1):
        for k, u in enumerate((u0 + 1.5, u0 + 3.6) + (() if door and r == 0 else (m + 1.0, u1 - 1.7))):
            z = gz + 0.95 + r * 2.7
            F.box(S + f"w{r}{k}", u - 0.72, u + 0.72, -0.02, 0.05, z - 0.08, z + 1.38, TRIM); F.box(S + f"g{r}{k}", u - 0.60, u + 0.60, 0.05, 0.07, z + 0.04, z + 1.26, GLASS_FAR[(seed + k) % 3]); F.box(S + f"b{r}{k}", u - 0.03, u + 0.03, 0.07, 0.09, z + 0.04, z + 1.26, TRIM)


def belt(N, pts, step, h, r, col, seed, z=-0.2, seg=8):
    """a wood's edge along a line: crowns shoulder to shoulder over a dark foot"""
    k = 0
    for (ax, ay), (bx_, by_) in zip(pts, pts[1:]):
        L = math.hypot(bx_ - ax, by_ - ay)
        make_rot_box(f"{N}_Stock_F{k}", ((ax + bx_) / 2.0, (ay + by_) / 2.0, z + h * 0.22), (L + 2.0, 1.6, h * 0.46), tone(col, 0.62), yaw=math.atan2(by_ - ay, bx_ - ax))
        n = int(L / step)
        for i in range(n + 1):
            t = i / float(n); j = rnd(seed, k)
            make_blob(f"{N}_Stock_{k}", (ax + (bx_ - ax) * t + 1.6 * (rnd(seed, k, 1) - 0.5), ay + (by_ - ay) * t + 1.6 * (rnd(seed, k, 2) - 0.5), z + h * (0.50 + 0.18 * j)), r * (0.86 + 0.40 * j), tone(col, 0.80 + 0.34 * rnd(seed, k, 3)), noise=0.15, seed=seed * 31 + k, rings=4, segments=seg, squash=0.95)
            k += 1


def parked(N, x, y, yaw, col, z=-0.14, L=4.5):
    """a car, one mesh, its glass dark and solid (nobody looks through it at this distance)"""
    from _props import stage_kit_b as SB
    was, SB.GLASS_DK = SB.GLASS_DK, (0.15, 0.18, 0.21, 1.0)
    try:
        SB.car(N, x, y, z, yaw, col, L=L)
    finally:
        SB.GLASS_DK = was
    join_prefix(N)


def build_outside_2026_12():
    """THE STRIP MALL ON LINDEN, from inside (draft 7). There was a 14 m bit of
    walk, one car and two grey bands. "In the strip mall on Linden, wedged
    between the Sally Beauty and the Great Clips"; "I just walked in from the
    parking lot"; "the little Salvadoran place across the strip mall"; "the deli
    across the street"; the mailbox "at the end of the strip".

    South of the glass, true sizes: the strip's own walk (3 m), its lot (24 m:
    stalls at the walk, the aisle, a second row at a planted island), a grass
    verge with trees, the town's walk, Linden (11 m), the shops across it on
    their own walk, a second line of roofs, woods. The strip turns a corner at
    its east end: a wing looks west across the lot. West, a side street and
    the houses behind it. No words on any front but the three the text names,
    and those face the lot: nobody reads them from in here."""
    ASPH, LINE, WALK, CURB, GRASS = (0.26, 0.26, 0.28, 1.0), (0.84, 0.83, 0.78, 1.0), (0.66, 0.63, 0.58, 1.0), (0.56, 0.54, 0.50, 1.0), (0.36, 0.46, 0.25, 1.0)
    # ── ground
    bx("Out_Land", -110.0, 110.0, -150.0, -0.30, -0.50, -0.20, GRASS)
    bx("Sidewalk", -35.2, 27.0, -3.00, -0.10, -0.24, 0.0, WALK)
    for k in range(20):
        bx(f"Out_Walk_Joints_Stock_{k}", -34.0 + k * 3.05, -33.96 + k * 3.05, -3.00, -0.16, 0.0, 0.004, tone(WALK, 0.72))
    bx("Out_Walk_Joints_Stock_L", -35.2, 27.0, -1.56, -1.52, 0.0, 0.004, tone(WALK, 0.72))
    bx("Curb", -35.2, 27.0, -3.16, -3.00, -0.24, 0.004, CURB)
    bx("Out_Lot", -35.2, 24.0, -27.0, -3.16, -0.24, -0.14, ASPH)
    bx("Out_Lot_E", 24.0, 27.0, -30.0, -3.16, -0.24, 0.0, WALK)
    # the stalls: two rows at the island, one at the walk
    for k in range(20):
        x = -31.05 + 2.7 * k
        if x > 21.5: break
        bx(f"Out_Lines_Stock_a{k}", x - 0.06, x + 0.06, -8.40, -3.50, -0.14, -0.134, LINE)
        bx(f"Out_Lines_Stock_b{k}", x - 0.06, x + 0.06, -19.60, -14.80, -0.14, -0.134, LINE)
        if k < 19 and x + 1.35 < 21.0:
            bx(f"Out_Stops_Stock_{k}", x + 0.55, x + 2.15, -3.86, -3.70, -0.14, -0.02, (0.72, 0.70, 0.64, 1.0))
    bx("Out_Lines_Stock_c", -31.05, 21.0, -19.72, -19.60, -0.14, -0.134, LINE)
    for k, (x, y, sx, sy) in enumerate(((-9.0, -11.2, 5.0, 2.2), (6.5, -12.0, 3.4, 1.4), (-0.4, -6.4, 1.1, 1.6), (12.2, -17.4, 1.2, 1.5))):       # oil and patches
        make_blob(f"Out_Stains_Stock_{k}", (x, y, -0.139), 1.0 * sx / 2.0, tone(ASPH, 0.78 if k % 2 else 1.18), noise=0.22, seed=k + 3, rings=4, segments=12, squash=0.004)
    # the planted island behind the second row, with its lamp posts
    bx("Out_Island_Kerb", -31.0, 21.0, -21.60, -19.80, -0.24, 0.0, CURB); bx("Out_Island_Soil", -30.8, 20.8, -21.40, -20.0, 0.0, 0.03, (0.34, 0.27, 0.20, 1.0))
    for k in range(17):
        x = -29.0 + k * 3.0 + 0.8 * (rnd(k, 5) - 0.5)
        if min(abs(x + 14.2), abs(x - 4.6)) < 0.9: continue
        make_blob(f"Out_Shrubs_Stock_{k}", (x, -20.70, 0.34), 0.62 + 0.18 * rnd(k, 6), tone((0.30, 0.42, 0.22, 1.0), 0.85 + 0.3 * rnd(k, 7)), noise=0.16, seed=k, rings=5, segments=9, squash=0.72)
    for nm, x in (("Streetlamp", 4.6), ("Out_Lamp_W", -14.2)):
        make_lathe(f"{nm}_Post", (x, -20.70, 0.0), [(0.0, 0.0), (0.24, 0.0), (0.24, 0.60), (0.085, 0.62), (0.055, 6.6), (0.0, 6.6)], (0.34, 0.34, 0.35, 1.0), segments=12)
        for sg in (-1, 1):
            make_tube(f"{nm}_Heads_Stock_A{sg:+d}", [(x, -20.70, 6.45), (x, -20.70 + sg * 0.90, 6.62)], 0.045, (0.34, 0.34, 0.35, 1.0), segments=6); make_box(f"{nm}_Heads_Stock_H{sg:+d}", (x, -20.70 + sg * 1.15, 6.62), (0.42, 0.70, 0.14), (0.30, 0.30, 0.32, 1.0), chamfer=0.03)
    # the verge, the town's walk, Linden, the far walk
    # draft 7: the kerb, the grass and the walk stop at the lot's mouth and come
    # down to it (they ran straight across: no car could get in)
    M0, M1, FL = -4.8, 3.2, 1.3
    for e, a, b_, k0, k1 in (("W", -35.2, M0, -110.0, M0 - FL), ("E", M1, 27.0, M1 + FL, 110.0)):
        bx(f"Out_Verge_{e}", a, b_, -29.40, -27.0, -0.24, -0.08, GRASS); bx(f"Out_Verge_Kerb_{e}", a, min(b_, 24.0), -27.16, -27.0, -0.24, 0.0, CURB)
        m = M0 - 0.16 if e == "W" else M1; bx(f"Out_Verge_Return_{e}", m, m + 0.16, -29.40, -27.0, -0.24, 0.0, CURB)
        bx(f"Out_TownWalk_{e}", k0, k1, -31.00, -29.40, -0.24, -0.02, WALK); bx(f"Out_TownCurb_{e}", k0, k1, -31.16, -31.00, -0.30, -0.016, CURB)
        lo, hi = (M0, M0 - FL) if e == "W" else (M1, M1 + FL)         # the flares: the walk coming down to the mouth
        for nm, y0_, y1_, col in (("Walk", -31.00, -29.40, WALK), ("Curb", -31.16, -31.00, CURB)):
            make_prism(f"Out_Mouth_Ramp{nm}_{e}", (0.0, (y0_ + y1_) / 2.0, 0.0), ([(lo, -0.24), (lo, -0.128), (hi, -0.018), (hi, -0.24)] if e == "W" else [(lo, -0.24), (hi, -0.24), (hi, -0.018), (lo, -0.128)])[::-1 if e == "W" else 1], abs(y1_ - y0_), col, axis='Y')
    bx("Street", -110.0, 110.0, -42.2, -31.16, -0.30, -0.17, tone(ASPH, 0.94))
    for sg in (-0.12, 0.12):
        bx(f"Out_Lines_Stock_y{sg:+.1f}", -110.0, 110.0, -36.70 + sg - 0.05, -36.70 + sg + 0.05, -0.17, -0.163, (0.84, 0.68, 0.24, 1.0))
    bx("Out_FarCurb", -110.0, 110.0, -42.36, -42.20, -0.30, -0.016, CURB); bx("Out_FarWalk", -110.0, 110.0, -45.60, -42.36, -0.24, -0.02, WALK)
    bx("Out_FarLot", -60.0, 60.0, -51.0, -45.60, -0.24, -0.06, tone(ASPH, 1.10)); bx("Out_FarStep", -60.0, 60.0, -53.2, -51.0, -0.24, 0.04, WALK)
    # the lot's mouth onto Linden, and the side street down the west
    bx("Out_Mouth", M0, M1, -29.40, -27.0, -0.24, -0.136, tone(ASPH, 1.05)); bx("Out_Mouth_Cross", M0, M1, -31.0, -29.40, -0.24, -0.128, tone(WALK, 0.94)); make_prism("Out_Mouth_Lip", ((M0 + M1) / 2.0, 0.0, 0.0), [(-31.30, -0.30), (-31.0, -0.30), (-31.0, -0.128), (-31.30, -0.168)], M1 - M0, tone(CURB, 1.05), axis='X')
    bx("Out_SideStreet", -46.5, -38.0, -31.2, 30.0, -0.30, -0.16, ASPH)
    for x0_, x1_ in ((-38.0, -37.84), (-46.66, -46.5)): bx(f"Out_SideCurb_{int(-x0_)}", x0_, x1_, -30.0, 30.0, -0.30, -0.02, CURB)
    # ── our own front and the strip it stands in (seen by nobody indoors; there if a door opens)
    TAN, CREAM, AWN = (0.62, 0.50, 0.42, 1.0), (0.95, 0.90, 0.62, 1.0), (0.38, 0.20, 0.45, 1.0)
    F = _Face("S", -0.10)
    for e, (a, b_, z0, z1) in enumerate(((-5.1, -4.3, 0.0, 2.8), (-1.7, -1.0, 0.0, 2.8), (1.0, 1.7, 0.0, 2.8), (4.3, 5.1, 0.0, 2.8), (-4.3, -1.7, 0.0, 0.80), (1.7, 4.3, 0.0, 0.80), (-4.3, -1.7, 2.30, 2.8), (1.7, 4.3, 2.30, 2.8), (-1.0, 1.0, 2.20, 2.8))):
        F.box(f"Front_Brick_Stock_{e}", a, b_, 0.0, 0.10, z0, z1, TAN)
    F.box("Front_Brick_Stock_Top", -5.1, 5.1, -0.20, 0.10, 2.8, 5.2, TAN); F.box("Front_Brick_Stock_Cap", -5.14, 5.14, -0.26, 0.18, 5.2, 5.36, (0.32, 0.30, 0.26, 1.0))
    for a, b_ in ((-4.36, -1.64), (1.64, 4.36)): F.box(f"Front_Brick_Stock_Sill{a:.0f}", a, b_, 0.0, 0.18, 0.74, 0.80, (0.74, 0.70, 0.62, 1.0))
    F.box("Front_Sign", -3.9, 3.9, 0.10, 0.22, 3.55, 4.55, CREAM); lettering("Front_Sign_Letters", "COSMIC COMICS", (0.0, -0.10 - 0.235, 4.05), 0.52, "S", AWN, thick=0.03, fine=1)
    F.slope("Front_Awning", -4.9, 4.9, 0.10, 3.10, 0.72, 2.86, 0.08, AWN)
    for N, a, b_, col, sg_, words, ink in (("Out_Unit_W1", -15.1, -5.1, (0.72, 0.64, 0.54, 1.0), (0.92, 0.90, 0.86, 1.0), "SALLY BEAUTY", (0.62, 0.16, 0.24, 1.0)), ("Out_Unit_E1", 5.1, 15.1, (0.66, 0.56, 0.48, 1.0), (0.92, 0.90, 0.86, 1.0), "GREAT CLIPS", (0.16, 0.32, 0.24, 1.0)),
                                       ("Out_Unit_W2", -25.1, -15.1, (0.62, 0.50, 0.42, 1.0), (0.40, 0.46, 0.52, 1.0), None, None), ("Out_Unit_W3", -35.1, -25.1, (0.72, 0.64, 0.54, 1.0), (0.56, 0.36, 0.28, 1.0), None, None), ("Out_Unit_E2", 15.1, 27.0, (0.62, 0.50, 0.42, 1.0), (0.38, 0.44, 0.40, 1.0), None, None)):
        if words is None:                 # nobody sees these two from anywhere but the walk
            F.box(f"{N}_Stock_M", a, b_, -16.0, 0.0, -0.3, 5.0, col); F.box(f"{N}_Stock_C", a, b_, -0.4, 0.12, 5.0, 5.16, tone(col, 1.18)); F.box(f"{N}_Stock_G", a + 0.5, b_ - 0.5, 0.0, 0.03, 0.55, 2.7, GLASS_FAR[0]); F.box(f"{N}_Stock_S", a + 1.6, b_ - 1.6, 0.0, 0.16, 3.1, 3.9, sg_)
            continue
        shop_unit(F, N, a, b_, 5.0, col, tone(col, 1.18), int(abs(a)), depth=16.0, sign=sg_, door=0.5)
        if words: lettering(f"{N}_Letters", words, ((a + b_) / 2.0, -0.10 - 0.205, 3.52), 0.40, "S", ink, thick=0.03, fine=1)
    # ── the wing at the strip's east end, looking west across the lot
    F = _Face("W", 27.0)
    cols = ((0.74, 0.66, 0.56, 1.0), (0.80, 0.70, 0.52, 1.0), (0.66, 0.56, 0.48, 1.0))
    for k, (a, b_, h, awn) in enumerate(((-11.6, -3.4, 5.0, None), (-19.4, -11.6, 5.6, (0.24, 0.42, 0.46, 1.0)), (-29.0, -19.4, 5.0, (0.62, 0.30, 0.22, 1.0)))):
        shop_unit(F, f"Out_Wing_{k}", a, b_, h, cols[k], tone(cols[k], 1.16), 50 + k, awning=awn, sign=((0.54, 0.56, 0.60, 1.0), (0.86, 0.80, 0.62, 1.0), (0.30, 0.42, 0.52, 1.0))[k], door=0.35 + 0.2 * k)
    # two tables under the middle unit's awning
    for k, y in enumerate((-13.6, -17.2)):
        make_cyl(f"Out_Tables_Stock_{k}t", (25.2, y, 0.73), 0.40, 0.04, (0.84, 0.82, 0.76, 1.0), segments=14); make_cyl(f"Out_Tables_Stock_{k}p", (25.2, y, 0.36), 0.04, 0.72, (0.30, 0.30, 0.32, 1.0), segments=8); make_cyl(f"Out_Tables_Stock_{k}f", (25.2, y, 0.02), 0.24, 0.04, (0.30, 0.30, 0.32, 1.0), segments=12)
        for sg in (-1, 1):
            make_box(f"Out_Tables_Stock_{k}s{sg:+d}", (25.2, y + sg * 0.72, 0.45), (0.40, 0.40, 0.04), (0.46, 0.30, 0.20, 1.0), chamfer=0.0); make_box(f"Out_Tables_Stock_{k}b{sg:+d}", (25.2, y + sg * 0.91, 0.70), (0.40, 0.03, 0.46), (0.46, 0.30, 0.20, 1.0), chamfer=0.0)
            for ex in (-1, 1): make_cyl(f"Out_Tables_Stock_{k}l{sg:+d}{ex:+d}", (25.2 + ex * 0.17, y + sg * 0.72, 0.22), 0.018, 0.44, (0.30, 0.30, 0.32, 1.0), segments=6)
    # the mailboxes at the end of the strip, a bin, a bench
    make_box("Out_Mailbox", (23.0, -2.30, 0.98), (1.10, 0.46, 1.10), (0.56, 0.57, 0.58, 1.0), chamfer=0.02); make_box("Out_Mailbox_Foot", (23.0, -2.30, 0.22), (0.40, 0.30, 0.44), (0.44, 0.45, 0.46, 1.0), chamfer=0.0)
    for r in range(4):
        for c in range(4): bx(f"Out_Mailbox_Doors_Stock_{r}{c}", 22.48 + c * 0.265, 22.72 + c * 0.265, -2.545, -2.53, 0.50 + r * 0.25, 0.72 + r * 0.25, (0.66, 0.67, 0.68, 1.0))
    make_lathe("Out_Bin", (-6.4, -2.35, 0.0), [(0.0, 0.0), (0.24, 0.0), (0.27, 0.06), (0.27, 0.78), (0.29, 0.80), (0.29, 0.86), (0.14, 1.04), (0.0, 1.06)], (0.34, 0.30, 0.26, 1.0), segments=16)
    # ── cars
    parked("Street_Car", -8.10, -6.05, 0.0, (0.52, 0.18, 0.16, 1.0))
    for k, (x, y, yaw, c) in enumerate(((5.40, -6.15, 0.0, (0.52, 0.57, 0.62, 1.0)), (-16.2, -6.10, 0.0, (0.22, 0.30, 0.44, 1.0)),
                                        (-5.40, -17.2, math.pi, (0.80, 0.80, 0.78, 1.0)), (2.70, -17.1, 0.0, (0.26, 0.34, 0.30, 1.0)), (10.80, -17.3, math.pi, (0.50, 0.44, 0.36, 1.0)), 
                                        (17.0, -39.3, -math.pi / 2.0, (0.72, 0.70, 0.66, 1.0)), (-6.5, -48.4, 0.0, (0.34, 0.20, 0.20, 1.0)))):
        parked(f"Out_Car_{k}", x, y, yaw, c, z=-0.14 if y > -31 else (-0.17 if y > -42 else -0.06))
    # ── trees on the verge and the island's ends
    for k, (x, y, h, r) in enumerate(((-24.0, -28.2, 6.8, 2.3), (-15.6, -28.3, 5.8, 2.0), (-8.4, -28.1, 6.4, 2.2), (7.2, -28.2, 6.6, 2.3), (15.4, -28.3, 5.7, 1.9), (22.0, -28.2, 6.3, 2.1), (-32.0, -28.2, 6.0, 2.0),
                                       (-30.0, -47.6, 7.6, 2.7), (19.5, -47.6, 7.0, 2.4), (-52.0, -22.0, 8.0, 2.9), (-52.5, -6.0, 8.6, 3.1), (-51.5, 9.0, 7.8, 2.8), (-36.5, -20.0, 6.2, 2.1), (-36.6, -9.0, 6.8, 2.3))):
        far_tree(f"Out_Tree_{k}", x, y, h, r, z=-0.1, col=((0.30, 0.42, 0.22, 1.0), (0.34, 0.44, 0.24, 1.0), (0.26, 0.38, 0.22, 1.0))[k % 3], seed=k + 2)
        join_prefix(f"Out_Tree_{k}")
    # ── the shops across Linden (the deli is one of them), then roofs behind
    F = _Face("N", -53.2)
    row = ((-58, -49, 4.6, (0.70, 0.62, 0.52, 1.0), None), (-49, -38, 5.4, (0.58, 0.44, 0.36, 1.0), (0.30, 0.40, 0.34, 1.0)), (-30, -21, 4.8, (0.76, 0.70, 0.60, 1.0), (0.66, 0.28, 0.22, 1.0)), (-21, -12.5, 5.8, (0.60, 0.40, 0.32, 1.0), None), (-12.5, -5, 4.8, (0.82, 0.78, 0.70, 1.0), (0.28, 0.46, 0.34, 1.0)),
           (-5, 4.5, 5.2, (0.66, 0.48, 0.38, 1.0), (0.80, 0.62, 0.28, 1.0)), (4.5, 12.5, 6.2, (0.74, 0.66, 0.56, 1.0), None), (12.5, 23.0, 4.8, (0.56, 0.42, 0.36, 1.0), (0.26, 0.38, 0.52, 1.0)), (32, 42, 5.0, (0.74, 0.68, 0.58, 1.0), None), (42, 53, 5.6, (0.62, 0.50, 0.42, 1.0), (0.60, 0.30, 0.24, 1.0)))
    for k, (a, b_, h, c, awn) in enumerate(row):
        shop_unit(F, f"Out_Across_{k}", float(a), float(b_), h, c, tone(c, 1.18), 80 + k, awning=awn, sign=((0.84, 0.80, 0.68, 1.0), (0.36, 0.44, 0.50, 1.0), (0.70, 0.62, 0.42, 1.0))[k % 3], door=0.3 + 0.4 * rnd(k, 8))
    from _props.views import HOUSE_COLS
    G = _Face("N", -78.0)
    for k, (u, w) in enumerate(((-62.0, 11.0), (-47.0, 10.0), (-31.5, 11.5), (-17.0, 10.0), (-2.0, 11.0), (13.0, 11.5), (28.5, 10.5), (43.0, 11.0))):
        G.line = -78.0 - 3.0 * (k % 2)
        far_house(G, "Out_Roofs", u, u + w, 8.0, 3.0 + 2.8 * (k % 2), HOUSE_COLS[k % 4], 10 + k, door=False)
    G = _Face("E", -58.0)
    for k, y in enumerate((-29.0, -14.5, 0.5, 14.5)):
        far_house(G, "Out_Houses", y, y + 10.5, 8.0, 3.1, HOUSE_COLS[(k + 1) % 4], 20 + k)
    # power poles down Linden's far side
    from _props.stage_kit_b import pole_line
    pole_line("Out_Poles", [(-62.0, -45.0, -0.1), (-31.5, -45.0, -0.1), (-1.0, -45.0, -0.1), (29.5, -45.0, -0.1), (60.0, -45.0, -0.1)], h=8.6, arm=2.0, wires=2, sag=0.7, yaw=math.pi / 2.0)
    join_prefix("Out_Poles")
    # ── woods, two lines of them, closing the view
    G1, G2 = (0.27, 0.37, 0.22, 1.0), (0.36, 0.44, 0.36, 1.0)
    belt("Out_Wood_A", [(-76.0, 22.0), (-76.0, -58.0), (-52.0, -96.0), (52.0, -96.0), (72.0, -60.0), (72.0, 6.0)], 5.2, 9.5, 4.0, G1, 3)
    belt("Out_Wood_B", [(-104.0, 24.0), (-104.0, -92.0), (-70.0, -140.0), (70.0, -140.0), (104.0, -92.0), (104.0, 6.0)], 9.5, 17.0, 7.4, G2, 4, seg=7)


def build_alley_2026_12():
    """BEHIND THE SHOP. "She goes out the back door. She locks it. She tests the
    deadbolt. ... She walks to her bike at the rack" (ch12); "The back door is
    unlocked. ... Sam slips in" (ch3). The service door is shut in every scene
    there is; if one opens it (strip `BO_Service_Door`), this is what is
    there: the apron, a dumpster in its pen, the rack, the board fence, the
    backs of houses."""
    y0 = ROOM_D + 5.2 + 0.10
    CONC, WALL = (0.60, 0.58, 0.54, 1.0), (0.62, 0.56, 0.48, 1.0)
    bx("Alley_Apron", -14.0, 20.0, y0, y0 + 7.4, -0.30, -0.05, CONC); bx("Alley_Step", 4.1, 5.5, y0, y0 + 0.9, -0.05, 0.0, tone(CONC, 1.1)); bx("Alley_Land", -40.0, 46.0, y0 + 7.4, y0 + 34.0, -0.45, -0.10, (0.36, 0.46, 0.25, 1.0))
    bx("Alley_Wall_W", -14.0, 4.27, y0, y0 + 0.06, -0.3, 3.4, WALL); bx("Alley_Wall_E", 5.33, 20.0, y0, y0 + 0.06, -0.3, 3.4, WALL); bx("Alley_Wall_T", 4.27, 5.33, y0, y0 + 0.06, 2.12, 3.4, WALL)
    for k in range(15):
        bx(f"Alley_Fence_Stock_{k}", -14.0 + k * 2.3, -14.0 + k * 2.3 + 2.28, y0 + 7.4, y0 + 7.44, -0.1, 1.80 + 0.03 * (k % 2), tone((0.56, 0.45, 0.32, 1.0), 0.92 + 0.16 * rnd(k, 12))); bx(f"Alley_Fence_Stock_P{k}", -14.05 + k * 2.3, -13.93 + k * 2.3, y0 + 7.34, y0 + 7.46, -0.2, 1.95, (0.44, 0.35, 0.25, 1.0))
    make_prism("Alley_Dumpster", (8.2, y0 + 1.5, 0.0), [(-0.80, -0.05), (0.80, -0.05), (0.86, 1.02), (0.86, 1.10), (-0.86, 1.38), (-0.86, 1.02)], 1.9, (0.20, 0.36, 0.28, 1.0), axis='X')
    for sg in (-1, 1): make_box(f"Alley_Dumpster_Pocket_{sg:+d}", (8.2 + sg * 1.0, y0 + 1.5, 0.72), (0.10, 1.10, 0.16), (0.16, 0.28, 0.22, 1.0))
    for k in range(4):                                  # the rack: hoops in the concrete
        x = 1.0 + k * 0.62
        make_tube(f"Alley_Rack_Stock_{k}", [(x, y0 + 0.50, -0.05), (x, y0 + 0.50, 0.66), (x, y0 + 0.62, 0.80), (x, y0 + 0.98, 0.80), (x, y0 + 1.10, 0.66), (x, y0 + 1.10, -0.05)], 0.026, (0.56, 0.57, 0.58, 1.0), segments=8)
    make_cyl("Alley_Lamp", (4.8, y0 + 0.20, 2.62), 0.13, 0.16, (0.92, 0.86, 0.66, 1.0), segments=12); make_box("Alley_Lamp_Arm", (4.8, y0 + 0.09, 2.70), (0.10, 0.10, 0.10), (0.30, 0.30, 0.32, 1.0))
    for k, x in enumerate((-2.6, -2.2, 11.4)):
        make_tube(f"Alley_Pipes_Stock_{k}", [(x, y0 + 0.13, -0.05), (x, y0 + 0.13, 3.3)], 0.045, (0.66, 0.65, 0.62, 1.0), segments=8)
    from _props.views import HOUSE_COLS
    G = _Face("S", y0 + 14.0)
    for k, x in enumerate((-18.0, -2.0, 13.0)):
        far_house(G, "Alley_Houses", x, x + 10.5, 8.0, 3.1, HOUSE_COLS[(k + 2) % 4], 30 + k, gz=-0.15, door=False)
    far_tree("Alley_Tree_A", -3.0, y0 + 10.4, 6.8, 2.3, seed=31); join_prefix("Alley_Tree_A"); far_tree("Alley_Tree_B", 9.6, y0 + 10.8, 7.4, 2.5, seed=33); join_prefix("Alley_Tree_B")


class stock_in_one:
    """Every part named `<thing>_Stock_<k>` goes straight into one mesh
    `<thing>_Stock`, instead of into a Blender object each that the exporter
    joins at the end: the shop has some nine thousand such parts and the join
    alone took ten minutes. What comes out is the same."""

    def __enter__(self):
        from _props import geometry as G
        self.G, self.real, self.held = G, G._finalize_mesh, {}
        def keep(name, verts, faces, col):
            if "_Stock_" not in name:
                return self.real(name, verts, faces, col)
            V, F, C = self.held.setdefault(name.split("_Stock_")[0] + "_Stock", ([], [], []))
            n = len(V); V.extend(verts); F.extend([[i + n for i in f] for f in faces]); C.extend([col] * len(faces))
        if bpy is not None and hasattr(bpy.data, "objects"):
            G._finalize_mesh = keep
        return self

    def __exit__(self, *a):
        self.G._finalize_mesh = self.real
        for name, (V, F, C) in self.held.items():
            o = self.real(name, V, F, (0.5, 0.5, 0.5, 1.0))
            if o is None: continue
            layer = colour_layer(o.data)
            for p, c in zip(o.data.polygons, C):
                for li in p.loop_indices: layer.data[li].color = c


def main():
    clear_scene()
    with stock_in_one():
        build_all()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/cosmic_comics_interior.glb"))
    print(f"\n[build_cosmic_comics_interior] exporting to {out}")
    export_glb(out)


def build_all():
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
    build_hero_props()
    build_hero_props_2026_09()
    build_draft4_2026_09()
    build_draft5_2026_10()
    build_back_office_2026_10()
    build_window_east_2026_10()
    build_keys_2026_11()
    build_front_floor_2026_11()
    build_walls_2026_12()
    build_behind_counter_2026_12()
    build_the_pile_2026_12()
    build_outside_2026_12()
    build_alley_2026_12()

if __name__ == "__main__":
    main()
