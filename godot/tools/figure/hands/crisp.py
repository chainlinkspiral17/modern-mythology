"""the painted edge between skin, shirt and coat round a neck, drawn clean: each spot of the picture goes by what lies round it ON THE BODY,
so a ragged line becomes a line, a smudge goes, and blotches in the skin are evened out"""
import numpy as np, cv2
from scipy.spatial import cKDTree
import tidy
def texels(b,F,w,h,uv):
    """the picture's spots that lie on these triangles, with their place on the body. The rim round a piece of the picture goes along only where no other piece has it"""
    full=np.zeros((h,w),'u1'); q=uv[b.F]; ok=((q.max(1)-q.min(1))<w/4).all(1)
    X_=[];Y_=[];P_=[];D_=[]
    cv2.setNumThreads(0)
    for t in q[ok]: cv2.fillConvexPoly(full,np.floor(t).astype(np.int32),1)
    for f in F:
        q=uv[f]; lo=np.floor(q.min(0)).astype(int)-2; hi=np.ceil(q.max(0)).astype(int)+2
        if (hi-lo).max()>w//4: continue
        X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); p=np.stack([X+.5,Y+.5],-1).reshape(-1,2); M=np.array([q[1]-q[0],q[2]-q[0]]).T; det=abs(np.linalg.det(M))
        if det<1e-6: continue
        st=np.linalg.solve(M,(p-q[0]).T).T; bc=np.c_[1-st.sum(1),st]; L=np.array([np.linalg.norm(q[2]-q[1]),np.linalg.norm(q[2]-q[0]),np.linalg.norm(q[1]-q[0])]); out=(-bc*det/np.maximum(L,1e-9)).max(1)      # how many pixels outside the triangle
        k=out<2.; p=p[k].astype(int); bc=np.clip(bc[k],0,1); bc/=bc.sum(1,keepdims=True); X_.append(p[:,0]%w);Y_.append(p[:,1]%h);P_.append(bc@b.P[f]);D_.append(out[k])
    X,Y,P,D=np.concatenate(X_),np.concatenate(Y_),np.concatenate(P_),np.maximum(np.concatenate(D_),0); k=(D<=.02)|((full[Y,X]==0)); X,Y,P,D=X[k],Y[k],P[k],D[k]; o=np.argsort(D,kind='stable'); X,Y,P=X[o],Y[o],P[o]; _,i=np.unique(Y*w+X,return_index=True); return X[i],Y[i],P[i]
def kind_of(L):
    """shirt 0, skin 1, coat 2, tie 3"""
    ch=np.hypot(L[:,1],L[:,2]); lab=np.full(len(L),-1); lab[(L[:,0]>74)&(ch<11)]=0; lab[(L[:,0]>45)&(ch>=12)&(L[:,2]>5)&(L[:,1]>4)]=1; lab[(L[:,0]<32)&(ch<13)]=2; lab[(L[:,1]>17)&(L[:,0]<46)&(L[:,2]<.62*L[:,1])]=3; return lab
def own_spot(b,F,w,h,uv,say):
    """triangles that borrow their picture from somewhere else on the body: painting there would paint here too. Which of F are they, by how much of them is shared"""
    lo=np.floor(uv[b.F].min(1)).astype(int); hi=np.ceil(uv[b.F].max(1)).astype(int); ok=((hi-lo)<w//4).all(1); first=np.full((h,w),-1,int); sh=np.zeros(len(b.F)); cen=b.P[b.F].mean(1); want=np.zeros(len(b.F),bool); want[F]=True; seen=np.zeros((h,w),bool); inside={}
    def ins(f):
        q=uv[b.F[f]]; X,Y=np.meshgrid(np.arange(lo[f,0],hi[f,0]+1),np.arange(lo[f,1],hi[f,1]+1)); M=np.array([q[1]-q[0],q[2]-q[0]]).T
        if abs(np.linalg.det(M))<1e-6: return np.zeros(0,int),np.zeros(0,int)
        st=np.linalg.solve(M,np.stack([X.ravel()+.5-q[0,0],Y.ravel()+.5-q[0,1]])); k=(st[0]>.02)&(st[1]>.02)&(st.sum(0)<.98); return X.ravel()[k]%w,Y.ravel()[k]%h
    for f in F:
        if ok[f]: inside[f]=ins(f); seen[inside[f][1],inside[f][0]]=True
    near=seen; ii=np.cumsum(np.cumsum(near,0),1); ii=np.pad(ii,((1,0),(1,0))); a=np.clip(lo,0,[w-1,h-1]); c=np.clip(hi+1,1,[w,h]); n=ii[c[:,1],c[:,0]]-ii[a[:,1],c[:,0]]-ii[c[:,1],a[:,0]]+ii[a[:,1],a[:,0]]; owner={}
    for f in np.where(ok&(n>0))[0]:
        x,y=inside[f] if f in inside else ins(f)
        for key in (y*w+x).tolist(): owner.setdefault(key,[]).append(f)
    bad=set()
    for f in F:
        if not ok[f] or f not in inside: bad.add(f); continue
        x,y=inside[f]
        if not len(x): continue
        m=[any(g_!=f and np.linalg.norm(cen[g_]-cen[f])>.012 for g_ in owner[key]) for key in (y*w+x).tolist()]
        if np.mean(m)>.12: bad.add(f)
    say('neck: %d of %d triangles borrow their picture'%(len(bad),len(F))); return np.array(sorted(bad),int)
def neck(b,box,say=print,sig=.0042,even=.88):
    """box: (half width, from, to) in metres at 1.9 m tall"""
    k=b.tall/1.9; g=b.g; mat=g.J['materials'][b.q['material']]; im,I=tidy.picture(g,mat['pbrMetallicRoughness']['baseColorTexture']['index']); h,w=I.shape[:2]; uv=np.mod(b.U,1.0)*[w,h]
    c=b.P[b.F].mean(1)/k; Fi=np.where((np.abs(c[:,0])<box[0])&(c[:,1]>box[1])&(c[:,1]<box[2]))[0]; bad=own_spot(b,Fi,w,h,uv,say); F=b.F[np.setdiff1d(Fi,bad)]; X,Y,P=texels(b,F,w,h,uv); C=I[Y,X].astype('f'); L=cv2.cvtColor((C/255).reshape(-1,1,3),cv2.COLOR_BGR2LAB)[:,0]
    I0=I.copy(); lab=kind_of(L)
    # votes from a coarse set of points that knows what it is
    r=np.random.default_rng(1); s=sig*k; say('neck: %d spots of the picture; shirt %d skin %d coat %d tie %d unsure %d'%(len(X),*[(lab==i).sum() for i in(0,1,2,3,-1)]))
    kn=np.where(lab>=0)[0]; key=np.round(P[kn]/(.0011*k)).astype(int); _,u=np.unique(key,axis=0,return_index=True); kn=kn[u]; T=cKDTree(P[kn]); N=64; d,i=T.query(P,N,distance_upper_bound=3*s); ok=np.isfinite(d); i=np.where(ok,i,0); wt=np.exp(-.5*(d/s)**2)*ok; wt[~ok]=0
    V=np.stack([(wt*(lab[kn][i]==q)).sum(1) for q in range(4)],1); V/=np.maximum(V.sum(1,keepdims=True),1e-9); S=V**7; S/=np.maximum(S.sum(1,keepdims=True),1e-12)
    # each kind's own colour hereabouts, from spots well inside it
    pure=np.array([V[j:j+1].max() for j in range(0)]) if 0 else V.max(1); col=np.zeros((len(X),4,3),'f')
    for q in range(4):
        z=kn[(lab[kn]==q)&(V[kn,q]>.97)]
        if len(z)<30: z=kn[lab[kn]==q]
        if len(z)<30: S[:,q]=0; continue
        t=cKDTree(P[z]); dd,j=t.query(P,40); w_=1/(dd+.004*k)**2; col[:,q]=(C[z][j]*w_[...,None]).sum(1)/w_.sum(1,keepdims=True)
    S/=np.maximum(S.sum(1,keepdims=True),1e-12); new=(S[...,None]*col).sum(1); q=V.argmax(1)
    edge=1-np.clip((V.max(1)-.80)/.17,0,1); wrong=(lab!=q)&(lab>=0); by=np.maximum(edge,np.maximum(wrong*1.,(lab<0)*1.)); by=np.maximum(by,np.where(q==1,even,0)); by=np.maximum(by,np.where(q==0,.5,0))
    fade=np.clip((P[:,1]/k-box[1])/.02,0,1)*np.clip((box[2]-P[:,1]/k)/.02,0,1)*np.clip((box[0]-np.abs(P[:,0]/k))/.015,0,1); by=by*fade; by[V.sum(1)<.5]=0
    I[Y,X]=np.clip(C*(1-by[:,None])+new*by[:,None],0,255); tidy.put_back(g,im,I); say('neck: %d repainted'%(by>.5).sum())
    # and those that borrowed get a spot of their own kind close by, in small pieces so that the line between two kinds stays a line
    nt=mat.get('normalTexture'); flat=np.zeros(len(X),bool); flat[q==1]=True
    if len(bad):
        At=dict(P=b.P,N=b.N,U=b.U,W=b.W,kind=b.kind.astype(float)[:,None],col=b.col.astype(float)); T3={n:a[b.F[bad]] for n,a in At.items()}
        for _ in range(3):
            big=np.linalg.norm(T3['P'][:,[1,2,0]]-T3['P'],axis=2).max(1)>.0035*k
            if not big.any(): break
            for n,t in T3.items():
                m01,m12,m20=(t[big,0]+t[big,1])/2,(t[big,1]+t[big,2])/2,(t[big,2]+t[big,0])/2; c0,c1,c2=t[big,0],t[big,1],t[big,2]; T3[n]=np.concatenate([t[~big],np.stack([c0,m01,m20],1),np.stack([m01,c1,m12],1),np.stack([m20,m12,c2],1),np.stack([m01,m12,m20],1)])
        M=len(T3['P']); cen=T3['P'].mean(1); d,i=T.query(cen,40); wt=np.exp(-.5*(d/s)**2)+1e-12; l=lab[kn][i]; Vc=np.stack([(wt*(l==q_)).sum(1) for q_ in range(4)],1).argmax(1); nU=np.zeros((M,3,2)); uq=np.mod(T3['U'].mean(1),1)*[w,h]; c0=I0[np.clip(uq[:,1].astype(int),0,h-1),np.clip(uq[:,0].astype(int),0,w-1)].astype('f'); had=kind_of(cv2.cvtColor((c0/255).reshape(-1,1,3),cv2.COLOR_BGR2LAB)[:,0]); near=d[:,0]<.004*k; Vc=np.where((had>=0)&~near,had,Vc)
        for q_ in range(4):
            j=np.where(Vc==q_)[0]; z=np.where((q==q_)&(V[:,q_]>.9))[0]
            if not len(j) or len(z)<60: continue
            _,m=cKDTree(P[z]).query(cen[j],60); ref=col[z[m[:,0]],q_]; now_=I[Y[z[m]],X[z[m]]].astype('f'); m=z[m[np.arange(len(m)),np.linalg.norm(now_-ref[:,None],axis=2).argmin(1)]]; flat[m]=True
            nU[j]=((np.c_[X[m],Y[m]]+.5)[:,None]+np.array([(.2,0),(-.2,.2),(0,-.2)]))/[w,h]
        n0=len(b.P); T3['U']=nU; keep=np.ones(len(b.F),bool); keep[bad]=False
        b.P,b.N,b.U,b.W=[np.r_[At[n],T3[n].reshape(3*M,-1)] for n in('P','N','U','W')]; b.N/=np.maximum(np.linalg.norm(b.N,axis=1,keepdims=True),1e-9); b.kind=np.r_[b.kind,np.round(T3['kind'].reshape(-1)).astype(b.kind.dtype)]; b.col=np.r_[b.col,T3['col'].reshape(3*M,-1).astype(b.col.dtype)]; b.F=np.r_[b.F[keep],n0+np.arange(3*M).reshape(-1,3)]; say('neck: those %d got spots of their own close by, as %d small ones'%(len(bad),M))
    if nt:
        ni,Nm=tidy.picture(g,nt['index']); f_=h/Nm.shape[0]; fa=flat&(fade>.5); Nm[(Y[fa]/f_).astype(int),(X[fa]/f_).astype(int)]=(255,128,128); tidy.put_back(g,ni,Nm)
