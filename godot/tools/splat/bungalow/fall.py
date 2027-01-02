"""fall.py OUT.npy R SIDE H SQ SEED N: a square of linen let fall over a table (joinery.py "fall"); by Blender's cloth"""
import sys,bpy,bmesh,numpy as np
out=sys.argv[1]; r,side,h=map(float,sys.argv[2:5]); sq,seed,n=map(int,sys.argv[5:8]); rng=np.random.default_rng(seed)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
if sq: bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,h-.0265)); t=bpy.context.object; t.scale=(2*r,2*r,.05); bpy.ops.object.transform_apply(scale=True); b=t.modifiers.new('b','BEVEL'); b.width=.012; b.segments=3
else: bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=.05,location=(0,0,h-.0265)); t=bpy.context.object; b=t.modifiers.new('b','BEVEL'); b.width=.010; b.segments=3
t.modifiers.new('c','COLLISION'); t.collision.thickness_outer=.0015; t.collision.cloth_friction=25; t.collision.damping=.6
bpy.ops.mesh.primitive_plane_add(size=6,location=(0,0,0)); f=bpy.context.object; f.modifiers.new('c','COLLISION'); f.collision.thickness_outer=.004
u=(np.arange(n+1)/n-.5)*side; X,Y=np.meshgrid(u,u); Z=np.full_like(X,h+.004)+rng.normal(0,.0006,X.shape)+.004*np.sin(X*7+seed)*np.sin(Y*6+seed*2); V=np.stack([X,-Y,Z],2).reshape(-1,3); I=np.arange((n+1)**2).reshape(n+1,n+1); F=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],2).reshape(-1,4); m=bpy.data.meshes.new('c'); m.from_pydata(V.tolist(),[],F.tolist()); o=bpy.data.objects.new('c',m); sc.collection.objects.link(o)
c=o.modifiers.new('cloth','CLOTH'); s=c.settings; s.quality=7; s.mass=.32; s.air_damping=1.5; s.tension_stiffness=18; s.compression_stiffness=18; s.shear_stiffness=3.; s.bending_stiffness=.35; s.tension_damping=6; s.shear_damping=5; s.bending_damping=.6; cs=c.collision_settings; cs.distance_min=.0015; cs.collision_quality=3; cs.use_self_collision=True; cs.self_distance_min=.003; sc.frame_start=1; sc.frame_end=90; c.point_cache.frame_end=90
for k in range(1,91): sc.frame_set(k)
d=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P=np.empty(len(d.vertices)*3,'f'); d.vertices.foreach_get('co',P); P=P.reshape(n+1,n+1,3).astype(float); P=np.stack([P[...,0],P[...,2],-P[...,1]],2)
q=P.copy(); 
for _ in range(2): q[1:-1,1:-1]=q[1:-1,1:-1]*.5+.125*(q[:-2,1:-1]+q[2:,1:-1]+q[1:-1,:-2]+q[1:-1,2:])
w=np.clip((h-.012-P[...,1])/.03,0,1)[...,None]; P=P*(1-w)+q*w; P[...,1]=np.maximum(P[...,1],.004); print(P.min((0,1)),P.max((0,1))); np.save(out,P.astype('f'))
