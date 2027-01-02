"""plaster.py: old walls. Brick laid course by course, a coat of brown mortar on it, a skin of ochre plaster over that, and holes where both have come away: each layer with its own broken edge.
  broken(R,a,b,H,holes,patches,...)   a wall from a to b (x,z), seen from in front with a on the left; holes (u0,u1,y0,y1); patches (u,y,ru,ry,seed)"""
import numpy as np
from kit import S,V
pi=np.pi
def inside(P,Q):
    """which of the points P lie in the closed line Q"""
    x,y=P[:,0:1],P[:,1:2]; a,b=Q,np.roll(Q,-1,0); c=(a[:,1]>y)!=(b[:,1]>y); t=a[:,0]+(y-a[:,1])*(b[:,0]-a[:,0])/np.where(np.abs(b[:,1]-a[:,1])<1e-12,1e-12,b[:,1]-a[:,1]); return ((c&(x<t)).sum(1)%2)>0
def clip(Q,L,H):
    for ax,lim,sg in ((0,0,1),(0,L,-1),(1,0,1),(1,H,-1)):
        out=[]
        for p,q in zip(Q,np.roll(Q,-1,0)):
            a,b=(p[ax]-lim)*sg,(q[ax]-lim)*sg
            if a>=0: out.append(p)
            if (a>=0)!=(b>=0): out.append(p+(q-p)*a/(a-b))
        Q=np.array(out)
    k=np.linalg.norm(Q-np.roll(Q,1,0),axis=1)>1e-5; return Q[k]
def ragged(u,y,ru,ry,seed,n=150):
    """where plaster lets go: now along a course, now across it, and never smooth"""
    r=np.random.default_rng(seed); t=np.linspace(0,2*pi,n,endpoint=False); d=np.ones(n)
    for k,a in ((2,.10),(3,.11),(5,.08),(8,.055),(13,.035),(21,.026),(34,.018),(55,.012)): d+=a*np.sin(k*t+r.uniform(0,6.28))*r.uniform(.5,1.4)
    d+=r.normal(0,.012,n); q=np.abs(np.cos(t))**2.6+np.abs(np.sin(t))**2.6; d=d/q**(1/2.6); P=np.stack([u+ru*d*np.cos(t),y+ry*d*np.sin(t)],1); P[:,1]+=.10*ry*np.sin(P[:,1]/.0745*2*pi)*.35; return P
def inward(Q,L,H,lo,hi,r):
    """the same line a little further in, more in one place than another; where it meets the wall's end it stays"""
    t=np.roll(Q,-1,0)-np.roll(Q,1,0); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-12; A=.5*np.sum(Q[:,0]*np.roll(Q[:,1],-1)-np.roll(Q[:,0],-1)*Q[:,1]); n=np.stack([-t[:,1],t[:,0]],1)*np.sign(A); m=len(Q); w=np.zeros(m); s=np.arange(m)/m*2*pi
    for k in (3,7,12,19,31): w+=np.sin(k*s+r.uniform(0,6.28))*r.uniform(.3,1.)
    w=(w-w.min())/(w.max()-w.min()+1e-9); edge=(Q[:,0]<1e-4)|(Q[:,0]>L-1e-4)|(Q[:,1]<1e-4)|(Q[:,1]>H-1e-4); return Q+n*((lo+(hi-lo)*w)*~edge)[:,None]
def tri(V_,E):
    import bpy; from mathutils.geometry import delaunay_2d_cdt as D; from mathutils import Vector
    v,_,f,*_r=D([Vector(map(float,p)) for p in V_],[tuple(map(int,e)) for e in E],[],0,1e-6); return np.array([[p.x,p.y] for p in v]),np.array([q for q in f if len(q)==3])
def broken(R,a,b,H,holes,patches,skin,coat,brick,mortar,seed=1,cell=.085,thick=(.005,.013)):
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); e=(b-a)/L; n=np.array([-e[1],e[0]]); r=np.random.default_rng(seed); at=lambda uy,z:np.stack([a[0]+e[0]*uy[...,0]+n[0]*z,uy[...,1],a[1]+e[1]*uy[...,0]+n[1]*z],-1); yaw=np.arctan2(-e[1],e[0])
    Q=[clip(ragged(*p),L,H) for p in patches]; ph=r.uniform(0,6.28,8)
    def wave(p): u,y=p[:,0],p[:,1]; return .0011*np.sin(u*3.1+ph[0]+1.3*np.sin(y*2.2+ph[1]))+.0009*np.sin(y*4.3+ph[2]+u*1.7)+.0006*np.sin(u*9.7+y*6.1+ph[3])+.0004*np.sin(u*17.+ph[4])*np.sin(y*19.+ph[5])
    P,E=[],[]
    def line(q,closed=True): k=len(P); P.extend(q); m=len(q); E.extend([(k+i,k+(i+1)%m) for i in range(m if closed else m-1)])
    def rect(u0,u1,y0,y1):
        c=[(u0,y0),(u1,y0),(u1,y1),(u0,y1)]; o=[]
        for p,q in zip(c,c[1:]+c[:1]): p,q=np.array(p),np.array(q); m=max(1,int(np.linalg.norm(q-p)/.12)); o+=[p+(q-p)*i/m for i in range(m)]
        return o
    line(rect(0,L,0,H)); [line(rect(*h)) for h in holes]; [line(q) for q in Q]
    g=np.stack(np.meshgrid(np.arange(cell/2,L,cell),np.arange(cell/2,H,cell)),-1).reshape(-1,2); g+=r.uniform(-.3,.3,g.shape)*cell; P.extend(g[(g[:,0]>.01)&(g[:,0]<L-.01)&(g[:,1]>.01)&(g[:,1]<H-.01)])
    v,f=tri(P,E); c=v[f].mean(1); keep=np.ones(len(f),bool)
    for h in holes: keep&=~((c[:,0]>h[0])&(c[:,0]<h[1])&(c[:,1]>h[2])&(c[:,1]<h[3]))
    for q in Q: keep&=~inside(c,q)
    f=f[keep]; d=v[f]; flip=np.cross(np.c_[d[:,1]-d[:,0],np.zeros(len(d))],np.c_[d[:,2]-d[:,0],np.zeros(len(d))])[:,2]<0; f[flip]=f[flip][:,::-1]
    u_,i_=np.unique(f,return_inverse=True); f=i_.reshape(-1,3); v=v[u_]; lift=np.zeros(len(v))
    for q in Q: dd=np.sqrt(((v[:,None]-q[None])**2).sum(-1)).min(1); lift=np.maximum(lift,.0022*np.exp(-(dd/.022)**2))
    R.soup(at(v,wave(v)+lift),np.stack([v[:,0],H-v[:,1]],1),f,skin,L,H)
    for q,p in zip(Q,patches):
        rr=np.random.default_rng(p[4]+77); q=q if .5*np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1])>0 else q[::-1]; q2=inward(q,L,H,.003,.024,rr); q1=inward(q,L,H,.0005,.003,rr); q3=inward(q2,L,H,.001,.005,rr); z0=wave(q)+.0022; c=lambda A:np.concatenate([A,A[:1]]); G=np.stack([at(c(x),c(z)) for x,z in ((q,z0),(q1,z0*.4-thick[0]*.9),(q2,z0*0-thick[0]-.0012*rr.random(len(q))),(q3,z0*0-thick[0]-thick[1]))]); R.add(G[::-1],coat)
        lo,hi=q.min(0)-.02,q.max(0)+.02; lo=np.maximum(lo,[0,0]); hi=np.minimum(hi,[L,H]); z=-thick[0]-thick[1]-.0085; o=at(np.array([[lo[0],hi[1]]]),z)[0]; R.flat(o,(e[0]*(hi[0]-lo[0]),0,e[1]*(hi[0]-lo[0])),(0,-(hi[1]-lo[1]),0),mortar)
        cy,bl=.0745,.222; 
        for j in range(int(lo[1]/cy),int(hi[1]/cy)+1):
            y=(j+.5)*cy
            for i in range(int(lo[0]/bl)-1,int(hi[0]/bl)+2):
                u=(i+.5+(.5 if j%2 else 0))*bl; h=np.array([[u+s*bl*.48,y+t*cy*.42] for s in (-1,-.5,0,.5,1) for t in (-1,0,1)]); m=inside(h,q)
                if not m.any(): continue
                x0,x1=max(u-bl/2+.005,0),min(u+bl/2-.005,L)
                if x1-x0<.02: continue
                k=int(rr.integers(16)); cr=(k%4/4+.004,k//4/4+.008,(k%4+1)/4-.004,(k//4+1)/4-.008); w=(x1-x0)/(bl-.01); cr=(cr[0],cr[1],cr[0]+(cr[2]-cr[0])*w,cr[3]); c_=a+e*(x0+x1)/2+n*(z+.0005*rr.normal()); sp=V(brick,base=brick['base']*rr.uniform(.72,1.25),crop=cr,tint=brick['tint']*rr.uniform(.93,1.07,3)); side=V(brick,base=brick['base']*.75,crop=(cr[0],cr[1],cr[2],cr[1]+.03))
                R.box((c_[0],y+rr.normal(0,.0008),c_[1]),(x1-x0,cy-.0105,.018+rr.uniform(-.002,.003)),side,yaw,r=.0045,sides='ZxXyY',specs={'Z':sp},rough=.0006,n=2)
def bricks(R,a,b,y0,y1,holes,brick,mortar,seed=1,low=True,cy=.0745,bl=.222,step=.006):
    """a bare brick wall, every brick a shape of its own (low: only its face and a rounded edge)"""
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); e=(b-a)/L; n=np.array([-e[1],e[0]]); yaw=np.arctan2(-e[1],e[0]); rr=np.random.default_rng(seed); R.wall(a-n*step,b-n*step,y0,y1,mortar,holes)
    for j in range(int((y1-y0)/cy)+1):
        y=y0+(j+.5)*cy
        if y+cy/2>y1+.01: break
        for i in range(-1,int(L/bl)+2):
            u=(i+.5+(.5 if j%2 else 0))*bl; spans=[(max(u-bl/2+.005,0),min(u+bl/2-.005,L))]
            for h in holes:
                if h[2]-.01<y<h[3]+.01: spans=[s for t in spans for s in ((t[0],min(t[1],h[0])),(max(t[0],h[1]),t[1])) if s[1]-s[0]>.02]
            for x0,x1 in spans:
                if x1-x0<.02: continue
                k=int(rr.integers(16)); cr=(k%4/4+.004,k//4/4+.008,(k%4+1)/4-.004,(k//4+1)/4-.008); w=(x1-x0)/(bl-.01); cr=(cr[0],cr[1],cr[0]+(cr[2]-cr[0])*w,cr[3]); c=a+e*(x0+x1)/2+n*(-.006+.0012*rr.normal()); R.box((c[0],y,c[1]),(x1-x0,cy-.0105,.014),V(brick,base=brick['base']*rr.uniform(.72,1.25),crop=cr,tint=brick['tint']*rr.uniform(.93,1.07,3)),yaw,r=.004,sides='Z')
