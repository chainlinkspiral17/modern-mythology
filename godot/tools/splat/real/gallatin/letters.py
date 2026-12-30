"""letters.py: NexCorp's name as flat pieces, for the van's sides and the board by the gate. Out: letters.npz (x right, y up, height of a capital 1)"""
import bpy,numpy as np
out={}
for k,t in (('name','NexCorp'),('under','RESIDENTIAL SOLUTIONS'),('sign1','NO'),('sign2','OUTLET')):
    c=bpy.data.curves.new(k,'FONT'); c.body=t; c.align_x='CENTER' if k.startswith('sign') else 'LEFT'; c.offset=.018 if k=='name' else .008; c.resolution_u=5; o=bpy.data.objects.new(k,c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); m.calc_loop_triangles(); v=np.array([q.co[:2] for q in m.vertices]); f=np.array([q.vertices[:] for q in m.loop_triangles]); h=v[:,1].max()-max(v[:,1].min(),0); out[k]=v[f]/h
a=np.linspace(0,2*np.pi,49); r=[]                      # his mark: a ring with a piece out of it, round a dot
for i in range(48):
    if 4<=i<9: continue
    p=[np.array([np.cos(q),np.sin(q)]) for q in a[i:i+2]]; r+=[[p[0]*.5,p[1]*.5,p[1]*.34],[p[0]*.5,p[1]*.34,p[0]*.34]]
for i in range(48): p=[np.array([np.cos(q),np.sin(q)]) for q in a[i:i+2]]; r.append([p[0]*0,p[0]*.17,p[1]*.17])
out['mark']=np.array(r)+np.array([0,.5]); np.savez('letters.npz',**out); print({k:(len(v),v.reshape(-1,2).min(0).round(2),v.reshape(-1,2).max(0).round(2)) for k,v in out.items()})
