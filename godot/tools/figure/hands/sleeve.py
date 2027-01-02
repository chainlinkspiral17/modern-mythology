"""one sound sleeve for a jacket: even rings from the armhole to the hem, shaped after the sleeve the figure has, sewn in with a seam.
What was there goes: an arm that was sculpted onto its body leaves rags wherever the two were pulled apart."""
from where import *
import numpy as np
from scipy.spatial import cKDTree
import tidy
NP=64
def unit(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def cut(P,F,o,n):
    """where a plane meets a surface: short lines"""
    d=(P-o)@n; s=d[F]; k=(s.min(1)<0)&(s.max(1)>=0); F=F[k]; s=s[k]; out=[]
    for i,j in((0,1),(1,2),(2,0)):
        m=s[:,i]*s[:,j]<0; u=np.where(m,s[:,i]/np.where(m,s[:,i]-s[:,j],1),np.nan)[:,None]; out.append(P[F[:,i]]+(P[F[:,j]]-P[F[:,i]])*u)
    X=np.stack(out,1); ok=~np.isnan(X[:,:,0]); k=ok.sum(1)==2; X=X[k]; ok=ok[k]; i=np.argsort(~ok,1,kind='stable')[:,:2]; return np.take_along_axis(X,i[:,:,None],1)
def outline(seg,o,p,q,far,pin=None,harm=6,lim=None):
    """how far out the surface lies in each direction, and only its slow part. pin: [(angle, how far, how wide the gap is there)]"""
    a=np.linspace(0,2*np.pi,NP,endpoint=False); r=np.full(NP,np.nan)
    if len(seg):
        u=np.linspace(0,1,7)[None,:,None]; X=(seg[:,:1]*(1-u)+seg[:,1:]*u).reshape(-1,3)-o; x,y=X@p,X@q; rr=np.hypot(x,y); k=rr<far; an=np.mod(np.arctan2(y[k],x[k]),2*np.pi); rr=rr[k]; i=np.round(an/(2*np.pi)*NP).astype(int)%NP
        for j in range(NP):
            m=i==j
            if m.any(): r[j]=rr[m].max()
    w=np.where(np.isnan(r),0.,1.); r=np.nan_to_num(r)
    for an,dist,gap in pin or []:
        d=np.abs(np.angle(np.exp(1j*(a-an)))); w[d<gap]=0
    A=[np.ones(NP)]+[f(a*h) for h in range(1,harm+1) for f in(np.cos,np.sin)]; A=np.stack(A,1); rows=[A*w[:,None]]; rhs=[r*w]
    for an,dist,gap in pin or []: rows.append(6*np.array([[1]+[f(an*h) for h in range(1,harm+1) for f in(np.cos,np.sin)]])); rhs.append(np.array([6*dist]))
    reg=np.diag([0]+[.02*h*h for h in range(1,harm+1) for _ in(0,1)]); rows.append(reg); rhs.append(np.zeros(len(reg))); c=np.linalg.lstsq(np.concatenate(rows),np.concatenate(rhs),rcond=None)[0]; return A@c
def smooth1(x,s):
    from scipy.ndimage import gaussian_filter1d as g; return g(x,s,axis=0,mode='nearest')
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def cloth(b,say):
    """his coat's cloth: its own two colours, read off the front, woven anew with the stripes straight"""
    import cv2; g=b.g; I=tidy.picture(g,g.J['materials'][b.q['material']]['pbrMetallicRoughness']['baseColorTexture']['index'])[1]; h,w=I.shape[:2]; k=b.tall/1.9; c=(np.abs(b.P[:,0])>.07*k)&(np.abs(b.P[:,0])<.15*k)&(b.P[:,1]>1.04*k)&(b.P[:,1]<1.33*k)&(b.P[:,2]>0)&(b.N[:,2]>.4); u=np.mod(b.U[c],1.)*[w,h]; r=np.random.default_rng(4); t=(u[r.integers(0,len(u),40000)]+r.normal(0,3,(40000,2))).astype(int); px=I[np.clip(t[:,1],0,h-1),np.clip(t[:,0],0,w-1)].astype(float); L=px.mean(1); med=np.median(L); ok=np.abs(L-med)<22; px,L=px[ok],L[ok]; base=px[np.abs(L-med)<4].mean(0); light=px[L>np.percentile(L,94)].mean(0); say('cloth',base.round(0),'stripe',light.round(0))
    W_,H_=400,640; mm=.15; im=np.zeros((H_,W_,3),'f')+base            # 60 mm wide, 96 mm long
    def noise(sx,sy): n=cv2.GaussianBlur(np.tile(r.normal(0,1,(H_,W_)).astype('f'),(3,3)),(0,0),sigmaX=sx,sigmaY=sy)[H_:2*H_,W_:2*W_]; return n/n.std()
    n1,n2,n3=noise(1.2,7),noise(5,1.2),noise(1.6,30); im*=(1+.050*n1+.035*n2)[...,None]; x=np.arange(W_)*mm
    for s0 in np.arange(5,60,10.): a=np.exp(-((x-s0)/.55)**2)[None]*np.clip(.80+.22*n3,0.25,1.2); im+=(light-base)*1.15*a[...,None]
    return np.clip(im,0,255).astype('u1'),mm/1000*k
def go(b,side,m,hem,wr,pit,say=print):
    """m: the arm's measures (fit.measure); hem: how far down the forearm it ends; wr(angle): the wrist's outline in the hand's own directions; pit: (x,y) of the armpit"""
    g=b.g; x_=1. if side=='_l' else -1.; k=b.tall/1.9; P,F=b.P,b.F; S=g.at[g.id['arm'+side]]; E=g.at[g.id['fore'+side]]; d=m['d']; up=unit(E-S); X=np.array([x_,0,0]); Zf=np.array([0,0,1.]); pit=np.array([pit[0],pit[1],S[2]+.0*k])
    # the armhole: a plane leaning a little in toward the neck
    n0=unit(np.array([.975*x_,-.20,0])); aw=b.W[:,m['own']].sum(1); nearby=(np.abs(P[:,0])>.07*k)&(P[:,0]*x_>0)&(P[:,1]>E[1]-.5*k); coat=F[nearby[F].all(1)]; armF=F[(aw[F]>.5).all(1)]; own_=F[nearby[F].all(1)&((aw[F]>.5).all(1)|(P[F][:,:,1].min(1)>pit[1]+.025*k))]
    frames=[]                                   # origin, outward, forward, pinned?, how far along (underside)
    J=17
    for j in range(J+1):
        f=j/J; al=f**1.0; n=unit(n0*(1-sm(0,1,al))+up*sm(0,1,al)+0*X); drop=.085*k*f**1.5; pv=pit+up*drop+X*0; p=unit(np.cross(n,Zf)*x_*1.0); p=p if p@(X+np.array([0,.6,0]))>0 else -p; q=Zf-n*(Zf@n)-p*(Zf@p); q=unit(q); frames.append([pv,p,q,True,n])
    t0=((frames[-1][0]-S)@up); LU=np.linalg.norm(E-S); ts=[]; t=t0
    while t<LU+hem-.0045*k: t+=(.0052 if abs(t-LU)<.06*k else .0078)*k; ts.append(t)
    ts=np.array(ts); ts=t0+(ts-t0)*(LU+hem-t0)/(ts[-1]-t0)
    for t in ts:
        h=sm(-.055*k,.055*k,t-LU); n=unit(up*(1-h)+d*h); c=(S+up*t) if t<LU else (E+d*(t-LU)); p=unit(X-n*(X@n)); q=unit(Zf-n*(Zf@n)-p*(Zf@p)); frames.append([c,p,q,False,n])
    R=[];O=[]
    for i,(o,p,q,pin,n) in enumerate(frames):
        seg=cut(P,(coat if i<3 else own_) if pin else armF,o,n)
        if pin:                                 # from the armpit to the other side, and the middle of that
            x=(seg.reshape(-1,3)-o); u=x@p; v=np.abs(x@q); z=(v<.02*k)&(u>.05*k)&(u<.26*k); far=np.percentile(u[z],90) if z.any() else .2*k; o=o+p*far/2; f=i/J; r=outline(seg,o,p,q,.125*k,[(np.pi,far/2,np.pi*(.36-.18*f))],harm=6)
        else:
            if len(seg):
                x=seg.reshape(-1,3)-o; x=x[np.linalg.norm(x,axis=1)<.1*k]; o=o+p*((x@p).min()+(x@p).max())/2+q*((x@q).min()+(x@q).max())/2
            r=None
        R.append(r);O.append(o)
    O=np.array(O); nf=J+1; O[nf:]=smooth1(O[nf:],4); 
    for i in range(nf,len(frames)): R[i]=outline(cut(P,armF,O[i],frames[i][4]),O[i],frames[i][1],frames[i][2],.1*k,harm=5)
    R=np.array(R); a=np.linspace(0,2*np.pi,NP,endpoint=False); px,qx=np.array([f[1] for f in frames]),np.array([f[2] for f in frames])
    Y=O[:,None]+px[:,None]*(R*np.cos(a))[:,:,None]+qx[:,None]*(R*np.sin(a))[:,:,None]
    lo_=sm(pit[1]+.03*k,pit[1]-.005*k,Y[...,1]); Y[...,0]+=x_*np.maximum(0,(pit[0]*x_+.001*k)-Y[...,0]*x_)*lo_*(np.arange(len(Y))[:,None]<nf+12)      # never into his side
    w_=np.ones(len(Y)); Z=Y.copy()
    out_=sm(-.2,.6,np.cos(a))[None,:,None]
    for it in range(26):                          # even along the arm, but the first ring stays on the coat and the armpit stays where it is
        Z_=Z[1:-1]*.5+.25*(Z[:-2]+Z[2:]); Z[1:-1]=Z_ if it<3 else Z[1:-1]+(Z_-Z[1:-1])*out_*(np.arange(1,len(Z)-1)<nf+22)[:,None,None]
    Y=Z; al=np.r_[0,np.cumsum(np.linalg.norm(np.diff(O,axis=0),axis=1))]
    # toward the hand it narrows to lie round the cuff
    tl=(O-E)@d; A=m['A']; e=m['e']
    rel=Y-e; tt=rel@d; rad=rel-tt[...,None]*d; x,z=rad@A[:,0],rad@A[:,2]; ph=np.arctan2(z,x); rn=np.hypot(x,z); goal=wr(ph)+.0125*k; h=sm(hem-.15*k,hem,tt)*(tl>.03)[:,None]*.85; new=np.minimum(rn,rn*(1-h)+goal*h); Y=np.where((tl>.03)[:,None,None],e+tt[...,None]*d+rad*(new/np.maximum(rn,1e-9))[...,None],Y)
    # cloth that hangs: soft folds in the bend of the elbow, a break above the hand
    Nn=unit(Y-O[:,None]); u=np.r_[[-9]*nf,ts-LU]; fr=np.maximum(0,np.sin(a)); bk=np.maximum(0,-np.sin(a)); rng=np.random.default_rng(3); dsp=np.zeros(R.shape)
    for u0,amp,ang,wd,sl in((-.040,.0026,.5,.011,.010),(-.014,.0032,.42,.010,-.008),(.014,.0030,.55,.011,.009),(.045,.0020,.35,.013,-.006),(-.085,.0016,.7,.016,.014),(.150,.0014,.75,.014,-.012),(.185,.0016,.40,.012,.008)):
        c_=u0*k+sl*k*np.cos(a-ang*np.pi); dsp+=amp*k*np.exp(-((u[:,None]-c_)/(wd*k))**2)*np.exp(-(np.angle(np.exp(1j*(a-ang*np.pi)))/1.0)**2)
        dsp-=.6*amp*k*np.exp(-((u[:,None]-c_-.013*k)/(wd*k))**2)*np.exp(-(np.angle(np.exp(1j*(a-ang*np.pi)))/1.0)**2)
    dsp+=.0022*k*np.exp(-((u[:,None]+.004*k)/(.030*k))**2)*np.exp(-(np.angle(np.exp(1j*(a-1.5*np.pi)))/.55)**2)      # the point of the elbow
    Y=Y+Nn*dsp[...,None]
    # ── the seam: it starts under the coat's edge and comes out a little fuller than that ──
    top=sm(-.5,.9,np.cos(a))[:,None]; first=Y[0].copy(); inw=-n0
    root=[first+inw*.020*k-Nn[0]*.0036*k, first+inw*.009*k-Nn[0]*.0020*k, first+inw*.0005*k-Nn[0]*.0006*k]
    full=np.array([.0012,.0018,.0015,.001,.0005])*k
    for i in range(1,6): Y[i]+=Nn[i]*full[i-1]*(.35+.65*top)
    Y=np.concatenate([np.array(root),Y[1:]]); O2=np.r_[O[:1],O[:1],O]; M=len(Y)
    col=np.linalg.norm(np.diff(Y,axis=0),axis=2); ln=np.r_[np.zeros((1,NP)),np.cumsum(col,0)]; seam=ln-ln[2]      # how far each point is from the seam, along the cloth
    # ── who leads it ──
    ids=g.id; nb=b.W.shape[1]; tree=None
    edge=(aw<.75)&nearby&(np.abs((P-first.mean(0))@n0)<.022*k)&(P[:,1]>pit[1]+.02*k); ed=np.where(edge)[0]; tr=cKDTree(P[ed]); dd,i=tr.query(Y[2],6); w=1/(dd+.003*k); w/=w.sum(1,keepdims=True); Wr=(b.W[ed[i]]*w[...,None]).sum(1); low=sm(pit[1]+.065*k,pit[1]+.02*k,Y[2][:,1])[:,None]; C=np.zeros(nb); C[ids['chest']]=.62; C[ids['clav'+side]]=.20; C[ids['delt'+side]]=.18; Wr=Wr*(1-low)+C*low; Wr=(Wr+np.roll(Wr,1,0)+np.roll(Wr,-1,0))/3
    say(side,'armhole led by',{n_:round(float(Wr[:,i_].mean()),2) for n_,i_ in ids.items() if Wr[:,i_].mean()>.03})
    along=np.full((M,NP),0.); along[2:]=np.maximum(0,(Y[2:]-S)@up); s_=np.maximum(seam,0)
    B=['delt','deltb','arma','armb']; W=np.zeros((M,NP,nb)); reach=(.105+.025*(1-top[:,0]))*k        # on the underside the cloth gives over a longer way
    f=np.clip(s_/reach,0,1)*3.2; ramp=lambda c:np.clip(1-np.abs(f-c),0,1)
    h=sm(0,.55,s_/reach)[...,None]; Wa=np.zeros((M,NP,nb)); tU=np.clip((along-.12*k)/(.11*k),0,1); s3=np.clip(f-2,0,1)
    Wa[...,ids['delt'+side]]=ramp(0)+ramp(.6)*0; Wa[...,ids['deltb'+side]]=ramp(1); Wa[...,ids['arma'+side]]=np.clip(f-1,0,1)*(1-tU); Wa[...,ids['armb'+side]]=np.clip(f-1,0,1)*tU*.999
    tot=Wa.sum(-1,keepdims=True); Wa/=np.maximum(tot,1e-9); W=Wr[None]*(1-h)+Wa*h
    # the elbow: short on the outside, where a bone stands out, longer in its bend
    uu=(Y-E)@unit(up+d); wd=(.040+.016*np.sin(a))*k; z=np.clip((uu/wd[None]+1)/2,0,1)*(uu>-.3); z[along<LU*.55]=0; five=['armb','elba','elbb','elbc','fore']; zz=z*4
    Wb=np.zeros_like(W)
    for i_,n_ in enumerate(five): Wb[...,ids[n_+side]]+=np.clip(1-np.abs(zz-i_),0,1)
    on=(z>0)[...,None]; W=np.where(on,Wb,W)
    if 'elbp'+side in ids: pt=np.exp(-(uu/(.034*k))**2)*np.exp(-(np.angle(np.exp(1j*(a-1.5*np.pi)))/.75)**2); W=W*(1-pt[...,None]); W[...,ids['elbp'+side]]+=pt
    tf=((Y-E)@d)/m['w']; fo=(z>=1)|(tf>.2); ks=[0.06,.28,.52,.80,1.05]; nm=['fore','forea','twist','twista','twista']; Wc=np.zeros_like(W)
    for i_ in range(5):
        lo=ks[i_-1] if i_ else -9; hi=ks[i_+1] if i_<4 else 9; Wc[...,ids[nm[i_]+side]]+=np.where(tf<ks[i_],np.clip((tf-lo)/(ks[i_]-lo),0,1) if i_ else 1.,np.clip((hi-tf)/(hi-ks[i_]),0,1) if i_<4 else 1.)
    mix=sm(.75,1,z)[...,None]*(along>LU*.55)[...,None]; W=W*(1-mix)+Wc*mix
    # ── the hem: turned in, and shut behind ──
    rows=[Y]; lastO=O[-1]; rr=Y[-1]-lastO; rr-=np.outer(rr@d,d); uN=unit(rr)
    for dr,dt in((-.0007,.0016),(-.0022,.0020),(-.0036,.0006),(-.0044,-.014),(-.0052,-.030)): rows.append((Y[-1]+uN*dr*k+d*dt*k)[None])
    c=(Y[-1].mean(0)-d*.034*k); rows.append((c+(Y[-1]-Y[-1].mean(0))*.02)[None]); cap0=Y[0].mean(0)+n0*.004*k; rows.insert(0,(cap0+(Y[0]-Y[0].mean(0))*.02)[None]); YY=np.concatenate(rows); W=np.concatenate([W[:1],W,np.repeat(W[-1:],6,0)]); W/=W.sum(-1,keepdims=True)
    vv=np.r_[[0],np.linalg.norm(np.diff(YY,axis=0),axis=2).mean(1).cumsum()]
    n_=len(YY); i=np.arange(n_-1)[:,None]; j=np.arange(NP)[None]; jj=(j+1); idx=lambda i,j:i*(NP+1)+j; q4=np.stack(np.broadcast_arrays(idx(i,j),idx(i+1,j),idx(i+1,jj),idx(i,jj)),-1).reshape(-1,4); f_=np.r_[q4[:,[0,1,2]],q4[:,[0,2,3]]]
    wrap=lambda a_:np.concatenate([a_,a_[:,:1]],1); PP=wrap(YY).reshape(-1,3); WW=wrap(W).reshape(len(PP),-1)
    nr=np.cross(PP[f_[:,1]]-PP[f_[:,0]],PP[f_[:,2]]-PP[f_[:,0]]); cen=np.repeat(np.concatenate([O2[:1],O2,np.repeat(O2[-1:],6,0)]),NP+1,0)[f_[:,0]]; 
    mid=(f_[:,0]>(NP+1)*20)&(f_[:,0]<(NP+1)*60)
    if ((nr*(PP[f_[:,0]]-cen)).sum(1)[mid]).sum()<0: f_=f_[:,::-1]; nr=-nr
    Nv=np.zeros_like(PP); [np.add.at(Nv,f_[:,i_],nr) for i_ in range(3)]; Nv=Nv.reshape(n_,NP+1,3); Nv[:,0]+=Nv[:,-1]; Nv[:,-1]=Nv[:,0]; Nv=unit(Nv).reshape(-1,3)
    im,pxs=cloth(b,say if side=='_l' else lambda *a:0); H,Wd=im.shape[:2]; circ=.34*k; reps=max(1,round(circ/(Wd*pxs))); uv=np.c_[np.tile(np.arange(NP+1)/NP*reps,n_),np.repeat(vv/(H*pxs),NP+1)]
    say(side,'new sleeve: %d points, hem %.0f mm round, armhole %.0f mm round'%(len(PP),1e3*np.linalg.norm(np.diff(wrap(Y[-1:])[0],axis=0),axis=1).sum(),1e3*np.linalg.norm(np.diff(wrap(Y[2:3])[0],axis=0),axis=1).sum()))
    return dict(P=PP,N=Nv,W=WW,F=f_,uv=uv,im=im,px=pxs,n0=n0,o0=first.mean(0),hemring=Y[-1],hemO=lastO,rings=Y)
if __name__=='__main__':
    from fit import *
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    b=Body(WORK+'/src/quentin_paul_live.glb'); 
    fig=plt.figure(figsize=(18,10))
    for i,side in enumerate(('_l','_r')):
        m=measure(b,side); m['A']=basis(m['d'],side); m['w']=.27; 
        for n,u in(('elbp',0),):
            b.g.bones({n+side:('arm'+side,b.g.at[b.g.id['fore'+side]])}) if n+side not in b.g.id else None; b.W=np.pad(b.W,((0,0),(0,len(b.g.names)-b.W.shape[1])))
        x_=1 if side=='_l' else -1
        s=go(b,side,m,.22,lambda ph:np.full_like(ph,.029),(.174*x_,1.386)); Y=s['rings']; cv2.imwrite('g/cloth.png',s['im'])
        for v,(az,el) in enumerate(((0,0),(90,0),(180,0))):
            q=fig.add_subplot(2,4,i*4+v+1); c,sn=np.cos(np.radians(az)),np.sin(np.radians(az)); X=Y[...,0]*c-Y[...,2]*sn; D=Y[...,0]*sn+Y[...,2]*c; 
            for r in range(0,len(Y)): q.plot(np.r_[X[r],X[r,0]],np.r_[Y[r,:,1],Y[r,0,1]],lw=.4,c='k')
            for r in range(0,NP,4): q.plot(X[:,r],Y[:,r,1],lw=.5,c='r')
            q.set_aspect('equal')
        q=fig.add_subplot(2,4,i*4+4)
        for r in range(0,len(Y),6): c=Y[r].mean(0); q.plot(np.linalg.norm(Y[r]-c,axis=1)+r*.0015)
    plt.tight_layout(); plt.savefig('g/sl2.png',dpi=80)
