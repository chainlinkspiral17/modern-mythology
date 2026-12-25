# _props/geometry.py
# ════════════════════════════════════════════════════════════════
# Geometry primitives + Blender scene helpers used by every locale
# builder. Vertex-coloured, no PBR — matches the rest of the
# 3D pipeline (per CLAUDE.md "vertex-coloured locale geometry").
#
# Two primitives:
#   · make_box  — axis-aligned 6-face box with optional open faces
#   · make_cyl  — N-segment cylinder (default 8) about X / Y / Z
# Both attach a "Col" vertex-color layer initialised to base_color
# so the GLB export carries the colour without needing a material.
#
# clear_scene wipes Blender state — call at the top of every
# builder's main() so re-running the script doesn't accumulate
# objects from a prior run.
# ════════════════════════════════════════════════════════════════
import math
try:
    import bpy   # type: ignore
except ImportError:
    bpy = None   # Allow import outside Blender (lint / tests)


def clear_scene():
    if bpy is None:
        return
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for mesh in list(bpy.data.meshes):
        bpy.data.meshes.remove(mesh, do_unlink=True)


def _finalize_mesh(name, verts, faces, base_color):
    if bpy is None:
        return None
    mesh = bpy.data.meshes.new(name + "_mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    if hasattr(mesh, "vertex_colors"):
        if not mesh.vertex_colors:
            mesh.vertex_colors.new(name="Col")
        layer = mesh.vertex_colors["Col"]
    else:   # Blender without the legacy API: a corner-domain colour attribute
        layer = mesh.color_attributes.get("Col") or mesh.color_attributes.new("Col", 'BYTE_COLOR', 'CORNER')
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            layer.data[li].color = base_color
    try:    # the exporter's 'ACTIVE' mode reads the active colour attribute
        mesh.color_attributes.active_color_name = "Col"
    except Exception:
        pass
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


# DETAIL DRAFT 3 (2026-09-06): the de-blocking policy. A zero-radius
# edge reads as CAD; a cut edge catches a highlight and reads as a made
# thing. Every PROP-SIZED box — all three dimensions between
# AUTO_CHAMFER_MIN and AUTO_CHAMFER_MAX, no dimension thinner than
# AUTO_CHAMFER_PLATE (decals, glass, trim stay sharp), no open faces —
# is built as a chamfer box with a cut of 2% of its smallest side.
# Walls, floors, roads, slabs (> MAX) and plates (< PLATE) are
# untouched, so the model chapters' rooms keep their planes. The audit
# recorder sees the same bounding box either way. Set AUTO_CHAMFER =
# False in a builder to opt out; pass chamfer=0.0 to opt out per box.
AUTO_CHAMFER = True
AUTO_CHAMFER_MIN = 0.05
AUTO_CHAMFER_MAX = 3.0
AUTO_CHAMFER_PLATE = 0.025
# (2026-12-20, pass 813, the user: "shadows and bevels") the auto chamfer
# x2.5: at 2% + 2 mm a 60 cm cabinet's cut was 1.4 cm, under three pixels at a
# VN's distance, and the painter erased it; at x2.5 (3.5 cm there, 7.5 cm the
# most) corners round off and catch the light (the Henderson kitchen A/B).
# make_chamfer_box still caps a cut at 45% of each half-side; walls, floors
# and plates stay sharp as before. MM_CHAMFER_SCALE=<x> overrides (an A/B).
import os as _os
_CHAMFER_SCALE = float(_os.environ.get("MM_CHAMFER_SCALE", "2.5") or 2.5)


def make_box(name, center, size, base_color, open_faces=None, chamfer=None):
    """6-face axis-aligned box centered at `center` with `size`
    (full XYZ dimensions). open_faces is an optional set of face
    tags ('+X','-X','+Y','-Y','+Z','-Z') to omit for inset hollows.
    Prop-sized boxes are auto-chamfered (see AUTO_CHAMFER above)."""
    open_faces = open_faces or set()
    if not open_faces and chamfer != 0.0:
        sx_, sy_, sz_ = (abs(float(v)) for v in size)
        lo, hi = min(sx_, sy_, sz_), max(sx_, sy_, sz_)
        if chamfer is not None or (AUTO_CHAMFER and lo >= AUTO_CHAMFER_PLATE and hi <= AUTO_CHAMFER_MAX and lo >= AUTO_CHAMFER_MIN * 0.5):
            c = chamfer if chamfer is not None else max(0.004, min(0.03, lo * 0.02 + 0.002)) * _CHAMFER_SCALE
            return make_chamfer_box(name, center, size, base_color, chamfer=c)
    cx, cy, cz = center
    sx, sy, sz = size
    hx, hy, hz = sx / 2.0, sy / 2.0, sz / 2.0
    verts = [
        (cx-hx, cy-hy, cz-hz), (cx+hx, cy-hy, cz-hz),
        (cx+hx, cy+hy, cz-hz), (cx-hx, cy+hy, cz-hz),
        (cx-hx, cy-hy, cz+hz), (cx+hx, cy-hy, cz+hz),
        (cx+hx, cy+hy, cz+hz), (cx-hx, cy+hy, cz+hz),
    ]
    face_defs = [('-Z',(0,3,2,1)), ('+Z',(4,5,6,7)),
                 ('-Y',(0,1,5,4)), ('+Y',(2,3,7,6)),
                 ('-X',(3,0,4,7)), ('+X',(1,2,6,5))]
    out_faces = [vids for tag, vids in face_defs if tag not in open_faces]
    return _finalize_mesh(name, verts, out_faces, base_color)


def make_cyl(name, center, radius, height, base_color,
             segments=8, axis='Z'):
    """N-segment cylinder. axis='Z' (default — height along Z),
    'X', or 'Y'. Segments default 8 — bump up to 12-16 for very
    prominent cylinders that read at close range."""
    cx, cy, cz = center
    h2 = height / 2.0
    verts = []
    for ring in (0, 1):
        z_off = -h2 if ring == 0 else h2
        for i in range(segments):
            ang = 2.0 * math.pi * i / segments
            a = math.cos(ang) * radius
            b = math.sin(ang) * radius
            if axis == 'Z':
                verts.append((cx + a, cy + b, cz + z_off))
            elif axis == 'Y':
                verts.append((cx + a, cy + z_off, cz + b))
            else:    # 'X'
                verts.append((cx + z_off, cy + a, cz + b))
    faces = []
    for i in range(segments):
        ni = (i + 1) % segments
        faces.append([i, ni, ni + segments, i + segments])
    faces.append(list(reversed(range(segments))))
    faces.append(list(range(segments, segments * 2)))
    if axis == 'Y':
        # (2026-11-01) the ring runs from +X toward +Z, which turns round -Y:
        # every face of a Y cylinder wound INWARD (a closed-mesh scan found
        # the wheels of every car parked along X, and every Y rail and pipe,
        # inside out: drawn by their far inner faces, lit from behind)
        faces = [list(reversed(f)) for f in faces]
    return _finalize_mesh(name, verts, faces, base_color)


def gltf_color_kwargs(op=None):
    """glTF exporter keywords that make VERTEX COLOURS export, whatever
    the Blender version.

    2026-09-24: the 09-24 contact sheet rendered 30 rooms WHITE — every
    GLB rebuilt that day had lost its colours. The pipeline sets only
    the legacy `export_colors`; newer exporters dropped it for
    `export_vertex_color` (default 'MATERIAL': colours only for meshes
    whose material reads them — ours have no material), so the colour
    layer was silently left out. Set every knob the running exporter
    has: legacy flag, 'ACTIVE' colour attribute, and colours for
    material-less meshes."""
    if op is None:
        op = bpy.ops.export_scene.gltf
    try:
        props = op.get_rna_type().properties
    except Exception:
        return {'export_colors': True}
    kw = {}
    if 'export_colors' in props:
        kw['export_colors'] = True
    if 'export_vertex_color' in props:
        try:
            items = [e.identifier for e in props['export_vertex_color'].enum_items]
        except Exception:
            items = ['ACTIVE']
        if 'ACTIVE' in items:
            kw['export_vertex_color'] = 'ACTIVE'
    if 'export_active_vertex_color_when_no_material' in props:
        kw['export_active_vertex_color_when_no_material'] = True
    return kw


def _inward_faces(me):
    """The polygons of mesh `me` to reverse so that every CLOSED shell in it
    faces outward: a list of polygon indices ([] when nothing is wrong).
    Shells that are open, share an edge with a third face, or cannot be
    oriented are left exactly as built."""
    key = {}
    wid = [key.setdefault((round(v.co.x, 4), round(v.co.y, 4), round(v.co.z, 4)), len(key))
           for v in me.vertices]
    co = [None] * len(key)
    for v, w in zip(me.vertices, wid):
        co[w] = (v.co.x, v.co.y, v.co.z)
    polys = []
    for p in me.polygons:
        loop = []
        for vi in p.vertices:
            w = wid[vi]
            if not loop or loop[-1] != w:
                loop.append(w)
        if len(loop) > 1 and loop[0] == loop[-1]:
            loop.pop()
        polys.append(loop if len(loop) >= 3 else None)
    edge_faces = {}
    for fi, loop in enumerate(polys):
        if loop is None:
            continue
        n = len(loop)
        for i in range(n):
            a, b = loop[i], loop[(i + 1) % n]
            edge_faces.setdefault((a, b) if a < b else (b, a), []).append((fi, a < b))
    adj = {}
    open_faces = set()
    for uses in edge_faces.values():
        if len(uses) != 2:
            open_faces.update(f for f, _d in uses)
            for f, _d in uses:
                adj.setdefault(f, [])
            # an edge used once or three times still joins its faces into one
            # shell (so the whole shell is left alone), without orienting them
            for f, _d in uses[1:]:
                adj[uses[0][0]].append((f, None))
                adj[f].append((uses[0][0], None))
            continue
        (f1, d1), (f2, d2) = uses
        adj.setdefault(f1, []).append((f2, d1 == d2))
        adj.setdefault(f2, []).append((f1, d1 == d2))
    flip = [False] * len(polys)
    seen = [False] * len(polys)
    out = []
    for s in range(len(polys)):
        if polys[s] is None or seen[s]:
            continue
        seen[s] = True
        comp, stack, ok = [s], [s], True
        while stack:
            f = stack.pop()
            for g, same in adj.get(f, ()):
                want = flip[f] if same is None else (flip[f] != same)
                if not seen[g]:
                    seen[g] = True
                    flip[g] = want
                    comp.append(g)
                    stack.append(g)
                elif same is not None and flip[g] != want:
                    ok = False          # a Moebius strip: not ours to judge
        if not ok or any(f in open_faces for f in comp) or len(comp) < 4:
            continue
        vol = 0.0
        for f in comp:
            loop = polys[f][::-1] if flip[f] else polys[f]
            x0, y0, z0 = co[loop[0]]
            for i in range(1, len(loop) - 1):
                x1, y1, z1 = co[loop[i]]
                x2, y2, z2 = co[loop[i + 1]]
                vol += x0 * (y1 * z2 - z1 * y2) - y0 * (x1 * z2 - z1 * x2) + z0 * (x1 * y2 - y1 * x2)
        if abs(vol) < 1e-9:
            continue                    # a folded sheet: no inside to speak of
        inward = vol < 0.0
        out.extend(f for f in comp if flip[f] != inward)
    return out


def turn_closed_meshes_outward(objs=None, quiet=False):
    """(pass 379) Reverse the faces of every closed shell that is wound
    INWARD, in every mesh object (or in `objs`). Call it before a join and
    before the export.

    winding_audit held 841 of these under a baseline for two weeks: wheels
    and hubs along X, ferns, church and house roofs, forest berms, a river
    bank, a hill, arches, door handles, lamp bulbs. Each came from a helper
    that decides a face's side by a centre test (wrong for any shape whose
    centre is outside it) or by the handedness of an axis pair (wrong for
    half the axes). A part wound inward is drawn by its far inner faces and
    lit from behind — it reads as a dark, hollow thing on the sunny side.

    One rule, at the last step, instead of two hundred helpers: a shell
    every edge of which is shared by exactly two faces has an inside, its
    signed volume says which way it is wound, and nothing in these sets is
    meant to be seen from its inside (rooms are built from slabs, the sky
    is not a mesh). A shell whose faces disagree with each other is first
    made to agree. Open sheets, planes and anything not orientable are not
    touched. An object carrying the custom property `inward` is left alone.
    Returns the number of mesh objects changed."""
    if bpy is None:
        return 0
    import bmesh
    done, names = set(), []
    for o in (list(bpy.data.objects) if objs is None else list(objs)):
        if o.type != 'MESH' or o.data is None or o.get("inward"):
            continue
        me = o.data
        ptr = me.as_pointer()
        if ptr in done or len(me.polygons) < 4:
            continue
        done.add(ptr)
        turn = _inward_faces(me)
        if not turn:
            continue
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        for i in turn:
            bm.faces[i].normal_flip()
        bm.to_mesh(me)
        bm.free()
        me.update()
        names.append(o.name)
    if names and not quiet:
        print(f"[props.winding] turned {len(names)} closed mesh(es) outward: "
              + ", ".join(names[:400]))
    return len(names)


def _join_plain(objs):
    """Join plain meshes by copying their arrays (2026-12-25). Blender's own
    join walks the whole scene each time, about two seconds a call among the
    Kwik Stop's 6,600 objects, and that set makes over a hundred of them. Only for parts
    every kit here makes: one "Col" corner colour, no UVs, materials,
    modifiers, parents or moved origins. Anything else gives False, and
    Blender's join does it. Same corners, faces and colours in the same order."""
    import numpy as np
    plain = {'position', 'Col', 'sharp_face', '.edge_verts', '.corner_vert', '.corner_edge', '.select_vert', '.select_edge', '.select_poly'}
    from mathutils import Matrix
    one = Matrix.Identity(4)
    for o in objs:
        me = o.data
        if (o.modifiers or o.parent or me.users > 1 or me.materials or me.uv_layers or me.shape_keys or o.vertex_groups or o.keys()
                or o.matrix_basis != one or len(o.users_collection) != 1 or not me.polygons or len(me.color_attributes) != 1):
            return False
        c = me.color_attributes[0]
        if c.name != "Col" or c.domain != 'CORNER' or c.data_type != 'BYTE_COLOR' or any(a.name not in plain for a in me.attributes):
            return False
    co, cv, n, sm, col, base = [], [], [], [], [], 0
    for o in objs:
        me = o.data
        nv, nl, np_ = len(me.vertices), len(me.loops), len(me.polygons)
        a = np.empty(nv * 3, np.float32); me.vertices.foreach_get("co", a); co.append(a)
        a = np.empty(nl, np.int32); me.loops.foreach_get("vertex_index", a); cv.append(a + base)
        a = np.empty(np_, np.int32); me.polygons.foreach_get("loop_total", a); n.append(a)
        a = np.empty(np_, bool); me.polygons.foreach_get("use_smooth", a); sm.append(a)
        a = np.empty(nl * 4, np.float32); me.color_attributes[0].data.foreach_get("color_srgb", a); col.append(a)
        base += nv
    co, cv, n, sm, col = (np.concatenate(q) for q in (co, cv, n, sm, col))
    me = bpy.data.meshes.new(objs[0].data.name)
    me.vertices.add(base); me.vertices.foreach_set("co", co)
    me.loops.add(len(cv)); me.loops.foreach_set("vertex_index", cv)
    me.polygons.add(len(n)); me.polygons.foreach_set("loop_start", np.concatenate(([0], np.cumsum(n)[:-1])).astype(np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", sm)
    c = me.color_attributes.new("Col", 'BYTE_COLOR', 'CORNER'); c.data.foreach_set("color_srgb", col)
    me.color_attributes.active_color_name = "Col"
    old, name = objs[0].data, objs[0].data.name
    objs[0].data = me
    bpy.data.batch_remove(list(objs[1:]) + [old])       # the others' meshes stay behind unused, as Blender leaves them: the names after them stay the same
    me.name = name
    return True


def _join(objs):
    """objs[0] takes in the rest, in the order Blender's join uses: the scene's,
    which is the order they were made in"""
    try:
        at = {o.name: i for i, o in enumerate(objs[0].users_collection[0].objects)}
        if _join_plain([objs[0]] + sorted(objs[1:], key=lambda o: at[o.name])):
            return
    except Exception as e:
        print("[props.join] Blender's own join instead:", e)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()


def join_stock(marker="_Stock_"):
    """Join every mesh whose name holds `marker` into ONE mesh per
    fixture (the name before the marker) — 2026-10-07: a stocked store
    is thousands of packages, each its own mesh and draw call (the Kwik
    Stop went 5 MB -> 13 MB, the grocery aisle to 21 MB). The gates read
    the builder's names at build time, so nothing they measure changes;
    the GLB gets one `<fixture>_Stock` mesh per gondola. All parts carry
    the same "Col" corner attribute, which the join keeps."""
    if bpy is None:
        return 0
    groups = {}
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and marker in o.name:
            groups.setdefault(o.name.split(marker)[0] + marker.rstrip("_"), []).append(o)
    joined = 0
    for key, objs in groups.items():
        if len(objs) < 2:
            continue
        _join(objs)
        objs[0].name = key
        joined += len(objs) - 1
    bpy.ops.object.select_all(action='DESELECT')
    if joined:
        print(f"[props.join_stock] joined {joined} stock parts into {len(groups)} fixture meshes")
    return joined


def make_mesh(name, verts, faces, base_color, center=None):
    """A hand-built mesh (2026-12-20): verts + faces, wound outward round
    `center` (default: the vertices' middle). Use this, never _finalize_mesh,
    from a kit function: the geometry audits record make_mesh (as the box round
    its vertices) and cannot see _finalize_mesh — a hung coat's sleeves read as
    floating beside a body the gates never saw."""
    if center is None:
        n = float(len(verts)) or 1.0
        center = (sum(v[0] for v in verts) / n, sum(v[1] for v in verts) / n, sum(v[2] for v in verts) / n)
    return _finalize_mesh(name, verts, _fix_winding(verts, faces, center), base_color)


def join_named(new_name, names):
    """Join the meshes called `names` into ONE mesh `new_name` (2026-12-20).
    join_prefix for a group whose names do not share a prefix of their own:
    the cabin's shelf goods (tins, brackets, the grinder's iron) — fourteen
    small parts that StaticMerge left separate cost ~180 draw calls under
    the cabin's 21 lights. Returns the number of parts folded away."""
    if bpy is None:
        return 0
    objs = [bpy.data.objects[n] for n in names if n in bpy.data.objects and bpy.data.objects[n].type == 'MESH']
    if not objs:
        return 0
    if len(objs) > 1:
        turn_closed_meshes_outward(objs, quiet=True)
        _join(objs)
    objs[0].name = new_name
    return len(objs) - 1


def join_prefix(prefix):
    """Join every mesh named `<prefix>_<part>[__<view tag>]` into ONE mesh
    named `<prefix>[__<view tag>]` (pass 375). A stand-in figure is thirteen
    parts; in a room more lamps reach than the renderer lights per object
    the parts cannot be merged at load (StaticMerge), and a hundred people
    at The Foxhole were 2,650 draw calls. Joined, a figure is one. The
    gates read the builder's names at build time, so nothing they measure
    changes; every part carries the same "Col" corner attribute, which the
    join keeps. Returns the number of parts folded away."""
    if bpy is None:
        return 0
    objs = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(prefix + "_")]
    if len(objs) < 2:
        return 0
    turn_closed_meshes_outward(objs, quiet=True)    # a joined shell hides from the last step
    first = objs[0].name
    tag = first[first.index("__"):] if "__" in first else ""
    _join(objs)
    objs[0].name = prefix + tag
    bpy.ops.object.select_all(action='DESELECT')
    return len(objs) - 1


def export_glb(out_path, *, export_lights=False, export_cameras=False):
    """Standard glTF export — select-all + use_selection=False so
    every object lands in the GLB. Defaults match what all our
    locale builders need."""
    if bpy is None:
        return
    import os
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    turn_closed_meshes_outward()
    join_stock()
    bpy.ops.object.select_all(action='SELECT')
    base = {'filepath': out_path, 'export_format': 'GLB',
            'use_selection': False, 'export_apply': True,
            'export_lights': export_lights,
            'export_cameras': export_cameras}
    rna = bpy.ops.export_scene.gltf.get_rna_type()
    legacy = gltf_color_kwargs()
    if 'export_normals' in rna.properties: legacy['export_normals'] = True
    bpy.ops.export_scene.gltf(**base, **legacy)
    # read the file back: correct COLOR_0 if this exporter left it
    # unconverted (2026-09-24 · the washed-white rooms)
    from .glb_colorfix import postfix
    postfix(out_path, bpy)
    if os.path.exists(out_path):
        size = os.path.getsize(out_path)
        print(f"[props.export_glb] wrote {out_path} ({size} bytes)")


# ════════════════════════════════════════════════════════════════
# DE-MINECRAFT VOCABULARY (2026-08-04)
# ════════════════════════════════════════════════════════════════
# "Lighting won't fix the minecraft, blender will." Correct: with
# only axis-aligned make_box / make_cyl, every locale is literally
# built from blocks — hard 90° edges, flat facets, no slopes, no
# organics. These primitives grow the vocabulary. All pure pydata
# (no bpy.ops, no modifiers), deterministic, vertex-coloured like
# the originals.
#
#   make_chamfer_box  the box replacement — edges cut at `chamfer`
#                     so they catch light instead of knifing it
#   make_wedge        right-triangular prism · ramps, hoods, banks
#   make_gable        symmetric triangular prism · ROOFS
#   make_taper_cyl    frustum · trunks, shades, funnels (r_top=0
#                     makes a cone)
#   make_dome         UV hemisphere · tanks, hills, awnings
#   make_blob         noise-displaced sphere · TREE CROWNS, rocks,
#                     bushes — the organic silhouette boxes can't do
#
# All accept `yaw` (radians, about Z at the object's own center) —
# rotation was banned because free rotation made the coordinate
# frame illegible; yaw-only through this parameter keeps footprints
# reasoned about in plan view while killing the everything-faces-
# the-same-way grid look.
#
# Winding is computed, not hand-tracked: every face is checked
# against the outward direction from the shape's center and flipped
# if inward, so no primitive can ship invisible faces.


def _yaw_rot(verts, center, yaw):
    if not yaw:
        return verts
    cx, cy, cz = center
    c, s = math.cos(yaw), math.sin(yaw)
    out = []
    for (x, y, z) in verts:
        dx, dy = x - cx, y - cy
        out.append((cx + dx * c - dy * s, cy + dx * s + dy * c, z))
    return out


def _fix_winding(verts, faces, center):
    cx, cy, cz = center
    fixed = []
    for f in faces:
        v0, v1, v2 = verts[f[0]], verts[f[1]], verts[f[2]]
        e1 = (v1[0]-v0[0], v1[1]-v0[1], v1[2]-v0[2])
        e2 = (v2[0]-v0[0], v2[1]-v0[1], v2[2]-v0[2])
        nx = e1[1]*e2[2] - e1[2]*e2[1]
        ny = e1[2]*e2[0] - e1[0]*e2[2]
        nz = e1[0]*e2[1] - e1[1]*e2[0]
        mx = sum(verts[i][0] for i in f) / len(f) - cx
        my = sum(verts[i][1] for i in f) / len(f) - cy
        mz = sum(verts[i][2] for i in f) / len(f) - cz
        fixed.append(list(reversed(f))
                     if nx*mx + ny*my + nz*mz < 0 else list(f))
    return fixed


def _h01g(a, b, c=0):
    n = (a * 374761393 + b * 668265263 + c * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536.0


def make_chamfer_box(name, center, size, base_color,
                     chamfer=0.05, yaw=0.0):
    """Box with every edge cut back by `chamfer` — the single
    biggest de-blocking move: a zero-radius edge reads as CAD, a
    cut edge catches a highlight and reads as a made thing. Use for
    counters, furniture, appliances, vehicles, machine bodies."""
    cx, cy, cz = center
    hx, hy, hz = size[0]/2.0, size[1]/2.0, size[2]/2.0
    c = min(chamfer, hx * 0.45, hy * 0.45, hz * 0.45)
    verts, idx = [], {}
    for i in (-1, 1):
        for j in (-1, 1):
            for k in (-1, 1):
                idx[(i, j, k, 'x')] = len(verts)
                verts.append((cx + i*hx, cy + j*(hy-c), cz + k*(hz-c)))
                idx[(i, j, k, 'y')] = len(verts)
                verts.append((cx + i*(hx-c), cy + j*hy, cz + k*(hz-c)))
                idx[(i, j, k, 'z')] = len(verts)
                verts.append((cx + i*(hx-c), cy + j*(hy-c), cz + k*hz))
    faces = []
    for i in (-1, 1):   # X faces
        faces.append([idx[(i, -1, -1, 'x')], idx[(i, 1, -1, 'x')],
                      idx[(i, 1, 1, 'x')], idx[(i, -1, 1, 'x')]])
    for j in (-1, 1):   # Y faces
        faces.append([idx[(-1, j, -1, 'y')], idx[(1, j, -1, 'y')],
                      idx[(1, j, 1, 'y')], idx[(-1, j, 1, 'y')]])
    for k in (-1, 1):   # Z faces
        faces.append([idx[(-1, -1, k, 'z')], idx[(1, -1, k, 'z')],
                      idx[(1, 1, k, 'z')], idx[(-1, 1, k, 'z')]])
    for i in (-1, 1):   # 12 edge chamfer quads
        for j in (-1, 1):
            faces.append([idx[(i, j, -1, 'x')], idx[(i, j, 1, 'x')],
                          idx[(i, j, 1, 'y')], idx[(i, j, -1, 'y')]])
    for i in (-1, 1):
        for k in (-1, 1):
            faces.append([idx[(i, -1, k, 'x')], idx[(i, 1, k, 'x')],
                          idx[(i, 1, k, 'z')], idx[(i, -1, k, 'z')]])
    for j in (-1, 1):
        for k in (-1, 1):
            faces.append([idx[(-1, j, k, 'y')], idx[(1, j, k, 'y')],
                          idx[(1, j, k, 'z')], idx[(-1, j, k, 'z')]])
    for i in (-1, 1):   # 8 corner triangles
        for j in (-1, 1):
            for k in (-1, 1):
                faces.append([idx[(i, j, k, 'x')], idx[(i, j, k, 'y')],
                              idx[(i, j, k, 'z')]])
    verts = _yaw_rot(verts, center, yaw)
    return _finalize_mesh(name, verts, _fix_winding(verts, faces, center),
                          base_color)


def make_wedge(name, center, size, base_color, yaw=0.0, high_end='+Y'):
    """Right-triangular prism: full height at `high_end` ('+Y','-Y',
    '+X','-X'), zero at the other. Ramps, car hoods, lean-to roofs,
    embankments."""
    cx, cy, cz = center
    hx, hy, hz = size[0]/2.0, size[1]/2.0, size[2]/2.0
    lo, hi = cz - hz, cz + hz
    if high_end in ('+Y', '-Y'):
        s = 1 if high_end == '+Y' else -1
        verts = [(cx-hx, cy-s*hy, lo), (cx+hx, cy-s*hy, lo),
                 (cx+hx, cy+s*hy, lo), (cx-hx, cy+s*hy, lo),
                 (cx-hx, cy+s*hy, hi), (cx+hx, cy+s*hy, hi)]
    else:
        s = 1 if high_end == '+X' else -1
        verts = [(cx-s*hx, cy-hy, lo), (cx-s*hx, cy+hy, lo),
                 (cx+s*hx, cy+hy, lo), (cx+s*hx, cy-hy, lo),
                 (cx+s*hx, cy-hy, hi), (cx+s*hx, cy+hy, hi)]
    faces = [[0, 1, 2, 3], [0, 1, 5, 4], [2, 3, 4, 5],
             [0, 3, 4], [1, 2, 5]]
    verts = _yaw_rot(verts, center, yaw)
    return _finalize_mesh(name, verts, _fix_winding(verts, faces, center),
                          base_color)


def make_gable(name, center, size, base_color, yaw=0.0, ridge_axis='X'):
    """Symmetric triangular prism — ridge along `ridge_axis`, full
    `size` footprint, apex at +Z. THE roof shape: every flat-topped
    building in the project can carry one of these instead of a
    slab lid."""
    cx, cy, cz = center
    hx, hy, hz = size[0]/2.0, size[1]/2.0, size[2]/2.0
    lo, hi = cz - hz, cz + hz
    if ridge_axis == 'X':
        verts = [(cx-hx, cy-hy, lo), (cx+hx, cy-hy, lo),
                 (cx+hx, cy+hy, lo), (cx-hx, cy+hy, lo),
                 (cx-hx, cy, hi), (cx+hx, cy, hi)]
        faces = [[0, 1, 2, 3], [0, 1, 5, 4], [2, 3, 4, 5],
                 [0, 3, 4], [1, 2, 5]]
    else:
        verts = [(cx-hx, cy-hy, lo), (cx+hx, cy-hy, lo),
                 (cx+hx, cy+hy, lo), (cx-hx, cy+hy, lo),
                 (cx, cy-hy, hi), (cx, cy+hy, hi)]
        faces = [[0, 1, 2, 3], [0, 1, 4], [2, 3, 5],
                 [1, 2, 5, 4], [0, 3, 5, 4]]
    verts = _yaw_rot(verts, center, yaw)
    return _finalize_mesh(name, verts, _fix_winding(verts, faces, center),
                          base_color)


def make_taper_cyl(name, center, r_bottom, r_top, height, base_color,
                   segments=10, axis='Z'):
    """Frustum — r_top=0 gives a cone. Tree trunks taper; lamp
    shades flare; a straight cylinder is a pipe and almost nothing
    else in the world is a pipe."""
    cx, cy, cz = center
    h2 = height / 2.0
    verts = []
    apex_top = r_top <= 1e-6
    for ring, (z_off, rr) in enumerate(((-h2, r_bottom), (h2, r_top))):
        if ring == 1 and apex_top:
            break
        for i in range(segments):
            ang = 2.0 * math.pi * i / segments
            a, b = math.cos(ang) * rr, math.sin(ang) * rr
            if axis == 'Z':
                verts.append((cx + a, cy + b, cz + z_off))
            elif axis == 'Y':
                verts.append((cx + a, cy + z_off, cz + b))
            else:
                verts.append((cx + z_off, cy + a, cz + b))
    faces = []
    if apex_top:
        apex = len(verts)
        if axis == 'Z':
            verts.append((cx, cy, cz + h2))
        elif axis == 'Y':
            verts.append((cx, cy + h2, cz))
        else:
            verts.append((cx + h2, cy, cz))
        for i in range(segments):
            faces.append([i, (i + 1) % segments, apex])
        faces.append(list(reversed(range(segments))))
    else:
        for i in range(segments):
            ni = (i + 1) % segments
            faces.append([i, ni, ni + segments, i + segments])
        faces.append(list(reversed(range(segments))))
        faces.append(list(range(segments, segments * 2)))
    return _finalize_mesh(name, verts, _fix_winding(verts, faces, center),
                          base_color)


def _uv_sphere(center, radius, rings, segments, squash, noise, seed):
    cx, cy, cz = center
    verts = [(cx, cy, cz + radius * squash)]
    for r in range(1, rings):
        phi = math.pi * r / rings
        for s in range(segments):
            th = 2.0 * math.pi * s / segments
            k = 1.0 + (0.0 if not noise
                       else (_h01g(r, s, seed) - 0.5) * 2.0 * noise)
            rr = radius * k
            verts.append((cx + rr * math.sin(phi) * math.cos(th),
                          cy + rr * math.sin(phi) * math.sin(th),
                          cz + rr * math.cos(phi) * squash))
    verts.append((cx, cy, cz - radius * squash))
    faces = []
    for s in range(segments):
        faces.append([0, 1 + s, 1 + (s + 1) % segments])
    for r in range(rings - 2):
        base = 1 + r * segments
        for s in range(segments):
            ns = (s + 1) % segments
            faces.append([base + s, base + segments + s,
                          base + segments + ns, base + ns])
    last = len(verts) - 1
    base = 1 + (rings - 2) * segments
    for s in range(segments):
        faces.append([last, base + (s + 1) % segments, base + s])
    return verts, faces


def make_dome(name, center, radius, base_color, rings=4, segments=10,
              squash=1.0):
    """UV hemisphere sitting on its equator (base at center z).
    Tanks, hills, awning crowns, boulder tops."""
    cx, cy, cz = center
    verts, faces = _uv_sphere((cx, cy, cz), radius, rings * 2,
                              segments, squash, 0.0, 0)
    keep = [i for i, v in enumerate(verts) if v[2] >= cz - 1e-6]
    remap = {old: new for new, old in enumerate(keep)}
    verts2 = [verts[i] for i in keep]
    faces2 = [[remap[i] for i in f] for f in faces
              if all(i in remap for i in f)]
    rim = [remap[i] for i in keep
           if abs(verts[i][2] - cz) < radius * 0.35 and i != 0]
    if len(rim) >= 3:
        cxy = (cx, cy, cz)
        rim.sort(key=lambda i: math.atan2(verts2[i][1] - cy,
                                          verts2[i][0] - cx))
        faces2.append(list(reversed(rim)))
    return _finalize_mesh(name, verts2,
                          _fix_winding(verts2, faces2,
                                       (cx, cy, cz + radius * 0.4)),
                          base_color)


def make_blob(name, center, radius, base_color, noise=0.22, seed=0,
              rings=5, segments=9, squash=0.8):
    """Noise-displaced sphere — the organic silhouette a box cannot
    make. Tree crowns, bushes, rocks, hay, cloud puffs. Deterministic
    per `seed`; lumpy low-poly on purpose (the facets ARE the
    foliage read at our art scale)."""
    verts, faces = _uv_sphere(center, radius, rings, segments,
                              squash, noise, seed)
    return _finalize_mesh(name, verts, _fix_winding(verts, faces, center),
                          base_color)


def shade_smooth(obj):
    """(pass 379) Smooth-shade a part: the light runs across it without a
    step at each facet. For MIST, steam and smoke only — a translucent blob
    lit facet by facet reads as cut glass, and the outline pass draws every
    facet's edge. Solid things keep their facets (they are the art scale).
    Returns `obj`; does nothing under the audit stubs."""
    me = getattr(obj, "data", None)
    if me is None or not hasattr(me, "polygons"):
        return obj
    for p in me.polygons:
        p.use_smooth = True
    return obj


def make_soft_box(name, center, size, base_color, yaw=0.0, *, round=0.3, puff=0.0,
                  rings=10, segments=16):
    """A box with ROUNDED edges and corners (a superellipsoid), 2026-10-20.

    The Deck: "still in the too boxy phase". A chamfer cuts an edge by a
    few millimetres, which the post erases; a soft box rounds it by a share
    of the box itself. round 0.08 = a crisp box with eased edges (a
    cabinet, a monitor); 0.3 = a mattress, a cushion, an upholstered arm;
    0.6 = a pillow, a beanbag, a loaf; 1.0 = an ellipsoid. puff swells the
    middle of the top and bottom faces (a stuffed pillow, a duvet) by that
    share of the height. Recorded by the audits as its rotated box."""
    e = max(0.06, min(1.0, float(round)))
    cx, cy, cz = center
    hx, hy, hz = abs(size[0]) / 2.0, abs(size[1]) / 2.0, abs(size[2]) / 2.0
    cyw, syw = math.cos(yaw), math.sin(yaw)

    def f(w):
        c = math.cos(w)
        return math.copysign(abs(c) ** e, c)

    def g(w):
        s = math.sin(w)
        return math.copysign(abs(s) ** e, s)

    def place(x, y, z):
        if puff:
            k = max(0.0, 1.0 - (x / hx) ** 2) * max(0.0, 1.0 - (y / hy) ** 2)
            z = z * (1.0 + puff * k)
        return (cx + x * cyw - y * syw, cy + x * syw + y * cyw, cz + z)

    verts = [place(0.0, 0.0, -hz)]                     # bottom pole
    for i in range(1, rings):
        v = -math.pi / 2.0 + math.pi * i / rings
        for j in range(segments):
            u = -math.pi + 2.0 * math.pi * j / segments
            verts.append(place(hx * f(v) * f(u), hy * f(v) * g(u), hz * g(v)))
    verts.append(place(0.0, 0.0, hz))                 # top pole
    top = len(verts) - 1
    faces = []
    for j in range(segments):                          # bottom fan
        faces.append([0, 1 + (j + 1) % segments, 1 + j])
    for i in range(rings - 2):
        a, b = 1 + i * segments, 1 + (i + 1) * segments
        for j in range(segments):
            j2 = (j + 1) % segments
            faces.append([a + j, a + j2, b + j2, b + j])
    last = 1 + (rings - 2) * segments
    for j in range(segments):                          # top fan
        faces.append([last + j, last + (j + 1) % segments, top])
    return _finalize_mesh(name, verts, _fix_winding(verts, faces, center), base_color)


# ════════════════════════════════════════════════════════════════
# DETAIL DRAFT 1 primitives (2026-09-05, user: "3d scenes are still
# feeling real primitive. basic cubes and rectangles when the objects
# and environments need far more detail and complexity.")
#
# Every set was assembled from boxes, cylinders and blobs. These five
# give a builder curved silhouettes, arbitrary footprints, swept
# lines, tilted members and rolling ground:
#   · make_lathe      a revolved profile — bottles, basins, posts with
#                     caps, hydrants, tires, lamp shades, bollards
#   · make_prism      an extruded polygon on any axis — L-plans,
#                     hexagons, car side-profiles, W-beam guardrails,
#                     stair stringers, road segments at a yaw
#   · make_tube       a polyline swept with a ring — wires with sag,
#                     pipes, handrails, hoses, branches, chains
#   · make_rot_box    a box with yaw + pitch + roll — leaning posts,
#                     slumped roofs, open doors, planks on the ground
#   · make_heightfield a grid of heights — lawns that roll, ditches,
#                     dunes, the ground under everything
# Each one is registered in the audit recorder (locale_geometry_audit
# _RECORDERS) with its bounding box; an unregistered primitive is
# invisible to every gate.
# ════════════════════════════════════════════════════════════════

def _gen_lathe(center, profile, segments, loop=False):
    """profile: [(radius, z_offset), ...] bottom→top, z relative to
    center z. A zero radius at an end closes it to a point. loop=True
    joins the last ring back to the first (a torus — a steering
    wheel, a footring, a tire from a section profile) and skips the
    caps."""
    cx, cy, cz = center
    rings = []
    verts = []
    for (r, dz) in profile:
        if r <= 1e-6:
            rings.append([len(verts)])
            verts.append((cx, cy, cz + dz))
        else:
            ring = []
            for s in range(segments):
                th = 2.0 * math.pi * s / segments
                ring.append(len(verts))
                verts.append((cx + r * math.cos(th), cy + r * math.sin(th), cz + dz))
            rings.append(ring)
    faces = []
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            for s in range(segments):
                faces.append([a[0], b[(s + 1) % segments], b[s]])
        elif len(b) == 1:
            for s in range(segments):
                faces.append([a[s], a[(s + 1) % segments], b[0]])
        else:
            for s in range(segments):
                ns = (s + 1) % segments
                faces.append([a[s], a[ns], b[ns], b[s]])
    if loop and len(rings[0]) > 1 and len(rings[-1]) > 1:
        a, b = rings[-1], rings[0]
        for s in range(segments):
            ns = (s + 1) % segments
            faces.append([a[s], a[ns], b[ns], b[s]])
        return verts, faces
    # caps where the profile starts / ends open
    if len(rings[0]) > 1:
        faces.append(list(reversed(rings[0])))
    if len(rings[-1]) > 1:
        faces.append(list(rings[-1]))
    return verts, faces


def make_lathe(name, center, profile, base_color, segments=12, yaw=0.0, loop=False):
    """Revolve `profile` ([(radius, z_off), ...] bottom→top, z_off
    relative to center) about the vertical through `center`. The
    bottle, the basin, the post with a cap, the tire, the shade.
    loop=True makes a torus from a closed section profile."""
    verts, faces = _gen_lathe(center, profile, segments, loop)
    verts = _yaw_rot(verts, center, yaw)
    # (pass 435, the user: "Chairs visible through rim of bowls") a lathe is
    # wound by its PROFILE, not by its centre. _gen_lathe's faces face the
    # right-hand side of the profile's direction — outward for a section that
    # runs counter-clockwise in (r, z) (bottom, out, up, back in). The old
    # centroid rule turned every face away from the axis, so a rim's, a ring's
    # or a cup's INNER wall faced outward and was culled: the far side of every
    # bowl rim showed what stood behind it. Now: the section's signed area
    # decides (an open profile closes along the axis); clockwise reverses all.
    # Only a profile with no area (a line) falls back to the centroid rule.
    pts = [(float(r), float(z)) for r, z in profile]
    closed = loop or (len(pts) > 2 and abs(pts[0][0] - pts[-1][0]) < 1e-9 and abs(pts[0][1] - pts[-1][1]) < 1e-9)
    if not closed:
        if pts[-1][0] > 1e-6:
            pts.append((0.0, pts[-1][1]))
        if pts[0][0] > 1e-6:
            pts.append((0.0, pts[0][1]))
    area = 0.0
    for (r0, z0), (r1, z1) in zip(pts, pts[1:] + pts[:1]):
        area += r0 * z1 - r1 * z0
    if abs(area) < 1e-12:
        faces = _fix_winding(verts, faces, center)
    elif area < 0.0:
        faces = [list(reversed(f)) for f in faces]
    return _finalize_mesh(name, verts, faces, base_color)


def _gen_prism(center, polygon, length, axis):
    """polygon: [(u, v), ...] in the plane perpendicular to `axis`
    (counter-clockwise), relative to center; the prism runs
    ±length/2 along the axis. Plane mapping:
      axis Z: (u, v) → (x, y)      axis X: (u, v) → (y, z)
      axis Y: (u, v) → (x, z)"""
    cx, cy, cz = center
    n = len(polygon)
    h = length / 2.0
    def pt(u, v, w):
        if axis == "Z":
            return (cx + u, cy + v, cz + w)
        if axis == "X":
            return (cx + w, cy + u, cz + v)
        return (cx + u, cy + w, cz + v)
    verts = [pt(u, v, -h) for (u, v) in polygon] + [pt(u, v, h) for (u, v) in polygon]
    faces = [list(range(n)), list(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append([i, j, n + j, n + i])
    return verts, faces


def make_prism(name, center, polygon, length, base_color, axis="Z", yaw=0.0):
    """Extrude a polygon along `axis`. Any footprint (L-plans, bays,
    hexagons), any side profile (a car body, a W-beam, a stair
    stringer, a roof with eaves) becomes one solid. Concave polygons
    render fine in Godot's importer (Blender triangulates n-gons);
    keep them simple (< 24 points) and counter-clockwise."""
    verts, faces = _gen_prism(center, polygon, length, axis.upper())
    verts = _yaw_rot(verts, center, yaw)
    # (2026-11-01) wound about the solid's own centroid, not the centre the
    # caller passed: a road bend's shoulder and edge strips are offset from
    # the segment centre they were given (their road-side faces wound in),
    # and a car set below the origin drew roofless (pass 244)
    n = float(len(verts))
    c = (sum(v[0] for v in verts) / n, sum(v[1] for v in verts) / n, sum(v[2] for v in verts) / n)
    return _finalize_mesh(name, verts, _fix_winding(verts, faces, c), base_color)


def _gen_tube(path, radius, segments):
    """Sweep a `segments`-gon ring along the polyline `path`."""
    def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
    def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
    def mul(a, k): return (a[0] * k, a[1] * k, a[2] * k)
    def norm(a):
        l = math.sqrt(a[0] ** 2 + a[1] ** 2 + a[2] ** 2) or 1.0
        return (a[0] / l, a[1] / l, a[2] / l)
    def cross(a, b):
        return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    verts, rings = [], []
    n = len(path)
    for i, p in enumerate(path):
        t = norm(sub(path[min(i + 1, n - 1)], path[max(i - 1, 0)]))
        up = (0.0, 0.0, 1.0) if abs(t[2]) < 0.9 else (1.0, 0.0, 0.0)
        u = norm(cross(t, up))
        v = cross(u, t)
        ring = []
        for s in range(segments):
            th = 2.0 * math.pi * s / segments
            off = add(mul(u, radius * math.cos(th)), mul(v, radius * math.sin(th)))
            ring.append(len(verts))
            verts.append(add(p, off))
        rings.append(ring)
    faces = []
    for a, b in zip(rings, rings[1:]):
        for s in range(segments):
            ns = (s + 1) % segments
            faces.append([a[s], a[ns], b[ns], b[s]])
    faces.append(list(reversed(rings[0])))
    faces.append(list(rings[-1]))
    # (2026-11-01) the ring turns from u toward v = u x t, i.e. round -t,
    # so every face above winds INWARD; reversed, all of them face out
    return verts, [list(reversed(f)) for f in faces]


def make_tube(name, path, radius, base_color, segments=6):
    """A polyline swept with a ring. Wires (build the sag into the
    path with `catenary`), pipes, conduit, handrails, hoses, branches,
    chains, cables — anything that is a LINE with thickness."""
    # (2026-11-01) wound outward by construction: _fix_winding round the
    # path's centroid flipped half of any sagging wire (the centroid sits
    # below the arc, outside the tube)
    verts, faces = _gen_tube(path, radius, segments)
    return _finalize_mesh(name, verts, faces, base_color)


def catenary(a, b, sag, n=8):
    """A path from point a to point b that hangs by `sag` at the
    middle — wires between poles, a chain across a road, a clothesline."""
    out = []
    for i in range(n + 1):
        t = i / n
        x = a[0] + (b[0] - a[0]) * t
        y = a[1] + (b[1] - a[1]) * t
        z = a[2] + (b[2] - a[2]) * t - sag * (1.0 - (2.0 * t - 1.0) ** 2)
        out.append((x, y, z))
    return out


def _rot3(verts, center, yaw, pitch, roll):
    cx, cy, cz = center
    cy_, sy_ = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    cr, sr = math.cos(roll), math.sin(roll)
    out = []
    for (x, y, z) in verts:
        dx, dy, dz = x - cx, y - cy, z - cz
        # roll about local X, pitch about local Y, yaw about Z
        dy, dz = dy * cr - dz * sr, dy * sr + dz * cr
        dx, dz = dx * cp + dz * sp, -dx * sp + dz * cp
        dx, dy = dx * cy_ - dy * sy_, dx * sy_ + dy * cy_
        out.append((cx + dx, cy + dy, cz + dz))
    return out


def make_rot_box(name, center, size, base_color, yaw=0.0, pitch=0.0, roll=0.0):
    """A box turned on any axis. The leaning fence post, the plank on
    the ground, the roof slab slumped into the ruin, the door standing
    open at forty degrees, the ladder against the wall."""
    cx, cy, cz = center
    hx, hy, hz = size[0] / 2.0, size[1] / 2.0, size[2] / 2.0
    verts = [(cx - hx, cy - hy, cz - hz), (cx + hx, cy - hy, cz - hz),
             (cx + hx, cy + hy, cz - hz), (cx - hx, cy + hy, cz - hz),
             (cx - hx, cy - hy, cz + hz), (cx + hx, cy - hy, cz + hz),
             (cx + hx, cy + hy, cz + hz), (cx - hx, cy + hy, cz + hz)]
    faces = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    verts = _rot3(verts, center, yaw, pitch, roll)
    return _finalize_mesh(name, verts, _fix_winding(verts, faces, center), base_color)


def rot_box_bbox(center, size, yaw=0.0, pitch=0.0, roll=0.0):
    """Axis-aligned half-extents of a rotated box (for the audits)."""
    cx, cy, cz = center
    hx, hy, hz = size[0] / 2.0, size[1] / 2.0, size[2] / 2.0
    corners = [(cx + i * hx, cy + j * hy, cz + k * hz) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    r = _rot3(corners, center, yaw, pitch, roll)
    return (max(abs(v[0] - cx) for v in r), max(abs(v[1] - cy) for v in r), max(abs(v[2] - cz) for v in r))


def _gen_heightfield(origin, cell, heights, skirt):
    """heights[row][col] = z at (origin.x + col*cell, origin.y +
    row*cell). A skirt drops the rim to origin.z - skirt so the
    patch has no visible knife edge."""
    ox, oy, oz = origin
    rows, cols = len(heights), len(heights[0])
    verts = []
    for r in range(rows):
        for c in range(cols):
            verts.append((ox + c * cell, oy + r * cell, oz + heights[r][c]))
    faces = []
    for r in range(rows - 1):
        for c in range(cols - 1):
            a = r * cols + c
            faces.append([a, a + 1, a + cols + 1, a + cols])
    if skirt > 0.0:
        base = len(verts)
        rim = []
        for c in range(cols): rim.append((0, c))
        for r in range(1, rows): rim.append((r, cols - 1))
        for c in range(cols - 2, -1, -1): rim.append((rows - 1, c))
        for r in range(rows - 2, 0, -1): rim.append((r, 0))
        for (r, c) in rim:
            verts.append((ox + c * cell, oy + r * cell, oz - skirt))
        m = len(rim)
        for i in range(m):
            (r0, c0), (r1, c1) = rim[i], rim[(i + 1) % m]
            faces.append([r0 * cols + c0, r1 * cols + c1, base + (i + 1) % m, base + i])
        faces.append([base + i for i in range(m - 1, -1, -1)])
    return verts, faces


def make_heightfield(name, origin, cell, heights, base_color, skirt=0.3):
    """A rolling surface from a grid of heights. `origin` is the SW
    corner (x, y, base z); `heights` is rows (y) of cols (x). Lawns
    that are not planes, bar ditches, dunes, the shoulder that falls
    away, the ground under a whole set."""
    verts, faces = _gen_heightfield(origin, cell, heights, skirt)
    rows, cols = len(heights), len(heights[0])
    c = (origin[0] + (cols - 1) * cell / 2.0, origin[1] + (rows - 1) * cell / 2.0, origin[2])
    return _finalize_mesh(name, verts, faces, base_color)


def heightfield_bbox(origin, cell, heights, skirt=0.3):
    rows, cols = len(heights), len(heights[0])
    zs = [h for row in heights for h in row]
    lo, hi = min(zs), max(zs)
    cx = origin[0] + (cols - 1) * cell / 2.0
    cy = origin[1] + (rows - 1) * cell / 2.0
    cz = origin[2] + (hi + (lo - skirt)) / 2.0
    return ((cx, cy, cz), ((cols - 1) * cell / 2.0, (rows - 1) * cell / 2.0, (hi - (lo - skirt)) / 2.0))


def rolling_heights(rows, cols, amp, seed=0, base=0.0, bumps=3):
    """A deterministic gently-rolling height grid (sum of a few
    cosines + hashed noise) for make_heightfield."""
    out = []
    for r in range(rows):
        row = []
        for c in range(cols):
            z = base
            for k in range(1, bumps + 1):
                z += amp / k * (math.cos(0.9 * k * c / max(cols - 1, 1) * math.pi * 2 + seed + k) *
                                math.sin(0.7 * k * r / max(rows - 1, 1) * math.pi * 2 + seed * 0.7))
            z += (_h01g(r, c, seed) - 0.5) * amp * 0.25
            row.append(z)
        out.append(row)
    return out
