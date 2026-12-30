"""view.py GLB OUT 'x,y,z,tx,ty,tz,fov;…' [W H spp]: plain daylight look at a model"""
import bpy,sys,math; from mathutils import Vector
g,out,cams=sys.argv[1:4]; W,H,spp=[int(x) for x in (sys.argv[4:7] or (960,540,12))]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=g); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.render.resolution_x=W; s.render.resolution_y=H; s.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.65,.8,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
l=bpy.data.lights.new('s','SUN'); l.energy=3; o=bpy.data.objects.new('s',l); o.rotation_euler=(math.radians(55),0,math.radians(150)); s.collection.objects.link(o)
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co; c.sensor_fit='VERTICAL'; c.clip_end=2000; c.clip_start=.02
for i,q in enumerate(cams.split(';')):
    v=[float(x) for x in q.split(',')]; p=Vector((v[0],-v[2],v[1])); t=Vector((v[3],-v[5],v[4])); co.location=p; co.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler(); c.angle=math.radians(v[6]); s.render.filepath=out+'%d.png'%i; bpy.ops.render.render(write_still=True)
