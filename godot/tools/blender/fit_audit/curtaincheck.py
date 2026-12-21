import sys, os, importlib.util, re
root = sys.argv[1]; sys.path.insert(0, root); sys.path.insert(0, os.path.join(root, 'locales'))
import bpy
from mathutils import Vector
def bbox(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))
for name in sys.argv[2:]:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for k in [k for k in sys.modules if k.startswith('_props') or k == 'locale_build']: del sys.modules[k]
    spec = importlib.util.spec_from_file_location('locale_build', os.path.join(root, 'locales', 'build_%s.py' % name))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    mod.export_glb = lambda *a, **k: None
    mod.join_stock = lambda *a, **k: None
    mod.main()
    B = {o.name: bbox(o) for o in bpy.data.objects if o.type == 'MESH'}
    cur = [n for n in B if re.search(r'Curtain.*(Panel|TieBack)', n)]
    hits = []
    for n in cur:
        a0, a1 = B[n]
        for m, (b0, b1) in B.items():
            if m == n or 'Curtain' in m: continue
            s = b1 - b0
            if s.x > 5 and s.y > 5: continue
            d = [min(a1[k], b1[k]) - max(a0[k], b0[k]) for k in range(3)]
            if min(d) > 0.005: hits.append((n, m, round(min(d), 3)))
    print('CURT', name, len(cur), sorted({(h[1], h[2]) for h in hits}, key=lambda x: -x[1])[:12])
