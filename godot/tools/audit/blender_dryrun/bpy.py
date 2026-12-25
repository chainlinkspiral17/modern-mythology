"""A minimal stand-in for Blender's bpy — enough for the _props kits, so
every builder can run its REAL kit code outside Blender and surface the
errors Blender would hit (bad kwargs, NameErrors, bad face indices)."""
import types, os

class _Any:
    """Permissive stand-in: any attribute, any call, empty iteration."""
    def __init__(self, *a, **k): pass
    def __getattr__(self, n):
        if n.startswith("__"): raise AttributeError(n)
        v = _Any(); object.__setattr__(self, n, v); return v
    def __call__(self, *a, **k): return _Any()
    def __iter__(self): return iter(())
    def __len__(self): return 0
    def __getitem__(self, k): return _Any()
    def __setitem__(self, k, v): pass
    def __bool__(self): return True
    # (2026-12-21) arithmetic on a stand-in (build_vehicle_cab's
    # `o.location.z += rise` on objects read back from bpy.data) stays a stand-in
    def _num(self, *a): return _Any()
    __add__ = __radd__ = __iadd__ = __sub__ = __rsub__ = __isub__ = _num
    __mul__ = __rmul__ = __imul__ = __truediv__ = __rtruediv__ = __itruediv__ = _num
    def __float__(self): return 0.0
STATS = {"meshes": 0, "verts": 0, "faces": 0, "bad": []}

class _Layer:
    def __init__(self, n): self.data = [types.SimpleNamespace(color=None) for _ in range(n)]
class _VC(dict):
    def __init__(self, mesh): super().__init__(); self._m = mesh
    def new(self, name="Col"):
        self[name] = _Layer(self._m._loops); return self[name]
    def __getitem__(self, k):
        if isinstance(k, int): return list(self.values())[k]
        return dict.__getitem__(self, k)
    @property
    def active(self): return list(self.values())[0] if self else None
class _Poly:
    def __init__(self, start, n, verts=(), co=None):
        self.loop_indices = range(start, start + n); self.vertices = tuple(verts); self.material_index = 0
        self._co = co
    @property
    def center(self):
        """(2026-12-25) the splat stage kit paints ground by each face's centre"""
        pts = [self._co[i] for i in self.vertices] if self._co else [(0.0, 0.0, 0.0)]
        n = float(len(pts))
        return _V3(sum(q[0] for q in pts) / n, sum(q[1] for q in pts) / n, sum(q[2] for q in pts) / n)
class _V3(tuple):
    def __new__(cls, x, y, z): return tuple.__new__(cls, (x, y, z))
    x = property(lambda s: s[0]); y = property(lambda s: s[1]); z = property(lambda s: s[2])
class _Co:
    """A vertex's position, read and written in place (the diner turns its
    clock hands by assigning v.co[1], v.co[2])."""
    __slots__ = ("_l", "_i")
    def __init__(self, l, i): self._l, self._i = l, i
    def _set(self, k, v):
        c = list(self._l[self._i]); c[k] = v; self._l[self._i] = tuple(c)
    x = property(lambda s: s._l[s._i][0], lambda s, v: s._set(0, v))
    y = property(lambda s: s._l[s._i][1], lambda s, v: s._set(1, v))
    z = property(lambda s: s._l[s._i][2], lambda s, v: s._set(2, v))
    def __getitem__(self, k): return self._l[self._i][k]
    def __setitem__(self, k, v): self._set(k, v)
    def __iter__(self): return iter(self._l[self._i])
    def __len__(self): return 3
class _Vert:
    __slots__ = ("_l", "_i")
    def __init__(self, l, i): self._l, self._i = l, i
    @property
    def co(self): return _Co(self._l, self._i)
    @co.setter
    def co(self, v): self._l[self._i] = tuple(v)
class _Verts:
    """mesh.vertices over the kit's own coordinate list — made on the way
    past, not kept (a town is a million and a half of them). (pass 379: the
    export's winding step reads positions, so the dry run has to carry them)"""
    def __init__(self): self._co = []
    def __len__(self): return len(self._co)
    def __iter__(self): return (_Vert(self._co, i) for i in range(len(self._co)))
    def __getitem__(self, i): return _Vert(self._co, i)
class Mesh(_Any):
    def __init__(self, name):
        object.__setattr__(self, "name", name); object.__setattr__(self, "_loops", 0)
        object.__setattr__(self, "vertices", _Verts())
        object.__setattr__(self, "polygons", []); object.__setattr__(self, "vertex_colors", _VC(self))
        object.__setattr__(self, "materials", []); object.__setattr__(self, "users", 0)
    def from_pydata(self, verts, edges, faces):
        nv = len(verts)
        for v in verts:
            if len(v) != 3 or any(c != c for c in v):
                STATS["bad"].append((self.name, "bad vertex %r" % (v,))); break
        start = 0
        for f in faces:
            if len(f) < 3 or len(set(f)) != len(f) or any((not isinstance(i, int)) or i < 0 or i >= nv for i in f):
                STATS["bad"].append((self.name, "bad face %r (nv=%d)" % (list(f)[:6], nv))); break
            self.polygons.append(_Poly(start, len(f), f, verts)); start += len(f)
        self._loops = start
        if not self.vertices._co and all(len(v) == 3 for v in verts):
            self.vertices._co = [tuple(v) for v in verts]
        STATS["meshes"] += 1; STATS["verts"] += nv; STATS["faces"] += len(faces)
    def update(self, *a, **k): pass
    def as_pointer(self): return id(self)

class _Obj(_Any):
    def __init__(self, name, data=None):
        object.__setattr__(self, "name", name); object.__setattr__(self, "data", data if data is not None else Mesh(name + "_mesh"))
        object.__setattr__(self, "users", 1)
        # (pass 379) a mesh object says so, and has no custom properties: the
        # export's winding step asks both, and under _Any every object was
        # "not a mesh" and "marked inward" — the step would have run on nothing
        object.__setattr__(self, "type", "MESH" if isinstance(self.data, Mesh) else "EMPTY")
    def get(self, key, default=None): return default

class _Coll(list):
    def new(self, name, data=None, *a, **k):
        o = Mesh(name) if (data is None and self is data_meshes) else _Obj(name, data)
        self.append(o); return o
    def get(self, name, default=None):
        for o in self:
            if getattr(o, "name", None) == name: return o
        return default
    def remove(self, o, do_unlink=True):
        if o in self: list.remove(self, o)

data_meshes = _Coll()
data = _Any()
data.meshes = data_meshes; data.objects = _Coll(); data.materials = _Coll(); data.images = _Coll()
class _Ctx(_Any):
    @property
    def active_object(self):
        return data.objects[-1] if data.objects else _Obj("none")
    @property
    def object(self):
        return self.active_object
context = _Ctx()
context.collection = _Any(); context.collection.objects = _Any()
context.collection.objects.link = lambda o: None
context.scene = _Any(); context.scene.objects = data.objects
class _Gltf:
    def __call__(self, **kw):
        fp = kw.get("filepath"); STATS["export"] = fp; STATS["export_kw"] = kw
        if fp and not os.path.exists(fp):
            os.makedirs(os.path.dirname(fp), exist_ok=True)
            open(fp, "wb").close(); STATS["touched"] = fp
    def get_rna_type(self):
        # a NEW exporter (2026-09-24): no `export_colors`; vertex colours
        # export only via export_vertex_color='ACTIVE' (default 'MATERIAL'
        # skips material-less meshes — the 09-24 sheet's white rooms)
        _ev = types.SimpleNamespace(enum_items=[types.SimpleNamespace(identifier=i)
                                                for i in ("MATERIAL", "ACTIVE", "NONE")])
        return types.SimpleNamespace(properties={"export_normals": 1, "export_vertex_color": _ev,
                                                 "export_active_vertex_color_when_no_material": 1})
def _prim(**k):
    data.objects.append(_Obj("prim"))
ops = _Any()
ops.export_scene = _Any(); ops.export_scene.gltf = _Gltf()
ops.mesh = _Any()
for _n in ("primitive_uv_sphere_add", "primitive_cube_add", "primitive_cylinder_add", "primitive_cone_add",
           "primitive_plane_add", "primitive_ico_sphere_add", "primitive_torus_add"):
    setattr(ops.mesh, _n, _prim)
