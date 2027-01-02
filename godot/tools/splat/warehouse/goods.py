# goods.py: what else is kept here: shelves along the north wall, desks, the river boat on her plinth, the stove, drums, chairs, and what hangs on the walls. Where the older set had a thing of that size, this has one that can be used
R.tag='goods'; WHITE_=S('plain',.30,(1.05,1.,.86),res=700,gloss=.8,dull=.4,weave=0); AMB=S('plain',.05,(1.5,.95,.5),res=300,gloss=6.,dull=.1,weave=0)
JB=lambda:[S('plain',b,t,res=500,gloss=9.,dull=.08,weave=0) for b,t in ((.05,(1.5,.85,.4)),(.06,(.6,1.1,.7)),(.09,(.9,1.05,1.1)),(.04,(1.2,.5,.3)))][int(rn.integers(4))]
def glassjar(x,y,z,r,h): R.lathe([(0,h),(r*.80,h),(r*.82,h-.018),(r*.70,h-.022)],(x,y,z),STEEL,n=18); R.lathe([(r*.70,h-.020),(r*.98,h-.045),(r,h*.5),(r,.008),(r*.9,0)],(x,y,z),JB(),n=18)
def crate(x,y,z,w,h,d,yaw=0.,sp=None,slats=4):
    """boards on battens"""
    sp=sp or DEAL; B=len(R.L); R.box((0,h/2,0),(w-.03,h-.02,d-.03),DARK,r=0,sides='xXzZY'); k=slats
    for i in range(k):
        y_=h*(i+.5)/k; [R.box((0,y_,s*(d/2-.008)),(w,h/k-.008,.016),v_(V(sp,rot=1)),r=.003,n=2,rough=.0012) for s in (-1,1)]; [R.box((s*(w/2-.008),y_,0),(.016,h/k-.008,d-.034),v_(V(sp,rot=1)),r=.003,n=2,rough=.0012) for s in (-1,1)]
    m=max(2,int(d/.11)); [R.box((0,h-.006,-d/2+d*(i+.5)/m),(w,.014,d/m-.006),v_(V(sp,rot=1)),r=.003,n=2,rough=.001) for i in range(m)]
    for s in (-1,1):
        for t in (-1,1): R.box((s*(w/2-.045),h/2,t*(d/2+.006)),(.06,h,.014),v_(sp),r=.003); rivets([(s*(w/2-.045),h*(i+.5)/k,t*(d/2+.0135)) for i in range(k)],(0,0,t),.006,IRON)
    turn(R,B,yaw,(x,y,z))
def drum(x,z,r=.29,h=.88,sp=None):
    sp=sp or RUST; pr=[(0,h-.020),(r*.90,h-.020),(r*.92,h-.002),(r,h),(r,h-.014)]; 
    for c in (.68,.36): pr+=[(r*.985,h*c+.030),(r*1.02,h*c+.012),(r*1.02,h*c-.012),(r*.985,h*c-.030)]
    R.lathe(pr+[(r*.985,.016),(r,.012),(r,0)],(x,0,z),sp,n=36); R.lathe([(0,.012),(.026,.010),(.028,0)],(x+r*.55,h-.020,z),STEEL,n=14)
RK=np.random.default_rng(404); RN=[0]
def ring_(a,u,v,cx,cy,r0,r1,c): d=np.hypot(u[None]-cx,v[:,None]-cy); m=((d>=r0)&(d<r1))[...,None]; a[:]=np.where(m,np.array(c,'f'),a)
def patch_(a,u,v,x0,y0,x1,y1,c): a[(v>=y0)&(v<y1)][:, :]=a[(v>=y0)&(v<y1)]; i=np.where((v>=y0)&(v<y1))[0]; j=np.where((u>=x0)&(u<x1))[0]; a[np.ix_(i,j)]=np.array(c,'f')
def face_(kind,seed):
    """the front of an old set, drawn on the steel: 0 a voltmeter, 1 a loudspeaker behind cloth, 2 a round tube with a trace on it, 3 switches in rows with their labels, 4 a tape deck, 5 a long dial of a wireless, 6 two meters and a jack field, 7 a drawer's paper label"""
    def fn(a,u,v,r):
        r=np.random.default_rng(seed); W,H=u[-1],v[-1]; n=cv2.resize(r.random((max(3,a.shape[0]//7),max(3,a.shape[1]//7))).astype('f'),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC)[...,None]; ink=(.012,.012,.012); pale=np.array((.34,.32,.26)); a=a.copy(); C=[(.055,.062,.055),(.075,.060,.042),(.045,.050,.058),(.030,.030,.032),(.085,.082,.070),(.060,.036,.026),(.050,.056,.048),(.070,.070,.064)][kind]; a[:]=np.array(C,'f')
        text=lambda t,x,y,h,c=(.30,.29,.25):LV.write(a,u,v,t,(x,y),h,f='BebasNeue-Regular.ttf',ink=c,r=r)
        if kind in (0,6):
            for cx in ((W*.5,) if kind==0 else (W*.27,W*.73)):
                q=min(W*(.30 if kind==0 else .19),H*.34); cy=H*.40; ring_(a,u,v,cx,cy,0,q*1.12,ink); ring_(a,u,v,cx,cy,0,q,pale)
                for t in np.linspace(-.9,.9,11): dx,dy=np.sin(t),-np.cos(t); [ring_(a,u,v,cx+dx*q*k,cy+q*.35+dy*q*k*1.0,0,.0016,ink) for k in (.98,1.04,1.10)]
                t=r.uniform(-.7,.7); [ring_(a,u,v,cx+np.sin(t)*q*k,cy+q*.35-np.cos(t)*q*k,0,.0013,(.25,.02,.01)) for k in np.linspace(.1,1.,26)]; ring_(a,u,v,cx,cy+q*.62,0,q*.22,ink)
            a=text('VOLTS' if kind==0 else 'LINE  PLATE',W*.5,H*.66,H*.07)
            if kind==6: [ring_(a,u,v,W*(.12+.108*i),H*y,0,.005,ink) for i in range(8) for y in (.76,.86)]
        elif kind==1:
            g=.5+.5*np.sin(u[None]*1900)*np.sin(v[:,None]*1900); d=np.hypot((u[None]-W*.5),(v[:,None]-H*.40)); m=(d<min(W*.42,H*.38))[...,None]; a=np.where(m,np.array((.10,.075,.045),'f')*(.5+.9*g[...,None])*(.8+.4*n),a); ring_(a,u,v,W*.5,H*.40,min(W*.42,H*.38),min(W*.42,H*.38)*1.05,(.16,.14,.10)); a=text('MONITOR',W*.5,H*.90,H*.07)
        elif kind==2:
            q=min(W*.34,H*.36); cx,cy=W*.38,H*.42; ring_(a,u,v,cx,cy,0,q*1.15,ink); ring_(a,u,v,cx,cy,0,q,(.020,.045,.028))
            for k in range(-3,4): m=np.hypot(u[None]-cx,v[:,None]-cy)<q; a[m&(np.abs(u[None]-cx-k*q/4)<.0006)]=(.03,.09,.05); a[m&(np.abs(v[:,None]-cy-k*q/4)<.0006)]=(.03,.09,.05)
            y=cy+q*.45*np.sin((u-cx)/q*9.)*np.exp(-((u-cx)/q)**2); m=(np.hypot(u[None]-cx,v[:,None]-cy)<q)&(np.abs(v[:,None]-y[None])<.0016); a[m]=(.10,.75,.30); [ring_(a,u,v,W*.86,H*y_,0,H*.055,ink) for y_ in (.16,.36,.56)]; [ring_(a,u,v,W*.86+.004,H*y_-.004,0,.0022,pale) for y_ in (.16,.36,.56)]; a=text('TYPE 310',W*.38,H*.90,H*.07)
        elif kind==3:
            for i in range(5):
                for j in range(3): x,y=W*(.14+.18*i),H*(.18+.22*j); ring_(a,u,v,x,y,0,.0075,(.14,.13,.12)); ring_(a,u,v,x,y-(.006 if r.random()<.5 else -.006),0,.0042,pale*.9); patch_(a,u,v,x-.011,y+.013,x+.011,y+.018,pale*.55)
            [ring_(a,u,v,W*(.14+.18*i),H*.80,0,.0055,c) for i,c in enumerate([(.5,.03,.02),(.5,.25,.03),(.03,.30,.08),(.5,.25,.03),(.10,.10,.10)])]
        elif kind==4:
            for cx in (W*.28,W*.72): ring_(a,u,v,cx,H*.34,0,min(W*.20,H*.28),(.11,.055,.03)); ring_(a,u,v,cx,H*.34,0,min(W*.20,H*.28)*.45,(.30,.29,.27)); [ring_(a,u,v,cx+np.cos(t)*min(W*.20,H*.28)*.28,H*.34+np.sin(t)*min(W*.20,H*.28)*.28,0,.0035,ink) for t in np.arange(3)*2.09+r.uniform(0,2)]
            patch_(a,u,v,W*.36,H*.66,W*.64,H*.76,(.15,.145,.13)); [patch_(a,u,v,W*(.20+.13*i),H*.84,W*(.20+.13*i)+W*.10,H*.92,pale*(.7 if i!=2 else .4)) for i in range(5)]
        elif kind==5:
            patch_(a,u,v,W*.08,H*.14,W*.92,H*.40,(.42,.33,.17)); [patch_(a,u,v,W*(.10+.0265*i),H*.18,W*(.10+.0265*i)+.0009,H*(.27 if i%5 else .33),ink) for i in range(31)]; x=W*r.uniform(.2,.8); patch_(a,u,v,x,H*.15,x+.0018,H*.39,(.45,.03,.02)); g=.5+.5*np.sin(v*900); i=np.where((v>H*.46)&(v<H*.74))[0]; j=np.where((u>W*.10)&(u<W*.90))[0]; a[np.ix_(i,j)]=np.array((.11,.085,.05),'f')*(.45+.8*g[i])[:,None,None]
        else:
            patch_(a,u,v,W*.20,H*.18,W*.80,H*.44,(.34,.31,.24)); a=text(('FUSES','RELAYS','1N34','SPARES','6SN7','RIVER CO.','LENSES','COILS')[seed%8],W*.5,H*.31,H*.15,ink); patch_(a,u,v,W*.36,H*.56,W*.64,H*.62,(.20,.19,.17))
        return a*(.72+.56*n)
    return fn
def radio(x,y,z,w,h,d,yaw=0.):
    """a set in a steel case, its dials and needle as he painted them"""
    B=len(R.L); R.box((0,h/2,0),(w,h,d),STEEL,r=.008,n=2); R.flat((-w*.46,h*.94,d/2+.001),(w*.92,0,0),(0,-h*.86,0),S('w_amp',.55,res=900,weave=0) if RN[0]%8==0 else S('plain',1.,(1.,1.,1.),res=900,gloss=1.2,dull=.3,fn=face_((3,1,7,0,4,2,6,5,7,1,3,0,2)[RN[0]%13],RN[0]),weave=0)); RN[0]+=1; [R.lathe([(0,.016),(.012,.014),(.014,0)],(-w*.30+w*.20*i,h*.22,d/2+.001),IRON,n=14,axis='z') for i in range(4)]; turn(R,B,yaw,(x,y,z))
def fill(a,b,y,z,d,hmax,face=0.,seed=0):
    """things on a shelf from a to b (x), standing on y"""
    x=a+.02
    while x<b-.08:
        k=rn.random(); w=rn.uniform(.18,.36); w=min(w,b-x-.01); h=min(hmax,rn.uniform(.16,.34)); xx=x+w/2; zz=z+rn.uniform(-.03,.03)
        if w<.10: break
        if k<.34: chest_(xx,y,zz,w-.02,h,d*.8,CS[int(rn.integers(7))],yaw=rn.normal(0,.05)+face)
        elif k<.39: LV.packed(R,(xx,zz),(w-.02,h,d*.75),yaw=rn.normal(0,.06)+face,y=y)
        elif k<.60 and w>.22: radio(xx,y,zz,w-.03,min(h,.22),d*.6,rn.normal(0,.05)+face)
        elif k<.72:
            for q in range(3): LV.tin(R,(x+w*(q+.5)/3,y,zz+.05),r=min(.045,w/7),h=rn.uniform(.10,.19),tint=tuple(rn.uniform(.7,1.2,3)),b=.05)
        elif k<.85:
            for q in range(3): glassjar(x+w*(q+.5)/3,y,zz+.03,min(.045,w/7),rn.uniform(.12,.20))
        elif k<.93: T.row(R,(x,z+.02),(x+w-.02,z+.02),y,face,hs=(.18,min(.27,hmax)))
        else: LV.reel(R,(xx,y,zz),r=min(.12,w/2.1,hmax/2.1),yaw=rn.normal(0,.2)+face,lean=-.08)
        x+=w+rn.uniform(.0,.05)
# ---- the three racks on the north wall: angle iron, punched; boards of steel
for a,b in ((-7.02,-4.98),(-4.02,-1.98),(-1.02,1.02)):
    for x in (a,(a+b)/2,b):
        for z in (-8.60,-8.09):
            s=1 if z>-8.3 else -1; R.box((x,1.5,z),(.045,3.0,.006),STEEL,r=.001,n=3); R.box((x-.020,1.5,z-s*.022),(.006,3.0,.045),STEEL,r=.001,n=3); rivets([(x+.008,y,z+s*.0035) for y in np.arange(.12,2.95,.10)],(0,0,s),.0055,DARK)
    for y in (.33,1.08,1.84,2.58,2.98):
        R.box(((a+b)/2,y,-8.345),(b-a+.02,.030,.53),STEEL,r=.004,n=5,rough=.001)
        if y<2.9: [fill(u,v,y+.016,-8.345,.46,.52 if y<2.5 else .30) for u,v in ((a+.03,(a+b)/2-.03),((a+b)/2+.03,b-.03))]
    fill(a+.05,b-.05,2.996,-8.345,.46,.42)
# the desk beside them, the lamp on it, the little oscillograph, and his photographs pinned over it (7)
def dlamp(x,y,z,yaw,w=22.,h=.42):
    B=len(R.L); R.lathe([(.016,.030),(.040,.024),(.068,.014),(.070,.002),(.066,0)],(0,0,0),BLK,n=28); e=np.array([0,h*.62,-.06]); q=np.array([0,h,.07]); R.tube([(0,.02,0),e*.5+[0,0,-.012],e],.0065,BRASS,n=9); R.tube([e,(e+q)/2+[0,.012,0],q],.0060,BRASS,n=9); R.lathe([(0,.010),(.012,.008),(.012,-.008),(0,-.010)],tuple(e),BLK,n=12,axis='x')
    pr=[(.014,.075),(.026,.070),(.034,.045),(.066,.005),(.088,-.030),(.090,-.036)]; B2=len(R.L); R.lathe(pr,(0,0,0),BLK,n=34); R.lathe([(a*.97,b-.003) for a,b in pr[::-1]],(0,0,0),WHIT,n=34); R.lathe([(0,-.030),(.020,-.022),(.026,0),(.016,.030)][::-1],(0,0,0),BULB(6.),n=16)
    for o in R.L[B2:]: P=o['P']; c,s=np.cos(.35),np.sin(.35); o['P']=np.stack([P[...,0],P[...,1]*c-P[...,2]*s*-1*-1,P[...,1]*s+P[...,2]*c],-1)+q
    turn(R,B,yaw,(x,y,z)); c,s=np.cos(yaw),np.sin(yaw); g=np.array([0,h-.06,.10]); R.lights.append(dict(at=(x+g[2]*s,y+g[1],z+g[2]*c),w=w,c=(1.,.64,.29),r=.03))
def bench_(x0,x1,z0,z1,h,sp=None,legs=True,shelf=None,t=.05):
    sp=sp or OAKX; n=max(2,int((z1-z0)/.16)); [R.box(((x0+x1)/2,h-t/2,z0+(z1-z0)*(i+.5)/n),(x1-x0,t,(z1-z0)/n-.003),v_(sp),r=.005,n=6,rough=.0012) for i in range(n)]
    for x in (x0+.07,x1-.07):
        for z in (z0+.06,z1-.06): R.box((x,(h-t)/2,z),(.08,h-t,.08),OAK,r=.005,n=3)
        R.box((x,h-t-.05,(z0+z1)/2),(.06,.10,z1-z0-.1),OAKX,r=.004)
    for z in (z0+.05,z1-.05): R.box(((x0+x1)/2,h-t-.06,z),(x1-x0-.1,.11,.035),OAKX,r=.004,n=4)
    if shelf: R.box(((x0+x1)/2,shelf,(z0+z1)/2),(x1-x0-.1,.03,z1-z0-.06),DEALX,r=.004,n=4)
bench_(1.42,3.72,-8.72,-8.04,.80,shelf=.22); dlamp(2.35,.80,-8.42,.3,w=30.); radio(3.10,.80,-8.42,.34,.22,.24,-.12); fill(1.5,3.66,.236,-8.38,.5,.36); LV.mug(R,(2.72,.80,-8.20),b=.2); spool(1.72,-8.3,.05,.09,CW,y=.80); spool(1.86,-8.42,.045,.10,BW,y=.80); tray(2.02,.802,-8.2,.20,.13,.035,REDT,.2,(4,1)); [LV.tin(R,(1.55+.1*i,.80,-8.55),r=.04,h=.13,tint=(.8,.9,1.),b=.1) for i in range(3)]
for y,x0,x1 in ((1.42,1.42,2.20),(2.62,1.5,3.6)): R.box(((x0+x1)/2,y,-8.80),(x1-x0,.028,.26),STEEL,r=.004,n=4); [beam(R,(x,y-.02,-8.69),(x,y-.22,-8.90),.02,.02,STEEL,r=.002) for x in (x0+.1,x1-.1)]; fill(x0+.02,x1-.02,y+.015,-8.80,.22,.24)
R.box((2.95,1.78,-8.905),(.92,1.12,.022),V(CARD,base=.10),r=.003); R.flat((2.52,2.31,-8.892),(.86,0,0),(0,-1.06,0),S('w_photos',.36,res=620,weave=5))
LV.coil(R,(4.02,1.55,-8.62),r=.20,n=6,th=.012,b=.018) if 0 else None
def hank(W_,u,y,off,r=.17,n=7,sp=None,l=1.5):
    """a hose or a line hung in loops on a peg"""
    E_,N_=E3(W_); c=pt(W_,u,y,off); t=np.linspace(0,n*2*pi,n*26); w=np.sin(t*.13+u)*.03; P=c+np.outer(r*(.80+.06*np.sin(t*.31))*np.sin(t),E_)+np.outer(-r*l*(1-np.cos(t))*.5*(1+.05*np.sin(t*.7)),[0,1,0])+np.outer(.012+.018*(t/t[-1])+.008*np.sin(t*1.7),N_); R.tube(P,.0085,sp or RUBBER,n=7); R.tube([pt(W_,u,y,-.02),pt(W_,u,y+.004,off+.05),pt(W_,u,y+.03,off+.06)],.008,IRON,n=7)
hank(NW,4.0-XW-.30,1.95,.10); hank(NW,-8.-XW+.42,1.9,.10,.20,6); hank(EW,2.2,1.9,.10,.20,8); hank(SW,20.8,2.0,.10,.18,7,S('plain',.05,(1.5,.7,.35),res=320,gloss=.6,weave=0)); hank(WW,2.6,2.0,.08,.2,6)
# planks and pipe leaning beside the desk; the heron on its cloth in the corner
for i in range(5): x=4.55+.19*i; beam(R,(x,0.02,-8.35-.03*(i%2)),(x+.04,2.0+.18*((i*2)%3),-8.90),.035,.17,v_(OAK,.3),r=.004,up=(1,0,0))
for i in range(4): B3((5.5+.06*i,.02,-8.4),(5.56+.05*i,2.7+.1*i,-8.9),.018+.004*(i%2),[RUST,STEEL][i%2],10)
n,m=29,21; u=np.linspace(20.45,23.92,n); y=np.linspace(5.55,1.35,m); E_,N_=E3(NW); P=np.array([[pt(NW,a,b+.03*np.sin(a*9)*((5.55-b)/4.2)**2,.16+.030*np.sin(a*7.+.4)*(.25+(5.55-b)/4.2)+.014*np.sin(a*17+b)) for a in u] for b in y]); R.sheet(P,S('w_heron',.075,(1.0,1.,.98),res=420,weave=2),two=.003); B3(pt(NW,20.3,5.58,.16),pt(NW,23.95,5.58,.16),.020,OAK,10); [R.tube([pt(NW,a,5.60,.16),pt(NW,a,5.72,.12),pt(NW,a,5.9,.03)],.004,IRON,n=5) for a in (20.5,22.2,23.8)]
# ---- the office on its low boards: a desk with drawers, a hutch lit from under its shelf, a flat table behind, his chair
bx0_,bx1_,bz0_,bz1_=-5.75,-2.25,-5.25,-2.75; n=16
for i in range(n): z=bz0_+(bz1_-bz0_)*(i+.5)/n; R.box(((bx0_+bx1_)/2,.105,z),(bx1_-bx0_,.030,(bz1_-bz0_)/n-.004),v_(DEALX,.2),r=.004,n=8,rough=.0015)
for z in (bz0_+.02,bz1_-.02): R.box(((bx0_+bx1_)/2,.045,z),(bx1_-bx0_,.09,.04),OAKX,r=.004,n=5)
for x in (bx0_+.02,bx1_-.02): R.box((x,.045,(bz0_+bz1_)/2),(.04,.09,bz1_-bz0_-.08),OAKX,r=.004,n=5)
def desk(x0,x1,z0,z1,h,y=0.,sp=GREEN,front=(1,)):
    c=((x0+x1)/2,(z0+z1)/2); R.box((c[0],y+h-.018,c[1]),(x1-x0,.036,z1-z0),V(TOP,base=.06),r=.006,n=8)
    for s in (-1,1):
        w=.40; x=c[0]+s*((x1-x0)/2-w/2-.02); R.box((x,y+(h-.036)/2+.03,c[1]),(w,h-.036-.06,z1-z0-.06),sp,r=.006,n=3); R.box((x,y+.03,c[1]),(w-.05,.06,z1-z0-.12),DARK,r=.002)
        for f in front:
            zf=c[1]+f*((z1-z0)/2-.03); W_=((x-w/2,zf),(x+w/2,zf)) if f>0 else ((x+w/2,zf),(x-w/2,zf))
            for j,(a,b) in enumerate(((.10,.36),(.37,.58),(.59,h-.06))): bx(R,W_,w/2,y+(a+b)/2,w-.03,b-a-.012,.014,.007,sp,r=.005,n=2); bx(R,W_,w/2,y+b-.055,.11,.016,.014,.022,CHROME,r=.005); bx(R,W_,w/2+.0,y+b-.085,.07,.022,.003,.0155,BRASS,r=.001)
    R.box((c[0],y+h-.11,c[1]),(x1-x0-.86,.10,z1-z0-.10),sp,r=.005)
desk(-4.72,-3.28,-4.46,-3.54,.75,.12,GREEN,(1,-1))
HY=.87; R.box((-4.,HY+.84,-4.36),(1.36,.030,.24),STEEL,r=.004,n=3); R.box((-4.,HY+.42,-4.475),(1.36,.84,.016),STEEL,r=.003,n=3); [R.box((x,HY+.42,-4.36),(.018,.84,.24),STEEL,r=.003) for x in (-4.67,-4.,-3.33)]; R.box((-4.,HY+.40,-4.36),(1.33,.018,.22),STEEL,r=.003)
fill(-4.64,-4.02,HY+.41,-4.36,.2,.30); fill(-3.98,-3.36,HY+.41,-4.36,.2,.30); fill(-4.6,-3.4,HY+.856,-4.36,.2,.26); B3((-4.55,HY+.375,-4.28),(-3.45,HY+.375,-4.28),.011,BULB(4.,(1.,.68,.32)),10); [R.lights.append(dict(at=(x,HY+.34,-4.26),w=6.5,c=(1.,.66,.31),r=.03)) for x in (-4.35,-3.65)]
fill(-4.62,-4.1,HY,-4.38,.16,.24); dlamp(-3.50,HY,-4.05,-.6,w=16.); LV.mug(R,(-3.85,HY,-3.80),b=.24); T.stack(R,(-4.45,HY,-3.82),4,w=.2,d=.27,yaw=.15); R.flat((-4.20,HY+.0015,-4.02),(.42,0,.03),(-.02,0,.30),S('w_plan',.72,res=900,weave=5)); T.stack(R,(-3.52,HY,-3.72),2,w=.17,d=.24,yaw=-.3)
bench_(-4.72,-3.28,-6.12,-4.88,.62,shelf=.18); R.flat((-4.62,.6215,-5.95),(1.1,0,.05),(-.03,0,.80),S('w_plan',.70,res=760,weave=5)); [T.stack(R,(-3.45,.62,-5.9+.4*i),3,yaw=.3*i) for i in range(3)]; ship(-4.0,-5.18,pi/2,y=.62+.055) if 0 else None; [R.tube([(-4.5+.1*i,.66,-5.1+.03*i),(-3.7+.1*i,.66,-5.06+.03*i)],.03,V(PAPER,base=.42),n=12) for i in range(3)]; fill(-4.6,-3.4,.20,-5.5,.5,.32)
def swivel_(x,y,z,yaw):
    B=len(R.L); [beam(R,(0,.075,0),(.29*np.cos(a),.060,.29*np.sin(a)),.035,.030,STEEL,r=.006) for a in np.arange(5)*2*pi/5]; [R.lathe([(0,.016),(.026,.014),(.026,-.014),(0,-.016)],(.29*np.cos(a),.028,.29*np.sin(a)),RUBBER,n=14,axis='x') for a in np.arange(5)*2*pi/5]; B3((0,.07,0),(0,.42,0),.024,STEEL,12); R.box((0,.46,0),(.46,.085,.44),HIDE,r=.035,n=6,bulge=.016); beam(R,(0,.44,-.18),(0,.78,-.27),.05,.014,STEEL,r=.003); R.box((0,.84,-.255),(.42,.42,.07),HIDE,r=.030,n=6,bulge=.014,tilt=(-.14,0)); [R.tube([(s*.20,.44,.05),(s*.27,.47,.05),(s*.275,.66,.04),(s*.275,.67,-.16),(s*.19,.72,-.23)],.011,STEEL,n=8) for s in (-1,1)]; turn(R,B,yaw,(x,y,z))
swivel_(-3.72,.12,-3.05,pi+.35); swivel_(2.3,0.,-7.45,pi-.4)
# the cabinet of small drawers with its two hundred knobs (0, 1)
cx0,cx1,cz0,cz1=-7.70,-6.30,-5.72,-5.30; R.box(((cx0+cx1)/2,1.02,(cz0+cz1)/2),(cx1-cx0,1.86,cz1-cz0),GREEN,r=.006,n=5); R.box(((cx0+cx1)/2,.06,(cz0+cz1)/2),(cx1-cx0-.06,.12,cz1-cz0-.06),DARK,r=.002); fr_=[]
for i in range(14):
    for j in range(15): x,y_=cx0+.04+(cx1-cx0-.08)*(i+.5)/14,.16+.108*(j+.5); R.box((x,y_,cz1+.004),(.086,.096,.010),v_(GREEN,.18),r=.003,sides='ZxXyY'); fr_.append((x,y_-.014,cz1+.009)); R.box((x,y_+.022,cz1+.0098),(.046,.018,.0012),V(PAPER,base=.34),r=.0002,sides='Z')
rivets(fr_,(0,0,1),.0085,BRASS); fill(cx0+.03,cx1-.03,1.955,-5.5,.34,.30)
# ---- the stove and its pipe; coal in a scuttle
sx_,sz_=6.0,-7.60; R.lathe([(0,1.50),(.11,1.49),(.13,1.44),(.20,1.40),(.30,1.34),(.315,1.30),(.305,1.27),(.300,.95),(.315,.93),(.315,.90),(.305,.88),(.310,.42),(.33,.40),(.33,.36),(.28,.32),(.26,.18),(.30,.16),(.30,.13),(0,.12)],(sx_,0,sz_),IRON,n=44); [R.tube([(sx_+.22*np.cos(a),.16,sz_+.22*np.sin(a)),(sx_+.30*np.cos(a),.08,sz_+.30*np.sin(a)),(sx_+.33*np.cos(a),.0,sz_+.33*np.sin(a))],[.030,.022,.032],IRON,n=9) for a in np.arange(4)*pi/2+pi/4]; B3((sx_,1.48,sz_),(sx_,2.0,sz_),.085,TIN,20); R.tube([(sx_,1.98,sz_),(sx_+.06,2.1,sz_),(6.2,2.16,sz_)],.085,TIN,n=18)
R.box((sx_,.66,sz_+.305),(.26,.24,.03),IRON,r=.01); [R.box((sx_-.08+.04*i,.66,sz_+.322),(.020,.15,.004),BULB(1.6,(1.,.34,.08)),r=.001) for i in range(5)]; R.lathe([(0,.02),(.018,.016),(.018,-.016),(0,-.02)],(sx_+.11,.66,sz_+.335),BRASS,n=14,axis='z'); R.lights.append(dict(at=(sx_,.62,sz_+.48),w=7.,c=(1.,.42,.14),r=.08)); LV.kettle(R,(sx_+.02,1.50,sz_),yaw=.5)
R.lathe([(.17,.30),(.175,.295),(.13,.02),(.12,0)],(6.62,0,-7.2),STEEL,n=26); R.lathe([(0,.27),(.15,.26)],(6.62,0,-7.2),DARK,n=18); [R.box((6.62+rn.normal(0,.06),.27+rn.uniform(0,.04),-7.2+rn.normal(0,.06)),tuple(rn.uniform(.04,.09,3)),V(DARK,base=.012),yaw=rn.uniform(0,3),r=.012) for _ in range(12)]
# ---- the great model of the river boat on her plinth: five feet of her, lit within
def platform(x0,x1,z0,z1,h=.12):
    R.box(((x0+x1)/2,h-.02,(z0+z1)/2),(x1-x0,.04,z1-z0),DEALX,r=.005,n=12,rough=.0015); [R.box(((x0+x1)/2,(h-.04)/2,z),(x1-x0-.02,h-.04,.04),STEEL,r=.004) for z in (z0+.03,z1-.03)]; [R.box((x,(h-.04)/2,(z0+z1)/2),(.04,h-.04,z1-z0-.02),STEELX,r=.004) for x in (x0+.03,x1-.03)]
platform(3.3,6.7,-3.5,-.55); px0,px1,pz0,pz1,ph=4.10,5.90,-3.08,-.92,.80; R.box(((px0+px1)/2,(ph+.12)/2,(pz0+pz1)/2),(px1-px0,ph-.12,pz1-pz0),STEEL,r=.006,n=6,rough=.001); R.box(((px0+px1)/2,ph,(pz0+pz1)/2),(px1-px0+.06,.05,pz1-pz0+.06),V(OAK,base=.05),r=.008,n=6)
for s,zf in ((1,pz1),(-1,pz0)):
    for i in range(3): x=px0+(px1-px0)*(i+.5)/3; W_=((x-.27,zf),(x+.27,zf)) if s>0 else ((x+.27,zf),(x-.27,zf)); bx(R,W_,.27,.46,.53,.52,.016,.008,STEEL,r=.005); bx(R,W_,.27,.62,.12,.02,.016,.024,BRASS,r=.005)
for s,xf in ((1,px1),(-1,px0)):
    for i in range(3): z=pz0+(pz1-pz0)*(i+.5)/3; W_=((xf,z+.32),(xf,z-.32)) if s>0 else ((xf,z-.32),(xf,z+.32)); bx(R,W_,.32,.46,.63,.52,.016,.008,STEEL,r=.005); bx(R,W_,.32,.62,.12,.02,.016,.024,BRASS,r=.005)
def steamer(x,y,z,yaw,L=1.86):
    """a river boat: a flat hull, three decks with their rails and posts, rows of lit windows, two stacks, the wheel astern"""
    B=len(R.L); k=L/1.86; t=np.linspace(-1,1,25); hw=.235*(1-np.clip(t,0,1)**2.6*.90); zz=t*L/2*.96; H_=.10
    for s in (-1,1): put(R,np.stack([np.stack([s*hw,0*t+H_,zz],1),np.stack([s*hw*.97,0*t+H_*.5,zz*.99],1),np.stack([s*hw*.72,0*t,zz*.95],1)]),V(WHITE_,base=.24),(s,-.1,0))
    put(R,np.stack([np.stack([-hw-.03,0*t+H_+.008,zz],1),np.stack([hw+.03,0*t+H_+.0081,zz],1)]),V(OAK,base=.10,res=800),(0,1,0)); [R.tube(np.stack([s*(hw+.03),0*t+H_+.004,zz],1),.006,WHITE_,n=7) for s in (-1,1)]
    decks=[(.118,.170,.42,1.42,.0),(.298,.155,.36,1.20,-.02),(.462,.120,.22,.70,.06)]
    for d,(y0,h,w,l,zc) in enumerate(decks):
        R.box((0,y0+h/2-.006,zc),(w*.74,h-.012,l*.90),V(WHITE_,base=.30),r=.003,sides='xXzZ'); n_=int(l*.9/.062)
        for s in (-1,1):
            lit=[i for i in range(n_)]; xs=s*(w*.37+.0006); Q=[]; D_=[]
            for i in lit: zc_=zc-l*.45+l*.9*(i+.5)/n_; a,b=y0+h*.30,y0+h*.78; q=[(xs,b,zc_+.016*s),(xs,a,zc_+.016*s),(xs,a,zc_-.016*s),(xs,b,zc_-.016*s)]; (Q if rn.random()<.8 else D_).append(q); R.box((xs+s*.001,(a+b)/2,zc_),(.003,b-a+.010,.0035),WHITE_,r=.0004,sides='xXzZ'); R.box((xs+s*.0015,a-.003,zc_),(.005,.004,.040),WHITE_,r=.0005)
            quads(Q,BULB(1.15,(1.,.68,.32)),.4); quads(D_,DIM,.4)
        R.box((0,y0+h+.002,zc),(w+.05,.010,l+.06),WHITE_,r=.003,n=3); sy=y0+h+.008
        ps=np.linspace(zc-l/2-.01,zc+l/2+.01,int(l/.085))
        for s in (-1,1):
            for z_ in ps: R.tube([(s*(w/2+.012),y0-.004,z_),(s*(w/2+.012),y0+h-.002,z_)],.0032,WHITE_,n=6)
            for a,b in zip(ps[:-1],ps[1:]): c_=(a+b)/2; R.tube([(s*(w/2+.012),y0+h-.006,a),(s*(w/2+.012),y0+h-.020,a+.010),(s*(w/2+.012),y0+h-.008,c_),(s*(w/2+.012),y0+h-.020,b-.010),(s*(w/2+.012),y0+h-.006,b)],.0016,WHITE_,n=4)
            for h_ in (.026,.048): R.tube([(s*(w/2+.012),y0+h_,ps[0]),(s*(w/2+.012),y0+h_,ps[-1])],.0017,WHITE_,n=5)
            q_=[(s*(w/2+.012),z_) for z_ in np.arange(ps[0],ps[-1],.018)]; quads([[(a,y0+.048,b+.0012*s),(a,y0+.002,b+.0012*s),(a,y0+.002,b-.0012*s),(a,y0+.048,b-.0012*s)] for a,b in q_],WHITE_,.2)
        for z_ in (ps[0],ps[-1]): [R.tube([(-w/2-.012,y0+h_,z_),(w/2+.012,y0+h_,z_)],.0017,WHITE_,n=5) for h_ in (.026,.048)]
        R.lights.append(dict(at=tuple(np.array([x,y+y0+h*.6,z])),w=.0001,c=(1,1,1),r=.01)) if 0 else None
    y3=.594; R.box((0,y3+.045,.20),(.13,.09,.14),V(WHITE_,base=.32),r=.003); R.box((0,y3+.094,.20),(.17,.010,.18),WHITE_,r=.003); quads([[(-.045+.03*i,y3+.075,.2706),(-.045+.03*i,y3+.035,.2706),(-.020+.03*i,y3+.035,.2706),(-.020+.03*i,y3+.075,.2706)] for i in range(4)],BULB(1.2),.3)
    for s in (-1,1): R.tube([(s*.085,.45,.36),(s*.085,.84,.36)],.0175,IRON,n=16); R.lathe([(.026,.05),(.034,.045),(.024,.02),(.018,0)],(s*.085,.83,.36),IRON,n=18); [R.lathe([(.0185,.004),(.020,.002),(.020,-.002),(.0185,-.004)],(s*.085,h_,.36),BRASS,n=16) for h_ in (.56,.70)]
    R.tube([(-.085,.80,.36),(0,.77,.36),(.085,.80,.36)],.0028,IRON,n=5); R.tube([(0,.10,L*.47),(0,.52,L*.47)],.0045,WHITE_,n=6); R.tube([(0,.51,L*.47),(0,.45,.45)],.0012,IRON,n=4)
    wz=-L/2*.96-.11; [R.lathe([(0,.004),(.014,.004),(.014,-.004),(0,-.004)],(s*.15,.13,wz),RD,n=14,axis='x') for s in (-1,0,1)]; B3((-.18,.13,wz),(.18,.13,wz),.006,IRON)
    for i in range(12):
        a=i*pi/6; R.box((0,.13+.125*np.sin(a),wz+.125*np.cos(a)),(.34,.042,.005),RD,r=.001,tilt=(-a,0)); [B3((s*.15,.13,wz),(s*.15,.13+.14*np.sin(a),wz+.14*np.cos(a)),.0028,RD,5) for s in (-1,0,1)]
    for s in (-1,0,1):
        for r_ in (.075,.135): R.tube([(s*.15,.13+r_*np.sin(a),wz+r_*np.cos(a)) for a in np.linspace(0,2*pi,25)],.0026,RD,n=5)
    for s in (-1,1): beam(R,(s*.19,.108,-L/2*.94),(s*.19,.13,wz-.02),.014,.022,WHITE_,r=.002)
    for z_ in (-.55,.05,.60): R.box((0,-.025,z_),(.50,.05,.07),OAK,r=.005)
    turn(R,B,yaw,(x,y,z))
steamer(5.0,.875,-2.0,0.); [R.lights.append(dict(at=(5.0+s*.34,1.15,z),w=3.2,c=(1.,.68,.34),r=.05)) for s in (-1,1) for z in (-2.5,-1.6)]
for x,z,a in ((3.62,-3.1,.1),(3.80,-1.1,-.2),(6.30,-.85,.3),(6.25,-2.9,.05)): chest_(x,.12,z,.42,.34,.34,CS[int(rn.integers(7))],yaw=a)
for x,z in ((3.5,-2.4),(3.55,-2.1),(6.45,-1.8)): R.lathe([(.05,.33),(.07,.32),(.075,.28),(.072,.03),(.066,0)],(x,.12,z),BRASS if z<-2.2 else COPPER,n=26); R.lathe([(0,.335),(.05,.33)],(x,.12,z),BRASS,n=20)
dlamp(5.72,.825,-1.12,2.4,w=14.)
# the chart table north of it, the lockers, the spool, the globe
bench_(3.05,4.95,-6.15,-4.85,.80,shelf=.25); R.flat((3.15,.8015,-6.02),(1.2,0,.04),(-.03,0,.84),S('w_plan',.72,res=760,weave=5)); dlamp(4.62,.80,-5.85,-.5,w=20.); T.stack(R,(4.60,.80,-5.2),4,yaw=.4); [R.tube([(3.2+.06*i,.84+.05*(i%2),-5.05),(4.1+.05*i,.84+.05*(i%2),-4.98)],.028,V(PAPER,base=.42),n=12) for i in range(4)]; fill(3.2,4.8,.267,-5.5,.5,.4); LV.mug(R,(4.38,.80,-5.5),b=.2)
for i in range(3): z=-5.32+.52*i; sp=v_(GREEN,.25); R.box((7.40,.72,z),(.72,1.42,.50),sp,r=.007,n=4); [(R.box((7.036,.26+.44*j,z),(.014,.42,.46),sp,r=.005),R.box((7.026,.36+.44*j,z),(.012,.016,.12),CHROME,r=.004),R.box((7.028,.40+.44*j,z),(.003,.034,.08),BRASS,r=.001)) for j in range(3)]
fill(7.1,7.7,1.432,-5.3,.4,.3,face=-pi/2) ; crate(6.60,0,-4.60,.62,.60,.62,yaw=.12); LV.packed(R,(6.6,-4.6),(.42,.28,.36),yaw=.5,y=.60,kind=1)
bench_(8.05,8.95,-2.62,-1.98,.92,shelf=.3); dlamp(8.78,.92,-2.42,-.9,w=14.); tray(8.35,.922,-2.25,.34,.24,.05,STEEL,.1,(4,3)); fill(8.12,8.9,.316,-2.3,.4,.4)
def cablespool(x,z,r,h,lie=True):
    for y in (.0,h-.05): n_=7; [R.box((x,y+.025,z-r+2*r*(i+.5)/n_),(2*np.sqrt(max(.01,r*r-(r*(2*(i+.5)/n_-1))**2)),.05,2*r/n_-.004),v_(DEALX,.2),r=.006,n=3,rough=.0015) for i in range(n_)]
    R.lathe([(r*.5,h-.05),(r*.5,.05)],(x,0,z),DEAL,n=24); t=np.linspace(0,9*2*pi,9*26); R.tube(np.stack([x+r*.56*np.cos(t),.09+(h-.18)*(t/t[-1]),z+r*.56*np.sin(t)],1),.030,RUBBER,n=8); R.lathe([(0,.012),(.05,.010),(.06,0)],(x,h,z),STEEL,n=16)
cablespool(9.0,-1.0,.48,.70); LV.mug(R,(9.15,.70,-.85)); R.lathe([(0,.16),(.02,.158),(.022,.145),(.045,.10),(.046,.01),(.04,0)],(8.84,.70,-1.1),JB(),n=18); cablespool(8.2,6.8,.45,.66); T.stack(R,(8.1,.66,6.75),3)
# the globe in its brass ring
gx,gz=10.,0.; R.lathe([(.5*np.sin(a),.5*np.cos(a)) for a in np.linspace(.02,pi-.02,25)],(gx,1.28,gz),S('o_gilt',.16,(1.25,.9,.5),res=420,gloss=5.,dull=.2,fn=lambda a,u,v,r:a*(.55+.9*(cv2.GaussianBlur(r.random((a.shape[0],a.shape[1])).astype('f'),(0,0),26)>.5016))[...,None],weave=0),n=44); R.tube([(gx+.545*np.cos(a),1.28+.545*np.sin(a),gz) for a in np.linspace(0,2*pi,49)],.014,BRASS,n=9); R.lathe([(.53,.014),(.60,.012),(.60,-.012),(.53,-.014)],(gx,1.28,gz),OAK,n=48)
for a in np.arange(4)*pi/2+pi/4: p=np.array([gx+.56*np.cos(a),1.27,gz+.56*np.sin(a)]); q=np.array([gx+.40*np.cos(a),0,gz+.40*np.sin(a)]); R.tube([p,(p+q)/2+[.05*np.cos(a),0,.05*np.sin(a)],q],[.022,.030,.020],OAK,n=10)
beam(R,(gx-.3,.30,gz-.3),(gx+.3,.30,gz+.3),.03,.04,OAK); beam(R,(gx-.3,.30,gz+.3),(gx+.3,.3001,gz-.3),.03,.04,OAK)
# ---- the west side: a long bench under the great window, glass and brass on the sill, the ladder up to it
bench_(-11.72,-11.05,-3.72,-.70,.96,shelf=.28) if 0 else None
R.box((-11.44,.94,-2.2),(.66,.05,3.1),V(OAK,rot=0),r=.006,n=8,rough=.0015); [R.box((x,.46,z),(.08,.92,.08),OAK,r=.005,n=3) for x in (-11.70,-11.18) for z in (-3.66,-2.2,-.74)]; R.box((-11.44,.30,-2.2),(.56,.03,3.0),DEAL,r=.004,n=6)
def fillz(z0,z1,y,x,d,hm): 
    B=len(R.L); nl_=len(R.lights); fill(0.,z1-z0,y,0.,d,hm); turn(R,B,pi/2,(x,0,z1))
fillz(-3.6,-.8,.318,-11.44,.5,.5); fillz(-3.6,-1.9,.967,-11.52,.34,.34); dlamp(-11.35,.965,-1.55,1.1,w=24.); radio(-11.45,.965,-1.1,.34,.22,.24,pi/2)
for i in range(11): z=-3.2+.62*i; glassjar(-11.88,1.45,z,.06,.24) if i%3 else R.lathe([(.03,.30),(.032,.29),(.018,.22),(.075,.14),(.08,.02),(.07,0)],(-11.88,1.45,z),[BRASS,COPPER][i%2],n=22)
for z in (3.05,3.47): beam(R,(-10.95,.01,z),(-11.72,4.1,z),.035,.075,OAK,r=.005)
for i in range(12): t=(i+.7)/12.4; B3((-10.95-.77*t,.01+4.09*t,3.05),(-10.95-.77*t,.01+4.09*t,3.47),.016,OAK,9)
drum(-10.5,-1.5,.33,.92,RUST); [drum(x,z,.29,.90,sp) for x,z,sp in ((-7.6,5.4,RUST),(-7.4,4.8,GREEN),(-7.0,5.7,STEEL),(10.5,3.0,RUST))]
for i in range(4): R.lathe([(0,.29),(.07,.288),(.09,.28),(.10,.26),(.10,.02),(.09,0)],(-11.,0,.15+.45*i),[COPPER,STEEL,GREEN,RUST][i],n=26); R.tube([(-11.07,.27,.15+.45*i),(-11.05,.36,.15+.45*i),(-10.95,.36,.15+.45*i),(-10.93,.27,.15+.45*i)],.005,IRON,n=6)
for x,z,n_ in ((-11.,2.5,3),(-11.,7.,2),(-11.,-8.,1)):
    for i in range(n_): crate(x,.60*i,z,.70,.58,.60,yaw=rn.normal(0,.05))
LV.packed(R,(-11.,7.),(.5,.34,.42),yaw=.3,y=1.2,kind=2); T.openbox(R,(-11.,-8.),(.5,.36,.44),yaw=.2,y=.60)
# a low table with books and a lamp; cases in two rows, packed to travel; a round board where the next town begins, its houses still bare wood
bench_(-9.2,-7.8,1.0,2.0,.42,t=.04); T.stack(R,(-8.8,.42,1.5),5,w=.22,d=.3,yaw=.1); T.stack(R,(-8.35,.42,1.72),2,yaw=-.4); LV.wireless(R,(-8.2,.42,1.32),yaw=.3); LV.mug(R,(-8.55,.42,1.25))
platform(-4.02,-1.98,1.28,2.72,.42) if 0 else None; bench_(-4.,-2.,1.3,2.7,.42,t=.04)
for i in range(5):
    for j,z in enumerate((1.68,2.32)): chest_(-3.72+.36*i+.02*j,.42,z,.32,.26+.02*((i+j)%3),.36,CS[(i*2+j)%7],yaw=rn.normal(0,.04))
bench_(-7.,-5.,1.3,2.7,.42,t=.04); R.lathe([(0,.022),(.68,.022),(.69,.018),(.69,.002),(.68,0)],(-6.,.42,2.),V(OAK,base=.13),n=56)
for i in range(22):
    a=i*2.39996; r_=.10+.55*np.sqrt((i+.5)/22); x,z=-6.+r_*np.cos(a)*.92,2.+r_*np.sin(a)*.92; w,d=rn.uniform(.07,.12,2); h=rn.uniform(.08,.28); R.box((x,.442+h/2,z),(w,h,d),v_(DEAL,.2),yaw=a,r=.003,n=2); R.box((x,.442+h+.008,z),(w*.7,.016,d*.6),v_(DEAL,.2),yaw=a,r=.002)
T.stack(R,(-5.18,.42,1.5),2); spanner(-6.9+.1,2.55,.18,.4,y=.42)
# the ring light on its pole (9), the brass glass on its three legs, a low platform with the merry-go-round he never finished
R.lathe([(.03,.06),(.10,.05),(.24,.03),(.26,.012),(.26,0)],(-5.,0,3.),IRON,n=40); B3((-5.,.03,3.),(-5.,2.50,3.),.022,STEEL,14); R.lathe([(.03,.10),(.06,.08),(.10,.03),(.03,0)],(-5.,2.42,3.),STEEL,n=24); R.tube([(-5.+.34*np.cos(a),2.56,3.+.34*np.sin(a)) for a in np.linspace(0,2*pi,41)],.018,BULB(3.4,(1.,.74,.42)),n=10); [B3((-5.,2.50,3.),(-5.+.33*np.cos(a),2.56,3.+.33*np.sin(a)),.006,STEEL,6) for a in np.arange(3)*2*pi/3]; [R.lights.append(dict(at=(-5.+.3*np.cos(a),2.52,3.+.3*np.sin(a)),w=14.,c=(1.,.70,.38),r=.05)) for a in np.arange(3)*2*pi/3]
for a in np.arange(3)*2*pi/3+.3: R.tube([(5.,1.16,3.),(5.+.22*np.cos(a),.60,3.+.22*np.sin(a)),(5.+.42*np.cos(a),.0,3.+.42*np.sin(a))],[.020,.022,.014],OAK,n=9)
R.lathe([(0,.10),(.035,.09),(.05,.05),(.05,0)],(5.,1.14,3.),BRASS,n=22); tp,tq=np.array([4.62,1.18,3.06]),np.array([5.72,1.62,2.90]); e=(tq-tp)/np.linalg.norm(tq-tp); R.tube([tp,tp+e*.30],.026,BRASS,n=18); R.tube([tp+e*.28,tp+e*.72],.036,HIDE,n=20); R.tube([tp+e*.70,tq-e*.06],.042,BRASS,n=22); R.tube([tq-e*.10,tq],.052,BRASS,n=24); R.tube([tp-e*.04,tp],[.018,.024],IRON,n=14); [R.tube([tp+e*s,tp+e*(s+.012)],.045,BRASS,n=22) for s in (.28,.70)]
platform(5.,7.,1.3,2.7,.30); mx,mz=6.,2.; R.lathe([(0,.05),(.46,.05),(.48,.04),(.48,0)],(mx,.30,mz),V(WHITE_,base=.26),n=48); B3((mx,.34,mz),(mx,1.02,mz),.022,BRASS,14); k_=16
for i in range(k_):
    a0,a1=i*2*pi/k_,(i+1)*2*pi/k_; c0,c1=np.array([np.cos(a0),0,np.sin(a0)]),np.array([np.cos(a1),0,np.sin(a1)]); sp=RD if i%2 else WHITE_; up_=np.array([mx,0,mz]); put(R,[[up_+c0*.02+[0,1.10,0],up_+c1*.02+[0,1.10,0]],[up_+c0*.25+[0,.99,0],up_+c1*.25+[0,.99,0]],[up_+c0*.50+[0,.88,0],up_+c1*.50+[0,.88,0]],[up_+c0*.50+[0,.82,0],up_+c1*.50+[0,.82,0]]],sp,(c0+c1)/2+[0,1.2,0]); R.lathe([(0,.006),(.006,0),(0,-.006)],tuple(up_+c0*.505+[0,.85,0]),BULB(4.),n=8)
    if i%2==0:
        p=up_+c0*.38; B3(p+[0,.35,0],p+[0,.90,0],.005,BRASS,7); y_=.50+.05*np.sin(i*1.7); B=len(R.L); R.lathe([(0,.075),(.022,.066),(.030,.03),(.030,-.03),(.024,-.06),(0,-.072)],(0,0,0),[RUST,WHITE_,OAK,GREEN][(i//2)%4],n=14,axis='z'); beam(R,(0,.02,.05),(0,.085,.095),.024,.030,WHITE_,r=.006); beam(R,(0,.085,.085),(0,.070,.135),.020,.024,WHITE_,r=.006); [R.tube([(s*.016,-.01,z_),(s*.018,-.05,z_+.02*np.sign(z_)),(s*.018,-.085,z_-.01)],[.008,.006,.006],WHITE_,n=6) for s in (-1,1) for z_ in (.05,-.05)]; R.box((0,.032,-.005),(.05,.008,.045),RD,r=.003); turn(R,B,-a0,tuple(p+[0,y_-.0,0]))
R.lathe([(0,.03),(.012,.02),(.006,0)],(mx,1.10,mz),BRASS,n=12); R.lights.append(dict(at=(mx,.80,mz+.1),w=8.,c=(1.,.66,.32),r=.06)); [chest_(x,.30,z,.34,.26,.28,CS[int(rn.integers(7))],yaw=a) for x,z,a in ((5.25,1.55,.2),(6.72,2.42,-.3),(6.72,1.55,.1))]
# the steel case he sits on beside the table (23 to 29)
chest_(2.42,0,-.35,.40,.435,.62,V(STEEL,base=.045),yaw=0.)
# ---- the south side: six chairs before his bench, for whoever came to see; a table with a lamp; the board of plans on the glass
for x,z in ((-.49,5.53),(.49,5.53),(-1.43,5.77),(1.43,5.77),(-2.29,6.22),(2.29,6.22)): T.chair(R,(x,z),np.arctan2(-x,3.-z)+rn.normal(0,.12),throw=False,seat=V(HIDE,base=.022))
bench_(-2.20,-.80,6.55,7.45,.74); dlamp(-1.05,.74,6.85,-2.4,w=18.); T.stack(R,(-1.9,.74,7.1),5,w=.2,d=.28,yaw=.2); R.flat((-1.72,.7415,6.72),(.5,0,.03),(-.02,0,.36),S('w_plan',.7,res=760,weave=5)); LV.mug(R,(-1.3,.74,7.2)); LV.reel(R,(-.95,.74,7.28),r=.11,lean=-.1)
bench_(1.90,2.50,6.85,7.45,.66); LV.wireless(R,(2.2,.66,7.15),yaw=pi+.2)
R.lathe([(.02,.05),(.12,.04),(.17,.02),(.17,0)],(2.95,0,7.3),IRON,n=30); B3((2.95,.03,7.3),(2.95,1.62,7.3),.012,BRASS,10); T.shade(R,(2.95,0,7.3),1.86,1.58,.12,.22,power=.8,n=30); R.lights.append(dict(at=(2.95,1.70,7.3),w=26.,c=(1.,.60,.26),r=.06))
def stool(x,z,h=.70): R.lathe([(0,.04),(.16,.04),(.175,.03),(.175,.008),(.16,0)],(x,h-.04,z),OAK,n=30); [R.tube([(x+.11*np.cos(a),h-.03,z+.11*np.sin(a)),(x+.19*np.cos(a),0,z+.19*np.sin(a))],[.016,.014],STEEL,n=8) for a in np.arange(4)*pi/2+pi/4]; R.tube([(x+.165*np.cos(a),h*.34,z+.165*np.sin(a)) for a in np.linspace(0,2*pi,29)],.008,STEEL,n=7)
stool(2.42,4.6); stool(8.,5.); stool(-9.9,-2.2,.62)
R.box((3.6,.006,4.6),(.48,.012,.36),IRON,r=.003); [R.box((3.6,.014,4.46+.04*i),(.42,.006,.010),STEEL,r=.002) for i in range(8)]
crate(9.5,0,6.,.70,.60,.60,yaw=.1); crate(9.48,.60,6.,.62,.58,.56,yaw=-.15); LV.packed(R,(10.35,6.3),(.55,.42,.5),yaw=.4,kind=3); LV.packed(R,(10.4,6.25),(.45,.3,.4),yaw=.1,y=.42,kind=1)
R.tag='far'
R.box((-7.5,1.50,8.50),(2.2,.04,.32),DEALX,r=.005,n=5); [beam(R,(x,1.48,8.36),(x,1.22,8.80),.03,.03,STEEL,r=.003) for x in (-8.5,-7.5,-6.5)]; x=-8.5
for i in range(9): (glassjar if i%2 else lambda x,y,z,r,h:LV.tin(R,(x,y,z),r=r,h=h,tint=tuple(rn.uniform(.7,1.2,3)),b=.05))(x+.24*i,1.52,8.48,.07,.19)
R.box((0.,1.95,8.80),(3.5,1.5,.03),V(CARD,base=.11),r=.004,n=3); [R.box((0,1.95+s*.765,8.79),(3.56,.05,.05),OAKX,r=.004) for s in (-1,1)]; [R.box((s*1.765,1.95,8.79),(.05,1.58,.05),OAK,r=.004) for s in (-1,1)]; R.flat((1.62,2.62,8.783),(-1.55,0,0),(0,-1.30,0),S('w_notes',.34,res=460,weave=5)); R.flat((-.10,2.62,8.783),(-1.5,0,0),(0,-1.30,0),S('w_photos',.70,res=400,weave=5)) if 0 else None
PD=np.random.default_rng(77)
def drawn(kind,seed):
    """a sheet off his board: 0 the bridge from the side, 1 the boat, 2 wheels that turn each other, 3 a plan of streets with a route, 4 a page of his writing, 5 a circuit, 6 waves, one under the other"""
    def fn(a,u,v,r):
        r=np.random.default_rng(seed); W,H=u[-1],v[-1]; k=3; h,w=a.shape[:2]; m=np.zeros((h*k,w*k),'f'); sx,sy=w*k/W,h*k/H; P=lambda p:(int(p[0]*W*sx),int(p[1]*H*sy)); t_=max(1,int(.0011*sx)); hand=lambda q:[(x+r.normal(0,.003),y+r.normal(0,.003)) for x,y in q]
        def ln(q,c=1.,t=1.): q=hand(q); [cv2.line(m,P(p),P(o),c,max(1,int(t_*t)),cv2.LINE_AA) for p,o in zip(q[:-1],q[1:])]
        def ci(x,y,q,c=1.,t=1.): cv2.circle(m,P((x,y)),int(q*W*sx),c,max(1,int(t_*t)),cv2.LINE_AA)
        def words(x0,y0,x1,n,hh=.022): 
            for i in range(n):
                x=x0
                while x<x1-.03: l=r.uniform(.03,.10); xs=np.arange(x,min(x+l,x1),.006); ln([(q,y0+i*hh*1.75+hh*.45*np.sin(j*2.1+r.uniform(0,2))*r.uniform(.5,1)) for j,q in enumerate(xs)],.85,.7) if len(xs)>1 else None; x+=l+.022
        if kind==0:
            ln([(.05,.55),(.95,.55)],1,1.6); ln([(.05,.58),(.95,.58)])
            for x in (.28,.72): ln([(x,.82),(x,.20)],1,1.6); ln([(x+.03,.82),(x+.03,.20)])
            q=np.linspace(0,1,15); ln([(.295+.44*t,.22+.29*4*t*(1-t)) for t in q]); ln([(.05+.24*t,.54-.32*t**2) for t in q]); ln([(.735+.22*t,.22+.32*t**.5) for t in q]); [ln([(x,.22+.29*4*((x-.295)/.44)*(1-(x-.295)/.44)),(x,.55)],.7,.6) for x in np.linspace(.33,.70,10)]; ln([(.05,.84),(.95,.84)],.6); words(.10,.90,.80,1)
        elif kind==1:
            ln([(.10,.66),(.16,.78),(.80,.78),(.86,.64),(.10,.66)],1,1.5)
            for y in (.64,.52,.41): ln([(.17,y),(.78,y)]); [ln([(x,y),(x,y-.10)],.8,.7) for x in np.linspace(.18,.77,11)]
            ln([(.26,.31),(.70,.31),(.70,.41),(.26,.41),(.26,.31)]); [ln([(x,.31),(x,.10),(x+.03,.10),(x+.03,.31)]) for x in (.40,.54)]; ci(.90,.66,.085); [ln([(.90,.66),(.90+.11*np.cos(t),.66+.085*np.sin(t))],.8,.7) for t in np.arange(8)*pi/4]; words(.08,.88,.60,2)
        elif kind==2:
            for x,y,q,n in ((.36,.34,.20,18),(.68,.52,.13,12),(.44,.72,.10,9)): ci(x,y,q); ci(x,y,q*.25); ci(x,y,q*.82,.6,.6); [ln([(x+q*np.cos(t),y+q*np.sin(t)*W/H),(x+q*1.10*np.cos(t),y+q*1.10*np.sin(t)*W/H)],1,1.6) for t in np.arange(n)*2*pi/n]
            words(.60,.14,.94,3)
        elif kind==3:
            for x in np.linspace(.08,.92,8): ln([(x,.06),(x+r.uniform(-.03,.03),.86)],.6,.8)
            for y in np.linspace(.08,.84,7): ln([(.05,y),(.95,y+r.uniform(-.03,.03))],.6,.8)
            q=np.linspace(0,1,12); ln([(.05+.9*t,.60-.25*t+.06*np.sin(t*7)) for t in q],1,2.6); ln([(.05+.9*t,.67-.25*t+.06*np.sin(t*7)) for t in q],1,2.6); [ci(r.uniform(.1,.9),r.uniform(.1,.8),.022,1,1.6) for _ in range(6)]; words(.08,.92,.7,1)
        elif kind==4: ln([(.10,.10),(.62,.10)],1,1.4); words(.10,.17,.92,int((.95-.17)/.042))
        elif kind==5:
            for y in (.22,.50,.78): ln([(.06,y),(.94,y)],.9); q=.22+.05*r.integers(0,3); ln([(q+.014*i,y+(.028 if i%2 else -.028)) for i in range(9)],1,1.); ci(.60,y,.055); ln([(.57,y-.035),(.57,y+.035)],1,1.3); ln([(.78,y-.04),(.78,y+.04)],1,1.3); ln([(.805,y-.04),(.805,y+.04)],1,1.3)
            ln([(.30,.22),(.30,.50)],.9); ln([(.70,.50),(.70,.78)],.9); words(.10,.90,.7,1)
        else: [ln([(x,.14+.15*i+.045*np.sin(x*(9+5*i)+i)*np.exp(-((x-.5)/.34)**2)) for x in np.linspace(.06,.94,60)],1,1.1) for i in range(5)]; words(.10,.90,.6,1)
        m=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA); ink=np.array([(.035,.045,.10),(.03,.025,.02),(.10,.03,.02)][seed%7//3 if seed%7<6 else 2],'f'); m=np.clip(m*1.15,0,.92)[...,None]; n=cv2.resize(r.random((6,5)).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC)[...,None]; return a*(.86+.24*n)*(1-m)+ink*m
    return fn
for i in range(15): a=rn.normal(0,.05); w,h=rn.uniform(.16,.30),rn.uniform(.20,.34); x0=-.28-.30*(i%5)+rn.uniform(-.02,.02); y0=2.60-.44*(i//5); R.flat((x0,y0,8.7825-.0006*i),(-w*np.cos(a),w*np.sin(a),0),(h*np.sin(a)*-1,-h*np.cos(a),0),(lambda b:V(PAPER,base=b,fn=drawn((0,4,2,3,1,5,4,3,6,0,4,2,1,5,4)[i],i+20)) if i not in (2,8,13) else S('w_photos',b*1.25,res=PAPER['res'],crop=((.04,.05,.40,.46),(.50,.06,.94,.47),(.06,.52,.46,.95))[(2,8,13).index(i)],fit=True,weave=5))(rn.uniform(.22,.38))); R.lathe([(0,.008),(.006,.005),(0,0)],(x0-w/2,y0-.02,8.781),BRASS,n=8,axis='z')
# shelves of tins on the east wall, a bench under them, oars and a life ring: this was a boat yard once
for y,u0,u1 in ((1.55,.55,2.75),(2.12,.55,2.75),(1.62,12.3,14.8),(2.2,12.3,14.8)):
    p,q=pt(EW,u0,y,.16),pt(EW,u1,y,.16); R.box(tuple((p+q)/2),(.30,.035,u1-u0),DEAL,r=.004,n=5); [beam(R,pt(EW,u,y-.02,.28),pt(EW,u,y-.24,.03),.025,.025,STEEL,r=.003) for u in (u0+.15,(u0+u1)/2,u1-.15)]; B=len(R.L); fill(0.,u1-u0-.04,y+.018,0.,.24,.40); turn(R,B,-pi/2,(XE-.16,0,ZN+u0+.02))
p=pt(EW,13.5,.84,.34); R.box(tuple(p),(.66,.05,2.9),OAK,r=.006,n=7,rough=.0015); [R.box((x,.41,z),(.08,.82,.08),OAK,r=.005) for x in (11.40,11.92) for z in (3.15,4.5,5.85)]; dlamp(11.55,.865,4.0,-1.2,w=20.); B=len(R.L); fill(0.,1.5,.867,0.,.34,.3); turn(R,B,-pi/2,(11.66,0,4.35))
for i in range(4): beam(R,(11.3-.1*i,.02,-3.45-.10*i),(11.9,3.1+.1*i,-3.35-.06*i),.045,.045,v_(OAK),r=.016); beam(R,(11.9-.06,2.55+.1*i,-3.36-.06*i),(11.93,3.35+.1*i,-3.35-.06*i),.02,.14,v_(OAK),r=.006,up=(0,0,1))
t=np.linspace(0,2*pi,49); R.tube(np.stack([0*t+11.84,2.75+.33*np.sin(t),7.2+.33*np.cos(t)],1),.06,WHITE_,n=14); [R.tube([(11.84,2.75+.33*np.sin(a),7.2+.33*np.cos(a)) for a in np.linspace(c-.16,c+.16,6)],.0625,RD,n=14) for c in (.8,2.37,3.94,5.5)]
# the tin hood over the near end of the bench (2, 9): a square funnel on a chain, lit
R.tag='lamp'; hood_=len(R.L); hx,hy,hz=1.62,2.92,2.95; q=lambda r,y:[np.array([hx+s*r,y,hz+t*r]) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]; A_,B_=q(.09,hy+.38),q(.27,hy)
for i in range(4): j=(i+1)%4; n_=(B_[i]+B_[j])/2-[hx,hy,hz]; put(R,[[A_[i],A_[j]],[B_[i],B_[j]]],RUST,n_+[0,.15,0]); put(R,[[A_[i]-np.sign(A_[i]-[hx,0,hz])*[.004,0,.004],A_[j]-np.sign(A_[j]-[hx,0,hz])*[.004,0,.004]],[B_[i]*.0+B_[i]-np.sign(B_[i]-[hx,0,hz])*[.004,0,.004],B_[j]-np.sign(B_[j]-[hx,0,hz])*[.004,0,.004]]],V(WHIT,base=.16),-n_); beam(R,B_[i],B_[j],.014,.014,STEEL,r=.003); beam(R,A_[i],B_[i],.010,.010,STEEL,r=.002)
R.box((hx,hy+.39,hz),(.19,.03,.19),STEEL,r=.005); B3((hx,hy+.40,hz),(hx,6.9,hz),.007,IRON,7); R.lathe([(0,-.05),(.03,-.03),(.036,0),(.02,.06),(.016,.10)][::-1],(hx,hy+.17,hz),BULB(7.),n=18); R.lights.append(dict(at=(hx,hy+.06,hz),w=34.,c=(1.,.62,.28),r=.06))
R.leaves.append(('hood',hood_,len(R.L),(hx,6.9,hz)))
# paper birds and prisms on threads, over the way in (9)
for i in range(11): x,z=7.0+rn.uniform(-.9,1.4),3.2+rn.uniform(-1.2,1.4); y=2.5+rn.uniform(0,1.3); B3((x,y+.06,z),(x,6.9,z),.0012,IRON,4); r_=rn.uniform(.05,.09); a=rn.uniform(0,6); P=[np.array([x+r_*np.cos(a+k*2*pi/5),y+.01*(k%2),z+r_*np.sin(a+k*2*pi/5)]) for k in range(5)]; T_=np.array([x,y+.07,z]); D_=np.array([x,y-.12,z]); sp=V(PAPER,base=.34) if i%2 else COPPER; [(put(R,[[T_,T_],[P[k],P[(k+1)%5]]],sp,P[k]+P[(k+1)%5]-2*np.array([x,y-.03,z])),put(R,[[P[k],P[(k+1)%5]],[D_,D_]],sp,P[k]+P[(k+1)%5]-2*np.array([x,y+.05,z]))) for k in range(5)]
