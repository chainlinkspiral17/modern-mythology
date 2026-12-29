"""leaf.py: trees, bushes and grass as splats: small painted dabs, each with its own place, facing, size and turn, standing in the room the set's own crowns and bushes give them.
Their greens come out of Andy's painted trees and lawns. Out: leaf.npz, wood.npz (branches), tuft.npz"""
import json,math,numpy as np,cv2,build as B
from build import G,T,W,N,keep,off,PATH
R=np.random.default_rng(11); Pn=G+'assets/concept/scenes/angles/v6_meadowlark_circle/painted/v%03d.png'
def palette(k,box,n,lo=.0):                             # colours of a painted place, against their middle
    x0,y0,x1,y1=box; q=(cv2.GaussianBlur(cv2.imread(Pn%k),(0,0),.8)[y0:y1,x0:x1,::-1].astype(np.float32)/255)**2.2; q=q.reshape(-1,3); l=q@np.array([.3,.6,.1]); q=q[(q[:,1]>=q[:,2]*.95)&(l>lo)]; q=q[R.integers(0,len(q),n)]; return q/np.median(q@np.array([.3,.6,.1]))
def hash_(t): return sum((i+3)*ord(c) for i,c in enumerate(t))
def norm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def tube(pts,rad,seg=5):
    pts=np.array(pts,float); d=np.gradient(pts,axis=0); d=norm(d); a=norm(np.cross(d,[.31,.2,.93])); b=np.cross(d,a); t=np.arange(seg)/seg*2*np.pi; r=np.array(rad)[:,None,None]; V=pts[:,None]+(a[:,None]*np.cos(t)[None,:,None]+b[:,None]*np.sin(t)[None,:,None])*r; n=len(pts); F=[]
    for i in range(n-1):
        for j in range(seg): p,q=i*seg+j,i*seg+(j+1)%seg; F+=[[p,q,p+seg],[q,q+seg,p+seg]]
    return V.reshape(-1,3)[np.array(F)]
WOOD=[];LEAF=[];OUT=[0]
def leaves(c,rad,flat,n,size,out,kind):                 # n dabs round c
    d=norm(R.normal(size=(n,3))); r=rad*R.random(n)**(1/2.2); p=c+d*r[:,None]*np.array([1,flat,1]); nr=norm(d*.55+np.array(out)*.5+np.array([0,.75,0])+R.normal(size=(n,3))*.55); LEAF.append(np.column_stack([p,nr,size*R.uniform(.7,1.25,n),R.random(n)*6.2832,np.full(n,kind)]))
def trunk(o,tr,fork,near):                              # a foot that spreads into roots, ridges that wander up and part into the limbs
    if near: WOOD.append(tube(np.array([[0,-.2,0],[.0,.06,0],[.03,fork*.3,.02],[.01,fork*.7,.0],[0,fork+.05,0]])+o,[tr*2.0,tr*1.45,tr*1.08,tr*.98,tr*.9],7)); return
    seg=72; hh=np.linspace(-.12,fork+.12,64); a=np.arange(seg)/seg*2*np.pi; foot=np.exp(-np.maximum(hh,0)/.16); root=1+.55*foot[:,None]*(1+.55*np.sin(a*5+1.1)+.3*np.sin(a*3)); rid=.050*np.abs(np.sin(a*9+1.3*np.sin(hh*2.1)[:,None]+.8*np.sin(hh[:,None]*5.3+a[None]*2)))**.6+.018*np.sin(a*23+hh[:,None]*7)*np.sin(hh*9)[:,None]; top=(1+.36*np.exp(-np.maximum(fork-.16-hh,0)/.34)[:,None]*(1+.5*np.sin(a*4+.6)))*np.sqrt(np.clip(1-np.clip((hh-fork+.18)/.30,0,1)**2,1e-4,1))[:,None]; R_=tr*.98*root*top*(1-.10*np.clip(hh/fork,0,1))[:,None]*(.94+rid); V=np.stack([R_*np.cos(a)+.03*np.sin(hh*1.7)[:,None],np.repeat(hh[:,None],seg,1),R_*np.sin(a)],-1)+o; W_=np.roll(V,-1,1); WOOD.append(np.concatenate([np.stack([V[:-1],V[1:],W_[:-1]],2).reshape(-1,3,3),np.stack([W_[:-1],V[1:],W_[1:]],2).reshape(-1,3,3)]))
def limb(pts,rad,seed):                                  # a thick limb seen up close: round, its bark in ridges that run along it, knuckles where it bends
    from scipy.interpolate import CubicSpline
    pts=np.array(pts,float); u=np.linspace(0,1,len(pts)); w=np.linspace(0,1,40); C_=CubicSpline(u,pts)(w); r=np.interp(w,u,rad)*(1+.05*np.sin(w*17+seed)+.04*np.sin(w*31+seed*2)); d=norm(np.gradient(C_,axis=0)); a=norm(np.cross(d,[.31,.2,.93])); b=np.cross(d,a); t=np.arange(30)/30*2*np.pi; k=1-.055+.075*np.abs(np.sin(t*6+1.2*np.sin(w*9+seed)[:,None]+.7*np.sin(w[:,None]*21+t[None]*2)))**.7; V=C_[:,None]+(a[:,None]*np.cos(t)[None,:,None]+b[:,None]*np.sin(t)[None,:,None])*(r[:,None]*k)[...,None]; W_=np.roll(V,-1,1); return np.concatenate([np.stack([V[:-1],W_[:-1],V[1:]],2).reshape(-1,3,3),np.stack([W_[:-1],W_[1:],V[1:]],2).reshape(-1,3,3)])
def bole(p,r,seg,seed,foot=0.):                          # a stretch of trunk or limb: bark in ridges that wander along it; foot: it spreads into roots at its start
    p=np.array(p,float); d=norm(np.gradient(p,axis=0)); a=[norm(np.cross(d[0],[.31,.2,.93]))]
    for q in d[1:]: v=a[-1]-q*(a[-1]@q); a.append(v/np.linalg.norm(v))     # the ridges run on without a twist
    a=np.array(a); b=np.cross(d,a); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))][:,None]; t=np.arange(seg)/seg*2*np.pi; k=np.ones((len(p),seg))
    if seg>=16: k=.93+.095*np.abs(np.sin(t*7+1.3*np.sin(l*2.3+seed)+.8*np.sin(l*5.3+t[None]*2+seed)))**.65+.022*np.sin(t*19+l*9)*np.sin(l*11+seed)+.045*np.sin(t*2+l*1.1+seed)
    if foot: y=np.clip(l/foot,0,1); k=k*(1+.62*np.exp(-y*4.2)*(1+.50*np.sin(t*5+1.1+seed)+.30*np.sin(t*3+seed)))
    V=p[:,None]+(a[:,None]*np.cos(t)[None,:,None]+b[:,None]*np.sin(t)[None,:,None])*(np.asarray(r)[:,None]*k)[...,None]; W_=np.roll(V,-1,1); return np.concatenate([np.stack([V[:-1],W_[:-1],V[1:]],2).reshape(-1,3,3),np.stack([W_[:-1],W_[1:],V[1:]],2).reshape(-1,3,3)])
def oak(o,tips,tr,low,near,seed):
    """Andy's oaks (paintings 16, 18, 8): a leaning, tapering trunk with a spread foot, a low uneven fork, limbs that bend and fork again, thinner each time, out to every clump of leaves.
    Each fork grows out of the wood below it: the branch starts inside its parent, along it, as thick as it, and turns away."""
    r=np.random.default_rng(seed); tips=np.array(tips); scale=lambda n: max(.0085,tr*.88*(n/len(tips))**.49)
    def way(p,d,q,e,n,w):                               # from p, leaving along d, to q, arriving along e; it wanders on the way
        t=np.linspace(0,1,n)[:,None]; L_=np.linalg.norm(q-p); c=(2*t**3-3*t*t+1)*p+(t**3-2*t*t+t)*d*L_*1.05+(-2*t**3+3*t*t)*q+(t**3-t*t)*e*L_*.85; s1,s2=norm(np.cross(d,[.3,.2,.9])),norm(np.cross(d,[.9,.1,.2])); f1,f2=r.uniform(3.5,6.5,2); u=np.sin(np.pi*t); return c+u*L_*w*(np.sin(t*f1+r.uniform(0,6))*s1+np.sin(t*f2+r.uniform(0,6))*s2)
    def lay(c,r0,r1,swell,s_,foot=0.):
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; rad=r0+(r1-r0)*(l/l[-1])**.9
        if near==0 and r1>.045: k_=np.clip((l-l[-1]+r1*1.25)/(r1*1.25),0,1); rad=rad*(1-.42*k_*k_*(3-2*k_))
        if swell: rad=np.maximum(rad,swell*1.0*np.exp(-(l/(swell*3.4))**2)+rad*(1-np.exp(-(l/(swell*3.4))**2)))
        if swell and near==0 and swell>.10: u_=np.clip(l/(swell*1.0),0,1); rad=rad*(.72+.28*u_*u_*(3-2*u_))      # it starts under the bark of the wood below and swells out as that draws in: no ledge
        seg=(30 if r0>.11 else 20 if r0>.055 else 8 if r0>.022 else 4) if near==0 else (10 if r0>.08 else 6 if r0>.03 else 3); WOOD.append(bole(c+o,rad,seg,s_,foot))
    def grow(ix,p,d,rp,deep):
        g=tips[ix]; n=len(ix); m=g.mean(0); rr=scale(n); st=p-d*rp*(2.0 if near==0 and rp>.05 else .85)
        if n==1: L_=np.linalg.norm(g[0]-st); lay(way(st,d,g[0],norm(norm(g[0]-p)*.8+[0,.25,0]+r.normal(size=3)*.35),max(4,int(L_/(.16 if near==0 else .4))),.030),min(rr*1.5,rp*.95),.005,min(rp*.55,.03),r.random()*9); return
        far_=np.linalg.norm(g-p,axis=1).min(); L_=np.linalg.norm(m-p); step=np.clip(L_*r.uniform(.30,.52),.35,1.9) if n>3 else L_*.55; aim=norm(norm(m-p)+d*.35+r.normal(size=3)*[.20,.08,.20]); q=p+aim*step; e=norm(aim*.7+norm(m-q)*.5+r.normal(size=3)*.16)
        if deep==0: q,e=p,d                           # the trunk itself parts
        else: lay(way(st,d,q,e,max(5,int(step/(.075 if near==0 and rr>.05 else .15 if near==0 else .35))),.045),rr,rr*.95,rp if deep<7 else rp*.7,r.random()*9)
        # part it in two: a big share that goes on and a smaller one that turns off
        v=norm(g-q); best=None
        for _ in range(5):
            a,b=v[r.integers(n)],v[r.integers(n)]
            for _ in range(5):
                k=(v@a)>(v@b)
                if k.all() or not k.any(): break
                a,b=norm(v[k].mean(0)),norm(v[~k].mean(0))
            if k.all() or not k.any(): continue
            sh=min(k.mean(),1-k.mean()); sc=-abs(sh-.36)-.35*(a@b)
            if best is None or sc>best[0]: best=(sc,k)
        k=best[1] if best is not None else np.arange(n)<n//2
        for s_ in (k,~k): grow(ix[s_],q,e,rp if deep==0 else rr*.95,deep+1)
    lean=r.uniform(0,6.28); la=np.array([np.cos(lean),0,np.sin(lean)]); top=np.array([0,low,0])+la*low*.10; up=norm(np.array([0,1.,0])+la*.16); c=way(np.array([0,-.18,0]),norm(np.array([0,1.,0])+la*.02),top,up,44 if near==0 else 9,.020); lay(c,tr*1.10,tr*.86,0,seed*.7,1.5)
    grow(np.arange(len(tips)),top,up,tr*.86,0)
def tree(x,z,h,rings,limbs,near):
    rg=np.array(rings,float)/100; hs=rg[:,0]; n=rg.shape[1]-3; o=np.array([x,0,z],float)
    def reach(y,a):                                     # the crown's room at that height, that way (Blender y = -z)
        i=np.clip(np.searchsorted(hs,y)-1,0,len(hs)-2); t=np.clip((y-hs[i])/(hs[i+1]-hs[i]),0,1); k=(a%(2*np.pi))/(2*np.pi)*n; k0=np.floor(k).astype(int)%n; f=k-np.floor(k); q=lambda j: rg[j,3+k0]*(1-f)+rg[j,3+(k0+1)%n]*f; c=rg[i,1:3]*(1-t)[:,None]+rg[i+1,1:3]*t[:,None]; return q(i)*(1-t)+q(i+1)*t,c
    lo,hi=hs[0],hs[-1]; tr=.16*(h/9)+.02; fork=max(1.,lo*.8); m={0:26000,1:7000,2:2200}[near]*0+{0:30000,1:12000,2:4000}[near]
    y=R.uniform(lo,hi+.1,m); a=R.random(m)*2*np.pi; re,c=reach(y,a); rr=re*np.sqrt(R.uniform(.12,1.02,m)); X=np.column_stack([c[:,0]+np.cos(a)*rr,y,-(c[:,1]+np.sin(a)*rr)]); depth=np.minimum(rr/np.maximum(re,.1),1); keep_=R.random(m)<np.where(depth>.6,1,.45); X=X[keep_]; X*=1; bump=np.sin(X[:,0]*1.7+x)*np.sin(X[:,2]*1.9+z)+np.sin(X[:,1]*2.3+X[:,0]*1.1); X=X[(depth[keep_]<.62)|(bump>-.05)]; X=X+np.where((depth[keep_]>.85)[(depth[keep_]<.62)|(bump>-.05),None],1,0)*0
    gap={0:.86,1:.95,2:1.1}[near]*(h/9)**.5; C=[]
    for p in X:                                         # clumps, not nearer to each other than that
        if not C or np.min(np.sum((np.array(C)-p)**2,1))>gap*gap: C.append(p)
        if len(C)>520: break
    C=np.array(C); mid=np.array([0,(lo*.6+hi*.4),0]); 
    base=[np.array([0,fork-.05,0])]; L=[]
    for q in limbs: e=np.array([q[0],q[2],-q[1]],float); flat_=np.array([e[0],0,e[2]]); b0=np.array([0,fork-(.95 if near==0 else .42),0])+flat_/max(np.linalg.norm(flat_),.1)*tr*(.12 if near==0 else .30); k=np.array([e[0]*.30,fork+(e[1]-fork)*.52,e[2]*.30]); t=np.linspace(0,1,8)[:,None]; c_=(1-t)**2*b0+2*t*(1-t)*k+t*t*e; c_+=np.cumsum(R.normal(size=(8,3))*.05,0)*t; L.append(c_); near==2 and WOOD.append(tube(c_+o,np.linspace(tr*.66,tr*.16,8),5))
    Lp=np.concatenate(L)
    if near==2: trunk(o,tr,fork,near)
    tips=[]
    for p in C:
        q_=np.hypot(p[0],p[2])/max(np.abs(X[:,[0,2]]).max(),1); f_=(p[1]-lo)/max(hi-lo,1)
        if near<2 and q_<.52 and f_<.42: continue       # open underneath: his oaks show their limbs
        if near<2:
            j=np.argmin(np.sum((Lp-p)**2,1)+np.maximum(Lp[:,1]-p[1]+.1,0)*2); q=Lp[j]; k=(p+q)/2+np.array([0,.15,0])+R.normal(size=3)*.12; t=np.linspace(0,1,5)[:,None]; tips.append(p)
        nl={0:620,1:220,2:60}[near]; leaves(p+o,gap*R.uniform(.42,.86),.55,nl,{0:.050,1:.076,2:.138}[near],norm(p-mid),0)
    if near<2: oak(o,tips,(.23 if near==0 else .20)*(h/9)**.7,1.85+.25*np.sin(x*3.1),near,int(abs(x*7+z*13)))
def bush(c,rx,ry,rz,n,size,flowers=0):
    d=norm(R.normal(size=(n,3))); d[:,1]=np.abs(d[:,1])*.98-.12; d=norm(d); lump=1+.13*np.sin(d[:,0]*7+c[0]*5)*np.sin(d[:,2]*8+c[2])+.08*np.sin(d[:,1]*11); r=R.uniform(.72,1.03,n)*lump; p=c+d*r[:,None]*np.array([rx,ry,rz]); p[:,1]=np.maximum(p[:,1],.03); nr=norm(d*.9+np.array([0,.45,0])+R.normal(size=(n,3))*.6); LEAF.append(np.column_stack([p,nr,size*R.uniform(.7,1.25,n),R.random(n)*6.2832,np.where(R.random(n)<flowers,2,1)]))
if __name__=='__main__':
    for t in json.load(open(G+'tools/blender/_props/deep_ranch_crowns.json')):
        x,z=t[0],-t[1]; x+=next((d_ for k_,d_ in B.MOVED_TREE.items() if abs(k_-x)<.1),0); d=off(np.array([[x,z]],float))[0]; near=0 if d<8 else (1 if d<32 else 2)
        if x<-121: continue
        tree(x,z,t[2],t[3],t[4],near)
    # bushes: the set's own, one blob after another
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    s=B.srgb(B.C)
    for i,nm in enumerate(list(N)+['*']):
        if nm!='*' and (not keep[i] or not (nm.endswith('_Yard') or nm=='Yard_Bushes')): continue
        q=T[(W==i)&(s[:,1]>s[:,0]*1.1)&(s[:,1]>s[:,2]*1.1)] if nm!='*' else T[np.concatenate(B.BUSH)]; 
        if len(q)==0: continue
        k=np.unique(np.round(q.reshape(-1,3)/.004).astype(np.int64)@np.array([73856093,19349663,83492791]),return_inverse=True)[1].reshape(-1,3); nc,lab=connected_components(coo_matrix((np.ones(2*len(k)),(np.r_[k[:,0],k[:,1]],np.r_[k[:,1],k[:,2]])),shape=(k.max()+1,)*2),directed=False); l=lab[k[:,0]]; bb=np.array([[*q[l==c].reshape(-1,3).min(0),*q[l==c].reshape(-1,3).max(0)] for c in range(nc)]); ct=(bb[:,:3]+bb[:,3:])/2; sz=(bb[:,3:]-bb[:,:3])/2
        used=np.zeros(nc,bool)
        for c in np.argsort(-sz.prod(1)):               # the big blob and the lumps in it are one bush
            if used[c]: continue
            g=(np.abs(ct-ct[c])<sz[c]*1.05).all(1)&~used; used|=g; lo_,hi_=bb[g,:3].min(0),bb[g,3:].max(0); c_=np.array([(lo_[0]+hi_[0])/2,0,(lo_[2]+hi_[2])/2]); e=(hi_-lo_)/2; gone_=not B.PL.free(c_[None],max(e[0],e[2])*.95)[0]
            if gone_: OUT[0]+=1; continue
            if any((not Y_['keep']) and abs(q_[0])<B.PL.HOMES[h_]['W']+1.2 and -.3<q_[2]<2.2 for h_,Y_ in B.YD.YARDS.items() for q_ in (B.PL.inn(h_,c_[None])[0],)): continue      # this yard is planted anew (yards.py)
            d=off(c_[None,[0,2]])[0]; n=int((5200 if d<9 else 1800 if d<25 else 450)*min(3.,(e[0]*e[1]*2+.1)*2)); c_[1]=max(lo_[1],0)+hi_[1]*.40; bush(c_,e[0]*1.04,(hi_[1]-c_[1])*1.0,e[2]*1.15,n,.030 if d<9 else .05 if d<25 else .10,.03 if (int(c_[0]*7)%3==0) else 0)
    # the woods beyond, as crowns of big dabs over the set's own ribbon
    for nm,n,sz in (('FarTrees_Near',70000,.42),('FarTrees_Far',36000,.95)):
        q=B.S.glb(G+'assets/3d/locales/meadowlark_circle.glb')[0]; q=q[W[:len(q)]==N.index(nm)]; q=q[q.mean(1)[:,0]>-70]; a=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1); j=R.choice(len(q),n,p=a/a.sum()); u=np.sort(R.random((n,2)),1); p=q[j,0]*u[:,:1]+q[j,1]*(u[:,1:]-u[:,:1])+q[j,2]*(1-u[:,1:]); nr=norm(np.cross(q[j,1]-q[j,0],q[j,2]-q[j,0])); nr*=np.where(nr[:,1:2]<-.2,-1,1); bump=np.sin(p[:,0]*1.9)*np.sin(p[:,2]*2.3)+np.sin(p[:,0]*.9+p[:,1]*1.3); p=p+nr*(R.uniform(-.8,.6,n)+bump*.35)[:,None]*sz; LEAF.append(np.column_stack([p,norm(nr+R.normal(size=(n,3))*.5),sz*R.uniform(.6,1.2,n),R.random(n)*6.28,np.full(n,3)]))
    n=26000; fx=R.uniform(-50,24,n); w=R.random(n); e_=np.abs(R.normal(size=n)); fz=np.where(w<.40,-3.42+e_*.10-.05,np.where(w<.62,-4.99+e_*.05-.03,np.where(w<.70,-3.72-R.random(n)*1.25,np.where(w<.80,-5.05-R.random(n)*4.,np.where(w<.92,3.42-e_*.11,R.uniform(-3.3,-1.4,n)))))); fy=np.where((fz<-3.55),.080,.0)+np.where(fz<-5.03,.06,.010); clump=np.sin(fx*1.3)+np.sin(fx*.37+2)+np.sin(fx*4.1+fz)+R.normal(size=n)*.9; ok=clump>np.where(w<.62,.1,.9); n=ok.sum(); LEAF.append(np.column_stack([fx[ok],fy[ok],fz[ok],norm(np.column_stack([R.normal(size=n)*.38,np.ones(n),R.normal(size=n)*.38])),R.uniform(.018,.044,n),R.random(n)*6.28,np.full(n,4)]))
    L=np.concatenate(LEAF); k=L[:,8].astype(int); low=(L[:,1]<2.3)&((k!=4)|(np.abs(L[:,2])>5.03)); bad=np.zeros(len(L),bool); bad[low]=~B.PL.free(L[low][:,:3],.02); L=L[~bad]; k=k[~bad]; LEAF.clear()
    YL,YW=B.YD.growth(tube,lambda c: off(c[None,[0,2]])[0]); ok_=B.PL.free(YL[:,:3],.0)|(YL[:,1]>2.05); print('planted by hand',len(YL),'dabs,',(~ok_).sum(),'trimmed at a walk or a drive'); YL=YL[ok_]; WOOD+=YW
    for h_,H_ in B.PL.HOMES.items():                     # the plant in the pot by the door
        pc_=B.YD.YARDS[h_]['porch']
        if pc_ is None: continue
        c_=B.PL.out(h_,np.array([H_['door']+B.FH.POT[0],.55,B.FH.POT[2]])); g_=B.YD.Green(hash_(h_),tube); d_=off(c_[None,[0,2]])[0]; g_.many=1. if d_<14 else .4; g_.big=1. if d_<14 else 1.6; g_.shrub(c_,.20,.36,pc_[0],900,.028,pc_[1],.10,.028,stems=False); YL=np.concatenate([YL]+g_.L)
    L=np.concatenate([L]+LEAF); k=L[:,8].astype(int); col=np.zeros((len(L),3))
    pt=palette(18,(500,60,980,330),len(L)); pb=palette(3,(300,570,1300,700),len(L)); base={0:(.040,.118,.040),1:(.045,.122,.036),2:(.42,.10,.16),3:(.040,.060,.030),4:(.210,.088,.036)}
    for i in range(5): m=k==i; l=(pt if i in(0,3) else pb)[m]@np.array([.3,.6,.1]); hue=(pt if i in (0,3) else pb)[m]/np.maximum(l[:,None],1e-3); g=np.array([.3,.6,.1])@np.array(base[i]); col[m]=np.array(base[i])*np.clip(l,.3,3)[:,None]**.35*np.clip(hue/np.median(hue,0),.6,1.6)**.5
    tree_=(k==0)&(L[:,1]>1.8); cl_=np.sin(L[:,0]*2.3+L[:,2]*1.1)*np.sin(L[:,1]*2.9+L[:,0]*.7)+np.sin(L[:,2]*3.1); am_=tree_&(R.random(len(L))<np.clip(.10+.13*cl_,.02,.34)); lu_=np.clip(col[am_]@np.array([.3,.6,.1])/.085,.5,1.7); col[am_]=np.array([.165,.092,.022])*lu_[:,None]      # his oaks have amber in them, in patches
    L=np.concatenate([L,YL[:,:9]]); k=L[:,8].astype(int); col=np.concatenate([col,YL[:,9:12]])
    np.savez('leaf.npz',P=L[:,:3].astype(np.float32),N=L[:,3:6].astype(np.float32),S=L[:,6].astype(np.float32),A=L[:,7].astype(np.float32),K=k.astype(np.uint8),C=col.astype(np.float32)); wd=np.concatenate(WOOD); np.savez('wood.npz',T=wd.astype(np.float32)); print('bushes that stood in the way of a door, a walk or a drive, left out:',OUT[0]); print('leaves',np.bincount(k),'branch triangles',len(wd))
