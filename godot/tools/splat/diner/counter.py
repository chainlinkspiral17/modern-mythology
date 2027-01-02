# counter.py: the steel counter, what stands on it, the walk behind it, and the pass with its shelf, its lamps and the day's tickets. What the scenes put on the counter (the notebooks, the rag, the cup, the napkin) needs x -2.2 to -.3 clear
CT=1.10; cx0,cx1,cz0,cz1=-6.40,3.02,3.05,3.94
R.tag='top'; cuts=[cx0,-4.38,-2.52,.02,cx1]
for a,b in zip(cuts[:-1],cuts[1:]): R.box(((a+b)/2,CT-.019,(cz0+cz1)/2),(b-a-.0012,.038,cz1-cz0),v_(STEEL,.05),r=.007,n=14,rough=.0007)
R.box(((cx0+cx1)/2,CT-.060,cz0+.012),(cx1-cx0,.055,.020),STEEL,r=.006,n=12); R.box(((cx0+cx1)/2,CT-.098,cz0+.017),(cx1-cx0-.01,.018,.014),CHROME,r=.005,n=8)
R.tag='wood'; n=8; w=(cx1-cx0-.08)/n
for i in range(n):
    x=cx0+.04+w*(i+.5); R.box((x,.60,cz0+.052),(w-.003,.80,.020),v_(FRONT,.10),r=.004,n=5,sides='zxXyY')
for i in range(n+1): R.box((cx0+.04+w*i,.60,cz0+.040),(.045,.80,.016),WOOD,r=.006,n=3) if i in (0,n) else None
R.box(((cx0+cx1)/2,.10,cz0+.075),(cx1-cx0-.06,.20,.04),V(DARK,base=.014),r=.004,n=4); R.box(((cx0+cx1)/2,.215,cz0+.038),(cx1-cx0-.04,.030,.030),WOODX,r=.008,n=6)
for s,x in ((-1,cx0+.045),(1,cx1-.045)):
    R.box((x,.56,(cz0+cz1)/2+.02),(.03,.98,cz1-cz0-.06),FRONT,r=.004,n=3); W_=((x-.016,cz0+.05),(x-.016,cz1-.02)) if s<0 else ((x+.016,cz1-.02),(x+.016,cz0+.05)); W_=W_ if (E3(W_)[1][0]*s>0) else W_[::-1]; J.panel(R,*W_,.06,.40,.20,.95,k=.5,spec=WOOD); J.panel(R,*W_,.44,.80,.20,.95,k=.5,spec=WOOD)
R.tag='top'; R.tube([(cx0+.05,.185,cz0-.055),(cx1-.05,.185,cz0-.055)],.021,CHROME,n=18)
for i in range(7): x=cx0+.30+(cx1-cx0-.6)*i/6; R.tube([(x,.205,cz0+.05),(x,.205,cz0-.03),(x,.185,cz0-.055)],.011,CHROME,n=9); R.lathe([(.011,.014),(.030,.010),(.034,0)][::-1] if 0 else [(.011,-.012),(.030,-.008),(.034,0)][::1],(x,.205,cz0+.041),CHROME,n=18,axis='z') if 0 else None
R.box((-.86,.235,cz0-.01),(.40,.17,.10),STEEL,r=.008,n=3); R.box((-.86,.235,cz0-.061),(.07,.11,.004),V(BLK,base=.03),r=.001)
# its back: doors of steel, a towel bar, the boards one stands on
R.box(((cx0+cx1)/2,.54,cz1-.075),(cx1-cx0-.10,.96,.03),DIM_,r=.004,n=8); n=9; w=(cx1-cx0-.2)/n
for i in range(n): x=cx0+.1+w*(i+.5); R.box((x,.52,cz1-.054),(w-.02,.74,.016),v_(STEEL,.07),r=.005,n=3); R.tube([(x+w*.36,.78,cz1-.046),(x+w*.36,.78,cz1-.018),(x+w*.36,.66,cz1-.018),(x+w*.36,.66,cz1-.046)],.0055,CHROME,n=8)
R.tube([(-2.9,.985,cz1-.06),(-2.9,.985,cz1+.0),(-.1,.985,cz1+.0),(-.1,.985,cz1-.06)],.008,CHROME,n=10)
def towel(x,w,y,z,l,tint=(1.,1.,.96),stripe=(.30,.05,.04)):
    def st(a,u,v,r): m=(np.abs(u/u[-1]-.14)<.018)|(np.abs(u/u[-1]-.20)<.010)|(np.abs(u/u[-1]-.86)<.018)|(np.abs(u/u[-1]-.80)<.010); a=a.copy(); a[:,m]*=np.array(stripe,'f')*1.6; return T.cloth(a,u,v,r) if a.shape[0]>8 else a
    t=np.linspace(-1,1,25); P=np.array([[(x-w/2+w*j/9+.004*np.sin(j*1.1+i*.2),y+.011-abs(k)*l*(1. if k<0 else .86) if abs(k)>.06 else y+.0125,z+np.sign(k)*(.0125+.006*np.sin(j*.9+1)*abs(k))*min(1,abs(k)/.06)) for j in range(10)] for i,k in enumerate(t)]); R.sheet(P,S('plain',.46,tint,res=640,fn=st,weave=2),two=.002)
towel(-2.35,.30,.985,cz1,.42)
for i in range(6):                                                      # the boards behind the counter, off the wet
    x0=cx0+.04+(cx1+.9-cx0)*i/6; x1=x0+(cx1+.9-cx0)/6-.02
    for k in range(8): R.box(((x0+x1)/2,.132,3.99+.082*k),(x1-x0,.026,.062),v_(V(WOODX,base=.040,gloss=.6,dull=.5),.16),r=.004,n=4)
    for x in np.linspace(x0+.08,x1-.08,3): R.box((x,.060,4.28),(.06,.116,.60),V(WOOD,base=.030,gloss=.5),r=.004)
# ---- on the counter, from the east: a cake under glass, two boxes of steel on their tray, the tall cabinet of cups; salt and sugar three times; the register
R.tag='small'
def shaker(x,z,h=.105,r=.022,sp=None,y=CT,top=True): R.lathe([(r,h*.72),(r*1.03,h*.70),(r*1.03,.006),(r*.95,0)],(x,y,z),sp or S('plain',.50,(1.,.98,.92),res=300,gloss=8.,dull=.08,weave=0),n=20); R.lathe([(0,h),(r*.5,h*.985),(r*.9,h*.92),(r*1.05,h*.84),(r*1.06,h*.71),(r*.98,h*.70)],(x,y,z),CHROME,n=20)
def sugarjar(x,z,h=.155,r=.034,y=CT): R.lathe([(r,h*.74),(r*1.02,h*.72),(r,h*.35),(r*1.02,.008),(r*.9,0)],(x,y,z),S('plain',.52,(1.,.98,.94),res=300,gloss=9.,dull=.06,fn=lambda a,u,v,q:a*np.where(v/v[-1]<.28,.55,1.)[:,None,None],weave=0),n=28); R.lathe([(.004,h),(.008,h*.995),(r*.55,h*.93),(r*.98,h*.84),(r*1.06,h*.80),(r*1.06,h*.73),(r,h*.72)],(x,y,z),CHROME,n=28); beam(R,(x+.002,y+h*.985,z),(x+.022,y+h*.99,z),.0015,.012,CHROME,r=.0005)
def napkins(x,z,yaw=0.,y=CT):
    B=len(R.L); R.box((0,.068,0),(.105,.130,.062),CHROME,r=.010,n=3); [R.box((0,.070,s*.0315),(.082,.096,.002),DARK,r=.0008) for s in (-1,1)]; [R.box((0,.068,s*.0325),(.076,.080,.0016),V(PAPER,fn=T.pages),r=.0006) for s in (-1,1)]; [J.ring(R,(-.044*s,.120,s*.0318),(.088*s,0,0),(0,-.104,0),(0,0,s),J.BEAD*.55,CHROME) for s in (-1,1)]; turn(R,B,yaw,(x,y,z))
def caddy(x,z,yaw=0.,y=CT,w=.15):
    """paper packets, blue, pink, yellow, on edge in a low tray"""
    B=len(R.L); R.box((0,.018,0),(w,.036,.062),CHROME,r=.006,n=2)
    for i in range(18): c=((.35,.55,1.2),(1.5,.45,.55),(1.3,1.05,.40),(1.,1.,.95))[int(i/18*4)]; R.box((-w/2+.012+(w-.024)*i/17,.048+rn.uniform(-.004,.004),rn.normal(0,.002)),(.0030,.046,.050),S('plain',.50,c,res=620,weave=5),yaw=0.,r=.0006,tilt=(0,rn.normal(.10,.05)))
    turn(R,B,yaw,(x,y,z))
def bottle(x,z,tint,h=.19,r=.029,y=CT,cap=(1.,1.,1.)): R.lathe([(.008,h*.86),(.011,h*.80),(r*.80,h*.66),(r,h*.58),(r,.010),(r*.9,0)],(x,y,z),S('plain',.16,tint,res=300,gloss=5.,dull=.12,weave=0),n=24); R.lathe([(0,h),(.0035,h*.995),(.005,h*.93),(.012,h*.87),(.014,h*.84),(.014,h*.80),(.011,h*.79)],(x,y,z),S('plain',.3,cap,res=300,gloss=2.,weave=0),n=16)
def setup(x,z,yaw,y=CT,k=0):
    c,s=np.cos(yaw),np.sin(yaw); p=lambda a,b:(x+a*c+b*s,z-a*s+b*c); napkins(*p(0,0),yaw,y); shaker(*p(.090,.014),y=y); shaker(*p(.090,-.036),y=y,sp=S('plain',.05,(1.1,.95,.8),res=300,gloss=8.,dull=.08,weave=0)); sugarjar(*p(-.100,.006),y=y)
    if k!=1: bottle(*p(-.045,-.075),(1.9,.25,.14),y=y,cap=(1.,.95,.9)); bottle(*p(.018,-.078),(1.7,1.15,.16),y=y,cap=(1.4,1.1,.2),h=.175)
    if k!=2: caddy(*p(.0,.078),yaw,y)
setup(-2.58,3.62,.12,k=1); setup(2.52,3.60,-.1); setup(-4.62,3.62,.05,k=2)
def tray(x0,x1,z0,z1,h,y=CT): R.box(((x0+x1)/2,y+h/2,(z0+z1)/2),(x1-x0,h,z1-z0),STEEL,r=.012,n=5)
tray(1.30,2.12,3.17,3.66,.072)
for x,sp in ((1.52,STEEL),(1.90,S('f_top',.075,(1.9,.38,.26),res=700,gloss=8.,dull=.18,weave=0))): R.box((x,CT+.072+.028,3.44),(.255,.056,.30),sp,r=.014,n=4); R.box((x,CT+.072+.071,3.44),(.262,.032,.308),sp,r=.015,n=4,bulge=.003); R.tube([(x-.05,CT+.155,3.27),(x-.05,CT+.165,3.25),(x+.05,CT+.165,3.25),(x+.05,CT+.155,3.27)],.005,CHROME,n=8); R.box((x,CT+.085,3.287),(.05,.014,.004),BRASS,r=.001)
R.box((.42,CT+.265,3.47),(.20,.53,.30),STEEL,r=.012,n=5); R.box((.42,CT+.545,3.47),(.205,.03,.305),STEEL,r=.010,n=4); [R.box((.42,CT+y,3.47+s*.1515),(.155,.215,.004),v_(STEEL,.06),r=.002) for y in (.15,.39) for s in (-1,1)]; R.tube([(.535,CT+.33,3.44),(.55,CT+.33,3.44),(.55,CT+.22,3.44),(.535,CT+.22,3.44)],.006,CHROME,n=8); R.box((.532,CT+.10,3.47),(.02,.06,.10),CHROME,r=.006)
# the cake: a foot of steel, a round of brown cake with a slice gone, its glass bell
def cake(x,z):
    R.lathe([(0,.098),(.150,.098),(.158,.103),(.162,.100),(.158,.092),(.06,.080),(.022,.064),(.018,.040),(.030,.020),(.070,.010),(.074,.002),(.070,0)],(x,CT,z),CHROME,n=52); CK=S('card',.15,(1.25,.82,.42),res=700,gloss=.2,dull=.6,weave=2); IC=S('card',.075,(1.35,.80,.40),res=700,gloss=2.4,dull=.25,weave=0); a0,a1=.13,.985
    R.lathe([(.112,.172),(.118,.166),(.119,.140),(.116,.104),(.112,.099)],(x,CT,z),CK,n=60,arc=(a0,a1)); R.lathe([(0,.179),(.06,.180),(.108,.177),(.119,.170),(.1215,.158),(.119,.150)],(x,CT,z),IC,n=60,arc=(a0,a1))
    for a_ in (a0,a1): a=a_*2*pi; d=np.array([np.sin(a),0,np.cos(a)]); nr=np.array([np.cos(a),0,-np.sin(a)])*(1 if a_==a1 else -1); put(R,[[np.array([x,CT+.178,z]),np.array([x,CT+.172,z])+d*.117],[np.array([x,CT+.099,z]),np.array([x,CT+.099,z])+d*.112]],V(CK,fn=lambda q,u,v,r:q*(1-.55*(np.abs(v/v[-1]-.5)<.05))[:,None,None]),nr)
    R.lathe([(0,.245),(.05,.243),(.10,.228),(.130,.196),(.138,.160),(.139,.108)],(x,CT,z),CLEAR,n=48); R.lathe([(.1405,.112),(.1415,.106),(.1395,.101)],(x,CT,z),CHROME,n=48); J.knob(R,(x,CT+.268,z),.016,CHROME)
cake(.93,3.55)
def register(x,z,yaw=0.):
    """his till: a drawer, a bank of round keys, a dial at its side, a hood of brass where the sum comes up (2, 5, 9)"""
    B=len(R.L); R.box((0,.065,0),(.58,.13,.44),STEEL,r=.012,n=5); R.box((0,.066,-.222),(.52,.095,.008),v_(STEEL),r=.003,n=3); R.tube([(-.05,.066,-.226),(-.05,.066,-.245),(.05,.066,-.245),(.05,.066,-.226)],.0055,CHROME,n=8); R.box((0,.140,0),(.50,.022,.38),CHROME,r=.008,n=3)
    R.box((0,.265,.03),(.48,.24,.30),STEEL,r=.016,n=5); R.box((0,.255,-.145),(.46,.20,.07),STEEL,r=.014,n=4,tilt=(.36,0))
    for s in (1,-1):
        for i in range(4):
            for j in range(3):
                X,Y=-.150+.080*i if s<0 else .150-.080*i,.195+.056*j; zf=(-.172+.020*j) if s<0 else .181; R.lathe([(0,.030),(.012,.029),(.016,.024),(.016,.020),(.007,.019),(.007,0)] if s>0 else [(.007,0),(.007,-.019),(.016,-.020),(.016,-.024),(.012,-.029),(0,-.030)],(X,Y,zf),CHINA if (i+j)%4 else S('plain',.10,(1.8,.28,.2),res=200,gloss=4.,dull=.1,weave=0),n=16,axis='z')
    R.lathe([(0,.012),(.088,.012),(.096,.016),(.102,.010),(.104,0)][::1],(.241,.285,.03),CHROME,n=40,axis='x'); R.lathe([(0,.0135),(.084,.0135)],(.241,.285,.03),S('plain',.5,(1.05,.96,.76),res=900,fn=lambda a,u,v,r:a*np.where((np.abs(((u/u[-1]*24)%1)-.5)<.10)[None]&((v/v[-1]>.78)&(v/v[-1]<.94))[:,None],.06,1.)[...,None],weave=5),n=48,axis='x'); beam(R,(.257,.285,.03),(.257,.345,.055),.0016,.005,DARK,r=.0005)
    R.tube([(-.246,.30,.03),(-.275,.30,.03)],.012,CHROME,n=12); R.tube([(-.272,.30,.03),(-.272,.39,.00),(-.272,.45,-.03)],[.009,.008,.009],CHROME,n=10); J.knob(R,(-.272,.475,-.035),.017,BLK,foot=False)
    R.box((0,.435,.045),(.50,.105,.17),V(BRASS,base=.16,dull=.24),r=.034,n=6); [R.box((0,.435,.045+s*.0855),(.36,.056,.004),DARK,r=.001) for s in (-1,1)]; [R.box((-.12+.08*i,.435,.045+s*.0878),(.052,.046,.002),V(PAPER,fn=lambda a,u,v,r,i=i:LV.write(a,u,v,'0375'[i],(u[-1]/2,v[-1]/2),.036,ink=(.03,.02,.02),r=r) if a.shape[1]>24 else a,res=1100),r=.0006) for i in range(4) for s in (1,)]; R.box((0,.495,.045),(.20,.022,.08),BRASS,r=.008,n=2)
    R.box((.15,.335,-.118),(.11,.16,.0015),V(PAPER,base=.40),r=.0005,tilt=(.36,0)); turn(R,B,yaw,(x,CT,z))
register(-3.62,3.52,pi)
# by the till: the spike with its slips, a saucer of mints, the pens; along the rest: spoons in a can, a block with a pepper mill's handle, two ashtrays, menus
R.lathe([(0,.016),(.035,.014),(.044,.006),(.044,0)],(-3.12,CT,3.60),IRON,n=26); B3((-3.12,CT+.015,3.60),(-3.12,CT+.155,3.60),.0017,CHROME,6)
for i in range(13): R.box((-3.12+rn.normal(0,.004),CT+.020+.0032*i,3.60+rn.normal(0,.004)),(.075,.0007,.115),v_(PAPER,.08),yaw=rn.normal(0,.5),r=.0003,tilt=(rn.normal(0,.03),rn.normal(0,.03)))
R.lathe([(.056,.030),(.060,.032),(.058,.026),(.040,.008),(.026,.004),(.024,0)],(-3.02,CT,3.42),CHINA,n=32); R.lathe([(0,.010),(.040,.012),(.056,.029)][::-1],(-3.02,CT,3.42),CHINA,n=32); [R.box((-3.02+.026*np.cos(i*2.4)*((i%5)/5)**.5,CT+.018+.005*(i%3),3.42+.026*np.sin(i*2.4)*((i%5)/5)**.5),(.016,.007,.011),S('plain',.5,[(1.6,.3,.25),(1.,1.,.95)][i%2],res=200,gloss=5.,dull=.1,weave=0),yaw=i*1.1,r=.003) for i in range(14)]
R.lathe([(.042,.125),(.045,.127),(.046,.121),(.044,.006),(.040,0)],(-.02,CT,3.70),CHROME,n=30); R.lathe([(.043,.126),(.041,.02),(0,.02)],(-.02,CT,3.70),DIM_,n=26)
for i in range(9): a=i*2.4; d=np.array([np.cos(a),0,np.sin(a)]); p=np.array([-.02,CT+.02,3.70])+d*.012; J.bar(R,[p,p+[d[0]*.014,.11,d[2]*.014],p+[d[0]*.020,.155+.012*(i%3),d[2]*.020]],[.004,.005,.010],[.002,.002,.0026],J.SILVER,up=tuple(np.cross([0,1,0],d)))
R.box((-2.82,CT+.0275,3.33),(.085,.055,.085),V(BRASS,base=.13,dull=.28),r=.007,n=3); R.tube([(-2.82,CT+.055,3.33),(-2.82,CT+.075,3.33),(-2.805,CT+.215,3.325)],[.014,.010,.012],CHROME,n=14)
for x,z in ((-5.30,3.45),(2.84,3.34)): R.lathe([(.046,.026),(.052,.028),(.054,.024),(.052,.004),(.046,0)],(x,CT,z),S('plain',.06,(1.2,.75,.35),res=300,gloss=10.,dull=.06,weave=0),n=30); R.lathe([(.045,.026),(.038,.007),(0,.006)],(x,CT,z),S('plain',.03,(1.2,.75,.35),res=300,gloss=10.,dull=.06,weave=0),n=30)
for i in range(5): R.box((-5.85+.004*i,CT+.0022+.0042*i,3.40),(.17,.0036,.27),S('plain',.09,(1.7,.30,.22),res=520,gloss=3.,dull=.15,weave=7,fn=(lambda a,u,v,r:LV.write(LV.write(a,u,v,"D'Ambrosio's",(u[-1]/2,v[-1]*.30),.030,f='Lobster-Regular.ttf',ink=(.60,.46,.24),r=r),u,v,'OPEN 24 HOURS',(u[-1]/2,v[-1]*.52),.012,ink=(.60,.46,.24),r=r)) if i==4 else None),yaw=pi+.12+.03*i,r=.0012)
setup(-5.98,3.70,.0,k=2) if 0 else None; LV.mug(R,(-4.95,CT,3.36),tint=(1.,.98,.92),b=.5,yaw=.8,full=False)
# ---- the pass: a run of cold boxes at his back, a steel top, posts, the rail for the tickets, the long shelf with its lamps under it
R.tag='pass'; px0,px1,pz0,pz1=-6.40,2.98,4.64,4.98; R.box(((px0+px1)/2,CT-.018,(pz0+pz1)/2),(px1-px0,.036,pz1-pz0),STEEL,r=.006,n=16,rough=.0006); R.box(((px0+px1)/2,.60,(pz0+pz1)/2+.01),(px1-px0-.02,.94,pz1-pz0-.07),DIM_,r=.005,n=8); R.box(((px0+px1)/2,.07,(pz0+pz1)/2+.02),(px1-px0-.06,.13,pz1-pz0-.12),DARK,r=.003); n=10; w=(px1-px0-.04)/n
for i in range(n):
    x=px0+.02+w*(i+.5)
    for zf,s in ((pz0+.042,-1),(pz1-.022,1)): R.box((x,.60,zf),(w-.016,.86,.022),v_(STEEL,.07),r=.006,n=4); R.box((x+s*w*.0,.965,zf+s*.016),(w*.5,.022,.020),CHROME,r=.006,n=2)
for x in (px0+.05,-4.38,-2.62,-.30,1.05,px1-.05): R.tube([(x,CT,4.90),(x,1.90,4.90)],.0125,CHROME,n=14); R.lathe([(.0125,.022),(.026,.016),(.030,.004),(.030,0)],(x,CT,4.90),CHROME,n=20)
R.box(((px0+px1)/2,1.84,4.79),(px1-px0+.1,.045,.40),STEEL,r=.008,n=16); R.box(((px0+px1)/2,1.80,4.60),(px1-px0+.1,.055,.018),V(STEEL,base=.13),r=.005,n=16); R.tube([(px0+.05,1.545,4.685),(px1-.05,1.545,4.685)],.0085,CHROME,n=12); [R.tube([(x,1.84,4.90),(x,1.56,4.90),(x,1.545,4.86),(x,1.545,4.685)],.006,CHROME,n=8) for x in (px0+.05,-4.38,-2.62,-.30,1.05,px1-.05)]
TK=lambda k:S(('f_note','f_note2')[k%2],.50,(1.02,1.,.94),res=900,fit=True,weave=5)
for k,x in enumerate((-5.6,-4.05,-2.50,-1.28,-1.20,.52,1.95,2.72)):
    w,h=rn.uniform(.085,.10),rn.uniform(.17,.21); a=rn.normal(0,.03); n_=8; P=np.array([[(x-w/2+w*j/3+.5*a*h*i/7,1.548-h*i/7,4.672-.006*np.sin(i/7*2.2)-.0007*k%2) for j in range(4)] for i in range(n_)]); put(R,P,TK(k),(0,0,-1)); put(R,P+[0,0,.0008],V(PAPER,base=.44),(0,0,1)); R.box((x,1.546,4.676),(.022,.022,.012),CHROME,r=.003)
def heat(x,z=4.79,y=1.705,r=.082): R.lathe([(.010,.10),(.018,.095),(.020,.060),(r*.55,.050),(r*.88,.022),(r,.0),(r*1.03,-.004)],(x,y,z),V(BRASS,base=.12),n=32); R.lathe([(r,-.004),(r*.86,.018),(r*.5,.044),(0,.05)],(x,y,z),WHIT,n=28); R.lathe([(0,-.022),(.020,-.014),(.024,.006),(.012,.034)][::-1],(x,y,z),BULB(5.,(1.,.62,.28)),n=16); R.tube([(x,y+.095,z),(x,1.82,z)],.006,BRASS,n=8); lamp(x,y-.035,z,13.,(1.,.58,.25),.03)
for x in (-5.22,-3.45,-.72,.40,2.35): heat(x)
# what stands on the pass: the box with three brass handles (5, 6, 7), the coffee maker and its two pots (1, 2), cups, a toaster, pie, clean spoons
def milk(x,z):
    R.box((x,CT+.275,z),(.60,.55,.34),STEEL,r=.014,n=6,rough=.0006); R.box((x,CT+.555,z),(.61,.02,.35),STEEL,r=.008,n=5); [R.box((x+s*.28,CT+.008,z+q*.14),(.03,.016,.03),RUBBER,r=.004) for s in (-1,1) for q in (-1,1)]
    for i in (-1,0,1): R.box((x+.17*i,CT+.29,z-.180),(.050,.165,.022),V(BRASS,base=.20,dull=.22),r=.011,n=3); R.box((x+.17*i,CT+.29,z-.196),(.030,.13,.016),V(BRASS,base=.28),r=.008,n=3); R.tube([(x+.17*i,CT+.20,z-.185),(x+.17*i,CT+.175,z-.195)],.009,CHROME,n=10)
    R.box((x,CT+.075,z-.172),(.50,.012,.05),CHROME,r=.004)
milk(-2.02,4.84)
def brewer(x,z):
    R.box((x,CT+.030,z),(.46,.060,.34),STEEL,r=.010,n=4); R.box((x,CT+.27,z+.105),(.46,.44,.13),STEEL,r=.012,n=4); R.box((x,CT+.465,z-.01),(.46,.125,.34),STEEL,r=.014,n=5); R.box((x-.14,CT+.455,z-.182),(.10,.040,.004),S('plain',.10,(1.8,.25,.18),res=700,fn=lambda a,u,v,r:LV.write(a,u,v,'HOT',(u[-1]/2,v[-1]/2),.024,ink=(.6,.55,.45),r=r),weave=0),r=.001); [R.lathe([(0,-.010),(.010,-.008),(.011,0)][::-1],(x+.06+.05*i,CT+.455,z-.182),[S('plain',1.6,(1.,.2,.08),kind='glow',res=200),CHROME,CHROME][i],n=14,axis='z') for i in range(3)]
    for s in (-1,1):
        X=x+s*.115; Z=z-.055; R.lathe([(0,.006),(.070,.006),(.074,.002),(.074,0)],(X,CT+.060,Z),BLK,n=34); R.lathe([(.046,CT+.395),(.058,CT+.390),(.058,CT+.355),(.030,CT+.350)][::1],(X,0,Z),BLK,n=26)
        y=CT+.067; COF=S('plain',.012,(1.9,.85,.35),res=300,gloss=14.,dull=.05,weave=0); R.lathe([(.056,.105),(.070,.090),(.080,.060),(.080,.030),(.070,.008),(.062,0)],(X,y,Z),COF,n=36); R.lathe([(.040,.150),(.042,.140),(.056,.105)],(X,y,Z),S('plain',.05,(1.2,1.,.85),res=300,gloss=14.,dull=.05,weave=0),n=36); R.lathe([(0,.166),(.030,.165),(.044,.158),(.045,.146),(.041,.142)],(X,y,Z),BLK,n=30); R.lathe([(.082,.052),(.084,.050),(.084,.040),(.082,.038)],(X,y,Z),CHROME,n=36); R.tube([(X,y+.150,Z-.040),(X,y+.150,Z-.095),(X,y+.120,Z-.112),(X,y+.060,Z-.108),(X,y+.045,Z-.082)],[.008,.009,.010,.009,.007],BLK,n=10)
brewer(1.50,4.82)
def toaster(x,z,yaw=0.):
    B=len(R.L); R.box((0,.10,0),(.30,.18,.18),CHROME,r=.036,n=5); R.box((0,.012,0),(.28,.024,.16),BLK,r=.005); [R.box((0,.1895,s*.035),(.22,.003,.022),DARK,r=.0008) for s in (-1,1)]; R.box((.156,.11,0),(.014,.02,.035),BLK,r=.004); turn(R,B,yaw,(x,CT,z))
toaster(-3.52,4.80); toaster(2.55,4.80,.06)
for i in range(7): R.lathe([(.036,.072),(.040,.074),(.040,.070),(.034,.030),(.022,.006),(.020,0)],(-5.05+.092*i,CT,4.72),CHINA,n=26); R.lathe([(.037,.072),(.031,.03),(0,.012)],(-5.05+.092*i,CT,4.72),CHINA,n=22); R.tube([(-5.05+.092*i,CT+.058,4.72-.037),(-5.05+.092*i,CT+.056,4.72-.062),(-5.05+.092*i,CT+.030,4.72-.062),(-5.05+.092*i,CT+.022,4.72-.034)],.0042,CHINA,n=7)
for i in range(6): R.lathe([(.036,.072),(.040,.074),(.040,.070),(.034,.030),(.022,.006),(.020,0)],(-4.98+.092*i,CT,4.86),CHINA,n=26); R.lathe([(.037,.072),(.031,.03),(0,.012)],(-4.98+.092*i,CT,4.86),CHINA,n=22)
dishes(-5.45,CT,4.82,.085,14); dishes(-5.72,CT,4.82,.085,9); dishes(-.62,CT,4.82,.13,12); dishes(-.33+.02,CT,4.81,.11,16) if 0 else None; dishes(.18,CT,4.81,.11,7)
for x in (.52,.66,.80): R.lathe([(.034,.15),(.037,.152),(.038,.147),(.036,.006),(.033,0)],(x,CT,4.84),CHROME,n=24); R.lathe([(.035,.151),(.033,.02),(0,.02)],(x,CT,4.84),DIM_,n=20); [J.bar(R,[(x+.014*np.cos(a),CT+.02,4.84+.014*np.sin(a)),(x+.022*np.cos(a),CT+.20+.01*(k%3),4.84+.022*np.sin(a))],[.005,.014],.002,J.SILVER,up=(np.sin(a),.01,-np.cos(a))) for k,a in enumerate(np.arange(8)*.79)]
LV.packed(R,(-4.05,4.82),(.26,.16,.20),yaw=.1,y=CT); [LV.tin(R,(-1.42+.11*i,CT,4.84),r=.048,h=.13,tint=[(1.5,.4,.3),(.5,.9,.6),(1.2,1.,.5)][i],b=.12,say=['COFFEE','TEA','COCOA'][i]) for i in range(3)]
# on the long shelf: glasses upside down, cups, pitchers, tins, a fan that is off
x=px0+.12
while x<px1-.2:
    k=rn.random(); y=1.863
    if k<.30:
        m=int(rn.integers(4,8))
        for i in range(m):
            for z in (4.72,4.81,4.89): R.lathe([(0,.128),(.030,.128),(.033,.124),(.037,.004),(.036,0)],(x+.084*i,y,z),CLEAR,n=18)
        x+=.084*m+.06
    elif k<.52: n_=int(rn.integers(10,26)); dishes(x+.13,y,4.80,.125,n_); x+=.29
    elif k<.66: pot(x+.13,y,4.80,.11,rn.uniform(.13,.20),lid=rn.random()<.6); x+=.30
    elif k<.80: [LV.tin(R,(x+.06+.125*i,y,4.79),r=.055,h=.15,tint=tuple(rn.uniform(.5,1.5,3)),b=.10) for i in range(3)]; x+=.40
    elif k<.90: R.lathe([(.060,.24),(.064,.243),(.064,.236),(.070,.15),(.078,.06),(.070,.006),(.064,0)],(x+.10,y,4.80),CHROME,n=34); R.lathe([(.061,.24),(.05,.05),(0,.05)],(x+.10,y,4.80),DIM_,n=26); R.tube([(x+.16,y+.21,4.80),(x+.215,y+.19,4.80),(x+.215,y+.09,4.80),(x+.175,y+.06,4.80)],.008,CHROME,n=9); x+=.27
    else: T.carton(R,(x+.15,4.80),(.27,.19,.25),yaw=rn.normal(0,.06),y=y); x+=.33
