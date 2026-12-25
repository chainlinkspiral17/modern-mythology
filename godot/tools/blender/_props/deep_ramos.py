"""deep_ramos.py — Graciela Ramos's house upstairs, 892 Ashberry Drive: what only this house has (2026-12-24).

His room and hers are "two doors" apart on one upstairs hall (vol 6 ch 9: "his grandmother, two doors away"; ch 10: "He goes
upstairs ... the small upstairs bathroom"; the prologue: "Down the hall"). The house keeps the kitchen set's compass
(_props/ramos_kitchen.py): the drive on the WEST, Ashberry Drive and the front door SOUTH, the yard NORTH and EAST, the
stair rising EAST from the front hall. So, in one house frame (X, y):

    y > 0      her room  X -2.5 .. 1.5 | the bathroom X 1.5 .. 3.5 | his room  X 3.5 .. 7.9
    y 0..-2.25 the hall, X -2.5 .. 8.1; the stairwell in its south half, X 2.0 .. 4.9, going down WEST
    each room's builder has its door wall on y = 0. make_upper_hall(ox) puts the same hall behind both: ox = the room's own
    x of the house's X = 0 (his -5.70, hers +0.50).

Cloth is real cloth (deep_ramos_cloth.py, made once on each machine). Furniture that any house has is the kit's
(deep_in.py), the yards and the street are deep_out.py's.
"""
import math, os, random
from .deep_in import (Solid, frame_to, frame_yaw, make_framed, make_real_door, make_books_stack, make_floor_register, make_smoke_detector, make_table_lamp,
                      make_things, make_basket, WHITE, OAK, OAK_DK, WALNUT, BRASS, IRON, CREAM, PAPER, DARK, CLOTHES, _tint, _unit, _sub, _add, _cross, _smooth)

HERE = os.path.dirname(os.path.abspath(__file__))
_kept = {}


# ── cloth from the solver ────────────────────────────────────────────────────
def points(piece):
    """the solver's points and faces of one piece of cloth. The first build on a machine lets the solver make it (deep_ramos_cloth.py, a quarter to three quarters of a minute a piece)
    and keeps it in cloth_made/ beside this file, which is not in git: a script can make it, so the repo does not carry it"""
    if piece not in _kept:
        import hashlib, subprocess, numpy as np, bpy
        code = os.path.join(HERE, 'deep_ramos_cloth.py'); f, old = [os.path.join(HERE, 'cloth_made', '%s-%s.npz' % (piece, h)) for h in (hashlib.sha1(open(code, 'rb').read()).hexdigest()[:8], '3d0bf45f')]
        if os.path.exists(old) and not os.path.exists(f): f = old             # made before the solver file learned Blender 5: the same cloth, no need to let it fall again
        if not os.path.exists(f):
            print('[cloth] letting %s fall, once' % piece, flush=True); r = subprocess.run([bpy.app.binary_path, '-b', '--factory-startup', '--python-exit-code', '3', '--python', code, '--', '--to', f, piece], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            if not os.path.exists(f): raise RuntimeError('the cloth %s could not be made:\n%s' % (piece, r.stdout[-1500:]))
        d = np.load(f); _kept[piece] = ([tuple(float(c) / 1e4 for c in p) for p in d[piece + '_P']], [tuple(int(i) for i in q if i >= 0) for q in d[piece + '_F']])
    return _kept[piece]


def bare(piece, cover, reach=.045, hem=.06, lift=(0.0, 0.0, 0.0)):
    """the faces of `piece` that show when `cover` lies on it: what is under the cover (or pokes a finger's breadth through it) goes,
    what lies within `hem` of the cover's own edge stays. lift = where the cover sits relative to the piece"""
    P, F = points(piece); Q, G = points(cover); E = {}; grid = {}
    for f in G:
        for a, b in zip(f, f[1:] + f[:1]): E[(a, b)] = 1
    Q = [_add(q, lift, 1.0) for q in Q]; rim = [Q[a] for (a, b) in E if (b, a) not in E]
    for q in Q: grid.setdefault(tuple(int(math.floor(c / reach)) for c in q), []).append(q)
    def near(p): k = [int(math.floor(c / reach)) for c in p]; return any((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 + (q[2] - p[2]) ** 2 < reach * reach for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) for q in grid.get((k[0] + a, k[1] + b, k[2] + c), ()))
    out = []
    for f in F:
        m = tuple(sum(P[j][a] for j in f) / len(f) for a in range(3))
        if not near(m) or any((q[0] - m[0]) ** 2 + (q[1] - m[1]) ** 2 + (q[2] - m[2]) ** 2 < hem * hem for q in rim): out.append(f)
    return out


def cloth(S, piece, th, col, at=(0.0, 0.0, 0.0), yaw=0.0, k=(1.0, 1.0, 1.0), under=None, paint=None, bump=None, relief=None, faces=None):
    """one piece as a closed skin `th` thick into the Solid S: its two sides and a rim along every open edge (hem, cuff, neck).
    k scales (a -1 mirrors it). paint(i, centre) -> the colour of face i, or None. bump = (points in a row, height): stitches, every
    other point of the grid a little out; relief(row, column) -> how far a point of the grid stands out"""
    P, F = points(piece); F = faces or F; c, s = math.cos(yaw), math.sin(yaw)
    V = [(at[0] + p[0] * k[0] * c - p[1] * k[1] * s, at[1] + p[0] * k[0] * s + p[1] * k[1] * c, at[2] + p[2] * k[2]) for p in P]
    if k[0] * k[1] * k[2] < 0: F = [f[::-1] for f in F]
    N = [[0.0, 0.0, 0.0] for _ in V]; E = {}
    for f in F:
        n = _cross(_sub(V[f[1]], V[f[0]]), _sub(V[f[2]], V[f[0]]))
        if len(f) > 3: n = _cross(_sub(V[f[2]], V[f[0]]), _sub(V[f[3]], V[f[1]]))
        for i in f: N[i][0] += n[0]; N[i][1] += n[1]; N[i][2] += n[2]
        for a, b in zip(f, f[1:] + f[:1]): E[(a, b)] = 1
    N = [_unit(n) for n in N]; o = len(V)
    if bump: V = [_add(p, n, bump[1] * (.5 if (i // bump[0] + i % bump[0]) % 2 else -.5)) for i, (p, n) in enumerate(zip(V, N))]
    if relief: V = [_add(p, n, relief[1](i // relief[0], i % relief[0])) for i, (p, n) in enumerate(zip(V, N))]
    W = [_add(p, n, th / 2) for p, n in zip(V, N)] + [_add(p, n, -th / 2) for p, n in zip(V, N)]; Q, C = [], []; under = under or _tint(col, .92)
    for i, f in enumerate(F):
        m = tuple(sum(V[j][a] for j in f) / len(f) for a in range(3)); Q.append(list(f)); C.append((paint and paint(i, m)) or col); Q.append([j + o for j in reversed(f)]); C.append(under)
    for (a, b) in E:
        if (b, a) not in E: Q.append([b, a, a + o, b + o]); C.append(col)
    S.add(W, Q, C, True); return V, N


# ── walls, trim, the window ──────────────────────────────────────────────────
def mould(S, p, q, out, prof, col):
    """a moulding from p to q (points on the wall's face, at its height): prof [(proud of the wall, up)] counter-clockwise"""
    n = len(prof); d = _unit(_sub(q, p)); V = [(e[0] + out[0] * a + sg * d[0] * a * 0, e[1] + out[1] * a, e[2] + b) for e, sg in ((p, -1), (q, 1)) for a, b in prof]
    S.add(V, [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], col)


def make_boards(name, axis, face, out, a0, a1, z0, z1, *, openings=(), widths=(.12, .16, .20), col=CREAM, gap=.008, t=.008, seed=1):
    """a wall of painted boards: their fronts ON the wall's face (`face` its x or y, `out` +1 / -1 into the room), a groove between them.
    The wall behind must stand back by `t` or more and be darker, so that the groove is a line. openings as make_wall_with_openings"""
    rng = random.Random(seed * 53 + 1); S = Solid(); c = a0
    while c < a1 - .02:
        d = min(a1, c + rng.choice(widths)); d = a1 if a1 - d < .09 else d; p, q = c + gap / 2, d - gap / 2
        cuts = sorted({p, q} | {e for o, _, w, _ in openings for e in (o - w / 2, o + w / 2) if p < e < q})
        for u, v in zip(cuts, cuts[1:]):
            spans = [(z0, z1)]
            for o, oz, w, h in openings:
                if o - w / 2 < (u + v) / 2 < o + w / 2: spans = [(m, n) for lo, hi in spans for m, n in ((lo, min(hi, oz - h / 2)), (max(lo, oz + h / 2), hi)) if n - m > .01]
            for lo, hi in spans:
                m = ((u + v) / 2, face - out * t / 2, (lo + hi) / 2) if axis == 'X' else (face - out * t / 2, (u + v) / 2, (lo + hi) / 2); z = (v - u, t, hi - lo) if axis == 'X' else (t, v - u, hi - lo); S.box(m, z, col, .0025 if u == p and v == q else 0)
        c = d
    return S.emit(name)


def make_tile_ceiling(name, x0, x1, y0, y1, z, *, pitch=.34, col=(0.93, 0.91, 0.87, 1.0), dark=(0.66, 0.64, 0.60, 1.0)):
    """twelve-by-twelve style ceiling tiles, a little larger: bevelled squares with a groove between, their faces at z"""
    S = Solid(); S.box(((x0 + x1) / 2, (y0 + y1) / 2, z + .054), (x1 - x0, y1 - y0, .094), dark); n, m = max(1, round((x1 - x0) / pitch)), max(1, round((y1 - y0) / pitch)); a, b = (x1 - x0) / n, (y1 - y0) / m
    for i in range(n):
        for j in range(m): S.box((x0 + a * (i + .5), y0 + b * (j + .5), z + .004), (a - .008, b - .008, .008), _tint(col, .975 + .05 * ((i * 7 + j * 5) % 3) / 2), .003)
    return S.emit(name)


CROWN = ((0.0, -0.105), (0.012, -0.105), (0.016, -0.088), (0.040, -0.052), (0.066, -0.030), (0.070, -0.014), (0.086, -0.012), (0.086, 0.0), (0.0, 0.0))


def make_crown(prefix, runs, z, col=WHITE):
    """a cove under the ceiling: runs [((x0, y0), (x1, y1), out)]"""
    S = Solid()
    for a, b, o in runs: mould(S, (a[0], a[1], z), (b[0], b[1], z), {'+X': (1, 0), '-X': (-1, 0), '+Y': (0, 1), '-Y': (0, -1)}[o], CROWN, col)
    S.emit(prefix)


def make_sash_window(prefix, x, y, out, *, w=1.60, h=1.48, mid=1.46, wall_t=0.20, col=WHITE, raised=0.0, panes=(1, 1), stool=0.115, glass=(0.62, 0.70, 0.78, 0.35)):
    """a double-hung window in a CUT opening: (x, y) the middle of the opening on the wall's ROOM FACE, `out` into the room.
    Jambs through the wall, a casing, a stool on its apron, two sashes one behind the other with a lock, panes[0] x panes[1]
    lights each; raised = how far the lower sash stands up"""
    from .geometry import make_box
    xf = frame_to(x, y, out); S = Solid(xf); z0, z1 = mid - h / 2, mid + h / 2; t = 0.03
    for sx in (-1, 1):
        S.box((sx * (w / 2 - t / 2), -wall_t / 2, mid), (t, wall_t + .004, h), col); S.box((sx * (w / 2 + .045), .011, mid + .02), (.09, .022, h + .12), col, .005); S.box((sx * (w / 2 + .080), .017, mid + .02), (.018, .034, h + .12), col, .004)
        for v in (-.044, -.106): S.box((sx * (w / 2 - t - .006), v, mid), (.012, .012, h - 2 * t), col)
    S.box((0, -wall_t / 2, z1 - t / 2), (w - 2 * t, wall_t + .004, t), col); S.box((0, -wall_t / 2, z0 + .016), (w - 2 * t, wall_t + .004, .032), col)
    S.box((0, .012, z1 + .075), (w + .20, .024, .10), col, .005); S.box((0, .026, z1 + .134), (w + .26, .052, .026), col, .008)
    S.box((0, stool / 2 - .02, z0 - .012), (w + .28, stool + .04, .030), col, .010); S.box((0, .010, z0 - .080), (w + .18, .020, .10), col, .005); S.box((0, .016, z0 - .034), (w + .20, .030, .018), col, .005)
    S.emit(prefix + '_Frame'); m = z0 + .032 + (h - .062) / 2; sw, sh = w - 2 * t - .024, (h - .062) / 2 + .018
    for nm, v, zc in (('Lower', -.060, z0 + .032 + sh / 2 + raised), ('Upper', -.092, z1 - t - sh / 2)):
        S = Solid(xf); b = .045
        for sx in (-1, 1): S.box((sx * (sw / 2 - b / 2), v, zc), (b, .030, sh), col, .004)
        for sz in (-1, 1): S.box((0, v, zc + sz * (sh / 2 - b / 2)), (sw - 2 * b, .030, b), col, .004)
        for i in range(1, panes[0]): S.box((-sw / 2 + b + (sw - 2 * b) * i / panes[0], v, zc), (.020, .022, sh - 2 * b), col)
        for i in range(1, panes[1]): S.box((0, v, zc - sh / 2 + b + (sh - 2 * b) * i / panes[1]), (sw - 2 * b, .022, .020), col)
        if nm == 'Lower':
            S.box((0, v + .024, zc + sh / 2 - .012), (.060, .026, .022), BRASS, .005); S.tube([(-.02, v + .030, zc + sh / 2 + .004), (.03, v + .042, zc + sh / 2 + .010)], .007, BRASS)
            for sx in (-1, 1): S.box((sx * sw * .28, v + .022, zc - sh / 2 + .022), (.075, .022, .014), BRASS, .004)
        S.emit(f'{prefix}_Sash_{nm}')
    p, q = xf((-(w - .06) / 2, -.076, z0 + .03)), xf(((w - .06) / 2, -.080, z1 - .03)); make_box(prefix + '_Glass', tuple((a + b) / 2 for a, b in zip(p, q)), tuple(abs(a - b) for a, b in zip(p, q)), glass)


def make_folds(prefix, x, y, out, *, u0, u1, z_top, z_bot, off, col, folds=6, deep=.045, tie=None, seed=1, flare=.25, wander=.012, th=.008, scallop=0.0, name=None, holes=False):
    """one curtain from u0 (its outer edge) to u1 on the rod `off` from the wall's face: pleats that wander and open toward the hem.
    tie = (z, how far it is drawn toward u0, 0..1)"""
    rng = random.Random(seed * 77 + 5); ph = [rng.uniform(0, 6.28) for _ in range(6)]; xf = frame_to(x, y, out); S = Solid(xf); n, m = max(10, folds * 7), 26 if tie else 16; H = z_top - z_bot; P = []
    for i in range(n + 1):
        t = i / n; row = []
        for j in range(m + 1):
            q = j / m; z = z_top - H * q; g = 1.0; a = .50 + .5 * _smooth(q / .08) + flare * q
            if tie: k = (z - tie[0]) / (.30 if z > tie[0] else .42); g = 1 - tie[1] * math.exp(-k * k); a *= .45 + .55 * g
            f = 2 * math.pi * folds * t + ph[0]; wob = .55 * math.sin(2.1 * q + ph[1] + 3 * t) + .30 * math.sin(5 * q + ph[2] + 7 * t)
            u = u0 + (u1 - u0) * (t * g + .012 * math.sin(f * 2 + ph[3])) + wander * math.sin(3.2 * q + ph[4] + 4 * t); v = off + deep * a * math.sin(f + wob) * (1 + .25 * math.sin(3 * t * 6.28 + ph[5]))
            row.append((u, max(.012, v), z + (scallop * abs(math.sin(math.pi * folds * 2 * t)) if j == m else 0.0)))
        P.append(row)
    S.sheet(P if u1 > u0 else P[::-1], th, col, under=_tint(col, .94))
    if tie:
        um = u0 + (u1 - u0) * (1 - tie[1]) * .5; w = abs(u1 - u0) * (1 - tie[1]) * .5 + .020; r = deep * .75 + .012; pts = [(um + w * math.cos(a), off + r * math.sin(a), tie[0] + .018 * math.cos(a)) for a in [k * math.pi / 9 for k in range(19)]]
        S.limb(pts, (.005, .024), _tint(col, .80), 6, (0, 0, 1), False); S.tube([(um + math.copysign(w, u0 - u1), off, tie[0] + .01), (u0 + math.copysign(.03, u0 - u1), .01, tie[0] + .05)], .010, _tint(col, .80))
    return S.emit(name or prefix)


def make_rod(prefix, x, y, out, *, half, z, off, col=IRON, r=.015, rings=()):
    xf = frame_to(x, y, out); R = Solid(xf); R.tube([(-half, off, z), (half, off, z)], r, col, 12)
    for sg in (-1, 1):
        R.lathe((sg * half, off, z), [(0.0, -.004 * sg), (.020, 0.0), (.020, sg * .012), (.012, sg * .020), (.026, sg * .038), (.028, sg * .052), (.014, sg * .072), (0.0, sg * .078)], col, 12, 'X', True)
        R.tube([(sg * (half - .06), 0.0, z - .03), (sg * (half - .06), off * .6, z - .033), (sg * (half - .06), off, z - .014)], .010, col, 7); R.box((sg * (half - .06), .006, z - .03), (.05, .012, .07), col, .004)
    for u in rings: R.ring((u, off, z - .004), r + .010, .0045, col, 10, 5, 'X')
    R.emit(prefix)


# ── the hall, once, for both rooms ───────────────────────────────────────────
HALL_Y = -2.25; HALL_X = (-2.5, 8.1); WELL = (2.0, 4.9, -1.22)          # the hall's south face, its ends, the stairwell and its rail


def make_upper_hall(prefix, ox, own, *, ceil=2.6, wall=(0.90, 0.84, 0.70, 1.0), floor=(0.50, 0.36, 0.24, 1.0), wood=WALNUT, his_door=None, her_door=None):
    """the whole upstairs hall behind a room's door. ox: the room's x of the house's X = 0. own = (x0, x1): the stretch of the
    north wall (y = 0) that the room's builder makes itself. his_door / her_door: degrees the other room's door stands open"""
    J = lambda X: X + ox; N, T, W = prefix + '_', Solid(), Solid(); y1, y0 = -0.10, HALL_Y; xa, xb = J(HALL_X[0]), J(HALL_X[1]); wx0, wx1, wy = J(WELL[0]), J(WELL[1]), WELL[2]
    # the floor: boards along the hall, cut out for the well; the ceiling with the attic hatch
    F = Solid(); rng = random.Random(9)
    for a, b, c, d in ((xa, wx0, y0, y1 + .10), (wx1, xb, y0, y1 + .10), (wx0, wx1, wy, y1 + .10)):
        k = 0; y = d
        while y > c + .01:
            e = max(c, y - .115); x = a - (.3 if k % 2 else .0)
            while x < b:
                q = x + 1.35 + .5 * rng.random(); p0, p1 = max(a, x), min(b, q)
                if p1 - p0 > .02: F.box(((p0 + p1) / 2, (y + e) / 2, -.012 - .002 * rng.random()), (p1 - p0 - .004, y - e - .005, .024), _tint(floor, .88 + .2 * rng.random()))
                x = q
            y = e; k += 1
        F.box(((a + b) / 2, (c + d) / 2, -.07), (b - a, d - c, .08), _tint(floor, .6))
    F.emit(N + 'Floor')
    C = Solid(); hx = J(6.1); C.box(((xa + xb) / 2, (y0 + y1) / 2, ceil + .05), (xb - xa + .2, y1 - y0 + .1, .10), (.95, .93, .87, 1)); C.box((hx, -1.15, ceil - .008), (.62, .92, .016), (.93, .91, .85, 1), .003)
    for sx in (-1, 1): C.box((hx + sx * .345, -1.15, ceil - .012), (.07, 1.06, .024), WHITE, .005); C.box((hx, -1.15 + sx * .495, ceil - .012), (.62, .07, .024), WHITE, .005)
    C.tube([(hx, -.80, ceil - .01), (hx + .004, -.80, ceil - .34)], .006, CREAM, 5); C.lathe((hx + .004, -.80, ceil - .40), [(0, 0), (.014, .010), (.016, .030), (.007, .060), (0, .066)], OAK, 10); C.emit(N + 'Ceiling')
    # walls. South with nothing in it; the ends; the north wall outside the room's own piece, with the other doors in it
    def seg(x0, x1, z0, z1, y=0.0, t=.20): 
        if x1 - x0 > .004: W.box(((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0, t, z1 - z0), wall)
    seg(xa - .2, xb + .2, -2.95, ceil + .1, y0 - .10); W.box((xa - .10, (y0 + y1) / 2, ceil / 2), (.20, y1 - y0, ceil + .2), wall); W.box((xb + .10, (y0 + y1) / 2, ceil / 2), (.20, y1 - y0, ceil + .2), wall)
    doors = [(J(-.5), .86, her_door), (J(2.5), .76, 0.0), (J(7.0), .86, his_door)]; x = xa - .1
    for c, w, deg in doors + [(xb + 9, .1, None)]:
        a, b = x, min(c - w / 2, xb + .1)
        for p, q in ((a, min(b, own[0])), (max(a, own[1]), b)): seg(p, q, 0, ceil)
        if c < xb and not own[0] - .01 < c < own[1] + .01:
            seg(c - w / 2, c + w / 2, 2.08, ceil); make_real_door(f'{N}Door_{"Bath" if w < .8 else "Room"}', c, 0.0, axis='X', hinge=1 if c > J(5) else -1, swing=1, open_deg=deg or 0.0, w=w, h=2.08)
        x = c + w / 2
    W.emit(N + 'Wall')
    # the stair going down west, its well, the rail round it
    S = Solid(); n = 15
    for k in range(1, n):
        xk = wx1 - (k - 1) * .262; z = -.193 * k; S.box((xk - .131 - .004, (y0 + wy) / 2, z - .018), (.285, wy - y0 - .02, .036), _tint(floor, 1.05), .006); S.box((xk + .004, (y0 + wy) / 2, z + .078), (.018, wy - y0 - .02, .165), CREAM)
    S.box(((wx0 + wx1) / 2 - .6, (y0 + wy) / 2, -2.99), (wx1 - wx0 + 1.6, wy - y0 + .2, .06), (.50, .20, .18, 1)); S.box((wx0 - .6, (y0 + wy) / 2, -1.55), (.06, wy - y0, 2.9), wall); S.box(((wx0 + wx1) / 2, wy + .02, -1.52), (wx1 - wx0 + 1.2, .04, 2.80), wall); S.box((wx0 - .30, (y0 + wy) / 2, -.06), (.60, wy - y0 - .02, .06), wall)
    S.emit(N + 'Stair'); R = Solid()
    R.box(((wx0 + wx1) / 2, wy + .035, .015), (wx1 - wx0, .10, .030), wood, .006); R.box((wx0 - .035, (y0 + wy) / 2, .015), (.10, wy - y0, .030), wood, .006)
    def newel(x, y): 
        R.box((x, y, .16), (.095, .095, .34), wood, .008); R.lathe((x, y, .33), [(.034, 0), (.044, .02), (.030, .06), (.036, .22), (.042, .30), (.030, .42), (.044, .45), (.034, .48)], wood, 12); R.box((x, y, .88), (.095, .095, .15), wood, .008); R.lathe((x, y, .955), [(.054, 0), (.060, .012), (.036, .024), (.050, .055), (.044, .090), (.018, .110), (0, .112)], wood, 14)
    for p in ((wx1 + .02, wy + .035), (wx0 - .035, wy + .035)): newel(*p)
    hand = ((-.032, -.018), (.032, -.018), (.036, .004), (.024, .022), (0, .027), (-.024, .022), (-.036, .004))
    R.prism(hand, wx0 - .03, wx1 + .02, wood, 'X', (0, wy + .035, .905)); R.prism([(a, b) for a, b in hand], y0, wy + .035, wood, 'Y', (wx0 - .035, 0, .905))
    bal = [(.016, 0), (.016, .16), (.021, .18), (.013, .22), (.019, .42), (.013, .64), (.020, .68), (.015, .70), (.015, .86)]
    k = 0; x = wx0 + .10
    while x < wx1 - .06: R.lathe((x, wy + .035, .03), bal, CREAM, 6); x += .118
    y = wy - .08
    while y > y0 + .05: R.lathe((wx0 - .035, y, .03), bal, CREAM, 6); y -= .118
    R.tube([(wx1 - .05, y0 + .055, .86), (wx1 - 3.6, y0 + .055, -1.80)], .022, wood, 10); R.emit(N + 'Rail')
    # trim: skirting, crown, a chair rail down the south side
    base = ((0.0, 0.0), (.018, 0.0), (.018, .085), (.012, .100), (.008, .125), (0.0, .125)); rail = ((0, -.03), (.012, -.03), (.020, -.012), (.028, 0), (.020, .012), (.010, .030), (0, .030)); y_ = y0
    for a, b in ((xa, wx0 - .08), (wx1 + .07, xb)): mould(T, (a, y_, 0), (b, y_, 0), (0, 1), base, WHITE)
    mould(T, (xa, y_, .92), (wx0 - .08, y_, .92), (0, 1), rail, WHITE); mould(T, (wx1 + .07, y_, .92), (xb, y_, .92), (0, 1), rail, WHITE)
    for a, o in ((xa, 1), (xb, -1)): mould(T, (a, y0, 0), (a, y1, 0), (o, 0), base, WHITE); mould(T, (a, y0, ceil), (a, y1, ceil), (o, 0), CROWN, WHITE)
    mould(T, (xa, y0, ceil), (xb, y0, ceil), (0, 1), CROWN, WHITE); mould(T, (xa, y1, ceil), (xb, y1, ceil), (0, -1), CROWN, WHITE); T.emit(N + 'Trim')
    # what stands and hangs in it: opposite his door, opposite hers, and at the ends
    def table(cx, w, nm):
        S = Solid(); S.box((cx, y0 + .17, .765), (w, .31, .028), wood, .008); S.box((cx, y0 + .17, .70), (w - .08, .26, .10), wood, .004); S.lathe((cx, y0 + .306, .70), [(0, 0), (.010, 0), (.015, .012), (0, .020)], BRASS, 10, 'Y'); S.box((cx, y0 + .17, .17), (w - .06, .26, .022), wood, .004)
        for sx in (-1, 1):
            for v in (.05, .29): S.lathe((cx + sx * (w / 2 - .05), y0 + v, 0), [(.014, 0), (.020, .03), (.016, .10), (.022, .16), (.022, .20), (.015, .24), (.021, .48), (.026, .62), (.026, .75)], wood, 9)
        S.emit(nm)
    a = J(6.55); table(a, .92, N + 'Table'); make_table_lamp(N + 'Lamp', a + .28, y0 + .17, .779, h=.44); make_things(N + 'Table', a - .12, y0 + .17, .779, [('photo', -.20, 0), ('bowl', .10, .03), ('photo', -.02, -.04)], out='+Y', name=N + 'Table_Things')
    make_basket(N + 'Basket', a - .02, y0 + .17, r=.13, h=.24, z0=.182, clothes=False); make_framed(N + 'Photo_A', (a, y0, 1.56), '+Y', .62, .80, picture='flower', bar=.055, deep=.035)
    make_framed(N + 'Photo_B', (a + .86, y0, 1.62), '+Y', .34, .44, picture='boat'); make_framed(N + 'Photo_C', (a - .78, y0, 1.66), '+Y', .36, .30, picture='landscape')
    b = J(-.45); S = Solid()                                                                    # opposite her door: a bench with a lid, a crocheted cushion, coats over it
    S.box((b, y0 + .20, .22), (1.05, .36, .40), wood, .008); S.box((b, y0 + .205, .435), (1.12, .41, .030), wood, .010)
    for sx in (-1, 1): S.box((b + sx * .26, y0 + .388, .22), (.42, .014, .28), _tint(wood, 1.15), .006)
    S.loft([[(b + (.47 - .02 * r) * _p(t)[0], y0 + .20 + (.17 - .02 * r) * _p(t)[1], z) for t in range(24)] for r, z in ((2, .450), (0, .462), (0, .492), (2, .508))], (.60, .28, .30, 1)); S.emit(N + 'Bench')
    H = Solid(); H.box((b, y0 + .012, 1.62), (1.10, .024, .10), wood, .005)
    for k in range(4): u = b - .42 + .28 * k; H.tube([(u, y0 + .02, 1.64), (u, y0 + .075, 1.63), (u, y0 + .095, 1.665)], .009, BRASS, 7); H.lathe((u, y0 + .095, 1.662), [(0, 0), (.012, .004), (.012, .012), (0, .018)], BRASS, 8)
    H.emit(N + 'Hooks'); K = Solid(); cloth(K, 'door_robe', .010, (.46, .40, .52, 1), (b - .14, y0 + .10, 1.665), math.pi, (.92, 1, 1.0)); K.emit(N + 'Coat_A'); K = Solid(); cloth(K, 'hung_shirt', .008, (.56, .60, .50, 1), (b + .42, y0 + .115, 1.64), .06); K.emit(N + 'Coat_B')
    for k, (dx, z, w, h, pic) in enumerate(((.95, 1.62, .30, .38, 'boat'), (1.38, 1.50, .24, .30, 'flower'), (1.38, 1.88, .30, .24, 'landscape'), (1.80, 1.62, .34, .44, 'leaves'))): make_framed(f'{N}Photo_W{k}', (b + dx, y0, z), '+Y', w, h, picture=pic, seed=k + 3)
    make_real_door(N + 'Door_Office', xa - .10, (y0 + y1) / 2 + .1, axis='Y', hinge=-1, swing=-1, open_deg=0, w=.80, h=2.08); make_framed(N + 'Photo_E', (xb, -1.05, 1.55), '-X', .60, .78, picture='leaves', bar=.06, deep=.035, seed=8)
    S = Solid(); S.box((xb - .22, -1.05, .30), (.36, .80, .56), (.72, .58, .40, 1), .02); S.box((xb - .22, -1.05, .60), (.40, .84, .05), (.66, .52, .35, 1), .015)       # a hamper under it
    for k in range(7): S.box((xb - .404, -1.05, .08 + k * .07), (.012, .78, .035), (.66, .52, .35, 1), .005)
    S.emit(N + 'Hamper')
    make_hall_runner(N + 'Runner', J(-1.9), J(7.6), -.66, .70); L = Solid()
    for X in (J(1.0), J(5.4)): L.lathe((X, -.72, ceil), [(.075, 0), (.080, -.018), (.150, -.030), (.158, -.050), (.135, -.105), (.080, -.140), (.018, -.150), (.012, -.170), (0, -.172)], (.97, .94, .84, 1), 20, 'Z', True)
    L.emit(N + 'Lights'); make_smoke_detector(N + 'Smoke', J(3.2), -.70, ceil); make_floor_register(N + 'Return', 0, 0, wall=((J(5.45), y0, .32), '+Y'), w=.50, d=.36); S = Solid(); S.box((J(5.30), y0 + .012, 1.50), (.12, .024, .085), WHITE, .006); S.box((J(5.30), y0 + .027, 1.505), (.065, .006, .035), (.35, .42, .38, 1)); S.emit(N + 'Thermostat')


def _p(k, n=24, e=.55):
    a = 2 * math.pi * k / n; c, s = math.cos(a), math.sin(a); return math.copysign(abs(c) ** e, c), math.copysign(abs(s) ** e, s)


def make_hall_runner(name, x0, x1, y, w, col=(0.52, 0.20, 0.18, 1.0), col2=(0.70, 0.52, 0.30, 1.0)):
    """a long carpet 1.8 cm thick with a raised border and a fringe at both ends"""
    S = Solid(); n = 40; L = x1 - x0; g = lambda u, v: (x0 + L * u, y + (v - .5) * w + .012 * math.sin(u * 21), .012 + .004 * math.sin(u * 37 + 3 * v) + (.004 if min(v, 1 - v) < .14 or min(u, 1 - u) * L < .10 else 0))
    S.sheet([[g(i / n, j / 14.0) for j in range(15)] for i in range(n + 1)], .012, col, paint=lambda i, j: col2 if j in (1, 12) else None or col)
    for e, sg in ((x0, -1), (x1, 1)):
        for k in range(16): v = y - w / 2 + w * (k + .5) / 16; S.tube([(e - sg * .01, v, .012), (e + sg * .055, v + .006 * math.sin(k * 2.3), .006)], .006, CREAM, 5)
    S.emit(name)


def make_braided_rug(name, x, y, a, b, *, yaw=0.0, cols=((0.52, 0.40, 0.34, 1.0), (0.34, 0.40, 0.50, 1.0), (0.72, 0.64, 0.50, 1.0), (0.46, 0.50, 0.40, 1.0))):
    """an oval rag rug: one braid wound outward, ring upon ring, each a rope a finger thick"""
    S = Solid(frame_yaw(x, y, yaw)); n = 52; w = .052; k = int(b / w); core = a - b
    for r in range(k):
        R = b - w * (r + .5); L = []
        for sgn in ((-1.0, 0.0), (-.5, .013), (.35, .020), (1.0, .012), (1.0, 0.0)):
            L.append([])
            for i in range(n): t = 2 * math.pi * i / n; c, s = math.cos(t), math.sin(t); q = R + sgn[0] * w * .5; tw = .0025 * math.sin(i * 5.1 + r * 2) if sgn[1] else 0; L[-1].append(((core if c >= 0 else -core) * min(1.0, abs(c) * 6) + q * c, q * s, sgn[1] + tw))
        V = [p for q in L for p in q]; m = len(L); S.add(V, [[j * n + i, j * n + (i + 1) % n, ((j + 1) % m) * n + (i + 1) % n, ((j + 1) % m) * n + i] for j in range(m) for i in range(n)], cols[(r * 7 // 3) % len(cols)], True)
    S.box((0, 0, .008), (2 * core + .02, .04, .016), cols[0]); S.emit(name)


# ── what only Diego's room has ───────────────────────────────────────────────
def make_duffel(prefix, x, y, yaw, *, col=(0.26, 0.40, 0.26, 1.0), web=(0.17, 0.22, 0.17, 1.0)):
    """"an open duffel bag — the green one he has had since eighth grade, with the broken zipper on the front pocket": canvas let go
    by the cloth solver, open along its top, the front (its pocket) at -y of yaw. Two webbing handles, a shoulder strap on the floor,
    piped round ends, the zip's tape along both lips, the pocket gaping with its slider hanging"""
    from .deep_ramos_cloth import bag_shell
    P, F = points('bag'); V0, F0, lips, idx, (nx, nt) = bag_shell(info=True); at = lambda i, j: P[idx[(max(0, min(nx, i)), max(0, min(nt, j)))]]; xf = frame_yaw(x, y, yaw); S = Solid(xf)
    cloth(S, 'bag', .007, col, under=_tint(col, .72)); S.emit(prefix + '_Body')
    def nrm(i, j): a, b = _sub(at(i + 1, j), at(i - 1, j)), _sub(at(i, j + 1), at(i, j - 1)); return _unit(_cross(b, a))
    cen = (0.0, 0.0, .12)
    def off(i, j, h):                                        # a point h outside the canvas; i may be a fraction
        i0 = int(math.floor(i)); f = i - i0; p, q = at(i0, j), at(i0 + 1, j); p = tuple(p[k] * (1 - f) + q[k] * f for k in range(3)); n = nrm(i0, j)
        if j < nt * .5 and n[1] > .25 or j > nt * .5 and n[1] < -.25: pass
        d = (0.0, p[1] - cen[1], p[2] - cen[2]); n = n if n[0] * d[0] + n[1] * d[1] + n[2] * d[2] > 0 else (-n[0], -n[1], -n[2]); return _add(p, n, h)
    T = Solid(xf); front = off(nx // 2, nt // 4, 0)[1] < 0; q0, q1 = (0, nt // 2) if front else (nt, nt - nt // 2)      # j from the front lip down under the bag
    step = 1 if q1 > q0 else -1; fr = lambda k: q0 + step * k; bk = lambda k: (nt if q0 == 0 else 0) - step * k
    for side in (fr, bk):                                     # the webbing: up from under the bag, over the lip as a loop, down again
        for ic in (nx * .27, nx * .73): T.sheet([[off(ic + d, side(k), .0055) for d in (-.9, 0, .9)] for k in range(1, nt // 2 - 1)], .006, web)
        a, b = off(nx * .27, side(1), .006), off(nx * .73, side(1), .006); s_ = -1 if side is fr else 1; loop = []
        for k in range(15): t = k / 14.0; w = math.sin(math.pi * t) ** .75; loop.append((a[0] * (1 - t) + b[0] * t + .02 * math.sin(6 * t), a[1] * (1 - t) + b[1] * t + s_ * ((.030 + .105 * w) if side is bk else (.014 + .050 * w)), a[2] * (1 - t) + b[2] * t + (.030 * math.sin(math.pi * min(1, t * 3)) * (1 - w) - .035 * w * w if side is fr else .10 * w)))
        T.limb(loop, (.020, .0045), web, 8, (0, .4, 1)); m = loop[7]; T.limb([_add(loop[6], (0, 0, 0)), m, loop[8]], (.024, .012), _tint(web, 1.5), 10, (0, .4, 1))
        for ic in (nx * .27, nx * .73): p = off(ic, side(3), .012); T.box(p, (.050, .016, .050), _tint(web, 1.25), .004)
    T.emit(prefix + '_Handle'); Z = Solid(xf)
    for row in ((1, .0), (nt - 1, .0)):                       # the zip's tape and teeth along both lips
        R = [at(i, 0 if row[0] == 1 else nt) for i in range(3, nx - 2)]; Z.tube([_add(p, (0, 0, 1), .003) for p in R], .0075, _tint(col, .7), 7)
        for i in range(len(R) - 1):
            for t in (.0, .33, .66): p = tuple(R[i][k] * (1 - t) + R[i + 1][k] * t for k in range(3)); Z.box(_add(p, (0, 0, 1), .011), (.0065, .011, .007), BRASS)
    p = at(nx - 3, 0); Z.box(_add(p, (0, 0, 1), .014), (.028, .020, .012), BRASS, .003); Z.tube([_add(p, (.01, 0, .014)), _add(p, (.030, -.008, -.004)), _add(p, (.034, -.012, -.030))], .005, BRASS, 6); Z.emit(prefix + '_Zip')
    E = Solid(xf)
    for i in (0, nx): E.tube([_add(at(i, j % nt), (1 if i else -1, 0, 0), .004) for j in range(nt + 1)], .0075, web, 7)
    for sx, i in ((-1, 0), (1, nx)): p = _add(at(i, nt // 4 if front else nt * 3 // 4), (sx * .02, 0, .0)); c = (P[idx[(i, nt // 4)]][0] + sx * .022, 0.0, .20); E.ring(c, .021, .0045, BRASS, 14, 6, 'X'); E.box((c[0] - sx * .012, 0, .222), (.012, .036, .034), web, .003)
    # the shoulder strap: clipped at one end, trailing on the floor round the front, its pad half way, its other clip loose
    e = at(nx, nt // 4)[0]; path = [(e + .022, 0, .185), (e + .050, -.03, .12), (e + .070, -.08, .03), (e + .050, -.18, .009), (.28, -.31, .008), (.12, -.355, .009), (-.04, -.34, .008), (-.18, -.37, .009), (-.30, -.34, .008), (-.40, -.24, .009), (-.46, -.12, .008)]
    path = _smoothed(path, 4); E.limb(path, (.021, .0045), web, 8, (0, 0, 1)); m = len(path) // 2; E.limb(path[m - 5:m + 5], [(.030, .011) if 0 < k < 9 else (.022, .006) for k in range(10)], _tint(web, 1.4), 10, (0, 0, 1)); q = path[-1]; E.ring((q[0] - .015, q[1] + .03, .008), .018, .005, BRASS, 12, 6); E.box((q[0] - .008, q[1] + .010, .010), (.030, .030, .014), BRASS, .004); E.emit(prefix + '_Strap')
    # the front pocket: a panel stitched on three sides, its zip gone, the top edge sagging open
    K = Solid(xf); i0, i1, k0, k1 = nx * .30, nx * .70, 5, 11; G = []
    for a in range(13):
        t = a / 12.0; col_ = []; arc = max(0.0, math.sin(math.pi * t))
        for b in range(9):
            q = b / 8.0; h = .007 + .058 * arc ** .55 * (.35 + .65 * (1 - q) ** .7) * min(1.0, (1 - q) * 5); kk = k0 + (k1 - k0) * q; ka = min(int(kk), k1 - 1); fq = kk - ka
            p, r = off(i0 + (i1 - i0) * t, fr(ka), h), off(i0 + (i1 - i0) * t, fr(ka + 1), h); col_.append(tuple(p[c] * (1 - fq) + r[c] * fq + (-.030 * arc * (1 - q) ** 2 + .004 * math.sin(9 * t + 6 * q) if c == 2 else 0) for c in range(3)))
        G.append(col_)
    K.sheet(G, .006, _tint(col, .86), under=_tint(col, .6)); K.tube([_add(g[0], (0, 0, 1), .002) for g in G], .0060, _tint(web, 1.3), 6); K.emit(prefix + '_Front_Pocket'); B = Solid(xf)
    for a in range(12):                                                       # the teeth: a run of them on each side, not meeting; some are gone
        if a in (5, 6, 9): continue
        p, q = G[a][0], G[a + 1][0]; B.box(_add(tuple((p[k] + q[k]) / 2 for k in range(3)), (0, 0, 1), .010), (.010, .009, .007), BRASS)
    for a in range(16): p = off(i0 + (i1 - i0) * (a + .5) / 16, fr(k0 - 1), .009); B.box(p, (.007, .009, .008), BRASS)
    p = G[11][0]; B.box(_add(p, (.004, -.006, -.002)), (.024, .012, .020), BRASS, .003); B.tube([_add(p, (.004, -.012, -.010)), _add(p, (.010, -.020, -.030)), _add(p, (.008, -.020, -.058))], .005, BRASS, 6); B.emit(prefix + '_Broken_Zip')
    return xf


def _smoothed(pts, n):
    out = []
    for i in range(len(pts) - 1):
        a, b, c, d = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for k in range(n): t = k / float(n); out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(3)))
    return out + [pts[-1]]


def folded_shirt(S, x, y, z, yaw, col, *, w=.27, d=.32, h=.05, seed=1, tilt=0.0, collar=True, layers=3):
    """a T-shirt folded in three: rounded layers with their fold at the front edge, the neck's rib on top"""
    rng = random.Random(seed); c, s = math.cos(yaw), math.sin(yaw); g = lambda u, v, q: (x + u * c - v * s, y + u * s + v * c, z + q + v * tilt); L = layers
    for k in range(L):
        hh = h / L; z0 = k * hh; a, b = w / 2 - rng.random() * .010, d / 2 - rng.random() * .010; du, dv = (rng.random() - .5) * .012, (rng.random() - .5) * .012; R = []
        for r, q in ((.030, .0), (.004, .22), (0, .5), (.004, .78), (.030, 1.0)): R.append([g(du + (a - r) * _p(t, 28, .32)[0], dv + (b - r) * _p(t, 28, .32)[1], z0 + hh * q + .004 * math.sin(3 * t * .22 + k) * (1 if k == L - 1 else .3)) for t in range(28)])
        S.loft(R, _tint(col, .92 + .05 * k))
    if collar:
        P = [g(.062 * math.cos(t), d / 2 - .055 - .040 * math.sin(t) + .012, h + .004) for t in [math.pi * k / 10 for k in range(11)]]; S.tube(P, .0070, _tint(col, .8), 6); S.tube([g(-.062, d / 2 - .043, h + .004), g(0, d / 2 - .036, h + .007), g(.062, d / 2 - .043, h + .004)], .0060, _tint(col, .8), 6)
        for sx in (-1, 1): S.tube([g(sx * .066, d / 2 - .045, h + .003), g(sx * (w / 2 - .02), d / 2 - .075, h + .002)], .0035, _tint(col, .8), 5)


def boot(S, x, y, z, yaw, col=(0.40, 0.28, 0.18, 1.0), *, k=1.0, side=1, laces=True, slump=0.0):
    """a work boot: lugged sole and heel, a round toe cap, the shaft open at the top with its tongue, laces, a pull loop. Toe along yaw"""
    f = frame_yaw(x, y, yaw, z); g = lambda u, v, q: f((v * k, u * k, q * k)); dk = _tint(col, .45)            # u forward, v across
    def foot(u, w, e=0.0): return w * (1.0 + .10 * side * e)
    sole = [(-.128, .0), (-.120, .030), (-.085, .038), (-.03, .034), (.03, .040), (.085, .048), (.125, .044), (.155, .028), (.166, .0)]
    ol = [(u, v + .006 * math.sin(3.14 * (u + .1) / .26) * side) for u, v in sole] + [(u, -v + .006 * math.sin(3.14 * (u + .1) / .26) * side) for u, v in sole[-2:0:-1]]
    def slab(z0, z1, a=1.0, pick=lambda u: True):
        q = [(u, v) for u, v in ol if pick(u)]; n = len(q); S.add([g(u * a, v * a, z0) for u, v in q] + [g(u * a, v * a, z1) for u, v in q], [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], dk)
    slab(.020, .036, 1.04); slab(0.0, .022, 1.0, lambda u: u < -.028); slab(.004, .022, 1.0, lambda u: u > .012)
    # the upper: rings from the toe back and up into the shaft
    n = 18; R = []
    prof = [  # (centre u, centre z, half length along the ring's own axis, half width, tilt of the ring from flat, degrees)
        (.020, .036, .143, .046, 0), (.020, .052, .146, .049, 0), (.014, .072, .138, .047, 3), (-.004, .092, .116, .044, 12), (-.026, .112, .092, .041, 18), (-.044, .135, .074, .040, 14), (-.050, .165, .068, .041, 6), (-.052 - slump * .2, .200, .068, .043, 2), (-.054 - slump * .5, .235, .070, .045, 0), (-.054 - slump * .7, .252, .072, .047, 0)]
    for cu, cz, a, b, t in prof:
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); r = []
        for i in range(n): q, e = math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n); nose = 1.0 if q < 0 else 1 - .10 * q * q; r.append(g(cu + a * q * c, b * nose * math.copysign(abs(e) ** .8, e) + slump * .1 * (cz > .15), cz + a * q * s * (-1 if q > 0 else -1)))
        R.append(r)
    inner = []
    for cu, cz, a, b in ((prof[-1][0], .254, .064, .039), (prof[-2][0], .225, .058, .034), (prof[-4][0], .150, .054, .030)): inner.append([g(cu + a * math.cos(2 * math.pi * i / n), b * math.sin(2 * math.pi * i / n), cz) for i in range(n)])
    S.loft(R + inner, col); top = R[-1]; S.tube(top + top[:1], .0065 * k, _tint(col, .75), 6)                            # the padded collar
    S.tube([g(.105 + .02 * math.cos(t) - .035, .050 * math.sin(t), .058 + .022 * math.cos(t)) for t in [-1.5 + k_ * .3 for k_ in range(11)]], .0035 * k, _tint(col, .6), 5)      # the toe cap's seam
    T = [g(.052 - .030 * i, 0, z_) for i, z_ in enumerate((.098, .128, .165, .205, .262))]; S.limb([g(.050, 0, .100), g(.034, 0, .130), g(.024, 0, .170), g(.022, 0, .215), g(.030, 0, .275)], [(.020 * k, .006 * k), (.022 * k, .006 * k), (.024 * k, .006 * k), (.026 * k, .006 * k), (.026 * k, .005 * k)], _tint(col, 1.15), 8, (1, 0, 0))
    if laces:
        for i, (u, z_) in enumerate(((.068, .098), (.052, .118), (.040, .140), (.033, .163), (.029, .187), (.028, .212))):
            for sg in (-1, 1): S.tube([g(u - .010, -.028 * sg, z_ - .002), g(u + .008, 0, z_ + .008), g(u - .012, .028 * sg, z_ + .014)], .0036 * k, CREAM, 5)
        for sg in (-1, 1): S.tube([g(.036, .004 * sg, .222), g(.056, .022 * sg, .200), g(.060, .040 * sg, .150), g(.060, .055 * sg, .110)], .0036 * k, CREAM, 5)
    S.tube([g(-.120 - slump * .7, -.010, .235), g(-.132 - slump * .7, -.006, .275), g(-.132 - slump * .7, .006, .275), g(-.120 - slump * .7, .010, .235)], .0050 * k, _tint(col, .7), 6)


def make_tumbler(name, x, y, z, *, r=.041, h=.094, water=.023, col=(0.84, 0.89, 0.92, 1.0)):
    """a drinking glass with "a finger of water left in it": thick walls, a heavy foot, the water's face inside. Solid, not clear:
    a pane that is seen through is not there for the painter"""
    S = Solid(); S.lathe((x, y, z), [(0, 0), (r * .80, 0), (r * .84, .004), (r * .86, .016), (r, h - .003), (r * .985, h), (r * .93, h), (r * .915, h - .003), (r * .775, .014), (0, .013)], col, 20, 'Z', True)
    for k in range(10): a = 2 * math.pi * k / 10; S.tube([(x + r * .87 * math.cos(a), y + r * .87 * math.sin(a), z + .012), (x + r * .925 * math.cos(a), y + r * .925 * math.sin(a), z + h * .45)], .0028, col, 5)
    S.emit(name); W = Solid(); W.lathe((x, y, z + .012), [(0, 0), (r * .775, .001), (r * .80, water), (r * .74, water - .0015), (0, water - .002)], (.60, .74, .82, 1), 20); W.emit(name + '_Water')


def make_textbook(name, x, y, z, yaw, *, w=.215, d=.275, h=.052, col=(0.30, 0.46, 0.36, 1.0)):
    """a thick school book lying shut: boards proud of the pages, a round back with its bands, a panel on the cover, paper flags in it"""
    S = Solid(frame_yaw(x, y, yaw, z)); t = .0045
    for q in (t / 2, h - t / 2): S.box((.004, 0, q), (w, d, t), col, .0015)
    S.prism([(-w / 2 + .012, t), (-w / 2 + .002, h * .28), (-w / 2 - .003, h * .5), (-w / 2 + .002, h * .72), (-w / 2 + .012, h - t), (-w / 2 + .020, h - t), (-w / 2 + .020, t)], -d / 2, d / 2, _tint(col, .9), 'Y')
    for v in (-.10, -.07, .07, .10): S.box((-w / 2 + .001, v, h / 2), (.010, .006, h * .72), _tint(col, 1.3), .002)
    S.box((.004, 0, h / 2), (w - .022, d - .016, h - 2 * t), PAPER)
    for k in range(6): S.box((.004, 0, .010 + k * .0065), (w - .016, d - .012, .0022), _tint(PAPER, .86))
    S.box((.006, -.050, h + .0015), (w * .74, d * .36, .003), _tint(col, 1.5), .001); S.box((.006, .078, h + .0015), (w * .74, .030, .003), _tint(col, .6), .001); S.box((.006, .118, h + .0015), (w * .50, .012, .003), _tint(col, .6), .001)
    S.lathe((.006, -.050, h + .003), [(0, 0), (.030, 0), (.030, .0025), (.018, .0035), (0, .0035)], _tint(col, .7), 16)
    for k, (v, c) in enumerate(((-.09, (.90, .78, .30, 1)), (-.055, (.80, .42, .46, 1)), (.03, (.52, .68, .80, 1)))): S.box((w / 2 + .008, v, h * (.38 + .15 * k)), (.030, .014, .0022), c)
    S.emit(name)


def make_print(name, x, y, z, *, w=.092, h=.132, yaw=0.0, tilt=0.0, col=(0.95, 0.94, 0.90, 1.0)):
    """the photograph of Sam: a drugstore print with a white border, in low relief: hair to the shoulders, a face, a collar. Faces +y at
    y (its FRONT); everything lies within 7 mm behind that"""
    c, s = math.cos(tilt), math.sin(tilt); xf = lambda p: (x + (p[0] * c - p[2] * s), y + p[1], z + p[0] * s + p[2] * c); S = Solid(xf); b = .0075; y0 = -.0068
    S.sheet([[(u * w / 2, y0 + .0022 + .004 * max(0.0, abs(u) - .7) * (1 if v < 0 else .3), v * h / 2) for v in (-1, -.6, -.2, .2, .6, 1)] for u in (1, .6, .2, -.2, -.6, -1)], .0014, col)
    S.box((0, y0 + .0032, 0), (w - 2 * b, .0012, h - 2 * b), (.56, .62, .66, 1))
    def cut(poly, d0, d1, c, k=.93):                         # a flat shape a little smaller at its face, so its edge takes the light
        n = len(poly); mu, mz = sum(p[0] for p in poly) / n, sum(p[1] for p in poly) / n; S.add([(p[0], y0 + d0, p[1]) for p in poly] + [(mu + (p[0] - mu) * k, y0 + d1, mz + (p[1] - mz) * k) for p in poly], [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], c)
    o = lambda cu, cz, a, e, n=20, t0=0.0: [(cu + a * math.cos(t0 + 2 * math.pi * i / n), cz + e * math.sin(t0 + 2 * math.pi * i / n)) for i in range(n)]
    hair, skin, top = (.32, .21, .15, 1), (.82, .64, .52, 1), (.40, .46, .58, 1); f0 = -h / 2 + b + .0012; x0 = w / 2 - b - .0012
    cut([(-x0, f0), (x0, f0), (x0, -.034), (.026, -.024), (.012, -.020), (-.012, -.020), (-.026, -.024), (-x0, -.034)], .0036, .0046, top); cut([(-.0085, -.030), (.0085, -.030), (.0080, -.008), (-.0080, -.008)], .0040, .0050, skin)
    cut(o(0, .018, .0235, .0275, 24), .0036, .0048, hair)                                                   # the head's hair, drawn back
    cut([(-.017, .012), (-.024, .006), (-.030, -.010), (-.033, -.028), (-.027, -.042), (-.021, -.030), (-.018, -.012), (-.013, .000)], .0044, .0056, hair)      # its tail over one shoulder
    cut(o(0, .010, .0165, .0225, 22), .0044, .0058, skin); cut([(-.0170, .014), (-.0120, .026), (0, .0320), (.0120, .026), (.0170, .014), (.0105, .0215), (.0, .0245), (-.0085, .0220)], .0052, .0064, hair)
    for sg in (-1, 1): cut(o(sg * .0068, .0120, .0026, .0014, 8), .0054, .0066, (.24, .20, .20, 1))
    cut(o(0, .0055, .0018, .0050, 8), .0054, .0067, skin); cut([(-.0070, -.0020), (.0070, -.0020), (.0040, -.0062), (-.0040, -.0062)], .0054, .0065, (.72, .40, .38, 1))
    S.emit(name)


def make_elements_chart(prefix, x, y, z, *, w=.92, h=.62, wall=2.10):
    """the periodic table "he has had since seventh grade", on a wall that faces -x: a paper sheet four thumbtacks hold, its two lower
    corners and one upper curling into the room, its cells one low relief. All but the curls lies behind x = wall - 0.0145, where the
    game lays the drawn chart (assets/art/drawn/periodic_table_diego.jpg), so the drawing covers the relief and only the painter sees it"""
    f = lambda u, q, p: (wall - p, y - u, z + q); S = Solid(lambda p: f(*p)); n, m = 32, 22; tan = (.94, .92, .86, 1)                  # u to the right of someone facing the wall is -y
    def lift(u, q):
        d = .0055
        for cu, cq, r, k in ((-w / 2, -h / 2, .165, .062), (w / 2, -h / 2, .150, .078), (w / 2, h / 2, .105, .036)):
            e = 1 - (abs(u - cu) + abs(q - cq)) / r
            if e > 0: d += k * e ** 1.7
        return d + .0010 * math.sin(u * 19) * math.sin(q * 9 + 1)
    def pt(u, q): d = lift(u, q); k = max(0.0, d - .010) * .55; return (u - math.copysign(k, u), q - math.copysign(k, q), d)
    P = [[pt(-w / 2 + w * i / n, -h / 2 + h * j / m) for j in range(m + 1)] for i in range(n + 1)]; S.sheet(P, .0024, tan, under=_tint(tan, .9)); S.emit(prefix + '_Sheet'); C = Solid(lambda p: f(*p))
    cw, ch = .0460 * w / .92, .0500 * h / .62; k = w / .92; r0 = h / 2 - .101 * h / .62
    pal = ((.90, .62, .46, 1), (.92, .80, .50, 1), (.62, .72, .84, 1), (.66, .80, .62, 1), (.90, .88, .60, 1), (.90, .72, .66, 1), (.78, .70, .84, 1), (.62, .82, .76, 1), (.86, .68, .76, 1))
    def cell(cu, cq, c):                                    # a raised patch that follows the sheet, its symbol a smaller one on it
        for a, b, t, cc in (((cw - .0055 * k) / 2, (ch - .0060 * k) / 2, .0050, c), (cw * .20, ch * .15, .0066, _tint(c, .55))):
            L = [(cu - a, cq - b), (cu + a, cq - b), (cu + a, cq + b), (cu - a, cq + b)]; lo, hi = [pt(*p) for p in L], [pt(cu + (p[0] - cu) * .93, cq + (p[1] - cq) * .93) for p in L]
            C.add([(p[0], p[1], p[2] - .001) for p in lo] + [(p[0], p[1], p[2] + t) for p in hi], [[3, 2, 1, 0], [4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)], cc)
    S2 = lambda r, c: 0 if c == 0 and r else 4 if c == 0 else 1 if c == 1 else 2 if c < 12 else 6 if c == 17 else 5 if c == 16 else 3 if c - 12 < r - 1 else 4
    for r in range(7):
        for c in range(18):
            if (r == 0 and 0 < c < 17) or (r in (1, 2) and 1 < c < 12): continue
            cell((c - 8.5) * cw + .010 * k, r0 - r * ch, pal[7 + (r == 6)] if c == 2 and r > 4 else pal[S2(r, c)])
    for r in (0, 1):
        for c in range(15): cell((c - 5.5) * cw + .010 * k, r0 - (8.2 + r) * ch, pal[7 + r])
    C.box((0, h / 2 - .034 * k, .0070), (.50 * k, .024 * k, .0050), (.26, .26, .30, 1), .001)
    for i in range(5):
        for j in (0, 1): C.box((-.285 * k + j * .165 * k, r0 + .012 * k - i * .0185 * k, .0068), (.013 * k, .012 * k, .0046), pal[(i * 2 + j) % 9]); C.box((-.225 * k + j * .165 * k, r0 + .012 * k - i * .0185 * k, .0062), (.070 * k, .005 * k, .0030), (.40, .40, .44, 1))
    C.emit(prefix + '_Cells'); T = Solid(lambda p: f(*p))
    for cu, cq in ((-w / 2 + .02, h / 2 - .02), (w / 2 - .13, h / 2 - .02), (-w / 2 + .15, -h / 2 + .02), (w / 2 - .20, -h / 2 + .02)): T.lathe((cu, cq, .009), [(0, 0), (.0065, .0), (.0055, .005), (.0090, .010), (.0085, .013), (0, .014)], (.80, .26, .22, 1), 10)
    T.emit(prefix + '_Pins')


def _letters(text, size, deep):
    """flat letters as (verts, faces), centred at 0, 0, standing `deep` proud of z = 0"""
    try: import bpy
    except ImportError: return [], []
    if not hasattr(bpy.data, 'curves'): return [], []
    try:
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = text; cu.size = size; cu.extrude = deep / 2; cu.resolution_u = 2; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; o = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(dg).to_mesh(); V = [(v.co.x, v.co.y, v.co.z + deep / 2) for v in me.vertices]; F = [list(p.vertices) for p in me.polygons]
        bpy.data.objects.remove(o, do_unlink=True); bpy.data.curves.remove(cu); return V, F
    except Exception: return [], []


def make_march_calendar(prefix, x, y, z, *, w=.32, h=.46, wall=2.10, day=13):
    """"a calendar he stopped updating in March", on a wall that faces -x: the picture page over the month's page on one wire binding, a
    nail through its hole, the days struck off as far as `day` and then not, the page's free corner curling. All but the curl, the
    binding and the nail lies behind x = wall - 0.0145 (the game's own picture of it lies there)"""
    f = lambda u, q, p: (wall - p, y - u, z + q); S = Solid(lambda p: f(*p)); tan = (.95, .94, .90, 1); hh = h / 2
    S.box((0, h / 4, .0045), (w, hh - .010, .0070), tan, .001); S.box((0, h / 4 + .002, .0090), (w - .030, hh - .040, .0030), (.46, .60, .70, 1))
    hill = [(-.145, -.092), (.145, -.092), (.145, -.020), (.09, .018), (.05, -.004), (.0, .040), (-.05, .008), (-.10, .030), (-.145, -.012)]; S.prism([(a * (w - .03) / .29, b * (hh - .04) / .19 + h / 4) for a, b in hill], .0102, .0122, (.38, .48, .40, 1)); S.lathe((.085 * w / .32, h / 4 + .052, .0102), [(0, 0), (.018, 0), (.016, .0024), (0, .0026)], (.92, .82, .56, 1), 16)
    def lift(u, q): e = 1 - (abs(u - w / 2) + abs(q + h / 2)) / .15; e2 = 1 - (abs(u + w / 2) + abs(q + h / 2)) / .08; return .0060 + (.055 * e ** 1.6 if e > 0 else 0) + (.012 * e2 ** 1.5 if e2 > 0 else 0)
    S.sheet([[(-w / 2 + w * i / 18, -h / 2 + (hh - .010) * j / 14, lift(-w / 2 + w * i / 18, -h / 2 + (hh - .010) * j / 14)) for j in range(15)] for i in range(19)], .0022, tan)
    for k in (1, 2): S.box((-.002 * k, -h / 4 - .004 - .002 * k, .0040 - .0012 * k), (w - .004, hh - .012, .0010), _tint(tan, .93))
    S.emit(prefix + '_Pages'); G = Solid(lambda p: f(*p)); V, F = _letters('MARCH', .034, .0026)
    if V: G.add([(a, b - .034, c + .0070) for a, b, c in V], F, (.30, .30, .34, 1))
    cw, ch = (w - .036) / 7, (hh - .078) / 5; gx, gy = -w / 2 + .018, -.060
    up = lambda u, q: lift(u, q) - .0060; grey = (.52, .50, .46, 1)
    for i in range(8): G.tube([(gx + i * cw, gy - 5 * ch * t / 10, .0078 + up(gx + i * cw, gy - 5 * ch * t / 10)) for t in range(11)], .0015, grey, 4)
    for j in range(6): G.tube([(gx + 7 * cw * t / 14, gy - j * ch, .0078 + up(gx + 7 * cw * t / 14, gy - j * ch)) for t in range(15)], .0015, grey, 4)
    for d in range(31):
        c, r = gx + (d % 7 + .5) * cw, gy - (d // 7 + .5) * ch; G.box((c - cw * .28, r + ch * .27, .0078 + up(c - cw * .28, r + ch * .27)), (.0055, .0075, .0022), (.36, .36, .40, 1))
        if d < day:
            for sg in (-1, 1): G.box((c + .002, r - .002, .0086), (cw * .62, .0032, .0024), (.66, .24, .22, 1), 0, sg * .72)
    G.emit(prefix + '_Grid'); B = Solid(lambda p: f(*p))
    for i in range(17): u = -w / 2 + .02 + (w - .04) * i / 16; B.ring((u, 0, .008), .0085, .0022, IRON, 10, 5, 'X')
    B.lathe((0, h / 2 - .012, .004), [(0, 0), (.0035, 0), (.0035, .014), (.0070, .014), (.0070, .017), (0, .018)], IRON, 10); B.emit(prefix + '_Binding')


def make_dresser_mirror(prefix, x, y, z, *, w=.62, h=.80, bar=.052, deep=.066, col=WALNUT, glass=.0305, reflect=None):
    """a framed mirror over the dresser on a wall that faces +y (x, z its middle, y the wall's face): a moulded frame, two posts down
    to the dresser's back, the glass `glass` proud of the wall"""
    S = Solid(lambda p: (x + p[0], y + p[2], z + p[1])); prof = ((0, 0), (0, deep * .7), (.010, deep), (.026, deep * .92), (.034, deep * .76), (bar, deep * .72), (bar, 0))
    for a, b, n in (((-w / 2, h / 2), (w / 2, h / 2), (0, -1)), ((w / 2, -h / 2), (-w / 2, -h / 2), (0, 1)), ((w / 2, h / 2), (w / 2, -h / 2), (-1, 0)), ((-w / 2, -h / 2), (-w / 2, h / 2), (1, 0))):
        d = _unit((b[0] - a[0], b[1] - a[1], 0)); V = [(e[0] + n[0] * p + sg * d[0] * p, e[1] + n[1] * p + sg * d[1] * p, q) for e, sg in ((a, 1), (b, -1)) for p, q in prof]; m = len(prof); S.add(V, [list(range(m))[::-1], list(range(m, 2 * m))] + [[i, (i + 1) % m, m + (i + 1) % m, m + i] for i in range(m)], col)
    for sx in (-1, 1): S.box((sx * (w / 2 - .035), -h / 2 - .09, .014), (.055, .22, .026), col, .004)
    S.prism([(-w * .34, h / 2 - .006), (w * .34, h / 2 - .006), (w * .26, h / 2 + .022), (w * .10, h / 2 + .046), (0, h / 2 + .052), (-w * .10, h / 2 + .046), (-w * .26, h / 2 + .022)], .004, deep * .72, col); S.emit(prefix + '_Frame')
    G = Solid(); G.box((x, y + glass / 2 + .002, z), (w - 2 * bar + .012, glass - .004, h - 2 * bar + .012), (.74, .79, .84, 1)); iw, ih = w - 2 * bar, h - 2 * bar
    for sx in (-1, 1): G.box((x + sx * (iw / 2 - .030), y + glass + .0006, z), (.0045, .0012, ih - .056), (.52, .58, .64, 1))
    for sz in (-1, 1): G.box((x, y + glass + .0006, z + sz * (ih / 2 - .030)), (iw - .056, .0012, .0045), (.52, .58, .64, 1))
    if reflect:                                                  # what it gives back of the room, as a breath of relief: the same in every angle
        def flat(poly, c, d=.0009): m = len(poly); G.add([(x + u, y + glass + e, z + q) for e in (0, d) for u, q in poly], [list(range(m))[::-1], list(range(m, 2 * m))] + [[i, (i + 1) % m, m + (i + 1) % m, m + i] for i in range(m)], c)
        reflect(flat, iw - .066, ih - .066)
    rng = random.Random(3)                                       # the silvering gone in spots, thick at the foot and the corners, thinner up the glass
    for k in range(46):
        t = rng.random(); u, q = (rng.uniform(-.46, .46) * iw, -ih / 2 + ih * .30 * t * t + .012) if k % 3 else (rng.choice((-1, 1)) * iw * (.47 - .16 * t * t), rng.uniform(-.40, .30) * ih); r = .003 + .008 * rng.random() ** 2
        G.add([(x + u + r * (1 + .4 * math.sin(3 * a_ + k)) * math.cos(a_), y + glass + d, z + q + r * (1 + .4 * math.sin(2 * a_ + k)) * math.sin(a_)) for d in (0, .0011) for a_ in [2 * math.pi * i / 8 for i in range(8)]], [list(range(8))[::-1], list(range(8, 16))] + [[i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i] for i in range(8)], (.44, .46, .46, 1))
    G.emit(prefix + '_Glass')


def reflect_window(flat, w, h):
    """in his mirror: the window across the room between its curtains, the rod, the line of the ceiling, the bed's near edge"""
    a, b = w / 2, h / 2; q = lambda u0, u1, z0, z1, c, d=.0009: flat([(u0 * a, z0 * b), (u1 * a, z0 * b), (u1 * a, z1 * b), (u0 * a, z1 * b)], c, d)
    pale, cur, trim, wall = (.86, .89, .92, 1), (.80, .77, .68, 1), (.90, .90, .88, 1), (.66, .70, .73, 1)
    q(-1, 1, .80, 1, (.62, .66, .70, 1), .0006); q(-1, 1, .765, .795, trim); q(-.70, .70, .585, .610, (.42, .44, .48, 1)); q(-.28, .30, -.30, .54, pale, .0006); q(-.32, -.28, -.34, .56, trim); q(.30, .34, -.34, .56, trim); q(-.30, .32, .08, .125, trim); q(-.38, .40, -.40, -.335, trim)
    for s_, us in ((-1, (-.66, -.585, -.51, -.435, -.36)), (1, (.36, .435, .51, .585, .66))):
        for i in range(4): t0, t1 = us[i], us[i + 1]; g = .020 if s_ < 0 else 0; flat([(t0 * a, -.52 * b), ((t1 - .022) * a, -.52 * b), ((t1 - .022) * a, .575 * b), (t0 * a, .575 * b)], cur, .0009 + .0003 * (i % 2))
    for i in range(1, 7): u = -1 + 2 * i / 7.0 + .04 * math.sin(i * 2.3); q(u, u + .010, -.62, .755, wall, .0006) if abs(u) > .70 else None
    flat([(-a, -.98 * b), (-.02 * a, -.98 * b), (-.10 * a, -.60 * b), (-a, -.52 * b)], (.88, .89, .91, 1), .0008); flat([(-.75 * a, -.66 * b), (-.12 * a, -.74 * b), (-.16 * a, -.61 * b), (-.60 * a, -.50 * b)], (.52, .58, .66, 1), .0012); q(.35, .95, -.98, -.70, (.70, .58, .46, 1), .0008); q(.40, .90, -.72, -.665, (.78, .66, .52, 1), .0011)


def stripe(name, axis, pitch, share, tint, wide=0):
    """weave a stripe into a cloth that is already there: every face whose middle falls in the first `share` of each `pitch` along `axis`"""
    import bpy
    o = bpy.data.objects.get(name)
    if o is None or not hasattr(o.data, 'vertex_colors'): return
    lay = o.data.vertex_colors.active or o.data.vertex_colors[0]
    for p in o.data.polygons:
        if (p.center[axis] / pitch) % 1.0 < share:
            for li in p.loop_indices: c = lay.data[li].color; lay.data[li].color = (min(1, c[0] * tint[0]), min(1, c[1] * tint[1]), min(1, c[2] * tint[2]), 1.0)


def slim(name, ratio):
    """take triangles out of a soft thing nobody looks at from close by"""
    import bpy
    o = bpy.data.objects.get(name)
    if o is None: return
    m = o.modifiers.new('slim', 'DECIMATE'); m.ratio = ratio; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me


def make_laundry_basket(name, x, y, yaw=0.0, *, w=.52, d=.36, h=.30, col=(0.80, 0.84, 0.88, 1.0)):
    """a plastic laundry basket: a rolled rim with two grips, slotted leaning sides, the washing heaped in it"""
    S = Solid(frame_yaw(x, y, yaw)); q = lambda t, k, z: ((w * k) * _p(t, 40, .35)[0], (d * k) * _p(t, 40, .35)[1], z); kz = lambda z: .42 + .08 * z / h
    def band(z0, z1, t0=.006): S.loft([[q(t, kz(z) - e, z) for t in range(40)] for z, e in ((z0, 0), (z1, 0), (z1, t0 / w), (z0, t0 / w), (z0, 0))][:4] + [[q(t, kz(z0), z0) for t in range(40)]], col, False, (False, False)) if False else S.add([q(t, kz(z) - e, z) for z, e in ((z0, 0), (z1, 0), (z1, .014), (z0, .014)) for t in range(40)], [[r * 40 + t, r * 40 + (t + 1) % 40, ((r + 1) % 4) * 40 + (t + 1) % 40, ((r + 1) % 4) * 40 + t] for r in range(4) for t in range(40)], col)
    S.loft([[q(t, .42, .004) for t in range(40)], [q(t, .42, .014) for t in range(40)]], col, False)
    for z0, z1 in ((.004, .055), (.145, .165), (h - .055, h)): band(z0, z1)
    for t in range(40):
        a, b = q(t, kz(.05) - .007, .05), q(t, kz(h - .05) - .007, h - .05); S.tube([a, b], .0085, col, 5)
    S.tube([q(t % 40, .512, h) for t in range(41)], .012, col, 7)
    for sx in (-1, 1): S.tube([(sx * w * .50, -.07, h), (sx * (w * .50 + .045), -.055, h - .004), (sx * (w * .50 + .045), .055, h - .004), (sx * w * .50, .07, h)], .010, col, 7)
    S.emit(name); C = Solid()
    for p, c, th in (('wash_a', (.34, .42, .56, 1), .008), ('wash_b', (.86, .84, .78, 1), .010), ('wash_c', (.62, .40, .38, 1), .008)): cloth(C, p, th, c, (x, y, 0), yaw)
    C.emit(name + '_Washing')


def make_hanger(S, x, y, z, along, col=(0.30, 0.30, 0.34, 1.0), wood=False):
    """a clothes hanger under a rail: z the rail's middle, the bar 0.17 below; `along` 'X' or 'Y' the way its shoulders run"""
    g = (lambda u, v, q: (x + u, y + v, z + q)) if along == 'X' else (lambda u, v, q: (x + v, y + u, z + q)); r = .011 if wood else .0075; c = OAK if wood else col
    S.tube([g(.0, .018, -.004), g(.0, .013, .018), g(0, -.004, .023), g(0, -.018, .010), g(0, -.016, -.014), g(0, 0, -.034), g(0, 0, -.095)], .0045, IRON, 6)
    for sg in (-1, 1): S.tube([g(0, 0, -.094), g(sg * .08, 0, -.112), g(sg * .205, 0, -.166)], r, c, 7)
    S.tube([g(-.200, 0, -.166), g(.200, 0, -.166)], r * .8, c, 6)


# ── outside ──────────────────────────────────────────────────────────────────
def make_yard_trees(prefix, info, side, *, ground, seed=11):
    """what grows behind the house: a live oak in the yard, a crape myrtle, pecans over the fence, the neighbours' trees (Andy, 2026-12-24:
    no palms, a Texas subdivision hasn't many)"""
    from .deep_out import Shape, make_live_oak, make_crape_myrtle
    P = info['P']; T = Shape(); W = lambda u, v: P(u, v)[:2]
    for i, (u, v, h, d) in enumerate(((-6.8, 6.0, 7.0, .5), (12.5, 15.0, 8.5, .5), (-13.5, 14.0, 9.0, 0), (-27, 8, 8, 0), (27, 7, 8, 0), (-30, 14, 9, 0), (31, 14, 9, 0), (9, 34, 10, 0), (-9, 34, 11, 0), (29, 34, 10, 0), (-29, 34, 10, 0))): make_live_oak('', *W(u, v), h, z0=ground, seed=seed * 7 + i, detail=d, S=T)
    make_crape_myrtle('', *W(7.6, 6.6), 4.0, z0=ground, seed=seed + 4, detail=.5, S=T); 
    for i, (u, v, h, sp) in enumerate(((4.6, 14.6, 11.0, 6.4), (-4.4, 27.5, 11.5, 7.0))): make_live_oak('', *W(u, v), h, spread=sp, z0=ground, seed=seed * 5 + i, detail=.5 if i == 0 else 0, S=T)
    T.emit(prefix + '_Trees')


def make_yard_things(prefix, info, *, ground, patio=True):
    """what the back yard holds, the same things the kitchen's door looks out on (ramos_kitchen.build_outside): the clothesline with
    towels, the lemon tree in its pot, a white chair; and a bed along the fence, a hose, a birdbath, a shed in the corner"""
    from .deep_out import Shape, make_shrub_bed
    P = info['P']; S = Solid(lambda p: P(p[0], p[1], p[2])); steel, white = (.62, .62, .60, 1), (.93, .93, .91, 1)
    a, b, v = 1.6, 7.0, 5.6                                                                                     # the clothesline, along the house
    for u in (a, b): S.tube([(u, v, 0), (u, v, 2.05)], .045, steel, 8); S.tube([(u, v - .62, 1.98), (u, v + .62, 1.98)], .035, steel, 8); S.tube([(u, v - .40, 1.98), (u, v, 1.62), (u, v + .40, 1.98)], .022, steel, 6)
    from .geometry import catenary
    for k in range(3): S.tube(catenary((a, v - .5 + .5 * k, 1.99), (b, v - .5 + .5 * k, 1.99), .09, 10), .018, white, 5)
    for u, k, w, h, c in ((2.35, 0, .72, 1.05, white), (3.25, 0, .55, .80, (.74, .24, .22, 1)), (4.3, 1, .95, 1.20, (.66, .74, .82, 1)), (5.5, 1, .60, .85, (.90, .80, .46, 1)), (5.0, 2, 1.1, 1.25, white)):
        vv = v - .5 + .5 * k; S.sheet([[(u - w / 2 + w * i / 14, vv + .035 * math.sin(i * 1.5 + u * 3) * (.25 + j / 9), 1.94 - h * j / 9 - .012 * abs(math.sin(i * .9))) for j in range(10)] for i in range(15)], .014, c)
        for i in (.06, .94): S.box((u - w / 2 + w * i, vv, 1.95), (.022, .030, .09), OAK)
    S.lathe((-2.0, 3.9, 0), [(.20, 0), (.26, .30), (.30, .34), (.30, .40), (.26, .40), (.24, .34), (0, .33)], (.70, .40, .26, 1), 14); S.tube([(-2.0, 3.9, .3), (-1.97, 3.92, .8), (-2.02, 3.88, 1.25)], .035, (.44, .36, .26, 1), 7)
    rng = random.Random(4)
    for k in range(13):
        t, f, r = rng.uniform(0, 6.28), rng.uniform(-.4, .9), rng.uniform(.17, .28); c = (-2.0 + .36 * math.cos(t) * math.cos(f), 3.9 + .36 * math.sin(t) * math.cos(f), 1.52 + .34 * math.sin(f))
        R = [[(c[0] + r * math.cos(p) * math.cos(q) * (1 + .18 * math.sin(3 * p + k)), c[1] + r * math.cos(p) * math.sin(q), c[2] + r * .85 * math.sin(p) * (1 + .12 * math.cos(2 * q))) for q in [i * math.pi / 4 for i in range(8)]] for p in (-1.2, -.6, 0, .6, 1.2)]; S.loft(R, _tint((.28, .44, .24, 1), .8 + .4 * rng.random()), False)
    for k in range(7): t = k * 2.4; S.lathe((-2.0 + .50 * math.cos(t), 3.9 + .50 * math.sin(t), 1.25 + .09 * (k % 5)), [(0, 0), (.040, .02), (.044, .05), (.030, .085), (0, .10)], (.95, .84, .28, 1), 8)
    for cu, cv, yaw in ((-.5, 3.0, .5), (.9, 3.2, -.4)):                                                              # two moulded chairs
        f = frame_yaw(cu, cv, yaw); g = lambda p, f=f: f(p); C = []
        S.box(f((0, 0, .42)), (.50, .48, .035), white, .01, yaw); S.box(f((0, -.25, .70)), (.50, .035, .56), white, .01, yaw)
        for sx in (-1, 1):
            S.box(f((sx * .27, 0, .63)), (.055, .50, .03), white, .008, yaw)
            for sv in (-1, 1): S.tube([f((sx * .23, sv * .20, .42)), f((sx * .27, sv * .25, 0))], .026, white, 6)
            S.tube([f((sx * .27, .22, .63)), f((sx * .27, .24, .40))], .022, white, 6)
    S.lathe((-4.6, 6.4, 0), [(.20, 0), (.20, .06), (.09, .14), (.07, .55), (.12, .66), (.34, .74), (.36, .80), (.32, .80), (.10, .73), (0, .73)], (.74, .72, .68, 1), 16)
    S.box((8.9, 7.7, 1.02), (2.3, 1.7, 2.04), (.66, .58, .48, 1)); S.prism([(-1.35, 2.02), (1.35, 2.02), (0, 2.86)], 6.7, 8.7, (.44, .40, .38, 1), 'Y', (8.9, 0, 0)); S.box((8.9, 6.835, .98), (1.0, .05, 1.80), (.76, .70, .60, 1), .01)
    for k in range(8): S.box((7.80 + .315 * k, 6.842, 1.02), (.022, .02, 2.0), (.52, .45, .37, 1))
    for z in (.45, 1.45): S.box((8.9, 6.80, z), (.98, .03, .12), (.60, .52, .42, 1))
    S.tube([(.35 + (.62 + .02 * k) * math.cos(k * .5) * .5, 4.4 + (.62 + .02 * k) * math.sin(k * .5) * .5, .03 + .002 * k) for k in range(38)] + [(1.4, 4.0, .03), (2.0, 3.4, .03), (2.3, 2.5, .03)], .020, (.34, .52, .34, 1), 5)
    for k in range(5): u, w = -3.4 + 1.25 * k, 7.2 + .12 * math.sin(k * 2.0); S.box((u, w, .03), (.62, .46, .06), (.76, .72, .66, 1), .02, .3 * math.sin(k * 3.1))
    S.emit(prefix + '_Yard_Things'); T = Shape(); q = lambda u, v: P(u, v)[:2]; d = (q(0, -1)[0] - q(0, 0)[0], q(0, -1)[1] - q(0, 0)[1])
    make_shrub_bed('', q(-1.2, 8.85), q(7.2, 8.85), depth=.9, z0=ground, seed=5, out=d, S=T, tall=.8, detail=0); T.emit(prefix + '_Beds')


# ── what only Graciela's room has ────────────────────────────────────────────
GOLD, IVORY, SKIN, NIGHT = (0.78, 0.62, 0.28, 1.0), (0.90, 0.86, 0.76, 1.0), (0.74, 0.56, 0.44, 1.0), (0.20, 0.42, 0.42, 1.0)


def _plate(S, y0):
    """cutters of flat shapes for a picture in relief: the picture lies in x, z, its face toward +y from y0"""
    def cut(poly, d0, d1, c, k=.93):
        n = len(poly); mu, mz = sum(p[0] for p in poly) / n, sum(p[1] for p in poly) / n
        S.add([(p[0], y0 + d0, p[1]) for p in poly] + [(mu + (p[0] - mu) * k, y0 + d1, mz + (p[1] - mz) * k) for p in poly], [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], c)
    o = lambda cu, cz, a, e, n=18, t0=0.0: [(cu + a * math.cos(t0 + 2 * math.pi * i / n), cz + e * math.sin(t0 + 2 * math.pi * i / n)) for i in range(n)]
    return cut, o


def _bust(cut, o, u, f, k, kind, tone, rng):
    """one sitter, head and shoulders: u the middle, f the picture's foot, k the height of the head"""
    hair = rng.choice(((.24, .20, .18, 1), (.34, .26, .20, 1), (.62, .60, .58, 1))); coat = rng.choice(((.36, .34, .38, 1), (.50, .42, .40, 1), (.66, .62, .56, 1))); c = f + 1.62 * k; w = 1.15 * k
    cut([(u - w, f), (u + w, f), (u + w * .92, f + .52 * k), (u + .42 * k, f + .84 * k), (u + .20 * k, f + .92 * k), (u - .20 * k, f + .92 * k), (u - .42 * k, f + .84 * k), (u - w * .92, f + .52 * k)], .0014, .0030, coat); cut([(u - .17 * k, f + .80 * k), (u + .17 * k, f + .80 * k), (u + .16 * k, f + 1.20 * k), (u - .16 * k, f + 1.20 * k)], .0020, .0034, SKIN)
    if kind == 'woman': cut(o(u, c - .06 * k, .50 * k, .64 * k, 20), .0018, .0032, hair)
    elif kind == 'veil': cut([(u - .58 * k, f + .60 * k), (u + .58 * k, f + .60 * k), (u + .56 * k, c + .10 * k), (u + .34 * k, c + .58 * k), (u, c + .72 * k), (u - .34 * k, c + .58 * k), (u - .56 * k, c + .10 * k)], .0018, .0032, (.92, .90, .86, 1))
    else: cut(o(u, c + .14 * k, .41 * k, .48 * k, 18), .0018, .0032, hair)
    cut(o(u, c, .33 * k, .45 * k, 18), .0028, .0044, SKIN)
    if kind == 'man': cut([(u - .10 * k, f + .30 * k), (u + .10 * k, f + .30 * k), (u + .16 * k, f + .86 * k), (u - .16 * k, f + .86 * k)], .0028, .0038, (.92, .92, .90, 1)); cut([(u - .05 * k, f + .30 * k), (u + .05 * k, f + .30 * k), (u + .035 * k, f + .80 * k), (u - .035 * k, f + .80 * k)], .0034, .0046, (.24, .22, .24, 1))
    for sg in (-1, 1): cut(o(u + sg * .13 * k, c + .04 * k, .05 * k, .028 * k, 6), .0040, .0052, (.22, .18, .18, 1))
    cut([(u - .12 * k, c - .20 * k), (u + .12 * k, c - .20 * k), (u + .07 * k, c - .26 * k), (u - .07 * k, c - .26 * k)], .0040, .0050, _tint(SKIN, .7))


def portrait(S, w, h, kind, seed, y0=0.0, mat=.012):
    """an old family photograph in low relief, w x h, its middle at 0, 0, its back at y0 and its face toward +y"""
    rng = random.Random(seed * 17 + 3); cut, o = _plate(S, y0); a, b = w / 2, h / 2; S.box((0, y0 + .0008, 0), (w, .0016, h), PAPER); a -= mat; b -= mat; S.box((0, y0 + .0016, 0), (2 * a, .0012, 2 * b), (.66, .62, .56, 1))
    if kind in ('woman', 'man', 'veil'): _bust(cut, o, 0, -b, min(b * .72, a * .82), kind, 0, rng)
    elif kind == 'couple': k = min(b * .62, a * .52); _bust(cut, o, a * .40, -b, k, 'man', 0, rng); _bust(cut, o, -a * .38, -b, k * .94, 'veil', 0, rng)
    elif kind == 'child': _bust(cut, o, 0, -b, min(b * .80, a * .86) * .9, 'man', 0, rng)
    elif kind == 'family':
        k = min(b * .44, a * .34)
        for u, q, kd in ((-.62, .40, 'man'), (0, .50, 'woman'), (.62, .36, 'man')): _bust(cut, o, u * a, -b + q * b, k, kd, 0, rng)
        for u, kd in ((-.36, 'man'), (.34, 'woman')): _bust(cut, o, u * a, -b, k * .92, kd, 0, rng)
        cut([(-a, -b), (a, -b), (a, -b + .05 * b), (-a, -b + .05 * b)], .0014, .0056, (.40, .36, .34, 1))
    else:                                                        # a house with a palm: the place they come from
        cut([(-a, -b), (a, -b), (a, -.42 * b), (-a, -.30 * b)], .0014, .0026, (.52, .50, .40, 1)); cut([(-.62 * a, -.40 * b), (.40 * a, -.44 * b), (.40 * a, .16 * b), (-.62 * a, .16 * b)], .0022, .0036, (.82, .76, .66, 1), .98); cut([(-.74 * a, .14 * b), (.52 * a, .14 * b), (.30 * a, .46 * b), (-.52 * a, .46 * b)], .0028, .0044, (.56, .38, .30, 1))
        cut([(-.22 * a, -.41 * b), (.02 * a, -.42 * b), (.02 * a, -.02 * b), (-.22 * a, -.02 * b)], .0034, .0044, (.34, .28, .24, 1)); cut([(.70 * a, -.44 * b), (.76 * a, -.44 * b), (.74 * a, .50 * b), (.69 * a, .50 * b)], .0022, .0036, (.40, .34, .28, 1))
        for t in range(7): e = t * .9 - .1; cut([(.71 * a, .50 * b), (.71 * a + .26 * a * math.cos(e), .52 * b + .24 * b * math.sin(e) + .04 * b), (.71 * a + .30 * a * math.cos(e + .16), .48 * b + .22 * b * math.sin(e + .16))], .0030, .0044, (.36, .42, .30, 1))


def frame_on(xf, name, w, h, kind, *, bar=.024, deep=.020, col=WALNUT, seed=1, back=0.0, foot=False, fancy=False, mat=.010, relief=True):
    """a framed photograph in the local frame xf (x across, y out toward who looks, z up, 0 the picture's middle). Its picture lies
    from `back` to back + 7 mm; the moulding stands `deep` proud. foot = a strut behind, for a frame that stands on a chest"""
    S = Solid(xf); prof = ((0, 0), (0, deep * .62), (bar * .22, deep), (bar * .60, deep * .86), (bar * .78, deep * .56), (bar, deep * .52), (bar, 0)); W, H = w + 2 * bar - .006, h + 2 * bar - .006; m = len(prof)
    for a, b, n in (((-W / 2, H / 2), (W / 2, H / 2), (0, -1)), ((W / 2, -H / 2), (-W / 2, -H / 2), (0, 1)), ((W / 2, H / 2), (W / 2, -H / 2), (-1, 0)), ((-W / 2, -H / 2), (-W / 2, H / 2), (1, 0))):
        d = _unit((b[0] - a[0], b[1] - a[1], 0)); S.add([(e[0] + n[0] * p + s * d[0] * p, back + q, e[1] + n[1] * p + s * d[1] * p) for e, s in ((a, 1), (b, -1)) for p, q in prof], [list(range(m))[::-1], list(range(m, 2 * m))] + [[i, (i + 1) % m, m + (i + 1) % m, m + i] for i in range(m)], col)
    S.box((0, back + .001, 0), (W - .01, .002, H - .01), _tint(col, .6))
    if fancy:
        for sx in (-1, 1):
            for sz in (-1, 1): S.lathe((sx * (W / 2 - bar * .5), back + deep * .8, sz * (H / 2 - bar * .5)), [(0, 0), (bar * .60, 0), (bar * .60, deep * .20), (bar * .30, deep * .42), (0, deep * .46)], _tint(col, 1.12), 8, 'Y')
        S.lathe((0, back + deep * .6, H / 2 - bar * .2), [(0, 0), (bar * .8, 0), (bar * .75, deep * .3), (bar * .3, deep * .6), (0, deep * .62)], _tint(col, 1.12), 10, 'Y')
    if foot: S.add([(-.022, back, H * .30), (.022, back, H * .30), (.030, back - H * .42, -H / 2), (-.030, back - H * .42, -H / 2), (-.022, back, H * .30 - .012), (.022, back, H * .30 - .012), (.030, back - H * .42 + .012, -H / 2), (-.030, back - H * .42 + .012, -H / 2)], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], _tint(col, .7))
    S.emit(name + '_Frame')
    if relief: P = Solid(xf); portrait(P, w, h, kind, seed, back + .002, mat); P.emit(name + '_Portrait')


def make_guadalupe(prefix, xf, *, w=.36, h=.54, top=.040):
    """the framed Virgin of Guadalupe, on a wall (xf: x across, y out, z up, 0 the middle of the picture on the wall's face), in
    relief: the points of light round her, the mantle with its stars falling in folds, the head bent to one side, the hands
    joined, the horned moon and the angel under it. Nothing of the picture stands more than `top` off the wall"""
    S = Solid(xf); a, b = w / 2 + .070, h / 2 + .070; prof = ((0, 0), (0, .030), (.014, .052), (.030, .050), (.044, .036), (.058, .046), (.072, .030), (.076, 0)); m = len(prof)
    for p, q, n in (((-a, b), (a, b), (0, -1)), ((a, -b), (-a, -b), (0, 1)), ((a, b), (a, -b), (-1, 0)), ((-a, -b), (-a, b), (1, 0))):
        d = _unit((q[0] - p[0], q[1] - p[1], 0)); S.add([(e[0] + n[0] * u + s * d[0] * u, v, e[1] + n[1] * u + s * d[1] * u) for e, s in ((p, 1), (q, -1)) for u, v in prof], [list(range(m))[::-1], list(range(m, 2 * m))] + [[i, (i + 1) % m, m + (i + 1) % m, m + i] for i in range(m)], GOLD)
    n = 16
    for k in range(n):
        for s in (-1, 1): u = -a + .05 + (2 * a - .10) * k / (n - 1); S.lathe((u, .046, s * (b - .052)), [(0, 0), (.0075, 0), (.005, .005), (0, .006)], _tint(GOLD, 1.15), 7, 'Y')
    for k in range(22):
        for s in (-1, 1): q = -b + .05 + (2 * b - .10) * k / 21; S.lathe((s * (a - .052), .046, q), [(0, 0), (.0075, 0), (.005, .005), (0, .006)], _tint(GOLD, 1.15), 7, 'Y')
    for sx in (-1, 1):
        for sz in (-1, 1): S.lathe((sx * (a - .034), .040, sz * (b - .034)), [(0, 0), (.036, 0), (.034, .010), (.016, .018), (0, .020)], _tint(GOLD, 1.1), 12, 'Y')
    S.emit(prefix + '_Frame'); S = Solid(xf); cut, o = _plate(S, 0.0); S.box((0, .003, 0), (w + .02, .006, h + .02), (.86, .74, .56, 1)); cz = .012
    for k in range(36):                                          # the light: long points and short ones by turns
        t = 2 * math.pi * (k + .5) / 36; L = .052 if k % 2 else .034; e = (.092 * math.cos(t), cz + .182 * math.sin(t)); q = _unit((math.cos(t) * 1.4, math.sin(t), 0)); s_ = (-q[1] * .0075, q[0] * .0075); cut([(e[0] + s_[0], e[1] + s_[1]), (e[0] - s_[0], e[1] - s_[1]), (e[0] + q[0] * L, e[1] + q[1] * L)], .005, .013, GOLD)
    cut(o(0, cz, .100, .190, 36), .005, .014, (.92, .78, .44, 1), .96)
    R, m_, z0, z1 = [], 28, -.152, .186                           # the mantle: a height for every point of her outline
    def half(z): return .066 * (1 - ((z + .02) / .215) ** 4 * .10) * min(1.0, ((z1 + .003 - z) / .050) ** .5) * (.74 + .26 * _smooth((z1 - z) / .15)) * (1 - .26 * _smooth((-.02 - z) / .14))
    for i in range(41):
        z = z0 + (z1 - z0) * i / 40; hw = max(.004, half(z)); r = []
        for j in range(m_ + 1):
            t = -1 + 2 * j / m_; u = hw * t + .006 * math.sin((z + .1) * 9); body = max(0.0, 1 - t * t) ** .5; op = _smooth((.62 - abs(t)) / .10) * _smooth((.105 - z) / .03); face = _smooth((.50 - abs(t)) / .14) * _smooth((z - .112) / .012) * _smooth((.172 - z) / .010)
            y = .013 + .0175 * body + .0024 * math.sin(t * 15 + z * 30) * (1 - op) * body - .0052 * op + .0020 * op * math.sin(t * 34 + 2 * math.sin(z * 26)) - .0048 * face; r.append((u, min(top - .004, y), z))
        R.append(r)
    rob, man = (.82, .56, .50, 1), NIGHT; bk = [[(p[0], .012, p[2]) for p in r] for r in R]; V = [p for r in R for p in r] + [p for r in bk for p in r]; N = (m_ + 1) * 41; F, C = [], []
    for i in range(40):
        for j in range(m_): q = [i * (m_ + 1) + j, i * (m_ + 1) + j + 1, (i + 1) * (m_ + 1) + j + 1, (i + 1) * (m_ + 1) + j]; t = -1 + 2 * (j + .5) / m_; z = z0 + (z1 - z0) * (i + .5) / 40; F.append(q); C.append(rob if abs(t) < .58 and z < .098 else man); F.append([c + N for c in q[::-1]]); C.append(man)
    rim = [j for j in range(m_ + 1)] + [i * (m_ + 1) + m_ for i in range(1, 41)] + [40 * (m_ + 1) + j for j in range(m_ - 1, -1, -1)] + [i * (m_ + 1) for i in range(39, 0, -1)]
    for p, q in zip(rim, rim[1:] + rim[:1]): F.append([p, p + N, q + N, q]); C.append(man)
    S.add(V, F, C, True)
    S.loft([[(.006 + .019 * e * math.cos(t) + .004 * math.sin(t) * e, .0205 + d, .142 + .0255 * e * math.sin(t)) for t in [2 * math.pi * i / 16 for i in range(16)]] for e, d in ((1.0, 0), (.96, .008), (.78, .0135), (.40, .0162))], SKIN)      # her face, looking down to her right
    for sg in (-1, 1): cut(o(.006 + sg * .0075, .1445, .0036, .0011, 8), .0345, .0368, _tint(SKIN, .55))
    cut([(.0035, .147), (.0085, .147), (.0095, .1345), (.0025, .1345)], .0345, .0385, SKIN); cut([(.0005, .1300), (.0115, .1300), (.0085, .1268), (.0035, .1268)], .0345, .0370, _tint(SKIN, .66))
    for sg in (-1, 1): S.limb([(sg * .046, .024, .040), (sg * .026, .031, .046), (sg * .005, .0345, .066)], [(.012, .007), (.010, .006), (.007, .005)], rob, 8, (0, 1, 0)); S.limb([(sg * .0045, .034, .056), (sg * .0036, .0355, .072), (sg * .0016, .0355, .088)], [(.0050, .0040), (.0044, .0036), (.0018, .0018)], SKIN, 7, (0, 1, 0))
    S.limb([(0, .031, .040), (.0, .0325, .036), (0, .0325, .030)], [(.020, .004), (.021, .005), (.019, .004)], (.24, .20, .22, 1), 8, (0, 1, 0))                         # the black sash
    for k in range(22): z = -.13 + .0135 * k; sg = 1 if k % 2 else -1; hw = half(z); u = sg * hw * (.76 + .10 * math.sin(k * 1.7)) + .006 * math.sin((z + .1) * 9); S.lathe((u, .0245 - .004 * (k % 3 == 0), z), [(0, 0), (.0036, .001), (.0012, .0036), (0, .004)], (.94, .82, .46, 1), 5, 'Y') if z < .11 else None
    S.tube([(.070 * math.cos(t), .020 + .004 * math.sin(-t), -.118 + .052 * math.sin(t)) for t in [math.pi + math.pi * k / 14 for k in range(15)]], .0075, (.30, .28, .32, 1), 7)                                      # the moon, its horns up
    S.lathe((0, .012, -.196), [(0, 0), (.0135, .004), (.0150, .012), (.0100, .020), (0, .023)], SKIN, 12, 'Y'); cut(o(0, -.190, .0165, .0150, 12), .010, .020, (.28, .20, .16, 1))                                         # the angel under it, his arms up, his wings out
    for sg in (-1, 1):
        S.limb([(sg * .012, .018, -.208), (sg * .034, .022, -.202), (sg * .040, .022, -.176)], [(.0070, .0060), (.0058, .0050), (.0044, .0040)], (.80, .36, .32, 1), 7, (0, 1, 0))
        for k in range(4): cut([(sg * .020, -.214 - .002 * k), (sg * (.080 - .008 * k), -.186 - .011 * k), (sg * (.078 - .010 * k), -.196 - .011 * k), (sg * .022, -.224 - .002 * k)][::sg], .008, .0135 + .0025 * k, (NIGHT, IVORY, (.80, .36, .32, 1))[k % 3])
    cut([(-.030, -.262), (.030, -.262), (.022, -.206), (-.022, -.206)], .008, .017, (.80, .36, .32, 1)); S.emit(prefix + '_Virgin')


def make_sacred_heart(prefix, xf, *, w=.28, h=.38):
    """the Sacred Heart by the door, framed, in relief: rays, the heart with its band of thorns, the flame and the cross above"""
    frame_on(xf, prefix, w, h, 'x', bar=.040, deep=.040, col=WALNUT, relief=False); S = Solid(xf); cut, o = _plate(S, 0.0); S.box((0, .005, 0), (w, .006, h), (.60, .24, .24, 1))
    for k in range(20): t = 2 * math.pi * k / 20; c, s = math.cos(t), math.sin(t); r1 = .125 if k % 2 else .095; cut([(.050 * c - .007 * s, .050 * s + .007 * c), (.050 * c + .007 * s, .050 * s - .007 * c), (r1 * c, 1.25 * r1 * s)], .007, .012, GOLD)
    H = []
    for k in range(28): t = 2 * math.pi * k / 28; H.append((.0044 * 16 * math.sin(t) ** 3, .0044 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) - .012))
    S.loft([[(p[0] * e, y, (p[1] + .012) * e - .012) for p in H] for e, y in ((1.0, .008), (1.0, .018), (.90, .028), (.62, .036), (.25, .040))], (.80, .28, .26, 1))
    P = [(.068 * math.cos(t), .034 + .006 * math.cos(2 * t), -.004 + .014 * math.sin(t)) for t in [math.pi + math.pi * k / 14 for k in range(15)]]; S.tube(P, .0045, (.42, .30, .20, 1), 6)
    for k in range(1, 14): p = P[k]; sg = 1 if k % 2 else -1; S.tube([p, (p[0] + .004 * sg, p[1] + .007, p[2] + .010 * sg)], .0022, (.42, .30, .20, 1), 4)
    for u, k in ((-.018, .8), (0, 1.15), (.018, .85)): S.loft([[(u + .010 * k * r * math.cos(t), .018 + .009 * r * math.sin(t), .044 + q * k) for t in [2 * math.pi * i / 8 for i in range(8)]] for r, q in ((.6, 0), (1.0, .012), (.7, .028), (.12, .046))], (.94, .66, .30, 1))
    S.box((0, .020, .118), (.0085, .010, .066), (.40, .28, .18, 1), .002); S.box((0, .020, .130), (.036, .010, .0085), (.40, .28, .18, 1), .002); S.emit(prefix + '_Relief')


def crucifix(S, xf, h, *, wood=WALNUT, metal=IVORY, base=0.0):
    """a crucifix h tall, its foot at 0: x across, y toward who looks. base > 0: it stands on steps that high"""
    K = Solid(xf); t = h * .070; z0 = base; arm = h * .30
    if base:
        for k in range(3): K.box((0, 0, base * (k + .5) / 3), (h * (.42 - .09 * k), h * (.34 - .07 * k), base / 3), wood, .003)
    K.box((0, 0, z0 + h / 2), (t, t * .62, h), wood, .003); K.box((0, 0, z0 + h * .70), (2 * arm, t * .62, t), wood, .003)
    for p in ((0, h), (-arm, h * .70), (arm, h * .70)): K.lathe((p[0], -t * .31, z0 + p[1]), [(0, 0), (t * .85, 0), (t * .85, t * .62), (0, t * .62)], wood, 10, 'Y')
    y = t * .31; b = h * .012 + .0022; q = lambda u, v, z: (u * h, y + v * h, z0 + z * h)                     # the body: arms, chest, hips, the legs drawn together
    for sg in (-1, 1): K.limb([q(sg * .275, .010, .715), q(sg * .16, .020, .700), q(sg * .055, .026, .668)], [(b * .8, b * .8), (b, b), (b * 1.5, b * 1.2)], metal, 7, (0, 1, 0)); K.lathe(q(sg * .278, .006, .715), [(0, 0), (b * 1.0, .001), (b * .8, b * 1.4), (0, b * 1.6)], metal, 7, 'Y')
    K.limb([q(0, .024, .690), q(0, .030, .630), q(.006, .026, .540), q(.010, .026, .490)], [(b * 2.4, b * 1.5), (b * 3.0, b * 2.0), (b * 2.1, b * 1.5), (b * 2.6, b * 1.8)], metal, 10, (0, 1, 0)); K.limb([q(.010, .028, .505), q(-.010, .044, .365), q(.0, .026, .215), q(.0, .034, .175)], [(b * 2.7, b * 1.8), (b * 1.9, b * 1.6), (b * 1.2, b * 1.1), (b * 1.2, b * 1.6)], metal, 9, (0, 1, 0))
    K.limb([q(-.032, .028, .520), q(0, .034, .505), q(.044, .028, .488)], [(b * 1.2, b * 2.0), (b * 1.9, b * 2.4), (b * .8, b * 1.4)], _tint(metal, .86), 8, (0, 1, 0)); K.lathe(q(-.014, .030, .715), [(0, 0), (h * .022, h * .008), (h * .028, h * .030), (h * .020, h * .056), (0, h * .066)], metal, 9); K.box((0, y, z0 + h * .90), (h * .12, h * .016, h * .055), _tint(IVORY, .92), .001)
    n = len(S.v); S.v += K.v; S.f += [[i + n for i in f] for f in K.f]; S.c += K.c; S.s += K.s


def veladora(S, x, y, z, *, h=.200, r=.031, col=(.84, .34, .28, 1), burn=.55, flame=True, face=math.pi):
    """a tall church candle in its glass: thick rim, the saint's oval on its front, the wax burnt down inside, a flame"""
    S.lathe((x, y, z), [(0, 0), (r * .93, 0), (r, .006), (r, h - .004), (r * 1.05, h), (r * .92, h), (r * .88, h - .006), (r * .88, h * burn), (r * .30, h * burn - .003), (0, h * burn - .004)], col, 14, 'Z', True); c, s = math.cos(face), math.sin(face)
    for a, b, d, cc in ((.021, .048, .0022, IVORY), (.0145, .036, .0040, GOLD), (.0070, .024, .0066, NIGHT)):
        for q in (1,): n = 12; V = [(x + (r + e) * math.cos(face + a * k * math.cos(t) / r), y + (r + e) * math.sin(face + a * k * math.cos(t) / r), z + h * .46 + b * k * math.sin(t)) for e, k in ((-.002, 1), (d, .92)) for t in [2 * math.pi * i / n for i in range(n)]]; S.add(V, [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], cc)
    S.tube([(x, y, z + h * burn - .004), (x + .001, y, z + h * burn + .014)], .0020, DARK, 5)
    if flame: S.lathe((x, y, z + h * burn + .010), [(0, 0), (.0065, .006), (.0090, .016), (.0060, .034), (.0022, .050), (0, .058)], (1.0, .72, .30, 1), 9, 'Z', True)


def saint(S, x, y, z, yaw, *, h=.25, robe=(.72, .78, .86, 1), cloak=(.42, .52, .66, 1), child=False):
    """a plaster saint on her foot: a robe falling in folds, a cloak over the head and shoulders, hands joined (or a child on the arm), a halo"""
    f = frame_yaw(x, y, yaw, z); g = lambda u, v, q: f((u * h, v * h, q * h)); K = Solid(); n = 20
    K.loft([[g(a * _p(t, n, .9)[0], b * _p(t, n, .9)[1], q) for t in range(n)] for q, a, b in ((0, .175, .150), (.03, .175, .150), (.045, .160, .136), (.06, .160, .136))], _tint(IVORY, .85), False)
    prof = ((.06, .135, .110), (.16, .124, .102), (.32, .112, .092), (.50, .104, .084), (.62, .112, .082), (.72, .104, .074), (.775, .060, .054), (.80, .046, .046))
    K.loft([[g((a * (1 + .085 * math.cos(9 * th) * (1 - q)) ) * math.cos(th), (b * (1 + .085 * math.cos(9 * th) * (1 - q))) * math.sin(th), q) for th in [2 * math.pi * i / 36 for i in range(36)]] for q, a, b in prof], robe)
    C = []                                                       # the cloak: open in front
    for i in range(9):
        q = (.14, .26, .40, .54, .66, .75, .84, .93, .985)[i]; a = (.150, .142, .134, .130, .132, .118, .082, .078, .030)[i]; b = (.126, .118, .110, .104, .100, .088, .078, .076, .030)[i]; op = (.95, .90, .82, .76, .70, .62, .60, .62, .50)[i]; C.append([g(a * (1 + .05 * math.sin(7 * th + i)) * math.cos(th), b * (1 + .05 * math.sin(7 * th + i)) * math.sin(th) - .006, q) for th in [math.pi / 2 + op + (2 * math.pi - 2 * op) * k / 18 for k in range(19)]])
    K.sheet(C, .010 * h, cloak); K.loft([[g(.047 * e * math.cos(t), .052 * e * math.sin(t) + .010, .872 + d) for t in [2 * math.pi * i / 12 for i in range(12)]] for e, d in ((.35, -.070), (.80, -.046), (1.0, -.010), (1.0, .030), (.6, .062))], SKIN)
    if child: K.lathe(g(.075, .085, .640), [(0, 0), (.038 * h, .012 * h), (.040 * h, .070 * h), (.020 * h, .105 * h), (0, .108 * h)], IVORY, 9); K.lathe(g(.075, .090, .745), [(0, 0), (.022 * h, .010 * h), (.026 * h, .030 * h), (.014 * h, .054 * h), (0, .058 * h)], SKIN, 9); K.limb([g(-.115, .02, .66), g(-.06, .085, .58), g(.05, .110, .600)], [(.028 * h, .024 * h), (.026 * h, .022 * h), (.018 * h, .016 * h)], robe, 7)
    else:
        for sg in (-1, 1): K.limb([g(sg * .115, .02, .655), g(sg * .085, .085, .575), g(sg * .014, .112, .640)], [(.028 * h, .024 * h), (.026 * h, .022 * h), (.018 * h, .016 * h)], robe, 7); K.limb([g(sg * .012, .112, .630), g(sg * .010, .114, .680), g(sg * .004, .112, .725)], [(.013 * h, .011 * h), (.011 * h, .010 * h), (.005 * h, .005 * h)], SKIN, 6)
    c = g(0, -.050, .90); K.ring((0, 0, 0), .098 * h, .0085 * h, GOLD, 20, 5, 'Y'); m = len(K.v) - 100; ct, st = math.cos(yaw), math.sin(yaw)
    for i in range(m, len(K.v)): p = K.v[i]; K.v[i] = (c[0] + p[0] * ct - p[1] * st, c[1] + p[0] * st + p[1] * ct, c[2] + p[2])
    k = len(S.v); S.v += K.v; S.f += [[i + k for i in q] for q in K.f]; S.c += K.c; S.s += K.s


def bouquet(S, x, y, z, *, h=.19, seed=1, col=(.62, .70, .80, 1), kinds=((.86, .34, .36, 1), (.94, .86, .80, 1), (.90, .62, .36, 1)), n=9):
    """flowers in a vase: a lathe-turned vase, stems, round heads of petals, leaves"""
    rng = random.Random(seed * 13 + 1); S.lathe((x, y, z), [(0, 0), (.032, 0), (.034, .006), (.048, .050), (.044, .090), (.024, .130), (.022, .150), (.034, .166), (.030, .166), (.018, .150), (0, .148)], col, 16, 'Z', True)
    for k in range(n):
        t, e = k * 2.4 + rng.random() * .4, rng.uniform(.15, .75); q = h * rng.uniform(.75, 1.15); p = (x + math.sin(e) * q * .75 * math.cos(t), y + math.sin(e) * q * .75 * math.sin(t), z + .150 + q * math.cos(e) * .85); S.tube([(x + .008 * math.cos(t), y + .008 * math.sin(t), z + .145), (x + (p[0] - x) * .45, y + (p[1] - y) * .45, z + .150 + (p[2] - z - .150) * .62), p], .0042, (.36, .48, .30, 1), 5)
        d = _unit((math.cos(t) * math.sin(e), math.sin(t) * math.sin(e), math.cos(e))); u = _unit(_cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))); v = _cross(d, u); c = kinds[k % len(kinds)]
        for ring, (m, L, up) in enumerate(((7, .034, .004), (5, .022, .013))):
            for i in range(m):
                a = 2 * math.pi * i / m + ring * .5; w = tuple(u[j] * math.cos(a) + v[j] * math.sin(a) for j in range(3)); s = tuple(-u[j] * math.sin(a) + v[j] * math.cos(a) for j in range(3)); g = lambda r, b, z_: tuple(p[j] + w[j] * r + s[j] * b + d[j] * z_ for j in range(3))
                S.add([g(.003, 0, up), g(L * .55, -L * .36, up + .008), g(L, 0, up + .004), g(L * .55, L * .36, up + .008), g(L * .5, 0, up - .004)], [[0, 1, 2, 3], [0, 4, 1], [1, 4, 2], [2, 4, 3], [3, 4, 0]], c)
        S.lathe(_add(p, d, .008), [(0, -.004), (.008, 0), (.006, .008), (0, .010)], _tint(c, .7), 7)
        if k % 2: a = t + .9; q_ = (x + .055 * math.cos(a), y + .055 * math.sin(a), z + .20 + .02 * (k % 3)); S.add([(x + .010 * math.cos(a), y + .010 * math.sin(a), z + .155), (q_[0] - .018 * math.sin(a), q_[1] + .018 * math.cos(a), q_[2] - .012), (x + .095 * math.cos(a), y + .095 * math.sin(a), q_[2] + .004), (q_[0] + .018 * math.sin(a), q_[1] - .018 * math.cos(a), q_[2] - .012), (q_[0], q_[1], q_[2] - .020)], [[0, 1, 2, 3], [0, 4, 1], [1, 4, 2], [2, 4, 3], [3, 4, 0]], (.34, .46, .28, 1))


def doily(S, x, y, z, r, *, col=(.93, .91, .85, 1), sx=1.0, sy=1.0, n=16):
    """a crocheted doily: a scalloped edge, three raised rounds, spokes between them"""
    m = n * 6; edge = [(r * (1 + .055 * abs(math.sin(n * math.pi * i / m)))) for i in range(m)]; V = [(x + sx * e * math.cos(2 * math.pi * i / m), y + sy * e * math.sin(2 * math.pi * i / m), z + d) for d in (0, .0032) for i, e in enumerate(edge)]
    S.add(V, [list(range(m))[::-1], list(range(m, 2 * m))] + [[i, (i + 1) % m, m + (i + 1) % m, m + i] for i in range(m)], col)
    for q in (.22, .52, .84): S.ring((x, y, z + .0036), r * q, .0030, col, 28, 5, 'Z', sx, sy)
    for i in range(n): t = 2 * math.pi * i / n; S.tube([(x + sx * r * .24 * math.cos(t), y + sy * r * .24 * math.sin(t), z + .0036), (x + sx * r * .82 * math.cos(t), y + sy * r * .82 * math.sin(t), z + .0036)], .0022, col, 4)


def make_rocker(prefix, x, y, yaw, *, wood=WALNUT, seat=(.42, .30, .24, 1), afghan=((.66, .34, .30, 1), (.82, .68, .36, 1), (.34, .46, .44, 1), (.90, .86, .76, 1))):
    """a bentwood-and-spindle rocking chair, its sitter looking along -y of yaw: two long runners, turned legs and stretchers, a
    dished seat with a buttoned cushion, seven spindles under a curved crest, arms on turned posts; the crocheted afghan over its
    back (the solver's). (x, y): the middle of the crest"""
    f = frame_yaw(x, y, yaw); S = Solid(f); top = 1.04; sw, sz = .52, .40; yb = lambda z: -.028 - .172 * (top - .02 - z)              # the back leans: the seat's rear is forward of the crest
    y1 = yb(sz); y0 = y1 - .48; R = 1.30; yc = (y0 + y1) / 2 + .03; rz = lambda v: R - math.sqrt(R * R - (v - yc) ** 2) + .022
    for sg in (-1, 1): S.limb([(sg * .245, yc - .37 + .90 * k / 16, rz(yc - .37 + .90 * k / 16)) for k in range(17)], (.017, .022), wood, 8, (0, 0, 1), False)
    turned = lambda p, q, r: S.limb([tuple(p[i] + (q[i] - p[i]) * t for i in range(3)) for t in (0, .08, .16, .24, .34, .50, .66, .78, .86, .94, 1)], [(r * k, r * k) for k in (.8, 1.0, .75, 1.25, .85, 1.35, .85, 1.2, .75, 1.0, .85)], wood, 9, (0, 1, 0))
    for sg in (-1, 1):
        for v, vz in ((y0 + .05, y0 + .01), (y1 - .05, y1 + .02)): turned((sg * .245, vz, rz(vz) + .012), (sg * .215, v, sz - .02), .0170)
        turned((sg * .236, y0 + .035, .20), (sg * .236, y1 - .02, .20), .0115)
    for v in (y0 + .025, y1 - .005): turned((-.232, v, .16), (.232, v, .16), .0120)
    S.loft([[(e * .5 * sw * _p(t, 28, .34)[0] * (1 - .06 * (_p(t, 28, .34)[1] > 0)), (y0 + y1) / 2 + e * .24 * _p(t, 28, .34)[1], z) for t in range(28)] for e, z in ((.94, sz - .030), (1.0, sz - .020), (1.0, sz + .002), (.95, sz + .012), (.5, sz + .004))], wood)
    for k in range(7):
        u = -.198 + .066 * k; z_ = (sz + .005, .56, .72, .88, top - .045); S.limb([(u * (.86 + .14 * (z - sz) / .6), yb(z) + .010 * math.sin(math.pi * (z - sz) / .62), z) for z in z_], [(r, r) for r in (.0095, .0120, .0150, .0120, .0095)], wood, 7, (0, 1, 0))
    for sg in (-1, 1): S.limb([(sg * (.225 + .030 * (z - sz) / .6), yb(z), z) for z in (sz, .50, .62, .66, .80, .94, top - .01)], [(r, r) for r in (.016, .019, .015, .021, .016, .020, .017)], wood, 9, (0, 1, 0))
    S.limb([(u, .012 * math.cos(u * 5.5) - .010, top - .034 + .020 * math.cos(u * 6.0)) for u in [-.285 + .0407 * k for k in range(15)]], [(.017, .024 + .020 * math.sin(math.pi * k / 14)) for k in range(15)], wood, 10, (0, 0, 1))
    for sg in (-1, 1): S.limb([(sg * .252, yb(.66) + .01, .655), (sg * .262, y1 - .16, .665), (sg * .268, y0 + .12, .655), (sg * .268, y0 + .035, .645), (sg * .262, y0 + .005, .625)], [(.022, .012), (.026, .012), (.032, .013), (.034, .014), (.022, .010)], wood, 9, (0, 0, 1)); turned((sg * .240, y0 + .07, sz), (sg * .264, y0 + .07, .645), .0130)
    S.emit(prefix + '_Chair'); C = Solid(f); c = ((y0 + y1) / 2 - .012)
    C.loft([[(e * .225 * _p(t, 28, .42)[0], c + e * .205 * _p(t, 28, .42)[1], z + .004 * math.sin(4 * t)) for t in range(28)] for e, z in ((.90, sz + .008), (1.0, sz + .026), (1.0, sz + .044), (.86, sz + .066), (.45, sz + .070), (.12, sz + .064))], seat)
    C.tube([(1.0 * .228 * _p(t % 28, 28, .42)[0], c + .208 * _p(t % 28, 28, .42)[1], sz + .036) for t in range(29)], .0060, _tint(seat, .8), 6)
    for u, v in ((-.10, -.09), (.10, -.09), (-.10, .09), (.10, .09), (0, 0)): C.lathe((u, c + v, sz + .060), [(0, 0), (.013, .002), (.012, .010), (0, .013)], _tint(seat, .7), 9)
    for sg in (-1, 1): C.tube([(sg * .20, y1 - .03, sz + .035), (sg * .222, y1 + .02, sz + .05), (sg * .24, y1 + .03, sz - .03), (sg * .235, y1 + .035, sz - .10)], .0055, _tint(seat, .8), 5)
    C.emit(prefix + '_Cushion'); A = Solid(f); P, F = points('rocker_afghan'); band = lambda i, m: afghan[(i // 43) // 3 % 4]        # crocheted across in bands
    cloth(A, 'rocker_afghan', .013, afghan[0], (0, -.002, top + .010), 0.0, paint=band, bump=(44, .0050)); A.emit(prefix + '_Afghan')


def make_wardrobe(prefix, x, y, out, *, w=.95, d=.50, h=1.98, wood=WALNUT, ajar=62.0):
    """an old wardrobe, (x, y) the middle of its back on the wall's face: bracket feet, a drawer below, a moulded cornice, two panelled
    doors, one standing open on her dresses, the shelf over them, hatboxes and shoes"""
    xf = frame_to(x, y, out); S = Solid(xf); z0, z1 = .30, h - .10; dk = _tint(wood, .72)
    for sx in (-1, 1):
        S.box((sx * (w / 2 - .012), d / 2, (h + .06) / 2), (.024, d, h - .06), wood, .004)
        for v in (.05, d - .045): S.prism([(-.045, 0), (.045, 0), (.052, .035), (.035, .085), (-.035, .085), (-.052, .035)], v - .035, v + .035, wood, 'Y', (sx * (w / 2 - .055), 0, 0))
        S.lathe((sx * (w / 2 - .030), d - .004, z0), [(.020, 0), (.026, .03), (.016, .06), (.022, .40), (.016, .80), (.022, 1.10), (.016, z1 - z0 - .06), (.026, z1 - z0 - .03), (.020, z1 - z0)], wood, 9)
    S.box((0, .010, h / 2), (w - .04, .020, h - .10), dk); S.box((0, d / 2, .095), (w - .04, d - .01, .020), wood); S.box((0, d / 2, z0 - .010), (w - .04, d - .01, .022), wood); S.box((0, d / 2, h - .085), (w - .04, d - .01, .030), wood)
    S.box((0, d - .010, .195), (w - .09, .024, .160), wood, .006); S.box((0, d + .004, .195), (w - .19, .010, .090), _tint(wood, 1.15), .004)
    for sx in (-1, 1): S.lathe((sx * .22, d + .008, .195), [(0, 0), (.007, 0), (.015, .014), (.012, .024), (0, .026)], BRASS, 10, 'Y')
    for k, (o, zz, t) in enumerate(((.012, h - .062, .030), (.032, h - .030, .034), (.050, h + .002, .030))): S.box((0, d / 2 + o / 2, zz), (w + 2 * o, d + o, t), wood, .008)
    S.prism([(-w * .42, 0), (w * .42, 0), (w * .36, .055), (w * .16, .085), (.05, .130), (0, .150), (-.05, .130), (-w * .16, .085), (-w * .36, .055)], d - .030, d + .010, wood, 'Y', (0, 0, h + .016)); S.lathe((0, d + .010, h + .085), [(0, 0), (.036, 0), (.034, .010), (.016, .018), (0, .020)], _tint(wood, 1.2), 12, 'Y')
    S.emit(prefix + '_Case'); lw, lh = w / 2 - .034, z1 - z0 - .022
    from .deep_in import _panel_leaf
    for sg, deg in ((-1, ajar), (1, 0.0)):
        a = math.radians(deg); hu, hv = sg * (w / 2 - .030), d - .006; c, s = math.cos(a), math.sin(a)
        def lx(p, sg=sg, c=c, s=s, hu=hu, hv=hv): q = lw / 2 - p[0] * sg; return xf((hu - sg * (q * c + p[1] * s * -1.0), hv + q * s + p[1] * c, p[2] + z0 + .010))
        L = Solid(lx); _panel_leaf(L, lw, lh, .026, wood, 'two', 0); L.lathe((-sg * (lw / 2 - .030), .014, lh * .48), [(0, 0), (.006, 0), (.016, .013), (.013, .024), (0, .026)], BRASS, 10, 'Y'); L.prism([(-.012, -.035), (.012, -.035), (.016, 0), (.012, .035), (-.012, .035), (-.016, 0)], .012, .017, BRASS, 'Y', (-sg * (lw / 2 - .030), 0, lh * .48 - .075)); L.emit(f'{prefix}_Door_{"A" if sg < 0 else "B"}')
    G, H = Solid(), Solid(); H2 = Solid(xf); zr = h - .36; H2.tube([(-(w / 2 - .024), d * .52, zr), (w / 2 - .024, d * .52, zr)], .014, BRASS, 9); H2.box((0, d / 2, zr + .085), (w - .05, d - .03, .018), wood, .003); H2.emit(prefix + '_Rail')
    kinds = (('hung_dress', (.52, .32, .42, 1)), ('hung_dress_b', (.36, .44, .52, 1)), ('hung_blouse', (.90, .86, .80, 1)), ('hung_dress', (.76, .62, .42, 1)), ('hung_dress_b', (.28, .26, .30, 1)), ('hung_dress', (.62, .66, .58, 1)))
    along = 'Y' if out in ('+X', '-X') else 'X'
    for k, (p, c) in enumerate(kinds):
        q = xf((-(w / 2 - .085) + .140 * k, d * .52, zr)); tw = (.08, -.12, .16, -.06, .10, -.14)[k]; base = (0.0 if along == 'Y' else math.pi / 2) + tw; make_hanger(H, q[0], q[1], q[2], 'X' if along == 'Y' else 'Y', wood=k % 2 == 0); cloth(G, p, .007, c, (q[0], q[1], zr - .076), base, (.88, .42, .92))
    H.emit(prefix + '_Hangers'); G.emit(prefix + '_Dresses'); B = Solid(xf)
    for u, r, hh, c in ((-.24, .155, .13, (.72, .56, .58, 1)), (.12, .135, .11, (.62, .66, .56, 1))): B.lathe((u, d * .50, zr + .095), [(0, 0), (r, 0), (r, hh * .74), (r + .008, hh * .74), (r + .008, hh), (0, hh + .004)], c, 22); B.ring((u, d * .50, zr + .095 + hh * .55), r + .001, .006, IVORY, 22, 5)
    for k in range(3): B.box((.36, d * .5, zr + .113 + .042 * k), (.16, .30, .036), (IVORY, (.70, .76, .80, 1), (.86, .78, .66, 1))[k], .012)
    for k, u in enumerate((-.30, -.21, .0, .09, .28, .37)): dress_shoe(B, u, d * .56, z0 + .002, math.pi / 2 + (.10 if k % 2 else -.10), ((.24, .22, .24, 1), (.52, .36, .30, 1), (.82, .78, .70, 1))[k // 2])
    B.emit(prefix + '_Things')


def dress_shoe(S, u, v, z, yaw, col, *, k=1.0):
    """a low-heeled church shoe, its toe along yaw: a sole on a block heel, a pointed upper open at the top"""
    f = frame_yaw(u, v, yaw - math.pi / 2, z); g = lambda a, b, q: f((b * k, a * k, q * k)); n = 16
    S.box(g(-.085, 0, .014), (.040 * k, .036 * k, .028 * k), _tint(col, .6), .003, yaw - math.pi / 2)
    def ring(q, l0, l1, w, lift): return [g((l0 + l1) / 2 + (l1 - l0) / 2 * math.cos(t), w * math.sin(t) * (1 - .22 * math.cos(t)), q + lift * max(0.0, -math.cos(t))) for t in [2 * math.pi * i / n for i in range(n)]]
    S.loft([ring(.004, -.108, .118, .031, .024), ring(.010, -.112, .122, .035, .026), ring(.030, -.110, .112, .034, .030), ring(.046, -.106, .062, .031, .022), ring(.047, -.098, .050, .024, .020), ring(.020, -.092, .046, .022, .022)], col)


def slipper(S, x, y, yaw, *, side=1, col=(.70, .46, .52, 1)):
    """a felt slipper: a thick sole, a padded vamp over the toes, the back open, a pompom"""
    f = frame_yaw(x, y, yaw - math.pi / 2); g = lambda a, b, q: f((b, a, q)); n = 20
    def out(e, q): return [g(e * .122 * math.cos(t), e * .046 * math.sin(t) * (1 + .16 * math.cos(t)) + .006 * side * math.cos(t), q) for t in [2 * math.pi * i / n for i in range(n)]]
    S.loft([out(.95, 0), out(1.0, .006), out(1.0, .020), out(.95, .025)], _tint(col, .72)); S.loft([out(.86, .024), out(.82, .029), out(.4, .028)], IVORY); V = []
    for i in range(9):                                            # the vamp, an arch from side to side, higher toward the foot
        t = i / 8; a = -.004 + .122 * t; w = .046 * (1 + .16 * max(0, t)) * max(.05, (1 - t ** 3)) ** .5 * 1.04; hh = .064 * max(0.0, 1 - t ** 2.4) ** .8 + .010; V.append([g(a, w * math.cos(p) + .006 * side * t, .016 + hh * math.sin(p)) for p in [math.pi * k / 10 for k in range(11)]])
    S.sheet(V, .010, col); S.tube(V[0], .0072, _tint(col, 1.25), 6); c = g(.020, .0, .092); S.loft([[(c[0] + r * math.cos(t) * (1 + .2 * (i_ % 2)), c[1] + r * math.sin(t) * (1 + .2 * (i_ % 2)), c[2] - .014 + q) for i_, t in enumerate([2 * math.pi * i / 12 for i in range(12)])] for r, q in ((.006, 0), (.017, .006), (.020, .016), (.015, .026), (.004, .031))], IVORY, False)


def make_rosary(prefix, x, y, zat, *, r=.0072, col=(.55, .18, .22, 1), metal=BRASS, yaw=0.0, loop=(.165, .115)):
    """a rosary let fall on the bed: five tens of beads with a larger one between, on a cord, the medal, the drop of five beads and its
    crucifix. zat(x, y) -> the blanket's height there. Beads a little fuller than life so that they hold in a close picture"""
    c, s = math.cos(yaw), math.sin(yaw); w = lambda u, v: (x + u * c - v * s, y + u * s + v * c); L = []
    for k in range(240): t = -math.pi / 2 + .10 + (2 * math.pi - .20) * k / 239; q = 1 + .10 * math.sin(3 * t + .5) + .06 * math.sin(5 * t + 2); L.append((loop[0] * q * math.cos(t), loop[1] * q * math.sin(t) + loop[1]))
    D = [0.0]
    for a, b in zip(L, L[1:]): D.append(D[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    def along(d):
        for i in range(len(D) - 1):
            if D[i + 1] >= d: f = (d - D[i]) / max(1e-9, D[i + 1] - D[i]); return (L[i][0] + (L[i + 1][0] - L[i][0]) * f, L[i][1] + (L[i + 1][1] - L[i][1]) * f)
        return L[-1]
    B, C, M = Solid(), Solid(), Solid(); up = lambda p, h: (p[0], p[1], zat(*p) + h)
    def bead(S, p, rr, cc): S.lathe((p[0], p[1], p[2] - rr), [(0, 0), (rr * .62, rr * .22), (rr * .98, rr * .75), (rr * .98, rr * 1.25), (rr * .62, rr * 1.78), (0, rr * 2)], cc, 9, 'Z', True)
    n = 54; step = D[-1] / (n + 1)
    for k in range(n): p = w(*along(step * (k + 1))); big = k % 11 == 10; bead(M if big else B, up(p, r * (1.25 if big else 1.0)), r * (1.30 if big else 1.0), metal if big else col)
    C.tube([up(w(*L[i]), r * .9) for i in range(0, 240, 4)] + [up(w(*L[-1]), r * .9)], .0022, _tint(metal, .8), 5)
    m = w(0, -.012); z = zat(*m); q = [(m[0] + .017 * math.cos(t), m[1] + .021 * math.sin(t)) for t in [2 * math.pi * i / 16 for i in range(16)]]; M.loft([[(p[0], p[1], z + .002) for p in q], [(p[0], p[1], z + .0075) for p in q], [(m[0] + (p[0] - m[0]) * .8, m[1] + (p[1] - m[1]) * .8, z + .0090) for p in q]], metal, False); M.lathe((m[0], m[1], z + .0085), [(0, 0), (.007, 0), (.005, .004), (0, .005)], _tint(metal, 1.2), 9)
    M.emit(prefix + '_Medal'); E = [(.004 * math.sin(k * 1.1), -.042 - .0205 * k) for k in range(5)]; P = Solid()
    for k, (u, v) in enumerate(E): p = w(u, v); bead(P, up(p, r * (1.25 if k in (0, 4) else 1.0)), r * (1.30 if k in (0, 4) else 1.0), metal if k in (0, 4) else col)
    C.tube([up(w(0, -.030), r * .8)] + [up(w(*e), r * .9) for e in E] + [up(w(.004, -.142), r * .8)], .0022, _tint(metal, .8), 5); P.emit(prefix + '_Pendant'); B.emit(prefix + '_Beads'); C.emit(prefix + '_Cord')
    X = Solid(); a = w(.004, -.196); z = zat(*a) + .0055; yw = yaw + .10
    X.box((a[0], a[1], z), (.0115, .098, .0085), metal, .002, yw); q = (a[0] + .018 * -math.sin(yw), a[1] + .018 * math.cos(yw)); X.box((q[0], q[1], z), (.062, .0115, .0085), metal, .002, yw)
    g = lambda u, v, h: (a[0] + u * math.cos(yw) - v * math.sin(yw), a[1] + u * math.sin(yw) + v * math.cos(yw), z + h); fig = _tint(metal, 1.3)
    X.limb([g(-.026, .021, .0055), g(-.012, .019, .0075), g(0, .014, .0085), g(.012, .019, .0075), g(.026, .021, .0055)], [(.0024, .0024), (.0030, .0028), (.0046, .0036), (.0030, .0028), (.0024, .0024)], fig, 7); X.limb([g(0, .020, .0080), g(0, .006, .0095), g(.001, -.010, .0085), g(0, -.036, .0075)], [(.0046, .0034), (.0056, .0040), (.0044, .0034), (.0026, .0026)], fig, 8); X.lathe(g(.0, .024, .0065), [(0, 0), (.0040, .001), (.0040, .005), (0, .007)], fig, 8); X.ring(g(0, .056, .0), .0055, .0018, metal, 10, 5); X.emit(prefix + '_Cross')


def make_drive_world(prefix, side, wall_line, center, *, ground, seed=6, win=(1.1, 1.1, 1.55)):
    """what her window looks down on, the west side of the house (ramos_kitchen.build_outside has the same things): the grass strip, the
    drive where the truck stood, empty, its joints and the oil under it, the garage at its end, the board fence, the neighbours' house and
    trees, Ashberry Drive to the left with its houses, roofs and trees behind. As deep_out.make_window_world: u to the right, v out"""
    from . import deep_out as O
    P = {'W': lambda q: (wall_line - q[1], center + q[0], ground + q[2])}[side]; W = lambda u, v: P((u, v, 0.0))[:2]; ang = 180.0; B = O.Shape(P); D = O.dim
    B.box(-150, 150, -.25, 160, -.30, -.02, D(O.GRASS, .92))
    for i in range(9): u = -14.6 + 2.45 * i; B.box(u + .012, u + 2.438, 2.4, 5.8, -.12, .055, D(O.CONCRETE, 1.0 + .03 * ((i * 5) % 3 - 1)))                    # the drive, joint by joint
    B.box(-14.9, 7.4, 2.30, 2.40, -.1, .02, D(O.CONCRETE, .8)); O._slabs(B, -110, 110, 0, 0, 0) if False else None
    S = Solid(lambda p: P(p)); stain = (.44, .42, .40, 1); rng = random.Random(4)
    for u, v, r in ((-1.2, 4.1, .34), (-.6, 3.9, .16), (-1.7, 4.3, .12), (-1.0, 4.5, .10)): S.add([(u + r * (1 + .25 * math.sin(3 * t + u)) * math.cos(t), v + r * (.7 + .15 * math.sin(2 * t)) * math.sin(t), .056 + d) for d in (0, .008) for t in [2 * math.pi * i / 16 for i in range(16)]], [list(range(16))[::-1], list(range(16, 32))] + [[i, (i + 1) % 16, 16 + (i + 1) % 16, 16 + i] for i in range(16)], stain)
    for v in (3.25, 4.95): S.box((-6.2, v, .060), (13.6, .20, .010), D(O.CONCRETE, .86), .002)                                                              # two tracks worn by the tyres
    # wheeled bins by the house, a hose on its reel, a bed against the wall, a step ladder's worth of pots
    for k, c in enumerate(((.24, .36, .30, 1), (.26, .32, .44, 1))): x = 3.0 + .75 * k; S.loft([[(x + .27 * e * _p(t, 16, .4)[0], .62 + .30 * e * _p(t, 16, .4)[1], z) for t in range(16)] for e, z in ((.78, .06), (1.0, .92), (1.06, .93), (1.06, .98), (.7, 1.04))], c, False); S.lathe((x - .24, .86, .10), [(0, 0), (.10, 0), (.10, .06), (0, .06)], DARK, 10, 'X'); S.lathe((x + .18, .86, .10), [(0, 0), (.10, 0), (.10, .06), (0, .06)], DARK, 10, 'X')
    S.ring((1.6, .16, .95), .20, .045, (.34, .52, .34, 1), 16, 7, 'Y'); S.box((1.6, .06, .95), (.10, .10, .10), IRON, .01)
    for k in range(5): u = -.9 - .62 * k; S.lathe((u, .55, 0), [(.13, 0), (.17, .22), (.19, .25), (.19, .29), (.15, .29), (0, .27)], (.70, .42, .28, 1), 12); r_ = .20 + .05 * (k % 3); S.loft([[(u + r_ * e * (1 + .25 * math.sin(3 * t + k)) * math.cos(t), .55 + r_ * e * (1 + .25 * math.cos(2 * t + k)) * math.sin(t), .28 + q * (1 + .3 * (k % 2))) for t in [2 * math.pi * i / 10 for i in range(10)]] for e, q in ((.4, 0), (1.0, .10), (.9, .26), (.3, .40))], (.32, .46 + .04 * (k % 2), .28, 1), False)
    # the garage at the end of the drive: its door shut, a gable, a lamp
    gu, gv = 11.0, 4.1; S.box((gu, gv, 1.40), (6.2, 5.6, 2.8), (.80, .74, .64, 1)); S.prism([(-3.15, 2.72), (3.15, 2.72), (0, 4.45)], gu - 3.45, gu + 3.45, (.52, .42, .36, 1), 'X', (0, gv, 0)); S.prism([(-2.80, 2.78), (2.80, 2.78), (0, 4.28)], gu - 3.12, gu - 3.08, (.80, .74, .64, 1), 'X', (0, gv, 0))
    S.box((gu - 3.13, gv, 1.12), (.08, 4.9, 2.24), WHITE, .01)
    for i in range(4): S.box((gu - 3.18, gv, .30 + .54 * i), (.03, 4.7, .48), _tint(WHITE, .97), .01)
    for i in range(4): S.box((gu - 3.205, gv - 1.75 + 1.167 * i, 1.92), (.02, .70, .26), (.46, .54, .60, 1), .004)
    S.box((gu - 3.20, gv + 2.65, 1.95), (.14, .14, .24), IRON, .02); S.emit(prefix + '_Drive_Things'); fv = 7.6
    O.make_board_fence(f'{prefix}_Fence', W(-7.5, fv), W(16.0, fv), z0=ground, seed=seed, detail=1, rails='R')
    O.make_town_house(f'{prefix}_Neighbor', *W(1.5, fv + 4.6 + 4.5), ang + 90.0, w=13.0, d=9.0, stories=1, garage='L', lit=[], z0=ground, seed=seed, detail=1, roof_kind='gable')
    st = -14.9                                                    # Ashberry Drive: the walk, the kerb, the street, the houses over it (to the left)
    O._slabs(B, st - 1.25, st, -40, 90, .05, along='v'); B.box(st - 1.45, st - 1.25, -40, 90, -.2, .10, D(O.CONCRETE, .92)); B.box(st - 8.45, st - 1.45, -40, 90, -.2, -.012, O.ASPHALT); B.box(st - 8.65, st - 8.45, -40, 90, -.2, .10, D(O.CONCRETE, .92)); O._slabs(B, st - 9.9, st - 8.65, -40, 90, .05, along='v')
    for i, v in enumerate((5, 23, 41)): O.make_town_house(f'{prefix}_House_{i}', *W(st - 24.5, v), ang - 90.0, w=12.6, stories=1 + (i == 1), roof_kind='hip' if i % 2 else 'gable', garage='R' if i % 2 else 'L', z0=ground, seed=seed * 3 + i, detail=1, lit=[], yard=False)
    O.make_mailbox(f'{prefix}_Mailbox', *W(st + .55, 1.9), ang - 90.0, z0=ground); O.make_town_house(f'{prefix}_Row', *W(1.0, 31.5), ang + 90.0, w=13.0, stories=2, roof_kind='hip', garage='L', z0=ground, seed=seed * 5, detail=1, yard=False)
    O.make_roofs_far(f'{prefix}_Roofs_Behind', [(*W(u, v), ang - 90.0, t) for u, v, t in ((34, 6, 0), (34, 24, 1), (33, 42, 0), (2, 50, 0), (-62, 14, 0), (-62, 33, 1))], z0=ground, seed=seed); T = O.Shape()
    for i, (u, v, h, d) in enumerate(((-11.0, 10.2, 7.0, .5), (13.5, 11.5, 8.0, .5), (-29.5, 14, 8, 0), (-30, 32, 8, 0), (22, 4, 8, 0), (19, 24, 9, 0), (-12, 26, 8, 0), (21, 40, 9, 0), (-13, 44, 8, 0))): O.make_live_oak('', *W(u, v), h, z0=ground, seed=seed * 7 + i, detail=d, S=T)
    for a, b in ((W(-76, 66), W(76, 66)), (W(74, 66), W(74, 2)), (W(-78, 2), W(-78, 66))): O.make_treeline_far('', a, b, 10.5, z0=ground, seed=seed + 40, S=T)
    for i, (u, v, h, sp) in enumerate(((-7.0, 9.4, 9.0, 5.6), (9.4, 10.4, 9.5, 6.0))): O.make_live_oak('', *W(u, v), h, spread=sp, z0=ground, seed=seed * 5 + i, detail=.5, S=T)
    T.emit(prefix + '_Trees'); B.emit(prefix + '_Ground'); O._own_wall(P, prefix, win, .10, -ground, 2.55 - ground, False, seed)
