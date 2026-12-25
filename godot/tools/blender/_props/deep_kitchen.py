"""THE MILLER KITCHEN, DEEP (draft 1, 2026-12-25): the shapes behind `_props/miller_kitchen.py`.

Andy, of the Volume 6 prologue: "the vol 6 prologue locales are going to need a
deeper build. they break too easily." A painter sees this room as pale clay and
invents what it cannot read, so everything here is a shape first: real joinery,
cloth with folds, frames with depth, things on every surface, and a room behind
every opening. The room's plan, the story's props and their places stay in
miller_kitchen.py; this file knows how to make them.

  shapes     bag (many parts, one mesh, own colours), Face (a wall to hang things on),
             panel / ring (joinery and frames as one bevelled solid), sheet, loft, cloth
  furniture  chairs, stools, sofa, armchair, lamps, bookcase, plants
  kitchen    cabinets, sink, hood, range, fridge, the things on the counters
Draft 2 targets: the drawers' insides (one left open); the fridge opened for ch6's
pickle jar; cloth laid by a solver instead of by sines; the pantry's shelves behind
its door; the closet under the stair opened for ch5's album.
"""
import contextlib
import math
import random
import types

from . import geometry as G
from .geometry import (make_box, make_cyl, make_chamfer_box, make_taper_cyl, make_lathe, make_rot_box, make_blob,
                       make_tube, make_mesh, make_soft_box, make_prism)

REAL = isinstance(getattr(G, "__dict__", {}).get("_finalize_mesh"), types.FunctionType)      # False under the audits' recorder
_BAG = []
BLACK = (0.10, 0.10, 0.11, 1.0)
WHITE = (0.94, 0.93, 0.90, 1.0)
CREAM = (0.92, 0.89, 0.80, 1.0)
PAPER = (0.93, 0.91, 0.85, 1.0)
STEEL = (0.68, 0.69, 0.70, 1.0)
STEEL_DK = (0.46, 0.47, 0.49, 1.0)
IRON = (0.20, 0.19, 0.18, 1.0)
BRASS = (0.74, 0.60, 0.34, 1.0)
OAK = (0.60, 0.42, 0.26, 1.0)
OAK_DK = (0.42, 0.28, 0.18, 1.0)
WICKER = (0.66, 0.50, 0.32, 1.0)
LEAF = (0.30, 0.46, 0.28, 1.0)
LEAF_LT = (0.42, 0.56, 0.32, 1.0)
CLAY = (0.72, 0.42, 0.28, 1.0)


def shade(c, k):
    return tuple(min(1.0, v * k) for v in c[:3]) + (c[3],)


# ── many parts, one mesh ──────────────────────────────────────────
def _outward(verts, faces):
    """a closed part wound the same way all over is turned outward by its volume"""
    vol = 0.0
    for f in faces:
        x0, y0, z0 = verts[f[0]]
        for i in range(1, len(f) - 1):
            x1, y1, z1 = verts[f[i]]
            x2, y2, z2 = verts[f[i + 1]]
            vol += x0 * (y1 * z2 - z1 * y2) - y0 * (x1 * z2 - z1 * x2) + z0 * (x1 * y2 - y1 * x2)
    return [list(reversed(f)) for f in faces] if vol < 0 else [list(f) for f in faces]


@contextlib.contextmanager
def bag(name, tint=None, split=None):
    """Every part made inside becomes ONE mesh `name` (a view tag stays at the end),
    each part in its own colour; panes (alpha under .98) go to `<stem>_Glass`, because
    glass and solid cannot share a surface. `tint(part, colour)` recolours, `split(part)`
    names a sub-mesh (roofs, leaves, so that each keeps its own surface in the game)."""
    if not REAL:                                    # the audits read the parts by name
        yield
        return
    parts, keep = [], G._finalize_mesh
    G._finalize_mesh = lambda n, v, f, c: parts.append((n, v, f, tint(n, c) if tint else c)) or None
    _BAG.append(parts)
    try:
        yield
    finally:
        G._finalize_mesh = keep
        _BAG.pop()
    stem, tag = (name[:name.index("__")], name[name.index("__"):]) if "__" in name else (name, "")
    groups = {}
    for p in parts:
        k = split(p[0]) if split else ""
        groups.setdefault((k, p[3][3] < 0.98), []).append(p)
    for (k, glass), ps in groups.items():
        nm = stem + (("_" + k) if k else "") + ("_Glass" if glass else "") + tag
        if _BAG:                                    # a bag in a bag: hand the parts up
            _BAG[-1].extend(ps)
        else:
            _emit(nm, ps)


def _emit(name, parts):
    verts, faces, cols = [], [], []
    for _n, v, f, c in parts:
        b = len(verts)
        verts.extend(v)
        for q in f:
            faces.append([b + i for i in q])
            cols.append((c, len(q)))
    if G.bpy is None:
        return None
    obj = G._finalize_mesh(name, verts, faces, (1, 1, 1, 1))
    me = obj.data
    layer = me.vertex_colors["Col"] if hasattr(me, "vertex_colors") else me.color_attributes["Col"]
    flat = []
    for c, n in cols:
        flat.extend(list(c) * n)
    layer.data.foreach_set("color", flat)
    return obj


def mesh(name, verts, faces, col):
    """a closed part of our own, wound alike all over: turned outward, and kept so"""
    if not REAL:
        return make_mesh(name, verts, faces, col)
    return G._finalize_mesh(name, verts, _outward(verts, faces), col)


def sheet(name, rows, thick, col):
    """cloth, paper, a rug: a grid of points given a thickness"""
    if not REAL:
        return make_mesh(name, [p for r in rows for p in r], [[0, 1, 2]], col)
    nu, nv = len(rows), len(rows[0])
    top, bot = [], []
    for i in range(nu):
        for j in range(nv):
            a, b = rows[max(i - 1, 0)][j], rows[min(i + 1, nu - 1)][j]
            c, d = rows[i][max(j - 1, 0)], rows[i][min(j + 1, nv - 1)]
            u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
            w = (d[0] - c[0], d[1] - c[1], d[2] - c[2])
            n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
            l = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2) or 1.0
            p, h = rows[i][j], thick / 2.0 / l
            top.append((p[0] + n[0] * h, p[1] + n[1] * h, p[2] + n[2] * h))
            bot.append((p[0] - n[0] * h, p[1] - n[1] * h, p[2] - n[2] * h))
    m = nu * nv
    F = []
    for i in range(nu - 1):
        for j in range(nv - 1):
            a, b, c, d = i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1
            F.append([a, b, c, d])
            F.append([m + d, m + c, m + b, m + a])
    rim = [(i, 0) for i in range(nu)] + [(nu - 1, j) for j in range(1, nv)] + [(i, nv - 1) for i in range(nu - 2, -1, -1)] + [(0, j) for j in range(nv - 2, 0, -1)]
    ids = [i * nv + j for i, j in rim]
    for a, b in zip(ids, ids[1:] + ids[:1]):
        F.append([b, a, m + a, m + b])
    return mesh(name, top + bot, F, col)


def loft(name, rings, col):
    """rings of the same count, closed at both ends"""
    if not REAL:
        return make_mesh(name, [p for r in rings for p in r], [[0, 1, 2]], col)
    n = len(rings[0])
    V = [p for r in rings for p in r]
    F = []
    for k in range(len(rings) - 1):
        a, b = k * n, (k + 1) * n
        for s in range(n):
            t = (s + 1) % n
            F.append([a + s, a + t, b + t, b + s])
    F.append(list(reversed(range(n))))
    F.append(list(range(len(V) - n, len(V))))
    return mesh(name, V, F, col)


class Face:
    """A wall's room face at (x, y), looking `n` ('-Y', '+Y', '-X', '+X') into the room.
    u runs along the wall (+x or +y), d out of the wall, z up. z0 lifts all of it."""

    def __init__(self, x, y, n, z0=0.0):
        self.x, self.y, self.n, self.z0 = x, y, n, z0
        self.s = -1.0 if n[0] == '-' else 1.0
        self.ax = n[1] == 'X'

    def p(self, u, d, z):
        return (self.x + self.s * d, self.y + u, self.z0 + z) if self.ax else (self.x + u, self.y + self.s * d, self.z0 + z)

    def box(self, name, u, d0, z, su, sd, sz, col, chamfer=None):
        """from depth d0 out to d0 + sd, centred on u and z"""
        c = self.p(u, d0 + sd / 2.0, z)
        return make_box(name, c, (sd, su, sz) if self.ax else (su, sd, sz), col, chamfer=chamfer)

    def cyl(self, name, u, d, z, r, h, col, along='d', segments=12):
        ax = {'d': 'X' if self.ax else 'Y', 'u': 'Y' if self.ax else 'X', 'z': 'Z'}[along]
        return make_cyl(name, self.p(u, d, z), r, h, col, axis=ax, segments=segments)

    def tube(self, name, pts, r, col, segments=8):
        return make_tube(name, [self.p(*q) for q in pts], r, col, segments=segments)

    def ring(self, name, u, z, w, h, prof, col, cap=False, back=True):
        """The rectangle w x h lofted through `prof` [(inset, d), ...]: a picture frame (closed on
        itself), or with cap=True a door leaf, a drawer front, a raised panel: one bevelled solid."""
        V = []
        for ins, d in prof:
            hw, hh = w / 2.0 - ins, h / 2.0 - ins
            V += [self.p(u - hw, d, z - hh), self.p(u + hw, d, z - hh), self.p(u + hw, d, z + hh), self.p(u - hw, d, z + hh)]
        F, m = [], len(prof)
        for k in range(m if not cap else m - 1):
            a, b = 4 * k, 4 * ((k + 1) % m)
            for s in range(4):
                t = (s + 1) % 4
                F.append([a + s, a + t, b + t, b + s])
        if cap:
            F.append([3, 2, 1, 0])
            F.append([4 * m - 4, 4 * m - 3, 4 * m - 2, 4 * m - 1])
        return mesh(name, V, F, col)

    def door(self, name, u, z, w, h, col, t=0.022, rail=0.06, d0=0.0, raised=True):
        """a cabinet front: frame, a cove, the field (raised in the middle like the plate's)"""
        r = min(rail, w * 0.24, h * 0.24)
        prof = [(0.0, d0), (0.0, d0 + t - 0.004), (0.004, d0 + t), (r, d0 + t), (r + 0.007, d0 + t - 0.013)]
        if raised and min(w, h) > 0.24:
            prof += [(r + 0.022, d0 + t - 0.013), (r + 0.045, d0 + t - 0.002)]
        return self.ring(name, u, z, w, h, prof, col, cap=True)

    def frame(self, name, u, z, w, h, col, bar=0.035, depth=0.03, lip=0.018):
        """a picture's frame round an opening w x h, its back on the wall"""
        return self.ring(name, u, z, w + 2 * bar, h + 2 * bar, [(0.0, 0.0), (0.0, depth * 0.75), (bar * 0.22, depth), (bar * 0.55, depth),
                                                               (bar * 0.80, depth * 0.72), (bar, lip), (bar, 0.0)], col)


def knob(F, name, u, d, z, col=IRON, r=0.017):
    F.cyl(name + "_Neck", u, d + 0.010, z, 0.007, 0.022, col, segments=6)
    n = 12
    loft(name, [[F.p(u + rr * math.cos(2 * math.pi * k / n), d + dd, z + rr * math.sin(2 * math.pi * k / n)) for k in range(n)] for rr, dd in ((r * 0.55, 0.014), (r, 0.021), (r, 0.027), (r * 0.62, 0.035), (r * 0.15, 0.037))], col)


def soft(name, c, size, col, yaw=0.0, round=0.35, puff=0.0, rings=8, segments=16):
    return make_soft_box(name, c, size, col, yaw=yaw, round=round, puff=puff, rings=rings, segments=segments)


# ── mouldings along a wall ────────────────────────────────────────
def run(F, name, u0, u1, prof, col):
    """a moulding from u0 to u1: `prof` is its section [(d, z), ...] going round"""
    if u1 - u0 < 0.02:
        return
    V = [F.p(u, d, z) for u in (u0, u1) for d, z in prof]
    n = len(prof)
    Fc = [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)] + [list(reversed(range(n))), list(range(n, 2 * n))]
    mesh(name, V, Fc, col)


def skirting(F, name, u0, u1, col=WHITE, h=0.15):
    run(F, name, u0, u1, [(0.0, 0.0), (0.034, 0.0), (0.034, 0.025), (0.022, 0.035), (0.022, h - 0.035), (0.012, h - 0.012), (0.012, h), (0.0, h)], col)


def crown(F, name, u0, u1, top, col=WHITE):
    run(F, name, u0, u1, [(0.0, top - 0.12), (0.016, top - 0.12), (0.022, top - 0.095), (0.085, top - 0.035), (0.095, top - 0.02), (0.095, top), (0.0, top)], col)


def wainscot(F, name, u0, u1, col=WHITE, h=0.98, step=0.42, skip=()):
    """Boards and battens to a cap rail, over the skirting. `skip` = [(u0, u1), ...] where something stands on the wall."""
    n = max(1, int(round((u1 - u0) / step)))
    F.box(name + "_Rail_Low", (u0 + u1) / 2.0, 0.0, 0.195, u1 - u0, 0.020, 0.09, col, chamfer=0.0)
    F.box(name + "_Rail_Top", (u0 + u1) / 2.0, 0.0, h - 0.06, u1 - u0, 0.020, 0.10, col, chamfer=0.0)
    for k in range(n + 1):
        u = u0 + 0.045 + (u1 - u0 - 0.09) * k / n
        if any(a < u < b for a, b in skip):
            continue
        F.box("%s_Batten_%d" % (name, k), u, 0.0, (0.24 + h - 0.11) / 2.0, 0.075, 0.020, h - 0.11 - 0.24, col, chamfer=0.005)
    run(F, name + "_Cap", u0, u1, [(0.0, h - 0.012), (0.026, h - 0.012), (0.045, h + 0.004), (0.045, h + 0.022), (0.0, h + 0.026)], col)


def boards(F, name, u0, u1, z0, z1, col, holes=(), step=0.185, d=0.013, joint=0.86):
    """painted boards laid level up a wall, a groove between: `holes` = [(ua, ub, za, zb)] where a window or a door is"""
    F.box(name + "_Behind", (u0 + u1) / 2.0, 0.0, (z0 + z1) / 2.0, u1 - u0, 0.0025, z1 - z0, shade(col, joint), chamfer=0.0) if not holes else None
    n = max(1, int(round((z1 - z0) / step)))
    h = (z1 - z0) / n
    for k in range(n):
        a, b = z0 + h * k, z0 + h * (k + 1)
        spans = [(u0, u1)]
        for ua, ub, za, zb in holes:
            if za < b - 0.02 and zb > a + 0.02:
                spans = [q for x, y in spans for q in ((x, min(y, ua)), (max(x, ub), y)) if q[1] - q[0] > 0.02]
        for i, (x, y) in enumerate(spans):
            run(F, "%s_%d_%d" % (name, k, i), x, y, [(0.0, a), (d - 0.004, a + 0.003), (d, a + 0.008), (d, b - 0.012), (d - 0.004, b - 0.007), (0.0, b - 0.005)], col)
            if holes:
                F.box("%s_%d_%d_Joint" % (name, k, i), (x + y) / 2.0, 0.0, b - 0.0025, y - x, 0.003, 0.012, shade(col, joint), chamfer=0.0)


def ceiling_boards(name, x0, x1, y0, y1, top, col, along='Y', step=0.155, joint=0.80):
    """a boarded ceiling's one field, hung under `top`"""
    make_box(name + "_Behind", ((x0 + x1) / 2.0, (y0 + y1) / 2.0, top - 0.002), (x1 - x0, y1 - y0, 0.004), shade(col, joint), chamfer=0.0)
    a0, a1 = (x0, x1) if along == 'Y' else (y0, y1)
    n = max(1, int(round((a1 - a0) / step)))
    w = (a1 - a0) / n
    for k in range(n):
        a, b = a0 + w * k + 0.004, a0 + w * (k + 1) - 0.004
        sec = [(a - 0.002, top - 0.002), (a + 0.004, top - 0.013), (b - 0.004, top - 0.013), (b + 0.002, top - 0.002)]
        V = [(p, q, z) if along == 'Y' else (q, p, z) for q in ((y0, y1) if along == 'Y' else (x0, x1)) for p, z in sec]
        mesh("%s_%d" % (name, k), V, [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)] + [[3, 2, 1, 0], [4, 5, 6, 7]], col)


def casing(F, name, u, w, top, col=WHITE, bar=0.09, sides=True):
    """a doorway's trim on this face: legs on plinth blocks, a head with a cap"""
    for s in (-1, 1):
        uu = u + s * (w / 2.0 + bar / 2.0 - 0.012)
        run_u = [(uu - bar / 2.0, 0.0), (uu - bar / 2.0, 0.018), (uu - bar * 0.28, 0.028), (uu + bar * 0.28, 0.028), (uu + bar / 2.0, 0.018), (uu + bar / 2.0, 0.0)]
        V = [F.p(a, d, z) for z in (0.0, top + 0.01) for a, d in run_u]
        n = len(run_u)
        mesh("%s_Leg_%s" % (name, "A" if s < 0 else "B"), V, [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)] + [list(reversed(range(n))), list(range(n, 2 * n))], col)
        F.box("%s_Plinth_%s" % (name, "A" if s < 0 else "B"), uu, 0.0, 0.09, bar + 0.014, 0.036, 0.18, col)
    F.box(name + "_Head", u, 0.0, top + 0.065, w + 2 * bar + 0.02, 0.026, 0.11, col, chamfer=0.005)
    run(F, name + "_Head_Cap", u - w / 2.0 - bar - 0.045, u + w / 2.0 + bar + 0.045, [(0.0, top + 0.12), (0.034, top + 0.12), (0.056, top + 0.14), (0.056, top + 0.158), (0.0, top + 0.158)], col)


# ── windows and doors ─────────────────────────────────────────────
def sash_window(F, name, u, z, w, h, *, wall=0.20, units=1, lights=(1, 1), col=WHITE, blind=0.0, stool=0.10, meet=0.5, glass=(0.80, 0.88, 0.92, 0.10), trim=True, apron=True):
    """A double-hung window in a cut wall: the box that lines the reveal, two sashes a unit (the lower
    one nearer the room), the meeting rail with its latch, stool, apron and casing, panes of real glass.
    `lights` = panes across and down in each upper sash; `blind` = how much of the height a drawn-up blind takes."""
    x0, x1, z0, z1 = u - w / 2.0, u + w / 2.0, z - h / 2.0, z + h / 2.0
    b = 0.045
    for nm, a, c, sa, sc in (("Jamb_A", x0 + 0.015, z, 0.03, h), ("Jamb_B", x1 - 0.015, z, 0.03, h), ("Head", u, z1 - 0.015, w, 0.03), ("Sill", u, z0 + 0.015, w, 0.03)):
        F.box("%s_%s" % (name, nm), a, -wall - 0.02, c, sa, wall + 0.02, sc, col, chamfer=0.0)
    uw = (w - 0.06 - (units - 1) * 0.09) / units
    for k in range(units):
        cu = x0 + 0.03 + uw / 2.0 + k * (uw + 0.09)
        if k:
            F.box("%s_Mullion_%d" % (name, k), cu - uw / 2.0 - 0.045, -wall - 0.01, z, 0.09, wall + 0.012, h - 0.06, col, chamfer=0.008)
        zm = z0 + 0.03 + (h - 0.06) * meet
        for part, lo, hi, d in (("Upper", zm - 0.02, z1 - 0.03, -0.125), ("Lower", z0 + 0.03, zm + 0.02, -0.085)):
            F.ring("%s_%d_%s" % (name, k, part), cu, (lo + hi) / 2.0, uw, hi - lo, [(0.0, d), (0.0, d + 0.034), (b - 0.008, d + 0.034), (b, d + 0.020), (b, d)], col)
            F.box("%s_%d_%s_Pane" % (name, k, part), cu, d + 0.008, (lo + hi) / 2.0, uw - 2 * b + 0.01, 0.004, hi - lo - 2 * b + 0.01, glass, chamfer=0.0)
            na, nb = lights
            if part == "Upper" or nb > 1:
                for i in range(1, na):
                    F.box("%s_%d_%s_Bar_%d" % (name, k, part, i), cu - uw / 2.0 + uw * i / na, d + 0.002, (lo + hi) / 2.0, 0.026, 0.026, hi - lo - 2 * b, col, chamfer=0.0)
                for i in range(1, nb):
                    F.box("%s_%d_%s_Cross_%d" % (name, k, part, i), cu, d + 0.004, lo + (hi - lo) * i / nb, uw - 2 * b, 0.022, 0.026, col, chamfer=0.0)
        F.box("%s_%d_Latch" % (name, k), cu, -0.055, zm + 0.032, 0.06, 0.03, 0.022, BRASS)
        for s in (-1, 1):
            F.box("%s_%d_Lift_%d" % (name, k, s), cu + s * uw * 0.22, -0.052, z0 + 0.055, 0.07, 0.022, 0.022, BRASS)
        if blind > 0:                               # a wood blind drawn up: head rail, the stack of slats, the bottom rail, its cord
            zt = z1 - 0.03
            n = max(4, int(h * blind / 0.028))
            F.box("%s_%d_Blind_Head" % (name, k), cu, -0.050, zt - 0.025, uw - 0.02, 0.055, 0.05, col)
            for i in range(n):
                F.box("%s_%d_Blind_Slat_%d" % (name, k, i), cu, -0.048 + 0.003 * (i % 2), zt - 0.062 - i * 0.026, uw - 0.04, 0.050, 0.014, shade(col, 0.95), chamfer=0.0)
            F.box("%s_%d_Blind_Rail" % (name, k), cu, -0.050, zt - 0.070 - n * 0.026, uw - 0.04, 0.054, 0.026, col)
            F.tube("%s_%d_Blind_Cord" % (name, k), [(cu + uw * 0.40, -0.015, zt - 0.05), (cu + uw * 0.40, -0.012, zt - 0.32), (cu + uw * 0.405, -0.012, zt - 0.46)], 0.006, col, segments=5)
            make_lathe("%s_%d_Blind_Tassel" % (name, k), F.p(cu + uw * 0.405, -0.012, zt - 0.50), [(0.0, -0.03), (0.014, -0.025), (0.008, 0.03), (0.0, 0.035)], OAK_DK, segments=6)
    if trim:
        c = 0.10
        for s in (-1, 1):
            F.box("%s_Casing_%s" % (name, "A" if s < 0 else "B"), u + s * (w / 2.0 + c / 2.0 - 0.01), 0.0, z + 0.02, c, 0.026, h + 0.06, col, chamfer=0.007)
        F.box(name + "_Casing_Head", u, 0.0, z1 + 0.055, w + 2 * c + 0.02, 0.030, 0.11, col, chamfer=0.007)
        run(F, name + "_Casing_Cap", u - w / 2.0 - c - 0.03, u + w / 2.0 + c + 0.03, [(0.0, z1 + 0.11), (0.036, z1 + 0.11), (0.058, z1 + 0.128), (0.058, z1 + 0.146), (0.0, z1 + 0.146)], col)
        F.box(name + "_Stool", u, -0.05, z0 - 0.016, w + 2 * c + 0.06, 0.05 + stool, 0.034, col, chamfer=0.010)
        if apron:
            F.box(name + "_Apron", u, 0.0, z0 - 0.080, w + 2 * c - 0.02, 0.024, 0.09, col, chamfer=0.007)


def door_leaf(name, hinge, w, h, yaw, col, *, z0=0.008, t=0.042, panels=((0.07, 0.40), (0.47, 0.93)), glass=None, cols=2, knob_col=BRASS, hand=1, muntins=(3, 3)):
    """A door that may stand open. `hinge` = (x, y) of its hinge edge, `yaw` the way the leaf runs from the hinge.
    `panels` = (from, to) shares of its height; `glass` = one such share that is glazed. Knobs both sides."""
    cy, sy = math.cos(yaw), math.sin(yaw)

    def P(a, d, z):                                 # along the leaf, through it, up
        return (hinge[0] + a * cy - d * sy, hinge[1] + a * sy + d * cy, z0 + z)

    def ring(nm, a0, a1, zlo, zhi, prof, c, cap=True):
        V = []
        for ins, d in prof:
            V += [P(a0 + ins, d, zlo + ins), P(a1 - ins, d, zlo + ins), P(a1 - ins, d, zhi - ins), P(a0 + ins, d, zhi - ins)]
        m = len(prof)
        F = []
        for k in range(m - 1 if cap else m):
            p, q = 4 * k, 4 * ((k + 1) % m)
            for s in range(4):
                u = (s + 1) % 4
                F.append([p + s, p + u, q + u, q + s])
        if cap:
            F += [[3, 2, 1, 0], [4 * m - 4, 4 * m - 3, 4 * m - 2, 4 * m - 1]]
        mesh(nm, V, F, c)

    def bar(nm, a0, a1, zlo, zhi, d0, d1, c):
        ring(nm, a0, a1, zlo, zhi, [(0.0, d0), (0.0, d0 + (d1 - d0) * 0.0 + 0.0001), (0.0, d1)], c)

    st = 0.115 if w > 0.7 else 0.09
    cuts = sorted([tuple(q) + (False,) for q in panels] + ([tuple(glass) + (True,)] if glass else []))
    bar(name + "_Stile_A", 0.0, st, 0.0, h, -t / 2, t / 2, col)
    bar(name + "_Stile_B", w - st, w, 0.0, h, -t / 2, t / 2, col)
    prev = 0.0
    for i, (a, b, g) in enumerate(cuts + [(1.0, 1.0, None)]):
        bar("%s_Rail_%d" % (name, i), st, w - st, prev * h, a * h, -t / 2, t / 2, col)
        prev = b
        if g is None:
            break
        if g:
            bar(name + "_Glass", st - 0.004, w - st + 0.004, a * h - 0.004, b * h + 0.004, -0.003, 0.003, (0.78, 0.86, 0.90, 0.14))
            na, nb = muntins
            for k in range(1, na):
                x = st + (w - 2 * st) * k / na
                bar("%s_Muntin_%d" % (name, k), x - 0.013, x + 0.013, a * h, b * h, -0.016, 0.016, col)
            for k in range(1, nb):
                z = (a + (b - a) * k / nb) * h
                bar("%s_Muntin_X_%d" % (name, k), st, w - st, z - 0.013, z + 0.013, -0.015, 0.015, col)
            continue
        n = cols
        gap = 0.10 if n > 1 else 0.0
        pw = (w - 2 * st - gap * (n - 1)) / n
        for k in range(n):
            a0 = st + k * (pw + gap)
            if k:
                bar("%s_Mid_%d_%d" % (name, i, k), a0 - gap, a0, a * h, b * h, -t / 2, t / 2, col)
            # the panel, sunk 14 mm from both faces with a raised field
            ring("%s_Panel_%d_%d" % (name, i, k), a0, a0 + pw, a * h, b * h, [(0.060, -t / 2 + 0.002), (0.022, -t / 2 + 0.014), (0.0, -t / 2 + 0.014), (0.0, t / 2 - 0.014), (0.022, t / 2 - 0.014), (0.060, t / 2 - 0.002)], shade(col, 0.98))
    for s in (-1, 1):
        c = P(w - st * 0.52, s * (t / 2 + 0.012), 0.98)
        make_tube("%s_Knob_Neck_%d" % (name, s), [P(w - st * 0.52, s * t / 2, 0.98), P(w - st * 0.52, s * (t / 2 + 0.045), 0.98)], 0.012, knob_col, segments=8)
        soft("%s_Knob_%d" % (name, s), P(w - st * 0.52, s * (t / 2 + 0.058), 0.98), (0.060, 0.060, 0.060), knob_col, round=0.9, rings=6, segments=10)
        make_tube("%s_Rose_%d" % (name, s), [P(w - st * 0.52, s * t / 2, 0.98), P(w - st * 0.52, s * (t / 2 + 0.010), 0.98)], 0.034, knob_col, segments=12)
    return P


# ── cloth ─────────────────────────────────────────────────────────
def hung(F, name, u, top, length, width, col, *, out=0.03, depth=0.16, folds=5, sleeves=0.0, collar=None, open_front=False, seed=0, hanger=False, hem=1.0):
    """A robe, a coat, a shirt on a hook of the wall F: pinched at the hook, shoulders falling from it, the body
    in folds that open towards the hem, sleeves hanging, a collar. `top` is the hook's height."""
    rnd = random.Random(seed * 7919 + 17)
    ph = rnd.uniform(0, 6.28)
    N, K = 40, 12
    hw0 = width / 2.0
    drop0 = 0.0 if hanger else 0.02

    def sec(t):
        z = top - drop0 - length * t
        if hanger:
            hw = hw0 * min(1.0, 0.22 + t * 9.0) if t < 0.10 else hw0 * (1.0 - 0.05 * math.sin(min(1.0, (t - 0.1) / 0.5) * math.pi)) * (1.0 + (hem - 1.0) * t)
        else:
            hw = hw0 * (0.10 + 0.90 * min(1.0, t / 0.20) ** 0.55) * (1.0 + (hem - 1.0) * t)
        dp = depth * (0.35 + 0.65 * min(1.0, t / 0.12)) * (1.0 - 0.28 * t)
        return z, hw, dp

    rings = []
    for k in range(K + 1):
        t = (k / K) ** 1.25
        z, hw, dp = sec(t)
        amp = 0.004 + 0.030 * min(1.0, t * 1.3)
        ring = []
        for i in range(N):
            th = 2 * math.pi * i / N
            c, s = math.cos(th), math.sin(th)
            uu = math.copysign(abs(c) ** 0.75, c) * hw
            dd = out + dp / 2.0 + math.copysign(abs(s) ** 0.75, s) * dp / 2.0
            if s > 0:                               # folds run down the side that shows
                w = math.sin(folds * math.pi * (uu / hw0 * 0.5 + 0.5) + ph + 0.6 * t)
                dd += amp * w * s
                if open_front:                      # the front edges lap: a deep groove just off the middle
                    dd -= 0.030 * math.exp(-((uu - 0.05 * width) / 0.022) ** 2) * min(1.0, t * 6)
            zz = z + 0.012 * math.sin(folds * th * 0.5 + ph) * t - (0.03 * abs(uu / hw0) if not hanger else 0.0) * (1 - t)
            ring.append(F.p(u + uu, max(0.006, dd), zz))
        rings.append(ring)
    loft(name + "_Body", rings, col)
    dk = shade(col, 0.86)
    if sleeves:
        for s in (-1, 1):
            pts = [(u + s * hw0 * 0.80, out + depth * 0.45, top - drop0 - 0.10 - (0.02 if hanger else 0.06)), (u + s * (hw0 + 0.035), out + depth * 0.52, top - 0.24), (u + s * (hw0 + 0.050), out + depth * 0.62, top - 0.24 - sleeves * 0.45),
                   (u + s * (hw0 + 0.030), out + depth * 0.62, top - 0.24 - sleeves)]
            R = []
            for j, (a, d, z) in enumerate(pts):
                r = (0.060, 0.075, 0.066, 0.072)[j]
                R.append([F.p(a + r * math.cos(q * math.pi / 5) * 0.85, max(0.004, d + r * math.sin(q * math.pi / 5)), z) for q in range(10)])
            loft("%s_Sleeve_%s" % (name, "L" if s < 0 else "R"), R, dk)
            loft("%s_Cuff_%s" % (name, "L" if s < 0 else "R"), [[F.p(pts[-1][0] + 0.078 * math.cos(q * math.pi / 5) * 0.9, max(0.004, pts[-1][1] + 0.078 * math.sin(q * math.pi / 5)), z) for q in range(10)] for z in (pts[-1][2] + 0.05, pts[-1][2] - 0.012)], shade(col, 0.94))
    fd = out + depth * 0.98
    if collar == "shawl":                           # a robe's collar: a roll from the neck down both sides of the front
        for s in (-1, 1):
            F.tube("%s_Collar_%s" % (name, "L" if s < 0 else "R"), [(u + s * 0.030, out + depth * 0.55, top - 0.03), (u + s * 0.085, fd - 0.01, top - 0.12), (u + s * 0.060 + 0.01, fd + 0.012, top - 0.34), (u + 0.035, fd + 0.012, top - 0.62)], 0.026, dk, segments=7)
    elif collar == "shirt":
        for s in (-1, 1):
            sheet("%s_Collar_%s" % (name, "L" if s < 0 else "R"), [[F.p(u + s * 0.015, fd - 0.02, top - 0.03), F.p(u + s * 0.02, fd + 0.012, top - 0.10)], [F.p(u + s * 0.095, fd - 0.04, top - 0.025), F.p(u + s * 0.085, fd + 0.014, top - 0.115)]], 0.012, dk)
        for k in range(5):
            F.cyl("%s_Button_%d" % (name, k), u + 0.012, fd + 0.004, top - 0.16 - k * 0.10, 0.008, 0.012, shade(col, 1.5), segments=8)
    elif collar == "hood":
        F.tube(name + "_Hood", [(u - 0.12, fd - 0.05, top - 0.07), (u - 0.09, fd + 0.02, top - 0.20), (u, fd + 0.045, top - 0.27), (u + 0.09, fd + 0.02, top - 0.20), (u + 0.12, fd - 0.05, top - 0.07)], 0.045, dk, segments=8)
    return fd


def drape(name, path, width, col, *, axis='X', at=0.0, thick=0.012, wave=0.006, waves=3, n=14, fringe=0.0, seed=0, stripes=None):
    """Cloth laid over something: `path` is its section [(across, z), ...] from hem to hem, `width` its other way,
    centred on `at` along `axis`. A little wave in it; `stripes` = [(from, to, colour)] along the path's length."""
    rnd = random.Random(seed + 3)
    ph = rnd.uniform(0, 6.28)
    m = len(path)
    rows = []
    for i in range(n + 1):
        s = -width / 2.0 + width * i / n
        r = []
        for j, (a, z) in enumerate(path):
            edge = min(j, m - 1 - j) / (m * 0.5)
            w = wave * (1.0 - edge) * math.sin(waves * 2 * math.pi * i / n + ph)
            hang = 0.008 * (1.0 - edge) * math.sin(2 * math.pi * i / n + ph * 2)
            r.append((at + s, a + w, z + hang) if axis == 'X' else (a + w, at + s, z + hang))
        rows.append(r)
    if stripes:
        for k, (j0, j1, c) in enumerate(stripes):
            sheet("%s_%d" % (name, k), [r[j0:j1 + 1] for r in rows], thick, c)
    else:
        sheet(name, rows, thick, col)
    if fringe:
        for e, j in ((0, 0), (1, m - 1)):
            k2 = 1 if j == 0 else m - 2
            for i in range(0, n * 2 + 1):
                q = i / 2.0
                a = rows[int(q)][j]
                b = rows[min(n, int(q) + 1)][j]
                f = q - int(q)
                p = tuple(a[c] + (b[c] - a[c]) * f for c in range(3))
                d = [rows[int(q)][j][c] - rows[int(q)][k2][c] for c in range(3)]
                l = math.sqrt(sum(v * v for v in d)) or 1.0
                make_tube("%s_Fringe_%d_%d" % (name, e, i), [p, tuple(p[c] + d[c] / l * fringe for c in range(3))], 0.0045, shade(col, 1.12), segments=4)


def curtain(F, name, u, w, top, bot, d, col, *, waves=6, amp=0.035, thick=0.012, tie=None):
    """a panel in folds from the rod down; `tie` = (height, u) gathers it towards u at that height"""
    n = waves * 8
    zs = [top, top - 0.03, top - 0.10] + [top + (bot - top) * k / 7.0 for k in range(2, 8)]
    rows = []
    for i in range(n + 1):
        f = i / n
        r = []
        for z in zs:
            uu = u - w / 2.0 + w * f
            a = amp * (0.75 + 0.25 * math.sin(3.1 * f + z))
            if tie:
                g = math.exp(-((z - tie[0]) / 0.30) ** 2) * 0.62 + (0.30 if z < tie[0] else 0.0)
                uu += (tie[1] - uu) * min(0.8, g)
            r.append(F.p(uu, d + a * math.sin(2 * math.pi * waves * f + 0.4 * math.sin(z * 3 + u)), z))
        rows.append(r)
    sheet(name, rows, thick, col)


# ── plants ────────────────────────────────────────────────────────
def leaf(name, a, b, w, col, droop=0.0, t=0.004):
    """a leaf from a to b: broad at a third, a point at the end, folded a little along its rib; closed"""
    d = [b[i] - a[i] for i in range(3)]
    l = math.sqrt(sum(v * v for v in d)) or 1e-6
    d = [v / l for v in d]
    s = (d[1], -d[0], 0.0)
    q = math.sqrt(s[0] ** 2 + s[1] ** 2)
    s = (s[0] / q, s[1] / q, 0.0) if q > 1e-3 else (1.0, 0.0, 0.0)
    n = (s[1] * d[2] - s[2] * d[1], s[2] * d[0] - s[0] * d[2], s[0] * d[1] - s[1] * d[0])
    if n[2] < 0:
        n = tuple(-v for v in n)
    V = [tuple(a)]
    for f, ww in ((0.30, 0.90), (0.62, 0.86)):
        m = [a[i] + (b[i] - a[i]) * f + (droop * math.sin(math.pi * f) if i == 2 else 0.0) for i in range(3)]
        V += [tuple(m[i] + s[i] * w * ww / 2 + n[i] * w * 0.10 for i in range(3)), tuple(m[i] - s[i] * w * ww / 2 + n[i] * w * 0.10 for i in range(3)), tuple(m[i] + n[i] * t for i in range(3)), tuple(m[i] - n[i] * t for i in range(3))]
    V.append(tuple(b))
    # 0 stalk; 1 2 left and right, 3 4 rib over and under; 5 6 7 8 the same farther out; 9 the point
    F = [[0, 3, 1], [0, 2, 3], [1, 3, 7, 5], [3, 2, 6, 7], [5, 7, 9], [7, 6, 9], [0, 1, 4], [0, 4, 2], [1, 5, 8, 4], [4, 8, 6, 2], [5, 9, 8], [8, 9, 6]]
    mesh(name, V, F, col)


def ficus(name, x, y, z, h, r, n=30, leaf_l=0.24, leaf_w=0.115, col=LEAF, seed=0):
    """a tall house plant: three stems out of the pot, broad leaves up them on short stalks, the lower ones hanging"""
    rnd = random.Random(seed * 53 + 9)
    stems = []
    for k in range(3):
        a = k * 2.1 + rnd.uniform(-0.3, 0.3)
        top = h * (1.0, 0.80, 0.62)[k]
        pts = [(x + 0.03 * math.cos(a), y + 0.03 * math.sin(a), z), (x + 0.22 * r * math.cos(a), y + 0.22 * r * math.sin(a), z + top * 0.5), (x + 0.42 * r * math.cos(a + 0.3), y + 0.42 * r * math.sin(a + 0.3), z + top)]
        make_tube(f"{name}_Stem_{k}", pts, 0.011, (0.46, 0.38, 0.28, 1.0), segments=6)
        stems.append((pts, top))
    for i in range(n):
        pts, top = stems[(0, 1, 0, 2, 1)[i % 5]]
        t = 0.22 + 0.78 * ((i * 0.618) % 1.0)
        f = t * 2.0
        p = [pts[0][c] + (pts[1][c] - pts[0][c]) * f if f < 1 else pts[1][c] + (pts[2][c] - pts[1][c]) * (f - 1.0) for c in range(3)]
        a = i * 2.39996 + rnd.uniform(-0.25, 0.25)
        L = leaf_l * rnd.uniform(0.80, 1.12)
        up = 0.42 * t - 0.16 + rnd.uniform(-0.10, 0.10)
        q = (p[0] + 0.045 * math.cos(a), p[1] + 0.045 * math.sin(a), p[2] + 0.035)
        make_tube(f"{name}_Stalk_{i}", [tuple(p), q], 0.0055, shade(col, 0.8), segments=4)
        e = (q[0] + L * math.cos(a) * math.cos(up), q[1] + L * math.sin(a) * math.cos(up), q[2] + L * math.sin(up) - 0.04)
        leaf(f"{name}_Leaf_{i}", q, e, leaf_w * rnd.uniform(0.85, 1.12), shade(col, rnd.uniform(0.85, 1.18)), droop=0.035)
    leaf(name + "_Leaf_Top", stems[0][0][2], (stems[0][0][2][0] + 0.03, stems[0][0][2][1], stems[0][0][2][2] + 0.16), leaf_w * 0.6, shade(col, 1.2))


def plant(name, x, y, z, *, h=0.30, r=0.18, n=26, leaf_l=0.12, leaf_w=0.055, col=LEAF, seed=0, trail=0.0):
    """a pot plant's leaves: stems up and out of the pot's mouth, a leaf at each end; `trail` lets some hang"""
    rnd = random.Random(seed * 131 + 5)
    for k in range(n):
        a = k * 2.39996 + rnd.uniform(-0.3, 0.3)
        f = (k + 0.5) / n
        rr = r * (0.15 + 0.85 * math.sqrt(f)) * rnd.uniform(0.8, 1.1)
        zz = z + h * (1.0 - 0.62 * f) * rnd.uniform(0.82, 1.05)
        if trail and k % 3 == 0:
            zz = z - trail * rnd.uniform(0.2, 1.0)
            rr = r * rnd.uniform(0.85, 1.05)
        p = (x + rr * math.cos(a), y + rr * math.sin(a), zz)
        base = (x + rr * 0.15 * math.cos(a), y + rr * 0.15 * math.sin(a), z)
        mid = (x + rr * 0.55 * math.cos(a), y + rr * 0.55 * math.sin(a), max(zz, z) + 0.02 + 0.10 * h)
        if k % 2 == 0:
            make_tube("%s_Stem_%d" % (name, k), [base, mid, p], 0.005, shade(col, 0.8), segments=4)
        q = leaf_l * rnd.uniform(0.75, 1.2)
        tip = (p[0] + q * math.cos(a) * 0.8, p[1] + q * math.sin(a) * 0.8, p[2] + q * rnd.uniform(-0.55, 0.35))
        leaf("%s_Leaf_%d" % (name, k), p, tip, leaf_w * rnd.uniform(0.8, 1.2), shade(col, rnd.uniform(0.85, 1.2)))


def pot(name, x, y, z, r, h, col=CLAY, rim=True):
    make_lathe(name, (x, y, z), [(0.0, 0.0), (r * 0.68, 0.0), (r * 0.94, h * 0.78)] + ([(r * 1.06, h * 0.78), (r * 1.06, h)] if rim else [(r, h)]) + [(r * 0.88, h), (r * 0.86, h * 0.86), (0.0, h * 0.86)], col, segments=16)


# ── small things ──────────────────────────────────────────────────
def mug(name, x, y, z, col, r=0.041, h=0.096, yaw=0.0, coffee=None):
    make_lathe(name, (x, y, z), [(0.0, 0.0), (r * 0.90, 0.0), (r, 0.010), (r, h - 0.003), (r - 0.003, h), (r - 0.006, h), (r - 0.007, 0.012), (0.0, 0.012)], col, segments=16)
    c, s = math.cos(yaw), math.sin(yaw)
    pts = [(r - 0.004, h * 0.80), (r + 0.024, h * 0.80), (r + 0.036, h * 0.62), (r + 0.036, h * 0.40), (r + 0.022, h * 0.22), (r - 0.004, h * 0.20)]
    make_tube(name + "_Handle", [(x + a * c, y + a * s, z + b) for a, b in pts], 0.0065, col, segments=7)
    if coffee is not None:
        make_cyl(name + "_Coffee", (x, y, z + h * coffee), r - 0.0066, 0.004, (0.22, 0.13, 0.08, 1.0), segments=16)


def bowl(name, x, y, z, r, h, col, t=0.006, seg=22, foot=0.45):
    make_lathe(name, (x, y, z), [(0.0, 0.0), (r * foot, 0.0), (r * foot, h * 0.08), (r * 0.80, h * 0.45), (r, h), (r - t, h), (r * 0.80 - t, h * 0.48), (r * foot * 0.8, h * 0.16), (0.0, h * 0.14)], col, segments=seg)


def plate(name, x, y, z, r, col, seg=22):
    make_lathe(name, (x, y, z), [(0.0, 0.0), (r * 0.62, 0.0), (r, r * 0.13), (r, r * 0.13 + 0.004), (r * 0.64, 0.008), (0.0, 0.008)], col, segments=seg)


def plate_up(F, name, u, d, z, r, col, seg=18, lean=0.10):
    """a plate standing on its rim at height z, leaning on the wall F"""
    rings = []
    for rr, t in ((r * 0.0 + 0.004, 0.0), (r * 0.62, 0.0), (r, r * 0.12), (r, r * 0.12 + 0.006), (r * 0.64, 0.012), (0.004, 0.012)):
        ring = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            zz = r + rr * math.sin(a)
            ring.append(F.p(u + rr * math.cos(a), d + t + (2 * r - zz) * lean, z + zz))
        rings.append(ring)
    loft(name, rings, col)


def fruit(name, x, y, z, kind, seed=0, yaw=0.0):
    if kind == "banana":
        for k in range(4):
            a = yaw + (k - 1.5) * 0.24
            pts = [(-0.085, 0.030), (-0.055, 0.008), (0.0, 0.0), (0.055, 0.010), (0.092, 0.036)]
            off = (k - 1.5) * 0.030
            R = []
            for j, (u, h) in enumerate(pts):
                rr = (0.007, 0.016, 0.019, 0.016, 0.007)[j]
                cx, cy = x + u * math.cos(a) - off * math.sin(a), y + u * math.sin(a) + off * math.cos(a)
                R.append([(cx - rr * math.cos(q * math.pi / 3) * math.sin(a), cy + rr * math.cos(q * math.pi / 3) * math.cos(a), z + 0.02 + h + rr * math.sin(q * math.pi / 3)) for q in range(6)])
            loft("%s_%d" % (name, k), R, (0.90, 0.76, 0.26, 1.0))
        return
    col, r, sq = {"apple": ((0.72, 0.20, 0.16, 1.0), 0.040, 0.92), "orange": ((0.90, 0.54, 0.16, 1.0), 0.041, 0.98), "lemon": ((0.92, 0.80, 0.26, 1.0), 0.033, 0.90), "pear": ((0.62, 0.66, 0.28, 1.0), 0.037, 1.0)}[kind]
    if kind == "pear":
        prof = [(0.0, 0.0), (0.024, 0.002), (0.038, 0.025), (0.034, 0.052), (0.019, 0.076), (0.013, 0.092), (0.0, 0.096)]
    else:
        prof = [(0.0, 0.006)] + [(r * math.sin(math.pi * k / 8), r * sq * (1 - math.cos(math.pi * k / 8))) for k in range(1, 8)] + [(0.0, 2 * r * sq - 0.006)]
    make_lathe(name, (x, y, z), prof, col, segments=14)
    if kind in ("apple", "pear"):
        make_tube(name + "_Stalk", [(x, y, z + (0.07 if kind == "apple" else 0.092)), (x + 0.006, y, z + (0.088 if kind == "apple" else 0.112))], 0.003, OAK_DK, segments=4)


def basket(name, x, y, z, w, d, h, col=WICKER, yaw=0.0, handles=True):
    """a wicker basket, open: woven courses as bands, a rolled rim, ear handles"""
    N = 24
    c, s = math.cos(yaw), math.sin(yaw)

    def P(th, k, zz):
        ct, st = math.cos(th), math.sin(th)
        a = math.copysign(abs(ct) ** 0.45, ct) * w / 2 * k
        b = math.copysign(abs(st) ** 0.45, st) * d / 2 * k
        return (x + a * c - b * s, y + a * s + b * c, z + zz)
    m = max(4, min(9, int(h / 0.034)))
    out = []
    for i in range(m):
        z0, z1 = h * i / m, h * (i + 1) / m
        k = 0.88 + 0.12 * (i + 0.5) / m
        for zz, kk in ((z0 + 0.001, k - 0.014), (z0 + (z1 - z0) * 0.32, k + 0.002), (z1 - (z1 - z0) * 0.22, k + 0.004)):
            out.append([P(2 * math.pi * q / N, kk + (0.008 if (q + i) % 2 else 0.0), zz) for q in range(N)])
    inn = [[P(2 * math.pi * q / N, kk, zz) for q in range(N)] for zz, kk in ((h, 0.94), (0.02, 0.84))]
    loft(name, out + inn, col)
    make_tube(name + "_Rim", [P(2 * math.pi * q / 24, 0.985, h) for q in range(25)], 0.012, shade(col, 0.85), segments=6)
    if handles:
        for e in (0.0, math.pi):
            make_tube("%s_Handle_%d" % (name, int(e > 0)), [P(e - 0.35, 1.0, h - 0.01), P(e - 0.2, 1.06, h + 0.05), P(e + 0.2, 1.06, h + 0.05), P(e + 0.35, 1.0, h - 0.01)], 0.010, shade(col, 0.85), segments=6)


def book(name, x, y, z, w, d, t, col, yaw=0.0):
    """lying flat: covers, a spine, the block of pages set back"""
    make_chamfer_box(name + "_Pages", (x + 0.004 * math.cos(yaw), y + 0.004 * math.sin(yaw), z + t / 2), (w - 0.012, d - 0.012, t - 0.008), PAPER, chamfer=0.0015, yaw=yaw)
    for zz, nm in ((z + 0.002, "Under"), (z + t - 0.002, "Over")):
        make_chamfer_box("%s_%s" % (name, nm), (x, y, zz), (w, d, 0.004), col, chamfer=0.001, yaw=yaw)
    make_chamfer_box(name + "_Spine", (x - (w / 2 - 0.003) * math.cos(yaw), y - (w / 2 - 0.003) * math.sin(yaw), z + t / 2), (0.007, d, t), col, chamfer=0.002, yaw=yaw)


def books_row(F, name, u0, u1, d, z, *, h=0.24, depth=0.16, seed=0, lean=True):
    """a shelf of books: each its own height, width and colour, one leaning at the end"""
    rnd = random.Random(seed * 977 + 11)
    cols = ((0.50, 0.20, 0.18, 1.0), (0.22, 0.34, 0.46, 1.0), (0.74, 0.62, 0.36, 1.0), (0.28, 0.42, 0.30, 1.0), (0.80, 0.77, 0.70, 1.0), (0.36, 0.26, 0.36, 1.0), (0.62, 0.40, 0.24, 1.0))
    u, k = u0, 0
    while True:
        w = rnd.uniform(0.024, 0.052)
        if u + w > u1 - (0.07 if lean else 0.0):
            break
        hh = h * rnd.uniform(0.74, 1.0)
        dd = depth * rnd.uniform(0.82, 1.0)
        c = cols[rnd.randrange(len(cols))]
        F.box("%s_%d" % (name, k), u + w / 2, d, z + hh / 2, w - 0.003, dd, hh, c, chamfer=0.004)
        F.box("%s_%d_Band" % (name, k), u + w / 2, d + dd - 0.001, z + hh * 0.78, w - 0.008, 0.003, hh * 0.10, shade(c, 1.35), chamfer=0.0)
        u += w
        k += 1
    if lean:
        a = 0.26
        hh = h * 0.86
        w = 0.034
        cx = u + 0.012 + w / 2 + hh / 2 * math.sin(a)
        V = []
        for dd in (d, d + depth * 0.9):
            for uu, zz in ((-w / 2, 0), (w / 2, 0), (w / 2, hh), (-w / 2, hh)):
                V.append(F.p(u + 0.066 + uu * math.cos(a) - zz * math.sin(a), dd, z + uu * math.sin(a) + zz * math.cos(a) + w / 2 * math.sin(a)))
        mesh("%s_Lean" % name, V, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], cols[seed % len(cols)])


def table_lamp(name, x, y, z, *, h=0.46, r=0.14, col=(0.42, 0.52, 0.54, 1.0), shade_col=(0.95, 0.90, 0.76, 1.0)):
    b = h * 0.55
    make_lathe(name + "_Base", (x, y, z), [(0.0, 0.0), (r * 0.50, 0.0), (r * 0.52, 0.018), (r * 0.26, 0.032), (r * 0.52, b * 0.38), (r * 0.46, b * 0.62), (r * 0.16, b * 0.88), (r * 0.12, b), (0.0, b)], col, segments=18)
    make_cyl(name + "_Neck", (x, y, z + b + 0.03), 0.013, 0.08, BRASS, segments=8)
    lampshade(name + "_Shade", x, y, z + h * 0.58, r, r * 0.68, h * 0.42, shade_col)


def lampshade(name, x, y, z, r0, r1, h, col, seg=24):
    make_lathe(name, (x, y, z), [(r0 - 0.006, 0.004), (r0, 0.0), (r0 + 0.002, 0.010), (r1 + 0.002, h - 0.010), (r1, h), (r1 - 0.006, h - 0.004), (r1 - 0.006, h * 0.5 + 0.0), (r0 - 0.006, 0.004)], col, segments=seg)
    make_cyl(name + "_Bulb", (x, y, z + h * 0.40), 0.030, h * 0.42, (1.0, 0.95, 0.82, 1.0), segments=10)
    make_box(name + "_Spider", (x, y, z + h * 0.72), (2 * (r0 + (r1 - r0) * 0.72) - 0.01, 0.012, 0.010), BRASS, chamfer=0.0)


def standing_photo(name, x, y, z, w, h, yaw, col, art=0, lean=0.16):
    """a photograph in a standing frame, its strut behind: a mat, and people or a place as shapes"""
    c, s = math.cos(yaw), math.sin(yaw)

    def P(u, d, zz):                                # u to the side, d towards the viewer, up; leaning back
        dd = d - zz * lean
        return (x + u * c + dd * s, y + u * s - dd * c, z + zz)
    b = min(w, h) * 0.13

    def ring(nm, w2, h2, prof, cc, cap, zc=None):
        V = []
        zc = h / 2 if zc is None else zc
        for ins, d in prof:
            for uu, zz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                V.append(P(uu * (w2 / 2 - ins), d, zc + zz * (h2 / 2 - ins)))
        m = len(prof)
        F = []
        for k in range(m - 1 if cap else m):
            p, q = 4 * k, 4 * ((k + 1) % m)
            F += [[p + i, p + (i + 1) % 4, q + (i + 1) % 4, q + i] for i in range(4)]
        if cap:
            F += [[3, 2, 1, 0], [4 * m - 4, 4 * m - 3, 4 * m - 2, 4 * m - 1]]
        mesh(nm, V, F, cc)
    ring(name + "_Back", w, h, [(0.004, 0.0), (0.004, 0.008)], shade(col, 0.7), True)
    ring(name + "_Frame", w, h, [(0.0, 0.0), (0.0, 0.018), (b * 0.3, 0.024), (b * 0.8, 0.018), (b, 0.010), (b, 0.006)], col, False)
    ring(name + "_Mat", w - 2 * b + 0.004, h - 2 * b + 0.004, [(0.0, 0.006), (0.0, 0.0105)], PAPER, True)
    ring(name + "_Print", w - 3.4 * b, h - 3.4 * b, [(0.0, 0.009), (0.0, 0.0125)], ((0.52, 0.58, 0.64, 1.0), (0.60, 0.56, 0.46, 1.0), (0.44, 0.52, 0.42, 1.0))[art % 3], True)
    n = 1 + art % 3
    for k in range(n):                              # heads and shoulders
        u = (k - (n - 1) / 2.0) * w * 0.21
        hh = h * (0.24, 0.30, 0.20)[k]
        for nm, ww, h2, zc, cc in (("Who", w * 0.19, hh, 1.7 * b + hh / 2, ((0.34, 0.28, 0.26, 1.0), (0.70, 0.62, 0.52, 1.0), (0.30, 0.36, 0.48, 1.0))[(k + art) % 3]),
                                   ("Head", w * 0.11, w * 0.13, 1.7 * b + hh + w * 0.06, (0.82, 0.66, 0.54, 1.0))):
            V = [P(u + i * (ww / 2 - ins), d, zc + j * (h2 / 2 - ins)) for ins, d in ((0.0, 0.011), (0.0, 0.0155), (ww * 0.2, 0.018)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            mesh("%s_%s_%d" % (name, nm, k), V, [[p + i, p + (i + 1) % 4, p + 4 + (i + 1) % 4, p + 4 + i] for p in (0, 4) for i in range(4)] + [[3, 2, 1, 0], [8, 9, 10, 11]], cc)
    make_tube(name + "_Strut", [P(0, -0.006, h * 0.62), (x - h * 0.42 * s, y + h * 0.42 * c, z + 0.007)], 0.007, shade(col, 0.6), segments=4)


def wall_picture(F, name, u, z, w, h, col=OAK_DK, art=0, bar=0.03, depth=0.032, mat=0.035):
    """a framed picture on the wall: frame, mat, and the picture's big shapes in low relief"""
    F.frame(name + "_Frame", u, z, w, h, col, bar=bar, depth=depth, lip=0.014)
    F.box(name + "_Mat", u, 0.002, z, w + 0.006, 0.010, h + 0.006, PAPER, chamfer=0.0)
    iw, ih = w - 2 * mat, h - 2 * mat
    A = ((0.56, 0.62, 0.68, 1.0), (0.70, 0.60, 0.46, 1.0), (0.50, 0.58, 0.46, 1.0), (0.64, 0.56, 0.60, 1.0))[art % 4]
    F.box(name + "_Print", u, 0.010, z, iw, 0.004, ih, A, chamfer=0.0)
    k = art % 4
    if k == 0:                                      # a shore: land, a far line, a tree
        F.box(name + "_Land", u, 0.013, z - ih * 0.32, iw, 0.004, ih * 0.36, shade(A, 0.62), chamfer=0.0)
        F.box(name + "_Trunk", u + iw * 0.22, 0.015, z - ih * 0.02, iw * 0.035, 0.004, ih * 0.40, shade(A, 0.40), chamfer=0.0)
        F.cyl(name + "_Crown", u + iw * 0.22, 0.017, z + ih * 0.18, min(iw, ih) * 0.17, 0.006, shade(A, 0.48), segments=10)
    elif k == 1:                                    # three people
        for i in range(3):
            uu = u + (i - 1) * iw * 0.25
            hh = ih * (0.42, 0.50, 0.32)[i]
            F.box("%s_Body_%d" % (name, i), uu, 0.013, z - ih * 0.5 + hh / 2, iw * 0.22, 0.005, hh, ((0.34, 0.30, 0.32, 1.0), (0.44, 0.50, 0.60, 1.0), (0.80, 0.76, 0.68, 1.0))[i], chamfer=0.0)
            F.cyl("%s_Head_%d" % (name, i), uu, 0.016, z - ih * 0.5 + hh + ih * 0.085, min(iw, ih) * 0.095, 0.006, (0.80, 0.62, 0.50, 1.0), segments=10)
    elif k == 2:                                    # a house in a field
        F.box(name + "_Field", u, 0.013, z - ih * 0.30, iw, 0.004, ih * 0.40, shade(A, 0.68), chamfer=0.0)
        F.box(name + "_House", u - iw * 0.10, 0.015, z - ih * 0.02, iw * 0.30, 0.005, ih * 0.20, (0.86, 0.82, 0.74, 1.0), chamfer=0.0)
        F.box(name + "_Roof", u - iw * 0.10, 0.017, z + ih * 0.12, iw * 0.36, 0.006, ih * 0.09, (0.40, 0.28, 0.24, 1.0), chamfer=0.0)
    else:                                           # one face, close
        F.box(name + "_Body", u, 0.013, z - ih * 0.33, iw * 0.62, 0.005, ih * 0.34, (0.34, 0.38, 0.48, 1.0), chamfer=0.0)
        F.cyl(name + "_Hair", u, 0.0145, z + ih * 0.08, min(iw, ih) * 0.25, 0.006, (0.24, 0.18, 0.16, 1.0), segments=14)
        F.cyl(name + "_Head", u, 0.017, z + ih * 0.04, min(iw, ih) * 0.19, 0.008, (0.82, 0.66, 0.54, 1.0), segments=14)
