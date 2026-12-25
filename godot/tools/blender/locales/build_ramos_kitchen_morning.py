"""Graciela's kitchen, the rosary afternoon — vol 6 ch 1 · ch 10.

DRAFT 3 (2026-12-24): a place to be painted and walked round in. The room
itself still comes from `_props/ramos_kitchen.py` (shared with
grandmother_kitchen_morning, read its docstring for the prose anchors); this
builder leaves out what broke under a moving camera and builds it here:

  * ASHBERRY DRIVE outside the window over the table, at true scale: the bed
    and the walk under the window, the lawn, her empty driveway with the oil
    stain where his truck stood, the sidewalk, the kerb, two lanes, and eight
    houses opposite with their own drives, porches, garages and trees; the
    next street's roofs and a line of trees behind them. "outside, Ashberry
    Drive goes right on being a nice street on a nice Sunday" (ch 1 n33) is
    said over [shot:insert window], so the window looks at the STREET: the
    house fronts WEST, the drive runs from the street to the garage north of
    the kitchen, and the front door is in the hall's west end on to a porch
    with two chairs (it was in the hall's south wall, facing a side yard).
  * THE HALL and what lies past it: the front door, coats on pegs, the
    console, mirror, lamp and photographs where they were (their places are
    in tools/meshy_roster.json: don't move them), a stair that goes
    somewhere (four broad steps to a landing with a window, then right and
    up), and a cased opening into the living room with its own window on the
    street.
  * THE BACK: a panelled door leaf, the patio, clothesline, shed, board
    fence, neighbours' backs and trees behind them.
  * Two ceiling beams, a real sink with bowls, shaped chairs, an oilcloth
    that hangs in folds, curtains with folds, the conchas on the table
    ("There's conchas. Eat one", ch 1 n7), the cordless phone's cord down to
    its socket. Thin free cords and rods are 2 cm or thicker or gone.

`build_house(variant)` is written so that build_grandmother_kitchen_morning
can call it too ("eggs": his truck stands in the drive) and the two locales
are one house again. That builder still uses the old module's outside.

Draft 4 targets: that switch; the half-bath behind its door off the living
room; his car in the drive for ch 10's two views (he "pulls into the
driveway", ch 10 n6); steam over the soup pot (a mood); more of the south
neighbour if a camera ever goes into the living room.

Blender frame: +y north, z up. Godot is (x, z, -y).
"""
import math
import os, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path:
    sys.path.insert(0, _BT)
from _props import geometry as G
from _props.geometry import (clear_scene, export_glb, make_box, make_cyl, make_taper_cyl, make_lathe, make_rot_box,
                             make_blob, make_tube, make_soft_box, make_chamfer_box, make_dome, make_prism, make_gable,
                             join_prefix)
from _props import ramos_kitchen as K
from _props import structure as _STR
from _props.ramos_kitchen import (XW, XE, YS, YN, CEIL, HALL_S, TX, TY, SX, WIN_Y, WIN_Z, WIN_W, WIN_H, DOOR_E_Y, DOOR_S_X,
                                  TOP_Z, PAL, HALL_PAL, OAK, OAK_DK, WALNUT, CREAM, CHROME, IRON, PAPER, TERRACOTTA, LEAF,
                                  STUCCO, ROOF_TILE, CONCRETE, TALAVERA_BLUE, TALAVERA_YEL, TALAVERA_GRN)
from _props.structure import make_wall_with_openings
from _props.vehicles import make_car
from _props.streets import EdgePath, line_path, make_street_edge, make_slab_between

# the audits run this file with Blender stubbed out: raw meshes are recorded there as plain boxes
AUDIT = not isinstance(getattr(getattr(G.bpy, "app", None), "version", None), tuple)

WHITE = (0.96, 0.95, 0.92, 1.0)
PLASTER = (0.96, 0.93, 0.86, 1.0)
BRASS = (0.80, 0.66, 0.34, 1.0)
RED = (0.74, 0.20, 0.18, 1.0)
CLOTH = (0.96, 0.94, 0.86, 1.0)
LACE = (0.95, 0.93, 0.86, 1.0)
GRASS_A, GRASS_B = (0.40, 0.53, 0.26, 1.0), (0.45, 0.58, 0.30, 1.0)
GRASS_FAR = (0.42, 0.54, 0.29, 1.0)
MULCH = (0.34, 0.24, 0.17, 1.0)
WALK = (0.74, 0.72, 0.67, 1.0)
ASPHALT = (0.36, 0.36, 0.37, 1.0)
CEDAR = (0.62, 0.50, 0.38, 1.0)
BARK = (0.42, 0.34, 0.27, 1.0)
GLASS_OUT = (0.22, 0.29, 0.34, 1.0)
DRAPE = (0.82, 0.80, 0.74, 1.0)

FX = -2.60                                     # the house's front (west) face
BX = 2.60                                      # its back (east) face
LX0, LX1, LY0, LY1 = -2.40, 1.60, -7.20, -1.70  # the living room, inside
LWIN = (-4.40, 1.35, 2.20, 1.50)               # its window on the street: y, z, width, height
SBX, SWZ = 2.80, 5.40                          # the stair bay's east face, the top of its well
STREET_Z, LAWN_Z = -0.24, -0.16
KERB, KERB_FAR = -13.0, -21.4                  # the two kerb faces of Ashberry Drive
WALK_BACK = KERB + 1.5
WALK_BACK_FAR = KERB_FAR - 1.5
DRIVE = (5.4, 9.2)                             # her driveway, south to north


def shade(c, k):
    return tuple(max(0.0, min(1.0, v * k)) for v in c[:3]) + (1.0,)


def _h(*a):
    v = 0
    for k in a:
        v = (v * 131 + int(k * 97.0) + 7) % 100003
    return (v * 7919 % 1000) / 1000.0


def bx(name, x0, x1, y0, y1, z0, z1, col, **kw):
    return make_box(name, ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), col, **kw)


# ── raw solids: one mesh, many parts, a colour for each ────────────
BOX_F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)]


def _area(p):
    return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2.0


class Batch:
    """Every part a closed solid wound outward by construction. done() writes one
    mesh; for the audits (no Blender) each part is recorded by itself."""

    def __init__(self, name):
        self.n, self.v, self.f, self.c, self.k = name, [], [], [], 0

    def add(self, verts, faces, col):
        self.k += 1
        if AUDIT:
            lo = [min(p[i] for p in verts) for i in range(3)]
            hi = [max(p[i] for p in verts) for i in range(3)]
            make_box(f"{self.n}_Stock_{self.k}", tuple((a + b) / 2.0 for a, b in zip(lo, hi)), tuple(b - a for a, b in zip(lo, hi)), col)
            return
        b = len(self.v)
        self.v.extend(verts)
        self.f.extend([[b + i for i in f] for f in faces])
        self.c.extend([col] * len(faces))

    def box(self, x0, x1, y0, y1, z0, z1, col):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        self.add([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], BOX_F, col)

    def rbox(self, c, size, col, yaw=0.0, pitch=0.0, roll=0.0):
        hx, hy, hz = (s / 2.0 for s in size); cr, sr, cp, sp, cy, sy = math.cos(roll), math.sin(roll), math.cos(pitch), math.sin(pitch), math.cos(yaw), math.sin(yaw)
        out = []
        for x, y, z in ((-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz), (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)):
            y, z = y * cr - z * sr, y * sr + z * cr; x, z = x * cp + z * sp, -x * sp + z * cp; x, y = x * cy - y * sy, x * sy + y * cy
            out.append((c[0] + x, c[1] + y, c[2] + z))
        self.add(out, BOX_F, col)

    def prism(self, poly, axis, a0, a1, col):
        """poly in the plane across `axis`: X → (y, z), Y → (x, z), Z → (x, y)"""
        poly = list(poly)
        if _area(poly) < 0: poly.reverse()
        a0, a1 = sorted((a0, a1)); n = len(poly)
        pt = {"X": lambda u, v, w: (w, u, v), "Y": lambda u, v, w: (u, w, v), "Z": lambda u, v, w: (u, v, w)}[axis]
        verts = [pt(u, v, a0) for u, v in poly] + [pt(u, v, a1) for u, v in poly]
        faces = [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
        self.add(verts, [f[::-1] for f in faces] if axis == "Y" else faces, col)

    def cyl(self, c, r0, r1, h, col, seg=8, axis="Z"):
        """from the middle: r0 at the low end, r1 at the high end"""
        ring = lambda r: [(r * math.cos(math.tau * i / seg), r * math.sin(math.tau * i / seg)) for i in range(seg)]
        pt = {"X": lambda u, v, w: (c[0] + w, c[1] + u, c[2] + v), "Y": lambda u, v, w: (c[0] + u, c[1] + w, c[2] + v), "Z": lambda u, v, w: (c[0] + u, c[1] + v, c[2] + w)}[axis]
        verts = [pt(u, v, -h / 2.0) for u, v in ring(r0)] + [pt(u, v, h / 2.0) for u, v in ring(max(r1, 0.001))]
        faces = [list(range(seg))[::-1], list(range(seg, 2 * seg))] + [[i, (i + 1) % seg, seg + (i + 1) % seg, seg + i] for i in range(seg)]
        self.add(verts, [f[::-1] for f in faces] if axis == "Y" else faces, col)

    def soft(self, x0, x1, y0, y1, z0, z1, col, c=0.05):
        """a box rounded a little: cushions, arms"""
        def r(i, z): a, b, d, e = x0 + i, x1 - i, y0 + i, y1 - i; return [(a + c, d, z), (b - c, d, z), (b, d + c, z), (b, e - c, z), (b - c, e, z), (a + c, e, z), (a, e - c, z), (a, d + c, z)]
        self.loft([r(c * 0.7, z0), r(0, z0 + c * 0.7), r(0, z1 - c * 0.7), r(c * 0.7, z1)], col)

    def loft(self, rings, col):
        """closed rings, each counter-clockwise seen from above, from the bottom up (or down the inside and up the outside)"""
        n = len(rings[0]); verts = [p for r in rings for p in r]; faces = [list(range(n))[::-1]]
        for i in range(len(rings) - 1): faces += [[i * n + s, i * n + (s + 1) % n, (i + 1) * n + (s + 1) % n, (i + 1) * n + s] for s in range(n)]
        faces.append([(len(rings) - 1) * n + s for s in range(n)]); self.add(verts, faces, col)

    def ball(self, c, r, col, squash=1.0, noise=0.0, seed=0, rings=4, seg=7, sx=1.0, sy=1.0):
        verts = [(c[0], c[1], c[2] + r * squash)]
        for i in range(1, rings):
            ph = math.pi * i / rings
            for s in range(seg):
                th = math.tau * (s + 0.5 * (i % 2)) / seg; k = r * (1.0 + (_h(i, s, seed) - 0.5) * 2.0 * noise)
                verts.append((c[0] + k * math.sin(ph) * math.cos(th) * sx, c[1] + k * math.sin(ph) * math.sin(th) * sy, c[2] + k * math.cos(ph) * squash))
        verts.append((c[0], c[1], c[2] - r * squash)); last = len(verts) - 1
        faces = [[0, 1 + s, 1 + (s + 1) % seg] for s in range(seg)]
        for i in range(rings - 2):
            b = 1 + i * seg; faces += [[b + s, b + seg + s, b + seg + (s + 1) % seg, b + (s + 1) % seg] for s in range(seg)]
        b = 1 + (rings - 2) * seg; faces += [[last, b + (s + 1) % seg, b + s] for s in range(seg)]
        self.add(verts, faces, col)

    def tube(self, path, r, col, seg=6):
        if AUDIT:
            for a, b in zip(path, path[1:]): self.add([tuple(min(p, q) - r for p, q in zip(a, b)), tuple(max(p, q) + r for p, q in zip(a, b))], [], col)
            return
        v, f = G._gen_tube(path, r, seg); self.add(v, f, col)

    def done(self):
        if AUDIT or not self.v: return None
        o = G._finalize_mesh(self.n, self.v, self.f, self.c[0]); me = o.data
        lay = me.vertex_colors["Col"] if getattr(me, "vertex_colors", None) else me.color_attributes["Col"]
        for p, c in zip(me.polygons, self.c):
            for li in p.loop_indices: lay.data[li].color = c
        return o


# ── the shared room, less what is built here ───────────────────────
class _Without:
    """While it holds, the shared kitchen's makers leave out every part whose name
    starts with one of `skip` and rename others (`rename`: old start → new start;
    a `_Stock_` name is one mesh a group in the export)."""

    def __init__(self, skip, rename=()):
        self.skip, self.rename, self.saved = tuple(skip), tuple(rename), []

    def _wrap(self, fn):
        def f(name, *a, **k):
            if isinstance(name, str):
                if name.startswith(self.skip): return None
                for old, new in self.rename:
                    if name.startswith(old): name = new + name[len(old):]; break
            return fn(name, *a, **k)
        return f

    def __enter__(self):
        for mod in (K, _STR):
            for n in [m for m in dir(mod) if m.startswith("make_")]:
                fn = getattr(mod, n)
                if callable(fn): self.saved.append((mod, n, fn)); setattr(mod, n, self._wrap(fn))

    def __exit__(self, *e):
        for mod, n, fn in reversed(self.saved): setattr(mod, n, fn)
        return False


LEFT_OUT = (
    # the shell: the hall is built here, the two long walls stop at the hall
    "Hall_Wall", "Ceil_", "Wall_W", "Wall_E", "Wall_N", "Wall_S", "Back_Door_Casing", "Hall_Doorway_Casing",
    # the hall
    "Front_Door", "Stair_", "Hall_Mirror", "Hall_Ceiling_Light", "Floor_Threshold_Hall",
    # the window: the "glints" were two white strings in the air, the curtains slabs
    "Kitchen_Window", "Curtain_", "Kitchen_Radio",
    # the table's cloth and chairs
    "Table_Oilcloth", "Chair_",
    # the counter
    "Counter_W_Body", "Counter_W_Top", "Sink_Basin", "Sink_Rim", "Dish_Rack", "Cab_Top_Rooster", "Pothos_", "Paper_Towel_Roll", "Rug_Runner",
    "Mug_Hook", "Hanging_Mug", "Range_Hood", "Hutch_Base_Door", "Hutch_Top_Flower", "Oven_Towel",
    # the back door
    "Back_Door_Open", "Back_Door_Mat", "Screen_Door_",
    # the rack, the corner
    "Bakers_Rack_Onion_Basket", "Bakers_Rack_Pothos", "Broom_", "Trash_Can", "Calendar_Grid_Line",
    # small things drawn as boxes
    "Geranium_", "Potholder_Hook_Mitt", "Sugar_Bowl", "Dustpan", "Utensil_Spoon",
    # pictures: the flat squares for faces
    "Guadalupe_Mandorla", "Guadalupe_Figure", "Sacred_Heart_Figure", "Sacred_Heart_Heart", "Sacred_Heart_Halo",
    "Wedding_Photo_Couple", "Wedding_Photo_Veil",
    # the ceiling
    "Ceiling_Fan_Blade", "Ceiling_Fan_Pull", "Ceiling_Fan_Downrod", "Table_Pendant_Cord", "Table_Pendant_Shade", "Smoke_Detector", "Ceiling_Vent",
    # the afternoon's table
    "Cordless_Base", "Cordless_Charge", "Cordless_Cord", "Rosary_", "Hands_Worn_Patch", "Napkin_Holder", "Salt_Shaker", "Pepper_Shaker", "Hot_Sauce",
) + tuple(f"School_Photo_{k}_Face" for k in range(11))
ONE_MESH = (("Backsplash_Accent_", "Backsplash_Accent_Stock_"), ("Spice_Jar_", "Spice_Jar_Stock_"), ("Key_Rack_", "Key_Rack_Stock_"),
            ("Bakers_Rack_Post_", "Bakers_Rack_Frame_Stock_"), ("Bakers_Rack_Cookbook_", "Bakers_Rack_Cookbook_Stock_"),
            ("Bakers_Rack_Sentinels_", "Bakers_Rack_Sentinels_Stock_"))


# ── the shell ──────────────────────────────────────────────────────
def casing(name, side, at, c, w, z0, z1, col=WHITE, k=0.09, t=0.025, apron=False):
    """the flat boards round an opening: side = which way they face ('+X', '-X', '+Y', '-Y'), at = the wall face"""
    s = 1 if side[0] == "+" else -1; B = Batch(name)
    def b(u0, u1, za, zb):
        if side[1] == "X": B.box(at, at + s * t, u0, u1, za, zb, col)
        else: B.box(u0, u1, at, at + s * t, za, zb, col)
    b(c - w / 2 - k, c - w / 2, z0, z1 + k); b(c + w / 2, c + w / 2 + k, z0, z1 + k); b(c - w / 2, c + w / 2, z1, z1 + k)
    return B.done()


def build_shell():
    """walls, ceilings, beams. Square edges: the kit's automatic chamfer cut a groove
    down every joint between a pier and a lintel"""
    was, G.AUTO_CHAMFER = G.AUTO_CHAMFER, False
    try: _shell()
    finally: G.AUTO_CHAMFER = was


def _shell():
    pal, hall = PAL, HALL_PAL
    make_wall_with_openings("Wall_N", (0.0, 5.0, 0), length=5.4, height=CEIL, axis='X', palette=pal, baseboard_face_sign=-1, openings=[])
    # the wall between kitchen and hall in its two paints
    make_wall_with_openings("Wall_S", (0.0, 0.05, 0), length=5.4, height=CEIL, thickness=0.10, axis='X', palette=pal, baseboard_face_sign=+1, openings=[(DOOR_S_X, 1.05, 1.00, 2.10)])
    make_wall_with_openings("Hall_Wall_N", (0.0, -0.05, 0), length=5.4, height=CEIL, thickness=0.10, axis='X', palette=dict(hall), baseboard_face_sign=-1, openings=[(DOOR_S_X, 1.05, 1.00, 2.10)])
    casing("Back_Door_Casing", "-X", XE, DOOR_E_Y, 0.90, 0.0, 2.08)
    casing("Hall_Doorway_Casing", "+Y", YS, DOOR_S_X, 1.00, 0.0, 2.10)
    make_wall_with_openings("Wall_W", (-2.5, 2.65, 0), length=5.1, height=CEIL, axis='Y', palette=pal, baseboard_face_sign=+1,
                            openings=[(WIN_Y, WIN_Z, WIN_W, WIN_H)])
    make_wall_with_openings("Wall_E", (2.5, 2.65, 0), length=5.1, height=CEIL, axis='Y', palette=pal, baseboard_face_sign=-1,
                            openings=[(DOOR_E_Y, 1.04, 0.90, 2.08)])
    # the hall: its west end with the front door, its south wall with the way into the living room
    make_wall_with_openings("Hall_Wall_W", (-2.5, -0.85, 0), length=1.5, height=CEIL, axis='Y', palette=hall, baseboard_face_sign=+1,
                            openings=[(-0.80, 1.04, 0.95, 2.08)])
    make_wall_with_openings("Hall_Wall_S", (-0.55, -1.6, 0), length=4.3, height=CEIL, axis='X', palette=hall, baseboard_face_sign=+1,
                            openings=[(-1.62, 1.075, 1.30, 2.15)])
    w = hall["wall"]
    casing("Hall_Doorway_Casing_Hall_Side", "-Y", -0.10, DOOR_S_X, 1.00, 0.0, 2.10)
    casing("Living_Opening_Casing", "+Y", HALL_S, -1.62, 1.30, 0.0, 2.15)
    casing("Living_Opening_Casing_S", "-Y", LY1, -1.62, 1.30, 0.0, 2.15)
    B = Batch("Hall_Doorway_Jamb")                                           # the openings lined in white boards, wall to wall
    for c, w0, h0, y0, y1 in ((DOOR_S_X, 1.00, 2.10, -0.122, 0.122), (-1.62, 1.30, 2.15, -1.722, -1.478)):
        for u in (c - w0 / 2, c + w0 / 2 - 0.018): B.box(u, u + 0.018, y0, y1, 0.008, h0, WHITE)
        B.box(c - w0 / 2 + 0.018, c + w0 / 2 - 0.018, y0, y1, h0 - 0.018, h0, WHITE)
    B.done()
    bx("Floor_Threshold_Hall", DOOR_S_X - 0.50, DOOR_S_X + 0.50, -0.10, 0.10, -0.004, 0.008, OAK_DK)
    bx("Living_Opening_Saddle", -2.27, -0.97, -1.70, -1.50, -0.10, 0.008, OAK_DK)
    # the stair bay, two floors high
    make_wall_with_openings("Stair_Wall_E", (SBX + 0.1, -2.65, 0), length=5.5, height=SWZ, axis='Y', palette=hall, baseboard_face_sign=-1,
                            openings=[(-0.80, 2.35, 0.95, 1.20)])
    bx("Stair_Wall_N", 2.70, SBX + 0.2, -0.10, 0.10, 0.0, SWZ, w)
    bx("Stair_Wall_N_Upper", 1.20, 2.70, -0.10, 0.10, CEIL, SWZ, w)
    bx("Stair_Wall_In", LX1, LX1 + 0.2, LY0 - 0.2, HALL_S, 0.0, SWZ, w)
    bx("Stair_Wall_S", LX1 + 0.2, SBX, -5.40, -5.20, 0.0, SWZ, w)
    bx("Stair_Well_W", 1.20, 1.30, HALL_S, -0.10, CEIL, SWZ, w)
    bx("Stair_Well_S", 1.20, LX1, LY1, HALL_S, CEIL, SWZ, w)
    bx("Stair_Well_Ceil", 1.20, SBX + 0.2, -5.40, 0.10, SWZ, SWZ + 0.1, PLASTER)
    # the living room
    make_wall_with_openings("Living_Wall_W", (-2.5, -4.50, 0), length=5.8, height=CEIL, axis='Y', palette=hall, baseboard_face_sign=+1, openings=[LWIN])
    bx("Living_Wall_S", -2.70, LX1, LY0 - 0.2, LY0, 0.0, CEIL, w)
    for nm, a in (("S", (LX0, LX1, LY0, LY0 + 0.012)), ("E", (LX1 - 0.012, LX1, LY0, LY1)), ("N", (-0.97, LX1, LY1 - 0.012, LY1))):
        bx(f"Living_Base_{nm}", *a, 0.0, 0.16, hall["baseboard"])
    # ceilings
    bx("Ceil_Plane", -2.7, 2.7, 0.10, 5.2, CEIL, CEIL + 0.1, PLASTER)
    bx("Hall_Ceil", -2.7, 1.20, -1.70, 0.10, CEIL, CEIL + 0.1, PLASTER)
    bx("Living_Ceil", -2.7, LX1, LY0 - 0.2, LY1, CEIL, CEIL + 0.1, PLASTER)
    # two dark beams over the kitchen, and the plain cornice in the other rooms
    for k, y in enumerate((1.70, 3.30)):
        bx(f"Ceil_Beam_{k}", XW, XE, y - 0.085, y + 0.085, CEIL - 0.14, CEIL, OAK_DK, chamfer=0.012)
        for s, x in ((1, XW), (-1, XE)):
            bx(f"Ceil_Beam_{k}_Corbel_{s:+d}", x, x + s * 0.14, y - 0.065, y + 0.065, CEIL - 0.26, CEIL - 0.14, OAK_DK, chamfer=0.025)
    B = Batch("Hall_Crown")
    prof = [(0, 0), (0.07, 0), (0.05, -0.03), (0.02, -0.05), (0, -0.08)]
    def crown(side, at, a0, a1):
        s = 1 if side[0] == "+" else -1
        B.prism([(at + s * u, CEIL + v) for u, v in prof], "Y" if side[1] == "X" else "X", a0, a1, WHITE)
    crown("+X", -2.4, -1.5, -0.1); crown("+Y", -1.5, -2.4, 1.2); crown("-Y", -0.1, -2.4, 1.2)
    crown("+X", LX0, LY0, LY1); crown("-X", LX1, LY0, LY1); crown("+Y", LY0, LX0, LX1); crown("-Y", LY1, LX0, LX1)
    B.done()


def build_plank_floor():
    """the living room's boards"""
    bx("Living_Floor_Slab", -2.7, LX1, LY0 - 0.2, LY1, -0.10, -0.004, shade(OAK_DK, 0.7))
    B = Batch("Living_Floor_Boards"); w = 0.20; n = int((LX1 - LX0) / w)
    for i in range(n):
        x0 = LX0 + i * w; y = LY0; j = 0
        while y < LY1 - 0.01:
            y1 = min(LY1, y + 1.1 + 1.3 * _h(i, j, 5))
            if LY1 - y1 < 0.3: y1 = LY1
            B.box(x0 + 0.004, x0 + w - 0.004, y + 0.003, y1 - 0.003, -0.012, 0.0, shade((0.60, 0.43, 0.26), 0.86 + 0.26 * _h(j, i, 2))); y = y1; j += 1
    B.done()


# ── the window over the table ──────────────────────────────────────
def folds(u0, u1, d0, amp, n, thick):
    """a wavy strip in plan, (u, d) counter-clockwise: n folds between u0 and u1, standing d0 off the wall"""
    m = n * 4; a = [(u0 + (u1 - u0) * i / m, d0 + amp * (0.5 - 0.5 * math.cos(math.tau * i / 4.0))) for i in range(m + 1)]
    return [(u, d) for u, d in a] + [(u, d + thick) for u, d in reversed(a)]


def curtain_panel(name, wall_x, face, u_out, u_top, u_tie, u_bot, z_top, z_tie, z_bot, col, tie_col, d=0.07):
    """a tied-back panel on an X wall: its outer edge at u_out, its inner edge at u_top / u_tie / u_bot"""
    rings = []
    for z, ui, amp in ((z_bot, u_bot, 0.045), (z_bot + (z_tie - z_bot) * 0.55, u_bot + (u_tie - u_bot) * 0.45, 0.045), (z_tie + 0.05, u_tie, 0.02), (z_tie - 0.0, u_tie, 0.02),
                       (z_tie + 0.22, u_tie + (u_top - u_tie) * 0.6, 0.04), (z_top, u_top, 0.045)):
        rings.append((z, folds(u_out, ui, d, amp, 5, 0.022)))
    rings.sort(key=lambda r: r[0]); B = Batch(name); out = []
    for z, r in rings:
        p = [(wall_x + face * dd, u) for u, dd in r]
        if _area(p) < 0: p = p[::-1]
        out.append([(x, y, z) for x, y in p])
    B.loft(out, col)
    lo, hi = sorted((u_out, u_tie)); B.box(wall_x + face * (d - 0.012), wall_x + face * (d + 0.062), lo - 0.012, hi + 0.012, z_tie, z_tie + 0.05, tie_col)
    return B.done()


def sash_window(name, wall_x, y, z, w, h, room=1, bars=2, stool=True):
    """a double-hung window set back in its wall (wall_x: the room face; room: the side the room is on), with
    the casing on the face. No part shares a face with another; no glass: the view is the thing"""
    B = Batch(f"{name}_Frame"); X = lambda d: wall_x + room * d; a, b, z0, z1, k = y - w / 2, y + w / 2, z - h / 2, z + h / 2, 0.055
    def f(u0, u1, q0, q1, d0, d1, c=WHITE): B.box(X(d0), X(d1), u0, u1, q0, q1, c)
    f(a, a + k, z0, z1, -0.125, -0.06); f(b - k, b, z0, z1, -0.125, -0.06); f(a + k, b - k, z0, z0 + k, -0.125, -0.06); f(a + k, b - k, z1 - k, z1, -0.125, -0.06)
    f(a + k, b - k, z - 0.03, z + 0.03, -0.122, -0.063)
    for i in range(1, bars + 1): u = a + w * i / (bars + 1); f(u - 0.02, u + 0.02, z0 + k, z - 0.03, -0.112, -0.073); f(u - 0.02, u + 0.02, z + 0.03, z1 - k, -0.112, -0.073)
    f(y - 0.05, y + 0.05, z + 0.03, z + 0.045, -0.085, -0.05, BRASS)                        # the catch
    B.done(); B = Batch(f"{name}_Casing"); c = 0.09
    f(a - c, a, z0 - 0.0, z1 + c, 0.0, 0.024); f(b, b + c, z0 - 0.0, z1 + c, 0.0, 0.024); f(a, b, z1, z1 + c, 0.0, 0.024); f(a - c - 0.02, b + c + 0.02, z1 + c, z1 + c + 0.03, 0.0, 0.036)
    f(a, b, z0 - 0.02, z0 + 0.004, -0.205, 0.002)                                            # the sill board in the reveal
    if stool: f(a - c - 0.03, b + c + 0.03, z0 - 0.034, z0 - 0.002, 0.0, 0.14); f(a - c, b + c, z0 - 0.122, z0 - 0.032, 0.0, 0.022)
    return B.done()


def build_window_dressing():
    sash_window("Kitchen_Window", XW, WIN_Y, WIN_Z, WIN_W, WIN_H, stool=False)
    sill = WIN_Z - WIN_H / 2.0; rod_z = WIN_Z + WIN_H / 2.0 + 0.14; hw = WIN_W / 2.0
    B = Batch("Curtain_Rod")
    B.cyl((XW + 0.115, WIN_Y, rod_z), 0.014, 0.014, WIN_W + 0.56, (0.70, 0.56, 0.30, 1.0), axis="Y")
    for s in (-1, 1):
        B.box(XW, XW + 0.12, WIN_Y + s * (hw + 0.21) - 0.012, WIN_Y + s * (hw + 0.21) + 0.012, rod_z - 0.02, rod_z + 0.02, (0.70, 0.56, 0.30, 1.0))
        B.ball((XW + 0.115, WIN_Y + s * (hw + 0.30), rod_z), 0.032, (0.70, 0.56, 0.30, 1.0), seg=8)
    B.done()
    B = Batch("Curtain_Valance"); a, b = WIN_Y - hw - 0.24, WIN_Y + hw + 0.24
    p = [(XW + d, u) for u, d in folds(a, b, 0.136, 0.030, 13, 0.02)]
    B.prism(p, "Z", rod_z - 0.20, rod_z + 0.035, LACE); B.prism([(x + 0.003, y) for x, y in p], "Z", rod_z - 0.225, rod_z - 0.20, RED); B.done()
    for s, nm in ((-1, "S"), (1, "N")):
        o = WIN_Y + s * (hw + 0.22)
        curtain_panel(f"Curtain_Panel_{nm}", XW, 1, o, WIN_Y + s * (hw - 0.16), o - s * 0.13, WIN_Y + s * (hw - 0.02), rod_z - 0.03, sill + 0.42, sill - 0.16, LACE, RED, d=0.085)
    B = Batch("Geranium_Plant"); gy = WIN_Y + 0.68; gx = XW + 0.17; B.cyl((gx, gy, sill + 0.05), 0.048, 0.064, 0.10, TERRACOTTA, 12); B.cyl((gx, gy, sill + 0.098), 0.070, 0.070, 0.022, shade(TERRACOTTA, 1.08), 12); bush(B, gx, gy, 0.085, 0.15, sill + 0.10, (0.32, 0.50, 0.27, 1.0), 5, n=9)
    for k in range(4): a = k * 1.7; B.ball((gx + 0.045 * math.cos(a), gy + 0.045 * math.sin(a), sill + 0.245 + 0.012 * (k % 2)), 0.026, (0.88, 0.22, 0.24, 1.0), noise=0.2, seed=k, seg=6)
    B.done()
    # THE RADIO: "just a radio" — a rounded brown plastic set, handle down, its cord behind it
    rx, ry = XW + 0.17, WIN_Y - 0.50
    make_soft_box("Kitchen_Radio", (rx, ry, sill + 0.075), (0.115, 0.27, 0.15), (0.42, 0.28, 0.20, 1.0), round=0.16)
    B = Batch("Kitchen_Radio_Grille")
    B.box(rx + 0.05, rx + 0.062, ry - 0.115, ry + 0.02, sill + 0.025, sill + 0.125, (0.22, 0.16, 0.12, 1.0))
    for k in range(5): B.box(rx + 0.055, rx + 0.068, ry - 0.112, ry + 0.017, sill + 0.031 + k * 0.019, sill + 0.041 + k * 0.019, (0.50, 0.36, 0.26, 1.0))
    B.done()
    make_cyl("Kitchen_Radio_Dial", (rx + 0.060, ry + 0.077, sill + 0.09), 0.030, 0.014, (0.88, 0.84, 0.72, 1.0), axis='X', segments=16)
    make_box("Kitchen_Radio_Dial_Needle", (rx + 0.069, ry + 0.077, sill + 0.097), (0.004, 0.006, 0.026), RED)
    make_cyl("Kitchen_Radio_Knob", (rx + 0.062, ry + 0.077, sill + 0.038), 0.013, 0.02, (0.20, 0.16, 0.12, 1.0), axis='X', segments=8)
    make_box("Kitchen_Radio_Handle", (rx - 0.01, ry, sill + 0.152), (0.03, 0.20, 0.014), (0.30, 0.20, 0.14, 1.0))


# ── the table ──────────────────────────────────────────────────────
def chair(prefix, cx, cy, face):
    """a kitchen chair: turned legs, a shaped seat, a bowed back of thick spindles, a tied cushion"""
    fx, fy = {"+X": (1, 0), "-X": (-1, 0), "+Y": (0, 1), "-Y": (0, -1)}[face]
    P = lambda u, v, z: (cx + u * -fy + v * fx, cy + u * fx + v * fy, z)       # u across, v toward the front
    B = Batch(f"{prefix}_Frame")
    legs = [(-0.17, 0.17, -0.20, 0.20), (0.17, 0.17, 0.20, 0.20), (-0.15, -0.16, -0.19, -0.21), (0.15, -0.16, 0.19, -0.21)]
    foot = []
    for tu, tv, bu, bv in legs:
        at = lambda t: P(bu + (tu - bu) * t, bv + (tv - bv) * t, 0.43 * t)
        for t0, t1, r0, r1 in ((0.0, 0.30, 0.014, 0.021), (0.30, 0.42, 0.021, 0.017), (0.42, 0.75, 0.017, 0.025), (0.75, 1.0, 0.025, 0.018)):
            a, b = at(t0), at(t1); ring = lambda c, r: [(c[0] + r * math.cos(math.tau * i / 8), c[1] + r * math.sin(math.tau * i / 8), c[2]) for i in range(8)]
            B.loft([ring(a, r0), ring(b, r1)], OAK)
        foot.append(at)
    B.tube([foot[0](0.36), foot[2](0.36)], 0.012, OAK_DK); B.tube([foot[1](0.36), foot[3](0.36)], 0.012, OAK_DK)
    m0, m1 = [tuple((p + q) / 2 for p, q in zip(foot[a](0.36), foot[b](0.36))) for a, b in ((0, 2), (1, 3))]; B.tube([m0, m1], 0.012, OAK_DK)
    B.tube([foot[2](0.52), foot[3](0.52)], 0.012, OAK_DK)
    # the back leans and bows
    top = lambda u: (u * 1.10, -0.255 - 0.035 * (1 - (u / 0.19) ** 2))
    for s in (-1, 1): B.tube([P(s * 0.175, -0.17, 0.44), P(s * 0.185, -0.205, 0.72), P(top(s * 0.18)[0], top(s * 0.18)[1], 1.00)], 0.017, OAK, 8)
    for k in range(4):
        u = -0.105 + k * 0.07; a = top(u); B.tube([P(u, -0.178, 0.44), P(u * 1.03, -0.215, 0.70), P(a[0], a[1], 0.955)], 0.0115, OAK, 6)
    n = 8; pts = [top(-0.205 + 0.41 * i / n) for i in range(n + 1)]
    ring = [(u, v + 0.014) for u, v in pts] + [(u, v - 0.014) for u, v in reversed(pts)]
    w = [P(u, v, 0)[:2] for u, v in ring]
    if _area(w) < 0: w = w[::-1]
    B.loft([[(x, y, z) for x, y in w] for z in (0.95, 0.965, 1.03, 1.045)], OAK)
    B.done()
    make_soft_box(f"{prefix}_Seat", (cx, cy, 0.445), (0.43, 0.42, 0.045), OAK, round=0.25)
    make_soft_box(f"{prefix}_Cushion", (cx + 0.01 * fx, cy + 0.01 * fy, 0.483), (0.37, 0.37, 0.055), (0.72, 0.18, 0.16, 1.0), round=0.30, puff=0.15)


def build_table():
    top = 0.745; n = 48
    # the oilcloth: flat on the top, hanging in soft folds past the edge
    def ring(r, amp, z, k=9): return [(TX + (r + amp * math.sin(k * a)) * math.cos(a), TY + (r + amp * math.sin(k * a)) * math.sin(a), z) for a in (math.tau * i / n for i in range(n))]
    B = Batch("Table_Oilcloth")
    B.loft([ring(0.482, 0.0, 0.702), ring(0.490, 0.004, 0.690), ring(0.512, 0.022, 0.585), ring(0.526, 0.022, 0.585), ring(0.514, 0.006, 0.715), ring(0.503, 0.0, 0.738), ring(0.494, 0.0, top)], CLOTH)
    B.done()
    B = Batch("Table_Oilcloth_Hem"); B.loft([ring(0.512, 0.022, 0.586), ring(0.531, 0.022, 0.586), ring(0.531, 0.020, 0.606), ring(0.512, 0.020, 0.606)], RED); B.done()
    # its print: lemons on the branch and pairs of cherries, big enough to be the same from every side
    B = Batch("Table_Oilcloth_Print"); z0, z1 = top - 0.004, top + 0.0012
    def disc(x, y, rx, ry, col, yaw=0.0, seg=8):
        c, s = math.cos(yaw), math.sin(yaw); p = [(rx * math.cos(math.tau * i / seg), ry * math.sin(math.tau * i / seg)) for i in range(seg)]
        B.prism([(TX + x + u * c - v * s, TY + y + u * s + v * c) for u, v in p], "Z", z0, z1, col)
    k = 0
    for j in range(-3, 4):
        for i in range(-3, 4):
            x, y = i * 0.135 + (0.067 if j % 2 else 0.0), j * 0.125
            if x * x + y * y > 0.41 ** 2: continue
            a = 2.4 * _h(i, j, 9)
            if (i + j) % 2 == 0:
                disc(x + 0.026 * math.cos(a + 1.9), y + 0.026 * math.sin(a + 1.9), 0.020, 0.008, (0.30, 0.54, 0.28, 1.0), a + 0.6, 6); disc(x, y, 0.026, 0.018, (0.95, 0.80, 0.20, 1.0), a)
            else:
                disc(x + 0.015, y, 0.011, 0.011, (0.78, 0.14, 0.16, 1.0), 0, 6); disc(x - 0.012, y - 0.012, 0.011, 0.011, (0.78, 0.14, 0.16, 1.0), 0, 6); disc(x, y + 0.017, 0.014, 0.006, (0.30, 0.54, 0.28, 1.0), 0.4, 6)
            k += 1
    B.done()
    # napkins, salt, pepper and the hot sauce, together on the window side: the middle of the table is for hands
    x, y, c = TX - 0.33, TY + 0.10, (0.80, 0.70, 0.40, 1.0); B = Batch("Napkin_Holder")
    B.box(x - 0.040, x + 0.040, y - 0.070, y + 0.070, top - 0.002, top + 0.012, c); B.box(x - 0.026, x + 0.026, y - 0.062, y + 0.062, top + 0.012, top + 0.088, (0.98, 0.96, 0.90, 1.0))
    for q in (-1, 1): B.prism([(y - 0.070, top + 0.006), (y + 0.070, top + 0.006), (y + 0.070, top + 0.065), (y + 0.045, top + 0.098), (y - 0.045, top + 0.098), (y - 0.070, top + 0.065)], "X", x + q * 0.028, x + q * 0.038, c)
    B.done()
    for nm, x, y, c in (("Salt_Shaker", TX - 0.285, TY + 0.225, (0.94, 0.94, 0.92, 1.0)), ("Pepper_Shaker", TX - 0.235, TY + 0.262, (0.30, 0.24, 0.20, 1.0))): make_lathe(nm, (x, y, top), [(0.0, 0.0), (0.020, 0.0), (0.021, 0.02), (0.016, 0.055), (0.019, 0.066), (0.0, 0.066)], c, segments=10); make_lathe(nm + "_Cap", (x, y, top + 0.066), [(0.0, 0.0), (0.020, 0.0), (0.019, 0.012), (0.010, 0.021), (0.0, 0.021)], CHROME, segments=10)
    B = Batch("Hot_Sauce_Bottle"); x, y = TX - 0.180, TY + 0.310; B.cyl((x, y, top + 0.045), 0.023, 0.023, 0.090, (0.78, 0.30, 0.12, 1.0), 10); B.cyl((x, y, top + 0.105), 0.023, 0.011, 0.030, (0.78, 0.30, 0.12, 1.0), 10); B.cyl((x, y, top + 0.133), 0.0125, 0.0115, 0.026, (0.30, 0.48, 0.26, 1.0), 8); B.cyl((x, y, top + 0.048), 0.0245, 0.0245, 0.048, (0.94, 0.78, 0.30, 1.0), 10); B.done()
    chair("Chair_Diego", TX + 0.76, TY, "-X"); chair("Chair_Graciela", TX, TY + 0.76, "-Y"); chair("Chair_Guest", TX, TY - 0.76, "+Y")


def dress_table_afternoon():
    """ch 1: the rosary she isn't using, the old cordless phone charging, the conchas"""
    top = 0.745
    B = Batch("Rosary_Beads"); cx, cy = TX - 0.03, TY + 0.135
    n = 30; loop = [(cx + 0.085 * math.cos(math.tau * i / n) + 0.012 * math.sin(3 * math.tau * i / n), cy + 0.055 * math.sin(math.tau * i / n)) for i in range(n)]
    for i, (x, y) in enumerate(loop): B.ball((x, y, top + 0.0065), 0.0098 if i % 10 == 0 else 0.0084, (0.30, 0.20, 0.14, 1.0) if i % 10 else (0.70, 0.56, 0.30, 1.0), seg=6, rings=3)
    for k in range(4): B.ball((cx + 0.004 * k, cy - 0.066 - k * 0.0145, top + 0.0065), 0.0082, (0.30, 0.20, 0.14, 1.0), seg=6)
    B.done()
    B = Batch("Rosary_Cross"); a, b = cx + 0.018, cy - 0.150
    B.box(a - 0.005, a + 0.005, b - 0.030, b + 0.026, top - 0.002, top + 0.007, (0.70, 0.56, 0.30, 1.0)); B.box(a - 0.018, a + 0.018, b + 0.002, b + 0.012, top - 0.002, top + 0.0075, (0.70, 0.56, 0.30, 1.0)); B.done()
    # the charger: a wedge with a cradle lip, its green light on the front edge, the cord off the table to the socket by the window
    px, py = TX - 0.22, TY - 0.16
    B = Batch("Cordless_Base"); B.prism([(py - 0.085, top - 0.002), (py + 0.085, top - 0.002), (py + 0.085, top + 0.034), (py + 0.05, top + 0.034), (py - 0.055, top + 0.026), (py - 0.085, top + 0.016)], "X", px - 0.055, px + 0.055, (0.22, 0.22, 0.24, 1.0))
    for s in (-1, 1): B.box(px + s * 0.030, px + s * 0.044, py - 0.045, py + 0.075, top + 0.02, top + 0.042, (0.17, 0.17, 0.19, 1.0))
    B.done()
    make_rot_box("Cordless_Charge_Light", (px + 0.030, py - 0.071, top + 0.0225), (0.018, 0.010, 0.006), (0.30, 0.96, 0.40, 1.0), roll=0.32)
    e, sy = (-0.81, -0.586), py - 0.15; P = lambda r, z: (TX + e[0] * r, TY + e[1] * r, z)
    make_tube("Cordless_Cord", [(px - 0.045, py - 0.04, top + 0.010), P(0.36, top + 0.008), P(0.44, top + 0.008), P(0.492, top + 0.006), P(0.514, top - 0.010), P(0.527, top - 0.045), P(0.534, 0.60), P(0.540, 0.50), P(0.560, 0.41), (XW + 0.24, sy + 0.01, 0.345),
                                (XW + 0.13, sy, 0.315), (XW + 0.04, sy, 0.31)], 0.0078, (0.20, 0.20, 0.21, 1.0), segments=6)
    B = Batch("Cordless_Socket"); B.box(XW, XW + 0.008, sy - 0.038, sy + 0.038, 0.255, 0.375, WHITE); B.box(XW, XW + 0.05, sy - 0.02, sy + 0.02, 0.285, 0.335, (0.16, 0.16, 0.17, 1.0)); B.done()
    # "There's conchas. Eat one, you look like paper."
    T = "__ramos_kitchen_morning"; x, y = TX + 0.13, TY - 0.27
    make_lathe("Concha_Plate" + T, (x, y, top), [(0.0, 0.0), (0.07, 0.0), (0.125, 0.018), (0.121, 0.022), (0.066, 0.006), (0.0, 0.006)], (0.93, 0.90, 0.82, 1.0), segments=20)
    for k, (dx, dy, dz, col) in enumerate(((-0.048, 0.012, 0.0, (0.92, 0.58, 0.62, 1.0)), (0.045, 0.034, 0.0, (0.97, 0.90, 0.74, 1.0)), (0.018, -0.052, 0.002, (0.95, 0.80, 0.42, 1.0)))):
        B = Batch(f"Concha_{k}" + T); c = (x + dx, y + dy, top + 0.008 + dz)
        B.ball((c[0], c[1], c[2] + 0.012), 0.047, (0.80, 0.56, 0.32, 1.0), squash=0.60, seg=12, rings=6)
        for q in range(7):              # the sugar shell, scored
            a = k * 1.3 + (q - 3) * 0.36; path = []
            for t in range(4):
                u = -0.036 + 0.072 * t / 3.0; w = (q - 3) * 0.0125 * (0.45 + 0.55 * t / 3.0); r2 = max(0.0, 1.0 - (u * u + w * w) / 0.049 ** 2); ca, sa = math.cos(k * 1.3), math.sin(k * 1.3)
                path.append((c[0] + u * ca - w * sa, c[1] + u * sa + w * ca, c[2] + 0.013 + 0.0282 * math.sqrt(r2)))
            B.tube(path, 0.0060, col, 4)
        B.done()


# ── the counter ────────────────────────────────────────────────────
def build_counter():
    """the long base cabinet round a real sink: two steel bowls 17 cm deep"""
    x0, x1, y0, y1 = XW, 0.50, K.CAB_Y0, YN; sx, sy0, sy1 = -1.00, 4.38, 4.78; top_c, edge = (0.86, 0.80, 0.68, 1.0), TOP_Z
    B = Batch("Counter_W_Body"); s0, s1 = sx - 0.40, sx + 0.40
    B.box(x0, s0, y0, y1, 0.10, 0.88, OAK_DK); B.box(s1, x1, y0, y1, 0.10, 0.88, OAK_DK); B.box(s0, s1, y0, y1, 0.10, 0.70, OAK_DK); B.box(s0, s1, y0, sy0 - 0.02, 0.70, 0.88, OAK_DK); B.box(s0, s1, sy1 + 0.02, y1, 0.70, 0.88, OAK_DK); B.done()
    B = Batch("Counter_W_Top"); f = y0 - 0.04
    B.box(x0, s0, f, y1, 0.88, edge, top_c); B.box(s1, x1, f, y1, 0.88, edge, top_c); B.box(s0, s1, f, sy0, 0.88, edge, top_c); B.box(s0, s1, sy1, y1, 0.88, edge, top_c); B.done()
    ST, SD = (0.74, 0.75, 0.76, 1.0), (0.60, 0.62, 0.64, 1.0); B = Batch("Sink_Basin")
    for a, b in ((s0, sx - 0.015), (sx + 0.015, s1)):
        i0, i1 = a + 0.02, b - 0.02; B.box(a, b, sy0 - 0.02, sy1 + 0.02, 0.70, 0.735, SD)
        B.box(a, i0, sy0 - 0.02, sy1 + 0.02, 0.735, 0.924, ST); B.box(i1, b, sy0 - 0.02, sy1 + 0.02, 0.735, 0.924, ST); B.box(i0, i1, sy0 - 0.02, sy0 + 0.01, 0.735, 0.924, ST); B.box(i0, i1, sy1 - 0.01, sy1 + 0.02, 0.735, 0.924, ST)
        B.cyl(((a + b) / 2, 4.58, 0.738), 0.042, 0.042, 0.008, (0.30, 0.31, 0.33, 1.0), 12)
    B.box(sx - 0.015, sx + 0.015, sy0, sy1, 0.735, 0.918, ST); B.done()
    B = Batch("Sink_Rim"); r = 0.045
    for a in ((s0 - r, s1 + r, sy0 - r, sy0 + 0.004), (s0 - r, s1 + r, sy1 - 0.004, sy1 + r), (s0 - r, s0 + 0.004, sy0, sy1), (s1 - 0.004, s1 + r, sy0, sy1), (sx - 0.022, sx + 0.022, sy0, sy1)): B.box(*a, TOP_Z - 0.002, TOP_Z + 0.010, CHROME)
    B.done()
    # the drying rack: a tray and thick coated wire
    rx, W = -0.28, (0.88, 0.88, 0.86, 1.0); B = Batch("Dish_Rack")
    B.box(rx - 0.21, rx + 0.21, 4.45, 4.79, TOP_Z - 0.002, TOP_Z + 0.018, (0.90, 0.90, 0.88, 1.0))
    for y in (4.47, 4.77):
        B.tube([(rx - 0.20, y, TOP_Z + 0.14), (rx + 0.20, y, TOP_Z + 0.14)], 0.009, W)
        for k in range(6): B.tube([(rx - 0.20 + k * 0.08, y, TOP_Z + 0.01), (rx - 0.20 + k * 0.08, y, TOP_Z + 0.14)], 0.009, W, 5)
    for x in (rx - 0.20, rx + 0.20): B.tube([(x, 4.47, TOP_Z + 0.14), (x, 4.77, TOP_Z + 0.14)], 0.009, W)
    for k in range(4): B.tube([(rx - 0.155 + k * 0.06, 4.47, TOP_Z + 0.03), (rx - 0.155 + k * 0.06, 4.77, TOP_Z + 0.03)], 0.009, W, 5)
    B.done()
    for k in range(4):
        x = rx - 0.13 + k * 0.06; c = ((0.94, 0.92, 0.86, 1.0), (0.30, 0.46, 0.62, 1.0))[k % 2]; B = Batch(f"Dish_Rack_Plate_{k}")
        B.cyl((x, 4.62, TOP_Z + 0.15), 0.115, 0.110, 0.016, c, 18, "X"); B.cyl((x + 0.007, 4.62, TOP_Z + 0.15), 0.07, 0.07, 0.008, shade(c, 0.9), 14, "X"); B.done()
    for k in range(2):
        c = (0.86, 0.36, 0.22, 1.0) if k else (0.24, 0.42, 0.60, 1.0); x = rx + 0.115; y = 4.545 + k * 0.13; B = Batch(f"Dish_Rack_Cup_{k}")
        B.cyl((x, y, TOP_Z + 0.075), 0.043, 0.034, 0.10, c, 12); B.tube([(x + 0.036, y, TOP_Z + 0.105), (x + 0.066, y, TOP_Z + 0.095), (x + 0.066, y, TOP_Z + 0.06), (x + 0.040, y, TOP_Z + 0.05)], 0.008, c); B.done()
    # mugs on their hooks
    for k, c in enumerate(((0.86, 0.80, 0.30, 1.0), (0.26, 0.40, 0.62, 1.0), (0.82, 0.34, 0.24, 1.0), (0.94, 0.92, 0.88, 1.0))):
        x = sx - 0.27 + k * 0.18; y = YN - 0.15; B = Batch(f"Hanging_Mug_{k}")
        B.cyl((x, y, 1.548), 0.040, 0.040, 0.09, c, 12); B.tube([(x - 0.035, y, 1.575), (x - 0.062, y, 1.585), (x - 0.066, y, 1.545), (x - 0.036, y, 1.52)], 0.0085, c); B.tube([(x - 0.045, y, 1.648), (x - 0.045, y, 1.60), (x - 0.062, y, 1.592)], 0.008, BRASS, 5); B.done()
    make_cyl("Paper_Towel_Roll", (-1.70, YN - 0.36, 1.40), 0.062, 0.26, (0.98, 0.98, 0.96, 1.0), axis='X', segments=16)
    # the serape on the floor, with its fringe
    B = Batch("Rug_Runner"); cols = ((0.72, 0.18, 0.18), (0.94, 0.70, 0.20), (0.20, 0.46, 0.44), (0.92, 0.88, 0.80), (0.62, 0.16, 0.36), (0.20, 0.46, 0.44), (0.94, 0.70, 0.20), (0.72, 0.18, 0.18))
    for k, c in enumerate(cols): B.box(sx - 0.60 + k * 0.15, sx - 0.45 + k * 0.15, 3.54, 4.16, -0.004, 0.012, c + (1.0,))
    for s, x in ((-1, sx - 0.60), (1, sx + 0.60)):
        for j in range(15): B.box(x, x + s * 0.055, 3.555 + j * 0.0415, 3.582 + j * 0.0415, -0.004, 0.008, (0.92, 0.88, 0.80, 1.0))
    B.done()
    # the rooster on the cabinet, a pottery one
    B = Batch("Cab_Top_Rooster"); rx, ry, c = -0.20, YN - 0.17, (0.90, 0.84, 0.72, 1.0)
    B.cyl((rx, ry, 2.262), 0.085, 0.060, 0.044, (0.30, 0.44, 0.34, 1.0), 12); B.ball((rx, ry, 2.35), 0.085, c, seg=10, rings=6, sx=1.15, sy=0.75); B.cyl((rx + 0.075, ry, 2.42), 0.050, 0.028, 0.13, c, 8); B.ball((rx + 0.088, ry, 2.482), 0.036, c, seg=8)
    B.rbox((rx + 0.130, ry, 2.478), (0.032, 0.018, 0.018), (0.90, 0.66, 0.20, 1.0)); B.box(rx + 0.05, rx + 0.115, ry - 0.010, ry + 0.010, 2.505, 2.545, (0.80, 0.16, 0.14, 1.0)); B.box(rx + 0.105, rx + 0.128, ry - 0.009, ry + 0.009, 2.425, 2.462, (0.80, 0.16, 0.14, 1.0))
    for k in range(4): B.rbox((rx - 0.105 - 0.012 * k, ry, 2.385 + 0.022 * k), (0.028, 0.030, 0.17), ((0.18, 0.34, 0.30, 1.0), (0.62, 0.20, 0.16, 1.0))[k % 2], pitch=-0.95 + 0.28 * k)
    B.done()
    B = Batch("Utensil_Spoons"); x, y, z = 1.46, 4.66, TOP_Z + 0.09; wd = (0.66, 0.48, 0.29, 1.0)
    for k, (dx, dy, h, kind) in enumerate(((-0.055, 0.010, 0.27, 0), (0.050, 0.020, 0.30, 1), (-0.010, -0.040, 0.25, 0), (0.020, 0.045, 0.29, 2))):
        e = (x + dx, y + dy, z + h); B.tube([(x + dx * 0.2, y + dy * 0.2, z), e], 0.0095, shade(wd, 0.9 + 0.08 * k), 6)
        if kind == 2: B.box(e[0] - 0.030, e[0] + 0.030, e[1] - 0.007, e[1] + 0.007, e[2] - 0.02, e[2] + 0.075, shade(wd, 0.85))
        else: B.ball((e[0], e[1], e[2] + 0.022), 0.030, shade(wd, 0.95 + 0.08 * k), squash=1.3, sy=0.45, seg=8)
    B.done()
    make_lathe("Sugar_Bowl", (0.32, 4.60, TOP_Z), [(0.0, 0.0), (0.034, 0.0), (0.050, 0.03), (0.046, 0.065), (0.050, 0.070), (0.030, 0.088), (0.010, 0.094), (0.014, 0.106), (0.0, 0.112)], (0.96, 0.94, 0.90, 1.0), segments=14)
    trailing("Pothos", sx + 0.30, YN - 0.12, 1.675, 0.055, ((-0.02, -0.10, 0.30), (0.06, -0.09, 0.40), (0.11, -0.03, 0.22)), 7)
    # the hood: a flared canopy, a lip, two filters, the flue
    B = Batch("Range_Hood"); H, a, b = (0.88, 0.86, 0.82, 1.0), SX - 0.40, SX + 0.40
    B.prism([(YN, 1.57), (YN - 0.50, 1.57), (YN - 0.50, 1.63), (YN - 0.26, 1.80), (YN, 1.80)], "X", a, b, H); B.box(SX - 0.36, SX + 0.02, YN - 0.46, YN - 0.06, 1.560, 1.575, (0.55, 0.56, 0.56, 1.0)); B.box(SX + 0.06, SX + 0.36, YN - 0.46, YN - 0.40, 1.560, 1.575, (0.55, 0.56, 0.56, 1.0))
    B.box(SX - 0.15, SX + 0.15, YN - 0.22, YN, 1.80, 1.985, H); B.box(SX - 0.17, SX + 0.17, YN - 0.24, YN, 1.945, 1.985, shade(H, 0.9)); B.box(SX + 0.24, SX + 0.34, YN - 0.512, YN - 0.498, 1.585, 1.615, (0.20, 0.20, 0.22, 1.0)); B.done()
    make_box("Range_Hood_Lamp_Lens", (SX + 0.20, YN - 0.26, 1.565), (0.16, 0.10, 0.014), (0.98, 0.92, 0.72, 1.0))
    # the dish towel over the oven rail
    B = Batch("Oven_Towel"); tx = SX - 0.12
    p = [(tx - 0.11 + 0.22 * i / 8.0, 4.187 + (0.006 if i % 2 else 0.0)) for i in range(9)]; q = [(x, 4.209) for x, _ in reversed(p)]
    B.prism(p + q, "Z", 0.55, 0.775, (0.92, 0.90, 0.86, 1.0)); B.prism([(x, y - 0.003) for x, y in p] + [(x, y - 0.004) for x, y in q], "Z", 0.60, 0.635, RED); B.box(tx - 0.11, tx + 0.11, 4.187, 4.236, 0.765, 0.783, (0.92, 0.90, 0.86, 1.0)); B.box(tx - 0.11, tx + 0.11, 4.222, 4.240, 0.63, 0.775, (0.92, 0.90, 0.86, 1.0)); B.done()
    # the fridge: door edge, hinges, foot grille
    B = Batch("Fridge_Trim"); fx = 2.03
    B.box(fx - 0.36, fx + 0.355, 4.145, 4.168, 0.012, 0.085, (0.34, 0.33, 0.32, 1.0))
    for k in range(9): B.box(fx - 0.33 + k * 0.075, fx - 0.28 + k * 0.075, 4.138, 4.150, 0.025, 0.070, (0.18, 0.18, 0.18, 1.0))
    B.box(fx + 0.27, fx + 0.36, 4.17, 4.24, 1.755, 1.780, (0.78, 0.76, 0.70, 1.0)); B.box(fx + 0.20, fx + 0.34, 4.150, 4.166, 1.62, 1.66, (0.55, 0.56, 0.58, 1.0)); B.done()


def trailing(name, x, y, z, r, vines, seed, leaves=22, spread=0.11):
    """a potted plant whose vines really hang from the pot"""
    B = Batch(f"{name}_Plant"); h = r * 1.8
    B.cyl((x, y, z + h * 0.45), r * 0.78, r, h * 0.9, TERRACOTTA, 12); B.cyl((x, y, z + h * 0.93), r * 1.12, r * 1.12, h * 0.16, shade(TERRACOTTA, 1.08), 12)
    def leaf(p, a, s): B.rbox(p, (s, s * 0.72, 0.012), shade(LEAF, 0.8 + 0.5 * _h(p[0], p[1], seed)), yaw=a, pitch=0.35 + 0.5 * _h(s, a), roll=0.3 * (_h(a, 3) - 0.5))
    B.ball((x, y, z + h + spread * 0.35), spread * 0.72, shade(LEAF, 0.7), noise=0.25, seed=seed, squash=0.7)
    for i in range(leaves):
        a = i * 2.399; q = spread * math.sqrt((i + 0.5) / leaves) * 1.12; p = (x + math.cos(a) * q, y + math.sin(a) * q, z + h + spread * (0.95 - 0.8 * (q / spread) ** 2)); leaf(p, a, 0.062)
        if q > 0.62 * spread: B.tube([(x + math.cos(a) * q * 0.45, y + math.sin(a) * q * 0.45, z + h + spread * 0.45), p], 0.007, shade(LEAF, 0.72), 5)      # an outer leaf has its stalk
    for k, (dx, dy, dn) in enumerate(vines):
        p = [(x + dx * 0.4, y + dy * 0.4, z + h), (x + dx, y + dy, z + h * 0.9), (x + dx * 1.15, y + dy * 1.12, z + h * 0.9 - dn * 0.5), (x + dx * 1.05, y + dy * 1.15, z + h * 0.9 - dn)]
        B.tube(p, 0.009, shade(LEAF, 0.75), 5); n = max(3, int(dn / 0.055))
        for i in range(n): t = i / n; leaf((x + dx * 1.12 + 0.024 * (1 if i % 2 else -1), y + dy * 1.14, z + h * 0.9 - dn * t), i * 2.1 + k, 0.055)
    return B.done()


# ── the walls ──────────────────────────────────────────────────────
def door_leaf(name, side, at, c, w, h, col, t=0.05, knob=1, lites=False, z=0.008):
    """a stile-and-rail door standing on the wall face or in its hole: `at` is its room face, side the way it looks"""
    s = 1 if side[0] == "+" else -1; X = side[1] == "X"; B = Batch(name); dk = shade(col, 0.86)
    def b(u0, u1, d0, d1, z0, z1, cc): B.box(at + s * d0, at + s * d1, u0, u1, z0, z1, cc) if X else B.box(u0, u1, at + s * d0, at + s * d1, z0, z1, cc)
    u0, u1, st = c - w / 2, c + w / 2, 0.115
    b(u0, u1, -t, -0.018, z, h, dk)                                    # the sunk field, then the frame proud of it
    rails = [(z, 0.24), (0.86, 1.00), (h - 0.12, h)]
    for r0, r1 in rails: b(u0, u1, -0.018, 0.0, r0, r1, col)
    for a0, a1 in ((0.24, 0.86), (1.00, h - 0.12)):
        for v0, v1 in ((u0, u0 + st), (u1 - st, u1)) + (() if lites and a0 > 0.9 else ((c - 0.045, c + 0.045),)): b(v0, v1, -0.018, 0.0, a0, a1, col)
        if lites and a0 > 0.9:                                          # nine lights over two panels
            g0, g1 = u0 + st, u1 - st; b(g0 + 0.01, g1 - 0.01, -0.017, -0.012, a0 + 0.01, a1 - 0.01, (0.62, 0.70, 0.74, 1.0))
            for i in (1, 2): u = g0 + (g1 - g0) * i / 3.0; b(u - 0.013, u + 0.013, -0.014, 0.0, a0, a1, col)
            for i in (1, 2): q = a0 + (a1 - a0) * i / 3.0; b(g0, g1, -0.014, -0.003, q - 0.013, q + 0.013, col)
        else:
            for v0, v1 in ((u0 + st, c - 0.045), (c + 0.045, u1 - st)): b(v0 + 0.035, v1 - 0.035, -0.018, -0.006, a0 + 0.035, a1 - 0.035, col)
    k = c + knob * (w / 2 - 0.06); P = lambda d: (at + s * d, k, 0.96) if X else (k, at + s * d, 0.96)
    B.cyl(P(0.006), 0.030, 0.030, 0.014, BRASS, 12, side[1]); B.cyl(P(0.028), 0.012, 0.012, 0.035, BRASS, 8, side[1]); B.ball(P(0.052), 0.029, BRASS, seg=10, rings=6)
    for q in (0.25, 1.05, h - 0.22): b(c - knob * (w / 2 + 0.0) - 0.012, c - knob * (w / 2) + 0.012, -0.02, 0.008, q - 0.045, q + 0.045, BRASS)
    return B.done()


def garment(name, side, at, u, z, w, h, col, kind="coat", trim=None, d=0.09):
    """clothes on a peg: a coat with its shoulders, sleeves and front edge, or an apron with a bib and a tied waist"""
    s = 1 if side[0] == "+" else -1; X = side[1] == "X"; B = Batch(name)
    W = lambda uu, dd, zz: (at + s * dd, uu, zz) if X else (uu, at + s * dd, zz)
    def body(steps, wave, n=6):
        rings = []
        for t, k, dd, amp in steps:
            hw = w * k / 2; fr = [(u - hw + 2 * hw * i / n, dd * (0.55 + 0.45 * math.sin(math.pi * i / n)) + amp * math.sin(i * wave)) for i in range(n + 1)]
            q = [(at + s * p1, uu) if X else (uu, at + s * p1) for uu, p1 in [(uu, 0.003) for uu, _ in fr] + fr[::-1]]
            if _area(q) < 0: q = q[::-1]
            rings.append([(a, b, z - h * t) for a, b in q])
        B.loft(rings, col)
    def flat(u0, u1, d0, d1, z0, z1, c): a, b = W(u0, d0, 0), W(u1, d1, 0); B.box(a[0], b[0], a[1], b[1], z0, z1, c)
    if kind == "coat":
        body(((1.0, 0.80, d, 0.012), (0.62, 0.74, d, 0.008), (0.30, 0.74, d * 0.95, 0.004), (0.13, 0.86, d * 0.85, 0.0), (0.055, 0.58, d * 0.62, 0.0), (0.0, 0.30, d * 0.45, 0.0)), 2.2)
        for q in (-1, 1):                                              # the sleeves hang beside it
            p = [W(u + q * w * 0.38, d * 0.42, z - h * 0.13), W(u + q * w * 0.49, d * 0.50, z - h * 0.32), W(u + q * w * 0.50, d * 0.55, z - h * 0.68)]; B.tube(p, 0.040, shade(col, 0.92), 7); e = W(u + q * w * 0.50, d * 0.55, z - h * 0.70); B.cyl(e, 0.044, 0.042, 0.05, shade(col, 0.78), 8)
        flat(u - 0.012, u + 0.012, d * 0.7, d + 0.010, z - h * 0.97, z - h * 0.14, shade(col, 0.74)); [flat(u + 0.018, u + 0.036, d * 0.7, d + 0.014, z - h * q - 0.009, z - h * q + 0.009, trim or CREAM) for q in (0.25, 0.40, 0.55, 0.70)]
        flat(u - w * 0.17, u + w * 0.17, 0.004, d * 0.70, z - h * 0.085, z - h * 0.01, shade(col, 0.82)); [flat(u + q * w * 0.22 - 0.05, u + q * w * 0.22 + 0.05, d * 0.6, d + 0.004, z - h * 0.72, z - h * 0.60, shade(col, 0.88)) for q in (-1, 1)]
    else:
        body(((1.0, 1.0, d, 0.012), (0.70, 0.96, d, 0.009), (0.43, 0.84, d * 0.8, 0.004)), 2.2, 9); body(((0.43, 0.84, d * 0.8, 0.0), (0.40, 0.56, d * 0.75, 0.0), (0.16, 0.44, d * 0.6, 0.0)), 1.0, 5)
        B.tube([W(u - w * 0.20, d * 0.35, z - h * 0.17), W(u - w * 0.05, d * 0.5, z - h * 0.02), W(u, d * 0.55, z + 0.006), W(u + w * 0.05, d * 0.5, z - h * 0.02), W(u + w * 0.20, d * 0.35, z - h * 0.17)], 0.011, trim)
        flat(u - w * 0.40, u + w * 0.40, d * 0.3, d * 0.93, z - h * 0.455, z - h * 0.405, trim); flat(u - w * 0.26, u + w * 0.26, d * 0.7, d + 0.016, z - h * 0.76, z - h * 0.56, trim)
    return B.done()


def build_walls():
    # the back door: a panelled leaf with lights, standing open flat against the wall
    y1 = DOOR_E_Y + 0.45
    door_leaf("Back_Door_Open", "-X", XE - 0.055, y1 + 0.43, 0.84, 2.05, (0.90, 0.88, 0.82, 1.0), t=0.055, knob=1, lites=True)
    # the screen door in the frame: its upper light open to the yard but for a fine grey veil
    B = Batch("Screen_Door_Frame"); sx, F, a, b = XE + 0.16, (0.93, 0.93, 0.91, 1.0), DOOR_E_Y - 0.45, y1
    for u0, u1, z0, z1 in ((a, a + 0.085, 0.0, 2.08), (b - 0.085, b, 0.0, 2.08), (a + 0.085, b - 0.085, 1.98, 2.08), (a + 0.085, b - 0.085, 0.90, 1.00), (a + 0.085, b - 0.085, 0.0, 0.16)): B.box(sx - 0.02, sx + 0.02, u0, u1, z0, z1, F)
    B.box(sx - 0.012, sx + 0.012, a + 0.08, b - 0.08, 0.15, 0.91, shade(F, 0.95))
    for k in range(6): B.box(sx - 0.018, sx - 0.008, a + 0.13, b - 0.13, 0.24 + k * 0.105, 0.29 + k * 0.105, shade(F, 0.82))
    B.box(sx - 0.05, sx - 0.018, a + 0.025, a + 0.06, 0.98, 1.14, CHROME); B.cyl((sx - 0.035, a + 0.30, 2.03), 0.016, 0.016, 0.42, (0.30, 0.30, 0.31, 1.0), 8, "Y"); B.done()
    bx("Screen_Door_Mesh_Upper", sx - 0.003, sx + 0.003, a + 0.08, b - 0.08, 1.0, 1.98, (0.52, 0.55, 0.56, 0.16))
    B = Batch("Back_Door_Jamb"); W2 = WHITE
    for u, q in ((a, 1), (b, -1)): B.box(XE - 0.004, BX + 0.015, u + q * 0.0005, u + q * 0.018, 0.016, 2.0795, W2)
    B.box(XE - 0.004, BX + 0.015, a + 0.012, b - 0.012, 2.060, 2.0795, W2); B.box(XE - 0.01, BX + 0.03, a, b, -0.10, 0.016, (0.62, 0.62, 0.60, 1.0)); B.done()
    B = Batch("Back_Door_Mat"); B.box(XE - 0.52, XE - 0.08, 0.84, 1.56, -0.004, 0.016, (0.36, 0.28, 0.20, 1.0)); B.box(XE - 0.48, XE - 0.12, 0.88, 1.52, 0.0, 0.021, (0.48, 0.38, 0.26, 1.0)); B.done()
    # south of the back door: a peg rail with her apron and a straw shopping bag
    B = Batch("Apron_Rail"); B.box(XE - 0.022, XE, 0.16, 0.66, 1.66, 1.73, OAK_DK)
    for u in (0.25, 0.41, 0.57): B.cyl((XE - 0.05, u, 1.695), 0.012, 0.014, 0.06, OAK, 8, "X")
    B.done()
    garment("Apron_Rail_Apron", "-X", XE, 0.29, 1.70, 0.36, 0.86, (0.34, 0.50, 0.62, 1.0), "apron", (0.92, 0.88, 0.78, 1.0))
    B = Batch("Apron_Rail_Bag"); c = (0.74, 0.60, 0.36, 1.0)
    B.prism([(0.44, 1.30), (0.47, 1.02), (0.67, 1.02), (0.70, 1.30)], "X", XE - 0.13, XE - 0.003, c); B.box(XE - 0.135, XE - 0.003, 0.445, 0.695, 1.20, 1.225, RED); B.box(XE - 0.135, XE - 0.003, 0.455, 0.685, 1.12, 1.145, (0.20, 0.46, 0.44, 1.0))
    B.tube([(XE - 0.065, 0.48, 1.29), (XE - 0.062, 0.52, 1.60), (XE - 0.06, 0.57, 1.695), (XE - 0.062, 0.62, 1.60), (XE - 0.065, 0.66, 1.29)], 0.011, shade(c, 0.8)); B.done()
    B = Batch("Trash_Can"); c = (0.86, 0.86, 0.84, 1.0); B.cyl((2.10, YS + 0.24, 0.31), 0.135, 0.165, 0.62, c, 16); B.cyl((2.10, YS + 0.24, 0.635), 0.178, 0.170, 0.04, shade(c, 0.9), 16); B.cyl((2.10, YS + 0.24, 0.68), 0.165, 0.09, 0.05, shade(c, 0.95), 16); B.box(2.06, 2.14, YS + 0.34, YS + 0.46, 0.02, 0.05, (0.3, 0.3, 0.32, 1.0)); B.done()
    # the south wall, under the photographs: a low bench with baskets in it
    B = Batch("South_Bench"); c, x0, x1, y0, yf = (0.60, 0.44, 0.28, 1.0), 0.72, 1.84, YS + 0.003, YS + 0.37
    B.box(x0 - 0.02, x1 + 0.02, y0, yf + 0.02, 0.44, 0.475, c); B.box(x0, x1, y0, yf, 0.07, 0.095, shade(c, 0.85)); B.box(x0, x1, y0, y0 + 0.02, 0.09, 0.44, shade(c, 0.7))
    for u in (x0, (x0 + x1) / 2 - 0.015, x1 - 0.03): B.box(u, u + 0.03, y0, yf, 0.0, 0.44, shade(c, 0.92))
    B.done()
    for k, u in enumerate((x0 + 0.05, (x0 + x1) / 2 + 0.035)):
        B = Batch(f"South_Bench_Basket_{k}"); w = (0.70, 0.55, 0.33, 1.0)
        for j in range(6): B.box(u - 0.006 * (j % 2), u + 0.455 + 0.006 * (j % 2), y0 + 0.03, yf - 0.02 + 0.007 * (j % 2), 0.098 + j * 0.042, 0.140 + j * 0.042, shade(w, 0.88 if j % 2 else 1.0))
        B.box(u + 0.17, u + 0.29, yf - 0.025, yf - 0.006, 0.285, 0.315, shade(w, 0.5)); B.done()
    B = Batch("South_Bench_Towels")
    for k, c in enumerate(((0.90, 0.86, 0.78), (0.42, 0.58, 0.60), (0.92, 0.88, 0.80), (0.80, 0.46, 0.36))): B.box(0.80 + 0.006 * k, 1.12 - 0.004 * k, YS + 0.07, YS + 0.32 - 0.006 * k, 0.475 + k * 0.042, 0.514 + k * 0.042, c + (1.0,))
    B.done()
    # the broom in its corner, on the floor and against the wall
    B = Batch("Broom_Handle"); hx, hy = XW + 0.10, YS + 0.12; B.tube([(hx + 0.13, hy + 0.08, 0.26), (hx, hy - 0.10, 1.42)], 0.013, (0.70, 0.56, 0.32, 1.0), 8); B.done()
    B = Batch("Broom_Head"); c = (0.84, 0.70, 0.36, 1.0); ex, ey = hx + 0.14, hy + 0.09
    ring = lambda w, d, z, ox=0.0: [(ex + ox + sx_ * w, ey + sy_ * d, z) for sx_, sy_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    B.loft([ring(0.155, 0.045, 0.0, 0.01), ring(0.125, 0.042, 0.14), ring(0.05, 0.030, 0.26)], c); B.loft([ring(0.142, 0.046, 0.085), ring(0.132, 0.046, 0.115)], RED); B.done()
    # the calendar's month: weeks and days, two of them ringed
    B = Batch("Calendar_Grid_Lines"); cy = 4.00
    for r in range(6): B.box(XE - 0.0085, XE - 0.004, cy - 0.125, cy + 0.125, 1.240 + r * 0.043, 1.244 + r * 0.043, (0.45, 0.45, 0.47, 1.0))
    for k in range(8): B.box(XE - 0.0085, XE - 0.004, cy - 0.125 + k * 0.0352, cy - 0.121 + k * 0.0352, 1.240, 1.459, (0.45, 0.45, 0.47, 1.0))
    B.done()
    # the hutch's doors: raised panels
    for k in range(2):
        dy = 2.65 + 1.20 * (0.25 + 0.5 * k); x = XE - 0.46; c = (0.40, 0.26, 0.16, 1.0); B = Batch(f"Hutch_Base_Door_{k}")
        B.box(x - 0.012, x, dy - 0.28, dy + 0.28, 0.09, 0.79, shade(c, 0.8))
        for a, b, z0, z1 in ((-0.28, -0.20, 0.09, 0.79), (0.20, 0.28, 0.09, 0.79), (-0.20, 0.20, 0.09, 0.18), (-0.20, 0.20, 0.70, 0.79)): B.box(x - 0.024, x - 0.012, dy + a, dy + b, z0, z1, c)
        B.box(x - 0.021, x - 0.012, dy - 0.15, dy + 0.15, 0.23, 0.65, c); B.ball((x - 0.036, dy + (0.24 if k == 0 else -0.24), 0.52), 0.017, BRASS, seg=8); B.done()
    B = Batch("Hutch_Top_Flowers"); vx, vy = XE - 0.20, 3.25 - 0.30
    for k, (dx, dy, dz, col) in enumerate(((0.0, -0.06, 0.30, (0.92, 0.30, 0.40)), (-0.03, 0.04, 0.33, (0.96, 0.86, 0.30)), (0.02, 0.0, 0.36, (0.92, 0.30, 0.40)), (0.0, 0.08, 0.27, (0.96, 0.96, 0.92)), (-0.06, -0.01, 0.27, (0.96, 0.86, 0.30)))):
        B.tube([(vx, vy, 1.995 + 0.19), (vx + dx, vy + dy, 1.995 + dz)], 0.009, (0.30, 0.46, 0.26, 1.0), 5); B.ball((vx + dx, vy + dy, 1.995 + dz), 0.040, col + (1.0,), noise=0.2, seed=k, seg=8); B.ball((vx + dx, vy + dy, 1.995 + dz + 0.028), 0.016, (0.95, 0.80, 0.30, 1.0), seg=6)
    for a in range(5): B.rbox((vx + 0.05 * math.cos(a * 1.256), vy + 0.05 * math.sin(a * 1.256), 2.235), (0.10, 0.035, 0.014), (0.30, 0.48, 0.28, 1.0), yaw=a * 1.256, pitch=-0.5)
    B.done()
    # the baker's rack: a woven basket of onions, the trailing pothos
    bxx, by = XW + 0.19, 0.95; B = Batch("Bakers_Rack_Onion_Basket"); w = (0.66, 0.50, 0.30, 1.0)
    for j in range(5):
        k = 0.92 + 0.02 * j; B.box(bxx - 0.15 * k - 0.004 * (j % 2), bxx + 0.15 * k + 0.004 * (j % 2), by - 0.20 - 0.18 * k - 0.004 * (j % 2), by - 0.20 + 0.18 * k + 0.004 * (j % 2), 0.13 + j * 0.036, 0.166 + j * 0.036, shade(w, 0.86 if j % 2 else 1.0))
    for k, (dx, dy, c) in enumerate(((-0.07, -0.10, (0.80, 0.56, 0.34)), (0.05, -0.05, (0.86, 0.62, 0.40)), (-0.03, 0.03, (0.62, 0.46, 0.30)), (0.07, 0.08, (0.80, 0.56, 0.34)), (-0.08, 0.11, (0.62, 0.46, 0.30)), (0.02, -0.12, (0.72, 0.30, 0.34)))): B.ball((bxx + dx, by - 0.20 + dy, 0.335), 0.047, c + (1.0,), noise=0.06, seed=k + 70, seg=8)
    B.done()
    trailing("Bakers_Rack_Pothos", bxx, by - 0.24, 1.09, 0.075, ((0.17, -0.05, 0.42), (0.16, 0.06, 0.30), (0.10, -0.16, 0.26)), 71, leaves=30, spread=0.14)
    # Diego's school pictures: head, curls, shoulders. The wedding: the two of them
    hair, skin = (0.12, 0.09, 0.08, 1.0), (0.72, 0.54, 0.40, 1.0)
    for k in range(11):
        px = 0.45 + k * 0.17; pz = 1.18 + k * 0.05 + (0.08 if k % 2 else 0.0); f = YS + 0.0215; B = Batch(f"School_Photo_{k}_Face"); shirt = ((0.80, 0.80, 0.78, 1.0), (0.52, 0.24, 0.22, 1.0), (0.24, 0.34, 0.52, 1.0), (0.30, 0.44, 0.34, 1.0))[k % 4]
        B.prism([(px - 0.040, pz - 0.064), (px + 0.040, pz - 0.064), (px + 0.032, pz - 0.034), (px, pz - 0.024), (px - 0.032, pz - 0.034)], "Y", f - 0.002, f + 0.0012, shirt)
        B.cyl((px, f, pz + 0.012), 0.027, 0.027, 0.004, hair, 10, "Y"); B.cyl((px, f + 0.001, pz + 0.002), 0.019, 0.019, 0.005, skin, 10, "Y"); B.done()
    # the Guadalupe: rays, the blue-green mantle, the rose gown, the moon and the angel under her
    gx, gz, f = -1.70, 1.58, YS + 0.028; oval = lambda x, z, rx, rz, n=18, a0=0.0: [(x + rx * math.cos(a0 + math.tau * i / n), z + rz * math.sin(a0 + math.tau * i / n)) for i in range(n)]
    B = Batch("Guadalupe_Mandorla"); star = [(gx + (0.150 if i % 2 else 0.118) * math.cos(math.tau * i / 36), gz + 0.005 + (0.245 if i % 2 else 0.205) * math.sin(math.tau * i / 36)) for i in range(36)]
    B.prism(star, "Y", f - 0.002, f + 0.002, (0.94, 0.76, 0.30, 1.0)); B.prism(oval(gx, gz + 0.005, 0.098, 0.190), "Y", f, f + 0.004, (0.97, 0.86, 0.52, 1.0)); B.done()
    B = Batch("Guadalupe_Figure_Shape"); M, R, SK = (0.16, 0.40, 0.42, 1.0), (0.82, 0.46, 0.46, 1.0), (0.62, 0.45, 0.34, 1.0)
    B.prism([(gx - 0.062, gz - 0.150), (gx + 0.062, gz - 0.150), (gx + 0.070, gz - 0.02), (gx + 0.052, gz + 0.085), (gx + 0.034, gz + 0.150), (gx, gz + 0.170), (gx - 0.034, gz + 0.150), (gx - 0.052, gz + 0.085), (gx - 0.070, gz - 0.02)], "Y", f + 0.002, f + 0.006, M)
    B.prism([(gx - 0.036, gz - 0.150), (gx + 0.036, gz - 0.150), (gx + 0.024, gz + 0.090), (gx - 0.024, gz + 0.090)], "Y", f + 0.004, f + 0.008, R); B.prism(oval(gx, gz + 0.120, 0.019, 0.025, 10), "Y", f + 0.004, f + 0.009, SK); B.prism([(gx - 0.014, gz + 0.020), (gx + 0.014, gz + 0.020), (gx, gz + 0.062)], "Y", f + 0.006, f + 0.011, SK)
    B.prism([(gx + 0.085 * math.cos(a), gz - 0.145 + 0.045 * math.sin(a)) for a in (math.pi + math.pi * i / 8 for i in range(9))] + [(gx + 0.075 * math.cos(a), gz - 0.140 + 0.022 * math.sin(a)) for a in (2 * math.pi - math.pi * i / 8 for i in range(9))], "Y", f + 0.004, f + 0.009, (0.16, 0.16, 0.18, 1.0)); B.prism(oval(gx, gz - 0.200, 0.022, 0.024, 10), "Y", f + 0.002, f + 0.007, SK); [B.prism([(gx + q * 0.016, gz - 0.205), (gx + q * 0.075, gz - 0.185), (gx + q * 0.060, gz - 0.225)], "Y", f + 0.002, f + 0.006, (0.72, 0.30, 0.28, 1.0)) for q in (-1, 1)]; B.done()
    # the Sacred Heart: halo, white tunic under a red mantle, the heart
    hy, hz, f = 3.95, 1.70, XW + 0.028; B = Batch("Sacred_Heart_Figure"); ov = lambda y, z, ry, rz, n=14: [(y + ry * math.cos(math.tau * i / n), z + rz * math.sin(math.tau * i / n)) for i in range(n)]
    B.prism([(hy - 0.125, hz - 0.190), (hy + 0.125, hz - 0.190), (hy + 0.105, hz + 0.005), (hy + 0.045, hz + 0.055), (hy - 0.045, hz + 0.055), (hy - 0.105, hz + 0.005)], "X", f - 0.002, f + 0.002, (0.70, 0.22, 0.18, 1.0)); B.prism([(hy - 0.060, hz - 0.190), (hy + 0.050, hz - 0.190), (hy + 0.032, hz + 0.050), (hy - 0.032, hz + 0.050)], "X", f, f + 0.005, (0.92, 0.88, 0.78, 1.0))
    B.prism(ov(hy, hz + 0.105, 0.044, 0.062), "X", f - 0.001, f + 0.004, (0.30, 0.19, 0.12, 1.0)); B.prism(ov(hy, hz + 0.105, 0.028, 0.040, 10), "X", f + 0.002, f + 0.007, (0.76, 0.58, 0.44, 1.0)); B.done()
    B = Batch("Sacred_Heart_Halo"); B.prism(ov(hy, hz + 0.115, 0.080, 0.078, 20), "X", f - 0.003, f, (0.96, 0.80, 0.36, 1.0)); B.done()
    B = Batch("Sacred_Heart_Heart"); B.prism([(hy, hz - 0.075), (hy + 0.026, hz - 0.035), (hy + 0.014, hz - 0.018), (hy, hz - 0.028), (hy - 0.014, hz - 0.018), (hy - 0.026, hz - 0.035)], "X", f + 0.003, f + 0.009, (0.90, 0.16, 0.12, 1.0)); B.done()
    # a mitt and two quilted potholders on their pegs
    B = Batch("Potholder_Hook_Mitts"); x = XW + 0.024
    for k, (u, c) in enumerate(((hy - 0.10, (0.74, 0.20, 0.18)), (hy + 0.10, (0.24, 0.42, 0.62)))):
        B.box(x, x + 0.022, u - 0.043, u + 0.043, 1.165, 1.262, c + (1.0,)); B.box(x, x + 0.026, u - 0.030, u + 0.030, 1.180, 1.247, shade(c, 1.35)); B.box(x + 0.004, x + 0.016, u - 0.012, u + 0.012, 1.255, 1.305, shade(c, 0.8))
    B.prism([(hy - 0.030, 1.255), (hy + 0.030, 1.255), (hy + 0.034, 1.14), (hy + 0.058, 1.125), (hy + 0.052, 1.095), (hy + 0.030, 1.10), (hy + 0.022, 1.045), (hy - 0.022, 1.045), (hy - 0.036, 1.09)], "X", x, x + 0.028, (0.94, 0.72, 0.24, 1.0)); B.box(x, x + 0.032, hy - 0.033, hy + 0.033, 1.225, 1.262, (0.92, 0.88, 0.80, 1.0)); B.box(x + 0.004, x + 0.016, hy - 0.010, hy + 0.010, 1.255, 1.305, (0.80, 0.60, 0.20, 1.0)); B.done()
    B = Batch("Dustpan"); c = (0.26, 0.46, 0.62, 1.0); dx = XW + 0.40; B.prism([(dx - 0.13, 0.0), (dx + 0.13, 0.0), (dx + 0.095, 0.25), (dx + 0.025, 0.28), (dx + 0.018, 0.42), (dx - 0.018, 0.42), (dx - 0.025, 0.28), (dx - 0.095, 0.25)], "Y", YS + 0.013, YS + 0.034, c); B.box(dx - 0.125, dx + 0.125, YS + 0.013, YS + 0.075, 0.0, 0.03, shade(c, 0.85)); [B.box(dx + q * 0.112 - 0.012, dx + q * 0.112 + 0.012, YS + 0.013, YS + 0.075, 0.0, 0.20, shade(c, 0.9)) for q in (-1, 1)]; B.done()
    B = Batch("Wedding_Photo_Couple"); f = YS + 0.028; dk, wh, sk = (0.30, 0.25, 0.20, 1.0), (0.90, 0.86, 0.76, 1.0), (0.74, 0.62, 0.50, 1.0); x, z = 1.30, 0.92
    B.prism([(x + 0.005, z - 0.17), (x + 0.10, z - 0.17), (x + 0.095, z + 0.02), (x + 0.05, z + 0.045), (x + 0.01, z + 0.02)], "Y", f - 0.003, f, dk); B.cyl((x + 0.052, f - 0.001, z + 0.078), 0.030, 0.030, 0.003, dk, 10, "Y"); B.cyl((x + 0.052, f, z + 0.068), 0.024, 0.024, 0.004, sk, 10, "Y")
    B.prism([(x - 0.115, z - 0.17), (x + 0.02, z - 0.17), (x - 0.012, z + 0.06), (x - 0.045, z + 0.085), (x - 0.078, z + 0.06)], "Y", f - 0.002, f + 0.0012, wh); B.cyl((x - 0.045, f + 0.001, z + 0.045), 0.022, 0.022, 0.004, sk, 10, "Y"); B.cyl((x - 0.035, f + 0.002, z - 0.05), 0.022, 0.022, 0.004, (0.98, 0.96, 0.90, 1.0), 8, "Y"); B.done()


# ── the ceiling ────────────────────────────────────────────────────
def build_ceiling():
    fx, fy, M = 0.50, 2.40, (0.70, 0.56, 0.30, 1.0)
    make_cyl("Ceiling_Fan_Downrod", (fx, fy, CEIL - 0.20), 0.016, 0.28, M, segments=8)
    for k in range(5):
        a = k * math.tau / 5.0 + 0.3; ca, sa = math.cos(a), math.sin(a); B = Batch(f"Ceiling_Fan_Blade_{k}"); z = CEIL - 0.375
        plan = [(0.20, -0.045), (0.34, -0.070), (0.66, -0.078), (0.70, -0.055), (0.705, 0.055), (0.66, 0.078), (0.34, 0.070), (0.20, 0.045)]
        B.loft([[(fx + u * ca - v * sa, fy + u * sa + v * ca, z + h + v * 0.18) for u, v in plan] for h in (-0.011, 0.011)], OAK)
        B.rbox((fx + 0.17 * ca, fy + 0.17 * sa, z - 0.016), (0.16, 0.045, 0.022), M, yaw=a); B.done()
    B = Batch("Table_Pendant_Cord"); C = (0.62, 0.40, 0.22, 1.0); B.cyl((TX, TY, CEIL - 0.34), 0.013, 0.013, 0.66, C, 8); B.ball((TX, TY, CEIL - 0.63), 0.030, C, seg=10); B.done()
    make_lathe("Table_Pendant_Shade", (TX, TY, CEIL - 0.86), [(0.205, 0.0), (0.190, 0.065), (0.135, 0.150), (0.060, 0.205), (0.030, 0.220), (0.0, 0.220), (0.0, 0.198), (0.050, 0.188), (0.122, 0.135), (0.174, 0.055), (0.187, 0.0)],
               (0.86, 0.52, 0.22, 1.0), segments=24, loop=True)
    B = Batch("Smoke_Detector"); B.cyl((1.40, 1.20, CEIL - 0.018), 0.050, 0.068, 0.036, (0.94, 0.94, 0.92, 1.0), 16); B.cyl((1.40, 1.20, CEIL - 0.038), 0.012, 0.012, 0.008, (0.80, 0.20, 0.16, 1.0), 8); B.done()
    B = Batch("Ceiling_Vent"); x, y = -0.40, 4.02
    for a in ((x - 0.17, x + 0.17, y - 0.12, y - 0.09), (x - 0.17, x + 0.17, y + 0.09, y + 0.12), (x - 0.17, x - 0.14, y - 0.09, y + 0.09), (x + 0.14, x + 0.17, y - 0.09, y + 0.09)): B.box(*a, CEIL - 0.022, CEIL, (0.92, 0.92, 0.90, 1.0))
    B.box(x - 0.14, x + 0.14, y - 0.09, y + 0.09, CEIL - 0.004, CEIL, (0.30, 0.30, 0.30, 1.0))
    for k in range(5): B.rbox((x, y - 0.07 + k * 0.035, CEIL - 0.012), (0.28, 0.026, 0.006), (0.86, 0.86, 0.84, 1.0), roll=0.5)
    B.done()
    make_lathe("Hall_Ceiling_Light", (-0.40, HALL_S + 0.70, CEIL - 0.115), [(0.0, 0.0), (0.09, 0.015), (0.145, 0.06), (0.155, 0.09), (0.165, 0.115), (0.0, 0.115)], (0.96, 0.92, 0.80, 1.0), segments=20)
    make_lathe("Living_Ceiling_Light", (-0.60, -4.6, CEIL - 0.125), [(0.0, 0.0), (0.12, 0.018), (0.19, 0.07), (0.20, 0.10), (0.21, 0.125), (0.0, 0.125)], (0.96, 0.92, 0.80, 1.0), segments=20)


# ── the hall and the stair ─────────────────────────────────────────
def build_hall():
    door_leaf("Front_Door", "+X", -2.44, -0.80, 0.95, 2.08, (0.46, 0.28, 0.17, 1.0), t=0.06, knob=1)
    casing("Front_Door_Casing", "+X", -2.40, -0.80, 0.95, 0.0, 2.08, k=0.085)
    B = Batch("Front_Door_Deadbolt"); B.cyl((-2.432, -0.385, 1.16), 0.028, 0.028, 0.03, BRASS, 12, "X"); B.box(-2.43, -2.40, -0.392, -0.378, 1.135, 1.185, BRASS); B.done()
    make_cyl("Front_Door_Peephole", (-2.436, -0.80, 1.52), 0.014, 0.014, BRASS, axis='X', segments=10)
    B = Batch("Front_Door_Jamb")
    for y in (-1.275, -0.325): B.box(-2.60, -2.40, y - 0.012, y + 0.012, 0.0, 2.08, WHITE)
    B.box(-2.60, -2.40, -1.275, -0.325, 2.068, 2.092, WHITE); B.box(-2.62, -2.38, -1.275, -0.325, -0.10, 0.012, OAK_DK); B.done()
    B = Batch("Front_Door_Mat"); B.box(-2.34, -1.96, -1.14, -0.46, -0.004, 0.018, (0.30, 0.26, 0.22, 1.0)); B.box(-2.31, -1.99, -1.11, -0.49, 0.0, 0.023, (0.44, 0.38, 0.30, 1.0)); B.done()
    # coats on pegs west of the kitchen doorway, a shoe bench under them, the umbrella stand by the front door
    B = Batch("Hall_Coat_Rail"); B.box(-2.02, -1.12, -0.122, -0.10, 1.66, 1.75, WALNUT)
    for x in (-1.88, -1.68, -1.47, -1.22): B.cyl((x, -0.155, 1.70), 0.016, 0.013, 0.07, BRASS, 8, "Y")
    B.done()
    garment("Hall_Coat_Cardigan", "-Y", -0.10, -1.88, 1.71, 0.42, 0.72, (0.50, 0.32, 0.40, 1.0), d=0.11)
    garment("Hall_Coat_Rain", "-Y", -0.10, -1.47, 1.71, 0.40, 1.00, (0.40, 0.46, 0.40, 1.0), d=0.10, trim=(0.24, 0.24, 0.22, 1.0))
    B = Batch("Hall_Coat_Hat"); B.cyl((-1.20, -0.140, 1.62), 0.150, 0.150, 0.016, (0.80, 0.68, 0.44, 1.0), 18, "Y"); B.cyl((-1.20, -0.185, 1.62), 0.075, 0.088, 0.09, (0.80, 0.68, 0.44, 1.0), 14, "Y"); B.cyl((-1.20, -0.160, 1.62), 0.092, 0.092, 0.024, (0.30, 0.22, 0.18, 1.0), 14, "Y"); B.done()
    B = Batch("Hall_Shoe_Bench"); c = WALNUT; B.box(-2.02, -1.12, -0.37, -0.115, 0.42, 0.455, c); B.box(-2.02, -1.12, -0.36, -0.125, 0.14, 0.165, shade(c, 0.9))
    for x in (-2.0, -1.18): B.box(x, x + 0.04, -0.36, -0.32, 0.0, 0.42, c); B.box(x, x + 0.04, -0.165, -0.125, 0.0, 0.42, c)
    for x, col in ((-1.86, (0.20, 0.17, 0.15)), (-1.74, (0.20, 0.17, 0.15)), (-1.52, (0.62, 0.30, 0.26)), (-1.41, (0.62, 0.30, 0.26))): B.ball((x, -0.255, 0.198), 0.046, col + (1.0,), squash=0.75, sy=2.1, seg=8); B.cyl((x, -0.195, 0.225), 0.042, 0.036, 0.05, col + (1.0,), 8)
    B.done()
    make_soft_box("Hall_Shoe_Bench_Cushion", (-1.57, -0.243, 0.480), (0.86, 0.24, 0.05), (0.58, 0.26, 0.22, 1.0), round=0.3)
    B = Batch("Hall_Umbrella_Stand"); x, y = -2.24, -1.36; B.cyl((x, y, 0.24), 0.085, 0.10, 0.48, TALAVERA_BLUE, 14); B.cyl((x, y, 0.36), 0.0995, 0.1005, 0.05, CREAM, 14); B.cyl((x, y, 0.12), 0.092, 0.0935, 0.04, TALAVERA_YEL, 14)
    B.tube([(x - 0.02, y, 0.2), (x - 0.05, y - 0.02, 0.78), (x - 0.055, y - 0.02, 0.86), (x - 0.02, y - 0.02, 0.90), (x + 0.01, y - 0.02, 0.86)], 0.014, (0.24, 0.16, 0.10, 1.0)); B.cyl((x - 0.035, y - 0.01, 0.55), 0.022, 0.034, 0.36, (0.22, 0.24, 0.34, 1.0), 8); B.done()
    # the console: a drawer, a basket below, a small Virgin by the key bowl
    cx = -0.40; B = Batch("Hall_Console_Drawer"); B.box(cx - 0.40, cx + 0.40, HALL_S + 0.04, HALL_S + 0.31, 0.66, 0.768, WALNUT)
    for s in (-1, 1): B.box(cx + s * 0.20 - 0.185, cx + s * 0.20 + 0.185, HALL_S + 0.31, HALL_S + 0.324, 0.675, 0.755, shade(WALNUT, 1.25)); B.ball((cx + s * 0.20, HALL_S + 0.334, 0.715), 0.014, BRASS, seg=8)
    B.done()
    B = Batch("Hall_Console_Basket")
    for j in range(5): B.box(cx - 0.30 - 0.005 * (j % 2), cx + 0.02 + 0.005 * (j % 2), HALL_S + 0.05, HALL_S + 0.29 + 0.005 * (j % 2), 0.19 + j * 0.038, 0.228 + j * 0.038, shade((0.68, 0.53, 0.32), 0.86 if j % 2 else 1.0))
    B.box(cx - 0.27, cx - 0.01, HALL_S + 0.07, HALL_S + 0.27, 0.36, 0.405, (0.72, 0.30, 0.34, 1.0)); B.done()
    mx, mz, f = -0.40, 1.45, HALL_S; c = (0.72, 0.58, 0.32, 1.0)             # the mirror: a stepped gilt frame, cards tucked in its corners
    bx("Hall_Mirror_Glass", mx - 0.25, mx + 0.25, f, f + 0.012, mz - 0.34, mz + 0.34, (0.62, 0.66, 0.68, 1.0))
    B = Batch("Hall_Mirror_Frame")
    for hw, hh, k, d, cc in ((0.33, 0.42, 0.045, 0.030, c), (0.285, 0.375, 0.040, 0.044, shade(c, 1.16))):
        for s in (-1, 1): B.box(mx + s * hw, mx + s * (hw - k), f, f + d, mz - hh, mz + hh, cc); B.box(mx - hw + k, mx + hw - k, f, f + d, mz + s * hh, mz + s * (hh - k), cc)
    for s in (-1, 1): [B.ball((mx + s * 0.307, f + 0.036, mz + q * 0.397), 0.030, shade(c, 1.2), sy=0.6, seg=8) for q in (-1, 1)]
    B.cyl((mx, f + 0.018, mz + 0.43), 0.080, 0.062, 0.034, shade(c, 1.1), 14, "Y")
    for x, z, w0, h0, r0, c0 in ((-0.185, -0.265, 0.10, 0.14, 0.12, (0.86, 0.80, 0.66, 1.0)), (0.19, 0.265, 0.08, 0.12, -0.10, (0.92, 0.88, 0.76, 1.0))): B.rbox((mx + x, f + 0.018, mz + z), (w0, 0.012, h0), c0, pitch=r0); B.rbox((mx + x, f + 0.021, mz + z), (w0 * 0.76, 0.012, h0 * 0.78), (0.46, 0.52, 0.58, 1.0), pitch=r0)
    B.done()
    # the three photographs climbing the stair wall: who is in them
    for k, (u0, z0, people) in enumerate(((0.75, 1.55, ((0.0, 0.10, (0.94, 0.93, 0.90)),)), (1.17, 1.61, ((-0.03, 0.09, (0.86, 0.56, 0.46)), (0.05, 0.05, (0.30, 0.46, 0.62)))), (1.59, 1.67, ((0.0, 0.10, (0.20, 0.26, 0.46)),)))):
        B = Batch(f"Hall_Photo_{k}_Figure"); g = HALL_S + 0.027
        if k == 1: B.box(u0 - 0.118, u0 + 0.118, g - 0.002, g + 0.001, z0 - 0.158, z0 - 0.02, (0.74, 0.66, 0.50, 1.0))
        for dx, r, c0 in people:
            base = z0 - 0.155; B.prism([(u0 + dx - r * 0.62, base), (u0 + dx + r * 0.62, base), (u0 + dx + r * 0.50, base + r * 1.3), (u0 + dx, base + r * 1.55), (u0 + dx - r * 0.50, base + r * 1.3)], "Y", g - 0.002, g + 0.003, c0 + (1.0,))
            B.cyl((u0 + dx, g + 0.001, base + r * 1.95), r * 0.40, r * 0.40, 0.005, (0.12, 0.09, 0.08, 1.0), 10, "Y"); B.cyl((u0 + dx, g + 0.002, base + r * 1.84), r * 0.29, r * 0.29, 0.006, (0.70, 0.52, 0.40, 1.0), 10, "Y")
        B.done()
    make_lathe("Hall_Console_Virgin", (cx - 0.05, HALL_S + 0.11, 0.795), [(0.0, 0.0), (0.036, 0.0), (0.038, 0.02), (0.030, 0.05), (0.036, 0.10), (0.026, 0.155), (0.020, 0.175), (0.022, 0.195), (0.014, 0.215), (0.0, 0.220)], (0.34, 0.52, 0.62, 1.0), segments=12)
    # the stair: four broad steps to the landing, then right and up
    B = Batch("Stair_Steps"); R, T = (0.92, 0.88, 0.78, 1.0), (0.52, 0.35, 0.21, 1.0); yb, yf = HALL_S, -0.10; x0, g, r = 0.82, 0.245, 0.18
    for k in range(4):
        x, z = x0 + g * k, r * (k + 1); B.box(x, 1.80, yb, yf, max(0.0, z - r), z - 0.035, R); B.box(x - 0.03, x + g if k < 3 else 1.80, yb, yf, z - 0.035, z, T)
    B.box(1.80, SBX, yb, yf, 0.0, 0.865, R); B.box(1.77, SBX, yb, yf, 0.865, 0.90, T)
    for j in range(10):
        y, z = yb - 0.26 * j, 0.90 + 0.182 * (j + 1); B.box(1.80, SBX, -5.2, y, z - 0.182, z - 0.035, R); B.box(1.80, SBX, y - 0.26, y + 0.03, z - 0.035, z, T)
    B.box(1.80, SBX, -5.20, -4.10, 2.60, 2.90, T); B.done()
    B = Batch("Stair_Runner"); c, e = (0.52, 0.20, 0.18, 1.0), (0.70, 0.52, 0.30, 1.0)
    for k in range(4):
        x, z = x0 + g * k, r * (k + 1); B.box(x + 0.004, x + g - 0.042, -1.20, -0.40, z - 0.004, z + 0.012, c); B.box(x - 0.042, x + 0.004, -1.20, -0.40, z - 0.10, z + 0.012, c); B.box(x - 0.012, x + 0.004, -1.20, -0.40, z - r, z - 0.03, c)
        for y in (-1.20, -0.45): B.box(x - 0.040, x + g - 0.046, y, y + 0.05, z + 0.004, z + 0.0155, e)
    B.box(1.76, 1.80, -1.20, -0.40, 0.72, 0.912, c); B.box(1.80, 2.62, -1.20, -0.40, 0.89, 0.912, c); [B.box(1.762, 2.60, y, y + 0.05, 0.90, 0.9155, e) for y in (-1.20, -0.45)]; B.done()
    B = Batch("Stair_Handrail"); y = -0.175; B.tube([(0.80, y, 1.04), (1.80, y, 1.76), (2.70, y, 1.80)], 0.024, WALNUT, 8)
    for x, z in ((1.15, 1.29), (1.72, 1.70), (2.45, 1.79)): B.box(x - 0.012, x + 0.012, y, -0.10, z - 0.045, z - 0.012, BRASS)
    xx = SBX - 0.075; B.tube([(xx, -1.40, 1.80), (xx, -4.10, 3.72)], 0.024, WALNUT, 8)
    for q in (0.12, 0.5, 0.88): B.box(xx, SBX, -1.40 - 2.7 * q - 0.012, -1.40 - 2.7 * q + 0.012, 1.80 + 1.92 * q - 0.05, 1.80 + 1.92 * q - 0.015, BRASS)
    B.done()
    B = Batch("Stair_Newel"); x, y = 0.765, -0.165; B.box(x - 0.05, x + 0.05, y - 0.05, y + 0.05, 0.0, 1.06, WALNUT); B.box(x - 0.065, x + 0.065, y - 0.06, y + 0.06, 0.0, 0.16, WALNUT); B.box(x - 0.064, x + 0.064, y - 0.06, y + 0.064, 1.06, 1.10, WALNUT); B.ball((x, y, 1.135), 0.046, WALNUT, seg=12, rings=6); B.done()
    sash_window("Stair_Window", SBX, -0.80, 2.35, 0.95, 1.20, room=-1, bars=1)
    trailing("Stair_Window_Fern", SBX - 0.085, -0.62, 1.70, 0.055, ((-0.06, 0.08, 0.16), (-0.08, -0.04, 0.12)), 23, leaves=20, spread=0.12)
    B = Batch("Upstairs_Door"); B.box(1.92, 2.68, -5.20, -5.17, 2.90, 4.92, WHITE); B.box(2.00, 2.60, -5.17, -5.155, 3.05, 3.80, shade(WHITE, 0.92)); B.box(2.00, 2.60, -5.17, -5.155, 3.95, 4.78, shade(WHITE, 0.92)); B.done()


def build_living_room():
    """what the hall opens on to: a plain front room with a window on the street"""
    y, z, w, h = LWIN; bot = z - h / 2; top = z + h / 2; hw = w / 2
    sash_window("Living_Window", LX0, y, z, w, h, bars=3)
    B = Batch("Living_Curtain_Rod"); B.cyl((LX0 + 0.19, y, top + 0.20), 0.016, 0.016, w + 0.86, WALNUT, axis="Y")
    for s in (-1, 1): B.ball((LX0 + 0.19, y + s * (hw + 0.45), top + 0.20), 0.036, WALNUT, seg=8); B.box(LX0, LX0 + 0.19, y + s * (hw + 0.36) - 0.013, y + s * (hw + 0.36) + 0.013, top + 0.18, top + 0.215, WALNUT)
    B.done()
    for s, nm in ((-1, "S"), (1, "N")):
        B = Batch(f"Living_Curtain_{nm}"); a, b = sorted((y + s * (hw + 0.36), y + s * (hw - 0.10))); B.prism([(LX0 + d, u) for u, d in folds(a, b, 0.165, 0.055, 6, 0.024)], "Z", 0.03, top + 0.235, (0.66, 0.48, 0.34, 1.0)); B.done()
    B = Batch("Living_Sofa"); c, x0, x1, yb = (0.44, 0.50, 0.44, 1.0), -1.80, 0.30, -7.18
    B.soft(x0 + 0.02, x1 - 0.02, yb, yb + 0.90, 0.10, 0.32, shade(c, 0.86)); B.soft(x0 + 0.10, x1 - 0.10, yb, yb + 0.24, 0.30, 0.84, c, 0.07)
    for x in (x0, x1 - 0.22): B.soft(x, x + 0.22, yb, yb + 0.92, 0.10, 0.63, c, 0.07)
    for k in range(3): a = x0 + 0.23 + k * 0.547; B.soft(a, a + 0.540, yb + 0.22, yb + 0.93, 0.30, 0.47, shade(c, 1.06), 0.05); B.soft(a, a + 0.540, yb + 0.20, yb + 0.38, 0.45, 0.80, shade(c, 1.06), 0.06)
    for x in (x0 + 0.08, x1 - 0.08): [B.cyl((x, yb + q, 0.05), 0.022, 0.032, 0.10, WALNUT, 8) for q in (0.08, 0.84)]
    B.rbox((x0 + 0.42, yb + 0.45, 0.64), (0.38, 0.12, 0.36), (0.78, 0.44, 0.30, 1.0), yaw=0.2, roll=0.25); B.rbox((x1 - 0.42, yb + 0.45, 0.64), (0.38, 0.12, 0.36), (0.90, 0.80, 0.58, 1.0), yaw=-0.2, roll=0.25); B.done()
    # the crocheted blanket over its back
    B = Batch("Living_Afghan"); cols = ((0.72, 0.20, 0.22), (0.94, 0.76, 0.30), (0.22, 0.46, 0.50), (0.94, 0.90, 0.82))
    for k in range(10):
        x = -1.28 + k * 0.10; c = cols[k % 4] + (1.0,); B.box(x, x + 0.10, -7.19, -6.965, 0.835, 0.868 + 0.004 * (k % 2), c); B.box(x, x + 0.10, -6.985, -6.945, 0.50, 0.868, c)
    B.done()
    B = Batch("Living_Armchair"); c, xb, ya, yb = (0.62, 0.40, 0.28, 1.0), 1.46, -4.84, -3.88
    B.soft(xb - 0.90, xb, ya + 0.02, yb - 0.02, 0.10, 0.32, shade(c, 0.86)); B.soft(xb - 0.24, xb, ya + 0.08, yb - 0.08, 0.30, 0.94, c, 0.07)
    for y0 in (ya, yb - 0.21): B.soft(xb - 0.92, xb, y0, y0 + 0.21, 0.10, 0.62, c, 0.07)
    B.soft(xb - 0.93, xb - 0.22, ya + 0.19, yb - 0.19, 0.30, 0.48, shade(c, 1.08), 0.06); B.soft(xb - 0.38, xb - 0.20, ya + 0.19, yb - 0.19, 0.46, 0.88, shade(c, 1.08), 0.06)
    for y0 in (ya + 0.08, yb - 0.08): [B.cyl((xb - q, y0, 0.05), 0.022, 0.032, 0.10, WALNUT, 8) for q in (0.08, 0.84)]
    B.done()
    B = Batch("Living_Rug"); c = (0.56, 0.24, 0.20, 1.0); B.box(-1.75, 0.55, -6.05, -3.35, -0.004, 0.012, c); B.box(-1.60, 0.40, -5.90, -3.50, 0.0, 0.015, (0.86, 0.76, 0.58, 1.0)); B.box(-1.45, 0.25, -5.75, -3.65, 0.0, 0.018, (0.30, 0.38, 0.42, 1.0)); B.box(-1.05, -0.15, -5.25, -4.15, 0.0, 0.021, c); B.done()
    B = Batch("Living_Coffee_Table"); x, y0 = -0.62, -5.35; c = (0.50, 0.33, 0.20, 1.0); B.box(x - 0.55, x + 0.55, y0 - 0.28, y0 + 0.28, 0.40, 0.44, c); B.box(x - 0.48, x + 0.48, y0 - 0.21, y0 + 0.21, 0.15, 0.175, shade(c, 0.9)); B.box(x - 0.50, x + 0.50, y0 - 0.23, y0 + 0.23, 0.33, 0.40, shade(c, 0.88))
    for sx in (-1, 1):
        for sy in (-1, 1): B.cyl((x + sx * 0.49, y0 + sy * 0.22, 0.20), 0.022, 0.034, 0.40, c, 8)
    B.box(x - 0.34, x - 0.08, y0 - 0.12, y0 + 0.08, 0.44, 0.462, (0.30, 0.40, 0.52, 1.0)); B.box(x - 0.32, x - 0.10, y0 - 0.10, y0 + 0.07, 0.462, 0.480, (0.80, 0.72, 0.56, 1.0)); B.cyl((x + 0.24, y0, 0.462), 0.10, 0.13, 0.045, TALAVERA_BLUE, 14); B.done()
    B = Batch("Living_TV"); y0 = LY1; B.box(-0.62, 0.92, y0 - 0.46, y0 - 0.013, 0.08, 0.52, WALNUT); B.box(-0.65, 0.95, y0 - 0.48, y0 - 0.013, 0.52, 0.555, shade(WALNUT, 1.2)); B.box(-0.58, 0.88, y0 - 0.42, y0 - 0.05, 0.0, 0.08, shade(WALNUT, 0.7))
    for k in range(3): B.box(-0.58 + k * 0.50, -0.12 + k * 0.50, y0 - 0.475, y0 - 0.46, 0.12, 0.48, shade(WALNUT, 1.15)); B.ball((-0.35 + k * 0.50, y0 - 0.485, 0.30), 0.015, BRASS, seg=8)
    B.box(-0.38, 0.68, y0 - 0.30, y0 - 0.24, 0.62, 1.24, (0.10, 0.10, 0.11, 1.0)); B.box(-0.35, 0.65, y0 - 0.306, y0 - 0.296, 0.66, 1.21, (0.17, 0.19, 0.21, 1.0)); B.box(-0.02, 0.32, y0 - 0.36, y0 - 0.18, 0.555, 0.575, (0.12, 0.12, 0.13, 1.0)); B.box(0.09, 0.21, y0 - 0.29, y0 - 0.25, 0.57, 0.64, (0.12, 0.12, 0.13, 1.0)); B.done()
    B = Batch("Living_Floor_Lamp"); x, y0 = -2.08, -6.88; B.cyl((x, y0, 0.015), 0.15, 0.14, 0.03, BRASS, 16); B.cyl((x, y0, 0.70), 0.014, 0.014, 1.35, BRASS, 8); B.cyl((x, y0, 1.47), 0.20, 0.13, 0.26, (0.94, 0.86, 0.68, 1.0), 18); B.done()
    B = Batch("Living_Side_Table"); x, y0 = 0.62, -6.82; B.cyl((x, y0, 0.54), 0.25, 0.25, 0.035, WALNUT, 20); B.cyl((x, y0, 0.28), 0.05, 0.035, 0.50, WALNUT, 10); B.cyl((x, y0, 0.02), 0.18, 0.14, 0.04, WALNUT, 16)
    B.cyl((x, y0, 0.66), 0.075, 0.035, 0.20, TERRACOTTA, 12); B.cyl((x, y0, 0.78), 0.014, 0.014, 0.10, BRASS, 8); B.cyl((x, y0, 0.90), 0.16, 0.10, 0.19, (0.94, 0.88, 0.72, 1.0), 16); B.done()
    B = Batch("Living_Bookcase"); x1, a, b, c = LX1 - 0.013, -6.62, -5.50, (0.46, 0.30, 0.18, 1.0); B.box(x1 - 0.02, x1, a, b, 0.0, 1.84, shade(c, 0.75)); B.box(x1 - 0.30, x1, a, a + 0.035, 0.0, 1.84, c); B.box(x1 - 0.30, x1, b - 0.035, b, 0.0, 1.84, c); B.box(x1 - 0.32, x1, a - 0.02, b + 0.02, 1.84, 1.88, c)
    for j in range(5):
        z0 = 0.08 + j * 0.355; B.box(x1 - 0.295, x1, a + 0.035, b - 0.035, z0, z0 + 0.028, c); u = a + 0.06; k = 0
        while u < b - 0.14:
            if j == 2 and 0.35 < u - a < 0.75: B.cyl((x1 - 0.14, u + 0.09, z0 + 0.028 + 0.09), 0.055, 0.03, 0.18, TALAVERA_GRN, 12); u += 0.22; continue
            t = 0.045 + 0.04 * _h(j, k, 4); hh = 0.20 + 0.09 * _h(k, j, 8); B.box(x1 - 0.24 + 0.03 * _h(k, j), x1 - 0.02, u, u + t - 0.003, z0 + 0.028, z0 + 0.028 + hh, ((0.48, 0.20, 0.16, 1), (0.22, 0.32, 0.26, 1), (0.60, 0.52, 0.36, 1), (0.24, 0.28, 0.42, 1), (0.55, 0.38, 0.20, 1), (0.80, 0.74, 0.62, 1))[int(_h(j, k, 6) * 6) % 6]); u += t; k += 1
    B.done()
    # the way to the half-bath, shut
    door_leaf("Half_Bath_Door", "-X", LX1 - 0.030, -2.62, 0.76, 2.03, WHITE, t=0.030, knob=-1); casing("Half_Bath_Door_Casing", "-X", LX1, -2.62, 0.76, 0.0, 2.03, k=0.08, t=0.034)
    for k, (x, z0, w0, h0, c) in enumerate(((-1.40, 1.50, 0.42, 0.34, (0.56, 0.62, 0.60)), (-0.75, 1.56, 0.56, 0.44, (0.72, 0.62, 0.44)), (-0.10, 1.50, 0.42, 0.34, (0.62, 0.50, 0.44)))):
        B = Batch(f"Living_Picture_{k}"); f = LY0; cc = c + (1.0,); B.box(x - w0 / 2, x + w0 / 2, f, f + 0.03, z0 - h0 / 2, z0 + h0 / 2, (WALNUT, (0.76, 0.58, 0.26, 1.0), WALNUT)[k]); B.box(x - w0 / 2 + 0.04, x + w0 / 2 - 0.04, f + 0.02, f + 0.034, z0 - h0 / 2 + 0.04, z0 + h0 / 2 - 0.04, cc)
        B.box(x - w0 / 2 + 0.04, x + w0 / 2 - 0.04, f + 0.02, f + 0.037, z0 - h0 / 2 + 0.04, z0 - 0.02, shade(cc, 0.66)); B.ball((x + 0.08, f + 0.034, z0 + 0.05), 0.04, shade(cc, 1.3), sy=0.1, seg=8); B.done()
    trailing("Living_Window_Plant", LX0 + 0.27, -2.95, 0.0, 0.13, ((0.12, 0.06, 0.1),), 41, leaves=34, spread=0.30)


# ── outside ────────────────────────────────────────────────────────
def tree(name, x, y, h, r, z=LAWN_Z, col=(0.30, 0.44, 0.24), bark=BARK, seed=0, n=16, stems=1, bloom=None):
    """trunk and limbs, a dark core, then clusters of leaf over it in three greens"""
    B = Batch(name); c0 = h - r * 0.95; low = c0 - r * 0.55
    for i in range(stems):
        a = i * math.tau / max(1, stems) + seed; q = 0.0 if stems == 1 else 0.10; lean = 0.35 * r if stems > 1 else 0.0
        t = (0.035 * h + 0.05) * (0.42 if stems > 1 else 1.0)
        B.tube([(x + q * math.cos(a), y + q * math.sin(a), z - 0.1), (x + (q + lean * 0.35) * math.cos(a), y + (q + lean * 0.35) * math.sin(a), z + low * 0.55), (x + (q + lean) * math.cos(a), y + (q + lean) * math.sin(a), z + c0)], t, bark, 7)
    if stems == 1:
        B.cyl((x, y, z + 0.10), 0.06 * h ** 0.8 + 0.08, 0.035 * h + 0.05, 0.45, bark, 8)
        for i in range(3): a = seed + i * 2.1; B.tube([(x, y, z + low * 0.8), (x + r * 0.55 * math.cos(a), y + r * 0.55 * math.sin(a), z + c0 + 0.1 * r)], 0.018 * h + 0.02, bark, 5)
    B.ball((x, y, z + c0), r * 0.70, shade(col, 0.62), squash=0.80, noise=0.16, seed=seed, seg=8, rings=5)
    for i in range(n):
        u = 1.0 - 1.72 * (i + 0.5) / n; a = i * 2.399 + seed; q = math.sqrt(max(0.0, 1 - u * u)); k = r * (0.62 + 0.10 * _h(i, seed, 1)); c = shade(col, 0.82 + 0.42 * (u * 0.5 + 0.5) + 0.14 * (_h(i, seed) - 0.5))
        if bloom and _h(i, seed, 5) < 0.55 and u > -0.3: c = shade(bloom, 0.86 + 0.24 * _h(seed, i))
        B.ball((x + k * q * math.cos(a), y + k * q * math.sin(a), z + c0 + k * u * 0.86), r * (0.38 + 0.12 * _h(i, 2, seed)), c, squash=0.82, noise=0.24, seed=seed * 7 + i, seg=6)
    return B.done()


def bush(B, x, y, r, h, z, col, seed=0, n=7, bloom=None):
    B.ball((x, y, z + h * 0.42), r * 0.86, shade(col, 0.66), squash=h * 0.56 / r, noise=0.14, seed=seed, seg=8)
    for i in range(n):
        a = i * 2.399 + seed; u = 0.75 - 0.95 * i / n; q = r * 0.60 * math.sqrt(max(0.1, 1 - u * u)); c = shade(col, 0.86 + 0.36 * _h(i, seed))
        B.ball((x + q * math.cos(a), y + q * math.sin(a), z + h * (0.48 + 0.34 * u)), r * 0.46, bloom if bloom and i % 3 == 0 else c, squash=0.8, noise=0.22, seed=seed + i * 3, seg=6)


class Lot:
    """a house drawn from its own front: u along it, v back from it, z up; `face` is the way it looks"""

    def __init__(self, B, x, y, face):
        self.B, self.x, self.y, self.face = B, x, y, face

    def p(self, u, v):
        return {"+X": (self.x - v, self.y + u), "-X": (self.x + v, self.y - u), "+Y": (self.x - u, self.y - v), "-Y": (self.x + u, self.y + v)}[self.face]

    def box(self, u0, u1, v0, v1, z0, z1, col):
        a, b = self.p(u0, v0), self.p(u1, v1); self.B.box(a[0], b[0], a[1], b[1], z0, z1, col)

    def cyl(self, u, v, z, r, h, col, seg=8):
        a = self.p(u, v); self.B.cyl((a[0], a[1], z + h / 2), r, r, h, col, seg)

    def ball(self, u, v, z, r, col, **k):
        a = self.p(u, v); self.B.ball((a[0], a[1], z), r, col, **k)

    def _prism(self, poly, along, a0, a1, col):
        """poly (across, z) swept along 'u' or 'v'"""
        ax = "X" if self.face[1] == "Y" else "Y"                        # u runs along this world axis
        if along == "u":
            f = lambda c: self.p(0, c)[1 if ax == "X" else 0]; g = lambda s: self.p(s, 0)[0 if ax == "X" else 1]; axis = ax
        else:
            f = lambda c: self.p(c, 0)[0 if ax == "X" else 1]; g = lambda s: self.p(0, s)[1 if ax == "X" else 0]; axis = "Y" if ax == "X" else "X"
        self.B.prism([(f(c), z) for c, z in poly], axis, g(a0), g(a1), col)

    def roof(self, along, a0, a1, c0, c1, z, rise, col, wall, over=0.45, t=0.16, lines=0, trim=WHITE, plain=False):
        """a gable roof over a0..a1 along its ridge, c0..c1 across: wall-coloured ends, two thick slopes, white edges"""
        m, hw = (c0 + c1) / 2, (c1 - c0) / 2; k = rise / hw
        self._prism([(c0, z - 0.02), (c1, z - 0.02), (m, z + rise - 0.02)], along, a0, a1, wall)
        for s in (-1, 1):
            e = m + s * (hw + over); ze = z - over * k
            self._prism([(e, ze), (m, z + rise), (m, z + rise + t), (e, ze + t)], along, a0 - over, a1 + over, col)
            if plain: continue
            self._prism([(e, ze - 0.05), (e + s * 0.05, ze - 0.05), (e + s * 0.05, ze + t + 0.02), (e, ze + t + 0.02)], along, a0 - over, a1 + over, trim)
            for q in (a0 - over, a1 + over): self._prism([(e, ze - 0.03), (m, z + rise - 0.03), (m, z + rise + t + 0.02), (e, ze + t + 0.02)], along, q - 0.03, q + 0.03, trim)
            for i in range(1, lines):
                f = i / lines; c = e + (m - e) * f; zz = ze + t + (z + rise - ze) * f; d = (m - e) / lines * 0.10
                self._prism([(c, zz - 0.02), (c + d, zz - 0.02 + abs(d) * k), (c + d, zz + 0.03 + abs(d) * k), (c, zz + 0.03)], along, a0 - over, a1 + over, shade(col, 0.86))
        self._prism([(m - 0.16, z + rise + t - 0.10), (m + 0.16, z + rise + t - 0.10), (m + 0.05, z + rise + t + 0.05), (m - 0.05, z + rise + t + 0.05)], along, a0 - over, a1 + over, shade(col, 0.8))

    def window(self, u, v, z, w, h, trim=WHITE, shutter=None, curt=True, sill=True, cols=2):
        """set in a wall whose face is at v, looking out toward -v"""
        b = self.box; a0, a1, z0, z1 = u - w / 2, u + w / 2, z - h / 2, z + h / 2; k = 0.10
        b(a0, a1, v - 0.02, v + 0.02, z0, z1, GLASS_OUT)
        if curt: b(a0, a0 + w * 0.22, v - 0.03, v, z0, z1, DRAPE); b(a1 - w * 0.22, a1, v - 0.03, v, z0, z1, DRAPE); b(a0, a1, v - 0.03, v, z1 - h * 0.13, z1, DRAPE)
        for q in ((a0 - k, a0, z0 - k, z1 + k), (a1, a1 + k, z0 - k, z1 + k), (a0, a1, z1, z1 + k), (a0, a1, z0 - k, z0)): b(q[0], q[1], v - 0.08, v, q[2], q[3], trim)
        for i in range(1, cols): q = a0 + w * i / cols; b(q - 0.025, q + 0.025, v - 0.055, v, z0, z1, trim)
        b(a0, a1, v - 0.055, v, z - 0.03, z + 0.03, trim)
        if sill: b(a0 - k - 0.04, a1 + k + 0.04, v - 0.14, v, z0 - k - 0.05, z0 - k + 0.01, trim)
        if shutter:
            for s in (-1, 1): q = u + s * (w / 2 + k + 0.20); b(q - 0.17, q + 0.17, v - 0.06, v, z0 - 0.06, z1 + 0.06, shutter); [b(q - 0.12, q + 0.12, v - 0.075, v, z0 + h * j / 4.0 + 0.04, z0 + h * (j + 1) / 4.0 - 0.02, shade(shutter, 0.8)) for j in range(4)]

    def side_window(self, end, v, z, w, h, trim=WHITE):
        """on the house's end wall at u = end (its sign says which)"""
        s = 1 if end > 0 else -1; e = end; b = self.box
        b(e, e + s * 0.03, v - w / 2, v + w / 2, z - h / 2, z + h / 2, GLASS_OUT)
        for q in ((v - w / 2 - 0.10, v - w / 2, z - h / 2 - 0.1, z + h / 2 + 0.1), (v + w / 2, v + w / 2 + 0.10, z - h / 2 - 0.1, z + h / 2 + 0.1), (v - w / 2, v + w / 2, z + h / 2, z + h / 2 + 0.1), (v - w / 2, v + w / 2, z - h / 2 - 0.1, z - h / 2)): b(e, e + s * 0.08, *q, trim)
        b(e, e + s * 0.055, v - w / 2, v + w / 2, z - 0.03, z + 0.03, trim)


WALLS = {"stucco": ((0.93, 0.90, 0.82, 1.0), (0.84, 0.78, 0.66, 1.0), (0.66, 0.34, 0.22, 1.0)), "brick": ((0.66, 0.42, 0.33, 1.0), (0.56, 0.35, 0.28, 1.0), (0.40, 0.37, 0.35, 1.0)),
         "tan": ((0.84, 0.76, 0.62, 1.0), (0.66, 0.44, 0.35, 1.0), (0.46, 0.40, 0.35, 1.0)), "grey": ((0.78, 0.80, 0.78, 1.0), (0.62, 0.58, 0.54, 1.0), (0.36, 0.36, 0.38, 1.0)),
         "cream": ((0.90, 0.86, 0.72, 1.0), (0.72, 0.64, 0.52, 1.0), (0.52, 0.40, 0.32, 1.0))}


def house(name, x, y, face, mat, w=13.0, d=10.0, side=1, two=False, detail=2, seed=0, z=LAWN_Z, door_col=(0.42, 0.20, 0.16, 1.0), shutter=None):
    """a house of a planned suburb of 1987: garage wing forward at one end, porch and door in the crook,
    windows on the rest. `side`: which end the garage is on (+1: toward +u). Returns the drive's u range"""
    wall, base, roof = WALLS[mat]; B = Batch(name); L = Lot(B, x, y, face); b = L.box; s = side
    h = 2.75; g0, g1 = sorted((s * (w / 2 - 5.9), s * w / 2)); o0, o1 = sorted((-s * w / 2, s * (w / 2 - 5.9))); fw = -2.4
    zz = z - 0.25; ln = 5 if detail > 1 else (3 if detail else 0)
    b(-w / 2, w / 2, 0.0, d, zz, z + h, wall); b(g0, g1, fw, 0.0, zz, z + h, wall)
    if two:
        b(o0, o1, 0.6, d - 0.5, z + h, z + h + 2.6, wall); L.roof("u", o0, o1, 0.6, d - 0.5, z + h + 2.6, (d - 1.1) * 0.27, roof, wall, lines=ln)
        L.roof("u", g0, g1, 0.0, d, z + h, d * 0.24, roof, wall, lines=ln)
        b(o0 - 0.3, o1 + 0.3, -0.35, 0.62, z + h - 0.02, z + h + 0.14, roof)               # the skirt roof between the storeys
    else: L.roof("u", -w / 2, w / 2, 0.0, d, z + h, d * 0.26, roof, wall, lines=ln)
    L.roof("v", fw, d * 0.45, g0, g1, z + h, 1.55, roof, wall, lines=ln)
    m = (g0 + g1) / 2; b(m - 0.30, m + 0.30, fw - 0.05, fw, z + h + 0.35, z + h + 0.95, WHITE); [b(m - 0.24, m + 0.24, fw - 0.07, fw, z + h + 0.40 + i * 0.13, z + h + 0.46 + i * 0.13, (0.55, 0.55, 0.53, 1.0)) for i in range(4)]
    # the garage: a double door, four courses of panels, coach lamps
    gd = (0.90, 0.88, 0.83, 1.0); b(m - 2.45, m + 2.45, fw - 0.03, fw, z, z + 2.18, shade(gd, 0.88))
    for j in range(4):
        for i in range(4 if detail else 0): b(m - 2.38 + i * 1.20, m - 1.24 + i * 1.20, fw - 0.06, fw, z + 0.06 + j * 0.53, z + 0.52 + j * 0.53, gd if j < 3 or detail < 2 else (0.40, 0.46, 0.50, 1.0))
    b(m - 2.62, m - 2.45, fw - 0.09, fw, z, z + 2.35, WHITE); b(m + 2.45, m + 2.62, fw - 0.09, fw, z, z + 2.35, WHITE); b(m - 2.45, m + 2.45, fw - 0.09, fw, z + 2.18, z + 2.35, WHITE)
    for q in (g0 + 0.16, g1 - 0.16): b(q - 0.07, q + 0.07, fw - 0.16, fw, z + 1.70, z + 1.98, (0.16, 0.15, 0.15, 1.0))
    # the wainscot, stone or brick, and the corner boards
    for a0, a1, v in ((g0, m - 2.62, fw), (m + 2.62, g1, fw)): b(a0 - 0.02, a1 + 0.02, v - 0.05, v, zz, z + 0.95, base)
    du = o1 - 0.95 if s > 0 else o0 + 0.95                                                   # the door, in the crook of the wing
    e0, e1 = (o0, du - 0.75) if s > 0 else (du + 0.75, o1)
    b(e0, e1, -0.05, 0.0, zz, z + 0.72, base); b(e0, e1, -0.08, 0.0, z + 0.72, z + 0.79, shade(base, 1.2))
    # the porch: slab, step, two posts, its own roof
    p0, p1 = (du - 1.45, o1) if s > 0 else (o0, du + 1.45); b(p0, p1, -2.0, 0.0, zz, z + 0.14, WALK); b(p0, p1, -2.05, 0.05, z + h - 0.24, z + h + 0.02, WHITE); b(p0 - 0.08, p1, -2.2, 0.1, z + h + 0.02, z + h + 0.14, roof)
    q = p0 + 0.16 if s > 0 else p1 - 0.16
    for v in ((-1.86,) if detail < 2 else (-1.86,)): b(q - 0.08, q + 0.08, v - 0.08, v + 0.08, z + 0.14, z + h - 0.24, WHITE); b(q - 0.13, q + 0.13, v - 0.13, v + 0.13, z + 0.14, z + 0.62, base)
    b(du - 0.62, du + 0.62, -0.05, 0.0, z + 0.14, z + 2.42, WHITE); b(du - 0.47, du + 0.47, -0.08, 0.0, z + 0.16, z + 2.24, door_col)
    for j, (a, c) in enumerate(((0.32, 1.02), (1.18, 2.08))): [b(du + t - 0.16, du + t + 0.16, -0.095, 0.0, z + a, z + c, shade(door_col, 0.8)) for t in (-0.22, 0.22)]
    b(du + s * 0.38 - 0.03, du + s * 0.38 + 0.03, -0.12, 0.0, z + 1.08, z + 1.20, BRASS)
    # windows
    n = 2 if abs(e1 - e0) > 4.6 else 1; ww = 1.55 if n == 2 else 1.9
    far = detail < 1
    for i in range(n): L.window(e0 + (e1 - e0) * (i + 0.5) / n, 0.0, z + 1.60, ww, 1.35, shutter=None if far else shutter, curt=not far, sill=not far)
    if two:
        for i in range(3): L.window(o0 + (o1 - o0) * (i + 0.5) / 3, 0.6, z + h + 1.45, 1.10, 1.25, shutter=shutter if i != 1 else None)
    if detail:
        for e in (-w / 2, w / 2):
            for v in (d * 0.28, d * 0.70): L.side_window(e, v, z + 1.65, 1.0, 1.05)
        if two and abs(o0) > abs(o1): L.side_window(o0, d * 0.5, z + h + 1.45, 1.0, 1.05)
        elif two: L.side_window(o1, d * 0.5, z + h + 1.45, 1.0, 1.05)
        for q in (-w / 2, w / 2): b(q - 0.05, q + 0.05, -0.045 if (q > 0) != (s > 0) else 0.0, 0.05, zz, z + h, WHITE)
        c = -s * (w / 2 - 2.2); b(c - 0.45, c + 0.45, d * 0.62, d * 0.62 + 0.75, z + h, z + h + (5.0 if two else 3.2), (0.58, 0.40, 0.33, 1.0)); b(c - 0.52, c + 0.52, d * 0.62 - 0.07, d * 0.62 + 0.82, z + h + (5.0 if two else 3.2), z + h + (5.12 if two else 3.32), (0.44, 0.32, 0.28, 1.0))
        for i in range(4):                                                                    # planting under the windows
            u = e0 + (e1 - e0) * (i + 0.5) / 4; r = 0.42 + 0.14 * _h(i, seed); a = L.p(u, -0.62); bush(B, a[0], a[1], r, 0.62 + 0.25 * _h(seed, i), z, (0.28, 0.42, 0.23, 1.0), seed + i, n=2, bloom=((0.86, 0.36, 0.46, 1.0) if (seed + i) % 3 == 0 else None))
        b(e0, e1, -1.25, 0.0, zz, z + 0.03, MULCH)
    B.done(); return tuple(sorted((L.p(m - 2.5, 0)[1 if face[1] == "X" else 0], L.p(m + 2.5, 0)[1 if face[1] == "X" else 0])))


def back_of_house(name, x, y, face, mat, w=13.0, d=9.0, two=True, seed=0, z=-0.22):
    """a neighbour seen over a back fence: `face` is the way its BACK looks"""
    wall, base, roof = WALLS[mat]; B = Batch(name); L = Lot(B, x, y, face); b = L.box; h = 5.4 if two else 2.75
    b(-w / 2, w / 2, 0.0, d, z - 0.25, z + h, wall); L.roof("u", -w / 2, w / 2, 0.0, d, z + h, d * 0.27, roof, wall, lines=3)
    b(-w / 2, w / 2, -0.03, 0.0, z + 2.68, z + 2.86, WHITE)
    for i in range(4):
        u = -w / 2 + w * (i + 0.5) / 4
        if two: L.window(u, 0.0, z + 4.15, 1.15, 1.25, curt=i % 2 == 0, sill=False)
        if i != 1 and (not two or i == 0): L.window(u, 0.0, z + 1.55, 1.35, 1.2, curt=False, sill=False)     # the lower ones are behind the fence
    u = -w / 2 + w * 1.5 / 4; b(u - 1.0, u + 1.0, -0.06, 0.0, z, z + 2.2, WHITE); b(u - 0.92, u - 0.04, -0.08, 0.0, z + 0.06, z + 2.1, GLASS_OUT); b(u + 0.04, u + 0.92, -0.08, 0.0, z + 0.06, z + 2.1, GLASS_OUT)
    b(u - 2.2, u + 2.2, -3.0, 0.0, z + 2.42, z + 2.56, roof); [b(q - 0.07, q + 0.07, -2.9, -2.76, z, z + 2.42, WHITE) for q in (u - 2.0, u + 2.0)]
    for e in (-w / 2, w / 2): L.side_window(e, d * 0.4, z + (4.15 if two else 1.6), 1.0, 1.1); b(e - 0.06, e + 0.06, -0.10, 0.0, z - 0.1, z + h, WHITE)
    b(w * 0.22 - 0.42, w * 0.22 + 0.42, d * 0.6, d * 0.6 + 0.7, z + h, z + h + 3.1, (0.58, 0.40, 0.33, 1.0)); return B.done()


def far_house(B, x, y, along, w, d, h, mat, z=-0.22):
    """a roof and a wall of the next street"""
    wall, base, roof = WALLS[mat]; L = Lot(B, x, y, "+X" if along == "Y" else "+Y"); L.box(-w / 2, w / 2, 0, d, z - 0.1, z + h, wall); L.roof("u", -w / 2, w / 2, 0, d, z + h, d * 0.28, roof, wall, plain=True)
    for i in range(3): L.box(-w / 2 + w * (i + 0.5) / 3 - 0.6, -w / 2 + w * (i + 0.5) / 3 + 0.6, -0.05, 0, z + h - 1.75, z + h - 0.55, GLASS_OUT)


def striped(name, x0, x1, y0, y1, za, zb, base, step=0.95, a=GRASS_A, b=GRASS_B):
    """a mown lawn between x0 and x1 (za at x0, zb at x1): the mower's stripes run along the street"""
    B = Batch(name); n = max(1, int(round(abs(x1 - x0) / step))); zf = lambda t: za + (zb - za) * t
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n; u0, u1 = x0 + (x1 - x0) * t0, x0 + (x1 - x0) * t1
        B.prism([(u0, base), (u1, base), (u1, zf(t1)), (u0, zf(t0))], "Y", y0, y1, a if i % 2 else b)
    return B.done()


def board_fence(name, axis, line, a0, a1, z, h=1.83, inner=1, col=CEDAR, wide=0.15):
    """a cedar board fence without a gap in it: boards lapped over boards; `inner`: the side its rails are on"""
    B = Batch(name); n = int(round((a1 - a0) / wide)); wide = (a1 - a0) / n
    def b(u0, u1, d0, d1, z0, z1, c): B.box(u0, u1, line + d0, line + d1, z0, z1, c) if axis == "X" else B.box(line + d0, line + d1, u0, u1, z0, z1, c)
    for i in range(n):
        d = 0.0 if i % 2 else 0.022; t = h + 0.03 * (_h(i, line) - 0.5); b(a0 + i * wide - 0.008, a0 + (i + 1) * wide + 0.008, d - 0.011, d + 0.013, z - 0.1, z + t, shade(col, 0.86 + 0.26 * _h(line, i)))
    for q in (0.35, h - 0.35): b(a0, a1, 0.0, inner * 0.08, z + q - 0.045, z + q + 0.045, shade(col, 0.82))
    for k in range(int((a1 - a0) / 2.4) + 1 if wide < 1 else 0): b(a0 + k * 2.4 - 0.05, a0 + k * 2.4 + 0.05, inner * 0.07, inner * 0.17, z - 0.1, z + h - 0.05, shade(col, 0.78))
    return B.done()


def treeline(name, pts, h, z=-0.3, seed=0, r=7.0, col=(0.27, 0.38, 0.24)):
    """the woods that close a view: crowns in two ranks over a dark hedge, no sky under them"""
    B = Batch(name)
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); yaw = math.atan2(b[1] - a[1], b[0] - a[0]); B.rbox(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z + h * 0.24), (L + 2.0, 3.0, h * 0.5), shade(col, 0.72), yaw=yaw)
        n = int(L / (r * 1.05)) + 1; nx, ny = -math.sin(yaw), math.cos(yaw)
        for k in range(n):
            t = (k + 0.5) / n; j = 1.4 * (_h(k, i, seed) - 0.5) * 2; q = r * (0.82 + 0.40 * _h(k, seed, i)); hh = h * (0.80 + 0.34 * _h(seed, k, i)); B.ball((a[0] + (b[0] - a[0]) * t + nx * j, a[1] + (b[1] - a[1]) * t + ny * j, z + hh - q * 0.8), q, shade(col, 0.84 + 0.36 * _h(k, 7, seed)), squash=0.86, noise=0.18, seed=k + seed, seg=7, rings=4)
    return B.done()


def drive_way(name, y0, y1, house_x, z_house, far=False):
    """from the walk's back edge to a garage; returns nothing"""
    wx = WALK_BACK_FAR if far else WALK_BACK
    make_slab_between(name, [(wx, y0), (wx, (y0 + y1) / 2), (wx, y1)], [(house_x, y0), (house_x, (y0 + y1) / 2), (house_x, y1)], -0.165, -0.35, WALK, top_back=z_house)


def build_street(truck=False):
    """Ashberry Drive, west of the house"""
    # the ground: the land behind everything, the road, both kerbs and walks with a cut at every drive
    bx("Ground_West_Far", -112.0, WALK_BACK_FAR - 0.02, -92.0, 92.0, -0.60, -0.205, GRASS_FAR)
    bx("Ground_West_Street", KERB_FAR - 0.1, KERB + 0.1, -92.0, 92.0, -0.60, STREET_Z, ASPHALT)
    B = Batch("Ground_West_Street_Seams")                                   # tar seams and a patch: something for the eye to hold on the road
    B.box(-17.27, -17.13, -92, 92, STREET_Z - 0.01, STREET_Z + 0.004, shade(ASPHALT, 0.80))
    for k, y in enumerate((-38.0, -21.0, -7.4, 4.2, 15.8, 27.0, 44.0)): B.rbox((-17.2, y, STREET_Z), (8.2, 0.10, 0.012), shade(ASPHALT, 0.78), yaw=0.05 * (k % 3 - 1))
    B.box(-16.4, -14.4, -1.6, 0.6, STREET_Z - 0.01, STREET_Z + 0.007, shade(ASPHALT, 0.86)); B.cyl((-18.6, 6.5, STREET_Z), 0.36, 0.36, 0.024, (0.28, 0.27, 0.27, 1.0), 14); B.done()
    homes = (("Neighbor_W0", -59.5, "tan", 1, False, 0), ("Neighbor_W1", -42.5, "grey", -1, True, 0), ("Neighbor_W2", -25.4, "brick", 1, False, 2), ("Neighbor_W", -8.9, "stucco", -1, False, 2),
             ("Neighbor_W4", 8.6, "tan", 1, True, 2), ("Neighbor_W5", 25.4, "cream", -1, False, 2), ("Neighbor_W6", 42.5, "brick", 1, True, 1), ("Neighbor_W7", 59.5, "stucco", -1, False, 0))
    doors = ((0.42, 0.20, 0.16, 1), (0.20, 0.30, 0.40, 1), (0.24, 0.36, 0.28, 1), (0.44, 0.28, 0.18, 1)); drives = []
    for i, (nm, y, mat, side, two, det) in enumerate(homes):
        hx = -31.4 - 0.9 * _h(i, 3); w = 13.0 + 0.8 * (i % 2)
        a, b = house(nm, hx, y, "+X", mat, w=w, side=side, two=two, detail=det, seed=i * 5, z=-0.10, door_col=doors[i % 4], shutter=((0.20, 0.30, 0.34, 1.0) if i % 3 == 0 else None)); drives.append((a, b))
        drive_way(f"{nm}_Driveway", a, b, hx + 2.45, -0.09, far=True)
        # its lawn, its walk from the drive to the porch, the box by the kerb
        s = side; w0, w1 = y - 8.45, y + 8.45; B = Batch(f"{nm}_Lawn")
        for q0, q1 in ((w0, a), (b, w1)):
            n = 7
            for k in range(n):
                u0, u1 = WALK_BACK_FAR + (hx - WALK_BACK_FAR) * k / n, WALK_BACK_FAR + (hx - WALK_BACK_FAR) * (k + 1) / n; f = lambda t: -0.15 + 0.05 * t; B.prism([(u0, -0.4), (u1, -0.4), (u1, f((k + 1) / n)), (u0, f(k / n))], "Y", q0, q1, shade(GRASS_A if k % 2 else GRASS_B, 0.97 + 0.08 * _h(i, 1)))
        py = (a - 1.9 if s > 0 else b + 1.9); B.box(hx + 2.0, hx + 3.2, min(py - 0.6, a), max(py + 0.6, b), -0.3, -0.075, WALK); B.done()
        my = a - 0.55 if s > 0 else b + 0.55; B = Batch(f"{nm}_Mailbox"); mx = WALK_BACK_FAR - 0.35
        B.box(mx - 0.06, mx + 0.06, my - 0.06, my + 0.06, -0.3, 1.0, (0.20, 0.20, 0.21, 1.0)); B.box(mx - 0.26, mx + 0.26, my - 0.10, my + 0.10, 0.98, 1.12, (0.16, 0.16, 0.17, 1.0)); B.cyl((mx, my, 1.12), 0.10, 0.10, 0.52, (0.16, 0.16, 0.17, 1.0), 10, "X"); B.box(mx + 0.02, mx + 0.14, my + 0.10, my + 0.13, 1.12, 1.30, RED); B.done()
    near = [DRIVE, (-22.0, -17.0), (24.0, 29.0)]
    m = [(a + 92.0 - 0.3, b + 92.0 + 0.3) for a, b in near]
    make_street_edge("Ground_West_Near", EdgePath(line_path((KERB, -92.0), (KERB, 92.0))), m, curb_top=-0.15, walk_top=-0.165, lip=-0.225, base=-0.40, walk_col=WALK, chunk=24.0)
    m = [(92.0 - b - 0.3, 92.0 - a + 0.3) for a, b in drives]
    make_street_edge("Ground_West_Opposite", EdgePath(line_path((KERB_FAR, 92.0), (KERB_FAR, -92.0))), m, curb_top=-0.15, walk_top=-0.165, lip=-0.225, base=-0.40, walk_col=WALK, chunk=24.0)
    for nm in ("Near", "Opposite"):
        for q in ("Curb", "Walk"): join_prefix(f"Ground_West_{nm}_{q}")
    B = Batch("Ground_West_Walk_Joints")
    for k in range(-24, 27):
        for x0, x1 in ((KERB + 0.22, WALK_BACK - 0.02), (WALK_BACK_FAR + 0.02, KERB_FAR - 0.22)):
            y = k * 1.5 + 0.3
            if any(a - 1 < y < b + 1 for a, b in (near if x0 > KERB_FAR else drives)): continue
            B.box(x0, x1, y - 0.014, y + 0.014, -0.18, -0.162, shade(WALK, 0.72))
    B.done()
    # HER front: two lawns, the drive with the stain where the truck stood, the walk to the porch, the bed under the window
    striped("Ground_West_Yard", WALK_BACK, FX, -11.5, DRIVE[0], -0.15, -0.07, -0.45); striped("Ground_West_Yard_N", WALK_BACK, FX - 0.0, DRIVE[1], 24.0, -0.15, -0.07, -0.45)
    striped("Ground_West_Yard_Next_S", WALK_BACK, FX, -92.0, -22.0, -0.15, -0.07, -0.45, step=1.5); striped("Ground_West_Yard_Next_S2", WALK_BACK, FX, -17.0, -11.5, -0.15, -0.07, -0.45, step=1.5); striped("Ground_West_Yard_Next_N", WALK_BACK, FX, 29.0, 92.0, -0.15, -0.07, -0.45, step=1.5)
    drive_way("Ground_West_Driveway", DRIVE[0], DRIVE[1], FX, -0.045); drive_way("Ground_West_Driveway_S", -22.0, -17.0, FX, -0.045); drive_way("Ground_West_Driveway_N", 24.0, 29.0, FX, -0.045)
    zd = lambda x: -0.165 + 0.12 * (x - WALK_BACK) / (FX - WALK_BACK)
    B = Batch("Ground_West_Driveway_Joints")
    for x in (-9.2, -7.0, -4.8): B.box(x - 0.014, x + 0.014, DRIVE[0], DRIVE[1], zd(x) - 0.02, zd(x) + 0.004, shade(WALK, 0.66))
    ym = sum(DRIVE) / 2; B.prism([(WALK_BACK, -0.2), (FX, -0.08), (FX, -0.041), (WALK_BACK, -0.161)], "Y", ym - 0.014, ym + 0.014, shade(WALK, 0.66)); B.done()
    if truck: make_car("Truck", -6.4, ym, 5.2, (0.34, 0.40, 0.48, 1.0), pickup=True, along="X", z0=-0.10)
    B = Batch("Driveway_Oil_Stain")                                          # where a truck dripped for three years
    for dx, dy, rx, ry, c in ((0.0, 0.0, 0.52, 0.36, 0.62), (0.40, 0.22, 0.24, 0.17, 0.56), (-0.46, -0.16, 0.20, 0.13, 0.66), (0.10, -0.42, 0.13, 0.09, 0.60), (-0.9, 0.30, 0.10, 0.08, 0.68), (0.75, -0.2, 0.09, 0.07, 0.64)):
        cx, cy = -5.9 + dx, 7.05 + dy; p = [(cx + rx * (1 + 0.16 * math.sin(3 * a + dx * 9)) * math.cos(a), cy + ry * (1 + 0.18 * math.sin(4 * a + dy * 7)) * math.sin(a)) for a in (math.tau * i / 16 for i in range(16))]
        B.loft([[(u, v, zd(u) - 0.02) for u, v in p], [(u, v, zd(u) + 0.004) for u, v in p]], shade(WALK, c))
    B.done()
    B = Batch("Front_Walk"); gz = -0.055
    for k in range(6): B.box(-5.70, -4.62, DRIVE[0] - 1.13 * (k + 1) + 0.012, DRIVE[0] - 1.13 * k, -0.35, gz + 0.004 * (k % 2), shade(WALK, 0.98 + 0.05 * (k % 2)))
    B.box(-5.70, -4.62, -1.36, DRIVE[0] - 6.78, -0.35, gz, WALK); B.done()
    B = Batch("Front_Bed"); B.box(-3.55, FX, 1.05, DRIVE[0] - 0.12, -0.35, -0.045, MULCH); B.box(-3.55, FX, -7.3, -2.75, -0.35, -0.045, MULCH)
    for y0, y1 in ((1.05, DRIVE[0] - 0.12), (-7.3, -2.75)):
        n = int((y1 - y0) / 0.24)
        for k in range(n): B.box(-3.66, -3.545, y0 + k * 0.24 + 0.006, y0 + (k + 1) * 0.24 - 0.006, -0.35, 0.02 + 0.012 * _h(k, y0), shade((0.66, 0.42, 0.33), 0.86 + 0.3 * _h(y0, k)))
    B.done()
    for k, (y, r, h, bl) in enumerate(((1.55, 0.46, 0.66, None), (4.62, 0.46, 0.70, None), (2.50, 0.34, 0.46, (0.90, 0.48, 0.30, 1.0)), (3.45, 0.36, 0.48, (0.90, 0.30, 0.40, 1.0)), (-3.4, 0.45, 0.6, None), (-5.0, 0.36, 0.45, (0.90, 0.30, 0.40, 1.0)), (-6.6, 0.45, 0.6, None))):
        B = Batch(f"Shrub_West_{k}"); bush(B, -3.05, y, r, h, -0.05, (0.30, 0.43, 0.24, 1.0), seed=31 + k, n=7, bloom=bl); B.done()
    B = Batch("Foundation_West_Grade"); B.box(-2.66, FX + 0.01, -7.4, 5.2, -0.35, 0.06, (0.62, 0.60, 0.56, 1.0)); B.done()
    B = Batch("House_West_Window_Trim")                                      # the outside of her two front windows: seen from the porch side of a wide shot
    for y, z, w, h in ((WIN_Y, WIN_Z, WIN_W, WIN_H), LWIN):
        for a in ((y - w / 2 - 0.10, y - w / 2, z - h / 2 - 0.1, z + h / 2 + 0.1), (y + w / 2, y + w / 2 + 0.10, z - h / 2 - 0.1, z + h / 2 + 0.1), (y - w / 2, y + w / 2, z + h / 2, z + h / 2 + 0.1)): B.box(FX - 0.04, FX, *a, WHITE)
        B.box(FX - 0.10, FX, y - w / 2 - 0.14, y + w / 2 + 0.14, z - h / 2 - 0.12, z - h / 2 - 0.03, WHITE)
    B.done()
    # the porch: "on the porch with her rosary": two shell-backed chairs
    B = Batch("Front_Porch"); a, b, xo = -2.62, 0.92, -4.50
    B.box(xo, FX, a, b, -0.35, -0.02, WALK); B.box(xo - 0.36, xo, -1.40, -0.20, -0.35, -0.04, WALK); B.box(xo - 0.02, xo + 0.02, a, b, -0.06, -0.015, shade(WALK, 0.85))
    B.box(xo + 0.02, xo + 0.24, a - 0.1, b + 0.1, 2.34, 2.56, WHITE); B.prism([(xo - 0.25, 2.555), (FX, 2.55), (FX, 3.02), (xo - 0.25, 2.70)], "Y", a - 0.25, b + 0.25, ROOF_TILE); B.box(xo + 0.10, FX, a, b, 2.52, 2.56, (0.80, 0.86, 0.86, 1.0))
    for y in (a, b): B.box(xo + 0.02, FX, y - 0.06, y + 0.06, 2.36, 2.56, WHITE)
    for y in (a + 0.10, b - 0.10): B.box(xo + 0.05, xo + 0.21, y - 0.08, y + 0.08, -0.02, 2.34, WHITE); B.box(xo + 0.0, xo + 0.26, y - 0.13, y + 0.13, -0.02, 0.14, WHITE); B.box(xo + 0.01, xo + 0.25, y - 0.12, y + 0.12, 2.22, 2.34, WHITE)
    B.done()
    for k, y in enumerate((0.42, -2.05)):
        B = Batch(f"Front_Porch_Chair_{k}"); c = (0.30, 0.46, 0.44, 1.0); x = -3.25; B.rbox((x, y, 0.40), (0.50, 0.52, 0.04), c, pitch=-0.08); B.rbox((x + 0.27, y, 0.68), (0.045, 0.54, 0.56), c, pitch=0.24)
        for q in range(4): B.rbox((x + 0.250, y - 0.195 + q * 0.13, 0.70), (0.030, 0.05, 0.46), shade(c, 1.2), pitch=0.24)
        for s in (-1, 1): B.tube([(x + 0.30, y + s * 0.27, 0.0), (x - 0.24, y + s * 0.29, 0.0), (x - 0.27, y + s * 0.29, 0.30), (x - 0.24, y + s * 0.29, 0.60), (x + 0.26, y + s * 0.28, 0.63)], 0.017, WHITE, 6)
        B.done()
    B = Batch("Front_Porch_Pot"); B.cyl((-4.15, 0.45, 0.16), 0.15, 0.20, 0.36, TERRACOTTA, 12); bush(B, -4.15, 0.45, 0.28, 0.5, 0.30, (0.32, 0.46, 0.25, 1.0), 5, bloom=(0.92, 0.36, 0.42, 1.0)); B.done()
    # trees on both sides of the street, lamps, a hydrant, cars where cars stand on a Sunday
    G1, G2, G3 = (0.30, 0.43, 0.24), (0.34, 0.47, 0.25), (0.28, 0.40, 0.26); pink = (0.84, 0.44, 0.56)
    tree("Tree_West_Myrtle", -7.6, -2.6, 3.7, 1.35, seed=3, stems=4, bark=(0.62, 0.52, 0.42, 1.0), col=G2, bloom=pink, n=20)
    tree("Tree_West_Next", -8.2, 14.6, 6.4, 2.5, seed=8, col=G1); tree("Tree_West_Next_S", -8.0, -13.8, 6.0, 2.4, seed=12, col=G3)
    for i, (x, y, h, r, c, st, bl) in enumerate(((-26.6, -0.6, 7.2, 2.9, G1, 1, None), (-27.6, -17.2, 4.2, 1.7, G2, 4, pink), (-26.4, -33.6, 6.8, 2.7, G3, 1, None), (-27.8, 16.8, 4.4, 1.8, G2, 4, pink), (-26.2, 33.8, 7.4, 3.0, G1, 1, None), (-26.6, -51.0, 6.6, 2.6, G2, 1, None), (-26.6, 51.0, 6.6, 2.6, G3, 1, None))):
        tree(f"Tree_West_Across_{i}", x, y, h, r, z=-0.13, seed=20 + i, col=c, stems=st, bloom=bl, bark=(0.62, 0.52, 0.42, 1.0) if st > 1 else BARK, n=13 if abs(y) < 36 else 8)
    tree("Tree_West_Oak_Young", -28.3, 11.6, 5.8, 2.1, z=-0.13, seed=37, col=G3, n=12)
    for k, (x, y, s) in enumerate(((KERB_FAR - 0.62, 0.4, 1), (KERB + 0.62, 21.0, -1), (KERB + 0.62, -26.0, -1))):
        B = Batch(f"Street_Light_{k}"); c = (0.34, 0.36, 0.36, 1.0); B.cyl((x, y, 0.15), 0.13, 0.11, 0.7, c, 10); B.cyl((x, y, 2.9), 0.075, 0.055, 5.8, c, 8); B.tube([(x, y, 5.6), (x + s * 0.5, y, 6.0), (x + s * 1.6, y, 6.05)], 0.045, c); B.box(x + s * 1.45, x + s * 2.05, y - 0.13, y + 0.13, 5.93, 6.07, shade(c, 1.2)); B.done()
    B = Batch("Street_Hydrant"); x, y, c = KERB + 0.55, 11.2, (0.78, 0.62, 0.20, 1.0); B.cyl((x, y, 0.16), 0.11, 0.10, 0.62, c, 10); B.ball((x, y, 0.48), 0.115, c, seg=10); B.cyl((x, y, 0.30), 0.055, 0.055, 0.36, c, 8, "Y"); B.cyl((x - 0.11, y, 0.28), 0.07, 0.07, 0.12, c, 8, "X"); B.done()
    B = Batch("Mailbox_West"); x, y, c = WALK_BACK + 0.32, 9.95, (0.16, 0.16, 0.17, 1.0); B.box(x - 0.06, x + 0.06, y - 0.06, y + 0.06, -0.3, 1.0, (0.20, 0.20, 0.21, 1.0)); B.box(x - 0.26, x + 0.26, y - 0.10, y + 0.10, 0.98, 1.12, c); B.cyl((x, y, 1.12), 0.10, 0.10, 0.52, c, 10, "X"); B.box(x - 0.14, x - 0.02, y - 0.13, y - 0.10, 1.12, 1.30, RED); B.done()
    B = Batch("Street_Utility_Box"); x, y = WALK_BACK + 0.8, -9.6; B.box(x - 0.45, x + 0.45, y - 0.55, y + 0.55, -0.25, -0.08, WALK); B.prism([(x - 0.40, -0.08), (x + 0.40, -0.08), (x + 0.40, 0.72), (x - 0.30, 0.72), (x - 0.40, 0.55)], "Y", y - 0.48, y + 0.48, (0.30, 0.42, 0.34, 1.0)); B.done()
    cars = (("Car_Opposite_Drive", -27.3, sum(drives[3]) / 2 + 1.0, 4.6, (0.72, 0.72, 0.70, 1.0), "-X", {}, -0.13), ("Car_Kerb", KERB_FAR + 1.02, -17.6, 4.5, (0.42, 0.16, 0.15, 1.0), "Y", {}, STREET_Z))
    for nm, x, y, L, c, al, kw, z0 in cars: make_car(nm, x, y, L, c, along=al, z0=z0, **kw); join_prefix(nm)
    B = Batch("Hoop_Opposite"); a, b = drives[4]; x, y, c = -24.4, b + 0.45, (0.22, 0.22, 0.24, 1.0); B.cyl((x, y, 1.45), 0.06, 0.05, 3.3, c, 8); B.tube([(x, y, 2.9), (x - 0.55, y, 3.05)], 0.04, c); B.box(x - 0.60, x - 0.55, y - 0.60, y + 0.60, 2.75, 3.55, WHITE); B.box(x - 0.62, x - 0.60, y - 0.25, y + 0.25, 2.90, 3.22, RED); B.cyl((x - 0.85, y, 2.88), 0.23, 0.23, 0.04, (0.86, 0.36, 0.16, 1.0), 12); B.done()
    # behind the houses: their fences, the next street's roofs, then the woods
    board_fence("Fence_W_Rear", "Y", -47.0, -70.0, 70.0, -0.2, inner=-1, wide=1.2)
    B = Batch("Roofs_West")
    for i, y in enumerate(range(-76, 90, 15)): far_house(B, -58.0 - 3 * _h(i, 8), y + 3 * _h(i, 9), "Y", 11.5, 9.0, (5.4 if i % 3 == 1 else 2.8), ("tan", "brick", "grey", "stucco", "cream")[i % 5])
    B.done()
    for i, (x, y, h, r) in enumerate(((-50.0, -36.0, 9.0, 3.6), (-49.4, -17.0, 8.0, 3.2), (-51.0, 0.6, 10.0, 4.0), (-50.6, 36.0, 9.6, 3.8))): tree(f"Tree_West_Rear_{i}", x, y, h, r, z=-0.2, seed=50 + i, col=(G1, G3, G2)[i % 3], n=8)
    # each end of the street: it meets a cross street, and a house looks back down it
    for s, nm, mat in ((1, "N", "grey"), (-1, "S", "cream")):
        bx(f"Ground_West_Cross_{nm}", -60.0, 6.0, s * 71.0, s * 79.0, -0.50, STREET_Z + 0.002, ASPHALT); house(f"Neighbor_End_{nm}", -17.6, s * 86.0, "-Y" if s > 0 else "+Y", mat, side=s, detail=0, seed=60 + s, z=-0.12); tree(f"Tree_End_{nm}", -27.0, s * 82.0, 8.0, 3.4, z=-0.15, seed=70 + s, n=10)
        bx(f"Ground_West_End_{nm}", -112.0, 6.0, s * 79.0, s * 104.0, -0.60, -0.13, GRASS_FAR)
    treeline("Woods_West", [(6.0, 99.0), (-40.0, 100.0), (-78.0, 92.0), (-88.0, 60.0), (-90.0, 20.0), (-90.0, -20.0), (-88.0, -60.0), (-78.0, -92.0), (-40.0, -100.0), (6.0, -99.0)], 11.0, seed=4)
    # the house next door on the south side, as the living-room window sees it
    house("Neighbor_South", -2.9, -19.0, "-X", "brick", w=13.5, side=1, detail=0, seed=33, z=-0.08)


def build_backyard():
    """east, through the back door and the landing's window"""
    Z = -0.22
    B = Batch("Porch_Step"); B.box(BX, 3.10, 0.62, 1.78, -0.40, -0.02, WALK); B.done()
    B = Batch("Patio_Slab"); n = 3
    for i in range(3):
        for j in range(4): B.box(3.10 + i * 1.25 + 0.012, 3.10 + (i + 1) * 1.25, -0.30 + j * 1.25 + 0.012, -0.30 + (j + 1) * 1.25, -0.45, -0.13 - 0.003 * ((i + j) % 2), shade(WALK, 0.96 + 0.07 * _h(i, j)))
    B.box(3.10, 6.85, -0.30, 4.70, -0.45, -0.15, shade(WALK, 0.7)); B.done()
    B = Batch("Ground_East_Bed"); B.box(BX, 3.10, 1.78, 8.0, -0.45, -0.17, MULCH); B.box(BX + 0.4, 3.35, -7.0, -0.10, -0.45, -0.19, MULCH); B.done()
    striped("Ground_East_Lawn", 6.85, 16.6, -11.0, 11.0, -0.19, Z, -0.55); striped("Ground_East_Lawn_S", BX, 6.85, -11.0, -0.30, -0.19, -0.19, -0.55); striped("Ground_East_Lawn_N", BX, 6.85, 4.70, 11.0, -0.19, -0.19, -0.55)
    bx("Ground_East_Far", 16.4, 86.0, -70.0, 70.0, -0.62, -0.23, GRASS_FAR); bx("Ground_East_Far_N", BX, 16.6, 11.0, 70.0, -0.62, -0.23, GRASS_FAR); bx("Ground_East_Far_S", BX, 16.6, -70.0, -11.0, -0.62, -0.23, GRASS_FAR)
    board_fence("East_Fence", "Y", 16.4, -11.0, 11.0, Z, inner=-1); board_fence("East_Fence_N", "X", 11.0, BX, 16.4, Z, inner=-1, wide=0.28); board_fence("East_Fence_S", "X", -11.0, BX, 16.4, Z, inner=1, wide=0.28)
    # the lemon tree in its pot, its fruit
    B = Batch("Patio_Lemon"); x, y = 4.05, 2.85; B.cyl((x, y, 0.09), 0.19, 0.26, 0.44, TERRACOTTA, 14); B.cyl((x, y, 0.30), 0.285, 0.285, 0.07, shade(TERRACOTTA, 1.08), 14); B.cyl((x, y, 0.33), 0.24, 0.24, 0.03, MULCH, 12); B.tube([(x, y, 0.3), (x + 0.02, y, 0.75), (x - 0.02, y + 0.03, 1.15)], 0.032, BARK)
    bush(B, x, y, 0.52, 1.05, 0.75, (0.27, 0.45, 0.22, 1.0), 41, n=16)
    for k in range(9): a = k * 2.399; q = 0.40 + 0.07 * min(1.0, k / 2); B.ball((x + q * math.cos(a), y + q * math.sin(a), 1.00 + 0.07 * k), 0.048, (0.96, 0.84, 0.20, 1.0), squash=1.2, seg=7)
    B.done()
    # a plastic chair and a small table on the patio
    for k, (x, y, yaw) in enumerate(((5.45, 1.60, 0.35), (5.25, 0.20, -0.45))):
        B = Batch(f"Patio_Chair_{k}"); c = (0.90, 0.91, 0.89, 1.0); ca, sa = math.cos(yaw), math.sin(yaw); P = lambda u, v, z: (x + u * ca - v * sa, y + u * sa + v * ca, z)
        B.rbox(P(0, 0, 0.27), (0.46, 0.47, 0.035), c, yaw=yaw); g = -0.13
        for u, v in ((-0.20, -0.21), (-0.20, 0.21), (0.21, -0.20), (0.21, 0.20)): B.tube([P(u * 1.14, v * 1.12, g), P(u, v, 0.27)], 0.022, c)
        for q in range(5): B.rbox(P(0.25, -0.18 + q * 0.09, 0.53), (0.026, 0.06, 0.50), c, yaw=yaw, pitch=0.17)
        B.rbox(P(0.30, 0, 0.80), (0.034, 0.48, 0.09), c, yaw=yaw, pitch=0.17)
        for v in (-0.255, 0.255): B.tube([P(-0.21, v, 0.27), P(-0.23, v, 0.47), P(0.24, v, 0.50)], 0.021, c)
        B.done()
    B = Batch("Patio_Table"); x, y = 4.72, 0.98; B.cyl((x, y, 0.34), 0.30, 0.30, 0.035, (0.90, 0.91, 0.89, 1.0), 18); [B.tube([(x + 0.26 * math.cos(a), y + 0.26 * math.sin(a), -0.13), (x + 0.12 * math.cos(a), y + 0.12 * math.sin(a), 0.33)], 0.022, (0.90, 0.91, 0.89, 1.0)) for a in (0.5, 2.6, 4.7)]; B.cyl((x + 0.05, y - 0.04, 0.41), 0.05, 0.065, 0.10, TERRACOTTA, 10); B.ball((x + 0.05, y - 0.04, 0.51), 0.09, (0.42, 0.56, 0.36, 1.0), noise=0.25, seed=2); B.done()
    # the clothesline: two iron T posts, sheets and towels with folds in them
    LX, IR = 9.4, (0.60, 0.61, 0.60, 1.0)
    for k, y in enumerate((-3.4, 4.0)):
        B = Batch(f"Clothesline_Post_{k}"); B.cyl((LX, y, 0.86), 0.045, 0.045, 2.30, IR, 8); B.cyl((LX, y, 1.98), 0.035, 0.035, 1.20, IR, 8, "X"); B.tube([(LX - 0.45, y, 1.98), (LX, y, 1.55)], 0.022, IR); B.tube([(LX + 0.45, y, 1.98), (LX, y, 1.55)], 0.022, IR); B.done()
    B = Batch("Clothesline_Lines"); [B.tube([(LX + dx, -3.4 + 7.4 * t / 6, 1.985 - 0.07 * (1 - (2 * t / 6 - 1) ** 2)) for t in range(7)], 0.012, (0.88, 0.88, 0.86, 1.0), 5) for dx in (-0.5, 0.0, 0.5)]; B.done()
    for k, (dx, y0, y1, h, c, t) in enumerate(((-0.5, -2.55, -1.15, 1.15, (0.94, 0.94, 0.92), None), (0.0, -0.75, -0.05, 0.75, (0.74, 0.26, 0.22), (0.93, 0.88, 0.78)), (0.0, 0.15, 0.80, 0.72, (0.36, 0.50, 0.66), None), (0.5, 1.35, 2.75, 1.12, (0.90, 0.84, 0.70), (0.62, 0.70, 0.62)), (-0.5, 2.10, 2.70, 0.62, (0.93, 0.93, 0.91), RED[:3]))):
        B = Batch(f"Clothesline_Towel_{k}"); p = [(LX + dx - 0.035 + d, u) for u, d in folds(y0, y1, 0.0, 0.050, max(3, int((y1 - y0) / 0.18)), 0.024)]; top = 1.945; B.prism(p, "Z", top - h, top, c + (1.0,))
        if t: B.prism([(a + 0.003, b) for a, b in p], "Z", top - h + 0.10, top - h + 0.18, t + (1.0,)); B.prism([(a - 0.003, b) for a, b in p], "Z", top - h + 0.10, top - h + 0.18, t + (1.0,))
        n = max(2, int((y1 - y0) / 0.5) + 1); [B.box(LX + dx - 0.03, LX + dx + 0.03, y0 + 0.05 + (y1 - y0 - 0.1) * i / (n - 1) - 0.014, y0 + 0.05 + (y1 - y0 - 0.1) * i / (n - 1) + 0.014, 1.90, 2.01, (0.78, 0.62, 0.40, 1.0)) for i in range(n)]; B.done()
    # the shed in the corner, a wheelbarrow's worth of garden along the fence
    B = Batch("Yard_Shed"); L = Lot(B, 12.6, 6.4, "-X"); c = (0.60, 0.66, 0.62, 1.0); b = L.box; b(-1.6, 1.6, 0, 2.4, Z - 0.2, Z + 2.05, c); L.roof("u", -1.6, 1.6, 0, 2.4, Z + 2.05, 0.75, (0.42, 0.40, 0.38, 1.0), c, over=0.22, t=0.08, lines=4)
    for i in range(9): b(-1.6 + i * 0.4 - 0.02, -1.6 + i * 0.4 + 0.02, -0.02, 0, Z, Z + 2.05, shade(c, 0.85))
    b(-0.72, 0.72, -0.05, 0, Z + 0.05, Z + 1.92, WHITE); b(-0.64, -0.02, -0.075, 0, Z + 0.12, Z + 1.85, shade(c, 0.9)); b(0.02, 0.64, -0.075, 0, Z + 0.12, Z + 1.85, shade(c, 0.9)); [L._prism([(-0.60 if s < 0 else 0.06, Z + 0.2), (-0.50 if s < 0 else 0.16, Z + 0.2), (-0.06 if s < 0 else 0.60, Z + 1.78), (-0.16 if s < 0 else 0.50, Z + 1.78)], "v", -0.10, -0.07, WHITE) for s in (-1, 1)]; b(-0.10, 0.10, -0.12, 0, Z + 0.96, Z + 1.02, (0.3, 0.3, 0.32, 1.0)); b(-0.8, 0.8, -0.8, 0.0, Z - 0.2, Z + 0.06, (0.55, 0.47, 0.38, 1.0)); B.done()
    B = Batch("Yard_Garden"); c = (0.52, 0.42, 0.32, 1.0); x0, x1, y0, y1 = 13.2, 15.4, -5.2, 0.6; B.box(x0, x1, y0, y1, Z - 0.2, Z + 0.20, MULCH); [B.box(*q, Z - 0.2, Z + 0.26, c) for q in ((x0 - 0.05, x0, y0, y1), (x1, x1 + 0.05, y0, y1), (x0 - 0.05, x1 + 0.05, y0 - 0.05, y0), (x0 - 0.05, x1 + 0.05, y1, y1 + 0.05))]
    for i in range(3):
        for j in range(6):
            x, y = x0 + 0.4 + i * 0.7, y0 + 0.5 + j * 0.95; k = i * 6 + j; r = 0.24 + 0.06 * _h(i, j); bush(B, x, y, r, 0.55 + 0.3 * _h(j, i), Z + 0.18, (0.30, 0.48, 0.24, 1.0), k, n=1); B.cyl((x, y, Z + 0.62), 0.016, 0.016, 0.95, (0.62, 0.50, 0.34, 1.0), 5)
            if i == 0: [B.ball((x - r * 0.9, y + 0.10 * (q - 1), Z + 0.40 + 0.09 * q), 0.035, (0.82, 0.20, 0.14, 1.0), squash=1.3, seg=6) for q in range(2)]
    B.done()
    B = Batch("Yard_Shrubs"); [bush(B, 15.7, y, 0.55, 0.95, Z, (0.29, 0.42, 0.23, 1.0), int(y * 3) + 50, n=3, bloom=(0.88, 0.40, 0.52, 1.0) if k % 2 else None) for k, y in enumerate((1.9, 3.0, 9.6, -6.6, -7.8, -9.2))]; [bush(B, 2.86, y, 0.24, 0.5, -0.17, (0.32, 0.46, 0.25, 1.0), int(y * 5), n=3, bloom=(0.94, 0.70, 0.24, 1.0)) for y in (2.75, 3.3, 3.85)]; B.done()
    tree("Oak_East", 12.2, -8.0, 7.6, 3.2, z=Z, seed=51, col=(0.29, 0.41, 0.23), n=20)
    # over the fence: the backs of the next street, trees between, more roofs, the woods
    back_of_house("Neighbor_E", 27.0, 1.2, "-X", "stucco", w=13.0, seed=1); back_of_house("Neighbor_E2", 28.2, -16.5, "-X", "brick", w=12.0, two=False, seed=2); back_of_house("Neighbor_E3", 27.6, 18.0, "-X", "tan", w=12.5, two=False, seed=3)
    back_of_house("Neighbor_E_N", 9.0, 21.0, "-Y", "grey", w=13.0, two=True, seed=4)
    for i, (x, y, h, r) in enumerate(((21.5, 9.6, 8.4, 3.3), (21.8, -3.9, 10.4, 3.7), (20.5, 24.0, 7.6, 3.0), (40.5, 9.0, 9.6, 3.9), (41.0, -8.0, 9.0, 3.6), (19.0, -18.0, 7.4, 3.0))): tree(f"Tree_East_{i}", x, y, h, r, z=-0.23, seed=80 + i, col=((0.30, 0.43, 0.24), (0.34, 0.46, 0.25), (0.27, 0.39, 0.25))[i % 3], n=9)
    B = Batch("Roofs_East"); [far_house(B, 52.0 + 3 * _h(i, 3), y, "Y", 11.5, 9.0, 5.4 if i % 2 else 2.8, ("brick", "grey", "tan", "cream")[i % 4]) for i, y in enumerate(range(-42, 50, 15))]; B.done()
    treeline("Woods_East", [(3.0, -62.0), (40.0, -60.0), (66.0, -44.0), (72.0, 0.0), (66.0, 44.0), (40.0, 60.0), (3.0, 62.0)], 11.0, seed=9)
    # her own back wall where the door and the landing's window show it
    B = Batch("House_East_Wall"); st = STUCCO; B.box(SBX + 0.2, SBX + 0.212, -5.4, 0.10, -0.3, 1.70, st); B.box(SBX + 0.2, SBX + 0.212, -5.4, 0.10, 3.0, SWZ, st); B.box(SBX + 0.2, SBX + 0.212, -0.30, 0.10, 1.70, 3.0, st); B.box(SBX + 0.2, SBX + 0.212, -5.4, -1.30, 1.70, 3.0, st)
    B.box(BX, SBX + 0.212, 0.10, 0.112, -0.3, SWZ, st); B.box(BX - 0.002, BX + 0.012, 0.10, 0.70, -0.3, CEIL, st); B.box(BX - 0.002, BX + 0.012, 1.70, 5.2, -0.3, CEIL, st)
    B.tube([(SBX + 0.27, 0.05, 5.3), (SBX + 0.27, 0.05, -0.05), (SBX + 0.42, 0.05, -0.12)], 0.04, WHITE); B.done()


def build_house(variant="rosary"):
    """variant: 'rosary' (this locale) or 'eggs' (grandmother_kitchen_morning's dressing, his truck in the drive)"""
    out = K.build_outside; K.build_outside = lambda truck: None
    try:
        with _Without(LEFT_OUT, ONE_MESH): K.build_kitchen(variant)
    finally: K.build_outside = out
    build_shell(); build_plank_floor(); build_window_dressing(); build_table(); build_counter(); build_walls(); build_ceiling(); build_hall(); build_living_room()
    if variant == "rosary": dress_table_afternoon()
    build_street(truck=(variant == "eggs")); build_backyard()


def main():
    clear_scene()
    build_house("rosary")
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/ramos_kitchen_morning.glb"))
    print(f"\n[build_ramos_kitchen_morning] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
