# _props/pack_props.py
# ════════════════════════════════════════════════════════════════
# PACK PROPS (2026-12-20). The Animpic Studio "POLY" low-poly packs
# (HouseAppliances, Houses, TownCity, ForestVillage, ...) dropped into a
# locale build as ordinary builder props.
#
#   pack_prop(name, src, replace=[...])    swap the builder's box props
#   pack_prop(name, src, at=(x, y, z), height=h)   place one where there was none
#
# What a call does:
#   · imports the pack model (.gltf, or a prefab .tscn: its parts are
#     placed from the prefab's transforms; a part the prefab instances
#     twice is taken once; parts named *door* are closed, the showcase
#     prefabs pose them open)
#   · joins it into ONE mesh named `name` (one draw call)
#   · fits it into the bounding box of the objects it replaces (or to
#     `height` at `at`), bottom on the old bottom
#   · BAKES the pack's palette atlas into the "Col" corner colours every
#     builder prop carries, and drops the material. LocaleSetup.gd lays
#     one vertex-colour material_override over the set (pass 794 spares
#     only surface-override materials), so a textured pack mesh would
#     draw white; baked, it is a prop like any other — the palette
#     shader, the moods, StaticMerge all see it.
#
# The packs live in godot/tools/blender/packs/<Pack>/ as shipped
# (Models/, Prefabs/, Textures/). `src` is relative to that folder:
#   pack_prop("Fridge", "HouseAppliances/Prefabs/fridge_01_B.tscn", replace=["Fridge_Body", ...])
# PACK_ROOT can be pointed elsewhere (env MM_PACK_ROOT) so the packs
# need not be committed.
#
# Coordinates are Blender's (+Z up), like every builder. The packs face
# Godot +Z, which is Blender -Y: a north-wall appliance needs yaw 0.
# ════════════════════════════════════════════════════════════════
import math
import os
import re

try:
    import bpy
    from mathutils import Matrix, Vector
except ImportError:          # pure-python import for the audit tools
    bpy = None

PACK_ROOT = os.environ.get("MM_PACK_ROOT") or os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "packs"))

_G2B = None                  # Godot (Y up) -> Blender (Z up)


def _g2b():
    global _G2B
    if _G2B is None:
        _G2B = Matrix.Rotation(math.radians(90.0), 4, 'X')
    return _G2B


# ── a small .tscn reader: the prefab's instanced parts and their transforms
_RE_EXT = re.compile(r'^\[ext_resource[^\]]*?path="([^"]+)"[^\]]*?id="([^"]+)"')
_RE_EXT2 = re.compile(r'^\[ext_resource[^\]]*?id="([^"]+)"[^\]]*?path="([^"]+)"')
_RE_NODE = re.compile(r'^\[node name="([^"]+)"(?: [^\]]*?parent="([^"]*)")?(?: [^\]]*?instance=ExtResource\(\s*"([^"]+)"\s*\))?')
_RE_T3D = re.compile(r'Transform3D\(([^)]*)\)')


def _mm(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


_I4 = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]


def _prefab_parts(path):
    """[(name, res_path, 4x4 world matrix in Godot space)] for every instance."""
    ext, parts, world, cur = {}, [], {}, None
    for line in open(path, encoding="utf-8", errors="replace"):
        line = line.rstrip("\n")
        if line.startswith("[ext_resource"):
            m = _RE_EXT.match(line)
            if m:
                ext[m.group(2)] = m.group(1)
            else:
                m = _RE_EXT2.match(line)
                if m:
                    ext[m.group(1)] = m.group(2)
            cur = None
            continue
        if line.startswith("[node"):
            m = _RE_NODE.match(line)
            name, parent, inst = m.group(1), m.group(2), m.group(3)
            key = "." if parent is None else (name if parent == "." else parent + "/" + name)
            pm = _I4 if parent is None else world.get(parent, world.get(".", _I4))
            cur = {"name": name, "key": key, "pm": pm, "local": _I4, "res": ext.get(inst) if inst else None}
            world[key] = pm
            parts.append(cur)
            continue
        if line.startswith("["):
            cur = None
            continue
        if cur is not None and line.startswith("transform"):
            t = _RE_T3D.search(line)
            if t:
                v = [float(x) for x in t.group(1).split(",")]
                cur["local"] = [[v[0], v[1], v[2], v[9]], [v[3], v[4], v[5], v[10]], [v[6], v[7], v[8], v[11]], [0, 0, 0, 1]]
                world[cur["key"]] = _mm(cur["pm"], cur["local"])
    out = []
    for p in parts:
        if p["res"]:
            out.append((p["name"], p["res"], world[p["key"]]))
    # some prefabs instance the body at the root AND again as a child: take it once
    if len(out) > 1 and any(r == out[0][1] for _, r, _ in out[1:]):
        out = out[1:]
    return out


def _pack_of(src):
    return src.replace("\\", "/").split("/")[0]


def _res_to_file(pack, res):
    # res://AnimpicStudio/<Pack>/Models/.../x.gltf -> PACK_ROOT/<Pack>/Models/.../x.gltf
    tail = res.replace("res://", "").split("/")[2:]
    return os.path.join(PACK_ROOT, pack, *tail)


def _import(src, close_doors=True, drop_glass=False):
    path = os.path.join(PACK_ROOT, src)
    pack = _pack_of(src)
    if path.endswith(".tscn"):
        parts = []
        for name, res, m in _prefab_parts(path):
            f = _res_to_file(pack, res)
            if not (f.endswith(".gltf") or f.endswith(".glb")) or not os.path.exists(f):
                continue
            if close_doors and "door" in name.lower():
                m = [row[:] for row in m]
                for r in range(3):
                    for c in range(3):
                        m[r][c] = 1.0 if r == c else 0.0
            parts.append((f, m))
    else:
        parts = [(path, _I4)]
    C = _g2b()
    objs = []
    for f, m in parts:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=f)
        new = set(bpy.data.objects) - before
        for o in new:
            if o.type == 'MESH':
                o.matrix_world = C @ Matrix(m) @ C.inverted() @ o.matrix_world
                objs.append(o)
        for o in new:
            if o.type != 'MESH':
                bpy.data.objects.remove(o, do_unlink=True)
    if not objs:
        raise FileNotFoundError(f"[pack_props] nothing imported from {path}")
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(objs) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    bpy.ops.object.select_all(action='DESELECT')
    if drop_glass:
        # a locale draws one opaque vertex-colour material, so a pack's glass surface
        # would read as a solid slab (draft 2, 2026-12-20): cut it, and what the
        # builder put behind it (a cooler's stock) shows through the pack frame
        import bmesh
        gl = {i for i, m in enumerate(ob.data.materials) if m and "glass" in m.name.lower()}
        if gl:
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in gl], context='FACES')
            bm.to_mesh(ob.data)
            bm.free()
    return ob


def _bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))


_ATLAS = {}
PLACED = []                  # names placed this build (for the fit audit)


def _atlas(pack):
    if pack not in _ATLAS:
        tex_dir = os.path.join(PACK_ROOT, pack, "Textures")
        pngs = sorted(f for f in os.listdir(tex_dir) if f.lower().endswith((".png", ".jpg", ".jpeg")))   # SurvivalSubway ships a .jpg palette
        im = bpy.data.images.load(os.path.join(tex_dir, pngs[0]), check_existing=True)
        w, h = im.size
        _ATLAS[pack] = (list(im.pixels[:]), w, h)
    return _ATLAS[pack]


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _mean_col(ob):
    """Average linear colour of a mesh's Col attribute, or None."""
    me = ob.data if ob.type == 'MESH' else None
    att = me.color_attributes.get("Col") if me is not None and hasattr(me, "color_attributes") else None
    if att is None or not len(att.data):
        return None
    n = len(att.data)
    return [sum(d.color[i] for d in att.data) / n for i in range(3)]


def _bake_col(ob, pack, tint, desat):
    px, w, h = _atlas(pack)
    me = ob.data
    uv = me.uv_layers.active.data if me.uv_layers.active else None
    try:
        col = me.color_attributes.get("Col") or me.color_attributes.new("Col", 'BYTE_COLOR', 'CORNER')
    except AttributeError:
        col = me.vertex_colors.get("Col") or me.vertex_colors.new(name="Col")
    t = tint or (1.0, 1.0, 1.0)
    cache = {}
    for li in range(len(me.loops)):
        if uv is None:
            r = g = b = 0.8
        else:
            u, v = uv[li].uv
            x = min(w - 1, max(0, int((u % 1.0) * w)))
            y = min(h - 1, max(0, int((v % 1.0) * h)))
            k = (x, y)
            if k not in cache:
                i = (y * w + x) * 4          # the atlas is sRGB; "Col" is linear
                cache[k] = (_lin(px[i]), _lin(px[i + 1]), _lin(px[i + 2]))
            r, g, b = cache[k]
        if desat:
            l = 0.299 * r + 0.587 * g + 0.114 * b
            r, g, b = r + (l - r) * desat, g + (l - g) * desat, b + (l - b) * desat
        col.data[li].color = (min(1.0, r * t[0]), min(1.0, g * t[1]), min(1.0, b * t[2]), 1.0)
    try:
        me.color_attributes.active_color_name = "Col"
    except Exception:
        pass
    me.materials.clear()
    for img in [i for i in bpy.data.images if i.users == 0]:
        bpy.data.images.remove(img)


def pack_prop(name, src, *, replace=None, at=None, height=None, fit="height", align="center",
              yaw=0.0, tint=None, desat=0.0, stretch=False, scale=1.0, offset=(0.0, 0.0, 0.0),
              close_doors=True, extend_to_top=False, drop_glass=False, face=None,
              also_remove=None, match_colour=False, inset=0.0, target_col=None, size=None):
    """Place pack model `src` (relative to PACK_ROOT) as one vertex-coloured mesh `name`.

    replace   object-name prefixes the builder made: they are deleted and the
              pack model takes their bounding box (fit / align / stretch)
    at,height place it with its base centre at `at`, `height` metres tall
    fit       'height' | 'width' | 'box' — which dimension of the old box rules
    align     'center' | 'back' (the face behind the pack's front, after `yaw`, kept on
              the old box's face: a fixture against its wall) | 'front'
    stretch   True: fill the old width and height exactly (depth follows width);
              "box": fill the old width, depth and height (an appliance in its slot)
    extend_to_top  carry the model's top section (a hood's chimney) straight up to the
              old box's top — a hood whose duct ran to the ceiling keeps reaching it
    drop_glass cut the pack's glass faces (a cooler's doors) so the builder's stock shows
    face      object-name prefixes on the old prop's FRONT (a handle): turns the pack model
              to face that way and stands it back against the far side (overrides `yaw`)
    replace   a prefix ending in '$' matches that exact name only ("Fridge$" spares Fridge_Magnet)
    also_remove  prefixes deleted with the old prop but left out of its box (handles that
              stand proud of a door: the pack's front then lands on the door, under the magnets)
    inset     with `face`: step the model back this far from the old front (metres), so the
              magnets and notes a builder left on the old door stay in front of the new one
    size      with `at`: (width, length, height) of the model before `yaw`, axis by axis
              (the POLY cars run short and tall for a scene's 4.5 m cars)
    target_col  (linear r, g, b) the baked colour's average is scaled to (a background
              car painted the builder's colour)
    match_colour  scale the baked colour so its average matches the old prop's main part
              (a white or almond fridge the text names stays that colour)
    tint      multiply on the baked colour (r, g, b); values over 1 brighten
    desat     0..1 — grey the palette first (stainless out of a green fridge)
    Returns the object, or None if `replace` matched nothing."""
    if bpy is None:
        return None
    pack = _pack_of(src)
    target = None
    # a builder that moved things by location (plan.zoned, plan.shifted) leaves their
    # world matrices stale until the next update: read the boxes where they stand now
    bpy.context.view_layer.update()
    victims = []
    if replace:
        victims = [o for o in bpy.data.objects
                   if any((o.name == p[:-1]) if p.endswith("$") else o.name.startswith(p) for p in replace)]
        if not victims:
            print(f"[pack_props] {name}: nothing matched {replace}; skipped")
            return None
        lo, hi = _bbox(victims)
        if face:
            fronts = [o for o in bpy.data.objects if any(o.name.startswith(p) for p in face)]
            if fronts:
                flo, fhi = _bbox(fronts)
                dv = (flo + fhi) / 2.0 - (lo + hi) / 2.0
                half = (hi - lo) / 2.0
                # a handle sits near a door's side edge too: compare how far out it sits
                # on each axis as a share of the box, so the face it stands proud of wins
                if abs(dv.x) / max(half.x, 1e-3) > abs(dv.y) / max(half.y, 1e-3):
                    yaw = 90.0 if dv.x > 0 else -90.0
                    if inset:
                        if dv.x > 0:
                            hi.x -= inset
                        else:
                            lo.x += inset
                else:
                    yaw = 0.0 if dv.y < 0 else 180.0
                    if inset:
                        if dv.y > 0:
                            hi.y -= inset
                        else:
                            lo.y += inset
                align = "back"
        # stand on the main part's base: a door slab a builder sank below the floor
        # must not pull the new model down with it
        main = max(victims, key=lambda o: (lambda a, b: (b - a).x * (b - a).y * (b - a).z)(*_bbox([o])))
        lo.z = max(lo.z, min(_bbox([main])[0].z, 0.0))
        target = _mean_col(main) if match_colour else None
        if also_remove:
            victims += [o for o in bpy.data.objects
                        if o not in victims and any(o.name.startswith(p) for p in also_remove)]
        for o in victims:
            bpy.data.objects.remove(o, do_unlink=True)
    ob = _import(src, close_doors=close_doors, drop_glass=drop_glass)
    ob.name = name
    ob.data.name = name + "_mesh"
    ob.rotation_mode = 'XYZ'                 # the glTF importer leaves objects in quaternion mode
    ob.rotation_euler = (0.0, 0.0, math.radians(yaw))
    bpy.context.view_layer.update()
    plo, phi = _bbox([ob])
    psz = phi - plo
    if replace:
        size = hi - lo
        if stretch == "box":
            # the yawed model's footprint against the old box, axis by axis
            ob.scale = (1.0, 1.0, 1.0)
            bpy.context.view_layer.update()
            plo, phi = _bbox([ob]); psz = phi - plo
            sx, sy, sz = size.x / psz.x, size.y / psz.y, size.z / psz.z
            if abs(math.sin(math.radians(yaw))) > 0.7:     # turned 90: local X runs along world Y
                sx, sy = sy, sx
            ob.scale = (sx, sy, sz)
        elif stretch:
            sx, sz = size.x / psz.x, size.z / psz.z
            ob.scale = (sx, sx, sz) if size.x >= size.y else (size.y / psz.y, size.y / psz.y, sz)
        else:
            if fit == "height":
                s = size.z / psz.z
            elif fit == "width":
                s = max(size.x, size.y) / max(psz.x, psz.y)
            else:
                s = min(size.x / psz.x, size.y / psz.y, size.z / psz.z)
            s *= scale
            ob.scale = (s, s, s)
        bpy.context.view_layer.update()
        plo, phi = _bbox([ob])
        pc, tc = (plo + phi) / 2.0, (lo + hi) / 2.0
        d = Vector((tc.x - pc.x, tc.y - pc.y, lo.z - plo.z))
        if align in ("back", "front"):
            # the pack's front faces -Y before `yaw`: find which old face is the wall (back) or the room (front)
            f = Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Vector((0.0, -1.0, 0.0))
            w = -f if align == "back" else f
            if abs(w.x) > abs(w.y):
                d.x = (hi.x - phi.x) if w.x > 0 else (lo.x - plo.x)
            else:
                d.y = (hi.y - phi.y) if w.y > 0 else (lo.y - plo.y)
        ob.location += d
    elif size:
        rz = ob.rotation_euler.z
        ob.rotation_euler.z = 0.0
        bpy.context.view_layer.update()
        plo, phi = _bbox([ob])
        psz = phi - plo
        ob.scale = (size[0] / psz.x, size[1] / psz.y, size[2] / psz.z)
        ob.rotation_euler.z = rz
        bpy.context.view_layer.update()
        plo, phi = _bbox([ob])
        pc, t = (plo + phi) / 2.0, Vector(at)
        ob.location += Vector((t.x - pc.x, t.y - pc.y, t.z - plo.z))
    else:
        s = (height / psz.z if height else 1.0) * scale
        ob.scale = (s, s, s)
        bpy.context.view_layer.update()
        plo, phi = _bbox([ob])
        pc, t = (plo + phi) / 2.0, Vector(at)
        ob.location += Vector((t.x - pc.x, t.y - pc.y, t.z - plo.z))
    ob.location += Vector(offset)
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    ob.select_set(False)
    _bake_col(ob, pack, tint, desat)
    if target_col is not None:
        target = list(target_col)
    elif not (replace and match_colour):
        target = None
    if target:
        have = _mean_col(ob)
        if have:
            k = [min(12.0, max(0.1, t / max(h, 1e-4))) for t, h in zip(target, have)]
            att = ob.data.color_attributes.get("Col")
            for d in att.data:
                c = d.color
                d.color = (min(1.0, c[0] * k[0]), min(1.0, c[1] * k[1]), min(1.0, c[2] * k[2]), c[3])
    if extend_to_top and replace:
        _extend_up(ob, hi.z)
    PLACED.append(ob.name)
    return ob


def _extend_up(ob, top_z):
    """Carry the model's top section straight up to top_z: a box over the
    footprint of its topmost 8 %, coloured like those faces."""
    mw = ob.matrix_world
    vs = [mw @ v.co for v in ob.data.vertices]
    zmax = max(v.z for v in vs)
    if top_z - zmax < 0.01:
        return
    zmin = min(v.z for v in vs)
    cut = zmax - 0.08 * (zmax - zmin)
    top = [v for v in vs if v.z >= cut]
    x0, x1 = min(v.x for v in top), max(v.x for v in top)
    y0, y1 = min(v.y for v in top), max(v.y for v in top)
    # the duct takes the colour of the model's own duct: the brightest of the sizeable
    # side faces in its top third (inner faces and trims are often dark cells)
    col = ob.data.color_attributes.get("Col")
    side_cut = zmax - 0.33 * (zmax - zmin)
    sides = [p for p in ob.data.polygons
             if (mw @ p.center).z >= side_cut and abs((mw.to_3x3() @ p.normal).z) < 0.3]
    c = (0.7, 0.7, 0.72, 1.0)
    if sides:
        big = max(p.area for p in sides)
        lum = lambda cc: 0.299 * cc[0] + 0.587 * cc[1] + 0.114 * cc[2]
        cands = [col.data[p.loop_indices[0]].color for p in sides if p.area >= 0.25 * big]
        cc = max(cands, key=lum)
        # make_box's colours are display (sRGB) values, the attribute's .color is linear
        s = lambda v: 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
        c = (s(cc[0]), s(cc[1]), s(cc[2]), 1.0)
    from .geometry import make_box
    ext = make_box(ob.name + "_Extension", ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (zmax - 0.005 + top_z) / 2.0),
                   (x1 - x0, y1 - y0, top_z - zmax + 0.005), c, chamfer=0.0)
    if ext is None:
        return
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True); ext.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.join()
    ob.select_set(False)


# ── shared swaps (draft 2, 2026-12-20) ──────────────────────────────────────
PACK_COOLER = "TownCity/Prefabs/ShopFridge_02_A.tscn"     # a double-door drinks cooler
COOLER_FRAME_PARTS = ("Frame", "Gasket", "Glint", "Grab", "Handle", "Plinth", "Interior")


def pack_cooler_pairs(prefixes, src=PACK_COOLER, **kw):
    """Put a pack double-door cooler over each PAIR of make_cooler_door bays (or a
    builder cooler built the same way): only the frame, door and box parts go, so the
    builder's shelves, mirror and stock stay and show through the cut glass. An odd
    last bay keeps its builder door. Returns the placed objects."""
    out = []
    if bpy is None or not os.path.isdir(os.path.join(PACK_ROOT, _pack_of(src))):
        return out
    for j in range(0, len(prefixes) - 1, 2):
        pair = prefixes[j:j + 2]
        ob = pack_prop(f"{pair[0]}_Pack", src,
                       replace=[f"{p}_{part}" for p in pair for part in COOLER_FRAME_PARTS],
                       face=[f"{p}_Handle" for p in pair], stretch="box", drop_glass=True, **kw)
        if ob is not None:
            out.append(ob)
    return out
