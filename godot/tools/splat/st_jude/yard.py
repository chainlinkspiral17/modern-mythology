# yard.py: what the parish put out on the grass: the table with the lemonade, a folding chair; and the notice board by the walk
from lived import write
R.tag='porch'; TX,TZ,TY_=-6.05,-7.55,.745; w_,d_=2.10,.82; GR=.02
# the white cloth: flat on the top, folds down every side, longer at the corners
def draped(w,d,y,drop,sp,seed=3,n=26):
    r=np.random.default_rng(seed); c=.05; 
    def rim(t):       # once round the edge of the top, corners rounded; t in metres
        L=[w-2*c,pi*c/2,d-2*c,pi*c/2]*2; L=L[:4]+L[:4]; k=0; 
        seg=[((-w/2+c,d/2),(1,0),w-2*c,None),((w/2-c,d/2-c),None,pi*c/2,pi/2),((w/2,d/2-c),(0,-1),d-2*c,None),((w/2-c,-d/2+c),None,pi*c/2,0),((w/2-c,-d/2),(-1,0),w-2*c,None),((-w/2+c,-d/2+c),None,pi*c/2,-pi/2),((-w/2,-d/2+c),(0,1),d-2*c,None),((-w/2+c,d/2-c),None,pi*c/2,pi)]
        for p,e,l,a in seg:
            if t<=l+1e-9:
                if e: n_=np.array([-e[1],e[0]])*-1; q=np.array(p)+np.array(e)*t; return q,np.array([e[1]*-1,e[0]]) if 0 else ((0,1) if e==(1,0) else (1,0) if e==(0,-1) else (0,-1) if e==(-1,0) else (-1,0)),0.
                b=a-t/c; return np.array(p)+c*np.array([np.cos(b),np.sin(b)]),(np.cos(b),np.sin(b)),1.
            t-=l
        return np.array(seg[0][0]),(0,1),0.
    per=2*(w-2*c)+2*(d-2*c)+2*pi*c; ts=np.linspace(0,per,261); ph=r.uniform(0,6.28,4); Q=[rim(min(t,per-1e-6)) for t in ts]; P=[]
    fold=.5*np.sin(ts*2*pi/per*n+ph[0]+.7*np.sin(ts*3.1+ph[1]))+.3*np.sin(ts*2*pi/per*(n*2)+ph[2]); cor=np.array([q[2] for q in Q]); cor=np.convolve(np.r_[cor[-9:],cor,cor[:9]],np.hanning(19)/np.hanning(19).sum(),'same')[9:-9]
    for v in np.linspace(0,1,15):
        dr=drop*(1+.10*cor)*v; out=.004+(.050*v**.8)*(1+fold)*(.35+.65*np.clip(v*1.6,0,1))+.10*cor*v; P.append([(TX+q[0]+m[0]*o,y-.012*(v>0)-dd if v>0 else y,TZ+q[1]+m[1]*o) for (q,m,_),o,dd in zip([(q[0],q[1],q[2]) for q in Q],out,dr)])
    P=np.array(P); P[-1]=P[-2]+(P[-1]-P[-2])*.6; mid=np.array([TX,y-.3,TZ]); put(R,P,sp,(P-mid)*[1,0,1],w=per,h=drop)
    top=np.array([[(TX+(-.5+i/12)*w*.985,y+.0015*np.sin(i*1.9+j)*np.sin(j*1.3),TZ+(-.5+j/6)*d*.96) for i in range(13)] for j in range(7)]); put(R,top,sp,(0,1,0))
LACE=S('plain',.60,(1.02,.98,.92),res=420,gloss=.1,dull=.7,weave=11)
draped(w_,d_,TY_,.60,LACE)
TB_=TY_+.002; PEWT=V(J.SILVER,base=.20,dull=.30); LEM=S('plain',.55,(1.15,1.02,.42),res=420,gloss=3.,dull=.12)
# a glass jug of lemonade with slices in it, a stack of paper cups and three that are poured, a bowl of lemons, his pewter jug and brass pot, white flowers, cookies under a napkin
def jug(x,z,sp,h=.27,k=1.,full=None):
    R.lathe(J.eased([(.052*k,h),(.050*k,h*.97),(.040*k,h*.84),(.046*k,h*.72),(.072*k,h*.50),(.078*k,h*.30),(.066*k,h*.10),(.050*k,.012),(.054*k,0)],3),(x,TB_,z),sp,n=36); q=np.linspace(0,1,13); R.tube(np.stack([x+.046*k+.075*np.sin(pi*q)*k,TB_+h*(.93-.62*q),0*q+z],1),.0068,sp,n=10); R.lathe([(.046*k,h-.002),(.036*k,h*.84)],(x,TB_,z),V(sp,base=sp['base']*.6),n=28); P=R.L.pop(); R.add(P['P'][:,::-1],P['spec'])
    if full: R.lathe(J.eased([(0,h*.74),(.046*k,h*.74),(.068*k,h*.50),(.074*k,h*.30),(.060*k,h*.08),(0,.016)],2),(x,TB_,z),full,n=28)
jug(TX-.10,TZ+.10,V(J.CRYSTAL,gloss=9.),.28,1.12,S('plain',.50,(1.15,1.05,.52),res=420,gloss=2.,dull=.1)); [R.lathe([(0,.006),(.027,.006),(.029,0),(.027,-.006)],(TX-.10+.03*np.cos(a),TB_+y,TZ+.10+.045*np.sin(a)),LEM,n=18,axis='z') for a,y in ((1.3,.10),(1.9,.155),(.6,.19))]
jug(TX-.78,TZ-.05,PEWT,.30); R.lathe(J.eased([(.085,.16),(.082,.155),(.078,.14),(.098,.10),(.10,.05),(.085,.01),(.085,0)],3),(TX-.50,TB_,TZ-.10),V(GOLD,base=.22),n=36); R.lathe([(0,.145),(.078,.15)],(TX-.50,TB_,TZ-.10),V(GOLD,base=.05),n=24); R.tube([(TX-.50+.085*np.cos(a),TB_+.16+.075*np.sin(a),TZ-.10) for a in np.linspace(0,pi,13)],.004,V(GOLD,base=.2),n=8)
CUP=S('plain',.64,(1.02,1.,.95),res=420,gloss=.3,dull=.5)
def cup_(x,y,z,full=True): R.lathe([(.037,.092),(.0385,.094),(.038,.090),(.036,.085),(.026,.002),(.026,0)],(x,y,z),CUP,n=28); R.lathe([(.0365,.092),(.026,.006)],(x,y,z),V(CUP,base=.5),n=24); P=R.L.pop(); R.add(P['P'][:,::-1],P['spec']); R.lathe([(0,.076),(.0345,.076)] if full else [(0,.006),(.026,.006)],(x,y,z),LEM if full else CUP,n=20)
for i in range(9): R.lathe([(.037,.092),(.0385,.094),(.038,.090),(.036,.085),(.0345,.072)],(TX+.14,TB_-.066+.072+.011*i-.005,TZ+.14),CUP,n=28) if i else R.lathe([(.037,.092),(.0385,.094),(.038,.090),(.026,.0)],(TX+.14,TB_,TZ+.14),CUP,n=28)
R.lathe([(0,.0),(.036,.0)],(TX+.14,TB_+.187,TZ+.14),V(CUP,base=.3),n=20); [cup_(TX+x,TB_,TZ+z) for x,z in ((.30,.20),(.41,.11),(.52,.22))]
R.lathe(J.eased([(.150,.085),(.152,.080),(.135,.045),(.085,.012),(.055,.008),(.058,0)],3),(TX+.72,TB_,TZ-.06),J.CHINA,n=44); R.lathe([(.148,.084),(.12,.040),(.05,.016),(0,.014)],(TX+.72,TB_,TZ-.06),J.CHINA,n=36); P=R.L.pop(); R.add(P['P'][:,::-1],P['spec']); rl=np.random.default_rng(6)
def lemon(x,y,z,a): t=np.linspace(0,pi,13); q=np.stack([.030*np.sin(t)**.85,.040*np.cos(t)+.006*np.sign(np.cos(t))*(np.abs(np.cos(t))>.95)],1); B=len(R.L); R.lathe(q,(0,0,0),V(LEM,base=.50*rl.uniform(.85,1.1),weave=4),n=20); [k_.update(P=k_['P'][...,[1,0,2]]*[1,-1,1]) for k_ in R.L[B:]]; turn(R,B,a,(x,y,z))
for i,(x,z,y) in enumerate(((-.055,.02,.050),(.045,.045,.050),(.05,-.05,.050),(-.045,-.06,.052),(.0,.0,.098),(.02,-.09,.07))): lemon(TX+.72+x,TB_+y,TZ-.06+z,i*1.3)
flowers(TX+.18,TB_,TZ-.20,.17,rf,n=26); R.lathe(J.eased([(.135,.014),(.13,.012),(.09,.006),(.07,0)],2),(TX-.28,TB_,TZ+.22),J.CHINA,n=40); R.lathe([(0,.007),(.09,.0075),(.134,.0145)],(TX-.28,TB_,TZ+.22),J.CHINA,n=36)
for i,(x,z,y) in enumerate(((-.05,-.03,0),(.03,-.05,0),(.05,.03,0),(-.03,.05,0),(0.,0.,.014),(.03,.0,.028))): R.lathe([(0,.016),(.022,.015),(.030,.010),(.031,.004),(.028,0)],(TX-.28+x,TB_+.009+y,TZ+.22+z),S('j_trim',.26,(1.3,.95,.55),res=520,gloss=.3,dull=.6),n=20)
# the chair: steel tube painted white, its enamel chipped
WH=S('plain',.50,(1.,.99,.95),res=360,gloss=1.4,dull=.3,edge=-.25,edge_w=.004); B=len(R.L)
for s in (-.20,.20): R.tube([(s,.0,.24),(s,.44,.02),(s,.60,-.07),(s,.88,-.20)],.011,WH,n=12); R.tube([(s*.92,.0,-.26),(s*.92,.43,.16)],.011,WH,n=12); [R.lathe([(.014,.02),(.015,0)],(s_,0,z),RUBB_ if 0 else S('plain',.02,res=200),n=10) for s_,z in ((s,.24),(s*.92,-.26))]
R.tube([(-.20,.88,-.20),(-.16,.905,-.21),(.16,.905,-.21),(.20,.88,-.20)],.011,WH,n=12); [R.tube([(-.20*k,y,z),(.20*k,y,z)],.009,WH,n=10) for y,z,k in ((.16,.16,1.),(.16,-.10,.92))]
P=np.array([[(x,.445+.006*np.cos(x*12)-.012*(k==0)-.004*(k==6),.20-.38*k/6) for x in np.linspace(-.19,.19,9)] for k in range(7)]); put(R,P,WH,(0,1,0)); put(R,P-[0,.012,0],WH,(0,-1,0)); P=np.array([[(x,.86-.16*k/4,-.19+.05*k/4*1.1-.018*np.cos(x*7)) for x in np.linspace(-.195,.195,9)] for k in range(5)]); put(R,P,WH,(0,.2,1)); put(R,P-[0,0,.004],WH,(0,-.2,-1)); turn(R,B,.5,(TX-1.55,GR,TZ+.05))
# ---- the notice board: two posts with caps, a shallow case, the parish's own hand on it
SX,SZ=-5.90,-2.08; POST=V(PEW,base=.085,tint=np.array([1.,.97,.92],'f'),gloss=.5,dull=.5,res=560)
for s in (-1,1): R.box((SX+s*.98,.89,SZ),(.11,1.80,.11),POST,r=.010); R.box((SX+s*.98,1.81,SZ),(.16,.035,.16),POST,r=.008); R.lathe([(0,.09),(.03,.075),(.075,.0)],(SX+s*.98,1.825,SZ),POST,n=4,turn=pi/4,smooth=False)
R.box((SX,1.17,SZ),(1.86,1.02,.06),V(POST,rot=1),r=.008); R.box((SX,1.72,SZ),(1.98,.07,.17),V(POST,rot=1),r=.012); beam(R,(SX-.99,1.79,SZ),(SX+.99,1.79,SZ),.13,.06,V(POST,rot=1),r=.02)
def words(a,u,v,r):
    a=np.broadcast_to(np.array([.036,.060,.052],'f')*(.85+.3*cv2.resize(r.random((9,16)).astype('f'),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC))[...,None],a.shape).copy(); L=dict(ink=(.66,.60,.44),much=.94,worn=.16,r=r); m=u[-1]/2
    for s_,y,h,f in (("ST. JUDE'S",.155,.125,'BebasNeue-Regular.ttf'),("ACADIAN CHURCH",.300,.082,'BebasNeue-Regular.ttf'),("SUNDAY MASS  8 AND 10:30",.455,.060,'BebasNeue-Regular.ttf'),("LEMONADE ON THE LAWN AFTER",.580,.052,'BebasNeue-Regular.ttf'),("ALL ARE WELCOME",.700,.060,'BebasNeue-Regular.ttf')): a=write(a,u,v,s_,(m,y),h,f,**L)
    k=np.minimum(np.minimum(u[None],u[-1]-u[None]),np.minimum(v[:,None],v[-1]-v[:,None])); return np.where((np.abs(k-.028)<.004)[...,None],np.array([.60,.54,.40],'f')*.8,a)
BD=S('plain',.3,res=640,gloss=1.1,dull=.35,fn=words); R.flat((SX-.84,1.17+.43,SZ+.034),(1.68,0,0),(0,-.86,0),BD); J.ring(R,(SX-.86,1.17+.45,SZ+.030),[1.72,0,0],[0,-.90,0],[0,0,1],np.array([(0,0),(0,.022),(.010,.026),(.022,.018),(.026,.004)]),V(POST,rot=0)); R.flat((SX+.84,1.17+.43,SZ-.034),(-1.68,0,0),(0,-.86,0),BD); J.ring(R,(SX+.86,1.17+.45,SZ-.030),[-1.72,0,0],[0,-.90,0],[0,0,-1],np.array([(0,0),(0,.022),(.010,.026),(.022,.018),(.026,.004)]),V(POST,rot=0))
# the earth along the walls, where the street's own ground has the room of its old church cut out of it
R.tag='far'
for x0,x1,z0,z1,n_ in ((-9.25,-8.3,-39.2,-9.0,24),(8.3,9.25,-39.2,-9.0,24),(-9.2,9.2,-39.3,-38.2,14),(-9.2,-2.4,-10.1,-9.0,8),(2.4,9.2,-10.1,-9.0,8),(-4.9,-3.0,-9.4,-2.0,8),(3.0,4.0,-9.4,-2.0,8),(-4.0,4.0,-2.55,-2.1,8)):
    u=np.linspace(0,1,n_+1); q=np.linspace(0,1,4) if min(x1-x0,z1-z0)<1.2 else np.linspace(0,1,5); lg=(z1-z0)>(x1-x0); P=np.array([[(x0+(x1-x0)*(b if lg else a),.105+.012*np.sin(a*n_*1.7+b*5),z0+(z1-z0)*(a if lg else b)) for a in u] for b in q]); put(R,P,V(SOIL,base=.05,tint=np.array([1.2,.95,.62],'f')),(0,1,0))
