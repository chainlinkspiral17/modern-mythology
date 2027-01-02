"""build.py (river_wharf): what Dante sees from his desk, built after Andy's painting from that window: the town's wharf on the left with its lanterns and the cars parked under the oaks, the river, the low town
across it with a steeple and a water tower, the oaks with their moss on the right, a tug at the piles (draft 1, 2027-01-02).
Measures: Dante's own (tools/splat/dante_office): x east, z south, floor 0; his window looks to -z.
  python3 build.py OUT.real.bin"""
import sys,os
LEVEL=-5.55; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','river_city','far.py')).read())
R=np.random.default_rng(33); QY=-2.6; KIND['wet']=8; WETL=[]; BRICK[:]=[(.20,.17,.13),(.24,.22,.18),(.13,.07,.05),(.17,.10,.07),(.10,.09,.075),(.21,.19,.16)]
p3=lambda q,y:np.array([q[0],y,q[1]],float)
def line(P):
    P=np.array(P,float); d=np.linalg.norm(np.diff(P,axis=0),axis=1); s=np.r_[0,np.cumsum(d)]; at=lambda t:np.array([np.interp(t,s,P[:,0]),np.interp(t,s,P[:,1])]); dr=lambda t:(lambda v:v/np.linalg.norm(v))(at(min(t+1.5,s[-1]))-at(max(t-1.5,0))); return at,dr,s[-1]
def strip(at,inn,L,o0,o1,y0,y1,c,k,step=4.,vary=.12,flip=False):
    """along a line, from o0 to o1 inland of it"""
    t=np.arange(0,L+step,step).clip(0,L); G=[]; 
    for a,b in zip(t[:-1],t[1:]):
        if b-a<.01: continue
        g=[p3(at(a)+inn(a)*o0,y0),p3(at(b)+inn(b)*o0,y0),p3(at(b)+inn(b)*o1,y1),p3(at(a)+inn(a)*o1,y1)]; G.append(g[::-1] if flip else g)
    quad(G,np.array(c)*R.uniform(1-vary,1+vary,(len(G),1)),k)
def leaves(c,s,n,size,col,seed):
    """a cloud of tufts: each a bent pair of leaves-of-leaves, facing out"""
    r=np.random.default_rng(seed); d=r.normal(0,1,(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); k=r.uniform(.55,1.,(n,1))**.6; p=np.array(c)+d*k*np.array(s); u=r.normal(0,1,(n,3)); u/=np.linalg.norm(u,axis=1,keepdims=True); v=np.cross(d,u); v/=np.linalg.norm(v,axis=1,keepdims=True)+1e-9; z=size*r.uniform(.5,1.25,(n,1)); P=np.stack([p-u*z*.5,p-v*z*.28+d*z*.1,p+u*z*.6,p+v*z*.28+d*z*.1],1); quad(P,np.array(col)*r.uniform(.55,1.25,(n,1))*(.62+.38*(d[:,1:2]*.5+.5)),'leaf',n=d*.8+[0,.3,0])
def moss(c,s,n,l,seed):
    """grey beards that hang from it"""
    r=np.random.default_rng(seed); a=r.uniform(0,2*pi,n); k=r.uniform(.2,1.,n)**.5; x=c[0]+np.cos(a)*k*s[0]; z=c[2]+np.sin(a)*k*s[2]; y=c[1]-np.sqrt(np.maximum(1-k*k,0))*s[1]*.6+r.uniform(-.1,.5,n); ll=l*r.uniform(.35,1.2,n); w=ll*r.uniform(.05,.11,n); t=r.uniform(0,pi,n); e=np.stack([np.cos(t),0*t,np.sin(t)],1)*w[:,None]; p=np.stack([x,y,z],1); q=p-np.stack([r.normal(0,.05,n),ll,r.normal(0,.05,n)],1); m=(p+q)/2+np.stack([r.normal(0,.04,n),0*t,r.normal(0,.04,n)],1); c_=np.array((.105,.110,.085))*r.uniform(.5,1.15,(n,1)); nn=np.cross(e,[0,1,0]); quad(np.stack([p-e*.5,p+e*.5,m+e*.9,m-e*.9],1),c_,'leaf',n=nn); quad(np.stack([m-e*.9,m+e*.9,q+e*.05,q-e*.05],1),c_*.9,'leaf',n=nn)
def oak(x,y,z,h,seed,near=1.,mossy=1.):
    r=np.random.default_rng(seed); tr=h*.032; top=np.array([x+r.normal(0,.4),y+h*.34,z+r.normal(0,.4)]); rod([x,y-.2,z],top,tr,(.050,.042,.034),n=7)
    for i in range(r.integers(6,9)):
        a=i*2*pi/7+r.uniform(-.3,.3); w=h*r.uniform(.28,.46); e=np.array([x+np.cos(a)*w,y+h*r.uniform(.50,.80),z+np.sin(a)*w]); m=(top+e)/2+[0,h*.03,0]; rod(top,m,tr*.55,(.045,.038,.030),n=5); rod(m,e,tr*.32,(.045,.038,.030),n=5); s=(h*r.uniform(.15,.21),h*r.uniform(.10,.14),h*r.uniform(.15,.21)); leaves(e,s,int(330*near),.055*h*.72/max(near,.35)**.5,(.034,.050,.020),seed*31+i)
        if mossy: moss(e,s,int(95*near*mossy),h*.19,seed*37+i)
    leaves((x,y+h*.80,z),(h*.24,h*.14,h*.24),int(520*near),.058*h*.72/max(near,.35)**.5,(.034,.050,.020),seed*31+20)
def lantern(x,y,z,h=5.4):
    """an iron post and a lantern with four panes"""
    o=np.array([x,y,z]); up=np.array([0,1.,0]); I=(.020,.021,.022); rod([o,o+up*.5,o+up*.9,o+up*(h-1.)],[o+up*.5,o+up*.9,o+up*(h-1.),o+up*(h-.55)],[.17,.10,.060,.085],I,n=8); a=np.linspace(0,2*pi,5)+pi/4; g=lambda r,q:np.stack([o+up*q+r*np.array([np.cos(t),0,np.sin(t)]) for t in a]); A,B,C_=g(.12,h-.55),g(.21,h-.06),g(.03,h+.20); quad(np.stack([A[1:],A[:-1],B[:-1],B[1:]],1),(.9,.6,.3),'glow'); quad(np.stack([B[1:],B[:-1],C_[:-1],C_[1:]],1),I,'iron'); rod(A[:-1],B[:-1],.012,I,n=4); lamp((x,y+h-.28,z),.50,1.55,(1.,.66,.30),1.); WETL.append([x,y+h-.28,z])
def sedan(x,y,z,yaw,col,seed=0):
    """a big old car, its nose toward +x of itself"""
    r=np.random.default_rng(seed); cs,sn=np.cos(yaw),np.sin(yaw); M=np.array([[cs,0,sn],[0,1,0],[-sn,0,cs]]); o=np.array([x,y,z]); g=[]
    def loft(st,c,k='iron'):
        Q=np.stack([np.stack([np.full(9,s),h0+(h1-h0)*np.array([0,.25,.6,.9,1.,.9,.6,.25,0]),w*np.array([-.94,-1,-1,-.80,0,.80,1,1,.94])],1) for s,w,h0,h1 in st]); P=np.stack([Q[:-1,:-1],Q[1:,:-1],Q[1:,1:],Q[:-1,1:]],2).reshape(-1,4,3); quad(P@M.T+o,c,k)
        for e,q in ((0,1),(-1,-1)): m=Q[e].mean(0); T=np.stack([Q[e][:-1],Q[e][1:],np.repeat(m[None],8,0),np.repeat(m[None],8,0)],1)[:,::q]; quad(T@M.T+o,c,k)
    c=np.array(col)
    loft([(-2.38,.66,.42,.74),(-2.2,.80,.34,.92),(-1.5,.88,.30,1.02),(-.6,.90,.30,1.02),(.6,.90,.30,1.03),(1.4,.84,.30,1.02),(2.1,.70,.32,.98),(2.36,.48,.40,.84)],c); loft([(-1.55,.62,.98,1.06),(-1.1,.70,.98,1.44),(-.5,.74,.98,1.60),(.25,.74,.98,1.58),(.72,.70,.98,1.34),(.98,.64,.98,1.05)],(.018,.020,.024)); loft([(-.95,.66,1.40,1.50),(-.5,.72,1.50,1.63),(.25,.72,1.48,1.61),(.5,.66,1.38,1.47)],c)
    for sx in (-1.45,1.45):
        for sz in (-.80,.80):
            b=np.linspace(0,2*pi,13); K=lambda rr,zz:np.stack([sx+rr*np.cos(b),.34+rr*np.sin(b),np.full(13,zz)],1); A,B=K(.34,sz-.10),K(.34,sz+.10); quad(np.stack([A[1:],A[:-1],B[:-1],B[1:]],1)@M.T+o,(.012,.012,.012),'iron'); [quad(np.stack([W_[:-1],W_[1:],0*W_[1:]+[sx,.34,zz],0*W_[1:]+[sx,.34,zz]],1)@M.T+o,cc,'iron') for zz in (sz-.101,sz+.101) for W_,cc in ((K(.34,zz),(.014,.014,.014)),(K(.20,zz+np.sign(sz)*.004),(.22,.21,.19)))]
            loft([(sx-.50,.05,.34,.40),(sx-.34,.17,.42,.72),(sx,.20,.50,.80),(sx+.34,.17,.42,.70),(sx+.52,.05,.34,.40)],c*.95) if 0 else None
    for sz in (-.58,.58): b=np.linspace(0,2*pi,11); W_=np.stack([np.full(11,2.30),.72+.10*np.sin(b),sz+.10*np.cos(b)],1); quad(np.stack([W_[1:],W_[:-1],0*W_[1:]+[2.33,.72,sz],0*W_[1:]+[2.33,.72,sz]],1)@M.T+o,(.55,.52,.44),'iron')
    loft([(2.30,.76,.36,.48),(2.44,.72,.36,.48)],(.34,.33,.30)); loft([(-2.46,.76,.38,.50),(-2.34,.74,.38,.50)],(.34,.33,.30))
def tug(x,z,yaw):
    """an old harbor tug, home for the night"""
    cs,sn=np.cos(yaw),np.sin(yaw); M=np.array([[cs,0,sn],[0,1,0],[-sn,0,cs]]); o=np.array([x,LEVEL,z]); T=lambda P:np.asarray(P,float)@M.T+o; up=np.array([0,1.,0])
    st=[(-10.,.4,2.2),(-9.2,2.2,2.0),(-6.5,3.1,1.75),(-1.,3.3,1.7),(4.,3.2,1.95),(7.5,2.4,2.5),(9.6,1.1,3.05),(10.6,.15,3.3)]; A=np.array([[[s,-.3,-w*.82],[s,h,-w]] for s,w,h in st]); B=A*[1,1,-1]; quad(T(np.stack([A[:-1,0],A[1:,0],A[1:,1],A[:-1,1]],1)),(.030,.031,.034),'iron'); quad(T(np.stack([B[1:,0],B[:-1,0],B[:-1,1],B[1:,1]],1)),(.030,.031,.034),'iron'); quad(T(np.stack([A[:-1,1]-up*.18,A[1:,1]-up*.18,B[1:,1]-up*.18,B[:-1,1]-up*.18],1)),(.12,.09,.06),'ground')
    for Q in (A,B): rod(T(Q[:-1,1]),T(Q[1:,1]),.11,(.20,.055,.035),n=5); rod(T(Q[:-1,1]-up*.55),T(Q[1:,1]-up*.55),.06,(.25,.23,.19),n=5)
    def cab(c,s,col,win=True,lit=(1,1,1)):
        box(T(c),s,yaw,col,'stone',own=3.,roof='roof',rcol=(.10,.10,.10)); box(T(np.array(c)+[0,s[1],0]),(s[0]+.5,.14,s[2]+.5),yaw,(.16,.055,.04),'stone')
        if win:
            m=max(2,int(s[0]/1.5))
            for i in range(m):
                for sd in (-1,1): q=np.array(c)+[(i+.5)/m*s[0]-s[0]/2,s[1]*.60,sd*(s[2]/2+.02)]; w=.30; g=[q+[-w,-.34,0],q+[w,-.34,0],q+[w,.34,0],q+[-w,.34,0]]; on_=lit[i%3]; quad([T(g if sd>0 else g[::-1])],(.9,.55,.22) if on_ else (.02,.022,.026),'glow' if on_ else 'iron'); lamp(T(q),.34,.5,(1.,.60,.24),.6) if on_ else None
    cab((-.8,1.55,0),(9.5,2.3,3.9),(.42,.40,.35),lit=(1,0,1)); cab((2.3,3.95,0),(3.4,2.3,3.0),(.44,.42,.37),lit=(1,1,1)); q=np.linspace(0,2*pi,13); S_=lambda r,y:np.stack([-2.6+r*np.cos(q),np.full(13,y),r*np.sin(q)],1); [quad(T(np.stack([a[1:],a[:-1],b[:-1],b[1:]],1)),c,'iron') for a,b,c in ((S_(.72,3.9),S_(.66,6.3),(.045,.045,.05)),(S_(.67,6.3),S_(.66,6.8),(.22,.06,.04)),(S_(.66,6.8),S_(.64,7.2),(.03,.03,.03)))]
    rod(T([1.6,6.2,0]),T([1.5,11.4,0]),.07,(.12,.10,.08)); rod(T([1.55,9.6,-.9]),T([1.55,9.6,.9]),.04,(.12,.10,.08)); rod(T([1.5,11.0,0]),T([9.8,3.3,0]),.02,(.05,.05,.05),n=3); rod(T([1.5,11.0,0]),T([-9.,2.1,0]),.02,(.05,.05,.05),n=3); lamp(T([1.5,11.5,0]),.4,.8,(1.,.86,.62),1.); lamp(T([2.4,5.4,1.7]),.34,.7,(1.,.12,.06),.7); lamp(T([-6.5,3.4,0]),.45,.9,(1.,.66,.30),1.)
    for s in (-7,-4,-1,2,5): rod(T([s-.3,.9,3.28]),T([s+.3,.9,3.28]),.32,(.02,.02,.02),n=8); rod(T([s-.3,.9,-3.28]),T([s+.3,.9,-3.28]),.32,(.02,.02,.02),n=8)
# ---- the wharf: it runs up the river on the left, and bends round to the town
at,dr,L=line([(-15.5,46),(-16.5,10),(-17.6,-20),(-19.5,-60),(-21,-100),(-16,-140),(0,-178),(26,-206)]); inn=lambda t:np.array([dr(t)[1],-dr(t)[0]])      # inland: to the left of the way it runs
strip(at,inn,L,0,0.,LEVEL-1.2,QY,(.075,.070,.062),'stone',3.2,.25,True); strip(at,inn,L,-.10,.55,QY+.06,QY+.07,(.15,.14,.12),'stone',3.2,.15,True); strip(at,inn,L,-.10,-.10,QY-.34,QY+.06,(.12,.11,.095),'stone',3.2,.2,True)
strip(at,inn,L,.55,9.,QY,QY+.05,(.060,.056,.050),'wet',4.,.10,True); strip(at,inn,L,9.,9.3,QY+.05,QY+.17,(.13,.12,.105),'stone',4.,.1,True); strip(at,inn,L,9.3,17.5,QY-.02,QY+.02,(.030,.030,.033),'wet',4.,.05,True); strip(at,inn,L,17.5,26.,QY+.05,QY+.1,(.040,.040,.028),'ground',4.,.2,True); strip(at,inn,L,26.,140.,QY+.1,QY+2.,(.035,.036,.026),'ground',8.,.2,True)
for t in np.arange(1.5,L,2.6): q=at(t)-inn(t)*.16; rod(p3(q,LEVEL-1),p3(q,QY+.0),.17,(.034,.028,.022),n=7)          # piles before the wall
P=[p3(at(t)+inn(t)*.35,QY+.95) for t in np.arange(0,L,2.6)]; rod(np.array(P[:-1]),np.array(P[1:]),.045,(.05,.045,.04),n=5); rod(np.array(P)-[0,.9,0],np.array(P),.05,(.05,.045,.04),n=5); rod(np.array(P[:-1])-[0,.42,0],np.array(P[1:])-[0,.42,0],.022,(.05,.045,.04),n=4)
for i,t in enumerate(np.arange(7.5,L-4,11.5)): q=at(t)+inn(t)*(2.6 if i%2 else 7.6); lantern(q[0],QY+.03,q[1],5.4)
for i,t in enumerate(np.arange(20,L-30,12.)): q=at(t)+inn(t)*19.; lantern(q[0],QY+.1,q[1],5.0) if i%2==0 else None
COL=[(.030,.032,.036),(.085,.030,.024),(.055,.062,.055),(.016,.016,.018),(.11,.10,.085),(.035,.045,.060),(.018,.018,.020)]; i=0
for t in np.arange(14,150,3.15):
    if R.random()<.20: continue
    q=at(t)+inn(t)*14.6; d=dr(t); yaw=np.arctan2(-d[1],d[0])+R.choice([1.,1.])*(-pi/2+.06)+R.normal(0,.03); sedan(q[0],QY,q[1],yaw,COL[R.integers(len(COL))],i); i+=1
for i,t in enumerate(np.arange(8,L-20,10.5)): q=at(t)+inn(t)*R.uniform(20.5,25); oak(q[0],QY+.05,q[1],R.uniform(8.5,12.5),100+i,float(np.clip(40/np.hypot(q[0],q[1]),.28,1.)),.5)
t=10.
while t<L-10:
    w=R.uniform(9,16); q=at(t+w/2)+inn(t)*R.uniform(34,38); d=dr(t); house(q[0],QY+.4,q[1],np.arctan2(-d[1],d[0])+pi,w,R.choice([5.2,7.6,7.6,10.6]),11.,R.choice([0,0,2,3])); q=at(t)+inn(t)*27.5; lamp(p3(q,QY+2.9),.4,.8,(1.,.58,.24),.3); t+=w+R.choice([1.,3.,8.])
drive_t=[(40,L-30)]
for o_,w_ in ((10.9,1),(12.4,-1)):
    for k in range(3): a,b=at(6)+inn(6)*o_,at(L*.55)+inn(L*.55)*o_; CARS.append([a[0],QY+.78,a[1],b[0],QY+.78,b[1],float(k/3+R.uniform(0,.2)),float(w_*R.uniform(4.5,6.5)/130.),.22,.9,*((1.,.88,.66) if w_>0 else (1.,.10,.05))]) if k==0 else None
# ---- the town over the water
at2,dr2,L2=line([(22,-202),(50,-226),(96,-240),(150,-236),(196,-214)]); in2=lambda t:np.array([dr2(t)[1],-dr2(t)[0]]); G2=LEVEL+1.9
strip(at2,in2,L2,0,0,LEVEL-1,G2,(.075,.070,.062),'stone',4.,.25,True); strip(at2,in2,L2,0,12,G2,G2+.1,(.05,.05,.045),'ground',6.,.1,True); strip(at2,in2,L2,12,170,G2+.1,G2+3.,(.035,.038,.028),'ground',10.,.1,True)
for row in range(4):
    t=R.uniform(0,4)
    while t<L2-4: w=R.uniform(7,14); q=at2(min(t+w/2,L2))+in2(t)*(18+row*24+R.uniform(-2,2)); d=dr2(t); house(q[0],G2+row*.4,q[1],np.arctan2(-d[1],d[0])+pi,w,R.choice([4.6,6.8,7.4,10.2])*(1+.05*row),10.,R.choice([0,0,2,3,4])) if R.random()<.86 else None; t+=w+R.choice([.6,2.,6.])
for t in np.arange(3,L2,9.): q=at2(t)+in2(t)*2.; rod(p3(q,G2),p3(q,G2+4.6),.07,(.03,.03,.03)); lamp(p3(q,G2+4.7),.46,1.2,(1.,.62,.27),1.)
for t in np.arange(5,L2,17.): q=at2(t)+in2(t)*R.uniform(8,14); oak(q[0],G2,q[1],R.uniform(6,10),300+int(t),.22,0)
for x,z in ((66,-262),(118,-268),(88,-250),(140,-262),(28,-238)):      # palms
    h=R.uniform(10,14); rod([x,G2,z],[x+.5,G2+h,z],.20,(.06,.05,.04)); a=np.linspace(0,2*pi,15)[:-1]; e=np.stack([np.cos(a),0*a,np.sin(a)],1); c=np.array([x+.5,G2+h,z]); m=c+e*1.7+[0,.7,0]; q=c+e*3.0-[0,.9,0]; s=np.cross(e,[0,1,0])*.34; quad(np.stack([c-s*.3,c+s*.3,m+s,m-s],1),(.035,.045,.022),'leaf'); quad(np.stack([m-s,m+s,q+s*.1,q-s*.1],1),(.035,.045,.022),'leaf')
cx,cz=48.,-252.; box((cx,G2,cz),(9,11,20),.1,(.20,.18,.15),'wall',own=7.); box((cx,G2,cz+9.),(5.2,19,5.2),.1,(.20,.18,.15),'wall',own=8.); a=np.linspace(0,2*pi,9)+.1+pi/8; t_=np.array([cx,G2+19,cz+9]); P=np.stack([t_+[3.1*np.cos(q),0,3.1*np.sin(q)] for q in a]); T=np.repeat([t_+[0,17,0]],8,0); quad(np.stack([P[1:],P[:-1],T,T],1),(.085,.095,.090),'roof'); rod(t_+[0,17,0],t_+[0,19,0],.09,(.1,.1,.1)); lamp(t_+[0,-4,3.2],.8,.5,(1.,.6,.25),.4)
wx,wz=106.,-262.; L_=np.array([[wx+4*a,G2,wz+4*b] for a,b in ((1,1),(1,-1),(-1,-1),(-1,1))]); U_=np.array([[wx+2.6*a,G2+19,wz+2.6*b] for a,b in ((1,1),(1,-1),(-1,-1),(-1,1))]); rod(L_,U_,.20,(.06,.055,.05)); k=.5; M_=(L_+U_)/2; rod(M_,np.roll(M_,1,0),.10,(.06,.055,.05)); rod(L_,np.roll(M_,1,0),.06,(.06,.055,.05),n=4); rod(M_,np.roll(U_,1,0),.06,(.06,.055,.05),n=4); q=np.linspace(0,2*pi,17); S_=lambda r,y:np.stack([wx+r*np.cos(q),np.full(17,G2+y),wz+r*np.sin(q)],1); [quad(np.stack([a[1:],a[:-1],b[:-1],b[1:]],1),c,'iron') for a,b,c in ((S_(1.,17.6),S_(3.9,19.2),(.10,.07,.055)),(S_(3.9,19.2),S_(3.9,24.4),(.13,.085,.065)),(S_(4.3,24.4),S_(.05,27.2),(.08,.055,.045)))]; lamp((wx,G2+27.5,wz),.6,.6,(1.,.2,.12),0)
# ---- the right bank: no lamps of the town's here, only trees with their feet in the river
at3,dr3,L3=line([(64,60),(70,10),(82,-34),(106,-84),(136,-134),(170,-176),(196,-214)]); in3=lambda t:np.array([-dr3(t)[1],dr3(t)[0]])
strip(at3,in3,L3,-3,1.,LEVEL-.6,LEVEL+.35,(.045,.036,.026),'ground',5.,.3); strip(at3,in3,L3,1.,90,LEVEL+.35,LEVEL+3.,(.030,.034,.020),'ground',8.,.3)
for i,t in enumerate(np.arange(4,L3,8.)):
    for o_ in (R.uniform(2,5),R.uniform(13,20)): q=at3(t+R.uniform(-2,2))+in3(t)*o_; oak(q[0],LEVEL+.4,q[1],R.uniform(15,23)*(1. if o_<10 else 1.12),500+i*2+int(o_>10),float(np.clip(70/np.hypot(q[0],q[1]),.35,1.)),1.6 if o_<10 else .6)
for t in (70,84,96,118,150): q=at3(t)-in3(t)*3.; rod(p3(q,LEVEL-1),p3(q,LEVEL+3.1),.20,(.05,.042,.034),n=8); rod(p3(q+[.5,.2],LEVEL-1),p3(q+[.5,.2],LEVEL+2.6),.18,(.05,.042,.034),n=8)
for t in (78,112,160): q=at3(t)+in3(t)*1.2; rod(p3(q,LEVEL),p3(q,LEVEL+3.4),.06,(.04,.035,.03)); lamp(p3(q,LEVEL+3.5),.42,1.0,(1.,.60,.25),1.)
tug(94.,-74.,2.30)
rod([-4.5,LEVEL-1,-26],[-4.5,LEVEL+2.9,-26],.22,(.024,.020,.017),n=9); rod([-4.2,LEVEL-1,-26.3],[-4.3,LEVEL+2.5,-26.2],.19,(.020,.017,.015),n=9)      # the old pile out in the stream
if __name__=='__main__':
    far_grid=lambda:np.r_[-400:-120:14.,-120:-30:5.,-30:30:2.,30:120:5.,120:401:14.]
    near=sorted(WETL,key=lambda l:np.hypot(l[0]-.1,l[2]+3.))[:16]
    save('v5_river_wharf',sys.argv[1],[.05,.12],dict(night=1.,haze=[.020,.019,.024,.0024],exposure=.95,street_at=QY),far_grid); head=None
    import struct; b=open(sys.argv[1],'rb').read(); n,m,z=struct.unpack('<III',b[4:16]); h=json.loads(b[16:16+n]); h['wet']=near; j=json.dumps(h).encode(); open(sys.argv[1],'wb').write(b[:4]+struct.pack('<III',len(j),m,z)+j+b[16+n:])
