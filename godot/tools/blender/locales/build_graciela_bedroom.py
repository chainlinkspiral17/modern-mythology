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

DRAFT 4 (2026-12-25): the deep set of draft 3 fitted to the pictures Andy
painted of the room on Dec 24 (tools/splat/plans/v6_graciela_bedroom.json; he
keeps angles 2, 3, 5 and 7). The pictures stay, the set follows them.
_props/deep_graciela.py has the places read off the pictures: the plain dark
bed with square posts and the banded blanket with its fringe, the rosary on it;
the altar a chest of two drawers under crochet, with daisies, four candles in
glasses (one red), a crucifix, a man's photograph; the Virgin of Guadalupe over
it; the lamp, the bowl and the missal on the nightstand; the dresser of
photographs under the window with its lace; geese, a horse and a boy on the W
wall, the wedding by the bed; the rocking chair under its afghan by the W wall;
the braided rug, the slippers at the bed's foot. Walls are plain plaster.
  · Gone, because a picture looks where they stood: the wall boards and
    ceiling tiles, the wardrobe, the trunk with the hatbox, the photographs on
    the N and E walls, the palm, the telephone and the glasses. Moved out of
    their view: the cedar chest and the yarn (both by the door), the ceiling lamp.
  · Kept from draft 3 where no picture looks: the door on the upstairs hall,
    the window over the side drive, the holy water font.
  · The text: "sitting on the edge of her bed in the dark, holding a rosary
    she is not praying with"; "She heard him leave. She heard the truck
    start." (ch 0) · "his grandmother, two doors away" · "the sound his
    grandmother would hear from her window" (ch 9) · "The rosary is on her
    nightstand" (ch 23, night, in her bed). Upstairs, like his (ch 10): the
    window looks DOWN on the side drive where the truck stood; it is empty.
Draft 5 targets: "She will call Sam later": her telephone, once a painted
angle has room for it; the prologue's own hour in the .tscn (its lamp and
candle lights stand where draft 3 had them); her figure on the bed's edge;
Deck framing.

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
from _props import deep_graciela as G

ROOM_W = 4.0      # x ∈ [-2, 2]
ROOM_D = 4.5      # y ∈ [0, 4.5]  (door/S wall at y=0)
CEIL = 2.6
XW, XE, YS, YN = -ROOM_W / 2.0 + 0.10, ROOM_W / 2.0 - 0.10, 0.10, ROOM_D - 0.10
DOOR = (0.0, 1.04, 0.86, 2.08)
WIN = (2.97, 1.50, 1.20, 1.24)     # in the W wall: its middle along y, its height, w, h
GROUND = -3.0                     # upstairs

# ── Palette — warm, traditional, lived-in ──
COL_WALL = (0.64, 0.56, 0.47, 1.0)      # old plaster, warm grey by candlelight (as painted)
COL_BASE = (0.27, 0.21, 0.17, 1.0)
COL_FLOOR = (0.36, 0.26, 0.18, 1.0)     # wide dark boards
COL_SEAM = (0.20, 0.14, 0.09, 1.0)
COL_WOOD = (0.25, 0.165, 0.115, 1.0)     # dark, worn, plain furniture
COL_WOOD_LT = (0.33, 0.22, 0.15, 1.0)
COL_CROWN = (0.36, 0.31, 0.27, 1.0)
COL_CEIL = (0.62, 0.48, 0.36, 1.0)
COL_FLORAL = (0.84, 0.76, 0.68, 1.0)    # flowered cotton
COL_GREEN = (0.27, 0.35, 0.23, 1.0)
COL_LINEN = (0.90, 0.86, 0.78, 1.0)
COL_LACE = (0.92, 0.89, 0.82, 1.0)      # doilies / lace
COL_BRASS = (0.72, 0.54, 0.24, 1.0)
COL_ROSARY = (0.55, 0.18, 0.22, 1.0)


def _part(name, make):
    S = K.Solid(); make(S); return S.emit(name)


def build_shell():
    make_floor("Floor", (0.0, ROOM_D / 2.0, 0.0), size_x=ROOM_W + 0.4,
               size_y=ROOM_D + 0.4, palette={"vinyl": COL_FLOOR, "seam": COL_SEAM}, style="plank", plank_w=0.19)
    pal = {"wall": COL_WALL}
    for nm, anchor, ln, ax, op in (("Wall_W", (-ROOM_W / 2.0, ROOM_D / 2.0, 0), ROOM_D + 0.4, 'Y', [WIN]), ("Wall_E", (ROOM_W / 2.0, ROOM_D / 2.0, 0), ROOM_D + 0.4, 'Y', []),
                                   ("Wall_N", (0.0, ROOM_D, 0), ROOM_W + 0.4, 'X', []), ("Wall_S", (0.0, 0.0, 0), ROOM_W + 0.4, 'X', [DOOR])):
        make_wall_with_openings(nm, anchor, length=ln, height=CEIL + 0.02, axis=ax, palette=pal, baseboard_face_sign=0, openings=op, thickness=0.20)
    make_box("Ceil_Plaster", (0.0, ROOM_D / 2.0, CEIL + 0.02), (ROOM_W + 0.1, ROOM_D + 0.1, 0.04), COL_CEIL)
    G.make_cornice("Crown", [((XW, YS), (XE, YS), (0, 1)), ((XE, YS), (XE, YN), (-1, 0)), ((XE, YN), (XW, YN), (0, -1)), ((XW, YN), (XW, YS), (1, 0))], COL_WOOD)
    dw = DOOR[2] / 2.0 + 0.09
    K.make_skirting("Skirting", [((XW, YS), (-dw, YS), '+Y'), ((dw, YS), (XE, YS), '+Y'), ((XE, YS), (XE, YN), '-X'), ((XE, YN), (XW, YN), '-Y'), ((XW, YN), (XW, YS), '+X')], h=0.185, t=0.022, col=COL_WOOD)
    # her door, a hand's breadth open: she lies and listens for him
    K.make_real_door("Bedroom_Door", 0.0, 0.0, axis='X', hinge=-1, swing=+1, open_deg=24.0, w=DOOR[2], h=DOOR[3], col=COL_WOOD_LT, trim=COL_BASE)
    make_light_switch("Switch_Entry", (0.68, 0.0), axis='X', face_sign=1, z=1.20, aged=True)
    make_wall_outlet("Outlet_W", (-ROOM_W / 2.0, 1.82), axis='Y', face_sign=1, z=0.30, aged=True); make_wall_outlet("Outlet_E", (ROOM_W / 2.0, 3.36), axis='Y', face_sign=-1, z=0.46, aged=True)
    def lamp(S):                                                               # nearer the door than draft 3's: neither painting has it in its ceiling
        x, y, c0 = 0.0, 1.42, G.ceiling_z(0.0, 1.42)
        S.lathe((x, y, c0), [(0.0, 0.0), (0.070, 0.0), (0.074, -0.012), (0.040, -0.030), (0.018, -0.045), (0.018, -0.120), (0.030, -0.130), (0.0, -0.132)], COL_BRASS, 14)
        for k in range(3):
            a = 2 * math.pi * k / 3 + 0.4; c, s = math.cos(a), math.sin(a)
            S.tube(R._smoothed([(x, y, c0 - 0.115), (x + 0.09 * c, y + 0.09 * s, c0 - 0.17), (x + 0.17 * c, y + 0.17 * s, c0 - 0.13), (x + 0.19 * c, y + 0.19 * s, c0 - 0.16)], 4), 0.0085, COL_BRASS, 7)
            S.lathe((x + 0.19 * c, y + 0.19 * s, c0 - 0.30), [(0.072, 0.0), (0.078, 0.004), (0.062, 0.060), (0.034, 0.110), (0.022, 0.135), (0.020, 0.135), (0.030, 0.108), (0.056, 0.060), (0.068, 0.004)], (0.95, 0.90, 0.78, 1.0), 14, 'Z', True)
    _part("Ceiling_Lamp", lamp)
    K.make_smoke_detector("Smoke_Detector", 1.10, 0.70, G.ceiling_z(1.10, 0.70)); K.make_floor_register("Ceiling_Vent", -1.05, 0.75, along='X', w=0.36, d=0.20, z0=G.ceiling_z(-1.05, 0.75), wall='ceiling', col=(0.74, 0.62, 0.50, 1.0))


def build_bed():
    """Double bed, headboard against the NORTH wall: plain dark timber, square
    posts, a wide panel under a crest; flowered pillows, the woven blanket in
    bands with its fringe, the rosary on it; the crucifix and the wedding above."""
    bands = ((0.46, 0.20, 0.20, 1.0), (0.58, 0.46, 0.34, 1.0), (0.30, 0.34, 0.27, 1.0), (0.50, 0.24, 0.22, 1.0), (0.66, 0.56, 0.44, 1.0), (0.30, 0.32, 0.30, 1.0), (0.52, 0.30, 0.24, 1.0))
    G.make_bed(COL_WOOD, COL_WOOD_LT, COL_LINEN, COL_FLORAL, bands, (0.40, 0.20, 0.19, 1.0), (0.34, 0.20, 0.14, 1.0), COL_BRASS)
    def cross(S): R.crucifix(S, lambda p: (-0.015 + p[0], YN - 0.004 - p[1], 1.680 + p[2]), 0.510, wood=COL_WOOD, metal=COL_BRASS)
    _part("BedCrucifix", cross)
    G.framed("Wall_Photo_N0", lambda p: (-1.255 + p[0], YN - p[1], 1.760 + p[2]), 0.525, 0.665, 'couple', 0.030, 0.026, COL_WOOD_LT, 11, mat=0.050)


def build_altar():
    """Home altar (retablo) on the EAST wall — the hero: a chest of two wide
    drawers under crochet, daisies in green glass, a bowl, candles in tall
    glasses, a standing crucifix, a man's photograph; above it the Virgin of
    Guadalupe."""
    G.make_altar(COL_WOOD, COL_WOOD_LT, COL_LACE, COL_BRASS, (0.44, 0.30, 0.16, 1.0), (0.84, 0.78, 0.68, 1.0))


def build_dresser_window():
    """WEST wall: a lace-curtained window over the side drive, and below it
    a dresser with her photographs, a crocheted runner, daisies in a jar."""
    wy, wz, ww, wh = WIN
    R.make_sash_window("Window", XW, wy, '+X', w=ww, h=wh, mid=wz, col=COL_WOOD_LT, stool=0.08, panes=(3, 1))
    top = 2.225
    R.make_rod("Curtain_Rod", XW, wy - 0.03, '+X', half=0.80, z=top, off=0.120, col=COL_WOOD, rings=[-0.40 - 0.05 * k for k in range(7)] + [0.44 + 0.05 * k for k in range(6)])
    R.make_folds("Curtain_Panel_-1", XW, wy, '+X', u0=0.755, u1=0.470, z_top=top - 0.004, z_bot=0.890, off=0.120, col=COL_LACE, folds=6, deep=0.020, seed=20, scallop=0.014, th=0.006)
    R.make_folds("Curtain_Panel_+1", XW, wy, '+X', u0=-0.665, u1=-0.315, z_top=top - 0.004, z_bot=0.890, off=0.120, col=COL_LACE, folds=6, deep=0.020, seed=21, scallop=0.014, th=0.006)
    G.make_dresser(COL_WOOD, COL_WOOD_LT, COL_LACE, COL_BRASS, (0.36, 0.25, 0.15, 1.0), (0.84, 0.78, 0.68, 1.0), COL_GREEN)
    R.make_drive_world("View_W", 'W', -ROOM_W / 2.0, wy, ground=GROUND, win=(ww, wh, wz))


def build_nightstand():
    """Nightstand on the near (east-of-bed) side: a drawer over a door, a
    crocheted cloth, the lamp, lit, a brass bowl, her missal."""
    G.make_nightstand(COL_WOOD, COL_WOOD_LT, COL_LACE, COL_BRASS, (0.84, 0.78, 0.68, 1.0), (0.94, 0.80, 0.58, 1.0))


def build_rocker():
    """The rocking chair by the W wall, turned to the altar, the crocheted
    afghan over its back and seat; her yarn by the door."""
    G.make_chair(COL_WOOD_LT, ((0.80, 0.72, 0.62, 1.0), (0.46, 0.17, 0.18, 1.0), (0.26, 0.34, 0.27, 1.0), (0.70, 0.50, 0.24, 1.0), (0.52, 0.24, 0.24, 1.0)))
    def yarn(S):
        x, y = 0.80, 0.33; n = 28
        S.lathe((x, y, 0), [(0, 0), (0.130, 0), (0.165, 0.040), (0.180, 0.120), (0.170, 0.190), (0.178, 0.200), (0.170, 0.212), (0.155, 0.205), (0.150, 0.120), (0, 0.10)], (0.70, 0.54, 0.34, 1.0), n)
        for k in range(6): S.ring((x, y, 0.028 + 0.030 * k), 0.150 + 0.030 * math.sin(math.pi * (k + 1) / 7.5), 0.0085, (0.62, 0.46, 0.28, 1.0), n, 5)
        S.tube([(x - 0.175, y, 0.20), (x - 0.15, y, 0.33), (x, y, 0.40), (x + 0.15, y, 0.33), (x + 0.175, y, 0.20)], 0.011, (0.62, 0.46, 0.28, 1.0), 7)
        for (dx, dy, dz, r, c) in ((-0.06, 0.03, 0.225, 0.062, (0.74, 0.40, 0.36, 1.0)), (0.060, -0.030, 0.220, 0.056, (0.86, 0.72, 0.40, 1.0)), (0.02, 0.085, 0.205, 0.050, (0.40, 0.52, 0.50, 1.0))):
            S.lathe((x + dx, y + dy, dz - r), [(0, 0), (r * 0.6, r * 0.2), (r * 0.95, r * 0.7), (r, r), (r * 0.95, r * 1.3), (r * 0.6, r * 1.8), (0, r * 2)], c, 14, 'Z', True)
            for q in range(6): a = q * math.pi / 6; S.tube([(x + dx + (r + 0.002) * (math.cos(t) * math.cos(a) - 0.35 * math.sin(t) * math.sin(a)), y + dy + (r + 0.002) * (math.cos(t) * math.sin(a) + 0.35 * math.sin(t) * math.cos(a)), dz + (r + 0.002) * 0.936 * math.sin(t)) for t in [math.pi * i / 9 for i in range(19)]], 0.0036, K._tint(c, 0.85), 5)
        S.tube([(x + 0.02, y - 0.02, 0.17), (x + 0.20, y + 0.07, 0.40)], 0.0055, (0.80, 0.78, 0.72, 1.0), 6); S.tube([(x + 0.05, y + 0.06, 0.17), (x + 0.09, y - 0.13, 0.42)], 0.0055, (0.80, 0.78, 0.72, 1.0), 6)
        S.tube(R._smoothed([(x + 0.10, y - 0.03, 0.24), (x + 0.18, y - 0.02, 0.20), (x + 0.22, y + 0.02, 0.03), (x + 0.30, y + 0.10, 0.010), (x + 0.42, y + 0.06, 0.010), (x + 0.50, y + 0.14, 0.010)], 5), 0.0050, (0.86, 0.72, 0.40, 1.0), 5)
    _part("Yarn_Basket", yarn)
    # geese, a boy, a horse: the three on the W wall as painted, and one more nearer the door
    for k, (y, z, w, h, kind) in enumerate(((1.655, 1.880, 0.445, 0.425, 'landscape'), (1.270, 1.465, 0.205, 0.315, 'child'), (1.815, 1.430, 0.450, 0.395, 'landscape'), (0.62, 1.62, 0.260, 0.320, 'child'))):
        G.framed(f"Wall_Photo_W{k}", lambda p, y=y, z=z: (XW + p[1], y + p[0], z + p[2]), w, h, kind, 0.026, 0.024, COL_WOOD_LT, 31 + k, mat=0.022, relief=k in (1, 3))


def build_dressing():
    """The cedar chest with the sewing basket, the braided rug, the slippers,
    the hills in their frame, the Sacred Heart by the door."""
    G.make_rug_quad("Rug", ((-1.350, 3.700), (1.440, 3.700), (1.360, 0.930), (-1.140, 0.930)), ((0.42, 0.25, 0.23, 1.0), (0.36, 0.36, 0.34, 1.0), (0.60, 0.50, 0.38, 1.0), (0.46, 0.26, 0.24, 1.0), (0.56, 0.46, 0.35, 1.0)))
    R.make_sacred_heart("Heart_Print", lambda p: (1.670 - p[0], YS + p[1], 1.640 + p[2]))
    # the cedar chest stands W of the door now, behind the chair's back: no picture has it
    turned = lambda p: (-1.26 - (p[0] - 1.40), p[1], p[2])
    def _turned(name, make): S = K.Solid(turned); make(S); return S.emit(name)
    G.make_slippers((0.40, 0.29, 0.20, 1.0), (0.24, 0.17, 0.12, 1.0))
    def chest(S):
        x, y, w, d, h = 1.40, YS + 0.235, 0.92, 0.42, 0.44; c = (0.56, 0.34, 0.22, 1.0)
        S.box((x, y, 0.055 + (h - 0.055) / 2), (w, d, h - 0.055), c, 0.006); S.box((x, y, 0.045), (w + 0.03, d + 0.03, 0.090), K._tint(c, 0.8), 0.008); S.box((x, y + 0.004, h + 0.020), (w + 0.05, d + 0.04, 0.045), c, 0.014)
        for k in range(3): S.box((x - 0.29 + 0.29 * k, y + d / 2 + 0.004, 0.26), (0.24, 0.014, 0.22), K._tint(c, 1.12), 0.006)
        S.box((x, y + d / 2 + 0.018, h - 0.030), (0.060, 0.010, 0.080), COL_BRASS, 0.004); S.lathe((x, y + d / 2 + 0.022, h - 0.045), [(0, 0), (0.010, 0), (0.008, 0.008), (0, 0.010)], COL_BRASS, 10, 'Y')
        for s in (-1, 1): S.tube([(x + s * (w / 2 + 0.004), y - 0.06, 0.32), (x + s * (w / 2 + 0.040), y - 0.05, 0.29), (x + s * (w / 2 + 0.040), y + 0.05, 0.29), (x + s * (w / 2 + 0.004), y + 0.06, 0.32)], 0.0085, COL_BRASS, 7)
    _turned("Cedar_Chest", chest)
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
    _turned("Sewing_Basket", sewing)
    def folded(S):
        x, y, z = 1.18, YS + 0.215, 0.4830
        for k, c in enumerate(((0.62, 0.66, 0.74, 1.0), (0.86, 0.78, 0.66, 1.0), (0.70, 0.46, 0.48, 1.0))): R.folded_shirt(S, x, y, z + 0.052 * k, 0.04 * (1 - k), c, w=0.36 - 0.015 * k, d=0.30, h=0.052, seed=40 + k, collar=False)
    _turned("Chest_Linens", folded)
    # the hook behind the door stays bare: a robe on it hung between the camera and the bed
    c, s = math.cos(math.radians(24.0)), math.sin(math.radians(24.0)); hx = -DOOR[2] / 2.0 + 0.024
    at = lambda u, v, z: (hx + u * c - v * s, 0.100 + u * s + v * c, z)
    def hook(S):
        S.box(at(0.42, 0.006, 1.700), (0.050, 0.010, 0.090), COL_BRASS, 0.003, math.radians(24.0)); S.tube([at(0.42, 0.008, 1.715), at(0.42, 0.045, 1.705), at(0.42, 0.060, 1.735)], 0.0075, COL_BRASS, 7)
    _part("Door_Hook", hook)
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
    for name, ratio in (("Hall_Coat_A", 0.6), ("Hall_Coat_B", 0.6)): R.slim(name, ratio)
    out = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
        "../../../assets/3d/locales/graciela_bedroom.glb"))
    print(f"\n[build_graciela_bedroom] exporting to {out}")
    export_glb(out)


if __name__ == "__main__":
    main()
