# outside.py: the gable, the long sides, the slates, the steeple; the porch on its two columns; the stair up to the loft
slope=(RG-EV)/8.; under=lambda u,y:y<EV+ (8-np.abs(u-8))*slope-.10
# ---- the gable to the street, both sides of the tower, with the large saint in his niche on the left
oS=(2.75,1.10,3.0,5.0); kG=lambda u,y:under(u,y)&~inside(u,y,oS,.02)
R.tag='front'
for a,b,sd in ((0,8-TW,3),(8+TW,16,4)):
    blocks(R,GF,a,b,1.02,EV,STONE,kG,seed=sd); R.tag='high'; blocks(R,GF,a,b,EV,RG,STONE,kG,seed=sd+20); R.tag='front'; joints(GF,a,b,.9,RG,kG); m=(a+b)/2; bx(R,GF,m,.49,b-a,1.0,.26,.06,STONE,r=.02,n=5); moulding(GF,a,b,1.02,PLI,off=.19); cap(GF,a,b,1.085,.20)
R.tag='front'; framed(GF,oS,HOOD*[.9,1.],.42); n_=np.linspace(-pi/2,pi/2,15); put(R,[[pt(GF,oS[0]+.56*np.sin(a),y,-.02-.44*np.cos(a)) for a in n_] for y in (6.0,3.0)],V(TRIM,base=.30),E3(GF)[1]); bx(R,GF,oS[0],3.08,.62,.20,.44,-.20,TRIM,r=.02); saint(pt(GF,oS[0],3.28,-.20),0.,2.15,STAT,4)
for u in (.45,15.55): buttress(GF,u,.92,[(3.0,.66),(6.3,.48),(8.3,.30)])
R.tag='trim' if 0 else 'front'
for s in (-1,1):                                         # the raking cornice, wood painted like the stone
    p,q=np.array([s*8.62,EV-.62*slope+.02,ZF+.16]),np.array([s*2.45,RG-2.45*slope+.02,ZF+.16]); beam(R,p,q,.34,.26,V(TRIM,base=.44,rot=1,res=300),r=.02); beam(R,p+[0,.15,.05],q+[0,.15,.05],.46,.07,V(TRIM,base=.46,rot=1,res=300),r=.02); beam(R,p+[0,-.17,-.02],q+[0,-.17,-.02],.20,.10,V(TRIM,base=.42,rot=1,res=300),r=.02)
# ---- the long sides: windows, buttresses, string courses
WZ=(-13.7,-19.1,-25.2,-31.4); BZ=(-11.3,-16.4,-22.1,-28.3,-34.8)
R.tag='side'
for W_,U_,sd in ((WN,UW,11),(EN,UE,12)):
    O=[(U_(z),1.4,3.6,6.4) for z in WZ]; kp=lambda u,y:np.logical_and.reduce([~inside(u,y,o,.02) for o in O]); blocks(R,W_,0,28,1.02,EV-.30,STONE,kp,seed=sd,step=.14); joints(W_,0,28,.9,EV-.1,kp); bx(R,W_,14,.49,28,1.0,.26,.06,STONE,r=.02,n=24); moulding(W_,0,28,1.02,PLI,off=.19); cap(W_,0,28,1.085,.20); moulding(W_,0,28,EV-.18,CORN*[.7,1.],ends=(1,1))
    for o in O: framed(W_,o,HOOD,.26); pane(R,W_,o,-.24,WINO)
    for z in BZ: buttress(W_,U_(z),.84,[(3.2,.66),(6.3,.46),(8.0,.28)],res=420)
R.tag='far'; blocks(R,BK,0,16,1.02,RG,STONE,lambda u,y:under(u,y)&~inside(u,y,(8.,3.4,4.2,7.0),.02),seed=5,step=.16); joints(BK,0,16,.0,RG,lambda u,y:under(u,y)&~inside(u,y,(8.,3.4,4.2,7.0),.02)); framed(BK,(8.,3.4,4.2,7.0),HOOD*[1.3,1.3],.26); pane(R,BK,(8.,3.4,4.2,7.0),-.24,V(WINO,m='j_altar'))
# ---- slates: every course laps the one below it, every slate its own grey
R.tag='roof'
def slates(a,u,v,r):
    w=.24; n=int(u[-1]/w)+2; o=r.uniform(0,w); i=((u+o)/w).astype(int); t=r.normal(1,.16,n+1)[i]; h=r.normal(0,.03,(n+1,3))[i]; e=np.minimum((u+o)%w,w-(u+o)%w); a=a*(t[None,:,None]*(1+h[None])); a=a*np.where(e<.005,.35,1.)[None,:,None]; g=cv2.resize(r.random((max(2,len(v)//6),max(2,len(u)//14))).astype('f'),(len(u),len(v)),interpolation=cv2.INTER_CUBIC); m=np.clip((g-.72)*3,0,.5)[...,None]; return (a*(.80+.4*g[...,None])*(1-m)+m*np.array([.13,.12,.07]))*np.clip(v/.02,.4,1)[:,None,None]
SL=V(SLATE,fn=slates); z0,z1=ZB-.45,ZF+.35; n=34
for s in (-1,1):
    for i in range(n):
        t0,t1=i/n,(i+1.12)/n; A=lambda t,l:np.array([s*8.55*(1-t),EV-.55*slope+.22+ (8.55*slope)*t+l]); p,q=A(t0,.030),A(min(1,t1),.004); zz=np.linspace(z1,z0,15); put(R,[[(q[0],q[1],z) for z in zz],[(p[0],p[1],z) for z in zz]],SL,(s*.5,1,0))
    for z in (z1,z0): put(R,[[(s*8.55,EV-.55*slope+.25,z),(0,RG+.25,z)],[(s*8.55,EV-.55*slope-.02,z),(0,RG-.02,z)]],V(TRIM,rot=1),(0,0,1 if z==z1 else -1))
    beam(R,(s*8.60,EV-.62*slope+.18,z1),(s*8.60,EV-.62*slope+.18,z0),.13,.12,S('plain',.10,(1.,1.,1.),res=200,gloss=1.),r=.04)
    put(R,[[(s*8.05,EV-.06,z1),(s*8.05,EV-.06,z0)],[(s*8.58,EV-.62*slope+.10,z1),(s*8.58,EV-.62*slope+.10,z0)]],V(BOARD,base=.10),(0,-1,0))
beam(R,(0,RG+.27,z1),(0,RG+.27,z0),.30,.09,V(SLATE,base=.06),r=.03)
# ---- the bell stage, three steps and the cross
R.tag='high'; zc=(ZT+ZF)/2
def box4(w,d,y0,y1,sp,seed,h=.5,hole=None):
    for W_ in (((-w/2,zc+d/2),(w/2,zc+d/2)),((w/2,zc+d/2),(w/2,zc-d/2)),((w/2,zc-d/2),(-w/2,zc-d/2)),((-w/2,zc-d/2),(-w/2,zc+d/2))):
        L=fr(*W_)[4]; kp=None if hole is None else (lambda u,y,L=L:~((np.abs(u-L/2)<.52)&(y>hole[0])&(y<hole[1]))); blocks(R,W_,0,L,y0,y1,sp,kp,seed=seed,h=h,L=1.0,step=.07); joints(W_,0,L,y0,y1,kp); seed+=1; yield W_,L
def slab(w,d,y,h,sp=TRIM,prof=True):
    for W_ in (((-w/2,zc+d/2),(w/2,zc+d/2)),((w/2,zc+d/2),(w/2,zc-d/2)),((w/2,zc-d/2),(-w/2,zc-d/2)),((-w/2,zc-d/2),(-w/2,zc+d/2))): moulding(W_,0,fr(*W_)[4],y+h,np.array([(0,-.06),(0,.16),(-.05,.17),(-.07,.13),(-.12,.10),(-h,.0)]),sp,ends=(1,1)) if 0 else J.run(R,*W_,y+h,J.arc((0,-.02),(0,.16),(-.05,.17),(-.07,.13),(-.12,.10),(-h,.0)),V(sp,rot=1),ends=(1,1))
    R.flat((-w/2-.15,y+h,zc-d/2-.15),(w+.3,0,0),(0,0,d+.3),sp)
slab(5.,3.6,HT-.12,.20)
for W_,L in box4(3.44,3.44,HT+.08,14.5,STONE,90,hole=(12.9,14.1)):
    for x in (-.60,.60): bx(R,W_,L/2+x,13.5,.16,1.40,.20,-.02,TRIM,r=.012)
    for y in (12.84,14.17): bx(R,W_,L/2,y,1.44,.15,.26,.01,TRIM,r=.014)
    for i in range(7): y=12.98+i*.165; q=[pt(W_,L/2-.53,y+.10,-.20),pt(W_,L/2+.53,y+.10,-.20)],[pt(W_,L/2-.53,y,-.04),pt(W_,L/2+.53,y,-.04)]; put(R,q,V(BOARD,base=.05,rot=1),E3(W_)[1]+[0,1,0]); put(R,np.array(q)-[0,.02,0],V(BOARD,base=.03,rot=1),-E3(W_)[1]+[0,-1,0]); bx(R,W_,L/2,y+.0,1.06,.022,.014,-.04,V(BOARD,base=.06),r=.003)
    skin(R,W_,L/2-.55,L/2+.55,12.9,14.1,V(BOARD,base=.008),out=-.30)
slab(3.44,3.44,14.46,.20); y=14.66
for i,h in enumerate((1.5,1.2,.8)):
    a=2.4-.6*i; list(box4(a,a,y,y+h-.1,STONE,120+i*5,h=.42)); slab(a,a,y+h-.14,.16); y+=h
R.lathe([(.14,.50),(.15,.42),(.52,.08),(.62,.0)],(0,y+.02,zc),TRIM,n=4,turn=pi/4,smooth=False); R.box((0,y+1.15,zc),(.13,1.5,.13),IRON,r=.02); R.box((0,y+1.42,zc),(.86,.13,.13),IRON,r=.02)
for dx,dy in ((-.45,0),(.45,0),(0,.50)): t=np.linspace(0,pi,9); R.lathe(np.stack([.085*np.sin(t),.085*np.cos(t)],1),(dx,y+1.42+dy,zc),IRON,n=14)
# ---- the porch: two steps, a floor of flags, two columns, what they carry
R.tag='porch'; PX,PZ0,PZ1=3.0,-3.4,ZT
def step(x0,x1,z0,z1,y,h,sp,n=5,seed=0):
    """a worn tread of long stones, its nose rounded and hollowed a little where people walk"""
    r=np.random.default_rng(seed); x=x0
    while x<x1-.05:
        l=(x1-x0)/n*r.uniform(.8,1.25); xe=min(x1,x+l); xe=x1 if x1-xe<.35 else xe; a,b=x+.003,xe-.003; x=xe; us=np.concatenate([[a,a+.008],np.linspace(a+.03,b-.03,6),[b-.008,b]]); q=[(z0,0.),( (z0+z1)/2,0.),(z1-.045,0.)]+[(z1-.045+.045*np.sin(t),-.045+.045*np.cos(t)) for t in np.linspace(.3,pi/2,5)]+[(z1,-h*.6),(z1-.004,-h)]; q=np.array(q); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]); wear=-.010*np.exp(-(us/1.1)**2); e=np.where((us<a+.002)|(us>b-.002),-.008,np.where((us<a+.01)|(us>b-.01),-.002,0)); dz=r.uniform(-.003,.003)
        P=np.array([[(u,y+yy+(w_+e_+dz)*(1 if k<8 else 0),zz) for u,w_,e_ in zip(us,wear,e)] for k,(zz,yy) in enumerate(q)]); t=r.normal(1,.10); put(R,P,V(sp,base=sp['base']*t),(0,1,.6),w=b-a,h=s[-1],U=(us-a)/(b-a),W=s/s[-1])
ST=V(FLAG,base=.30,gloss=1.3,dull=.36); step(-PX-.35,PX+.35,PZ0-.02,PZ0+1.02,.167,.20,ST,5,1); step(-PX,PX,PZ0-.02,PZ0+.52,.333,.18,ST,4,2)
def flags(x0,x1,z0,z1,y,sp,n,m,seed,g=.006,tilt=.0016,nose=None):
    r=np.random.default_rng(seed); zs=np.linspace(z0,z1,m+1)
    for i in range(m):
        xs=np.linspace(x0,x1,n+1); xs[1:-1]+=r.uniform(-.12,.12,n-1)+(.5*(x1-x0)/n if i%2 else 0)*0; xs=np.sort(np.concatenate([[x0],xs[1:-1]+((x1-x0)/n*.45 if i%2 else 0),[x1]])); xs=xs[np.concatenate([[True],np.diff(xs)>.2])]; xs[-1]=x1
        for a,b in zip(xs,xs[1:]):
            us=np.array([a+g/2,a+g/2+.004,a+g/2+.014,(a+b)/2,b-g/2-.014,b-g/2-.004,b-g/2]); ws=np.array([zs[i]+g/2,zs[i]+g/2+.004,zs[i]+g/2+.014,(zs[i]+zs[i+1])/2,zs[i+1]-g/2-.014,zs[i+1]-g/2-.004,zs[i+1]-g/2]); e=np.array([.008,.002,0,0,0,.002,.008]); dy=r.uniform(-.002,.002); tx,tz=r.uniform(-tilt,tilt,2)
            P=np.array([[(u,y+dy-max(ei,ej)+tx*(u-a)+tz*(w-zs[i]),w) for u,ei in zip(us,e)] for w,ej in zip(ws,e)]); t=r.normal(1,.12); put(R,P,V(sp,base=sp['base']*t,rot=int(r.random()<.4)),(0,1,0),w=b-a,h=zs[i+1]-zs[i],U=(us-a)/(b-a),W=(ws-zs[i])/(zs[i+1]-zs[i]))
    R.flat((x0,y-.010,z0),(x1-x0,0,0),(0,0,z1-z0),MORT)
flags(-PX,PX,PZ1,PZ0-.36,FL,FLAG,5,3,3); step(-PX,PX,PZ0-.36,PZ0+.02,FL,.17,V(FLAG,base=.28),4,4)
for s in (-1,1): put(R,[[(s*PX,FL-.006,PZ1),(s*PX,FL-.006,PZ0)],[(s*PX,-.02,PZ1),(s*PX,-.02,PZ0)]],STONE,(s,0,0)); put(R,[[(s*(PX),.32,PZ0),(s*(PX),.32,PZ0+.5)],[(s*(PX),-.02,PZ0),(s*(PX),-.02,PZ0+.5)]],STONE,(s,0,0)); put(R,[[(s*(PX+.35),.155,PZ0),(s*(PX+.35),.155,PZ0+1.0)],[(s*(PX+.35),-.02,PZ0),(s*(PX+.35),-.02,PZ0+1.0)]],STONE,(s,0,0)); put(R,[[(s*PX,.16,PZ0),(s*(PX+.36),.16,PZ0)],[(s*PX,-.02,PZ0),(s*(PX+.36),-.02,PZ0)]],STONE,(0,0,-1)); R.flat((s*PX if s>0 else -PX-.35,.166,PZ0),(.35,0,0),(0,0,.5),ST) if 0 else None
COL=V(TRIM,res=560,base=.48)
for s in (-1,1):
    x,z=s*2.4,-3.85; R.box((x,FL+.07,z),(.80,.15,.80),TRIM,r=.016,n=2)
    R.lathe([(.245,3.63),(.262,3.60),(.262,3.56),(.248,3.54)],(x,FL,z),COL,n=40); R.lathe(J.eased([(.372,.145),(.392,.175),(.380,.215),(.335,.235),(.322,.25),(.330,.275),(.318,.30),(.292,.315)][::-1],3),(x,FL,z),COL,n=44)
    t=np.linspace(0,1,24); a=np.linspace(0,2*pi,41); rr_=.290-.046*t**1.7; yy=.31+3.24*t; P=np.stack([x+rr_[:,None]*np.sin(a),np.repeat((FL+yy)[:,None],41,1),z+rr_[:,None]*np.cos(a)],2)[::-1]; 
    for i0,i1 in ((0,8),(8,16),(16,23)): R.add(P[i0:i1+1],V(COL,base=.48*R.r.uniform(.94,1.06)))
    for yj in (yy[7],yy[15]): R.lathe([(.290-.046*((yj-.31)/3.24)**1.7+.0006,yj+.003),(.290-.046*((yj-.31)/3.24)**1.7+.0006,yj-.003)],(x,FL,z),V(MORT,base=.20),n=40)
    R.lathe(J.eased([(.245,3.62),(.25,3.68),(.275,3.72),(.335,3.765),(.365,3.80),(.366,3.815)][::-1],3),(x,FL,z),COL,n=44); R.box((x,FL+3.875,z),(.78,.13,.78),TRIM,r=.014,n=2)
    bx(R,SF,TW+s*2.4 if 0 else TW+s*2.4,FL+1.95,.02,.02,.02,-.2,TRIM) if 0 else None
# what lies on the columns: a beam in three faces, a cornice, a low wall with a block at each corner
Y0_,Y1_=4.44,4.78
def round3(x,z0,z1,y,prof,sp,ends=True):
    for W_,e in ((((-x,z1),(x,z1)),(1,1)),(((x,z1),(x,z0)),(1,0)),(((-x,z0),(-x,z1)),(0,1))): J.run(R,*W_,y,prof,V(sp,rot=1),ends=e)
    return
for W_,L in ((((-3.02,PZ0+.02),(3.02,PZ0+.02)),6.04),(((3.02,PZ0+.02),(3.02,ZT)),3.02),(((-3.02,ZT),(-3.02,PZ0+.02)),3.02)):
    n=max(1,round(L/1.5)); [bx(R,W_,L*(i+.5)/n,4.61,L/n-.004,.34,.10,-.05,TRIM,r=.010,n=2) for i in range(n)]
for W_,L in ((((2.50,PZ0-.50),(-2.50,PZ0-.50)),5.0),(((-2.50,PZ0-.50),(-2.50,ZT)),2.5),(((2.50,ZT),(2.50,PZ0-.50)),2.5)): put(R,[[pt(W_,0,4.78),pt(W_,L,4.78)],[pt(W_,0,4.44),pt(W_,L,4.44)]],TRIM,E3(W_)[1])
for p,w,d in (((0,4.442,PZ0-.24),6.04,.52),((-2.76,4.442,(PZ0-.5+ZT)/2),.52,2.5),((2.76,4.442,(PZ0-.5+ZT)/2),.52,2.5)): put(R,[[(p[0]-w/2,p[1],p[2]-d/2),(p[0]+w/2,p[1],p[2]-d/2)],[(p[0]-w/2,p[1],p[2]+d/2),(p[0]+w/2,p[1],p[2]+d/2)]],TRIM,(0,-1,0))
round3(3.02,ZT,PZ0+.02,4.94,J.arc((0,-.5),(.0,.13),(-.02,.19),(-.05,.19),(-.075,.13),(-.115,.10),(-.16,0)),TRIM)
for W_,L in ((((-3.02,PZ0+.02),(3.02,PZ0+.02)),6.04),(((3.02,PZ0+.02),(3.02,ZT)),3.02),(((-3.02,ZT),(-3.02,PZ0+.02)),3.02)): n=max(1,round(L/1.5)); [bx(R,W_,L*(i+.5)/n,5.045,L/n-.004,.22,.12,-.06,STONE,r=.010,n=2) for i in range(n)]
round3(3.02,ZT,PZ0+.02,5.25,J.arc((.02,-.9),(.0,.10),(-.02,.15),(-.045,.15),(-.065,.09),(-.10,0)),TRIM); R.flat((-2.9,5.20,ZT),(5.8,0,0),(0,0,3.0),V(TRIM,base=.22))
for s in (-1,1): R.box((s*2.66,5.43,PZ0-.36),(.74,.34,.74),STONE,r=.014,n=2); R.box((s*2.66,5.62,PZ0-.36),(.84,.07,.84),TRIM,r=.014)
for i in range(15): x=-2.5+5.0*(i+.5)/15; R.box((x,4.755,(ZT+PZ0-.5)/2),(5.0/15-.006,.03,2.5),V(BOARD,rot=0,base=.080*R.r.uniform(.8,1.2),off=tuple(R.r.uniform(0,3,2))),r=.005,sides='yxX')
for z in (ZT+.06,PZ0-.56): R.box((0,4.70,z),(5.0,.09,.10),BOARDX,r=.012)
for x in (-2.44,2.44): R.box((x,4.70,(ZT+PZ0-.5)/2),(.10,.09,2.5),BOARD,r=.012)
# the lantern on its chain
LX,LZ,LY=0.,-5.0,3.42
def lantern(x,y,z,k=1.,chain=4.72,glow=5.):
    B=len(R.L); R.lathe([(.0,.60),(.012,.60),(.02,.56),(.04,.545),(.045,.52),(.10,.47),(.205,.415),(.215,.40),(.20,.395),(.0,.395)],(0,0,0),IRON,n=6,smooth=False); R.lathe([(0,.035),(.145,.03),(.150,.015),(.13,.0),(.06,-.02),(.025,-.05),(.018,-.075),(0,-.085)],(0,0,0),IRON,n=6,smooth=False)
    for i in range(6):
        a=i*pi/3; c,s_=np.sin(a),np.cos(a); bar3(R,(.138*c,.02,.138*s_),(.190*c,.40,.190*s_),.0075,IRON,6); R.lathe([(0,.030),(.010,.02),(.006,0)],(.205*c,.415,.205*s_),IRON,n=8); a2=a+pi/3; 
        for f in (.0,1.): r0,y0=(.138,.030) if f==0 else (.188,.392); bar3(R,(r0*c,y0,r0*s_),(r0*np.sin(a2),y0,r0*np.cos(a2)),.006,IRON,6)
        q=np.array([[(.186*c,.392,.186*s_),(.186*np.sin(a2),.392,.186*np.cos(a2))],[(.136*c,.03,.136*s_),(.136*np.sin(a2),.03,.136*np.cos(a2))]]); m=q.mean((0,1)); put(R,q,S('plain',.5,(1.,.9,.7),kind='glass',res=200,gloss=10.,dull=.05),(m[0],0,m[2]))
    R.lathe([(0,.215),(.020,.205),(.026,.17),(.022,.04),(.03,.03)],(0,0,0),S('plain',.55,(1.,.92,.75),res=300),n=14); t=np.linspace(0,1,9); R.lathe([(0,.34),(.008,.315),(.017,.27),(.020,.245),(.013,.220),(0,.214)],(0,0,0),S('plain',glow,(1.,.66,.28),kind='glow',res=300),n=12)
    for q in R.L[B:]: q['P']=q['P']*k+np.array([x,y,z])
    yy=y+.60*k; i=0
    while yy<chain: t=np.linspace(0,2*pi,13); w_,h_=.011,.021; P=np.stack([w_*np.sin(t),h_*np.cos(t),0*t],1); P=P if i%2 else P[:,[2,1,0]]; R.tube(P+[x,yy+.016,z],.0038,IRON,n=6); yy+=.031; i+=1
    R.lathe([(.07,0),(.05,-.02),(.02,-.055)],(x,chain,z),IRON,n=16)
lantern(LX,LY,LZ,1.,4.735); R.lights.append(dict(at=(LX,LY+.27,LZ),w=14.,c=(1.,.60,.25),r=.05))
# the rails by the steps: square bar, turned at the foot, as he drew them
def rail(path,posts,r=.021,sp=IRON):
    p=np.array(path,float); q=[p[0]]
    for i in range(1,len(p)-1): a,b,c=p[i-1],p[i],p[i+1]; u=b+(a-b)/np.linalg.norm(a-b)*.05; v=b+(c-b)/np.linalg.norm(c-b)*.05; q+=[(1-t)**2*u+2*t*(1-t)*b+t*t*v for t in (0,.33,.67,1)]
    q.append(p[-1]); R.tube(np.array(q),r,sp,n=12); [R.tube([np.array(a,float),np.array(b,float)],.0115,sp,n=8) for a,b in posts]
for s in (-1,1):
    x=s*1.35; top=[(x,FL,-5.0),(x,FL+.90,-5.0),(x,FL+.90,-3.42),(x,.92,-2.52),(x,0.,-2.52)]; rail(top,[((x,FL,z),(x,FL+.90,z)) for z in (-4.70,-4.40,-4.10,-3.80,-3.55)]+[((x,.333,-3.12),(x,FL+.90-.16,-3.12)),((x,.167,-2.82),(x,FL+.90-.32,-2.82))]); rail([(x,FL+.10,-5.0),(x,FL+.10,-3.50)],[],.012)
    for z,y in ((-5.0,FL),(-2.52,0.)): R.lathe([(.022,.03),(.034,.022),(.042,.004),(.042,0)],(x,y,z),IRON,n=16); R.lathe([(0,.0),(.02,-.004),(.0,-.006)],(x,y,z),IRON,n=8) if 0 else None
# a fern in a clay pot on either side of the door
R.tag='fern'
for s in (-1,1):
    x,z=s*1.93,-5.72; R.tag='porch'; R.lathe(J.eased([(.262,.425),(.270,.455),(.300,.460),(.312,.450),(.314,.405),(.300,.385),(.292,.375),(.285,.30),(.255,.14),(.215,.02),(.20,0)],2),(x,FL+.035,z),TERRA,n=48); R.lathe([(.268,.450),(.258,.40),(.25,.385)],(x,FL+.035,z),TERRA,n=40); P=R.L.pop(); R.add(P['P'][:,::-1],TERRA); R.lathe([(0,.40),(.262,.395)],(x,FL+.035,z),SOIL,n=24); R.lathe(J.eased([(.17,.035),(.245,.03),(.262,.022),(.265,.0)],2),(x,FL,z),TERRA,n=40); R.tag='fern'; fern(R,x,FL+.42,z,GREEN_,np.random.default_rng(40+s),n=46,l=.60)
# ---- the stair up the tower's side: ten steps, cheeks of cut stone, two rails
R.tag='front'; xa,xb,LZ_,zt,zb=-4.6,-3.06,2.3,-6.72,-3.72; ns=10
SW_=((xa,ZF+1.0),(xa,zb)); run=zb-zt
for i in range(ns):
    y=LZ_*(ns-i)/(ns+1); z=zt+run*(i+.5)/ns; d=run/ns; step(xa+.012,xb-.012,z-d/2-.04,z+d/2+.015,y,LZ_/(ns+1)+.02,V(FLAG,base=.29,gloss=1.1),1,50+i)
bx(R,((xa,zt),(xb,zt)),(xb-xa)/2,LZ_-.14,xb-xa,.30,.06,-.03,V(FLAG,base=.29),r=.01,n=2)
top_=lambda z:np.where(z<zt,LZ_-.01,LZ_*(1-np.floor(np.clip((z-zt)/(run/ns),0,ns-.001)))/(ns+1)*0+LZ_*(ns-np.floor(np.clip((z-zt)/(run/ns),0,ns-.001)))/(ns+1)-.03)
for W_,zz in ((((xa,-9.0),(xa,zb)),lambda u:-9.0+u),(((xb,zb),(xb,ZT)),lambda u:zb-u)):
    L=fr(*W_)[4]; kp=lambda u,y,zz=zz:y<top_(zz(u)); blocks(R,W_,0,L,0.,LZ_,STONE,kp,h=.46,L=.9,seed=91,step=.05); us=np.linspace(0,L,int(L/.05)+1); m=(us[1:]+us[:-1])/2; ys=np.linspace(LZ_,0,46); R.add(np.array([[pt(W_,u,y,-.012) for u in us] for y in ys]),MORT,L,LZ_,cut=~kp(*np.meshgrid(m,(ys[1:]+ys[:-1])/2)),smooth=False)
W_=((xa,zb),(xb,zb)); bx(R,W_,(xb-xa)/2,.10,xb-xa,.20,.02,-.006,STONE)
W_=((xb,zt),(-TW,zt)); blocks(R,W_,0,xb*-1-TW,0,LZ_-.05,STONE,None,h=.46,L=.9,seed=96); joints(W_,0,xb*-1-TW,0,LZ_-.05); bx(R,W_,(-TW-xb)/2,LZ_-.01,-TW-xb,.09,.10,-.01,TRIM,r=.02); flags(xa-.03,-TW+.0,-9.03,zt+.02,LZ_+.03,V(FLAG,base=.30),2,3,7); bx(R,((xa,-9.0),(xa,zt+.02)),1.15,LZ_-.01,2.34,.09,.10,-.01,TRIM,r=.02); blocks(R,((-TW,-9.0),(xa,-9.0)),0,xa*-1-TW,0,LZ_,STONE,None,h=.46,L=.9,seed=95); joints(((-TW,-9.0),(xa,-9.0)),0,xa*-1-TW,0,LZ_)
for x in (xa+.07,xb-.07):
    at=lambda t:np.array([x,LZ_+.95+(.98-LZ_-.95)*t,zt-.0+(zb-.02-zt)*t]); tp=([(xa+.07,LZ_,-8.93),(xa+.07,LZ_+.95,-8.93)] if x<-3.8 else [(x,LZ_,zt)])+[tuple(at(0)),tuple(at(1)),(x,0,zb-.02)]; N=19; rail(tp,[((x,max(0.,float(top_(at(i/N)[2])))+.03,at(i/N)[2]),tuple(at(i/N)-[0,.02,0])) for i in range(1,N)]+([((x,LZ_,-8.93+.17*i),(x,LZ_+.95,-8.93+.17*i)) for i in range(1,13)] if x<-3.8 else []),.022)
bx(R,((xa+.07,-8.93),(-TW,-8.93)),1.0,LZ_+.95,2.0,.03,.03,0,IRON) ; [bar3(R,(xa+.07+.17*i,LZ_,-8.93),(xa+.07+.17*i,LZ_+.94,-8.93),.0115,IRON) for i in range(1,12)]
