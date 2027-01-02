"""look(meshes,out,views): Cycles pictures of meshes. meshes: [(V,F,color or vertex colors)]"""
import bpy, numpy as np, math, mathutils
def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.use_denoising=True; s.cycles.device='CPU'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.6,.7,1); w.node_tree.nodes['Background'].inputs[1].default_value=.5
    s.view_settings.view_transform='Standard'; return s
def add(V,F,C=(.75,.5,.4),smooth=True,name='m'):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],[tuple(int(i) for i in f) for f in F]); me.update()
    if smooth:
        me.shade_smooth()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.6
    C=np.asarray(C,float)
    if C.ndim==2:
        a=me.color_attributes.new('c','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[C[:,:3],np.ones(len(C))].astype('f').ravel()); n=m.node_tree.nodes.new('ShaderNodeVertexColor'); n.layer_name='c'; m.node_tree.links.new(n.outputs[0],b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value=(*C[:3],1)
    me.materials.append(m); return o
def cam(frm,at,up=(0,1,0),ortho=None,fov=30,size=(900,900)):
    s=bpy.context.scene; c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); s.collection.objects.link(o)
    f=(mathutils.Vector(at)-mathutils.Vector(frm)).normalized(); r=f.cross(mathutils.Vector(up)).normalized(); u=r.cross(f); M=mathutils.Matrix((r,u,-f)).transposed().to_4x4(); M.translation=mathutils.Vector(frm); o.matrix_world=M
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    else: c.angle=math.radians(fov)
    c.clip_start=.001; s.camera=o; s.render.resolution_x,s.render.resolution_y=size; return o
def sun(d,e=3,c=(1,.95,.9)):
    l=bpy.data.lights.new('l','SUN'); l.energy=e; l.color=c; l.angle=.2; o=bpy.data.objects.new('l',l); bpy.context.scene.collection.objects.link(o); o.rotation_mode='QUATERNION'; o.rotation_quaternion=mathutils.Vector(d).normalized().to_track_quat('-Z','Y')
def shoot(p): bpy.context.scene.render.filepath=p; bpy.ops.render.render(write_still=True)
def painted(V,F,FT,T,img,nrm=None,size=None,rough=.55,name='p'):
    """T in 0..1, y up; img, nrm: files"""
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],[tuple(int(i) for i in f) for f in F]); me.update(); me.shade_smooth(); uv=me.uv_layers.new(name='u'); uv.data.foreach_set('uv',T[np.asarray(FT).ravel()].astype('f').ravel())
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); nt.links.new(t.outputs[0],b.inputs['Base Color'])
    if nrm: u=nt.nodes.new('ShaderNodeTexImage'); u.image=bpy.data.images.load(nrm); u.image.colorspace_settings.name='Non-Color'; n=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(u.outputs[0],n.inputs['Color']); nt.links.new(n.outputs[0],b.inputs['Normal'])
    me.materials.append(m); return o
