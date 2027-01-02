"""the hand's paint: what every hand has (creases, nails, knuckles, the paler palm) as a factor on a person's own skin, and the small relief as a normal map. Everything from places on the hand itself"""
from where import *
import numpy as np, cv2, hm, rig
from hm import ALL,LONG,jid
from scipy.ndimage import gaussian_filter, map_coordinates
SZ=(1024,1280)      # high, wide
def atlas():
    T=hm.R['VT'].astype(float).copy(); arm=T[:,1]>.5; H=T[~arm]; mn,mx=H.min(0),H.max(0); s=(1024-24)/(mx-mn).max(); T[~arm]=(H-mn)*s+12
    A=T[arm]; mn,mx=A.min(0),A.max(0); s=(250-20)/(mx-mn).max(); T[arm]=(A-mn)*s+[1034,12]; return T            # in dots, y up
TX=atlas()
def raster(V,T,F,FT):
    """for every dot of the paint its place on the surface"""
    h,w=SZ; out=np.full((h,w,V.shape[1]),np.nan)
    for f,ft in zip(F,FT):
        for tri in((0,1,2),(0,2,3)):
            p=T[ft[list(tri)]]; v=V[f[list(tri)]]; x0,y0=np.floor(p.min(0)-1).astype(int); x1,y1=np.ceil(p.max(0)+1).astype(int); xs,ys=np.meshgrid(np.arange(max(x0,0),min(x1+1,w)),np.arange(max(y0,0),min(y1+1,h)))
            d=(p[1]-p[0]); e=(p[2]-p[0]); D=d[0]*e[1]-d[1]*e[0]
            if abs(D)<1e-9: continue
            q=np.stack([xs+.5,ys+.5],-1)-p[0]; b=(q[...,0]*e[1]-q[...,1]*e[0])/D; c=(d[0]*q[...,1]-d[1]*q[...,0])/D; a=1-b-c; m=(a>-.02)&(b>-.02)&(c>-.02); out[ys[m],xs[m]]=a[m][:,None]*v[0]+b[m][:,None]*v[1]+c[m][:,None]*v[2]
    return out
def normals(V,F):
    N=np.zeros_like(V); n=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]); [np.add.at(N,F[:,i],n) for i in range(4)]; return N/np.linalg.norm(N,axis=1,keepdims=True)
def noise(P,f,seed=0):
    """smooth noise in space, -1..1"""
    r=np.random.default_rng(seed); g=r.standard_normal((32,32,32)); g=gaussian_filter(g,1,mode='wrap'); g/=g.std()*2; q=(P*f).reshape(-1,3).T; return map_coordinates(g,q,order=1,mode='wrap').reshape(P.shape[:-1])
sm=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def make():
    L,G=hm.hand(hm.person(1,.55,.5,.5),.2); S=hm.S2@hm.S1; V=S@L; T=hm.ST2@(hm.ST1@TX); N=normals(V,hm.F2); W=rig.weights(S); A=np.c_[V,N,W]; I=raster(A,T,hm.F2,hm.FT2); ok=~np.isnan(I[...,0]); I=np.nan_to_num(I)
    P,Nn,W=I[...,:3],I[...,3:6],I[...,6:]; r=rig.Rig(G); h,w=SZ; M=np.ones((h,w,3)); H=np.zeros((h,w)); wi=lambda b:W[...,rig.I[b]]
    mm=1e-3; palm=sm(-.25,.55,Nn[...,2]); back=1-palm; fine=noise(P,900,1); mid=noise(P,260,2); big=noise(P,90,3)
    fing=sum(wi(f'fi_{f}{i}') for f in ALL for i in(1,2,3)); bodyw=1-fing
    def mul(k,c): 
        for i in range(3): M[...,i]*=1-k*(1-c[i])
    mul(palm*.9,(1.07,1.06,1.06)); mul(palm*.5*sm(-.2,.6,mid*0+.5),(1.05,.97,.96))
    info={}
    for f in ALL:
        Q=r.P[f]; own=sum(wi(f'fi_{f}{i}') for i in(1,2,3)); own=own/np.maximum(sum(sum(wi(f'fi_{g}{i}') for i in(1,2,3)) for g in ALL),1e-6)*(own>.02); s=.75 if f=='pinky' else 1.15 if f=='thumb' else .95
        # the finger's own palm side from the nail: outward normals near the tip, on the back
        ends=Q[3]; d3=(Q[3]-Q[2])/np.linalg.norm(Q[3]-Q[2])
        for j in(0,1,2,3):
            a=Q[min(j,2)]; b=Q[min(j,2)+1]; u=(b-a)/np.linalg.norm(b-a)
            if j in(1,2): u0=(Q[j]-Q[j-1])/np.linalg.norm(Q[j]-Q[j-1]); u=(u+u0)/np.linalg.norm(u+u0)
            n=rig.normal(f,u) if f!='thumb' else thumb_palm(Q,V,N,W,S); n=n-u*(n@u); n/=np.linalg.norm(n); q=P-Q[j]; t=(q@u)/mm/s; pal=Nn@n; side=np.cross(u,n); ac=(q@side)/mm/s
            if j in(1,2):
                # the creases inside, where it folds
                for o,dp in(((-1.1,1.),(1.0,.8)) if j==1 and f!='thumb' else ((0.,.8),)):
                    l=np.exp(-((t-o-.5*mid-.05*ac**2*.2)/.42)**2)*sm(-.15,.5,pal)*own; H-=.34*dp*l; mul(l*.30*dp,(.74,.60,.56))
                k=sm(.0,.75,-pal)*own*(sm(.55,.9,own)*sm(16,11,np.abs(ac)*s) if f=='thumb' else 1); reach=5.2 if j==1 else 3.; env=np.exp(-(t/reach)**2)*k
                # knuckle skin: fine folds across, bowed away from the joint
                ph=t*(2*np.pi/1.75)+np.sign(t)*-.0*ac+.10*ac**2*np.sign(t+.01)*.35+1.6*mid+.8*fine; l=np.clip(np.cos(ph),0,1)**4; H-=.17*l*env*(1 if j==1 else .7); mul(l*env*.28,(.72,.6,.56)); mul(np.exp(-(t/(reach*1.25))**2)*k*.55,(.99,.83,.79))
            if j==0 and f!='thumb':
                k=sm(.1,.8,-pal)*np.exp(-((t/8)**2+(ac/7)**2)); mul(k*.5,(1.,.84,.80))
                # where the finger begins, inside
                l=np.exp(-((t-19*(.85 if f=='pinky' else 1)-.6*mid)/.45)**2)*sm(-.1,.5,pal)*own; H-=.28*l; mul(l*.26,(.74,.60,.56))
        # the end of it: a blush, and the nail
        u=d3; n=rig.normal(f,u) if f!='thumb' else thumb_palm(Q,V,N,W,S); n=n-u*(n@u); n/=np.linalg.norm(n); side=np.cross(u,n); q=P-Q[3]; t=(q@u)/mm/s; ac=(q@side)/mm/s; pal=Nn@n; info[f]=(u,n,side,Q[3],s)
        mul(own*sm(-16,-1,t)*.5*sm(-.3,.4,pal),(1.03,.88,.86))
        M[...]=M; np.nan_to_num(M,copy=False)
        I_=dict(t=t,ac=ac,pal=pal,own=own); info[f+'_']=I_
    # the palm's lines
    k=.2/.2046; xy=P[...,:2]/k
    def line(pts,wide,deep,col=.4):
        pts=np.array(pts,float); u=np.linspace(0,1,60); n=len(pts)-1; C=sum(np.outer(np.math.comb(n,i)*(1-u)**(n-i)*u**i if False else comb(n,i)*(1-u)**(n-i)*u**i,pts[i]) for i in range(n+1)); d=np.full((h,w),9.); e=np.zeros((h,w))
        for i in range(len(C)-1):
            a,b=C[i],C[i+1]; v=b-a; t=np.clip(((xy-a)@v)/(v@v),0,1); x=np.linalg.norm(xy-a-t[...,None]*v,axis=-1); z=x<d; d[z]=x[z]; e[z]=(u[i])
        taper=sm(0,.12,e)*(1-.75*sm(.6,1,e)); l=np.exp(-((d/mm+.25*fine)/wide)**2)*sm(.1,.6,Nn[...,2])*(fing<.75)*taper; H[...]-=deep*.8*l; mul(l*col*.62,(.74,.60,.56))
    from math import comb
    line([(-.046,.083),(-.02,.079),(.006,.083),(.016,.103)],.62,.30); line([(.045,.086),(.02,.078),(-.008,.066),(-.036,.046)],.58,.27); line([(.045,.084),(.008,.076),(-.004,.040),(.006,.006)],.66,.32); line([(.002,.02),(-.006,.05),(-.004,.07),(.0,.09)],.45,.12,.2)
    for y,d in((-.004,.25),(.002,.2)): l=np.exp(-((P[...,1]-y*1-.0008*mid)/mm/.5)**2)*sm(.0,.6,Nn[...,2]); H-=d*.7*l; mul(l*.2,(.76,.64,.6))
    # veins and sinews on the back, faint
    bk=sm(.2,.8,-Nn[...,2])*bodyw*sm(.008,.03,P[...,1])
    for f in LONG:
        a=np.array([.002,.012]); b=r.P[f][0][:2]; v=b-a; t=np.clip(((P[...,:2]-a)@v)/(v@v),0,1.05); x=np.linalg.norm(P[...,:2]-a-t[...,None]*v,axis=-1)/mm; H+=.55*np.exp(-(x/1.9)**2)*bk*sm(.15,.6,t)*(1-.0*t)
    ve=np.abs(noise(P*[1,.45,1],75,7)); v_=np.exp(-(ve/.075)**2)*bk*sm(.0,.5,big*.5+.5); H+=.30*v_; mul(v_*.20,(.86,.93,.98))
    M*=(1+.030*mid+.022*big)[...,None]; H+=.020*fine+.03*mid*back; mul(sm(.0,1.2,big+.4)*.25,(1.02,.95,.94))
    # nails last: they lie over all that
    for f in ALL:
        o=info[f+'_']; t,ac,pal,own=o['t'],o['ac'],o['pal'],o['own']; info[f+'_']=None; wd=NAIL[f][1]; t0,t1=NAIL[f][0],NAIL[f][2]
        rx=np.abs(ac)/wd; round_=t0+1.9*rx**2*1.0; end=t1-.9*rx**2; inn=sm(-.25,.25,t-round_)*sm(-.25,.35,end-t)*(1-sm(.92,1.04,rx))*(own>.5)*(pal<.12); rim=np.exp(-((t-round_)/.55)**2)*(rx<1.12)*(pal<0)*(own>.5)+np.exp(-((rx-1.03)/.09)**2)*(t>t0)*(t<t1)*(pal<.1)*(own>.5)
        moon=sm(1.,-.2,t-round_-1.3+.0*ac)*inn*(rx<.75)*(1 if f in('thumb','index','middle') else .6); free=sm(-.15,.25,t-(t1-1.25-.25*rx**2*0))*inn
        for i,c in enumerate((1.10,.98,.97)): M[...,i]=M[...,i]*(1-inn)+inn*c*(1+.02*mid)
        mul(moon*.5,(1.10,1.13,1.13)); M[...]=M*(1-free[...,None]*.75)+free[...,None]*.75*np.array([1.16,1.22,1.22]); H[...]=H*(1-inn)+inn*(.10+.02*np.cos(ac*9)); H-=.30*np.clip(rim,0,1)*(1-inn); mul(np.clip(rim,0,1)*.45,(.80,.62,.60))
    return M,H,ok,P,(V,N,T)
NAIL={'index':(-12.9,5.6,1.2),'middle':(-13.3,5.9,1.2),'ring':(-12.7,5.6,1.2),'pinky':(-12.2,5.3,1.2),'thumb':(-14.3,6.4,1.0)}      # from the tip's joint point: where it grows out, half its width, where it ends
_tp=None
def thumb_palm(Q,V,N,W,S):
    """the thumb's own palm side: away from its nail. The nail is the flattest patch of its end"""
    global _tp
    if _tp is None:
        u=(Q[3]-Q[2])/np.linalg.norm(Q[3]-Q[2]); w=rig.weights(S)[:,rig.I['fi_thumb3']]; k=(w>.9)&(((V-Q[3])@u)>-.011)&(((V-Q[3])@u)<-.002); n=N[k]-np.outer(N[k]@u,u); n/=np.linalg.norm(n,axis=1,keepdims=True); best=max((np.exp(-((1-n@d)/.03)**2).sum(),tuple(d)) for d in n[::3]); _tp=-np.array(best[1])
    return _tp
def relief(H,P,ok,T_px_mm):
    """height in mm to a normal map (y up)"""
    return H
if __name__=='__main__':
    M,H,ok,P,_=make(); print('thumb palm',_tp,M.min(),M.max(),H.min(),H.max())
    # fill round the islands so that no seam shows
    def fill(X):
        X=X.copy(); m=ok.copy(); 
        for _ in range(10):
            k=cv2.blur(m.astype('f'),(3,3)); Y=cv2.blur(np.where(m[...,None] if X.ndim==3 else m,X,0).astype('f'),(3,3)); z=(~m)&(k>0); X[z]=(Y[z].T/k[z]).T; m|=z
        X[~m]=X[ok].mean(0); return X
    M=fill(M); H=fill(H)
    # dots per millimetre, there: from the places themselves
    dPx=np.linalg.norm(np.gradient(P,axis=1),axis=-1)*1000; s=np.median(dPx[ok]); print('mm a dot',s)
    gy,gx=np.gradient(gaussian_filter(H,.6)); n=np.dstack([-gx/s,-gy/s,np.ones_like(H)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    np.savez_compressed(WORK+'/hand_paint.npz',M=M.astype('f2'),N=n.astype('f2'),ok=ok)
    cv2.imwrite(WORK+'/hand_M.png',np.clip(M[::-1,:,::-1]*190,0,255).astype('u1')); cv2.imwrite(WORK+'/hand_N.png',np.clip(n[::-1,:,::-1]*127.5+127.5,0,255).astype('u1'))
