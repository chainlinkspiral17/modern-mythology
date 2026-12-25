#!/usr/bin/env python3
"""Prop-interpenetration audit — find the clipping.

The Gas & Go shipped with a beer fridge buried 0.55m inside the locker
bank and the entire locker row facing INTO the wall (every door,
handle, vent and number plate hidden in the plaster) — "objects
clipping through each other at odd angles." Nothing caught it because
the geometry audit measures reach, not collisions. This does.

For each requested builder it records every emitted box/cyl (both the
shared _props helpers and the vendored make_box copies in the early
hand-rolled builders), then reports pairwise AABB interpenetrations.

Filtering, so intentional contact doesn't drown the real finds:
  · same assembly (shared name prefix up to the last _segment) — a
    drawer inside its dresser is a feature
  · penetration <= EPS (1.5cm) — abutment is not clipping
  · pairs where one name matches WALLISH — doors/windows/signs/trim
    are EMBEDDED in walls on purpose; a prop overlapping a wall by
    more than EMBED_MAX (0.12m = wall thickness) still reports

Usage:
    python3 godot/tools/audit/prop_overlap_audit.py <builder> [...]
    python3 godot/tools/audit/prop_overlap_audit.py --all
"""
import contextlib
import math
import os
import re
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locale_geometry_audit as A

EPS = 0.015
CONTENT_MAX_HALF = 0.50   # contents of a container are under 1 m in every dimension (2026-09-22)
EMBED_MAX = 0.06   # a prop's back set into the plaster; 2026-09-22 (user: objects inside other objects) it was 0.14, a chair back 12 cm in a wall passed
WALLISH = re.compile(
    r"wall|hull|window|door|sign|brand|part[nsew]?\b|(^|_)part_|partition|trim|crown|band\b|band_|"
    r"baseboard|backsplash|wainscot|frame|sill|floor|ceil|apron|"
    r"cornice|facade|knee|"
    r"turf|road|grass|rug|mat|plumbing|curb|kerb|lawn|drive|sidewalk|path|apron|asphalt|edgeline|stripe|shoulder|gravel|yard\b|headland|ground|walk\b|walkway|win\b|win_|outlet|socket|plate\b|numeral|slab|flagstone|plaza|endzone|seam|shore|sand|dune|land\b|grout", re.I)
CONTAINERISH = re.compile(
    r"cage|case|chest|bin\b|bin_|basket|crate|rack|cooler|fridge|"
    r"freezer|cubby|cart|shelf|shelv|island|hutch|drawer|cab\b|"
    r"cabinet|locker|oven|proofer|tub\b|vase|votive|sink|basin|"
    r"wrap|pallet\b|counter|vend|warmer|nightstand|dome|bucket|pan\b|pan_", re.I)
# Objects RESTING on a surface: min-penetration axis is Z and one of
# the pair is a surface. Books sink 2cm into their shelf, a phone
# into its desk — seating, not clipping.
SURFACEISH = re.compile(
    r"shelf|shelv|top\b|_top|desk|table|counter|tray|sill|seat|"
    r"bench|plank|deck\b|deck_|worktop|platform|island|expo|step|cap\b|board|stand\b", re.I)
SEAT_MAX = 0.10
# Structure members joining each other (lattice-tower braces meeting
# legs, railing spindles into rails) — joints, not clipping.
CROWNISH = re.compile(r"crown|canopy|foliage|lobe|frond", re.I)
# Non-solid volumetrics: sprinkler spray arcs, light shafts, steam —
# they interpenetrate everything by design.
NONSOLID = re.compile(r"spray|mist|steam|smoke|shaft|glow|beam\b|dust|fog|haze|surf|foam|wake|"
    r"falls?_|veil|cascade|plunge|water|thread|pool|liquid", re.I)
# Infrastructure DESIGNED to be buried — culverts under roads,
# pipes through creek beds, footings in the ground.
BURIEDISH = re.compile(r"culvert|drain|conduit|footing|foundation|piling", re.I)
WET_WORD = re.compile(r"(^|_)(sea|ocean|terrain)(_|$)", re.I)
TERRAIN_TILE = re.compile(r"terrain_t\d+_\d+$", re.I)
DECAL_WORD = re.compile(r"(crack|dash|stripe|paint|decal|pothole|patch|stain|marking)", re.I)
# Rock against rock — talus piles, jagged outcrops, scree — is
# geology, not clipping.
ROCKISH = re.compile(r"jag|talus|rock|outcrop|boulder|scree|crag|cliff|bluff|rim\b|rim_|face\b|face_|gorge|tepui|ledge|hill|"
                     # Collapsed masonry IS rubble — graustark's ruins
                     # interpenetrate each other and their sinkhole by
                     # design, and vegetation grows through them.
                     r"ruin|sinkhole|hump|coping|basin\b", re.I)
# Vegetation against vegetation (a shrub against a cypress buttress)
# is undergrowth, not clipping.
PLANTISH = re.compile(r"shrub|bush|hedge|fern|reed|weed|plant|vine|"
                      r"cypress|oak|conifer|tree|myrtle|magnolia|alder|sitka|spruce|"
                      r"cedar|fir\b|pine|birch|willow|green\b|green_|growth|ivy|moss|"
                      r"scrub|bramble|salal|huckleberry|fallenlog|log\b|cane\b|cane_|canefield", re.I)
ROOFISH = re.compile(r"eave|ridge|roof|gable|chimney|awning\b", re.I)
STRUCTISH = re.compile(
    r"leg|brace|strut|post|pole|beam|rail|truss|arm\b|_arm|spindle|"
    r"baluster|joist|stud\b|stud_|wire|cable|line|rope|cord|string|"
    r"knee\b|knee_|pipe|bollard|col\b|col_|stilt|header|lintel|"
    r"stanchion", re.I)
# Seats TUCK under their work surface by use — a stool under a desk,
# a booth bench meeting the expo counter. Bounded so a chair buried
# waist-deep in a table still reports.
SEATISH = re.compile(r"stool|chair|bench|seat", re.I)
TUCK_MAX = 0.20   # (2026-09-22: was 0.30)
PORCHISH = re.compile(r"porch|veranda|stoop|balcony|marquee|portico|"
                      r"pediment", re.I)
PORCH_MAX = 0.30
# Wheels seat INTO wheel wells (car bodies) and into ground ruts.
WHEELISH = re.compile(r"wheel|tire|tyre", re.I)
WHEEL_MAX = 0.30
# Offerings LEAN on what they honor — a wreath hung on a marker, a
# posy laid against a vault base. Shallow contact only.
OFFERINGISH = re.compile(r"wreath|posy|bouquet|garland|flower|petal|stem", re.I)
OFFERING_MAX = 0.20   # stems stand IN their vases
# Flexible lines (cords, ropes, chains) and draped fabric CONFORM to
# whatever they cross or lie on — shallow interpenetration is the
# proxy geometry's way of touching.
FLEXISH = re.compile(r"wire|cable|cord|cord_|rope|chain|towel|rag|"
                     r"rag_|cloth|blanket|quilt|comforter|drape|linen|banner|"
                     r"pennant|festoon|valance|curtain|blind|slat|sock|laundry|shirt|jacket|"
                     r"strap|beanbag|paper\b|twine|bag\b|trashbag|pricetag|tag\b", re.I)
FLEX_MAX = 0.15   # (2026-09-22: was 0.30)
# (2026-12-21, the user, of Sam's east drape through the window stool:
# "objects going through other objects") HUNG fabric here is a rigid box —
# it does not conform. Against anything but the wall it hangs on, its rod,
# its hardware and other fabric, a curtain may only kiss (2 cm), whatever
# the other object is — no later rule excuses it.
CURTAINISH = re.compile(r"curtain|valance|sheer|^drape(?!d)|_drape(?!d)_", re.I)
CURTAIN_HW = re.compile(r"rod\b|rod_|bracket|hook|ring|finial|track|tieback", re.I)
CURTAIN_KIN = re.compile(r"rod|bracket|hook|ring|finial|track|rail|tieback|curtain|drape|sheer|valance|"
                         r"blind|shade|cloth|fabric|wall|ceiling|header|soffit|cornice|casing|"
                         r"jamb|trim|molding|moulding|glass|pane|band\b|band_|"
                         r"carcass|cabinet|coax|cable|cord|wire", re.I)


def _hung(n):
    """a curtain's FABRIC (not its rod or hardware)"""
    return bool(CURTAINISH.search(n)) and not CURTAIN_HW.search(n)
CURTAIN_MAX = 0.02
# Landscaping features are mounded soft dirt — poles, hydrants,
# signs and wheels sink into berms and beds by planting/parking.
BERMISH = re.compile(r"berm|mulch|planter|plantstrip|flower_bed|_bed\b|hill", re.I)
BERM_MAX = 0.65
# A steamboat funnel passes THROUGH every deck and roof above it by
# construction (the diner's riverboat superstructure). Only excused
# when paired with a deck/roof — a soda-stack pyramid never is.
STACKISH = re.compile(r"\bstack|funnel|flue", re.I)
DECKISH = re.compile(r"deck|slab|ceil", re.I)
# Distant backdrop scenery is COMPOSED, not placed — far-bank
# buildings absorb their trees, hills overlap each other. Both
# names must be backdrop-class; a near object in a far one still
# reports.
BACKDROPISH = re.compile(r"oppo|far_|far\b|farhill|farpole|skyline|neardeep|_mass\b|"
                         r"distant|backdrop|horizon|shore|billboard|"
                         r"ground_(port|starboard|north|south)|north_house|"
                         r"south_(house|warehouse|tank|crane|refstack)|north_church", re.I)
# Stair members rise THROUGH the floor/ceiling plane at the
# stairwell (the audit sees solid slabs, not the opening).
STAIRISH = re.compile(r"baluster|newel|handrail|stringer|banister", re.I)
# Mounted light fixtures hang FROM / clamp ONTO their support.
LAMPISH = re.compile(r"lamp|shade\b|sconce", re.I)
LAMP_MAX = 0.20


# Names recorded from raw-mesh helpers (bounding boxes of arbitrary
# meshes — terrain-following paths, ponds, ramps). Fine for the ray
# audits, meaningless for box-vs-box overlap: a sloped 50 m ribbon's
# bbox "clips" everything under it. The overlap check skips them.
MESH_NAMES = set()
# vendored spheres: name -> (centre, radius), for the sphere-aware test
SPHERES = {}


def record_builder(path):
    """Record geometry from a builder, catching BOTH the shared
    _props helpers (via the audit stubs) and vendored local
    make_box/make_cyl definitions (by rebinding build_* globals)."""
    A.BOXES.clear()
    A.TRUE_BOXES.clear()
    MESH_NAMES.clear()
    A.RAW_IMPRECISE.clear()
    SPHERES.clear()
    # (2026-11-09) the ceiling grids fixtures snap to (safety.on_ceiling_grid)
    # are this builder's alone — one set's grid leaked into the next
    _saf = sys.modules.get("_props.safety")
    if isinstance(getattr(_saf, "CEILING_GRIDS", None), list):
        _saf.CEILING_GRIDS.clear()
    src = open(path).read()
    src = re.sub(r"^if __name__.*$[\s\S]*", "", src, flags=re.M)
    A.use_kits(src)
    g = {"__name__": "_overlap_probe", "__file__": path}
    mod_dir = os.path.dirname(path)
    if mod_dir not in sys.path:
        sys.path.insert(0, mod_dir)
    try:
        exec(compile(src, path, "exec"), g)
    except Exception as e:
        return None, "%s: %s" % (type(e).__name__, e)

    def _keep_slabs(ns, rec):
        """(pass 393) harmony_terrain's `_make_box_local` also REGISTERS
        every "*Slab" box in its FLOOR_SLABS (stand_z() stands people on
        them). The recorder replaces the helper, so it keeps that side
        effect, or every gate measures the shopkeepers at ground level."""
        reg = ns.get("FLOOR_SLABS")
        if not isinstance(reg, list):
            return rec

        def w(name, center, size, *a, **k):
            if str(name).endswith("Slab"):
                cx, cy, cz = (float(c) for c in center)
                hx, hy, hz = (abs(float(v)) / 2.0 for v in size)
                reg.append((cx - hx, cy - hy, cx + hx, cy + hy, cz + hz))
            return rec(name, center, size, *a, **k)
        return w

    def rec_box(name, center, size, base_color=None, *a, **k):
        A.BOXES.append((str(name), tuple(float(c) for c in center),
                        tuple(abs(float(s)) / 2.0 for s in size)))
        A.TRUE_BOXES.add(str(name))
        return A._obj_stub(name)

    def rec_cyl(name, center, radius, height, base_color=None,
                segments=8, axis='Z', *a, **k):
        r, h = abs(float(radius)), abs(float(height))
        half = {'Z': (r, r, h / 2), 'Y': (r, h / 2, r),
                'X': (h / 2, r, r)}.get(str(axis).upper(), (r, r, h / 2))
        A.BOXES.append((str(name), tuple(float(c) for c in center), half))
        if str(axis).upper() == 'Z':
            A.Z_CYLS.add(str(name))
        return A._obj_stub(name)

    def rec_mesh(name, verts, faces=None, base_color=None, *a, **k):
        # raw-mesh helpers (harmony_terrain's _finalize_mesh: the Highway 9
        # ribbons, guardrails, gantries — 2026-09-07, the "highway9 recorder
        # gap": six presets audited against nothing) → the verts' bbox
        try:
            xs = [float(v[0]) for v in verts]; ys = [float(v[1]) for v in verts]; zs = [float(v[2]) for v in verts]
        except Exception:
            return A._obj_stub(name)
        if not xs:
            return A._obj_stub(name)
        c = ((max(xs) + min(xs)) / 2.0, (max(ys) + min(ys)) / 2.0, (max(zs) + min(zs)) / 2.0)
        h = (max(0.005, (max(xs) - min(xs)) / 2.0), max(0.005, (max(ys) - min(ys)) / 2.0), max(0.005, (max(zs) - min(zs)) / 2.0))
        A.BOXES.append((str(name), c, h))
        MESH_NAMES.add(str(name))
        if not A.box_is_shape(verts):          # (pass 422) for the gates that read the cache
            A.RAW_IMPRECISE.add(str(name))
        return A._obj_stub(name)

    if "make_box" in g:
        g["make_box"] = rec_box
    if "make_cyl" in g:
        g["make_cyl"] = rec_cyl
    if "_finalize_mesh" in g:
        g["_finalize_mesh"] = rec_mesh
    # harmony_terrain vendors same-signature local helpers under
    # distinct names — without these hooks its 6 highway9 presets
    # audited against ZERO recorded geometry.
    if "_make_box_local" in g:
        g["_make_box_local"] = _keep_slabs(g, rec_box)
    if "_make_cyl_local" in g:
        g["_make_cyl_local"] = rec_cyl

    # (2026-12-24) a builder on the real kits that groups its parts with
    # `with one("Mower"):` names each part for its group here (Mower_Wheel),
    # as the joined mesh in the GLB is: "Wheel" alone told a gate nothing
    if A.KITS_MARK in src and callable(g.get("one")):
        @contextlib.contextmanager
        def rec_one(name, *a, **k):
            n0 = len(A.BOXES)
            yield
            for i in range(n0, len(A.BOXES)):
                b = A.BOXES[i]
                if b[0].startswith(str(name)):
                    continue
                full = "%s_%s" % (name, b[0])
                for tags in (A.TRUE_BOXES, A.RAW_IMPRECISE, A.Z_CYLS, MESH_NAMES):
                    if b[0] in tags:
                        tags.add(full)
                A.BOXES[i] = (full, b[1], b[2])
        g["one"] = rec_one

    # Vendored SPHERE helpers (2026-09-23, the "sphere recorder gap"):
    # the diner's 27 make_sphere_low calls (door bell, expo bell, lamp
    # shades, finials), riverfront's make_sphere, the roberts house's
    # bird and knobs — built straight through bpy, so every gate had
    # measured the set without them. A sphere records as its cube.
    def rec_sphere(name, center, radius, *a, **k):
        r = abs(float(radius))
        cc = tuple(float(c) for c in center)
        A.BOXES.append((str(name), cc, (r, r, r)))
        SPHERES[str(name)] = (cc, r)
        return A._obj_stub(name)

    for sph in ("make_sphere_low", "make_sphere", "_make_sphere_low",
                "_make_sphere_low_local"):
        if sph in g:
            g[sph] = rec_sphere
    for noop_name in ("export_glb", "clear_scene"):
        if noop_name in g:
            g[noop_name] = lambda *a, **k: None

    # Builders that IMPORT other build_* modules (graustark pulls
    # build_harmony_terrain and build_riverfront) run most of their
    # geometry inside the imported module's namespace, which the
    # g-rebinds above never touch — graustark recorded 114 of its
    # thousands of objects this way for its whole audited life.
    # Patch every imported build_* module's helpers too.
    for mod_name, mod in list(sys.modules.items()):
        if not mod_name.startswith("build_") or mod is None:
            continue
        for attr, repl in (("make_box", rec_box), ("make_cyl", rec_cyl),
                           ("_make_box_local", _keep_slabs(vars(mod), rec_box)),
                           ("_make_cyl_local", rec_cyl),
                           ("_finalize_mesh", rec_mesh)):
            if hasattr(mod, attr):
                setattr(mod, attr, repl)
        for nn in ("export_glb", "clear_scene"):
            if hasattr(mod, nn):
                setattr(mod, nn, lambda *a, **k: None)

    def _rebound(fn):
        return types.FunctionType(fn.__code__, g, fn.__name__,
                                  fn.__defaults__)

    # Run the builder's CANONICAL entrypoint. Calling every build_*
    # alphabetically mis-runs composite builders — kwik_stop's
    # polish passes executed out of order produced 291 phantom
    # pairs. main() is the same sequence Blender runs.
    err = None
    if "main" in g and callable(g.get("main")):
        # main() calls module-level names, which resolve through g —
        # the vendored make_box/export_glb patches above apply.
        try:
            _rebound(g["main"])()
        except Exception as e:
            err = "main(): %s: %s" % (type(e).__name__, e)
    if err or "main" not in g:
        # Fallback sweep: run each build_* individually to recover
        # coverage past the failure point. Name-dedupe (first emit
        # wins) keeps main()'s canonical placements where both ran.
        for fname in sorted(g):
            fn = g[fname]
            if fname.startswith("build_") and callable(fn) and \
                    getattr(fn, "__code__", None) is not None:
                try:
                    _rebound(fn)()
                except Exception:
                    pass
    MESH_NAMES.update(A.RAW_IMPRECISE)     # (pass 421) a curved street piece's box is not its shape
    return list(A.BOXES), err


def overlaps(boxes):
    # Dedupe BY NAME, first emit wins: aggregate build_all()-style
    # functions re-run their children when we call every build_*,
    # and parameterized/seeded placement can re-emit the same name
    # at a shifted position — a phantom copy that pair-checks
    # against the real one. In an actual Blender run duplicate
    # names can't coexist (auto-.001 rename), so name-dedupe is
    # faithful to the real scene.
    seen = set()
    unique = []
    for b in boxes:
        if b[0] not in seen:
            seen.add(b[0])
            unique.append(b)
    boxes = unique
    # Classify each NAME once. The original pass re-ran the whole
    # regex battery per PAIR — fine at a few hundred objects, but
    # once the recorder stubs let riverfront's main() run to
    # completion it emits 4.6k boxes (~10M pairs) and the audit sat
    # for minutes. Flags are per-object properties; hoist them.
    ann = []
    for n, c, h in boxes:
        # Rooftop fixtures are named Roof_<Building>_... — strip the
        # Roof_ prefix for the assembly token so a building's own
        # HVAC/vents/ducts pair with it as same-assembly.
        # 2026-09-22 (user: "objects inside other objects"): the
        # assembly token used to be the FIRST name segment alone, so
        # Aisle_2 sitting bodily inside Aisle_0 was "the same
        # assembly". When the second segment is an INDEX (Aisle_0,
        # Cooler_3) it now joins the key — siblings of an indexed
        # family pair no more. A kit's own parts (Radiator_Fin_4 x
        # Radiator_Body, Spinner_Tier_1 x Spinner_Pole) still do.
        toks = n.split("_")
        if toks[0].lower() == "roof" and len(toks) >= 3:
            toks = toks[1:]
        first = toks[0]
        if len(toks) >= 2 and re.fullmatch(r"-?\d+", toks[1]):
            first = toks[0] + "_" + toks[1]
        # 2026-09-23: the index rule wanted >= 3 segments, so a family
        # member named with two (Aisle_0, Drum_0) keyed as its bare
        # family — Aisle_0 and Aisle_2 were one assembly, and Drum_0 was
        # a stranger to its own Drum_0_band. And the index is not always
        # second: NapkinDispenser_8 owns NapkinDispenser_Slot_8. A second
        # key — first segment + every index in the name — joins a part
        # to its numbered whole wherever the number sits — but only for
        # a BARE numbered whole (X_N), or EndCap_Box_1 would claim
        # EndCap_-1_Upright_1 by its upright's own index. (Signed ±1
        # tokens are sides, not indices.) A bare whole (Gravel_1) still
        # pairs with its family's un-numbered parts (Gravel_Rut_+1) as it
        # did before, so nothing the old key excused is newly seen except
        # the two-segment siblings it was blind to.
        idx = frozenset(t for t in toks[1:] if re.fullmatch(r"\d+", t))
        bare = toks[1] if (len(toks) == 2 and re.fullmatch(r"-?\d+", toks[1])) else None
        first = (first, idx, toks[0], bare)
        ann.append((
            n, c, h,
            n.rsplit("_", 1)[0], first,
            bool(NONSOLID.search(n)), bool(BURIEDISH.search(n)),
            bool(PLANTISH.search(n)), bool(ROCKISH.search(n)),
            bool(CROWNISH.search(n)), bool(WALLISH.search(n)),
            bool(CONTAINERISH.search(n)), bool(SURFACEISH.search(n)),
            bool(STRUCTISH.search(n)), bool(ROOFISH.search(n)),
            bool(PORCHISH.search(n)),
            bool(STACKISH.search(n)), bool(DECKISH.search(n)),
            bool(SEATISH.search(n)), bool(WHEELISH.search(n)),
            bool(OFFERINGISH.search(n)), bool(FLEXISH.search(n)),
            bool(BERMISH.search(n)), bool(STAIRISH.search(n)),
            bool(LAMPISH.search(n)), bool(BACKDROPISH.search(n)),
        ))
    # Sweep-and-prune on x: sorted by min-x, the inner scan breaks at
    # the first box that starts past this one's max-x — every later
    # box starts even further right, so no x-overlap is possible.
    ann.sort(key=lambda b: b[1][0] - b[2][0])
    hits = []
    for i in range(len(ann)):
        (n1, c1, h1, p1l, p1f, ns1, bu1, pl1, rk1, cr1, wa1,
         co1, su1, st1, rf1, po1, sk1, dk1, se1, wh1, of1, fx1, bm1,
         sr1, lp1, bd1) = ann[i]
        xmax1 = c1[0] + h1[0]
        for j in range(i + 1, len(ann)):
            (n2, c2, h2, p2l, p2f, ns2, bu2, pl2, rk2, cr2, wa2,
             co2, su2, st2, rf2, po2, sk2, dk2, se2, wh2, of2, fx2, bm2,
             sr2, lp2, bd2) = ann[j]
            if c2[0] - h2[0] > xmax1:
                break
            if (p1l == p2l or p1f[0] == p2f[0]
                    or (p1f[2] == p2f[2] and (
                        (p1f[3] is not None and (not p2f[1] or p1f[3] in p2f[1]))
                        or (p2f[3] is not None and (not p1f[1] or p2f[3] in p1f[1]))))):
                continue
            l1, l2 = n1.lower(), n2.lower()
            # (2026-12-21) a hung curtain against anything not its kin — judged
            # before every excuse below (the window STOOL is "window", which
            # NONSOLID passes as glass)
            if (_hung(n1) and not CURTAIN_KIN.search(n2)) or \
                    (_hung(n2) and not CURTAIN_KIN.search(n1)):
                cpen = [(h1[ax] + h2[ax]) - abs(c1[ax] - c2[ax]) for ax in range(3)]
                if min(cpen) > CURTAIN_MAX:
                    hits.append((min(cpen), n1, n2, tuple(cpen)))
                continue
            if ns1 or ns2:
                continue
            if bu1 or bu2:
                continue
            if bd1 and bd2:
                continue
            # A vessel's own superstructure joins itself — decks on
            # walls, stacks through cabins, gangways into hulls (the
            # riverfront sternwheeler is one machine).
            l1, l2 = n1.lower(), n2.lower()
            VESSEL = ("dr_", "sc_", "ph_", "pw_", "saloon", "hurricane",
                      "boiler", "gangway", "paddle", "hull", "boat",
                      "stack", "pilot")
            # (pass 437, the user: "riverboat wheel cutting through deck") except the
            # paddle wheel's TURNING parts: they sweep a circle, and a blade 0.4 m into
            # the boiler deck passed as "the machine joining itself"
            mov1 = re.match(r"pw_(blade|rim|spoke|brace)", l1) is not None
            mov2 = re.match(r"pw_(blade|rim|spoke|brace)", l2) is not None
            if mov1 != mov2 and not (l1.startswith("pw_") and l2.startswith("pw_")):
                pass
            elif any(l1.startswith(v) or ("_" + v) in l1 for v in VESSEL) and \
                    any(l2.startswith(v) or ("_" + v) in l2 for v in VESSEL):
                continue
            # Terrain meets water meets bank — grounds, rivers,
            # bayous, shores and docks all interlock at the edge.
            WATERY = ("ground", "river", "bayou", "shore", "bank",
                      "dock", "quay", "boat", "pier")
            # (pass 475) the sea and the terrain it washes are wet too —
            # highway_101's Pacific meets its headland's cliffs by design
            # (whole words: "sea" is in "seat")
            if (any(w in l1 for w in WATERY) or WET_WORD.search(l1)) and \
                    (any(w in l2 for w in WATERY) or WET_WORD.search(l2)):
                continue
            # (pass 475) a TERRAIN TILE (locale_geometry_audit records a big
            # heightfield as ~16 m tiles spanning their corners' heights) is
            # a box over a slope: a decal, crack or pothole lying on the
            # ground inside it is on the surface, not through it — flat
            # things in their slab are buried_flat_audit's to judge
            # (a decal pitched to a road's grade records a taller box: named
            # paint, cracks and patches up to 0.25 m of grade pass too)
            if (TERRAIN_TILE.search(n1) and (h2[2] <= 0.015 or (h2[2] <= 0.25 and DECAL_WORD.search(n2)))) or \
                    (TERRAIN_TILE.search(n2) and (h1[2] <= 0.015 or (h1[2] <= 0.25 and DECAL_WORD.search(n1)))):
                continue
            if pl1 and pl2:
                continue
            if rk1 and rk2:
                continue
            # Vegetation rooted in / draped over rock and walls grows
            # THROUGH them by nature — any depth.
            if (pl1 or cr1) and (wa2 or rk2):
                continue
            if (pl2 or cr2) and (wa1 or rk1):
                continue
            # Rock formations root INTO the ground plane; gorge and
            # cliff walls descend below grade through terrain sheets.
            if (rk1 and wa2) or (rk2 and wa1):
                continue
            # Containment: a small object whose center sits inside a
            # container-named object is contents, not clipping
            # (propane tanks in their cage, sixpacks in the fridge).
            # 2026-09-22: "small" is now enforced — the contents must
            # be under 1 m in every dimension and fit the container.
            # A 1.6 m bakery counter whose centre fell inside the
            # deli CASE, and a checkout lane inside the meat CASE,
            # both passed as "contents".
            if co1 and max(h2) <= CONTENT_MAX_HALF and \
                    all(abs(c2[ax] - c1[ax]) < h1[ax] and
                        h2[ax] <= h1[ax] + 0.05 for ax in range(3)):
                continue
            if co2 and max(h1) <= CONTENT_MAX_HALF and \
                    all(abs(c1[ax] - c2[ax]) < h2[ax] and
                        h1[ax] <= h2[ax] + 0.05 for ax in range(3)):
                continue
            # Pallet-jack forks ENTER pallets — that is their job.
            if ("fork" in l1 and "pallet" in l2) or \
                    ("fork" in l2 and "pallet" in l1):
                continue
            pen = []
            ok = True
            for ax in range(3):
                o = (h1[ax] + h2[ax]) - abs(c1[ax] - c2[ax])
                if o <= EPS:
                    ok = False
                    break
                pen.append(o)
            if not ok:
                continue
            depth = min(pen)
            # A sphere is recorded as its cube; judge it as a sphere
            # (2026-09-23). A grass tuft outside a canopy's ball but
            # inside its cube is not a clip; a lamp globe inside the
            # ball is, and reports the true depth.
            s1, s2 = SPHERES.get(n1), SPHERES.get(n2)
            if s1 or s2:
                if s1 and s2:
                    sp = s1[1] + s2[1] - math.dist(s1[0], s2[0])
                else:
                    (sc, sr), (bc, bh) = (s1, (c2, h2)) if s1 else (s2, (c1, h1))
                    q = [max(bc[i] - bh[i], min(sc[i], bc[i] + bh[i])) for i in range(3)]
                    sp = sr - math.dist(sc, q)
                if sp <= EPS:
                    continue
                if sp < depth:   # keep the axis: later rules read pen.index(depth)
                    pen[pen.index(depth)] = sp
                    depth = sp
            # Things STAND IN the ground: a foundation sinks to any
            # depth as long as the object rises proud of the ground
            # sheet's surface (warehouses on the port land, bridge
            # piers, church towers). Any axis — proud is the test.
            if True:
                grounded = False
                for (na, ca, ha), (nb, cb, hb) in (
                        ((n1, c1, h1), (n2, c2, h2)),
                        ((n2, c2, h2), (n1, c1, h1))):
                    la = na.lower()
                    if ("ground" in la or la.endswith("land") or
                            "_field" in la or la.startswith("field_") or      # a ditch field is terrain (2026-10-25)
                            "terrain" in la or "road" in la or
                            "asphalt" in la or "sidewalk" in la or
                            "path" in la or "deck" in la or
                            "floor" in la or la.endswith("_slab")) and \
                            cb[2] + hb[2] > ca[2] + ha[2] + 0.5:
                        grounded = True
                        break
                if grounded:
                    continue
            # Two decks MEET (the lighthouse pier lands on the
            # keeper's platform) — a construction join.
            if depth <= 0.30 and DECKISH.search(n1) and DECKISH.search(n2):
                continue
            # A bridge pier rises through the sidewalk at its
            # abutment by construction.
            if depth <= 0.75 and "pier" in (n1 + n2).lower() and \
                    (wa1 or wa2):
                continue
            # Report floor: contact artifacts (books against the case
            # back, a jacket draped on a bench, a phone seated on a
            # desk) all land under 4cm. Every confirmed-real clip so
            # far (gas station, faust, foxhole) was 0.05m+.
            if depth <= 0.04:
                continue
            if (wa1 or wa2) and depth <= EMBED_MAX:
                continue
            # Contents PRESS into their container's walls even when
            # their centers sit outside it (ice blocks proud of the
            # freezer, gum boxes on the checkout rack lip).
            if depth <= 0.15 and (co1 or co2):   # (2026-09-22: was 0.25)
                continue
            # TWO wall-class surfaces joining (partition into stall
            # wall, floor meeting wall, trim into facade) overlap by
            # a full member thickness at every corner and T-join.
            if wa1 and wa2 and depth <= 0.30:
                continue
            # An OPENING is installed IN its wall — a mullioned
            # window assembly (glass, warm tint, frame, mullions)
            # occupies the wall's whole thickness and runs past the
            # rough opening on every side. Only excused against
            # wall-class geometry; a window inside the FRIDGE still
            # reports. (Widened 2026-08-12 when _props.structure
            # began recording for real: openings had been invisible.)
            OPENING = ("window", "_win", "door", "sash", "pane",
                       "mullion", "transom", "sill")
            if (any(o in l1 for o in OPENING) or
                    any(o in l2 for o in OPENING)) and (wa1 or wa2):
                continue
            # Seat tucked under its work surface.
            if depth <= TUCK_MAX and ((se1 and su2) or (se2 and su1)):
                continue
            if depth <= SEAT_MAX and pen.index(depth) == 2 and \
                    (su1 or su2):
                continue
            # Furniture KISS: work surfaces stand pressed against
            # their neighbors (tables against the sideboard, the
            # expo counter against the booth) up to a trim depth.
            if depth <= 0.14 and (su1 or su2):
                continue
            # FITTED CABINETRY backs into its wall. A counter run is
            # authored from the wall's centerline, so a 0.6m-deep
            # counter reads as ~0.3 "inside" the plaster — and its
            # back is hidden by that wall in every frame. Only
            # against wall-class geometry, and only for the built-in
            # vocabulary. (2026-08-12: this class appeared the moment
            # _props.structure's walls became visible.)
            FITTED = ("counter", "kitch", "cabinet", "credenza",
                      "vanity", "backbar", "worktop", "casework")
            if depth <= 0.40 and (wa1 or wa2) and \
                    (any(f in l1 for f in FITTED) or
                     any(f in l2 for f in FITTED)):
                continue
            # Fixture BASES / kick plates abut where runs meet — a
            # store's gondola ends touch its produce island and its
            # queue stanchions stand against an aisle end.
            if depth <= 0.22 and (("_base" in l1 or "_kick" in l1) or
                                  ("_base" in l2 or "_kick" in l2)):
                continue
            if st1 and st2:
                continue
            if depth <= 0.40 and ((st1 and rf2) or (st2 and rf1)):
                continue
            # A rope/wire/pole ENDPOINT buried a few cm in whatever
            # anchors it is a fastening, not a clip (0.15 = one
            # gate-pier face; fence balusters land at 0.13).
            if depth <= 0.15 and (st1 or st2):
                continue
            # A framing MEMBER BEARS INTO the wall it lands on — a
            # storefront header spanning wall to wall, a porch knee
            # brace against the house, a post pocketed in plaster.
            # One wall thickness (0.20) plus a little.
            if depth <= 0.24 and ((st1 and wa2) or (st2 and wa1)):
                continue
            # Porches, balconies, porticos TUCK INTO their building's
            # facade by construction.
            if depth <= 0.35 and (po1 or po2):
                continue
            # Wheels seat into wheel wells and ground ruts.
            if depth <= WHEEL_MAX and (wh1 or wh2):
                continue
            # Offerings lean on what they honor.
            if depth <= OFFERING_MAX and (of1 or of2):
                continue
            # Flexible lines + draped fabric conform to what they touch.
            if depth <= FLEX_MAX and (fx1 or fx2):
                continue
            # A cord/cable RUNS INTO the wall it disappears behind —
            # any depth, because the run is hidden from there on.
            if (fx1 and wa2) or (fx2 and wa1):
                continue
            # Planted/parked into landscaping mounds.
            if depth <= BERM_MAX and (bm1 or bm2):
                continue
            # A post standing in a hedge/planting is planted, not
            # clipping (mailboxes in hedges, stakes in beds, shack
            # stilts among cypress root flares).
            if depth <= 0.45 and ((pl1 and st2) or (pl2 and st1)):
                continue
            # A tree crown over a roofline is natural adjacency —
            # canopies hang over eaves everywhere trees stand near
            # buildings. Trunks and buttresses are NOT excused.
            if (cr1 and rf2) or (cr2 and rf1):
                continue
            # Roof members JOIN each other — gables rise from roof
            # planes, eaves meet at hips and valleys.
            if rf1 and rf2:
                continue
            # Pillows and cushions nestle into sleepers and sofas.
            if depth <= 0.12 and ("pillow" in n1.lower() or
                                  "pillow" in n2.lower() or
                                  "cushion" in n1.lower() or
                                  "cushion" in n2.lower()):
                continue
            # A swing rope hangs THROUGH the canopy from its branch.
            if (cr1 and fx2) or (cr2 and fx1):
                continue
            # Stones in a creek or path bed are set INTO the ground, and a
            # lawn sprinkler head is flush in its lawn (2026-09-24 — named
            # narrowly: a "stone" alone could be a wall or a headstone, and
            # a ceiling sprinkler is still judged against its ceiling).
            if any(t in l1 or t in l2 for t in ("creek_stone", "river_stone", "stepping_stone", "steppingstone", "crick_rock")) and \
                    any(g in l1 or g in l2 for g in ("floor", "ground", "bank", "bed", "dirt", "grass", "lawn", "field")):
                continue
            if ("sprinkler" in l1 and "lawn" in l2) or ("sprinkler" in l2 and "lawn" in l1):
                continue
            # A far horizon band is set a few cm into the ground or sea it
            # stands on (2026-09-24: the far-band kit grounds its bands now).
            if depth <= 0.10 and (("far" in l1 and any(g in l2 for g in ("ground", "gravel", "sea", "lawn", "grass", "sand", "dirt", "water", "field", "lot"))) or
                                  ("far" in l2 and any(g in l1 for g in ("ground", "gravel", "sea", "lawn", "grass", "sand", "dirt", "water", "field", "lot")))):
                continue
            # Driftwood half-buried in sand; a chapel's floor slab set into
            # its earth mound (2026-09-24, named narrowly).
            if ("driftwood" in l1 and "sand" in l2) or ("driftwood" in l2 and "sand" in l1):
                continue
            if ("floor_slab" in l1 and "mound" in l2) or ("floor_slab" in l2 and "mound" in l1):
                continue
            # A tank's collar rings its tank.
            if depth <= 0.10 and ("collar" in l1 or "collar" in l2):
                continue
            # Closet tools lean together. (2026-09-24: this used to excuse
            # a broom or mop against ANYTHING to 20 cm — the kwik stop's
            # broom stood through the break bench unseen. Tool against tool
            # only now.)
            _TOOLS = ("broom", "mop_", "squeegee")
            if depth <= 0.20 and any(t in l1 for t in _TOOLS) and any(t in l2 for t in _TOOLS):
                continue
            # Cues lean against whatever is behind them.
            if depth <= 0.10 and ("cue" in n1.lower() or
                                  "cue" in n2.lower()):
                continue
            # Ducts run pressed along bands/soffits.
            if depth <= 0.15 and ("duct" in n1.lower() or
                                  "duct" in n2.lower()):
                continue
            # Funnel/stack through the decks and roofs above it.
            if (sk1 and (rf2 or dk2)) or (sk2 and (rf1 or dk1)):
                continue
            # Stair balustrade through the floor/ceiling plane at
            # the (uncut) stairwell opening.
            if depth <= 0.40 and ((sr1 and (wa2 or dk2)) or
                                  (sr2 and (wa1 or dk1))):
                continue
            # WALL-MOUNTED HARDWARE is fastened THROUGH its
            # surface: a bug zapper, a clock on a pegboard, a
            # thermostat, an extinguisher bracket, a vent register.
            # The mount plate is inside the wall by design.
            MOUNTED = ("zap", "clock", "thermostat", "extinguish",
                       "bracket", "register_vent", "vent_", "hook",
                       "hanger", "dispenser", "alarm", "meter")
            if depth <= 0.22 and (wa1 or wa2 or
                                  "pegboard" in l1 or "pegboard" in l2) \
                    and (any(k in l1 for k in MOUNTED) or
                         any(k in l2 for k in MOUNTED)):
                continue
            # Mounted fixtures clamp onto their support.
            if depth <= LAMP_MAX and (lp1 or lp2):
                continue
            # A neon sign's letters are mounted THROUGH its wall
            # box (the tube passes into the raceway).
            if depth <= 0.30 and ("neon" in l1 or "neon" in l2) and \
                    (wa1 or wa2):
                continue
            # A tipped-over chair lies partly below the floor plane
            # in a proxy pose — the floor hides it either way.
            if ("tipped" in l1 or "tipped" in l2) and (wa1 or wa2):
                continue
            # A hold shelf hangs off the back of its counter.
            if depth <= 0.40 and (("hold_shelf" in l1 or "hold_shelf" in l2)
                                  and (su1 or su2)):
                continue
            # Tickets/cards/neon tucked into or mounted on a mirror
            # frame — the classic backbar collage.
            if depth <= 0.10 and ("mirror" in n1.lower() or
                                  "mirror" in n2.lower()):
                continue
            # Objects stored on/against a shelf press into its
            # boards and neighbors.
            if depth <= 0.10 and ("shelf" in n1.lower() or
                                  "shelf" in n2.lower()):
                continue
            # A pew's contents (briefs, folders, cups) lean against
            # its back and seat.
            if depth <= 0.20 and ("pew" in n1.lower() or
                                  "pew" in n2.lower()):
                continue
            # Built-ins meet the ceiling.
            if depth <= 0.25 and ("ceil" in n1.lower() or
                                  "ceil" in n2.lower()):
                continue
            # A crown is an amorphous leaf mass — 35cm of foliage
            # against any surface reads as touching, not clipping.
            # Deeper crown burial still reports.
            if depth <= 0.35 and (cr1 or cr2):
                continue
            # Soft foliage nestles around whatever sits in it
            # (aquarium plants against the frog's log).
            if depth <= 0.15 and (pl1 or pl2):
                continue
            hits.append((depth, n1, n2, tuple(pen)))
    hits.sort(reverse=True)
    return hits


BASELINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "overlap_baseline.json")

# (2026-11-03) Families of one set that never share a view: a view that
# shows one strips the other (Background3D "strip"), and the first is
# tagged to that view alone (a tagged empty owns it). Pairs across them are
# not clips. Each entry names the builder, the two name prefixes, and the
# view that makes them exclusive (checked: its strip list must hold the
# second prefix's parts).
EXCLUSIVE = {
    # vol1 ch11's all-night drugstore: the lot is water in drugstore_purgatory
    "pharmacy": [("Purg_", "Out_", "drugstore_purgatory")],
    # vol7 ch20: the bowls stand on the crate where ch14's brush jar stood (both crowd views strip it)
    "salty_tome_interior": [("Ch20_", "Brush_Jar", "salty_tome_gather")],
}


_STRIP_OK = {}


# (2026-11-09) PIERCE: a thing's CONTENTS through a thin board. Maya's
# books stood through their shelf, the bindery's top row through the case
# top, a box through the closet's lowest shelf — and none of them was
# ever reported: a book crossing a 2 cm board overlaps it by the board's
# thickness, under every depth floor above (4 cm; 10 cm for anything named
# shelf). This asks the other question: does the part come out of BOTH
# faces of the board, inside its outline?
PIERCE_PLATE = re.compile(r"shelf|shelv|board|plank|tray|sill|_top\b|top$|_top_|tabletop|counter|lid|deck", re.I)
PIERCE_CONTENT = re.compile(r"book|binder|box|game|record|album|bottle|can_|_can|jar|cup|mug|vase|toy|jug|"
                            r"carton|tin_|folder|magazine|comic|paperback|vhs|tape|cassette|cd_|dvd|photo|"
                            r"figurine|trophy|candle|plant|pot_|_pot|basket|bin_", re.I)
PIERCE_NOT = re.compile(r"wear_|cloth|vine|twine|liquid|tint|crown|outlet|wheel|case\b|_case|bookcase|"
                        r"bookshelf|back$|_back\b|body|cabinet|rack|kiosk|frame|head|foot|end|lid|outline|"
                        r"stock_game_box|wall|floor|ceil|post|pole|leg|rail|bracket|support|side|cord|wire|"
                        r"cable|pipe|tube|rope|strap|chain", re.I)


def pierces(boxes):
    out = []
    plates = [b for b in boxes if PIERCE_PLATE.search(b[0]) and not b[0].startswith("Wear_")
              and not re.search(r"wall|floor|ground|road|roof", b[0], re.I)]
    contents = [b for b in boxes if PIERCE_CONTENT.search(b[0]) and not PIERCE_NOT.search(b[0])]
    for p in plates:
        pc, ph = p[1], p[2]
        t = min(range(3), key=lambda i: ph[i])
        others = [i for i in range(3) if i != t]
        if ph[t] > 0.03 or any(ph[i] < 3 * ph[t] for i in others):
            continue
        lo, hi = pc[t] - ph[t], pc[t] + ph[t]
        for b in contents:
            if b is p:
                continue
            bc, bh = b[1], b[2]
            if max(bh) >= 1.0 or not (bc[t] - bh[t] < lo - 0.01 and bc[t] + bh[t] > hi + 0.01):
                continue
            ov = 1.0
            for i in others:
                o = min(pc[i] + ph[i], bc[i] + bh[i]) - max(pc[i] - ph[i], bc[i] - bh[i])
                if o <= 0.005:
                    ov = 0.0
                    break
                ov *= o
            if ov >= 0.3 * (2 * bh[others[0]]) * (2 * bh[others[1]]):
                d = min(lo - (bc[t] - bh[t]), (bc[t] + bh[t]) - hi)
                out.append((d, p[0], b[0], ["pierces"]))
    return out


# (2026-11-09) BURIED: a thin detail — a sign, poster, plaque, letter,
# frame, clock hand — wholly inside another solid is never seen from
# anywhere. 158 were (the Kwik Stop and Gas&Go brand panels inside their
# walls, a riverboat's 32 saloon windows, a studio's 46 photo books inside
# a solid "shelf", the diner's door plaques inside their lintels). Read
# between plain boxes only: a cylinder's, sphere's or sloped quad's box is
# only its bounds.
BURY_DETAIL = re.compile(r"poster|sign|letter|text|label|decal|photo|picture|frame|plaque|placard|calendar|"
                         r"menu|map|print|flyer|note|sticker|logo|neon|number|clock|mirror|painting|banner", re.I)
BURY_HOSTNOT = re.compile(r"glass|pane|window|water|liquid|fog|glow|light|beam|shaft|ray|haze|sky|cloud|wear_|"
                          r"case\b|_case|cabinet|fridge|freezer|cooler|box\b|_box|drawer|bag|crate|bin\b|_bin|"
                          r"tank|trunk|chest|closet|cab\b|_body|interior|room|zone|outline|volume|stock|terrain|"
                          r"ground|hill|ridge|band|berm|mound|foliage|crown|canopy|leaf|tree|bush|hedge", re.I)


# a part MADE to go into its host: a hook's mount, a cabinet's back, a bolt
BURY_MOUNT = re.compile(r"hook|mount|bracket|anchor|screw|nail|bolt|_back\b|back$|cabinet", re.I)


def buried(boxes, true_boxes):
    out = []
    # (pass 371) THIN hosts too. The floor was 8 cm (min half 0.04): the Foxhole
    # flyer "taped to the amp's grille" lay inside the grille's 2 cm slab and was
    # never seen; a hand-wash sign lay inside a 1 cm wall panel. A host from 8 mm
    # thick counts; in a thin one the margin is 0.5 mm (a sheet in a slab has
    # little room to be "well inside").
    hosts = [b for b in boxes if b[0] in true_boxes and min(b[2]) >= 0.004 and not BURY_HOSTNOT.search(b[0])]
    for d in boxes:
        if d[0] not in true_boxes or not BURY_DETAIL.search(d[0]) or d[0].startswith("Wear_") \
                or BURY_MOUNT.search(d[0]):
            continue
        dc, dh = d[1], d[2]
        if min(dh) > 0.02 or max(dh) > 4.0:
            continue
        for h in hosts:
            if h is d:
                continue
            hc, hh = h[1], h[2]
            # inside by more than 2 mm on every side: a face-mounted part
            # (its back on the wall's face) is not buried
            m = 0.002 if min(hh) >= 0.04 else 0.0005
            if all(hc[i] - hh[i] < dc[i] - dh[i] - m and hc[i] + hh[i] > dc[i] + dh[i] + m for i in range(3)):
                out.append((min(dh), h[0], d[0], ["buried"]))
                break
    return out


def _strips(view, prefix):
    """True when Background3D's preset `view` strips names starting with
    `prefix` (an EXCLUSIVE entry is honoured only then)."""
    key = (view, prefix)
    if key not in _STRIP_OK:
        bg = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts", "vn", "Background3D.gd")
        src = open(bg).read()
        m = re.search(r'\n\t"%s": \{(.*?)\n\t\},' % re.escape(view), src, re.S)
        st = re.search(r'"strip": \[([^\]]*)\]', m.group(1)) if m else None
        _STRIP_OK[key] = bool(st) and any(t.strip().strip('"').startswith(prefix) for t in st.group(1).split(","))
    return _STRIP_OK[key]


def _exclusive(builder, n1, n2):
    for a, b, view in EXCLUSIVE.get(builder, ()):
        if not _strips(view, b):
            continue
        if (n1.startswith(a) and n2.startswith(b)) or (n1.startswith(b) and n2.startswith(a)):
            return True
    return False


def main():
    write_baseline = "--write-baseline" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--write-baseline"]
    A.install_stubs()
    per = {}
    if "--all" in args:
        names = sorted(f[6:-3] for f in os.listdir(A.LOCALES)
                       if f.startswith("build_") and f.endswith(".py"))
    else:
        names = [a.replace("build_", "").replace(".py", "") for a in args]
    if not names:
        print(__doc__)
        return 1
    total = 0
    for name in names:
        path = os.path.join(A.LOCALES, "build_%s.py" % name)
        if not os.path.exists(path):
            print("%-32s NO BUILDER" % name)
            continue
        boxes, err = record_builder(path)
        if err and not boxes:
            print("%-32s ERR %s" % (name, err))
            continue
        if err:
            print("%-32s (partial: %s)" % (name, err))
        hits = overlaps([b for b in boxes if b[0] not in MESH_NAMES])
        hits += pierces([b for b in boxes if b[0] not in MESH_NAMES])
        hits += buried(boxes, A.TRUE_BOXES)
        hits = [h for h in hits if not _exclusive(name, h[1], h[2])]
        # (pass 374) … and by their view tags: a figure of the 7:15 crowd and
        # one of the 11:30 crowd stand on the same asphalt in different views
        import view_tags
        hits = [h for h in hits if not view_tags.never_together(h[1], h[2])]
        per[name] = len(hits)
        if hits:
            print("== %s · %d objects · %d clips" % (name, len(boxes), len(hits)))
            for depth, n1, n2, pen in hits[:20]:
                print("   CLIP %5.2fm  %-26s x %-26s" % (depth, n1, n2))
            if len(hits) > 20:
                print("   … %d more" % (len(hits) - 20))
            total += len(hits)
        elif "--all" not in args:
            print("%-32s clean (%d objects)" % (name, len(boxes)))
    print("\n%d clip(s) across %d builder(s)" % (total, len(names)))
    if write_baseline and "--all" in args:
        import json
        json.dump({"counts": {k: v for k, v in per.items() if v}}, open(BASELINE, "w"), indent=1, sort_keys=True)
        print("baseline written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
