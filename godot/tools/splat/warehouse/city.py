# city.py: the town on its table, out of his salvage: tins, blocks, boxes. Every house stands where it stood and is as high as it was (CityLights.gd reckons with that: a flat thing over the street is a roof to it, so what is small here leans a hair)
R.tag='table'; TX0,TX1,TZ0,TZ1,TY=-2.30,2.10,-2.05,.65,.70
R.add(np.array([[[x,TY,z] for x in np.linspace(TX0+.03,TX1-.03,7)] for z in np.linspace(TZ0+.03,TZ1-.03,5)]),S('w_floor',.030,(1.02,1.,.96),res=760,gloss=1.2,dull=.34,weave=0))
def rim(p,q):
    W_=(p,q); L=fr(*W_)[4]; bx(R,W_,L/2,TY-.030,L,.082,.030,-.015,RUST,r=.006,n=10,rough=.0015); bx(R,W_,L/2,TY+.006,L,.010,.050,-.025,RUST,r=.004,n=10); rivets([pt(W_,u,TY-.032,.001) for u in np.arange(.09,L-.05,.22)],E3(W_)[1],.009,RUST)
for p,q in (((TX0,TZ1),(TX1,TZ1)),((TX1,TZ1),(TX1,TZ0)),((TX1,TZ0),(TX0,TZ0)),((TX0,TZ0),(TX0,TZ1))): rim(p,q)
R.box(((TX0+TX1)/2,TY-.06,(TZ0+TZ1)/2),(TX1-TX0-.08,.03,TZ1-TZ0-.08),OAKX,r=.003,n=4)
for x in (-2.10,-.10,1.90):
    R.box((x,.585,(TZ0+TZ1)/2),(.07,.09,TZ1-TZ0-.14),STEELX,r=.005,n=5)
    for z in (-1.85,.45):
        R.box((x,.30,z),(.10,.60,.10),OAK,r=.008,n=5,rough=.0012); R.box((x,.05,z),(.118,.10,.118),STEEL,r=.005); R.box((x,.006,z),(.17,.012,.17),STEEL,r=.003); s=1 if z<0 else -1; beam(R,(x,.20,z+s*.04),(x,.55,z+s*.42),.045,.045,OAKX,r=.005); rivets([(x+.052,y,z+dz) for y in (.03,.075) for dz in (-.03,.03)]+[],(1,0,0),.007)
beam(R,(-2.1,.17,-.70),(1.9,.17,-.70),.05,.07,OAKX,r=.006); [beam(R,(x,.17,-1.85),(x,.17,.45),.045,.06,OAKX,r=.006) for x in (-2.1,-.1,1.9)]
# wires under it, drooping from board to board, and the heavy lead to the wall
for i in range(9): x=-1.9+.43*i+rn.uniform(-.05,.05); t=np.linspace(0,1,24); z0,z1=-1.7+rn.uniform(0,.4),.1+rn.uniform(0,.3); R.tube(np.stack([x+.10*np.sin(t*5+i),.61-.17*np.sin(t*pi)*(1+.4*np.sin(t*9+i)),z0+(z1-z0)*t],1),.0045,V(RUBBER,tint=np.array([[1,1,1],[1.6,.5,.4],[.6,.8,1.5]][i%3],'f')),n=6)
# ---- the river: crushed blue glass between two quays
qa=lambda s:(-.78+s*.64,-2.02+s*2.64); W_R=.42
R.tag='city'; k=np.linspace(0,1,9); QL=np.array([qa(s) for s in k]); 
R.add(np.array([[[x+W_R*t,TY+.0012,z] for t in (0,1)] for x,z in QL[::-1]])[:, :],S('plain',.010,(.55,.95,1.3),res=300,gloss=8.,dull=.06,weave=0)); 
def shards(n,y,lo,hi,col,seed):
    g=np.random.default_rng(seed); s=g.random(n); t=g.uniform(.025,.975,n); c=np.stack([-.78+s*.64+W_R*t,np.full(n,y),-2.02+s*2.64],1); r=g.uniform(lo,hi,n); a=g.uniform(0,6.28,n); P,F,uv=[],[],[]
    for i in range(n):
        m=int(g.integers(3,6)); an=a[i]+np.sort(g.uniform(0,6.28,m)); b=len(P); tip=c[i]+[0,r[i]*g.uniform(.25,.7),0]; P.append(tip); uv.append((.01,.01)); [(P.append(c[i]+r[i]*np.array([np.cos(x),g.uniform(-.1,.15),np.sin(x)])),uv.append((.01+.008*np.cos(x),.01+.008*np.sin(x)))) for x in an]; F+=[(b,b+1+(j+1)%m,b+1+j) for j in range(m)]
    P=np.array(P); F=np.array(F); R.soup(P[F].reshape(-1,3),np.array(uv)[F].reshape(-1,2),np.arange(len(F)*3).reshape(-1,3),col,.02,.02,smooth=False)
for i,(b,t) in enumerate(((.030,(.45,.95,1.5)),(.055,(.35,.9,1.5)),(.018,(.5,.8,1.3)),(.11,(.7,1.05,1.3)))): shards((900,700,800,160)[i],TY+.0015,.0045,(.013,.011,.016,.007)[i],S('plain',b,t,res=400,gloss=13.,dull=.07,weave=0),i+3)
for o in (0.,W_R):                                          # the quays: cut stone, a rail of pins and wire
    p,q=np.array([qa(0)[0]+o,0,qa(0)[1]]),np.array([qa(1)[0]+o,0,qa(1)[1]]); beam(R,p+[0,TY+.006,0],q+[0,TY+.0062,0],.022,.014,V(WALL,base=.12,res=900),r=.002); B3(p+[0,TY+.030,0],q+[0,TY+.0306,0],.0009,BRASS,5)
    m=44; [B3(p+(q-p)*(i+.5)/m+[0,TY+.010,0],p+(q-p)*(i+.5)/m+[0,TY+.0305,0],.0008,BRASS,4) for i in range(m)]
# ---- the houses
OLD=[(a,b) for n,a,b in json.load(open(WAR+'/old.json')) if abs(a[1]-.70)<.006 and b[1]>.745 and a[0]>-2.3 and b[0]<2.1 and a[2]>-2.05 and b[2]<.65 and .05<b[0]-a[0]<.25 and .05<b[2]-a[2]<.25]; print('houses',len(OLD))
HS=[V(RUST,res=900,edge_w=.002),V(GREEN,res=900,edge_w=.002,tint=np.array((1.25,1.,.86),'f'),soft=.5),V(TIN,res=900,base=.085),V(OAK,res=900,base=.075,edge_w=.002,tint=np.array((.62,1.,1.55),'f'),soft=.6),V(STEEL,res=900,base=.075,edge_w=.002),V(CARD,res=900,base=.17),V(WALL,res=900,base=.15),S('boxred',.060,(.62,1.05,1.35),soft=.6,res=900,gloss=.6,dull=.4,weave=0),S('boxgrey',.10,(1.02,1.,.92),res=900,gloss=.6,dull=.4,weave=0)]
LITS=[BULB(.50,(1.,.41,.075)),BULB(.80,(1.,.47,.10)),BULB(.30,(1.,.34,.05)),BULB(.48,(1.,.53,.16))]; DIM=S('plain',.012,(.7,.95,1.2),res=300,gloss=10.,dull=.06,weave=0); FRM=S('plain',.045,(1.1,1.,.85),res=300,gloss=.6,dull=.4,weave=0)
def quads(Q,sp,sc=1.):
    """many small four-cornered bits (n,4,3), each with its own little piece of the stuff"""
    if len(Q)==0: return
    Q=np.asarray(Q,float); n=len(Q); P=Q.reshape(-1,3); g=rn.random((n,1,2))*.7; w=.30*sc; uv=(g+np.array([[0,0],[0,.28],[.28,.28],[.28,0]])[None])*w; i=np.arange(n)[:,None]*4; R.soup(P,uv.reshape(-1,2),np.concatenate([i+[0,1,2],i+[0,2,3]],1).reshape(-1,3),sp,w,w,smooth=False)
def face(o,e,n_,L,H,sp,fl,lit,g,far=False,shop=True):
    """a house front from o (its lower left corner seen from outside) along e: windows let in by two millimetres, a sill and a head to each, some lit. Returns nothing: it is all laid in at once"""
    up=np.array([0,1.,0]); nx=max(2,int(round(L/.026))); ny=max(1,int(round((H-.012)/fl))); fx,fy=L/nx,(H-.010)/ny; ww,wh=fx*.50,fy*.52; dp=-.0022; eps=.0007; wall,rev,pan,sil=[],[],{i:[] for i in range(5)},[]; A=lambda u,y,d=0.:o+e*u+up*y+n_*d
    y0s=[fy*j+fy*.26 for j in range(ny)]
    for j in range(ny):
        yb,yt=fy*j,fy*(j+1) if j<ny-1 else H; a,b=y0s[j],y0s[j]+wh; sh=shop and j==0 and g.random()<.8; x1,x0=(.90,.10) if sh else (.5+ww/fx/2,.5-ww/fx/2); a=yb+fy*.10 if sh else a; b=yb+fy*.72 if sh else b
        wall+=[[A(0,a),A(0,yb),A(L,yb),A(L,a)],[A(0,yt),A(0,b),A(L,b),A(L,yt)]]; us=[0]
        for i in range(nx): us+=[fx*(i+x0),fx*(i+x1)]
        us.append(L)
        for i in range(0,len(us)-1,2): wall.append([A(us[i],b),A(us[i],a),A(us[i+1],a),A(us[i+1],b)])
        for i in range(nx):
            c,d=us[1+2*i],us[2+2*i]; rev+=[[A(c,b),A(c,a),A(c,a,dp),A(c,b,dp)],[A(d,b,dp),A(d,a,dp),A(d,a),A(d,b)],[A(c,b),A(c,b-eps,dp),A(d,b-eps,dp),A(d,b)],[A(c,a+eps,dp),A(c,a),A(d,a),A(d,a+eps,dp)]]
            k=int(g.integers(4)) if g.random()<lit*(1.5 if sh else 1.) else 4; pan[k].append([A(c,b,dp),A(c,a,dp),A(d,a,dp),A(d,b,dp)])
            if not far:
                s=.0016; sil+=[[A(c-.0015,a+.0004,.0022),A(c-.0015,a-.0022,.0022),A(d+.0015,a-.0022,.0022),A(d+.0015,a+.0004,.0022)],[A(c-.0015,a+.0016,-.0004),A(c-.0015,a+.0004,.0022),A(d+.0015,a+.0004,.0022),A(d+.0015,a+.0016,-.0004)]]; m=(c+d)/2; t=.0005; q=(a+b)/2; sil+=[[A(m-t,b,dp+.0006),A(m-t,a,dp+.0006),A(m+t,a,dp+.0006),A(m+t,b,dp+.0006)],[A(c,q+t,dp+.0007),A(c,q-t,dp+.0007),A(d,q-t,dp+.0007),A(d,q+t,dp+.0007)]]
    W=np.array(wall); P=W.reshape(-1,3); r_=P-o; uv=np.stack([r_@e,H-r_[:,1]],1); i=np.arange(len(W))[:,None]*4; R.soup(P,uv,np.concatenate([i+[0,1,2],i+[0,2,3]],1).reshape(-1,3),sp,L,H,smooth=False)
    quads(rev,V(sp,base=sp['base']*.75)); quads(sil,FRM); quads(pan[4],DIM); [quads(pan[k],LITS[k]) for k in range(4)]
def house(a,b,i):
    g=np.random.default_rng(900+i); x0,_,z0=a; x1,h1,z1=b; H=h1-TY; cx,cz=(x0+x1)/2,(z0+z1)/2; sp=HS[int(g.integers(len(HS)))]; sp=V(sp,base=sp['base']*g.uniform(.50,.92),tint=sp['tint']*np.array([g.uniform(.95,1.12),1.,g.uniform(.85,1.05)],'f')); fl=g.uniform(.026,.034); lit=g.uniform(.25,.8); y0=TY+.003
    R.box((cx,TY+.0012,cz),(x1-x0+.022,.0036,z1-z0+.022),V(WALL,base=.10,res=700),r=.001,sides='YxXzZ')      # the pavement it stands on
    for o,e,n_,L in (((x0,z1),(1,0),(0,1),x1-x0),((x1,z1),(0,-1),(1,0),z1-z0),((x1,z0),(-1,0),(0,-1),x1-x0),((x0,z0),(0,1),(-1,0),z1-z0)): face(np.array([o[0],y0,o[1]]),np.array([e[0],0,e[1]],float),np.array([n_[0],0,n_[1]],float),L,H-.003,sp,fl,lit,g,far=n_[1]<0)
    c=.0045; rs=V(sp,base=sp['base']*.9); [R.box((cx+dx,h1+.0012,cz+dz),(sx,.0075,sz),rs,r=.0012,sides='YxXzZ') for dx,dz,sx,sz in ((0,(z1-z0)/2-c/2+.002,x1-x0+.006,c),(0,-(z1-z0)/2+c/2-.002,x1-x0+.006,c),((x1-x0)/2-c/2+.002,0,c,z1-z0),(-(x1-x0)/2+c/2-.002,0,c,z1-z0))]
    R.flat((x0+.002,h1-.0005,z0+.002),(x1-x0-.004,0,0),(0,0,z1-z0-.004),V(TIN,res=900,base=g.uniform(.03,.08)))
    for _ in range(int(g.integers(1,4))): w=g.uniform(.012,.032); d=g.uniform(.012,.030); hh=g.uniform(.006,.018); R.box((cx+g.uniform(-.3,.3)*(x1-x0),h1+hh/2-.001,cz+g.uniform(-.3,.3)*(z1-z0)),(w,hh,d),HS[int(g.integers(5))],r=.0012,sides='YxXzZ')
    if g.random()<.5: x,z=cx+g.uniform(-.28,.28)*(x1-x0),cz+g.uniform(-.28,.28)*(z1-z0); B3((x,h1,z),(x,h1+g.uniform(.02,.05),z),.0012,IRON,5)
    if H>.18 and g.random()<.8:                                # a water tank on its legs
        x,z=cx+g.uniform(-.2,.2)*(x1-x0),cz+g.uniform(-.2,.2)*(z1-z0); R.lathe([(0,.046),(.011,.037),(.0105,.018),(0,.0178)],(x,h1,z),V(OAK,res=900),n=12); [B3((x+.008*s,h1-.001,z+.008*t),(x+.008*s,h1+.019,z+.008*t),.0009,IRON,4) for s in (-1,1) for t in (-1,1)]
    if H>.24: B3((cx,h1,cz),(cx,h1+.10,cz),.0011,IRON,5); R.lathe([(0,.0035),(.0026,.0012),(.0026,-.0012),(0,-.0035)],(cx,h1+.102,cz),BULB(2.2,(1.,.18,.08)),n=8)
    if g.random()<.22:                                         # a name over the door, lit
        y=min(TY+.045,h1-.01); R.box((cx,y,z1+.0035),(min(.07,(x1-x0)*.6),.011,.003),BULB(1.3,[(1.,.35,.12),(.35,.9,.55),(1.,.75,.35),(.4,.6,1.)][int(g.integers(4))]),r=.001)
for i,(a,b) in enumerate(OLD): house(a,b,i)
# ---- the streets: a lamp at every corner and one between, kerb light on the asphalt, a few cars waiting
XS=[-2.02,-1.765,-1.505,-1.255,-1.0,-.745,-.50,.285,.535,.795,1.05,1.30,1.565,1.825]; ZS_=[.365,.095,-.17,-.445,-.705,-.965,-1.24,-1.51,-1.77]
water=lambda x,z:(-.78+(z+2.02)/2.64*.64-.02)<x<(-.78+(z+2.02)/2.64*.64+W_R+.02)
post=lambda x,z,h=.034:(R.tube([(x,TY,z),(x,TY+h*.9,z),(x+.004,TY+h,z)],[.0011,.0008,.0006],IRON,n=5),R.lathe([(0,.0026),(.0022,.001),(.0022,-.001),(0,-.0026)],(x+.0055,TY+h-.001,z),BULB(6.),n=8))
nl=0
for x in XS:
    for j,z in enumerate(ZS_):
        if water(x,z): continue
        post(x-.022,z-.022); R.lights.append(dict(at=(x-.016,TY+.040,z-.022),w=.055,c=(1.,.60,.24),r=.004)); nl+=1
        zz=z+.135
        if zz<.62 and not water(x,zz): post(x+.022,zz); R.lights.append(dict(at=(x+.026,TY+.040,zz),w=.035,c=(1.,.62,.27),r=.004)); nl+=1
print('street lamps',nl)
def dash(p,q,n,w=.0016,l=.010):
    p,q=np.array(p,float),np.array(q,float); e=(q-p)/np.linalg.norm(q-p); s_=np.array([-e[2],0,e[0]])*w/2; Q=[]
    for i in range(n): c=p+(q-p)*(i+.5)/n; Q.append([c-s_-e*l/2,c-s_+e*l/2,c+s_+e*l/2,c+s_-e*l/2])
    Q=np.array(Q); nn=np.cross(Q[0][1]-Q[0][0],Q[0][2]-Q[0][0]); quads(Q if nn[1]>0 else Q[:,::-1],S('plain',.30,(1.1,.9,.5),res=200,weave=0))
for x in XS: dash((x,TY+.0007,-2.0),(x,TY+.0007,.6),90)
for z in ZS_: dash((-2.25,TY+.0007,z),(qa((z+2.02)/2.64)[0]-.03,TY+.0007,z),40) ; dash((qa((z+2.02)/2.64)[0]+W_R+.03,TY+.0007,z),(2.05,TY+.0007,z),44)
for i in range(46):                                         # cars, each on its own side of the street
    ns=rn.random()<.5; f=1 if rn.random()<.5 else -1
    if ns: x=XS[int(rn.integers(len(XS)))]+f*.011; z=rn.uniform(-1.95,.55); yaw=0. if f>0 else pi
    else: z=ZS_[int(rn.integers(len(ZS_)))]-f*.011; x=rn.uniform(-2.2,2.); yaw=pi/2*f
    if water(x,z): continue
    B=len(R.L); c=[(1.6,.5,.4),(.5,.8,1.4),(1.,1.,.9),(.5,1.2,.8),(1.5,1.2,.5)][int(rn.integers(5))]; sp=S('plain',.06,c,res=500,gloss=6.,dull=.10,weave=0); R.box((0,.0040,0),(.0105,.0042,.024),sp,r=.0014,sides='YxXzZ'); R.box((0,.0074,-.001),(.0088,.0036,.012),V(DIM,base=.02),r=.0014,sides='YxXzZ'); [R.box((s*.0034,.0044,.0121),(.0020,.0014,.0006),BULB(3.,(1.,.85,.55)),r=.0002) for s in (-1,1)]; [R.box((s*.0036,.0044,-.0121),(.0020,.0012,.0006),BULB(1.6,(1.,.10,.04)),r=.0002) for s in (-1,1)]; turn(R,B,yaw,(x,TY+.0006,z))
# ---- the bridge: two towers, two cables, hangers of wire, a deck of a folding rule's brass
p,q=np.array([-.86,.815,-1.435]),np.array([.06,.8152,-1.265]); e=(q-p)/np.linalg.norm(q-p); L=np.linalg.norm(q-p); n_=np.array([-e[2],0,e[0]])
beam(R,p,q,.046,.007,V(RUST,res=900),r=.0015)
for s in (-1,1):
    o=n_*.020*s; cs=[]
    for t in np.linspace(0,1,49): u=(t-.28)/.44; y=.94-.105*(1-(2*u-1)**2) if 0<=u<=1 else .94-.122*(abs(t-.28)/.28 if t<.28 else abs(t-.72)/.28); cs.append(p+(q-p)*t+o+[0,y-.815,0])
    cs=np.array(cs); R.tube(cs,.0016,V(STEEL,res=500),n=6); [B3(c,[c[0],.818,c[2]],.0005,IRON,4) for c in cs[2:-2:2]]; [R.lathe([(0,.0022),(.0018,0),(0,-.0022)],tuple(c+[0,.003,0]),BULB(4.,(1.,.72,.38)),n=6) for c in cs[1:-1:3]]
    for t in (.28,.72): c=p+(q-p)*t+o*1.15; R.box((c[0],.825,c[2]),(.010,.25,.010),V(RUST,res=900),yaw=np.arctan2(-e[2],e[0]),r=.0015)
for t in (.28,.72):
    c=p+(q-p)*t; W_=((c-n_*.03)[[0,2]],(c+n_*.03)[[0,2]])
    for y in (.935,.89,.78): beam(R,c-n_*.023+[0,y-.815,0],c+n_*.023+[0,y-.8146,0],.008,.008,V(RUST,res=900),r=.001)
for t in np.linspace(.05,.95,7): c=p+(q-p)*t; R.lights.append(dict(at=(c[0],.87,c[2]),w=.02,c=(1.,.66,.32),r=.004))
# ---- the sternwheeler at her berth, small as a hand
B=len(R.L); WH_=S('plain',.34,(1.05,1.,.86),res=700,gloss=.8,dull=.4,weave=0); RD=S('plain',.07,(1.9,.45,.35),res=600,gloss=1.,dull=.3,weave=0); t=np.linspace(-1,1,15); hw=.040*(1-np.clip(t,0,1)**3*.96); zz=t*.20; put(R,np.stack([np.stack([-hw,0*t+.046,zz],1),np.stack([-hw*.8,0*t+.004,zz*.97],1)]),RD,(-1,.1,0)); put(R,np.stack([np.stack([hw,0*t+.046,zz],1),np.stack([hw*.8,0*t+.004,zz*.97],1)]),RD,(1,.1,0)); put(R,np.stack([np.stack([-hw,0*t+.046,zz],1),np.stack([hw,0*t+.0461,zz],1)]),OAK,(0,1,0))
for y,l,w in ((.062,.15,.060),(.090,.125,.050),(.116,.07,.036)):
    R.box((0,y,-.012),(w,.024,l*1.8),WH_,r=.0015,sides='xXzZY'); R.box((0,y+.0135,-.012),(w+.014,.0022,l*1.8+.016),WH_,r=.0008,sides='xXzZYy'); m=int(l*1.8/.016); quads([[(s*(w/2+.0004),y+.005,-.012+z_+.0035*s),(s*(w/2+.0004),y-.006,-.012+z_+.0035*s),(s*(w/2+.0004),y-.006,-.012+z_-.0035*s),(s*(w/2+.0004),y+.005,-.012+z_-.0035*s)] for s in (-1,1) for z_ in np.linspace(-l*.82,l*.82,m)],LITS[1]); [B3((s*(w/2+.006),y-.012,-.012+z_),(s*(w/2+.006),y+.013,-.012+z_),.0006,WH_,4) for s in (-1,1) for z_ in np.linspace(-l*.88,l*.88,9)]
[R.tube([(s*.014,.13,.075),(s*.014,.2,.075),(s*.014,.212,.075)],[.0042,.0040,.0062],IRON,n=10) for s in (-1,1)]
for k_ in range(10): a=k_*pi/5; R.box((0,.040+.026*np.sin(a),-.222+.026*np.cos(a)),(.060,.013,.0016),RD,r=.0004,tilt=(-a,0))
turn(R,B,np.arctan2(.64,2.64)*1.,(-.375,TY+.003,-.20)); R.lights.append(dict(at=(-.39,.90,-.16),w=.05,c=(1.,.70,.40),r=.01))
