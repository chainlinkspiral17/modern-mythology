"""kit.py: real things for a room (draft 1, 2026-12-30): books one can walk past, jars, plates, pots, pillows, trailing plants, each a shape of its own with its own colour.

Andy: "Never do this: fake a 3D set with flat 2D pictures"; "we are not painting the 3d sets with the splats and art". A shelf of books that was one block wearing a
painting of books smears from the side. So the books are books. Colours and habits are read off his paintings; the drawing on spines, cloth and wood is one sheet (sheet.py).

  k = Kit(); k.box(...); k.book(...); k.lathe(...); k.vine(...); k.save('solid.npz')
Corners: P place, N way, UV on the sheet, T tint (linear colour the sheet is multiplied by), S how much a breath of air moves it."""
import numpy as np
from sheet import CELL

def lin(h):
    c=np.array([int(h[i:i+2],16) for i in (0,2,4)])/255. if isinstance(h,str) else np.asarray(h,float); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def rot(ax=0,ay=0,az=0):
    ca,sa,cb,sb,cc,sc=np.cos(ax),np.sin(ax),np.cos(ay),np.sin(ay),np.cos(az),np.sin(az)
    return np.array([[cb,0,sb],[0,1,0],[-sb,0,cb]])@np.array([[1,0,0],[0,ca,-sa],[0,sa,ca]])@np.array([[cc,-sc,0],[sc,cc,0],[0,0,1]])

class Kit:
    def __init__(s,seed=1): s.p,s.n,s.uv,s.t,s.s,s.f=[],[],[],[],[],[]; s.c=0; s.R=np.eye(3); s.at=np.zeros(3); s.r=np.random.default_rng(seed); s.marks=[]
    def place(s,at,R=None): s.at=np.asarray(at,float); s.R=np.eye(3) if R is None else R; return s
    def add(s,P,N,UV,F,tint,sway=0.):
        P=np.asarray(P,float)@s.R.T+s.at; N=np.asarray(N,float)@s.R.T; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); n=len(P)
        t=np.broadcast_to(np.asarray(tint,float),(n,3)); s.p.append(P); s.n.append(N); s.uv.append(np.asarray(UV,float)); s.t.append(t.copy()); s.s.append(np.broadcast_to(np.asarray(sway,float),(n,)).copy()); s.f.append(np.asarray(F,int)+s.c); s.c+=n
    # a flat side from a over u and v, cut fine enough for light to lie on it; the sheet's cell over it, or as many metres of it as it is long
    def side(s,a,u,v,cell,tint,step=.05,metres=None,flip=False,jit=0.,uvbox=None,sway=0.):
        a,u,v=(np.asarray(q,float) for q in (a,u,v)); lu,lv=np.linalg.norm(u),np.linalg.norm(v)
        if lu<1e-5 or lv<1e-5: return
        nu,nv=max(1,int(np.ceil(lu/step))),max(1,int(np.ceil(lv/step))); U,V=np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1)); U,V=U.ravel(),V.ravel(); P=a+U[:,None]*u+V[:,None]*v; n=np.cross(u,v); n/=np.linalg.norm(n); n=-n if flip else n
        x0,y0,x1,y1=CELL[cell]
        if uvbox: q=uvbox; x0,y0,x1,y1=x0+(x1-x0)*q[0],y0+(y1-y0)*q[1],x0+(x1-x0)*q[2],y0+(y1-y0)*q[3]
        if metres:                                        # a cell that is so many metres wide: a random window of it, the long way along the longer side
            w=metres; ou,ov=s.r.random(2); du,dv=min(lu/w,1.),min(lv/w,1.); fu,fv=ou*(1-du)+U*du,ov*(1-dv)+V*dv
            if lv>lu: fu,fv=ov*(1-dv)+V*dv,ou*(1-du)+U*du
        else: fu,fv=U,1-V
        i=np.arange((nu+1)*(nv+1)).reshape(nv+1,nu+1); A,B,C,D=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel(); F=np.r_[np.c_[A,B,C],np.c_[A,C,D]]; F=F[:,::-1] if flip else F
        s.add(P,np.tile(n,(len(P),1)),np.c_[x0+(x1-x0)*fu,y0+(y1-y0)*fv],F,tint,sway)
    def box(s,lo,hi,cell='wood',tint=(1,1,1),step=.05,metres=1.2,skip='',tints=None):
        lo,hi=np.asarray(lo,float),np.asarray(hi,float); x,y,z=hi-lo; X,Y,Z=np.eye(3)*[x,y,z]; g=lambda k: tint if tints is None or k not in tints else tints[k]
        for k,a,u,v in (('-x',lo,Z,Y),('+x',lo+X+Z,-Z,Y),('-z',lo+X,-X,Y),('+z',lo+Z,X,Y),('+y',lo+Y+Z,X,-Z),('-y',lo,X,Z)):
            if k not in skip.split(): s.side(a,u,v,cell,g(k),step,metres)
    # a book standing on y=0, its spine to +z, from x=0 to w; h high, d deep
    def book(s,w,h,d,spine,cover,tint=(1,1,1),step=.045):
        c=np.asarray(cover,float); t=min(.0028,w*.12); r=min(w*.28,.006); a=np.linspace(-np.pi/2,np.pi/2,7); x0,y0,x1,y1=CELL[spine]
        xs=w/2+np.sin(a)*w/2; zs=np.cos(a)*r; ny=max(2,int(h/step)); Y=np.linspace(0,h,ny+1); P=np.array([[x,y,z] for y in Y for x,z in zip(xs,zs)]); N=np.array([[np.sin(q)*.9,0,np.cos(q)+.25] for y in Y for q in a]); UV=np.array([[x0+(x1-x0)*x/w,y1-(y1-y0)*y/h] for y in Y for x in xs]); m=len(a)
        F=[]; 
        for i in range(ny):
            for j in range(m-1): p=i*m+j; F+=[[p,p+1,p+m+1],[p,p+m+1,p+m]]
        s.add(P,N,UV,F,tint)
        s.side([0,0,-d],[0,0,d],[0,h,0],'cloth',c,step,.5); s.side([w,0,0],[0,0,-d],[0,h,0],'cloth',c,step,.5)
        s.side([w,0,-d],[-w,0,0],[0,h,0],'pages',lin('cdbf9f'),step,uvbox=(0,0,1,min(1,w/.05)))                   # its fore edge, to the back of the shelf
        s.side([t,h-.003,0],[w-2*t,0,0],[0,0,-d+.003],'pages',lin('cdbf9f'),step,uvbox=(0,0,min(1,w/.05),1))       # the top of its pages lies a little under the covers
        for q in (0,w-t): s.side([q,h,0],[t,0,0],[0,0,-d],'cloth',c*.9,.2,.5)
        for q,fl in ((t,False),(w-t,True)): s.side([q,h-.003,0],[0,0,-d],[0,.003,0],'cloth',c*.8,.2,.5,flip=not fl)
    # turned things: [(radius, height, tint or None), …] round the y axis
    def lathe(s,prof,cell='glaze',tint=(1,1,1),seg=22,turns=1.,smooth=True,squash=1.,wob=0.):
        pr=[(q[0],q[1]) for q in prof]; tn=[np.asarray(tint,float) if len(q)<3 or q[2] is None else np.asarray(q[2],float) for q in prof]; pr=np.array(pr,float); a=np.linspace(0,2*np.pi,seg+1); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))]; L/=L[-1]; d=np.gradient(pr,axis=0); nn=np.c_[d[:,1],-d[:,0]]; nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9); x0,y0,x1,y1=CELL[cell]; P,N,UV,T=[],[],[],[]
        for i in range(len(pr)):
            for j,q in enumerate(a):
                k=1+wob*np.sin(q*3+i); P.append([pr[i,0]*np.cos(q)*k,pr[i,1],pr[i,0]*np.sin(q)*k*squash]); N.append([nn[i,0]*np.cos(q),nn[i,1],nn[i,0]*np.sin(q)]); fu=(j/seg*turns)%1.0 if j<seg or turns%1 else 1.; UV.append([x0+(x1-x0)*fu,y1-(y1-y0)*L[i]]); T.append(tn[i])
        m=seg+1; F=[]
        for i in range(len(pr)-1):
            for j in range(seg): p=i*m+j; F+=[[p,p+m,p+m+1],[p,p+m+1,p+1]]
        s.add(P,N,UV,F,np.array(T))
    # a plate, lying on y=0, its middle at 0; its drawing seen from above
    def plate(s,r,cell,tint=(1,1,1),seg=30,deep=.16):
        pr=np.array([(0,.10*deep),(.35,.10*deep),(.60,.14*deep),(.68,.40*deep),(.98,1.0*deep),(1.,.96*deep),(.70,.26*deep),(.50,.0),(0,.0)])*r; a=np.linspace(0,2*np.pi,seg+1); d=np.gradient(pr,axis=0); nn=np.c_[-d[:,1],d[:,0]]; nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9); x0,y0,x1,y1=CELL[cell]; P,N,UV=[],[],[]
        for i in range(len(pr)):
            u=1. if i<6 else .10
            for q in a: P.append([pr[i,0]*np.cos(q),pr[i,1],pr[i,0]*np.sin(q)]); N.append([nn[i,0]*np.cos(q),nn[i,1],nn[i,0]*np.sin(q)]); k=pr[i,0]/r*.49*(1 if i<6 else 0)+(0 if i<6 else .22); UV.append([x0+(x1-x0)*(.5+k*np.cos(q)),y0+(y1-y0)*(.5+k*np.sin(q))])
        m=seg+1; F=[]
        for i in range(len(pr)-1):
            for j in range(seg): p=i*m+j; F+=[[p,p+m,p+m+1],[p,p+m+1,p+1]]
        s.add(P,N,UV,F,tint)
    def mug(s,r,h,tint,cell='glaze',turn=0.,base=None):
        s.lathe([(0,.003),(r*.9,0),(r*.98,h*.06),(r,h*.5),(r*.98,h*.96),(r*.96,h),(r*.90,h*.98),(r*.88,h*.3),(0,h*.12)],cell,tint,20); a=np.linspace(-1.35,1.35,9); c,s_=np.cos(turn),np.sin(turn); x=r*.94+np.cos(a)*h*.30; s.tube(np.c_[x*c,h*.52+np.sin(a)*h*.30,x*s_],h*.055,cell,tint,6)
    def jug(s,r,h,tint,cell='glaze',turn=0.,spout=True):
        s.lathe([(0,.002),(r*.62,0),(r*.72,h*.03),(r,h*.34),(r*.94,h*.52),(r*.60,h*.76),(r*.58,h*.84),(r*.68,h*.98),(r*.66,h),(r*.52,h*.84),(0,h*.7)],cell,tint,24); a=np.linspace(-1.3,1.5,10); c,s_=np.cos(turn),np.sin(turn); x=r*.72+np.cos(a)*r*.62; s.tube(np.c_[x*c,h*.62+np.sin(a)*h*.26,x*s_],h*.035,cell,tint,6)
        if spout: k=s.at.copy(); s.at=s.at+s.R@np.array([-c*r*.62,h*.95,-s_*r*.62]); s.ball(r*.20,cell,tint,(1.2,.55,.8),8,10); s.at=k
    def basket(s,w,h,d,tint,handle=True,step=.04):      # wicker, open above, its rim plaited
        for a,u,v in (([-w/2,0,d/2],[w,0,0],[0,h,.012]),([w/2,0,-d/2],[-w,0,0],[0,h,-.012]),([w/2,0,d/2],[0,0,-d],[.012,h,0]),([-w/2,0,-d/2],[0,0,d],[-.012,h,0])): s.side(a,u,v,'weave',tint,step,.55); s.side(np.array(a)*[.9,1,.9]+[0,.01,0],np.array(u)*.9,v,'weave',np.array(tint)*.55,step,.55,flip=True)
        s.box([-w/2,.004,-d/2],[w/2,.012,d/2],'weave',np.array(tint)*.6,.08,.55); q=[(-w/2-.012,h,d/2+.012),(w/2+.012,h,d/2+.012),(w/2+.012,h,-d/2-.012),(-w/2-.012,h,-d/2-.012),(-w/2-.012,h,d/2+.012)]
        for A,B in zip(q[:-1],q[1:]): t=np.linspace(0,1,12)[:,None]; P=np.array(A)*(1-t)+np.array(B)*t; s.tube(P+np.c_[t*0,np.sin(t*40)*.002,t*0],.009,'bark',np.array(tint)*.9,6)
        if handle: a=np.linspace(0,np.pi,14); s.tube(np.c_[np.cos(a)*w*.5,h+np.sin(a)*h*.75,a*0],.008,'bark',np.array(tint)*.9,6)
    # a door or a drawer's front with a panel, its face to +z, from 0,0 to w,h
    def panel(s,w,h,cell,tint,knob=None,rail=.055,t=.02,raised=True):
        s.box([0,0,-t],[rail,h,0],cell,tint,.06,.9,'-z'); s.box([w-rail,0,-t],[w,h,0],cell,tint,.06,.9,'-z'); s.box([rail,0,-t],[w-rail,rail,0],cell,tint,.06,.9,'-z -x +x'); s.box([rail,h-rail,-t],[w-rail,h,0],cell,tint,.06,.9,'-z -x +x')
        b=.028; a0,a1,b0,b1=rail,w-rail,rail,h-rail; z=-.012
        if raised and w>.16 and h>.16:
            s.side([a0+b,b0+b,-.003],[a1-a0-2*b,0,0],[0,b1-b0-2*b,0],cell,tint,.06,.9)
            for q in range(4):                             # the slopes round it
                c=[(a0,b0),(a1,b0),(a1,b1),(a0,b1)]; e=[(a0+b,b0+b),(a1-b,b0+b),(a1-b,b1-b),(a0+b,b1-b)]; A,B,C,D=c[q],c[(q+1)%4],e[(q+1)%4],e[q]; P=np.array([[*A,z],[*B,z],[*C,-.003],[*D,-.003]]); n=np.cross(P[1]-P[0],P[3]-P[0]); x0,y0,x1,y1=CELL[cell]; s.add(P,np.tile(n,(4,1)),[[x0+.01,y0+.02],[x0+.01,y0+.12],[x0+.02,y0+.12],[x0+.02,y0+.02]],[[0,1,2],[0,2,3]],np.asarray(tint)*.92)
        else: s.side([a0,b0,z],[a1-a0,0,0],[0,b1-b0,0],cell,tint,.06,.9)
        if knob: k=s.at.copy(); s.at=k+s.R@np.array([knob[0],knob[1],.018]); s.ball(.015,'metal',lin('9a7a48')/.45,n=8,m=12); s.at=k+s.R@np.array([knob[0],knob[1],.006]); s.ball(.007,'metal',lin('7a5a34')/.45,n=5,m=8); s.at=k
    def tube(s,pts,rad,cell='bark',tint=(1,1,1),seg=6,sway=0.):
        Q=np.asarray(pts,float); rad=np.broadcast_to(rad,(len(Q),)); d=np.gradient(Q,axis=0); d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9); ref=np.where(np.abs(d[:,1:2])>.9,[[1.,0,0]],[[0,1.,0]]); a=np.cross(d,ref); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(d,a); th=np.linspace(0,2*np.pi,seg+1); n=a[:,None]*np.cos(th)[None,:,None]+b[:,None]*np.sin(th)[None,:,None]; P=Q[:,None]+n*rad[:,None,None]; x0,y0,x1,y1=CELL[cell]; m=seg+1; U=np.tile(x0+(x1-x0)*np.linspace(0,1,m),(len(Q),1)); V=np.tile((y0+(y1-y0)*np.linspace(0,1,len(Q)))[:,None],(1,m)); F=[]
        for i in range(len(Q)-1):
            for j in range(seg): p=i*m+j; F+=[[p,p+1,p+m+1],[p,p+m+1,p+m]]
        s.add(P.reshape(-1,3),n.reshape(-1,3),np.c_[U.ravel(),V.ravel()],F,tint,np.repeat(np.broadcast_to(sway,(len(Q),)),m))
    # one leaf: its stem's end at p, the tip toward d, its face toward n; a fold down the middle and a tip that hangs
    def leaf(s,p,d,n,size,tint,kind='heart',sway=0.,cell='leaf',wide=None):
        d=np.asarray(d,float); d/=np.linalg.norm(d); n=np.asarray(n,float); n=n-d*(n@d); n/=max(np.linalg.norm(n),1e-9); a=np.cross(d,n)
        O={'heart':[(-.10,.0),(-.20,.30),(-.06,.50),(.18,.52),(.45,.40),(.72,.20),(1.0,0)],'long':[(0,.03),(.12,.18),(.32,.27),(.55,.26),(.78,.15),(1.,0)],'round':[(0,.05),(.1,.36),(.4,.52),(.75,.42),(1.,0)]}[kind]
        O=np.array(O); w=1. if wide is None else wide; k=len(O); mid=np.c_[np.clip(O[:,0],0,1),np.zeros(k)]; hang=lambda x: -.16*np.clip(x,0,1)**2; P,N,UV=[],[],[]; x0,y0,x1,y1=CELL[cell]
        for sg in (-1,1):
            for q in range(k):
                P.append(p+d*O[q,0]*size+a*sg*O[q,1]*w*size+n*(O[q,1]*.22+hang(O[q,0]))*size); N.append(n-a*sg*.45+d*.10*O[q,0]); UV.append([.5+sg*O[q,1]*.92,1-np.clip((O[q,0]+.2)/1.2,0,1)])
        for q in range(k): P.append(p+d*mid[q,0]*size+n*hang(mid[q,0])*size); N.append(n+d*.10*mid[q,0]); UV.append([.5,1-np.clip((mid[q,0]+.2)/1.2,0,1)])
        F=[]
        for sg,o in ((0,0),(1,k)):
            for q in range(k-1): A,B,C,D=2*k+q,2*k+q+1,o+q+1,o+q; F+=[[A,D,C],[A,C,B]] if sg else [[A,C,D],[A,B,C]]
        UV=np.array(UV); s.add(P,N,np.c_[x0+(x1-x0)*UV[:,0],y0+(y1-y0)*UV[:,1]],F,tint,sway)
    # a trailing stem from p that finds its way down: leaves right and left of it, smaller to the end; `out` is the way into the room
    def vine(s,p,length,out,wall=None,size=.06,every=.034,greens=None,drift=(0,0),first=None,kind='heart',curl=.012):
        out=np.asarray(out,float); out/=np.linalg.norm(out); g=greens; Q=[np.asarray(p,float)]; v=np.asarray(first if first is not None else out*.55+np.array([0,-.25,0]),float); st=.012; side=np.cross([0,1.,0],out); ph=s.r.random()*6; L=0
        while L<length:
            v=v*.86+np.array([0,-1.,0])*.14+side*(np.sin(L*9+ph)*.03+drift[0]*.02)+out*(np.sin(L*7+ph*2)*.018+drift[1]*.02); v/=np.linalg.norm(v); q=Q[-1]+v*st
            if wall is not None: q=wall(q)
            Q.append(q); L+=st
        Q=np.array(Q); m=len(Q); s.tube(Q[::3] if m>9 else Q,np.linspace(.0024,.0012,len(Q[::3] if m>9 else Q)),'bark',lin('5a5a2a'),4,np.linspace(0,1,len(Q[::3] if m>9 else Q))**1.5*min(1.,length))
        L=.02; sg=1
        while L<length-.004:
            i=min(int(L/st),m-2); u=L/length; t=Q[i+1]-Q[i]; t/=np.linalg.norm(t); z=size*(1.-.45*u)*s.r.uniform(.72,1.2); sd=side*sg*s.r.uniform(.5,1.1)+out*s.r.uniform(.15,.9); pet=Q[i]+sd*z*.45+np.array([0,.004,0]); d=sd*.45+np.array([0,-1.,0])*s.r.uniform(.5,1.2)+side*s.r.normal(0,.2); n=out*s.r.uniform(.6,1.2)+np.array([0,1.,0])*s.r.uniform(.1,.8)+side*s.r.normal(0,.45); c=g[s.r.integers(len(g))]*s.r.uniform(.75,1.2); sw=u**1.5*min(1.,length)
            s.tube([Q[i],(Q[i]+pet)/2+out*.004,pet],.0010,'bark',lin('66702f'),3,sw); s.leaf(pet,d,n,z,c,kind,sw); L+=every*s.r.uniform(.7,1.3)*(1.-.25*u); sg=-sg
        return Q
    # a cushion: w along x, h along y, thick along z, filled and a little crumpled
    def pillow(s,w,h,th,cell,tint=(1,1,1),n=22,pw=.62,rough=.006,uv=1.):
        u=np.linspace(-1,1,n); U,V=np.meshgrid(u,u); U,V=U.ravel(),V.ravel(); e=np.clip((1-np.abs(U)**2.6)*(1-np.abs(V)**2.6),0,1)**pw; pinch=1-.10*(1-np.abs(U))**1.*np.abs(V)**4-.0; pin2=1-.10*(1-np.abs(V))*np.abs(U)**4; ph=s.r.random(6)*6; cr=sum(np.sin(U*(4+3*i)+V*(5-2*i)+ph[i])*np.sin(V*(6+i)-U*3+ph[i+3]) for i in range(3))*rough; i_=np.arange(n*n).reshape(n,n); A,B,C,D=i_[:-1,:-1].ravel(),i_[:-1,1:].ravel(),i_[1:,1:].ravel(),i_[1:,:-1].ravel(); x0,y0,x1,y1=CELL[cell]
        for sg in (1,-1):
            z=sg*(e*th/2+cr*e); P=np.c_[U*w/2*pin2,V*h/2*pinch,z]; G=P.reshape(n,n,3); nn=np.cross(np.gradient(G,axis=1),np.gradient(G,axis=0)).reshape(-1,3)*sg; F=np.r_[np.c_[A,B,C],np.c_[A,C,D]]; F=F if sg>0 else F[:,::-1]; s.add(P,nn+np.c_[U*.3,V*.3,U*0]*np.abs(np.c_[U,U,U])**6*np.linalg.norm(nn,axis=1).mean(),np.c_[x0+(x1-x0)*(U*uv+1)/2,y0+(y1-y0)*(1-(V*uv+1)/2)],F,tint)
    def ball(s,r,cell='glaze',tint=(1,1,1),sq=(1,1,1),n=14,m=20):
        b=np.linspace(0,np.pi,n+1); a=np.linspace(0,2*np.pi,m+1); D=np.array([[np.sin(q)*np.cos(e),np.cos(q),np.sin(q)*np.sin(e)] for q in b for e in a]); x0,y0,x1,y1=CELL[cell]; UV=np.array([[x0+(x1-x0)*j/m,y0+(y1-y0)*i/n] for i in range(n+1) for j in range(m+1)]); F=[]
        for i in range(n):
            for j in range(m): p=i*(m+1)+j; F+=[[p,p+m+2,p+m+1],[p,p+1,p+m+2]]
        s.add(D*r*np.array(sq),D/np.array(sq),UV,F,tint)
    def frame(s,w,h,cell,wood=(.12,.07,.04),t=.012,dp=.012,wc='wood'):      # a small picture standing on y=0, its face to +z
        s.box([0,0,-dp],[w,t,0],wc,wood,.1); s.box([0,h-t,-dp],[w,h,0],wc,wood,.1); s.box([0,t,-dp],[t,h-t,0],wc,wood,.1); s.box([w-t,t,-dp],[w,h-t,0],wc,wood,.1); s.side([t,t,-dp*.5],[w-2*t,0,0],[0,h-2*t,0],cell,(1,1,1),.05); s.side([w,0,-dp],[-w,0,0],[0,h,0],'cloth',(.05,.04,.03),.1,.5)
    def mark(s,name): s.marks.append([name,s.c])
    def save(s,path):
        P,N,UV,T,S=np.concatenate(s.p),np.concatenate(s.n),np.concatenate(s.uv),np.concatenate(s.t),np.concatenate(s.s); F=np.concatenate(s.f); np.savez(path,P=P.astype(np.float32),N=N.astype(np.float32),UV=UV.astype(np.float32),T=T.astype(np.float32),S=S.astype(np.float32),F=F.astype(np.int32),names=np.array([m[0] for m in s.marks]),starts=np.array([m[1] for m in s.marks])); print(path,len(P),'corners',len(F),'triangles')


def loft(k,rings,cell,tint,uv=None,close=(True,True),flat=None):
    """a skin over rings of corners, [(m,3), …], each ring the same way round; tint one colour or one a ring"""
    x0,y0,x1,y1=CELL[cell]; R=np.asarray(rings,float); n,m=R.shape[:2]; G=np.concatenate([R,R[:,:1]],1); du=np.gradient(G,axis=0); dv=np.gradient(G,axis=1); dv[:,0]=dv[:,-1]=(G[:,1]-G[:,-2])/2; N=np.cross(dv,du); c=R.mean(1,keepdims=True); s=np.sign((N*(G-c)).sum()); N=N*(s or 1.); t=np.asarray(tint,float); T=np.broadcast_to(t[:,None] if t.ndim>1 else t,(n,m+1,3)).reshape(-1,3)
    U,V=np.meshgrid(np.linspace(0,1,m+1),np.linspace(0,1,n)); fold=lambda q: 1-np.abs(q%2-1); ru,rv=uv or (1,1); UV=np.c_[x0+(x1-x0)*(fold(U.ravel()*ru) if uv else U.ravel()),y0+(y1-y0)*(fold(V.ravel()*rv) if uv else V.ravel())]; i=np.arange(n*(m+1)).reshape(n,m+1); A,B,C,D=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel(); k.add(G.reshape(-1,3),N.reshape(-1,3),UV,np.r_[np.c_[A,B,C],np.c_[A,C,D]],T)
    for e,(q,on) in enumerate(((0,close[0]),(-1,close[1]))):
        if on: r=R[q]; c=r.mean(0); w=(R[0].mean(0)-R[1].mean(0)) if e==0 else (R[-1].mean(0)-R[-2].mean(0)); w/=np.linalg.norm(w)+1e-9; P=np.r_[[c],r]; f=np.array([[0,1+j,1+(j+1)%m] for j in range(m)]); a=np.linspace(0,2*np.pi,m,endpoint=False); mid=np.array([(x0+x1)/2,(y0+y1)/2]); k.add(P,np.tile(w,(m+1,1)),np.r_[[mid],mid+np.c_[np.cos(a)*(x1-x0)*.4,np.sin(a)*(y1-y0)*.4]],f,t[q] if t.ndim>1 else t)
