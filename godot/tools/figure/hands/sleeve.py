"""one sound sleeve for a jacket: even rings from the armhole to the hem, shaped after the sleeve the figure has, sewn in with a seam.
What was there goes: an arm that was sculpted onto its body leaves rags wherever the two were pulled apart."""
from where import *
import cv2; import numpy as np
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
def hull(X,a):
    """how far out the hull of some points lies in each direction"""
    from scipy.spatial import ConvexHull
    e=ConvexHull(X).equations; D=np.c_[np.cos(a),np.sin(a)]@e[:,:2].T; return np.where(D>1e-9,-e[:,2]/np.maximum(D,1e-9),9.).min(1)
def unbend(b,sides=('_l','_r'),say=print):
    """an arm that was sculpted bent is laid straight, so that it can be measured and made like any other"""
    import solid_body as sb; g=b.g; k=b.tall/1.9; N_=g.J['nodes']; par={N_[c]['name']:n_['name'] for n_ in N_ for c in n_.get('children',[])}
    for side in sides:
        x_=1. if side=='_l' else -1.; S,E,H=[g.at[g.id[n+side]].copy() for n in('arm','fore','hand')]; up=unit(E-S); d=unit(H-E); to=unit(unit(np.array([.24*x_,-1,.10]))); ax=np.cross(d,to); c=d@to; K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); R=np.eye(3)+K+K@K/(1+c)
        kids=[n for n in g.names if n.endswith(side) and g.id[n] in sb.arm_bones(g,side)]
        def under(n):
            while n: 
                if n=='fore'+side: return True
                n=par.get(n)
            return False
        below=[n for n in kids if under(n)]; w=b.W[:,[g.id[n] for n in below]].sum(1,keepdims=True); b.P=b.P*(1-w)+(E+(b.P-E)@R.T)*w; b.N=unit(b.N*(1-w)+(b.N@R.T)*w)
        mv={n:E+R@(g.at[g.id[n]]-E) for n in below if n!='fore'+side}; todo=dict(mv)
        while todo: n=next(n for n in todo if par.get(n) not in todo); g.bones({n:(par[n],todo.pop(n))})
        say(side,'arm laid straight, turned %.0f degrees at the elbow'%np.degrees(np.arccos(c)))
def elbows(b,at,say=print):
    """both elbows equally far from the shoulder: one that was set too high or too low bends where there is no elbow"""
    g=b.g; k=b.tall/1.9; N_=g.J['nodes']; par={N_[c]['name']:n_['name'] for n_ in N_ for c in n_.get('children',[])}
    for side in('_l','_r'):
        S,E,H=[g.at[g.id[n+side]].copy() for n in('arm','fore','hand')]; a=np.linalg.norm(E-S); E2=S+(E-S)*(at*k/a) if at*k<a else E+unit(H-E)*(at*k-a); mv=[n+side for n in('fore','elba','elbb','elbc') if n+side in g.id]; old={n:g.at[g.id[n]].copy() for n in par if par[n] in mv and n not in mv}
        for n in mv: g.bones({n:(par[n],g.at[g.id[n]]+E2-E)})
        g.bones({n:(par[n],p) for n,p in old.items()}); say(side,'elbow moved %.0f mm'%(1e3*np.linalg.norm(E2-E)))
def swap_side(b,bad,x0,y0,y1,say=print):
    """the lower side of a coat, mirrored from the whole one"""
    import solid_body as sb; g=b.g; k=b.tall/1.9; x_=1. if bad=='_l' else -1.; a=b.W[:,sb.arm_bones(g,'_l')+sb.arm_bones(g,'_r')].sum(1); c=b.P[b.F].mean(1); body=(a[b.F]<.5).all(1)&(c[:,1]>y0*k)&(c[:,1]<y1*k); off=body&(c[:,0]*x_>x0*k); on=body&(c[:,0]*x_<-(x0-.018)*k)
    sw=np.arange(b.W.shape[1])
    for n,i in g.id.items():
        m=n[:-2]+('_r' if n.endswith('_l') else '_l'); sw[i]=g.id[m] if n[-2:] in('_l','_r') and m in g.id and i<len(sw) else i
    n0=len(b.P); b.P=np.r_[b.P,b.P*[-1,1,1]]; b.N=np.r_[b.N,b.N*[-1,1,1]]; b.U=np.r_[b.U,b.U]; b.W=np.r_[b.W,b.W[:,sw]]; b.col=np.r_[b.col,b.col]; b.kind=np.r_[b.kind,b.kind]; F=np.r_[b.F[~off],b.F[on][:,::-1]+n0]; use,inv=np.unique(F,return_inverse=True); b.F=inv.reshape(-1,3)
    for n_ in('P','N','U','W','col','kind'): setattr(b,n_,getattr(b,n_)[use])
    say('coat side',bad,'mirrored: off',int(off.sum()),'on',int(on.sum()))
def swap_arm(b,bad,good,pit,shift=(0,0,0),half=None,say=print):
    """an arm that came out of the sculpting spoilt is taken off, and the other one put there, mirrored, with its bones"""
    import solid_body as sb; g=b.g; k=b.tall/1.9; x_=1. if bad=='_l' else -1.; sh=np.array(shift,float)*k; mir=lambda p:np.asarray(p)*[-1,1,1]+sh
    N_=g.J['nodes']; par={N_[c]['name']:n_['name'] for n_ in N_ for c in n_.get('children',[])}; own=sb.arm_bones(g,good); names=[n for n in g.names if n.endswith(good) and g.id[n] in own]; mv={n[:-2]+bad:mir(g.at[g.id[n]]) for n in names if n[:-2]+bad in g.id}
    order=[]; todo=dict(mv)
    while todo: n=next(n for n in todo if par.get(n) not in todo); order.append((n,todo.pop(n)))
    aw=b.W[:,own].sum(1); ab=b.W[:,sb.arm_bones(g,bad)].sum(1); cf=b.P[b.F].mean(1); E=mir(g.at[g.id['fore'+good]])
    take=(aw[b.F]>.5).any(1); off=(ab[b.F]>.5).any(1)|((cf[:,0]*x_>pit[0]*k+.012*k)&(cf[:,1]<pit[1]*k+.02*k)&(cf[:,1]>E[1]-.06*k)); g.bones({n:(par[n],p) for n,p in order})
    # and what is now missing round that shoulder comes from the good one too
    cm=mir(cf); have=cKDTree(np.r_[cf[~off],cm[take]]); more=~take&(cf[:,0]*-x_>.105*k)&(cf[:,1]>E[1]-.10*k)&(cf[:,1]<1.56*k)&(aw[b.F]<=.5).all(1); z_=np.where(more)[0]; d_=have.query(cm[z_])[0]; add=z_[d_>.0045*k]; take[add]=True; say('and of that shoulder',len(add))
    if half:      # and the whole half of the shirt with it, from so far out and between these heights: nothing of the spoilt one stays behind
        y_=(cf[:,1]>half[1]*k)&(cf[:,1]<half[2]*k); hr=b.kind[b.F]; no=(hr==sb.HAIR).any(1); hx=half[0]+.03*((cf[:,1]>1.535*k)&((cf[:,2]>-.135*k)|(cf[:,1]>1.56*k))); off|=y_&~no&(cf[:,0]*x_>hx*k); take|=y_&~no&(cf[:,0]*-x_>(hx-np.where(cf[:,2]>0,.012,.040))*k)
    sw=np.arange(b.W.shape[1])
    for n,i in g.id.items():
        m=n[:-2]+('_r' if n.endswith('_l') else '_l'); sw[i]=g.id[m] if n[-2:] in('_l','_r') and m in g.id and i<len(sw) else i
    n0=len(b.P); b.P=np.r_[b.P,mir(b.P)]; b.N=np.r_[b.N,b.N*[-1,1,1]]; b.U=np.r_[b.U,b.U]; b.W=np.r_[b.W,b.W[:,sw]]; b.col=np.r_[b.col,b.col]; b.kind=np.r_[b.kind,b.kind]; F=np.r_[b.F[~off],b.F[take][:,::-1]+n0]; use,inv=np.unique(F,return_inverse=True); b.F=inv.reshape(-1,3)
    for n_ in('P','N','U','W','col','kind'): setattr(b,n_,getattr(b,n_)[use])
    say('arm',bad,'taken from',good,': off',int(off.sum()),'on',int(take.sum()))
    if half:      # where the two halves meet they must move as one: the same bones for both, by where a point is and not by which half it belongs to
        new=(use>=n0); cl=(b.kind!=sb.HAIR); un,iv=np.unique(np.round(b.P,6),axis=0,return_inverse=True); iv=iv.ravel(); f_=iv[b.F]; e_=np.sort(np.r_[f_[:,[0,1]],f_[:,[1,2]],f_[:,[2,0]]],1); eu,ec=np.unique(e_,axis=0,return_counts=True); rim=np.zeros(len(un),bool); rim[eu[ec==1].ravel()]=True; rim=rim[iv]; yy=(b.P[:,1]>(half[1]-.02)*k)&(b.P[:,1]<(half[2]+.02)*k); xx=np.abs(b.P[:,0]*x_-half[0]*k)<.022*k
        # the halves of a sculpted back are never quite alike: the new one goes four centimetres under the other, and is led to where that lies
        fr=b.P[:,0]*x_/k-half[0]; ov=np.where(new&cl&yy&(fr>-.045)&(fr<.004))[0]; o_=np.where(~new&cl&yy&(fr>-.075))[0]; fo=np.c_[b.P[o_]*[.6,1,1],b.N[o_]*.05*k]; h_,j_=cKDTree(fo).query(np.c_[b.P[ov]*[.6,1,1],b.N[ov]*.05*k],k=6); w_=1/(h_+.002*k); w_/=w_.sum(1)[:,None]
        no_=b.N[o_]; go=((b.P[o_[j_]]-b.P[ov][:,None])*no_[j_]).sum(2)[...,None]*no_[j_]; go=(go*w_[...,None]).sum(1); ok=h_[:,0]<.08*k; say('the seam:',int(ok.sum()),'points, apart by',np.percentile(np.linalg.norm(go[ok],axis=1)/k,(50,90,100)).round(3)); ov,go=ov[ok],go[ok]
        v_=np.where(new&cl)[0]; q_=cKDTree(b.P[ov]).query(b.P[v_],k=40); w_=np.exp(-(q_[0]/(.010*k+q_[0][:,:1]*.5))**2)+1e-12; mv_=(go[q_[1]]*w_[...,None]).sum(1)/w_.sum(1)[:,None]; u_=np.clip(1-np.maximum(q_[0][:,0]-.01*k,0)/(.10*k),0,1); dn=np.clip((-fr[v_]+.004)/.02,0,1)*np.where(b.P[v_][:,2]>0,.006,.0022)*k; b.P[v_]+=mv_*(u_*u_*(3-2*u_))[:,None]-b.N[v_]*dn[:,None]*yy[v_][:,None]
        if len(half)>3:      # what is printed on one side only: on the new side plain cloth from a little way off
            cn=b.P[b.F].mean(1); nf=new[b.F].all(1); z_=np.where(nf&half[3](cn/k))[0]; so=np.where(nf&~half[3](cn/k)&cl[b.F].all(1))[0]; t_=cKDTree(cn[so]).query(half[4](cn[z_]/k)*k if callable(half[4]) else cn[z_]+np.array(half[4])*k)[1]; m0=len(b.P); uu=b.U[b.F[so[t_]]].reshape(-1,2); fv=b.F[z_].ravel()
            for n_ in('P','N','W','col','kind'): setattr(b,n_,np.concatenate([getattr(b,n_),getattr(b,n_)[fv]]))
            b.U=np.r_[b.U,uu]; b.F=b.F.copy(); b.F[z_]=np.arange(m0,m0+len(fv)).reshape(-1,3); new=np.r_[new,new[fv]]; say('printed on one side only:',len(z_))
        cl=(b.kind!=sb.HAIR); A=cKDTree(b.P[~new&cl]); B=cKDTree(b.P[new&cl]); d_=np.where(new,A.query(b.P)[0],B.query(b.P)[0])/k; near=cl&(d_<.055)&(b.P[:,1]>(half[1]-.05)*k)&(b.P[:,1]<(half[2]+.05)*k)
        c_=np.where(cl&(d_<.09))[0]; q=cKDTree(b.P[c_]).query(b.P[near],k=90); w_=np.exp(-(q[0]/(.018*k))**2)+1e-9; mean=(b.W[c_][q[1]]*w_[...,None]).sum(1)/w_.sum(1)[:,None]; u_=np.clip(1-(d_[near]-.012)/.043,0,1); u_=(u_*u_*(3-2*u_))[:,None]; b.W[near]=b.W[near]*(1-u_)+mean*u_
        say('the halves move as one:',int(near.sum()),'points')
def pits(b,y,say=print):
    """how far out each armpit is: where sleeve and side part, a little below it (a sculpted figure is seldom the same left and right)"""
    import sys,solid_body as sb; k=b.tall/1.9; out={}
    for side in('_l','_r'):
        x_=1 if side=='_l' else -1; yy=y[side] if isinstance(y,dict) else y; aw=b.W[:,sb.arm_bones(b.g,side)].sum(1); fa=aw[b.F]; A=b.F[(fa>.5).all(1)]; T=b.F[(fa<.5).all(1)]; rows=[]
        for h in np.arange(yy-.075,yy-.015,.005):
            o=np.array([0,h*k,0]); n=np.array([0,1.,0]); a=cut(b.P,A,o,n).reshape(-1,3); t=cut(b.P,T,o,n).reshape(-1,3); a=a[a[:,0]*x_>0]
            if len(a)<20: continue
            zc=np.median(a[:,2]); a_=a[np.abs(a[:,2]-zc)<.03*k]; t_=t[(t[:,0]*x_>.04*k)&(np.abs(t[:,2]-zc)<.03*k)&(t[:,0]*x_<.3*k)]; rows.append((np.percentile(a_[:,0]*x_,3)/k if len(a_) else np.nan,np.percentile(t_[:,0]*x_,97)/k if len(t_) else np.nan))
        r=np.array(rows); out[side]=(float(np.nanmedian(np.nanmean(r,1)))-.003,yy)
    say('armpits',{s_:np.round(v,3).tolist() for s_,v in out.items()}); return out
def outline(seg,o,p,q,far,pin=None,harm=6,lim=None,raw=False,have=None):
    """how far out the surface lies in each direction, and only its slow part. pin: [(angle, how far, how wide the gap is there)]"""
    a=np.linspace(0,2*np.pi,NP,endpoint=False); r=np.full(NP,np.nan)
    if len(seg):
        u=np.linspace(0,1,7)[None,:,None]; X=(seg[:,:1]*(1-u)+seg[:,1:]*u).reshape(-1,3)-o; x,y=X@p,X@q; rr=np.hypot(x,y); k=rr<far; an=np.mod(np.arctan2(y[k],x[k]),2*np.pi); rr=rr[k]; i=np.round(an/(2*np.pi)*NP).astype(int)%NP
        for j in range(NP):
            m=i==j
            if m.any(): r[j]=rr[m].max()
    if raw: return r
    if have is not None: r=have.copy()
    w=np.where(np.isnan(r),0.,1.); rg=(np.nanpercentile(r,2)*.75,np.nanpercentile(r,98)*1.12) if w.any() else (0,far); r=np.nan_to_num(r)
    for an,dist,gap in pin or []:
        d=np.abs(np.angle(np.exp(1j*(a-an)))); w[d<gap]=0
    A=[np.ones(NP)]+[f(a*h) for h in range(1,harm+1) for f in(np.cos,np.sin)]; A=np.stack(A,1); rows=[A*w[:,None]]; rhs=[r*w]
    for an,dist,gap in pin or []: rows.append(6*np.array([[1]+[f(an*h) for h in range(1,harm+1) for f in(np.cos,np.sin)]])); rhs.append(np.array([6*dist]))
    reg=np.diag([0]+[.02*h*h for h in range(1,harm+1) for _ in(0,1)]); rows.append(reg); rhs.append(np.zeros(len(reg))); c=np.linalg.lstsq(np.concatenate(rows),np.concatenate(rhs),rcond=None)[0]; return np.clip(A@c,*rg)
def even(R,far,harm):
    """outlines of ring after ring with holes in them: a hole takes what the rings before and after have there, a lone spike goes"""
    from scipy.ndimage import median_filter
    i=np.arange(len(R)); R=R.copy(); has=np.isfinite(R)
    for c in range(NP):
        k=has[:,c]; R[:,c]=np.interp(i,i[k],R[k,c]) if k.sum()>1 else np.nan
    a=np.arange(NP)
    for j in i:
        k=np.isfinite(R[j]); R[j]=np.interp(a,a[k],R[j][k],period=NP) if k.any() else far*.5
    R=median_filter(np.concatenate([R[:,-2:],R,R[:,:2]],1),(5,3),mode='nearest')[:,2:-2]; th=np.linspace(0,2*np.pi,NP,endpoint=False); A=np.stack([np.ones(NP)]+[f(th*h) for h in range(1,harm+1) for f in(np.cos,np.sin)],1); return R@np.linalg.pinv(A).T@A.T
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
def lead(Y,a,E,up,d,m,ids,side,LU,k,along,W):
    """who leads an arm's cloth or skin from the elbow down"""
    # the elbow: short on the outside, where a bone stands out, longer in its bend
    uu=(Y-E)@unit(up+d); wd=(.040+.016*np.sin(a))*k; z=np.clip((uu/wd[None]+1)/2,0,1)*(uu>-.3); z[along<LU*.55]=0; five=['armb','elba','elbb','elbc','fore']; zz=z*4
    Wb=np.zeros_like(W)
    for i_,n_ in enumerate(five): Wb[...,ids[n_+side]]+=np.clip(1-np.abs(zz-i_),0,1)
    on=(z>0)[...,None]; W=np.where(on,Wb,W)
    if 'elbp'+side in ids: pt=np.exp(-(uu/(.034*k))**2)*np.exp(-(np.angle(np.exp(1j*(a-1.5*np.pi)))/.75)**2); W=W*(1-pt[...,None]); W[...,ids['elbp'+side]]+=pt
    tf=((Y-E)@d)/m['w']; fo=(z>=1)|(tf>.2); ks=[0.06,.28,.52,.80,1.05]; nm=['fore','forea','twist','twista','twista']; Wc=np.zeros_like(W)
    for i_ in range(5):
        lo=ks[i_-1] if i_ else -9; hi=ks[i_+1] if i_<4 else 9; Wc[...,ids[nm[i_]+side]]+=np.where(tf<ks[i_],np.clip((tf-lo)/(ks[i_]-lo),0,1) if i_ else 1.,np.clip((hi-tf)/(hi-ks[i_]),0,1) if i_<4 else 1.)
    mix=sm(.75,1,z)[...,None]*(along>LU*.55)[...,None]; return W*(1-mix)+Wc*mix
def paint_from(b,Q,Nq,keep,good,H,W,px):
    """for every spot of a picture (where it lies, which way it faces) the paint of what lies nearest on the old body"""
    import cv2,tidy; g=b.g; I=tidy.picture(g,g.J['materials'][b.q['material']]['pbrMetallicRoughness']['baseColorTexture']['index'])[1]; h_,w_=I.shape[:2]; uv=np.mod(b.U,1.0)*[w_,h_]
    F=b.F[keep] if keep.ndim==1 else keep; a,c,e=uv[F[:,0]],uv[F[:,1]],uv[F[:,2]]; ok=(np.abs(a-c)<w_/8).all(1)&(np.abs(a-e)<w_/8).all(1); F,a,c,e=F[ok],a[ok],c[ok],e[ok]; A,B,C=[b.P[F[:,i]] for i in range(3)]; ar=np.linalg.norm(np.cross(B-A,C-A),axis=1)/2; rng=np.random.default_rng(1); n=np.maximum(1,rng.poisson(ar/(px*1.5)**2)); q_=np.repeat(np.arange(len(F)),n); t=rng.random((len(q_),2)); z=t.sum(1)>1; t[z]=1-t[z]; s_,t_=t[:,:1],t[:,1:]
    X=A[q_]+(B-A)[q_]*s_+(C-A)[q_]*t_; U=a[q_]+(c-a)[q_]*s_+(e-a)[q_]*t_; M=b.N[F[:,0]][q_]; col=cv2.remap(I,U[:,0].astype('f').reshape(-1,1)-.5,U[:,1].astype('f').reshape(-1,1)-.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).reshape(-1,3).astype('f') if len(U)<32000 else np.concatenate([cv2.remap(I,U[i:i+30000,0].astype('f').reshape(-1,1)-.5,U[i:i+30000,1].astype('f').reshape(-1,1)-.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).reshape(-1,3) for i in range(0,len(U),30000)]).astype('f')
    fine=good(cv2.cvtColor((col/255).reshape(-1,1,3),cv2.COLOR_BGR2LAB)[:,0],X); X,M,col=X[fine],M[fine],col[fine]; T=cKDTree(X)
    d,i=T.query(Q,4,eps=.05,workers=2); dot=(M[i]*Nq[:,None]).sum(-1); cost=d+np.where(dot>.15,0,.02); j=cost.argmin(1); r_=np.arange(len(Q)); im=col[i[r_,j]].reshape(H,W,3); far=(d[r_,j]>.011*b.tall/1.9).reshape(H,W)
    if far.any():
        lo=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA).clip(0,255).astype('u1'); m_=(cv2.resize(far.astype('f'),(W//4,H//4),interpolation=cv2.INTER_AREA)>.01).astype('u1'); fill=cv2.resize(cv2.inpaint(lo,m_,5,cv2.INPAINT_TELEA),(W,H),interpolation=cv2.INTER_CUBIC).astype('f'); sft=cv2.GaussianBlur(cv2.dilate(far.astype('f'),np.ones((5,5))),(0,0),3)[...,None]; im=im*(1-sft)+fill*sft
    return im,far
def bake(b,G,N,keep,good,px,say=print):
    """the picture of a new tube, taken from the body it stands for: for every spot what lay nearest on the old one. G,N: rings x round (closed); keep: triangles to look at; good(colour in Lab): what belongs to it"""
    import cv2
    v=np.r_[0,np.linalg.norm(np.diff(G,axis=0),axis=2).mean(1).cumsum()]; circ=np.linalg.norm(np.diff(G,axis=1),axis=2).sum(1).max(); H,W=int(np.ceil(v[-1]/px))+1,int(np.ceil(circ/px))+1
    yy=np.interp(np.arange(H)*v[-1]/(H-1),v,np.arange(len(v))).astype('f'); xx=(np.arange(W)*(G.shape[1]-1)/(W-1)).astype('f'); mx,my=np.meshgrid(xx,yy); f_=lambda Q:cv2.remap(Q.astype('f'),mx,my,cv2.INTER_LINEAR); Q=f_(G).reshape(-1,3); Nq=f_(N).reshape(-1,3)
    im,far=paint_from(b,Q,Nq,keep,good,H,W,px); say('baked %dx%d, %.1f %% with nothing near'%(W,H,100*far.mean())); return np.clip(im,0,255).astype('u1'),v/v[-1]
def noskin(im,st,say=print):
    """what of the arm's own colour came along into the sleeve's picture goes: filled from the cloth round it"""
    if 'cloth' not in st or st.get('plaid'): return im      # a check has lines the colour of skin
    Lb=cv2.cvtColor(im.astype('f')/255,cv2.COLOR_BGR2LAB); Lb=cv2.GaussianBlur(Lb,(0,0),1.2); C=[c for c in np.atleast_2d(np.array(st['cloth'],float))]+([np.array(st['tip'],float)] if st.get('tip') else []); s_=np.array(st['skin'],float); ds=np.hypot(Lb[...,1]-s_[1],Lb[...,2]-s_[2]); dc=np.min([np.hypot(Lb[...,1]-c[1],Lb[...,2]-c[2]) for c in C],0); gap=min(np.hypot(c[1]-s_[1],c[2]-s_[2]) for c in C)
    if gap<9: return im      # a cloth the colour of skin can't be told from it
    bad=(ds<dc*1.15).astype('u1'); bad=cv2.morphologyEx(bad,cv2.MORPH_OPEN,np.ones((3,3),'u1')); bad=cv2.dilate(bad,np.ones((11,11),'u1')); part=bad.mean(); say('skin in the sleeve taken out: %.1f %%'%(100*part))
    if part==0 or part>.6: return im
    m=(bad==0).astype('f'); w=np.pad(im.astype('f'),((0,0),(60,60),(0,0)),mode='wrap'); q=np.pad(m,((0,0),(60,60)),mode='wrap'); out=np.zeros_like(w); wt=np.zeros_like(q)
    for sg in(6,14,40,120): a_=cv2.GaussianBlur(q,(0,0),sg); b_=cv2.GaussianBlur(w*q[...,None],(0,0),sg); f=(wt<1)&(a_>.03); out[f]=b_[f]/a_[f][:,None]; wt[f]=1
    fill=out[:,60:-60]; fine=im.astype('f')-cv2.GaussianBlur(im.astype('f'),(0,0),4); good_=bad==0; h=im.shape[0]; ys,xs=np.where(bad>0); r=np.random.default_rng(1); gy,gx=np.where(good_); tex=np.zeros_like(fill); sh=int(.25*im.shape[1]); roll=np.roll(fine*good_[...,None],sh,1); k_=cv2.GaussianBlur(bad.astype('f'),(0,0),2)[...,None]; return np.clip(im*(1-k_)+(fill+roll)*k_,0,255).astype('u1')
def bare(b,side,m,hem,mh,good,tone,say=print,roof=None,fresh=None):
    """the arm below a sleeve that ends early: its own shape and paint, running out under the new hand. mh(y)(angle): the new arm's outline at a height of the hand's own space"""
    g=b.g; x_=1. if side=='_l' else -1.; k=b.tall/1.9; P,F=b.P,b.F; S=g.at[g.id['arm'+side]]; E=g.at[g.id['fore'+side]]; d=m['d']; up=unit(E-S); LU=np.linalg.norm(E-S); X=np.array([x_,0,0]); Zf=np.array([0,0,1.]); w=m['w']; aw=b.W[:,m['own']].sum(1); skin=good(m['lab']); armF=F[(aw[F]>.5).all(1)&skin[F].all(1)]
    t0=LU+hem-.055*k; ts=np.arange(t0,LU+w-.018,.0062*k); O=[];fr=[]
    for t in ts:
        h=sm(-.055*k,.055*k,t-LU); n=unit(up*(1-h)+d*h); c=(S+up*t) if t<LU else (E+d*(t-LU)); p=unit(X-n*(X@n)); q=unit(Zf-n*(Zf@n)-p*(Zf@p)); seg=cut(P,armF,c,n)
        if len(seg) and t>LU+hem+.006*k: x=seg.reshape(-1,3)-c; x=x[np.linalg.norm(x,axis=1)<.1*k]; c_=c+p*((x@p).min()+(x@p).max())/2+q*((x@q).min()+(x@q).max())/2 if len(x) else c*np.nan
        else: c_=c*np.nan
        O.append(c_); fr.append((c,p,q,n))
    O=np.array(O); base=np.array([f[0] for f in fr]); off=O-base; ok=np.isfinite(off[:,0]); i=np.arange(len(ts)); off=np.stack([np.interp(i,i[ok],off[ok,j]) for j in range(3)],1); hy=ts-LU-w; gone=sm(-.115*k,-.060*k,hy)[:,None]; O=base+smooth1(off,3)*(1-gone)
    a=np.linspace(0,2*np.pi,NP,endpoint=False); R=np.full((len(ts),NP),np.nan)
    for j in range(len(ts)):
        if ts[j]>LU+hem+.006*k and hy[j]<-.05*k:
            seg=cut(P,armF,O[j],fr[j][3]); 
            if len(seg)>20: R[j]=outline(seg,O[j],fr[j][1],fr[j][2],.085*k,raw=True)
    R=smooth1(even(R,.085*k,4),2.5)
    px_,qx=np.array([f[1] for f in fr]),np.array([f[2] for f in fr]); Y=O[:,None]+px_[:,None]*(R*np.cos(a))[:,:,None]+qx[:,None]*(R*np.sin(a))[:,:,None]
    A=m['A']; e=m['e']; rel=Y-e; tt=rel@d; rad=rel-tt[...,None]*d; x,z=rad@A[:,0],rad@A[:,2]; ph=np.arctan2(z,x); rn=np.hypot(x,z); goal=np.stack([mh(float(np.clip(tt[j].mean()-w,-.20,-.012)))(ph[j]) for j in range(len(ts))]); goal=smooth1(goal,3.); y_=tt-w; h=sm(-.205*k,-.060*k,y_); new=rn*(1-h)+(goal-.0016*k*sm(-.062*k,-.046*k,y_))*h; on=tt>.03; Y=np.where(on[...,None],e+tt[...,None]*d+rad*(new/np.maximum(rn,1e-9))[...,None],Y)
    if roof is not None and len(roof):                        # inside the sleeve it stays clear of the cloth
        Rf=roof.reshape(-1,3); c_=np.repeat(roof.mean(1),roof.shape[1],0); nf_=unit(Rf-c_); tr=cKDTree(Rf); _,i_=tr.query(Y.reshape(-1,3)); gap=((Rf[i_]-Y.reshape(-1,3))*nf_[i_]).sum(1).reshape(Y.shape[:2]); hid=sm(hem+.006*k,hem-.004*k,np.where((ts<LU)[:,None],(Y-S)@up-LU,(Y-E)@d)); cen_=Y.mean(1,keepdims=True); push=np.maximum(0,.0055*k-gap)*hid; push=smooth1(push,1.5); rr_=np.linalg.norm(Y-cen_,axis=2,keepdims=True); Y=cen_+(Y-cen_)*np.maximum(.4,1-push[...,None]/rr_)*(1-.30*sm(hem-.002*k,hem-.026*k,np.where((ts<LU)[:,None],(Y-S)@up-LU,(Y-E)@d)))[...,None]; say(side,'arm kept clear of its sleeve: %.1f mm at most'%(1e3*push.max()))
    ids=g.id; nb=b.W.shape[1]; along=np.maximum(0,(Y-S)@up); tU=np.clip((along-.12*k)/(.11*k),0,1); W=np.zeros(Y.shape[:2]+(nb,)); W[...,ids['arma'+side]]=1-tU; W[...,ids['armb'+side]]=tU; W=lead(Y,a,E,up,d,m,ids,side,LU,k,along,W); W/=W.sum(-1,keepdims=True)
    n_=len(Y); wrap=lambda a_:np.concatenate([a_,a_[:,:1]],1); Gd=wrap(Y); PP=Gd.reshape(-1,3); WW=wrap(W).reshape(len(PP),-1); i=np.arange(n_-1)[:,None]; j=np.arange(NP)[None]; idx=lambda i,j:i*(NP+1)+j; q4=np.stack(np.broadcast_arrays(idx(i,j),idx(i+1,j),idx(i+1,j+1),idx(i,j+1)),-1).reshape(-1,4); f_=np.r_[q4[:,[0,1,2]],q4[:,[0,2,3]]]
    nr=np.cross(PP[f_[:,1]]-PP[f_[:,0]],PP[f_[:,2]]-PP[f_[:,0]]); cen=np.repeat(O,NP+1,0)[f_[:,0]]
    if ((nr*(PP[f_[:,0]]-cen)).sum(1)).sum()<0: f_=f_[:,::-1]; nr=-nr
    Nv=np.zeros_like(PP); [np.add.at(Nv,f_[:,i_],nr) for i_ in range(3)]; Nv=Nv.reshape(n_,NP+1,3); Nv[:,0]+=Nv[:,-1]; Nv[:,-1]=Nv[:,0]; Nv=unit(Nv)
    im,v=bake(b,Gd,Nv,(aw[F]>.4).all(1),good,.0006*k,say); H,Wd=im.shape[:2]
    if fresh:      # the first of the arm under the sleeve is the arm further down once more: the old sleeve's rim was painted there
        t_=np.interp(np.linspace(0,1,H),v,hy); r_=int(np.abs(t_-(hem-w+fresh*k)).argmin()); src=np.clip(2*r_-np.arange(H),0,H-1).astype(float); I_=im.astype('f'); two=np.clip((np.arange(H)-(r_-8))/16,0,1)[:,None,None]; im=(I_[src.astype(int)]*(1-two)+I_*two); im=np.where(np.arange(H)[:,None,None]<r_+8,im,I_).astype('u1')
    # the paint runs into the new hand's own over the last hand's breadth
    hyp=np.interp(np.linspace(0,1,H),v,hy); f=sm(-.125*k,-.066*k,hyp)[:,None,None]; im=np.clip(im*(1-f)+np.asarray(tone)[None,None]*f,0,255).astype('u1')
    say(side,'bare arm: %d points from %.3f to %.3f'%(len(PP),hem,w)); return dict(P=PP,N=Nv.reshape(-1,3),W=WW,F=f_,uv=np.c_[np.tile(np.arange(NP+1)/NP,n_),np.repeat(v,NP+1)],im=im)
def go(b,side,m,hem,wr,pit,say=print,st=None):
    """m: the arm's measures (fit.measure); hem: how far down the forearm it ends; wr(angle): the wrist's outline in the hand's own directions; pit: (x,y) of the armpit"""
    g=b.g; x_=1. if side=='_l' else -1.; k=b.tall/1.9; P,F=b.P,b.F; S=g.at[g.id['arm'+side]]; E=g.at[g.id['fore'+side]]; d=m['d']; up=unit(E-S); X=np.array([x_,0,0]); Zf=np.array([0,0,1.]); pit=np.array([pit[0],pit[1],S[2]+.0*k])
    # the armhole: a plane leaning a little in toward the neck
    n0=unit(np.array([.975*x_,-.20,0])); aw=b.W[:,m['own']].sum(1); nearby=(np.abs(P[:,0])>.07*k)&(P[:,0]*x_>0)&(P[:,1]>E[1]-.5*k); coat=F[nearby[F].all(1)]; armF=F[(aw[F]>.5).all(1)]; own_=F[nearby[F].all(1)&((aw[F]>.5).all(1)|(P[F][:,:,1].min(1)>pit[1]+.025*k))]
    if st is not None:                          # whoever lies outside the armpit's line, above the elbow, is arm, whatever it was tied to
        cf=P[F].mean(1); beyond=nearby[F].all(1)&(cf[:,0]*x_>pit[0]*x_+.008*k)&(cf[:,1]>E[1]-.02*k)&(cf[:,1]<pit[1]+.03*k); armF=F[(aw[F]>.5).all(1)|beyond]; own_=F[nearby[F].all(1)&((aw[F]>.5).all(1)|beyond|(P[F][:,:,1].min(1)>pit[1]+.025*k))]
    frames=[]                                   # origin, outward, forward, pinned?, how far along (underside)
    J=17; drop_=max(.022*k,min(.085*k,np.linalg.norm(E-S)+hem-(pit-S)@up-.016*k))      # a short sleeve has less way to come round in
    for j in range(J+1):
        f=j/J; al=f**1.0; n=unit(n0*(1-sm(0,1,al))+up*sm(0,1,al)+0*X); drop=drop_*f**1.5; pv=pit+up*drop+X*0; p=unit(np.cross(n,Zf)*x_*1.0); p=p if p@(X+np.array([0,.6,0]))>0 else -p; q=Zf-n*(Zf@n)-p*(Zf@p); q=unit(q); frames.append([pv,p,q,True,n])
    t0=((frames[-1][0]-S)@up); LU=np.linalg.norm(E-S); ts=[]; t=t0
    while t<LU+hem-.0045*k: t+=(.0052 if abs(t-LU)<.06*k else .0078)*k; ts.append(t)
    ts=np.array(ts); ts=t0+(ts-t0)*(LU+hem-t0)/(ts[-1]-t0)
    for t in ts:
        h=sm(-.055*k,.055*k,t-LU); n=unit(up*(1-h)+d*h); c=(S+up*t) if t<LU else (E+d*(t-LU)); p=unit(X-n*(X@n)); q=unit(Zf-n*(Zf@n)-p*(Zf@p)); frames.append([c,p,q,False,n])
    R=[];O=[]; fars=None
    if st is not None:                          # how far it is through the arm from the armpit, where that can be seen; a hole there takes its neighbours' measure
        fars=np.full(J+1,np.nan); mid=np.full(J+1,np.nan); wide=np.full(J+1,np.nan)
        for i in range(J+1):                    # front to back: the middle of the arm is seldom where its bone is
            o,p,q,_,n=frames[i]; x=cut(P,coat if i<3 else own_,o,n).reshape(-1,3)-o; u=x@p; v=x@q; z=(u>.015*k)&(u<.13*k)&(np.abs(v)<.14*k)
            if z.sum()>20: lo,hi=np.percentile(v[z],[3,97]); mid[i]=(lo+hi)/2; wide[i]=hi-lo
        mid[wide<.75*np.nanmedian(wide)]=np.nan; i=np.arange(J+1); z=np.isfinite(mid); mid=smooth1(np.interp(i,i[z],mid[z]),2.); say(side,'middle of the arm',(mid/k).round(3)[::4],'width',(wide/k).round(3)[::4])
        for i in range(J+1): frames[i][0]=frames[i][0]+frames[i][2]*mid[i]
        for i in range(J+1):
            o,p,q,_,n=frames[i]; seg=cut(P,coat if i<3 else own_,o,n).reshape(-1,3)-o; u=seg@p; z=(np.abs(seg@q)<.03*k)&(u>.07*k)&(u<.24*k)
            if z.any(): fars[i]=np.percentile(u[z],90)
        fars[fars>1.35*np.nanmedian(fars)]=np.nan; i=np.arange(J+1); z=np.isfinite(fars); fars=smooth1(np.interp(i,i[z],fars[z]),1.5); raws=[]
        for i in range(J+1):
            o,p,q,_,n=frames[i]; raws.append(outline(cut(P,coat if i<3 else own_,o,n),o+p*fars[i]/2,p,q,.125*k,raw=True)/fars[i])
        raws=np.array(raws); a=np.linspace(0,2*np.pi,NP,endpoint=False); raws[:,np.abs(np.angle(np.exp(1j*(a-np.pi))))<.5]=np.nan; raws[raws>.95]=np.nan
        for c in range(NP):
            z=np.isfinite(raws[:,c]); raws[:,c]=np.interp(i_:=np.arange(J+1),i_[z],raws[z,c]) if z.sum()>1 else np.nan
        for i in range(J+1):                    # a sleeve's outline has no dents: the hull of what was found, closed straight across under the arm
            z=np.isfinite(raws[i])&(np.abs(np.angle(np.exp(1j*a)))<2.35); X_=np.c_[raws[i][z]*np.cos(a[z]),raws[i][z]*np.sin(a[z])]; hw=np.percentile(np.abs(X_[:,1]),90)*(.55+.15*i/J); X_=np.r_[X_[X_[:,0]>-.5],[[-.5,-hw],[-.5,hw]]]; raws[i]=hull(X_,a)
        raws=smooth1(raws,1.2)
    for i,(o,p,q,pin,n) in enumerate(frames):
        seg=cut(P,(coat if i<3 else own_) if pin else armF,o,n)
        if pin:                                 # from the armpit to the other side, and the middle of that
            x=(seg.reshape(-1,3)-o); u=x@p; v=np.abs(x@q); z=(v<.02*k)&(u>.05*k)&(u<.26*k); far=np.percentile(u[z],90) if z.any() else .2*k; far=far if fars is None else fars[i]; o=o+p*far/2; f=i/J; r=outline(seg,o,p,q,.125*k,[(np.pi,far/2,np.pi*(.36-.18*f))] if fars is None else None,harm=6,have=None if fars is None else raws[i]*far)
        else:
            if len(seg):
                x=seg.reshape(-1,3)-o; x=x[np.linalg.norm(x,axis=1)<.1*k]; o=o+p*((x@p).min()+(x@p).max())/2+q*((x@q).min()+(x@q).max())/2
            r=None
        R.append(r);O.append(o)
    O=np.array(O); nf=J+1; O[nf:]=smooth1(O[nf:],4); 
    if st is None:
        for i in range(nf,len(frames)): R[i]=outline(cut(P,armF,O[i],frames[i][4]),O[i],frames[i][1],frames[i][2],.1*k,harm=5)
    else:
        Z=even(np.array([outline(cut(P,armF,O[i],frames[i][4]),O[i],frames[i][1],frames[i][2],.1*k,raw=True) for i in range(nf,len(frames))]),.1*k,5)
        for i in range(nf,len(frames)): R[i]=Z[i-nf]
    R=np.array(R); a=np.linspace(0,2*np.pi,NP,endpoint=False); px,qx=np.array([f[1] for f in frames]),np.array([f[2] for f in frames])
    import os
    if os.environ.get('RINGS'): np.savez('g/rings%s.npz'%side,O=O,R=R,px=px,qx=qx,nf=nf,pit=pit,S=S,E=E); say('rings',side,nf,len(R)); [say(i,(O[i]/k).round(3),'r %.3f %.3f %.3f'%tuple(np.percentile(R[i]/k,[0,50,100])),'x',((O[i]+px[i]*R[i].max())/k).round(3)[0]) for i in range(0,len(R),3)]
    Y=O[:,None]+px[:,None]*(R*np.cos(a))[:,:,None]+qx[:,None]*(R*np.sin(a))[:,:,None]
    lo_=sm(pit[1]+.03*k,pit[1]-.005*k,Y[...,1]); Y[...,0]+=x_*np.maximum(0,(pit[0]*x_+.001*k)-Y[...,0]*x_)*lo_*(np.arange(len(Y))[:,None]<nf+12)      # never into his side
    w_=np.ones(len(Y)); Z=Y.copy()
    out_=sm(-.2,.6,np.cos(a))[None,:,None]
    for it in range(26):                          # even along the arm, but the first ring stays on the coat and the armpit stays where it is
        Z_=Z[1:-1]*.5+.25*(Z[:-2]+Z[2:]); Z[1:-1]=Z_ if it<3 else Z[1:-1]+(Z_-Z[1:-1])*out_*(np.arange(1,len(Z)-1)<nf+22)[:,None,None]
    Y=Z; al=np.r_[0,np.cumsum(np.linalg.norm(np.diff(O,axis=0),axis=1))]
    # toward the hand it narrows to lie round the cuff
    tl=(O-E)@d; A=m['A']; e=m['e']
    rel=Y-e; tt=rel@d; rad=rel-tt[...,None]*d; x,z=rad@A[:,0],rad@A[:,2]; ph=np.arctan2(z,x); rn=np.hypot(x,z); goal=wr(ph)+.0125*k; h=sm(hem-.15*k,hem,tt)*(tl>.03)[:,None]*(.85 if st is None else st.get('close',0)); new=np.minimum(rn,rn*(1-h)+goal*h); Y=np.where((tl>.03)[:,None,None],e+tt[...,None]*d+rad*(new/np.maximum(rn,1e-9))[...,None],Y)
    # cloth that hangs: soft folds in the bend of the elbow, a break above the hand
    Nn=unit(Y-O[:,None]); u=np.r_[[-9]*nf,ts-LU]; fr=np.maximum(0,np.sin(a)); bk=np.maximum(0,-np.sin(a)); rng=np.random.default_rng(3); dsp=np.zeros(R.shape)
    for u0,amp,ang,wd,sl in((-.040,.0026,.5,.011,.010),(-.014,.0032,.42,.010,-.008),(.014,.0030,.55,.011,.009),(.045,.0020,.35,.013,-.006),(-.085,.0016,.7,.016,.014),(.150,.0014,.75,.014,-.012),(.185,.0016,.40,.012,.008)):
        c_=u0*k+sl*k*np.cos(a-ang*np.pi); dsp+=amp*k*np.exp(-((u[:,None]-c_)/(wd*k))**2)*np.exp(-(np.angle(np.exp(1j*(a-ang*np.pi)))/1.0)**2)
        dsp-=.6*amp*k*np.exp(-((u[:,None]-c_-.013*k)/(wd*k))**2)*np.exp(-(np.angle(np.exp(1j*(a-ang*np.pi)))/1.0)**2)
    dsp+=.0022*k*np.exp(-((u[:,None]+.004*k)/(.030*k))**2)*np.exp(-(np.angle(np.exp(1j*(a-1.5*np.pi)))/.55)**2)      # the point of the elbow
    Y=Y+Nn*dsp[...,None]*(1. if st is None else st.get('folds',0.))
    if st is not None and st.get('puff'):      # gathered at the shoulder and at its band, full between
        amt,band=st['puff']; f=al/al[-1]; fl=np.clip((f-.10)/(1-.10-band),0,1); sw=np.sin(np.pi*fl**.85)**.7*(f<1-band); g_=np.cos(14*a+1.3*np.sin(3*a))[None]*np.maximum(np.exp(-((fl-.05)/.16)**2),np.exp(-((fl-.97)/.16)**2))[:,None]*(fl>0)[:,None]
        Y=Y+Nn*(amt*k*sw[:,None]*(.45+.55*sm(-.9,.5,np.cos(a)))[None]+.0016*k*g_)[...,None]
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
    W=lead(Y,a,E,up,d,m,ids,side,LU,k,along,W)
    # ── the hem: turned in, and shut behind ──
    rows=[Y]; lastO=O[-1]; rr=Y[-1]-lastO; rr-=np.outer(rr@d,d); uN=unit(rr)
    bk_=[int(np.argmin(np.abs(ln[-1].mean()-ln.mean(1)-q_*k))) for q_ in(.014,.030)]; ins=[Y[i_]-unit(Y[i_]-O2[i_])*q_*k for i_,q_ in zip(bk_,(.0052,.0068))]      # what is turned in follows the sleeve's own bend: straight on it came out at the elbow
    for dr,dt in((-.0007,.0016),(-.0022,.0020),(-.0036,.0006)): rows.append((Y[-1]+uN*dr*k+d*dt*k)[None])
    rows+=[q_[None] for q_ in ins]; c=ins[-1].mean(0); rows.append((c+(ins[-1]-c)*.02)[None]); cap0=Y[0].mean(0)+n0*.004*k; rows.insert(0,(cap0+(Y[0]-Y[0].mean(0))*.02)[None]); YY=np.concatenate(rows); W=np.concatenate([W[:1],W,np.repeat(W[-1:],6,0)]); W/=W.sum(-1,keepdims=True)
    vv=np.r_[[0],np.linalg.norm(np.diff(YY,axis=0),axis=2).mean(1).cumsum()]
    n_=len(YY); i=np.arange(n_-1)[:,None]; j=np.arange(NP)[None]; jj=(j+1); idx=lambda i,j:i*(NP+1)+j; q4=np.stack(np.broadcast_arrays(idx(i,j),idx(i+1,j),idx(i+1,jj),idx(i,jj)),-1).reshape(-1,4); f_=np.r_[q4[:,[0,1,2]],q4[:,[0,2,3]]]
    wrap=lambda a_:np.concatenate([a_,a_[:,:1]],1); PP=wrap(YY).reshape(-1,3); WW=wrap(W).reshape(len(PP),-1)
    nr=np.cross(PP[f_[:,1]]-PP[f_[:,0]],PP[f_[:,2]]-PP[f_[:,0]]); cen=np.repeat(np.concatenate([O2[:1],O2,np.repeat(O2[-1:],6,0)]),NP+1,0)[f_[:,0]]; 
    mid=(f_[:,0]>(NP+1)*min(20,len(Y)//3))&(f_[:,0]<(NP+1)*min(60,len(Y)-5))
    if ((nr*(PP[f_[:,0]]-cen)).sum(1)[mid]).sum()<0: f_=f_[:,::-1]; nr=-nr
    Nv=np.zeros_like(PP); [np.add.at(Nv,f_[:,i_],nr) for i_ in range(3)]; Nv=Nv.reshape(n_,NP+1,3); Nv[:,0]+=Nv[:,-1]; Nv[:,-1]=Nv[:,0]; Nv=unit(Nv).reshape(-1,3)
    if st is not None:
        im,v=bake(b,wrap(YY),Nv.reshape(n_,NP+1,3),(aw[b.F]>.3).all(1),st['good'],.0006*k,say); im=noskin(im,st,say); return dict(P=PP,N=Nv,W=WW,F=f_,uv=np.c_[np.tile(np.arange(NP+1)/NP,n_),np.repeat(v,NP+1)],im=im,px=None,n0=n0,o0=first.mean(0),hemring=Y[-1],hemO=lastO,rings=Y)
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
