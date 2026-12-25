"""_props/stage_kit_b.py — more words for plain staging sets (2026-12-24, draft 1).

Beside stage_kit.py: the big things the places of volumes 1 to 4 need and the
rooms of volume 5's prologue did not — aircraft, a helicopter, a 1940s car,
pumpjacks, palms, street lamps, poles and wires, rubble, stacked house lights
on a hill. Same rules: Blender metres, x east, y north, z up; solid shapes,
nothing paper-thin; glass is vertex alpha below 1.

placed(build, …) runs a builder at the origin and then moves everything it made:
an aeroplane is drawn nose to +y on its own axes and hung in a bank afterwards.
"""
import math, random
from .geometry import (make_box, make_cyl, make_rot_box, make_tube, make_lathe, make_prism, make_blob, make_soft_box,
                       make_taper_cyl, make_gable, catenary, _finalize_mesh, bpy)
from .stage_kit import bx, rod, beam, shade, ball, rock, GLASS

STEEL, RUST, BLACK, TYRE, RUBBER = (0.55, 0.57, 0.60, 1), (0.42, 0.24, 0.15, 1), (0.09, 0.09, 0.10, 1), (0.10, 0.10, 0.10, 1), (0.13, 0.13, 0.13, 1)
GLASS_DK = (0.20, 0.26, 0.32, 0.45)


# ── shapes ─────────────────────────────────────────────────────────

def loft(name, rings, col, closed=False):
    """a skin over rings of points (all rings the same number): a hull, a fuselage, a car body.
    closed=True joins the last ring to the first (a torus), else both ends are capped"""
    n = len(rings[0]); m = len(rings); verts = [p for r in rings for p in r]; faces = []
    for i in range(m if closed else m - 1):
        a, b = i * n, ((i + 1) % m) * n
        faces += [[a + s, a + (s + 1) % n, b + (s + 1) % n, b + s] for s in range(n)]
    if not closed: faces += [list(range(n))[::-1], [(m - 1) * n + s for s in range(n)]]
    return _finalize_mesh(name, verts, faces, col)


def ring_y(y, hw, zb, zt, n=14, x=0.0, power=2.0):
    """a ring across the y axis: half width hw, from zb to zt; power above 2 makes it squarer"""
    out = []; zc, hz = (zb + zt) / 2.0, (zt - zb) / 2.0
    for s in range(n):
        a = math.tau * (s + .5) / n; c, d = math.cos(a), math.sin(a); k = 2.0 / power
        out.append((x + math.copysign(abs(c) ** k, c) * hw, y, zc + math.copysign(abs(d) ** k, d) * hz))
    return out


def plate(name, pts, thick, col):
    """a flat plate over any four or more corner points, `thick` thick across its own normal"""
    a, b, c = pts[0], pts[1], pts[2]; u = [q - p for p, q in zip(a, b)]; v = [q - p for p, q in zip(a, c)]
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); L = math.sqrt(sum(k * k for k in n)) or 1.0; n = [k / L * thick / 2.0 for k in n]
    return loft(name, [[tuple(p[i] - n[i] for i in range(3)) for p in pts], [tuple(p[i] + n[i] for i in range(3)) for p in pts]], col)


def placed(build, at=(0, 0, 0), yaw=0.0, pitch=0.0, roll=0.0, s=1.0):
    """run build() and move all it made: roll about y, pitch about x (nose up), yaw about z, then to `at`"""
    before = set(bpy.data.objects) if bpy else set(); build()
    if not bpy: return
    cr, sr, cp, sp, cy, sy = math.cos(roll), math.sin(roll), math.cos(pitch), math.sin(pitch), math.cos(yaw), math.sin(yaw)
    for o in set(bpy.data.objects) - before:
        for v in o.data.vertices:
            x, y, z = (k * s for k in v.co); x, z = x * cr + z * sr, -x * sr + z * cr; y, z = y * cp - z * sp, y * sp + z * cp; v.co = (at[0] + x * cy - y * sy, at[1] + x * sy + y * cy, at[2] + z)
        o.data.update()


# ── aircraft (nose to +y, wings along x, drawn round the fuselage axis) ──

def airfoil(name, side, x0, x1, y0, y1, c0, c1, z0, z1, t0, t1, col):
    """half a wing: root at x0 (leading edge y0, chord c0) to tip at x1; side -1 or +1"""
    def sec(x, y, c, z, t): return [(side * x, y, z), (side * x, y - .12 * c, z + t * .5), (side * x, y - .40 * c, z + t * .55), (side * x, y - c, z), (side * x, y - .45 * c, z - t * .35), (side * x, y - .1 * c, z - t * .4)]
    a = [sec(x0, y0, c0, z0, t0), sec(x1, y1, c1, z1, t1), sec(x1 + .22 * c1, y1 - .28 * c1, c1 * .45, z1, t1 * .5)]
    return loft(name, a, col)


def engine(name, x, y, z, r, L, col, prop=0.0, blades=3, jet=False, seed=0):
    loft(f"{name}_Cowl", [ring_y(y - L, r * .35, z - r * .35, z + r * .35, 12, x), ring_y(y - L * .5, r * .85, z - r * .85, z + r * .85, 12, x), ring_y(y - L * .1, r, z - r, z + r, 12, x), ring_y(y, r * .86, z - r * .86, z + r * .86, 12, x)], col)
    loft(f"{name}_Mouth", [ring_y(y - .02, r * .7, z - r * .7, z + r * .7, 12, x), ring_y(y + .04 * r, r * .7, z - r * .7, z + r * .7, 12, x)], BLACK)
    if jet: return
    loft(f"{name}_Spinner", [ring_y(y, r * .28, z - r * .28, z + r * .28, 10, x), ring_y(y + r * .45, r * .06, z - r * .06, z + r * .06, 10, x)], STEEL)
    for k in range(blades):
        a = seed * .7 + math.tau * k / blades; make_rot_box(f"{name}_Blade_{k}", (x + math.sin(a) * prop * .5, y + r * .2, z + math.cos(a) * prop * .5), (.10 * prop, .07, prop * .96), BLACK, roll=0.0, pitch=a)


def aeroplane(name, L, R, span, chord, col, *, tip=None, sweep=0.0, dihedral=.05, wing_z=0.0, wing_y=None, engines=(), er=None, prop=0.0, blades=3, jet=False,
              nose=True, tail=1.0, bi=0.0, float_hull=False, glassnose=False, portholes=0, stripe=None, gear=False, trim=None, cockpit=None, square=2.0, taper=.12):
    """one aircraft: L long, R fuselage half width. engines: distances out along each wing; nose=True also puts one in the nose"""
    trim = trim or shade(col, .8); y1, y0 = L * .42, -L * .58; H = R * (1.35 if float_hull else 1.12); tip = tip or chord * .5; wy = L * .12 if wing_y is None else wing_y
    k = [(y1, .30 if not nose else .72), (y1 - .04 * L, .62 if not nose else .92), (y1 - .11 * L, .92), (y1 - .22 * L, 1.0), (y0 + .42 * L, 1.0), (y0 + .22 * L, .72), (y0 + .07 * L, .38), (y0, taper)]
    rr = []
    for y, q in k: lift = R * .75 * (1 - q) if y < 0 else 0.0; rr.append(ring_y(y, R * q, -H * q + lift, H * q + lift * (.55 if y < 0 else 1), 16, power=square))
    loft(f"{name}_Fuselage", rr, col)
    if float_hull: loft(f"{name}_Keel", [ring_y(y1 - .02 * L, R * .1, -H * .7, -H * .5, 8), ring_y(y1 - .14 * L, R * .8, -H * 1.35, -H * .3, 8), ring_y(0, R * .95, -H * 1.4, -H * .2, 8), ring_y(y0 + .3 * L, R * .4, -H * .9, -H * .2, 8), ring_y(y0 + .18 * L, R * .1, -H * .5, -H * .2, 8)], trim)
    zs = ([wing_z] if not bi else [-R * .8, -R * .8 + bi])
    for w, z in enumerate(zs):
        for s in (-1, 1): airfoil(f"{name}_Wing{w}_{s:+d}", s, 0.0 if bi and w else R * .55, span / 2 - .1 * tip, wy + chord * .4, wy + chord * .4 - sweep, chord, tip, z, z + dihedral * span / 2, chord * .14, tip * .11, col if not bi or w else shade(col, .93))
    if bi:
        for s in (-1, 1):
            for j, f in enumerate((.42, .82)):
                for q in (-.30, .28): rod(f"{name}_Strut_{s:+d}{j}{q:+.1f}", (s * f * span / 2, wy + q * chord, zs[0] + dihedral * f * span / 2), (s * f * span / 2, wy + q * chord, zs[1] + dihedral * f * span / 2), .045, trim)
                a, b = (s * f * span / 2, wy, zs[0] + .05), (s * (f - .36) * span / 2, wy, zs[1]); rod(f"{name}_Wire_{s:+d}{j}", a, b, .018, STEEL, 5)
        for s in (-1, 1): rod(f"{name}_Cabane_{s:+d}", (s * R * .6, wy, R * .7), (s * R * .9, wy, zs[1] + .05), .04, trim)
    for i, e in enumerate(engines):
        for s in (-1, 1):
            f = e / (span / 2); le = wy + chord * .4 - sweep * f; r = er or chord * .22; zz = wing_z + dihedral * e
            if jet: engine(f"{name}_Eng{i}{s:+d}", s * e, le + r * 1.6, zz - r * 1.5, r, r * 4.2, STEEL, jet=True); bx(f"{name}_Pylon{i}{s:+d}", s * e - .1, s * e + .1, le - r * 1.8, le + r * .4, zz - r * .9, zz + .05, col)
            else: engine(f"{name}_Eng{i}{s:+d}", s * e, le + r * 1.5, zz, r, r * 4.5, trim, prop, blades, seed=i + (s > 0))
    if nose and prop and not jet: engine(f"{name}_NoseEng", 0, y1 + R * .5, 0, R * .74, R * 1.6, trim, prop, blades, seed=2)
    ty = y0 + .13 * L; th = span * .13 * tail + R * .8; tc = L * .14
    plate(f"{name}_Fin", [(0, y0 + .02 * L, R * .5), (0, ty + tc * .9, R * .8), (0, y0 + tc * .55, R * .5 + th), (0, y0 - .01 * L, R * .5 + th)], max(.09, R * .10), stripe or col)
    for s in (-1, 1): airfoil(f"{name}_Tail_{s:+d}", s, 0.0, span * .19 * tail, ty + tc * .35, ty - tc * (.05 + sweep / span), tc * .95, tc * .55, R * .55, R * .6 + dihedral * span * .1, max(.09, tc * .12), max(.06, tc * .08), col)
    cy = cockpit if cockpit is not None else (.26 if not nose else .12)
    if not float_hull and not jet and R < 1.0: make_blob(f"{name}_Canopy", (0, L * (cy - .10), R * .95), R * .62, GLASS_DK, noise=0, squash=.75, rings=8, segments=12)
    else:
        for s in (-1, 1): plate(f"{name}_Screen_{s:+d}", [(s * R * .08, y1 - .075 * L, H * .62), (s * R * .66, y1 - .11 * L, H * .60), (s * R * .60, y1 - .125 * L, H * .84), (s * R * .08, y1 - .11 * L, H * .92)], .06, BLACK)
    if glassnose: make_blob(f"{name}_NoseGlass", (0, y1 - .02 * L, -H * .02), R * .62, GLASS_DK, noise=0, squash=1.0, rings=8, segments=12)
    for i in range(portholes):
        y = L * .24 - i * L * .5 / portholes
        for s in (-1, 1): bx(f"{name}_Port_Stock_{i}{s:+d}", s * R * .93, s * R * 1.02, y - .16, y + .16, H * .12, H * .12 + .40, BLACK)
    if stripe:
        for s in (-1, 1): bx(f"{name}_Stripe_{s:+d}", s * R * .985, s * R * 1.012, y0 + .42 * L, y1 - .22 * L, -H * .08, H * .06, stripe)
    if gear:
        for s in (-1, 1):
            x = s * max(R * 1.5, .9); g = -R - gear; rod(f"{name}_GearLeg_{s:+d}", (s * R * .5, wy, -R * .6), (x, wy + .1, g + .3), .06, trim); wheel(f"{name}_Wheel_{s:+d}", x, wy + .1, g + .3, .32, .16)
        rod(f"{name}_TailLeg", (0, y0 + .08 * L, -R * .02), (0, y0 + .05 * L, -R * .7), .04, trim); wheel(f"{name}_TailWheel", 0, y0 + .05 * L, -R * .75, .13, .08)


def wheel(name, x, y, z, r, w, hub=STEEL):
    make_cyl(name, (x, y, z), r, w, TYRE, axis="X", segments=18); make_cyl(f"{name}_Hub", (x, y, z), r * .55, w + .02, hub, axis="X", segments=14)


def helicopter(name, body=(0.13, 0.15, 0.19, 1)):
    """a light turbine helicopter on its skids, nose to +y, ground at z 0; 10.7 m rotor, blades drooping"""
    P = [(2.95, .10, .95, 1.10), (2.70, .48, .70, 1.45), (2.2, .80, .58, 1.95), (1.4, .98, .52, 2.42), (.4, 1.02, .50, 2.62), (-.8, 1.0, .55, 2.62), (-1.8, .78, .85, 2.50), (-2.5, .42, 1.40, 2.30)]
    loft(f"{name}_Body", [ring_y(y, hw, a, b, 18, power=2.6) for y, hw, a, b in P], body)
    loft(f"{name}_Boom", [ring_y(-2.2, .36, 1.62, 2.26, 12), ring_y(-4.6, .22, 1.88, 2.26, 12), ring_y(-7.0, .16, 2.02, 2.30, 12)], body)
    for s in (-1, 1):                                        # glass: windscreen, front door, rear door, stood just off the skin
        plate(f"{name}_Windscreen_{s:+d}", [(s * .06, 2.60, 1.62), (s * .62, 2.32, 1.55), (s * .78, 1.60, 2.18), (s * .06, 1.62, 2.44)], .04, GLASS_DK)
        for nm, a, b in (("Front", .55, 1.50), ("Rear", -.75, .40)): bx(f"{name}_Door{nm}_{s:+d}", s * .985, s * 1.035, a, b, 1.38, 2.10, GLASS_DK)
        for nm, y in (("Front", .47), ("Rear", -.84)): bx(f"{name}_Jamb{nm}_{s:+d}", s * .98, s * 1.045, y - .03, y + .03, .62, 2.22, shade(body, .6))
        make_tube(f"{name}_Skid_{s:+d}", [(s * 1.12, -1.7, .06), (s * 1.12, 1.9, .06), (s * 1.12, 2.35, .16), (s * 1.12, 2.55, .34)], .055, STEEL, segments=8)
        for y in (-.95, 1.05): make_tube(f"{name}_SkidLeg_{s:+d}{y:+.1f}", [(s * 1.12, y, .08), (s * .95, y, .36), (s * .45, y, .60)], .05, STEEL, segments=8)
        bx(f"{name}_Step_{s:+d}", s * .98, s * 1.24, -.6, .9, .36, .39, STEEL)
        plate(f"{name}_Stab_{s:+d}", [(s * .12, -5.6, 2.12), (s * 1.25, -5.75, 2.14), (s * 1.25, -6.15, 2.14), (s * .12, -6.25, 2.12)], .06, body)
    make_soft_box(f"{name}_Cowl", (0, -.75, 2.78), (1.25, 2.6, .52), shade(body, .85), round=.4); make_cyl(f"{name}_Exhaust", (0, -2.15, 2.72), .16, .5, STEEL, axis="Y", segments=12)
    make_taper_cyl(f"{name}_Mast", (0, .1, 3.16), .22, .10, .52, STEEL, segments=12); make_cyl(f"{name}_Hub", (0, .1, 3.44), .26, .16, STEEL, segments=12)
    for i in range(4):                                       # the long blades drooping
        a = .5 + i * math.pi / 2; c, d = math.cos(a), math.sin(a); L = 5.35; rr = []
        for f in (.04, .3, .6, 1.0): r = L * f; z = 3.46 + .02 - .52 * f * f; w = .16; rr.append([(c * r - d * w, .1 + d * r + c * w, z), (c * r + d * w, .1 + d * r - c * w, z), (c * r + d * w, .1 + d * r - c * w, z + .045), (c * r - d * w, .1 + d * r + c * w, z + .045)])
        loft(f"{name}_Rotor_{i}", rr, BLACK)
    pts = [(0.0, -7.55 + math.cos(t) * .62, 2.16 + math.sin(t) * .62) for t in [math.tau * k / 20 for k in range(20)]]; loft(f"{name}_FanRing", [[(-.16, y, z), (.16, y, z), (.16, -7.55 + (y + 7.55) * .8, 2.16 + (z - 2.16) * .8), (-.16, -7.55 + (y + 7.55) * .8, 2.16 + (z - 2.16) * .8)] for x, y, z in pts], body, closed=True)
    make_cyl(f"{name}_FanHub", (0, -7.55, 2.16), .12, .26, STEEL, axis="X", segments=10)
    for i in range(8): a = i * math.tau / 8; rod(f"{name}_FanBlade_{i}", (0, -7.55, 2.16), (0, -7.55 + math.cos(a) * .52, 2.16 + math.sin(a) * .52), .03, STEEL, 5)
    plate(f"{name}_Fin", [(0, -7.75, 2.70), (0, -7.15, 2.72), (0, -7.75, 3.55), (0, -8.15, 3.55)], .12, body)


# ── cars and streets ───────────────────────────────────────────────

def car(name, x, y, z=0.0, yaw=0.0, col=(0.30, 0.33, 0.38, 1), old=False, burnt=False, L=4.6, lamps=True):
    """a sedan, nose to local +y. old=True: about 1940, tall and round, separate wings; burnt: a shell with no glass or tyres"""
    def go():
        glass = (0.06, 0.06, 0.06, 1) if burnt else GLASS_DK; s = L / 4.6
        if old:
            loft(f"{name}_Body", [ring_y(yy * s, hw, a, b, 16, power=pw) for yy, hw, a, b, pw in ((2.18, .20, .55, 1.02, 2), (2.05, .42, .45, 1.14, 2.6), (1.2, .55, .42, 1.18, 3), (.75, .74, .38, 1.16, 3), (-1.2, .82, .38, 1.14, 3), (-1.9, .72, .42, 1.06, 2.6), (-2.25, .46, .50, .86, 2))], col)
            loft(f"{name}_Cab", [ring_y(yy * s, hw, a, b, 16, power=3) for yy, hw, a, b in ((.80, .62, 1.0, 1.12), (.45, .66, 1.0, 1.58), (0, .69, 1.0, 1.68), (-.9, .67, 1.0, 1.66), (-1.45, .58, 1.0, 1.42), (-1.95, .42, .95, 1.06))], col)
            for k in (-1, 1):
                for yy, r in ((1.38, .46), (-1.38, .46)): loft(f"{name}_Wing_{k:+d}{yy:+.1f}", [ring_y((yy + q) * s, w, a, b, 12, x=k * .72, power=2.6) for q, w, a, b in ((.62, .06, .45, .60), (.45, .19, .42, .84), (.05, .22, .50, .98), (-.40, .20, .45, .86), (-.72, .07, .38, .52))], shade(col, .92))
                bx(f"{name}_Board_{k:+d}", k * .74, k * .93, -.75 * s, .72 * s, .34, .40, shade(col, .6)); ball(f"{name}_Lamp_{k:+d}", k * .60, 2.02 * s, .84, .115, (.86, .84, .74, 1))
                for q, (a, b) in enumerate(((-.78, -.10), (.0, .50))): bx(f"{name}_SideGlass_{k:+d}{q}", k * .665, k * .705, a * s, b * s, 1.14, 1.48, glass)
            plate(f"{name}_Screen", [(-.54, .76 * s, 1.16), (.54, .76 * s, 1.16), (.48, .53 * s, 1.50), (-.48, .53 * s, 1.50)], .04, glass); plate(f"{name}_RearGlass", [(-.34, -1.62 * s, 1.34), (.34, -1.62 * s, 1.34), (.30, -1.36 * s, 1.52), (-.30, -1.36 * s, 1.52)], .04, glass)
            for yy in (2.36, -2.36): make_tube(f"{name}_Bumper_{yy:+.1f}", [(-.82, (yy - .1 * (1 if yy > 0 else -1)) * s, .46), (0, yy * s, .46), (.82, (yy - .1 * (1 if yy > 0 else -1)) * s, .46)], .055, STEEL, segments=8); bx(f"{name}_BumperIron_{yy:+.1f}", -.35, .35, min(yy, yy * .86) * s, max(yy, yy * .86) * s, .42, .48, STEEL)
            bx(f"{name}_Grille", -.24, .24, 2.10 * s, 2.23 * s, .55, .98, STEEL); wr, wx, wys = .35, .74, (1.40, -1.40)
        else:
            prof = [(-2.25, .42), (2.18, .40), (2.28, .58), (2.16, .80), (1.10, .94), (.42, 1.36), (.05, 1.44), (-.95, 1.42), (-1.62, 1.06), (-2.18, 1.00), (-2.30, .70)]
            loft(f"{name}_Body", [[(k * w, yy * s, zz if zz < 1.0 else 1.0 + (zz - 1.0) * h) for yy, zz in prof] for k, w, h in ((-1, .88, 0), (-1, .84, .15), (-1, .66, 1.0), (1, .66, 1.0), (1, .84, .15), (1, .88, 0))], col)
            for k in (-1, 1):
                for q, (a, b) in enumerate(((-.92, -.28), (-.20, .38))): plate(f"{name}_SideGlass_{k:+d}{q}", [(k * .845, a * s, 1.03), (k * .845, b * s, 1.03), (k * .705, (b - .20 * q) * s, 1.36), (k * .705, a * s, 1.36)], .03, glass)
                bx(f"{name}_Head_{k:+d}", k * .52, k * .82, 2.12 * s, 2.27 * s, .60, .74, (.92, .90, .80, 1) if lamps else BLACK); bx(f"{name}_Tail_{k:+d}", k * .54, k * .84, -2.30 * s, -2.20 * s, .74, .88, (.62, .10, .08, 1))
            plate(f"{name}_Screen", [(-.74, .98 * s, 1.00), (.74, .98 * s, 1.00), (.60, .50 * s, 1.34), (-.60, .50 * s, 1.34)], .03, glass); plate(f"{name}_RearGlass", [(-.66, -1.58 * s, 1.12), (.66, -1.58 * s, 1.12), (.56, -1.10 * s, 1.38), (-.56, -1.10 * s, 1.38)], .03, glass); wr, wx, wys = .32, .80, (1.38, -1.36)
        for k in (-1, 1):
            for yy in wys: wheel(f"{name}_Tyre_{k:+d}{yy:+.1f}", k * wx, yy * s, wr * (.8 if burnt else 1), wr * (.72 if burnt else 1), .20, RUST if burnt else STEEL)
    placed(go, (x, y, z), yaw)


def street_lamp(name, x, y, z=0.0, h=8.5, arm=2.0, yaw=0.0, col=(0.36, 0.37, 0.36, 1)):
    """a tall highway lamp: a tapered pole and an arm along local +x"""
    c, s = math.cos(yaw), math.sin(yaw); make_taper_cyl(f"{name}_Pole", (x, y, z + h / 2), .10, .055, h, col, segments=10); make_cyl(f"{name}_Base", (x, y, z + .12), .18, .24, shade(col, .8), segments=10)
    make_tube(f"{name}_Arm", [(x, y, z + h - .05), (x + c * arm * .5, y + s * arm * .5, z + h + .35), (x + c * arm, y + s * arm, z + h + .42)], .045, col, segments=8); make_rot_box(f"{name}_Head", (x + c * (arm + .25), y + s * (arm + .25), z + h + .40), (.62, .26, .14), col, yaw=yaw); make_rot_box(f"{name}_Lens", (x + c * (arm + .28), y + s * (arm + .28), z + h + .315), (.44, .20, .05), (1.0, .86, .52, 1), yaw=yaw)


def post_lamp(name, x, y, z=0.0, h=3.9, col=(0.10, 0.12, 0.11, 1)):
    """an old iron lamp post with a glazed lantern"""
    make_lathe(f"{name}_Post", (x, y, z), [(0, 0), (.20, 0), (.20, .12), (.13, .22), (.13, .55), (.075, .70), (.055, h - .95), (.09, h - .88), (.05, h - .80), (.05, h - .66), (0, h - .66)], col, segments=12)
    make_lathe(f"{name}_Lantern", (x, y, z + h - .68), [(0, 0), (.10, 0), (.19, .42), (0, .42)], (1.0, .88, .58, 1), segments=6); make_lathe(f"{name}_Cap", (x, y, z + h - .26), [(0, 0), (.25, 0), (.10, .17), (.04, .22), (.03, .32), (0, .34)], col, segments=6)
    for i in range(6): a = i * math.tau / 6; rod(f"{name}_Bar_{i}", (x + math.cos(a) * .10, y + math.sin(a) * .10, z + h - .68), (x + math.cos(a) * .20, y + math.sin(a) * .20, z + h - .25), .012, col, 5)


def pole_line(name, pts, h=8.5, arm=2.2, col=(0.32, 0.24, 0.18, 1), wires=3, sag=.5, yaw=None):
    """wooden power poles along points (x, y, z) with their cross arms and wires"""
    tops = []
    for i, (x, y, z) in enumerate(pts):
        q = pts[min(i + 1, len(pts) - 1)]; p = pts[max(i - 1, 0)]; a = math.atan2(q[1] - p[1], q[0] - p[0]) + math.pi / 2 if yaw is None else yaw
        make_taper_cyl(f"{name}_Pole_{i}", (x, y, z + h / 2 - .2), .15, .10, h + .4, col, segments=8); make_rot_box(f"{name}_Arm_{i}", (x, y, z + h - .55), (arm, .10, .12), col, yaw=a); us = [arm * (k / (wires - 1) - .5) * .92 for k in range(wires)] if wires > 1 else [0]
        for k, u in enumerate(us): make_cyl(f"{name}_Pin_{i}_{k}", (x + math.cos(a) * u, y + math.sin(a) * u, z + h - .42), .035, .16, (.60, .64, .62, 1), segments=6)
        tops.append([(x + math.cos(a) * u, y + math.sin(a) * u, z + h - .34) for u in us])
    for i, (a, b) in enumerate(zip(tops, tops[1:])):
        for k in range(len(a)): make_tube(f"{name}_Wire_Stock_{i}_{k}", catenary(a[k], b[k], sag), .018, BLACK, segments=4)


def palm(name, x, y, z=0.0, h=9.0, seed=0, col=(0.26, 0.36, 0.20, 1), bark=(0.40, 0.33, 0.26, 1)):
    rnd = random.Random(seed + 3); lean = rnd.uniform(-.04, .04) * h; top = (x + lean, y + lean * .5, z + h); make_tube(f"{name}_Trunk", [(x, y, z - .2), (x + lean * .3, y, z + h * .5), top], .14 + .008 * h, bark, segments=8); ball(f"{name}_Heart", *top, .32, shade(bark, .8), squash=1.2)
    make_taper_cyl(f"{name}_Skirt", (top[0], top[1], top[2] - .55), .22, .42, 1.0, shade(bark, 1.1), segments=9)
    for i in range(15):
        a = i * 2.399 + rnd.uniform(-.1, .1); e = (.9, .35, -.25)[i % 3]; L = 1.9 + .3 * rnd.random(); c, s = math.cos(a), math.sin(a); rr = []
        for f, w in ((.05, .06), (.35, .26), (.7, .22), (1.0, .03)):
            r = L * f; zz = top[2] + r * e * .8 - .75 * f * f * L * .5; X, Y = top[0] + c * r, top[1] + s * r; rr.append([(X - s * w, Y + c * w, zz - .05), (X, Y, zz + .035), (X + s * w, Y - c * w, zz - .05), (X, Y, zz - .02)])
        loft(f"{name}_Frond_{i}", rr, shade(col, rnd.uniform(.85, 1.15)))


def fir(name, x, y, z=0.0, h=10.0, r=2.2, col=(0.17, 0.26, 0.19, 1), bark=(0.28, 0.21, 0.16, 1), seed=0):
    """a dark coast conifer: ragged cones, one inside the next"""
    rnd = random.Random(seed + 17); make_taper_cyl(f"{name}_Trunk", (x, y, z + h * .24), .05 + .022 * h, .05, h * .5 + .3, bark, segments=7); n = 6
    for i in range(n):
        f = i / n; q = r * (1 - f) ** .9 + .18; z0 = z + h * (.14 + .78 * f); hh = h * .27 * (1.1 - .4 * f); m = 9; j = [rnd.uniform(.78, 1.18) for _ in range(m)]; dx, dy = rnd.uniform(-.05, .05) * r, rnd.uniform(-.05, .05) * r
        base = [(x + dx + math.cos(math.tau * k / m) * q * j[k], y + dy + math.sin(math.tau * k / m) * q * j[k], z0 - .10 * q * j[k]) for k in range(m)]; tip = [(x + dx * .3 + math.cos(math.tau * k / m) * q * .06, y + dy * .3 + math.sin(math.tau * k / m) * q * .06, z0 + hh) for k in range(m)]
        loft(f"{name}_Tier_{i}", [base, tip], shade(col, rnd.uniform(.86, 1.14)))


def rubble(name, x, y, r, h, cols, z=0.0, n=30, seed=0, size=.45):
    """a heap of broken masonry"""
    rnd = random.Random(seed + 5); make_blob(f"{name}_Core", (x, y, z - .1), r * .82, cols[0], noise=.2, seed=seed, rings=6, segments=12, squash=h / r)
    for i in range(n):
        a = i * 2.399; q = r * math.sqrt((i + .4) / n); zz = z + h * max(0.0, 1 - (q / r) ** 1.6) * .92; s = size * rnd.uniform(.5, 1.5); make_rot_box(f"{name}_Stock_{i}", (x + math.cos(a) * q, y + math.sin(a) * q, zz + s * .08), (s, s * rnd.uniform(.5, .9), s * rnd.uniform(.25, .6)), shade(cols[i % len(cols)], rnd.uniform(.8, 1.15)), yaw=rnd.uniform(0, 3), pitch=rnd.uniform(-.5, .5), roll=rnd.uniform(-.5, .5))


def fence_wire(name, pts, z=None, h=1.25, strands=4, col=(0.36, 0.27, 0.20, 1), r=.07, square=False, wire=.012):
    """posts at (x, y, z) with strands of wire between them"""
    for i, (x, y, zz) in enumerate(pts):
        if square: bx(f"{name}_Post_{i}", x - r, x + r, y - r, y + r, zz - .2, zz + h + .10, shade(col, .9 + .05 * (i % 4)))
        else: make_taper_cyl(f"{name}_Post_{i}", (x, y, zz + h / 2), r, r * .85, h + .3, shade(col, .9 + .05 * (i % 4)), segments=8)
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        for k in range(strands): q = h * (.22 + .72 * k / max(1, strands - 1)); make_tube(f"{name}_Wire_Stock_{i}_{k}", catenary((a[0], a[1], a[2] + q), (b[0], b[1], b[2] + q), .03, 4), wire, (.36, .34, .33, 1), segments=4)


def chain_link(name, a, b, h=1.9, z=0.0, step=2.6, col=(0.56, 0.58, 0.60, 1), mesh=.30):
    """a chain-link fence: pipes and a coarse net of wire thick enough to be seen"""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); P = lambda t, zz: (a[0] + u[0] * t, a[1] + u[1] * t, z + zz); n = max(1, round(L / step))
    for i in range(n + 1): rod(f"{name}_Post_{i}", P(L * i / n, -.1), P(L * i / n, h + .05), .03, col, 8)
    for zz in (.08, h): rod(f"{name}_Rail_{zz:.1f}", P(0, zz), P(L, zz), .022, col, 6)
    k = -h
    while k < L:
        for q, (t0, z0, t1, z1) in enumerate(((k, .08, k + h, h), (k, h, k + h, .08))):
            lo, hi = max(0.0, t0), min(L, t1)
            if hi - lo > .1: f = lambda t: z0 + (z1 - z0) * (t - t0) / (t1 - t0); make_tube(f"{name}_Net_Stock_{k:.1f}_{q}", [P(lo, f(lo)), P(hi, f(hi))], .007, col, segments=4)
        k += mesh


def pumpjack(name, x, y, z=0.0, yaw=0.0, s=1.0, nod=.22, col=RUST):
    """an oil well's beam pump, head to local +y over the well; about 7 m tall at s=1"""
    dk, base = shade(col, .7), (.46, .43, .39, 1)
    def go():
        bx(f"{name}_Pad", -1.5, 1.5, -5.2, 2.6, -.15, .22, base)
        for k in (-1, 1): beam(f"{name}_Skid_{k:+d}", (k * .8, -5.0, .36), (k * .8, 2.3, .36), .22, .28, dk)
        top = (0, 0, 5.2)
        for i, (a, b) in enumerate(((-1.15, -1.25), (1.15, -1.25), (-1.0, 1.35), (1.0, 1.35))): beam(f"{name}_Samson_{i}", (a, b, .45), (a * .14, b * .14, 5.1), .22, .20, col)
        for i, f in enumerate((.25, .5, .75)):
            q = 1 - f * .86; zz = .45 + 4.65 * f
            for k in (-1, 1): rod(f"{name}_Brace_{i}{k:+d}", (k * 1.1 * q, -1.25 * q, zz), (k * 1.02 * q, 1.35 * q, zz), .05, dk)
            for v in (-1.25, 1.35): rod(f"{name}_BraceX_{i}{v:+.1f}", (-1.08 * q, v * q, zz), (1.08 * q, v * q, zz), .05, dk)
        c, d = math.cos(nod), math.sin(nod); B = lambda v, w: (v * c - w * d, 5.35 + v * d + w * c)          # the walking beam, nodding
        a, b = B(-3.3, 0), B(3.0, 0); beam(f"{name}_Beam", (0, *a), (0, *b), .30, .52, col); make_cyl(f"{name}_Bearing", (0, 0, 5.18), .20, .9, dk, axis="X", segments=12)
        head = [B(2.75, .35), B(3.05, 1.25), B(3.55, .95), B(3.80, .1), B(3.62, -.85), B(3.15, -1.55), B(2.95, -1.2), B(2.75, -.35)]; make_prism(f"{name}_Head", (0, 0, 0), head, .42, col, axis="X")
        hx, hz = B(3.76, -.25)
        for k in (-1, 1): rod(f"{name}_Bridle_{k:+d}", (k * .13, hx + .02, hz), (k * .13, hx + .02, 2.05), .028, STEEL)
        bx(f"{name}_Bar", -.2, .2, hx - .08, hx + .12, 1.92, 2.06, STEEL); rod(f"{name}_Rod", (0, hx + .02, 2.0), (0, hx + .02, .9), .03, STEEL)
        make_cyl(f"{name}_Head_Well", (0, hx + .02, .52), .20, 1.0, dk, segments=12); make_cyl(f"{name}_Head_Flange", (0, hx + .02, .72), .30, .10, dk, segments=12); rod(f"{name}_Flow", (0, hx, .60), (1.9, hx, .60), .07, dk, 8)
        e = B(-3.15, -.1); cr = (-3.35, 1.95)
        for k in (-1, 1):
            rod(f"{name}_Pitman_{k:+d}", (k * .62, e[0], e[1]), (k * .72, cr[0] - .75, cr[1] + .55), .06, STEEL)
            make_prism(f"{name}_Counter_{k:+d}", (k * .72, 0, 0), [(cr[0] + .25, cr[1] - .30), (cr[0] + 1.15, cr[1] - .85), (cr[0] + 1.35, cr[1] - .05), (cr[0] + .35, cr[1] + .35), (cr[0] - .9, cr[1] + .75), (cr[0] - 1.0, cr[1] + .35)], .22, dk, axis="X")
        rod(f"{name}_Equaliser", (-.7, *e), (.7, *e), .08, dk, 8); bx(f"{name}_Gearbox", -.5, .5, -4.05, -2.75, .5, 2.35, col); bx(f"{name}_Motor", -.45, .45, -5.0, -4.3, .5, 1.25, dk); make_cyl(f"{name}_Sheave", (.62, -4.3, 1.5), .55, .12, dk, axis="X", segments=16)
        for i in range(12): rod(f"{name}_Rung_{i}", (-.22, 1.42 * (1 - (.6 + .36 * i) / 5.4), .6 + .36 * i), (.22, 1.42 * (1 - (.6 + .36 * i) / 5.4), .6 + .36 * i), .02, STEEL, 5)
        for k in (-1, 1): rod(f"{name}_Stile_{k:+d}", (k * .23, 1.30, .45), (k * .23, .22, 4.8), .025, STEEL, 5)
    placed(go, (x, y, z), yaw, s=s)


def rolling_stair(name, h, w=1.3, col=(0.74, 0.56, 0.18, 1)):
    """an airport stair on wheels, climbing to local +y; the top platform is h high and ends at y 0"""
    n = max(4, int(h / .24)); run = n * .27; bot = -1.5 - run
    for i in range(n): zz = h * (i + 1) / (n + 1); bx(f"{name}_Tread_{i}", -w / 2, w / 2, bot + i * .27, bot + i * .27 + .30, zz - .05, zz, STEEL)
    bx(f"{name}_Platform", -w / 2, w / 2, -1.55, 0.0, h - .10, h, STEEL)
    for k in (-1, 1):
        x = k * w / 2; beam(f"{name}_String_{k:+d}", (x, bot, .15), (x, -1.5, h - .05), .07, .24, col); beam(f"{name}_Rail_{k:+d}", (x, bot + .1, 1.1), (x, -1.5, h + 1.0), .05, .05, col); rod(f"{name}_RailTop_{k:+d}", (x, -1.5, h + 1.0), (x, 0, h + 1.0), .025, col)
        for i in range(0, n + 1, 3): yy = bot + i * .27; zz = h * i / (n + 1); rod(f"{name}_Baluster_{k:+d}{i}", (x, yy, zz + .1), (x, yy, zz + 1.05), .02, col)
        rod(f"{name}_PostTop_{k:+d}", (x, 0 - .03, h - .05), (x, -.03, h + 1.0), .025, col); rod(f"{name}_Leg_{k:+d}", (x, -.12, .3), (x, -.12, h - .05), .045, col); rod(f"{name}_LegB_{k:+d}", (x, -1.45, .3), (x, -1.45, h - .05), .045, col); beam(f"{name}_Cross_{k:+d}", (x, -.12, .5), (x, -1.45 - run * .55, h * .5), .05, .05, col); beam(f"{name}_Chassis_{k:+d}", (x, 0, .32), (x, bot, .32), .08, .12, col)
        for yy in (-.4, bot + .5): wheel(f"{name}_Wheel_{k:+d}{yy:.1f}", x + k * .06, yy, .20, .20, .10)
    for yy in (-.12, -1.45): rod(f"{name}_CrossX_{yy:.1f}", (-w / 2, yy, h * .5), (w / 2, yy, h * .5), .035, col)


def boards(name, side, at, u0, u1, z0, z1, col, step=.20, holes=(), t=.018):
    """lapped boards on the OUTSIDE or inside face of a wall, cut round holes (along, z0, z1, width)"""
    from .stage_kit import flat
    z = z0; k = 0
    while z < z1 - .02:
        cuts = sorted((c - w / 2 - .06, c + w / 2 + .06) for c, a, b, w in holes if a - .06 < z + step * .7 and b + .06 > z + step * .3); u = u0; j = 0
        for a, b in cuts + [(u1, u1)]:
            if a - u > .05: flat(f"{name}_Stock_{k}_{j}", side, at, u, a, 0.0, t if k % 2 else t * 1.5, z + .012, min(z + step, z1), shade(col, 1.0 if k % 2 else .955), chamfer=0.0); j += 1
            u = max(u, b)
        z += step; k += 1


# ── many small things as one mesh ──────────────────────────────────

class Batch:
    """hundreds of boxes, roofs and bushes in one mesh, each with its own colour: b = Batch("Books"); b.box(…); b.done()"""
    def __init__(self, name): self.name, self.v, self.f, self.c = name, [], [], []

    def _put(self, pts, faces, at, yaw, col, pitch=0.0, roll=0.0):
        n = len(self.v); cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
        for x, y, z in pts: x, z = x * cr + z * sr, -x * sr + z * cr; y, z = y * cp - z * sp, y * sp + z * cp; self.v.append((at[0] + x * cy - y * sy, at[1] + x * sy + y * cy, at[2] + z))
        self.f += [[n + i for i in q] for q in faces]; self.c += [col] * len(faces)

    def box(self, x, y, z, w, d, h, col, yaw=0.0, pitch=0.0, roll=0.0):
        """standing on z, centred on x, y"""
        a, b = w / 2.0, d / 2.0; self._put([(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, -b, h), (a, -b, h), (a, b, h), (-a, b, h)], [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], (x, y, z), yaw, col, pitch, roll)

    def roof(self, x, y, z, w, d, h, col, yaw=0.0):
        """a gable roof, its ridge along local x"""
        a, b = w / 2.0, d / 2.0; self._put([(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, 0, h), (a, 0, h)], [[3, 2, 1, 0], [0, 1, 5, 4], [2, 3, 4, 5], [1, 2, 5], [3, 0, 4]], (x, y, z), yaw, col)

    def cone(self, x, y, z, r, h, col, n=6, r1=0.0, yaw=0.0):
        p = [(math.cos(math.tau * k / n) * r, math.sin(math.tau * k / n) * r, 0) for k in range(n)]
        if r1: self._put(p + [(math.cos(math.tau * k / n) * r1, math.sin(math.tau * k / n) * r1, h) for k in range(n)], [list(range(n))[::-1], list(range(n, 2 * n))] + [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)], (x, y, z), yaw, col)
        else: self._put(p + [(0, 0, h)], [list(range(n))[::-1]] + [[k, (k + 1) % n, n] for k in range(n)], (x, y, z), yaw, col)

    def bush(self, x, y, z, r, h, col, n=7, yaw=0.0):
        rows = ((.0, .55), (.30, 1.0), (.72, .80), (1.0, .18)); pts = [(math.cos(math.tau * k / n) * r * q, math.sin(math.tau * k / n) * r * q, h * f) for f, q in rows for k in range(n)]
        self._put(pts, [list(range(n))[::-1], [3 * n + k for k in range(n)]] + [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for j in range(3) for k in range(n)], (x, y, z), yaw, col)

    def hexa(self, a, b, col):
        """a solid between two faces of the same number of corners: a plank between its outer and inner skin"""
        n = len(a); self._put(list(a) + list(b), [list(range(n))[::-1], list(range(n, 2 * n))] + [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)], (0, 0, 0), 0.0, col)

    def done(self):
        if not self.v: return None
        o = _finalize_mesh(self.name, self.v, self.f, (.5, .5, .5, 1))
        if o is None: return None
        layer = o.data.color_attributes.get("Col")
        for p, c in zip(o.data.polygons, self.c):
            for li in p.loop_indices: layer.data[li].color = c
        return o


def sheet(name, rows, colour, flip=False):
    """a bent surface through rows of points, seen from one side; colour(x, y, z, i, j) gives each face its paint"""
    m = len(rows[0]); verts = [p for r in rows for p in r]; faces, ij = [], []
    for i in range(len(rows) - 1):
        for j in range(m - 1): q = [i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j]; faces.append(q[::-1] if flip else q); ij.append((i, j))
    o = _finalize_mesh(name, verts, faces, (.5, .5, .5, 1))
    if o is None: return None
    layer = o.data.color_attributes.get("Col")
    for p, (i, j) in zip(o.data.polygons, ij):
        k = colour(p.center.x, p.center.y, p.center.z, i, j)
        for li in p.loop_indices: layer.data[li].color = k
    return o
