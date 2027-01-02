# seats.py: six booths along the river, seven stools, three round tables, and the jukebox in its corner
R.tag='seat'; PT=[-4.5,-3.,-1.5,0.,1.5,3.,4.5]; bx0_,bx1_=-8.94,-7.42; VINYL=lambda k=.06:v_(SEAT,k); FORM=S('marble',.155,(1.05,1.,.86),res=620,gloss=5.,dull=.12,weave=0)
for p in PT:
    R.box(((bx0_+bx1_)/2,.64,p),(bx1_-bx0_,1.10,.052),WOODX,r=.006,n=5); R.box(((bx0_+bx1_)/2+.01,1.215,p),(bx1_-bx0_+.04,.040,.115),WOODX,r=.012,n=6)
    R.box((bx1_+.045,.655,p),(.085,1.31,.105),WOOD,r=.010,n=5); R.box((bx1_+.045,1.325,p),(.115,.035,.135),WOODX,r=.012,n=3); R.box((bx1_+.045,.09,p),(.100,.18,.120),WOOD,r=.006,n=2)
def bench(p,s):
    """one side of a booth: s the way one faces. A kick of wood, a deep cushion with its welt, a back in rolls"""
    w=bx1_-bx0_-.02; c=(bx0_+bx1_)/2-.005; R.box((c,.155,p+s*.235),(w,.31,.40),V(WOODX,base=.022),r=.004,n=4); R.box((c,.055,p+s*.442),(w,.11,.012),V(STEEL,base=.06),r=.002)
    R.box((c,.392,p+s*.262),(w,.150,.455),VINYL(),r=.046,n=12,bulge=.012); R.tube([(c-w/2+.03,.345,p+s*.492),(c+w/2-.03,.345,p+s*.492)],.006,V(SEAT,base=.09),n=7); R.tube([(c+w/2+.001,.345,p+s*.06),(c+w/2+.001,.345,p+s*.46)],.006,V(SEAT,base=.09),n=7)
    n=13; d=w/n
    for i in range(n): x=c-w/2+d*(i+.5); R.box((x,.80,p+s*.064),(d+.003,.74,.072),VINYL(.035),r=.031,n=5,bulge=.006,tilt=(-s*.035,0))
    R.box((c,1.165,p+s*.050),(w,.075,.070),VINYL(),r=.030,n=10,bulge=.003); R.tube([(c-w/2+.02,1.125,p+s*.083),(c+w/2-.02,1.125,p+s*.083)],.005,V(SEAT,base=.09),n=7)
for a,b in zip(PT[:-1],PT[1:]): bench(a,1); bench(b,-1)
def booth(z,k):
    x0,x1=-8.92,-7.60; R.box(((x0+x1)/2,.745,z),(x1-x0,.030,.66),FORM,r=.006,n=6); w_=[(x0+.02,z-.334),(x1-.03,z-.334),(x1+.002,z-.302),(x1+.002,z+.302),(x1-.03,z+.334),(x0+.02,z+.334)]
    for y in (.738,.752): R.tube([(a,y,b) for a,b in w_],.0068,CHROME,n=9)
    R.box(((x0+x1)/2,.718,z),(x1-x0-.10,.03,.50),DARK,r=.003); R.lathe([(.036,.70),(.034,.10),(.06,.055),(.19,.030),(.215,.014),(.215,0)],(-7.95,0,z),CHROME,n=36); R.lathe([(.14,.716),(.14,.700),(.04,.690)],(-7.95,0,z),IRON,n=26); setup(-8.45,z+.02,pi/2,y=.760,k=0)
for k,z in enumerate((3.75,2.25,.75,-.75,-2.25,-3.75)): booth(z,k)
# ---- the stools: a red seat in three rings of chrome, a post, a ring for the feet
def stool(x,z=2.65):
    R.lathe([(0,.866),(.090,.866),(.150,.860),(.180,.846),(.192,.824),(.191,.806),(.184,.798)],(x,0,z),VINYL(),n=52); R.tube([(x+.1865*np.cos(a),.838,z+.1865*np.sin(a)) for a in np.linspace(0,2*pi,49)],.0045,V(SEAT,base=.09),n=7) if 0 else None
    pr=[(.186,.802)]; 
    for i in range(3): y=.795-.0165*i; pr+=[(.193,y),(.196,y-.005),(.193,y-.010),(.1885,y-.0135)]
    R.lathe(pr+[(.184,.742),(.17,.738),(.05,.736)],(x,0,z),CHROME,n=56); R.lathe([(.045,.737),(.040,.70),(.036,.69),(.036,.09),(.045,.075),(.060,.060),(.150,.032),(.186,.016),(.188,.004),(.186,0)],(x,0,z),CHROME,n=40)
    R.tube([(x+.155*np.cos(a),.285,z+.155*np.sin(a)) for a in np.linspace(0,2*pi,41)],.0125,CHROME,n=12); [R.tube([(x+.034*np.cos(a),.285,z+.034*np.sin(a)),(x+.150*np.cos(a),.285,z+.150*np.sin(a))],.009,CHROME,n=8) for a in np.arange(3)*2*pi/3+.4]; R.lathe([(.037,.305),(.044,.300),(.044,.270),(.037,.265)],(x,0,z),CHROME,n=26)
for i in range(7): stool(-5.3667+1.1333*i)
# ---- three round tables, two chairs to each: bent steel, three rods up the back, a red pad
def chair_(x,z,yaw):
    B=len(R.L); R.lathe([(0,.478),(.12,.477),(.175,.470),(.190,.456),(.190,.446),(.18,.438)],(0,0,.01),VINYL(),n=36); R.lathe([(.192,.446),(.195,.440),(.192,.428),(.17,.424)],(0,0,.01),CHROME,n=36)
    for s in (-1,1): R.tube([(s*.150,.43,.12),(s*.175,.22,.165),(s*.185,.006,.18)],.0105,BLK,n=9); R.tube([(s*.172,.006,-.215),(s*.165,.22,-.185),(s*.155,.45,-.165),(s*.160,.75,-.195),(s*.160,1.03,-.235)],.0105,BLK,n=9); R.lathe([(0,.016),(.014,.014),(.014,0)],(s*.185,0,.18),RUBBER,n=10); R.lathe([(0,.016),(.014,.014),(.014,0)],(s*.172,0,-.215),RUBBER,n=10)
    R.tube([(-.160,1.03,-.235),(-.120,1.075,-.243),(.120,1.075,-.243),(.160,1.03,-.235)],.0105,BLK,n=9); R.tube([(-.157,.58,-.178),(.157,.58,-.178)],.008,BLK,n=8); R.tube([(-.160,.94,-.222),(.160,.94,-.222)],.008,BLK,n=8); [R.tube([(a,.58,-.178),(a,.76,-.196),(a,.94,-.222)],.0065,BLK,n=8) for a in (-.07,0,.07)]; R.tube([(.168*np.cos(a),.20,.168*np.sin(a)) for a in np.linspace(0,2*pi,33)],.007,BLK,n=7); turn(R,B,yaw,(x,0,z))
def round_(x,z,a):
    R.lathe([(0,.760),(.425,.760),(.430,.757)],(x,0,z),FORM,n=60); R.lathe([(.430,.760),(.436,.757),(.437,.750),(.433,.746),(.437,.742),(.437,.734),(.430,.730)],(x,0,z),CHROME,n=64); R.lathe([(.43,.731),(.10,.728)],(x,0,z),DARK,n=40); R.lathe([(.045,.73),(.040,.70),(.038,.12),(.05,.09),(.10,.065),(.22,.035),(.245,.016),(.245,0)],(x,0,z),CHROME,n=44); setup(x-.02,z+.02,a+.5,y=.761)
    for s in (0,pi): q=a+s; chair_(x+.60*np.sin(q),z+.60*np.cos(q),q+pi+rn.normal(0,.12))
round_(2.5,-3.5,pi/2+.2); round_(-3.5,-2.5,pi/2-.25); round_(-4.5,1.5,pi/2+.1)
# ---- the jukebox: an arch of wood and chrome with light running round it, the records behind their glass, the card, a grille like a fan before amber light
R.tag='juke'; JX,JZ0,JZ=-7.55,-5.93,-5.385; jw,jy=.385,1.05
def arch(r,y=jy,y0=.0,n=40,x=0.): a=np.linspace(0,pi,n); return [(r,y0)]+[(r*np.cos(t),y+r*np.sin(t)) for t in a]+[(-r,y0)]
def face_(pts,z,sp,y0=None):
    """a flat shape from its outline (x,y), seen from +z"""
    p=np.array(pts); c=p.mean(0); P=[(JX+c[0],c[1],z)]+[(JX+a,b,z) for a,b in p]; lo,hi=p.min(0),p.max(0); uv=[(c[0]-lo[0],hi[1]-c[1])]+[(a-lo[0],hi[1]-b) for a,b in p]; n=len(p); F=[(0,1+i,1+(i+1)%n) for i in range(n)]; R.soup(P,uv,F,sp,hi[0]-lo[0],hi[1]-lo[1],smooth=False)
def band(r0,r1,z0,z1,sp,y0=.0,y=jy,n=40):
    """an arch-shaped band standing forward from z0 to z1, between two arches"""
    A_,B_=np.array(arch(r0,y,y0,n)),np.array(arch(r1,y,y0,n)); G=lambda A,z:[(JX+a,b,z) for a,b in A]; mid=(z0+z1)/2; put(R,[G(A_,z1),G(B_,z1)],sp,(0,0,1)); o=lambda A,s:np.array([[(a*s,(b-y)*s if b>y else 0,0) for a,b in A]]*2)
    put(R,[G(B_,z1),G(B_,z0)],sp,o(B_,1)); put(R,[G(A_,z1),G(A_,z0)],sp,o(A_,-1))
band(.02,jw,JZ0,JZ,WOOD); face_(arch(jw-.004),JZ+.001,V(WOOD,base=.022)); band(jw-.012,jw+.012,JZ-.02,JZ+.014,CHROME); band(jw-.006,jw+.014,JZ0,JZ0+.03,CHROME); R.box((JX,.045,(JZ0+JZ)/2+.01),(2*jw+.06,.09,JZ-JZ0+.06),V(WOODX,base=.018),r=.010,n=3); R.box((JX,.10,(JZ0+JZ)/2+.012),(2*jw+.045,.016,JZ-JZ0+.05),CHROME,r=.006,n=3)
def tubelight(r,rad,cols,p,y0=.12,z=JZ+.016):
    A_=np.array(arch(r,jy,y0,60)); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(A_,axis=0),axis=1))]); S_=np.linspace(0,s[-1],110); q=np.stack([np.interp(S_,s,A_[:,0]),np.interp(S_,s,A_[:,1])],1); k=len(cols)
    def col(a,u,v,r_): t=v/v[-1]*(k-1); i=np.clip(t.astype(int),0,k-2); f=(t-i)[:,None]; C=np.array(cols,'f'); c=C[i]*(1-f)+C[i+1]*f; b=.75+.35*np.sin(v*2*pi/.045)**8; return (a*0+1)*(c*b[:,None])[:,None]*p
    R.tube([(JX+a,b,z) for a,b in q],rad,S('plain',1.,kind='glow',res=420,fn=col),n=12)
AM,RE,GR_=(1.,.50,.10),(1.,.10,.04),(.30,.85,.22)
tubelight(.345,.021,[AM,AM,RE,RE,AM,GR_,AM,RE,RE,AM,AM],2.3); tubelight(.292,.015,[RE,AM,AM,GR_,AM,GR_,AM,AM,RE],2.0,y0=.93); [band(a,b,JZ,JZ+.022,CHROME) for a,b in ((.314,.322),(.368,.374))]; band(.262,.272,JZ,JZ+.026,CHROME,y0=.90)
for s in (-1,1): [R.box((JX+s*.345,y,JZ+.020),(.058,.018,.044),CHROME,r=.006,n=2) for y in (.13,.60,.90,jy)]
# behind the glass: a stack of records, the arm, one turning
face_(arch(.262,jy,.915),JZ+.003,V(DARK,base=.012)); R.box((JX,.925,JZ+.02),(.53,.02,.05),CHROME,r=.006,n=3)
for i in range(13): x=JX-.18+.030*i; R.lathe([(0,.0025),(.088,.0025),(.088,-.0025),(0,-.0025)],(x,1.055,JZ+.012-.0),BLK,n=22,arc=(0,.5),turn=pi/2,axis='x') if 0 else R.box((x,1.03,JZ+.008),(.0035,.15,.012),BLK,r=.0015)
R.lathe([(0,.006),(.030,.006),(.0305,.005),(.088,.005),(.089,.003),(.089,0)],(JX,1.19,JZ+.006),S('plain',.012,(1.,.95,.9),res=900,gloss=10.,dull=.08,fn=lambda a,u,v,r:a*np.where((v/v[-1]<.32)[:,None,None],np.array([16.,4.,2.],'f'),1.)*(1+.3*np.sin(v*2*pi/.0016))[:,None,None],weave=0),n=44,axis='z'); R.tube([(JX+.13,1.13,JZ+.012),(JX+.11,1.21,JZ+.018),(JX+.05,1.215,JZ+.016)],[.007,.005,.006],CHROME,n=9); lamp(JX,1.02,JZ+.09,1.2,(1.,.62,.28),.02)
face_(arch(.262,jy,.915),JZ+.024,CLEAR)
# the card's frame, the keys under it, the coin slot
R.box((JX,.768,JZ+.020),(.60,.215,.046),CHROME,r=.012,n=5); R.box((JX,.768,JZ+.0435),(.565,.185,.003),DARK,r=.001); [R.box((JX-.255+.034*i,.637,JZ+.030),(.026,.030,.030),S('plain',1.1,(1.,.70,.34) if i!=6 else (1.,.14,.06),kind='glow',res=200),r=.006,n=2) for i in range(16)]; R.box((JX,.637,JZ+.016),(.58,.050,.026),V(WOODX,base=.02),r=.006,n=3); R.lathe([(0,.014),(.012,.013),(.014,.006),(.016,0)],(JX+.35,.768,JZ+.014),S('plain',2.2,(1.,.10,.05),kind='glow',res=200),n=16,axis='z')
# the lower front: amber light through cloth, behind a fan of chrome
def amber(a,u,v,r): x=u/u[-1]-.5; y=v/v[-1]; return (a*0+1)*((.28+.75*np.exp(-((x[None]/.34)**2+((y[:,None]-.45)/.5)**2)))*(1+.14*np.sin(u[None]*2*pi/.008)*np.sin(v[:,None]*2*pi/.008)))[...,None]*np.array([1.,.47,.12])
R.box((JX,.355,JZ+.006),(.56,.44,.012),S('plain',1.,kind='glow',res=420,fn=amber),r=.002); J.ring(R,(JX-.29,.585,JZ+.006),(.58,0,0),(0,-.46,0),(0,0,1),J.BOLECTION*.55,CHROME)
for i in range(-5,6):
    x=i*.048; t=np.linspace(0,1,9); R.tube([(JX+x*(.15+.85*k**.7)*1.0,.145+.425*k,JZ+.020+.012*np.sin(k*pi)) for k in t],.0055 if i%2==0 else .0038,CHROME,n=8)
for y,h in ((.145,.020),(.30,.010),(.46,.010)): R.box((JX,y,JZ+.022),(.54,h,.016),CHROME,r=.005,n=4)
R.lathe([(0,.018),(.030,.016),(.044,.008),(.048,0)],(JX,.30,JZ+.026),S('plain',1.4,(1.,.16,.07),kind='glow',res=300),n=26,axis='z'); R.lathe([(.046,.010),(.054,.008),(.058,0)],(JX,.30,JZ+.026),CHROME,n=28,axis='z')
for x,y,z,w,c in ((JX,.36,JZ+.13,3.2,(1.,.46,.12)),(JX-.34,.9,JZ+.10,1.6,(1.,.40,.10)),(JX+.34,.9,JZ+.10,1.6,(1.,.40,.10)),(JX,1.40,JZ+.10,1.8,(1.,.55,.18))): lamp(x,y,z,w,c,.05)
