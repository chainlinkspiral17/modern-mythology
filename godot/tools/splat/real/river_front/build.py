"""build.py (river_front): the river, the town and the bridge round D'Ambrosio's, built after Andy's eighteen paintings of the riverfront: the sea wall and the long wet quay with its lanterns, the shops across the street with their
red sign, streets of houses and towers behind them, oaks, the truss bridge down the river, the works that burn at night on the far side, the wooded island off her bow, barges, buoys (draft 1, 2027-01-02).
The boat herself, her dock and the near lot (x -41.5..-19, z -30..30) are a finer set of their own that stands in this one: tools/splat/riverboat.
Measures: v5_riverfront's: x east over the river, z south, the lot at 0, the river at -2.5.   python3 build.py OUT.real.bin"""
import sys,os,json
HERE=os.path.dirname(os.path.abspath(__file__)); W_=open(os.path.join(HERE,'..','river_wharf','build.py')).read().split('# ---- the wharf')[0]
__file__=os.path.join(HERE,'..','river_wharf','build.py'); exec(W_.replace('LEVEL=-5.55','LEVEL=-2.5').replace('QY=-2.6','QY=0.'))
BRICK.extend([(.14,.11,.09),(.09,.075,.07)]); R=np.random.default_rng(58); NE_=(1.,.08,.05); AM=(1.,.50,.16)
up=np.array([0,1.,0])
def beard(c,s,n,l,seed):
    """grey moss: thin threads in bunches, each bunch its own length"""
    r=np.random.default_rng(seed); a=r.uniform(0,2*pi,n); k=r.uniform(.15,1.,n)**.5; o=np.stack([c[0]+np.cos(a)*k*s[0],c[1]+r.uniform(-.1,.3,n),c[2]+np.sin(a)*k*s[2]],1); ll=l*r.uniform(.3,1.5,n); m=5; o=np.repeat(o,m,0)+r.normal(0,.07,(n*m,3)); ll=np.repeat(ll,m)*r.uniform(.5,1.1,n*m); w=r.uniform(.012,.035,n*m); t=r.uniform(0,pi,n*m); e=np.stack([np.cos(t),0*t,np.sin(t)],1)*w[:,None]; q=o-np.stack([r.normal(-.04,.05,n*m),ll,r.normal(-.02,.05,n*m)],1); mid=(o+q)/2+r.normal(0,.03,(n*m,3)); cc=np.array((.060,.056,.040))*r.uniform(.55,1.25,(n*m,1)); hn=np.stack([np.cos(t*2),0*t+.25,np.sin(t*2)],1)      # they hang: light comes to them from the side, whether one looks up at them or down
    quad(np.stack([o-e,o+e,mid+e*.9,mid-e*.9],1),cc,'leaf',n=hn); quad(np.stack([mid-e*.9,mid+e*.9,q,q],1),cc*.9,'leaf',n=hn)
moss=lambda c,s,n,l,seed: beard(c,s,max(1,int(n*.34)),l*.8,seed)
# ---- the quay: from far down the river up to her, on past her bow, and round the bend to the north shore
WL=[(-64,430),(-34,300),(-19,178),(-19,30),(-19,-30),(-19,-118),(-6,-156),(36,-190),(120,-216),(230,-262)]; at,dr,L=line(WL); inn=lambda t:np.array([dr(t)[1],-dr(t)[0]]); S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.array(WL,float),axis=0),axis=1))]; GAP=(S[3],S[4])
def along(t0,t1,o0,o1,y0,y1,c,k,step=4.,vary=.12):
    t=np.arange(t0,t1+step,step).clip(t0,t1); G=[[p3(at(a)+inn(a)*o0,y0),p3(at(b)+inn(b)*o0,y0),p3(at(b)+inn(b)*o1,y1),p3(at(a)+inn(a)*o1,y1)] for a,b in zip(t[:-1],t[1:]) if b-a>.01]; quad(G,np.array(c)*R.uniform(1-vary,1+vary,(len(G),1)),k)
for a,b in ((0,GAP[0]),(GAP[1],L)):
    along(a,b,0,0.,LEVEL-1.5,-.05,(.050,.042,.034),'iron',.32,.35); along(a,b,-.12,.36,.10,.11,(.10,.085,.065),'stone',3.,.15); along(a,b,-.12,-.12,-.02,.10,(.085,.07,.055),'stone',3.,.2)
    along(a,b,.36,2.2,.02,.04,(.062,.058,.050),'wet',2.,.16); along(a,b,2.2,2.4,.04,.16,(.13,.12,.10),'stone',3.,.1); along(a,b,2.4,2.4,.0,.16,(.12,.11,.09),'stone',3.,.1); along(a,b,2.4,22.6,.0,.0,(.028,.028,.031),'wet',4.,.06)
    for y in (-.62,-1.75): P=np.array([p3(at(t)-inn(t)*.16,y) for t in np.arange(a,b+.1,4.)]); rod(P[:-1],P[1:],.12,(.045,.037,.030),n=4)
    for t in np.arange(a+1.5,b,6.1): q=at(t)-inn(t)*.42; rod(p3(q,LEVEL-1),p3(q,-.25),.16,(.040,.033,.026),n=8)
    T_=np.arange(a,b+.1,2.); P=np.array([p3(at(t)+inn(t)*.32,1.05) for t in T_]); rod(P[:-1],P[1:],.030,(.060,.050,.040),n=6); rod(P-[0,1.03,0],P,.028,(.060,.050,.040),n=5); rod(P[:-1]-[0,.5,0],P[1:]-[0,.5,0],.024,(.060,.050,.040),n=5)
    for i,t in enumerate(np.arange(a+6,b-3,8.6)): q=at(t)+inn(t)*1.9; rod(p3(q,0),p3(q,2.5),[.05],(.02,.02,.02),n=6); lamp(p3(q,2.78),.34,1.1,AM,1.); rod(p3(q,2.92),p3(q,3.05),.12,(.02,.02,.02),n=6)
    for t in np.arange(a+14,b-6,26.): q=at(t)+inn(t)*12.; rod(p3(q,0),p3(q,7.6),.10,(.045,.040,.034),n=6); rod(p3(q,7.5),p3(q+inn(t)*1.6,7.75),.05,(.045,.040,.034)); lamp(p3(q+inn(t)*1.6,7.6),.55,1.7,(1.,.50,.16),1.)
along(0,L,22.6,24.4,.10,.12,(.028,.032,.020),'ground',4.,.2); along(0,L,24.4,26.,.12,.12,(.080,.074,.062),'wet',2.5,.14); along(0,L,26.,26.,-.02,.12,(.11,.10,.085),'stone',4.,.1); along(0,L,26.,36.,-.02,-.02,(.026,.026,.029),'wet',4.,.05); along(0,L,36.,36.,-.02,.12,(.11,.10,.085),'stone',4.,.1); along(0,L,36.,40.,.12,.12,(.080,.074,.062),'wet',2.5,.14); along(0,L,40.,66.,.12,.15,(.030,.030,.030),'wet',5.,.1); along(0,L,66.,330.,.15,7.,(.034,.036,.026),'ground',9.,.2)
along(0,L,30.9,31.1,-.01,-.01,(.22,.17,.07),'ground',6.,.2)
for i,t in enumerate(np.arange(5,L,17.)):                                                                 # the street's lamps and its wires
    q=at(t)+inn(t)*(25.3 if i%2 else 36.8); s=1 if i%2 else -1; rod(p3(q,0),p3(q,7.8),.095,(.045,.040,.034),n=6); e=q+inn(t)*1.7*s; rod(p3(q,7.7),p3(e,7.95),.05,(.045,.040,.034)); lamp(p3(e,7.8),.50,1.6,(1.,.50,.16),1.)
PL=[t for t in np.arange(2,L,24.)]; X_=[p3(at(t)+inn(t)*23.6,0.) for t in PL]; up=np.array([0,1.,0])
for t,o in zip(PL,X_):
    e=p3(inn(t),0.); rod(o,o+up*10.,.13,(.040,.033,.027),n=7); [rod(o+up*y-e*l,o+up*y+e*l,.055,(.040,.033,.027),n=4) for y,l in ((9.5,1.25),(8.7,1.0))]
for (t0,a),(t1,b) in zip(list(zip(PL,X_))[:-1],list(zip(PL,X_))[1:]):
    u=np.linspace(0,1,9); [rod(P[:-1],P[1:],.014,(.02,.02,.02),n=3) for y,l in ((9.6,-1.2),(9.6,-.4),(9.6,.5),(9.6,1.2),(8.8,-.9),(8.8,.9)) for P in [a+(b-a)*u[:,None]+up*(y-.9*4*u*(1-u))[:,None]+np.stack([p3(inn(t0)*(1-k)+inn(t1)*k,0.)*l for k in u])]]
# ---- what stands across the street from her
def shop(z0,z1,o,d,h,sign=None,col=(.16,.12,.09)):
    """a long low front to the quay (x = -19-o), lit from end to end behind its panes"""
    x=-19-o; cz=(z0+z1)/2; w=z1-z0; yaw=pi/2; box((x-d/2,.12,cz),(w,h,d),yaw,col,'stone',own=5.,roof='roof',rcol=(.03,.03,.032)); n=max(2,int(w/2.6)); g=w/n
    for i in range(n):
        a=z0+(i+.10)*g; b=z0+(i+.90)*g; lit=R.random()<.9; c=np.array((.95,.60,.26))*R.uniform(.55,1.05); quad([[[x+.06,.75,b],[x+.06,.75,a],[x+.06,2.9,a],[x+.06,2.9,b]]],c if lit else (.03,.03,.03),'glow' if lit else 'iron')
        if lit: lamp((x+.5,1.9,(a+b)/2),.55,.45,(1.,.64,.28),1.6)
        for k in (.10,.37,.63,.90): rod([x+.10,.7,z0+(i+k)*g],[x+.10,2.95,z0+(i+k)*g],.035,(.05,.04,.03),n=4)
        for _ in range(3): q=R.uniform(a+.2,b-.6); hh=R.uniform(.5,1.5); quad([[[x+.08,.78,q+R.uniform(.25,.7)],[x+.08,.78,q],[x+.08,.78+hh,q],[x+.08,.78+hh,q+.4]]],(.10,.055,.03),'iron')      # what stands in the window
    box((x+1.1,3.15,cz),(w+1.,.32,2.4),yaw,(.20,.16,.12),'stone'); rod([x+.5,.1,z0],[x+2.1,3.1,z0],.05,(.05,.05,.05)); [rod([x+2.1,.1,z],[x+2.1,3.1,z],.055,(.06,.055,.05)) for z in np.linspace(z0,z1,max(3,int(w/6)))]
    if sign is not None:
        for y in (3.62,3.90): rod([x+2.34,y,z0-.4],[x+2.34,y,z1+.4],.045,np.array(sign),'glow',n=5)
        for z in np.arange(z0,z1+.1,2.6): lamp((x+2.5,3.76,z),.75,.55,NE_,1.8)
shop(-38,-4,46.,15.,5.,sign=(1.,.06,.03)); shop(10,24,47.,11.,4.6); shop(44,70,46.,13.,5.4,col=(.14,.10,.08)); shop(-74,-50,47.,13.,4.8,sign=None,col=(.18,.15,.12)); shop(92,116,46.,12.,5.,sign=(1.,.55,.15))
x_,z_=-58.,-43.; rod([x_,0,z_],[x_,11.5,z_],.22,(.09,.085,.08),n=8); box((x_,11.3,z_),(6.2,2.4,.5),pi/2,(.30,.27,.24),'stone'); [box((x_+.28,y,z_),(5.8,.34,.06),pi/2,(.32,.03,.02),'stone') for y in (11.55,12.9)]; lamp((x_+1.,12.4,z_),1.,.35,NE_,.6)
for z,w,h,o in ((-26,20,8.5,74),(4,15,14.6,66),(32,18,8.2,62),(-54,17,11.5,70),(78,20,8.,64),(-86,18,8.,62),(-106,16,11.,66),(124,19,8.,62),(150,20,11.,66)): house(-19-o,.2,z,pi/2,w,h,13.,1 if z in (-22,32,-86) else 2)
t=8.
while t<L-8:
    w=R.uniform(9,17); q=at(t+w/2); d=dr(t); yaw=np.arctan2(-d[1],d[0])+pi; near=-120<q[1]<160 and q[0]<-10
    for row in range(5):
        o=(52 if not near else 92)+row*27+R.uniform(-2,2); u=at(min(t+w/2,L))+inn(t)*o
        if R.random()<.88: house(u[0],.2+o*.02,u[1],yaw,w*R.uniform(.8,1.05),R.choice([5.5,7.,8.4,11.,13.8])*(.82+.12*row),12.,None)
        for _ in range(2): lamp(p3(at(min(t+R.uniform(0,w),L))+inn(t)*(o-R.uniform(8,13)),R.uniform(4,6.5)),.5,R.uniform(.5,1.2),(1.,.50,.16),.6)
        if R.random()<.35: v=at(t)+inn(t)*(o-9); blob(p3(v,R.uniform(4,6)),(3.,3.,3.),(.034,.046,.022),int(R.integers(1<<30)))
    t+=w+R.choice([.5,2.,6.])
for x,z,w,h,d_,li,sp in ((-178,-36,17,46,16,True,False),(-214,22,18,58,17,True,False),(-166,62,15,38,14,True,False),(-250,-84,20,62,18,True,True),(-196,-112,16,40,15,True,False),(-236,90,18,50,16,True,False),(-182,132,16,36,15,False,False),(-280,10,20,54,18,True,False),(-300,-150,18,48,16,True,False),(-150,-172,16,42,15,True,False),(-262,-196,20,56,18,True,False),(-210,196,18,44,16,True,False),(-320,80,22,66,20,True,False),(-160,8,14,31,14,True,False),(-300,170,18,46,17,True,False)): tower(x,3.,z,pi/2+R.uniform(-.1,.1),w,h,d_,li,sp)
def watertower(x,z,y,h,k=1.):
    c=np.array([x,y,z]); a4=((1,1),(1,-1),(-1,-1),(-1,1)); A=np.array([c+[3.6*k*a,0,3.6*k*b] for a,b in a4]); B=np.array([c+[2.4*k*a,h,2.4*k*b] for a,b in a4]); rod(A,B,.18*k,(.06,.055,.05)); M=(A+B)/2; [rod(p,q,.07,(.06,.055,.05),n=4) for p,q in ((M,np.roll(M,1,0)),(A,np.roll(M,1,0)),(M,np.roll(B,1,0)))]; q=np.linspace(0,2*pi,17); S_=lambda r,yy:np.stack([x+r*k*np.cos(q),np.full(17,y+yy),z+r*k*np.sin(q)],1); [quad(np.stack([a[1:],a[:-1],b[:-1],b[1:]],1),cc,'iron') for a,b,cc in ((S_(.5,h-1.),S_(3.4,h+.6),(.07,.055,.045)),(S_(3.4,h+.6),S_(3.4,h+5.),(.085,.065,.05)),(S_(3.7,h+5.),S_(.05,h+7.2),(.055,.045,.04)))]; lamp(c+[0,h+7.6,0],.5,.5,(1.,.2,.12),0)
watertower(-112,-52,1.,20); watertower(-98,44,1.,16,.8); watertower(30,-236,1.,18)
# the church up the river, where the wall bends
cx,cz=-58.,-196.; box((cx,.3,cz),(9,9,18),.35,(.20,.17,.14),'wall',own=7.); box((cx+3,.3,cz+9.),(4.6,16,4.6),.35,(.20,.17,.14),'wall',own=8.); q=np.linspace(0,2*pi,9)+.35+pi/8; t_=np.array([cx+3,16.3,cz+9]); P=np.stack([t_+[2.8*np.cos(a),0,2.8*np.sin(a)] for a in q]); T=np.repeat([t_+[0,15,0]],8,0); quad(np.stack([P[1:],P[:-1],T,T],1),(.085,.095,.090),'roof'); lamp(t_+[0,-5,3.],.8,.7,(1.,.6,.25),.4)
# trees of the quay, and the one that hangs over the south end of the lot
for i,t in enumerate(np.arange(9,L-30,10.)):
    q=at(t)+inn(t)*(23.4 if i%2 else 38.4); f=float(np.clip(34/max(np.hypot(q[0]+20,q[1]),1.),.12,.55)); oak(q[0],.1,q[1],R.uniform(6.,8.8),700+i,f,0)
oak(-22.6,.0,24.5,12.5,900,1.,2.4); oak(-25.5,.05,40.,12.5,901,.8,1.6); oak(-22.,.05,-40.,11.,902,.7,1.2); oak(-24.,.05,52.,13.,903,.5,1.2)
COL=[(.030,.032,.036),(.085,.030,.024),(.13,.11,.075),(.016,.016,.018),(.11,.10,.085),(.035,.045,.075),(.018,.018,.020),(.05,.06,.045)]; i=0
for t in np.r_[np.arange(GAP[0]-90,GAP[0]-4,3.1),np.arange(GAP[1]+5,GAP[1]+80,3.1)]:
    for o in (7.5,16.5):
        if R.random()<.42: q=at(t)+inn(t)*o; sedan(q[0],.0,q[1],0.+R.choice([0,pi])+R.normal(0,.03),COL[R.integers(len(COL))],i); i+=1
for t in np.arange(GAP[0]-60,GAP[1]+60,5.8):
    for o in (27.1,34.9):
        if R.random()<.45: q=at(t)+inn(t)*o; sedan(q[0],-.02,q[1],pi/2 if o<30 else -pi/2,COL[R.integers(len(COL))],i); i+=1
for a,b in ((GAP[0]-230,GAP[0]-60),(GAP[0]-60,GAP[1]+70),(GAP[1]+70,GAP[1]+150)):
    for o,w_ in ((29.1,1),(32.9,-1)):
        A,B=at(max(a,0))+inn((a+b)/2)*o,at(b)+inn((a+b)/2)*o; cl=(1.,.88,.66) if w_>0 else (1.,.10,.05)
        for k in range(2): CARS.append([A[0],.68,A[1],B[0],.68,B[1],float(k/2+R.uniform(0,.3)),float(w_*R.uniform(7,9.5)/np.linalg.norm(B-A)),.22,.9,*cl])
# ---- the bridge: a long truss on stone piers, its lamps, the traffic on it
def girder(a,b,deck=11.5,W=5.4,every=46.):
    a,b=np.array(a,float),np.array(b,float); Lb=np.linalg.norm(b-a); e=(b-a)/Lb; E=p3(e,0.); D=np.array([-e[1],0,e[0]]); o=p3(a,LEVEL); yaw=np.arctan2(-e[1],e[0]); I=(.085,.070,.055); box(o+E*Lb/2+up*(deck-.5),(Lb,.7,2*W),yaw,(.05,.05,.052),'iron',roof='ground',rcol=(.04,.04,.042)); s=np.arange(0,Lb+.1,5.75); pt=lambda s,y,d:o+E*s[:,None]+up*y+D*d
    for d in (-W,W):
        for y,r in ((deck-.3,.20),(deck-4.6,.24)): rod(pt(s[:-1],y,d),pt(s[1:],y,d),r,I,n=4)
        rod(pt(s,deck-.3,d),pt(s,deck-4.6,d),.13,I,n=4); rod(pt(s[:-1:2],deck-4.6,d),pt(s[1::2][:len(s[:-1:2])],deck-.3,d),.13,I,n=4); rod(pt(s[1:-1:2],deck-.3,d),pt(s[2::2][:len(s[1:-1:2])],deck-4.6,d),.13,I,n=4); rod(pt(s[:-1],deck+1.,d),pt(s[1:],deck+1.,d),.05,I,n=4); rod(pt(s,deck-.2,d),pt(s,deck+1.,d),.04,I,n=3)
    rod(pt(s,deck-4.6,-W),pt(s,deck-4.6,W),.10,I,n=4)
    for t in np.arange(every*.5,Lb,every): box(o+E*t-up*2.,(3.4,deck-2.6,2*W+1.6),yaw,(.080,.072,.060),'stone'); box(o+E*t+up*(deck-5.2),(4.4,.8,2*W+2.4),yaw,(.095,.085,.07),'stone')
    for i,t in enumerate(np.arange(4,Lb,11.5)): d=W*(1 if i%2 else -1); rod(o+E*t+up*deck+D*d,o+E*t+up*(deck+6.)+D*d,.07,I,n=4); lamp(o+E*t+up*(deck+6.1)+D*d*.8,.55,1.35,(1.,.50,.16),1.)
    for d,w,cl in ((-2.6,1,(1.,.90,.72)),(2.6,-1,(1.,.10,.05))):
        for k in range(6): p,q=o+up*(deck+.85)+D*d,o+E*Lb+up*(deck+.85)+D*d; CARS.append([*map(float,p),*map(float,q),float((k+R.uniform(0,.7))/6),float(w*R.uniform(11,14)/Lb),.30 if w>0 else .25,1. if w>0 else .7,*cl])
girder((-150,128),(330,206))
# ---- the far side: trees down to the water, a few lamps, and the works
WE=[(262,-300),(238,-160),(226,-40),(232,70),(222,180),(250,430)]; at2,dr2,L2=line(WE); in2=lambda t:np.array([dr2(t)[1],-dr2(t)[0]])
def along2(o0,o1,y0,y1,c,k,step=8.,vary=.25):
    t=np.arange(0,L2+step,step).clip(0,L2); quad([[p3(at2(a)+in2(a)*o0,y0),p3(at2(b)+in2(b)*o0,y0),p3(at2(b)+in2(b)*o1,y1),p3(at2(a)+in2(a)*o1,y1)] for a,b in zip(t[:-1],t[1:]) if b-a>.01],np.array(c),k)
along2(-4,1,LEVEL-.6,LEVEL+.5,(.040,.034,.024),'ground'); along2(1,240,LEVEL+.5,LEVEL+4.,(.028,.032,.020),'ground')
for i,t in enumerate(np.arange(3,L2,6.5)):
    for o in (R.uniform(2,6),R.uniform(14,22)): q=at2(min(t+R.uniform(-2,2),L2))+in2(t)*o; h=R.uniform(9,16)*(1.15 if o>10 else 1.); [blob(p3(q+R.normal(0,2.2,2),LEVEL+h*k),(R.uniform(3.,4.8),R.uniform(2.6,3.8),R.uniform(3.,4.8)),(.022,.030,.014),int(R.integers(1<<30)),(10,7)) for k in (.35,.62,.85)]; leaves(p3(q,LEVEL+h*.72),(5.,h*.32,5.),260,1.1,(.030,.040,.018),4000+i*2+int(o>10)); rod(p3(q,LEVEL),p3(q,LEVEL+h*.5),.3,(.03,.025,.02))
for t in np.arange(12,L2,27.): q=at2(t)-in2(t)*.5; rod(p3(q,LEVEL),p3(q,LEVEL+4.6),.07,(.03,.03,.03)); lamp(p3(q,LEVEL+4.7),.48,1.1,(1.,.50,.16),1.)
def works(x,z,seed,k=1.):
    """a refinery by night: columns, stacks, pipes, and lamps on every landing"""
    r=np.random.default_rng(seed); y=LEVEL+3; cyl=lambda px,pz,ra,h,c=(.085,.08,.075):[quad(np.stack([a[1:],a[:-1],b[:-1],b[1:]],1),c,'iron') for q in [np.linspace(0,2*pi,13)] for a,b in [[np.stack([px+ra*s*np.cos(q),np.full(13,yy),pz+ra*s*np.sin(q)],1) for s,yy in ((1.,y),(.94,y+h))]]]
    for i in range(26):
        px,pz=x+r.normal(0,34)*k,z+r.normal(0,44)*k; h=r.choice([12,18,26,34])*r.uniform(.85,1.15); ra=r.uniform(1.,2.6); cyl(px,pz,ra,h)
        for yy in np.arange(5,h,5.2): a=r.uniform(0,6.28); lamp((px+(ra+.6)*np.cos(a),y+yy,pz+(ra+.6)*np.sin(a)),.40,r.uniform(.5,1.1),(1.,.50,.16),.8); rod([px-ra-.6,y+yy-1,pz],[px+ra+.6,y+yy-1,pz],.10,(.06,.055,.05))
        if r.random()<.5: qx,qz=x+r.normal(0,30)*k,z+r.normal(0,40)*k; yy=r.uniform(5,11); rod([px,y+yy,pz],[qx,y+yy,qz],.35,(.07,.065,.06)); rod([qx,y,qz],[qx,y+yy,qz],.3,(.07,.065,.06))
    for i in range(5): px,pz=x+r.normal(0,30)*k,z+(i-2)*22*k; h=r.uniform(46,66); cyl(px,pz,1.5,h,(.10,.085,.075)); lamp((px,y+h+.6,pz),.6,.9,(1.,.2,.12),.6); lamp((px+1.8,y+h*.6,pz),.5,.7,(1.,.2,.12),0)
    for i in range(5): px,pz=x+r.normal(-20,16)*k,z+r.normal(0,50)*k; cyl(px,pz,r.uniform(6,9),r.uniform(6,8),(.16,.15,.13)); lamp((px-8,y+8,pz),.5,.9,(1.,.50,.16),1.)
    px,pz=x+12,z-52*k; cyl(px,pz,.7,58,(.08,.07,.06)); lamp((px,y+60,pz),2.1,1.6,(1.,.46,.12),1.3); lamp((px+.8,y+62.5,pz+.5),1.3,1.1,(1.,.60,.22),.5)       # the flare
works(352,-76,7,1.); works(372,236,8,.9)
# ---- the island off her bow, and what floats
def isle(cx,cz,a,b,seed):
    r=np.random.default_rng(seed); n=28; q=np.linspace(0,2*pi,n+1)[:-1]; k=1+sum(r.uniform(.05,.13)*np.sin(q*i+r.uniform(0,6)) for i in range(2,6)); ring=lambda s,y:np.stack([cx+a*k*s*np.cos(q),np.full(n,y),cz+b*k*s*np.sin(q)],1); Z=[ring(1.06,LEVEL-.5),ring(1.,LEVEL+.18),ring(.86,LEVEL+.55),ring(.45,LEVEL+.9),ring(.02,LEVEL+1.)]
    for u,v in zip(Z[:-1],Z[1:]): P=np.stack([u,np.roll(u,-1,0),np.roll(v,-1,0),v],1)[:,::-1]; quad(P,np.array((.038,.031,.021))*r.uniform(.7,1.3,(n,1)),'ground')
    return lambda s,t:np.array([cx+a*s*np.cos(t),cz+b*s*np.sin(t)])
p_=isle(70.,-24.,15.,31.,3)
for i,(s,t) in enumerate(((.2,0),(.55,.9),(.6,2.2),(.62,3.5),(.58,4.6),(.6,5.6),(.85,1.4),(.86,3.0),(.84,4.1),(.88,5.1),(.9,.3),(.85,6.0))): q=p_(s,t+.2); oak(q[0],LEVEL+.5,q[1],R.uniform(8.5,12.5),1200+i,.8,1.7)
for i in range(70): q=p_(R.uniform(.6,1.),R.uniform(0,2*pi)); leaves(p3(q,LEVEL+.9),(.9,.8,.9),40,.55,(.030,.042,.018),1300+i)
for s,t in ((.8,2.6),(.75,3.7),(.8,4.9),(.7,1.1),(.85,5.9)): q=p_(s,t); rod(p3(q,LEVEL),p3(q,LEVEL+4.4),.07,(.03,.027,.024),n=6); lamp(p3(q,LEVEL+4.6),.46,1.35,(1.,.50,.16),1.)
def barge(x,z,yaw,l,w,load=0):
    o,E,D=box((x,LEVEL-.4,z),(l,1.25,w),yaw,(.050,.042,.036),'iron',roof='ground',rcol=(.075,.062,.046)); y=LEVEL+.85; c=np.array([x,y,z]); [rod(c+E*a*l/2+D*b*w/2,c+E*a*l/2+D*b*w/2+up*.5,.14,(.05,.04,.03),n=7) for a in (-.9,-.3,.3,.9) for b in (-.9,.9)]; [rod(c-E*(l/2)+D*b*w/2-up*.25,c+E*(l/2)+D*b*w/2-up*.25,.13,(.03,.026,.022),n=5) for b in (-1,1)]
    if load==1: box(c-E*l*.18,(l*.42,2.6,w*.72),yaw,(.16,.045,.032),'iron',roof='roof',rcol=(.09,.03,.025)); box(c+E*l*.27,(l*.30,2.6,w*.72),yaw,(.05,.07,.08),'iron',roof='roof',rcol=(.04,.05,.055))
    elif load==2: box(c,(3.2,2.3,2.6),yaw,(.20,.17,.13),'wall',own=3.,roof='roof',rcol=(.05,.045,.04)); rod(c+E*2.4,c+E*2.4+up*5.,.07,(.05,.045,.04)); lamp(c+E*2.4+up*5.2,.5,1.5,(1.,.50,.16),1.)
    else: [box(c+E*a*l*.3+D*b*w*.2,(1.2,1.,1.2),yaw+.2,(.09,.07,.05),'stone') for a,b in ((-.6,.5),(-.3,-.6),(.7,.2))]
    lamp(c+E*l*.47+up*1.1,.34,1.1,AM,1.)
n_boats=len(C)
barge(37,6,1.15,13,5.4,2); barge(15,44,1.25,17,6.,1); barge(30,-66,.5,15,5.6,0); barge(17,31,.3,8,2.6,0); barge(88,58,1.3,22,7.,1)
def skiff(x,z,yaw): box((x,LEVEL-.15,z),(4.4,.55,1.5),yaw,(.06,.05,.04),'iron',roof='ground',rcol=(.03,.026,.022))
skiff(-15.,26.,1.5); skiff(-15.4,-26.,1.6); skiff(20,10,.4); skiff(-14.,44,1.4)
def buoy(x,z,c): o=np.array([x,LEVEL,z]); q=np.linspace(0,2*pi,11); S_=lambda r,y:np.stack([x+r*np.cos(q),np.full(11,LEVEL+y),z+r*np.sin(q)],1); col=(.22,.035,.025) if c[0]>.5 else (.03,.13,.05); [quad(np.stack([a[1:],a[:-1],b[:-1],b[1:]],1),col,'iron') for a,b in ((S_(.62,-.2),S_(.66,.35)),(S_(.66,.35),S_(.30,.55)),(S_(.30,.55),S_(.17,1.9)))]; lamp(o+up*2.15,.36,1.5,c,1.3)
buoy(10,27,(1.,.10,.06)); buoy(23,-14,(.10,1.,.35)); buoy(19,-19,(1.,.10,.06)); buoy(46,38,(1.,.10,.06)); buoy(4,-58,(.10,1.,.35))
tug(52.,92.,1.9)
for i in range(n_boats,len(C)):                                # boats that lie in the dark between the lamps: only what light comes over the water
    if C[i][0,3]<.7: C[i][:,:3]*=np.where(C[i][:,:1]+C[i][:,1:2]>.35,.22,.50)
# ---- her own lamps shine here too: halos, and long streaks in the water
B_=os.path.join(HERE,'boat_lamps.json')
for x,y,z,w in json.load(open(B_)): lamp((x,y,z),.75 if y>8 else .50 if w>90 else .20+.008*w,.6 if y>8 else 1.6 if w>90 else .38+.030*w,NE_ if y>8 else (1.,.50,.16),1.7 if y>8 else 1.1)
if __name__=='__main__':
    grid=lambda:np.r_[-420:-120:20.,-120:-30:6.,-30:60:1.5,60:130:5.,130:421:16.]
    save('v5_river_front',sys.argv[1],[.03,-.11],dict(night=1.,haze=[.027,.021,.022,.0015],exposure=1.0,street_at=0.),grid)
