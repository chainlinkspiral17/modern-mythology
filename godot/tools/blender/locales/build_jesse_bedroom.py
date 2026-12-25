"""Jesse's Bedroom — vol6 — Jesse (the music kid). DARK/WARM palette
(plum-charcoal walls, amber accent) and a musician's prop set: a guitar
on a stand + a practice amp, a record-crate + turntable, headphones,
egg-crate acoustic foam on one wall, a bed (draft 5, 2026-10-10: "In his
bedroom he sits on the edge of the bed ... He puts the notebook on the
nightstand. He gets in bed" — drafts 1-4 had a futon on the floor), warm string lights, and lyric sheets pinned up — so it reads
unmistakably as Jesse's, not a reskin of Diego's.

DRAFT 6 (2026-12-24, the stand-in a painter paints over and a camera walks
through; "they break too easily"):
  * the shell: one doorway in the S wall (three walls lay in the same place
    beside the door and drew as black panels), a real door in its casing, a
    closet with louvred doors in the E wall, a carpet without tile lines
  * the windows are sashes in the wall's thickness, the N one drawn up
    ("Through the open window, the cicadas are loud")
  * past them ONE world, henderson_outside(): the back yard with the garden
    shed and the patch of gravel behind it (ch20), the fence, the houses
    that back onto it, their street and its lights, the houses across, the
    next roofs, the trees; to the west the neighbour's house and what is
    past it. build_henderson_kitchen.py stands in the same world, so the
    yard seen from his window and from the sink is one yard
  * everything he touches has its shape: the Telecaster (outline, bridge,
    strings lying on the board), its stand, its open case, the amp, the
    crate of records, the desk with the drawer the notebook goes into, the
    turntable, the headphones, the nightstand, the lamps, the rug
  * the upstairs hall has its stair, going down to the light at its foot
House frame: his room is the back corner of the upper floor; W and N look out.
DRAFT 7 targets: the desk lamp's and the bedside lamp's own light tuned in
Godot; the bed unmade in the scenes after midnight; the closet a leaf open
with his clothes in it; rain on the sill for the storm chapters."""
# AUDIT: real kits  (tools/audit records this set through the real stage kits)
import os, sys, math
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props import palette as P
from _props import geometry as GEO
from _props.geometry import (clear_scene, make_box, make_cyl, make_blob, make_lathe, make_prism, make_tube, make_rot_box, make_soft_box,
                             make_taper_cyl, make_chamfer_box, make_mesh, join_named, export_glb, bpy)
from _props.objects import make_smartphone, _local
from _props.structure import make_floor, make_wall, make_ceiling, make_crown_molding, make_wall_with_openings
from _props.decor import make_floor_plant, make_hanging_coat
from _props.safety import make_smoke_detector
from _props.furniture import make_bed, make_stool
from _props.detail import make_wall_outlet, make_light_switch
from _props.stage_kit import flat, shade, bx, _in_wall

ROOM_W = 4.8; ROOM_D = 5.1; CEIL = 2.6
WIN_N = (0.0, 1.60, 1.50, 1.30)    # (along x, z, w, h): the N window's cut
WIN_W = (3.05, 1.46, 1.60, 1.48)   # 2026-11-10: was 1.10 x 1.10, sill 0.95   # (along y, z, w, h) — the west window's cut
CLOSET = (2.51, 1.015, 0.94, 2.03) # the closet's cut in the E wall (between the amp and the foam)
# Plum-charcoal walls, amber accent — dark and warm, a practice-space vibe.
PAL_WALL = {"wall": (0.34, 0.29, 0.33, 1.0), "baseboard": (0.20, 0.16, 0.18, 1.0)}
COL_CARPET = (0.40, 0.36, 0.38, 1.0); COL_WOOD = (0.40, 0.30, 0.20, 1.0)
WOOD_DK = (0.28, 0.20, 0.14, 1.0)
COL_ACCENT = (0.86, 0.56, 0.28, 1.0)     # warm amber
COL_FOAM = (0.22, 0.20, 0.22, 1.0)       # acoustic foam
COL_BLANKET = (0.52, 0.30, 0.28, 1.0)    # warm rust blanket
SASH = (0.80, 0.78, 0.72, 1.0)           # the windows' old white paint
PAPER = (0.88, 0.84, 0.76, 1.0)
HALL = {"wall": (0.70, 0.66, 0.58, 1.0), "baseboard": (0.40, 0.32, 0.24, 1.0)}
BRASS = (0.66, 0.52, 0.24, 1.0)
BLACK = (0.10, 0.10, 0.11, 1.0)


# ════════════════ a small kit ════════════════

class one:
    """with one("Name"): … — every mesh made inside becomes ONE mesh, "Name" (one draw, one thing to paint)"""
    def __init__(self, name): self.name = name
    def __enter__(self):
        self.had = set(o.name for o in bpy.data.objects) if bpy is not None else set()
    def __exit__(self, *a):
        if bpy is None or a[0]: return False
        join_named(self.name, [o.name for o in bpy.data.objects if o.name not in self.had]); return False


class square_edges:
    """no cut edges inside: the pieces of one wall meet without a groove (make_box cuts every edge of a piece under 3 m)"""
    def __enter__(self): self.was = getattr(GEO, "AUTO_CHAMFER", True); GEO.AUTO_CHAMFER = False
    def __exit__(self, *a): GEO.AUTO_CHAMFER = self.was; return False


def _hash(i, j, s=0):
    v = math.sin(i * 127.1 + j * 311.7 + s * 74.7) * 43758.5453
    return v - math.floor(v)


def _noise(x, y, s=0):
    i, j = math.floor(x), math.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (_hash(i, j, s) * (1 - u) + _hash(i + 1, j, s) * u) * (1 - v) + (_hash(i, j + 1, s) * (1 - u) + _hash(i + 1, j + 1, s) * u) * v


def _coloured(name, verts, faces, cols, center):
    """a mesh with a colour for every face"""
    o = make_mesh(name, verts, faces, cols[0], center=center)
    if o is not None and hasattr(o, "data"):
        me = o.data; layer = me.vertex_colors["Col"] if hasattr(me, "vertex_colors") else me.color_attributes.get("Col")   # the same door geometry.py writes colours through
        for p, c in zip(me.polygons, cols):
            for li in p.loop_indices: layer.data[li].color = c
    return o


def soft_floor(name, x0, x1, y0, y1, cell, z, colour, bump=0.0, seed=0):
    """a floor or a lawn as one sheet: a colour for every cell, colour(x, y); bump: how much it rolls"""
    nx, ny = max(1, round((x1 - x0) / cell)), max(1, round((y1 - y0) / cell)); V, F, C = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny; V.append((x, y, z + (bump * (_noise(x * .35, y * .35, seed + 9) - .5) if bump else 0.0)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; F.append([a, a + 1, a + nx + 2, a + nx + 1]); C.append(colour(x0 + (x1 - x0) * (i + .5) / nx, y0 + (y1 - y0) * (j + .5) / ny))
    return _coloured(name, V, F, C, ((x0 + x1) / 2, (y0 + y1) / 2, z - 500.0))


def picture(name, side, at, c, zc, w, h, rows, thick=0.012):
    """a printed sheet on a wall: `rows` of colours from the top down, laid on one board `thick` deep"""
    Pw = _in_wall(side, at); V, F, C = [], [], []; n, m = len(rows), len(rows[0]); fl = -1.0 if side in "SW" else 1.0     # so that rows read left to right for who looks at it
    def quad(u0, u1, z0, z1, col, d0=thick, d1=thick):
        k = len(V); V.extend([Pw(c + u0, d0, z0), Pw(c + u1, d0 if u0 != u1 else d1, z0), Pw(c + u1, d1, z1), Pw(c + u0, d1 if u0 != u1 else d0, z1)]); F.append([k, k + 1, k + 2, k + 3]); C.append(col)
    for j, row in enumerate(rows):
        z1, z0 = zc + h / 2 - h * j / n, zc + h / 2 - h * (j + 1) / n; i = 0
        while i < m:
            e = i
            while e + 1 < m and row[e + 1] == row[i]: e += 1
            a, b = fl * (-w / 2 + w * i / m), fl * (-w / 2 + w * (e + 1) / m); quad(min(a, b), max(a, b), z0, z1, row[i]); i = e + 1
    edge = shade(rows[0][0], 0.8)
    for s in (-1, 1):
        k = len(V); V.extend([Pw(c + s * w / 2, 0, zc - h / 2), Pw(c + s * w / 2, thick, zc - h / 2), Pw(c + s * w / 2, thick, zc + h / 2), Pw(c + s * w / 2, 0, zc + h / 2)]); F.append([k, k + 1, k + 2, k + 3]); C.append(edge)
        k = len(V); V.extend([Pw(c - w / 2, 0, zc + s * h / 2), Pw(c + w / 2, 0, zc + s * h / 2), Pw(c + w / 2, thick, zc + s * h / 2), Pw(c - w / 2, thick, zc + s * h / 2)]); F.append([k, k + 1, k + 2, k + 3]); C.append(edge)
    return _coloured(name, V, F, C, Pw(c, -1.0, zc))


def cord(name, pts, r=0.012, col=(0.16, 0.15, 0.16, 1.0)):
    return make_tube(name, pts, r, col, segments=6)


def slab4(name, a, b, c, d, t, col):
    """a flat board from its four top corners"""
    u = [q - p for p, q in zip(a, b)]; v = [q - p for p, q in zip(a, d)]; n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); L = math.sqrt(sum(k * k for k in n)) or 1.0
    s = -t / L if n[2] >= 0 else t / L; V = [a, b, c, d] + [tuple(p + s * k for p, k in zip(q, n)) for q in (a, b, c, d)]
    return make_mesh(name, V, [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], col)


def cloth(name, V, F, C):
    """a sheet whose faces already look the right way, a colour for each"""
    o = GEO._finalize_mesh(name, V, F, C[0])
    if o is not None and hasattr(o, "data"):
        me = o.data; layer = me.vertex_colors["Col"] if hasattr(me, "vertex_colors") else me.color_attributes.get("Col")
        for p, c in zip(me.polygons, C):
            for li in p.loop_indices: layer.data[li].color = c
    return o


def drape(name, side, at, u0, u1, z0, z1, col, out=0.17, folds=5, hold=0.0, keep=1, depth=0.05):
    """a curtain as cloth: one pleated sheet with a front and a back, hung `out` from the wall between u0 and u1.
    hold: how far a tie draws it toward its outer side (keep +1: toward u1, -1: toward u0), a third of the way up."""
    Pw = _in_wall(side, at); m, n = 11, folds * 6; V, F, C = [], [], []
    for face in (0, 1):
        for j in range(m + 1):
            t = j / m; z = z0 + (z1 - z0) * t; g = hold * math.exp(-((t - .36) / .20) ** 2) + hold * .35 * (1 - t); w = (u1 - u0) * (1 - g); a = u1 - w if keep > 0 else u0
            for i in range(n + 1):
                q = i / n; d = out + depth * (.55 + .45 * t) * math.sin(q * folds * 2 * math.pi + .5 * math.sin(t * 4)) * (1 + .5 * g) + (0.012 if face else -.012) + .03 * g; V.append(Pw(a + w * q, d, z + (.012 * math.sin(q * folds * 2 * math.pi) if j == 0 else 0)))
    k = (m + 1) * (n + 1); row = n + 1
    for j in range(m):
        for i in range(n):
            a = j * row + i; F.append([a + k, a + 1 + k, a + row + 1 + k, a + row + k]); F.append([a, a + row, a + row + 1, a + 1]); c = shade(col, .90 + .18 * math.sin(((i + .5) / n) * folds * 2 * math.pi)); C += [c, shade(col, .8)]
    for i in range(n): F += [[i, i + 1, i + 1 + k, i + k], [m * row + i, m * row + i + k, m * row + i + 1 + k, m * row + i + 1]]; C += [col, col]
    for j in range(m): F += [[j * row, j * row + k, (j + 1) * row + k, (j + 1) * row], [j * row + n, (j + 1) * row + n, (j + 1) * row + n + k, j * row + n + k]]; C += [col, col]
    if side in "NW": F = [f[::-1] for f in F]                      # those two walls turn the hand of (u, z)
    return cloth(name, V, F, C)


def sash_window(name, side, at, c, z0, z1, w, col=SASH, lift=0.0, t=0.2, casing=0.09, room=True):
    """a double-hung window in a cut of the wall: the lining, two sashes one behind the other (the lower drawn up by
    `lift`), the casing, the stool and its apron on the room side, the sill outside. No glass: the world shows as it is."""
    mid = (z0 + z1) / 2.0; b = 0.045; A, B = c - w / 2.0, c + w / 2.0
    with one(name + "_Frame"):
        flat(name + "_LinL", side, at, A, A + 0.025, -t, 0.0, z0, z1, col); flat(name + "_LinR", side, at, B - 0.025, B, -t, 0.0, z0, z1, col)
        flat(name + "_LinT", side, at, A + .025, B - .025, -t, 0.0, z1 - 0.025, z1, col); flat(name + "_SillOut", side, at, A - 0.05, B + 0.05, -t - 0.07, -0.05, z0 - 0.03, z0 + 0.02, shade(col, 0.94))
        for s in (A + 0.025, B - 0.045): flat(f"{name}_Stop{s:.1f}", side, at, s, s + 0.02, -0.055, -0.03, z0 + .02, z1 - .025, shade(col, 0.94))
    a, d = A + 0.025, B - 0.025
    def sash(nm, d0, d1, lo, hi):
        with one(f"{name}_{nm}"):
            flat(nm + "L", side, at, a, a + b, d0, d1, lo, hi, col); flat(nm + "R", side, at, d - b, d, d0, d1, lo, hi, col)
            flat(nm + "B", side, at, a + b, d - b, d0 + .003, d1 - .003, lo, lo + b, col); flat(nm + "T", side, at, a + b, d - b, d0 + .003, d1 - .003, hi - b, hi, col)
            flat(nm + "M", side, at, c - 0.014, c + 0.014, d0 + 0.007, d1 - 0.007, lo + b, hi - b, col)
    sash("SashUpper", -0.145, -0.105, mid - 0.02, z1 - 0.02); sash("SashLower", -0.100, -0.060, z0 + 0.02 + lift, mid + 0.025 + lift)
    if room:
        with one(name + "_Casing"):
            k = casing
            flat(name + "_CL", side, at, A - k, A, 0.0, 0.025, z0 - 0.01, z1, col); flat(name + "_CR", side, at, B, B + k, 0.0, 0.025, z0 - 0.01, z1, col)
            flat(name + "_CT", side, at, A - k - 0.015, B + k + 0.015, 0.0, 0.032, z1, z1 + 0.11, col); flat(name + "_CC", side, at, A - k - 0.03, B + k + 0.03, 0.0, 0.05, z1 + 0.11, z1 + 0.135, col)
            flat(name + "_Stool", side, at, A - k - 0.035, B + k + 0.035, -0.06, 0.11, z0 - 0.035, z0 + 0.002, col); flat(name + "_Apron", side, at, A - k, B + k, 0.0, 0.022, z0 - 0.125, z0 - 0.035, col)


def panel_door(name, axis, x, y, w, h, col, t=0.045, z=0.008, knob=1, brass=BRASS, casing=0.2, trim=None, cut=0.0):
    """a shut door in a wall whose centre line is (x, y): the leaf, six sunk panels a side, round knobs, its lining and
    stops, casing boards on both faces. axis: the way its width runs. `cut` moves the leaf across the wall."""
    trim = trim or col
    def B(nm, a0, a1, c0, c1, z0, z1, c):
        if axis == "X": bx(nm, x + a0, x + a1, y + c0, y + c1, z0, z1, c, chamfer=0.0)
        else: bx(nm, x + c0, x + c1, y + a0, y + a1, z0, z1, c, chamfer=0.0)
    lo = shade(col, 0.80); st = 0.105; hw = w / 2.0; f = cut
    with one(name):
        B(name + "c", -hw, hw, f - t / 2 + 0.010, f + t / 2 - 0.010, z, h, lo)                       # the panels' ground
        rows = ((0.0, 0.20), (0.88, 1.02), (1.62, 1.73), (h - z - 0.12, h - z))                          # rails
        for i, (a, b) in enumerate(rows): B(f"{name}r{i}", -hw + st, hw - st, f - t / 2, f + t / 2, z + a, z + b, col)
        for i, a in enumerate((-hw, hw - st)): B(f"{name}s{i}", a, a + st, f - t / 2, f + t / 2, z, h, col)
        for i, (a, b) in enumerate(((0.20, 0.88), (1.02, 1.62), (1.73, h - z - 0.12))):                  # raised fields
            B(f"{name}m{i}", -st / 2, st / 2, f - t / 2, f + t / 2, z + a, z + b, col)
            for j, u in enumerate((-(hw - st / 2) / 2 - st / 4, (hw - st / 2) / 2 + st / 4)):
                pw = hw - 1.5 * st; B(f"{name}f{i}{j}", u - pw / 2 + 0.035, u + pw / 2 - 0.035, f - t / 2 + 0.004, f + t / 2 - 0.004, z + a + 0.035, z + b - 0.035, col)
    with one(name + "_Frame"):
        H = casing / 2.0
        for i, s in enumerate((-1, 1)):
            B(f"{name}j{i}", min(s * (hw + 0.006), s * (hw + 0.05)), max(s * (hw + 0.006), s * (hw + 0.05)), -H, H, 0.0, h + 0.05, trim)
            B(f"{name}st{i}", min(s * (hw - 0.014), s * (hw + 0.008)), max(s * (hw - 0.014), s * (hw + 0.008)), f - t / 2 - 0.030, f - t / 2 - 0.002, 0.0, h + 0.01, trim)
            for q in (-1, 1): B(f"{name}k{i}{q}", min(s * (hw + 0.02), s * (hw + 0.115)), max(s * (hw + 0.02), s * (hw + 0.115)), min(q * H, q * (H + 0.024)), max(q * H, q * (H + 0.024)), 0.0, h + 0.03, trim)
        B(name + "jt", -hw - 0.006, hw + 0.006, -H, H, h + 0.006, h + 0.05, trim); B(name + "stt", -hw + .014, hw - .014, f - t / 2 - 0.030, f - t / 2 - 0.002, h - 0.014, h + 0.01, trim)
        for q in (-1, 1): B(f"{name}kt{q}", -hw - 0.13, hw + 0.13, min(q * H, q * (H + 0.030)), max(q * H, q * (H + 0.030)), h + 0.03, h + 0.13, trim)
    return knob * (hw - 0.065), f


def knob(name, axis, x, y, z, s, col=BRASS):
    """a round knob on its rose standing out toward s along the axis (X or Y)"""
    rings = [(0.032, 0.0), (0.032, 0.008), (0.012, 0.012), (0.012, 0.030), (0.026, 0.040), (0.030, 0.052), (0.024, 0.064), (0.010, 0.069)]; V, F, n = [], [], 12
    for r, d in rings:
        for i in range(n):
            a = 2 * math.pi * i / n; p = (r * math.cos(a), r * math.sin(a)); V.append((x + s * d, y + p[0], z + p[1]) if axis == "X" else (x + p[0], y + s * d, z + p[1]))
    for k in range(len(rings) - 1):
        for i in range(n): j = (i + 1) % n; F.append([k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i])
    F += [list(range(n)), [(len(rings) - 1) * n + i for i in range(n)]]
    return make_mesh(name, V, F, col)


# ════════════════ OUTSIDE: the Hendersons' lot on Meadowlark Circle and what stands round it ════════════════
#
# One world for his window upstairs and for the kitchen's windows below (build_henderson_kitchen.py calls it too).
# Its own frame: x 0 = the house's west wall, y 0 = the back wall, z 0 = the ground; north is the back yard. The
# lots are 18 m wide and the houses stand 10.5 m behind the sidewalk, as in build_meadowlark_circle.py.

GRASS = (0.35, 0.46, 0.25, 1.0); DIRT = (0.50, 0.42, 0.30, 1.0)
CONCRETE = (0.62, 0.60, 0.56, 1.0); ASPHALT = (0.29, 0.29, 0.31, 1.0)
CEDAR = (0.56, 0.45, 0.33, 1.0); TRIM = (0.88, 0.86, 0.80, 1.0)
PANE = (0.24, 0.28, 0.34, 1.0); PANE_LIT = (0.98, 0.82, 0.52, 1.0)
LEAF = (0.27, 0.39, 0.21, 1.0); BARK = (0.36, 0.29, 0.23, 1.0)
WALLS = ((0.80, 0.74, 0.64, 1.0), (0.70, 0.50, 0.40, 1.0), (0.74, 0.76, 0.72, 1.0), (0.84, 0.78, 0.66, 1.0), (0.66, 0.60, 0.54, 1.0), (0.76, 0.62, 0.50, 1.0))
ROOFS = ((0.36, 0.31, 0.27, 1.0), (0.30, 0.30, 0.32, 1.0), (0.42, 0.34, 0.28, 1.0), (0.34, 0.33, 0.30, 1.0))


class Out:
    def __init__(s, pre, ox, oy, gz): s.pre, s.ox, s.oy, s.gz = pre, ox, oy, gz
    def p(s, x, y, z): return (x + s.ox, y + s.oy, z + s.gz)
    def box(s, nm, x0, x1, y0, y1, z0, z1, col): return bx(f"{s.pre}_{nm}", x0 + s.ox, x1 + s.ox, y0 + s.oy, y1 + s.oy, z0 + s.gz, z1 + s.gz, col, chamfer=0.0)
    def one(s, nm): return one(f"{s.pre}_{nm}")

    def grass(s, nm, x0, x1, y0, y1, cell, z=0.0, col=GRASS, bump=0.0, dry=0.35):
        def c(x, y):
            x, y = x - s.ox, y - s.oy; k = 0.89 + 0.22 * _noise(x / 4.2, y / 4.2, 3); d = dry * max(0.0, _noise(x / 7.0, y / 7.0, 7) - .45) * 1.8
            return tuple(min(1.0, k * (col[i] * (1 - d) + DIRT[i] * d)) for i in range(3)) + (1.0,)
        return soft_floor(f"{s.pre}_{nm}", x0 + s.ox, x1 + s.ox, y0 + s.oy, y1 + s.oy, cell, z + s.gz, c, bump)

    def tree(s, nm, x, y, h, r, seed=0, near=0, col=LEAF, bark=BARK):
        """a broad-leaved tree: a trunk that forks into limbs, a crown of clumps with gaps between them"""
        rnd = lambda i, k=0: _hash(i * 3.7 + seed * 1.31, k * 2.1 + seed, 11); P = s.p
        with s.one(nm):
            fork = h * (0.30 if near else 0.34); tr = 0.030 * h + 0.03; n, rg, sg, sp = ((7, 4, 7, 0), (10, 5, 8, 2), (14, 6, 10, 4))[int(near)]      # near: 0 far off, 1 next door, 2 under the window
            make_taper_cyl(nm + "_T", P(x, y, fork / 2 - 0.15), tr * 1.25, tr * 0.78, fork + 0.5, bark, segments=10 if near else 6); clumps = []
            for i in range(n):
                a = i * 2.399 + seed; q = r * (0.30 + 0.42 * math.sqrt((i + .5) / n)) if i else 0.0; zz = h * (0.52 + 0.34 * (1 - (q / r) ** 1.6) * (0.55 + 0.45 * rnd(i))) if i else h * .86
                clumps.append((x + q * math.cos(a), y + q * math.sin(a), zz, r * (0.36 + 0.12 * rnd(i, 1))))
            for i, (cx, cy, cz, cr) in enumerate(clumps):
                if i % 2 or i == 0: make_tube(f"{nm}_L{i}", [P(x, y, fork * .86), P(x + (cx - x) * .55, y + (cy - y) * .55, fork + (cz - fork) * .46), P(cx, cy, cz)], tr * (.52 if i == 0 else .30 if near else .42), bark, segments=6 if near else 5)
                k = 0.78 + 0.34 * (cz / h - .45) / .5 + 0.10 * rnd(i, 2); make_blob(f"{nm}_C{i}", P(cx, cy, cz), cr, shade(col, k), noise=0.20, seed=seed * 13 + i, rings=rg, segments=sg, squash=0.78)
                for j in range(sp):                                                                      # the ragged edge
                    b = j * 2.399 + i; e = (rnd(i, j + 5) - .35) * 1.1; make_blob(f"{nm}_Crown_S{i}{j}", P(cx + cr * .86 * math.cos(b) * math.cos(e), cy + cr * .86 * math.sin(b) * math.cos(e), cz + cr * .62 * math.sin(e)), cr * (.30 + .16 * rnd(i, j + 9)), shade(col, k * (.88 + .24 * rnd(j, i))), noise=0.24, seed=seed + i * 7 + j, rings=4, segments=6, squash=0.8)

    def shrub(s, nm, x, y, r, h, seed=0, col=LEAF):
        for j in range(3): make_blob(f"{s.pre}_{nm}_{j}", s.p(x + r * .5 * math.cos(j * 2.4 + seed), y + r * .4 * math.sin(j * 2.4 + seed), h * (.40 + .06 * j)), r * (.80 - .10 * j), shade(col, .84 + .12 * j), noise=.20, seed=seed * 5 + j, rings=4, segments=7, squash=h * .62 / r)

    def fence(s, nm, x0, y0, x1, y1, h=1.85, fine=True, gap=None):
        """a cedar fence: boards on two rails, posts, a cap; `gap` (a, b) leaves an opening"""
        L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; al = abs(ux) > .5; bw = 0.145 if fine else 2.4
        def B(tag, a, b, c0, c1, z0, z1, col):
            xa, xb, ya, yb = x0 + ux * a, x0 + ux * b, y0 + uy * a, y0 + uy * b
            if al: s.box(tag, min(xa, xb), max(xa, xb), y0 + c0, y0 + c1, z0, z1, col)
            else: s.box(tag, x0 + c0, x0 + c1, min(ya, yb), max(ya, yb), z0, z1, col)
        with s.one(nm):
            n = int(L / bw)
            for i in range(n):
                a = L * i / n; b = L * (i + 1) / n
                if gap and a > gap[0] and b < gap[1]: continue
                k = _hash(i, 3, len(nm)); B(f"{nm}b{i}", a + .004, b - .004, -0.012 + .008 * (i % 2), 0.012 + .008 * (i % 2), 0.04, h - 0.03 * k * fine, shade(CEDAR, .82 + .30 * k))
            for i in range(int(L / 2.4) + 1): B(f"{nm}p{i}", min(L - .1, i * 2.4), min(L, i * 2.4 + .1), -0.075, 0.075, -0.1, h + 0.05, shade(CEDAR, .74))
            for z in (0.35, h - 0.35): B(f"{nm}r{z:.1f}", 0, L, -0.05, 0.05, z - .045, z + .045, shade(CEDAR, .80))

    def house(s, nm, cx, cy, w, d, front, seed=0, eave=2.9, rise=None, hip=False, fine=2, lit=(1,), garage=True, sides="NSEW"):
        """a tract house: siding, windows with their trim, a roof of shingle courses with eaves, a chimney, vents.
        front: "S" or "N", the side with the door, the porch and the garage; the other side has the patio door. `sides`:
        the walls that are ever seen from the house, the only ones that get windows."""
        wall, roof = WALLS[seed % len(WALLS)], ROOFS[seed % len(ROOFS)]; rise = rise or d * 0.30; x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2; o = 0.55; e = eave
        with s.one(nm):
            s.box(nm + "_B", x0, x1, y0, y1, -0.1, e, wall); s.box(nm + "_F", x0 - .03, x1 + .03, y0 - .03, y1 + .03, -0.1, 0.22, shade(CONCRETE, .8))
            if fine > 1:
                for i in range(1, int(e / .30)): s.box(f"{nm}_l{i}", x0 - .012, x1 + .012, y0 - .012, y1 + .012, i * .30, i * .30 + .035, shade(wall, .82))
            P = s.p; n = (10, 6, 3)[2 - fine] if fine < 3 else 14; E = (x0 - o, x1 + o, y0 - o, y1 + o); hx = (d / 2 + o) * .95 if hip else 0.0; zr = e + rise
            def course(tag, a0, b0, a1, b1):                                       # eave edge a0-b0, ridge edge a1-b1
                for k in range(n):
                    t, u = k / n, min(1.0, (k + 1.12) / n); L = lambda A, B, q, up: (A[0] + (B[0] - A[0]) * q, A[1] + (B[1] - A[1]) * q, A[2] + (B[2] - A[2]) * q + up)
                    c = shade(roof, .86 + .22 * _hash(k, seed, len(tag))); slab4(f"{nm}_r{tag}{k}", P(*L(a0, a1, t, .045)), P(*L(b0, b1, t, .045)), P(*L(b0, b1, u, .012)), P(*L(a0, a1, u, .012)), .10, c)
            ze = e - 0.04
            course("S", (E[0], E[2], ze), (E[1], E[2], ze), (E[0] + hx, cy, zr), (E[1] - hx, cy, zr)); course("N", (E[1], E[3], ze), (E[0], E[3], ze), (E[1] - hx, cy, zr), (E[0] + hx, cy, zr))
            if hip:
                course("W", (E[0], E[3], ze), (E[0], E[2], ze), (E[0] + hx, cy + .02, zr), (E[0] + hx, cy - .02, zr)); course("E", (E[1], E[2], ze), (E[1], E[3], ze), (E[1] - hx, cy - .02, zr), (E[1] - hx, cy + .02, zr))
            else:
                for q, X in ((-1, x0), (1, x1)):
                    k = (rise * (d / 2) / (d / 2 + o)); make_prism(f"{nm}_g{q}", P(X - q * .06, cy, e), [(-d / 2, 0), (d / 2, 0), (0, k - .02)], .12, wall, axis="X")
                    for z in (.45, .9, 1.35):
                        if fine > 1 and z < k - .3: hw = (d / 2) * (1 - z / k); s.box(f"{nm}_gl{q}{z}", X - .012 if q < 0 else X, X if q < 0 else X + .012, cy - hw, cy + hw, e + z, e + z + .035, shade(wall, .82))
                    s.box(f"{nm}_gv{q}", X - .05 if q < 0 else X, X if q < 0 else X + .05, cy - .30, cy + .30, e + k * .45, e + k * .45 + .5, shade(TRIM, .8))
                    XX = X + q * o; [slab4(f"{nm}_rk{q}{v}", P(XX - .05, cy + v * (d / 2 + o), ze + .06), P(XX + .05, cy + v * (d / 2 + o), ze + .06), P(XX + .05, cy, zr + .06), P(XX - .05, cy, zr + .06), .24, TRIM) for v in (-1, 1)]; s.box(f"{nm}_rp{q}", XX - .06, XX + .06, cy - .16, cy + .16, zr - .20, zr + .09, TRIM)
            s.box(nm + "_rc", E[0] + hx, E[1] - hx, cy - .12, cy + .12, zr - .03, zr + .07, shade(roof, .8))
            for q, Y in ((-1, E[2]), (1, E[3])): s.box(f"{nm}_fa{q}", E[0], E[1], Y - .04, Y + .04, ze - .16, ze + .03, TRIM)
            for q, X in ((-1, E[0]), (1, E[1])):
                if hip: s.box(f"{nm}_fb{q}", X - .04, X + .04, E[2], E[3], ze - .16, ze + .03, TRIM)
            s.box(nm + "_so", E[0] + .02, E[1] - .02, E[2] + .02, E[3] - .02, ze - .14, ze - .10, shade(TRIM, .9)) if hip or fine > 1 else None
            chx = cx - w * .22 + (seed % 3) * w * .18; s.box(nm + "_ch", chx - .4, chx + .4, cy + d * .10, cy + d * .10 + .55, e, zr + .75, (0.52, 0.36, 0.29, 1.0)); s.box(nm + "_cc", chx - .48, chx + .48, cy + d * .10 - .08, cy + d * .10 + .63, zr + .75, zr + .85, shade(CONCRETE, .8))
            if fine: [make_cyl(f"{nm}_v{i}", P(cx + vx * w, cy + d * .24 * q, e + rise * .62), .06, rise * .8, (0.44, 0.44, 0.44, 1.0), segments=6) for i, (vx, q) in enumerate(((.30, 1), (.08, 1), (-.33, -1)))]
            # windows and doors, round the house
            def pane(tag, side, u, z0, z1, ww, on, cross=True):
                if side not in sides: return
                def B(t, a, b, c0, c1, za, zb, col):
                    if side in "NS": q = 1 if side == "N" else -1; Y = y1 if q > 0 else y0; s.box(t, a, b, min(Y + q * c0, Y + q * c1), max(Y + q * c0, Y + q * c1), za, zb, col)
                    else: q = 1 if side == "E" else -1; X = x1 if q > 0 else x0; s.box(t, min(X + q * c0, X + q * c1), max(X + q * c0, X + q * c1), a, b, za, zb, col)
                k = .10; B(tag + "a", u - ww / 2 - k, u - ww / 2, 0, .05, z0 - k, z1 + k, TRIM); B(tag + "b", u + ww / 2, u + ww / 2 + k, 0, .05, z0 - k, z1 + k, TRIM); B(tag + "c", u - ww / 2, u + ww / 2, 0, .05, z1, z1 + k, TRIM); B(tag + "d", u - ww / 2 - k - .04, u + ww / 2 + k + .04, 0, .09, z0 - k, z0, TRIM)
                B(tag + "p", u - ww / 2, u + ww / 2, 0, .02, z0, z1, PANE_LIT if on else shade(PANE, .85 + .3 * _hash(u, z0, seed)))
                if on: B(tag + "q", u - ww / 2, u - ww * .22, .02, .026, z0, z1, shade(PANE_LIT, .72)); B(tag + "q2", u + ww * .26, u + ww / 2, .02, .026, z0, z1, shade(PANE_LIT, .72))
                if cross: B(tag + "m", u - .02, u + .02, .02, .045, z0, z1, TRIM); B(tag + "n", u - ww / 2, u + ww / 2, .02, .045, (z0 + z1) / 2 - .02, (z0 + z1) / 2 + .02, TRIM)
            back = "N" if front == "S" else "S"; m = 1 if front == "S" else -1; storeys = (0.0,) + ((2.9,) if e > 4.5 else ()); k = 0
            for z in storeys:
                for u, ww, z0, z1 in ((-.36, 1.5, .95, 2.15), (-.12, 1.0, 1.05, 2.1), (.33, 1.5, .95, 2.15)): pane(f"{nm}_wb{k}", back, cx + u * w * m, z + z0, z + z1, ww, k in lit); k += 1
            pane(nm + "_pd", back, cx + .11 * w * m, .12, 2.15, 1.7, k in lit); k += 1
            for z in storeys:
                for u, ww in ((-.05, 1.5), (.36, 1.4)) if garage and not z else ((-.34, 1.4), (-.05, 1.4), (.36, 1.4)): pane(f"{nm}_wf{k}", front, cx + u * w * m, z + .95, z + 2.15, ww, k in lit); k += 1
            for side in "EW":
                for v in (-.22, .22): pane(f"{nm}_ws{side}{v}", side, cy + v * d, 1.05, 2.05, .9, k in lit); k += 1
            if front not in sides: return
            q = -1 if front == "S" else 1; Y = y0 if q < 0 else y1; D = lambda t, a, b, c0, c1, za, zb, col: s.box(t, a, b, min(Y + q * c0, Y + q * c1), max(Y + q * c0, Y + q * c1), za, zb, col)
            du = cx + .15 * w * m; D(nm + "_dt", du - .60, du + .60, 0, .05, 0, 2.25, TRIM); D(nm + "_do", du - .47, du + .47, .02, .07, .10, 2.12, (0.40, 0.27, 0.20, 1.0)); D(nm + "_st", du - 1.2, du + 1.2, 0, 1.6, 0, .16, CONCRETE)
            D(nm + "_pr", du - 1.5, du + 1.5, 0, 1.9, 2.45, 2.60, shade(roof, .9)); [D(f"{nm}_pp{i}", du + v - .06, du + v + .06, 1.65, 1.77, .16, 2.45, TRIM) for i, v in enumerate((-1.3, 1.3))]
            if garage:
                gu = cx - .33 * w * m; D(nm + "_gt", gu - 1.45, gu + 1.45, 0, .06, 0, 2.42, TRIM); D(nm + "_gd", gu - 1.3, gu + 1.3, .03, .08, 0, 2.28, (0.80, 0.78, 0.73, 1.0)); [D(f"{nm}_gp{i}", gu - 1.3, gu + 1.3, .08, .095, .53 + i * .56, .56 + i * .56, (0.62, 0.60, 0.56, 1.0)) for i in range(3)]

    def lamp(s, nm, x, y, h=6.4, to=1):
        """a street light: its pole, its arm over the street (`to` +1 north, -1 south), its head"""
        with s.one(nm):
            make_taper_cyl(nm + "_p", s.p(x, y, h / 2), .10, .065, h, (0.46, 0.46, 0.47, 1.0), segments=8); make_cyl(nm + "_b", s.p(x, y, .12), .17, .24, CONCRETE, segments=8)
            make_tube(nm + "_a", [s.p(x, y, h - .05), s.p(x, y + to * .7, h + .32), s.p(x, y + to * 1.7, h + .38)], .05, (0.46, 0.46, 0.47, 1.0), segments=6); s.box(nm + "_h", x - .14, x + .14, y + to * 2.0 - .36, y + to * 2.0 + .36, h + .28, h + .44, (0.40, 0.40, 0.42, 1.0)); s.box(nm + "_l", x - .10, x + .10, y + to * 2.0 - .28, y + to * 2.0 + .28, h + .22, h + .28, (1.0, 0.88, 0.62, 1.0))

    def street(s, nm, x0, x1, y0, y1, walks=1.5, south=(), north=()):
        """an east-west street y0..y1 with curbs and sidewalks; south / north: (a, b) where a drive cuts that curb"""
        s.box(nm, x0, x1, y0, y1, -.12, -.04, ASPHALT); s.box(nm + "_Patch", x0 + (x1 - x0) * .38, x0 + (x1 - x0) * .43, y0 + .9, y0 + 3.1, -.05, -.03, shade(ASPHALT, .8))
        for k, (a, b, cuts) in enumerate(((y0 - .16, y0, south), (y1, y1 + .16, north))):
            with s.one(f"{nm}_Curb_{k}"):
                cur = x0
                for u, v in list(sorted(cuts)) + [(x1, x1)]: s.box(f"c{k}{u:.0f}", cur, u, a, b, -.12, .05, shade(CONCRETE, .9)); (s.box(f"l{k}{u:.0f}", u, v, a, b, -.12, -.01, shade(CONCRETE, .84)) if v > u else None); cur = v
        with s.one(nm + "_Walks"):
            n = int((x1 - x0) / 3.0)
            for k, (a, b) in enumerate(((y0 - .16 - walks, y0 - .16), (y1 + .16, y1 + .16 + walks))):
                s.box(f"{nm}w{k}", x0, x1, a, b, -.10, .03, shade(CONCRETE, .86)); [s.box(f"{nm}w{k}{i}", x0 + 3.0 * i + .03, x0 + 3.0 * i + 2.97, a, b, .02, .04, shade(CONCRETE, .94 + .10 * _hash(i, k, 2))) for i in range(n)]

    def treeline(s, nm, pts, h=(7.0, 12.0), step=5.0, col=(0.21, 0.30, 0.19, 1.0), seed=0):
        """the trees that close the view: a run of crowns down to the ground"""
        with s.one(nm):
            i = 0
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                L = math.hypot(xb - xa, yb - ya); n = max(1, int(L / step))
                for k in range(n):
                    t = (k + .5) / n; hh = h[0] + (h[1] - h[0]) * _hash(i, seed, 4); r = step * (.62 + .30 * _hash(i, seed, 6)); x, y = xa + (xb - xa) * t, ya + (yb - ya) * t + 3.0 * (_hash(i, seed, 8) - .5)
                    make_blob(f"{nm}{i}", s.p(x, y, hh * .50), r, shade(col, .84 + .34 * _hash(i, seed, 9)), noise=.17, seed=seed + i, rings=5, segments=7, squash=hh * .54 / r); i += 1


def henderson_outside(pre, ox, oy, gz, *, north=True, west=True, south=None, drives=(), across=()):
    """The world round the house. (ox, oy, gz) puts its corner (the back wall's west end, on the ground) into the
    caller's frame. south: (x0, x1), how much of Meadowlark Circle itself is wanted, or None; drives / across: where
    drives cut its near and its far curb."""
    O = Out(pre, ox, oy, gz); G = O.grass; FY = -5.7                                    # the house front
    # ── the ground, near to far
    G("Yard", -4.5, 24.0, 0.0, 15.0, .75, col=GRASS, bump=.06)
    if west: G("Side_Yard", -4.5, 0.0, -8.0, 0.0, .75, col=shade(GRASS, .94)); G("Yard_1408", -22.5, -4.5, -8.0, 15.0, 1.5, z=-.01, col=shade(GRASS, 1.04))
    G("Yards_N", -70.0, 90.0, 15.0, 44.0, 3.2, z=-.02, col=shade(GRASS, .97)); G("Land_N", -110.0, 130.0, 51.0, 130.0, 8.0, z=-.03, col=shade(GRASS, .92))
    if west: G("Land_W", -110.0, -22.5, -90.0, 15.0, 7.0, z=-.03, col=shade(GRASS, .95)); G("Land_NW", -110.0, -70.0, 15.0, 51.0, 8.0, z=-.03, col=shade(GRASS, .93))
    # ── his own back yard: the patio, the grill, two chairs, the path to the shed
    with O.one("Patio"):
        O.box("Patio_Slab", 3.4, 10.4, 0.0, 3.7, -.10, .035, shade(CONCRETE, .84))
        for i in range(5):
            for j in range(3): O.box(f"Patio_{i}{j}", 3.42 + 1.4 * i, 4.78 + 1.4 * i, .02 + 1.23 * j, 1.21 + 1.23 * j, .03, .05, shade(CONCRETE, .92 + .14 * _hash(i, j, 1)))
    O.box("Back_Stoop", 4.45, 6.05, 0.0, 1.15, -.1, .30, shade(CONCRETE, .90)); O.box("Back_Stoop_Step", 4.65, 5.85, 1.15, 1.50, -.1, .17, shade(CONCRETE, .96))
    with O.one("Path"):
        for i in range(7): k = _hash(i, 1, 5); make_cyl(f"path{i}", O.p(9.6 + i * .52 + .16 * k, 4.4 + i * 1.03, .03), .27 + .05 * k, .05, shade(CONCRETE, .84 + .2 * k), segments=9)
    with O.one("Grill"):
        gx, gy = 9.5, 2.9; make_blob("gl", O.p(gx, gy, .93), .30, (0.15, 0.15, 0.16, 1.0), noise=0, rings=8, segments=14, squash=.62); make_lathe("gr", O.p(gx, gy, .90), [(.31, 0), (.325, .012), (.31, .03), (.29, .03), (.29, 0)], (0.42, 0.42, 0.43, 1.0), segments=14, loop=True)
        for i in range(3): a = i * 2.094 + .4; make_tube(f"gg{i}", [O.p(gx + .12 * math.cos(a), gy + .12 * math.sin(a), .80), O.p(gx + .30 * math.cos(a), gy + .30 * math.sin(a), .04)], .016, (0.42, 0.42, 0.43, 1.0))
        make_tube("gh", [O.p(gx - .08, gy - .10, 1.10), O.p(gx, gy - .12, 1.16), O.p(gx + .08, gy - .10, 1.10)], .013, CEDAR)
    for i, (x, y, yaw) in enumerate(((4.7, 2.5, 2.6), (6.3, 2.8, 3.6))):
        with O.one(f"Yard_Chair_{i}"):
            X, Y, _z = O.p(x, y, 0); at = _local(X, Y, yaw); g = (0.30, 0.40, 0.36, 1.0); z = gz + .05
            make_rot_box("s", (*at(0, 0), z + .40), (.50, .48, .035), g, yaw=yaw); make_rot_box("b", (*at(0, .27), z + .70), (.50, .035, .52), g, yaw=yaw, roll=-.20)
            for a in (-.25, .25): make_tube(f"l{a}", [(*at(a, -.24), z), (*at(a, -.26), z + .60), (*at(a, .26), z + .62)], .016, TRIM); make_tube(f"m{a}", [(*at(a, .30), z), (*at(a, .20), z + .42), (*at(a, .33), z + .94)], .016, TRIM); make_rot_box(f"a{a}", (*at(a, 0), z + .625), (.055, .50, .025), TRIM, yaw=yaw)
    # the garden shed at the back of the yard; behind it the patch of gravel and the empty terra-cotta pot (ch20)
    sx, sy, sw, sd, sh = 13.6, 11.7, 3.2, 2.5, 2.15
    with O.one("Shed"):
        c = (0.50, 0.44, 0.36, 1.0); O.box("sb", sx - sw / 2, sx + sw / 2, sy - sd / 2, sy + sd / 2, .05, sh, c); O.box("sf", sx - sw / 2 - .1, sx + sw / 2 + .1, sy - sd / 2 - .1, sy + sd / 2 + .1, -.1, .08, shade(CONCRETE, .8))
        for i in range(17): O.box(f"sv{i}", sx - sw / 2 + .19 * i, sx - sw / 2 + .19 * i + .03, sy - sd / 2 - .018, sy + sd / 2 + .018, .08, sh, shade(c, .80))
        for i in range(13): O.box(f"su{i}", sx - sw / 2 - .018, sx + sw / 2 + .018, sy - sd / 2 + .19 * i, sy - sd / 2 + .19 * i + .03, .08, sh, shade(c, .80))
        zr = sh + 1.0
        for q in (-1, 1):
            for k in range(6): t, u = k / 6, min(1, (k + 1.15) / 6); e = lambda v, up: (sy + q * (sd / 2 + .3) * (1 - v), sh - .06 + (zr - sh + .06) * v + up); a, b = e(t, .04), e(u, .01); slab4(f"sr{q}{k}", O.p(sx - sw / 2 - .25, a[0], a[1]), O.p(sx + sw / 2 + .25, a[0], a[1]), O.p(sx + sw / 2 + .25, b[0], b[1]), O.p(sx - sw / 2 - .25, b[0], b[1]), .07, shade((0.40, 0.36, 0.32, 1.0), .88 + .2 * _hash(k, q, 3)))
            make_prism(f"sg{q}", O.p(sx + q * (sw / 2 - .05), sy, sh), [(-sd / 2, -.05), (sd / 2, -.05), (0, .82)], .10, c, axis="X")
        for i, a in enumerate((-.62, .02)):
            O.box(f"sd{i}", sx + a, sx + a + .60, sy - sd / 2 - .06, sy - sd / 2 - .01, .12, 1.95, (0.42, 0.46, 0.42, 1.0)); O.box(f"se{i}", sx + a, sx + a + .60, sy - sd / 2 - .08, sy - sd / 2 - .05, 1.0, 1.10, TRIM); O.box(f"sh{i}", sx + a, sx + a + .60, sy - sd / 2 - .08, sy - sd / 2 - .05, .25, .35, TRIM); O.box(f"si{i}", sx + a, sx + a + .60, sy - sd / 2 - .08, sy - sd / 2 - .05, 1.74, 1.84, TRIM)
    soft_floor(f"{pre}_Gravel", sx - 1.5 + ox, sx + 1.5 + ox, sy + sd / 2 + .15 + oy, 14.7 + oy, .22, .04 + gz, lambda x, y: shade((0.60, 0.57, 0.52, 1.0), .72 + .5 * _hash(round(x * 5), round(y * 5), 2)))
    make_lathe(f"{pre}_Empty_Pot", O.p(sx - .5, sy + 2.2, .03), [(0, 0), (.10, 0), (.16, .24), (.18, .24), (.18, .30), (.155, .30), (.14, .06), (0, .06)], (0.68, 0.40, 0.27, 1.0), segments=14)
    # ── the fences, and what grows along them
    O.fence("Fence_N", -4.5, 15.0, 24.0, 15.0); O.fence("Fence_W", -4.5, -4.6, -4.5, 15.0); O.fence("Fence_E", 24.0, 0.0, 24.0, 15.0, fine=False)
    O.fence("Fence_N_1408", -22.5, 15.0, -4.6, 15.0, fine=False); O.fence("Fence_1408", -22.5, -4.0, -22.5, 15.0, fine=False); O.fence("Fence_N_1402", -40.5, 15.0, -22.6, 15.0, fine=False); O.fence("Fence_N_1420", 24.1, 15.0, 42.0, 15.0, fine=False); O.fence("Fence_N_1428", 42.1, 15.0, 60.0, 15.0, fine=False)
    with O.one("Bed_Edge"):
        for i in range(20): k = _hash(i, 2, 2); make_blob(f"be{i}", O.p(-3.35 + .06 * k, 5.6 + i * .42, .05), .15 + .05 * k, shade(CONCRETE, .74 + .3 * k), noise=.2, seed=i, rings=4, segments=7, squash=.7)
    G("Bed_Soil", -4.4, -3.4, 5.4, 14.0, .5, z=.03, col=(0.34, 0.26, 0.19, 1.0), dry=0.0)
    with O.one("Shrubs"):
        for i in range(7): O.shrub(f"sh{i}", -3.95 + .15 * (i % 2), 6.2 + i * 1.15, .52 + .10 * _hash(i, 4), .85 + .45 * _hash(i, 5), seed=i, col=shade(LEAF, .9 + .3 * _hash(i, 6)))
        for i, (x, y) in enumerate(((17.0, 14.1), (18.3, 14.2), (19.7, 14.0), (21.2, 14.1), (10.6, 14.2), (9.3, 14.1), (22.9, 11.0), (22.8, 8.6))): O.shrub(f"si{i}", x, y, .62, 1.15 + .3 * _hash(i, 8), seed=i + 20)
    O.tree("Yard_Tree", 1.3, 9.6, 8.2, 2.9, seed=3, near=2); O.tree("Yard_Tree_E", 20.6, 6.8, 6.6, 2.2, seed=5, near=1, col=(0.32, 0.42, 0.24, 1.0))
    make_lathe(f"{pre}_Tree_Ring", O.p(1.3, 9.6, -.02), [(0, 0), (1.12, 0), (1.10, .07), (.96, .085), (.90, .055), (0, .075)], (0.36, 0.28, 0.20, 1.0), segments=20)
    # ── next door to the west: 1408, its yard; the air conditioner and the bins in the gap
    if west or north:
        O.house("House_1408", -13.4, -4.6, 11.6, 8.2, "S", seed=1, fine=3, lit=(0, 9), sides="NE")
        O.tree("Tree_1408", -10.5, 9.0, 7.0, 2.5, seed=8, near=1, col=(0.24, 0.36, 0.20, 1.0)); O.box("Patio_1408", -16.5, -11.0, -.5, 2.6, -.1, .04, shade(CONCRETE, .9))
        with O.one("Trampoline_1408"):
            make_lathe("tm", O.p(-17.6, 8.4, .82), [(1.62, 0), (1.72, .02), (1.72, .07), (1.62, .07)], (0.24, 0.34, 0.52, 1.0), segments=20, loop=True); make_cyl("tn", O.p(-17.6, 8.4, .85), 1.63, .03, (0.13, 0.13, 0.14, 1.0), segments=20)
            for i in range(6): a = i * math.pi / 3; make_tube(f"tl{i}", [O.p(-17.6 + 1.66 * math.cos(a), 8.4 + 1.66 * math.sin(a), .84), O.p(-17.6 + 1.66 * math.cos(a), 8.4 + 1.66 * math.sin(a), 0)], .025, (0.56, 0.57, 0.58, 1.0))
    if west:
        O.box("AC_Pad", -1.5, -.45, -2.6, -1.5, -.05, .08, CONCRETE)
        with O.one("AC_Unit"):
            O.box("ab", -1.4, -.55, -2.5, -1.6, .08, .86, (0.66, 0.65, 0.60, 1.0)); [O.box(f"af{i}", -1.415, -.535, -2.515, -1.585, .16 + i * .075, .185 + i * .075, (0.50, 0.49, 0.46, 1.0)) for i in range(9)]; make_cyl("ag", O.p(-.975, -2.05, .87), .34, .05, (0.36, 0.36, 0.36, 1.0), segments=16)
        for i in range(2):
            with O.one(f"Bin_{i}"): x = -.75; y = -4.9 - i * .8; make_prism("bb", O.p(x, y, .55), [(-.24, -.50), (.24, -.50), (.30, .45), (-.30, .45)], .56, ((0.20, 0.30, 0.24, 1.0), (0.24, 0.32, 0.46, 1.0))[i], axis="Y"); O.box("bl", x - .33, x + .33, y - .31, y + .31, 1.00, 1.07, ((0.17, 0.26, 0.21, 1.0), (0.21, 0.28, 0.40, 1.0))[i])
        O.box("Gate_Walk", -4.4, -2.0, -8.0, -4.0, -.05, .025, shade(CONCRETE, .92)); O.house("House_1402", -31.4, -4.6, 11.6, 8.2, "S", seed=2, fine=2, hip=True, lit=(2, 8), sides="NE"); O.tree("Tree_1402", -28.5, 7.5, 8.4, 3.0, seed=12); O.tree("Tree_1402_B", -36.5, 5.0, 6.8, 2.4, seed=14)
        # Prairie View at the block's end, and the houses past it
        O.box("Prairie_View", -51.0, -44.0, -90.0, 130.0, -.12, -.02, ASPHALT); [O.box(f"Prairie_Walk_{i}", a, a + 1.5, -90.0, 130.0, -.10, .02, shade(CONCRETE, .92)) for i, a in enumerate((-52.7, -43.8))]
        for i, y in enumerate((-22.0, -4.0, 14.0, 32.0)): O.house(f"House_PV_{i}", -65.0, y, 11.0, 8.4, "S", seed=4 + i, fine=1, hip=i % 2 == 0, lit=(i, 6, 7, 8), eave=5.6 if i == 1 else 2.9, sides="E")
        for i, (x, y, h) in enumerate(((-56.0, -13.0, 7.5), (-55.5, 5.5, 6.5), (-57.0, 24.0, 8.0), (-72.0, 4.0, 9.5), (-73.0, -14.0, 9.0), (-41.0, -12.5, 6.5), (-42.0, 9.0, 7.0))): O.tree(f"Tree_PV_{i}", x, y, h, h * .36, seed=30 + i)
        O.lamp("Lamp_PV_0", -52.9, 9.0, to=1); O.treeline("Treeline_W", [(-88.0, -92.0), (-90.0, -30.0), (-92.0, 30.0), (-88.0, 100.0)], seed=2, step=6.0)
    # ── the houses that back onto the yard, their street, the houses across it, the roofs and the trees past them
    if north:
        for i, (x, two, hip) in enumerate(((-41.0, 0, 1), (-23.0, 0, 0), (-5.4, 0, 1), (13.2, 1, 0), (31.0, 0, 0), (49.0, 0, 1))): O.house(f"House_N{i}", x, 28.0, 11.8, 8.4, "N", seed=(3, 0, 2, 5, 4, 1)[i], fine=2 if abs(x - 4) < 28 else 1, hip=bool(hip), lit=((1, 9), (3,), (0, 2), (4, 5), (1,), (3,))[i], eave=5.7 if two else 2.9, sides="SEW" if abs(x - 4) < 28 else "S")
        for i, (x, y, h) in enumerate(((-13.8, 21.0, 7.6), (4.2, 25.5, 8.2), (22.4, 20.5, 7.0), (-31.5, 22.0, 8.4), (40.0, 22.0, 7.8), (-1.5, 18.2, 4.2), (8.8, 38.5, 6.6), (-15.0, 38.0, 6.8), (27.0, 38.5, 6.4))): O.tree(f"Tree_N{i}", x, y, h, h * .36, seed=50 + i, near=int(i in (0, 1)))
        for i, x in enumerate((-32.0, -14.2, 4.0, 22.4, 40.0)): O.fence(f"Fence_NN{i}", x, 15.2, x, 24.0, fine=False)
        O.street("Street_N", -43.8, 90.0, 44.0, 51.0, south=[(x - 1.6, x + 1.6) for x in (-19.1, -1.5, 17.1, 34.9)]); [O.box(f"Drive_N{i}", x - 1.5, x + 1.5, 32.2, 42.4, -.06, .02, shade(CONCRETE, .95)) for i, x in enumerate((-19.1, -1.5, 17.1, 34.9))]
        O.lamp("Lamp_N0", 4.6, 43.7, to=1); O.lamp("Lamp_N1", -27.0, 43.7, to=1); O.lamp("Lamp_N2", 36.0, 43.7, to=1)
        for i, x in enumerate((-33.0, -14.5, 3.5, 21.5, 39.5, 57.5)): O.house(f"House_NN{i}", x, 66.0, 11.6, 8.2, "S", seed=i + 1, fine=1, hip=i % 2 == 1, lit=((8,), (9, 7), (6, 8), (7,), (9,), (8,))[i], eave=5.7 if i in (1, 4) else 2.9, sides="S")
        for i, (x, y, h) in enumerate(((-24.0, 57.5, 7.4), (-5.5, 58.5, 7.0), (12.5, 57.0, 7.8), (31.0, 58.0, 7.0), (-24.0, 74.0, 9.6), (-4.0, 75.0, 10.2), (13.0, 74.0, 9.4), (31.0, 75.0, 10.0), (49.0, 74.0, 9.6))): O.tree(f"Tree_NN{i}", x, y, h, h * .35, seed=70 + i)
        O.treeline("Treeline_N", [(-92.0, 98.0), (-40.0, 101.0), (20.0, 99.0), (80.0, 101.0), (112.0, 92.0)], seed=5, step=6.0); O.treeline("Treeline_NE", [(74.0, 90.0), (78.0, 50.0), (76.0, 10.0)], seed=9, step=6.0)
    # ── Meadowlark Circle itself, in front of the house
    if south:
        a, b = south; V = lambda v: FY - v; G("Front_Lawns", a, b, V(10.35), V(0.0), 1.1 if b - a < 80 else 1.3, z=-.005, col=GRASS, bump=0.0)
        O.street("Meadowlark", a, b, V(19.0), V(12.0), south=across, north=drives); G("Lawns_S", a, b, V(38.0), V(20.65), 2.2, z=-.01, col=shade(GRASS, .98)); G("Land_S", a - 25, b + 25, V(112.0), V(38.0), 8.0, z=-.03, col=shade(GRASS, .92))
    return O


# ════════════════ HIS ROOM ════════════════

def build_shell():
    make_box("Floor_Slab", (0.0, ROOM_D / 2.0, -0.055), (ROOM_W + 0.4, ROOM_D + 0.4, 0.09), shade(COL_CARPET, .8))
    # wall-to-wall carpet, no seams (2026-10-08: "puts the phone face-down on the carpet"): one sheet, its nap
    # brushed two ways, paler where he walks from the door to the bed
    def nap(x, y):
        k = .93 + .13 * _noise(x * 1.1, y * 1.1, 1); d = abs((x - .1) * .88 + (y - .3) * .36) if y < 2.6 else 9; k += .06 * max(0.0, 1 - d / .55)
        return shade(COL_CARPET, k)
    soft_floor("Floor_Carpet", -2.35, 2.35, 0.0, 5.05, .16, 0.0, nap)
    # the W wall gets a window over the bed's foot (2026-10-21, the Deck:
    # "interiors need more windows"): the side yard and the neighbour's
    # roof. The N window stays THE window the prose opens ("Through the
    # open window, the cicadas are loud").
    sq = square_edges(); sq.__enter__()
    make_wall_with_openings("Wall_W", (-ROOM_W/2.0, ROOM_D/2.0 + .05, 0), length=ROOM_D+0.3, height=CEIL, axis='Y',
                            palette=PAL_WALL, baseboard_face_sign=+1, openings=[WIN_W])
    make_wall_with_openings("Wall_E", (+ROOM_W/2.0, ROOM_D/2.0 + .05, 0), length=ROOM_D+0.3, height=CEIL, axis='Y',
                            palette=PAL_WALL, baseboard_face_sign=-1, openings=[CLOSET])
    make_wall_with_openings("Wall_N", (0.0, ROOM_D, 0), length=ROOM_W+0.4, height=CEIL, axis='X',
                            palette=PAL_WALL, baseboard_face_sign=-1, openings=[WIN_N])   # cut 2026-10-07: the window was a pane on a solid wall; 2026-11-10: 1.50 x 1.30 (was 1.20 x 1.00)
    # the S wall, one doorway in it (draft 6: the wall, the jamb blocks and the two infill walls lay in the same
    # place and drew as black panels either side of the door)
    dw = 0.49
    make_wall("Wall_S_W", (-(ROOM_W/2 + .2 + dw) / 2, 0.0, 0), length=ROOM_W/2 + .2 - dw, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1)
    make_wall("Wall_S_E", (+(ROOM_W/2 + .2 + dw) / 2, 0.0, 0), length=ROOM_W/2 + .2 - dw, height=CEIL, axis='X', palette=PAL_WALL, baseboard_face_sign=+1)
    make_box("Wall_S_AboveDoor", (0.0, 0.0, (2.08 + CEIL) / 2), (2 * dw, 0.20, CEIL - 2.08), PAL_WALL["wall"])
    make_ceiling("Ceil", (0.0, ROOM_D/2.0, CEIL), size_x=ROOM_W+0.4, size_y=ROOM_D+0.4, with_grid=False, with_stains=False)
    sq.__exit__()
    # the crown in one length a wall
    for nm, sd, at, a, b in (("Crown_W", "W", -2.30, .10, ROOM_D - .10), ("Crown_E", "E", 2.30, .10, ROOM_D - .10), ("Crown_N", "N", ROOM_D - .10, -2.3, 2.3), ("Crown_S", "S", .10, -2.3, 2.3)):
        with one(nm):
            for i, (d, z0, z1) in enumerate(((.022, CEIL - .115, CEIL), (.045, CEIL - .075, CEIL), (.07, CEIL - .035, CEIL))): flat(f"{nm}{i}", sd, at, a, b, 0, d, z0, z1, shade(COL_WOOD, .92 + .08 * i))


def build_bed():
    # A twin on a frame (draft 5, 2026-10-10: "sits on the edge of the bed",
    # "sitting on the floor with his back against his bed" — not a futon).
    bx_, by = -ROOM_W/4.0, ROOM_D - 0.15 - 0.92   # head to the N wall (2026-09-10)
    make_bed("Bed", bx_, by, head="+Y", w=1.10, d=1.96, style="frame",
             frame_col=(0.28, 0.22, 0.18, 1.0), mattress_col=(0.72, 0.66, 0.60, 1.0),
             blanket_col=COL_BLANKET, pillow_col=(0.86, 0.78, 0.66, 1.0), pillows=1, made=True, headboard=False, blanket=False)
    with one("Bed_Headboard"):                                     # in front of the wall, under the window's apron (the kit's stood inside the wall)
        c = (0.28, 0.22, 0.18, 1.0); bx("h0", bx_ - .57, bx_ - .50, 4.94, 4.995, 0, .80, c); bx("h1", bx_ + .50, bx_ + .57, 4.94, 4.995, 0, .80, c); bx("h2", bx_ - .57, bx_ + .57, 4.935, 4.997, .765, .815, shade(c, 1.12)); bx("h3", bx_ - .50, bx_ + .50, 4.955, 4.985, .33, .40, c); [bx(f"h{i+4}", bx_ - .47 + i * .1575, bx_ - .36 + i * .1575, 4.96, 4.98, .39, .77, c) for i in range(6)]
    # the covers as cloth (draft 6: the kit's were a slab with two loose side pieces, and the sheet a board with
    # corners): a sheet that follows the mattress, one blanket over the top, both sides and the foot
    if bpy is not None and "Bed_Sheet" in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects["Bed_Sheet"], do_unlink=True)
    make_soft_box("Bed_Sheet", (bx_, by, .528), (.975, 1.835, .056), (0.93, 0.92, 0.88, 1.0), round=.22, rings=6, segments=20)
    half = [(.508, .375), (.514, .43), (.510, .495), (.496, .540), (.455, .568), (.34, .577), (.20, .580), (.07, .582)]; prof = [(-a, z) for a, z in half] + [(a, z) for a, z in reversed(half)]
    rows = [(3.092, .375), (3.088, .44), (3.092, .505), (3.108, .548), (3.15, .570)] + [(3.20 + .068 * k, 9) for k in range(16)]; V, F, C = [], [], []; m, n = len(rows), len(prof)
    for inner in (0, 1):
        for y, cap in rows:
            for a, z in prof:
                w = .010 * (_noise(a * 6, y * 5, 4) - .5) + .006 * math.sin(y * 17 + a * 5); z = min(z, cap) + (w if cap > 1 and z > .55 else 0); a = a + (.012 * math.sin(y * 21) * (1 if a > 0 else -1) if z < .5 else 0); V.append((bx_ + a * (1 - .03 * inner), y + .012 * inner * (cap < 1), z - .012 * inner))
    k = m * n; stripe = {8: (0.74, 0.52, 0.36, 1.0), 10: (0.26, 0.18, 0.22, 1.0), 12: (0.74, 0.52, 0.36, 1.0)}
    for j in range(m - 1):
        for i in range(n - 1):
            a = j * n + i; F.append([a, a + 1, a + n + 1, a + n]); C.append(stripe.get(j, COL_BLANKET)); F.append([a + k, a + n + k, a + n + 1 + k, a + 1 + k]); C.append(shade(COL_BLANKET, .8))
    for i in range(n - 1): t = (m - 1) * n + i; F += [[i, i + k, i + 1 + k, i + 1], [t, t + 1, t + 1 + k, t + k]]; C += [COL_BLANKET] * 2
    for j in range(m - 1): a, b = j * n, j * n + n - 1; F += [[a, a + n, a + n + k, a + k], [b, b + k, b + n + k, b + n]]; C += [COL_BLANKET] * 2
    cloth("Bed_Blanket", V, F, C)
    # its top edge folded back
    fold = [(4.10, .000), (4.115, .017), (4.17, .021), (4.23, .020), (4.262, .015), (4.270, -.004)]; q = len(fold); V = [(bx_ + a * (1.012 if z < .5 else 1.006), y, z + up) for y, up in fold for a, z in prof]; F = [[b * n + i, b * n + i + 1, b * n + n + i + 1, b * n + n + i] for b in range(q - 1) for i in range(n - 1)]
    cloth("Bed_Blanket_Roll", V, F, [(0.62, 0.40, 0.34, 1.0)] * len(F))
    make_soft_box("Bed_Pillow_Back", (bx_ + .16, by + .80, .70), (.58, .16, .34), (0.42, 0.34, 0.40, 1.0), round=.5, puff=.1)
    with one("Bed_Under_Box"): bx("ub", bx_ - .34, bx_ + .10, 3.45, 4.10, .0, .20, (0.62, 0.50, 0.36, 1.0)); bx("ul", bx_ - .36, bx_ + .12, 3.43, 4.12, .16, .225, (0.56, 0.45, 0.32, 1.0))
    with one("Bed_Under_Records"): bx("uc", bx_ + .16, bx_ + .46, 3.60, 4.20, .0, .17, (0.24, 0.24, 0.28, 1.0)); bx("ud", bx_ + .145, bx_ + .475, 3.585, 4.215, .15, .19, (0.20, 0.20, 0.24, 1.0))


def build_desk_lamp():
    # Desk doubles as the turntable / gear bench. "He puts the notebook back in the desk drawer" (ch14)
    dx, dy = +ROOM_W/4.0, ROOM_D - 0.45   # 13 cm off the N wall (2026-09-07: it stood mid-room)
    make_chamfer_box("Desk_Top", (dx, dy, 0.74), (1.04, 0.62, 0.04), COL_WOOD, chamfer=.012)
    for li in range(4):
        lx, ly = dx+(-0.45,+0.45,-0.45,+0.45)[li], dy+(-0.25,-0.25,+0.25,+0.25)[li]
        make_taper_cyl(f"Desk_Leg_{li}", (lx, ly, 0.36), .020, .032, .72, shade(COL_WOOD, .92), segments=10)
    with one("Desk_Apron"):
        c = shade(COL_WOOD, .84)
        bx("a0", dx - .45, dx + .45, dy + .235, dy + .26, .60, .72, c); bx("a1", dx - .465, dx - .44, dy - .25, dy + .25, .60, .72, c); bx("a2", dx + .44, dx + .465, dy - .25, dy + .25, .60, .72, c)
        bx("a3", dx - .45, dx - .43, dy - .26, dy - .235, .60, .72, c); bx("a4", dx + .20, dx + .45, dy - .26, dy - .235, .60, .72, c); bx("a5", dx - .45, dx + .45, dy - .26, dy - .235, .60, .612, c); bx("a6", dx - .43, dx + .20, dy - .235, dy + .20, .612, .63, shade(c, .8))
    with one("Desk_Drawer"):
        bx("d0", dx - .425, dx + .195, dy - .285, dy - .245, .618, .715, COL_WOOD); bx("d1", dx - .40, dx + .17, dy - .245, dy + .18, .64, .70, shade(COL_WOOD, .7)); make_blob("d2", (dx - .115, dy - .305, .666), .019, BRASS, noise=0, rings=6, segments=10, squash=1)
    # a bent lamp: the shade over the desk's left end
    with one("Lamp_Base"): make_lathe("lb", (dx-0.30, dy+0.20, 0.76), [(0, 0), (.075, 0), (.075, .014), (.055, .026), (.016, .034), (0, .034)], BLACK, segments=16)
    make_tube("Lamp_Arm", [(dx-.30, dy+.20, .78), (dx-.30, dy+.20, 1.02), (dx-.295, dy+.185, 1.14), (dx-.28, dy+.14, 1.205), (dx-.265, dy+.075, 1.20)], .011, BLACK, segments=8)
    make_lathe("Lamp_Head", (dx-0.262, dy+0.05, 1.09), [(.088, 0.0), (.080, .035), (.040, .100), (.024, .125), (0, .125), (0, .115), (.018, .115), (.034, .095), (.074, .033), (.080, 0.0)], COL_ACCENT, segments=18)
    make_blob("Lamp_Bulb", (dx-.262, dy+.05, 1.115), .026, (1.0, 0.95, 0.80, 1.0), noise=0, rings=6, segments=10, squash=1)
    # Turntable on the desk + a record on the platter
    tx, ty = dx + .16, dy + .03
    with one("Turntable"):
        make_soft_box("t0", (tx, ty, .806), (.44, .36, .062), P.METAL_BLACK, round=.10); [make_cyl(f"t{i}", (tx + a * .17, ty + b * .13, .768), .022, .02, BLACK, segments=8) for i, (a, b) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))]
        make_cyl("tp", (tx + .17, ty + .10, .850), .028, .030, (0.60, 0.61, 0.63, 1.0), segments=12); make_tube("ta", [(tx + .17, ty + .13, .872), (tx + .17, ty + .06, .874), (tx + .165, ty - .08, .868), (tx + .135, ty - .125, .862)], .0085, (0.70, 0.71, 0.73, 1.0)); bx("th", tx + .115, tx + .145, ty - .155, ty - .115, .848, .866, BLACK)
        make_cyl("tk", (tx + .19, ty - .145, .842), .014, .014, (0.70, 0.71, 0.73, 1.0), segments=8)
    make_cyl("Turntable_Platter", (tx - .04, ty, 0.843), 0.158, 0.014, (0.42, 0.43, 0.45, 1.0), segments=28)
    with one("Record_Spinning"):
        make_cyl("r0", (tx - .04, ty, 0.853), 0.150, 0.007, (0.07, 0.07, 0.08, 1.0), segments=28); make_lathe("r1", (tx - .04, ty, .8565), [(.075, 0), (.085, .0015), (.095, 0)], (0.13, 0.13, 0.15, 1.0), segments=24, loop=True); make_cyl("r2", (tx - .04, ty, .8575), .049, .003, COL_ACCENT, segments=18); make_cyl("r3", (tx - .04, ty, .863), .004, .014, (0.72, 0.73, 0.74, 1.0), segments=6)
    # the headphones, lying on their side at the desk's front (band + two cups)
    hx, hy = dx - .30, dy - .13
    make_tube("Headphone_Band", [(hx + .085 * math.cos(a), hy - .01 + .105 * math.sin(a), .792) for a in [math.pi * (-.08 + 1.16 * i / 12) for i in range(13)]], .013, COL_ACCENT, segments=8)
    for hs in (-1, +1):
        with one(f"Headphone_Cup_{hs:+d}"):
            make_cyl(f"h{hs}", (hx + hs * .068, hy - .035, .800), .040, .026, P.METAL_BLACK, axis='X', segments=16); make_cyl(f"k{hs}", (hx + hs * .046, hy - .035, .800), .036, .022, (0.30, 0.28, 0.30, 1.0), axis='X', segments=16)
    # the pencil mug at the back, chord sheets half under the turntable
    with one("Desk_Pen_Mug"):
        mx, my = dx + .44, dy + .22; make_lathe("m0", (mx, my, .76), [(0, 0), (.038, 0), (.040, .095), (.034, .095), (.033, .02), (0, .02)], (0.30, 0.42, 0.44, 1.0), segments=14)
        for i, (a, c) in enumerate(((.5, (0.80, 0.62, 0.22, 1.0)), (2.4, (0.24, 0.30, 0.52, 1.0)), (4.0, (0.66, 0.24, 0.20, 1.0)))): make_tube(f"m{i+1}", [(mx + .010 * math.cos(a), my + .010 * math.sin(a), .785), (mx + .036 * math.cos(a), my + .036 * math.sin(a), .905)], .008, c)
    with one("Desk_Sheets"): make_rot_box("s0", (dx - .10, dy - .10, .765), (.21, .29, .008), PAPER, yaw=.12); make_rot_box("s1", (dx - .075, dy - .07, .772), (.21, .29, .007), shade(PAPER, 1.05), yaw=-.10); [make_rot_box(f"s{i+2}", (dx - .085, dy + .05 - i * .034, .7765), ((.15, .12, .16, .10, .14, .15)[i], .010, .003), (0.42, 0.40, 0.44, 1.0), yaw=-.10) for i in range(6)]
    make_stool("Desk_Stool", dx + .28, dy - .52, h=.50, wood=shade(COL_WOOD, .9))


def poster(name, side, at, c, zc, art, w=.60, h=.80):
    """a show bill without lettering: a sheet and what is printed on it, each colour a hair prouder than the last"""
    Pw = _in_wall(side, at); fl = -1 if side in "SW" else 1; k = [0]
    def lay(): k[0] += 1; return .005 + .0016 * k[0]
    def R(u0, u1, v0, v1, col): d = lay(); a, b = c + fl * u0 * w, c + fl * u1 * w; flat(f"r{k[0]}", side, at, min(a, b), max(a, b), .004, d, zc + v0 * h, zc + v1 * h, col, chamfer=0.0)
    def D(u, v, r, col): d = lay(); make_tube(f"d{k[0]}", [Pw(c + fl * u * w, .004, zc + v * h), Pw(c + fl * u * w, d, zc + v * h)], r, col, segments=28)
    def Q(pts, col):
        d = lay(); F = [Pw(c + fl * u * w, d, zc + v * h) for u, v in pts]; B = [Pw(c + fl * u * w, .004, zc + v * h) for u, v in pts]; n = len(pts); make_mesh(f"q{k[0]}", F + B, [list(range(n)), [n + i for i in range(n)]] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], col)
    plum, cream, amber, rust, teal, dk = (0.24, 0.18, 0.26, 1.0), (0.90, 0.86, 0.76, 1.0), (0.88, 0.60, 0.28, 1.0), (0.56, 0.22, 0.20, 1.0), (0.20, 0.38, 0.40, 1.0), (0.12, 0.11, 0.14, 1.0)
    lines = lambda col, v=-.36: [R(-.30, .30, v, v + .035, col), R(-.20, .20, v - .055, v - .030, col)]
    with one(name):
        flat("sheet", side, at, c - w / 2, c + w / 2, 0, .005, zc - h / 2, zc + h / 2, cream, chamfer=0.0)
        if art == 0:                                               # rings of sound over a low horizon
            R(-.46, .46, -.47, .47, plum)
            for i in range(5):
                n = 26; ro, ri = .44 - .088 * i, .44 - .088 * i - .034; arc = lambda q, r: (q[0] * r, -.17 + q[1] * r * w / h); A = [(math.cos(math.pi * t / n), math.sin(math.pi * t / n)) for t in range(n + 1)]
                for t in range(n): Q([arc(A[t], ro), arc(A[t + 1], ro), arc(A[t + 1], ri), arc(A[t], ri)], rust if i < 3 else shade(amber, .84)); k[0] = 1 + i
            D(0, -.17, .042, amber); R(-.46, .46, -.47, -.17, dk); lines(cream)
        elif art == 1:                                             # a guitar's neck running up the sheet
            R(-.46, .46, -.47, .47, rust); [Q([(-.46, -.42 + .16 * i), (.46, -.10 + .16 * i), (.46, -.04 + .16 * i), (-.46, -.36 + .16 * i)], (0.47, 0.18, 0.18, 1.0)) for i in range(4)]
            e = lambda t, s: (-.12 + .26 * t + s * .088, -.24 + .60 * t - s * .040); Q([e(0, -1), e(0, 1), e(1, 1), e(1, -1)], (0.72, 0.54, 0.34, 1.0)); [Q([e(t, -1), e(t, 1), e(t + .022, 1), e(t + .022, -1)], cream) for t in (.08, .23, .37, .50, .62, .73, .83, .92)]; lines(amber)
        elif art == 2:                                             # a record half out of its sleeve
            R(-.46, .46, -.47, .47, teal); D(.12, .10, .178, dk); D(.12, .10, .140, (0.20, 0.19, 0.23, 1.0)); D(.12, .10, .132, dk); D(.12, .10, .102, (0.20, 0.19, 0.23, 1.0)); D(.12, .10, .094, dk); D(.12, .10, .052, amber); D(.12, .10, .009, dk)
            Q([(-.38, -.14), (.08, -.14), (.08, .34), (-.38, .34)], amber); Q([(-.34, -.11), (.04, -.11), (-.34, .26)], rust); Q([(.04, -.11), (.04, .30), (-.34, .30), (-.34, .26)], plum); lines(cream)
        elif art == 3:                                             # hills under a moon
            R(-.46, .46, -.47, .47, (0.42, 0.33, 0.50, 1.0)); D(.19, .27, .062, cream); hill = lambda f, col: Q([(.46, -.25), (-.46, -.25)][::-1] + [(.46 - .92 * i / 14, f(i / 14)) for i in range(15)], col)
            hill(lambda t: .06 + .10 * math.sin(t * 5 + 1), (0.30, 0.26, 0.40, 1.0)); hill(lambda t: -.08 + .07 * math.sin(t * 7 + 3), teal); R(-.46, .46, -.47, -.25, dk); lines(cream)
        else:                                                      # a sound, drawn as bars
            R(-.46, .46, -.47, .47, plum); [R(-.36 + .066 * i, -.36 + .066 * i + .044, .10 - q / 2, .10 + q / 2, (amber, rust, cream)[i % 3]) for i, q in enumerate((.08, .20, .34, .24, .46, .30, .52, .22, .36, .16, .08))]; lines(amber)


def build_posters():
    # Band posters along the west wall, either side of the west window (2026-10-21), one over the bed, one over the crate
    for pi, (side, at, c, z) in enumerate((("W", -2.30, .84, 1.55), ("W", -2.30, 1.62, 1.55), ("W", -2.30, 4.46, 1.60), ("N", ROOM_D - .10, -1.62, 1.72), ("E", 2.30, 1.30, 1.72))):
        poster(f"Poster_Band_{pi}_Body", side, at, c, z, pi)


def build_win():
    sash_window("Window_N", "N", ROOM_D - .10, WIN_N[0], WIN_N[1] - WIN_N[3] / 2, WIN_N[1] + WIN_N[3] / 2, WIN_N[2], lift=.40)
    sash_window("Window_W", "W", -ROOM_W / 2 + .10, WIN_W[0], WIN_W[1] - WIN_W[3] / 2, WIN_W[1] + WIN_W[3] / 2, WIN_W[2])
    a, b, zt = WIN_W[0] - WIN_W[2] / 2, WIN_W[0] + WIN_W[2] / 2, WIN_W[1] + WIN_W[3] / 2 + .16; W_ = -ROOM_W / 2 + .10; cc = (0.30, 0.22, 0.26, 1.0); rod = (0.30, 0.26, 0.20, 1.0)
    for nm, u0, u1, k in (("-1", a - .24, a + .22, -1), ("+1", b - .22, b + .24, 1)):
        with one(f"Window_W_Curtain_Panel_{nm}"): drape("d", "W", W_, u0, u1, .50, zt - .005, cc, hold=.34, keep=k); e = (u0 + .15) if k < 0 else (u1 - .15); make_soft_box("t", (W_ + .205, e, .50 + (zt - .5) * .36), (.13, .33, .055), shade(cc, .62), round=.35, rings=6, segments=12)
    with one("Window_W_Curtain_Rod"): make_tube("r", [(W_ + .17, a - .36, zt), (W_ + .17, b + .36, zt)], .015, rod, segments=8); [make_blob(f"f{e:.1f}", (W_ + .17, e, zt), .032, rod, noise=0, rings=6, segments=10, squash=1) for e in (a - .37, b + .37)]; [bx(f"b{e:.1f}", W_, W_ + .185, e - .012, e + .012, zt - .03, zt - .008, rod) for e in (a - .30, b + .30)]
    with one("Window_N_Shade"):                                    # a roller shade, run up
        make_cyl("sr", (0, ROOM_D - .145, 2.205), .032, 1.44, (0.70, 0.62, 0.50, 1.0), axis="X", segments=12); bx("sh", -.70, .70, ROOM_D - .185, ROOM_D - .172, 2.07, 2.20, (0.70, 0.62, 0.50, 1.0)); bx("sb", -.70, .70, ROOM_D - .192, ROOM_D - .165, 2.045, 2.075, (0.60, 0.52, 0.42, 1.0)); [bx(f"sk{e:.1f}", e - .012, e + .012, ROOM_D - .185, ROOM_D - .08, 2.17, 2.24, (0.60, 0.52, 0.42, 1.0)) for e in (-.725, .725)]


def build_ceiling_infra():
    # Teen bedroom: one warm ceiling fixture; the bedside lamp is
    # the scene light ("He turns off the lamp. / The room is dark.")
    make_lathe("Ceiling_Dome", (0.0, 2.25, CEIL - .125), [(0, 0), (.07, .010), (.13, .040), (.165, .085), (.170, .100), (0, .100)], (0.94, 0.88, 0.70, 1.0), segments=20)
    make_lathe("Ceiling_Dome_Ring", (0.0, 2.25, CEIL - .035), [(0, 0), (.185, 0), (.190, .015), (.180, .035), (0, .035)], BRASS, segments=20)
    make_smoke_detector("Smoke", (0.8, 2.25, CEIL))
    with one("Ceil_Vent"):                                         # the air register by the window
        bx("v0", -1.00, -.60, 4.10, 4.32, CEIL - .022, CEIL, (0.80, 0.78, 0.72, 1.0)); [bx(f"v{i+1}", -.97, -.63, 4.125 + i * .031, 4.143 + i * .031, CEIL - .036, CEIL - .02, (0.66, 0.64, 0.58, 1.0)) for i in range(6)]


def telecaster(prefix, x, y, yaw, z0=.30):
    """THE TELECASTER (draft 5, 2026-10-10: the prose names it every time — "his Telecaster unplugged in his lap"): the
    single-cut slab in butterscotch, the black pickguard, the chrome control plate, the maple neck and its six-in-line
    headstock. Draft 6: its real outline and size (1.0 m), the strings lying on the board, an A-frame stand of tube.
    The front is local -v."""
    at = _local(x, y, yaw); body, guard, chrome, maple = (0.86, 0.60, 0.26, 1.0), (0.08, 0.08, 0.09, 1.0), (0.78, 0.80, 0.82, 1.0), (0.88, 0.74, 0.50, 1.0)
    def plate(nm, poly, v, t, col): make_prism(nm, (*at(0, v), z0), poly, t, col, axis="Y", yaw=yaw)
    def B(nm, u, v, z, su, sv, sz, col): make_rot_box(nm, (*at(u, v), z0 + z), (su, sv, sz), col, yaw=yaw)
    out = [(0, 0), (.08, .004), (.135, .026), (.163, .076), (.160, .13), (.138, .18), (.122, .225), (.128, .27), (.147, .312), (.140, .347), (.112, .357), (.075, .338), (.046, .326), (.034, .345), (.030, .405),
           (-.030, .412), (-.08, .414), (-.125, .400), (-.150, .360), (-.149, .312), (-.131, .262), (-.122, .222), (-.137, .18), (-.160, .13), (-.163, .076), (-.135, .026), (-.08, .004)]
    with one(prefix + "_Body"):
        plate("b0", out, 0, .034, body); plate("b1", [(u * .965, .2 + (z - .2) * .972) for u, z in out], 0, .045, shade(body, 1.04))
    f = -.0225
    with one(prefix + "_Pickguard"): plate("pg", [(-.030, .398), (-.10, .388), (-.128, .345), (-.112, .285), (-.092, .225), (-.050, .188), (.030, .186), (.062, .215), (.072, .262), (.052, .305), (.032, .330), (.030, .398)], f - .004, .010, guard)
    with one(prefix + "_Hardware"):
        B("h0", 0, f - .004, .095, .088, .012, .085, chrome); B("h1", 0, f - .012, .118, .070, .012, .020, guard); B("h2", -.003, f - .012, .300, .072, .012, .026, chrome)
        plate("h3", [(.100, .035), (.128, .035), (.134, .10), (.128, .185), (.100, .185), (.094, .10)], f - .004, .010, chrome)
        for k, zz in enumerate((.070, .115)): make_tube(f"h{k+4}", [(*at(.114, f + .020), z0 + zz), (*at(.114, f - .026), z0 + zz)], .0115, chrome, segments=10)
        B("h6", .114, f - .003, .162, .010, .040, .014, guard); [B(f"h{7+i}", -.024 + .024 * i, f - .014, .080, .016, .012, .028, (0.72, 0.58, 0.30, 1.0)) for i in range(3)]
    n0, n1 = .330, .785                                                 # the board, from the body to the nut
    with one(prefix + "_Neck"):
        plate("n0", [(-.028, .345), (.028, .345), (.0215, n1), (-.0215, n1)], f + .002, .026, maple); plate("n1", [(-.0275, n0), (.0275, n0), (.021, n1), (-.021, n1)], f - .012, .008, shade(maple, 1.06))
        plate("n2", [(-.021, n1 - .01), (.021, n1 - .01), (.026, .815), (.044, .845), (.050, .885), (.036, .925), (.010, .955), (-.018, .968), (-.036, .955), (-.030, .925), (-.030, .82)], f + .006, .016, maple)
        for k in range(14):
            zz = .115 + .670 * 2 ** (-(k + 1) / 12.0); B(f"f{k}", 0, f - .017, zz, .046, .004, .004, chrome)
            if k in (2, 4, 6, 8, 11): B(f"d{k}", 0, f - .0165, .115 + .670 * (2 ** (-(k + 1) / 12.0) + 2 ** (-k / 12.0)) / 2, .009, .003, .009, guard)
        B("nut", 0, f - .017, n1, .044, .008, .006, (0.94, 0.92, 0.86, 1.0))
    with one(prefix + "_Strings"):                                      # six of them, on the frets, bridge to nut, and on to their posts
        for k in range(6):
            u0, u1 = -.026 + .0104 * k, -.0165 + .0066 * k; w = .0030 - .0002 * k; make_tube(f"s{k}", [(*at(u0, f - .021), z0 + .085), (*at(u0 * .98, f - .0215), z0 + .11), (*at(u1, f - .0225), z0 + n1), (*at(-.018 + .004 * k, f - .008), z0 + .825 + .022 * k)], w / 2 + .0004, (0.74, 0.74, 0.72, 1.0), segments=4)
    with one(prefix + "_Tuners"):
        for k in range(6): B(f"t{k}", -.042, f + .006, .830 + .0225 * k, .030, .012, .013, chrome); make_tube(f"p{k}", [(*at(-.018 + .003 * k, f), z0 + .830 + .0225 * k), (*at(-.018 + .003 * k, f - .013), z0 + .830 + .0225 * k)], .0055, chrome, segments=8)
    with one(prefix + "_Stand"):
        d = (0.12, 0.12, 0.13, 1.0); r = .0125; T = lambda nm, *p: make_tube(nm, [(*at(u, v), z) for u, v, z in p], r, d, segments=7)
        T("s0", (-.17, -.12, r), (-.10, .02, .24), (0, .075, .36), (.10, .02, .24), (.17, -.12, r)); T("s1", (0, .20, r), (0, .075, .36), (0, .055, .92)); T("s2", (-.105, .015, .235), (.105, .015, .235))
        for u in (-.09, .09): T(f"s{u}", (u, .015, .235), (u, -.005, .275), (u, -.055, .280), (u, -.062, .305))
        T("s5", (-.045, .055, .92), (.045, .055, .92)); [T(f"s6{u}", (u, .055, .92), (u, -.045, .925)) for u in (-.045, .045)]; [make_blob(f"s7{u}", (*at(u, v), .014), .018, d, noise=0, rings=5, segments=7) for u, v in ((-.17, -.12), (.17, -.12), (0, .20))]


def build_dressing():
    """Musician's dressing: a guitar on a stand + a practice amp, a crate
    of records, warm string lights along the north wall, egg-crate foam on
    the east wall, lyric sheets pinned over the desk, a dresser, and a
    corner plant (wires the imported make_floor_plant)."""
    # the nightstand, wide enough for the lamp, the clock and the two notebooks (they hung off its edge)
    nx0, nx1, ny0, ny1 = -.575, -.045, 4.53, 4.985
    with one("Nightstand"):
        c = COL_WOOD; bx("n0", nx0 - .012, nx1 + .012, ny0 - .015, ny1, .555, .58, shade(c, 1.08)); bx("n1", nx0, nx0 + .025, ny0, ny1, .05, .555, c); bx("n2", nx1 - .025, nx1, ny0, ny1, .05, .555, c); bx("n3", nx0 + .025, nx1 - .025, ny1 - .02, ny1, .05, .555, shade(c, .8)); bx("n4", nx0 + .025, nx1 - .025, ny0 + .006, ny1 - .02, .10, .125, c); bx("n5", nx0 + .025, nx1 - .025, ny0 + .01, ny1 - .02, .365, .39, c)
        bx("n6", nx0 + .03, nx1 - .03, ny0 - .012, ny0 + .02, .395, .548, shade(c, .92)); make_blob("n7", ((nx0 + nx1) / 2, ny0 - .030, .47), .019, BRASS, noise=0, rings=6, segments=10, squash=1); [make_taper_cyl(f"nl{i}", (a, b, .05), .014, .02, .10, shade(c, .85), segments=8) for i, (a, b) in enumerate(((nx0 + .03, ny0 + .03), (nx1 - .03, ny0 + .03), (nx0 + .03, ny1 - .03), (nx1 - .03, ny1 - .03)))]
    with one("Nightstand_Books"): [make_rot_box(f"b{i}", (-.33 + .02 * (i % 2), 4.74, .142 + .034 * i), (.24 - .015 * i, .30, .032), cc, yaw=.05 * (-1) ** i) for i, cc in enumerate(((0.30, 0.36, 0.44, 1.0), (0.62, 0.34, 0.24, 1.0), (0.74, 0.68, 0.54, 1.0), (0.26, 0.24, 0.30, 1.0)))]
    with one("Clock"):                                             # "Sets the alarm for nine": a digital one, its face tipped back
        make_prism("c0", (-.135, 4.80, .58), [(-.045, 0), (.05, 0), (.045, .066), (-.020, .075)], .165, BLACK, axis="X"); make_rot_box("c1", (-.135, 4.7645, .6185), (.142, .006, .046), (0.16, 0.05, 0.05, 1.0), roll=-.325); [make_rot_box(f"c{i+2}", (-.135 + u, 4.7610, .6185), (.020, .005, .026), (0.86, 0.22, 0.16, 1.0), roll=-.325) for i, u in enumerate((-.046, -.018, .018, .046))]
    # Guitar on an A-frame stand, SE corner, turned to face the room (west; pass 462)
    gx, gy = ROOM_W/2.0-0.40, 0.79
    telecaster("Guitar_Telecaster", gx, gy, -math.pi / 2.0)
    # Practice amp next to the guitar: a combo in black cloth, its grille, its panel along the top of the front
    ax, ay = ROOM_W/2.0-0.35, 1.7; f = ax - .21
    with one("Amp_Cab"):
        k = (0.15, 0.13, 0.14, 1.0); make_soft_box("a0", (ax + .012, ay, .285), (.396, .44, .53), k, round=.07, rings=12, segments=20); [bx(f"a{i+1}", f, f + .04, *r, k) for i, r in enumerate(((ay - .22, ay - .185, .03, .54), (ay + .185, ay + .22, .03, .54), (ay - .185, ay + .185, .03, .07), (ay - .185, ay + .185, .50, .54), (ay - .185, ay + .185, .405, .425)))]
        [make_cyl(f"af{i}", (ax + a * .15, ay + b * .17, .012), .022, .03, BLACK, segments=8) for i, (a, b) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))]; [make_soft_box(f"ac{i}", (f + .018, ay + b * .203, z), (.045, .045, .045), (0.52, 0.50, 0.46, 1.0), round=.4, rings=6, segments=8) for i, (b, z) in enumerate(((-1, .05), (1, .05), (-1, .525), (1, .525)))]
        make_tube("ah", [(ax, ay - .13, .545), (ax, ay - .11, .578), (ax, ay + .11, .578), (ax, ay + .13, .545)], .014, BLACK, segments=8)
    with one("Amp_Speaker"):                                       # the grille cloth, the speaker's ring showing through it
        g = (0.36, 0.32, 0.28, 1.0); bx("g0", f + .012, f + .03, ay - .19, ay + .19, .065, .41, g); [bx(f"g{i+1}", f + .008, f + .014, ay - .185 + .031 * i, ay - .172 + .031 * i, .07, .405, shade(g, 1.18)) for i in range(12)]; make_tube("g20", [(f + .008, ay + .135 * math.cos(q), .238 + .135 * math.sin(q)) for q in [math.pi * i / 12 for i in range(25)]], .006, shade(g, .72), segments=5)
    bx("Amp_Panel", f + .006, f + .03, ay - .185, ay + .185, .425, .50, COL_ACCENT)
    for ki in range(3): make_tube(f"Amp_Knob_{ki}", [(f + .01, ay - .03 + ki * .07, .463), (f - .018, ay - .03 + ki * .07, .463)], .016, (0.16, 0.15, 0.16, 1.0), segments=12)
    with one("Amp_Jack"): make_tube("j0", [(f + .01, ay - .145, .463), (f - .004, ay - .145, .463)], .013, (0.74, 0.75, 0.77, 1.0), segments=10); make_tube("j1", [(f + .01, ay - .095, .463), (f - .004, ay - .095, .463)], .010, (0.42, 0.14, 0.12, 1.0), segments=8)
    cord("Amp_Cord", [(ax + .17, ay + .16, .10), (2.235, 1.93, .015), (2.255, 1.94, .06), (2.270, 1.93, .27)], .011)
    make_wall_outlet("Outlet_E", (ROOM_W / 2, 1.93), axis='Y', face_sign=-1, z=0.30)
    # its lead, coiled beside it: loops that never lie quite on one another, the plug at the end
    with one("Guitar_Cable"):
        loop = [(1.60 + .022 * math.sin(k * .9) + (.125 + .030 * math.sin(k * .37)) * math.cos(k * .55), 2.10 + .030 * math.cos(k * .7) + (.105 + .026 * math.cos(k * .29)) * math.sin(k * .55), .012 + .006 * (k // 11)) for k in range(40)]
        make_tube("gc", loop + [(1.72, 2.02, .014), (1.78, 1.94, .012), (1.80, 1.82, .012), (1.815, 1.70, .012)], .011, (0.14, 0.13, 0.15, 1.0), segments=6); make_tube("gp", [loop[0], (loop[0][0] + .06, loop[0][1] - .05, .014)], .014, (0.72, 0.73, 0.74, 1.0), segments=8)
    # Crate of records on the floor, against the E wall south of the amp (2026-09-25): slats, hand-holds, sleeves standing in it
    cx, cy = 2.07, 1.20
    with one("Record_Crate"):
        w = shade(COL_WOOD, 1.15); hw, hd = .205, .235
        for i, z in enumerate((.045, .135, .225)):
            bx(f"cf{i}", cx - hw, cx - hw + .018, cy - hd, cy + hd, z - .035, z + .042, shade(w, .92 + .06 * i)); bx(f"cb{i}", cx + hw - .018, cx + hw, cy - hd, cy + hd, z - .035, z + .042, w); bx(f"cs{i}", cx - hw, cx + hw, cy - hd, cy - hd + .018, z - .035, z + .042, shade(w, .96)); bx(f"cn{i}", cx - hw, cx + hw, cy + hd - .018, cy + hd, z - .035, z + .042, w)
        bx("cz", cx - hw, cx + hw, cy - hd, cy + hd, .008, .022, shade(w, .6)); [bx(f"cc{i}", cx + a * (hw - .03) - .012, cx + a * (hw - .03) + .012, cy + b * (hd - .03) - .012, cy + b * (hd - .03) + .012, .0, .265, shade(w, .8)) for i, (a, b) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))]
    with one("Record_0"):
        tints = ((0.62, 0.24, 0.20, 1), (0.84, 0.76, 0.58, 1), (0.22, 0.32, 0.42, 1), (0.16, 0.15, 0.18, 1), (0.74, 0.50, 0.22, 1), (0.36, 0.44, 0.34, 1), (0.50, 0.30, 0.42, 1), (0.88, 0.86, 0.80, 1), (0.28, 0.20, 0.18, 1))
        for i in range(17): q = _hash(i, 5, 1); make_rot_box(f"rs{i}", (cx, cy - .185 + i * .0225, .185 + .010 * q), (.315, .0105, .315), tints[int(q * 97) % 9], roll=.10 - .02 * (i % 3))
    # Egg-crate acoustic foam on the east wall: twenty panels, each a field of peaks
    ex = ROOM_W/2.0 - 0.10; n = 4
    for r in range(4):
        with one(f"Foam_{r}_0"):
            for c in range(5):
                y0, z0, s = ROOM_D - 1.9 - .15 + c * .34, .95 + r * .34, .30; V, F = [], []; tone = shade(COL_FOAM, .92 + .22 * _hash(r, c, 6))
                for j in range(2 * n + 1):
                    for i in range(2 * n + 1): V.append((ex - (.052 if i % 2 and j % 2 else .020), y0 + s * i / (2 * n), z0 + s * j / (2 * n)))
                m = 2 * n + 1
                for j in range(2 * n):
                    for i in range(2 * n):
                        a = j * m + i; q = [a, a + 1, a + m + 1, a + m]; F += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]] if (i + j) % 2 == 0 else [[q[0], q[1], q[3]], [q[1], q[2], q[3]]]
                make_mesh(f"fm{r}{c}", V, F, tone, center=(ex + 9, y0 + s / 2, z0 + s / 2)); bx(f"fb{r}{c}", ex - .020, ex, y0, y0 + s, z0, z0 + s, shade(tone, .8))
    # Lyric sheets on a cork board over the desk (they hung over the posters' corners), a pick and a set of strings beside them
    P_ = ROOM_D - .10
    with one("Cork_Board"): flat("k0", "N", P_, 1.03, 2.03, 0, .016, 1.34, 2.02, (0.58, 0.42, 0.27, 1.0)); [flat(f"k{i+1}", "N", P_, a, b, 0, .03, c, d, WOOD_DK) for i, (a, b, c, d) in enumerate(((1.0, 1.035, 1.31, 2.05), (2.025, 2.06, 1.31, 2.05), (1.035, 2.025, 1.31, 1.345), (1.035, 2.025, 2.015, 2.05)))]
    ink = (0.40, 0.38, 0.44, 1.0)
    for li, (u, z, w, h) in enumerate(((1.20, 1.80, .21, .29), (1.47, 1.72, .21, .29), (1.76, 1.82, .22, .28), (1.24, 1.49, .22, .16))):
        rows = [[PAPER] * 16 for _ in range(22)]
        for j in range(3, 20, 2):
            for i in range(2, int(8 + 6 * _hash(j, li, 3))): rows[j][i] = ink
        picture(f"Lyric_{li}", "N", P_ - .016, u, z, w, h, rows, thick=.008)
    with one("Cork_Snapshots"):                                    # three snapshots and the pins
        for i, (u, z, c) in enumerate(((1.62, 1.47, (0.46, 0.54, 0.58, 1.0)), (1.76, 1.50, (0.62, 0.46, 0.34, 1.0)), (1.91, 1.46, (0.36, 0.32, 0.42, 1.0)))): flat(f"ss{i}", "N", P_, u - .055, u + .055, .014, .024, z - .065, z + .065, (0.92, 0.90, 0.86, 1.0)); flat(f"st{i}", "N", P_, u - .045, u + .045, .024, .028, z - .035, z + .055, c); flat(f"su{i}", "N", P_, u - .018, u + .018, .028, .031, z - .035, z + .025, shade(c, .5))
        [make_blob(f"sp{i}", (u, P_ - .032, z), .011, c, noise=0, rings=5, segments=8, squash=1) for i, (u, z, c) in enumerate(((1.20, 1.93, (0.80, 0.24, 0.18, 1.0)), (1.47, 1.85, COL_ACCENT), (1.76, 1.94, (0.26, 0.46, 0.62, 1.0)), (1.24, 1.555, (0.80, 0.24, 0.18, 1.0)), (1.62, 1.525, COL_ACCENT), (1.76, 1.555, (0.26, 0.46, 0.62, 1.0)), (1.91, 1.515, (0.80, 0.24, 0.18, 1.0))))]
    # Dresser in the NE corner on both faces (2026-09-25)
    x0, y0, y1 = ROOM_W/2.0 - .10 - .44, ROOM_D - 1.0, ROOM_D - .105
    with one("Dresser"):
        c = COL_WOOD; bx("d0", x0 + .02, 2.295, y0 + .012, y1 - .012, .06, .87, shade(c, .92)); bx("d1", x0 - .012, 2.298, y0 - .006, y1, .87, .90, shade(c, 1.08)); bx("d2", x0 + .05, 2.29, y0 + .04, y1 - .04, .0, .07, shade(c, .6)); [bx(f"d{i+3}", x0 + .01, x0 + .06, a, a + .05, .0, .09, shade(c, .85)) for i, a in enumerate((y0 + .012, y1 - .062))]
    for di in range(3):
        with one(f"Dresser_Drawer_{di}"):
            z0, z1 = .10 + di * .255, .335 + di * .255; bx(f"e{di}", x0 + .002, x0 + .03, y0 + .04, y1 - .04, z0, z1, (0.33, 0.24, 0.165, 1.0)); bx(f"f{di}", x0 - .004, x0 + .01, y0 + .075, y1 - .075, z0 + .035, z1 - .035, (0.36, 0.265, 0.18, 1.0)); [make_blob(f"g{di}{q}", (x0 - .018, (y0 + y1) / 2 + q * .24, (z0 + z1) / 2), .019, BRASS, noise=0, rings=6, segments=10, squash=1) for q in (-1, 1)]
    with one("Dresser_Top_Things"):                                # folded shirts, a cap, a little speaker
        [make_soft_box(f"t{i}", (2.08, 4.28, .917 + i * .032), (.27, .25, .036), cc, round=.35, rings=6, segments=10) for i, cc in enumerate(((0.24, 0.26, 0.32, 1.0), (0.52, 0.28, 0.24, 1.0), (0.60, 0.58, 0.54, 1.0)))]
        make_lathe("cp", (2.06, 4.62, .90), [(0, 0), (.088, 0), (.092, .04), (.075, .085), (.035, .110), (0, .114)], (0.20, 0.24, 0.30, 1.0), segments=16); make_soft_box("cq", (1.955, 4.60, .910), (.13, .15, .016), (0.17, 0.20, 0.26, 1.0), round=.6, rings=6, segments=12)
        make_soft_box("sp", (2.10, 4.87, .945), (.09, .18, .085), (0.16, 0.17, 0.18, 1.0), round=.25); [bx(f"sq{i}", 2.050, 2.060, 4.80 + i * .024, 4.812 + i * .024, .915, .975, (0.36, 0.37, 0.38, 1.0)) for i in range(6)]
    # Warm string lights along the north wall: the bulbs on their cord, looped from hook to hook
    hooks = [-2.22 + .74 * i for i in range(7)]; hooks[-1] = 2.22; path = []
    for a, b in zip(hooks, hooks[1:]): path += [(a + (b - a) * t / 6, P_ - .014, 2.455 - .075 * (1 - (t / 3 - 1) ** 2)) for t in range(6)]
    path.append((hooks[-1], P_ - .014, 2.455)); make_tube("String_Cord", path, .011, (0.20, 0.17, 0.14, 1.0), segments=6)
    for i in range(8):
        with one(f"String_{i}"): x, _y, z = path[2 + i * 4 + (i % 2)] if 2 + i * 4 + (i % 2) < len(path) else path[-2]; make_cyl(f"sc{i}", (x, P_ - .022, z - .018), .013, .026, (0.20, 0.17, 0.14, 1.0), segments=8); make_blob(f"sb{i}", (x, P_ - .024, z - .052), .024, COL_ACCENT, noise=0, rings=6, segments=9, squash=1.25)
    # Corner plant (wires the imported helper)
    # (2026-11-09) at the bed's foot, not its side: between the west wall
    # and the bed there is 0.56 m and the plant spreads 0.68 m — its leaves
    # ran through the bed deck
    make_floor_plant("Plant", (-ROOM_W/2.0+0.45, 2.60, 0.0), palette={"leaf": (0.34, 0.42, 0.28, 1.0), "pot": (0.50, 0.34, 0.22, 1.0)})


def build_hero_props():
    """2026-08-03 hero-prop pass: bedside lamp, the two notebooks
    (bridge lyrics + general songwriting) on the nightstand, the
    closed door, the guitar case, the phone, the rug it lands on."""
    lx, ly = -.265, 4.895
    make_lathe("Bedside_Lamp_Base", (lx, ly, .58), [(0, 0), (.070, 0), (.072, .014), (.050, .024), (.030, .040), (.046, .075), (.050, .105), (.034, .145), (.014, .165), (0, .165)], (0.42, 0.30, 0.20, 1.0), segments=16)
    make_cyl("Bedside_Lamp_Post", (lx, ly, .77), .011, .10, BRASS, segments=8)
    make_lathe("Bedside_Lamp_Shade", (lx, ly, .775), [(.118, 0), (.078, .165), (.072, .165), (.112, 0)], (0.90, 0.78, 0.56, 1.0), segments=20, loop=True)
    make_blob("Bedside_Lamp_Bulb", (lx, ly, .835), .030, (1.0, 0.95, 0.80, 1.0), noise=0, rings=6, segments=10, squash=1.2)
    cord("Bedside_Lamp_Cord", [(lx + .05, ly + .055, .592), (lx + .15, 4.984, .592), (.02, 4.988, .50), (.03, 4.988, .31)], .010, (0.30, 0.26, 0.22, 1.0)); make_wall_outlet("Outlet_N", (.03, ROOM_D), axis='X', face_sign=-1, z=0.30)
    # the two notebooks (pass 475: ON the nightstand's top). Draft 6: the small spiral one with the bridge on it lies on
    # the other; its page (HeroArt "jesse_bedroom_bridge_page", at -0.44, 4.79, 0.61) lies on its face
    for nm, x, y, z, w, l, c, seed in (("Song_Notebook", -.448, 4.775, .580, .185, .250, (0.62, 0.30, 0.26, 1.0), 1), ("Bridge_Notebook", -.440, 4.790, .595, .150, .210, (0.30, 0.44, 0.62, 1.0), 2)):
        with one(nm):
            bx("p", x - w / 2 + .004, x + w / 2 - .003, y - l / 2 + .003, y + l / 2 - .003, z + .002, z + .012, (0.93, 0.91, 0.84, 1.0), chamfer=0.0); bx("a", x - w / 2, x + w / 2, y - l / 2, y + l / 2, z, z + .002, shade(c, .8), chamfer=0.0); bx("b", x - w / 2, x + w / 2, y - l / 2, y + l / 2, z + .012, z + .015, c, chamfer=0.0)
            make_tube("w", [(x - w / 2, y - l / 2 + .008, z + .0085), (x - w / 2, y + l / 2 - .008, z + .0085)], .0075, (0.62, 0.63, 0.65, 1.0), segments=8); n = int(l / .016); [make_tube(f"r{i}", [(x - w / 2, y - l / 2 + .014 + i * .016 - .002, z + .0085), (x - w / 2, y - l / 2 + .014 + i * .016 + .002, z + .0085)], .0095, (0.44, 0.45, 0.47, 1.0), segments=8) for i in range(n - 1)]
    # his door, CLOSED ("Jesse looks at his bedroom door. Closed."), in its lining, casing on both sides
    ka, f = panel_door("Bedroom_Door", "X", 0.0, 0.0, .88, 2.03, (0.42, 0.30, 0.20, 1.0), knob=1, trim=(0.36, 0.26, 0.18, 1.0), cut=.045)
    knob("Door_Knob", "Y", ka, f + .0225, 1.00, 1); knob("Door_Knob_Hall", "Y", ka, f - .0225, 1.00, -1)
    with one("Door_Hinges"): [make_cyl(f"h{i}", (-.446, f + .026, z), .011, .10, BRASS, segments=8) for i, z in enumerate((.25, 1.02, 1.80))]
    make_light_switch("Switch_Door", (.70, 0.0), axis='X', face_sign=1, z=1.18)
    # the guitar's case along the S wall, OPEN, its lid against the wall ("puts the Telecaster in its case")
    x0, x1, y0, y1 = .80, 1.86, .185, .575; T, plush, br = (0.20, 0.17, 0.16, 1.0), (0.56, 0.28, 0.20, 1.0), (0.66, 0.56, 0.32, 1.0)
    with one("Guitar_Case"):
        bx("tray0", x0, x1, y0, y1, 0, .020, T); [bx(f"tray{i+1}", *r, 0, .125, T) for i, r in enumerate(((x0, x1, y0, y0 + .016), (x0, x1, y1 - .016, y1), (x0, x0 + .016, y0, y1), (x1 - .016, x1, y0, y1)))]
        # the plush: a well the shape of the body, the neck's channel, the lidded box beside it
        bx("p0", x0 + .016, x1 - .016, y0 + .016, y1 - .016, .02, .045, shade(plush, .7)); bx("p1", x0 + .016, x0 + .055, y0 + .016, y1 - .016, .02, .105, plush); bx("p2", x0 + .47, x1 - .016, y0 + .016, y0 + .135, .02, .105, plush); bx("p3", x0 + .47, x1 - .016, y1 - .135, y1 - .016, .02, .105, plush); bx("p4", x0 + .055, x0 + .47, y0 + .016, y0 + .045, .02, .105, plush); bx("p5", x0 + .055, x0 + .47, y1 - .045, y1 - .016, .02, .105, plush); bx("p6", x1 - .06, x1 - .016, y0 + .13, y1 - .13, .02, .105, plush)
        bx("p7", x0 + .55, x0 + .78, y1 - .130, y1 - .022, .10, .115, shade(plush, 1.2)); [bx(f"m{i}", x0 + q * (x1 - x0) - .025, x0 + q * (x1 - x0) + .025, y1 - .002, y1 + .008, .075, .122, br) for i, q in enumerate((.18, .82))]; make_tube("mh", [(x0 + .45, y1 + .004, .055), (x0 + .46, y1 + .026, .055), (x0 + .60, y1 + .026, .055), (x0 + .61, y1 + .004, .055)], .012, BLACK, segments=7)
    with one("Guitar_Case_Ridge"):                                 # the lid, leaning on the wall
        t = .13; L = lambda u, d, z: (u, y0 - .004 - d * math.cos(t) - z * math.sin(t) * .55, .118 + z * math.cos(t) - d * math.sin(t))
        slab4("l0", L(x0, .055, 0), L(x1, .055, 0), L(x1, .055, .385), L(x0, .055, .385), .012, T); slab4("l1", L(x0 + .02, .040, .02), L(x1 - .02, .040, .02), L(x1 - .02, .040, .365), L(x0 + .02, .040, .365), .012, plush)
        for i, (a, b, c, d) in enumerate(((x0, x1, 0, .014), (x0, x1, .371, .385), (x0, x0 + .014, 0, .385), (x1 - .014, x1, 0, .385))): slab4(f"l{i+2}", L(a, .0, c), L(b, .0, c), L(b, .0, d), L(a, .0, d), .012, T); slab4(f"e{i}", L(a, .030, c), L(b, .030, c), L(b, .030, d), L(a, .030, d), .055, T)
    # hooks over it: his jacket and a hooded sweatshirt
    with one("Hook_Rail"): bx("hr", 1.02, 1.72, .10, .125, 1.66, 1.74, shade(COL_WOOD, .9)); [make_tube(f"hk{i}", [(1.12 + .165 * i, .12, 1.70), (1.12 + .165 * i, .165, 1.695), (1.12 + .165 * i, .175, 1.725)], .011, BRASS, segments=7) for i in range(4)]
    make_hanging_coat("Hook_Hoodie", (1.17, .17, 1.70), (0.0, 1.0), (0.30, 0.34, 0.42, 1.0), length=.66, width=.40, hood=True, seed=4)
    make_hanging_coat("Hook_Flannel", (1.58, .17, 1.70), (0.0, 1.0), (0.50, 0.22, 0.18, 1.0), length=.70, width=.36, seed=9)
    # the rug the phone lands on, + the phone
    V, F, C = [(-.4, 2.0, .016)], [], []; n, R = 44, 9; pal = ((0.46, 0.40, 0.34, 1.0), (0.40, 0.33, 0.29, 1.0), (0.52, 0.45, 0.36, 1.0), (0.46, 0.40, 0.34, 1.0), (0.44, 0.38, 0.33, 1.0), (0.46, 0.40, 0.34, 1.0), (0.54, 0.42, 0.32, 1.0), (0.38, 0.29, 0.27, 1.0), (0.48, 0.41, 0.35, 1.0))
    for r in range(1, R + 1):
        for i in range(n): a = 2 * math.pi * i / n; q = 1.05 * r / R; V.append((-.4 + q * math.cos(a), 2.0 + q * math.sin(a), .016 if r < R else .010))
    for i in range(n):
        V.append((-.4 + 1.052 * math.cos(2 * math.pi * i / n), 2.0 + 1.052 * math.sin(2 * math.pi * i / n), -.002))
    for r in range(R + 1):
        for i in range(n):
            j = (i + 1) % n; b = 1 + (r - 1) * n; F.append([0, 1 + i, 1 + j] if r == 0 else [b + i, b + n + i, b + n + j, b + j]); C.append(shade(pal[min(r, R - 1)], .985 + .03 * _hash(i // 2, r, 2)))
    _coloured("Carpet", V, F, C, (-.4, 2.0, -50.0))
    make_smartphone("Phone_Facedown", -0.55, 1.9, (0.024) - 0.006, state="text", along="Y", w=0.080, l=0.160)   # (pass 458) FACE-UP and lit: "His phone pings" (ch3 n8) comes before "He puts the phone face-down on the carpet"


def build_corners_2026_12():
    """Draft 6: what stood empty. The SW corner's low bookcase with his discs and the little stereo on it, the basket
    beside it; the closet; his shoes; the bag against the foam wall."""
    sx0, sx1, sy0, sy1 = -2.10, -1.12, .115, .42
    with one("Shelf_Low"):
        c = shade(COL_WOOD, .95); bx("s0", sx0 - .012, sx1 + .012, sy0, sy1 + .015, .87, .90, shade(c, 1.1)); [bx(f"s{i+1}", a, a + .024, sy0, sy1, 0, .87, c) for i, a in enumerate((sx0, (sx0 + sx1) / 2 - .012, sx1 - .024))]; [bx(f"t{i}", sx0, sx1, sy0, sy1 - .005, z, z + .024, c) for i, z in enumerate((.055, .455))]; bx("sb", sx0, sx1, sy0, sy0 + .010, .05, .87, shade(c, .7)); bx("sk", sx0 + .02, sx1 - .02, sy1 - .05, sy1 - .03, 0, .06, shade(c, .6))
    tints = ((0.60, 0.26, 0.20, 1), (0.28, 0.34, 0.42, 1), (0.80, 0.70, 0.48, 1), (0.20, 0.19, 0.23, 1), (0.42, 0.46, 0.36, 1), (0.66, 0.46, 0.26, 1), (0.52, 0.40, 0.50, 1), (0.84, 0.82, 0.76, 1))
    for s, (a, b, z, top, seed) in enumerate(((sx0 + .03, sx0 + .40, .082, .30, 1), (sx0 + .515, sx1 - .03, .082, .33, 2), (sx0 + .03, sx0 + .43, .482, .30, 3), (sx0 + .515, sx1 - .16, .482, .26, 4))):
        with one(f"Shelf_Books_{s}"):
            x = a; i = 0
            while x < b - .02:
                q = _hash(i, seed, 1); w = .018 + .030 * q; h = top * (.72 + .26 * _hash(i, seed, 2)); bx(f"b{s}{i}", x, min(b, x + w - .002), sy0 + .02, sy1 - .03 - .05 * _hash(i, seed, 3), z, z + h, tints[int(q * 91) % 8], chamfer=0.0); x += w; i += 1
    with one("Shelf_Stereo"):                                      # a small stereo and its two speakers
        k = (0.17, 0.16, 0.18, 1.0); make_soft_box("a", (-1.61, .27, .965), (.30, .22, .125), k, round=.10); bx("b", -1.72, -1.50, .378, .386, .985, 1.010, (0.30, 0.36, 0.38, 1.0)); [make_tube(f"c{i}", [(-1.70 + .06 * i, .375, .945), (-1.70 + .06 * i, .392, .945)], .012, (0.62, 0.62, 0.64, 1.0), segments=10) for i in range(4)]
        for s in (-1, 1): X = -1.61 + s * .27; make_soft_box(f"d{s}", (X, .27, 1.02), (.16, .20, .235), k, round=.10); make_tube(f"e{s}", [(X, .365, .985), (X, .378, .985)], .058, (0.30, 0.28, 0.30, 1.0), segments=16); make_tube(f"g{s}", [(X, .365, 1.085), (X, .377, 1.085)], .026, (0.30, 0.28, 0.30, 1.0), segments=12)
    with one("Shelf_Discs"): [bx(f"i{i}", sx1 - .145, sx1 - .035, .16, .30, .482 + .012 * i, .492 + .012 * i, tints[(i * 5) % 8], chamfer=0.0) for i in range(12)]
    # the wash basket, its slats, what is in it
    hx, hy = -.90, .34
    with one("Wash_Basket"):
        make_lathe("w0", (hx, hy, 0), [(0, 0), (.150, 0), (.185, .46), (.198, .46), (.198, .50), (.170, .50), (.140, .03), (0, .03)], (0.66, 0.56, 0.42, 1.0), segments=18); [make_lathe(f"w{i+1}", (hx, hy, .07 + .095 * i), [(.150 + .0072 * i, 0), (.166 + .0072 * i, .012), (.166 + .0072 * i, .030), (.150 + .0072 * i, .04)], (0.56, 0.46, 0.34, 1.0), segments=18, loop=True) for i in range(4)]
    with one("Wash_Basket_Clothes"): [make_blob(f"c{i}", (hx + .07 * math.cos(i * 2.4), hy + .07 * math.sin(i * 2.4), .46 + .035 * i), .115 - .008 * i, c, noise=.20, seed=i + 3, rings=6, segments=10, squash=.55) for i, c in enumerate(((0.28, 0.32, 0.42, 1.0), (0.62, 0.58, 0.52, 1.0), (0.46, 0.22, 0.20, 1.0)))]
    # the closet in the E wall: two louvred leaves, shut
    y, _z, w, h = CLOSET; A, B = y - w / 2, y + w / 2; c = (0.38, 0.28, 0.19, 1.0)
    with one("Closet_Frame"):
        flat("f0", "E", 2.30, A - .09, A + .012, 0, .026, 0, h - .012, c); flat("f1", "E", 2.30, B - .012, B + .075, 0, .026, 0, h - .012, c); flat("f2", "E", 2.30, A - .10, B + .085, 0, .032, h - .012, h + .09, c); flat("f3", "E", 2.30, A, A + .02, -.20, 0, 0, h, c); flat("f4", "E", 2.30, B - .02, B, -.20, 0, 0, h, c); flat("f5", "E", 2.30, A + .02, B - .02, -.20, 0, h - .02, h, c); flat("f6", "E", 2.30, A, B, -.21, -.16, 0, h, shade(c, .35)); flat("f7", "E", 2.30, A, B, -.20, 0, -.03, .004, shade(c, .7))
    for i, (a, b) in enumerate(((A + .024, y - .003), (y + .003, B - .024))):
        with one(f"Closet_Door_{i}"):
            st = .062; d0, d1 = -.075, -.040; cc = shade(c, 1.12)
            flat("l", "E", 2.30, a, a + st, d0, d1, .015, h - .03, cc); flat("r", "E", 2.30, b - st, b, d0, d1, .015, h - .03, cc); [flat(f"m{k}", "E", 2.30, a + st, b - st, d0, d1, u, v, cc) for k, (u, v) in enumerate(((.015, .17), (.96, 1.07), (h - .13, h - .03)))]
            for lo, hi in ((.17, .96), (1.07, h - .13)):
                n = int((hi - lo) / .062)
                for k in range(n): make_rot_box(f"v{lo}{k}", (2.30 + .057, (a + b) / 2, lo + (hi - lo) * (k + .5) / n), (.014, b - a - 2 * st + .01, .076), shade(cc, .92 + .10 * (k % 2)), pitch=.62)
            make_blob("k", (2.30 + .040 - .022, b - .03 if i == 0 else a + .03, 1.015), .020, BRASS, noise=0, rings=6, segments=10, squash=1)
    # his shoes, kicked off by the bookcase; the school bag against the wall under the foam
    for i, (x, y_, a) in enumerate(((-1.52, .62, 1.72), (-1.33, .66, 1.40))):
        with one(f"Shoe_{i}"):
            at = _local(x, y_, a); cc = (0.24, 0.26, 0.30, 1.0); make_soft_box("a", (*at(.01, 0), .016), (.285, .102, .030), (0.86, 0.84, 0.78, 1.0), yaw=a, round=.45, rings=6, segments=14); make_soft_box("b", (*at(.055, 0), .050), (.165, .092, .060), cc, yaw=a, round=.6, rings=8, segments=12); make_soft_box("c", (*at(-.055, 0), .066), (.145, .088, .092), cc, yaw=a, round=.45, rings=8, segments=12); make_soft_box("d", (*at(-.060, 0), .106), (.085, .052, .018), shade(cc, .5), yaw=a, round=.7, rings=5, segments=10); [make_rot_box(f"l{k}", (*at(.018 + .022 * k, 0), .083 - .007 * k), (.009, .056, .008), (0.86, 0.84, 0.78, 1.0), yaw=a) for k in range(3)]
    with one("School_Bag"):
        g = (0.26, 0.32, 0.30, 1.0); X, Y = 2.13, 3.62; make_soft_box("a", (X, Y, .235), (.22, .36, .46), g, round=.34, puff=.05, rings=12, segments=18); make_soft_box("b", (X - .115, Y, .165), (.10, .29, .25), shade(g, 1.15), round=.35); make_tube("z", [(X - .06, Y - .165, .33), (X - .085, Y - .10, .425), (X - .085, Y + .10, .425), (X - .06, Y + .165, .33)], .008, (0.62, 0.56, 0.40, 1.0)); make_tube("h", [(X + .02, Y - .05, .455), (X + .01, Y - .03, .50), (X + .01, Y + .03, .50), (X + .02, Y + .05, .455)], .012, shade(g, .7)); [make_tube(f"s{q}", [(X - .02, Y + q * .17, .40), (X - .09, Y + q * .21, .20), (X - .06, Y + q * .19, .03)], .014, shade(g, .7)) for q in (-1, 1)]


def build_upstairs_hall_2026_11():
    """THE UPSTAIRS HALL (pass 488). "He goes upstairs. His parents' bedroom
    door is closed. The light under the door is off. His father snores in
    the cadence his father has snored in for as long as Jesse has known
    what snoring is." (vol6 ch14 n106), then "Jesse goes to his own room.
    He closes the door." The hall outside it runs east-west, 1.3 m wide: the
    runner, the family's pictures, a nightlight at the baseboard, and at the
    east end his parents' door, closed, the gap under it dark. Draft 6
    (2026-12-24): at the west end the stair he came up, going down south to
    the floor below and the light the kitchen throws there; the linen closet."""
    wood = (0.44, 0.32, 0.22, 1.0); wood_dk = (0.30, 0.22, 0.15, 1.0); paint = (0.86, 0.84, 0.78, 1.0); wall = HALL["wall"]; base = HALL["baseboard"]
    HY0, HY1 = -1.40, -0.10            # the hall between its S wall's face and the bedroom wall
    ST0, ST1 = -3.60, -2.55            # the stair's two walls
    make_floor("Hall_Floor", (0.0, (HY0 + HY1) / 2.0, 0.0), size_x=7.2, size_y=1.30, palette={"vinyl": (0.40, 0.30, 0.22, 1.0), "seam": (0.30, 0.22, 0.16, 1.0)}, style="plank")
    sq = square_edges(); sq.__enter__()
    make_wall("Hall_Wall_S", ((ST1 + 3.8) / 2, HY0 - 0.10, 0), length=3.8 - ST1, height=CEIL, axis='X', palette=HALL, baseboard_face_sign=+1)
    make_wall("Hall_Wall_E", (3.70, (HY0 + HY1) / 2.0, 0), length=1.70, height=CEIL, axis='Y', palette=HALL, baseboard_face_sign=-1)
    make_wall("Hall_Wall_W", (-3.70, (HY0 + HY1) / 2.0, 0), length=1.70, height=CEIL, axis='Y', palette=HALL, baseboard_face_sign=+1)
    for nm, cx in (("Hall_Wall_N_E", 3.20), ("Hall_Wall_N_W", -3.20)):   # from the bedroom's side walls (x 2.6) to the hall's ends
        make_wall(nm, (cx, 0.0, 0), length=1.20, height=CEIL, axis='X', palette=HALL, baseboard_face_sign=-1)
    sq.__exit__()
    # the hall's side of his own wall: its paint, its baseboard
    with one("Hall_Wall_N_Face"):
        for i, (a, b, z0) in enumerate(((-2.6, -.49, 0), (.49, 2.6, 0), (-.49, .49, 2.08))):
            bx(f"n{i}", a, b, -.115, -.10, z0, CEIL, wall, chamfer=0.0)
            if not z0: bx(f"b{i}", a if i else a, b, -.127, -.115, 0, .16, base, chamfer=0.0)
    make_ceiling("Hall_Ceil", (0.0, -.90, CEIL), size_x=7.6, size_y=1.40, with_grid=False, with_stains=False)
    for q in (-1, 1): bx(f"Hall_Ceil_End_{q:+d}", min(q * 2.6, q * 3.8), max(q * 2.6, q * 3.8), -.20, .10, CEIL, CEIL + .10, P.CEILING_TILE, chamfer=0.0)
    with one("Hall_Crown"): bx("c0", ST1, 3.6, HY0, HY0 + .045, CEIL - .08, CEIL, paint); bx("c1", -3.6, 3.6, HY1 - .06, HY1, CEIL - .08, CEIL, paint); bx("c2", 3.555, 3.6, HY0, HY1, CEIL - .08, CEIL, paint)
    make_lathe("Hall_Light_Dome", (0.6, (HY0 + HY1) / 2.0, CEIL - .10), [(0, 0), (.07, .010), (.12, .035), (.145, .075), (.150, .10), (0, .10)], (0.92, 0.90, 0.84, 1.0), segments=18)
    with one("Hall_Runner"):
        y = (HY0 + HY1) / 2; bx("r0", -2.30, 3.30, y - .33, y + .33, .004, .012, (0.36, 0.22, 0.20, 1.0), chamfer=0.0); [bx(f"r{i+1}", -2.30, 3.30, y + s * .26 - .02, y + s * .26 + .02, .012, .014, (0.62, 0.50, 0.36, 1.0), chamfer=0.0) for i, s in enumerate((-1, 1))]; [make_rot_box(f"rd{i}", (-1.95 + i * .55, y, .0135), (.16, .16, .003), (0.50, 0.32, 0.26, 1.0), yaw=.785) for i in range(10)]
    # his parents' door at the east end, closed; the dark gap under it
    panel_door("Parents_Door", "Y", 3.70, -0.75, .86, 2.03, paint, knob=1, trim=(0.80, 0.78, 0.72, 1.0), cut=-.055, z=.014)
    knob("Parents_Door_Knob", "X", 3.70 - .055 - .0225, -.75 + .365, 1.00, -1)
    make_box("Parents_Door_Gap", (3.655, -0.75, 0.007), (0.05, 0.86, 0.013), (0.03, 0.03, 0.03, 1.0))
    # the linen closet in the S wall
    panel_door("Hall_Linen_Door", "X", 2.35, HY0 - .10, .62, 2.03, paint, knob=-1, trim=(0.80, 0.78, 0.72, 1.0), cut=.075, z=.010); knob("Hall_Linen_Knob", "Y", 2.35 - .245, HY0 - .10 + .075 + .0225, 1.00, 1)
    # THE STAIR he came up: twelve treads going down south between two walls, a rail on brackets, the floor below
    n, rise, run = 13, 2.90 / 13, .25; yb = HY0 - (n - 1) * run
    with one("Hall_Stair_Treads"):
        for i in range(1, n): z = -rise * i; y = HY0 - run * (i - 1); bx(f"t{i}", ST0, ST1, y - run - .02, y, z - .03, z, wood); bx(f"r{i}", ST0, ST1, y - .02, y, z, z + rise - .03 if i > 1 else z + rise - .10, paint)
        bx(f"r{n}", ST0, ST1, yb - .02, yb, -2.90, -2.90 + rise - .03, paint)
    for nm, x0, x1 in (("W", ST0 - .20, ST0), ("E", ST1, ST1 + .20)): bx(f"Hall_Stair_Wall_{nm}", x0, x1, -6.4, HY0 - .20, -3.0, CEIL, wall, chamfer=0.0)
    for nm, x0, x1 in (("W", ST0 - .20, ST0), ("E", ST1, ST1 + .20)): bx(f"Hall_Stair_Wall_{nm}_Under", x0, x1, HY0 - .20, HY0, -3.0, 0.0, wall, chamfer=0.0)
    bx("Hall_Stair_Wall_End", ST0 - .2, ST1 + .2, -6.6, -6.4, -3.0, CEIL, wall, chamfer=0.0); bx("Hall_Stair_Ceil", ST0 - .2, ST1 + .2, -6.6, -1.60, CEIL, CEIL + .10, P.CEILING_TILE, chamfer=0.0)
    with one("Hall_Stair_Foot"):
        bx("f", ST0 - .2, ST1 + .2, -6.6, yb, -3.0, -2.90, (0.52, 0.38, 0.23, 1.0)); [bx(f"p{i}", ST0 + .15 * i, ST0 + .15 * i + .012, -6.4, yb, -2.90, -2.897, (0.38, 0.27, 0.16, 1.0), chamfer=0.0) for i in range(1, 7)]; bx("m", ST0 + .18, ST1 - .18, -5.7, -5.0, -2.90, -2.885, (0.30, 0.26, 0.22, 1.0))
        [bx(f"b{i}", a, b, c, d, -2.90, -2.74, base) for i, (a, b, c, d) in enumerate(((ST0, ST0 + .014, -6.4, yb), (ST1 - .014, ST1, -6.4, yb), (ST0, ST1, -6.4, -6.386)))]
    with one("Hall_Stair_Rail"):
        sl = rise / run; R = lambda y: (ST1 - .075, y, .90 - (HY0 - y) * sl); make_tube("r", [(ST1 - .075, HY0 + .10, .92), R(HY0 - .10), R(yb), (ST1 - .075, yb - .16, R(yb)[2] - .02)], .024, wood_dk, segments=10); [make_tube(f"k{i}", [(ST1, y, R(y)[2] - .07), (ST1 - .05, y, R(y)[2] - .06), (ST1 - .075, y, R(y)[2])], .012, BRASS) for i, y in enumerate((-1.7, -2.8, -3.9))]
        for q, x in ((0, ST0 + .008), (1, ST1 - .008)): make_prism(f"s{q}", (x, 0, 0), [(HY0, .16), (HY0, -.12), (yb, -3.0), (yb, -2.74)], .016, base, axis="X")
    with one("Hall_Stair_Newel"): bx("n0", ST1 - .02, ST1 + .08, HY0 - .03, HY0 + .06, 0, 1.08, wood_dk); bx("n1", ST1 - .035, ST1 + .095, HY0 - .045, HY0 + .075, 1.08, 1.12, wood_dk)
    # the family's pictures down the hall and down the stair; the nightlight at the baseboard
    def shot(k, w, h):
        sky, skin, cl = ((0.62, 0.68, 0.70, 1), (0.70, 0.62, 0.50, 1), (0.56, 0.62, 0.54, 1), (0.70, 0.58, 0.48, 1))[k % 4], (0.74, 0.56, 0.44, 1), ((0.34, 0.38, 0.50, 1), (0.60, 0.32, 0.28, 1), (0.84, 0.80, 0.72, 1), (0.30, 0.42, 0.36, 1)); G = [[sky] * 14 for _ in range(12)]; ppl = (3, 1, 2, 3)[k % 4]
        for q in range(ppl):
            c = 7 + (q - (ppl - 1) / 2) * 4; top = 3 + (q + k) % 2
            for j in range(12):
                for i in range(14):
                    if j >= 9 and G[j][i] == sky: G[j][i] = shade(sky, .72)
                    if top <= j < top + 3 and abs(i + .5 - c) < 1.2: G[j][i] = (0.26, 0.20, 0.16, 1) if j == top else skin
                    elif j >= top + 3 and abs(i + .5 - c) < 2.1: G[j][i] = cl[(q + k) % 4]
        return G
    for k, (sd, at, u, z, w, h) in enumerate((("S", HY0, .10, 1.55, .40, .30), ("S", HY0, 1.10, 1.50, .30, .40), ("S", HY0, -.95, 1.56, .34, .26), ("S", HY0, .62, 1.62, .22, .28), ("N", HY1 - .015, -1.35, 1.55, .46, .34), ("N", HY1 - .015, 1.55, 1.55, .32, .40), ("W", ST0, -2.35, 1.10, .30, .36), ("W", ST0, -3.15, .42, .34, .28))):
        with one(f"Hall_Photo_{k}_Frame"): flat("f", sd, at, u - w / 2 + .01, u + w / 2 - .01, 0, .018, z - h / 2 + .01, z + h / 2 - .01, wood_dk); [flat(f"g{i}", sd, at, *r, wood_dk) for i, r in enumerate(((u - w / 2, u - w / 2 + .025, 0, .030, z - h / 2, z + h / 2), (u + w / 2 - .025, u + w / 2, 0, .030, z - h / 2, z + h / 2), (u - w / 2 + .025, u + w / 2 - .025, 0, .030, z - h / 2, z - h / 2 + .025), (u - w / 2 + .025, u + w / 2 - .025, 0, .030, z + h / 2 - .025, z + h / 2)))]
        P2 = {"S": at + .018, "N": at - .018, "W": at + .018}[sd]; picture(f"Hall_Photo_{k}_Print", sd, P2, u, z, w - .052, h - .052, shot(k, w, h), thick=.004)
    # painted boarding to the chair rail along both walls, the threshold under his door, a narrow table at the hall's end
    bd = (0.80, 0.77, 0.69, 1.0)
    with one("Hall_Wainscot"):
        runs = [("S", HY0, -2.44, 1.92), ("S", HY0, 2.78, 3.6), ("N", HY1 - .015, -2.6, -.62), ("N", HY1 - .015, .62, 2.6), ("N", HY1, -3.6, -2.6), ("N", HY1, 2.6, 3.6), ("W", -3.6, HY0, HY1)]
        for i, (sd, at, a, b) in enumerate(runs):
            flat(f"w{i}", sd, at, a, b, 0, .010, .15, .88, bd, chamfer=0.0); flat(f"t{i}", sd, at, a, b, 0, .030, .88, .935, paint, chamfer=0.0); flat(f"u{i}", sd, at, a, b, 0, .018, .84, .88, paint, chamfer=0.0); n = max(1, int((b - a) / .16)); [flat(f"v{i}{k}", sd, at, a + (b - a) * k / n - .008, a + (b - a) * k / n + .008, .008, .017, .16, .84, shade(bd, .86), chamfer=0.0) for k in range(1, n)]
    bx("Hall_Threshold", -.434, .434, -.125, .085, -.006, .009, wood)
    with one("Hall_End_Table"):
        x0, x1, y0, y1 = -3.585, -3.34, -1.16, -.34; bx("t", x0, x1 + .02, y0 - .02, y1 + .02, .76, .79, wood); bx("a", x0, x1, y0 + .02, y1 - .02, .66, .76, shade(wood, .88)); [make_taper_cyl(f"l{i}", (a, b, .33), .014, .022, .66, shade(wood, .88), segments=8) for i, (a, b) in enumerate(((x0 + .03, y0 + .04), (x1 - .02, y0 + .04), (x0 + .03, y1 - .04), (x1 - .02, y1 - .04)))]; make_blob("k", (x1 + .012, -.75, .71), .017, BRASS, noise=0, rings=6, segments=8, squash=1)
        make_lathe("v", (-3.47, -1.0, .79), [(0, 0), (.045, 0), (.062, .05), (.060, .10), (.030, .16), (.034, .20), (.026, .20), (.022, .16), (0, .14)], (0.36, 0.46, 0.48, 1.0), segments=14); make_lathe("d", (-3.46, -.55, .79), [(0, 0), (.05, 0), (.10, .035), (.092, .035), (.045, .010), (0, .010)], (0.72, 0.62, 0.46, 1.0), segments=16)
    with one("Hall_End_Picture"):                                  # a landscape in a plain frame over it: hills, a field, a line of trees
        [flat(f"f{i}", "W", -3.6, *q, wood_dk) for i, q in enumerate(((-1.10, -1.05, 0, .034, 1.18, 1.82), (-.45, -.40, 0, .034, 1.18, 1.82), (-1.05, -.45, 0, .034, 1.18, 1.23), (-1.05, -.45, 0, .034, 1.77, 1.82)))]
        [flat(f"m{i}", "W", -3.6, *q, chamfer=0.0) for i, q in enumerate(((-1.05, -.45, 0, .010, 1.23, 1.77, (0.70, 0.74, 0.74, 1.0)), (-1.05, -.45, .0, .012, 1.23, 1.52, (0.44, 0.52, 0.56, 1.0)), (-1.05, -.80, 0, .013, 1.23, 1.57, (0.44, 0.52, 0.56, 1.0)), (-1.05, -.45, 0, .015, 1.23, 1.44, (0.62, 0.56, 0.32, 1.0)), (-.92, -.66, 0, .017, 1.42, 1.50, (0.24, 0.34, 0.22, 1.0)), (-.60, -.50, 0, .017, 1.40, 1.53, (0.24, 0.34, 0.22, 1.0)), (-1.05, -.45, 0, .018, 1.23, 1.31, (0.40, 0.44, 0.24, 1.0))))]
    with one("Hall_Nightlight"): make_soft_box("a", (-0.80, HY0 + 0.022, 0.33), (0.055, 0.034, 0.085), (1.0, 0.86, 0.56, 1.0), round=.35, rings=6, segments=10); bx("b", -.8375, -.7625, HY0, HY0 + .010, .245, .36, (0.86, 0.84, 0.78, 1.0))
    make_light_switch("Hall_Switch", (-.72, 0.0 - .015), axis='X', face_sign=-1, z=1.18)
    # the outside of the hall's west end, seen from his W window: siding, a corner board, the eave
    with one("House_Outside"):
        c = (0.74, 0.70, 0.62, 1.0); bx("w0", -3.80, -2.60, .10, .115, -2.9, 2.75, c, chamfer=0.0); [bx(f"w{i+1}", -3.80, -2.60, .115, .135, -2.8 + i * .20, -2.8 + i * .20 + .03, shade(c, .86), chamfer=0.0) for i in range(27)]; bx("wc", -3.84, -3.72, .10, .15, -2.9, 2.75, TRIM, chamfer=0.0)
        bx("e0", -4.30, -2.50, -.2, .65, 2.72, 2.78, TRIM, chamfer=0.0); bx("e1", -3.10, -2.50, .1, 5.8, 2.72, 2.78, TRIM, chamfer=0.0); bx("e2", -3.10, 3.1, 5.2, 5.8, 2.72, 2.78, TRIM, chamfer=0.0); bx("e3", -3.14, 3.1, 5.78, 5.84, 2.62, 2.84, shade(TRIM, .9), chamfer=0.0); bx("e4", -3.14, -3.08, .6, 5.8, 2.62, 2.84, shade(TRIM, .9), chamfer=0.0); bx("e5", -4.34, -3.08, .60, .66, 2.62, 2.84, shade(TRIM, .9), chamfer=0.0)
        bx("s0", -2.62, 2.62, 5.20, 5.225, -2.9, .80, c, chamfer=0.0); bx("s1", -2.625, -2.60, .1, 5.22, -2.9, .60, c, chamfer=0.0)


def main():
    clear_scene()
    build_shell()
    build_bed()
    build_desk_lamp()
    build_dressing()
    build_hero_props()
    build_posters()
    build_win()
    build_ceiling_infra()
    build_corners_2026_12()
    build_upstairs_hall_2026_11()
    # what is outside the windows (draft 6): the yard, the neighbours, the next street, from the upper floor
    henderson_outside("View", -2.5, ROOM_D + 0.12, -2.9)
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/jesse_bedroom.glb"))
    print(f"\n[build_jesse_bedroom] exporting to {out}")
    export_glb(out)

if __name__ == "__main__":
    main()
