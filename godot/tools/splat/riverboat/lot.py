# lot.py: the sea wall, the walk along it, the wet lot and its puddles, lamps and poles, the cars that wait there
LX0,LX1,LZ=-41.5,-19.0,30.; R.tag='wall'; WT=S('j_board',.040,(.62,1.,1.6),res=420,gloss=3.,dull=.3,rot=0,weave=1); CONC=S('w_floor',.085,(1.12,1.,.84),res=420,gloss=3.,dull=.3,weave=4)
z=-LZ
while z<LZ:                                                # sheet planks on end, tarred, each its own; a timber cap; whalings with bolts
    w=rn.uniform(.24,.34); R.box((LX1+.06+rn.normal(0,.008),-1.85,z+w/2),(.09,3.75,w-.010),v_(WT,.22),r=.008,n=2,sides='XzZY'); z+=w
for z in np.arange(-LZ+2.,LZ,4.):
    R.box((LX1+.02,.045,z),(.46,.13,3.99),v_(CREOX,.1),r=.016,n=4)
    for y in (-.62,-1.75): R.box((LX1+.18,y,z),(.16,.24,3.98),v_(CREOX,.14),r=.014,n=4); [R.lathe([(0,.025),(.03,.02),(.035,0)],(LX1+.262,y,z+s),RUST,n=7,axis='x') for s in (-1.2,1.2)]
for z in np.arange(-LZ+1.,LZ,6.1):
    if not(-DZ-.6<z<DZ+.6): pile(LX1+.42,z,-.30,.15)
# the walk: slabs, a kerb, then the lot in big pieces with its joints, all wet
R.tag='lot'; 
for z in np.arange(-LZ,LZ,2.0): R.box((LX1-1.18,.010+rn.normal(0,.002),z+1.),(1.94,.06,1.988),v_(CONC,.10),r=.008,n=3,sides='YzZ')
for z in np.arange(-LZ,LZ,3.0): R.box((LX1-2.27,.075,z+1.5),(.20,.19,2.99),v_(V(CONC,base=.11),.08),r=.018,n=3,sides='YxXzZ')
TARM=S('w_floor',.030,(1.0,1.,1.04),res=420,gloss=7.,dull=.14,weave=4)
def lotted(a,u,v,r):
    n=cv2.resize(r.random((max(3,int(v[-1]*.8)),max(3,int(u[-1]*.8)))).astype('f'),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC); g=r.random((a.shape[0]//2+1,a.shape[1]//2+1)).astype('f'); g=cv2.resize(g,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR); return a*((.62+.7*n)*(.72+.56*g))[...,None]
xs=np.linspace(LX0,LX1-2.37,6); zs=np.linspace(-LZ,LZ,13); lie=lambda X,Z:.010*np.sin(X*.55+1)*np.sin(Z*.38)+.006*np.sin(X*1.3+Z*.9)
for a,b in zip(xs[:-1],xs[1:]):
    for c,d in zip(zs[:-1],zs[1:]): X,Z=np.meshgrid(np.linspace(a,b,7),np.linspace(c,d,8)); put(R,np.stack([X,lie(X,Z)-.006,Z],2),V(v_(TARM,.07),fn=lotted),(0,1,0),w=b-a,h=d-c)
PAINT=S('p_white',.20,(1.3,1.02,.52),res=420,gloss=6.,dull=.18,weave=0,fn=lambda a,u,v,r:a*(.35+.65*(cv2.resize(r.random((max(2,len(v)//5),max(2,len(u)//5))).astype('f'),(len(u),len(v)))>.33))[...,None])
def stripe(x0,z0,x1,z1,w=.11):
    n=max(2,int(np.hypot(x1-x0,z1-z0)/.5)); t=np.linspace(0,1,n); d=np.array([z0-z1,x1-x0],float); d/=np.linalg.norm(d); put(R,[[(x0+(x1-x0)*q+s*d[0]*w/2,lie(x0+(x1-x0)*q,z0+(z1-z0)*q)+.001,z0+(z1-z0)*q+s*d[1]*w/2) for q in t] for s in (-1,1)],PAINT,(0,1,0))
for x in (-36.5,-27.0):
    stripe(x,-25.,x,25.)
    for z in np.arange(-25,25.1,3.05): stripe(x-2.55,z,x+2.55,z)
def puddle(x,z,a,b,seed):
    r=np.random.default_rng(seed); n=40; t=np.linspace(0,2*pi,n+1)[:-1]; k=1+sum(r.uniform(.10,.26)/i*np.sin(t*i+r.uniform(0,6)) for i in range(2,7)); q=np.stack([x+a*k*np.cos(t),np.full(n,.0),z+b*k*np.sin(t)],1); y=max(lie(q[:,0],q[:,2]))-.002; q[:,1]=y; P=np.concatenate([[[x,y,z]],q]); F=[(0,1+(i+1)%n,1+i) for i in range(n)]; g=np.cross(P[F[0][1]]-P[0],P[F[0][2]]-P[0])[1]>0
    R.soup(P,np.stack([P[:,0]-x+2.4*a,P[:,2]-z+2.4*b],1),[f if g else f[::-1] for f in F],S('plain',.006,(1.,1.,1.1),res=40,gloss=15.,dull=.03,weave=0),4.8*a,4.8*b,N=np.tile([[0,1.,0]],(n+1,1)))
for i in range(30): puddle(rn.uniform(LX0+1,LX1-3.5),rn.uniform(-26,26),rn.uniform(.4,1.7),rn.uniform(.35,1.2),i)
gap=(Sz1-.02,Sz1+1.1)
for a,b in ((-LZ,gap[0]),(gap[1],LZ)): piperail([(LX1-.32,.05,a),(LX1-.32,.05,b)],0,sub=0,every=2.0)
# ---- lamps of the lot: tall poles with one arm, sodium; lanterns along the walk; the poles that carry the wires
def street(x,z,yaw,h=6.3,w=170.):
    R.tag='street'; e=np.array([np.sin(yaw),0,np.cos(yaw)]); o=np.array([x,0,z],float); up=np.array([0,1.,0]); R.lathe([(.075,h),(.085,h*.5),(.11,.5),(.16,.42),(.17,.05),(.24,.03),(.24,0)],o,V(RUST,base=.045),n=14); R.tube([o+up*(h-.3),o+up*(h-.02)+e*.10,o+up*(h+.12)+e*.55,o+up*(h+.10)+e*1.25],.035,V(RUST,base=.045),n=9); c=o+up*(h+.02)+e*1.55; R.box(c,(.34,.17,.68) if abs(e[2])>.5 else (.68,.17,.34),V(RUST,base=.05),r=.05); R.tag='lamp'; R.box(c-up*.085,(.24,.05,.50) if abs(e[2])>.5 else (.50,.05,.24),GLOWS(11.,(1.,.55,.18)),r=.02); light(c-up*.22,w,(1.,.50,.15),.16)
street(-29.9,24.,pi); street(-29.9,-24.,0.); street(-41.,2.,pi/2); street(-37.6,11.5,pi/2,6.6); street(-22.2,-16.,-pi/2,w=130.); street(-22.2,19.,-pi/2,w=130.)
for z in (-27.,-20.,-12.,-5.,11.5,16.5,24.): lantern((LX1-1.9,2.75,z),w=18.,k=1.25,foot=.04)
R.tag='street'
def pole(x,z):
    R.tag='street'; R.lathe([(0,10.2),(.11,10.19),(.17,0)],(x,0,z),CREOX,n=12)
    for y,l in ((9.6,2.5),(8.75,2.0)): R.box((x,y,z),(l,.11,.10),CREO,r=.012,n=2); [R.lathe([(0,.16),(.03,.14),(.045,.09),(.03,.07),(.045,.02),(.02,0)],(x+q*l/2,y+.05,z),S('plain',.16,(.8,1.1,1.),res=200,gloss=8.),n=10) for q in (-.9,-.35,.35,.9)]
for z in (-29.,-7.,15.): pole(-42.6,z)
for z0,z1 in ((-29.,-7.),(-7.,15.)):
    for y,l in ((9.76,2.5),(8.9,2.0)):
        for q in (-.9,-.35,.35,.9): t=np.linspace(0,1,18); R.tube([(-42.6+q*l/2,y-.8*4*u*(1-u),z0+(z1-z0)*u) for u in t],.011,IRON,n=4)
# ---- cars of his paintings: long, low, chromed, rain on them
CHR=S('plain',.16,(1.,.98,.95),res=420,gloss=15.,dull=.08,weave=0); GLS=S('plain',.006,(1.,1.05,1.1),res=120,gloss=15.,dull=.03,weave=0); TYRE=S('plain',.010,(1.,1.,1.),res=300,gloss=1.,dull=.4,weave=0)
def car(x,z,yaw,col,kind='sedan'):
    """its nose to -z before it is turned"""
    R.tag='car'; B=len(R.L); PAINT_=S('w_green',1.,(1,1,1),res=420,gloss=12.,dull=.10,weave=0,soft=.35); PAINT_=V(PAINT_,base=1.,tint=np.array(col,'f')); van=kind=='van'; pick=kind=='pickup'
    T_=dict(sedan=[(-2.50,.60,.42,.70,.01),(-2.46,.78,.36,.80,.02),(-2.25,.88,.32,.86,.03),(-1.5,.925,.30,.92,.035),(-.85,.94,.29,.95,.03),(-.3,.945,.29,.955,.01),(.9,.945,.29,.955,.01),(1.35,.94,.30,.95,.02),(1.9,.92,.33,.93,.03),(2.35,.88,.38,.90,.025),(2.50,.80,.42,.84,.02),(2.55,.66,.46,.74,.01)],
     van=[(-2.20,.70,.46,1.05,.01),(-2.16,.84,.40,1.16,.02),(-1.95,.92,.34,1.22,.03),(-1.3,.96,.31,1.25,.02),(0,.97,.30,1.25,.01),(1.6,.97,.30,1.25,.01),(2.25,.96,.34,1.25,.01),(2.34,.90,.40,1.22,.01)],
     pickup=[(-2.45,.62,.48,.82,.01),(-2.42,.80,.42,.94,.03),(-2.1,.88,.38,1.02,.05),(-1.3,.92,.36,1.06,.05),(-.7,.94,.36,1.06,.02),(.5,.94,.36,1.06,.0),(.55,.94,.36,1.06,.0),(2.3,.94,.38,1.06,.0),(2.42,.90,.42,1.02,.0)])[kind]; T_=np.array(T_); zz=np.unique(np.concatenate([np.linspace(T_[0,0],T_[-1,0],30),T_[:,0]])); I=[np.interp(zz,T_[:,0],T_[:,k]) for k in range(1,5)]
    sec=lambda w,a,b,c:[(0,a),(w*.84,a),(w*.94,a+.04),(w*.985,a+(b-a)*.22),(w,a+(b-a)*.45),(w*.995,a+(b-a)*.62),(w*.965,a+(b-a)*.80),(w*.93,b-.05),(w*.86,b-.008),(w*.70,b+c*.5),(w*.35,b+c*.9),(0,b+c)]
    P=np.array([[(s*px,py,q) for px,py in (sec(*[i[j] for i in I]) if s>0 else sec(*[i[j] for i in I])[::-1])] for j,q in enumerate(zz) for s in ()]) if 0 else None
    for s in (-1,1): P=np.array([[(s*px,py,q) for px,py in sec(*[i[j] for i in I])] for j,q in enumerate(zz)]); nn=np.zeros_like(P); nn[...,0]=s*.6; nn[...,1]=np.where(np.arange(12)>6,1.,np.where(np.arange(12)<2,-1.,.1)); put(R,P,PAINT_,nn,w=3.2,h=5.)
    for j,o in ((0,-1),(-1,1)): Q=sec(*[i[j] for i in I]); L_=np.array([[(s*px*1.0,py,zz[j]) for px,py in Q] for s in (-1,1)]); put(R,L_,PAINT_,(0,0,o))
    # the glass house, its pillars, the roof
    b0,b1,t0_,t1_,yb,yt,wb,wt=dict(sedan=(-.95,1.62,-.38,1.05,.95,1.44,.80,.62),van=(-1.95,2.28,-1.45,2.22,1.25,1.98,.93,.84),pickup=(-.72,.50,-.25,.44,1.05,1.62,.82,.68))[kind]
    c=[np.array(p,float) for p in ((-wb,yb,b0),(wb,yb,b0),(wb,yb,b1),(-wb,yb,b1),(-wt,yt,t0_),(wt,yt,t0_),(wt,yt,t1_),(-wt,yt,t1_))]; nx=(3 if van else 2 if not pick else 1)
    for (a,b,d,e),o in (((0,1,5,4),(0,.3,-1)),((1,2,6,5),(1,.2,0)),((2,3,7,6),(0,.3,1)),((3,0,4,7),(-1,.2,0))):
        blind=van and o[0]!=0; put(R,[[c[e]+(c[d]-c[e])*u for u in np.linspace(0,1,4)],[c[a]+(c[b]-c[a])*u for u in np.linspace(0,1,4)]],GLS,o)
        if o[0]:
            for k_ in range(1,nx+(0 if not blind else 0)): u=k_/nx; beam(R,c[a]+(c[b]-c[a])*u,c[e]+(c[d]-c[e])*u,.07,.035,PAINT_,r=.008,up=(0,0,1))
            if blind: q=[c[a]+(c[b]-c[a])*(.36 if o[0]>0 else 0.),c[a]+(c[b]-c[a])*(1. if o[0]>0 else .64),c[e]+(c[d]-c[e])*(1. if o[0]>0 else .64),c[e]+(c[d]-c[e])*(.36 if o[0]>0 else 0.)]; q=[w_+np.array([o[0]*.012,0,0]) for w_ in q]; put(R,[[q[3],q[2]],[q[0],q[1]]],PAINT_,o)
    for a in range(4): beam(R,c[a],c[a+4],.075,.055,PAINT_,r=.014,up=(0,0,1)); B3(c[a]+[0,.005,0],c[(a+1)%4]+[0,.005,0],.014,CHR,7); B3(c[a+4],c[4+(a+1)%4],.022,PAINT_,7)
    X,Z=np.meshgrid(np.linspace(-1,1,13),np.linspace(0,1,13)); y=yt+.065*(1-X**4)*(1-(2*Z-1)**4); put(R,np.stack([X*wt,y,t0_+(t1_-t0_)*Z],2),PAINT_,(0,1,0))
    if pick: put(R,[[(x_,1.068,z_) for x_ in (-.80,.80)] for z_ in (.62,2.34)],V(DARK,base=.01),(0,1,0)); [R.box((s*.86,1.08,1.48),(.10,.04,1.86),PAINT_,r=.015) for s in (-1,1)]; R.box((0,1.08,2.38),(1.7,.05,.06),PAINT_,r=.015)
    W0,W1=(zz[0]+.85,zz[-1]-1.05) if not van else (-1.32,1.42); wd=.945 if not van else .97
    for s in (-1,1):
        for wz in (W0,W1):
            R.lathe([(0,.006),(.385,.006),(.40,0)] if s>0 else [(.40,0),(.385,-.006),(0,-.006)],(s*(wd-.006),.36,wz),V(DARK,base=.003),n=28,axis='x'); R.lathe([(.395,.016),(.41,.010),(.41,-.02)] if s>0 else [(.41,.02),(.41,-.010),(.395,-.016)],(s*wd,.36,wz),CHR if not van else PAINT_,n=28,axis='x')
            pr=[(.20,.030),(.225,.045),(.300,.045),(.335,.020),(.345,-.01),(.345,-.19)]; R.lathe(pr if s>0 else [(a,-b) for a,b in pr[::-1]],(s*(wd+.0),.343,wz),TYRE,n=32,axis='x'); ph=[(0,.055),(.06,.052),(.075,.040),(.17,.030),(.205,.034),(.212,.020)]; R.lathe(ph if s>0 else [(a,-b) for a,b in ph[::-1]],(s*wd,.343,wz),CHR,n=26,axis='x')
        B3((s*(wd+.004),.62,zz[0]+.3),(s*(wd+.004),.62,zz[-1]-.25),.012,CHR,6); [R.box((s*(wd-.01),yb-.11,h_),(.035,.022,.13),CHR,r=.008) for h_ in ((-.05,.95) if kind=='sedan' else (-.75,))]
        f=.66 if kind=='sedan' else .72; R.lathe([(.095,.02),(.105,.01),(.105,-.02)][::1],(s*.62,f,zz[0]-.0),CHR,n=20,axis='z') if 0 else None
        for sx in ((.52,.74) if kind=='sedan' else (.66,)):
            q=np.array((s*sx,f,zz[0]-.012)); a_=np.linspace(0,2*pi,21); R.tube([q+[.098*np.cos(t),.098*np.sin(t),0] for t in a_],.013,CHR,n=7); put(R,[[q+[.09*k_*np.cos(t),.09*k_*np.sin(t),-.018*(1-k_*k_)] for t in a_] for k_ in (.01,.5,1.)],S('plain',.20,(1.,1.,.96),res=200,gloss=15.,dull=.04),(0,0,-1))
        rb=S('plain',.07,(2.4,.10,.06),res=260,gloss=14.,dull=.08); R.box((s*(.66 if kind=='sedan' else .80),.74 if kind=='sedan' else .86,zz[-1]+.004),(.24,.11,.03) if kind=='sedan' else (.10,.22,.03),rb,r=.012); R.box((s*.98 if not van else s*1.02,yb+.05,b0+.38),(.12,.07,.05),CHR,r=.02)
    for y_ in np.linspace(.50,.72,6): B3((-.40,y_,zz[0]-.006),(.40,y_,zz[0]-.006),.008,CHR,6)
    for o,q in ((-1,zz[0]),(1,zz[-1])): t=np.linspace(-1,1,15); R.tube([(.93*u,.44,q+o*(.10-.16*abs(u)**5)) for u in t],.062,CHR,n=10); R.tube([(.93*u,.36,q+o*(.085-.16*abs(u)**5)) for u in t],.045,CHR,n=8); R.box((0,.47 if o<0 else .58,q+o*.165 if o<0 else q+.012),(.31,.16,.008),S('plain',.16,(1.15,1.,.7),res=200,gloss=5.),r=.003)
    for s in (-1,1): B3((s*.25,yb+.03,b0+.02),(s*.25+.34,yb+.21,b0+.24),.007,IRON,5)
    turn(R,B,yaw,(x,0,z))
car(-25.9,11.6,pi/2,(.030,.040,.026)); car(-27.3,-4.6,pi/2+.03,(.060,.017,.012),'van'); car(-36.3,-7.6,-pi/2,(.11,.085,.045)); car(-36.2,-1.5,-pi/2+.02,(.018,.028,.050)); car(-36.4,4.6,-pi/2-.02,(.075,.020,.015),'pickup'); car(-27.,-13.7,pi/2-.02,(.025,.026,.030)); car(-36.,16.8,-pi/2,(.13,.125,.11)); car(-28.9,19.8,pi/2+.02,(.075,.018,.014),'van')
# ---- along the walk: three newspaper boxes, a bin, a bench, a big iron bin
for i,c in enumerate(((.085,.014,.010),(.014,.030,.070),(.020,.022,.022))):
    x,z=LX1-2.75,-2.6+i*1.0; sp=S('w_green',1.,c,res=420,gloss=9.,dull=.14,soft=.35,weave=0); R.tag='goods'; R.box((x,.66,z),(.46,.86,.46),sp,r=.02); R.box((x,.14,z),(.10,.28,.10),sp,r=.01); R.box((x,.02,z),(.44,.03,.44),sp,r=.01); R.box((x+.02,1.14,z),(.52,.12,.50),V(sp,tint=sp['tint']*.7),r=.04); R.box((x+.236,.82,z),(.012,.30,.34),S('card',.35,(1.1,1.,.8),res=420,gloss=8.,dull=.1),r=.003); R.box((x+.245,.50,z),(.02,.03,.22),CHR,r=.006)
R.lathe([(.27,1.02),(.30,1.0),(.29,.94),(.25,.0)],(LX1-2.7,.02,1.9),V(RUST,base=.05),n=20); R.lathe([(0,1.24),(.10,1.22),(.30,1.05),(.30,1.0)],(LX1-2.7,.02,1.9),V(RUST,base=.04),n=20)
x,z=-22.9,-9.6; R.box((x,.72,z),(1.5,1.1,2.7),S('w_green',1.,(.020,.032,.026),res=420,gloss=6.,dull=.2,soft=.5,weave=0),r=.03,n=3); R.box((x+.08,1.33,z),(1.5,.08,2.74),V(IRON,base=.02),r=.03,tilt=(0,-.12)); [R.box((x+.77,.75,z+q),(.05,1.05,.07),RUST,r=.01) for q in (-1.2,-.6,0,.6,1.2)]
