# bench.py: the steel bench he works at, after the paintings taken over it (0 and 4): the long lamp, the iron arm, the bowl of brass screws, the green drawers, the ship he is mending, and what waits on the shelf below
R.tag='bench'; BT=.94; B0=len(R.L)
n,m=25,9; xs,zs=np.linspace(-1.5,1.5,n),np.linspace(2.5,3.5,m); P=np.array([[[x,BT+.0010*np.sin(x*7+z*3)*np.sin(z*9)*(.02<abs(z-3)<.47),z] for x in xs] for z in zs]); R.add(P,TOP)
for p,q in (((-1.5,3.5),(1.5,3.5)),((1.5,3.5),(1.5,2.5)),((1.5,2.5),(-1.5,2.5)),((-1.5,2.5),(-1.5,3.5))):
    W_=(p,q); L=fr(*W_)[4]; bx(R,W_,L/2,BT-.010,L,.024,.012,-.005,V(RUST,base=.085),r=.005,n=12,rough=.0008); bx(R,W_,L/2,BT-.115,L-.03,.19,.026,-.030,STEELX if 0 else STEEL,r=.005,n=8,rough=.0012); rivets([pt(W_,u,y,-.0165) for u in np.arange(.10,L-.05,.36) for y in (BT-.055,BT-.175)],E3(W_)[1],.009)
for x in (-1.36,1.36):
    for z in (2.62,3.38): R.box((x,.37,z),(.11,.74,.11),STEEL,r=.006,n=4,rough=.001); R.box((x,.010,z),(.19,.02,.19),STEEL,r=.004); rivets([(x+a,.021,z+b) for a in (-.07,.07) for b in (-.07,.07)],(0,1,0),.010)
R.box((0,.19,3.),(2.62,.035,.80),STEEL,r=.005,n=6); [R.box((0,.19,z),(2.62,.07,.03),STEEL,r=.004,n=6) for z in (2.6,3.4)]
def chest_(x,y,z,w,h,d,sp,yaw=0.,latch=True,hnd=True):
    """a steel case: a lid with a lip, two catches, a handle on the front, riveted corners"""
    B=len(R.L); R.box((0,h*.42,0),(w,h*.84,d),sp,r=.006,n=3,sides='xXzZ'); R.box((0,h*.92,0),(w+.008,h*.17,d+.008),sp,r=.006,n=3); rivets([(s*(w/2-.014),h*t,d/2+.0005) for s in (-1,1) for t in (.07,.30,.55,.74)],(0,0,1),.0048,sp)
    if latch: [(R.box((s*w*.30,h*.82,d/2+.006),(.026,.050,.007),STEEL,r=.002),R.box((s*w*.30,h*.90,d/2+.009),(.020,.016,.010),STEEL,r=.002)) for s in (-1,1)]
    if hnd: y_=h*.50; R.box((0,y_,d/2+.002),(.10,.050,.004),STEEL,r=.001); R.tube([(-.038,y_+.008,d/2+.004),(-.038,y_+.006,d/2+.020),(-.030,y_-.014,d/2+.024),(.030,y_-.014,d/2+.024),(.038,y_+.006,d/2+.020),(.038,y_+.008,d/2+.004)],.0042,IRON,n=7)
    turn(R,B,yaw,(x,y,z))
CS=[STEEL,GREEN,V(STEEL,base=.060),V(GREEN,tint=np.array([.75,.90,1.0],'f'),base=.024),V(STEEL,base=.030),V(RUST,base=.034),V(OAK,base=.034)]
for s,zz in ((1,3.18),(-1,2.82)):
    for i,x in enumerate((-1.08,-.66,-.22,.22,.68,1.08)): chest_(x,.208,zz,.34+.04*(i%2),.20+.03*((i*3)%4)/3,.30,CS[(i*3+(s>0)*2)%7],yaw=(0 if s>0 else pi)+rn.normal(0,.03))
# the lamp: a long black shade on two jointed arms with their springs, from a cast foot in the middle
R.tag='small'; LX,LZ=0.,2.985; BLK=S('plain',.014,(1.05,1.,.92),res=520,gloss=2.2,dull=.28,fn=LV.cloth,weave=0)
R.lathe([(.022,.075),(.030,.060),(.060,.050),(.092,.036),(.100,.018),(.100,.004),(.094,0)],(LX,BT,LZ),BLK,n=36); B3((LX,BT+.05,LZ),(LX,BT+.50,LZ),.0125,CHROME,14); R.lathe([(.022,.03),(.024,.02),(.024,-.02),(.022,-.03)],(LX,BT+.30,LZ),BLK,n=18); R.lathe([(0,.055),(.020,.05),(.022,.0),(.016,-.03)],(LX,BT+.47,LZ),BLK,n=18)
for s in (-1,1):
    a,b=np.array([LX+s*.045,BT+.055,LZ+.035]),np.array([LX+s*.030,BT+.295,LZ+.012]); B3(a,b,.0052,BLK); t=np.linspace(0,1,150); c=a+(b-a)*(.15+.62*t)[:,None]; u=np.array([s*1.,0,0]); w=np.cross((b-a)/np.linalg.norm(b-a),u); R.tube(c+.0125*(np.cos(t*2*pi*17)[:,None]*u+np.sin(t*2*pi*17)[:,None]*w),.0020,V(CHROME,base=.22),n=5); R.lathe([(0,.012),(.014,.010),(.014,-.010),(0,-.012)],tuple(a),BLK,n=14,axis='x'); R.lathe([(0,.012),(.013,.010),(.013,-.010),(0,-.012)],tuple(b),BLK,n=14,axis='x')
SY=BT+.520; pr=[(-.100,-.050),(-.090,-.012),(-.060,.046),(-.030,.074),(.030,.074),(.060,.046),(.090,-.012),(.100,-.050)]; wide_=lambda y:.235+.05*(.074-y)/.124
for flip,sp in ((1,BLK),(-1,V(WHIT,base=.50))):
    Q=np.array([[[LX+x,SY+y*(1 if flip>0 else .96)-(0 if flip>0 else .0015),LZ+z*(1 if flip>0 else .97)] for z,y in pr[::flip]] for x in np.linspace(-1,1,5)]); Q[...,0]=LX+(Q[...,0]-LX)*wide_(np.array([y for z,y in pr[::flip]]))[None]; put(R,Q,sp,(0,1,0) if flip>0 else (0,-1,0))
for s in (-1,1): put(R,np.array([[[LX+s*wide_(y),SY+y,LZ+z] for z,y in pr[:4]],[[LX+s*wide_(y),SY+y,LZ+z] for z,y in pr[:3:-1]]]),BLK,(s,0,0))
for dz in (-.028,.028): B3((LX-.245,SY-.006,LZ+dz),(LX+.245,SY-.006,LZ+dz),.0125,BULB(5.,(1.,.76,.44)),12)
for x in (-.18,0,.18): R.lights.append(dict(at=(LX+x,SY-.030,LZ),w=15.,c=(1.,.70,.36),r=.035))
# the iron post and its arm
px,pz=-.40,3.40; R.lathe([(.020,.05),(.034,.030),(.046,.012),(.048,.002),(.044,0)],(px,BT,pz),STEEL,n=24); B3((px,BT+.02,pz),(px,BT+.385,pz),.0165,STEEL,16); R.lathe([(0,.028),(.016,.026),(.021,.016),(.021,-.030),(.017,-.034)],(px,BT+.385,pz),STEEL,n=18); B3((px-.03,BT+.375,pz),(px+.44,BT+.385,pz-.01),.0115,STEEL,14)
for x in (-.03,.20,.44): R.tube([(px+x,BT+.375+.01*(x+.03)/.47,pz-.01*x),(px+x+.030,BT+.376+.01*(x+.03)/.47,pz-.01*x)],.0165,STEEL,n=14)
R.lathe([(0,.014),(.014,.012),(.016,0),(.014,-.012),(0,-.014)],(px+.44,BT+.385,pz+.012),BRASS,n=16,axis='z')
# the brass bowl of screws
bx0,bz0=.02,3.35; R.lathe([(.082,.052),(.088,.055),(.091,.052),(.089,.044),(.070,.012),(.050,.003),(0,.002)],(bx0,BT,bz0),BRASS,n=44); R.lathe([(0,.008),(.052,.009),(.070,.020),(.082,.050)],(bx0,BT,bz0),V(BRASS,base=.22),n=40)
def screws(x,y,z,r,n,h,sp=BRASS):
    for i in range(n):
        a=rn.uniform(0,2*pi); q=r*np.sqrt(rn.random()); l=rn.uniform(.010,.019); p=np.array([x+q*np.cos(a),y+h*(1-(q/r)**2)+rn.uniform(0,.004),z+q*np.sin(a)]); w=rn.normal(0,1,3); w[1]*=.45; w/=np.linalg.norm(w); R.tube([p,p+w*l],[.0015,.0011],v_(sp,.2),n=5); R.tube([p-w*.0016,p-w*.0004,p+w*.0006],[.0006,.0030,.0016],v_(sp,.2),n=7)
screws(bx0,BT+.028,bz0,.074,150,.030)
# the green drawers: eight, each with its card and its cup pull; and a tray of odds on top
gx0,gx1,gz0,gz1,gh=.37,.83,2.99,3.41,.33; gc=((gx0+gx1)/2,(gz0+gz1)/2); R.box((gc[0],BT+gh/2,gc[1]),(gx1-gx0,gh,gz1-gz0),GREEN,r=.006,n=5); R.box((gc[0],BT+gh+.004,gc[1]),(gx1-gx0+.012,.012,gz1-gz0+.012),GREEN,r=.005,n=5)
def label(a,u,v,r):
    for i in range(3): y=v[-1]*(.28+.24*i); a[np.abs(v-y)<.0005,int(len(u)*.12):int(len(u)*r.uniform(.55,.9))]*=.3
    return a
for s in (1,-1):                                            # a back with drawers too: he sits on either side of it
    zf=gz1+.0005 if s>0 else gz0-.0005
    b0_=len(R.L)
    for i in range(2):
        for j in range(4):
            x,y=gc[0]+(i-.5)*.215,BT+.045+.076*j; W_=((x-s*.1,zf),(x+s*.1,zf))
            bx(R,W_,.1,y,.200,.066,.012,.006,GREEN,r=.004,n=3); bx(R,W_,.1,y+.006,.078,.034,.003,.0135,BRASS,r=.001); R.flat(pt(W_,.1-.034,y+.020,.0155),E3(W_)[0]*.068,(0,-.019,0),V(PAPER,fn=label,res=1500)); a=np.linspace(0,pi,9); R.tube(np.array([pt(W_,.1-.026*np.cos(t),y-.010-.010*np.sin(t),.014+.012*np.sin(t)) for t in a]),.0034,BRASS,n=8)
    if s<0: [q.update(P=q['P']+np.array([0,0,.042])) for q in R.L[b0_:]]      # on this side the old machine's own back is screwed on over them (stage set: "bbs")
def tray(x,y,z,w,d,h,sp,yaw=0.,cells=(3,2),fill=0):
    B=len(R.L); t=.005; R.box((0,.003,0),(w,.006,d),sp,r=.001); [R.box((s*(w/2-t/2),h/2,0),(t,h,d),sp,r=.0015) for s in (-1,1)]; [R.box((0,h/2,s*(d/2-t/2)),(w-2*t,h,t),sp,r=.0015) for s in (-1,1)]; [R.box((-w/2+w*i/cells[0],h*.42,0),(.003,h*.8,d-2*t),sp,r=.001) for i in range(1,cells[0])]; [R.box((0,h*.42,-d/2+d*i/cells[1]),(w-2*t,h*.8,.003),sp,r=.001) for i in range(1,cells[1])]; turn(R,B,yaw,(x,y,z))
    for i in range(cells[0]):
        for j in range(cells[1]):
            c,s=np.cos(yaw),np.sin(yaw); a,b=-w/2+w*(i+.5)/cells[0],-d/2+d*(j+.5)/cells[1]; X,Z_=x+a*c+b*s,z-a*s+b*c; k=(i*2+j+fill)%4
            if k==0: screws(X,y+.008,Z_,min(w/cells[0],d/cells[1])*.36,14,.006)
            elif k==1: screws(X,y+.008,Z_,min(w/cells[0],d/cells[1])*.36,12,.006,V(CHROME,base=.22))
            elif k==2: [R.lathe([(.006,.0036),(.0075,.0034),(.0075,.0002),(.006,0)],(X+rn.uniform(-1,1)*w/cells[0]*.3,y+.007+.003*q,Z_+rn.uniform(-1,1)*d/cells[1]*.3),v_(COPPER),n=10) for q in range(6)]
REDT=S('boxred',.055,(1.3,.68,.52),res=900,gloss=1.4,dull=.28,weave=0)
tray(-1.02,BT+.002,2.78,.24,.13,.048,REDT,yaw=.10,cells=(4,1),fill=1); None
CW=V(COPPER,base=.16); RW=S('plain',.10,(1.7,.5,.35),res=500,gloss=3.,dull=.2,weave=0); BW=S('plain',.06,(.4,.8,1.5),res=500,gloss=3.,dull=.2,weave=0)
# what he mends there (102 to 107): a board of green glass on four posts, its copper, and the small parts that stand on it
B=len(R.L); R.box((0,.0110,0),(.150,.0030,.105),S('plain',.035,(.45,1.5,.75),res=900,gloss=3.,dull=.15,weave=0),r=.0006); [R.lathe([(.004,.0095),(.004,0)],(a,0,b),BRASS,n=8) for a in (-.068,.068) for b in (-.046,.046)]; rivets([(a,.01255,b) for a in np.arange(-.063,.064,.0105) for b in (-.036,-.026,.030,.040)],(0,1,0),.0021,CHROME)
for a,b,w_,d_ in ((-.04,-.012,.030,.012),(.045,.008,.040,.014)): R.box((a,.0155,b),(w_,.006,d_),BLK,r=.0008); [R.tube([(a-w_/2+.003+.0045*i,.016,b+q*d_/2),(a-w_/2+.003+.0045*i,.0125,b+q*(d_/2+.003))],.0006,CHROME,n=5) for i in range(int(w_/.0045)) for q in (-1,1)]
for a,b,h_,sp in ((-.055,.018,.022,COPPER),(-.036,.020,.016,BW),(.000,-.016,.018,REDT),(.058,-.014,.024,COPPER)): R.lathe([(0,.0125+h_),(.0048,.0120+h_),(.0052,.0110+h_),(.0052,.0125)],(a,0,b),sp,n=14)
for i in range(6): a=-.018+.009*i; B3((a,.0160,.006),(a,.0160,.018),.0019,[OAK,REDT,BRASS][i%3],8); R.tube([(a,.0125,.003),(a,.0158,.004),(a,.0158,.020),(a,.0125,.021)],.0005,CHROME,n=5)
turn(R,B,.08,(.315,BT,2.70)); P=np.array([(.36,.958,2.66),(.42,.965,2.62),(.50,.955,2.60),(.52,.90,2.49),(.50,.60,2.44)]); R.tube(P,.0022,RW,n=7) if 0 else None
# the log book, hanging a hand over the edge, and its pages
def ruled(a,u,v,r): return LV.write(a,u,v,'RIVER  TABLE  No. 9',(u[-1]*.5,.020),.011,f='BebasNeue-Regular.ttf',ink=(.06,.05,.05),r=r) if 0 else a
B=len(R.L); R.box((0,.004,0),(.42,.006,.30),V(HIDE,base=.02),r=.002); R.box((0,.0165,0),(.405,.018,.288),V(PAPER,fn=T.pages,base=.5),r=.002,sides='xXzZ'); R.flat((-.2025,.0262,-.144),(.405,0,0),(0,0,.288),S('w_plan',.9,res=900,weave=5)); turn(R,B,.05,(.62,BT+.001,3.555-.07)); 
# on the right: a tin meter, spools of wire, a little lathe; on the left: the spanners, the cage of brass, tins, pens, the loupe stand
def spool(x,z,r,h,wire,y=BT,lie=False):
    R.lathe([(0,h),(r*.35,h),(r*.35,h-.004),(r,h),(r*1.01,h-.004),(r,h-.007),(r*.55,h-.008)],(x,y,z),IRON,n=26); R.lathe([(r*.78,h-.008),(r*.80,h*.7),(r*.79,h*.4),(r*.78,.008)],(x,y,z),V(wire,fn=lambda a,u,v,q:a*(1+.45*np.sin(v*2*pi/.0022+u[None].T[0][:1]*0))[:,None,None]),n=26); R.lathe([(r*.55,.008),(r,.007),(r*1.01,.004),(r,0)],(x,y,z),IRON,n=26)
spool(1.31,3.16,.036,.070,BW); spool(1.41,3.13,.042,.062,V(CHROME,base=.2)); spool(1.39,3.26,.050,.040,RW); spool(-.16,2.72,.026,.046,CW); spool(1.28,3.27,.030,.09,CW)
chest_(1.06,BT,3.20,.24,.060,.20,STEEL,yaw=-.06,latch=False,hnd=False); [R.lathe([(0,.012),(.010,.011),(.011,0)],(1.0+.05*i,BT+.060,3.23),[BRASS,IRON,RW][i%3],n=14) for i in range(3)]; B3((1.01,BT+.068,3.15),(1.13,BT+.070,3.14),.006,IRON)
B=len(R.L); R.box((0,.012,0),(.19,.024,.12),GREEN,r=.005); R.box((-.05,.05,0),(.05,.055,.06),GREEN,r=.006); R.box((.065,.042,0),(.03,.04,.05),GREEN,r=.006); B3((-.025,.062,0),(.055,.062,0),.005,CHROME); R.lathe([(0,.012),(.024,.010),(.026,0),(.024,-.010),(0,-.012)],(-.085,.055,0),CHROME,n=22,axis='x'); R.lathe([(.022,.003),(.026,.002),(.026,-.002),(.022,-.003)],(.09,.045,0),CHROME,n=20,axis='x'); turn(R,B,.18,(1.30,BT+.001,3.02))
def spanner(x,z,l,yaw,y=BT):
    B=len(R.L); R.box((0,.004,0),(l,.0065,l*.085),CHROME if rn.random()<.5 else STEEL,r=.0025)
    for s in (-1,1): a=np.linspace(.55,2*pi-.55,13); o,i_=l*.10,l*.050; Q=np.array([[[s*(l/2+o*.55)-s*o*np.cos(t)*-1,.009,o*np.sin(t)] for t in a],[[s*(l/2+o*.55)+s*i_*np.cos(t),.009,i_*np.sin(t)] for t in a]]); put(R,Q,STEEL,(0,1,0)); S_=Q[0]; put(R,np.stack([S_,S_-[0,.008,0]]),STEEL,(S_-S_.mean(0))[None].repeat(2,0))
    turn(R,B,yaw,(x,y,z))
spanner(-1.16,3.25,.20,.45); spanner(-1.05,3.33,.15,.10); spanner(-1.22,3.13,.13,-.5); spanner(-.24,3.30,.10,1.1)
B=len(R.L)
for i in range(5):
    for s in (-1,1): B3((-.06+.03*i,0,s*.045),(-.06+.03*i,.062,s*.045),.0022,BRASS,6)
for y in (.004,.032,.060):
    for s in (-1,1): B3((-.063,y,s*.045),(.063,y,s*.045),.0022,BRASS,6); B3((s*.060,y,-.045),(s*.060,y,.045),.0022,BRASS,6)
for i in range(4): R.lathe([(0,.010),(.011,.008),(.011,-.008),(0,-.010)],(-.036+.024*i,.030,0),v_(BRASS),n=12,axis='z')
turn(R,B,-.2,(-.80,BT,3.16))
for x,z,r,h,ti,sa in ((-.68,2.94,.045,.085,(.75,1.,.95),'flux'),(-.57,2.86,.040,.110,(1.5,.62,.42),'No. 4'),(-.60,2.72,.050,.120,(.9,1.,.72),'pitch')): LV.tin(R,(x,BT,z),r=r,h=h,tint=ti,b=.045,say=sa)
# a small vice with a plate in its jaws, a case of files left open, pliers, a drawing held down by a square of steel
B=len(R.L); R.box((0,.012,0),(.15,.024,.11),STEEL,r=.004); R.box((-.035,.052,0),(.030,.060,.10),STEEL,r=.004); R.box((.022,.052,0),(.026,.060,.10),STEEL,r=.004); R.box((-.006,.080,0),(.006,.085,.075),V(BRASS,base=.16),r=.001); B3((.03,.048,0),(.125,.048,0),.008,CHROME,12); B3((.118,.048,-.05),(.118,.048,.05),.0045,CHROME,8); rivets([(x_,.0245,z_) for x_ in (-.062,.062) for z_ in (-.042,.042)],(0,1,0),.006); turn(R,B,.35,(-.43,BT,3.24))
B=len(R.L); R.flat((-.15,.0012,-.11),(.30,0,0),(0,0,.22),S('w_plan',.42,res=900,weave=5)); R.box((.08,.007,.05),(.06,.012,.05),STEEL,r=.002); R.box((-.11,.006,-.07),(.05,.009,.03),BRASS,r=.002); turn(R,B,.22,(.30,BT,3.22))
for s_ in (-1,1): R.tube([(.06+s_*.004,BT+.007,3.12),(.085+s_*.016,BT+.007,3.17),(.10+s_*.020,BT+.006,3.235),(.115+s_*.014,BT+.006,3.285)],[.0055,.0060,.0068,.0060],REDT,n=8); R.tube([(.06+s_*.004,BT+.007,3.12),(.045+s_*.003,BT+.007,3.075)],[.007,.003],STEEL,n=8)
R.lathe([(0,.013),(.010,.012),(.010,.001),(0,0)],(.06,BT,3.12),STEEL,n=14)
for i in range(11): a=rn.uniform(0,6.28); x,z=-.47+.022*np.cos(a),2.70+.022*np.sin(a); B3((x,BT+.02,z),(x+.03*np.cos(a),BT+rn.uniform(.14,.20),z+.03*np.sin(a)),.0038,[OAK,BRASS,REDT,IRON,BW][i%5],7)
R.lathe([(.034,.11),(.037,.112),(.038,.108),(.036,.004),(.030,0)],(-.47,BT,2.70),V(CHROME,base=.18),n=26); R.lathe([(.030,.006),(.033,.110)],(-.47,BT,2.70),DARK,n=24)
R.box((-.27,BT+.030,2.96),(.17,.060,.13),STEEL,r=.005,n=2); B3((-.27,BT+.06,2.96),(-.27,BT+.30,2.96),.0095,CHROME,12); R.box((-.27,BT+.305,2.96),(.15,.022,.11),RUST,r=.004); R.box((-.27,BT+.327,2.96),(.10,.030,.075),STEEL,r=.004); rivets([(-.27+a,BT+.0605,2.96+b) for a in (-.07,.07) for b in (-.05,.05)],(0,1,0),.006)
B3((-.345,BT+.008,3.34),(-.245,BT+.010,3.24),.0055,BLK,9); chest_(-1.25,BT,2.78,.22,.10,.17,STEEL,yaw=.12); LV.coil(R,(-1.26,BT,3.02),r=.075,n=5,th=.0036,tint=(1.3,.5,.4),b=.03); LV.coil(R,(.22,BT,2.95),r=.05,n=4,th=.0030,b=.02)
LV.mug(R,(-.93,BT,2.98),tint=(.75,1.0,.9),b=.16,yaw=2.2); R.box((-.05,BT+.018,2.62),(.20,.036,.11),STEEL,r=.004); [R.lathe([(0,.010),(.006,.009),(.007,0)],(-.12+.022*i,BT+.036,2.64),V(WHIT,base=.4),n=10) for i in range(7)]
# ---- the ship on her stocks at the far end of the bench (4): a red hull, rails of wire, a brass funnel and boiler, the engine on her deck
def ship(x,z,yaw,L=.86,y=BT+.055):
    B=len(R.L); t=np.linspace(-1,1,33); hb=.085*np.sqrt(np.clip(1-np.abs(t)**3.2,0,1)); hb[0]=hb[-1]=.002; sh=.018*t**2; RS_=[0.,.35,.7,.92,1.]
    for s in (-1,1):
        G=np.array([[[hb[i]*s*(1-.05*k-.75*k**3),.105+sh[i]-(.105+sh[i])*k+.0*k,t[i]*L/2*(1-.10*k)] for i in range(33)] for k in RS_]); put(R,G[:3],S('boxred',.11,(1.35,.66,.50),res=900,gloss=2.,dull=.24,weave=0),(s,.0,0)); put(R,G[2:],V(GREEN,base=.03,tint=np.array([.7,.9,1.1],'f')),(s,-.4,0)); R.tube(G[0]+[0,.002,0],.0030,BRASS,n=6); R.tube(G[1]+[s*.001,0,0],.0016,BRASS,n=5)
        for q in range(1,16): i=2*q; p=G[0][i]; B3(p*[.95,1,1],p*[.95,1,1]+[0,.042,0],.0012,BRASS,5)
        for h in (.022,.042): R.tube(G[0][1:-1]*[.95,1,1]+[0,h,0],.0011,BRASS,n=5)
    put(R,np.stack([np.stack([-hb*.97,.100+sh,t*L/2],1),np.stack([hb*.97,.1001+sh,t*L/2],1)]),V(OAK,base=.11,res=900),(0,1,0))
    R.lathe([(0,.070),(.050,.066),(.058,.060),(.058,.052),(.055,.050),(.055,.004),(.060,.002),(.060,0)],(0,.102,.14),BRASS,n=34); R.lathe([(0,.036),(.006,.035),(.006,0)],(.012,.170,.14),BRASS,n=12); R.lathe([(0,.018),(.013,.016),(.014,0)],(-.022,.168,.16),BRASS,n=16); rivets([(.0552*np.sin(a),.116,.14+.0552*np.cos(a)) for a in np.linspace(0,6,22)],(0,1,0),.0022,BRASS)
    R.lathe([(.027,.27),(.030,.268),(.030,.256),(.026,.25),(.025,.13),(.025,.02),(.030,.016),(.030,0)],(0,.102,-.01),V(COPPER,base=.16),n=26); [R.lathe([(.0262,.004),(.0285,.003),(.0285,-.003),(.0262,-.004)],(0,.102+h,-.01),BRASS,n=26) for h in (.06,.13,.20)]; R.lathe([(.024,.268),(.022,.20)],(0,.102,-.01),DARK,n=22)
    B3((-.03,.135,-.12),(-.03,.135,-.27),.020,BRASS,18); R.lathe([(0,.006),(.020,.004),(.022,-.004),(0,-.006)],(-.03,.135,-.27),V(CHROME,base=.2),n=20,axis='z'); [B3((-.03,.10,z_),(-.03,.13,z_),.006,IRON,8) for z_ in (-.14,-.25)]; B3((.032,.130,-.10),(.032,.130,-.24),.011,V(CHROME,base=.24),14); B3((.032,.130,-.08),(.032,.130,-.10),.005,CHROME,8); R.lathe([(.016,.003),(.026,.002),(.026,-.002),(.016,-.003)],(.032,.130,-.065),BRASS,n=24,axis='z'); [B3((.032,.130,-.065),(.032+.022*np.cos(a),.130+.022*np.sin(a),-.065),.0016,BRASS,5) for a in np.arange(5)*2*pi/5]
    for k_ in range(6): z_=.05-.03*k_; R.tube([(.04*(-1)**k_,.102,z_),(.04*(-1)**k_,.118,z_),(.02*(-1)**k_,.125,z_-.02),(0,.13,z_-.03)],.0016,COPPER,n=5)
    R.box((0,.135,.30),(.075,.066,.10),V(WHITE_,base=.30),r=.003); R.box((0,.170,.30),(.088,.005,.114),OAK,r=.001); [R.flat((-.028+.021*i,.155,.3506),(.014,0,0),(0,-.022,0),DIM) for i in range(3)]; R.tube([(0,.17,.34),(0,.30,.345)],.0022,OAK,n=6); R.tube([(0,.29,.345),(0,.12,.425)],.0007,IRON,n=4); R.tube([(0,.29,.345),(0,.36,-.01)],.0007,IRON,n=4)
    for z_ in (-.26,.0,.26):                                # the stocks
        for s in (-1,1): beam(R,(s*.085,-.054,z_),(s*.050,.050,z_),.012,.020,OAK,r=.002)
        beam(R,(-.095,-.048,z_),(.095,-.048,z_),.022,.014,OAKX,r=.002)
    turn(R,B,yaw,(x,y,z))
WHITE_=S('plain',.34,(1.05,1.,.86),res=700,gloss=.8,dull=.4,weave=0)

