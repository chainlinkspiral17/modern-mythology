"""bake.py WHAT SAMPLES: the light on every corner of the street, reckoned once in the real shape: 'sky' the dawn alone, 'lamp' the lamps and lit windows alone"""
import sys,bpy,numpy as np,cv2,time
what,spp=sys.argv[1],int(sys.argv[2]); t0=time.time(); Z=lambda P: np.column_stack([P[:,0],-P[:,2],P[:,1]])
S=np.load('solid.npz'); L=np.load('leaf.npz'); WD=np.load('wood.npz')['T']; K=S['K']; F=S['F']; F=F[K[F[:,0]]!=6]; fk=K[F[:,0]]; em=np.isin(fk,(10,11,15))
def mesh(name,P,F,C):
    m=bpy.data.meshes.new(name); m.vertices.add(len(P)); m.vertices.foreach_set('co',Z(P).astype(np.float32).ravel()); n=F.shape[1]; m.loops.add(F.size); m.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); m.polygons.add(len(F)); m.polygons.foreach_set('loop_start',np.arange(0,F.size,n,dtype=np.int32)); m.update()
    a=m.color_attributes.new('col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.column_stack([C,np.ones(len(C))]).astype(np.float32).ravel()); m.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o); return o
def mat(name,build): m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(build(t),o.inputs[0]); return m
def diff(t): a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='col'; d=t.nodes.new('ShaderNodeBsdfDiffuse'); t.links.new(a.outputs[0],d.inputs[0]); return d.outputs[0]
def emit(t): a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='col'; d=t.nodes.new('ShaderNodeEmission'); t.links.new(a.outputs[0],d.inputs[0]); d.inputs[1].default_value=1; return d.outputs[0]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=spp; sc.cycles.max_bounces=3; sc.cycles.diffuse_bounces=2; sc.cycles.use_denoising=False; sc.render.threads_mode='FIXED'; sc.render.threads=int(sys.argv[3]) if len(sys.argv)>3 else 2
D=mat('d',diff); 
def part(P,F,C,name,M):
    u,i=np.unique(F,return_inverse=True); o=mesh(name,P[u],i.reshape(F.shape),C[u]); o.data.materials.append(M); return o,u
gl=S['C'].copy(); gl[np.isin(K,(9,))]=.03; gl[K==12]=(.05,.075,.03); gl=np.clip(gl,0,.8)
import os
fresh=os.environ.get('FRESH')=='1'                     # only the cars drawn anew are reckoned, among everything that stands; the rest keeps its light
new=S['I'][F[:,0]]>=0
if fresh: import build as B_; new=np.isin(S['I'][F[:,0]],[B_.N.index(n) for n in (os.environ.get('ONLY','').split(',') if os.environ.get('ONLY') else B_.FINE)]); rest,_=part(S['P']+S['N']*.0015,F[~em&~new],gl,'rest',D)
o,u=part(S['P']+S['N']*.0015,F[~em&new],gl,'solid',D)
# lamps and panes: how bright each kind is
P=S['P']; warm=np.zeros((len(P),3)); warm[K==10]=np.array([1.,.52,.17])*1.0; warm[K==11]=np.array([1.,.60,.24])*.8; street=(K==15)&(P[:,1]>5); warm[K==15]=np.array([1.,.50,.15])*26; warm[street]=np.array([1.,.58,.22])*34
if what=='lamp' and (fk==15).any():
    pane=np.isin(fk,(10,11)); part(P,F[pane],warm,'emit',mat('e',emit)); lf=F[fk==15]; c=P[lf].mean(1); ar=np.linalg.norm(np.cross(P[lf[:,1]]-P[lf[:,0]],P[lf[:,2]]-P[lf[:,0]]),axis=1)/2; key=np.unique(np.round(c/.45).astype(int),axis=0,return_inverse=True)[1].ravel(); cc=np.stack([np.bincount(key,c[:,j]*ar)/np.bincount(key,ar) for j in range(3)],1); AA=np.bincount(key,ar); got=[]
    for i in np.argsort(-AA):
        j=[g for g in got if np.linalg.norm(cc[i]-g[0]/g[1])<.5]
        if j: j[0][0]+=cc[i]*AA[i]; j[0][1]+=AA[i]
        else: got.append([cc[i]*AA[i],AA[i]])
    for g in got:
        q=g[0]/g[1]; hi=q[1]>5; l=bpy.data.lights.new('l','POINT'); l.energy=float(np.pi*g[1]*(34 if hi else 26)); l.color=(1.,.58,.22) if hi else (1.,.50,.15); l.shadow_soft_size=.10 if hi else .15; lo_=bpy.data.objects.new('l',l); lo_.location=(q[0],-q[2],q[1]); sc.collection.objects.link(lo_)
    print(len(got),'lamps',[round(float(g[1]),3) for g in got][:12])
else: part(P,F[em],np.full_like(warm,.05),'emit',D)
wv=WD.reshape(-1,3); wo=mesh('wood',wv,np.arange(len(wv)).reshape(-1,3),np.tile([.05,.04,.03],(len(wv),1))); wo.data.materials.append(D)
near=L['K']<9; step=np.where(L['K']==3,3,7); pick=np.where(np.arange(len(step))%step==0)[0]; p,n,s=L['P'][pick],L['N'][pick],L['S'][pick]*np.where(L['K'][pick]==3,1.6,2.3); a=np.cross(n,[.3,.1,.95]); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(n,a); V=np.stack([p-a*s[:,None]-b*s[:,None],p+a*s[:,None]-b*s[:,None],p+a*s[:,None]+b*s[:,None],p-a*s[:,None]+b*s[:,None]],1).reshape(-1,3); lo=mesh('leaf',V,np.arange(len(V)).reshape(-1,4),np.repeat(L['C'][pick]*1.6,4,0)); lo.data.materials.append(D)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']
if what=='sky':
    im=cv2.imread('sky.png').astype(np.float32)/255; im=im[...,::-1]**2.2; im=np.roll(im,im.shape[1]//4,1); im=cv2.resize(im,(1024,512),interpolation=cv2.INTER_AREA); im[258:]=(.02,.02,.02); I=bpy.data.images.new('sky',1024,512,float_buffer=True); I.colorspace_settings.name='Non-Color'; I.pixels.foreach_set(np.dstack([im[::-1],np.ones((512,1024))]).astype(np.float32).ravel()); e=w.node_tree.nodes.new('ShaderNodeTexEnvironment'); e.image=I; w.node_tree.links.new(e.outputs[0],bg.inputs[0])
else: bg.inputs[1].default_value=0
if what in ('sun','bounce'):                            # a risen sun (SUN=x,y,z toward it): 'sun' how much of it reaches a corner, 'bounce' its light thrown back by what it falls on
    from mathutils import Vector
    d_=[float(q) for q in os.environ['SUN'].split(',')]; l=bpy.data.lights.new('sun','SUN'); l.energy=1.; l.angle=.018; l.color=(1,1,1) if what=='sun' else tuple(float(q) for q in os.environ.get('SUNLIGHT','1,.62,.30').split(',')); so=bpy.data.objects.new('sun',l); so.rotation_euler=Vector((d_[0],-d_[2],d_[1])).to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(so)
print('ready %.0f s'%(time.time()-t0),len(u),'corners',flush=True)
out={}
only=sys.argv[4].split(',') if len(sys.argv)>4 else ['solid','leaf','wood']
for ob,k in ((o,'solid'),(lo,'leaf'),(wo,'wood')):
    if k not in only: continue
    at=ob.data.color_attributes.new('light','FLOAT_COLOR','POINT'); ob.data.color_attributes.active_color=at; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'sun':{'DIRECT'},'bounce':{'INDIRECT'}}.get(what,{'DIRECT','INDIRECT'}),target='VERTEX_COLORS',margin=0); q=np.empty(len(ob.data.vertices)*4,np.float32); ob.data.color_attributes['light'].data.foreach_get('color',q); out[k]=q.reshape(-1,4)[:,:3]; print(k,'%.0f s'%(time.time()-t0),out[k].mean(0),flush=True)
old=dict(np.load('light_%s.npz'%what)) if len(only)<3 or fresh else {}
if 'solid' in only: full=np.zeros((len(P),3),np.float32); full[u]=out['solid']; 
if 'solid' in only and fresh:
    from scipy.spatial import cKDTree; O=np.load('look/solid_old.npz'); k=lambda q: np.column_stack([q['P'],q['N']*.05,q['K'][:,None]*1.]); d,i=cKDTree(k(O)).query(k(S)); hit=d<1e-3; nw=np.zeros(len(P),bool); nw[u]=True; print('kept',int((hit&~nw).sum()),'new',int(nw.sum()),'lost',int((~hit&~nw).sum())); full=np.where(nw[:,None],full,old['solid'][i])
if 'solid' in only: old['solid']=full
if 'leaf' in only: old['leaf']=out['leaf'].reshape(-1,4,3).mean(1); old['at']=p
if 'wood' in only: old['wood']=out['wood']
np.savez('light_%s.npz'%what,**old); print('done')
