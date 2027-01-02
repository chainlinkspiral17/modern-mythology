# nave.py: what the door stands open to: the porch under the tower with its two leaves, and the nave, as Andy painted it from just inside (angle 11)
DZ=-6.70
# ---- the door: a frame, a fanlight of blue diamonds with gold bars, two panelled leaves
R.tag='hall'; DW=V(PEW,base=.085,tint=np.array([1.05,.95,.85],'f'),gloss=1.8,dull=.32,edge=.6); DWX=V(DW,rot=1); SI=((2.,-6.9),(-2.,-6.9))
bx(R,SF,TW,3.30,2.0,.13,.16,-.30,DWX,r=.012); [bx(R,SF,TW+s*.985,1.88,.06,2.78,.12,-.30,DW,r=.008) for s in (-1,1)]
oF=(TW,1.99,3.36,3.3); BLUE=S('plain',.17,(.42,.62,1.55),res=300,gloss=5.,dull=.08,weave=12); 
def streaks(a,u,v,r): g=cv2.resize(r.random((18,26)).astype('f'),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC); i=((u[None]/.085+v[:,None]/.11).astype(int)*7+(u[None]/.085-v[:,None]/.11+40).astype(int)*13)%17; t=r.uniform(.55,1.5,(17,3)).astype('f')*np.array([.9,1,1],'f'); return a*(.7+.6*g[...,None])*t[i]
pane(R,SF,(TW,1.94,3.36,3.3),-.30,V(BLUE,fn=streaks)); pane(R,SF,(TW,1.94,3.36,3.3),-.302,V(BLUE,fn=streaks,base=.55,kind='glow'),back=True)
seg=[((TW-3+.17*i,2.5),(TW-3+.17*i+2.2,2.5+2.86)) for i in range(-4,34)]+[((TW-3+.17*i+2.2,2.5),(TW-3+.17*i,2.5+2.86)) for i in range(-4,34)]
lines(R,SF,(TW,1.94,3.36,3.3),-.298,seg,V(J.BRASS,base=.12,dull=.5),w=.011)
GB=S('j_trim',.36,(1.25,.95,.50),res=420,gloss=2.,dull=.35)
for a in (.62,1.5708,2.52): L=1.9; c=np.array([np.cos(a),np.sin(a)]); k=np.linspace(0,L,200); q=np.array([TW,3.38])+c*k[:,None]; i=np.nonzero(inside(q[:,0],q[:,1],(TW,1.94,3.36,3.3)))[0]; beam(R,pt(SF,*q[0],-.27),pt(SF,*q[i[-1]],-.27),.05,.05,GB,r=.014,up=E3(SF)[1])
p,n=outline((TW,1.90,3.37,3.3),14,foot=False); sweep(R,SF,p,n,J.arc((-.03,-.30),(-.03,-.24),(.03,-.22),(.08,-.24),(.08,-.30)),DW)
def leaf2(w,h,t=.062):
    """a panelled leaf: hinge at x 0, its face to +z; both sides alike"""
    st,rl=.125,.15; bands=((0,.24),(.92,1.08),(2.02,2.14),(h-.13,h)); 
    for x in (st/2,w-st/2): R.box((x,h/2,0),(st,h,t),DW,r=.007)
    for a,b in bands: R.box((w/2,(a+b)/2,0),(w-2*st+.002,b-a,t),DWX,r=.006)
    R.box((w/2,(.24+.92)/2,0),(.10,.68,t),DW,r=.006); R.box((w/2,(1.08+2.02)/2,0),(.10,.94,t),DW,r=.006)
    for (ya,yb),two in (((.24,.92),1),((1.08,2.02),1),((2.14,h-.13),0)):
        for xa_,xb_ in (((st,w/2-.05),(w/2+.05,w-st)) if two else ((st,w-st),)):
            for sg in (1,-1):
                o=np.array([xa_ if sg>0 else xb_,yb,sg*(t/2-.014)]); J.ring(R,o+np.array([0,0,sg*-.0]),[sg*(xb_-xa_),0,0],[0,-(yb-ya),0],[0,0,sg],np.array([(0,.014),(.006,.016),(.014,.010),(.022,.0),(.030,-.004)]),DW); R.flat(o+np.array([sg*.03,-.03,-sg*.004]),[sg*(xb_-xa_-.06),0,0],[0,-(yb-ya-.06),0],DW); q=.055; J.ring(R,o+np.array([sg*q,-q,-sg*.004]),[sg*(xb_-xa_-2*q),0,0],[0,-(yb-ya-2*q),0],[0,0,sg],np.array([(0,0),(.026,.012)]),DW); R.flat(o+np.array([sg*(q+.026),-(q+.026),sg*.008]),[sg*(xb_-xa_-2*q-.052),0,0],[0,-(yb-ya-2*q-.052),0],DW)
    for y in (.34,1.40,h-.34):
        for sg in (1,-1): R.box((.17,y,sg*(t/2+.004)),(.34,.038,.008),IRON,r=.003); [R.lathe([(0,.006),(.006,.004),(.008,0)],(x,y,sg*(t/2+.007)) if 0 else (x,y,sg*(t/2+.007)),IRON,n=8,axis='z') for x in (.05,.16,.28)] if sg>0 else None
    for sg in (1,-1): R.box((w-.062,1.16,sg*(t/2+.003)),(.055,.20,.007),IRON,r=.003); z=sg*(t/2+.030); a=np.linspace(0,2*pi,21); R.tube([(w-.062+.040*np.sin(q),1.14+.045*np.cos(q)-.03,z-sg*.012) for q in a],.0065,IRON,n=8); R.lathe([(0,.010),(.012,.004),(.014,0)],(w-.062,1.155,0),IRON,n=10); R.L[-1]['P']=(R.L[-1]['P']-[w-.062,1.155,0])[...,[0,2,1]]*[1,-1*sg,sg]+[w-.062,1.155,sg*t/2] if 0 else R.L[-1]['P']
B=len(R.L); leaf2(.955,2.74); turn(R,B,pi/2-.25,(-.97,FL,DZ)); B=len(R.L); leaf2(.955,2.74); turn(R,B,pi/2+.25,(.97,FL,DZ))
# ---- the porch under the tower
IN=((2.,ZT-.5),(-2.,ZT-.5)); IW_=((-2.,ZT-.5),(-2.,ZF)); IE_=((2.,ZF),(2.,ZT-.5)); IB_=((-2.,ZF),(2.,ZF)); oI=(2.,1.9,FL,3.0)
skin(R,IN,0,4,FL,5.62,PLAST,lambda u,y:~inside(u,y,(2.,2.0,FL,3.3),.07),step=.07); skin(R,IW_,0,3.1,FL,5.62,PLAST); skin(R,IE_,0,3.1,FL,5.62,PLAST); skin(R,IB_,0,4,FL,5.62,PLAST,lambda u,y:~inside(u,y,oI,.07),step=.07)
p,n=outline((2.,2.0,FL,3.3)); sweep(R,IN,p,n,[(0,.0),(0,-.18)][::-1],TRIM); sweep(R,IN,p,n,HOODS*[.9,.8],TRIM); framed(IB_,oI,HOOD,.50,sill=False)
for W_,L,g in ((IW_,3.1,None),(IE_,3.1,None),(IB_,4.,(2-1.2,2+1.2)),(IN,4.,(2-1.02,2+1.02))):
    for a,b in (((0,L),) if g is None else ((0,g[0]),(g[1],L))): blocks(R,W_,a,b,FL,1.66,TRIM,None,h=.56,L=.9,out=.03,seed=int(a*7+L*3)); joints(W_,a,b,FL,1.7); moulding(W_,a,b,1.66,PLI*[.8,.8],off=.02); cap(W_,a,b,1.71,.05,off=.02)
flags(-2,2,ZF-1.05,ZT-.02,FL-.002,V(FLAG,base=.26),4,6,9); step(-1.0,1.0,ZT-.36,ZT+.02,FL+.012,.05,V(FLAG,base=.27),1,3)
for i in range(12): R.box((-2+4*(i+.5)/12,5.64,(ZF+ZT-.5)/2),(4/12-.006,.03,3.1),V(BOARD,base=.07*R.r.uniform(.8,1.2)),r=.005,sides='y')
for z in (-7.3,-8.2,-9.1): R.box((0,5.54,z),(4.,.16,.14),BOARDX,r=.014)
R.lathe(J.eased([(.25,.985),(.285,.98),(.275,.90),(.20,.80),(.10,.72),(.075,.62),(.075,.22),(.12,.14),(.20,.08),(.21,0)],3),(1.55,FL,-9.2),S('j_trim',.52,(1.,1.,.97),res=460,gloss=1.2,dull=.3),n=40); R.lathe([(0,.93),(.235,.935)],(1.55,FL,-9.2),S('plain',.05,(.8,.95,1.),res=200,gloss=8.,dull=.03),n=30); R.lathe([(.25,.985),(.235,.93)],(1.55,FL,-9.2),V(TRIM,base=.44),n=30); P=R.L.pop()['P']; R.add(P[:,::-1],V(TRIM,base=.44))
lantern(0,3.75,-8.2,.8,5.44,5.); R.lights.append(dict(at=(0,3.97,-8.2),w=40.,c=(1.,.64,.30),r=.05))
# a rack of leaflets, blank to the door
R.box((-1.86,1.55,-8.3),(.06,.62,.50),DW,r=.008); [R.box((-1.81,1.34+.20*i,-8.3),(.05,.02,.46),DWX,r=.004) for i in range(3)]; [R.box((-1.80,1.43+.20*i,-8.47+.115*j),(.006,.15,.095),S('plain',.42*R.r.uniform(.6,1.1),(1.,R.r.uniform(.85,1.),R.r.uniform(.6,.95)),res=300),tilt=(0,-.12),r=.001) for i in range(3) for j in range(4)]
# ---- the nave
R.tag='nave'; X_=7.5; NF=-10.5; NB=-37.5; NW_=((-X_,NF),(-X_,NB)); NE_=((X_,NB),(X_,NF)); NA_=((-X_,NB),(X_,NB)); NS_=((X_,NF),(-X_,NF)); UWi=lambda z:NF-z; UEi=lambda z:z-NB; WI=1.72
slopei=(RG-EV)/8.; roofy=lambda x:RG-.52-abs(x)*slopei
for W_,U_ in ((NW_,UWi),(NE_,UEi)):
    O=[(U_(z),WI,3.45,6.4) for z in WZ]; skin(R,W_,0,27,2.02,roofy(X_)+.05,PLAST,lambda u,y:np.logical_and.reduce([~inside(u,y,o,.02) for o in O]),step=.15)
    for z in WZ:
        u=U_(z); o=(u,WI,3.45,6.4); p,n=outline(o,14); q,_=outline((u,1.4,3.6,6.4),14); E_,N_=E3(W_); A=np.array([pt(W_,*a,0.) for a in p]); Bq=np.array([pt(W_,*a,-.25) for a in q]); m=min(len(A),len(Bq)); put(R,np.stack([A,Bq]) if len(A)==len(Bq) else np.stack([A[:m],Bq[:m]]),V(PLAST,base=.52),np.stack([[(pt(W_,u,5.4)-a)*[1,1,1] for a in A],[(pt(W_,u,5.4)-a) for a in A]]),w=9.,h=.30)
        sweep(R,W_,p,n,HOOD*[.9,.62],TRIM); put(R,[[pt(W_,u-.70,3.60,-.25),pt(W_,u+.70,3.60,-.25)],[pt(W_,u-.86,3.40,.03),pt(W_,u+.86,3.40,.03)]],TRIM,(0,1,0)); bx(R,W_,u,3.34,2.06,.13,.10,.03,TRIM,r=.014); pane(R,W_,(u,1.40,3.6,6.4),-.252,WIN); lines(R,W_,(u,1.40,3.6,6.4),-.246,[((u-1,3.6+.52*i),(u+1,3.6+.52*i)) for i in range(1,8)],IRON,w=.022,t=.012); pp,nn=outline((u,1.34,3.63,6.4),14); sweep(R,W_,pp,nn,[(0,-.25),(.0,-.235),(.03,-.235),(.03,-.25)],LEAD)
    # the stone below, and its moulding
    blocks(R,W_,0,27,FL,1.94,V(TRIM,base=.42),None,h=.72,L=1.6,out=.05,seed=71,bev=.008,vary=.07); joints(W_,0,27,FL,1.96); moulding(W_,0,27,1.98,PLI*[1.1,1.],off=.04); cap(W_,0,27,2.06,.09,off=.03)
# the way the sun comes in leaves its colours on the other wall: that is baked (the panes are stained, cyc.py)
skin(R,NS_,0,15,2.02,RG,PLAST,lambda u,y:(y<roofy(0)+.02-np.abs(u-7.5)*slopei)&~inside(u,y,(7.5,1.9,FL,3.0),.08),step=.08); blocks(R,NS_,0,15,FL,1.94,V(TRIM,base=.42),lambda u,y:np.abs(u-7.5)>1.06,h=.72,L=1.6,out=.05,seed=73,bev=.008,vary=.07); joints(NS_,0,15,FL,1.96,lambda u,y:np.abs(u-7.5)>1.06); framed(NS_,(7.5,1.9,FL,3.0),HOOD,.02,sill=False); [(moulding(NS_,a,b,1.98,PLI*[1.1,1.],off=.04),cap(NS_,a,b,2.06,.09,off=.03)) for a,b in ((0,6.43),(8.57,15))]
# the far wall: a tall arch round the great window, a pointed door on each side
GW=(7.5,2.84,3.35,6.35); D1,D2=(3.35,1.10,FL+.18,2.55),(11.65,1.10,FL+.18,2.55); R.tag='altar'
skin(R,NA_,0,15,2.02,RG,PLAST,lambda u,y:(y<roofy(0)+.02-np.abs(u-7.5)*slopei)&~inside(u,y,GW,.02)&~inside(u,y,D1,.02)&~inside(u,y,D2,.02),step=.12); blocks(R,NA_,0,15,FL,1.94,V(TRIM,base=.42),lambda u,y:~inside(u,y,D1,.1)&~inside(u,y,D2,.1),h=.72,L=1.6,out=.05,seed=74,bev=.008,vary=.07); joints(NA_,0,15,FL,1.96,lambda u,y:~inside(u,y,D1,.1)&~inside(u,y,D2,.1)); [(moulding(NA_,a,b,1.98,PLI*[1.1,1.],off=.04),cap(NA_,a,b,2.06,.09,off=.03)) for a,b in ((0,2.62),(4.08,10.92),(12.38,15))]
framed(NA_,GW,HOOD*[1.1,1.],.26); pane(R,NA_,GW,-.25,S('j_altar',1.5,res=420,kind='stain')); pw=outline((7.5,4.6,FL+.5,6.35),16); sweep(R,NA_,*pw,HOOD*[1.1,1.1],TRIM)
for D in (D1,D2): framed(NA_,D,HOOD*[.85,1.],.22,sill=False); planks(NA_,D[0]-.55,D[0]+.55,D[2],4.,-.16,7,DW,top=lambda u,D=D:D[3]+np.sqrt(max(1.1**2-(abs(u-D[0])+.55)**2,0))); [bx(R,NA_,D[0]-.06,y,.92,.05,.012,-.13,IRON,r=.004) for y in (1.1,2.3)]
# the boards of the roof, and its timbers
R.tag='nave'
for s in (-1,1):
    n=32
    for i in range(n):
        xa_,xb_=s*7.62*i/n,s*7.62*(i+1)/n; g=.004; A=lambda x:(x,roofy(x)-.0); zc_=R.r.uniform(-34,-14); t=R.r.uniform(.78,1.22); 
        for z0_,z1_ in ((NB,zc_),(zc_,NF)): dx=s*g; put(R,[[(xa_+dx,A(xa_+dx)[1],z1_),(xb_-dx,A(xb_-dx)[1],z1_)],[(xa_+dx,A(xa_+dx)[1],z0_),(xb_-dx,A(xb_-dx)[1],z0_)]],V(BOARD,base=.085*t,res=380),(-s*.4,-1,0),w=7.62/n,h=abs(z1_-z0_))
    put(R,[[(0,RG-.50,NF),(s*7.62,RG-.50-7.62*slopei,NF)],[(0,RG-.50,NB),(s*7.62,RG-.50-7.62*slopei,NB)]],V(BOARD,base=.01,res=60),(-s*.4,-1,0))
TM=V(PEW,base=.062,tint=np.array([1.05,1.,.9],'f'),res=380,gloss=.9,dull=.5,edge=.5); TB=8.55
for k in range(7):
    z=-12.4-3.9*k; beam(R,(-7.5,TB,z),(7.5,TB,z),.24,.30,TM,r=.018); beam(R,(0,TB+.1,z),(0,roofy(0)-.1,z),.20,.20,TM,r=.016,up=(0,0,1))
    for s in (-1,1):
        beam(R,(s*7.45,roofy(7.45)-.16,z),(0,roofy(0)-.16,z),.22,.26,TM,r=.016); beam(R,(s*.05,TB+.25,z),(s*3.3,roofy(3.3)-.25,z),.16,.18,TM,r=.014); beam(R,(s*3.5,TB+.12,z),(s*3.5,roofy(3.5)-.2,z),.15,.15,TM,r=.012,up=(0,0,1)); beam(R,(s*3.6,TB+.12,z),(s*5.4,roofy(5.4)-.2,z),.14,.15,TM,r=.012)
        q=np.array([(s*7.36,TB-1.55),(s*7.20,TB-1.25),(s*6.85,TB-.78),(s*6.30,TB-.42),(s*5.75,TB-.14)]); [beam(R,(*a,z),(*b,z),.20,.22,TM,r=.018) for a,b in zip(q,q[1:])]; R.box((s*7.40,TB-1.62,z),(.22,.16,.26),TM,r=.02); R.box((s*7.40,TB-.85,z),(.20,1.5,.22),TM,r=.014)
beam(R,(0,roofy(0)-.10,NF),(0,roofy(0)-.10,NB),.16,.24,TM,r=.014); [beam(R,(s*3.8,roofy(3.8)-.10,NF),(s*3.8,roofy(3.8)-.10,NB),.14,.16,TM,r=.012) for s in (-1,1)]
# the floor and the long carpet
R.tag='nave'; flags(-X_,X_,-34.2,NF+.5,FL,V(FLAG,base=.17,gloss=5.,dull=.14),13,20,12,tilt=.0006)
RUG=S('j_rug',.26,(.82,1.05,1.15),crop=(.03,0,.97,1),res=460,gloss=.1,dull=.75,weave=6); zr=np.linspace(-11.6,-33.6,7); [put(R,[[(-.72,FL+.016,a),(.72,FL+.016,a)],[(-.72,FL+.016,b),(.72,FL+.016,b)]],RUG,(0,1,0)) for a,b in zip(zr,zr[1:])]; [put(R,[[(s*.72,FL+.016,-11.6),(s*.72,FL+.016,-33.6)],[(s*.735,FL,-11.6),(s*.735,FL,-33.6)]],V(RUG,m='plain',base=.05,tint=np.array([1.5,.5,.4],'f')),(s,.3,0)) for s in (-1,1)]
for z,sg in ((-11.6,1),(-33.6,-1)): put(R,[[(-.72,FL+.016,z),(.72,FL+.016,z)],[(-.72,FL,z+sg*.015),(.72,FL,z+sg*.015)]],V(RUG,m='plain',base=.05,tint=np.array([1.5,.5,.4],'f')),(0,.3,sg))
# ---- the pews: thick ends with a round boss, three boards to the back, a rail worn by hands, a rack with its books
R.tag='pews'
def endboard(x,z,w=.075,sp=PEW):
    """zs run from the back (+z, toward the door) to the front (-z)"""
    zs=np.array([.30,.292,.27,.24,.21,.19,.165,.14,.10,.04,-.06,-.14,-.20,-.245,-.268,-.275]); ht=np.array([.90,1.00,1.055,1.075,1.07,1.05,1.00,.92,.80,.70,.655,.650,.645,.62,.57,.50]); t=np.linspace(0,1,9); 
    for s in (-1,1): P=np.array([[(x+s*w/2,FL+.0+h*(1-k),z+zz) for zz,h in zip(zs,ht)] for k in t]); put(R,P,sp,(s,0,0),w=.58,h=1.08,U=(zs[0]-zs)/(zs[0]-zs[-1]))
    e=np.concatenate([[(zs[0],0.)],np.stack([zs,ht],1),[(zs[-1],0.)]]); P=[]; r_=.012
    for (zz,h) in e: P.append([(x-w/2,FL+h,z+zz),(x-w/2+r_*.3,FL+h+.006,z+zz*1.012),(x+w/2-r_*.3,FL+h+.006,z+zz*1.012),(x+w/2,FL+h,z+zz)])
    P=np.array(P); m=len(P)//2; R.add(P if (faces(P)[m].mean(0)@np.array([0,1.,0]))>0 else P[:,::-1],V(sp,base=sp['base']*1.15,edge=1.3),w,2.9)
    for s in (-1,1):
        for zz,h,k in ((.215,.935,.040),(-.19,.555,.034)): B=len(R.L); R.lathe([(0,.012),(k*.35,.011),(k*.42,.005),(k*.8,.005),(k*.9,.010),(k,.006),(k,0)],(0,0,0),V(sp,base=.045),n=18); q=R.L[-1]; P=q['P']; q['P']=np.stack([s*P[...,1],-P[...,0]*s,P[...,2]],2)+[x+s*w/2,FL+h,z+zz]
    R.box((x,FL+.045,z+.01),(w+.02,.09,.62),V(sp,base=.05),r=.008)
def hymnal(x,y,z,r): c=((1.6,.35,.30,.045),(.5,.75,.55,.030),(.45,.5,.75,.030),(1.3,.8,.5,.05))[r.integers(4)]; w=r.uniform(.020,.034); R.box((x,y+.095,z),(.145,.19,w),S('plain',c[3],c[:3],res=420,gloss=.8,dull=.4,edge=.8,edge_w=.004),yaw=r.uniform(-.05,.05),tilt=(r.uniform(-.10,.02),0),r=.003); R.box((x,y+.190,z),(.137,.006,w*.7),S('plain',.42,(1.,.93,.78),res=300),r=.001)
rp=np.random.default_rng(8)
for i in range(16):
    z=-13.3-1.22*i
    for s in (-1,1):
        a,b=s*1.06,s*6.95; m,L=(a+b)/2,abs(b-a); endboard(a,z); endboard(b,z); endboard(m,z,.06) if 0 else None
        for y0_,y1_,zt_ in ((.28,.50,.215),(.505,.735,.235),(.74,.945,.250)): R.box((m,FL+(y0_+y1_)/2,z+zt_),(L-.07,y1_-y0_-.006,.030),V(PEW,rot=1,base=.058*rp.uniform(.85,1.2)),r=.006,tilt=(.07,0),n=2,sides='yYzZ')
        R.box((m,FL+.965,z+.262),(L-.07,.045,.085),V(PEWX,gloss=4.,dull=.2,base=.07),r=.018,n=4,sides='yYzZ'); R.box((m,FL+.515,z+.262),(L-.07,.018,.020),PEWX,r=.006,sides='Z'); R.box((m,FL+.745,z+.275),(L-.07,.018,.020),PEWX,r=.006,sides='Z')
        R.box((m,FL+.445,z-.02),(L-.07,.034,.44),V(PEWX,gloss=3.4,dull=.22,base=.07),r=.012,n=3,sides='YzZ'); R.box((m,FL+.22,z+.04),(L-.07,.40,.022),V(PEWX,base=.04),r=.004,sides='zZ')
        R.box((m,FL+.60,z+.325),(L-.5,.014,.085),PEWX,r=.004,sides='YZ'); R.box((m,FL+.665,z+.368),(L-.5,.05,.012),PEWX,r=.003,sides='YZ')
        x=min(a,b)+.5
        while x<max(a,b)-.5: (hymnal(x,FL+.607,z+.318,rp) if rp.random()<.62 else None); x+=rp.uniform(.17,.75)
        R.box((m,FL+.16,z+.42),(L-.4,.05,.16),V(PEWX,m='plain',base=.030,tint=np.array([1.3,.55,.45],'f')),r=.02,n=2,sides='YzZ'); R.box((m,FL+.115,z+.42),(L-.4,.04,.13),PEWX,r=.006,sides='zZ'); [R.box((x_,FL+.05,z+.42),(.05,.10,.12),PEW,r=.006,sides='xXzZ') for x_ in (min(a,b)+.5,m,max(a,b)-.5)]
# ---- the hanging lamps: an iron crown over a bowl of milk glass
R.tag='nave'
def lamp_(z,y=5.35):
    R.lathe(J.eased([(.345,.30),(.352,.20),(.325,.10),(.255,.0),(.14,-.075),(.02,-.10),(0,-.102)],4),(0,y,z),S('plain',1.25,(1.,.80,.52),kind='glow',res=300),n=36); R.lathe([(.36,.335),(.368,.32),(.368,.29),(.36,.275),(.348,.275)],(0,y,z),IRON,n=36); R.lathe([(0,.50),(.10,.48),(.20,.40),(.345,.335)],(0,y,z),IRON,n=36)
    for i in range(8): a=i*pi/4; c,s_=np.sin(a),np.cos(a); R.tube([(r_*c,y+h,z+r_*s_) for r_,h in ((.36,.30),(.366,.20),(.338,.095),(.266,-.008),(.148,-.085),(.02,-.11))],.0085,IRON,n=6); R.lathe([(0,.10),(.022,.075),(.010,.05),(.03,.02),(.012,0)],(.355*c,y+.335,z+.355*s_),IRON,n=8); b=a+pi/8; R.tube([(.36*np.sin(a+q*pi/4),y+.335+.045*np.sin(pi*q),z+.36*np.cos(a+q*pi/4)) for q in np.linspace(0,1,7)],.006,IRON,n=5)
    R.lathe([(0,-.20),(.016,-.18),(.022,-.15),(.012,-.125),(.03,-.10)][::-1],(0,y,z),IRON,n=12); yy=y+.50; i=0
    R.L[-1]['P']=R.L[-1]['P'][:,::-1] if 0 else R.L[-1]['P']
    while yy<TB-.16: t=np.linspace(0,2*pi,9); P=np.stack([.016*np.sin(t),.034*np.cos(t),0*t],1); P=P if i%2 else P[:,[2,1,0]]; R.tube(P+[0,yy+.026,z],.0055,IRON,n=5); yy+=.050; i+=1
    R.lights.append(dict(at=(0,y+.05,z),w=210.,c=(1.,.72,.42),r=.28))
for z in (-16.3,-24.1,-31.9): lamp_(z)
# ---- the stations on the walls, carved: a gabled frame on a bracket, a cross over it, two figures before a cross
CW=S('j_pew',.085,(1.05,1.,.95),res=420,gloss=.9,dull=.45,edge=.5)
def station(W_,u,y=3.25):
    E_,N_=E3(W_); sp=CW; w=.50; h=1.02; B_=lambda du,dy,sx,sy,sz,off,r=.008,**k:bx(R,W_,u+du,y+dy,sx,sy,sz,off,sp,r=r,**k)
    B_(0,-.06,.66,.07,.17,.085); B_(0,-.115,.58,.05,.14,.07); B_(0,.0,.60,.05,.13,.065); [B_(s*.20,-.19,.075,.12,.09,.045,.02) for s in (-1,1)]
    [B_(s*.235,.46,.075,.90,.085,.045) for s in (-1,1)]; [B_(s*.235,q,.10,.035,.11,.055) for s in (-1,1) for q in (.06,.72,.90)]; B_(0,.45,.42,.90,.03,.015,.002)
    o=(u,.40,y+.03,y+.60); p,n=outline(o,8); sweep(R,W_,p,n,J.arc((0,.03),(0,.070),(.02,.085),(.045,.07),(.05,.03)),sp); ap=1.42
    for s in (-1,1): beam(R,pt(W_,u+s*.315,y+.86,.065),pt(W_,u,y+ap,.065),.11,.055,sp,r=.010,up=N_) ; beam(R,pt(W_,u+s*.27,y+.90,.045),pt(W_,u,y+ap-.09,.045),.05,.06,sp,r=.006,up=N_); [R.lathe([(0,.05),(.018,.03),(.006,.012),(.014,0)],tuple(pt(W_,u+s*(.30-.28*q),y+.90+(ap-.90)*q+.02,.065)),sp,n=8) for q in (.22,.45,.68)]
    put(R,[[pt(W_,u,y+ap-.06,.02),pt(W_,u,y+ap-.06,.02)],[pt(W_,u-.27,y+.88,.02),pt(W_,u+.27,y+.88,.02)]],sp,N_); a=np.linspace(0,2*pi,17); R.tube([pt(W_,u+.065*np.sin(q),y+1.06+.065*np.cos(q),.035) for q in a],.012,sp,n=6); B_(0,1.06,.10,.016,.02,.03,.003); B_(0,1.06,.016,.10,.02,.03,.003)
    B_(0,ap+.17,.040,.34,.035,.06); B_(0,ap+.21,.20,.040,.035,.06); [B_(dx,ap+.21+dy,.055,.055,.040,.06,.012) for dx,dy in ((-.10,0),(.10,0),(0,.13))]; B_(0,ap,.09,.06,.09,.06,.014)
    B_(0,.44,.030,.50,.020,.045,.004); B_(.0,.60,.22,.030,.020,.045,.004); yw=np.arctan2(N_[0],N_[2])
    for s,hh in ((-.085,.50),(.085,.53)): B=len(R.L); saint((0,0,0),yw+s*3.,hh,V(sp,base=.10,res=300),int(u*10)+int(s>0),.45); [q.update(P=q['P']*1.) for q in R.L[B:]]; M=pt(W_,u+s,y+.055,.062); [q.update(P=q['P']+M) for q in R.L[B:]]
for z in (-11.9,-16.5,-22.2,-28.4,-34.0):
    for W_,U_ in ((NW_,UWi),(NE_,UEi)): station(W_,U_(z)+(.0))
# ---- the altar end
R.tag='altar'; MARB=S('j_trim',.60,(1.,.99,.97),res=480,gloss=1.8,dull=.22,weave=4); AZ=-36.3
for i,(hw,zf) in enumerate(((7.48,-34.2),(3.0,-34.75),(2.6,-35.15))):
    y=FL+.16*(i+1); step(-hw,hw,NB,zf,y,.17,V(MARB,base=.42),7 if i==0 else 3,20+i); put(R,[[(-hw,y-.16,zf-.0),(hw,y-.16,zf)],[(-hw,y-.161,zf+.0),(hw,y-.161,zf)]],MARB,(0,0,1)) if 0 else None
    for s in (-1,1): put(R,[[(s*hw,y-.01,NB),(s*hw,y-.01,zf)],[(s*hw,y-.17,NB),(s*hw,y-.17,zf)]],MARB,(s,0,0))
AY=FL+.48; AW=((-1.35,AZ+.42),(1.35,AZ+.42)); R.box((0,AY+.49,AZ),(2.5,.98,.74),MARB,r=.012,n=2); R.box((0,AY+.07,AZ),(2.68,.14,.92),MARB,r=.018,n=2); R.box((0,AY+1.01,AZ),(2.84,.09,1.0),V(MARB,base=.68,gloss=3.),r=.016,n=3); J.run(R,(-1.25,AZ+.37),(1.25,AZ+.37),AY+.965,J.arc((0,0),(0,.07),(-.03,.06),(-.06,.02),(-.08,0)),MARB)
for x,w in ((-.84,.58),(0,.86),(.84,.58)): J.ring(R,(x-w/2,AY+.84,AZ+.372),[w,0,0],[0,-.62,0],[0,0,1],J.arc((0,0),(.0,.018),(.02,.024),(.04,.010),(.045,-.012)),MARB)
k=np.linspace(0,2*pi,5)+pi/4*0; 
for r0,r1 in ((.20,.17),(.12,.10)): R.tube([(r0*.72*np.sin(a),AY+.53+r0*1.25*np.cos(a),AZ+.378) for a in np.linspace(0,2*pi,5)],.010,GOLD,n=8,smooth=False)
R.box((0,AY+.53,AZ+.376),(.018,.16,.014),GOLD,r=.004); R.box((0,AY+.56,AZ+.376),(.10,.018,.014),GOLD,r=.004)
R.sheet(np.stack([np.stack([np.linspace(-1.42,1.42,41),np.full(41,y_),np.full(41,z_)],1) for y_,z_ in ((AY+1.062,AZ-.5),(AY+1.062,AZ+.49),(AY+1.055,AZ+.508),(AY+.90,AZ+.512+.0))]),J.LINEN,two=.002)
R.box((0,AY+1.16,AZ-.36),(2.5,.22,.26),MARB,r=.012); GY=AY+1.27
# the tabernacle, a gilt house with a door and a small cross
R.box((0,GY+.24,AZ-.34),(.40,.46,.34),V(GOLD,base=.24),r=.010); R.box((0,GY+.02,AZ-.34),(.50,.05,.42),MARB,r=.01); R.box((0,GY+.49,AZ-.34),(.48,.05,.40),GOLD,r=.012); put(R,[[(0,GY+.68,AZ-.14),(0,GY+.68,AZ-.14)],[(-.23,GY+.51,AZ-.14),(.23,GY+.51,AZ-.14)]],GOLD,(0,0,1)); [beam(R,(s*.25,GY+.505,AZ-.34),(0,GY+.70,AZ-.34),.40,.03,GOLD,r=.006) for s in (-1,1)]; J.ring(R,(-.14,GY+.42,AZ-.168),[.28,0,0],[0,-.34,0],[0,0,1],J.arc((0,0),(0,.014),(.014,.018),(.026,.0)),GOLD); o=(0,.15,GY+.10,GY+.27); W0=((0,AZ-.166),(1,AZ-.166)); p,n=outline(o,8); sweep(R,W0,p,n,[(0,0),(0,.010),(.012,.012),(.020,0)],GOLD); R.box((0,GY+.24,AZ-.164),(.014,.13,.01),V(GOLD,base=.4),r=.003); R.box((0,GY+.265,AZ-.164),(.07,.014,.01),V(GOLD,base=.4),r=.003)
# the gold cross that stands before the window
CX=V(GOLD,base=.34,dull=.22); R.box((0,GY+1.75,AZ-.36),(.11,2.0,.055),CX,r=.012); R.box((0,GY+2.20,AZ-.36),(1.0,.11,.055),CX,r=.012); [R.box((dx,GY+2.20+dy,AZ-.36),(.17,.17,.06),CX,r=.05) for dx,dy in ((-.52,0),(.52,0),(0,.58))]; R.lathe(J.eased([(.05,.18),(.07,.14),(.05,.10),(.10,.05),(.17,.01),(.17,0)],2),(0,GY+.69,AZ-.36),GOLD,n=20)
CAN=S('plain',.62,(1.,.95,.84),res=300,gloss=1.,dull=.3)
def candle_(x,y,z,h,stick=.30,w=3.0):
    R.lathe(J.eased([(.020,stick),(.036,stick-.008),(.030,stick-.03),(.012,stick-.05),(.010,stick*.62),(.024,stick*.55),(.010,stick*.47),(.012,stick*.25),(.045,.03),(.058,.012),(.058,0)],2),(x,y,z),GOLD,n=20); R.lathe([(0,h-.003),(.010,h),(.0135,h-.006),(.0135,0)],(x,y+stick,z),CAN,n=14); R.tube([(x,y+stick+h-.004,z),(x+.001,y+stick+h+.012,z)],.0012,LEAD,n=5); R.lathe([(0,.062),(.004,.045),(.0095,.022),(.011,.012),(.007,.002),(0,0)],(x,y+stick+h+.006,z),S('plain',6.,(1.,.62,.22),kind='glow',res=400),n=12); R.lights.append(dict(at=(x,y+stick+h+.03,z),w=w,c=(1.,.58,.22),r=.03))
for x,h in ((-1.10,.42),(-.82,.50),(-.54,.58),(.54,.58),(.82,.50),(1.10,.42)): candle_(x,GY,AZ-.36,h)
for x in (-1.0,1.0): candle_(x,AY+1.065,AZ+.05,.22,.16,1.5)
def flowers(x,y,z,s,r,vase=True,n=34):
    """a bouquet: leaves first, then white heads, each a ball of many petals"""
    if vase: R.lathe(J.eased([(.085,.30),(.095,.295),(.070,.24),(.085,.16),(.075,.07),(.045,.03),(.07,.01),(.07,0)],3),(x,y,z),GOLD,n=24)
    c=np.array([x,y+.34+s*.45,z])
    for i in range(int(n*1.5)):
        v=r.normal(0,1,3); v[1]=abs(v[1])*.8-.25; v/=np.linalg.norm(v); leaf(R,tuple(c+v*s*r.uniform(.35,.8)),tuple(v+r.normal(0,.4,3)),l=s*r.uniform(.34,.55),w=s*.16,kind='long')
    for i in range(n):
        v=r.normal(0,1,3); v[1]=v[1]*.8+.25; v/=np.linalg.norm(v); p=c+v*s*r.uniform(.72,1.0); q=s*r.uniform(.13,.22); a=np.linspace(0,2*pi,13); t=np.linspace(0,pi*.94,8); A,T_=np.meshgrid(a,t); rr=q*(1+.16*np.cos(6*A+T_*4)*np.sin(T_)); P=np.stack([rr*np.sin(T_)*np.sin(A),rr*np.cos(T_)*.85,rr*np.sin(T_)*np.cos(A)],2); R.add(P+p,S('plain',.66,(1.,.97,.88) if r.random()<.8 else (1.,.86,.62),res=300,gloss=.1,dull=.6),smooth=True)
rf=np.random.default_rng(3)
for s in (-1,1): R.lathe(J.eased([(.20,1.02),(.22,1.0),(.20,.95),(.11,.90),(.10,.20),(.17,.10),(.22,.06),(.22,0)],2),(s*1.95,AY-.16,AZ-.1),MARB,n=28); flowers(s*1.95,AY+.86,AZ-.1,.34,rf); flowers(s*2.75,FL+.32,AZ+.2,.30,rf); candle_(s*3.4,FL+.16,AZ-.2,.42,1.15,4.)
for s in (-1,1): candle_(s*1.55,AY+.0,AZ+.55,.40,1.0,4.)
# the pulpit on the left, a chair, two saints on their brackets
B=len(R.L); R.box((0,.55,0),(.62,1.05,.48),MARB,r=.012); R.box((0,.04,0),(.74,.09,.60),MARB,r=.014); R.box((0,1.10,0),(.74,.07,.58),MARB,r=.014); J.ring(R,(-.23,.94,.242),[.46,0,0],[0,-.74,0],[0,0,1],J.arc((0,0),(0,.014),(.016,.018),(.03,.0)),MARB); R.box((0,1.20,.02),(.60,.03,.44),DWX,tilt=(.30,0),r=.006); R.box((-.11,1.225,.025),(.20,.018,.28),S('plain',.52,(1.,.95,.85),res=300),tilt=(.30,.04),r=.004); R.box((.11,1.225,.025),(.20,.018,.28),S('plain',.52,(1.,.95,.85),res=300),tilt=(.30,-.04),r=.004); turn(R,B,.25,(-3.3,FL+.16,-34.9))
for s in (-1,1): u=7.5+s*5.55; bx(R,NA_,u,2.55,.50,.10,.40,.20,TRIM,r=.014); bx(R,NA_,u,2.44,.34,.14,.28,.14,TRIM,r=.03); saint(pt(NA_,u,2.72,.22),0.,1.35,V(STAT,tint=np.array([1.,.97,.92],'f'),base=.55),5+s)
R.lights.append(dict(at=(0,5.2,-34.6),w=420.,c=(1.,.74,.44),r=.4))
# ---- the light of the day: the sun low in the south-east, a warm sky all round; the ground gives some back
_w=np.array([.62,.40,.68]); _w/=np.linalg.norm(_w); R.suns=[dict(e=15.,c=(1.,.72,.40),way=tuple(-_w))]; R.sky=[dict(at=(x*7.0,5.3,z),size=(1.3,3.4),e=(13. if x>0 else 8.),c=(1.,.88,.70) if x>0 else (.86,.90,1.),face=(-x,-.18,0)) for x in (-1,1) for z in WZ]+[dict(at=(0,6.6,-36.9),size=(2.4,4.6),e=10.,c=(1.,.90,.72),face=(0,-.15,1))]; R.world=[.80,.80,.90,1.15]; 
