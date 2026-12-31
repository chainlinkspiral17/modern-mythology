"""the light's grain taken out: a pane that shines with it, seen flat on, through the renderer's own denoiser"""
import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung')]; from where import *
import bpy,numpy as np,time
t0=time.time(); L=np.load('out/light.npy').astype('f'); H,W=L.shape[:2]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; c.samples=1; c.use_adaptive_sampling=False; c.use_denoising=True; c.denoising_input_passes='RGB'; c.pixel_filter_type='BOX'; c.max_bounces=0; sc.view_settings.view_transform='Raw'; sc.render.resolution_x,sc.render.resolution_y=W,H
k=np.log1p(np.maximum(L,0)*8)
i=bpy.data.images.new('l',W,H,float_buffer=True); i.colorspace_settings.name='Non-Color'; b=np.ones((H,W,4),'f'); b[...,:3]=L[::-1]; i.pixels.foreach_set(b.ravel())
m=bpy.data.materials.new('m'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); a=t.nodes.new('ShaderNodeTexImage'); a.image=i; a.interpolation='Closest'; e=t.nodes.new('ShaderNodeEmission'); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(a.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],o.inputs[0])
w,h=W/1000,H/1000; me=bpy.data.meshes.new('p'); me.from_pydata([(0,0,0),(w,0,0),(w,h,0),(0,h,0)],[],[(0,1,2,3)]); u=me.uv_layers.new(); u.data.foreach_set('uv',np.array([0,0,1,0,1,1,0,1],'f')); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('p',me))
ca=bpy.data.cameras.new('c'); ca.type='ORTHO'; ca.ortho_scale=max(w,h); co=bpy.data.objects.new('c',ca); co.location=(w/2,h/2,1); sc.collection.objects.link(co); sc.camera=co
sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='32'; sc.render.filepath=OFF+'/out/den.exr'; bpy.ops.render.render(write_still=True)
r=bpy.data.images.load(OFF+'/out/den.exr'); r.colorspace_settings.name='Non-Color'; q=np.empty(H*W*r.channels,'f'); r.pixels.foreach_get(q); q=q.reshape(H,W,-1)[::-1,:,:3]; print('same place',np.corrcoef(q[::7,::7].ravel(),L[::7,::7].ravel())[0,1],L.mean(),q.mean()); np.save('out/light_d.npy',q.astype('f2')); print(round(time.time()-t0))
