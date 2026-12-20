"""slim_model_test.py — the slim's regression test (2026-12-20).

The user, of the slimmed cast: "lots of models are getting deformed". This
builds a stand-in for a Meshy character (a ~200k-triangle head with a nose,
brows and lips on a few big UV islands and a hair cap cut into thousands of
tiny ones, its vertices split at every island border as Meshy exports them),
slims it to a budget far below what its islands allow, and checks what the
user saw:
  · SHAPE: the cut stays on the original's surface (the old cut crushed the
    face to hit the budget: 1.6 cm off at the nose of a 30 cm head);
  · TEXTURE: every point keeps the original's texture coordinate (a welded,
    unlocked cut smears islands into each other);
  · SHADING: no crease at island borders (the old cut lost the normals).

    blender -b --python godot/tools/blender/slim_model_test.py
    (or the bpy module: python3 godot/tools/blender/slim_model_test.py)

Prints SLIMTEST PASS / FAIL with the numbers; exit 1 on a failure.
"""
import math
import os
import random
import subprocess
import sys
import tempfile

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

HERE = os.path.dirname(os.path.abspath(__file__))


def make(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=400, ring_count=250, radius=0.12)
    me = bpy.context.active_object.data
    for v in me.vertices:
        x, y, z = v.co
        v.co.z *= 1.25
        if y < 0:
            f = math.exp(-((x / 0.012) ** 2 + (z / 0.035) ** 2)) * 0.035
            f += math.exp(-(((abs(x) - 0.035) / 0.02) ** 2 + ((z - 0.04) / 0.006) ** 2)) * 0.01
            f += math.exp(-((x / 0.025) ** 2 + ((z + 0.055) / 0.005) ** 2)) * 0.006
            v.co.y -= f
        if z > 0.06:                                # wavy strands on the hair cap
            v.co += v.normal * 0.004 * math.sin(60 * math.atan2(y, x)) * (z - 0.06) / 0.09
    for p in me.polygons:
        p.use_smooth = True
        p.select = p.center.z > 0.07
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(4.0), island_margin=0.001)
    bpy.ops.mesh.select_all(action="INVERT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(70.0), island_margin=0.01)
    bpy.ops.object.mode_set(mode="OBJECT")
    mat = bpy.data.materials.new("Body")       # a textured material, as Meshy's are
    mat.use_nodes = True
    img = bpy.data.images.new("Tex", 512, 512)
    img.generated_type = "COLOR_GRID"
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = img
    mat.node_tree.links.new(tex.outputs["Color"], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    me.materials.append(mat)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_image_format="JPEG")


def tris_of(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    ob = [o for o in bpy.context.scene.objects if o.type == "MESH"][0]
    me, mw = ob.data, ob.matrix_world
    me.calc_loop_triangles()
    uv = me.uv_layers.active.data
    out = []
    for lt in me.loop_triangles:
        out.append(([mw @ me.vertices[v].co for v in lt.vertices],
                     [Vector((uv[l].uv.x, uv[l].uv.y, 0.0)) for l in lt.loops],
                     [(mw.to_3x3() @ me.loops[l].normal).normalized() for l in lt.loops]))
    return out


def main():
    tmp = tempfile.mkdtemp(prefix="slimtest_")
    src, dst = os.path.join(tmp, "in.glb"), os.path.join(tmp, "out.glb")
    make(src)
    blender = [bpy.app.binary_path, "-b", "--python"] if not bpy.app.binary_path.endswith("python") and bpy.app.binary_path else [sys.executable]
    script = os.path.join(HERE, "slim_model.py")
    cmd = (blender + [script, "--", src, dst, "--tris", "20000"]) if blender[0] != sys.executable else [sys.executable, script, "--", src, dst, "--tris", "20000"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    line = next((l for l in r.stdout.splitlines() if l.startswith("SLIM ")), "")
    if not line or not os.path.exists(dst):
        print("SLIMTEST FAIL: the slim did not run\n" + (r.stderr or r.stdout)[-800:])
        return 1
    ref, cut = tris_of(src), tris_of(dst)
    verts = [p for P, U, N in ref for p in P]
    bvh = BVHTree.FromPolygons(verts, [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(ref))])
    rnd = random.Random(1)
    shape, tex = [], []
    for P, U, N in rnd.sample(cut, min(4000, len(cut))):
        c = (P[0] + P[1] + P[2]) / 3
        uc = (U[0] + U[1] + U[2]) / 3
        loc, n, idx, d = bvh.find_nearest(c)
        RP, RU, RN = ref[idx]
        shape.append(d)
        tex.append((barycentric_transform(loc, RP[0], RP[1], RP[2], RU[0], RU[1], RU[2]) - uc).length)
    # and the other way: the original's surface against the cut (a crushed
    # nose leaves the original's tip far from the cut, whatever the cut's own
    # points say)
    cverts = [p for P, U, N in cut for p in P]
    cbvh = BVHTree.FromPolygons(cverts, [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(cut))])
    for P, U, N in rnd.sample(ref, min(8000, len(ref))):
        for p in P:
            shape.append(cbvh.find_nearest(p)[3])
    groups = {}
    for P, U, N in cut:
        for p, nn in zip(P, N):
            groups.setdefault((round(p.x, 4), round(p.y, 4), round(p.z, 4)), []).append(nn)
    creases = sum(1 for ns in groups.values() if len(ns) > 1 and max(math.degrees(ns[0].angle(x)) for x in ns[1:]) > 20)
    shape.sort()
    tex.sort()
    res = {"tris": len(cut), "shape_max_mm": round(shape[-1] * 1000, 2), "tex_p99": round(tex[int(len(tex) * 0.99)], 4),
           "creases": creases, "slim": line[5:][:300]}
    ok = res["shape_max_mm"] < 1.0 and res["tex_p99"] < 0.005 and creases < 40
    print(("SLIMTEST PASS " if ok else "SLIMTEST FAIL ") + str(res))
    return 0 if ok else 1


code = main()
sys.stdout.flush()
os._exit(code)
