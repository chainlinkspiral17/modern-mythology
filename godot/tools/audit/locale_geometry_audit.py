#!/usr/bin/env python3
"""Locale geometry audit — find the stumps.

louisiana_road, the game's most-seen backdrop (67 instances), turned
out to be 48 metres of road with a flat "sky backdrop" panel standing
33 metres in front of the camera. It read as a stump because it WAS a
stump, and nothing caught it for months. This finds the rest.

It runs every Blender locale builder with the bpy layer stubbed out,
records every make_box / make_cyl call, and reports per locale:

  · the geometry's bounding box
  · HOW FAR IT EXTENDS ALONG THE CAMERA'S VIEW DIRECTION — the number
    that decides whether a space reads as deep or as a diorama
  · BACKDROP WALLS: a large, thin, upright slab standing near the
    camera. Painting the horizon onto a panel a few metres out is
    what makes a view stop dead.

Blender build frame per _3D_MODELING_PLAYBOOK: Z-up, +Y into the
room. glTF->Godot remaps (x, z, -y), so a preset's camera_origin
(gx, gy, gz) sits at Blender (gx, -gz, gy) and looks down Blender
-Y rotated by the preset's yaw.

    python3 godot/tools/audit/locale_geometry_audit.py [--all]

Without --all only the flagged locales print.
"""
import math
import os
import re
import runpy
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BLENDER = os.path.join(ROOT, "tools", "blender")
LOCALES = os.path.join(BLENDER, "locales")
BG3D = os.path.join(ROOT, "scripts", "vn", "Background3D.gd")

# An EXTERIOR whose view stops closer than this is a diorama. There
# is deliberately no interior depth test — a kitchen is 4m deep and
# that is correct; flagging it would bury the real finds.
SHALLOW_EXTERIOR_M = 120.0
EXTERIOR_BBOX_M = 40.0
# A backdrop wall is a large thin upright slab with NOTHING BEHIND
# IT — the painted end of the world. A big thin slab with geometry
# past it is just a wall, which is fine and normal.
BACKDROP_MIN_SPAN = 18.0
BACKDROP_MAX_THICK = 0.6
BACKDROP_MIN_HEIGHT = 3.0
BACKDROP_BEHIND_FRAC = 0.04
BACKDROP_HORIZON_SPAN = 60.0
NAME_HINT = re.compile(r"sky|backdrop|horizon|cyclo", re.I)

BOXES = []
# (2026-11-09) the names recorded by a plain, axis-aligned make_box: their
# recorded box IS the part (a cylinder's, a sphere's, a sloped quad's is
# only its bounds). prop_overlap_audit's BURIED check reads only these.
TRUE_BOXES = set()
# (pass 386) upright cylinders: their top and bottom planes are exact too
# (a round table top, a plate, a coin) — buried_flat_audit reads them
Z_CYLS = set()


def _make_box(name, center, size, color=None, *a, **k):
    # `size` is FULL extents — every real make_box (both the _props
    # one and the vendored model-chapter copies) halves internally.
    # Recording it unhalved inflated every box 2x for the audit's
    # whole first life: reach was overstated by up to one prop-size,
    # thickness tests ran against doubled walls, and the camera
    # collision checks were double-conservative.
    BOXES.append((str(name), tuple(float(c) for c in center),
                  tuple(abs(float(s)) / 2.0 for s in size)))
    TRUE_BOXES.add(str(name))
    return _obj_stub(name)


def _make_cyl(name, center, radius=1.0, height=1.0, color=None,
              axis='Z', segments=8, *a, **k):
    r, h = abs(float(radius)), abs(float(height))
    half = {'Z': (r, r, h / 2), 'Y': (r, h / 2, r),
            'X': (h / 2, r, r)}.get(str(axis).upper(), (r, r, h / 2))
    BOXES.append((str(name), tuple(float(c) for c in center), half))
    if str(axis).upper() == 'Z':
        Z_CYLS.add(str(name))
    return _obj_stub(name)


class _StubVal(float):
    """Universal stub: builders do arithmetic on helper returns
    (top_z = make_counter(...) + 0.06), read .name off them, call
    them, len() palette constants (len(P.SNACK_TINTS)), and index
    color tuples. A float subclass that answers everything keeps a
    builder's main() running to completion under the stubs."""
    def __getattr__(self, _k):
        return self

    def __call__(self, *a, **k):
        return self

    def __len__(self):
        return 4

    def __getitem__(self, _i):
        return _StubVal(0.5)

    def __setitem__(self, _i, _v):
        pass

    def __fspath__(self):
        # (2026-12-21) a stubbed module's path constant (kitchen_kit's
        # os.path.join(_PK.PACK_ROOT, ...)): a path that is not there, so the
        # builder takes its no-packs branch
        return "/nonexistent/stub"

    def __index__(self):
        # Lets builder code use a stub as a list index / range bound
        # (graustark indexes a palette list with a helper return).
        return 0

    def __iter__(self):
        return iter((_StubVal(0.5), _StubVal(0.5),
                     _StubVal(0.5), _StubVal(1.0)))


_noop = _StubVal(0.9)


def _obj_stub(name):
    """Recorded-object stand-in. A bare SimpleNamespace(name=...) dies
    the moment builder code touches .data / .scale / any bpy-ish attr
    on a created object (diner did exactly that). _StubVal answers
    every attribute chain, so returning one — with the real .name
    pinned on top — keeps main() running while the recorders still
    capture the geometry."""
    o = _StubVal(0.9)
    try:
        o.name = str(name)
    except Exception:
        pass
    return o


# real _props modules whose geometry is raw meshes (_finalize_mesh): each
# piece records as its vertices' bounding box (pass 421, _props.streets —
# it builds its curbs in short pieces so those boxes stay tight on curves)
RAW_MESH_MODULES = {"streets"}
# the raw meshes whose box is NOT their shape (a curve, a skewed edge, a
# ramp): the clipping gates read a box as solid, so these are left to the
# gates that read faces (prop_overlap_audit adds them to its MESH_NAMES)
RAW_IMPRECISE = set()


def box_is_shape(verts):
    """A raw mesh's box is its shape when every vertex lies on the box's
    outline in plan and at its top or its base (a straight level curb, a
    subdivided rectangular drive) — not a curve, a diagonal strip, a ramp
    or a ribbon draped on sloped ground."""
    xs = [float(v[0]) for v in verts]; ys = [float(v[1]) for v in verts]; zs = [float(v[2]) for v in verts]
    if not xs:
        return True
    x0, x1, y0, y1, z0, z1 = min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)
    e = 1e-3
    for x, y, z in zip(xs, ys, zs):
        on_plan = abs(x - x0) < e or abs(x - x1) < e or abs(y - y0) < e or abs(y - y1) < e
        if not on_plan or (abs(z - z0) >= e and abs(z - z1) >= e):
            return False
    return True


def _move_boxes(idx, at=(0.0, 0.0, 0.0), yaw=0.0, pitch=0.0, roll=0.0, s=1.0):
    """(2026-12-25) the splat stages' kit builds a thing at the origin and then moves
    its vertices (stage_kit_b.placed, stage_kit_c8.placed_last): the recorder moves
    the recorded boxes the same way (roll about y, pitch about x, yaw about z, then
    to `at`), each to the bounds of its turned corners. Unfollowed, every house of a
    street stood at the origin: 28,128 clips on Poblano's street alone."""
    cr, sr, cp, sp, cy, sy = math.cos(roll), math.sin(roll), math.cos(pitch), math.sin(pitch), math.cos(yaw), math.sin(yaw)
    square = all(abs(math.sin(2.0 * t)) < 1e-6 for t in (yaw, pitch, roll))
    upright = abs(math.sin(pitch)) < 1e-6 and abs(math.sin(roll)) < 1e-6
    for i in idx:
        name, c, h = BOXES[i]
        pts = []
        for dx in (-1.0, 1.0):
            for dy in (-1.0, 1.0):
                for dz in (-1.0, 1.0):
                    x, y, z = (c[0] + dx * h[0]) * s, (c[1] + dy * h[1]) * s, (c[2] + dz * h[2]) * s
                    x, z = x * cr + z * sr, -x * sr + z * cr
                    y, z = y * cp - z * sp, y * sp + z * cp
                    pts.append((at[0] + x * cy - y * sy, at[1] + x * sy + y * cy, at[2] + z))
        lo = [min(q[k] for q in pts) for k in range(3)]; hi = [max(q[k] for q in pts) for k in range(3)]
        BOXES[i] = (name, tuple((lo[k] + hi[k]) / 2.0 for k in range(3)), tuple(max(0.005, (hi[k] - lo[k]) / 2.0) for k in range(3)))
        if not square:
            TRUE_BOXES.discard(name)
        if not upright:
            Z_CYLS.discard(name)


def _rec_placed(build, at=(0, 0, 0), yaw=0.0, pitch=0.0, roll=0.0, s=1.0):
    n0 = len(BOXES)
    build()
    _move_boxes(range(n0, len(BOXES)), tuple(float(v) for v in at), float(yaw), float(pitch), float(roll), float(s))


def _rec_placed_last(name, x, y, z, yaw, h):
    pre = str(name) + "_"
    _move_boxes([i for i, b in enumerate(BOXES) if b[0].startswith(pre)], (float(x), float(y), float(z) + float(h)), float(yaw))


def _rec_raw_mesh(name, verts, faces=None, base_color=None, *a, **k):
    xs = [float(v[0]) for v in verts]; ys = [float(v[1]) for v in verts]; zs = [float(v[2]) for v in verts]
    if not xs:
        return _obj_stub(name)
    if not box_is_shape(verts):
        RAW_IMPRECISE.add(str(name))
    BOXES.append((str(name), ((max(xs) + min(xs)) / 2.0, (max(ys) + min(ys)) / 2.0, (max(zs) + min(zs)) / 2.0),
                  (max(0.005, (max(xs) - min(xs)) / 2.0), max(0.005, (max(ys) - min(ys)) / 2.0),
                   max(0.005, (max(zs) - min(zs)) / 2.0))))
    return _obj_stub(name)


def install_stubs():
    """Stand in for every _props.* helper and for bpy itself."""
    bpy = types.ModuleType("bpy")
    for attr in ("ops", "data", "context", "types", "utils"):
        # _StubVal answers any attribute chain / call / len / index,
        # so direct bpy usage (bpy.data.meshes.new, bpy.context.object)
        # in the hand-rolled builders no-ops instead of raising.
        setattr(bpy, attr, _StubVal(0.9))
    sys.modules["bpy"] = bpy
    mu = types.ModuleType("mathutils")

    class Vector:
        # Minimal stand-in: diner / graustark / riverfront import
        # mathutils.Vector; without it three builders (including a
        # MODEL CHAPTER) were unmeasurable and the audit could not
        # claim completeness.
        def __init__(self, seq=(0.0, 0.0, 0.0)):
            v = list(seq) + [0.0] * (3 - len(list(seq)))
            self.x, self.y, self.z = (float(v[0]), float(v[1]),
                                      float(v[2]))

        def __iter__(self):
            return iter((self.x, self.y, self.z))

        def __getitem__(self, i):
            return (self.x, self.y, self.z)[i]

        def __add__(self, o):
            return Vector((self.x + o[0], self.y + o[1], self.z + o[2]))

        def __sub__(self, o):
            return Vector((self.x - o[0], self.y - o[1], self.z - o[2]))

        def __mul__(self, k):
            return Vector((self.x * k, self.y * k, self.z * k))

        __rmul__ = __mul__

        @property
        def length(self):
            return (self.x ** 2 + self.y ** 2 + self.z ** 2) ** 0.5

        def normalized(self):
            l = self.length or 1.0
            return Vector((self.x / l, self.y / l, self.z / l))

    mu.Vector = Vector
    sys.modules["mathutils"] = mu

    pkg = types.ModuleType("_props")
    pkg.__path__ = []
    sys.modules["_props"] = pkg

    def _rec_prism(name, center, size, color=None, *a, **k):
        return _make_box(name, center, size)

    def _rec_taper(name, center, r_bottom, r_top=0.0, height=1.0,
                   color=None, segments=10, axis='Z', *a, **k):
        return _make_cyl(name, center, max(r_bottom, r_top), height,
                         color, segments, axis)

    def _rec_round(name, center, radius, color=None, *a, **k):
        r = abs(float(radius))
        BOXES.append((str(name),
                      tuple(float(c) for c in center), (r, r, r)))
        return _obj_stub(name)

    def _rec_blob(name, center, radius, color=None, noise=0.22, seed=0,
                  rings=5, segments=9, squash=0.8, *a, **k):
        # 2026-09-24: blobs recorded as round balls of `radius` — 25% too
        # tall at the default squash 0.8, 82% too tall for the finn duffel
        # (squash 0.55), and too narrow where the noise pushes out. The
        # exact extents of _props.geometry._uv_sphere, same hash:
        def _h(a_, b_, c_=0):
            n_ = (a_ * 374761393 + b_ * 668265263 + c_ * 1442695041) & 0xFFFFFFFF
            n_ = ((n_ ^ (n_ >> 13)) * 1274126177) & 0xFFFFFFFF
            return ((n_ ^ (n_ >> 16)) & 0xFFFF) / 65536.0
        r = abs(float(radius)); sq = float(squash); nz = float(noise or 0.0)
        cx, cy, cz = (float(c) for c in center)
        xs, ys, zs = [cx], [cy], [cz + r * sq, cz - r * sq]
        for ri in range(1, int(rings)):
            phi = math.pi * ri / rings
            for si in range(int(segments)):
                th = 2.0 * math.pi * si / segments
                kk = 1.0 + (0.0 if not nz else (_h(ri, si, int(seed)) - 0.5) * 2.0 * nz)
                rr = r * kk
                xs.append(cx + rr * math.sin(phi) * math.cos(th))
                ys.append(cy + rr * math.sin(phi) * math.sin(th))
                zs.append(cz + rr * math.cos(phi) * sq)
        BOXES.append((str(name), ((max(xs) + min(xs)) / 2.0, (max(ys) + min(ys)) / 2.0, (max(zs) + min(zs)) / 2.0),
                      ((max(xs) - min(xs)) / 2.0, (max(ys) - min(ys)) / 2.0, (max(zs) - min(zs)) / 2.0)))
        return _obj_stub(name)

    def _rec_lathe(name, center, profile, color=None, segments=12, yaw=0.0, loop=False, *a, **k):
        r = max(abs(float(p[0])) for p in profile)
        zs = [float(p[1]) for p in profile]
        cx, cy, cz = (float(c) for c in center)
        BOXES.append((str(name), (cx, cy, cz + (max(zs) + min(zs)) / 2.0),
                      (r, r, (max(zs) - min(zs)) / 2.0)))
        return _obj_stub(name)

    def _rec_prism_poly(name, center, polygon, length, color=None, axis="Z", yaw=0.0, *a, **k):
        import math as _m
        us = [float(p[0]) for p in polygon]; vs = [float(p[1]) for p in polygon]
        if yaw:
            c_, s_ = _m.cos(float(yaw)), _m.sin(float(yaw))
            pts = [(u * c_ - v * s_, u * s_ + v * c_) for u, v in zip(us, vs)]
            us = [p[0] for p in pts]; vs = [p[1] for p in pts]
        hu = (max(us) - min(us)) / 2.0; hv = (max(vs) - min(vs)) / 2.0
        mu = (max(us) + min(us)) / 2.0; mv = (max(vs) + min(vs)) / 2.0
        hl = abs(float(length)) / 2.0
        cx, cy, cz = (float(c) for c in center)
        ax = str(axis).upper()
        if ax == "Z":
            BOXES.append((str(name), (cx + mu, cy + mv, cz), (hu, hv, hl)))
        elif ax == "X":
            BOXES.append((str(name), (cx, cy + mu, cz + mv), (hl, hu, hv)))
        else:
            BOXES.append((str(name), (cx + mu, cy, cz + mv), (hu, hl, hv)))
        return _obj_stub(name)

    def _real_catenary(a, b, sag, n=8):
        out = []
        for i in range(n + 1):
            t = i / n
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t,
                        a[2] + (b[2] - a[2]) * t - sag * (1.0 - (2.0 * t - 1.0) ** 2)))
        return out

    def _rec_tube(name, path, radius, color=None, *a, **k):
        r = abs(float(radius))
        xs = [float(p[0]) for p in path]; ys = [float(p[1]) for p in path]; zs = [float(p[2]) for p in path]
        BOXES.append((str(name), ((max(xs) + min(xs)) / 2.0, (max(ys) + min(ys)) / 2.0, (max(zs) + min(zs)) / 2.0),
                      ((max(xs) - min(xs)) / 2.0 + r, (max(ys) - min(ys)) / 2.0 + r, (max(zs) - min(zs)) / 2.0 + r)))
        return _obj_stub(name)

    def _rec_mesh(name, verts, faces=None, color=None, *a, **k):
        # (2026-12-20) make_mesh: a hand-built loft (a hung coat's body) as
        # the box round its vertices
        xs = [float(v[0]) for v in verts]; ys = [float(v[1]) for v in verts]; zs = [float(v[2]) for v in verts]
        BOXES.append((str(name), ((max(xs) + min(xs)) / 2.0, (max(ys) + min(ys)) / 2.0, (max(zs) + min(zs)) / 2.0),
                      ((max(xs) - min(xs)) / 2.0, (max(ys) - min(ys)) / 2.0, (max(zs) - min(zs)) / 2.0)))
        return _obj_stub(name)

    def _rec_rot_box(name, center, size, color=None, yaw=0.0, pitch=0.0, roll=0.0, *a, **k):
        import math as _m
        cx, cy, cz = (float(c) for c in center)
        hx, hy, hz = (abs(float(s)) / 2.0 for s in size)
        cy_, sy_ = _m.cos(float(yaw)), _m.sin(float(yaw)); cp, sp = _m.cos(float(pitch)), _m.sin(float(pitch))
        cr, sr = _m.cos(float(roll)), _m.sin(float(roll))
        ex = ey = ez = 0.0
        for i in (-1, 1):
            for j in (-1, 1):
                for kk in (-1, 1):
                    dx, dy, dz = i * hx, j * hy, kk * hz
                    dy, dz = dy * cr - dz * sr, dy * sr + dz * cr
                    dx, dz = dx * cp + dz * sp, -dx * sp + dz * cp
                    dx, dy = dx * cy_ - dy * sy_, dx * sy_ + dy * cy_
                    ex, ey, ez = max(ex, abs(dx)), max(ey, abs(dy)), max(ez, abs(dz))
        BOXES.append((str(name), (cx, cy, cz), (ex, ey, ez)))
        # (2026-12-23) A box turned off the axes is recorded as its
        # axis-aligned bounds, which are fatter than the box: a wall slab
        # yawed to a round tower's tangent "clips" every calendar and life
        # ring hung on its face. Like a curved street piece (pass 421), its
        # box is not its shape, so the box-vs-box overlap check skips it.
        def _off_axis(a):
            q = (float(a) / (_m.pi / 2.0)) % 1.0
            return min(q, 1.0 - q) > 1e-3
        if _off_axis(yaw) or _off_axis(pitch) or _off_axis(roll):
            RAW_IMPRECISE.add(str(name))
        return _obj_stub(name)

    def _rec_rolling_heights(rows, cols, amp, seed=0, base=0.0, bumps=3, *a, **k):
        # geometry.rolling_heights is pure data: hand the recorder a grid
        # spanning the same envelope (base +/- amp) so the heightfield it
        # feeds is measured instead of read as a stub (2026-10-18: the
        # riverbed sand read as 96% sky to the vantage gate)
        g = [[float(base)] * int(cols) for _ in range(int(rows))]
        g[0][0], g[-1][-1] = float(base) + float(amp), float(base) - float(amp)
        return g

    def _rec_heightfield(name, origin, cell, heights, color=None, skirt=0.3, *a, **k):
        rows, cols = len(heights), len(heights[0])
        zs = [float(h) for row in heights for h in row]
        lo, hi = min(zs), max(zs) 
        ox, oy, oz = (float(c) for c in origin)
        cell = float(cell); skirt = float(skirt)
        span = max((cols - 1) * cell, (rows - 1) * cell)
        if span <= 60.0:
            BOXES.append((str(name), (ox + (cols - 1) * cell / 2.0, oy + (rows - 1) * cell / 2.0, oz + (hi + lo - skirt) / 2.0),
                          ((cols - 1) * cell / 2.0, (rows - 1) * cell / 2.0, (hi - lo + skirt) / 2.0)))
            return _obj_stub(name)
        # (pass 475) A TERRAIN is not its bounding box. highway_101's headland
        # (200 x 500 m, sea floor to a 28 m crest) recorded as one box made
        # every pole arm, sea stack and road decal over it a clip. Record it
        # as ~16 m tiles, each spanning only its own corners' heights (the
        # rim tiles down to the skirt): what stands above the ground or off
        # beside a slope is no longer "inside" it.
        T = max(1, int(round(16.0 / cell)))
        for r0 in range(0, rows - 1, T):
            for c0 in range(0, cols - 1, T):
                r1, c1 = min(rows - 1, r0 + T), min(cols - 1, c0 + T)
                tz = [float(heights[r][c]) for r in range(r0, r1 + 1) for c in range(c0, c1 + 1)]
                tlo, thi = min(tz), max(tz)
                if r0 == 0 or c0 == 0 or r1 == rows - 1 or c1 == cols - 1:
                    tlo = min(tlo, -skirt)
                BOXES.append(("%s_T%d_%d" % (name, r0 // T, c0 // T),
                              (ox + (c0 + c1) * cell / 2.0, oy + (r0 + r1) * cell / 2.0, oz + (thi + tlo) / 2.0),
                              ((c1 - c0) * cell / 2.0, (r1 - r0) * cell / 2.0, max(0.01, (thi - tlo) / 2.0))))
        return _obj_stub(name)

    def _rec_soft_box(name, center, size, color=None, yaw=0.0, *a, **k):
        # (2026-10-20) a superellipsoid: its rotated box, the top and bottom
        # swollen by `puff`
        sz = list(size)
        sz[2] = abs(float(sz[2])) * (1.0 + float(k.get("puff", 0.0)))
        return _rec_rot_box(name, center, sz, color, yaw=yaw)

    _RECORDERS = {
        "make_box": _make_box, "make_cyl": _make_cyl,
        "make_soft_box": _rec_soft_box,
        "make_chamfer_box": _rec_prism, "make_wedge": _rec_prism,
        "make_gable": _rec_prism, "make_taper_cyl": _rec_taper,
        "make_dome": _rec_round, "make_blob": _rec_blob,
        # DETAIL DRAFT 1 primitives (2026-09-05)
        "make_lathe": _rec_lathe, "make_prism": _rec_prism_poly,
        "make_tube": _rec_tube, "make_rot_box": _rec_rot_box,
        "make_mesh": _rec_mesh,
        # catenary is pure math, not geometry: stubbed to 0.9 it made
        # every strung wire (fences, power lines, chains) record as a
        # point at (0.5, 0.5, 0.5) — invisible to every gate (2026-09-22)
        "catenary": _real_catenary,
        "make_heightfield": _rec_heightfield,
        "rolling_heights": _rec_rolling_heights,
    }

    class _Any(types.ModuleType):
        def __getattr__(self, item):
            return _RECORDERS.get(item, _noop)

    # Discover the real _props.* module names instead of guessing —
    # a hardcoded list silently skipped 66 of 81 builders on the
    # first run, which would have hidden every stump but one.
    names = set()
    props_dir = os.path.join(BLENDER, "_props")
    if os.path.isdir(props_dir):
        names |= {f[:-3] for f in os.listdir(props_dir)
                  if f.endswith(".py") and not f.startswith("__")}
    for f in os.listdir(LOCALES):
        if f.endswith(".py"):
            src = open(os.path.join(LOCALES, f)).read()
            names |= set(re.findall(r"from _props\.([a-z_0-9]+) import", src))
            names |= set(re.findall(r"from _props import ([a-z_0-9]+)", src))
    for sub in sorted(names):
        m = _Any("_props." + sub)
        if sub == "pack_props":
            # (2026-12-21) the packs read as ABSENT under the stubs: the kits
            # test os.path.isdir(os.path.join(PACK_ROOT, ...)) at import, and a
            # stub value there raised, leaving Cedar Tower, the vehicle cab and
            # every builder importing kitchen_kit / views / trees unmeasured
            m.PACK_ROOT = os.path.join(os.sep, "nonexistent", "mm_packs")
        sys.modules["_props." + sub] = m
        setattr(pkg, sub, m)

    # _props.detail contains REAL geometry logic (make_far_bands lays
    # out the horizon bands). Stubbing it to noops made the audit
    # blind to exactly the fix it demanded — half the patched locales
    # stayed flagged because their bands were never recorded. Execute
    # the real module with its relative geometry import resolving to
    # the recording stub above.
    # Every COMPOSITE prop module belongs here for the same reason:
    # objects.py (bottles/cans/glassware), drones.py (the vol7
    # Oneironautics units) and creatures.py (the crow) emit their
    # geometry through the recording helpers, but only if the module
    # itself RUNS. Stubbed, `make_crow(...)` is a no-op and the audit
    # cannot see the bird at all — three locales' crows recorded ZERO
    # objects before this line was widened (2026-08-12), which also
    # means their clipping went unchecked.
    for real_mod in ("detail", "trees", "objects", "drones",
                     "creatures", "figures", "vehicles", "buildings", "furniture", "structure", "merch", "shelving", "decor",
                     "food_service", "cleaning", "coolers_drinks",
                     "signage", "store_fixtures", "safety",
                     # (pass 400) Finn's wood, one look in five rooms: stubbed,
                     # the hexagon was nobody's subject and nobody's clip
                     "charred_wood",
                     # (pass 454) Olaf's bowls, one bowl in two rooms: stubbed,
                     # the bakery's four bowls recorded as nothing at all
                     "cedar_bowls",
                     # whole ROOMS shared by two locales (2026-10-06: the
                     # Ramos kitchen is one room dressed twice) — last, as
                     # they import the modules above
                     "ramos_kitchen", "kitchen_kit", "miller_kitchen", "views", "small_wood_house",
                     # the bigger-room shift (2026-10-09): a context manager;
                     # stubbed, `with shifted(...)` raised and the builder
                     # recorded only up to its first shifted group
                     "plan",
                     # (pass 375) the builders' view-tag helper: a context
                     # manager too — stubbed, The Foxhole recorded without
                     # the hundred and six people the pass had just built
                     "view_tags",
                     # (pass 421) curbs, walks, curb cuts, driveways and
                     # lawns built as raw meshes along a street's path:
                     # stubbed, Meadowlark recorded no street edge at all
                     "streets",
                     # (2026-12-25) the splat stages' kit: builders take it
                     # with `import *`, which a stub cannot answer (__all__)
                     "stage_kit", "stage_kit_b", "stage_kit_c8", "stage_kit_c9"):
        mpath = os.path.join(BLENDER, "_props", real_mod + ".py")
        if not os.path.exists(mpath):
            continue
        real = types.ModuleType("_props." + real_mod)
        real.__package__ = "_props"
        real.__file__ = mpath
        sys.modules["_props." + real_mod] = real
        setattr(pkg, real_mod, real)
        exec(compile(open(mpath).read(), mpath, "exec"), real.__dict__)
        if real_mod in RAW_MESH_MODULES:
            real.__dict__["_finalize_mesh"] = _rec_raw_mesh
        if real_mod == "stage_kit_b":
            real.__dict__["placed"] = _rec_placed
        if real_mod == "stage_kit_c8":
            real.__dict__["placed_last"] = _rec_placed_last
    # (pass 376) THE OTHER PEOPLE. human_sculpt.human_figure builds a person
    # straight on bpy, past every recorder: Graustark's street people, the
    # parishioners at St. Jude, Harmony Creek's neighbours and the New
    # Orleans office's were invisible to every gate — a figure in front of
    # a lens, in a doorway or through a table was nobody's finding. Each is
    # recorded as a standing person: two legs, a torso, a head.
    heights = {"male_avg": 1.80, "male_tall": 1.90, "male_heavy": 1.74, "female_avg": 1.66,
               "female_slim": 1.68, "teen": 1.66, "child": 1.10, "elderly": 1.66}

    def _rec_human(name, base_x, base_y, base_z, scale=1.0, facing='-Y', body_type='male_avg', *a, **k):
        h = heights.get(str(body_type), 1.75) * float(scale)
        x, y, z = float(base_x), float(base_y), float(base_z)
        wide = (0.28 if str(body_type) == "male_heavy" else 0.22) * float(scale)
        deep = 0.13 * float(scale)
        across_y = str(facing).upper().lstrip('+-') == 'X'      # the shoulders run across the way they face
        hx, hy = (deep, wide) if across_y else (wide, deep)
        ox, oy = (0.0, 0.09 * float(scale)) if across_y else (0.09 * float(scale), 0.0)
        leg_h = 0.47 * h
        for side, sg in (("L", -1.0), ("R", 1.0)):
            BOXES.append(("%s_Leg_%s" % (name, side), (x + sg * ox, y + sg * oy, z + leg_h / 2.0),
                          (0.075 * float(scale), 0.075 * float(scale), leg_h / 2.0)))
        BOXES.append(("%s_Torso" % name, (x, y, z + leg_h + 0.175 * h), (hx, hy, 0.175 * h)))
        BOXES.append(("%s_Head" % name, (x, y, z + 0.91 * h), (0.11 * float(scale), 0.11 * float(scale), 0.09 * h)))
        px, py = (0.0, 0.26 * float(scale)) if across_y else (0.26 * float(scale), 0.0)
        return {"hands": {"L": (x - px, y - py, z + 0.46 * h), "R": (x + px, y + py, z + 0.46 * h)},
                "head_base_z": z + 0.86 * h, "shoulder_z": z + 0.80 * h}

    for hs_name in ("human_sculpt", "human_sculpt_v2"):
        hs = _Any(hs_name)
        hs.human_figure = _rec_human
        hs.PROP = {}
        sys.modules[hs_name] = hs
    global STUBS_ON
    STUBS_ON = True


# set by install_stubs(); vantage_obstruction_audit.boxes_for checks it
# before recording, since what it records goes to the shared disk cache
STUBS_ON = False


def camera_presets():
    """preset id -> (origin Vector3 tuple, yaw radians, scene path)."""
    src = open(BG3D).read()
    out = {}
    for m in re.finditer(
            r'"([a-z0-9_]+)":\s*\{(.*?)\n\t\},', src, re.S):
        pid, body = m.group(1), m.group(2)
        sm = re.search(r'"scene":\s*"res://scenes/locales/([a-z0-9_]+)\.tscn"',
                       body)
        om = re.search(r'"camera_origin":\s*Vector3\(([-\d.]+),\s*([-\d.]+),'
                       r'\s*([-\d.]+)\)', body)
        if not (sm and om):
            continue
        # Yaw is the rotation's second component — written either as
        # deg_to_rad(N) or as raw radians. Matching only the former
        # defaulted raw-radian presets to yaw 0 and produced a false
        # positive (riverfront_park, which looks NW at 0.49 rad, was
        # measured looking S and reported an 18m stump).
        ym = re.search(r'"camera_rotation":\s*Vector3\([^,]+,\s*'
                       r'deg_to_rad\(([-\d.]+)\)', body)
        if ym:
            yaw = math.radians(float(ym.group(1)))
        else:
            ym = re.search(r'"camera_rotation":\s*Vector3\([^,]+,'
                           r'\s*([-\d.]+)\s*,', body)
            yaw = float(ym.group(1)) if ym else 0.0
        out.setdefault(sm.group(1), []).append(
            (pid, tuple(float(om.group(i)) for i in (1, 2, 3)), yaw))
    return out


# (2026-12-25) THE SPLAT STAGES. The angle tool's stand-in sets (tools/splat/; they
# build with _props.stage_kit*, or are cut from a set that does) are not game rooms:
# pale shapes that tell the painter where things stand. The room gates skipped them
# by accident until the merge (their kit crashed the recorder); now they skip them
# by rule, until the recorder keeps a turned part turned — its square bounds made
# a turned chair's back "poke" through its seat, a curved street's row houses
# "clip" each other by metres. MEASURE_STAGES=1 measures them anyway (the build
# check, blender_dryrun_audit, always runs them).
MEASURE_STAGES = os.environ.get("MEASURE_STAGES", "") == "1"


def is_splat_stage(path):
    try:
        src = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return False
    if "_props.stage_kit" in src:
        return True
    for m in re.findall(r"^\s*(?:import|from)\s+(build_[a-z0-9_]+)", src, re.M):
        q = os.path.join(os.path.dirname(path), m + ".py")
        if os.path.exists(q) and "_props.stage_kit" in open(q, encoding="utf-8", errors="replace").read():
            return True
    return False


def skipped_stage(path):
    return not MEASURE_STAGES and is_splat_stage(path)


def run_builder(path):
    BOXES.clear()
    if skipped_stage(path):
        return [], None
    safety = sys.modules.get("_props.safety")
    grids = getattr(safety, "CEILING_GRIDS", None)
    if isinstance(grids, list):
        grids.clear()     # the ceiling grids are this builder's alone
    mod_dir = os.path.dirname(path)
    if mod_dir not in sys.path:
        sys.path.insert(0, mod_dir)
    try:
        g = runpy.run_path(path, run_name="_audit")
    except Exception as e:
        return None, "%s: %s" % (type(e).__name__, e)
    # builders gate their work behind main(); call every build_* fn
    fns = [v for k, v in g.items()
           if k.startswith("build_") and callable(v)]

    def _all():
        for fn in fns:
            try:
                fn()
            except TypeError:
                pass          # takes args — part of a larger composition
            except Exception:
                pass
    _all()
    # (2026-11-09) the build_* functions run here in definition order, not
    # the builder's: a fixture may be made before the ceiling it snaps to
    # registers its grid (safety.on_ceiling_grid). With a grid known, record
    # again, the grids in hand.
    if isinstance(grids, list) and grids:
        BOXES.clear()
        _all()
    return list(BOXES), None


def analyse(boxes, cams):
    xs0 = min(c[0] - h[0] for _, c, h in boxes)
    xs1 = max(c[0] + h[0] for _, c, h in boxes)
    ys0 = min(c[1] - h[1] for _, c, h in boxes)
    ys1 = max(c[1] + h[1] for _, c, h in boxes)
    zs1 = max(c[2] + h[2] for _, c, h in boxes)
    report = {"bbox": (xs1 - xs0, ys1 - ys0, zs1), "reach": None,
              "backdrops": []}
    if cams:
        best = 0.0
        for _pid, (gx, gy, gz), yaw in cams:
            # Godot camera forward is -Z rotated by yaw about +Y:
            # forward_godot = (-sin y, 0, -cos y). Blender maps
            # (x, -z): forward_blender = (-sin y, +COS y). The
            # original -cos coincided with the truth only at yaw 180
            # (louisiana) — every other preset was measured looking
            # BACKWARD, which hid cabin_road's Sky wall standing
            # 24m in front of the real view.
            bx, by = gx, -gz
            vx, vy = -math.sin(yaw), math.cos(yaw)
            far = 0.0
            for _n, c, h in boxes:
                d = (c[0] - bx) * vx + (c[1] - by) * vy
                far = max(far, d + max(h[0], h[1]))
            best = max(best, far)
        report["reach"] = best
        for n, c, h in boxes:
            span = max(h[0], h[1]) * 2
            thick = min(h[0], h[1]) * 2
            if thick > BACKDROP_MAX_THICK or h[2] * 2 < BACKDROP_MIN_HEIGHT:
                continue
            # A wall with nothing behind it is only a FAULT if it is
            # standing in for the horizon. A 22m 'House_Wall' behind a
            # porch is architecture and correctly ends the view; a
            # 104m slab named 'Sky' is a painted backdrop.
            if not (NAME_HINT.search(n) or span >= BACKDROP_HORIZON_SPAN):
                continue
            for _pid, (gx, gy, gz), yaw in cams:
                bx, by = gx, -gz
                vx, vy = -math.sin(yaw), math.cos(yaw)
                d = (c[0] - bx) * vx + (c[1] - by) * vy
                if d <= 0:
                    continue
                # THE TEST: how much of the locale lies beyond it?
                behind = sum(
                    1 for _n2, c2, _h2 in boxes
                    if (c2[0] - bx) * vx + (c2[1] - by) * vy > d + 1.0)
                # Both cases are faults now. A horizon-named slab
                # with nothing behind it is a painted backdrop; one
                # WITH geometry behind it is an OCCLUDER — it hides
                # the horizon that exists (this is how 11 'fixed'
                # exteriors kept their new far bands invisible: the
                # old Sky wall was still standing in front of them).
                report["backdrops"].append((n, d, span, behind))
                break
    return report


def check_gate_position(path):
    """Code after `if __name__ == "__main__": main()` never exists
    when main() runs — Blender executes the file top-to-bottom and
    the gate CALLS main() mid-file. 14 exteriors shipped their
    entire 2026-08 horizon wave as dead code this way: every one
    NameError'd at build time and kept its stale GLB, silently.
    The gate must be the last statement in every builder."""
    lines = open(path).read().split("\n")
    gate = None
    for i, ln in enumerate(lines):
        if ln.startswith("if __name__"):
            gate = i
            break
    if gate is None:
        return None
    for ln in lines[gate + 1:]:
        if ln.startswith(("def ", "class ")) or re.match(r"^[A-Z_]+\s*=", ln):
            return "code after the __main__ gate (dead at build time)"
    return None


def main():
    show_all = "--all" in sys.argv
    install_stubs()
    cams = camera_presets()
    rows, errs = [], []
    for f in sorted(os.listdir(LOCALES)):
        if not (f.startswith("build_") and f.endswith(".py")):
            continue
        name = f[6:-3]
        gate_err = check_gate_position(os.path.join(LOCALES, f))
        if gate_err:
            errs.append((name, gate_err))
        boxes, err = run_builder(os.path.join(LOCALES, f))
        if err:
            errs.append((name, err))
            continue
        if not boxes:
            continue
        rows.append((name, analyse(boxes, cams.get(name, [])), len(boxes)))

    flagged = []
    for name, r, n in rows:
        why = []
        if r["backdrops"]:
            bn, bd, bs, bh = r["backdrops"][0]
            kind_s = "OCCLUDER (hides the horizon behind it)" if bh > 2 \
                else "BACKDROP (painted end of the world)"
            why.append("%s %r %.0fm out, %.0fm wide, %d parts behind"
                       % (kind_s, bn, bd, bs, bh))
        outdoor = max(r["bbox"][0], r["bbox"][1]) > EXTERIOR_BBOX_M
        if r["reach"] is not None and outdoor and r["reach"] < SHALLOW_EXTERIOR_M:
            why.append("exterior view stops at %.0fm" % r["reach"])
        if why:
            flagged.append((name, why, r, n))

    print("locale_geometry_audit · %d builders, %d with camera presets"
          % (len(rows), sum(1 for n, _, _ in rows if cams.get(n))))
    if show_all:
        for name, r, n in rows:
            print("  %-30s %5d parts  bbox %5.0fx%-5.0f reach %s"
                  % (name, n, r["bbox"][0], r["bbox"][1],
                     "%.0fm" % r["reach"] if r["reach"] is not None else "-"))
    print("\n%d flagged:" % len(flagged))
    for name, why, r, n in flagged:
        print("  · %-28s %s" % (name, "; ".join(why)))
    if errs:
        print("\n%d builder(s) would not run headless:" % len(errs))
        for name, e in errs[:8]:
            print("    %-28s %s" % (name, e[:70]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
