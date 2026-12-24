"""_props/stage_kit_c9.py — words for the places of volume 9, Por Puesto (2026-12-24, draft 1).

Beside stage_kit.py and stage_kit_b.py, same rules (Blender metres, x east, y north,
z up; solid shapes; glass is vertex alpha below 1). What Por Puesto needs that the
other volumes did not: hillsides of stacked houses, a highway on pillars, old street
fronts with rolled shutters, plaster saints, candles, crates, walls that are books,
covered mirrors, a grand piano, a por puesto van.
"""
import math, random
from .geometry import (make_box, make_cyl, make_rot_box, make_tube, make_lathe, make_prism, make_blob, make_soft_box, make_taper_cyl, catenary)
from .stage_kit import *
from .stage_kit import _in_wall
from .stage_kit_b import *

WOOD, WOOD_DK, IRON = (0.42, 0.28, 0.18, 1), (0.26, 0.17, 0.12, 1), (0.16, 0.16, 0.17, 1)
CONC, CONC_NEW, CARD, CLOTH = (0.56, 0.54, 0.50, 1), (0.70, 0.70, 0.69, 1), (0.62, 0.47, 0.31, 1), (0.86, 0.84, 0.78, 1)
WAX, FLAME, PLASTER, BRASS, WHITE = (0.90, 0.86, 0.74, 1), (1.0, 0.80, 0.42, 1), (0.84, 0.82, 0.77, 1), (0.70, 0.54, 0.26, 1), (0.84, 0.84, 0.81, 1)
BARRIO = [(0.72, 0.38, 0.30, 1), (0.40, 0.58, 0.66, 1), (0.80, 0.62, 0.34, 1), (0.56, 0.62, 0.46, 1), (0.74, 0.48, 0.52, 1), (0.66, 0.60, 0.54, 1), (0.60, 0.36, 0.26, 1), (0.78, 0.74, 0.66, 1), (0.50, 0.46, 0.58, 1)]
BARRIO = [tuple(.72 * v + .28 * sum(c[:3]) / 3 for v in c[:3]) + (1,) for c in BARRIO]


# ── the furniture of a house ───────────────────────────────────────

def chair(name, x, y, yaw=0.0, col=WOOD, z=0.0, seat=.45, back=.92, w=.43, slats=3):
    """a plain kitchen chair facing local -y"""
    c, s = math.cos(yaw), math.sin(yaw); P = lambda u, v, h: (x + u * c - v * s, y + u * s + v * c, z + h); h = w / 2 - .025
    for u in (-h, h): make_rot_box(f"{name}_LegF{u:+.2f}", P(u, -h, seat / 2), (.04, .04, seat), col, yaw=yaw); make_rot_box(f"{name}_LegB{u:+.2f}", P(u, h, back / 2), (.04, .04, back), col, yaw=yaw)
    make_rot_box(f"{name}_Seat", P(0, 0, seat), (w, w, .04), shade(col, 1.12), yaw=yaw)
    for v in (-h, h): make_rot_box(f"{name}_Rung{v:+.2f}", P(0, v, .2), (w - .06, .025, .03), col, yaw=yaw)
    for i in range(slats): make_rot_box(f"{name}_Slat{i}", P(0, h, seat + .16 + i * (back - seat - .20) / max(1, slats - 1) * .95), (w - .06, .022, .07), shade(col, 1.05), yaw=yaw)


def stool(name, x, y, h=.62, col=WOOD, r=.17, z=0.0):
    make_cyl(f"{name}_Seat", (x, y, z + h - .02), r, .045, shade(col, 1.1), segments=16)
    for i in range(4): a = i * math.pi / 2 + .78; rod(f"{name}_Leg{i}", (x + math.cos(a) * r * .7, y + math.sin(a) * r * .7, z + h - .03), (x + math.cos(a) * r * 1.15, y + math.sin(a) * r * 1.15, z), .018, col)
    for i in range(4): a = i * math.pi / 2 + .78; b = a + math.pi / 2; rod(f"{name}_Rung{i}", (x + math.cos(a) * r, y + math.sin(a) * r, z + h * .35), (x + math.cos(b) * r, y + math.sin(b) * r, z + h * .35), .011, col, 5)


def carton(name, x, y, z=0.0, w=.48, d=.36, h=.32, yaw=0.0, col=CARD):
    """a cardboard box, its lid seam taped"""
    make_rot_box(name, (x, y, z + h / 2), (w, d, h), col, yaw=yaw); make_rot_box(f"{name}_Tape", (x, y, z + h + .002), (w + .004, .06, .008), shade(col, 1.25), yaw=yaw); make_rot_box(f"{name}_Lip", (x, y, z + h - .035), (w + .012, d + .012, .012), shade(col, .8), yaw=yaw)


def crate(name, x, y, z=0.0, col=(0.24, 0.42, 0.30, 1), yaw=0.0, w=.50, d=.36, h=.29, fill=None):
    """an open slatted crate; fill is a colour to heap in it"""
    c, s = math.cos(yaw), math.sin(yaw); P = lambda u, v, q: (x + u * c - v * s, y + u * s + v * c, z + q)
    make_rot_box(f"{name}_Base", P(0, 0, .015), (w, d, .03), col, yaw=yaw)
    for i, q in enumerate((.09, .175, .26)):
        q *= h / .29
        for k in (-1, 1): make_rot_box(f"{name}_SX{i}{k:+d}", P(0, k * (d / 2 - .012), q), (w, .022, .052), col, yaw=yaw); make_rot_box(f"{name}_SY{i}{k:+d}", P(k * (w / 2 - .012), 0, q), (.022, d, .052), col, yaw=yaw)
    for a in (-1, 1):
        for b in (-1, 1): make_rot_box(f"{name}_Post{a:+d}{b:+d}", P(a * (w / 2 - .02), b * (d / 2 - .02), h / 2), (.04, .04, h), shade(col, .85), yaw=yaw)
    if fill:
        rnd = random.Random(int(x * 31 + y * 17)); b = Batch(f"{name}_Fill"); nx, ny = max(2, int(w / .10)), max(2, int(d / .10)); b.box(x, y, z + .03, w - .06, d - .06, h - .09, shade(fill, .7), yaw=yaw)
        for i in range(nx):
            for j in range(ny): u, v = (-.5 + (i + .5) / nx) * (w - .08), (-.5 + (j + .5) / ny) * (d - .08); p = P(u, v, h - .10 + rnd.uniform(0, .05)); b.bush(*p, .055, .10, shade(fill, rnd.uniform(.8, 1.2)), n=6, yaw=rnd.random())
        b.done()


def heap_of(name, x, y, z, w, d, h, cols, r=.055, seed=0, yaw=0.0):
    """a pyramid of round things: mangoes, onions, limes"""
    rnd = random.Random(seed + 3); b = Batch(name); k = 0; zz = z; n = max(1, int(h / (r * 1.5))); c, s = math.cos(yaw), math.sin(yaw)
    for i in range(n):
        f = 1 - i / n * .9; W, D = w * f, d * f; nx, ny = max(1, int(W / (2 * r))), max(1, int(D / (2 * r)))
        for a in range(nx):
            for q in range(ny):
                if 0 < a < nx - 1 and 0 < q < ny - 1 and i < n - 1: continue
                u, v = (-.5 + (a + .5) / nx) * W, (-.5 + (q + .5) / ny) * D; b.bush(x + u * c - v * s, y + u * s + v * c, zz, r * rnd.uniform(.95, 1.1), r * 2, shade(cols[rnd.randrange(len(cols))], rnd.uniform(.85, 1.15)), n=7, yaw=rnd.random())
        b.box(x, y, zz, W * .75, D * .75, r * 1.5, shade(cols[0], .5), yaw=yaw); zz += r * 1.5
    b.done()


def candle(name, x, y, z, h=.14, r=.022, col=WAX, lit=True, pool=True):
    make_cyl(f"{name}_Wax", (x, y, z + h / 2), r, h, col, segments=10)
    if pool: make_cyl(f"{name}_Pool", (x, y, z + .005), r * 2.0, .01, shade(col, .95), segments=12)
    if lit: ball(f"{name}_Flame", x, y, z + h + .024, r * .55, FLAME, squash=2.0)


def saint(name, x, y, z, h=.45, robe=(0.80, 0.78, 0.72, 1), mantle=(0.30, 0.42, 0.62, 1), yaw=0.0, child=False, staff=False, blank=False):
    """a plaster saint facing local -y: robe, mantle, folded hands, a ring of glory"""
    c, s = math.cos(yaw), math.sin(yaw); P = lambda u, v, q: (x + (u * c - v * s) * h, y + (u * s + v * c) * h, z + q * h)
    make_lathe(f"{name}_Robe", (x, y, z), [(0, 0), (.17 * h, 0), (.17 * h, .05 * h), (.135 * h, .07 * h), (.12 * h, .40 * h), (.105 * h, .62 * h), (.13 * h, .74 * h), (.05 * h, .82 * h), (0, .82 * h)], robe, segments=12)
    ball(f"{name}_Head", *P(0, -.01, .885), .062 * h, (0.80, 0.66, 0.54, 1) if not blank else WHITE, squash=1.2)
    make_soft_box(f"{name}_Mantle", P(0, .045, .50), (.31 * h, .17 * h, .72 * h), mantle, yaw=yaw, round=.45); make_soft_box(f"{name}_Veil", P(0, .03, .90), (.17 * h, .13 * h, .17 * h), mantle, yaw=yaw, round=.45)
    make_rot_box(f"{name}_Hands", P(0, -.13, .62), (.05 * h, .10 * h, .11 * h), (0.80, 0.66, 0.54, 1), yaw=yaw)
    if child: ball(f"{name}_ChildHead", *P(.12, 0, .98), .045 * h, (0.80, 0.66, 0.54, 1)); make_soft_box(f"{name}_Child", P(.12, .0, .86), (.10 * h, .10 * h, .16 * h), WHITE, yaw=yaw, round=.4)
    elif not staff: make_tube(f"{name}_Glory", [P(math.cos(t) * .12, .07, .90 + math.sin(t) * .12) for t in [math.tau * i / 14 for i in range(15)]], .010 * h, BRASS, segments=5)
    if staff or child: rod(f"{name}_Staff", P(-.17, -.08, 0), P(-.17, -.05, 1.02), .013 * h, WOOD)


def covered_mirror(name, side, at, c, z0, z1, w, col=(0.34, 0.22, 0.14, 1), cloth=CLOTH):
    """a mirror in its frame with a pillowcase pulled over it"""
    P = _in_wall(side, at)
    flat(f"{name}_Frame", side, at, c - w / 2, c + w / 2, 0, .045, z0, z1, col); flat(f"{name}_Crest", side, at, c - w * .2, c + w * .2, 0, .05, z1, z1 + .06, col)
    curtain(f"{name}_Pillowcase", side, at, c - w / 2 - .02, c + w / 2 + .02, z0 + .10, z1 + .015, cloth, folds=max(2, int(w / .22)), depth=.018, out=.045); flat(f"{name}_PillowTop", side, at, c - w / 2 - .02, c + w / 2 + .02, 0, .095, z1 + .0, z1 + .025, shade(cloth, 1.03))


def book_wall(name, side, at, u0, u1, z0, z1, col=WOOD_DK, depth=.30, step=.36, seed=0, holes=(), cols=None, bays=.95, lean=0.0, back=True):
    """shelves of books from z0 to z1, one mesh for all the books. holes: (u0, u1, z0, z1) kept free"""
    rnd = random.Random(seed * 7 + 1); P = _in_wall(side, at); cols = cols or SPINES; n = max(1, round((u1 - u0) / bays)); w = (u1 - u0) / n; m = max(1, int((z1 - z0) / step)); st = (z1 - z0) / m; b = Batch(f"{name}_Books"); ns = side in "NS"
    free = lambda a, c, p, q: any(a < h[1] - .01 and c > h[0] + .01 and p < h[3] - .01 and q > h[2] + .01 for h in holes)
    if back and not holes: flat(f"{name}_Back", side, at, u0, u1, 0, .02, z0, z1, shade(col, .6))
    for i in range(n + 1):
        u = min(u0 + i * w, u1 - .03)
        for k in range(m):
            if not free(u - .02, u + .05, z0 + k * st, z0 + (k + 1) * st): flat(f"{name}_Up_Stock_{i}_{k}", side, at, u, u + .03, 0, depth, z0 + k * st, z0 + (k + 1) * st, col, chamfer=0.0)
    for k in range(m + 1):
        for i in range(n):
            a, c = u0 + i * w, u0 + (i + 1) * w; zz = z0 + k * st
            if free(a, c, zz - .02, zz + .02) and free(a, c, zz, zz + st) and free(a, c, zz - st, zz): continue
            flat(f"{name}_Shelf_Stock_{i}_{k}", side, at, a, c, 0, depth, zz - .012, zz + .016, col, chamfer=0.0)
            if k == m or free(a, c, zz, zz + st): continue
            if back and holes: flat(f"{name}_Bk_Stock_{i}_{k}", side, at, a, c, 0, .015, zz, zz + st, shade(col, .6), chamfer=0.0)
            u = a + .035
            while u < c - .04:
                t = rnd.uniform(.022, .052)
                if rnd.random() < .05: u += t * 2; continue
                h = rnd.uniform(.62, .93) * (st - .03); d = rnd.uniform(.65, .9) * depth; p = P(u + t / 2, d / 2 + .02, zz + .016); b.box(*p, *((t - .003, d) if ns else (d, t - .003)), h, shade(cols[rnd.randrange(len(cols))], rnd.uniform(.8, 1.2)), **({"roll": lean} if ns else {"pitch": -lean})); u += t
    b.done()


def books_flat(name, x, y, z, n=4, yaw=0.0, seed=0, w=.24, d=.17):
    """a pile of books lying down; returns its top"""
    rnd = random.Random(seed + 11); b = Batch(name)
    for i in range(n): h = rnd.uniform(.022, .05); k = rnd.uniform(.8, 1.1); b.box(x + rnd.uniform(-.012, .012), y + rnd.uniform(-.012, .012), z, w * k, d * k, h, SPINES[rnd.randrange(len(SPINES))], yaw=yaw + rnd.uniform(-.2, .2)); z += h
    b.done(); return z


def piano(name, x, y, yaw=0.0, col=(0.13, 0.11, 0.11, 1), z=0.0, dust=(0.36, 0.34, 0.32, 1)):
    """a small grand, lid shut, keyboard on the local -y side, 1.48 wide and 1.75 long; dust on the lid"""
    def go():
        L = 1.75; out_ = [(-.74, -.62), (.74, -.62), (.74, .05), (.70, .35), (.52, .62), (.30, .82), (.12, 1.02), (-.10, 1.13), (-.40, 1.13), (-.64, 1.02), (-.74, .80)]
        make_prism(f"{name}_Case", (0, 0, .80), out_, .34, col, axis="Z"); big = [(a * 1.02, b * 1.02) for a, b in out_ if b > -.6]; big = [(-.755, -.36), (.755, -.36)] + big; make_prism(f"{name}_Lid", (0, 0, .985), big, .03, dust, axis="Z")
        bx(f"{name}_KeyBed", -.74, .74, -.86, -.60, .60, .70, col); bx(f"{name}_Keys", -.62, .62, -.84, -.66, .70, .725, (0.86, 0.83, 0.74, 1)); bx(f"{name}_Fall", -.66, .66, -.66, -.62, .70, .92, col)
        for k in (-1, 1): bx(f"{name}_Cheek{k:+d}", k * .63, k * .74, -.86, -.60, .60, .86, col)
        for i in range(36):
            if i % 7 not in (2, 6): bx(f"{name}_Black_Stock_{i}", -.60 + i * .0345, -.582 + i * .0345, -.77, -.66, .725, .74, BLACK, chamfer=0.0)
        bx(f"{name}_FrontLid", -.75, .75, -.62, -.37, .985, 1.01, dust); make_rot_box(f"{name}_MusicStand", (0, -.40, 1.13), (.70, .02, .25), col, pitch=0, roll=-.25)
        for i, (a, b) in enumerate(((-.60, -.45), (.60, -.45), (-.25, .85))): make_lathe(f"{name}_Leg{i}", (a, b, 0), [(0, 0), (.035, 0), (.045, .05), (.04, .12), (.075, .58), (.075, .64), (0, .64)], col, segments=10)
        bx(f"{name}_Lyre", -.10, .10, -.40, -.36, .14, .64, col); [rod(f"{name}_Pedal{i}", (-.06 + .06 * i, -.38, .10), (-.06 + .06 * i, -.52, .06), .012, BRASS) for i in range(3)]; bx(f"{name}_LyreFoot", -.13, .13, -.42, -.34, .06, .14, col)
    placed(go, (x, y, z), yaw)


# ── kitchens ───────────────────────────────────────────────────────

def stove(name, side, at, u0, u1, col=WHITE, h=.90, z=0.0):
    c = (u0 + u1) / 2; w = u1 - u0; P = _in_wall(side, at); F = lambda nm, *a, **k: flat(f"{name}_{nm}", side, at, *a, **k)
    F("Body", u0, u1, .03, .62, z + .06, z + h, col); F("Foot", u0 + .03, u1 - .03, .06, .56, z, z + .06, BLACK); F("Oven", u0 + .05, u1 - .05, .62, .645, z + .16, z + .64, shade(col, .92)); F("Glass", u0 + .14, u1 - .14, .645, .655, z + .28, z + .54, BLACK); F("Splash", u0, u1, .02, .05, z + h, z + h + .20, shade(col, .95))
    rod(f"{name}_Handle", P(u0 + .10, .68, z + .60), P(u1 - .10, .68, z + .60), .012, STEEL); F("Top", u0 - .005, u1 + .005, .03, .635, z + h, z + h + .02, shade(col, .8))
    for i in range(4): p = P(u0 + w * (.14 + .24 * i), .635, z + .76); ball(f"{name}_Knob{i}", *p, .024, BLACK)
    for i, (a, d) in enumerate(((.27, .20), (.73, .20), (.27, .46), (.73, .46))):
        p = P(u0 + w * a, d, z + h + .028); make_cyl(f"{name}_Ring{i}", p, .085, .018, BLACK, segments=14)
        for k in range(2): q = .11; F(f"Grate{i}{k}", u0 + w * a - (q if k else .008), u0 + w * a + (q if k else .008), d - (.008 if k else q), d + (.008 if k else q), z + h + .035, z + h + .05, BLACK)


def fridge(name, side, at, u0, u1, h=1.62, col=WHITE, z=0.0):
    P = _in_wall(side, at); F = lambda nm, *a: flat(f"{name}_{nm}", side, at, *a)
    F("Body", u0, u1, .05, .62, z + .05, z + h, shade(col, .95)); F("Foot", u0 + .03, u1 - .03, .08, .55, z, z + .05, BLACK); F("DoorB", u0, u1, .625, .67, z + .08, z + h * .68, col); F("DoorT", u0, u1, .625, .67, z + h * .70, z + h, col)
    for i, (a, b) in enumerate(((h * .42, h * .62), (h * .74, h * .88))): rod(f"{name}_Handle{i}", P(u0 + .07, .695, z + a), P(u0 + .07, .695, z + b), .014, STEEL)


def kitchen_run(name, side, at, u0, u1, col, top, d=.60, h=.88, z=0.0, doors=None, sink=None, taps=True):
    """a run of lower cupboards with a worktop; sink = where its middle is"""
    P = _in_wall(side, at); F = lambda nm, *a: flat(f"{name}_{nm}", side, at, *a); n = doors or max(1, round((u1 - u0) / .5)); w = (u1 - u0) / n
    F("Body", u0, u1, 0, d - .04, z + .10, z + h - .04, col); F("Kick", u0 + .02, u1 - .02, 0, d - .10, z, z + .10, shade(col, .5))
    for i in range(n): F(f"Drawer{i}", u0 + i * w + .02, u0 + (i + 1) * w - .02, d - .04, d - .02, z + h - .22, z + h - .06, shade(col, 1.12)); F(f"Door{i}", u0 + i * w + .02, u0 + (i + 1) * w - .02, d - .04, d - .02, z + .13, z + h - .25, shade(col, 1.12)); ball(f"{name}_KnobA{i}", *P(u0 + (i + .5) * w, d - .005, z + h - .14), .016, BRASS); ball(f"{name}_KnobB{i}", *P(u0 + (i + .85) * w, d - .005, z + h - .33), .016, BRASS)
    if sink is None: F("Top", u0, u1, 0, d + .02, z + h - .04, z + h, top)
    else:
        a, b = sink - .27, sink + .27; F("TopL", u0, a, 0, d + .02, z + h - .04, z + h, top); F("TopR", b, u1, 0, d + .02, z + h - .04, z + h, top); F("TopB", a, b, 0, .12, z + h - .04, z + h, top); F("TopF", a, b, d - .09, d + .02, z + h - .04, z + h, top); F("Bowl", a, b, .12, d - .09, z + h - .22, z + h - .18, STEEL)
        for k, (p, q, r, t) in enumerate(((a, a + .02, .12, d - .09), (b - .02, b, .12, d - .09), (a, b, .12, .14), (a, b, d - .11, d - .09))): F(f"BowlS{k}", p, q, r, t, z + h - .20, z + h - .005, STEEL)
        if taps: make_tube(f"{name}_Tap", [P(sink, .07, z + h), P(sink, .07, z + h + .22), P(sink, .14, z + h + .28), P(sink, .24, z + h + .22)], .013, STEEL, segments=8); [ball(f"{name}_TapK{k:+d}", *P(sink + k * .09, .07, z + h + .04), .022, STEEL) for k in (-1, 1)]


def coffee_pot(name, x, y, z, col=STEEL, yaw=0.0, s=1.0):
    make_lathe(name, (x, y, z), [(0, 0), (.065 * s, 0), (.055 * s, .10 * s), (.045 * s, .13 * s), (.055 * s, .20 * s), (.02 * s, .225 * s), (.012 * s, .25 * s), (0, .25 * s)], col, segments=12)
    c, d = math.cos(yaw), math.sin(yaw); make_tube(f"{name}_Handle", [(x + c * .05 * s, y + d * .05 * s, z + .19 * s), (x + c * .11 * s, y + d * .11 * s, z + .18 * s), (x + c * .10 * s, y + d * .10 * s, z + .08 * s)], .010 * s, BLACK, segments=6); rod(f"{name}_Spout", (x - c * .05 * s, y - d * .05 * s, z + .14 * s), (x - c * .10 * s, y - d * .10 * s, z + .20 * s), .013 * s, col, 7)


def cup(name, x, y, z, col=WHITE, r=.038, h=.08):
    make_lathe(name, (x, y, z), [(0, 0), (r * .8, 0), (r, h), (r * .88, h), (r * .7, .015), (0, .015)], col, segments=12); make_tube(f"{name}_Ear", [(x + r * .9, y, z + h * .8), (x + r * 1.7, y, z + h * .55), (x + r * .85, y, z + h * .25)], .006, col, segments=5)


# ── streets ────────────────────────────────────────────────────────

SIGNS = {"names": 9}                                    # rows of painted names on every shutter of house_front(); set to 0 away from Poblano


def roll_shutter(name, side, at, u0, u1, z0, z1, col, ink=BRASS, out_=.05, names=9, box=True, seed=0):
    """a shop shutter down, ribbed, with rows of painted names on it"""
    rnd = random.Random(seed + 4); F = lambda nm, *a, **k: flat(f"{name}_{nm}", side, at, *a, **k); F("Sheet", u0, u1, -.02, out_ - .025, z0, z1, col); n = int((z1 - z0) / .11)
    for i in range(n): F(f"Rib_Stock_{i}", u0 + .02, u1 - .02, out_ - .025, out_, z0 + i * .11 + .012, z0 + i * .11 + .085, shade(col, 1.08 if i % 2 else 1.0), chamfer=0.0)
    for i, u in enumerate((u0 - .05, u1)): F(f"Rail{i}", u, u + .05, -.02, out_ + .03, z0, z1, shade(col, .6))
    if box: F("Box", u0 - .06, u1 + .06, -.02, .20, z1, z1 + .28, shade(col, .75))
    for i in range(names):
        zz = z1 - .22 - i * (z1 - z0 - .5) / max(1, names); u = u0 + .14 * (u1 - u0); end = u0 + rnd.uniform(.62, .88) * (u1 - u0)
        while u < end: w = rnd.uniform(.10, .30); F(f"Name_Stock_{i}_{u:.2f}", u, min(u + w, end + .04), out_, out_ + .006, zz, zz + .075, ink, chamfer=0.0); u += w + .05


def house_front(name, w, floors, col, ground=(), depth=7.0, fh=3.1, g=3.3, trim=None, bays=None, balcony=True, sash=(0.22, 0.36, 0.33, 1), seed=0, roof="tile", candles=False, plinth=(0.44, 0.42, 0.40, 1), lit=0.12, floor_z=0.0):
    """a street house drawn facing local -y, its front along x 0..w at y 0. ground = [(kind, middle, width, colour)]:
    shutter, door, window, shop (a glazed shop window with goods), arch (an open dark doorway). Run it inside placed()"""
    rnd = random.Random(seed + 21); trim = trim or shade(col, 1.25); H = g + (floors - 1) * fh; holes = [(c, 0 if k in ("shutter", "door", "arch") else .75, 2.55 if k in ("shutter", "arch") else 2.3 if k == "door" else 2.45, ww) for k, c, ww, _ in ground]
    F = lambda nm, *a, **k: flat(f"{name}_{nm}", "N", 0, *a, **k); bx(f"{name}_Body", 0, w, .22, depth, floor_z - 1.2, H, shade(col, .92)); wall(f"{name}_Ground", "N", .2, w - .2, -3, 0, g, col, holes, t=.2, z=0); F("Foundation", 0, w, -.2, 0, floor_z - 1.4, 0, plinth); bx(f"{name}_Upper", 0, w, 0, .2, g, H, col); cur = 0
    for c, a, b, ww in sorted(holes) + [(w, 0, 0, 0)]:
        if c - ww / 2 - cur > .05: F(f"Plinth{cur:.1f}", cur, c - ww / 2, 0, .05, 0, .55, plinth)
        if a > .1: F(f"PlinthW{c:.1f}", c - ww / 2, c + ww / 2, 0, .05, 0, .55, plinth)
        cur = c + ww / 2
    F("Band", 0, w, 0, .10, g - .12, g + .06, trim); F("Cornice", -.02, w + .02, 0, .28, H - .16, H, trim); F("Cornice2", -.02, w + .02, 0, .16, H - .30, H - .16, trim)
    for i, (k, c, ww, cc) in enumerate(ground):
        if k == "shutter": roll_shutter(f"{name}_Shutter{i}", "N", -.0, c - ww / 2, c + ww / 2, 0, 2.55, cc, names=SIGNS["names"], seed=seed * 5 + i)
        elif k == "door":
            F(f"Door{i}", c - ww / 2, c + ww / 2, -.12, -.06, 0, 2.3, cc); [F(f"DoorPanel{i}{q}", c + a * ww - ww * .19, c + a * ww + ww * .19, -.06, -.04, z0, z1, shade(cc, .86)) for q, (a, z0, z1) in enumerate(((-.24, .2, .9), (.24, .2, .9), (-.24, 1.05, 2.1), (.24, 1.05, 2.1)))]
            for s in (-1, 1): F(f"Jamb{i}{s:+d}", c + s * (ww / 2 + .07) - .07, c + s * (ww / 2 + .07) + .07, 0, .06, 0, 2.45, trim)
            F(f"Lintel{i}", c - ww / 2 - .14, c + ww / 2 + .14, 0, .08, 2.3, 2.47, trim); F(f"Step{i}", c - ww / 2 - .1, c + ww / 2 + .1, 0, .32, -.3, .10, plinth)
        elif k == "arch": F(f"Dark{i}", c - ww / 2, c + ww / 2, -.2, -.17, 0, 2.55, (0.10, 0.09, 0.09, 1))
        else:
            F(f"Back{i}", c - ww / 2, c + ww / 2, -.2, -.18, .75, 2.45, shade(cc, .45)); F(f"Sill{i}", c - ww / 2 - .06, c + ww / 2 + .06, -.18, .12, .69, .75, trim); F(f"Pane{i}", c - ww / 2 + .03, c + ww / 2 - .03, -.03, -.015, .78, 2.42, GLASS); n = max(1, round(ww / .8))
            for q in range(n + 1): u = c - ww / 2 + ww * q / n; F(f"Bar{i}{q}", u - .025, u + .025, -.05, .01, .75, 2.45, cc)
            F(f"BarT{i}", c - ww / 2, c + ww / 2, -.05, .01, 2.38, 2.45, cc); F(f"Fascia{i}", c - ww / 2 - .1, c + ww / 2 + .1, 0, .10, 2.52, 2.86, shade(cc, .9))
    n = bays or max(1, round(w / 2.0))
    for f in range(1, floors):
        z0 = g + (f - 1) * fh + .12
        for b in range(n):
            c = w * (b + .5) / n; t = z0 + 2.15; q = f"{f}{b}"; F(f"UpDark{q}", c - .45, c + .45, .0, .02, z0, t, (0.86, 0.66, 0.36, 1) if rnd.random() < lit else (0.17, 0.19, 0.21, 1)); F(f"UpMid{q}", c - .02, c + .02, .02, .05, z0, t, sash); F(f"UpBar{q}", c - .45, c + .45, .02, .05, z0 + 1.35, z0 + 1.40, sash); F(f"UpHead{q}", c - .62, c + .62, 0, .10, t, t + .13, trim)
            for s in (-1, 1): F(f"UpLeaf{q}{s:+d}", c + s * .69 - .22, c + s * .69 + .22, .01, .05, z0, t, sash); [F(f"UpLouvre_Stock_{q}{s:+d}{j}", c + s * .69 - .18, c + s * .69 + .18, .05, .06, z0 + .1 + .13 * j, z0 + .17 + .13 * j, shade(sash, 1.25), chamfer=0.0) for j in range(15)]
            if balcony and (b + f + seed) % 3 != 2:
                F(f"Balc{q}", c - .95, c + .95, 0, .72, z0 - .14, z0 - .02, plinth); [F(f"BalcBracket{q}{s:+d}", c + s * .7 - .06, c + s * .7 + .06, 0, .5, z0 - .34, z0 - .14, plinth) for s in (-1, 1)]
                for zz in (z0 + .08, z0 + .93): F(f"BalcRail{q}{zz:.1f}", c - .95, c + .95, .66, .70, zz, zz + .035, IRON); [F(f"BalcSide{q}{zz:.1f}{s:+d}", c + s * .93 - .02, c + s * .93 + .02, 0, .70, zz, zz + .035, IRON) for s in (-1, 1)]
                for j in range(13): u = c - .93 + j * .155; F(f"BalcBar_Stock_{q}{j}", u - .009, u + .009, .67, .69, z0, z0 + .95, IRON, chamfer=0.0)
                if rnd.random() < .7: u = c + rnd.uniform(-.5, .5); bush(f"{name}_BalcPlant{q}", u, -.62, .32, .55, z0 + .05, (0.26, 0.40, 0.20, 1), seed + b); F(f"BalcPot{q}", u - .15, u + .15, .45, .62, z0, z0 + .2, (0.58, 0.34, 0.24, 1))
            if candles: [candle(f"{name}_WinCandle{q}{s}", c + s * .16, -.07, z0 + (.04 if not balcony else .02), .12, .02, pool=False) for s in (-1, 1)]
    if roof == "tile": loft(f"{name}_Roof", [[(x, -.42, H - .02), (x, depth / 2, H + 1.15), (x, depth + .3, H - .02), (x, depth + .3, H - .14), (x, -.42, H - .10)] for x in (-.05, w + .05)], (0.52, 0.30, 0.22, 1))
    else: bx(f"{name}_ParapetF", 0, w, 0, .22, H, H + .6, col)


def barrio(name, height, x0, x1, y0, y1, n, seed=0, face=0.0, size=(2.4, 4.6), keep=None, tall=.12, cols=None):
    """houses stacked on a slope: boxes with windows, each its own colour, one mesh. face: yaw they look along (local -y)"""
    rnd = random.Random(seed + 77); b = Batch(name); cols = cols or BARRIO; k = 0; tries = 0
    while k < n and tries < n * 8:
        tries += 1; x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if keep and not keep(x, y): continue
        z = height(x, y); w, d = rnd.uniform(*size), rnd.uniform(*size); fl = rnd.choice((1, 2, 2, 3)) if rnd.random() > tall else rnd.randint(4, 7); h = fl * 2.5; yaw = face + rnd.uniform(-.22, .22); c = shade(cols[rnd.randrange(len(cols))], rnd.uniform(.8, 1.12)); b.box(x, y, z - 3.0, w, d, h + 3.0, c, yaw=yaw); b.box(x, y, z + h, w + .3, d + .3, .16, shade(c, .7), yaw=yaw)
        ca, sa = math.cos(yaw), math.sin(yaw); m = max(1, int(w / 1.4))
        for f in range(fl):
            for i in range(m):
                u = (-.5 + (i + .5) / m) * w
                for v in (-d / 2 - .02,): b.box(x + u * ca - v * sa, y + u * sa + v * ca, z + f * 2.5 + .9, .7, .08, 1.05, (0.86, 0.68, 0.40, 1) if rnd.random() < .16 else shade(c, .38), yaw=yaw)
        if rnd.random() < .3: b.cone(x, y, z + h + .1, .55, 1.1, (0.24, 0.30, 0.42, 1), n=8, r1=.5)
        k += 1
    b.done()


def green(name, height, x0, x1, y0, y1, n, seed=0, r=(1.0, 2.6), keep=None, col=(0.24, 0.34, 0.19, 1)):
    """trees and scrub on a slope, one mesh"""
    rnd = random.Random(seed + 5); b = Batch(name); k = 0; tries = 0
    while k < n and tries < n * 8:
        tries += 1; x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if keep and not keep(x, y): continue
        q = rnd.uniform(*r); b.bush(x, y, height(x, y) - .4, q, q * rnd.uniform(1.0, 1.9), shade(col, rnd.uniform(.75, 1.2)), n=8, yaw=rnd.random()); k += 1
    b.done()


def highway(name, pts, w, col, depth=1.5, para=.85, piers=(), pier=(3.0, 1.6), pcol=None, base=lambda x, y: 0.0, curb=.28, cap=True, rail=False, rows=1):
    """an elevated road through pts (x, y, z of the road surface): box girder, wings, parapets. piers: distances of pts to stand on"""
    rr, R, tan = [], [], []
    for i, p in enumerate(pts):
        a = pts[max(i - 1, 0)]; b = pts[min(i + 1, len(pts) - 1)]; L = math.hypot(b[0] - a[0], b[1] - a[1]); t = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (t[1], -t[0]); tan.append((t, n)); h = w / 2
        S = lambda u, q, p=p, n=n: (p[0] + n[0] * u, p[1] + n[1] * u, p[2] + q); rr.append([S(-h, 0), S(-h, -.30), S(-h * .62, -.62), S(-h * .52, -depth), S(h * .52, -depth), S(h * .62, -.62), S(h, -.30), S(h, 0)]); R.append(S)
    loft(f"{name}_Deck", rr, col); m = len(pts)
    if para:
        for s in (-1, 1): loft(f"{name}_Parapet{s:+d}", [[S(s * (w / 2 - curb), 0), S(s * (w / 2 - curb * .45), para), S(s * (w / 2), para), S(s * (w / 2 + .02), -.05)][::s] for S in R], shade(col, 1.06))
    if rail:
        for s in (-1, 1): make_tube(f"{name}_Rail{s:+d}", [S(s * (w / 2 - .1), para + .28) for S in R], .035, STEEL, segments=6); [rod(f"{name}_RailPost{s:+d}{i}", S(s * (w / 2 - .1), para - .02), S(s * (w / 2 - .1), para + .28), .025, STEEL) for i, S in enumerate(R)]
    for j, i in enumerate(piers):
        x, y, z = pts[i]; t, n = tan[i]; yaw = math.atan2(n[1], n[0]); g = base(x, y) - .4; top = z - depth; make_soft_box(f"{name}_Pier{j}", (x, y, (g + top) / 2), (pier[0], pier[1], top - g + .1), pcol or shade(col, .96), yaw=yaw, round=.12)
        if cap: make_rot_box(f"{name}_Cap{j}", (x, y, top - .35), (w * .62, pier[1] * 1.15, .75), pcol or col, yaw=yaw)


def rebar(name, x0, x1, y, z0, z1, n=22, seed=0, L=(.6, 1.7), col=RUST, d=(0, 1)):
    """bars curling out of a broken edge, along x, pointing to d = (dx, dy)"""
    rnd = random.Random(seed)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + rnd.random()) / n; z = rnd.uniform(z0, z1); q = rnd.uniform(*L); up = rnd.uniform(-.9, .7); sx = rnd.uniform(-.4, .4); make_tube(f"{name}_Stock_{i}", [(x, y - .3 * d[1], z), (x + sx * q * .2, y + q * .5 * d[1], z + up * q * .12), (x + sx * q * .6, y + q * .88 * d[1], z + up * q * .55), (x + sx * q * .8, y + q * .80 * d[1], z + up * q * .95)], rnd.uniform(.016, .026), shade(col, rnd.uniform(.7, 1.2)), segments=5)


def por_puesto(name, x, y, z=0.0, yaw=0.0, col=(0.80, 0.79, 0.74, 1), door=True, stripe=(0.72, 0.30, 0.22, 1)):
    """an old white van, nose to local +y, its sliding door on the local +x side"""
    def go():
        P = [(2.45, .74, .42, .98), (2.38, .86, .36, 1.16), (1.98, .92, .32, 1.28), (1.62, .93, .32, 1.42), (1.10, .93, .32, 2.10), (.80, .93, .32, 2.20), (-2.30, .93, .32, 2.20), (-2.42, .88, .40, 2.10)]
        loft(f"{name}_Body", [ring_y(yy, hw, a, b, 20, power=5) for yy, hw, a, b in P], col)
        plate(f"{name}_Screen", [(-.78, 1.60, 1.47), (.78, 1.60, 1.47), (.70, 1.17, 2.02), (-.70, 1.17, 2.02)], .05, GLASS_DK)
        for s in (-1, 1):
            for i, (a, b) in enumerate(((.35, 1.10), (-.95, .20), (-2.15, -1.10))):
                if door and s == 1 and i == 1: continue
                bx(f"{name}_Win{s:+d}{i}", s * .915, s * .950, a, b, 1.38, 1.92, GLASS_DK)
            bx(f"{name}_Stripe{s:+d}", s * .915, s * .945, -2.3, 1.7, .98, 1.10, stripe); bx(f"{name}_Head{s:+d}", s * .50, s * .78, 2.38, 2.47, .72, .92, (.92, .88, .72, 1)); bx(f"{name}_Tail{s:+d}", s * .68, s * .84, -2.46, -2.38, .80, 1.15, (.60, .12, .10, 1))
            for yy in (1.55, -1.50): wheel(f"{name}_Tyre{s:+d}{yy:+.1f}", s * .84, yy, .33, .33, .22)
        if door: bx(f"{name}_DoorHole", .90, .955, -.95, .22, .48, 1.96, (.12, .10, .10, 1)); bx(f"{name}_DoorLeaf", .96, 1.01, -2.10, -.95, .46, 2.0, col); bx(f"{name}_DoorWin", 1.005, 1.02, -1.95, -1.10, 1.38, 1.90, GLASS_DK); bx(f"{name}_Step", .90, 1.12, -.90, .18, .36, .42, IRON)
        bx(f"{name}_BumperF", -.86, .86, 2.40, 2.56, .40, .56, STEEL); bx(f"{name}_BumperB", -.86, .86, -2.56, -2.40, .40, .56, STEEL); bx(f"{name}_RearWin", -.62, .62, -2.45, -2.40, 1.36, 1.88, GLASS_DK)
        for s in (-1, 1): rod(f"{name}_Rack{s:+d}", (s * .72, .8, 2.36), (s * .72, -2.2, 2.36), .02, IRON); [rod(f"{name}_RackLeg{s:+d}{i}", (s * .72, .7 - .9 * i, 2.18), (s * .72, .7 - .9 * i, 2.36), .016, IRON) for i in range(4)]
        for i in range(6): rod(f"{name}_RackBar{i}", (-.72, .7 - .56 * i, 2.36), (.72, .7 - .56 * i, 2.36), .014, IRON)
    placed(go, (x, y, z), yaw)


def city_bus(name, x, y, z=0.0, yaw=0.0, col=(0.72, 0.68, 0.60, 1), band=(0.66, 0.24, 0.20, 1)):
    def go():
        make_soft_box(f"{name}_Body", (0, 0, 1.62), (2.4, 9.6, 2.6), col, round=.10); bx(f"{name}_Band", -1.215, 1.215, -4.7, 4.7, .75, 1.25, band)
        for s in (-1, 1):
            for i in range(7): bx(f"{name}_Win{s:+d}{i}", s * 1.19, s * 1.225, -4.4 + 1.25 * i, -3.3 + 1.25 * i, 1.55, 2.45, GLASS_DK)
            for yy in (3.1, -2.9): wheel(f"{name}_Tyre{s:+d}{yy:+.1f}", s * 1.08, yy, .48, .48, .28)
        for yy in (-1, 1): bx(f"{name}_End{yy:+d}", -1.0, 1.0, yy * 4.78, yy * 4.83, 1.45, 2.5, GLASS_DK)
    placed(go, (x, y, z), yaw)


def tarp(name, a, b, c, d, col, sag=.25, n=5, thick=.03):
    """a stretched cloth over four corner points, hanging a little in the middle"""
    rows = []
    for i in range(n + 1):
        f = i / n; L = [p + (q - p) * f for p, q in zip(a, d)]; R_ = [p + (q - p) * f for p, q in zip(b, c)]; row = []
        for j in range(n + 1): g = j / n; row.append((L[0] + (R_[0] - L[0]) * g, L[1] + (R_[1] - L[1]) * g, L[2] + (R_[2] - L[2]) * g - sag * 16 * f * (1 - f) * g * (1 - g)))
        rows.append(row)
    m = n + 1; v = [p for r in rows for p in r]; k = len(v); v += [(x, y, z - thick) for x, y, z in v]; f_ = []
    for i in range(n):
        for j in range(n): q = [i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j]; f_ += [q, [k + t for t in q[::-1]]]
    rim = [j for j in range(n)] + [i * m + n for i in range(n)] + [n * m + j for j in range(n, 0, -1)] + [i * m for i in range(n, 0, -1)]
    f_ += [[p, k + p, k + q, q] for p, q in zip(rim, rim[1:] + rim[:1])]
    from .geometry import _finalize_mesh
    return _finalize_mesh(name, v, f_, col)


def bunting(name, a, b, sag=.6, n=14, seed=0, bulbs=False, cols=None):
    """a string of carnival lamps or paper flags between two points"""
    cols = cols or [(0.80, 0.30, 0.34, 1), (0.30, 0.60, 0.58, 1), (0.88, 0.70, 0.30, 1), (0.64, 0.36, 0.62, 1)]; p = catenary(a, b, sag, n); make_tube(f"{name}_Line", p, .012, BLACK, segments=4)
    for i, q in enumerate(p[1:-1]):
        c = cols[(i + seed) % len(cols)]
        if bulbs: ball(f"{name}_Bulb{i}", q[0], q[1], q[2] - .08, .065, c, squash=1.25)
        else: yaw = math.atan2(b[1] - a[1], b[0] - a[0]); make_rot_box(f"{name}_Flag{i}", (q[0], q[1], q[2] - .13), (.22, .02, .24), c, yaw=yaw)


def plastic_chairs(name, x, y, n=4, yaw=0.0, col=(0.20, 0.34, 0.58, 1), z=0.0):
    """moulded chairs bolted in a row on a rail, facing local -y"""
    def go():
        for i in range(n): u = (i - (n - 1) / 2) * .54; make_soft_box(f"{name}_Seat{i}", (u, 0, .43), (.46, .44, .06), col, round=.4); make_soft_box(f"{name}_Back{i}", (u, .22, .67), (.45, .06, .40), col, round=.3)
        W = n * .54; bx(f"{name}_Rail", -W / 2, W / 2, .02, .08, .34, .39, STEEL)
        for k in (-1, 1): bx(f"{name}_Leg{k:+d}", k * W * .36 - .03, k * W * .36 + .03, .02, .08, .03, .35, STEEL); bx(f"{name}_Foot{k:+d}", k * W * .36 - .03, k * W * .36 + .03, -.22, .30, 0, .04, STEEL)
    placed(go, (x, y, z), yaw)


def towers(name, spots, seed=0, lit=.18):
    """blocks of flats, one mesh: spots = [(x, y, z of the ground, w, d, h, colour)], windows on all four sides"""
    rnd = random.Random(seed + 13); b = Batch(name)
    for x, y, z, w, d, h, c in spots:
        b.box(x, y, z - 3, w, d, h + 3, c); b.box(x, y, z + h, w + .4, d + .4, .5, shade(c, .75)); b.box(x + w * .2, y, z + h, 2.2, 2.2, 2.4, shade(c, .85))
        for f in range(int((h - 1) / 3)):
            for i in range(max(1, int(w / 1.9))):
                u = -w / 2 + (i + .5) * w / max(1, int(w / 1.9))
                for s in (-1, 1): b.box(x + u, y + s * (d / 2 + .03), z + 1 + 3 * f, 1.1, .08, 1.4, (0.86, 0.68, 0.40, 1) if rnd.random() < lit else shade(c, .40))
            for i in range(max(1, int(d / 1.9))):
                u = -d / 2 + (i + .5) * d / max(1, int(d / 1.9))
                for s in (-1, 1): b.box(x + s * (w / 2 + .03), y + u, z + 1 + 3 * f, .08, 1.1, 1.4, (0.86, 0.68, 0.40, 1) if rnd.random() < lit else shade(c, .40))
    b.done()


def weeds(name, spots, seed=0, col=(0.42, 0.46, 0.24, 1)):
    """tufts of grass, one mesh: spots = [(x, y, z, height, radius)]"""
    rnd = random.Random(seed + 3); b = Batch(name)
    for x, y, z, h, r in spots:
        c = shade(col, rnd.uniform(.75, 1.2))
        for i in range(8): a = i * 2.399; q = r * math.sqrt((i + .4) / 8) * .6; b._put([(math.cos(a + t) * .018 + dx, math.sin(a + t) * .018 + dy, zz) for zz, dx, dy, ts in ((0, 0, 0, 0), (h * rnd.uniform(.7, 1.1), math.cos(a) * r * .6, math.sin(a) * r * .6, 0)) for t in (0, 2.1, 4.2)], [[2, 1, 0], [3, 4, 5], [0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]], (x + math.cos(a) * q, y + math.sin(a) * q, z - .02), 0, shade(c, rnd.uniform(.85, 1.15)))
    b.done()


def ribbon(name, pts, height, w=.35, up=.02, col=(0.40, 0.46, 0.48, 1), step=.5, seed=0):
    """a thin stream or path lying on the ground along pts (x, y)"""
    rnd = random.Random(seed); q = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step)); q += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    q.append(pts[-1]); rr = []
    for i, (x, y) in enumerate(q):
        a, b = q[max(0, i - 1)], q[min(len(q) - 1, i + 1)]; L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; n = ((b[1] - a[1]) / L, -(b[0] - a[0]) / L); k = w * rnd.uniform(.35, .65); zz = height(x, y); rr.append([(x - n[0] * k, y - n[1] * k, zz - .08), (x + n[0] * k, y + n[1] * k, zz - .08), (x + n[0] * k, y + n[1] * k, zz + up), (x - n[0] * k, y - n[1] * k, zz + up)])
    return loft(name, rr, col)


def leafage(name, spots, col, seed=0):
    """ragged clumps of leaves, one mesh: spots = [(x, y, z of the foot, radius, height)]"""
    rnd = random.Random(seed + 7); b = Batch(name)
    for x, y, z, r, h in spots:
        c = shade(col, rnd.uniform(.72, 1.25)); b.bush(x, y, z, r, h, c, n=8, yaw=rnd.random())
        for i in range(7): a = i * 2.399 + rnd.random(); q = r * .85; b.bush(x + math.cos(a) * q, y + math.sin(a) * q, z + h * rnd.uniform(.05, .7), r * rnd.uniform(.30, .5), h * rnd.uniform(.25, .45), shade(c, rnd.uniform(.8, 1.25)), n=6, yaw=rnd.random())
    b.done()


def disc_poly(rx, rz, cx=0.0, cz=0.0, n=18): return [(cx + rx * math.cos(math.tau * i / n), cz + rz * math.sin(math.tau * i / n)) for i in range(n)]


def pineapple(name, x, y, z, s=1.0, yaw=0.0, fade=1.0, cigar=False):
    """the pineapple in sunglasses, flat paint on a wall facing local -y; s: height of the whole"""
    def go():
        P = lambda nm, poly, c, k: make_prism(f"{name}_{nm}", (0, -.006 - .006 * k, 0), [(u * s, v * s) for u, v in poly], .012, tuple(a * fade + .5 * (1 - fade) for a in c[:3]) + (1,), axis="Y")
        for i in range(7): a = (i - 3) * .36; u, v = math.sin(a), math.cos(a); L = .40 - .035 * abs(i - 3); P(f"Leaf{i}", [(-.05 * v, .10 + .05 * u), (.05 * v, .10 - .05 * u), (u * L, .10 + v * L)], (0.22, 0.46, 0.24, 1), 1)
        P("Body", disc_poly(.21, .30, 0, -.16), (0.88, 0.62, 0.18, 1), 2)
        for i in range(-2, 3): P(f"Cross{i}", [(-.16 + .07 * i, -.33), (-.145 + .07 * i, -.33), (.045 + .05 * i, .06), (.03 + .05 * i, .06)], (0.66, 0.40, 0.12, 1), 3)
        for k in (-1, 1): P(f"Lens{k:+d}", disc_poly(.085, .065, k * .095, -.09, 12), (0.06, 0.06, 0.08, 1), 4)
        P("Bridge", [(-.2, -.075), (.2, -.075), (.2, -.05), (-.2, -.05)], (0.06, 0.06, 0.08, 1), 4); P("Smile", [(-.08, -.25), (0, -.29), (.08, -.25), (0, -.27)], (0.40, 0.16, 0.10, 1), 4)
        if cigar: P("Cigar", [(.05, -.27), (.20, -.23), (.195, -.205), (.045, -.245)], (0.36, 0.22, 0.14, 1), 5)
    placed(go, (x, y, z), yaw)


def bucket(name, x, y, z=0.0, col=(0.80, 0.80, 0.76, 1), r=.15, h=.34, up=True):
    a, b = (r * .84, r) if up else (r, r * .84); make_lathe(name, (x, y, z), [(0, 0), (a, 0), (b, h), (b * .9, h), (a * .9, .03), (0, .03)] if up else [(0, 0), (a, 0), (b, h), (0, h)], col, segments=16)


def umbrella(name, x, y, z=0.0, h=2.35, r=1.5, cols=((0.62, 0.52, 0.42, 1), (0.66, 0.44, 0.38, 1), (0.52, 0.54, 0.56, 1)), tilt=.12, n=8):
    """a market parasol, its panels faded"""
    rod(f"{name}_Pole", (x, y, z), (x + tilt * .3, y, z + h + .35), .025, WOOD, 8); top = (x + tilt * .3, y, z + h + .35)
    for i in range(n):
        a, b = math.tau * i / n, math.tau * (i + 1) / n; E = lambda t, q=1.0, d=0.0: (x + math.cos(t) * r * q, y + math.sin(t) * r * q, z + h + .35 * (1 - q) - math.cos(t) * tilt * q - d); c = cols[i % len(cols)]
        plate(f"{name}_Panel{i}", [top, E(a), E(b)], .015, c); plate(f"{name}_Fringe{i}", [E(a), E(a, 1, .16), E(b, 1, .16), E(b)], .012, shade(c, .85))


def market_stall(name, x, y, yaw=0.0, w=2.4, d=1.2, col=(0.22, 0.34, 0.56, 1), goods="fruit", seed=0, h=2.35):
    """a plank table under a stretched tarp, open to local -y"""
    rnd = random.Random(seed + 21)
    def go():
        for i, (a, b) in enumerate(((-w / 2, -d / 2), (w / 2, -d / 2), (-w / 2, d / 2 + .2), (w / 2, d / 2 + .2))): rod(f"{name}_Pole{i}", (a, b, 0), (a, b, h + (.25 if b > 0 else 0)), .025, WOOD)
        tarp(f"{name}_Tarp", (-w / 2 - .2, -d / 2 - .6, h - .12), (w / 2 + .2, -d / 2 - .6, h - .12), (w / 2 + .2, d / 2 + .3, h + .3), (-w / 2 - .2, d / 2 + .3, h + .3), col, .14); bx(f"{name}_Top", -w / 2, w / 2, -d / 2, d / 2, .74, .80, WOOD); bx(f"{name}_Skirt", -w / 2 + .04, w / 2 - .04, -d / 2 + .02, -d / 2 + .05, .06, .74, shade(BARRIO[seed % 9], .9)); [bx(f"{name}_Leg{i}", a - .04, a + .04, d / 2 - .1, d / 2 - .02, 0, .74, WOOD_DK) for i, a in enumerate((-w / 2 + .06, w / 2 - .06))]
        n = max(2, int(w / .62))
        for i in range(n):
            u = -w / 2 + (i + .5) * w / n; C = [((0.86, 0.60, 0.20, 1), (0.80, 0.40, 0.20, 1)), ((0.40, 0.56, 0.24, 1), (0.52, 0.62, 0.28, 1)), ((0.72, 0.22, 0.18, 1), (0.60, 0.18, 0.18, 1)), ((0.70, 0.52, 0.32, 1), (0.60, 0.42, 0.26, 1))][(i + seed) % 4]
            if goods == "fruit": crate(f"{name}_Tray{i}", u, 0, .80, WOOD, 0, .54, .80, .14); heap_of(f"{name}_Heap{i}", u, 0, .92, .46, .7, .22, C, r=.05, seed=seed * 7 + i)
            else: [make_box(f"{name}_Fold{i}{j}", (u, .1, .83 + .06 * j), (.46, .5, .055), shade(BARRIO[rnd.randrange(9)], 1.1)) for j in range(2 + rnd.randrange(4))]
    placed(go, (x, y, 0), yaw)


def cathedral(name, x, y, z=0.0, yaw=0.0, col=(0.72, 0.68, 0.60, 1), w=26, h=17):
    """a colonial front with two bell towers, facing local -y, on its steps"""
    def go():
        for i in range(6): bx(f"{name}_Step{i}", -w / 2 - 3 + .4 * i, w / 2 + 3 - .4 * i, -6 + .5 * i, 1, .16 * i - (.3 if i == 0 else .02), .16 * (i + 1), shade(col, .85))
        bx(f"{name}_Nave", -w / 2 + 2, w / 2 - 2, 0, 38, 0, h - 1, shade(col, .92)); make_prism(f"{name}_Gable", (0, .4, h - 1), [(-7, 0), (7, 0), (4, 2.4), (1.4, 5), (-1.4, 5), (-4, 2.4)], .8, col, axis="Y")
        for k, u in ((0, 0), (-1, -5.2), (1, 5.2)): q = 1.7 if k == 0 else 1.1; make_prism(f"{name}_Door{k}", (u, -.06, 1.0), [(-q, 0), (q, 0), (q, q * 2.2), (q * .6, q * 2.9), (0, q * 3.2), (-q * .6, q * 2.9), (-q, q * 2.2)], .16, (0.20, 0.13, 0.10, 1), axis="Y")
        make_cyl(f"{name}_Rose", (0, -.05, 11.0), 1.5, .16, (0.24, 0.28, 0.34, 1), axis="Y", segments=20); [bx(f"{name}_Band{i}", -8, 8, -.25, .1, q, q + .35, shade(col, 1.08)) for i, q in enumerate((8.2, 13.6))]
        for k in (-1, 1):
            u = k * (w / 2 - 2.6); bx(f"{name}_Tower{k}", u - 2.8, u + 2.8, -.8, 4.8, 0, h + 3, col); bx(f"{name}_Belfry{k}", u - 2.3, u + 2.3, -.3, 4.3, h + 3, h + 8, shade(col, 1.04)); [bx(f"{name}_BandT{k}{i}", u - 3.0, u + 3.0, -1.0, 5.0, q, q + .4, shade(col, 1.08)) for i, q in enumerate((8.2, h + 2.8))]; bx(f"{name}_Bell{k}", u - .8, u + .8, -.36, -.28, h + 3.8, h + 6.8, (0.14, 0.13, 0.14, 1)); bx(f"{name}_BellS{k}", u - 2.36, u + 2.36, 1.2, 2.8, h + 3.8, h + 6.8, (0.14, 0.13, 0.14, 1)); make_lathe(f"{name}_Dome{k}", (u, 2, h + 8), [(0, 0), (2.4, 0), (2.2, 1.2), (1.4, 2.3), (.4, 2.9), (.12, 4.4), (0, 4.4)], (0.46, 0.40, 0.36, 1), segments=16)
        make_lathe(f"{name}_BigDome", (0, 28, h - 1), [(0, 0), (6, 0), (6, 3), (5.6, 5.6), (3.6, 8.4), (.8, 9.8), (.5, 12), (0, 12)], (0.50, 0.42, 0.38, 1), segments=20)
    placed(go, (x, y, z), yaw)
