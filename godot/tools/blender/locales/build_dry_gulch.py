"""Dry Gulch, the chainsaw-carved ghost town — vol 2 ch 11, draft 1 (2026-12-24).

A plain staging set, painted over from many angles. Built from
vol2_ch11_dickens_dean.json:
  node 15 "There was a tourist trap called Dry Gulch, whereupon one man created a
          whole ghost town and populated it with life sized chainsaw carved wooden
          statues."
  node 16 "It was as if he took that chainsaw and carved a facsimile of Small Wood, a
          gross and deranged echo of itself, given to rot and mold. I don't see how it
          stayed in business unless the guy had a thing on the side selling wooden
          Indians."
  node 19 "One day, taking photographs there for the school paper, I saw what looked
          like myself … a boy takes a photograph of a carved wooden log in the effigy
          of a boy taking a photograph of him."
The look follows the painting (vol2_chainsaw_ghost_town.jpg): false fronts, a boarded
walk, a church at the end of the street, puddles, wet firs and the sea.
The statues ARE the set (they are the town's people, of wood); every one stands on
the stump it was cut from. The wooden Indian outside the store is the old cigar-store
figure the text names; it is kept a plain cloaked shape. PROPOSED: which trades the
fronts belong to, and the horse, the owl, the seated man (from the painting).

The street runs north (+y) from the ticket shed at (4.6, -8) to the church at
y 44; fronts face it at x -5.4 and x 5.6. The boy with the camera is at (-2.3, 3.4).
NEXT (draft 2): a front that copies a real one of the Small Wood sets.
"""
import math, os, random, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_rot_box, make_tube, make_cyl, make_blob, make_soft_box, make_lathe, make_taper_cyl
from _props.stage_kit import *
from _props.stage_kit_b import *

GREY, DARK, PALE, MOSS, MUD, SHAKE = (0.40, 0.37, 0.33, 1), (0.22, 0.20, 0.18, 1), (0.54, 0.50, 0.44, 1), (0.34, 0.42, 0.17, 1), (0.36, 0.31, 0.25, 1), (0.30, 0.28, 0.25, 1)


def height(x, y): return .07 * math.sin(x * .7 + 1) * math.sin(y * .43) + .03 * math.sin(x * 2.1) * math.sin(y * 1.7) - .05 * math.exp(-(x / 2.6) ** 2)


# ── the statues ──────────────────────────────────────────────────

def figure(name, x, y, yaw, s=1.0, pose="stand", hat=None, skirt=False, col=GREY, moss=1.0):
    """a life-sized person cut out of one log with a chainsaw: big planes, no neck to speak of, facing local -y"""
    c = col; d = shade(col, .72); l = shade(col, 1.2)
    def L(nm, rr, cc=c): loft(f"{name}_{nm}", rr, cc)
    def lump(cx, cy, hw, hd, z, tw=0.0, n=9, k=.0): return [(cx + math.cos(t + tw) * hw * (1 + k * ((i * 5) % 3 - 1)), cy + math.sin(t + tw) * hd * (1 + k * ((i * 7) % 3 - 1)), z) for i, t in enumerate([math.tau * q / n for q in range(n)])]
    def go():
        L("Stump", [lump(0, 0, .40, .38, -.18, .1, 11, .05), lump(0, 0, .37, .35, .02, .1, 11, .06), lump(0, 0, .33, .31, .14, .2, 11, .04)], d); up = .14
        if pose == "sit":
            L("Seat", [lump(0, .10, .34, .30, up - .05, .2), lump(0, .10, .31, .28, up + .46, .1)], d)
            for k in (-1, 1): make_tube(f"{name}_Thigh{k:+d}", [(k * .12, .06, up + .54), (k * .15, -.38, up + .56)], .105, c, segments=7); make_tube(f"{name}_Shin{k:+d}", [(k * .15, -.38, up + .56), (k * .17, -.42, up + .04)], .085, c, segments=7); make_rot_box(f"{name}_Boot{k:+d}", (k * .17, -.50, up + .05), (.13, .30, .12), d)
            b = up - .36
        else:
            b = up
            if skirt: L("Skirt", [lump(0, 0, .34, .30, up - .02, .1, 11, .05), lump(0, 0, .29, .25, up + .45, .2, 11, .06), lump(0, 0, .19, .16, up + .92, .1, 11, .04)])
            else:
                for k in (-1, 1): L(f"Leg{k:+d}", [lump(k * .12, -.02, .12, .15, up - .02, .3, 8, .05), lump(k * .115, 0, .105, .115, up + .45, .1, 8, .07), lump(k * .10, 0, .125, .135, up + .90, .2, 8, .05)]); make_rot_box(f"{name}_Boot{k:+d}", (k * .13, -.10, up + .06), (.16, .33, .14), d, yaw=k * .12)
        L("Trunk", [lump(0, .0, .19, .145, b + .84, .2, 10, .05), lump(0, .0, .20, .15, b + 1.05, .1, 10, .06), lump(0, .01, .245, .16, b + 1.34, .2, 10, .05), lump(0, .01, .20, .13, b + 1.46, .0, 10, .05)])
        L("Neck", [lump(0, 0, .085, .085, b + 1.42), lump(0, -.01, .08, .085, b + 1.54)], d); L("Head", [lump(0, -.02, .070, .085, b + 1.50, .2, 9, .05), lump(0, -.03, .098, .115, b + 1.60, .1, 9, .06), lump(0, -.02, .100, .118, b + 1.70, .2, 9, .05), lump(0, -.01, .060, .075, b + 1.78, .1, 9, .05)], l); make_rot_box(f"{name}_Nose", (0, -.145, b + 1.63), (.035, .05, .07), l, roll=.0); make_rot_box(f"{name}_Brow", (0, -.128, b + 1.675), (.15, .04, .025), c); make_rot_box(f"{name}_Mouth", (0, -.137, b + 1.565), (.075, .02, .014), DARK)
        for k in (-1, 1): make_rot_box(f"{name}_Eye{k:+d}", (k * .042, -.140, b + 1.65), (.028, .02, .018), DARK)
        S = lambda k: (k * .25, .0, b + 1.36)
        arms = {"stand": lambda k: [S(k), (k * .31, .0, b + 1.08), (k * .27, -.12, b + .84)], "sit": lambda k: [S(k), (k * .30, -.04, b + 1.10), (k * .16, -.34, b + .98)], "camera": lambda k: [S(k), (k * .33, -.20, b + 1.24), (k * .085, -.27, b + 1.60)], "wave": lambda k: [S(k), (k * .40, -.02, b + 1.36 + (.12 if k > 0 else -.26)), (k * (.44 if k > 0 else .28), -.06, b + (1.80 if k > 0 else .86))], "hold": lambda k: [S(k), (k * .31, -.06, b + 1.10), (k * .06, -.24, b + 1.12)]}[pose]
        for k in (-1, 1): p = arms(k); make_tube(f"{name}_Arm{k:+d}", p, .068, c, segments=7); ball(f"{name}_Hand{k:+d}", *p[-1], .062, l, noise=.15, seed=k + 2); ball(f"{name}_Shoulder{k:+d}", *p[0], .088, c, noise=.12, seed=k + 5)
        if pose == "camera": make_rot_box(f"{name}_Camera", (0, -.255, b + 1.64), (.17, .085, .115), d); make_cyl(f"{name}_Camera_Lens", (0, -.32, b + 1.64), .042, .075, DARK, axis="Y", segments=12); make_rot_box(f"{name}_Camera_Top", (0, -.255, b + 1.71), (.07, .06, .035), d); make_tube(f"{name}_Strap", [(-.085, -.24, b + 1.62), (-.13, -.15, b + 1.42), (-.05, .05, b + 1.50), (.05, .05, b + 1.50), (.13, -.15, b + 1.42), (.085, -.24, b + 1.62)], .012, DARK, segments=5)
        if hat == "cap": L("Cap", [lump(0, -.01, .112, .128, b + 1.70, .1, 10), lump(0, .0, .105, .12, b + 1.77, .1, 10), lump(0, .01, .05, .06, b + 1.82, .1, 10)], d); make_rot_box(f"{name}_Peak", (0, -.16, b + 1.715), (.17, .13, .022), d, roll=.12)
        if hat == "wide": make_lathe(f"{name}_Hat", (0, -.01, b + 1.71), [(0, 0), (.24, .0), (.245, .025), (.125, .03), (.105, .15), (.06, .17), (0, .155)], d, segments=14)
        if hat == "bonnet": L("Bonnet", [lump(0, .0, .125, .135, b + 1.54, .1, 10), lump(0, .015, .138, .145, b + 1.68, .1, 10), lump(0, .03, .07, .09, b + 1.80, .1, 10)], d)
        if hat == "feather": make_tube(f"{name}_Band", [(.11 * math.cos(t), -.02 + .125 * math.sin(t), b + 1.72) for t in [math.tau * q / 12 for q in range(13)]], .018, d, segments=5); [make_rot_box(f"{name}_Feather_{q}", (-.10 + .05 * q, .10, b + 1.86), (.04, .02, .24), l, pitch=(q - 2) * .16) for q in range(5)]; L("Cloak", [lump(0, .02, .33, .23, up + .35, .1, 11, .05), lump(0, .02, .31, .21, b + 1.0, .2, 11, .05), lump(0, .02, .24, .15, b + 1.42, .1, 11, .04)], shade(c, .88))
        for i in range(int(5 * moss)): a = i * 2.4; make_blob(f"{name}_Moss_{i}", (.24 * math.cos(a), .20 * math.sin(a), up + (.02, .55, 1.40, .9, 1.38)[i] + (b - up if i > 1 else 0)), .10 + .03 * (i % 2), MOSS, noise=.3, seed=i, squash=.45)
    placed(go, (x, y, height(x, y) if abs(x) < 4.2 else .22), yaw, s=s)


def horse(name, x, y, yaw):
    def go():
        T = lambda nm, p, r, c=GREY: make_tube(f"{name}_{nm}", p, r, c, segments=8); bx(f"{name}_Base", -.42, .42, -1.15, 1.05, -.15, .12, DARK); loft(f"{name}_Body", [ring_y(v, w, a, b, 11) for v, w, a, b in ((-.86, .12, 1.02, 1.36), (-.72, .24, .86, 1.50), (-.2, .28, .80, 1.44), (.4, .30, .82, 1.46), (.76, .25, .92, 1.50), (.92, .10, 1.06, 1.36))], GREY)
        loft(f"{name}_Neck", [[(-.13, -.80, 1.02), (.13, -.80, 1.02), (.10, -.40, 1.48), (-.10, -.40, 1.48)], [(-.09, -1.10, 1.56), (.09, -1.10, 1.56), (.07, -.74, 1.86), (-.07, -.74, 1.86)]], GREY); loft(f"{name}_Head", [[(-.09, -.84, 1.62), (.09, -.84, 1.62), (.09, -.80, 1.94), (-.09, -.80, 1.94)], [(-.055, -1.38, 1.40), (.055, -1.38, 1.40), (.055, -1.42, 1.58), (-.055, -1.42, 1.58)]], shade(GREY, 1.15)); [make_rot_box(f"{name}_Ear{k}", (k * .06, -.80, 1.99), (.05, .05, .13), GREY) for k in (-1, 1)]; loft(f"{name}_Mane", [[(-.04, -.42, 1.50), (.04, -.42, 1.50), (.03, -.28, 1.58), (-.03, -.28, 1.58)], [(-.04, -.78, 1.92), (.04, -.78, 1.92), (.03, -.64, 2.00), (-.03, -.64, 2.00)]], DARK)
        for i, (u, v) in enumerate(((-.17, -.62), (.17, -.58), (-.17, .68), (.17, .72))): T(f"Leg{i}", [(u, v, 1.0), (u, v + (.03 if v > 0 else -.02), .55), (u, v, .10)], .085); make_rot_box(f"{name}_Hoof{i}", (u, v - .02, .15), (.16, .18, .12), DARK)
        T("Tail", [(0, .90, 1.34), (0, 1.02, 1.05), (0, .98, .55)], .07, DARK); [make_blob(f"{name}_Moss{i}", (.1 * math.sin(i), -.5 + .5 * i, 1.46), .16, MOSS, noise=.3, seed=i, squash=.3) for i in range(3)]
    placed(go, (x, y, .02), yaw)


def owl(name, x, y, z):
    make_cyl(f"{name}_Post", (x, y, z / 2), .20, z, GREY, segments=10); loft(f"{name}_Body", [[(x + math.cos(t) * r, y + math.sin(t) * r * .85, z + h) for t in [math.tau * q / 10 for q in range(10)]] for r, h in ((.16, -.02), (.23, .20), (.21, .44), (.13, .56))], GREY); loft(f"{name}_Head", [[(x + math.cos(t) * r, y + math.sin(t) * r * .9, z + h) for t in [math.tau * q / 10 for q in range(10)]] for r, h in ((.13, .53), (.20, .64), (.19, .78), (.09, .86))], shade(GREY, 1.15))
    for k in (-1, 1): make_cyl(f"{name}_Eye{k}", (x - math.copysign(.17, x) * 1.0, y + k * .075, z + .70), .055, .05, PALE, axis="X", segments=12); make_rot_box(f"{name}_Ear{k}", (x, y + k * .13, z + .88), (.06, .05, .12), GREY); make_rot_box(f"{name}_Wing{k}", (x, y + k * .20, z + .28), (.22, .06, .40), DARK)


# ── the town ─────────────────────────────────────────────────────

def front(k, s, y0, y1, h, hf, kind):
    """a false-fronted shed: rough planks with gaps, a plank door, crooked windows, a boarded walk under a shed roof on posts"""
    rnd = random.Random(k * 3 + 1); X = 5.6 * s if s > 0 else -5.4; D = lambda d: X + s * d; p = f"Front_{k}"; b = Batch(f"{p}_Planks"); w = y1 - y0; c0 = (y0 + y1) / 2; dr, dw = c0 + (.0 if k % 2 else -w * .18), .55; wins = [c0 + w * .28] + ([c0 - w * .32] if k % 2 else [])
    bx(f"{p}_Shell", *sorted((D(.14), D(5.6))), y0 + .08, y1 - .08, .22, h - .02, shade(DARK, .8)); lean = .03 * math.sin(k * 2.3)
    y = y0
    while y < y1 - .05:
        q = min(rnd.uniform(.16, .30), y1 - y); m = y + q / 2; top = (hf - (.5 * abs(m - c0) if kind == "peak" else (.45 if kind == "step" and abs(m - c0) > w * .3 else 0))) + rnd.uniform(-.16, .10); col = shade(GREY if rnd.random() < .7 else PALE, rnd.uniform(.72, 1.2)); segs = [(.22, top)]
        if abs(m - dr) < dw: segs = [(2.32, top)]
        for v in wins:
            if abs(m - v) < .52: segs = [(.22, 1.10), (2.08, top)]
        if rnd.random() < .05: segs = [(a, min(e, h - .3)) for a, e in segs]
        for a, e in segs: b.box(D(.07), m, a, .06, q - .018, max(.1, e - a), col, roll=lean * s * .5)
        y += q
    for a, e in ((y0, 0), (y1, 0)):                          # the side walls, boards laid flat
        for i in range(int(h / .24)): b.box(D(2.9), a, .22 + .24 * i, 5.5, .06, .225, shade(GREY, rnd.uniform(.7, 1.15)), roll=.006 * math.sin(i * 2))
    b.done(); loft(f"{p}_Roof", [[(D(.2), yy, h + .55), (D(6.1), yy, h - .35), (D(6.1), yy, h - .48), (D(.2), yy, h + .42)] for yy in (y0 - .2, y1 + .2)], SHAKE)
    bx(f"{p}_Door", *sorted((D(.10), D(.02))), dr - dw + .06, dr + dw - .06, .24, 2.22, shade(DARK, 1.5)); [bx(f"{p}_Door_Z{i}", *sorted((D(.03), D(-.03))), dr - dw + .08, dr + dw - .08, z, z + .13, GREY) for i, z in enumerate((.5, 1.85))]; [bx(f"{p}_Door_J{q}", *sorted((D(.06), D(-.06))), dr + q * dw - .06, dr + q * dw + .06, .22, 2.34, PALE) for q in (-1, 1)]; bx(f"{p}_Door_L", *sorted((D(.06), D(-.07))), dr - dw - .14, dr + dw + .14, 2.28, 2.42, PALE); ball(f"{p}_Door_Knob", D(-.05), dr + dw - .18, 1.2, .045, DARK)
    for i, v in enumerate(wins): bx(f"{p}_Win{i}_Dark", *sorted((D(.13), D(.10))), v - .5, v + .5, 1.08, 2.1, (0.09, 0.10, 0.11, 1)); [bx(f"{p}_Win{i}_{nm}", *sorted((D(.06), D(-.05))), a, e, z0, z1, PALE) for nm, a, e, z0, z1 in (("L", v - .58, v - .46, 1.0, 2.18), ("R", v + .46, v + .58, 1.0, 2.18), ("B", v - .62, v + .62, .98, 1.10), ("T", v - .62, v + .62, 2.08, 2.20), ("M", v - .03, v + .03, 1.1, 2.08), ("H", v - .46, v + .46, 1.56, 1.61))]
    bx(f"{p}_Cornice", *sorted((D(.0), D(-.16))), y0 - .05, y1 + .05, hf - (.95 if kind == "peak" else .30), hf - (.80 if kind == "peak" else .12), PALE)
    # the board over the door has no words on it: the game writes them
    bx(f"{p}_SignBoard", *sorted((D(.03), D(-.07))), c0 - w * .30, c0 + w * .30, h + .15 if hf - h > 1.2 else 2.62, (h + .15 if hf - h > 1.2 else 2.62) + .52, shade(PALE, .85)); [bx(f"{p}_SignLetters_{i}", *sorted((D(-.07), D(-.09))), c0 - w * .24 + i * w * .085, c0 - w * .24 + i * w * .085 + w * .05, (h + .15 if hf - h > 1.2 else 2.62) + .13, (h + .15 if hf - h > 1.2 else 2.62) + .39, DARK) for i in range(6)]
    # the walk and its roof
    d = Batch(f"{p}_Walk"); y = y0
    while y < y1 - .02: q = min(.21, y1 - y); d.box(D(-.92), y + q / 2, .10 + .02 * rnd.random(), 1.78, q - .02, .12, shade(GREY, rnd.uniform(.7, 1.15))); y += q
    d.done(); bx(f"{p}_Walk_Bearer", *sorted((D(-1.7), D(-1.55))), y0, y1, -.15, .10, DARK)
    if kind != "bare":
        sag = .08 * math.sin(k * 1.7); loft(f"{p}_Awning", [[(D(.0), yy, 2.98), (D(-2.0), yy, 2.52 + (sag if yy > c0 else 0)), (D(-2.0), yy, 2.44 + (sag if yy > c0 else 0)), (D(.0), yy, 2.88)] for yy in (y0 + .02, y1 - .02)], SHAKE); n = max(2, int(w / 2.3))
        for i in range(n + 1): yy = y0 + .15 + (w - .3) * i / n; beam(f"{p}_Post_{i}", (D(-1.72), yy, -.1), (D(-1.76), yy + .05 * math.sin(i + k), 2.55), .15, .15, shade(GREY, .85)); (beam(f"{p}_Brace_{i}", (D(-1.72), yy, 2.0), (D(-1.72), yy + (.45 if i < n else -.45), 2.5), .08, .08, GREY))
        bx(f"{p}_Plate", *sorted((D(-1.66), D(-1.82))), y0, y1, 2.42, 2.54, GREY)
        for i in range(n): (rod(f"{p}_Rail_{i}", (D(-1.72), y0 + .15 + (w - .3) * i / n, .95), (D(-1.72), y0 + .15 + (w - .3) * (i + 1) / n, .92), .045, GREY, 7) if (i + k) % 2 and abs(y0 + (w * (i + .5)) / n - dr) > 1.0 else None)
    for i in range(5): make_blob(f"{p}_Moss_{i}", (D(-.6 - .3 * (i % 3)) if kind != "bare" else D(.5), y0 + w * (i + .5) / 5, 2.84 - .08 * (i % 3) if kind != "bare" else h + .4), .34, MOSS, noise=.35, seed=i + k, squash=.22)


def church():
    y0 = 40.0; c = GREY; b = Batch("Church_Boards"); rnd = random.Random(5)
    bx("Church_Shell", -3.4, 3.4, y0 + .1, y0 + 10, 0, 4.2, DARK)
    for i in range(18): z = .1 + .24 * i; [b.box(a, y0, z, w, .10, .22, shade(c, rnd.uniform(.72, 1.15))) for a, w in (((-2.28, 2.44), (2.28, 2.44)) if z < 2.7 else ((0, 7.0),))]; [b.box(s * 3.45, y0 + 5, z, .10, 10, .22, shade(c, rnd.uniform(.72, 1.15))) for s in (-1, 1)]
    for i in range(12): z = 4.4 + .24 * i; b.box(0, y0, z, max(.4, 7.0 * (1 - (i + .3) / 12.5)), .10, .22, shade(c, rnd.uniform(.72, 1.15)))
    b.done(); loft("Church_Roof", [[(-3.9, y, 4.1), (0, y, 7.35), (3.9, y, 4.1), (3.9, y, 4.28), (0, y, 7.55), (-3.9, y, 4.28)] for y in (y0 - .35, y0 + 10.3)], SHAKE)
    t = Batch("Church_Tower"); [t.box(0, y0 + .3, 5.0 + .24 * i, 2.1, 2.1, .225, shade(c, rnd.uniform(.72, 1.15))) for i in range(16)]; t.done()
    for a in (-1, 1):
        for q in (-1, 1): beam(f"Belfry_Post_{a}{q}", (a * .85, y0 + .3 + q * .85, 8.8), (a * .85, y0 + .3 + q * .85, 10.5), .18, .18, c)
    bx("Belfry_Rail", -1.05, 1.05, y0 - .75, y0 + 1.35, 8.84, 9.0, PALE); make_lathe("Belfry_Bell", (0, y0 + .3, 9.45), [(0, .55), (.10, .52), (.17, .35), (.22, .12), (.32, 0), (.28, 0), (0, .1)][::-1], (0.36, 0.32, 0.22, 1), segments=14); rod("Belfry_BellBar", (-.85, y0 + .3, 10.0), (.85, y0 + .3, 10.0), .05, DARK); make_taper_cyl("Belfry_Spire", (0, y0 + .3, 12.0), 1.45, .04, 3.1, SHAKE, segments=8); rod("Belfry_CrossV", (0, y0 + .3, 13.4), (.05, y0 + .3, 14.5), .05, c); rod("Belfry_CrossH", (-.28, y0 + .3, 14.08), (.32, y0 + .3, 14.18), .05, c)
    bx("Church_Door", -.95, .95, y0 - .02, y0 + .12, .2, 2.7, shade(DARK, .7)); [bx(f"Church_DoorLeaf_{k}", *sorted((k * .04, k * .92)), y0 - .08, y0 - .02, .22, 2.5, shade(DARK, 1.4)) for k in (-1, 1)]; [bx(f"Church_Jamb_{k}", k * 1.05 - .10, k * 1.05 + .10, y0 - .12, y0, 0, 2.8, PALE) for k in (-1, 1)]; loft("Church_Hood", [[(-1.3, y, 2.75), (0, y, 3.35), (1.3, y, 2.75)] for y in (y0 - .16, y0)], PALE); make_cyl("Church_Rose", (0, y0 - .07, 4.15), .52, .12, (0.10, 0.11, 0.12, 1), axis="Y", segments=16); [make_rot_box(f"Church_RoseBar_{i}", (0, y0 - .14, 4.15), (1.04, .04, .06), PALE, pitch=i * math.pi / 3) for i in range(3)]; [bx(f"Church_Step_{i}", -1.5, 1.5, y0 - .5 - .35 * i, y0 - .1 - .35 * i, -.1, .22 - .1 * i, GREY) for i in range(2)]


def main():
    clear_scene(); rnd = random.Random(33)
    def tint(x, y, z):
        w = math.sin(x * 1.3 + 2) * math.sin(y * .9) + .5 * math.sin(x * .45) * math.sin(y * .31 + 1); n = .92 + .12 * math.sin(x * 2.7) * math.sin(y * 2.3)
        return shade((0.30, 0.34, 0.17, 1), n) if abs(x) > 3.9 or w > 1.05 else shade(MUD, n)
    painted_ground("Street", -9, 9, -16, 40, .5, height, tint, skirt=1); bx("Land_W", -90, -9, -60, 130, -.5, -.02, (0.28, 0.33, 0.17, 1)); bx("Land_E", 9, 90, -60, 130, -.5, -.02, (0.28, 0.33, 0.17, 1)); bx("Land_N", -9, 9, 40, 130, -.5, -.02, (0.28, 0.33, 0.17, 1)); bx("Land_S", -9, 9, -60, -16, -.5, -.03, (0.33, 0.32, 0.30, 1))
    for i, (x, y, a, b) in enumerate(((.5, -3.5, 1.3, 2.4), (-1.4, 7.4, 1.0, 2.0), (1.5, 11.5, 1.2, 3.0), (-.6, 18, 1.5, 2.6), (1.0, 25, 1.1, 3.0), (-1.4, 32, 1.4, 2.4), (2.4, 4.0, .7, 1.5))): loft(f"Puddle_{i}", [[(x + math.cos(t) * a * (1 + .22 * math.sin(3 * t + i)), y + math.sin(t) * b * (1 + .18 * math.cos(2 * t + i)), z) for t in [math.tau * q / 20 for q in range(20)]] for z in (-.12, height(x, y) + .012)], (0.48, 0.51, 0.54, 1))
    L = [(-1, -4.4, 1.6, 3.1, 4.3, "flat"), (-1, 1.8, 9.2, 3.3, 5.6, "step"), (-1, 9.5, 14.2, 2.9, 4.4, "peak"), (-1, 14.5, 22.4, 3.4, 6.4, "step"), (-1, 22.8, 28.0, 3.0, 4.2, "bare"), (-1, 28.4, 35.6, 3.2, 5.2, "peak"), (1, -2.0, 4.8, 3.2, 5.0, "peak"), (1, 5.2, 10.4, 2.9, 4.2, "flat"), (1, 10.8, 18.6, 3.5, 6.0, "step"), (1, 19.0, 24.4, 3.0, 4.6, "peak"), (1, 24.8, 33.4, 3.3, 5.4, "step")]
    for k, a in enumerate(L): front(k, *a)
    church()
    # the ticket shed where one pays, its board and its chain
    bx("Ticket_Shed", 3.6, 5.6, -9.2, -7.2, 0, 2.5, GREY); loft("Ticket_Roof", [[(x, -9.7, 2.45), (x, -8.2, 3.2), (x, -6.7, 2.45), (x, -6.7, 2.6), (x, -8.2, 3.36), (x, -9.7, 2.6)] for x in (3.2, 6.0)], SHAKE); bx("Ticket_Hatch", 3.52, 3.60, -8.8, -7.6, 1.05, 1.95, DARK); bx("Ticket_Counter", 3.25, 3.62, -8.95, -7.45, .96, 1.05, PALE); bx("Ticket_Flap", 2.75, 3.6, -8.8, -7.6, 1.98, 2.03, GREY); [bx(f"Ticket_Card_{i}", 3.56, 3.60, -8.9 + .34 * i, -8.65 + .34 * i, .55, .85, SPINES[i + 2]) for i in range(4)]; [bx(f"Ticket_Log_Stock_{i}", 3.55, 3.60, -9.2, -7.2, .24 * i, .24 * i + .01, DARK) for i in range(10)]
    for s in (-1, 1): make_taper_cyl(f"Gate_Post_{s}", (s * 3.3 - .4, -5.6, 2.3), .26, .21, 4.9, GREY, segments=9)
    beam("Gate_Beam", (-4.1, -5.6, 4.6), (3.3, -5.6, 4.5), .30, .34, GREY); bx("Gate_Board", -2.6, 1.8, -5.68, -5.52, 3.45, 4.15, PALE); [rod(f"Gate_Chain_{i}", (x, -5.6, 4.15), (x, -5.6, 4.5), .02, DARK) for i, x in enumerate((-2.2, 1.4))]; [bx(f"Gate_Letters_{i}", -2.2 + .42 * i, -1.92 + .42 * i, -5.72, -5.68, 3.6, 4.0, DARK) for i in range(9) if i != 3]; owl("Owl", 2.9, -5.6, 4.72)
    for i in range(10): beam(f"HitchRail_Post_{i}", (3.35 if i % 2 else 3.35, 12.0 + 1.6 * (i // 2) * (1 if i < 8 else 0), -.1), (3.35, 12.0 + 1.6 * (i // 2) * (1 if i < 8 else 0), 1.05), .12, .12, GREY) if i < 4 else None
    rod("HitchRail", (3.35, 11.6, 1.0), (3.35, 14.0, .98), .06, GREY, 8)
    # the town's people, all of wood
    figure("Boy_With_Camera", -2.3, 3.4, .55, .95, "camera", "cap", col=PALE)
    figure("Man_Hat", -3.45, 7.2, .9, 1.02, "stand", "wide"); figure("Wooden_Indian", -3.55, 10.4, 1.2, 1.04, "hold", "feather", col=shade(GREY, .95)); figure("Woman_Bonnet", 3.6, 8.2, -1.2, .97, "hold", "bonnet", True); figure("Old_Man_Sitting", 3.7, 3.1, -1.3, 1.0, "sit", "wide"); figure("Man_Waving", 2.6, 16.4, -.5, 1.03, "wave", "wide"); figure("Woman_Two", -3.3, 17.6, .8, .98, "stand", "bonnet", True); figure("Child", -2.9, 18.6, .6, .70, "hold", None); figure("Sheriff", 3.3, 21.4, -.9, 1.04, "stand", "wide", col=PALE); figure("Man_Two", -3.2, 25.6, 1.0, 1.0, "hold", "cap"); figure("Woman_Three", 3.2, 28.4, -1.0, .97, "stand", None, True); figure("Preacher", 1.9, 37.6, -.2, 1.05, "wave", None, col=shade(GREY, .85)); figure("Child_Two", -1.8, 36.9, .2, .72, "stand", "cap")
    horse("Horse", -2.7, 13.0, 1.15)
    # barrels, a bench, a cart wheel, logs waiting to be cut and the saw's horse
    for i, (x, y) in enumerate(((4.9, 5.6), (4.85, 6.3), (-4.7, 12.4), (4.8, 19.6), (-4.6, 24.0))): make_lathe(f"Barrel_{i}", (x, y, .22), [(0, 0), (.25, 0), (.31, .40), (.26, .82), (.23, .82), (.23, .76), (0, .76)], shade(GREY, .8 + .1 * (i % 3)), segments=14); [make_lathe(f"Barrel_{i}_Hoop{j}", (x, y, .22 + z), [(r, 0), (r + .012, 0), (r + .012, .05), (r, .05)], DARK, segments=14, loop=True) for j, (z, r) in enumerate(((.12, .272), (.62, .285)))]
    make_tube("CartWheel", [(4.92 + .10 * math.sin(t), 1.0 + .62 * math.cos(t), .86 + .62 * math.sin(t)) for t in [math.tau * q / 20 for q in range(21)]], .05, GREY, segments=6); [rod(f"CartWheel_Spoke_{i}", (4.92, 1.0, .86), (4.92 + .1 * math.sin(i * .628), 1.0 + .6 * math.cos(i * .628), .86 + .6 * math.sin(i * .628)), .025, GREY) for i in range(10)]
    for i in range(5): make_cyl(f"Log_{i}", (-3.0 + .02 * i, -10.6 + .52 * (i % 3) + (.26 if i > 2 else 0), .26 + (.44 if i > 2 else 0)), .25, 2.6, (0.42, 0.32, 0.23, 1), axis="X", segments=12); [make_cyl(f"Log_{i}_End{k}", (-3.0 + k * 1.31, -10.6 + .52 * (i % 3) + (.26 if i > 2 else 0), .26 + (.44 if i > 2 else 0)), .22, .02, (0.66, 0.52, 0.36, 1), axis="X", segments=12) for k in (-1, 1)]
    figure("Half_Cut", -1.0, -9.2, .1, .98, "stand", None, col=(0.62, 0.48, 0.33, 1), moss=0); ch = Batch("Sawdust"); [ch.box(-1.0 + rnd.gauss(0, .7), -9.3 + rnd.gauss(0, .6), .0, .07, .05, .03, (0.74, 0.60, 0.40, 1), yaw=rnd.uniform(0, 3)) for _ in range(160)]; ch.done(); make_rot_box("Chainsaw_Body", (.1, -9.7, .14), (.36, .20, .20), (0.72, 0.30, 0.12, 1), yaw=.4); make_rot_box("Chainsaw_Bar", (.48, -9.54, .13), (.52, .02, .09), STEEL, yaw=.4); make_tube("Chainsaw_Grip", [(-.08, -9.86, .24), (-.02, -9.80, .36), (.16, -9.70, .36), (.18, -9.66, .24)], .018, BLACK, segments=6)
    for i in range(90): x = rnd.choice([-1, 1]) * rnd.uniform(3.1, 3.4) if i % 2 else rnd.choice([-1, 1]) * rnd.uniform(8, 16); y = rnd.uniform(-12, 38); grass(f"Weeds_{i}", x, y, 0, rnd.uniform(.25, .6), .25, shade((0.36, 0.42, 0.20, 1), rnd.uniform(.7, 1.2)), 8, i)
    for i in range(66): s = -1 if i % 2 else 1; x = s * (14 + 5 * (i % 5) + rnd.uniform(-1, 1)); fir(f"Fir_{i}", x, -14 + 1.05 * i + rnd.uniform(-1, 1), 0, rnd.uniform(9, 17), rnd.uniform(2.2, 3.2), seed=i, col=(0.18, 0.25, 0.19, 1))
    for i in range(14): fir(f"FirN_{i}", -26 + 4 * i, 62 + 5 * (i % 3), 0, 13 + 3 * (i % 3), 3, seed=i + 90, col=(0.20, 0.27, 0.22, 1))
    for i in range(9): make_blob(f"Hill_{i}", (-120 + 27 * i, 150 + 14 * (i % 3), -6), 42 - 3 * i, (0.26, 0.32, 0.28, 1), noise=.12, seed=i, squash=.75, rings=7, segments=12)
    bx("Sea", 60, 600, 90, 500, -6, -3, (0.46, 0.52, 0.55, 1)); [make_blob(f"SeaStack_{i}", (130 + 26 * i, 190 + 20 * i, -4), 13 - 2 * i, (0.34, 0.36, 0.38, 1), noise=.2, seed=i, squash=1.2) for i in range(3)]
    out("dry_gulch", gamma=.7)


if __name__ == "__main__": main()
