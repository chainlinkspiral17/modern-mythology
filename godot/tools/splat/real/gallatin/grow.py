"""grow.py (Gallatin): the avenue's oaks, bushes, woods and weeds as splats, where the set has them, in the greens of Andy's paintings. Out: leaf.npz, wood.npz"""
import numpy as np,math,leaf as LF,build as B
from leaf import LEAF,WOOD,norm,tree,bush,palette
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
import leaf; leaf.Pn=B.G+'assets/concept/scenes/angles/v6_water_tower/painted/v%03d.png'
R=LF.R; T,N,W,off=B.T,B.N,B.W,B.off; s=B.srgb(B.C)
def crown(n):                                           # an oak of the set, as the room its crown has: heights, middle and reach all round
    q=T[W==list(N).index(n)]; c=s[W==list(N).index(n)]; gr=c[:,1]>c[:,0]*1.05; foot=q[~gr].reshape(-1,3); y0=foot[:,1].min(); f=foot[foot[:,1]<y0+.5]; o=np.array([f[:,0].mean(),y0+.25,f[:,2].mean()]); v=q[gr].reshape(-1,3)-o; hs=np.linspace(v[:,1].min()+.1,v[:,1].max()-.02,11); rg=[]
    for y in hs:
        m=np.abs(v[:,1]-y)<(hs[1]-hs[0])*.9; p=v[m][:,[0,2]]; c0=p.mean(0) if len(p) else np.zeros(2); d=p-c0; a=np.arctan2(-d[:,1],d[:,0])%(2*np.pi); r=np.hypot(*d.T); w=[]
        for k in range(20): j=np.abs((a-(k+.0)/20*2*np.pi+np.pi)%(2*np.pi)-np.pi)<.32; w.append(np.percentile(r[j],88) if j.any() else (np.median(r) if len(r) else .3)*.6)
        w=np.array(w); w=(w+np.roll(w,1)+np.roll(w,-1))/3; rg.append([y*100,c0[0]*100,-c0[1]*100,*(w*100)])
    L=[]; r_=np.random.default_rng(int(abs(o[0])*10)); m=len(hs)//2
    for k in range(6): a=(k+r_.random()*.6)/6*2*np.pi; j=m+r_.integers(-1,3); w=rg[j]; d=w[3+int(a/(2*np.pi)*20)%20]*.6/100; L.append([w[1]/100+math.cos(a)*d,w[2]/100+math.sin(a)*d,w[0]/100])
    return o,(v[:,1].max()),rg,L
trees=[n for n in N if n.startswith('Live_Oak')]
for n in trees:
    o,h,rg,L=crown(n); d=off(np.array([[o[0],o[2]]]))[0]; near=0 if d<9 else (1 if d<34 else 2); i0,w0=len(LEAF),len(WOOD); tree(o[0],o[2],h,rg,L,near)
    if near<2:                                          # his crowns are full: as many again, a hand's breadth off
        for q in LEAF[i0:]: p=q.copy(); p[:,:3]+=R.normal(size=(len(p),3))*.20; p[:,7]=R.random(len(p))*6.28; LEAF.append(p)
    for q in LEAF[i0:]: q[:,1]+=o[1]
    WOOD[w0:]=[np.asarray(q)+np.array([0,o[1],0]) for q in WOOD[w0:]]; print(n,'at',o.round(1),'h %.1f'%h,'near',near)
def lumps(names,gap=1.05):
    q=T[np.isin(np.array(N,object)[W],names)]; k=np.unique(np.round(q.reshape(-1,3)/.004).astype(np.int64)@np.array([73856093,19349663,83492791]),return_inverse=True)[1].reshape(-1,3); nc,lab=connected_components(coo_matrix((np.ones(2*len(k)),(np.r_[k[:,0],k[:,1]],np.r_[k[:,1],k[:,2]])),shape=(k.max()+1,)*2),directed=False); l=lab[k[:,0]]; o=np.argsort(l,kind='stable'); cut=np.r_[0,np.where(np.diff(l[o]))[0]+1,len(o)]; bb=np.array([[*q[o[a:b]].reshape(-1,3).min(0),*q[o[a:b]].reshape(-1,3).max(0)] for a,b in zip(cut,cut[1:])]); ct=(bb[:,:3]+bb[:,3:])/2; sz=(bb[:,3:]-bb[:,:3])/2; used=np.zeros(len(bb),bool)
    for c in np.argsort(-sz.prod(1)):
        if used[c]: continue
        g=(np.abs(ct-ct[c])<sz[c]*gap).all(1)&~used; used|=g; yield bb[g,:3].min(0),bb[g,3:].max(0)
nb=0
for lo,hi in lumps(['Yard_Shrubs']):                    # his shrubs: round, dense, down to the ground
    c=(lo+hi)/2; e=(hi-lo)/2; d=off(c[None,[0,2]])[0]; n=int((9000 if d<9 else 4200 if d<20 else 1300)*min(2.2,e[0]*e[1]*2+.15)); c[1]=lo[1]+(hi[1]-lo[1])*.42; i0=len(LEAF); bush(np.array([c[0],c[1]-lo[1],c[2]]),e[0]*1.02,(hi[1]-c[1]),e[2]*1.02,n,.034 if d<9 else .052 if d<20 else .10); LEAF[-1][:,1]+=lo[1]; nb+=1
print(nb,'shrubs')
# the woods beyond, as crowns of big dabs over the set's own ribbon
for nms,n,sz in ((('Creek_Wood','Creek_Wood_Low','Creek_Wood_West','Creek_Wood_East','Creek_Wood_North'),150000,.30),(('Treeline_Creek','Treeline_Creek_East','Treeline_Creek_North','Treeline_East','Treeline_West','Street_Oaks_Far','Treeline_Ring'),80000,.50)):
    q=B.CROWN[np.isin(np.array(N,object)[W],nms)]; c=q.mean(1); q=q[(np.abs(c[:,0])<150)]; c=q.mean(1); a=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)*np.where(c[:,2]>30,1.6,1.); j=R.choice(len(q),n,p=a/a.sum()); u=np.sort(R.random((n,2)),1); p=q[j,0]*u[:,:1]+q[j,1]*(u[:,1:]-u[:,:1])+q[j,2]*(1-u[:,1:]); nr=norm(np.cross(q[j,1]-q[j,0],q[j,2]-q[j,0])); bump=np.sin(p[:,0]*1.9)*np.sin(p[:,2]*2.3)+np.sin(p[:,0]*.9+p[:,1]*1.3); p=p+nr*(R.uniform(-.7,.6,n)+bump*.35)[:,None]*sz; LEAF.append(np.column_stack([p,norm(nr*.7+np.array([0,.5,0])+R.normal(size=(n,3))*.5),sz*R.uniform(.55,1.2,n),R.random(n)*6.2832,np.full(n,3)]))
# brown leaves along the curbs
import underfoot
g=T[np.isin(B.K,(3,4))&(B.nrm[:,1]>.6)&(np.abs(B.mid[:,0])<8)&(B.mid[:,2]>-30)]; n=15000; fz=R.uniform(-24,39,n); sg=np.where(R.random(n)<.5,-1,1); w=R.random(n); e=np.abs(R.normal(size=n)); fx=np.where(sg>0,.14+3.62-e*.16,.14-3.62+e*.16); fx=np.where(w>.55,np.where(sg>0,4.55+R.random(n)*1.5,-4.35-R.random(n)*1.5),fx); fx=np.where(w>.88,R.uniform(-3,3.2,n),fx); clump=np.sin(fz*1.3)+np.sin(fz*.37+2)+np.sin(fz*4.1+fx)+R.normal(size=n)*.9; ok=clump>np.where(w<.55,-.1,.9); fx,fz=fx[ok],fz[ok]; y=underfoot.height(g,np.stack([fx,fz],1)); m=y>-3; m2=m.sum(); LEAF.append(np.column_stack([fx[m],y[m]+.012,fz[m],norm(np.array([0,1.,0])+R.normal(size=(m2,3))*.28),R.uniform(.018,.034,m2),R.random(m2)*6.28,np.full(m2,4)])); print('fallen leaves',m2)
L=np.concatenate(LEAF); k=L[:,8].astype(int); col=np.zeros((len(L),3)); g3=np.array([.3,.6,.1])
pt=palette(6,(960,40,1300,300),len(L)); base={0:(.052,.094,.028),1:(.045,.088,.026),2:(.42,.10,.16),3:(.036,.056,.022),4:(.210,.100,.040)}
for i in range(5): m=k==i; l=pt[m]@g3; hue=pt[m]/np.maximum(l[:,None],1e-3); col[m]=np.array(base[i])*np.clip(l,.3,3)[:,None]**.35*np.clip(hue/np.median(hue,0) if m.any() else hue,.6,1.6)**.5
np.savez('leaf.npz',P=L[:,:3].astype(np.float32),N=L[:,3:6].astype(np.float32),S=L[:,6].astype(np.float32),A=L[:,7].astype(np.float32),K=k.astype(np.uint8),C=col.astype(np.float32)); wd=np.concatenate(WOOD); np.savez('wood.npz',T=wd.astype(np.float32)); print('leaves',np.bincount(k),'branch triangles',len(wd))
