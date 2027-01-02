# yard.py: the wet slabs and their puddles, the lamps, the tin shed and the box on legs by the west wall, the old trucks, drums, crates, cones
YX0,YX1,YZ=-25.6,39.,21.6; R.tag='yard'; lie=lambda X,Z:.014*np.sin(X*.42+1)*np.sin(Z*.33)+.008*np.sin(X*1.1+Z*.8)
def slab(a,u,v,r):
    """old concrete: broom marks gone, aggregate showing, oil, a crack or two"""
    n=cub(a,r,u[-1]*1.1,v[-1]*1.1); g=cv2.resize(r.random((a.shape[0]//2+1,a.shape[1]//2+1)).astype('f'),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR); f=cub(a,r,u[-1]*9,v[-1]*9); a=a*((.55+.75*n)*(.74+.5*g)*(.8+.4*f))[...,None]; e=np.minimum(np.minimum(u,u[-1]-u)[None],np.minimum(v,v[-1]-v)[:,None]); a=a*(1-.55*np.exp(-e/.035))[...,None]; m=len(u)/u[-1]; k=np.zeros(a.shape[:2],'f')
    for _ in range(r.integers(1,4)):
        p=r.uniform(0,1,2)*[u[-1],v[-1]]; d=r.uniform(0,6.28)
        for _ in range(int(r.integers(12,40))): q=p+.09*np.array([np.cos(d),np.sin(d)]); cv2.line(k,tuple(int(x) for x in p*m),tuple(int(x) for x in q*m),1.,max(1,int(m*r.uniform(.004,.016)))); p=q; d+=r.normal(0,.42)
    return a*(1-.85*cv2.GaussianBlur(k,(0,0),max(.5,m*.003)))[...,None]
SL=S('w_floor',.058,(1.12,1.,.86),res=440,gloss=6.5,dull=.16,weave=4,fn=slab); inside_=lambda x,z:(0<x<FW and -DP<z<0)
def slabs(x0,x1,z0,z1,w=3.05,h=3.4):
    xs=np.linspace(x0,x1,max(1,round((x1-x0)/w))+1); zs=np.linspace(z0,z1,max(1,round((z1-z0)/h))+1)
    for a,b in zip(xs[:-1],xs[1:]):
        for c,d in zip(zs[:-1],zs[1:]):
            t=rn.normal(0,.0055,2); up=rn.uniform(-.008,.010); X,Z=np.meshgrid(np.linspace(a+.012,b-.012,4),np.linspace(c+.012,d-.012,4)); put(R,np.stack([X,lie(X,Z)+up+t[0]*(X-(a+b)/2)+t[1]*(Z-(c+d)/2)-.006,Z],2),v_(SL,.13),(0,1,0),w=b-a,h=d-c)
slabs(YX0,YX1,.0,YZ); slabs(YX0,0.,-31.,0.); slabs(FW,YX1,-22.,0.)
put(R,[[(x,-.05,z) for x in np.linspace(YX0,YX1,9)] for z in np.linspace(-31,YZ,8)],S('plain',.006,(1.1,1.,.8),res=40,gloss=1.,dull=.5),(0,1,0))
def puddle(x,z,a,b,seed):
    r=np.random.default_rng(seed); n=44; t=np.linspace(0,2*pi,n+1)[:-1]; k=1+sum(r.uniform(.10,.28)/i*np.sin(t*i+r.uniform(0,6)) for i in range(2,8)); q=np.stack([x+a*k*np.cos(t),np.zeros(n),z+b*k*np.sin(t)],1); y=max(lie(q[:,0],q[:,2]))+.010; q[:,1]=y; P=np.concatenate([[[x,y,z]],q]); F=[(0,1+(i+1)%n,1+i) for i in range(n)]; g=np.cross(P[F[0][1]]-P[0],P[F[0][2]]-P[0])[1]>0
    R.soup(P,np.stack([P[:,0]-x+2.4*a,P[:,2]-z+2.4*b],1),[f if g else f[::-1] for f in F],S('plain',.007,(1.1,1.,.9),res=40,gloss=15.,dull=.03,weave=0),4.8*a,4.8*b,N=np.tile([[0,1.,0]],(n+1,1)))
PUD=[(6.9,3.6,1.7,1.),(3.2,13.4,1.5,1.1),(-9.5,10.4,1.9,1.2),(-16.,8.,1.4,1.),(1.2,7.3,1.1,.8),(11.5,11.,1.8,1.2),(-19.5,1.5,1.5,1.),(-4.,16.,1.8,.9)]+[(rn.uniform(-24,37),rn.uniform(3,20),rn.uniform(.4,1.6),rn.uniform(.35,1.1)) for _ in range(30)]+[(rn.uniform(-24,-8),rn.uniform(-28,0),rn.uniform(.5,1.6),rn.uniform(.4,1.2)) for _ in range(10)]
for i,p in enumerate(PUD): puddle(*p,seed=i)
R.tag='stone'                                               # a kerb at the gate, and the strip at the foot of the walls
for x0,x1 in ((YX0,-5.2),(3.7,YX1)):
    for a in np.arange(x0,x1,2.4): R.box(((a+min(a+2.4,x1))/2,.05,YZ+.12),(min(2.38,x1-a-.02),.24,.22),v_(CONC,.1),r=.02,n=3)
# ---- lamps: a rusty post with one bent arm and a flat head
def street(x,z,yaw,h=6.4,w=170.):
    R.tag='pole'; e=np.array([np.sin(yaw),0,np.cos(yaw)]); o=np.array([x,0,z],float); R.lathe([(.07,h),(.08,h*.5),(.105,.5),(.15,.42),(.16,.05),(.24,.03),(.24,0)],o,V(RUST,base=.06),n=16); R.tube([o+UP*(h-.25),o+UP*(h+.02)+e*.08,o+UP*(h+.10)+e*.5,o+UP*(h+.08)+e*1.25],.034,V(RUST,base=.06),n=9); [R.lathe([(0,.05),(.03,.045),(.035,0)],o+[.18*np.cos(a),.03,.18*np.sin(a)],RUST,n=7) for a in (.8,2.4,3.9,5.5)]; c=o+UP*(h)+e*1.55; al=abs(e[2])>.5; R.box(c,(.34,.15,.66) if al else (.66,.15,.34),V(RUST,base=.06),r=.045); R.tag='lamp'; R.box(c-UP*.075,(.25,.05,.50) if al else (.50,.05,.25),GLOWS(13.,(1.,.60,.22)),r=.02); light(c-UP*.16,w,(1.,.50,.15),.13); R.tag='pole'; R.box(o+[0,1.5,.11],(.20,.34,.12),STEEL_,r=.015)
street(3.9,8.4,-pi/2,6.5); street(-24.7,-5.2,pi/2,6.2,150.); street(-24.7,-24.,pi/2,6.2,120.); street(31.,12.,pi,6.5,150.)
# ---- the lean-to of tin against the west wall, its door, its shelf of rubbish; behind it a box of sheet iron on legs
SX,S0,S1=-4.3,-27.2,-18.4; W1=((SX,S0),(SX,S1)); tin(W1,0,S1-S0,0,2.55,RT,keep=None); tin(((SX,S1),(0,S1)),0,-SX,0,2.9,RT); tin(((0,S0),(SX,S0)),0,-SX,0,2.9,RT); R.tag='shed'
for z in np.arange(S0-.2,S1+.2,.9): us,o=corr(.9,0); nn=np.array([-.13,1,0]); put(R,np.array([[np.array([x,y,z+u])+nn*d for u,d in zip(us,o)] for x,y in ((-.1,3.22),(SX-.45,2.60))]),v_(ZINC if rn.random()<.4 else RT,.24),nn,w=1.0,h=4.7)
R.box((SX-.03,1.05,-21.),(.06,2.1,1.0),v_(WOODX),r=.01,n=4); [R.box((SX-.07,y,-21.),(.03,.12,.98),WOOD,r=.006) for y in (.3,1.05,1.85)]; R.tube([(SX-.09,1.1,-20.62),(SX-.15,1.1,-20.62),(SX-.15,.95,-20.62),(SX-.09,.95,-20.62)],.012,IRON,n=6)
R.tag='lamp'; c=np.array((SX-.35,2.35,-21.)); R.lathe([(.03,.12),(.05,.08),(.15,-.02),(.16,-.03)],c,STEEL_,n=18); R.lathe([(0,-.06),(.035,-.04),(.045,0),(.02,.04)],c,GLOWS(15.,(1.,.62,.26)),n=10); light(c-UP*.07,26.,(1.,.53,.17),.05)
R.tag='shed'; BX0,BX1,Bz0,Bz1,by0,by1=-3.9,-.3,-33.4,-28.4,3.1,6.2; [tin(w_,0,l,by0,by1,RT,ragged=0) for w_,l in ((((BX0,Bz0),(BX0,Bz1)),Bz1-Bz0),(((BX0,Bz1),(BX1,Bz1)),BX1-BX0),(((BX1,Bz0),(BX0,Bz0)),BX1-BX0))]; put(R,[[(x,by1+.02,z) for x in (BX0-.1,BX1)] for z in (Bz0-.1,Bz1+.1)],ZINC,(0,1,0)); [beam(R,(x,0,z),(x,by0,z),.14,.14,RUST,r=.01,up=(1,0,0)) for x in (BX0+.1,BX1-.1) for z in (Bz0+.1,Bz1-.1)]; [B3((BX0+.1,.2,a),(BX0+.1,by0,b),.03,RUST,6) for a,b in ((Bz0+.1,Bz1-.1),(Bz1-.1,Bz0+.1))]
# ---- an old stake truck: round nose, standing headlamps, split glass, a plank bed on two axles; x forward while it is built
def loft(st,sp,w=2.,h=2.,p=3.2,ends=(1,1),n=26,flat=None):
    """along x: (x, half width, from, to, roundness): a body whose cross sections are soft boxes"""
    a=np.linspace(0,2*pi,n*2+1); P=[]
    for s in st: x,hw,y0,y1=s[:4]; q=s[4] if len(s)>4 else p; c,d=np.cos(a),np.sin(a); P.append(np.stack([np.full_like(a,x),(y0+y1)/2+(y1-y0)/2*np.sign(c)*np.abs(c)**(2/q),hw*np.sign(d)*np.abs(d)**(2/q)],1))
    P=np.array(P); m=P.mean(1,keepdims=True); put(R,P,sp,P-m,w=w,h=h)
    for e,o,s in ((0,-1,ends[0]),(-1,1,ends[1])):
        if s: put(R,np.stack([P[e],m[e]+(P[e]-m[e])*.5,np.repeat(m[e],len(a),0)+(P[e]-m[e])*.01]),sp,(o,0,0),w=1.,h=1.)
def rustcoat(c,much=.5):
    """paint that has gone to rust from the edges and the seams"""
    def fn(a,u,v,r): n=cub(a,r,7,6); f=cub(a,r,34,28); k=np.clip((n*.7+f*.3-.58+much*.35)/.12,0,1)[...,None]; ru=np.array([.145,.062,.030],'f')*(.5+.9*f)[...,None]; run=np.clip((cub(a,r,22,2.5)-.55)/.3,0,1)[...,None]; L=(a@np.array([.3,.6,.1],'f'))[...,None]; return (np.array(c,'f')*(.55+.9*L/max(L.mean(),1e-4)*.5)*(1-.45*run))*(1-k)+ru*k
    return S('w_green',.3,(1,1,1),res=520,gloss=2.6,dull=.28,soft=.5,weave=0,fn=fn)
TYR=S('plain',.011,(1.,1.,1.),res=300,gloss=1.,dull=.45,weave=0); GL_=S('plain',.010,(1.,1.,.95),res=120,gloss=13.,dull=.05,weave=0); CHR_=S('plain',.12,(1.,.92,.80),res=300,gloss=9.,dull=.16,weave=0)
def wheel(x,z,s,r=.47,w=.20,dual=False):
    for k in range(2 if dual else 1):
        zz=z-s*k*.24; pr=[(r*.50,w*.30),(r*.56,w*.52),(r*.88,w*.55),(r*.985,w*.40),(r,w*.1),(r,-w*.4),(r*.9,-w*.55)]; R.lathe(pr if s>0 else [(a,-b) for a,b in pr[::-1]],(x,r,zz),TYR,n=34,axis='z'); ph=[(0,.06),(.07,.055),(.09,.03),(r*.30,.015),(r*.42,.035),(r*.5,.05),(r*.53,.02)]; R.lathe(ph if s>0 else [(a,-b) for a,b in ph[::-1]],(x,r,zz+s*.01),RUST,n=26,axis='z')
def truck(x,z,yaw,col,rails=True,load='crates',much=.5,bed=3.3):
    R.tag='truck'; B=len(R.L); P_=rustcoat(col,much); F=V(P_,fn=rustcoat(np.array(col)*.55,much+.12)['fn'])
    loft([(.95,.72,.78,1.52),(1.3,.66,.78,1.50,3.4),(1.9,.56,.78,1.44,3.4),(2.35,.47,.78,1.38,3.2),(2.52,.42,.80,1.34,3.)],P_,w=3.6,h=1.7,ends=(0,1))                       # the bonnet
    for y in np.linspace(.86,1.28,9): B3((2.54,y,-.36),(2.54,y,.36),.012,CHR_,6)
    B3((2.55,.82,0),(2.55,1.34,0),.018,CHR_,6); B3((1.0,1.525,0),(2.5,1.36,0),.012,CHR_,6)
    for s in (-1,1):
        for k in range(7): R.box((1.25+k*.13,1.16,s*(.685-.022*k)),(.03,.30,.012),V(P_,base=.3),yaw=s*.0,r=.005)                                                                             # its louvres
        t=np.linspace(-.1,pi+.05,22); cx=1.78; f=np.array([[(cx+(.60+.03*o)*np.cos(a)*1.08,.50+(.50+.02*o)*np.sin(a)*(1. if a<pi/2 else 1.)+.05,s*(.60+q)) for a in t] for q,o in ((0,0),(.10,1.2),(.22,1.6),(.33,.9),(.38,-.6),(.385,-2.4))]); m=np.array([cx,.5,s*.6]); put(R,f,F,f-m,w=2.4,h=.6)                                     # the front wing, a big round shell
        put(R,[[(x_,y_,s*q) for x_,y_ in ((-.35,.52),(.55,.52),(1.10,.58))] for q in (.60,1.0)],F,(0,1,0),w=1.5,h=.4); R.box((.35,.49,s*.99),(1.5,.05,.03),F,r=.01)                                            # the running board
        R.lathe([(.05,-.16),(.12,-.10),(.15,.0),(.155,.05),(.14,.06)],(2.26,1.20,s*.60),F,n=22,axis='x') if 0 else None; q=np.array((2.34,1.13,s*.66)); R.lathe([(.145,.05),(.155,.03),(.13,-.08),(.05,-.17),(0,-.18)],q,CHR_,n=22,axis='x'); R.lathe([(0,.075),(.07,.07),(.14,.045)],q,S('plain',.26,(1.,.97,.86),res=200,gloss=13.,dull=.05),n=22,axis='x'); B3(q+[-.05,-.12,0],q+[-.10,-.34,0],.022,F,6)
        wheel(cx,s*.84,s); wheel(-2.05,s*.90,s,dual=True)
    loft([(-.72,.80,.62,1.50,5.),(-.66,.82,.60,1.60,5.),(.30,.84,.60,1.60,5.),(.92,.80,.64,1.54,4.5),(1.0,.76,.70,1.50,4.)],P_,w=4.6,h=1.8,ends=(1,0))                                                 # the cab, its roof on four posts
    loft([(-.70,.66,2.06,2.20,3.),(-.60,.74,2.02,2.28,3.),(.20,.76,2.04,2.31,3.),(.52,.72,2.05,2.25,3.),(.60,.66,2.07,2.19,3.)],P_,w=3.,h=1.5)
    for s in (-1,1):
        for p,q,w_ in (((.90,1.50,s*.74),(.52,2.10,s*.69),.07),((.10,1.55,s*.80),(.08,2.10,s*.73),.06),((-.66,1.50,s*.78),(-.62,2.12,s*.70),.14)): beam(R,p,q,w_,.06,P_,r=.012,up=(0,0,1))
        put(R,[[(.52,2.08,s*.70),(.08,2.08,s*.735)],[(.88,1.56,s*.755),(.10,1.56,s*.80)]],GL_,(0,0,s)) if rn.random()<.8 else None; put(R,[[(.06,2.08,s*.735),(-.58,2.08,s*.71)],[(.08,1.56,s*.80),(-.62,1.56,s*.79)]],GL_,(0,0,s)) if 0 else put(R,[[(.06,2.10,s*.730),(-.60,2.10,s*.705)],[(.08,1.52,s*.795),(-.64,1.52,s*.785)]],P_,(0,0,s),w=.7,h=.6)
        R.box((-.05,1.42,s*.845),(.14,.03,.03),CHR_,r=.01); B3((-.60,1.5,s*.835),(-.60,.66,s*.835),.006,DARK,4); B3((.86,1.5,s*.825),(.86,.66,s*.825),.006,DARK,4)
        put(R,[[(.545,2.06,s*.02),(.545,2.06,s*.68)],[(.90,1.52,s*.02),(.90,1.52,s*.74)]],GL_,(1,.5,0)); R.box((.9,1.75,s*1.02),(.02,.20,.13),CHR_,r=.01); B3((.85,1.62,s*.80),(.90,1.72,s*1.0),.010,IRON,5)
    beam(R,(.91,1.50,0),(.54,2.09,0),.05,.04,P_,r=.008,up=(0,0,1)); put(R,[[(-.665,2.0,-.45),(-.665,2.0,.45)],[(-.69,1.62,-.45),(-.69,1.62,.45)]],GL_,(-1,0,0))
    R.box((2.66,.58,0),(.07,.15,1.72),CHR_ if much<.5 else RUST,r=.03,n=4); [R.box((2.5,.60,s*.42),(.34,.07,.05),IRON,r=.01) for s in (-1,1)]; R.box((2.70,.62,.05),(.01,.13,.30),S('plain',.22,(1.1,.95,.6),res=200,gloss=2.),r=.003)
    for s in (-1,1): R.box((-1.1,.66,s*.42),(4.6,.16,.07),RUST,r=.01,n=4)                                # the frame, the bed on it
    b0,b1=-.95,-.95-bed; [R.box(((b0+b1)/2,.93,-.98+.196*(i+.5)),(bed,.045,.186),v_(WOOD,.2),r=.008,n=5) for i in range(10)]; [R.box((x_,.85,0),(.09,.10,1.9),CREO,r=.01,n=3) for x_ in np.linspace(b0-.2,b1+.2,5)]; [R.box(((b0+b1)/2,.90,s*1.0),(bed+.04,.12,.05),RUST,r=.01,n=4) for s in (-1,1)]
    if rails:
        for s in (-1,1): [R.box((x_,1.42,s*.975),(.07,.95,.045),v_(WOODX),r=.008,n=2) for x_ in np.linspace(b0-.1,b1+.1,5)]; [R.box(((b0+b1)/2,y,s*.94),(bed-.02,.12,.025),v_(WOOD,.25),r=.006,n=4) for y in (1.16,1.44,1.74)]
        [R.box((b0-.06,y,0),(.03,.12,1.86),v_(WOOD,.25),r=.006,n=3) for y in (1.16,1.44,1.74,2.0)]
    if load=='crates':
        for a,b,c,s_ in ((-1.45,-.45,0,(.8,.62,.7)),(-1.5,.42,0,(.7,.5,.8)),(-2.4,-.3,0,(.9,.72,.9)),(-1.45,-.4,.62,(.6,.45,.6))): crate(a,b,s_,rn.uniform(-.1,.1),y=.955+c); R.tag='truck'
    R.box((b1-.03,.80,-.75),(.03,.10,.16),S('plain',.06,(2.2,.12,.07),res=200,gloss=9.,dull=.1),r=.01); R.box((b1-.03,.80,.75),(.03,.10,.16),S('plain',.06,(2.2,.12,.07),res=200,gloss=9.,dull=.1),r=.01)
    turn(R,B,yaw,(x,0,z))
# ---- drums, crates, a leaning pallet, tyres, cones; each where somebody could have put it down
def drum(x,z,c=None,lying=None,y=0.):
    R.tag='goods'; sp=rustcoat(c or (.11,.045,.028),.62 if c else .9); pr=[(0,.872),(.27,.872),(.275,.885),(.290,.885),(.292,.86),(.285,.60),(.298,.585),(.285,.57),(.285,.31),(.298,.295),(.285,.28),(.292,.02),(.290,0)]; B=len(R.L); R.lathe(pr,(0,0,0),sp,n=30); R.lathe([(0,.012),(.03,.010),(.034,0)],(.17,.872,.05),RUST,n=10)
    if lying is not None:
        for q in R.L[B:]: q['P']=q['P'][...,[1,0,2]]*[1,1,-1]+[-.44,.298,0]
        put(R,[[(-.44,.298+.28*q*np.cos(a),.28*q*np.sin(a)) for a in np.linspace(0,2*pi,25)] for q in (.02,1.)],sp,(-1,0,0))
    turn(R,B,lying or rn.uniform(0,6),(x,y,z))
for x,z,c in ((2.15,1.05,None),(2.85,.95,(.05,.07,.085)),(2.5,1.72,None),(12.3,.95,None),(12.95,1.05,(.13,.10,.04)),(-5.9,12.9,None),(-6.6,13.3,(.05,.06,.05)),(-6.1,13.75,None)): drum(x,z,c)
drum(4.0,2.3,None,.5); drum(-5.0,14.2,None,-.7); drum(-1.1,-16.6,None); drum(-1.2,-15.9,(.11,.05,.03))
def crate(x,z,s=(1.0,.78,.78),yaw=0.,y=0.):
    R.tag='goods'; B=len(R.L); a,h,d=s; [R.box((0,h*(k+.5)/5,q*(d/2-.012)),(a,h/5-.012,.024),v_(WOOD,.2),r=.005,n=3) for k in range(5) for q in (-1,1)]; [R.box((q*(a/2-.012),h*(k+.5)/5,0),(.024,h/5-.012,d-.05),v_(WOOD,.2),r=.005,n=2) for k in range(5) for q in (-1,1)]; [R.box((0,h-.012,d*((k+.5)/5-.5)),(a,.024,d/5-.01),v_(WOOD,.2),r=.005,n=3) for k in range(5)]
    for q in (-1,1):
        for p in (-1,1): R.box((p*(a/2-.05),h/2,q*(d/2+.011)),(.09,h,.022),v_(WOODX,.1),r=.005,n=2)
        beam(R,(-a/2+.1,.08,q*(d/2+.011)),(a/2-.1,h-.08,q*(d/2+.011)),.09,.02,WOOD,r=.004,up=(0,0,1))
    turn(R,B,yaw,(x,y,z))
crate(-2.0,-10.6,yaw=.1); crate(-1.95,-11.9,(1.1,.8,.8),-.05); crate(-2.0,-11.1,(.9,.6,.7),.2,y=.79); crate(-3.2,-11.4,(.8,.7,.7),.5); crate(14.2,.95,(1.1,.8,.8),.04); crate(15.5,1.0,(.9,.7,.8),-.1); crate(14.6,.98,(.8,.5,.6),.15,y=.81)
def pallet(at,yaw,lean):
    R.tag='goods'; B=len(R.L); [R.box((-.5+.143*(k+.5),.055,0),(.11,.02,1.1),v_(WOODX,.2),r=.004,n=3) for k in range(7)]; [R.box((0,.0,q),(1.0,.09,.06),v_(WOOD,.2),r=.004,n=3) for q in (-.5,0,.5)]; [R.box((-.5+.3*(k+.5),-.055,0),(.11,.02,1.1),v_(WOODX,.2),r=.004,n=3) for k in range(4)]; c,s=np.cos(lean),np.sin(lean); M=np.array([[1,0,0],[0,c,-s],[0,s,c]])
    for q in R.L[B:]: q['P']=(q['P']+[0,0,.55])@M.T
    turn(R,B,yaw,at)
pallet((-.62,.06,-2.6),-pi/2,-1.32); pallet((-1.05,.06,-4.3),-pi/2,-1.24); pallet((-2.7,.1,-13.6),.2,0.); pallet((-2.72,.25,-13.58),.26,0.)
def tyre(x,z,y=0.,k=1.,lean=None):
    R.tag='goods'; r=.42*k; pr=[(r*.55,.10),(r*.62,.11),(r*.9,.11),(r*.99,.07),(r,-.07),(r*.9,-.11),(r*.62,-.11),(r*.55,-.10),(r*.55,.10)]; B=len(R.L); R.lathe(pr,(0,.11,0),TYR,n=30)
    if lean is not None:
        for q in R.L[B:]: P=q['P']-[0,.11,0]; c,s=np.cos(lean),np.sin(lean); q['P']=P@np.array([[c,-s,0],[s,c,0],[0,0,1]]).T+[0,r*abs(s)+.1*abs(c),0]
    turn(R,B,rn.uniform(0,6) if lean is None else 0.,(x,y,z))
for i in range(4): tyre(-3.3+rn.normal(0,.02),-16.9+rn.normal(0,.02),.22*i)
tyre(-2.5,-17.4); tyre(-.40,-8.8,lean=1.25)
def cone(x,z,yaw=0.,c=(.42,.060,.018)):
    R.tag='goods'; B=len(R.L); sp=S('plain',1.,c,res=420,gloss=2.,dull=.4,fn=lambda a,u,v,r:a*(.35+.8*cub(a,r,9,7))[...,None]); wh=V(sp,tint=np.array((.40,.36,.28),'f')); R.box((0,.02,0),(.34,.04,.34),sp,r=.012); R.lathe([(.022,.66),(.028,.655),(.055,.50)],(0,0,0),sp,n=18); R.lathe([(.0555,.50),(.086,.34)],(0,0,0),wh,n=18); R.lathe([(.086,.34),(.145,.04)],(0,0,0),sp,n=18); turn(R,B,yaw,(x,0,z))
for x,z in ((5.1,2.6),(10.2,2.9),(-3.4,6.2),(-9.,3.4),(-15.5,4.8),(13.8,6.2)): cone(x,z,rn.uniform(0,1.5))
R.tag='goods'; W2=S('w_steel',.10,(1.1,1.,.8),res=420,gloss=2.,dull=.3,weave=0); R.lathe([(0,1.1),(.30,1.08),(.52,.96),(.60,.72),(.60,-.72),(.52,-.96),(.30,-1.08),(0,-1.1)],(19.,1.0,1.15),rustcoat((.16,.15,.12),.55),n=30,axis='x'); [R.box((19.+s*.7,.22,1.15),(.12,.44,.9),RUST,r=.01) for s in (-1,1)]; B3((19.3,1.55,1.15),(19.3,2.0,1.15),.03,RUST,7)   # a tank on two feet by the front wall
truck(-10.6,-5.9,pi+.06,(.20,.19,.155)); truck(-15.9,-11.4,pi-.16,(.145,.060,.035),load=None,much=.75,rails=False); truck(-14.,-25.5,.12,(.055,.075,.065),load=None,much=.65)
