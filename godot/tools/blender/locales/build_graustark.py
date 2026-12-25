"""
build_graustark.py
══════════════════════════════════════════════════════════════════
VOL 5 / 6 · GRAUSTARK FULL DISTRICT
The bayou-edge Texas/Louisiana delta town that contains
D'Ambrosio's. Theme-park-sized like HCE (1200 × 840 m envelope),
60-70% Lafayette LA aesthetic + 30-40% New Orleans flavour.

This is the DEEP-BUILD master, sitting one tier ABOVE
build_riverfront.py. The riverfront content is preserved verbatim
— this script imports and calls those builders for the southeast
quadrant — and adds the surrounding district as a five-phase
build:

   0. EXISTING RIVERFRONT  (preserved from build_riverfront.py)
   1. ELEVATION FIELD       (delta strata + erosion + carving)
   2. WATER LAYER           (bayou main channel + drainage canals)
   3. ROAD CORRIDORS        (HWY 90, SR 12, River Rd, side lanes)
   4. BUILDINGS             (raised cottages, French Quarter,
                              cathedral anchor, cane-field edge)
   5. CHARACTERS + PROPS    (placement using planar_human bases)

See `lore/_GRAUSTARK_DEEP_BUILD_PLAN.md` for the full five-phase
narrative and visual reference (Lafayette + NOLA framing).

Coordinate frame (matches HCE + riverfront — see
_3D_MODELING_PLAYBOOK.md):
   Blender +X east → Godot +X east
   Blender +Y north / forward → Godot -Z
   Blender +Z up → Godot +Y up
   1 unit = 1 metre.

Run:
    blender --background --python build_graustark.py
    (or via run_cathedral.sh build_graustark.py)

Output:
    godot/assets/3d/locales/graustark.glb
"""
import os
import math
import sys
import bpy

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _SCRIPT_DIR)

# ── DISTRICT ENVELOPE  (HCE-comparable scale) ───────────────────
# Centred on the existing riverfront origin so the boat, parking,
# bayou, and opposite shore keep their canonical X/Y coords.
DIST_MIN_X = -600.0
DIST_MAX_X =  600.0
DIST_MIN_Y = -420.0
DIST_MAX_Y =  420.0
DIST_W = DIST_MAX_X - DIST_MIN_X   # 1200 m
DIST_H = DIST_MAX_Y - DIST_MIN_Y   #  840 m

# ── ELEVATION STRATA  (per lore/_GRAUSTARK_DEEP_BUILD_PLAN.md) ──
# The five-band Z stack of the delta:
LEVEE_RIDGE_Z = +8.0    # high natural levee / oak ridge
RAISED_BANK_Z = +3.0    # upper bayou bank / road shoulders
SEA_LEVEL_Z   =  0.0    # mean sea level / canonical floor
TIDAL_FLAT_Z  = -1.0    # alga-stained mud, intertidal
BAYOU_SHALLOW = -2.0    # cypress-knee shallow channel
CHANNEL_BED   = -4.0    # navigable channel floor

# ── RIVERFRONT INTEGRATION ─────────────────────────────────────
# Import the riverfront's builders. Each call below has the same
# observable effect as today's build_riverfront output, since
# we're calling the same functions in the same order they
# already use.
import build_riverfront as rf
import build_harmony_terrain as ht

# Override the riverfront's export path so its main() doesn't
# stomp our graustark.glb if someone calls it accidentally.
OUTPUT_DIR = "../../../assets/3d/locales"
OUTPUT_NAME = "graustark.glb"

# Ground mesh resolution — 6 m cells across 1200×840 envelope.
GROUND_NX = 200
GROUND_NY = 140

# ── BAYOU CENTERLINE  (shared between PHASE 1 carving + PHASE 2 water) ──
# 6-waypoint N→S route. Enters from the north at X≈+50, meanders
# with two broad oxbow bends, passes through the riverfront's
# canonical river lane (X = +20..+100 at Y near 0), continues
# south to the truss-bridge crossing at Y = -380.
BAYOU_CENTERLINE = [
    ( +50.0, +420.0),
    ( +35.0, +260.0),
    ( +95.0, +130.0),
    ( +40.0,    0.0),   # passes near canonical riverfront river
    ( +75.0, -130.0),
    ( +30.0, -270.0),
    ( +55.0, -420.0),
]
# Riverfront preservation zone — inside this rectangle, the
# elevation field returns LAND_Z so the existing riverfront
# geometry sits on top without z-fighting.
RF_ZONE_X = (-200.0, +220.0)
RF_ZONE_Y = (-200.0, +200.0)

# THE RUIN QUARTER'S FILL (2026-10-04). The Hermit / Star / Judgement /
# World chapters stage at the quarter round (50, -380) — which is the
# BAYOU CHANNEL: terrain -3..-4.5 m, water at -2.5. Every hero prop
# (chalked wall, I-beam, cottage path, desk) sat at z 0, four metres
# above the mud, and the establishes showed a lighthouse on piles over
# open water. The prose has the answer: "the limestone they had dug out
# of the riverbed in the cleanup year, the limestone they had left in
# piles at the edges of the void" — the quarter is a limestone-fill
# spit raised to z 0 (build_ruin_ground_2026_10). Props the shared
# district builders drop inside this rectangle at bayou depth (a
# skiff, a crab-trap pile, a hydrant, the lighthouse pier) are skipped.
RUIN_FILL_X = (12.0, 74.0)
RUIN_FILL_Y = (-397.0, -318.0)      # S edge clears the rail ties at y -400
RUIN_FILL_Z = 0.0
# THE SINKHOLE as a real void (2026-10-04). It was four SOLID capped
# cylinders, widest on top — a raised disc with a lid, not a pit. The
# terrain inside the lip now drops below the floor and
# build_sinkhole_bowl_2026_10() lines it with terraced, open bands;
# the fill rings the lip out to SINK_FILL_R so the rim stands on ground.
SINK_X, SINK_Y = 10.0, -300.0
SINK_R = 35.5
SINK_FILL_R = 54.0


# The riverfront river's basin (build_riverfront.build_river: water box
# x -25..55, y -100..100; the quay wall at x -18) and the Minstral's
# slough beside the wreck. Grid vertices inside are carved below the bed.
# St. Jude's (Hierophant §I) and the park by the Old Armory (§IV)
CIVIC_PADS = [(-248.0, -150.0, 148.0, 248.0, 0.0),
              (168.0, 252.0, -372.0, -306.0, 2.9),
              (258.0, 345.0, 334.0, 424.0, 1.4)]          # Frasier's warehouse lot (2026-10-05)
RF_RIVER_X = (-18.0, 54.0)
RF_RIVER_Y = (-99.0, 99.0)
SLOUGH_X = (41.0, 56.0)
SLOUGH_Y = (-140.0, -99.0)
RIVER_CARVE_Z = -3.2


def _in_ruin_fill(x, y):
    """True on the ruin quarter's limestone fill OR inside the void —
    anywhere the shared district builders must not drop bayou things."""
    if (RUIN_FILL_X[0] <= x <= RUIN_FILL_X[1]
            and RUIN_FILL_Y[0] <= y <= RUIN_FILL_Y[1]):
        return True
    return math.hypot(x - SINK_X, y - SINK_Y) <= SINK_FILL_R


def _seg_dist(px, py, x0, y0, x1, y1):
    """Perpendicular distance from (px,py) to segment ((x0,y0),(x1,y1)).
    Returns distance plus t in [0,1] along the segment."""
    dx, dy = x1 - x0, y1 - y0
    seg2 = dx * dx + dy * dy
    if seg2 < 1e-9:
        return math.hypot(px - x0, py - y0), 0.0
    t = ((px - x0) * dx + (py - y0) * dy) / seg2
    t = max(0.0, min(1.0, t))
    cx, cy = x0 + dx * t, y0 + dy * t
    return math.hypot(px - cx, py - cy), t


def bayou_distance(x, y):
    """Closest perpendicular distance from (x,y) to the bayou
    centerline polyline."""
    best = 1e9
    for i in range(len(BAYOU_CENTERLINE) - 1):
        x0, y0 = BAYOU_CENTERLINE[i]
        x1, y1 = BAYOU_CENTERLINE[i + 1]
        d, _ = _seg_dist(x, y, x0, y0, x1, y1)
        if d < best:
            best = d
    return best


def graustark_elevation(x, y):
    """Per-vertex Z for the district ground field.

    Five-band strata profile per lore/_GRAUSTARK_DEEP_BUILD_PLAN.md:
      +8 m  levee ridge crown (oak / loam, 30-50m back from bayou)
      +3 m  upper bayou bank (raised street fill)
       0 m  mean sea level / canonical floor
      -1 m  tidal mud flat
      -2 m  shallow bayou (cypress knees)
      -4 m  navigable channel bed

    Returns LAND_Z = 0 inside the riverfront preservation zone so
    the existing build_riverfront geometry sits ON TOP of a flat
    field rather than fighting carved bayou geometry.
    """
    # Civic pads (2026-10-05): St. Jude's straddled the riverfront zone's
    # edge (half its steps under the field's 1.2 m), and the Old Armory
    # stood on a 7 m slope. Each gets level ground; the grid's edge cells
    # make the grade back to the field.
    for (px0, px1, py0, py1, pz) in CIVIC_PADS:
        if px0 <= x <= px1 and py0 <= y <= py1:
            return pz
    # Riverfront preservation
    if (RF_ZONE_X[0] <= x <= RF_ZONE_X[1]
            and RF_ZONE_Y[0] <= y <= RF_ZONE_Y[1]):
        # 2026-10-04: the flat preservation field BURIED the riverfront's
        # river (water -2.5, field 0) — D'Ambrosio's moored boat stood on
        # dry ground in every district view, and the Minstral's Green
        # (World: "down here by the river") had no river. The river's
        # basin and the Minstral's slough, which joins it from the south,
        # are carved below the bed now.
        if RF_RIVER_X[0] <= x <= RF_RIVER_X[1] and RF_RIVER_Y[0] <= y <= RF_RIVER_Y[1]:
            return RIVER_CARVE_Z
        if SLOUGH_X[0] <= x <= SLOUGH_X[1] and SLOUGH_Y[0] <= y <= SLOUGH_Y[1]:
            return RIVER_CARVE_Z
        return SEA_LEVEL_Z
    # The void and the ruin fill (2026-10-04) — see RUIN_FILL / SINK_*.
    if math.hypot(x - SINK_X, y - SINK_Y) < SINK_R:
        return -26.0           # below the bowl's floor: the bowl is the surface
    if _in_ruin_fill(x, y):
        return RUIN_FILL_Z

    d = bayou_distance(x, y)

    # Bayou + channel: the closer you are to centerline, the
    # deeper.   d=0    → CHANNEL_BED (-4)
    #           d=10   → BAYOU_SHALLOW (-2)
    #           d=25   → TIDAL_FLAT (-1)
    #           d=40   → SEA_LEVEL (0)
    if d < 10:
        z = CHANNEL_BED + (BAYOU_SHALLOW - CHANNEL_BED) * (d / 10.0)
    elif d < 25:
        z = BAYOU_SHALLOW + (TIDAL_FLAT_Z - BAYOU_SHALLOW) \
            * ((d - 10) / 15.0)
    elif d < 40:
        z = TIDAL_FLAT_Z + (SEA_LEVEL_Z - TIDAL_FLAT_Z) \
            * ((d - 25) / 15.0)
    else:
        # Above sea level: levee ridge + raised bank + gentle plain
        #   d=40   → SEA_LEVEL (0)
        #   d=70   → RAISED_BANK (+3) — fill / road shoulders
        #   d=110  → LEVEE_RIDGE (+8) — oak ridge crown
        #   d=180+ → gentle plain settling back toward +1 m
        if d < 70:
            z = SEA_LEVEL_Z + (RAISED_BANK_Z - SEA_LEVEL_Z) \
                * ((d - 40) / 30.0)
        elif d < 110:
            z = RAISED_BANK_Z + (LEVEE_RIDGE_Z - RAISED_BANK_Z) \
                * ((d - 70) / 40.0)
        elif d < 180:
            # Falling back off the levee crest
            z = LEVEE_RIDGE_Z + (1.0 - LEVEE_RIDGE_Z) \
                * ((d - 110) / 70.0)
        else:
            z = 1.0

    # Gentle southward delta tilt (the gulf is to the south) —
    # subtract ~1.5 m as Y goes from +420 to -420.
    z += (y / DIST_MAX_Y) * 0.75 - 0.0
    # Micro-noise (deterministic, position-seeded so the same
    # build always produces the same field — no random.seed games).
    z += (math.sin(x * 0.13) + math.cos(y * 0.11)) * 0.25
    z += math.sin(x * 0.07 + y * 0.09) * 0.40
    return z


def terrain_surface_z(x, y):
    """The height of the TERRAIN MESH at (x, y) — the 6 m grid's
    triangles as build_district_elevation_field() emits them (faces
    [a,b,c] + [a,c,d]), not the analytic field. Wherever the field
    changes inside a cell (a carved bank, the fill's edge, the void's
    lip) graustark_elevation() names a height the ground is not at;
    props placed with it float or sink (2026-10-04)."""
    fx = (x - DIST_MIN_X) / (DIST_MAX_X - DIST_MIN_X) * GROUND_NX
    fy = (y - DIST_MIN_Y) / (DIST_MAX_Y - DIST_MIN_Y) * GROUND_NY
    i, j = int(math.floor(fx)), int(math.floor(fy))
    u, v = fx - i, fy - j

    def vz(ii, jj):
        return graustark_elevation(
            DIST_MIN_X + (DIST_MAX_X - DIST_MIN_X) * ii / GROUND_NX,
            DIST_MIN_Y + (DIST_MAX_Y - DIST_MIN_Y) * jj / GROUND_NY)
    za, zb, zc, zd = vz(i, j), vz(i + 1, j), vz(i + 1, j + 1), vz(i, j + 1)
    if u >= v:
        return za + u * (zb - za) + v * (zc - zb)
    return za + v * (zd - za) + u * (zc - zd)


# ── STRATUM PALETTE ────────────────────────────────────────────
# Each stratum has its own vertex colour so the player reads the
# Z bands as distinct material zones from any angle.
COL_LEVEE     = (0.42, 0.46, 0.28, 1.0)   # oak ridge crown, dry loam
COL_RAISED    = (0.55, 0.48, 0.36, 1.0)   # fill / shoulders
COL_PLAIN     = (0.32, 0.40, 0.24, 1.0)   # mean-sea grass plain
COL_TIDAL     = (0.36, 0.38, 0.26, 1.0)   # alga-stained mud
COL_BAYOU_BED = (0.20, 0.22, 0.16, 1.0)   # tannic shallow
COL_CHANNEL   = (0.14, 0.14, 0.12, 1.0)   # silt floor
COL_RF_ZONE   = (0.34, 0.32, 0.24, 1.0)   # riverfront zone neutral
COL_RUIN_FILL = (0.50, 0.47, 0.40, 1.0)   # the cleanup year's limestone fill


def graustark_color(x, y, z):
    """Stratum colour at (x,y,z)."""
    if (RF_ZONE_X[0] <= x <= RF_ZONE_X[1]
            and RF_ZONE_Y[0] <= y <= RF_ZONE_Y[1]):
        # the carved river banks + the Minstral's slough read as wet mud
        # (2026-10-04), the rest of the zone stays neutral
        if z < -1.5:
            return COL_BAYOU_BED
        if z < -0.3:
            return COL_TIDAL
        return COL_RF_ZONE
    if _in_ruin_fill(x, y) and z > -1.0:
        return COL_RUIN_FILL
    if z < -3.0:
        return COL_CHANNEL
    if z < -1.5:
        return COL_BAYOU_BED
    if z < -0.5:
        return COL_TIDAL
    if z < +2.0:
        return COL_PLAIN
    if z < +5.5:
        return COL_RAISED
    return COL_LEVEE


def build_district_elevation_field():
    """PHASE 1 — strata + natural erosion across the 1200×840
    envelope. Returns LAND_Z inside the riverfront preservation
    zone so the existing build_riverfront geometry sits cleanly
    on top."""
    print("[graustark] PHASE 1 elevation field — building "
          f"{GROUND_NX}×{GROUND_NY} grid ({GROUND_NX*GROUND_NY} cells)")
    verts = []
    nx_plus_1 = GROUND_NX + 1
    for j in range(GROUND_NY + 1):
        wy = DIST_MIN_Y + (DIST_MAX_Y - DIST_MIN_Y) * j / GROUND_NY
        for i in range(nx_plus_1):
            wx = DIST_MIN_X + (DIST_MAX_X - DIST_MIN_X) * i / GROUND_NX
            verts.append((wx, wy, graustark_elevation(wx, wy)))
    faces = []
    for j in range(GROUND_NY):
        for i in range(GROUND_NX):
            a = j * nx_plus_1 + i
            b = a + 1
            c = b + nx_plus_1
            d = a + nx_plus_1
            faces.append([a, b, c])
            faces.append([a, c, d])
    mesh = bpy.data.meshes.new("Graustark_Terrain_mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    if not mesh.vertex_colors:
        mesh.vertex_colors.new(name="Col")
    layer = mesh.vertex_colors["Col"]
    z_min = min(v[2] for v in verts)
    z_max = max(v[2] for v in verts)
    print(f"[graustark] elevation range: {z_min:+.2f} m → "
          f"{z_max:+.2f} m  (spread {z_max - z_min:.1f} m)")
    for poly in mesh.polygons:
        cx = sum(verts[v][0] for v in poly.vertices) / len(poly.vertices)
        cy = sum(verts[v][1] for v in poly.vertices) / len(poly.vertices)
        cz = sum(verts[v][2] for v in poly.vertices) / len(poly.vertices)
        col = graustark_color(cx, cy, cz)
        for li in poly.loop_indices:
            layer.data[li].color = col
    obj = bpy.data.objects.new("Graustark_Terrain", mesh)
    bpy.context.collection.objects.link(obj)
    return obj


# Bayou water surface Z — matches the riverfront's RIVER_LEVEL_Z
# so the two systems are flush. At this surface height the channel
# bed (-4) and shallow band (-2) are submerged, while tidal mud
# flats (-1) are EXPOSED (low-tide reading, alga-stained mud).
BAYOU_WATER_Z = -2.5

# Color for bayou water — tannic dark brown, partly transparent
# in real watercolour but vertex-colour means we render the
# surface flat. Slightly bluish for navigability reading.
COL_BAYOU_WATER = (0.12, 0.18, 0.22, 1.0)


def _catmull_rom(p0, p1, p2, p3, t):
    """Standard centripetal Catmull-Rom at parameter t ∈ [0,1]."""
    t2 = t * t
    t3 = t2 * t
    return (
        0.5 * ((2 * p1[0]) +
               (-p0[0] + p2[0]) * t +
               (2*p0[0] - 5*p1[0] + 4*p2[0] - p3[0]) * t2 +
               (-p0[0] + 3*p1[0] - 3*p2[0] + p3[0]) * t3),
        0.5 * ((2 * p1[1]) +
               (-p0[1] + p2[1]) * t +
               (2*p0[1] - 5*p1[1] + 4*p2[1] - p3[1]) * t2 +
               (-p0[1] + 3*p1[1] - 3*p2[1] + p3[1]) * t3),
    )


def _smooth_polyline(pts, samples_per_seg=6):
    """Catmull-Rom smoothing through the waypoints. Mirror the
    first/last point as virtual endpoints so the curve passes
    through the endpoints cleanly."""
    if len(pts) < 2:
        return list(pts)
    ext = [(2*pts[0][0] - pts[1][0], 2*pts[0][1] - pts[1][1])] \
          + list(pts) \
          + [(2*pts[-1][0] - pts[-2][0], 2*pts[-1][1] - pts[-2][1])]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i-1], ext[i], ext[i+1], ext[i+2]
        for s in range(samples_per_seg):
            t = s / samples_per_seg
            out.append(_catmull_rom(p0, p1, p2, p3, t))
    out.append(pts[-1])
    return out


def build_district_water_layer():
    """PHASE 2 — bayou main channel water surface.
    Catmull-Rom-smoothed strip following BAYOU_CENTERLINE at
    Z=BAYOU_WATER_Z. Skipped inside the riverfront preservation
    zone (the riverfront's own water mesh handles that band)."""
    smooth = _smooth_polyline(BAYOU_CENTERLINE, samples_per_seg=6)
    print(f"[graustark] PHASE 2 water — smoothed centerline: "
          f"{len(smooth)} samples")

    # For each pair of consecutive samples, emit a quad
    # ±BAYOU_HALF_W along the perpendicular at the midpoint.
    BAYOU_HALF_W = 22.0   # 44 m wide water surface
    verts, faces = [], []
    skipped_in_rf = 0
    for i in range(len(smooth) - 1):
        x0, y0 = smooth[i]
        x1, y1 = smooth[i + 1]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        # Skip segments whose midpoint sits inside the RF zone —
        # riverfront's own water handles that band.
        if (RF_ZONE_X[0] <= mx <= RF_ZONE_X[1]
                and RF_ZONE_Y[0] <= my <= RF_ZONE_Y[1]):
            skipped_in_rf += 1
            continue
        dx, dy = x1 - x0, y1 - y0
        seg = math.hypot(dx, dy) or 1.0
        # Perpendicular (left-hand)
        nx, ny = -dy / seg, dx / seg
        # Four corners of the quad
        ax, ay = x0 + nx * BAYOU_HALF_W, y0 + ny * BAYOU_HALF_W
        bx, by = x0 - nx * BAYOU_HALF_W, y0 - ny * BAYOU_HALF_W
        cx, cy = x1 - nx * BAYOU_HALF_W, y1 - ny * BAYOU_HALF_W
        dx_, dy_ = x1 + nx * BAYOU_HALF_W, y1 + ny * BAYOU_HALF_W
        base = len(verts)
        for vx, vy in [(ax, ay), (bx, by), (cx, cy), (dx_, dy_)]:
            verts.append((vx, vy, BAYOU_WATER_Z))
        faces.append([base + 0, base + 1, base + 2])
        faces.append([base + 0, base + 2, base + 3])

    print(f"[graustark]   {skipped_in_rf} segments skipped (in RF zone)")
    if not faces:
        print("[graustark]   no bayou water emitted")
        return None
    mesh = bpy.data.meshes.new("Graustark_BayouWater_mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    if not mesh.vertex_colors:
        mesh.vertex_colors.new(name="Col")
    layer = mesh.vertex_colors["Col"]
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            layer.data[li].color = COL_BAYOU_WATER
    obj = bpy.data.objects.new("Graustark_BayouWater", mesh)
    bpy.context.collection.objects.link(obj)
    print(f"[graustark]   bayou water mesh: {len(verts)} verts, "
          f"{len(faces)} tris")
    return obj


# ── ROAD NETWORK ────────────────────────────────────────────────
# Each corridor is (name, waypoints [(x,y,z) raised-berm height],
# half-width m, surface colour). All declared Z values are AT
# ROAD GRADE — the visible berm appears wherever local terrain
# falls below the road Z.
COL_ASPHALT = (0.16, 0.16, 0.18, 1.0)
COL_GRAVEL  = (0.50, 0.48, 0.42, 1.0)
COL_LEVEE_LANE = (0.55, 0.52, 0.42, 1.0)
COL_SHOULDER = (0.30, 0.28, 0.22, 1.0)

# Roads stay BACK from the bayou's outer levee ridges (which peak
# at d≈110 from bayou) so the berm doesn't fight the levee crest.

GRAUSTARK_ROADS = [
    # HWY 90 — east-west interstate, raised berm, crosses bayou
    # via truss bridge at Y=-360 (visible from the riverfront in
    # the far distance).
    ("HWY90", [
        (-600.0, -360.0, +3.5),
        (-400.0, -360.0, +3.5),
        (-200.0, -362.0, +3.6),
        (   0.0, -360.0, +5.0),   # truss bridge crown over bayou
        (+200.0, -358.0, +3.6),
        (+400.0, -360.0, +3.5),
        (+600.0, -360.0, +3.5),
    ], 7.5, COL_ASPHALT),
    # State Route 12 — N-S commercial spine, WEST of the bayou
    # levee ridge so it runs along the dry side of the high ground.
    ("SR12",  [
        (-180.0, +420.0, +3.0),
        (-180.0, +260.0, +3.0),
        (-180.0,    0.0, +2.5),
        (-180.0, -260.0, +3.0),
        (-180.0, -420.0, +3.0),
    ], 6.5, COL_ASPHALT),
    # River Road NORTH extension — north of the riverfront zone,
    # parallel to the bayou's west bank.
    ("RiverRd_N", [
        ( -55.0, +200.0, +1.0),    # joins riverfront's River Rd at zone edge
        ( -55.0, +280.0, +1.2),
        ( -70.0, +360.0, +1.5),
        ( -90.0, +420.0, +1.8),
    ], 4.5, COL_ASPHALT),
    # River Road SOUTH extension — south of the riverfront zone.
    ("RiverRd_S", [
        ( -55.0, -200.0, +1.0),
        ( -55.0, -280.0, +1.5),
        ( -70.0, -340.0, +2.5),
        ( -85.0, -360.0, +3.5),    # meets HWY 90 berm at truss-bridge approach
    ], 4.5, COL_ASPHALT),
    # Wharf St — east-west cross-axis from SR12 to the riverfront.
    ("WharfSt", [
        (-180.0, +50.0, +2.4),
        (-120.0, +52.0, +2.0),
        ( -55.0, +55.0, +1.0),     # ties into River Road inside RF zone edge
    ], 4.0, COL_ASPHALT),
    # Levee-crown lane — gravel road on top of the WEST levee
    # crest. Follows the bayou's natural levee at d≈+110 m WEST.
    ("LeveeCrest_W", [
        ( -60.0, +420.0, +8.0),
        ( -70.0, +260.0, +8.2),
        ( -50.0, +130.0, +8.5),
        ( -85.0,    0.0, +7.8),
        ( -60.0, -130.0, +8.2),
        ( -90.0, -270.0, +8.0),
        ( -65.0, -420.0, +7.8),
    ], 2.5, COL_LEVEE_LANE),
]


def _emit_road_strip(name, waypoints, half_w, color):
    """Build a continuous asphalt strip from a waypoint list with
    declared Z grade. Each segment is a quad ±half_w perpendicular
    to the segment direction."""
    sm = _smooth_polyline([(x, y) for x, y, _ in waypoints],
                           samples_per_seg=4)
    # Interpolate Z along the smoothed line by mapping each sample
    # back to its parametric position along the original polyline.
    def interp_z(sample_idx):
        # Each original segment contributes 4 samples; round to
        # find which segment we're on.
        seg_i = min(len(waypoints) - 2,
                    sample_idx // 4)
        t = (sample_idx - seg_i * 4) / 4.0
        z0 = waypoints[seg_i][2]
        z1 = waypoints[seg_i + 1][2]
        return z0 + (z1 - z0) * t

    verts, faces = [], []
    def on_flat(x, y):
        # (2026-10-05) a berm's declared grade floated SR12 ~3 m over
        # the riverfront zone's flat field — beside St. Jude's. On the
        # flat zone and the civic pads the strip lies on the ground.
        if RF_ZONE_X[0] <= x <= RF_ZONE_X[1] and RF_ZONE_Y[0] <= y <= RF_ZONE_Y[1]:
            return True
        return any(px0 <= x <= px1 and py0 <= y <= py1 for (px0, px1, py0, py1, _pz) in CIVIC_PADS)
    for i in range(len(sm) - 1):
        x0, y0 = sm[i]; x1, y1 = sm[i + 1]
        z0 = interp_z(i); z1 = interp_z(i + 1)
        if name != "HWY90":      # the interstate stays a raised berm
            if on_flat(x0, y0):
                z0 = terrain_surface_z(x0, y0) + 0.06
            if on_flat(x1, y1):
                z1 = terrain_surface_z(x1, y1) + 0.06
        dx, dy = x1 - x0, y1 - y0
        seg = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / seg, dx / seg
        base = len(verts)
        verts.append((x0 + nx * half_w, y0 + ny * half_w, z0))
        verts.append((x0 - nx * half_w, y0 - ny * half_w, z0))
        verts.append((x1 - nx * half_w, y1 - ny * half_w, z1))
        verts.append((x1 + nx * half_w, y1 + ny * half_w, z1))
        faces.append([base + 0, base + 1, base + 2])
        faces.append([base + 0, base + 2, base + 3])
    if not faces:
        return None
    mesh = bpy.data.meshes.new(f"Graustark_Road_{name}_mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    if not mesh.vertex_colors:
        mesh.vertex_colors.new(name="Col")
    layer = mesh.vertex_colors["Col"]
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            layer.data[li].color = color
    obj = bpy.data.objects.new(f"Graustark_Road_{name}", mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def build_district_roads():
    """PHASE 3 — major road arterials. Each road is a raised
    berm (declared Z at each waypoint) that reads as paved
    surface ABOVE local terrain. River Rd N/S join the
    riverfront's existing River Road at the preservation-zone
    edge; HWY 90 has its truss-bridge crown over the bayou."""
    print(f"[graustark] PHASE 3 roads — {len(GRAUSTARK_ROADS)} corridors")
    for name, waypoints, half_w, color in GRAUSTARK_ROADS:
        _emit_road_strip(name, waypoints, half_w, color)
        print(f"[graustark]   road {name}: "
              f"{len(waypoints)} waypoints, half_w={half_w}m")


# ── ARCANA LOCALE REGISTRY  ─────────────────────────────────────
# Coordinates for every Major Arcana exterior. See
# lore/_GRAUSTARK_ARCANA_LOCALES.md for the canon + style spec.
# Each entry: arcana name → (x, y, status). Status is one of:
#   'preserved'  — already in build_riverfront, no new build needed
#   'placed'     — placeholder geometry exists from earlier phases
#   'todo'       — coordinates locked, geometry not yet built
ARCANA_LOCALES = {
    'Fool_Diner':        ((    0.0,    0.0), 'preserved'),
    'Empress_BoatDeck':  ((    0.0,    4.0), 'preserved'),
    'Emperor_HelmCabin': ((    0.0,    9.0), 'preserved'),
    'HighPriestess_Curio': ((-320.0, +66.0), 'placed'),    # FQ row N end
    'HangedMan_Apartment': ((-320.0, +98.0), 'placed'),    # FQ row S end
    'Temperance_Lounge':  ((-310.0, +130.0), 'placed'),
    'Magician_Cathedral': ((+300.0, +380.0), 'placed'),
    'Hierophant_Church':  ((-200.0, +200.0), 'placed'),
    'Hierophant_Bandstand': ((-150.0, +120.0), 'placed'),
    'Hierophant_Armory':  ((+200.0, -340.0), 'placed'),
    'Lovers_Chapel':      ((-560.0, -120.0), 'placed'),
    'Chariot_Garage':     ((-196.0, -160.0), 'placed'),  # was -180: ON the SR12 centerline
    'Strength_Carnival':  ((-460.0, +400.0), 'placed'),
    'Hermit_Lighthouse':  (( +50.0, -380.0), 'placed'),
    'Wheel_Casino':       ((-200.0, +300.0), 'placed'),
    'Justice_Courthouse': ((-130.0, +250.0), 'placed'),
    'Death_Hospital':     ((-460.0, -340.0), 'placed'),
    'Devil_Roadhouse':    ((+260.0, -380.0), 'placed'),
    'Tower_Broadcast':    ((+400.0, +380.0), 'placed'),
    'Star_IceCo':         ((+180.0, -300.0), 'placed'),
    'Moon_DriveIn':       ((-500.0, +200.0), 'placed'),
    'Sun_Garden':         ((-120.0, +120.0), 'placed'),
    'Judgement_Cemetery': ((-360.0, -200.0), 'placed'),
    'World_FrogShop':     ((+150.0, +300.0), 'placed'),
}


def report_arcana_status():
    """Diagnostic — count locales by status for the build log."""
    by_status = {}
    for name, (_, status) in ARCANA_LOCALES.items():
        by_status[status] = by_status.get(status, 0) + 1
    print(f"[graustark] arcana locales: "
          + ", ".join(f"{k}={v}" for k, v in sorted(by_status.items())))





def _hook_hce_mesh_z():
    """Redirect HCE's mesh_z to graustark_elevation so reused HCE
    builders read our terrain rather than HCE's."""
    ht.mesh_z = lambda x, y: graustark_elevation(x, y)


# ── WESTERN SUBURBAN GRID  (Lafayette-style residential) ────────
# Houses arranged west of SR12, north of the truss-bridge HWY 90.
# Six rows × five lots = 30 lots, 40m grid spacing. Position-seeded
# palette so the neighbourhood reads as mixed era.

_LAF_PALETTES = [
    {'wall': (0.92, 0.84, 0.62, 1.0), 'roof': (0.32, 0.18, 0.14, 1.0)},  # yellow + brown
    {'wall': (0.86, 0.78, 0.74, 1.0), 'roof': (0.42, 0.30, 0.22, 1.0)},  # cream + chocolate
    {'wall': (0.72, 0.84, 0.74, 1.0), 'roof': (0.32, 0.30, 0.26, 1.0)},  # sage + slate
    {'wall': (0.96, 0.92, 0.84, 1.0), 'roof': (0.18, 0.18, 0.22, 1.0)},  # white + black tin
    {'wall': (0.80, 0.66, 0.52, 1.0), 'roof': (0.46, 0.32, 0.20, 1.0)},  # tan + dark brown
    {'wall': (0.66, 0.72, 0.84, 1.0), 'roof': (0.38, 0.28, 0.22, 1.0)},  # pale blue + brown
]


def _build_western_residential():
    """30-lot Lafayette suburban grid west of SR12, on the dry
    side of the west levee ridge. Uses HCE's _build_suburban_house
    with Louisiana palettes."""
    print("[graustark]   western residential — 30 lots")
    LOT_GRID_X = [-540, -480, -420, -360, -300]   # 5 cols, 60m
    LOT_GRID_Y = [+360, +290, +220, +150, +80, +10]  # 6 rows, 70m apart
    count = 0
    for ri, gy in enumerate(LOT_GRID_Y):
        for ci, gx in enumerate(LOT_GRID_X):
            # Skip a few lots for parks / empty space
            if (ri == 2 and ci == 2) or (ri == 4 and ci == 4):
                continue
            seed = (abs(int(gx * 7) + int(gy * 11))) % 100
            pal_i = seed % len(_LAF_PALETTES)
            facing = '-Y' if ri % 2 == 0 else '+Y'
            gz = graustark_elevation(gx, gy)
            ht._build_suburban_house(
                f"Graustark_West_House_R{ri}_C{ci}",
                gx, gy, gz, facing=facing,
                palette=_LAF_PALETTES[pal_i])
            count += 1
    print(f"[graustark]     placed {count} western houses")


# ── CYPRESS TREES along the bayou ──────────────────────────────
COL_CYPRESS_TRUNK = (0.30, 0.22, 0.16, 1.0)
COL_CYPRESS_CANOPY = (0.30, 0.42, 0.28, 1.0)
COL_SPANISH_MOSS  = (0.52, 0.56, 0.46, 1.0)


def _emit_cypress(name, cx, cy, cz):
    """Single cypress: stubby trunk, broad layered canopy, hint
    of Spanish moss draped underneath. Reuses HCE's low-poly
    primitives so the tri-count stays comparable to HCE trees."""
    trunk_h = 5.5
    canopy_r = 3.2
    ht._make_cyl_local(f"{name}_Trunk",
                       (cx, cy, cz + trunk_h / 2),
                       0.35, trunk_h, COL_CYPRESS_TRUNK, segments=6)
    # Two stacked canopy spheres for the wider cypress profile
    ht._make_sphere_low_local(
        f"{name}_Canopy_Lo",
        (cx, cy, cz + trunk_h + canopy_r * 0.4),
        canopy_r, COL_CYPRESS_CANOPY, rings=3, segments=8)
    ht._make_sphere_low_local(
        f"{name}_Canopy_Hi",
        (cx, cy, cz + trunk_h + canopy_r * 1.1),
        canopy_r * 0.78, COL_CYPRESS_CANOPY, rings=3, segments=8)
    # Spanish moss — small dangling sphere under the canopy
    ht._make_sphere_low_local(
        f"{name}_Moss",
        (cx + 0.6, cy, cz + trunk_h + canopy_r * 0.2),
        0.5, COL_SPANISH_MOSS, rings=2, segments=6)


def _build_bayou_cypress_groves():
    """Cypress trees scattered along the bayou centerline, planted
    in the tidal mud-flat band (d=10..30m from bayou) where they
    grow in real delta wetlands. Skipped inside the RF zone."""
    sm = _smooth_polyline(BAYOU_CENTERLINE, samples_per_seg=4)
    count = 0
    for i, (sx, sy) in enumerate(sm):
        # Plant ON the tidal flat — d ≈ 18m perpendicular to centerline.
        # Compute perpendicular at this sample.
        if i + 1 < len(sm):
            x1, y1 = sm[i + 1]
        else:
            x1, y1 = sm[i - 1]
        dx, dy = x1 - sx, y1 - sy
        seg = math.hypot(dx, dy) or 1
        nx, ny = -dy / seg, dx / seg
        for side_sgn in (-1, +1):
            tx = sx + nx * 18 * side_sgn
            ty = sy + ny * 18 * side_sgn
            # Skip if inside RF zone (riverfront has its own cypress
            # already in build_bayou)
            if (RF_ZONE_X[0] <= tx <= RF_ZONE_X[1]
                    and RF_ZONE_Y[0] <= ty <= RF_ZONE_Y[1]):
                continue
            # Plant on the tidal flat — Z is local terrain
            tz = graustark_elevation(tx, ty)
            # Skip if we landed in deep water
            if tz < -1.5:
                continue
            # Position-seeded skip so the groves aren't perfectly
            # regular (only place a tree at ~70% of candidate spots)
            seed = (abs(int(tx * 13) + int(ty * 17))) % 100
            if seed > 70:
                continue
            _emit_cypress(f"Graustark_Cypress_{i}_{side_sgn:+d}",
                          tx, ty, tz)
            count += 1
    print(f"[graustark]   cypress trees along bayou: {count} placed")


# ── RAISED COTTAGE  (Lafayette signature on cypress stilts) ─────
# Distinctive delta-town building type. Single-story shotgun
# proportions, ~6m wide × 12m deep, sitting on 6-8 visible cypress
# pilings with 1.8-2.5m crawl space, full-width front porch,
# low-pitch hipped or gabled roof in standing-seam tin.

# Pastel weathered wall colours — the Lafayette look.
_COTTAGE_PALETTES = [
    {'wall': (0.96, 0.92, 0.74, 1.0), 'trim': (0.94, 0.94, 0.92, 1.0),
     'roof': (0.62, 0.64, 0.66, 1.0)},  # pale yellow + tin
    {'wall': (0.92, 0.74, 0.76, 1.0), 'trim': (0.96, 0.94, 0.92, 1.0),
     'roof': (0.58, 0.60, 0.60, 1.0)},  # soft pink + tin
    {'wall': (0.68, 0.78, 0.84, 1.0), 'trim': (0.96, 0.94, 0.92, 1.0),
     'roof': (0.56, 0.58, 0.58, 1.0)},  # pale blue-grey + tin
    {'wall': (0.78, 0.88, 0.78, 1.0), 'trim': (0.94, 0.92, 0.88, 1.0),
     'roof': (0.60, 0.62, 0.62, 1.0)},  # mint + tin
    {'wall': (0.90, 0.86, 0.78, 1.0), 'trim': (0.92, 0.74, 0.42, 1.0),
     'roof': (0.46, 0.42, 0.38, 1.0)},  # cream + ochre trim + dark tin
]
COL_PILING = (0.30, 0.22, 0.16, 1.0)        # cypress wood
COL_PORCH_FLOOR = (0.55, 0.42, 0.30, 1.0)


def _build_raised_cottage(name, cx, cy, ground_z, facing='-Y',
                           palette_idx=0):
    """Shotgun-style Lafayette cottage on stilts. The body floats
    1.8-2.5m above grade on visible cypress pilings."""
    pal = _COTTAGE_PALETTES[palette_idx % len(_COTTAGE_PALETTES)]
    col_wall = pal['wall']
    col_trim = pal['trim']
    col_roof = pal['roof']

    # Facing axis
    fx, fy = 0, 0
    if   facing == '-Y': fy = -1
    elif facing == '+Y': fy = +1
    elif facing == '-X': fx = -1
    elif facing == '+X': fx = +1
    px, py = -fy, fx     # perpendicular (right hand)

    # Footprint
    body_w = 6.0           # narrow (perpendicular to facing)
    body_d = 12.0          # deep (along facing axis, shotgun length)
    body_h = 2.8
    crawl_h = 2.1          # piling height (visible crawl)
    porch_d = 1.6
    roof_h = 1.4
    eave_overhang = 0.50

    # Body orientation: if facing is along Y, body_d runs along Y;
    # if facing is along X, body_d runs along X.
    if abs(fx) > 0.5:
        size_xy = (body_d, body_w)
    else:
        size_xy = (body_w, body_d)
    body_cx, body_cy = cx, cy
    body_z = ground_z + crawl_h + body_h / 2

    # ── Pilings (6 cypress posts, 3 each side along facing axis) ──
    n_piles = 3
    for i in range(n_piles):
        # Distribute along facing axis from -body_d/2+0.6 to +body_d/2-0.6
        t = -1 + 2 * i / (n_piles - 1) if n_piles > 1 else 0
        along = t * (body_d / 2 - 0.6)
        for side in (-1, +1):
            perp = side * (body_w / 2 - 0.3)
            if abs(fx) > 0.5:
                pcx = cx + along
                pcy = cy + perp
            else:
                pcx = cx + perp
                pcy = cy + along
            ht._make_box_local(
                f"{name}_Piling_{i}_{side:+d}",
                (pcx, pcy, ground_z + crawl_h / 2),
                (0.28, 0.28, crawl_h), COL_PILING)

    # ── Body ───────────────────────────────────────────────────
    ht._make_box_local(
        f"{name}_Body",
        (body_cx, body_cy, body_z),
        (size_xy[0], size_xy[1], body_h), col_wall)

    # Floor underside (visible from below, planks)
    floor_z = ground_z + crawl_h
    ht._make_box_local(
        f"{name}_Floor",
        (body_cx, body_cy, floor_z - 0.04),
        (size_xy[0] + 0.08, size_xy[1] + 0.08, 0.08), col_trim)

    # ── Porch ──────────────────────────────────────────────────
    # Front face is at -fx, -fy direction from center
    porch_along = -(body_d / 2 + porch_d / 2)
    if abs(fx) > 0.5:
        porch_cx = cx + porch_along * fx
        porch_cy = cy
        porch_size = (porch_d, body_w, 0.10)
    else:
        porch_cx = cx
        porch_cy = cy + porch_along * fy
        porch_size = (body_w, porch_d, 0.10)
    ht._make_box_local(
        f"{name}_Porch_Deck",
        (porch_cx, porch_cy, floor_z + 0.05),
        porch_size, COL_PORCH_FLOOR)

    # Porch railing posts — 4 along the front edge
    front_edge_along = -(body_d / 2 + porch_d)
    for j in range(4):
        t = -1 + 2 * j / 3
        side = t * (body_w / 2 - 0.2)
        if abs(fx) > 0.5:
            rx = cx + front_edge_along * fx
            ry = cy + side
        else:
            rx = cx + side
            ry = cy + front_edge_along * fy
        ht._make_box_local(
            f"{name}_Porch_Post_{j}",
            (rx, ry, floor_z + 0.10 + 1.10 / 2),
            (0.14, 0.14, 1.10), col_trim)

    # ── Roof — low-pitch hipped (4-sided wedge) ────────────────
    # Built as two prism halves so it reads as hipped from any
    # angle. For simplicity, use a stretched pyramid: top box at
    # half-size, sloping faces baked in.
    eave_z = body_z + body_h / 2
    roof_apex_z = eave_z + roof_h
    # Top ridge box (small, oriented along body_d)
    if abs(fx) > 0.5:
        ridge_size = (body_d * 0.50, 0.4, 0.20)
    else:
        ridge_size = (0.4, body_d * 0.50, 0.20)
    ht._make_box_local(
        f"{name}_Roof_Ridge",
        (cx, cy, roof_apex_z),
        ridge_size, col_roof)
    # Eaves on the four sides — flat skirt
    ht._make_box_local(
        f"{name}_Roof_Eaves",
        (cx, cy, eave_z + roof_h * 0.35),
        (size_xy[0] + eave_overhang * 2,
         size_xy[1] + eave_overhang * 2, roof_h * 0.30),
        col_roof)

    # Front door
    door_z = floor_z + 1.0
    door_along = -(body_d / 2 - 0.05)
    if abs(fx) > 0.5:
        dcx = cx + door_along * fx
        dcy = cy
        dsize = (0.10, 0.95, 2.10)
    else:
        dcx = cx
        dcy = cy + door_along * fy
        dsize = (0.95, 0.10, 2.10)
    ht._make_box_local(
        f"{name}_Door",
        (dcx, dcy, door_z),
        dsize, (0.46, 0.30, 0.22, 1.0))


def _build_levee_cottages():
    """Cottages on stilts along the WEST levee crest lane. The
    high ground gives them dry feet; the bayou view defines the
    front porch direction."""
    print("[graustark]   levee-crest raised cottages")
    # Place along the LeveeCrest_W road's smoothed polyline,
    # alternating sides (porch facing the bayou ≈ east).
    levee_road = next(r for r in GRAUSTARK_ROADS if r[0] == 'LeveeCrest_W')
    sm = _smooth_polyline([(w[0], w[1]) for w in levee_road[1]],
                          samples_per_seg=8)
    count = 0
    for i in range(0, len(sm), 3):       # roughly every 3rd sample
        sx, sy = sm[i]
        # Skip if too close to riverfront zone
        if (RF_ZONE_X[0] - 30 <= sx <= RF_ZONE_X[1] + 30
                and RF_ZONE_Y[0] - 30 <= sy <= RF_ZONE_Y[1] + 30):
            continue
        # Place 18m east of the road (toward the bayou)
        # Find perpendicular at this sample
        if i + 1 < len(sm):
            x1, y1 = sm[i + 1]
        else:
            x1, y1 = sm[i - 1]
        dx, dy = x1 - sx, y1 - sy
        seg = math.hypot(dx, dy) or 1
        nx, ny = -dy / seg, dx / seg
        # East side
        cx = sx + nx * 22
        cy = sy + ny * 22
        gz = graustark_elevation(cx, cy)
        # Skip if we'd land in wet/below-sea-level ground
        if gz < +1.0:
            continue
        seed = (abs(int(cx * 19) + int(cy * 23))) % 100
        _build_raised_cottage(
            f"Graustark_LeveeCottage_{i}",
            cx, cy, gz, facing='+X',     # porch toward bayou
            palette_idx=seed % len(_COTTAGE_PALETTES))
        count += 1
    print(f"[graustark]     placed {count} levee-crest cottages")


# ── FACADE BLOCKS  (film-set theory — fronts detailed, backs cheated) ──
# Each "block" is a short row of facade-detailed buildings. The
# back walls and roofs are simplified because the player only
# ever walks the front. Two blocks: French Quarter (NOLA flavour)
# anchoring the restaurant, and a Montreal block tucked into the
# NE corner.

_FQ_PALETTES = [
    {'wall': (0.94, 0.78, 0.66, 1.0), 'trim': (0.96, 0.94, 0.86, 1.0),
     'iron': (0.10, 0.08, 0.08, 1.0)},  # peach + cream
    {'wall': (0.96, 0.88, 0.62, 1.0), 'trim': (0.92, 0.90, 0.84, 1.0),
     'iron': (0.10, 0.08, 0.08, 1.0)},  # yellow ochre
    {'wall': (0.86, 0.66, 0.62, 1.0), 'trim': (0.96, 0.92, 0.86, 1.0),
     'iron': (0.10, 0.08, 0.08, 1.0)},  # faded rose
    {'wall': (0.76, 0.78, 0.66, 1.0), 'trim': (0.94, 0.92, 0.84, 1.0),
     'iron': (0.10, 0.08, 0.08, 1.0)},  # sage
    {'wall': (0.94, 0.86, 0.74, 1.0), 'trim': (0.86, 0.70, 0.42, 1.0),
     'iron': (0.10, 0.08, 0.08, 1.0)},  # cream + ochre trim
]
_MONTREAL_PALETTES = [
    {'wall': (0.62, 0.36, 0.28, 1.0), 'trim': (0.94, 0.92, 0.86, 1.0),
     'roof': (0.22, 0.20, 0.20, 1.0)},  # red brick + cream + slate
    {'wall': (0.74, 0.70, 0.62, 1.0), 'trim': (0.96, 0.94, 0.88, 1.0),
     'roof': (0.18, 0.18, 0.20, 1.0)},  # limestone grey
    {'wall': (0.52, 0.40, 0.32, 1.0), 'trim': (0.94, 0.92, 0.84, 1.0),
     'roof': (0.20, 0.18, 0.22, 1.0)},  # darker brick
    {'wall': (0.66, 0.62, 0.54, 1.0), 'trim': (0.96, 0.92, 0.84, 1.0),
     'roof': (0.18, 0.16, 0.16, 1.0)},  # warm limestone
]

COL_FQ_BALCONY_FLOOR = (0.18, 0.14, 0.10, 1.0)
COL_FQ_WINDOW = (0.18, 0.22, 0.30, 1.0)
COL_RESTAURANT_SIGN = (0.82, 0.32, 0.28, 1.0)
COL_RESTAURANT_TEXT = (0.96, 0.92, 0.74, 1.0)


def _build_fq_rowhouse(name, cx, cy, ground_z, facing, palette,
                       has_restaurant=False, idx=0):
    """One French Quarter row house. 2-storey, pastel stucco, full-
    width wrought-iron balcony, tall arched window pattern. Faces
    the street; back wall is flat to save tris (film-set cheat)."""
    fx, fy = 0, 0
    if facing == '-Y': fy = -1
    elif facing == '+Y': fy = +1
    elif facing == '-X': fx = -1
    elif facing == '+X': fx = +1
    px, py = -fy, fx
    W, D, H = 7.0, 10.0, 7.8

    if abs(fx) > 0.5:
        size = (D, W, H)
    else:
        size = (W, D, H)
    body_z = ground_z + H / 2
    # Body block
    ht._make_box_local(f"{name}_Body",
                       (cx, cy, body_z),
                       size, palette['wall'])
    # Lower trim band (between ground floor and balcony)
    band_z = ground_z + 3.8
    if abs(fx) > 0.5:
        band_size = (D + 0.05, W + 0.30, 0.20)
    else:
        band_size = (W + 0.30, D + 0.05, 0.20)
    ht._make_box_local(f"{name}_Band",
                       (cx, cy, band_z), band_size, palette['trim'])
    # Roofline cornice
    cornice_z = ground_z + H - 0.10
    ht._make_box_local(f"{name}_Cornice",
                       (cx, cy, cornice_z),
                       (size[0] + 0.30, size[1] + 0.30, 0.20),
                       palette['trim'])

    # ── BALCONY  (wrought iron, full street-facing width) ─────
    front_along = -(D / 2 + 0.5)
    if abs(fx) > 0.5:
        bcx = cx + front_along * fx
        bcy = cy
        bsize_floor = (1.0, W, 0.12)
    else:
        bcx = cx
        bcy = cy + front_along * fy
        bsize_floor = (W, 1.0, 0.12)
    ht._make_box_local(f"{name}_BalconyFloor",
                       (bcx, bcy, band_z + 0.20),
                       bsize_floor, COL_FQ_BALCONY_FLOOR)
    # Iron railing — thin top rail + posts
    rail_z = band_z + 0.20 + 0.55
    ht._make_box_local(f"{name}_BalconyRail",
                       (bcx, bcy, rail_z),
                       (bsize_floor[0] * 0.98,
                        bsize_floor[1] * 0.98, 0.05),
                       palette['iron'])
    # Iron support brackets dropping from underside (pure decor)
    for s in range(3):
        t = -1 + 2 * s / 2
        if abs(fx) > 0.5:
            bx = bcx; by_ = bcy + t * (W / 2 - 0.5)
        else:
            bx = bcx + t * (W / 2 - 0.5); by_ = bcy
        ht._make_box_local(f"{name}_BalconyBracket_{s}",
                           (bx, by_, band_z + 0.08),
                           (0.10, 0.10, 0.30), palette['iron'])

    # ── WINDOWS  (tall narrow on the upper floor) ─────────────
    win_h = 1.80
    win_w = 0.55
    win_z = band_z + 0.20 + win_h / 2 + 0.30
    # Three windows on the upper floor street face
    front_face_along = -(D / 2 + 0.02)
    for w in range(3):
        t = -1 + 2 * w / 2
        if abs(fx) > 0.5:
            wx = cx + front_face_along * fx
            wy = cy + t * (W / 2 - 0.7)
            wsize = (0.05, win_w, win_h)
        else:
            wx = cx + t * (W / 2 - 0.7)
            wy = cy + front_face_along * fy
            wsize = (win_w, 0.05, win_h)
        ht._make_box_local(f"{name}_Window_Up_{w}",
                           (wx, wy, win_z), wsize, COL_FQ_WINDOW)

    # Ground-floor storefront / door
    if abs(fx) > 0.5:
        dwx = cx + front_face_along * fx
        dwy = cy
        dwsize = (0.05, W * 0.65, 2.40)
    else:
        dwx = cx
        dwy = cy + front_face_along * fy
        dwsize = (W * 0.65, 0.05, 2.40)
    ht._make_box_local(f"{name}_Storefront",
                       (dwx, dwy, ground_z + 1.20),
                       dwsize, COL_FQ_WINDOW)

    # ── RESTAURANT SIGN  (only on the marked building) ────────
    if has_restaurant:
        sign_z = ground_z + 3.20
        sign_h = 0.6
        sign_w = W * 0.55
        if abs(fx) > 0.5:
            scx = cx + front_face_along * 1.05 * fx
            scy = cy
            ss = (0.20, sign_w, sign_h)
        else:
            scx = cx
            scy = cy + front_face_along * 1.05 * fy
            ss = (sign_w, 0.20, sign_h)
        ht._make_box_local(f"{name}_RestaurantSign",
                           (scx, scy, sign_z), ss,
                           COL_RESTAURANT_SIGN)


def _build_french_quarter_block():
    """Compact 5-building French Quarter row on a side street off
    of Wharf St. The restaurant occupies the middle building."""
    print("[graustark]   french quarter block")
    block_cx = -320.0
    block_cy = +90.0      # north of Wharf St
    # 5 buildings in a row along Y, all facing -X (street to the west)
    spacing_y = 8.0       # adjacent buildings touch
    for i in range(5):
        bx = block_cx + 0.0
        by = block_cy + (i - 2) * spacing_y
        gz = graustark_elevation(bx, by)
        pal = _FQ_PALETTES[i % len(_FQ_PALETTES)]
        _build_fq_rowhouse(
            f"Graustark_FQ_Row_{i}", bx, by, gz,
            facing='-X',                # street is to the west
            palette=pal,
            has_restaurant=(i == 2),    # middle = restaurant
            idx=i)
    # Street strip in front (cobblestone hint)
    street_cx = block_cx - 10.0
    street_cy = block_cy
    ht._make_box_local("Graustark_FQ_Street",
                       (street_cx, street_cy,
                        graustark_elevation(street_cx, street_cy) + 0.02),
                       (8.0, 5 * spacing_y + 4.0, 0.04),
                       (0.32, 0.30, 0.30, 1.0))
    print(f"[graustark]     placed 5 FQ row buildings "
          f"(restaurant at i=2)")


def _build_montreal_rowhouse(name, cx, cy, ground_z, facing, palette):
    """Montreal-style row house: limestone/brick body + mansard
    roof + dormer windows + outdoor staircase."""
    fx, fy = 0, 0
    if facing == '-Y': fy = -1
    elif facing == '+Y': fy = +1
    elif facing == '-X': fx = -1
    elif facing == '+X': fx = +1
    W, D, body_H = 8.0, 11.0, 6.5
    mansard_H = 2.5

    if abs(fx) > 0.5:
        body_size = (D, W, body_H)
    else:
        body_size = (W, D, body_H)
    body_z = ground_z + body_H / 2
    ht._make_box_local(f"{name}_Body",
                       (cx, cy, body_z), body_size, palette['wall'])
    # Mansard roof — taller wedge on top, slightly inset on sides
    mansard_z = ground_z + body_H + mansard_H / 2
    if abs(fx) > 0.5:
        mansard_size = (D * 0.98, W * 0.85, mansard_H)
    else:
        mansard_size = (W * 0.85, D * 0.98, mansard_H)
    ht._make_box_local(f"{name}_Mansard",
                       (cx, cy, mansard_z), mansard_size,
                       palette['roof'])
    # Dormer — small box on the mansard front
    front_along = -(D / 2 + 0.01)
    dormer_z = ground_z + body_H + 1.4
    if abs(fx) > 0.5:
        dox = cx + front_along * fx
        doy = cy
        dosize = (0.40, 1.20, 1.40)
    else:
        dox = cx
        doy = cy + front_along * fy
        dosize = (1.20, 0.40, 1.40)
    ht._make_box_local(f"{name}_Dormer",
                       (dox, doy, dormer_z),
                       dosize, palette['roof'])
    # Tall narrow windows — 4 on upper floor
    win_z = ground_z + body_H * 0.75
    for w in range(4):
        t = -1 + 2 * w / 3
        if abs(fx) > 0.5:
            wx = cx + front_along * fx
            wy = cy + t * (W / 2 - 0.6)
            ws = (0.05, 0.50, 1.30)
        else:
            wx = cx + t * (W / 2 - 0.6)
            wy = cy + front_along * fy
            ws = (0.50, 0.05, 1.30)
        ht._make_box_local(f"{name}_Win_Up_{w}",
                           (wx, wy, win_z), ws, COL_FQ_WINDOW)
    # External staircase up to second-floor entrance (Montreal trademark)
    stair_along = -(D / 2 + 0.8)
    for s in range(4):
        # solid steps (2026-09-08: 0.3 m slabs with air between) — the
        # first to the ground, each next one riser-high on the last
        st_h = 0.65 if s == 0 else 0.50
        st_z = ground_z + 0.65 + s * 0.5 - st_h / 2.0
        if abs(fx) > 0.5:
            sx = cx + stair_along * fx
            sy = cy + (W / 2 - 1.0)
            ss = (1.2 - s * 0.2, 0.8, st_h)
        else:
            sx = cx + (W / 2 - 1.0)
            sy = cy + stair_along * fy
            ss = (0.8, 1.2 - s * 0.2, st_h)
        ht._make_box_local(f"{name}_Stair_{s}",
                           (sx, sy, st_z), ss, palette['trim'])


def _build_montreal_block():
    """Montreal block tucked into the NE corner — limestone +
    brick row houses with mansard roofs + outdoor staircases."""
    print("[graustark]   montreal block (NE corner)")
    block_cx = +480.0
    block_cy = +330.0
    spacing_x = 9.5
    for i in range(4):
        bx = block_cx + (i - 1.5) * spacing_x
        by = block_cy
        gz = graustark_elevation(bx, by)
        pal = _MONTREAL_PALETTES[i % len(_MONTREAL_PALETTES)]
        _build_montreal_rowhouse(
            f"Graustark_Montreal_Row_{i}", bx, by, gz,
            facing='-Y', palette=pal)
    # Cobblestone street strip in front
    street_cy = block_cy - 11.0
    ht._make_box_local("Graustark_Montreal_Street",
                       (block_cx, street_cy,
                        graustark_elevation(block_cx, street_cy) + 0.02),
                       (4 * spacing_x + 2.0, 5.0, 0.04),
                       (0.34, 0.32, 0.30, 1.0))
    print(f"[graustark]     placed 4 Montreal row buildings")


# ── ARCANA EXTERIORS (priority-1 build order) ───────────────────
# Each builder lays one canonical narrative-locale building at
# its ARCANA_LOCALES coordinates. All use ht._make_*_local
# primitives so the geometry ships in the same vertex-colour
# pipeline as everything else.

COL_BRICK_RED       = (0.50, 0.32, 0.26, 1.0)
COL_BRICK_DARK      = (0.36, 0.24, 0.20, 1.0)
COL_TIN_RUSTED      = (0.42, 0.36, 0.28, 1.0)
COL_TIN_FRESH       = (0.60, 0.62, 0.64, 1.0)
COL_SHEET_METAL     = (0.46, 0.46, 0.44, 1.0)
COL_LIMESTONE       = (0.78, 0.74, 0.66, 1.0)
COL_STUCCO_WHITE    = (0.88, 0.84, 0.78, 1.0)
COL_STUCCO_CREAM    = (0.92, 0.86, 0.74, 1.0)
COL_CONCRETE        = (0.68, 0.66, 0.62, 1.0)
COL_GLASS_DARK      = (0.18, 0.22, 0.30, 1.0)
COL_NEON_RED        = (0.92, 0.20, 0.18, 1.0)
COL_NEON_PINK       = (0.95, 0.42, 0.62, 1.0)
COL_DOOR_DARK       = (0.32, 0.22, 0.18, 1.0)
COL_BLACK_IRON      = (0.10, 0.08, 0.08, 1.0)


def _build_magician_cathedral():
    """The Cathedral of Rust and Code — Frasier's converted 1920s
    warehouse. Brick body with buttresses + pitched corrugated tin
    roof, boarded arched windows on the long sides, antenna farm +
    satellite dish on the roof + roof-line vent stacks. Must read
    from anywhere in town as a silhouette anchor for the NE."""
    print("[graustark]   Magician — Cathedral of Rust and Code")
    cx, cy = ARCANA_LOCALES['Magician_Cathedral'][0]
    gz = graustark_elevation(cx, cy)
    W, D, H = 22.0, 42.0, 11.0
    # Main warehouse body
    ht._make_box_local("Magician_Cath_Body",
                       (cx, cy, gz + H / 2),
                       (W, D, H), COL_BRICK_RED)
    # Brick course bands — 3 narrow horizontal stripes (darker brick)
    for i, bz in enumerate([3.5, 6.5, 9.5]):
        ht._make_box_local(
            f"Magician_Cath_Band_{i}",
            (cx, cy, gz + bz),
            (W + 0.05, D + 0.05, 0.20), COL_BRICK_DARK)
    # Buttresses — 5 on each long side, project 0.6m
    for side_sgn in (-1, +1):
        for b in range(5):
            t = -1 + 2 * b / 4
            bx = cx + t * (W / 2 - 1.8)
            by_ = cy + side_sgn * (D / 2 + 0.35)
            # Tapered buttress (two stacked boxes — wider base)
            ht._make_box_local(
                f"Magician_Cath_Buttress_Lo_{side_sgn:+d}_{b}",
                (bx, by_, gz + 4.5),
                (1.6, 1.0, 9.0), COL_BRICK_DARK)
            ht._make_box_local(
                f"Magician_Cath_Buttress_Hi_{side_sgn:+d}_{b}",
                (bx, by_ - side_sgn * 0.25, gz + 10.0),
                (1.2, 0.6, 2.5), COL_BRICK_DARK)
    # Pitched roof — flat ridge box + sloped overhanging eaves
    ridge_z = gz + H + 2.5
    ht._make_box_local("Magician_Cath_Roof_Ridge",
                       (cx, cy, ridge_z),
                       (W * 0.30, D * 0.96, 0.40), COL_TIN_RUSTED)
    ht._make_box_local("Magician_Cath_Roof_Plate",
                       (cx, cy, gz + H + 0.6),
                       (W + 1.2, D + 0.4, 1.2), COL_TIN_RUSTED)
    # Arched windows boarded with sheet metal — one in each of the four gaps
    # between the buttresses (2026-12-24: six were dealt out over twice the
    # wall's length, so three hung in the air past the corner)
    for side_sgn in (-1, +1):
        side_y = cy + side_sgn * (D / 2 + 0.05)
        for w in range(4):
            # Slot between buttresses
            t = -1 + (2 * w + 1) / 4
            wx = cx + t * (W / 2 - 1.8)
            ht._make_box_local(
                f"Magician_Cath_Window_{side_sgn:+d}_{w}",
                (wx, side_y, gz + 5.5),
                (2.4, 0.10, 5.0), COL_SHEET_METAL)
            # Window frame (lighter brick around it)
            ht._make_box_local(
                f"Magician_Cath_WinFrame_{side_sgn:+d}_{w}",
                (wx, side_y, gz + 5.5),
                (2.8, 0.12, 5.4), (0.62, 0.42, 0.34, 1.0))
            ht._make_box_local(
                f"Magician_Cath_Window_{side_sgn:+d}_{w}_inner",
                (wx, side_y + side_sgn * 0.02, gz + 5.5),
                (2.4, 0.10, 5.0), COL_SHEET_METAL)
    # Tall arched window front + back (gable end)
    for end_sgn in (-1, +1):
        ht._make_box_local(
            f"Magician_Cath_GableWindow_{end_sgn:+d}",
            (cx + end_sgn * (W / 2 + 0.05), cy, gz + 7.0),
            (0.10, 5.0, 7.0), COL_SHEET_METAL)
    # Office addition on the front (W gable)
    off_W, off_D, off_H = 8.0, 6.0, 3.5
    off_cx = cx - W / 2 - off_W / 2
    off_cy = cy + 6.0
    ht._make_box_local("Magician_Cath_Office",
                       (off_cx, off_cy, gz + off_H / 2),
                       (off_W, off_D, off_H), COL_BRICK_DARK)
    ht._make_box_local("Magician_Cath_Office_Roof",
                       (off_cx, off_cy, gz + off_H + 0.10),
                       (off_W + 0.3, off_D + 0.3, 0.20),
                       COL_TIN_RUSTED)
    # Office door
    ht._make_box_local("Magician_Cath_Office_Door",
                       (off_cx, off_cy - off_D / 2 - 0.05, gz + 1.0),
                       (1.0, 0.10, 2.0), COL_DOOR_DARK)
    # Antenna farm on the main roof — 4 tall poles
    for i in range(4):
        ax = cx + (-1.5 + i) * 3.5
        ay = cy + (D / 2 - 4.0)
        ht._make_cyl_local(
            f"Magician_Cath_Antenna_{i}",
            (ax, ay, ridge_z + 4.0), 0.06, 8.0,
            COL_BLACK_IRON, segments=4)
    # Cross-bracing struts between antennas (just suggestion of structure)
    for i in range(3):
        ax0 = cx + (-1.5 + i) * 3.5
        ax1 = cx + (-1.5 + i + 1) * 3.5
        ht._make_box_local(
            f"Magician_Cath_AntStrut_{i}",
            ((ax0 + ax1) / 2, cy + (D / 2 - 4.0), ridge_z + 6.0),
            (3.5, 0.06, 0.06), COL_BLACK_IRON)
    # Satellite dish — large disc tilted skyward
    ht._make_sphere_low_local(
        "Magician_Cath_SatDish_Bowl",
        (cx + 5.0, cy - D / 2 + 4.0, ridge_z + 1.8),
        1.6, COL_SHEET_METAL, rings=2, segments=8)
    ht._make_cyl_local(
        "Magician_Cath_SatDish_Mast",
        (cx + 5.0, cy - D / 2 + 4.0, ridge_z + 0.9),
        0.08, 1.8, COL_BLACK_IRON, segments=4)
    # Three small dish receivers for the antenna farm
    for i, (ox, oy) in enumerate([(-4.0, -3.0), (-2.0, +2.0), (+3.0, +1.0)]):
        ht._make_sphere_low_local(
            f"Magician_Cath_SmallDish_{i}",
            (cx + ox, cy + oy, ridge_z + 1.6),
            0.6, COL_SHEET_METAL, rings=2, segments=6)
    # Chimney — masonry stack
    ht._make_box_local("Magician_Cath_Chimney",
                       (cx - W / 2 + 2.0, cy + D / 2 - 3.0,
                        ridge_z + 1.5),
                       (1.2, 1.2, 5.0), COL_BRICK_DARK)
    # Chimney cap
    ht._make_box_local("Magician_Cath_ChimneyCap",
                       (cx - W / 2 + 2.0, cy + D / 2 - 3.0,
                        ridge_z + 4.1),
                       (1.5, 1.5, 0.25), (0.30, 0.28, 0.24, 1.0))
    # Two roof vent stacks
    for i, ox in enumerate([-5.0, +5.0]):
        ht._make_cyl_local(
            f"Magician_Cath_Vent_{i}",
            (cx + ox, cy, ridge_z + 1.2),
            0.30, 2.4, COL_BLACK_IRON, segments=6)


def _build_hierophant_church():
    """St Jude's Catholic Church — Lafayette parish church, stucco
    + single steeple + hipped tin roof + rectory beside. Centerpiece
    of the Sunday-circuit narrative."""
    print("[graustark]   Hierophant — St Jude's")
    cx, cy = ARCANA_LOCALES['Hierophant_Church'][0]
    gz = graustark_elevation(cx, cy)
    # Stepped base
    ht._make_box_local("Hier_Church_Base",
                       (cx, cy, gz + 0.25),
                       (17.0, 29.0, 0.50), COL_LIMESTONE)
    # Nave
    W, D, H = 16.0, 28.0, 8.5
    ht._make_box_local("Hier_Church_Nave",
                       (cx, cy, gz + H / 2 + 0.50),
                       (W, D, H), COL_STUCCO_WHITE)
    # (2026-10-05, the Hierophant pass) THE FRONT, rebuilt: the steeple's
    # 5 m base used to stand as a solid block over the entrance — the
    # door, the portico's roof and columns and all three steps were
    # inside it. Now: a gable roof over the nave; the tower stands over
    # an open entry (two piers + a lintel, the doors at the back of the
    # recess on the nave front); a portico on two columns in front of it;
    # two steps down to the front walk.
    from _props.geometry import make_gable as _mg
    _mg("Hier_Church_Roof", (cx, cy, gz + H + 0.5 + 2.0), (W + 0.8, D + 0.8, 4.0), COL_TIN_FRESH,
        ridge_axis='Y')
    front_y = cy - D / 2                       # nave front face (186)
    ty0, ty1 = front_y - 3.6, front_y          # the tower's depth
    tcy = (ty0 + ty1) / 2.0
    for s_ in (-1, +1):
        ht._make_box_local(f"Hier_Church_Tower_Pier_{s_:+d}",
                           (cx + s_ * 1.75, tcy, gz + 3.0), (1.5, 3.6, 6.0), COL_STUCCO_WHITE)
    ht._make_box_local("Hier_Church_Tower_Lintel", (cx, tcy, gz + 4.8), (2.0, 3.6, 2.4), COL_STUCCO_WHITE)
    ht._make_box_local("Hier_Church_Tower_Floor", (cx, tcy, gz + 0.25), (2.0, 3.6, 0.5), COL_LIMESTONE)
    ht._make_box_local("Hier_Church_Steeple_Mid", (cx, tcy, gz + 9.25), (5.0, 3.6, 6.5), COL_STUCCO_WHITE)
    ht._make_box_local("Hier_Church_Steeple_Belfry", (cx, tcy, gz + 13.5), (3.4, 3.4, 2.0), COL_STUCCO_CREAM)
    for bi_, (bx_, by_, sx_, sy_) in enumerate(((0.0, -1.71, 1.0, 0.02), (0.0, 1.71, 1.0, 0.02),
                                                (-1.71, 0.0, 0.02, 1.0), (1.71, 0.0, 0.02, 1.0))):
        ht._make_box_local(f"Hier_Church_Belfry_Louver_{bi_}", (cx + bx_, tcy + by_, gz + 13.5),
                           (sx_, sy_, 1.2), (0.30, 0.26, 0.22, 1.0))
    zs = gz + 14.5
    for i, h in enumerate([1.5, 1.2, 0.8]):
        ht._make_box_local(f"Hier_Church_Spire_{i}", (cx, tcy, zs + h / 2), (2.4 - i * 0.6, 2.4 - i * 0.6, h),
                           COL_TIN_FRESH)
        zs += h
    ht._make_box_local("Hier_Church_Cross_V", (cx, tcy, zs + 0.7), (0.12, 0.12, 1.4), COL_BLACK_IRON)
    ht._make_box_local("Hier_Church_Cross_H", (cx, tcy, zs + 0.95), (0.80, 0.12, 0.12), COL_BLACK_IRON)
    # Stained-glass arched window panels — 4 each long side
    for side_sgn in (-1, +1):
        side_x = cx + side_sgn * (W / 2 + 0.05)
        for w in range(4):
            t = -1 + 2 * w / 3
            wy = cy + t * (D / 2 - 2.5)
            ht._make_box_local(
                f"Hier_Church_Window_{side_sgn:+d}_{w}",
                (side_x, wy, gz + 5.5),
                (0.10, 1.4, 3.6),
                (0.20, 0.34, 0.52, 1.0))   # blue stained glass
    # The doors at the back of the recess, a rose window over the tower
    ht._make_box_local("Hier_Church_Door", (cx, front_y - 0.05, gz + 0.5 + 1.35), (1.7, 0.10, 2.7), COL_DOOR_DARK)
    from _props.geometry import make_cyl as _mcy
    _mcy("Hier_Church_Rose_Window", (cx, ty0 - 0.03, gz + 9.6), 0.9, 0.06,
         (0.52, 0.26, 0.30, 1.0), segments=16, axis='Y')
    # Portico in front of the tower: deck, two columns, roof
    py0, py1 = ty0 - 3.0, ty0
    pcy = (py0 + py1) / 2.0
    ht._make_box_local("Hier_Church_Portico_Deck", (cx, pcy, gz + 0.25), (6.0, 3.0, 0.5), COL_LIMESTONE)
    for s_ in (-1, +1):
        ht._make_cyl_local(f"Hier_Church_Portico_Col_{s_:+d}", (cx + s_ * 2.4, py0 + 0.45, gz + 0.5 + 1.95),
                           0.26, 3.9, COL_LIMESTONE, segments=10)
    ht._make_box_local("Hier_Church_Portico_Roof", (cx, pcy, gz + 4.575), (6.0, 3.0, 0.35), COL_LIMESTONE)
    ht._make_box_local("Hier_Church_Portico_Pediment", (cx, py0 + 0.15, gz + 5.05), (6.0, 0.3, 0.6), COL_STUCCO_CREAM)
    # Steps down to the front walk
    for s_, (stz, sw) in enumerate(((0.333, 6.0), (0.167, 6.8))):
        ht._make_box_local(f"Hier_Church_Step_{s_}", (cx, py0 - 0.25 - s_ * 0.5, gz + stz / 2.0), (sw, 0.5, stz),
                           COL_LIMESTONE)
    # Buttresses along the nave — 4 per side
    for side_sgn in (-1, +1):
        for b in range(4):
            t = -1 + 2 * b / 3
            bx = cx + side_sgn * (W / 2 + 0.30)
            by_ = cy + t * (D / 2 - 3.0)
            ht._make_box_local(
                f"Hier_Church_Buttress_{side_sgn:+d}_{b}",
                (bx, by_, gz + 4.5),
                (0.80, 1.4, 8.0), COL_STUCCO_CREAM)
    # Rectory — small adjacent residence
    # east-side placement put it on SR12 (x=-180) — west side now
    rcx, rcy = cx - W / 2 - 9.0, cy - 4.0
    ht._make_box_local("Hier_Rectory_Body",
                       (rcx, rcy, gz + 3.5 / 2),
                       (8.0, 8.0, 3.5), COL_STUCCO_CREAM)
    ht._make_box_local("Hier_Rectory_Roof",
                       (rcx, rcy, gz + 3.5 + 0.30),
                       (8.6, 8.6, 0.60), COL_TIN_FRESH)
    # Rectory door + window
    ht._make_box_local("Hier_Rectory_Door",
                       (rcx, rcy - 8.0 / 2 - 0.05, gz + 1.05),
                       (0.95, 0.10, 2.10), COL_DOOR_DARK)
    ht._make_box_local("Hier_Rectory_Window",
                       (rcx - 2.5, rcy - 8.0 / 2 - 0.05, gz + 1.7),
                       (1.2, 0.05, 1.0), COL_GLASS_DARK)


def _build_hierophant_bandstand():
    """Park bandstand — octagonal gazebo, cypress posts, hexagonal
    copper-green roof."""
    print("[graustark]   Hierophant — park bandstand")
    cx, cy = ARCANA_LOCALES['Hierophant_Bandstand'][0]
    gz = graustark_elevation(cx, cy)
    R = 4.5     # gazebo radius
    deck_z = gz + 0.4
    # Deck (octagonal — approximate with a square + 4 corner clips
    # would be 8 polys; cheaper to ship as a box ±sin/cos verts.)
    ht._make_box_local("Hier_Bandstand_Deck",
                       (cx, cy, deck_z),
                       (R * 2 + 0.4, R * 2 + 0.4, 0.20),
                       (0.55, 0.42, 0.30, 1.0))
    # 8 cypress posts at octagonal corners
    POST_H = 3.6
    for i in range(8):
        ang = 2 * 3.14159 * i / 8
        px = cx + R * math.cos(ang)
        py = cy + R * math.sin(ang)
        ht._make_box_local(
            f"Hier_Bandstand_Post_{i}",
            (px, py, deck_z + POST_H / 2),
            (0.18, 0.18, POST_H), COL_PILING)
    # Roof — large flat octagonal cap + a small finial spike
    ht._make_box_local("Hier_Bandstand_Roof",
                       (cx, cy, deck_z + POST_H + 0.30),
                       (R * 2 + 0.8, R * 2 + 0.8, 0.55),
                       (0.30, 0.46, 0.36, 1.0))   # copper-green
    ht._make_box_local("Hier_Bandstand_Roof_Cap",
                       (cx, cy, deck_z + POST_H + 0.95),
                       (R * 1.4, R * 1.4, 0.40),
                       (0.30, 0.46, 0.36, 1.0))
    ht._make_box_local("Hier_Bandstand_Finial",
                       (cx, cy, deck_z + POST_H + 1.7),
                       (0.15, 0.15, 0.9), COL_BLACK_IRON)


def _build_hierophant_armory():
    """The Old Armory — brick + arched windows + crenellated tin
    roof, southern Lafayette National Guard style."""
    print("[graustark]   Hierophant — Old Armory")
    cx, cy = ARCANA_LOCALES['Hierophant_Armory'][0]
    gz = graustark_elevation(cx, cy)
    W, D, H = 24.0, 32.0, 9.5
    ht._make_box_local("Hier_Armory_Body",
                       (cx, cy, gz + H / 2),
                       (W, D, H), COL_BRICK_RED)
    # Crenellated parapet — 8 small notches per long side
    PARAPET_H = 0.9
    par_z = gz + H + PARAPET_H / 2
    ht._make_box_local("Hier_Armory_Parapet_Front",
                       (cx, cy - D / 2 + 0.3, par_z),
                       (W + 0.6, 0.4, PARAPET_H), COL_BRICK_DARK)
    ht._make_box_local("Hier_Armory_Parapet_Back",
                       (cx, cy + D / 2 - 0.3, par_z),
                       (W + 0.6, 0.4, PARAPET_H), COL_BRICK_DARK)
    # Crenellation teeth on the long sides
    for side_sgn in (-1, +1):
        for c in range(7):
            t = -1 + 2 * c / 6
            tx = cx + t * (W / 2 - 1.0)
            ht._make_box_local(
                f"Hier_Armory_Crenel_{side_sgn:+d}_{c}",
                (tx, cy + side_sgn * D / 2,
                 par_z + PARAPET_H * 0.4),
                (1.4, 0.5, 0.6), COL_BRICK_DARK)
    # Tall arched windows — 5 each long side
    for side_sgn in (-1, +1):
        sx_ = cx + side_sgn * (W / 2 + 0.05)
        for w in range(5):
            t = -1 + 2 * w / 4
            wy = cy + t * (D / 2 - 2.5)
            ht._make_box_local(
                f"Hier_Armory_Win_{side_sgn:+d}_{w}",
                (sx_, wy, gz + 5.0),
                (0.10, 1.6, 5.0), COL_GLASS_DARK)
    # Massive double-door entrance on the front
    ht._make_box_local("Hier_Armory_Door",
                       (cx, cy - D / 2 - 0.05, gz + 2.5),
                       (3.5, 0.10, 5.0), COL_DOOR_DARK)


def _build_devil_roadhouse():
    """Daigle's Roadhouse — Gumbo Limbo cycle gravitas. Cinderblock
    one-storey bar with peeling sign, broken neon, dumpster, two
    ratty pickups out front, beer cans scattered in the dirt."""
    print("[graustark]   Devil — Daigle's Roadhouse")
    cx, cy = ARCANA_LOCALES['Devil_Roadhouse'][0]
    gz = graustark_elevation(cx, cy)
    W, D, H = 14.0, 9.0, 3.6
    ht._make_box_local("Devil_Daigle_Body",
                       (cx, cy, gz + H / 2),
                       (W, D, H), (0.62, 0.58, 0.52, 1.0))
    # Weathering streaks on the wall (3 darker vertical stripes)
    for i in range(3):
        t = -1 + 2 * (i + 1) / 4
        ht._make_box_local(
            f"Devil_Daigle_Streak_{i}",
            (cx + t * (W / 2 - 1.0), cy - D / 2 - 0.04, gz + H / 2),
            (0.40, 0.05, H * 0.9), (0.42, 0.40, 0.36, 1.0))
    # Flat tar roof
    ht._make_box_local("Devil_Daigle_Roof",
                       (cx, cy, gz + H + 0.15),
                       (W + 0.4, D + 0.4, 0.30),
                       (0.14, 0.12, 0.12, 1.0))
    # AC unit on the roof (rusted box)
    ht._make_box_local("Devil_Daigle_AC",
                       (cx + W / 4, cy, gz + H + 0.80),
                       (1.4, 1.2, 1.0),
                       (0.46, 0.40, 0.32, 1.0))
    # Faded peeling "DAIGLE'S" sign over the door (with darker
    # patches showing the peeling)
    ht._make_box_local("Devil_Daigle_Sign",
                       (cx, cy - D / 2 - 0.05, gz + 3.0),
                       (5.0, 0.15, 0.9), (0.78, 0.20, 0.18, 1.0))
    # Peeling chunks (3 darker patches on the sign)
    for i, t in enumerate([-0.5, +0.1, +0.7]):
        ht._make_box_local(
            f"Devil_Daigle_SignPeel_{i}",
            (cx + t * 2.0, cy - D / 2 - 0.08,
             gz + 3.0 + (i % 2) * 0.2),
            (0.6, 0.05, 0.30), (0.32, 0.16, 0.12, 1.0))
    # Schlitz neon — small horizontal box hanging off the side
    ht._make_box_local("Devil_Daigle_Neon",
                       (cx + W / 2 + 0.1, cy, gz + 2.6),
                       (0.10, 1.6, 0.45), (0.85, 0.35, 0.20, 1.0))
    # Half-broken neon "OPEN" (one half lit, one dark)
    ht._make_box_local("Devil_Daigle_NeonOpen_Lit",
                       (cx - W / 2 - 0.1, cy + 1.0, gz + 2.6),
                       (0.10, 0.7, 0.35), COL_NEON_PINK)
    ht._make_box_local("Devil_Daigle_NeonOpen_Dead",
                       (cx - W / 2 - 0.1, cy + 0.1, gz + 2.6),
                       (0.10, 0.7, 0.35),
                       (0.36, 0.18, 0.18, 1.0))
    # Single front door
    ht._make_box_local("Devil_Daigle_Door",
                       (cx, cy - D / 2 - 0.05, gz + 1.0),
                       (1.0, 0.10, 2.0), COL_DOOR_DARK)
    # Two front windows (one with a board over half — broken)
    ht._make_box_local("Devil_Daigle_Window_Left",
                       (cx - 3.5, cy - D / 2 - 0.05, gz + 1.8),
                       (1.4, 0.05, 1.0), COL_GLASS_DARK)
    # Right window has a board across the bottom half
    ht._make_box_local("Devil_Daigle_Window_Right",
                       (cx + 3.5, cy - D / 2 - 0.05, gz + 2.1),
                       (1.4, 0.05, 0.50), COL_GLASS_DARK)
    ht._make_box_local("Devil_Daigle_Window_RightBoard",
                       (cx + 3.5, cy - D / 2 - 0.08, gz + 1.6),
                       (1.4, 0.05, 0.55),
                       (0.46, 0.30, 0.20, 1.0))
    # Two ratty pickups parked out front
    for i, ox in enumerate([-4.5, +4.5]):
        tx = cx + ox
        ty = cy - D / 2 - 3.5
        col = (0.42, 0.30, 0.22, 1.0) if i == 0 else (0.36, 0.32, 0.26, 1.0)
        ht._make_box_local(f"Devil_Daigle_Truck_{i}_Body",
                           (tx, ty, gz + 0.85), (2.0, 5.0, 1.2), col)
        ht._make_box_local(f"Devil_Daigle_Truck_{i}_Cab",
                           (tx, ty - 0.8, gz + 1.9),
                           (1.9, 2.2, 0.7), col)
        for wx, wy_ in [(-0.8, -1.6), (+0.8, -1.6),
                        (-0.8, +1.6), (+0.8, +1.6)]:
            ht._make_box_local(
                f"Devil_Daigle_Truck_{i}_Wheel_{wx:+.1f}_{wy_:+.1f}",
                (tx + wx, ty + wy_, gz + 0.30),
                (0.32, 0.64, 0.64), COL_BLACK_IRON)
    # Dumpster around the back (NW corner)
    dxd = cx - W / 2 - 2.0
    dyd = cy + D / 2 + 1.5
    ht._make_box_local("Devil_Daigle_Dumpster",
                       (dxd, dyd, gz + 0.8),
                       (2.2, 1.6, 1.6),
                       (0.16, 0.32, 0.20, 1.0))
    ht._make_box_local("Devil_Daigle_DumpsterLid",
                       (dxd, dyd, gz + 1.65),
                       (2.3, 1.7, 0.10),
                       (0.10, 0.20, 0.14, 1.0))
    # Scattered beer cans / debris (small low boxes) around the lot
    for i, (ox, oy) in enumerate([(-2.0, -8.0), (+1.5, -9.0),
                                    (-6.0, -7.0), (+5.0, -8.5),
                                    (+3.0, -10.0), (-4.5, -9.5)]):
        ht._make_box_local(
            f"Devil_Daigle_Can_{i}",
            (cx + ox, cy + oy, gz + 0.08),
            (0.10, 0.10, 0.18), (0.52, 0.42, 0.32, 1.0))
    # Gravel parking lot
    ht._make_box_local("Devil_Daigle_Lot",
                       (cx, cy - D - 2.0, gz + 0.03),
                       (W + 8.0, 8.0, 0.05),
                       (0.50, 0.46, 0.40, 1.0))
    # Two ratty pickups parked out front
    for i, ox in enumerate([-4.5, +4.5]):
        tx = cx + ox
        ty = cy - D / 2 - 3.5
        col = (0.42, 0.30, 0.22, 1.0) if i == 0 else (0.36, 0.32, 0.26, 1.0)
        # Truck body
        ht._make_box_local(f"Devil_Daigle_Truck_{i}_Body",
                           (tx, ty, gz + 0.85), (2.0, 5.0, 1.2), col)
        # Cab roof
        ht._make_box_local(f"Devil_Daigle_Truck_{i}_Cab",
                           (tx, ty - 0.8, gz + 1.9),
                           (1.9, 2.2, 0.7), col)
        # Wheels (4)
        for wx, wy_ in [(-0.8, -1.6), (+0.8, -1.6),
                        (-0.8, +1.6), (+0.8, +1.6)]:
            ht._make_box_local(
                f"Devil_Daigle_Truck_{i}_Wheel_{wx:+.1f}_{wy_:+.1f}",
                (tx + wx, ty + wy_, gz + 0.30),
                (0.32, 0.64, 0.64), COL_BLACK_IRON)


def _build_justice_courthouse():
    """Graustark Parish Courthouse — Italianate brick block + clock
    tower + four-column portico facing the town square. The town's
    visual anchor; everything else organises around it."""
    print("[graustark]   Justice — Parish Courthouse")
    cx, cy = ARCANA_LOCALES['Justice_Courthouse'][0]
    gz = graustark_elevation(cx, cy)
    W, D, H = 18.0, 22.0, 10.5
    # Rusticated stone base (darker, slightly wider, 2m tall)
    ht._make_box_local("Justice_Court_Base",
                       (cx, cy, gz + 1.0),
                       (W + 0.4, D + 0.4, 2.0), COL_LIMESTONE)
    # Main brick body
    ht._make_box_local("Justice_Court_Body",
                       (cx, cy, gz + H / 2 + 0.5),
                       (W, D, H - 1.0), COL_BRICK_RED)
    # Belt course between floors
    for i, bz in enumerate([4.2, 7.2]):
        ht._make_box_local(
            f"Justice_Court_Belt_{i}",
            (cx, cy, gz + bz),
            (W + 0.20, D + 0.20, 0.20), COL_LIMESTONE)
    # Window pattern — 2 rows × 5 cols on each long side, arched
    # limestone frames around dark glass
    for side_sgn in (-1, +1):
        side_y = cy + side_sgn * (D / 2 + 0.05)
        for r in range(2):
            for c in range(5):
                t = -1 + 2 * c / 4
                wx = cx + t * (W / 2 - 1.5)
                wz = gz + 3.0 + r * 3.0
                if side_sgn == -1 and r == 0 and c == 2:
                    continue   # the front doors stand here (2026-11-09: the window was inside them)
                # Limestone frame
                ht._make_box_local(
                    f"Justice_Court_WinFrame_{side_sgn:+d}_R{r}C{c}",
                    (wx, side_y, wz),
                    (1.4, 0.04, 2.0), COL_LIMESTONE)
                # Dark glass inset
                ht._make_box_local(
                    f"Justice_Court_Win_{side_sgn:+d}_R{r}C{c}",
                    (wx, side_y + side_sgn * 0.03, wz),
                    (1.0, 0.05, 1.6), COL_GLASS_DARK)
    # Cornice plate (multi-layer for Italianate read)
    for i, h in enumerate([0.20, 0.30, 0.20]):
        ht._make_box_local(
            f"Justice_Court_Cornice_{i}",
            (cx, cy, gz + H + sum([0.20,0.30,0.20][:i]) + h/2),
            (W + 0.6 - i * 0.1, D + 0.6 - i * 0.1, h),
            COL_LIMESTONE)
    # Hipped roof
    ht._make_box_local("Justice_Court_Roof",
                       (cx, cy, gz + H + 0.95),
                       (W, D, 0.6), (0.28, 0.24, 0.24, 1.0))
    # Clock tower at the NE corner — 18m tall, with stone trim
    tcx = cx + W / 2 - 3.0
    tcy = cy + D / 2 - 3.0
    TOW_H = 18.0
    ht._make_box_local("Justice_Court_Tower",
                       (tcx, tcy, gz + TOW_H / 2),
                       (4.5, 4.5, TOW_H), COL_BRICK_RED)
    # Stone quoins on tower corners (vertical strips)
    for sx_sgn in (-1, +1):
        for sy_sgn in (-1, +1):
            ht._make_box_local(
                f"Justice_Court_TowerQuoin_{sx_sgn:+d}_{sy_sgn:+d}",
                (tcx + sx_sgn * 2.0, tcy + sy_sgn * 2.0,
                 gz + TOW_H / 2),
                (0.6, 0.6, TOW_H), COL_LIMESTONE)
    # Tower belt course right at the clock-face level
    ht._make_box_local("Justice_Court_TowerBelt",
                       (tcx, tcy, gz + 13.0),
                       (4.7, 4.7, 0.30), COL_LIMESTONE)
    # Clock faces (4 sides)
    for ang_i, (dx, dy) in enumerate(
            [(+1, 0), (-1, 0), (0, +1), (0, -1)]):
        # Cream backing
        ht._make_box_local(
            f"Justice_Court_Clock_{ang_i}",
            (tcx + dx * 2.3, tcy + dy * 2.3, gz + 14.0),
            (0.10 if abs(dx) > 0 else 1.4,
             1.4 if abs(dx) > 0 else 0.10, 1.4),
            COL_STUCCO_CREAM)
        # Dark hands suggestion (single short hour mark)
        ht._make_box_local(
            f"Justice_Court_ClockHand_{ang_i}",
            (tcx + dx * 2.35, tcy + dy * 2.35, gz + 14.0),
            (0.06 if abs(dx) > 0 else 0.6,
             0.6 if abs(dx) > 0 else 0.06, 0.10),
            COL_BLACK_IRON)
    # Tower cornice
    ht._make_box_local("Justice_Court_TowerCornice",
                       (tcx, tcy, gz + TOW_H + 0.20),
                       (5.2, 5.2, 0.40), COL_LIMESTONE)
    # Tower roof — pyramid stack with stone trim per step
    for i, h in enumerate([1.4, 1.0, 0.6]):
        ht._make_box_local(
            f"Justice_Court_TowerRoof_{i}",
            (tcx, tcy, gz + TOW_H + 0.40 +
             sum([1.4,1.0,0.6][:i]) + h/2),
            (3.6 - i * 0.8, 3.6 - i * 0.8, h),
            (0.28, 0.24, 0.24, 1.0))
    # Flag finial on top
    ht._make_box_local("Justice_Court_Finial",
                       (tcx, tcy, gz + TOW_H + 4.0),
                       (0.12, 0.12, 2.0), COL_BLACK_IRON)
    # Four-column portico on the front (S facing)
    pcy = cy - D / 2 - 1.5
    # Portico pediment (triangle approximated as 2 stacked boxes)
    ht._make_box_local("Justice_Court_Pediment_Lo",
                       (cx, pcy, gz + 6.0),
                       (10.4, 0.6, 1.0), COL_LIMESTONE)
    ht._make_box_local("Justice_Court_Pediment_Hi",
                       (cx, pcy, gz + 7.0),
                       (7.5, 0.6, 0.8), COL_LIMESTONE)
    # Portico roof / entablature
    ht._make_box_local("Justice_Court_Portico_Roof",
                       (cx, pcy, gz + 5.6),
                       (10.0, 3.0, 0.6), COL_LIMESTONE)
    # 4 columns with bases + capitals
    for i, t in enumerate([-1, -0.33, 0.33, 1]):
        col_cx = cx + t * 4.0
        # Base
        ht._make_box_local(
            f"Justice_Court_ColBase_{i}",
            (col_cx, pcy, gz + 0.25),
            (1.0, 1.0, 0.5), COL_LIMESTONE)
        # Column shaft
        ht._make_cyl_local(
            f"Justice_Court_Column_{i}",
            (col_cx, pcy, gz + 5.0 / 2 + 0.5),
            0.42, 5.0, COL_LIMESTONE, segments=8)
        # Capital
        ht._make_box_local(
            f"Justice_Court_ColCap_{i}",
            (col_cx, pcy, gz + 5.5),
            (1.0, 1.0, 0.30), COL_LIMESTONE)
    # Front steps — wider, more layered
    for s in range(5):
        ht._make_box_local(
            f"Justice_Court_Step_{s}",
            (cx, pcy - 1.5 - s * 0.4, gz + 0.18 + s * 0.18),
            (9.0 + s * 1.0, 0.4, 0.18), COL_LIMESTONE)
    # Front double doors at the back of the portico
    ht._make_box_local("Justice_Court_Doors",
                       (cx, cy - D / 2 - 0.05, gz + 2.6),
                       (3.0, 0.10, 5.0), COL_DOOR_DARK)
    # Lampposts flanking the front steps
    for s in (-1, +1):
        lx = cx + s * 7.0
        ly = pcy - 2.4
        ht._make_box_local(
            f"Justice_Court_Lamp_Post_{s:+d}",
            (lx, ly, gz + 2.0),
            (0.18, 0.18, 4.0), COL_BLACK_IRON)
        ht._make_sphere_low_local(
            f"Justice_Court_Lamp_Globe_{s:+d}",
            (lx, ly, gz + 4.2), 0.32,
            (0.96, 0.92, 0.76, 1.0), rings=2, segments=6)


def _build_death_hospital():
    """Graustark Parish Hospital + Asylum (Ward C wing) —
    institutional brick block with the older Ward C in faded
    green tile + broken-paned cupola."""
    print("[graustark]   Death — Parish Hospital + Ward C")
    cx, cy = ARCANA_LOCALES['Death_Hospital'][0]
    gz = graustark_elevation(cx, cy)
    # Main hospital block
    W, D, H = 30.0, 14.0, 12.0
    ht._make_box_local("Death_Hosp_Body",
                       (cx, cy, gz + H / 2),
                       (W, D, H), COL_BRICK_RED)
    # Flat roof + parapet
    ht._make_box_local("Death_Hosp_Roof",
                       (cx, cy, gz + H + 0.20),
                       (W + 0.4, D + 0.4, 0.40),
                       (0.36, 0.30, 0.26, 1.0))
    # Window grid — 3 rows × 7 cols per long side. Long axis is X
    # (W=30), so windows sit on the +Y and -Y faces.
    for side_sgn in (-1, +1):
        side_y = cy + side_sgn * (D / 2 + 0.05)
        for r in range(3):
            for c in range(7):
                tt = -1 + 2 * c / 6
                wx_ = cx + tt * (W / 2 - 2.0)
                if side_sgn == -1 and r == 0 and c == 3:
                    continue   # the front doors stand here (2026-11-09: the window was inside them)
                ht._make_box_local(
                    f"Death_Hosp_Win_{side_sgn:+d}_R{r}C{c}",
                    (wx_, side_y, gz + 2.0 + r * 3.0),
                    (1.0, 0.05, 1.6), COL_GLASS_DARK)
                # Window frame (limestone trim)
                ht._make_box_local(
                    f"Death_Hosp_WinFrame_{side_sgn:+d}_R{r}C{c}",
                    (wx_, side_y, gz + 2.0 + r * 3.0),
                    (1.2, 0.04, 1.8), COL_LIMESTONE)
                ht._make_box_local(
                    f"Death_Hosp_Win_inner_{side_sgn:+d}_R{r}C{c}",
                    (wx_, side_y + side_sgn * 0.02,
                     gz + 2.0 + r * 3.0),
                    (1.0, 0.05, 1.6), COL_GLASS_DARK)
    # Belt course between floors (3 horizontal limestone bands)
    for i, bz in enumerate([3.7, 6.7, 9.7]):
        ht._make_box_local(
            f"Death_Hosp_Belt_{i}",
            (cx, cy, gz + bz),
            (W + 0.05, D + 0.05, 0.16), COL_LIMESTONE)
    # Cornerstones at the four corners (darker brick blocks)
    for sx_sgn in (-1, +1):
        for sy_sgn in (-1, +1):
            ht._make_box_local(
                f"Death_Hosp_Corner_{sx_sgn:+d}_{sy_sgn:+d}",
                (cx + sx_sgn * (W / 2 - 0.4),
                 cy + sy_sgn * (D / 2 - 0.4),
                 gz + 5.0),
                (0.8, 0.8, 9.5), (0.40, 0.30, 0.24, 1.0))
    # Front entrance — recessed portico
    ent_cy = cy - D / 2 - 1.2
    ht._make_box_local("Death_Hosp_Entrance_Awning",
                       (cx, ent_cy, gz + 4.0),
                       (6.0, 2.4, 0.4), COL_CONCRETE)
    ht._make_box_local("Death_Hosp_Doors",
                       (cx, cy - D / 2 - 0.05, gz + 1.5),
                       (3.5, 0.10, 3.0), COL_GLASS_DARK)
    # Ward C — older wing attached to the EAST, faded green tile
    wcx, wcy = cx + W / 2 + 7.0, cy - 2.0
    WC_W, WC_D, WC_H = 12.0, 10.0, 7.5
    ht._make_box_local("Death_WardC_Body",
                       (wcx, wcy, gz + WC_H / 2),
                       (WC_W, WC_D, WC_H), (0.46, 0.58, 0.48, 1.0))
    ht._make_box_local("Death_WardC_Roof",
                       (wcx, wcy, gz + WC_H + 0.15),
                       (WC_W + 0.3, WC_D + 0.3, 0.30),
                       (0.32, 0.28, 0.26, 1.0))
    # Cupola — broken-paned, sits on the Ward C roof
    ht._make_box_local("Death_WardC_Cupola",
                       (wcx, wcy, gz + WC_H + 1.5),
                       (2.8, 2.8, 2.4), (0.46, 0.58, 0.48, 1.0))
    # Pointed cap
    ht._make_box_local("Death_WardC_CupolaCap",
                       (wcx, wcy, gz + WC_H + 3.4),
                       (2.0, 2.0, 0.8), (0.30, 0.26, 0.24, 1.0))
    # Smaller windows on Ward C — sparser, some boarded
    for side_sgn in (-1, +1):
        for w in range(3):
            t = -1 + 2 * w / 2
            wx_ = wcx + t * (WC_W / 2 - 1.5)
            col = COL_GLASS_DARK if (w + abs(side_sgn)) % 2 == 0 \
                  else COL_SHEET_METAL
            ht._make_box_local(
                f"Death_WardC_Win_{side_sgn:+d}_{w}",
                (wx_, wcy + side_sgn * (WC_D / 2 + 0.05),
                 gz + 4.0),
                (1.0, 0.05, 1.4), col)


def _build_judgement_cemetery():
    """Above-ground tomb city — 40-60 raised cement vaults +
    central mausoleum, all bleached white. The signature
    Louisiana delta cemetery."""
    print("[graustark]   Judgement — above-ground cemetery")
    cx, cy = ARCANA_LOCALES['Judgement_Cemetery'][0]
    gz = graustark_elevation(cx, cy)
    # Cemetery footprint: ~40m × 40m grid of tombs
    tomb_count = 0
    grid_x_range = list(range(-18, 19, 4))
    grid_y_range = list(range(-18, 19, 5))
    for gxi, ox in enumerate(grid_x_range):
        for gyi, oy in enumerate(grid_y_range):
            # Skip the central 5×3 area (reserved for mausoleum)
            if abs(ox) < 6 and abs(oy) < 4:
                continue
            tx = cx + ox
            ty = cy + oy
            tz = graustark_elevation(tx, ty)
            # Per-tomb variety: height + width slight jitter
            seed = (abs(gxi * 13 + gyi * 17)) % 100
            t_h = 1.6 + (seed % 7) * 0.10
            t_w = 1.2 + ((seed // 7) % 5) * 0.08
            t_d = 1.6
            ht._make_box_local(
                f"Judgement_Tomb_{gxi}_{gyi}",
                (tx, ty, tz + t_h / 2),
                (t_w, t_d, t_h),
                (0.94, 0.92, 0.86, 1.0))
            # Capstone
            ht._make_box_local(
                f"Judgement_TombCap_{gxi}_{gyi}",
                (tx, ty, tz + t_h + 0.08),
                (t_w + 0.10, t_d + 0.10, 0.15),
                (0.86, 0.84, 0.78, 1.0))
            # Small cross on ~30% of tombs
            if seed % 100 < 30:
                ht._make_box_local(
                    f"Judgement_TombCross_V_{gxi}_{gyi}",
                    (tx, ty, tz + t_h + 0.50),
                    (0.08, 0.08, 0.60), (0.46, 0.42, 0.36, 1.0))
                ht._make_box_local(
                    f"Judgement_TombCross_H_{gxi}_{gyi}",
                    (tx, ty, tz + t_h + 0.65),
                    (0.36, 0.08, 0.08), (0.46, 0.42, 0.36, 1.0))
            tomb_count += 1
    # Central mausoleum — larger boxy structure
    mauz = gz + 3.5 / 2
    ht._make_box_local("Judgement_Mausoleum_Body",
                       (cx, cy, mauz),
                       (8.0, 6.0, 3.5),
                       (0.94, 0.92, 0.86, 1.0))
    ht._make_box_local("Judgement_Mausoleum_Roof",
                       (cx, cy, gz + 3.5 + 0.4),
                       (8.6, 6.6, 0.4),
                       (0.78, 0.76, 0.70, 1.0))
    # Mausoleum door (sealed)
    ht._make_box_local("Judgement_Mausoleum_Door",
                       (cx, cy - 6.0 / 2 - 0.05, gz + 1.5),
                       (1.6, 0.10, 2.6), COL_BLACK_IRON)
    # Iron fence — perimeter posts
    for i in range(11):
        t = -1 + 2 * i / 10
        for side_sgn in (-1, +1):
            # N + S sides
            fx = cx + t * 22.0
            fy = cy + side_sgn * 22.0
            ht._make_box_local(
                f"Judgement_FencePost_NS_{i}_{side_sgn:+d}",
                (fx, fy, gz + 0.8), (0.14, 0.14, 1.6),
                COL_BLACK_IRON)
            # E + W sides
            fx2 = cx + side_sgn * 22.0
            fy2 = cy + t * 22.0
            ht._make_box_local(
                f"Judgement_FencePost_EW_{i}_{side_sgn:+d}",
                (fx2, fy2, gz + 0.8), (0.14, 0.14, 1.6),
                COL_BLACK_IRON)
    print(f"[graustark]     {tomb_count} tombs + 1 mausoleum")


def _build_tower_broadcast():
    """WGUR — 90m guyed red-and-white radio tower on a small
    concrete pad, single-storey transmitter shack alongside."""
    print("[graustark]   Tower — WGUR Broadcast")
    cx, cy = ARCANA_LOCALES['Tower_Broadcast'][0]
    gz = graustark_elevation(cx, cy)
    # Concrete pad
    ht._make_box_local("Tower_Pad",
                       (cx, cy, gz + 0.10),
                       (8.0, 8.0, 0.20), COL_CONCRETE)
    # Tower — 12 stacked alternating red/white boxes
    BAND_H = 7.5
    for i in range(12):
        col = (0.86, 0.30, 0.22, 1.0) if i % 2 == 0 \
              else (0.96, 0.94, 0.92, 1.0)
        ht._make_box_local(
            f"Tower_Band_{i}",
            (cx, cy, gz + 0.30 + BAND_H * i + BAND_H / 2),
            (1.2 - i * 0.05, 1.2 - i * 0.05, BAND_H), col)
    # Antenna spike at top
    ht._make_box_local("Tower_Spike",
                       (cx, cy, gz + 0.30 + 12 * BAND_H + 1.5),
                       (0.10, 0.10, 3.0), COL_BLACK_IRON)
    # Three guy-wire anchor blocks
    for i in range(3):
        ang = 2 * 3.14159 * i / 3
        ax = cx + 18.0 * math.cos(ang)
        ay = cy + 18.0 * math.sin(ang)
        ht._make_box_local(
            f"Tower_GuyAnchor_{i}",
            (ax, ay, gz + 0.5), (0.8, 0.8, 1.0), COL_CONCRETE)
    # Transmitter shack
    sx_ = cx + 12.0
    sy_ = cy
    ht._make_box_local("Tower_Shack",
                       (sx_, sy_, gz + 2.4 / 2),
                       (6.0, 5.0, 2.4), COL_BRICK_RED)
    ht._make_box_local("Tower_Shack_Roof",
                       (sx_, sy_, gz + 2.4 + 0.10),
                       (6.3, 5.3, 0.20),
                       (0.20, 0.18, 0.18, 1.0))


def _build_moon_drivein():
    """The Static Drive-In — single screen + parking lot + neon
    marquee + snack bar."""
    print("[graustark]   Moon — Static Drive-In")
    cx, cy = ARCANA_LOCALES['Moon_DriveIn'][0]
    gz = graustark_elevation(cx, cy)
    # Massive blank white screen facing south (toward parking)
    SCR_W, SCR_H = 24.0, 14.0
    ht._make_box_local("Moon_DriveIn_Screen",
                       (cx, cy + 12.0, gz + SCR_H / 2 + 2.0),
                       (SCR_W, 0.40, SCR_H),
                       (0.94, 0.92, 0.86, 1.0))
    # Screen support structure (two flanking towers)
    for s in (-1, +1):
        ht._make_box_local(
            f"Moon_DriveIn_Tower_{s:+d}",
            (cx + s * (SCR_W / 2 - 0.3), cy + 12.0,
             gz + (SCR_H + 2.0) / 2),
            (0.8, 0.6, SCR_H + 2.0),
            (0.42, 0.40, 0.38, 1.0))
    # Parking lot (dark asphalt, 30m × 24m, south of screen)
    ht._make_box_local("Moon_DriveIn_Lot",
                       (cx, cy - 8.0, gz + 0.03),
                       (32.0, 26.0, 0.06), (0.16, 0.16, 0.16, 1.0))
    # Speaker posts in the lot (2 rows × 6)
    for r in range(2):
        for c in range(6):
            spx = cx + (-1 + 2 * c / 5) * 12.0
            spy = cy - 4.0 - r * 8.0
            ht._make_box_local(
                f"Moon_DriveIn_Speaker_{r}_{c}",
                (spx, spy, gz + 0.8), (0.10, 0.10, 1.6),
                (0.36, 0.32, 0.28, 1.0))
    # Snack bar (small box) at the south edge
    ht._make_box_local("Moon_DriveIn_Snack",
                       (cx, cy - 22.0, gz + 3.0 / 2),
                       (8.0, 5.0, 3.0), (0.72, 0.62, 0.48, 1.0))
    ht._make_box_local("Moon_DriveIn_Snack_Roof",
                       (cx, cy - 22.0, gz + 3.0 + 0.10),
                       (8.4, 5.4, 0.20),
                       (0.34, 0.28, 0.24, 1.0))
    # Neon-red marquee at entrance
    ht._make_box_local("Moon_DriveIn_Marquee",
                       (cx, cy - 27.0, gz + 3.5),
                       (4.0, 0.30, 2.0), COL_NEON_RED)
    ht._make_box_local("Moon_DriveIn_MarqueePost",
                       (cx, cy - 27.0, gz + 1.5),
                       (0.30, 0.30, 3.0), COL_BLACK_IRON)


def _build_star_iceco():
    """Christian Ice Co — 1950s ice plant, concrete brick + ICE
    parapet letters + glass storefront + truck dock."""
    print("[graustark]   Star — Christian Ice Co.")
    cx, cy = ARCANA_LOCALES['Star_IceCo'][0]
    gz = graustark_elevation(cx, cy)
    W, D, H = 18.0, 12.0, 5.5
    ht._make_box_local("Star_IceCo_Body",
                       (cx, cy, gz + H / 2),
                       (W, D, H), COL_CONCRETE)
    # Tall ICE parapet
    ht._make_box_local("Star_IceCo_Parapet",
                       (cx, cy - D / 2 + 0.05, gz + H + 1.4),
                       (W * 0.9, 0.4, 2.8), COL_CONCRETE)
    # Big "ICE" letters — 3 dark blocks ON the parapet's face (2026-11-09:
    # at cy - D/2 + 0.10 they stood 15 cm inside the 40 cm parapet, unseen)
    for i, t in enumerate([-1, 0, 1]):
        ht._make_box_local(
            f"Star_IceCo_Letter_{i}",
            (cx + t * 3.5, cy - D / 2 - 0.15 - 0.10, gz + H + 1.4),
            (2.5, 0.20, 2.0), (0.20, 0.40, 0.62, 1.0))
    # Glass retail storefront on the front
    ht._make_box_local("Star_IceCo_Storefront",
                       (cx - W / 4, cy - D / 2 - 0.05, gz + 1.6),
                       (5.0, 0.05, 3.0), COL_GLASS_DARK)
    # Truck dock — raised concrete platform
    ht._make_box_local("Star_IceCo_Dock",
                       (cx + W / 4, cy - D / 2 - 2.0, gz + 0.6),
                       (6.0, 3.0, 1.2), COL_CONCRETE)
    # Two roll-up doors on the dock side
    for s in (-1, +1):
        ht._make_box_local(
            f"Star_IceCo_RollUp_{s:+d}",
            (cx + W / 4 + s * 1.6, cy - D / 2 - 0.05, gz + 2.0),
            (1.8, 0.05, 3.6), (0.32, 0.30, 0.28, 1.0))


def _build_lovers_chapel():
    """Roadside chapel on Cursed Ground — tiny limestone chapel,
    single bell tower, walled garden — out in the cane fields."""
    print("[graustark]   Lovers — roadside chapel")
    cx, cy = ARCANA_LOCALES['Lovers_Chapel'][0]
    gz = graustark_elevation(cx, cy)
    # Small chapel body
    ht._make_box_local("Lovers_Chapel_Body",
                       (cx, cy, gz + 4.0 / 2),
                       (6.0, 8.0, 4.0), COL_LIMESTONE)
    # Pitched roof
    ht._make_box_local("Lovers_Chapel_Roof",
                       (cx, cy, gz + 4.0 + 0.30),
                       (6.4, 8.4, 0.60), (0.32, 0.28, 0.22, 1.0))
    ht._make_box_local("Lovers_Chapel_Ridge",
                       (cx, cy, gz + 4.0 + 0.95),
                       (0.6, 7.0, 0.40), (0.32, 0.28, 0.22, 1.0))
    # Bell tower on the front
    bcy = cy - 8.0 / 2 - 1.2
    ht._make_box_local("Lovers_Bell_Base",
                       (cx, bcy, gz + 5.0 / 2),
                       (2.4, 2.4, 5.0), COL_LIMESTONE)
    ht._make_box_local("Lovers_Bell_Belfry",
                       (cx, bcy, gz + 5.0 + 1.0),
                       (2.0, 2.0, 1.8), COL_LIMESTONE)
    # Bell (sphere)
    ht._make_sphere_low_local("Lovers_Bell",
                              (cx, bcy, gz + 5.0 + 1.4),
                              0.55, COL_BLACK_IRON,
                              rings=2, segments=6)
    # Cap
    ht._make_box_local("Lovers_Bell_Cap",
                       (cx, bcy, gz + 5.0 + 2.4),
                       (1.4, 1.4, 0.6), (0.32, 0.28, 0.22, 1.0))
    # Cross
    ht._make_box_local("Lovers_Cross_V",
                       (cx, bcy, gz + 5.0 + 3.2),
                       (0.10, 0.10, 1.0), COL_BLACK_IRON)
    ht._make_box_local("Lovers_Cross_H",
                       (cx, bcy, gz + 5.0 + 3.1),
                       (0.50, 0.10, 0.10), COL_BLACK_IRON)
    # Front door (sealed)
    ht._make_box_local("Lovers_Chapel_Door",
                       (cx, cy - 8.0 / 2 - 0.05, gz + 1.4),
                       (1.2, 0.10, 2.4), COL_DOOR_DARK)
    # Walled garden — 4 wall segments around a 14×14 square
    wall_h = 1.4
    for s, w_size, ox, oy in [
            (-1, (14.0, 0.40, wall_h),  0.0, -8.0),
            (+1, (14.0, 0.40, wall_h),  0.0, +8.0),
            (-1, (0.40, 14.0, wall_h), -8.0,  0.0),
            (+1, (0.40, 14.0, wall_h), +8.0,  0.0),
    ]:
        ht._make_box_local(
            f"Lovers_Garden_Wall_{ox:+.0f}_{oy:+.0f}",
            (cx + ox, cy + oy + 8.0, gz + wall_h / 2),
            w_size, COL_LIMESTONE)


def _build_hermit_lighthouse():
    """18m whitewashed lighthouse on a cypress-pile platform at
    the south end of the bayou. A keeper's dwelling at the base."""
    print("[graustark]   Hermit — Bayou Lighthouse")
    cx, cy = ARCANA_LOCALES['Hermit_Lighthouse'][0]
    if _in_ruin_fill(cx, cy):
        _build_hermit_lighthouse_ruin()
        return
    gz = graustark_elevation(cx, cy)
    # Platform (concrete pad on cypress piles)
    base_z = max(gz, 0.0) + 0.5     # at least at sea level
    # 8 cypress piles
    for i in range(8):
        ang = 2 * math.pi * i / 8
        px = cx + 4.0 * math.cos(ang)
        py = cy + 4.0 * math.sin(ang)
        ht._make_box_local(
            f"Hermit_Pile_{i}", (px, py, base_z - 1.5),
            (0.40, 0.40, 3.0), COL_PILING)
    # Platform deck
    ht._make_box_local("Hermit_Deck",
                       (cx, cy, base_z),
                       (9.0, 9.0, 0.40), COL_CONCRETE)
    # The keeper's cottage (a 4x4 white stucco box) stood here until
    # 2026-10-04. The ruin chapters' prose puts JOANNA'S PATCHED SHOTGUN
    # HOUSE on this pad — build_shotgun_house_2026_10() — so the pad now
    # carries that, and the lighthouse keeps only its tower.
    # Lighthouse tower — 3 tapering banded boxes
    LH_H = 18.0
    for i in range(6):
        seg_h = LH_H / 6
        seg_z = base_z + 0.4 + i * seg_h + seg_h / 2
        col = COL_STUCCO_WHITE if i % 2 == 0 \
              else (0.86, 0.30, 0.22, 1.0)
        r = 1.8 - i * 0.10
        ht._make_box_local(
            f"Hermit_Lighthouse_{i}",
            (cx - 2.0, cy - 2.0, seg_z),
            (r * 2, r * 2, seg_h), col)
    # Lantern room at top
    ht._make_box_local("Hermit_Lantern",
                       (cx - 2.0, cy - 2.0, base_z + 0.4 + LH_H + 0.8),
                       (2.4, 2.4, 1.6),
                       (0.96, 0.92, 0.78, 1.0))
    # Cap
    ht._make_box_local("Hermit_LanternCap",
                       (cx - 2.0, cy - 2.0, base_z + 0.4 + LH_H + 2.0),
                       (2.6, 2.6, 0.6), (0.20, 0.18, 0.18, 1.0))
    # Lantern light (bright sphere)
    ht._make_sphere_low_local(
        "Hermit_Lantern_Light",
        (cx - 2.0, cy - 2.0, base_z + 0.4 + LH_H + 1.2),
        0.5, (1.0, 0.94, 0.74, 1.0), rings=2, segments=6)


def _build_hermit_lighthouse_ruin():
    """THE DEAD LIGHT (2026-10-04). The ruin quarter stands on the
    cleanup year's fill now, so the bayou lighthouse is not a working
    beacon on a pile platform any more: the Calamity broke the tower at
    ten metres and dropped the lantern room into the rubble. The
    Hermit's lantern in vol 5 is Joanna's failing flashlight — the
    landmark beside her door keeps no light. Faded stripes, a dark
    doorway, rust weeping from the break. (The gauntlet's working
    lighthouse is its own scene, bayou_lighthouse.tscn — untouched.)"""
    from _props.geometry import make_box as _mb, make_rot_box as _mrb
    tx, ty = 43.0, -385.5          # west of the yard: it crowded the house
    white = (0.70, 0.67, 0.60, 1.0)
    red = (0.56, 0.31, 0.25, 1.0)
    stain = (0.30, 0.22, 0.17, 1.0)
    _mb("Hermit_Plinth", (tx, ty, 0.25), (4.4, 4.4, 0.50), (0.46, 0.44, 0.40, 1.0))
    top = 0.50
    for i in range(3):
        r = 1.8 - i * 0.10
        _mb(f"Hermit_Lighthouse_{i}", (tx, ty, top + 1.5), (r * 2, r * 2, 3.0),
            white if i % 2 == 0 else red)
        top += 3.0
    # The break: two jagged stubs of the fourth band, unequal
    _mb("Hermit_Lighthouse_Break_W", (tx - 0.75, ty, top + 0.55), (1.5, 3.1, 1.10), red)
    _mb("Hermit_Lighthouse_Break_NE", (tx + 0.80, ty + 0.75, top + 0.90), (1.4, 1.6, 1.80), red)
    # Rust weeping from the break and from the door head
    for si, (sx, sw, sh) in enumerate(((-0.9, 0.16, 2.6), (0.3, 0.10, 3.4), (1.1, 0.14, 1.9))):
        _mb(f"Hermit_Lighthouse_Streak_{si}", (tx + sx, ty - 1.81, top - sh / 2.0),
            (sw, 0.02, sh), stain)
    _mb("Hermit_Lighthouse_Door", (tx, ty - 1.815, 0.50 + 1.0), (0.95, 0.03, 2.0),
        (0.08, 0.07, 0.07, 1.0))
    _mb("Hermit_Lighthouse_DoorHead", (tx, ty - 1.83, 0.50 + 2.08), (1.15, 0.06, 0.16), white)
    # The lantern room, fallen west into the rubble; its cap beside it
    _mrb("Hermit_Lantern_Fallen", (38.0, -389.0, 1.05), (2.4, 2.4, 1.6),
         (0.62, 0.60, 0.52, 1.0), yaw=0.35, roll=0.42)
    _mrb("Hermit_LanternCap_Fallen", (35.6, -391.5, 0.36), (2.6, 2.6, 0.6),
         (0.20, 0.18, 0.18, 1.0), yaw=-0.5, pitch=0.18)
    for gi, (gx, gy) in enumerate(((39.6, -390.9), (40.4, -389.6), (37.0, -386.9))):
        _mb(f"Hermit_Lantern_Glass_{gi}", (gx, gy, 0.012), (0.34, 0.22, 0.024),
            (0.70, 0.78, 0.80, 0.45))


def _build_strength_carnival():
    """Abandoned Carnival Lot — sun-bleached merry-go-round + big
    top tent + striped ticket booth + empty lion-cage wagon."""
    print("[graustark]   Strength — Abandoned Carnival")
    cx, cy = ARCANA_LOCALES['Strength_Carnival'][0]
    gz = graustark_elevation(cx, cy)
    # Big top tent — central pole + flat conical fabric (approximated)
    ht._make_box_local("Strength_BigTop_Body",
                       (cx, cy, gz + 4.0 / 2),
                       (16.0, 16.0, 4.0),
                       (0.86, 0.78, 0.66, 1.0))   # bleached canvas
    ht._make_box_local("Strength_BigTop_Roof",
                       (cx, cy, gz + 4.0 + 2.0),
                       (12.0, 12.0, 4.0),
                       (0.78, 0.42, 0.36, 1.0))   # faded red stripe
    ht._make_box_local("Strength_BigTop_Cap",
                       (cx, cy, gz + 8.0 + 1.0),
                       (4.0, 4.0, 2.0),
                       (0.86, 0.78, 0.66, 1.0))
    ht._make_box_local("Strength_BigTop_Flag",
                       (cx, cy, gz + 11.0),
                       (0.10, 0.10, 2.0), COL_BLACK_IRON)
    # Merry-go-round — circular platform + 8 vertical poles
    mx = cx + 22.0
    my = cy + 4.0
    ht._make_box_local("Strength_Carousel_Deck",
                       (mx, my, gz + 0.40 / 2),
                       (8.0, 8.0, 0.40), (0.62, 0.52, 0.42, 1.0))
    for i in range(8):
        ang = 2 * math.pi * i / 8
        hx = mx + 3.0 * math.cos(ang)
        hy = my + 3.0 * math.sin(ang)
        ht._make_box_local(
            f"Strength_Carousel_Pole_{i}",
            (hx, hy, gz + 2.0), (0.10, 0.10, 3.5),
            (0.86, 0.74, 0.58, 1.0))
    ht._make_box_local("Strength_Carousel_Roof",
                       (mx, my, gz + 4.0),
                       (8.6, 8.6, 0.4),
                       (0.78, 0.42, 0.36, 1.0))
    # Ticket booth — striped vertical box
    bx = cx - 14.0
    by = cy
    ht._make_box_local("Strength_TicketBooth_Body",
                       (bx, by, gz + 2.4 / 2),
                       (1.8, 1.8, 2.4), (0.96, 0.92, 0.86, 1.0))
    # Stripes (4 horizontal red bands)
    for i in range(4):
        ht._make_box_local(
            f"Strength_TicketBooth_Stripe_{i}",
            (bx, by, gz + 0.4 + i * 0.5),
            (1.85, 1.85, 0.20), (0.78, 0.42, 0.36, 1.0))
    ht._make_box_local("Strength_TicketBooth_Roof",
                       (bx, by, gz + 2.4 + 0.3),
                       (2.4, 2.4, 0.4),
                       (0.32, 0.28, 0.24, 1.0))
    # Empty lion cage wagon
    lx = cx + 4.0
    ly = cy - 12.0
    ht._make_box_local("Strength_LionWagon_Bed",
                       (lx, ly, gz + 0.6),
                       (5.0, 2.8, 0.4), (0.62, 0.42, 0.30, 1.0))
    # Cage bars — 8 vertical posts
    for i in range(8):
        t = -1 + 2 * i / 7
        ht._make_box_local(
            f"Strength_LionWagon_Bar_{i}",
            (lx + t * 2.2, ly + 1.2, gz + 1.8),
            (0.08, 0.08, 2.0), COL_BLACK_IRON)
        ht._make_box_local(
            f"Strength_LionWagon_Bar_back_{i}",
            (lx + t * 2.2, ly - 1.2, gz + 1.8),
            (0.08, 0.08, 2.0), COL_BLACK_IRON)
    ht._make_box_local("Strength_LionWagon_Top",
                       (lx, ly, gz + 2.9),
                       (5.0, 2.8, 0.3),
                       (0.32, 0.28, 0.24, 1.0))
    # Wagon wheels (4)
    for ox, oy in [(-2.0, -1.6), (+2.0, -1.6),
                   (-2.0, +1.6), (+2.0, +1.6)]:
        ht._make_box_local(
            f"Strength_LionWagon_Wheel_{ox:+.0f}_{oy:+.0f}",
            (lx + ox, ly + oy, gz + 0.35),
            (0.16, 0.7, 0.7), COL_BLACK_IRON)


def _build_chariot_garage():
    """Old Lacombe Service Garage — 2-bay yellow-brick gas station
    + repair garage + vintage pump island + parked tow truck."""
    print("[graustark]   Chariot — Lacombe Service Garage")
    cx, cy = ARCANA_LOCALES['Chariot_Garage'][0]
    gz = graustark_elevation(cx, cy)
    # Main garage body
    W, D, H = 14.0, 9.0, 4.5
    ht._make_box_local("Chariot_Garage_Body",
                       (cx, cy, gz + H / 2),
                       (W, D, H), (0.94, 0.86, 0.42, 1.0))
    # Flat roof + overhang
    ht._make_box_local("Chariot_Garage_Roof",
                       (cx, cy, gz + H + 0.15),
                       (W + 1.2, D + 0.4, 0.30),
                       (0.32, 0.28, 0.24, 1.0))
    # Two roll-up garage doors on the front
    for s in (-1, +1):
        ht._make_box_local(
            f"Chariot_Garage_Door_{s:+d}",
            (cx + s * 3.5, cy - D / 2 - 0.05, gz + 3.5 / 2 + 0.10),
            (3.0, 0.05, 3.5), (0.32, 0.30, 0.28, 1.0))
    # Pump island canopy out front
    pcy = cy - D / 2 - 6.0
    # Canopy
    ht._make_box_local("Chariot_Pump_Canopy",
                       (cx, pcy, gz + 4.5),
                       (8.0, 4.0, 0.50), (0.94, 0.92, 0.86, 1.0))
    # 4 canopy posts
    for i, (ox, oy) in enumerate(
            [(-3.5, -1.6), (+3.5, -1.6),
             (-3.5, +1.6), (+3.5, +1.6)]):
        ht._make_box_local(
            f"Chariot_Pump_CanopyPost_{i}",
            (cx + ox, pcy + oy, gz + 4.5 / 2),
            (0.30, 0.30, 4.5), (0.42, 0.38, 0.32, 1.0))
    # Two vintage pumps under the canopy
    for s in (-1, +1):
        ht._make_box_local(
            f"Chariot_Pump_{s:+d}",
            (cx + s * 1.6, pcy, gz + 1.0),
            (0.7, 0.5, 2.0), (0.78, 0.20, 0.18, 1.0))
        # Hose
        ht._make_box_local(
            f"Chariot_Pump_{s:+d}_Top",
            (cx + s * 1.6, pcy, gz + 2.3),
            (0.5, 0.4, 0.6), (0.96, 0.94, 0.86, 1.0))
    # Parked tow truck on the east side of the lot
    tx, ty = cx + W / 2 + 5.0, cy - 2.0
    ht._make_box_local("Chariot_TowTruck_Body",
                       (tx, ty, gz + 1.4),
                       (2.4, 6.0, 1.8),
                       (0.20, 0.30, 0.42, 1.0))
    ht._make_box_local("Chariot_TowTruck_Cab",
                       (tx, ty + 1.8, gz + 2.6),
                       (2.3, 2.2, 1.2),
                       (0.20, 0.30, 0.42, 1.0))
    ht._make_box_local("Chariot_TowTruck_Boom",
                       (tx, ty - 2.0, gz + 3.0),
                       (0.20, 4.0, 0.20), COL_BLACK_IRON)
    # Wheels
    for ox, oy in [(-1.0, -2.0), (+1.0, -2.0),
                   (-1.0, +2.0), (+1.0, +2.0)]:
        ht._make_box_local(
            f"Chariot_TowTruck_Wheel_{ox:+.0f}_{oy:+.0f}",
            (tx + ox, ty + oy, gz + 0.45),
            (0.34, 0.80, 0.80), COL_BLACK_IRON)


def _build_wheel_casino():
    """Le Roulant — ex-bank with limestone columns + ornate cornice,
    glassed-in neon wheel on the parapet. The seedy interior is
    behind a still-respectable bank facade."""
    print("[graustark]   Wheel — Le Roulant casino")
    cx, cy = ARCANA_LOCALES['Wheel_Casino'][0]
    gz = graustark_elevation(cx, cy)
    W, D, H = 16.0, 14.0, 9.0
    # Rusticated stone base
    ht._make_box_local("Wheel_Casino_Base",
                       (cx, cy, gz + 1.5 / 2),
                       (W + 0.30, D + 0.30, 1.5),
                       (0.62, 0.58, 0.52, 1.0))
    # Body
    ht._make_box_local("Wheel_Casino_Body",
                       (cx, cy, gz + H / 2 + 0.5),
                       (W, D, H - 1.0), COL_LIMESTONE)
    # Side window pattern — 4 tall narrow windows per long side
    for side_sgn in (-1, +1):
        side_x = cx + side_sgn * (W / 2 + 0.05)
        for w in range(4):
            t = -1 + 2 * w / 3
            wy_ = cy + t * (D / 2 - 1.5)
            ht._make_box_local(
                f"Wheel_Casino_Win_{side_sgn:+d}_{w}",
                (side_x, wy_, gz + 5.5),
                (0.10, 1.2, 4.0), COL_GLASS_DARK)
            # Limestone arched cap
            ht._make_box_local(
                f"Wheel_Casino_WinCap_{side_sgn:+d}_{w}",
                (side_x, wy_, gz + 7.7),
                (0.20, 1.4, 0.40), COL_LIMESTONE)
    # Ornate cornice (multiple stacked plates)
    for i, h in enumerate([0.20, 0.30, 0.18]):
        ht._make_box_local(
            f"Wheel_Casino_Cornice_{i}",
            (cx, cy, gz + H + sum([0.20,0.30,0.18][:i]) + h/2),
            (W + 0.4 - i * 0.1, D + 0.4 - i * 0.1, h),
            (0.86, 0.82, 0.74, 1.0))
    # Parapet sign back-board
    # (2026-09-08: the sign stack re-spaced — letters above the cornice,
    # the neon wheel above the letters; the letters used to sit inside
    # the cornice plates)
    ht._make_box_local("Wheel_Casino_ParapetBack",
                       (cx, cy - D / 2 + 0.10, gz + H + 2.2),
                       (W * 0.85, 0.30, 4.0),
                       (0.32, 0.30, 0.30, 1.0))
    # Neon wheel on the parapet (red disc)
    ht._make_box_local("Wheel_Casino_NeonDisc",
                       (cx, cy - D / 2 - 0.05, gz + H + 2.65),
                       (3.0, 0.20, 3.0), COL_NEON_RED)
    # 8 spokes (small dark slivers)
    for i in range(8):
        ang = 2 * math.pi * i / 8
        sox = math.cos(ang) * 1.3
        soz = math.sin(ang) * 1.3
        ht._make_box_local(
            f"Wheel_Casino_Spoke_{i}",
            (cx + sox, cy - D / 2 - 0.10, gz + H + 2.65 + soz),
            (0.10, 0.05, 0.10), (0.32, 0.30, 0.30, 1.0))
    ht._make_sphere_low_local("Wheel_Casino_NeonHub",
                              (cx, cy - D / 2 - 0.10, gz + H + 2.65),
                              0.40, COL_NEON_PINK, rings=2, segments=6)
    # "LE ROULANT" letters on the parapet (3 dark blocks)
    for i, t in enumerate([-1, 0, 1]):
        ht._make_box_local(
            f"Wheel_Casino_Letter_{i}",
            (cx + t * 4.0, cy - D / 2 - 0.10, gz + H + 1.05),
            (2.6, 0.10, 0.7), (0.18, 0.16, 0.16, 1.0))
    # 4 limestone columns at the front (former bank facade)
    for i in range(4):
        t = -1 + 2 * i / 3
        cx_c = cx + t * (W / 2 - 1.5)
        # Pedestal under each column
        ht._make_box_local(
            f"Wheel_Casino_ColPed_{i}",
            (cx_c, cy - D / 2 - 0.6, gz + 0.40),
            (1.1, 1.1, 0.80), COL_LIMESTONE)
        # Shaft
        ht._make_cyl_local(
            f"Wheel_Casino_Column_{i}",
            (cx_c, cy - D / 2 - 0.6, gz + H / 2 + 0.4),
            0.50, H - 0.8, COL_LIMESTONE, segments=8)
        # Capital
        ht._make_box_local(
            f"Wheel_Casino_ColCap_{i}",
            (cx_c, cy - D / 2 - 0.6, gz + H + 0.0),
            (1.2, 1.2, 0.30), COL_LIMESTONE)
    # Glass entry doors between the middle columns
    ht._make_box_local("Wheel_Casino_Doors",
                       (cx, cy - D / 2 - 0.05, gz + 3.0 / 2 + 0.30),
                       (3.5, 0.05, 3.0), COL_GLASS_DARK)
    # Wide front steps
    for s in range(3):
        ht._make_box_local(
            f"Wheel_Casino_Step_{s}",
            (cx, cy - D / 2 - 1.2 - s * 0.4, gz + 0.15 + s * 0.20),
            (W + 1.0 + s * 0.8, 0.4, 0.20), COL_LIMESTONE)
    # Velvet rope stanchions either side of the door (subtle "casino")
    for s in (-1, +1):
        ht._make_box_local(
            f"Wheel_Casino_Stanchion_{s:+d}",
            (cx + s * 2.5, cy - D / 2 - 1.0, gz + 1.0),
            (0.15, 0.15, 1.2), COL_BLACK_IRON)
        ht._make_sphere_low_local(
            f"Wheel_Casino_StanchionBall_{s:+d}",
            (cx + s * 2.5, cy - D / 2 - 1.0, gz + 1.7),
            0.16, (0.82, 0.72, 0.36, 1.0), rings=2, segments=6)


def _build_temperance_lounge():
    """The Mixing Glass — windowless 2-storey cocktail lounge with
    hidden side-alley entrance + single neon sign."""
    print("[graustark]   Temperance — The Mixing Glass")
    cx, cy = ARCANA_LOCALES['Temperance_Lounge'][0]
    gz = graustark_elevation(cx, cy)
    W, D, H = 7.0, 14.0, 7.0
    # Body: no street-facing windows
    ht._make_box_local("Temperance_Lounge_Body",
                       (cx, cy, gz + H / 2),
                       (W, D, H), (0.34, 0.30, 0.28, 1.0))
    # Flat roof
    ht._make_box_local("Temperance_Lounge_Roof",
                       (cx, cy, gz + H + 0.15),
                       (W + 0.3, D + 0.3, 0.30),
                       (0.16, 0.14, 0.14, 1.0))
    # Single neon "THE MIXING GLASS" sign on the front (vertical)
    ht._make_box_local("Temperance_Lounge_Sign",
                       (cx - W / 2 - 0.05, cy + D / 4, gz + 4.0),
                       (0.20, 0.6, 4.0), COL_NEON_PINK)
    # Hidden side-alley entrance — small door on the S short side
    ht._make_box_local("Temperance_Lounge_Door",
                       (cx, cy - D / 2 - 0.05, gz + 1.1),
                       (1.0, 0.10, 2.2), COL_DOOR_DARK)
    # Single small "look-through" glass slot beside the door
    ht._make_box_local("Temperance_Lounge_Peephole",
                       (cx - 0.8, cy - D / 2 - 0.05, gz + 1.7),
                       (0.30, 0.05, 0.30), (0.96, 0.84, 0.42, 1.0))


def _build_sun_garden():
    """Solenade Memorial Garden — walled, with an oak in the
    center, brick paths, a bronze sundial, a low limestone bench."""
    print("[graustark]   Sun — Solenade Memorial Garden")
    cx, cy = ARCANA_LOCALES['Sun_Garden'][0]
    gz = graustark_elevation(cx, cy)
    # Wall — 4 limestone segments around a 16×16 square
    wall_h = 1.2
    for s, w_size, ox, oy in [
            (1, (16.0, 0.40, wall_h),  0.0, -8.0),
            (2, (16.0, 0.40, wall_h),  0.0, +8.0),
            (3, (0.40, 16.0, wall_h), -8.0,  0.0),
            (4, (0.40, 16.0, wall_h), +8.0,  0.0),
    ]:
        ht._make_box_local(
            f"Sun_Garden_Wall_{s}",
            (cx + ox, cy + oy, gz + wall_h / 2),
            w_size, COL_LIMESTONE)
    # Central oak — chunky trunk + broad canopy
    ht._make_cyl_local("Sun_Garden_OakTrunk",
                       (cx, cy, gz + 3.0),
                       0.50, 6.0, (0.38, 0.28, 0.20, 1.0), segments=6)
    ht._make_sphere_low_local("Sun_Garden_OakCanopy",
                              (cx, cy, gz + 6.5),
                              3.5, (0.40, 0.50, 0.32, 1.0),
                              rings=3, segments=8)
    # Brick path — narrow strip from S entrance to oak
    ht._make_box_local("Sun_Garden_Path_N",
                       (cx, cy - 4.0, gz + 0.04),
                       (1.2, 8.0, 0.08), COL_BRICK_RED)
    # Low bench at N end
    ht._make_box_local("Sun_Garden_Bench",
                       (cx, cy + 5.5, gz + 0.5 / 2 + 0.10),
                       (3.6, 0.6, 0.50), COL_LIMESTONE)
    # Bronze sundial — tilted box on a small column
    ht._make_box_local("Sun_Garden_Sundial_Base",
                       (cx + 4.0, cy, gz + 0.5),
                       (0.6, 0.6, 1.0), COL_LIMESTONE)
    ht._make_box_local("Sun_Garden_Sundial_Disc",
                       (cx + 4.0, cy, gz + 1.06),
                       (0.7, 0.7, 0.04),
                       (0.62, 0.46, 0.20, 1.0))
    ht._make_box_local("Sun_Garden_Sundial_Gnomon",
                       (cx + 4.0, cy, gz + 1.25),
                       (0.05, 0.4, 0.40),
                       (0.62, 0.46, 0.20, 1.0))
    # Iron gate at the S entrance
    ht._make_box_local("Sun_Garden_Gate",
                       (cx, cy - 8.0, gz + 1.0),
                       (1.8, 0.10, 2.0), COL_BLACK_IRON)


def _build_world_frogshop():
    """Frog Knows Best — wooden roadside aquarium / bait shop with
    a painted frog above the door, tin roof, screened porch."""
    print("[graustark]   World — Frog Knows Best")
    cx, cy = ARCANA_LOCALES['World_FrogShop'][0]
    gz = graustark_elevation(cx, cy)
    # Tiny shotgun-style shop on stilts (delta cottage style)
    W, D, H = 5.0, 9.0, 3.6
    crawl = 0.8
    # 4 pilings
    for ox, oy in [(-W/2+0.4, -D/2+0.4), (+W/2-0.4, -D/2+0.4),
                   (-W/2+0.4, +D/2-0.4), (+W/2-0.4, +D/2-0.4)]:
        ht._make_box_local(
            f"World_FrogShop_Pile_{ox:+.1f}_{oy:+.1f}",
            (cx + ox, cy + oy, gz + crawl / 2),
            (0.24, 0.24, crawl), COL_PILING)
    body_z = gz + crawl
    ht._make_box_local("World_FrogShop_Body",
                       (cx, cy, body_z + H / 2),
                       (W, D, H), (0.42, 0.58, 0.36, 1.0))
    # Tin roof — pitched
    ht._make_box_local("World_FrogShop_Roof",
                       (cx, cy, body_z + H + 0.30),
                       (W + 0.4, D + 0.4, 0.60), COL_TIN_RUSTED)
    ht._make_box_local("World_FrogShop_Ridge",
                       (cx, cy, body_z + H + 0.90),
                       (W * 0.20, D * 0.80, 0.40), COL_TIN_RUSTED)
    # Screened porch on the front
    porch_d = 1.6
    pcy = cy - D / 2 - porch_d / 2
    ht._make_box_local("World_FrogShop_Porch_Deck",
                       (cx, pcy, body_z + 0.05),
                       (W, porch_d, 0.10), COL_PORCH_FLOOR)
    # Two porch posts
    for s in (-1, +1):
        ht._make_box_local(
            f"World_FrogShop_PorchPost_{s:+d}",
            (cx + s * (W / 2 - 0.3), pcy, body_z + 1.5),
            (0.14, 0.14, 3.0), (0.42, 0.58, 0.36, 1.0))
    # Painted frog above the door (small green box with eyes)
    ht._make_box_local("World_FrogShop_FrogSign",
                       (cx, cy - D / 2 - 0.05, body_z + 2.8),
                       (1.8, 0.10, 0.9), (0.30, 0.62, 0.30, 1.0))
    # Two frog eyes (small white blocks)
    for s in (-1, +1):
        ht._make_box_local(
            f"World_FrogShop_FrogEye_{s:+d}",
            (cx + s * 0.4, cy - D / 2 - 0.10, body_z + 3.1),
            (0.20, 0.05, 0.20), (0.96, 0.94, 0.86, 1.0))
    # Front door
    ht._make_box_local("World_FrogShop_Door",
                       (cx, cy - D / 2 - 0.05, body_z + 1.1),
                       (1.0, 0.10, 2.2), COL_DOOR_DARK)
    # Side window with aquarium-blue glow
    ht._make_box_local("World_FrogShop_AquariumWin",
                       (cx + W / 2 + 0.05, cy + 1.0, body_z + 1.6),
                       (0.05, 2.4, 1.6), (0.30, 0.68, 0.78, 1.0))


# ── STREETCAR RAIL  (NOLA touch in downtown) ───────────────────

def _build_streetcar_rail():
    """A short embedded steel-rail strip in the SR12 pavement
    through downtown — the NOLA streetcar suggestion the plan
    called for. Plus one parked car at a 'station' stop."""
    print("[graustark]   streetcar rail (downtown SR12)")
    # Rails run along SR12 in the downtown band (-120 to +260 in Y)
    rail_y_start = -120.0
    rail_y_end = +260.0
    rail_z = graustark_elevation(-180, 0) + 2.5 + 0.05  # SR12 deck
    # Two parallel rails, embedded down the centerline
    for s in (-1, +1):
        ht._make_box_local(
            f"Graustark_Streetcar_Rail_{s:+d}",
            (-180.0 + s * 0.6, (rail_y_start + rail_y_end) / 2,
             rail_z),
            (0.08, rail_y_end - rail_y_start, 0.04),
            COL_RAIL_STEEL)
    # Streetcar "stop" sign + bench at one point (call it the
    # "Front St" stop, mid-downtown)
    sx = -190.0
    sy = +60.0
    gz = graustark_elevation(sx, sy)
    # Iron pole + green disc sign
    ht._make_box_local("Graustark_Streetcar_StopPole",
                       (sx, sy, gz + 1.4),
                       (0.10, 0.10, 2.8), COL_BLACK_IRON)
    ht._make_box_local("Graustark_Streetcar_StopSign",
                       (sx, sy + 0.10, gz + 2.8),
                       (0.50, 0.05, 0.50),
                       (0.30, 0.46, 0.36, 1.0))


# ── MARDI GRAS BEADS  (on FQ balcony railings) ─────────────────

def _build_mardi_gras_beads():
    """Scatter strands of beads draped on the wrought-iron
    railings of the Bourbon Quarter row buildings. Three colours
    per balcony: gold + purple + green. Small but distinctive."""
    print("[graustark]   Mardi Gras beads on FQ balconies")
    block_cx = -320.0
    block_cy = +90.0
    spacing_y = 8.0
    # Each FQ row building has its balcony at band_z + 0.20 + 0.55
    # = ~4.55m above ground (NIPPLE_Z + 0.05 + railing height).
    bead_z_offset = 4.40
    bead_colors = [
        (0.85, 0.62, 0.20, 1.0),    # gold
        (0.52, 0.22, 0.46, 1.0),    # purple
        (0.30, 0.62, 0.32, 1.0),    # green
    ]
    for i in range(5):
        by = block_cy + (i - 2) * spacing_y
        gz_b = graustark_elevation(block_cx, by) + bead_z_offset
        # Three strands, each a thin horizontal box draped along
        # the balcony, slight Y offset
        for c, color in enumerate(bead_colors):
            ht._make_box_local(
                f"Graustark_FQ_Beads_{i}_{c}",
                (block_cx - 4.0, by, gz_b - c * 0.05),
                (0.05, 6.0, 0.05), color)


# ── TELEPHONE BOOTH  (period 80s/90s detail) ───────────────────

def _build_telephone_booth():
    """Single phone booth near the bus stop. Period-correct
    signifier — small towns kept these around until ~2010."""
    print("[graustark]   telephone booth")
    cx, cy = -174.0, +55.0
    gz = graustark_elevation(cx, cy)
    # Body — narrow vertical box
    ht._make_box_local("Graustark_Phone_Body",
                       (cx, cy, gz + 1.20),
                       (0.90, 0.90, 2.40),
                       (0.20, 0.30, 0.50, 1.0))   # signature blue
    # Glass panels on 3 sides (front + two sides)
    ht._make_box_local("Graustark_Phone_Window_F",
                       (cx, cy - 0.46, gz + 1.40),
                       (0.80, 0.05, 1.60), COL_GLASS_DARK)
    for s in (-1, +1):
        ht._make_box_local(
            f"Graustark_Phone_Window_{s:+d}",
            (cx + s * 0.46, cy, gz + 1.40),
            (0.05, 0.80, 1.60), COL_GLASS_DARK)
    # Roof cap with "PHONE" sign band
    ht._make_box_local("Graustark_Phone_RoofCap",
                       (cx, cy, gz + 2.55),
                       (1.00, 1.00, 0.20),
                       (0.20, 0.30, 0.50, 1.0))
    ht._make_box_local("Graustark_Phone_Sign",
                       (cx, cy - 0.51, gz + 2.55),
                       (0.80, 0.05, 0.20),
                       (0.96, 0.94, 0.78, 1.0))


# ── CRAB TRAPS  (fishing dock detail) ──────────────────────────
COL_TRAP_WIRE = (0.42, 0.38, 0.30, 1.0)


def _emit_crab_trap_pile(name, cx, cy):
    """Stack of 3-4 wire crab traps at a dock corner."""
    if _in_ruin_fill(cx, cy):
        return      # under the ruin fill (2026-10-04)
    gz = graustark_elevation(cx, cy)
    for i in range(4):
        ht._make_box_local(
            f"{name}_Trap_{i}",
            (cx + (i % 2) * 0.08, cy + (i % 3) * 0.06,
             gz + 0.20 + i * 0.40),      # trap on trap (2026-09-09)
            (0.80, 0.80, 0.40), COL_TRAP_WIRE)


def _build_crab_trap_piles():
    """A few crab-trap stacks at the dock locations."""
    print("[graustark]   crab trap piles")
    # Lighthouse pier end
    lx, ly = ARCANA_LOCALES['Hermit_Lighthouse'][0]
    _emit_crab_trap_pile("Graustark_CrabTrap_Lighthouse",
                          lx + 2.5, ly + 16.0)
    # Frog shop side (it sells bait — has traps)
    fx, fy = ARCANA_LOCALES['World_FrogShop'][0]
    _emit_crab_trap_pile("Graustark_CrabTrap_FrogShop",
                          fx + 4.0, fy - 2.0)
    # Drive-In's lot has nothing to do with crabs, but the bayou-
    # side neighborhood needs another pile — put at -50, -250
    # on the levee
    _emit_crab_trap_pile("Graustark_CrabTrap_Levee",
                          -50.0, -250.0)


# ── AMBULANCE  (hospital ER) ────────────────────────────────────

def _build_ambulance():
    """Single white ambulance parked at the Death-hospital ER bay."""
    print("[graustark]   ambulance")
    hx, hy = ARCANA_LOCALES['Death_Hospital'][0]
    # Park to the east side of the hospital, facing -Y
    ax = hx + 22.0
    ay = hy + 8.0
    gz = graustark_elevation(ax, ay)
    # Body (boxier than a sedan)
    ht._make_box_local("Graustark_Ambulance_Body",
                       (ax, ay, gz + 1.0),
                       (2.4, 6.0, 1.8),
                       (0.96, 0.94, 0.88, 1.0))
    # Cab (smaller front section)
    ht._make_box_local("Graustark_Ambulance_Cab",
                       (ax, ay - 1.8, gz + 2.1),
                       (2.3, 2.4, 0.6),
                       (0.96, 0.94, 0.88, 1.0))
    # Red cross on the side (two crossed strips)
    for ang_i, (ox, oy) in enumerate([(0, 1.6), (0, -1.6)]):
        ht._make_box_local(
            f"Graustark_Ambulance_CrossV_{ang_i}",
            (ax + 1.21, ay + oy * 0.5, gz + 1.0),
            (0.04, 0.20, 0.80), COL_SIGN_RED)
        ht._make_box_local(
            f"Graustark_Ambulance_CrossH_{ang_i}",
            (ax + 1.21, ay + oy * 0.5, gz + 1.0),
            (0.04, 0.80, 0.20), COL_SIGN_RED)
    # Light bar on the roof (red flashing strip)
    ht._make_box_local("Graustark_Ambulance_LightBar",
                       (ax, ay + 1.5, gz + 2.55),
                       (1.8, 0.4, 0.20), COL_SIGN_RED)
    # 4 wheels
    for ox, oy in [(-1.0, -2.0), (+1.0, -2.0),
                   (-1.0, +2.0), (+1.0, +2.0)]:
        ht._make_box_local(
            f"Graustark_Ambulance_Wheel_{ox:+.0f}_{oy:+.0f}",
            (ax + ox, ay + oy, gz + 0.42),
            (0.32, 0.78, 0.78), COL_BLACK_IRON)


# ── CEMETERY FLOWERS  (offerings on some tombs) ─────────────────

def _build_cemetery_flowers():
    """Small flower clumps on ~25% of the cemetery tombs — the
    'this is a living cemetery' detail."""
    print("[graustark]   cemetery flowers")
    cx, cy = ARCANA_LOCALES['Judgement_Cemetery'][0]
    count = 0
    for gxi, ox in enumerate(range(-18, 19, 4)):
        for gyi, oy in enumerate(range(-18, 19, 5)):
            if abs(ox) < 6 and abs(oy) < 4:
                continue
            seed = (abs(gxi * 13 + gyi * 17)) % 100
            if seed >= 25:
                continue
            tx = cx + ox; ty = cy + oy
            tz = graustark_elevation(tx, ty)
            t_h = 1.6 + (seed % 7) * 0.10   # match the tomb build
            # Small bouquet on top of the tomb
            flower_colors = [
                (0.86, 0.42, 0.52, 1.0),    # pink
                (0.94, 0.86, 0.32, 1.0),    # yellow
                (0.78, 0.18, 0.20, 1.0),    # red
            ]
            fc = flower_colors[seed % 3]
            ht._make_box_local(
                f"Graustark_TombFlowers_{gxi}_{gyi}",
                (tx, ty + 0.5, tz + t_h + 0.30),
                (0.30, 0.20, 0.30), fc)
            # Green stems below the bloom
            ht._make_box_local(
                f"Graustark_TombStems_{gxi}_{gyi}",
                (tx, ty + 0.5, tz + t_h + 0.10),
                (0.10, 0.10, 0.25),
                (0.30, 0.46, 0.26, 1.0))
            count += 1
    print(f"[graustark]     placed {count} tomb flower offerings")


# ── TRAIN TRACKS  (south of HWY 90) ─────────────────────────────
COL_RAIL_STEEL = (0.38, 0.30, 0.22, 1.0)
COL_TIE_WOOD   = (0.32, 0.20, 0.14, 1.0)
COL_BALLAST    = (0.50, 0.46, 0.40, 1.0)


def _build_train_tracks():
    """A pair of rails running W-E across the south end of the
    district at Y=-400, with wooden ties and ballast. Crosses the
    bayou via a small trestle just south of the truss bridge."""
    print("[graustark]   train tracks (south edge)")
    track_cy = -400.0
    track_x0 = -600.0
    track_x1 = +600.0
    # Ballast strip
    ht._make_box_local("Graustark_Track_Ballast",
                       ((track_x0 + track_x1) / 2, track_cy,
                        graustark_elevation(0, track_cy) + 0.18),
                       (track_x1 - track_x0, 4.0, 0.20),
                       COL_BALLAST)
    # Two parallel rails (steel I-beams, 1.5m apart)
    for s in (-1, +1):
        ht._make_box_local(
            f"Graustark_Track_Rail_{s:+d}",
            ((track_x0 + track_x1) / 2, track_cy + s * 0.75,
             graustark_elevation(0, track_cy) + 0.36),
            (track_x1 - track_x0, 0.16, 0.14), COL_RAIL_STEEL)
    # Wooden ties (every 3m, but downsample for tri budget — 1 per 8m)
    n_ties = int((track_x1 - track_x0) / 8) + 1
    for i in range(n_ties):
        tx = track_x0 + i * 8.0
        ty = track_cy
        ht._make_box_local(
            f"Graustark_Track_Tie_{i}",
            (tx, ty, graustark_elevation(tx, ty) + 0.25),
            (0.40, 2.6, 0.18), COL_TIE_WOOD)
    # Single railroad-crossing sign at the SR12 intersection
    cx_sign = -180.0
    cy_sign = track_cy + 10.0
    gz_sign = graustark_elevation(cx_sign, cy_sign)
    ht._make_box_local("Graustark_RR_Crossing_Pole",
                       (cx_sign, cy_sign, gz_sign + 2.0),
                       (0.12, 0.12, 4.0), COL_POWER_POLE)
    # X-shape from two crossed boxes (white "RAILROAD CROSSING")
    for ang in (45, -45):
        ar = math.radians(ang)
        ht._make_box_local(
            f"Graustark_RR_Crossing_Sign_{ang:+d}",
            (cx_sign, cy_sign + 0.15, gz_sign + 3.4),
            (1.5 * math.cos(ar) * 2, 0.06, 0.30),
            COL_LANE_WHITE)


# ── CEMETERY WALKING PATHS  (between tomb rows) ─────────────────

def _build_cemetery_paths():
    """Concrete walking paths between the cemetery's tomb grid
    and around the central mausoleum. Makes the cemetery read as
    a place pedestrians actually visit."""
    print("[graustark]   cemetery paths")
    cx, cy = ARCANA_LOCALES['Judgement_Cemetery'][0]
    gz = graustark_elevation(cx, cy)
    # Main N-S path through the center (skip the central
    # mausoleum)
    for seg in [(-22, -8), (+8, +22)]:
        y0, y1 = seg
        ht._make_box_local(
            f"Graustark_CemPath_NS_{y0}_{y1}",
            (cx, cy + (y0 + y1) / 2, gz + 0.06),
            (1.4, y1 - y0, 0.04), COL_CONCRETE)
    # 3 E-W cross paths
    for y_off in (-12, +6, +14):
        ht._make_box_local(
            f"Graustark_CemPath_EW_{y_off:+d}",
            (cx, cy + y_off, gz + 0.06),
            (40.0, 1.0, 0.04), COL_CONCRETE)
    # Entry walk from the perimeter fence on the S side
    ht._make_box_local(
        "Graustark_CemPath_Entry",
        (cx, cy - 22.0, gz + 0.06),
        (1.6, 4.0, 0.04), COL_CONCRETE)


# ── TOWN SQUARE STATUE  (founder monument) ─────────────────────

def _build_town_square_statue():
    """Bronze figure on a granite plinth at the front of the
    courthouse. The town's symbolic anchor."""
    print("[graustark]   town square statue")
    cx, cy = ARCANA_LOCALES['Justice_Courthouse'][0]
    # Place between the courthouse front steps and the bandstand
    # (cy-22 put it exactly ON the lamppost ring, radius 22)
    sx, sy = cx, cy - 30.0
    gz = graustark_elevation(sx, sy)
    # Granite plinth (3-tier)
    for i, (h, w) in enumerate([(1.0, 2.4), (0.30, 2.0), (0.20, 1.8)]):
        ht._make_box_local(
            f"Graustark_Statue_Plinth_{i}",
            (sx, sy, gz + sum([1.0,0.30,0.20][:i]) + h / 2),
            (w, w, h), (0.42, 0.40, 0.38, 1.0))
    # Bronze figure (single primitive body + head)
    fig_z = gz + 1.5
    ht._make_box_local("Graustark_Statue_Legs",
                       (sx, sy, fig_z + 0.5),
                       (0.36, 0.30, 1.0),
                       (0.42, 0.30, 0.18, 1.0))
    ht._make_box_local("Graustark_Statue_Torso",
                       (sx, sy, fig_z + 1.4),
                       (0.55, 0.36, 0.8),
                       (0.42, 0.30, 0.18, 1.0))
    ht._make_box_local("Graustark_Statue_Head",
                       (sx, sy, fig_z + 1.94),
                       (0.22, 0.22, 0.28),
                       (0.42, 0.30, 0.18, 1.0))
    # Outstretched arm (pointing forward)
    ht._make_box_local("Graustark_Statue_Arm",
                       (sx, sy - 0.40, fig_z + 1.6),
                       (0.16, 0.80, 0.18),
                       (0.42, 0.30, 0.18, 1.0))
    # Inscription plate on the plinth: ON its face (2026-11-08: at
    # sy - 1.10 it sat 7.5 cm inside the 2.4 m plinth, never seen)
    ht._make_box_local("Graustark_Statue_Plaque",
                       (sx, sy - 1.225, gz + 0.6),
                       (1.2, 0.05, 0.40),
                       (0.36, 0.26, 0.16, 1.0))


# ── SUBURBAN FRONT-YARD HEDGES  (landscaping) ──────────────────

def _build_suburban_hedges():
    """Small hedge boxes flanking each suburban driveway. The
    landscape detail that distinguishes a maintained yard from
    just a lot."""
    print("[graustark]   suburban hedges")
    LOT_GRID_X = [-540, -480, -420, -360, -300]
    LOT_GRID_Y = [+360, +290, +220, +150, +80, +10]
    count = 0
    for ri, gy in enumerate(LOT_GRID_Y):
        for ci, gx in enumerate(LOT_GRID_X):
            if (ri == 2 and ci == 2) or (ri == 4 and ci == 4):
                continue
            # Two hedges flanking the driveway (centered between
            # picket fence segments), positioned ~3m back from
            # the street curb
            hedge_y = gy + 18.0
            gz_h = graustark_elevation(gx, hedge_y)
            for s in (-1, +1):
                ht._make_box_local(
                    f"Graustark_Hedge_R{ri}C{ci}_{s:+d}",
                    (gx + s * 3.0, hedge_y, gz_h + 0.50),
                    (1.8, 0.80, 1.00),
                    (0.30, 0.46, 0.26, 1.0))
                count += 1
    print(f"[graustark]     placed {count} hedge boxes")


# ── STRIP MALL  (the canonical Lafayette outskirts vernacular) ─

def _build_sr12_strip_mall():
    """Faded strip mall on SR12 — 5 connected storefronts under
    one continuous flat roof, half-empty parking lot in front.
    Drive-thru daiquiri stand at the south end."""
    print("[graustark]   SR12 strip mall")
    block_cx = -140.0
    block_cy = -100.0      # south of Wharf St, north of garage
    # Continuous body — 40m wide × 12m deep × 4m tall
    BLOCK_W, BLOCK_D, BLOCK_H = 40.0, 12.0, 4.0
    gz = graustark_elevation(block_cx, block_cy)
    ht._make_box_local("Graustark_StripMall_Body",
                       (block_cx, block_cy, gz + BLOCK_H / 2),
                       (BLOCK_W, BLOCK_D, BLOCK_H), COL_CONCRETE)
    # Flat roof overhang
    ht._make_box_local("Graustark_StripMall_Roof",
                       (block_cx, block_cy - BLOCK_D / 2 + 1.5,
                        gz + BLOCK_H + 0.10),
                       (BLOCK_W + 1.0, 3.5, 0.20),
                       (0.32, 0.30, 0.28, 1.0))
    # 5 storefronts: faded chain signs in different colors
    sign_colors = [
        (0.78, 0.32, 0.20, 1.0),    # faded red (PIZZA HUT-ish)
        (0.86, 0.66, 0.22, 1.0),    # mustard yellow (POPEYES-ish)
        (0.20, 0.46, 0.62, 1.0),    # blue (laundromat)
        (0.78, 0.22, 0.34, 1.0),    # pink (dollar store)
        (0.38, 0.40, 0.42, 1.0),    # grey (vacant)
    ]
    for i, sign_col in enumerate(sign_colors):
        store_cx = block_cx + (i - 2) * 8.0
        front_cy = block_cy - BLOCK_D / 2 - 0.05
        # Glass storefront window
        ht._make_box_local(
            f"Graustark_StripMall_Window_{i}",
            (store_cx, front_cy, gz + 1.6),
            (6.0, 0.05, 2.4), COL_GLASS_DARK)
        # Door (narrow box in middle of each storefront)
        ht._make_box_local(
            f"Graustark_StripMall_Door_{i}",
            (store_cx + 2.5, front_cy, gz + 1.2),
            (0.90, 0.05, 2.4), COL_DOOR_DARK)
        # Sign band above the storefront
        ht._make_box_local(
            f"Graustark_StripMall_Sign_{i}",
            (store_cx, front_cy - 0.05, gz + 3.4),
            (7.0, 0.20, 0.80), sign_col)
    # Parking lot in front (asphalt strip)
    ht._make_box_local("Graustark_StripMall_Lot",
                       (block_cx, block_cy - BLOCK_D / 2 - 12.0,
                        gz + 0.03),
                       (BLOCK_W + 4.0, 20.0, 0.06),
                       (0.16, 0.16, 0.16, 1.0))
    # White parking-line stripes (8 spots)
    for sp in range(8):
        t = -1 + 2 * sp / 7
        ht._make_box_local(
            f"Graustark_StripMall_LotLine_{sp}",
            (block_cx + t * (BLOCK_W / 2 - 2.0),
             block_cy - BLOCK_D / 2 - 12.0,
             gz + 0.07),
            (0.12, 5.0, 0.02), COL_LANE_WHITE)
    # 2 parked cars in the lot for life
    for c_i, (ox, oy) in enumerate([(-12.0, -10.0), (+8.0, -10.0)]):
        seed = (abs(int(ox * 13) + int(oy * 17))) % len(_CAR_PALETTES)
        _emit_parked_car(
            f"Graustark_StripMall_Car_{c_i}",
            block_cx + ox, block_cy + oy, '-Y',
            _CAR_PALETTES[seed])
    # Drive-thru daiquiri stand at south end — small detached
    # box with a service window + a sign
    dx = block_cx + BLOCK_W / 2 + 8.0
    dy = block_cy + 4.0
    dz = graustark_elevation(dx, dy)
    ht._make_box_local("Graustark_DaiquiriStand_Body",
                       (dx, dy, dz + 1.8),
                       (4.0, 4.0, 3.6), (0.94, 0.86, 0.42, 1.0))
    ht._make_box_local("Graustark_DaiquiriStand_Roof",
                       (dx, dy, dz + 3.7),
                       (4.6, 4.6, 0.30),
                       (0.32, 0.30, 0.28, 1.0))
    ht._make_box_local("Graustark_DaiquiriStand_Window",
                       (dx - 2.05, dy, dz + 1.6),
                       (0.10, 1.6, 1.0), COL_GLASS_DARK)
    # Hot pink "DAIQUIRIS" sign on the roof
    ht._make_box_local("Graustark_DaiquiriStand_Sign",
                       (dx, dy - 2.05, dz + 4.6),
                       (3.0, 0.20, 1.0),
                       (0.95, 0.32, 0.62, 1.0))


# ── SIDEWALKS  (concrete strips along the arterials) ───────────

def _build_sidewalks():
    """Concrete sidewalks alongside HWY 90 + SR12 + River Rd
    (where they exist in the district outside the RF zone)."""
    print("[graustark]   sidewalks")
    # SR12 — both sides
    sr12 = next(r for r in GRAUSTARK_ROADS if r[0] == 'SR12')
    sm = _smooth_polyline([(w[0], w[1]) for w in sr12[1]],
                          samples_per_seg=4)
    for side_sgn in (-1, +1):
        for i in range(len(sm) - 1):
            sx0, sy0 = sm[i]; sx1, sy1 = sm[i + 1]
            mx = (sx0 + sx1) / 2
            my = (sy0 + sy1) / 2
            # Skip in RF zone band
            if -150 <= my <= +150:
                continue
            dx, dy = sx1 - sx0, sy1 - sy0
            seg_len = math.hypot(dx, dy)
            ht._make_box_local(
                f"Graustark_SW_SR12_{side_sgn:+d}_{i}",
                (mx + side_sgn * 8.0, my, 2.7),
                (1.6, seg_len * 0.95, 0.10), COL_CONCRETE)
    print("[graustark]     sidewalks placed (SR12 both sides)")


# ── BUS STOP  (at the church / SR12 corner) ─────────────────────

def _build_bus_stop():
    """Single bus shelter at SR12 + Wharf street corner."""
    print("[graustark]   bus stop")
    cx, cy = -172.0, +50.0
    gz = graustark_elevation(cx, cy)
    # Bench
    ht._make_box_local("Graustark_BusStop_Bench",
                       (cx, cy, gz + 0.55),
                       (2.4, 0.50, 0.40),
                       (0.40, 0.30, 0.22, 1.0))
    # 4 vertical posts holding up the roof
    for ox, oy in [(-1.1, -0.3), (+1.1, -0.3),
                   (-1.1, +0.3), (+1.1, +0.3)]:
        ht._make_box_local(
            f"Graustark_BusStop_Post_{ox:+.1f}_{oy:+.1f}",
            (cx + ox, cy + oy, gz + 1.4),
            (0.10, 0.10, 2.8), COL_BLACK_IRON)
    # Plexiglass back panel
    ht._make_box_local("Graustark_BusStop_Back",
                       (cx, cy + 0.4, gz + 1.6),
                       (2.4, 0.05, 2.0), COL_GLASS_DARK)
    # Roof
    ht._make_box_local("Graustark_BusStop_Roof",
                       (cx, cy, gz + 2.85),
                       (2.8, 1.4, 0.15),
                       (0.32, 0.30, 0.28, 1.0))
    # GRAUSTARK TRANSIT sign on the back panel
    ht._make_box_local("Graustark_BusStop_Sign",
                       (cx, cy + 0.43, gz + 2.3),
                       (1.6, 0.06, 0.40),
                       (0.28, 0.46, 0.42, 1.0))


# ── BOARDWALKS  (raised plank paths over tidal flats) ──────────
COL_PLANK = (0.55, 0.42, 0.30, 1.0)


def _build_boardwalks():
    """Wooden plank paths connecting levee cottages to bayou-edge
    decks. Visible from any street view in town, signature
    delta-cottage detail."""
    print("[graustark]   bayou boardwalks")
    # Pick the same levee road we used for cottage placement
    levee_road = next(r for r in GRAUSTARK_ROADS if r[0] == 'LeveeCrest_W')
    sm = _smooth_polyline([(w[0], w[1]) for w in levee_road[1]],
                          samples_per_seg=8)
    count = 0
    for i in range(0, len(sm), 3):
        sx, sy = sm[i]
        if (RF_ZONE_X[0] - 30 <= sx <= RF_ZONE_X[1] + 30
                and RF_ZONE_Y[0] - 30 <= sy <= RF_ZONE_Y[1] + 30):
            continue
        # Cottage end (start of boardwalk)
        if i + 1 < len(sm):
            x1, y1 = sm[i + 1]
        else:
            x1, y1 = sm[i - 1]
        dx, dy = x1 - sx, y1 - sy
        seg = math.hypot(dx, dy) or 1
        nx, ny = -dy / seg, dx / seg
        cottage_x = sx + nx * 22
        cottage_y = sy + ny * 22
        if graustark_elevation(cottage_x, cottage_y) < 1.0:
            continue
        # Boardwalk goes east toward the bayou (negative levee
        # crest side = east). Boardwalk endpoint ~10m east into
        # the tidal band.
        end_x = cottage_x + nx * 12
        end_y = cottage_y + ny * 12
        seg_len = math.hypot(end_x - cottage_x, end_y - cottage_y)
        seg_dir_x = (end_x - cottage_x) / seg_len
        seg_dir_y = (end_y - cottage_y) / seg_len
        perp_x = -seg_dir_y
        perp_y = seg_dir_x
        # Plank deck (slightly raised at sea level)
        mid_x = (cottage_x + end_x) / 2
        mid_y = (cottage_y + end_y) / 2
        if abs(seg_dir_x) > abs(seg_dir_y):
            plank_size = (seg_len, 1.2, 0.10)
        else:
            plank_size = (1.2, seg_len, 0.10)
        ht._make_box_local(
            f"Graustark_Boardwalk_{count}_Deck",
            (mid_x, mid_y, 0.40),
            plank_size, COL_PLANK)
        # 4 pilings under the deck
        for p in range(4):
            t = -0.4 + 0.8 * p / 3
            px = cottage_x + (end_x - cottage_x) * (0.5 + t)
            py = cottage_y + (end_y - cottage_y) * (0.5 + t)
            ht._make_box_local(
                f"Graustark_Boardwalk_{count}_Pile_{p}",
                (px, py, -0.50),
                (0.20, 0.20, 2.0), COL_PILING)
        # Small floating deck at the bayou end
        ht._make_box_local(
            f"Graustark_Boardwalk_{count}_EndDeck",
            (end_x, end_y, BAYOU_WATER_Z + 0.30),
            (2.4, 2.4, 0.12), COL_PLANK)
        count += 1
    print(f"[graustark]     placed {count} boardwalks")


# ── FQ AWNINGS  (Bourbon Quarter ground-floor shop awnings) ────
COL_AWNING_RED   = (0.66, 0.20, 0.18, 1.0)
COL_AWNING_GREEN = (0.20, 0.36, 0.28, 1.0)
COL_AWNING_BLUE  = (0.20, 0.30, 0.48, 1.0)
COL_AWNING_GOLD  = (0.78, 0.62, 0.22, 1.0)
COL_AWNING_PURP  = (0.42, 0.22, 0.46, 1.0)


def _build_fq_awnings():
    """Awnings extending out over the storefront of each FQ row
    building. Five different colors, period New Orleans look."""
    print("[graustark]   FQ awnings")
    block_cx = -320.0
    block_cy = +90.0
    spacing_y = 8.0
    colors = [COL_AWNING_RED, COL_AWNING_GREEN, COL_AWNING_GOLD,
              COL_AWNING_BLUE, COL_AWNING_PURP]
    for i in range(5):
        by = block_cy + (i - 2) * spacing_y
        # Awning hangs off the front (street side, west = -X)
        # at ground-floor height
        ax = block_cx - 5.5      # 1m forward of building front
        ay = by
        gz = graustark_elevation(ax, ay)
        ht._make_box_local(
            f"Graustark_FQ_Awning_{i}",
            (ax, ay, gz + 3.20),
            (2.0, 6.0, 0.06), colors[i])
        # 2 small support brackets (iron rods to the building)
        for s in (-1, +1):
            ht._make_box_local(
                f"Graustark_FQ_Awning_{i}_Bracket_{s:+d}",
                (block_cx - 4.0, by + s * 2.5, gz + 3.0),
                (3.0, 0.06, 0.06), COL_BLACK_IRON)
    print(f"[graustark]     placed 5 FQ awnings")


# ── LEVEE COTTAGE MAILBOXES ─────────────────────────────────────

def _build_cottage_mailboxes():
    """Mailbox at the curb of each levee-crest cottage."""
    print("[graustark]   levee cottage mailboxes")
    levee_road = next(r for r in GRAUSTARK_ROADS if r[0] == 'LeveeCrest_W')
    sm = _smooth_polyline([(w[0], w[1]) for w in levee_road[1]],
                          samples_per_seg=8)
    count = 0
    for i in range(0, len(sm), 3):
        sx, sy = sm[i]
        if (RF_ZONE_X[0] - 30 <= sx <= RF_ZONE_X[1] + 30
                and RF_ZONE_Y[0] - 30 <= sy <= RF_ZONE_Y[1] + 30):
            continue
        if i + 1 < len(sm):
            x1, y1 = sm[i + 1]
        else:
            x1, y1 = sm[i - 1]
        dx, dy = x1 - sx, y1 - sy
        seg = math.hypot(dx, dy) or 1
        nx, ny = -dy / seg, dx / seg
        # Mailbox at the cottage-WEST side (toward levee road)
        mx = sx + nx * 4 * (-1)
        my = sy + ny * 4 * (-1)
        # Skip if the cottage was skipped earlier
        cottage_x = sx + nx * 22
        cottage_y = sy + ny * 22
        if graustark_elevation(cottage_x, cottage_y) < 1.0:
            continue
        gz = graustark_elevation(mx, my)
        ht._make_box_local(
            f"Graustark_LeveeMailbox_Post_{count}",
            (mx, my, gz + 0.6),
            (0.10, 0.10, 1.2), COL_DOOR_DARK)
        ht._make_box_local(
            f"Graustark_LeveeMailbox_Box_{count}",
            (mx, my, gz + 1.30),
            (0.45, 0.30, 0.25),
            (0.62, 0.36, 0.20, 1.0))
        count += 1
    print(f"[graustark]     placed {count} cottage mailboxes")


# ── LIGHTHOUSE DOCK  (Hermit Bayou Lighthouse pier) ─────────────

def _build_lighthouse_dock():
    """Wooden pier from the lighthouse platform out to deeper
    water + small mooring posts."""
    print("[graustark]   lighthouse dock")
    lx, ly = ARCANA_LOCALES['Hermit_Lighthouse'][0]
    if _in_ruin_fill(lx, ly + 5.0):
        # 2026-10-04: the quarter is limestone fill now (RUIN_FILL) —
        # a pier running north from the pad would be a boardwalk laid
        # on dry ground, through Joanna's void. No dock here.
        print("[graustark]     (skipped — lighthouse pad sits on the ruin fill)")
        return
    # Pier extends 12m to the north (toward the bayou main channel)
    pier_dir_x, pier_dir_y = 0.0, 1.0
    pier_len = 12.0
    pier_w = 1.6
    for s in range(6):
        seg_y = ly + 5.0 + s * 2.0
        deck_z = 0.50
        ht._make_box_local(
            f"Graustark_LighthousePier_Deck_{s}",
            (lx, seg_y, deck_z),
            (pier_w, 2.0, 0.10), COL_PLANK)
        # Pilings under each segment
        for sx_sgn in (-1, +1):
            ht._make_box_local(
                f"Graustark_LighthousePier_Pile_{s}_{sx_sgn:+d}",
                (lx + sx_sgn * (pier_w / 2 - 0.10), seg_y, -0.60),
                (0.18, 0.18, 2.2), COL_PILING)
    # End mooring posts
    for ang_i in (0, 1):
        mx = lx + (-1 if ang_i == 0 else +1) * 1.0
        my = ly + 5.0 + 12.0 - 0.5
        ht._make_box_local(
            f"Graustark_LighthousePier_Bollard_{ang_i}",
            (mx, my, 0.95),
            (0.18, 0.18, 0.9), COL_BLACK_IRON)


# ── ROAD MARKINGS  (lane stripes + crosswalks) ──────────────────
COL_LANE_YELLOW = (0.92, 0.78, 0.20, 1.0)
COL_LANE_WHITE  = (0.94, 0.94, 0.90, 1.0)


def _build_road_markings():
    """Yellow centerline on HWY 90 + SR12; white edge stripes on
    HWY 90; crosswalks at the bigger intersections."""
    print("[graustark]   road markings")
    count = 0
    # Yellow centerline on HWY 90 (dashed: ~2m stripes every 4m)
    hwy90 = next(r for r in GRAUSTARK_ROADS if r[0] == 'HWY90')
    sm = _smooth_polyline([(w[0], w[1]) for w in hwy90[1]],
                          samples_per_seg=8)
    for i in range(0, len(sm), 2):
        sx, sy = sm[i]
        gz_road = 3.5 if abs(sx) > 80 else 5.0  # bridge crown
        ht._make_box_local(
            f"Graustark_HWY90_Stripe_{i}",
            (sx, sy, gz_road + 0.02),
            (2.5, 0.15, 0.02), COL_LANE_YELLOW)
        count += 1
    # Yellow centerline on SR12 (continuous double-yellow)
    sr12 = next(r for r in GRAUSTARK_ROADS if r[0] == 'SR12')
    sm = _smooth_polyline([(w[0], w[1]) for w in sr12[1]],
                          samples_per_seg=6)
    for i in range(len(sm) - 1):
        sx0, sy0 = sm[i]; sx1, sy1 = sm[i + 1]
        mx, my = (sx0 + sx1) / 2, (sy0 + sy1) / 2
        seg_len = math.hypot(sx1 - sx0, sy1 - sy0)
        gz_road = 2.8     # average SR12 deck
        # Two parallel yellow stripes 0.4m apart
        for s_off in (-0.20, +0.20):
            ht._make_box_local(
                f"Graustark_SR12_Stripe_{i}_{int(s_off*10):+d}",
                (mx + s_off, my, gz_road + 0.02),
                (0.15, seg_len * 0.92, 0.02), COL_LANE_YELLOW)
            count += 1
    # Crosswalks at HWY90 × SR12 intersection + 2 more
    crosswalks = [
        (-180, -360),     # HWY90 × SR12
        ( -55, -200),     # River Rd S × HWY90 approach
        (-180, +200),     # SR12 × church / RF approach
    ]
    for ci, (cx, cy) in enumerate(crosswalks):
        gz_cw = graustark_elevation(cx, cy) + 0.06
        # 6 white stripes forming a crosswalk
        for s in range(6):
            t = -1 + 2 * s / 5
            ht._make_box_local(
                f"Graustark_Crosswalk_{ci}_{s}",
                (cx + t * 3.0, cy, gz_cw),
                (0.6, 4.0, 0.02), COL_LANE_WHITE)
            count += 1
    print(f"[graustark]     placed {count} road-marking pieces")


# ── STOP SIGNS  (at intersections) ──────────────────────────────
COL_SIGN_RED = (0.78, 0.18, 0.16, 1.0)
COL_SIGN_POLE = (0.42, 0.42, 0.44, 1.0)


def _emit_stop_sign(name, cx, cy, facing='-Y'):
    """Octagonal-ish red sign on a steel pole."""
    gz = graustark_elevation(cx, cy)
    POLE_H = 2.6
    ht._make_box_local(f"{name}_Pole",
                       (cx, cy, gz + POLE_H / 2),
                       (0.12, 0.12, POLE_H), COL_SIGN_POLE)
    # Sign face (a box flat against the facing direction)
    fy = -1 if facing == '-Y' else (+1 if facing == '+Y' else 0)
    fx = -1 if facing == '-X' else (+1 if facing == '+X' else 0)
    sign_offset = 0.10
    sx_ = cx + fx * sign_offset
    sy_ = cy + fy * sign_offset
    if abs(fy) > 0.5:
        sign_size = (0.55, 0.05, 0.55)
    else:
        sign_size = (0.05, 0.55, 0.55)
    ht._make_box_local(f"{name}_Face",
                       (sx_, sy_, gz + POLE_H - 0.20),
                       sign_size, COL_SIGN_RED)


def _build_stop_signs():
    """One stop sign per side road approaching the major arterials."""
    print("[graustark]   stop signs")
    spots = [
        # Side streets entering SR12 (4)
        (-178, +260, '+X'), (-178, +50,  '+X'),
        (-178, -260, '+X'), (-178, -350, '+X'),
        # River Rd N + S entering RF zone (2)
        (-58,  +198, '+Y'), (-58,  -198, '-Y'),
        # Wharf St entering SR12 (1)
        (-176, +50,  '+X'),
        # Levee crest lane entering HWY 90 (1)
        (-66,  -340, '-Y'),
        # Approaches to the truss bridge (2)
        (-25,  -360, '+X'), (+85,  -360, '-X'),
    ]
    for i, (cx, cy, facing) in enumerate(spots):
        _emit_stop_sign(f"Graustark_StopSign_{i}", cx, cy, facing)
    print(f"[graustark]     placed {len(spots)} stop signs")


# ── FIRE HYDRANTS  (period small-town detail) ───────────────────
COL_HYDRANT_RED = (0.78, 0.18, 0.16, 1.0)
COL_HYDRANT_YEL = (0.86, 0.72, 0.30, 1.0)


def _emit_hydrant(name, cx, cy):
    """Red fire hydrant: short stout post + yellow cap."""
    if _in_ruin_fill(cx, cy):
        return      # under the ruin fill (2026-10-04)
    gz = graustark_elevation(cx, cy)
    ht._make_box_local(f"{name}_Body",
                       (cx, cy, gz + 0.45),
                       (0.32, 0.32, 0.90), COL_HYDRANT_RED)
    ht._make_box_local(f"{name}_Cap",
                       (cx, cy, gz + 1.00),
                       (0.34, 0.34, 0.12), COL_HYDRANT_YEL)
    # Two horizontal valve nubs
    for s in (-1, +1):
        ht._make_box_local(
            f"{name}_Valve_{s:+d}",
            (cx + s * 0.22, cy, gz + 0.60),
            (0.10, 0.10, 0.20), COL_HYDRANT_YEL)


def _build_fire_hydrants():
    """One hydrant every ~100m along the major arterials + a few
    at downtown corners."""
    print("[graustark]   fire hydrants")
    # Along SR12 — 8 hydrants (skip middle / riverfront band)
    spots = []
    for j in range(-4, 5):
        if abs(j) < 2:
            continue
        spots.append((-188, j * 100.0))
    # Along HWY 90 (3 each end + 1 on each side of bridge)
    for i in (-5, -3, -1, 1, 3, 5):
        spots.append((i * 100.0, -354.0))
    # Downtown corners (4)
    spots += [(-300, +60), (-300, +100),
              (-185, +260), (-146, +220)]  # 4th was (-130,+220): in the rectory
    # Plus 2 near the lighthouse + Daigle's
    spots += [(+44, -370), (+250, -370)]
    for i, (cx, cy) in enumerate(spots):
        _emit_hydrant(f"Graustark_Hydrant_{i}", cx, cy)
    print(f"[graustark]     placed {len(spots)} fire hydrants")


# ── CYPRESS HUMMOCKS  (tidal flat bumps) ────────────────────────
COL_HUMMOCK_DIRT = (0.42, 0.34, 0.22, 1.0)


def _build_cypress_hummocks():
    """Small raised mounds in the bayou tidal band, each with a
    cluster of 2-4 cypress trees. The signature delta wet-zone
    look — cypress knees rising from the water."""
    print("[graustark]   cypress hummocks (bayou tidal flats)")
    # Hummock spots along the bayou: offset from centerline by
    # 15-25m alternating sides, every 60m of bayou polyline
    sm = _smooth_polyline(BAYOU_CENTERLINE, samples_per_seg=4)
    count = 0
    for i in range(0, len(sm), 4):
        sx, sy = sm[i]
        if i + 1 < len(sm):
            x1, y1 = sm[i + 1]
        else:
            x1, y1 = sm[i - 1]
        dx, dy = x1 - sx, y1 - sy
        seg = math.hypot(dx, dy) or 1
        nx, ny = -dy / seg, dx / seg
        side_sgn = +1 if (i // 4) % 2 == 0 else -1
        hx = sx + nx * 22 * side_sgn
        hy = sy + ny * 22 * side_sgn
        # Skip if inside RF zone (riverfront has its own bayou)
        if (RF_ZONE_X[0] <= hx <= RF_ZONE_X[1]
                and RF_ZONE_Y[0] <= hy <= RF_ZONE_Y[1]):
            continue
        # Skip if landed on dry ground (must be in the tidal band)
        hz = graustark_elevation(hx, hy)
        if hz > 0.0 or hz < -1.6:
            continue
        # Skip the sinkhole (build_ruin_quarter_2026_08: rings to r 34 m,
        # lip at 35.5 round (10, -300)) — 2026-09-23: a hummock and its
        # cypresses stood inside the top ring
        if math.hypot(hx - 10.0, hy + 300.0) < 38.0:
            continue
        # Mound — flat-topped low cylinder raised 0.4m above local
        ht._make_cyl_local(
            f"Graustark_Hummock_{count}_Mound",
            (hx, hy, hz + 0.20), 2.0, 0.40,
            COL_HUMMOCK_DIRT, segments=6)
        # 2-3 cypress on the hummock
        cypress_n = 2 + (count % 2)
        for c in range(cypress_n):
            ang = 2 * math.pi * c / cypress_n
            cx = hx + math.cos(ang) * 0.8
            cy = hy + math.sin(ang) * 0.8
            cz = hz + 0.40
            _emit_cypress(f"Graustark_Hummock_{count}_Cypress_{c}",
                           cx, cy, cz)
        count += 1
    print(f"[graustark]     placed {count} cypress hummocks")


# ── FISHING BOATS  (ambient bayou population) ──────────────────
COL_BOAT_HULL_WOOD = (0.40, 0.30, 0.20, 1.0)
COL_BOAT_PAINT_RED = (0.62, 0.22, 0.18, 1.0)
COL_BOAT_PAINT_WHITE = (0.92, 0.90, 0.84, 1.0)


def _emit_fishing_boat(name, cx, cy, facing, hull_color):
    """Small flat-bottom fishing skiff — hull + outboard motor."""
    if _in_ruin_fill(cx, cy):
        return      # under the ruin fill (2026-10-04)
    gz = BAYOU_WATER_Z
    fy = -1 if facing == '-Y' else (+1 if facing == '+Y' else 0)
    fx = -1 if facing == '-X' else (+1 if facing == '+X' else 0)
    if abs(fy) > 0.5:
        hull_size = (2.2, 5.0, 0.55)
    else:
        hull_size = (5.0, 2.2, 0.55)
    # Hull (sitting in the water)
    ht._make_box_local(f"{name}_Hull",
                       (cx, cy, gz + 0.30),
                       hull_size, hull_color)
    # Outboard motor at the stern (opposite facing direction)
    motor_x = cx - fx * 2.6
    motor_y = cy - fy * 2.6
    ht._make_box_local(f"{name}_Motor",
                       (motor_x, motor_y, gz + 0.85),
                       (0.4, 0.4, 0.6), COL_BLACK_IRON)
    # Bench seat
    bench_x = cx + fx * 0.3
    bench_y = cy + fy * 0.3
    if abs(fy) > 0.5:
        bench_size = (1.6, 0.30, 0.20)
    else:
        bench_size = (0.30, 1.6, 0.20)
    ht._make_box_local(f"{name}_Bench",
                       (bench_x, bench_y, gz + 0.85),
                       bench_size, COL_BOAT_HULL_WOOD)


def _build_fishing_boats():
    """Scatter 4-5 small skiffs along the bayou away from the RF
    zone (the riverfront has its own boats)."""
    print("[graustark]   fishing boats on bayou")
    sm = _smooth_polyline(BAYOU_CENTERLINE, samples_per_seg=6)
    count = 0
    target_indices = [4, 9, 16, 28, 34]
    for ti in target_indices:
        if ti >= len(sm):
            continue
        sx, sy = sm[ti]
        if (RF_ZONE_X[0] <= sx <= RF_ZONE_X[1]
                and RF_ZONE_Y[0] <= sy <= RF_ZONE_Y[1]):
            continue
        # Offset slightly from centerline so it's in the water
        # but not centered on the navigable channel
        if ti + 1 < len(sm):
            x1, y1 = sm[ti + 1]
        else:
            x1, y1 = sm[ti - 1]
        dx, dy = x1 - sx, y1 - sy
        seg = math.hypot(dx, dy) or 1
        nx, ny = -dy / seg, dx / seg
        side_sgn = +1 if count % 2 == 0 else -1
        bx = sx + nx * 8 * side_sgn
        by = sy + ny * 8 * side_sgn
        # Pick palette + facing
        color = [COL_BOAT_HULL_WOOD, COL_BOAT_PAINT_RED,
                 COL_BOAT_PAINT_WHITE][count % 3]
        facing = '+Y' if dy >= 0 else '-Y'
        _emit_fishing_boat(f"Graustark_FishingBoat_{count}",
                            bx, by, facing, color)
        count += 1
    print(f"[graustark]     placed {count} fishing boats")


# ── SUBURBAN FRONT-YARD PICKET FENCES ───────────────────────────
COL_PICKET = (0.92, 0.90, 0.84, 1.0)


def _build_suburban_picket_fences():
    """Short white picket fence along the street edge of each
    western residential lot — the classic suburban marker."""
    print("[graustark]   suburban picket fences")
    LOT_GRID_X = [-540, -480, -420, -360, -300]
    LOT_GRID_Y = [+360, +290, +220, +150, +80, +10]
    count = 0
    for ri, gy in enumerate(LOT_GRID_Y):
        for ci, gx in enumerate(LOT_GRID_X):
            if (ri == 2 and ci == 2) or (ri == 4 and ci == 4):
                continue
            # Fence along the +Y edge (street side) of the lot,
            # ~16m wide, leaving a 4m gap for the driveway
            fence_y = gy + 22.0
            gz = graustark_elevation(gx, fence_y)
            # Two segments left + right of a centered driveway gap
            for s, side in [(-1, 'L'), (+1, 'R')]:
                fence_cx = gx + s * 6.0
                ht._make_box_local(
                    f"Graustark_Picket_R{ri}C{ci}_{side}",
                    (fence_cx, fence_y, gz + 0.55),
                    (8.0, 0.08, 1.10), COL_PICKET)
                # Picket tooth-line on top (suggests individual
                # stakes via a darker stripe just below the cap)
                ht._make_box_local(
                    f"Graustark_Picket_Cap_R{ri}C{ci}_{side}",
                    (fence_cx, fence_y, gz + 1.16),
                    (8.0, 0.10, 0.06), COL_PICKET)
                count += 1
    print(f"[graustark]     placed {count} picket fence segments")


# ── PARKED CARS  (lot fillers) ──────────────────────────────────
_CAR_PALETTES = [
    (0.46, 0.46, 0.50, 1.0),   # silver-grey
    (0.32, 0.32, 0.36, 1.0),   # dark grey
    (0.18, 0.18, 0.20, 1.0),   # black
    (0.74, 0.20, 0.22, 1.0),   # red
    (0.36, 0.42, 0.56, 1.0),   # navy
    (0.92, 0.88, 0.78, 1.0),   # cream
    (0.34, 0.52, 0.42, 1.0),   # forest green
]


def _emit_parked_car(name, cx, cy, facing, color):
    """A simple parked sedan — body + cab + 4 wheel boxes."""
    gz = graustark_elevation(cx, cy)
    fy = -1 if facing == '-Y' else (+1 if facing == '+Y' else 0)
    fx = -1 if facing == '-X' else (+1 if facing == '+X' else 0)
    # Orient body to facing direction
    if abs(fy) > 0.5:
        body_size = (1.8, 4.6, 1.2)
        cab_size = (1.7, 2.4, 0.7)
    else:
        body_size = (4.6, 1.8, 1.2)
        cab_size = (2.4, 1.7, 0.7)
    ht._make_box_local(f"{name}_Body",
                       (cx, cy, gz + 0.85),
                       body_size, color)
    ht._make_box_local(f"{name}_Cab",
                       (cx, cy + (-fy * 0.30 if abs(fy) > 0.5 else 0),
                        gz + 1.85),
                       cab_size,
                       (color[0] * 0.85, color[1] * 0.85,
                        color[2] * 0.85, 1.0))
    # 4 wheel boxes
    if abs(fy) > 0.5:
        wheel_positions = [
            (-0.9, -1.6), (+0.9, -1.6),
            (-0.9, +1.6), (+0.9, +1.6)]
    else:
        wheel_positions = [
            (-1.6, -0.9), (-1.6, +0.9),
            (+1.6, -0.9), (+1.6, +0.9)]
    for i, (ox, oy) in enumerate(wheel_positions):
        ht._make_box_local(
            f"{name}_Wheel_{i}",
            (cx + ox, cy + oy, gz + 0.34),
            (0.34, 0.68, 0.68) if abs(fy) > 0.5
            else (0.68, 0.34, 0.68),
            COL_BLACK_IRON)


def _build_parked_cars():
    """Scatter parked cars at the high-traffic commercial /
    cemetery / hospital / cathedral parking spots."""
    print("[graustark]   parked cars")
    # (cx, cy, facing) per car
    spots = [
        # Courthouse town square (4)
        (-148, +266, '-Y'), (-142, +266, '-Y'),
        (-118, +266, '-Y'), (-112, +266, '-Y'),
        # Casino front lot (3)
        (-208, +286, '+Y'), (-198, +286, '+Y'), (-188, +286, '+Y'),
        # Hospital lot (4)
        (-484, -328, '-X'), (-484, -334, '-X'),
        (-484, -340, '-X'), (-484, -346, '-X'),
        # Cemetery gate (2)
        (-396, -180, '+Y'), (-390, -180, '+Y'),
        # Cathedral approach (2)
        (+272, +362, '-Y'), (+278, +362, '-Y'),
        # Ice Co dock side (1)
        (+204, -296, '+X'),
        # Drive-in lot (3 already-parked patron cars in the rows)
        (-510, +192, '+Y'), (-496, +192, '+Y'), (-484, +192, '+Y'),
        # Lacombe garage repair bay (1 customer car)
        (-170, -150, '-Y'),
        # Frog shop lot (1)
        (+142, +296, '+Y'),
    ]
    count = 0
    for i, (cx, cy, facing) in enumerate(spots):
        seed = (abs(int(cx * 7) + int(cy * 11))) % len(_CAR_PALETTES)
        _emit_parked_car(f"Graustark_Car_{i}", cx, cy, facing,
                          _CAR_PALETTES[seed])
        count += 1
    print(f"[graustark]     placed {count} parked cars")


# ── POWER POLES + LINES  (period small-town detail) ─────────────
COL_POWER_POLE = (0.38, 0.30, 0.22, 1.0)
COL_POWER_LINE = (0.16, 0.14, 0.12, 1.0)


def _emit_power_pole(name, cx, cy):
    """Wooden power pole + crossbar."""
    gz = graustark_elevation(cx, cy)
    POLE_H = 9.0
    ht._make_box_local(f"{name}_Pole",
                       (cx, cy, gz + POLE_H / 2),
                       (0.30, 0.30, POLE_H), COL_POWER_POLE)
    # Crossbar at the top
    ht._make_box_local(f"{name}_Crossbar",
                       (cx, cy, gz + POLE_H - 0.40),
                       (2.4, 0.20, 0.20), COL_POWER_POLE)
    # 3 insulator caps (tiny dark blocks on the crossbar)
    for t in (-0.9, 0.0, +0.9):
        ht._make_box_local(
            f"{name}_Insulator_{int(t*10):+d}",
            (cx + t, cy, gz + POLE_H - 0.10),
            (0.18, 0.18, 0.30), COL_GLASS_DARK)


def _build_power_poles():
    """Power poles spaced ~40 m along the major arterials."""
    print("[graustark]   power poles")
    count = 0
    # Along HWY 90 (south end), spaced 40 m
    for i in range(-7, 8):
        px = i * 40.0
        py = -362.0          # 2m south of the road centerline
        _emit_power_pole(f"Graustark_PowerPole_HWY90_{i}", px, py)
        count += 1
    # Along SR12 (north-south spine)
    for j in range(-9, 10):
        if abs(j) < 3:
            continue   # skip the middle (riverfront zone)
        if j == -4:
            continue   # the Lacombe garage parcel (-180, -160) —
                       # the pole stood inside the service bay
        px = -178.0          # 2m east of the road centerline
        py = j * 40.0
        _emit_power_pole(f"Graustark_PowerPole_SR12_{j}", px, py)
        count += 1
    # Along the levee crest lane (just a few)
    for j in (-360, -260, +260, +360):
        _emit_power_pole(f"Graustark_PowerPole_Levee_{j}", -78, j)
        count += 1
    print(f"[graustark]     placed {count} power poles")


# ── DRAINAGE CANALS  (delta authenticity) ──────────────────────
COL_DRAINAGE_WATER = (0.16, 0.20, 0.22, 1.0)


def _build_drainage_canals():
    """Two man-made drainage canals branching off the bayou at
    45° angles, terminating before they hit any building zone."""
    print("[graustark]   drainage canals")
    # Each canal: start point on bayou bank, end point inland,
    # canal width 4 m, surface Z = bayou level + 0.2
    canals = [
        # North canal: from bayou near (+25, +200) heading NW
        ((+25, +200), (-100, +320)),
        # South canal: from bayou near (+60, -200) heading SW
        ((+60, -200), (-100, -300)),
    ]
    for ci, ((x0, y0), (x1, y1)) in enumerate(canals):
        dx, dy = x1 - x0, y1 - y0
        seg = math.hypot(dx, dy) or 1
        nx, ny = -dy / seg, dx / seg
        canal_w = 4.0
        # Single quad strip from start to end
        verts = [
            (x0 + nx * canal_w, y0 + ny * canal_w, BAYOU_WATER_Z + 0.2),
            (x0 - nx * canal_w, y0 - ny * canal_w, BAYOU_WATER_Z + 0.2),
            (x1 - nx * canal_w, y1 - ny * canal_w, BAYOU_WATER_Z + 0.2),
            (x1 + nx * canal_w, y1 + ny * canal_w, BAYOU_WATER_Z + 0.2),
        ]
        faces = [[0, 1, 2], [0, 2, 3]]
        mesh = bpy.data.meshes.new(
            f"Graustark_DrainageCanal_{ci}_mesh")
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        if not mesh.vertex_colors:
            mesh.vertex_colors.new(name="Col")
        layer = mesh.vertex_colors["Col"]
        for poly in mesh.polygons:
            for li in poly.loop_indices:
                layer.data[li].color = COL_DRAINAGE_WATER
        obj = bpy.data.objects.new(
            f"Graustark_DrainageCanal_{ci}", mesh)
        bpy.context.collection.objects.link(obj)
    print(f"[graustark]     placed {len(canals)} drainage canals")


# ── CANE FIELDS  (Lafayette horizon feel) ───────────────────────
# Sugarcane plots at the W + E edges of the district. Each plot
# is a low rectangular ground patch with a vegetation block on
# top (tall green-yellow rows reading as cane). Visible from
# anywhere in town as a horizon-line texture.

COL_CANE_FIELD_GROUND = (0.44, 0.36, 0.22, 1.0)   # exposed soil
COL_CANE_GREEN        = (0.46, 0.56, 0.28, 1.0)   # cane stalks
COL_CANE_YELLOW       = (0.66, 0.62, 0.32, 1.0)   # ripening edge
COL_CANE_CANAL        = (0.20, 0.24, 0.20, 1.0)   # drainage ditch


def _build_cane_field(name, cx, cy, plot_w, plot_d):
    """One cane-field plot + drainage perimeter."""
    gz = graustark_elevation(cx, cy)
    # Soil base (slightly recessed for the dug-out look)
    ht._make_box_local(f"{name}_Soil",
                       (cx, cy, gz + 0.02),
                       (plot_w, plot_d, 0.04),
                       COL_CANE_FIELD_GROUND)
    # Cane vegetation — a single tall block per plot reads from
    # distance. Mix green main + yellow ripe edge stripe for
    # variation.
    ht._make_box_local(f"{name}_Cane",
                       (cx, cy, gz + 1.8 / 2 + 0.05),
                       (plot_w * 0.92, plot_d * 0.92, 1.8),
                       COL_CANE_GREEN)
    ht._make_box_local(f"{name}_Cane_Ripe",
                       (cx, cy + plot_d * 0.42, gz + 1.8 / 2 + 0.05),
                       (plot_w * 0.85, plot_d * 0.10, 1.7),
                       COL_CANE_YELLOW)
    # Drainage ditches on the 4 sides
    for side, ox, oy, sw, sd in [
            ('N',   0,  plot_d / 2 + 0.6, plot_w + 1.2, 0.6),
            ('S',   0, -plot_d / 2 - 0.6, plot_w + 1.2, 0.6),
            ('E',  plot_w / 2 + 0.6, 0, 0.6, plot_d + 1.2),
            ('W', -plot_w / 2 - 0.6, 0, 0.6, plot_d + 1.2),
    ]:
        ht._make_box_local(f"{name}_Ditch_{side}",
                           (cx + ox, cy + oy, gz - 0.10),
                           (sw, sd, 0.30), COL_CANE_CANAL)


def _build_cane_fields():
    """Place a few plot squares at the district edges."""
    print("[graustark]   cane fields (W + E edges)")
    PLOT_W, PLOT_D = 50.0, 80.0
    # West side (X ≈ -570)
    west = [(-570, +280), (-570, +120), (-570, -20), (-570, -260)]  # 3rd was (-570,-100): the 50x80 plot swallowed the Lovers chapel
    # East side (across HWY 90)
    east = [(+575, +280), (+575, +120), (+575, -120), (+575, -260)]
    count = 0
    for i, (cx, cy) in enumerate(west + east):
        _build_cane_field(f"Graustark_CaneField_{i}", cx, cy,
                           PLOT_W, PLOT_D)
        count += 1
    print(f"[graustark]     placed {count} cane plots")


# ── TRUSS BRIDGE  (HWY 90 over the bayou) ───────────────────────
# Where HWY 90 crosses the bayou at Y=-360, build a steel truss
# structure flanking + spanning the road. The truss is the
# canonical horizon-anchor in the riverfront's "look downriver"
# axis (see build_riverfront BRIDGE_Y constant).

COL_TRUSS_STEEL = (0.42, 0.42, 0.46, 1.0)
COL_BRIDGE_DECK = (0.20, 0.18, 0.18, 1.0)


def _build_truss_bridge():
    """The HWY 90 truss-bridge crown spanning the bayou."""
    print("[graustark]   truss bridge (HWY 90 over bayou)")
    bridge_cy = -360.0
    bridge_cx = +30.0       # bayou centerline at this Y
    span = 80.0             # E-W span
    deck_z = +5.0           # matches HWY 90 declared Z at bridge crown
    # Deck box (the road plate)
    ht._make_box_local("Graustark_TrussBridge_Deck",
                       (bridge_cx, bridge_cy, deck_z),
                       (span, 18.0, 0.40), COL_BRIDGE_DECK)
    # Side rails (low concrete kerbs)
    for side_sgn in (-1, +1):
        ht._make_box_local(
            f"Graustark_TrussBridge_Kerb_{side_sgn:+d}",
            (bridge_cx, bridge_cy + side_sgn * 8.5, deck_z + 0.40),
            (span, 0.40, 0.80), COL_CONCRETE)
    # Two truss frames — one each side of the deck
    TRUSS_H = 6.0
    for side_sgn in (-1, +1):
        truss_y = bridge_cy + side_sgn * 9.0
        # Top chord
        ht._make_box_local(
            f"Graustark_TrussBridge_TopChord_{side_sgn:+d}",
            (bridge_cx, truss_y, deck_z + TRUSS_H),
            (span, 0.40, 0.40), COL_TRUSS_STEEL)
        # Bottom chord
        ht._make_box_local(
            f"Graustark_TrussBridge_BotChord_{side_sgn:+d}",
            (bridge_cx, truss_y, deck_z + 0.20),
            (span, 0.40, 0.40), COL_TRUSS_STEEL)
        # Vertical members — 9 along the span
        for v in range(9):
            t = -1 + 2 * v / 8
            vx = bridge_cx + t * (span / 2 - 0.5)
            ht._make_box_local(
                f"Graustark_TrussBridge_Vert_{side_sgn:+d}_{v}",
                (vx, truss_y, deck_z + TRUSS_H / 2),
                (0.30, 0.30, TRUSS_H), COL_TRUSS_STEEL)
    # 2026-10-04: the diagonals were HORIZONTAL bars at mid-height (an
    # axis box can't lean), so the truss read as a ladder fence across
    # every ruin-quarter frame. Real Warren diagonals now, chord to
    # chord, alternating; and the deck stands on three concrete bents
    # over the ruin fill (it spanned 80 m on its two end pylons alone).
    from _props.geometry import make_rot_box as _mrb
    panel = span / 8.0
    lean = math.atan2(TRUSS_H - 0.2, panel)        # chord centre to chord centre
    diag_len = math.hypot(TRUSS_H - 0.2, panel)
    for side_sgn in (-1, +1):
        truss_y = bridge_cy + side_sgn * 9.0
        for v in range(8):
            vx = bridge_cx - span / 2.0 + (v + 0.5) * panel
            _mrb(f"Graustark_TrussBridge_Web_{side_sgn:+d}_{v}",
                 (vx, truss_y, deck_z + 0.2 + (TRUSS_H - 0.2) / 2.0),
                 (diag_len, 0.22, 0.26), COL_TRUSS_STEEL,
                 pitch=lean if v % 2 == 0 else -lean)
    for bi, bx in enumerate((14.0, 32.0, 50.0)):
        for col_y in (bridge_cy - 6.0, bridge_cy + 6.0):
            ht._make_box_local(
                f"Graustark_TrussBridge_Bent_{bi}_Col_{col_y:.0f}",
                (bx, col_y, (deck_z - 0.2 - 0.6) / 2.0),
                (1.0, 1.0, deck_z - 0.2 - 0.6), COL_CONCRETE)
        ht._make_box_local(f"Graustark_TrussBridge_Bent_{bi}_Cap",
                           (bx, bridge_cy, deck_z - 0.2 - 0.3),
                           (1.4, 15.0, 0.6), COL_CONCRETE)
    # Bridge pylons — concrete supports at each end where the
    # road comes off the berm down to the bayou
    for end_sgn in (-1, +1):
        ht._make_box_local(
            f"Graustark_TrussBridge_Pylon_{end_sgn:+d}",
            (bridge_cx + end_sgn * (span / 2 + 1.0),
             bridge_cy, deck_z / 2),
            (2.0, 18.0, deck_z), COL_CONCRETE)


# ── STREET TREES  (oaks in suburbs, palms downtown) ─────────────
COL_OAK_TRUNK   = (0.42, 0.32, 0.22, 1.0)
COL_OAK_CANOPY  = (0.36, 0.46, 0.26, 1.0)
COL_PALM_TRUNK  = (0.62, 0.52, 0.38, 1.0)
COL_PALM_FROND  = (0.42, 0.56, 0.28, 1.0)


def _emit_oak(name, cx, cy, cz):
    """Suburban oak — chunky trunk + wide rounded canopy."""
    trunk_h = 4.5
    ht._make_cyl_local(f"{name}_Trunk",
                       (cx, cy, cz + trunk_h / 2),
                       0.30, trunk_h, COL_OAK_TRUNK, segments=6)
    ht._make_sphere_low_local(
        f"{name}_Canopy",
        (cx, cy, cz + trunk_h + 1.6),
        2.6, COL_OAK_CANOPY, rings=3, segments=8)


def _emit_palm(name, cx, cy, cz):
    """Downtown palm — tall slim trunk + a few wide flat fronds."""
    trunk_h = 6.0
    ht._make_cyl_local(f"{name}_Trunk",
                       (cx, cy, cz + trunk_h / 2),
                       0.18, trunk_h, COL_PALM_TRUNK, segments=6)
    # 4 frond slabs angled out from the crown
    crown_z = cz + trunk_h + 0.20
    for i in range(4):
        ang = i * math.pi / 2 + math.pi / 4
        fx = math.cos(ang) * 0.6
        fy = math.sin(ang) * 0.6
        ht._make_box_local(
            f"{name}_Frond_{i}",
            (cx + fx, cy + fy, crown_z),
            (2.4 if i % 2 == 0 else 0.30,
             0.30 if i % 2 == 0 else 2.4,
             0.10), COL_PALM_FROND)


def _build_street_trees():
    """Trees along the residential + downtown corridors."""
    print("[graustark]   street trees")
    count = 0
    # Suburban oaks — between each lot and the street (one per lot)
    LOT_GRID_X = [-540, -480, -420, -360, -300]
    LOT_GRID_Y = [+360, +290, +220, +150, +80, +10]
    for ri, gy in enumerate(LOT_GRID_Y):
        for ci, gx in enumerate(LOT_GRID_X):
            if (ri == 2 and ci == 2) or (ri == 4 and ci == 4):
                continue
            # Tree at +Y edge of lot (street side)
            tx = gx + 8.0       # offset east
            ty = gy + 28.0      # at the street curb
            tz = graustark_elevation(tx, ty)
            _emit_oak(f"Graustark_OakSuburb_R{ri}C{ci}",
                      tx, ty, tz)
            count += 1
    # Downtown palms along the FQ + Wharf street
    palm_positions = [
        (-330, +60), (-330, +84), (-330, +108), (-330, +132),
        (-180, +20), (-180, +80), (-180, +140),
        (-130, +210), (-158, +240),   # was (-130,+240): inside the courthouse
    ]
    for i, (px, py) in enumerate(palm_positions):
        pz = graustark_elevation(px, py)
        _emit_palm(f"Graustark_PalmDowntown_{i}", px, py, pz)
        count += 1
    # Oaks ringing the town square (around the courthouse)
    cs_cx, cs_cy = ARCANA_LOCALES['Justice_Courthouse'][0]
    for i in range(8):
        ang = 2 * math.pi * i / 8 + math.pi / 16
        ox = cs_cx + math.cos(ang) * 28
        oy = cs_cy + math.sin(ang) * 28
        oz = graustark_elevation(ox, oy)
        _emit_oak(f"Graustark_OakSquare_{i}", ox, oy, oz)
        count += 1
    print(f"[graustark]     placed {count} street trees")


def build_district_buildings():
    """PHASE 4 — buildings outside the riverfront's SE quadrant."""
    _hook_hce_mesh_z()
    _build_western_residential()
    _build_bayou_cypress_groves()
    _build_levee_cottages()
    _build_french_quarter_block()
    _build_montreal_block()
    _build_magician_cathedral()
    _build_hierophant_church()
    _build_hierophant_bandstand()
    _build_hierophant_armory()
    _build_devil_roadhouse()
    _build_justice_courthouse()
    _build_death_hospital()
    _build_judgement_cemetery()
    _build_tower_broadcast()
    _build_moon_drivein()
    _build_star_iceco()
    _build_lovers_chapel()
    _build_hermit_lighthouse()
    _build_strength_carnival()
    _build_chariot_garage()
    _build_wheel_casino()
    _build_temperance_lounge()
    _build_sun_garden()
    _build_world_frogshop()
    _build_cane_fields()
    _build_truss_bridge()
    _build_street_trees()
    _build_parked_cars()
    _build_power_poles()
    _build_drainage_canals()
    _build_cypress_hummocks()
    _build_fishing_boats()
    _build_suburban_picket_fences()
    _build_road_markings()
    _build_stop_signs()
    _build_fire_hydrants()
    _build_boardwalks()
    _build_fq_awnings()
    _build_cottage_mailboxes()
    _build_lighthouse_dock()
    _build_sr12_strip_mall()
    _build_sidewalks()
    _build_bus_stop()
    _build_train_tracks()
    _build_cemetery_paths()
    _build_town_square_statue()
    _build_suburban_hedges()
    _build_telephone_booth()
    _build_crab_trap_piles()
    _build_ambulance()
    _build_cemetery_flowers()
    _build_streetcar_rail()
    _build_mardi_gras_beads()


# ── PHASE 5  CHARACTERS  ────────────────────────────────────────
# Use HCE's parametric human_figure (in human_sculpt.py) for the
# Graustark population pass. The planar-base GLBs are the canonical
# baseline for FUTURE sculpt variants; for in-town population we
# need fast deterministic placement at scale, which is what
# human_figure already does. Each spawn entry below pins:
#   (label, x, y, facing, body_type, palette_idx)
# Palette index drives the costume colours so we don't have to
# author every NPC's outfit individually.

# Clothing palettes — 8 variants. Index modulo 8 per spawn.
_NPC_PALETTES = [
    {'jacket': (0.40, 0.32, 0.28, 1.0), 'pants': (0.20, 0.20, 0.22, 1.0),
     'hair':   (0.32, 0.22, 0.16, 1.0), 'skin': (0.92, 0.78, 0.62, 1.0)},
    {'jacket': (0.66, 0.30, 0.26, 1.0), 'pants': (0.30, 0.28, 0.26, 1.0),
     'hair':   (0.18, 0.12, 0.08, 1.0), 'skin': (0.84, 0.66, 0.50, 1.0)},
    {'jacket': (0.20, 0.36, 0.50, 1.0), 'pants': (0.16, 0.18, 0.22, 1.0),
     'hair':   (0.42, 0.30, 0.20, 1.0), 'skin': (0.94, 0.80, 0.66, 1.0)},
    {'jacket': (0.96, 0.92, 0.86, 1.0), 'pants': (0.42, 0.32, 0.22, 1.0),
     'hair':   (0.86, 0.78, 0.62, 1.0), 'skin': (0.96, 0.84, 0.70, 1.0)},
    {'jacket': (0.42, 0.46, 0.32, 1.0), 'pants': (0.32, 0.30, 0.26, 1.0),
     'hair':   (0.22, 0.16, 0.12, 1.0), 'skin': (0.72, 0.54, 0.40, 1.0)},
    {'jacket': (0.78, 0.42, 0.22, 1.0), 'pants': (0.36, 0.36, 0.40, 1.0),
     'hair':   (0.52, 0.36, 0.24, 1.0), 'skin': (0.90, 0.74, 0.58, 1.0)},
    {'jacket': (0.28, 0.40, 0.30, 1.0), 'pants': (0.42, 0.30, 0.20, 1.0),
     'hair':   (0.16, 0.12, 0.10, 1.0), 'skin': (0.82, 0.62, 0.48, 1.0)},
    {'jacket': (0.62, 0.52, 0.32, 1.0), 'pants': (0.30, 0.30, 0.30, 1.0),
     'hair':   (0.94, 0.92, 0.86, 1.0), 'skin': (0.96, 0.88, 0.76, 1.0)},
]


# Tier-1 NPCs use the planar base mesh (dacancino's reference,
# ~3,600 tris/figure). Tier-2 NPCs use HCE's primitive human_figure
# (~200 tris/figure). The split limits the planar cost to ~43k tris
# for the 12 narrative-anchored characters while keeping the
# 35 background extras cheap.
# Spawns the planar reference must not stand in for (they are in a vol 5
# frame): they fall through to a dressed primitive figure.
PRIMITIVE_ONLY = {'Church_priest', 'Church_attendee', 'Cath_apprentice'}

TIER_1_LABELS = {
    'Diner_John',             # Fool — John Frank at D'Ambrosio's
    'FQ_Elicia',              # Priestess — Elicia at her curio shop
    'RF_Nicola',              # Empress — Nicola at the boat
    'RF_Dante',               # Emperor — Dante at the boat helm approach
    'Garage_Antonio',         # Chariot — Antonio at Lacombe garage
    'Cemetery_Alberto',       # mourner — Alberto, Dante's elder son
    'Cath_Frasier',           # Magician — Frasier Temple
    'Cath_apprentice',        # Maya (Frasier's apprentice)
    'Church_priest',          # Hierophant — Father Amato
    'Hermit_keeper',          # Hermit
    'Cemetery_mourner1',      # Judgement — ensemble anchor
    'Cemetery_mourner2',
    'FQ_restaurant_door',     # Bourbon Quarter restaurant
    'Casino_doorman',         # Wheel — Le Roulant
    'Frog_owner',             # World — Frog Knows Best
    'Sun_Garden_old',         # Sun — Frank Tuesday observation
    'Cane_field_1',           # Strength — cane-field labour
    'Carnival_caretaker',     # Strength — abandoned carnival
}


# Spawn list — every entry is (label, x, y, facing, body_type).
# Palette is picked from position seed so the layout is
# deterministic. Total ~28 humans distributed across town zones.
# (pass 376) THE GATES COULD NOT SEE THESE PEOPLE. human_sculpt builds a
# figure straight on bpy, past the audits' recorders: with them recorded
# the overlap gate found eight standing inside a building's box or to the
# knees in a deck. A label here stands ON something: (x, y) of the thing's
# own ground reference, and its height above that ground.
NPC_STAND_ON = {
    "RF_lot_2": (-42.0, 14.0, 0.025),   # on River Road's lot apron (pass 422: it runs over the walk now)
    "Band_horn": (-150.0, 120.0, 0.50),         # the bandstand's deck (they stood through it)
    "Band_bass": (-150.0, 120.0, 0.50),
    "Band_drums": (-150.0, 120.0, 0.50),
    "Star_IceCo_worker": (180.0, -300.0, 1.20),  # the ice plant's truck dock
}

NPC_SPAWNS = [
    # ── Town square (courthouse + bandstand + sun garden) ──
    ("TS_visitor_1",     -130.0, +230.0, '-Y', 'male_avg'),
    ("TS_visitor_2",     -136.0, +233.0, '-Y', 'female_avg'),
    ("TS_visitor_3",     -120.0, +240.0, '+X', 'male_tall'),
    ("Bandstand_listener", -150.0, +127.0, '+Y', 'female_avg'),
    ("Bandstand_kid",    -145.0, +124.0, '+Y', 'child'),
    ("Sun_Garden_old",   -118.0, +120.0, '-Y', 'elderly'),
    # ── Bourbon Quarter row ──
    ("FQ_cafe_1",        -311.0, +84.0,  '-X', 'female_slim'),
    ("FQ_cafe_2",        -312.0, +86.0,  '-X', 'male_avg'),
    ("FQ_passerby",      -310.0, +98.0,  '+Y', 'teen'),
    ("FQ_restaurant_door", -312.0, +90.0, '-X', 'male_heavy'),
    # ── D'Ambrosio's parking lot (RF zone — visitors) ──
    ("RF_lot_1",         -38.0,  +18.0,  '+X', 'male_avg'),
    ("RF_lot_2",         -42.0,  +14.0,  '+X', 'female_avg'),
    ("RF_lot_3",         -40.0,  +30.0,  '-Y', 'elderly'),
    # ── John at the diner gangway (FOOL anchor) ──
    ("Diner_John",       -10.0,  -5.0,   '+X', 'male_avg'),
    # ── Nicola at the boat dining-room entrance (EMPRESS) ──
    ("RF_Nicola",        -3.0,   -8.0,   '+X', 'female_avg'),
    # ── Dante at the boat upper-deck/helm approach (EMPEROR) ──
    ("RF_Dante",         +6.0,   +5.0,   '-Y', 'male_tall'),
    # ── Elicia at her curio shop entrance (PRIESTESS) ──
    ("FQ_Elicia",        -311.0, +66.0,  '-X', 'female_avg'),
    # ── Antonio at Lacombe Service Garage (CHARIOT) ──
    ("Garage_Antonio",   -178.0, -156.0, '-Y', 'male_avg'),
    # ── Alberto at the cemetery, mourning Dante (Dante's elder son) ──
    ("Cemetery_Alberto", -362.0, -182.0, '-Y', 'male_tall'),
    # ── Levee cottage porches ──
    ("Levee_porch_N",    -38.0,  +418.0, '+X', 'male_heavy'),
    ("Levee_porch_S",    -86.0,  -424.0, '+X', 'female_avg'),
    # ── Cemetery mourners ──
    ("Cemetery_mourner1", -360.0, -184.0, '-Y', 'elderly'),
    ("Cemetery_mourner2", -358.0, -187.0, '-Y', 'female_avg'),
    # ── Lighthouse keeper ──
    # 2026-10-04: was (+52, -378) — inside Joanna's shotgun house now.
    # The light is dead; the old keeper walks the fill west of the
    # quarter, out of Joanna's frames (she lives alone with the animals).
    ("Hermit_keeper",    +24.0, -388.0,  '+X', 'elderly'),
    # ── Daigle's roadhouse patrons (outside) ──
    # (pass 376) outside, either side of the door: at y -384.0 they stood half a metre INSIDE
    # the bar's wall, behind its windows' pictures, and were never seen
    ("Daigle_patron1",   +258.3, -385.5, '+X', 'male_heavy'),
    ("Daigle_patron2",   +261.6, -385.7, '-X', 'male_tall'),
    # ── Drive-in lot ──
    ("DriveIn_couple_1", -500.0, +192.0, '+Y', 'male_avg'),
    ("DriveIn_couple_2", -498.0, +192.0, '+Y', 'female_avg'),
    # ── Carnival caretaker ──
    ("Carnival_caretaker", -472.2, +400.0, '+X', 'elderly'),     # (pass 376) beside the booth: he stood inside its solid box
    # ── Magician cathedral approach ──
    ("Cath_visitor",      +318.5, +372.0, '-X', 'male_avg'),
    # ── Church entrance ──
    # (2026-10-05) were (-200, 185) / (-196, 183): inside the old solid
    # steeple base. With the entry opened the priest stood in the doorway
    # as the planar REFERENCE mannequin (no hero file on disk) — a pale
    # nude dummy at St. Jude's door. Beside the front walk now, and
    # dressed (PRIMITIVE_ONLY below).
    ("Church_priest",    -202.0, +178.1, '-Y', 'elderly'),
    ("Church_attendee",  -197.6, +178.1, '-X', 'female_avg'),
    # ── Frog shop owner ──
    ("Frog_owner",       +151.3, +294.5, '-Y', 'male_heavy'),    # (pass 376) outside by his door (he stood in the shop's wall)
    # ── Gas station attendant + customer ──
    ("Garage_attendant", -180.0, -158.0, '+Y', 'male_avg'),
    ("Garage_customer",  -178.0, -166.0, '-Y', 'female_slim'),
    # ── More bandstand musicians (3-piece in front of the bandstand) ──
    ("Band_horn",        -148.0, +118.0, '-Y', 'male_avg'),
    ("Band_bass",        -150.0, +116.0, '-Y', 'male_heavy'),
    ("Band_drums",       -152.0, +118.0, '-Y', 'male_avg'),
    # ── Casino patrons + doorman ──
    ("Casino_doorman",   -200.0, +290.0, '-Y', 'male_heavy'),
    ("Casino_gambler1",  -204.0, +287.0, '-Y', 'male_tall'),
    ("Casino_gambler2",  -196.0, +287.0, '-Y', 'female_avg'),
    # ── Cathedral approach (Frasier territory) ──
    ("Cath_Frasier",     +318.5, +376.0, '-X', 'male_tall'),
    ("Cath_apprentice",  +318.5, +379.0, '-X', 'teen'),
    # ── Suburban kids playing on the SW residential road ──
    # (pass 394) in the front yard, beside the walk: at y 220 they stood
    # INSIDE West House R2 C1 (its slab runs y 216.3 - 223.7; the front
    # door is at 216.5), feet 10 cm in its floor
    ("Suburb_kid_1",     -478.6, +212.6, '+X', 'child'),
    ("Suburb_kid_2",     -476.6, +212.6, '-X', 'child'),
    ("Suburb_parent",    -474.0, +218.0, '+Y', 'female_avg'),
    # ── Cane field worker ──
    ("Cane_field_1",     -580.0, -160.0, '-Y', 'male_heavy'),
    # ── Montreal block residents ──
    ("Montreal_walker1", +480.0, +320.0, '-Y', 'female_slim'),
    ("Montreal_walker2", +486.0, +318.0, '-Y', 'elderly'),
    # ── Ice plant worker on the dock ──
    ("Star_IceCo_worker", +186.0, -308.0, '-Y', 'male_avg'),     # (pass 376) on the truck dock (NPC_STAND_ON); he stood 2 m inside the plant's wall
    # ── Old Armory steps ──
    ("Armory_visitor",   +200.0, -322.0, '+Y', 'male_avg'),
    # ── Boat dock / RF parking lot (extras for atmosphere) ──
    ("RF_couple_1",      -36.0,  +60.0,  '+X', 'female_slim'),
    ("RF_couple_2",      -34.0,  +58.0,  '+X', 'male_avg'),
]


def _build_street_furniture():
    """Town-square and Bourbon Quarter props: park benches, iron
    lampposts, mailboxes, a Mardi Gras banner across the FQ
    street, oyster-shell piles by the dock — the small reads that
    suggest a town being lived in."""
    print("[graustark]   street furniture")

    # Town-square park benches around the bandstand
    bs_cx, bs_cy = ARCANA_LOCALES['Hierophant_Bandstand'][0]
    for i, ang_deg in enumerate([0, 90, 180, 270]):
        ang = math.radians(ang_deg)
        bx = bs_cx + math.cos(ang) * 9.0
        by = bs_cy + math.sin(ang) * 9.0
        bz = graustark_elevation(bx, by)
        # Bench seat
        if ang_deg in (0, 180):
            size = (3.0, 0.5, 0.10)
        else:
            size = (0.5, 3.0, 0.10)
        ht._make_box_local(f"Bandstand_Bench_{i}_Seat",
                           (bx, by, bz + 0.45), size,
                           (0.40, 0.30, 0.22, 1.0))
        # Bench back
        if ang_deg in (0, 180):
            back_size = (3.0, 0.10, 0.6)
            back_y_offset = -math.copysign(0.20, math.sin(ang) or 0.5)
            ht._make_box_local(f"Bandstand_Bench_{i}_Back",
                               (bx, by + (0.20 if ang_deg == 0 else -0.20),
                                bz + 0.75), back_size,
                               (0.40, 0.30, 0.22, 1.0))
        else:
            ht._make_box_local(f"Bandstand_Bench_{i}_Back",
                               (bx + (0.20 if ang_deg == 90 else -0.20),
                                by, bz + 0.75), (0.10, 3.0, 0.6),
                               (0.40, 0.30, 0.22, 1.0))
        # Iron legs (just 2 visible boxes per bench)
        for s in (-1, +1):
            if ang_deg in (0, 180):
                ht._make_box_local(
                    f"Bandstand_Bench_{i}_Leg_{s:+d}",
                    (bx + s * 1.2, by, bz + 0.20),
                    (0.10, 0.5, 0.40), COL_BLACK_IRON)
            else:
                ht._make_box_local(
                    f"Bandstand_Bench_{i}_Leg_{s:+d}",
                    (bx, by + s * 1.2, bz + 0.20),
                    (0.5, 0.10, 0.40), COL_BLACK_IRON)

    # Iron lampposts around the town square (8 in a ring)
    cs_cx, cs_cy = ARCANA_LOCALES['Justice_Courthouse'][0]
    for i in range(8):
        ang = 2 * math.pi * i / 8
        lx = cs_cx + math.cos(ang) * 22.0
        ly = cs_cy + math.sin(ang) * 22.0
        lz = graustark_elevation(lx, ly)
        ht._make_box_local(f"TS_Lamp_Post_{i}",
                           (lx, ly, lz + 2.5),
                           (0.18, 0.18, 5.0), COL_BLACK_IRON)
        ht._make_box_local(f"TS_Lamp_Crossbar_{i}",
                           (lx, ly, lz + 4.9),
                           (0.50, 0.10, 0.10), COL_BLACK_IRON)
        ht._make_sphere_low_local(
            f"TS_Lamp_Globe_{i}",
            (lx, ly, lz + 4.7), 0.30,
            (0.96, 0.94, 0.78, 1.0), rings=2, segments=6)

    # Mardi Gras banner across the Bourbon Quarter street
    # (a horizontal strip between two posts at -325 and -315)
    bq_y = +75.0
    # Posts at -328/-312 straddled the ROW (buildings at x≈-320)
    # instead of the street west of it (palm line at -330).
    ht._make_box_local("FQ_Banner_PostL",
                       (-344.0, bq_y, graustark_elevation(-344, bq_y) + 3.0),
                       (0.20, 0.20, 6.0), COL_BLACK_IRON)
    ht._make_box_local("FQ_Banner_PostR",
                       (-328.0, bq_y, graustark_elevation(-328, bq_y) + 3.0),
                       (0.20, 0.20, 6.0), COL_BLACK_IRON)
    # Banner (cycling colors — 3 segments)
    banner_z = graustark_elevation(-336, bq_y) + 5.5
    for i, col in enumerate([(0.85, 0.78, 0.20, 1.0),   # gold
                              (0.62, 0.20, 0.50, 1.0),   # purple
                              (0.32, 0.62, 0.32, 1.0)]):  # green
        seg_w = 5.0
        seg_cx = -344.0 + (i + 0.5) * seg_w + 0.5
        ht._make_box_local(f"FQ_Banner_{i}",
                           (seg_cx, bq_y, banner_z),
                           (seg_w, 0.05, 0.8), col)

    # Mailbox posts at the western residential — one per lot
    for ri, gy in enumerate([+360, +290, +220, +150, +80, +10]):
        for ci, gx in enumerate([-540, -480, -420, -360, -300]):
            if (ri == 2 and ci == 2) or (ri == 4 and ci == 4):
                continue
            # Mailbox is at the street edge (toward SR12 at X=-180)
            mx = gx + 18.0
            my = gy
            mz = graustark_elevation(mx, my)
            ht._make_box_local(
                f"Suburb_Mailbox_Post_R{ri}C{ci}",
                (mx, my, mz + 0.6),
                (0.10, 0.10, 1.2), COL_DOOR_DARK)
            ht._make_box_local(
                f"Suburb_Mailbox_Box_R{ri}C{ci}",
                (mx, my, mz + 1.30),
                (0.45, 0.30, 0.25),
                (0.62, 0.36, 0.20, 1.0))

    # Oyster shell piles near the riverfront approach
    for i in range(4):
        ang = 2 * math.pi * i / 4
        ox = +180.0 + math.cos(ang) * 8.0
        oy = -320.0 + math.sin(ang) * 8.0
        oz = graustark_elevation(ox, oy)
        ht._make_box_local(
            f"Oyster_Pile_{i}",
            (ox, oy, oz + 0.40),
            (1.6, 1.6, 0.80),
            (0.78, 0.74, 0.66, 1.0))


def _resolve_planar_gender(body_type):
    """Pick male vs female reference mesh for a given body_type."""
    if body_type.startswith('female'):
        return 'female'
    return 'male'


def _facing_to_z_rotation(facing):
    """The planar reference's natural foot direction is -Y after
    glTF Y-up import. Convert our facing string to Z-rotation."""
    table = {
        '-Y': 0.0,
        '+Y': math.pi,
        '+X': -math.pi / 2,
        '-X': +math.pi / 2,
    }
    return table.get(facing, 0.0)


_REF_GLTF_PATH = os.path.normpath(os.path.join(
    _SCRIPT_DIR, "..", "..", "..", "..", "lore", "refs", "humans",
    "planar_human_base_rigs", "scene.gltf"))

# Module-level cache for the source mesh+armature pairs.
_PLANAR_SOURCES = {'male': None, 'female': None}


def _import_planar_sources():
    """Import dacancino's reference once and cache the male/female
    source objects. Returns False (and prints a clear warning) if
    the reference isn't on disk — the build falls back to primitive
    figures for everyone in that case."""
    if not os.path.exists(_REF_GLTF_PATH):
        print(f"[graustark]   ⚠ planar reference missing at "
              f"{_REF_GLTF_PATH} — falling back to primitives for "
              f"tier-1 NPCs")
        return False
    bpy.ops.import_scene.gltf(filepath=_REF_GLTF_PATH)
    # Classify imported meshes by centroid X
    for o in bpy.data.objects:
        if o.type != 'MESH' or len(o.data.vertices) < 100:
            continue
        # Skip already-named project meshes (e.g. anything not
        # from this import)
        if o.name.startswith('Graustark_'):
            continue
        # Skip if it's the unrelated 4-vert "test light" plane
        if len(o.data.vertices) < 1000:
            continue
        verts_world = [o.matrix_world @ v.co for v in o.data.vertices]
        xs = [v.x for v in verts_world]
        cx = sum(xs) / len(xs)
        if cx < 1.5 and _PLANAR_SOURCES['male'] is None:
            _PLANAR_SOURCES['male'] = o
        elif cx >= 1.5 and _PLANAR_SOURCES['female'] is None:
            _PLANAR_SOURCES['female'] = o
    if not _PLANAR_SOURCES['male'] or not _PLANAR_SOURCES['female']:
        print(f"[graustark]   ⚠ couldn't classify both planar "
              f"sources from reference — got "
              f"{list(k for k,v in _PLANAR_SOURCES.items() if v)}")
        return False
    # Hide the sources themselves; we only want their duplicates.
    for src in _PLANAR_SOURCES.values():
        src.hide_set(True)
        if src.parent and src.parent.type == 'ARMATURE':
            src.parent.hide_set(True)
    print(f"[graustark]   planar reference loaded: "
          f"male={_PLANAR_SOURCES['male'].name}, "
          f"female={_PLANAR_SOURCES['female'].name}")
    return True


def _instance_planar_npc(label, x, y, z, facing, body_type):
    """Duplicate the planar source mesh (and its armature parent),
    move/rotate/scale into spawn position. Reference is ~3.6 units
    tall in source coords; scale 0.5 → 1.8 m human."""
    gender = _resolve_planar_gender(body_type)
    src = _PLANAR_SOURCES[gender]
    if src is None:
        return False
    # Duplicate the armature + skinned mesh together
    bpy.ops.object.select_all(action='DESELECT')
    targets = [src]
    if src.parent and src.parent.type == 'ARMATURE':
        targets.append(src.parent)
    for o in targets:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = targets[-1]
    bpy.ops.object.duplicate()
    # The duplicates are now the active selection
    dups = list(bpy.context.selected_objects)
    # Re-hide originals
    for o in targets:
        o.hide_set(True)
    # Find the top of the duplicated chain (armature, if present)
    root = next((o for o in dups if o.type == 'ARMATURE'), dups[0])
    # Apply transforms
    root.location = (x, y, z)
    root.rotation_euler = (0.0, 0.0, _facing_to_z_rotation(facing))
    root.scale = (0.5, 0.5, 0.5)
    # Rename to label
    root.name = f"Graustark_NPC_{label}"
    for o in dups:
        if o is not root:
            o.name = f"Graustark_NPC_{label}_{o.type.lower()}"
    return True


# ── HERO GLB OVERRIDES  (Mixamo / Ready Player Me imports) ─────
# Spawn labels in NPC_SPAWNS that have a dedicated hero GLB on
# disk get instanced from that GLB instead of the generic planar
# reference. See godot/assets/3d/characters/heroes/README.md for
# the workflow + filename convention. Missing files fall back to
# the planar reference — never breaks the build.
HERO_GLB_PATHS = {
    'Diner_John':         'john_frank.glb',
    'FQ_Elicia':          'elicia_temple.glb',
    'RF_Nicola':          'nicola.glb',
    'RF_Dante':           'dante_dambrosio.glb',
    'Cath_Frasier':       'frasier_temple.glb',
    'Garage_Antonio':     'antonio.glb',
    'Cemetery_Alberto':   'alberto.glb',
    'Cath_apprentice':    'maya_apprentice.glb',
    'Church_priest':      'father_amato.glb',
    'Hermit_keeper':      'hermit_keeper.glb',
    'Frog_owner':         'frog_shop_owner.glb',
    'Sun_Garden_old':     'frank_sun.glb',
    'Carnival_caretaker': 'carnival_caretaker.glb',
    'Cane_field_1':       'cane_worker.glb',
    'Cemetery_mourner1':  'cemetery_mourner_1.glb',
    'Cemetery_mourner2':  'cemetery_mourner_2.glb',
    'FQ_restaurant_door': 'fq_restaurant_patron.glb',
    'Casino_doorman':     'casino_doorman.glb',
}

_HERO_GLB_DIR = os.path.normpath(os.path.join(
    _SCRIPT_DIR, "..", "..", "..", "assets", "3d", "characters", "heroes"))


def _instance_hero_glb(label, x, y, z, facing):
    """Import a hero-specific GLB and place it at the spawn. Auto-
    handles scale + orientation:
      - measure bbox of newly-imported objects
      - if the largest extent isn't on Z, rotate so it is
        (Meshy exports default to Z-up but tag the glTF as Y-up,
        so Blender's importer ends up laying the character on its
        side; we rotate +90° about X to recover)
      - scale uniformly so the largest extent = 1.80 m
      - translate so the feet (lowest Z after rotation/scale) sit
        exactly at ground z
    Returns True if a file was found and instanced, False to
    signal the caller should fall back to the planar reference."""
    fname = HERO_GLB_PATHS.get(label)
    if not fname:
        return False
    path = os.path.join(_HERO_GLB_DIR, fname)
    if not os.path.exists(path):
        return False
    before = set(o.name for o in bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    after = set(o.name for o in bpy.data.objects)
    new_objs = [bpy.data.objects[n] for n in (after - before)]
    if not new_objs:
        return False
    root = next((o for o in new_objs
                 if o.parent is None or o.parent.name not in after),
                new_objs[0])

    # ── Measure bbox of meshes in the new hierarchy ───────────
    mesh_objs = [o for o in new_objs if o.type == 'MESH'
                 and o.data and len(o.data.vertices) > 0]
    if not mesh_objs:
        return False
    min_xyz = [+1e9, +1e9, +1e9]
    max_xyz = [-1e9, -1e9, -1e9]
    for mo in mesh_objs:
        for v in mo.data.vertices:
            w = mo.matrix_world @ v.co
            for i in range(3):
                min_xyz[i] = min(min_xyz[i], w[i])
                max_xyz[i] = max(max_xyz[i], w[i])
    extents = [max_xyz[i] - min_xyz[i] for i in range(3)]
    # ── Detect up-axis (handles the "wide base" case where two
    # axes are nearly equal-large and the third is much smaller —
    # that's a character on a platform, the SMALL axis is height.
    # Dante's Meshy GLB had X=Y=1.92, Z=1.08 which without this
    # heuristic looked like Y was up). ──
    sorted_ext = sorted(enumerate(extents), key=lambda p: -p[1])
    (a0, e0), (a1, e1), (a2, e2) = sorted_ext
    if e0 > 0 and e1 / e0 > 0.85 and e2 / e0 < 0.70:
        # Two large equal axes + small third → small one is up
        up_axis = a2
        height_extent = e2
    else:
        up_axis = a0
        height_extent = e0

    # ── Auto-orient: if largest extent isn't Z, rotate ─────────
    rot_x = rot_y = 0.0
    if up_axis == 0:        # X is up — rotate -90° about Y
        rot_y = -math.pi / 2
    elif up_axis == 1:      # Y is up — rotate +90° about X
        rot_x = +math.pi / 2

    # ── Auto-scale so character height = 1.80 m ────────────────
    scale = 1.80 / height_extent if height_extent > 1e-6 else 1.0

    # ── Apply transforms to root ──────────────────────────────
    rot_z = {
        '-Y': 0.0, '+Y': math.pi,
        '+X': -math.pi / 2, '-X': +math.pi / 2,
    }.get(facing, 0.0)
    root.scale = (scale, scale, scale)
    root.rotation_euler = (rot_x, rot_y, rot_z)
    # After rotation+scale, the lowest world-Z vertex should sit
    # at the spawn ground. Recompute new min after applying
    # transforms (Blender doesn't apply matrix_world lazy enough
    # for vertex re-read, so we estimate analytically).
    if rot_x != 0 or rot_y != 0:
        # Original min was at min_xyz[up_axis] in world before
        # rotation; after rotation, that axis lands on Z. The new
        # feet-Z = scale * min_xyz[up_axis].
        feet_world_z_after_local_xform = min_xyz[up_axis] * scale
    else:
        feet_world_z_after_local_xform = min_xyz[2] * scale
    root.location = (x, y, z - feet_world_z_after_local_xform)
    for o in new_objs:
        o.name = f"Graustark_NPC_{label}_{o.type.lower()}"
    return True


def build_district_characters_and_props():
    """PHASE 5 — drop humans through the town in a tiered mix.

    Priority per spawn:
      1. Hero GLB (if file exists in
         godot/assets/3d/characters/heroes/) — used for the 12
         named tier-1 spawns when their hero file is on disk
      2. Planar reference instance (dacancino, CC-BY-4.0) — used
         for tier-1 spawns whose hero GLB is missing
      3. Primitive human_figure — used for the 35 background extras
    """
    print(f"[graustark] PHASE 5 characters — {len(NPC_SPAWNS)} figures")
    planar_ready = _import_planar_sources()
    from human_sculpt import human_figure
    placed_hero = placed_planar = placed_prim = failed = 0
    for label, x, y, facing, body_type in NPC_SPAWNS:
        z = RUIN_FILL_Z if _in_ruin_fill(x, y) else graustark_elevation(x, y)
        if label in NPC_STAND_ON:
            _rx, _ry, _hh = NPC_STAND_ON[label]
            z = graustark_elevation(_rx, _ry) + _hh
        try:
            # 1. Hero GLB
            if label in HERO_GLB_PATHS:
                if _instance_hero_glb(label, x, y, z, facing):
                    placed_hero += 1
                    continue
            # 2. Planar reference for tier-1 spawns missing a hero —
            # never where a vol 5 frame can see them (an undressed
            # reference mannequin; 2026-10-05)
            if planar_ready and label in TIER_1_LABELS and label not in PRIMITIVE_ONLY:
                if _instance_planar_npc(label, x, y, z, facing,
                                         body_type):
                    placed_planar += 1
                    continue
            # 3. Primitive figure for background extras (and any
            # tier-1 fallback)
            seed = (abs(int(x * 7) + int(y * 11))) \
                   % len(_NPC_PALETTES)
            pal = _NPC_PALETTES[seed]
            human_figure(
                f"Graustark_NPC_{label}",
                base_x=x, base_y=y, base_z=z,
                scale=1.0, facing=facing, body_type=body_type,
                skin_color=pal['skin'],
                hair_color=pal['hair'],
                jacket_color=pal['jacket'],
                pants_color=pal['pants'])
            placed_prim += 1
        except Exception as e:
            failed += 1
            print(f"[graustark]   ✗ failed {label}: {e}")
    print(f"[graustark]   placed: {placed_hero} hero GLB "
          f"+ {placed_planar} planar + {placed_prim} primitive  "
          f"(failed {failed})")
    _build_street_furniture()


# ── EXPORT (own copy so we write graustark.glb, not riverfront.glb) ──

def export_glb():
    out_dir = os.path.normpath(os.path.join(_SCRIPT_DIR, OUTPUT_DIR))
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, OUTPUT_NAME)
    print(f"\n[graustark] exporting to {out_path}")
    print(f"[graustark] scene objects: {len(bpy.context.scene.objects)}")
    # (pass 379) every closed shell wound inward is turned outward at this
    # last step: wheels, ferns, roofs, berms (see turn_closed_meshes_outward)
    from _props.geometry import turn_closed_meshes_outward
    turn_closed_meshes_outward()
    bpy.ops.object.select_all(action='SELECT')
    base = {
        'filepath': out_path, 'export_format': 'GLB',
        'use_selection': False, 'export_apply': True,
        'export_lights': False, 'export_cameras': False,
    }
    rna = bpy.ops.export_scene.gltf.get_rna_type()
    legacy = {}
    if 'export_colors' in rna.properties:
        legacy['export_colors'] = True
    # vertex colours on EVERY exporter version (2026-09-24: newer glTF
    # exporters dropped `export_colors`; their default exports colours only
    # for meshes whose material reads them, and ours have no material —
    # the 09-24 sheet rendered 30 rebuilt rooms white). Mirrors
    # _props.geometry.gltf_color_kwargs.
    try:
        if 'ACTIVE' in [e.identifier for e in rna.properties['export_vertex_color'].enum_items]:
            legacy['export_vertex_color'] = 'ACTIVE'
    except Exception:
        pass
    if 'export_active_vertex_color_when_no_material' in rna.properties:
        legacy['export_active_vertex_color_when_no_material'] = True
    if 'export_normals' in rna.properties:
        legacy['export_normals'] = True
    bpy.ops.export_scene.gltf(**base, **legacy)
    try:   # COLOR_0 read-back + correction (2026-09-24 · the washed-white rooms)
        import sys as _s, os as _o
        _d = _o.path.dirname(_o.path.abspath(__file__))
        for _c in (_d, _o.path.dirname(_d)):
            if _o.path.isdir(_o.path.join(_c, "_props")) and _c not in _s.path:
                _s.path.insert(0, _c)
        from _props.glb_colorfix import postfix as _colorfix
        _colorfix(base["filepath"], bpy)
    except Exception as _e:
        print("[glb_colorfix] skipped:", _e)
    if os.path.exists(out_path):
        size = os.path.getsize(out_path)
        print(f"[graustark] ✓ wrote {out_path} ({size} bytes)")
    else:
        raise RuntimeError("GLB not written")


# ── MAIN ────────────────────────────────────────────────────────

def build_ruin_draft2_2026_08():
    """DRAFT 2 (drafting-program ledger): silhouette shaping +
    mid-ground bands for the ruin quarter. Draft 1 placed the hero
    marks (sinkhole, chalked wall, wreck, cottage); this pass gives
    the quarter a SKYLINE — broken rooflines, leaning chimneys, a
    fallen archway — and a mid-ground of rubble density + scrub so
    the eye crosses three distances, not one. Draft 3: Deck reframe.
    """
    from _props.geometry import make_box as _mb, make_cyl as _mc
    import math as _m
    conc = (0.52, 0.50, 0.46, 1.0)
    conc_dk = (0.40, 0.38, 0.35, 1.0)
    brick = (0.44, 0.32, 0.26, 1.0)
    brick_dk = (0.36, 0.26, 0.21, 1.0)
    scrub = (0.30, 0.34, 0.22, 1.0)
    # ── Skyline band: broken rooflines ringing the quarter ──
    # Shells with stepped, collapsed tops — ruins read by SILHOUETTE.
    # Shells 1 and 3 sat inside the truss bridge's deck corridor
    # (deck y -369..-351) — pulled north, still in the band.
    shells = [(-12.0, -338.0, 7.0, 9.0, 6.5), (2.0, -344.0, 6.0, 7.0, 8.5),
              (26.0, -344.0, 8.0, 10.0, 5.0), (60.0, -341.0, 7.0, 8.0, 7.5),
              (66.0, -320.0, 6.0, 9.0, 9.5)]
    for si, (sx2, sy2, w, d, h) in enumerate(shells):
        _mb(f"RuinShell_{si}_Body", (sx2, sy2, h / 2.0), (w, d, h), brick)
        # Collapsed top: a stepped notch (darker inner face showing).
        _mb(f"RuinShell_{si}_Notch", (sx2 + w * 0.2, sy2, h - 0.6), (w * 0.55, d + 0.2, 1.2),
            (0.20, 0.17, 0.15, 1.0))
        _mb(f"RuinShell_{si}_Step", (sx2 - w * 0.28, sy2, h + 0.5), (w * 0.35, d * 0.8, 1.0), brick_dk)
        # Empty window sockets — dark punches in the shell face.
        for wi in range(3):
            _mb(f"RuinShell_{si}_Socket_{wi}", (sx2 - w / 2.0 + 0.9 + wi * (w / 3.2), sy2 - d / 2.0 - 0.02,
                h * 0.45), (1.1, 0.06, 1.5), (0.14, 0.12, 0.11, 1.0))
    # Leaning chimney stacks — two, opposite leans faked by offset
    # stacked boxes (no rotation in the pipeline).
    # (2026-10-04: stack 1 at (-4, -330) stood INSIDE the void — r 33 of the
    # 35.5 m lip; moved to the fill west of the arch.)
    for ci, (cx2, cy2, lean) in enumerate(((18.0, -358.0, 0.35), (-8.0, -344.0, -0.30))):
        for zi in range(4):
            _mb(f"Ruin_Chimney_{ci}_{zi}", (cx2 + lean * zi, cy2, 1.0 + zi * 1.9),
                (1.3 - zi * 0.08, 1.3 - zi * 0.08, 2.0), brick_dk if zi % 2 else brick)
    # The fallen archway: two piers + the collapsed span on the ground.
    _mb("Ruin_Arch_Pier_W", (34.0, -332.0, 2.6), (1.6, 1.6, 5.2), conc)
    _mb("Ruin_Arch_Pier_E", (41.0, -332.0, 1.7), (1.6, 1.6, 3.4), conc_dk)
    _mb("Ruin_Arch_Span_Fallen", (37.5, -329.5, 0.5), (5.5, 1.8, 1.0), conc_dk)
    _mb("Ruin_Arch_Span_Frag", (39.5, -327.8, 0.35), (1.8, 1.2, 0.7), conc)
    # ── Mid-ground band: rubble density + scrub around the sinkhole ──
    for ri2 in range(12):
        a = ri2 * 0.524
        r = 40.0 + (ri2 % 3) * 5.0
        rx2 = 10.0 + _m.cos(a) * r
        ry2 = -300.0 + _m.sin(a) * r
        _mb(f"Rubble_Mid_{ri2}", (rx2, ry2, 0.35), (1.6 + (ri2 % 3) * 0.7, 1.2, 0.7 + (ri2 % 2) * 0.5),
            conc_dk if ri2 % 2 else conc)
    for ti2 in range(8):
        a2 = 0.4 + ti2 * 0.785
        tx2 = 10.0 + _m.cos(a2) * 52.0
        ty2 = -300.0 + _m.sin(a2) * 52.0
        _mc(f"Ruin_Scrub_{ti2}", (tx2, ty2, 0.5), 0.9, 1.0, scrub, segments=8)
    # A downed power pole crossing the quarter road — the Calamity
    # left the infrastructure where it fell.
    # (2026-10-04: x 24 → 30, onto the ruin fill — it lay over open bayou.)
    _mc("Ruin_Pole_Downed", (27.5, -366.0, 0.14), 0.14, 11.0, (0.34, 0.28, 0.22, 1.0),
        axis='Y', segments=8)
    _mb("Ruin_Pole_Crossarm", (27.5, -361.5, 0.35), (1.8, 0.14, 0.14), (0.30, 0.25, 0.20, 1.0))


def build_ruin_quarter_2026_08():
    """2026-08-03 tail pass: the post-Calamity geometry the ruin
    chapters (Hermit/Star/Judgement/World) actually stage on — THE
    SINKHOLE, Joanna's chalked wall, the rusted I-beam (the crow's
    perch), the Minstral's Green wreck + paddlewheel cover (the
    Frog's seat), the cottage flagstone path + gate + herb patch,
    the rubble field. Plain world-coordinate boxes near the
    Hermit_Cottage placement (+50, -380); cameras Deck-tuned."""
    from _props.geometry import make_box as _mb, make_cyl as _mc
    conc = (0.52, 0.50, 0.46, 1.0)
    conc_dk = (0.40, 0.38, 0.35, 1.0)
    rust = (0.46, 0.28, 0.18, 1.0)
    # THE SINKHOLE: the void itself is build_sinkhole_bowl_2026_10() —
    # the four solid capped rings that stood here (widest on TOP: a
    # raised disc with a lid) are gone. Broken pavement on the lip,
    # on the apron just outside the edge (r 35.5 hung them half over
    # the void).
    sx, sy = SINK_X, SINK_Y
    for li in range(10):
        import math as _m
        a = li * 0.63
        _mb(f"Sinkhole_Lip_{li}", (sx + _m.cos(a) * 37.6, sy + _m.sin(a) * 37.6, 0.3),
            (3.0, 2.0, 0.7), conc)
    # Joanna's chalked wall + the I-beam, near the cottage
    # (2026-10-04: a jagged broken top — two upper stubs either side of
    # a notch with rebar; the verses are lines of written words now,
    # build_haberdashery_2026_10 — they were two pale rectangles.)
    wall_col = (0.55, 0.54, 0.52, 1.0)
    _mb("Chalked_Wall", (44.0, -374.0, 1.5), (0.3, 8.0, 3.0), wall_col)
    _mb("Chalked_Wall_Top_S", (44.0, -376.3, 3.5), (0.3, 3.4, 1.0), wall_col)
    _mb("Chalked_Wall_Top_N", (44.0, -371.1, 3.225), (0.3, 2.2, 0.45), wall_col)
    for rbi in range(5):
        _mc(f"Chalked_Wall_Rebar_{rbi}", (44.0 + (0.06 if rbi % 2 else -0.06), -374.3 + rbi * 0.45,
            3.0 + (0.22 + 0.06 * (rbi % 3)) / 2.0), 0.009, 0.22 + 0.06 * (rbi % 3), rust, segments=6)
    # THE I-BEAM (2026-10-04): "the crow was perched on a section of
    # rusted I-beam ten feet above her" / "part of the kitchen's
    # structural skeleton" — it spans two broken concrete pier stubs at
    # z 2.6 now (it lay at 1.05, knee height, with its 'buried end'
    # floating over the bayou).
    _mb("I_Beam", (40.5, -371.0, 2.60), (0.02, 9.0, 0.24), rust)            # the web
    _mb("I_Beam_Flange_T", (40.5, -371.0, 2.735), (0.30, 9.0, 0.03), rust)
    _mb("I_Beam_Flange_B", (40.5, -371.0, 2.465), (0.30, 9.0, 0.03), rust)
    for pi_, py_ in enumerate((-375.0, -367.0)):
        _mb(f"I_Beam_Pier_{pi_}", (40.5, py_, 1.225), (0.5, 0.5, 2.45), conc_dk)
    # Rubble field with one flat-topped sitting block
    # (2026-10-04: two stones moved — one sat across the haberdashery's
    # north wall, one on the I-beam's north pier.)
    for i, (dx, dy, s) in enumerate(((3.5, -1.5, 1.2), (-4, 1, 0.9), (5, 4, 1.6), (-2, 6, 1.1),
                                     (7, -1, 0.8), (-3, -7.5, 1.4), (-6, -4, 1.0), (3, 8, 0.9))):
        _mb(f"Ruin_Rubble_{i}", (38.0 + dx, -364.0 + dy, s * 0.25), (s, s * 0.8, s * 0.5), conc)
    # "Joanna sat down on a chunk of broken concrete" — inside the
    # haberdashery shell, facing the verses (2026-10-04: it stood
    # BEHIND the wall from every camera).
    _mb("Sitting_Block", (41.4, -376.3, 0.245), (0.9, 0.7, 0.45), conc_dk)   # on the tile floor (top 0.02)
    # Cottage path + gate + herbs: build_shotgun_house_2026_10() lays
    # the path, the fence, the gate and the herb patch now.
    # The Minstral's Green: build_minstral_wreck_2026_10() — listed
    # hull, broken paddlewheel, mud, the doll, the shore.


def build_star_night_2026_09():
    """STAR-CHAPTER HERO PROPS (shot_marker_audit, 2026-09-01).

    vol5_ch17_star stages seven insert cues on the graustark_cottage
    preset and four had nothing to aim at: the crow ("The crow was
    on the I-beam. The crow was, tonight, a witness."), and the
    closing vignette — "Lit the candle. Sat at the desk-that-was-a-
    door-on-bricks. Took out a single piece of paper." … "She wrote,
    in the body, three words: I am ready." … "She blew out the
    candle." (wall aims at Chalked_Wall, already built.)

    The cottage is a solid box, so the desk lives on the deck
    south of it, east of the flagstone path — a door
    blade on two brick stacks, the letter and envelope on it, the
    candle in its holder. The crow perches mid-beam, head turned
    toward the chalked wall.

    Draft note: draft N+1 could patch the shotgun house's siding
    ("the patched shotgun house at the edge of the void") and give
    the desk a chair — tonight it has only what the inserts need.
    """
    from _props.geometry import make_box as _mb, make_cyl as _mc
    crow_black = (0.10, 0.10, 0.12, 1.0)
    brick_dk = (0.36, 0.26, 0.21, 1.0)
    door_wood = (0.44, 0.34, 0.24, 1.0)
    paper = (0.93, 0.91, 0.85, 1.0)
    # ── THE CROW · on the I-beam (top z 2.75 since 2026-10-04), the
    # witness — the real crow kit (_props.creatures.make_crow), not
    # the six-box sketch: the inserts frame it from 1.8 m.
    from _props.creatures import make_crow as _make_crow
    _make_crow("Star_Crow", 40.5, -370.0, 2.75, facing=1.0, scale=1.0)
    # ── THE DESK-THAT-WAS-A-DOOR-ON-BRICKS · INSIDE the shotgun house
    # since 2026-10-04 ("She stepped inside ... sat at her small desk"),
    # under the east window; the house floor's top is z 0.78
    # (build_shotgun_house_2026_10).
    F = 0.78
    dx = 53.83
    for bi, by2 in enumerate((-381.3, -379.7)):
        _mb(f"Desk_Bricks_{bi}", (dx, by2, F + 0.18), (0.35, 0.25, 0.36), brick_dk)
    _mb("Desk_Door_Blade", (dx, -380.5, F + 0.3825), (0.75, 1.90, 0.045), door_wood)
    _mb("Desk_Crate", (53.10, -380.5, F + 0.21), (0.42, 0.42, 0.42), (0.50, 0.40, 0.28, 1.0))
    top = F + 0.405
    # ── THE LETTER · "I am ready." — J. LeMoine ──
    _mb("Offering_Letter", (53.74, -380.30, top + 0.0015), (0.21, 0.28, 0.003), paper)
    _mb("Letter_Envelope", (53.66, -381.12, top + 0.003), (0.22, 0.11, 0.006),
        (0.88, 0.85, 0.78, 1.0))
    _mc("Writing_Pen", (53.56, -380.62, top + 0.005), 0.005, 0.14,
        (0.12, 0.12, 0.14, 1.0), axis='Y', segments=6)
    _mc("Writing_Flashlight", (53.64, -379.86, top + 0.02), 0.02, 0.17,
        (0.22, 0.22, 0.24, 1.0), axis='X', segments=8)
    # ── THE CANDLE · lit at the desk, blown out at the end ──
    _mc("Writing_Candle_Holder", (54.05, -379.75, top + 0.010), 0.050, 0.020,
        (0.50, 0.44, 0.30, 1.0), segments=10)
    _mc("Writing_Candle", (54.05, -379.75, top + 0.090), 0.022, 0.140,
        (0.90, 0.87, 0.78, 1.0), segments=8)
    _mc("Writing_Candle_Flame", (54.05, -379.75, top + 0.180), 0.010, 0.040,
        (1.0, 0.82, 0.42, 1.0), segments=6)


def build_world_shore_2026_09():
    """THE WORLD'S SHORE (shot_marker_audit, 2026-09-01).

    The Wheel/World chapters stage on the Minstral's Green and the
    audit flags five cues there. Douglas's closeups happen in New
    Orleans and at the Roberts house — no honest anchor exists in
    this locale, so that cue stays blind (VnDirector holds the
    wide). The rest:

    - THE CHILD ("Down here by the river ... the Child squats.
      Poking a stick at a crawdad hole. Mud squishes between bare
      toes."): a small figure in the world's own primitive-figure
      grammar (the 53 extras' language), barefoot, patched
      trousers, at the river's edge east of the hull — with the
      stick, the crawdad hole, and two mud footprints.
    - THE DOOHICKEY ("That black egg doohickey hangs quiet 'round
      the neck"): the onyx egg as a pendant at the Child's chest.
    - THE FROG ("Perched on the ship's broken paddlewheel cover
      ... Four feet tall if he's an inch. Cork hat."): primitive
      frog — body, head, two big eyes, cork hat, a rolled
      cigarette — seated on Minstral_Paddlebox_Top.
    - THE SMOKE RING (~): a pale translucent ring drifting off
      toward the pink wildflower at the water's edge, which also
      now exists ("where no wildflower had grown a week ago").
    - steamship aims at the Minstral (SYNONYMS entry, no new
      geometry).
    """
    from _props.geometry import make_box as _mb, make_cyl as _mc
    from human_sculpt import human_figure
    skin = (0.72, 0.54, 0.40, 1.0)
    # ── THE CHILD · river's edge, south of the stern ──
    # (2026-10-04: was (43.5, -117) on flat dry ground — there was no
    # river. The slough (SLOUGH_X/Y) is carved east of the hull now; the
    # Child stands on its mud bank a metre from the water, within the
    # establishing frame. Heights come from the MESH, the bank slopes.)
    cx2, cy2 = 39.6, -133.5
    # (2026-11-04, pass 292) the Child and the Frog SPEAK in ch21, so they
    # are the VN's portraits and are not in the set — a primitive Child
    # on the bank doubled the portrait in every wreck frame (the Jack
    # rule, pass 287). The doohickey egg hung at the figure's chest and
    # went with it (its insert marker came out in pass 291). What stays
    # is the Child's trace: the stick, the crawdad hole, the footprints.
    hx3, hy3 = cx2 + 0.5, cy2 - 0.7
    _mc("Child_Crawdad_Hole", (hx3, hy3, terrain_surface_z(hx3, hy3) + 0.022), 0.05, 0.010,
        (0.16, 0.12, 0.09, 1.0), segments=8)
    _mc("Child_Stick", (cx2 + 0.35, cy2 - 0.45, terrain_surface_z(cx2 + 0.35, cy2 - 0.45) + 0.025),
        0.008, 0.50, (0.40, 0.30, 0.20, 1.0), axis='Y', segments=6)
    for fi2, (fx3, fy3) in enumerate(((cx2 - 0.15, cy2 - 0.35),
                                      (cx2 + 0.12, cy2 - 0.42))):
        _mb(f"Child_Footprint_{fi2}", (fx3, fy3, terrain_surface_z(fx3, fy3) + 0.0165),
            (0.055, 0.095, 0.003), (0.22, 0.17, 0.12, 1.0))
    # ── THE FROG · on the paddlebox top (z 2.30) ──
    # (2026-11-04, pass 292) the Frog's primitive (body, head, eyes, cork
    # hat, cigarette) is out for the same reason as the Child's: the Frog
    # speaks, so the VN's portrait carries him; shot_closeup_frog frames
    # his perch on the paddlebox. The smoke ring stays where his mouth was.
    # ── THE SMOKE RING + THE WILDFLOWER ──
    # at the Frog King's mouth, OUTSIDE the hull's box (2026-09-07: it sat
    # inside the Minstral hull bbox and no lens could reach it)
    _mc("Smoke_Ring", (41.9, -123.2, 2.75), 0.14, 0.015,
        (0.85, 0.85, 0.88, 0.35), segments=12)
    # "a single pink wildflower growing at the river's edge" — at the
    # waterline of the slough's bank now (water z -2.5).
    wfx, wfy = 40.55, -131.8
    wfz = terrain_surface_z(wfx, wfy)
    _mc("Wildflower_Stem", (wfx, wfy, wfz + 0.09), 0.008, 0.18,
        (0.30, 0.44, 0.26, 1.0), segments=6)
    _mc("Wildflower_Pink", (wfx, wfy, wfz + 0.19), 0.035, 0.012,
        (0.88, 0.52, 0.62, 1.0), segments=8)


def build_star_moon_2026_11():
    """THE STAR'S MOON (pass 487). "The moon tonight was a shard of broken
    mirror stuck in the bruised velvet throat of the Graustark sky" (ch17
    n8), and "Joanna LeMoine felt its borrowed light scrape against her
    skin" (n9): the Star's night had the moon's light (Moon_Key, from the
    west-south-west, 30 degrees up) and no moon. A pale full disc along
    that light, behind the wall's camera — 28 m out at 0.48 m, the same two
    degrees of sky as anything farther (and inside the 30 m the gates give
    a view's subject); graustark.tscn lights its face (Moon_Face_Light).
    The Star's view only."""
    from _props.geometry import make_lathe as _ml
    import math as _m
    # godot (36, 1.6, 371) + 28 m toward (-0.814, 0.5, 0.294) -> godot (13.21, 15.6, 379.23)
    mx, my, mz = 13.21, -379.23, 15.6
    prof = [(0.48 * _m.sin(a * _m.pi / 10.0), -0.48 * _m.cos(a * _m.pi / 10.0)) for a in range(11)]
    _ml("Moon_Disc__graustark_chalk_wall_star", (mx, my, mz), prof, (0.96, 0.96, 0.90, 1.0), segments=20)


def build_chalk_wall_2026_09():
    """HERO PROPS FOR THE BLIND CUES (shot_marker_audit, 2026-09-01).

    THE RECEIPT ("Behind the chip, embedded in the wall, was a
    folded piece of paper. Old. Yellowed.") — a chip in the
    chalked wall's verse face with the folded 1987 receipt proud
    of it; and JOANNA'S NOTEBOOK on the door-desk at the cottage
    ("She sat at her small desk ... and opened the notebook")."""
    from _props.geometry import make_box as _mb
    # ("a few inches to the right of the chalk" — the viewer faces +x,
    # so right is -y: just south of the third verse since 2026-10-04)
    _mb("Wall_Chip", (43.84, -375.35, 1.30), (0.02, 0.09, 0.11), (0.42, 0.40, 0.38, 1.0))
    _mb("Folded_Receipt", (43.826, -375.35, 1.30), (0.006, 0.06, 0.09), (0.86, 0.80, 0.62, 1.0))
    # (was Joanna_Notebook: the cue word "joanna" now names HER —
    # build_shotgun_house_2026_10 stages the figure — so the notebook
    # carries the cue word "notebook" only.) On the desk, z top 1.185.
    # (pass 457) a notebook — cover, the cream page-block at its edges, an
    # elastic band, a ribbon — not a brown slab ("She closed the notebook.
    # She put it back", ch21)
    from _props.objects import make_notebook
    make_notebook("Writing_Notebook", 53.97, -380.98, 1.185, yaw=0.22, w=0.15, l=0.20,
                  cover=(0.40, 0.24, 0.16, 1.0), band=(0.86, 0.74, 0.40, 1.0))


def _h01(a, b):
    """Deterministic 0..1 hash (no random.seed games)."""
    v = math.sin(a * 12.9898 + b * 78.233) * 43758.5453
    return v - math.floor(v)


def build_hermit_sinkhole_animals_2026_11():
    """vol5 ch9 at the sinkhole (pass 441): her animals came with her. The
    text has the crow "behind her" at the lip ("The crow, behind her, took
    flight", n105) and the cat and Rumpus following her home (n107-108);
    graustark_ruins at the sinkhole had none of them, and the view serves
    other chapters, so they stand in its twin graustark_ruins_hermit only:
    Rumpus lying at the lip with his head up, the calico sitting beside him,
    both facing the void; the crow on the top of fence post 6 behind them.

    Draft N+1: the crow in flight for n105 (a second pose, wings out, a
    metre off the post) and her flashlight on the lip."""
    from _props import creatures as _cr
    from _props.view_tags import Views
    V = Views("gr", {"h": "graustark_ruins_hermit"})
    with V.tagged("h", _cr):
        _cr.make_dog("Rumpus_Sinkhole", 12.6, -339.6, 0.0, heading='+Y', pose='lying', one_eyed=True)
        _cr.make_cat("Joanna_Cat_Sinkhole", 13.9, -340.2, 0.0, heading='+Y', pose='sitting')
        # fence post 6 (r 42.5, angle -1.40): its top at 1.82
        px, py = SINK_X + 42.5 * math.cos(-1.40), SINK_Y + 42.5 * math.sin(-1.40)
        _cr.make_crow("Sinkhole_Crow", px, py, 1.82, facing=1.0)
    V.check()


def build_sinkhole_bowl_2026_10():
    """THE SINKHOLE, draft 2 (2026-10-04). "At the lip of the sinkhole
    proper she paused ... The void breathed up at her." Draft 1 was four
    SOLID capped cylinders, widest on top — from any camera, a raised
    concrete disc with a lid. Now: the terrain inside the lip drops
    below the floor (graustark_elevation), and the void is lined with
    open terraced bands — steep strata faces alternating with rubble
    ledges, darkening with depth to a black pool — jittered so no ring
    is a circle. A flat apron covers the coarse grid's dip outside the
    lip; broken pavement slides in over the edge; a chain fence the
    town gave up on stands back from it.

    Draft N+1: the "phantom brass band" — a faint practical deep in the
    gut for the night moods; debris on the ledges (a car, a sign)."""
    from _props.geometry import (_finalize_mesh as _fm, make_box as _mb,
                                 make_rot_box as _mrb, make_cyl as _mc)
    segs = 44
    prof = [(35.5, 0.03), (34.4, -1.6), (31.0, -2.3), (29.0, -6.4), (25.5, -7.0),
            (23.0, -11.8), (19.5, -12.6), (17.0, -16.8), (13.0, -17.6),
            (10.5, -21.0), (8.0, -22.0)]
    rings = []
    for k, (r, z) in enumerate(prof):
        ring = []
        for sgi in range(segs):
            th = 2.0 * math.pi * sgi / segs
            if k == 0:
                rr, zz = r + _h01(k, sgi) * 1.0, z
            else:
                rr = r + (_h01(k, sgi) - 0.5) * 1.6
                zz = z + (_h01(k + 31, sgi) - 0.5) * 0.5
            ring.append((SINK_X + rr * math.cos(th), SINK_Y + rr * math.sin(th), zz))
        rings.append(ring)
    nb = len(rings) - 1
    for k in range(nb):
        outer, inner = rings[k], rings[k + 1]
        faces = [[sgi, (sgi + 1) % segs, segs + (sgi + 1) % segs, segs + sgi]
                 for sgi in range(segs)]          # outer→inner: faces up/in
        t = k / float(nb - 1)
        base = (0.40, 0.37, 0.32) if k % 2 == 0 else (0.50, 0.47, 0.40)
        col = tuple(base[c] * (1.0 - 0.80 * t) + 0.02 for c in range(3)) + (1.0,)
        _fm(f"Sinkhole_Band_{k}", outer + inner, faces, col)
    inner = rings[-1]
    _fm("Sinkhole_Floor", [(SINK_X, SINK_Y, -22.3)] + inner,
        [[0, 1 + sgi, 1 + (sgi + 1) % segs] for sgi in range(segs)],
        (0.05, 0.05, 0.06, 1.0))
    # The apron: flat ground over the 6 m grid's dip just outside the lip
    ap_out = [(SINK_X + 44.0 * math.cos(2.0 * math.pi * sgi / segs),
               SINK_Y + 44.0 * math.sin(2.0 * math.pi * sgi / segs), 0.02) for sgi in range(segs)]
    ap_in = [(x, y, 0.02) for (x, y, _z) in rings[0]]
    _fm("Sinkhole_Apron", ap_out + ap_in,
        [[sgi, (sgi + 1) % segs, segs + (sgi + 1) % segs, segs + sgi] for sgi in range(segs)],
        (0.47, 0.44, 0.38, 1.0))
    # Broken pavement sliding in over the edge (outer end up on the apron)
    conc = (0.52, 0.50, 0.46, 1.0)
    for di, th in enumerate((-2.45, -2.02, -1.62, -1.22, -0.80, -0.42, 0.90, 2.30)):
        _mrb(f"Sinkhole_Slab_{di}", (SINK_X + 34.6 * math.cos(th), SINK_Y + 34.6 * math.sin(th), -0.55),
             (3.2, 2.2, 0.24), conc if di % 2 else (0.44, 0.42, 0.38, 1.0), yaw=th, pitch=-0.42)
    # The fence the town gave up on — r 42.5, the cameras' side
    post_col = (0.46, 0.46, 0.44, 1.0)
    ths = [-2.30 + 0.15 * i for i in range(11)]
    pts = [(SINK_X + 42.5 * math.cos(t), SINK_Y + 42.5 * math.sin(t)) for t in ths]
    for pi_, (px, py) in enumerate(pts):
        _mc(f"Sinkhole_Fence_Post_{pi_}", (px, py, 0.92), 0.03, 1.80, post_col, segments=6)
    for wi in range(len(pts) - 1):
        if wi in (3, 7):
            continue                       # cut sections — people go through
        (ax, ay), (bx, by) = pts[wi], pts[wi + 1]
        ln = math.hypot(bx - ax, by - ay) - 0.07
        yaw = math.atan2(by - ay, bx - ax)
        for zi, wz in enumerate((0.45, 1.05, 1.70)):
            _mrb(f"Sinkhole_Fence_Wire_{wi}_{zi}", ((ax + bx) / 2.0, (ay + by) / 2.0, wz),
                 (ln, 0.012, 0.012), post_col, yaw=yaw)
    sx_, sy_ = pts[5]
    _mb("Sinkhole_Sign", (sx_, sy_ - 0.05, 1.30), (0.62, 0.03, 0.44), (0.88, 0.86, 0.80, 1.0))
    _mb("Sinkhole_Sign_Band", (sx_, sy_ - 0.0675, 1.43), (0.62, 0.005, 0.12), (0.72, 0.18, 0.14, 1.0))


def build_haberdashery_2026_10():
    """THE HABERDASHERY (2026-10-04) — "a relatively smooth section of
    wall inside the gutted shell of what might have been a haberdashery
    — or maybe the small library". Draft 1 had the wall alone: a grey
    slab with two pale rectangles, seen from a field. Now the wall is the
    east wall of a gutted shop: a checker floor with tiles gone, a north
    wall broken down to knee height where the I-beam crosses it, a south
    wall with an empty window and a doorway "that opened onto nothing",
    the west wall fallen into a heap (the camera stands in the gap); the
    shop's leavings (the display counter, a hat block, spools, a crushed
    hat, the fallen hat stand); and the WRITING: Hermit's three chalk
    verses (the third her own), the Star's charcoal verses, older
    washed-out chalk, the chip with the receipt to the right of the
    chalk. Joanna's place — the concrete block she sits on — carries her
    satchel, flashlight, chalk nubs, charcoal, the stolen lipstick.

    DRAFT 3 (2026-10-19, the vol 5 contact sheet: "too dark", 5 uses).
    The writing is the verses themselves (Label3Ds in graustark.tscn, word
    for word: the Hermit's three in chalk, the Star's four in charcoal from
    the Star's night on); the floor is a worn checker laid flush on a mortar
    bed with plaster dust drifted over it and the chalk dust at the wall's
    foot; the flashlight on the block is aimed at the verses — the practical
    the Hermit's frame is lit by, with a moon key raking the wall (the
    Star: the moon alone; Judgement's morning: a twin preset at dawn).
    Draft 4 targets: the Star's "moon-shard impaled in the sky" (no moon in
    any Graustark sky yet); the wall's own surface (smooth plaster patches
    on the concrete, a stain bloom — it is one flat grey); the shop sign;
    a second setup down the wall's length so the charcoal and the chalk
    can be framed together with the I-beam overhead."""
    from _props.geometry import make_box as _mb, make_cyl as _mc, make_rot_box as _mrb
    brick = (0.48, 0.36, 0.29, 1.0)
    brick_dk = (0.40, 0.30, 0.24, 1.0)
    # (2026-10-19, contact sheet) the checker read as a game board: a
    # 0.62 / 0.34 pair of loose 2 cm plates over the dirt, every gap a
    # black void the post's edge pass outlined. Now a worn, dusty pair a
    # step apart, laid flush on the shop's mortar bed — a lost tile shows
    # mortar, not a hole.
    tile_a, tile_b = (0.54, 0.52, 0.47, 1.0), (0.41, 0.36, 0.32, 1.0)
    FT = 0.02                                   # tile top
    _mb("Haberdash_Subfloor", (40.225, -374.05, 0.006), (7.25, 7.80, 0.012), (0.37, 0.35, 0.32, 1.0))
    # ── the checker floor, tiles missing ──
    skip_fp = [(40.25, 40.75, -375.25, -374.75)]     # the I-beam's south pier
    for i in range(12):
        for j in range(13):
            x0, y0 = 36.6 + i * 0.6, -377.95 + j * 0.6
            x1, y1 = x0 + 0.6, y0 + 0.6
            if any(x0 < b and x1 > a and y0 < d and y1 > c for (a, b, c, d) in skip_fp):
                continue
            gone = _h01(i * 3 + 1, j * 7 + 2)
            if gone < (0.40 if i < 2 else 0.16):
                continue
            _mb(f"Haberdash_Tile_{i}_{j}", (x0 + 0.3, y0 + 0.3, FT - 0.004), (0.592, 0.592, 0.008),
                tile_a if (i + j) % 2 == 0 else tile_b)
    # plaster dust drifted over the tiles, and the chalk dust at the wall's
    # foot under the verses (she "sucked chalk dust from her fingertip")
    dust = (0.58, 0.56, 0.52, 1.0)
    for di, (dx_, dy_, w_, d_) in enumerate(((37.9, -376.6, 1.5, 0.9), (39.4, -371.3, 1.2, 1.1),
                                             (42.9, -372.6, 1.4, 0.8), (38.6, -374.2, 0.8, 0.6))):
        _mb(f"Haberdash_Dust_{di}", (dx_, dy_, FT + 0.0015), (w_, d_, 0.003), dust)
    _mb("Haberdash_Dust_Wall_Foot", (43.62, -374.55, FT + 0.0015), (0.42, 2.2, 0.003), (0.74, 0.73, 0.70, 1.0))
    # the film of rubbed chalk on the wall where she writes — the chalk
    # insert's subject for the audits, which cannot see the Label3D verses.
    # The wall's own grey: a shade paler read as a pale rectangle behind
    # the writing (the draft-1 look) once the post had posterised it.
    _mb("Chalk_Haze_Wall", (43.8485, -374.50, 1.65), (0.003, 1.80, 1.80), (0.55, 0.54, 0.52, 1.0))
    for pi_, (px, py, ps) in enumerate(((43.55, -373.2, 0.10), (43.30, -375.9, 0.14), (43.70, -376.6, 0.08),
                                        (43.45, -371.8, 0.12))):
        _mrb(f"Haberdash_Plaster_Chip_{pi_}", (px, py, FT + ps * 0.15), (ps, ps * 0.7, ps * 0.3),
             (0.60, 0.59, 0.56, 1.0), yaw=px * 1.7)
    # ── north wall: broken low where the beam crosses, tall at the corner ──
    for wi_, (xa, xb, h) in enumerate(((36.9, 39.2, 0.90), (39.2, 41.6, 1.25), (41.6, 43.85, 3.10))):
        _mb(f"Haberdash_Wall_N_{wi_}", ((xa + xb) / 2.0, -369.9, h / 2.0), (xb - xa, 0.30, h),
            brick if wi_ != 1 else brick_dk)
    # ── south wall: stub, an empty window, the doorway onto nothing ──
    ys = -378.15
    _mb("Haberdash_Wall_S_Stub", (37.5, ys, 0.55), (1.0, 0.30, 1.10), brick_dk)
    _mb("Haberdash_Wall_S_0_Pier_W", (38.3, ys, 1.35), (0.6, 0.30, 2.70), brick)
    _mb("Haberdash_Wall_S_0_Spandrel", (39.1, ys, 0.50), (1.0, 0.30, 1.00), brick)
    _mb("Haberdash_Wall_S_0_Lintel", (39.1, ys, 2.45), (1.0, 0.30, 0.50), brick)
    _mb("Haberdash_Wall_S_0_Pier_E", (39.9, ys, 1.35), (0.6, 0.30, 2.70), brick)
    for jx in (40.26, 41.34):
        _mb(f"Haberdash_Doorway_Jamb_{jx:.2f}", (jx, ys, 1.10), (0.12, 0.30, 2.20), brick_dk)
    _mb("Haberdash_Doorway_Lintel", (40.80, ys, 2.325), (1.20, 0.30, 0.25), brick_dk)
    _mb("Haberdash_Wall_S_2", (42.625, ys, 1.70), (2.45, 0.30, 3.40), brick)
    # ── the west wall, fallen into a heap ──
    for hi_, (hx, hy, sx_, sy_, sz_, yaw, rl) in enumerate((
            (36.3, -376.4, 1.3, 0.9, 0.55, 0.3, 0.10), (36.6, -374.6, 1.0, 1.4, 0.45, -0.2, 0.0),
            (36.2, -372.9, 1.5, 0.8, 0.70, 0.5, -0.12), (36.8, -371.3, 0.8, 0.7, 0.35, 0.1, 0.0))):
        _mrb(f"Haberdash_Heap_{hi_}", (hx, hy, sz_ / 2.0), (sx_, sy_, sz_), brick_dk if hi_ % 2 else brick,
             yaw=yaw, roll=rl)
    # ── the shop's leavings ──
    wood = (0.40, 0.30, 0.22, 1.0)
    _mb("Haberdash_Counter", (42.6, -377.60, FT + 0.475), (1.6, 0.55, 0.95), wood)
    _mb("Haberdash_Counter_Glass", (42.95, -377.60, FT + 0.955), (0.80, 0.50, 0.01), (0.74, 0.80, 0.80, 0.30))
    _mc("Haberdash_HatBlock", (42.15, -377.60, FT + 0.95 + 0.11), 0.10, 0.22, (0.62, 0.50, 0.36, 1.0), segments=10)
    for spi, (spx, spy) in enumerate(((39.0, -374.2), (39.6, -373.1), (41.9, -372.6), (38.3, -376.0), (42.8, -376.4))):
        _mc(f"Haberdash_Spool_{spi}", (spx, spy, FT + 0.025), 0.025, 0.045,
            ((0.62, 0.20, 0.20, 1.0), (0.22, 0.30, 0.52, 1.0), (0.76, 0.70, 0.40, 1.0))[spi % 3],
            axis='X', segments=8)
    _mc("Haberdash_HatStand_Pole", (38.7, -373.4, FT + 0.02), 0.02, 1.6, wood, axis='Y', segments=6)
    _mc("Haberdash_HatStand_Foot", (38.7, -374.35, FT + 0.015), 0.16, 0.03, wood, segments=10)
    _mc("Haberdash_Hat_Brim", (39.5, -376.9, FT + 0.0075), 0.17, 0.015, (0.20, 0.18, 0.16, 1.0), segments=12)
    _mc("Haberdash_Hat_Crown", (39.5, -376.9, FT + 0.015 + 0.04), 0.10, 0.08, (0.22, 0.20, 0.18, 1.0), segments=10)
    for di, (dx_, dy_, w_, d_, t_) in enumerate(((38.2, -372.0, 1.4, 0.9, 0.12), (42.6, -371.4, 0.8, 1.1, 0.10))):
        _mb(f"Haberdash_Debris_{di}", (dx_, dy_, FT + t_ / 2.0), (w_, d_, t_), (0.50, 0.48, 0.44, 1.0))
    # ── Joanna's place: the block, and what her pockets yield ──
    bt = FT + 0.45                                    # Sitting_Block top
    _mb("Joanna_Satchel", (41.40, -375.89, FT + 0.125), (0.32, 0.12, 0.25), (0.34, 0.33, 0.24, 1.0))
    # The flashlight lies on the block aimed at the verses ("by the failing
    # light of the flashlight") — the practical behind the Hermit's
    # Flashlight_Beam spot (graustark.tscn): yaw 30° north of east, its
    # lens propped a few degrees up on a chalk nub.
    _mrb("Joanna_Flashlight", (41.28, -376.17, bt + 0.024), (0.17, 0.04, 0.04), (0.22, 0.22, 0.24, 1.0),
         yaw=math.radians(30.0), pitch=math.radians(-6.0))
    _mrb("Joanna_Flashlight_Lens", (41.358, -376.125, bt + 0.033), (0.006, 0.042, 0.042), (0.96, 0.88, 0.66, 1.0),
         yaw=math.radians(30.0), pitch=math.radians(-6.0))
    for ci_, (ox, oy) in enumerate(((0.10, -0.12), (0.18, -0.05), (0.24, -0.16))):
        _mb(f"Joanna_Chalk_Nub_{ci_}", (41.40 + ox, -376.30 + oy, bt + 0.006), (0.012, 0.032, 0.012),
            (0.88, 0.87, 0.82, 1.0))
    # (pass 465) "She set the charcoal down": a stick, a broken stub and the
    # smudge it leaves on the block — it was a 2 cm black nub lost among the
    # chalk in the close-up
    _mb("Joanna_Charcoal_Smudge", (41.63, -376.43, bt + 0.004), (0.10, 0.17, 0.008), (0.26, 0.26, 0.27, 1.0))
    _mb("Joanna_Charcoal", (41.62, -376.42, bt + 0.017), (0.022, 0.115, 0.018), (0.07, 0.07, 0.07, 1.0))
    _mb("Joanna_Charcoal_Stub", (41.665, -376.36, bt + 0.016), (0.020, 0.036, 0.016), (0.07, 0.07, 0.07, 1.0))
    _mc("Joanna_Lipstick", (41.30, -376.12, bt + 0.009), 0.009, 0.05, (0.62, 0.12, 0.18, 1.0), axis='X', segments=8)
    _mc("Chalk_Tin", (43.60, -374.30, FT + 0.04), 0.06, 0.08, (0.50, 0.48, 0.46, 1.0), segments=10)
    # Her animals (2026-10-05): "The cat, sensing the shift, stopped
    # cleaning its paw. The dog raised its head." Rumpus lies by her
    # block, head up; the cat sits at the foot of the written wall.
    from _props.creatures import make_dog as _dog, make_cat as _cat
    _dog("Rumpus_Wall", 42.35, -376.40, FT, heading='-Y', pose='lying', one_eyed=True)
    _cat("Joanna_Cat", 43.35, -375.00, FT, heading='-X', pose='sitting')
    # ── THE WRITING (2026-10-19) is the verses themselves now: Label3Ds in
    # graustark.tscn (Verse_Hermit_* in chalk, Verse_Star_* in charcoal,
    # the Star's only from that night on), lit by the moon and her
    # flashlight. The word-stroke dashes they replace read as Morse code
    # at every distance and smeared in the post; no geometry stands in.


def _wall_run(prefix, axis, fixed, a0, a1, z0, z1, thick, openings, col):
    """A wall from z0 to z1 with openings [(centre_along, sill_above_z0,
    width, height)] cut as piers / spandrels / lintels (make_wall_with_
    openings, but standing on a raised floor)."""
    from _props.geometry import make_box as _mb

    def seg(nm, b0, b1, c0, c1):
        if b1 - b0 <= 0.005 or c1 - c0 <= 0.005:
            return
        mid, ln, zc, hh = (b0 + b1) / 2.0, b1 - b0, (c0 + c1) / 2.0, c1 - c0
        if axis == 'X':
            _mb(nm, (mid, fixed, zc), (ln, thick, hh), col)
        else:
            _mb(nm, (fixed, mid, zc), (thick, ln, hh), col)
    cur = a0
    cuts = sorted(openings)
    for i, (oc, sill, ow, oh) in enumerate(cuts):
        b0, b1 = oc - ow / 2.0, oc + ow / 2.0
        seg(f"{prefix}_Pier_{i}", cur, b0, z0, z1)
        seg(f"{prefix}_Spandrel_{i}", b0, b1, z0, z0 + sill)
        seg(f"{prefix}_Lintel_{i}", b0, b1, z0 + sill + oh, z1)
        cur = b1
    seg(f"{prefix}_Pier_{len(cuts)}", cur, a1, z0, z1)


def _window_set(prefix, axis, fixed, centre, z_sill, w, h, depth):
    """Frame (sill, head, jambs, muntin) + a glass pane in an opening."""
    from _props.geometry import make_box as _mb
    fr = (0.84, 0.82, 0.74, 1.0)
    bw = 0.05
    def box(nm, along, z, la, lz, d=depth):
        if axis == 'Y':
            _mb(nm, (fixed, along, z), (d, la, lz), fr)
        else:
            _mb(nm, (along, fixed, z), (la, d, lz), fr)
    box(f"{prefix}_Frame_Sill", centre, z_sill + bw / 2.0, w, bw)
    box(f"{prefix}_Frame_Head", centre, z_sill + h - bw / 2.0, w, bw)
    for sgn in (-1, 1):
        box(f"{prefix}_Frame_Jamb_{'L' if sgn < 0 else 'R'}", centre + sgn * (w / 2.0 - bw / 2.0),
            z_sill + h / 2.0, bw, h - 2 * bw)
    box(f"{prefix}_Frame_Muntin", centre, z_sill + h / 2.0, 0.035, h - 2 * bw, d=0.04)
    glass = (0.78, 0.84, 0.86, 0.25)
    if axis == 'Y':
        _mb(f"{prefix}_Pane", (fixed, centre, z_sill + h / 2.0), (0.008, w - 2 * bw, h - 2 * bw), glass)
    else:
        _mb(f"{prefix}_Pane", (centre, fixed, z_sill + h / 2.0), (w - 2 * bw, 0.008, h - 2 * bw), glass)


def _crate_shelf(prefix, x_back, y, z0, w=0.45, d=0.32, h=0.35, col=(0.56, 0.44, 0.30, 1.0), seed=0):
    """An open fruit crate on its side against a west wall (opening +x),
    books standing in it."""
    from _props.geometry import make_box as _mb
    t = 0.018
    xc = x_back + d / 2.0
    _mb(f"{prefix}_Back", (x_back + t / 2.0, y, z0 + h / 2.0), (t, w, h), col)
    _mb(f"{prefix}_Bottom", (xc + t / 2.0, y, z0 + t / 2.0), (d - t, w, t), col)
    _mb(f"{prefix}_Top", (xc + t / 2.0, y, z0 + h - t / 2.0), (d - t, w, t), col)
    for sgn in (-1, 1):
        _mb(f"{prefix}_Side_{'S' if sgn < 0 else 'N'}", (xc + t / 2.0, y + sgn * (w / 2.0 - t / 2.0), z0 + h / 2.0 ),
            (d - t, t, h - 2 * t), col)
    yy = y - w / 2.0 + t + 0.01
    bi = 0
    pal = ((0.46, 0.18, 0.16), (0.20, 0.28, 0.40), (0.66, 0.60, 0.44), (0.24, 0.34, 0.24), (0.52, 0.40, 0.22))
    while True:
        bw = 0.025 + 0.03 * _h01(seed, bi)
        if yy + bw > y + w / 2.0 - t - 0.01:
            break
        bh = (h - 2 * t) * (0.62 + 0.30 * _h01(seed + 5, bi))
        bd = 0.15 + 0.07 * _h01(seed + 9, bi)
        _mb(f"{prefix}_Book_{bi}", (x_back + t + bd / 2.0, yy + bw / 2.0, z0 + t + bh / 2.0),
            (bd, bw, bh), pal[bi % 5] + (1.0,))
        yy += bw + 0.004
        bi += 1


def build_shotgun_house_2026_10():
    """JOANNA'S PATCHED SHOTGUN HOUSE (2026-10-04) — "the back half of
    what had been a small shotgun house, the front half of which had
    folded into the void in 2021 and which Joanna had patched, with
    Philip Roberts's help one weekend, into something almost
    weatherproof." Draft 1 was the lighthouse keeper's 4x4 stucco box on
    a pile platform over open water, and her desk stood outside on the
    deck.

    The back half, raised on brick piers: clapboard gone grey-green, a
    tin gable roof with a new sheet and a blue tarp where it was
    patched, the torn north end closed with three mismatched plywood
    panels under the tarp, floor joists still jutting where the front
    rooms were. The back door (south) with two steps, the flagstone path
    she laid herself, a salvaged picket fence and the gate the man in
    the charcoal suit paused at; her herb patch, newly planted; the
    clothesline; the rain barrel; Rumpus asleep in the sun.

    Inside (the Hermit's and the Star's closing scenes): her desk — a
    door on two stacks of bricks — under the east window with the
    candle, letter, envelope, pen, notebook and the failing flashlight;
    her poems pinned round the window; the mattress on a pallet against
    the plywood wall; a crate bookshelf; the candle niche beside the
    door; her old D'Ambrosio's apron on a hook; the crow's gifts on the
    west sill — the key that fits no lock, two bottle caps, a button.

    Draft N+1: the porch-light question (none — the candle is the only
    light, keep it that way); a cat; the crow on the patched roof
    (ch9/ch21 — the beam crow is the one bird for now); curtains."""
    from _props.geometry import (make_box as _mb, make_cyl as _mc, make_rot_box as _mrb,
                                 make_gable as _mg, make_blob as _mbl, make_taper_cyl as _mtc)
    X0, X1, Y0, Y1 = 50.6, 54.4, -383.5, -377.0
    F, H, T = 0.78, 2.9, 0.12
    WT = F + H
    siding = (0.60, 0.65, 0.60, 1.0)
    skin = (0.72, 0.66, 0.54, 1.0)
    brick = (0.50, 0.32, 0.26, 1.0)
    # ── on brick piers ──
    for pi_, px in enumerate((50.85, 52.5, 54.15)):
        for pj, py in enumerate((-383.25, -380.25, -377.25)):
            _mb(f"Shotgun_Foundation_Pier_{pi_}{pj}", (px, py, 0.35), (0.35, 0.35, 0.70), brick)
    _mb("Shotgun_Floor", ((X0 + X1) / 2.0, (Y0 + Y1) / 2.0, F - 0.04), (X1 - X0, Y1 - Y0, 0.08),
        (0.46, 0.36, 0.26, 1.0))
    # ── walls (exterior) + interior panels, the same openings ──
    win_w = (-381.2, 0.95, 0.85, 1.25)
    win_e = (-380.5, 0.95, 0.95, 1.25)
    door = (51.55, 0.0, 0.92, 2.08)
    win_s = (53.45, 0.95, 0.80, 1.25)
    _wall_run("Shotgun_Wall_W", 'Y', X0 + T / 2.0, Y0, Y1, F, WT, T, [win_w], siding)
    _wall_run("Shotgun_Wall_E", 'Y', X1 - T / 2.0, Y0, Y1, F, WT, T, [win_e], siding)
    _wall_run("Shotgun_Wall_S", 'X', Y0 + T / 2.0, X0 + T, X1 - T, F, WT, T, [door, win_s], siding)
    PS = 0.012
    _wall_run("Shotgun_Panel_W", 'Y', X0 + T + PS / 2.0, Y0 + T, Y1 - T, F, WT - 0.06, PS, [win_w], skin)
    _wall_run("Shotgun_Panel_E", 'Y', X1 - T - PS / 2.0, Y0 + T, Y1 - T, F, WT - 0.06, PS, [win_e], skin)
    _wall_run("Shotgun_Panel_S", 'X', Y0 + T + PS / 2.0, X0 + T + PS, X1 - T - PS, F, WT - 0.06, PS,
              [door, win_s], skin)
    # the torn north end: three mismatched plywood panels, battens, tarp
    for pi_, (xa, xb, col) in enumerate(((X0 + T, 51.90, (0.66, 0.54, 0.36, 1.0)),
                                         (51.90, 53.10, (0.58, 0.50, 0.40, 1.0)),
                                         (53.10, X1 - T, (0.70, 0.60, 0.42, 1.0)))):
        # (named for the cue word: "insert cottage" frames the patch)
        _mb(f"Shotgun_Cottage_Wall_N_Ply_{pi_}", ((xa + xb) / 2.0, Y1 - T / 2.0, F + H / 2.0), (xb - xa, T, H), col)
    for bi, bx in enumerate((51.90, 53.10)):
        _mb(f"Shotgun_Wall_N_Batten_{bi}", (bx, Y1 + 0.01, F + (H - 0.9) / 2.0), (0.06, 0.02, H - 0.9),
            (0.52, 0.44, 0.34, 1.0))
    _mb("Shotgun_Wall_N_Tarp", (52.5, Y1 + 0.005, WT - 0.45), (X1 - X0 - 0.10, 0.01, 0.90),
        (0.22, 0.36, 0.58, 1.0))
    # torn stubs of the side walls + the floor joists where the front rooms were
    for sgn, wx in ((-1, X0 + T / 2.0), (1, X1 - T / 2.0)):
        _mb(f"Shotgun_Wall_{'W' if sgn < 0 else 'E'}_Torn", (wx, Y1 + 0.25, F + 0.65), (T, 0.50, 1.30), siding)
    for ji, jx in enumerate((51.15, 51.85, 52.55, 53.25, 53.95)):
        ln = 0.45 + 0.5 * _h01(ji, 5)
        _mb(f"Shotgun_Joist_{ji}", (jx, Y1 + ln / 2.0, F - 0.14), (0.05, ln, 0.20), (0.40, 0.32, 0.24, 1.0))
    _mb("Shotgun_Ceiling", ((X0 + X1) / 2.0, (Y0 + Y1) / 2.0, WT - 0.03), (X1 - X0 - 2 * T, Y1 - Y0 - 2 * T, 0.06),
        (0.80, 0.76, 0.66, 1.0))
    # ── gable + tin roof, patched ──
    _mg("Shotgun_Gable", ((X0 + X1) / 2.0, (Y0 + Y1) / 2.0, WT + 0.70), (X1 - X0, Y1 - Y0, 1.40), siding,
        ridge_axis='Y')
    a = math.atan2(1.40, (X1 - X0) / 2.0)
    run = (X1 - X0) / 2.0 + 0.35
    slope = run / math.cos(a)
    ridge_z = WT + 1.40
    tin = (0.50, 0.42, 0.36, 1.0)
    for sgn in (-1, 1):
        cxr = 52.5 + sgn * run / 2.0 + sgn * math.sin(a) * 0.035
        czr = ridge_z - (run / 2.0) * math.tan(a) + math.cos(a) * 0.035
        _mrb(f"Shotgun_Roof_{'W' if sgn < 0 else 'E'}", (cxr, (Y0 + Y1) / 2.0, czr),
             (slope, Y1 - Y0 + 0.60, 0.05), tin, pitch=sgn * a)
    _mb("Shotgun_Roof_Ridge", (52.5, (Y0 + Y1) / 2.0, ridge_z + 0.07), (0.24, Y1 - Y0 + 0.60, 0.06),
        (0.42, 0.36, 0.30, 1.0))
    # "The crow settled on the patched roof above the door" (Hermit) /
    # "The crow sits on the patched roof of the shotgun house" (World) —
    # on the ridge over the back door (2026-10-05). The beam crow at the
    # wall is never in the same frame: the haberdashery's south wall
    # hides the beam from every cottage camera.
    from _props.creatures import make_crow as _crow_roof
    _crow_roof("Roof_Crow", 52.5, Y0 + 0.25, ridge_z + 0.10, facing=1.0)

    def on_slope(sgn, d, off):
        return (52.5 + sgn * (d * math.cos(a) + math.sin(a) * off), ridge_z - d * math.sin(a) + math.cos(a) * off)
    px_, pz_ = on_slope(1, 1.25, 0.075)
    _mrb("Shotgun_Roof_Patch_Tin", (px_, -378.3, pz_), (1.5, 2.2, 0.025), (0.70, 0.72, 0.72, 1.0), pitch=a)
    px_, pz_ = on_slope(-1, 1.05, 0.070)
    _mrb("Shotgun_Roof_Patch_Tarp", (px_, -377.75, pz_), (2.0, 1.6, 0.02), (0.22, 0.36, 0.58, 1.0), pitch=-a)
    # ── windows ──
    _window_set("Shotgun_Win_W", 'Y', X0 + T / 2.0, win_w[0], F + win_w[1], win_w[2], win_w[3], T)
    _window_set("Shotgun_Win_E", 'Y', X1 - T / 2.0, win_e[0], F + win_e[1], win_e[2], win_e[3], T)
    _window_set("Shotgun_Win_S", 'X', Y0 + T / 2.0, win_s[0], F + win_s[1], win_s[2], win_s[3], T)
    _mb("Shotgun_Win_W_Board", (X0 - 0.015, win_w[0], F + win_w[1] + 0.40), (0.03, win_w[2] + 0.24, 0.18),
        (0.56, 0.48, 0.36, 1.0))
    # the crow's gifts on the west window's inner sill
    stool_z = F + win_w[1] + 0.05 + 0.015
    _mb("Shotgun_Win_W_Stool", (X0 + T + 0.07, win_w[0], stool_z), (0.14, win_w[2] + 0.06, 0.03), (0.80, 0.78, 0.70, 1.0))
    st = stool_z + 0.015
    _mb("Crow_Gift_Key", (X0 + T + 0.08, win_w[0] - 0.22, st + 0.002), (0.022, 0.055, 0.004), (0.70, 0.62, 0.36, 1.0))
    for ci_, cy_ in enumerate((-381.05, -380.98)):
        _mc(f"Crow_Gift_Cap_{ci_}", (X0 + T + 0.07, cy_, st + 0.003), 0.014, 0.006, (0.74, 0.70, 0.62, 1.0), segments=10)
    _mc("Crow_Gift_Button", (X0 + T + 0.10, win_w[0] + 0.16, st + 0.003), 0.010, 0.005, (0.24, 0.40, 0.70, 1.0), segments=8)
    # ── the back door, open into the room; casing; steps ──
    jw = door[0] - door[2] / 2.0
    _mb("Shotgun_Door_Leaf", (jw + 0.025, Y0 + T + 0.47, F + 1.02), (0.04, 0.88, 2.04), (0.46, 0.38, 0.28, 1.0))
    for jx in (jw - 0.05, door[0] + door[2] / 2.0 + 0.05):
        _mb(f"Shotgun_Door_Casing_{jx:.2f}", (jx, Y0 - 0.0125, F + 1.065), (0.10, 0.025, 2.13), (0.80, 0.78, 0.70, 1.0))
    _mb("Shotgun_Door_Casing_Head", (door[0], Y0 - 0.0125, F + door[3] + 0.06), (door[2] + 0.20, 0.025, 0.12),
        (0.80, 0.78, 0.70, 1.0))
    _mb("Shotgun_Step_Upper", (door[0], Y0 - 0.175, 0.26), (1.10, 0.35, 0.52), (0.46, 0.44, 0.40, 1.0))
    _mb("Shotgun_Step_Lower", (door[0], Y0 - 0.525, 0.13), (1.10, 0.35, 0.26), (0.46, 0.44, 0.40, 1.0))
    # ── inside ──
    pin = X0 + T + PS                                 # west panel face 50.732
    pie = X1 - T - PS                                 # east panel face 54.268
    _mb("Shotgun_Rug", (52.5, -381.0, F + 0.004), (1.30, 2.20, 0.008), (0.54, 0.30, 0.26, 1.0))
    _mb("Shotgun_Bed_Pallet", (51.22, -378.10, F + 0.07), (0.95, 1.95, 0.14), (0.62, 0.52, 0.38, 1.0))
    _mb("Shotgun_Mattress", (51.22, -378.12, F + 0.14 + 0.08), (0.92, 1.90, 0.16), (0.82, 0.80, 0.72, 1.0))
    mt = F + 0.30
    _mb("Shotgun_Quilt", (51.22, -378.62, mt + 0.015), (0.94, 1.30, 0.03), (0.50, 0.40, 0.56, 1.0))
    _mb("Shotgun_Pillow", (51.22, -377.42, mt + 0.06), (0.50, 0.30, 0.12), (0.86, 0.84, 0.78, 1.0))
    for ci_, cyy in enumerate((-380.45, -379.95)):
        for k in range(3):
            _crate_shelf(f"Shotgun_Crate_{ci_}{k}", pin, cyy, F + 0.35 * k, seed=ci_ * 10 + k)
    for ji, jy in enumerate((-380.58, -380.45, -380.30)):
        _mc(f"Shotgun_Herb_Jar_{ji}", (50.92, jy, F + 1.05 + 0.06), 0.04, 0.12, (0.70, 0.74, 0.62, 0.55), segments=10)
    _mb("Shotgun_Niche_Shelf", (52.52, Y0 + T + PS + 0.06, F + 1.25), (0.45, 0.12, 0.025), (0.56, 0.46, 0.34, 1.0))
    _mc("Shotgun_Niche_Candle", (52.42, Y0 + T + PS + 0.06, F + 1.2625 + 0.04), 0.02, 0.08, (0.90, 0.87, 0.78, 1.0), segments=8)
    _mb("Shotgun_Niche_Matches", (52.64, Y0 + T + PS + 0.06, F + 1.2625 + 0.008), (0.05, 0.035, 0.016), (0.70, 0.30, 0.20, 1.0))
    _mc("Shotgun_Apron_Hook", (pin + 0.02, -382.70, F + 1.77), 0.008, 0.04, (0.30, 0.30, 0.30, 1.0), axis='X', segments=6)
    _mb("DAmbrosio_Apron", (pin + 0.01, -382.70, F + 1.45), (0.02, 0.36, 0.60), (0.24, 0.34, 0.30, 1.0))
    _mc("Shotgun_Dog_Bed", (52.25, -382.60, F + 0.05), 0.36, 0.10, (0.52, 0.42, 0.32, 1.0), segments=12)
    _mc("Shotgun_Water_Jug", (53.20, -383.05, F + 0.15), 0.10, 0.30, (0.70, 0.76, 0.78, 0.6), segments=10)
    for pi_, (py, pz) in enumerate(((-381.40, 2.05), (-381.72, 2.30), (-379.60, 2.10), (-379.28, 2.36),
                                    (-380.50, 3.30))):
        _mb(f"Shotgun_Poem_{pi_}", (pie - 0.002, py, F + pz - 0.78), (0.004, 0.21, 0.28),
            (0.92, 0.90, 0.84, 1.0))
    # ── the yard: path, fence, gate, herbs, line, barrel, Rumpus ──
    for fi, (fy, fw, fd, fxj) in enumerate(((-388.05, 0.62, 0.50, -0.06), (-387.30, 0.55, 0.46, 0.05),
                                           (-386.58, 0.60, 0.52, -0.02), (-385.84, 0.52, 0.44, 0.07),
                                           (-385.12, 0.58, 0.48, -0.04), (-384.47, 0.56, 0.40, 0.02))):
        _mb(f"Flagstone_{fi}", (door[0] + fxj, fy, 0.015), (fw, fd, 0.03), (0.58, 0.56, 0.50, 1.0))
    fy0 = -388.40
    fence_w = (0.84, 0.82, 0.76, 1.0)
    posts = (45.0, 46.9, 48.8, 50.95, 52.15, 54.10, 56.0, 57.6)
    for px in posts:
        _mb(f"Yard_Fence_Post_{px:.2f}", (px, fy0, 0.575), (0.09, 0.09, 1.15), (0.50, 0.42, 0.32, 1.0))
    for a_, b_ in zip(posts, posts[1:]):
        if (a_, b_) == (50.95, 52.15):
            continue                                  # the gate
        if a_ >= 54.10:                               # wire section
            for zi, wz in enumerate((0.45, 0.90)):
                _mb(f"Yard_Fence_Wire_{a_:.1f}_{zi}", ((a_ + b_) / 2.0, fy0, wz), (b_ - a_ - 0.09, 0.008, 0.008),
                    (0.40, 0.40, 0.40, 1.0))
            continue
        for zi, rz in enumerate((0.30, 0.85)):
            _mb(f"Yard_Fence_Rail_{a_:.1f}_{zi}", ((a_ + b_) / 2.0, fy0, rz), (b_ - a_ - 0.09, 0.05, 0.07), fence_w)
        xx, k = a_ + 0.12, 0
        while xx < b_ - 0.10:
            k += 1
            if _h01(xx, 3) > 0.12:
                _mb(f"Yard_Fence_Picket_{a_:.1f}_{k}", (xx, fy0 - 0.035, 0.53), (0.07, 0.02, 1.0),
                    (fence_w, (0.78, 0.74, 0.62, 1.0), (0.70, 0.72, 0.70, 1.0))[int(_h01(k, xx) * 3) % 3])
            xx += 0.14
    for py in (-386.5, -384.5, -382.5, -380.5, -378.5, -377.0):
        _mb(f"Yard_Fence_E_Post_{py:.1f}", (57.6, py, 0.575), (0.09, 0.09, 1.15), (0.50, 0.42, 0.32, 1.0))
    eps = (fy0, -386.5, -384.5, -382.5, -380.5, -378.5, -377.0)
    for a_, b_ in zip(eps, eps[1:]):
        for zi, wz in enumerate((0.45, 0.90)):
            _mb(f"Yard_Fence_E_Wire_{a_:.1f}_{zi}", (57.6, (a_ + b_) / 2.0, wz), (0.008, b_ - a_ - 0.09, 0.008),
                (0.40, 0.40, 0.40, 1.0))
    # the gate leaf, swung in
    gx = 52.15 - 0.045 - 0.025
    for si in range(6):
        _mb(f"Yard_Gate_Leaf_Slat_{si}", (gx, fy0 + 0.045 + 0.08 + si * 0.15, 0.55), (0.02, 0.10, 0.90), fence_w)
    for zi, rz in enumerate((0.28, 0.82)):
        _mb(f"Yard_Gate_Leaf_Rail_{zi}", (gx - 0.02, fy0 + 0.045 + 0.46, rz), (0.02, 0.92, 0.07), fence_w)
    # the herb patch, newly planted
    hb = (55.0, 56.8, -382.6, -378.6)
    bed_w = (0.46, 0.36, 0.26, 1.0)
    _mb("Herb_Bed_Board_S", ((hb[0] + hb[1]) / 2.0, hb[2] + 0.02, 0.10), (hb[1] - hb[0], 0.04, 0.20), bed_w)
    _mb("Herb_Bed_Board_N", ((hb[0] + hb[1]) / 2.0, hb[3] - 0.02, 0.10), (hb[1] - hb[0], 0.04, 0.20), bed_w)
    _mb("Herb_Bed_Board_W", (hb[0] + 0.02, (hb[2] + hb[3]) / 2.0, 0.10), (0.04, hb[3] - hb[2] - 0.08, 0.20), bed_w)
    _mb("Herb_Bed_Board_E", (hb[1] - 0.02, (hb[2] + hb[3]) / 2.0, 0.10), (0.04, hb[3] - hb[2] - 0.08, 0.20), bed_w)
    _mb("Herb_Bed_Soil", ((hb[0] + hb[1]) / 2.0, (hb[2] + hb[3]) / 2.0, 0.08), (hb[1] - hb[0] - 0.08, hb[3] - hb[2] - 0.08, 0.16),
        (0.26, 0.20, 0.15, 1.0))
    greens = ((0.30, 0.48, 0.26, 1.0), (0.42, 0.52, 0.36, 1.0), (0.24, 0.40, 0.22, 1.0), (0.50, 0.56, 0.44, 1.0))
    for hi in range(8):
        hx, hy = 55.35 + (hi % 2) * 0.9, -382.15 + (hi // 2) * 0.62
        r_ = 0.13 + 0.07 * _h01(hi, 2)
        _mbl(f"Herb_{hi}", (hx, hy, 0.16 + r_ * 0.7), r_, greens[hi % 4], noise=0.30, seed=hi, squash=0.75)
    for si in range(5):
        _mtc(f"Herb_Seedling_{si}", (55.9, -379.40 + si * 0.14, 0.16 + 0.04), 0.02, 0.004, 0.08, (0.40, 0.60, 0.30, 1.0), segments=5)
    _mb("Herb_Seed_Packet", (56.35, -379.10, 0.16 + 0.002), (0.07, 0.11, 0.004), (0.86, 0.66, 0.30, 1.0))
    _mrb("Herb_Trowel", (55.62, -379.20, 0.16 + 0.06), (0.06, 0.02, 0.20), (0.50, 0.50, 0.52, 1.0), roll=0.3)
    _mc("Herb_Watering_Can", (57.05, -381.4, 0.14), 0.12, 0.28, (0.44, 0.52, 0.50, 1.0), segments=10)
    _mrb("Herb_Watering_Can_Spout", (57.05, -381.62, 0.20), (0.03, 0.22, 0.03), (0.44, 0.52, 0.50, 1.0), roll=0.6)
    # the clothesline, the rain barrel
    _mc("Yard_Line_Post", (57.0, -385.6, 1.0), 0.05, 2.0, (0.46, 0.38, 0.30, 1.0), segments=8)
    lx0, ly0, lx1, ly1 = 57.0, -385.6, X1 + 0.01, -382.6
    lyaw = math.atan2(ly1 - ly0, lx1 - lx0)
    lln = math.hypot(lx1 - lx0, ly1 - ly0)
    _mrb("Yard_Line", ((lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, 1.95), (lln - 0.10, 0.008, 0.008), (0.80, 0.78, 0.72, 1.0), yaw=lyaw)
    for ci_, (f_, w_, h_, col) in enumerate(((0.35, 0.50, 0.55, (0.58, 0.62, 0.70, 1.0)), (0.62, 0.40, 0.60, (0.82, 0.74, 0.56, 1.0)))):
        cx_, cy_ = lx0 + (lx1 - lx0) * f_, ly0 + (ly1 - ly0) * f_
        _mrb(f"Yard_Line_Cloth_{ci_}", (cx_, cy_, 1.95 - 0.004 - h_ / 2.0), (w_, 0.015, h_), col, yaw=lyaw)
    _mc("Yard_Rain_Barrel", (X1 + 0.36, Y0 + 0.36, 0.45), 0.30, 0.90, (0.34, 0.30, 0.26, 1.0), segments=12)
    # Rumpus, asleep in the sun by the steps — "Her dog, the one-eyed one,
    # sleeps twitching in a sunbeam" (the creature kit's dog, 2026-10-05)
    from _props.creatures import make_dog as _dog
    _dog("Rumpus_Yard", 52.60, -384.75, 0.0, heading='-X', pose='curled', one_eyed=True)


def build_minstral_wreck_2026_10():
    """THE MINSTRAL'S GREEN, draft 2 (2026-10-04) — "where the Minstral's
    Green steamship rusts quiet like a beached metal whale dreaming of
    deeper waters". Draft 1: a green box, a box deckhouse, a stack
    INSIDE the deckhouse, a solid paddlebox and a disc — on dry flat
    ground, with no river anywhere (the riverfront's river was buried).

    Now: a shaped hull (stern, tapered bow) beached on the slough's bank,
    its starboard side over the water with a waterline stain and rust
    weeping from the scuppers; a weathered deck aft; the deckhouse with
    its windows (one boarded, one still glazed) and its doorway; a
    pilothouse; two stacks abreast, one broken; the broken paddlebox
    cover with boards gone, the wheel inside sagged into the river —
    rims, spokes, buckets, two buckets missing; the rails half gone.
    The slough's water, reeds and cypress knees at the waterline, wet
    mud on the bank where the Child squats, a life-ring in the grass,
    cypress on the far bank ("sunlight drips through the cypress trees
    lining the riverbank").

    Draft N+1: the doll under the hull ("gone by Wednesday" — keep it
    gone); the "Minstral's Green" lettering on the paddlebox (Label3D);
    the far bank's character (the Frog's east)."""
    from _props.geometry import (make_box as _mb, make_cyl as _mc, make_rot_box as _mrb,
                                 make_prism as _mp, make_tube as _mt, make_taper_cyl as _mtc,
                                 make_lathe as _ml, make_heightfield as _mhf)
    green = (0.30, 0.40, 0.34, 1.0)
    green_dk = (0.24, 0.32, 0.28, 1.0)
    rust = (0.46, 0.28, 0.18, 1.0)
    hx, hy = 38.0, -120.0
    poly = [(-3.5, -10.0), (3.5, -10.0), (3.5, 5.5), (2.6, 8.2), (1.2, 9.6), (0.0, 10.0),
            (-1.2, 9.6), (-2.6, 8.2), (-3.5, 5.5)]
    _mp("Minstral_Hull", (hx, hy, 0.05), poly, 6.10, green, axis='Z')        # z -3.0 .. 3.1
    # waterline stain + rust on the starboard side (x 41.5, over the water)
    _mb("Minstral_Hull_Waterline", (41.51, -122.0, -2.10), (0.02, 15.5, 0.85), (0.12, 0.14, 0.12, 1.0))
    for ri_, (ry, rw, rh) in enumerate(((-128.6, 0.18, 1.9), (-126.9, 0.12, 2.6), (-119.3, 0.20, 1.6),
                                         (-117.1, 0.10, 2.2), (-115.4, 0.16, 1.4))):
        _mb(f"Minstral_Hull_Rust_{ri_}", (41.51, ry, 3.05 - rh / 2.0), (0.02, rw, rh), rust)
    _mb("Minstral_Hull_Breach", (41.51, -118.4, -0.9), (0.02, 1.3, 0.8), (0.05, 0.05, 0.05, 1.0))
    # (2026-10-05, the contact sheet's flat hull) PLATING: strakes along
    # the starboard side in two greens with a dark seam between, a
    # wooden rub rail at the sheer, paint failing to primer and rust in
    # patches, a row of portholes with brass rims; on the stern the name
    # board (her name blocked in) and the rudder post.
    strake_cols = ((0.31, 0.42, 0.35, 1.0), (0.27, 0.37, 0.31, 1.0))
    for si, (sz0, sz1) in enumerate(((-1.6, -0.7), (-0.7, 0.2), (0.2, 1.1), (1.1, 2.0), (2.0, 2.9))):
        _mb(f"Minstral_Hull_Strake_{si}", (41.515, -121.0, (sz0 + sz1) / 2.0), (0.02, 17.6, sz1 - sz0 - 0.04),
            strake_cols[si % 2])
        _mb(f"Minstral_Hull_Seam_{si}", (41.512, -121.0, sz1), (0.012, 17.6, 0.04), (0.12, 0.16, 0.14, 1.0))
    _mb("Minstral_Hull_RubRail", (41.58, -120.6, 2.95), (0.16, 18.6, 0.16), (0.36, 0.26, 0.18, 1.0))
    for pi_, (py, pz, w, h, col) in enumerate(((-127.6, 0.6, 1.4, 0.9, (0.62, 0.30, 0.22, 1.0)),
                                               (-123.2, 1.6, 1.0, 0.6, (0.50, 0.28, 0.18, 1.0)),
                                               (-114.6, 0.3, 1.8, 1.1, (0.62, 0.30, 0.22, 1.0)),
                                               (-112.4, 2.2, 0.9, 0.5, (0.46, 0.26, 0.18, 1.0)),
                                               (-125.5, -0.9, 1.2, 0.7, (0.44, 0.24, 0.16, 1.0)))):
        _mb(f"Minstral_Hull_Peel_{pi_}", (41.528, py, pz), (0.01, w, h), col)
    for k in range(8):
        py = -128.6 + k * 2.0
        if -124.9 < py < -121.4:
            continue                                   # behind the paddlebox
        _mc(f"Minstral_Porthole_{k}_Rim", (41.535, py, 1.55), 0.20, 0.03, (0.70, 0.56, 0.30, 1.0), segments=12, axis='X')
        _mc(f"Minstral_Porthole_{k}_Glass", (41.552, py, 1.55), 0.15, 0.01, (0.10, 0.12, 0.12, 1.0), segments=12, axis='X')
    _mb("Minstral_Stern_NameBoard", (hx, -130.03, 2.30), (4.2, 0.04, 0.62), (0.84, 0.80, 0.68, 1.0))
    for li, lx in enumerate([-1.75 + 0.27 * k for k in range(14)]):
        if li == 9:
            continue                                   # the gap: MINSTRAL'S | GREEN
        _mb(f"Minstral_Stern_Name_Letter_{li}", (hx + lx, -130.055, 2.30), (0.17, 0.01, 0.34), (0.20, 0.30, 0.24, 1.0))
    _mc("Minstral_Rudder_Post", (hx, -130.12, -0.6), 0.10, 4.6, (0.30, 0.20, 0.14, 1.0), segments=8)
    _mb("Minstral_Rudder_Blade", (hx, -130.75, -1.9), (0.12, 1.1, 1.6), (0.36, 0.22, 0.16, 1.0))
    # deck aft of the deckhouse — weathered boards, a rotted hole
    _mb("Minstral_Deck", (hx, -125.05, 3.115), (6.80, 9.70, 0.03), (0.40, 0.34, 0.27, 1.0))
    _mb("Minstral_Deck_Hole", (36.9, -127.2, 3.135), (1.2, 0.9, 0.01), (0.06, 0.05, 0.05, 1.0))
    # rails: posts + top rail, starboard + stern, gaps where they went
    for side, rx in (("S", 41.35), ("P", 34.65)):
        ys_ = [-129.6 + 1.5 * k for k in range(11)]
        for k, ry in enumerate(ys_):
            if (side, k) in (("S", 3), ("S", 4), ("P", 6)):
                continue
            # (2026-10-10) forward of the aft deck (y > -120.2) a post stands on the hull's top, 3.10, not the deck's 3.13
            _mb(f"Minstral_Rail_{side}_Post_{k}", (rx, ry, (3.13 if ry <= -120.2 else 3.10) + 0.45), (0.06, 0.06, 0.90), rust)
        for k in range(len(ys_) - 1):
            if (side, k) in (("S", 2), ("S", 3), ("S", 4), ("P", 5), ("P", 6)):
                continue
            _mb(f"Minstral_Rail_{side}_Top_{k}", (rx, (ys_[k] + ys_[k + 1]) / 2.0, (3.13 if ys_[k] <= -120.2 else 3.10) + 0.90 + 0.025),
                (0.06, 1.5 - 0.06, 0.05), rust)
    for k, rx in enumerate((35.4, 36.9, 38.4, 39.9)):
        _mb(f"Minstral_Rail_Stern_Post_{k}", (rx, -129.75, 3.13 + 0.45), (0.06, 0.06, 0.90), rust)
    # deckhouse, pilothouse, two stacks abreast (one broken)
    _mb("Minstral_Deckhouse", (hx, -116.0, 4.2), (4.5, 8.0, 2.2), (0.36, 0.44, 0.38, 1.0))
    for wi_, wy in enumerate((-118.6, -116.9, -115.2, -113.5)):
        _mb(f"Minstral_Deckhouse_Win_{wi_}", (40.26, wy, 4.40), (0.02, 0.75, 0.62),
            (0.06, 0.07, 0.07, 1.0) if wi_ != 2 else (0.56, 0.48, 0.36, 1.0))
    _mb("Minstral_Deckhouse_Win_1_Pane", (40.275, -116.9, 4.40), (0.008, 0.62, 0.50), (0.78, 0.84, 0.86, 0.25))
    _mb("Minstral_Deckhouse_Doorway", (hx, -120.01, 4.05), (0.90, 0.02, 1.90), (0.06, 0.06, 0.06, 1.0))
    _mb("Minstral_Pilothouse", (hx, -113.6, 6.20), (2.4, 2.4, 1.8), (0.40, 0.48, 0.42, 1.0))
    _mb("Minstral_Pilothouse_Roof", (hx, -113.6, 7.16), (2.8, 2.8, 0.12), green_dk)
    for wi_, (wx, wy, sx_, sy_) in enumerate(((39.21, -113.6, 0.02, 1.8), (36.79, -113.6, 0.02, 1.8),
                                              (hx, -112.39, 1.8, 0.02))):
        _mb(f"Minstral_Pilothouse_Win_{wi_}", (wx, wy, 6.45), (sx_, sy_, 0.70), (0.06, 0.07, 0.07, 1.0))
    _mc("Minstral_Stack", (37.0, -118.6, 5.30 + 2.0), 0.50, 4.0, rust, segments=12)
    _mc("Minstral_Stack_Crown", (37.0, -118.6, 9.30 + 0.12), 0.64, 0.24, (0.36, 0.22, 0.15, 1.0), segments=12)
    _mc("Minstral_Stack_Broken", (39.0, -118.6, 5.30 + 0.8), 0.50, 1.6, rust, segments=12)
    # the paddlebox cover (the Frog's seat stays: top z 2.30) and the wheel
    _mb("Minstral_Paddlebox_Top", (42.2, -124.0, 2.25), (2.6, 4.7, 0.1), (0.38, 0.24, 0.16, 1.0))
    for nm, py in (("Fore", -121.70), ("Aft", -126.30)):
        _mb(f"Minstral_Paddlebox_{nm}", (42.45, py, 1.30), (1.90, 0.10, 1.80), rust)
    for bi in range(10):
        if bi in (3, 4, 5, 7):
            continue                                   # boards gone — the wheel shows
        by_ = -126.25 + 0.225 + bi * 0.45
        bz0 = 0.40 + (0.7 if bi in (2, 8) else 0.0)
        _mb(f"Minstral_Paddlebox_Board_{bi}", (43.40, by_, (bz0 + 2.20) / 2.0), (0.10, 0.43, 2.20 - bz0),
            (0.42, 0.26, 0.17, 1.0) if bi % 2 else rust)
    wc_z, wr = -0.75, 1.90
    for rx in (41.75, 43.15):
        path = [(rx, -124.0 + wr * math.cos(2 * math.pi * k / 28), wc_z + wr * math.sin(2 * math.pi * k / 28))
                for k in range(29)]
        _mt(f"Minstral_Wheel_Rim_{rx:.2f}", path, 0.04, (0.30, 0.20, 0.14, 1.0), segments=6)
        for k in range(4):
            _mrb(f"Minstral_Wheel_Spoke_{rx:.2f}_{k}", (rx, -124.0, wc_z), (0.06, 2 * wr - 0.10, 0.06),
                 (0.30, 0.20, 0.14, 1.0), roll=k * math.pi / 4.0)
    for k in range(8):
        if k in (2, 5):
            continue
        t_ = 2 * math.pi * k / 8 + 0.2
        _mrb(f"Minstral_Wheel_Bucket_{k}", (42.45, -124.0 + 1.60 * math.cos(t_), wc_z + 1.60 * math.sin(t_)),
             (1.36, 0.05, 0.50), (0.36, 0.26, 0.18, 1.0), roll=t_ - math.pi / 2.0)
    _mc("Minstral_Wheel_Shaft", (42.45, -124.0, wc_z), 0.18, 1.62, (0.24, 0.18, 0.14, 1.0), axis='X', segments=10)
    # the slough's water (z -2.5, the riverfront river's level; ends at its S edge)
    # (2026-10-19) seen low, water mirrors the sky: a light honey-sky sheen,
    # brighter than the dark mud bank, so the slough reads as water (dark
    # green, then murky green, both read as more mud in the morning light)
    _mb("Minstral_Slough_Water", (48.7, -120.25, -2.51), (16.6, 40.5, 0.02), (0.42, 0.48, 0.44, 1.0))
    # (the bank's wet mud is the terrain's own colour — graustark_color
    # gives the carved slopes the tidal/bed strata; a separate mud mesh
    # follows the slope, and its bounding box swallows the Child.)
    # reeds at the waterline, cypress knees in the shallows
    for ci_, (rx, ry) in enumerate(((40.45, -136.2), (40.40, -129.9), (40.50, -110.6), (40.42, -104.8),
                                    (55.25, -133.5), (55.30, -121.0), (55.20, -108.4))):
        gz = terrain_surface_z(rx, ry)
        for k in range(5):
            hh = 0.8 + 0.5 * _h01(ci_, k)
            _mc(f"Reeds_{ci_}_{k}", (rx + 0.09 * math.cos(k * 1.3), ry + 0.09 * math.sin(k * 1.3), gz + hh / 2.0),
                0.008, hh, (0.44, 0.48, 0.30, 1.0), segments=4)
    for ki, (kx, ky) in enumerate(((41.1, -134.6), (41.4, -133.2), (41.0, -107.5), (54.6, -126.0), (54.8, -113.0))):
        gz = terrain_surface_z(kx, ky)
        hh = -2.5 + 0.35 + 0.2 * _h01(ki, 1) - gz
        _mtc(f"Cypress_Knee_{ki}", (kx, ky, gz + hh / 2.0), 0.09, 0.03, hh, (0.40, 0.32, 0.24, 1.0), segments=6)
    # a life-ring in the grass by the stern
    ring = [(0.30 + 0.06 * math.cos(2 * math.pi * k / 8), 0.06 * math.sin(2 * math.pi * k / 8)) for k in range(8)]
    _ml("Minstral_Lifering", (34.4, -133.4, 0.06), ring, (0.70, 0.34, 0.28, 1.0), segments=14, loop=True)
    # cypress lining the far bank (and one on the near bank, south)
    for ti, (tx, ty) in enumerate(((60.5, -134.0), (61.5, -124.5), (60.0, -114.0), (62.0, -104.5), (29.5, -141.0))):
        _emit_cypress(f"Minstral_Cypress_{ti}", tx, ty, terrain_surface_z(tx, ty))


def build_minstral_morning_2026_10_19():
    """THE WRECK'S MORNING, draft 3 (2026-10-19, the vol 5 contact sheet:
    graustark_wreck, 5 uses, read as a small box on a flat grey plain).
    The World chapter opens here: "Sunlight — thick and syrupy yellow,
    like old honey — drips through the cypress trees lining the riverbank
    … wildflowers bein' brave enough to push up through busted pavement."
    The camera stands on the slough's south slope looking NW, and the
    grey 'ground' was the slough's water plane; the cypress lined the FAR
    bank, out of shot.

    Now: cypress lining the NEAR bank — a trunk with long moss at the
    frame's left edge, one behind the stern, one standing in the shallows
    right (its trunk down to the bed); the water reads as water —
    duckweed rafts, lighter ripple lines, the hull's dark reflection;
    the west bank's busted riverside walk with wildflowers in its cracks.
    The honey light is the preset's own (graustark.tscn
    Sun_Honey__graustark_wreck + the preset env).

    Draft N+1: dappled light through the canopy on the hull (a projector
    or a sun-cookie the pipeline lacks — a Deck look first); the Frog on
    the paddlebox in the World frames; the Tilt-A-Whirl framework the
    prose passes (no ride kit yet)."""
    from _props.geometry import (make_box as _mb, make_cyl as _mc, make_rot_box as _mrb,
                                 make_taper_cyl as _mtc)
    moss = (0.56, 0.60, 0.50, 1.0)
    trunk = (0.36, 0.30, 0.24, 1.0)
    # The riverfront's south-horizon port strip (South_PortGround, y −164..−136,
    # top −2.2) ran into the Minstral's slough and lay 30 cm OVER its water:
    # the wreck view's whole foreground was that grey slab. In Graustark it
    # stops at y −142, south of the camera; the riverfront keeps its own.
    import bpy
    pg = bpy.data.objects.get("South_PortGround")
    if pg is not None:
        bpy.data.objects.remove(pg, do_unlink=True)
        _mb("South_PortGround", (10.0, -153.0, -2.40), (160.0, 22.0, 0.40), (0.24, 0.24, 0.24, 1.0))
    # cypress on the near bank + one in the shallows (trunk base, x, y)
    trees = (("Near_Left", 39.3, -137.3, terrain_surface_z(39.3, -137.3)),
             ("Behind_Stern", 30.8, -127.0, terrain_surface_z(30.8, -127.0)),
             ("Shallows_Right", 47.2, -128.2, -1.0))
    for nm, tx, ty, tz in trees:
        _emit_cypress(f"Minstral_Morning_Cypress_{nm}", tx, ty, tz)
        if nm == "Shallows_Right":
            # the trunk goes on down through the water to the bed, flaring
            bed = terrain_surface_z(tx, ty)
            _mtc(f"Minstral_Morning_Cypress_{nm}_Buttress", (tx, ty, (bed + tz) / 2.0 + 0.1),
                 0.62, 0.36, (tz - bed) + 0.2, trunk, segments=8)
            for k in range(4):
                a = k * math.pi / 2.0 + 0.4
                kx, ky = tx + 1.1 * math.cos(a), ty + 1.1 * math.sin(a)
                hh = -2.5 + 0.30 + 0.15 * _h01(k, 7) - bed
                _mtc(f"Minstral_Morning_Knee_{nm}_{k}", (kx, ky, bed + hh / 2.0), 0.10, 0.03, hh, trunk, segments=6)
        # Spanish moss hanging in strands from under the canopy
        for k in range(6):
            a = k * 1.05 + 0.3
            r = 1.4 + 1.2 * _h01(k, 3)
            ln = 1.1 + 1.3 * _h01(k, 5)
            mz = tz + 5.5 + 0.1
            _mtc(f"Minstral_Morning_Moss_{nm}_{k}", (tx + r * math.cos(a), ty + r * math.sin(a), mz - ln / 2.0),
                 0.10, 0.02, ln, moss, segments=5)
    # the water reads as water: duckweed rafts, ripple lines, the hull's reflection
    wz = -2.495
    for k, (dx_, dy_, rr) in enumerate(((44.2, -135.6, 0.9), (46.8, -135.2, 0.6), (43.1, -133.9, 0.5),
                                        (48.9, -135.2, 0.7), (45.6, -131.4, 0.45), (50.6, -134.6, 0.55))):
        _mc(f"Minstral_Morning_Duckweed_{k}", (dx_, dy_, wz + 0.004), rr, 0.006, (0.28, 0.40, 0.16, 1.0), segments=10)
    for k, (rx, ry, ln, yaw) in enumerate(((45.0, -135.3, 3.2, 0.2), (47.6, -134.9, 2.6, -0.1),
                                           (44.4, -134.2, 2.2, 0.15), (49.2, -132.8, 2.8, 0.05))):
        _mrb(f"Minstral_Morning_Ripple_{k}", (rx, ry, wz + 0.002), (ln, 0.05, 0.004),
             (0.64, 0.62, 0.50, 1.0), yaw=yaw)
    _mb("Minstral_Morning_Hull_Reflection", (42.7, -121.0, wz + 0.001), (2.2, 17.0, 0.004), (0.20, 0.26, 0.20, 1.0))
    for k, (tx, ty, rr) in enumerate(((47.2, -126.0, 1.6), (49.5, -114.0, 1.2))):     # the cypress mirrored
        _mc(f"Minstral_Morning_Tree_Reflection_{k}", (tx, ty, wz + 0.0012), rr, 0.004, (0.26, 0.32, 0.20, 1.0), segments=10)
    # the west bank's busted riverside walk, wildflowers in its cracks
    slabs = ((35.2, -139.6, 0.10, 0.04), (36.6, -137.9, -0.06, 0.07), (34.4, -137.4, 0.05, -0.08),
             (36.0, -135.8, -0.12, 0.02), (34.9, -141.4, 0.03, 0.05))
    for k, (sx, sy, rl, pt) in enumerate(slabs):
        gz = terrain_surface_z(sx, sy)
        _mrb(f"Minstral_Morning_Pavement_{k}", (sx, sy, gz + 0.06), (1.25, 1.05, 0.10),
             (0.62, 0.60, 0.55, 1.0), yaw=0.3 * k, roll=rl, pitch=pt)
    flowers = ((0.95, 0.80, 0.25, 1.0), (0.62, 0.42, 0.76, 1.0), (0.96, 0.95, 0.90, 1.0), (0.92, 0.52, 0.30, 1.0))
    for k in range(18):
        fx = 34.0 + 3.2 * _h01(k, 11)
        fy = -142.0 + 7.0 * _h01(k, 13)
        gz = terrain_surface_z(fx, fy)
        hh = 0.22 + 0.25 * _h01(k, 17)
        _mc(f"Minstral_Morning_Stem_{k}", (fx, fy, gz + hh / 2.0), 0.008, hh, (0.36, 0.48, 0.24, 1.0), segments=4)
        _mc(f"Minstral_Morning_Flower_{k}", (fx, fy, gz + hh + 0.02), 0.045, 0.04, flowers[k % 4], segments=6)


def _sedan_2026_10(prefix, cx, cy, col, length=4.7, facing_west=True):
    """A sedan parked along an east-west curb (long axis x)."""
    from _props.geometry import make_box as _mb, make_cyl as _mc
    L, Wd = length, 1.85
    _mb(f"{prefix}_Body", (cx, cy, 0.65), (L, Wd, 0.70), col)
    _mb(f"{prefix}_Glass", (cx + (0.25 if facing_west else -0.25), cy, 1.24), (L * 0.52, Wd - 0.20, 0.48),
        (0.10, 0.12, 0.14, 0.65))
    _mb(f"{prefix}_Roof", (cx + (0.25 if facing_west else -0.25), cy, 1.505), (L * 0.52, Wd - 0.20, 0.05), col)
    fx = cx - L / 2.0 if facing_west else cx + L / 2.0
    rx = cx + L / 2.0 if facing_west else cx - L / 2.0
    sg = -1 if facing_west else 1
    for wx in (fx - sg * 0.85, rx + sg * 0.85):
        for s_ in (-1, 1):
            _mc(f"{prefix}_Wheel_{wx:.1f}_{s_:+d}", (wx, cy + s_ * (Wd / 2.0 - 0.10), 0.34), 0.34, 0.22,
                (0.08, 0.08, 0.08, 1.0), axis='Y', segments=14)
    _mb(f"{prefix}_Grille", (fx + sg * 0.005, cy, 0.66), (0.01, 1.10, 0.28), (0.70, 0.72, 0.74, 1.0))
    for s_ in (-1, 1):
        _mb(f"{prefix}_Headlight_{s_:+d}", (fx + sg * 0.005, cy + s_ * 0.70, 0.74), (0.01, 0.30, 0.12),
            (0.92, 0.90, 0.80, 1.0))
        _mb(f"{prefix}_Taillight_{s_:+d}", (rx - sg * 0.005, cy + s_ * 0.72, 0.80), (0.01, 0.26, 0.14),
            (0.62, 0.10, 0.08, 1.0))


def build_st_jude_sunday_2026_10():
    """ST. JUDE'S ON A SUNDAY (Hierophant §I, 2026-10-05) — "Outside St.
    Jude's Acadian Church": the heat off the asphalt, the church steps,
    the small crowd leaving the service, the ladies with tight smiles,
    Maya's cup of lemonade-flavored water (she drops it in the trash),
    and "a long black car idling by the curb". The chapter played on the
    Lovers' roadside chapel until now.

    The street in front of the church (a curb, sidewalks, the front walk
    to the new steps), the long black car idling at the curb with its
    exhaust in the heat, two parked cars, the fellowship table on the
    lawn (cloth, the lemonade dispenser, the cup stack, cookies), the
    trash can on the sidewalk with a cup in it, the parish sign, a live
    oak with moss, thirteen parishioners in Sunday clothes (pass 377).

    Draft 2: heat shimmer (a post-process for `lunch`); the priest's
    figure at the door is the district hero — check its framing."""
    from _props.geometry import make_box as _mb, make_cyl as _mc, make_blob as _mbl
    from human_sculpt import human_figure
    conc = (0.70, 0.68, 0.64, 1.0)
    _mb("StJude_Street_Asphalt", (-209.6, 171.5, 0.02), (52.8, 7.0, 0.04), (0.24, 0.24, 0.26, 1.0))
    _mb("StJude_Street_Line", (-209.6, 171.5, 0.0405), (52.8, 0.10, 0.001), (0.86, 0.74, 0.22, 1.0))
    _mb("StJude_Curb_N", (-209.6, 175.1, 0.075), (52.8, 0.20, 0.15), conc)
    _mb("StJude_Sidewalk_N", (-209.6, 176.4, 0.06), (52.8, 2.4, 0.12), conc)
    _mb("StJude_Sidewalk_S", (-209.6, 166.8, 0.06), (52.8, 2.4, 0.12), conc)
    _mb("StJude_Curb_S", (-209.6, 167.9, 0.075), (52.8, 0.20, 0.15), conc)
    _mb("StJude_Front_Walk", (-200.0, 178.0, 0.06), (3.0, 0.8, 0.12), conc)
    _mb("StJude_Lawn_Ground", (-211.0, 181.8, 0.01), (50.0, 8.4, 0.02), (0.36, 0.46, 0.26, 1.0))
    # the long black car, idling — Paul's — and the parked cars
    _sedan_2026_10("StJude_Black_Car", -206.2, 173.9, (0.05, 0.05, 0.06, 1.0), length=5.6)
    _mbl("StJude_Black_Car_Exhaust_Smoke", (-203.05, 174.45, 0.34), 0.20, (0.80, 0.80, 0.82, 0.30), noise=0.3, seed=2, squash=0.7)
    _sedan_2026_10("StJude_Parked_Car_0", -224.0, 173.9, (0.66, 0.68, 0.70, 1.0))
    _sedan_2026_10("StJude_Parked_Car_1", -189.8, 173.9, (0.42, 0.14, 0.16, 1.0))
    # the fellowship table on the lawn
    tx, ty, top = -194.6, 180.6, 0.74
    _mb("StJude_Table_Top", (tx, ty, top), (1.8, 0.76, 0.04), (0.72, 0.70, 0.66, 1.0))
    _mb("StJude_Table_Cloth", (tx, ty, top + 0.023), (1.84, 0.80, 0.006), (0.94, 0.93, 0.90, 1.0))
    for lx in (-0.82, 0.82):
        for ly in (-0.30, 0.30):
            _mc(f"StJude_Table_Leg_{lx:+.1f}_{ly:+.1f}", (tx + lx, ty + ly, 0.02 + 0.35), 0.02, 0.70,
                (0.40, 0.40, 0.42, 1.0), segments=6)
    ct = top + 0.026
    _mc("StJude_Lemonade_Base", (tx - 0.50, ty, ct + 0.02), 0.15, 0.04, (0.80, 0.80, 0.82, 1.0), segments=12)
    _mc("StJude_Lemonade_Dispenser", (tx - 0.50, ty, ct + 0.04 + 0.18), 0.14, 0.36, (0.96, 0.88, 0.42, 0.6), segments=14)
    _mb("StJude_Lemonade_Spigot", (tx - 0.50, ty - 0.15, ct + 0.10), (0.04, 0.03, 0.03), (0.86, 0.86, 0.88, 1.0))
    _mc("StJude_Cup_Stack", (tx + 0.10, ty + 0.15, ct + 0.10), 0.04, 0.20, (0.96, 0.96, 0.94, 1.0), segments=10)
    for ci_, (cx_, cy_) in enumerate(((0.25, -0.18), (0.38, 0.05), (-0.20, -0.22))):
        _mc(f"StJude_Cup_{ci_}", (tx + cx_, ty + cy_, ct + 0.045), 0.035, 0.09, (0.96, 0.96, 0.94, 1.0), segments=10)
    _mb("StJude_Cookie_Tray", (tx + 0.60, ty, ct + 0.01), (0.40, 0.30, 0.02), (0.82, 0.82, 0.84, 1.0))
    for ki in range(5):
        _mc(f"StJude_Cookie_{ki}", (tx + 0.48 + (ki % 3) * 0.11, ty - 0.06 + (ki // 3) * 0.12, ct + 0.025),
            0.035, 0.01, (0.70, 0.52, 0.30, 1.0), segments=8)
    # the trash can on the sidewalk, the cup in it
    _mc("StJude_Trash_Can", (-196.6, 176.9, 0.12 + 0.45), 0.28, 0.90, (0.20, 0.26, 0.22, 1.0), segments=12)
    _mc("StJude_Trash_Can_Cup", (-196.55, 176.92, 1.0), 0.035, 0.09, (0.96, 0.96, 0.94, 1.0), segments=10)
    # the parish sign
    for px in (-207.4, -205.6):
        _mb(f"StJude_Sign_Post_{px:.1f}", (px, 177.9, 0.02 + 0.80), (0.08, 0.08, 1.60), (0.30, 0.24, 0.18, 1.0))
    _mb("StJude_Sign_Board", (-206.5, 177.9, 1.10), (1.72, 0.08, 1.0), (0.92, 0.90, 0.84, 1.0))
    _mb("StJude_Sign_Band", (-206.5, 177.855, 1.45), (1.72, 0.01, 0.20), (0.46, 0.14, 0.14, 1.0))
    # a live oak with moss on the west lawn
    _mc("StJude_Oak_Trunk", (-213.5, 180.5, 0.02 + 2.1), 0.45, 4.2, (0.36, 0.30, 0.24, 1.0), segments=10)
    for oi, (ox, oy, oz, r) in enumerate(((0.0, 0.0, 5.6, 3.2), (-2.2, 0.8, 5.0, 2.4), (2.0, -0.6, 5.2, 2.6),
                                          (0.4, 1.8, 6.4, 2.2))):
        _mbl(f"StJude_Oak_Canopy_{oi}", (-213.5 + ox, 180.5 + oy, oz), r, (0.26, 0.36, 0.20, 1.0), noise=0.25,
             seed=oi + 3, squash=0.7)
    for mi, (mx, my) in enumerate(((-1.6, -1.4), (1.2, -1.8), (-2.4, 0.2), (2.4, 0.6))):
        _mb(f"StJude_Oak_Moss_{mi}", (-213.5 + mx, 180.5 + my, 3.9), (0.22, 0.10, 1.0), (0.56, 0.58, 0.48, 1.0))
    # THE SMALL CROWD LEAVING THE SERVICE (pass 377; it was four people and
    # none of them the ones the text names). "Daddy was talking to some men
    # near the church steps" · "The ladies with tight smiles and too much
    # hairspray" · "His eyes swept over the small crowd leaving the service"
    # · "Mr. Paul stopped near Daddy. Clapped one of the other men on the
    # shoulder". Thirteen: Daddy and three men in a knot west of the steps;
    # four ladies on the lawn east of the portico (the two of pass 292 are
    # still 3 m up the lawn from the lemonade table: Maya's closeup is at
    # that table, and a figure beside a portrait reads as a double); the
    # man under the oak; an old couple going west along the sidewalk; a
    # mother and her boy coming down the lawn. Mr. Paul and Maya are the
    # portraits. Names say who: `insert daddy` and `insert lady` find them.
    dark_suit = (0.16, 0.16, 0.20, 1.0)
    people = (
        # the men at the steps
        ("StJude_Daddy", -204.0, 178.8, '-X', 'male_avg', (0.30, 0.34, 0.44, 1.0), (0.22, 0.22, 0.26, 1.0), (0.20, 0.16, 0.12, 1.0)),
        ("StJude_Man_0", -205.3, 178.7, '+X', 'male_avg', dark_suit, dark_suit, (0.20, 0.16, 0.12, 1.0)),
        ("StJude_Man_1", -204.6, 179.7, '-Y', 'male_heavy', (0.46, 0.40, 0.32, 1.0), (0.30, 0.26, 0.22, 1.0), (0.52, 0.50, 0.48, 1.0)),
        ("StJude_Man_2", -204.7, 177.9, '+Y', 'male_tall', (0.24, 0.30, 0.26, 1.0), (0.18, 0.18, 0.20, 1.0), (0.10, 0.09, 0.09, 1.0)),
        ("StJude_Man_3", -209.8, 179.2, '+Y', 'male_heavy', (0.40, 0.36, 0.30, 1.0), (0.22, 0.22, 0.26, 1.0), (0.42, 0.40, 0.38, 1.0)),
        # the ladies, one knot (a frame of four people spread over five metres has no middle)
        ("StJude_Lady_0", -193.5, 184.5, '-X', 'female_avg', (0.62, 0.30, 0.44, 1.0), (0.62, 0.30, 0.44, 1.0), (0.82, 0.72, 0.52, 1.0)),
        ("StJude_Lady_1", -195.9, 184.9, '+X', 'female_slim', (0.30, 0.42, 0.62, 1.0), (0.30, 0.42, 0.62, 1.0), (0.66, 0.62, 0.58, 1.0)),
        ("StJude_Lady_2", -194.2, 185.0, '-Y', 'female_avg', (0.80, 0.74, 0.50, 1.0), (0.80, 0.74, 0.50, 1.0), (0.90, 0.86, 0.74, 1.0)),
        ("StJude_Lady_3", -195.2, 184.3, '+X', 'elderly', (0.36, 0.52, 0.46, 1.0), (0.36, 0.52, 0.46, 1.0), (0.84, 0.84, 0.86, 1.0)),
        # leaving
        ("StJude_Couple_0", -207.6, 176.4, '-X', 'elderly', (0.34, 0.32, 0.30, 1.0), (0.24, 0.24, 0.26, 1.0), (0.80, 0.80, 0.80, 1.0)),
        ("StJude_Couple_1", -208.5, 176.6, '-X', 'female_avg', (0.50, 0.30, 0.34, 1.0), (0.50, 0.30, 0.34, 1.0), (0.78, 0.76, 0.74, 1.0)),
        ("StJude_Mother", -195.6, 179.0, '-Y', 'female_slim', (0.86, 0.80, 0.66, 1.0), (0.86, 0.80, 0.66, 1.0), (0.24, 0.16, 0.10, 1.0)),
        ("StJude_Boy", -194.9, 178.8, '-Y', 'child', (0.86, 0.86, 0.84, 1.0), (0.20, 0.22, 0.30, 1.0), (0.24, 0.16, 0.10, 1.0)),
    )
    for fi, (nm, fx, fy, face, body, jacket, pants, hair) in enumerate(people):
        # (pass 394) the leaving couple stand ON the north sidewalk (its top
        # is 0.12); at 0.02 their shoes were 10 cm inside the concrete
        _on_walk = -236.0 <= fx <= -183.2 and 175.2 <= fy <= 177.6
        human_figure(nm, base_x=fx, base_y=fy, base_z=0.12 if _on_walk else 0.02, scale=1.0, facing=face,
                     body_type=body, skin_color=(0.74, 0.58, 0.46, 1.0) if fi % 2 else (0.58, 0.42, 0.32, 1.0),
                     hair_style='bowl' if 'Lady' in nm or nm in ('StJude_Couple_1', 'StJude_Mother') else 'short',
                     hair_color=hair, jacket_color=jacket, pants_color=pants, shoe_color=(0.12, 0.10, 0.09, 1.0))


def _park_bench_2026_10(prefix, cx, cy, z0, facing='+Y', worn=0):
    """A park bench: slats on cast-iron ends, the back on the far side
    from where it faces. Chipped: alternate slats weathered darker."""
    from _props.geometry import make_box as _mb
    iron = (0.16, 0.16, 0.17, 1.0)
    paint = (0.30, 0.40, 0.30, 1.0)
    chip = (0.46, 0.40, 0.32, 1.0)
    along_x = facing in ('+Y', '-Y')
    back = -1 if facing in ('+Y', '+X') else 1

    def box(nm, a, b, z, sa, sb, sz, col):   # a = along the bench, b = across it
        if along_x:
            _mb(nm, (cx + a, cy + b, z), (sa, sb, sz), col)
        else:
            _mb(nm, (cx + b, cy + a, z), (sb, sa, sz), col)
    for e in (-0.85, 0.85):
        box(f"{prefix}_End_{e:+.2f}", e, 0.0, z0 + 0.225, 0.06, 0.55, 0.45, iron)
        box(f"{prefix}_BackPost_{e:+.2f}", e, back * 0.245, z0 + 0.45 + 0.24, 0.06, 0.06, 0.48, iron)
    for k, off in enumerate((-0.18, 0.0, 0.18)):
        box(f"{prefix}_Slat_{k}", 0.0, off, z0 + 0.46, 1.76, 0.14, 0.04, chip if (k + worn) % 2 else paint)
    for k, bz in enumerate((0.70, 0.86)):
        box(f"{prefix}_Back_Slat_{k}", 0.0, back * 0.245, z0 + bz, 1.76, 0.03, 0.12, paint if (k + worn) % 2 else chip)


def build_armory_park_2026_10():
    """THE PARK NEAR THE OLD ARMORY (Hierophant §IV, 2026-10-05) — "John
    sat on a chipped park bench ... Paul stopped near the abandoned
    bandstand. Surveyed the empty park like a king surveying barren
    lands." "A pigeon landed on the bench beside him." "The crow on the
    bandstand watched him go." The chapter played on the riverfront's
    parking lot; the district's bandstand stands 550 m away with a band
    playing in front of it. So: a small park on the armory's east side
    (on the civic pad, z 2.9) — crossing gravel paths, an ABANDONED
    bandstand (octagonal deck, posts, verdigris roof, two rail sections
    gone and one lying in the grass, weeds, cans), three chipped benches
    (John's with his open notebook and the pigeon), two lamps (one globe
    smashed), a trash can, two live oaks; the crow on the bandstand rail.

    Draft 2: the armory's own east face (doors, the plaque); the street
    edge of the park; dusk practicals in the lamps that still work."""
    from _props.geometry import (make_box as _mb, make_cyl as _mc, make_blob as _mbl, make_prism as _mp,
                                 make_lathe as _ml, make_rot_box as _mrb, make_taper_cyl as _mtc)
    from _props.creatures import make_crow as _crow
    Z0 = 2.9
    _mb("ArmoryPark_Lawn_Ground", (232.0, -336.0, Z0 + 0.01), (36.0, 40.0, 0.02), (0.38, 0.46, 0.28, 1.0))
    grav = (0.62, 0.58, 0.50, 1.0)
    _mb("ArmoryPark_Path_EW", (232.0, -337.0, Z0 + 0.0275), (36.0, 1.6, 0.015), grav)
    _mb("ArmoryPark_Path_NS", (232.0, -336.0, Z0 + 0.0275), (1.6, 40.0, 0.015), grav)
    # THE BANDSTAND
    bx, by, R = 238.0, -326.0, 3.4
    octo = [(R * math.cos(math.pi / 8 + k * math.pi / 4), R * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    _mp("Bandstand_Deck", (bx, by, Z0 + 0.35), octo, 0.70, (0.56, 0.50, 0.42, 1.0), axis='Z')
    posts = []
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        px, py = bx + (R - 0.3) * math.cos(a), by + (R - 0.3) * math.sin(a)
        posts.append((px, py))
        _mc(f"Bandstand_Post_{k}", (px, py, Z0 + 0.70 + 1.35), 0.09, 2.70, (0.78, 0.76, 0.70, 1.0), segments=8)
    for k in range(8):
        if k in (5, 1):
            continue                      # 5: the steps; 1: the section that fell
        (ax, ay), (cx2, cy2) = posts[k], posts[(k + 1) % 8]
        ln = math.hypot(cx2 - ax, cy2 - ay) - 0.18
        yaw = math.atan2(cy2 - ay, cx2 - ax)
        for zi, rz in enumerate((1.60, 0.95)):
            _mrb(f"Bandstand_Rail_{k}_{zi}", ((ax + cx2) / 2.0, (ay + cy2) / 2.0, Z0 + rz), (ln, 0.06, 0.06),
                 (0.74, 0.72, 0.66, 1.0), yaw=yaw)
    _mrb("Bandstand_Rail_Fallen", (bx + 5.2, by + 2.6, Z0 + 0.05), (2.4, 0.06, 0.06), (0.70, 0.68, 0.62, 1.0), yaw=0.4)
    _ml("Bandstand_Roof", (bx, by, Z0 + 3.40), [(R + 0.4, 0.0), (0.30, 1.70), (0.0, 1.85)], (0.36, 0.50, 0.42, 1.0),
        segments=8)
    _mc("Bandstand_Finial", (bx, by, Z0 + 3.40 + 1.85 + 0.30), 0.04, 0.60, (0.20, 0.20, 0.20, 1.0), segments=6)
    sy = by - R * math.cos(math.pi / 8)
    _mb("Bandstand_Step_Upper", (bx, sy - 0.25, Z0 + 0.233), (1.6, 0.50, 0.466), (0.52, 0.46, 0.40, 1.0))
    _mb("Bandstand_Step_Lower", (bx, sy - 0.75, Z0 + 0.117), (1.6, 0.50, 0.233), (0.52, 0.46, 0.40, 1.0))
    for wi in range(9):
        a = wi * 0.70
        _mtc(f"Bandstand_Weed_{wi}", (bx + (R + 0.25) * math.cos(a), by + (R + 0.25) * math.sin(a), Z0 + 0.02 + 0.18),
             0.10, 0.02, 0.36, (0.40, 0.48, 0.28, 1.0), segments=5)
    for ci_, (cx_, cy_) in enumerate(((bx - 1.2, by - 4.6), (bx + 2.6, by - 3.9))):
        _mc(f"Bandstand_Litter_Can_{ci_}", (cx_, cy_, Z0 + 0.02 + 0.033), 0.033, 0.12, (0.70, 0.20, 0.16, 1.0), axis='X', segments=8)
    a7 = math.pi / 8 + 7 * math.pi / 4
    (ax, ay), (cx2, cy2) = posts[7], posts[0]
    _crow("Bandstand_Crow", (ax + cx2) / 2.0, (ay + cy2) / 2.0, Z0 + 1.63, facing=1.0)
    # the benches — John's facing the bandstand, his notebook, the pigeon
    _park_bench_2026_10("John_Bench", 229.5, -345.0, Z0 + 0.02, facing='+Y', worn=1)
    _park_bench_2026_10("ArmoryPark_Bench_1", 245.0, -345.0, Z0 + 0.02, facing='+Y')
    _park_bench_2026_10("ArmoryPark_Bench_2", 222.0, -328.0, Z0 + 0.02, facing='+X', worn=1)
    seat = Z0 + 0.02 + 0.48
    _mb("John_Notebook_Cover", (228.80, -344.95, seat + 0.003), (0.31, 0.22, 0.006), (0.20, 0.18, 0.16, 1.0))
    _mb("John_Notebook_Pages", (228.80, -344.95, seat + 0.009), (0.29, 0.20, 0.006), (0.94, 0.92, 0.86, 1.0))
    _mb("John_Notebook_Spine", (228.80, -344.95, seat + 0.0125), (0.006, 0.20, 0.001), (0.50, 0.48, 0.44, 1.0))
    _mc("John_Pen", (228.98, -344.80, seat + 0.017), 0.005, 0.14, (0.10, 0.10, 0.12, 1.0), axis='Y', segments=6)
    _mbl("Pigeon_Body", (230.25, -344.98, seat + 0.075), 0.09, (0.52, 0.54, 0.58, 1.0), noise=0.08, seed=5, squash=0.8)
    _mbl("Pigeon_Head", (230.25, -345.08, seat + 0.155), 0.045, (0.44, 0.48, 0.52, 1.0), noise=0.06, seed=6, squash=0.9)
    _mb("Pigeon_Beak", (230.25, -345.135, seat + 0.150), (0.012, 0.02, 0.01), (0.30, 0.26, 0.24, 1.0))
    # lamps (one globe smashed), a trash can, two live oaks
    for li, (lx, ly, ok) in enumerate(((230.0, -339.2, True), (234.0, -334.6, False))):
        _mc(f"ArmoryPark_Lamp_{li}_Post", (lx, ly, Z0 + 0.02 + 1.8), 0.06, 3.6, (0.14, 0.14, 0.15, 1.0), segments=8)
        if ok:
            _mbl(f"ArmoryPark_Lamp_{li}_Globe", (lx, ly, Z0 + 3.82 + 0.18), 0.20, (0.94, 0.92, 0.84, 1.0), noise=0.02, seed=1, squash=1.0)
        else:
            _mc(f"ArmoryPark_Lamp_{li}_Socket", (lx, ly, Z0 + 3.82 + 0.05), 0.07, 0.10, (0.20, 0.20, 0.20, 1.0), segments=8)
    _mc("ArmoryPark_Trash_Can", (226.6, -345.3, Z0 + 0.02 + 0.45), 0.26, 0.90, (0.20, 0.26, 0.22, 1.0), segments=12)
    for oi, (ox, oy) in enumerate(((220.5, -350.5), (246.5, -321.5))):
        _mc(f"ArmoryPark_Oak_{oi}_Trunk", (ox, oy, Z0 + 0.02 + 2.0), 0.42, 4.0, (0.36, 0.30, 0.24, 1.0), segments=10)
        for k, (dx, dy, dz, r) in enumerate(((0.0, 0.0, 5.4, 3.0), (-1.8, 0.9, 4.8, 2.2), (1.9, -0.7, 5.0, 2.4))):
            _mbl(f"ArmoryPark_Oak_{oi}_Canopy_{k}", (ox + dx, oy + dy, Z0 + dz), r, (0.26, 0.36, 0.20, 1.0),
                 noise=0.25, seed=oi * 5 + k, squash=0.7)
        _mb(f"ArmoryPark_Oak_{oi}_Moss", (ox + 1.4, oy - 1.2, Z0 + 3.6), (0.20, 0.10, 0.9), (0.56, 0.58, 0.48, 1.0))


def build_cathedral_yard_2026_10():
    """THE CATHEDRAL OF RUST AND CODE, from outside (Magician, ch 1 —
    2026-10-05). "The warehouse did not stand. The warehouse slumped —
    a great rusting beast at the industrial edge of Graustark ...
    sighing petrochemical breath into the humid twilight. Outside, kudzu
    vines thick as wrists throttled the chain-link fence." The preset
    stood 57 m off on an empty plain at night: the building a small dark
    block, no fence, no kudzu. Now the camera stands in the lot by the
    fence corner, the building close enough to loom; the lot is level
    (CIVIC_PADS), cracked, weeded, with oil drums; the west fence is
    throttled by kudzu; rust weeps down the brick from the windows and
    a run of roof sags; a sodium yard light (with its practical) gives
    the brick a colour in the warehouse's purple night.

    Draft 2: the roll gate on the street side; a refinery flare on the
    horizon ("petrochemical breath"); the boarded windows' plywood."""
    from _props.geometry import (make_box as _mb, make_cyl as _mc, make_blob as _mbl, make_tube as _mt,
                                 make_rot_box as _mrb, make_taper_cyl as _mtc)
    z = CIVIC_PADS[2][4]
    # the lot: cracked concrete, weeds in the cracks
    _mb("Cath_Lot_Ground", (296.0, 348.0, z + 0.015), (64.0, 20.0, 0.03), (0.46, 0.44, 0.40, 1.0))
    for ci, (cx, cy, ln, yaw) in enumerate(((272.0, 350.0, 6.0, 0.4), (281.0, 345.5, 4.5, -0.3), (290.0, 353.0, 7.0, 0.9),
                                            (300.0, 347.0, 5.0, 0.2), (309.0, 352.0, 6.5, -0.6), (276.0, 355.5, 3.5, 1.2))):
        _mrb(f"Cath_Lot_Crack_{ci}", (cx, cy, z + 0.031), (ln, 0.05, 0.002), (0.24, 0.23, 0.21, 1.0), yaw=yaw)
    for wi in range(14):
        wx, wy = 268.0 + (wi * 3.7) % 40.0, 342.5 + (wi * 2.3) % 14.0
        _mtc(f"Cath_Lot_Weed_{wi}", (wx, wy, z + 0.03 + 0.17), 0.12, 0.02, 0.34, (0.34, 0.44, 0.22, 1.0), segments=5)
    # the chain-link fence down the west edge of the lot, and the kudzu throttling it
    fx = 262.0
    posts = [342.0 + 3.0 * k for k in range(21)]
    for k, py in enumerate(posts):
        _mc(f"Cath_Fence_Post_{k}", (fx, py, z + 1.05), 0.04, 2.10, (0.50, 0.50, 0.48, 1.0), segments=6)
    _mt("Cath_Fence_Rail", [(fx, posts[0], z + 2.08), (fx, posts[-1], z + 2.08)], 0.025, (0.50, 0.50, 0.48, 1.0), segments=6)
    for k in range(len(posts) - 1):
        _mb(f"Cath_Fence_Mesh_{k}", (fx, (posts[k] + posts[k + 1]) / 2.0, z + 1.02), (0.01, 2.92, 1.98), (0.62, 0.64, 0.62, 0.35))
    kud = ((0.30, 0.50, 0.20, 1.0), (0.38, 0.56, 0.24, 1.0), (0.26, 0.44, 0.18, 1.0))
    for k in range(26):
        py = 342.5 + k * 2.35
        h = 0.5 + 1.7 * ((k * 37) % 10) / 10.0
        _mbl(f"Cath_Kudzu_{k}", (fx + (0.25 if k % 2 else -0.25), py, z + h), 0.55 + 0.35 * ((k * 13) % 5) / 5.0,
             kud[k % 3], noise=0.30, seed=k, squash=0.75)
        if k % 3 == 0:
            _mbl(f"Cath_Kudzu_Drape_{k}", (fx + 0.2, py + 0.6, z + 2.15), 0.45, kud[(k + 1) % 3], noise=0.35, seed=k + 50, squash=0.6)
        if k % 4 == 1:
            _mt(f"Cath_Kudzu_Vine_{k}", [(fx + 0.06, py - 0.4, z + 0.05), (fx + 0.06, py, z + 1.1), (fx + 0.06, py + 0.5, z + 2.05)],
                0.03, (0.22, 0.30, 0.14, 1.0), segments=5)
    # oil drums by the building's corner, one on its side
    for di, (dx, dy, tip) in enumerate(((283.0, 352.6, False), (283.75, 352.95, False), (284.4, 351.7, True))):
        if tip:
            _mc(f"Cath_Oil_Drum_{di}", (dx, dy, z + 0.03 + 0.29), 0.29, 0.88, (0.46, 0.24, 0.16, 1.0), axis='X', segments=12)
        else:
            _mc(f"Cath_Oil_Drum_{di}", (dx, dy, z + 0.03 + 0.44), 0.29, 0.88, (0.30, 0.34, 0.40, 1.0) if di else (0.46, 0.24, 0.16, 1.0), segments=12)
    # the sodium yard light on its pole
    _mc("Cath_Yard_Light_Pole", (286.0, 349.0, z + 3.25), 0.09, 6.5, (0.30, 0.30, 0.30, 1.0), segments=8)
    _mc("Cath_Yard_Light_Arm", (286.0, 349.5, z + 6.45), 0.04, 1.0, (0.30, 0.30, 0.30, 1.0), axis='Y', segments=6)
    _mb("Cath_Yard_Light_Head", (286.0, 350.05, z + 6.38), (0.32, 0.50, 0.16), (0.98, 0.70, 0.36, 1.0))
    # a second light partway up the fence, so the kudzu reads at night
    _mc("Cath_Fence_Light_Pole", (264.6, 371.0, z + 2.75), 0.07, 5.5, (0.30, 0.30, 0.30, 1.0), segments=8)
    _mc("Cath_Fence_Light_Arm", (264.0, 371.0, z + 5.45), 0.035, 1.2, (0.30, 0.30, 0.30, 1.0), axis='X', segments=6)
    _mb("Cath_Fence_Light_Head", (263.45, 371.0, z + 5.38), (0.44, 0.28, 0.14), (0.98, 0.70, 0.36, 1.0))
    # rust weeping down the south face from the windows; the slumped run of roof
    for ri, rx in enumerate((284.6, 287.6, 290.6, 293.6, 296.6, 299.6, 305.0, 308.0)):
        _mb(f"Magician_Cath_Rust_Streak_{ri}", (rx, 358.985, z + 3.4), (0.22 + 0.06 * (ri % 3), 0.01, 3.6 + 0.6 * (ri % 2)),
            (0.40, 0.20, 0.12, 1.0))
    _mrb("Magician_Cath_Roof_Sag", (293.0, 366.0, z + 11.95), (12.0, 13.0, 0.30), (0.36, 0.30, 0.26, 1.0), roll=-0.07, pitch=0.05)


def main():
    # Phase 0 — riverfront. Each rf.build_* writes into the scene.
    # We mirror riverfront's main() build order verbatim so the
    # SE-quadrant content matches the canonical riverfront.glb.
    rf.clear_scene()
    rf.build_ground()
    rf.build_road_network()
    rf.build_riverboat()
    rf.build_parking_lot()
    rf.build_dock()
    rf.build_river()
    rf.build_near_shore()
    rf.build_westbrook_residential()
    rf.build_opposite_shore()
    rf.build_other_boats()
    rf.build_bayou()
    rf.build_far_horizons()
    rf.build_distant_atmosphere()

    # Phases 1-5 — district expansion (currently stubs).
    build_district_elevation_field()
    build_district_water_layer()
    build_district_roads()
    build_district_buildings()
    build_district_characters_and_props()
    report_arcana_status()

    build_ruin_quarter_2026_08()
    build_ruin_draft2_2026_08()
    build_star_night_2026_09()
    build_world_shore_2026_09()
    build_chalk_wall_2026_09()
    build_star_moon_2026_11()
    build_sinkhole_bowl_2026_10()
    build_hermit_sinkhole_animals_2026_11()
    build_haberdashery_2026_10()
    build_shotgun_house_2026_10()
    build_minstral_wreck_2026_10()
    build_minstral_morning_2026_10_19()
    build_st_jude_sunday_2026_10()
    build_armory_park_2026_10()
    build_cathedral_yard_2026_10()
    export_glb()


if __name__ == "__main__":
    main()
