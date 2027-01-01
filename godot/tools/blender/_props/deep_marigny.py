"""deep_marigny.py · a street of the old faubourgs of New Orleans round any room or bar: creole houses (from build_new_orleans_office), iron
galleries over the walk, oaks out of their beds, poles, cars, a dumpster, blocks and a wood to the horizon.
street() builds with the road at 0 and our own front at YF looking south, then drops the whole to `z`; turn=True stands it the other way round
(our front looks north) about the point (tx, ty). Houses are (x of the middle, width, kind, style)."""
import math, os, random, sys
for _p in (os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")), os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "locales"))):
    if _p not in sys.path: sys.path.insert(0, _p)
import bpy, bmesh
from .deep_works import Shape, shade, lerp
from . import deep_gallatin as G, deep_graustark as K, deep_out as O, deep_works as WK
from .deep_car import make_deep_car


def cut_ground(names, x0, x1, y0, y1):
    """a clean rectangle out of the town's lawns and asphalt, where a building stands"""
    for nm in names:
        o = bpy.data.objects.get(nm)
        if not o: continue
        me = o.data; bm = bmesh.new(); bm.from_mesh(me)
        for ax, q, lo, hi in ((0, x0, y0 - 3, y1 + 3), (0, x1, y0 - 3, y1 + 3), (1, y0, x0 - 3, x1 + 3), (1, y1, x0 - 3, x1 + 3)):
            bmesh.ops.bisect_plane(bm, geom=list({g: 0 for f in bm.faces if lo - 9 < f.calc_center_median()[1 - ax] < hi + 9 and abs(f.calc_center_median()[ax] - q) < 12 for g in (f, *f.edges, *f.verts)}), plane_co=(q, 0, 0) if ax == 0 else (0, q, 0), plane_no=(1, 0, 0) if ax == 0 else (0, 1, 0), dist=.0001)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if x0 < f.calc_center_median().x < x1 and y0 < f.calc_center_median().y < y1], context='FACES'); bm.to_mesh(me); bm.free()


def hollow(name, zcut, keep=lambda c: False):
    """takes a creole house's ground floor away below zcut, so that a real room can stand there"""
    me = bpy.data.objects[name].data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < zcut and not keep(f.calc_center_median())], context='FACES'); bm.to_mesh(me); bm.free()


def street(YF, x0, x1, depth, row, own, z=0., seed=0, turn=None, cars=(), lamps=(), oaks=None, dumpster=None, bins=(), yard=None):
    """x0..x1, depth: our own building's footprint. Returns the y of the kerbs: (ours, theirs)"""
    from build_new_orleans_office import creole, CW, SH, IRON, RUST
    had = set(bpy.data.objects); T = K.Town("Out_Town", -175., 175., -190., 190.); DG = (.25, .31, .14, 1); KN = YF - K.W - .05; KF = KN - 7.5; KR = K.ROOFS; L = lambda **k: dict(k)
    X = [(-175., -115.), (-107.5, -52.5), (-45., 46.5), (54., 114.), (121.5, 175.)]
    lot = lambda a, i, sd, dt, fn=None: L(at=a, wall=K.WALLS[(i + sd) % 7], roof=KR[(i + sd) % 4], car='LR'[i % 2], w=9.5, width=15., detail=dt, fence=fn)
    T.block("Out_Home", *X[2], KN, 66., detail=1, seed=3 + seed, cell=2.2, base=DG, lots={'N': [lot(a, i, seed, 1, ('picket', 'iron', None)[i % 3]) for i, a in enumerate((-36., -20., -3., 14., 31.))]})
    T.block("Out_Across", *X[2], -76., KF, detail=1, seed=4 + seed, cell=2.4, base=DG, lots={'S': [lot(a, i, seed + 2, 0) for i, a in enumerate((-36., -18., 0., 18., 34.))]})
    for i, j in ((1, 0), (3, 0), (1, 1), (3, 1)):
        a, b = ((KN, 66.), (-76., KF))[j]; T.block(f"Out_Side_{i}{j}", *X[i], a, b, detail=1, seed=10 + i * 2 + j + seed, cell=4., base=DG, lots={'E' if i == 1 else 'W': [lot(c, k, i, 0) for k, c in enumerate((a + 24, a + 42))]})
    for i in (0, 4): [T.block(f"Out_Far_{i}{j}", *X[i], *((KN, 66.), (-76., KF))[j], detail=0, seed=20 + i + j, cell=8., base=DG, lots={}) for j in (0, 1)]
    for i in range(5): T.block(f"Out_North_{i}", *X[i], 73.5, 190., detail=0, seed=30 + i, cell=9., base=DG, lots={'S': [lot(c, k, 1, 0) for k, c in enumerate((X[i][0] + 14, X[i][0] + 32))] if i in (1, 2, 3) else []}); T.block(f"Out_South_{i}", *X[i], -190., -83.5, detail=0, seed=40 + i, cell=9., base=DG, lots={'N': [lot(c, k, 3, 0) for k, c in enumerate((X[i][0] + 14, X[i][0] + 32))] if i in (1, 2, 3) else []})
    yh, yn = KF - K.W - .06, KN + K.W + .06; K.VOID[:] = [lambda x, y, z_: x0 - .5 < x < x1 + .5 and YF - .6 < y < YF + depth + .5 and z_ < 10.]
    for i, (x, w, k, st) in enumerate(row): creole(f"Out_House_{i}", x, yh, '+Y', w=w, d=11. if k != 'shotgun' else 14., wall=CW[(i * 3 + 2 + seed) % 8], shut=SH[(i * 2 + seed) % 5], roof=KR[(i + seed) % 4], kind=k, style=st, seed=i + 2 + seed * 7, det=2 if abs(x - (x0 + x1) / 2) < 22 else 1, iron=(IRON, RUST, (.16, .22, .20, 1))[(i + seed) % 3], lit=(0, 2, 5) if i % 3 == 0 else (1, 4) if i % 3 == 1 else ())
    for i, (x, w, k, st) in enumerate(own): creole(f"Out_Near_House_{i}", x, yn, '-Y', w=w, d=12., wall=CW[(i * 3 + 4 + seed) % 8], shut=SH[(i * 2 + seed) % 5], roof=KR[(i + 2) % 4], kind=k, style=st, seed=i + 30 + seed * 5, det=1, iron=(RUST, IRON)[i % 2], lit=(1, 3))
    for b, (xa, xb) in enumerate(((-105., -55.), (56.5, 112.))):
        for q, (fy, fr) in enumerate(((yh, '+Y'), (yn, '-Y'))):
            x, i = xa + 4, 0
            while x < xb - 3: w = (5., 8., 5., 9.)[(i + b + q + seed) % 4]; creole(f"Out_End_{b}{q}{i}", x + w / 2, fy, fr, w=w, d=11., wall=CW[(i * 3 + b + q + seed) % 8], shut=SH[(i + q) % 5], roof=KR[(i + b) % 4], kind=('shotgun', 'gallery', 'shotgun', 'balcony')[(i + b + q + seed) % 4], style='siding' if w < 6 else 'brick', seed=60 + i + 10 * q + 20 * b, det=0, lit=(0,)); x += w + 1.6; i += 1
    T.build(cracks=[(-3., KN - 2., 20, 5), (5., KN - 1., 70, 4), (12., KN - 4., -10, 6), (-14., KN - 5., 35, 5)])
    cut_ground(("Out_Town_Lawns", "Out_Town_Asphalt"), x0 - .25, x1 + .25, YF - .05, YF + depth + .2)
    for i, (x, y, h, sp, d) in enumerate(oaks or ((-12.4, KF - .95, 11.5, 8.5, 2), (14.6, KF - .95, 10.5, 8., 2), (-27., KF - 1., 12., 9., 1), (25.5, KF - 1., 11., 8., 1), (-17., KN + .95, 11., 7.5, 1), (19.6, KN + .95, 11., 7.5, 1), (35., KN + 1., 11., 8., 1), (-41., KN + 1., 11., 8., 1))): K.live_oak(f"Out_Oak_{i}", x, y, .12, h=h, spread=sp, r=.44, seed=50 + i + seed * 9, detail=d, moss=1.)
    for i, (x, y) in enumerate(((-62., KF - 1.), (-80., KN + 1.), (64., KN + 1.), (80., KF - 1.), (98., KN + 1.), (-98., KF - 1.))): K.live_oak(f"Out_End_Oak_{i}", x, y, .12, h=12., spread=9., r=.45, seed=80 + i, detail=0)
    g = random.Random(5 + seed)
    for i, (x, y) in enumerate(((-11., 28.), (4., 32.), (15., 26.), (-24., 30.), (27., 32.), (-6., 46.), (16., 48.), (-15., -34.), (6., -38.), (22., -33.), (-32., -36.))): K.live_oak(f"Out_Yard_Oak_{i}", x, y, .12, h=g.uniform(8, 12), spread=g.uniform(5, 8), r=.4, seed=100 + i, detail=0, moss=1.)
    for i in range(34):
        x, y = g.uniform(-170, 170), g.choice((g.uniform(78, 185), g.uniform(-185, -88)))
        if not any(abs(x - q) < 7 for q in (-111, -49, 50, 118)): K.live_oak(f"Out_Far_Oak_{i}", x, y, .1, h=g.uniform(9, 14), spread=g.uniform(6, 9), r=.45, seed=200 + i, detail=0)
    from .deep_river import wood_edge
    w = Shape("Out_Far_Wood", 60)
    for i in range(6):
        for y in (192., -192.): wood_edge(w, (-180 + 60 * i, y), (-120 + 60 * i, y), h=15., deep=10., seed=i + int(y), fine=False, gap=2.)
        for x in (-178., 178.): wood_edge(w, (x, -190 + 64 * i), (x, -126 + 64 * i), h=15., deep=10., seed=20 + i + int(x), fine=False, gap=2.)
    w.emit()
    for i, (a, far) in enumerate(lamps or ((-20.5, 1), (21., 1), (-9.4, 0), (30., 0))): s = Shape(f"Out_Streetlight_{i}"); K.park_lamp(s, a, KF - .42 if far else KN + .42, .15, h=4.3); s.emit()
    for i, (a, far, c, k, al) in enumerate(cars): make_deep_car(f"Out_Car_{i}", a, KF + 1.06 if far else KN - 1.06, 4.75, c, kind=k, along=al, plate=False)
    if dumpster is not None: WK.dumpster("Out_Dumpster", (dumpster, KF + 1.28, 0.), 0., L=4.4, col=(.20, .34, .27, 1))
    s = Shape("Out_Poles", 40); P = [G.pole(s, a, KF - .5, h=9., z=.1, along='x', can=i == 1, seed=i + seed) for i, a in enumerate((-84., -52., -18.4, 17.3, 49.5, 82.))]
    for a, b in zip(P, P[1:]): [G.wire(s, p, q, sag=.5, r=.014, n=8) for p, q in zip(a, b)]
    for i, (a, far) in enumerate(bins): G.bin_(s, a, KF - .9 if far else KN + .9, 10 * i, z=.15)
    O.make_hydrant("Out_Hydrant", x1 + 1.2, KN + .55, z0=.15); s.emit()
    if yard: yard(YF + depth)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o not in had:
            for v in o.data.vertices: v.co = (2 * turn[0] - v.co.x, 2 * turn[1] - v.co.y, v.co.z + z) if turn else (v.co.x, v.co.y, v.co.z + z)
    return KN, KF
