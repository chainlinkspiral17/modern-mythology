"""grow.py (old town): the sets' own crowns, moss, hedges, flowers and weeds as splats, small where the camera goes and wide farther off, and the leaves that have come down. Trunks stay the set's, in bark. Out: leaf.npz, wood.npz"""
import numpy as np,re,build as B
from leaf import norm
R=np.random.default_rng(9); T,NM,S,NO=B.CROWN,B.CNM,B.CCOL,B.CN; c=T.mean(1); ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2; is_=lambda rx: np.array([bool(re.search(rx,n)) for n in NM]); d=B.off(c[:,[0,2]]); LEAF=[]; COL=[]
moss=is_('_Moss'); low=is_('_Beds|_Yard$|Bushes|Seedlings'); vine=is_('Vine'); weeds=is_('Weeds'); wood_far=is_('Far_Wood|Rim_Wood$|^Woods$|Far_Oak|Levee_Oak'); r,g,b=S.T; flower=low&((S.min(1)>.72)|(r>g*1.25)); stem=(low|vine|weeds)&~flower&(r>g*1.02)
JUDE=B.JUDE; MAR=B.MAR; GREEN=np.array([.105,.108,.030]) if JUDE else np.array([.118,.108,.028]) if MAR else np.array([.095,.082,.026]); MOSS=np.array([.30,.29,.21]) if B.HOME else np.array([.36,.29,.16]) if JUDE or MAR else np.array([.30,.20,.10])
def scatter(m,per,size,kind,thick,colour,shag=.5,most=300000,hang=0.,vary=.28):
    ix=np.where(m)[0]
    if len(ix)==0: return
    want=ar[ix]*per; n=int(min(want.sum(),most)); j=R.choice(ix,n,p=want/want.sum()); u=np.sort(R.random((n,2)),1); p=T[j,0]*u[:,:1]+T[j,1]*(u[:,1:]-u[:,:1])+T[j,2]*(1-u[:,1:]); nr=norm(NO[j]+R.normal(size=(n,3))*1e-6); nr=norm(nr*.8+np.array([0,.45*(1-hang),0])+R.normal(size=(n,3))*shag*np.array([1,1-.8*hang,1])); p=p-NO[j]*(R.random((n,1))**2*thick)+NO[j]*(R.random((n,1))**3*thick*.35)+R.normal(size=(n,3))*size*.5
    LEAF.append(np.column_stack([p,nr,size*R.uniform(.65,1.3,n),R.random(n)*6.28,np.full(n,kind)])); q=np.broadcast_to(colour if np.ndim(colour)==1 else colour[j],(n,3)); COL.append(q*np.exp(R.normal(0,vary,(n,1)))*np.exp(R.normal(0,.10,(n,3))))
tree=is_('_Leaves')&~wood_far
scatter(tree&(d<11),*((1000,.050) if MAR else (620,.068)),0,.45,GREEN,most=260000 if MAR else 230000); scatter(tree&(d>=11)&(d<28),*((420,.082) if MAR else (240,.115)),0,.5,GREEN,most=130000); scatter(tree&(d>=28)&(d<75),50,.25,0,.5,GREEN,most=90000); scatter(tree&(d>=75),9,.60,3,.6,GREEN*.9,most=36000)
scatter(moss&(d<14),900,.050,5,.03,MOSS,.35,most=110000,hang=1.); scatter(moss&(d>=14)&(d<40),300,.105,5,.05,MOSS,.35,most=46000,hang=1.); scatter(moss&(d>=40)&(d<110)&~wood_far,50,.27,5,.1,MOSS,.35,most=20000,hang=1.)
g_=low&~flower&~stem; scatter(g_&(d<12),2400,.034,1,.10,GREEN*1.05,most=130000); scatter(g_&(d>=12)&(d<40),420,.085,1,.12,GREEN*1.05,most=60000); scatter(g_&(d>=40),60,.22,1,.15,GREEN,most=24000)
pet=B.srgb_to(S)*np.array([.62,.58,.50]); scatter(flower&(d<14),2200,.026,2,.02,pet,.4,most=60000,vary=.10); scatter(flower&(d>=14)&(d<60),420,.06,2,.03,pet,.4,most=30000,vary=.10)
scatter((vine|weeds)&~stem&(d<30),1500,.034,1,.03,GREEN*1.05,most=70000); scatter(wood_far&~moss&(d<140),7,.65,3,.8,GREEN*.8,most=20000 if MAR else 50000); scatter(wood_far&~moss&(d>=140),.9,1.5,3,1.4,GREEN*.7,most=8000 if MAR else 60000)
# leaves that have come down: they lie on the lawns, the walks and along the curbs, where the crowns are over them and round about
n=60000 if JUDE else 40000 if MAR else 90000; x0,x1,z0,z1=(-32,32,-12,9) if JUDE else (-26,26,1,14) if MAR else (-20,21,-21,21); p=np.column_stack([R.uniform(x0,x1,n),np.zeros(n),R.uniform(z0,z1,n)]); keep=R.random(n)<np.clip(.34-.012*B.off(p[:,[0,2]])+.30*np.sin(p[:,0]*.7+np.sin(p[:,2]*.9)*1.4)*np.sin(p[:,2]*.8),.05,1); p=p[keep]
import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
D=np.load('solid.npz'); f=D['F'][np.isin(D['K'][D['F'][:,0]],(3,4,12))]; u,i=np.unique(f,return_inverse=True); q=D['P'][u].astype(float); bv=BVHTree.FromPolygons(q.tolist(),i.reshape(-1,3).tolist(),all_triangles=True); hit=[bv.ray_cast(Vector((a[0],-1.5 if MAR else 1.6,a[2])),Vector((0,-1,0)),3.) for a in p]; ok=np.array([h[0] is not None and h[1].y>.7 for h in hit]); p=p[ok]; p[:,1]=[h[0].y for h,o in zip(hit,ok) if o]
lawn=np.isin(D['K'][f[:,0]],(12,))[[h[2] for h,o in zip(hit,ok) if o]]; p[:,1]+=np.where(lawn,R.uniform(.02,.055,len(p)),.006); m=B.PL.free(p); p=p[m]; n=len(p); nr=norm(np.column_stack([R.normal(0,.16,n),np.ones(n),R.normal(0,.16,n)]))
LEAF.append(np.column_stack([p,nr,R.uniform(.040,.072,n),R.random(n)*6.28,np.full(n,4)])); t=np.array([[.30,.105,.03],[.24,.075,.025],[.34,.17,.05],[.16,.075,.03]]); COL.append(t[R.integers(0,4,n)]*np.exp(R.normal(0,.25,(n,1))))
L=np.concatenate(LEAF); C=np.concatenate(COL); k=L[:,8].astype(int); W=T[stem&(d<30)]; W=W if len(W) else np.zeros((1,3,3))-[0,30,0]
S_=np.isin(B.K,(6,))&B.keepT&(B.off(B.mid[:,[0,2]])<120); W=np.concatenate([W,B.T[S_]])
np.savez('leaf.npz',P=L[:,:3].astype(np.float32),N=L[:,3:6].astype(np.float32),S=L[:,6].astype(np.float32),A=L[:,7].astype(np.float32),K=k.astype(np.uint8),C=C.astype(np.float32)); np.savez('wood.npz',T=W.astype(np.float32)); print('leaves',np.bincount(k),'branch triangles',len(W))
