"""deep_graciela.py — Graciela's bedroom, fitted to the pictures Andy painted of it on Dec 24 (draft 2, 2026-12-25).

He painted eight angles over the first, simple set. The painter kept to the room but not to the lens: each picture is a true view of
one and the same room from a spot a step away. So the cameras were solved from the pictures (some seventy corners seen in two or more
of them; they agree to 10 to 16 pixels of 2048), the plan keeps those spots ("was": the one the picture was asked from), and
every piece here stands where the pictures put it. C2, C3, C5, C7 are those cameras; at(px, py, x=..) is the spot of the room that a
picture shows at that pixel on a given plane. Blender coordinates, metres.
Draft 3 targets: what lies behind the chair and under the window, once an angle looks there."""
import math
import random
from . import deep_in as K
from . import deep_ramos as R

W, H = 2048.0, 1152.0


class Eye:
    def __init__(s, at):                                                    # the plan's camera: Godot x, y, z, pitch, yaw, fov
        x, y, z, s.p, s.w, f = at; s.pos = (x, -z, y); s.ty = math.tan(math.radians(f) / 2); s.tx = s.ty * W / H
        c, n, cp, sp = math.cos(s.w), math.sin(s.w), math.cos(s.p), math.sin(s.p)
        g = lambda v: (v[0], -v[2], v[1]); s.right = g((c, 0, -n)); s.up = g((n * sp, cp, c * sp)); s.fwd = g((-n * cp, sp, -c * cp))

    def ray(s, px, py):
        a, b = (px / W * 2 - 1) * s.tx, (1 - py / H * 2) * s.ty; return tuple(s.fwd[i] + a * s.right[i] + b * s.up[i] for i in range(3))

    def at(s, px, py, x=None, y=None, z=None):
        d = s.ray(px, py); i, v = (0, x) if x is not None else (1, y) if y is not None else (2, z); t = (v - s.pos[i]) / d[i]; return tuple(s.pos[k] + t * d[k] for k in range(3))

    def on(s, px, py, p, n):                                                # on the plane through p with the normal n
        d = s.ray(px, py); t = sum((p[k] - s.pos[k]) * n[k] for k in range(3)) / sum(d[k] * n[k] for k in range(3)); return tuple(s.pos[k] + t * d[k] for k in range(3))

    def look(s, q):
        v = [q[k] - s.pos[k] for k in range(3)]; dot = lambda a: sum(v[k] * a[k] for k in range(3)); z = dot(s.fwd); return ((dot(s.right) / z / s.tx + 1) * W / 2, (1 - dot(s.up) / z / s.ty) * H / 2, z)

    def m(s, q):                                                             # metres across one pixel at q
        return s.look(q)[2] * s.ty * 2 / H

C2 = Eye((0.9523, 1.0781, -0.7241, -0.0699, 0.7441, 56.196)); C3 = Eye((-0.0427, 1.7075, -1.2224, -0.3274, -1.4247, 56.855))      # across to the window; the altar
C5 = Eye((-1.1814, 0.9197, -1.8372, -0.0372, -1.3103, 58.980)); C7 = Eye((-0.9500, 1.5113, -2.3075, -0.3260, -0.7917, 57.933))    # low, from the window side; the bed from the window side
XW, XE, YS, YN = -1.90, 1.90, .10, 4.40
mix = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b)); sm = lambda t: (lambda u: u * u * (3 - 2 * u))(max(0.0, min(1.0, t)))


def hexa(S, low, high, col):
    """a block from its four corners below and the four above them, both the same way round"""
    S.convex(list(low) + list(high), [[0, 1, 2, 3], [4, 5, 6, 7]] + [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)], col)


def beam(S, p, q, w, h, col, up=(0, 0, 1)):
    """a square bar from p to q, w across and h along `up`"""
    d = K._unit(K._sub(q, p)); s = K._unit(K._cross(d, up)); u = K._cross(s, d); e = lambda c: [K._add(K._add(c, s, a * w / 2), u, b * h / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    hexa(S, e(p), e(q), col)


class Face:
    """a flat, four-cornered front: at(s, t, out), s across and t up, both 0..1"""
    def __init__(f, bl, br, tr, tl, out): f.c = (bl, br, tr, tl); f.n = out
    def at(f, s, t, o=0.0): return K._add(mix(mix(f.c[0], f.c[1], s), mix(f.c[3], f.c[2], s), t), f.n, o)

    def panel(f, S, s0, s1, t0, t1, o0, o1, col, bev=.35):
        a, b = [f.at(s, t, o0) for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))], bev * (o1 - o0); w = max(1e-3, math.dist(f.at(0, .5), f.at(1, .5))); h = max(1e-3, math.dist(f.at(.5, 0), f.at(.5, 1))); u, v = b / w, b / h
        hexa(S, a, [f.at(s, t, o1) for s, t in ((s0 + u, t0 + v), (s1 - u, t0 + v), (s1 - u, t1 - v), (s0 + u, t1 - v))], col)

    def knob(f, S, s, t, o, r, col):
        c = f.at(s, t, o); n = f.n; a = K._unit(K._cross(n, (0, 0, 1))); b = K._cross(a, n); k = 14
        S.loft([[K._add(K._add(K._add(c, n, q), a, r * e * math.cos(6.2832 * i / k)), b, r * e * math.sin(6.2832 * i / k)) for i in range(k)] for q, e in ((0, .55), (.35 * r, .45), (.55 * r, .85), (1.0 * r, 1.0), (1.45 * r, .80), (1.7 * r, .30))], col)


def slab(S, pts, n, th, col, bow=0.0):
    """a flat piece from its outline (3D points on a plane with the normal n), th thick to both sides"""
    m = len(pts); V = [K._add(p, n, -th / 2) for p in pts] + [K._add(p, n, th / 2) for p in pts]
    S.add(V, [list(reversed(range(m))), list(range(m, 2 * m))] + [[i, (i + 1) % m, m + (i + 1) % m, m + i] for i in range(m)], col)


def framed(name, xf, w, h, kind, bar, deep, col, seed=1, back=0.0, foot=False, fancy=False, mat=.012, relief=True):
    R.frame_on(xf, name, w - 2 * bar + .006, h - 2 * bar + .006, kind, bar=bar, deep=deep, col=col, seed=seed, back=back, foot=foot, fancy=fancy, mat=mat, relief=relief)


def foliage(S, E, foot, tips, col, rng, near, leaf=.026, flowers=(), white=(.93, .90, .84, 1.0)):
    """sprays from a vase's mouth to the painted tips, leaves in pairs up the stem: each tip (px, py) on a plane between near[0] and
    near[1], or (near = None) where its line of sight passes closest over the vase, some a little before it and some behind"""
    def over(px, py, k): d = E.ray(px, py); t = sum((foot[i] - E.pos[i]) * d[i] for i in range(2)) / (d[0] ** 2 + d[1] ** 2) + .16 * (((k * .618) % 1) - .5); return tuple(E.pos[i] + t * d[i] for i in range(3))
    for k, (px, py) in enumerate(tips):
        t = over(px, py, k) if near is None else E.at(px, py, **{near[2]: near[0] + (near[1] - near[0]) * ((k * .618) % 1)}); m = mix(foot, t, .55); m = (m[0], m[1], m[2] + .10 * math.dist(foot, t)); path = R._smoothed([foot, m, t], 5); S.tube(path, .0035, K._tint(col, .75), 5); n = len(path)
        for i in range(max(2, n // 4), n):
            d = K._unit(K._sub(path[min(i + 1, n - 1)], path[i - 1])); side = K._unit(K._cross(d, (rng.uniform(-1, 1), rng.uniform(-1, 1), .3)))
            for s in ((1, -1) if i < n - 1 else (0,)):
                v = K._unit([d[q] * .7 + side[q] * s for q in range(3)]); L = leaf * rng.uniform(.8, 1.25); w = K._unit(K._cross(v, side if s == 0 else d)); w2 = K._cross(v, w); a = path[i]; c = K._tint(col, rng.uniform(.8, 1.2))
                P = [a, K._add(K._add(a, v, L * .5), w2, L * .32), K._add(a, v, L), K._add(K._add(a, v, L * .5), w2, -L * .32), K._add(K._add(a, v, L * .5), w, L * .10), K._add(K._add(a, v, L * .5), w, -L * .06)]; S.add(P, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [1, 0, 5], [2, 1, 5], [3, 2, 5], [0, 3, 5]], c)
    for px, py, r, x in flowers:                                              # lilies: six pointed petals, bent back
        c = over(px, py, x) if near is None else E.at(px, py, **{near[2]: x}); S.tube(R._smoothed([foot, (mix(foot, c, .6)[0], mix(foot, c, .6)[1], mix(foot, c, .6)[2] + .02), c], 4), .0040, K._tint(col, .8), 5); n = K._unit(K._sub(E.pos, c)); a = K._unit(K._cross(n, (0, 0, 1))); b = K._cross(a, n); r = r * E.m(c)
        for q in range(6):
            t = 6.2832 * q / 6 + .3; d = tuple(a[i] * math.cos(t) + b[i] * math.sin(t) for i in range(3)); s = K._cross(d, n); g = lambda l, w, o: tuple(c[i] + d[i] * l * r + s[i] * w * r + n[i] * o * r for i in range(3))
            S.add([g(.05, 0, -.25), g(.50, .23, .10), g(1.0, 0, -.05 + .10 * (q % 2)), g(.50, -.23, .10), g(.5, 0, .20), g(.5, 0, .02)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [1, 0, 5], [2, 1, 5], [3, 2, 5], [0, 3, 5]], white)
        S.lathe(tuple(c[i] + n[i] * .02 for i in range(3)), [(0, -.01), (.007, 0), (.005, .012), (0, .016)], (.80, .62, .24, 1.0), 7)


def candle(S, x, y, z, h, r, glass, wax, burn=.86, flame=(1.0, .72, .30, 1.0)):
    """a votive in its glass, the wax up to `burn` of it, a flame"""
    S.lathe((x, y, z), [(0, 0), (r * .92, 0), (r, .006), (r, h), (r * .90, h), (r * .88, h * burn), (0, h * burn - .003)], wax, 18, 'Z', True); S.ring((x, y, z + h - .003), r * .97, .0035, glass, 18, 5); S.ring((x, y, z + .010), r * .97, .0045, glass, 18, 5)
    S.lathe((x, y, z + h * burn), [(0, 0), (.006, .006), (.0085, .016), (.0055, .034), (0, .056)], flame, 9, 'Z', True)


def make_rug_quad(name, corners, cols, th=.014):
    """a braided rug, its corners as painted (from the far left one, round): rounds of braid, each a little domed"""
    S = K.Solid(); c = tuple(sum(p[k] for p in corners) / 4 for k in range(2)); n = 18; r = .05; out = []
    for k in range(4):
        p, a, b = corners[k], corners[k - 1], corners[(k + 1) % 4]; u = K._unit((a[0] - p[0], a[1] - p[1], 0)); v = K._unit((b[0] - p[0], b[1] - p[1], 0)); P, Q = (p[0] + u[0] * r, p[1] + u[1] * r), (p[0] + v[0] * r, p[1] + v[1] * r)
        out += [tuple((1 - t) ** 2 * P[i] + 2 * t * (1 - t) * p[i] + t * t * Q[i] for i in range(2)) for t in (0, .25, .5, .75, 1)]; q = corners[(k + 1) % 4]; w = K._unit((p[0] - q[0], p[1] - q[1], 0)); E_ = (q[0] + w[0] * r, q[1] + w[1] * r); out += [tuple(Q[i] + (E_[i] - Q[i]) * t for i in range(2)) for t in (.2, .4, .6, .8)]
    m = len(out); ring = lambda e, z: [(c[0] + (x - c[0]) * e, c[1] + (y - c[1]) * e, z) for x, y in out]
    for k in range(n): a, b = 1 - k / n, 1 - (k + 1) / n; R0 = [ring(max(a, .004), .001), ring(max(a - .004, .003), th * (.5 if k == 0 else .92)), ring(max((a + b) / 2, .002), th), ring(max(b + .003, .0015), th * .92), ring(max(b, .001), .001)]; S.loft(R0, cols[k % len(cols)], True)
    return S.emit(name)


def block(S, x0, x1, y0, y1, z0, z1, col, bev=.004):
    S.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), col, bev)


def lace_point(S, corners, n, col, th=.005):
    """a worked end of crochet hanging in a point: top left, top right, and how the edge steps down to the tip"""
    slab(S, corners, n, th, col)


# ── the shell ────────────────────────────────────────────────────────────────
CEIL = 2.600


def ceiling_z(x, y): return CEIL


def make_cornice(name, runs, col):
    """a dark wooden crown, the walls' one piece of carving"""
    S = K.Solid(); prof = ((0, -.118), (.012, -.118), (.016, -.100), (.030, -.092), (.040, -.062), (.066, -.036), (.086, -.028), (.092, -.012), (.092, .004), (0, .004))
    for a, b, o in runs:
        L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); S.loft([[(a[0] + d[0] * u(q) + o[0] * q, a[1] + d[1] * u(q) + o[1] * q, CEIL + h) for q, h in prof] for u in (lambda q: q, lambda q: L - q)], col, False)
    return S.emit(name)


# ── the bed ──────────────────────────────────────────────────────────────────
HW, LEN = .75, 1.90                                                          # the mattress before it is brought to the painted corners
FL, FR, HL, HR = (-.545, 2.300, .600), (.795, 2.370, .600), (-.705, 4.270, .665), (.755, 4.270, .670)


def bed_map(p):
    u, v = (p[0] + HW) / (2 * HW), 1 - p[1] / LEN; q = mix(mix(FL, FR, u), mix(HL, HR, u), v); u_, v_ = max(0, min(1, u)), max(0, min(1, v)); top = mix(mix(FL, FR, u_), mix(HL, HR, u_), v_)[2]; return (q[0], q[1], p[2] - .60 + top if p[2] > .45 else p[2] * (top - .15) / .45)


def make_bed(wood, wood2, linen, floral, bands, roll, rosary, brass):
    S = K.Solid(); y0, y1 = 4.285, 4.385
    for x0, x1 in ((-.835, -.700), (.665, .800)):                               # the head: square posts with a neck and a cap
        block(S, x0, x1, y0, y1, 0, 1.480, wood); block(S, x0 + .010, x1 - .010, y0 + .008, y1, 1.480, 1.500, wood2, .002); block(S, x0, x1, y0, y1, 1.500, 1.632, wood); block(S, x0 + .008, x1 - .008, y0 + .008, y1 - .008, 1.632, 1.648, wood2, .003)
    F = Face((-.702, 4.330, .30), (.667, 4.330, .30), (.667, 4.330, 1.470), (-.702, 4.330, 1.470), (0, -1, 0)); F.panel(S, 0, 1, 0, 1, -.030, 0, wood, 0)
    F.panel(S, 0, 1, .875, 1, 0, .022, wood); F.panel(S, 0, .060, 0, .875, 0, .020, wood); F.panel(S, .940, 1, 0, .875, 0, .020, wood); F.panel(S, .470, .530, 0, .875, 0, .020, wood)
    block(S, -.655, .620, 4.300, 4.350, 1.470, 1.575, wood); block(S, -.680, .645, 4.285, 4.362, 1.575, 1.600, wood2)
    fl, fr = (-.620, 2.235), (.830, 2.310)                                      # the foot: two short posts, a plain wide board between them; the side rails
    for (x, y), t in ((fl, .442), (fr, .448)): block(S, x - .050, x + .050, y - .050, y + .050, 0, t - .012, wood); block(S, x - .044, x + .044, y - .044, y + .044, t - .012, t, wood2)
    beam(S, (fl[0], fl[1], .275), (fr[0], fr[1], .275), .036, .230, wood)
    for a, b in ((fl, (-.780, y0)), (fr, (.760, y0))): beam(S, (a[0], a[1], .275), (b[0], b[1], .285), .034, .200, wood)
    S.emit("Bed_Frame_Carved")
    M = K.Solid(bed_map); M.box((0, LEN / 2, .40), (2 * HW - .03, LEN - .02, .34), linen, .03); M.emit("Bed_Mattress")

    def cloth(name, a0, a1, b0, b1, na, nb, lift, th, col, paint=None, wave=.004, off=.070):
        S = K.Solid(); P = []; dr = K._bed_drape(HW, LEN, .60, off, -9.0, .050)
        for i in range(na + 1):
            row = []
            for j in range(nb + 1):
                b = b0 + (b1 - b0) * j / nb; a = a0 + (a1 - a0) * i / na; out = max(abs(a) - HW, b - LEN, 0); h = lift + .004 * math.sin(5 * a + 3 * b) + wave * math.sin(24 * (b if abs(a) > HW else a)) * min(1, out / .1); row.append(bed_map(dr(a, b, h)))
            P.append(row)
        S.sheet(P, th, col, paint=paint, under_paint=paint); return S, P
    S, _ = cloth("Bed_Sheet", -(HW + .40), HW + .36, .02, .74, 46, 14, .004, .010, linen, wave=.010, off=.045); S.emit("Bed_Sheet")
    na, nb = 64, 56; band = lambda i, j: bands[int(j * 23 / nb) % len(bands)]
    S, P = cloth("Bed_Blanket_Woven", -(HW + .44), HW + .40, .56, LEN + .190, na, nb, .018, .014, bands[0], band); T = [p[0] for p in P]
    S.limb(R._smoothed([(p[0], p[1] + .004, p[2] + .008) for p in T[6:-6:3]], 3), (.024, .017), roll, 8)
    for row in ([p[-1] for p in P][8:-8], P[0][3:-3], P[-1][3:-3]):             # the fringe
        for p in row: S.tube([(p[0], p[1], p[2] + .006), (p[0], p[1] - .002, p[2] - .044)], .0052, bands[4], 5)
    S.emit("Bed_Blanket_Woven")
    S = K.Solid(); rng = random.Random(6); K._pillow(S, -.365, 3.980, .745, .69, .46, .190, rng, floral, .32, .04, .30, 1); K._pillow(S, .355, 3.985, .745, .66, .46, .190, rng, floral, .32, -.04, .30, -1); S.emit("Bed_Pillows")

    def lie(E, px, py, up=.014):                                                # the spot of the blanket the picture shows there
        z = .62
        for _ in range(6): p = E.at(px, py, z=z); near = sorted((math.dist(p[:2], q[:2]), q[2]) for r in P for q in r)[:4]; z = sum(q / (d + 1e-3) for d, q in near) / sum(1 / (d + 1e-3) for d, q in near) + up
        return p
    S = K.Solid(); N = 26; r = .0125; bead = lambda c, col: S.lathe((c[0], c[1], c[2] - r), [(0, 0), (r * .7, r * .25), (r, r), (r * .7, r * 1.75), (0, 2 * r)], col, 9, 'Z', True)
    loop = [(1238 + 80 * math.cos(6.2832 * k / N + .55), 888 + 40 * math.sin(6.2832 * k / N + .55) + 12 * math.cos(6.2832 * k / N + .55)) for k in range(N)]
    for k, q in enumerate(loop): bead(lie(C7, *q), rosary if k % 9 else brass)
    S.tube([lie(C7, *q, up=.012) for q in loop + loop[:1]], .0030, rosary, 5); tail = [(1322, 932), (1345, 946), (1367, 957), (1388, 966)]
    for q in tail: bead(lie(C7, *q), rosary)
    S.tube([lie(C7, *q, up=.012) for q in tail], .0030, rosary, 5); a, b = lie(C7, 1398, 970), lie(C7, 1462, 1018); beam(S, a, b, .016, .010, brass); m = mix(a, b, .36); d = K._unit(K._sub(b, a)); beam(S, (m[0] - d[1] * .026, m[1] + d[0] * .026, m[2]), (m[0] + d[1] * .026, m[1] - d[0] * .026, m[2]), .016, .010, brass); S.emit("Rosary")
    return P


# ── the altar ────────────────────────────────────────────────────────────────
ALTAR_Z = .885


def make_altar(wood, wood2, lace, brass, gold, ivory):
    S = K.Solid(); x0, y0, y1, top = 1.600, .915, 1.985, ALTAR_Z
    block(S, x0 + .020, XE, y0 + .015, y1 - .015, .110, top - .032, wood); block(S, x0 - .025, XE, y0 - .030, y1 + .030, top - .034, top, wood2, .008)
    for y in (y0 + .045, y1 - .045): block(S, x0, x0 + .070, y - .045, y + .045, 0, top - .034, wood); block(S, XE - .070, XE, y - .045, y + .045, 0, top - .034, wood)
    F = Face((x0 + .020, y1 - .090, .110), (x0 + .020, y0 + .090, .110), (x0 + .020, y0 + .090, top - .034), (x0 + .020, y1 - .090, top - .034), (-1, 0, 0)); zt = lambda z: (z - .110) / (top - .144)
    F.panel(S, 0, 1, zt(.110), zt(.158), 0, .016, wood); F.panel(S, 0, 1, zt(.472), zt(.500), 0, .012, wood); F.panel(S, 0, 1, zt(.815), 1, 0, .012, wood)
    for a, b in ((.172, .462), (.510, .806)):
        F.panel(S, .008, .992, zt(a), zt(b), 0, .014, wood2, .5)
        for s in (.20, .80): F.knob(S, s, zt((a + b) / 2), .014, .0190, brass)
    S.emit("Altar_Chest")
    L = K.Solid(); n_ = 24; L.sheet([[(x, y0 - .020 + (y1 - y0 + .030) * j / n_, top + .003) for j in range(n_ + 1)] for x in (x0 - .018 + .034 * i for i in range(9))], .005, lace)
    for j in range(22): y = y0 + .030 + (y1 - y0 - .050) * j / 21; h = .026 + .012 * (j % 2); slab(L, [(x0 - .028, y - .024, top + .003), (x0 - .028, y + .024, top + .003), (x0 - .028, y + .010, top - h), (x0 - .028, y - .010, top - h)], (1, 0, 0), .004, lace)
    slab(L, [(x0 + .02, y0 - .034, top + .003), (XE - .04, y0 - .034, top + .003), (XE - .07, y0 - .034, top - .10), (x0 + .175, y0 - .034, top - .215), (x0 + .150, y0 - .034, top - .235), (x0 + .125, y0 - .034, top - .205), (x0 + .05, y0 - .034, top - .09)], (0, 1, 0), .005, lace); L.emit("Altar_Lace")
    z = top + .0055; V = K.Solid(); x, y = 1.800, 1.880; g = (.36, .38, .24, 1.0); h = .185
    V.lathe((x, y, z), [(0, 0), (.034, 0), (.036, .006), (.030, .016), (.040, .040), (.052, .080), (.046, .112), (.028, .140), (.027, .160), (.038, h), (.034, h), (.022, .158), (0, .150)], g, 20, 'Z', True); V.emit("Altar_Vase"); rng = random.Random(3); green = (.26, .34, .22, 1.0); V = K.Solid()
    tips = ((757, 455), (774, 415), (797, 392), (828, 402), (860, 385), (894, 392), (925, 412), (940, 448), (922, 480), (784, 490), (812, 440), (872, 430), (902, 455), (842, 470)); bl = ((767, 430, 13), (794, 405, 14), (822, 425, 17), (857, 400, 15), (888, 412, 16), (917, 432, 14), (804, 462, 17), (842, 452, 22), (878, 462, 19), (910, 470, 14), (782, 470, 13), (864, 432, 14))
    foliage(V, C3, (x, y, z + h * .97), tips, green, rng, None, .024, [(a, b, r, k) for k, (a, b, r) in enumerate(bl)]); V.emit("Altar_Flowers")
    B = K.Solid(); c = (1.700, 1.790, z); B.lathe(c, [(0, 0), (.024, 0), (.026, .006), (.044, .034), (.050, .054), (.046, .054), (.038, .034), (0, .016)], (.40, .30, .18, 1.0), 20, 'Z', True)
    for k in range(9): t = 2.4 * k; q = .010 + .0030 * k; B.lathe((c[0] + q * math.cos(t), c[1] + q * math.sin(t), z + .044), [(0, 0), (.009, .004), (.011, .012), (.007, .021), (0, .023)], ivory, 8, 'Z', True)
    B.emit("Altar_Things"); glass = (.86, .84, .78, 1.0); lights = []
    for k, (y, h, r, wax) in enumerate(((1.690, .300, .0370, (.93, .87, .74, 1.0)), (1.512, .305, .0390, (.93, .87, .74, 1.0)), (1.368, .215, .0350, (.72, .24, .20, 1.0)), (1.262, .190, .0330, (.93, .87, .74, 1.0)))):
        C = K.Solid(); x = 1.795; candle(C, x, y, z, h, r, glass, wax, .88); C.emit(f"Altar_Votive_{k}"); lights.append((x, y, z + h * .88))
    x, y, h = 1.790, 1.105, .425; f = K.Solid(lambda p: (x - p[1], y - p[0], z + p[2])); f.box((0, 0, .020), (.150, .105, .040), wood2, .004); f.box((0, 0, .056), (.105, .075, .034), wood2, .003); f.emit("Altar_Crucifix_Base")
    T = K.Solid(); at = lambda p: (x - p[1], y - p[0], z + .072 + p[2]); R.crucifix(T, at, h - .072, wood=wood, metal=brass); T.emit("Altar_Crucifix")
    t = .16; framed("Altar_Memory_0", lambda p: (1.830 + (p[2] + .090) * math.sin(t) - p[1], .965 - p[0], z + .090 * math.cos(t) + .003 + p[2] * math.cos(t)), .150, .180, 'man', .015, .016, wood2, 3, foot=True)
    w, h = .490, .680; o = (XE - .003, 1.415, 1.655); framed("Altar_Guadalupe", lambda p: (o[0] - p[1], o[1] - p[0], o[2] + p[2]), w, h, 'house', .052, .030, gold, 4, relief=False)
    k = (w - .13) / .36; R.make_guadalupe("Altar_Guadalupe_Print", lambda p: (o[0] - .014 - p[1] * .20, o[1] - p[0] * k, o[2] + p[2] * 1.04)); return lights


# ── the dresser of photographs, the lace at the window ───────────────────────
DRESS_Z = .835


def make_dresser(wood, wood2, lace, brass, frame, ivory, green):
    S = K.Solid(); x1, y0, y1, top = -1.455, 2.420, 3.565, DRESS_Z
    block(S, XW, x1 - .014, y0 + .012, y1 - .012, .075, top - .030, wood); block(S, XW, x1 + .022, y0 - .022, y1 + .022, top - .032, top, wood2, .007)
    for y in (y0 + .042, y1 - .042): block(S, x1 - .070, x1, y - .042, y + .042, 0, top - .032, wood); block(S, XW, XW + .070, y - .042, y + .042, 0, top - .032, wood)
    F = Face((x1 - .014, y0 + .084, .075), (x1 - .014, y1 - .084, .075), (x1 - .014, y1 - .084, top - .032), (x1 - .014, y0 + .084, top - .032), (1, 0, 0)); zt = lambda z: (z - .075) / (top - .107)
    F.panel(S, 0, 1, 0, zt(.105), 0, .010, wood)
    for a, b in ((.118, .335), (.350, .568), (.583, .792)):
        F.panel(S, .006, .994, zt(a), zt(b), 0, .012, wood2, .5)
        for s in (.17, .83): F.knob(S, s, zt((a + b) / 2), .012, .0175, brass)
    S.emit("Dresser"); z = top + .0055; L = K.Solid(); m = 26; L.sheet([[(x, y0 - .020 + (y1 - y0 - .02) * j / m, top + .003) for j in range(m + 1)] for x in (-1.500, -1.60, -1.70, -1.80, -1.885)], .005, lace)
    for j in range(24): y = y0 + .010 + (y1 - y0 - .06) * j / 23; slab(L, [(-1.505, y - .022, top + .004), (-1.505, y + .022, top + .004), (-1.478 + .008 * (j % 2), y, top + .004)], (0, 0, 1), .004, lace)
    slab(L, [(-1.860, y0 - .026, top + .003), (-1.470, y0 - .026, top + .003), (-1.500, y0 - .026, top - .09), (-1.560, y0 - .026, top - .19), (-1.615, y0 - .026, top - .30), (-1.650, y0 - .026, top - .345), (-1.690, y0 - .026, top - .29), (-1.760, y0 - .026, top - .18), (-1.825, y0 - .026, top - .08)], (0, 1, 0), .005, lace); L.emit("Dresser_Runner")
    T = K.Solid(); c = (-1.640, 2.500); T.box((c[0], c[1], z + .036), (.150, .245, .072), (.42, .34, .22, 1.0), .005); T.box((c[0], c[1], z + .083), (.160, .255, .020), (.50, .40, .26, 1.0), .007); T.lathe((c[0], c[1], z + .092), [(0, 0), (.007, 0), (.005, .008), (.012, .018), (0, .028)], brass, 10); T.emit("Dresser_JewelBox")
    for k, (x, y, w, h, kind, a) in enumerate(((-1.690, 2.655, .175, .235, 'man', .10), (-1.660, 2.935, .250, .185, 'couple', -.06), (-1.760, 3.150, .195, .270, 'man', .02), (-1.770, 3.520, .120, .160, 'child', -.05))):
        t = .17; ca, sa = math.cos(a), math.sin(a); base = z + .003
        def xf(p, x=x, y=y, h=h, ca=ca, sa=sa, t=t): u, v, q = p[0], p[1] - (p[2] + h / 2) * math.sin(t), (p[2] + h / 2) * math.cos(t); return (x + v * ca - u * sa, y + u * ca + v * sa, base + q)
        framed("Photo_%d" % k, xf, w, h, kind, .017, .016, frame, 21 + k, foot=True)
    V = K.Solid(); x, y = -1.640, 3.345; V.lathe((x, y, z), [(0, 0), (.026, 0), (.028, .006), (.024, .014), (.040, .048), (.044, .072), (.026, .104), (.024, .118), (.034, .132), (.030, .132), (.019, .116), (0, .108)], (.42, .36, .26, 1.0), 18, 'Z', True)
    tips = ((955, 470), (972, 440), (990, 425), (1010, 415), (1032, 430), (1045, 455), (1020, 470), (985, 465)); bl = ((960, 455, 10), (980, 430, 11), (1002, 420, 11), (1025, 440, 11), (1040, 462, 10), (995, 450, 12), (972, 470, 10), (1012, 468, 11))
    foliage(V, C2, (x, y, z + .128), tips, green, random.Random(9), None, .015, [(a, b, r, k) for k, (a, b, r) in enumerate(bl)]); V.emit("Dresser_Flowers")


# ── the nightstand ───────────────────────────────────────────────────────────
def make_nightstand(wood, wood2, lace, brass, ivory, shade):
    S = K.Solid(); x0, y0, y1, top = 1.590, 2.585, 3.075, .755
    block(S, x0 + .014, XE, y0 + .012, y1 - .012, .100, top - .028, wood); block(S, x0 - .022, XE, y0 - .022, y1 + .022, top - .030, top, wood2, .006)
    for y in (y0 + .035, y1 - .035): block(S, x0, x0 + .055, y - .035, y + .035, 0, top - .030, wood); block(S, XE - .055, XE, y - .035, y + .035, 0, top - .030, wood)
    F = Face((x0 + .014, y1 - .070, .100), (x0 + .014, y0 + .070, .100), (x0 + .014, y0 + .070, top - .030), (x0 + .014, y1 - .070, top - .030), (-1, 0, 0)); zt = lambda z: (z - .100) / (top - .130)
    F.panel(S, 0, 1, 0, zt(.140), 0, .012, wood); F.panel(S, .015, .985, zt(.555), zt(.705), 0, .013, wood2, .5); F.knob(S, .50, zt(.630), .013, .0165, brass); F.panel(S, .015, .985, zt(.155), zt(.535), 0, .012, wood2, .4); F.panel(S, .13, .87, zt(.205), zt(.485), .012, .019, wood, .4); F.knob(S, .070, zt(.42), .012, .0110, brass); S.emit("Nightstand")
    L = K.Solid(); L.sheet([[(x, y0 - .020 + .43 * j / 14, top + .0025) for j in range(15)] for x in (1.60, 1.70, 1.80, 1.885)], .004, lace); y = y0 - .026; slab(L, [(1.600, y, top + .003), (1.850, y, top + .003), (1.815, y, top - .070), (1.750, y, top - .150), (1.722, y, top - .178), (1.695, y, top - .145), (1.635, y, top - .060)], (0, 1, 0), .005, lace); L.emit("Nightstand_Doily")
    z = top + .0045; x, y = 1.735, 2.815; S = K.Solid(); S.lathe((x, y, z), [(0, 0), (.058, 0), (.058, .012), (.040, .022), (.026, .034), (.030, .050), (.046, .076), (.047, .098), (.032, .122), (.020, .134), (.024, .144), (.014, .152), (.010, .170), (.010, .270), (0, .272)], (.30, .21, .15, 1.0), 22, 'Z', True); S.emit("Lamp_Base")
    S = K.Solid(); a, b, z0, z1 = .138, .088, .262, .468; S.loft([[(x + e * math.cos(6.2832 * i / 28), y + e * math.sin(6.2832 * i / 28), z + q) for i in range(28)] for e, q in ((a * .965, z0 + .010), (a, z0), (b, z1), (b * .955, z1), (b * .90, z1 - .012), (.012, z1 - .014))], shade); S.lathe((x, y, z + z1 - .014), [(0, 0), (.006, 0), (.006, .020), (.009, .026), (0, .036)], brass, 9); S.emit("Lamp_Shade")
    T = K.Solid(); c = (1.700, 2.975, z); T.lathe(c, [(0, 0), (.026, 0), (.028, .005), (.052, .030), (.060, .050), (.056, .050), (.046, .030), (0, .014)], (.42, .32, .18, 1.0), 22, 'Z', True)
    for k in range(8): t = 2.4 * k; q = .012 + .0035 * k; T.lathe((c[0] + q * math.cos(t), c[1] + q * math.sin(t), z + .038), [(0, 0), (.007, .003), (.009, .010), (.006, .017), (0, .019)], ivory, 8, 'Z', True)
    T.emit("Nightstand_Bowl"); T = K.Solid(); T.box((1.690, 2.655, z + .021), (.135, .180, .034), ivory, .002, .10); [T.box((1.690, 2.655, z + q), (.145, .190, .005), (.30, .20, .15, 1.0), .002, .10) for q in (.003, .040)]; T.box((1.690 - .070, 2.655 - .007, z + .0215), (.006, .190, .042), (.30, .20, .15, 1.0), .002, .10); T.emit("Missal")
    return (x, y, z + .36)


# ── the chair, the rug, the slippers ─────────────────────────────────────────
def make_chair(wood, wool, mid=(-1.450, 1.235), turn=.296, size=.900):
    """the rocking chair as painted: turned posts and spindles, scrolled arms, the crocheted afghan over its back and its seat, a corner of it falling in front"""
    c, n = math.cos(turn), math.sin(turn); M = lambda p: (mid[0] + size * (p[0] * c - p[1] * n), mid[1] + size * (p[0] * n + p[1] * c), size * p[2])      # its own middle, +x where it looks
    S = K.Solid(M); xf, xb, w, sz = .255, -.225, .250, .400; turned = lambda x, y, z0, z1, r: S.lathe((x, y, z0), [(0, 0), (r * .8, 0), (r * .8, .02), (r * .55, .05), (r, (z1 - z0) * .35), (r * .6, (z1 - z0) * .62), (r * .85, (z1 - z0) * .75), (r * .55, (z1 - z0) * .85), (r * .8, z1 - z0), (0, z1 - z0)], wood, 12, 'Z', True)
    for s in (-1, 1):
        y = s * w; S.limb([(-.44 + .94 * i / 18, y, .026 + .26 * ((i / 18 - .47) ** 2)) for i in range(19)], (.021, .026), wood, 8, (0, 0, 1), False)
        turned(xf, y, .045, sz, .030); turned(xf, y, sz, .655, .027); beam(S, (xb, y, .05), (xb - .02, y, sz), .046, .046, wood, (1, 0, 0)); beam(S, (xb - .02, y, sz - .02), (xb - .175, y, 1.030), .050, .052, wood, (1, 0, 0))
        for k in range(4): x = xb + .075 + (xf - xb - .13) * k / 3; turned(x, y, sz, .645, .0135)
        S.limb([(xb - .085 + (xf - xb + .15) * i / 12, y * 1.02, .668 + .010 * math.sin(3.1416 * i / 12) - .012 * (i == 12)) for i in range(13)], [(.030, .021)] * 3 + [(.036, .023)] * 8 + [(.034, .030), (.026, .024)], wood, 12, (0, 0, 1), False)
        beam(S, (xb, y, .185), (xf, y, .185), .024, .026, wood)
    block(S, xb - .040, xf + .045, -w - .03, w + .03, sz - .030, sz + .005, wood, .010)
    for x in (xf, xb): S.limb([(x, -w + 2 * w * i / 10, .200) for i in range(11)], [(.012 + .008 * math.sin(3.1416 * i / 10),) * 2 for i in range(11)], wood, 9, (0, 0, 1), False)
    beam(S, (xb - .172, -w - .02, 1.000), (xb - .172, w + .02, 1.000), .034, .110, wood)
    for k in range(5): y = -w + .085 + (2 * w - .17) * k / 4; beam(S, (xb - .02, y, sz), (xb - .166, y, .96), .045, .016, wood, (1, 0, 0))
    S.emit("Rocker_Chair"); band = lambda i, j: wool[(i // 4) % len(wool)] if (i + 2 * (j % 2)) % 4 else wool[1]; A = K.Solid(M); n_, m = 30, 56; P = []
    for i in range(n_ + 1):                                                     # one cloth: from behind the crest down the back, over the seat and off its edge
        t = i / n_; y = -.200 + .415 * t; row = []; end = .30 + .115 * math.sin(3.1416 * min(1, .25 + .9 * t))
        path = [(xb - .235, .66), (xb - .230, .90), (xb - .205, 1.048), (xb - .168, 1.072), (xb - .128, 1.045), (xb - .085, .84), (xb - .030, .62), (xb + .030, .470), (xb + .11, sz + .036), (xf - .06, sz + .034), (xf + .030, sz + .026), (xf + .068, sz - .02), (xf + .080, sz - end)]
        d = [0]; [d.append(d[-1] + math.dist(a, b)) for a, b in zip(path, path[1:])]
        for j in range(m + 1):
            u = d[-1] * j / m; k = min(len(d) - 2, max(q for q in range(len(d)) if d[q] <= u + 1e-9)); f = (u - d[k]) / (d[k + 1] - d[k]); x, z = (path[k][q] + (path[k + 1][q] - path[k][q]) * f for q in (0, 1)); row.append((x + .007 * math.sin(19 * y + 5 * u), y + .010 * math.sin(6 * u), z + .006 * math.sin(23 * y - 7 * u)))
        P.append(row)
    A.sheet(P, .018, wool[0], paint=band, under_paint=band); return A.emit("Rocker_Afghan")


def make_slippers(col, sole):
    for k, (m, a) in enumerate((((.585, 2.200), .30), ((.700, 2.225), .22))):
        L = .245; d = (math.sin(a), -math.cos(a), 0); s = (d[1], -d[0], 0); S = K.Solid(lambda p: (m[0] + d[0] * p[1] + s[0] * p[0], m[1] + d[1] * p[1] + s[1] * p[0], .016 + p[2])); o = lambda t: (.040 + .010 * math.sin(3.1416 * min(1, t * 1.05)) + .004 * t) * (1 if .04 < t < .96 else .72)
        n = 20; outline = [(o(i / n), -L / 2 + L * i / n) for i in range(n + 1)] + [(-o(i / n), -L / 2 + L * i / n) for i in range(n, -1, -1)]; S.prism(outline, 0, .018, sole, 'Z'); P = []
        for i in range(11):
            t = .40 + .58 * i / 10; w = o(t); h = .062 - .040 * ((t - .40) / .58) ** 2; P.append([(w * math.cos(q), -L / 2 + L * t, .016 + h * math.sin(q)) for q in [3.1416 * j / 10 for j in range(11)]])
        S.sheet(P, .008, col); S.limb([(o(.03) * .7, -L / 2 + .004, .024), (0, -L / 2 - .002, .034), (-o(.03) * .7, -L / 2 + .004, .024)], (.008, .012), col, 6); S.emit(f"Slipper_{'+1' if k else '-1'}")
