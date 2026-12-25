"""_props/stage_kit.py — short words for plain staging sets (2026-12-24, draft 1).

The Volume 5 prologue's places (locales/build_low_bar.py, build_umbra_house.py …)
are only staging: a painter paints over photographs of them and the paintings are
fused into a splat. So the walls, the sizes and the silhouettes matter and the
texture does not. Everything here is made of geometry.py's own makers; `bx` takes
the six sides of a box instead of a centre and a size, because a wall, a shelf or
a step is easier to get right that way.

Blender frame: x east, y north, z up, metres. A wall is named by the side of the
room it closes and stands OUTSIDE the room's rectangle, so a room x0..x1 is clear
from x0 to x1. Glass is vertex alpha below 1 (scripts/LocaleGlass.gd makes it
glass; PlaceCapture.gd marks what is seen through it).
"""
import math, random
from .geometry import (make_box, make_cyl, make_rot_box, make_tube, make_lathe, make_prism, make_blob, make_soft_box,
                       make_taper_cyl, make_gable, make_heightfield, catenary)

GLASS = (0.62, 0.72, 0.76, 0.30)
SPINES = [(0.48, 0.20, 0.16, 1), (0.22, 0.30, 0.24, 1), (0.60, 0.52, 0.36, 1), (0.24, 0.22, 0.34, 1), (0.55, 0.38, 0.20, 1),
          (0.30, 0.14, 0.12, 1), (0.42, 0.44, 0.46, 1), (0.18, 0.24, 0.30, 1), (0.62, 0.58, 0.50, 1), (0.36, 0.28, 0.18, 1)]


def shade(c, k):
    return tuple(max(0.0, min(1.0, v * k)) for v in c[:3]) + (c[3] if len(c) > 3 else 1.0,)


def bx(name, x0, x1, y0, y1, z0, z1, col, **kw):
    return make_box(name, ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), col, **kw)


def rod(name, a, b, r, col, segments=6):
    return make_tube(name, [a, b], r, col, segments=segments)


def beam(name, a, b, w, h, col):
    """a squared timber from a to b"""
    d = [q - p for p, q in zip(a, b)]
    L = math.sqrt(sum(v * v for v in d))
    return make_rot_box(name, tuple((p + q) / 2.0 for p, q in zip(a, b)), (L, w, h), col, yaw=math.atan2(d[1], d[0]), pitch=-math.asin(d[2] / L))


# ── rooms ──────────────────────────────────────────────────────────

def wall(name, side, x0, x1, y0, y1, h, col, holes=(), t=0.2, base=None, z=0.0, ext=None):
    """the wall that closes `side` (N S E W) of the room x0..x1, y0..y1; holes are (along, z0, z1, width)"""
    ns = side in "NS"
    a0, a1 = (x0 - t, x1 + t) if ns else (y0, y1)
    def seg(nm, u0, u1, z0, z1, c, d0=0.0, d1=t):
        if u1 - u0 < 0.004 or z1 - z0 < 0.004:
            return
        if side == "N": bx(nm, u0, u1, y1 + d0, y1 + d1, z + z0, z + z1, c)
        elif side == "S": bx(nm, u0, u1, y0 - d1, y0 - d0, z + z0, z + z1, c)
        elif side == "E": bx(nm, x1 + d0, x1 + d1, u0, u1, z + z0, z + z1, c)
        else: bx(nm, x0 - d1, x0 - d0, u0, u1, z + z0, z + z1, c)
    def both(nm, u0, u1, z0, z1):
        if ext is None: seg(nm, u0, u1, z0, z1, col)
        else:
            seg(nm, u0, u1, z0, z1, col, 0.0, t * 0.6); seg(nm + "_Out", u0, u1, z0, z1, ext, t * 0.6, t)
    cur = a0
    for i, (c, z0, z1, w) in enumerate(sorted(holes)):
        both(f"{name}_Pier_{i}", cur, c - w / 2.0, 0.0, h)
        both(f"{name}_Under_{i}", c - w / 2.0, c + w / 2.0, 0.0, z0)
        both(f"{name}_Over_{i}", c - w / 2.0, c + w / 2.0, z1, h)
        cur = c + w / 2.0
    both(f"{name}_Pier_{len(holes)}", cur, a1, 0.0, h)
    if base:
        cur = a0 + (t if ns else 0.0)
        for i, (c, z0, z1, w) in enumerate(sorted(holes) + [(a1 - (t if ns else 0.0), 0, 0, 0)]):
            seg(f"{name}_Base_{i}", cur, c - w / 2.0, 0.0, 0.13, base, -0.02, 0.0)
            if z0 > 0.13: seg(f"{name}_BaseU_{i}", c - w / 2.0, c + w / 2.0, 0.0, 0.13, base, -0.02, 0.0)
            cur = c + w / 2.0


def room(name, x0, x1, y0, y1, h, wall_col, floor_col, ceil_col, holes=None, base=None, t=0.2, z=0.0, boards=0.0, seam=None, ext=None, ceiling=True, skip=""):
    """floor, four walls with holes, ceiling. holes = {"N": [(x, z0, z1, width)], …}. boards: plank width, along y"""
    holes = holes or {}
    bx(f"{name}_Floor", x0 - t, x1 + t, y0 - t, y1 + t, z - 0.12, z, floor_col)
    if boards:
        n = int((x1 - x0) / boards)
        for i in range(1, n):
            bx(f"{name}_Floor_Stock_Seam_{i}", x0 + i * boards - 0.006, x0 + i * boards + 0.006, y0, y1, z, z + 0.002, seam or shade(floor_col, 0.7))
    for s in "NSEW":
        if s not in skip:
            wall(f"{name}_Wall_{s}", s, x0, x1, y0, y1, h, wall_col, holes.get(s, ()), t, base, z, ext)
    if ceiling:
        bx(f"{name}_Ceiling", x0 - t, x1 + t, y0 - t, y1 + t, z + h, z + h + 0.12, ceil_col)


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


def window(name, side, at, c, z0, z1, w, col, cols=2, rows=2, glass=GLASS, casing=0.10, sill=0.10, t=0.2, bar=0.05):
    """a glazed window in a hole of wall(): sash, muntins, one pane of glass, casing on the room side, a sill"""
    g = t * 0.5
    for nm, u in (("L", c - w / 2.0 + bar / 2.0), ("R", c + w / 2.0 - bar / 2.0)):
        flat(f"{name}_Sash_{nm}", side, at, u - bar / 2.0, u + bar / 2.0, -g - 0.035, -g + 0.035, z0, z1, col)
    for nm, z in (("B", z0), ("T", z1 - bar)):
        flat(f"{name}_Sash_{nm}", side, at, c - w / 2.0, c + w / 2.0, -g - 0.035, -g + 0.035, z, z + bar, col)
    for i in range(1, cols):
        u = c - w / 2.0 + w * i / cols; flat(f"{name}_MunV_{i}", side, at, u - 0.02, u + 0.02, -g - 0.025, -g + 0.025, z0, z1, col)
    for i in range(1, rows):
        z = z0 + (z1 - z0) * i / rows; flat(f"{name}_MunH_{i}", side, at, c - w / 2.0, c + w / 2.0, -g - 0.025, -g + 0.025, z - 0.02, z + 0.02, col)
    flat(f"{name}_Glass", side, at, c - w / 2.0 + 0.01, c + w / 2.0 - 0.01, -g - 0.008, -g + 0.008, z0 + 0.01, z1 - 0.01, glass)
    if casing:
        k = casing
        flat(f"{name}_Case_L", side, at, c - w / 2.0 - k, c - w / 2.0, 0.0, 0.03, z0, z1 + k, col); flat(f"{name}_Case_R", side, at, c + w / 2.0, c + w / 2.0 + k, 0.0, 0.03, z0, z1 + k, col)
        flat(f"{name}_Case_T", side, at, c - w / 2.0, c + w / 2.0, 0.0, 0.03, z1, z1 + k, col)
    if sill:
        flat(f"{name}_Sill", side, at, c - w / 2.0 - casing - 0.03, c + w / 2.0 + casing + 0.03, -g, sill, z0 - 0.04, z0, col)


def door(name, side, at, c, col, w=0.9, h=2.05, frame=None, t=0.2, panels=True, knob=(0.70, 0.58, 0.30, 1.0), hinge=1, z=0.0):
    """a shut door in a hole of wall() that starts at the floor, with its frame"""
    frame = frame or shade(col, 0.8)
    for nm, u in (("L", c - w / 2.0 - 0.09), ("R", c + w / 2.0)):
        flat(f"{name}_Frame_{nm}", side, at, u, u + 0.09, 0.0, 0.03, z, z + h + 0.09, frame)
    flat(f"{name}_Frame_T", side, at, c - w / 2.0, c + w / 2.0, 0.0, 0.03, z + h, z + h + 0.09, frame)
    flat(f"{name}_Leaf", side, at, c - w / 2.0, c + w / 2.0, -0.11, -0.05, z, z + h, col)
    if panels:
        for i, (a, b) in enumerate(((0.25, 0.95), (1.10, h - 0.2))):
            for k in (-1, 1):
                flat(f"{name}_Panel_{i}{k:+d}", side, at, c + k * w * 0.23 - w * 0.15, c + k * w * 0.23 + w * 0.15, -0.05, -0.035, z + a, z + b, shade(col, 0.86))
    P = _in_wall(side, at); make_blob(f"{name}_Knob", P(c + hinge * (w / 2.0 - 0.08), 0.01, z + 1.0), 0.035, knob, noise=0.0, squash=1.0, segments=10, rings=6)


def frame(name, side, at, c, z, w, h, col, pic, tilt=0.0):
    """a framed picture on a wall"""
    flat(f"{name}_Frame", side, at, c - w / 2.0, c + w / 2.0, 0.0, 0.035, z - h / 2.0, z + h / 2.0, col)
    flat(f"{name}_Picture", side, at, c - w / 2.0 + 0.05, c + w / 2.0 - 0.05, 0.035, 0.042, z - h / 2.0 + 0.05, z + h / 2.0 - 0.05, pic)


def curtain(name, side, at, u0, u1, z0, z1, col, folds=6, depth=0.05, out=0.07):
    """a hanging curtain with real folds, 3 cm thick"""
    P = _in_wall(side, at); n = folds * 2; front, back = [], []
    for i in range(n + 1):
        u = u0 + (u1 - u0) * i / n; d = out + (depth if i % 2 else 0.0)
        front.append(P(u, d + 0.03, 0)[:2]); back.append(P(u, d, 0)[:2])
    poly = front + back[::-1]; a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1]))
    if a < 0: poly = poly[::-1]
    from .geometry import _finalize_mesh, bpy
    m = len(poly); verts = [(x, y, z0) for x, y in poly] + [(x, y, z1) for x, y in poly]
    faces = [[i, (i + 1) % m, m + (i + 1) % m, m + i] for i in range(m)]
    k = n + 1
    for i in range(n):                          # the top and the foot, strip by strip
        q = [i, i + 1, m - 2 - i, m - 1 - i]; faces.append(q[::-1]); faces.append([m + v for v in q])
    return _finalize_mesh(name, verts, faces, col)


# ── things ─────────────────────────────────────────────────────────

def books(name, x0, x1, y0, y1, z, seed=0, axis="X", top=0.30, fill=0.92):
    """a row of books standing on z, spines along `axis`"""
    rnd = random.Random(seed * 7 + 3); a, b = (x0, x1) if axis == "X" else (y0, y1); u = a
    k = 0
    while u < a + (b - a) * fill - 0.05:
        w = rnd.uniform(0.028, 0.06); h = rnd.uniform(0.62, 0.95) * top; c = SPINES[rnd.randrange(len(SPINES))]
        if axis == "X": bx(f"{name}_Stock_{k}", u, u + w - 0.004, y0 + 0.02, y1 - 0.03, z, z + h, c, chamfer=0.0)
        else: bx(f"{name}_Stock_{k}", x0 + 0.02, x1 - 0.03, u, u + w - 0.004, z, z + h, c, chamfer=0.0)
        u += w; k += 1


def bookcase(name, side, at, u0, u1, z1, col, depth=0.32, shelves=5, z0=0.0, seed=0, filled=1.0):
    """a bookcase against a wall, with its books"""
    P = _in_wall(side, at); axis = "X" if side in "NS" else "Y"
    flat(f"{name}_Back", side, at, u0, u1, 0.0, 0.03, z0, z1, shade(col, 0.8))
    for nm, u in (("L", u0), ("R", u1 - 0.035)): flat(f"{name}_Side_{nm}", side, at, u, u + 0.035, 0.0, depth, z0, z1, col)
    flat(f"{name}_Top", side, at, u0 - 0.02, u1 + 0.02, 0.0, depth + 0.02, z1, z1 + 0.04, col); flat(f"{name}_Kick", side, at, u0, u1, 0.0, depth - 0.03, z0, z0 + 0.09, shade(col, 0.8))
    step = (z1 - z0 - 0.09) / shelves
    for i in range(shelves):
        z = z0 + 0.09 + i * step; flat(f"{name}_Shelf_{i}", side, at, u0 + 0.035, u1 - 0.035, 0.03, depth - 0.01, z, z + 0.03, col)
        if random.Random(seed * 31 + i).random() > filled: continue
        a = P(u0 + 0.05, 0.05, 0); b = P(u1 - 0.05, depth - 0.04, 0)
        books(f"{name}_Books{i}", min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), z + 0.03, seed * 11 + i, axis, step - 0.05, 0.98)


def plant(name, x, y, z=0.0, h=0.7, r=0.3, pot=(0.62, 0.36, 0.24, 1.0), leaf=(0.24, 0.42, 0.22, 1.0), seed=0, trail=False):
    """a plant in a pot: thick leaves arching out of a real pot"""
    rnd = random.Random(seed + 5); pr = min(0.17, 0.45 * r + 0.03); ph = min(0.30, pr * 1.7)
    make_lathe(f"{name}_Pot", (x, y, z), [(0.0, 0.0), (pr * 0.72, 0.0), (pr, ph * 0.88), (pr * 1.08, ph * 0.88), (pr * 1.08, ph), (pr * 0.9, ph), (pr * 0.88, ph * 0.9), (0.0, ph * 0.9)], pot, segments=14)
    n = 11
    for i in range(n):
        a = i * 2.399 + rnd.uniform(-0.2, 0.2); k = rnd.uniform(0.7, 1.05); top = z + ph + (h - ph) * k * (0.6 if i % 3 else 1.0)
        dx, dy = math.cos(a) * r * k, math.sin(a) * r * k; droop = -0.45 * h if trail and i % 2 else -0.10 * h
        rod(f"{name}_Stem_{i}", (x + dx * 0.1, y + dy * 0.1, z + ph * 0.85), (x + dx * 0.6, y + dy * 0.6, top), 0.008, shade(leaf, 0.8), 5)
        make_rot_box(f"{name}_Leaf_{i}", (x + dx * 0.85, y + dy * 0.85, top + droop * 0.25), (0.62 * r + 0.06, 0.24 * r + 0.05, 0.018), shade(leaf, rnd.uniform(0.85, 1.2)), yaw=a, pitch=0.5 if not trail else 0.8)


def bottle(name, x, y, z, col, h=0.28, r=0.037):
    make_lathe(name, (x, y, z), [(0.0, 0.0), (r, 0.0), (r, h * 0.58), (r * 0.36, h * 0.74), (r * 0.36, h), (0.0, h)], col, segments=8)


def tumbler(name, x, y, z, col=(0.80, 0.74, 0.62, 0.55), h=0.09, r=0.038):
    make_lathe(name, (x, y, z), [(0.0, 0.0), (r * 0.9, 0.0), (r, h), (0.0, h)], col, segments=10)


def bowl(name, x, y, z, col, r=0.16, h=0.09):
    make_lathe(name, (x, y, z), [(0.0, 0.0), (r * 0.45, 0.0), (r, h), (r * 0.92, h), (r * 0.4, h * 0.25), (0.0, h * 0.25)], col, segments=16)


def ball(name, x, y, z, r, col, squash=1.0, noise=0.0, seed=0):
    return make_blob(name, (x, y, z), r, col, noise=noise, seed=seed, rings=8, segments=14, squash=squash)


def armchair(name, x, y, yaw, col, wood, w=0.72, soft=True):
    """a low open-armed easy chair facing local -y"""
    c, s = math.cos(yaw), math.sin(yaw); P = lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, z); hw = w / 2.0
    for u in (-hw, hw):
        rod(f"{name}_LegF_{u:+.1f}", P(u, -0.36, 0.0), P(u, -0.32, 0.60), 0.026, wood); rod(f"{name}_LegB_{u:+.1f}", P(u, 0.40, 0.0), P(u, 0.32, 0.62), 0.026, wood)
        make_rot_box(f"{name}_Arm_{u:+.1f}", P(u, -0.02, 0.62), (0.08, 0.80, 0.035), wood, yaw=yaw); make_rot_box(f"{name}_Rail_{u:+.1f}", P(u, 0.0, 0.27), (0.03, 0.70, 0.06), wood, yaw=yaw)
    for v in (-0.34, 0.33): make_rot_box(f"{name}_Cross_{v:+.1f}", P(0, v, 0.27), (w, 0.03, 0.06), wood, yaw=yaw)
    make_soft_box(f"{name}_Seat", P(0, -0.02, 0.38), (w - 0.07, 0.70, 0.17), col, yaw=yaw, round=0.3, puff=0.1)
    from .geometry import _rot3, _fix_winding, _finalize_mesh
    make_rot_box(f"{name}_Back", P(0, 0.34, 0.68), (w - 0.08, 0.15, 0.62), shade(col, 1.06), yaw=yaw, roll=-0.22)


def heap(name, x, y, r, h, cols, seed=0, z=0.0, n=9):
    """a pile of cloth: crumpled lumps, the low ones wide"""
    rnd = random.Random(seed + 1)
    for i in range(n):
        a = i * 2.399; q = r * math.sqrt((i + 0.3) / n) * 0.75; k = 1.0 - q / r
        ball(f"{name}_{i}", x + math.cos(a) * q, y + math.sin(a) * q, z + h * 0.32 * (0.6 + k), r * rnd.uniform(0.38, 0.55), cols[i % len(cols)], squash=min(1.0, h / r * 0.75), noise=0.16, seed=seed * 13 + i)


def table(name, x, y, w, d, h, col, leg=0.05, top=0.04, apron=True, yaw=0.0, inset=0.05, z=0.0):
    c, s = math.cos(yaw), math.sin(yaw); P = lambda u, v, zz: (x + u * c - v * s, y + u * s + v * c, z + zz)
    make_rot_box(f"{name}_Top", P(0, 0, h - top / 2.0), (w, d, top), col, yaw=yaw)
    for i, (a, b) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))): make_rot_box(f"{name}_Leg_{i}", P(a * (w / 2.0 - inset), b * (d / 2.0 - inset), (h - top) / 2.0), (leg, leg, h - top), shade(col, 0.85), yaw=yaw)
    if apron:
        for k in (-1, 1): make_rot_box(f"{name}_ApronX{k:+d}", P(0, k * (d / 2.0 - inset), h - top - 0.045), (w - 2 * inset, 0.025, 0.09), shade(col, 0.85), yaw=yaw); make_rot_box(f"{name}_ApronY{k:+d}", P(k * (w / 2.0 - inset), 0, h - top - 0.045), (0.025, d - 2 * inset, 0.09), shade(col, 0.85), yaw=yaw)


def round_table(name, x, y, r, h, col, base=None):
    base = base or shade(col, 0.7)
    make_cyl(f"{name}_Top", (x, y, h - 0.02), r, 0.04, col, segments=24); make_cyl(f"{name}_Post", (x, y, h / 2.0), 0.045, h - 0.04, base, segments=10); make_lathe(f"{name}_Foot", (x, y, 0.0), [(0.0, 0.0), (r * 0.62, 0.0), (r * 0.60, 0.03), (0.06, 0.08), (0.0, 0.08)], base, segments=16)


def rug(name, x0, x1, y0, y1, col, edge=None, z=0.0):
    bx(f"{name}_Edge", x0, x1, y0, y1, z, z + 0.012, edge or shade(col, 0.6)); bx(f"{name}_Field", x0 + 0.14, x1 - 0.14, y0 + 0.14, y1 - 0.14, z + 0.012, z + 0.018, col)


def radiator(name, side, at, u0, u1, col=(0.82, 0.80, 0.74, 1.0), h=0.62):
    n = int((u1 - u0) / 0.075)
    for i in range(n): flat(f"{name}_Fin_{i}", side, at, u0 + i * 0.075, u0 + i * 0.075 + 0.058, 0.05, 0.19, 0.08, h, col)
    flat(f"{name}_Rail_B", side, at, u0, u1, 0.09, 0.15, 0.10, 0.15, col); flat(f"{name}_Rail_T", side, at, u0, u1, 0.09, 0.15, h - 0.09, h - 0.04, col)
    for u in (u0 + 0.05, u1 - 0.10): flat(f"{name}_Foot_{u:.1f}", side, at, u, u + 0.05, 0.05, 0.19, 0.0, 0.09, col)


def floor_lamp(name, x, y, h=1.55, shade_col=(0.92, 0.86, 0.70, 1.0), pole=(0.30, 0.24, 0.16, 1.0)):
    make_cyl(f"{name}_Base", (x, y, 0.015), 0.15, 0.03, pole, segments=16); make_cyl(f"{name}_Pole", (x, y, h * 0.45), 0.014, h * 0.9, pole, segments=8)
    make_lathe(f"{name}_Shade", (x, y, h - 0.30), [(0.21, 0.0), (0.13, 0.30), (0.12, 0.30), (0.20, 0.0)], shade_col, segments=18, loop=True); ball(f"{name}_Bulb", x, y, h - 0.17, 0.045, (1.0, 0.95, 0.80, 1.0))


def table_lamp(name, x, y, z, h=0.55, shade_col=(0.92, 0.84, 0.64, 1.0), body=(0.55, 0.40, 0.24, 1.0)):
    make_lathe(f"{name}_Body", (x, y, z), [(0.0, 0.0), (0.08, 0.0), (0.085, 0.02), (0.045, 0.05), (0.075, h * 0.25), (0.03, h * 0.48), (0.012, h * 0.52), (0.012, h * 0.8), (0.0, h * 0.8)], body, segments=12)
    make_lathe(f"{name}_Shade", (x, y, z + h * 0.55), [(0.18, 0.0), (0.10, h * 0.45), (0.09, h * 0.45), (0.17, 0.0)], shade_col, segments=16, loop=True)


def skyline(name, x0, x1, y0, y1, seed=0, hmin=8, hmax=26, col=(0.36, 0.30, 0.30, 1.0), z=-8.0, step=5.0, along="X", lit=None):
    """blocks of buildings far outside a window, window rows and all"""
    rnd = random.Random(seed); u = x0 if along == "X" else y0; end = x1 if along == "X" else y1; k = 0
    while u < end:
        w = rnd.uniform(0.7, 1.3) * step; h = rnd.uniform(hmin, hmax); d = rnd.uniform(4, 7); c = shade(col, rnd.uniform(0.75, 1.25)); o = rnd.uniform(0, 1.0)
        if along == "X": a = (u, u + w - 0.3, y0 + o * (y1 - y0), y0 + o * (y1 - y0) + d)
        else: a = (x0 + o * (x1 - x0), x0 + o * (x1 - x0) + d, u, u + w - 0.3)
        bx(f"{name}_{k}", *a, z, z + h, c)
        if rnd.random() < 0.35: make_cyl(f"{name}_{k}_Tank", ((a[0] + a[1]) / 2, (a[2] + a[3]) / 2, z + h + 1.0), 0.8, 2.0, shade(c, 0.8), segments=10)
        g = lit or shade(c, 0.6)
        for f in range(int((h - 1.0) / 2.6)):                      # a row of windows on every floor, on the faces that look at the room
            zz = z + h - 2.0 - f * 2.6; n = int((w - 0.8) / 1.4)
            for i in range(n):
                v = u + 0.5 + i * 1.4
                if along == "X":
                    for nm, yy in (("a", a[2] - 0.03), ("b", a[3] + 0.03)): bx(f"{name}_Stock_{k}_{f}_{i}{nm}", v, v + 0.8, yy - 0.03, yy + 0.03, zz, zz + 1.3, g, chamfer=0.0)
                else:
                    for nm, xx in (("a", a[0] - 0.03), ("b", a[1] + 0.03)): bx(f"{name}_Stock_{k}_{f}_{i}{nm}", xx - 0.03, xx + 0.03, v, v + 0.8, zz, zz + 1.3, g, chamfer=0.0)
        u += w; k += 1


def tree(name, x, y, h, r, z=0.0, col=(0.34, 0.42, 0.24, 1.0), bark=(0.34, 0.27, 0.21, 1.0), seed=0):
    """a broad-leaved tree standing on ground at z"""
    rnd = random.Random(seed + 9); make_taper_cyl(f"{name}_Trunk", (x, y, z + h * 0.27 - 0.15), 0.045 * h ** 0.8 + 0.05, 0.05, h * 0.54 + 0.3, bark, segments=8)
    for i in range(6):
        a = i * 2.399; q = r * 0.5 * (0 if i == 0 else 1); ball(f"{name}_Crown_{i}", x + math.cos(a) * q, y + math.sin(a) * q, z + h * (0.60 + 0.055 * i) + (0.12 * h if i == 0 else 0), r * rnd.uniform(0.55, 0.72), shade(col, rnd.uniform(0.85, 1.15)), squash=0.85, noise=0.14, seed=seed * 7 + i)


def bush(name, x, y, r, h, z=0.0, col=(0.30, 0.38, 0.22, 1.0), seed=0):
    ball(name, x, y, z + h * 0.42, r, col, squash=h * 0.58 / r, noise=0.18, seed=seed)


def rock(name, x, y, z, r, col=(0.42, 0.40, 0.37, 1.0), seed=0, squash=0.65):
    make_blob(name, (x, y, z + r * squash * 0.35), r, col, noise=0.2, seed=seed, rings=5, segments=8, squash=squash)


def grass(name, x, y, z, h=0.45, r=0.28, col=(0.52, 0.46, 0.26, 1.0), n=9, seed=0):
    """a tussock: a clump of tapering blades, thick enough to be seen"""
    rnd = random.Random(seed + 2)
    for i in range(n):
        a = i * 2.399; q = r * math.sqrt((i + 0.4) / n); k = rnd.uniform(0.7, 1.1); X, Y = x + math.cos(a) * q * 0.45, y + math.sin(a) * q * 0.45
        make_tube(f"{name}_Stock_{i}", [(X, Y, z - 0.03), (X + math.cos(a) * q * 0.35, Y + math.sin(a) * q * 0.35, z + h * k * 0.6), (X + math.cos(a) * q * 1.1, Y + math.sin(a) * q * 1.1, z + h * k)], 0.013, shade(col, rnd.uniform(0.8, 1.2)), segments=4)


def ground(name, x0, x1, y0, y1, cell, height, col, skirt=2.0, z=0.0):
    """the land: height(x, y) in metres, a grid of `cell`"""
    nx, ny = int(round((x1 - x0) / cell)) + 1, int(round((y1 - y0) / cell)) + 1
    return make_heightfield(name, (x0, y0, z), cell, [[height(x0 + i * cell, y0 + j * cell) for i in range(nx)] for j in range(ny)], col, skirt=skirt)


def painted_ground(name, x0, x1, y0, y1, cell, height, colour, skirt=2.0):
    """ground() with a colour for every face: colour(x, y, z)"""
    o = ground(name, x0, x1, y0, y1, cell, height, (0.5, 0.5, 0.5, 1.0), skirt)
    if o is None: return o
    me = o.data; layer = me.color_attributes.get("Col")
    for p in me.polygons:
        c = p.center; k = colour(c.x, c.y, c.z)
        for li in p.loop_indices: layer.data[li].color = k
    return o


def out(name, gamma=1.0):
    """write assets/3d/locales/<name>.glb. gamma < 1 lifts the darks: a night room is
    painted dark by the painter, but its stand-in has to show where things end"""
    import os
    from .geometry import export_glb, bpy
    if bpy is not None and gamma != 1.0:
        for me in bpy.data.meshes:
            layer = me.color_attributes.get("Col")
            if layer is None or not len(layer.data): continue
            seen = {}
            for d in layer.data:
                c = tuple(d.color); k = seen.get(c)
                if k is None: k = seen[c] = tuple(max(0.0, v) ** gamma for v in c[:3]) + (c[3],)
                d.color = k
    p = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../assets/3d/locales", name + ".glb")); print("[%s] exporting to %s" % (name, p)); export_glb(p)
