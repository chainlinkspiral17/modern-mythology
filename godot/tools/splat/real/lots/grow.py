"""grow.py (lots): the sets' own crowns, hedges and weeds as leaves: small ones where the camera goes, wide dabs farther off; crepe myrtles in flower. Their trunks stay the set's, in bark. Out: leaf.npz, wood.npz"""
import numpy as np,re,build as B
from leaf import norm
R=np.random.default_rng(9); T,NM,S,NO=B.CROWN,B.CNM,B.CCOL,B.CN; c=T.mean(1); ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2; is_=lambda rx: np.array([bool(re.search(rx,n)) for n in NM]); trunk=(S[:,0]>S[:,1]*1.02)&(S[:,2]<S[:,0]*.95)&(S[:,0]-S[:,2]<.35)&~is_('Crepe.*(Bloom|Flower)|Hedge|Shrub'); pink=(S[:,0]>S[:,1]*1.25)&(S[:,2]>S[:,1]*1.05); trunk&=~pink; d=B.off(c[:,[0,2]]); far=is_('Woods|Far_Trees|Treeline')|(d>70); LEAF=[]; W=T[trunk&(d<120)]
low=is_('Hedge|Shrub|Weeds'); weeds=is_('Weeds')
def scatter(m,per,size,kind,thick,shag=.5,most=400000):
    ix=np.where(m)[0]
    if len(ix)==0: return
    want=ar[ix]*per; n=int(min(want.sum(),most)); j=R.choice(ix,n,p=want/want.sum()); u=np.sort(R.random((n,2)),1); p=T[j,0]*u[:,:1]+T[j,1]*(u[:,1:]-u[:,:1])+T[j,2]*(1-u[:,1:]); nr=norm(NO[j]+R.normal(size=(n,3))*1e-6); nr=norm(nr*.8+np.array([0,.45,0])+R.normal(size=(n,3))*shag); p=p-NO[j]*(R.random((n,1))**2*thick)+NO[j]*(R.random((n,1))**3*thick*.35)+R.normal(size=(n,3))*size*.5; LEAF.append(np.column_stack([p,nr,size*R.uniform(.65,1.3,n),R.random(n)*6.28,np.full(n,kind) if np.ndim(kind)==0 else kind[j]]))
tree=~trunk&~far&~low; k_=np.where(pink,2,0)
scatter(tree&(d<12),900,.050,k_,.50); scatter(tree&(d>=12)&(d<30),330,.085,k_,.5); scatter(tree&(d>=30),70,.17,k_,.5,most=260000); scatter(low&~weeds&~trunk&(d<14),2600,.028,1,.10); scatter(low&~weeds&~trunk&(d>=14),420,.07,1,.12,most=120000); scatter(weeds&(d<30),900,.03,1,.03,most=40000)
scatter(far&~trunk&(d<75),9,.50,3,.8,most=110000); scatter(far&~trunk&(d>=75),2.5,1.05,3,1.2,most=110000)
L=np.concatenate(LEAF); k=L[:,8].astype(int); base={0:(.060,.095,.026),1:(.055,.090,.026),2:(.46,.13,.22),3:(.052,.078,.028),4:(.21,.10,.04)}; col=np.zeros((len(L),3))
for i,q in base.items(): m=k==i; n=int(m.sum()); col[m]=np.array(q)*np.exp(R.normal(0,.28,(n,1)))*np.exp(R.normal(0,.10,(n,3)))
np.savez('leaf.npz',P=L[:,:3].astype(np.float32),N=L[:,3:6].astype(np.float32),S=L[:,6].astype(np.float32),A=L[:,7].astype(np.float32),K=k.astype(np.uint8),C=col.astype(np.float32)); W=W if len(W) else np.zeros((1,3,3))-[0,30,0]; np.savez('wood.npz',T=W.astype(np.float32)); print('leaves',np.bincount(k),'branch triangles',len(W))
