# _props/structure.py
# ════════════════════════════════════════════════════════════════
# Shell pieces every interior locale needs — walls, floors,
# ceilings, baseboards, crown molding, mullioned windows, door
# hinges. Callers compose these into footprints; library doesn't
# enforce a floorplan.
# ════════════════════════════════════════════════════════════════
from . import palette as P
from .geometry import make_box, make_cyl


def make_floor(prefix, anchor, *, size_x, size_y, palette=None, style="grid", plank_w=0.16, plank_axis=None):
    """Rectangular floor pad. style "grid" (the default): N-S plank seams
    + E-W tile seams every 1 m — sheet vinyl, VCT, big tile. style "plank"
    (2026-10-24, pass 167 — the Chau house lesson: at room scale the 1 m
    grid reads as large tile, so every wood floor in the project read as
    terracotta): board seams every `plank_w` across the run, two staggered
    end seams per board row, no cross grid. Boards run along `plank_axis`
    ('X' / 'Y'), by default along the pad's longer side."""
    palette = palette or {}
    vinyl = palette.get("vinyl", P.FLOOR_VINYL)
    seam = palette.get("seam", P.FLOOR_SEAM)
    cx, cy, base_z = anchor
    make_box(f"{prefix}_Slab", (cx, cy, base_z - 0.05),
             (size_x, size_y, 0.10), vinyl)
    if style == "plank":
        # (the seams carry the _Stock_ marker: export_glb's join_stock folds
        # them into one mesh per floor — ~100 boxes a floor cost the cabin
        # 9,500 draw calls under its shadowed lights as separate meshes)
        along_x = (plank_axis or ('X' if size_x >= size_y else 'Y')).upper() == 'X'
        across, run = (size_y, size_x) if along_x else (size_x, size_y)
        c_lo = (cy - size_y / 2.0) if along_x else (cx - size_x / 2.0)
        r_lo = (cx - size_x / 2.0) if along_x else (cy - size_y / 2.0)
        n = int(across / plank_w)
        for i in range(1, n):
            v = c_lo + i * plank_w
            if along_x:
                make_box(f"{prefix}_Stock_SeamP_{i}", (cx, v, base_z + 0.005), (size_x, 0.012, 0.001), seam)
            else:
                make_box(f"{prefix}_Stock_SeamP_{i}", (v, cy, base_z + 0.005), (0.012, size_y, 0.001), seam)
            if run > 2.2:
                for j in range(2):
                    u = r_lo + 0.9 + ((i * 0.7 + j * run / 2.0) % (run - 1.8))
                    vm = v - plank_w / 2.0
                    if along_x:
                        make_box(f"{prefix}_Stock_SeamE_{i}_{j}", (u, vm, base_z + 0.005), (0.012, plank_w - 0.012, 0.001), seam)
                    else:
                        make_box(f"{prefix}_Stock_SeamE_{i}_{j}", (vm, u, base_z + 0.005), (plank_w - 0.012, 0.012, 0.001), seam)
        return
    # N-S plank seams
    # (pass 475) only the seams that fall ON the floor: the loops ran one
    # metre past each end (a 13 m floor drew seams at +-7 m, hanging off its
    # edges — support_audit, link_house's upstairs hall)
    n_x = int(size_x)
    for i in range(-n_x // 2, n_x // 2 + 1):
        if abs(i) >= size_x / 2.0 - 0.01:
            continue
        make_box(f"{prefix}_SeamX_{i}",
                 (cx + i, cy, base_z + 0.005),
                 (0.02, size_y, 0.001), seam)
    # E-W tile seams
    n_y = int(size_y)
    for j in range(int(cy - size_y / 2), int(cy + size_y / 2) + 1):
        if not (cy - size_y / 2.0 + 0.01 < j < cy + size_y / 2.0 - 0.01):
            continue
        make_box(f"{prefix}_SeamY_{j}",
                 (cx, j, base_z + 0.005),
                 (size_x, 0.02, 0.001), seam)


def make_wall(prefix, anchor, *, length, height=3.0, thickness=0.20,
              axis='Y', palette=None, with_baseboard=True,
              baseboard_face_sign=-1):
    """Single straight wall. axis='Y' (runs N-S) or 'X' (runs E-W).
    For Y walls, baseboard_face_sign=+1 puts baseboard on +X (east)
    side; -1 puts it on -X (west) side. For X walls, +1/-1 flip
    along Y — i.e. the sign points from the wall INTO THE ROOM.

    2026-09-23: the baseboard was 6 cm thick centred 6 cm off the wall's
    centre line — wholly inside any 20 cm wall, on either side. 398
    baseboards in 79 rooms had never been visible. It sits ON the face
    now, 1.2 cm proud (under the overlap gate's 1.5 cm abutment
    tolerance, so furniture set against a wall still reads as flush)."""
    b_off = thickness / 2.0 + 0.006
    palette = palette or {}
    wall_col = palette.get("wall", P.WALL_CREAM)
    base_col = palette.get("baseboard", P.WALL_BASEBOARD)
    cx, cy, _ = anchor
    if axis == 'Y':
        make_box(f"{prefix}", (cx, cy, height / 2.0),
                 (thickness, length, height), wall_col)
        if with_baseboard:
            make_box(f"{prefix}_Base",
                     (cx + baseboard_face_sign * b_off, cy, 0.08),
                     (0.012, length, 0.16), base_col)
    else:
        make_box(f"{prefix}", (cx, cy, height / 2.0),
                 (length, thickness, height), wall_col)
        if with_baseboard:
            make_box(f"{prefix}_Base",
                     (cx, cy + baseboard_face_sign * b_off, 0.08),
                     (length, 0.012, 0.16), base_col)


def make_frame_ring(prefix, center, size, color, *, bar=0.06, depth=0.10, trim=None):
    """A window frame as a RING — head, sill and two jambs — from the
    (center, size) of the solid slab a builder used to lay (2026-10-07).
    Twenty windows' "frames" were one thin board the size of the
    opening, standing in the glass's plane: through the cut wall the
    player saw the board. Same plane, same outer size, the middle open."""
    cx, cy, cz = center
    sx, sy, sz = size
    thin_x = sx <= sy                 # the frame lies in an E/W wall
    # a frame has DEPTH: the slab's glass leaned on it a few cm off its
    # plane; a ring as thin as the board left every pane floating
    if thin_x:
        sx = max(sx, depth)
    else:
        sy = max(sy, depth)
    along = sy if thin_x else sx
    for nm, dz in (("Head", sz / 2.0 - bar / 2.0), ("Sill", -sz / 2.0 + bar / 2.0)):
        make_box(f"{prefix}_{nm}", (cx, cy, cz + dz), (sx, sy, bar), color)
    for nm, sgn in (("JambA", -1), ("JambB", 1)):
        off = sgn * (along / 2.0 - bar / 2.0)
        if thin_x:
            make_box(f"{prefix}_{nm}", (cx, cy + off, cz), (sx, bar, sz - 2 * bar), color)
        else:
            make_box(f"{prefix}_{nm}", (cx + off, cy, cz), (bar, sy, sz - 2 * bar), color)
    if trim:
        _frame_ring_trim(prefix, (cx, cy, cz), along, sz, thin_x, sx if thin_x else sy, bar, trim, color)
        # ring + trim as ONE mesh: nine boards a window would be nine draw calls
        # per light (the cabin sits at its perf cap)
        from .geometry import join_prefix
        join_prefix(prefix)


def _frame_ring_trim(prefix, c, along, tall, thin_x, deep, bar, trim, color):
    """(2026-12-20) The finish a ring window lacked: a STOOL (the inside sill
    ledge) at the glass's foot, proud of the frame, with horns past the
    casing; CASING boards flat on the wall round the ring, the legs standing
    on the stool and running into the head; an APRON under the stool. The
    Machine, of the cabin: "Window sills or bottom of frame don't look
    complete." `trim` = {"room_dir": +1/-1 along the wall's thickness axis,
    "face": the wall's room face on that axis (or "face_off", the same from
    the ring's centre), "color": optional,
    "stool_out": how far the stool runs past the ring, default 0.05}."""
    cx, cy, cz = c
    rd = 1 if trim.get("room_dir", 1) > 0 else -1
    # "face_off": the face relative to the ring's centre — use it inside a
    # builder's coordinate shift (the cabin's _shift moves the ring's centre,
    # not a number in a dict: an absolute face put the bed window's casing 1 m
    # into the room)
    if "face_off" in trim:
        face = (cx if thin_x else cy) + float(trim["face_off"])
    else:
        face = float(trim["face"])
    col = trim.get("color", color)
    cw, ct = 0.085, 0.022
    ring_room = (cx if thin_x else cy) + rd * deep / 2.0     # the ring's room-side face
    bot = cz - tall / 2.0
    stool_top = bot + bar
    half = along / 2.0

    def at(a_off, t, z):        # a_off along the wall, t on the thickness axis
        return (t, cy + a_off, z) if thin_x else (cx + a_off, t, z)

    def sz(a, t, z):
        return (t, a, z) if thin_x else (a, t, z)

    # the stool: 3.2 cm board, from 2 cm inside the wall face to 5 cm past the ring
    t0, t1 = face - rd * 0.02, ring_room + rd * float(trim.get("stool_out", 0.05))
    make_box(f"{prefix}_Stool", at(0.0, (t0 + t1) / 2.0, stool_top - 0.016),
             sz(along + 2.0 * cw + 0.08, abs(t1 - t0), 0.032), col)
    # casing legs on the wall face, from the stool up into the head
    leg_lo, leg_hi = stool_top, cz + tall / 2.0 + cw
    for sgn in (-1, 1):
        make_box(f"{prefix}_Casing_{'A' if sgn < 0 else 'B'}", at(sgn * (half + cw / 2.0), face + rd * ct / 2.0, (leg_lo + leg_hi) / 2.0),
                 sz(cw, ct, leg_hi - leg_lo), col)
    make_box(f"{prefix}_Casing_Head", at(0.0, face + rd * (ct + 0.006) / 2.0, cz + tall / 2.0 + (cw + 0.03) / 2.0 - 0.005),
             sz(along + 2.0 * cw + 0.04, ct + 0.006, cw + 0.03), col)
    # the apron under the stool, as wide as the casing
    make_box(f"{prefix}_Apron", at(0.0, face + rd * ct / 2.0, stool_top - 0.032 - 0.045),
             sz(along + 2.0 * cw, ct, 0.09), col)


def make_wall_with_openings(prefix, anchor, *, length, openings, height=3.0, thickness=0.20,
                            axis='Y', palette=None, baseboard_face_sign=-1, base_z=0.0):
    """make_wall with HOLES in it (2026-10-03). `openings` is a list of
    (centre_along, z_centre, width, opening_height) — centre_along is the
    opening's centre on the wall's axis (x for an X wall, y for a Y wall).
    Builds piers between the openings, a spandrel under each (with its
    baseboard) and a lintel over each. A window built with make_window on
    a wall that is not cut is a pane on a wall: nothing beyond it can be
    seen (every window in every apartment was that until Montreal's
    drainpipe insert looked straight into Wall_N).

    base_z (2026-10-21): the floor the wall stands on, for rooms stacked
    above z 0 (the Cedar Tower's floors at 5, 10, 15); the openings'
    z_centre is measured from it."""
    palette = palette or {}
    wall_col = palette.get("wall", P.WALL_CREAM)
    base_col = palette.get("baseboard", P.WALL_BASEBOARD)
    cx, cy, _ = anchor
    along0 = (cy if axis == 'Y' else cx) - length / 2.0
    cuts = sorted(openings, key=lambda o: o[0])
    def seg(name, a0, a1, z0, z1, base):
        if a1 - a0 <= 0.005 or z1 - z0 <= 0.005:
            return
        mid, ln, zc, h = (a0 + a1) / 2.0, a1 - a0, base_z + (z0 + z1) / 2.0, z1 - z0
        if axis == 'Y':
            make_box(name, (cx, mid, zc), (thickness, ln, h), wall_col)
            if base and z0 < 0.01:
                make_box(f"{name}_Base", (cx + baseboard_face_sign * (thickness / 2.0 + 0.006), mid, base_z + 0.08), (0.012, ln, 0.16), base_col)
        else:
            make_box(name, (mid, cy, zc), (ln, thickness, h), wall_col)
            if base and z0 < 0.01:
                make_box(f"{name}_Base", (mid, cy + baseboard_face_sign * (thickness / 2.0 + 0.006), base_z + 0.08), (ln, 0.012, 0.16), base_col)
    cursor = along0
    for i, (oc, oz, ow, oh) in enumerate(cuts):
        a0, a1 = oc - ow / 2.0, oc + ow / 2.0
        seg(f"{prefix}_Pier_{i}", cursor, a0, 0.0, height, True)
        seg(f"{prefix}_Spandrel_{i}", a0, a1, 0.0, oz - oh / 2.0, True)
        seg(f"{prefix}_Lintel_{i}", a0, a1, oz + oh / 2.0, height, False)
        cursor = a1
    seg(f"{prefix}_Pier_{len(cuts)}", cursor, along0 + length, 0.0, height, True)


def make_ceiling(prefix, anchor, *, size_x, size_y, palette=None,
                 with_grid=True, with_stains=True):
    """Drop-tile ceiling with grid + occasional water stains."""
    palette = palette or {}
    tile = palette.get("tile", P.CEILING_TILE)
    grid = palette.get("grid", P.CEILING_GRID)
    stain = palette.get("stain", P.CEILING_STAIN)
    cx, cy, ceil_z = anchor
    make_box(f"{prefix}_Plane", (cx, cy, ceil_z + 0.05),
             (size_x, size_y, 0.10), tile)
    # Grid + stains hang BELOW the slab's underside (z-fight fix
    # 2026-08-09: they used to sit INSIDE the slab volume, near-
    # coplanar with its bottom face — "flickering geometry in the
    # roof" at glancing angles, in every interior using this).
    # (2026-10-30) The T-bars sit ~1 cm proud, 4 mm thick, just under the stains (they hung 16 mm
    # down in a tan far darker than the tile): the edge pass outlined every
    # bar and a drop ceiling read as a cage of beams (the pharmacy, the
    # editing suite). Still clear of the slab's face, so no z-fight.
    if with_grid:
        # (2026-11-09) the grid is known to the fixtures hung from it: they
        # snap into its tiles (safety.on_ceiling_grid). Imported here, at call
        # time — the audit's recorder swaps the module in after this one loads.
        from . import safety as _safety
        _safety.register_ceiling_grid(cx - size_x / 2, cx + size_x / 2, cy - size_y / 2, cy + size_y / 2, ceil_z)
        for i in range(int(cx - size_x / 2), int(cx + size_x / 2) + 1):
            make_box(f"{prefix}_GridX_{i}", (i, cy, ceil_z - 0.0075),
                     (0.03, size_y, 0.004), grid)
        for j in range(int(cy - size_y / 2), int(cy + size_y / 2) + 1):
            make_box(f"{prefix}_GridY_{j}", (cx, j, ceil_z - 0.0075),
                     (size_x, 0.03, 0.004), grid)
    # Water stains (2026-09-24, the user: "furniture on ceilings"): they
    # were three SOLID 0.8 m squares in a dark tan, at fixed metre
    # offsets from the centre (so in small rooms they hit the walls) —
    # under a warm key they read as boards stuck to the ceiling. Now a
    # faint tint of the tile, an irregular blotch of three overlapping
    # pieces, placed at fractions of the ceiling so it stays inside it,
    # and none on a ceiling under 2.5 m across.
    if with_stains and min(size_x, size_y) >= 2.5:
        tint = tuple(tile[k] * 0.72 + stain[k] * 0.28 for k in range(3)) + (1.0,)
        for si, (fx, fy, r) in enumerate(((-0.26, -0.20, 0.34), (0.22, 0.28, 0.26))):
            sx, sy = cx + fx * size_x, cy + fy * size_y
            for pi, (ox, oy, k) in enumerate(((0.0, 0.0, 1.0), (0.14, 0.06, 0.62), (-0.08, 0.12, 0.48))):
                make_box(f"{prefix}_Stain_{si}_{pi}",
                         (sx + ox * r * 2.0, sy + oy * r * 2.0, ceil_z - 0.003 - 0.0005 * pi),
                         (r * k, r * k * 0.8, 0.002), tint)


def make_crown_molding(prefix, *, wall_x, wall_y, length, axis,
                       ceil_z, palette=None):
    """Half-round molding strip along a wall-ceiling junction.
    axis='Y' (E/W wall, runs N-S) or 'X' (N/S wall, runs E-W)."""
    palette = palette or {}
    col = palette.get("wood", P.CROWN_MOLD)
    seg_count = max(1, int(round(length / 1.0)))
    seg_len = length / seg_count
    for s in range(seg_count):
        if axis == 'Y':
            sy = wall_y - length / 2.0 + (s + 0.5) * seg_len
            make_cyl(f"{prefix}_{s}", (wall_x, sy, ceil_z - 0.06),
                     0.04, seg_len, col, axis='Y', segments=6)
        else:
            sx = wall_x - length / 2.0 + (s + 0.5) * seg_len
            make_cyl(f"{prefix}_{s}", (sx, wall_y, ceil_z - 0.06),
                     0.04, seg_len, col, axis='X', segments=6)


def make_window(prefix, anchor, *, width=2.60, height=1.50,
                cross_mullion=True, palette=None, axis='X', room_dir=-1,
                see_through=False, trim=True, warm_pane=True):
    """Mullioned multi-pane glass window.

    axis='X' (default): the window lies in a NORTH or SOUTH wall and
    spans X — anchor=(wall_x_center, wall_face_y, center_z).
    axis='Y': it lies in an EAST or WEST wall and spans Y —
    anchor=(wall_face_x, wall_y_center, center_z).

    The Y form was added 2026-08-12: five locales already placed
    windows on east/west walls, where the X-spanning build laid the
    glass ACROSS the room and 0.6m into the wall. `center_z` is a
    CENTER, not a sill — eleven callers passed 0 and got windows
    half-buried in the floor (fixed the same day).
    cross_mullion=True draws horizontal + vertical bars.

    room_dir (2026-09-23): the side of the wall the ROOM is on, along
    the wall's normal (-1: the room is toward -Y / -X, a NORTH or EAST
    wall — the old fixed behaviour and the default; +1: a SOUTH or WEST
    wall). The glass and frame are built from the anchor toward the
    room. Before this, every south/west-wall window was built INTO its
    wall, and callers that passed the wall's centre line buried theirs
    on any wall: 43 windows in 34 rooms were invisible.

    see_through (2026-09-24): no glass and no warm pane — frame and
    mullions only, the opening left empty, two glints on the frame
    line. When this was written the pipeline had no alpha: the glass and
    the warm pane rendered as two OPAQUE panels, so a window something
    must be SEEN through (the cabin's crow on the outside sill) could
    not have them (the 3D modelling playbook's picture-window rule).
    Since 2026-10-02 scripts/LocaleGlass.gd turns any vertex alpha below
    0.98 into real transparency at load (P.GLASS is 0.25), so a tinted
    pane beside a see_through frame now reads as glass.

    trim (2026-10-20, the Deck: "still in the too boxy phase" /
    "interiors need more windows"): the room side of a real window —
    flat casing boards round the opening, a stool (the sill board) that
    stands out into the room and the apron under it, a meeting rail where
    the sashes cross. Without them a window was a frame laid flush in a
    flat wall. trim=False for a window in a shopfront or a vehicle."""
    palette = palette or {}
    glass = palette.get("glass", P.GLASS)
    frame = palette.get("frame", P.METAL_STEEL)
    warm = palette.get("warm", P.GLASS_WARM)
    cx, cy, cz = anchor
    along_y = str(axis).upper() == 'Y'

    def _sz(span, thick, tall):
        """(x, y, z) extents for a member `span` long across the
        wall, `thick` through it, `tall` high."""
        return (thick, span, tall) if along_y else (span, thick, tall)

    def _at(off, inset, dz):
        """Position `off` along the wall, `inset` into it, dz up."""
        if along_y:
            return (cx + room_dir * inset, cy + off, cz + dz)
        return (cx + off, cy + room_dir * inset, cz + dz)

    if see_through:
        # glints on the pane line, sill frame to head frame
        for gi, (go, gw) in enumerate(((-width * 0.18, 0.03), (-width * 0.12, 0.012))):
            make_box(f"{prefix}_Glint_{gi}", _at(go, 0.075, 0.0),   # in front of MullH
                     _sz(gw, 0.004, height - 0.10), (0.84, 0.88, 0.92, 1.0))
    else:
        # Glass behind a slight warm tint (sun-through-window canon)
        make_box(f"{prefix}_Glass", _at(0.0, 0.02, 0.0),
                 _sz(width, 0.005, height), glass)
        if warm_pane:   # (2026-12-20) warm_pane=False: a north window gets no sun, and a
            # second transparent sheet is a second unmerged draw per light
            make_box(f"{prefix}_Warm", _at(0.0, 0.01, 0.0),
                     _sz(width * 0.96, 0.001, height * 0.96), warm)
    # Frame — top + bottom + sides
    # (2026-12-20) head and bottom rail run OVER the side stiles to their outer
    # edge (w/2 + 0.09): at width + 0.10 they stopped 4 cm short and every
    # window had a notch at each corner. The Machine: "Gaps at corner connections".
    make_box(f"{prefix}_FrameT", _at(0.0, 0.04, height / 2.0),
             _sz(width + 0.18, 0.08, 0.10), frame)
    make_box(f"{prefix}_FrameB", _at(0.0, 0.04, -height / 2.0),
             _sz(width + 0.18, 0.08, 0.10), frame)
    for sgn in (-1, +1):
        make_box(f"{prefix}_FrameSide_{sgn:+d}",
                 _at(sgn * (width / 2.0 + 0.04), 0.04, 0.0),
                 _sz(0.10, 0.08, height), frame)
    if cross_mullion:
        make_box(f"{prefix}_MullH", _at(0.0, 0.04, 0.0),
                 _sz(width, 0.06, 0.05), frame)
        for vm in (-width / 4.0, +width / 4.0):
            make_box(f"{prefix}_MullV_{vm:+.2f}",
                     _at(vm, 0.04, 0.0),
                     _sz(0.05, 0.06, height), frame)
    if trim:
        casing = palette.get("casing", (0.84, 0.82, 0.76, 1.0))
        cw, ct = 0.085, 0.022                          # casing board width, thickness
        edge = width / 2.0 + 0.09                      # the frame's outer edge
        # (2026-12-20) the legs stand ON the stool and run up INTO the head:
        # they hung 4 cm below the stool's top beside the apron (a stub at each
        # bottom corner) — the Machine: "sills or bottom of frame don't look complete"
        leg_lo, leg_hi = -height / 2.0 - 0.05, height / 2.0 + 0.05 + cw
        for sgn in (-1, +1):
            make_box(f"{prefix}_Casing_{sgn:+d}", _at(sgn * (edge + cw / 2.0), ct / 2.0, (leg_lo + leg_hi) / 2.0),
                     _sz(cw, ct, leg_hi - leg_lo), casing)
        make_box(f"{prefix}_Casing_Head", _at(0.0, ct / 2.0 + 0.003, height / 2.0 + 0.05 + cw / 2.0 + 0.01),
                 _sz(2.0 * (edge + cw) + 0.04, ct + 0.006, cw + 0.03), casing)
        stool_z = -height / 2.0 - 0.05 - 0.016
        make_box(f"{prefix}_Stool", _at(0.0, 0.075, stool_z),
                 _sz(2.0 * (edge + cw) + 0.06, 0.15, 0.032), casing)
        make_box(f"{prefix}_Apron", _at(0.0, ct / 2.0, stool_z - 0.016 - 0.045),
                 _sz(2.0 * edge + 0.02, ct, 0.09), casing)


def make_curtains(prefix, anchor, *, width, height, axis='X', room_dir=-1,
                  color=(0.62, 0.54, 0.42, 1.0), open_frac=0.30, drop=0.20, rod_col=(0.30, 0.26, 0.20, 1.0),
                  reach=(0.20, 0.20)):
    """Curtains drawn back to both sides of a window (2026-10-20, the Deck:
    "too boxy"). Same anchor convention as make_window: the window's
    centre on the wall face, `room_dir` the room's side. A rod with
    finials over the casing, and two panels gathered into folds — a run of
    soft vertical bulges alternately proud and tucked — each panel covering
    `open_frac` of the opening's width, hanging `drop` below the sill;
    tie-backs gather them at two-thirds of the way down.
    reach    how far each panel runs past the opening on the (-, +) side;
             a window by a corner passes less on that side, and the rod
             then stops short of the side wall too (2026-12-20)."""
    from .geometry import make_cyl, make_soft_box
    cx, cy, cz = anchor
    along_y = str(axis).upper() == 'Y'

    def at(off, inset, dz):
        if along_y:
            return (cx + room_dir * inset, cy + off, cz + dz)
        return (cx + off, cy + room_dir * inset, cz + dz)

    def sz(span, thick, tall):
        return (thick, span, tall) if along_y else (span, thick, tall)

    rod_z = height / 2.0 + 0.20
    # the rod runs 15 cm past each panel; on a side with short reach it stops 6 cm short of the panel's edge
    ext = [(r + 0.15) if r >= 0.20 else (r - 0.06) for r in reach]
    rod_len = width + ext[0] + ext[1]
    rod_c = (ext[1] - ext[0]) / 2.0
    # (2026-12-20, Andy: "curtains at bottom go through window frame") the
    # panels hung 7.5 to 15.5 cm off the wall and ran 20 cm past the sill,
    # straight through the stool, which stands 15 cm into the room. The rod
    # stands out on longer brackets now and every fold hangs clear of the
    # stool's front edge (STOOL_D + 1.5 cm).
    STOOL_D = 0.15
    rod_in = STOOL_D + 0.07
    make_cyl(f"{prefix}_Rod", at(rod_c, rod_in, rod_z), 0.014, rod_len, rod_col, axis=('Y' if along_y else 'X'), segments=8)
    for sgn in (-1, +1):
        end = rod_c + sgn * rod_len / 2.0
        make_cyl(f"{prefix}_Finial_{sgn:+d}", at(end + sgn * 0.02, rod_in, rod_z), 0.03, 0.05, rod_col,
                 axis=('Y' if along_y else 'X'), segments=8)
        make_box(f"{prefix}_Bracket_{sgn:+d}", at(end - sgn * 0.08, rod_in / 2.0, rod_z), sz(0.02, rod_in, 0.03), rod_col)
    panel_w = max(0.28, width * open_frac)
    top, bot = rod_z - 0.02, -height / 2.0 - drop
    tall = top - bot
    n = max(3, int(panel_w / 0.075))
    fw = panel_w / n
    shade = (color[0] * 0.80, color[1] * 0.80, color[2] * 0.80, 1.0)
    for sgn in (-1, +1):
        r = reach[0] if sgn < 0 else reach[1]
        inner = width / 2.0 + r - panel_w           # the panel's inner edge, from the centre
        for k in range(n):
            off = sgn * (inner + fw * (k + 0.5))
            proud = STOOL_D + (0.07 if k % 2 == 0 else 0.04)   # fold back face 1.5 cm clear of the stool
            make_soft_box(f"{prefix}_Panel_{sgn:+d}_Fold_{k}", at(off, proud, (top + bot) / 2.0),
                          sz(fw * 1.15, 0.05, tall), color if k % 2 == 0 else shade, round=0.5)
        make_cyl(f"{prefix}_TieBack_{sgn:+d}", at(sgn * (inner + panel_w / 2.0), STOOL_D + 0.105, bot + tall * 0.34), 0.012,
                 panel_w * 0.9, (color[0] * 0.6, color[1] * 0.6, color[2] * 0.6, 1.0), axis=('Y' if along_y else 'X'), segments=6)


def make_blinds(prefix, anchor, *, width, height, axis='X', room_dir=-1,
                color=(0.86, 0.84, 0.78, 1.0), raised_frac=0.35, pitch=0.065):
    """Venetian blinds inside a window's casing (2026-10-21): an office's,
    a motel's, a back room's. Same anchor convention as make_window. A
    head rail across the top, the stack of slats drawn up `raised_frac`
    of the way, then open slats down to the sill — each a thin board
    proud of the glass with daylight between — the bottom rail, and the
    pull cord down one side."""
    from .geometry import make_cyl
    cx, cy, cz = anchor
    along_y = str(axis).upper() == 'Y'

    def at(off, inset, dz):
        if along_y:
            return (cx + room_dir * inset, cy + off, cz + dz)
        return (cx + off, cy + room_dir * inset, cz + dz)

    def sz(span, thick, tall):
        return (thick, span, tall) if along_y else (span, thick, tall)

    rail = (color[0] * 0.92, color[1] * 0.92, color[2] * 0.92, 1.0)
    w = width - 0.02
    top = height / 2.0 - 0.02
    make_box(f"{prefix}_HeadRail", at(0.0, 0.10, top - 0.025), sz(w, 0.05, 0.05), rail)
    stack = max(0.06, height * raised_frac * 0.18)          # raised slats pack tight
    make_box(f"{prefix}_Stack", at(0.0, 0.10, top - 0.05 - stack / 2.0), sz(w, 0.045, stack), color)
    z = top - 0.05 - stack - pitch
    bottom = -height / 2.0 + 0.04 + height * raised_frac * 0.6
    k = 0
    while z > bottom:
        make_box(f"{prefix}_Slat_{k}", at(0.0, 0.10, z), sz(w, 0.045, 0.006), color)
        z -= pitch
        k += 1
    make_box(f"{prefix}_BottomRail", at(0.0, 0.10, z + pitch * 0.5), sz(w, 0.05, 0.022), rail)
    cord_top, cord_bot = top - 0.05, z - 0.25
    make_cyl(f"{prefix}_Cord", at(w / 2.0 - 0.05, 0.13, (cord_top + cord_bot) / 2.0), 0.003, cord_top - cord_bot,
             rail, segments=4)
    make_cyl(f"{prefix}_Cord_Tassel", at(w / 2.0 - 0.05, 0.13, cord_bot - 0.02), 0.009, 0.04, rail, segments=6)


def make_door_hinges(prefix, *, edge_x, edge_y, edge_z_centers,
                     axis='Y', palette=None):
    """3+ cylindrical hinge barrels along a door edge.
    axis='Y' = wall is on E/W axis (door swings on a Y-axis hinge),
    axis='X' = wall on N/S axis. Hinge cylinder axis aligns with wall."""
    palette = palette or {}
    col = palette.get("col", P.METAL_BLACK)
    for hi, hz in enumerate(edge_z_centers):
        make_cyl(f"{prefix}_{hi}", (edge_x, edge_y, hz),
                 0.018, 0.08, col, axis=axis)


def make_case_shell(prefix, center, size, color, *, open_face='-Y', wall=0.02):
    """A display case / cooler / cabinet body as FIVE PANELS with one
    face open, same outer extents as a solid make_box(center, size).

    2026-09-24 (support pass, twenty-third draft): every glass-front
    case in the kits was a SOLID body with its product modelled inside
    it and a tinted "glass" slab in front — and this pipeline then had
    no alpha (vertex colour only; LocaleGlass.gd, 2026-10-02, now makes
    vertex alpha < 0.98 transparent), so the glass rendered as an opaque
    panel over a solid block: 95 objects per kwik stop cooler door that
    no camera could ever see. Build the shell; put the product on
    shelves inside it; frame the opening and leave the glass out.

    Panels: `{prefix}_Top` / `_Bottom` span the full footprint; the two
    sides sit between them; the back sits between the sides. Faces
    touch, nothing overlaps. open_face: '-X', '+X', '-Y' or '+Y'."""
    cx, cy, cz = center
    sx, sy, sz = size
    hx, hy, hz = sx / 2.0, sy / 2.0, sz / 2.0
    w = wall
    make_box(f"{prefix}_Top", (cx, cy, cz + hz - w / 2.0), (sx, sy, w), color)
    make_box(f"{prefix}_Bottom", (cx, cy, cz - hz + w / 2.0), (sx, sy, w), color)
    ih = sz - 2.0 * w
    if open_face in ('-Y', '+Y'):
        s = 1.0 if open_face == '-Y' else -1.0      # back is opposite the opening
        make_box(f"{prefix}_Side_L", (cx - hx + w / 2.0, cy, cz), (w, sy, ih), color)
        make_box(f"{prefix}_Side_R", (cx + hx - w / 2.0, cy, cz), (w, sy, ih), color)
        make_box(f"{prefix}_Back", (cx, cy + s * (hy - w / 2.0), cz), (sx - 2.0 * w, w, ih), color)
    else:
        s = 1.0 if open_face == '-X' else -1.0
        make_box(f"{prefix}_Side_L", (cx, cy - hy + w / 2.0, cz), (sx, w, ih), color)
        make_box(f"{prefix}_Side_R", (cx, cy + hy - w / 2.0, cz), (sx, w, ih), color)
        make_box(f"{prefix}_Back", (cx + s * (hx - w / 2.0), cy, cz), (w, sy - 2.0 * w, ih), color)

def make_lap_siding(prefix, axis, line, a0, a1, openings, room_sign, *, height, color=(0.90, 0.89, 0.85, 1.0),
                    lap_col=None, trim_col=(0.92, 0.90, 0.84, 1.0), belts=(), shutters=False,
                    shutter_col=(0.22, 0.32, 0.28, 1.0), t=0.022, pitch=0.22):
    """The outside skin of an exterior wall (2026-10-23, the Link house, then
    the lake house): lap siding `t` thick on the wall's OUTER face with the
    same openings, the lap lines broken at the windows and doors, casings
    round every opening, a sill under each window, a belt board at each z
    in `belts` (a second storey's floor), louvred shutters beside the
    windows when `shutters`. Stacked openings at one place (two storeys)
    merge into one cut with a band of siding between.

    axis 'X': the wall runs along x at y = line; 'Y': along y at x = line.
    a0..a1 is the run; `room_sign` is the side the ROOM is on along the
    wall's normal (+1 / -1), so the skin stands on the other side.
    `openings` as make_wall_with_openings takes them: (centre_along,
    z_centre, width, height), z from the ground the wall stands on."""
    sg = -room_sign
    lap_col = lap_col or tuple(c * 0.82 for c in color[:3]) + (1.0,)
    pal = {"wall": color, "baseboard": trim_col}

    def at(u, off, z):
        return (u, line + sg * off, z) if axis == 'X' else (line + sg * off, u, z)

    def sz(su, st, s_z):
        return (su, st, s_z) if axis == 'X' else (st, su, s_z)
    # stacked openings → one cut, a band of siding between
    ops, done = [], set()
    for i, o in enumerate(openings):
        if i in done:
            continue
        mate = next((j for j in range(i + 1, len(openings)) if j not in done
                     and abs(openings[j][0] - o[0]) < 1e-6 and abs(openings[j][2] - o[2]) < 1e-6), None)
        if mate is None:
            ops.append(o)
            continue
        done.add(mate)
        lo, hi = sorted((o, openings[mate]), key=lambda q: q[1])
        b0, b1 = lo[1] + lo[3] / 2.0, hi[1] - hi[3] / 2.0
        z0, z1 = lo[1] - lo[3] / 2.0, hi[1] + hi[3] / 2.0
        ops.append((o[0], (z0 + z1) / 2.0, o[2], z1 - z0))
        make_box(f"{prefix}_Band_{i}", at(o[0], t / 2.0, (b0 + b1) / 2.0), sz(o[2], t, b1 - b0), color)
    anchor = at((a0 + a1) / 2.0, t / 2.0, 0)
    make_wall_with_openings(prefix, anchor, length=a1 - a0, height=height, thickness=t, axis=axis, palette=pal,
                            baseboard_face_sign=sg, openings=ops)
    face = t + 0.004
    j, z = 0, 0.30
    while z < height - 0.10:
        if any(abs(z - bz) < 0.16 for bz in belts):
            z += pitch
            continue
        cuts = sorted((o[0] - o[2] / 2.0 - 0.02, o[0] + o[2] / 2.0 + 0.02) for o in openings
                      if o[1] - o[3] / 2.0 - 0.03 < z < o[1] + o[3] / 2.0 + 0.03)
        cur = a0
        for c0, c1 in cuts + [(a1, a1)]:
            if c0 - cur > 0.05:
                make_box(f"{prefix}_Stock_Lap_{j}", at((cur + c0) / 2.0, face, z), sz(c0 - cur, 0.006, 0.014), lap_col)
                j += 1
            cur = max(cur, c1)
        z += pitch
    for k, (c, zc, w, h) in enumerate(openings):
        lo, hi = zc - h / 2.0, zc + h / 2.0
        door = lo < 0.05
        make_box(f"{prefix}_Stock_Trim_{k}_Head", at(c, t + 0.015, hi + 0.06), sz(w + 0.24, 0.03, 0.12), trim_col)
        for e in (-1, 1):
            make_box(f"{prefix}_Stock_Trim_{k}_Side_{e:+d}", at(c + e * (w / 2.0 + 0.05), t + 0.015, (max(lo, 0.0) + hi) / 2.0),
                     sz(0.10, 0.03, hi - max(lo, 0.0)), trim_col)
        if door:
            continue
        make_box(f"{prefix}_Stock_Trim_{k}_Sill", at(c, t + 0.03, lo - 0.03), sz(w + 0.30, 0.06, 0.06), trim_col)
        if shutters:
            for e in (-1, 1):
                u = c + e * (w / 2.0 + 0.10 + 0.24)
                make_box(f"{prefix}_Stock_Shutter_{k}_{e:+d}", at(u, t + 0.015, zc), sz(0.44, 0.03, h), shutter_col)
                dark = tuple(v * 0.75 for v in shutter_col[:3]) + (1.0,)
                for r in range(int(h / 0.16)):
                    make_box(f"{prefix}_Stock_Louver_{k}_{e:+d}_{r}", at(u, t + 0.034, lo + 0.10 + r * 0.16), sz(0.36, 0.008, 0.03), dark)
    for b, bz in enumerate(belts):
        make_box(f"{prefix}_Belt_{b}", at((a0 + a1) / 2.0, t + 0.004, bz), sz(a1 - a0, 0.03, 0.20), trim_col)
