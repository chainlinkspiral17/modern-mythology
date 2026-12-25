"""Graciela's Bedroom — vol6 — Graciela Ramos (Diego's grandmother, 71,
892 Ashberry Drive, Harmony Creek Estates). A devout Latina abuela's
room: survived four hurricanes and two husbands. NOTHING like Diego's
spare room down the hall (2026-10-09: it was a soccer shrine; the prose has
only the photo, the periodic table and the calendar) — warm peach walls, dark
traditional wood, and a home altar (retablo) that is the hero of the
room: crucifix, a framed Virgen de Guadalupe, saint statuettes, and
votive candles (veladoras) whose glow is the room's motivated light
(canon: ch0 prelude has her "on the edge of her bed in the dark,
holding a rosary she is not praying with" — so the altar candles are
the one warm thing in a dark room).

Re-arranged vs every other bedroom so it never reads as a reskin: the
BED sits headboard-against-the-NORTH wall (teen rooms put beds on a
side wall); the altar owns the EAST wall; a lace-curtained window +
photo dresser on the WEST wall; an upholstered rocker with a crocheted
afghan in the SW corner. Vertex colors carry albedo; graciela_bedroom.
tscn does the warm-dim candlelit lighting.

DRAFT 3 (2026-12-24, Andy: "the vol 6 prologue locales are going to need a
deeper build. they break too easily"): the same plan, every piece a thing
with parts. The bed is carved (turned posts, a shell in its crest), its woven
blanket real cloth pressed down where she sits at the edge that faces the
altar (_props/deep_ramos_cloth.py), a quilt folded over its foot; the rosary
beads, cord, medal and crucifix; the altar a chest under an embroidered cloth
that hangs in folds, the Virgin of Guadalupe a carved frame and a relief of
the figure in her light, two saints, a crucifix, candles in tall glasses,
flowers, her dead in small frames, last Palm Sunday's palm; the rocking chair
a rocking chair, the crocheted afghan over its back; the dresser of
photographs under the lace curtain; a wardrobe of dresses, slippers by the
bed, a sewing basket on the cedar chest.
  · The text: "sitting on the edge of her bed in the dark, holding a rosary
    she is not praying with"; "She heard him leave. She heard the truck
    start." (ch 0) · "his grandmother, two doors away" · "the sound his
    grandmother would hear from her window" (ch 9) · "The rosary is on her
    nightstand" (ch 23, night, in her bed). Upstairs, like his (ch 10): the
    window looks DOWN on the side drive where the truck stood; it is empty.
  · The doorway was a 2 m hole onto nothing: a door now, a hand's breadth
    open on the upstairs hall (_props/deep_ramos.make_upper_hall, the same
    hall that stands behind Diego's door).
  · "In the dark": the candles are the room's only light (the .tscn's
    Altar_Candle_Practical); the bedside lamp is off in the text's hour, its
    practical is not (a light node: draft 4's, with a view for it).
Pictures the game lays (tools/meshy_roster.json: the Guadalupe, the Sacred
Heart, the altar photo, photos 1 and 2) keep their places; the relief of each
lies just behind them.
Draft 4 targets: the prologue's own hour in the .tscn (dark, one candle); her
figure on the bed's edge checked against the blanket's hollow; Deck framing.

Coordinate frame: Blender Z-up. Interior y 0 (south door wall) → +Y
(north), walls at x = ±ROOM_W/2, ceiling at CEIL. glTF remaps to Godot
(x, z, -y).
"""
import math
import os, sys
_BT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
if _BT not in sys.path: sys.path.insert(0, _BT)
from _props.geometry import clear_scene, make_box, export_glb
from _props.structure import make_floor, make_wall_with_openings
from _props.detail import make_light_switch, make_wall_outlet
from _props.objects import make_desk_phone
from _props import deep_in as K
from _props import deep_ramos as R

ROOM_W = 4.0      # x ∈ [-2, 2]
ROOM_D = 4.5      # y ∈ [0, 4.5]  (door/S wall at y=0)
CEIL = 2.6
XW, XE, YS, YN = -ROOM_W / 2.0 + 0.10, ROOM_W / 2.0 - 0.10, 0.10, ROOM_D - 0.10
DOOR = (0.0, 1.04, 0.86, 2.08)
WIN = (3.3, 1.55, 1.10, 1.10)     # in the W wall: its middle along y, its height, w, h
GROUND = -3.0                     # upstairs

# ── Palette — warm, traditional, lived-in ──
COL_WALL = (0.80, 0.66, 0.54, 1.0)      # warm peach
COL_BASE = (0.40, 0.28, 0.20, 1.0)
COL_FLOOR = (0.44, 0.30, 0.19, 1.0)     # dark wood
COL_SEAM = (0.28, 0.18, 0.11, 1.0)
COL_WOOD = (0.34, 0.21, 0.14, 1.0)      # dark traditional furniture
COL_WOOD_LT = (0.46, 0.30, 0.20, 1.0)
COL_SPREAD = (0.64, 0.38, 0.44, 1.0)
COL_LINEN = (0.90, 0.86, 0.78, 1.0)
COL_LACE = (0.92, 0.89, 0.82, 1.0)      # doilies / lace
COL_BRASS = (0.72, 0.54, 0.24, 1.0)
COL_ROSARY = (0.55, 0.18, 0.22, 1.0)


def _part(name, make):
    S = K.Solid(); make(S); return S.emit(name)


def build_shell():
    make_floor("Floor", (0.0, ROOM_D / 2.0, 0.0), size_x=ROOM_W + 0.4,
               size_y=ROOM_D + 0.4, palette={"vinyl": COL_FLOOR, "seam": COL_SEAM}, style="plank")
    # painted boards on every wall, square tiles overhead: the same upstairs as Diego's room (build_diego_bedroom.build_shell)
    back = {"wall": (0.50, 0.40, 0.32, 1.0)}
    for nm, anchor, ln, ax, op in (("Wall_W", (-ROOM_W / 2.0 - 0.01, ROOM_D / 2.0, 0), ROOM_D + 0.4, 'Y', [WIN]), ("Wall_E", (ROOM_W / 2.0 + 0.01, ROOM_D / 2.0, 0), ROOM_D + 0.4, 'Y', []),
                                   ("Wall_N", (0.0, ROOM_D + 0.01, 0), ROOM_W + 0.4, 'X', []), ("Wall_S", (0.0, -0.01, 0), ROOM_W + 0.4, 'X', [DOOR])):
        make_wall_with_openings(nm, anchor, length=ln, height=CEIL, axis=ax, palette=back, baseboard_face_sign=0, openings=op, thickness=0.18)
    R.make_boards("Wall_W_Painted", 'Y', XW, +1, YS, YN, 0.0, CEIL, openings=[WIN], col=COL_WALL, seed=11); R.make_boards("Wall_E_Painted", 'Y', XE, -1, YS, YN, 0.0, CEIL, col=COL_WALL, seed=12)
    R.make_boards("Wall_N_Painted", 'X', YN, -1, XW, XE, 0.0, CEIL, col=COL_WALL, seed=13); R.make_boards("Wall_S_Painted", 'X', YS, +1, XW, XE, 0.0, CEIL, openings=[DOOR], col=COL_WALL, seed=14)
    R.make_tile_ceiling("Ceil_Tiles", XW - 0.02, XE + 0.02, YS - 0.02, YN + 0.02, CEIL, col=(0.90, 0.86, 0.78, 1.0), dark=(0.60, 0.54, 0.46, 1.0))
    dw = DOOR[2] / 2.0 + 0.09
    K.make_skirting("Skirting", [((XW, YS), (-dw, YS), '+Y'), ((dw, YS), (XE, YS), '+Y'), ((XE, YS), (XE, YN), '-X'), ((XE, YN), (XW, YN), '-Y'), ((XW, YN), (XW, YS), '+X')], h=0.135, t=0.020, col=COL_BASE)
    R.make_crown("Crown", [((XW, YS), (XE, YS), '+Y'), ((XE, YS), (XE, YN), '-X'), ((XE, YN), (XW, YN), '-Y'), ((XW, YN), (XW, YS), '+X')], CEIL, COL_WOOD)
    # her door, a hand's breadth open: she lies and listens for him
    K.make_real_door("Bedroom_Door", 0.0, 0.0, axis='X', hinge=-1, swing=+1, open_deg=24.0, w=DOOR[2], h=DOOR[3], col=(0.86, 0.80, 0.70, 1.0), trim=COL_BASE)
    make_light_switch("Switch_Entry", (0.68, 0.0), axis='X', face_sign=1, z=1.20, aged=True)
    make_wall_outlet("Outlet_W", (-ROOM_W / 2.0, 2.05), axis='Y', face_sign=1, aged=True)
    make_wall_outlet("Outlet_E", (ROOM_W / 2.0, 2.32), axis='Y', face_sign=-1, aged=True)
    def lamp(S):
        x, y = 0.0, 2.05
        S.lathe((x, y, CEIL), [(0.0, 0.0), (0.070, 0.0), (0.074, -0.012), (0.040, -0.030), (0.018, -0.045), (0.018, -0.120), (0.030, -0.130), (0.0, -0.132)], COL_BRASS, 14)
        for k in range(3):
            a = 2 * math.pi * k / 3 + 0.4; c, s = math.cos(a), math.sin(a)
            S.tube(R._smoothed([(x, y, CEIL - 0.115), (x + 0.09 * c, y + 0.09 * s, CEIL - 0.17), (x + 0.17 * c, y + 0.17 * s, CEIL - 0.13), (x + 0.19 * c, y + 0.19 * s, CEIL - 0.16)], 4), 0.0085, COL_BRASS, 7)
            S.lathe((x + 0.19 * c, y + 0.19 * s, CEIL - 0.30), [(0.072, 0.0), (0.078, 0.004), (0.062, 0.060), (0.034, 0.110), (0.022, 0.135), (0.020, 0.135), (0.030, 0.108), (0.056, 0.060), (0.068, 0.004)], (0.95, 0.90, 0.78, 1.0), 14, 'Z', True)
    _part("Ceiling_Lamp", lamp)
    K.make_smoke_detector("Smoke_Detector", 1.10, 0.85, CEIL); K.make_floor_register("Ceiling_Vent", -1.05, 1.15, along='X', w=0.36, d=0.20, z0=CEIL, wall='ceiling', col=(0.90, 0.86, 0.78, 1.0))


BED = (0.0, 3.30, 1.42, 2.02, 0.60)            # its middle, the mattress across x and along y, its top (deep_ramos_cloth.DBL_*)


def build_bed():
    """Double bed, headboard against the NORTH wall (the re-arrangement
    that separates her from the teen rooms): turned posts, a panelled head
    with a shell in its crest; two pillows, the woven blanket, the quilt
    folded over the foot; the crucifix and its palm on the wall above."""
    bx, by, bw, bl, top = BED
    K.make_real_bed("Bed", bx, by, '+Y', w=bw, d=bl, frame='panel', state='made', pillows=2, quilt='squares', wood=COL_WOOD, sheet_col=COL_LINEN, footboard=False, top=top, seed=6)
    import bpy
    for o in [o for o in bpy.data.objects if o.name.startswith("Bed_") and not any(k in o.name for k in ("Mattress", "Pillows")) and o.name != "Bed_Sheet"]: bpy.data.objects.remove(o, do_unlink=True)
    for o in bpy.data.objects:                                               # the pillows a hand's breadth up the head, over the turned-back blanket
        if o.name in ("Bed_Sheet", "Bed_Mattress"): o.data.transform(__import__("mathutils").Matrix.Translation((0, 0, -0.018)) @ __import__("mathutils").Matrix.Diagonal((0.972, 0.985, 1.0, 1.0)))
        if o.name in ("Bed_Sheet", "Bed_Mattress"):                          # under the blanket nothing may show through the hollow where she sits
            for v in o.data.vertices:
                if by - bl / 2 + 0.11 < v.co.y < by + 0.34:
                    v.co.x -= math.copysign(0.030, v.co.x - bx) * (abs(v.co.x - bx) > bw / 2 - 0.12)
                    if v.co.z > top - 0.13: v.co.z -= 0.075
        if o.name == "Bed_Pillows": o.data.transform(__import__("mathutils").Matrix.Translation((0, 0.015, 0.012)))
    hy = YN - 0.045; W = bw / 2 + 0.065
    def frame(S):
        w = COL_WOOD; lt = COL_WOOD_LT
        post = [(0.030, 0.0), (0.040, 0.03), (0.030, 0.08), (0.042, 0.12), (0.042, 0.40), (0.034, 0.43), (0.044, 0.47), (0.036, 0.52), (0.030, 0.70), (0.040, 0.92), (0.030, 1.10), (0.044, 1.14), (0.034, 1.18), (0.026, 1.22), (0.046, 1.27), (0.052, 1.32), (0.042, 1.37), (0.018, 1.40), (0.024, 1.43), (0.0, 1.455)]
        for sg in (-1, 1): S.lathe((bx + sg * W, hy, 0), post, w, 14, 'Z', True)
        S.box((bx, hy, 0.62), (2 * W - 0.05, 0.036, 0.72), w, 0.004); S.box((bx, hy - 0.020, 0.98), (2 * W - 0.06, 0.030, 0.050), lt, 0.006)
        for k in range(4):
            u = bx - 0.54 + 0.36 * k; S.prism([(-0.150, -0.150), (0.150, -0.150), (0.150, 0.090), (0.105, 0.135), (0.0, 0.155), (-0.105, 0.135), (-0.150, 0.090)], -0.036, -0.018, lt, 'Y', (u, hy, 0.79), 0.86); S.prism([(-0.110, -0.110), (0.110, -0.110), (0.110, 0.060), (0.070, 0.095), (0.0, 0.110), (-0.070, 0.095), (-0.110, 0.060)], -0.046, -0.036, w, 'Y', (u, hy, 0.79), 0.80)
        n = 24; crest = [(-W + 0.03, 0.96)] + [(-W + 0.03 + (2 * W - 0.06) * k / n, 1.06 + 0.24 * math.exp(-((k / n - 0.5) / 0.20) ** 2) + 0.045 * math.cos(6 * math.pi * k / n) * (1 - abs(2 * k / n - 1))) for k in range(n + 1)] + [(W - 0.03, 0.96)]
        S.prism([(a + bx, b) for a, b in crest], hy - 0.020, hy + 0.018, w, 'Y')
        S.tube([(a + bx, hy - 0.014, b + 0.004) for a, b in crest[1:-1]], 0.017, lt, 8)
        c = (bx, hy - 0.022, 1.110)                                          # the shell
        for k in range(9): a = math.pi * (k + 0.5) / 9; S.limb([(c[0] + 0.020 * math.cos(a), c[1], c[2] + 0.020 * math.sin(a)), (c[0] + 0.075 * math.cos(a), c[1] - 0.008, c[2] + 0.075 * math.sin(a)), (c[0] + 0.125 * math.cos(a), c[1] - 0.002, c[2] + 0.125 * math.sin(a))], [(0.004, 0.008), (0.013, 0.012), (0.019, 0.010)], lt, 8, (0, 1, 0))
        S.lathe((c[0], c[1] + 0.004, c[2] - 0.004), [(0.0, 0.0), (0.030, 0.0), (0.026, -0.016), (0.0, -0.022)], lt, 12, 'Y')
        for sg in (-1, 1):                                                    # scrolls either side of it
            pts = [(bx + sg * (0.17 + 0.030 * k - 0.0012 * k * k), hy - 0.024, 1.070 + 0.030 * math.sin(k * 0.7) - 0.004 * k) for k in range(13)]; S.limb(pts, [(0.013 - 0.0006 * k, 0.010) for k in range(13)], lt, 7, (0, 1, 0)); S.ring((bx + sg * 0.165, hy - 0.024, 1.085), 0.020, 0.008, lt, 12, 6, 'Y')
        fy = by - bl / 2 - 0.045
        for sg in (-1, 1): S.lathe((bx + sg * W, fy, 0), [(0.030, 0.0), (0.040, 0.03), (0.030, 0.08), (0.044, 0.12), (0.044, 0.36), (0.034, 0.385), (0.030, 0.40), (0.044, 0.425), (0.040, 0.455), (0.0, 0.475)], w, 14, 'Z', True); S.box((bx + sg * (W - 0.004), (hy + fy) / 2, 0.265), (0.032, hy - fy - 0.06, 0.170), w, 0.006); S.box((bx + sg * (W + 0.016), (hy + fy) / 2, 0.265), (0.012, hy - fy - 0.14, 0.085), lt, 0.004)
        S.box((bx, fy, 0.265), (2 * W - 0.06, 0.032, 0.170), w, 0.006); S.box((bx, fy - 0.018, 0.265), (2 * W - 0.20, 0.012, 0.085), lt, 0.004); S.box((bx, by, 0.330), (bw - 0.02, bl - 0.02, 0.030), K._tint(w, 0.7))
    _part("Bed_Frame_Carved", frame)
    # the woven blanket: bands across it, each a little proud of the next
    ribs = lambda i, j: 0.0034 * ((j // 2) % 3 == 0) + 0.0022 * ((j // 2) % 9 in (3, 4)) - 0.0012 * (i % 2)
    pal = ((0.64, 0.38, 0.44, 1.0), (0.88, 0.82, 0.70, 1.0), (0.34, 0.44, 0.50, 1.0), (0.78, 0.58, 0.32, 1.0), (0.50, 0.26, 0.32, 1.0))
    weave = lambda f, m: pal[(0, 0, 1, 0, 2, 2, 0, 1, 3, 1, 0, 4, 4, 0, 1, 0)[((f % 57) // 2) % 16]]
    _part("Bed_Blanket_Woven", lambda S: R.cloth(S, 'woven_blanket', 0.012, pal[0], (bx, by, 0.004), paint=weave, relief=(58, ribs)))
    def fold(S):                                                             # the sheet's edge turned back over the blanket at the pillows, its hem stitched
        n = 44; P = []
        for i in range(n + 1):
            s_ = -0.80 + 1.60 * i / n; a = abs(s_); e = bw / 2 - 0.030; r = 0.075
            if a < e: x, z = a, 0.0
            elif a < e + r * 1.45: t_ = (a - e) / r; x, z = e + r * math.sin(t_), -r * (1 - math.cos(t_))
            else: q = a - e - r * 1.45; x, z = e + r * math.sin(1.45) + 0.12 * q, -r * (1 - math.cos(1.45)) - q
            P.append([(bx + math.copysign(x + 0.016 * (a > e), s_), by + 0.38 + 0.026 * j + 0.010 * math.sin(4.3 * s_ + 0.7) * (1 - j / 9), top + 0.040 + z + 0.003 * math.sin(s_ * 31 + j)) for j in range(10)])
        S.sheet(P, 0.012, COL_LINEN)
        for j in (1, 2): S.tube([(p[j][0], p[j][1], p[j][2] + 0.0068) for p in P[4:-4]], 0.0030, K._tint(COL_LINEN, 0.86), 5)
    _part("Bed_Sheet_Turnback", fold)
    # the quilt, folded in three over the foot and hanging at both sides
    def quilt(S):
        n, m = 46, 12; sq = ((0.76, 0.44, 0.40, 1.0), (0.90, 0.84, 0.72, 1.0), (0.48, 0.56, 0.52, 1.0), (0.84, 0.68, 0.42, 1.0), (0.56, 0.44, 0.52, 1.0))
        def at(s, v, lift):                                                    # s: metres across from the middle; the band rides the blanket, bends at the edge
            e = bw / 2 - 0.030; a = abs(s); r = 0.075
            if a < e: x, z, nx, nz = a, 0.0, 0.0, 1.0
            elif a < e + r * 1.45: t = (a - e) / r; x, z, nx, nz = e + r * math.sin(t), -r * (1 - math.cos(t)), math.sin(t), math.cos(t)
            else: q = a - e - r * 1.45; x, z, nx, nz = e + r * math.sin(1.45) + 0.12 * q, -r * (1 - math.cos(1.45)) - q, 1.0, 0.12
            return (bx + math.copysign(x + nx * lift, s), by - bl / 2 + 0.07 + v + 0.018 * math.sin(3.1 * s) + (0.03 * s), top + 0.022 + z + nz * lift)
        L = bw / 2 + 0.30
        for k in range(3):
            v0, v1 = (0.0, 0.44) if k == 0 else (0.012, 0.445) if k == 1 else (0.004, 0.435); P = []
            for i in range(n + 1):
                s = -L + 2 * L * i / n + 0.012 * (k - 1); row = []
                for j in range(m + 1): v = v0 + (v1 - v0) * j / m; puff = 0.009 * (abs(math.sin(math.pi * s / 0.145)) * abs(math.sin(math.pi * v / 0.145))) ** 0.5 if k == 2 else 0.0; row.append(at(s, v, 0.010 + 0.017 * k + puff))
                P.append(row)
            S.sheet(P, 0.016, sq[1], under=K._tint(sq[1], 0.9), paint=(lambda i, j: sq[(int((-L + 2 * L * i / n) / 0.145 + 40) + 2 * int((0.44 * j / m) / 0.145)) % 5]) if k == 2 else None)
        for v in (0.002, 0.440): S.tube([at(-L + 2 * L * i / 40, v, 0.036) for i in range(41)], 0.021, (0.76, 0.44, 0.40, 1.0) if v > 0.1 else sq[1], 8)
    _part("Bed_Quilt_Folded", quilt)
    # the rosary on the blanket (ch 0: "sitting here now with the rosary"), and an older one over the bedpost
    P, _ = R.points('woven_blanket')
    def height(x, y):
        u, v = x - bx, y - by; near = sorted(((p[0] - u) ** 2 + (p[1] - v) ** 2, p[2]) for p in P if abs(p[0] - u) < 0.06 and abs(p[1] - v) < 0.06)[:4]
        return (sum(z / (d + 1e-6) for d, z in near) / sum(1 / (d + 1e-6) for d, z in near) if near else top) + 0.0120
    R.make_rosary("Rosary", bx - 0.05, by - 0.40, height, col=COL_ROSARY, metal=COL_BRASS, yaw=0.5)
    def drape(S):
        px, z = bx - W, 1.325; pts = [(px + 0.058 * math.cos(t), hy - 0.012 + 0.050 * math.sin(t), z - 0.045) for t in [-2.6 + 0.35 * k for k in range(16)]]
        down = R._smoothed([(px - 0.030, hy - 0.062, z - 0.050), (px - 0.036, hy - 0.066, 1.16), (px - 0.020, hy - 0.072, 1.02), (px + 0.004, hy - 0.076, 0.93)], 8); up = R._smoothed([(px + 0.034, hy - 0.060, z - 0.050), (px + 0.040, hy - 0.066, 1.16), (px + 0.026, hy - 0.072, 1.02), (px + 0.006, hy - 0.076, 0.93)], 8)
        for q in pts[1:-1] + down + up: S.lathe((q[0], q[1], q[2] - 0.0075), [(0, 0), (0.0055, 0.002), (0.0078, 0.0075), (0.0055, 0.013), (0, 0.015)], COL_WOOD_LT, 7)
        S.box((px + 0.005, hy - 0.078, 0.855), (0.011, 0.008, 0.090), COL_BRASS, 0.002); S.box((px + 0.005, hy - 0.078, 0.875), (0.052, 0.008, 0.011), COL_BRASS, 0.002)
    _part("Rosary_Drape", drape)
    # the crucifix over the headboard, last Palm Sunday's palm behind it
    def cross(S):
        R.crucifix(S, lambda p: (bx - p[0], YN - 0.012 - p[1], 1.66 + p[2]), 0.44, wood=COL_WOOD)
    _part("BedCrucifix", cross)
    def palm(S):
        for k, (a, l) in enumerate(((0.95, 0.50), (1.20, 0.58), (1.45, 0.62), (1.75, 0.60), (2.02, 0.52))):
            S.limb(R._smoothed([(bx, YN - 0.012, 1.72), (bx + 0.45 * l * math.cos(a), YN - 0.020 - 0.004 * k, 1.72 + 0.50 * l * math.sin(a)), (bx + 0.95 * l * math.cos(a) * 1.15, YN - 0.028 - 0.004 * k, 1.72 + 0.86 * l * math.sin(a)), (bx + 1.25 * l * math.cos(a) * 1.2, YN - 0.034, 1.72 + 0.90 * l * math.sin(a))], 4), [(0.014, 0.0030)] * 12 + [(0.005, 0.0024)], (0.80, 0.72, 0.46, 1.0), 6, (0, 1, 0))
    _part("BedCrucifix_Palm", palm)
    wall = lambda x, z: (lambda p: (x - p[0], YN - p[1], z + p[2]))
    R.frame_on(wall(-1.22, 1.62), "Wedding_Photo", 0.30, 0.40, 'couple', bar=0.046, deep=0.034, col=COL_WOOD, seed=2, fancy=True, mat=0.030)
    R.frame_on(wall(1.10, 1.70), "Wall_Photo_N1", 0.22, 0.28, 'man', bar=0.034, deep=0.026, col=COL_BRASS, seed=5, mat=0.020)
    R.frame_on(wall(-1.62, 1.30), "Wall_Photo_N2", 0.16, 0.21, 'child', bar=0.026, deep=0.022, col=COL_WOOD_LT, seed=8, mat=0.012); R.frame_on(wall(-1.62, 1.84), "Wall_Photo_N3", 0.20, 0.15, 'house', bar=0.026, deep=0.022, col=COL_WOOD, seed=9, mat=0.012)


def build_altar():
    """Home altar (retablo) on the EAST wall — the hero. A chest under an
    embroidered cloth, a standing crucifix, the framed Virgen de Guadalupe,
    two saints, a row of candles in tall glasses whose flames are the room's
    warm practical (the tscn Omni sits at Altar_Candles), flowers, a dish of
    holy water, her dead in small frames."""
    ax, ay, top = XE - 0.21, 1.45, 0.82
    K.make_real_dresser("Altar_Chest", XE, ay, '-X', w=0.90, d=0.40, h=top, cols=1, rows=3, col=COL_WOOD, pull='bail', pull_col=COL_BRASS, open_=None, spill=False, seed=9)
    cz = top + 0.004
    _part("Altar_Cloth", lambda S: R.cloth(S, 'altar_cloth', 0.006, COL_LACE, (ax, ay, cz)))
    _part("Altar_Cloth_Back", lambda S: S.box((ax + 0.112, ay, cz + 0.001), (0.185, 0.93, 0.005), COL_LACE, 0.001))       # the rest of it, flat to the wall
    def stitch(S):                                                            # what is worked on its front: a vine with flowers, a cross in the middle, scallops on the hem
        P, _ = R.points('altar_cloth'); row = lambda i, j: P[i * 54 + j]
        at = lambda i, j: (ax + row(i, j)[0] - 0.0052, ay + row(i, j)[1], cz + row(i, j)[2]); front = [i for i in range(26) if row(i, 27)[2] < -0.02]
        if not front: return
        i0, i1 = max(front), min(front); mid = i1 + (i0 - i1) // 2
        for k, j in enumerate(range(7, 48, 5)):
            c = at(mid + (k % 2), j); pal = ((0.76, 0.34, 0.34, 1.0), (0.84, 0.62, 0.30, 1.0), (0.36, 0.48, 0.60, 1.0))[k % 3]
            if k == 4: S.box((c[0], c[1], c[2]), (0.006, 0.014, 0.110), COL_BRASS, 0.002); S.box((c[0], c[1], c[2] + 0.020), (0.006, 0.070, 0.014), COL_BRASS, 0.002); continue
            for q in range(6): t = q * math.pi / 3; S.lathe((c[0] + 0.001, c[1] + 0.021 * math.cos(t), c[2] + 0.021 * math.sin(t)), [(0, 0), (0.0125, 0), (0.008, -0.004), (0, -0.005)], pal, 8, 'X')
            S.lathe((c[0], c[1], c[2]), [(0, 0), (0.011, 0), (0.007, -0.006), (0, -0.007)], COL_BRASS, 8, 'X')
        vine = [at(mid + (1 if (j // 5) % 2 else -1), j) for j in range(5, 50)]; S.tube([(p[0], p[1], p[2] - 0.045 + 0.018 * math.sin(k * 0.9)) for k, p in enumerate(vine)], 0.0042, (0.38, 0.48, 0.32, 1.0), 5)
        for i in (0,):
            for j in range(1, 53): c = at(i, j); S.lathe((c[0] + 0.004, c[1], c[2] - 0.004), [(0, -0.004), (0.0135, -0.004), (0.0135, 0.003), (0, 0.003)], COL_LACE, 9, 'X')
    _part("Altar_Cloth_Embroidery", stitch)
    z = cz + 0.0045
    R.make_guadalupe("Altar_Guadalupe", lambda p: (XE - p[1], ay - p[0], 1.62 + p[2]))
    _part("Altar_Crucifix", lambda S: R.crucifix(S, lambda p: (ax + 0.02 - p[1], ay - 0.255 - p[0], z + p[2]), 0.36, wood=COL_WOOD, metal=COL_BRASS, base=0.045))
    _part("Saint_0", lambda S: R.saint(S, ax + 0.06, ay + 0.285, z, math.pi / 2, h=0.275, robe=(0.88, 0.86, 0.82, 1.0), cloak=(0.42, 0.52, 0.68, 1.0)))
    _part("Saint_1", lambda S: R.saint(S, ax + 0.07, ay + 0.135, z, math.pi / 2, h=0.235, robe=(0.52, 0.40, 0.30, 1.0), cloak=(0.66, 0.52, 0.36, 1.0), child=True))
    spots = ((ax - 0.055, ay - 0.135, 0.200, 0.62, True), (ax - 0.075, ay + 0.045, 0.200, 0.46, True), (ax - 0.040, ay + 0.215, 0.200, 0.70, True), (ax + 0.065, ay - 0.030, 0.165, 0.40, False), (ax - 0.100, ay - 0.035, 0.085, 0.60, True))
    for k, (x, y, h, burn, lit) in enumerate(spots): _part(f"Altar_Votive_{k}", lambda S: R.veladora(S, x, y, z, h=h, r=0.031 if h > 0.1 else 0.027, burn=burn, flame=lit, col=((0.84, 0.34, 0.28, 1.0), (0.90, 0.84, 0.70, 1.0), (0.40, 0.54, 0.44, 1.0), (0.84, 0.34, 0.28, 1.0), (0.80, 0.70, 0.40, 1.0))[k]))
    _part("Altar_Flowers", lambda S: R.bouquet(S, ax + 0.07, ay + 0.405, z, seed=3))
    _part("Altar_Doily", lambda S: R.doily(S, ax - 0.075, ay - 0.300, z - 0.001, 0.070, col=COL_LACE, n=12))
    def dish(S):
        S.lathe((ax - 0.075, ay - 0.300, z + 0.003), [(0, 0), (0.026, 0), (0.030, 0.006), (0.056, 0.026), (0.058, 0.030), (0.053, 0.030), (0.028, 0.010), (0, 0.009)], (0.82, 0.84, 0.86, 1.0), 18, 'Z', True); S.lathe((ax - 0.075, ay - 0.300, z + 0.012), [(0, 0), (0.030, 0.0), (0.040, 0.010), (0, 0.0105)], (0.62, 0.72, 0.78, 1.0), 16)
        for k in range(3): S.box((ax - 0.085, ay + 0.335 + 0.012 * k, z + 0.002 + 0.003 * k), (0.105, 0.062, 0.0028), ((0.90, 0.86, 0.74, 1.0), (0.76, 0.58, 0.44, 1.0), (0.60, 0.70, 0.76, 1.0))[k], 0, 0.2 * k)        # prayer cards
        S.box((ax - 0.020, ay + 0.030, z + 0.006), (0.050, 0.034, 0.012), (0.72, 0.30, 0.26, 1.0), 0.002, 0.4)      # matches
    _part("Altar_Things", dish)
    # her dead: the small brass frame (the game hangs a picture in it) and one more
    R.frame_on(lambda p: (1.8625 - p[1], 1.07 - p[0], 0.92 + p[2]), "Altar_Memory_0", 0.14, 0.16, 'man', bar=0.018, deep=0.018, col=COL_BRASS, seed=3, foot=False, mat=0.008)
    def shelf(S):                                                              # a bracket shelf for that frame, beyond the chest's end
        S.box((XE - 0.055, 1.07 - 0.045, 0.812), (0.11, 0.09, 0.016), COL_WOOD, 0.004)
    _part("Altar_Memory_Shelf", shelf)
    c, s = math.cos(0.18), math.sin(0.18); f = lambda p: (ax + 0.135 - (p[1] * c - (p[2]) * s), ay + 0.030 - p[0], z + 0.083 + p[2] * c + p[1] * s)
    R.frame_on(f, "Altar_Memory_1", 0.10, 0.13, 'veil', bar=0.016, deep=0.014, col=COL_WOOD_LT, seed=6, foot=False, mat=0.007)
    def palm(S):
        for k, (a, l) in enumerate(((0.9, 0.42), (1.2, 0.50), (1.5, 0.46))): S.limb(R._smoothed([(XE - 0.055, ay - 0.10 - 0.20, 1.88), (XE - 0.062, ay - 0.30 - 0.35 * l * math.cos(a), 1.88 + 0.45 * l * math.sin(a)), (XE - 0.050, ay - 0.30 - 0.95 * l * math.cos(a), 1.88 + 0.85 * l * math.sin(a)), (XE - 0.030, ay - 0.30 - 1.35 * l * math.cos(a), 1.88 + 0.86 * l * math.sin(a))], 4), [(0.013, 0.003)] * 12 + [(0.004, 0.002)], (0.80, 0.72, 0.46, 1.0), 6, (1, 0, 0))
    _part("Altar_Palm", palm)
    for k, (y, zz, w, h, kind) in enumerate(((0.72, 1.60, 0.18, 0.24, 'woman'), (0.42, 1.74, 0.15, 0.19, 'man'), (0.42, 1.38, 0.17, 0.13, 'family'), (2.22, 1.72, 0.20, 0.26, 'couple'), (2.24, 1.32, 0.16, 0.12, 'house'))):
        R.frame_on(lambda p, y=y, zz=zz: (XE - p[1], y - p[0], zz + p[2]), f"Wall_Photo_E{k}", w, h, kind, bar=0.030, deep=0.024, col=(COL_WOOD, COL_BRASS, COL_WOOD_LT)[k % 3], seed=11 + k, mat=0.014)


def build_dresser_window():
    """WEST wall: a lace-curtained window over the side drive, and below it
    a dresser crowded with framed family photographs — the visual record of
    a long life."""
    wy, wz, ww, wh = WIN
    R.make_sash_window("Window", XW, wy, '+X', w=ww, h=wh, mid=wz, col=(0.88, 0.84, 0.76, 1.0), stool=0.08, panes=(2, 1))
    top = wz + wh / 2.0
    R.make_rod("Curtain_Rod", XW, wy, '+X', half=0.84, z=top + 0.215, off=0.120, col=COL_BRASS, rings=[s * (0.36 + 0.075 * k) for s in (-1, 1) for k in range(6)])
    for sgn in (-1, +1):
        R.make_folds(f"Curtain_Panel_{sgn:+d}", XW, wy, '+X', u0=sgn * 0.78, u1=sgn * 0.20, z_top=top + 0.195, z_bot=1.01, off=0.120, col=COL_LACE, folds=9, deep=0.024, seed=21 + sgn, tie=(1.36, 0.46), scallop=0.020, th=0.006)
    R.make_folds("Curtain_Valance", XW, wy, '+X', u0=-0.80, u1=0.80, z_top=top + 0.255, z_bot=top + 0.020, off=0.165, col=COL_LACE, folds=22, deep=0.018, seed=27, scallop=0.026, flare=0.6, th=0.006)
    def lace(S):                                                               # worked flowers along the valance and down each panel's inner edge
        for k in range(15):
            u = -0.74 + 1.48 * k / 14
            for q in range(5): t = q * 2 * math.pi / 5; S.lathe((XW + 0.198, wy + u + 0.014 * math.cos(t), top + 0.115 + 0.014 * math.sin(t)), [(0, 0), (0.0095, 0), (0.006, 0.004), (0, 0.005)], K._tint(COL_LACE, 0.86), 7, 'X')
    _part("Curtain_Valance_Flowers", lace)
    dx, dy, dz = XW + 0.22, 3.3, 0.88
    K.make_real_dresser("Dresser", XW, dy, '+X', w=1.00, d=0.44, h=dz, cols=2, rows=3, col=COL_WOOD, pull='bail', pull_col=COL_BRASS, open_=(1, 1, 0.045), spill=False, seed=4)
    def runner(S):
        n, m = 12, 40; L = 1.00 + 2 * 0.20; P = []
        for i in range(n + 1):
            u = XW + 0.055 + 0.33 * i / n; row = []
            for j in range(m + 1):
                q = -L / 2 + L * j / m; e = 0.522; a = abs(q); w = 0.004 * math.sin(u * 40 + q * 9)
                row.append((u, dy + (q if a < e else math.copysign(e + 0.018 + 0.05 * (a - e) + w, q)), dz + 0.005 + (0.0 if a < e else -(a - e))))
            P.append(row)
        S.sheet(P, 0.005, COL_LACE)
        for sg in (-1, 1):
            for i in range(11): S.lathe((XW + 0.070 + 0.030 * i, dy + sg * 0.552, dz - 0.176), [(0, -0.003), (0.0165, -0.003), (0.0165, 0.003), (0, 0.003)], COL_LACE, 9, 'Y')
    _part("Dresser_Runner", runner)
    z = dz + 0.0085; x0 = -1.727
    # the back row stands upright (two of them hold pictures the game lays); the front ones lean on their struts
    R.frame_on(lambda p: (x0 - 0.0085 + p[1], 3.42 + p[0], 1.03 + p[2]), "Photo_2", 0.18, 0.22, 'woman', bar=0.022, deep=0.022, col=COL_WOOD, seed=21, foot=True, fancy=True, mat=0.012)
    R.frame_on(lambda p: (x0 - 0.0085 + p[1], 2.96 + p[0], 1.02 + p[2]), "Photo_0", 0.16, 0.20, 'child', bar=0.022, deep=0.020, col=COL_BRASS, seed=22, foot=True, mat=0.010)
    def stand(name, y, x, w, h, kind, lean, turn, col, seed, bar=0.018):
        cl, sl, ct, st = math.cos(lean), math.sin(lean), math.cos(turn), math.sin(turn); hh = h / 2 + bar - 0.003
        def f(p): u, v, q = p[0], p[1] * cl - (p[2] + hh) * sl, (p[2] + hh) * cl + p[1] * sl; return (x + v * ct - u * st, y + v * st + u * ct, z + q)
        R.frame_on(f, name, w, h, kind, bar=bar, deep=0.018, col=col, seed=seed, foot=True, mat=0.009)
    stand("Photo_1", 3.17, -1.66, 0.12, 0.15, 'man', 0.16, 0.10, (0.62, 0.68, 0.76, 1.0), 23); stand("Photo_3", 3.64, -1.68, 0.11, 0.14, 'veil', 0.16, -0.25, COL_BRASS, 24); stand("Photo_4", 3.33, -1.56, 0.13, 0.10, 'family', 0.18, 0.05, COL_WOOD_LT, 25); stand("Photo_5", 2.86, -1.60, 0.09, 0.12, 'woman', 0.17, 0.30, COL_WOOD_LT, 26)
    def things(S):
        # the jewellery box, its lid up, a string of beads over its edge
        jx, jy = -1.60, 3.68; w, d, h = 0.17, 0.12, 0.070; lt = COL_WOOD_LT
        S.box((jx, jy, z + 0.006), (d, w, 0.012), COL_WOOD, 0.002)
        for s in (-1, 1): S.box((jx, jy + s * (w / 2 - 0.005), z + h / 2), (d, 0.010, h), COL_WOOD, 0.002); S.box((jx + s * (d / 2 - 0.005), jy, z + h / 2), (0.010, w - 0.02, h), COL_WOOD, 0.002)
        S.box((jx, jy, z + 0.030), (d - 0.02, w - 0.02, 0.030), (0.52, 0.20, 0.26, 1.0)); S.box((jx - d / 2 - 0.018, jy, z + h + 0.052), (0.014, w, 0.115), COL_WOOD, 0.003, 0, -0.30); S.box((jx - d / 2 - 0.008, jy, z + h + 0.054), (0.004, w - 0.034, 0.080), (0.74, 0.79, 0.84, 1.0), 0, 0, -0.30)
        for t in range(24): a = t / 23.0; p = (jx + 0.01 + 0.10 * a, jy - 0.02 - 0.05 * math.sin(3 * a), z + (0.052 + 0.030 * math.sin(math.pi * a * 1.1) if a < 0.62 else max(0.007, 0.075 - 0.24 * (a - 0.62)))); S.lathe((p[0], p[1], p[2] - 0.006), [(0, 0), (0.0058, 0.0025), (0.0058, 0.0085), (0, 0.011)], (0.92, 0.89, 0.82, 1.0), 7)
        # the hairbrush, bristles up, and the comb; a scent bottle; her pills in their week
        bx_, by_ = -1.555, 3.03
        S.loft([[(bx_ + 0.034 * e * math.cos(t), by_ + 0.056 * e * math.sin(t), z + q) for t in [2 * math.pi * i / 18 for i in range(18)]] for e, q in ((0.8, 0.0), (1.0, 0.006), (1.0, 0.014), (0.86, 0.020))], lt); S.limb([(bx_ + 0.004, by_ - 0.050, z + 0.010), (bx_ + 0.010, by_ - 0.100, z + 0.011), (bx_ + 0.014, by_ - 0.165, z + 0.010)], [(0.014, 0.008), (0.010, 0.008), (0.014, 0.007)], lt, 8, (0, 0, 1))
        for i in range(-2, 3):
            for j in range(-4, 5):
                if (i / 2.6) ** 2 + (j / 4.6) ** 2 < 1: S.box((bx_ + 0.011 * i, by_ + 0.0115 * j, z + 0.028), (0.0042, 0.0042, 0.018), (0.22, 0.19, 0.18, 1.0))
        S.lathe((-1.575, 3.525, z), [(0, 0), (0.026, 0), (0.030, 0.008), (0.028, 0.044), (0.012, 0.056), (0.012, 0.066), (0.018, 0.068), (0.020, 0.086), (0.010, 0.100), (0, 0.102)], (0.72, 0.62, 0.70, 1.0), 14, 'Z', True)
        for k in range(7): S.box((-1.520, 3.150 + 0.026 * k, z + 0.010), (0.034, 0.0235, 0.020), (0.66, 0.74, 0.84, 1.0), 0.003); S.box((-1.520, 3.150 + 0.026 * k, z + 0.0215), (0.026, 0.018, 0.003), (0.86, 0.88, 0.92, 1.0))
    _part("Dresser_Things", things)
    _part("Dresser_Doily", lambda S: R.doily(S, -1.575, 3.525, z - 0.0015, 0.058, col=COL_LACE, n=12))
    _part("Dresser_Saint", lambda S: R.saint(S, -1.80, 3.20, z, -math.pi / 2, h=0.20, robe=(0.80, 0.78, 0.74, 1.0), cloak=(0.44, 0.56, 0.50, 1.0)))
    R.make_drive_world("View_W", 'W', -ROOM_W / 2.0, wy, ground=GROUND, win=(ww, wh, wz))


def build_nightstand():
    """Nightstand on the near (east-of-bed) side: a lamp, reading glasses, a
    well-thumbed missal, a glass of water, the telephone ("She will call Sam
    later. Not yet.")."""
    ny = 2.68
    top = K.make_real_nightstand("Nightstand", XE, ny, '-X', w=0.46, d=0.40, h=0.58, col=COL_WOOD, pull_col=COL_BRASS, seed=5)
    nx = XE - 0.20; z = top
    _part("Nightstand_Doily", lambda S: R.doily(S, nx, ny, z + 0.0005, 0.185, col=COL_LACE, sx=0.96, n=18)); z += 0.0045
    K.make_table_lamp("Lamp", nx + 0.085, ny + 0.115, z, h=0.44, body=(0.62, 0.50, 0.34, 1.0), shade=(0.92, 0.80, 0.56, 1.0), r=0.115)
    make_desk_phone("Phone", nx + 0.02, ny - 0.105, z, yaw=-math.pi / 2, body=(0.72, 0.66, 0.54, 1.0))
    R.make_textbook("Missal", nx - 0.115, ny + 0.055, z, 0.25, w=0.105, d=0.150, h=0.034, col=(0.24, 0.16, 0.14, 1.0))
    def small(S):
        gx, gy, gz = nx - 0.115, ny + 0.055, z + 0.0365                          # her glasses on the missal, one arm out
        for s in (-1, 1): S.ring((gx + 0.004, gy + s * 0.031, gz + 0.003), 0.0225, 0.0032, (0.30, 0.20, 0.14, 1.0), 16, 6, 'Z', 0.82, 1.0); S.tube([(gx + 0.004, gy + s * 0.054, gz + 0.004), (gx + 0.050, gy + s * 0.050, gz + 0.006), (gx + 0.094, gy + s * 0.040, gz + 0.004)], 0.0032, (0.30, 0.20, 0.14, 1.0), 6)
        S.tube([(gx + 0.004, gy - 0.009, gz + 0.005), (gx + 0.001, gy, gz + 0.008), (gx + 0.004, gy + 0.009, gz + 0.005)], 0.0030, (0.30, 0.20, 0.14, 1.0), 6)
        S.box((gx - 0.030, gy + 0.090, z + 0.018), (0.012, 0.055, 0.002), COL_ROSARY)
    _part("ReadingGlasses", small)
    R.make_tumbler("WaterGlass", nx - 0.095, ny + 0.175, z, r=0.031, h=0.100, water=0.050)


def build_rocker():
    """The rocking chair in the SW corner, turned to the altar, the crocheted
    afghan over its back; her yarn beside it."""
    cx, cy = -1.40, 1.02
    R.make_rocker("Rocker", cx, cy, math.radians(108.0), wood=COL_WOOD_LT)
    def yarn(S):
        x, y = -1.60, 0.36; n = 28
        S.lathe((x, y, 0), [(0, 0), (0.130, 0), (0.165, 0.040), (0.180, 0.120), (0.170, 0.190), (0.178, 0.200), (0.170, 0.212), (0.155, 0.205), (0.150, 0.120), (0, 0.10)], (0.70, 0.54, 0.34, 1.0), n)
        for k in range(6): S.ring((x, y, 0.028 + 0.030 * k), 0.150 + 0.030 * math.sin(math.pi * (k + 1) / 7.5), 0.0085, (0.62, 0.46, 0.28, 1.0), n, 5)
        S.tube([(x - 0.175, y, 0.20), (x - 0.15, y, 0.33), (x, y, 0.40), (x + 0.15, y, 0.33), (x + 0.175, y, 0.20)], 0.011, (0.62, 0.46, 0.28, 1.0), 7)
        for (dx, dy, dz, r, c) in ((-0.06, 0.03, 0.225, 0.062, (0.74, 0.40, 0.36, 1.0)), (0.060, -0.030, 0.220, 0.056, (0.86, 0.72, 0.40, 1.0)), (0.02, 0.085, 0.205, 0.050, (0.40, 0.52, 0.50, 1.0))):
            S.lathe((x + dx, y + dy, dz - r), [(0, 0), (r * 0.6, r * 0.2), (r * 0.95, r * 0.7), (r, r), (r * 0.95, r * 1.3), (r * 0.6, r * 1.8), (0, r * 2)], c, 14, 'Z', True)
            for q in range(6): a = q * math.pi / 6; S.tube([(x + dx + (r + 0.002) * (math.cos(t) * math.cos(a) - 0.35 * math.sin(t) * math.sin(a)), y + dy + (r + 0.002) * (math.cos(t) * math.sin(a) + 0.35 * math.sin(t) * math.cos(a)), dz + (r + 0.002) * 0.936 * math.sin(t)) for t in [math.pi * i / 9 for i in range(19)]], 0.0036, K._tint(c, 0.85), 5)
        S.tube([(x + 0.02, y - 0.02, 0.17), (x + 0.20, y + 0.07, 0.40)], 0.0055, (0.80, 0.78, 0.72, 1.0), 6); S.tube([(x + 0.05, y + 0.06, 0.17), (x + 0.09, y - 0.13, 0.42)], 0.0055, (0.80, 0.78, 0.72, 1.0), 6)
        S.tube(R._smoothed([(x + 0.10, y - 0.03, 0.24), (x + 0.18, y - 0.02, 0.20), (x + 0.22, y + 0.02, 0.03), (x + 0.30, y + 0.10, 0.010), (x + 0.42, y + 0.06, 0.010), (x + 0.50, y + 0.14, 0.010)], 5), 0.0050, (0.86, 0.72, 0.40, 1.0), 5)
    _part("Yarn_Basket", yarn)
    for k, (y, z, w, h, kind) in enumerate(((0.55, 1.58, 0.20, 0.26, 'family'), (0.93, 1.74, 0.17, 0.22, 'man'), (0.93, 1.36, 0.16, 0.13, 'house'), (1.32, 1.60, 0.24, 0.31, 'couple'), (1.72, 1.78, 0.15, 0.19, 'child'), (1.72, 1.42, 0.17, 0.22, 'veil'), (2.12, 1.62, 0.22, 0.17, 'family'))):
        R.frame_on(lambda p, y=y, z=z: (XW + p[1], y + p[0], z + p[2]), f"Wall_Photo_W{k}", w, h, kind, bar=0.030, deep=0.024, col=(COL_WOOD_LT, COL_WOOD, COL_BRASS)[k % 3], seed=31 + k, mat=0.014)


def build_dressing():
    """The wardrobe of her dresses, the cedar chest with the sewing basket,
    the rug, the slippers, the Sacred Heart by the door."""
    R.make_wardrobe("Wardrobe", XE, 3.86, '-X', w=0.96, d=0.50, h=1.98, wood=COL_WOOD, ajar=64.0)
    K.make_rug("Rug", 0.10, 1.42, 1.90, 1.10, col=(0.50, 0.24, 0.22, 1.0), col2=(0.78, 0.60, 0.36, 1.0), corner=1, seed=3)
    R.make_sacred_heart("Heart_Print", lambda p: (1.60 - p[0], YS + p[1], 1.60 + p[2]))
    for sgn in (-1, 1): _part(f"Slipper_{sgn:+d}", lambda S: R.slipper(S, 0.99 + (0.02 if sgn > 0 else 0.0), 3.02 + sgn * 0.075, 0.10 + sgn * 0.10, side=sgn))
    def chest(S):
        x, y, w, d, h = 1.40, YS + 0.235, 0.92, 0.42, 0.44; c = (0.56, 0.34, 0.22, 1.0)
        S.box((x, y, 0.055 + (h - 0.055) / 2), (w, d, h - 0.055), c, 0.006); S.box((x, y, 0.045), (w + 0.03, d + 0.03, 0.090), K._tint(c, 0.8), 0.008); S.box((x, y + 0.004, h + 0.020), (w + 0.05, d + 0.04, 0.045), c, 0.014)
        for k in range(3): S.box((x - 0.29 + 0.29 * k, y + d / 2 + 0.004, 0.26), (0.24, 0.014, 0.22), K._tint(c, 1.12), 0.006)
        S.box((x, y + d / 2 + 0.018, h - 0.030), (0.060, 0.010, 0.080), COL_BRASS, 0.004); S.lathe((x, y + d / 2 + 0.022, h - 0.045), [(0, 0), (0.010, 0), (0.008, 0.008), (0, 0.010)], COL_BRASS, 10, 'Y')
        for s in (-1, 1): S.tube([(x + s * (w / 2 + 0.004), y - 0.06, 0.32), (x + s * (w / 2 + 0.040), y - 0.05, 0.29), (x + s * (w / 2 + 0.040), y + 0.05, 0.29), (x + s * (w / 2 + 0.004), y + 0.06, 0.32)], 0.0085, COL_BRASS, 7)
    _part("Cedar_Chest", chest)
    def sewing(S):
        x, y, z = 1.62, YS + 0.22, 0.4825; a, b, h = 0.145, 0.105, 0.120; w = (0.74, 0.58, 0.38, 1.0); ring = lambda e, q, ox=0.0: [(x + a * e * R._p(t, 28, 0.6)[0] + ox, y + b * e * R._p(t, 28, 0.6)[1], z + q) for t in range(28)]
        S.loft([ring(0.92, 0.0), ring(1.0, 0.012), ring(1.0, h), ring(0.93, h), ring(0.90, 0.030), ring(0.5, 0.028)], w, False)
        for k in range(5): R_ = ring(1.012, 0.014 + 0.022 * k); S.tube(R_ + R_[:1], 0.0080, K._tint(w, 0.88 if k % 2 else 1.05), 5)
        lid = lambda e, q: [(x + a * e * R._p(t, 28, 0.6)[0], y - b - 0.012 - q * 0.55 + 0.0, z + h + 0.012 + b * (1 + e * R._p(t, 28, 0.6)[1]) * 0.96) for t in range(28)]; S.loft([lid(1.0, 0.0), lid(1.0, 0.022), lid(0.86, 0.034)], w, False); S.loft([lid(0.90, -0.010), lid(0.90, 0.0)], (0.80, 0.46, 0.46, 1.0), False)
        for (u, v, c, r) in ((-0.085, 0.035, (0.80, 0.30, 0.30, 1), 0.016), (-0.045, 0.045, (0.34, 0.50, 0.66, 1), 0.016), (-0.005, 0.030, (0.90, 0.80, 0.42, 1), 0.016), (-0.070, -0.010, (0.92, 0.92, 0.90, 1), 0.018), (0.040, 0.045, (0.40, 0.56, 0.42, 1), 0.016)):
            S.lathe((x + u, y + v, z + 0.080), [(0, 0), (r * 1.15, 0), (r * 1.15, 0.004), (r * 0.9, 0.006), (r, 0.024), (r * 0.9, 0.042), (r * 1.15, 0.044), (r * 1.15, 0.048), (0, 0.048)], c, 12)
        S.lathe((x + 0.085, y - 0.010, z + 0.100), [(0, 0), (0.026, 0.004), (0.034, 0.018), (0.026, 0.036), (0, 0.042)], (0.80, 0.24, 0.24, 1.0), 12)
        for k in range(6): t = k * 1.05; S.tube([(x + 0.085 + 0.014 * math.cos(t), y - 0.010 + 0.014 * math.sin(t), z + 0.132), (x + 0.085 + 0.022 * math.cos(t), y - 0.010 + 0.022 * math.sin(t), z + 0.160)], 0.0016, (0.80, 0.80, 0.82, 1), 4); S.lathe((x + 0.085 + 0.022 * math.cos(t), y - 0.010 + 0.022 * math.sin(t), z + 0.158), [(0, 0), (0.0042, 0.003), (0, 0.007)], (0.90, 0.86, 0.60, 1), 6)
        for s in (-1, 1): S.ring((x - 0.215 + s * 0.017, y + 0.085, z + 0.0045), 0.0145, 0.0042, (0.26, 0.26, 0.28, 1), 14, 6); S.limb([(x - 0.215 + s * 0.012, y + 0.070, z + 0.0045), (x - 0.215, y + 0.040, z + 0.0055), (x - 0.215 - s * 0.012, y - 0.045, z + 0.0045)], [(0.0045, 0.003), (0.0070, 0.003), (0.0020, 0.002)], (0.70, 0.71, 0.73, 1), 6, (0, 0, 1))
    _part("Sewing_Basket", sewing)
    def folded(S):
        x, y, z = 1.18, YS + 0.215, 0.4830
        for k, c in enumerate(((0.62, 0.66, 0.74, 1.0), (0.86, 0.78, 0.66, 1.0), (0.70, 0.46, 0.48, 1.0))): R.folded_shirt(S, x, y, z + 0.052 * k, 0.04 * (1 - k), c, w=0.36 - 0.015 * k, d=0.30, h=0.052, seed=40 + k, collar=False)
    _part("Chest_Linens", folded)
    # what stands in the corner past the dresser: a hatbox on a trunk, her good handbag
    def corner(S):
        x, y = -1.60, 4.17; c = (0.40, 0.28, 0.22, 1.0)
        S.box((x, y, 0.20), (0.56, 0.36, 0.37), c, 0.012); S.box((x, y - 0.002, 0.405), (0.58, 0.375, 0.050), K._tint(c, 1.15), 0.012)
        for u in (-0.17, 0.17): S.box((x + u, y - 0.186, 0.21), (0.036, 0.010, 0.37), K._tint(c, 0.6), 0.003); S.box((x + u, y - 0.196, 0.375), (0.045, 0.016, 0.060), COL_BRASS, 0.004)
        S.lathe((x - 0.08, y + 0.01, 0.432), [(0, 0), (0.150, 0), (0.150, 0.105), (0.158, 0.105), (0.158, 0.140), (0, 0.144)], (0.78, 0.62, 0.60, 1.0), 26); S.ring((x - 0.08, y + 0.01, 0.485), 0.151, 0.0065, COL_LACE, 26, 5)
        hx, hy, hz = x + 0.175, y - 0.04, 0.432; S.loft([[(hx + 0.085 * e * R._p(t, 24, 0.5)[0], hy + 0.045 * e2 * R._p(t, 24, 0.5)[1], hz + q) for t in range(24)] for e, e2, q in ((0.96, 1.0, 0.0), (1.02, 1.08, 0.020), (1.0, 0.95, 0.080), (0.86, 0.60, 0.130), (0.78, 0.30, 0.142))], (0.24, 0.17, 0.16, 1.0)); S.tube(R._smoothed([(hx - 0.050, hy, hz + 0.135), (hx - 0.052, hy - 0.01, hz + 0.21), (hx, hy - 0.015, hz + 0.245), (hx + 0.052, hy - 0.01, hz + 0.21), (hx + 0.050, hy, hz + 0.135)], 4), 0.0070, (0.24, 0.17, 0.16, 1.0), 7); S.lathe((hx, hy - 0.022, hz + 0.128), [(0, 0), (0.012, 0), (0.010, -0.010), (0, -0.012)], COL_BRASS, 10, 'Y')
    _part("Corner_Trunk", corner)
    # her robe on the hook behind the door
    c, s = math.cos(math.radians(24.0)), math.sin(math.radians(24.0)); hx = -DOOR[2] / 2.0 + 0.024
    at = lambda u, v, z: (hx + u * c - v * s, 0.100 + u * s + v * c, z)
    def hook(S):
        S.box(at(0.42, 0.006, 1.700), (0.050, 0.010, 0.090), COL_BRASS, 0.003, math.radians(24.0)); S.tube([at(0.42, 0.008, 1.715), at(0.42, 0.045, 1.705), at(0.42, 0.060, 1.735)], 0.0075, COL_BRASS, 7)
    _part("Door_Hook", hook)
    p = at(0.42, 0.052, 1.712)
    _part("Robe_Cloth", lambda S: R.cloth(S, 'door_robe', 0.009, (0.66, 0.62, 0.68, 1.0), p, math.radians(24.0) + math.pi, (0.74, 0.62, 0.92)))
    def font(S):                                                                # the holy water font by the switch
        x, z = 0.70, 1.44; S.prism([(-0.040, -0.060), (0.040, -0.060), (0.046, 0.030), (0.030, 0.085), (0.0, 0.110), (-0.030, 0.085), (-0.046, 0.030)], 0.0, 0.014, R.IVORY, 'Y', (x, YS, z)); S.box((x, YS + 0.018, z + 0.040), (0.010, 0.008, 0.080), COL_BRASS, 0.002); S.box((x, YS + 0.018, z + 0.052), (0.040, 0.008, 0.010), COL_BRASS, 0.002)
        S.lathe((x, YS + 0.034, z - 0.075), [(0, 0), (0.018, 0.004), (0.036, 0.022), (0.040, 0.036), (0.034, 0.036), (0.020, 0.018), (0, 0.014)], R.IVORY, 16, 'Z', True)
    _part("Holy_Water_Font", font)


def main():
    clear_scene()
    build_shell()
    build_bed()
    build_altar()
    build_dresser_window()
    build_nightstand()
    build_rocker()
    build_dressing()
    R.make_upper_hall("Hall", 0.50, (-2.2, 2.2), ceil=CEIL, his_door=97.0)
    for name, ratio in (("Wardrobe_Dresses", 0.5), ("Hall_Coat_A", 0.6), ("Hall_Coat_B", 0.6)): R.slim(name, ratio)
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/graciela_bedroom.glb"))
    print(f"\n[build_graciela_bedroom] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
