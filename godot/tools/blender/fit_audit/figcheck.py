"""Fit audit for people and soft goods: build a locale, then report
 FIGX  a figure's part cutting into furniture (not the seat it sits on, not what a hand holds)
 FIGF  two figures cutting into each other
 FEET  a standing figure's shoe floating over or sunk into what it stands on
 SOFT  a soft good (blanket, pillow, clothes...) sunk into or floating off what it lies on
usage: python3 -I figcheck.py <godot/tools/blender> <locale> [...]"""
import sys, os, importlib.util, json, re
root = sys.argv[1]; sys.path.insert(0, root); sys.path.insert(0, os.path.join(root, 'locales'))
import bpy
from mathutils import Vector
PART = re.compile(r'^(?P<fig>.+?)_(?P<part>Arms_Folded|UpperArm|Forearm|Hair_Back|Hair|Head|Neck|Torso|Waist|Skirt|Thigh|Shin|Shoe|Hand|Arm|Leg)(_[LR]|_[0-9]+|_Heel|_Toe|_Upper|_Sole)*(?P<tag>__\w+)?$')
SOFT = re.compile(r'Blanket|Pillow|Quilt|Towel|Throw(?!_)|Jacket|Coat(?!Rack|_Hook)|Clothes|Laundry|Scarf|Sweater|Shirt|Duvet|Comforter|Sheet(?!_Music|_Metal|rock)|Hoodie|Robe', re.I)
def bbox(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))
def tag(n):
    m = re.search(r'__(\w+)$', n); return m.group(1) if m else None
def compat(a, b):
    ta, tb = tag(a), tag(b)
    return not (ta and tb and ta != tb)
def ov(a, b):
    return [min(a[1][k], b[1][k]) - max(a[0][k], b[0][k]) for k in range(3)]
def toks(n): return re.split(r'[_.]', n)
def related(a, b):
    ta, tb = toks(a), toks(b); k = 0
    while k < min(len(ta), len(tb)) and ta[k] == tb[k]: k += 1
    return k >= 2
for name in sys.argv[2:]:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for k in [k for k in sys.modules if k.startswith('_props') or k == 'locale_build']: del sys.modules[k]
    spec = importlib.util.spec_from_file_location('locale_build', os.path.join(root, 'locales', 'build_%s.py' % name))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    mod.export_glb = lambda *a, **k: None
    mod.join_stock = lambda *a, **k: None
    mod.main()
    dg = bpy.context.evaluated_depsgraph_get(); S = bpy.context.scene
    B = {o.name: bbox(o) for o in bpy.data.objects if o.type == 'MESH'}
    figpart = {}
    for n in B:
        m = PART.match(n)
        if m: figpart[n] = (m.group('fig'), m.group('part'))
    figs = {}
    for n, (f, p) in figpart.items(): figs.setdefault(f, []).append(n)
    figs = {f: ps for f, ps in figs.items() if len(ps) >= 4 and any(figpart[p][1] == 'Torso' for p in ps) and any(figpart[p][1] in ('Head', 'Hair') for p in ps)}
    isfig = {n for ps in figs.values() for n in ps}
    others = [n for n in B if n not in isfig and not (max(B[n][1] - B[n][0]) > 6 and min((B[n][1] - B[n][0])[:2]) > 3)]
    figx, figf, feet, soft = [], [], [], []
    for f, ps in figs.items():
        fb = (Vector([min(B[p][0][k] for p in ps) for k in range(3)]), Vector([max(B[p][1][k] for p in ps) for k in range(3)]))
        seated = any(figpart[p][1] == 'Thigh' for p in ps) and (fb[1].z - fb[0].z) < 1.45
        near = [o for o in others if min(ov(fb, B[o])) > 0.0 and compat(f, o) and not o.startswith(f + '_')]
        for p in ps:
            part = figpart[p][1]
            for o in near:
                d = ov(B[p], B[o]); dm = min(d)
                if dm <= 0.03: continue
                sz = B[o][1] - B[o][0]
                if part in ('Hand', 'Forearm', 'Arm') and max(sz) < 0.5: continue        # holding it
                if part in ('Thigh', 'Waist', 'Skirt', 'Shin', 'Leg') and d[2] <= 0.05 and B[o][1].z <= B[p][0].z + 0.05: continue   # sitting on it
                if SOFT.search(o) and dm <= 0.08: continue   # a cushion gives
                figx.append((p, o, round(dm, 3)))
        for g, qs in figs.items():
            if g <= f or not compat(f, g): continue
            for p in ps:
                for q in qs:
                    dm = min(ov(B[p], B[q]))
                    if dm > 0.03: figf.append((p, q, round(dm, 3)))
        if not seated:
            for p in ps:
                if figpart[p][1] != 'Shoe': continue
                lo, hi = B[p]; c = (lo + hi) / 2
                o = Vector((c.x, c.y, lo.z + 0.004)); hit = None
                for _ in range(8):
                    h = S.ray_cast(dg, o, Vector((0, 0, -1)), distance=3.0)
                    if not h[0]: break
                    if h[4].name in isfig or h[4].name.startswith(f + '_'):
                        o = h[1] - Vector((0, 0, 0.001)); continue
                    hit = h; break
                if hit is None: continue
                gap = lo.z - hit[1].z
                if gap > 0.03:
                    feet.append((p, hit[4].name, round(gap, 3)))
    for n in B:
        if n in isfig or not SOFT.search(n): continue
        lo, hi = B[n]
        for o in others:
            if o == n or related(n, o) or not compat(n, o): continue
            dm = min(ov(B[n], B[o]))
            if dm > 0.05 and not SOFT.search(o):
                soft.append((n, o, round(dm, 3)))
        c = (lo + hi) / 2
        h = S.ray_cast(dg, Vector((c.x, c.y, lo.z - 0.001)), Vector((0, 0, -1)), distance=2.0)
        if h[0] and lo.z - h[1].z > 0.04 and (hi - lo).z < 0.4:
            soft.append((n, 'FLOAT over ' + h[4].name, round(lo.z - h[1].z, 3)))
    for k, v in (('FIGX', figx), ('FIGF', figf), ('FEET', feet), ('SOFT', soft)):
        print(k, name, json.dumps(sorted(v, key=lambda r: -abs(r[2]))))
    print('FIGS', name, len(figs))
