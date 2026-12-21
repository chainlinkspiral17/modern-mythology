# _props/views.py
# ════════════════════════════════════════════════════════════════
# WHAT IS OUTSIDE THE WINDOW (2026-10-07). Twenty-five rooms built
# their windows as panes on SOLID walls — nothing could be seen out of
# them, and a room with no outside is the claustrophobia the user keeps
# naming ("Backgrounds always felt small and claustrophobic"). A cut
# window needs a world past it; these lay one out beyond any wall.
#
#   make_view(prefix, side, wall_line, center, kind, ground_z=0.0, ...)
#
# side       'N' | 'S' | 'E' | 'W' — which wall the window is in (the
#            view runs AWAY from the room in that direction)
# wall_line  the wall's centre line (y for N/S, x for E/W)
# center     the window's centre along the wall
# kind       'front'  the street side of a planned-community house: lawn,
#                     walk, curb, street, the houses across with porch
#                     lights and mailboxes, a front-yard tree
#            'back'   the back yard: lawn, board fence, a tree, the
#                     neighbours' rooflines past the fence
#            'side'   the side yard: a strip of lawn, the neighbour's wall
#                     close, its window, a fence line
#            'street' a shop's street: walk, curb, two lanes, parked cars,
#                     the facades across, lamp posts
# ground_z   where the ground is relative to the room's floor (an upstairs
#            room: about -2.9)
# ════════════════════════════════════════════════════════════════
from .geometry import make_box, make_cyl, make_blob, make_taper_cyl, make_gable, make_wedge
import math
import os as _os
from . import pack_props as _PK

# (2026-12-20) PACK PROPS in the window views: the trees, the street lights
# and the parked cars are the POLY pack's when the packs are present
# (godot/tools/blender/packs/Houses, or MM_PACK_ROOT); without them every
# view builds exactly as before. Set USE_PACKS = False to opt out.
USE_PACKS = _os.path.isdir(_os.path.join(_PK.PACK_ROOT, "Houses"))
_PACK_TREES = ("A", "B", "C", "D")

GRASS = (0.38, 0.50, 0.28, 1.0)
CONCRETE = (0.62, 0.60, 0.56, 1.0)
ASPHALT = (0.30, 0.30, 0.32, 1.0)
WOOD = (0.58, 0.48, 0.36, 1.0)
HOUSE_COLS = ((0.86, 0.80, 0.70, 1.0), (0.80, 0.82, 0.78, 1.0), (0.88, 0.78, 0.66, 1.0), (0.76, 0.72, 0.66, 1.0))
ROOF = (0.36, 0.32, 0.28, 1.0)


class _Frame:
    """u along the wall from the window's centre, v outward from the wall
    line, z up — mapped to the world for the wall's side."""

    def __init__(self, side, wall_line, center, gz):
        self.side, self.w, self.c, self.gz = side.upper(), wall_line, center, gz

    def p(self, u, v, z):
        s = self.side
        if s == 'N':
            return (self.c + u, self.w + v, self.gz + z)
        if s == 'S':
            return (self.c - u, self.w - v, self.gz + z)
        if s == 'E':
            return (self.w + v, self.c - u, self.gz + z)
        return (self.w - v, self.c + u, self.gz + z)

    def sz(self, su, sv, sz):
        return (su, sv, sz) if self.side in ('N', 'S') else (sv, su, sz)


def _box(F, name, u, v, z, su, sv, sz, col):
    make_box(name, F.p(u, v, z), F.sz(su, sv, sz), col)


def _house(F, pre, u, v, w, d, h, col, door=True, porch_light=False, facing_room=True, garage=False):
    """The house across the street / over the fence (draft 2, 2026-10-20).

    The Deck: "interiors need more windows, as do exteriors" / "still in the
    too boxy phase". Draft 1 was a box under a flat slab with two dark
    windows — seen through the windows of 28 rooms. Now a pitched roof with
    its eaves out past the walls and a chimney through it, a full row of
    windows (trim, sill, a muntin cross; shutters on some houses; a warm
    pane here and there, a lamp or a curtain behind it), a little porch roof
    on two posts over the door. Same names (…_Wall, _Roof, _Window_k…)."""
    import zlib
    rnd = zlib.crc32(pre.encode()) & 0xffff
    _box(F, f"{pre}_Wall", u, v + d / 2.0, (h - 0.12) / 2.0, w, d, h + 0.12, col)
    rh = 1.9
    make_gable(f"{pre}_Roof", F.p(u, v + d / 2.0, h + rh / 2.0), F.sz(w + 0.9, d + 0.9, rh), ROOF,
               ridge_axis=('X' if F.side in ('N', 'S') else 'Y'))
    _box(F, f"{pre}_Roof_Fascia", u, v - 0.43, h - 0.02, w + 0.9, 0.06, 0.16, (0.90, 0.88, 0.82, 1.0))
    # the chimney through the back slope
    _box(F, f"{pre}_Chimney", u + w / 2.0 - 1.4, v + d * 0.70, h + rh * 0.55, 0.70, 0.60, rh * 1.3, (0.52, 0.34, 0.28, 1.0))
    face = v - 0.02
    trim = (0.92, 0.90, 0.84, 1.0)
    door_u = u + 0.4
    slots = [u - w / 2.0 + 1.3 + k * 2.1 for k in range(int((w - 2.0) / 2.1) + 1)]
    slots = [su for su in slots if not door or abs(su - door_u) > 1.25]
    gu = u + w / 2.0 - 1.4                  # (pass 421) the garage at the +u end of the front
    if garage:
        slots = [su for su in slots if abs(su - gu) > 1.95]
    shutters = (rnd % 3) == 0
    shutter_col = ((0.20, 0.30, 0.26, 1.0), (0.30, 0.18, 0.16, 1.0), (0.18, 0.22, 0.32, 1.0))[rnd % 3]
    for k, su in enumerate(slots):
        warm = ((rnd >> k) & 3) == 0
        pane = (0.72, 0.60, 0.42, 1.0) if warm else (0.28, 0.32, 0.36, 1.0)
        _box(F, f"{pre}_Window_{k}_Trim", su, face - 0.005, 1.55, 1.40, 0.05, 1.30, trim)
        _box(F, f"{pre}_Window_{k}", su, face - 0.03, 1.55, 1.20, 0.04, 1.10, pane)
        _box(F, f"{pre}_Window_{k}_MuntinV", su, face - 0.055, 1.55, 0.04, 0.01, 1.10, trim)
        _box(F, f"{pre}_Window_{k}_MuntinH", su, face - 0.055, 1.55, 1.20, 0.01, 0.04, trim)
        _box(F, f"{pre}_Window_{k}_Sill", su, face - 0.07, 0.88, 1.56, 0.12, 0.06, trim)
        if shutters:
            for sg in (-1, 1):
                _box(F, f"{pre}_Window_{k}_Shutter_{sg:+d}", su + sg * 0.92, face - 0.03, 1.55, 0.40, 0.04, 1.30, shutter_col)
    if door:
        _box(F, f"{pre}_Door", door_u, face - 0.01, 1.05, 0.95, 0.04, 2.10, (0.42, 0.30, 0.22, 1.0))
        _box(F, f"{pre}_Door_Trim", door_u, face, 1.10, 1.15, 0.03, 2.25, trim)
        _box(F, f"{pre}_Stoop", door_u, v - 0.60, 0.07, 1.6, 1.2, 0.14, CONCRETE)
        # a little porch roof on two posts over the stoop
        _box(F, f"{pre}_Porch_Roof", door_u, v - 0.62, 2.48, 1.9, 1.30, 0.10, ROOF)
        for sg in (-1, 1):
            make_cyl(f"{pre}_Porch_Post_{sg:+d}", F.p(door_u + sg * 0.80, v - 1.12, 1.29), 0.05, 2.30, trim, segments=8)
    if garage:
        # an attached garage's door, its header and four panel courses (pass
        # 421: the houses across had no garage and no drive)
        gcol = (0.86, 0.84, 0.80, 1.0)
        _box(F, f"{pre}_Garage_Header", gu, face - 0.01, 2.34, 2.60, 0.05, 0.14, trim)   # under the porch roof's edge (2.43)
        _box(F, f"{pre}_Garage_Door", gu, face - 0.02, 1.12, 2.40, 0.04, 2.24, gcol)
        for gi in range(4):
            _box(F, f"{pre}_Garage_Panel_{gi}", gu, face - 0.045, 0.34 + gi * 0.54, 2.24, 0.01, 0.40,
                 (0.78, 0.76, 0.72, 1.0))
    if porch_light:
        # (pass 475) the lamp HANGS from its bracket: the bracket's arm runs
        # 10 cm out from the wall and the lamp's top meets it (the lamp hung
        # 3 cm under a 4 cm stub — support_audit, once "Porch" stopped
        # counting as a porch floor)
        # (the wall's front is v; `face` is 2 cm proud of it, where the trims sit)
        _box(F, f"{pre}_Porch_Light_Bracket", u + 1.05, v - 0.05, 2.22, 0.05, 0.10, 0.06, (0.20, 0.20, 0.22, 1.0))
        make_cyl(f"{pre}_Porch_Light", F.p(u + 1.05, v - 0.07, 2.13), 0.06, 0.12, (0.98, 0.86, 0.56, 1.0), segments=8)


def _pack_light(F, name, u, v, h, desat=0.6, tint=(0.9, 0.9, 0.92)):
    """A TownCity road light, its pole at (u, v) and its arm out over the street (+v).
    Draft 2 (2026-12-20): 596 triangles where the Houses street light was 2,212.
    The model's arm runs toward its -Y and its box centre sits 0.315 of its height
    out along the arm from the pole, so `at` is moved out by that much."""
    if not _os.path.isdir(_os.path.join(_PK.PACK_ROOT, "TownCity")):
        _PK.pack_prop(name, "Houses/Models/Street/SM_street_light.gltf", at=F.p(u, v, 0.0),
                      height=h, desat=desat, tint=tint)
        return
    ox, oy, _ = F.p(u, v, 0.0)
    dx, dy, _ = F.p(u, v + 1.0, 0.0)
    dx, dy = dx - ox, dy - oy
    yaw = math.degrees(math.atan2(dx, -dy))
    k = 0.315 * h
    _PK.pack_prop(name, "TownCity/Prefabs/RoadLight_01_A.tscn", at=(ox + dx * k, oy + dy * k, F.gz),
                  height=h, yaw=yaw, desat=desat, tint=tint)


def _tree(F, pre, u, v, h=4.5, r=1.6, col=(0.30, 0.44, 0.24, 1.0), seed=0):
    if USE_PACKS:
        # the pack's low-poly tree, its leaves pulled toward this view's green, sized to
        # the canopy it stands in for (draft 2: at full height its crown ran into the
        # cars in the drives beside it)
        # (greyed first so an autumn variant comes out green too)
        g = (col[0] / 0.30, col[1] / 0.44, col[2] / 0.24)
        _PK.pack_prop(f"{pre}_Pack", f"Houses/Models/Street/SM_Tree_01_{_PACK_TREES[seed % 4]}.gltf",
                      at=F.p(u, v, 0.0), size=(2.2 * r, 2.2 * r, h * 1.1), yaw=(seed * 67) % 360,
                      tint=(0.62 * g[0], 1.05 * g[1], 0.50 * g[2]), desat=0.7)
        return
    make_taper_cyl(f"{pre}_Trunk", F.p(u, v, h * 0.35 - 0.06), 0.16, 0.10, h * 0.7 + 0.12, (0.40, 0.32, 0.24, 1.0), segments=8)
    make_blob(f"{pre}_Canopy", F.p(u, v, h * 0.75), r, col, noise=0.24, seed=seed, squash=0.8)


def _curb_run(F, name, v, sv, z0, top, span, gaps, col, lip):
    """The near curb of a view, with a curb cut at each driveway mouth
    (pass 421: it ran on across the house's own drive); `lip` is the cut's
    top, 2 cm over the street."""
    from .streets import cut_pieces
    # +u is world +x (N), -x (S), -y (E), +y (W): the wedge's high end in world terms
    hi_minus = {"N": "-X", "S": "+X", "E": "+Y", "W": "-Y"}[F.side]
    hi_plus = {"N": "+X", "S": "-X", "E": "-Y", "W": "+Y"}[F.side]
    named = False
    for k, (kind, s, e) in enumerate(cut_pieces(-span / 2.0, span / 2.0, gaps)):
        um, su = (s + e) / 2.0, e - s
        nm = name if (kind == "full" and not named) else f"{name}_{k}"
        named = named or kind == "full"
        if kind == "full":
            _box(F, nm, um, v, (z0 + top) / 2.0, su, sv, top - z0, col)
        elif kind == "lip":
            _box(F, nm, um, v, (z0 + lip) / 2.0, su, sv, lip - z0, col)
        else:
            _box(F, nm + "_Base", um, v, (z0 + lip) / 2.0, su, sv, lip - z0, col)
            make_wedge(nm, F.p(um, v, (lip + top) / 2.0), F.sz(su, sv, top - lip), col,
                       high_end=hi_minus if kind == "down" else hi_plus)


def _mouths(drives):
    """drives: u of a driveway's centre (a house drive, 3.5 m with its
    flare), or (u, half-width) for a lot's entrance."""
    out = []
    for d in drives:
        u, hw = (d if isinstance(d, (tuple, list)) else (d, 1.75))
        out.append((u - hw, u + hw))
    return out


def make_view(prefix, side, wall_line, center, kind="back", ground_z=0.0, span=24.0, seed=0, logo_mailbox=False,
              drives=(), parked=(-4.0, 5.0)):
    """drives (kind 'front' / 'street'): where the near curb is cut — u of
    each driveway's centre, or (u, half-width) for a lot's entrance (the
    drive itself is the builder's: a house's runs to the walk's back edge
    at v 8.3)."""
    F = _Frame(side, wall_line, center, ground_z)
    gz = -0.03
    if kind == "front":
        _box(F, f"{prefix}_Ground_Lawn", 0.0, 4.3, gz, span, 8.0, 0.05, GRASS)
        _box(F, f"{prefix}_Ground_Walk", 0.0, 8.9, gz + 0.01, span, 1.2, 0.05, CONCRETE)
        if drives:
            _curb_run(F, f"{prefix}_Ground_Curb", 9.6, 0.15, gz + 0.04 - 0.06, gz + 0.04 + 0.06, span,
                      _mouths(drives), (0.56, 0.54, 0.50, 1.0), gz + 0.025 + 0.02)
        else:
            _box(F, f"{prefix}_Ground_Curb", 0.0, 9.6, gz + 0.04, span, 0.15, 0.12, (0.56, 0.54, 0.50, 1.0))
        _box(F, f"{prefix}_Ground_Street", 0.0, 13.2, gz, span, 7.0, 0.05, ASPHALT)
        # (pass 421) each house across has its garage and its drive, out to
        # the far walk; the far curb is cut at each (it ran unbroken past
        # houses that had no way to park)
        across = (-9.0, 0.5, 10.0)
        garages = [du + 8.0 / 2.0 - 1.4 for du in across]
        _curb_run(F, f"{prefix}_Ground_Curb_Far", 16.8, 0.15, gz + 0.04 - 0.06, gz + 0.04 + 0.06, span,
                  [(gu - 1.75, gu + 1.75) for gu in garages], (0.56, 0.54, 0.50, 1.0), gz + 0.025 + 0.02)
        _box(F, f"{prefix}_Ground_Walk_Far", 0.0, 17.5, gz + 0.01, span, 1.2, 0.05, CONCRETE)
        _box(F, f"{prefix}_Ground_Lawn_Far", 0.0, 22.0, gz, span, 7.8, 0.05, GRASS)
        for k, du in enumerate(across):
            _house(F, f"{prefix}_House_{k}", du, 24.0, 8.0, 7.0, 3.4, HOUSE_COLS[(k + seed) % 4], porch_light=True, garage=True)
            gu = garages[k]
            a0, a1 = max(gu - 1.4, -span / 2.0), min(gu + 1.4, span / 2.0)     # the drive, within the street's run
            if a1 - a0 > 0.5:
                _box(F, f"{prefix}_House_{k}_Driveway", (a0 + a1) / 2.0, (18.1 + 24.0) / 2.0, gz + 0.015, a1 - a0, 24.0 - 18.1, 0.03, CONCRETE)
            mu = gu - 1.9                         # the mailbox beside the drive's mouth (it stood where the drive goes)
            make_cyl(f"{prefix}_House_{k}_Mailbox_Post", F.p(mu, 18.3, 0.55), 0.05, 1.10, (0.30, 0.30, 0.32, 1.0), segments=6)
            _box(F, f"{prefix}_House_{k}_Mailbox", mu, 18.3, 1.18, 0.48, 0.22, 0.24, (0.20, 0.20, 0.22, 1.0))
            if logo_mailbox:
                _box(F, f"{prefix}_House_{k}_Mailbox_Logo", mu, 18.18, 1.18, 0.20, 0.004, 0.08, (0.16, 0.32, 0.56, 1.0))
        _tree(F, f"{prefix}_Front_Tree", -4.5, 4.5, h=5.0, r=1.8, seed=seed)
        for k, du in enumerate((-2.0, 2.5)):
            make_cyl(f"{prefix}_Sprinkler_{k}", F.p(du, 3.0, 0.03), 0.03, 0.07, (0.30, 0.32, 0.30, 1.0), segments=6)
        for k, du in enumerate((-7.0, 7.0)):
            if USE_PACKS:
                _pack_light(F, f"{prefix}_Street_Light_{k}", du, 9.9, 6.0, desat=0.6, tint=(0.9, 0.9, 0.92))
                continue
            make_cyl(f"{prefix}_Street_Light_{k}_Pole", F.p(du, 9.9, 3.0), 0.08, 6.0, (0.50, 0.50, 0.52, 1.0), segments=6)
            _box(F, f"{prefix}_Street_Light_{k}_Head", du, 10.4, 5.95, 0.30, 1.0, 0.14, (0.40, 0.40, 0.42, 1.0))
    elif kind == "back":
        _box(F, f"{prefix}_Ground_Lawn", 0.0, 4.0, gz, span, 8.0, 0.05, GRASS)
        _box(F, f"{prefix}_Ground_Patio", 0.0, 1.4, gz + 0.02, 4.0, 2.4, 0.05, CONCRETE)
        fv = 7.5
        _box(F, f"{prefix}_Fence_Boards", 0.0, fv, 0.85, span, 0.04, 1.80, WOOD)
        n = int(span / 2.4)
        for k in range(n + 1):
            _box(F, f"{prefix}_Fence_Post_{k}", -span / 2.0 + k * span / n, fv - 0.05, 0.92, 0.10, 0.10, 1.94, (0.50, 0.42, 0.32, 1.0))
        _tree(F, f"{prefix}_Tree", -3.0, 4.6, h=5.5, r=2.0, seed=seed)
        _box(F, f"{prefix}_Ground_Beyond", 0.0, fv + 8.0, gz, span * 2, 16.0, 0.05, GRASS)
        for k, du in enumerate((-8.0, 4.0)):
            _house(F, f"{prefix}_Neighbor_{k}", du, fv + 4.0, 9.0, 7.0, 3.2, HOUSE_COLS[(k + seed + 1) % 4], door=False)
        _tree(F, f"{prefix}_Tree_Far", 9.0, fv + 2.2, h=6.5, r=2.4, col=(0.26, 0.40, 0.22, 1.0), seed=seed + 3)
    elif kind == "side":
        _box(F, f"{prefix}_Ground_Lawn", 0.0, 2.2, gz, span, 4.4, 0.05, GRASS)
        _box(F, f"{prefix}_Fence_Boards", 6.0, 2.2, 0.85, 0.04, 4.0, 1.80, WOOD)
        _house(F, f"{prefix}_Neighbor", 0.0, 4.4, 12.0, 8.0, 3.2, HOUSE_COLS[(seed + 2) % 4], door=False)
        _box(F, f"{prefix}_Ground_AC_Pad", -3.0, 3.8, gz + 0.03, 1.0, 0.8, 0.06, CONCRETE)
        _box(F, f"{prefix}_AC_Unit", -3.0, 3.8, 0.38, 0.80, 0.70, 0.70, (0.66, 0.66, 0.64, 1.0))
    else:   # street
        _box(F, f"{prefix}_Ground_Walk", 0.0, 1.2, gz + 0.01, span, 2.4, 0.05, CONCRETE)
        if drives:     # a lot's entrances onto the street (pass 421)
            _curb_run(F, f"{prefix}_Ground_Curb", 2.45, 0.15, gz + 0.04 - 0.06, gz + 0.04 + 0.06, span,
                      _mouths(drives), (0.56, 0.54, 0.50, 1.0), gz + 0.025 + 0.02)
        else:
            _box(F, f"{prefix}_Ground_Curb", 0.0, 2.45, gz + 0.04, span, 0.15, 0.12, (0.56, 0.54, 0.50, 1.0))
        _box(F, f"{prefix}_Ground_Street", 0.0, 6.5, gz, span, 8.0, 0.05, ASPHALT)
        for k in range(int(span / 6)):
            _box(F, f"{prefix}_Ground_Street_Dash_{k}", -span / 2.0 + 3.0 + k * 6.0, 6.5, gz + 0.03, 2.0, 0.12, 0.005, (0.92, 0.88, 0.70, 1.0))
        _box(F, f"{prefix}_Ground_Walk_Far", 0.0, 11.7, gz + 0.01, span, 2.4, 0.05, CONCRETE)
        for k, du in enumerate((-8.0, 0.0, 8.0)):
            col = HOUSE_COLS[(k + seed) % 4]
            _box(F, f"{prefix}_Facade_{k}", du, 15.0, 2.4, 7.8, 4.0, 4.8, col)
            _box(F, f"{prefix}_Facade_{k}_Glass", du, 12.98, 1.5, 5.0, 0.04, 1.8, (0.26, 0.32, 0.36, 1.0))
            _box(F, f"{prefix}_Facade_{k}_Sign", du, 12.96, 3.6, 4.0, 0.06, 0.6, ((0.70, 0.20, 0.16, 1.0), (0.20, 0.36, 0.56, 1.0), (0.86, 0.66, 0.24, 1.0))[(k + seed) % 3])
        # parked (kind 'street', pass 425): u of the two parked cars' centres —
        # Lena's street opens the space under her window for Finn's truck
        for k, du in enumerate(parked):
            if USE_PACKS:
                # the pack's cars run along their Y: turn them along the kerb (u)
                carcol = ((1.0, 1.0, 1.0), (1.0, 0.55, 0.5))[k % 2]
                _PK.pack_prop(f"{prefix}_Parked_Car_{k}", f"Houses/Prefabs/Vehicles/SM_car_0{1 + (k + seed) % 5}.tscn",
                              at=F.p(du, 3.6, 0.0), height=1.45, yaw=(90.0 if F.side in ('N', 'S') else 0.0),
                              tint=carcol, desat=0.0)
                continue
            _box(F, f"{prefix}_Parked_Car_{k}_Body", du, 3.6, 0.62, 4.2, 1.7, 0.60, ((0.62, 0.64, 0.66, 1.0), (0.40, 0.18, 0.16, 1.0))[k])
            _box(F, f"{prefix}_Parked_Car_{k}_Cabin", du - 0.2, 3.6, 1.12, 2.2, 1.5, 0.42, (0.24, 0.28, 0.30, 1.0))
            for e, (wu, wv) in enumerate(((-1.4, -0.86), (1.4, -0.86), (-1.4, 0.86), (1.4, 0.86))):
                make_cyl(f"{prefix}_Parked_Car_{k}_Wheel_{e}", F.p(du + wu, 3.6 + wv, 0.31), 0.31, 0.22, (0.14, 0.14, 0.15, 1.0),
                         axis=('Y' if F.side in ('N', 'S') else 'X'), segments=10)
        for k, du in enumerate((-6.0, 6.0)):
            if USE_PACKS:
                _pack_light(F, f"{prefix}_Lamp_Post_{k}", du, 2.2, 5.4, desat=0.6, tint=(0.55, 0.55, 0.58))
                continue
            make_cyl(f"{prefix}_Lamp_Post_{k}", F.p(du, 2.2, 2.6), 0.08, 5.2, (0.30, 0.30, 0.32, 1.0), segments=6)
            _box(F, f"{prefix}_Lamp_Post_{k}_Head", du, 2.2, 5.25, 0.40, 0.40, 0.20, (0.30, 0.30, 0.32, 1.0))
    # (pack props draft 5, 2026-12-20) THE NEXT STREET past the view: a row of
    # POLY yard trees behind whatever closes it (the houses across, the
    # neighbours past the fence, the side neighbour's roof, and (draft 6) the
    # shop facades across a street), so the window shows crowns over the
    # rooflines instead of the sky meeting the roofs.
    # 310 triangles a tree, one every 8 m of the view's run.
    if USE_PACKS and kind in ("front", "back", "side", "street"):
        _next_street(F, prefix, kind, span, seed)


_NEXT_V = {"front": 34.0, "back": 21.5, "side": 17.0, "street": 25.0}


def _next_street(F, prefix, kind, span, seed):
    from .midground import make_midground
    v = _NEXT_V[kind]
    a, b = F.p(-span / 2.0, v, 0.0), F.p(span / 2.0, v, 0.0)
    make_midground(f"{prefix}_Next", (a[0], a[1]), (b[0], b[1]), face=0.0, kind="yards", step=8.0,
                   seed=seed + 5, z=a[2] - 0.03, depth=0.0, trees_per=1, tree_h=(7.5, 10.5),
                   green=(0.26, 0.38, 0.22))
