# boat.py: her hull, two decks of cabins behind their verandas, the windows with the rooms in them, the rails, the lamps
CX,CZ=5.70,10.50; Y1,Y2,YR=-.15,3.35,6.65                   # half the cabins' width and length; the floors, and the roof's top
DX,ZS_,ZN_=7.00,12.45,-11.6                                  # the decks' edges; over ZN_ the bow begins
COLS=np.linspace(-11.,11.,8); BAY=COLS[1]-COLS[0]; PX_=6.62
W_W=((-CX,-CZ),(-CX,CZ)); E_W=((CX,CZ),(CX,-CZ)); S_W=((-CX,CZ),(CX,CZ)); N_W=((CX,-CZ),(-CX,-CZ))
# ---- weatherboards: every board stands out at its foot over the one below
def lap(W_,u0,u1,y0,y1,holes=(),h=.162,out=.017,seed=0):
    n=int(np.ceil((y1-y0)/h)); ys=[(y1,.003)]
    for i in range(n):
        a=y1-(i+1)*h
        if a<y0+.01: ys+=[(y0,out)]; break
        ys+=[(a,out),(a-1e-5,.003)]
    edge=sorted({h_[k] for h_ in holes for k in (2,3)}); Y=np.array([y for y,_ in ys]); O=np.array([o for _,o in ys]); new=[(y,float(np.interp(-y,-Y,O))) for y in edge if y0<y<y1]; L=sorted(ys+new,key=lambda q:-q[0]); us=sorted({u0,u1,*[h_[k] for h_ in holes for k in (0,1)]}); E_,N_=E3(W_)
    P=np.array([[pt(W_,u,y,o) for u in us] for y,o in L]); U=(np.array(us)-u0)/(u1-u0); W=(y1-np.array([y for y,_ in L]))/(y1-y0); mu,my=[(us[i]+us[i+1])/2 for i in range(len(us)-1)],[(L[i][0]+L[i+1][0])/2 for i in range(len(L)-1)]
    cut=np.array([[any(h_[0]<u<h_[1] and h_[2]<y<h_[3] for h_ in holes) for u in mu] for y in my])
    hs=[(h_[0]-u0,h_[1]-u0,y1-h_[2]) for h_ in holes]
    def worn(a,u,v,r):
        i=(v/h).astype(int); t=r.normal(1,.075,i.max()+2)[i]; f=(v%h)/h; a=a*(t*(1-.42*np.exp(-((1-f)/.05)**2)-.25*np.exp(-(f/.04)**2)))[:,None,None]; c=cv2.resize(r.random((max(2,int(v[-1]*1.2)),max(2,int(u[-1]*7)))).astype('f'),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC); a=a*(1-.36*np.clip((c-.55)/.35,0,1))[...,None]      # rain down the boards
        for x0,x1,y in hs: d=np.clip(v-y,0,None)[:,None]; s=np.exp(-d/.55)*(v>y)[:,None]*(np.exp(-((u-x0)/.05)**2)+np.exp(-((u-x1)/.05)**2))[None]; a=a*(1-.5*s[...,None]*np.array([.7,1.,1.2],'f'))
        k=np.zeros(a.shape[:2],'f'); m=len(u)/u[-1]
        for y in (np.arange(n)+.86)*h:                       # nails that have bled
            for x in np.arange(.30,u[-1],.61): X,Y_=int((x+r.normal(0,.01))*m),int(y*m); cv2.line(k,(X,Y_),(X,Y_+int(m*r.uniform(.01,.07))),float(r.uniform(.2,.8)),max(1,int(m*.006)))
        return a*(1-.6*cv2.GaussianBlur(k,(0,0),max(.6,m*.004))[...,None]*np.array([.6,1.,1.15],'f'))
    R.tag='board'; return R.add(P,V(BOARD,fn=worn),u1-u0,y1-y0,U=U,W=W,cut=cut,smooth=False)
# ---- a window: casing, a little gable over it, two sashes one before the other, glass, drapes, and the room behind
def moved(W_,u,f): return f
def window(W_,u,y0,w,h,drape=True,dark=False,double=False):
    R.tag='trim'; c=.095
    for s in (-1,1): bx(R,W_,u+s*(w/2+c/2),y0+h/2,c,h+.02,.040,.020,TRIMX,r=.006)
    bx(R,W_,u,y0-.035,w+.34,.055,.115,.045,TRIM,r=.012); bx(R,W_,u,y0-.095,w+.20,.065,.030,.015,TRIM,r=.006); bx(R,W_,u,y0+h+.065,w+.24,.13,.045,.022,TRIM,r=.008); bx(R,W_,u,y0+h+.145,w+.36,.034,.10,.05,TRIM,r=.012)
    E_,N_=E3(W_); g=lambda a,y,o:pt(W_,u+a,y0+h+.16+y,o); q=w/2+.15                                      # its gable: a low board with a moulding along both slopes, a button in it
    P=np.array([[g(-q,0,.03),g(0,.0,.03),g(q,0,.03)],[g(-q,.012,.03),g(0,.155,.03),g(q,.012,.03)]])[::-1]; put(R,P,TRIM,N_,w=2*q,h=.16)
    for s in (-1,1): beam(R,g(s*q,.012,.045),g(0,.165,.045),.030,.06,TRIM,r=.008)
    R.lathe([(0,.018),(.020,.014),(.034,.0)],(0,0,0),TRIM,n=12); k=R.L[-1]; k['P']=pt(W_,u,y0+h+.215,.03)+E_*k['P'][...,0:1]+np.array([0,1.,0])*k['P'][...,2:3]*-1+N_*k['P'][...,1:2]; k['P']=k['P'][:,::-1] if np.cross(k['P'][1,0]-k['P'][0,0]+1e-9,k['P'][1,1]-k['P'][1,0]+1e-9)@N_>0 and 0 else k['P']
    R.tag='sash'; parts=[(u-w/4,w/2-.03),(u+w/4,w/2-.03)] if double else [(u,w)]
    for s in (-1,1): bx(R,W_,u+s*(w/2-.012),y0+h/2,.024,h,.13,-.055,MAHOGX,r=.003)
    for y in (y0+.010,y0+h-.012): bx(R,W_,u,y,w,.024,.13,-.055,MAHOG,r=.003)
    if double: bx(R,W_,u,y0+h/2,.075,h,.11,-.045,MAHOGX,r=.006)
    for um,ww in parts:
        for lo,hi,z in ((y0+.012,y0+h/2+.018,-.060),(y0+h/2-.018,y0+h-.012,-.030)):
            for s in (-1,1): bx(R,W_,um+s*(ww/2-.040),(lo+hi)/2,.050,hi-lo,.030,z,MAHOGX,r=.004)
            for y in (lo+.025,hi-.022): bx(R,W_,um,y,ww-.03,.046,.030,z,MAHOG,r=.004)
            bx(R,W_,um,(lo+hi)/2,.018,hi-lo-.06,.022,z,MAHOGX,r=.003); R.flat(pt(W_,um-ww/2+.05,hi-.03,z),E_*(ww-.10),[0,-(hi-lo-.06),0],PANE)
    if drape:
        R.tag='cloth'; rr=np.random.default_rng(int(abs(u*977+y0*131))%99991); nv=12
        for s in (-1,1):                                    # each half drawn aside by a band two thirds down
            nu=26; a=np.linspace(0,1,nu); b=np.linspace(0,1,nv); A,B=np.meshgrid(a,b); wd=(w/2+.03)*(1-.52*np.exp(-((B-.64)/.20)**2)-.18*np.clip((B-.64)/.36,0,1)); ph=rr.uniform(0,6); x=s*(w/2+.06-A*wd); z=-.17+.022*np.sin(A*2*pi*4.5+ph+B*1.2)*(.55+.45*B)+.008*np.sin(A*31+ph); y=y0+h+.03-B*(h+.10)
            P=np.array([[pt(W_,u+x[i,j],y[i,j],z[i,j]) for j in range(nu)] for i in range(nv)]); R.add(P if s>0 else P[:,::-1],v_(CURT,.10),w*.7,h)
        bx(R,W_,u,y0+h+.02,w+.16,.17,.05,-.19,v_(CURT,.1),r=.02,n=6,rough=.004)
def room(W_,u0,u1,y0,y1,deep=2.3,warm=1.,seed=0,tables=True):
    """the strip of a lit room behind the windows"""
    R.tag='room'; r=np.random.default_rng(seed); E_,N_=E3(W_); L=u1-u0; o=pt(W_,u0,y1,-deep); R.flat(o,E_*L,[0,-(y1-y0),0],PAPER,n=int(L)); bx(R,W_,(u0+u1)/2,y0+.45,L,.90,.03,-deep+.02,V(MAHOG,res=300),r=.004,n=10); bx(R,W_,(u0+u1)/2,y0+.93,L,.06,.06,-deep+.03,V(MAHOG,res=300),r=.01,n=10)
    R.flat(pt(W_,u0,y0+.005,-.14),E_*L,N_*-(deep-.1),CARPET) if 0 else put(R,[[pt(W_,u,y0+.005,z) for u in (u0,u1)] for z in (-.13,-deep)],CARPET,(0,1,0),w=L,h=deep); put(R,[[pt(W_,u,y1-.01,z) for u in (u0,u1)] for z in (-.13,-deep)],V(PAPER,base=.42,tint=np.array((1.15,.98,.74),'f')),(0,-1,0),w=L,h=deep)
    put(R,[[pt(W_,u,y,-.135) for u in (u0,u1)] for y in (y1,y0)],V(PAPER,base=.20),-N_,w=L,h=y1-y0) if 0 else None
    for u in np.arange(u0+1.2,u1-.4,2.35):
        p=pt(W_,u,y1-.62,-deep*.56); R.tag='lamp'; R.tube([p+[0,.6,0],p+[0,.1,0]],.008,BRASS,n=6)
        for i in range(5): a=i*2*pi/5; q=p+[.17*np.sin(a),.02,.17*np.cos(a)]; R.tube([p,p+[.09*np.sin(a),-.05,.09*np.cos(a)],q],.006,BRASS,n=5); R.lathe([(0,.055),(.018,.045),(.030,.015),(.018,-.01),(0,-.012)],q+[0,.03,0],GLOWS(3.4*warm),n=8)
        light(p+[0,-.03,0],15.*warm,(1.,.52,.18),.16)
        if tables and r.random()<.72:                       # a laid table by the window: cloth, a small lamp or glasses
            R.tag='room'; t=pt(W_,u+r.uniform(-.3,.3),y0,-.85); R.lathe([(0,.752),(.44,.752),(.455,.74),(.47,.60),(.50,.30),(.515,.28)],t,S('plain',.55,(1.1,1.,.86),res=200),n=22); R.lathe([(.11,.10),(.15,.0)],t+[0,.98,0],GLOWS(1.3*warm,(1.,.55,.22)),n=14); R.tube([t+[0,.75,0],t+[0,1.0,0]],.009,BRASS,n=6); light(t+[0,1.0,0],2.2*warm,(1.,.50,.17),.05)
            for s in (-1,1): c=pt(W_,u+s*.72,y0,-.85); R.box(c+np.array([0,.44,0]),(.40,.05,.40),V(MAHOG,res=200),r=.01); R.box(c+E_*s*.19+np.array([0,.72,0]),(.05,.56,.40) if abs(E_[0])>.5 else (.40,.56,.05),V(MAHOG,res=200),r=.02)
# ---- lamps: a carriage lantern on a scrolled arm
def lantern(p,out=None,w=10.,k=1.,foot=None,glow=5.,tone=(1.,.49,.145)):
    """p: the middle of its glass; out: away from the wall it hangs on; foot: it stands on this height instead"""
    R.tag='lamp'; p=np.array(p,float); up=np.array([0,1.,0]); ro=pi/4
    R.lathe([(.030*k,.155*k),(.098*k,.105*k),(.104*k,.095*k),(.088*k,.092*k)],p,IRON,n=4,turn=ro,smooth=False); R.lathe([(0,.235*k),(.016*k,.222*k),(.010*k,.20*k),(.034*k,.17*k),(.034*k,.15*k)],p,IRON,n=10); R.lathe([(.072*k,-.115*k),(.080*k,-.125*k),(.050*k,-.150*k),(.014*k,-.175*k),(.018*k,-.190*k),(0,-.205*k)],p,IRON,n=8,turn=ro/2)
    a=np.arange(4)*pi/2+ro; T_=np.array([p+[.092*k*np.sin(x),.094*k,.092*k*np.cos(x)] for x in a]); B_=np.array([p+[.070*k*np.sin(x),-.118*k,.070*k*np.cos(x)] for x in a])
    for i in range(4): R.tube([T_[i],B_[i]],.0065*k,IRON,n=5); j=(i+1)%4; put(R,[[T_[i]*.985+p*.015,T_[j]*.985+p*.015],[B_[i]*.985+p*.015,B_[j]*.985+p*.015]],GLOWS(.62*glow/5,(1.,.50,.14),300),(T_[i]+T_[j])/2-p)
    R.lathe([(0,.050*k),(.012*k,.030*k),(.020*k,0),(.014*k,-.030*k),(.008*k,-.09*k)],p,GLOWS(glow*2.2,(1.,.74,.38)),n=8)
    if out is not None:
        o=np.array(out,float); l=np.linalg.norm(o); o/=l; q=p-o*l; t=np.linspace(0,1,15); R.tube([q-up*.02*k+o*(l*x)+up*(.235*k+.07*k*np.sin(pi*x)) for x in t],.011*k,IRON,n=7); s=np.linspace(0,1.45*pi,14); R.tube([q+o*(.05+.055*k*(1-x/9)*np.sin(x)+.03)+up*(.12*k-.055*k*(1-x/9)*np.cos(x)) for x in s],.007*k,IRON,n=6); R.box(q+up*.14*k+o*.008,(.07,.30*k,.016) if abs(o[2])>.5 else (.016,.30*k,.07),IRON,r=.006)
    if foot is not None:
        h=p[1]-.20*k-foot; b=p*[1,0,1]+[0,foot,0]; R.lathe([(.020*k,h),(.026*k,h-.05),(.020*k,h-.08),(.020*k,h*.52),(.032*k,h*.5),(.026*k,h*.47),(.030*k,h*.14),(.055*k,h*.11),(.050*k,h*.05),(.085*k,.03),(.09*k,0)] if h>.8 else [(.05*k,h),(.055*k,0)],b,IRON,n=12)
    light(p,w,tone,.045*k)
# ---- the cabins
U=lambda z:z+CZ
def side(W_,y0,wins,doors=(),low=True,seed=0):
    """one long side: wins (z middle, width, double)"""
    fl=1 if W_ is W_W else -1; um=lambda z:CZ+z*fl; yb=y0+(.78 if low else .74); hh=1.56 if low else 1.48; H=[]
    for z,w,d in wins: H.append((um(z)-w/2,um(z)+w/2,yb,yb+hh))
    for z,w in doors: H.append((um(z)-w/2,um(z)+w/2,y0-.02,y0+2.28))
    cuts=[0.]+[CZ+c*fl for c in (COLS[1:-1] if fl>0 else COLS[1:-1][::-1])]+[2*CZ]
    for a,b in zip(cuts[:-1],cuts[1:]): lap(W_,a,b,y0,y0+3.02,[h for h in H if h[0]>=a-1e-6 and h[1]<=b+1e-6])
    for c in cuts: R.tag='trim'; bx(R,W_,np.clip(c,.06,2*CZ-.06),y0+1.52,.13,3.0,.035,.018,TRIMX,r=.005)
    R.tag='trim'; bx(R,W_,CZ,y0+.11,2*CZ+.04,.22,.040,.02,TRIM,r=.008,n=20); bx(R,W_,CZ,y0+2.94,2*CZ+.04,.18,.045,.022,TRIM,r=.008,n=20)
    for z,w,d in wins: window(W_,um(z),yb,w,hh,double=d)
    for z,w in doors: door(W_,um(z),y0,w)
    room(W_,.15,2*CZ-.15,y0,y0+3.,seed=seed,warm=1. if low else .85)
def door(W_,u,y0,w):
    """two leaves with long oval-topped lights, as at her gangway; or one"""
    R.tag='sash'; E_,N_=E3(W_); h=2.26; two=w>1.3; n=2 if two else 1; lw=(w-.06)/n
    for s in (-1,1): bx(R,W_,u+s*(w/2+.05),y0+h/2,.12,h+.04,.07,.03,MAHOGX,r=.008)
    bx(R,W_,u,y0+h+.10,w+.34,.20,.09,.04,MAHOG,r=.012); bx(R,W_,u,y0+h+.22,w+.46,.05,.16,.07,MAHOG,r=.014); bx(R,W_,u,y0+.02,w+.1,.045,.24,.02,BRASS,r=.008)
    for i in range(n):
        c=u-w/2+.03+lw*(i+.5)
        for s in (-1,1): bx(R,W_,c+s*(lw/2-.07),y0+h/2+.02,.13,h-.06,.050,-.03,MAHOGX,r=.005)
        for y,t in ((y0+.14,.22),(y0+.90,.16),(y0+h-.10,.15)): bx(R,W_,c,y,lw-.2,t,.050,-.03,MAHOG,r=.005)
        bx(R,W_,c,y0+.53,lw-.30,.50,.030,-.03,MAHOG,r=.012); R.flat(pt(W_,c-lw/2+.13,y0+h-.16,-.03),E_*(lw-.26),[0,-(h-.16-1.0),0],PANE); t=np.linspace(0,pi,13)
        for s in (-1,1): bx(R,W_,c+s*(lw/2-.142),y0+1.52,.022,1.10,.060,-.028,MAHOGX,r=.005)
        k=np.array([[pt(W_,c+(lw/2-.13)*np.cos(x),y0+1.84+.28*np.sin(x),-.012) for x in t],[pt(W_,c+(lw/2-.13)*np.cos(x),y0+h-.15,-.012) for x in t]]); put(R,k,MAHOG,N_,w=lw,h=.3); s=(1 if i==0 else -1) if two else 1; J_=pt(W_,c+s*(lw/2-.07),y0+1.04,.0); R.lathe([(.020,-.01),(.034,0),(.034,.012),(.012,.02),(.012,.045),(.030,.055),(.036,.075),(.024,.095),(0,.10)][::-1],(0,0,0),BRASS,n=14); q=R.L[-1]; q['P']=J_+E_*q['P'][...,0:1]+np.array([0,1.,0])*-q['P'][...,2:3]+N_*q['P'][...,1:2]
        R.tag='cloth'; A,B=np.meshgrid(np.linspace(0,1,22),np.linspace(0,1,5)); R.add(np.array([[pt(W_,c-lw/2+.11+A[i_,j_]*(lw-.22),y0+2.12-B[i_,j_]*1.16,-.085+.012*np.sin(A[i_,j_]*40)) for j_ in range(22)] for i_ in range(5)]),v_(CURT,.08),lw*1.3,1.16); R.tag='sash'
MID=(COLS[1:]+COLS[:-1])/2
side(W_W,Y1,[(MID[0],1.0,0),(MID[1],1.0,0),(MID[2],1.72,1),(MID[4],1.72,1),(MID[6]-.35,1.0,0)],[(MID[3],1.90),(MID[5]+.05,1.02)],True,3)
side(W_W,Y2,[(z,.98,0) for z in MID],(),False,4)
side(E_W,Y1,[(z,1.0,0) for z in MID],(),True,5); side(E_W,Y2,[(z,.98,0) for z in MID],(),False,6)
def end(W_,y0,wins,doors,low,seed):
    H=[(u-w/2,u+w/2,y0+.78,y0+2.30) for u,w in wins]+[(u-w/2,u+w/2,y0-.02,y0+2.28) for u,w in doors]; c=[0,CX*2/3,CX*4/3,2*CX]
    for a,b in zip(c[:-1],c[1:]): lap(W_,a,b,y0,y0+3.02,[h for h in H if h[0]>=a-1e-6 and h[1]<=b+1e-6])
    R.tag='trim'; [bx(R,W_,np.clip(x,.065,2*CX-.065),y0+1.52,.13,3.0,.035,.018,TRIMX,r=.005) for x in c]; bx(R,W_,CX,y0+.11,2*CX+.04,.22,.040,.02,TRIM,r=.008,n=10); bx(R,W_,CX,y0+2.94,2*CX+.04,.18,.045,.022,TRIM,r=.008,n=10)
    [window(W_,u,y0+.78,w,1.52) for u,w in wins]; [door(W_,u,y0,w) for u,w in doors]; room(W_,2.5,2*CX-2.5,y0,y0+3.,1.9,seed=seed,tables=False)
end(S_W,Y1,[(1.9,1.0),(9.5,1.0)],[(5.70,1.9)],True,7); end(S_W,Y2,[(1.9,.98),(5.7,.98),(9.5,.98)],(),False,8); end(N_W,Y1,[(1.9,1.0),(9.5,1.0)],[(5.70,1.9)],True,9); end(N_W,Y2,[(1.9,.98),(5.7,.98),(9.5,.98)],(),False,10)
# ---- the decks: planks along her, a bow that comes to a round point, a rubbing strake; the ceilings over the verandas
BOW=lambda s:(DX*np.cos(s)**.72 if 0 else DX*np.sqrt(max(0.,1-np.sin(s)**2.0))**.9,ZN_-3.9*np.sin(s))
def rim(z1=ZS_,n=14): a=[(-DX,z1),(-DX,ZN_)]; s=np.linspace(0,pi/2,n+1)[1:]; b=[(-BOW(t)[0],BOW(t)[1]) for t in s]; return np.array(a+b+[(-x,z) for x,z in b[::-1][1:]]+[(DX,ZN_),(DX,z1)])
RIM=rim()
def decking(y,bow=True):
    R.tag='deck'; f=planked(.145,.007,'v'); pl=V(PLANK,fn=f)
    for x0,x1 in ((-DX,-CX+.02),(CX-.02,DX)):
        for a,b in zip(np.linspace(-CZ,CZ,6)[:-1],np.linspace(-CZ,CZ,6)[1:]): put(R,[[(x,y,z) for x in (x0,x1)] for z in (a,b)],v_(pl,.06),(0,1,0),w=x1-x0,h=b-a)
    for x0,x1 in zip(np.linspace(-DX,DX,4)[:-1],np.linspace(-DX,DX,4)[1:]): put(R,[[(x,y,z) for x in (x0,x1)] for z in (CZ-.02,ZS_)],v_(pl,.06),(0,1,0),w=x1-x0,h=ZS_-CZ); put(R,[[(x,y,z) for x in (x0,x1)] for z in (ZN_,-CZ+.02)],v_(pl,.06),(0,1,0),w=x1-x0,h=-CZ-ZN_)
    if bow: s=np.linspace(0,pi/2,13); L=np.array([BOW(t) for t in s]); P=np.array([[(x*k,y,z) for x,z in L] for k in np.linspace(-1,1,13)]); put(R,P,pl,(0,1,0),w=3.9,h=2*DX)
decking(Y1); decking(Y2,False)
def edge(y0,h,pts,sp,off=0.,t=.05):
    for p,q in zip(pts[:-1],pts[1:]):
        p,q=np.array(p),np.array(q); beam(R,(p[0],y0+h/2,p[1]),(q[0],y0+h/2,q[1]),t,h,sp,r=min(.012,t*.3))
RECT=np.array([(-DX,ZN_),(-DX,ZS_),(DX,ZS_),(DX,ZN_),(-DX,ZN_)]); R.tag='trim'; edge(Y1-.20,.20,list(RIM)+[(-DX,ZS_)],V(TRIM,base=.24),t=.08); edge(Y2-.30,.30,RECT,TRIM,t=.06); edge(Y2-.06,.07,RECT,TRIM,t=.16); edge(Y2-.33,.05,RECT,TRIM,t=.11)
R.tag='ceil'; fc=planked(.10,.005,'h',.12)
for yc in (Y2-.14,YR-.22):
    for x0,x1 in ((-DX,-CX),(CX,DX)):
        for a,b in zip(np.linspace(ZN_,ZS_,6)[:-1],np.linspace(ZN_,ZS_,6)[1:]): put(R,[[(x,yc,z) for x in (x0,x1)] for z in (a,b)],V(CEIL,fn=fc),(0,-1,0),w=x1-x0,h=b-a)
    for z0,z1 in ((CZ,ZS_),(ZN_,-CZ)): put(R,[[(x,yc,z) for x in (-CX,CX)] for z in (z0,z1)],V(CEIL,fn=fc),(0,-1,0),w=2*CX,h=z1-z0)
    for z in np.arange(-11.,11.1,BAY/2):
        for s in (-1,1): R.box((s*(DX+CX)/2,yc-.055,z),(DX-CX,.11,.07),TRIM,r=.008)
# ---- posts, their brackets, the fretted arch between them
def scroll(c,ax,s,k=1.,y=0.):
    """a sawn bracket in the angle of a post (c) and the beam over it, going s along ax"""
    e=np.array(ax,float)*s; up=np.array([0,1.,0]); c=np.array(c,float); t=np.linspace(0,pi/2,15); R.tube([c+e*(.62*k*(1-np.cos(x)))-up*(.62*k*(1-np.sin(x))) for x in t],.021*k,TRIM,n=6); a=np.linspace(0,2.4*pi,26)
    for (x,y_),r_ in (((.20,-.18),.105),((.40,-.085),.055),((.085,-.42),.055)): R.tube([c+e*(x*k+r_*k*(1-q/9.5)*np.cos(q))+up*(y_*k+r_*k*(1-q/9.5)*np.sin(q)) for q in a],.0105*k,TRIM,n=5)
def post(x,z,y,h,ax,ways):
    R.tag='trim'; R.box((x,y+h/2,z),(.155,h,.155),POST,r=.022,n=2); R.box((x,y+.14,z),(.215,.28,.215),TRIMX,r=.014); R.box((x,y+.30,z),(.235,.035,.235),TRIM,r=.012); R.box((x,y+h-.10,z),(.22,.20,.22),TRIM,r=.016); R.box((x,y+h-.72,z),(.205,.045,.205),TRIM,r=.014)
    for e,s in ways: scroll((x+e[0]*s*.08,y+h-.02,z+e[2]*s*.08),e,s)
EZ=(0,0,1.); EX=(1.,0,0)
for y,h in ((Y1,3.17),(Y2,3.05)):
    for x in (-PX_,PX_):
        for i,z in enumerate(COLS): post(x,z,y,h,EZ,[(EZ,s) for s in ((1,) if i==0 else (-1,) if i==7 else (-1,1))]+([(EX,-np.sign(x))] if i in (0,7) else []))
    for z in (-11.,11.):
        for x in (-2.2,2.2): post(x,z+np.sign(z)*.9,y,h,EX,[(EX,-1),(EX,1)])
    R.tag='trim'; edge(y+h-.02,.15,[(-PX_,-11.6),(-PX_,12.05),(PX_,12.05),(PX_,-11.6),(-PX_,-11.6)],TRIM,t=.10)
# ---- rails: turned balusters under a round-topped rail
BAL=[(.014,.0),(.014,-.03),(.024,-.05),(.016,-.08),(.030,-.20),(.033,-.27),(.020,-.40),(.013,-.47),(.024,-.50),(.014,-.53),(.014,-.62)]
def rail(p,q,y,h=.92,every=.150,ends=True,gap=()):
    """from p to q (x,z) over the deck y"""
    R.tag='rail'; p,q=np.array(p,float),np.array(q,float); L=np.linalg.norm(q-p); e=(q-p)/L; f=lambda u,yy:(p[0]+e[0]*u,yy,p[1]+e[1]*u); beam(R,f(0,y+h),f(L,y+h),.085,.050,TRIM,r=.020); beam(R,f(0,y+h-.10),f(L,y+h-.10),.045,.040,TRIM,r=.008); beam(R,f(0,y+.13),f(L,y+.13),.055,.050,TRIM,r=.010); n=max(1,int(L/every)); k=(h-.25)/.62
    for i in range(n): R.lathe([(r_,yy*k) for r_,yy in BAL],np.array(f((i+.5)*L/n,y+h-.115)),V(TRIM,res=420),n=7)
WR=-PX_-.16
def along_rail(x,y,z0,z1):
    zs=[z0]+[c for c in COLS if z0+.3<c<z1-.3]+[z1]
    for a,b in zip(zs[:-1],zs[1:]): rail((x,a+.10),(x,b-.10),y)
along_rail(WR,Y1,-11.,-1.35); along_rail(WR,Y1,1.35,11.0); along_rail(-WR,Y1,-11.,11.)
for x in (WR,-WR): along_rail(x,Y2,-11.,11.)
for x in (WR,-WR):                                         # round the corners at both ends: a short post where two rails meet
    for y,zc in ((Y1,12.05),(Y2,12.05),(Y2,-11.95)): s_=np.sign(zc); rail((x,s_*11.10),(x,zc-s_*.06),y); R.tag='trim'; R.box((x,y+.50,zc),(.13,1.0,.13),POST,r=.016); R.lathe([(0,.13),(.05,.10),(.065,.055),(.03,.01),(.07,0)],(x,y+1.0,zc),TRIM,n=14); rail((x+np.sign(-x)*.08,zc),(np.sign(x)*(PX_-.12),zc),y) if 0 else None
for a,b in ((-PX_,-2.2),(-2.2,2.2),(2.2,PX_)): [rail((a+.10,z),(b-.10,z),Y2) for z in (-11.95,12.05)]; rail((a+.10,12.05),(b-.10,12.05),Y1)
q=[(-WR*-1,-11.0)]+[(-BOW(t)[0]*.965,BOW(t)[1]+.16) for t in np.linspace(.0,pi/2,8)]; q=np.array(q); 
for s in (1,-1):
    for a,b in zip(q[:-1],q[1:]):
        if np.hypot(*(b-a))>.15: rail((s*a[0],a[1]),(s*b[0],b[1]),Y1,every=.16); R.tag='trim'; R.box((s*b[0],Y1+.50,b[1]),(.10,1.0,.10),POST,r=.014); R.lathe([(0,.10),(.05,.06),(.03,.01),(.06,0)],(s*b[0],Y1+1.0,b[1]),TRIM,n=12)
# ---- lifebuoys on the rails
def buoy(c,ax='x',r=.36):
    R.tag='lamp'; c=np.array(c,float); a=np.linspace(0,2*pi,37); n_=np.array([1.,0,0]) if ax=='x' else np.array([0,0,1.]); u_=np.array([0,0,1.]) if ax=='x' else np.array([1.,0,0]); up=np.array([0,1.,0]); R.tube([c+r*(u_*np.cos(x)+up*np.sin(x)) for x in a],.066,S('p_slat',.20,(3.2,.32,.22),res=420,gloss=3.,dull=.3),n=12)
    for k in range(4): b=np.linspace(-.17,.17,7)+k*pi/2+pi/4; R.tube([c+r*(u_*np.cos(x)+up*np.sin(x)) for x in b],.069,S('p_white',.52,(1.15,1.05,.85),res=420,gloss=2.),n=12)
    R.tube([c+(r+.075+.03*np.sin(2*x)**2)*(u_*np.cos(x)+up*np.sin(x)) for x in a],.009,S('plain',.30,(1.1,1.,.8),res=200),n=5)
for z in (-7.0,5.6): buoy((WR-.12,Y1+.62,z)); buoy((-WR+.12,Y1+.62,-z))
# ---- the lanterns: one each side of every window, above and below
for y,k in ((Y1,1.),(Y2,.9)):
    for i,z in enumerate(COLS):
        zz=z*.975 if i in (0,7) else z
        for x,s in ((-CX,-1),(CX,1)): lantern((x+s*.24,y+2.02,zz+(.30 if i<4 else -.30)*(1 if i not in (0,7) else .6)),(s*.24,0,0),w=12.*k)
    for x in (-3.9,0.,3.9) if y==Y2 else (-4.0,-1.55,1.55,4.0): lantern((x,y+2.02,CZ+.24),(0,0,.24),w=11.*k); lantern((x,y+2.02,-CZ-.24),(0,0,-.24),w=11.*k)
for z in (-1.25,1.25): lantern((-CX-.24,Y1+2.1,z),(-.24,0,0),w=15.)
# ---- the hull: planked and plated, flared out to the guard, a bow that comes to an edge
R.tag='hull'; ST=np.concatenate([[12.9,12.35],np.linspace(11.,-10.,12),[-11.6,-12.6,-13.5,-14.2,-14.7,-15.0]]); hw=lambda z,k:np.interp(-z,[-12.9,-12.35,-11.,10.,11.6,12.6,13.5,14.2,14.7,15.0],[6.1,6.45,6.55,6.55,6.2,5.5,4.4,3.0,1.6,.05])*k
PROF=[(-.34,1.),(-.62,.992),(-1.15,.965),(-1.70,.925),(-2.15,.86),(-2.75,.74)]
for s in (-1,1):
    P=np.array([[(s*hw(z,k),y,z+(.5*(1-k)*np.sign(z)*-1.6 if abs(z)>12.5 else 0)) for z in ST] for y,k in PROF]); put(R,P,V(HULL,fn=planked(.21,.010,'h',.14)),(s,0,0),w=28.,h=2.5)
    for y,k,t in ((-.46,1.006,.13),(-1.42,.955,.09)):
        for a,b in zip(ST[1:-1],ST[2:]): beam(R,(s*hw(a,k),y,a),(s*hw(b,k),y,b),.10,t,RUST,r=.02)
    rivets=[(s*(hw(z,.992)+.006),-.66,z) for z in np.arange(-10.,12.,.42)]
    for p in rivets[::2]: R.lathe([(0,.016),(.016,.010),(.022,0)],(0,0,0),RUST,n=6); q=R.L[-1]; q['P']=np.array(p)+np.stack([q['P'][...,1]*s,q['P'][...,2]*-1*s*-1*-1,q['P'][...,0]],2)
P=np.array([[(x*hw(12.9,k)/1.,y,12.9-.9*(1-k)) for x in np.linspace(-1,1,9)] for y,k in PROF]); put(R,P,V(HULL,fn=planked(.21,.010,'h',.14)),(0,0,1),w=12.,h=2.5); R.box((0,-.27,12.72),(12.4,.14,.50),RUST,r=.02,n=12)
