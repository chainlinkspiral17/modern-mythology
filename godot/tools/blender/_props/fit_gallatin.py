# _props/fit_gallatin.py
# ════════════════════════════════════════════════════════════════
# GALLATIN, THE SOUTH END, FITTED (draft 1, 2026-12-25) to the painting
# of angle 1 (plans/v6_water_tower.json): the fall of the ground to the
# lot, the pale brick houses, the water tower, the van, the few big
# things in the lot, each where that painting has it. What nothing in
# the paintings touches still comes from deep_gallatin / deep_works.
# Blender metres, Z up; "z" in a comment is Godot's (= -y).
# ════════════════════════════════════════════════════════════════
import math
import random
from . import deep_out as O
from . import deep_works as W
from . import deep_gallatin as G
from .deep_works import Shape, shade, lerp, STEEL, GREY, DARK, BLACK, WHITE, CREAM, YELLOW, RUST

BRICK = (.74, .64, .52, 1.); ROOF = (.33, .27, .24, 1.); BARK = (.36, .29, .23, 1.); IRON = (.22, .22, .23, 1.); PAVE = (.60, .57, .53, 1.); PALE = (.80, .81, .80, 1.)


def sm(a, b, v):
    t = max(0., min(1., (v - a) / (b - a))); return t * t * (3 - 2 * t)


# ── the ground ──
def fall(x, y):
    """the avenue runs down to the lot: level as far as z 26, 1.1 m lower at the fence (that is where the painting's kerbs, pole, wheels and
    fence foot stand); less so to the east, and west of the van the strip comes up level again"""
    d = 1.15 * sm(26., 41., -y); k = 1 - .45 * sm(7., 14., x) - .35 * sm(16., 30., x) if x > 0 else 1 - .87 * sm(10.6, 16.2, -x); return -d * k


def pad(x, y): return -.44 - .17 * (-y - 34.54)


def ground(x, y):
    """fall(), and under the van the verge it stands on, a little proud of the road"""
    w = sm(4.6, 5.8, -x) * (1 - sm(9.4, 11., -x)) * sm(31.6, 33.4, -y); return lerp(fall(x, y), pad(x, y), w)


def lot(x, y):
    """the lot's own level: from the fence's foot to 0.5 m under the houses' lawns"""
    return lerp(ground(x, -40.), -.50, sm(40., 52., -y))


def bend(objs, f):
    """moves every point of finished meshes: f(x, y, z) -> (x, y, z)"""
    for o in objs:
        if o is None: continue
        for v in o.data.vertices: v.co = f(*v.co)
        o.data.update()


def named(*starts):
    import bpy
    return [o for o in bpy.data.objects if o.type == 'MESH' and any(o.name.startswith(n) for n in starts)]


def settle(*starts): bend(named(*starts), lambda x, y, z: (x, y, z + ground(x, y)))


# ── the houses ──
def house(name, x0, x1, z0, z1, front, *, H=3.75, ridge=None, kind='gable', wins=(), door=None, porch=None, detail=1, seed=1, wall=BRICK, roof=ROOF, e=.36, back=True):
    """a low pale brick house. x0..x1, z0..z1 are its walls in Godot's x and z, front 'W' or 'E' the way it faces. H the walls' height, ridge the
    height of the ridge ('gable': along the street, 'hip'). wins: (z, sill, width, height) on the front; door: z; porch: (z0, z1, depth, height)"""
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; w, d = z1 - z0, x1 - x0; hu, hv = w / 2, d / 2; r = random.Random(seed); f = '-X' if front == 'W' else '+X'; U = (lambda z: z - cz) if front == 'W' else (lambda z: cz - z)
    S = O.Shape(O._house_frame(cx, -cz, 0., f)); F = S.sub(lambda q: (q[0], hv + q[1], q[2])); B = S.sub(lambda q: (-q[0], -hv - q[1], q[2])); L = S.sub(lambda q: (-hu - q[1], q[0], q[2])); R = S.sub(lambda q: (hu + q[1], -q[0], q[2])); p = ((ridge or H + hv * .42) - H - .17) / hv
    S.box(-hu + .03, hu - .03, -hv + .03, hv - .03, -.9, .02, O.dim(wall, .8), skip=('-z', '+z'))
    hf = [(U(z), s, ww, hh) for z, s, ww, hh in wins]; hd = [(U(door), .02, .95, 2.2)] if door is not None else []; hb = [(-hu * .5, .95, 1.2, 1.2), (hu * .45, 1.0, 1.0, 1.1)] if back else []
    O._wall(F, -hu, hu, 0., H, hf + hd, 'brick', wall, detail, r); O._wall(B, -hu, hu, 0., H, hb, 'brick', wall, detail, r); [O._wall(q, -hv, hv, 0., H, [], 'brick', wall, detail, r) for q in (L, R)]
    for a, s, ww, hh in hf + ([] if detail == 0 else []):
        O._window(F, a, s, ww, hh, rnd=r, detail=detail, kind='blind'); F.box(a - ww / 2 - .08, a + ww / 2 + .08, 0., .07, s - .10, s, O.TRIM, skip=('-v',)); [F.box(q, q + .07, 0., .03, s, s + hh + .07, O.TRIM, skip=('-v',)) for q in (a - ww / 2 - .07, a + ww / 2)]; F.box(a - ww / 2 - .07, a + ww / 2 + .07, 0., .03, s + hh, s + hh + .07, O.TRIM, skip=('-v',))
        if ww > 1.3: F.box(a - .06 + ww * .16 * (1 if front == 'E' else -1), a + ww * .16 * (1 if front == 'E' else -1), -.10, -.02, s, s + hh, O.TRIM)
    for a, s, ww, hh in hb: O._window(B, a, s, ww, hh, rnd=r, detail=min(1, detail))
    if hd: a = hd[0][0]; O._door(F, a, .02, .95, 2.2, (.50, .33, .24, 1.), detail, lite=False); [F.box(q, q + .06, 0., .03, 0., 2.28, O.TRIM, skip=('-v',)) for q in (a - .535, a + .475)]; F.box(a - .535, a + .535, 0., .03, 2.22, 2.28, O.TRIM, skip=('-v',))
    T = S.sub(lambda q: (q[1], q[0], q[2]))
    if kind == 'gable': O._roof_gable(T, hv, H, p, -hu, hu, roof, detail, e=e, rake=.40); [O._gable_wall(q, hv, H, p, 'flat', O.dim(wall, .92), detail, vent=False) for q in (L, R)]
    else: O._roof_hip(S, -hu, hu, -hv, hv, H, ((ridge or H + min(hu, hv) * .45) - H - .17) / (min(hu, hv)), roof, detail, e=e)
    if porch:
        a, b = sorted((U(porch[0]), U(porch[1]))); dp, hp = porch[2], porch[3]; S.prism([(hv, hp + .05), (hv + dp, hp - .05), (hv + dp, hp - .17), (hv, hp - .07)], 'u', a, b, (.50, .47, .44, 1.)); n = max(3, int((b - a) / .22))
        [S.prism([(hv, hp + .07), (hv + dp, hp - .03), (hv + dp, hp - .06), (hv, hp + .04)], 'u', lerp(a, b, i / n) - .018, lerp(a, b, i / n) + .018, (.56, .53, .50, 1.)) for i in range(n + 1)] if detail else None
        for u in (a + .06, b - .06):
            for v in ((hv + dp - .10, hv + dp - .32) if detail else (hv + dp - .1,)): S.box(u - .055, u + .055, v - .055, v + .055, -.1, hp - .12, IRON)
            S.box(u - .13, u + .13, hv + dp - .42, hv + dp + .0, -.2, .14, G.CONCRETE)
        S.box(a - .1, a + 1.25 if front == 'W' else b, hv, hv + dp + .1, -.25, .07, G.CONCRETE) if detail else None
    S.emit(name); return S


# ── the water tower ──
def tower(name, x, y, z0=0., R=4.10):
    """sixty-two feet (18.9 m) to its crown: a welded tank, dome above and bowl below, on six splayed tube legs with two rings of struts and crossed
    rods, a pipe up the middle on a round concrete foot, a railed walk round the tank; HARMONY CREEK in one line over a band with the river,
    on the side to the avenue; on the crown a small railed deck with a lattice mast"""
    s = Shape(name, angle=40); T = Shape(name + "_Tank", angle=40); L = Shape(name + "_Letters"); TK, BL = G.TANK, G.PAINT_BLUE; z1, z2, top = 13.80, 16.30, 18.80
    rad = lambda z: lerp(4.95, R - .06, (z - .3) / (z1 - .3)); leg = lambda a, z, o=0.: (x + (rad(z) + o) * math.cos(a), y + (rad(z) + o) * math.sin(a), z0 + z); A = [math.pi / 3 * i for i in range(6)]
    bowl = [(R * math.sin(math.pi / 2 * i / 8) if i else 0., z1 - 2.15 * math.cos(math.pi / 2 * i / 8)) for i in range(9)]; dome = [(R * math.cos(math.pi / 2 * i / 9) ** .85, z2 + (top - z2) * math.sin(math.pi / 2 * i / 9)) for i in range(1, 9)] + [(0, top)]
    T.lathe(bowl + [(R, lerp(z1, z2, i / 4)) for i in range(1, 5)] + dome, TK, 56, 'z', (x, y, z0)); [T.lathe([(R - .02, z - .04), (R + .02, z - .025), (R + .02, z + .025), (R - .02, z + .04)], shade(TK, .88), 56, 'z', (x, y, z0), loop=True) for z in (z2 + .02,)]
    F = lambda u, v: (x - R * math.sin(u / R), y + R * math.cos(u / R), z0 + v); up = lambda p: (p[0] - x, p[1] - y, 0); [G.words(L, w_, lambda u, v, k=k_: F(u, 15.65 + (v - 15.65) * .83 / k), u_, 15.65, k_, gap=.17, col=BL, t=.03, lift=.012, out=up) for w_, u_, k_ in (("HARMONY", -1.667, .769), ("CREEK", 2.65, .739))]
    # the band: blue water, two dark wooded banks, a pale river that winds between them
    band = lambda P, c, lift, t=.010: L.panel(P, F, t, c, lift=lift, out=up, step=.35); q = lambda P: [(u, v - .42) for u, v in P]; band(q([(-4.6, 14.42), (4.6, 14.42), (4.6, 15.0), (2.5, 15.42), (.6, 15.62), (-1.6, 15.60), (-4.6, 15.0)]), (.18, .44, .62, 1.), .006)
    for k in (-1, 1): h = q([(k * .75, 15.02), (k * 4.55, 14.92), (k * 4.55, 15.30), (k * 3.2, 15.45), (k * 2.2, 15.72), (k * 1.3, 15.30)]); band(h if k > 0 else h[::-1], (.16, .34, .26, 1.), .012)
    E = q([(1.2, 15.60), (.1, 15.50), (-.25, 15.25), (.5, 14.98), (.95, 14.72), (.2, 14.44), (-1.7, 14.44), (-.2, 14.74), (-.1, 14.92), (-1.0, 15.18), (-.75, 15.50), (.2, 15.66)]); band(E[::-1], PALE, .018)
    # legs, feet, struts, crossed rods
    for i, a in enumerate(A):
        b = A[(i + 1) % 6]; s.rod(leg(a, .05), leg(a, z1 - .02, -.03), .30, TK, 14, r2=.27); s.lathe([(0, -.6), (.80, -.6), (.80, .10), (.66, .20), (0, .20)], G.CONCRETE, 14, 'z', (leg(a, 0)[0], leg(a, 0)[1], z0))
        for z in (3.9, 8.6): s.rod(leg(a, z), leg(b, z), .12, TK, 8); s.lathe([(0, -.13), (.36, -.13), (.36, .13), (0, .13)], TK, 12, 'z', leg(a, z))
        for za, zb in ((.5, 3.8), (4.0, 8.5), (8.7, 13.0)): [s.rod(leg(p, za), leg(q, zb), .050, STEEL, 6) for p, q in ((a, b), (b, a))]
    for z in (3.9, 8.6): [s.rod((x + .4 * math.cos(a), y + .4 * math.sin(a), z0 + z), leg(a, z), .045, STEEL, 5) for a in A]
    s.lathe([(0, -.4), (1.45, -.4), (1.45, .85), (1.30, 1.0), (.62, 1.05), (.50, 1.15), (.50, 11.7), (0, 11.95)], [G.CONCRETE] * 3 + [TK] * 5, 24, 'z', (x, y, z0))
    # the walk round the tank
    s.lathe([(R - .02, z1 - .10), (R + .66, z1 - .10), (R + .66, z1 + .04), (R - .02, z1 + .04)], STEEL, 56, 'z', (x, y, z0), loop=True); p = lambda a, r, z: (x + r * math.cos(a), y + r * math.sin(a), z0 + z)
    for i in range(24): a = 2 * math.pi * i / 24; s.rod(p(a, R + .62, z1), p(a, R + .62, z1 + .62), .032, STEEL, 6); s.bar(p(a, R + .60, z1 - .10), p(a, R - .10, z1 - .50), .05, .08, STEEL, up=(math.cos(a), math.sin(a), .4))
    [s.tube([p(2 * math.pi * i / 56, R + .62, z1 + z) for i in range(56)], .034, STEEL, 6, loop=True) for z in (.33, .62)]
    # the ladder up the front leg at the avenue's west side
    a = A[2]; tu = (-math.sin(a), math.cos(a)); P = lambda z, o, k: (leg(a, z, o)[0] + tu[0] * k, leg(a, z, o)[1] + tu[1] * k, z0 + z); [s.rod(P(2.4, .46, k), P(z1 + .9, .46, k), .034, STEEL, 6) for k in (-.22, .22)]; [s.rod(P(2.6 + .36 * i, .46, -.22), P(2.6 + .36 * i, .46, .22), .020, STEEL, 5) for i in range(33)]
    for i in range(6): z = 4.6 + 1.7 * i; s.tube([P(z, .46 + v, u) for u, v in ((-.34, 0), (-.34, .40), (0, .70), (.34, .40), (.34, 0))], .034, STEEL, 6)
    # the crown
    T.lathe([(0, top - .35), (1.45, top - .30), (1.45, top - .08), (0, top + .02)], STEEL, 28, 'z', (x, y, z0)); [T.rod(p(i * math.pi / 6, 1.42, top - .12), p(i * math.pi / 6, 1.42, top + .72), .032, STEEL, 6) for i in range(12)]; [T.tube([p(2 * math.pi * i / 28, 1.42, top + z) for i in range(28)], .034, STEEL, 6, loop=True) for z in (.32, .72)]
    q = [(x + .34 * math.cos(b), y + .34 * math.sin(b)) for b in (.5, .5 + 2.094, .5 + 4.189)]; [T.rod((u, v, z0 + top - .1), (u, v, z0 + top + 2.9), .045, GREY, 6) for u, v in q]
    for i in range(6): z = z0 + top + .15 + .46 * i; [T.rod((*q[k], z), (*q[(k + 1) % 3], z + .46), .028, GREY, 5) for k in range(3)]
    [T.box((q[k][0] * 1.0 + e, q[k][1], z0 + top + 2.45), (.18, .12, 1.1), GREY) for k, e in ((0, .16), (1, -.16), (2, .1))]; T.rod((x, y, z0 + top + 2.6), (x, y, z0 + top + 4.3), .032, GREY, 6); [T.rod((u, v, z0 + top + 2.8), (u, v, z0 + top + 3.5), .022, GREY, 5) for u, v in q[:2]]
    return [o.emit() for o in (s, T, L)]


# ── the lot ──
def digger(name, x, y, z, yaw=0.):
    """an excavator from behind its engine house: tracks, turntable, the big yellow house, a cab at its far side, the boom up and away along its
    own +x and the stick straight down again"""
    s = Shape(name, angle=40); Y = (.80, .56, .16, 1.); D = shade(Y, .82)
    with s.at((x, y, z), yaw):
        [s.prism([(-1.9, .1), (1.9, .1), (2.25, .45), (2.0, .85), (-2.0, .85), (-2.25, .45)], .55, DARK, 'y', (0, k * 1.15, 0)) for k in (-1, 1)]; s.lathe([(0, .7), (.9, .7), (.9, 1.05), (0, 1.05)], DARK, 18)
        s.box((-.45, 0, 2.05), (3.15, 2.5, 2.0), Y, ch=.12); [s.box((-1.55 + .75 * i, k * 1.26, 2.05), (.62, .03, 1.5), D, ch=.01) for i in range(4) for k in (-1, 1)]; s.box((.75, .80, 2.35), (1.3, .95, 2.0), shade(Y, .9), ch=.10); s.box((1.41, .80, 2.75), (.04, .8, 1.0), DARK, ch=0)
        q = lambda P, w, c, o=0.: s.prism(P, w, c, 'y', (0, o, 0))
        q([(1.05, 2.35), (1.35, 2.0), (2.55, 4.05), (3.95, 5.75), (3.75, 6.15), (3.35, 6.1), (2.1, 4.45)], .46, Y, -.35)            # the boom
        q([(3.55, 5.95), (3.95, 5.65), (4.15, 5.1), (4.95, 1.0), (4.55, .85), (4.0, 2.0), (3.55, 4.9)], .40, Y, -.35)                 # the stick
        q([(4.5, 1.25), (5.0, 1.15), (5.3, .3), (4.7, -.15), (3.9, .05), (4.05, .5)], 1.0, DARK, -.35); [s.rod((1.7, k, 2.0), (2.7, k, 4.0), .09, STEEL, 9) for k in (-.70, 0.)]; s.rod((2.6, -.35, 5.15), (3.7, -.35, 5.2), .09, STEEL, 9)
    return s.emit()


def loader(name, x, y, z, yaw=0.):
    """a yellow wheel loader, end on: the engine house, the glazed cab on it, big tyres, the bucket down in front"""
    s = Shape(name, angle=40); Y = (.80, .56, .16, 1.)
    with s.at((x, y, z), yaw):
        [s.wheel((a, k * 1.05, .75), .75, .55, out=k, n=20) for a in (-1.4, 1.4) for k in (-1, 1)]; s.box((-1.0, 0, 1.55), (2.6, 2.1, 1.25), Y, ch=.08); s.box((1.3, 0, 1.2), (2.0, 1.3, .7), Y, ch=.08); s.box((.15, 0, 2.85), (1.7, 1.75, .12), shade(Y, .7), ch=.03); s.box((.15, 0, 2.30), (1.45, 1.5, 1.0), DARK, ch=.03); [s.box((.15 + a, b, 2.30), (.12, .12, 1.05), Y) for a in (-.74, .74) for b in (-.76, .76)]
        [s.bar((1.2, k, 1.7), (2.9, k, .6), .16, .30, Y) for k in (-.6, .6)]; s.prism([(2.8, .1), (3.9, .1), (3.6, .35), (3.05, .55), (3.0, 1.2), (2.75, 1.1)], 2.5, DARK, 'y')
    return s.emit()


def shed(name, x, y, z, yaw, L=9.6, D=10.5, H=2.75, top=4.45):
    """a grey sheet-metal shed: ribbed walls, a pitched roof, a brick chimney, a vent in its gable, a door"""
    s = Shape(name, angle=30); C = (.62, .62, .60, 1.)
    with s.at((x, y, z), yaw):
        s.box((0, 0, H / 2), (L, D, H + .3), C, ch=0); [s.prism([(-D / 2, H), (D / 2, H), (0, top)], .12, C, 'x', (k * (L / 2 - .05), 0, 0)) for k in (-1, 1)]
        for k in (-1, 1): P = [(k * (D / 2 + .35), H - .12), (0, top + .02), (0, top + .20), (k * (D / 2 + .35), H + .06)]; s.prism(P if k > 0 else P[::-1], L + .7, (.66, .66, .66, 1.), 'x')
        [s.box((-L / 2 + .3 + .6 * i, k * (D / 2 + .02), H / 2), (.08, .05, H), shade(C, .9), ch=0) for i in range(int(L / .6)) for k in (-1, 1)]; [s.box((k * (L / 2 + .02), -D / 2 + .3 + .6 * i, H / 2), (.05, .08, H), shade(C, .9), ch=0) for i in range(int(D / .6)) for k in (-1, 1)]; s.box((L / 2 + .04, 0, top - .85), (.06, .7, .55), DARK, ch=0); s.box((-L * .02, 0, top + .35), (1.0, 1.0, 1.5), (.56, .38, .30, 1.), ch=0); s.box((-L * .02, 0, top + 1.12), (1.2, 1.2, .16), G.CONCRETE, ch=0)
    return s.emit()


def van(name, x, z, w=1.30, h=1.32, col=WHITE):
    """deep_works' cargo van, plain white, nose to the lot, on its own slope; as broad and tall as the painting has it"""
    obs = W.van(name, (0., 0., 0.), -90.0, col=col, band=col, rack=False); s = Shape(name + "_Roof_Rails"); [s.bar((k * .72, 2.45, 2.09), (k * .72, -.6, 2.09), .05, .05, DARK) for k in (-1, 1)]; [s.box((0, y, 2.09), (1.5, .06, .05), DARK, ch=0) for y in (2.3, 1.0, -.4)]; obs = list(obs) + [s.emit()]
    bend(obs, lambda a, b, c: (x + a * w, b - z, c * h + pad(x, b - z))); return obs


# ── trees that have to fill an outline ──
def from1(px, py, fwd):
    """the place in the world that angle 1's painting has at pixel px, py (2048 x 1152), fwd metres in front of its camera"""
    u, v = (px - 1024) / 921.8 * fwd, (576 - py) / 921.8 * fwd; c, s = math.cos(-.02), math.sin(-.02); up, ahead = v * c + s * fwd, fwd * c - v * s; sn, cs = math.sin(3.1), math.cos(3.1); X, Z = 2.2 + cs * u - sn * ahead, 12. - sn * u - cs * ahead; return X, -Z, 5.6 + up


def oak(name, x, z, z0, split, r, masses, detail=1, seed=1, lean=(0., 0.)):
    """an oak whose crown is given: masses (x, y, z, radius) in the world; a limb goes from the fork to each big one"""
    S = O.Shape(); q = random.Random(seed); y = -z; [leaves(S, m[:3], m[3], m[4], seed + i) for i, m in enumerate(masses) if len(m) > 4]; masses = [m for m in masses if len(m) == 4]; f = (x + lean[0], y + lean[1], z0 + split); S.tube([(x, y, z0 - .3), (x, y, z0 + .05), (lerp(x, f[0], .4), lerp(y, f[1], .4), z0 + split * .4), f], [r * 1.4, r * 1.2, r, r * .92], BARK, 10)
    for i, (a, b, c, k) in enumerate(masses):
        if i < 7: m = (lerp(f[0], a, .5), lerp(f[1], b, .5), lerp(f[2], c, .5) + .25); S.tube([f, m, (a, b, c)], [r * .58, r * .36, r * .14], BARK, 7)
        O._leaf_clump(S, (a, b, c), k, q, detail, fine=k > .6)
    S.emit(name)


def crown(x, z, zc, R, Rz, n, seed, k=.50):
    """masses for a round crown: n of them spread over a flattened ball"""
    r = random.Random(seed); out = [(x, -z, zc + Rz * .35, R * k * 1.25)]
    for i in range(n): w = 1 - (i + .5) * 1.7 / n; a = i * 2.39996 + r.uniform(-.3, .3); d = math.sqrt(max(0, 1 - w * w)); out.append((x + R * (1 - k * .8) * d * math.cos(a), -z + R * (1 - k * .8) * d * math.sin(a), zc + Rz * (1 - k * .8) * w, R * k * r.uniform(.82, 1.12)))
    return out


def leaves(S, at, r, yaw, seed, thin=.32):
    """one flat heap of leaves that faces a camera or stands against a wall: seen from there it has an outline and no edges inside it"""
    q = random.Random(seed); S.at(*at, yaw).blob((0., 0., 0.), (r, r * thin, r), q.choice(O.LEAF), q, .15, 2)


def from11(px, py, z):
    """the same for angle 11 (looks north from 9.5, 1.65, 35): where pixel px, py (of 2000 x 1125) meets the upright plane at z"""
    d = 35. - z; return 9.5 + (px - 1000) / 834. * d, -z, 1.65 + d * math.tan(math.atan((562.5 - py) / 834.) - .05)


def bush(S, x, y, z0, r, h, seed, detail=1):
    """a loose bush with leaves down to the ground: heaps in rings, wide at the foot, none of it a pot"""
    q = random.Random(seed); n = max(2, int(round(h / (r * .75)))); k = r * .58
    for j in range(n):
        t = (j + .5) / n; e = r * (1.0 - .55 * t * t) - k * .55; m = 5 if j < n - 1 else 3
        for i in range(m): a = 6.283 * (i + .5 * (j % 2)) / m + q.uniform(-.2, .2); O._leaf_clump(S, (x + e * math.cos(a), y + e * math.sin(a), z0 + k * .55 + (h - k * 1.35) * j / max(1, n - 1)), k * q.uniform(.9, 1.1), q, detail if detail else .5, flat=.95, fine=False)
    S.blob((x, y, z0 + h * .45), (r * .66, r * .66, h * .46), O.LEAF[2], q, .15, 1, flat_below=z0 - .1)
