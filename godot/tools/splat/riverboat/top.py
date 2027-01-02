# top.py: her roof with its iron rail, the pilothouse, the two stacks, the neon on its frame, the red wheel at her stern
R.tag='roof'; f=planked(.62,.010,'h',.10)
for x0,x1 in zip(np.linspace(-6.95,6.95,4)[:-1],np.linspace(-6.95,6.95,4)[1:]):
    for z0,z1 in zip(np.linspace(-11.95,12.40,5)[:-1],np.linspace(-11.95,12.40,5)[1:]): put(R,[[(x,YR+.10-.05*(abs(x)/7)**2,z) for x in np.linspace(x0,x1,3)] for z in (z0,z1)],V(TAR,fn=f),(0,1,0),w=x1-x0,h=z1-z0)
R.tag='trim'; RT=[(-6.95,-11.95),(-6.95,12.40),(6.95,12.40),(6.95,-11.95),(-6.95,-11.95)]
edge(YR-.20,.20,RT,TRIM,t=.07); edge(YR-.02,.10,RT,TRIM,t=.20); edge(YR-.30,.10,[(x*.985,z*.99) for x,z in RT],TRIM,t=.10)
R.tag='rail'
for p,q in zip(RT[:-1],RT[1:]):                            # a light iron rail, a lamp on each corner
    p,q=np.array(p)*.985,np.array(q)*.985; L=np.hypot(*(q-p)); n=int(L/.46); g=lambda u,y:np.array([*(p+(q-p)*u),y])[[0,2,1]]
    for y,r_ in ((YR+.88,.022),(YR+.52,.013),(YR+.20,.013)): B3(g(0,y),g(1,y),r_,PIPE,8)
    for i in range(n+1): B3(g(i/n,YR+.06),g(i/n,YR+.90),.020 if i%5==0 else .010,PIPE,7)
    for i in range(0,n+1,5): R.lathe([(0,.045),(.03,.03),(.036,0),(.02,-.03)],g(i/n,YR+.92),PIPE,n=10)
for x,z in ((-6.84,-11.76),(-6.84,12.2),(6.84,12.2),(6.84,-11.76)): lantern((x,YR+1.16,z),w=8.,k=1.05)
# ---- the pilothouse: windows all round on a low wall, a hipped tin roof, a ball on a pole; inside it the wheel
PZ,PW_,PL,PY=-4.3,2.15,2.05,YR+1.15; PC=[(-PW_,PZ+PL),(PW_,PZ+PL),(PW_,PZ-PL),(-PW_,PZ-PL)]; R.tag='pilot'
for i in range(4):
    a,b=PC[i],PC[(i+1)%4]; W_=(a,b); L=fr(*W_)[4]; lap(W_,0,L,YR+.08,PY+.86,(),.14,.014); R.tag='pilot'; bx(R,W_,L/2,PY-.02,L+.30,.07,.30,.06,TRIM,r=.014,n=4); R.tag='pilot'; bx(R,W_,L/2,PY+.90,L+.12,.06,.14,.03,TRIM,r=.014,n=4); bx(R,W_,L/2,PY+2.42,L+.10,.22,.12,.0,TRIM,r=.01,n=4); bx(R,W_,L/2,PY+.06,L+.06,.12,.05,.02,TRIM,r=.01)
    for s in (0,L): bx(R,W_,s,PY+1.25,.15,2.5,.15,.0,TRIMX,r=.012)
    n=4
    for k in range(1,n): bx(R,W_,L*k/n,PY+1.62,.10,1.42,.09,.0,TRIMX,r=.008)
    for k in range(n):
        m=L*(k+.5)/n; ww=L/n-.10; R.tag='sash'
        for s in (-1,1): bx(R,W_,m+s*(ww/2-.02),PY+1.62,.045,1.38,.045,-.01,MAHOGX,r=.004)
        for y in (PY+.95,PY+1.62,PY+2.29): bx(R,W_,m,y,ww,.040,.040,-.01,MAHOG,r=.004)
        bx(R,W_,m,PY+1.62,.020,1.34,.03,-.01,MAHOGX,r=.003); R.flat(pt(W_,m-ww/2,PY+2.30,-.01),E3(W_)[0]*ww,[0,-1.34,0],PANE); R.tag='pilot'
R.flat((-PW_,PY+.02,PZ-PL),(2*PW_,0,0),(0,0,2*PL),PLANK); put(R,[[(x,PY+2.50,z) for x in (-PW_,PW_)] for z in (PZ-PL,PZ+PL)],CEIL,(0,-1,0))
R.tag='roof'; ev=PW_+.42; el=PL+.42; rh=.95; rl=.55; A=np.array([(-ev,PY+2.55,PZ+el),(ev,PY+2.55,PZ+el),(ev,PY+2.55,PZ-el),(-ev,PY+2.55,PZ-el)]); t0,t1=np.array((-.0,PY+2.55+rh,PZ+rl)),np.array((.0,PY+2.55+rh,PZ-rl)); TINR=S('w_roof',.11,(1.,1.,.98),res=420,gloss=5.,dull=.24,fn=planked(.42,.012,'v',.10),weave=0)
for q,o in (((A[0],A[1],t0,t0),(0,.5,1)),((A[2],A[3],t1,t1),(0,.5,-1)),((A[1],A[2],t1,t0),(1,.5,0)),((A[3],A[0],t0,t1),(-1,.5,0))): put(R,[[q[3]*(1-u)+q[3]*u if 0 else q[3]+(q[2]-q[3])*u for u in np.linspace(0,1,5)],[q[0]+(q[1]-q[0])*u for u in np.linspace(0,1,5)]],TINR,o,w=4.9,h=2.5)
for a,b in ((A[0],t0),(A[1],t0),(A[2],t1),(A[3],t1),(t0,t1)): B3(a+[0,.02,0],b+[0,.02,0],.035,TINR,7)
for i in range(4): beam(R,A[i]-[0,.05,0],A[(i+1)%4]-[0,.05,0],.12,.07,TRIM,r=.02)
put(R,[[(x,PY+2.50,z) for x in (-ev,ev)] for z in (PZ-el,PZ+el)],CEIL,(0,-1,0)); R.lathe([(0,.95),(.05,.93),(.09,.86),(.05,.79),(.02,.76),(.02,.20),(.05,.14),(.08,.02),(.10,0)],(0,PY+2.55+rh,PZ),BRASS,n=18)
R.tag='room'; R.lathe([(.05,1.0),(.06,.5),(.09,.02),(.10,0)],(0,PY+.02,PZ-.9),MAHOG,n=14); wh=np.array([0,PY+1.25,PZ-.9]); a=np.linspace(0,2*pi,33); R.tube([wh+[.50*np.cos(x),.50*np.sin(x),.02] for x in a],.028,MAHOG,n=8)
for k in range(8): x=k*pi/4; B3(wh+[.07*np.cos(x),.07*np.sin(x),.02],wh+[.66*np.cos(x),.66*np.sin(x),.02],.016,MAHOG,7)
for x,z in ((-.9,.8),(.9,.8),(0,-.3)): R.tag='lamp'; R.lathe([(.03,.10),(.11,.02),(.10,0)],(x,PY+2.12,PZ+z),GLOWS(1.6),n=14); B3((x,PY+2.2,PZ+z),(x,PY+2.5,PZ+z),.008,BRASS,6); light((x,PY+2.05,PZ+z),16.,r=.09)
for s in (-1,1):                                            # two little tin chimneys and a lamp on the roof behind it, a bell on its frame
    R.tag='stack'; R.lathe([(.16,.62),(.20,.58),(.13,.50),(.13,0)],(s*2.9,YR+.1,-7.6),IRON,n=16)
B3((-.5,YR+.1,-.9),(-.5,YR+1.55,-.9),.045,TRIM,8); B3((.5,YR+.1,-.9),(.5,YR+1.55,-.9),.045,TRIM,8); B3((-.6,YR+1.55,-.9),(.6,YR+1.55,-.9),.05,TRIM,8); R.lathe([(.02,.34),(.10,.31),(.15,.20),(.17,.08),(.24,.0),(.22,-.01)],(0,YR+1.12,-.9),BRASS,n=26); lantern((1.9,YR+1.5,-7.9),w=7.,foot=YR+.1)
# ---- the stacks: plated, banded, their tops opened out like a flower
R.tag='stack'; SZ=3.3
for x in (-2.25,2.25):
    b,h=YR+.10,6.15; R.lathe([(.40,h),(.40,h*.66),(.415,h*.655),(.415,h*.645),(.41,h*.64),(.41,h*.33),(.425,h*.325),(.425,h*.315),(.42,h*.31),(.42,.30),(.50,.26),(.62,.10),(.64,0)],(x,b,SZ),V(HULL,base=.030),n=32)
    for y in (h*.33,h*.66,h*.93): R.lathe([(.42,.05),(.45,.045),(.45,-.045),(.42,-.05)],(x,b+y,SZ),V(RUST,base=.05),n=32)
    R.lathe([(.56,.34),(.58,.30),(.50,.16),(.42,.04),(.41,0)],(x,b+h,SZ),V(HULL,base=.03),n=32); R.lathe([(.36,0),(.44,.16),(.53,.32),(.56,.34)],(x,b+h,SZ),V(DARK,base=.006),n=32); R.lathe([(0,.05),(.38,.05)][::1],(x,b+h-.3,SZ),DARK,n=20)
    for i in range(12):
        a=i*pi/6; d=np.array([np.sin(a),0,np.cos(a)]); s=np.array([np.cos(a),0,-np.sin(a)]); c=np.array([x,b+h,SZ]); up=np.array([0,1.,0]); V_=np.array([[c+d*(.545+.10*t**1.6)+up*(.26+.36*t)+s*w*(.135*(1-.15*t)*np.sqrt(max(0,1-t**2.6))) for w in (-1,-.3,.3,1)] for t in np.linspace(1,0,6)]); put(R,V_,V(HULL,base=.032),d); put(R,V_-d*.014,V(DARK,base=.01),-d)
    for a in (.8,2.4,3.9,5.5): B3((x+.42*np.sin(a),b+h*.80,SZ+.42*np.cos(a)),(x+2.6*np.sin(a),YR+.12,SZ+3.4*np.cos(a)),.007,IRON,5)
B3((-1.85,YR+4.4,SZ),(1.85,YR+4.4,SZ),.045,IRON,10)
# ---- the neon: her name in one red tube on a wire ground in an iron frame, to the lot and to the river
GL={'D':(.66,[[(.20,.94),(.17,.5),(.12,.07),(.02,.02),(-.03,.10),(.08,.12),(.28,.0),(.50,.10),(.62,.42),(.56,.78),(.36,.98),(.10,1.02),(-.06,.94),(-.05,.83)]]),"'":(.07,[[(-.10,1.06),(-.13,.86)]]),
 'A':(.56,[[(-.04,.06),(.02,-.01),(.11,.10),(.28,.58),(.41,1.03)],[(.41,1.03),(.42,.5),(.44,.08),(.50,.01),(.58,.12)],[(.13,.37),(.27,.32),(.45,.38)]]),'m':(.54,[[(.0,.12),(.05,.37),(.085,.40),(.09,.2),(.08,.0),(.12,.25),(.20,.41),(.255,.36),(.25,.0),(.29,.26),(.37,.41),(.43,.35),(.43,.06),(.48,.01),(.54,.12)]]),
 'b':(.35,[[(.0,.12),(.08,.45),(.15,.86),(.13,1.0),(.07,.92),(.06,.5),(.07,.08),(.14,.0),(.24,.06),(.27,.22),(.22,.36),(.16,.33),(.24,.30),(.35,.35)]]),'r':(.31,[[(.0,.35),(.05,.40),(.09,.47),(.12,.39),(.20,.38),(.19,.12),(.24,.01),(.31,.12)]]),
 'o':(.36,[[(.0,.12),(.09,.33),(.19,.41),(.10,.37),(.05,.18),(.11,.02),(.22,.03),(.28,.2),(.22,.38),(.18,.35),(.26,.31),(.36,.35)]]),'s':(.29,[[(.0,.35),(.08,.40),(.13,.48),(.15,.34),(.22,.18),(.19,.03),(.09,.0),(.03,.06),(.16,.01),(.29,.12)]]),'i':(.20,[[(.0,.12),(.07,.40),(.08,.12),(.12,.01),(.20,.12)],[(.105,.57),(.115,.60)]])}
def written(say):
    """her name as the glass bender bent it: every letter runs into the next"""
    x=0; S_=[]
    for c in say:
        w,st=GL[c]
        for q in st: S_.append(np.array(q,float)+[x,0])
        x+=w
    out=[]
    for q in S_:
        if out and np.linalg.norm(out[-1][-1]-q[0])<.03: out[-1]=np.concatenate([out[-1],q[1:]])
        else: out.append(q)
    def smooth(q):
        if len(q)<3: return q
        p=np.concatenate([[2*q[0]-q[1]],q,[2*q[-1]-q[-2]]]); t=np.linspace(0,1,8)[:-1,None]; r=[.5*(2*p[i]+(p[i+1]-p[i-1])*t+(2*p[i-1]-5*p[i]+4*p[i+1]-p[i+2])*t**2+(3*p[i]-p[i-1]-3*p[i+1]+p[i+2])*t**3) for i in range(1,len(p)-2)]; return np.concatenate(r+[q[-1:]])
    return [np.stack([q[:,0]+.20*q[:,1],q[:,1]],1) for q in map(smooth,out)],x+.1
RUN,tw=written("D'Ambrosio's")
NZ,NL,NH_,NY=1.85,6.9,2.05,YR+.95; cap=6.1/tw; tw=6.1
for s,X in ((-1,-6.45),(1,6.45)):
    R.tag='neon'
    for z in (NZ-NL/2,NZ+NL/2): B3((X,YR+.05,z),(X,NY+NH_+.05,z),.045,IRON,12); B3((X,NY+NH_,z),(X-s*-1.9*-1,YR+.1,z),.022,IRON,8)
    for y in (NY,NY+NH_): B3((X,y,NZ-NL/2),(X,y,NZ+NL/2),.040,IRON,12)
    bd=V(IRON,base=.010,res=160); R.box((X-s*.05,NY+NH_/2,NZ),(.03,NH_-.10,NL-.12),bd,r=.006)
    for z in np.linspace(NZ-NL/2,NZ+NL/2,8)[1:-1]: R.box((X-s*.085,NY+NH_/2,z),(.05,NH_,.05),IRON,r=.006)
    runs=[(q*cap-[tw/2,0]) for q in RUN]
    for r_ in runs:
        P=np.array([[X+s*.075,NY+.42+y,NZ+x*(1 if s<0 else -1)] for x,y in r_]); P=P[np.r_[True,np.linalg.norm(np.diff(P,axis=0),axis=1)>1e-5]]
        if len(P)>1: R.tube(P,.024,GLOWS(5.,(1.,.030,.022),300),n=8); R.tube(P,.011,GLOWS(6.,(1.,.20,.14),200),n=6)
        for i in range(0,len(P),max(4,len(P)//3)): B3(P[i],P[i]-[s*.10,0,0],.008,IRON,5)
    for z in np.linspace(NZ-2.4,NZ+2.4,6): light((X+s*.16,NY+.85,z),15.,(1.,.06,.035),.16)
SIGN=dict(pts=np.concatenate([np.concatenate([np.linspace(q[i],q[i+1],max(1,int(np.linalg.norm(q[i+1]-q[i])/.02)),endpoint=False) for i in range(len(q)-1)]) for q in runs if len(q)>1]),y=NY+.42,top=NY+NH_-.06,z=NZ,l=NL-.14,h=NH_-.12)      # where the tube runs, for the red it throws on its own board (extra.py)
# ---- the wheel: four rings of twelve arms, planks across them, an iron shaft, and the two timbers that carry it
R.tag='wheel'; WC=np.array([0,-.10,15.55]); RW=2.42; TM=S('n_board',.036,(2.2,.42,.55),res=560,gloss=5.,dull=.24,edge=.7,edge_w=.006,weave=1); TMX=V(TM,rot=1); on=lambda x,a,r_:WC+np.array([x,r_*np.sin(a),r_*np.cos(a)])
for x in (-4.1,-1.37,1.37,4.1):
    for i in range(12):
        a=i*pi/6+.13; b=a+pi/6; out=on(0,a,1)-WC; beam(R,on(x,a,.34),on(x,a,RW),.095,.075,v_(TM,.1),r=.012,up=(1,0,0)); beam(R,on(x+.055,a,2.02),on(x+.055,b,2.02),.085,.04,v_(TM,.1),r=.008,up=(1,0,0)); beam(R,on(x-.055,a,1.28),on(x-.055,b,1.28),.070,.04,v_(TM,.1),r=.008,up=(1,0,0))
        for q in (1.28,2.02): R.lathe([(0,.012),(.014,.008),(.018,0)],(0,0,0),IRON,n=6); k=R.L[-1]; k['P']=on(x+.078,a,q)+np.stack([k['P'][...,1],k['P'][...,0],-k['P'][...,2]],2)
    R.lathe([(.18,.10),(.44,.09),(.46,.07),(.46,-.07),(.44,-.09),(.18,-.10)],WC+[x,0,0],V(BRASS,base=.10),n=28,axis='x')
for i in range(12):
    a=i*pi/6+.13; d=np.array([0,np.sin(a),np.cos(a)]); t=np.array([0,np.cos(a),-np.sin(a)]); 
    for j,rr in enumerate((RW-.10,RW-.34)): 
        for x0,x1 in ((-4.45,0.),(0.,4.45)): beam(R,WC+[x0+.01,0,0]+d*rr+t*.06,WC+[x1-.01,0,0]+d*rr+t*.06,.225,.040,v_(TMX if 0 else TM,.14),r=.006,up=t)
R.lathe([(.15,4.95),(.16,4.9),(.16,-4.9),(.15,-4.95)],WC,V(IRON,base=.03),n=18,axis='x')
for s in (-1,1):
    beam(R,(s*4.95,-.40,11.9),(s*4.95,-.32,16.0),.38,.26,V(HULL,res=420),r=.02); R.box((s*4.95,-.06,15.55),(.34,.30,.62),RUST,r=.03); R.lathe([(0,.20),(.22,.19),(.26,.15),(.27,-.15)] if s>0 else [(.27,.15),(.26,-.15),(.22,-.19),(0,-.20)],WC+[s*5.05,0,0],V(BRASS,base=.14),n=26,axis='x'); B3((s*4.95,-.1,15.95),(s*4.95,3.0,12.2),.028,IRON,8); lantern((s*4.95,.42,15.98),w=10.,foot=-.12)
