"""what stands about in the bungalow"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[0]))); from where import *
import numpy as np
from kit import *
A=G+'assets/backgrounds/'; pi=np.pi
WOOD=S('wood',.055,edge=.9,edge_w=.006,res=620,gloss=.8,dull=.40); WOOD2=S('wood',.10,edge=.7,edge_w=.006,res=620,tint=(1.05,.95,.8),gloss=.8,dull=.36); BLACK=S('plain',.018,(1,.95,.9),edge=.8,res=420,gloss=.8,dull=.34); BRASS=S('plain',.13,(1.35,.85,.35),res=500,gloss=6.,dull=.28); IRON=S('plain',.03,(1,.93,.86),edge=.6,res=420)
def board(a,u,v,r):
    """cardboard: the flutes show through, creases, a scuffed place here and there"""
    h,w=a.shape[:2]; m=a.mean((0,1)); L=a.mean(-1,keepdims=True)/m.mean(); a=m*(.55+.45*(a/m))*np.clip(L,.5,1.6)**-.25; fl=.022*np.sin(u*2*pi/.0068+.6*np.sin(u*40))[None]; n=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype('f'),(0,0),.8); n/=n.std()+1e-6; b=cv2.resize(r.random((max(3,int(v[-1]*9)),max(3,int(u[-1]*9)))).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC); k=1+fl+.028*n+.26*(b-.5); ln=np.zeros((h,w),'f')
    for _ in range(int(2+u[-1]*v[-1]*40)):
        p=np.array([r.uniform(0,w),r.uniform(0,h)]); t=r.uniform(0,pi); l=r.uniform(.02,.12)*w/u[-1]; q=p+l*np.array([np.cos(t),np.sin(t)]); mid=(p+q)/2+r.normal(0,l*.06,2); cv2.polylines(ln,[np.stack([p,mid,q]).astype(np.int32)],False,float(r.choice([-1,1,1])*r.uniform(.3,1)),1,cv2.LINE_AA)
    ln=cv2.GaussianBlur(ln,(0,0),1.1)-.5*cv2.GaussianBlur(np.roll(ln,2,0),(0,0),1.6); return a*(k+.30*ln)[...,None]
def gummed(a,u,v,r): h,w=a.shape[:2]; b=cv2.resize(r.random((6,14)).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC); s=np.exp(-((b-.72)/.09)**2); return a*(1+.55*s+.12*(b-.5))[...,None]
CARD=S('card',.25,(1.0,.90,.80),edge=.45,edge_w=.006,res=640,fn=board); TAPE=S('tape',.27,(1.0,.93,.82),res=640,fn=gummed,soft=.5,gloss=.6,dull=.38); PAPER=S('plain',.50,(1.05,.97,.80),res=520,kind='paper'); BROC=S('brocade',.10,res=1000); PAGES=None
def pages(a,u,v,r):
    k=r.normal(1,.10,len(v)*2)[:len(v)]; a=a*k[:,None,None]; return a
PAGE=S('plain',.42,(1.05,.93,.70),res=620,fn=pages)
COVERS=[(0,(1.5,.62,.30),.085),(0,(1.35,.80,.45),.10),(0,(1.2,.95,.62),.20),(0,(1.5,.45,.30),.07),(0,(.75,.95,.70),.055),(0,(.70,.90,1.15),.06),(0,(1.25,.90,.55),.05),(0,(1.15,1.0,.75),.28)]
def cover(R,i=None):
    n,t,b=COVERS[R.r.integers(len(COVERS)) if i is None else i%len(COVERS)]; return S('plain',b*R.r.uniform(.6,1.4),np.array(t)*R.r.uniform(.85,1.15,3),res=640,edge=1.3,edge_w=.004,fn=cloth)
def cloth(a,u,v,r):
    n=cv2.GaussianBlur(r.normal(0,1,a.shape[:2]).astype('f'),(0,0),1.1); n/=n.std()+1e-6; b=cv2.resize(r.random((5,5)).astype('f'),a.shape[1::-1],interpolation=cv2.INTER_CUBIC); return a*(1+.10*n+.5*(b-.5))[...,None]
def gilt(a,u,v,r):
    a=cloth(a,u,v,r); H=v[-1]
    for y in (.08,.12,.86,.90): k=np.abs(v/H-y)<.008; a[k]=a[k]*.3+np.array([.30,.19,.07])*.7
    y0,y1=int(len(v)*.2),int(len(v)*.42); x0,x1=int(len(u)*.25),int(len(u)*.75)
    if x1-x0>3 and r.random()<.7: a[y0:y1,x0:x1]=a[y0:y1,x0:x1]*.5+np.array([.22,.14,.05])*.5
    return a
def frame2(yaw): c,s=np.cos(yaw),np.sin(yaw); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
SPINE=[gilt]                                      # lived.py puts one here whose titles can be read
def book(R,at,w=.15,d=.21,h=.03,yaw=0.,up=False,lean=0.,col=None,spec=None):
    """lying: w across (the back is at -x), d deep, h thick, at the middle of its underside; up: standing, the back toward +z of its own"""
    c=spec or cover(R,col); B=len(R.L); t=.0025
    R.box((0,t/2,0),(w,t,d),c,r=.001); R.box((0,h-t/2,0),(w,t,d),V(c),r=.001); R.box((.003,h/2,0),(w-.012,h-2*t,d-.010),PAGE,r=.001,sides='XzZ'); R.lathe([(h*.52,d/2),(h*.52,-d/2)],(-w/2+.002,h/2,0),V(c,fn=SPINE[0] if c['fn'] is cloth else gilt,res=1100 if c['fn'] is cloth else c['res']),n=12,arc=(.5,1.0),axis='z')
    Q=frame2(yaw); 
    for q in R.L[B:]:
        P=q['P']
        if up: P=np.stack([P[...,1]-h/2,P[...,2]*-1+d/2,-P[...,0]],2)          # the back faces +z, the long side stands
        if lean: c_,s_=np.cos(lean),np.sin(lean); P=np.stack([P[...,0]*c_-P[...,1]*s_,P[...,0]*s_+P[...,1]*c_,P[...,2]],2)
        q['P']=P@Q.T+np.array(at,float)
def stack(R,at,n,w=.16,d=.22,yaw=0.,hs=None,wob=.12):
    y=at[1]
    for i in range(n): h=hs[i] if hs is not None else R.r.uniform(.018,.045); k=1-.02*i; book(R,(at[0]+R.r.normal(0,.006),y,at[2]+R.r.normal(0,.006)),w*k*R.r.uniform(.9,1.02),d*k*R.r.uniform(.92,1.02),h,yaw+R.r.normal(0,wob)); y+=h
    return y
def row(R,a,b,y,face,hs=(.19,.26),lean_end=True,d=.15):
    """books standing in a row from a to b (x,z), their backs toward face (yaw)"""
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); t=0; e=(b-a)/L
    while t<L-.02:
        h=R.r.uniform(.016,.046); hh=R.r.uniform(*hs)
        if t+h>L: break
        p=a+e*(t+h/2); book(R,(p[0],y,p[1]),d*R.r.uniform(.9,1.05),hh,h,face,up=True,lean=0 if R.r.random()>.06 else .10); t+=h+.001
def strip(R,o,right,down,spec=None): R.flat(o,right,down,spec or TAPE)
def carton(R,c,size,yaw=0.,y=0.,tape=True,label=False,spec=None,seed=None,bulge=.006):
    """a packed box, c (x,z), stands on y"""
    w,h,d=size; B=len(R.L); sp=spec or CARD
    R.box((0,h/2,0),size,sp,r=.007,n=5,bulge=bulge,rough=.0022,sides='xXzZY')
    e=bulge+.0035
    if tape:
        n=9; u=np.linspace(-w/2-.001,w/2+.001,n); b=lambda x:np.cos(np.clip(2*x/w,-1,1)*pi/2)*bulge+.0022; P=np.array([[[x,h+b(x),z] for x in u] for z in (-.026,.026)]); R.add(P,V(TAPE,rot=1)); R.add(np.array([[[x,h+b(x)*.9-.0012,z] for x in u] for z in (-.003,.003)])+[0,.0005,0],S('plain',.03,res=300))
        for s in (-1,1): R.flat((s*(w/2+.0045),h-.002,s*.026),(0,0,-s*.052),(0,-.075,0),TAPE)
    if label: R.flat((-.10,h*.62,d/2+e+.002),(.15,.004,0),(0,-.10,0),V(PAPER,fn=scrawl))
    turn(R,B,yaw,(c[0],y,c[1]))
def turn(R,B,yaw,at):
    Q=frame2(yaw)
    for q in R.L[B:]: q['P']=q['P']@Q.T+np.array(at,float)
def scrawl(a,u,v,r):
    H,W=a.shape[:2]; k=max(W/220,.5)
    for y in np.arange(H*.14,H*.9,max(H*.075,5)):
        x=W*.09
        while x<W*.88:
            l=r.uniform(6,20)*k; p=np.stack([np.linspace(x,x+l,7),y+r.normal(0,1.6*k,7)],1).astype(np.int32); a=np.ascontiguousarray(a); cv2.polylines(a,[p],False,(.06,.045,.035),max(1,int(k)),cv2.LINE_AA); x+=l+r.uniform(3,8)*k
        if r.random()<.12: break
    return a
def openbox(R,c,size,yaw=0.,y=0.,flaps=(.5,.6,-.4,.9),fill='paper',spec=None):
    """an open one; flaps: how far each of +z, -z, +x, -x leans out from upright (radians; None: folded in)"""
    w,h,d=size; B=len(R.L); t=.005; sp=spec or CARD; R.box((0,.004,0),(w,.006,d),sp,r=.001)
    for s in (-1,1): R.box((s*(w/2-t/2),h/2,0),(t,h,d),sp,r=.0015,n=3,rough=.002); R.box((0,h/2,s*(d/2-t/2)),(w,h,t),sp,r=.0015,n=3,rough=.002)
    for i,(s,ax) in enumerate(((1,2),(-1,2),(1,0),(-1,0))):
        f=flaps[i]
        if f is None: continue
        L=min(d,w)/2*.98; n=5; W_=w if ax==2 else d; a=np.linspace(-W_/2+.004,W_/2-.004,4); k=np.linspace(0,1,n); an=f*(.75+.25*k); out=np.concatenate([[0],np.cumsum(np.sin(an[1:])*L/(n-1))]); up=np.concatenate([[0],np.cumsum(np.cos(an[1:])*L/(n-1))])
        E=(d if ax==2 else w)/2; P=np.array([[[x,h+up[j],s*(E+out[j]-.002)] if ax==2 else [s*(E+out[j]-.002),h+up[j],x] for x in a] for j in range(n)]); 
        N=np.cross(P[1,0]-P[0,0],P[0,1]-P[0,0]); N/=np.linalg.norm(N); R.add(P,sp); R.add((P+N*.004)[:,::-1] if 0 else (P-N*.004)[:,::-1],sp)
    if fill=='paper':
        for i in range(int(7+w*d*40)): crumple(R,(R.r.uniform(-w*.36,w*.36),h*R.r.uniform(.72,1.0),R.r.uniform(-d*.36,d*.36)),R.r.uniform(.06,.11))
        R.flat((-w/2+.01,h*.7,-d/2+.01),(w-.02,0,0),(0,0,d-.02),V(PAPER,base=.25))
    if fill=='books':
        R.flat((-w/2+.01,h*.55,-d/2+.01),(w-.02,0,0),(0,0,d-.02),V(PAPER,base=.12))
        for i in range(3): stack(R,(-w*.3+i*w*.29,h*.55,R.r.uniform(-.05,.05)),R.r.integers(3,6),min(.15,w*.27),.20,pi*0,wob=.05)
    if fill=='records':
        R.flat((-w/2+.01,h*.4,-d/2+.01),(w-.02,0,0),(0,0,d-.02),V(PAPER,base=.06)); x=-w/2+.02
        while x<w/2-.02: R.box((x,h*.56+R.r.uniform(-.01,.02),R.r.uniform(-.01,.01)),(.004,h*.92,d*.9),cover(R),r=.001,tilt=(0,-.10+R.r.normal(0,.02))); x+=R.r.uniform(.008,.017)
    if fill=='frames':
        R.flat((-w/2+.01,h*.5,-d/2+.01),(w-.02,0,0),(0,0,d-.02),V(PAPER,base=.12))
        for i in range(5): crumple(R,(R.r.uniform(-w*.36,w*.36),h*R.r.uniform(.6,.85),R.r.uniform(-d*.1,d*.36)),R.r.uniform(.06,.10))
        picture(R,(-w*.14,h*.98,-d*.26),.30,.36,0,'/b:minstrals',lean=.16); picture(R,(w*.16,h*.88,-d*.05),.22,.27,.12,'/b:shallows',lean=.22)
    turn(R,B,yaw,(c[0],y,c[1]))
PIC={'minstrals':'vol5_prelude_minstrals_green_hull.jpg','shallows':'vol5_prelude_river_shallows.jpg','ravens':'vol5_prelude_ep19_ravensway.jpg','ship':'vol5_prelude_steamship_interior.jpg','desert':'vol5_prelude_ep06_old_woman.jpg','gallery':'vol5_prelude_steamship_gallery.jpg','mules':'vol5_prelude_ep20_sisters_wyrd.jpg','rain':'vol5_prelude_ep11_writ_fer_rain.jpg','barn':'vol5_prelude_ep17_one_hundred_places.jpg','bench':'vol5_prelude_ep21_field_guide.jpg','tree':'vol5_prelude_ep04_iris_title.jpg'}
def grey(a,u,v,r): L=a@np.array([.3,.6,.1],'f'); L=L/np.percentile(L,92)*.42; return np.clip(L,.006,.6)[...,None]*np.array([1.08,.95,.76])
def pic(n,w,h,bw=False,x=.5,y=.5,base=.75):
    """one of his pictures, cut to w by h about (x,y)"""
    f=A+PIC[n]; a=w/h; W,H=1536,864
    cw,ch=(1.,W/H/a) if a>W/H else (a*H/W,1.); cx=np.clip(x,cw/2,1-cw/2); cy=np.clip(y,ch/2,1-ch/2); return S(f,base,crop=(cx-cw/2,cy-ch/2,cx+cw/2,cy+ch/2),fn=grey if bw else None,res=760)
def crumple(R,c,r):
    n=9; u=np.linspace(0,2*pi,n); v=np.linspace(.05,pi*.95,n-2); s=R.r.uniform(0,6,3); rr=r*(1+.42*R.r.uniform(-1,1,(n-2,n))); rr[:,-1]=rr[:,0]
    P=np.stack([rr*np.sin(v)[:,None]*np.sin(u),rr*np.cos(v)[:,None]*.75,rr*np.sin(v)[:,None]*np.cos(u)],2)+np.array(c); R.add(P,V(PAPER,base=R.r.uniform(.34,.5),res=360),smooth=False)
def picture(R,c,w,h,yaw,what,lean=0.,fr=.022,stand=False):
    """in a frame: c the middle of its lower edge, or of itself; it faces +z turned by yaw and leans back"""
    B=len(R.L); n=what.split(':')[1] if ':' in what else what
    for x,y,a,b in ((0,h/2-fr/2,w,fr),(0,-h/2+fr/2,w,fr),(-w/2+fr/2,0,fr,h-2*fr+.004),(w/2-fr/2,0,fr,h-2*fr+.004)): R.box((x,y,0),(a,b,.018),V(WOOD2,rot=int(a>b),res=700),r=.004)
    R.flat((-w/2+fr,h/2-fr,.002),(w-2*fr,0,0),(0,-h+2*fr,0),V(pic(n,w-2*fr,h-2*fr,bw=n in('barn','gallery','rain','bench')),gloss=1.1,dull=.18)); R.box((0,0,-.011),(w-.01,h-.01,.004),V(CARD,base=.10,fn=None),r=.001,sides='zxXyY')
    c_,s_=np.cos(-lean),np.sin(-lean)
    for q in R.L[B:]: P=q['P']; y=P[...,1]+(h/2 if stand else 0); q['P']=np.stack([P[...,0],y*c_-P[...,2]*s_,y*s_+P[...,2]*c_],2)
    turn(R,B,yaw,c)
def sprig(a,u,v,r):
    """a pressed plant, ink and wash"""
    H,W=a.shape[:2]; a=np.ascontiguousarray(cloth(a,u,v,r)); k=W/150
    def go(p,an,l,d):
        q=p+np.array([np.sin(an),-np.cos(an)])*l; cv2.line(a,tuple(p.astype(int)),tuple(q.astype(int)),(.05,.045,.03),max(1,int(1.4*k)),cv2.LINE_AA)
        if d>0:
            for s in (-1,1): go(p+(q-p)*r.uniform(.45,.8),an+s*r.uniform(.5,.9),l*.62,d-1)
            go(q,an+r.normal(0,.2),l*.72,d-1)
        else: t=q+np.array([np.sin(an),-np.cos(an)])*5*k; cv2.ellipse(a,tuple(t.astype(int)),(int(max(2.4*k,1)),int(max(7*k,2))),np.degrees(an),0,360,tuple(np.array([.075,.07,.035])*r.uniform(.7,1.6)),-1,cv2.LINE_AA)
    go(np.array([W*.5,H*.93]),r.normal(0,.08),H*.24,3); return a
def pin(R,o,right,w,h,what,ang=0.,curl=.012,tape=True,bw=None):
    """a sheet pinned on a wall: o the middle, right the wall's way across (seen from in front)"""
    o=np.array(o,float); right=np.array(right,float); up=np.array([0,1.,0]); out=np.cross(right,up); c,s=np.cos(ang),np.sin(ang); a=right*c+up*s; b=-right*s+up*c
    if what=='note': sp=V(PAPER,fn=scrawl,base=.42,tint=np.array([1.05,.93,.72],'f'),res=760)
    elif what=='sprig': sp=V(PAPER,fn=sprig,base=.36,tint=np.array([1.05,.92,.68],'f'),res=700)
    else:
        n=what.strip('*'); sp=pic(n,w,h,bw=what[0]=='*',x=R.r.uniform(.25,.75))
        def edge(A_,u,v,r,f=sp['fn'],m=.045*min(w,h)+.003):
            if f: A_=f(A_,u,v,r)
            k=(np.minimum(u,u[-1]-u)[None]<m)|(np.minimum(v,v[-1]-v)[:,None]<m); A_[k]=(.42,.37,.27); return A_
        sp['fn']=edge; sp['gloss']=.35; sp['dull']=.38
    u=np.linspace(-1,1,5); v=np.linspace(1,-1,5); lift=np.array([[.0035+curl*(max(0,-y-.3)**2*(.5+.7*abs(x))+.35*abs(x)**3) for x in u] for y in v]); P=np.array([[o+a*x*w/2+b*y*h/2+out*lift[i,j] for j,x in enumerate(u)] for i,y in enumerate(v)]); R.add(P,sp,w,h)
    if tape:
        t=min(.055,w*.35)
        for sx in ((-.75,.75) if w>.12 else (0,)): p=o+a*sx*w/2*.95+b*h/2*.99+out*.0062; q=R.r.normal(0,.35)+(sx and .5*sx); e=a*np.cos(q)+b*np.sin(q); g=np.cross(out,e); R.flat(p-e*t/2+g*.010,e*t,-g*.020,V(TAPE,base=.34,tint=np.array([1.05,.98,.72],'f')))
def candle(R,at,h=.07,r=.02,jar=True):
    x,y,z=at
    if jar: R.lathe([(r*1.25,y+h*.8),(r*1.3,y+h*.3),(r*1.15,y)],(x,0,z),S('plain',.30,(1.3,.7,.25),res=500),n=12)
    R.lathe([(0,y+h),(r,y+h-.003),(r,y+.002)],(x,0,z),S('plain',.65,(1.25,.8,.4),res=500),n=12); R.lathe([(0,y+h+.034),(.004,y+h+.018),(.0055,y+h+.009),(.002,y+h+.002)],(x,0,z),S('plain',5.,(1.3,.75,.28),res=500,kind='glow'),n=8); R.lights.append(dict(at=(x,y+h+.05,z),w=.55,c=(1,.52,.16),r=.012))
LEAF=S('plain',.10,(.62,1.05,.25),res=420,kind='leaf')
def leaf(R,p,way,l=.06,w=.045,up=(0,1,0),fold=.25,droop=.5,kind='heart'):
    way=np.array(way,float); way/=np.linalg.norm(way); up=np.array(up,float); side=np.cross(way,up); side/=np.linalg.norm(side)+1e-9; nn=np.cross(side,way); t=np.linspace(0,1,6); prof={'heart':np.array([.35,.98,.95,.70,.36,.03]),'long':np.array([.25,.75,1,.85,.5,.03]),'blade':np.array([.7,.95,1,.85,.55,.05])}[kind]*w/2; P=np.zeros((6,3,3)); c=np.array(p,float)
    for i in range(6):
        for j,s in enumerate((-1,0,1)): P[i,j]=c+way*l*t[i]*(1-.18*t[i]*droop)-np.array([0,1,0])*l*droop*t[i]**2*.55+side*s*prof[i]+nn*abs(s)*prof[i]*fold
    g=R.r.uniform(.55,1.5); y=R.r.uniform(.85,1.35)
    def veins(a,u,v,r): x=np.abs(u/u[-1]-.5)[None]; a=a*(1+.7*np.exp(-(x/.045)**2)+.18*np.sin((v[:,None]/v[-1]*9+x*7)*6.28))[...,None]; return a
    R.add(P,V(LEAF,base=.10*g,tint=np.array([.62*y,1.05,.25],'f'),fn=veins))
def vine(R,path,every=.055,l=.07,face=None):
    path=np.array(path,float); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]); R.tube(path,.0022,S('plain',.05,(.8,.95,.4),res=120),n=4)
    for t in np.arange(.02,L[-1],every): p=np.array([np.interp(t,L,path[:,i]) for i in range(3)]); a=R.r.uniform(0,2*pi); w=np.array([np.cos(a),R.r.uniform(-.7,.25),np.sin(a)]); w=w+(np.array(face)*1.1 if face is not None else 0); k=l*R.r.uniform(.65,1.25); leaf(R,p+w/np.linalg.norm(w)*.02,w,k,k*.80,droop=R.r.uniform(.4,1.1))
def pot(R,at,r=.07,h=.12,tint=(1.4,.75,.45),b=.16):
    x,y,z=at; R.lathe([(r*.86,y+h*.9),(r*.98,y+h),(r*1.06,y+h),(r*1.06,y+h*.82),(r*.95,y+h*.80),(r*.72,y),(0,y)],(x,0,z),S('plaster',b,tint,res=500,gloss=.3,dull=.5),n=16); R.lathe([(0,y+h*.9),(r*.9,y+h*.88)],(x,0,z),S('plain',.03,(1.1,.9,.7),res=200),n=12)
def bush(R,at,n=22,s=.16,l=.075,kind='long',w=.35):
    for i in range(n):
        a=R.r.uniform(0,2*pi); e=R.r.uniform(.15,1.4); d=np.array([np.cos(a)*np.cos(e),np.sin(e),np.sin(a)*np.cos(e)]); k=R.r.uniform(.25,1.); p0=np.array(at,float); p1=p0+d*s*k; R.tube([p0,(p0+p1)/2+[0,.01,0],p1],.0018,S('plain',.05,(.9,.95,.4),res=100),n=4); leaf(R,p1,d+[0,-.25,0],l*R.r.uniform(.7,1.3),l*w*R.r.uniform(.8,1.3),droop=R.r.uniform(.3,1.),kind=kind)
        if s>.1: leaf(R,(p0+p1)/2,d+R.r.normal(0,.5,3),l*.8,l*w,droop=.6,kind=kind)
def fringe(R,a,b,l,n,down=(0,-1,0),tint=(1.1,1,.78),base=.40,r=.0016):
    a,b,down=np.array(a,float),np.array(b,float),np.array(down,float)
    for i in range(n): t=(i+.5)/n; p=a+(b-a)*t; w=R.r.normal(0,.16,3)*l; R.tube([p,p+down*l*.5+w*.3,p+down*l*R.r.uniform(.85,1.05)+w],r,S('plain',base*R.r.uniform(.7,1.2),tint,res=140),n=4)
def fringe_along(R,pts,l,every,**k):
    pts=np.array(pts,float)
    for a,b in zip(pts[:-1],pts[1:]): fringe(R,a,b,l,max(1,int(np.linalg.norm(b-a)/every)),**k)
def shade(R,at,top,bot,r0,r1,power=1.,tint=(1.,.60,.22),n=28,pleat=0.,tex='rolled',fr=False,dark=.55):
    x,y,z=at
    def glow(a,u,v,r):
        t=(v/v[-1])[:,None]; g=.16+.62*np.exp(-((t-.60)/.28)**2); L=a.mean(-1); L=L/L.mean(); L=1+(L-1)*.35; f=(1+pleat*np.sin(u/u[-1]*2*pi*n))[None]; rim=1-.55*np.exp(-(np.minimum(t,1-t)/.018)**2); q=g*L*f*rim*power; return (q[...,None]**np.array([.8,1.05,1.5]))*np.array(tint)*np.array([1.05,.92,.8])
    P=[(r0+(r1-r0)*k**1.15,top+(bot-top)*k) for k in np.linspace(0,1,7)]; R.lathe(P,(x,0,z),S('card',1.,kind='glow',fn=glow,res=420),n=n)
    Pi=[(p[0]-.003,p[1]) for p in P[::-1]]; R.lathe(Pi,(x,0,z),S('plain',.85*power,tint,kind='glow',res=200),n=n)
    if fr:
        for i in range(70): a=i/70*2*pi; p=np.array([x+r1*np.sin(a),bot,z+r1*np.cos(a)]); R.tube([p,p+[0,-.028,0],p+[0,-.055*R.r.uniform(.85,1.1),0]+R.r.normal(0,.002,3)],.0016,S('plain',.9*power,(1,.6,.24),kind='glow',res=140),n=4)
    R.lathe([(.012,(top+bot)/2+.05),(.032,(top+bot)/2),(.018,(top+bot)/2-.045)],(x,0,z),S('plain',4,(1.2,.8,.4),kind='glow',res=200),n=10)
def flamp(R,x,z,top,bot,r0,r1,w=5.,**k):
    R.lathe([(.010,bot+.12),(.010,.30),(.022,.28),(.013,.24),(.013,.09),(.05,.07),(.12,.035),(.142,.018),(.142,0)],(x,0,z),V(BLACK,base=.03,tint=np.array([1.3,.85,.5],'f')),n=20); R.lathe([(.02,.98),(.02,.95)],(x,0,z),BRASS,n=12); shade(R,(x,0,z),top,bot,r0,r1,**k); R.lights.append(dict(at=(x,(top+bot)/2,z),w=w,c=(1,.50,.17),r=.05))
def armchair(R,at,yaw):
    """seen from in front it faces +z; seat .50 high"""
    B=len(R.L); b=BROC; box=lambda c,s,**k:R.box(c,s,b,**k)
    box((0,.235,.0),(.62,.20,.70),r=.03,n=4,bulge=.008); box((0,.415,.055),(.56,.17,.62),r=.055,n=6,bulge=.022)          # body, cushion
    box((0,.78,-.33),(.60,.86,.20),r=.075,n=6,bulge=.025,tilt=(-.17,0))
    for s in (-1,1):
        box((s*.385,.36,.02),(.17,.46,.76),r=.05,n=4,bulge=.008); P=[]; r=.092
        R.lathe([(0,.405),(r*.6,.405),(r,.392),(r*1.02,.2),(r*1.02,-.15),(r*.9,-.36),(0,-.36)],(s*.385,.60,.02),b,n=18,axis='z')
        box((s*.345,.86,-.22),(.11,.52,.30),r=.05,n=4,bulge=.01,tilt=(-.12,s*-.06))                                       # wings
        for z in (.30,-.30): R.lathe([(.028,.15),(.030,.10),(.016,.03),(.022,0)],(s*.36,0,z),WOOD,n=10)
    # the throw over its back: down in front to the seat, over the top, down behind, a fold on its right arm
    n,m=26,30; P=np.zeros((n,m,3)); prof=[(-.52,.60),(-.50,.95),(-.505,1.16),(-.44,1.245),(-.36,1.25),(-.285,1.18),(-.225,1.0),(-.195,.80),(-.180,.68)]; L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(np.array(prof),axis=0),axis=1))]); t=np.linspace(0,L[-1],n)
    for i in range(n):
        z,y=np.interp(t[i],L,[p[0] for p in prof]),np.interp(t[i],L,[p[1] for p in prof]); f=max(0,min(1,(t[i]/L[-1]-.45)/.55))
        for j in range(m): u=j/(m-1)*2-1; fold=.013*np.sin(u*13+1.3+i*.05)*(.35+f)+.008*np.sin(u*29+i*.1); P[i,j]=[u*(.335+.02*f)-.02-.025*f,y-.05*max(0,abs(u)-.75)*2-.012*f*np.sin(u*5+.6),z+fold+.012*(1-abs(u)**4)+.010]
    R.add(P,S('throw',.15,(1.12,1.,.86),crop=(.0,.0,.64,1.),res=1100)); e=P[-1]; fringe_along(R,e,.085,.0085,down=(0,-1,.12))
    # and its other corner over the arm
    n,m=16,14; Q=np.zeros((n,m,3)); an=np.linspace(-1.75,1.75,n)
    for i in range(n):
        for j in range(m): u=j/(m-1); r=.103+.004*np.sin(u*17+i*.6); Q[i,j]=[-.385-np.sin(an[i])*r*(1 if an[i]<0 else 1.0)*-1*-1,.60+np.cos(an[i])*r-.10*max(0,abs(an[i])-1.2),-.30+u*.34+.01*np.sin(i*.8)]
    R.add(Q,S('throw',.15,(1.12,1.,.86),crop=(.64,.1,.96,.40),res=1000)); fringe_along(R,Q[-1],.075,.009); 
    turn(R,B,yaw,(at[0],0,at[1]))
def roll(R,x,z,r,h,m,base=.17,tint=(1,1,1),lean=(0,0)):
    B=len(R.L); R.lathe([(0,h),(r*.55,h+.004),(r*.93,h),(r,h-.015),(r*1.02,h*.7),(r*1.0,h*.35),(r*1.03,.02),(r,0)],(0,0,0),S(m,base,tint,res=560,fit=True),n=26)
    a=np.linspace(0,6*pi,60); rr=np.linspace(.015,r*.92,60); R.tube(np.stack([rr*np.sin(a),np.full(60,h+.004),rr*np.cos(a)],1),.005,S('plain',.12,(1.1,.8,.6),res=200),n=5)
    for q in R.L[B:]: P=q['P']; q['P']=np.stack([P[...,0]+P[...,1]*lean[0]+x,P[...,1],P[...,2]+P[...,1]*lean[1]+z],2)
def trunk(R,at,size=(.62,.34,.36),yaw=0.,y=0):
    w,h,d=size; B=len(R.L); L=S('plain',.045,(1.25,.85,.5),edge=1.1,edge_w=.008,fn=cloth,res=640); R.box((0,h*.36,0),(w,h*.72,d),L,r=.012,n=2); R.box((0,h*.87,0),(w+.006,h*.25,d+.006),L,r=.02,n=2)
    for x in (-w*.36,0,w*.36): R.box((x,h*.5,0),(.035,h+.008,d+.014),V(WOOD2,base=.06),r=.005)
    for x in (-w*.2,w*.2): R.box((x,h*.70,d/2+.008),(.045,.075,.012),BRASS,r=.004)
    for sx in (-1,1):
        for sz in (-1,1): R.box((sx*(w/2-.012),h/2,sz*(d/2-.012)),(.034,h+.004,.034),V(BRASS,base=.10),r=.008)
    R.tube([(-.07,h*.70,d/2+.012),(-.06,h*.62,d/2+.030),(.06,h*.62,d/2+.030),(.07,h*.70,d/2+.012)],.008,L,n=8); turn(R,B,yaw,(at[0],y,at[1]))
def shelf(R,x0,x1,z0,z1,y0,h,boards,face,back=True,spec=None):
    """an open bookcase; face: 'x' its front looks to -x, 'z' to +z"""
    sp=spec or WOOD; t=.026; X,Z=(x0+x1)/2,(z0+z1)/2; w,d=x1-x0,z1-z0
    for s in ((0,1),(0,-1)) if face=='x' else ((1,0),(-1,0)): R.box((X+s[0]*(w/2-t/2),y0+h/2,Z+s[1]*(d/2-t/2)),(t if s[0] else w,h,t if s[1] else d),sp,r=.003)
    for y in boards: R.box((X,y-t/2,Z),(w-.004 if face=='x' else w-2*t+.004,t,d-2*t+.004 if face=='x' else d-.004),V(sp,rot=1),r=.003)
    if back: R.box((x1-.006,y0+h/2,Z) if face=='x' else (X,y0+h/2,z0+.006),(.008,h-.02,d-.02) if face=='x' else (w-.02,h-.02,.008),V(sp,base=.03),r=.001)
def chair(R,at,yaw,throw=True,seat=None):
    """the wooden chair, seat .48 high, faces +z"""
    B=len(R.L); W=S('wood',.075,(1.1,.9,.75),edge=1.,edge_w=.005,res=760,gloss=.9,dull=.36); R.box((0,.462,0),(.42,.036,.41),W,r=.014,n=4,bulge=-.004)
    for x in (-.18,.18):
        R.lathe([(.017,.45),(.021,.36),(.015,.30),(.021,.22),(.017,.10),(.012,0)],(x,0,.17),W,n=10); R.tube([(x*.96,0,-.21),(x,.25,-.185),(x,.48,-.18),(x,.72,-.205),(x*.98,.985,-.255)],[.014,.018,.019,.016,.014],W,n=10); R.tube([(x,.17,.165),(x,.19,-.185)],.010,W,n=8)
    R.tube([(-.18,.24,.17),(.18,.24,.17)],.010,W,n=8); R.tube([(-.18,.14,-.19),(.18,.14,-.19)],.010,W,n=8)
    for y,z,h in ((.94,-.246,.075),(.60,-.19,.035)): R.box((0,y,z),(.36,h,.020),V(W,rot=1),r=.008,n=2,tilt=(-.18,0))
    for x in (-.105,-.035,.035,.105): R.tube([(x,.60,-.190),(x,.76,-.211),(x,.92,-.243)],.0075,W,n=7)
    if seat is not None: R.box((0,.492,.004),(.37,.030,.36),seat,r=.014,n=6,bulge=.010)
    if not throw: turn(R,B,yaw,(at[0],0,at[1])); return
    # a woven throw over its back
    n,m=20,10; P=np.zeros((n,m,3)); prof=[(-.285,.62),(-.292,.80),(-.300,.95),(-.275,1.000),(-.245,.995),(-.214,.90),(-.186,.74),(-.165,.60)]
    for i in range(n):
        t=i/(n-1)*(len(prof)-1)
        for j in range(m): u=j/(m-1); P[i,j]=[-.17+u*.20+.006*np.sin(i*.5),np.interp(t,range(8),[p[1] for p in prof]),np.interp(t,range(8),[p[0] for p in prof])+.006*np.sin(u*14+i*.15)]
    R.add(P,S('kilim',.15,(1.1,1.,.88),crop=(.1,.0,.30,.95),res=1100)); fringe_along(R,P[-1],.06,.009,tint=(1.4,.7,.5),base=.2); turn(R,B,yaw,(at[0],0,at[1]))
def mic(R,x,z,h,head,arm):
    """a microphone on a boom: arm (dx,dz) from the pole to the head at height head"""
    R.lathe([(.013,h),(.013,1.0)],(x,0,z),V(BLACK,base=.03),n=12); R.lathe([(.017,1.02),(.017,.12),(.03,.09),(.045,.05),(.15,.022),(.165,.008),(.165,0)],(x,0,z),BLACK,n=26); R.lathe([(.026,1.06),(.028,1.0),(.024,.97)],(x,0,z),IRON,n=12)
    a=np.array([x-arm[0]*.35,h-.05,z-arm[1]*.35]); b=np.array([x+arm[0],head+.10,z+arm[1]]); R.tube([a,b],.0085,BLACK,n=10); R.box((x,h-.01,z),(.04,.05,.04),IRON,r=.01); R.lathe([(.022,.03),(.026,0),(.022,-.05)],tuple(a),IRON,n=10)
    p=(b[0],0,b[2]); R.lathe([(.006,head+.10),(.018,head+.095),(.03,head+.08),(.03,head+.02),(.031,head+.012)],p,S('plain',.16,(1.1,.9,.7),res=700),n=20); R.lathe([(.031,head+.012),(.030,head-.06),(.020,head-.085),(0,head-.09)],p,S('plain',.10,(1.2,.9,.6),res=700,fn=mesh_),n=20)
    e=np.array(arm)/np.hypot(*arm); q=np.array([b[0]-e[1]*.0,head-.03,b[2]+.095]); R.lathe([(.062,.004),(.066,0),(.062,-.004)],q,IRON,n=26,axis='z'); [R.tube([q+[k,-np.sqrt(.0615**2-k*k),0],q+[k,np.sqrt(.0615**2-k*k),0]],.00042,BLACK,n=3) for k in np.linspace(-.058,.058,38)]; [R.tube([q+[-np.sqrt(.0615**2-k*k),k,.0006],q+[np.sqrt(.0615**2-k*k),k,.0006]],.00042,BLACK,n=3) for k in np.linspace(-.058,.058,38)]; R.tube([q+[0,-.062,0],q+[0,-.09,-.03],(b[0],head+.03,b[2]+.02)],.0035,BLACK,n=6)
    n=26; t=np.linspace(0,1,n); c=np.stack([b[0]+(x-b[0])*t,head+.09-(np.sin(t*pi)*.16)+t*(h-.75-head),b[2]+(z-b[2])*t+.02],1); R.tube(np.concatenate([c,[[x+.02,.7,z+.02],[x+.02,.2,z+.02],[x+.06,.02,z+.1],[x+.25,.008,z+.22]]]),.0035,BLACK,n=6)
def mesh_(a,u,v,r):
    g=(np.sin(u*2*pi/.0022)[None]*np.sin(v*2*pi/.0022)[:,None]); return a*(1+.5*g)[...,None]
