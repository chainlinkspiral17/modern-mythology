"""caldwell_radio_room_night — Linda Caldwell's bedroom, upstairs, and her
shortwave (vol 6 ch2, the second half of the night, and ch5 "1776 kHz").

DRAFT 1 OF THE RIGHT ROOM (2026-10-08). The prose: "At Maya's
grandmother's house, the upstairs window is lit. She is, at eleven PM on
a Thursday in late May, at her shortwave radio ... sending, on 1776 kHz,
a single phrase, over and over, in Morse code she has not used since
1989, in the cadence her husband Thomas had taught her." Maya "sits on
the edge of the bed"; "Maya helps her into bed, and Maya turns off the
radio". The builder had made a broadcast STATION BOOTH — a mixing board,
a boom mic, an equipment rack, an ON AIR sign, two fluorescent tubes —
and the window pass had given it a ground-floor yard.

DRAFT 3 (2026-12-24) · BUILT TO BE PAINTED AND WALKED THROUGH. A painter
paints this set from the plan's angles (tools/splat/plans/v6_radio_room.json)
and the paint is laid on these surfaces, so every hole, flat wall and thin
line shows. What this pass did:
  - THE DOOR AND THE HOUSE. The door was in the south wall beside the
    window, so the hall and the yard were in the same place and the door
    could never be opened. The two other builds of this house (the porch:
    front door and street to the south; maya_bedroom: her door, the hall,
    Linda's door 0.7 m along it, Linda's window on the wall to the right as
    you come in) fit together one way: the hall is WEST of this room. So the
    door is in the west wall, standing open ("She crosses the hall. She opens
    her grandmother's bedroom door"), the room is 0.9 m deeper to the west
    ("Build BIG"), and behind the door are the upstairs hall (runner, lamp,
    Thomas's photographs, the stair going down) and, across it, Maya's door
    open on her lavender room, her bed and her window.
  - THE WINDOW is wide enough to look out of (1.40 x 1.25, a pair of sashes,
    the meeting rail above eye height), and what it sees is the cul-de-sac
    the porch set has, at the same places (porch x - 3.15, y - 4, 3 m down):
    the porch roof, the pecan, the lawn, the street and its lamps, the four
    houses across, the cedar; then fences, back yards, four more rows of
    roofs with a lit window here and there, the water tower at the end of
    Gallatin, and trees to the horizon.
  - THE ROOM: pine boards (it was a 1 m tile grid), a beadboard dado with a
    cap, a picture rail, a cornice, a tray ceiling with a fan; the bed with
    turned posts and a real patchwork quilt that hangs over its sides (the
    headboard was INSIDE the wall, the quilt's squares under the blanket);
    the transceiver, the key, the log and the cards shaped; her chair turned
    to the desk (it stood with its back to it); a dresser with a carcass,
    a closet, an upholstered reading chair.
  - The coax and every cord lie on a wall or a table.
Kept where they were: the desk, the radio and all that is on it, the bed
(12 cm south, off the wall), the nightstand, the pictures over the bed
(meshy_roster places art on them), the clock, the window's middle.

DRAFT 4 targets: Thomas's photo as a portrait; the bed as slept in (ch2
finds her awake in it) as a state of its own; her robe with real folds;
the hall downstairs at the stair's foot; a second look at the houses
across, whose windows are all one size.
"""
# AUDIT: real kits  (tools/audit records this set through the real stage kits)
import os, sys, math, random
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.decor import make_hanging_coat, make_wall_clock
from _props.geometry import (clear_scene, make_box, make_chamfer_box, make_cyl, make_tube, make_lathe, make_prism,
                             make_rot_box, make_soft_box, make_blob, make_taper_cyl, export_glb, join_named,
                             join_prefix, _finalize_mesh)
from _props.furniture import make_table, make_chair, make_lamp, make_sofa, make_bed
from _props.safety import make_smoke_detector
from _props.detail import make_light_switch, make_wall_outlet
from _props.stage_kit import curtain, plant
from _props.vehicles import make_car

CEIL = 2.6
WF, EF, SF, NF = -3.05, 2.15, 0.10, 4.90           # the room's four faces
PAL_WALL = {"wall": (0.78, 0.70, 0.58, 1.0), "baseboard": (0.86, 0.82, 0.72, 1.0)}
TRIM = (0.86, 0.82, 0.72, 1.0); TRIM_DK = (0.62, 0.57, 0.47, 1.0)
DADO = (0.80, 0.76, 0.66, 1.0); DADO_SEAM = (0.52, 0.47, 0.38, 1.0)
PINE = (0.66, 0.49, 0.31, 1.0); PINE_SEAM = (0.30, 0.20, 0.12, 1.0)
COL_WOOD = (0.42, 0.30, 0.20, 1.0); COL_WOOD_DK = (0.30, 0.20, 0.13, 1.0)
COL_METAL = (0.56, 0.55, 0.54, 1.0); COL_METAL_DK = (0.28, 0.28, 0.30, 1.0)
COL_VU_AMBER = (0.96, 0.78, 0.34, 1.0); COL_KNOB = (0.62, 0.60, 0.58, 1.0)
COL_BAKELITE = (0.16, 0.14, 0.13, 1.0); BRASS = (0.70, 0.58, 0.30, 1.0)
PAPER = (0.94, 0.92, 0.84, 1.0)


# ── small makers of this set's own ─────────────────────────────────
# (bx, flat and _in_wall are stage_kit's, written out here: the audits' recorder does not run
# stage_kit, and saw every picture in this room hanging on no wall)

def shade(c, k):
    return tuple(max(0.0, min(1.0, v * k)) for v in c[:3]) + (c[3] if len(c) > 3 else 1.0,)


def bx(name, x0, x1, y0, y1, z0, z1, col, **kw):
    return make_box(name, ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), col, **kw)


def _in_wall(side, at):
    """(u along the wall, d into the room, z) to the world; `at` is the wall's room face"""
    if side == "N": return lambda u, d, z: (u, at - d, z)
    if side == "S": return lambda u, d, z: (u, at + d, z)
    if side == "E": return lambda u, d, z: (at - d, u, z)
    return lambda u, d, z: (at + d, u, z)


def flat(name, side, at, u0, u1, d0, d1, z0, z1, col, **kw):
    """a box on a wall: u along it, d from its face into the room (negative: into the wall)"""
    P = _in_wall(side, at); a = P(u0, d0, z0); b = P(u1, d1, z1)
    return bx(name, min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), z0, z1, col, **kw)


def _paint(name, verts, faces, cols):
    """a mesh with a colour for every face"""
    o = _finalize_mesh(name, verts, faces, cols[0])
    if o is None:
        return None
    me = o.data
    lay = me.vertex_colors["Col"] if getattr(me, "vertex_colors", None) else me.color_attributes.get("Col")
    if lay is None or not hasattr(lay, "data"):
        return o
    for p, c in zip(me.polygons, cols):
        for li in p.loop_indices:
            lay.data[li].color = c
    return o


def _boards(name, x0, x1, y0, y1, z, along="Y", w=0.14, col=PINE, seam=PINE_SEAM, seed=0, thick=0.10):
    """a board floor in one mesh: every board its own tone, dark gaps, staggered ends, a slab under it"""
    rnd = random.Random(seed); V, F, C = [], [], []
    a0, a1, b0, b1 = (x0, x1, y0, y1) if along == "Y" else (y0, y1, x0, x1)
    g = 0.010

    def quad(p, q, r, s, c):
        i = len(V)
        V.extend([(a, b, z) if along == "Y" else (b, a, z) for a, b in ((p, r), (q, r), (q, s), (p, s))])
        F.append([i, i + 1, i + 2, i + 3] if along == "Y" else [i + 3, i + 2, i + 1, i]); C.append(c)
    n = max(1, int(round((a1 - a0) / w))); w = (a1 - a0) / n
    for k in range(n):
        p = a0 + k * w; quad(p, p + g, b0, b1, seam); b = b0; first = True
        while b < b1 - 0.02:
            e = min(b1, b + (rnd.uniform(0.5, 2.4) if first else rnd.uniform(1.6, 2.6))); first = False
            if b1 - e < 0.35:
                e = b1
            quad(p + g, p + w, b, e - (g if e < b1 else 0.0), shade(col, rnd.uniform(0.88, 1.10)))
            if e < b1:
                quad(p + g, p + w, e - g, e, seam)
            b = e
    _paint(name + "_Top", V, F, C)
    bx(name + "_Under", x0, x1, y0, y1, z - thick, z - 0.003, shade(col, 0.6))
    join_named(name, [name + "_Top", name + "_Under"])


def _wall(name, axis, line, a0, a1, col, holes=(), z0=0.0, z1=CEIL, t=0.20):
    """a wall in ONE mesh, no seams between its pieces; axis is the way it runs, line its middle, holes (centre, z0, z1, width)"""
    parts = []
    def seg(p, q, lo, hi):
        if q - p > 0.004 and hi - lo > 0.004:
            nm = f"{name}_{len(parts)}"; parts.append(nm); r = (p, q, line - t / 2, line + t / 2) if axis == "X" else (line - t / 2, line + t / 2, p, q); bx(nm, *r, lo, hi, col, chamfer=0.0)
    cur = a0
    for c, lo, hi, w in sorted(holes):
        seg(cur, c - w / 2, z0, z1); seg(c - w / 2, c + w / 2, z0, lo); seg(c - w / 2, c + w / 2, hi, z1); cur = c + w / 2
    seg(cur, a1, z0, z1); join_named(name, parts)


def _dado(name, side, at, u0, u1, h=0.92, cap=True, col=DADO, seam=DADO_SEAM, bw=0.13, z0=0.0, base=TRIM):
    """beadboard to chair height on a wall, its cap and its base board, one mesh"""
    P = _in_wall(side, at); into = P(0, 1, 0); org = P(0, 0, 0); inn = (into[0] - org[0], into[1] - org[1])
    V, F, C = [], [], []

    def quad(p, q, c):
        i = len(V); V.extend([P(p, 0.014, z0 + 0.10), P(q, 0.014, z0 + 0.10), P(q, 0.014, z0 + h), P(p, 0.014, z0 + h)])
        d = P(1, 0, 0); al = (d[0] - org[0], d[1] - org[1])         # (along x up) points into the room?
        F.append([i, i + 1, i + 2, i + 3] if al[1] * inn[0] - al[0] * inn[1] > 0 else [i + 3, i + 2, i + 1, i]); C.append(c)
    n = max(1, int(round((u1 - u0) / bw))); w = (u1 - u0) / n
    for k in range(n):
        p = u0 + k * w; quad(p, p + 0.011, seam); quad(p + 0.011, p + w, col)
    _paint(name + "_a", V, F, C); parts = [name + "_a"]
    flat(name + "_b", side, at, u0, u1, 0.0, 0.026, z0, z0 + 0.13, base, chamfer=0.0); parts.append(name + "_b")
    flat(name + "_c", side, at, u0, u1, 0.0, 0.036, z0 + 0.13, z0 + 0.15, base, chamfer=0.0); parts.append(name + "_c")
    if cap:
        flat(name + "_d", side, at, u0, u1, 0.0, 0.030, z0 + h - 0.03, z0 + h, base, chamfer=0.0)
        flat(name + "_e", side, at, u0, u1, 0.0, 0.052, z0 + h, z0 + h + 0.03, base, chamfer=0.0); parts += [name + "_d", name + "_e"]
    join_named(name, parts)


def _cloth(name, P, su, sv, colour, thick=0.022):
    """cloth over a form: P(s, v) is its outer face (d/ds x d/dv points OUT), colour(i, j) the tone of each cell"""
    def sub(a, b): return tuple(p - q for p, q in zip(a, b))
    G = [[P(s, v) for v in sv] for s in su]; n, m = len(su), len(sv); V, F, C = [], [], []
    for i in range(n):
        for j in range(m):
            a = sub(G[min(i + 1, n - 1)][j], G[max(i - 1, 0)][j]); b = sub(G[i][min(j + 1, m - 1)], G[i][max(j - 1, 0)])
            k = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]); L = math.sqrt(sum(q * q for q in k)) or 1.0
            V.append(G[i][j]); V.append(tuple(p - q / L * thick for p, q in zip(G[i][j], k)))
    at = lambda i, j, t: 2 * (i * m + j) + t
    for i in range(n - 1):
        for j in range(m - 1):
            c = colour(i, j)
            F.append([at(i, j, 0), at(i + 1, j, 0), at(i + 1, j + 1, 0), at(i, j + 1, 0)]); C.append(c)
            F.append([at(i, j, 1), at(i, j + 1, 1), at(i + 1, j + 1, 1), at(i + 1, j, 1)]); C.append(shade(c, 0.8))
    edge = colour(0, 0)
    for i in range(n - 1):
        F.append([at(i, 0, 0), at(i, 0, 1), at(i + 1, 0, 1), at(i + 1, 0, 0)]); C.append(edge)
        F.append([at(i, m - 1, 0), at(i + 1, m - 1, 0), at(i + 1, m - 1, 1), at(i, m - 1, 1)]); C.append(edge)
    for j in range(m - 1):
        F.append([at(0, j, 0), at(0, j + 1, 0), at(0, j + 1, 1), at(0, j, 1)]); C.append(edge)
        F.append([at(n - 1, j, 0), at(n - 1, j, 1), at(n - 1, j + 1, 1), at(n - 1, j + 1, 0)]); C.append(edge)
    return _paint(name, V, F, C)


def _steps(cell, n, cuts, start):
    """the lines of n cells of size `cell`, each cut at `cuts` (fractions of it)"""
    return [start + (k + c) * cell for k in range(n) for c in cuts] + [start + n * cell]


def _leaf(name, hinge, turn, w=0.88, h=2.02, t=0.042, col=(0.78, 0.74, 0.64, 1.0), z=0.0):
    """a six-panel door leaf, its hinge at `hinge` (x, y), shut along local +y, turned by `turn` about it; knobs both sides"""
    c, s_ = math.cos(turn), math.sin(turn)
    W = lambda x, y, zz: (hinge[0] + x * c - y * s_, hinge[1] + x * s_ + y * c, z + zz)
    def B(nm, x0, x1, y0, y1, z0, z1, k):
        make_rot_box(f"{name}_{nm}", W((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), y1 - y0, z1 - z0), k, yaw=turn)
    B("Slab", -t / 2, t / 2, 0.0, w, 0.012, h, col)
    for s in (-1, 1):
        x = s * t / 2
        for r, (a, b) in enumerate(((0.20, 0.82), (0.98, 1.58), (1.70, 1.90))):
            for k in (0, 1):
                y0 = 0.11 + k * (w - 0.10) / 2.0; y1 = y0 + (w - 0.34) / 2.0
                B(f"P{s}{r}{k}", x - s * 0.004, x + s * 0.008, y0, y1, a, b, shade(col, 0.74)); B(f"Q{s}{r}{k}", x - s * 0.004, x + s * 0.018, y0 + 0.035, y1 - 0.035, a + 0.035, b - 0.035, shade(col, 1.05))
        ky = w - 0.065
        make_tube(f"{name}_Rose{s}", [W(x - s * 0.004, ky, 0.98), W(x + s * 0.011, ky, 0.98)], 0.034, BRASS, segments=12); make_tube(f"{name}_Neck{s}", [W(x, ky, 0.98), W(x + s * 0.045, ky, 0.98)], 0.013, BRASS, segments=8)
        make_blob(f"{name}_Knob{s}", W(x + s * 0.052, ky, 0.98), 0.030, BRASS, noise=0.0, squash=1.0, rings=6, segments=10)
    for zz in (0.22, 1.02, 1.82):
        make_cyl(f"{name}_Hinge{zz}", W(0.0, -0.004, zz), 0.011, 0.10, (0.50, 0.46, 0.38, 1.0), segments=8)
    join_prefix(name)


def _cased(name, x0, x1, c, w, h, col=TRIM, faces=(-1, 1)):
    """the trim of a doorway in a wall that runs along y from face x0 to face x1: jambs, stops, casings, a sill"""
    a, b = c - w / 2, c + w / 2; parts = []
    def B(nm, *q):
        bx(f"{name}_{nm}", *q, col, chamfer=0.0); parts.append(f"{name}_{nm}")
    B("JA", x0 - 0.005, x1 + 0.005, a - 0.004, a + 0.018, 0.0, h); B("JB", x0 - 0.005, x1 + 0.005, b - 0.018, b + 0.004, 0.0, h)
    B("JT", x0 - 0.005, x1 + 0.005, a, b, h - 0.018, h + 0.004)
    for s in faces:
        x = x1 if s > 0 else x0; p, q = min(x, x + s * 0.028), max(x, x + s * 0.028); r, t = min(x, x + s * 0.040), max(x, x + s * 0.040)
        B(f"CA{s}", p, q, a - 0.085, a + 0.006, 0.0, h + 0.09); B(f"CB{s}", p, q, b - 0.006, b + 0.085, 0.0, h + 0.09)
        B(f"CT{s}", p, q, a + 0.006, b - 0.006, h - 0.006, h + 0.09); B(f"CH{s}", r, t, a - 0.105, b + 0.105, h + 0.09, h + 0.125)
    join_named(name, parts)


def _framed(name, side, at, c, z, w, h, col, tones, mat=PAPER, who=False):
    """a framed photograph: a moulded frame, a mount and a picture in three tones: a low house and its tree, or (who) head and shoulders"""
    k = 0.026; parts = []
    def f(nm, *q):
        flat(f"{name}_{nm}", side, at, *q, chamfer=0.0); parts.append(f"{name}_{nm}")
    f("T", c - w / 2, c + w / 2, 0, 0.034, z + h / 2 - k, z + h / 2, col); f("B", c - w / 2, c + w / 2, 0, 0.034, z - h / 2, z - h / 2 + k, col)
    f("L", c - w / 2, c - w / 2 + k, 0, 0.034, z - h / 2 + k, z + h / 2 - k, col); f("R", c + w / 2 - k, c + w / 2, 0, 0.034, z - h / 2 + k, z + h / 2 - k, col)
    f("M", c - w / 2 + k, c + w / 2 - k, 0, 0.016, z - h / 2 + k, z + h / 2 - k, mat)
    a, b, lo, hi = c - w / 2 + 2.2 * k, c + w / 2 - 2.2 * k, z - h / 2 + 2.2 * k, z + h / 2 - 2.2 * k; mid = lo + (hi - lo) * 0.42
    f("S", a, b, 0, 0.018, mid, hi, tones[0]); f("G", a, b, 0, 0.018, lo, mid, tones[1])
    P = _in_wall(side, at); ax = "Y" if side in "NS" else "X"; W, H = b - a, hi - lo
    def disc(nm, u, v, r, c, dep=0.0205):
        make_cyl(f"{name}_{nm}", P(u, dep / 2, v), r, dep, c, axis=ax, segments=16); parts.append(f"{name}_{nm}")
    if who:
        f("Sh", a + W * 0.20, a + W * 0.80, 0, 0.0195, lo, lo + H * 0.26, tones[2]); disc("Sh2", a + W * 0.50, lo + H * 0.26, W * 0.24, tones[2], 0.0200); disc("Hr", a + W * 0.50, lo + H * 0.62, min(W * 0.21, H * 0.18), tones[2], 0.0210); disc("Fc", a + W * 0.50, lo + H * 0.585, min(W * 0.16, H * 0.14), shade(tones[0], 1.25), 0.0220)
    else:
        f("Ho", a + W * 0.14, a + W * 0.50, 0, 0.0195, mid - H * 0.04, mid + H * 0.12, shade(tones[0], 1.22)); f("Rf", a + W * 0.10, a + W * 0.54, 0, 0.0205, mid + H * 0.12, mid + H * 0.17, tones[2])
        f("Tk", a + W * 0.735, a + W * 0.765, 0, 0.0195, mid - H * 0.05, mid + H * 0.22, tones[2]); disc("Cr", a + W * 0.75, mid + H * 0.27, H * 0.15, tones[2]); disc("Cr2", a + W * 0.68, mid + H * 0.20, H * 0.10, tones[2], 0.0200)
    join_named(name, parts)


GREYS = ((0.58, 0.57, 0.54, 1.0), (0.36, 0.35, 0.33, 1.0), (0.17, 0.16, 0.15, 1.0))
SEPIA = ((0.62, 0.55, 0.45, 1.0), (0.42, 0.35, 0.27, 1.0), (0.22, 0.17, 0.13, 1.0))


# ── the shell ──────────────────────────────────────────────────────

WC, WW, WZ0, WZ1 = 1.32, 1.40, 0.95, 2.20            # the window by the radio: centre, width, sill, head
DY, DW, DH = 1.55, 0.90, 2.05                        # the door to the hall, in the west wall


def build_shell():
    _boards("Floor_Slab", WF - 0.05, EF + 0.05, SF - 0.05, NF + 0.05, 0.0, along="X", seed=3)
    mid, wall = (WF + EF) / 2.0, PAL_WALL["wall"]
    _wall("Wall_W", "Y", WF - 0.10, -0.10, 5.10, wall, [(DY, 0.0, DH, DW)]); _wall("Wall_E", "Y", EF + 0.10, -0.10, 5.10, wall)
    _wall("Wall_N", "X", NF + 0.10, WF, EF, wall); _wall("Wall_S", "X", SF - 0.10, WF, EF, wall, [(WC, WZ0 - 0.03, WZ1, WW)])
    # the dado all round, cut at the door's and the window's trim
    a, b = DY - DW / 2.0 - 0.085, DY + DW / 2.0 + 0.085
    _dado("Dado_W_0", "W", WF, SF, a); _dado("Dado_W_1", "W", WF, b, NF)
    _dado("Dado_E", "E", EF, SF, NF); _dado("Dado_N_0", "N", NF, WF, CLC - CLW / 2.0 - 0.085); _dado("Dado_N_1", "N", NF, CLC + CLW / 2.0 + 0.085, EF)
    wa, wb = WC - WW / 2.0 - 0.09, WC + WW / 2.0 + 0.09
    _dado("Dado_S_0", "S", SF, WF, wa); _dado("Dado_S_1", "S", SF, wa, wb, h=0.84, cap=False)
    # the picture rail, the cornice, the tray ceiling
    for nm, side, at, p, q in (("W", "W", WF, SF, NF), ("E", "E", EF, SF, NF), ("N", "N", NF, WF, EF), ("S", "S", SF, WF, wa)):
        flat(f"Picture_Rail_{nm}_a", side, at, p, q, 0.0, 0.022, 2.245, 2.29, TRIM, chamfer=0.0)
        flat(f"Picture_Rail_{nm}_b", side, at, p, q, 0.0, 0.036, 2.29, 2.31, TRIM, chamfer=0.0); join_named(f"Picture_Rail_{nm}", [f"Picture_Rail_{nm}_a", f"Picture_Rail_{nm}_b"])
    prof = [(0.0, 0.0), (0.0, -0.13), (0.018, -0.13), (0.024, -0.10), (0.050, -0.055), (0.090, -0.030), (0.105, -0.022), (0.105, 0.0)]
    for nm, ax, s, at in (("W", "Y", 1, WF), ("E", "Y", -1, EF), ("N", "X", -1, NF), ("S", "X", 1, SF)):
        poly = [(s * u, v) for u, v in (prof if s < 0 else prof[::-1])]
        if ax == "Y": make_prism(f"Crown_{nm}", (at, 2.5, CEIL), poly, NF - SF, TRIM, axis="Y")
        else: make_prism(f"Crown_{nm}", (mid, at, CEIL), poly, EF - WF, TRIM, axis="X")
    cc = (0.90, 0.88, 0.80, 1.0); k = 0.50; top = CEIL + 0.20
    bx("Ceil_Soffit_a", WF - 0.2, WF + k, SF - 0.2, NF + 0.2, CEIL, top, cc, chamfer=0.0); bx("Ceil_Soffit_b", EF - k, EF + 0.2, SF - 0.2, NF + 0.2, CEIL, top, cc, chamfer=0.0)
    bx("Ceil_Soffit_c", WF + k, EF - k, SF - 0.2, SF + k, CEIL, top, cc, chamfer=0.0); bx("Ceil_Soffit_d", WF + k, EF - k, NF - k, NF + 0.2, CEIL, top, cc, chamfer=0.0)
    join_named("Ceil_Soffit", [f"Ceil_Soffit_{q}" for q in "abcd"])
    bx("Ceil_Plane", WF - 0.2, EF + 0.2, SF - 0.2, NF + 0.2, top, top + 0.10, shade(cc, 0.97))
    x0, x1, y0, y1 = WF + k, EF - k, SF + k, NF - k; q = []
    for zz, d, hh in ((CEIL - 0.022, 0.045, 0.022), (top - 0.07, -0.045, 0.07)):       # the lip's bead, the cove at the tray's top
        for nm, s in (("a", (x0 - max(d, 0), x0 - min(d, 0), y0 - max(d, 0), y1 + max(d, 0))), ("b", (x1 + min(d, 0), x1 + max(d, 0), y0 - max(d, 0), y1 + max(d, 0))),
                      ("c", (x0, x1, y0 - max(d, 0), y0 - min(d, 0))), ("d", (x0, x1, y1 + min(d, 0), y1 + max(d, 0)))):
            bx(f"Ceil_Trim_{nm}{zz:.2f}", *s, zz, zz + hh, TRIM, chamfer=0.0); q.append(f"Ceil_Trim_{nm}{zz:.2f}")
    join_named("Ceil_Trim", q)
    _cased("Hall_Door_Casing", WF - 0.20, WF, DY, DW, DH)
    # the door, folded back against the wall it hangs on
    _leaf("Hall_Door", (WF + 0.062, DY - DW / 2.0 + 0.012), math.radians(-169.0))
    make_light_switch("Switch_Door", (WF - 0.10, DY + 0.66), axis='Y', face_sign=1, z=1.20, aged=True)
    make_wall_outlet("Outlet_E", (EF + 0.086, 2.20), axis='Y', face_sign=-1, z=0.36, aged=True)
    make_wall_outlet("Outlet_S", (-0.05, SF - 0.086), axis='X', face_sign=1, z=0.36, aged=True)


def build_window():
    """The south window by the radio, the one the street sees lit: a pair of sashes, the lower ones tall, so the
    street is seen over no bar; the right one is up a hand's breadth for the aerial's lead."""
    col = TRIM; parts = []
    a, b = WC - WW / 2.0, WC + WW / 2.0
    def f(nm, u0, u1, d0, d1, z0, z1, c=col):
        flat(f"WindowS_{nm}", "S", SF, u0, u1, d0, d1, z0, z1, c, chamfer=0.0); parts.append(f"WindowS_{nm}")
    f("LinerL", a - 0.002, a + 0.022, -0.202, 0.0, WZ0, WZ1); f("LinerR", b - 0.022, b + 0.002, -0.202, 0.0, WZ0, WZ1); f("LinerT", a, b, -0.202, 0.0, WZ1 - 0.022, WZ1 + 0.002)
    f("Post", WC - 0.045, WC + 0.045, -0.17, 0.02, WZ0, WZ1)
    f("SillOut", a, b, -0.27, -0.10, WZ0 - 0.030, WZ0 + 0.006); f("SillLip", a - 0.06, b + 0.06, -0.29, -0.20, WZ0 - 0.045, WZ0 - 0.002)
    for k, (p, q) in enumerate(((a + 0.022, WC - 0.045), (WC + 0.045, b - 0.022))):
        s = 0.045; up = 0.055 if k else 0.0; m = 1.80
        f(f"U{k}T", p, q, -0.155, -0.115, WZ1 - 0.022 - s, WZ1 - 0.022); f(f"U{k}B", p, q, -0.155, -0.115, m, m + 0.04)
        f(f"U{k}L", p, p + s, -0.155, -0.115, m + 0.04, WZ1 - 0.022 - s); f(f"U{k}R", q - s, q, -0.155, -0.115, m + 0.04, WZ1 - 0.022 - s); f(f"U{k}M", (p + q) / 2 - 0.015, (p + q) / 2 + 0.015, -0.150, -0.120, m + 0.04, WZ1 - 0.022 - s)
        lo, hi = WZ0 + 0.006 + up, m + 0.045 + up
        f(f"L{k}T", p, q, -0.110, -0.070, hi - 0.04, hi); f(f"L{k}B", p, q, -0.110, -0.070, lo, lo + 0.06); f(f"L{k}L", p, p + s, -0.110, -0.070, lo + 0.06, hi - 0.04); f(f"L{k}R", q - s, q, -0.110, -0.070, lo + 0.06, hi - 0.04)
        f(f"L{k}Catch", (p + q) / 2 - 0.04, (p + q) / 2 + 0.04, -0.105, -0.050, hi, hi + 0.02, BRASS); f(f"L{k}Lift", (p + q) / 2 - 0.05, (p + q) / 2 + 0.05, -0.072, -0.052, lo + 0.018, lo + 0.04, BRASS)
    c = 0.09
    f("CaseL", a - c, a + 0.006, 0, 0.026, WZ0, WZ1 + c); f("CaseR", b - 0.006, b + c, 0, 0.026, WZ0, WZ1 + c); f("CaseT", a, b, 0, 0.026, WZ1 - 0.006, WZ1 + c); f("CaseH", a - c - 0.02, min(b + c + 0.02, EF - 0.002), 0, 0.04, WZ1 + c, WZ1 + c + 0.03)
    f("Stool", a - c - 0.03, EF - 0.002, 0.0, 0.12, WZ0 - 0.034, WZ0); f("StoolIn", a, b, -0.10, 0.0, WZ0 - 0.030, WZ0); f("Apron", a - c, b + c, 0, 0.024, WZ0 - 0.115, WZ0 - 0.034)
    join_named("WindowS", parts)
    # curtains drawn back, on a rod that clears the stool
    cc = (0.66, 0.49, 0.42, 1.0); rz = 2.42
    make_cyl("Window_Curtain_Rod", ((0.16 + EF - 0.02) / 2.0, SF + 0.215, rz), 0.015, EF - 0.02 - 0.16, BRASS, axis='X', segments=10)
    make_blob("Window_Curtain_Rod_End", (0.14, SF + 0.215, rz), 0.032, BRASS, noise=0.0, squash=1.0, rings=6, segments=10)
    for e, u in ((-1, 0.27), (1, 2.10)):
        flat(f"Window_Curtain_Bracket_{e:+d}", "S", SF, u - 0.012, u + 0.012, 0.0, 0.215, rz - 0.03, rz - 0.005, BRASS)
    curtain("Window_Curtain_-1", "S", SF, 0.24, 0.62, 0.68, rz + 0.02, cc, folds=5, depth=0.055, out=0.16)
    curtain("Window_Curtain_+1", "S", SF, 1.985, 2.125, 0.68, rz + 0.02, cc, folds=2, depth=0.055, out=0.16)


# ── the radio desk ─────────────────────────────────────────────────

RX, RY0, RY1 = EF, 0.55, 1.95      # the radio desk: E wall face, its south and north ends
DESK_D, DESK_Z = 0.62, 0.74


def build_radio_desk():
    """The desk on the east wall beside the window, and on it the station
    she has kept since Thomas: the transceiver, its power supply, the
    straight key, the headphones, the log open at tonight."""
    x0 = RX - DESK_D
    dx, dy = (x0 + RX) / 2.0, (RY0 + RY1) / 2.0
    make_table("Radio_Desk", dx - 0.02, dy, w=DESK_D, d=RY1 - RY0, h=DESK_Z, wood=COL_WOOD)
    for k in (-1, 1):                                                  # two shallow drawers in its front apron
        make_chamfer_box(f"Radio_Desk_Drawer_{k}", (x0 + 0.030, dy + k * 0.30, DESK_Z - 0.088), (0.03, 0.50, 0.075), shade(COL_WOOD, 1.12), chamfer=0.008)
        make_blob(f"Radio_Desk_DrawerKnob_{k}", (x0 + 0.005, dy + k * 0.30, DESK_Z - 0.088), 0.017, BRASS, noise=0.0, squash=1.0, rings=6, segments=10)
    join_prefix("Radio_Desk")
    top = DESK_Z
    # ── the transceiver against the wall, its face to the room (-X) ──
    ry = dy + 0.15; fx = RX - 0.375
    case = (0.24, 0.24, 0.26, 1.0)
    make_chamfer_box("Radio_Transceiver_Case", (RX - 0.205, ry, top + 0.095), (0.33, 0.42, 0.155), case, chamfer=0.012)
    make_chamfer_box("Radio_Transceiver_Bezel", (fx + 0.004, ry, top + 0.095), (0.022, 0.436, 0.166), shade(COL_METAL, 0.80), chamfer=0.006)
    for i, (px, py) in enumerate(((-0.33, -0.17), (-0.33, 0.17), (-0.08, -0.17), (-0.08, 0.17))):
        make_cyl(f"Radio_Transceiver_Foot_{i}", (RX + px, ry + py, top + 0.009), 0.018, 0.018, COL_BAKELITE, segments=8)
    for i in range(7):
        bx(f"Radio_Transceiver_Vent_{i}", RX - 0.31, RX - 0.10, ry - 0.15 + i * 0.05 - 0.010, ry - 0.15 + i * 0.05 + 0.010, top + 0.170, top + 0.1765, (0.10, 0.10, 0.11, 1.0), chamfer=0.0)
    for i in range(6):
        bx(f"Radio_Transceiver_Fin_{i}", RX - 0.045, RX - 0.004, ry - 0.16 + i * 0.064, ry - 0.145 + i * 0.064, top + 0.03, top + 0.155, (0.12, 0.12, 0.13, 1.0), chamfer=0.0)
    make_tube("Radio_Transceiver_Handle", [(RX - 0.31, ry + 0.205, top + 0.10), (RX - 0.30, ry + 0.235, top + 0.10), (RX - 0.14, ry + 0.235, top + 0.10), (RX - 0.13, ry + 0.205, top + 0.10)], 0.009, COL_BAKELITE)
    join_prefix("Radio_Transceiver")
    f = fx - 0.007
    bx("Radio_Dial_Plate", f - 0.004, f + 0.004, ry - 0.195, ry + 0.195, top + 0.030, top + 0.164, (0.15, 0.15, 0.17, 1.0), chamfer=0.0)
    bx("Radio_Dial_MeterRim", f - 0.010, f, ry + 0.070, ry + 0.178, top + 0.098, top + 0.156, COL_METAL, chamfer=0.0)
    bx("Radio_Dial_FreqRim", f - 0.010, f, ry - 0.100, ry + 0.055, top + 0.108, top + 0.154, COL_METAL, chamfer=0.0)
    ty_, tz_ = ry - 0.022, top + 0.063
    for nm, r, d0, d1, c in (("a", 0.040, 0.0, 0.012, shade(COL_KNOB, 0.8)), ("b", 0.033, 0.0, 0.042, COL_KNOB), ("c", 0.027, 0.0, 0.045, shade(COL_KNOB, 1.12))):
        make_cyl(f"Radio_Dial_Tune_{nm}", (f - 0.004 - (d0 + d1) / 2, ty_, tz_), r, d1 - d0, c, axis='X', segments=20)
    make_cyl("Radio_Dial_Tune_d", (f - 0.050, ty_ + 0.010, tz_ + 0.012), 0.007, 0.006, COL_BAKELITE, axis='X', segments=8)
    for ki, (ky, kz, kr) in enumerate(((-0.165, 0.062, 0.021), (-0.105, 0.050, 0.014), (0.062, 0.050, 0.014), (0.112, 0.062, 0.021), (0.166, 0.062, 0.017), (-0.150, 0.128, 0.017))):
        c = COL_KNOB if ki % 2 == 0 else (0.30, 0.30, 0.32, 1.0)
        make_cyl(f"Radio_Dial_Knob_{ki}a", (f - 0.015, ry + ky, top + kz), kr, 0.022, c, axis='X', segments=12); make_cyl(f"Radio_Dial_Knob_{ki}b", (f - 0.0165, ry + ky, top + kz), kr * 0.74, 0.027, shade(c, 1.15), axis='X', segments=12)
    for ki in range(6):
        bx(f"Radio_Dial_Button_{ki}", f - 0.013, f, ry - 0.092 + ki * 0.026, ry - 0.075 + ki * 0.026, top + 0.091, top + 0.102, (0.50, 0.50, 0.48, 1.0), chamfer=0.0)
    bx("Radio_Dial_Meter", f - 0.012, f - 0.008, ry + 0.076, ry + 0.172, top + 0.103, top + 0.151, COL_VU_AMBER, chamfer=0.0)
    make_rot_box("Radio_Dial_Needle", (f - 0.0135, ry + 0.118, top + 0.128), (0.003, 0.004, 0.038), (0.40, 0.10, 0.06, 1.0), roll=0.45)
    bx("Radio_Dial_Freq", f - 0.012, f - 0.008, ry - 0.094, ry + 0.049, top + 0.113, top + 0.149, (0.24, 0.12, 0.05, 1.0), chamfer=0.0)
    for ki, (a, b) in enumerate(((0.012, 0.018), (0.032, 0.052), (0.066, 0.086), (0.100, 0.120))):        # four amber figures on the display
        bx(f"Radio_Dial_Figure_{ki}", f - 0.0145, f - 0.011, ry + 0.040 - b, ry + 0.040 - a, top + 0.118, top + 0.144, (1.0, 0.68, 0.28, 1.0), chamfer=0.0)
    join_prefix("Radio_Dial")
    # ── its power supply ──
    py = dy - 0.24; pc = (0.30, 0.30, 0.31, 1.0)
    make_chamfer_box("Radio_PSU_Case", (RX - 0.165, py, top + 0.072), (0.26, 0.20, 0.120), pc, chamfer=0.010)
    bx("Radio_PSU_MeterRim", RX - 0.305, RX - 0.295, py - 0.055, py + 0.055, top + 0.060, top + 0.118, COL_BAKELITE); bx("Radio_PSU_Meter", RX - 0.309, RX - 0.304, py - 0.047, py + 0.047, top + 0.067, top + 0.111, (0.90, 0.88, 0.78, 1.0), chamfer=0.0)
    make_cyl("Radio_PSU_Switch", (RX - 0.302, py - 0.06, top + 0.036), 0.012, 0.018, COL_METAL, axis='X', segments=8); make_cyl("Radio_PSU_Lamp", (RX - 0.300, py + 0.06, top + 0.036), 0.009, 0.014, (0.96, 0.36, 0.20, 1.0), axis='X', segments=8)
    for i in range(5):
        bx(f"Radio_PSU_Vent_{i}", RX - 0.26, RX - 0.08, py - 0.075 + i * 0.034, py - 0.060 + i * 0.034, top + 0.131, top + 0.136, (0.12, 0.12, 0.13, 1.0), chamfer=0.0)
    for i, (qx, qy) in enumerate(((-0.27, -0.07), (-0.27, 0.07), (-0.06, -0.07), (-0.06, 0.07))):
        make_cyl(f"Radio_PSU_Foot_{i}", (RX + qx, py + qy, top + 0.007), 0.014, 0.014, COL_BAKELITE, segments=8)
    join_prefix("Radio_PSU")
    # ── the straight key: the base, its two pillars, the lever, the black knob under her fingers ──
    kx, ky = x0 + 0.17, dy + 0.05
    make_chamfer_box("Morse_Key_Base", (kx, ky, top + 0.011), (0.17, 0.085, 0.022), COL_BAKELITE, chamfer=0.006)
    make_chamfer_box("Morse_Key_Lever", (kx - 0.002, ky, top + 0.052), (0.150, 0.016, 0.014), BRASS, chamfer=0.003)
    for e in (-1, 1):
        make_cyl(f"Morse_Key_Pillar_{e:+d}", (kx + 0.020, ky + e * 0.020, top + 0.042), 0.0085, 0.042, BRASS, segments=8)
    make_cyl("Morse_Key_Pin", (kx + 0.020, ky, top + 0.053), 0.006, 0.056, COL_METAL, axis='Y', segments=8)
    make_cyl("Morse_Key_Contact", (kx - 0.034, ky, top + 0.035), 0.008, 0.028, BRASS, segments=8); make_cyl("Morse_Key_Spring", (kx + 0.060, ky, top + 0.035), 0.009, 0.028, COL_METAL, segments=8)
    make_lathe("Morse_Key_Knob", (kx - 0.070, ky, top + 0.057), [(0.0, 0.0), (0.012, 0.0), (0.011, 0.010), (0.025, 0.016), (0.026, 0.021), (0.016, 0.028), (0.0, 0.030)], (0.09, 0.08, 0.08, 1.0), segments=14)
    make_tube("Morse_Key_Lead", [(kx + 0.080, ky, top + 0.010), (kx + 0.12, ky - 0.035, top + 0.008), (kx + 0.13, ky - 0.09, top + 0.008), (RX - 0.31, dy - 0.10, top + 0.008), (RX - 0.24, dy - 0.10, top + 0.010)], 0.007, COL_BAKELITE)
    join_prefix("Morse_Key")
    # ── the headphones, set down on their cups, the band up ──
    hx, hy = x0 + 0.16, dy + 0.40
    for e in (-1, 1):
        make_cyl(f"Headphones_Cup_{e:+d}", (hx, hy + e * 0.092, top + 0.046), 0.046, 0.030, COL_BAKELITE, axis='Y', segments=16)
        make_cyl(f"Headphones_Pad_{e:+d}", (hx, hy + e * 0.069, top + 0.046), 0.041, 0.022, (0.30, 0.24, 0.20, 1.0), axis='Y', segments=16)
    band = [(hx, hy + 0.105 * math.cos(math.pi * i / 10.0), top + 0.075 + 0.115 * math.sin(math.pi * i / 10.0)) for i in range(11)]
    make_tube("Headphones_Band", band, 0.010, COL_METAL_DK, segments=8); make_tube("Headphones_Band_Pad", band[3:8], 0.017, (0.24, 0.18, 0.15, 1.0), segments=8)
    make_tube("Headphones_Lead", [(hx, hy - 0.108, top + 0.02), (hx + 0.03, hy - 0.14, top + 0.007), (hx + 0.12, hy - 0.13, top + 0.007), (RX - 0.405, hy - 0.10, top + 0.007), (RX - 0.394, hy - 0.10, top + 0.05), (RX - 0.380, hy - 0.10, top + 0.05)], 0.007, COL_BAKELITE)
    join_prefix("Headphones")
    # ── the log, open at tonight, its rows; the pencil across it ──
    lx, ly = x0 + 0.20, dy - 0.27
    bx("Log_Book_Cover", lx - 0.125, lx + 0.125, ly - 0.185, ly + 0.185, top, top + 0.006, (0.26, 0.16, 0.13, 1.0), chamfer=0.0)
    for nm, s in (("L", -1), ("R", 1)):                                 # each page swells toward the gutter
        prof = [(0.0, 0.006), (0.172, 0.006), (0.172, 0.012), (0.120, 0.017), (0.050, 0.022), (0.012, 0.021), (0.0, 0.012)]
        make_prism(f"Log_Book_{nm}", (lx, ly, top), [(s * u, v) for u, v in (prof if s > 0 else prof[::-1])], 0.236, PAPER, axis="X")
        for li in range(9 if s < 0 else 5):
            u = lx - 0.095 + li * 0.022; w = 0.118 - 0.02 * ((li * 5 + (s > 0)) % 3)
            bx(f"Log_Book_Line_{nm}{li}", u - 0.003, u + 0.003, ly + s * 0.028, ly + s * (0.028 + w), top + 0.0225 - 0.001, top + 0.0245, (0.34, 0.34, 0.46, 1.0), chamfer=0.0)
    join_prefix("Log_Book")
    make_tube("Log_Pencil", [(lx + 0.03, ly + 0.05, top + 0.030), (lx + 0.075, ly + 0.17, top + 0.024)], 0.0065, (0.90, 0.72, 0.24, 1.0), segments=6)
    # older logs in a pile by the window, a mug of pencils on them
    for i, (w, d, h, c, yw) in enumerate(((0.25, 0.19, 0.030, (0.24, 0.28, 0.36, 1.0), 0.05), (0.24, 0.18, 0.026, (0.40, 0.22, 0.18, 1.0), -0.10), (0.23, 0.18, 0.028, (0.28, 0.34, 0.27, 1.0), 0.12))):
        z = top + (0.0, 0.030, 0.056)[i]
        make_rot_box(f"Old_Logs_{i}", (RX - 0.18, RY0 + 0.15, z + h / 2), (w, d, h), c, yaw=yw); make_rot_box(f"Old_Logs_{i}_Pages", (RX - 0.186, RY0 + 0.156, z + h / 2), (w - 0.004, d - 0.002, h - 0.010), PAPER, yaw=yw)
    join_prefix("Old_Logs")
    make_lathe("Pencil_Mug", (x0 + 0.36, RY0 + 0.09, top), [(0.0, 0.0), (0.036, 0.0), (0.040, 0.095), (0.034, 0.095), (0.032, 0.012), (0.0, 0.012)], (0.40, 0.50, 0.54, 1.0), segments=14)
    for i, (a, b, c) in enumerate(((0.012, 0.010, (0.90, 0.72, 0.24, 1.0)), (-0.014, 0.004, (0.62, 0.20, 0.16, 1.0)), (0.002, -0.016, (0.20, 0.26, 0.40, 1.0)))):
        make_tube(f"Pencil_Mug_Pencil_{i}", [(x0 + 0.36 - a, RY0 + 0.09 - b, top + 0.02), (x0 + 0.36 + 1.4 * a, RY0 + 0.09 + 1.4 * b, top + 0.165 - 0.01 * i)], 0.0055, c, segments=6)
    join_prefix("Pencil_Mug")
    # a cup of tea gone cold on its saucer, and Thomas
    tx, ty = x0 + 0.11, dy + 0.60
    make_lathe("Tea_Cup_Saucer", (tx, ty, top), [(0.0, 0.0), (0.045, 0.0), (0.078, 0.014), (0.076, 0.018), (0.040, 0.008), (0.0, 0.008)], (0.92, 0.90, 0.86, 1.0), segments=18)
    make_lathe("Tea_Cup_Body", (tx, ty, top + 0.008), [(0.0, 0.0), (0.024, 0.0), (0.036, 0.022), (0.043, 0.066), (0.039, 0.066), (0.033, 0.050), (0.0, 0.050)], (0.92, 0.90, 0.86, 1.0), segments=18)
    make_cyl("Tea_Cup_Tea", (tx, ty, top + 0.060), 0.035, 0.004, (0.34, 0.20, 0.10, 1.0), segments=16)
    make_tube("Tea_Cup_Handle", [(tx - 0.018, ty + 0.036, top + 0.062), (tx - 0.030, ty + 0.062, top + 0.056), (tx - 0.028, ty + 0.058, top + 0.030), (tx - 0.015, ty + 0.030, top + 0.026)], 0.006, (0.92, 0.90, 0.86, 1.0), segments=6)
    join_prefix("Tea_Cup")
    # (2026-11-09) the photo south of the lamp, standing ON the desk (it
    # leaned on the lamp's base before; alone it hung 2 cm up), the lamp at
    # the desk's north end: at dy + 0.58 the lamp's base stood 9 cm in front of Thomas and hid
    # three quarters of him from the chair
    make_box("Thomas_Photo", (RX - 0.05, dy + 0.48, top + 0.09), (0.03, 0.14, 0.18), (0.62, 0.50, 0.34, 1.0))
    make_box("Thomas_Photo_Print", (RX - 0.066, dy + 0.48, top + 0.09), (0.002, 0.10, 0.14), (0.42, 0.40, 0.38, 1.0))
    # the desk lamp (the light the window shows the street)
    make_lamp("Desk_Lamp", x0 + 0.39, dy + 0.67, base_z=top, h=0.42, shade_col=(0.86, 0.74, 0.46, 1.0)); join_prefix("Desk_Lamp")
    # the coax: up the wall off the transceiver's back, along the wall to the
    # corner, over the stool and out under the raised sash; clipped all the way
    wall = RX - 0.012
    run = [(RX - 0.068, ry, top + 0.12), (RX - 0.068, ry, 0.985), (wall, ry - 0.01, 1.025), (wall, ry - 0.04, 1.03), (wall, 1.0, 1.03), (wall, SF + 0.06, 1.03), (EF - 0.045, SF + 0.018, 1.02), (EF - 0.075, SF + 0.016, 0.975),
                           (1.93, SF + 0.05, 0.966), (1.90, SF - 0.03, 0.968), (1.90, SF - 0.24, 0.968), (1.90, SF - 0.30, 0.94), (1.90, SF - 0.305, 0.30)]
    for i, (a, b) in enumerate(zip(run, run[1:])):                          # a length at a time, each run a little into the next
        k = 0.006 / max(0.02, math.dist(a, b)); make_tube(f"Coax_{i}", [tuple(p - (q - p) * k for p, q in zip(a, b)), tuple(q + (q - p) * k for p, q in zip(a, b))], 0.0125, COL_BAKELITE, segments=8)
    for i, y in enumerate((0.32, 0.62, 0.92, 1.22)):
        bx(f"Coax_Clip_{i}", wall - 0.020, RX, y - 0.012, y + 0.012, 1.012, 1.048, (0.80, 0.78, 0.70, 1.0), chamfer=0.0)
    join_prefix("Coax")
    # her chair at the desk, FACING the radio (2026-12-24: its yaw had the
    # sitter's back to the desk — make_chair's sitter looks along local +y)
    make_chair("Radio_Chair", x0 - 0.30, dy, yaw=-1.5708, wood=COL_WOOD_DK)
    make_soft_box("Radio_Chair_Cushion", (x0 - 0.29, dy, 0.468), (0.38, 0.38, 0.05), (0.56, 0.36, 0.30, 1.0), round=0.35, puff=0.2); join_prefix("Radio_Chair")
    # QSL cards above the desk on a cork board in a frame, each on its pin
    y0, y1, z0, z1 = dy - 0.56, dy + 0.56, 1.30, 1.93
    bx("QSL_Board_Cork", RX - 0.020, RX, y0, y1, z0, z1, (0.62, 0.47, 0.31, 1.0), chamfer=0.0)
    for nm, q in (("a", (y0 - 0.02, y1 + 0.02, z1 - 0.01, z1 + 0.025)), ("b", (y0 - 0.02, y1 + 0.02, z0 - 0.025, z0 + 0.01)), ("c", (y0 - 0.02, y0 + 0.012, z0 + 0.01, z1 - 0.01)), ("d", (y1 - 0.012, y1 + 0.02, z0 + 0.01, z1 - 0.01))):
        bx(f"QSL_Board_{nm}", RX - 0.034, RX, *q, COL_WOOD, chamfer=0.0)
    join_prefix("QSL_Board")
    cols = ((0.80, 0.32, 0.26, 1.0), (0.30, 0.48, 0.70, 1.0), (0.90, 0.78, 0.38, 1.0), (0.42, 0.60, 0.42, 1.0), (0.36, 0.34, 0.40, 1.0), (0.74, 0.52, 0.32, 1.0))
    rnd = random.Random(1776); i = 0
    for r, cz in enumerate((1.795, 1.615, 1.430)):
        for q in range(6 if r != 1 else 5):
            cy = y0 + 0.105 + q * (0.182 if r != 1 else 0.222) + rnd.uniform(-0.012, 0.012); zz = cz + rnd.uniform(-0.014, 0.014); t = rnd.uniform(-0.10, 0.10); c = cols[(i * 5 + r) % 6]
            make_rot_box(f"QSL_Card_{i}_a", (RX - 0.0235, cy, zz), (0.007, 0.146, 0.096), PAPER, roll=t); make_rot_box(f"QSL_Card_{i}_b", (RX - 0.0275, cy + 0.012 * (1 if i % 2 else -1), zz + 0.010), (0.003, 0.100, 0.058), c, roll=t)
            make_rot_box(f"QSL_Card_{i}_c", (RX - 0.0275, cy, zz - 0.034), (0.003, 0.110, 0.008), (0.40, 0.38, 0.36, 1.0), roll=t); make_cyl(f"QSL_Card_{i}_d", (RX - 0.032, cy, zz + 0.041), 0.008, 0.014, (0.86, 0.24, 0.18, 1.0), axis='X', segments=8); i += 1
    join_prefix("QSL_Card")
    # a wastebasket under the window's near end
    make_lathe("Wastebasket", (0.36, 0.34, 0.0), [(0.0, 0.0), (0.105, 0.0), (0.135, 0.30), (0.145, 0.31), (0.145, 0.33), (0.128, 0.33), (0.098, 0.02), (0.0, 0.02)], (0.50, 0.38, 0.24, 1.0), segments=16)
    for i, (a, b, c) in enumerate(((0.03, 0.02, 0.15), (-0.04, -0.02, 0.14), (0.0, -0.04, 0.20))):
        make_blob(f"Wastebasket_Paper_{i}", (0.36 + a, 0.34 + b, c), 0.055, PAPER, noise=0.30, seed=60 + i, squash=0.9)
    join_named("Wastebasket", ["Wastebasket"] + [f"Wastebasket_Paper_{i}" for i in range(3)])


# ── the bed and the rest of the room ───────────────────────────────

BX, BY = 1.35, 3.78                                  # the bed's middle; its head to the north wall


def _over_bed(off, drop, half=0.648, top=0.552):
    """where a cover lies: s is measured across the cloth from the bed's middle line"""
    r = 0.05; flatpart = half - r
    def P(s, y):
        a = abs(s); sg = 1 if s >= 0 else -1; k = r + off
        if a <= flatpart: x, z = a, top + off + 0.022 * (1 - (a / half) ** 2)
        elif a <= flatpart + k * math.pi / 2:
            t = (a - flatpart) / k; x = flatpart + k * math.sin(t); z = top - r + k * math.cos(t) + 0.004
        else:
            d = a - flatpart - k * math.pi / 2; x = flatpart + k + (0.034 + 0.014 * math.sin(y * 11.0 + off * 60)) * min(1.0, d / 0.09); z = top - r - d
        return (BX + sg * x, y, z)
    return P, flatpart + (r + off) * math.pi / 2 + drop


def build_bedroom():
    """The bed (its foot toward the desk, where Maya sits on its edge), the
    nightstand and its lamp, the dresser and its mirror, a rug."""
    w, d = 1.40, 2.00; hw, hd = w / 2, d / 2; wood = (0.44, 0.30, 0.19, 1.0)
    post = lambda h: [(0.030, 0.0), (0.036, 0.03), (0.026, 0.08), (0.040, 0.16), (0.040, 0.36), (0.026, 0.41), (0.036, 0.47), (0.030, h - 0.16), (0.038, h - 0.12), (0.022, h - 0.085), (0.040, h - 0.045), (0.030, h - 0.012), (0.0, h)]
    for i, (u, v, h) in enumerate(((-1, -1, 0.80), (1, -1, 0.80), (-1, 1, 1.16), (1, 1, 1.16))):
        make_lathe(f"Bed_Leg_{i}", (BX + u * (hw - 0.03), BY + v * (hd - 0.01), 0.0), post(h), wood, segments=12)
    for nm, y, zb, zs, za, t in (("Headboard", BY + hd - 0.01, 0.30, 0.86, 1.16, 0.036), ("Footboard", BY - hd + 0.01, 0.20, 0.50, 0.64, 0.036)):
        n = 12; pts = [(-hw + 0.05, zb), (hw - 0.05, zb)] + [((hw - 0.05) * math.cos(math.pi * i / n), zs + (za - zs) * math.sin(math.pi * i / n) ** 0.8) for i in range(n + 1)]
        make_prism(f"Bed_{nm}", (BX, y, 0.0), pts, t, wood, axis="Y")
        for k in range(4):                                                      # raised panels both sides
            u = -0.465 + k * 0.31; lim = zs + (za - zs) * math.sin(math.acos(max(-1, min(1, (abs(u) + 0.12) / (hw - 0.05))))) ** 0.8 - 0.07
            for s in (-1, 1): bx(f"Bed_{nm}_Panel_{k}{s}", BX + u - 0.12, BX + u + 0.12, y + s * t / 2 - 0.004, y + s * t / 2 + 0.010 * s, zb + 0.10 if nm == "Footboard" else 0.60, lim, shade(wood, 1.16), chamfer=0.0)
    for s in (-1, 1):
        bx(f"Bed_Rail_{s:+d}", BX + s * (hw - 0.03) - 0.018, BX + s * (hw - 0.03) + 0.018, BY - hd + 0.02, BY + hd - 0.02, 0.17, 0.35, wood)
    join_prefix("Bed")
    bx("Bed_Deck", BX - hw + 0.05, BX + hw - 0.05, BY - hd + 0.03, BY + hd - 0.03, 0.20, 0.35, (0.70, 0.66, 0.58, 1.0), chamfer=0.0)          # the box spring in the rails
    make_soft_box("Bed_Mattress", (BX, BY, 0.450), (1.27, 1.90, 0.20), (0.90, 0.88, 0.82, 1.0), round=0.16, segments=24)
    sheet = (0.90, 0.88, 0.82, 1.0)
    P, L = _over_bed(0.004, 0.10); _cloth("Bed_Sheet", P, [-L + 2 * L * i / 20 for i in range(21)], [BY + 0.12 + 0.80 * i / 6 for i in range(7)], lambda i, j: shade(sheet, 0.98 if (i + j) % 2 else 1.0), thick=0.010)
    # the quilt: eleven patches across and six up, pieced in squares and four-patches with a cream sash
    cols = ((0.66, 0.30, 0.32, 1.0), (0.40, 0.50, 0.60, 1.0), (0.80, 0.60, 0.36, 1.0), (0.52, 0.60, 0.42, 1.0), (0.56, 0.40, 0.50, 1.0), (0.34, 0.40, 0.46, 1.0)); sash = (0.86, 0.80, 0.66, 1.0)
    P, L = _over_bed(0.030, 0.34); cell = 2 * L / 11; cuts = (0.0, 0.17, 0.585); y0 = BY - 0.950; ny = 6; cy = 1.12 / ny
    def patch(i, j):
        if i % 3 == 0 or j % 3 == 0: return sash
        a, b = i // 3, j // 3; c = cols[(a * 5 + b * 3 + (a * b) % 4) % 6]
        if (a + b) % 2 == 0: return c
        return c if (i % 3 + j % 3) % 2 == 0 else shade(cols[(a + b * 2 + 1) % 6], 1.12)
    _cloth("Bed_Quilt", P, _steps(cell, 11, cuts, -L), _steps(cy, ny, cuts, y0), patch)
    # its head end turned back, the sheet folded over it; a wool blanket across the foot
    P, L = _over_bed(0.054, 0.26); turn = (sash, (0.92, 0.90, 0.84, 1.0), (0.92, 0.90, 0.84, 1.0), (0.66, 0.30, 0.32, 1.0), (0.92, 0.90, 0.84, 1.0))
    _cloth("Bed_Quilt_Fold", P, [-L + 2 * L * i / 24 for i in range(25)], [BY + 0.11 + q for q in (0.0, 0.05, 0.12, 0.21, 0.235, 0.27)], lambda i, j: turn[j])
    P, L = _over_bed(0.056, 0.20); wool = ((0.24, 0.36, 0.38, 1.0), (0.78, 0.70, 0.54, 1.0), (0.24, 0.36, 0.38, 1.0), (0.24, 0.36, 0.38, 1.0), (0.24, 0.36, 0.38, 1.0), (0.78, 0.70, 0.54, 1.0), (0.24, 0.36, 0.38, 1.0))
    _cloth("Bed_Throw", P, [-L + 2 * L * i / 24 for i in range(25)], [BY - 0.80 + q for q in (0.0, 0.05, 0.08, 0.17, 0.26, 0.35, 0.38, 0.43)], lambda i, j: wool[j], thick=0.026)
    for pi, (u, yw) in enumerate(((-0.33, 0.06), (0.33, -0.05))):
        make_soft_box(f"Bed_Pillow_{pi}", (BX + u, BY + 0.665, 0.640), (0.60, 0.42, 0.15), (0.92, 0.90, 0.85, 1.0), yaw=yw, round=0.42, puff=0.32, rings=12, segments=20)
    # ── the nightstand, its lamp, what she takes off last ──
    nx, ny_ = 0.30, 4.62
    make_table("Nightstand", nx, ny_, w=0.46, d=0.40, h=0.60, wood=COL_WOOD)
    make_chamfer_box("Nightstand_Drawer", (nx, ny_ - 0.150, 0.505), (0.36, 0.03, 0.10), shade(COL_WOOD, 1.12), chamfer=0.008); make_blob("Nightstand_Pull", (nx, ny_ - 0.178, 0.505), 0.017, BRASS, noise=0.0, squash=1.0, rings=6, segments=10)
    join_prefix("Nightstand")
    make_lamp("Bedside_Lamp", nx, ny_ + 0.02, base_z=0.60, h=0.48); join_prefix("Bedside_Lamp")
    make_chamfer_box("Nightstand_Book", (0.165, 4.56, 0.617), (0.15, 0.21, 0.034), (0.30, 0.40, 0.52, 1.0), chamfer=0.004)
    make_lathe("Nightstand_Water", (0.45, 4.70, 0.60), [(0.0, 0.0), (0.030, 0.0), (0.036, 0.11), (0.0, 0.11)], (0.70, 0.78, 0.82, 0.6), segments=12)
    gx, gy, gz = 0.165, 4.555, 0.640                                        # her glasses on the book
    for e in (-1, 1):
        make_tube(f"Reading_Glasses_Rim_{e}", [(gx + e * 0.030 + 0.021 * math.cos(math.tau * i / 10), gy + 0.019 * math.sin(math.tau * i / 10), gz) for i in range(11)], 0.0045, (0.28, 0.20, 0.15, 1.0), segments=5)
        make_tube(f"Reading_Glasses_Arm_{e}", [(gx + e * 0.050, gy, gz), (gx + e * 0.052, gy + 0.03, gz), (gx + e * 0.040, gy + 0.10, gz)], 0.0045, (0.28, 0.20, 0.15, 1.0), segments=5)
    make_tube("Reading_Glasses_Bridge", [(gx - 0.010, gy, gz), (gx, gy + 0.006, gz + 0.002), (gx + 0.010, gy, gz)], 0.0045, (0.28, 0.20, 0.15, 1.0), segments=5); join_prefix("Reading_Glasses")
    make_tube("Cane_Shaft", [(0.560, 4.36, 0.02), (0.552, 4.40, 0.70), (0.548, 4.42, 0.84), (0.546, 4.45, 0.885), (0.545, 4.49, 0.900), (0.545, 4.53, 0.888), (0.546, 4.555, 0.855)], 0.0135, COL_WOOD_DK, segments=8)
    make_cyl("Cane_Tip", (0.56, 4.36, 0.018), 0.018, 0.036, (0.10, 0.10, 0.10, 1.0), segments=8); join_prefix("Cane")
    for e in (-1, 1):                                                        # the slippers: a sole, a quilted toe
        make_soft_box(f"Slipper_{e:+d}_a", (0.42 + e * 0.065, 3.52 + 0.02 * e, 0.013), (0.095, 0.255, 0.026), (0.74, 0.64, 0.56, 1.0), yaw=0.06 * e, round=0.45, rings=6, segments=14)
        make_soft_box(f"Slipper_{e:+d}_b", (0.42 + e * 0.065, 3.46 + 0.02 * e, 0.040), (0.100, 0.135, 0.056), (0.56, 0.42, 0.52, 1.0), yaw=0.06 * e, round=0.55, rings=8, segments=14)
    join_prefix("Slipper")
    # ── the rug: braided, an oval of ten bands ──
    cxr, cyr = 0.02, 2.40; band = ((0.44, 0.28, 0.27, 1.0), (0.62, 0.46, 0.38, 1.0), (0.32, 0.34, 0.38, 1.0), (0.66, 0.56, 0.42, 1.0), (0.44, 0.28, 0.27, 1.0), (0.50, 0.42, 0.40, 1.0)); n = 40; V, F, C = [(cxr, cyr, 0.014)], [], []
    rad = [(1.24 * k / 10 + (0.0 if k else 0.0), 0.86 * k / 10) for k in range(1, 11)]
    for a, b in rad: V += [(cxr + a * math.cos(math.tau * i / n), cyr + b * math.sin(math.tau * i / n), 0.014) for i in range(n)]
    V += [(cxr + 1.255 * math.cos(math.tau * i / n), cyr + 0.875 * math.sin(math.tau * i / n), 0.0) for i in range(n)]
    for i in range(n): F.append([0, 1 + i, 1 + (i + 1) % n]); C.append(band[0])
    for k in range(10):
        for i in range(n): p, q = 1 + k * n, 1 + (k + 1) * n; F.append([p + i, q + i, q + (i + 1) % n, p + (i + 1) % n]); C.append(shade(band[(k + 1) % 6] if k < 9 else band[0], 1.0 if i % 2 else 0.93))
    _paint("Rug", V, F, C)


def build_west_wall():
    """The dresser and its mirror, the low bookcase, the fern."""
    x0, x1, yc = WF + 0.016, WF + 0.50, 2.94; y0, y1 = yc - 0.65, yc + 0.65; wd, dk = (0.42, 0.29, 0.19, 1.0), (0.34, 0.23, 0.15, 1.0)
    bx("Dresser_Carcass", x0, x1, y0, y1, 0.10, 0.93, dk); make_chamfer_box("Dresser_Top", ((x0 + x1) / 2 + 0.012, yc, 0.945), (x1 - x0 + 0.03, 1.36, 0.034), wd, chamfer=0.010)
    bx("Dresser_Moulding", x0, x1 + 0.014, y0 - 0.014, y1 + 0.014, 0.905, 0.930, wd); bx("Dresser_Plinth", x0, x1 + 0.012, y0 - 0.012, y1 + 0.012, 0.085, 0.135, wd)
    for i, (px, py) in enumerate(((x0 + 0.04, y0 + 0.04), (x1 - 0.03, y0 + 0.04), (x0 + 0.04, y1 - 0.04), (x1 - 0.03, y1 - 0.04))):
        make_lathe(f"Dresser_Foot_{i}", (px, py, 0.0), [(0.0, 0.0), (0.026, 0.0), (0.042, 0.04), (0.036, 0.075), (0.036, 0.09), (0.0, 0.09)], dk, segments=12)
    k = 0
    for za, zb, spans in ((0.74, 0.895, ((y0 + 0.03, yc - 0.012), (yc + 0.012, y1 - 0.03))), (0.445, 0.720, ((y0 + 0.03, y1 - 0.03),)), (0.150, 0.425, ((y0 + 0.03, y1 - 0.03),))):
        for a, b in spans:
            make_chamfer_box(f"Dresser_Drawer_{k}", (x1 + 0.008, (a + b) / 2, (za + zb) / 2), (0.026, b - a, zb - za), wd, chamfer=0.008)
            bx(f"Dresser_Drawer_{k}_Field", x1 + 0.019, x1 + 0.026, a + 0.035, b - 0.035, za + 0.032, zb - 0.032, shade(wd, 1.14), chamfer=0.0)
            for q, u in enumerate(((a + b) / 2 - (b - a) * 0.27, (a + b) / 2 + (b - a) * 0.27)):
                z = (za + zb) / 2 + 0.012; bx(f"Dresser_Pull_{k}{q}_Plate", x1 + 0.024, x1 + 0.030, u - 0.055, u + 0.055, z - 0.014, z + 0.016, BRASS, chamfer=0.0)
                make_tube(f"Dresser_Pull_{k}{q}", [(x1 + 0.028, u - 0.042, z), (x1 + 0.046, u - 0.040, z - 0.014), (x1 + 0.048, u, z - 0.022), (x1 + 0.046, u + 0.040, z - 0.014), (x1 + 0.028, u + 0.042, z)], 0.0065, BRASS, segments=6)
            k += 1
    join_prefix("Dresser")
    # the mirror on its two uprights, rooted in the dresser's back; dim old glass
    mx = WF + 0.075; my0, my1, mz0, mz1 = yc - 0.42, yc + 0.42, 1.03, 1.80
    for e, y in ((-1, my0 - 0.035), (1, my1 + 0.035)):
        bx(f"Dresser_Mirror_Upright_{e:+d}", mx - 0.03, mx + 0.012, y - 0.022, y + 0.022, 0.95, 1.62, dk); make_blob(f"Dresser_Mirror_Finial_{e:+d}", (mx - 0.009, y, 1.645), 0.030, dk, noise=0.0, squash=1.1, rings=6, segments=10)
    arch = [(yc + 0.46 * math.cos(math.pi * i / 12), mz1 + 0.02 + 0.13 * math.sin(math.pi * i / 12)) for i in range(13)]
    make_prism("Dresser_Mirror_Head", (mx, 0, 0), [(my0 - 0.04, mz1 - 0.045)] + [(my1 + 0.04, mz1 - 0.045)] + arch, 0.046, wd, axis="X")
    bx("Dresser_Mirror_Foot", mx - 0.023, mx + 0.023, my0 - 0.04, my1 + 0.04, mz0 - 0.045, mz0 + 0.010, wd)
    for e, y in ((-1, my0 - 0.015), (1, my1 + 0.015)): bx(f"Dresser_Mirror_Stile_{e:+d}", mx - 0.023, mx + 0.023, y - 0.025, y + 0.025, mz0, mz1 - 0.04, wd)
    join_prefix("Dresser_Mirror")
    bx("Dresser_Mirror_Glass", mx - 0.015, mx + 0.010, my0, my1, mz0, mz1 - 0.04, (0.38, 0.35, 0.31, 1.0), chamfer=0.0)
    # what she has tucked into its frame, and a scarf over the near upright: the old glass is not left a blank pane
    for k, (y, z, w, h, t) in enumerate(((my0 + 0.050, 1.60, 0.085, 0.120, 0.06), (my0 + 0.062, 1.44, 0.120, 0.085, -0.05), (my1 - 0.052, 1.52, 0.090, 0.125, -0.07), (my1 - 0.070, 1.13, 0.130, 0.090, 0.04))):
        make_rot_box(f"Dresser_Mirror_Card_{k}a", (mx + 0.028, y, z), (0.008, w, h), PAPER, roll=t); make_rot_box(f"Dresser_Mirror_Card_{k}b", (mx + 0.0325, y, z + 0.004), (0.003, w - 0.018, h - 0.026), (GREYS[0], SEPIA[0], GREYS[1], SEPIA[1])[k], roll=t)
        make_rot_box(f"Dresser_Mirror_Card_{k}c", (mx + 0.0345, y, z - h * 0.12), (0.003, w * 0.34, h * 0.42), (GREYS[2], SEPIA[2], GREYS[0], SEPIA[0])[k], roll=t)
    join_prefix("Dresser_Mirror_Card")
    sy = my0 - 0.035; silk = ((0.56, 0.24, 0.28, 1.0), (0.80, 0.66, 0.50, 1.0), (0.56, 0.24, 0.28, 1.0), (0.42, 0.18, 0.24, 1.0))
    _cloth("Dresser_Mirror_Scarf", lambda a, v: (mx + 0.030 + 0.014 * math.cos(a * 60.0) * min(1.0, v * 3), sy + a * (0.45 + 0.75 * v), 1.640 - 0.52 * v), [-0.085 + 0.17 * i / 8 for i in range(9)], [1.0, 0.86, 0.80, 0.55, 0.30, 0.12, 0.0], lambda i, j: silk[1] if j == 1 else silk[3] if i % 3 == 0 else silk[0], thick=0.014)
    # on its top: the runner, the jewellery box, two bottles, a brush, three frames with Thomas in the middle
    tz = 0.962; tx = WF + 0.29
    _cloth("Dresser_Runner", lambda s, v: (tx + s, v, tz + 0.006), [-0.17, -0.155, 0.0, 0.155, 0.17], [yc - 0.60, yc - 0.585, yc - 0.3, yc, yc + 0.3, yc + 0.585, yc + 0.60], lambda i, j: (0.72, 0.66, 0.52, 1.0) if i in (0, 3) or j in (0, 5) else (0.92, 0.90, 0.84, 1.0), thick=0.005)
    tz += 0.006
    make_chamfer_box("Jewelry_Box_a", (tx - 0.02, yc - 0.44, tz + 0.040), (0.17, 0.22, 0.080), (0.46, 0.25, 0.20, 1.0), chamfer=0.008); make_chamfer_box("Jewelry_Box_b", (tx - 0.02, yc - 0.44, tz + 0.094), (0.18, 0.23, 0.030), (0.52, 0.29, 0.23, 1.0), chamfer=0.010)
    make_cyl("Jewelry_Box_c", (tx + 0.072, yc - 0.44, tz + 0.074), 0.010, 0.010, BRASS, axis='X', segments=8); join_prefix("Jewelry_Box")
    for bi, (y, h, col) in enumerate(((yc - 0.24, 0.13, (0.74, 0.56, 0.42, 1.0)), (yc - 0.15, 0.10, (0.46, 0.54, 0.66, 1.0)))):
        make_lathe(f"Dresser_Bottle_{bi}", (tx + 0.03, y, tz), [(0.0, 0.0), (0.026, 0.0), (0.034, 0.02), (0.032, h * 0.55), (0.011, h * 0.72), (0.011, h * 0.80), (0.018, h * 0.82), (0.016, h), (0.0, h)], col, segments=12)
    make_soft_box("Hairbrush_a", (tx + 0.09, yc - 0.02, tz + 0.014), (0.060, 0.105, 0.026), COL_WOOD_DK, yaw=0.3, round=0.5, rings=6, segments=12); make_tube("Hairbrush_b", [(tx + 0.077, yc + 0.03, tz + 0.013), (tx + 0.050, yc + 0.12, tz + 0.011)], 0.010, COL_WOOD_DK); join_prefix("Hairbrush")
    for fi, (fy, fh, c) in enumerate(((yc + 0.15, 0.20, wd), (yc + 0.33, 0.26, BRASS), (yc + 0.50, 0.18, wd))):
        nm = f"Dresser_Frame_{fi}"; yw = (-0.10, 0.0, 0.12)[fi]; fw = fh * 0.76; ox = tx - 0.02
        def F(k, d, u, z, sz, c, **kw): make_rot_box(f"{nm}_{k}", (ox + d * math.cos(yw) - u * math.sin(yw), fy + d * math.sin(yw) + u * math.cos(yw), tz + z), sz, c, yaw=yw, **kw)
        F("a", 0, 0, fh / 2, (0.018, fw, fh), c); F("b", 0.0095, 0, fh / 2, (0.004, fw - 0.040, fh - 0.040), PAPER); F("c", 0.0115, 0, fh / 2, (0.004, fw - 0.064, fh - 0.064), GREYS[0])
        F("d", 0.0130, 0, 0.032 + fh * 0.12, (0.004, fw * 0.46, fh * 0.24), GREYS[2]); F("e", 0.0138, 0, fh * 0.52, (0.004, fw * 0.22, fh * 0.22), GREYS[2]); F("g", 0.0145, 0, fh * 0.50, (0.004, fw * 0.15, fh * 0.16), shade(GREYS[0], 1.3)); F("f", -0.034, 0, fh * 0.30, (0.012, 0.03, fh * 0.60), dk, pitch=0.18)
        join_prefix(nm)
    # ── the low bookcase north of the dresser ──
    by0, by1 = 3.76, 4.40; bx0 = WF + 0.015; rnd = random.Random(8); d = 0.29
    bx("Bookshelf_Back", bx0, bx0 + 0.02, by0, by1, 0.0, 1.10, COL_WOOD_DK)
    for e, y in ((-1, by0), (1, by1 - 0.024)): bx(f"Bookshelf_Side_{e:+d}", bx0, bx0 + d, y, y + 0.024, 0.0, 1.10, COL_WOOD)
    make_chamfer_box("Bookshelf_Top", (bx0 + d / 2 + 0.006, (by0 + by1) / 2, 1.112), (d + 0.03, by1 - by0 + 0.05, 0.028), COL_WOOD, chamfer=0.008); bx("Bookshelf_Kick", bx0, bx0 + d - 0.02, by0, by1, 0.0, 0.07, COL_WOOD_DK)
    tones = ((0.46, 0.22, 0.20, 1.0), (0.22, 0.30, 0.42, 1.0), (0.68, 0.60, 0.44, 1.0), (0.30, 0.40, 0.30, 1.0), (0.58, 0.40, 0.24, 1.0), (0.36, 0.28, 0.40, 1.0))
    for si, sz in enumerate((0.07, 0.42, 0.76)):
        bx(f"Bookshelf_Shelf_{si}", bx0 + 0.02, bx0 + d - 0.006, by0 + 0.024, by1 - 0.024, sz, sz + 0.022, COL_WOOD); y = by0 + 0.034; bi = 0
        while y < by1 - 0.10:
            t = rnd.uniform(0.028, 0.055); h = rnd.uniform(0.19, 0.29); dd = rnd.uniform(0.15, 0.21)
            bx(f"Bookshelf_Book_{si}{bi}", bx0 + 0.03, bx0 + 0.03 + dd, y, y + t - 0.003, sz + 0.022, sz + 0.022 + h, tones[(bi * 5 + si * 2) % 6], chamfer=0.003); y += t; bi += 1
    join_prefix("Bookshelf")
    make_lathe("Shelf_Basket", (bx0 + 0.15, by0 + 0.20, 1.126), [(0.0, 0.0), (0.085, 0.0), (0.110, 0.09), (0.118, 0.10), (0.108, 0.105), (0.080, 0.02), (0.0, 0.02)], (0.62, 0.48, 0.30, 1.0), segments=16)
    for i, c in enumerate(((0.60, 0.34, 0.36, 1.0), (0.36, 0.46, 0.52, 1.0), (0.80, 0.72, 0.54, 1.0))): make_blob(f"Shelf_Basket_Wool_{i}", (bx0 + 0.15 + 0.045 * math.cos(i * 2.1), by0 + 0.20 + 0.045 * math.sin(i * 2.1), 1.195), 0.048, c, noise=0.05, seed=i, squash=1.0, rings=7, segments=12)
    join_named("Shelf_Basket", ["Shelf_Basket"] + [f"Shelf_Basket_Wool_{i}" for i in range(3)])
    cy, cz = 4.09, 1.68                                                    # the wall calendar: a picture over a month's squares
    flat("Calendar_Back", "W", WF, cy - 0.16, cy + 0.16, 0.0, 0.010, cz - 0.24, cz + 0.24, (0.90, 0.87, 0.78, 1.0), chamfer=0.0); flat("Calendar_Sky", "W", WF, cy - 0.145, cy + 0.145, 0.0, 0.013, cz + 0.09, cz + 0.225, (0.52, 0.60, 0.64, 1.0), chamfer=0.0)
    flat("Calendar_Field", "W", WF, cy - 0.145, cy + 0.145, 0.0, 0.013, cz + 0.015, cz + 0.09, (0.58, 0.56, 0.36, 1.0), chamfer=0.0); flat("Calendar_Wire", "W", WF, cy - 0.15, cy + 0.15, 0.0, 0.018, cz - 0.004, cz + 0.008, (0.40, 0.38, 0.35, 1.0), chamfer=0.0)
    for r in range(5):
        for q in range(7): flat(f"Calendar_Day_{r}{q}", "W", WF, cy - 0.142 + q * 0.041, cy - 0.106 + q * 0.041, 0.0, 0.0125, cz - 0.222 + r * 0.041, cz - 0.186 + r * 0.041, (0.80, 0.76, 0.66, 1.0) if (r, q) != (1, 1) else (0.72, 0.36, 0.28, 1.0), chamfer=0.0)
    join_prefix("Calendar")
    plant("Plant", WF + 0.33, NF - 0.24, h=0.86, r=0.24, leaf=(0.26, 0.42, 0.22, 1.0), seed=4); join_prefix("Plant")


CLC, CLW, CLH = -1.55, 1.60, 2.05                     # the closet in the north wall: centre, width, height


def build_north_east():
    """The closet's four folding leaves, the hamper, the pictures over the bed and on the east wall, the clock."""
    col = (0.82, 0.78, 0.68, 1.0); a = CLC - CLW / 2; parts = []
    def f(nm, u0, u1, d0, d1, z0, z1, c):
        flat(f"Closet_{nm}", "N", NF, u0, u1, d0, d1, z0, z1, c, chamfer=0.0)
    f("Gap", a, a + CLW, 0.0, 0.004, 0.0, CLH, (0.20, 0.16, 0.12, 1.0))
    for k in range(4):
        u0, u1 = a + k * CLW / 4 + 0.006, a + (k + 1) * CLW / 4 - 0.006; f(f"DoorLeaf_{k}", u0, u1, 0.0, 0.034, 0.02, CLH - 0.01, col)
        for r, (z0, z1) in enumerate(((0.16, 0.92), (1.06, 1.92))): f(f"P{k}{r}", u0 + 0.06, u1 - 0.06, 0.0, 0.041, z0, z1, shade(col, 0.74)); f(f"Q{k}{r}", u0 + 0.09, u1 - 0.09, 0.0, 0.050, z0 + 0.03, z1 - 0.03, shade(col, 1.05))
    for k, u in enumerate((CLC - CLW / 4 + 0.045, CLC + CLW / 4 - 0.045)): make_cyl(f"Closet_KnobStem_{k}", (u, NF - 0.040, 0.99), 0.010, 0.030, BRASS, axis="Y", segments=8); make_blob(f"Closet_Knob_{k}", (u, NF - 0.062, 0.99), 0.024, BRASS, noise=0.0, squash=1.0, rings=6, segments=10)
    f("CL", a - 0.085, a, 0, 0.028, 0, CLH + 0.09, TRIM); f("CR", a + CLW, a + CLW + 0.085, 0, 0.028, 0, CLH + 0.09, TRIM); f("CT", a, a + CLW, 0, 0.028, CLH, CLH + 0.09, TRIM); f("CH", a - 0.105, a + CLW + 0.105, 0, 0.040, CLH + 0.09, CLH + 0.125, TRIM)
    join_prefix("Closet")
    hx, hy = -0.36, 4.60
    make_lathe("Hamper", (hx, hy, 0.0), [(0.0, 0.0), (0.175, 0.0), (0.185, 0.02), (0.182, 0.13), (0.192, 0.15), (0.190, 0.27), (0.200, 0.29), (0.198, 0.41), (0.208, 0.43), (0.206, 0.54), (0.222, 0.56), (0.222, 0.60), (0.20, 0.63), (0.05, 0.655), (0.05, 0.675), (0.0, 0.68)], (0.62, 0.49, 0.31, 1.0), segments=20)
    # ── the family over the bed (the roster lays art on these: names and places stay) ──
    for fi, (fx, fz, fw, fh) in enumerate(((0.95, 1.62, 0.30, 0.38), (1.40, 1.72, 0.40, 0.30), (1.85, 1.58, 0.26, 0.34), (1.40, 1.42, 0.22, 0.16))):
        make_box(f"Wall_Photo_{fi}", (fx, NF - 0.015, fz), (fw, 0.03, fh), COL_WOOD_DK)
        make_box(f"Wall_Photo_{fi}_Print", (fx, NF - 0.031, fz), (fw - 0.06, 0.002, fh - 0.06),
                 ((0.56, 0.50, 0.44, 1.0), (0.46, 0.44, 0.42, 1.0), (0.60, 0.54, 0.46, 1.0), (0.52, 0.48, 0.44, 1.0))[fi])
        # figures in the print's own mesh (the roster hides it by this name when the real picture is there)
        nm = f"Wall_Photo_{fi}_Print"; parts = [nm]; w, h = fw - 0.06, fh - 0.06; tone = SEPIA if fi != 1 else GREYS
        for k, (u, v, r) in enumerate({0: ((-0.18, 0.10, 0.13), (0.16, 0.16, 0.13)), 2: ((0.0, 0.08, 0.20),), 3: ((-0.14, 0.02, 0.13), (0.14, 0.14, 0.15))}.get(fi, ())):
            r *= w; cx, cz = fx + u * w, fz + v * h; bx(f"{nm}{k}a", cx - 1.45 * r, cx + 1.45 * r, NF - 0.0335, NF - 0.031, fz - h / 2, cz - 1.0 * r, tone[2 if k else 1], chamfer=0.0)
            make_cyl(f"{nm}{k}b", (cx, NF - 0.0328, cz - 0.05 * r), 1.18 * r, 0.004, tone[2], axis='Y', segments=14); make_cyl(f"{nm}{k}c", (cx, NF - 0.0334, cz - 0.12 * r), 0.92 * r, 0.005, shade(tone[0], 1.3), axis='Y', segments=14); parts += [f"{nm}{k}a", f"{nm}{k}b", f"{nm}{k}c"]
        if fi == 1:                                             # a river, its far bank, a boat with two stacks
            for k, (a, b, c, d, t) in enumerate(((-0.5, 0.5, -0.5, -0.12, 1), (-0.5, 0.5, -0.12, 0.02, 2), (-0.28, 0.24, -0.20, 0.04, 0), (-0.10, -0.05, 0.04, 0.22, 2), (0.05, 0.10, 0.04, 0.22, 2))):
                bx(f"{nm}{k}", fx + a * w, fx + b * w, NF - 0.0325 - 0.0006 * k, NF - 0.031, fz + c * h, fz + d * h, shade(tone[t], 1.5 if k == 2 else 1.0), chamfer=0.0); parts.append(f"{nm}{k}")
        join_named(nm, parts)
    _framed("Wall_Frame_E_0", "E", EF, 2.36, 1.55, 0.30, 0.38, COL_WOOD_DK, SEPIA, who=True); _framed("Wall_Frame_E_1", "E", EF, 3.92, 1.60, 0.56, 0.42, COL_WOOD_DK, GREYS)
    _framed("Wall_Frame_N_0", "N", NF, -0.38, 1.60, 0.30, 0.38, COL_WOOD_DK, GREYS, who=True)
    make_wall_clock("Clock", (EF, 3.0, 1.90), frozen_hour=11, frozen_min=8, facing='-X'); join_prefix("Clock")


def build_reading_corner():
    """Her chair by the south wall with the afghan, its lamp table, her robe on a peg."""
    ax, ay = -1.24, 0.74
    up = (0.54, 0.42, 0.35, 1.0)
    make_sofa("Armchair", ax, ay, back="-Y", w=0.96, d=0.90, seats=1, color=up, seat_h=0.44, back_h=0.92); join_prefix("Armchair")
    back = [(0.265, 0.46), (0.262, 0.62), (0.262, 0.80), (0.280, 0.915), (0.340, 0.952), (0.420, 0.968), (0.510, 0.966), (0.595, 0.938), (0.660, 0.850), (0.676, 0.730), (0.670, 0.590)]
    band = ((0.66, 0.46, 0.26, 1.0), (0.36, 0.46, 0.40, 1.0), (0.80, 0.70, 0.52, 1.0), (0.52, 0.28, 0.24, 1.0))
    _cloth("Armchair_Afghan", lambda s, v: (ax + s * (1.0 - 0.03 * math.sin(v * 1.3)), back[v][0], back[v][1] + 0.012 * math.cos(s * 12)), [-0.29 + 0.58 * i / 12 for i in range(13)], list(range(len(back))), lambda i, j: band[(i // 1 + (j % 2) * 2) % 4 if j in (2, 7) else i % 4], thick=0.024)
    tx, ty = -2.02, 0.36
    make_table("Lamp_Table", tx, ty, w=0.38, d=0.38, h=0.56, wood=COL_WOOD); join_prefix("Lamp_Table")
    make_lamp("Reading_Lamp", tx, ty - 0.02, base_z=0.56, h=0.50, shade_col=(0.92, 0.84, 0.66, 1.0)); join_prefix("Reading_Lamp")
    for bi, (w, d, h, c, yw) in enumerate(((0.16, 0.22, 0.034, (0.42, 0.24, 0.20, 1.0), 0.2), (0.15, 0.20, 0.028, (0.26, 0.36, 0.30, 1.0), -0.1))):
        make_rot_box(f"Lamp_Book_{bi}", (tx + 0.085, ty + 0.085, 0.56 + (0.0, 0.034)[bi] + h / 2), (w * 0.8, d * 0.6, h), c, yaw=yw)
    join_prefix("Lamp_Book")
    # a peg board with two hooks; the robe on one, a straw hat on the other
    px = -2.54
    flat("Door_Hook_Board", "S", SF, px - 0.24, px + 0.24, 0.0, 0.024, 1.80, 1.89, COL_WOOD)
    for i, u in enumerate((px, )): make_tube(f"Door_Hook_{i}", [(u, SF + 0.02, 1.86), (u, SF + 0.075, 1.845), (u, SF + 0.085, 1.875)], 0.009, BRASS, segments=6)
    join_prefix("Door_Hook")
    make_hanging_coat("Door_Robe", (px, SF + 0.075, 1.85), (0.0, 1.0), (0.36, 0.50, 0.54, 1.0), length=1.06, width=0.40, depth=0.12, hood=False, seed=5)
    _framed("Wall_Frame_S_0", "S", SF, -1.48, 1.62, 0.34, 0.42, COL_WOOD_DK, SEPIA, who=True); _framed("Wall_Frame_S_1", "S", SF, -1.02, 1.56, 0.42, 0.32, COL_WOOD_DK, GREYS)


def build_ceiling():
    cx, cy, top = -0.45, 2.50, CEIL + 0.20; met = (0.52, 0.42, 0.26, 1.0)
    make_lathe("Ceil_Medallion", (cx, cy, top - 0.026), [(0.0, 0.0), (0.13, 0.0), (0.15, 0.012), (0.24, 0.012), (0.26, 0.0), (0.30, 0.0), (0.33, 0.016), (0.335, 0.026), (0.0, 0.026)], TRIM, segments=32)
    x0, x1, y0, y1 = WF + 0.98, EF - 0.98, SF + 0.98, NF - 0.98; q = []
    for k, (a, b, c, d) in enumerate(((x0, x1, y0 - 0.03, y0 + 0.03), (x0, x1, y1 - 0.03, y1 + 0.03), (x0 - 0.03, x0 + 0.03, y0 - 0.03, y1 + 0.03), (x1 - 0.03, x1 + 0.03, y0 - 0.03, y1 + 0.03))): bx(f"Ceil_Panel_{k}", a, b, c, d, top - 0.022, top, TRIM, chamfer=0.0); q.append(f"Ceil_Panel_{k}")
    for k, (a, b) in enumerate(((x0, y0), (x1, y0), (x0, y1), (x1, y1))): bx(f"Ceil_Panel_C{k}", a - 0.06, a + 0.06, b - 0.06, b + 0.06, top - 0.028, top, TRIM, chamfer=0.0); q.append(f"Ceil_Panel_C{k}")
    join_named("Ceil_Panel", q)
    make_lathe("Ceiling_Fan_Canopy", (cx, cy, top - 0.07), [(0.0, 0.0), (0.030, 0.0), (0.075, 0.045), (0.080, 0.07), (0.0, 0.07)], met, segments=16); make_cyl("Ceiling_Fan_Rod", (cx, cy, top - 0.15), 0.016, 0.20, met, segments=10)
    make_lathe("Ceiling_Fan_Motor", (cx, cy, top - 0.38), [(0.0, 0.0), (0.085, 0.0), (0.125, 0.035), (0.130, 0.085), (0.100, 0.125), (0.035, 0.150), (0.0, 0.150)], met, segments=20)
    for i in range(5):
        a = i * math.tau / 5 + 0.35; c, s = math.cos(a), math.sin(a)
        make_rot_box(f"Ceiling_Fan_Arm_{i}", (cx + c * 0.17, cy + s * 0.17, top - 0.335), (0.16, 0.045, 0.020), met, yaw=a); make_rot_box(f"Ceiling_Fan_Blade_{i}", (cx + c * 0.46, cy + s * 0.46, top - 0.325), (0.50, 0.135, 0.020), (0.50, 0.36, 0.23, 1.0), yaw=a, roll=0.16)
    join_prefix("Ceiling_Fan")
    make_lathe("Ceiling_Dome", (cx, cy, top - 0.485), [(0.0, 0.0), (0.060, 0.012), (0.100, 0.045), (0.115, 0.090), (0.105, 0.108), (0.0, 0.108)], (0.94, 0.90, 0.78, 1.0), segments=18)
    make_smoke_detector("Smoke", (WF + 0.30, 3.40, CEIL)); join_prefix("Smoke")
    vx, vy = -1.55, NF - 0.29                                               # the air register, flush in the soffit
    bx("HVAC_Plate", vx - 0.24, vx + 0.24, vy - 0.10, vy + 0.10, CEIL - 0.012, CEIL + 0.01, (0.84, 0.81, 0.73, 1.0), chamfer=0.0)
    for i in range(6): bx(f"HVAC_Slot_{i}", vx - 0.20, vx + 0.20, vy - 0.080 + i * 0.028, vy - 0.066 + i * 0.028, CEIL - 0.0155, CEIL - 0.010, (0.34, 0.31, 0.27, 1.0), chamfer=0.0)
    join_prefix("HVAC")


# ── the upstairs hall, and Maya's room across it ───────────────────

HX0, HX1, HY0, HY1 = -4.95, -3.25, 0.10, 6.30        # the hall's faces: 1.7 m wide, its south end on the street front
MY = 0.85                                            # Maya's door, 0.70 along the hall from her grandmother's (maya_bedroom)
MX = -5.15                                           # her door wall's face in her own room


def build_hall():
    """"She gets up. She crosses the hall. She opens her grandmother's bedroom door." The same hall as
    build_maya_bedroom's build_upstairs, turned to this room's compass: the red runner, Thomas's black-and-white
    photographs ("Your grandfather was a photographer"), the stair going down at the far end."""
    wall = (0.80, 0.76, 0.66, 1.0); wood = (0.40, 0.30, 0.22, 1.0); sx, sy = -4.10, 3.05
    _boards("Hall_Floor", HX0 - 0.05, HX1 + 0.05, HY0 - 0.05, sy, 0.0, along="Y", seed=11); _boards("Hall_Floor_N", sx, HX1 + 0.05, sy, HY1 + 0.05, 0.0, along="Y", seed=12)
    # W wall with Maya's doorway and a shut door (the bathroom); it runs on down the stairwell
    _wall("Hall_Wall_W", "Y", HX0 - 0.10, HY0 - 0.2, HY1 + 0.2, wall, [(MY, 0.0, 2.05, 0.90), (2.28, 0.0, 2.05, 0.84)]); _wall("Hall_Wall_E_N", "Y", HX1 + 0.10, 5.10, HY1 + 0.2, wall)
    _wall("Hall_Wall_N", "X", HY1 + 0.10, HX0, HX1, wall); _wall("Hall_Wall_S", "X", SF - 0.10, HX0, HX1, wall, [(-4.10, 0.98, 2.20, 0.90)])
    bx("Hall_Ceil", HX0 - 0.2, HX1 + 0.0, HY0 - 0.2, HY1 + 0.2, CEIL, CEIL + 0.12, (0.88, 0.86, 0.78, 1.0))
    for nm, side, at, a, b in (("W0", "W", HX0, HY0, MY - 0.535), ("W1", "W", HX0, MY + 0.535, 1.775), ("W2", "W", HX0, 2.785, HY1), ("E0", "E", HX1, HY0, DY - 0.535), ("E1", "E", HX1, DY + 0.535, HY1), ("N", "N", HY1, HX0, HX1), ("S", "S", HY0, HX0, HX1)):
        _dado(f"Hall_Dado_{nm}", side, at, a, b, h=0.92 if nm != "S" else 0.88)
    _cased("Hall_Maya_Casing", HX0 - 0.20, HX0, MY, 0.90, 2.05); _cased("Hall_Bath_Casing", HX0 - 0.20, HX0, 2.28, 0.84, 2.05, faces=(1,))
    for nm, a, b, c, w in (("Hall_Door_Sill", HX1 - 0.02, WF + 0.02, DY, DW), ("Hall_Maya_Sill", MX - 0.02, HX0 + 0.02, MY, 0.90), ("Hall_Bath_Sill", HX0 - 0.24, HX0 + 0.02, 2.28, 0.84)):
        bx(nm + "_a", a + 0.03, b - 0.03, c - w / 2, c + w / 2, -0.10, 0.014, (0.50, 0.36, 0.22, 1.0), chamfer=0.0); bx(nm + "_b", a, b, c - w / 2, c + w / 2, -0.10, 0.007, (0.50, 0.36, 0.22, 1.0), chamfer=0.0); join_named(nm, [nm + "_a", nm + "_b"])
    _leaf("Hall_Bath_Door", (HX0 - 0.05, 2.28 - 0.41), 0.0, w=0.82)
    # the window at the hall's south end, a small table under it, and the lamp that is left on
    c, z0, z1, w = -4.10, 1.00, 2.20, 0.90; parts = []
    def f(nm, u0, u1, d0, d1, a, b, col=TRIM):
        flat(f"Hall_Window_{nm}", "S", HY0, u0, u1, d0, d1, a, b, col, chamfer=0.0); parts.append(f"Hall_Window_{nm}")
    for nm, u in (("L", c - w / 2), ("R", c + w / 2 - 0.05)): f(f"J{nm}", u, u + 0.05, -0.16, 0.0, z0, z1)
    f("T", c - w / 2 + 0.05, c + w / 2 - 0.05, -0.155, 0.0, z1 - 0.05, z1); f("B", c - w / 2 + 0.05, c + w / 2 - 0.05, -0.155, 0.0, z0 + 0.002, z0 + 0.05); f("M", c - w / 2 + 0.05, c + w / 2 - 0.05, -0.14, -0.06, 1.70, 1.75)
    f("CL", c - w / 2 - 0.08, c - w / 2, 0, 0.026, z0, z1 + 0.08); f("CR", c + w / 2, c + w / 2 + 0.08, 0, 0.026, z0, z1 + 0.08); f("CT", c - w / 2, c + w / 2, 0, 0.026, z1, z1 + 0.08); f("Stool", c - w / 2 - 0.10, c + w / 2 + 0.10, -0.02, 0.10, z0 - 0.034, z0)
    join_named("Hall_Window", parts)
    make_table("Hall_Table", c, HY0 + 0.20, w=0.66, d=0.28, h=0.72, wood=wood); join_prefix("Hall_Table")
    make_lamp("Hall_Lamp", c - 0.16, HY0 + 0.19, base_z=0.72, h=0.40, shade_col=(0.96, 0.84, 0.58, 1.0)); join_prefix("Hall_Lamp")
    make_lathe("Hall_Bowl", (c + 0.17, HY0 + 0.20, 0.72), [(0.0, 0.0), (0.04, 0.0), (0.09, 0.05), (0.082, 0.05), (0.04, 0.012), (0.0, 0.012)], (0.50, 0.58, 0.56, 1.0), segments=16)
    # the runner with its borders; the ceiling light, off
    V, F, C = [], [], []; rx = (-4.45, -4.39, -4.35, -3.85, -3.81, -3.75); red, cream = (0.46, 0.22, 0.20, 1.0), (0.74, 0.62, 0.44, 1.0); ys = [0.62 + 0.236 * i for i in range(11)]
    for i in range(5):
        for j in range(10): k = len(V); V += [(rx[i], ys[j], 0.012), (rx[i + 1], ys[j], 0.012), (rx[i + 1], ys[j + 1], 0.012), (rx[i], ys[j + 1], 0.012)]; F.append([k, k + 1, k + 2, k + 3]); C.append(cream if i in (1, 3) else shade(red, 1.0 if i != 2 else (1.16 if j % 2 else 0.92)))
    _paint("Hall_Runner", V, F, C); bx("Hall_Runner_Edge", rx[0] - 0.004, rx[-1] + 0.004, ys[0] - 0.004, ys[-1] + 0.004, 0.0, 0.010, shade(red, 0.7), chamfer=0.0); join_named("Hall_Runner", ["Hall_Runner", "Hall_Runner_Edge"])
    make_lathe("Hall_Light", (-4.10, 1.60, CEIL - 0.10), [(0.0, 0.0), (0.09, 0.02), (0.15, 0.06), (0.16, 0.10), (0.0, 0.10)], (0.92, 0.88, 0.76, 1.0), segments=16)
    # his photographs
    for k, (y, z) in enumerate(((1.575, 1.58), (3.55, 1.60), (4.35, 1.60), (5.15, 1.60))): _framed(f"Hall_Photo_{k}", "W", HX0, y, z, 0.26 if k == 0 else 0.46, 0.34, (0.14, 0.13, 0.12, 1.0), GREYS)
    # ── the stair going down north, its rail, the well closed all round to the floor below ──
    n = 9
    for k in range(n):
        top = -0.19 * (k + 1); y0 = sy + 0.27 * k
        bx(f"Hall_Stair_Riser_{k}", HX0, sx, y0, y0 + 0.27 if k < n - 1 else HY1, -2.95, top - 0.03, (0.78, 0.74, 0.64, 1.0), chamfer=0.0); bx(f"Hall_Stair_Tread_{k}", HX0, sx, y0 - 0.025, y0 + 0.27 if k < n - 1 else HY1, top - 0.03, top, wood, chamfer=0.0)
    bx("Hall_Stair_Nosing", HX0, sx, sy - 0.03, sy + 0.005, -0.04, 0.004, wood, chamfer=0.0); bx("Hall_Stair_Head", HX0, sx, sy - 0.02, sy, -0.19, -0.02, (0.78, 0.74, 0.64, 1.0), chamfer=0.0); join_prefix("Hall_Stair")
    bx("Hall_Well_W", HX0 - 0.2, HX0, sy - 0.2, HY1 + 0.2, -2.95, 0.0, wall, chamfer=0.0); bx("Hall_Well_N", HX0, sx, HY1, HY1 + 0.2, -2.95, 0.0, wall, chamfer=0.0); bx("Hall_Well_E", sx, sx + 0.08, sy, HY1, -2.95, -0.10, wall, chamfer=0.0); join_prefix("Hall_Well")
    for k, y in enumerate((sy, HY1 - 0.05)): bx(f"Hall_Rail_Newel_{k}", sx - 0.045, sx + 0.045, y - 0.045, y + 0.045, 0.0, 1.06, wood); make_blob(f"Hall_Rail_Ball_{k}", (sx, y, 1.10), 0.055, wood, noise=0.0, squash=1.0, rings=6, segments=12)
    bx("Hall_Rail_Top", sx - 0.032, sx + 0.032, sy, HY1 - 0.05, 0.90, 0.95, wood); bx("Hall_Rail_Foot", sx - 0.028, sx + 0.028, sy, HY1 - 0.05, 0.0, 0.04, wood)
    m = 20
    for k in range(m): y = sy + (HY1 - 0.05 - sy) * (k + 0.5) / m; bx(f"Hall_Rail_B{k}", sx - 0.017, sx + 0.017, y - 0.017, y + 0.017, 0.04, 0.90, TRIM, chamfer=0.0)
    join_prefix("Hall_Rail")
    make_tube("Hall_Hand_Rail", [(HX0 + 0.06, sy - 0.10, 0.90), (HX0 + 0.06, sy + 0.05, 0.86), (HX0 + 0.06, sy + 2.35, -0.76)], 0.024, wood, segments=8)
    for k, (y, z) in enumerate(((sy + 0.0, 0.875), (sy + 1.1, 0.12), (sy + 2.2, -0.655))): bx(f"Hall_Hand_Bracket_{k}", HX0, HX0 + 0.06, y - 0.015, y + 0.015, z - 0.06, z - 0.01, BRASS, chamfer=0.0)
    join_prefix("Hall_Hand")


def build_mayas_room():
    """What two open doors show of Maya's room (build_maya_bedroom has all of it): the lavender walls, the honey pine,
    the teal rug, her bed under the window with the fairy lights over it, the tapestry."""
    lav = (0.74, 0.68, 0.86, 1.0); W = lambda x, y: (MX + 0.10 - y, MY + x)           # her compass to this one
    x0, x1, y0, y1 = MX - 5.40, MX, MY - 2.30, MY + 2.30
    _boards("Maya_Floor", x0 - 0.05, x1, y0 - 0.05, y1 + 0.05, 0.0, along="Y", w=0.15, col=(0.76, 0.60, 0.40, 1.0), seam=(0.44, 0.32, 0.20, 1.0), seed=21)
    bx("Maya_Ceil", x0 - 0.2, x1, y0 - 0.2, y1 + 0.2, CEIL, CEIL + 0.12, (0.94, 0.90, 0.72, 1.0))
    _wall("Maya_Wall_S", "X", y0 - 0.10, x0 - 0.2, x1, lav); _wall("Maya_Wall_N", "X", y1 + 0.10, x0 - 0.2, x1, lav); _wall("Maya_Wall_W", "Y", x0 - 0.10, y0, y1, lav, [(MY, 0.95, 2.25, 1.60)])
    for nm, side, at, a, b in (("S", "S", y0, x0, x1), ("N", "N", y1, x0, x1), ("W", "W", x0, y0, y1)): flat(f"Maya_Base_{nm}", side, at, a, b, 0.0, 0.022, 0.0, 0.14, (0.50, 0.44, 0.62, 1.0), chamfer=0.0)
    # the lavender face of the wall her door is in (it stands on the hall's wall, and runs on past the house front)
    d0, d1 = MY - 0.45, MY + 0.45
    for k, q in enumerate(((y0 - 0.0, d0, 0.0, CEIL), (d1, y1, 0.0, CEIL), (d0, d1, 2.05, CEIL))): bx(f"Maya_Wall_E_{k}", MX - 0.004, MX + 0.02, *q, lav, chamfer=0.0)
    bx("Maya_Wall_E_9", MX, MX + 0.08, y0 - 0.2, HY0 - 0.2, 0.0, CEIL, lav, chamfer=0.0); join_prefix("Maya_Wall_E")
    # her room stands out past the house front: its lap siding and eave, seen from the hall's window
    side = (0.40, 0.36, 0.30, 1.0); bx("Out_Wing_Wall", MX + 0.08, MX + 0.20, y0 - 0.2, HY0 - 0.2, -3.0, CEIL + 0.1, side, chamfer=0.0); bx("Out_Wing_Corner", MX + 0.06, MX + 0.235, y0 - 0.235, y0 - 0.06, -3.0, CEIL + 0.1, (0.66, 0.64, 0.58, 1.0), chamfer=0.0)
    for i in range(20): bx(f"Out_Wing_Lap_{i}", MX + 0.20, MX + 0.222, y0 - 0.06, HY0 - 0.2, -0.60 + i * 0.165, -0.57 + i * 0.165, shade(side, 0.78), chamfer=0.0)
    bx("Out_Wing_Eave", MX - 0.2, MX + 0.65, y0 - 0.65, HY0 - 0.2, CEIL + 0.10, CEIL + 0.26, (0.66, 0.64, 0.58, 1.0), chamfer=0.0); join_prefix("Out_Wing")
    _leaf("Maya_Door", (MX - 0.045, d0 + 0.012), math.radians(122.0), w=0.87, col=(0.88, 0.86, 0.84, 1.0))
    bcx, bcy = W(0.0, 4.43)
    make_bed("Maya_Bed", bcx, bcy, head="-X", w=1.24, d=2.04, style="frame", frame_col=(0.52, 0.40, 0.50, 1.0), mattress_col=(0.92, 0.86, 0.84, 1.0), blanket_col=(0.60, 0.42, 0.72, 1.0), pillow_col=PAPER, pillows=2); join_prefix("Maya_Bed")
    rx, ry = W(0.0, 2.55); n = 32; V, F, C = [(rx, ry, 0.012)], [], []
    for r in (0.45, 0.80, 1.02, 1.12): V += [(rx + r * math.cos(math.tau * i / n), ry + r * math.sin(math.tau * i / n), 0.012) for i in range(n)]
    V += [(rx + 1.13 * math.cos(math.tau * i / n), ry + 1.13 * math.sin(math.tau * i / n), 0.0) for i in range(n)]; teal = (0.36, 0.64, 0.63, 1.0)
    for i in range(n): F.append([0, 1 + i, 1 + (i + 1) % n]); C.append(shade(teal, 1.12))
    for k in range(4):
        for i in range(n): p, q = 1 + k * n, 1 + (k + 1) * n; F.append([p + i, q + i, q + (i + 1) % n, p + (i + 1) % n]); C.append(shade(teal, (0.86, 1.04, 0.72, 0.6)[k]))
    _paint("Maya_Rug", V, F, C)
    # the tapestry on its rod, the hamper by the door
    tx = W(0, 2.10)[0]; yy = y0; ring = ((0.46, (0.60, 0.50, 0.72, 1.0)), (0.36, (0.86, 0.80, 0.70, 1.0)), (0.26, (0.30, 0.52, 0.54, 1.0)), (0.15, (0.76, 0.48, 0.54, 1.0)))
    flat("Maya_Tapestry_Cloth", "S", yy, tx - 0.75, tx + 0.75, 0.0, 0.020, 1.07, 2.17, (0.22, 0.36, 0.40, 1.0), chamfer=0.0)
    for k, (r, c) in enumerate(ring): make_cyl(f"Maya_Tapestry_{k}", (tx, yy + 0.021 + 0.002 * k, 1.62), r, 0.004, c, axis='Y', segments=24)
    make_cyl("Maya_Tapestry_Rod", (tx, yy + 0.03, 2.18), 0.018, 1.66, (0.52, 0.40, 0.28, 1.0), axis='X', segments=8); join_prefix("Maya_Tapestry")
    hx, hy = W(-1.95, 0.62); make_lathe("Maya_Hamper", (hx, hy, 0.0), [(0.0, 0.0), (0.21, 0.0), (0.27, 0.62), (0.29, 0.66), (0.20, 0.71), (0.0, 0.72)], (0.70, 0.58, 0.40, 1.0), segments=16)
    # her window over the bed: frame, casing, a curtain each side; eight fairy lights on the wall above it
    parts = []
    def f(nm, u0, u1, a0, a1, z0, z1, c=(0.86, 0.84, 0.84, 1.0)): flat(f"Maya_Window_{nm}", "W", x0, u0, u1, a0, a1, z0, z1, c, chamfer=0.0); parts.append(f"Maya_Window_{nm}")
    a, b = MY - 0.80, MY + 0.80
    for nm, u in (("L", a), ("M", MY - 0.025), ("R", b - 0.05)): f(nm, u, u + 0.05, -0.15, -0.02, 1.00, 2.20)
    f("T", a, b, -0.15, -0.02, 2.20, 2.25); f("B", a, b, -0.15, -0.02, 0.95, 1.00); f("H", a, b, -0.13, -0.05, 1.64, 1.68)
    f("CL", a - 0.08, a, 0, 0.024, 0.95, 2.33); f("CR", b, b + 0.08, 0, 0.024, 0.95, 2.33); f("CT", a, b, 0, 0.024, 2.25, 2.33); f("Stool", a - 0.10, b + 0.10, -0.02, 0.10, 0.916, 0.95); join_named("Maya_Window", parts)
    curtain("Maya_Curtain_0", "W", x0, a - 0.22, a + 0.12, 0.90, 2.36, (0.46, 0.62, 0.62, 1.0), folds=4, out=0.12); curtain("Maya_Curtain_1", "W", x0, b - 0.12, b + 0.22, 0.90, 2.36, (0.46, 0.62, 0.62, 1.0), folds=4, out=0.12)
    make_cyl("Maya_Curtain_Rod", (x0 + 0.16, MY, 2.37), 0.016, 2.16, (0.86, 0.84, 0.84, 1.0), axis='Y', segments=8)
    for k, y in enumerate((MY - 1.0, MY + 1.0)): flat(f"Maya_Curtain_Bracket_{k}", "W", x0, y - 0.015, y + 0.015, 0.0, 0.17, 2.345, 2.375, (0.86, 0.84, 0.84, 1.0))
    for i in range(8): make_blob(f"Maya_Fairy_{i}", (x0 + 0.03, MY - 1.75 + i * 0.5, 2.46), 0.034, (1.0, 0.86, 0.60, 1.0), noise=0.0, squash=1.0, rings=5, segments=8)
    make_tube("Maya_Fairy_String", [(x0 + 0.012, MY - 1.75 + i * 0.25, 2.48 - (0.035 if i % 2 else 0.0)) for i in range(15)], 0.011, (0.40, 0.36, 0.36, 1.0), segments=5); join_prefix("Maya_Fairy")


# ── the cul-de-sac at night, and the town behind it ────────────────

GZ = -3.0                                            # the ground: a storey down
LAWN, ROAD, CONC = (0.15, 0.21, 0.14, 1.0), (0.24, 0.24, 0.27, 1.0), (0.42, 0.41, 0.39, 1.0)
LIT, DARK = (1.0, 0.82, 0.48, 1.0), (0.16, 0.19, 0.26, 1.0)
BODIES = ((0.42, 0.38, 0.34, 1.0), (0.34, 0.38, 0.42, 1.0), (0.46, 0.42, 0.34, 1.0), (0.37, 0.35, 0.39, 1.0), (0.44, 0.35, 0.30, 1.0))
ROOFS = ((0.19, 0.19, 0.22, 1.0), (0.23, 0.19, 0.18, 1.0), (0.17, 0.20, 0.21, 1.0))
LAMP = (1.0, 0.86, 0.54, 1.0)


def _b(name, x0, x1, y0, y1, z0, z1, col): bx(name, x0, x1, y0, y1, z0, z1, col, chamfer=0.0)


def _house(name, x, y, yaw, k, w=10.0, d=7.0, h=3.3, near=2, lit=(1,), garage=1, porch=True, back=()):
    """A house of the subdivision, its front to local -y, turned by quarter turns. near 2: all of it; 0: walls, roof, panes."""
    body, roof = BODIES[k % 5], ROOFS[k % 3]; trim = (0.66, 0.64, 0.58, 1.0); q4 = int(round(yaw / (math.pi / 2))) % 4; c, s_ = ((1, 0), (0, 1), (-1, 0), (0, -1))[q4]
    W = lambda u, v: (x + u * c - v * s_, y + u * s_ + v * c); ridge = "X" if q4 % 2 == 0 else "Y"; cross = "Y" if ridge == "X" else "X"
    def B(nm, u0, u1, v0, v1, z0, z1, col): a, b = W(u0, v0), W(u1, v1); _b(f"{name}_{nm}", min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), GZ + z0, GZ + z1, col)
    def roofed(nm, u, v, half, e, z, rise, length, axis):
        p = W(u, v); make_prism(f"{name}_{nm}", (p[0], p[1], GZ), [(-half - e, z - 0.14), (half + e, z - 0.14), (half + e, z + 0.03), (0.0, z + rise), (-half - e, z + 0.03)], length, roof, axis=axis)
    def win(nm, u, v, z, ww, hh, on, s=-1):
        def pane(m, a, b, z0, z1, t, col): B(f"{nm}_{m}", a, b, min(v, v + s * t), max(v, v + s * t), z0, z1, col)
        pane("f", u - ww / 2 - 0.08, u + ww / 2 + 0.08, z - hh / 2 - 0.08, z + hh / 2 + 0.08, 0.04, trim); pane("g", u - ww / 2, u + ww / 2, z - hh / 2, z + hh / 2, 0.055, LIT if on else DARK)
        if near == 2: pane("v", u - 0.03, u + 0.03, z - hh / 2, z + hh / 2, 0.075, trim); pane("h", u - ww / 2, u + ww / 2, z - 0.03, z + 0.03, 0.075, trim)
    rise = 0.29 * d; v = -d / 2; g = garage; B("Body", -w / 2, w / 2, -d / 2, d / 2, -0.05, h, body); roofed("Roof", 0, 0, d / 2, 0.45, h, rise, w + 0.9, ridge)
    if near == 2:                                              # the garage bay stands forward under its own gable
        cu = g * (w / 2 - 2.0); q = v - 1.3; B("Bay", cu - 1.9, cu + 1.9, q, v + 0.1, -0.05, h - 0.35, shade(body, 1.08)); roofed("BayRoof", cu, (q - 0.35) / 2, 1.9, 0.35, h - 0.33, 1.08, 0.35 - q, cross)
        B("GTrim", cu - 1.5, cu + 1.5, q - 0.03, q, 0, 2.36, trim); B("GDoor", cu - 1.36, cu + 1.36, q - 0.055, q, 0.02, 2.22, (0.56, 0.55, 0.52, 1.0))
        for i in range(4): B(f"GP{i}", cu - 1.26, cu + 1.26, q - 0.068, q, 0.10 + i * 0.54, 0.52 + i * 0.54, (0.50, 0.49, 0.46, 1.0))
        win("W0", -g * (w / 2 - 1.9), v, 1.55, 1.7, 1.3, 0 in lit); win("W1", g * 0.55, v, 1.60, 0.8, 1.2, 1 in lit)
        u = -g * 0.75; B("DTrim", u - 0.60, u + 0.60, v - 0.03, v, 0, 2.25, trim); B("Door", u - 0.47, u + 0.47, v - 0.055, v, 0, 2.08, (0.26, 0.17, 0.14, 1.0)); B("Stoop", u - 0.9, u + 0.9, v - 1.2, v, -0.05, 0.14, CONC)
        B("PRoof", u - 1.0, u + 1.0, v - 1.3, v, 2.42, 2.54, roof)
        for s in (-1, 1): B(f"Post{s}", u + s * 0.85 - 0.06, u + s * 0.85 + 0.06, v - 1.2, v - 1.08, 0.14, 2.42, trim)
        B("PLight", u + 0.72, u + 0.90, v - 0.18, v, 1.80, 2.06, LAMP if porch else (0.30, 0.30, 0.32, 1.0))
        for i, s in enumerate((-g * (w / 2 - 0.8), -g * (w / 2 - 1.9), -g * (w / 2 - 3.0))): p = W(s, v - 0.62); make_blob(f"{name}_Shrub{i}", (p[0], p[1], GZ + 0.36), 0.50, (0.15, 0.24, 0.16, 1.0), noise=0.18, seed=k * 9 + i, squash=0.85, rings=4, segments=8)
        B("Chimney", -g * w * 0.26 - 0.35, -g * w * 0.26 + 0.35, 0.3, 1.0, h + 0.4, h + rise + 0.75, (0.36, 0.25, 0.22, 1.0))
    else: win("W0", -w * 0.24, v, h - 1.15, 1.5, 1.1, 0 in lit); win("W1", w * 0.22, v, h - 1.15, 1.2, 1.1, 1 in lit)
    for i, (u, on) in enumerate(back): win(f"B{i}", u, d / 2, h - 1.35, 1.5, 1.2, on, 1)
    join_prefix(name)


def _tree(name, x, y, h, r, seed=0, col=(0.13, 0.21, 0.13, 1.0), lobes=7, trunk=True, rings=5, seg=9, fine=1.0):
    """trunk, limbs and a crown of leaf masses round a core"""
    rnd = random.Random(seed * 31 + 7); bark = (0.21, 0.17, 0.13, 1.0); zc = GZ + h - r * 0.72
    if trunk:
        make_taper_cyl(name + "_Trunk", (x, y, GZ + (h - r) * 0.5 - 0.05), 0.045 * h, 0.028 * h, h - r + 0.1, bark, segments=8 if lobes > 2 else 4)
        for i in range(3 if lobes > 2 else 0): a = seed + i * 2.1; make_tube(f"{name}_Limb{i}", [(x, y, GZ + (h - r) * 0.8), (x + math.cos(a) * r * 0.30, y + math.sin(a) * r * 0.30, zc - r * 0.25), (x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55, zc)], 0.016 * h, bark, segments=6)
    make_blob(name + "_Core", (x, y, zc), r * 0.78, shade(col, 0.82), noise=0.20, seed=seed, squash=0.72, rings=rings, segments=seg)
    for i in range(lobes):
        a = i * 2.399 + seed; q = r * (0.60 if i % 3 else 0.35) * (1.0 if fine == 1.0 else 1.22); k = rnd.uniform(0.38, 0.52) * fine
        make_blob(f"{name}_Lobe{i}", (x + math.cos(a) * q, y + math.sin(a) * q, zc + r * (0.34 if i % 3 == 0 else rnd.uniform(-0.22, 0.20))), r * k, shade(col, rnd.uniform(0.88, 1.24)), noise=0.26, seed=seed * 7 + i, squash=0.78, rings=rings, segments=seg)
    join_prefix(name)


def _lamp(name, x, y):
    """the porch set's street lamp; the nearest four have a real light in the .tscn"""
    make_lathe(name + "_Post", (x, y, GZ - 0.03), [(0.0, 0.0), (0.16, 0.0), (0.14, 0.10), (0.09, 0.22), (0.07, 0.40), (0.055, 5.50), (0.075, 5.62), (0.0, 5.66)], (0.24, 0.24, 0.26, 1.0), segments=10)
    make_lathe(name + "_Head", (x, y, GZ + 5.60), [(0.0, 0.0), (0.12, 0.02), (0.19, 0.30), (0.0, 0.30)], LAMP, segments=10); make_lathe(name + "_Cap", (x, y, GZ + 5.90), [(0.0, 0.0), (0.24, 0.0), (0.10, 0.12), (0.0, 0.18)], (0.20, 0.20, 0.22, 1.0), segments=10)
    join_prefix(name)


def build_street():
    """The cul-de-sac as caldwell_porch_night has it (its x less 3.15, its y less 4), at night, from a storey up."""
    # the ground, whole, to the last trees
    make_cyl("Out_Ground", (0.0, -10.0, GZ - 0.16), 232.0, 0.20, (0.11, 0.15, 0.115, 1.0), segments=48)
    _b("Out_Lawn", -30.0, 75.0, -8.0, 9.0, GZ - 0.10, GZ, LAWN); _b("Out_Curb", -30.0, 75.0, -8.12, -8.0, GZ - 0.10, GZ + 0.10, (0.48, 0.47, 0.44, 1.0))
    _b("Out_Road", -36.0, 75.0, -15.5, -8.12, GZ - 0.10, GZ + 0.004, ROAD); make_cyl("Out_Road_Bulb", (-36.15, -11.8, GZ - 0.047), 6.6, 0.10, ROAD, segments=28)
    cuts = sorted(hx + g * 3.0 for hx, g in ((-24.15, -1), (-10.15, 1), (3.85, -1), (17.85, 1), (32.0, -1), (46.5, 1))); e = [-30.0] + [v for d in cuts for v in (d - 1.45, d + 1.45)] + [75.0]        # the kerb drops at every drive
    for k in range(0, len(e), 2): _b(f"Out_Curb_Far_{k}", e[k], e[k + 1], -15.62, -15.5, GZ - 0.10, GZ + 0.10, (0.48, 0.47, 0.44, 1.0))
    join_prefix("Out_Curb_Far")
    _b("Out_Walk_Far", -30.0, 75.0, -17.0, -15.8, GZ - 0.10, GZ + 0.022, CONC); _b("Out_Lawn_Far", -34.0, 75.0, -36.0, -15.62, GZ - 0.10, GZ, LAWN)
    for i in range(0, 34): _b(f"Out_Walk_Joint_{i}", -29.0 + i * 3.0, -28.94 + i * 3.0, -17.0, -15.8, GZ, GZ + 0.026, shade(CONC, 0.7))
    join_named("Out_Walk_Far", ["Out_Walk_Far"] + [f"Out_Walk_Joint_{i}" for i in range(34)])
    tar = shade(ROAD, 0.72); rnd = random.Random(5); q = []                 # the street's joints, a patch, a manhole
    for i in range(17): x = -30.0 + i * 6.3 + rnd.uniform(-0.4, 0.4); _b(f"Out_Road_Joint_{i}", x, x + 0.07, -15.5, -8.12, GZ, GZ + 0.010, tar); q.append(f"Out_Road_Joint_{i}")
    _b("Out_Road_Joint_L", -30.0, 75.0, -11.85, -11.78, GZ, GZ + 0.010, tar); make_cyl("Out_Road_Manhole", (-1.6, -10.3, GZ + 0.004), 0.36, 0.020, (0.17, 0.17, 0.18, 1.0), segments=18)
    make_prism("Out_Road_Patch", (6.6, -13.2, GZ + 0.004), [(-1.5, -0.8), (-0.2, -1.0), (1.3, -0.7), (1.6, 0.3), (0.7, 0.9), (-0.9, 0.8), (-1.7, 0.2)], 0.018, shade(ROAD, 0.82), axis="Z"); join_named("Out_Road_Joints", q + ["Out_Road_Joint_L", "Out_Road_Manhole", "Out_Road_Patch"])
    _b("Out_Front_Walk", -3.75, -2.55, -8.0, -4.2, GZ - 0.05, GZ + 0.02, CONC)
    # this house below the window: the storey under us, its lap siding, the bed at its foot, the porch and its roof
    _b("Out_House_Wall", MX, EF + 0.20, -0.10, 0.10, GZ, 0.0, (0.40, 0.36, 0.30, 1.0)); q = ["Out_House_Wall"]
    for i in range(20): z = GZ + 0.15 + i * 0.27; _b(f"Out_House_Lap_{i}", 0.30, EF + 0.20, -0.118, -0.10, z, z + 0.035, (0.32, 0.28, 0.23, 1.0)) if z < 0.85 else None; q.append(f"Out_House_Lap_{i}")
    join_named("Out_House_Wall", q)
    _b("Out_Bed", 0.10, 4.6, -1.0, -0.10, GZ - 0.05, GZ + 0.05, (0.20, 0.15, 0.12, 1.0))
    for i in range(5): make_blob(f"Out_Bed_Shrub_{i}", (0.6 + i * 0.85, -0.62, GZ + 0.42), 0.50 + 0.06 * (i % 2), (0.16, 0.26, 0.17, 1.0), noise=0.22, seed=80 + i, squash=0.85, rings=6, segments=11)
    join_prefix("Out_Bed_Shrub")
    y0, y1, z0, z1 = -4.45, -0.10, GZ + 2.72, GZ + 3.62; xa, xb = MX + 0.24, 0.15; n = 9        # it dies into the wing at its west end
    make_prism("Out_Porch_Roof", ((xa + xb) / 2, 0, 0), [(y0, z0 - 0.10), (y1, z0 - 0.10), (y1, z1), (y0, z0 + 0.02)], xb - xa, (0.21, 0.20, 0.22, 1.0), axis="X")
    for i in range(n): t = (i + 0.5) / n; make_rot_box(f"Out_Porch_Roof_Course_{i}", ((xa + xb) / 2, y0 + (y1 - y0) * t, z0 + 0.02 + (z1 - z0 - 0.02) * t + 0.008), (xb - xa, 0.30, 0.018), shade((0.26, 0.25, 0.27, 1.0), 1.0 if i % 2 else 0.9), roll=math.atan2(z1 - z0, y1 - y0))
    _b("Out_Porch_Roof_Gutter", xa, xb, y0 - 0.11, y0, z0 - 0.09, z0 + 0.03, (0.62, 0.60, 0.54, 1.0)); join_prefix("Out_Porch_Roof")
    _b("Out_Porch_Floor", MX + 0.22, 0.05, -4.2, -0.10, GZ - 0.05, GZ + 0.03, (0.28, 0.22, 0.17, 1.0))
    for i, u in enumerate((-4.75, -3.70, -2.60, -1.45, -0.25)): _b(f"Out_Porch_Post_{i}", u - 0.07, u + 0.07, -4.0, -3.86, GZ, GZ + 2.65, (0.60, 0.57, 0.50, 1.0))
    join_prefix("Out_Porch_Post")
    # the pecan in the side yard, close enough to look into
    _tree("Out_Pecan", 8.05, -2.2, 8.0, 3.3, seed=3, col=(0.15, 0.24, 0.14, 1.0), lobes=22, rings=6, seg=10, fine=0.62)
    # the neighbours on this side, west by the bulb and east past the pecan
    _house("Out_Neighbour_W", -20.15, -0.4, 0.0, 2, w=9.0, d=8.0, lit=(1,), garage=-1, porch=True, back=((-2.0, 0),)); _b("Out_Neighbour_W_Side", -15.65, -15.59, -1.8, -0.2, GZ + 0.90, GZ + 2.20, LIT)
    _b("Out_Neighbour_W_SideFrame", -15.65, -15.61, -1.9, -0.1, GZ + 0.80, GZ + 2.30, (0.66, 0.64, 0.58, 1.0)); _house("Out_Neighbour_E", 23.5, -0.2, 0.0, 1, w=10.0, d=8.0, lit=(), garage=1, porch=False)
    # the four across, one more down the street, the two round the bulb
    for k, (hx, lit, porch, g) in enumerate(((-24.15, (), True, -1), (-10.15, (0,), False, 1), (3.85, (), False, -1), (17.85, (0, 1), True, 1), (32.0, (1,), True, -1), (46.5, (), False, 1))):
        _house(f"Out_Across_{k}", hx, -28.0, math.pi, k, lit=lit, garage=-g, porch=porch, back=())
        dx = hx + g * 3.0; _b(f"Out_Across_Drive_{k}", dx - 1.45, dx + 1.45, -23.2, -15.45, GZ - 0.05, GZ + 0.028, CONC); m = hx - g * 0.75
        _b(f"Out_Across_Path_{k}", m - 0.10 - 0.5, m - 0.10 + 0.5, -23.4, -17.0, GZ - 0.05, GZ + 0.024, CONC)
        _b(f"Out_Across_Mail_{k}_a", dx + g * -2.0 - 0.05, dx + g * -2.0 + 0.05, -15.82, -15.72, GZ, GZ + 1.0, (0.30, 0.24, 0.18, 1.0)); _b(f"Out_Across_Mail_{k}_b", dx + g * -2.0 - 0.12, dx + g * -2.0 + 0.12, -16.0, -15.52, GZ + 0.98, GZ + 1.24, (0.22, 0.22, 0.24, 1.0)); join_prefix(f"Out_Across_Mail_{k}")
    for k, y in enumerate((-6.0, -17.5)): _house(f"Out_Bulb_{k}", -49.0, y, math.pi / 2, k + 3, w=9.0, lit=(0,) if k == 0 else (), porch=False)
    make_car("Out_Car_0", 20.85, -20.4, 4.5, (0.30, 0.33, 0.38, 1.0), along="Y", z0=GZ + 0.03); join_prefix("Out_Car_0"); make_car("Out_Car_1", -7.15, -20.4, 4.5, (0.38, 0.20, 0.18, 1.0), along="-Y", z0=GZ + 0.03); join_prefix("Out_Car_1")
    # THE CEDAR across the cul-de-sac (the cicadas are in it), and yard trees along the street
    cx, cy = -16.65, -19.6; make_taper_cyl("Out_Cedar_Trunk", (cx, cy, GZ + 2.0), 0.36, 0.24, 4.2, (0.22, 0.17, 0.13, 1.0), segments=8)
    for i in range(11): t = i / 10; a = i * 2.4; r = 2.7 * (1 - t) ** 0.8 + 0.45; make_blob(f"Out_Cedar_Crown_{i}", (cx + math.cos(a) * r * 0.28, cy + math.sin(a) * r * 0.28, GZ + 2.6 + 7.4 * t), r, shade((0.10, 0.19, 0.14, 1.0), 0.9 + 0.25 * (i % 2)), noise=0.24, seed=470 + i, squash=0.60, rings=5, segments=10)
    join_prefix("Out_Cedar")
    for i, (x, y, h, r) in enumerate(((-3.2, -19.4, 5.6, 2.1), (11.2, -20.6, 7.2, 2.8), (25.5, -19.8, 6.0, 2.3), (39.5, -20.4, 7.4, 2.9), (16.5, -4.6, 6.6, 2.5), (34.0, -4.2, 7.0, 2.8), (-31.0, -22.0, 7.0, 2.7))): _tree(f"Out_Yard_Tree_{i}", x, y, h, r, seed=20 + i, lobes=7)
    # the street's lamps
    for i, (x, y) in enumerate(((4.35, -8.9), (-14.15, -8.9), (-18.15, -15.9), (24.5, -15.9), (43.0, -8.9), (62.0, -15.9))): _lamp(f"Out_Street_Lamp_{i}", x, y)


def build_town():
    """Past the houses across: their back fences and yards, four more streets of roofs, the tower, the trees."""
    fence = (0.27, 0.22, 0.17, 1.0); rnd = random.Random(77)
    for i in range(27): x = -36.0 + i * 4.4; _b(f"Out_Fence_{i}", x, x + 4.32, -36.6, -36.5, GZ, GZ + 1.8, shade(fence, rnd.uniform(0.85, 1.15))); _b(f"Out_Fence_P{i}", x - 0.10, x + 0.06, -36.48, -36.34, GZ, GZ + 1.95, shade(fence, 1.2))
    join_prefix("Out_Fence")
    # row by row: each one farther, its houses simpler; a window lit here and there
    seed = 0
    for r, (y, x0, x1, step, near) in enumerate(((-49.0, -46.0, 72.0, 14.5, 1), (-71.0, -62.0, 92.0, 15.0, 0), (-91.0, -80.0, 112.0, 15.5, 0), (-113.0, -98.0, 132.0, 17.0, 0), (-137.0, -118.0, 150.0, 19.0, 0))):
        x = x0; k = r; group = []
        while x < x1:
            two = rnd.random() < 0.38; on = rnd.random(); xx = x + rnd.uniform(-1.2, 1.2); yy = y + rnd.uniform(-1.6, 1.6); nm = f"Out_Row{r}_{k}"
            if not (r == 4 and 18 < xx < 50):
                if near: _house(nm, xx, yy, 0.0, k + r, w=rnd.uniform(9.5, 11.5), h=5.6 if two else 3.2, near=0, lit=(), back=((-2.6, on < 0.30), (2.8, 0.55 < on < 0.75)))
                else: _house(nm, xx, yy, math.pi if (k + r) % 2 else 0.0, k + r, w=rnd.uniform(9.0, 13.0), d=rnd.uniform(6.5, 9.0), h=5.8 if two else 3.3, near=0, lit=(0,) if on < 0.26 else (1,) if on < 0.44 else (), back=((-2.4, on > 0.78), (2.6, 0.60 < on < 0.70)))
                group.append(nm)
            x += step; k += 1
        join_named(f"Out_Row{r}", group)
        m = 0; x = x0 + 5.0; trees = []
        while x < x1:
            h = rnd.uniform(6.0, 9.5) + r * 0.25; xx = x + rnd.uniform(-2.5, 2.5); yy = y + (9.0 if m % 2 else -8.0) + rnd.uniform(-1.5, 1.5)
            if not (0.12 < (xx - 1.3) / -yy < 0.30 and h > 6.5): seed += 1; nm = f"Out_Trees{r}_{m}"; _tree(nm, xx, yy, h, h * rnd.uniform(0.34, 0.42), seed=100 + seed, col=shade((0.12, 0.18, 0.13, 1.0), 1.0 - 0.06 * r), lobes=4 if r == 0 else 2, rings=4, seg=8 if r < 2 else 7); trees.append(nm)
            x += rnd.uniform(6.0, 10.0) * (1.0 + 0.12 * r); m += 1
        join_named(f"Out_Trees{r}", trees)
        lamps = []
        for i in range(int((x1 - x0) / 34)):
            u = x0 + 12 + i * 34 + r * 7; v = y + 11.5; a = f"Out_Lamps{r}_{i}"; make_cyl(a + "_p", (u, v, GZ + 3.1), 0.09, 6.2, (0.24, 0.24, 0.26, 1.0), segments=6); make_blob(a + "_h", (u, v, GZ + 6.3), 0.30 + 0.05 * r, LAMP, noise=0.0, squash=0.8, rings=4, segments=8); lamps += [a + "_p", a + "_h"]
        join_named(f"Out_Lamps{r}", lamps)
    # THE WATER TOWER at the south end of Gallatin: sixty-two feet, four raked legs, the pale tank with its band
    tx, ty = 32.0, -146.0; st = (0.50, 0.52, 0.56, 1.0); at = lambda a, z: (tx + (5.6 - 0.10 * z) * math.cos(a), ty + (5.6 - 0.10 * z) * math.sin(a), GZ + z); A = [math.pi / 4 + i * math.pi / 2 for i in range(4)]
    for i, a in enumerate(A):
        make_tube(f"Out_Tower_Leg{i}", [at(a, 0.0), at(a, 13.4)], 0.26, st, segments=8)
        for z in (4.6, 9.2): make_tube(f"Out_Tower_Strut{i}{z}", [at(a, z), at(A[(i + 1) % 4], z)], 0.12, st, segments=6)
        for z, y in ((0.4, 4.6), (4.6, 9.2), (9.2, 13.2)): make_tube(f"Out_Tower_X{i}{z}", [at(a, z), at(A[(i + 1) % 4], y)], 0.07, st, segments=5); make_tube(f"Out_Tower_Y{i}{z}", [at(A[(i + 1) % 4], z), at(a, y)], 0.07, st, segments=5)
    make_cyl("Out_Tower_Riser", (tx, ty, GZ + 6.4), 0.60, 12.8, st, segments=12)
    make_lathe("Out_Tower_Tank", (tx, ty, GZ + 12.5), [(0.0, 0.0), (3.0, 0.2), (5.2, 1.6), (5.2, 4.4), (3.6, 5.8), (0.6, 6.4), (0.0, 6.4)], (0.72, 0.74, 0.76, 1.0), segments=28); make_lathe("Out_Tower_Band", (tx, ty, GZ + 14.6), [(5.18, 0.0), (5.26, 0.0), (5.26, 1.2), (5.18, 1.2)], (0.24, 0.38, 0.60, 1.0), segments=28, loop=True)
    make_lathe("Out_Tower_Walk", (tx, ty, GZ + 13.9), [(5.1, 0.0), (5.9, 0.0), (5.9, 0.14), (5.1, 0.14)], st, segments=28, loop=True); make_lathe("Out_Tower_Rail", (tx, ty, GZ + 14.9), [(5.78, 0.0), (5.90, 0.0), (5.90, 0.10), (5.78, 0.10)], st, segments=28, loop=True)
    for i in range(14): a = i * math.tau / 14; make_cyl(f"Out_Tower_Post{i}", (tx + 5.84 * math.cos(a), ty + 5.84 * math.sin(a), GZ + 14.4), 0.05, 1.0, st, segments=5)
    make_cyl("Out_Tower_Finial", (tx, ty, GZ + 19.2), 0.20, 0.9, st, segments=8); join_prefix("Out_Tower")
    # the trees that close the view, two lines of them, from the west round to the east
    for r, (R, h0, h1, tone) in enumerate(((168.0, 8.0, 12.5, (0.095, 0.135, 0.115, 1.0)), (205.0, 13.0, 19.0, (0.085, 0.115, 0.125, 1.0)))):
        n = 150; V, F, C = [], [], []
        for i in range(n + 1):
            a = math.radians(-105.0 + 210.0 * i / n); q = 0.5 + 0.22 * math.sin(i * 0.9 + r) + 0.18 * math.sin(i * 0.37 + 2 * r) + 0.12 * math.sin(i * 2.3); h = h0 + (h1 - h0) * max(0.0, min(1.0, q)); s, c = math.sin(a), -math.cos(a)
            for rr, z in ((R - 3.0, -0.3), (R - 4.0, h * 0.55), (R - 1.5, h * 0.93), (R + 1.0, h), (R + 6.0, -0.3)): V.append((rr * s, -10.0 + rr * c, GZ + z))
        for i in range(n):
            for j in range(4): p, q = i * 5 + j, (i + 1) * 5 + j; F.append([p, p + 1, q + 1, q]); C.append(shade(tone, (0.86 if (i + j) % 3 else 1.12) * (0.9 + 0.1 * j)))
        for k in range(10):                                         # ten lengths: one mesh each way round has a box round the whole house
            i0, i1 = k * n // 10, (k + 1) * n // 10
            _paint(f"Out_Treeline_{r}_{k}", V[i0 * 5:(i1 + 1) * 5], [[v - i0 * 5 for v in f] for f in F[i0 * 4:i1 * 4]], C[i0 * 4:i1 * 4])


def main():
    clear_scene()
    build_shell(); build_window(); build_radio_desk(); build_bedroom(); build_west_wall(); build_north_east(); build_reading_corner(); build_ceiling()
    build_hall(); build_mayas_room(); build_street(); build_town()
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/caldwell_radio_room_night.glb"))
    print(f"\n[build_caldwell_radio_room_night] exporting to {out}")
    export_glb(out)

if __name__ == "__main__":
    main()
