# shell.py: the floor, the walls, the windows, the roof, the lamps
R.tag='floor'; GX=[XW,-8.,-4.,0.,4.,8.,XE]; GZ=[ZN,-7.,-3.,1.,5.,ZS]
PIT=(-5.1,5.2,-2.9,6.8)                                     # the sunk bay under its grille
for i in range(6):
    for j in range(5):
        x0,x1,z0,z1=GX[i],GX[i+1],GZ[j],GZ[j+1]; n=14; u=np.linspace(0,1,n+1); ph=rn.uniform(0,6,4); X,Z=np.meshgrid(x0+u*(x1-x0),z0+u*(z1-z0)); e=np.minimum(np.minimum(X-x0,x1-X),np.minimum(Z-z0,z1-Z)); Y=.0035*np.sin(X*2.1+ph[0])*np.sin(Z*1.7+ph[1])*np.clip(e*4,0,1)+.0015*np.sin(X*5.3+ph[2]+Z*3.1)*np.clip(e*4,0,1)
        P=np.stack([X,Y,Z],2)
        if (i,j)==(1,4) or (i,j)==(2,4):                    # round the pit: cut along its rim
            a,b=(PIT[0],-4.) if i==1 else (-4.,PIT[2]); xs=np.array(sorted({x0,a,b,x1})); zs=np.array([z0,PIT[1],PIT[3],z1]); P=np.array([[[x,0,z] for x in xs] for z in zs]); cut=np.array([[a-1e-6<=(xs[q]+xs[q+1])/2<=b and PIT[1]<(zs[p]+zs[p+1])/2<PIT[3] for q in range(len(xs)-1)] for p in range(3)])
            R.add(P,v_(FLO,.05),x1-x0,z1-z0,U=(xs-x0)/(x1-x0),W=(zs-z0)/(z1-z0),cut=cut,smooth=False); continue
        R.add(P,v_(FLO,.05),x1-x0,z1-z0)
for x in GX[1:-1]: R.box((x,.003,0),(.055,.012,17.6),RUSTX,r=.003,n=8,sides='YxX')
for z in GZ[1:-1]: R.box((0,.0025,z),(23.6,.011,.050),RUST,r=.003,n=12,sides='YzZ')
a,b,c,d=PIT; R.add(np.array([[[x,-.35,z] for x in (a,c)] for z in (b,d)]),V(DARK,base=.02)); [R.flat(o,r_,(0,-.36,0),V(WALL,base=.06)) for o,r_ in (((a,0,d),(0,0,b-d)),((c,0,b),(0,0,d-b)),((a,0,b),(c-a,0,0)),((c,0,d),(a-c,0,0)))]
for x0,z0,w_,l_ in ((a-.03,(b+d)/2,.07,d-b+.14),(c+.03,(b+d)/2,.07,d-b+.14),((a+c)/2,b-.03,c-a+.14,.07),((a+c)/2,d+.03,c-a+.14,.07)): R.box((x0,.022,z0),(w_,.055,l_),STEELX if l_>w_ else STEEL,r=.006,n=4)
for i in range(26): z=b+(d-b)*(i+.5)/26; R.box(((a+c)/2,-.012,z),(c-a,.030,.010),RUST,r=.002,n=2,sides='YzZ')
for x in np.linspace(a,c,8)[1:-1]: R.box((x,-.018,(b+d)/2),(.010,.022,d-b),RUSTX,r=.002,sides='YxX')
# cable channels in the floor: two lids each, side by side, going to the table and the bench
for x0,z0,x1,z1 in ((3.,-3.5,3.,1.15),(3.,1.15,7.1,1.15),(7.05,-3.5,7.05,1.15),(3.,-3.5,7.05,-3.5),(-2.2,-2.72,-2.2,-5.3),(-5.8,-2.72,-2.2,-2.72)):
    l=np.hypot(x1-x0,z1-z0); ax=abs(x1-x0)>abs(z1-z0)
    for s in (-1,1): R.box(((x0+x1)/2+(0 if ax else s*.045),.016,(z0+z1)/2+(s*.045 if ax else 0)),(l if ax else .075,.030,.075 if ax else l),STEEL if ax else STEELX,r=.006,n=6)
# ---- walls. The north one is glass from the shelves up; the south one from the knee up, but for its last bay; the west has one great window, the east a way through to the next hall
cols=[-8.,-4.,0.,4.,8.]; bays=[(-11.72,-8.24),(-7.76,-4.24),(-3.76,-.24),(.24,3.76),(4.24,7.76),(8.24,11.72)]
NH=[(bays[0][0]-XW,bays[0][1]-XW,1.55,6.05)]+[(a-XW,b-XW,3.10,6.05) for a,b in bays[1:5]]; SH=[(XE-b,XE-a,1.25,6.05) for a,b in bays[1:6]]; WH=[(5.5,12.5,1.5,5.5)]; EH=[(6.4,11.6,0.,4.2)]
def walled(W_,holes,L):
    us=sorted({0.,L,*[round(h[k],4) for h in holes for k in (0,1)]}); R.tag='wall'
    for lo,hi,tg in ((0.,2.6,'wall'),(2.6,HT,'high')):
        R.tag=tg; cuts=[x for x in np.arange(0,L+.1,4.)]
        for a,b in zip(cuts[:-1],cuts[1:]):
            hs=[(max(h[0],a)-a,min(h[1],b)-a,max(h[2],lo),min(h[3],hi)) for h in holes if h[0]<b-1e-6 and h[1]>a+1e-6 and h[2]<hi and h[3]>lo]; p,q=along(W_,a,b); R.wall(p,q,lo,hi,v_(WALL,.06),hs)
walled(NW,NH,24.); walled(SW,SH,24.); walled(WW,WH,18.); walled(EW,EH,18.)
def column(W_,u,y1=HT,d=.19,w=.34):
    """an I of plates against the wall, rivets down both flanges"""
    R.tag='steel'; E_,N_=E3(W_); bx(R,W_,u,y1/2,.034,y1,d,d/2,STEEL,r=.004,n=3); bx(R,W_,u,y1/2,w,y1,.030,d,STEEL,r=.006,n=6,rough=.0012); bx(R,W_,u,y1/2,w,y1,.024,.014,STEEL,r=.005,sides='xX'); bx(R,W_,u,.16,w+.12,.32,d+.06,d/2+.02,STEEL,r=.012); bx(R,W_,u,.012,w+.24,.03,d+.20,d/2+.03,STEEL,r=.006)
    for s in (-1,1): rivets([pt(W_,u+s*(w/2-.045),y,d+.0155) for y in np.arange(.42,y1-.1,.145)],N_,.012)
    bx(R,W_,u,6.55,.10,.60,.02,d+.028,STEEL,r=.004)
for x in cols: column(NW,x-XW); column(SW,XE-x)
for z in (-4.05,4.05): column(WW,ZS-z)
for z in (-6.2,-3.0,3.0,6.2): column(EW,z-ZN)
for W_,u in ((NW,.14),(NW,23.86),(SW,.14),(SW,23.86)): column(W_,u,w=.26)
def girt(W_,u0,u1,y,off=.055):
    """an angle along the wall"""
    bx(R,W_,(u0+u1)/2,y,u1-u0,.13,.014,off,RUST,r=.003,n=5,rough=.001); bx(R,W_,(u0+u1)/2,y-.062,u1-u0,.014,off+.03,off/2+.015,RUST,r=.003,n=5); _,N_=E3(W_); rivets([pt(W_,u,y+.02,off+.0075) for u in np.arange(u0+.2,u1-.1,.42)],N_,.010,RUST)
for W_,H_,L in ((NW,NH,24.),(SW,SH,24.),(WW,WH,18.),(EW,EH,18.)):
    for y in (.80,2.42,4.20,6.45):
        bad=sorted([(h[0]-.05,h[1]+.05) for h in H_ if h[2]<y+.05 and h[3]>y-.05]); u=.05
        for a,b in bad+[(L-.05,L)]:
            if a-u>.3: girt(W_,u,a,y)
            u=max(u,b)
# ---- the windows: steel sashes, a lip all round, heavier bars every third, one leaf in each that tips open, a deep sill
R.tag='sash'; BAR=V(STEEL,base=.042,edge=.4)
def sashes(W_,h,nx,ny,open_=None,lip=.05):
    u0,u1,y0,y1=h; E_,N_=E3(W_); z=-.07; R.tag='sash'
    for a,b,c,d in ((u0,u1,y0-.045,y0+.02),(u0,u1,y1-.02,y1+.05)): bx(R,W_,(a+b)/2,(c+d)/2,b-a+.12,d-c,.16,-.02,STEEL,r=.006,n=4)
    for u in (u0,u1): bx(R,W_,u,(y0+y1)/2,.055,y1-y0+.06,.15,-.02,STEEL,r=.005,n=3)
    bx(R,W_,(u0+u1)/2,y0-.055,u1-u0+.20,.030,.24,.06,STEEL,r=.006,n=5)
    fw,fh=(u1-u0)/nx,(y1-y0)/ny
    for i in range(1,nx): hv=i%3==0; bx(R,W_,u0+fw*i,(y0+y1)/2,.050 if hv else .024,y1-y0,.06 if hv else .040,z,BAR,r=.003)
    for j in range(1,ny): hv=j==2; bx(R,W_,(u0+u1)/2,y0+fh*j,u1-u0,.050 if hv else .024,.058 if hv else .038,z,V(BAR,rot=1),r=.003,n=2)
    R.flat(pt(W_,u0,y1,z-.012),E_*(u1-u0),[0,-(y1-y0),0],PANE)
    if open_:                                              # a leaf on its stay, a hand's breadth out
        i,j,w_,h_=open_; a,b,c,d=u0+fw*i,u0+fw*(i+w_),y0+fh*j,y0+fh*(j+h_)
        for u in (a,b): bx(R,W_,u,(c+d)/2,.045,d-c,.05,z+.030,STEEL,r=.004)
        for y in (c,d): bx(R,W_,(a+b)/2,y,b-a+.04,.045,.05,z+.030,STEEL,r=.004)
        um=(a+b)/2; R.tube([pt(W_,um,c+.05,z+.05),pt(W_,um,c-.02,z+.16),pt(W_,um+.10,c-.03,z+.17)],.008,IRON,n=7); R.tube([pt(W_,um,d,z+.05),pt(W_,um,d+.12,.10),pt(W_,um,d+.5,.12)],.006,IRON,n=6)
for i,h in enumerate(NH): sashes(NW,h,6 if i==0 else 6,7 if i==0 else 5,(3,1,3,2) if i in (1,3) else None)
for i,h in enumerate(SH): sashes(SW,h,6,8,(0,4,3,2) if i in (0,2,3) else None)
sashes(WW,WH[0],12,6,(6,2,3,2))
# ---- the next hall, through the east wall: a lower room with a lit office in its far corner
R.tag='next'; NXT=V(WALL,base=.12); X2=19.5; Zn,Zs,H2=-5.,5.,5.
bx(R,EW,9.,4.20,5.5,.30,.34,-.02,STEEL,r=.008,n=5); [bx(R,EW,u,2.1,.22,4.2,.34,-.02,STEEL,r=.008,n=4) for u in (6.35,11.65)]; rivets([pt(EW,u,4.20+s*.11,.155) for u in np.arange(6.5,11.6,.24) for s in (-1,1)],(-1,0,0),.014)
R.add(np.array([[[x,0,z] for x in np.linspace(XE-.02,X2,9)] for z in np.linspace(Zn,Zs,9)]),FLO); R.wall((XE+.17,Zn),(X2,Zn),0,H2,NXT); R.wall((X2,Zn),(X2,Zs),0,H2,NXT,[(1.6,4.2,1.1,3.4)]); R.wall((X2,Zs),(XE+.17,Zs),0,H2,NXT)
R.add(np.array([[[x,H2,z] for x in (XE,X2)] for z in (Zs,Zn)]),V(TIN,base=.05)); [R.box(((XE+X2)/2,H2-.12,z),(X2-XE,.22,.12),STEEL,r=.006,sides='yzZ') for z in np.arange(-4,4.1,2.)]
for z in (-3.,-.2,2.6):
    R.box((15.,.55,z),(1.1,1.1,1.0),DEAL if z<0 else CARD,yaw=.1*z,r=.006,n=3); R.box((15.05,1.35,z+.05),(.8,.5,.8),CARD,yaw=.2-.1*z,r=.006,n=3)
yy=lambda u: X2-.02
R.flat((X2-.02,3.4,-3.4),(0,0,2.6),(0,-2.3,0),V(BULB(.42,(1.,.58,.22)),fn=lambda a,u,v,r:a*(.35+.75*np.exp(-((u[None]-1.5)/.9)**2-((v[:,None]-.5)/1.1)**2))[...,None])); [R.box((X2-.03,2.25,z),(.05,2.3,.04),STEEL,r=.003,sides='xzZ') for z in np.linspace(-3.4,-.8,5)]; [R.box((X2-.03,y,-2.1),(.05,.04,2.6),STEEL,r=.003,sides='xyY') for y in (1.1,1.9,2.7,3.4)]
R.lights.append(dict(at=(X2-.7,2.6,-2.),w=60.,c=(1.,.60,.26),r=.25)); R.lights.append(dict(at=(15.6,3.7,1.5),w=70.,c=(1.,.64,.30),r=.12))
# ---- the roof: ribbed sheets on purlins, seven trusses across, long beams, ducts and pipes, tubes that are out
R.tag='roof'; n=24*7
for k in range(4):
    z0,z1=ZN+4.5*k-.06,ZN+4.5*(k+1); u=np.linspace(XW,XE,n*2+1); y=HT+.06-.040*(np.arange(len(u))%4<2); P=np.array([[[x,h+.002*k,z] for x,h in zip(u,y)] for z in (z1,(z0+z1)/2,z0)]); R.add(P,v_(TIN,.08),24.,4.56,smooth=False)
R.tag='steel'
def truss(z):
    top,bot=6.80,6.16
    for y,h in ((top,.15),(bot,.11)): R.box((0,y,z),(23.5,.016,.15),RUST,r=.003,n=14); R.box((0,y+(h/2 if y==bot else -h/2),z),(23.5,h,.016),RUST,r=.003,n=14)
    m=20; xs=np.linspace(-11.7,11.7,m+1)
    for i in range(m):
        p,q=((xs[i],bot,z+.02),(xs[i+1],top,z+.02)) if i%2 else ((xs[i],top,z+.02),(xs[i+1],bot,z+.02)); beam(R,p,q,.055,.030,v_(RUST),r=.003)
    for i in range(1,m): x=xs[i]; y=bot if (i%2)==1 else top; R.box((x,y+(.05 if y==bot else -.05),z+.040),(.28,.16,.010),RUST,r=.002); rivets([(x+dx,y+(.05 if y==bot else -.05)+dy,z+.0455) for dx in (-.10,-.03,.04,.11) for dy in (-.045,.045)],(0,0,1),.010,RUST)
for z in np.arange(-7.5,7.6,2.5): truss(z)
for x in (-10.,-6.,-2.,2.,6.,10.): R.box((x,6.94,0),(.10,.10,17.8),RUSTX,r=.004,n=8,sides='yxX'); 
for x in (-8.,8.): R.box((x,6.62,0),(.20,.030,17.7),STEELX,r=.004,n=8); R.box((x,6.75,0),(.030,.26,17.7),STEELX,r=.004,n=8)
R.tag='far'
def pipe(p,q,r,sp=None,flange=2.2):
    p,q=np.array(p,float),np.array(q,float); l=np.linalg.norm(q-p); B3(p,q,r,sp or STEEL,n=12 if r>.05 else 8); e=(q-p)/l
    for s in np.arange(flange/2,l,flange): c=p+e*s; R.tube([c-e*.016,c+e*.016],r*1.28,sp or STEEL,n=12); R.tube([c,c+[0,HT-c[1]-.05,0]],.006,IRON,n=5)
pipe((-11.5,6.50,-2.),(11.5,6.50,-2.),.055); pipe((-11.5,6.50,4.),(11.5,6.50,4.),.045,RUST); pipe((-11.5,6.42,-4.35),(11.5,6.42,-4.35),.15,TIN,1.5); pipe((-11.5,6.55,8.),(11.5,6.55,8.),.034,RUST)
pipe((11.55,.1,-6.9),(11.55,6.9,-6.9),.08,RUST,1.6); pipe((11.62,.1,-7.35),(11.62,6.9,-7.35),.05,STEEL,1.6); pipe((-11.66,.1,5.1),(-11.66,6.9,5.1),.06,RUST,1.7); pipe((6.2,1.9,-7.6),(6.2,6.95,-7.6),.11,TIN,1.3)
# ---- what gives light: enamel domes on rods, two bare bulbs, three great lanterns that are out, tubes that are out but for the one over his bench
R.tag='lamp'; ENAM=S('plain',.030,(.95,1.,.90),res=420,gloss=3.,dull=.22,fn=LV.cloth if hasattr(LV,'cloth') else None,weave=0); WHIT=S('plain',.62,(1.05,1.,.90),res=420,gloss=1.,dull=.3,weave=0)
def dome(x,y,z,r=.20,w=150.,on=True,rod=True,c=(1.,.64,.30)):
    pr=[(.018,.20),(.030,.196),(.036,.17),(.038,.135),(r*.42,.115),(r*.70,.075),(r*.90,.030),(r,-.012),(r*1.012,-.020)]; R.lathe(pr,(x,y,z),ENAM,n=40); R.lathe([(a*.985 if a>.05 else a,b-.004) for a,b in pr[::-1] if b<.14],(x,y,z),WHIT,n=40); R.lathe([(0,.215),(.016,.212),(.018,.19)],(x,y,z),IRON,n=14)
    R.lathe([(0,-.055),(.022,-.045),(.032,-.015),(.030,.020),(.017,.060),(.015,.085)][::-1],(x,y,z),BULB(7. if on else .08),n=18)
    if rod: B3((x,y+.20,z),(x,6.9,z),.010,IRON); R.lathe([(0,6.98),(.05,6.975),(.05,6.93),(.012,6.915)],(x,0,z),IRON,n=14)
    if on: R.lights.append(dict(at=(x,y-.075,z),w=w,c=c,r=.06))
def hung(name,f,x,y,z,*a,**k): b=len(R.L); f(x,y,z,*a,**k); R.leaves.append((name,b,len(R.L),(x,6.9,z)))      # each swings a little on its own wire (the set's "swing")
R.leaves=[]
for i,p in enumerate(((-5.5,3.50,-5.),(5.,3.50,-2.),(0.,3.50,3.),(9.4,3.9,4.6),(-9.6,3.8,-.6),(9.6,4.0,-6.6),(-9.0,3.7,5.6))): hung('dome %d'%i,dome,*p,w=170. if abs(p[0])<6 else 120.)
def bulb(x,y,z,w=26.):
    pts=np.array([(x,6.9,z),(x+.02,(6.9+y)/2,z+.01),(x,y+.11,z)]); R.tube(pts,.005,RUBBER,n=6); R.lathe([(0,.115),(.014,.112),(.020,.095),(.021,.040),(.017,.030)],(x,y,z),IRON,n=16); R.lathe([(.015,.032),(.019,.010),(.031,-.022),(.029,-.050),(.012,-.066),(0,-.068)],(x,y,z),BULB(5.),n=20); R.lights.append(dict(at=(x,y-.02,z),w=w,c=(1.,.60,.26),r=.03))
    for k in range(5): a=k*2*pi/5; R.tube([(x+.018*np.cos(a),y+.04,z+.018*np.sin(a)),(x+.045*np.cos(a),y-.01,z+.045*np.sin(a)),(x+.040*np.cos(a),y-.06,z+.040*np.sin(a)),(x,y-.088,z)],.0022,IRON,n=5)
for i,p in enumerate(((2.6,3.43,.4),(-2.6,3.13,.8),(-9.9,3.5,-7.4),(7.2,3.6,5.4))): hung('bulb %d'%i,bulb,*p)
def lantern8(x,y,z):                                      # eight panes of old glass in an iron crown: nobody has lit these for years
    o=lambda r,h:[np.array([x+r*np.cos(a),h,z+r*np.sin(a)]) for a in np.arange(8)*pi/4+pi/8]; A,B_,C_=o(.36,y+.20),o(.36,y),o(.20,y-.14); T_=o(.12,y+.40)
    for i in range(8):
        j=(i+1)%8
        for p,q in ((A[i],A[j]),(B_[i],B_[j]),(C_[i],C_[j]),(A[i],B_[i]),(B_[i],C_[i]),(T_[i],T_[j])): beam(R,p,q,.020,.020,IRON,r=.003)
        n_=np.array([np.cos((i+1)*pi/4),0,np.sin((i+1)*pi/4)]); amb=S('plain',.05,(1.5,.95,.5),res=300,gloss=5.,dull=.10,weave=0); put(R,[[A[j],A[i]],[B_[j],B_[i]]],amb,n_); put(R,[[B_[j],B_[i]],[C_[j],C_[i]]],amb,n_-[0,.6,0]); put(R,[[T_[j],T_[i]],[A[j],A[i]]],TIN,n_+[0,1.,0])
    put(R,[[C_[i] for i in (0,1,2,3)],[C_[i] for i in (7,6,5,4)]],S('plain',.05,(1.5,.95,.5),res=300,gloss=5.,dull=.1,weave=0),(0,-1,0)); B3((x,y+.40,z),(x,6.9,z),.014,IRON); R.lathe([(0,y+.46),(.05,y+.44),(.12,y+.40)],(x,0,z),IRON,n=16)
for x in (-7.,0.,7.): lantern8(x,4.72,0.)
def tube_(x,z,y=6.24,l=1.35,on=False):
    R.box((x,y+.05,z),(l,.06,.14),WHIT if on else V(WHIT,base=.20),r=.006); [B3((x-l/2+.05,y,z+s*.035),(x+l/2-.05,y,z+s*.035),.014,BULB(2.6,(1.,.82,.58)) if on else V(WHIT,base=.3),n=10) for s in (-1,1)]; [R.box((x+s*(l/2-.03),y,z),(.03,.05,.12),WHIT,r=.004) for s in (-1,1)]; [B3((x+s*l*.35,y+.08,z),(x+s*l*.35,6.5,z),.005,IRON,5) for s in (-1,1)]
for x,z in ((-6,-2),(-2,-2),(2,-2),(6,-2),(-6,3),(-2,3),(6,3)): tube_(x,z)
# the night outside: the sky over the river through every window, and the city's own glow low in it
R.suns=[]; R.sky=[]; R.world=[.10,.115,.17,.14]
