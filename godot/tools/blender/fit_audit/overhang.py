"""Overhang and overlap audit: build a locale, then report small objects that rest on a surface
but stick out past its edge (overhang), and small objects from different props whose boxes
cut into each other.

usage: python3 -I overhang.py <godot/tools/blender> <locale> [<locale> ...]
"""
import sys, os, importlib.util, json, re
root = sys.argv[1]; sys.path.insert(0, root); sys.path.insert(0, os.path.join(root, 'locales'))
import bpy
from mathutils import Vector

SKIP = re.compile(r'Curtain|Rod|Cord|Wire|Rug|Glow|Shadow|Wear|Decal|Leaf|Light_Beam|Seam|Stain|Scuff|Crack|Strip|Tape|Shaft|Ray|Beam|Mote|Steam|Smoke|Spill|Puddle|Drip|Ring$|_View_|^View_|Far_|Mid_|Ground|Path|Dust|Pool|Grain|Paper_Edge|Handle|Hinge|Knob|Pull|Cable', re.I)

def bbox(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))

def group(n):
    t = re.split(r'[_.]', n)
    return '_'.join(t[:2]) if len(t) > 2 else t[0]

for name in sys.argv[2:]:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for k in [k for k in sys.modules if k.startswith('_props') or k == 'locale_build']: del sys.modules[k]
    spec = importlib.util.spec_from_file_location('locale_build', os.path.join(root, 'locales', 'build_%s.py' % name))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    mod.export_glb = lambda *a, **k: None
    try:
        mod.join_stock = lambda *a, **k: None
    except Exception:
        pass
    mod.main()
    dg = bpy.context.evaluated_depsgraph_get(); S = bpy.context.scene
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    boxes = {o.name: bbox(o) for o in meshes}
    small = [n for n, (a, b) in boxes.items() if max(b - a) < 1.3 and not SKIP.search(n)]
    over = []
    for n in small:
        lo, hi = boxes[n]
        c = (lo + hi) / 2
        hit = S.ray_cast(dg, Vector((c.x, c.y, lo.z + 0.004)), Vector((0, 0, -1)), distance=0.05)
        if not hit[0] or hit[4].name == n:
            continue
        sup = hit[4].name
        if sup not in boxes or SKIP.search(sup):
            continue
        sa, sb = boxes[sup]
        if abs(sb.z - lo.z) > 0.03:     # not resting on the support's top
            continue
        ov = max(sa.x - lo.x, hi.x - sb.x, sa.y - lo.y, hi.y - sb.y)
        # does something else hold the overhanging part up? sample the corners
        free = 0
        for px in (lo.x + 0.01, hi.x - 0.01):
            for py in (lo.y + 0.01, hi.y - 0.01):
                h = S.ray_cast(dg, Vector((px, py, lo.z + 0.004)), Vector((0, 0, -1)), distance=0.06)
                if not h[0] or h[4].name == n:
                    free += 1
        if ov > 0.03 and free >= 1:
            over.append((n, sup, round(ov, 3), free))
    lap = []
    for i, n in enumerate(small):
        a0, a1 = boxes[n]
        for m in small[i + 1:]:
            if group(m) == group(n):
                continue
            b0, b1 = boxes[m]
            d = [min(a1[k], b1[k]) - max(a0[k], b0[k]) for k in range(3)]
            if min(d) > 0.02:
                lap.append((n, m, round(min(d), 3)))
    print('OVER', name, json.dumps(sorted(over, key=lambda r: -r[2])))
    print('LAP', name, json.dumps(sorted(lap, key=lambda r: -r[2])))
