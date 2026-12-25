"""
build_nexcorp_gas_go.py
══════════════════════════════════════════════════════════════════
VOL 6 · NexCorp Gas & Go · Skip Donnelly's shift.

Across the intersection from the Kwik Stop. Per _VOL6_WIKI.md:
'Skip's shift. Across the intersection from the Kwik Stop. The
locker (#4, combination is Skip's ex-wife's birthday backward).'

Distinguishing notes from the Kwik Stop:
  · Smaller convenience footprint, BIGGER pump-canopy presence
    (visible through windows)
  · Employee locker room visible at back (#4 prominent)
  · NexCorp corporate-blue brand vs Kwik Stop's brand red
  · Skip's manager office at back-left
  · Less stocked, more transactional (gas station-first)

Footprint: 12m W × 9m D shop, 3.3m ceiling, a stockroom 4.5m deep behind it.
Pumps + canopy outside visible through south window.

DRAFT 8 (2026-12-24, "building out those 3D backgrounds as reference for the
splats"). The painter paints this set from many angles and the paint is laid
on its surfaces, so a hole or a bare board in it comes out as broken paint.
  · closed: one ground under everything (the lot was four slabs with a gap
    right outside the glass door), the door's frame, transom and threshold;
  · the front: two real door leaves, larger picture windows;
  · rooms behind the doors: the stockroom with its bare bulb (ch 9), a staff
    nook round the lockers, the office in clear glass over a knee wall;
  · the walls, the counter, the coffee, the cooler, the cigarettes, the floor
    fitted out; many small parts joined into one mesh (tidy_parts);
  · outside to the horizon all the way round: the canopy and its eight pumps,
    a tunnel a car can turn into, the back lot behind it closed on four sides,
    Gallatin 5 m farther off, Fifth and its signals, shops, the suburb's
    houses, three rings of trees; a van that is a van.
DRAFT 9 (2026-12-25, the user: "clerks never have their backs and the register exposed to the whole of the store, their backs should be
against a wall"): the counter runs along the east wall, Skip between it and his back bar with the cigarettes; a low gate lets him in;
two drinks coolers and the ATM stand on the north wall where the cigarettes hung.
Draft 10 should: give the lockers dents and stickers and the shop a second kind
of floor display; open one bay of the counter as a shelf; put cars on Gallatin
that pass (they would have to move); dress the car wash's inside for a camera
that goes in.

Run:
    blender --background --python build_nexcorp_gas_go.py

Output:
    godot/assets/3d/locales/nexcorp_gas_go.glb
"""

# AUDIT: real kits  (tools/audit records this set through the real stage kits)
import bpy
import math
import os
import sys

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
for _d in (_SCRIPT_DIR, os.path.dirname(_SCRIPT_DIR)):
    if _d not in sys.path:
        sys.path.insert(0, _d)

OUTPUT_DIR  = "../../../assets/3d/locales"
OUTPUT_NAME = "nexcorp_gas_go.glb"


# ── Palette ──────────────────────────────────────────────────────
# NexCorp brand: corporate blue + white + dark grey institutional
COL_FLOOR_TILE      = (0.78, 0.74, 0.70, 1.0)
COL_FLOOR_GROUT     = (0.32, 0.30, 0.28, 1.0)
COL_WALL_WHITE      = (0.90, 0.92, 0.94, 1.0)
COL_WALL_NEXCORP    = (0.16, 0.32, 0.56, 1.0)   # NexCorp corporate blue
COL_CEILING_TILE    = (0.86, 0.88, 0.86, 1.0)
COL_GLASS           = (0.62, 0.78, 0.82, 0.55)
COL_METAL_STEEL     = (0.66, 0.68, 0.70, 1.0)
COL_METAL_BLACK     = (0.18, 0.16, 0.14, 1.0)
COL_LOCKER_GREY     = (0.42, 0.44, 0.48, 1.0)
COL_LOCKER_DOORSEAM = (0.32, 0.34, 0.38, 1.0)
COL_COUNTER_LAMINATE= (0.42, 0.40, 0.38, 1.0)
COL_COFFEE_BROWN    = (0.32, 0.18, 0.10, 1.0)
COL_PAPER           = (0.92, 0.88, 0.78, 1.0)

SNACK_TINTS = [
    (0.96, 0.32, 0.18, 1.0), (0.18, 0.62, 0.92, 1.0),
    (0.96, 0.86, 0.28, 1.0), (0.32, 0.78, 0.42, 1.0),
    (0.96, 0.46, 0.22, 1.0), (0.66, 0.32, 0.78, 1.0),
    (0.88, 0.88, 0.88, 1.0),
]

CEIL_Z = 3.30          # (draft 8) 3.00 before: the room pressed down on every wide view

# (2026-10-06) packaging, not primaries: a gas station's shelves read by
# their BRAND grammar — a bag with a band and a crimp, a tray of bars, a
# quart of oil with its cap — never by a solid saturated block
BRAND_TINTS = [
    (0.80, 0.18, 0.14, 1.0), (0.16, 0.30, 0.62, 1.0), (0.94, 0.74, 0.16, 1.0),
    (0.24, 0.50, 0.26, 1.0), (0.44, 0.20, 0.46, 1.0), (0.90, 0.46, 0.14, 1.0),
    (0.12, 0.12, 0.14, 1.0), (0.86, 0.84, 0.80, 1.0),
]
BAND_TINTS = [(0.96, 0.86, 0.30, 1.0), (0.96, 0.96, 0.94, 1.0), (0.82, 0.16, 0.14, 1.0), (0.14, 0.14, 0.16, 1.0)]


def clear_scene():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for mesh in list(bpy.data.meshes):
        bpy.data.meshes.remove(mesh, do_unlink=True)


def _finalize_mesh(name, verts, faces, base_color):
    mesh = bpy.data.meshes.new(name + "_mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    if not mesh.vertex_colors:
        mesh.vertex_colors.new(name="Col")
    layer = mesh.vertex_colors["Col"]
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            layer.data[li].color = base_color
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def _make_box_vendored(name, center, size, base_color, open_faces=None):
    open_faces = open_faces or set()
    cx, cy, cz = center
    sx, sy, sz = size
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    verts = [
        (cx-hx, cy-hy, cz-hz), (cx+hx, cy-hy, cz-hz),
        (cx+hx, cy+hy, cz-hz), (cx-hx, cy+hy, cz-hz),
        (cx-hx, cy-hy, cz+hz), (cx+hx, cy-hy, cz+hz),
        (cx+hx, cy+hy, cz+hz), (cx-hx, cy+hy, cz+hz),
    ]
    face_defs = [('-Z',(0,3,2,1)),('+Z',(4,5,6,7)),
                 ('-Y',(0,1,5,4)),('+Y',(2,3,7,6)),
                 ('-X',(3,0,4,7)),('+X',(1,2,6,5))]
    out_faces = [vids for tag, vids in face_defs if tag not in open_faces]
    return _finalize_mesh(name, verts, out_faces, base_color)


# ── a quarter turn (draft 9) ──
# The user (2026-12-25): "clerks never have their backs and the register exposed to the whole of the store, their backs should be
# against a wall." The counter stood across the front of the store with Skip behind it, his back and the till to the aisle. It runs
# along the east wall now: Skip between it and his back bar, the cigarettes on the wall behind him, the front window at his left hand.
# What makes up the counter and the back bar is still drawn lying along X; inside `with turned(...)` it is laid a quarter turn round,
# so that what looked south looks west.
_TURN = None
COUNTER_AT = ((3.5, 1.4), (3.85, 2.40))        # its middle as drawn, its middle as it stands: 4 m from the window to the gate
BACKBAR_AT = ((0.6, 8.89), (5.89, 2.65))       # the cigarettes' case and its cupboards: drawn on the north wall, standing on the east one


class turned:
    def __init__(self, at):
        (ax, ay), (X, Y) = at
        self.t = (X - ay, Y + ax, 0.0, 0.0, -1.0)               # (x, y) as drawn -> (X + y - ay, Y - x + ax): Kit's own way of standing somewhere

    def __enter__(self):
        global _TURN
        _TURN = self.t

    def __exit__(self, *a):
        global _TURN
        _TURN = None


def turn(x, y):
    """where a point of the drawing stands"""
    return (x, y) if _TURN is None else (_TURN[0] + y, _TURN[1] - x)


def tbox(name, center, size, *a, **k):
    """make_box in the turned frame (a name of its own: the audits put their recorder in make_box's place)"""
    if _TURN is not None:
        center, size = turn(center[0], center[1]) + (center[2],), (size[1], size[0], size[2])
    return make_box(name, center, size, *a, **k)


def tcyl(name, center, radius, height, *a, axis='Z', **k):
    if _TURN is not None:
        center, axis = turn(center[0], center[1]) + (center[2],), {'X': 'Y', 'Y': 'X'}.get(axis, axis)
    return make_cyl(name, center, radius, height, *a, axis=axis, **k)


def make_box(name, center, size, base_color, open_faces=None, chamfer=None):
    """DETAIL DRAFT 3 (2026-09-06): delegates to the shared
    _props.geometry.make_box so this set gets the auto-chamfer policy
    (prop-sized boxes get cut edges; walls, floors, plates stay as
    they were). The vendored flat-color box remains as the fallback
    when _props is not importable."""
    try:
        import sys as _sys, os as _os
        _bt = _os.path.dirname(_os.path.abspath(__file__))
        for _c in (_bt, _os.path.dirname(_bt)):
            if _os.path.isdir(_os.path.join(_c, "_props")) and _c not in _sys.path:
                _sys.path.insert(0, _c)
        from _props.geometry import make_box as _shared
    except Exception:
        return _make_box_vendored(name, center, size, base_color, open_faces)
    return _shared(name, center, size, base_color, open_faces, chamfer)


def make_cyl(name, center, radius, height, base_color, segments=8, axis='Z'):
    cx, cy, cz = center
    h2 = height / 2.0
    verts = []
    for ring in (0, 1):
        z_off = -h2 if ring == 0 else h2
        for i in range(segments):
            ang = 2.0 * math.pi * i / segments
            a = math.cos(ang) * radius
            b = math.sin(ang) * radius
            if axis == 'Z':
                verts.append((cx + a, cy + b, cz + z_off))
            elif axis == 'Y':
                verts.append((cx + a, cy + z_off, cz + b))
            else:
                verts.append((cx + z_off, cy + a, cz + b))
    faces = []
    for i in range(segments):
        ni = (i + 1) % segments
        faces.append([i, ni, ni + segments, i + segments])
    faces.append(list(reversed(range(segments))))
    faces.append(list(range(segments, segments * 2)))
    return _finalize_mesh(name, verts, faces, base_color)


# ════════════════════════════════════════════════════════════════
# DRAFT 8 (2026-12-24): THE PLACE CLOSED ROUND THE CAMERA
# ════════════════════════════════════════════════════════════════
def _geometry_source():
    """the shape makers of _props/geometry.py read straight from its file: the audits
    put a recorder in that module's place, and a Kit needs the real corners"""
    import importlib.util
    spec = importlib.util.spec_from_file_location("_gas_go_geometry", os.path.join(os.path.dirname(_SCRIPT_DIR), "_props", "geometry.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


_G = _geometry_source()


def shade(c, k):
    return tuple(max(0.0, min(1.0, v * k)) for v in c[:3]) + (c[3] if len(c) > 3 else 1.0,)


NAVY   = COL_WALL_NEXCORP
NAVY_D = (0.10, 0.20, 0.38, 1.0)
WHITE  = (0.92, 0.93, 0.93, 1.0)
ALU    = (0.70, 0.72, 0.74, 1.0)
DARK   = (0.16, 0.16, 0.18, 1.0)
BLACK  = (0.10, 0.10, 0.11, 1.0)
CONC   = (0.68, 0.67, 0.64, 1.0)
CONC_D = (0.58, 0.57, 0.55, 1.0)
ASPH   = (0.25, 0.25, 0.27, 1.0)
PAINT  = (0.90, 0.89, 0.82, 1.0)
YELLOW = (0.88, 0.70, 0.20, 1.0)
GRASS  = (0.42, 0.52, 0.28, 1.0)
CARD   = (0.66, 0.52, 0.36, 1.0)
WOODC  = (0.62, 0.50, 0.38, 1.0)
CLEAR  = (0.74, 0.84, 0.88, 0.14)      # the glass of the doors, the partitions and the cases


class Kit:
    """many shaped things as ONE mesh, each with its own colour (after stage_kit_b.Batch):
    boxes, cut boxes, turned and swept shapes, and a place to stand, at(x, y, yaw)"""

    def __init__(self, name):
        self.name, self.v, self.f, self.c, self.T, self.parts = name, [], [], [], _TURN, []

    def done(self):
        if not self.v:
            return None
        if "locale_geometry_audit" in sys.modules:              # the audits measure each piece, not one box round them all
            for k, (i, n) in enumerate(self.parts):
                o = _finalize_mesh(f"{self.name}_{k}", self.v[i:i + n], [], (0.5, 0.5, 0.5, 1.0))
            return o
        o = _finalize_mesh(self.name, self.v, self.f, (0.5, 0.5, 0.5, 1.0))
        try:
            layer = o.data.vertex_colors["Col"]
            for p, c in zip(o.data.polygons, self.c):
                for li in p.loop_indices:
                    layer.data[li].color = c
        except Exception as e:      # the audits' stand-in for bpy has no colours
            if "locale_geometry_audit" not in sys.modules:
                raise e
        return o

    def at(self, x=None, y=0.0, yaw=0.0, z=0.0):
        self.T = _TURN if x is None else (x, y, z, math.cos(yaw), math.sin(yaw))
        return self

    def raw(self, verts, faces, col):
        n = len(self.v)
        if self.T:
            tx, ty, tz, c, s = self.T
            verts = [(tx + x * c - y * s, ty + x * s + y * c, tz + z) for x, y, z in verts]
        self.parts.append((n, len(verts)))
        self.v += [tuple(p) for p in verts]
        self.f += [[n + i for i in f] for f in faces]
        self.c += [col] * len(faces)

    def b(self, x0, x1, y0, y1, z0, z1, col):
        x0, x1 = min(x0, x1), max(x0, x1)
        y0, y1 = min(y0, y1), max(y0, y1)
        if z1 - z0 <= 0.0075 and z0 < 0.2 and min(x1 - x0, y1 - y0) > 0.008:      # paint, grout, a joint: only its top can be seen
            return self.raw([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [[0, 1, 2, 3]], col)
        self.raw([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
                 [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], col)

    def cb(self, x0, x1, y0, y1, z0, z1, col, ch=0.015):
        """a box with its edges cut (a small thing or a hair of a cut stays a plain box: it cannot be seen)"""
        dims = sorted((abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)))
        if ch <= 0.0085 or dims[0] < 0.028 or dims[2] < 0.20:
            return self.b(x0, x1, y0, y1, z0, z1, col)
        x0, x1 = min(x0, x1), max(x0, x1)
        y0, y1 = min(y0, y1), max(y0, y1)
        C = ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0)
        h = ((x1 - x0) / 2.0, (y1 - y0) / 2.0, (z1 - z0) / 2.0)
        c = min(ch, h[0] * 0.45, h[1] * 0.45, h[2] * 0.45)
        V, ix = [], {}
        for i in (-1, 1):
            for j in (-1, 1):
                for k in (-1, 1):
                    for t, p in (("x", (i * h[0], j * (h[1] - c), k * (h[2] - c))), ("y", (i * (h[0] - c), j * h[1], k * (h[2] - c))),
                                 ("z", (i * (h[0] - c), j * (h[1] - c), k * h[2]))):
                        ix[(i, j, k, t)] = len(V)
                        V.append((C[0] + p[0], C[1] + p[1], C[2] + p[2]))
        q = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        F = [[ix[(i, a, b, "x")] for a, b in q] for i in (-1, 1)] + [[ix[(a, j, b, "y")] for a, b in q] for j in (-1, 1)] \
            + [[ix[(a, b, k, "z")] for a, b in q] for k in (-1, 1)]
        for i in (-1, 1):
            for j in (-1, 1):
                F.append([ix[(i, j, -1, "x")], ix[(i, j, 1, "x")], ix[(i, j, 1, "y")], ix[(i, j, -1, "y")]])
                F.append([ix[(i, -1, j, "x")], ix[(i, 1, j, "x")], ix[(i, 1, j, "z")], ix[(i, -1, j, "z")]])
                F.append([ix[(-1, i, j, "y")], ix[(1, i, j, "y")], ix[(1, i, j, "z")], ix[(-1, i, j, "z")]])
                for k in (-1, 1):
                    F.append([ix[(i, j, k, "x")], ix[(i, j, k, "y")], ix[(i, j, k, "z")]])
        self.raw(V, _G._fix_winding(V, F, C), col)

    def cyl(self, x, y, z, r, h, col, n=10, axis="Z", r1=None):
        """a cylinder (or a frustum) centred on x, y, z"""
        r1 = r if r1 is None else r1
        P = lambda a, b, w: (x + a, y + b, z + w) if axis == "Z" else ((x + a, y + w, z + b) if axis == "Y" else (x + w, y + a, z + b))
        V = [P(math.cos(math.tau * i / n) * q, math.sin(math.tau * i / n) * q, w) for q, w in ((r, -h / 2.0), (r1, h / 2.0)) for i in range(n)]
        F = [list(range(n)), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
        self.raw(V, _G._fix_winding(V, F, (x, y, z)), col)

    def lathe(self, x, y, z, prof, col, n=12):
        V, F = _G._gen_lathe((x, y, z), prof, n)
        p = [(float(r), float(q)) for r, q in prof]
        if p[-1][0] > 1e-6: p.append((0.0, p[-1][1]))
        if p[0][0] > 1e-6: p.append((0.0, p[0][1]))
        a = sum(r0 * z1 - r1 * z0 for (r0, z0), (r1, z1) in zip(p, p[1:] + p[:1]))
        self.raw(V, F if a > 0 else [f[::-1] for f in F], col)

    def tube(self, path, r, col, n=6):
        V, F = _G._gen_tube([tuple(map(float, p)) for p in path], r, n)
        self.raw(V, F, col)

    def prism(self, x, y, z, poly, length, col, axis="X"):
        V, F = _G._gen_prism((x, y, z), poly, length, axis)
        m = float(len(V))
        self.raw(V, _G._fix_winding(V, F, tuple(sum(v[i] for v in V) / m for i in range(3))), col)

    def rb(self, c, size, col, yaw=0.0, pitch=0.0, roll=0.0):
        hx, hy, hz = size[0] / 2.0, size[1] / 2.0, size[2] / 2.0
        V = [(c[0] + i * hx, c[1] + j * hy, c[2] + k * hz) for k in (-1, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        F = [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
        self.raw(_G._rot3(V, c, yaw, pitch, roll), F, col)

    def blob(self, x, y, z, r, col, squash=0.8, noise=0.16, seed=0, rings=5, seg=8):
        V, F = _G._uv_sphere((x, y, z), r, rings, seg, squash, noise, seed)
        self.raw(V, _G._fix_winding(V, F, (x, y, z)), col)

    def gable(self, x0, x1, y0, y1, z0, z1, col, ridge="X"):
        """a pitched roof: solid, its ridge along X or Y"""
        if ridge == "X":
            m = (y0 + y1) / 2.0
            V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, m, z1), (x1, m, z1)]
            F = [[3, 2, 1, 0], [0, 1, 5, 4], [2, 3, 4, 5], [1, 2, 5], [3, 0, 4]]
        else:
            m = (x0 + x1) / 2.0
            V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (m, y0, z1), (m, y1, z1)]
            F = [[3, 2, 1, 0], [0, 1, 4], [1, 2, 5, 4], [2, 3, 5], [3, 0, 4, 5]]
        self.raw(V, F, col)

    def hip(self, x0, x1, y0, y1, z0, z1, col, inset):
        V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
        m = (y0 + y1) / 2.0
        V += [(x0 + inset, m, z1), (x1 - inset, m, z1)]
        self.raw(V, [[3, 2, 1, 0], [0, 1, 5, 4], [2, 3, 4, 5], [1, 2, 5], [3, 0, 4]], col)

    def bollard(self, x, y, z, r, h, col, n=9):
        """a steel post with a round head"""
        self.lathe(x, y, z, [(0.0, 0.0), (r, 0.0), (r, h - r * 0.6), (r * 0.62, h - r * 0.12), (0.0, h)], col, n=n)

    def flat(self, pts, z0, z1, col):
        """a flat plate with any plan (counter-clockwise): an arrow, a stain, a stripe"""
        n = len(pts)
        a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))
        pts = pts if a > 0 else pts[::-1]
        if z1 - z0 <= 0.0075 and z0 < 0.2:
            return self.raw([(x, y, z1) for x, y in pts], [list(range(n))], col)
        V = [(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts]
        self.raw(V, [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], col)

    def stain(self, x, y, r, col, z=0.0, seed=0, n=13, sx=1.0, sy=1.0):
        """a stain with an uneven edge, lying on z"""
        w = [_G._h01g(i, seed, 5) for i in range(n)]
        q = [r * (0.60 + 0.5 * (w[i - 1] + 2.0 * w[i] + w[(i + 1) % n]) / 4.0) for i in range(n)]
        self.flat([(x + math.cos(math.tau * i / n) * q[i] * sx, y + math.sin(math.tau * i / n) * q[i] * sy) for i in range(n)], z, z + 0.003, col)

    def tree(self, x, y, h, r, seed=0, col=(0.30, 0.42, 0.22, 1.0), z=0.0, lobes=5, bark=(0.36, 0.29, 0.22, 1.0)):
        H = lambda a: _G._h01g(a, seed, 11)
        t = 0.02 * h + 0.07
        self.cyl(x, y, z + h * 0.25 - 0.1, t * 1.25, h * 0.5 + 0.2, bark, n=7, r1=t * 0.7)
        for k in range(2):
            a = 2.2 * k + 5.0 * H(40 + k)
            self.tube([(x, y, z + h * 0.42), (x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.5, z + h * 0.62)], t * 0.45, bark, 4)
        for i in range(lobes):
            a = i * 2.399 + H(i) * 0.8
            q = 0.0 if i == 0 else r * (0.42 + 0.16 * H(i + 9))
            self.blob(x + math.cos(a) * q, y + math.sin(a) * q, z + h * (0.72 if i == 0 else 0.56 + 0.05 * (i % 4)), r * (0.70 if i == 0 else 0.46 + 0.14 * H(i + 20)),
                      shade(col, 0.86 + 0.30 * H(i + 30)), squash=0.80, noise=0.18, seed=seed * 7 + i, rings=5 if i == 0 else 4, seg=8 if i == 0 else 7)

    def myrtle(self, x, y, h, r, seed=0, z=0.0, bloom=(0.80, 0.42, 0.52, 1.0), leaf=(0.34, 0.46, 0.26, 1.0), bark=(0.62, 0.52, 0.42, 1.0)):
        """a crepe myrtle in June: four or five smooth pale stems leaning out of one foot, a vase of leaves, its flowers at the tips"""
        H = lambda a: _G._h01g(a, seed, 17)
        n = 4 + seed % 2
        for i in range(n):
            a = math.tau * (i + 0.5 * H(i)) / n
            c, q = math.cos(a), math.sin(a)
            e = (x + c * r * 0.52, y + q * r * 0.52, z + h * 0.60)
            self.tube([(x + c * 0.07, y + q * 0.07, z - 0.05), (x + c * r * 0.20, y + q * r * 0.20, z + h * 0.30), e], 0.050, bark, 6)
            self.blob(e[0], e[1], z + h * (0.66 + 0.05 * H(i + 3)), r * 0.62, shade(leaf, 0.86 + 0.28 * H(i + 5)), squash=0.85, noise=0.20, seed=seed * 5 + i, rings=6, seg=9)
            for j in range(3):
                b = a + (j - 1) * 0.62
                self.blob(x + math.cos(b) * r * (0.60 + 0.16 * j % 0.3), y + math.sin(b) * r * (0.60 + 0.16 * j % 0.3), z + h * (0.80 + 0.045 * j), r * (0.27 + 0.07 * H(i * 3 + j)),
                          shade(bloom, 0.90 + 0.20 * H(i * 3 + j + 9)), squash=0.95, noise=0.24, seed=seed * 9 + i * 3 + j, rings=5, seg=8)
        self.blob(x, y, z + h * 0.80, r * 0.60, shade(leaf, 1.04), squash=0.9, noise=0.18, seed=seed + 77, rings=6, seg=9)
        self.blob(x + 0.12, y, z + h * 0.92, r * 0.36, bloom, squash=0.95, noise=0.24, seed=seed + 78, rings=5, seg=8)


# ════════════════════════════════════════════════════════════════
# SHELL
# ════════════════════════════════════════════════════════════════
WIN_Z0, WIN_Z1, WIN_W = 0.55, 2.45, 2.70       # the two picture windows (draft 8: 2.2 x 1.4 before)


def sharp(build):
    """walls are laid in pieces round their openings: with the kit's cut corners every joint
    between two pieces showed as a groove. No cut corners while `build` runs"""
    def run(*a, **k):
        import _props.geometry as g
        was = getattr(g, "AUTO_CHAMFER", True)
        g.AUTO_CHAMFER = False
        try:
            return build(*a, **k)
        finally:
            g.AUTO_CHAMFER = was
    run.__name__, run.__doc__ = build.__name__, build.__doc__
    return run


@sharp
def build_shell():
    make_box("Floor", (0.0, 4.5, -0.05), (12.2, 9.2, 0.10), COL_FLOOR_TILE)
    # 60 cm tiles (draft 8; it was one bare metre grid): the grout, a navy-grey
    # tile at every third crossing, tiles a shade off
    K = Kit("Floor_Grout")
    for i in range(-9, 10):
        for j in range(0, 15):
            x0, y0 = i * 0.6 - 0.3, 0.1 + j * 0.6
            x1, y1 = min(x0 + 0.6, 5.9), min(y0 + 0.6, 8.9)
            h = _G._h01g(i + 40, j, 3)
            if i % 3 == 0 and j % 3 == 1:
                K.b(x0, x1, y0, y1, 0.0, 0.002, (0.46, 0.50, 0.57, 1.0))
            elif h < 0.30:
                K.b(x0, x1, y0, y1, 0.0, 0.002, shade(COL_FLOOR_TILE, 0.965 if h < 0.15 else 1.03))
    for i in range(-10, 11):
        K.b(i * 0.6 - 0.306 + 0.0, i * 0.6 - 0.294, 0.1, 8.9, 0.0, 0.0056, COL_FLOOR_GROUT)
    for j in range(1, 15):
        K.b(-5.9, 5.9, 0.1 + j * 0.6 - 0.006, 0.1 + j * 0.6 + 0.006, 0.0, 0.0056, COL_FLOOR_GROUT)
    K.done()
    # Walls
    for sgn, xpos in [(-1, -6.0), (+1, +6.0)]:
        make_box(f"Wall_X{sgn:+d}", (xpos, 4.5, CEIL_Z/2.0),
                 (0.20, 9.2, CEIL_Z), COL_WALL_WHITE)
    from _props.structure import make_wall_with_openings
    # the north wall, cut for the stockroom door (ch 9: "the back-stockroom bulb")
    make_wall_with_openings("Wall_N", (0.0, 9.0, 0), length=12.2, height=CEIL_Z, axis='X',
                            palette={"wall": COL_WALL_WHITE, "baseboard": COL_METAL_BLACK},
                            baseboard_face_sign=-1, openings=[(STOCK_X, 1.06, 1.0, 2.12)])
    # South wall — door at center, brand-blue panel
    # (2026-10-06: the two picture windows were glass panes on SOLID
    # walls — the store could not see its own pumps. Cut.)
    zc, zh = (WIN_Z0 + WIN_Z1) / 2.0, WIN_Z1 - WIN_Z0
    make_wall_with_openings("Wall_S_W", (-3.80, 0.0, 0), length=4.40, height=CEIL_Z, axis='X',
                            palette={"wall": COL_WALL_NEXCORP, "baseboard": COL_METAL_BLACK},
                            baseboard_face_sign=+1, openings=[(-4.20, zc, WIN_W, zh)])
    make_wall_with_openings("Wall_S_E", (+3.80, 0.0, 0), length=4.40, height=CEIL_Z, axis='X',
                            palette={"wall": COL_WALL_NEXCORP, "baseboard": COL_METAL_BLACK},
                            baseboard_face_sign=+1, openings=[(+4.20, zc, WIN_W, zh)])
    make_box("Wall_S_AboveDoor", (0.0, 0.0, (2.40 + CEIL_Z) / 2.0),      # down to the door's head (draft 8: a slot stood open over it)
             (3.20, 0.20, CEIL_Z - 2.40), COL_WALL_NEXCORP)
    # Brand sign — NEXCORP letters on white panel on the south wall's ROOM
    # face (the view looks at it from inside). (2026-11-09) At y -0.02 /
    # -0.04 the panel and letters stood inside the 20 cm wall, like the
    # Kwik Stop's — never seen from either side.
    make_box("Brand_BG", (0.0, 0.10 + 0.02, 2.66), (3.00, 0.04, 0.36),
             (0.96, 0.96, 0.96, 1.0))
    make_box("Brand_Letters", (0.0, 0.10 + 0.0425, 2.66), (2.40, 0.005, 0.20),
             COL_WALL_NEXCORP)
    build_front_door()
    # South-side picture windows showing the canopy + pumps
    S = Kit("Window_S_Sills")
    for sgn, cx in [(-1, -4.20), (+1, +4.20)]:
        make_box(f"Window_S_{sgn:+d}", (cx, 0.0, zc),
                 (WIN_W, 0.012, zh), CLEAR)
        for k, (dx, w) in enumerate(((-WIN_W / 2 + 0.04, 0.08), (WIN_W / 2 - 0.04, 0.08), (0.0, 0.05))):
            make_box(f"Window_S_{sgn:+d}_Mullion_{k}", (cx + dx, 0.0, zc), (w, 0.10, zh), COL_METAL_STEEL)
        for k, z in enumerate((WIN_Z0 + 0.04, WIN_Z1 - 0.04)):
            make_box(f"Window_S_{sgn:+d}_Rail_{k}", (cx, 0.0, z), (WIN_W, 0.10, 0.08), COL_METAL_STEEL)
        # the ledge inside, the sill outside, the rolled shade at the head
        S.cb(cx - WIN_W / 2 - 0.05, cx + WIN_W / 2 + 0.05, 0.05, 0.27, WIN_Z0 - 0.04, WIN_Z0, (0.80, 0.80, 0.78, 1.0), 0.01)
        S.cb(cx - WIN_W / 2 - 0.05, cx + WIN_W / 2 + 0.05, -0.18, -0.05, WIN_Z0 - 0.05, WIN_Z0, CONC, 0.01)
        S.cyl(cx, 0.17, WIN_Z1 + 0.04, 0.055, WIN_W + 0.06, (0.86, 0.87, 0.86, 1.0), n=10, axis="X")
        for e in (-1, 1):
            S.cb(cx + e * (WIN_W / 2 + 0.05) - 0.02, cx + e * (WIN_W / 2 + 0.05) + 0.02, 0.10, 0.23, WIN_Z1 - 0.03, WIN_Z1 + 0.11, ALU, 0.008)
        # the window decals: hours, the rewards card, a hiring sign
        make_box(f"Window_S_{sgn:+d}_Decal", (cx - 0.55 * sgn, 0.012, 1.20), (0.40, 0.012, 0.28),
                 (0.96, 0.96, 0.94, 1.0) if sgn < 0 else (0.94, 0.80, 0.20, 1.0))
    S.done()
    # Ceiling
    make_box("Ceiling", (0.0, 4.5, CEIL_Z + 0.05),
             (12.2, 9.2, 0.10), COL_CEILING_TILE)
    # Fluorescent fixtures (less than Kwik Stop — fewer aisles).
    # Back row at 5.3, not 6.0 — at 6.0 the east tube crossed the
    # office's glass partition corner.
    T = Kit("Ceiling_Grid")
    fit = [(f"Tube_{j}_{i}", i * 2.4, y, 1.8, 0.40) for j, y in enumerate((2.5, 5.3)) for i in range(-1, 2)] \
        + [("Tube_0_2", 4.75, 2.5, 0.40, 1.8), ("Tube_2_-1", -4.95, 7.1, 0.40, 1.8), ("Tube_2_0", -0.6, 7.7, 1.8, 0.40), ("Tube_2_1", 4.5, 7.5, 1.2, 0.40)]
    for nm, xp, yp, w, d in fit:
        make_box(nm, (xp, yp, CEIL_Z - 0.03),   # against the ceiling (2026-09-22: 5 cm short)
                 (w, d, 0.06), (0.96, 0.96, 0.92, 1.0))
        for a, b, c, e in ((xp - w / 2 - 0.05, xp + w / 2 + 0.05, yp - d / 2 - 0.05, yp - d / 2), (xp - w / 2 - 0.05, xp + w / 2 + 0.05, yp + d / 2, yp + d / 2 + 0.05),
                           (xp - w / 2 - 0.05, xp - w / 2, yp - d / 2, yp + d / 2), (xp + w / 2, xp + w / 2 + 0.05, yp - d / 2, yp + d / 2)):
            T.b(a, b, c, e, CEIL_Z - 0.085, CEIL_Z, (0.74, 0.76, 0.76, 1.0))
        if w > d:
            T.b(xp - 0.012, xp + 0.012, yp - d / 2, yp + d / 2, CEIL_Z - 0.072, CEIL_Z - 0.058, (0.78, 0.78, 0.76, 1.0))
        else:
            T.b(xp - w / 2, xp + w / 2, yp - 0.012, yp + 0.012, CEIL_Z - 0.072, CEIL_Z - 0.058, (0.78, 0.78, 0.76, 1.0))
    bar = (0.78, 0.80, 0.79, 1.0)
    for i in range(-4, 5):
        T.b(i * 1.2 - 0.6 - 0.0125, i * 1.2 - 0.6 + 0.0125, 0.1, 8.9, CEIL_Z - 0.012, CEIL_Z, bar)
    T.b(5.4 - 0.0125, 5.4 + 0.0125, 0.1, 8.9, CEIL_Z - 0.012, CEIL_Z, bar)
    for j in range(1, 15):
        T.b(-5.9, 5.9, 0.1 + j * 0.6 - 0.0125, 0.1 + j * 0.6 + 0.0125, CEIL_Z - 0.012, CEIL_Z, bar)
    # two air grilles, a return, sprinkler heads, speakers, three camera domes, a tile with an old leak
    for vx, vy in ((-1.2, 3.75), (3.6, 3.75), (-1.2, 6.75)):
        for q, c in ((0.30, 0.90), (0.22, 0.72), (0.14, 0.90), (0.06, 0.66)):
            T.b(vx - q, vx + q, vy - q, vy + q, CEIL_Z - 0.030 - (0.30 - q) * 0.06, CEIL_Z, shade((0.92, 0.93, 0.92, 1.0), c))
    for sx, sy in ((-3.6, 3.15), (1.2, 3.15), (1.2, 6.15), (-2.9, 7.4)):
        T.cyl(sx, sy, CEIL_Z - 0.012, 0.05, 0.024, (0.86, 0.86, 0.84, 1.0), n=10)
        T.cyl(sx, sy, CEIL_Z - 0.045, 0.018, 0.06, (0.66, 0.62, 0.52, 1.0), n=8)
    for sx, sy in ((0.0, 4.65), (-3.0, 1.35)):
        T.cyl(sx, sy, CEIL_Z - 0.012, 0.13, 0.024, (0.84, 0.85, 0.84, 1.0), n=14)
        T.cyl(sx, sy, CEIL_Z - 0.028, 0.10, 0.012, (0.58, 0.60, 0.60, 1.0), n=14)
    for sx, sy in ((0.6, 0.95), (3.0, 3.2), (-3.0, 5.6)):
        T.cyl(sx, sy, CEIL_Z - 0.02, 0.09, 0.04, (0.90, 0.90, 0.88, 1.0), n=12)
        T.blob(sx, sy, CEIL_Z - 0.05, 0.072, (0.14, 0.14, 0.16, 1.0), squash=0.9, noise=0.0, rings=6, seg=12)
    T.stain(0.75, 5.75, 0.24, (0.80, 0.76, 0.66, 1.0), z=CEIL_Z - 0.004, seed=3)
    T.stain(-3.9, 4.0, 0.20, (0.81, 0.78, 0.68, 1.0), z=CEIL_Z - 0.004, seed=8)
    T.done()
    build_wall_trim()


STOCK_X = -2.05                 # the stockroom door's middle on the north wall


def build_front_door():
    """The storefront door (draft 8: it was one 2.8 m slab of thick tinted glass with a slot
    open over it and one down each side). Two leaves with their rails and push bars between
    two sidelights, a transom, closers, a threshold — one clear sheet behind the metal."""
    make_box("Door_Frame_T", (0.0, 0.0, 2.10), (3.00, 0.12, 0.08), COL_METAL_STEEL)
    make_box("Door_Frame_B", (0.0, 0.0, 0.008), (3.20, 0.16, 0.024), COL_METAL_STEEL)      # a threshold to step over, not a curb
    make_box("Door_Glass", (0.0, 0.0, 1.20), (3.12, 0.012, 2.36), CLEAR)
    K = Kit("Door_Frame_Leaves")
    st = COL_METAL_STEEL
    for x in (-1.55, 1.55):
        K.b(x - 0.05, x + 0.05, -0.078, 0.078, 0.0, 2.40, st)
    K.b(-1.5, 1.5, -0.07, 0.07, 2.34, 2.40, st)
    for x in (-1.02, 1.02):
        K.b(x - 0.035, x + 0.035, -0.066, 0.066, 0.0, 2.34, st)
    K.b(-0.03, 0.03, -0.05, 0.05, 2.14, 2.34, st)
    for s in (-1, 1):
        K.b(s * 1.055, s * 1.50, -0.05, 0.05, 0.02, 0.22, st)                             # the sidelight's foot
        a, b = (0.012, 0.98)                                                               # the leaf, from the middle out
        for u0, u1, z0, z1 in ((a, a + 0.075, 0.03, 2.05), (b - 0.075, b, 0.03, 2.05), (a + 0.075, b - 0.075, 0.03, 0.26), (a + 0.075, b - 0.075, 1.95, 2.05)):
            K.cb(s * u0, s * u1, -0.028, 0.028, z0, z1, shade(st, 1.06), 0.006)
        K.tube([(s * 0.10, 0.03, 1.02), (s * 0.10, 0.085, 1.02), (s * 0.90, 0.085, 1.02), (s * 0.90, 0.03, 1.02)], 0.018, (0.52, 0.54, 0.56, 1.0), 8)
        K.tube([(s * 0.075, -0.03, 0.86), (s * 0.075, -0.10, 0.90), (s * 0.075, -0.10, 1.32), (s * 0.075, -0.03, 1.36)], 0.018, (0.52, 0.54, 0.56, 1.0), 8)
        K.cb(s * 0.60, s * 0.92, 0.03, 0.10, 1.955, 2.045, (0.46, 0.48, 0.50, 1.0), 0.012)
        K.tube([(s * 0.62, 0.07, 2.03), (s * 0.40, 0.12, 2.07), (s * 0.30, 0.055, 2.09)], 0.015, (0.46, 0.48, 0.50, 1.0), 6)
        K.b(s * 0.20, s * 0.42, 0.028, 0.034, 1.60, 1.66, (0.92, 0.92, 0.90, 1.0))
    # the mat inside, ribbed
    K.cb(-1.30, 1.30, 0.42, 1.72, 0.0, 0.014, (0.20, 0.21, 0.24, 1.0), 0.006)
    for i in range(12):
        K.b(-1.22, 1.22, 0.50 + i * 0.10, 0.54 + i * 0.10, 0.014, 0.018, (0.28, 0.30, 0.34, 1.0))
    K.done()


def build_wall_trim():
    """What stands on the white walls (draft 8: three of them were bare): a wipe-clean panel to
    elbow height with its battens and a navy rail, a navy soffit under the ceiling, switches,
    outlets, conduit, notices without words, a clock."""
    K = Kit("Wall_Trim")
    pan, bat = (0.80, 0.82, 0.83, 1.0), (0.70, 0.72, 0.74, 1.0)
    W = lambda y0, y1, z0, z1, d, c: K.b(-5.9, -5.9 + d, y0, y1, z0, z1, c)
    E = lambda y0, y1, z0, z1, d, c: K.b(5.9 - d, 5.9, y0, y1, z0, z1, c)
    N = lambda x0, x1, z0, z1, d, c: K.b(x0, x1, 8.9 - d, 8.9, z0, z1, c)
    runs = [(W, 0.10, 0.86), (W, 1.94, 8.9), (E, 0.10, 8.9), (N, -5.9, STOCK_X - 0.60), (N, STOCK_X + 0.60, 5.9)]
    for F, a, b in runs:
        F(a, b, 0.0, 0.15, 0.030, COL_METAL_BLACK)
        F(a, b, 0.15, 1.10, 0.018, pan)
        F(a, b, 1.10, 1.20, 0.030, NAVY)
        n = int((b - a) / 1.2)
        for i in range(1, n + 1):
            F(a + i * 1.2 - 0.02, a + i * 1.2 + 0.02, 0.15, 1.10, 0.026, bat)
    for F, a, b in ((W, 0.10, 8.9), (E, 0.10, 8.9), (N, -5.9, 5.9)):
        F(a, b, CEIL_Z - 0.34, CEIL_Z, 0.12, NAVY)
        F(a, b, CEIL_Z - 0.39, CEIL_Z - 0.34, 0.14, (0.90, 0.91, 0.91, 1.0))
    # the east wall: outlets, a conduit to the soffit, the clock, the breaker cover, a phone, notices
    for y in (4.52, 5.62):
        E(y - 0.04, y + 0.04, 0.38, 0.50, 0.030, WHITE)
        E(y - 0.018, y + 0.018, 0.40, 0.48, 0.034, (0.62, 0.62, 0.60, 1.0))
    K.tube([(5.875, 4.52, 0.50), (5.875, 4.52, CEIL_Z - 0.39)], 0.014, (0.74, 0.75, 0.76, 1.0), 6)
    K.cyl(5.87, 5.12, 2.42, 0.17, 0.06, DARK, n=20, axis="X")
    K.cyl(5.835, 5.12, 2.42, 0.150, 0.012, (0.94, 0.94, 0.91, 1.0), n=20, axis="X")
    K.rb((5.824, 5.12, 2.47), (0.010, 0.020, 0.10), BLACK, roll=0.0)
    K.rb((5.824, 5.09, 2.40), (0.010, 0.020, 0.075), BLACK, roll=0.9)
    K.b(5.86, 5.90, 5.36, 5.84, 1.35, 1.98, (0.62, 0.64, 0.66, 1.0))
    K.b(5.850, 5.862, 5.39, 5.81, 1.38, 1.95, (0.70, 0.72, 0.73, 1.0))
    K.cb(5.79, 5.90, 4.62, 4.78, 1.38, 1.66, (0.84, 0.83, 0.78, 1.0), 0.015)
    K.cb(5.755, 5.80, 4.635, 4.685, 1.40, 1.64, (0.74, 0.73, 0.68, 1.0), 0.015)
    K.tube([(5.79, 4.66, 1.40), (5.82, 4.68, 1.18), (5.83, 4.74, 1.24), (5.85, 4.74, 1.38)], 0.013, (0.72, 0.71, 0.66, 1.0), 6)
    for i, (y, z, w, h, c) in enumerate(((5.10, 1.80, 0.30, 0.40, WHITE), (5.02, 1.42, 0.22, 0.28, (0.96, 0.90, 0.62, 1.0)), (6.42, 1.72, 0.28, 0.36, (0.82, 0.88, 0.94, 1.0)))):
        E(y - w / 2, y + w / 2, z - h / 2, z + h / 2, 0.016, c)
        for q in range(3):
            E(y - w * 0.36, y + w * (0.34 - 0.12 * q), z + h * (0.26 - 0.22 * q), z + h * (0.32 - 0.22 * q), 0.019, (0.60, 0.64, 0.70, 1.0))
    # the west wall by the door: extinguisher, switches
    K.cyl(-5.80, 0.42, 1.10, 0.075, 0.42, (0.74, 0.13, 0.10, 1.0), n=12)
    K.cyl(-5.80, 0.42, 1.35, 0.03, 0.09, DARK, n=8)
    K.tube([(-5.80, 0.42, 1.38), (-5.74, 0.34, 1.32), (-5.74, 0.33, 1.05)], 0.014, BLACK, 6)
    K.b(-5.9, -5.87, 0.34, 0.50, 1.02, 1.26, (0.62, 0.62, 0.62, 1.0))
    W(0.64, 0.80, 1.22, 1.36, 0.024, WHITE)
    for k in range(2):
        W(0.665 + k * 0.07, 0.695 + k * 0.07, 1.26, 1.32, 0.034, (0.84, 0.84, 0.82, 1.0))
    # the north wall, right of the cigarettes: a cork board with papers, the time clock under it
    N(2.42, 2.90, 1.46, 2.14, 0.022, (0.66, 0.50, 0.34, 1.0))
    for i, (x, z, w, h, c) in enumerate(((2.53, 1.98, 0.14, 0.18, WHITE), (2.74, 1.94, 0.20, 0.26, (0.90, 0.92, 0.96, 1.0)), (2.54, 1.68, 0.16, 0.22, (0.95, 0.90, 0.70, 1.0)), (2.77, 1.62, 0.15, 0.18, WHITE))):
        N(x - w / 2, x + w / 2, z - h / 2, z + h / 2, 0.030, c)
        N(x - 0.012, x + 0.012, z + h / 2 - 0.03, z + h / 2 - 0.006, 0.040, (0.72, 0.18, 0.14, 1.0))
    K.cb(2.54, 2.78, 8.80, 8.90, 1.22, 1.42, (0.30, 0.33, 0.38, 1.0), 0.012)
    K.b(2.58, 2.70, 8.792, 8.802, 1.32, 1.39, (0.46, 0.60, 0.52, 1.0))
    # the restroom door's place on the west wall
    K.done()
    build_restroom_door()


def build_restroom_door():
    """The restroom (draft 8: a brown board on the wall): a grey steel door in its frame."""
    make_box("Restroom_Door", (-5.88, 1.4, 1.05), (0.04, 0.90, 2.10), (0.52, 0.57, 0.63, 1.0))
    K = Kit("Restroom_Door_Frame")
    fr = (0.36, 0.40, 0.46, 1.0)
    for y in (0.90, 1.90):
        K.cb(-5.90, -5.83, y - 0.05, y + 0.05, 0.0, 2.20, fr, 0.008)
    K.cb(-5.90, -5.83, 0.85, 1.95, 2.10, 2.20, fr, 0.008)
    K.b(-5.86, -5.853, 0.98, 1.82, 0.04, 0.30, (0.74, 0.75, 0.76, 1.0))
    K.b(-5.86, -5.853, 1.02, 1.12, 0.92, 1.20, (0.74, 0.75, 0.76, 1.0))
    K.tube([(-5.86, 1.07, 1.05), (-5.80, 1.07, 1.05), (-5.80, 1.19, 1.05)], 0.015, (0.74, 0.75, 0.76, 1.0), 8)
    K.cb(-5.86, -5.78, 1.36, 1.72, 1.98, 2.07, (0.50, 0.52, 0.54, 1.0), 0.012)
    K.b(-5.86, -5.853, 1.20, 1.60, 1.46, 1.64, NAVY)
    K.cyl(-5.852, 1.34, 1.55, 0.05, 0.010, WHITE, n=12, axis="X")
    K.cyl(-5.852, 1.47, 1.55, 0.05, 0.010, WHITE, n=12, axis="X")
    K.done()
    make_box("Restroom_Sign", (-5.885, 1.4, 2.32), (0.03, 0.36, 0.14), (0.96, 0.96, 0.96, 1.0))


# ════════════════════════════════════════════════════════════════
# COUNTER + REGISTER (Skip's post · along the east wall, by the front window)
# ════════════════════════════════════════════════════════════════
def build_counter():
    with turned(COUNTER_AT):
        _build_counter()
    with turned(BACKBAR_AT):
        # the cigarettes' three named shelves and their case, on the wall behind him
        for sh in range(3):
            tbox(f"CigShelf_{sh}", (0.6, 8.78, 1.40 + sh * 0.42), (3.20, 0.22, 0.02), (0.72, 0.60, 0.46, 1.0))
        build_tobacco_wall()
    build_counter_gate()


TILL_U, PUMP_U = 0.55, -0.95                   # along the counter from its middle, toward the window: the till faces the door, the pump console the aisle's end


def _build_counter():
    cx, cy = COUNTER_AT[0]
    tbox("Counter", (cx, cy, 0.50), (4.0, 0.60, 1.00), COL_COUNTER_LAMINATE)
    tbox("Counter_Top", (cx, cy, 1.04),
             (4.10, 0.70, 0.06), COL_METAL_BLACK)
    # Register
    tbox("Register_Body", (cx + TILL_U, cy + 0.10, 1.23),   # on the top
             (0.36, 0.40, 0.32), (0.20, 0.20, 0.22, 1.0))
    tbox("Register_Display", (cx + TILL_U, cy + 0.32, 1.40),
             (0.30, 0.04, 0.10), (0.10, 0.32, 0.16, 1.0))
    # Fuel-pump controller (NexCorp distinctive — Kwik Stop doesn't have)
    tbox("PumpController", (cx + PUMP_U, cy + 0.10, 1.27),   # on the top (2026-09-23: 3 cm over it)
             (0.80, 0.40, 0.40), (0.32, 0.34, 0.38, 1.0))
    tbox("PumpController_Screen", (cx + PUMP_U, cy + 0.32, 1.39),
             (0.74, 0.04, 0.20), (0.42, 0.62, 0.88, 1.0))
    # 8 pump-station status LEDs (a row, mostly green, one red)
    for i in range(8):
        led_col = (0.96, 0.18, 0.16, 1.0) if i == 3 else (0.32, 0.86, 0.42, 1.0)
        tbox(f"Pump_LED_{i}",
                 (cx + PUMP_U - 0.30 + i * 0.08, cy + 0.3025, 1.17),   # on the controller's face (2026-09-22: 4 cm off it)
                 (0.04, 0.005, 0.04), led_col)
    # Stool — BEHIND the counter (Skip's side). At cy+0.32 the seat
    # was buried 0.14m in the counter body.
    tcyl("Stool_Seat", (cx, cy + 0.62, 0.66),
             0.16, 0.05, COL_LOCKER_GREY, segments=16)
    tcyl("Stool_Post", (cx, cy + 0.62, 0.34),
             0.030, 0.60, COL_METAL_BLACK)
    tcyl("Stool_Base", (cx, cy + 0.62, 0.02),   # on the floor
             0.12, 0.04, COL_METAL_BLACK, segments=12)
    build_counter_fittings()


def build_counter_gate():
    """The way in for Skip and nobody else (draft 9): a low swing door between the counter's north end and the back bar, and the
    cabinet that carries the back bar on to the front wall, with the camera monitors over it."""
    K = Kit("Counter_Gate")
    lam, y = (0.50, 0.48, 0.46, 1.0), 4.36
    K.cb(4.17, 4.23, y - 0.03, y + 0.03, 0.0, 1.00, ALU, 0.008)
    K.cb(4.24, 5.18, y - 0.018, y + 0.018, 0.16, 0.96, lam, 0.008)
    for a in ((4.24, 5.18, 0.16, 0.24), (4.24, 5.18, 0.88, 0.96)):
        K.b(a[0], a[1], y - 0.024, y + 0.024, a[2], a[3], NAVY)
    for z in (0.32, 0.80):
        K.cyl(4.235, y, z, 0.016, 0.10, ALU, n=8)
    K.tube([(5.08, y + 0.02, 0.62), (5.08, y + 0.06, 0.62), (5.08, y + 0.06, 0.78), (5.08, y + 0.02, 0.78)], 0.011, ALU, 6)
    K.done()
    K = Kit("Back_Cabinet")
    y0, y1 = 0.32, 0.945
    K.b(5.33, 5.88, y0, y1, 0.0, 0.10, BLACK); K.b(5.29, 5.88, y0, y1, 0.10, 0.93, (0.46, 0.45, 0.43, 1.0))
    K.cb(5.25, 5.88, y0 - 0.02, y1, 0.93, 0.975, COL_METAL_BLACK, 0.012)
    K.cb(5.272, 5.29, y0 + 0.02, y1 - 0.02, 0.13, 0.90, (0.60, 0.59, 0.56, 1.0), 0.008)
    K.tube([(5.272, y1 - 0.09, 0.58), (5.24, y1 - 0.09, 0.60), (5.24, y1 - 0.09, 0.76), (5.272, y1 - 0.09, 0.78)], 0.011, ALU, 6)
    t = 0.975
    K.cb(5.52, 5.84, 0.40, 0.70, t, t + 0.25, CARD, 0.01); K.b(5.517, 5.521, 0.51, 0.58, t, t + 0.25, shade(CARD, 1.25))
    K.cyl(5.40, 0.42, t + 0.095, 0.036, 0.19, (0.40, 0.66, 0.84, 1.0), n=10, r1=0.028); K.cb(5.34, 5.44, 0.40, 0.44, t + 0.185, t + 0.255, WHITE, 0.01)
    K.cyl(5.42, 0.62, t + 0.13, 0.06, 0.26, (0.95, 0.95, 0.93, 1.0), n=12); K.cyl(5.42, 0.62, t + 0.261, 0.022, 0.006, (0.60, 0.48, 0.34, 1.0), n=8)
    K.cyl(5.62, 0.83, t + 0.015, 0.075, 0.03, (0.84, 0.85, 0.86, 1.0), n=14); K.cyl(5.62, 0.83, t + 0.09, 0.016, 0.13, (0.84, 0.85, 0.86, 1.0), n=8)
    K.cyl(5.61, 0.83, t + 0.24, 0.105, 0.06, (0.80, 0.82, 0.84, 1.0), n=18, axis="X"); K.cyl(5.576, 0.83, t + 0.24, 0.088, 0.012, (0.46, 0.50, 0.54, 1.0), n=18, axis="X"); K.cyl(5.568, 0.83, t + 0.24, 0.026, 0.02, (0.84, 0.85, 0.86, 1.0), n=10, axis="X")
    # the camera monitors: one dark case with four small pictures, on a bracket from the wall
    K.cb(5.80, 5.90, 0.50, 0.64, 1.66, 1.80, DARK, 0.01); K.tube([(5.82, 0.57, 1.73), (5.70, 0.57, 1.73)], 0.022, DARK, 8)
    K.cb(5.66, 5.71, 0.30, 0.84, 1.55, 1.90, DARK, 0.012)
    for i in range(2):
        for j in range(2):
            K.b(5.654, 5.660, 0.33 + i * 0.245, 0.56 + i * 0.245, 1.58 + j * 0.15, 1.72 + j * 0.15, ((0.42, 0.50, 0.54, 1.0), (0.34, 0.42, 0.46, 1.0), (0.50, 0.56, 0.56, 1.0), (0.38, 0.46, 0.44, 1.0))[i * 2 + j])
    K.done()


# ════════════════════════════════════════════════════════════════
# LOCKER ROOM (back-NW · Locker #4 is Skip's, canonical)
# ════════════════════════════════════════════════════════════════
def build_lockers():
    # Lockers along the west wall, back half, Y ∈ [5.5, 8.5].
    # Doors/handles/vents/plates sit at lx + offset (EAST face,
    # toward the room). They were authored at lx - offset — the
    # entire bank presented its back to the room with every front
    # detail buried inside the west wall.
    lx = -5.62
    for i in range(6):
        ly = 5.7 + i * 0.55
        # Body
        make_box(f"Locker_{i+1}_Body", (lx, ly, 1.00),
                 (0.50, 0.545, 1.80), COL_LOCKER_GREY)      # (draft 8) side by side: a slit stood open between each two
        make_box(f"Locker_{i+1}_Kick", (lx, ly, 0.05), (0.46, 0.545, 0.10), COL_METAL_BLACK)   # (2026-09-23: the bank stood 10 cm up on nothing)
        # Door seam
        make_box(f"Locker_{i+1}_Door", (lx + 0.21, ly, 1.00),
                 (0.02, 0.48, 1.74), COL_LOCKER_DOORSEAM)
        # Handle
        make_box(f"Locker_{i+1}_Handle", (lx + 0.23, ly + 0.16, 1.00),
                 (0.02, 0.06, 0.06), COL_METAL_BLACK)
        # Vent grille
        for j in range(3):
            make_box(f"Locker_{i+1}_Vent_{j}",
                     (lx + 0.22 + 0.0331, ly, 1.70 + j * 0.08),
                     (0.012, 0.30, 0.02), COL_METAL_BLACK)
        # Number plate — #4 is Skip's, paint it brass instead of paper
        plate_col = (0.78, 0.62, 0.30, 1.0) if (i + 1) == 4 else COL_PAPER
        make_box(f"Locker_{i+1}_Plate", (lx + 0.22 + 0.0331, ly, 1.85),
                 (0.005, 0.18, 0.06), plate_col)
        # The combination lock on #4 (Skip's: ex-wife's birthday backward)
        if (i + 1) == 4:
            make_cyl(f"Locker_{i+1}_Lock", (lx + 0.24, ly - 0.04, 1.30),
                     0.04, 0.04, COL_METAL_BLACK, segments=10, axis='X')

    # Bench in front of lockers
    make_box("Locker_Bench_Seat", (lx + 0.6, 6.8, 0.40),
             (0.32, 2.50, 0.06), (0.42, 0.30, 0.18, 1.0))
    for sy in (-1, +1):
        make_box(f"Locker_Bench_Leg_{sy}",
                 (lx + 0.6, 6.8 + sy * 1.10, 0.20),
                 (0.32, 0.06, 0.40), (0.42, 0.30, 0.18, 1.0))
    # A spare uniform jacket thrown over the bench (NexCorp blue): folded cloth with a
    # fall on each side (draft 8: it was a blue board standing in the air)
    jx = lx + 0.6
    K = Kit("Spare_Jacket")
    K.cb(jx - 0.185, jx + 0.185, 5.72, 6.12, 0.43, 0.475, COL_WALL_NEXCORP, 0.02)
    K.cb(jx + 0.165, jx + 0.205, 5.74, 6.09, 0.14, 0.46, shade(COL_WALL_NEXCORP, 0.92), 0.015)
    K.cb(jx - 0.205, jx - 0.165, 5.78, 6.06, 0.22, 0.46, shade(COL_WALL_NEXCORP, 0.88), 0.015)
    K.tube([(jx + 0.03, 5.80, 0.49), (jx + 0.17, 5.86, 0.495), (jx + 0.215, 5.88, 0.36), (jx + 0.215, 5.90, 0.20)], 0.035, shade(COL_WALL_NEXCORP, 1.12), 7)
    K.done()
    build_staff_nook()


# ════════════════════════════════════════════════════════════════
# MANAGER'S OFFICE (Skip's, back-east corner · glass partition)
# ════════════════════════════════════════════════════════════════
def build_office():
    # Glass partition wall — splits a small office at NE corner. (draft 8) clear glass over a
    # knee wall, in a frame; the door half glazed (see build_office_fittings)
    make_box("Office_PartW", (+3.0, 7.94, (0.95 + CEIL_Z) / 2.0),
             (0.012, 1.90, CEIL_Z - 0.95), CLEAR)
    make_box("Office_PartW_OverDoor", (+3.0, 6.49, (2.16 + CEIL_Z) / 2.0), (0.012, 0.96, CEIL_Z - 2.16), CLEAR)
    make_box("Office_PartN", (+4.45, 6.0, (0.95 + CEIL_Z) / 2.0),
             (2.86, 0.012, CEIL_Z - 0.95), CLEAR)
    make_box("Office_Door", (+3.005, 6.49, 0.505),
             (0.05, 0.88, 0.95), (0.52, 0.57, 0.63, 1.0))
    make_box("Office_Door_Glass", (+3.005, 6.49, 1.47), (0.012, 0.66, 1.00), CLEAR)
    build_office_fittings()
    # Desk
    dx, dy = 4.5, 8.5     # against Wall_N (y 9.0, inner face 8.9)
    make_box("Desk_Top", (dx, dy, 0.74),
             (1.40, 0.70, 0.04), (0.36, 0.26, 0.18, 1.0))
    for sx in (-1, +1):
        for sy in (-1, +1):
            make_cyl(f"Desk_Leg_{sx}_{sy}",
                     (dx + sx * 0.62, dy + sy * 0.30, 0.37),
                     0.020, 0.74, (0.24, 0.18, 0.12, 1.0))
    # Computer monitor (the schedule + the dispatch log live here)
    make_box("Monitor_Stand", (dx, dy + 0.16, 0.79), (0.16, 0.12, 0.06), (0.18, 0.18, 0.20, 1.0))   # (2026-09-22: the monitor hung 6 cm over the desk)
    make_box("Monitor_Body", (dx, dy + 0.16, 1.00),
             (0.50, 0.04, 0.36), (0.18, 0.18, 0.20, 1.0))
    make_box("Monitor_Screen", (dx, dy + 0.135, 1.00),
             (0.46, 0.001, 0.32), (0.16, 0.32, 0.56, 1.0))
    # Phone (Skip takes the dispatch calls here)
    from _props.objects import make_desk_phone
    make_desk_phone("Office_Phone", dx + 0.50, dy, 0.76, yaw=1.5708, body=(0.32, 0.30, 0.28, 1.0))   # (pass 458) a telephone, not a box
    # Office chair
    make_box("OfficeChair_Seat", (dx, dy - 0.40, 0.46),
             (0.46, 0.46, 0.08), (0.18, 0.16, 0.16, 1.0))
    # pedestal + base (2026-09-08: the seat hung in the air)
    make_cyl("OfficeChair_Post", (dx, dy - 0.40, 0.22), 0.03, 0.44, COL_METAL_BLACK, segments=8)
    make_cyl("OfficeChair_Base", (dx, dy - 0.40, 0.02), 0.28, 0.04, COL_METAL_BLACK, segments=12)
    make_box("OfficeChair_Back", (dx, dy - 0.62, 0.760),
             (0.46, 0.06, 0.50), (0.18, 0.16, 0.16, 1.0))
    # 4-drawer file cabinet (Skip's dispatch records)
    make_box("FileCab", (+5.62, 8.50, 0.80),
             (0.50, 0.60, 1.60), COL_METAL_BLACK)
    for i in range(4):
        dz = 0.30 + i * 0.36
        make_box(f"FileCab_Drawer_{i}", (+5.62, 8.20, dz),
                 (0.46, 0.02, 0.30), COL_LOCKER_GREY)
        make_box(f"FileCab_Handle_{i}", (+5.62, 8.18, dz),
                 (0.16, 0.04, 0.04), COL_METAL_BLACK)


# ════════════════════════════════════════════════════════════════
# AUTO-SUPPLY AISLE (one aisle, free-standing, E-W) + COFFEE
# ════════════════════════════════════════════════════════════════
def build_floor_props():
    # Single short aisle (gas station, not a grocery)
    ax, ay = -0.8, 4.0      # (2026-10-07: 0.86 m to the coffee bar at -1.0)
    make_box("Aisle_Base", (ax, ay, 0.10),
             (5.0, 0.80, 0.20), COL_COUNTER_LAMINATE)
    # Center spine panel the two shelf sides hang off (a real
    # gondola). The old "shelves" were built (5.0, 0.04, 0.30) —
    # thin VERTICAL walls, not shelf plates — so every product
    # floated, half-buried in a 30cm steel fin ("clipping through
    # each other at odd angles").
    make_box("Aisle_Spine", (ax, ay, 0.95), (5.0, 0.06, 1.50), COL_METAL_STEEL)
    for sh in range(3):
        shz = 0.50 + sh * 0.45
        for sy_sgn in (-1, +1):
            # Horizontal shelf plate, cantilevered off the spine
            make_box(f"Aisle_Shelf_{sh}_y{sy_sgn:+d}",
                     (ax, ay + sy_sgn * 0.21, shz),
                     (5.0, 0.36, 0.04), COL_METAL_STEEL)
    # Aisle top sign — corporate blue. (2026-12-25, the user's screenshot: the
    # tops of its letters were cut off) 5.0 x 0.26 m was twice as long for its
    # height as the picture drawn for it: the board is the picture's shape now,
    # so the whole sign shows, on both faces
    make_box("Aisle_Sign", (ax, ay, 2.345),
             (3.40, 0.10, 0.35), COL_WALL_NEXCORP)
    for e in (-1, 1):   # hung from the ceiling (2026-09-22: it hung on nothing)
        make_cyl(f"Aisle_Sign_Wire_{e:+d}", (ax + e * 1.4, ay, (2.52 + CEIL_Z) / 2.0), 0.014, CEIL_Z - 2.52, COL_METAL_STEEL, segments=8)

    # Coffee station, simpler than Kwik Stop (gas-station coffee)
    cfx = -5.0
    make_box("Coffee_Counter", (cfx, 3.5, 0.86),
             (1.20, 3.00, 0.04), COL_COUNTER_LAMINATE)
    make_box("Coffee_Base", (cfx, 3.5, 0.42),
             (1.20, 3.00, 0.84), COL_METAL_BLACK)
    # Two pots, no slurpees
    # (draft 8) carafes, dark with coffee, on their burners: they were jars of blue glass
    for i, tint in enumerate([(0.18, 0.10, 0.06, 1.0),
                              (0.42, 0.32, 0.20, 1.0)]):
        pot_y = 2.5 + i * 1.50
        C = Kit(f"Coffee_Pot_{i}")
        C.lathe(cfx - 0.10, pot_y, 0.925, [(0.0, 0.0), (0.075, 0.0), (0.105, 0.05), (0.105, 0.13), (0.0, 0.13)], (0.12, 0.08, 0.06, 1.0), n=16)
        C.lathe(cfx - 0.10, pot_y, 1.055, [(0.0, 0.0), (0.104, 0.0), (0.070, 0.10), (0.072, 0.125), (0.0, 0.125)], (0.62, 0.68, 0.70, 1.0), n=16)
        C.cyl(cfx - 0.10, pot_y, 1.19, 0.074, 0.03, COL_METAL_BLACK if i == 0 else (0.80, 0.36, 0.16, 1.0), n=16)
        C.done()
        make_cyl(f"Coffee_Burner_{i}", (cfx - 0.10, pot_y, 0.905),   # on the brewer's plate
                 0.11, 0.05, COL_METAL_BLACK, segments=14)
    build_coffee_station()

    # Beer fridge (single door, smaller than Kwik Stop's wall of them).
    # North wall, between the locker room and Skip's office — it was
    # at (-5.5, 8.0), which is INSIDE the locker bank: lockers 5-6,
    # the bench end and the west wall all ran through its body.
    fx, fy = FRIDGE_X, 8.50   # its back on the N wall's face (2026-09-25: 15 cm off it)
    from _props.structure import make_case_shell   # make_box's delegate has put _props on the path
    # an open shell (2026-09-24: a solid body with the shelves and
    # six-packs inside it, behind a glass slab that renders opaque)
    make_case_shell("BeerFridge_Body", (fx, fy, 1.15),   # on the floor (2026-09-22: 5 cm up)
                    (1.00, 0.80, 2.30), (0.42, 0.42, 0.46, 1.0), open_face='-Y')
    build_cooler_door()
    build_drinks_coolers()
    # Visible six-packs
    for sh in range(4):
        shz = 0.30 + sh * 0.50
        make_box(f"BeerFridge_Shelf_{sh}",
                 (fx, fy + 0.005, shz),
                 (0.96, 0.75, 0.02), COL_METAL_STEEL)   # side to side, to the back panel
        for b in range(3):
            bx = fx - 0.30 + b * 0.30
            carton = BRAND_TINTS[(sh * 3 + b) % len(BRAND_TINTS)]
            make_box(f"BeerFridge_Sixpack_{sh}_{b}",
                     (bx, fy, shz + 0.01 + 0.065),   # a carrier of six cans (2026-10-06: was a 30 cm block)
                     (0.24, 0.16, 0.13), carton)
            make_box(f"BeerFridge_Sixpack_{sh}_{b}_Band", (bx, fy - 0.081, shz + 0.01 + 0.08), (0.24, 0.003, 0.04), (0.94, 0.92, 0.86, 1.0))
    build_floor_fill()


# ════════════════════════════════════════════════════════════════
# MERCHANDISE (2026-10-06 · vol 6 contact sheet: "toy blocks")
# ════════════════════════════════════════════════════════════════
def _merch_section(tag, kind, x0, front_y, sgn, z0, k):
    """One 0.48 m facing — the grammar lives in _props/merch.py now (it
    began here, 2026-10-06, and the shelving kit and the Kwik Stop share
    it). make_box's delegate has put _props on the path by this call."""
    from _props.merch import merch_section
    merch_section(tag, kind, x0, front_y, sgn, z0, k, width=0.48)


def build_merchandise_2026_10():
    """The aisle stocked as a gas station stocks it — snacks up top,
    candy and jerky at the hand, auto supply at the shins; price strips
    on every shelf edge; end caps; the water stacked at the counter end.
    Skip's counter: the lottery case, the impulse rack, his phone and
    his vape; the cigarette wall as packs; a roller grill by the coffee."""
    ax, ay = -0.8, 4.0      # (2026-10-07: 0.86 m to the coffee bar at -1.0)
    plan = {0: ("oil", "jug", "oil", "jug", "oil", "jug", "oil", "jug", "oil", "jug"),
            1: ("candy", "jerky", "candy", "nuts", "candy", "jerky", "candy", "nuts", "candy", "jerky"),
            2: ("chips", "chips", "tubes", "cookies", "chips", "chips", "tubes", "cookies", "chips", "chips")}
    for sh in range(3):
        shz = 0.50 + sh * 0.45
        top = shz + 0.02
        for sgn in (-1, +1):
            front_y = ay + sgn * 0.39
            for p, kind in enumerate(plan[sh] if sgn < 0 else tuple(reversed(plan[sh]))):
                x0 = ax - 2.48 + p * 0.50
                _merch_section(f"Aisle_Stock_{sh}_y{sgn:+d}_{p}", kind, x0, front_y, sgn, top, sh * 7 + p + (3 if sgn > 0 else 0))
            make_box(f"Aisle_Price_Strip_{sh}_y{sgn:+d}", (ax, front_y + sgn * 0.003, shz - 0.002), (5.0, 0.006, 0.04),
                     (0.94, 0.94, 0.92, 1.0))
            for p in range(10):
                make_box(f"Aisle_Price_Strip_{sh}_y{sgn:+d}_Tag_{p}", (ax - 2.30 + p * 0.50, front_y + sgn * 0.0065, shz - 0.002),
                         (0.05, 0.002, 0.028), (0.96, 0.84, 0.20, 1.0) if (p + sh) % 4 == 0 else (0.98, 0.98, 0.96, 1.0))
    # end panels and the water at the counter end
    for e in (-1, 1):
        make_box(f"Aisle_End_Panel_{e:+d}", (ax + e * 2.52, ay, 0.95), (0.04, 0.80, 1.70), COL_METAL_STEEL)
    for k in range(3):
        for j in range(2):
            make_box(f"Aisle_Endcap_Water_{k}_{j}", (ax + 2.78, ay - 0.15 + j * 0.30, 0.11 + k * 0.22), (0.40, 0.28, 0.22),
                     (0.70, 0.82, 0.92, 1.0))
            make_box(f"Aisle_Endcap_Water_{k}_{j}_Label", (ax + 2.981, ay - 0.15 + j * 0.30, 0.11 + k * 0.22), (0.003, 0.20, 0.08),
                     (0.16, 0.30, 0.62, 1.0))
    make_box("Aisle_Endcap_Water_Sign", (ax + 2.78, ay, 0.75), (0.36, 0.02, 0.18), (0.96, 0.86, 0.20, 1.0))

    with turned(COUNTER_AT):
        _dress_counter()
    with turned(BACKBAR_AT):
        _cigarette_packs()

    # a roller grill by the coffee: eight rollers, five dogs
    gx, gy = -5.0, 4.55
    make_box("Roller_Grill_Base", (gx, gy, 0.94), (0.46, 0.40, 0.12), COL_METAL_STEEL)
    for k in range(8):
        make_cyl(f"Roller_Grill_Roller_{k}", (gx, gy - 0.16 + k * 0.045, 1.012), 0.014, 0.40, (0.78, 0.78, 0.76, 1.0),
                 axis='X', segments=6)
    for k in (1, 2, 4, 5, 7):
        make_cyl(f"Roller_Grill_Dog_{k}", (gx, gy - 0.16 + k * 0.045, 1.036), 0.012, 0.16, (0.70, 0.30, 0.20, 1.0),
                 axis='X', segments=6)
    make_box("Roller_Grill_Sneeze_Guard", (gx, gy, 1.16), (0.46, 0.40, 0.012), CLEAR)
    for e in (-1, 1):
        make_box(f"Roller_Grill_Sneeze_Guard_Post_{e:+d}", (gx + e * 0.22, gy + 0.18, 1.08), (0.022, 0.022, 0.16), COL_METAL_STEEL)


def _dress_counter():
    """Skip's counter (top at 1.07): the lottery case, the impulse rack on the
    customer face, and on his side his phone and his vape"""
    cx, cy = COUNTER_AT[0]
    top = 1.07
    tbox("Lottery_Case", (cx + 1.45, cy - 0.05, top + 0.18), (0.56, 0.24, 0.36), (0.34, 0.37, 0.42, 1.0))
    for k in range(6):
        tbox(f"Lottery_Case_Roll_{k}", (cx + 1.24 + k * 0.085, cy - 0.17, top + 0.18), (0.07, 0.012, 0.30),
                 BRAND_TINTS[(k * 3) % len(BRAND_TINTS)])
    tbox("Impulse_Rack", (cx - 0.20, cy - 0.33, 0.60), (1.10, 0.06, 0.70), COL_METAL_BLACK)
    for r in range(3):
        for k in range(8):
            tbox(f"Impulse_Rack_Gum_{r}_{k}", (cx - 0.68 + k * 0.135, cy - 0.366, 0.38 + r * 0.22), (0.11, 0.012, 0.16),
                     BRAND_TINTS[(r * 5 + k) % len(BRAND_TINTS)])
    from _props.objects import make_smartphone
    make_smartphone("Skip_Phone", *turn(cx - 0.35, cy + 0.22), (top + 0.004) - 0.004, state="lock", along="X", w=0.075, l=0.150)   # (pass 456) a phone, not a dark slab
    tcyl("Skip_Vape", (cx - 0.20, cy + 0.20, top + 0.009), 0.009, 0.11, (0.22, 0.24, 0.30, 1.0), axis='X', segments=6)
    tcyl("Skip_Vape_Tip", (cx - 0.14, cy + 0.20, top + 0.009), 0.006, 0.02, (0.70, 0.72, 0.74, 1.0), axis='X', segments=6)
    tcyl("Tip_Jar", (cx - 1.55, cy - 0.10, top + 0.08), 0.06, 0.16, (0.62, 0.70, 0.74, 1.0), segments=16)
    tcyl("Tip_Jar_Rim", (cx - 1.55, cy - 0.10, top + 0.165), 0.066, 0.02, (0.82, 0.88, 0.90, 1.0), segments=16)
    tbox("Tip_Jar_Label", (cx - 1.55, cy - 0.161, top + 0.08), (0.06, 0.002, 0.04), (0.94, 0.92, 0.86, 1.0))


def _cigarette_packs():
    """the cigarette wall as PACKS, by brand, and the vape row under it"""
    cig_x, cig_y = 0.6, 8.78
    brands = ((0.96, 0.96, 0.94, 1.0), (0.82, 0.16, 0.14, 1.0), (0.86, 0.72, 0.36, 1.0), (0.22, 0.52, 0.32, 1.0),
              (0.16, 0.30, 0.62, 1.0), (0.12, 0.12, 0.14, 1.0))
    for sh in range(3):
        shz = 1.40 + sh * 0.42
        for k in range(26):
            px = cig_x - 1.50 + k * 0.12
            col = brands[(k // 4 + sh) % len(brands)]
            for r in range(2):
                tbox(f"CigShelf_{sh}_Pack_{k}_{r}", (px + r * 0.055, cig_y - 0.05, shz + 0.055), (0.05, 0.025, 0.09), col, chamfer=0.0)
            tbox(f"CigShelf_{sh}_Pack_{k}_Cap", (px + 0.0275, cig_y - 0.0635, shz + 0.085), (0.105, 0.002, 0.03),
                     (0.94, 0.94, 0.92, 1.0) if col != (0.96, 0.96, 0.94, 1.0) else (0.82, 0.16, 0.14, 1.0))
    tbox("CigShelf_Header", (cig_x, 8.546, 2.76), (2.40, 0.012, 0.10), COL_WALL_NEXCORP)


def build_skips_side_2026_10():
    """Skip's side of the counter and the east wall (2026-10-06: the
    preset looks over his shoulder and saw a bare black slab and a
    blank wall). Under the counter: open shelves with the bag rolls, the
    drop safe, the receipt rolls, his little cooler, the trash can; the
    fatigue mat he stands on. The east wall: the ice merchandiser, the
    ATM, the hiring poster."""
    with turned(COUNTER_AT):
        _under_counter()
    build_ice_atm_poster()


def _under_counter():
    cx, cy = COUNTER_AT[0]
    back = cy + 0.30                            # the counter body's face on Skip's side
    # on the floor against the body's back face (it is a solid box): the
    # case of bags, the drop safe with the receipt rolls on it
    tbox("Counter_Back_Bags_Case", (cx - 1.30, back + 0.10, 0.065), (0.50, 0.20, 0.13), (0.94, 0.94, 0.92, 1.0))
    tbox("Counter_Back_Bags_Case_Logo", (cx - 1.30, back + 0.201, 0.065), (0.20, 0.003, 0.08), COL_WALL_NEXCORP)
    tbox("Counter_Back_Safe", (cx + 0.60, back + 0.14, 0.21), (0.46, 0.28, 0.42), (0.20, 0.20, 0.22, 1.0))
    tcyl("Counter_Back_Safe_Dial", (cx + 0.60, back + 0.285, 0.26), 0.035, 0.012, (0.70, 0.70, 0.68, 1.0), axis='Y', segments=10)
    tbox("Counter_Back_Safe_Slot", (cx + 0.60, back + 0.282, 0.38), (0.24, 0.004, 0.02), (0.08, 0.08, 0.09, 1.0))
    for k in range(4):
        tcyl(f"Counter_Back_Safe_Receipt_Roll_{k}", (cx + 0.47 + k * 0.09, back + 0.14, 0.46), 0.04, 0.08, (0.96, 0.96, 0.94, 1.0),
                 axis='Y', segments=10)
    tbox("Skip_Cooler", (cx + 1.25, back + 0.24, 0.20), (0.46, 0.32, 0.40), (0.86, 0.22, 0.18, 1.0))
    tbox("Skip_Cooler_Lid", (cx + 1.25, back + 0.24, 0.415), (0.48, 0.34, 0.03), (0.94, 0.94, 0.92, 1.0))
    tcyl("Skip_Cooler_Energy_Can", (cx + 1.18, back + 0.24, 0.49), 0.03, 0.12, (0.16, 0.16, 0.18, 1.0), segments=8)
    tbox("Skip_Fatigue_Mat", (cx, back + 0.55, 0.008), (2.40, 0.70, 0.016), (0.12, 0.12, 0.13, 1.0))
    tcyl("Counter_Back_Trash", (cx + 1.74, back + 0.30, 0.28), 0.17, 0.56, (0.26, 0.28, 0.30, 1.0), segments=12)
    tcyl("Counter_Back_Trash_Liner", (cx + 1.74, back + 0.30, 0.565), 0.175, 0.03, (0.10, 0.10, 0.10, 1.0), segments=12)


def build_ice_atm_poster():
    # the ice merchandiser by the door, the ATM, the poster
    # the ice merchandiser stands OUTSIDE by the door, as gas stations keep
    # it (2026-10-07: inside it left 0.38 m to the counter and 0.90 m to
    # the ATM); seen through the east picture window
    ix, iy = 2.45, -0.62
    make_box("Ice_Merchandiser", (ix, iy, 0.95), (1.30, 0.76, 1.90), (0.96, 0.96, 0.96, 1.0))
    make_box("Ice_Merchandiser_Band", (ix, iy - 0.381, 1.62), (1.30, 0.004, 0.40), (0.16, 0.40, 0.72, 1.0))
    make_box("Ice_Merchandiser_Lettering", (ix, iy - 0.384, 1.62), (0.70, 0.002, 0.20), (0.96, 0.96, 0.96, 1.0))
    for k in range(2):
        make_box(f"Ice_Merchandiser_Door_{k}", (ix - 0.32 + k * 0.64, iy - 0.381, 0.80), (0.60, 0.004, 1.10), (0.84, 0.88, 0.92, 1.0))
        make_box(f"Ice_Merchandiser_Handle_{k}", (ix - 0.08 + k * 0.16, iy - 0.40, 0.95), (0.03, 0.03, 0.30), COL_METAL_STEEL)
    make_box("ATM_Body", (1.50, 8.66, 0.80), (0.60, 0.48, 1.60), (0.30, 0.32, 0.36, 1.0))
    make_box("ATM_Screen", (1.50, 8.418, 1.30), (0.34, 0.004, 0.24), (0.36, 0.56, 0.78, 1.0))
    make_box("ATM_Keypad", (1.50, 8.38, 1.05), (0.30, 0.08, 0.03), (0.60, 0.60, 0.62, 1.0))
    make_box("ATM_Topper", (1.50, 8.66, 1.70), (0.60, 0.48, 0.20), COL_WALL_NEXCORP)
    # (2026-12-25, the user's screenshot: NOW HIRING was cut in half) as tall and
    # narrow as the picture on it (9:16), so the game shows all of the poster
    make_box("Hiring_Poster", (2.14, 8.895, 1.55), (0.36, 0.006, 0.64), (0.96, 0.92, 0.36, 1.0))
    make_box("Hiring_Poster_Header", (2.14, 8.891, 1.79), (0.31, 0.002, 0.10), COL_WALL_NEXCORP)


# ════════════════════════════════════════════════════════════════
# FITTINGS (draft 8) — what the counter, the coffee, the cooler, the cigarettes and the office lacked
# ════════════════════════════════════════════════════════════════
def build_office_fittings():
    """The manager's office (draft 8: two sheets of thick blue glass, a brown board and a desk):
    a knee wall with glass over it in a steel frame, a half-glazed door, cork board, binders,
    a safe, a visitor's chair, a coat, a small fridge."""
    K = Kit("Office_Frame")
    st, pan = (0.62, 0.65, 0.68, 1.0), (0.80, 0.82, 0.83, 1.0)
    H = CEIL_Z
    # the west side, x 2.95..3.05: the door at the south end (y 6.05..6.95), then glass
    def post(x0, x1, y0, y1, z0, z1): K.cb(x0, x1, y0, y1, z0, z1, st, 0.006)
    for y in (6.0, 6.98, 7.92, 8.86):
        post(2.94, 3.06, y - 0.04, y + 0.04, 0.0, H)
    for x in (3.98, 4.94, 5.86):
        post(x - 0.04, x + 0.04, 5.94, 6.06, 0.0, H)
    for z in (0.94, 2.14, H - 0.05):
        post(2.95, 3.05, (6.98 if z < 2 else 6.0), 8.90, z, z + 0.06)
        post(3.0, 5.90, 5.95, 6.05, z, z + 0.06)
    K.b(2.97, 3.03, 7.0, 8.90, 0.0, 0.95, pan); K.b(3.0, 5.90, 5.97, 6.03, 0.0, 0.95, pan)
    for a in ((2.955, 3.045, 7.0, 8.90), (3.0, 5.90, 5.955, 6.045)):
        K.b(*a, 0.0, 0.15, COL_METAL_BLACK)
        K.b(*a, 0.80, 0.90, NAVY)
    # the door: stiles and rails round its glass, a lever, a closer
    dc = (0.52, 0.57, 0.63, 1.0)
    for a in ((6.05, 6.17, 0.98, 2.08), (6.81, 6.93, 0.98, 2.08), (6.17, 6.81, 1.96, 2.08)):
        K.b(2.98, 3.03, *a, dc)
    K.b(2.968, 2.98, 6.10, 6.88, 0.06, 0.30, (0.74, 0.75, 0.76, 1.0)); K.b(3.03, 3.042, 6.10, 6.88, 0.06, 0.30, (0.74, 0.75, 0.76, 1.0))
    for s in (-1, 1):
        x = 3.005 + s * 0.02
        K.tube([(x, 6.84, 1.03), (x + s * 0.06, 6.84, 1.03), (x + s * 0.06, 6.72, 1.03)], 0.015, (0.74, 0.75, 0.76, 1.0), 8)
    K.cb(3.03, 3.10, 6.12, 6.44, 1.97, 2.05, (0.50, 0.52, 0.54, 1.0), 0.012)
    # over the desk: the cork board and its papers, a shelf of binders
    K.b(3.95, 5.15, 8.872, 8.90, 1.42, 2.08, (0.62, 0.64, 0.66, 1.0)); K.b(3.98, 5.12, 8.862, 8.874, 1.45, 2.05, (0.68, 0.52, 0.36, 1.0))
    for i, (x, z, w, h, c) in enumerate(((4.13, 1.84, 0.22, 0.30, WHITE), (4.40, 1.80, 0.22, 0.30, (0.92, 0.93, 0.97, 1.0)), (4.40, 1.54, 0.20, 0.13, (0.96, 0.90, 0.62, 1.0)), (4.13, 1.53, 0.16, 0.12, (0.95, 0.80, 0.78, 1.0)), (4.78, 1.75, 0.42, 0.46, WHITE))):
        K.b(x - w / 2, x + w / 2, 8.850, 8.864, z - h / 2, z + h / 2, c)
        K.cyl(x, 8.846, z + h / 2 - 0.02, 0.011, 0.012, (0.76, 0.18, 0.14, 1.0), n=6, axis="Y")
    for r in range(4):                                  # the month's roster: a ruled sheet, no words
        for c in range(6):
            K.b(4.60 + c * 0.062, 4.60 + c * 0.062 + 0.046, 8.846, 8.851, 1.57 + r * 0.082, 1.57 + r * 0.082 + 0.06, ((0.74, 0.82, 0.92, 1.0), (0.86, 0.88, 0.90, 1.0), (0.94, 0.84, 0.60, 1.0))[(r * 5 + c * 3) % 3])
    K.cb(3.55, 5.60, 8.62, 8.90, 2.24, 2.275, (0.56, 0.44, 0.32, 1.0), 0.008)
    for x in (3.75, 5.40):
        K.prism(x, 8.76, 2.10, [(0.13, -0.16), (0.13, 0.14), (-0.12, 0.14), (-0.12, 0.11), (0.10, -0.16)], 0.03, (0.60, 0.62, 0.64, 1.0), axis="X")
    u = 3.60
    for i in range(18):
        w = 0.05 + 0.035 * _G._h01g(i, 3, 3)
        if i in (6, 13):
            u += 0.10
        h = 0.27 + 0.03 * _G._h01g(i, 5, 3)
        c = (NAVY, (0.86, 0.86, 0.84, 1.0), DARK, (0.72, 0.20, 0.16, 1.0), NAVY_D, (0.40, 0.52, 0.46, 1.0))[i % 6]
        K.cb(u, u + w - 0.004, 8.64, 8.87, 2.275, 2.275 + h, c, 0.006)
        K.b(u + w * 0.22, u + w * 0.70, 8.635, 8.641, 2.275 + h * 0.52, 2.275 + h * 0.82, (0.94, 0.94, 0.90, 1.0))
        u += w
    # on the desk: keyboard, mouse, letter trays, a mug of pens, a lamp; drawers under one end
    dt = 0.76
    K.cb(4.28, 4.72, 8.30, 8.44, dt, dt + 0.022, DARK, 0.008); K.b(4.30, 4.70, 8.315, 8.425, dt + 0.022, dt + 0.027, (0.40, 0.41, 0.43, 1.0))
    K.blob(4.82, 8.36, dt + 0.014, 0.034, DARK, squash=0.55, noise=0.0, rings=6, seg=10)
    for q in range(2):
        K.b(3.86, 4.16, 8.58, 8.84, dt + 0.05 + q * 0.09, dt + 0.06 + q * 0.09, (0.32, 0.34, 0.38, 1.0))
        K.b(3.89, 4.12, 8.60, 8.82, dt + 0.06 + q * 0.09, dt + 0.085 + q * 0.09, (0.94, 0.94, 0.92, 1.0))
        for x in (3.865, 4.155):
            K.b(x - 0.008, x + 0.008, 8.80, 8.82, dt, dt + 0.06 + q * 0.09, (0.32, 0.34, 0.38, 1.0)); K.b(x - 0.008, x + 0.008, 8.59, 8.61, dt, dt + 0.06 + q * 0.09, (0.32, 0.34, 0.38, 1.0))
    K.lathe(4.98, 8.72, dt, [(0.0, 0.0), (0.038, 0.0), (0.040, 0.095), (0.034, 0.095), (0.032, 0.02), (0.0, 0.02)], NAVY, n=12)
    for q in range(3):
        K.tube([(4.98, 8.72, dt + 0.03), (4.975 + 0.03 * (q - 1), 8.72 + 0.02 * (q % 2), dt + 0.17)], 0.008, ((0.80, 0.20, 0.16, 1.0), (0.16, 0.30, 0.62, 1.0), BLACK)[q], 5)
    K.cb(4.84, 5.16, 8.20, 8.80, 0.06, 0.70, (0.36, 0.26, 0.18, 1.0), 0.012)
    for q in range(3):
        K.cb(4.86, 5.14, 8.185, 8.20, 0.10 + q * 0.20, 0.28 + q * 0.20, (0.44, 0.32, 0.22, 1.0), 0.006)
        K.tube([(4.94, 8.185, 0.20 + q * 0.20), (4.95, 8.155, 0.20 + q * 0.20), (5.05, 8.155, 0.20 + q * 0.20), (5.06, 8.185, 0.20 + q * 0.20)], 0.011, ALU, 6)
    K.b(3.84, 5.16, 8.82, 8.84, 0.10, 0.72, (0.32, 0.23, 0.16, 1.0))
    # the floor safe and the little fridge on the east side, a visitor's chair, a bin, on the cabinet a carton
    K.cb(5.40, 5.86, 7.52, 7.98, 0.0, 0.62, (0.24, 0.26, 0.30, 1.0), 0.02)
    K.cb(5.375, 5.40, 7.56, 7.94, 0.05, 0.57, (0.32, 0.34, 0.38, 1.0), 0.01)
    K.cyl(5.36, 7.75, 0.36, 0.055, 0.03, (0.74, 0.75, 0.76, 1.0), n=14, axis="X"); K.tube([(5.41, 7.62, 0.36), (5.33, 7.62, 0.36), (5.33, 7.62, 0.24)], 0.014, (0.74, 0.75, 0.76, 1.0), 6)
    K.cb(5.38, 5.86, 6.90, 7.40, 0.0, 0.84, (0.90, 0.90, 0.88, 1.0), 0.03)
    K.cb(5.345, 5.38, 6.91, 7.39, 0.06, 0.82, (0.94, 0.94, 0.92, 1.0), 0.015); K.tube([(5.345, 7.34, 0.52), (5.315, 7.34, 0.54), (5.315, 7.34, 0.74), (5.345, 7.34, 0.76)], 0.012, (0.66, 0.67, 0.68, 1.0), 6)
    K.cb(5.42, 5.82, 6.96, 7.34, 0.84, 1.10, (0.20, 0.21, 0.23, 1.0), 0.015); K.b(5.412, 5.42, 7.00, 7.24, 0.88, 1.06, (0.30, 0.34, 0.36, 1.0)); K.b(5.412, 5.42, 7.26, 7.32, 0.88, 1.06, (0.46, 0.48, 0.50, 1.0))
    K.cb(5.42, 5.80, 8.26, 8.66, 1.60, 1.86, CARD, 0.01); K.b(5.417, 5.421, 8.42, 8.50, 1.60, 1.86, shade(CARD, 1.25))
    K.at(4.72, 6.52, math.pi + 0.2)
    fab = (0.26, 0.34, 0.48, 1.0)
    for x in (-0.21, 0.21):
        for y in (-0.20, 0.20):
            K.tube([(x, y, 0.0), (x, y * 0.92, 0.43)], 0.014, DARK, 6)
        K.tube([(x, 0.18, 0.43), (x, 0.25, 0.86)], 0.014, DARK, 6)
    K.cb(-0.23, 0.23, -0.22, 0.22, 0.42, 0.485, fab, 0.02); K.rb((0.0, 0.235, 0.72), (0.44, 0.04, 0.32), fab, pitch=0.0, roll=-0.16)
    K.at()
    K.lathe(3.30, 8.62, 0.0, [(0.0, 0.0), (0.11, 0.0), (0.14, 0.32), (0.125, 0.32), (0.10, 0.03), (0.0, 0.03)], DARK, n=14)
    K.done()
    # the chair's star foot, arms and casters
    K = Kit("OfficeChair_Frame")
    cx, cy = 4.5, 8.10
    for i in range(5):
        a = math.tau * i / 5 + 0.3
        K.tube([(cx, cy, 0.10), (cx + math.cos(a) * 0.27, cy + math.sin(a) * 0.27, 0.065)], 0.022, DARK, 6)
        K.cyl(cx + math.cos(a) * 0.27, cy + math.sin(a) * 0.27, 0.03, 0.03, 0.045, BLACK, n=8, axis="X")
    for s in (-1, 1):
        K.tube([(cx + s * 0.16, cy, 0.42), (cx + s * 0.27, cy, 0.46), (cx + s * 0.27, cy - 0.04, 0.68)], 0.016, DARK, 6)
        K.cb(cx + s * 0.27 - 0.03, cx + s * 0.27 + 0.03, cy - 0.17, cy + 0.12, 0.68, 0.71, BLACK, 0.01)
    K.tube([(cx, cy - 0.14, 0.42), (cx, cy - 0.26, 0.48), (cx, cy - 0.26, 0.62)], 0.022, DARK, 6)
    K.done()


def build_counter_fittings():
    """The counter's own parts (draft 8: a grey block): front panels and a kick, a navy rail,
    drawers and doors on Skip's side, and what a till stands among."""
    (cx, cy), top = COUNTER_AT[0], 1.07
    K = Kit("Counter_Fittings")
    lam, dk = (0.50, 0.48, 0.46, 1.0), (0.30, 0.29, 0.28, 1.0)
    f, b = cy - 0.30, cy + 0.30
    K.b(1.48, 5.52, f - 0.012, f, 0.0, 0.11, BLACK); K.b(1.48, 5.52, b, b + 0.012, 0.0, 0.11, BLACK)
    for i in range(6):                                                   # the customers' side
        a = 1.52 + i * 0.662
        K.cb(a, a + 0.642, f - 0.016, f, 0.14, 0.80, lam, 0.008)
    K.b(1.49, 5.51, f - 0.022, f, 0.84, 0.97, NAVY)
    for x, s in ((1.5, -1), (5.5, 1)):                                    # the two ends
        K.cb(x, x + s * 0.016, f + 0.03, b - 0.03, 0.14, 0.80, lam, 0.006); K.b(x, x + s * 0.022, f, b, 0.84, 0.97, NAVY); K.b(x, x + s * 0.012, f, b, 0.0, 0.11, BLACK)
    # Skip's side: doors, drawers, one open shelf bay with bags and rolls standing in it
    for i in range(6):
        a = 1.52 + i * 0.662
        if i in (1, 4):
            for q in range(3):
                K.cb(a, a + 0.642, b, b + 0.018, 0.14 + q * 0.28, 0.40 + q * 0.28, shade(lam, 1.12), 0.008)
                K.tube([(a + 0.24, b + 0.018, 0.31 + q * 0.28), (a + 0.25, b + 0.05, 0.31 + q * 0.28), (a + 0.39, b + 0.05, 0.31 + q * 0.28), (a + 0.40, b + 0.018, 0.31 + q * 0.28)], 0.011, ALU, 6)
        else:
            K.cb(a, a + 0.316, b, b + 0.018, 0.14, 0.96, shade(lam, 1.06), 0.008); K.cb(a + 0.326, a + 0.642, b, b + 0.018, 0.14, 0.96, shade(lam, 1.06), 0.008)
            for x in (a + 0.27, a + 0.372):
                K.tube([(x, b + 0.018, 0.66), (x, b + 0.05, 0.68), (x, b + 0.05, 0.82), (x, b + 0.018, 0.84)], 0.011, ALU, 6)
    # the till: a drawer under it, its keys toward Skip, a printer with its slip, the pole for the customer
    rx, ry = cx + TILL_U, cy + 0.10
    K.cb(rx - 0.21, rx + 0.21, ry - 0.21, ry + 0.24, top, top + 0.10, (0.26, 0.26, 0.28, 1.0), 0.01)
    K.b(rx - 0.18, rx + 0.18, ry + 0.24, ry + 0.247, top + 0.02, top + 0.08, (0.36, 0.36, 0.38, 1.0)); K.cyl(rx, ry + 0.251, top + 0.05, 0.012, 0.01, ALU, n=8, axis="Y")
    K.prism(rx, ry + 0.20, top + 0.10, [(-0.02, 0.0), (0.10, 0.0), (0.10, 0.053), (-0.02, 0.10)], 0.36, (0.26, 0.26, 0.28, 1.0), axis="X")
    for r in range(3):
        for c in range(6):
            K.rb((rx - 0.14 + c * 0.055, ry + 0.215 + r * 0.036, top + 0.193 - r * 0.0141), (0.044, 0.027, 0.014), ((0.92, 0.91, 0.86, 1.0) if c < 4 else ((0.80, 0.24, 0.20, 1.0), (0.92, 0.76, 0.24, 1.0), (0.30, 0.62, 0.38, 1.0), (0.26, 0.44, 0.74, 1.0))[(r + c) % 4]), roll=-0.37)
    K.tube([(rx - 0.10, ry - 0.06, top + 0.32), (rx - 0.10, ry - 0.06, top + 0.52)], 0.014, DARK, 6)
    K.cb(rx - 0.21, rx + 0.01, ry - 0.085, ry - 0.035, top + 0.50, top + 0.58, DARK, 0.01); K.b(rx - 0.19, rx - 0.01, ry - 0.089, ry - 0.085, top + 0.515, top + 0.565, (0.26, 0.62, 0.52, 1.0))
    K.cb(rx + 0.26, rx + 0.42, ry - 0.06, ry + 0.16, top, top + 0.14, (0.30, 0.30, 0.32, 1.0), 0.015); K.b(rx + 0.29, rx + 0.39, ry + 0.02, ry + 0.034, top + 0.13, top + 0.23, (0.96, 0.96, 0.94, 1.0))
    # the card reader on its arm, a tray of pennies, lighters in a stand, pens, mints, a pad, his mug
    K.cyl(rx - 0.36, cy - 0.17, top + 0.012, 0.055, 0.024, DARK, n=12); K.tube([(rx - 0.36, cy - 0.17, top + 0.02), (rx - 0.36, cy - 0.17, top + 0.13)], 0.014, DARK, 6)
    K.rb((rx - 0.36, cy - 0.20, top + 0.17), (0.09, 0.17, 0.035), (0.22, 0.23, 0.26, 1.0), roll=0.7); K.rb((rx - 0.36, cy - 0.185, top + 0.205), (0.07, 0.06, 0.010), (0.42, 0.62, 0.72, 1.0), roll=0.7)
    K.lathe(cx - 1.30, cy - 0.20, top, [(0.0, 0.0), (0.05, 0.0), (0.065, 0.022), (0.055, 0.022), (0.045, 0.008), (0.0, 0.008)], (0.20, 0.36, 0.62, 1.0), n=14)
    for q in range(4):
        K.cyl(cx - 1.30 + 0.02 * math.cos(q * 1.7), cy - 0.20 + 0.02 * math.sin(q * 1.7), top + 0.012, 0.011, 0.006, (0.66, 0.42, 0.26, 1.0), n=8)
    for r in range(3):
        K.b(cx - 0.40, cx - 0.12, cy - 0.27 + r * 0.05, cy - 0.23 + r * 0.05, top, top + 0.035 + r * 0.03, (0.90, 0.90, 0.88, 1.0))
        for q in range(8):
            K.cb(cx - 0.392 + q * 0.034, cx - 0.392 + q * 0.034 + 0.026, cy - 0.260 + r * 0.05, cy - 0.240 + r * 0.05, top + 0.03 + r * 0.03, top + 0.10 + r * 0.03, BRAND_TINTS[(q * 3 + r) % 8], 0.004)
    K.cb(cx + 1.06, cx + 1.10 + 0.02, cy + 0.10, cy + 0.26, top, top + 0.004 + 0.02, (0.96, 0.92, 0.70, 1.0), 0.004)
    K.lathe(cx + 0.06, cy + 0.20, top, [(0.0, 0.0), (0.040, 0.0), (0.042, 0.09), (0.036, 0.09), (0.034, 0.02), (0.0, 0.02)], (0.90, 0.88, 0.82, 1.0), n=14)
    K.tube([(cx + 0.10, cy + 0.20, top + 0.075), (cx + 0.135, cy + 0.20, top + 0.065), (cx + 0.135, cy + 0.20, top + 0.03), (cx + 0.10, cy + 0.20, top + 0.02)], 0.009, (0.90, 0.88, 0.82, 1.0), 6)
    # the lottery case from behind: a row of knobs, a drawer
    lx = cx + 1.45
    K.b(lx - 0.25, lx + 0.25, cy + 0.07, cy + 0.078, top + 0.03, top + 0.33, (0.46, 0.49, 0.54, 1.0))
    for q in range(6): K.cyl(lx - 0.205 + q * 0.082, cy + 0.088, top + 0.24, 0.022, 0.024, BRAND_TINTS[(q * 3) % 8], n=8, axis="Y"); K.b(lx - 0.232 + q * 0.082, lx - 0.178 + q * 0.082, cy + 0.078, cy + 0.084, top + 0.10, top + 0.17, WHITE)
    # the pump console: a hood over its screen, a row of keys, the microphone on its neck
    px, py = cx + PUMP_U, cy + 0.10
    K.cb(px - 0.42, px + 0.42, py + 0.10, py + 0.30, top + 0.43, top + 0.455, (0.26, 0.28, 0.32, 1.0), 0.008)
    for q in range(10):
        K.cb(px - 0.355 + q * 0.072, px - 0.355 + q * 0.072 + 0.056, py + 0.20, py + 0.216, top + 0.025, top + 0.06, (0.84, 0.84, 0.80, 1.0) if q % 4 else (0.80, 0.24, 0.20, 1.0), 0.004)
    K.tube([(px + 0.33, py + 0.12, top + 0.45), (px + 0.34, py + 0.16, top + 0.58), (px + 0.31, py + 0.24, top + 0.66)], 0.011, BLACK, 6); K.blob(px + 0.305, py + 0.26, top + 0.67, 0.026, BLACK, squash=1.0, noise=0.0, rings=6, seg=10)
    K.done()
    # the stool: a padded seat, a ring for the feet, four splayed legs (Seat, Post and Base keep their names)
    K = Kit("Stool_Frame")
    sx, sy = cx, cy + 0.62
    K.lathe(sx, sy, 0.68, [(0.0, 0.0), (0.165, 0.0), (0.185, 0.02), (0.185, 0.05), (0.15, 0.075), (0.0, 0.085)], (0.20, 0.22, 0.27, 1.0), n=20)
    for q in range(4):
        a = math.tau * (q + 0.5) / 4
        K.tube([(sx + math.cos(a) * 0.05, sy + math.sin(a) * 0.05, 0.60), (sx + math.cos(a) * 0.21, sy + math.sin(a) * 0.21, 0.02)], 0.016, (0.60, 0.62, 0.64, 1.0), 8)
    n = 16
    ring = [(sx + math.cos(math.tau * i / n) * 0.158, sy + math.sin(math.tau * i / n) * 0.158, 0.24) for i in range(n + 1)]
    K.tube(ring, 0.013, (0.60, 0.62, 0.64, 1.0), 6)
    K.done()


def build_coffee_station():
    """The coffee counter (draft 8: two glass jars on a long black box): doors and a waste flap in
    its front, a tiled back, a brewer over the pots, a cappuccino machine, a pastry case, cups,
    lids, sleeves and the milk, a lit panel over it without words."""
    K = Kit("Coffee_Station")
    x0, x1, y0, y1, top = -5.9, -4.40, 2.0, 5.0, 0.88
    K.b(x0, -5.60, y0, y1, 0.0, top, COL_METAL_BLACK)                        # the 30 cm that stood open behind it
    dc = (0.44, 0.43, 0.41, 1.0)
    for i in range(5):
        a = y0 + 0.03 + i * 0.592
        if i == 2:
            K.cb(x1, x1 + 0.018, a, a + 0.572, 0.12, 0.58, dc, 0.008); K.cb(x1, x1 + 0.018, a, a + 0.572, 0.61, 0.82, shade(dc, 1.15), 0.008)
            K.cb(x1 + 0.016, x1 + 0.026, a + 0.14, a + 0.43, 0.65, 0.78, BLACK, 0.004)
        else:
            K.cb(x1, x1 + 0.018, a, a + 0.572, 0.12, 0.82, dc, 0.008)
            K.tube([(x1 + 0.018, a + 0.50, 0.56), (x1 + 0.05, a + 0.50, 0.58), (x1 + 0.05, a + 0.50, 0.74), (x1 + 0.018, a + 0.50, 0.76)], 0.011, ALU, 6)
    for y, s in ((y0, -1), (y1, 1)):
        K.b(x0, x1, min(y, y + s * 0.012), max(y, y + s * 0.012), 0.12, 0.84, dc)
    K.cb(x0, x1 + 0.03, y0 - 0.03, y1 + 0.03, top - 0.035, top + 0.002, (0.34, 0.33, 0.32, 1.0), 0.012)
    # the tiled back, its shelf, the lit panel
    for i in range(15):
        for j in range(4):
            h = _G._h01g(i, j, 8)
            K.b(x0, x0 + 0.022, y0 + i * 0.20 + 0.004, y0 + i * 0.20 + 0.196, top + 0.01 + j * 0.15, top + 0.152 + j * 0.15, shade((0.30, 0.44, 0.62, 1.0) if h > 0.22 else (0.80, 0.84, 0.86, 1.0), 0.92 + 0.16 * h))
    K.b(x0, x0 + 0.016, y0, y1, top, top + 0.62, (0.72, 0.74, 0.74, 1.0))
    K.cb(x0, x0 + 0.30, y0, y1, 1.86, 1.90, (0.62, 0.50, 0.36, 1.0), 0.008)
    for y in (2.10, 3.50, 4.90):
        K.prism(x0 + 0.13, y, 1.74, [(-0.13, -0.16), (-0.13, 0.12), (0.13, 0.12), (0.13, 0.09), (-0.10, -0.16)], 0.03, ALU, axis="Y")
    for i, (y, n, r, c) in enumerate(((2.20, 7, 0.045, WHITE), (2.32, 9, 0.045, WHITE), (2.44, 5, 0.052, NAVY), (2.57, 8, 0.052, NAVY), (4.30, 6, 0.06, (0.62, 0.46, 0.30, 1.0)), (4.45, 8, 0.06, (0.62, 0.46, 0.30, 1.0)))):
        K.lathe(x0 + 0.16, y, 1.90, [(0.0, 0.0), (r * 0.78, 0.0), (r, 0.10 + n * 0.012), (0.0, 0.10 + n * 0.012)], c, n=12)
        for q in range(0, n, 2):
            K.cyl(x0 + 0.16, y, 2.00 + q * 0.012, r * 1.06, 0.010, shade(c, 0.94), n=10)
    for i in range(4):
        K.cb(x0 + 0.05, x0 + 0.26, 2.84 + i * 0.32, 3.10 + i * 0.32, 1.90, 2.06 + 0.03 * (i % 2), (CARD, (0.80, 0.78, 0.72, 1.0), (0.46, 0.32, 0.22, 1.0), CARD)[i], 0.01)
        K.b(x0 + 0.26, x0 + 0.263, 2.89 + i * 0.32, 3.05 + i * 0.32, 1.95, 2.02, (0.92, 0.91, 0.86, 1.0))
    K.cb(x0, x0 + 0.13, y0 + 0.05, y1 - 0.05, 2.22, 2.72, NAVY_D, 0.02); K.b(x0 + 0.13, x0 + 0.136, y0 + 0.10, y1 - 0.10, 2.27, 2.67, (0.90, 0.90, 0.84, 1.0))
    for i in range(3):
        a = y0 + 0.16 + i * 0.94
        K.b(x0 + 0.136, x0 + 0.146, a, a + 0.80, 2.31, 2.63, ((0.66, 0.46, 0.30, 1.0), (0.36, 0.24, 0.17, 1.0), (0.84, 0.72, 0.50, 1.0))[i])
        K.cyl(x0 + 0.147, a + 0.24, 2.47, 0.11, 0.008, ((0.30, 0.18, 0.11, 1.0), (0.74, 0.56, 0.38, 1.0), (0.94, 0.92, 0.86, 1.0))[i], n=16, axis="X")
    # the brewer: a body behind each pot, a head over it, a hopper; the pots' handles
    for i, py in enumerate((2.5, 4.0)):
        K.cb(-5.62, -5.30, py - 0.17, py + 0.17, top, top + 0.74, (0.64, 0.66, 0.68, 1.0), 0.015)
        K.cb(-5.32, -4.94, py - 0.17, py + 0.17, top + 0.42, top + 0.60, (0.24, 0.25, 0.27, 1.0), 0.015)
        K.lathe(-5.10, py, top + 0.355, [(0.0, 0.0), (0.045, 0.0), (0.085, 0.07), (0.0, 0.07)], BLACK, n=12)
        K.cb(-5.34, -4.94, py - 0.17, py + 0.17, top, top + 0.024, (0.24, 0.25, 0.27, 1.0), 0.008)
        for q in range(3):
            K.cyl(-4.935, py - 0.09 + q * 0.05, top + 0.51, 0.012, 0.010, ((0.84, 0.20, 0.16, 1.0), (0.94, 0.92, 0.86, 1.0), (0.34, 0.72, 0.42, 1.0))[q], n=8, axis="X")
        K.lathe(-5.46, py, top + 0.74, [(0.0, 0.0), (0.08, 0.0), (0.13, 0.22), (0.0, 0.22)], (0.34, 0.24, 0.17, 1.0), n=14); K.cyl(-5.46, py, top + 0.97, 0.135, 0.02, BLACK, n=14)
        K.tube([(-5.00, py + 0.05, 1.17), (-4.93, py + 0.09, 1.16), (-4.93, py + 0.09, 1.00), (-5.00, py + 0.05, 0.97)], 0.014, BLACK, 6)
    # the cappuccino machine
    K.cb(-5.60, -5.10, 2.98, 3.50, top, top + 0.78, (0.20, 0.21, 0.24, 1.0), 0.02); K.b(-5.10, -5.094, 3.02, 3.46, top + 0.46, top + 0.74, (0.50, 0.34, 0.22, 1.0)); K.cyl(-5.092, 3.24, top + 0.60, 0.09, 0.008, (0.90, 0.86, 0.76, 1.0), n=16, axis="X")
    K.cb(-5.10, -4.96, 3.02, 3.46, top, top + 0.03, (0.56, 0.58, 0.60, 1.0), 0.008)
    for q in range(3):
        K.cb(-5.10, -5.02, 3.06 + q * 0.14, 3.14 + q * 0.14, top + 0.28, top + 0.40, (0.66, 0.68, 0.70, 1.0), 0.01); K.cb(-5.10, -5.085, 3.07 + q * 0.14, 3.13 + q * 0.14, top + 0.41, top + 0.45, ((0.84, 0.72, 0.50, 1.0), (0.40, 0.26, 0.18, 1.0), (0.94, 0.92, 0.86, 1.0))[q], 0.004)
    # cups, lids, sleeves on the counter's front edge; the caddy; napkins; a milk jug; a tray of creamers
    for i, (y, n, r) in enumerate(((2.80, 14, 0.043), (2.92, 10, 0.043), (3.04, 12, 0.048))):
        K.lathe(-4.60, y, top, [(0.0, 0.0), (r, 0.0), (r * 0.78, 0.11), (0.0, 0.11)], WHITE, n=12)
        K.cyl(-4.60, y, top + 0.11 + n * 0.005, r * 0.79, n * 0.010, (0.88, 0.88, 0.85, 1.0), n=12)
        for q in range(0, n, 3):
            K.cyl(-4.60, y, top + 0.115 + q * 0.010, r * 0.86, 0.008, (0.94, 0.94, 0.91, 1.0), n=12)
    for i, y in enumerate((3.22, 3.34)):
        K.cyl(-4.60, y, top + 0.05 + 0.02 * i, 0.046, 0.10 + 0.04 * i, BLACK if i else (0.94, 0.94, 0.92, 1.0), n=14)
    K.cb(-4.72, -4.48, 3.44, 3.78, top, top + 0.05, (0.60, 0.48, 0.34, 1.0), 0.01)
    for q in range(4):
        K.b(-4.70, -4.50, 3.46 + q * 0.078, 3.46 + q * 0.078 + 0.065, top + 0.05, top + 0.11, ((0.96, 0.94, 0.90, 1.0), (0.86, 0.62, 0.40, 1.0), (0.50, 0.66, 0.90, 1.0), (0.94, 0.78, 0.34, 1.0))[q])
    K.cb(-4.70, -4.54, 3.88, 4.02, top, top + 0.17, (0.62, 0.64, 0.66, 1.0), 0.015); K.b(-4.545, -4.535, 3.90, 4.00, top + 0.05, top + 0.13, WHITE)
    K.lathe(-4.66, 4.16, top, [(0.0, 0.0), (0.055, 0.0), (0.06, 0.13), (0.03, 0.19), (0.034, 0.21), (0.0, 0.21)], (0.72, 0.74, 0.76, 1.0), n=14); K.tube([(-4.61, 4.16, top + 0.16), (-4.56, 4.16, top + 0.14), (-4.56, 4.16, top + 0.06), (-4.60, 4.16, top + 0.04)], 0.012, (0.72, 0.74, 0.76, 1.0), 6)
    # the pastry case at the near end: shelves and rolls inside clear walls
    K.cb(-5.52, -4.98, 2.06 - 0.0, 2.28, top, top + 0.02, (0.62, 0.64, 0.66, 1.0), 0.005)
    # the sandwich warmer past the grill
    K.done()
    # the roller grill's stand and legs join the counter
    K = Kit("Roller_Grill_Ends")
    gx, gy = -5.0, 4.55
    for e in (-1, 1):
        K.cb(gx + e * 0.23 - 0.02, gx + e * 0.23 + 0.02, gy - 0.20, gy + 0.20, 0.90, 1.08, (0.56, 0.58, 0.60, 1.0), 0.01)
    K.cb(gx + 0.02, gx + 0.18, gy - 0.215, gy - 0.198, 0.905, 0.97, DARK, 0.004)
    K.done()


def build_cooler_door():
    """The beer cooler (draft 8: an open steel shell with two white strips hung before it): a lit
    header, a framed glass door with its handle, a grille, and the shelves filled."""
    fx, fy = FRIDGE_X, 8.50
    f = fy - 0.40
    K = Kit("BeerFridge_Door_Frame")
    st = (0.30, 0.32, 0.36, 1.0)
    K.cb(fx - 0.50, fx + 0.50, f - 0.05, f + 0.02, 2.08, 2.32, NAVY, 0.012); K.b(fx - 0.44, fx + 0.44, f - 0.056, f - 0.05, 2.13, 2.27, (0.82, 0.88, 0.94, 1.0))
    K.b(fx - 0.50, fx + 0.50, f - 0.03, f + 0.02, 0.0, 0.20, BLACK)
    for q in range(5):
        K.b(fx - 0.46, fx + 0.46, f - 0.045, f - 0.03, 0.03 + q * 0.033, 0.045 + q * 0.033, (0.40, 0.42, 0.46, 1.0))
    for a in ((fx - 0.49, fx - 0.42, 0.21, 2.07), (fx + 0.42, fx + 0.49, 0.21, 2.07), (fx - 0.42, fx + 0.42, 0.21, 0.28), (fx - 0.42, fx + 0.42, 2.00, 2.07)):
        K.cb(a[0], a[1], f - 0.045, f + 0.0, a[2], a[3], st, 0.008)
    K.tube([(fx + 0.455, f - 0.045, 0.92), (fx + 0.455, f - 0.105, 0.96), (fx + 0.455, f - 0.105, 1.40), (fx + 0.455, f - 0.045, 1.44)], 0.018, (0.76, 0.78, 0.80, 1.0), 8)
    for s in (-1, 1):
        K.b(fx + s * 0.47, fx + s * 0.445, f + 0.03, f + 0.07, 0.28, 2.05, (1.0, 1.0, 0.98, 1.0)); K.b(fx + s * 0.48, fx + s * 0.472, f + 0.07, fy + 0.38, 0.05, 2.25, (0.94, 0.96, 0.96, 1.0))
    K.b(fx - 0.48, fx + 0.48, fy + 0.365, fy + 0.38, 0.05, 2.25, (0.94, 0.96, 0.96, 1.0))
    # a second carrier on every six-pack, a row behind; the shelf edges
    for sh in range(4):
        z = 0.30 + sh * 0.50
        K.b(fx - 0.47, fx + 0.47, fy - 0.385, fy - 0.365, z - 0.03, z + 0.02, (0.84, 0.86, 0.88, 1.0))
        for b in range(3):
            x = fx - 0.30 + b * 0.30
            c = BRAND_TINTS[(sh * 3 + b) % 8]
            K.cb(x - 0.12, x + 0.12, fy - 0.08, fy + 0.08, z + 0.14, z + 0.27, c, 0.0); K.b(x - 0.12, x + 0.12, fy - 0.083, fy - 0.08, z + 0.19, z + 0.23, (0.94, 0.92, 0.86, 1.0))
            K.cb(x - 0.12, x + 0.12, fy + 0.11, fy + 0.27, z + 0.01, z + 0.30, shade(c, 0.86), 0.0)
            for q in range(4):                                      # a front row of loose bottles
                K.lathe(x - 0.105 + q * 0.070, fy - 0.24, z + 0.01, [(0.030, 0.0), (0.030, 0.13), (0.012, 0.18), (0.012, 0.23)], ((0.36, 0.22, 0.12, 1.0), (0.18, 0.36, 0.22, 1.0), (0.78, 0.66, 0.40, 1.0))[(sh + b) % 3], n=6)
    K.done()
    G = Kit("BeerFridge_Door_Glass")
    G.b(fx - 0.42, fx + 0.42, f - 0.028, f - 0.018, 0.28, 2.00, CLEAR[:3] + (0.08,))
    G.done()


DRINKS_X = (-0.62, 0.40)        # two more doors on the north wall, where the cigarettes hung far from anybody's till


def build_drinks_coolers():
    """Two glass-door coolers of soda, water, tea and milk (draft 9), the beer cooler's pattern: a gas station's back wall."""
    from _props.structure import make_case_shell
    fy, f, st = 8.50, 8.10, (0.30, 0.32, 0.36, 1.0)
    drinks = ((0.80, 0.14, 0.12, 1.0), (0.18, 0.34, 0.66, 1.0), (0.24, 0.52, 0.28, 1.0), (0.94, 0.60, 0.16, 1.0), (0.74, 0.86, 0.94, 1.0), (0.42, 0.24, 0.14, 1.0), (0.94, 0.94, 0.92, 1.0), (0.56, 0.30, 0.60, 1.0))
    for n, fx in enumerate(DRINKS_X):
        make_case_shell(f"DrinkCooler_{n}_Body", (fx, fy, 1.15), (1.00, 0.80, 2.30), (0.42, 0.42, 0.46, 1.0), open_face='-Y')
        K = Kit(f"DrinkCooler_{n}_Frame")
        K.cb(fx - 0.50, fx + 0.50, f - 0.05, f + 0.02, 2.08, 2.32, NAVY, 0.012); K.b(fx - 0.44, fx + 0.44, f - 0.056, f - 0.05, 2.13, 2.27, (0.82, 0.88, 0.94, 1.0))
        K.b(fx - 0.50, fx + 0.50, f - 0.03, f + 0.02, 0.0, 0.20, BLACK)
        for q in range(5):
            K.b(fx - 0.46, fx + 0.46, f - 0.045, f - 0.03, 0.03 + q * 0.033, 0.045 + q * 0.033, (0.40, 0.42, 0.46, 1.0))
        for a in ((fx - 0.49, fx - 0.42, 0.21, 2.07), (fx + 0.42, fx + 0.49, 0.21, 2.07), (fx - 0.42, fx + 0.42, 0.21, 0.28), (fx - 0.42, fx + 0.42, 2.00, 2.07)):
            K.cb(a[0], a[1], f - 0.045, f + 0.0, a[2], a[3], st, 0.008)
        h = -1 if n else 1                                            # the two doors open away from each other
        K.tube([(fx + h * 0.455, f - 0.045, 0.92), (fx + h * 0.455, f - 0.105, 0.96), (fx + h * 0.455, f - 0.105, 1.40), (fx + h * 0.455, f - 0.045, 1.44)], 0.018, (0.76, 0.78, 0.80, 1.0), 8)
        for e in (-1, 1):
            K.b(fx + e * 0.47, fx + e * 0.445, f + 0.03, f + 0.07, 0.28, 2.05, (1.0, 1.0, 0.98, 1.0)); K.b(fx + e * 0.48, fx + e * 0.472, f + 0.07, fy + 0.38, 0.05, 2.25, (0.94, 0.96, 0.96, 1.0))
        K.b(fx - 0.48, fx + 0.48, fy + 0.365, fy + 0.38, 0.05, 2.25, (0.94, 0.96, 0.96, 1.0))
        for sh in range(5):
            z = 0.27 + sh * 0.355
            K.b(fx - 0.47, fx + 0.47, fy - 0.36, fy + 0.36, z - 0.012, z, COL_METAL_STEEL); K.b(fx - 0.47, fx + 0.47, fy - 0.385, fy - 0.36, z - 0.03, z + 0.02, (0.92, 0.92, 0.90, 1.0))
            for c in range(10):
                col, x = drinks[(c // 2 + sh * 3 + n * 5) % 8], fx - 0.405 + c * 0.090
                if (sh + n) % 3 == 2:                                 # a shelf of cans, two high
                    for q in range(2):
                        K.cyl(x, fy - 0.29, z + 0.062 + q * 0.125, 0.033, 0.118, col, n=9); K.cyl(x, fy - 0.29, z + 0.124 + q * 0.125, 0.027, 0.006, (0.78, 0.79, 0.80, 1.0), n=9)
                else:                                                 # bottles: the drink, the label, the cap
                    liq = col if col != drinks[6] else (0.94, 0.94, 0.92, 1.0)
                    K.lathe(x, fy - 0.29, z, [(0.036, 0.0), (0.036, 0.15), (0.014, 0.215), (0.014, 0.235)], shade(liq, 0.80), n=9); K.cyl(x, fy - 0.29, z + 0.095, 0.0372, 0.07, shade(col, 1.12), n=9); K.cyl(x, fy - 0.29, z + 0.243, 0.017, 0.018, WHITE if c % 4 else (0.80, 0.16, 0.14, 1.0), n=8)
                if c % 2 == 0:                                        # the rows behind them
                    K.b(x - 0.034, x + 0.124, fy - 0.20, fy + 0.30, z, z + 0.20, shade(col, 0.72))
                    K.b(x + 0.01, x + 0.07, fy - 0.389, fy - 0.385, z - 0.024, z + 0.012, (0.96, 0.84, 0.20, 1.0) if (c + sh) % 4 == 0 else WHITE)
        K.done()
        G = Kit(f"DrinkCooler_{n}_Glass")
        G.b(fx - 0.42, fx + 0.42, f - 0.028, f - 0.018, 0.28, 2.00, CLEAR[:3] + (0.08,))
        G.done()


def build_tobacco_wall():
    """The wall of cigarettes (draft 8: three boards hung on a white wall): a fitted case with
    sides, a back and a lit head, six shelves full, and a counter of cupboards under it."""
    cx, back = 0.6, 8.89
    K = Kit("CigShelf_Case")
    fr, bk = (0.30, 0.33, 0.38, 1.0), (0.20, 0.23, 0.29, 1.0)
    K.b(cx - 1.66, cx + 1.66, back - 0.02, back, 1.06, 2.90, bk)
    for x in (cx - 1.66, cx + 1.61):
        K.cb(x, x + 0.05, 8.60, back, 1.06, 2.90, fr, 0.008)
    for x in (cx - 0.55, cx + 0.52):
        K.b(x, x + 0.03, 8.655, back, 1.30, 2.60, fr)
    K.cb(cx - 1.66, cx + 1.66, 8.56, back, 2.60, 2.92, NAVY, 0.015); K.b(cx - 1.56, cx + 1.56, 8.552, 8.56, 2.66, 2.86, (0.92, 0.94, 0.95, 1.0))
    K.b(cx - 1.60, cx + 1.60, 8.66, back, 1.30, 1.325, (0.72, 0.60, 0.46, 1.0))
    # the shelves between (the three with names stay where they are): packs on every one, price rails
    brands = ((0.96, 0.96, 0.94, 1.0), (0.82, 0.16, 0.14, 1.0), (0.86, 0.72, 0.36, 1.0), (0.22, 0.52, 0.32, 1.0), (0.16, 0.30, 0.62, 1.0), (0.12, 0.12, 0.14, 1.0))
    for sh in range(6):
        z = 1.40 + sh * 0.21
        if sh % 2:
            K.b(cx - 1.60, cx + 1.60, 8.67, back, z - 0.01, z + 0.01, (0.72, 0.60, 0.46, 1.0))
        K.b(cx - 1.60, cx + 1.60, 8.655, 8.672, z - 0.022, z + 0.012, (0.92, 0.92, 0.90, 1.0))
        for k in range(26):
            x = cx - 1.52 + k * 0.12
            c = brands[(k // 3 + sh * 2) % 6]
            if sh % 2:
                K.b(x - 0.026, x + 0.083, 8.70, 8.80, z + 0.01, z + 0.105, c); K.b(x + 0.0265, x + 0.0305, 8.6975, 8.70, z + 0.01, z + 0.105, shade(c, 0.6))
                K.b(x - 0.026, x + 0.083, 8.697, 8.70, z + 0.070, z + 0.100, (0.94, 0.94, 0.92, 1.0) if c != brands[0] else (0.82, 0.16, 0.14, 1.0))
            elif k % 3 == 0:                            # behind the named packs, the row they stand before
                K.b(x - 0.026, x + 0.083 + (0.24 if k < 24 else 0.12), 8.75, 8.86, z + 0.01, z + 0.100, shade(c, 0.80))
            if k % 3 == 0:
                K.b(x + 0.10, x + 0.16, 8.650, 8.655, z - 0.018, z + 0.008, (0.96, 0.84, 0.20, 1.0) if (k + sh) % 2 else WHITE)
    # the cupboards
    K.b(cx - 1.66, cx + 1.66, 8.32, back, 0.0, 0.10, BLACK); K.b(cx - 1.66, cx + 1.66, 8.28, back, 0.10, 0.93, (0.46, 0.45, 0.43, 1.0))
    K.cb(cx - 1.70, cx + 1.70, 8.24, back, 0.93, 0.975, COL_METAL_BLACK, 0.012)
    for i in range(6):
        a = cx - 1.64 + i * 0.548
        K.cb(a, a + 0.532, 8.262, 8.28, 0.13, 0.90, (0.60, 0.59, 0.56, 1.0), 0.008)
        x = a + (0.47 if i % 2 == 0 else 0.062)
        K.tube([(x, 8.262, 0.58), (x, 8.23, 0.60), (x, 8.23, 0.76), (x, 8.262, 0.78)], 0.011, ALU, 6)
    # on the ledge: cartons, a vape case, a box of lighters, a roll of bags, a step stool beside
    t = 0.975
    for i in range(3):
        for j in range(3 - i):
            K.cb(cx - 1.50 + j * 0.30, cx - 1.50 + j * 0.30 + 0.285, 8.52, 8.62, t + i * 0.055, t + 0.053 + i * 0.055, brands[(i + j * 2) % 6], 0.005); K.b(cx - 1.50 + j * 0.30 + 0.04, cx - 1.50 + j * 0.30 + 0.24, 8.517, 8.52, t + 0.015 + i * 0.055, t + 0.038 + i * 0.055, (0.92, 0.92, 0.90, 1.0))
    K.cb(cx - 0.30, cx + 0.50, 8.44, 8.74, t, t + 0.05, DARK, 0.01); K.cb(cx - 0.30, cx + 0.50, 8.70, 8.74, t + 0.05, t + 0.27, DARK, 0.008); K.cb(cx - 0.30, cx + 0.50, 8.46, 8.74, t + 0.27, t + 0.29, DARK, 0.006)
    for r in range(2):
        for q in range(10):
            K.cyl(cx - 0.255 + q * 0.079, 8.50 + r * 0.10, t + 0.105 + r * 0.01, 0.012, 0.13, BRAND_TINTS[(q + r * 3) % 8], n=5)
    K.cyl(cx + 0.78, 8.56, t + 0.06, 0.06, 0.26, (0.90, 0.91, 0.90, 1.0), n=14, axis="X")
    K.cb(cx + 1.10, cx + 1.44, 8.48, 8.74, t, t + 0.22, CARD, 0.01); K.b(cx + 1.23, cx + 1.31, 8.477, 8.48, t, t + 0.22, shade(CARD, 1.25))
    K.done()


# ════════════════════════════════════════════════════════════════
# THE BACK STOCKROOM (draft 8) — through the open door in the north wall
# ════════════════════════════════════════════════════════════════
STOCK_Y1 = 13.6                 # the building's back wall, outside face


def build_stockroom():
    """"the same hum the back-stockroom bulb at the Gas & Go has been making since March"
    (ch 9). Behind the north wall, the width of the building: concrete floor, block walls,
    steel racks of cartons, the walk-in's white wall, the mop sink, the bare bulb, the back
    door to the lot behind the car wash."""
    y0, y1 = 9.10, STOCK_Y1 - 0.20
    make_box = sharp(globals()["make_box"])
    make_box("Stockroom_Floor", (0.0, (y0 + STOCK_Y1) / 2.0, -0.05), (12.2, STOCK_Y1 - y0, 0.10), (0.60, 0.59, 0.56, 1.0))
    make_box("Stockroom_Ceiling", (0.0, (y0 + STOCK_Y1) / 2.0, CEIL_Z + 0.05), (12.2, STOCK_Y1 - y0, 0.10), (0.74, 0.75, 0.74, 1.0))
    grey = (0.80, 0.81, 0.80, 1.0)
    make_box("Stockroom_Wall_W", (-6.0, (y0 + STOCK_Y1) / 2.0, CEIL_Z / 2.0), (0.20, STOCK_Y1 - y0, CEIL_Z), grey)
    make_box("Stockroom_Wall_N", (0.0, STOCK_Y1 - 0.10, CEIL_Z / 2.0), (12.2, 0.20, CEIL_Z), grey)
    make_box("Stockroom_Wall_E", (6.0, (y0 + STOCK_Y1) / 2.0, CEIL_Z / 2.0), (0.20, STOCK_Y1 - y0, CEIL_Z), grey)
    K = Kit("Stockroom_Fittings")
    # block courses, faint; ceiling joists; stains on the concrete
    for z in (0.61, 1.22, 1.83, 2.44, 3.05):
        K.b(-5.9, 5.9, y1 - 0.008, y1, z - 0.012, z + 0.012, shade(grey, 0.86))
        K.b(5.892, 5.9, y0, y1, z - 0.012, z + 0.012, shade(grey, 0.86))
    for i in range(10):
        K.b(-5.4 + i * 1.2 - 0.05, -5.4 + i * 1.2 + 0.05, y0, y1, CEIL_Z - 0.18, CEIL_Z, (0.62, 0.62, 0.60, 1.0))
    for i, (x, y, r) in enumerate(((-1.8, 10.3, 0.45), (0.6, 11.5, 0.5), (3.6, 11.0, 0.4), (-3.0, 12.0, 0.35))):
        K.stain(x, y, r, (0.52, 0.51, 0.49, 1.0), seed=20 + i)
    # the frame and the door, swung in against the wall
    fr = (0.36, 0.40, 0.46, 1.0)
    for x in (STOCK_X - 0.5, STOCK_X + 0.5):
        K.cb(x - 0.05, x + 0.05, 8.86, 9.14, 0.0, 2.20, fr, 0.008)
    K.b(STOCK_X - 0.45, STOCK_X + 0.45, 8.864, 9.136, 2.12, 2.20, fr)
    K.b(STOCK_X - 0.5, STOCK_X + 0.5, 8.90, 9.10, 0.0, 0.012, (0.62, 0.63, 0.64, 1.0))
    a = math.radians(98)
    hx, hy = STOCK_X - 0.47, 9.17
    K.at(hx, hy, a)
    K.cb(0.0, 0.92, -0.045, 0.0, 0.010, 2.08, (0.52, 0.57, 0.63, 1.0), 0.008)
    K.b(0.05, 0.87, -0.052, 0.007, 0.05, 0.32, (0.74, 0.75, 0.76, 1.0))
    K.b(0.30, 0.62, -0.050, 0.005, 1.35, 1.85, (0.30, 0.34, 0.38, 1.0))
    K.tube([(0.84, -0.05, 1.02), (0.84, -0.11, 1.02), (0.72, -0.11, 1.02)], 0.015, (0.74, 0.75, 0.76, 1.0), 8)
    K.at()
    # the bulb on its cord
    K.cyl(-1.55, 11.25, CEIL_Z - 0.02, 0.055, 0.05, (0.90, 0.90, 0.88, 1.0), n=10)
    K.tube([(-1.55, 11.25, CEIL_Z - 0.02), (-1.55, 11.25, 2.52)], 0.014, BLACK, 6)
    K.cyl(-1.55, 11.25, 2.47, 0.032, 0.11, (0.90, 0.89, 0.84, 1.0), n=10)
    K.blob(-1.55, 11.25, 2.36, 0.062, (1.0, 0.95, 0.76, 1.0), squash=1.15, noise=0.0, rings=8, seg=12)
    # the racks: north wall, two bays; the back of the shop's wall, one
    rng = [0]

    def carton(x0, x1, yb, yf, z, h, c, sgn):
        K.b(x0, x1, yb, yf, z, z + h, c)
        m = (x0 + x1) / 2.0
        f = yf + sgn * 0.002
        K.b(m - 0.03, m + 0.03, min(yf, f), max(yf, f), z, z + h, shade(c, 1.22))
        K.b(x0 + 0.05, m - 0.06, min(yf, yf + sgn * 0.003), max(yf, yf + sgn * 0.003), z + h * 0.45, z + h * 0.80, (0.90, 0.90, 0.86, 1.0) if rng[0] % 3 else NAVY)

    def rack(x0, x1, back, front, tag):
        steel = (0.46, 0.50, 0.56, 1.0)
        sgn = 1 if front > back else -1
        for x in (x0, x1):
            for y in (back + sgn * 0.03, front - sgn * 0.03):
                K.b(x - 0.022, x + 0.022, y - 0.022, y + 0.022, 0.0, 2.25, steel)
        for i, z in enumerate((0.14, 0.78, 1.40, 2.02)):
            K.b(x0, x1, min(back, front) + 0.02, max(back, front) - 0.02, z, z + 0.035, shade(steel, 1.15))
            K.b(x0, x1, front - sgn * 0.03, front, z - 0.03, z + 0.04, steel)
            u = x0 + 0.05
            while u < x1 - 0.34:
                rng[0] += 1
                h = _G._h01g(rng[0], 7, 2)
                w = 0.30 + 0.22 * h
                if u + w > x1 - 0.04:
                    break
                if h < 0.88:
                    c = (CARD, shade(CARD, 0.88), shade(CARD, 1.12), (0.78, 0.80, 0.82, 1.0), (0.30, 0.42, 0.62, 1.0))[rng[0] % 5]
                    carton(u, u + w - 0.03, back + sgn * 0.05, front - sgn * (0.04 + 0.08 * _G._h01g(rng[0], 1, 9)), z + 0.035, 0.30 + 0.22 * _G._h01g(rng[0], 4, 4), c, sgn)
                u += w
    rack(-3.35, -1.15, y1 - 0.02, y1 - 0.62, "A")
    rack(-1.05, 1.15, y1 - 0.02, y1 - 0.62, "B")
    # the walk-in cooler at the west end: white insulated wall, its heavy door and strap hinges
    K.b(-5.9, -3.62, y0, y1, 0.0, 2.55, (0.88, 0.90, 0.90, 1.0))
    for y in (9.7, 10.9, 12.1, 13.2):
        K.b(-3.62, -3.612, y - 0.012, y + 0.012, 0.0, 2.55, (0.72, 0.75, 0.76, 1.0))
    K.cb(-3.62, -3.52, 11.15, 12.05, 0.10, 2.10, (0.80, 0.83, 0.84, 1.0), 0.02)
    for z in (0.45, 1.75):
        K.cb(-3.52, -3.48, 11.55, 12.12, z - 0.04, z + 0.04, (0.62, 0.64, 0.66, 1.0), 0.01)
    K.tube([(-3.52, 11.28, 0.95), (-3.42, 11.28, 1.00), (-3.42, 11.28, 1.32), (-3.52, 11.28, 1.37)], 0.02, (0.62, 0.64, 0.66, 1.0), 8)
    K.cb(-3.62, -3.56, 10.82, 10.98, 1.45, 1.60, DARK, 0.01)
    # soda cases on the floor, a hand truck, the mop bucket, the electric panel, the back door
    for i in range(3):
        for j in range(2 if i < 2 else 1):
            for k in range(2):
                K.cb(-0.75 + k * 0.42, -0.75 + k * 0.42 + 0.40, 9.35 + j * 0.30, 9.35 + j * 0.30 + 0.28, i * 0.24, i * 0.24 + 0.23,
                     ((0.72, 0.16, 0.14, 1.0), (0.20, 0.40, 0.66, 1.0), (0.24, 0.52, 0.30, 1.0))[(i + j + k) % 3], 0.012)
    K.at(0.62, 9.40, 0.15)
    for x in (-0.16, 0.16):
        K.tube([(x, 0.0, 0.10), (x, -0.16, 1.20), (x * 0.7, -0.30, 1.28)], 0.018, (0.72, 0.20, 0.14, 1.0), 6)
        K.cyl(x * 1.35, 0.03, 0.12, 0.12, 0.05, BLACK, n=12, axis="X")
    for z in (0.35, 0.72, 1.05):
        K.b(-0.16, 0.16, -0.01 - 0.145 * z - 0.015, -0.01 - 0.145 * z + 0.015, z - 0.02, z + 0.02, (0.72, 0.20, 0.14, 1.0))
    K.b(-0.20, 0.20, 0.02, 0.26, 0.02, 0.035, (0.60, 0.62, 0.64, 1.0))
    K.at()
    K.lathe(-3.10, 9.62, 0.08, [(0.0, 0.0), (0.17, 0.0), (0.21, 0.30), (0.19, 0.30), (0.16, 0.06), (0.0, 0.06)], (0.90, 0.72, 0.18, 1.0), n=14)
    for q in range(4):
        K.cyl(-3.10 + 0.14 * math.cos(q * 1.571 + 0.8), 9.62 + 0.14 * math.sin(q * 1.571 + 0.8), 0.042, 0.042, 0.05, BLACK, n=8, axis="X")
    K.tube([(-3.05, 9.60, 0.20), (-3.24, 9.20, 1.60)], 0.016, (0.70, 0.56, 0.36, 1.0), 6)
    K.b(4.50, 5.05, y1 - 0.10, y1, 1.10, 2.00, (0.56, 0.59, 0.62, 1.0))
    K.b(4.53, 5.02, y1 - 0.108, y1 - 0.10, 1.13, 1.97, (0.64, 0.67, 0.69, 1.0))
    for x in (4.62, 4.90):
        K.tube([(x, y1 - 0.05, 2.00), (x, y1 - 0.05, CEIL_Z - 0.18)], 0.02, (0.72, 0.73, 0.74, 1.0), 6)
    K.cb(5.83, 5.90, 11.42, 12.48, 0.0, 2.22, fr, 0.008)
    K.cb(5.80, 5.85, 11.52, 12.38, 0.02, 2.12, (0.52, 0.57, 0.63, 1.0), 0.008)
    K.cb(5.71, 5.80, 11.56, 12.34, 0.98, 1.08, (0.70, 0.71, 0.72, 1.0), 0.012)
    K.done()


# ════════════════════════════════════════════════════════════════
# THE STAFF NOOK (draft 8) — a wall round the lockers that stood in the shop
# ════════════════════════════════════════════════════════════════
def build_staff_nook():
    """Two stub walls round the staff lockers (they stood open in the shop): the east one with a
    wide cased opening on the bench and #4. A coat on its hook, a shelf, a waste bin."""
    wall = COL_WALL_WHITE
    y0, y1 = 5.30, 8.90
    make_box = sharp(globals()["make_box"])
    make_box("Nook_Wall_S", (-4.955, y0, CEIL_Z / 2.0), (1.89, 0.12, CEIL_Z), wall)
    make_box("Nook_Wall_E_A", (-3.95, (y0 + 0.06 + 6.10) / 2.0, CEIL_Z / 2.0), (0.12, 6.10 - y0 - 0.06, CEIL_Z), wall)
    make_box("Nook_Wall_E_B", (-3.95, (7.90 + y1) / 2.0, CEIL_Z / 2.0), (0.12, y1 - 7.90, CEIL_Z), wall)
    make_box("Nook_Wall_E_Head", (-3.95, 7.00, (2.35 + CEIL_Z) / 2.0), (0.12, 1.80, CEIL_Z - 2.35), wall)
    make_box("Nook_Wall_Corner", (-3.95, y0, CEIL_Z / 2.0), (0.12, 0.12, CEIL_Z), wall)
    K = Kit("Nook_Trim")
    fr = (0.36, 0.40, 0.46, 1.0)
    for y in (6.10, 7.90):
        K.cb(-4.03, -3.87, y - 0.05, y + 0.05, 0.0, 2.40, fr, 0.008)
    K.b(-4.026, -3.874, 6.15, 7.85, 2.32, 2.40, fr)
    pan = (0.80, 0.82, 0.83, 1.0)
    for a, b in ((y0 - 0.06, 6.05), (7.95, y1)):
        for x, d in ((-3.89, 1), (-4.01, -1)):
            if d < 0: a = max(a, y0 + 0.06)
            K.b(x, x + d * 0.030, a, b, 0.0, 0.15, COL_METAL_BLACK)
            K.b(x, x + d * 0.018, a, b, 0.15, 1.10, pan)
            K.b(x, x + d * 0.030, a, b, 1.10, 1.20, NAVY)
    K.b(-5.88, -3.89, y0 - 0.09, y0 - 0.06, 0.0, 0.15, COL_METAL_BLACK)
    K.b(-5.88, -3.89, y0 - 0.078, y0 - 0.06, 0.15, 1.10, pan)
    K.b(-5.88, -3.89, y0 - 0.09, y0 - 0.06, 1.10, 1.20, NAVY)
    # the shop face: the extinguisher in its red box
    red = (0.74, 0.14, 0.11, 1.0)
    K.b(-3.89, -3.87, 5.52, 5.86, 1.30, 2.02, (0.86, 0.87, 0.87, 1.0))
    for a in ((5.52, 5.86, 1.30, 1.35), (5.52, 5.86, 1.97, 2.02), (5.52, 5.56, 1.35, 1.97), (5.82, 5.86, 1.35, 1.97)):
        K.b(-3.89, -3.72, *a, red)
    K.lathe(-3.79, 5.69, 1.36, [(0.0, 0.0), (0.062, 0.0), (0.062, 0.34), (0.030, 0.42), (0.030, 0.46), (0.0, 0.46)], (0.78, 0.15, 0.12, 1.0), n=12)
    K.cb(-3.83, -3.72, 5.665, 5.715, 1.80, 1.85, DARK, 0.005); K.tube([(-3.79, 5.71, 1.82), (-3.77, 5.78, 1.72), (-3.77, 5.785, 1.48)], 0.013, BLACK, 6)
    # the coffee end of the wall: a framed board of drinks without words, the cups' dispenser under it
    Y = y0 - 0.06
    K.b(-5.55, -4.25, Y - 0.05, Y, 1.62, 2.52, (0.30, 0.33, 0.38, 1.0))
    for q, c in enumerate(((0.86, 0.72, 0.50, 1.0), (0.42, 0.56, 0.72, 1.0), (0.72, 0.40, 0.30, 1.0))):
        x = -5.49 + q * 0.42
        K.b(x, x + 0.38, Y - 0.062, Y - 0.05, 1.68, 2.46, c); K.b(x + 0.05, x + 0.33, Y - 0.070, Y - 0.062, 2.26, 2.38, (0.95, 0.95, 0.92, 1.0))
        K.raw([(x + 0.19 + sx * w, Y - d, z) for d in (0.062, 0.076) for sx, w, z in ((-1, 0.075, 1.80), (1, 0.075, 1.80), (1, 0.105, 2.12), (-1, 0.105, 2.12))], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], shade(c, 0.55))
    for q in range(3):
        K.cyl(-4.18 + q * 0.11, Y - 0.07, 1.50, 0.048, 0.46, (0.78, 0.80, 0.82, 1.0), n=12); K.lathe(-4.18 + q * 0.11, Y - 0.07, 1.17, [(0.0, 0.0), (0.034, 0.0), (0.043, 0.10), (0.0, 0.10)], WHITE, n=12)
    # hooks and a shelf over the bench side (the inner face of the east wall)
    K.b(-4.05, -4.01, 8.02, 8.78, 1.66, 1.76, (0.56, 0.42, 0.28, 1.0))
    for y in (8.14, 8.40, 8.66):
        K.tube([(-4.05, y, 1.72), (-4.12, y, 1.70), (-4.13, y, 1.76)], 0.013, (0.72, 0.73, 0.74, 1.0), 6)
    # on the lockers: a box, a cap, a folded cloth
    K.cb(-5.80, -5.44, 5.52, 5.90, 1.90, 2.12, CARD, 0.01)
    K.lathe(-5.62, 6.80, 1.90, [(0.0, 0.0), (0.10, 0.0), (0.095, 0.07), (0.05, 0.11), (0.0, 0.115)], NAVY, n=12)
    K.cb(-5.54, -5.40, 6.72, 6.88, 1.90, 1.915, NAVY, 0.005)
    K.cb(-5.82, -5.46, 8.24, 8.62, 1.90, 2.00, (0.70, 0.72, 0.74, 1.0), 0.03)
    # a bin, boots under the bench
    K.lathe(-4.30, 5.62, 0.0, [(0.0, 0.0), (0.13, 0.0), (0.17, 0.40), (0.155, 0.40), (0.12, 0.03), (0.0, 0.03)], (0.30, 0.33, 0.38, 1.0), n=14)
    for dy in (0.0, 0.14):
        K.cb(-5.12, -4.84, 7.40 + dy, 7.50 + dy, 0.0, 0.09, (0.30, 0.22, 0.16, 1.0), 0.02)
        K.cb(-5.12, -5.00, 7.40 + dy, 7.50 + dy, 0.08, 0.22, (0.30, 0.22, 0.16, 1.0), 0.02)
    # the navy jacket, on the middle hook: shoulders, body, two sleeves
    jx, jy = -4.12, 8.40
    K.raw(*_coat(jx, jy, 1.70), NAVY)
    for s in (-1, 1):
        K.tube([(jx - 0.02, jy + s * 0.17, 1.60), (jx - 0.05, jy + s * 0.24, 1.34), (jx - 0.04, jy + s * 0.22, 1.06)], 0.055, shade(NAVY, 0.92), 8)
    K.done()


def _coat(x, y, z):
    """a hung jacket's body: rings from the collar to the hem, deeper than flat"""
    rows = ((0.0, 0.05, 0.03), (-0.05, 0.14, 0.045), (-0.12, 0.21, 0.06), (-0.40, 0.20, 0.075), (-0.72, 0.23, 0.085))
    n, V, F = 12, [], []
    for dz, w, d in rows:
        for i in range(n):
            a = math.tau * i / n
            V.append((x - 0.03 + math.cos(a) * d, y + math.sin(a) * w * (1.0 + (0.06 if i % 2 else 0.0)), z + dz))
    for j in range(len(rows) - 1):
        for i in range(n):
            F.append([(j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n, j * n + i])
    F += [list(range(n)), [(len(rows) - 1) * n + i for i in range(n)][::-1]]
    return V, F


# ════════════════════════════════════════════════════════════════
# WHAT FILLS THE FLOOR (draft 8)
# ════════════════════════════════════════════════════════════════
def build_floor_fill():
    """North of the aisle and by the front windows the floor was bare: an ice cream chest with
    its glass lids, a stand of soda cases, a bin of bagged snacks, water and washer jugs under
    the west window, a basket stack."""
    # the ice cream chest: a real open box, wares inside, glass lids over
    K = Kit("Novelty_Cooler")
    x0, x1, y0, y1 = 0.45, 2.05, 5.98, 6.72
    body, lip = (0.90, 0.92, 0.93, 1.0), (0.62, 0.65, 0.68, 1.0)
    K.b(x0 + 0.05, x1 - 0.05, y0 + 0.05, y1 - 0.05, 0.0, 0.10, BLACK)
    K.cb(x0, x1, y0, y1, 0.10, 0.46, body, 0.02)
    for a in ((x0, x1, y0, y0 + 0.06), (x0, x1, y1 - 0.06, y1), (x0, x0 + 0.06, y0 + 0.06, y1 - 0.06), (x1 - 0.06, x1, y0 + 0.06, y1 - 0.06)):
        K.b(*a, 0.46, 0.86, body)
    for a in ((x0 - 0.02, x1 + 0.02, y0 - 0.02, y0 + 0.07), (x0 - 0.02, x1 + 0.02, y1 - 0.07, y1 + 0.02), (x0 - 0.02, x0 + 0.07, y0, y1), (x1 - 0.07, x1 + 0.02, y0, y1)):
        K.cb(*a, 0.86, 0.92, lip, 0.012)
    K.cb((x0 + x1) / 2 - 0.02, (x0 + x1) / 2 + 0.02, y0 + 0.07, y1 - 0.07, 0.875, 0.925, lip, 0.008)
    for y, s in ((y0, -1), (y1, 1)):                                    # a printed swoosh on both long sides, no words
        for q, c in enumerate((NAVY, (0.36, 0.60, 0.84, 1.0), (0.94, 0.62, 0.66, 1.0))):
            K.prism((x0 + x1) / 2, y + s * 0.004, 0.0, [(-0.70, 0.20 + q * 0.13), (0.0, 0.24 + q * 0.15), (0.70, 0.30 + q * 0.17), (0.70, 0.40 + q * 0.17), (0.0, 0.33 + q * 0.15), (-0.70, 0.26 + q * 0.13)], 0.008, c, axis="Y")
    for i in range(6):
        for j in range(3):
            c = BRAND_TINTS[(i * 2 + j * 5) % 8]
            for k in range(2):
                K.cb(x0 + 0.10 + i * 0.235, x0 + 0.10 + i * 0.235 + 0.20, y0 + 0.09 + j * 0.19, y0 + 0.09 + j * 0.19 + 0.17, 0.46 + k * 0.12, 0.57 + k * 0.12, c if k else shade(c, 0.85), 0.0)
    K.done()
    G = Kit("Novelty_Cooler_Glass")
    G.b(x0 + 0.07, x1 - 0.07, y0 + 0.07, y1 - 0.07, 0.888, 0.900, CLEAR)
    G.done()
    # soda cases, stacked like a wall of bricks, two layers opened
    K = Kit("Soda_Case_Stand")
    cx, cy = -2.35, 6.35
    K.b(cx - 0.52, cx + 0.52, cy - 0.44, cy + 0.44, 0.0, 0.10, (0.56, 0.42, 0.28, 1.0))
    red, blu, grn = (0.74, 0.15, 0.13, 1.0), (0.20, 0.36, 0.64, 1.0), (0.22, 0.52, 0.30, 1.0)
    for i in range(5):
        for a in range(2 if i % 2 else 3):
            for b_ in range(3 if i % 2 else 2):
                if i == 4 and a + b_ > 1: continue
                w, d = (0.50, 0.28) if i % 2 else (0.33, 0.42)
                X, Y = cx - 0.50 + a * w, cy - 0.42 + b_ * d
                c = (red, blu, red, grn, blu)[(i + b_) % 5]
                K.cb(X, X + w - 0.008, Y, Y + d - 0.008, 0.10 + i * 0.17, 0.10 + i * 0.17 + 0.166, c, 0.0)
                for (p, q, r, s) in ((X + 0.05, X + w - 0.06, Y - 0.002, Y), (X + 0.05, X + w - 0.06, Y + d - 0.008, Y + d - 0.006)):
                    K.b(p, q, r, s, 0.15 + i * 0.17, 0.22 + i * 0.17, (0.94, 0.94, 0.92, 1.0))
                for (p, q) in ((X - 0.002, X), (X + w - 0.008, X + w - 0.006)):
                    K.b(p, q, Y + 0.05, Y + d - 0.06, 0.15 + i * 0.17, 0.22 + i * 0.17, (0.94, 0.94, 0.92, 1.0))
    K.done()
    # the snack bin
    K = Kit("Snack_Dump_Bin")
    bx_, by_ = -3.05, 2.05
    K.lathe(bx_, by_, 0.0, [(0.0, 0.0), (0.30, 0.0), (0.30, 0.04), (0.27, 0.06), (0.33, 0.78), (0.35, 0.80), (0.35, 0.84), (0.31, 0.84), (0.29, 0.62), (0.0, 0.62)], NAVY, n=16)
    K.lathe(bx_, by_, 0.30, [(0.294, 0.0), (0.311, 0.16), (0.316, 0.16), (0.299, 0.0)], (0.94, 0.80, 0.20, 1.0), n=20)
    for i in range(16):
        a, q = i * 2.399, 0.25 * math.sqrt((i + 0.5) / 16.0)
        c = BRAND_TINTS[(i * 3) % 8]
        K.at(bx_ + math.cos(a) * q, by_ + math.sin(a) * q, a)
        K.rb((0.0, 0.0, 0.70 + 0.12 * (1.0 - q / 0.25) + 0.02 * (i % 3)), (0.19, 0.14, 0.06), c, pitch=0.35 * (1 if i % 2 else -1), roll=0.25)
        K.rb((0.0, 0.0, 0.735 + 0.12 * (1.0 - q / 0.25) + 0.02 * (i % 3)), (0.11, 0.08, 0.012), BAND_TINTS[i % 4], pitch=0.35 * (1 if i % 2 else -1), roll=0.25)
    K.at()
    K.done()
    # under the west window: shrink-wrapped water, blue washer jugs, a low rack of road things
    K = Kit("Window_Ledge_Stock")
    for i in range(3):
        for j in range(2):
            X = -5.50 + i * 0.44
            K.cb(X, X + 0.42, 0.34, 0.62, j * 0.24, j * 0.24 + 0.23, (0.72, 0.83, 0.92, 1.0), 0.02)
            K.b(X + 0.06, X + 0.36, 0.62, 0.624, j * 0.24 + 0.06, j * 0.24 + 0.16, (0.20, 0.40, 0.70, 1.0))
            for q in range(5 if j else 0):
                for r in range(3):
                    K.cyl(X + 0.055 + q * 0.078, 0.385 + r * 0.09, j * 0.24 + 0.232, 0.016, 0.018, (0.92, 0.95, 0.97, 1.0), n=6)
    for i in range(5):
        for j in range(2):
            X = -4.02 + i * 0.20
            Y = 0.36 + j * 0.16
            K.cb(X, X + 0.17, Y, Y + 0.12, 0.0, 0.25, (0.22, 0.46, 0.86, 1.0), 0.025)
            K.cyl(X + 0.05, Y + 0.06, 0.275, 0.022, 0.05, (0.94, 0.94, 0.92, 1.0), n=8)
            K.tube([(X + 0.08, Y + 0.06, 0.245), (X + 0.10, Y + 0.06, 0.30), (X + 0.15, Y + 0.06, 0.28), (X + 0.155, Y + 0.06, 0.23)], 0.013, (0.22, 0.46, 0.86, 1.0), 6)
            K.b(X + 0.02, X + 0.15, Y + 0.12, Y + 0.123, 0.05, 0.17, (0.94, 0.94, 0.90, 1.0))
    # shopping baskets, nested, by the door
    for i in range(7):
        z = 0.02 + i * 0.045
        for a in ((-2.42, -1.98, 0.40, 0.425), (-2.42, -1.98, 0.675, 0.70), (-2.42, -2.395, 0.425, 0.675), (-2.005, -1.98, 0.425, 0.675)):
            K.b(*a, z, z + 0.20, NAVY if i % 2 else shade(NAVY, 1.2))
        K.b(-2.395, -2.005, 0.425, 0.675, z, z + 0.012, NAVY)
    K.tube([(-2.40, 0.55, 0.49), (-2.40, 0.62, 0.56), (-2.20, 0.66, 0.60), (-2.00, 0.62, 0.56), (-2.00, 0.55, 0.49)], 0.013, DARK, 6)
    K.done()
    # the aisle's two ends (bare steel before): pegged goods in rows under a navy head
    K = Kit("Aisle_End_Dress")
    ay = 4.0
    for x, s in ((1.74, 1), (-3.34, -1)):
        f = lambda d0, d1, a, b, z0, z1, c: K.b(min(x + s * d0, x + s * d1), max(x + s * d0, x + s * d1), a, b, z0, z1, c)
        f(0.0, 0.02, ay - 0.38, ay + 0.38, 0.12, 1.78, (0.80, 0.82, 0.83, 1.0)); f(0.0, 0.05, ay - 0.40, ay + 0.40, 1.80, 2.02, NAVY); f(0.05, 0.056, ay - 0.30, ay + 0.30, 1.86, 1.96, WHITE)
        for r, z in enumerate((1.46, 1.12, 0.78) if s > 0 else (1.46, 1.12, 0.78, 0.44)):
            for q in range(4):
                yy, c = ay - 0.285 + q * 0.19, BRAND_TINTS[(r * 3 + q * 2 + (1 if s > 0 else 4)) % 8]
                f(0.02, 0.095, yy - 0.075, yy + 0.075, z - 0.02, z + 0.21, c); f(0.095, 0.099, yy - 0.055, yy + 0.055, z + 0.02, z + 0.10, BAND_TINTS[(r + q) % 4]); f(0.02, 0.12, yy - 0.011, yy + 0.011, z + 0.225, z + 0.247, ALU)
    K.done()


# ════════════════════════════════════════════════════════════════
# OUTSIDE (draft 8) — the whole block, closed to the horizon all the way round
# ════════════════════════════════════════════════════════════════
SY = -5.0                       # Gallatin and all past it stand 5 m farther off than in draft 7: a car can turn before the pumps
LOT_W, LOT_E, LOT_N, LOT_S = -20.5, 34.0, 14.6, -18.45
FIFTH_X, FIFTH_HW = -29.0, 5.8  # Fifth crosses Gallatin at the lot's west corner
GAL_Y, GAL_HW = -27.0, 6.5
FRIDGE_X = -3.30


def build_ground_2026_12():
    """One ground under everything, then what lies on it. The lot was four slabs with gaps
    between them: a hole ran along the whole front, right outside the glass door."""
    make_box("Ground_Base", (0.0, -10.0, -0.20), (420.0, 420.0, 0.30), GRASS)                     # top -0.05: nothing under a window is void
    make_box("Lot_Asphalt", ((LOT_W + LOT_E) / 2.0, (LOT_S - 0.10) / 2.0, -0.05), (LOT_E - LOT_W, -LOT_S - 0.10, 0.10), ASPH)
    make_box("Lot_Apron", ((6.1 + LOT_E) / 2.0, (LOT_N - 0.10) / 2.0, -0.05), (LOT_E - 6.1, LOT_N + 0.10, 0.10), ASPH)         # the drive round the wash, the back lot
    make_box("Lot_Side_W", ((LOT_W - 6.1) / 2.0, (LOT_N - 0.10) / 2.0, -0.05), (-6.1 - LOT_W, LOT_N + 0.10, 0.10), ASPH)
    make_box("Lot_Behind", (0.0, (STOCK_Y1 + LOT_N) / 2.0, -0.05), (12.2, LOT_N - STOCK_Y1, 0.10), CONC_D)
    K = Kit("Lot_Marks")
    # the walk along the storefront, flush, scored; a painted edge
    K.b(-6.1, 6.1, -1.52, -0.10, 0.0, 0.014, CONC)
    for i in range(1, 9):
        K.b(-6.1 + i * 1.356 - 0.012, -6.1 + i * 1.356 + 0.012, -1.52, -0.10, 0.014, 0.017, shade(CONC, 0.78))
    K.b(-6.1, 6.1, -1.56, -1.44, 0.0, 0.020, YELLOW)
    # the concrete pad under the canopy, its joints, the drips where cars stand
    K.b(-16.9, 3.9, -10.3, -1.60, 0.0, 0.006, (0.60, 0.59, 0.57, 1.0))
    for i in range(1, 6):
        K.b(-16.9 + i * 3.47 - 0.012, -16.9 + i * 3.47 + 0.012, -10.3, -1.60, 0.006, 0.009, (0.46, 0.45, 0.44, 1.0))
    for j in (-4.5, -7.4):
        K.b(-16.9, 3.9, j - 0.012, j + 0.012, 0.006, 0.009, (0.46, 0.45, 0.44, 1.0))
    for i, x in enumerate((-15.6, -11.5, -6.5, -1.5, 2.7)):
        for j, y in enumerate((-4.3, -7.6)):
            K.stain(x + 0.2 * (j - 0.5), y, 0.42 + 0.12 * ((i + j) % 3), (0.53, 0.52, 0.50, 1.0), z=0.009, seed=i * 3 + j, sx=0.8, sy=1.4)
    # the tanks' fill lids, manholes, crack seal, tyre-dark lanes, patches
    for i, c in enumerate(((0.74, 0.16, 0.12, 1.0), (0.20, 0.36, 0.64, 1.0), (0.88, 0.70, 0.20, 1.0), (0.90, 0.90, 0.88, 1.0))):
        K.cyl(-13.5 + i * 1.3, -14.2, 0.006, 0.30, 0.016, (0.56, 0.56, 0.55, 1.0), n=16); K.cyl(-13.5 + i * 1.3, -14.2, 0.012, 0.19, 0.016, c, n=14)
    for x, y in ((3.0, -15.6), (27.5, -3.0), (19.0, 9.2)):
        K.cyl(x, y, 0.004, 0.36, 0.014, (0.36, 0.36, 0.37, 1.0), n=16)
    for i, (x, y, w, l, a) in enumerate(((-6.0, -13.4, 3.2, 1.9, 0.1), (11.0, -14.8, 2.6, 3.4, 0.0), (29.0, 3.0, 2.4, 3.6, 0.2), (16.0, 8.6, 4.0, 2.2, -0.1), (-13.0, 6.0, 3.6, 2.4, 0.15), (-17.5, -4.0, 2.2, 3.4, 0.0))):
        c, s = math.cos(a), math.sin(a)
        K.flat([(x + u * w / 2 * c - v * l / 2 * s, y + u * w / 2 * s + v * l / 2 * c) for u, v in ((-1, -1), (1, -0.9), (0.95, 1), (-1, 0.95))], 0.0, 0.004, shade(ASPH, 0.82 if i % 2 else 1.14))
    rnd = [(-19.0, -12.0, 9.0, 0.25), (-4.0, -16.0, 12.0, -0.1), (9.0, -11.5, 9.0, 0.35), (24.5, -14.0, 7.0, 1.2), (25.5, 1.0, 9.0, 1.45), (12.0, 9.8, 12.0, 0.08), (22.0, 6.4, 8.0, 0.5), (-14.5, 2.0, 9.0, 1.3), (-10.5, 9.5, 8.0, 0.4)]
    for i, (x, y, L, a) in enumerate(rnd):                                   # cracks sealed with tar: wide enough to be seen
        pts = []
        for q in range(6):
            t = q / 5.0
            o = 0.35 * (_G._h01g(i, q, 6) - 0.5)
            pts.append((x + math.cos(a) * L * t - math.sin(a) * o, y + math.sin(a) * L * t + math.cos(a) * o))
        for p, q in zip(pts, pts[1:]):
            d = math.atan2(q[1] - p[1], q[0] - p[0]); nx, ny = -math.sin(d) * 0.035, math.cos(d) * 0.035
            K.flat([(p[0] - nx, p[1] - ny), (q[0] - nx, q[1] - ny), (q[0] + nx, q[1] + ny), (p[0] + nx, p[1] + ny)], 0.0, 0.005, (0.13, 0.13, 0.14, 1.0))

    def arrow(x, y, a, L=2.2, w=0.16, turn=0.0):
        c, s = math.cos(a), math.sin(a)
        h = L / 2 - 0.7
        K.flat([(x + u * c - v * s, y + u * s + v * c) for u, v in ((-L / 2, -w / 2), (h, -w / 2), (h, -0.38), (L / 2, 0.0), (h, 0.38), (h, w / 2), (-L / 2, w / 2))], 0.0, 0.006, PAINT)
    for x, y, a in ((-13.0, -16.2, math.pi / 2), (6.6, -15.0, math.pi / 2), (5.2, -9.4, math.pi / 2), (24.6, -4.3, 0.0), (28.6, -10.0, -math.pi / 2), (30.6, 2.5, math.pi / 2), (24.0, 9.0, math.pi), (14.0, -15.4, math.pi), (-6.0, -12.6, math.pi)):
        arrow(x, y, a)
    # stalls: west of the store, and on the back lot along the wash's north wall
    for i in range(6):
        K.b(-13.2, -8.0, -0.8 + i * 2.75 - 0.05, -0.8 + i * 2.75 + 0.05, 0.0, 0.006, PAINT)
    for i in range(5):
        K.cb(-8.35, -8.15, 0.0 + i * 2.75, 1.7 + i * 2.75, 0.0, 0.13, CONC, 0.04)
    K.b(-8.0, -6.1, -1.0, LOT_N - 1.0, 0.0, 0.10, (0.72, 0.70, 0.66, 1.0))                        # the walk down the store's west side
    for i in range(6):
        K.b(7.2 + i * 2.8 - 0.05, 7.2 + i * 2.8 + 0.05, -2.05, 4.6, 0.006, 0.011, PAINT)
        if i < 5:
            K.cb(7.2 + i * 2.8 + 0.55, 7.2 + i * 2.8 + 2.25, -1.68, -1.50, 0.0, 0.13, CONC, 0.04)
            K.stain(8.6 + i * 2.8 + 0.1, 2.6 - 0.3 * (i % 2), 0.38 + 0.1 * (i % 3), (0.46, 0.46, 0.45, 1.0), z=0.007, seed=50 + i, sy=1.5)
    # the wash's lane: a painted channel into its mouth, a grated drain
    for y in (-2.75, -5.85):
        K.b(4.9, 9.5, y - 0.05, y + 0.05, 0.0, 0.006, YELLOW)
    K.b(9.0, 9.42, -5.9, -2.7, 0.0, 0.010, (0.30, 0.30, 0.31, 1.0))
    for i in range(12):
        K.b(9.03, 9.39, -5.84 + i * 0.26, -5.84 + i * 0.26 + 0.12, 0.010, 0.014, (0.56, 0.57, 0.58, 1.0))
    K.done()
    # the pad of the back lot keeps its name: it is the stalls' concrete now
    make_box("Backlot_Pad", (13.875, 1.375, -0.019), (15.05, 7.15, 0.05), (0.52, 0.52, 0.51, 1.0))


def build_store_outside():
    """The store from outside: a navy base and band on white block, an overhang on the front with
    its lamps, a parapet with its cap, the machines on the roof, and the side the back lot sees
    (the back door, meters, pipes, the condensers, a lamp)."""
    K = Kit("Store_Body_Outside")
    x0, x1, y0, y1 = -6.1, 6.1, -0.10, STOCK_Y1
    top = 4.25
    wh, coarse = (0.90, 0.90, 0.88, 1.0), (0.80, 0.80, 0.78, 1.0)
    # roof deck and parapet
    K.b(x0 + 0.1, x1 - 0.1, y0 + 0.1, y1 - 0.1, CEIL_Z + 0.10, CEIL_Z + 0.22, (0.66, 0.66, 0.64, 1.0))
    for a in ((x0, x1, y0, y0 + 0.2), (x0, x1, y1 - 0.2, y1), (x0, x0 + 0.2, y0 + 0.2, y1 - 0.2), (x1 - 0.2, x1, y0 + 0.2, y1 - 0.2)):
        K.b(*a, CEIL_Z + 0.10, top, NAVY)
    for a in ((x0 - 0.06, x1 + 0.06, y0 - 0.06, y0 + 0.24), (x0 - 0.06, x1 + 0.06, y1 - 0.24, y1 + 0.06), (x0 - 0.06, x0 + 0.24, y0 + 0.24, y1 - 0.24), (x1 - 0.24, x1 + 0.06, y0 + 0.24, y1 - 0.24)):
        K.cb(*a, top, top + 0.09, (0.86, 0.87, 0.87, 1.0), 0.02)

    # the skins of the west, north and east walls: base, block courses, a pilaster every bay, the band
    def side(P, a, b, holes=()):                       # first one skin over the walls' ends, then what stands on it
        def seg(u0, u1, d, z0, z1, c):
            cuts = sorted((h0, h1) for h0, h1, zt in holes if zt > z0 + 0.02 and h1 > u0 and h0 < u1)
            u = u0
            for h0, h1 in cuts + [(u1, u1)]:
                if h0 - u > 0.01: K.b(*P(u, h0, d), z0, z1, c)
                u = max(u, h1)
        seg(a, b, 0.012, 0.0, CEIL_Z + 0.10, wh); seg(a, b, 0.05, 0.0, 1.10, NAVY); seg(a, b, 0.07, 1.10, 1.18, wh)
        for z in (0.40, 0.80):
            seg(a, b, 0.054, z - 0.012, z + 0.012, NAVY_D)
        for q in range(8):
            z = 1.55 + q * 0.26
            seg(a, b, 0.022, z - 0.010, z + 0.010, coarse)
        seg(a, b, 0.05, CEIL_Z + 0.0, CEIL_Z + 0.10, wh)
        n = max(1, round((b - a) / 3.4))
        for i in range(n + 1):
            u = a + 0.2 + (b - a - 0.4) * i / n
            if not any(h0 - 0.22 < u < h1 + 0.22 for h0, h1, _ in holes):
                K.b(*P(u - 0.2, u + 0.2, 0.09), 0.0, CEIL_Z + 0.02, shade(wh, 0.97))
    side(lambda u, v, d: (x1, x1 + d, u, v), y0, y1, holes=((11.35, 12.55, 2.25),))
    side(lambda u, v, d: (x0 - d, x0, u, v), y0, y1)
    side(lambda u, v, d: (u, v, y1, y1 + d), x0, x1)
    # the front: navy already; a base course under the windows, white pilasters at the ends, the overhang
    for a, b in ((-5.60, -2.80), (2.80, 5.60)):
        K.b(a, b, -0.15, -0.10, 0.0, 0.48, shade(NAVY, 0.80))
    for a, b in ((-6.19, -5.60), (-2.80, -1.62), (1.62, 2.80), (5.60, 6.19)):
        K.cb(a, b, -0.17, -0.10, 0.0, 3.0, shade(NAVY, 1.10), 0.01); K.b(a, b, -0.175, -0.17, 2.62, 2.70, wh)
    K.b(x0, x1, -1.40, -0.10, 3.00, 3.10, (0.86, 0.87, 0.87, 1.0))
    K.b(x0 - 0.05, x1 + 0.05, -1.48, -1.40, 2.94, 3.80, NAVY); K.b(x0 - 0.05, x0 + 0.03, -1.40, -0.10, 2.94, 3.80, NAVY); K.b(x1 - 0.03, x1 + 0.05, -1.40, -0.10, 2.94, 3.80, NAVY)
    K.b(x0, x1, -1.40, -0.10, 3.70, 3.78, (0.70, 0.71, 0.70, 1.0))
    K.b(x0 - 0.06, x1 + 0.06, -1.495, -1.48, 3.04, 3.14, wh); K.cb(x0 - 0.08, x1 + 0.08, -1.52, -1.36, 3.78, 3.86, (0.86, 0.87, 0.87, 1.0), 0.015)
    K.b(-1.8, 1.8, -1.53, -1.48, 3.26, 3.68, wh); K.b(-1.45, 1.45, -1.54, -1.53, 3.36, 3.58, NAVY)          # the sign box over the door, as inside: a navy bar on white
    for x in (-4.8, -2.4, 0.0, 2.4, 4.8):
        K.cyl(x, -0.78, 2.99, 0.13, 0.03, (0.98, 0.96, 0.88, 1.0), n=14); K.cyl(x, -0.78, 2.995, 0.17, 0.02, (0.60, 0.62, 0.64, 1.0), n=14)
    # by the door: the trash bin, a cigarette urn, bollards along the walk
    K.lathe(-2.05, -0.62, 0.014, [(0.0, 0.0), (0.24, 0.0), (0.27, 0.04), (0.27, 0.82), (0.24, 0.90), (0.15, 0.98), (0.0, 0.98)], NAVY, n=16)
    K.b(-2.20, -1.90, -0.905, -0.86, 0.60, 0.76, BLACK)
    K.lathe(-2.62, -0.55, 0.014, [(0.0, 0.0), (0.13, 0.0), (0.13, 0.03), (0.06, 0.08), (0.06, 0.70), (0.13, 0.78), (0.13, 0.84), (0.0, 0.82)], (0.62, 0.62, 0.60, 1.0), n=14)
    for x in (-5.7, -3.4, -1.7, 1.7, 3.5, 5.7):
        K.bollard(x, -1.30, 0.0, 0.085, 1.05, YELLOW if abs(x) > 1.8 else NAVY, n=12); K.cyl(x, -1.30, 0.80, 0.090, 0.09, WHITE, n=12)
    # the propane cage by the west window
    gx0, gx1 = -5.35, -4.05
    K.b(gx0, gx1, -0.88, -0.24, 0.014, 0.10, (0.50, 0.52, 0.55, 1.0)); K.b(gx0, gx1, -0.88, -0.24, 1.28, 1.34, (0.50, 0.52, 0.55, 1.0)); K.b(gx0, gx1, -0.27, -0.24, 0.10, 1.28, (0.44, 0.46, 0.49, 1.0)); K.b(gx0, gx1, -0.86, -0.26, 0.68, 0.71, (0.50, 0.52, 0.55, 1.0))
    for i in range(8):
        K.b(gx0 + i * 0.1814, gx0 + i * 0.1814 + 0.03, -0.88, -0.85, 0.10, 1.28, (0.62, 0.64, 0.67, 1.0))
    for i in range(4):
        for z in (0.10, 0.71):
            K.lathe(gx0 + 0.19 + i * 0.31, -0.56, z, [(0.10, 0.0), (0.135, 0.05), (0.135, 0.30), (0.08, 0.38), (0.08, 0.45)], (0.93, 0.93, 0.92, 1.0), n=8)
    # the roof: two air units on curbs, a vent, a dish of a fan
    for cx, cy in ((-2.6, 5.0), (3.2, 8.6)):
        K.b(cx - 1.0, cx + 1.0, cy - 0.75, cy + 0.75, CEIL_Z + 0.22, CEIL_Z + 0.42, (0.60, 0.60, 0.58, 1.0)); K.cb(cx - 1.05, cx + 1.05, cy - 0.8, cy + 0.8, CEIL_Z + 0.42, CEIL_Z + 1.52, (0.80, 0.80, 0.77, 1.0), 0.03)
        K.cyl(cx - 0.45, cy, CEIL_Z + 1.55, 0.42, 0.10, (0.36, 0.37, 0.38, 1.0), n=16)
        for q in range(6):
            K.b(cx - 0.95, cx + 0.95, cy - 0.815, cy - 0.80, CEIL_Z + 0.55 + q * 0.13, CEIL_Z + 0.60 + q * 0.13, (0.62, 0.62, 0.60, 1.0))
    K.cyl(0.5, 11.6, CEIL_Z + 0.55, 0.16, 0.70, (0.72, 0.73, 0.73, 1.0), n=12)
    # ── the east side, on the back lot ──
    X = 6.1
    fr = (0.36, 0.40, 0.46, 1.0)
    K.cb(X, X + 0.07, 11.42, 11.52, 0.0, 2.22, fr, 0.008); K.cb(X, X + 0.07, 12.38, 12.48, 0.0, 2.22, fr, 0.008); K.b(X, X + 0.066, 11.52, 12.38, 2.12, 2.22, fr)
    K.cb(X - 0.01, X + 0.045, 11.52, 12.38, 0.02, 2.12, (0.46, 0.52, 0.60, 1.0), 0.008); K.b(X + 0.045, X + 0.052, 11.57, 12.33, 0.05, 0.32, (0.70, 0.71, 0.72, 1.0))
    K.tube([(X + 0.045, 11.62, 0.98), (X + 0.10, 11.62, 1.00), (X + 0.10, 11.62, 1.18), (X + 0.045, 11.62, 1.20)], 0.016, (0.74, 0.75, 0.76, 1.0), 8); K.cyl(X + 0.05, 11.62, 1.30, 0.03, 0.02, (0.74, 0.75, 0.76, 1.0), n=10, axis="X")
    K.cb(X, X + 1.35, 11.25, 12.65, 0.0, 0.10, CONC, 0.02)
    K.cb(X, X + 0.20, 11.83, 12.07, 2.44, 2.60, (0.30, 0.32, 0.36, 1.0), 0.015); K.rb((X + 0.13, 11.95, 2.43), (0.16, 0.20, 0.03), (1.0, 0.95, 0.80, 1.0))
    # meters and pipes, clear of the man at the window (they stand under 30 cm out)
    K.cb(X + 0.05, X + 0.22, 9.55, 10.05, 1.15, 1.95, (0.66, 0.68, 0.70, 1.0), 0.015); K.cyl(X + 0.25, 9.80, 1.66, 0.11, 0.10, (0.82, 0.86, 0.88, 1.0), n=14, axis="X"); K.cyl(X + 0.31, 9.80, 1.66, 0.075, 0.02, (0.30, 0.32, 0.34, 1.0), n=14, axis="X")
    K.cb(X + 0.05, X + 0.18, 10.22, 10.60, 1.05, 1.95, (0.60, 0.62, 0.64, 1.0), 0.015)
    K.tube([(X + 0.12, 9.80, 1.95), (X + 0.12, 9.80, CEIL_Z + 0.5), (X + 0.12, 9.80, top + 0.7)], 0.035, (0.72, 0.73, 0.74, 1.0), 8); K.blob(X + 0.12, 9.80, top + 0.74, 0.07, (0.60, 0.61, 0.62, 1.0), noise=0.0, rings=6, seg=10)
    K.tube([(X + 0.12, 10.41, 1.05), (X + 0.12, 10.41, 0.0)], 0.03, (0.72, 0.73, 0.74, 1.0), 8)
    for y in (0.65, 6.9):                                                  # downspouts, their heads and splash blocks
        K.cb(X + 0.02, X + 0.20, y - 0.13, y + 0.13, CEIL_Z + 0.05, CEIL_Z + 0.30, wh, 0.02); K.cb(X + 0.05, X + 0.15, y - 0.055, y + 0.055, 0.16, CEIL_Z + 0.06, wh, 0.012)
        K.rb((X + 0.17, y, 0.13), (0.22, 0.11, 0.10), wh, pitch=0.35); K.cb(X + 0.16, X + 0.72, y - 0.15, y + 0.15, 0.0, 0.05, CONC, 0.015)
    for y in (2.9, 8.6):                                                   # wall lamps
        K.cb(X - 0.01, X + 0.16, y - 0.16, y + 0.16, 2.72, 2.92, (0.30, 0.32, 0.36, 1.0), 0.02); K.rb((X + 0.20, y, 2.74), (0.12, 0.26, 0.03), (0.96, 0.94, 0.84, 1.0), pitch=0.5)
    K.cb(X + 0.05, X + 0.12, 5.35, 5.60, 0.42, 0.62, (0.66, 0.68, 0.70, 1.0), 0.01); K.tube([(X + 0.12, 5.47, 0.50), (X + 0.19, 5.47, 0.50), (X + 0.21, 5.47, 0.42)], 0.018, (0.72, 0.56, 0.30, 1.0), 8)
    # the two condensers on their pads, a run of pipe, milk crates, flattened cartons
    for i, y in enumerate((7.45, 8.35)):
        K.cb(X + 0.30, X + 1.20, y - 0.40, y + 0.40, 0.0, 0.10, CONC, 0.02); K.cb(X + 0.38, X + 1.12, y - 0.34, y + 0.34, 0.10, 0.98, (0.76, 0.76, 0.72, 1.0), 0.04)
        K.cyl(X + 0.75, y, 0.99, 0.29, 0.04, (0.30, 0.31, 0.32, 1.0), n=16); K.cyl(X + 0.75, y, 1.015, 0.07, 0.02, (0.60, 0.61, 0.62, 1.0), n=10)
        for q in range(8):
            K.b(X + 0.374, X + 1.126, y - 0.348, y + 0.348, 0.18 + q * 0.095, 0.205 + q * 0.095, (0.56, 0.56, 0.53, 1.0))
        K.tube([(X + 0.40, y, 0.30), (X + 0.22, y, 0.30), (X + 0.16, y, 0.60), (X + 0.16, y, 1.40), (X + 0.02, y, 1.40)], 0.026, (0.22, 0.22, 0.23, 1.0), 7)
    for i, (dx, dy, dz, c) in enumerate(((0.32, 10.95, 0.0, (0.20, 0.36, 0.62, 1.0)), (0.32, 10.95, 0.29, (0.72, 0.18, 0.14, 1.0)), (0.34, 10.58, 0.0, (0.24, 0.24, 0.26, 1.0)))):
        for a in ((-0.17, 0.17, -0.17, -0.145), (-0.17, 0.17, 0.145, 0.17), (-0.17, -0.145, -0.145, 0.145), (0.145, 0.17, -0.145, 0.145)):
            K.b(X + dx + a[0], X + dx + a[1], dy + a[2], dy + a[3], dz, dz + 0.28, c)
        K.b(X + dx - 0.145, X + dx + 0.145, dy - 0.145, dy + 0.145, dz, dz + 0.03, c)
    for i in range(4):
        K.rb((X + 0.17 + i * 0.03, 13.02, 0.42 + 0.02 * (i % 2)), (0.022, 0.72 - 0.06 * i, 0.84 - 0.05 * i), shade(CARD, 0.92 + 0.07 * i), pitch=0.16)
    K.done()


def build_lot_edges():
    """The lot's edges: kerbed beds with grass, low hedges and live oaks, a board fence on the
    north and the east, the price sign's pylon, lamp standards, vacuums, the dumpsters' pen."""
    K = Kit("Lot_Edge_Beds")
    kerb = (0.72, 0.71, 0.68, 1.0)
    beds = [(LOT_W, LOT_W + 2.2, LOT_S, LOT_N), (LOT_W + 2.2, -17.2, LOT_S, LOT_S + 1.8), (-8.8, 6.8, LOT_S, LOT_S + 1.8), (15.2, 22.8, LOT_S, LOT_S + 1.8),
            (LOT_W + 2.2, -6.1, LOT_N - 1.0, LOT_N), (6.4, 14.4, LOT_N - 1.0, LOT_N), (LOT_E - 1.0, LOT_E, LOT_S, LOT_N)]
    for x0, x1, y0, y1 in beds:
        K.b(x0 + 0.08, x1 - 0.08, y0 + 0.08, y1 - 0.08, 0.0, 0.14, GRASS)
        for a in ((x0, x1, y0, y0 + 0.16), (x0, x1, y1 - 0.16, y1), (x0, x0 + 0.16, y0, y1), (x1 - 0.16, x1, y0, y1)):
            K.b(*a, 0.0, 0.155, kerb)
    n = 0
    for x0, x1, y in ((-8.2, 6.2, LOT_S + 0.95), (15.8, 22.2, LOT_S + 0.95), (7.0, 13.8, LOT_N - 0.52)):          # a low clipped hedge
        x = x0
        while x < x1:
            K.blob(x, y, 0.42, 0.46, shade((0.28, 0.40, 0.22, 1.0), 0.88 + 0.26 * _G._h01g(n, 2, 2)), squash=0.86, noise=0.12, seed=n, rings=4, seg=7); x += 0.80; n += 1
    for y in range(-14, 13, 3):
        K.blob(LOT_W + 1.15, float(y) + 0.8, 0.40, 0.50, shade((0.32, 0.42, 0.24, 1.0), 0.9 + 0.2 * _G._h01g(y + 30, 3, 3)), squash=0.8, noise=0.16, seed=100 + y, rings=4, seg=7)
    K.done()
    T = Kit("Lot_Trees")
    for i, (x, y, h, r) in enumerate(((LOT_W + 1.1, -15.4, 6.2, 2.5), (LOT_W + 1.1, -7.4, 6.8, 2.8), (LOT_W + 1.1, 2.0, 6.4, 2.6), (LOT_W + 1.1, 10.6, 7.0, 2.8), (-14.6, LOT_N - 0.5, 6.0, 2.3), (10.2, LOT_N + 0.0 - 0.5, 5.6, 1.9), (19.0, LOT_S + 0.9, 5.8, 2.1), (-1.5, LOT_S + 0.9, 5.4, 1.9))):
        T.tree(x, y, h, r, seed=i + 1, z=0.14)
    T.done()
    # the board fence: boards, posts, a cap; closed, so that nothing thin stands in the air
    F = Kit("Lot_Fence")
    wood = (0.60, 0.52, 0.42, 1.0)

    def fence(a, b, line, axis):
        u, k = a, 0
        while u < b - 0.05:
            w = min(0.45, b - u)
            c = shade(wood, 0.90 + 0.20 * _G._h01g(k, int(line), 4)); t = 0.030 if k % 2 else 0.018
            (F.b(u, u + w, line - t, line + t, 0.03, 1.95, c) if axis == "X" else F.b(line - t, line + t, u, u + w, 0.03, 1.95, c)); u += w; k += 1
        m = int((b - a) / 2.4) + 1
        for i in range(m + 1):
            p = min(a + i * 2.4, b)
            (F.b(p - 0.06, p + 0.06, line - 0.10, line + 0.02, 0.0, 2.05, shade(wood, 0.82)) if axis == "X" else F.b(line - 0.10, line + 0.02, p - 0.06, p + 0.06, 0.0, 2.05, shade(wood, 0.82)))
        for z in (0.40, 1.55):
            (F.b(a, b, line - 0.07, line - 0.02, z, z + 0.09, shade(wood, 0.86)) if axis == "X" else F.b(line - 0.07, line - 0.02, a, b, z, z + 0.09, shade(wood, 0.86)))
        (F.cb(a, b, line - 0.07, line + 0.07, 1.95, 2.00, shade(wood, 1.08), 0.01) if axis == "X" else F.cb(line - 0.07, line + 0.07, a, b, 1.95, 2.00, shade(wood, 1.08), 0.01))
    fence(LOT_W, LOT_E + 0.2, LOT_N + 0.22, "X"); fence(-13.0, LOT_N + 0.2, LOT_E + 0.22, "Y")
    F.done()
    P = Kit("Lot_Furniture")
    # the dumpsters' pen in the north-east of the back lot: block walls, slat gates, one lid up
    x0, x1, y0, y1 = 16.4, 21.4, 11.7, 14.5
    blk = (0.78, 0.77, 0.74, 1.0)
    P.b(x0, x1, y1 - 0.2, y1, 0.0, 1.9, blk); P.b(x0, x0 + 0.2, y0, y1 - 0.2, 0.0, 1.9, blk); P.b(x1 - 0.2, x1, y0, y1 - 0.2, 0.0, 1.9, blk); P.b(x0, x1, y0, y1, 0.0, 0.03, CONC_D)
    for a in ((x0 - 0.03, x1 + 0.03, y1 - 0.23, y1 + 0.03), (x0 - 0.03, x0 + 0.23, y0 - 0.03, y1), (x1 - 0.23, x1 + 0.03, y0 - 0.03, y1)):
        P.b(*a, 1.9, 1.97, (0.88, 0.88, 0.86, 1.0))
    P.at(x0 + 0.2, y0, math.radians(-68))
    for q in range(9):
        P.b(0.04 + q * 0.245, 0.04 + q * 0.245 + 0.22, -0.02, 0.02, 0.010, 1.75, shade(NAVY, 0.9 + 0.08 * (q % 2)))
    P.b(0.0, 2.25, 0.02, 0.06, 0.35, 0.43, DARK); P.b(0.0, 2.25, 0.02, 0.06, 1.40, 1.48, DARK)
    P.at(x1 - 0.2, y0, math.radians(180))
    for q in range(9):
        P.b(0.04 + q * 0.245, 0.04 + q * 0.245 + 0.22, -0.02, 0.02, 0.010, 1.75, shade(NAVY, 0.9 + 0.08 * (q % 2)))
    P.b(0.0, 2.25, -0.06, -0.02, 0.35, 0.43, DARK); P.b(0.0, 2.25, -0.06, -0.02, 1.40, 1.48, DARK)
    P.at()
    for i, x in enumerate((17.7, 20.1)):
        P.prism(x, 13.15, 0.0, [(-0.80, 0.18), (0.80, 0.18), (0.88, 1.25), (-0.88, 1.45)], 1.9, (0.24, 0.36, 0.32, 1.0) if i else (0.28, 0.32, 0.38, 1.0), axis="X")
        P.b(x - 0.98, x + 0.98, 12.24, 14.06, 0.82, 0.92, (0.20, 0.28, 0.26, 1.0)); P.rb((x, 13.15, 1.40), (1.94, 1.82, 0.05), BLACK, roll=-0.115)
        for sx in (-0.75, 0.75):
            for sy in (12.55, 13.75):
                P.cyl(x + sx, sy, 0.10, 0.08, 0.08, BLACK, n=8, axis="X")
    # two vacuums on the east edge, their drums, hoses thick enough to hold
    for i, y in enumerate((-8.6, -4.2)):
        x = LOT_E - 1.55
        P.cb(x - 0.45, x + 0.45, y - 0.45, y + 0.45, 0.0, 0.16, CONC, 0.03); P.lathe(x, y, 0.16, [(0.0, 0.0), (0.27, 0.0), (0.27, 1.05), (0.22, 1.18), (0.0, 1.24)], (0.76, 0.78, 0.80, 1.0), n=16); P.cyl(x, y, 0.86, 0.275, 0.26, NAVY, n=16)
        P.cyl(x, y + 0.02, 1.78, 0.045, 1.0, (0.62, 0.64, 0.66, 1.0), n=10); P.cb(x - 0.22, x + 0.22, y - 0.10, y + 0.14, 2.20, 2.55, NAVY, 0.03)
        P.tube([(x - 0.27, y, 0.62), (x - 0.62, y, 0.40), (x - 0.72, y + 0.25, 0.95), (x - 0.42, y + 0.42, 1.55), (x - 0.10, y + 0.16, 2.12)], 0.034, DARK, 8)
        P.cb(x - 0.13, x + 0.13, y - 0.285, y - 0.255, 0.70, 1.00, (0.86, 0.88, 0.90, 1.0), 0.008)
    # the pylon at the south-west corner: a navy box on two posts, price panels without numbers
    px, py = -18.0, -16.6
    P.cb(px - 1.25, px + 1.25, py - 0.45, py + 0.45, 0.0, 0.75, (0.66, 0.50, 0.40, 1.0), 0.03); P.cb(px - 1.32, px + 1.32, py - 0.52, py + 0.52, 0.75, 0.85, kerb, 0.02)
    for s in (-0.85, 0.85):
        P.cb(px + s - 0.13, px + s + 0.13, py - 0.13, py + 0.13, 0.85, 6.6, (0.74, 0.76, 0.78, 1.0), 0.02)
    P.cb(px - 1.30, px + 1.30, py - 0.22, py + 0.22, 4.75, 6.75, NAVY, 0.05); P.cb(px - 1.20, px + 1.20, py - 0.19, py + 0.19, 2.35, 4.60, (0.90, 0.91, 0.91, 1.0), 0.03)
    for s in (-1, 1):
        P.b(px - 1.00, px + 1.00, py + s * 0.22, py + s * 0.228, 5.35, 6.15, WHITE); P.b(px - 0.78, px + 0.78, py + s * 0.228, py + s * 0.236, 5.55, 5.95, NAVY)
        for q in range(3):
            P.b(px - 1.02, px + 1.02, py + s * 0.19, py + s * 0.20, 2.52 + q * 0.70, 3.08 + q * 0.70, DARK)
            for d in range(3):
                P.b(px - 0.05 + d * 0.34, px + 0.20 + d * 0.34, py + s * 0.20, py + s * 0.206, 2.62 + q * 0.70, 2.98 + q * 0.70, ((0.80, 0.26, 0.20, 1.0), (0.34, 0.66, 0.40, 1.0), (0.86, 0.66, 0.24, 1.0))[q])
    # lamp standards of the lot: square posts, flat heads
    for x, y in ((-18.9, -11.2), (24.0, LOT_S + 0.9), (LOT_E - 0.5, 4.5), (13.0, LOT_N - 0.5), (-12.0, LOT_N - 0.5)):
        P.cyl(x, y, 0.45, 0.24, 0.9, CONC, n=12); P.cb(x - 0.07, x + 0.07, y - 0.07, y + 0.07, 0.9, 6.9, (0.32, 0.34, 0.38, 1.0), 0.01)
        ix, iy = (1 if x < -15 else (-1 if x > 30 else 0)), (0 if x < -15 or x > 30 else (1 if y < 0 else -1))
        P.cb(x + ix * 0.7 - 0.30 - 0.15 * abs(ix), x + ix * 0.7 + 0.30 + 0.15 * abs(ix), y + iy * 0.7 - 0.30 - 0.15 * abs(iy), y + iy * 0.7 + 0.30 + 0.15 * abs(iy), 6.82, 6.96, (0.32, 0.34, 0.38, 1.0), 0.03)
        P.b(x + ix * 0.7 - 0.25, x + ix * 0.7 + 0.25, y + iy * 0.7 - 0.25, y + iy * 0.7 + 0.25, 6.80, 6.82, (0.96, 0.95, 0.88, 1.0)); P.b(min(x, x + ix * 0.6) - 0.04, max(x, x + ix * 0.6) + 0.04, min(y, y + iy * 0.6) - 0.04, max(y, y + iy * 0.6) + 0.04, 6.86, 6.93, (0.32, 0.34, 0.38, 1.0))
    # air and water by the front bed; a newspaper box; pallets by the back door
    P.cb(-10.3, -9.7, -17.0 + 0.55, -16.05, 0.0, 1.55, (0.86, 0.87, 0.88, 1.0), 0.03); P.cb(-10.25, -9.75, -16.05, -16.02, 0.95, 1.40, NAVY, 0.01); P.tube([(-9.7, -16.2, 1.0), (-9.45, -16.15, 0.55), (-9.35, -16.2, 0.95), (-9.60, -16.05, 1.30)], 0.024, DARK, 7)
    for i in range(5):                                                       # pallets by the back door
        a, z = 0.05 * (i % 3 - 1), i * 0.135
        P.at(8.9, 13.25, a)
        for y in (-0.48, 0.0, 0.48):
            P.b(-0.60, 0.60, y - 0.045, y + 0.045, z + 0.02, z + 0.11, shade(WOODC, 0.86))
        for q in range(6):
            P.b(-0.60 + q * 0.222, -0.60 + q * 0.222 + 0.12, -0.52, 0.52, z + 0.11, z + 0.13, shade(WOODC, 0.95 + 0.05 * (q % 3)))
            if q % 2 == 0: P.b(-0.60 + q * 0.222, -0.60 + q * 0.222 + 0.12, -0.52, 0.52, z, z + 0.02, shade(WOODC, 0.8))
    P.at()
    P.done()


# ════════════════════════════════════════════════════════════════
# EXTERIOR HINT — pump canopy + 2 pumps visible through south window
# ════════════════════════════════════════════════════════════════
def build_pump_canopy():
    """THE FORECOURT (pass 493). "It has eight pumps and a car wash in the
    rear — the full automated tunnel kind" (vol6 ch1 n3), and the pickup
    "pulls around to the lot behind the car wash, which is technically for
    employee parking and which is not visible from the street or from the
    counter window" (n10). The canopy held two pumps and there was no car
    wash. Now: a canopy across the store's front, 21 x 8.8 m, its band in
    NexCorp blue, light panels under it, four concrete islands each with two
    dispensers (eight pumps) and a post at each end — the thermometer on the
    post nearest the door; and east of the forecourt the car wash, a
    tunnel running east-west with its entry arch, pay kiosk, brushes and
    dryer, its north wall the screen in front of the back pad where the
    pickup parks."""
    cy = -6.0                                   # the canopy's middle (y -1.6 .. -10.4)
    cx = -6.5                                   # x -17 .. 4: clear of the ice merchandiser's doors by the store door
    steel = (0.80, 0.81, 0.82, 1.0)
    make_box("Canopy_Roof", (cx, cy, 4.50), (21.0, 8.8, 0.30), (0.78, 0.79, 0.80, 1.0))
    make_box("Canopy_Band", (cx, cy - 4.45, 4.38), (21.2, 0.10, 0.76), COL_WALL_NEXCORP)
    make_box("Canopy_Band_N", (cx, cy + 4.45, 4.38), (21.2, 0.10, 0.76), COL_WALL_NEXCORP)
    for nm, bx in (("W", cx - 10.55), ("E", cx + 10.55)):
        make_box(f"Canopy_Band_{nm}", (bx, cy, 4.38), (0.10, 8.8, 0.76), COL_WALL_NEXCORP)
    K = Kit("Canopy_Fittings")
    x0, x1, y0, y1 = cx - 10.60, cx + 10.60, cy - 4.50, cy + 4.50
    wh = (0.92, 0.93, 0.93, 1.0)
    for a in ((x0 - 0.012, x1 + 0.012, y0 - 0.012, y0), (x0 - 0.012, x1 + 0.012, y1, y1 + 0.012), (x0 - 0.012, x0, y0, y1), (x1, x1 + 0.012, y0, y1)):
        K.b(*a, 4.10, 4.20, wh)
    for a in ((x0 - 0.03, x1 + 0.03, y0 - 0.03, y0 + 0.14), (x0 - 0.03, x1 + 0.03, y1 - 0.14, y1 + 0.03), (x0 - 0.03, x0 + 0.14, y0, y1), (x1 - 0.14, x1 + 0.03, y0, y1)):
        K.b(*a, 4.76, 4.82, wh)
    K.b(x0 + 0.10, x1 - 0.10, y0 + 0.10, y1 - 0.10, 4.65, 4.70, (0.72, 0.72, 0.70, 1.0))
    for i in range(1, 27):                                             # the soffit's pans
        K.b(cx - 10.5 + i * 0.78 - 0.015, cx - 10.5 + i * 0.78 + 0.015, cy - 4.4, cy + 4.4, 4.335, 4.35, (0.62, 0.63, 0.64, 1.0))
    xs = (-14.0, -9.0, -4.0, 1.0)               # the four islands
    for i, x in enumerate(xs):
        make_box(f"Island_{i}", (x, cy, 0.08), (1.10, 7.30, 0.16), (0.72, 0.71, 0.69, 1.0))
        for s in (-1, 1):                                              # round ends, a steel edge
            K.cyl(x, cy + s * 3.65, 0.08, 0.55, 0.16, (0.72, 0.71, 0.69, 1.0), n=14); K.cyl(x, cy + s * 3.65, 0.135, 0.565, 0.03, YELLOW, n=14)
            K.b(x + s * 0.545, x + s * 0.562, cy - 3.65, cy + 3.65, 0.12, 0.15, YELLOW)
            for bx in (-0.30, 0.30):                                   # bollards before each end
                K.bollard(x + bx, cy + s * 3.92, 0.15, 0.075, 0.95, YELLOW, n=8)
        for k, sy in enumerate((cy + 4.0, cy - 4.0)):
            make_cyl(f"Canopy_Post_{i}_{k}", (x, sy, 2.18), 0.20, 4.34, steel, segments=16)
            K.cyl(x, sy, 0.09, 0.32, 0.18, (0.72, 0.71, 0.69, 1.0), n=16); K.cyl(x, sy, 0.62, 0.208, 0.90, NAVY, n=16)
        for pj, py in enumerate((cy + 1.5, cy - 1.5)):
            n = f"Pump_{i}_{pj}"
            make_box(f"{n}_Body", (x, py, 0.16 + 0.95), (0.50, 1.00, 1.90), (0.86, 0.87, 0.87, 1.0))
            make_box(f"{n}_Topper", (x, py, 0.16 + 2.00), (0.54, 1.04, 0.20), COL_WALL_NEXCORP)
            for sd in (-1, 1):
                make_box(f"{n}_Display_{'W' if sd < 0 else 'E'}", (x + sd * 0.256, py + 0.18, 0.16 + 1.40), (0.012, 0.42, 0.28), (0.42, 0.62, 0.88, 1.0))
                make_box(f"{n}_Nozzle_{'W' if sd < 0 else 'E'}", (x + sd * 0.29, py - 0.28, 0.16 + 0.92), (0.08, 0.12, 0.22), COL_METAL_BLACK)
                _pump_side(K, x, py, sd)
            K.cb(x - 0.29, x + 0.29, py - 0.54, py + 0.54, 0.16, 0.24, DARK, 0.015)
            for e in (-1, 1):                                          # the blank ends: a navy stripe, a lock, a vent
                K.b(x - 0.18, x + 0.18, py + e * 0.50, py + e * 0.512, 0.40, 1.90, NAVY); K.b(x - 0.10, x + 0.10, py + e * 0.512, py + e * 0.52, 0.55, 0.80, (0.60, 0.62, 0.64, 1.0))
        for lj, ly in enumerate((cy + 1.5, cy - 1.5)):
            make_box(f"Canopy_Light_{i}_{lj}", (x, ly, 4.32), (0.70, 1.40, 0.06), (0.98, 0.96, 0.90, 1.0))
            for lx in (2.5,) if i < 3 else ():
                K.cb(x + lx - 0.35, x + lx + 0.35, ly - 0.35, ly + 0.35, 4.29, 4.35, (0.98, 0.96, 0.90, 1.0), 0.01)
        if i != 1:                                                     # a bin and a bucket on every island
            K.cb(x - 0.20, x + 0.20, cy - 0.20, cy + 0.20, 0.16, 0.92, NAVY, 0.03); K.cb(x - 0.17, x + 0.17, cy - 0.17, cy + 0.17, 0.92, 1.05, DARK, 0.03)
        K.cb(x + 0.10, x + 0.34, cy + 2.55, cy + 2.80, 0.16, 0.62, (0.26, 0.40, 0.58, 1.0), 0.03); K.tube([(x + 0.22, cy + 2.68, 0.45), (x + 0.14, cy + 2.74, 1.05)], 0.014, DARK, 6); K.rb((x + 0.135, cy + 2.745, 1.07), (0.05, 0.22, 0.05), BLACK)
    make_box("Island_1_Bin", (xs[1], cy - 2.6, 0.16 + 0.40), (0.42, 0.42, 0.80), (0.20, 0.24, 0.30, 1.0))
    make_cyl("Island_1_Squeegee_Bucket", (xs[1] - 0.2, cy - 0.1, 0.16 + 0.30), 0.14, 0.60, (0.26, 0.40, 0.58, 1.0), segments=12)
    K.done()
    build_ground_2026_12()
    build_store_outside()
    build_lot_edges()
    build_car_wash_2026_12()
    build_street_2026_10()
    build_beyond_2026_12()


def _pump_side(K, x, py, sd):
    """one face of a dispenser: bezels, a card slot and keys, the grade buttons, the holster, the hose"""
    f = x + sd * 0.25
    F = lambda a, b, c, d, t, col: K.b(min(f, f + sd * t), max(f, f + sd * t), py + a, py + b, 0.16 + c, 0.16 + d, col)
    F(-0.06, 0.42, 1.22, 1.58, 0.004, DARK); F(-0.46, 0.46, 1.62, 1.86, 0.010, NAVY); F(-0.46, 0.46, 0.10, 0.52, 0.008, (0.74, 0.75, 0.76, 1.0));
    F(0.02, 0.30, 0.86, 1.14, 0.014, (0.60, 0.62, 0.64, 1.0)); F(0.05, 0.27, 1.06, 1.085, 0.020, BLACK)
    F(0.06, 0.215, 0.89, 1.03, 0.022, (0.90, 0.90, 0.87, 1.0))
    for q, c in enumerate(((0.88, 0.70, 0.20, 1.0), (0.26, 0.44, 0.72, 1.0), (0.80, 0.24, 0.18, 1.0))): F(-0.08 + q * 0.16, 0.05 + q * 0.16, 0.62, 0.76, 0.020, c)
    F(-0.40, -0.16, 0.70, 1.12, 0.020, (0.30, 0.32, 0.36, 1.0))
    # the nozzle's spout and lever, its hose down and up again to the arm at the top
    nx = x + sd * 0.33
    K.tube([(nx, py - 0.28, 1.16), (nx + sd * 0.03, py - 0.28, 1.02), (nx, py - 0.28, 0.90)], 0.028, BLACK, 5)
    K.tube([(nx, py - 0.28, 0.98), (nx + sd * 0.10, py - 0.30, 0.62), (nx + sd * 0.12, py - 0.36, 0.42), (nx + sd * 0.10, py - 0.43, 0.70), (x + sd * 0.30, py - 0.46, 1.60), (x + sd * 0.24, py - 0.46, 2.02)], 0.020, BLACK, 5)


def build_car_wash_2026_12():
    """The car wash in the rear (pass 493): the automated tunnel, east-
    west, between the forecourt and the back pad (its north wall hides the
    pad from the street and the counter window).
    Draft 8: a tunnel somebody could drive through. It opens 5 m off the
    canopy (a car can turn into it), its north wall running on west alone to
    screen the pad; it has two ends with cased mouths, a south side with
    windows on the brushes, lining, lamps, spray arches, cloth curtains, a
    conveyor; and on the back lot's side the plant room's door, pipes,
    hoses, lamps and the damp at the foot of the wall."""
    wx0, wx1, wy0, wy1, wh = 9.5, 21.5, -6.4, -2.2, 4.0
    mx, my, ln, dp = (wx0 + wx1) / 2.0, (wy0 + wy1) / 2.0, wx1 - wx0, wy1 - wy0
    wall = (0.88, 0.88, 0.86, 1.0)
    make_box("CarWash_Floor", (mx, my, -0.02), (ln, dp, 0.07), (0.36, 0.36, 0.38, 1.0))
    # the north wall runs from x 6.5: past the tunnel it stands alone, the screen
    make_box("CarWash_Wall_N", ((6.5 + wx1) / 2.0, wy1 - 0.10, wh / 2.0), (wx1 - 6.5, 0.20, wh), wall)
    make_box("CarWash_Wall_N_Band", ((6.5 + wx1) / 2.0, wy1 + 0.01, wh - 0.35), (wx1 - 6.5, 0.04, 0.50), COL_WALL_NEXCORP)
    wins = [(12.0, 1.9), (14.6, 1.9), (17.2, 1.9), (19.8, 1.9)]
    from _props.structure import make_wall_with_openings
    make_wall_with_openings("CarWash_Wall_S", (mx, wy0 + 0.10, 0), length=ln, height=wh, axis='X', palette={"wall": wall, "baseboard": COL_METAL_BLACK},
                            baseboard_face_sign=-1, openings=[(x, 1.95, w, 1.50) for x, w in wins])
    make_box("CarWash_Wall_S_Band", (mx, wy0 - 0.01, wh - 0.35), (ln, 0.04, 0.50), COL_WALL_NEXCORP)
    make_box("CarWash_Roof", (mx, my, wh + 0.10), (ln + 0.4, dp + 0.4, 0.20), (0.50, 0.52, 0.56, 1.0))
    # the entry arch at the west end: the sign band, the opening
    make_box("CarWash_Entry_Sign", (wx0 - 0.06, my - 0.10, wh - 0.30), (0.12, dp - 0.22, 0.60), COL_WALL_NEXCORP)
    make_box("CarWash_Entry_Sign_Text", (wx0 - 0.125, my, wh - 0.30), (0.01, dp * 0.6, 0.24), (0.94, 0.94, 0.92, 1.0))
    make_box("CarWash_Exit_Sign", (wx1 + 0.06, my, wh - 0.30), (0.12, dp - 0.02, 0.60), COL_WALL_NEXCORP)
    # the pay kiosk at the entry
    kx, ky = 6.9, wy0 + 0.35
    make_box("CarWash_Kiosk_Post", (kx, ky, 0.60), (0.30, 0.30, 1.20), (0.40, 0.42, 0.46, 1.0))
    make_box("CarWash_Kiosk_Head", (kx, ky, 1.45), (0.50, 0.40, 0.60), COL_WALL_NEXCORP)
    make_box("CarWash_Kiosk_Screen", (kx, ky + 0.205, 1.50), (0.30, 0.012, 0.22), (0.42, 0.62, 0.88, 1.0))
    # inside: the guide rail, two pairs of upright brushes, the top brush, the dryer arch
    make_box("CarWash_Guide_Rail", (mx, my - 0.70, 0.095), (ln - 0.6, 0.12, 0.16), (0.70, 0.70, 0.72, 1.0))
    B = Kit("CarWash_Brush_Bristles")
    for bi, bx in enumerate((12.0, 14.6)):
        col = (0.22, 0.40, 0.78, 1.0) if bi == 0 else (0.80, 0.24, 0.22, 1.0)
        for sd, by in (("S", wy0 + 0.80), ("N", wy1 - 0.80)):
            make_cyl(f"CarWash_Brush_{bi}_{sd}", (bx, by, 1.45), 0.34, 2.50, shade(col, 0.8), segments=12)
            make_cyl(f"CarWash_Brush_{bi}_{sd}_Axle", (bx, by, 3.35), 0.06, 1.30, (0.60, 0.60, 0.62, 1.0), segments=8)   # up to the roof
            for q in range(9):                                           # shaggy: rings of cloth, each a little turned
                B.lathe(bx, by, 0.24 + q * 0.275, [(0.40 + 0.03 * (q % 2), 0.02), (0.47 - 0.02 * (q % 3), 0.12), (0.36, 0.25)], shade(col, 0.92 + 0.08 * (q % 3)), n=9)
    make_cyl("CarWash_Top_Brush", (17.2, my, 2.40), 0.34, dp - 1.0, (0.20, 0.46, 0.33, 1.0), axis='Y', segments=12)
    make_cyl("CarWash_Top_Brush_Axle", (17.2, my, 2.40), 0.06, dp - 0.4, (0.60, 0.60, 0.62, 1.0), axis='Y', segments=8)
    for q in range(11):
        B.cyl(17.2, wy0 + 0.66 + q * 0.288, 2.40, 0.42 + 0.03 * (q % 2), 0.25, shade((0.24, 0.56, 0.40, 1.0), 0.92 + 0.08 * (q % 3)), n=11, axis="Y", r1=0.38)
    B.done()
    for k, (fy, fz, fw, fh) in enumerate(((wy0 + 0.35, 1.8, 0.30, 3.2), (wy1 - 0.35, 1.8, 0.30, 3.2))):
        make_box(f"CarWash_Dryer_Leg_{k}", (19.8, fy, fz), (0.40, fw, fh), (0.70, 0.70, 0.72, 1.0))
    make_box("CarWash_Dryer_Head", (19.8, my, 3.55), (0.60, dp - 0.4, 0.40), (0.70, 0.70, 0.72, 1.0))
    K = Kit("CarWash_Fittings")
    st = (0.66, 0.68, 0.70, 1.0)
    # the two mouths: jambs, header, a clearance bar, the lamps that say stop and go, cloth curtains
    for x, s in ((wx0, -1), (wx1, 1)):
        for y0, y1 in ((wy0 + 0.004, wy0 + 0.42), (wy1 - 0.42, wy1 - 0.19)):
            K.cb(min(x, x + s * 0.12), max(x, x + s * 0.12), y0, y1, 0.0, wh - 0.6, NAVY, 0.015); K.b(min(x, x + s * 0.13), max(x, x + s * 0.13), y0 + 0.08, y1 - 0.08, 0.9, 1.05, WHITE)
        K.b(min(x, x - s * 0.2), max(x, x - s * 0.2), wy0 + 0.2, wy1 - 0.2, 3.05, wh, wall)
    for x in (10.4, 21.0):
        K.b(x - 0.05, x + 0.05, wy0 + 0.2, wy1 - 0.2, 3.02, 3.10, st)
        for q in range(11):
            y = wy0 + 0.42 + q * 0.336
            K.rb((x, y + 0.13, 1.98 + 0.06 * (q % 2)), (0.03, 0.25, 2.10 - 0.12 * (q % 2)), shade((0.30, 0.46, 0.76, 1.0) if x < 15 else (0.62, 0.66, 0.70, 1.0), 0.9 + 0.1 * (q % 3)), pitch=0.02 * (1 if q % 2 else -1))
    for q, c in enumerate(((0.82, 0.18, 0.14, 1.0), (0.26, 0.66, 0.36, 1.0))):
        K.cb(wx0 - 0.26, wx0 - 0.12, wy0 + 0.05, wy0 + 0.37, 2.20 + q * 0.36, 2.52 + q * 0.36, DARK, 0.01); K.cyl(wx0 - 0.27, wy0 + 0.21, 2.36 + q * 0.36, 0.11, 0.03, c, n=14, axis="X")
    K.tube([(wx0 - 1.3, wy0 + 0.1, 3.3), (wx0 - 1.3, wy1 - 0.4, 3.3)], 0.045, YELLOW, 8)
    for y in (wy0 + 0.1, wy1 - 0.4): K.tube([(wx0 - 1.3, y, 3.3), (wx0 - 1.3, y, 0.0)], 0.05, (0.40, 0.42, 0.46, 1.0), 8)
    K.tube([(wx0 - 1.3, wy0 + 1.0, 3.3), (wx0 - 1.3, wy0 + 1.0, 2.75)], 0.018, DARK, 6); K.tube([(wx0 - 1.3, wy1 - 1.4, 3.3), (wx0 - 1.3, wy1 - 1.4, 2.75)], 0.018, DARK, 6); K.tube([(wx0 - 1.3, wy0 + 0.8, 2.72), (wx0 - 1.3, wy1 - 1.2, 2.72)], 0.05, YELLOW, 8)
    # the lining: ribbed white panels, a blue stripe, lamps along both sides, pipes, the drain, wet floor
    for y, s in ((wy0 + 0.20, 1), (wy1 - 0.20, -1)):
        for i in range(12):
            x = wx0 + 0.2 + i * 0.98
            K.b(x - 0.02, x + 0.02, min(y, y + s * 0.02), max(y, y + s * 0.02), 0.10, 3.7, (0.70, 0.74, 0.76, 1.0))
        K.b(wx0 + 0.2, wx1 - 0.2, min(y, y + s * 0.012), max(y, y + s * 0.012), 0.30, 0.62, (0.30, 0.46, 0.74, 1.0))
        K.tube([(wx0 + 0.3, y + s * 0.10, 3.45), (wx1 - 0.3, y + s * 0.10, 3.45)], 0.045, st, 8); K.tube([(wx0 + 0.3, y + s * 0.10, 3.28), (wx1 - 0.3, y + s * 0.10, 3.28)], 0.030, (0.24, 0.44, 0.72, 1.0), 8)
        for i in range(4): K.cb(wx0 + 0.9 + i * 3.0, wx0 + 2.3 + i * 3.0, y + s * 0.02, y + s * 0.14, 2.86, 3.04, (0.96, 0.97, 0.94, 1.0), 0.02)
    for x in (10.95, 13.3, 15.9, 18.6):                                  # spray arches
        K.tube([(x, wy0 + 0.30, 0.0), (x, wy0 + 0.30, 3.0), (x, wy0 + 0.60, 3.25), (x, wy1 - 0.60, 3.25), (x, wy1 - 0.30, 3.0), (x, wy1 - 0.30, 0.0)], 0.045, (0.24, 0.44, 0.72, 1.0) if x < 14 else st, 8)
        for q in range(4):
            for s, y in ((1, wy0 + 0.30), (-1, wy1 - 0.30)): K.b(x - 0.024, x + 0.024, y, y + s * 0.10, 0.60 + q * 0.55, 0.648 + q * 0.55, YELLOW)
    for i in range(6): K.b(wx0 + 0.2, wx1 - 0.2, my - 0.28 + i * 0.115, my - 0.28 + i * 0.115 + 0.055, 0.015, 0.024, (0.56, 0.57, 0.58, 1.0))
    for i, (x, y, r) in enumerate(((11.2, my + 0.9, 0.6), (13.4, my - 0.2, 0.8), (16.0, my + 0.7, 0.7), (18.6, my - 1.1, 0.5), (20.6, my + 0.4, 0.7))): K.stain(x, y, r, (0.27, 0.28, 0.31, 1.0), z=0.015, seed=70 + i, sx=1.5)
    # outside, south: window frames, block courses, a brick base, lamps
    for x, w in wins:
        for a in ((x - w / 2, x + w / 2, 1.20, 1.27), (x - w / 2, x + w / 2, 2.63, 2.70), (x - w / 2, x - w / 2 + 0.07, 1.27, 2.63), (x + w / 2 - 0.07, x + w / 2, 1.27, 2.63), (x - 0.03, x + 0.03, 1.27, 2.63)):
            K.b(a[0], a[1], wy0 + 0.04, wy0 + 0.14, a[2], a[3], (0.36, 0.40, 0.46, 1.0))
        K.cb(x - w / 2 - 0.05, x + w / 2 + 0.05, wy0 - 0.06, wy0 + 0.06, 1.13, 1.20, CONC, 0.01)
    for a, b in ((wx0, wx1),):
        K.b(a, b, wy0 - 0.05, wy0, 0.0, 0.95, NAVY); K.b(a, b, wy0 - 0.06, wy0, 0.95, 1.02, WHITE)
    for x in (10.6, 13.3, 15.9, 18.5, 21.1): K.cb(x - 0.16, x + 0.16, wy0 - 0.09, wy0, 0.0, 3.4, shade(wall, 0.96), 0.01)
    K.cb(wx0 - 0.24, wx1 + 0.24, wy0 - 0.24, wy1 + 0.24, 4.20, 4.30, (0.86, 0.87, 0.87, 1.0), 0.02); K.cb(12.0, 14.2, -5.2, -3.6, 4.30, 5.10, (0.74, 0.75, 0.74, 1.0), 0.03); K.cyl(17.8, my, 4.55, 0.35, 0.5, (0.70, 0.71, 0.72, 1.0), n=14)
    # the screen wall's own south face and end, west of the mouth: base, cap, a board of blank wash cards
    K.b(6.5, wx0, wy1 - 0.25, wy1 - 0.20, 0.0, 0.95, NAVY); K.b(6.44, 6.5, wy1 - 0.25, wy1 + 0.05, 0.0, wh - 0.6, NAVY); K.cb(6.40, wx0 - 0.2, wy1 - 0.28, wy1 + 0.08, wh, wh + 0.10, (0.86, 0.87, 0.87, 1.0), 0.02); K.b(6.5, wx0 - 0.12, wy1 - 0.24, wy1 - 0.20, wh - 0.60, wh - 0.10, NAVY)
    K.cb(6.95, 9.05, wy1 - 0.27, wy1 - 0.20, 1.20, 2.90, (0.90, 0.91, 0.90, 1.0), 0.015)
    for q, c in enumerate(((0.30, 0.52, 0.80, 1.0), (0.86, 0.68, 0.24, 1.0), (0.30, 0.60, 0.42, 1.0))): K.b(7.05 + q * 0.66, 7.63 + q * 0.66, wy1 - 0.278, wy1 - 0.27, 1.32, 2.78, c); K.b(7.12 + q * 0.66, 7.56 + q * 0.66, wy1 - 0.284, wy1 - 0.278, 2.30, 2.66, WHITE)
    # ── the north side: what the pickup and the van stand before ──
    Y = wy1
    K.b(6.5, wx1, Y, Y + 0.05, 0.0, 1.00, shade(wall, 0.80)); K.b(6.5, wx1, Y, Y + 0.06, 1.00, 1.07, WHITE)
    for z in (0.34, 0.67): K.b(6.5, wx1, Y + 0.05, Y + 0.054, z - 0.012, z + 0.012, shade(wall, 0.66))
    for q in range(8): K.b(6.5, wx1, Y, Y + 0.008, 1.30 + q * 0.26, 1.32 + q * 0.26, shade(wall, 0.88))
    for x in (6.72, 10.05, 13.3, 16.6, 19.4, 21.3): K.cb(x - 0.17, x + 0.17, Y, Y + 0.09, 0.0, 3.42, shade(wall, 0.95), 0.01)
    dx = 18.0                                                            # the plant room's double door, a louvre over it
    for s in (-1, 1):
        K.cb(dx + min(0.01 * s, 0.86 * s), dx + max(0.01 * s, 0.86 * s), Y + 0.02, Y + 0.075, 0.03, 2.10, (0.46, 0.52, 0.60, 1.0), 0.008); K.tube([(dx + s * 0.09, Y + 0.075, 0.95), (dx + s * 0.09, Y + 0.13, 0.98), (dx + s * 0.09, Y + 0.13, 1.16), (dx + s * 0.09, Y + 0.075, 1.19)], 0.015, st, 6)
        K.cb(dx + s * 0.94 - 0.06, dx + s * 0.94 + 0.06, Y, Y + 0.10, 0.0, 2.24, (0.36, 0.40, 0.46, 1.0), 0.008)
    K.b(dx - 0.88, dx + 0.88, Y, Y + 0.094, 2.10, 2.24, (0.36, 0.40, 0.46, 1.0)); K.cb(dx - 0.60, dx + 0.60, Y, Y + 0.07, 2.42, 3.02, (0.56, 0.58, 0.60, 1.0), 0.01)
    for q in range(7): K.rb((dx, Y + 0.08, 2.48 + q * 0.08), (1.08, 0.06, 0.02), (0.70, 0.72, 0.73, 1.0), roll=0.6)
    for x, r, c in ((14.4, 0.055, (0.24, 0.44, 0.72, 1.0)), (14.62, 0.040, st), (14.80, 0.030, (0.72, 0.56, 0.30, 1.0))):      # pipes up the wall and into it
        K.tube([(x, Y + 0.12, 0.0), (x, Y + 0.12, 2.55 + (x - 14.4)), (x, Y - 0.02, 2.62 + (x - 14.4))], r, c, 8)
    K.cb(14.28, 14.92, Y + 0.05, Y + 0.09, 1.55, 1.63, st, 0.006); K.cyl(14.4, Y + 0.24, 1.0, 0.10, 0.03, (0.74, 0.16, 0.12, 1.0), n=12, axis="Y"); K.cyl(14.4, Y + 0.18, 1.0, 0.03, 0.12, st, n=8, axis="Y")
    K.cb(15.25, 15.80, Y - 0.01, Y + 0.24, 1.15, 2.00, (0.62, 0.64, 0.66, 1.0), 0.015); K.b(15.28, 15.77, Y + 0.24, Y + 0.248, 1.18, 1.97, (0.70, 0.72, 0.73, 1.0)); K.tube([(15.52, Y + 0.14, 2.0), (15.52, Y + 0.14, 3.35)], 0.028, st, 8)
    K.cyl(11.7, Y + 0.16, 1.45, 0.24, 0.14, (0.30, 0.32, 0.36, 1.0), n=18, axis="Y"); K.cyl(11.7, Y + 0.24, 1.45, 0.29, 0.02, (0.74, 0.16, 0.12, 1.0), n=18, axis="Y"); K.cyl(11.7, Y + 0.08, 1.45, 0.29, 0.02, (0.74, 0.16, 0.12, 1.0), n=18, axis="Y")
    K.tube([(11.90, Y + 0.16, 1.32), (11.98, Y + 0.17, 0.80), (11.94, Y + 0.18, 0.42), (12.08, Y + 0.18, 0.70), (12.10, Y + 0.16, 1.05)], 0.022, (0.16, 0.36, 0.24, 1.0), 7); K.cb(12.02, 12.18, Y - 0.01, Y + 0.16, 1.00, 1.14, st, 0.01)
    for x in (8.6, 12.7, 20.4):
        K.cb(x - 0.18, x + 0.18, Y, Y + 0.12, 2.92, 3.14, (0.30, 0.32, 0.36, 1.0), 0.02); K.rb((x, Y + 0.16, 2.94), (0.28, 0.12, 0.03), (0.96, 0.94, 0.84, 1.0), roll=-0.5)
    for x in (9.30, 16.15):                                              # downspouts
        K.cb(x - 0.06, x + 0.06, Y + 0.05, Y + 0.16, 0.14, 3.5, WHITE, 0.012); K.rb((x, Y + 0.20, 0.11), (0.12, 0.24, 0.10), WHITE, roll=-0.35)
    for i, (x, r) in enumerate(((7.7, 0.45), (11.3, 0.60), (13.9, 0.40), (16.9, 0.55), (20.2, 0.50))):
        K.stain(x, Y + 0.45, r * 0.8, (0.44, 0.44, 0.43, 1.0), z=0.007, seed=80 + i, sy=0.5)
    K.cb(19.6, 20.2, Y + 0.15, Y + 0.75, 0.006, 0.80, (0.28, 0.40, 0.62, 1.0), 0.05); K.lathe(20.65, Y + 0.45, 0.006, [(0.0, 0.0), (0.26, 0.0), (0.28, 0.30), (0.27, 0.32), (0.28, 0.60), (0.26, 0.86), (0.0, 0.86)], (0.30, 0.44, 0.70, 1.0), n=16)
    K.done()
    # the next parcel, past the board fence: the tyre-and-lube shop, its yard, its trees (11 m farther east than before)
    make_box("East_Lot_Ground", (47.0, -2.0, -0.05), (25.0, 33.0, 0.10), (0.36, 0.36, 0.37, 1.0))
    make_box("Lube_Shop", (46.0, 2.0, 2.6), (16.0, 10.0, 5.2), (0.84, 0.80, 0.70, 1.0))
    make_box("Lube_Shop_Fascia", (46.0, -3.05, 4.6), (16.2, 0.12, 0.9), (0.70, 0.16, 0.12, 1.0))
    S = Kit("Lube_Shop_Trim")
    S.cb(37.8, 54.2, -3.15, 7.2, 5.2, 5.32, (0.92, 0.90, 0.84, 1.0), 0.02); S.cb(41.0, 43.6, 1.0, 3.2, 5.32, 6.3, (0.74, 0.74, 0.72, 1.0), 0.04)
    for y0, y1 in ((-3.0, 7.0),):
        S.b(37.95, 38.0, y0, y1, 0.0, 1.1, (0.60, 0.40, 0.32, 1.0)); S.b(37.94, 38.0, y0, y1, 4.2, 4.9, (0.70, 0.16, 0.12, 1.0))
    for y in (-1.0, 2.0, 5.0):
        S.b(37.93, 38.0, y - 0.8, y + 0.8, 1.6, 2.9, (0.92, 0.90, 0.84, 1.0)); S.b(37.915, 37.93, y - 0.7, y + 0.7, 1.7, 2.8, (0.30, 0.38, 0.44, 1.0)); S.b(37.905, 37.915, y - 0.03, y + 0.03, 1.7, 2.8, (0.92, 0.90, 0.84, 1.0))
    for k in range(3):
        x = 40.5 + k * 5.0
        make_box(f"Lube_Shop_Door_{k}", (x, -3.04, 1.6), (3.6, 0.06, 3.2), (0.66, 0.68, 0.70, 1.0))
        for r in range(6): S.b(x - 1.8, x + 1.8, -3.09, -3.07, 0.28 + r * 0.55, 0.32 + r * 0.55, (0.52, 0.54, 0.56, 1.0))
        for a, b in ((-1.95, -1.8), (1.8, 1.95)): S.b(x + a, x + b, -3.12, -3.0, 0.0, 3.35, (0.92, 0.90, 0.84, 1.0))
        S.b(x - 1.95, x + 1.95, -3.12, -3.0, 3.2, 3.35, (0.92, 0.90, 0.84, 1.0))
    for i in range(4):
        for q in range(4 - i % 2): S.cyl(37.2, 4.2 + i * 0.72, 0.105 + q * 0.212, 0.32, 0.212, (0.14, 0.14, 0.15, 1.0), n=14)
    S.done()


def _fronts(K, x0, x1, y, h, wall, band, face=-1, n=3, depth=9.0, awn=None, brick=False):
    """a row of shops under one roof seen from their fronts (the front looks along y toward
    `face`): piers, plate glass set back with bars and doors, a blank band, a cornice, awnings"""
    s = face
    Y = lambda d: y + s * d
    B = lambda a, b, d0, d1, z0, z1, c: K.b(a, b, Y(d0), Y(d1), z0, z1, c)
    B(x0, x1, -depth, -0.35, 0.0, h, wall)
    w = (x1 - x0) / n
    B(x0, x1, -0.36, 0.0, 3.0, h, wall); B(x0 + 0.2, x1 - 0.2, 0.0, 0.06, 3.15, 3.95, band); K.cb(x0 - 0.12, x1 + 0.12, Y(-0.30), Y(0.16), h, h + 0.16, shade(wall, 1.10), 0.03); B(x0 - 0.05, x1 + 0.05, -depth - 0.05, -0.3, h, h + 0.10, shade(wall, 0.8))
    for i in range(n + 1):
        a = x0 + i * w
        B(max(x0, a - 0.25), min(x1, a + 0.25), -0.36, 0.05, 0.0, 3.0, shade(wall, 0.94))
    gl, fr = (0.24, 0.31, 0.36, 1.0), (0.34, 0.35, 0.37, 1.0)
    for i in range(n):
        a, b = x0 + i * w + 0.25, x0 + (i + 1) * w - 0.25
        B(a, b, -0.34, -0.28, 0.0, 3.0, gl); B(a, b, -0.28, -0.05, 0.0, 0.48, shade(wall, 0.72))
        d = a + (b - a) * (0.70 if i % 2 else 0.30)
        B(d - 0.55, d + 0.55, -0.28, -0.05, 0.0, 0.52, gl)
        for q in range(4):
            u = a + (b - a) * q / 3.0
            B(u - 0.035, u + 0.035, -0.28, -0.20, 0.0, 3.0, fr)
        B(a, b, -0.28, -0.20, 2.28, 2.36, fr); B(a, b, -0.28, -0.20, 2.92, 3.0, fr)
        for u in (d - 0.55, d + 0.55): B(u - 0.05, u + 0.05, -0.28, -0.04, 0.0, 2.3, fr)
        # something behind the glass: counters and shelves as lighter shapes
        for q in range(3):
            u = a + 0.4 + (b - a - 0.8) * _G._h01g(i * 5 + q, int(x0) + 90, 3)
            B(u - 0.35, u + 0.35, -0.281, -0.275, 0.5, 1.1 + 0.5 * _G._h01g(q, i, 5), ((0.46, 0.48, 0.46, 1.0), (0.52, 0.42, 0.34, 1.0), (0.38, 0.46, 0.54, 1.0))[q])
        if awn:
            c = awn[i % len(awn)]
            K.prism((a + b) / 2, y, 0.0, [(s * 0.05, 3.02), (s * 1.10, 2.52), (s * 1.10, 2.36), (s * 1.04, 2.36), (s * 1.02, 2.46), (s * 0.05, 2.92)], b - a + 0.1, c, axis="X")


def _house(K, x, y, yaw, w, d, h, wall, roof, seed=0, garage=True, storeys=1, back=False):
    """a house of the planned suburb, its front toward local -y: eaves, a cross gable, trimmed
    windows on all four sides, a door under a porch, a garage, a chimney.
    back=True: seen over a fence from behind, so only the roofs, the gables' ends and the upper windows"""
    K.at(x, y, yaw)
    hh = h * storeys
    trim = (0.93, 0.92, 0.88, 1.0); gl = (0.30, 0.36, 0.42, 1.0)
    a, b = w / 2.0, d / 2.0
    K.b(-a, a, -b, b, 0.0, hh, wall); K.b(-a - 0.03, a + 0.03, -b - 0.03, b + 0.03, 0.0, 0.30, shade(wall, 0.7))
    rh = d * 0.30
    K.gable(-a - 0.45, a + 0.45, -b - 0.55, b + 0.55, hh, hh + rh, roof); K.b(-a - 0.47, a + 0.47, -b - 0.60, -b - 0.52, hh - 0.14, hh + 0.05, trim); K.b(-a - 0.47, a + 0.47, b + 0.52, b + 0.60, hh - 0.14, hh + 0.05, trim)
    gx = a * 0.52 * (1 if seed % 2 else -1)
    K.b(gx - 2.4, gx + 2.4, -b - 1.4, -b, 0.0, hh, shade(wall, 1.04)); K.gable(gx - 2.8, gx + 2.8, -b - 1.8, 0.2, hh, hh + rh * 0.86, roof, ridge="Y"); K.prism(gx, -b - 1.42, hh, [(-2.3, 0.0), (2.3, 0.0), (0.0, rh * 0.70)], 0.06, shade(wall, 1.08), axis="Y")

    def win(u, v, z, ww, wh_, face):
        t = 0.05
        if face in "SN":
            s = -1 if face == "S" else 1
            K.b(u - ww / 2 - 0.09, u + ww / 2 + 0.09, min(v, v + s * t), max(v, v + s * t), z - 0.09, z + wh_ + 0.09, trim); K.b(u - ww / 2, u + ww / 2, min(v, v + s * 0.065), max(v, v + s * 0.065), z, z + wh_, gl); K.b(u - 0.03, u + 0.03, min(v, v + s * 0.08), max(v, v + s * 0.08), z, z + wh_, trim); K.b(u - ww / 2, u + ww / 2, min(v, v + s * 0.08), max(v, v + s * 0.08), z + wh_ / 2 - 0.03, z + wh_ / 2 + 0.03, trim)
        else:
            s = -1 if face == "W" else 1
            K.b(min(u, u + s * t), max(u, u + s * t), v - ww / 2 - 0.09, v + ww / 2 + 0.09, z - 0.09, z + wh_ + 0.09, trim); K.b(min(u, u + s * 0.065), max(u, u + s * 0.065), v - ww / 2, v + ww / 2, z, z + wh_, gl); K.b(min(u, u + s * 0.08), max(u, u + s * 0.08), v - 0.03, v + 0.03, z, z + wh_, trim)
    for f in range(storeys):
        z = f * h + 0.95
        if back:
            if f:
                for u in (-a * 0.62, 0.0, a * 0.62): win(u, b, z, 1.5, 1.25, "N")
                win(-a, 0.0, z, 1.1, 1.2, "W"); win(a, 0.0, z, 1.1, 1.2, "E")
            continue
        for u in (-a * 0.62, 0.0, a * 0.62): win(u, b, z, 1.5, 1.25, "N")
        for v in (-b * 0.45, b * 0.45): win(-a, v, z, 1.1, 1.2, "W"); win(a, v, z, 1.1, 1.2, "E")
        if f or not garage: win(gx, -b - 1.4, z, 1.8, 1.3, "S")
        for u in ((-gx, -gx * 0.25) if a > 4 else (-gx,)): win(u, -b, z, 1.4, 1.25, "S") if abs(u - gx) > 3.2 else None
    if garage and not back:
        K.b(gx - 1.45, gx + 1.45, -b - 1.46, -b - 1.40, 0.0, 2.35, trim); K.b(gx - 1.30, gx + 1.30, -b - 1.49, -b - 1.46, 0.0, 2.20, (0.86, 0.85, 0.81, 1.0))
        for q in range(3): K.b(gx - 1.30, gx + 1.30, -b - 1.50, -b - 1.49, 0.53 + q * 0.55, 0.56 + q * 0.55, (0.70, 0.69, 0.66, 1.0))
    if not back:
        dx = -gx * 0.62
        K.b(dx - 0.55, dx + 0.55, -b - 0.06, -b, 0.0, 2.25, trim); K.b(dx - 0.45, dx + 0.45, -b - 0.09, -b - 0.06, 0.0, 2.10, ((0.40, 0.24, 0.18, 1.0), (0.22, 0.34, 0.40, 1.0), (0.50, 0.20, 0.18, 1.0))[seed % 3]); K.b(dx - 1.2, dx + 1.2, -b - 1.4, -b, 0.0, 0.12, CONC); K.b(dx - 1.3, dx + 1.3, -b - 1.5, -b, 2.45, 2.58, roof)
        for s in (-1, 1): K.b(dx + s * 1.1 - 0.06, dx + s * 1.1 + 0.06, -b - 1.36, -b - 1.24, 0.12, 2.45, trim)
    K.b(-gx * 1.1 - 0.35, -gx * 1.1 + 0.35, 0.3, 0.9, hh, hh + rh + 0.55, (0.56, 0.38, 0.31, 1.0)); K.b(-gx * 1.1 - 0.42, -gx * 1.1 + 0.42, 0.23, 0.97, hh + rh + 0.55, hh + rh + 0.65, (0.46, 0.32, 0.26, 1.0))
    K.at()


HOUSE_WALLS = ((0.90, 0.85, 0.75, 1.0), (0.84, 0.80, 0.72, 1.0), (0.92, 0.88, 0.82, 1.0), (0.80, 0.70, 0.60, 1.0), (0.86, 0.83, 0.80, 1.0), (0.76, 0.62, 0.52, 1.0))
HOUSE_ROOFS = ((0.52, 0.36, 0.28, 1.0), (0.44, 0.40, 0.37, 1.0), (0.60, 0.38, 0.28, 1.0), (0.38, 0.36, 0.36, 1.0))


def build_street_2026_10():
    """What the south glass looks at (2026-10-06): the lot running out
    to Gallatin, the curb and the sidewalk, four lanes, the median with
    its crepe myrtles, and across the intersection the Kwik Stop's red front —
    "Sam ... has been parked in the Kwik Stop lot for eleven minutes,
    watching the Gas & Go through her windshield". Draft 8: all of it 5 m
    farther off (SY), on to the horizon east and west, with Fifth crossing at
    the lot's corner under its signals, the Kwik Stop a building with a
    front instead of a painted board, and shops and houses beside it."""
    line = (0.92, 0.90, 0.80, 1.0)
    walk, kerb = (0.74, 0.72, 0.68, 1.0), (0.70, 0.70, 0.68, 1.0)
    from _props.streets import make_cut_curb
    # (pass 421) the lot's driveways onto Gallatin, cut to a 2 cm lip; a third past the wash
    lot_ways = [(-16.0, -10.0), (8.0, 14.0), (24.0, 31.0)]
    make_cut_curb("Lot_Curb", LOT_W, 60.0, -13.75 + SY, -13.45 + SY, -0.05, 0.17, lot_ways + [(42.0, 50.0)], lip=0.02, wing=1.0, color=kerb)
    make_cut_curb("Lot_Sidewalk", LOT_W - 2.4, 60.0, -15.5 + SY, -13.7 + SY, 0.0, 0.10, lot_ways + [(42.0, 50.0)], lip=0.02, wing=1.0, color=walk)
    make_box("Gallatin_Road", (0.0, GAL_Y, -0.05), (340.0, 2 * GAL_HW, 0.10), (0.24, 0.24, 0.26, 1.0))
    make_box("Fifth_Road_N", (FIFTH_X, (GAL_Y + GAL_HW + 160.0) / 2.0, -0.05), (2 * FIFTH_HW, 160.0 - GAL_Y - GAL_HW, 0.10), (0.25, 0.25, 0.27, 1.0))
    make_box("Fifth_Road_S", (FIFTH_X, (GAL_Y - GAL_HW - 170.0) / 2.0, -0.05), (2 * FIFTH_HW, 170.0 + GAL_Y - GAL_HW, 0.10), (0.25, 0.25, 0.27, 1.0))
    make_cut_curb("Gallatin_Far_Sidewalk", LOT_W - 2.7, 100.0, -30.7 + SY, -28.5 + SY, 0.0, 0.10, [(-7.0, -1.0), (13.0, 19.0), (30.0, 36.0)],
                  lip=0.02, wing=1.0, color=walk)
    K = Kit("Street_Marks")
    fw, fe = FIFTH_X - FIFTH_HW, FIFTH_X + FIFTH_HW
    for k in range(-20, 21):
        x = k * 8.0
        if fw - 6.0 < x < fe + 6.0 or fw - 6.0 < x + 3.0 < fe + 6.0: continue
        for y in (GAL_Y + 3.2, GAL_Y - 3.2): K.b(x, x + 3.0, y - 0.07, y + 0.07, 0.0, 0.006, line)
    for a, b in ((-170.0, fw - 4.0), (fe + 4.0, 170.0)):
        for y in (GAL_Y + 1.30, GAL_Y - 1.30, GAL_Y + 6.3, GAL_Y - 6.3): K.b(a, b, y - 0.06, y + 0.06, 0.0, 0.006, YELLOW if abs(y - GAL_Y) < 2 else line)
    for a, b in ((GAL_Y + GAL_HW + 4.0, 150.0), (-170.0, GAL_Y - GAL_HW - 4.0)):
        for d in (-0.14, 0.14): K.b(FIFTH_X + d - 0.05, FIFTH_X + d + 0.05, a, b, 0.0, 0.006, YELLOW)
    # stop bars and crosswalks on the four arms
    for s, y in ((1, GAL_Y + GAL_HW), (-1, GAL_Y - GAL_HW)):
        for q in range(12): K.b(fw + 0.35 + q * 0.95, fw + 0.80 + q * 0.95, y + s * 0.2, y + s * 2.4, 0.0, 0.007, line)
        K.b(FIFTH_X - FIFTH_HW + 0.2 if s > 0 else FIFTH_X + 0.3, FIFTH_X - 0.3 if s > 0 else FIFTH_X + FIFTH_HW - 0.2, y + s * 2.9, y + s * 3.3, 0.0, 0.007, line)
    for s, x in ((1, fe), (-1, fw)):
        for q in range(13): K.b(x + s * 0.2, x + s * 2.4, GAL_Y - GAL_HW + 0.4 + q * 1.0, GAL_Y - GAL_HW + 0.85 + q * 1.0, 0.0, 0.007, line)
        K.b(x + s * 2.9, x + s * 3.3, GAL_Y + (0.3 if s > 0 else -GAL_HW + 0.2), GAL_Y + (GAL_HW - 0.2 if s > 0 else -0.3), 0.0, 0.007, line)
    # the walks of Fifth and of Gallatin past it, with their kerbs
    n1, s1 = GAL_Y + GAL_HW, GAL_Y - GAL_HW
    for x0, x1, y0, y1 in ((fe + 0.2, LOT_W, n1 + 0.2, 60.0), (fw - 2.4, fw - 0.2, n1 + 0.2, 60.0), (fe + 0.2, fe + 2.4, -120.0, s1 - 0.2), (fw - 2.4, fw - 0.2, -120.0, s1 - 0.2), (-170.0, fw - 2.4, n1 + 0.2, n1 + 2.2), (-170.0, fw - 2.4, s1 - 2.2, s1 - 0.2), (60.0, 170.0, n1 + 0.2, n1 + 2.2), (100.0, 170.0, s1 - 2.2, s1 - 0.2)):
        K.b(x0, x1, y0, y1, 0.0, 0.10, walk)
    for x0, x1, y0, y1 in ((fe, fe + 0.2, n1, 60.0), (fw - 0.2, fw, n1, 60.0), (fe, fe + 0.2, -120.0, s1), (fw - 0.2, fw, -120.0, s1), (-170.0, fw - 0.2, n1, n1 + 0.2), (-170.0, fw - 0.2, s1 - 0.2, s1), (fe + 0.2, LOT_W, n1, n1 + 0.2), (60.0, 170.0, n1, n1 + 0.2), (fe + 0.2, 170.0, s1 - 0.2, s1)):
        K.b(x0, x1, y0, y1, 0.0, 0.13, kerb)
    for i in [i for i in range(28) if not any(a < LOT_W + 0.2 + i * 1.95 < b for a, b in ((-15.5, -9.5), (8.0, 13.9), (23.5, 31.5)))]: K.b(LOT_W + 0.2 + i * 1.95, LOT_W + 0.22 + i * 1.95 + 0.02, n1 + 0.2, n1 + 1.8, 0.100, 0.103, shade(walk, 0.74))
    # manholes, patches
    for x, y in ((-6.0, GAL_Y + 4.6), (15.0, GAL_Y - 4.7), (FIFTH_X + 2.6, -8.0)): K.cyl(x, y, 0.004, 0.38, 0.012, (0.36, 0.36, 0.37, 1.0), n=16)
    for x, y, w, l in ((4.0, GAL_Y + 4.8, 5.0, 1.8), (-14.0, GAL_Y - 4.6, 3.5, 2.2), (FIFTH_X - 2.8, 3.0, 2.0, 5.0)): K.flat([(x - w / 2, y - l / 2), (x + w / 2, y - l / 2 + 0.1), (x + w / 2 - 0.1, y + l / 2), (x - w / 2 + 0.05, y + l / 2 - 0.05)], 0.0, 0.004, (0.20, 0.20, 0.22, 1.0))
    # the median: kerbed beds of grass and lantana, broken at Fifth
    for a, b in ((-170.0, fw - 5.0), (fe + 5.0, 170.0)):
        K.b(a, b, GAL_Y - 1.1, GAL_Y + 1.1, 0.0, 0.15, kerb); K.b(a + 0.2, b - 0.2, GAL_Y - 0.92, GAL_Y + 0.92, 0.15, 0.20, (0.40, 0.50, 0.28, 1.0))
    for i in range(20):
        x = -17.0 + i * 3.1
        K.blob(x, GAL_Y + 0.35 * (1 if i % 2 else -1), 0.36, 0.44, ((0.34, 0.44, 0.24, 1.0), (0.40, 0.46, 0.24, 1.0), (0.80, 0.56, 0.28, 1.0))[i % 3], squash=0.75, noise=0.18, seed=200 + i, rings=4, seg=7)
    K.done()
    make_box("Gallatin_Median", (20.0, GAL_Y, 0.10), (70.0, 1.8, 0.19), (0.40, 0.50, 0.28, 1.0))
    # crepe myrtles down the median, in bloom (Andy, 2026-12-24: no palms here, the text's trees are crepe myrtles and live oaks)
    for k in range(6):
        M = Kit(f"Gallatin_Median_Myrtle_{k}")
        M.myrtle(-16.0 + k * 9.5, GAL_Y + 0.12 * (-1) ** k, 5.0 + 0.45 * (k % 3), 1.75 + 0.15 * (k % 2), seed=40 + k, z=0.19, bloom=((0.80, 0.42, 0.52, 1.0), (0.86, 0.62, 0.70, 1.0))[k % 3 == 1])
        M.done()
    build_signals_2026_12()
    # the Kwik Stop across the intersection: its lot, its red front, its canopy
    ky = -46.0 + SY
    make_box("KwikStop_Lot", (6.0, -38.0 + SY + 0.35, -0.045), (30.0, 14.7, 0.11), (0.27, 0.27, 0.29, 1.0))
    make_box("KwikStop_Front_Wall", (6.0, ky - 2.35, 2.0), (18.0, 4.5, 4.1), (0.90, 0.88, 0.84, 1.0))
    make_box("KwikStop_Front_Band", (6.0, ky + 0.19, 3.55), (18.2, 0.62, 0.80), (0.78, 0.14, 0.12, 1.0))
    make_box("KwikStop_Front_Glass", (6.0, ky - 0.07, 1.50), (12.6, 0.08, 2.40), (0.26, 0.32, 0.36, 1.0))
    make_box("KwikStop_Canopy_Roof", (6.0, -38.0 + SY, 4.6), (12.0, 6.0, 0.4), (0.92, 0.90, 0.86, 1.0))
    make_box("KwikStop_Canopy_Band", (6.0, -35.0 + SY, 4.6), (12.2, 0.12, 0.55), (0.78, 0.14, 0.12, 1.0))
    for sx in (1.0, 11.0):
        make_cyl(f"KwikStop_Canopy_Post_{sx:.0f}", (sx, -38.0 + SY, 2.2), 0.18, 4.4, (0.78, 0.78, 0.76, 1.0), segments=12)
    make_box("KwikStop_Sign_Pole", (-7.0, -33.0 + SY, 3.5), (0.3, 0.3, 7.0), (0.50, 0.50, 0.50, 1.0))
    make_box("KwikStop_Sign", (-7.0, -33.0 + SY, 6.6), (2.4, 0.3, 1.4), (0.78, 0.14, 0.12, 1.0))
    Q = Kit("KwikStop_Trim")
    red, cream = (0.78, 0.14, 0.12, 1.0), (0.92, 0.90, 0.86, 1.0)
    Q.b(-3.0, 15.0, ky - 0.10, ky + 0.06, 0.0, 0.42, (0.62, 0.42, 0.34, 1.0)); Q.cb(-3.15, 15.15, ky - 4.7, ky + 0.55, 4.05, 4.20, cream, 0.03)
    for i in range(9): Q.b(-0.30 + i * 1.575 - 0.04, -0.30 + i * 1.575 + 0.04, ky - 0.03, ky + 0.05, 0.30, 2.70, (0.80, 0.80, 0.78, 1.0))
    Q.b(-0.3, 12.3, ky - 0.03, ky + 0.05, 2.12, 2.20, (0.80, 0.80, 0.78, 1.0)); Q.b(4.4, 7.6, ky - 0.03, ky + 0.07, 0.10, 0.42, (0.30, 0.36, 0.40, 1.0))
    for i, x in enumerate((0.4, 2.0, 3.4, 8.6, 10.2, 11.5)): Q.b(x, x + 0.9, ky - 0.035, ky - 0.025, 0.5, 1.3 + 0.2 * (i % 3), ((0.78, 0.56, 0.34, 1.0), (0.50, 0.56, 0.60, 1.0), (0.70, 0.30, 0.24, 1.0))[i % 3])
    for x in (-2.4, 13.4): Q.cb(x, x + 1.1, ky + 0.06, ky + 0.80, 0.0, 1.7, (0.90, 0.92, 0.94, 1.0), 0.03)
    for a in ((-0.1, 12.1, -41.06, -40.94), (-0.1, 0.02, -41.0, -35.0), (11.98, 12.1, -41.0, -35.0)): Q.b(a[0], a[1], a[2] + SY, a[3] + SY, 4.32, 4.87, red)
    for x in (3.6, 8.4):
        Q.b(x - 0.6, x + 0.6, -39.6 + SY, -36.4 + SY, 0.0, 0.16, CONC); Q.cb(x - 0.28, x + 0.28, -38.5 + SY, -37.5 + SY, 0.16, 2.0, (0.86, 0.52, 0.24, 1.0), 0.04)
    for i in range(6): Q.b(-5.5 + i * 2.8, -5.42 + i * 2.8, ky + 0.9, ky + 5.4, 0.010, 0.016, line) if i in (0, 1, 2, 5) else None
    Q.done()
    # Sam's Corolla in the Kwik Stop lot, nose to the street
    from _props.vehicles import make_car
    make_car("Corolla", -1.0, -36.0 + SY, 4.4, (0.60, 0.64, 0.68, 1.0), along="Y")
    _join("Corolla")
    # the houses past it, the sky line
    H = Kit("Far_Row")
    for k in range(5):
        cx = -24.0 + k * 12.0
        make_box(f"Far_House_{k}", (cx, -60.0, 2.4), (9.0, 7.0, 4.8), (0.92, 0.88, 0.80, 1.0))
        D = Kit(f"Far_House_{k}_Roof")
        D.gable(cx - 4.9, cx + 4.9, -64.0, -56.0, 4.75, 7.4, HOUSE_ROOFS[k % 4]); D.b(cx - 4.95, cx + 4.95, -56.05, -55.95, 4.62, 4.84, (0.93, 0.92, 0.88, 1.0)); D.b(cx + 1.4, cx + 2.1, -61.0, -60.2, 5.5, 8.0, (0.56, 0.38, 0.31, 1.0))
        for z in (0.9, 3.2):
            for u in (-3.0, -0.9, 1.2, 3.2):
                if z < 1 and u == 1.2: D.b(cx + u - 0.5, cx + u + 0.5, -56.5, -56.44, 0.0, 2.1, (0.40, 0.26, 0.20, 1.0)); continue
                D.b(cx + u - 0.68, cx + u + 0.68, -56.5, -56.45, z - 0.1, z + 1.3, (0.93, 0.92, 0.88, 1.0)); D.b(cx + u - 0.58, cx + u + 0.58, -56.5, -56.435, z, z + 1.2, (0.30, 0.36, 0.42, 1.0))
        D.done()
    H.done()
    for k in range(3):
        make_cyl(f"Street_Light_{k}_Pole", (-12.0 + k * 14.0, -15.2 + SY, 4.0), 0.10, 8.0, (0.50, 0.50, 0.52, 1.0), segments=10)
        make_box(f"Street_Light_{k}_Arm", (-12.0 + k * 14.0, -16.2 + SY, 7.9), (0.12, 2.0, 0.12), (0.50, 0.50, 0.52, 1.0))
        make_box(f"Street_Light_{k}_Head", (-12.0 + k * 14.0, -17.1 + SY, 7.8), (0.30, 0.60, 0.15), (0.40, 0.40, 0.42, 1.0))


def _join(prefix):
    """a thing of many parts becomes one mesh (vertex colours kept)"""
    from _props.geometry import join_prefix
    join_prefix(prefix)


def build_signals_2026_12():
    """The signals where Fifth crosses Gallatin (ch 1: "across the intersection with Fifth"):
    four poles, their arms over the lanes, heads with hoods, blades without names, lamps."""
    K = Kit("Signals")
    grey, dk = (0.56, 0.58, 0.60, 1.0), (0.13, 0.14, 0.15, 1.0)
    fw, fe, n1, s1 = FIFTH_X - FIFTH_HW, FIFTH_X + FIFTH_HW, GAL_Y + GAL_HW, GAL_Y - GAL_HW

    def head(x, y, z, a):
        K.at(x, y, a)
        K.b(-0.17, 0.17, -0.12, 0.10, z - 0.52, z + 0.52, dk); K.b(-0.26, 0.26, 0.10, 0.12, z - 0.62, z + 0.62, dk)
        for q, c in enumerate(((0.86, 0.20, 0.14, 1.0), (0.50, 0.38, 0.12, 1.0), (0.12, 0.32, 0.20, 1.0))):
            K.cyl(0.0, -0.13, z + 0.33 - q * 0.33, 0.115, 0.03, c, n=10, axis="Y"); K.b(-0.13, 0.13, -0.32, -0.12, z + 0.455 - q * 0.33, z + 0.475 - q * 0.33, dk)
        K.at()
    for x, y, dx, dy, L in ((fe + 1.0, n1 + 1.2, 0, -1, 7.2), (fw - 1.0, s1 - 1.2, 0, 1, 7.2), (fw - 1.2, n1 + 1.0, 1, 0, 7.0), (fe + 1.2, s1 - 1.0, -1, 0, 7.0)):
        K.cyl(x, y, 0.20, 0.26, 0.40, shade(grey, 0.9), n=10); K.cyl(x, y, 3.4, 0.15, 6.8, grey, n=9, r1=0.10)
        K.tube([(x, y, 5.7), (x + dx * L * 0.5, y + dy * L * 0.5, 6.05), (x + dx * L, y + dy * L, 6.15)], 0.075, grey, 6)
        for t in (0.62, 0.97): head(x + dx * L * t + (0 if dx else 0.0), y + dy * L * t, 6.05, (math.pi / 2 if dy < 0 else -math.pi / 2) if dy else (0.0 if dx < 0 else math.pi))
        K.b(x + dx * L * 0.28 - (0.75 if dx else 0.02), x + dx * L * 0.28 + (0.75 if dx else 0.02), y + dy * L * 0.28 - (0.75 if dy else 0.02), y + dy * L * 0.28 + (0.75 if dy else 0.02), 6.02, 6.36, (0.12, 0.40, 0.28, 1.0))
        K.tube([(x, y, 6.7), (x + dx * 1.2, y + dy * 1.2, 8.4), (x + dx * 2.4, y + dy * 2.4, 8.6)], 0.05, grey, 5); K.cb(x + dx * 2.5 - 0.22, x + dx * 2.5 + 0.22, y + dy * 2.5 - 0.22, y + dy * 2.5 + 0.22, 8.52, 8.66, grey, 0.03)
        K.cb(x - 0.13, x + 0.13, y + 0.10, y + 0.30, 2.5, 2.95, dk, 0.02); K.cb(x - 0.07, x + 0.07, y + 0.13, y + 0.20, 1.0, 1.25, YELLOW, 0.01)
    K.cb(fe + 1.5, fe + 2.1, n1 + 1.7, n1 + 2.1, 0.10, 1.35, (0.70, 0.72, 0.72, 1.0), 0.03)         # the controller's cabinet
    # a hydrant and a post box on the near corner
    K.lathe(LOT_W - 0.7, n1 + 0.7, 0.10, [(0.0, 0.0), (0.16, 0.0), (0.16, 0.05), (0.10, 0.07), (0.10, 0.48), (0.14, 0.50), (0.14, 0.56), (0.10, 0.64), (0.03, 0.70), (0.0, 0.70)], (0.80, 0.62, 0.18, 1.0), n=12); K.cyl(LOT_W - 0.7, n1 + 0.7, 0.48, 0.055, 0.40, (0.80, 0.62, 0.18, 1.0), n=10, axis="X")
    K.done()


def build_beyond_2026_12():
    """Everything past the lot (draft 8). West over Fifth a row of shops under awnings; across
    Gallatin shops either side of the Kwik Stop; north, behind the board fence, the backs of
    Harmony Creek's houses with their trees; more roofs behind those; and round it all two rows
    of crowns, so that no window and no gap between two walls ends in nothing."""
    fw, fe, n1, s1 = FIFTH_X - FIFTH_HW, FIFTH_X + FIFTH_HW, GAL_Y + GAL_HW, GAL_Y - GAL_HW
    S = Kit("Shops_Beyond")
    # west of Fifth, facing east: built along local x, turned a quarter
    S.at(fw - 9.0, -2.0, math.pi / 2)
    _fronts(S, -15.0, 13.0, 0.0, 4.9, (0.80, 0.72, 0.62, 1.0), (0.38, 0.30, 0.26, 1.0), face=-1, n=5, depth=11.0, awn=((0.46, 0.22, 0.18, 1.0), (0.24, 0.36, 0.34, 1.0), (0.70, 0.58, 0.36, 1.0)))
    S.at()
    S.b(fw - 9.0, fw - 2.4, -20.0, 16.0, 0.0, 0.03, ASPH)
    for i in range(9): S.b(fw - 8.8, fw - 4.6, -16.0 + i * 3.0 - 0.05, -16.0 + i * 3.0 + 0.05, 0.03, 0.036, PAINT)
    # across Gallatin: east of the Kwik Stop a strip, west of it a brick corner shop with a hipped roof
    _fronts(S, 24.0, 58.0, -47.5, 5.0, (0.86, 0.80, 0.70, 1.0), (0.56, 0.62, 0.60, 1.0), face=1, n=6, depth=8.5)
    S.b(21.2, 100.0, -47.5, s1 - 2.2, 0.0, 0.03, (0.27, 0.27, 0.29, 1.0))
    for i in range(12): S.b(24.0 + i * 2.8 - 0.05, 24.0 + i * 2.8 + 0.05, -46.5, -41.8, 0.03, 0.036, PAINT)
    _fronts(S, -21.5, -10.5, -44.0, 4.4, (0.66, 0.42, 0.34, 1.0), (0.90, 0.86, 0.76, 1.0), face=1, n=3, depth=9.0, awn=((0.26, 0.38, 0.32, 1.0),))
    S.hip(-22.1, -9.9, -53.4, -43.6, 4.55, 6.9, (0.40, 0.36, 0.34, 1.0), 4.0)
    S.b(-22.0, -9.5, -44.0, s1 - 2.2, 0.0, 0.03, (0.62, 0.61, 0.58, 1.0))
    # south-west corner: a white two-storey office with a flat roof, windows in rows
    for z in (0.0, 3.6):
        S.b(fw - 26.0, fw - 7.0, -56.0, -42.0, z, z + 3.6, (0.88, 0.86, 0.80, 1.0)); S.b(fw - 26.15, fw - 6.85, -56.15, -41.85, z + 3.45, z + 3.65, (0.72, 0.66, 0.56, 1.0))
        for i in range(8):
            x = fw - 24.6 + i * 2.35
            S.b(x, x + 1.5, -42.0, -41.95, z + 1.0, z + 2.8, (0.30, 0.38, 0.44, 1.0)); S.b(x - 0.08, x + 1.58, -42.0, -41.90, z + 0.86, z + 1.0, (0.94, 0.92, 0.88, 1.0)); S.b(x + 0.72, x + 0.78, -41.97, -41.92, z + 1.0, z + 2.8, (0.90, 0.88, 0.84, 1.0))
        for i in range(5):
            y = -54.6 + i * 2.6
            S.b(fw - 7.0, fw - 6.95, y, y + 1.6, z + 1.0, z + 2.8, (0.30, 0.38, 0.44, 1.0)); S.b(fw - 7.0, fw - 6.90, y - 0.08, y + 1.68, z + 0.86, z + 1.0, (0.94, 0.92, 0.88, 1.0))
    S.cb(fw - 26.2, fw - 6.8, -56.2, -41.8, 7.2, 7.6, (0.80, 0.78, 0.72, 1.0), 0.04)
    # past the lube shop, on the same side, one more low front
    _fronts(S, 62.0, 88.0, -8.0, 4.8, (0.78, 0.76, 0.70, 1.0), (0.34, 0.42, 0.52, 1.0), face=-1, n=4, depth=12.0)
    S.b(59.5, 100.0, n1 + 2.2, -8.0, 0.0, 0.03, (0.30, 0.30, 0.31, 1.0))
    S.done()
    # the suburb: rows of houses north, north-west, and behind the shops
    H = Kit("Houses_North")
    for i in range(8):                                                    # their backs and yards to the fence
        _house(H, -26.0 + i * 13.0 + (0.8 if i % 2 else -0.4), 28.0 + (1.2 if i % 3 == 0 else 0.0), math.pi, 10.4, 7.6, 2.9, HOUSE_WALLS[i % 6], HOUSE_ROOFS[(i * 3) % 4], seed=i, storeys=2 if i in (1, 4, 6) else 1, back=True)
    H.done()
    H = Kit("Houses_Far")
    spots = [(-34.0 + i * 14.0, 52.0 + 2.0 * (i % 2), 0.0) for i in range(8)] + [(fw - 30.0, -8.0 + i * 14.0, math.pi / 2) for i in range(4)] \
        + [(38.0 + i * 13.5, -64.0, math.pi) for i in range(3)] + [(68.0, 16.0 + i * 14.0, -math.pi / 2) for i in range(2)] + [(-46.0 - i * 14.0, -70.0, math.pi) for i in range(2)]
    for i, (x, y, a) in enumerate(spots):
        w, d, st = 10.0 + (i % 3) * 0.8, 7.6, 2 if i % 3 == 1 else 1
        H.at(x, y, a)
        c, r = HOUSE_WALLS[(i * 5) % 6], HOUSE_ROOFS[(i * 3 + 1) % 4]
        hh = 2.9 * st
        H.b(-w / 2, w / 2, -d / 2, d / 2, 0.0, hh, c); H.gable(-w / 2 - 0.45, w / 2 + 0.45, -d / 2 - 0.55, d / 2 + 0.55, hh, hh + 2.3, r); H.gable(-w * 0.30 - 2.4, -w * 0.30 + 2.4, -d / 2 - 1.2, 0.0, hh, hh + 1.9, r, ridge="Y"); H.b(-w * 0.30 - 2.0, -w * 0.30 + 2.0, -d / 2 - 0.9, -d / 2, 0.0, hh, shade(c, 1.05))
        for z in ([1.0, 3.9] if st == 2 else [1.0]):
            for u in (-3.2, 0.4, 3.0):
                for s in (-1,):
                    v = s * d / 2 - (0.9 if s < 0 and u < -1 else 0.0)
                    H.b(u - 0.75, u + 0.75, min(v, v + s * 0.05), max(v, v + s * 0.05), z - 0.08, z + 1.28, (0.93, 0.92, 0.88, 1.0)); H.b(u - 0.65, u + 0.65, min(v, v + s * 0.07), max(v, v + s * 0.07), z, z + 1.2, (0.30, 0.36, 0.42, 1.0))
        H.b(w * 0.22, w * 0.22 + 0.7, 0.4, 1.0, hh, hh + 2.7, (0.56, 0.38, 0.31, 1.0)); H.at()
    H.done()
    # trees: the yards behind the fence, the streets, beside the shops
    T = Kit("Trees_Beyond")
    near = [(-22.0 + i * 8.6 + (1.5 if i % 2 else 0.0), 20.2 + 1.8 * ((i * 5) % 3), 7.0 + (i * 7) % 4, 2.6 + 0.3 * ((i * 3) % 4)) for i in range(8)] \
        + [(37.0, 12.0, 8.5, 3.4), (44.0, 13.5, 8.0, 3.2), (56.0, 11.0, 8.8, 3.5), (fw - 5.6, 16.5, 7.4, 2.9), (fw - 6.0, -17.8, 7.0, 2.7), (-24.0, -40.0, 7.6, 3.0), (-8.0, -52.0, 8.6, 3.4), (18.6, -44.5, 7.6, 3.0), (20.0, -53.0, 9.0, 3.6), (57.5, -15.0, 7.0, 2.8), (fe + 1.4, 22.0, 7.2, 2.8), (fe + 1.4, 34.0, 7.6, 3.0)]
    for i, (x, y, h, r) in enumerate(near):
        T.tree(x, y, h, r, seed=300 + i, col=((0.30, 0.42, 0.22, 1.0), (0.34, 0.44, 0.24, 1.0), (0.26, 0.38, 0.22, 1.0))[i % 3], lobes=4)
    T.done()
    # two rings of crowns: the nearer in clumps between the roofs, the farther closing the horizon
    R = Kit("Treeline")
    c0 = (4.0, -8.0)
    for ring, (dist, step, h0, h1, col) in enumerate(((78.0, 9.5, 8.0, 12.5, (0.33, 0.44, 0.27, 1.0)), (112.0, 11.0, 11.0, 16.0, (0.42, 0.52, 0.40, 1.0)), (150.0, 14.0, 15.0, 21.0, (0.54, 0.62, 0.56, 1.0)))):
        n = int(math.tau * dist / step)
        for i in range(n):
            a = math.tau * i / n
            k, q = _G._h01g(i, ring, 12), _G._h01g(i, ring + 5, 13)
            d = dist + 9.0 * (k - 0.5)
            x, y = c0[0] + math.cos(a) * d, c0[1] + math.sin(a) * d
            on_road = (abs(y - GAL_Y) < 9.5) or (abs(x - FIFTH_X) < 8.5)
            if on_road and ring < 2: continue
            h = h0 + (h1 - h0) * q
            r = step * (0.74 + 0.30 * k)
            m_, lv = (7, ((0.0, 0.80), (0.42, 1.0), (0.80, 0.66), (1.0, 0.18))) if ring == 0 else (6, ((0.0, 0.92), (0.55, 0.94), (1.0, 0.30)))
            pts = [(math.cos(math.tau * j / m_ + k) * r * f * (0.88 + 0.24 * _G._h01g(i * 7 + j, ring, 3)), math.sin(math.tau * j / m_ + k) * r * f, h * z * (0.94 + 0.12 * _G._h01g(i + j * 3, ring, 4) if z > 0.5 else 1.0)) for z, f in lv for j in range(m_)]
            F = [[(len(lv) - 1) * m_ + j for j in range(m_)]] + [[m * m_ + j, m * m_ + (j + 1) % m_, (m + 1) * m_ + (j + 1) % m_, (m + 1) * m_ + j] for m in range(len(lv) - 1) for j in range(m_)]
            R.at(x, y, 0.0); R.raw(pts, F, shade(col, 0.88 + 0.24 * q)); R.at()
    R.done()


# ════════════════════════════════════════════════════════════════
# EXPORT
# ════════════════════════════════════════════════════════════════
def export_glb():
    out_dir = os.path.normpath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), OUTPUT_DIR))
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, OUTPUT_NAME)
    print(f"\n[build_nexcorp_gas_go] exporting to {out_path}")
    # (pass 379) every closed shell wound inward is turned outward at this
    # last step: wheels, ferns, roofs, berms (see turn_closed_meshes_outward)
    from _props.geometry import turn_closed_meshes_outward
    turn_closed_meshes_outward()
    try:    # one mesh per stocked fixture (2026-10-07, _props.geometry.join_stock)
        from _props.geometry import join_stock
        join_stock()
    except Exception as _e:
        print("[join_stock] skipped:", _e)
    bpy.ops.object.select_all(action='SELECT')
    base = {'filepath': out_path, 'export_format': 'GLB',
            'use_selection': False, 'export_apply': True,
            'export_lights': False, 'export_cameras': False}
    rna = bpy.ops.export_scene.gltf.get_rna_type()
    legacy = {}
    if 'export_colors' in rna.properties: legacy['export_colors'] = True
    # vertex colours on EVERY exporter version (2026-09-24: newer glTF
    # exporters dropped `export_colors`; their default exports colours only
    # for meshes whose material reads them, and ours have no material —
    # the 09-24 sheet rendered 30 rebuilt rooms white). Mirrors
    # _props.geometry.gltf_color_kwargs.
    try:
        if 'ACTIVE' in [e.identifier for e in rna.properties['export_vertex_color'].enum_items]:
            legacy['export_vertex_color'] = 'ACTIVE'
    except Exception:
        pass
    if 'export_active_vertex_color_when_no_material' in rna.properties:
        legacy['export_active_vertex_color_when_no_material'] = True
    if 'export_normals' in rna.properties: legacy['export_normals'] = True
    try:
        bpy.ops.export_scene.gltf(**base, **legacy)
        try:   # COLOR_0 read-back + correction (2026-09-24 · the washed-white rooms)
            import sys as _s, os as _o
            _d = _o.path.dirname(_o.path.abspath(__file__))
            for _c in (_d, _o.path.dirname(_d)):
                if _o.path.isdir(_o.path.join(_c, "_props")) and _c not in _s.path:
                    _s.path.insert(0, _c)
            from _props.glb_colorfix import postfix as _colorfix
            _colorfix(base["filepath"], bpy)
        except Exception as _e:
            print("[glb_colorfix] skipped:", _e)
    except Exception as e:
        print(f"[build_nexcorp_gas_go] ✗ EXPORT FAILED: {e}")
        raise
    if os.path.exists(out_path):
        print(f"[build_nexcorp_gas_go] ✓ wrote {out_path} ({os.path.getsize(out_path)} bytes)")


def build_hero_props_2026_09():
    """HERO PROPS FOR THE BLIND CUES (shot_marker_audit, 2026-09-01).

    Five distinct cues; the phone cue aims at the existing
    Office_Phone (Skip's dispatch line). Built:

    - THE BLACK PICKUP ("a black pickup truck with Louisiana
      plates ... pulls around to the lot behind the car wash,
      which is ... not visible from the street or from the
      counter window"): on a back-lot pad north-east of the
      building — body, cab, tailgate, Louisiana plate, four
      wheels.
    - THE ENVELOPE ("a small manila envelope ... not sealed"):
      flat in the pickup's bed — the hand-off's residue.
    - THE THERMOMETER (stuck at 97 for three summers): a round
      dial + needle on the nearest canopy post.
    - THE FOLDER ("a folder on his workstation labeled
      PENDING — R"): manila folder + tab on the office desk.
    """
    black = (0.10, 0.10, 0.11, 1.0)
    manila = (0.82, 0.72, 0.50, 1.0)
    # ── THE BLACK PICKUP · back lot, NE of the building ──
    # (pass 372) the pad runs east under the van's space; the pickup is the
    # shared pickup in black (it was three boxes and four cylinders), nose
    # north, its tail and the Louisiana plate to the lot.
    # (draft 8) the pad itself is laid with the rest of the ground: build_ground_2026_12
    build_black_pickup(8.6, 1.6)
    make_box("Pickup_Plate_Louisiana", (8.6, -0.906, 0.62), (0.30, 0.008, 0.15),
             (0.86, 0.84, 0.76, 1.0))
    # ── THE ENVELOPE · flat in the bed ──
    # (pass 436) ON the bed floor (the kit pickup's deck, z0 + 1.04): at 1.0075 it lay
    # 3 cm inside the body, its picture with it (hero_art_placement COVERED 100 %)
    make_box("Pickup_Bed_Manila_Envelope", (8.6, 0.10, 1.0415), (0.24, 0.16, 0.003), manila)
    build_handoff_2026_11()
    # ── THE THERMOMETER · on the SW canopy post ──
    # (pass 493) the canopy's posts moved with its islands: the one nearest
    # the door is at x -4.0 now (it was -3.5)
    make_cyl("Lot_Thermometer", (-4.0, -1.78, 1.70), 0.09, 0.030,
             (0.92, 0.90, 0.85, 1.0), axis='Y', segments=10)
    make_box("Thermometer_Needle_97", (-4.03, -1.760, 1.72), (0.050, 0.006, 0.008),
             (0.80, 0.22, 0.18, 1.0))
    # ── THE FOLDER · PENDING — R, on the office desk (top 0.76) ──
    make_box("Pending_Folder", (4.05, 8.30, 0.766), (0.24, 0.32, 0.010), manila)   # ON the desk (2026-09-22: 0.6 m south of it)
    make_box("Pending_Folder_Tab", (3.92, 8.49, 0.7725), (0.060, 0.090, 0.003),
             (0.76, 0.64, 0.42, 1.0))


def build_handoff_2026_11():
    """THE HAND-OFF (pass 372, vol 6 ch1). "At 15:11, a white NexCorp
    Residential Solutions van enters the lot and parks next to the Louisiana
    pickup. Two men get out. They are wearing navy polo shirts with the
    NexCorp logo on the chest, khaki pants, work boots ... One of them taps
    twice on the driver's window." The chapter's event had no picture: the
    lot held the pickup alone from 15:04 to the end. The van and the two men
    exist in the view `nexcorp_gas_go_handoff` only (15:11 to 15:14); every
    part is suffixed, so the lot is the pickup's before and after.
    NEXT: the van's sliding door and roof rack; the men's logo patches; the
    car wash tunnel the lot is "behind" (the pad stands in open ground)."""
    HO = "__nexcorp_gas_go_handoff"
    white, navy, dark = (0.92, 0.92, 0.90, 1.0), (0.14, 0.20, 0.42, 1.0), (0.10, 0.11, 0.13, 1.0)
    vx, vy = 11.4, 1.5            # east of the pickup, nose north, a man's width between them
    _build_nexcorp_van(HO, vx, vy)
    # the two men: one at the pickup driver's window (west), one between the vehicles
    import _props.figures as FIG
    names = [n for n in dir(FIG) if n.startswith("make_") and n not in ("make_standing_figure", "make_seated_figure")]
    orig = {n: getattr(FIG, n) for n in names}

    def suffixed(fn):
        def w(name, *a, **k):
            return fn(str(name) + HO, *a, **k)
        return w
    for n in names:
        setattr(FIG, n, suffixed(orig[n]))
    try:
        khaki = (0.66, 0.58, 0.42, 1.0)
        FIG.make_standing_figure("NexMan_Window", 7.18, 1.92, heading=math.pi / 2.0, coat=navy, pants=khaki, arms="front")
        FIG.make_standing_figure("NexMan_Between", 9.98, 2.10, heading=-math.pi / 2.0, coat=navy, pants=khaki, h=1.80)
    finally:
        for n in names:
            setattr(FIG, n, orig[n])


def _build_nexcorp_van(HO, vx, vy):
    """The white NexCorp van (draft 8: five boxes on wheels): a tall cargo van drawn from its own
    side, the roof edges rolled in, with its doors, rails, lamps, mirrors, arches and wheels."""
    white, navy, dark = (0.92, 0.92, 0.90, 1.0), (0.14, 0.20, 0.42, 1.0), (0.10, 0.11, 0.13, 1.0)
    K = Kit("NexVan_Cargo" + HO)
    prof = [(-2.62, 0.44), (2.50, 0.44), (2.66, 0.62), (2.62, 0.98), (2.42, 1.10), (1.98, 1.20), (1.28, 1.98), (0.92, 2.22), (0.40, 2.30), (-2.45, 2.32), (-2.62, 2.18)]
    rings, zb = [], 1.12
    for sx, w, t in ((-1, 0.98, 0.0), (-1, 0.965, 0.55), (-1, 0.90, 0.92), (-1, 0.78, 1.0), (1, 0.78, 1.0), (1, 0.90, 0.92), (1, 0.965, 0.55), (1, 0.98, 0.0)):
        rings.append([(vx + sx * w, vy + y, z if z < zb else zb + (z - zb) * t) for y, z in prof])
    n = len(prof)
    V = [p for r in rings for p in r]
    F = [[i * n + s, i * n + (s + 1) % n, (i + 1) * n + (s + 1) % n, (i + 1) * n + s] for i in range(len(rings) - 1) for s in range(n)] + [list(range(n))[::-1], [(len(rings) - 1) * n + s for s in range(n)]]
    K.raw(V, F, white)
    B = lambda x0, x1, y0, y1, z0, z1, c: K.b(vx + x0, vx + x1, vy + y0, vy + y1, z0, z1, c)
    C = lambda x0, x1, y0, y1, z0, z1, c, ch=0.02: K.cb(vx + x0, vx + x1, vy + y0, vy + y1, z0, z1, c, ch)
    B(-0.86, 0.86, -2.50, 2.40, 0.30, 0.46, dark)                                       # the pan
    C(-0.99, 0.99, 2.52, 2.74, 0.40, 0.66, (0.30, 0.30, 0.32, 1.0), 0.05); C(-0.99, 0.99, -2.74, -2.55, 0.40, 0.62, (0.30, 0.30, 0.32, 1.0), 0.05)
    C(-0.55, 0.55, 2.60, 2.70, 0.70, 0.94, (0.20, 0.21, 0.23, 1.0), 0.02)
    for q in range(3): B(-0.52, 0.52, 2.695, 2.712, 0.735 + q * 0.07, 0.765 + q * 0.07, (0.70, 0.72, 0.74, 1.0))
    B(-0.17, 0.17, 2.735, 2.748, 0.47, 0.60, (0.88, 0.88, 0.84, 1.0)); B(-0.17, 0.17, -2.765, -2.60, 0.70, 0.84, (0.88, 0.88, 0.84, 1.0))
    # the bonnet's cut line, the windscreen with its wipers' cowl
    B(-0.80, 0.80, 2.36, 2.385, 1.095, 1.125, (0.62, 0.62, 0.62, 1.0))
    a, b = (1.93, 1.235), (1.36, 1.87)
    nrm = math.hypot(b[0] - a[0], b[1] - a[1]); ny, nz = (b[1] - a[1]) / nrm * 0.03, -(b[0] - a[0]) / nrm * 0.03
    k = lambda z: 0.98 - 0.10 * max(0.0, z - zb)
    P = [(-k(a[1]) + 0.13, a), (k(a[1]) - 0.13, a), (k(b[1]) - 0.19, b), (-k(b[1]) + 0.19, b)]
    V = [(vx + x, vy + y, z - 0.01) for x, (y, z) in P] + [(vx + x, vy + y + ny, z + nz) for x, (y, z) in P]
    K.raw(V, _G._fix_winding(V, [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], tuple(sum(v[i] for v in V) / 8.0 for i in range(3))), dark)
    C(-0.78, 0.78, 1.95, 2.06, 1.16, 1.215, dark, 0.015)
    for s in (-1, 1):
        x = lambda d: s * (0.975 + d)
        X = lambda d0, d1, y0, y1, z0, z1, c: K.b(vx + min(x(d0), x(d1)), vx + max(x(d0), x(d1)), vy + y0, vy + y1, z0, z1, c)
        # head lamps and tail lamps, the front door's glass, doors' seams, handles, the slide rail, the band
        C(min(s * 0.60, s * 0.93), max(s * 0.60, s * 0.93), 2.52, 2.69, 0.72, 0.95, (0.90, 0.92, 0.94, 1.0), 0.03); C(min(s * 0.80, s * 0.95), max(s * 0.80, s * 0.95), -2.66, -2.58, 0.95, 1.55, (0.66, 0.12, 0.10, 1.0), 0.02)
        g = [(1.72, 1.24), (0.62, 1.24), (0.62, 1.86), (1.22, 1.86)]
        zz = lambda z: k(z) - 0.006
        V = [(vx + s * (zz(z) - 0.05), vy + y, z) for y, z in g] + [(vx + s * (zz(z) + 0.012), vy + y, z) for y, z in g]
        K.raw(V, _G._fix_winding(V, [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], tuple(sum(v[i] for v in V) / 8.0 for i in range(3))), dark)
        for y in (0.50, 1.80) if s < 0 else (0.50, 1.80, -0.80): X(0.0, 0.012, y - 0.012, y + 0.012, 0.50, 1.15, (0.56, 0.56, 0.56, 1.0))
        X(0.0, 0.025, 0.62, 0.80, 1.02, 1.07, dark); X(0.0, 0.020, 0.30, 0.42, 1.02, 1.07, dark)
        X(-0.02, 0.012, -2.40, 0.36, 1.22, 1.50, navy); X(-0.02, 0.016, -0.35, 0.05, 1.27, 1.45, (0.90, 0.92, 0.96, 1.0)); X(0.0, 0.014, -2.50, 2.30, 0.52, 0.60, (0.34, 0.34, 0.36, 1.0))
        C(min(s * 0.98, s * 1.20), max(s * 0.98, s * 1.20), 1.50, 1.60, 1.24, 1.30, dark, 0.015); C(min(s * 1.12, s * 1.28), max(s * 1.12, s * 1.28), 1.47, 1.60, 1.16, 1.52, dark, 0.03)
        for y in (1.72, -1.75):
            K.cyl(vx + s * 0.955, vy + y, 0.40, 0.455, 0.07, (0.18, 0.18, 0.19, 1.0), n=20, axis="X"); K.cyl(vx + s * 0.88, vy + y, 0.36, 0.36, 0.25, (0.13, 0.13, 0.14, 1.0), n=20, axis="X")
            K.cyl(vx + s * 1.007, vy + y, 0.36, 0.215, 0.02, (0.72, 0.73, 0.74, 1.0), n=16, axis="X"); K.cyl(vx + s * 1.02, vy + y, 0.36, 0.07, 0.03, (0.40, 0.41, 0.42, 1.0), n=10, axis="X")
        # the rear doors: seam, hinges, glass, a pull
        C(min(s * 0.12, s * 0.66), max(s * 0.12, s * 0.66), -2.645, -2.60, 1.45, 1.98, dark, 0.01); C(min(s * 0.84, s * 0.92), max(s * 0.84, s * 0.92), -2.66, -2.60, 0.72, 0.86, (0.34, 0.34, 0.36, 1.0), 0.01)
    B(-0.012, 0.012, -2.632, -2.61, 0.55, 2.12, (0.50, 0.50, 0.50, 1.0)); C(0.04, 0.10, -2.66, -2.61, 1.10, 1.32, dark, 0.01)
    # a rack on the roof and a ladder strapped to it
    for y in (-2.0, -0.9, 0.2): K.tube([(vx - 0.74, vy + y, 2.28), (vx - 0.74, vy + y, 2.44), (vx + 0.74, vy + y, 2.44), (vx + 0.74, vy + y, 2.28)], 0.022, (0.50, 0.52, 0.54, 1.0), 6)
    for x in (0.18, 0.56): K.tube([(vx + x, vy - 2.3, 2.49), (vx + x, vy + 0.6, 2.49)], 0.024, (0.80, 0.56, 0.20, 1.0), 6)
    for i in range(9): K.tube([(vx + 0.18, vy - 2.15 + i * 0.32, 2.49), (vx + 0.56, vy - 2.15 + i * 0.32, 2.49)], 0.018, (0.76, 0.77, 0.78, 1.0), 6)
    K.done()


def build_black_pickup(x, y):
    """The black pickup with the Louisiana plate (draft 8: the kit's boxes; five of the chapter's
    shots look at it). A full-size truck, nose to +y: the hood and cab rolled at the edges, a glazed
    cab that leans in, an open bed with a tailgate, a notched bumper round the plate, arches, wheels.
    The bed's floor stays at 1.04 and the rear face at y - 2.50: the envelope lies on the one, the
    plate hangs on the other."""
    blk, blk2, dark, chrome = (0.105, 0.105, 0.115, 1.0), (0.145, 0.145, 0.155, 1.0), (0.05, 0.05, 0.055, 1.0), (0.66, 0.68, 0.70, 1.0)
    glass = (0.24, 0.29, 0.34, 1.0)
    make_box("Pickup_Pan", (x, y - 0.05, 0.62), (1.30, 4.70, 0.44), dark)
    make_box("Pickup_Bed_Floor", (x, y - 1.63, 0.94), (1.70, 1.58, 0.20), blk2)
    for i, (sx, ay) in enumerate(((-1, -1.55), (-1, 1.62), (1, -1.55), (1, 1.62))):
        make_cyl(f"Pickup_Wheel_{i}_Tire", (x + sx * 0.84, y + ay, 0.39), 0.39, 0.27, (0.12, 0.12, 0.13, 1.0), axis="X", segments=22)
    K = Kit("Pickup_Body")

    def shell(prof, zb, edge):                                   # a side profile across the width, its top edges rolled in
        n, rings = len(prof), []
        for sx, w, t in ((-1,) + e for e in edge): rings.append([(x + sx * w, y + a, z if z < zb else zb + (z - zb) * t) for a, z in prof])
        for sx, w, t in ((1,) + e for e in edge[::-1]): rings.append([(x + sx * w, y + a, z if z < zb else zb + (z - zb) * t) for a, z in prof])
        V = [p for r in rings for p in r]
        K.raw(V, [[i * n + s, i * n + (s + 1) % n, (i + 1) * n + (s + 1) % n, (i + 1) * n + s] for i in range(len(rings) - 1) for s in range(n)]
              + [list(range(n))[::-1], [(len(rings) - 1) * n + s for s in range(n)]], blk)
    shell([(-0.82, 0.50), (2.40, 0.50), (2.55, 0.64), (2.54, 1.00), (2.44, 1.13), (1.70, 1.19), (0.90, 1.22), (-0.82, 1.24)], 1.02, ((0.97, 0.0), (0.955, 0.62), (0.90, 1.0)))
    # the cab over the beltline: rings of eight corners, leaning in to the roof
    def ring(y0, y1, hw, z, c):
        return [(x + a, y + b, z) for a, b in ((-hw + c, y0), (hw - c, y0), (hw, y0 + c), (hw, y1 - c), (hw - c, y1), (-hw + c, y1), (-hw, y1 - c), (-hw, y0 + c))]
    R = [ring(-0.80, 0.98, 0.90, 1.20, 0.10), ring(-0.76, 0.30, 0.755, 1.76, 0.12), ring(-0.68, 0.16, 0.66, 1.86, 0.14)]
    V = [p for r in R for p in r]
    K.raw(V, [[j * 8 + i, j * 8 + (i + 1) % 8, (j + 1) * 8 + (i + 1) % 8, (j + 1) * 8 + i] for j in range(2) for i in range(8)] + [list(range(8))[::-1], [16 + i for i in range(8)]], blk)

    def pane(i, j, u0, u1, v0, v1, d=0.014):                       # a pane on the face between corners i and j of the two lower rings
        a, b, c, e = R[0][i], R[0][j], R[1][j], R[1][i]
        P = lambda u, v: tuple((a[k] * (1 - u) + b[k] * u) * (1 - v) + (e[k] * (1 - u) + c[k] * u) * v for k in range(3))
        q = [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]
        e1, e2 = [q[1][k] - q[0][k] for k in range(3)], [q[3][k] - q[0][k] for k in range(3)]
        n = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
        L = math.sqrt(sum(k * k for k in n)); n = [k / L * d for k in n]
        VV = [tuple(p[k] - n[k] for k in range(3)) for p in q] + [tuple(p[k] + n[k] for k in range(3)) for p in q]
        K.raw(VV, _G._fix_winding(VV, [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], tuple(sum(p[k] for p in VV) / 8.0 for k in range(3))), glass)
    pane(4, 5, 0.03, 0.97, 0.10, 0.93)                             # windscreen
    pane(0, 1, 0.12, 0.88, 0.22, 0.88)                             # rear glass
    pane(2, 3, 0.06, 0.40, 0.12, 0.90); pane(2, 3, 0.44, 0.90, 0.12, 0.90); pane(6, 7, 0.60, 0.94, 0.12, 0.90); pane(6, 7, 0.10, 0.56, 0.12, 0.90)
    B = lambda x0, x1, y0, y1, z0, z1, c: K.b(x + x0, x + x1, y + y0, y + y1, z0, z1, c)
    C = lambda x0, x1, y0, y1, z0, z1, c, ch=0.02: K.cb(x + min(x0, x1), x + max(x0, x1), y + y0, y + y1, z0, z1, c, ch)
    # the bed: two rolled sides, the wall behind the cab, ribs, the tailgate and its panel, caps
    for s in (-1, 1):
        C(s * 0.84, s * 0.965, -2.44, -0.86, 0.54, 1.38, blk, 0.035); C(s * 0.83, s * 0.975, -2.45, -0.86, 1.37, 1.41, dark, 0.012)
        B(min(s * 0.60, s * 0.84), max(s * 0.60, s * 0.84), -1.96, -1.14, 1.02, 1.24, blk2)                 # the arch inside the bed
    C(-0.84, 0.84, -0.90, -0.86, 0.98, 1.40, blk, 0.01); C(-0.86, 0.86, -2.50, -2.42, 0.60, 1.38, blk, 0.02); C(-0.86, 0.86, -2.51, -2.41, 1.37, 1.41, dark, 0.012)
    for q in range(7): B(-0.56 + q * 0.17, -0.50 + q * 0.17, -2.41, -0.91, 1.036, 1.0405, blk)
    B(-0.66, 0.66, -2.512, -2.50, 0.86, 1.24, blk2); B(-0.62, 0.62, -2.516, -2.51, 0.90, 1.20, blk); C(-0.13, 0.13, -2.53, -2.50, 1.265, 1.335, dark, 0.01)
    # the bumpers: the rear one in two halves with a step between, under the plate
    for s in (-1, 1):
        C(s * 0.20, s * 0.95, -2.66, -2.48, 0.50, 0.70, chrome, 0.04); C(s * 0.845, s * 0.968, -2.515, -2.42, 0.92, 1.30, (0.66, 0.10, 0.08, 1.0), 0.015); B(min(s * 0.86, s * 0.955), max(s * 0.86, s * 0.955), -2.522, -2.51, 1.02, 1.10, (0.90, 0.88, 0.84, 1.0))
        C(s * 0.52, s * 0.92, 2.50, 2.575, 0.80, 1.00, (0.88, 0.90, 0.90, 1.0), 0.02); B(min(s * 0.84, s * 0.93), max(s * 0.84, s * 0.93), 2.52, 2.582, 0.82, 0.98, (0.84, 0.52, 0.20, 1.0))
        K.cyl(x + s * 0.62, y + 2.655, 0.60, 0.055, 0.03, (0.86, 0.87, 0.86, 1.0), n=12, axis="Y")
    C(-0.24, 0.24, -2.64, -2.48, 0.44, 0.535, chrome, 0.03); B(-0.05, 0.05, -2.76, -2.60, 0.40, 0.47, dark); K.blob(x, y - 2.74, 0.51, 0.032, chrome, squash=1.0, noise=0.0, rings=6, seg=10)
    C(-0.97, 0.97, 2.46, 2.65, 0.50, 0.70, chrome, 0.05); C(-0.50, 0.50, 2.52, 2.572, 0.76, 1.03, dark, 0.02); B(-0.50, 0.50, 2.565, 2.585, 0.875, 0.915, chrome); C(-0.06, 0.06, 2.57, 2.595, 0.855, 0.935, chrome, 0.01)
    for q in (0.80, 0.96): B(-0.46, 0.46, 2.565, 2.58, q - 0.012, q + 0.012, blk2)
    K.prism(x, y + 1.62, 1.19, [(-0.80, 0.045), (0.76, -0.035), (0.76, -0.06), (-0.80, 0.02)], 1.10, blk2, axis="X")          # the bonnet's raised middle
    for s in (-1, 1):
        X = lambda d0, d1, y0, y1, z0, z1, c: B(min(s * (0.97 + d0), s * (0.97 + d1)), max(s * (0.97 + d0), s * (0.97 + d1)), y0, y1, z0, z1, c)
        for q in (0.88, 0.02, -0.80): X(-0.01, 0.006, q - 0.010, q + 0.010, 0.56, 1.10, dark)
        X(0.0, 0.030, 0.10, 0.26, 1.02, 1.065, blk2); X(0.0, 0.030, -0.72, -0.58, 1.02, 1.065, blk2); X(0.0, 0.014, -0.80, 1.10, 0.72, 0.78, blk2)
        C(s * 0.90, s * 1.10, -0.82, 1.06, 0.38, 0.43, dark, 0.015); [B(min(s * 0.86, s * 0.94), max(s * 0.86, s * 0.94), q, q + 0.05, 0.40, 0.56, dark) for q in (-0.70, 0.10, 0.90)]; X(-0.02, 0.008, -0.84, 1.10, 0.50, 0.55, (0.24, 0.22, 0.19, 1.0))      # the step, road dirt over the sill
        K.tube([(x + s * 0.88, y + 0.72, 1.27), (x + s * 1.06, y + 0.70, 1.33)], 0.022, dark, 6); C(s * 1.02, s * 1.21, 0.64, 0.74, 1.24, 1.50, blk, 0.03); B(min(s * 1.04, s * 1.19), max(s * 1.04, s * 1.19), 0.632, 0.642, 1.27, 1.47, glass)
        for q in (-1.55, 1.62):
            K.cyl(x + s * 0.950, y + q, 0.47, 0.485, 0.060, dark, n=22, axis="X"); K.cyl(x + s * 0.983, y + q, 0.39, 0.25, 0.02, (0.58, 0.60, 0.62, 1.0), n=18, axis="X"); K.cyl(x + s * 0.992, y + q, 0.39, 0.085, 0.03, dark, n=12, axis="X")
            for e in range(6):
                a = math.tau * e / 6.0
                K.cyl(x + s * 0.99, y + q + math.cos(a) * 0.165, 0.39 + math.sin(a) * 0.165, 0.040, 0.014, (0.22, 0.23, 0.24, 1.0), n=8, axis="X")
    K.tube([(x + 0.55, y - 2.00, 0.40), (x + 0.55, y - 2.58, 0.36)], 0.035, chrome, 8)
    K.tube([(x - 0.66, y + 0.86, 1.22), (x - 0.70, y + 0.78, 1.72)], 0.013, dark, 5)
    # a tool box across the bed, against the cab
    C(-0.83, 0.83, -1.16, -0.92, 1.10, 1.42, blk2, 0.02); B(-0.012, 0.012, -1.175, -1.15, 1.22, 1.30, chrome)
    K.done()


def tidy_parts():
    """(draft 8) Many small pieces of one thing become one mesh before the export: 1,163 objects
    for a 12 x 9 m shop. What a marker, a picture (tools/meshy_roster.json hides stand-ins by
    name), a view's `strip` list or a view tag needs by name stays its own."""
    from _props.geometry import join_named
    names = [o.name for o in bpy.data.objects if o.type == 'MESH']

    def join(new, test):
        got = [n for n in names if test(n)]
        if len(got) > 1:
            join_named(new, got)
    st = lambda *p: (lambda n: n.startswith(p))
    for sh in range(3):
        join(f"CigShelf_{sh}_Pack_0_0", st(f"CigShelf_{sh}_Pack_"))
    join("Impulse_Rack_Gum_0_0", st("Impulse_Rack_Gum_"))
    join("BeerFridge_Sixpack_0_0", st("BeerFridge_Sixpack_"))
    join("BeerFridge_Shelf_0", st("BeerFridge_Shelf_"))
    join("Aisle_Price_Strip_0_y-1_Tag_0", lambda n: n.startswith("Aisle_Price_Strip_"))
    join("Aisle_Shelf_0_y-1", st("Aisle_Shelf_"))
    join("Aisle_Endcap_Water_0_0", lambda n: n.startswith("Aisle_Endcap_Water_") and not n.startswith("Aisle_Endcap_Water_Sign"))
    join("Pump_LED_0", st("Pump_LED_"))
    join("Lottery_Case_Roll_0", st("Lottery_Case_Roll_"))
    join("Roller_Grill_Roller_0", st("Roller_Grill_Roller_"))
    join("Roller_Grill_Dog_0", st("Roller_Grill_Dog_"))
    join("Counter_Back_Safe", st("Counter_Back_Safe"))
    for i in range(1, 7):
        join(f"Locker_{i}_Vent_0", st(f"Locker_{i}_Vent_"))
    for s in ("-1", "+1"):
        join(f"Window_S_{s}_Mullion_0", st(f"Window_S_{s}_Mullion_", f"Window_S_{s}_Rail_"))
    for i in range(4):
        for j in range(2):
            join(f"Pump_{i}_{j}_Body", lambda n, p=f"Pump_{i}_{j}_": n.startswith((p + "Body", p + "Topper", p + "Nozzle")))
    join("Canopy_Post_0_0", lambda n: n.startswith("Canopy_Post_"))
    join("Canopy_Light_0_0", st("Canopy_Light_"))
    join("Canopy_Band", st("Canopy_Band", "Canopy_Roof"))
    join("Island_0", lambda n: n in ("Island_0", "Island_1", "Island_2", "Island_3"))
    join("Lot_Curb", st("Lot_Curb"))
    join("Lot_Sidewalk", st("Lot_Sidewalk"))
    join("Gallatin_Far_Sidewalk", st("Gallatin_Far_Sidewalk"))
    join("KwikStop_Front_Wall", st("KwikStop_"))
    join("Lube_Shop", st("Lube_Shop"))
    join("Street_Light_0_Pole", st("Street_Light_"))
    join("CarWash_Brush_0_S", st("CarWash_Brush_"))
    join("CarWash_Top_Brush", st("CarWash_Top_Brush"))
    join("CarWash_Dryer_Head", st("CarWash_Dryer_"))
    join("CarWash_Wall_S_Pier_0", st("CarWash_Wall_S", "CarWash_Wall_N"))
    join("CarWash_Kiosk_Post", st("CarWash_Kiosk_Post", "CarWash_Kiosk_Head"))
    join("Wall_S_W_Pier_0", st("Wall_S_W"))
    join("Wall_S_E_Pier_0", st("Wall_S_E"))
    join("Wall_N_Pier_0", st("Wall_N_"))
    join("Office_Phone_Base", st("Office_Phone"))
    join("Desk_Leg_-1_-1", st("Desk_Leg_"))
    join("FileCab", st("FileCab"))
    join("Pickup_Body", lambda n: n.startswith("Pickup_") and "Plate_Louisiana" not in n and "Envelope" not in n)
    join("Ice_Merchandiser_Handle_0", st("Ice_Merchandiser_Handle_"))
    HO = "__nexcorp_gas_go_handoff"
    for who in ("NexMan_Window", "NexMan_Between"):
        join(who + "_Body" + HO, st(who))


def main():
    clear_scene()
    build_shell()
    build_stockroom()
    build_counter()
    build_lockers()
    build_office()
    build_floor_props()
    build_merchandise_2026_10()
    build_skips_side_2026_10()
    build_pump_canopy()
    build_hero_props_2026_09()
    tidy_parts()
    export_glb()


if __name__ == "__main__":
    main()
