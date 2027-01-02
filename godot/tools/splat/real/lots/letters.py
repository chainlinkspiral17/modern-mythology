"""letters.py (lots): what the signs say that the sets leave blank. Out: letters.npz"""
import bpy,numpy as np; out={}
for k,t in (('gasgo','NexCorp GAS & GO'),('carwash','CAR WASH'),('name','NexCorp'),('under','RESIDENTIAL SOLUTIONS'),('bindery','THE BINDERY'),('books','BOOKS  BOUGHT & SOLD')):
    c=bpy.data.curves.new(k,'FONT'); c.body=t; c.offset=.018; c.resolution_u=5; o=bpy.data.objects.new(k,c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); m.calc_loop_triangles(); v=np.array([q.co[:2] for q in m.vertices]); f=np.array([t_.vertices[:] for t_ in m.loop_triangles]); t_=v[f]; out[k]=t_/.7
np.savez('letters.npz',**out); print({k:v.shape for k,v in out.items()})
