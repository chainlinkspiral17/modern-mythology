"""a hole in the front of a coat, where a sculpted hand lay on it: one even piece laid in under its edge, in the coat's own colour.
spec front=dict(at=(x,y),r=how wide to look (in tall/1.9), edge=[(x,y),(x,y)] the coat's own front edge drawn on, button=(x,y))"""
import numpy as np, cv2
from scipy.spatial import cKDTree
from scipy.interpolate import RBFInterpolator
from flank import weld, open_edges
from scipy.ndimage import gaussian_filter1d as gs
def go(b,V,F,sp_,lab,say=print):
    """sp_ top=True: the same seen from above (at = x and how far back)"""
    if sp_.get('top'):
        T=np.array([[1,0,0],[0,0,1],[0,-1,0]],float); V2=V.copy(); V2[:,:3]=V[:,:3]@T; V2[:,3:6]=V[:,3:6]@T; _,_,x=go(b,V2,F,{**sp_,'top':False,'deep':(1.48*b.tall/1.9,9)},lab,say)
        if x: x['P']=x['P']@T.T; x['N']=x['N']@T.T
        return V,F,x
    lo_z,hi_z=sp_.get('deep',(0,9)); k=b.tall/1.9; c=np.array(sp_['at'])*k; r=sp_['r']*k; P,N=V[:,:3],V[:,3:6]; ky=weld(P); G=ky[F]; rep=np.zeros(ky.max()+1,int); rep[ky]=np.arange(len(P)); E=rep[open_edges(G)]; q=P[E].mean(1); m=(np.linalg.norm(q[:,:2]-c,axis=1)<r)&(q[:,2]>lo_z); rim=P[np.unique(E[m])]
    if len(rim)<8: say('no hole in the front'); return V,F,None
    a=np.arctan2(rim[:,1]-c[1],rim[:,0]-c[0]); d=np.linalg.norm(rim[:,:2]-c,axis=1); bins=np.linspace(-np.pi,np.pi,49); R=np.array([d[(a>=x)&(a<y)].max() if ((a>=x)&(a<y)).any() else np.nan for x,y in zip(bins[:-1],bins[1:])]); j=np.arange(48); ok=~np.isnan(R); R=np.interp(j,j[ok],R[ok],period=48); R=np.max([np.roll(R,s) for s in(-1,0,1)],0)+.014*k
    st=.004*k; x=np.arange(c[0]-R.max(),c[0]+R.max()+st,st); y=np.arange(c[1]-R.max(),c[1]+R.max()+st,st); X,Y=np.meshgrid(x,y,indexing='ij'); H=np.c_[X.ravel(),Y.ravel()]; ph=np.arctan2(H[:,1]-c[1],H[:,0]-c[0]); keep=np.linalg.norm(H-c,axis=1)<np.interp(ph,(bins[:-1]+bins[1:])/2,R,period=2*np.pi)
    used=np.zeros(len(P),bool); used[F.ravel()]=True; h=P[:,:2]-c; dd=np.linalg.norm(h,axis=1); phi=np.arctan2(h[:,1],h[:,0]); rr=np.interp(phi,(bins[:-1]+bins[1:])/2,R,period=2*np.pi); arm=V[:,8:][:,[i for i,n in enumerate(b.g.names) if n.startswith(('arm_','fore','hand','twist','wri','fi'))]].sum(1)
    s=used&(P[:,2]>lo_z)&(N[:,2]>.35)&(arm<sp_.get('arm',.1))&(dd<rr+.045*k)&(dd>rr*.45); i=np.where(s)[0]; i=i[np.linalg.norm(lab[np.minimum(i,len(lab)-1)]-np.array(sp_['like'],float),axis=1)<20] if sp_.get('like') else i; cell=np.unique(np.round(P[i,:2]/(.008*k)).astype(int),axis=0,return_inverse=True)[1].ravel(); top=np.full(cell.max()+1,-9.); np.maximum.at(top,cell,P[i,2]); i=i[P[i,2]>top[cell]-.003*k]; i=i[np.unique(np.round(P[i]/(.005*k)).astype(int),axis=0,return_index=True)[1]]
    med=np.array([np.median(P[i[q_],2]) for q_ in cKDTree(P[i,:2]).query_ball_point(P[i,:2],.022*k)]); i=i[np.abs(P[i,2]-med)<.008*k]; say('front led by',len(i),'points')
    Z=RBFInterpolator(P[i,:2]/k,P[i,2],kernel='thin_plate_spline',smoothing=3e-4)(H/k)-.0022*k; A=np.c_[H,Z]; W=np.clip(RBFInterpolator(P[i]/k,V[i,8:],kernel='linear',neighbors=40,smoothing=1e-3)(A/k),0,None); W/=W.sum(1,keepdims=True)
    idx=-np.ones(len(H),int); idx[keep]=np.arange(keep.sum()); g=idx.reshape(X.shape); q=np.stack([g[:-1,:-1],g[1:,:-1],g[1:,1:],g[:-1,1:]],-1).reshape(-1,4); q=q[(q>=0).all(1)]; f=np.r_[q[:,[0,1,2]],q[:,[0,2,3]]]; A,W=A[keep],W[keep]; M=np.zeros_like(A); nr=np.cross(A[f[:,1]]-A[f[:,0]],A[f[:,2]]-A[f[:,0]])
    if nr[:,2].sum()<0: f=f[:,::-1]; nr=-nr
    [np.add.at(M,f[:,t],nr) for t in range(3)]; M/=np.maximum(np.linalg.norm(M,axis=1,keepdims=True),1e-12)
    # what of the old hand still sits round the hole goes: bits of skin colour
    o=i[i<len(lab)]; cl=np.median(lab[o],0); col=np.median(b.col[o[np.linalg.norm(lab[o]-cl,axis=1)<10]],0); px=.0005*k; h_,w_=int((y[-1]-y[0])/px)+2,int((x[-1]-x[0])/px)+2; rng=np.random.default_rng(3); im=np.ones((h_,w_,3),'f')*col.astype('f'); im*=1+cv2.GaussianBlur(rng.normal(0,.13,(h_,w_)).astype('f'),(0,0),1.3)[...,None]
    to=lambda p:(int((p[0]*k-x[0])/px),int((p[1]*k-y[0])/px))
    if sp_.get('edge'):
        e=np.array([to(p) for p in sp_['edge']]); cv2.polylines(im,[e],False,(col*.35).tolist(),5,cv2.LINE_AA); cv2.polylines(im,[e+[6,0]],False,(col*1.5).tolist(),2,cv2.LINE_AA)
    if sp_.get('button'):
        p=to(sp_['button']); cv2.circle(im,p,int(.0085*k/px),(col*.45).tolist(),-1,cv2.LINE_AA); cv2.circle(im,p,int(.0075*k/px),(col*1.6).tolist(),2,cv2.LINE_AA); [cv2.circle(im,(p[0]+u,p[1]+v),2,(col*.2).tolist(),-1) for u in(-4,4) for v in(-4,4)]
    say('front shut: %.0f by %.0f mm, colour'%(2e3*R[[0,24]].mean(),2e3*R[[12,36]].mean()),col.round(0)); return V,F,dict(P=A,N=M,W=W,F=f,uv=np.c_[(A[:,1]-y[0])/px,(A[:,0]-x[0])/px],im=np.clip(im,0,255).astype('u1'))
def ribbon(b,V,F,sp_,say=print,lab=None):
    """a strap laid on the coat: path (points), wide, colour (bgr). drop: boxes (lo,hi[,lightness]) whose triangles go first, only those darker than that if it is given"""
    k=b.tall/1.9
    import scipy.sparse as sp,scipy.sparse.csgraph as cg
    for lo,hi in sp_.get('loose',[]):       # whole pieces that lie in a box
        G=weld(V[:,:3])[F]; n_=G.max()+1; lb=cg.connected_components(sp.coo_matrix((np.ones(G.size),(G.ravel(),G[:,[1,2,0]].ravel())),shape=(n_,n_)),False)[1][G[:,0]]; c=V[F][:,:,:3].mean(1)/k; out=~((c>np.array(lo))&(c<np.array(hi))).all(1); m=np.bincount(lb,weights=out)[lb]==0; F=F[~m]; say('loose pieces taken off:',int(m.sum()))
    for lo,hi,*dk in sp_.get('drop',[]):
        c=V[F][:,:,:3].mean(1)/k; m=((c>np.array(lo))&(c<np.array(hi))).all(1)
        if dk: m&=(F<len(lab)).all(1)&(lab[np.minimum(F,len(lab)-1),0].mean(1)<dk[0])
        F=F[~m]; say('strap ends taken off:',int(m.sum()))
    p=np.array(sp_['path'],float)*k; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; n=26; t=np.linspace(0,d[-1],n); c=np.c_[[np.interp(t,d,p[:,i]) for i in range(3)]].T
    arm=V[:,8:][:,[i for i,n_ in enumerate(b.g.names) if n_.startswith(('arm_','fore','hand','twist','wri','fi'))]].sum(1); u=np.zeros(len(V),bool); u[F.ravel()]=True; q=np.where(u&(arm<.1))[0]; tr=cKDTree(V[q,:3]); N=c*[1,0,1]-np.array([0,0,sp_.get('mid',-.06)*k]); N/=np.linalg.norm(N,axis=1,keepdims=True); up=sp_.get('off',.004)*k; h=np.array([((V[q[j],:3]-x)@m).max(initial=0.) for x,m,j in zip(c,N,tr.query_ball_point(c,.018*k))]) if sp_.get('hug',True) else 0; fix=np.clip(np.minimum(np.arange(n),n-1-np.arange(n))/4,0,1); c=c+N*((gs(h,2)+up)*fix)[:,None] if sp_.get('hug',True) else c
    T=np.gradient(c,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); S=np.cross(N,T); S/=np.linalg.norm(S,axis=1,keepdims=True); w=sp_['wide']*k/2; th=.0016*k; pr=[(-w,-th),(-w,th),(w,th),(w,-th),(-w,-th)]; A=[];M=[];uv=[];f=[]; o=0
    for a,e in zip(pr[:-1],pr[1:]):
        nn=S*(e[1]-a[1])*1.-N*(e[0]-a[0]); nn=-nn/np.linalg.norm(nn,axis=1,keepdims=True); nn=np.where(((S*(a[0]+e[0])/2+N*(a[1]+e[1])/2)*nn).sum(1,keepdims=True)<0,-nn,nn); A+=[c+S*a[0]+N*a[1],c+S*e[0]+N*e[1]]; M+=[nn,nn]; uv+=[np.c_[np.linspace(2,250,n),np.full(n,3.)],np.c_[np.linspace(2,250,n),np.full(n,28.)]]; i=np.arange(n-1); g=np.r_[np.c_[i,i+1,i+n],np.c_[i+1,i+n+1,i+n]]
        X=np.vstack(A[-2:]); g=g if (np.cross(X[g[:,1]]-X[g[:,0]],X[g[:,2]]-X[g[:,0]])*nn[g[:,0]%n]).sum()>0 else g[:,::-1]; f.append(g+o); o+=2*n
    A=np.vstack(A); j=tr.query(c,24)[1]; W=np.tile(V[q[j],8:].mean(1),(len(A)//n,1));      # both edges go with the middle, or a bend pulls the strap wide
    W/=W.sum(1,keepdims=True); im=np.ones((256,32,3),'f')*np.array(sp_['colour'],'f'); im*=1+cv2.GaussianBlur(np.random.default_rng(1).normal(0,sp_.get('grain',.2),(256,32)).astype('f'),(0,0),1)[...,None]; im[:,2:4]*=sp_.get('stitch',1.5); im[:,28:30]*=sp_.get('stitch',1.5); say('a strap of',len(A),'points')
    return V,F,dict(P=A,N=np.vstack(M),W=W,F=np.vstack(f),uv=np.vstack(uv),im=np.clip(im,0,255).astype('u1'))
