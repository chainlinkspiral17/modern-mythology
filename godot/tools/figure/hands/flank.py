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
def plug(V,F,keep,most=.30,say=print):
    """small holes in the cloth are shut: a fan of cloth in the colour of their edge. keep(points)->bool: where to look"""
    ky=weld(V[:,:3]); rep=np.zeros(ky.max()+1,int); rep[ky]=np.arange(len(V)); G=ky[F]; G=G[(G[:,0]!=G[:,1])&(G[:,1]!=G[:,2])&(G[:,0]!=G[:,2])]; L=rings(open_edges(G)); nV=[];nF=[];n=len(V);c=0
    for l in L:
        i=rep[np.array(l)]; P=V[i,:3]
        if len(l)<4 or not keep(P).all(): continue
        per=np.linalg.norm(P-np.roll(P,1,0),axis=1).sum()
        if per>most or per<.006: continue
        R=V[i].copy(); R[:,6:8]=V[i[0],6:8]; m=R.mean(0); nr=R[:,3:6].mean(0); m[3:6]=nr/max(np.linalg.norm(nr),1e-9); R=np.vstack([R,m]); R[:,:3]-=m[3:6]*.0006; k=len(l); f=np.c_[np.arange(k),np.full(k,k),(np.arange(k)+1)%k]; nV.append(R); nF.append(f+n); nF.append(f[:,::-1]+n); n+=k+1; c+=1
    say('small holes shut:',c); return (np.vstack([V]+nV),np.vstack([F]+nF)) if nV else (V,F)
def go(b,V,F,side,own,say=print,clear=.032,pit=None,only=None,hole=(0,0,.190),shirt=None,rise=.055):
    g=b.g; x_=1. if side=='_l' else -1.; k=b.tall/1.9
    if only is not None:                        # a trunk is round: the whole work is done as if it were rolled out flat, and rolled up again after
        a=V[:,8:][:,own].sum(1); P=V[:,:3]; q=(a<.3)&(np.abs(P[:,1]-pit[1]+.10*k)<.02*k); zc=float(np.percentile(P[q,2],[2,98]).mean()); cx=.045*k; R0=pit[0]*x_-cx; n0=len(V); old=V.copy()
        def roll(P,N=None):
            dx=P[:,0]*x_-cx; dz=P[:,2]-zc; h=np.hypot(dx,dz); ph=np.arctan2(dz,dx); Q=P.copy(); Q[:,0]=x_*(cx+h); Q[:,2]=zc+ph*R0
            if N is None: return Q
            M=N.copy(); nx=N[:,0]*x_; M[:,0]=x_*(nx*np.cos(ph)+N[:,2]*np.sin(ph)); M[:,2]=-nx*np.sin(ph)+N[:,2]*np.cos(ph); return Q,M
        def unroll(Q,M=None):
            h=Q[:,0]*x_-cx; ph=(Q[:,2]-zc)/R0; P=Q.copy(); P[:,0]=x_*(cx+h*np.cos(ph)); P[:,2]=zc+h*np.sin(ph)
            if M is None: return P
            N=M.copy(); nr=M[:,0]*x_; N[:,0]=x_*(nr*np.cos(ph)-M[:,2]*np.sin(ph)); N[:,2]=nr*np.sin(ph)+M[:,2]*np.cos(ph); return P,N
        V=V.copy(); V[:,:3],V[:,3:6]=roll(V[:,:3],V[:,3:6]); V,F,x=sheet(b,V,F,side,own,say,clear,pit,only,(roll,unroll,lambda x,z:cx+(x-cx)/np.maximum(.35,np.cos((z-zc)/R0))),hole,shirt,rise)
        new=V[n0:].copy(); new[:,:3],new[:,3:6]=unroll(new[:,:3],new[:,3:6]); V=np.vstack([old,new]); x['P'],x['N']=unroll(x['P'],x['N']); return V,F,x
    return sheet(b,V,F,side,own,say,clear,pit,only)
def sheet(b,V,F,side,own,say=print,clear=.032,pit=None,only=None,rolls=None,hole=(0,0,.190),shirt=None,rise=.055):
    g=b.g; x_=1. if side=='_l' else -1.; k=b.tall/1.9
    if pit:                                     # a clean edge all round, cut and not torn
        from fit import cut_plane
        P=V[:,:3]; a=V[:,8:][:,own].sum(1); z0=g.at[g.id['arm'+side]][2]; dz=.13*k
        if only is not None: q=(a>.5)&(P[:,0]*x_>0)&(np.abs(P[:,1]-pit[1]+.05*k)<.03*k); lo_,hi_=np.percentile(P[q,2],[3,97]); lo_-=.022*k; hi_+=.022*k
        if only is not None:
            z0=(lo_+hi_)/2; dz=min(.120*k,(hi_-lo_)/2); z0+=(hole[1]-hole[0])/2*k; dz+=(hole[0]+hole[1])/2*k
            say(side,'the side lies under an arm %.0f mm behind its bone, %.0f mm deep'%(1e3*(g.at[g.id['arm'+side]][2]-z0),2e3*dz))
        t=np.clip((P[:,2]-z0)/(.07*k)+.1,0,1); t=t*t*(3-2*t); xc=pit[0]*x_-(.024-.013*t)*k; xc=rolls[2](xc,P[:,2]) if rolls else xc; fld=np.minimum(np.minimum(P[:,0]*x_-xc,P[:,1]-(pit[1]-hole[2]*k)),np.minimum((pit[1]+.058*k-P[:,1] if rolls is None else pit[1]+.050*k-.060*k*np.clip(np.abs(P[:,2]-z0)/dz-.45,0,1)-P[:,1]),dz-np.abs(P[:,2]-z0))); tr=(a[F]<.5).all(1)&(P[F][:,:,0]*x_>.08*k).all(1); V,F,_=cut_plane(V,F,tr,fld); P=V[:,:3]; t=np.clip((P[:,2]-z0)/(.07*k)+.1,0,1); t=t*t*(3-2*t); xc=pit[0]*x_-(.024-.013*t)*k; xc=rolls[2](xc,P[:,2]) if rolls else xc; fl2=np.minimum(np.minimum(P[:,0]*x_-xc,P[:,1]-(pit[1]-hole[2]*k)),np.minimum((pit[1]+.058*k-P[:,1] if rolls is None else pit[1]+.050*k-.060*k*np.clip(np.abs(P[:,2]-z0)/dz-.45,0,1)-P[:,1]),dz-np.abs(P[:,2]-z0)))
    P=V[:,:3]; W=V[:,8:]; a=W[:,own].sum(1)
    ky=weld(P); G=ky[F]; E=open_edges(G); rep=np.zeros(ky.max()+1,int); rep[ky]=np.arange(len(P)); Q=P[rep]
    sh=g.at[g.id['arm'+side]]; el=g.at[g.id['fore'+side]]; r=Q[E].mean(1); m=(r[:,0]*x_>.10*k)&(r[:,1]<sh[1])&(r[:,1]>el[1]-.02)&(np.abs(r[:,2]-sh[2])<.14*k)
    if m.sum()<20 and not pit: say(side,'nothing was closed under this arm'); return V,F,None
    lo,hi=np.percentile(r[m,1],[1,99]) if not pit else (pit[1]-.175*k,pit[1]+.008*k); say(side,'closed from %.3f to %.3f'%(lo,hi))
    sl=(a>.5)&(P[:,1]<hi+.01)&(P[:,0]*x_>0); used=np.zeros(len(P),bool); used[F.ravel()]=True; c=P[F].mean(1); d=cKDTree(P[sl&used]).query(c)[0]
    trunk=(a[F]<.5).all(1)&(c[:,0]*x_>0); gone=trunk&(c[:,1]>lo-.03*k)&(c[:,1]<hi+.004)&(d<clear*k)&(pit is None)

    F2=F[~gone]; G2=ky[F2]
    n=ky.max()+1; lb=cg.connected_components(sp.coo_matrix((np.ones(G2.size),(G2.ravel(),G2[:,[1,2,0]].ravel())),shape=(n,n)),False)[1]; big=np.bincount(lb[G2[:,0]],minlength=lb.max()+1); main=big.argmax(); isl=(lb[G2[:,0]]!=main)&(big[lb[G2[:,0]]]<(1e9 if rolls is None else 500))&(np.linalg.norm(c[~gone]-np.array([x_*.17*k,(lo+hi)/2,sh[2]]),axis=1)<.14*k)&(a[F2]<.5).all(1); F2=F2[~isl]; G2=ky[F2]; say(side,'taken out',int(gone.sum()),'and loose',int(isl.sum()))
    was=set(map(tuple,np.sort(E,1).tolist())); E2=open_edges(G2); E2=E2[[tuple(sorted(e)) not in was for e in E2.tolist()]]; ends=np.unique(E2); ar=np.zeros(len(rep)); ar[ky]=a; T=ends[ar[ends]>.12]; B=ends[ar[ends]<=.12]
    if pit: E2=open_edges(G2); E2=E2[(np.abs(fl2[rep[E2]])<3e-4).all(1)]; ends=np.unique(E2); T=ends[Q[ends][:,1]>pit[1]+(.052 if rolls is None else .035)*k]; T=T if len(T)>8 or rolls is None else ends[Q[ends][:,1]>np.percentile(Q[ends][:,1],82)]; say(side,'cut edge',len(ends),'points, along its top',len(T))
    # ── how the coat lies round the hole, as a height over the side view ──
    u2=np.zeros(len(P),bool); u2[F2.ravel()]=True; rim=Q[ends]; hull=ConvexHull(rim[:,1:]); out=hull.equations; dist=lambda yz:(yz@out[:,:2].T+out[:,2]).max(1)
    N=V[:,3:6]; cloth=u2&(a<.12)&(P[:,0]*x_>.06*k)&(P[:,1]<(pit[1]+.075*k if pit else hi+.01))&(dist(P[:,1:])<.035*k)&(N[:,0]*x_>.15); q=np.where(cloth)[0]
    if rolls is not None and len(q)>50:        # only the outermost of it: a lining and old rags lie deeper
        cell=np.unique(np.round(P[q][:,1:]/(.012*k)).astype(int),axis=0,return_inverse=True)[1].ravel(); hx=P[q,0]*x_; top_x=np.full(cell.max()+1,-9.); np.maximum.at(top_x,cell,hx); tc=cKDTree(np.array([P[q][cell==i][:,1:].mean(0) for i in range(cell.max()+1)])); med=np.array([np.median(top_x[j]) for j in tc.query_ball_point(tc.data,.03*k)]); ok_=(hx>top_x[cell]-.006*k)&(np.abs(hx-med[cell])<.022*k); say(side,'led by the outer cloth only: %d of %d'%(ok_.sum(),len(q))); q=q[ok_]
    rng=np.random.default_rng(0); q=q[np.unique(np.round(P[q]/(.004*k)).astype(int),axis=0,return_index=True)[1]]; q=q if len(q)<900 else rng.choice(q,900,False); top=rep[T]; top=top[np.argsort(P[top,2])][::max(1,len(top)//60)]
    S=np.r_[q,top]; Wt=W[top].copy(); at=Wt[:,own].sum(1); most=.18 if pit else .42; hi_a=at>most; z_=np.where(hi_a)[0]; Wt[np.ix_(z_,own)]*=(most/at[z_])[:,None]; Wt[z_,g.id['chest']]+=1-Wt[z_].sum(1)      # the piece belongs to the trunk, all but its upper edge
    X=RBFInterpolator(P[S][:,1:]/k,P[S,0],kernel='thin_plate_spline',smoothing=2e-6)
    if rolls is not None:                       # where the coat itself has a notch beside the cut the piece goes on under it
        tt=F2[(P[F2][:,:,0]*x_>.05*k).all(1)&(a[F2]<.5).all(1)]; cc_=P[tt].mean(1); nr_=dist(cc_[:,1:])<.05*k; tt,cc_=tt[nr_],cc_[nr_]; q2=np.linalg.norm(cc_[:,None,1:]-P[q][None,:,1:],axis=2).argmin(1); tt=tt[cc_[:,0]*x_>P[q][q2,0]*x_-.010*k]; nq=np.maximum(1,(np.linalg.norm(np.cross(P[tt[:,1]]-P[tt[:,0]],P[tt[:,2]]-P[tt[:,0]]),axis=1)/2/(.003*k)**2).astype(int)).clip(1,400); rr=np.repeat(np.arange(len(tt)),nq); uu=rng.random((len(rr),2)); zz=uu.sum(1)>1; uu[zz]=1-uu[zz]; yzs=(P[tt[rr,0]]+(P[tt[rr,1]]-P[tt[rr,0]])*uu[:,:1]+(P[tt[rr,2]]-P[tt[rr,0]])*uu[:,1:])[:,1:]; cover=lambda H,t_=cKDTree(yzs):t_.query(H)[0]
    else: cover=lambda H:np.zeros(len(H))
    st=.005*k; lo_,hi_=rim[:,1:].min(0)-.030*k,rim[:,1:].max(0)+.030*k; y,z=np.arange(lo_[0],hi_[0],st),np.arange(lo_[1],hi_[1],st); Y,Z=np.meshgrid(y,z,indexing='ij'); tz=np.argsort(P[top,2]); cap=np.interp(Z,P[top,2][tz],P[top,1][tz]); H=np.c_[Y.ravel(),Z.ravel()]; keep=(dist(H)<(.018 if rolls is not None else .034 if pit else .018)*k); keep|=(rolls is not None)&(dist(H)<.034*k)&(cover(H)>.0055*k)&((rolls is not None)|(Y.ravel()<cap.ravel()+.045*k+st)); keep&=(rolls is None)|(Y.ravel()<pit[1]+.070*k-.060*k*np.clip(np.abs(Z.ravel()-z0)/dz-.45,0,1))
    Xh=X(H/k)
    if rolls is not None:                       # a side is round: between its front and its back edge it never sinks in
        zf,zb=z0+dz+.016*k,z0-dz-.016*k; yy_=np.linspace(H[:,0].min(),H[:,0].max(),60); so=np.r_[P[S][:,1:]]; ev=lambda z_:(lambda d,j:np.sort(P[S][j,0]*x_,1)[:,-3:].mean(1))(*cKDTree(so).query(np.c_[yy_,np.full(60,z_)],10)); f_,b_=ev(zf),ev(zb); from scipy.ndimage import gaussian_filter1d as gs; f_,b_=gs(f_,3),gs(b_,3); u_=np.clip((H[:,1]-zb)/(zf-zb),0,1); low_=np.interp(H[:,0],yy_,b_)*(1-u_)+np.interp(H[:,0],yy_,f_)*u_-.004*k*np.ones(len(H)); inn=1.; low_=low_-.004*k*np.clip(1-np.minimum(H[:,1]-zb,zf-H[:,1])/(.010*k),0,1); sunk=np.maximum(0,low_-Xh*x_)*inn; say(side,'sunk in, brought out: %.0f mm at most'%(1e3*sunk[keep].max())); Xh=Xh+x_*sunk
    A=np.c_[Xh,H]; idx=-np.ones(len(H),int); idx[keep]=np.arange(keep.sum())
    if pit: lim=pit[0]*x_-.0035*k+np.maximum(0,H[:,0]-pit[1])*.205+np.maximum(0,pit[1]-.025*k-H[:,0])*.22; lim=rolls[2](lim,H[:,1]) if rolls else lim; far_=np.clip((np.abs(H[:,1]-z0)/dz-.55)/.35,0,1); lim=lim+.06*k*far_**2*(H[:,0]<pit[1]+.01*k); over=(A[:,0]*x_-lim)[keep]; say(side,'pressed in under the arm: %.0f mm at most'%(1e3*over.max())); A[:,0]=x_*np.minimum(A[:,0]*x_,lim)      # it stays inside the armhole
    m=idx.reshape(Y.shape); c4=np.stack([m[:-1,:-1],m[1:,:-1],m[1:,1:],m[:-1,1:]],-1).reshape(-1,4); c4=c4[(c4>=0).all(1)]; f=np.r_[c4[:,[0,1,2]],c4[:,[0,2,3]]]; A=A[keep]; has,f=np.unique(f,return_inverse=True); f=f.reshape(-1,3); A=A[has]
    if rolls is not None:                       # old cloth that stands off from the side as it is now was the rag between arm and trunk
        cc=P[F2].mean(1); nz_=np.where((a[F2]<.5).all(1)&(cc[:,0]*x_>.07*k)&(cc[:,1]>pit[1]-(hole[2]+.025)*k)&(cc[:,1]<pit[1]+.015*k)&(np.abs(cc[:,2]-z0)<dz+.055*k))[0]; off_=cc[nz_,0]*x_-X(cc[nz_][:,1:]/k)*x_; out_=dist(cc[nz_][:,1:]); rag=nz_[(off_>.012*k)&(out_<.028*k)]; rag=rag if len(rag)<150 else nz_[(off_>.030*k)&(out_<.004*k)]; say(side,'old rags beside the trunk taken off:',len(rag)); F2=np.delete(F2,rag,0)
    nr=np.cross(A[f[:,1]]-A[f[:,0]],A[f[:,2]]-A[f[:,0]]); 
    if (nr[:,0]*x_).sum()<0: f=f[:,::-1]; nr=-nr
    M=np.zeros_like(A); [np.add.at(M,f[:,i],nr) for i in range(3)]; M/=np.maximum(np.linalg.norm(M,axis=1,keepdims=True),1e-12)
    dn=dist(A[:,1:]); A=A-M*(.0008*k+(.0012 if rolls is None else .0035)*k*np.clip(dn/(.012*k),0,1))[:,None]      # a hair under the coat's own edge
    if pit: near=cKDTree(np.r_[P[u2],P[F2].mean(1)]).query(A)[0]; A=A-M*(.0026*k*np.clip(1-(near-.003*k)/(.006*k),0,1))[:,None]
    w=np.clip(RBFInterpolator(P[S]/k,np.r_[W[q],Wt],kernel='linear',neighbors=40,smoothing=1e-3)(A/k),0,None); w/=w.sum(1,keepdims=True)
    # ── its cloth: the same coat a hand's breadth lower, painted on a picture of its own, stripe over stripe ──
    fc=P[F2].mean(1); fa=a[F2].max(1); n_=N[F2].mean(1); band=(fa<.05)&(fc[:,1]>lo-.17*k)&(fc[:,1]<lo-.015*k)&(fc[:,0]*x_>.08*k)&(n_[:,0]*x_>.35); say(side,'new piece',len(A),'points, led by',int(band.sum()),'bits of coat'); l0,l1=A[:,1:].min(0),A[:,1:].max(0); px=.0006*k; h,w_=(np.ceil((l1-l0)/px)).astype(int)+2
    yy,xx=np.mgrid[0:h,0:w_]; y_=l0[0]+yy*px; z_=l0[1]+xx*px; top_=lo-.030*k; deep=.065*k; t=np.abs(np.mod((y_-top_)/deep,2)-1); src_y=top_-deep*(1-t); im=None
    if rolls is None: im=look_up(b,F2[band],np.c_[src_y.ravel(),z_.ravel()],x_,only).reshape(h,w_,3)
    else:
        import sleeve; from scipy.interpolate import griddata
        pts=np.c_[y_.ravel(),z_.ravel()]; gx=griddata(A[:,1:],A[:,0],pts); bad_=np.isnan(gx); gx[bad_]=A[cKDTree(A[:,1:]).query(pts[bad_])[1],0]; Q_=rolls[1](np.c_[gx,pts] if len(hole)<4 else np.c_[X(np.c_[src_y.ravel(),z_.ravel()]/k),src_y.ravel(),z_.ravel()]); nn=cKDTree(A[:,1:]).query(pts)[1]; N_=rolls[1](A[nn],M[nn])[1]; c_=np.atleast_2d(np.array(only,float))
        ok=(F2.max(1)<len(b.P))&(a[F2]<.3).all(1); ok&=(np.abs(P[F2[:,0],1]-pit[1]+.08*k)<.22*k); fine=lambda L,X=None,t=17:np.min([np.linalg.norm(L-o,axis=1) for o in c_],0)<t
        im,far=sleeve.paint_from(b,Q_,N_,F2[ok],fine,h,w_,px); im=np.clip(im,0,255).astype('u1'); say(side,'side painted from the cloth round it, %.0f %% filled in between'%(100*far.mean()))
    if shirt is not None and im is not None:    # a waistcoat: above its armhole's edge, one clean curve, the side is shirt
        ed=pit[1]-.030*k+rise*k*np.clip(np.abs((z_-z0)/dz),0,1.3)**2.2; im=im.astype('f'); up=np.clip((y_-ed)/(.0012*k)+.5,0,1)[...,None]; sh_=np.array(shirt,'f')*(.80+.20*np.clip((y_-ed)/(.03*k),0,1))[...,None]; hem_=np.exp(-((y_-ed+.004*k)/(.0016*k))**2)[...,None]*(1-up)*.25; im=np.clip(im*(1-up)*(1+hem_*2)+sh_*up,0,255).astype('u1'); say(side,'shirt above the armhole')
    if pit: V,F2=skirt(V,F2,np.abs(fl2)<3e-4)
    return V,F2,dict(P=A,N=M,W=w,F=f,uv=(A[:,1:]-l0)/px,im=im)
def look_up(b,F,yz,x_,only=None):
    """the coat's colour at a height and a depth, from its side"""
    import tidy; g=b.g; I=tidy.picture(g,g.J['materials'][b.q['material']]['pbrMetallicRoughness']['baseColorTexture']['index'])[1]; h,w=I.shape[:2]; uv=np.mod(b.U,1.0)*[w,h]; F=F[F.max(1)<len(b.P)]; a,c,e=uv[F[:,0]],uv[F[:,1]],uv[F[:,2]]; ok=(np.abs(a-c)<w/8).all(1)&(np.abs(a-e)<w/8).all(1); F,a,c,e=F[ok],a[ok],c[ok],e[ok]; A,B,C=[b.P[F[:,i]] for i in range(3)]; ar=np.linalg.norm(np.cross(B-A,C-A),axis=1); n=np.clip((ar/ar.sum()*400000).astype(int),1,4000); r=np.repeat(np.arange(len(F)),n); q=np.random.default_rng(1).random((len(r),2)); m=q.sum(1)>1; q[m]=1-q[m]; s,t=q[:,:1],q[:,1:]
    X=A[r]+(B-A)[r]*s+(C-A)[r]*t; U=a[r]+(c-a)[r]*s+(e-a)[r]*t
    if only is not None:                        # only what has this cloth's colour (Lab)
        import cv2; q=np.mod(U.astype(int),[w,h]); L=cv2.cvtColor((I[q[:,1],q[:,0]].astype('f')/255).reshape(-1,1,3),cv2.COLOR_BGR2LAB)[:,0]; d=np.min([np.linalg.norm(L-np.array(o,float),axis=1) for o in np.atleast_2d(np.array(only,float))],0); k=d<13; k=k if k.sum()>800 else d<max(13,np.percentile(d,6)); X,U=X[k],U[k]
    _,i=cKDTree(X[:,1:]).query(yz); u=np.mod(U[i].astype(int),[w,h]); return I[u[:,1],u[:,0]]
if __name__=='__main__':
    from fit import *
    b=Body(WORK+'/src/quentin_paul_live.glb'); V=np.hstack([b.P,b.N,b.U,b.W]); F=b.F
    for side in('_r','_l'): V,F,x=go(b,V,F,side,sb.arm_bones(b.g,side))
