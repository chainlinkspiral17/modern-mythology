# room.py: the floor in two stones, the plaster and the panelling, the river windows with their blinds, the three ways out, what hangs on the walls and from the ceiling
R.tag='floor'; R.flat((-9.1,-.004,ZN-.1),(14.2,0,0),(0,0,12.95),GROUT,n=4,m=4); g=.0016
for i in range(-15,9):
    for j in range(-10,12):
        x0,x1,z0,z1=max(i*.6,-9.05),min(i*.6+.6,5.0),max(j*.6,-6.05),min(j*.6+.6,6.8)
        if x1-x0<.02 or z1-z0<.02: continue
        R.box(((x0+x1)/2,-.010+float(rn.normal(0,.0004)),(z0+z1)/2),(x1-x0-2*g,.020,z1-z0-2*g),v_(LIGHT if (i+j)%2 else BLACK,.10),r=.0022,sides='Y',n=2)
# ---- plaster over boards, north and east; wood from floor to ceiling on the river side
ND=(2.35,3.65,0.,2.20); NO=(6.5,8.35,0.,2.35); ED1=(2.1,3.9,0.,2.35); ED2=(8.5,9.9,0.,2.20); ED3=(10.02,10.90,0.,2.10)       # the river door and the way to the back hall; the front door, the kitchen alcove, the back door (metres along each wall)
R.tag='wall'; walls(NW,0.,13.95,.98,HT,PLAS,(ND,NO)); walls(EW,0.,12.,.98,HT,PLAS,(ED1,ED2,ED3))
R.tag='wood'
def spans(L,holes,g=.085):
    u=0.; o=[]
    for a,b,*_ in sorted(holes): o.append((u,a-g)); u=b+g
    return [(a,b) for a,b in o+[(u,L)] if b-a>.05]
for W_,L,H_ in ((NW,13.95,(ND,NO)),(EW,12.,(ED1,ED2,ED3))):
    for a,b in spans(L,H_):
        n=max(1,round((b-a)/.115)); w=(b-a)/n
        for i in range(n): bx(R,W_,a+w*(i+.5),.52,w-.002,.86,.020,.004,v_(FRONT,.16),r=.0045,sides='xXzZ')
        A_,B_=along(W_,a,b); J.run(R,A_,B_,.965,J.CHAIR,WOODX,k=1.15); J.run(R,A_,B_,.168,J.BASE,WOODX,k=1.)
def casing(W_,h,w=.085,top=True):
    a,b,y0,y1=h
    for u in (a-w/2,b+w/2): bx(R,W_,u,(y1+w)/2,w,y1+w,.050,.014,WOOD,r=.008,n=3); bx(R,W_,u,(y1+w)/2,w*.45,y1,.010,.042,WOOD,r=.004)
    if top: bx(R,W_,(a+b)/2,y1+w/2,b-a,w,.050,.014,WOODX,r=.008,n=3); bx(R,W_,(a+b)/2,y1+w+.018,b-a+2*w+.05,.036,.085,.020,WOODX,r=.010,n=3)
    for u in (a+.006,b-.006): bx(R,W_,u,y1/2,.018,y1,.16,-.085,WOOD,r=.003)
    bx(R,W_,(a+b)/2,y1-.006,b-a,.018,.16,-.085,WOODX,r=.003)
for W_,h in ((NW,ND),(NW,NO),(EW,ED1),(EW,ED2),(EW,ED3)): casing(W_,h)
for W_,a,b in ((NW,0,13.95),(EW,0,12.),(SW,0,12.),(WW,0,12.75)): A_,B_=along(W_,a,b); J.run(R,A_,B_,HT-.175,J.CROWN,WOODX,k=1.30,ends=(-1,-1)); J.run(R,A_,B_,HT-.255,J.PLATE,WOODX,k=1.2)
for a,b,e in (((XE,6.),(3.,6.),(-1,1)),((3.,6.),(3.,ZS),(1,-1))): J.run(R,a,b,HT-.175,J.CROWN,WOODX,k=1.30,ends=e); J.run(R,a,b,HT-.255,J.PLATE,WOODX,k=1.2)
# the river wall. u along it from the south: z=6.75-u
WINS=[(.10,1.36),(-1.43,-.17),(-2.95,-1.70),(-4.23,-3.20),(-5.45,-4.42)]; U_=lambda z:ZS-z
holes=[(U_(b),U_(a),1.08,3.10) for a,b in WINS]; walls(WW,0.,12.75,.12,HT,V(WOOD,base=.022),holes); J.run(R,(XW,ZS),(XW,ZN),.168,J.BASE,WOODX)
for a,b in WINS: J.panel(R,*WW,U_(b)-.0,U_(a),.22,.96,spec=WOOD)
edge=[1.43]+[q for a,b in WINS for q in (a,b)]
for z in (1.43,-.035,-1.565,-3.075,-4.325,-5.72): bx(R,WW,U_(z),1.76,.115,3.16,.050,.016,WOOD,r=.010,n=4); [bx(R,WW,U_(z),y,.135,.05,.066,.022,WOODX,r=.010) for y in (.20,1.02,3.14)]
PICS=[]      # the panels south of the last window, two rows, each with a boat in it
for i,(z0,z1) in enumerate(((1.50,2.92),(3.00,4.44),(4.52,6.66))):
    for y0,y1 in ((1.10,2.02),(2.10,3.06)): J.panel(R,*WW,U_(z1)+.02,U_(z0)-.02,y0,y1,spec=WOOD)
    J.panel(R,*WW,U_(z1)+.02,U_(z0)-.02,.22,.96,spec=WOOD)
for z in (2.96,4.48): bx(R,WW,U_(z),1.76,.085,3.16,.046,.012,WOOD,r=.010,n=4)
J.run(R,(XW,ZS),(XW,ZN),1.055,J.CHAIR,WOODX,k=1.05); J.run(R,(XW,ZS),(XW,ZN),2.07,J.PLATE,WOODX,k=.9) if 0 else None
def window(W_,a,b,y0,y1,bars=1,down=.44):
    """a sash in its box: sill, stiles, one rail, glass; its blind let down a part of the way, slat by slat"""
    w=b-a; E_,N_=E3(W_)
    for u in (a+.02,b-.02): bx(R,W_,u,(y0+y1)/2,.045,y1-y0,.17,-.085,WOOD,r=.006,n=3)
    bx(R,W_,(a+b)/2,y0+.012,w,.030,.17,-.085,WOODX,r=.006,n=3); bx(R,W_,(a+b)/2,y0-.008,w+.16,.030,.10,.045,WOODX,r=.010,n=4); bx(R,W_,(a+b)/2,y1-.012,w,.030,.17,-.085,WOODX,r=.004)
    for s,(c,d,z) in enumerate(((y0+.03,(y0+y1)/2+.02,-.120),((y0+y1)/2-.02,y1-.02,-.150))):
        for u in (a+.065,b-.065): bx(R,W_,u,(c+d)/2,.045,d-c,.030,z,WOOD,r=.005,n=2)
        for y in (c+.025,d-.022): bx(R,W_,(a+b)/2,y,w-.09,.045,.030,z,WOODX,r=.005,n=2)
        R.flat(pt(W_,a+.085,d-.04,z),E_*(w-.17),(0,-(d-c-.085),0),CLEAR)
    bx(R,W_,(a+b)/2,(y0+y1)/2+.048,.055,.014,.030,-.100,BRASS,r=.004); z=-.045; yb=y1-(y1-y0)*down; bx(R,W_,(a+b)/2,y1-.035,w-.06,.050,.045,z,WOODX,r=.006); n=int((y1-.07-yb)/.030)
    for i in range(n): y=y1-.075-.030*i; c=pt(W_,(a+b)/2,y,z); _,_,_,yaw,_=fr(*W_); R.box(tuple(c),(w-.075,.0028,.036),v_(V(WOODX,base=.032),.12),yaw,r=.0012,tilt=(-.62,0),n=2)
    bx(R,W_,(a+b)/2,yb-.010,w-.07,.022,.038,z,WOODX,r=.006); [R.tube([pt(W_,u,y1-.06,z+.021),pt(W_,u,yb,z+.021)],.0016,PAPER,n=4) for u in (a+.16,b-.16)]; R.tube([pt(W_,b-.10,y1-.06,z+.03),pt(W_,b-.10,yb-.16,z+.034)],.0022,PAPER,n=5); R.lathe([(0,.018),(.006,.014),(.008,0),(.005,-.016),(0,-.018)],tuple(pt(W_,b-.10,yb-.175,z+.034)),BRASS,n=10)
for i,(a,b) in enumerate(WINS): window(WW,U_(b),U_(a),1.08,3.10,down=(.46,.43,.45,.44,.47)[i])
# ---- the south side: tiles behind the cooks, and a return where the sink is
R.tag='cook'; rect(SW,0.,12.,0.,HT,V(WOOD,base=.018),off=0.); tw,th=.108,.108
for W_,u0,u1,y0,y1 in ((SW,0.,9.4,.86,2.27),(SX,0.,1.95,.86,1.95),(((3.,6.),(3.,6.75)),0.,.75,.86,2.27)):
    rect(W_,u0,u1,y0-.02,y1+.02,V(GROUT,base=.07),off=.004)
    for j in range(int((y1-y0)/th)):
        m=int((u1-u0)/tw)
        for i in range(m):
            if W_ is SW and (1.55<i*tw<8.2) and j*th<.50: continue          # steel stands before it there
            u=u0+tw*(i+.5); y=y0+th*(j+.5); bx(R,W_,u,y,tw-.004,th-.004,.008,.007,v_(TILE,.05),r=.0035,sides='ZxXyY')
R.tag='wall'; walls(SX,0.,1.95,0.,HT,PLAS); walls(((3.,6.),(3.,6.75)),0.,.75,0.,HT,PLAS); rect(SW,9.4,12.,0.,HT,V(FRONT,base=.018),off=.006)
R.tag='ceil'; R.flat((XW,HT,ZS),(13.95,0,0),(0,0,-12.75),CEIL,n=8,m=8)
# ---- the river door (10), the front door, the back door with its bell, the swing doors to the alcove
def door(W_,a,b,h,glass=(.95,1.95),push=1.,ajar=0.,bell=False,sp=None,z=-.075,hinge='a'):
    sp=sp or WOOD; E_,N_=E3(W_); B=len(R.L); w=b-a; W0=((0.,0.),(w,0.)); k=.115
    for u in (k/2,w-k/2): bx(R,W0,u,h/2+.004,k,h-.012,.042,0,sp,r=.005,n=3)
    for y,t in ((.13,.24),(glass[0]-.07,.14),(h-.07,.13)): bx(R,W0,w/2,y,w-2*k,t,.042,0,V(sp,rot=1),r=.005,n=3)
    J.panel(R,(0,.012),(w,.012),k,w-k,.25,glass[0]-.14,k=.5,spec=sp); J.panel(R,(w,-.012),(0,-.012),k,w-k,.25,glass[0]-.14,k=.5,spec=sp); R.flat((k,glass[1]+.05,0),(w-2*k,0,0),(0,-(glass[1]-glass[0]+.05),0),CLEAR); bx(R,W0,w/2,glass[1]+.06,w-2*k,.03,.042,0,V(sp,rot=1),r=.005)
    J.ring(R,(k-.012,glass[1]+.062,.020),(w-2*k+.024,0,0),(0,-(glass[1]-glass[0]+.074),0),(0,0,1),J.BEAD,sp)
    if push: R.tube([(.07,push,.055),(w-.07,push,.055)],.014,CHROME,n=12); [(R.box((u,push,.036),(.030,.060,.045),CHROME,r=.006),) for u in (.085,w-.085)]; R.box((w/2,.18,.0225),(w-.06,.22,.002),V(BRASS,base=.18),r=.0008)
    _,_,_,yaw,_=fr(*W_); o=pt(W_,a,0,z); turn(R,B,0,(0,0,0))
    if hinge=='b':
        for q in R.L[B:]: q['P']=q['P']-np.array([w,0,0])
        o=pt(W_,b,0,z)
    turn(R,B,yaw+ajar,tuple(o))
def bell(W_,u,y):
    p=pt(W_,u,y,.0); _,N_=E3(W_); R.tube([p,p+N_*.05+[0,.03,0],p+N_*.11+[0,.035,0],p+N_*.145+[0,.015,0],p+N_*.13+[0,-.005,0]],.0035,BRASS,n=7); c=p+N_*.13; R.lathe([(0,0),(.010,-.001),(.017,-.008),(.020,-.022),(.026,-.036),(.033,-.041),(.031,-.043),(.022,-.036)],tuple(c),BRASS,n=26); R.lathe([(0,-.036),(.006,-.040),(.006,-.047),(0,-.051)],tuple(c),BRASS,n=12)
R.tag='wood'; door(NW,ND[0]+.02,ND[1]-.02,2.18,(.98,1.98),1.02); bell(NW,(ND[0]+ND[1])/2,2.33)
for i in (0,1): door(EW,ED1[0]+.02+.88*i,ED1[0]+.90+.88*i,2.33,(.40,2.08),1.05,sp=V(WOOD,base=.034)); 
bell(EW,3.0,2.48); door(EW,ED3[0]+.02,ED3[1]-.02,2.08,(1.32,1.86),1.04,sp=V(FRONT,base=.030)); bell(EW,10.46,2.24)
# the neon in the front door's glass, seen from behind (booth6 1)
R.tag='lamp'; NEON=BULB(5.,(1.,.16,.07)); u0=2.48
def neon(pts,x=5.0): R.tube(np.array([(x,y,z) for z,y in pts]),.0065,NEON,n=8)
oz=lambda c,y,w,h:[(c+w*np.cos(a),y+h*np.sin(a)) for a in np.linspace(.3,2*pi+.1,30)]
Z_=-3.43
neon(oz(Z_-.25,1.72,.055,.085)); neon([(Z_-.155,1.63),(Z_-.155,1.80),(Z_-.09,1.80),(Z_-.065,1.76),(Z_-.09,1.72),(Z_-.155,1.72)][::1]); neon([(Z_+.02,1.63),(Z_-.05,1.63),(Z_-.05,1.80),(Z_+.02,1.80)]); neon([(Z_-.05,1.72),(Z_+.01,1.72)]); neon([(Z_+.06,1.63),(Z_+.06,1.80),(Z_+.15,1.63),(Z_+.15,1.80)]); R.box((5.012,1.715,Z_-.045),(.012,.30,.52),DARK,r=.004); lamp(4.90,1.72,Z_-.05,1.6,(1.,.12,.05),.05)
# a porthole in each of the alcove's two leaves; they stand open against the jambs as he painted them (2, 9)
R.tag='wood'
for s,z_,aj in ((1,2.56,1.15),(-1,3.84,-.95)):
    B=len(R.L); w=.60; sp=V(FRONT,base=.032); R.box((s*w/2,1.20,0),(w,1.72,.036),sp,r=.006,n=4); [R.lathe([(.098,.006),(.112,.012),(.122,.006),(.124,0)],(s*w*.52,1.62,q*.018),BRASS,n=36,axis='z') if q>0 else R.lathe([(.124,0),(.122,-.006),(.112,-.012),(.098,-.006)],(s*w*.52,1.62,-.018),BRASS,n=36,axis='z') for q in (1,-1)]; R.lathe([(0,.0195),(.099,.0195)],(s*w*.52,1.62,0),S('plain',.06,(1.3,.95,.6),res=200,gloss=10.,dull=.05,weave=0),n=30,axis='z'); R.lathe([(.099,-.0195),(0,-.0195)],(s*w*.52,1.62,0),S('plain',.06,(1.3,.95,.6),res=200,gloss=10.,dull=.05,weave=0),n=30,axis='z'); [R.box((s*w*.5,y,q*.0188),(w-.05,.20,.002),V(STEEL,base=.10),r=.0008) for y in (.46,) for q in (1,-1)]; [R.box((s*.02,y,0),(.05,.10,.05),BRASS,r=.006) for y in (.55,1.85)]
    turn(R,B,(-pi/2 if s>0 else -pi/2)+aj*(1 if s>0 else 1),(5.03,0,z_))
# ---- what lies through the doors: the back hall north, the kitchen's alcove east with its steel shelves, a passage behind the back door, the deck outside the front
R.tag='rooms'; hall=((-2.55,-8.4),(4.0,-8.4)); walls(hall,0.,6.55,0.,2.9,PLAS); walls(((-2.55,-6.1),(-2.55,-8.4)),0,2.3,0,2.9,PLAS); walls(((4.,-8.4),(4.,-6.1)),0,2.3,0,2.9,PLAS); R.flat((-2.55,2.9,-6.1),(6.55,0,0),(0,0,-2.3),V(CEIL,base=.09)); walls(((4.,-6.16),(-2.55,-6.16)),0.,6.55,0.,2.9,PLAS,((4.60,6.45,0.,2.35),))
for i in range(11):
    for j in range(4): R.box((-2.25+.6*i,-.010,-6.4-.6*j+.0),(.596,.02,.596),v_(LIGHT if (i+j)%2 else BLACK,.1),r=.002,sides='Y')
bx(R,hall,1.95,1.12,1.6,.05,.42,.21,STEEL,r=.006,n=3); [bx(R,hall,u,.55,.05,1.1,.05,.36,CHROME,r=.006) for u in (1.2,2.7)]; [bx(R,hall,1.95,y,1.5,.03,.32,.16,STEEL,r=.004,n=3) for y in (1.62,2.05)]; [dishes(-2.55+1.35+.28*i,y+.015,-8.22,.12,rn.integers(6,16)) for i in range(5) for y in (1.62,)]; [pot(-2.55+1.4+.36*i,2.065,-8.22,.10+.02*(i%2),.14+.03*(i%3),lid=i%2==0) for i in range(4)]
bx(R,hall,1.95,2.62,.60,.05,.16,.10,WHIT,r=.01); rect(hall,1.70,2.20,2.585,2.60,BULB(3.,(1.,.86,.62)),off=.19); lamp(-.6,2.45,-7.9,26.,(1.,.80,.52),.12)
bx(R,NW,7.42,.98,1.84,.055,.05,-.05,CHROME,r=.012,n=4)                       # the rail across the way to it
al=((8.3,.95),(8.3,3.92)); walls(al,0,2.97,0,2.9,V(PLAS,tint=np.array([.95,1.,.95],'f'))); walls(((5.05,.95),(8.3,.95)),0,3.25,0,2.9,V(PLAS,tint=np.array([.95,1.,.95],'f'))); walls(((8.3,3.92),(5.05,3.92)),0,3.25,0,2.9,PLAS); walls(((5.10,3.92),(5.10,.95)),0.,2.97,0.,2.9,PLAS,((.02,1.42,0.,2.20),)); R.flat((5.05,2.9,3.92),(3.25,0,0),(0,0,-2.97),WHIT if 0 else V(CEIL,base=.16))
for i in range(6):
    for j in range(5): R.box((5.32+.6*i,-.010,1.26+.6*j),(.596,.02,.596),v_(LIGHT if (i+j)%2 else BLACK,.1),r=.002,sides='Y')
for x0,x1 in ((6.0,8.2),):                                             # racks of steel wire along its far side, and what the day needs on them
    for x in (x0,(x0+x1)/2,x1): [R.tube([(x,0,z),(x,2.0,z)],.013,CHROME,n=9) for z in (1.02,1.44)]
    for y in (.30,.82,1.30,1.78):
        [B3((x0,y,z),(x1,y,z),.006,CHROME,6) for z in np.linspace(1.02,1.44,8)]; [B3((x,y-.004,1.02),(x,y-.004,1.44),.005,CHROME,6) for x in np.arange(x0,x1+.01,.275)]
        x=x0+.14
        while x<x1-.12:
            k=rn.random(); w=rn.uniform(.16,.34)
            if k<.34: pot(x+w/2,y+.006,1.23,w*.42,rn.uniform(.12,.26),lid=rn.random()<.7)
            elif k<.55: dishes(x+w/2,y+.006,1.23,min(.13,w*.45),int(rn.integers(8,22)))
            elif k<.8: T.carton(R,(x+w/2,1.23),(w-.02,rn.uniform(.16,.30),.30),yaw=rn.normal(0,.05),y=y+.006)
            else: [LV.tin(R,(x+w*(q+.5)/2,y+.006,1.23),r=.055,h=.16,tint=tuple(rn.uniform(.5,1.4,3)),b=.10) for q in range(2)]
            x+=w+.02
bx(R,al,1.5,2.84,1.25,.05,.15,.9,WHIT,r=.01); rect(al,1.0,2.0,2.79,2.80,WHIT,off=.9); R.box((7.1,2.80,2.4),(1.2,.03,.05),BULB(5.,(.95,1.,.86)),r=.012); lamp(7.1,2.72,2.4,60.,(1.,.90,.68),.25)
R.box((8.0,.45,3.2),(.55,.9,1.2),STEEL,r=.01,n=3); R.box((8.0,.92,3.2),(.60,.04,1.25),STEEL,r=.008,n=4); pot(7.95,.94,2.95,.17,.28); T.stack(R,(7.9,.94,3.45),3)
pa=((7.4,3.98),(7.4,5.42)); walls(pa,0,1.44,0,2.7,PLAS); walls(((5.05,3.98),(7.4,3.98)),0,2.35,0,2.7,PLAS); walls(((7.4,5.42),(5.05,5.42)),0,2.35,0,2.7,PLAS); R.flat((5.05,2.7,5.42),(2.35,0,0),(0,0,-1.44),V(CEIL,base=.09)); lamp(6.3,2.35,4.7,9.,(1.,.74,.44),.08); R.lathe([(0,2.38),(.05,2.40),(.07,2.46),(.05,2.52),(.03,2.56)][::-1],(6.3,0,4.7),BULB(2.4,(1.,.78,.5)),n=18)
for i in range(4):
    for j in range(3): R.box((5.32+.6*i,-.010,4.26+.6*j-.0),(.596,.02,.596),v_(BLACK,.14),r=.002,sides='Y')
LV.packed(R,(7.05,4.35),(.5,.4,.45),yaw=.1); LV.packed(R,(7.02,4.35),(.42,.3,.4),yaw=-.1,y=.40,kind=2); R.box((6.9,.5,5.1),(.5,1.,.45),V(STEEL,base=.06),r=.01)
# the deck along the east and the north: boards, a white rail, a lamp on a post; the river city itself lies beyond it in the game
DK=S('n_board',.055,(.8,1.,1.35),res=420,gloss=2.,dull=.3,weave=1); RL=S('p_white',.34,(1.02,1.,.94),res=320,gloss=.8,dull=.4,weave=1) if os.path.exists(BUNG+'/tex/p_white.png') else WHIT
for i in range(14): R.box((5.25+.16*i,-.06,-3.4),(.155,.05,5.2),v_(DK,.16),r=.004,n=4)
for i in range(13): R.box((-6.2,-.06,-6.28-.16*i),(4.2,.05,.155),v_(V(DK,rot=1),.16),r=.004,n=4)
for p,q in (((7.42,-6.0),(7.42,-.85)),((-8.3,-8.30),(-4.1,-8.30))):
    p,q=np.array(p),np.array(q); L=np.linalg.norm(q-p); e=(q-p)/L; ax=abs(e[0])>.5
    for y,t in ((1.02,.07),(.14,.05)): c=(p+q)/2; R.box((c[0],y,c[1]),(L if ax else .09,t,.09 if ax else L),RL,r=.010,n=6)
    for i in range(int(L/.13)+1): c=p+e*.13*i; R.lathe([(.012,.98),(.022,.80),(.014,.66),(.024,.50),(.014,.34),(.022,.18)],(c[0],0,c[1]),RL,n=10)
R.lathe([(.05,2.5),(.035,2.45),(.035,.3),(.07,.2),(.08,0)],(7.25,-.03,-1.2),IRON,n=16); R.lathe([(0,2.86),(.05,2.84),(.11,2.72),(.10,2.54),(.05,2.5)],(7.25,0,-1.2),BULB(3.,(1.,.72,.40)),n=20); lamp(7.0,2.6,-1.5,40.,(1.,.66,.34),.1); lamp(-5.2,2.5,-7.4,16.,(1.,.66,.34),.1)
# ---- pictures: every boat another one
R.tag='pics'
def old(a,u,v,r): return a@np.array([.32,.55,.13],'f')*1.0 if 0 else (a*.35+.65*(a@np.array([.32,.55,.13],'f'))[...,None]*np.array([1.14,.99,.76]))
def framed(W_,u,y,w,h,what,fit=(0,0,1,1),base=.42,off=.012,lit=False,mat=0.):
    E_,N_=E3(W_); o=pt(W_,u-w/2,y+h/2,off+.010); k=.032; pr=J.arc((0,0),(.001,.016),(.008,.024),(.018,.024),(.026,.014),(.034,.008)); J.ring(R,o-E_*k+np.array([0,k,0])-N_*.010,E_*(w+2*k),(0,-(h+2*k),0),N_,pr,WOOD); R.flat(o,E_*w,(0,-h,0),V(PAPER,base=.30)) if mat else None
    R.flat(o+E_*mat-np.array([0,mat,0])+N_*.0012*(mat>0),E_*(w-2*mat),(0,-(h-2*mat),0),S(what,base,fn=old,res=700,gloss=4.,dull=.10,crop=fit,fit=True,weave=5))
    if lit:
        c=pt(W_,u,y+h/2+.10,off+.11); R.tube([pt(W_,u,y+h/2+.05,off),pt(W_,u,y+h/2+.13,off+.03),c],.006,BRASS,n=8); a,b=c-E_*.17,c+E_*.17; R.tube([a,b],.018,BRASS,n=14); R.tube([c-E_*.15+np.array([0,-.012,0]),c+E_*.15+np.array([0,-.012,0])],.011,BULB(5.,(1.,.76,.42)),n=8); q=c+np.array([0,-.05,0]); lamp(*q,3.2,(1.,.70,.36),.02)
def shot_of_her():
    """the boat herself, photographed: Andy's own painting of her with her wheel, as an old brown print; the one by booth one hangs close to the camera and has to be sharp"""
    f=BUNG+'/tex/f_boat_own.png'; src=os.environ.get('RIVER',WORK+'/../river/in')+'/v001.png'
    if os.path.exists(f) or not os.path.exists(src): return f
    i=cv2.imread(src).astype('f')/255; i=i[40:1052,486:2048]; g=(i@np.array([.10,.62,.28],'f')); bl=cv2.GaussianBlur(g,(0,0),60); g=np.clip(g+.25*(g-cv2.GaussianBlur(g,(0,0),2.2)),0,1); g=np.clip(g**.62*1.05*(.75+.25*.22/np.maximum(bl,.10)),0,1); h,w=g.shape; r=np.random.default_rng(3)
    y,x=np.mgrid[0:h,0:w]; v=1-.35*np.clip(np.hypot((x/w-.5)*1.15,(y/h-.5)*1.15)-.35,0,1); g=.055+.80*g*v+.020*cv2.GaussianBlur(r.normal(0,1,(h,w)).astype('f'),(0,0),.8)*2; cv2.imwrite(f,np.clip(g[...,None]*np.array([.86,.97,1.0])*255,0,255).astype('u1')); return f
framed(WW,U_(2.21),1.56,1.02,.66,shot_of_her(),(.0,.0,1.,1.),.62,.040); framed(WW,U_(2.21),2.58,1.06,.70,'f_boat5',(.02,.04,.98,.97),.44,.040); framed(WW,U_(3.72),1.56,1.02,.66,BUNG+'/tex/boat.png',(.03,.06,.97,.94),.40,.040); framed(WW,U_(3.72),2.58,1.06,.70,'f_boat4',(.02,.02,.96,.96),.44,.040); framed(WW,U_(5.58),2.55,.92,.72,'n_ship',(.18,.06,.86,.94),.44,.040) if 0 else None
framed(NW,4.95,1.68,1.10,.64,'f_boat3',(.055,.12,.945,.92),.50,.006,True,.05); framed(NW,9.55,1.68,1.10,.56,'f_boat9',(.02,.10,.95,.96),.50,.006,True,.04); framed(NW,12.1,1.68,.92,.62,'f_boat10',(.03,.10,.95,.97),.50,.006,True,.04)
framed(EW,6.35,1.76,1.36,.92,'f_boat1',(.035,.05,.965,.94),.44,.006)
for u,y,w,h,q in ((.52,2.0,.44,.34,(.0,.0,1.,.5)),(1.20,2.02,.40,.32,(.0,.35,1.,.9)),(.85,1.52,.36,.46,(.15,.05,.85,.95))): framed(EW,u,y,w,h,'n_ship',q,.40,.006) if u>.8 and h>.4 else None
# the clock on its one bent nail (booth six 5, closing 2): 3:47, or :48
R.tag='small'; CL=np.array([4.93,2.685,3.24]); B=len(R.L); R.lathe([(.395,.030),(.405,.046),(.425,.056),(.445,.048),(.452,.028),(.450,0)],(0,0,0),V(CHROME,base=.16,dull=.3),n=72,axis='z'); R.lathe([(0,.026),(.398,.026)],(0,0,0),S('plain',.40,(1.06,.98,.78),res=520,fn=lambda a,u,v,r:a*(1-.25*np.linspace(0,1,a.shape[0])[:,None,None]**3),weave=5),n=60,axis='z')
for i in range(60): a=i*pi/30; r_=.366; l=.030 if i%5==0 else .012; c,s=np.sin(a),np.cos(a); R.box(((r_-l/2)*c,(r_-l/2)*s,.0272),(.008 if i%5==0 else .003,l,.0008),DARK,r=.0002,tilt=(0,-a),sides='Z')
def numeral(t,x,y,h):
    w=h*1.25; 
    def ink(a,u,v,r): return LV.write(a,u,v,t,(u[-1]/2,v[-1]/2),h*.80,f='BebasNeue-Regular.ttf',ink=(.02,.018,.015),r=r)
    R.flat((x-w/2,y+h/2,.0270),(w,0,0),(0,-h,0),S('plain',.40,(1.06,.98,.78),res=1500,fn=ink,weave=5))
for i in range(1,13): a=i*pi/6; numeral(str(i),.300*np.sin(a),.300*np.cos(a),.078)
for a,l,w,sp,z in (((3+47/60)*pi/6,.20,.016,DARK,.031),(47*pi/30,.31,.011,DARK,.034)): d=np.array([np.sin(a),np.cos(a),0]); beam(R,tuple(-d*.06+[0,0,z]),tuple(d*l+[0,0,z]),.002,w,sp,r=.0006,up=(0,0,1))
a=.9; d=np.array([np.sin(a),np.cos(a),0]); beam(R,tuple(-d*.09+[0,0,.037]),tuple(d*.32+[0,0,.037]),.0015,.004,S('plain',.10,(1.6,.3,.2),res=300,weave=0),r=.0004,up=(0,0,1)); R.lathe([(0,.042),(.012,.041),(.014,.030)],(0,0,0),BRASS,n=18,axis='z'); [turn(R,B,0,(0,0,0))]
for q in R.L[B:]: c,s=np.cos(.045),np.sin(.045); P=q['P']; q['P']=np.stack([P[...,0]*c-P[...,1]*s,P[...,0]*s+P[...,1]*c,P[...,2]],-1)

for q in R.L[B:]: q['P']=q['P']*[.80,.80,1.]
turn(R,B,-pi/2,tuple(CL)); R.tube([(4.95,3.045,3.23),(4.90,3.05,3.23),(4.885,3.035,3.235)],.005,IRON,n=7)
# coat hooks and the coat nobody came back for (3, 4, 9); the red card, the switch box and its pipe
bx(R,EW,8.03,1.66,.62,.085,.022,.006,WOODX,r=.006,n=3)
for u in (7.80,8.03,8.26): R.tube([pt(EW,u,1.655,.015),pt(EW,u,1.635,.055),pt(EW,u,1.66,.085),pt(EW,u,1.69,.088)],[.006,.0055,.005,.007],BRASS,n=8)
n,m=34,46; t=np.linspace(0,1,n); P=np.zeros((n,m,3))
for i,k in enumerate(t):
    wd=.055+.15*min(1,k*3.2)**.7+.05*k; dp=.050+.045*min(1,k*2.5)
    for j in range(m): a=2*pi*j/(m-1); f=1+.16*np.sin(a*7+k*1.3)*min(1,k*2)+.06*np.sin(a*13+2*k); P[i,j]=pt(EW,8.03+wd*f*np.cos(a),1.64-1.00*k-.02*np.sin(a*3)*k,.070+dp*f*np.sin(a)*.9)
COAT=S('plain',.012,(1.,1.,1.06),res=500,gloss=.2,dull=.6,weave=2); put(R,P,COAT,(P-np.stack([np.full((n,m),XE-.07),P[...,1],np.full((n,m),ZN+8.03)],-1)))
for s in (-1,1): R.tube([pt(EW,8.03+s*.10,1.52,.09),pt(EW,8.03+s*.20,1.36,.10),pt(EW,8.03+s*.235,1.10,.10),pt(EW,8.03+s*.215,.84,.11)],[.052,.058,.050,.046],COAT,n=14)
bx(R,EW,10.05,2.40,.19,.11,.016,.006,S('plain',.10,(1.7,.30,.22),res=600,fn=lambda a,u,v,r:LV.write(a,u,v,'EXIT',(u[-1]/2,v[-1]/2),.055,ink=(.55,.48,.36),r=r) if a.shape[1]>40 else a,weave=0),r=.004); R.tube([pt(EW,9.97,HT-.2,.02),pt(EW,9.97,2.50,.02)],.011,V(IRON,base=.05),n=8)
bx(R,EW,11.25,1.55,.12,.19,.07,.035,V(STEEL,base=.05),r=.006); R.tube([pt(EW,11.25,HT-.2,.025),pt(EW,11.25,1.65,.025)],.010,V(IRON,base=.05),n=8); B3(pt(EW,11.32,1.50,.05),pt(EW,11.34,1.60,.055),.006,RUBBER)
# ---- sconces with their little shades, the fans, the lamps over the counter and over every booth
R.tag='lamp'
def sconce(W_,u,y,w=9.):
    E_,N_=E3(W_); p=lambda a,b,c:pt(W_,u+a,y+b,c); R.lathe([(0,.020),(.020,.018),(.040,.008),(.044,0)],(0,0,0),BRASS,n=20,axis='z'); q=R.L[-1]; _,_,_,yaw,_=fr(*W_); turn(R,len(R.L)-1,yaw,tuple(p(0,-.10,0)))
    R.tube([p(0,-.10,.01),p(0,-.17,.05),p(0,-.16,.10),p(0,-.08,.11),p(0,-.02,.11)],[.010,.009,.008,.009,.012],BRASS,n=10); R.tube([p(0,-.10,.012),p(0,-.22,.016),p(0,-.245,.03)],[.010,.007,.010],BRASS,n=8); c=p(0,0,.11); T.shade(R,tuple(c*[1,0,1]),y+.15,y+.01,.040,.072,power=.9,n=26); R.lathe([(0,.215),(.006,.210),(.010,.19),(.006,.175),(.022,.16),(.034,.15)],tuple(c),BRASS,n=14); lamp(c[0]+N_[0]*.03,y+.06,c[2]+N_[2]*.03,w,(1.,.62,.28),.04)
for z in (1.43,-.035,-1.565,-3.075,-4.325): sconce(WW,U_(z),1.74,5.)
sconce(EW,7.35,1.80,10.); sconce(EW,4.30,1.80,8.); sconce(NW,1.25,1.80,8.); sconce(SX,.95,2.05,9.); sconce(NW,11.05,1.85,5.) if 0 else None
def pend(x,y,z,r=.165,w=34.,name=None):
    """a dome of dark brass on its rod, white inside, a round bulb in it"""
    b=len(R.L); SH=V(BRASS,base=.085,dull=.20); pr=[(.014,.235),(.020,.230),(.022,.165),(.034,.155),(.036,.125),(.030,.118),(r*.42,.108),(r*.70,.082),(r*.90,.045),(r*.985,.008),(r*1.03,.002),(r*1.03,-.004)]; R.lathe(pr,(x,y,z),SH,n=44); R.lathe([(r*1.01,-.004)]+[(a*.975,b_-.003) for a,b_ in pr[:5:-1]],(x,y,z),WHIT,n=40); R.lathe([(0,-.048),(.022,-.040),(.034,-.018),(.032,.010),(.018,.040),(.014,.070)][::-1],(x,y,z),BULB(6.,(1.,.74,.40)),n=20); R.tube([(x,y+.23,z),(x,HT,z)],.0075,V(BRASS,base=.10),n=9); R.lathe([(0,HT),(.045,HT-.001),(.050,HT-.014),(.020,HT-.030),(.008,HT-.034)][::-1] if 0 else [(.008,HT-.034),(.020,HT-.030),(.050,HT-.014),(.050,HT-.001)],(x,0,z),V(BRASS,base=.12),n=24); lamp(x,y-.055,z,w,(1.,.62,.28),.035)
    if name: R.leaves.append((name,b,len(R.L),(x,HT,z)))
for i,x in enumerate((1.22,-2.0,-5.22)): pend(x,1.96,3.66,.175,46.,'counter %d'%i)
for i,z in enumerate((-3.75,-2.25,-.75,.75,2.25,3.75)): pend(-7.95,1.52,z,.155,24.,'booth %d'%i)
def fan(x,z,lit=True):
    R.lathe([(.016,HT-.07),(.05,HT-.06),(.075,HT-.02),(.078,HT-.001)],(x,0,z),V(BRASS,base=.10),n=28); R.tube([(x,HT-.07,z),(x,HT-.30,z)],.012,V(BRASS,base=.10),n=10); R.lathe([(.03,-.02+HT-.28),(.09,HT-.32),(.125,HT-.36),(.125,HT-.42),(.09,HT-.46),(.05,HT-.48)],(x,0,z),V(BRASS,base=.085),n=36)
    for k in range(5):
        B=len(R.L); beam(R,(.10,0,0),(.24,.012,0),.006,.030,BRASS,r=.002); R.box((.50,.012,0),(.56,.010,.135),V(WOODX,base=.045),r=.0045,n=4,tilt=(.20,0)); turn(R,B,k*2*pi/5+.35*x,(x,HT-.40,z))
    R.lathe([(.055,HT-.48),(.085,HT-.52),(.088,HT-.58),(.060,HT-.635),(0,HT-.650)],(x,0,z),BULB(2.6,(1.,.76,.44)),n=28); R.tube([(x+.03,HT-.62,z),(x+.03,HT-.86,z)],.0016,BRASS,n=5); lamp(x,HT-.70,z,42.,(1.,.66,.32),.07)
fan(-3.,-.5); fan(3.,-.5)
# the tube over booth six that hums in B flat, and its sick end (booth6 15)
R.box((-7.95,3.215,-3.75),(1.14,.055,.15),V(WHIT,base=.34),r=.008,n=3); [R.box((-7.95+s*.55,3.16,-3.75),(.035,.075,.11),WHIT,r=.006) for s in (-1,1)]; R.tube([(-8.48,3.155,-3.75),(-7.42,3.155,-3.75)],.019,BULB(2.3,(.95,1.,.84)),n=14); lamp(-7.95,3.10,-3.75,10.,(.92,1.,.80),.10); [B3((-7.95+s*.4,3.24,-3.75),(-7.95+s*.4,HT,-3.75),.006,IRON,6) for s in (-1,1)]
R.suns=[]; R.sky=[dict(at=(-9.3,1.7,0.),size=(7.,1.3),face=(1,0,0),e=.035,c=(.50,.62,1.))]; R.world=[.05,.06,.10,.05]
