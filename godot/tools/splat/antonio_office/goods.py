# goods.py: what stands in the office and lies on the desk (read by build.py)
# ---- the desk; he sits on its north side
R.tag='desk'; T=.785; dx0,dx1,dz0,dz1=-.645,.745,-2.400,-1.705; dm=(dx0+dx1)/2; dzm=(dz0+dz1)/2
R.box((dm,T-.017,dzm),(dx1-dx0,.034,dz1-dz0),V(DSKX,gloss=4.2,dull=.20,base=.050),r=.009,n=3,rough=.0005)
edge_=J.arc((0,0),(0,.020),(-.006,.022),(-.014,.014),(-.022,.010),(-.026,.0))
SD=((dx0+.03,dz1-.03),(dx1-.03,dz1-.03)); ND=((dx1-.03,dz0+.03),(dx0+.03,dz0+.03)); ED=((dx1-.03,dz1-.03),(dx1-.03,dz0+.03)); WD_=((dx0+.03,dz0+.03),(dx0+.03,dz1-.03)); LX=dx1-dx0-.06; LZ=dz1-dz0-.06
for W_ in (SD,ND,ED,WD_): J.run(R,*W_,T-.034,edge_,DSKX,ends=(1,1))
py=T-.034
def panels(W_,us,y0=.13,y1=py-.045,st=.052):
    """a frame of stiles and rails, each panel sunk in it"""
    E_,N_=E3(W_); L=fr(*W_)[4]; bx(W_,L/2,(y1+py)/2,L,py-y1,.022,-.011,DSKX,r=.002); bx(W_,L/2,(y0+.075)/2,L,y0-.075,.022,-.011,DSKX,r=.002)
    for u in us: bx(W_,np.clip(u,st/2,L-st/2),(y0+y1)/2,st,y1-y0,.022,-.011,DSK,r=.002)
    q=[st/2 if u<=0 else L-st/2 if u>=L else u for u in us]
    for a_,b_ in zip(q[:-1],q[1:]): a_+=st/2; b_-=st/2; J.ring(R,pt(W_,a_,y1,0),E_*(b_-a_),[0,-(y1-y0),0],N_,np.array([(0,0),(.002,.003),(.006,.0035),(.010,.0),(.013,-.006),(.014,-.011)]),DSK); R.flat(pt(W_,a_+.013,y1-.013,-.0105),E_*(b_-a_-.026),[0,-(y1-y0-.026),0],V(DSK,base=.040))
    bx(W_,L/2,.0395,L+.024,.079,.030,-.003,DSKX,r=.006)
panels(SD,[0,.36,.97,LX]); panels(ED,[0,LZ]); panels(WD_,[0,LZ])
[R.box((x,(py+.075)/2,z),(.050,py-.075,.050),DSK,r=.004) for x in (dx0+.045,dx1-.045) for z in (dz0+.045,dz1-.045)]
def bail(W_,u,y,z=.0,w=.070):
    for s in (-1,1): B=len(R.L); R.lathe([(0,.008),(.006,.0075),(.0095,.003),(.010,0)],(0,0,0),BRD,n=14,axis='z'); turned(B,*local(W_,u+s*w/2,y,z)); 
    k=np.linspace(-1,1,13); R.tube([pt(W_,u+w/2*np.sign(q)*min(1,abs(q)*1.06),y-.026*(1-abs(q)**5),z+.006+.007*(1-q**4)) for q in k],.0026,BR,n=8)
for s,(u0,u1) in ((0,(.0,.415)),(1,(LX-.415,LX))):      # his side: two pedestals of drawers, the knee hole between
    ys=(.085,.335,.545,py-.008); [ (bx(ND,(u0+u1)/2,(y0+y1)/2,u1-u0-.034,y1-y0-.010,.020,.006,DSKX,r=.004),J.ring(R,pt(ND,u0+.024,y1-.012,.016),E3(ND)[0]*(u1-u0-.048),[0,-(y1-y0-.024),0],E3(ND)[1],J.BEAD*[.7,.6],DSK),bail(ND,(u0+u1)/2,(y0+y1)/2+.012,.016)) for y0,y1 in zip(ys[:-1],ys[1:])]
    bx(ND,(u0+u1)/2,py/2,u1-u0,py,LZ-.03,-(LZ-.03)/2-.006,DSK,r=.003,sides='xXzZ'); bx(ND,(u0+u1)/2,.039,u1-u0+.02,.078,.03,-.004,DSKX,r=.006)
bx(ND,LX/2,py-.045,LX-.83,.085,.020,-.03,DSKX,r=.004); bail(ND,LX/2,py-.040,-.02,.060)
# ---- what is on it
R.tag='things'
def plan(a,u,v,r,seed=5,s=1.):
    """a storey of a warehouse drawn in pencil and ink: walls, doors, piers, measures; no word of it can be read"""
    h,w=a.shape[:2]; k=w/u[-1]; r=np.random.default_rng(seed); I=np.ones((h,w),'f'); px=lambda x,y:(int(x*k),int(y*k)); W_,H_=u[-1],v[-1]; lw=max(1,int(.0007*k)); th=max(1,int(.0016*k))
    def ln(x0,y0,x1,y1,c=.35,t=lw): cv2.line(I,px(x0,y0),px(x1,y1),c,t,cv2.LINE_AA)
    m=.028
    for g in np.arange(m,W_-m,.0127): ln(g,m,g,H_-m,.90,1)
    for g in np.arange(m,H_-m,.0127): ln(m,g,W_-m,g,.90,1)
    for q in (m*.55,m*.75): cv2.rectangle(I,px(q,q),px(W_-q,H_-q),.45,lw,cv2.LINE_AA)
    X0,X1,Y0,Y1=m*2.2,W_*.80,m*2.4,H_-m*2.6; wd=.0042
    def wall_(x0,y0,x1,y1,t=wd):
        d=np.array([x1-x0,y1-y0]); l=np.linalg.norm(d); d/=l; n=np.array([-d[1],d[0]])*t/2; 
        for s_ in (-1,1): ln(x0+n[0]*s_,y0+n[1]*s_,x1+n[0]*s_,y1+n[1]*s_,.18,th)
        for q in np.arange(0,l,.0045): p=np.array([x0,y0])+d*q; ln(p[0]-n[0],p[1]-n[1],p[0]+n[0]+d[0]*.003,p[1]+n[1]+d[1]*.003,.55,1)
    for s_ in ((X0,Y0,X1,Y0),(X1,Y0,X1,Y1),(X1,Y1,X0,Y1),(X0,Y1,X0,Y0)): wall_(*s_,.0062)
    xs=sorted(X0+(X1-X0)*q for q in (.24,.47,.70)); ys=(Y0+(Y1-Y0)*.38,Y0+(Y1-Y0)*.68); rooms=[]
    for i,x in enumerate(xs): y0,y1=((Y0,ys[0]),(ys[1],Y1),(Y0,ys[1]))[i%3]; wall_(x,y0,x,y1)
    wall_(X0,ys[0],xs[1],ys[0]); wall_(xs[0],ys[1],X1,ys[1]); wall_(xs[2],ys[0],X1,ys[0])
    def door(x,y,rr,a0,a1): cv2.rectangle(I,px(x-rr*(.0),y-.004),px(x+rr,y+.004),1.,-1); ln(x,y,x,y-rr,.25,th) ; cv2.ellipse(I,px(x,y),(int(rr*k),)*2,0,a0,a1,.5,lw,cv2.LINE_AA)
    for x,y in ((X0+.03,ys[0]),(xs[0]+.05,ys[1]),(xs[2]+.02,ys[1]),(xs[1]-.06,ys[0]),(X1-.07,ys[0]),(xs[1]+.03,Y1)): door(x,y,.018,-90,0)
    for x in np.linspace(X0,X1,7)[1:-1]:
        for y in np.linspace(Y0,Y1,5)[1:-1]: cv2.rectangle(I,px(x-.0028,y-.0028),px(x+.0028,y+.0028),.22,-1); ln(x-.008,y,x+.008,y,.6,1); ln(x,y-.008,x,y+.008,.6,1)
    for i in range(12): x=xs[1]+.012+i*.0052; ln(x,Y0+.008,x,Y0+.040,.45,lw)          # a stair
    for i in range(9): a_=i*.4; ln((xs[2]+X1)/2+.022*np.cos(a_),(Y0+ys[0])/2+.022*np.sin(a_),(xs[2]+X1)/2+.008*np.cos(a_),(Y0+ys[0])/2+.008*np.sin(a_),.4,lw)
    cv2.circle(I,px((xs[2]+X1)/2,(Y0+ys[0])/2),int(.022*k),.35,lw,cv2.LINE_AA)
    for y,q in ((Y0-.013,1),(Y1+.014,-1)):
        ln(X0,y,X1,y,.5,lw)
        for x in (X0,*xs,X1): ln(x,y-.004,x,y+.004,.4,lw); ln(x-.0025,y+.0025,x+.0025,y-.0025,.25,th)
        for x in (np.array((X0,*xs))+np.array((*xs,X1)))/2: cv2.rectangle(I,px(x-.008,y-.0052),px(x+.008,y+.0052),1.,-1); [ln(x-.005+j*.0028,y-.0025,x-.004+j*.0028,y+.002,.4,lw) for j in range(4)]
    bx0=X1+.016
    for i in range(9): y=Y0+i*(Y1-Y0)/9; ln(bx0,y,W_-m*1.1,y,.5,lw); [ln(bx0+.004,y+.006+j*.0042,bx0+.004+r.uniform(.3,1.)*(W_-m*1.1-bx0-.008),y+.006+j*.0042,.62,lw) for j in range(int(r.integers(1,4)))]
    cv2.rectangle(I,px(bx0,Y0),px(W_-m*1.1,Y1),.45,lw,cv2.LINE_AA); cv2.ellipse(I,px(W_*.40,H_*.55),(int(.034*k),int(.024*k)),-12,10,372,.55,max(1,int(.0011*k)),cv2.LINE_AA)
    I=cv2.GaussianBlur(I,(0,0),max(.35,.00022*k)); ink=np.array([.055,.048,.050],'f'); st=cv2.resize(r.random((9,14)).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC); a=a*(1+.10*(st-.5))[...,None]; I=I[...,None]
    fold=np.ones((h,w),'f'); [fold.__setitem__((slice(None),slice(max(0,int(W_*q*k)-1),int(W_*q*k)+1)),.86) for q in (.25,.5,.75)]; fold[max(0,int(H_*.5*k)-1):int(H_*.5*k)+1]=.88; return a*I*cv2.GaussianBlur(fold,(0,0),.8)[...,None]+ink*(1-I)
PX0,PX1,PZ0,PZ1=-.425,.520,-2.345,-1.745; n_,m_=34,22; X,Z=np.meshgrid(np.linspace(PX0,PX1,n_),np.linspace(PZ0,PZ1,m_)); e_=np.minimum.reduce([X-PX0,PX1-X,Z-PZ0,PZ1-Z]); Y=T+.0012+.0016*np.exp(-np.abs(((X-PX0)/(PX1-PX0)*4+.5)%1-.5)/.05)*(e_>.0)+.0035*np.exp(-np.hypot(X-PX1,Z-PZ1)/.05)+.0025*np.exp(-np.hypot(X-PX0,Z-PZ0)/.04); R.add(np.stack([X,Y,Z],2),S('plain',.50,(1.04,.95,.76),res=2000,fn=plan,gloss=.2,dull=.6),PX1-PX0,PZ1-PZ0)
def rolled(p,q,r_,band=.55,seed=0,tint=(1.03,.97,.84)):
    """a drawing rolled up: seen from its end it winds in on itself"""
    p,q=np.array(p,float),np.array(q,float); L=np.linalg.norm(q-p); w=(q-p)/L; s=np.cross(w,[0,1.,0]); s=s/np.linalg.norm(s) if np.linalg.norm(s)>.1 else np.array([1.,0,0]); v=np.cross(s,w); sp=S('plain',.46,tint,res=520,fn=lambda a,u,v_,r:lines_(a,u,v_,r)); t=np.linspace(0,2*pi*3.2,90); rr=r_*(1-.16*t/(2*pi)); n_=int(28); o=np.linspace(0,2*pi,n_+1)
    ring_=lambda R_,c:c+R_[:,None]*(np.cos(o)[:,None]*s+np.sin(o)[:,None]*v); R.add(np.stack([ring_(np.full(n_+1,r_*(1+.03*np.sin(k*5+seed))),p+w*L*k) for k in (0.,.25,.5,.75,1.)]),sp)
    for c,sg in ((p,-1),(q,1)):
        A=c+w*sg*.0004+rr[:,None]*(np.cos(t)[:,None]*s+np.sin(t)[:,None]*v); B_=c+w*sg*.0004+(rr-.0011)[:,None]*(np.cos(t)[:,None]*s+np.sin(t)[:,None]*v); R.add(np.stack([A,B_]),S('plain',.50,tint,res=500)); d=ring_(np.full(n_+1,r_*.985),c-w*sg*.004); R.add(np.stack([d,np.repeat((c-w*sg*.03)[None],n_+1,0)]),S('plain',.10,(1.,.85,.66),res=200))
    if band: c=p+w*L*band; R.add(np.stack([ring_(np.full(n_+1,r_*1.045),c+w*x) for x in (-.009,.0,.009)]),S('plain',.22,(1.6,.30,.22),res=500,gloss=1.,dull=.4))
def lines_(a,u,v,r):
    a=np.ascontiguousarray(a); h,w=a.shape[:2]
    for i in range(1,6): x=int(w*i/6); cv2.line(a,(x,0),(x,h),tuple(float(q) for q in a[0,0]*.72),1)
    for i in range(1,24): y=int(h*i/24); cv2.line(a,(0,y),(w,y),tuple(float(q) for q in a[0,0]*.78),1)
    return a
rolled((-.50,T+.033,-1.895),(.240,T+.033,-1.860),.0315,.62,1,(.98,.98,.93)); rolled((-.545,T+.029,-1.785),(.200,T+.029,-1.795),.0275,.58,2)
# the lamp: heavy foot, bent neck, a dome that is brass without and pale within
lx,lz=-.475,-2.215; R.lathe(J.eased([(.012,T+.060),(.016,T+.052),(.024,T+.046),(.050,T+.040),(.078,T+.030),(.088,T+.020),(.090,T+.008),(.090,T+.001)],3),(lx,0,lz),BR,n=44); P_=np.array([(0,.05,0),(0,.20,0),(.004,.285,.004),(.026,.345,.022),(.065,.372,.050),(.100,.362,.073),(.122,.338,.088)]); q=np.linspace(0,1,24); P_=np.stack([np.interp(q,np.linspace(0,1,7),P_[:,i]) for i in range(3)],1); k_=np.array([1,2,3,2,1.])/9; P_[2:-2]=np.stack([np.convolve(P_[:,i],k_,'valid') for i in range(3)],1); R.tube(P_+[lx,T,lz],.0085,BR,n=14)
sx,sy,sz=lx+.132,T+.318,lz+.096; R.lathe(J.eased([(.005,.040),(.013,.036),(.018,.026),(.020,.010),(.018,-.002)],3),(sx,sy,sz),BR,n=22); dome=[(.018+.082*np.sin(t),-.002-.094*(1-np.cos(t))) for t in np.linspace(.0,pi/2*.96,12)]+[(.106,-.098),(.109,-.103)]; R.lathe(dome,(sx,sy,sz),BR,n=44); R.lathe([(a_*.972,b_-.0035) for a_,b_ in dome[::-1]],(sx,sy,sz),S('plain',.55,(1.04,.95,.78),res=400,gloss=1.),n=40); R.tube([(sx+.109*np.cos(a_),sy-.103,sz+.109*np.sin(a_)) for a_ in np.linspace(0,2*pi,41)],.0026,BR,n=7); R.lathe(J.eased([(.010,-.02),(.014,-.040),(.024,-.062),(.022,-.082),(0,-.092)],2),(sx,sy,sz),S('plain',3.2,(1.15,.84,.46),kind='glow',res=200),n=16); R.lathe([(.011,.006),(.011,-.022)],(sx,sy,sz),BRD,n=12); R.lights.append(dict(at=(sx,sy-.10,sz),w=2.2,c=(1,.68,.36),r=.022))
R.tube([(lx-.085,T+.010,lz-.03),(lx-.15,T+.004,lz-.10),(-.66,T+.003,-2.36),(-.662,T-.05,-2.415),(-.70,.30,-2.47),(-.74,.04,-2.52),(-.80,.006,-2.62),(-.86,.006,-2.78),(-.925,.03,-2.86),(-.965,.20,-2.885),(-.972,.325,-2.882)],.0030,RUBB,n=6)
# ashtray, pencils, folders, the tape, the flask
R.lathe(J.eased([(.054,.032),(.058,.033),(.060,.029),(.058,.004),(.054,0)],3),(.085,T,-2.305),V(TIN,base=.13),n=36); R.lathe(J.eased([(.054,.032),(.052,.012),(.044,.007),(0,.006)],3)[::-1],(.085,T,-2.305),V(TIN,base=.10),n=32)
for i in range(6): a_=rf.uniform(0,6.28); c=np.array([.085+rf.uniform(-.018,.018),T+.011+.003*(i%3),-2.305+rf.uniform(-.018,.018)]); w_=np.array([np.cos(a_),rf.uniform(-.04,.10),np.sin(a_)]); R.tube([c,c+w_*.014],.0038,S('plain',.55,(1.,.96,.88),res=300),n=8); R.tube([c-w_*.011,c],.0039,S('plain',.30,(1.25,.75,.36),res=300),n=8)
R.lathe([(0,.011),(.020,.0105),(.036,.008)],(.085,T,-2.305),S('plain',.20,(1.,.97,.95),res=300),n=18)
def cup(at,r_=.036,h_=.098,sp=None,pens=11,seed=1):
    x,y,z=at; sp=sp or V(TIN,base=.12); rr=np.random.default_rng(seed); R.lathe(J.eased([(r_,h_),(r_+.0015,h_-.002),(r_,h_-.006),(r_*.985,.006),(r_*.96,0)],2),at,sp,n=30); R.lathe([(r_*.96,h_),(r_*.94,.006),(0,.005)][::-1],at,V(sp,base=.05),n=26)
    for i in range(pens):
        a_=i*2*pi/pens+rr.uniform(-.2,.2); o=np.array([x+r_*.45*np.cos(a_+2.6),y+.008,z+r_*.45*np.sin(a_+2.6)]); d=np.array([x+r_*.86*np.cos(a_),y+h_,z+r_*.86*np.sin(a_)])-o; d/=np.linalg.norm(d); l=rr.uniform(.145,.185); c=[(1.35,.80,.16),(.16,.17,.19),(.20,.30,.85),(1.3,.25,.2),(.95,.70,.42),(.12,.12,.12)][rr.integers(6)]; b=.20 if max(c)>.3 else .9; e=o+d*l
        R.tube([o,e],.0036,S('plain',b,c,res=420,gloss=1.6,dull=.3),n=6); R.tube([e,e+d*.012,e+d*.017],[.0036,.0013,.0004],S('plain',.34,(1.15,.88,.58),res=420),n=6) if rr.random()<.7 else R.tube([e,e+d*.008],.0039,V(TIN,base=.3),n=8)
cup((.335,T,-2.300),pens=12,seed=3)
yy=T+.001
for i in range(7):
    w_,d_,h_=.245-.004*rf.random(),.315-.006*rf.random(),rf.uniform(.0035,.009); R.box((.600+rf.normal(0,.007),yy+h_/2,-2.195+rf.normal(0,.007)),(w_,h_*.96,d_),V(CARD,base=.30 if i%3 else .42,tint=np.array([1.05,.93,.66] if i%3 else [1.,.97,.88],'f'),fn=None if i%3 else lambda a,u,v,r:a*(.7+.3*np.abs(np.sin(v*2400.)))[:,None,None]),yaw=rf.normal(.06,.05),r=.0015); yy+=h_
B=len(R.L); R.flat((-.085,.0,-.120),(.170,0,0),(0,0,.220),S('plain',.52,(1.04,.94,.70),res=1100,fn=lambda a,u,v,r:plan(a,u,v,r,9))); turn(R,B,.10,(.598,yy+.0009,-2.19))
B=len(R.L); YEL=S('plain',.34,(1.25,.86,.12),res=600,gloss=1.8,dull=.3,edge=-.4,edge_w=.003); R.box((0,.033,0),(.062,.062,.034),YEL,r=.014,n=3); R.lathe([(0,.0195),(.018,.0192),(.020,.017)],(0,.034,0),S('plain',.05,res=500,gloss=1.5),n=24,axis='z'); R.lathe([(0,.0199),(.012,.0197)],(0,.034,0),V(TIN,base=.3),n=20,axis='z'); R.box((.022,.0035,0),(.075,.0016,.019),S('plain',.42,(1.15,.95,.35),res=900,gloss=1.),r=.0006); R.box((.0595,.000,0),(.003,.010,.019),V(TIN,base=.3),r=.001); R.box((-.002,.066,0),(.024,.006,.016),RUBB,r=.002); turn(R,B,.42,(.408,T,-1.808))
fx,fz=.655,-1.885; R.lathe(J.eased([(.040,.172),(.0425,.168),(.043,.160),(.043,.012),(.041,.002),(.036,0)],3),(fx,T,fz),V(CHR,base=.26,dull=.26),n=40); R.lathe(J.eased([(0,.243),(.030,.242),(.037,.236),(.039,.226),(.039,.180),(.041,.176),(.041,.172)],3),(fx,T,fz),S('plain',.022,res=500,gloss=2.4,dull=.24),n=40); [R.lathe([(.0435,y+.003),(.0445,y),(.0435,y-.003)],(fx,T,fz),V(CHR,base=.3),n=40) for y in (.150,.030)]
R.lathe(J.eased([(.034,.058),(.036,.056),(.036,.006),(.032,.001),(0,.001)],3),(.590,T,-1.795),S('plain',.030,res=500,gloss=2.4,dull=.24),n=34); R.lathe([(.0335,.057),(.032,.010),(0,.009)][::-1],(.590,T,-1.795),S('plain',.05,res=400,gloss=1.),n=30); R.lathe([(0,.036),(.0325,.036)],(.590,T,-1.795),S('plain',.020,(1.5,.85,.5),res=300,gloss=5.,dull=.06),n=26)
# ---- his chair
def swivel(at,yaw):
    B=len(R.L)
    for i in range(5):
        a_=i*2*pi/5+.3; d=np.array([np.sin(a_),0,np.cos(a_)]); s_=np.array([d[2],0,-d[0]]); P=[]
        for t,w_,y0,y1 in ((.03,.036,.070,.128),(.14,.030,.068,.108),(.255,.022,.064,.084),(.275,.020,.066,.080)): P.append(np.array([d*t+s_*w_/2+[0,y0,0],d*t+s_*w_/2+[0,y1-.006,0],d*t+s_*w_*.3+[0,y1,0],d*t-s_*w_*.3+[0,y1,0],d*t-s_*w_/2+[0,y1-.006,0],d*t-s_*w_/2+[0,y0,0]]))
        R.add(np.stack(P,1)[::-1],V(CHR,base=.20,dull=.34)); R.tube([d*.265+[0,.070,0],d*.265+[0,.046,0]],.006,CHR,n=8)
        for k in (-.013,.013):
            q=len(R.L); R.lathe([(0,.008),(.022,.0075),(.0245,.004),(.0245,-.004),(.022,-.0075),(0,-.008)],(0,0,0),RUBB,n=18,axis='x'); turn(R,q,a_+.6*(-1)**i,tuple(d*.272+s_*k+np.array([0,.0245,0])))
    R.lathe([(.030,.365),(.030,.33),(.019,.325),(.019,.18),(.030,.175),(.032,.13),(.040,.125),(.040,.07)],(0,0,0),V(CHR,base=.18,dull=.36),n=22); R.box((0,.375,0),(.24,.022,.26),IRON_,r=.004)
    n,m=19,19; g=np.linspace(-1,1,n); X,Z=np.meshgrid(g,g); sq=lambda a:np.sign(a)*(1-(1-np.abs(a))**1.6); U,V_=sq(X),sq(Z); k=1-.10*(np.abs(U)**5*np.abs(V_)**5); hx,hz=.245,.235
    top=.462+.022*np.sqrt(np.clip((1-np.abs(U)**6)*(1-np.abs(V_)**6),0,1))-.006*np.exp(-(U**2+V_**2)/.25)+.0015*np.sin(U*11+V_*7); HS=V(HIDE,weave=7); R.add(np.stack([U*hx*k,top,V_*hz*k],2),HS,.5,.48)
    o=np.linspace(0,2*pi,49); pr=[(1.,.462),(1.025,.450),(1.030,.428),(1.015,.405),(.96,.392)]; E8=lambda t:(np.sign(np.cos(t))*np.abs(np.cos(t))**.38,np.sign(np.sin(t))*np.abs(np.sin(t))**.38); c_,s__=E8(o); R.add(np.stack([np.stack([c_*hx*q*.985,np.full(49,y),s__*hz*q*.985],1)[::-1] for q,y in pr]),HS); R.tube([(a_*hx*1.022,.4525,b_*hz*1.022) for a_,b_ in zip(c_,s__)],.0042,HS,n=7); R.flat((-hx,.392,hz),(2*hx,0,0),(0,0,-2*hz),RUBB)
    th=-.14; ct,st=np.cos(th),np.sin(th); bk=lambda x,y,z:np.stack([x,.600+y*ct-z*st*-1*-1,-.235+y*st+z*ct],-1); n,m=23,19; gu,gv=np.linspace(-1,1,m),np.linspace(1,-1,n); U,V_=np.meshgrid(sq(gu),sq(gv)); wx=.225*(1-.06*V_); hy=.205; k=1-.12*np.abs(U)**6*np.abs(V_)**6; cr=lambda sg:sg*(.020+.020*np.sqrt(np.clip((1-np.abs(U)**6)*(1-np.abs(V_)**6),0,1)))-.030*U**2*0+.022*U**2*1
    F_=bk(U*wx*k,V_*hy*k+.005,cr(1)); K_=bk(U*wx*k,V_*hy*k+.005,cr(-1)); bt=[(-.42,.42),(.42,.42),(-.42,-.42),(.42,-.42)]
    for bu,bv in bt: d=np.hypot((U-bu)*.225,(V_-bv)*.205); F_-= (bk(0*U,0*U,1+0*U)-bk(0*U,0*U,0*U))*(.013*np.exp(-(d/.020)**2)+.004*np.exp(-(d/.055)**2))[...,None]
    R.add(F_,HS,.45,.41); R.add(K_[:,::-1],HS,.45,.41)
    for a_,b_ in ((F_[:,0],K_[:,0]),(K_[:,-1],F_[:,-1])): md=(a_+b_)/2+np.array([-.010 if a_[0,0]<0 else .010,0,0]); R.add(np.stack([b_,md,a_],1),HS)
    R.add(np.stack([K_[0],(K_[0]+F_[0])/2+[0,.010,0],F_[0]]),HS); R.add(np.stack([F_[-1],(K_[-1]+F_[-1])/2-[0,.010,0],K_[-1]]),HS)
    for bu,bv in bt: p=bk(np.array(bu*.225),np.array(bv*.205+.005),np.array(.030)); q=len(R.L); R.lathe([(0,.006),(.006,.005),(.009,.001),(.009,-.002)],(0,0,0),HS,n=12,axis='z'); turn(R,q,0,tuple(p))
    R.box((0,.47,-.268),(.050,.26,.010),V(CHR,base=.15,dull=.4),r=.003,tilt=(-.10,0)); R.box((0,.372,-.20),(.050,.010,.15),V(CHR,base=.15,dull=.4),r=.003)
    AR=V(OAK,rot=1,base=.050,gloss=3.,dull=.24)
    for s in (-1,1): R.tube([(s*.18,.375,.02),(s*.272,.380,.02),(s*.290,.42,.02),(s*.292,.60,.015),(s*.292,.640,.01)],[.010,.010,.010,.009,.009],V(CHR,base=.2,dull=.3),n=10); t=np.linspace(0,1,9); w_=np.interp(t,[0,.1,.5,.9,1],[.030,.050,.056,.052,.034]); top=np.stack([np.stack([s*.292+np.linspace(-.5,.5,7)*a_,.668+.006*np.cos(np.linspace(-1.3,1.3,7))-.010*(1-q)**2,np.full(7,-.150+.300*q)],1) for q,a_ in zip(t,w_)]); R.add(top,AR); R.add((top-[0,.024,0])[:,::-1],AR); [R.add(np.stack([top[:,j],top[:,j]-[0,.024,0]])[::1 if j==0 else -1],AR) for j in (0,-1)]; [R.add(np.stack([top[j],top[j]-[0,.024,0]])[::-1 if j==0 else 1],AR) for j in (0,-1)]
    turn(R,B,yaw,at)
swivel((.105,0,-2.655),.20)
# ---- the plain chair for whoever comes
def plain_chair(at,yaw):
    """its front to +z"""
    B=len(R.L); W=V(OAK,base=.052,gloss=1.7,dull=.36); WX=V(W,rot=1); n=15; g=np.linspace(-1,1,n); X,Z=np.meshgrid(g,g); k=1-.05*np.abs(X)**4*np.abs(Z)**4; top=.447-.0075*(1-X**2)*(1-.6*Z**2)*(1-.5*np.exp(-(X/.16)**2)*(Z>0)*Z); R.add(np.stack([X*(.212+.012*Z)*k,top,Z*.205*k],2),WX,.42,.41); pr=[(1.0,0),(1.012,-.006),(1.012,-.020),(.985,-.030)]
    o=np.linspace(0,2*pi,41); E8=np.stack([np.sign(np.cos(o))*np.abs(np.cos(o))**.28,np.sign(np.sin(o))*np.abs(np.sin(o))**.28],1); R.add(np.stack([np.stack([E8[:,0]*(.212+.012*E8[:,1])*q,np.full(41,.447+y),E8[:,1]*.205*q],1)[::-1] for q,y in pr]),WX); R.flat((-.19,.419,.19),(.38,0,0),(0,0,-.38),W)
    for s in (-1,1):
        R.tube([(s*.175,.425,.165),(s*.182,.22,.178),(s*.190,0,.192)],[.0195,.017,.0135],W,n=10); R.tube([(s*.190,0,-.235),(s*.182,.22,-.198),(s*.178,.44,-.182),(s*.182,.66,-.206),(s*.186,.900,-.262)],[.0135,.017,.0195,.018,.014],W,n=10); R.tube([(s*.186,.170,.182),(s*.186,.190,-.205)],.0085,W,n=8)
    R.tube([(-.184,.245,.177),(.184,.245,.177)],.0085,W,n=8); R.tube([(-.185,.125,-.212),(.185,.125,-.212)],.0085,W,n=8); u=np.linspace(-1,1,13); arc_=lambda y,z:np.stack([u*.192,y+.012*(1-u*u),z-.030*(1-u*u)],1)
    for y0,z0,h_ in ((.865,-.252,.088),(.490,-.186,.034)):
        P=[arc_(y0+a_*h_,z0-a_*h_*.24+b_*.011) for a_,b_ in ((.5,-.6),(.5,.6),(.42,1),(-.42,1),(-.5,.6),(-.5,-.6),(-.42,-1),(.42,-1),(.5,-.6))]; R.add(np.stack(P),WX,.4,2*h_)
    for x in np.linspace(-.138,.138,6): zz=lambda y,x=x:np.interp(y,[.49,.865],[-.186,-.252])-.030*(1-(x/.192)**2); R.add(np.stack([np.stack([[x*1.0+a_*.0125,y+.008,zz(y)+b_*.0050] for a_,b_ in ((-1,-1),(-1,1),(1,1),(1,-1),(-1,-1))]) for y in (.845,.68,.495)]),W,.05,.36)
    turn(R,B,yaw,at)
plain_chair((.800,0,-1.285),pi+.17)
# ---- the file cabinet, its drawers to the west
def cabinet(x0,x1,z0,z1,h):
    FW=((x0,z0),(x0,z1)); L=z1-z0; zc=(z0+z1)/2; R.box(((x0+x1)/2,h/2+.012,zc),(x1-x0,h-.024,z1-z0),STEEL,r=.006,n=2); R.box(((x0+x1)/2,.012,zc),(x1-x0-.02,.024,z1-z0-.02),RUBB,r=.002); rows_=[(h-.018-.300*(i+1)-.016*i,h-.018-.300*i-.016*i) for i in range(4)]
    def front(u,y0,y1,off):
        bx(FW,u,(y0+y1)/2,L-.036,y1-y0,.020,off+.010,STEEL,r=.005,n=2); yc=(y0+y1)/2; bx(FW,u,yc+.070,.092,.050,.004,off+.022,V(CHR,base=.28),r=.0012); bx(FW,u,yc+.070,.078,.036,.0012,off+.0245,S('plain',.46,(1.04,.94,.70),res=900,fn=lambda a,u_,v,r:write(a,u_,v,'~~',(u_[-1]*.5,v[-1]*.5),.012,f='ReenieBeanie-Regular.ttf',worn=0)),r=.0003)
        R.tube([pt(FW,u-.056,yc-.006,off+.020),pt(FW,u-.056,yc-.010,off+.040),pt(FW,u-.050,yc-.014,off+.047),pt(FW,u+.050,yc-.014,off+.047),pt(FW,u+.056,yc-.010,off+.040),pt(FW,u+.056,yc-.006,off+.020)],.0062,V(CHR,base=.30,dull=.26),n=12)
    for i,(y0,y1) in enumerate(rows_): front(L/2,y0,y1,.0) if i!=1 else None
    y0,y1=rows_[1]; bx(FW,L/2,(y0+y1)/2,L-.05,y1-y0-.01,.004,-.001,RUBB,r=.001); O=x0-.880-.020; front(L/2,y0,y1,O)      # the second stands open, its folders showing; where the chapter pulls it further a thing of its own goes before it (drawer_dark)
    for u in (.030,L-.030): bx(FW,u,(y0+y1)/2-.02,.006,y1-y0-.060,O+.10,O/2-.05,V(STEEL,base=.045),r=.001)
    bx(FW,L/2,y0+.018,L-.06,.006,O+.10,O/2-.05,V(STEEL,base=.03),r=.001)
    for i in range(13): o_=.012+i*(O-.03)/12; t_=(.55,(1.05,.93,.62)) if i%4 else (.40,(.75,.95,.70)); B=len(R.L); bx(FW,L/2+rf.normal(0,.002),y0+.022+.118,L-.085,.226+rf.uniform(-.006,.006),.0035,o_,V(CARD,base=.34*t_[0]/.5,tint=np.array(t_[1],'f'),fn=None),r=.0008,tilt=(rf.normal(-.05,.03),0)); bx(FW,L/2+(-.12,-.04,.04,.12)[i%4],y0+.258,.075,.022,.0035,o_-.004,V(CARD,base=.42,tint=np.array((1.05,.97,.80),'f'),fn=None),r=.0008)
    B=len(R.L); R.lathe([(0,.008),(.009,.0078),(.010,.002),(.011,0)],(0,0,0),V(CHR,base=.3),n=18,axis='z'); R.box((0,0,.0085),(.0016,.008,.001),RUBB,r=.0002); turned(B,*local(FW,L-.050,h-.040,.0))
    for s,(a_,b_) in ((1,((x0+.02,z1),(x1-.02,z1))),): pass
cabinet(1.105,XE-.012,-.850,-.395,1.320)
# on it: papers, and the hard hat
yy=1.321
for i in range(6): h_=rf.uniform(.004,.010); R.box((1.565+rf.normal(0,.006),yy+h_/2,-.545+rf.normal(0,.008)),(.215,h_*.95,.28),V(PAP,base=.44,fn=lambda a,u,v,r:a*(.72+.28*np.abs(np.sin(v*2600.)))[:,None,None]) if i%2 else V(CARD,base=.34,tint=np.array([1.05,.9,.62],'f'),fn=None),yaw=rf.normal(.05,.06),r=.0012); yy+=h_
def hat(at,yaw):
    B=len(R.L); Y_=S('plain',.36,(1.22,.84,.16),res=700,gloss=2.6,dull=.24,fn=scuffed); t=np.linspace(.02,pi/2,16); o=np.linspace(0,2*pi,57); P=[]
    for q in t: r_=np.sin(q)**.92; rb=1+.0*o; y=.128*np.cos(q)**.86; ridge=.0045*sum(np.exp(-((np.sin(o)*r_*.112-d)/.011)**2)*(np.abs(np.cos(o))>.0) for d in (-.040,0,.040))*(1-.65*(q/(pi/2))**4); P.append(np.stack([np.cos(o)*r_*.138*(1+ridge*.5),y+ridge*np.cos(q*.8),np.sin(o)*r_*.112*(1+ridge*.5)],1)[::-1])
    R.add(np.stack(P),Y_,.5,.26); e=P[-1]; w_=np.cos(o[::-1]); ou=np.stack([e[:,0]*(1.10+.20*np.clip(w_,0,1)**2),e[:,1]-.006-.010*np.clip(w_,0,1)**2,e[:,2]*1.13],1); R.add(np.stack([e,(e+ou)/2+[0,.002,0],ou,ou-[0,.0035,0],e-[0,.004,0]]),Y_); turn(R,B,yaw,at)
def scuffed(a,u,v,r):
    a=np.ascontiguousarray(a); h,w=a.shape[:2]
    for _ in range(46): x,y=r.integers(0,w),r.integers(0,h); l=int(r.exponential(14)+3); t=r.uniform(0,6.28); cv2.line(a,(x,y),(int(x+l*np.cos(t)),int(y+l*np.sin(t))),tuple(float(q) for q in a[0,0]*r.choice([.45,.6,1.5])),1,cv2.LINE_AA)
    b=cv2.resize(r.random((7,15)).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC); return a*(1-.35*np.clip(b-.55,0,1))[...,None]
hat((1.350,1.332,-.660),pi+.35)
# ---- the box fan on the floor
def boxfan(at,yaw):
    B=len(R.L); W_,H_,D_=.480,.500,.115; c=.5*H_+.022; F=V(ENAM,base=.36)
    for x,y,a_,b_ in ((0,c+H_/2-.022,W_,.044),(0,c-H_/2+.022,W_,.044),(-W_/2+.018,c,.036,H_),(W_/2-.018,c,.036,H_)): R.box((x,y,0),(a_,b_,D_),F,r=.012,n=2)
    for s in (-1,1): R.box((s*.15,.011,0),(.034,.022,.215),IRON_,r=.006)
    R.tube([(-.070,c+H_/2-.002,0),(-.066,c+H_/2+.034,0),(-.050,c+H_/2+.040,0),(.050,c+H_/2+.040,0),(.066,c+H_/2+.034,0),(.070,c+H_/2-.002,0)],.0075,IRON_,n=10); R.lathe([(0,.012),(.016,.012),(.017,0)],(.170,c+H_/2,0),RUBB,n=18)
    for sg in (1,-1):
        for k_ in range(3): o=np.linspace(k_*2*pi/3,k_*2*pi/3+.95,7); P=np.stack([np.stack([r_*np.cos(o),c+r_*np.sin(o),sg*0+.030*(np.linspace(1,-1,7))*(r_/.19)**.4],1) for r_ in np.linspace(.050,.196,7)]); R.add(P,S('plain',.20,(1.,.98,.95),res=260,gloss=1.4,dull=.4)) if sg>0 else None
        zz=sg*(D_/2-.006); [R.tube([(r_*np.cos(o),c+r_*np.sin(o),zz) for o in np.linspace(0,2*pi,49)],.0019,V(CHR,base=.22,dull=.4),n=5) for r_ in (.046,.078,.110,.142,.174,.204)]; [R.tube([(.040*np.cos(o),c+.040*np.sin(o),zz-sg*.0022),(.215*np.cos(o+.10),c+.215*np.sin(o+.10),zz-sg*.0022)],.0019,V(CHR,base=.22,dull=.4),n=5) for o in np.linspace(0,2*pi,21)[:-1]]
        q=len(R.L); R.lathe([(0,.010),(.030,.009),(.040,.003),(.042,0)],(0,0,0),V(TIN,base=.24),n=28,axis='z'); [q_.__setitem__('P',(q_['P'] if sg>0 else q_['P'][:,::-1])*[1,1,sg]+[0,c,zz]) for q_ in R.L[q:]]
        R.add(np.stack([np.stack([.212*np.cos(o_),c+.212*np.sin(o_),np.full(49,zz-sg*.004)],1),np.stack([np.sign(np.cos(o_))*np.minimum(np.abs(np.cos(o_)/np.maximum(np.abs(np.sin(o_)),np.abs(np.cos(o_)))),1)*(W_/2-.03),c+np.sign(np.sin(o_))*np.minimum(np.abs(np.sin(o_)/np.maximum(np.abs(np.sin(o_)),np.abs(np.cos(o_)))),1)*(H_/2-.03),np.full(49,zz-sg*.004)],1)])[::(-1 if sg>0 else 1)],F) if (o_:=np.linspace(0,2*pi,49)) is not None else None
    R.lathe([(.045,.040),(.050,.03),(.050,-.03),(.045,-.040)],(0,c,0),S('plain',.06,res=300),n=20,axis='z'); turn(R,B,yaw,at)
boxfan((.832,0,-.300),pi-.10); R.tube([(.60,.05,-.235),(.50,.008,-.225),(.0,.006,-.205),(-.6,.006,-.19),(-1.2,.006,-.175),(-1.44,.03,-.165),(-1.48,.20,-.155),(-1.50,.315,-.155)],.0032,RUBB,n=6)
# a tin pan under the drip, tins by the wall, the basket
def pan(x,z,r0,r1,h_): R.lathe(J.eased([(r1,h_),(r1+.005,h_+.001),(r1+.006,h_-.004),(r1,h_-.006),(r0,.003),(r0-.006,0)],2),(x,0,z),TIN,n=44); R.lathe([(r1,h_),(r0,.006),(0,.004)][::-1],(x,0,z),V(TIN,base=.17),n=40)
pan(-.885,-.365,.158,.172,.078); R.lathe([(0,.030),(.1605,.030)][::1],(-.885,0,-.365),S('plain',.030,(1.2,.85,.5),res=300,gloss=7.,dull=.04),n=40)
for x,z,h_ in ((1.615,-1.560,.205),(1.605,-1.450,.190)): R.lathe(J.eased([(.050,h_),(.0525,h_-.002),(.052,h_-.010),(.050,h_-.014),(.050,.014),(.052,.008),(.051,0)],3),(x,0,z),TIN,n=36); R.lathe([(.049,h_),(.048,.02),(0,.018)][::-1],(x,0,z),V(TIN,base=.10),n=32); [R.lathe([(.0505,y+.004),(.0520,y),(.0505,y-.004)],(x,0,z),TIN,n=36) for y in (h_*.35,h_*.66)]
def basket(x,z):
    G=V(TIN,base=.15); R.lathe(J.eased([(.136,.300),(.140,.302),(.142,.296),(.137,.290),(.108,.012),(.104,0)],2),(x,0,z),G,n=44); R.lathe([(.135,.300),(.107,.014),(0,.012)][::-1],(x,0,z),V(G,base=.09),n=40); [R.lathe([(rr+.0015,y+.005),(rr+.0045,y),(rr+.0015,y-.005)],(x,0,z),G,n=44) for y,rr in ((.205,.1265),(.095,.1160))]
    for dx,dy,dz,s in ((.02,.245,.03,.062),(-.055,.225,-.02,.056),(.048,.215,-.052,.054),(-.01,.262,-.045,.050),(-.03,.235,.062,.052)): crumple(R,(x+dx,dy,z+dz),s)
basket(.930,-2.262)
# ---- cartons: the one with a wall light in its packing, on a shut one
carton(R,(-1.430,-2.665),(.455,.415,.395),yaw=-.10,bulge=.005,label=True); B=len(R.L); openbox(R,(0,0),(.400,.315,.335),0.,0.,flaps=(.95,1.1,.9,.75),fill=None); R.flat((-.19,.235,-.155),(.38,0,0),(0,0,.31),V(PAPER,base=.22))
for dx,dz,s in ((-.13,-.08,.062),(-.12,.06,.058),(-.02,.10,.060),(.10,.09,.056),(-.03,-.11,.058),(.12,-.09,.054),(-.05,-.01,.055)): crumple(R,(dx,.262+.01*np.sin(dx*40),dz),s)
R.lathe(J.eased([(.018,.118),(.030,.115),(.060,.085),(.082,.052),(.086,.040),(.080,.034)],3),(.065,.225,.0),V(TIN,base=.30),n=34); R.tube([(.065,.345,0),(.06,.372,.0),(.02,.388,0),(-.05,.380,0),(-.10,.350,0),(-.12,.30,0)],.0080,V(BRD,base=.12),n=10); R.lathe([(.016,.03),(.019,.01),(.016,-.005)],(.065,.345,0),BRD,n=16); turn(R,B,-.16,(-1.445,.428,-2.665))
carton(R,(.985,-2.715),(.375,.300,.300),yaw=.20,bulge=.004)
# ---- boards of samples, leaning on the west wall
TL=[(.30,(.95,1.,.86)),(.060,(.55,.80,1.15)),(.34,(1.,.98,.90)),(.17,(1.05,.92,.70)),(.15,(.95,.95,.78)),(.13,(1.5,.66,.50)),(.15,(1.5,.60,.46)),(.17,(1.5,.66,.52)),(.20,(1.15,.90,.66))]
def leaning(u,w_,h_,foot,t=.013,tiles=None,tint=(1.02,.98,.88),base=.36,ya=0.):
    """seen from the room; u along the west wall"""
    an=np.arcsin(min(.6,(foot-.022)/h_)); B=len(R.L); sp=S('n_plaster',base,tint,res=420,soft=.6); R.box((0,h_/2,0),(w_,h_,t),sp,r=.002,n=1)
    if tiles:
        nx_,ny_,mg=tiles; cw,ch_=(w_-2*mg)/nx_,(h_-2*mg)/ny_*.96
        for i in range(nx_):
            for j in range(ny_): b_,t_=TL[(j*nx_+i)%9]; R.box((-w_/2+mg+cw*(i+.5),h_-mg-ch_*(j+.5),t/2+.0035),(cw-.005,ch_-.005,.008),S('n_enamel',b_*1.1,np.array(t_),res=620,gloss=2.6,dull=.22),r=.0022,sides='ZxXyY')
    c_,s_=np.cos(an),np.sin(an)
    for q in R.L[B:]: P=q['P']; q['P']=np.stack([P[...,0],P[...,1]*c_+P[...,2]*s_*-1+.001,-P[...,1]*s_+P[...,2]*c_],2)
    yw,p=local(WW,u,0,foot); turn(R,B,yw+ya,p)
leaning(UW(-1.865),.475,.800,.110,base=.33); leaning(UW(-1.890),.455,.745,.150,base=.38,tint=(1.,.99,.92)); leaning(UW(-1.955),.490,.700,.195,base=.30,tint=(1.03,.96,.84)); leaning(UW(-1.985),.440,.640,.245,tiles=(3,3,.014),base=.40)
# ---- drawings in tubes, leaning in the corner by the cabinet
for (x0,z0),(x1,z1),l,r_ in (((1.560,-1.115),(1.640,-1.060),1.40,.0330),((1.515,-1.010),(1.648,-1.000),1.05,.0290),((1.610,-1.230),(1.652,-1.175),1.22,.0270)):
    d=np.array([x1-x0,0,z1-z0]); y=np.sqrt(l*l-(d@d)); rolled((x0,.006,z0),(x1,y,z1),r_,None,int(l*10),(1.,.97,.90))
# ---- on the walls
def pinned(W_,u,y,w_,h_,fn,base=.50,tint=(1.03,.97,.86),ang=None,col=None,res=900,curl=1.,z=.0045):
    """a sheet held by one pin: it hangs a little askew and its foot comes off the wall"""
    E_,N_=E3(W_); ang=rf.normal(0,.035) if ang is None else ang; c_,s_=np.cos(ang),np.sin(ang); a_=E_*c_+np.array([0,s_,0]); b_=-E_*s_+np.array([0,c_,0]); X=np.linspace(-1,1,7); Y=np.linspace(1,-1,8); k=rf.uniform(-1,1); o=pt(W_,u,y); Q=np.array([[o+a_*x*w_/2+b_*q*h_/2+N_*(z+curl*(.0075*max(0,-q-.1)**2*(1+.8*k*x)+.0035*abs(x)**3*max(0,.5-q*.5)+.0018*np.sin(2.5*q+k*3.))) for x in X] for q in Y]); sp=S('plain',base,tint,res=res,fn=fn,gloss=.15,dull=.6) if not isinstance(fn,str) else S(fn,base,tint,res=res,fn=bordered,gloss=.5,dull=.4); R.add(Q,sp,w_,h_)
    B=len(R.L); c=col or [(1.3,.20,.16),(.15,.55,.25),(1.25,.9,.2),(.2,.35,.9),(.95,.92,.85)][rf.integers(5)]; R.lathe(J.eased([(0,.0125),(.0042,.0118),(.0052,.0098),(.0034,.0072),(.0030,.0040),(.0050,.0022),(.0052,.001)],2),(0,0,0),S('plain',.28,c,res=500,gloss=2.4,dull=.2),n=12,axis='z'); p=o+b_*(h_/2-.014); turned(B,local(W_,0,0)[0],tuple(p+N_*(z+.0005)))
def bordered(a,u,v,r): m=.004; k=(np.minimum(u,u[-1]-u)[None]<m)|(np.minimum(v,v[-1]-v)[:,None]<m); g=a@np.array([.35,.5,.15],'f'); a=(g[...,None]*np.array([1.06,.96,.78]))*.75+a*.25; a[k]=(.46,.42,.34); return a
def typed(kind=0):
    def fn(a,u,v,r):
        h,w=a.shape[:2]; k=w/u[-1]; a=np.ascontiguousarray(a); ink=tuple(float(q) for q in a[0,0]*.30); gr=tuple(float(q) for q in a[0,0]*.62); W_,H_=u[-1],v[-1]; y=.030; P=lambda x,y_:(int(x*k),int(y_*k))
        cv2.rectangle(a,P(W_*.30,.014),P(W_*.70,.018),ink,-1) if kind!=2 else None
        while y<H_-.020:
            if kind==1 and r.random()<.16: cv2.rectangle(a,P(.014,y),P(W_-.014,y+.016),gr,1); [cv2.line(a,P(.014+(W_-.028)*q,y),P(.014+(W_-.028)*q,y+.016),gr,1) for q in (.3,.55,.8)]; y+=.020; continue
            x=.014+(0 if r.random()<.8 else .02); e=W_-.014-(r.uniform(0,.5)*W_*.6 if r.random()<.25 else 0)
            while x<e: l=r.uniform(.004,.017); cv2.line(a,P(x,y),P(min(x+l,e),y),ink if r.random()<.9 else gr,max(1,int(.0011*k))); x+=l+.0026
            y+=.0062 if r.random()<.85 else .013
        if kind!=2: cv2.polylines(a,[np.array([P(W_*.55+.004*i,H_-.014+.0045*np.sin(i*1.9+np.sin(i)))for i in range(14)],np.int32)],False,(.05,.06,.16),max(1,int(.0008*k)),cv2.LINE_AA)
        b=cv2.resize(r.random((5,4)).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC); return a*(1+.14*(b-.5))[...,None]
    return fn
note=lambda a,u,v,r:scrawl(a,u,v,r)
def sketch(a,u,v,r): return plan(a,u,v,r,int(r.integers(99)))
# by the lookout
for u,y,w_,h_,f,b_,t_ in ((UN(.625),1.965,.215,.155,typed(1),.56,(1.02,.98,.92)),(UN(.905),1.880,.185,.255,typed(0),.50,(1.06,.95,.70)),(UN(.625),1.590,.170,.215,'n_ph4',.62,(1,1,1)),(UN(.860),1.600,.135,.095,note,.54,(1.02,.97,.84)),(UN(.895),1.395,.125,.160,note,.50,(1.05,.95,.74)),(UN(-1.275),1.630,.175,.235,typed(0),.54,(1.02,.98,.90)),(UN(-1.290),1.375,.150,.120,note,.50,(1.05,.96,.78))): pinned(NW,u,y,w_,h_,f,b_,t_)
for u,y,w_,h_,f,b_,t_ in ((US(.085),1.690,.140,.120,sketch,.50,(1.05,.95,.72)),(US(-.085),1.545,.125,.185,typed(0),.52,(.98,.98,.96)),(US(.120),1.415,.155,.130,sketch,.50,(1.05,.95,.74)),(US(-.100),1.255,.195,.290,typed(1),.54,(1.02,.98,.90)),(US(.090),1.170,.130,.110,note,.50,(1.06,.96,.72)),(US(1.495),1.745,.175,.270,typed(0),.54,(1.02,.98,.90)),(US(1.420),1.545,.130,.105,note,.50,(1.03,.97,.84))): pinned(SW,u,y,w_,h_,f,b_,t_)
# the calendar
E_,N_=E3(EW); cu,cy_=UE(-1.462),1.560; X=np.linspace(-1,1,7); Y=np.linspace(1,-1,10); R.add(np.array([[pt(EW,cu+x*.165,cy_+y*.250,.0065+.010*max(0,-y-.25)**2*(1+.4*x)+.002*abs(x)**3) for x in X] for y in Y]),S('n_calendar',.60,(1.02,.98,.90),res=1400,crop=(.012,.008,.985,.990),gloss=1.,dull=.3),.330,.500); bx(EW,cu,cy_,.326,.492,.0035,.0022,PAP,r=.0008); B=len(R.L); R.lathe([(0,.010),(.004,.009),(.006,.004),(.007,0)],(0,0,0),BR,n=12,axis='z'); turned(B,*local(EW,cu,cy_+.232,.008))
def framed_(W_,u,y,w_,h_,what,base,ang=0.,bw=.024):
    B=len(R.L); pr=J.arc((0,0),(.001,.014),(.006,.021),(.013,.021),(.018,.015),(.023,.011),(.024,.008)); J.ring(R,(-w_/2,h_/2,0),(w_,0,0),(0,-h_,0),(0,0,1),pr,V(OAK,base=.045,gloss=2.4)); R.flat((-w_/2+.022,h_/2-.022,.0085),(w_-.044,0,0),(0,-h_+.044,0),S(what,base,(1.02,.98,.90),res=1300,crop=(.10,.05,.93,.95),gloss=3.,dull=.06)); c_,s_=np.cos(ang),np.sin(ang)
    for q in R.L[B:]: P=q['P']; q['P']=np.stack([P[...,0]*c_-P[...,1]*s_,P[...,0]*s_+P[...,1]*c_,P[...,2]],2)
    turned(B,*local(W_,u,y,.0))
framed_(EW,UE(-.800),1.950,.215,.275,'n_ship',.50,-.012); framed_(EW,UE(-.470),1.895,.230,.290,'n_leaf',.56,.010)
# the clock: twenty past four
def face_(a,u,v,r):
    h,w=a.shape[:2]; k=w/u[-1]; c=u[-1]/2; a=np.ascontiguousarray(a)
    for i in range(60): t=i*pi/30; q=.118; l=.010 if i%5==0 else .005; cv2.line(a,(int((c+q*np.sin(t))*k),int((c-q*np.cos(t))*k)),(int((c+(q-l)*np.sin(t))*k),int((c-(q-l)*np.cos(t))*k)),(.02,.018,.016),max(1,int((.0026 if i%5==0 else .0010)*k)),cv2.LINE_AA)
    for i in range(1,13): t=i*pi/6; a=write(a,u,v,str(i),(c+.093*np.sin(t),c-.093*np.cos(t)),.021,f='Inter-Variable.ttf',worn=0,much=.96)
    return a
B=len(R.L); o=np.linspace(0,2*pi,57); n_=40; t_=(np.arange(n_)+.5)/n_*2-1; X,Y=np.meshgrid(t_,t_); R.flat((-.130,.130,.018),(.260,0,0),(0,-.260,0),S('plain',.56,(1.02,.98,.88),res=1500,fn=face_,gloss=2.4,dull=.08),n_,n_,cut=(X**2+Y**2)>1.0); R.lathe(J.eased([(.126,.019),(.129,.034),(.136,.040),(.145,.036),(.149,.022),(.149,0)],3),(0,0,0),S('plain',.016,res=500,gloss=3.,dull=.2),n=56,axis='z')
for an,l,w_,zz in ((2*pi*(4+20/60)/12,.062,.0062,.0225),(2*pi*20/60,.096,.0044,.0245)): d=np.array([np.sin(an),np.cos(an),0]); s_=np.array([d[1],-d[0],0]); R.add(np.array([[d*-.018-s_*w_/2+[0,0,zz],d*-.018+s_*w_/2+[0,0,zz]],[d*l-s_*w_*.3+[0,0,zz],d*l+s_*w_*.3+[0,0,zz]]])[::-1],S('plain',.018,res=500))
d=np.array([np.sin(3.9),np.cos(3.9),0]); R.tube([d*-.03+[0,0,.0265],d*.100+[0,0,.0265]],.0008,S('plain',.20,(1.4,.3,.2),res=300),n=5); R.lathe([(0,.029),(.005,.028),(.006,.020)],(0,0,0),RUBB,n=14,axis='z'); turned(B,*local(SW,US(0.),2.215,.0))
# the cork board: photographs of what he found there, permits, a red thread between them
def corky(a,u,v,r):
    h,w=a.shape[:2]; n1=r.random((h//3+2,w//3+2)).astype('f'); n1=cv2.resize(n1,(w,h),interpolation=cv2.INTER_CUBIC); n2=cv2.resize(r.random((h//9+2,w//9+2)).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC); d=(n1>.80)*.45+(n2>.90)*.12; return a*(1.12-.35*n1-d*.8)[...,None]
b0,b1,by0,by1=UW(-1.765),UW(-2.745),1.262,2.038; E_,N_=E3(WW); R.flat(pt(WW,b0,by1,.008),E_*(b1-b0),[0,-(by1-by0),0],S('plain',.20,(1.25,.86,.46),res=520,fn=corky)); J.ring(R,pt(WW,b0-.010,by1+.010,0),E_*(b1-b0+.02),[0,-(by1-by0+.02),0],N_,J.arc((0,0),(.001,.018),(.006,.024),(.026,.024),(.032,.018),(.035,.008)),V(OAK,base=.070))
bu=lambda f:b0+.045+f*(b1-b0-.09); bv=lambda f:by1-.045-f*(by1-by0-.09); TH={}
for n_,fu,fv,w_,h_,f,b_ in (('a',.085,.10,.150,.110,'n_ph1',.60),('b',.335,.10,.150,.100,'n_ph5',.60),('c',.560,.10,.110,.130,'n_ph6',.58),('d',.745,.11,.105,.130,note,.50),('e',.945,.10,.135,.105,'n_ph3',.60),('f',.130,.33,.140,.105,sketch,.34),('g',.370,.44,.200,.290,sketch,.56),('h',.640,.30,.100,.062,note,.48),('i',.800,.31,.190,.060,note,.42),('j',.945,.42,.150,.270,typed(0),.56),('k',.075,.62,.075,.190,'n_ph2',.58),('l',.540,.66,.095,.090,note,.36),('m',.745,.68,.130,.215,'n_house',.60),('n',.945,.80,.165,.230,typed(1),.55),('o',.580,.86,.115,.165,typed(0),.54),('p',.205,.90,.120,.100,note,.52),('q',.420,.90,.110,.075,'n_ph4',.56)):
    tt=(1.03,.97,.84) if n_ not in 'fl' else (.72,.86,1.10); pinned(WW,bu(fu),bv(fv),w_,h_,f,b_,tt,z=.011,curl=.55,res=1000); TH[n_]=pt(WW,bu(fu),bv(fv)+h_/2-.014,.026)
for p_,q_ in (('a','c'),('c','d'),('d','o'),('a','f')): a_,b_=TH[p_],TH[q_]; t=np.linspace(0,1,9)[:,None]; R.tube(a_+(b_-a_)*t-np.array([0,1,0])*.012*np.sin(t*pi),.0010,S('plain',.24,(1.6,.18,.16),res=200),n=4)
# on the window's stool: pencils, a rule
cup((.615,.956,.060),.030,.088,pens=8,seed=9); R.box((.94,.9585,-.03),(.46,.004,.030),V(OAK,rot=1,base=.14),yaw=.06,r=.0012); R.tube([(.72,.960,.025),(.845,.960,.018)],.0036,S('plain',.30,(1.3,.72,.14),res=500,gloss=1.5),n=6)
