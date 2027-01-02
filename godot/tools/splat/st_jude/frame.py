"""frame.py: what St. Jude's is put together from: walls of cut blocks with any opening in them, mouldings that run round a pointed arch, beams, leaded glass, ferns"""
import numpy as np
from things import *
import joinery as J
pi=np.pi
def fr(a,b): a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); e=(b-a)/L; n=np.array([-e[1],e[0]]); return a,e,n,np.arctan2(-e[1],e[0]),L
def pt(W_,u,y,z=0.): a,e,n,_,_=fr(*W_); c=a+e*u+n*z; return np.array([c[0],y,c[1]])
def E3(W_): _,e,n,_,_=fr(*W_); return np.array([e[0],0,e[1]]),np.array([n[0],0,n[1]])
def along(W_,u0,u1): a,e,*_=fr(*W_); return tuple(a+e*u0),tuple(a+e*u1)
def bx(R,W_,u,y,sx,sy,sz,off,sp,r=.006,**k): a,e,n,yaw,_=fr(*W_); c=a+e*u+n*off; R.box((c[0],y,c[1]),(sx,sy,sz),sp,yaw,r=r,**k)
def faces(P): du=np.diff(P,axis=1)[:-1]; dv=np.diff(P,axis=0)[:,:-1]; return np.cross(dv,du)
def put(R,P,sp,to,**k):
    """a grid of places that must be seen from the side `to` points at: a direction, or one for every place"""
    P=np.asarray(P,float); n=faces(P); t=np.asarray(to,float); t=t if t.ndim==1 else t[:-1,:-1]
    if (n*t).sum()<0: P=P[:,::-1]; k={**k,'U':1-np.asarray(k['U'])[::-1]} if k.get('U') is not None else k; k={**k,'cut':k['cut'][:,::-1]} if k.get('cut') is not None else k
    return R.add(P,sp,**k)
# ---- pointed openings: u the middle, w wide, y0 the sill, sp where the arch springs
def half(y,w,sp): y=np.asarray(y,float); return np.where(y<=sp,w/2,np.maximum(0,w*np.cos(np.arcsin(np.clip((y-sp)/w,0,1)))-w/2))
def inside(u,y,o,g=0.): return (np.abs(u-o[0])<half(y,o[1],o[3])+g)&(y>o[2]-g)&(y<o[3]+o[1]*.866+g)
def outline(o,n=12,foot=True):
    """from the left foot over the point to the right foot; and the way out of the opening at each place"""
    u,w,y0,sp=o; h=w/2; t=np.linspace(0,pi/3,n+1); L=np.stack([u+h-w*np.cos(t),sp+w*np.sin(t)],1); NL=np.stack([-np.cos(t),np.sin(t)],1); q=[(u-h,y) for y in np.linspace(y0,sp,max(2,int((sp-y0)/.5)+1))[:-1]] if foot else []
    L=np.concatenate([np.array(q).reshape(-1,2),L]); NL=np.concatenate([np.tile([[-1.,0]],(len(q),1)),NL]); NL[-1]=(0,1/np.sin(pi/6+.0001)*.62); R_=L[:-1][::-1]*[-1,1]+[2*u,0]; return np.concatenate([L,R_]),np.concatenate([NL,NL[:-1][::-1]*[-1,1]])
def sweep(R,W_,path,nor,prof,sp,**k):
    """prof: (away from the opening, out of the wall)"""
    E_,N_=E3(W_); U_=np.array([0,1.,0]); P=np.array([[pt(W_,*(p+m*o),d) for p,m in zip(path,nor)] for o,d in prof]); prof=np.asarray(prof,float); t=np.diff(prof,axis=0); s=np.concatenate([[0],np.cumsum(np.linalg.norm(t,axis=1))]); l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))])
    i=len(path)//4; m=nor[i]; g=np.array([np.cross(P[a+1,i]-P[a,i],P[a,i+1]-P[a,i]) for a in range(len(prof)-1)]); w=np.array([-( t[a,0]*0)+0 for a in range(len(t))]); side=sum(float(np.dot(g[a],N_*abs(t[a,0])+(E_*m[0]+U_*m[1])*(t[a,1])*(-1 if 0 else 1)*np.sign(1))) for a in range(len(t)))
    # a moulding goes from the opening outward: where it climbs out of the wall it looks at the opening, where it falls back it looks away
    side=sum(float(np.dot(g[a],N_*t[a,0]-(E_*m[0]+U_*m[1])*t[a,1])) for a in range(len(t)))
    if side<0: P=P[:,::-1]
    return R.add(P,sp,l[-1],s[-1],U=l/l[-1],W=s/s[-1],**k)
def blocks(R,W_,u0,u1,y0,y1,sp,keep=None,h=.68,L=1.5,out=0.,g=.006,bev=.013,seed=0,mortar=None,vary=.13,rough=.0022,step=.085,wild=.0035):
    """a wall of squared stone: each block its own, its edges worn round, set a hair forward or back. keep(u,y): where there is wall"""
    r=np.random.default_rng(seed+71); n=max(1,round((y1-y0)/h)); hh=(y1-y0)/n; E_,N_=E3(W_); A=pt(W_,0,0,0)
    def grid(a,b):
        m=[a,a+bev*.35,a+bev]; k=max(1,int(np.ceil((b-a-2*bev)/.42))); return np.array(m+list(np.linspace(a+bev,b-bev,k+1)[1:-1])+[b-bev,b-bev*.35,b])
    def cells(a,b): k=max(2,int(np.ceil((b-a-2*bev)/step))); return np.array([a,a+bev*.35,a+bev]+list(np.linspace(a+bev,b-bev,k+1)[1:-1])+[b-bev,b-bev*.35,b])
    for i in range(n):
        ya,yb=y0+i*hh+g/2,y0+(i+1)*hh-g/2; x=u0; first=True
        while x<u1-.02:
            l=L*r.uniform(.72,1.28)*(r.uniform(.35,.8) if first else 1); first=False; xe=min(u1,x+l); xe=u1 if u1-xe<.32 else xe; a,b=x+g/2,xe-g/2; x=xe
            if b-a<.03: continue
            if keep is not None:
                q,v=np.meshgrid(np.linspace(a+.004,b-.004,13),np.linspace(ya+.004,yb-.004,9)); k=keep(q,v)
                if not k.any(): continue
                whole=k.all()
            else: whole=True
            us,ys=(grid(a,b),grid(ya,yb)) if whole else (cells(a,b),cells(ya,yb)); ys=ys[::-1]; Q,V_=np.meshgrid(us,ys); d=np.minimum(np.minimum(Q-a,b-Q),np.minimum(V_-ya,yb-V_)); z=out+r.uniform(-wild,wild)-bev*np.clip(1-d/bev,0,1)**2
            ph=r.uniform(0,6.28,4); z=z+np.where(d>bev*.5,rough*(np.sin(Q*7.1+ph[0])*np.sin(V_*9.3+ph[1])+.6*np.sin(Q*17+ph[2])*np.sin(V_*14+ph[3])),0)+r.uniform(-.003,.003)*(Q-a)/(b-a)
            P=A+E_*Q[...,None]+np.array([0,1.,0])*V_[...,None]+N_*z[...,None]; c=None
            if not whole: cu,cv_=(us[1:]+us[:-1])/2,(ys[1:]+ys[:-1])/2; c=~keep(*np.meshgrid(cu,cv_))
            t=r.normal(1,vary); w=r.normal(0,.035); R.add(P,V(sp,base=sp['base']*np.clip(t,.66,1.32),tint=sp['tint']*np.array([1+w,1,1-w],'f'),rot=int(r.random()<.25)),b-a,yb-ya,U=(us-a)/(b-a),W=(yb-ys)/(yb-ya),cut=c)
    if mortar is not None:
        us,ys=np.linspace(u0,u1,max(2,int((u1-u0)/.13))+1),np.linspace(y1,y0,max(2,int((y1-y0)/.13))+1); Q,V_=np.meshgrid(us,ys); c=None
        if keep is not None: cu,cv_=np.meshgrid((us[1:]+us[:-1])/2,(ys[1:]+ys[:-1])/2); c=~(keep(cu,cv_)&keep(cu-.07,cv_-.07)&keep(cu+.07,cv_+.07)&keep(cu-.07,cv_+.07)&keep(cu+.07,cv_-.07))
        R.add(A+E_*Q[...,None]+np.array([0,1.,0])*V_[...,None]+N_*(out-bev*.9),mortar,u1-u0,y1-y0,U=(us-u0)/(u1-u0),W=(y1-ys)/(y1-y0),cut=c,smooth=False)
def skin(R,W_,u0,u1,y0,y1,sp,keep=None,out=0.,step=.11,to=None):
    """plaster: one piece, with openings"""
    us,ys=np.linspace(u0,u1,max(2,int((u1-u0)/step))+1),np.linspace(y1,y0,max(2,int((y1-y0)/step))+1); Q,V_=np.meshgrid(us,ys); E_,N_=E3(W_); P=pt(W_,0,0,0)+E_*Q[...,None]+np.array([0,1.,0])*V_[...,None]+N_*out
    if keep is None: P=P[::len(ys)-1,::len(us)-1]; return put(R,P,sp,N_,w=u1-u0,h=y1-y0)
    c=~keep(*np.meshgrid((us[1:]+us[:-1])/2,(ys[1:]+ys[:-1])/2)); return R.add(P,sp,u1-u0,y1-y0,U=(us-u0)/(u1-u0),W=(y1-ys)/(y1-y0),cut=c,smooth=False)
def pane(R,W_,o,z,sp,back=False,n=10,m=12):
    """the glass of a pointed opening, whole; its picture lies flat on it"""
    u,w,y0,s=o; top=s+w*.866; ys=np.concatenate([np.linspace(y0,s,3)[:-1],s+(top-s)*np.linspace(0,1,m+1)**.8]) if y0<s else np.linspace(y0,top,m+1); hw=half(ys,w,s); P,uv=[],[]
    for y,h in zip(ys,hw):
        for t in (-1,0,1): P.append(pt(W_,u+t*h,y,z)); uv.append((w/2+t*h,top-y))
    F=[]
    for i in range(len(ys)-1):
        for j in range(2): a=i*3+j; F+=[(a,a+1,a+4),(a,a+4,a+3)]
    F=np.array(F); E_,N_=E3(W_); P=np.array(P); nn=np.cross(P[1]-P[0],P[4]-P[0]); F=F[:,::-1] if (nn@N_<0)!=back else F; R.soup(P,uv,F,sp,w,top-y0,smooth=False)
def beam(R,p,q,w,h,sp,r=.010,up=(0,1,0)):
    p,q=np.array(p,float),np.array(q,float); l=np.linalg.norm(q-p); x=(q-p)/l; s=np.cross(x,np.array(up,float)); s=np.cross(x,np.array((1.,0,0)) if abs(x[0])<.9 else np.array((0,0,1.))) if np.linalg.norm(s)<1e-5 else s; s/=np.linalg.norm(s); u=np.cross(s,x); B=len(R.L); R.box((0,0,0),(l,h,w),sp,r=r); M=np.stack([x,u,s],1)
    for k in R.L[B:]: k['P']=k['P']@M.T+(p+q)/2
def bar3(R,p,q,r,sp,n=8): R.tube([np.array(p,float),np.array(q,float)],r,sp,n=n)
def lines(R,W_,o,z,segs,sp,w=.011,t=.006):
    """leads: strips that stand a little before the glass; segs of (u,y) to (u,y), cut where the opening ends"""
    E_,N_=E3(W_)
    for p,q in segs:
        k=np.linspace(0,1,120)[:,None]; L=np.array(p,float)*(1-k)+np.array(q,float)*k; i=np.nonzero(inside(L[:,0],L[:,1],o,.0))[0]
        if len(i)<4: continue
        a,b=pt(W_,*L[i[0]],z),pt(W_,*L[i[-1]],z); d=b-a; l=np.linalg.norm(d); d/=l; s=np.cross(d,N_); R.add(np.stack([np.stack([a+s*x+N_*y,b+s*x+N_*y]) for x,y in ((w/2,0),(w*.3,t),(-w*.3,t),(-w/2,0))])[:: 1 if np.cross(-(s),d)@N_>0 else -1],sp,l,w*1.6)
def frond(R,base,way,l,arch,sp,r,pairs=19):
    """a fern's leaf: a rib that rises and bends over, and leaflets down both sides of it, each a folded blade"""
    way=np.array([way[0],0,way[1]],float); way/=np.linalg.norm(way); s=np.array([-way[2],0,way[0]]); t=np.linspace(0,1,26); rise=arch[0]; fall_=arch[1]; C=np.array(base)+way*(l*(t*.55+.45*t**2*.9))[:,None]+np.array([0,1.,0])*((rise*np.sin(np.minimum(t*1.15,1)*pi*.62)-fall_*t**2.4)*l)[:,None]; s=s+np.array([0,r.uniform(-.2,.2),0]); T_=np.gradient(C,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True); up=np.cross(s,T_); up*=np.sign(up[:,1:2]+1e-6)
    P,uv,F=[],[],[]
    for k in range(pairs):
        q=.10+.89*k/(pairs-1); i=q*25; a=int(min(24,i)); f=i-a; c=C[a]*(1-f)+C[a+1]*f; tt=T_[a]; uu=up[a]; ll=l*.30*np.sin(pi*np.clip(q*.86+.10,0,1))**.75*(1-q*.35)*r.uniform(.9,1.1)
        for sg in (-1,1):
            d=s*sg*.93+tt*(.34+.3*q)-uu*.12; d/=np.linalg.norm(d); w_=ll*.17; dr=np.array([0,-1.,0])*ll*.22*r.uniform(.5,1.4); b=len(P); mid=c+d*ll*.5+uu*ll*.04+dr*.25; end=c+d*ll+dr
            P+=[c,mid+tt*w_,mid-tt*w_*.9+uu*0,end]; x0=.5+sg*.0; uv+=[(q,.5),(min(1,q+.03),.5+sg*.25),(max(0,q-.03),.5+sg*.25),(q,.5+sg*.48)]
            for tri in ((0,1,3),(0,3,2)): g=np.cross(P[b+tri[1]]-P[b],P[b+tri[2]]-P[b])@uu>0; F.append([b+x for x in (tri if g else tri[::-1])])
    P=np.array(P); uv=np.array(uv)*[l,.20]; F=np.array(F); R.soup(P,uv,F,sp,l,.20,smooth=False); R.soup(P-np.array([0,.0006,0]),uv,F[:,::-1],V(sp,base=sp['base']*.8),l,.20,smooth=False); R.tube(C[::3],np.linspace(.0022,.0008,len(C[::3])),V(sp,base=.05,kind='solid'),n=4)
def fern(R,x,y,z,sp,r,n=30,l=.52):
    for i in range(n): a=i*2.39996+r.uniform(-.2,.2); k=(i+.5)/n; frond(R,(x+.05*np.sin(a),y,z+.05*np.cos(a)),(np.sin(a),np.cos(a)),l*r.uniform(.78,1.05)*(.72+.38*k),(1.05-.62*k,.35+.55*k),V(sp,base=sp['base']*r.uniform(.75,1.2),tint=sp['tint']*np.array([r.uniform(.8,1.25),1,r.uniform(.7,1.1)],'f')),r)
