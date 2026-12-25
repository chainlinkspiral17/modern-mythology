"""The Bindery — vol6 placement script. DRAFT 4 (2026-12-24, splat pass).

A narrow used-bookshop storefront on Live Oak Street, New Auburn,
four blocks off the interstate exit. Canon (vol6 ch2): the front
window has books "arranged in the lazy attractive chaos of a bookshop
that has stopped trying to sell its books"; the bell over the door is
lower and mellower than Cosmic's; "ceiling fans turn slowly all summer
on a single wooden beam"; it smells of old paper and coffee grounds;
Hal (sixties, white beard, Hawaiian shirt) reads behind the counter;
there is a periodicals section; the Borges is "third shelf down, back
left, past the Bolaño"; "The shop is deeper than it looks from the
street — another whole room opens off to the side."

THE PLAN (Blender frame: Z up, y = 0 is the storefront, +y runs back):
  front   the display window (W), the glazed door, a sidelight (E),
          transoms over all three
  W wall  five bays of cases (Case_W0..W4), a rolling ladder leaning on
          its brass rail; Borges is the third shelf from the top of W4
  E wall  the coffee cabinet, Hal behind his counter with the wall at his
          back (draft 5), two bays of cases (E0, E1), the wide opening to
          the side room, the periodicals rack
  N wall  one long case
  middle  a runner, two tables of books, a book truck
  above   a pressed-tin ceiling, one long wooden beam, three fans and
          four green pendants hung from it
  side    x 2.2..7.6, y 5.2..11.1: cases on three walls, a low case, an
          armchair by a window on the loading strip behind the row
  outside the row's other shops (the W neighbour is the coin laundry of
          ch14), walk, curb, lot with cars, a verge of live oaks, Live
          Oak Street, the shops opposite, houses, trees, the interstate
          on its bank; behind the row an asphalt strip, a fence and cedars

DRAFT 4 did: the E bay of the front was an open hole and the door a
black slab (now glazed, with a real leaf); the shop grew from 9.0 to
11.2 m deep and its ceiling from 3.2 to 3.6 (nothing in front of y 7
moved but the two E cases, 40 cm back, for Hal's room); the side room,
the beam and the fans, the coffee, the periodicals, the counter's back,
the ladder's lean and the whole outside are new; the books are one mesh
per bay (1,200 objects fewer); the audits still measure every piece
(Pile.done). The Borges sign moved to the back left with the text; the
envelope lies by the first table, where tools/meshy_roster.json lays its
picture. The lot has a way in from the street, opposite the door; the
lamps are named as the tscn names their lights (Pendant_S/M/N/B,
CounterLamp); three small pictures show three different things.
DRAFT 5 (2026-12-25, the user, of clerks: "their backs should be against
a wall") turned Hal's counter a quarter turn: it stood across the front
with the whole shop behind him; it runs along the E wall now, Hal between
it and his shelves, the register at the far end from the door, his way in
past the coffee. The envelope lies under the Borges, where it falls (its roster row
and its marker with it); Hal and Maya have closeup markers of their own.
DRAFT 6 should: hang the shop's lettering where the sign board is, and age
the floor.

glTF export remaps to Godot (x, z, -y).
"""
import math
import os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import geometry as G
from _props.geometry import (clear_scene, make_mesh, make_box, make_cyl, make_tube, make_lathe, make_prism, make_rot_box, make_blob,
                             make_soft_box, make_taper_cyl, join_named, join_prefix, export_glb)
from _props.vehicles import make_car
from _props.detail import make_light_switch, make_wall_outlet
from _props.structure import make_floor, make_wall, make_ceiling
# AUDIT: real kits  (tools/audit records this set through the real stage kits)
from _props.stage_kit import bx, rod, flat, wall, shade, frame, armchair, floor_lamp, _in_wall

# ── footprint ──
ROOM_W = 4.2      # walls centred on x = ±2.1 (faces ±2.0)
ROOM_D = 11.2     # storefront at y = 0, back wall's face at 11.1
CEIL = 3.6
WX, NY = ROOM_W / 2.0 - 0.1, ROOM_D - 0.1        # the wall faces
AISLE = -0.35                                     # the beam, the lamps, the runner
OPEN = (7.35, 9.05, 2.55)                         # the side room's opening in the E wall: y0, y1, height
SX0, SX1, SY0, SY1, SH = 2.2, 7.6, 5.2, 11.1, 3.3 # the side room
SHELVES = (0.25, 0.72, 1.19, 1.66, 2.13, 2.60)
CASE_D, CASE_H = 0.34, 2.92

COL_WALL = (0.55, 0.48, 0.38, 1.0)      # aged ochre plaster
COL_BASE = (0.30, 0.24, 0.17, 1.0)
COL_FLOOR = (0.38, 0.27, 0.16, 1.0)     # worn oak boards
COL_SEAM = (0.28, 0.20, 0.12, 1.0)
COL_CEIL = (0.50, 0.46, 0.38, 1.0)      # old pressed tin, painted cream long ago
COL_CASE = (0.26, 0.18, 0.11, 1.0)      # dark walnut casework
COL_CASE_LT = (0.34, 0.24, 0.15, 1.0)
COL_COUNTER = (0.30, 0.21, 0.13, 1.0)
COL_BEAM = (0.30, 0.20, 0.12, 1.0)
COL_RUG = (0.36, 0.16, 0.14, 1.0)       # worn red runner
COL_RUG_EDGE = (0.24, 0.11, 0.10, 1.0)
COL_GLASS = (0.62, 0.70, 0.74, 0.12)
COL_FRAME = (0.16, 0.14, 0.12, 1.0)     # storefront framing, near-black
COL_BRASS = (0.66, 0.52, 0.24, 1.0)
COL_LAMP = (1.00, 0.86, 0.55, 1.0)      # warm bulb — blooms via glow
COL_SHADE = (0.18, 0.30, 0.20, 1.0)     # green pendant shade
COL_PAPER = (0.76, 0.70, 0.57, 1.0)     # leaves gone the colour of tea
COL_SIGN = (0.86, 0.82, 0.72, 1.0)
COL_IRON = (0.20, 0.19, 0.18, 1.0)
COL_CARD = (0.52, 0.40, 0.26, 1.0)

# old cloth, leather and paper: browns, greens, oxblood, cream, a little blue and black
SPINES = [
    (0.42, 0.18, 0.14, 1.0), (0.20, 0.28, 0.20, 1.0), (0.58, 0.48, 0.32, 1.0), (0.20, 0.22, 0.28, 1.0),
    (0.50, 0.33, 0.18, 1.0), (0.28, 0.13, 0.11, 1.0), (0.46, 0.42, 0.36, 1.0), (0.17, 0.23, 0.26, 1.0),
    (0.66, 0.60, 0.48, 1.0), (0.34, 0.25, 0.16, 1.0), (0.46, 0.26, 0.20, 1.0), (0.26, 0.33, 0.20, 1.0),
    (0.72, 0.66, 0.54, 1.0), (0.13, 0.12, 0.11, 1.0), (0.60, 0.36, 0.16, 1.0), (0.38, 0.30, 0.20, 1.0),
]
GILT = ((0.70, 0.58, 0.30, 1.0), (0.80, 0.74, 0.60, 1.0), (0.12, 0.10, 0.09, 1.0))


# ════════════════════════════════════════════════════════════════
# many parts, one mesh
# ════════════════════════════════════════════════════════════════

def _geometry_source():
    """the shape makers of _props/geometry.py read straight from its file: the audits
    put a recorder in that module's place, and a Pile needs the real corners"""
    import importlib.util
    spec = importlib.util.spec_from_file_location("_bindery_geometry", os.path.join(_BT, "_props", "geometry.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


R = _geometry_source()


# ── a quarter turn: Hal's counter is still drawn lying along X, Hal to the north of it; inside `with turned(...)` it is laid
# round so that what looked north looks east ──
_TURN = None
COUNTER_AT = ((1.35, 1.9), (0.91, 2.30))         # its middle as drawn, its middle as it stands


class turned:
    def __init__(self, at): self.at = at

    def __enter__(self):
        global _TURN
        _TURN = self.at

    def __exit__(self, *a):
        global _TURN
        _TURN = None


def turn(p, at=None):
    """where a point of the drawing stands"""
    at = at or _TURN
    if at is None: return tuple(p)
    (ax, ay), (X, Y) = at
    return (X + p[1] - ay, Y - p[0] + ax) + tuple(p[2:])


# names of their own: the audits put their recorders in the makers' places
def tbox(name, c, s, *a, **k): return make_box(name, turn(c), (s[1], s[0], s[2]) if _TURN else s, *a, **k)
def tlathe(name, c, *a, **k): return make_lathe(name, turn(c), *a, **k)
def ttube(name, path, *a, **k): return make_tube(name, [turn(p) for p in path], *a, **k)


class Pile:
    """books, trim and small things gathered into ONE mesh, a colour to each face"""

    def __init__(self, name):
        self.name, self.v, self.f, self.c, self.parts, self.tag, self.at = name, [], [], [], [], "", _TURN

    def add(self, verts, faces, col):
        n = len(self.v)
        self.parts.append((n, len(verts), self.tag))
        self.v += [turn(p, self.at) for p in verts] if self.at else [tuple(p) for p in verts]
        self.f += [[n + i for i in q] for q in faces]
        self.c += list(col) if isinstance(col, list) else [col] * len(faces)

    def one(self, k):
        """the audits read all that was added since part k as one thing (a shelf of books)"""
        if len(self.parts) > k + 1: a = self.parts[k][0]; self.parts[k:] = [(a, len(self.v) - a, self.tag)]

    def solid(self, verts, faces, col):
        """a convex solid: wound outward round its middle"""
        n = float(len(verts))
        m = tuple(sum(p[k] for p in verts) / n for k in range(3))
        self.add(verts, R._fix_winding(verts, faces, m), col)

    def box(self, c, s, col, yaw=0.0, pitch=0.0, roll=0.0, cut=0.0):
        h = [v / 2.0 for v in s]
        if cut:                                     # the long edges eased: an octagon along the longest side
            k = max(range(3), key=lambda i: s[i]); a, b = [i for i in range(3) if i != k]
            q = min(cut, h[a] * 0.45, h[b] * 0.45)
            ring = [(h[a] - q, -h[b]), (h[a], -h[b] + q), (h[a], h[b] - q), (h[a] - q, h[b]),
                    (-h[a] + q, h[b]), (-h[a], h[b] - q), (-h[a], -h[b] + q), (-h[a] + q, -h[b])]
            v = []
            for e in (-1, 1):
                for x, y in ring:
                    p = [0.0, 0.0, 0.0]; p[a], p[b], p[k] = x, y, e * h[k]; v.append(tuple(c[i] + p[i] for i in range(3)))
            f = [list(range(8)), list(range(8, 16))] + [[i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i] for i in range(8)]
        else:
            v = [(c[0] + i * h[0], c[1] + j * h[1], c[2] + k * h[2]) for k in (-1, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            f = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
        if yaw or pitch or roll:
            v = R._rot3(v, c, yaw, pitch, roll)
        self.solid(v, f, col)

    def six(self, x0, x1, y0, y1, z0, z1, col, **kw):
        self.box(((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), col, **kw)

    def on(self, P, u0, u1, d0, d1, z0, z1, col, **kw):
        """a box in a wall's own frame: u along it, d out from its face"""
        a, b = P(u0, d0, z0), P(u1, d1, z1)
        self.six(min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), z0, z1, col, **kw)

    def prism(self, pts0, pts1, col):
        n = len(pts0)
        self.solid(list(pts0) + list(pts1), [list(range(n)), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], col)

    def lathe(self, c, prof, col, seg=10):
        v, f = R._gen_lathe(c, prof, seg, False)
        pts = [(r, z) for r, z in prof]
        if pts[-1][0] > 1e-6: pts.append((0.0, pts[-1][1]))
        if pts[0][0] > 1e-6: pts.append((0.0, pts[0][1]))
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
        self.add(v, f if area >= 0 else [list(reversed(q)) for q in f], col)

    def tube(self, path, r, col, seg=6):
        v, f = R._gen_tube(path, r, seg)
        self.add(v, f, col)

    def blob(self, c, r, col, seed=0, noise=0.18, squash=0.8, rings=5, seg=9):
        v, f = R._uv_sphere(c, r, rings, seg, squash, noise, seed)
        self.add(v, R._fix_winding(v, f, c), col)

    def done(self):
        if not self.v: return None
        if "locale_geometry_audit" in sys.modules:      # the audits measure each piece, not one box round them all
            for k, (i, n, tag) in enumerate(self.parts): make_mesh(f"{self.name}{tag}_{k}", self.v[i:i + n])
            return None
        o = G._finalize_mesh(self.name, self.v, self.f, (0.5, 0.5, 0.5, 1.0))
        if o is None or not hasattr(o, "data"): return None
        try:
            # the same door _finalize_mesh writes through: color_attributes' .color is LINEAR, vertex_colors' is not,
            # and a colour put in by the other door comes out far lighter than a make_box of the same name
            layer = o.data.vertex_colors["Col"] if hasattr(o.data, "vertex_colors") else o.data.color_attributes.get("Col")
            for p, c in zip(o.data.polygons, self.c):
                for li in p.loop_indices: layer.data[li].color = c
        except TypeError:       # the audits' stub bpy
            return None
        return o


# ════════════════════════════════════════════════════════════════
# books
# ════════════════════════════════════════════════════════════════

def _spine(p, P, u, w, h, d0, d1, z, col, lean=0.0, rnd=None, kind="shelf"):
    """one upright book: cloth sides, a rounded spine, the page block's top, now and then a label.
    kind "shelf": no back and no foot, they stand against the case; "round": all of it; "far": four flat faces"""
    c, s = math.cos(lean), math.sin(lean)
    def Q(a, d, t): return P(u + a * c - t * s, d, z + a * s + t * c)
    r = min(0.008, w * 0.3)
    if kind == "far":
        v = [Q(a, d, t) for t in (0.0, h) for a, d in ((0.0, d0), (w, d0), (w, d1), (0.0, d1))]
        p.add(v, R._fix_winding(v, [[4, 5, 6, 7], [2, 3, 7, 6], [1, 2, 6, 5], [3, 0, 4, 7]], Q(w / 2.0, (d0 + d1) / 2.0, h / 2.0)), [shade(COL_PAPER, 0.80), col, shade(col, 0.85), shade(col, 0.85)]); return
    sec = ((0.0, d0), (w, d0), (w, d1 - r), (w / 2.0, d1), (0.0, d1 - r))
    v = [Q(a, d, 0.0) for a, d in sec] + [Q(a, d, h) for a, d in sec]
    m = Q(w / 2.0, (d0 + d1) / 2.0, h / 2.0)
    c6 = [shade(COL_PAPER, 0.86), shade(col, 0.85), col, shade(col, 0.95), shade(COL_PAPER, 0.80), col, shade(col, 0.85)]
    f = [[5, 6, 7, 8, 9], [1, 2, 7, 6], [2, 3, 8, 7], [3, 4, 9, 8], [0, 1, 6, 5], [0, 1, 2, 3, 4], [4, 0, 5, 9]]
    use = range(7) if kind == "round" else (0, 1, 2, 3, 6)
    p.add(v, R._fix_winding(v, [f[i] for i in use], m), [c6[i] for i in use])
    if rnd is not None and w > 0.022 and rnd.random() < 0.34:
        t0 = h * rnd.uniform(0.60, 0.72); t1 = t0 + rnd.uniform(0.018, 0.045); e = 0.002; g = GILT[rnd.randrange(3)]
        v = [Q(w, d1 - r + e, t0), Q(w / 2.0, d1 + e, t0), Q(0.0, d1 - r + e, t0), Q(w, d1 - r + e, t1), Q(w / 2.0, d1 + e, t1), Q(0.0, d1 - r + e, t1)]
        p.add(v, R._fix_winding(v, [[0, 1, 4, 3], [1, 2, 5, 4]], m), g)


def lying(p, x, y, z, a, b, h, col, yaw=0.0, page=COL_PAPER):
    """a closed book lying on z: a along its spine, b across, covers a little proud of the page block. Returns its top"""
    c, s = math.cos(yaw), math.sin(yaw)
    def at(u, v, w): return (x + u * c - v * s, y + u * s + v * c, z + w)
    k = min(0.005, h * 0.2)
    p.box(at(0, 0, k / 2.0), (a, b, k), col, yaw=yaw)
    p.box(at(0, -0.004, h / 2.0), (a - 0.012, b - 0.014, h - 2 * k), page, yaw=yaw)
    p.box(at(0, 0, h - k / 2.0), (a, b, k), col, yaw=yaw)
    p.box(at(0, b / 2.0 - 0.004, h / 2.0), (a, 0.008, h - k), shade(col, 0.9), yaw=yaw)
    return z + h


def pile_of(p, x, y, z, n, seed, a=0.235, b=0.165, wild=0.22, spine=0.0):
    """a stack of books nobody squared up"""
    rnd = random.Random(seed * 17 + 5)
    for i in range(n):
        k = rnd.uniform(0.82, 1.08) * (1.0 - 0.02 * i); h = rnd.uniform(0.022, 0.05)
        z = lying(p, x + rnd.uniform(-0.012, 0.012), y + rnd.uniform(-0.012, 0.012), z, a * k, b * k, h, SPINES[rnd.randrange(len(SPINES))], spine + rnd.uniform(-wild, wild))
    return z


def open_book(p, x, y, z, yaw=0.0, s=1.0, col=(0.34, 0.16, 0.13, 1.0), face_down=False):
    """a book lying open on z, its leaves swelling to the gutter; face_down: a tent, the spine up"""
    c, sn = math.cos(yaw), math.sin(yaw)
    def at(u, v, w): return (x + (u * c - v * sn) * s, y + (u * sn + v * c) * s, z + w * s)
    for k in (-1, 1):
        if face_down:
            sec = [(0.0, 0.075), (k * 0.155, 0.0), (k * 0.150, 0.0), (k * 0.004, 0.045)]
            p.prism([at(u, -0.115, w) for u, w in sec], [at(u, 0.115, w) for u, w in sec], col)
            sec = [(k * 0.004, 0.066), (k * 0.146, 0.0), (k * 0.110, 0.0), (k * 0.004, 0.030)]
            p.prism([at(u, -0.108, w) for u, w in sec], [at(u, 0.108, w) for u, w in sec], COL_PAPER)
        else:
            p.prism([at(u, -0.118, w) for u, w in ((0, 0), (k * 0.160, 0), (k * 0.160, 0.005), (0, 0.005))],
                    [at(u, 0.118, w) for u, w in ((0, 0), (k * 0.160, 0), (k * 0.160, 0.005), (0, 0.005))], col)
            sec = [(0.0, 0.005), (k * 0.150, 0.005), (k * 0.152, 0.014), (k * 0.10, 0.026), (k * 0.03, 0.030), (0.0, 0.020)]
            p.prism([at(u, -0.110, w) for u, w in sec], [at(u, 0.110, w) for u, w in sec], shade(COL_PAPER, 1.04 if k > 0 else 0.98))


def on_stand(p, x, y, z, yaw, col, s=1.0):
    """a book stood up face out on a little wooden easel; it faces local -y"""
    c, sn = math.cos(yaw), math.sin(yaw)
    def at(u, v, w): return (x + (u * c - v * sn) * s, y + (u * sn + v * c) * s, z + w * s)
    p.box(at(0, 0.02, 0.012), (0.17 * s, 0.15 * s, 0.024 * s), COL_CASE_LT, yaw=yaw)
    p.box(at(0, -0.045, 0.034), (0.17 * s, 0.022 * s, 0.022 * s), COL_CASE_LT, yaw=yaw)
    p.box(at(0, 0.055, 0.105), (0.05 * s, 0.024 * s, 0.17 * s), COL_CASE_LT, yaw=yaw, roll=-0.28)
    p.box(at(0, 0.008, 0.145), (0.165 * s, 0.030 * s, 0.235 * s), col, yaw=yaw, roll=-0.28)
    p.box(at(0, -0.011, 0.158), (0.115 * s, 0.006 * s, 0.085 * s), shade(col, 1.5), yaw=yaw, roll=-0.28)


def landscape(p, P, u0, u1, z0, z1, seed=0):
    """what hangs in the shop's frames: a sky, two folds of hill, a field, a tree"""
    rnd = random.Random(seed + 3); w, h = u1 - u0, z1 - z0; F = lambda pts, d, c: p.prism([P(u0 + a * w, 0.040, z0 + b * h) for a, b in pts], [P(u0 + a * w, d, z0 + b * h) for a, b in pts], c)
    F(((0, 0), (1, 0), (1, 1), (0, 1)), 0.0425, (0.66, 0.63, 0.51, 1.0)); a, b = rnd.uniform(0.44, 0.56), rnd.uniform(0.40, 0.52)
    F(((0, 0.1), (1, 0.1), (1, a - 0.06), (0.78, a + 0.05), (0.55, a + 0.07), (0.25, a), (0, a - 0.10)), 0.0445, (0.44, 0.47, 0.42, 1.0))
    F(((0, 0.05), (1, 0.05), (1, b - 0.16), (0.70, b - 0.10), (0.35, b - 0.02), (0.12, b), (0, b - 0.03)), 0.0465, (0.36, 0.38, 0.22, 1.0))
    F(((0, 0), (1, 0), (1, 0.20), (0.6, 0.15), (0.2, 0.17), (0, 0.22)), 0.0485, (0.42, 0.33, 0.18, 1.0))
    x = rnd.uniform(0.60, 0.78); F(((x - 0.012, 0.16), (x + 0.012, 0.16), (x + 0.010, 0.42), (x - 0.010, 0.42)), 0.0500, (0.24, 0.18, 0.12, 1.0))
    F([(x + math.cos(k * math.tau / 9) * 0.105 * rnd.uniform(0.85, 1.12), 0.50 + math.sin(k * math.tau / 9) * 0.155 * rnd.uniform(0.85, 1.12)) for k in range(9)], 0.0515, (0.20, 0.27, 0.16, 1.0))


def _laid(p, P, u0, u1, z0, z1):
    """flat shapes one over the other on a picture's face, in parts of its width and height"""
    w, h = u1 - u0, z1 - z0
    return lambda pts, d, c: p.prism([P(u0 + a * w, 0.040, z0 + b * h) for a, b in pts], [P(u0 + a * w, d, z0 + b * h) for a, b in pts], c)


def fern_print(p, P, u0, u1, z0, z1):
    """an old botanical plate: one fern on a cream sheet"""
    F = _laid(p, P, u0, u1, z0, z1); g = (0.24, 0.33, 0.20, 1.0)
    F(((0, 0), (1, 0), (1, 1), (0, 1)), 0.0425, (0.74, 0.69, 0.56, 1.0)); F(((0.485, 0.06), (0.525, 0.06), (0.535, 0.92), (0.515, 0.92)), 0.0445, (0.30, 0.30, 0.17, 1.0))
    for i in range(9):
        b = 0.18 + i * 0.078; L = 0.36 * (1.0 - 0.085 * i)
        for s in (-1, 1): x = 0.51 + s * 0.01; F(((x, b), (x + s * L * 0.55, b + 0.055), (x + s * L, b + 0.115), (x + s * L * 0.45, b + 0.098), (x, b + 0.045)), 0.0465 + 0.0004 * i, shade(g, 0.9 + 0.05 * (i % 3)))


def sail_picture(p, P, u0, u1, z0, z1):
    """a small boat with one pale sail on a grey-green sea"""
    F = _laid(p, P, u0, u1, z0, z1)
    F(((0, 0), (1, 0), (1, 1), (0, 1)), 0.0425, (0.68, 0.62, 0.52, 1.0)); F(((0, 0), (1, 0), (1, 0.42), (0, 0.42)), 0.0445, (0.30, 0.42, 0.42, 1.0)); F(((0, 0), (1, 0), (1, 0.17), (0.6, 0.21), (0.25, 0.16), (0, 0.20)), 0.0465, (0.22, 0.32, 0.34, 1.0))
    F(((0.36, 0.30), (0.62, 0.30), (0.68, 0.37), (0.32, 0.37)), 0.0485, (0.28, 0.17, 0.12, 1.0)); F(((0.49, 0.37), (0.50, 0.86), (0.66, 0.42)), 0.0485, (0.80, 0.76, 0.64, 1.0)); F(((0.47, 0.40), (0.47, 0.78), (0.36, 0.42)), 0.0485, (0.72, 0.66, 0.54, 1.0))


def book_row(p, P, u0, u1, z, d1, seed, hmax, full=1.0, deep=0.205, kind="shelf"):
    """a shelf of books: runs of one series, odd ones, a flat pile, a gap with a book leaning into it. d1: the front line"""
    rnd = random.Random(seed * 101 + 7); u = u0; end = u0 + (u1 - u0) * full; k0 = len(p.parts)
    while u < end - 0.03:
        r = rnd.random()
        if r < 0.055 and end - u > 0.30:                           # a flat pile, spines out
            L = rnd.uniform(0.19, 0.25); zz = z
            for i in range(rnd.randrange(3, 6)):
                h = rnd.uniform(0.024, 0.045); k = rnd.uniform(0.85, 1.0); col = SPINES[rnd.randrange(len(SPINES))]
                if zz + h > z + hmax: break
                a, b = P(u + L * (1 - k) / 2.0, d1 - 0.16, zz), P(u + L * (1 + k) / 2.0, d1 - rnd.uniform(0.0, 0.015), zz + h)
                p.six(min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), zz + 0.001, zz + h, col); zz += h
            u += L + 0.008; continue
        n = rnd.randrange(3, 8) if r > 0.80 else 1                 # a series, all one cloth
        w, h = rnd.uniform(0.018, 0.046) * (1.45 if kind == "far" else 1.0), hmax * rnd.uniform(0.60, 0.94); col = SPINES[rnd.randrange(len(SPINES))]
        d = rnd.uniform(0.13, deep); f = d1 - rnd.uniform(0.0, 0.022)
        for i in range(n):
            if u + w > end: break
            _spine(p, P, u, w - 0.0015, h, f - d, f, z, shade(col, rnd.uniform(0.92, 1.08)), 0.0, rnd, kind); u += w
        if 0.075 < r < 0.12 and end - u > 0.16:                    # a gap: the next one leans into it
            a = rnd.uniform(0.14, 0.28); w, h = rnd.uniform(0.022, 0.04), hmax * rnd.uniform(0.62, 0.86)
            _spine(p, P, u + h * math.sin(a), w, h * 0.98, d1 - 0.17, d1 - 0.01, z, SPINES[rnd.randrange(len(SPINES))], a, None, kind)
            u += h * math.sin(a) + w / math.cos(a) + 0.004
    p.one(k0)


# ════════════════════════════════════════════════════════════════
# the shop
# ════════════════════════════════════════════════════════════════

def build_shell():
    make_floor("Floor", (0.0, ROOM_D / 2.0, 0.0), size_x=ROOM_W + 0.4,
               size_y=ROOM_D + 0.4, palette={"vinyl": COL_FLOOR, "seam": COL_SEAM}, style="plank")
    pal = {"wall": COL_WALL, "baseboard": COL_BASE}
    make_wall("Wall_W", (-ROOM_W / 2.0, ROOM_D / 2.0, 0), length=ROOM_D + 0.4, height=CEIL, axis='Y', palette=pal, baseboard_face_sign=+1)
    # the E wall round the opening, uncut edges: a chamfered lintel drew a crack down the plaster
    for nm, a, b_, z0 in (("Pier_0", -0.2, OPEN[0], 0.0), ("Lintel_0", OPEN[0], OPEN[1], OPEN[2]), ("Pier_1", OPEN[1], ROOM_D + 0.2, 0.0)):
        bx(f"Wall_E_{nm}", WX, WX + 0.2, a, b_, z0, CEIL, COL_WALL, chamfer=0.0)
        if not z0: bx(f"Wall_E_{nm}_Base", WX - 0.012, WX, a, b_, 0.0, 0.16, COL_BASE)
    make_wall("Wall_N", (0.0, ROOM_D, 0), length=ROOM_W + 0.4, height=CEIL, axis='X', palette=pal, baseboard_face_sign=-1)
    make_ceiling("Ceil", (0.0, ROOM_D / 2.0, CEIL), size_x=ROOM_W + 0.4, size_y=ROOM_D + 0.4, with_grid=False, with_stains=False,
                 palette={"tile": shade(COL_CEIL, 0.80)})
    # pressed tin: a raised pan in every half-metre square, and one old uneven water mark
    t = Pile("Ceil_Tin"); rnd = random.Random(4)
    nx, ny = 8, 22; cw, ch = 2 * WX / nx, (NY - 0.08) / ny
    for i in range(nx):
        for j in range(ny):
            x, y = -WX + (i + 0.5) * cw, 0.08 + (j + 0.5) * ch
            k = 0.84 if math.hypot((x - 1.25) / 0.7, (y - 9.7) / 0.9) < 1.0 + 0.25 * math.sin(3 * i + 5 * j) else rnd.uniform(0.96, 1.04)
            for a, b, za, zb, c in ((0.47, 0.41, 0.0, -0.022, 1.0), (0.27, 0.15, -0.022, -0.045, 1.06)):
                p0 = [(x + sx * cw * a, y + sy * ch * a, CEIL + za) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                p1 = [(x + sx * cw * b, y + sy * ch * b, CEIL + zb) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                t.prism(p0, p1, shade(COL_CEIL, k * c))
    t.done()
    # the cornice round the room, and a picture rail with the plaster above it a shade lighter
    c = Pile("Cornice"); cm = shade(COL_CEIL, 0.92)
    prof = ((0.0, 0.0), (0.16, 0.0), (0.16, -0.03), (0.11, -0.05), (0.05, -0.12), (0.03, -0.17), (0.0, -0.17))
    for s, at, a, b in (("W", -WX, 0.08, NY), ("E", WX, 0.08, NY), ("N", NY, -WX, WX)):
        P = _in_wall(s, at)
        for q0, q1 in zip(prof[1:], prof[2:]):       # strip by strip: the profile is hollow
            c.prism([P(a, 0.0, CEIL + q0[1]), P(a, q0[0], CEIL + q0[1]), P(a, q1[0], CEIL + q1[1]), P(a, 0.0, CEIL + q1[1])],
                    [P(b, 0.0, CEIL + q0[1]), P(b, q0[0], CEIL + q0[1]), P(b, q1[0], CEIL + q1[1]), P(b, 0.0, CEIL + q1[1])], cm) if abs(q0[1] - q1[1]) > 1e-6 else None
        c.on(P, a, b, 0.0, 0.03, 3.10, 3.15, COL_BASE)
    c.done()
    # beadboard and a chair rail where the walls are bare: W by the window, E behind the counter
    w = Pile("Wainscot"); wood = shade(COL_CASE_LT, 1.06)
    for s, at, a, b in (("W", -WX, 0.98, 1.28), ("E", WX, 0.10, 3.28)):
        P = _in_wall(s, at); n = max(1, int(round((b - a) / 0.10)))
        for i in range(n):
            u = a + (b - a) * i / n; w.on(P, u + 0.003, u + (b - a) / n - 0.003, 0.0, 0.024, 0.16, 0.98, shade(wood, 1.0 + 0.05 * ((i * 7) % 3 - 1)))
        w.on(P, a, b, 0.0, 0.032, 0.0, 0.18, COL_CASE); w.on(P, a, b, 0.0, 0.055, 0.97, 1.03, COL_CASE, cut=0.012)
    w.done()
    # the worn red runner down the aisle, a border and a fringe at each end
    y0, y1 = 1.25, 9.30
    make_box("Rug", (AISLE, (y0 + y1) / 2.0, 0.008), (1.1, y1 - y0, 0.012), COL_RUG)
    make_box("Rug_Edge_S", (AISLE, y0 + 0.05, 0.012), (1.1, 0.10, 0.008), COL_RUG_EDGE)
    make_box("Rug_Edge_N", (AISLE, y1 - 0.05, 0.012), (1.1, 0.10, 0.008), COL_RUG_EDGE)
    r = Pile("Rug_Pattern"); rnd = random.Random(8)
    for k in (-1, 1): r.six(AISLE + k * 0.55, AISLE + k * 0.45, y0, y1, 0.013, 0.0165, COL_RUG_EDGE); r.six(AISLE + k * 0.42, AISLE + k * 0.395, y0 + 0.14, y1 - 0.14, 0.013, 0.0165, (0.52, 0.40, 0.24, 1.0))
    for j in range(16):                              # lozenges down the middle, faded where people walk
        y = y0 + 0.40 + j * (y1 - y0 - 0.8) / 15.0; f = 0.75 + 0.25 * abs(math.sin(j * 1.7))
        r.prism([(AISLE - 0.24, y, 0.012), (AISLE, y - 0.19, 0.012), (AISLE + 0.24, y, 0.012), (AISLE, y + 0.19, 0.012)], [(AISLE - 0.24, y, 0.0165), (AISLE, y - 0.19, 0.0165), (AISLE + 0.24, y, 0.0165), (AISLE, y + 0.19, 0.0165)], tuple(COL_RUG[i] * (1 - f) + (0.24, 0.13, 0.12)[i] * f for i in range(3)) + (1.0,))
    for e, y in ((-1, y0), (1, y1)):
        for i in range(27): r.six(AISLE - 0.54 + i * 0.041, AISLE - 0.54 + i * 0.041 + 0.024, y, y + e * (0.05 + 0.02 * rnd.random()), 0.002, 0.012, (0.62, 0.54, 0.40, 1.0))
    r.done()


def build_storefront():
    """South wall: the display window (W), the glazed door, a glazed
    sidelight (E), transoms over all of them, the low mellow bell, and
    the window's books."""
    posts = (-ROOM_W / 2.0, -0.05, 1.05, ROOM_W / 2.0)
    for fx in posts:
        make_box(f"Front_Post_{fx:+.2f}", (fx, 0.0, CEIL / 2.0), (0.14, 0.16, CEIL), COL_FRAME)
    make_box("Front_Header", (0.0, 0.0, CEIL - 0.20), (ROOM_W + 0.2, 0.16, 0.40), COL_FRAME)
    make_box("Front_Sill", (-1.08, 0.0, 0.42), (1.95, 0.20, 0.08), COL_FRAME)
    make_box("Front_Knee", (-1.08, 0.0, 0.20), (1.95, 0.14, 0.40), COL_CASE)
    make_box("Front_Sill_E", (1.58, 0.0, 0.42), (0.95, 0.20, 0.08), COL_FRAME)
    make_box("Front_Knee_E", (1.58, 0.0, 0.20), (0.95, 0.14, 0.40), COL_CASE)
    bars = Pile("Front_Bars")
    for a, b in ((-2.03, -0.12), (0.02, 0.98), (1.12, 2.03)):
        bars.six(a, b, -0.06, 0.06, 2.58, 2.68, COL_FRAME)                     # the transom bar
        for x in ([a + (b - a) / 2.0] if b - a < 1.5 else [a + (b - a) * i / 4.0 for i in (1, 2, 3)]):
            bars.six(x - 0.018, x + 0.018, -0.03, 0.03, 2.66, 3.22, COL_FRAME)  # its small lights
    bars.six(0.02, 0.98, -0.06, 0.06, 2.12, 2.20, COL_FRAME)                    # over the door
    for x in (0.02, 0.945): bars.six(x, x + 0.035, -0.06, 0.06, 0.0, 2.12, COL_FRAME)     # its jambs
    for a, b, z0, z1 in ((0.02, 0.085, 0.0, 2.12), (0.915, 0.98, 0.0, 2.12), (0.02, 0.98, 2.08, 2.13)): bars.six(a, b, -0.052, -0.024, z0, z1, COL_FRAME)     # the stops: no daylight round the leaf
    bars.six(0.02, 0.98, -0.09, 0.09, 0.0, 0.022, COL_BRASS)                    # the threshold
    for s in (-1, 1):                                                            # panels on the knee walls, street side and room side
        for a, b in ((-1.96, -1.42), (-1.36, -0.80), (-0.74, -0.20), (1.18, 1.98)):
            bars.six(a, b, s * 0.066, s * 0.086, 0.07, 0.34, shade(COL_CASE, 1.18))
    bars.done()
    bx("Front_Footing", -2.30, 2.30, -0.24, 0.0, -0.12, 0.012, (0.58, 0.56, 0.52, 1.0))       # the shop's floor boards stop under it
    make_box("Front_Glass", (-1.08, 0.0, 1.52), (1.96, 0.03, 2.16), COL_GLASS)
    make_box("Front_Glass_E", (1.575, 0.0, 1.52), (0.97, 0.03, 2.16), COL_GLASS)
    make_box("Front_Transom_Door", (0.50, 0.0, 2.39), (1.00, 0.03, 0.42), COL_GLASS)
    for i, (a, b) in enumerate(((-2.03, -0.12), (0.02, 0.98), (1.12, 2.03))):
        make_box(f"Front_Transom_{i}", ((a + b) / 2.0, 0.0, 2.94), (b - a + 0.04, 0.03, 0.56), COL_GLASS)
    # the door: a wooden leaf with one long light, shut in its frame
    dn = []
    def leaf(k, x0, x1, z0, z1, t=0.045, col=COL_FRAME):
        dn.append(f"Door_Part_{k}"); bx(dn[-1], x0, x1, -t / 2.0, t / 2.0, z0, z1, col, chamfer=0.006)
    leaf("StileW", 0.06, 0.17, 0.025, 2.11); leaf("StileE", 0.83, 0.94, 0.025, 2.11); leaf("RailT", 0.17, 0.83, 1.99, 2.11); leaf("RailB", 0.17, 0.83, 0.025, 0.34); leaf("RailM", 0.17, 0.83, 0.93, 1.05)
    for s in (-1, 1): leaf(f"Panel{s:+d}", 0.23, 0.77, 0.09, 0.28, 0.06, shade(COL_FRAME, 1.25)) if s > 0 else None
    leaf("Kick", 0.20, 0.80, 0.045, 0.075, 0.064, COL_BRASS)
    join_named("Door", dn)
    make_box("Door_Glass", (0.50, 0.0, 1.17), (0.68, 0.02, 1.66), COL_GLASS)
    h = Pile("Door_Knob")
    for s in (-1, 1):
        h.box((0.885, s * 0.028, 1.02), (0.045, 0.012, 0.20), COL_BRASS)
        h.tube([(0.885, s * 0.03, 1.045), (0.885, s * 0.075, 1.045)], 0.012, COL_BRASS, 8); h.blob((0.885, s * 0.088, 1.045), 0.030, COL_BRASS, noise=0.0, squash=1.0, rings=6, seg=10)
        h.tube([(0.115, s * 0.030, 1.20), (0.115, s * 0.075, 1.22), (0.115, s * 0.075, 1.52), (0.115, s * 0.030, 1.54)], 0.013, COL_BRASS, 6) if s < 0 else None
    for z in (0.35, 1.10, 1.85): h.tube([(0.058, 0.03, z - 0.06), (0.058, 0.03, z + 0.06)], 0.014, COL_BRASS, 8)
    h.done()
    # the bell: old brass, wide in the mouth, on a curl of spring steel screwed to the bar over the door
    make_lathe("Door_Bell", (0.55, 0.17, 2.085), [(0.0, 0.018), (0.058, 0.0), (0.068, 0.0), (0.060, 0.022), (0.048, 0.055), (0.036, 0.082), (0.014, 0.094), (0.014, 0.110), (0.0, 0.110)], COL_BRASS, segments=16)
    a = Pile("Door_Bell_Arm")
    a.box((0.55, 0.068, 2.165), (0.05, 0.016, 0.085), COL_BRASS)
    a.tube([(0.55, 0.070, 2.175), (0.55, 0.105, 2.235), (0.55, 0.150, 2.245), (0.55, 0.176, 2.220), (0.55, 0.172, 2.185)], 0.011, (0.42, 0.36, 0.24, 1.0), 6)
    a.blob((0.55, 0.17, 2.088), 0.016, COL_IRON, noise=0.0, squash=1.0)
    a.done()
    bx("Door_Mat", 0.04, 0.96, 0.16, 0.74, 0.0, 0.016, (0.36, 0.28, 0.18, 1.0))
    # ── the window's floor: a panelled box, and the lazy attractive chaos on it ──
    make_box("Display_Deck", (-1.08, 0.55, 0.50), (1.85, 0.87, 0.06), COL_CASE_LT)
    b = Pile("Display_Box")
    b.six(-2.0, -0.16, 0.08, 0.955, 0.0, 0.47, COL_CASE); b.six(-2.0, -0.145, 0.08, 0.975, 0.0, 0.09, shade(COL_CASE, 0.85))
    for a0, a1 in ((-1.94, -1.38), (-1.32, -0.76), (-0.70, -0.22)): b.six(a0, a1, 0.955, 0.972, 0.13, 0.42, shade(COL_CASE, 1.18))
    b.six(-0.16, -0.143, 0.16, 0.90, 0.13, 0.42, shade(COL_CASE, 1.18))
    b.done()
    z = 0.53; w = Pile("Window_Books"); rnd = random.Random(31)
    tops = {}
    for i, (sx, sy, n, yaw) in enumerate(((-1.80, 0.34, 7, 0.2), (-1.40, 0.62, 9, -0.4), (-0.92, 0.30, 4, 1.3), (-0.42, 0.55, 8, 0.1), (-1.86, 0.74, 5, 1.5), (-1.08, 0.80, 3, 0.5), (-0.66, 0.24, 2, -0.3), (-0.72, 0.82, 6, 0.9), (-0.30, 0.24, 5, 1.2))):
        tops[i] = pile_of(w, sx, sy, z, n, 40 + i, 0.25, 0.175, 0.30, yaw)
    open_book(w, -1.40, 0.62, tops[1], 0.35); open_book(w, -0.72, 0.82, tops[7], 2.4, 0.9, (0.22, 0.28, 0.20, 1.0), True); open_book(w, -1.10, 0.52, z, -0.25, 1.1, (0.42, 0.30, 0.16, 1.0))
    for i, (sx, sy, yaw, zz) in enumerate(((-1.58, 0.26, 0.15, z), (-1.16, 0.22, -0.2, z), (-0.66, 0.24, 0.1, tops[6]), (-1.80, 0.34, 0.0, tops[0]))):
        on_stand(w, sx, sy, zz, yaw, SPINES[(i * 5 + 1) % len(SPINES)], 1.15)
    lying(w, -0.98, 0.98 - 0.12, tops[5], 0.22, 0.15, 0.03, SPINES[2], 0.2)
    w.done()


def _case(side, b, u0, u1, seed, wx, borges=False):
    """one bay of the wall cases, with its books"""
    at = -WX if side == "W" else WX; P = _in_wall(side, at); s = 1 if side == "W" else -1; cy = (u0 + u1) / 2.0; ln = u1 - u0; nm = f"Case_{side}{b}"
    make_box(f"{nm}_Back", (at + s * 0.018, cy, CASE_H / 2.0), (0.036, ln, CASE_H - 0.02), shade(COL_CASE, 0.86))
    for yy in (u0, u1):
        make_box(f"{nm}_V_{yy:.1f}", (wx, yy + (0.025 if yy == u0 else -0.025), 1.45), (CASE_D, 0.05, 2.9), COL_CASE)
    make_box(f"{nm}_Top", (wx, cy, 2.92), (CASE_D + 0.02, ln, 0.05), COL_CASE)
    make_box(f"{nm}_Plinth", (wx - s * 0.012, cy, 0.115), (CASE_D - 0.025, ln - 0.09, 0.23), shade(COL_CASE, 0.80))
    t = Pile(f"{nm}_Trim")
    front = CASE_D + 0.0
    for a, b_ in ((u0 - 0.004, u0 + 0.066), (u1 - 0.066, u1 + 0.004)): t.on(P, a, b_, front, front + 0.018, 0.0, 2.895, COL_CASE_LT, cut=0.008)
    t.on(P, u0 - 0.004, u1 + 0.004, front, front + 0.026, 0.0, 0.10, COL_CASE_LT); t.on(P, u0 + 0.10, u1 - 0.10, front - 0.03, front - 0.012, 0.125, 0.205, shade(COL_CASE, 1.15))
    for k, (z0, z1, o) in enumerate(((2.80, 2.90, 0.02), (2.90, 2.945, 0.045), (2.945, 3.00, 0.075))): t.on(P, u0 - 0.004, u1 + 0.004, 0.0 if k else front - 0.01, front + o, z0, z1, COL_CASE_LT)
    bk = Pile(f"Books_{side}{b}")
    for zi, z in enumerate(SHELVES):
        make_box(f"{nm}_S{zi}", (wx, cy, z), (0.32, ln - 0.08, 0.035), COL_CASE_LT)
        t.on(P, u0 + 0.05, u1 - 0.05, front - 0.02, front + 0.006, z - 0.026, z + 0.021, COL_CASE_LT, cut=0.008)      # the shelf's rounded nose
        for q in (0.24, 0.72):                                                                                          # brass label holders, their cards blank
            uu = u0 + ln * (q + 0.05 * ((seed + zi) % 3)); t.on(P, uu - 0.045, uu + 0.045, front + 0.006, front + 0.011, z - 0.020, z + 0.016, COL_BRASS); t.on(P, uu - 0.038, uu + 0.038, front + 0.011, front + 0.014, z - 0.014, z + 0.010, COL_PAPER)
        hm = min(0.375, 2.80 - 0.01 - (z + 0.02)) if zi == 5 else 0.375
        if zi == 5: hm = 0.27
        if side == "W" and b == 4 and zi == 3:                     # the Borges: a slot kept for Labyrinths
            book_row(bk, P, u0 + 0.075, 9.797, z + 0.018, front - 0.045, seed * 7 + zi, hm); book_row(bk, P, 9.829, u1 - 0.075, z + 0.018, front - 0.045, seed * 7 + zi + 50, hm, 0.9)
        else: book_row(bk, P, u0 + 0.075, u1 - 0.075, z + 0.018, front - 0.045, seed * 7 + zi, hm, 1.0 if (seed + zi) % 4 else 0.86)
    bk.done(); t.done()


def build_wall_cases():
    """Tall bookcases the length of both side walls, broken into bays.
    The Borges is the third shelf from the top of the back-left bay."""
    for b in range(5): _case("W", b, 1.3 + b * 1.9, 3.1 + b * 1.9, 11 + b * 5, -WX + CASE_D / 2.0)
    for b in range(2): _case("E", b, 3.3 + b * 1.9, 5.1 + b * 1.9, 41 + b * 5, WX - CASE_D / 2.0)
    f = Pile("Case_Stiles")             # the bays stand 10 cm apart: a panelled stile closes each slit, the cornice runs across
    for side, at, ys in (("W", -WX, (3.1, 5.0, 6.9, 8.8)), ("E", WX, (5.1,))):
        P = _in_wall(side, at)
        for y in ys:
            f.on(P, y - 0.001, y + 0.101, 0.0, CASE_D - 0.006, 0.0, 2.90, COL_CASE)
            for z0, z1, o in ((0.0, 0.10, 0.026), (2.80, 2.90, 0.02), (2.90, 2.945, 0.045), (2.945, 3.00, 0.075)): f.on(P, y + 0.003, y + 0.097, CASE_D - 0.02 if z0 < 2.85 else 0.0, CASE_D + o, z0, z1, COL_CASE_LT)
    f.done()
    fx = -WX + CASE_D
    # Borges, back left, third shelf down: a card in a wooden block that hooks over the shelf's nose,
    # and Labyrinths itself, pulled a little out of the row
    y_b = 9.42
    make_box("Borges_Sign", (fx + 0.028, y_b, SHELVES[3] - 0.005), (0.03, 0.36, 0.11), COL_CASE_LT)
    make_box("Borges_Sign_Card", (fx + 0.046, y_b, SHELVES[3] - 0.005), (0.008, 0.31, 0.075), COL_SIGN)
    p = Pile("Labyrinths_Book"); P = _in_wall("W", -WX)
    _spine(p, P, 9.80, 0.026, 0.215, CASE_D - 0.19, CASE_D + 0.012, SHELVES[3] + 0.0185, (0.62, 0.56, 0.42, 1.0), 0.0, None, "round"); p.done()
    # North wall case, the width of the shop
    x0, x1 = -WX + CASE_D, WX
    make_box("Case_N_Back", ((x0 + x1) / 2.0, NY - 0.018, 1.45), (x1 - x0, 0.036, 2.9), shade(COL_CASE, 0.86))
    make_box("Case_N_Plinth", ((x0 + x1) / 2.0, NY - 0.155, 0.115), (x1 - x0 - 0.02, 0.30, 0.23), shade(COL_CASE, 0.80))
    make_box("Case_N_Top", ((x0 + x1) / 2.0, NY - 0.18, 2.92), (x1 - x0, 0.36, 0.05), COL_CASE)
    P = _in_wall("N", NY); t = Pile("Case_N_Trim"); bk = Pile("Books_N"); div = [x0 + (x1 - x0) * i / 3.0 for i in range(4)]
    for i, xx in enumerate(div):
        make_box(f"Case_N_V_{i}", (min(max(xx, x0 + 0.025), x1 - 0.025), NY - 0.17, 1.45), (0.05, 0.34, 2.9), COL_CASE)
        t.on(P, max(xx - 0.045, x0), min(xx + 0.045, x1), 0.34, 0.358, 0.0, 2.895, COL_CASE_LT, cut=0.008)
    t.on(P, x0, x1, 0.34, 0.366, 0.0, 0.10, COL_CASE_LT)
    for k, (z0, z1, o) in enumerate(((2.80, 2.90, 0.02), (2.90, 2.945, 0.045), (2.945, 3.00, 0.075))): t.on(P, x0, x1, 0.0 if k else 0.33, 0.34 + o, z0, z1, COL_CASE_LT)
    for zi, z in enumerate(SHELVES):
        make_box(f"Case_N_S{zi}", ((x0 + x1) / 2.0, NY - 0.18, z), (x1 - x0 - 0.05, 0.32, 0.035), COL_CASE_LT)
        t.on(P, x0 + 0.05, x1 - 0.05, 0.32, 0.346, z - 0.026, z + 0.021, COL_CASE_LT, cut=0.008)
        for i in range(3): book_row(bk, P, div[i] + 0.055, div[i + 1] - 0.055, z + 0.018, 0.295, 71 + zi * 3 + i, 0.27 if zi == 5 else 0.375, 0.88 if (zi * 3 + i) % 5 == 2 else 1.0)
    bk.done(); t.done()
    make_box("Case_NW_Corner", ((-WX + x0) / 2.0, (10.7 + NY) / 2.0, 1.47), (x0 + WX, NY - 10.7, 2.94), COL_CASE)      # the corner between the two runs
    # what has collected on top of the cases
    q = Pile("Case_Top_Things"); rnd = random.Random(12); z = 3.002
    for i, (sx, y, n) in enumerate(((-1.80, 1.75, 5), (-1.82, 3.70, 3), (-1.80, 4.60, 6), (-1.80, 7.35, 4), (-1.82, 9.20, 5), (1.80, 3.80, 4), (1.80, 4.45, 6), (1.80, 6.70, 3))): pile_of(q, sx, y, z, n, 90 + i, 0.27, 0.19, 0.3, 1.5)
    for sx, y, w_, d_, h_, c in ((-1.82, 2.55, 0.32, 0.46, 0.30, COL_CARD), (-1.82, 5.55, 0.32, 0.52, 0.24, shade(COL_CARD, 0.86)), (-1.82, 8.35, 0.32, 0.42, 0.34, shade(COL_CARD, 1.1)), (1.82, 5.60, 0.32, 0.50, 0.30, COL_CARD), (-0.6, 10.92, 0.50, 0.32, 0.28, COL_CARD), (1.15, 10.92, 0.44, 0.32, 0.34, shade(COL_CARD, 0.9))):
        q.box((sx, y, z + h_ / 2.0), (w_, d_, h_), c, yaw=0.04 * ((y * 7) % 3 - 1)); q.box((sx, y, z + h_ + 0.012), (w_ + 0.02, d_ + 0.02, 0.024), shade(c, 0.9), yaw=0.04 * ((y * 7) % 3 - 1)); q.box((sx, y, z + h_ + 0.026), (0.055 if w_ < d_ else w_ + 0.022, d_ + 0.022 if w_ < d_ else 0.055, 0.006), (0.66, 0.56, 0.38, 1.0), yaw=0.04 * ((y * 7) % 3 - 1))
    pile_of(q, 0.30, 10.92, z, 5, 99, 0.27, 0.19, 0.2)
    q.done()
    make_lathe("Case_Top_Globe_Foot", (-1.80, 6.45, z), [(0.0, 0.0), (0.10, 0.0), (0.10, 0.02), (0.03, 0.05), (0.02, 0.12), (0.0, 0.12)], COL_CASE_LT, segments=14)
    make_blob("Case_Top_Globe", (-1.80, 6.45, z + 0.27), 0.16, (0.46, 0.48, 0.36, 1.0), noise=0.0, squash=1.0, rings=9, segments=16)


def build_counter():
    """Hal's counter along the east wall: panelled to the shop, open on
    his side; the register, books being priced, the reading lamp, his
    book, his stool, and the wall at his back."""
    with turned(COUNTER_AT): _build_counter()
    build_counter_wall()


def _build_counter():
    cx, cy = COUNTER_AT[0]
    tbox("Counter_Top", (cx, cy, 0.985), (1.36, 0.66, 0.05), COL_COUNTER)
    for nm, s in (("Counter_Front", -1), ("Counter_End", 1)): tbox(nm, (cx + s * 0.62, cy, 0.48), (0.05, 0.58, 0.96), COL_CASE)      # its two ends
    tbox("Counter_Side_S", (cx, cy - 0.265, 0.48), (1.19, 0.05, 0.96), COL_CASE)
    t = Pile("Counter_Side_N")                                    # Hal's side of it
    t.six(cx - 0.645, cx + 0.645, cy - 0.24, cy + 0.27, 0.0, 0.10, shade(COL_CASE, 0.8))
    for x in (cx - 0.60, cx + 0.0, cx + 0.60): t.six(x - 0.022, x + 0.022, cy - 0.24, cy + 0.296, 0.10, 0.96, COL_CASE_LT)
    for z in (0.10, 0.44): t.six(cx - 0.60, cx + 0.60, cy - 0.24, cy + 0.28, z, z + 0.03, COL_CASE_LT)
    for a, b in ((cx - 0.575, cx - 0.025), (cx + 0.025, cx + 0.575)):
        t.six(a, b, cy + 0.04, cy + 0.292, 0.80, 0.94, shade(COL_CASE_LT, 1.1)); t.lathe(((a + b) / 2.0, cy + 0.312, 0.855), [(0.0, 0.0), (0.02, 0.006), (0.02, 0.026), (0.0, 0.032)], COL_BRASS, 8)
    t.six(cx - 0.62, cx + 0.62, cy - 0.24, cy + 0.27, 0.94, 0.962, COL_CASE)
    for i in range(3): t.six(cx - 0.52 + i * 0.012, cx - 0.12 + i * 0.012, cy - 0.16 + i * 0.01, cy + 0.20, 0.47 + i * 0.03, 0.496 + i * 0.03, (0.62, 0.50, 0.34, 1.0))     # paper bags
    pile_of(t, cx + 0.30, cy + 0.06, 0.47, 5, 61, 0.26, 0.19, 0.12); pile_of(t, cx - 0.30, cy + 0.06, 0.13, 6, 62, 0.26, 0.19, 0.12)
    t.six(cx + 0.08, cx + 0.52, cy - 0.18, cy + 0.20, 0.13, 0.36, COL_CARD)
    t.done()
    f = Pile("Counter_Panels"); lt = shade(COL_CASE, 1.22)
    for a, b in ((cx - 0.58, cx - 0.21), (cx - 0.185, cx + 0.185), (cx + 0.21, cx + 0.58)): f.six(a, b, cy - 0.308, cy - 0.29, 0.20, 0.84, lt); f.six(a + 0.05, b - 0.05, cy - 0.318, cy - 0.306, 0.26, 0.78, shade(lt, 1.12))
    f.six(cx - 0.675, cx + 0.675, cy - 0.32, cy - 0.29, 0.0, 0.14, COL_CASE_LT); f.six(cx - 0.668, cx + 0.668, cy - 0.313, cy - 0.29, 0.90, 0.96, COL_CASE_LT)
    for s in (-1, 1):
        for a, b in ((cy - 0.25, cy - 0.02), (cy + 0.02, cy + 0.25)): f.six(cx + s * 0.663, cx + s * 0.645, a, b, 0.20, 0.84, lt); f.six(cx + s * 0.673, cx + s * 0.661, a + 0.045, b - 0.045, 0.26, 0.78, shade(lt, 1.12))
        f.six(cx + s * 0.675, cx + s * 0.645, cy - 0.29, cy + 0.30, 0.0, 0.14, COL_CASE_LT); f.six(cx + s * 0.668, cx + s * 0.645, cy - 0.29, cy + 0.295, 0.90, 0.96, COL_CASE_LT)
    f.done()
    TOP = 1.01
    # the register: old, mechanical, brass; its keys face Hal, its figures show both ways
    rx, ry = cx - 0.34, cy - 0.06      # at the far end from the door
    tbox("Register", (rx, ry - 0.06, TOP + 0.20), (0.40, 0.26, 0.40), (0.34, 0.26, 0.14, 1.0))
    r = Pile("Register_Keys"); br = COL_BRASS; dk = shade(COL_FRAME, 1.0)
    r.six(rx - 0.235, rx + 0.235, ry - 0.215, ry + 0.215, TOP, TOP + 0.115, shade(COL_CASE_LT, 1.05), cut=0.012); r.six(rx - 0.19, rx + 0.19, ry + 0.213, ry + 0.226, TOP + 0.022, TOP + 0.095, br)
    r.prism([(rx - 0.19, ry + 0.06, TOP + 0.115), (rx - 0.19, ry + 0.205, TOP + 0.115), (rx - 0.19, ry + 0.205, TOP + 0.15), (rx - 0.19, ry + 0.06, TOP + 0.29)], [(rx + 0.19, ry + 0.06, TOP + 0.115), (rx + 0.19, ry + 0.205, TOP + 0.115), (rx + 0.19, ry + 0.205, TOP + 0.15), (rx + 0.19, ry + 0.06, TOP + 0.29)], dk)
    for i in range(4):
        for j in range(7): r.box((rx - 0.15 + j * 0.05, ry + 0.19 - i * 0.032, TOP + 0.182 + i * 0.031), (0.026, 0.026, 0.030), COL_SIGN if (i + j) % 5 else (0.46, 0.16, 0.12, 1.0))
    for s in (-1, 1): r.six(rx - 0.16, rx + 0.16, ry - 0.06 + s * 0.13, ry - 0.06 + s * 0.146, TOP + 0.30, TOP + 0.375, dk); r.six(rx - 0.18, rx + 0.18, ry - 0.06 + s * 0.128, ry - 0.06 + s * 0.142, TOP + 0.10, TOP + 0.27, br) if s < 0 else None
    for i in range(3): r.six(rx - 0.11 + i * 0.08, rx - 0.055 + i * 0.08, ry - 0.215, ry - 0.205, TOP + 0.312, TOP + 0.363, COL_SIGN)
    r.prism([(rx - 0.21, ry - 0.20, TOP + 0.40), (rx + 0.21, ry - 0.20, TOP + 0.40), (rx + 0.17, ry - 0.17, TOP + 0.445), (rx - 0.17, ry - 0.17, TOP + 0.445)], [(rx - 0.21, ry + 0.08, TOP + 0.40), (rx + 0.21, ry + 0.08, TOP + 0.40), (rx + 0.17, ry + 0.05, TOP + 0.445), (rx - 0.17, ry + 0.05, TOP + 0.445)], br)
    r.tube([(rx + 0.20, ry - 0.02, TOP + 0.20), (rx + 0.262, ry - 0.02, TOP + 0.20), (rx + 0.262, ry + 0.09, TOP + 0.27)], 0.012, (0.55, 0.52, 0.46, 1.0)); r.blob((rx + 0.262, ry + 0.10, TOP + 0.276), 0.022, dk, noise=0.0, squash=1.0)
    r.done()
    # books being priced, his hardcover face down, a mug, a saucer of pencils
    c = Pile("CounterStack"); pile_of(c, cx + 0.46, cy - 0.16, TOP, 6, 71, 0.24, 0.17, 0.2, 0.1); pile_of(c, cx + 0.15, cy - 0.20, TOP, 3, 72, 0.22, 0.16, 0.2, 0.2)
    c.lathe((cx + 0.585, cy + 0.22, TOP), [(0.0, 0.0), (0.036, 0.0), (0.040, 0.01), (0.040, 0.092), (0.034, 0.092), (0.032, 0.070), (0.0, 0.070)], (0.70, 0.66, 0.56, 1.0), 12); c.tube([(cx + 0.543, cy + 0.22, TOP + 0.022), (cx + 0.513, cy + 0.22, TOP + 0.035), (cx + 0.513, cy + 0.22, TOP + 0.065), (cx + 0.543, cy + 0.22, TOP + 0.078)], 0.0085, (0.70, 0.66, 0.56, 1.0))
    c.lathe((cx - 0.045, cy - 0.265, TOP), [(0.0, 0.0), (0.040, 0.0), (0.044, 0.10), (0.036, 0.10), (0.034, 0.02), (0.0, 0.02)], (0.30, 0.34, 0.26, 1.0), 10)
    for i in range(4): a = i * 1.7; c.box((cx - 0.045 + 0.014 * math.cos(a), cy - 0.265 + 0.014 * math.sin(a), TOP + 0.115), (0.013, 0.013, 0.16), SPINES[(i * 4 + 2) % 16], roll=0.12 * math.sin(a), pitch=0.12 * math.cos(a))
    c.done()
    h = Pile("Hal_Book"); open_book(h, cx + 0.32, cy + 0.14, TOP, 0.15, 1.05, (0.20, 0.30, 0.34, 1.0), True); h.done()
    # brass reading lamp, a green half-round shade
    lx, ly = cx + 0.10, cy + 0.02
    tlathe("CounterLamp_Post", (lx, ly, TOP), [(0.0, 0.0), (0.085, 0.0), (0.085, 0.014), (0.03, 0.035), (0.013, 0.05), (0.013, 0.30), (0.022, 0.31), (0.022, 0.33), (0.0, 0.33)], COL_BRASS, segments=14)
    s = Pile("CounterLamp_Shade"); n = 8; L = 0.15
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
        q = [(math.cos(a), math.sin(a)) for a in (a0, a1)]
        ring = [(q[0][0] * 0.075, q[0][1] * 0.080), (q[1][0] * 0.075, q[1][1] * 0.080), (q[1][0] * 0.066, q[1][1] * 0.071), (q[0][0] * 0.066, q[0][1] * 0.071)]
        s.prism([(lx - L, ly + u, TOP + 0.30 + v) for u, v in ring], [(lx + L, ly + u, TOP + 0.30 + v) for u, v in ring], COL_SHADE)
    s.done()
    tbox("CounterLamp_Bulb", (lx, ly, TOP + 0.335), (0.22, 0.035, 0.03), COL_LAMP)
    # his stool: a turned seat on four splayed legs and a ring
    sx, sy = cx - 0.02, cy + 0.67
    tlathe("Stool_Seat", (sx, sy, 0.60), [(0.0, 0.0), (0.15, 0.0), (0.18, 0.015), (0.18, 0.035), (0.15, 0.052), (0.0, 0.040)], COL_CASE_LT, segments=18)
    for li in range(4):
        a = li * math.pi / 2.0 + 0.4; ttube(f"Stool_Leg_{li}", [(sx + 0.10 * math.cos(a), sy + 0.10 * math.sin(a), 0.605), (sx + 0.19 * math.cos(a), sy + 0.19 * math.sin(a), 0.0)], 0.017, COL_CASE, segments=8)
    ttube("Stool_Ring", [(sx + 0.155 * math.cos(k * math.tau / 12), sy + 0.155 * math.sin(k * math.tau / 12), 0.235) for k in range(13)], 0.011, COL_BRASS, segments=6)


def build_counter_wall():
    # the wall behind: the shelf of put-by books, a cork board, a framed picture, the switch
    E = _in_wall("E", WX); w = Pile("Counter_Wall")
    for z, sd in ((1.42, 81), (1.86, 82)):
        w.on(E, 2.32, 3.22, 0.0, 0.24, z, z + 0.03, COL_CASE_LT)
        for u in (2.42, 3.10): w.prism([E(u, 0.0, z), E(u, 0.20, z), E(u, 0.0, z - 0.16)], [E(u + 0.03, 0.0, z), E(u + 0.03, 0.20, z), E(u + 0.03, 0.0, z - 0.16)], COL_CASE)
        book_row(w, E, 2.35, 3.18, z + 0.031, 0.215, sd, 0.31, 0.8 if sd == 81 else 0.55, 0.205, "round")
    w.lathe(E(2.98, 0.12, 1.891), [(0.0, 0.0), (0.055, 0.0), (0.06, 0.02), (0.06, 0.13), (0.05, 0.15), (0.05, 0.17), (0.0, 0.17)], (0.40, 0.18, 0.13, 1.0), 12)
    w.on(E, 1.36, 2.20, 0.0, 0.022, 1.42, 2.02, (0.56, 0.42, 0.27, 1.0))
    for a, b, c0, c1 in ((1.32, 2.24, 1.38, 1.43), (1.32, 2.24, 2.01, 2.06), (1.32, 1.37, 1.43, 2.01), (2.19, 2.24, 1.43, 2.01)): w.on(E, a, b, 0.0, 0.035, c0, c1, COL_CASE_LT)
    rnd = random.Random(5)
    for i, (u, z, a, b) in enumerate(((1.52, 1.86, 0.15, 0.20), (1.74, 1.80, 0.13, 0.17), (1.98, 1.88, 0.20, 0.14), (1.50, 1.58, 0.18, 0.13), (1.78, 1.56, 0.14, 0.20), (2.06, 1.60, 0.15, 0.19))):
        w.box(E(u, 0.026, z), (0.008, a, b), shade(COL_PAPER, rnd.uniform(0.85, 1.1)) if i % 3 else (0.66, 0.58, 0.36, 1.0), roll=rnd.uniform(-0.10, 0.10)); w.box(E(u, 0.036, z + b * 0.40), (0.014, 0.016, 0.016), (0.60, 0.18, 0.12, 1.0))
    w.done()
    frame("Counter_Picture", "E", WX, 1.78, 2.50, 0.62, 0.48, COL_CASE_LT, (0.46, 0.47, 0.34, 1.0))
    pc = Pile("Counter_Picture_Scene"); landscape(pc, E, 1.52, 2.04, 2.31, 2.69, 1); pc.done()
    make_light_switch("Door_Switch", (ROOM_W / 2.0, 1.21), axis='Y', face_sign=-1)


def build_coffee():
    """the coffee the shop smells of: a low cabinet in the corner by the sidelight"""
    y0, y1, x0 = 0.32, 1.10, 1.55
    bx("Coffee_Cabinet", x0, WX - 0.056, y0, y1, 0.08, 0.80, COL_CASE_LT)
    c = Pile("Coffee_Cabinet_Trim"); c.six(x0 - 0.03, WX - 0.055, y0 - 0.03, y1 + 0.03, 0.80, 0.84, COL_COUNTER, cut=0.01); c.six(x0 + 0.03, WX - 0.06, y0 + 0.02, y1 - 0.02, 0.0, 0.08, shade(COL_CASE, 0.8))
    for a, b in ((y0 + 0.03, (y0 + y1) / 2 - 0.012), ((y0 + y1) / 2 + 0.012, y1 - 0.03)):
        c.six(x0 - 0.016, x0, a, b, 0.12, 0.77, shade(COL_CASE_LT, 1.12)); c.six(x0 - 0.026, x0 - 0.014, a + 0.05, b - 0.05, 0.18, 0.71, COL_CASE_LT)
    for y in ((y0 + y1) / 2 - 0.045, (y0 + y1) / 2 + 0.045): c.blob((x0 - 0.035, y, 0.50), 0.016, COL_BRASS, noise=0.0, squash=1.0)
    c.done()
    m = Pile("Coffee_Things"); z = 0.84; bk, st = (0.15, 0.14, 0.13, 1.0), (0.62, 0.60, 0.55, 1.0); mx, my = 1.79, 0.55
    m.six(mx - 0.11, mx + 0.11, my - 0.09, my + 0.09, z, z + 0.035, bk, cut=0.008); m.six(mx + 0.03, mx + 0.11, my - 0.09, my + 0.09, z + 0.035, z + 0.33, bk); m.six(mx - 0.11, mx + 0.11, my - 0.095, my + 0.095, z + 0.24, z + 0.345, st, cut=0.015)
    m.lathe((mx - 0.04, my, z + 0.036), [(0.0, 0.0), (0.055, 0.0), (0.066, 0.04), (0.060, 0.10), (0.042, 0.125), (0.046, 0.14), (0.0, 0.14)], (0.16, 0.09, 0.06, 1.0), 12); m.tube([(mx - 0.10, my, z + 0.06), (mx - 0.145, my, z + 0.08), (mx - 0.145, my, z + 0.14), (mx - 0.085, my, z + 0.155)], 0.011, bk)
    m.lathe((1.84, 0.82, z), [(0.0, 0.0), (0.062, 0.0), (0.062, 0.16), (0.066, 0.162), (0.066, 0.185), (0.0, 0.185)], (0.44, 0.16, 0.12, 1.0), 14)                                                # a can of grounds
    for i, (x, y, k) in enumerate(((1.66, 0.80, 0), (1.70, 0.92, 1), (1.62, 0.98, 2), (1.80, 0.99, 3))):
        q = ((0.70, 0.66, 0.56, 1.0), (0.26, 0.34, 0.30, 1.0), (0.52, 0.30, 0.18, 1.0), (0.66, 0.60, 0.44, 1.0))[k]
        m.lathe((x, y, z), [(0.0, 0.0), (0.034, 0.0), (0.040, 0.01), (0.040, 0.09), (0.034, 0.09), (0.032, 0.03), (0.0, 0.03)], q, 12); a = 2.4 + i; m.tube([(x + math.cos(a) * 0.036, y + math.sin(a) * 0.036, z + 0.02), (x + math.cos(a) * 0.066, y + math.sin(a) * 0.066, z + 0.032), (x + math.cos(a) * 0.066, y + math.sin(a) * 0.066, z + 0.062), (x + math.cos(a) * 0.036, y + math.sin(a) * 0.036, z + 0.074)], 0.008, q)
    m.done()
    frame("Coffee_Picture", "E", WX, 0.70, 1.72, 0.46, 0.60, COL_CASE_LT, (0.60, 0.55, 0.42, 1.0))
    E = _in_wall("E", WX); p = Pile("Coffee_Picture_Scene"); fern_print(p, E, 0.52, 0.88, 1.47, 1.97); p.done()


def build_window_corner():
    """the W wall between the display and the first case, over the window's books"""
    W = _in_wall("W", -WX); w = Pile("Corner_Board")
    w.on(W, 0.20, 1.12, 0.0, 0.024, 1.30, 2.02, (0.56, 0.42, 0.27, 1.0))
    for a, b, c0, c1 in ((0.16, 1.16, 1.26, 1.31), (0.16, 1.16, 2.01, 2.06), (0.16, 0.21, 1.31, 2.01), (1.11, 1.16, 1.31, 2.01)): w.on(W, a, b, 0.0, 0.036, c0, c1, COL_CASE_LT)
    rnd = random.Random(9)
    for i, (u, z, a, b) in enumerate(((0.36, 1.82, 0.20, 0.28), (0.62, 1.86, 0.18, 0.18), (0.90, 1.80, 0.24, 0.30), (0.34, 1.48, 0.16, 0.22), (0.62, 1.52, 0.22, 0.30), (0.90, 1.46, 0.20, 0.16))):
        w.box(W(u, 0.028, z), (0.008, a, b), (shade(COL_PAPER, rnd.uniform(0.85, 1.1)), (0.60, 0.44, 0.26, 1.0), (0.36, 0.44, 0.38, 1.0))[i % 3], roll=rnd.uniform(-0.08, 0.08)); w.box(W(u, 0.037, z + b * 0.42), (0.014, 0.016, 0.016), (0.60, 0.18, 0.12, 1.0))
    w.done()
    frame("Corner_Picture", "W", -WX, 0.66, 2.50, 0.70, 0.52, COL_CASE_LT, (0.50, 0.46, 0.34, 1.0))
    p = Pile("Corner_Picture_Scene"); sail_picture(p, W, 0.36, 0.96, 2.29, 2.71); p.done()


def build_center_tables():
    """Two display tables forming the aisle's east edge: turned legs, a
    shelf below with boxes, books in piles, in rows, face up and open."""
    for ti, ty in enumerate((3.9, 6.1)):
        make_box(f"Table_{ti}_Top", (0.75, ty, 0.725), (0.94, 1.44, 0.045), COL_CASE_LT)
        for lx, ly in ((0.4, ty - 0.6), (1.1, ty - 0.6), (0.4, ty + 0.6), (1.1, ty + 0.6)):
            make_lathe(f"Table_{ti}_Leg_{lx:.1f}_{ly:.1f}", (lx, ly, 0.0), [(0.0, 0.0), (0.022, 0.0), (0.030, 0.05), (0.024, 0.10), (0.040, 0.20), (0.046, 0.27), (0.034, 0.36), (0.030, 0.46), (0.044, 0.52), (0.044, 0.70), (0.0, 0.70)], COL_CASE, segments=10)
        t = Pile(f"Table_{ti}_Frame"); c = shade(COL_CASE, 1.12)
        for s in (-1, 1): t.six(0.75 - 0.36, 0.75 + 0.36, ty + s * 0.615 - 0.014, ty + s * 0.615 + 0.014, 0.60, 0.705, c); t.six(0.75 + s * 0.365 - 0.014, 0.75 + s * 0.365 + 0.014, ty - 0.61, ty + 0.61, 0.60, 0.705, c)
        t.six(0.40, 1.10, ty - 0.62, ty + 0.62, 0.20, 0.226, COL_CASE_LT)
        t.done()
        u = Pile(f"Table_{ti}_Boxes"); z = 0.226; rnd = random.Random(50 + ti)
        for k, (y, a, h) in enumerate(((ty - 0.36, 0.40, 0.17), (ty + 0.12, 0.36, 0.21), (ty + 0.46, 0.20, 0.0))):
            if not h: pile_of(u, 0.72, y, z, 6, 130 + ti, 0.26, 0.18, 0.15); continue
            col = shade(COL_CARD, (0.95, 1.1)[k]); x0, x1, y0, y1 = 0.50, 1.02, y - a / 2.0, y + a / 2.0
            for q in ((x0, x1, y0, y0 + 0.012), (x0, x1, y1 - 0.012, y1), (x0, x0 + 0.012, y0, y1), (x1 - 0.012, x1, y0, y1)): u.six(*q, z, z + h, col)
            P = lambda uu, d, zz, X=x1: (X - 0.02 - d, uu, zz)
            for r in range(2): book_row(u, lambda uu, d, zz, X=x0 + 0.02 + 0.25 * r: (X + 0.21 - d, uu, zz), y0 + 0.016, y1 - 0.016, z + 0.004, 0.20, 140 + ti * 9 + k * 3 + r, 0.24, 1.0, 0.17, "round")
        u.done()
        # on top
        b = Pile(f"Table_{ti}_Books"); z = 0.748; k0 = ti * 13
        if ti == 0:
            layout = ((0.46, -0.52, 5), (0.74, -0.55, 1), (1.02, -0.50, 7), (0.45, -0.20, 1), (0.72, -0.22, 3), (0.46, 0.14, 4), (0.74, 0.12, 1), (0.45, 0.50, 2), (0.70, 0.52, 6))
        else:
            layout = ((0.46, -0.54, 2), (0.74, -0.52, 4), (1.04, -0.54, 1), (0.45, -0.18, 6), (1.03, -0.20, 3), (0.46, 0.18, 1), (0.76, 0.20, 5), (0.47, 0.54, 3), (0.76, 0.54, 1), (1.03, 0.52, 4))
        for i, (x, dy, n) in enumerate(layout): pile_of(b, x, ty + dy, z, n, 200 + k0 + i, 0.235, 0.165, 0.10 if n > 1 else 0.05, math.pi / 2.0 + rnd.uniform(-0.15, 0.15))
        if ti == 0:
            open_book(b, 1.02, ty - 0.16, z, 1.7, 1.0, (0.24, 0.30, 0.20, 1.0))
            P = lambda uu, d, zz: (1.16 - d, uu, zz)
            for y in (ty + 0.10, ty + 0.655): b.six(0.96, 1.15, y - 0.012, y + 0.012, z, z + 0.17, COL_CASE); b.six(0.96, 1.15, y - (0.10 if y > ty + 0.3 else 0.0), y + (0.0 if y > ty + 0.3 else 0.10), z, z + 0.006, COL_CASE)
            book_row(b, P, ty + 0.114, ty + 0.641, z + 0.006, 0.19, 233, 0.27, 1.0, 0.17, "round")
        else:
            open_book(b, 0.76, ty - 0.19, z, 1.4, 1.05, (0.40, 0.18, 0.14, 1.0)); on_stand(b, 1.02, ty + 0.18, z, 0.9 + math.pi / 2, SPINES[4], 1.15)
        b.done()


def build_ladder():
    """The rolling ladder, leaning from its brass rail out to its wheels"""
    x_t, x_b, z_t, y0, y1 = -1.535, -1.02, 3.02, 5.60, 6.02
    def at(z): return x_b + (x_t - x_b) * z / z_t
    for nm, y in (("L", y0), ("R", y1)):
        make_rot_box(f"Ladder_Rail_{nm}", ((x_t + x_b) / 2.0, y, z_t / 2.0 + 0.05), (0.075, 0.032, math.hypot(z_t, x_t - x_b) - 0.10), COL_CASE_LT, pitch=math.atan2(x_t - x_b, z_t))
    for s in range(8): z = 0.38 + s * 0.345; make_rot_box(f"Ladder_Rung_{s}", (at(z), (y0 + y1) / 2.0, z), (0.085, y1 - y0, 0.026), shade(COL_CASE_LT, 1.12))
    k = Pile("Ladder_Iron")
    for y in (y0, y1):
        k.tube([(x_b + 0.005, y - 0.022, 0.055), (x_b + 0.005, y + 0.022, 0.055)], 0.055, COL_IRON, 12); k.box((x_b - 0.005, y, 0.12), (0.055, 0.045, 0.10), COL_BRASS)
        k.tube([(x_t - 0.015, y, 2.98), (x_t + 0.022, y, 3.035), (x_t - 0.014, y, 3.062), (x_t - 0.046, y, 3.03)], 0.014, COL_BRASS)
    k.done()
    make_cyl("Ladder_Brass_Rail", (-1.55, 6.0, 3.02), 0.02, 9.4, COL_BRASS, segments=8, axis='Y')
    for i, y in enumerate((1.35, 3.15, 5.05, 6.95, 8.85, 10.65)): make_box(f"Ladder_Brass_Bracket_{i}", (-1.60, y, 3.015), (0.11, 0.035, 0.03), COL_BRASS)


def build_back():
    """the back of the shop: the periodicals, the book truck, the box of paperbacks by the counter"""
    # the periodicals rack on the E wall past the opening: seven sloping tiers of magazines
    E = _in_wall("E", WX); y0, y1 = 9.30, 10.64; r = Pile("Periodicals_Rack"); m = Pile("Periodicals"); rnd = random.Random(77)
    zt = 2.20
    for u in (y0, y1 - 0.035): r.prism([E(u, 0.0, 0.0), E(u, 0.46, 0.0), E(u, 0.46, 0.12), E(u, 0.12, zt), E(u, 0.0, zt)], [E(u + 0.035, 0.0, 0.0), E(u + 0.035, 0.46, 0.0), E(u + 0.035, 0.46, 0.12), E(u + 0.035, 0.12, zt), E(u + 0.035, 0.0, zt)], COL_CASE)
    a, b = y0 + 0.034, y1 - 0.034; r.prism([E(a, 0.002, 0.002), E(a, 0.40, 0.002), E(a, 0.40, 0.12), E(a, 0.06, zt - 0.002), E(a, 0.002, zt - 0.002)], [E(b, 0.002, 0.002), E(b, 0.40, 0.002), E(b, 0.40, 0.12), E(b, 0.06, zt - 0.002), E(b, 0.002, zt - 0.002)], shade(COL_CASE, 0.85))
    r.on(E, y0 - 0.03, y1 + 0.03, 0.0, 0.16, zt, zt + 0.05, COL_CASE_LT)
    for t in range(6):
        z = 0.16 + t * 0.335; d = 0.40 - 0.34 * (z - 0.12) / (zt - 0.12)
        r.on(E, y0 + 0.03, y1 - 0.03, d - 0.03, d + 0.055, z, z + 0.022, COL_CASE_LT); r.on(E, y0 + 0.03, y1 - 0.03, d + 0.042, d + 0.058, z, z + 0.075, COL_CASE_LT)
        u = y0 + 0.05
        while u < y1 - 0.22:
            w, h = rnd.uniform(0.19, 0.225), rnd.uniform(0.265, 0.30); col = SPINES[rnd.randrange(16)] if rnd.random() < 0.55 else shade(COL_PAPER, rnd.uniform(0.75, 1.05)); s = 0.155
            c = lambda zz, dd: d + 0.034 - s * (zz - z) + dd
            for q in range(rnd.randrange(1, 4)):
                o = 0.010 * q; m.prism([E(u + o, c(z + 0.024, -0.012), z + 0.024), E(u + o, c(z + 0.024, 0.0), z + 0.024), E(u + o, c(z + h, 0.0), z + h + o), E(u + o, c(z + h, -0.012), z + h + o)], [E(u + o + w, c(z + 0.024, -0.012), z + 0.024), E(u + o + w, c(z + 0.024, 0.0), z + 0.024), E(u + o + w, c(z + h, 0.0), z + h + o), E(u + o + w, c(z + h, -0.012), z + h + o)], shade(col, 1.0 - 0.08 * q))
            a, b = z + h * 0.30, z + h * 0.68; m.prism([E(u + 0.02, c(a, 0.0), a), E(u + 0.02, c(a, 0.003), a), E(u + 0.02, c(b, 0.003), b), E(u + 0.02, c(b, 0.0), b)], [E(u + w - 0.02, c(a, 0.0), a), E(u + w - 0.02, c(a, 0.003), a), E(u + w - 0.02, c(b, 0.003), b), E(u + w - 0.02, c(b, 0.0), b)], shade(col, 1.35 if sum(col[:3]) < 1.3 else 0.6))
            u += w + rnd.uniform(0.012, 0.03)
    r.done(); m.done()
    frame("Back_Picture", "E", WX, 9.97, 2.70, 0.80, 0.52, COL_CASE_LT, (0.40, 0.42, 0.32, 1.0))
    p = Pile("Back_Picture_Scene"); landscape(p, E, 9.62, 10.32, 2.49, 2.91, 4); p.done()
    # the book truck: two sloped shelves between shaped ends, on casters
    x, y = 0.95, 10.06; t = Pile("Book_Truck"); c = shade(COL_CASE_LT, 1.05)
    for s in (-1, 1):
        X = x + s * 0.44; t.prism([(X - 0.016, y - 0.21, 0.13), (X - 0.016, y + 0.21, 0.13), (X - 0.016, y + 0.23, 0.90), (X - 0.016, y + 0.10, 1.04), (X - 0.016, y - 0.10, 1.04), (X - 0.016, y - 0.23, 0.90)], [(X + 0.016, y - 0.21, 0.13), (X + 0.016, y + 0.21, 0.13), (X + 0.016, y + 0.23, 0.90), (X + 0.016, y + 0.10, 1.04), (X + 0.016, y - 0.10, 1.04), (X + 0.016, y - 0.23, 0.90)], c)
        for q in (-1, 1): t.tube([(X - 0.014, y + q * 0.16, 0.05), (X + 0.014, y + q * 0.16, 0.05)], 0.05, COL_IRON, 12); t.box((X, y + q * 0.16, 0.112), (0.045, 0.05, 0.05), COL_IRON)
        t.box((X + s * 0.03, y, 0.94), (0.03, 0.16, 0.03), COL_BRASS)
    for z in (0.20, 0.62): t.six(x - 0.43, x + 0.43, y - 0.20, y + 0.20, z, z + 0.025, c); t.six(x - 0.43, x + 0.43, y - 0.012, y + 0.012, z, z + 0.20, c)
    for z in (0.225, 0.645):
        for q in (-1, 1): book_row(t, (lambda uu, d, zz: (uu, y - d, zz)) if q < 0 else (lambda uu, d, zz: (uu, y + d, zz)), x - 0.41, x + 0.41, z, 0.19, 300 + int(z * 10) + q, 0.33, 0.72 if (q > 0) == (z > 0.4) else 0.95, 0.165, "round")
    t.done()
    # the box of unsorted paperbacks by the counter: walls, a bottom, four flaps
    # out of the door's swing (2026-09-24, the user: doorways obstructed)
    bx0, bx1, by0, by1, H = 0.16, 0.58, 1.08, 1.42, 0.30; b = Pile("SortBox"); cc = COL_CARD
    b.six(bx0, bx1, by0, by1, 0.0, 0.012, cc)
    for q in ((bx0, bx1, by0, by0 + 0.012), (bx0, bx1, by1 - 0.012, by1), (bx0, bx0 + 0.012, by0, by1), (bx1 - 0.012, bx1, by0, by1)): b.six(*q, 0.0, H, cc)
    b.box(((bx0 + bx1) / 2, by0 - 0.055, H - 0.045), (0.40, 0.012, 0.15), shade(cc, 1.1), roll=-0.75); b.box(((bx0 + bx1) / 2, by1 + 0.055, H - 0.045), (0.40, 0.012, 0.15), shade(cc, 1.1), roll=0.75); b.box((bx0 - 0.05, (by0 + by1) / 2, H - 0.05), (0.012, 0.32, 0.15), shade(cc, 1.05), pitch=0.7)
    for r in range(2): book_row(b, lambda uu, d, zz, X=bx0 + 0.02 + 0.19 * r: (X + 0.175 - d, uu, zz), by0 + 0.02, by1 - 0.02, 0.045 + 0.03 * r, 0.165, 320 + r, 0.30, 1.0, 0.14, "round")
    lying(b, 0.36, 1.24, 0.268, 0.18, 0.115, 0.024, SPINES[14], 1.2); lying(b, 0.46, 1.28, 0.268, 0.18, 0.115, 0.022, SPINES[1], 0.5)
    b.done()
    # books that never got further than the floor
    f = Pile("Floor_Piles")
    for i, (x, y, n) in enumerate(((1.86, 7.16, 9), (-1.52, 1.10, 0), (-0.70, 10.52, 7), (-0.40, 10.56, 4))):
        if n: pile_of(f, x, y, 0.0, n, 340 + i, 0.25, 0.18, 0.18, 1.5 if x > 1 else 0.1)
    f.done()


def build_pendants():
    """ONE long wooden beam under the tin, and everything that hangs from
    it: four green lamps (the tscn's Omnis sit on them) and three fans."""
    zb = 3.34
    make_box("Beam", (AISLE, (0.08 + NY) / 2.0, (zb + CEIL) / 2.0), (0.24, NY - 0.08, CEIL - zb), COL_BEAM)
    b = Pile("Beam_Grain")
    for i, y in enumerate((0.16, 3.0, 5.7, 8.6, NY - 0.08)): b.six(AISLE - 0.135, AISLE + 0.135, y - 0.035, y + 0.035, zb - 0.012, CEIL - 0.03, COL_IRON)     # iron straps
    for y0, y1, x in ((0.6, 2.7, 0.05), (3.4, 5.3, -0.06), (6.1, 8.2, 0.03), (8.9, 10.8, -0.04)): b.six(AISLE + x - 0.006, AISLE + x + 0.006, y0, y1, zb - 0.003, zb + 0.002, shade(COL_BEAM, 0.6))
    for k in (-1, 1): b.six(AISLE + k * 0.115, AISLE + k * 0.175, 0.08, NY, 3.485, CEIL, shade(COL_BEAM, 1.15), cut=0.012); b.six(AISLE + k * 0.115, AISLE + k * 0.215, 0.08, NY, 3.545, CEIL, shade(COL_BEAM, 1.3), cut=0.010)     # a ledger down each side: the pressed tin met the beam in a ragged line
    b.done()
    for pi, py in (("S", 2.2), ("M", 4.6), ("N", 7.0), ("B", 9.4)):      # named as the tscn names their lights
        c = Pile(f"Pendant_{pi}_Cord"); c.tube([(AISLE, py, zb + 0.01), (AISLE, py, 2.70)], 0.014, COL_FRAME, 6); c.lathe((AISLE, py, zb - 0.05), [(0.0, 0.0), (0.03, 0.005), (0.055, 0.05), (0.0, 0.05)], COL_BRASS, 12); c.lathe((AISLE, py, 2.665), [(0.0, 0.0), (0.045, 0.0), (0.04, 0.045), (0.02, 0.07), (0.0, 0.07)], COL_BRASS, 12); c.tube([(AISLE, py, 2.60), (AISLE, py, 2.68)], 0.024, COL_BRASS, 8); c.done()
        make_lathe(f"Pendant_{pi}_Shade", (AISLE, py, 2.51), [(0.215, 0.0), (0.225, 0.0), (0.20, 0.055), (0.12, 0.125), (0.05, 0.165), (0.04, 0.165), (0.045, 0.150), (0.11, 0.112), (0.19, 0.045)], COL_SHADE, segments=20, loop=True)
        make_blob(f"Pendant_{pi}_Bulb", (AISLE, py, 2.555), 0.055, COL_LAMP, noise=0.0, squash=1.15, rings=7, segments=12)
    for fi, fy in enumerate((3.4, 5.8, 8.2)):
        f = Pile(f"Fan_{fi}"); z = 2.99
        f.lathe((AISLE, fy, zb - 0.06), [(0.0, 0.0), (0.04, 0.0), (0.07, 0.06), (0.0, 0.06)], COL_BRASS, 12); f.tube([(AISLE, fy, zb), (AISLE, fy, z + 0.14)], 0.016, COL_BRASS, 8)
        f.lathe((AISLE, fy, z - 0.07), [(0.0, 0.0), (0.05, 0.005), (0.075, 0.04), (0.125, 0.06), (0.135, 0.10), (0.135, 0.15), (0.10, 0.19), (0.05, 0.215), (0.0, 0.215)], (0.40, 0.31, 0.17, 1.0), 16)
        for k in range(5):
            a = k * math.tau / 5.0 + fi * 0.5
            f.box((AISLE + math.cos(a) * 0.20, fy + math.sin(a) * 0.20, z), (0.20, 0.045, 0.018), COL_BRASS, yaw=a)
            c, s = math.cos(a), math.sin(a); Q = lambda u, v, w: (AISLE + u * c - v * s, fy + u * s + v * c, z + 0.008 + w + v * 0.16)
            ring = ((0.24, -0.055), (0.60, -0.075), (0.655, -0.05), (0.655, 0.05), (0.60, 0.075), (0.24, 0.055)); f.prism([Q(u, v, 0.0) for u, v in ring], [Q(u, v, 0.02) for u, v in ring], COL_CASE_LT)
        f.done()


def build_side_room():
    """"The shop is deeper than it looks from the street — another whole
    room opens off to the side." Through the wide opening in the E wall:
    cases round three walls, a low case in the middle, an armchair by the
    window on the loading strip."""
    wc, fc = shade(COL_WALL, 0.97), shade(COL_FLOOR, 0.95)
    bx("Side_Floor", 2.30, SX1 + 0.2, SY0 - 0.2, SY1 + 0.2, -0.12, 0.0, fc)
    s = Pile("Side_Floor_Seams"); rnd = random.Random(3); n = int((SY1 - SY0) / 0.16)
    for i in range(1, n):
        y = SY0 + i * 0.16; s.six(2.30, SX1, y - 0.006, y + 0.006, -0.002, 0.003, COL_SEAM)
        for j in range(2): x = 2.5 + (i * 0.83 + j * 2.6) % 5.0; s.six(x, x + 0.012, y - 0.154, y, -0.002, 0.003, COL_SEAM)
    s.done()
    win = (4.90, 1.02, 2.62, 1.70)
    wall("Side_Wall_S", "S", 2.40, SX1, SY0, SY1, SH, wc, base=COL_BASE); wall("Side_Wall_E", "E", SX0, SX1, SY0, SY1, SH, wc, base=COL_BASE); wall("Side_Wall_N", "N", 2.50, SX1, SY0, SY1, SH, wc, holes=[win], base=COL_BASE)
    bx("Side_Ceiling", SX0, SX1 + 0.2, SY0 - 0.2, SY1 + 0.2, SH, SH + 0.12, shade(COL_CEIL, 0.95))
    for i, x in enumerate((3.55, 4.90, 6.25)): bx(f"Side_Joist_{i}", x - 0.08, x + 0.08, SY0, SY1, SH - 0.17, SH, COL_BEAM)
    # the opening's walnut casing, on both faces of the wall and round its edge
    o = Pile("Opening_Casing"); a, b, h = OPEN
    for x0, x1 in ((1.955, 2.0), (2.2, 2.245)):
        for y in (a - 0.13, b + 0.0): o.six(x0, x1, y, y + 0.13, 0.0, h, COL_CASE_LT, cut=0.012)
        q = -1 if x0 < 2.1 else 1; lo, hi = (x0 - 0.02, x1) if q < 0 else (x0, x1 + 0.02)
        o.six(x0, x1, a - 0.13, b + 0.13, h, h + 0.17, COL_CASE_LT); o.six(lo - (0.02 if q < 0 else 0), hi + (0.02 if q > 0 else 0), a - 0.17, b + 0.17, h + 0.17, h + 0.215, COL_CASE_LT)
        for y in (a - 0.14, b - 0.01): o.six(lo, hi, y, y + 0.15, 0.0, 0.20, COL_CASE)
    for y0, y1 in ((a, a + 0.03), (b - 0.03, b)): o.six(1.998, 2.202, y0, y1, 0.0, h - 0.03, COL_CASE)
    o.six(1.998, 2.202, a, b, h - 0.03, h - 0.001, COL_CASE); o.six(1.99, 2.21, a, b, 0.0, 0.012, COL_CASE)
    o.done()
    # cases on three walls and the back of the shop's own
    def cases(nm, side, at, spans, zt, seed, shelves=6, depth=0.32):
        P = _in_wall(side, at); c = Pile(f"{nm}_Case"); bk = Pile(f"{nm}_Books"); step = (zt - 0.16) / shelves
        for i, (u0, u1) in enumerate(spans):
            c.on(P, u0 + 0.044, u1 - 0.044, 0.001, 0.03, 0.0, zt - 0.001, shade(COL_CASE, 0.9)); c.on(P, u0 + 0.044, u1 - 0.044, 0.001, depth - 0.03, 0.0, 0.10, shade(COL_CASE, 0.8))
            for u in (u0, u1 - 0.045): c.on(P, u, u + 0.045, 0.0, depth, 0.0, zt, COL_CASE_LT)
            c.on(P, u0 - 0.02, u1 + 0.02, 0.0, depth + 0.04, zt, zt + 0.06, COL_CASE_LT); c.on(P, u0 - 0.006, u1 + 0.006, depth - 0.02, depth + 0.015, zt - 0.09, zt - 0.001, COL_CASE_LT)
            for k in range(shelves):
                z = 0.10 + k * step; c.on(P, u0 + 0.03, u1 - 0.03, 0.02, depth - 0.008, z, z + 0.032, COL_CASE_LT)
                book_row(bk, P, u0 + 0.055, u1 - 0.055, z + 0.033, depth - 0.035, seed + i * 17 + k, step - 0.075 if k < shelves - 1 else step - 0.14, 1.0 if (i + k) % 4 else 0.8, 0.205, "far")
        c.done(); bk.done()
    cases("Side_S", "S", SY0, ((2.35, 4.02), (4.06, 5.74), (5.78, 7.24)), 2.70, 400)
    cases("Side_E", "E", SX1, ((5.58, 7.24), (7.28, 8.94), (8.98, 10.70)), 2.70, 500)
    cases("Side_N", "N", SY1, ((2.45, 3.86), (5.94, 7.24)), 2.70, 600)
    cases("Side_W", "W", SX0, ((5.60, 7.14),), 2.10, 700, 5, 0.28)
    # the low case in the middle, two-sided, with piles on its top
    for q, side, at in ((0, "S", 7.42), (1, "N", 7.42)): cases(f"Side_Low_{'SN'[q]}", side, at, ((3.62, 5.62),), 0.98, 720 + q * 9, 2, 0.26)
    t = Pile("Side_Low_Things"); [pile_of(t, x, 7.42 + dy, 1.041, n, 740 + i, 0.25, 0.18, 0.2, 0.3) for i, (x, dy, n) in enumerate(((3.85, 0.04, 4), (4.35, -0.05, 6), (5.30, 0.02, 3)))]; open_book(t, 4.83, 7.42, 1.041, 0.2); t.done()
    # the window on the back: sash, casing, a deep sill with a cushion on a chest under it
    from _props.stage_kit import window
    window("Side_Window", "N", SY1, *win, shade(COL_CASE_LT, 1.1), cols=3, rows=2, casing=0.11, sill=0.12)
    bx("Side_Window_Seat", 4.02, 5.78, SY1 - 0.46, SY1, 0.0, 0.46, COL_CASE_LT)
    p = Pile("Side_Seat_Panels"); [p.six(x, x + 0.52, SY1 - 0.478, SY1 - 0.46, 0.08, 0.39, shade(COL_CASE_LT, 1.15)) for x in (4.06, 4.64, 5.22)]; p.six(4.0, 5.80, SY1 - 0.49, SY1, 0.44, 0.475, COL_CASE_LT); p.done()
    make_soft_box("Side_Seat_Cushion", (4.90, SY1 - 0.24, 0.525), (1.66, 0.42, 0.10), (0.30, 0.36, 0.26, 1.0), round=0.25, puff=0.1); make_soft_box("Side_Seat_Pillow", (4.28, SY1 - 0.17, 0.72), (0.38, 0.16, 0.34), (0.46, 0.22, 0.16, 1.0), yaw=0.25, round=0.45, puff=0.1)
    armchair("Side_Chair", 6.35, 9.45, -1.05, (0.40, 0.24, 0.16, 1.0), COL_CASE_LT, w=0.78); join_prefix("Side_Chair")
    floor_lamp("Side_Lamp", 7.02, 9.86, 1.70, (0.80, 0.72, 0.52, 1.0), COL_BRASS); join_prefix("Side_Lamp"); t = Pile("Side_Lamp_Spider"); t.tube([(7.02, 9.86, 1.50), (7.02, 9.86, 1.675)], 0.012, COL_BRASS); [t.box((7.02, 9.86, 1.672), (0.262, 0.016, 0.014), COL_BRASS, yaw=a) for a in (0.3, 1.87)]; t.done()
    t = Pile("Side_Table"); t.lathe((6.02, 8.62, 0.0), [(0.0, 0.0), (0.20, 0.0), (0.18, 0.03), (0.04, 0.07), (0.028, 0.20), (0.045, 0.34), (0.026, 0.48), (0.05, 0.53), (0.27, 0.54), (0.28, 0.57), (0.0, 0.57)], COL_CASE_LT, 18); pile_of(t, 5.98, 8.66, 0.57, 4, 760, 0.22, 0.16, 0.3); t.done()
    make_box("Side_Rug", (5.0, 9.45, 0.008), (2.5, 1.8, 0.012), (0.26, 0.30, 0.24, 1.0)); make_box("Side_Rug_Field", (5.0, 9.45, 0.013), (2.1, 1.4, 0.012), (0.44, 0.40, 0.28, 1.0))
    f = Pile("Side_Floor_Piles")
    for i, (x, y, n) in enumerate(((3.05, 10.55, 0), (3.35, 6.05, 8), (3.66, 6.02, 5), (7.05, 5.80, 0), (6.95, 8.35, 10), (6.92, 8.05, 6))):
        if n: pile_of(f, x, y, 0.0, n, 770 + i, 0.26, 0.19, 0.2, 0.2 * i)
    for x, y, a, b_, h in ((3.02, 10.30, 0.46, 0.36, 0.30), (3.04, 9.86, 0.40, 0.34, 0.26)): f.box((x, y, h / 2.0), (a, b_, h), shade(COL_CARD, 1.0 + 0.1 * (y - 10)), yaw=0.1); f.box((x, y, h + 0.004), (a + 0.004, 0.06, 0.010), (0.66, 0.56, 0.38, 1.0), yaw=0.1)
    f.done()
    for i, (x, y) in enumerate(((4.22, 6.55), (5.58, 8.55))):
        c = Pile(f"Side_Pendant_{i}"); c.tube([(x, y, SH), (x, y, 2.60)], 0.014, COL_FRAME, 6); c.lathe((x, y, SH - 0.04), [(0.0, 0.0), (0.05, 0.0), (0.055, 0.04), (0.0, 0.04)], COL_BRASS, 12); c.lathe((x, y, 2.565), [(0.0, 0.0), (0.045, 0.0), (0.02, 0.07), (0.0, 0.07)], COL_BRASS, 12); c.tube([(x, y, 2.50), (x, y, 2.58)], 0.024, COL_BRASS, 8); c.done()
        make_lathe(f"Side_Pendant_{i}_Shade", (x, y, 2.41), [(0.215, 0.0), (0.225, 0.0), (0.20, 0.055), (0.12, 0.125), (0.05, 0.165), (0.04, 0.165), (0.045, 0.150), (0.11, 0.112), (0.19, 0.045)], COL_SHADE, segments=20, loop=True); make_blob(f"Side_Pendant_{i}_Bulb", (x, y, 2.455), 0.055, COL_LAMP, noise=0.0, squash=1.15, rings=7, segments=12)


def build_hero_props_2026_09():
    """HERO PROPS FOR THE BLIND CUES (shot_marker_audit, 2026-09-01).

    THE ENVELOPE ("An envelope falls out. Plain. Sealed. Nothing
    written on the outside.") on the boards under the Borges, where
    tools/meshy_roster.json lays its picture; THE CROW ("Overhead, a crow flies. ...
    simply a crow") perched on a ledge over the storefront, outside."""
    from _props.creatures import make_crow
    # (pass 469) "Plain. Sealed. Nothing written on the outside": face down,
    # so the sealed flap's V and the side seams show; 8 mm thick, which is
    # what a sealed letter's worth of envelope reads as from standing height
    # (the 3 mm card drew as two pale squares)
    EN, SEAM = (0.92, 0.90, 0.84, 1.0), (0.74, 0.72, 0.66, 1.0)
    ex_, ey_ = ENVELOPE
    make_box("Plain_Envelope", (ex_, ey_, 0.004), (0.22, 0.11, 0.008), EN)
    for k, sg in enumerate((-1, 1)):
        make_rot_box(f"Plain_Envelope_Flap_{k}", (ex_ + sg * 0.054, ey_ + 0.016, 0.0085), (0.122, 0.006, 0.002), SEAM, yaw=-sg * 0.46)
        make_rot_box(f"Plain_Envelope_Seam_{k}", (ex_ + sg * 0.062, ey_ - 0.030, 0.0085), (0.096, 0.004, 0.002), SEAM, yaw=sg * 0.62)
    make_box("Storefront_Ledge", (0.0, -0.14, 2.60), (1.20, 0.15, 0.08), (0.34, 0.30, 0.26, 1.0))
    make_crow("Bindery_Crow", 0.0, -0.14, 2.64, facing=-1.0)


ENVELOPE = (-1.28, 9.62)        # where tools/meshy_roster.json lays its picture; tscn: shot_insert_envelope stands 0.60 m south of it


# ════════════════════════════════════════════════════════════════
# outside
# ════════════════════════════════════════════════════════════════

BRICK, BRICK_DK = (0.52, 0.36, 0.28, 1.0), (0.40, 0.28, 0.22, 1.0)
CONCRETE, ASPHALT, STRIPE = (0.62, 0.60, 0.56, 1.0), (0.26, 0.26, 0.26, 1.0), (0.80, 0.80, 0.74, 1.0)
GLASS_FAR = (0.20, 0.25, 0.28, 1.0)
OAK, OAK_BARK = (0.25, 0.34, 0.18, 1.0), (0.32, 0.27, 0.21, 1.0)
GRASS = (0.46, 0.48, 0.28, 1.0)


def _unit(nm, x0, x1, depth, wall_c, awn, kind):
    """a neighbouring shop: a real front with three metres of room behind its glass, then a block"""
    cx = (x0 + x1) / 2.0; t = Pile(f"Row_{nm}_Front"); trim = shade(wall_c, 0.62); y1 = 3.2
    bx(f"Row_{nm}_Block", x0, x1, y1, depth, 0.0, 4.40, wall_c)
    wx0, wx1, dx0, dx1 = cx - 2.55, cx + 1.25, cx + 1.55, cx + 2.55
    bx(f"Row_{nm}_Roof", x0, x1, 0.0, y1, 2.95, 4.40, wall_c)
    for a, b, z0, z1 in ((x0, wx0, 0, 2.95), (wx1, dx0, 0, 2.95), (dx1, x1, 0, 2.95), (wx0, wx1, 0, 0.45), (wx0, wx1, 2.45, 2.95), (dx0, dx1, 2.30, 2.95)): t.six(a, b, 0.0, 0.18, z0, z1, wall_c)
    for a, b in ((x0, x0 + 0.12), (x1 - 0.12, x1)): t.six(a, b, 0.18, y1, 0.0, 2.95, shade(wall_c, 0.9))
    t.six(x0, x1, 0.0, y1, -0.10, 0.004, (0.50, 0.47, 0.42, 1.0)); t.six(x0 + 0.12, x1 - 0.12, y1 - 0.03, y1, 0.0, 2.95, (0.62, 0.60, 0.54, 1.0))
    for a, b, z0, z1 in ((wx0, wx1, 0.42, 0.50), (wx0, wx1, 2.40, 2.47), (wx0, wx0 + 0.06, 0.45, 2.45), (wx1 - 0.06, wx1, 0.45, 2.45), ((wx0 + wx1) / 2 - 0.03, (wx0 + wx1) / 2 + 0.03, 0.45, 2.45), (dx0, dx0 + 0.08, 0, 2.30), (dx1 - 0.08, dx1, 0, 2.30), (dx0, dx1, 2.18, 2.30), (dx0, dx1, 0.0, 0.25), (dx0, dx1, 0.98, 1.06)): t.six(a, b, 0.03, 0.13, z0, z1, COL_FRAME)
    t.six(wx0 - 0.05, wx1 + 0.05, -0.06, 0.02, 0.40, 0.47, BRICK_DK)
    t.six(cx - 2.35, cx + 2.35, -0.07, 0.0, 3.26, 3.84, trim); t.six(cx - 2.27, cx + 2.27, -0.09, -0.06, 3.33, 3.77, shade(trim, 1.35)); t.six(x0, x1, -0.10, 0.10, 4.40, 4.50, shade(wall_c, 0.7))
    aw0, aw1 = cx - 2.75, cx + 2.75                                                     # a sloping awning with a valance
    t.prism([(aw0, 0.0, 3.16), (aw0, -1.15, 2.72), (aw0, -1.15, 2.68), (aw0, 0.0, 3.10)], [(aw1, 0.0, 3.16), (aw1, -1.15, 2.72), (aw1, -1.15, 2.68), (aw1, 0.0, 3.10)], awn)
    for i in range(11): u = aw0 + i * 0.5; t.six(u + 0.01, u + 0.49, -1.17, -1.14, 2.50 + 0.03 * (i % 2), 2.72, awn if i % 2 else shade(awn, 1.45))
    for u in (aw0, aw1 - 0.03): t.prism([(u, 0.0, 3.10), (u, -1.15, 2.68), (u, 0.0, 2.60)], [(u + 0.03, 0.0, 3.10), (u + 0.03, -1.15, 2.68), (u + 0.03, 0.0, 2.60)], shade(awn, 0.8))
    if kind == "wash":                                                                  # washers along the back, dryers over them, a folding table
        for i in range(8):
            u = x0 + 0.45 + i * 0.66
            for z, h, c in ((0.0, 0.95, (0.80, 0.80, 0.76, 1.0)), (1.05, 0.95, (0.74, 0.75, 0.72, 1.0))):
                t.six(u, u + 0.62, y1 - 0.75, y1 - 0.03, z, z + h, c); X, Z = u + 0.31, z + 0.42
                for r, y, cc in ((0.22, 0.035, (0.60, 0.61, 0.60, 1.0)), (0.165, 0.055, (0.16, 0.19, 0.22, 1.0))): t.prism([(X + math.cos(k * math.tau / 12) * r, y1 - 0.75, Z + math.sin(k * math.tau / 12) * r) for k in range(12)], [(X + math.cos(k * math.tau / 12) * r, y1 - 0.75 - y, Z + math.sin(k * math.tau / 12) * r) for k in range(12)], cc)
                t.six(u + 0.06, u + 0.56, y1 - 0.772, y1 - 0.75, z + 0.74, z + 0.88, (0.34, 0.40, 0.44, 1.0))
        t.six(x0 + 0.13, x0 + 0.85, 1.7, 2.35, 0.0, 1.85, (0.30, 0.38, 0.42, 1.0)); t.six(x0 + 0.85, x0 + 0.87, 1.76, 2.12, 0.55, 1.70, (0.62, 0.64, 0.58, 1.0))      # a soap machine and a bench on the side wall
        t.six(x0 + 0.13, x0 + 0.55, 0.35, 1.55, 0.40, 0.46, (0.60, 0.44, 0.26, 1.0)); [t.six(x0 + 0.15, x0 + 0.53, y, y + 0.05, 0.0, 0.40, (0.5, 0.5, 0.5, 1.0)) for y in (0.42, 1.42)]
        t.six(cx - 1.8, cx + 0.4, 1.0, 1.65, 0.80, 0.85, (0.78, 0.76, 0.70, 1.0)); [t.six(u, u + 0.05, y, y + 0.05, 0.0, 0.80, (0.5, 0.5, 0.5, 1.0)) for u in (cx - 1.7, cx + 0.25) for y in (1.05, 1.55)]
    else:                                                                               # shelves of goods and a counter
        rnd = random.Random(sum(map(ord, nm)))
        for i in range(4):
            t.six(x0 + 0.25, x1 - 0.25, y1 - 0.45, y1 - 0.03, 0.35 + i * 0.55, 0.38 + i * 0.55, (0.44, 0.36, 0.26, 1.0)); u = x0 + 0.3
            while u < x1 - 0.7: w = rnd.uniform(0.18, 0.42); t.six(u, u + w, y1 - 0.40, y1 - 0.08, 0.38 + i * 0.55, 0.38 + i * 0.55 + rnd.uniform(0.18, 0.42), shade(SPINES[rnd.randrange(16)], 1.35)); u += w + rnd.uniform(0.03, 0.16)
        for i in range(4):
            t.six(x0 + 0.12, x0 + 0.46, 0.5, 2.5, 0.35 + i * 0.55, 0.38 + i * 0.55, (0.44, 0.36, 0.26, 1.0))
            for j in range(5): t.six(x0 + 0.14, x0 + 0.42, 0.56 + j * 0.39, 0.56 + j * 0.39 + rnd.uniform(0.18, 0.34), 0.38 + i * 0.55, 0.38 + i * 0.55 + rnd.uniform(0.18, 0.42), shade(SPINES[rnd.randrange(16)], 1.35))
        t.six(cx - 1.9, cx + 0.2, 1.1, 1.65, 0.0, 0.95, (0.46, 0.36, 0.26, 1.0)); t.six(cx - 1.95, cx + 0.25, 1.05, 1.70, 0.95, 1.0, (0.70, 0.66, 0.58, 1.0))
    t.done()
    bx(f"Row_{nm}_Pane", wx0 + 0.06, wx1 - 0.06, 0.07, 0.09, 0.50, 2.40, (0.50, 0.58, 0.62, 0.30)); bx(f"Row_{nm}_Door", dx0 + 0.08, dx1 - 0.08, 0.07, 0.09, 0.25, 2.18, (0.50, 0.58, 0.62, 0.30))


def _live_oak(nm, x, y, h, r, z, seed, near=True):
    """a live oak: a short thick trunk, low limbs reaching wide, a flat-bottomed crown"""
    t = Pile(nm); rnd = random.Random(seed); t.lathe((x, y, z - 0.1), [(0.0, 0.0), (0.42, 0.0), (0.30, 0.35), (0.25, h * 0.22), (0.28, h * 0.32), (0.0, h * 0.32)], OAK_BARK, 9)
    for i in range(6):
        t.tag = ""; a = i * math.tau / 6 + rnd.uniform(-0.25, 0.25); q = r * rnd.uniform(0.50, 0.70); t.tube([(x, y, z + h * 0.24), (x + math.cos(a) * q * 0.45, y + math.sin(a) * q * 0.45, z + h * 0.42), (x + math.cos(a) * q, y + math.sin(a) * q, z + h * 0.60)], 0.09, OAK_BARK, 6); t.tag = "_Crown"
        t.blob((x + math.cos(a) * q, y + math.sin(a) * q, z + h * rnd.uniform(0.60, 0.70)), r * rnd.uniform(0.40, 0.50), shade(OAK, rnd.uniform(0.86, 1.10)), seed * 9 + i, 0.16, 0.62, *((6, 11) if near else (5, 8)))
    for i in range(4): a = i * 1.6 + 0.5; t.blob((x + math.cos(a) * r * 0.25, y + math.sin(a) * r * 0.25, z + h * 0.80), r * 0.44, shade(OAK, 1.06 + 0.05 * i), seed * 9 + 20 + i, 0.16, 0.60, *((6, 11) if near else (5, 8)))
    t.done()


def _far_shop(t, x, y, w, d, h, col, awn, seed, s=-1):
    """a shop across the street, its front toward +y (s = 1) or -y"""
    rnd = random.Random(seed); f = y + s * d / 2.0; F = lambda a, b: (min(f + s * a, f + s * b), max(f + s * a, f + s * b))
    t.six(x - w / 2, x + w / 2, y - d / 2, y + d / 2, -0.15, h, col); t.six(x - w / 2 - 0.08, x + w / 2 + 0.08, *F(-0.25, 0.14), h, h + 0.22, shade(col, 0.72)); t.six(x - w / 2, x + w / 2, *F(0.0, 0.06), h - 1.05, h - 0.95, shade(col, 0.75))
    t.six(x - w * 0.36, x + w * 0.36, *F(0.0, 0.12), h - 0.82, h - 0.22, shade(col, 0.55)); n = max(2, int(w / 3.0)); q = w / n; dr = rnd.randrange(n)
    for i in range(n):
        a = x - w / 2 + i * q
        if i == dr: t.six(a + 0.2, a + q * 0.48, *F(0.0, 0.10), 0.4, 2.3, COL_FRAME); t.six(a + 0.28, a + q * 0.48 - 0.08, *F(0.10, 0.13), 0.48, 2.2, GLASS_FAR); t.six(a + q * 0.55, a + q - 0.98 + 0.8, *F(0.0, 0.10), -0.10, 2.25, COL_FRAME); t.six(a + q * 0.55 + 0.1, a + q - 0.98 + 0.7, *F(0.10, 0.13), 0.2, 2.1, GLASS_FAR)
        else: t.six(a + 0.2, a + q - 0.2, *F(0.0, 0.10), 0.4, 2.3, COL_FRAME); t.six(a + 0.28, a + q / 2 - 0.04, *F(0.10, 0.13), 0.48, 2.2, GLASS_FAR); t.six(a + q / 2 + 0.04, a + q - 0.28, *F(0.10, 0.13), 0.48, 2.2, GLASS_FAR)
    if awn:
        lo, hi = f, f + s * 1.3; t.prism([(x - w * 0.46, lo, 2.85), (x - w * 0.46, hi, 2.45), (x - w * 0.46, hi, 2.28), (x - w * 0.46, lo, 2.70)], [(x + w * 0.46, lo, 2.85), (x + w * 0.46, hi, 2.45), (x + w * 0.46, hi, 2.28), (x + w * 0.46, lo, 2.70)], awn)
    for i in range(2): t.six(x - w * 0.25 + i * w * 0.4, x - w * 0.25 + i * w * 0.4 + 1.5, y - 0.8, y + 0.6, h, h + 0.9 + 0.3 * i, (0.56, 0.56, 0.53, 1.0))


def _house(t, x, y, w, d, h, col, roof, z=-0.2, along="X"):
    t.six(x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + h, col); e = 0.5; a, b, c0, c1, r = x - w / 2 - e, x + w / 2 + e, y - d / 2 - e, y + d / 2 + e, z + h
    if along == "X": t.prism([(a, c0, r), (a, c1, r), (a, y, r + d * 0.30)], [(b, c0, r), (b, c1, r), (b, y, r + d * 0.30)], roof)
    else: t.prism([(a, c0, r), (b, c0, r), (x, c0, r + w * 0.30)], [(a, c1, r), (b, c1, r), (x, c1, r + w * 0.30)], roof)
    for i in range(3):
        u = x - w / 2 + w * (0.2 + 0.3 * i)
        for s in (-1, 1): t.six(u - 0.5, u + 0.5, y + s * d / 2 - 0.05, y + s * d / 2 + 0.05, z + 0.9, z + 2.1, GLASS_FAR)


def _treeline(nm, pts, h, r, col, seed, n):
    """a belt of trees along a line of points: crowns shoulder to shoulder on a solid hedge of shade"""
    t = Pile(nm); rnd = random.Random(seed); t.tag = "_Crown"
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0); m = max(2, int(n * L / 100.0)); ux, uy = (x1 - x0) / L, (y1 - y0) / L; a = math.atan2(uy, ux)
        t.box(((x0 + x1) / 2, (y0 + y1) / 2, h * 0.26), (L + r, r * 0.7, h * 0.56), shade(col, 0.74), yaw=a)
        for i in range(m + 1):
            q = i / m; hh = h * rnd.uniform(0.72, 1.12); t.blob((x0 + (x1 - x0) * q + rnd.uniform(-1, 1) * r * 0.3, y0 + (y1 - y0) * q + rnd.uniform(-1, 1) * r * 0.3, hh * 0.52), r * rnd.uniform(0.85, 1.15), shade(col, rnd.uniform(0.88, 1.12)), seed * 50 + i, 0.16, min(1.0, hh * 0.52 / r), 5, 8)
    t.done()


def build_street_2026_12():
    """(pass 616; built out 2026-12-24) THE STREET OUTSIDE.
    Vol 6 ch2: "The Bindery occupies a narrow storefront on Live Oak Street,
    four blocks off the interstate exit"; "Crossing the lot to her bike ... she
    glances back at the shop window"; "Maya can see through the glass, at the
    counter"; "She mounts her bike". Ch 14: "The Coin Wash next door is dark.
    The Bindery is dark. All the little storefronts are dark." Coordinates as
    the shop: y < 0 is outside, the floor at z 0 is the sidewalk's level; the
    lot is 15 cm down."""
    # the facade over the storefront, and its sign band (lettering is the picture's job)
    make_box("Facade_Parapet", (0.0, -0.03, CEIL + 0.62), (ROOM_W + 0.44, 0.24, 1.24), BRICK)
    f = Pile("Facade_Trim")
    for s in (-1, 1): f.six(s * 2.165, s * 2.33, -0.15, 0.20, 0.0, CEIL + 0.02, BRICK); f.six(s * 2.15, s * 2.345, -0.17, 0.20, 0.0, 0.45, BRICK_DK)
    f.six(-2.32, 2.32, -0.19, -0.13, CEIL + 0.02, CEIL + 0.10, BRICK_DK); f.six(-2.32, 2.32, -0.18, -0.13, CEIL + 0.80, CEIL + 0.88, BRICK_DK)
    for i in range(14): x = -2.20 + i * 0.338; f.six(x - 0.06, x + 0.06, -0.21, -0.13, CEIL + 0.95, CEIL + 1.18, BRICK_DK)
    f.done()
    make_box("Facade_Sign_Board", (0.0, -0.18, CEIL + 0.42), (2.60, 0.06, 0.50), (0.18, 0.26, 0.22, 1.0))
    make_box("Facade_Sign_Border", (0.0, -0.215, CEIL + 0.42), (2.66, 0.02, 0.56), COL_SIGN)
    make_box("Facade_Sign_Field", (0.0, -0.23, CEIL + 0.42), (2.50, 0.02, 0.40), (0.18, 0.26, 0.22, 1.0))
    make_box("Facade_Coping", (0.0, -0.03, CEIL + 1.27), (ROOM_W + 0.54, 0.40, 0.08), BRICK_DK)
    # the row: the coin laundry next door on the W, three more little shops
    _unit("W0", -8.24, -2.32, 9.0, (0.66, 0.58, 0.46, 1.0), (0.30, 0.42, 0.44, 1.0), "wash")
    _unit("W1", -14.2, -8.28, 9.0, (0.50, 0.46, 0.44, 1.0), (0.20, 0.32, 0.40, 1.0), "shop")
    _unit("E0", 2.32, 8.24, 4.98, (0.58, 0.42, 0.32, 1.0), (0.26, 0.36, 0.24, 1.0), "shop")
    _unit("E1", 8.28, 14.2, 9.0, (0.70, 0.66, 0.56, 1.0), (0.46, 0.36, 0.18, 1.0), "shop")
    # ── the walk, the curb, the lot ──
    make_box("Sidewalk", (0.0, -1.32, -0.075), (28.6, 2.64, 0.15), CONCRETE)
    j = Pile("Sidewalk_Joints")
    for k in range(1, 22): j.six(-14.3 + k * 1.3 - 0.01, -14.3 + k * 1.3 + 0.01, -2.62, -0.02, -0.004, 0.003, (0.46, 0.45, 0.42, 1.0))
    j.six(-14.3, 14.3, -1.33, -1.31, -0.004, 0.003, (0.46, 0.45, 0.42, 1.0)); j.done()
    make_box("Curb_Face", (0.0, -2.72, -0.075), (28.6, 0.16, 0.17), (0.66, 0.64, 0.58, 1.0))
    bx("Lot_Asphalt", -24.0, 24.0, -18.2, -2.6, -0.25, -0.15, ASPHALT)
    m = Pile("Lot_Marks"); rnd = random.Random(21)
    for k in range(10):
        sx = -12.6 + k * 2.8; m.six(sx - 0.055, sx + 0.055, -7.6, -2.95, -0.152, -0.145, STRIPE)
        if k < 9: m.six(sx + 0.55, sx + 2.25, -3.42, -3.24, -0.15, -0.04, CONCRETE, cut=0.04)
    for k in range(15):
        if k != 7: sx = -19.6 + k * 2.8; m.six(sx - 0.055, sx + 0.055, -18.0, -13.4, -0.152, -0.145, STRIPE)     # the middle two bays are the way in
    for k in range(9):                                                                 # tar on the cracks, oil where cars stand: uneven outlines
        x, y = rnd.uniform(-9, 9), rnd.uniform(-12.6, -4.0); r = rnd.uniform(0.18, 0.42); ring = [(x + math.cos(i * math.tau / 11) * r * rnd.uniform(0.6, 1.2), y + math.sin(i * math.tau / 11) * r * rnd.uniform(0.6, 1.2)) for i in range(11)]
        m.prism([(a, b, -0.152) for a, b in ring], [(a, b, -0.146) for a, b in ring], shade(ASPHALT, 0.72))
    for x0, y0, a, L in ((-6.0, -9.4, 0.25, 9.0), (3.5, -10.6, -0.12, 11.0), (0.5, -7.0, 1.1, 5.0)):
        u = 0.0; x, y = x0, y0
        while u < L: b = a + rnd.uniform(-0.75, 0.75); q = rnd.uniform(0.25, 0.55); m.box((x + math.cos(b) * q / 2, y + math.sin(b) * q / 2, -0.148), (q + 0.05, 0.045, 0.006), shade(ASPHALT, 0.74), yaw=b); x += math.cos(b) * q; y += math.sin(b) * q; u += q
    m.done()
    for nm, x, y, L, col, kw in (("Lot_Car_W", -8.4, -5.30, 4.4, (0.52, 0.18, 0.16, 1.0), {}), ("Lot_Car_E", 7.0, -5.40, 5.2, (0.70, 0.70, 0.68, 1.0), dict(pickup=True)),
                                 ("Lot_Car_2", -4.2, -15.6, 4.3, (0.34, 0.40, 0.44, 1.0), dict(hatch=True)), ("Lot_Car_3", 4.2, -15.7, 4.6, (0.72, 0.68, 0.56, 1.0), {}), ("Lot_Car_4", -9.8, -15.6, 4.6, (0.28, 0.34, 0.26, 1.0), dict(wagon=True))):
        make_car(nm, x, y, L, col, along="Y" if y > -10 else "-Y", z0=-0.15, **kw); join_prefix(nm)
    for k, px in enumerate((-9.0, 9.0)):
        p = Pile(f"Lot_Pole_{k}"); p.lathe((px, -12.9, -0.15), [(0.0, 0.0), (0.26, 0.0), (0.26, 0.75), (0.10, 0.78), (0.075, 7.0), (0.0, 7.0)], (0.44, 0.44, 0.44, 1.0), 10); p.tube([(px, -12.9, 6.70), (px, -12.2, 6.86)], 0.045, (0.40, 0.40, 0.42, 1.0)); p.box((px, -11.95, 6.86), (0.30, 0.70, 0.14), (0.30, 0.30, 0.32, 1.0)); p.box((px, -11.95, 6.78), (0.24, 0.50, 0.03), (0.92, 0.86, 0.70, 1.0)); p.done()
    # ── the verge and Live Oak Street ──
    # the way in from the street, opposite the shop's door: the curb, the walk and the verge are cut for it
    dx, fl, curb = 2.9, 0.9, (0.66, 0.64, 0.58, 1.0)                                    # half its width, the walk's flare down to it
    for k, s_ in (("W", -1), ("E", 1)):
        def cut(nm, a, y0, y1, z0, z1, col, far=95.0): bx(f"{nm}_{k}", min(s_ * a, s_ * far), max(s_ * a, s_ * far), y0, y1, z0, z1, col)
        cut("Lot_Curb", dx, -18.36, -18.2, -0.25, -0.02, CONCRETE, 24.0); cut("Verge", dx + 0.12, -20.9, -18.36, -0.30, -0.03, GRASS); cut("Verge_Walk", dx + fl, -22.5, -20.9, -0.30, -0.04, CONCRETE); cut("Street_Curb", dx + fl, -22.72, -22.5, -0.30, -0.06, curb)
        cut("Lot_Drive_Edge", dx, -20.9, -18.36, -0.30, -0.02, CONCRETE, dx + 0.14)
        r = Pile(f"Lot_CurbRamp_{k}"); r.prism([(s_ * dx, -22.72, -0.30), (s_ * dx, -20.9, -0.30), (s_ * dx, -20.9, -0.148), (s_ * dx, -22.72, -0.178)], [(s_ * (dx + fl), -22.72, -0.30), (s_ * (dx + fl), -20.9, -0.30), (s_ * (dx + fl), -20.9, -0.04), (s_ * (dx + fl), -22.72, -0.06)], shade(CONCRETE, 0.95)); r.done()
    d = Pile("Lot_Drive"); d.six(-dx, dx, -22.5, -18.19, -0.30, -0.148, shade(CONCRETE, 0.92)); d.prism([(-dx, -22.72, -0.30), (-dx, -22.5, -0.30), (-dx, -22.5, -0.148), (-dx, -22.72, -0.178)], [(dx, -22.72, -0.30), (dx, -22.5, -0.30), (dx, -22.5, -0.148), (dx, -22.72, -0.178)], shade(CONCRETE, 0.92))
    d.done(); d = Pile("Lot_Drive_Seams"); [d.six(-dx, dx, y - 0.02, y + 0.02, -0.15, -0.1455, shade(CONCRETE, 0.70)) for y in (-20.9, -19.55)]; d.six(-0.02, 0.02, -22.4, -18.25, -0.15, -0.1455, shade(CONCRETE, 0.70)); d.done()
    bx("Street_Asphalt", -95.0, 95.0, -31.9, -22.72, -0.32, -0.20, shade(ASPHALT, 0.92))
    s = Pile("Street_Center_Dash")
    for o in (-0.12, 0.12): s.six(-95, 95, -27.31 + o - 0.05, -27.31 + o + 0.05, -0.202, -0.194, (0.80, 0.66, 0.20, 1.0))
    s.done()
    bx("Street_Far_Curb", -95.0, 95.0, -32.12, -31.9, -0.30, -0.06, (0.66, 0.64, 0.58, 1.0)); bx("Street_Far_Walk", -95.0, 95.0, -34.6, -32.12, -0.30, -0.05, CONCRETE)
    for i, (x, y, h, r) in enumerate(((-7.4, -20.0, 7.2, 4.6), (8.8, -19.9, 6.6, 4.2), (-19.0, -20.1, 7.6, 5.0), (21.0, -20.0, 7.4, 4.8), (-33.0, -19.6, 7.0, 4.6), (35.0, -19.6, 7.4, 4.8), (0.8, -33.6, 6.2, 3.8), (-14.5, -33.5, 6.8, 4.2), (16.5, -33.6, 6.4, 4.0))): _live_oak(f"Live_Oak_{i}", x, y, h, r, -0.05, 60 + i, i < 2)
    for k, px in enumerate((-13.0, 14.0, -41.0, 42.0)):
        p = Pile(f"Street_Lamp_{k}"); p.lathe((px, -22.0, -0.05), [(0.0, 0.0), (0.17, 0.0), (0.15, 0.4), (0.10, 0.45), (0.065, 8.2), (0.0, 8.2)], (0.46, 0.47, 0.46, 1.0), 8); p.tube([(px, -22.0, 8.0), (px, -23.0, 8.55), (px, -24.2, 8.6)], 0.05, (0.46, 0.47, 0.46, 1.0)); p.box((px, -24.6, 8.58), (0.26, 0.85, 0.14), (0.40, 0.41, 0.41, 1.0)); p.done()
    for nm, x, y, L, col, al, kw in (("Street_Car_0", -16.0, -25.0, 4.5, (0.66, 0.64, 0.58, 1.0), "-X", {}), ("Street_Car_1", 19.0, -29.6, 5.2, (0.30, 0.34, 0.40, 1.0), "X", dict(pickup=True))): make_car(nm, x, y, L, col, along=al, z0=-0.20, **kw); join_prefix(nm)
    # ── across the street: a row of shops, two gaps, then houses and trees ──
    bx("Across_Apron", -95.0, 95.0, -40.0, -34.6, -0.30, -0.12, shade(ASPHALT, 1.15))
    rows = ((-46, 13, 4.4, (0.60, 0.54, 0.44, 1.0), (0.24, 0.34, 0.36, 1.0)), (-31, 10, 5.2, (0.50, 0.34, 0.27, 1.0), None), (-20.5, 9, 4.2, (0.70, 0.66, 0.56, 1.0), (0.44, 0.20, 0.17, 1.0)), (-9.5, 11, 4.9, (0.56, 0.44, 0.34, 1.0), (0.24, 0.32, 0.22, 1.0)),
            (5.5, 12, 4.3, (0.64, 0.60, 0.52, 1.0), None), (17.0, 9.5, 5.4, (0.46, 0.32, 0.26, 1.0), (0.56, 0.42, 0.20, 1.0)), (27.5, 10, 4.3, (0.62, 0.52, 0.40, 1.0), (0.22, 0.30, 0.38, 1.0)), (43, 14, 4.8, (0.54, 0.50, 0.46, 1.0), None))
    for i, (x, w, h, c, a) in enumerate(rows): t = Pile(f"Across_Shop_{i}"); _far_shop(t, x, -45.0, w, 10.0, h, c, a, 80 + i, 1); t.done()
    for k, (x, y, L, col, kw) in enumerate(((-6.0, -37.2, 4.5, (0.24, 0.26, 0.30, 1.0), {}), (10.5, -37.2, 4.5, (0.60, 0.22, 0.17, 1.0), dict(hatch=True)), (-24.0, -37.2, 4.6, (0.74, 0.73, 0.70, 1.0), dict(wagon=True)))): make_car(f"Across_Car_{k}", x, y, L, col, along="Y", z0=-0.12, **kw); join_prefix(f"Across_Car_{k}")
    h = Pile("Across_Houses"); rnd = random.Random(17)
    for i in range(12):
        x = -82 + i * 15.0 + rnd.uniform(-2, 2); _house(h, x, -66.0 + rnd.uniform(-3, 3), rnd.uniform(9, 13), 8.0, 3.0 if i % 3 else 5.4, ((0.66, 0.60, 0.50, 1.0), (0.56, 0.40, 0.32, 1.0), (0.70, 0.70, 0.66, 1.0))[i % 3], shade((0.36, 0.31, 0.27, 1.0), rnd.uniform(0.9, 1.15)), along="XY"[i % 4 == 1])
    h.done()
    # the ends of the lot: a side drive, then other people's buildings
    e = Pile("Side_Blocks")
    for s_, x in ((1, 36.0), (-1, -37.0)):
        e.six(x + s_ * 1.0 - 8.5, x + s_ * 1.0 + 8.5, -17.0, 14.0, -0.45, -0.14, shade(CONCRETE, 0.86))
        for i, (y, w, d, hh, c) in enumerate(((4.0, 14, 18, 5.2, (0.58, 0.50, 0.42, 1.0)), (-11.0, 12, 9, 4.2, (0.66, 0.62, 0.54, 1.0)))):
            _far_shop(e, x + s_ * 2.0 * i, y, w, d, hh, c, None, 95 + i, -1); f0 = x + s_ * 2.0 * i - s_ * w / 2
            for k in range(int(d / 3)): e.six(min(f0, f0 - s_ * 0.10), max(f0, f0 - s_ * 0.10), y - d / 2 + 0.6 + k * 3, y - d / 2 + 2.6 + k * 3, 0.5, 2.3, GLASS_FAR)
    e.done()
    # ── the horizon: trees, the interstate on its bank with two tall signs, paler trees behind it ──
    bx("Ground_Beyond", -170.0, 170.0, -175.0, 70.0, -0.50, -0.30, shade(GRASS, 0.95))
    _treeline("Far_Trees_A", [(-95, 40), (-92, -30), (-84, -84), (0, -90), (84, -84), (92, -30), (95, 40)], 9.0, 5.0, (0.32, 0.38, 0.24, 1.0), 5, 13)
    b = Pile("Interstate"); a0, a1 = -160.0, 160.0; bank = (0.52, 0.52, 0.38, 1.0)
    for x0, x1 in ((a0, -24.0), (-2.0, a1)): b.prism([(x0, -112, -0.3), (x0, -138, -0.3), (x0, -131, 6.4), (x0, -119, 6.4)], [(x1, -112, -0.3), (x1, -138, -0.3), (x1, -131, 6.4), (x1, -119, 6.4)], bank)
    b.six(a0, a1, -131, -119, 6.4, 7.0, (0.66, 0.65, 0.61, 1.0)); b.six(a0, a1, -119.2, -118.9, 7.0, 7.8, (0.72, 0.71, 0.67, 1.0))
    for x in (-17.0, -9.5): b.six(x - 0.5, x + 0.5, -130, -120, -0.3, 6.4, (0.60, 0.59, 0.55, 1.0))
    for x, c in ((-70, (0.74, 0.72, 0.66, 1.0)), (-34, (0.40, 0.24, 0.20, 1.0)), (22, (0.70, 0.70, 0.68, 1.0)), (66, (0.32, 0.38, 0.44, 1.0))): b.six(x, x + 13.0, -123.6, -121.0, 7.9, 10.9, c); b.six(x + 13.4, x + 15.4, -123.5, -121.1, 7.7, 10.3, shade(c, 0.7)); b.six(x, x + 15.0, -123.2, -121.4, 7.0, 7.9, (0.2, 0.2, 0.2, 1.0))
    for x, hh, c in ((-52, 21.0, (0.62, 0.30, 0.20, 1.0)), (44, 18.0, (0.28, 0.40, 0.44, 1.0))): b.six(x - 0.45, x + 0.45, -108.4, -107.6, -0.3, hh, (0.56, 0.56, 0.54, 1.0)); b.six(x - 4.2, x + 4.2, -108.7, -107.3, hh, hh + 4.4, c); b.six(x - 3.7, x + 3.7, -107.3, -107.2, hh + 0.5, hh + 3.9, (0.82, 0.78, 0.68, 1.0))
    b.done()
    _treeline("Far_Trees_B", [(-165, 40), (-160, -90), (-120, -150), (0, -158), (120, -150), (160, -90), (165, 40)], 14.0, 9.0, (0.46, 0.52, 0.42, 1.0), 6, 8)
    # ── behind the row: the loading strip, the fence, the easement, the cedars (ch14) ──
    bx("Back_Strip", -24.0, 24.0, 11.3, 20.4, -0.40, -0.15, shade(ASPHALT, 0.95))
    k = Pile("Back_Fence")
    for i in range(17): x = -24.0 + i * 3.0; k.six(x - 0.035, x + 0.035, 20.57, 20.64, -0.3, 1.95, (0.56, 0.57, 0.57, 1.0))
    k.six(-24, 24, 20.58, 20.63, 1.86, 1.92, (0.56, 0.57, 0.57, 1.0)); k.six(-24, 24, 20.59, 20.62, -0.20, 1.84, (0.44, 0.47, 0.42, 1.0)); k.done()
    d = Pile("Back_Dumpster"); g = (0.22, 0.34, 0.26, 1.0); d.prism([(3.0, 17.9, 0.0), (3.0, 19.5, 0.0), (3.0, 19.7, 1.45), (3.0, 17.7, 1.05)], [(4.9, 17.9, 0.0), (4.9, 19.5, 0.0), (4.9, 19.7, 1.45), (4.9, 17.7, 1.05)], g); d.prism([(2.96, 17.62, 1.02), (2.96, 19.74, 1.45), (2.96, 19.74, 1.51), (2.96, 17.62, 1.09)], [(4.94, 17.62, 1.02), (4.94, 19.74, 1.45), (4.94, 19.74, 1.51), (4.94, 17.62, 1.09)], (0.16, 0.17, 0.17, 1.0))
    for x in (3.15, 4.65): d.six(x, x + 0.12, 17.72, 17.9, 0.2, 0.9, shade(g, 0.75)); d.six(x, x + 0.14, 18.0, 19.4, -0.15, 0.02, (0.15, 0.15, 0.15, 1.0))
    d.done()
    c = Pile("Back_Cedars"); rnd = random.Random(44)
    for i in range(16):
        x = -21 + i * 3.1 + rnd.uniform(-0.8, 0.8); y = 24.5 + rnd.uniform(0, 5.0); hh = rnd.uniform(4.2, 7.2); r = hh * 0.26; col = shade((0.24, 0.32, 0.20, 1.0), rnd.uniform(0.85, 1.15)); c.tag = ""; c.six(x - 0.12, x + 0.12, y - 0.12, y + 0.12, -0.4, hh * 0.4, OAK_BARK); c.tag = "_Crown"
        for q, (zz, rr) in enumerate(((0.30, 1.0), (0.56, 0.78), (0.80, 0.48))): c.blob((x, y, hh * zz), r * rr * 1.25, shade(col, 0.95 + 0.06 * q), i * 5 + q, 0.18, 1.05, 4, 7)
    c.done()
    _treeline("Back_Trees", [(-95, 44), (0, 40), (95, 44)], 9.0, 5.0, (0.30, 0.37, 0.23, 1.0), 9, 12)


def build_bike():
    """the staple rack by the door and Maya's bike in it ("her bike has been, since
    her arrival, her full transportation stack")"""
    rx, ry = 1.75, -1.05
    steel = (0.56, 0.56, 0.56, 1.0)
    make_tube("Bike_Rack", [(rx - 0.40, ry, 0.0), (rx - 0.40, ry, 0.72), (rx - 0.32, ry, 0.80), (rx + 0.32, ry, 0.80), (rx + 0.40, ry, 0.72), (rx + 0.40, ry, 0.0)], 0.025, steel, segments=8)
    bike, tire = (0.26, 0.42, 0.36, 1.0), (0.10, 0.10, 0.10, 1.0)
    by, rw = ry - 0.12, 0.33
    for nm, x in (("Rear", rx - 0.50), ("Front", rx + 0.52)):
        # a tyre and a rim you can see through, eight stout spokes: thin ones break up when painted
        t = Pile(f"Maya_Bike_Wheel_{nm}"); n = 24
        for r, rr, w, c in ((rw - 0.020, 0.020, 0.036, tire), (rw - 0.050, 0.012, 0.026, (0.66, 0.66, 0.64, 1.0))):
            for k in range(n):
                a0, a1 = k * math.tau / n, (k + 1) * math.tau / n; q = lambda a, d, v: (x + math.cos(a) * (r + d), by + v, rw + math.sin(a) * (r + d))
                t.prism([q(a0, -rr, -w / 2), q(a0, rr, -w / 2), q(a0, rr, w / 2), q(a0, -rr, w / 2)], [q(a1, -rr, -w / 2), q(a1, rr, -w / 2), q(a1, rr, w / 2), q(a1, -rr, w / 2)], c)
        for k in range(4): a = k * math.pi / 4; t.box((x, by, rw), ((rw - 0.055) * 2, 0.012, 0.014), (0.70, 0.70, 0.68, 1.0), pitch=a)
        t.tube([(x, by - 0.05, rw), (x, by + 0.05, rw)], 0.035, steel, 10); t.done()
    bb, seat, head = (rx - 0.04, by, 0.30), (rx - 0.18, by, 0.80), (rx + 0.44, by, 0.84)
    f = Pile("Maya_Bike_Frame")
    for path, r in (([bb, seat], 0.017), ([bb, (rx + 0.41, by, 0.72)], 0.019), ([seat, head], 0.017), ([(rx + 0.40, by, 0.70), (rx + 0.45, by, 0.90)], 0.022)): f.tube(path, r, bike, 8)
    for s in (-1, 1):
        f.tube([(bb[0], by + s * 0.02, bb[2]), (rx - 0.50, by + s * 0.045, rw)], 0.012, bike); f.tube([(seat[0], by + s * 0.015, 0.76), (rx - 0.50, by + s * 0.045, rw)], 0.011, bike); f.tube([(rx + 0.41, by + s * 0.03, 0.72), (rx + 0.45, by + s * 0.045, 0.60), (rx + 0.52, by + s * 0.045, rw)], 0.013, bike)
    f.tube([(bb[0], by - 0.064, bb[2]), (bb[0], by + 0.064, bb[2])], 0.018, steel, 8); f.lathe((bb[0], by, bb[2]), [(0.0, -0.03), (0.03, -0.03), (0.03, 0.03), (0.0, 0.03)], steel, 10)
    n = 14; f.prism([(bb[0] + math.cos(k * math.tau / n) * 0.09, by - 0.055, bb[2] + math.sin(k * math.tau / n) * 0.09) for k in range(n)], [(bb[0] + math.cos(k * math.tau / n) * 0.09, by - 0.043, bb[2] + math.sin(k * math.tau / n) * 0.09) for k in range(n)], steel)
    for s in (-1, 1): e = (bb[0] + s * 0.10, by + s * 0.075, bb[2] - s * 0.13); f.tube([(bb[0], by + s * 0.06, bb[2]), e], 0.013, steel); f.box((e[0], e[1] + s * 0.05, e[2]), (0.09, 0.09, 0.024), tire)
    f.done()
    make_tube("Maya_Bike_Seatpost", [seat, (rx - 0.21, by, 0.90)], 0.014, steel)
    make_prism("Maya_Bike_Saddle", (rx - 0.20, by, 0.925), [(-0.14, -0.075), (-0.06, -0.07), (0.05, -0.022), (0.14, -0.016), (0.14, 0.016), (0.05, 0.022), (-0.06, 0.07), (-0.14, 0.075)], 0.05, (0.14, 0.12, 0.10, 1.0))
    make_tube("Maya_Bike_Stem", [head, (rx + 0.45, by, 0.98)], 0.015, steel)
    make_tube("Maya_Bike_Handlebar", [(rx + 0.33, by - 0.28, 0.985), (rx + 0.42, by - 0.22, 1.00), (rx + 0.47, by - 0.08, 0.99), (rx + 0.47, by + 0.08, 0.99), (rx + 0.42, by + 0.22, 1.00), (rx + 0.33, by + 0.28, 0.985)], 0.014, steel)


def main():
    clear_scene()
    build_shell()
    build_storefront()
    build_wall_cases()
    build_counter()
    build_coffee()
    build_window_corner()
    build_center_tables()
    build_ladder()
    build_back()
    build_pendants()
    build_side_room()
    build_hero_props_2026_09()
    build_street_2026_12()
    build_bike()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/bindery.glb"))
    print(f"\n[build_bindery] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
