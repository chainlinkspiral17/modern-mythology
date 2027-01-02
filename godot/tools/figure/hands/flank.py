"""the coat's side under the arm, made anew: what an earlier step closed there ends in rags that show when the elbow goes out.
Everything of the trunk that lies close under the sleeve is taken out and one even piece is laid across, led by the coat around it."""
import numpy as np, scipy.sparse as sp, scipy.sparse.csgraph as cg
from scipy.spatial import cKDTree, Delaunay
from scipy.interpolate import RBFInterpolator
from scipy.spatial import ConvexHull
from where import *; import sys
import solid_body as sb
def weld(P,e=2e-4): return np.unique(np.round(P/e).astype(int),axis=0,return_inverse=True)[1].ravel()
def open_edges(G):
    E=np.concatenate([G[:,[0,1]],G[:,[1,2]],G[:,[2,0]]]); k=np.sort(E,1); u,i,c=np.unique(k,axis=0,return_inverse=True,return_counts=True); return E[c[i.ravel()]==1]
def rings(E):
    nx={}; 
    for a,b in E: nx.setdefault(a,[]).append(b)
    out=[]
    while nx:
        x=next(iter(nx)); L=[x]
        while L[-1] in nx:
            y=nx[L[-1]].pop()
            if not nx[L[-1]]: del nx[L[-1]]
            if y==x: out.append(L); break
            if y in L: i=L.index(y); out.append(L[i:]); L=L[:i+1]; continue
            L.append(y)
    return sorted(out,key=len,reverse=True)
def skirt(V,F,near,deep=.011):
    """a cut edge gets a lip turned inward, so that no light comes between it and what lies under it. near: points on the cut"""
    ky=weld(V[:,:3]); rep=np.zeros(ky.max()+1,int); rep[ky]=np.arange(len(V)); E=open_edges(ky[F]); E=E[near[rep[E]].all(1)]; i=np.unique(E); new=V[rep[i]].copy(); N=np.zeros((ky.max()+1,3)); [np.add.at(N,ky,V[:,3:6])]; N=N[i]; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); new[:,:3]-=N*deep; at=np.full(ky.max()+1,-1); at[i]=np.arange(len(i))+len(V); a,b=E[:,0],E[:,1]; q=np.r_[np.c_[rep[a],rep[b],at[b]],np.c_[rep[a],at[b],at[a]]]; return np.vstack([V,new]),np.r_[F,q,q[:,::-1]]
def go(b,V,F,side,own,say=print,clear=.032,pit=None):
    g=b.g; x_=1. if side=='_l' else -1.; k=b.tall/1.9
    if pit:                                     # a clean edge all round, cut and not torn
        from fit import cut_plane
        z0=g.at[g.id['arm'+side]][2]; P=V[:,:3]; a=V[:,8:][:,own].sum(1); t=np.clip((P[:,2]-z0)/(.07*k)+.1,0,1); t=t*t*(3-2*t); xc=pit[0]*x_-(.024-.013*t)*k; fld=np.minimum(np.minimum(P[:,0]*x_-xc,P[:,1]-(pit[1]-.190*k)),np.minimum(pit[1]+.058*k-P[:,1],.13*k-np.abs(P[:,2]-z0))); tr=(a[F]<.5).all(1)&(P[F][:,:,0]*x_>.08*k).all(1); V,F,_=cut_plane(V,F,tr,fld); P=V[:,:3]; fl2=np.minimum(np.minimum(P[:,0]*x_-pit[0]*x_+(.024-.013*((lambda t:t*t*(3-2*t))(np.clip((P[:,2]-z0)/(.07*k)+.1,0,1))))*k,P[:,1]-(pit[1]-.190*k)),np.minimum(pit[1]+.058*k-P[:,1],.13*k-np.abs(P[:,2]-z0)))
    P=V[:,:3]; W=V[:,8:]; a=W[:,own].sum(1)
    ky=weld(P); G=ky[F]; E=open_edges(G); rep=np.zeros(ky.max()+1,int); rep[ky]=np.arange(len(P)); Q=P[rep]
    sh=g.at[g.id['arm'+side]]; el=g.at[g.id['fore'+side]]; r=Q[E].mean(1); m=(r[:,0]*x_>.10*k)&(r[:,1]<sh[1])&(r[:,1]>el[1]-.02)&(np.abs(r[:,2]-sh[2])<.14*k)
    if m.sum()<20 and not pit: say(side,'nothing was closed under this arm'); return V,F,None
    lo,hi=np.percentile(r[m,1],[1,99]) if not pit else (pit[1]-.175*k,pit[1]+.008*k); say(side,'closed from %.3f to %.3f'%(lo,hi))
    sl=(a>.5)&(P[:,1]<hi+.01)&(P[:,0]*x_>0); used=np.zeros(len(P),bool); used[F.ravel()]=True; c=P[F].mean(1); d=cKDTree(P[sl&used]).query(c)[0]
    trunk=(a[F]<.5).all(1)&(c[:,0]*x_>0); gone=trunk&(c[:,1]>lo-.03*k)&(c[:,1]<hi+.004)&(d<clear*k)&(pit is None)

    F2=F[~gone]; G2=ky[F2]
    n=ky.max()+1; lb=cg.connected_components(sp.coo_matrix((np.ones(G2.size),(G2.ravel(),G2[:,[1,2,0]].ravel())),shape=(n,n)),False)[1]; big=np.bincount(lb[G2[:,0]],minlength=lb.max()+1); main=big.argmax(); isl=(lb[G2[:,0]]!=main)&(np.linalg.norm(c[~gone]-np.array([x_*.17*k,(lo+hi)/2,sh[2]]),axis=1)<.14*k)&(a[F2]<.5).all(1); F2=F2[~isl]; G2=ky[F2]; say(side,'taken out',int(gone.sum()),'and loose',int(isl.sum()))
    was=set(map(tuple,np.sort(E,1).tolist())); E2=open_edges(G2); E2=E2[[tuple(sorted(e)) not in was for e in E2.tolist()]]; ends=np.unique(E2); ar=np.zeros(len(rep)); ar[ky]=a; T=ends[ar[ends]>.12]; B=ends[ar[ends]<=.12]
    if pit: E2=open_edges(G2); E2=E2[(np.abs(fl2[rep[E2]])<3e-4).all(1)]; ends=np.unique(E2); T=ends[Q[ends][:,1]>pit[1]+.052*k]; say(side,'cut edge',len(ends),'points, along its top',len(T))
    # ── how the coat lies round the hole, as a height over the side view ──
    u2=np.zeros(len(P),bool); u2[F2.ravel()]=True; rim=Q[ends]; hull=ConvexHull(rim[:,1:]); out=hull.equations; dist=lambda yz:(yz@out[:,:2].T+out[:,2]).max(1)
    N=V[:,3:6]; cloth=u2&(a<.12)&(P[:,0]*x_>.06*k)&(P[:,1]<(pit[1]+.075*k if pit else hi+.01))&(dist(P[:,1:])<.035*k)&(N[:,0]*x_>.15); q=np.where(cloth)[0]; rng=np.random.default_rng(0); q=q[np.unique(np.round(P[q]/(.004*k)).astype(int),axis=0,return_index=True)[1]]; q=q if len(q)<900 else rng.choice(q,900,False); top=rep[T]; top=top[np.argsort(P[top,2])][::max(1,len(top)//60)]
    S=np.r_[q,top]; Wt=W[top].copy(); at=Wt[:,own].sum(1); most=.18 if pit else .42; hi_a=at>most; z_=np.where(hi_a)[0]; Wt[np.ix_(z_,own)]*=(most/at[z_])[:,None]; Wt[z_,g.id['chest']]+=1-Wt[z_].sum(1)      # the piece belongs to the trunk, all but its upper edge
    X=RBFInterpolator(P[S][:,1:]/k,P[S,0],kernel='thin_plate_spline',smoothing=2e-6)
    st=.005*k; lo_,hi_=rim[:,1:].min(0)-.030*k,rim[:,1:].max(0)+.030*k; y,z=np.arange(lo_[0],hi_[0],st),np.arange(lo_[1],hi_[1],st); Y,Z=np.meshgrid(y,z,indexing='ij'); tz=np.argsort(P[top,2]); cap=np.interp(Z,P[top,2][tz],P[top,1][tz]); H=np.c_[Y.ravel(),Z.ravel()]; keep=(dist(H)<(.034 if pit else .018)*k)&(Y.ravel()<cap.ravel()+.045*k+st)
    A=np.c_[X(H/k),H]
    if pit: lim=pit[0]*x_-.0035*k+np.maximum(0,H[:,0]-pit[1])*.205; A[:,0]=x_*np.minimum(A[:,0]*x_,lim)      # it stays inside the armhole
    idx=-np.ones(len(H),int); idx[keep]=np.arange(keep.sum()); m=idx.reshape(Y.shape); c4=np.stack([m[:-1,:-1],m[1:,:-1],m[1:,1:],m[:-1,1:]],-1).reshape(-1,4); c4=c4[(c4>=0).all(1)]; f=np.r_[c4[:,[0,1,2]],c4[:,[0,2,3]]]; A=A[keep]; has,f=np.unique(f,return_inverse=True); f=f.reshape(-1,3); A=A[has]
    nr=np.cross(A[f[:,1]]-A[f[:,0]],A[f[:,2]]-A[f[:,0]]); 
    if (nr[:,0]*x_).sum()<0: f=f[:,::-1]; nr=-nr
    M=np.zeros_like(A); [np.add.at(M,f[:,i],nr) for i in range(3)]; M/=np.maximum(np.linalg.norm(M,axis=1,keepdims=True),1e-12)
    dn=dist(A[:,1:]); A=A-M*(.0008*k+.0012*k*np.clip(dn/(.010*k),0,1))[:,None]      # a hair under the coat's own edge
    if pit: near=cKDTree(np.r_[P[u2],P[F2].mean(1)]).query(A)[0]; A=A-M*(.0026*k*np.clip(1-(near-.003*k)/(.006*k),0,1))[:,None]
    w=np.clip(RBFInterpolator(P[S]/k,np.r_[W[q],Wt],kernel='linear',neighbors=40,smoothing=1e-3)(A/k),0,None); w/=w.sum(1,keepdims=True)
    # ── its cloth: the same coat a hand's breadth lower, painted on a picture of its own, stripe over stripe ──
    fc=P[F2].mean(1); fa=a[F2].max(1); n_=N[F2].mean(1); band=(fa<.05)&(fc[:,1]>lo-.17*k)&(fc[:,1]<lo-.015*k)&(fc[:,0]*x_>.08*k)&(n_[:,0]*x_>.35); say(side,'new piece',len(A),'points, led by',int(band.sum()),'bits of coat'); l0,l1=A[:,1:].min(0),A[:,1:].max(0); px=.0006*k; h,w_=(np.ceil((l1-l0)/px)).astype(int)+2
    yy,xx=np.mgrid[0:h,0:w_]; y_=l0[0]+yy*px; z_=l0[1]+xx*px; top_=lo-.030*k; deep=.065*k; t=np.abs(np.mod((y_-top_)/deep,2)-1); src_y=top_-deep*(1-t); im=look_up(b,F2[band],np.c_[src_y.ravel(),z_.ravel()],x_).reshape(h,w_,3)
    if pit: V,F2=skirt(V,F2,np.abs(fl2)<3e-4)
    return V,F2,dict(P=A,N=M,W=w,F=f,uv=(A[:,1:]-l0)/px,im=im)
def look_up(b,F,yz,x_):
    """the coat's colour at a height and a depth, from its side"""
    import tidy; g=b.g; I=tidy.picture(g,g.J['materials'][b.q['material']]['pbrMetallicRoughness']['baseColorTexture']['index'])[1]; h,w=I.shape[:2]; uv=np.mod(b.U,1.0)*[w,h]; F=F[F.max(1)<len(b.P)]; a,c,e=uv[F[:,0]],uv[F[:,1]],uv[F[:,2]]; ok=(np.abs(a-c)<w/8).all(1)&(np.abs(a-e)<w/8).all(1); F,a,c,e=F[ok],a[ok],c[ok],e[ok]; A,B,C=[b.P[F[:,i]] for i in range(3)]; ar=np.linalg.norm(np.cross(B-A,C-A),axis=1); n=np.clip((ar/ar.sum()*400000).astype(int),1,4000); r=np.repeat(np.arange(len(F)),n); q=np.random.default_rng(1).random((len(r),2)); m=q.sum(1)>1; q[m]=1-q[m]; s,t=q[:,:1],q[:,1:]
    X=A[r]+(B-A)[r]*s+(C-A)[r]*t; U=a[r]+(c-a)[r]*s+(e-a)[r]*t; _,i=cKDTree(X[:,1:]).query(yz); u=np.mod(U[i].astype(int),[w,h]); return I[u[:,1],u[:,0]]
if __name__=='__main__':
    from fit import *
    b=Body(WORK+'/src/quentin_paul_live.glb'); V=np.hstack([b.P,b.N,b.U,b.W]); F=b.F
    for side in('_r','_l'): V,F,x=go(b,V,F,side,sb.arm_bones(b.g,side))
