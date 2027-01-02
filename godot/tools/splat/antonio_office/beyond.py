# beyond.py: what is seen through the office's doors and windows, built as well: the back stair hall, the warehouse a storey down, the iron stair (read by build.py)
# ---- the back stair hall
R.tag='hall'; HX0,HX1,HZ0,HZ1=1.97,6.0,-2.905,-.05
HNW=((HX0-.28,HZ0),(HX1,HZ0)); HEW=((HX1,HZ0),(HX1,HZ1)); HSW=((HX1,HZ1),(HX0,HZ1)); HWW=((HX0,HZ1),(HX0,HZ0)); hE=(.42,1.14,.95,2.10); hS=((HX1-5.55,HX1-4.65,.85,2.25),(HX1-4.0,HX1-3.1,.85,2.25))
PL.bricks(R,*HNW,0,H,[],BRK,MORT,31); PL.bricks(R,*HEW,0,H,[hE],BRK,MORT,32); PAINTW=V(PLA,base=.26); R.wall(*HSW,-3.6,H,PAINTW,list(hS)); R.wall(*HWW,0,H,PAINTW,[(-2.00-HZ1 if 0 else HZ1+2.00,HZ1+2.73,0,2.045)])
def plainwin(W_,h,deep=.20,nx=3,ny=5,sp=OAK):
    """a tall window, its two leaves, boards round it"""
    u0,u1,y0,y1=h; E_,N_=E3(W_)
    for uu,s in ((u0,1),(u1,-1)): bx(W_,uu-s*.045,(y0+y1)/2,.10,y1-y0+.10,.026,.012,sp); bx(W_,uu+s*.008,(y0+y1)/2,.020,y1-y0,deep,-deep/2,sp)
    bx(W_,(u0+u1)/2,y1+.055,u1-u0+.22,.12,.030,.014,V(sp,rot=1)); bx(W_,(u0+u1)/2,y0-.02,u1-u0+.24,.036,deep+.08,-deep/2+.04,V(sp,rot=1)); bx(W_,(u0+u1)/2,y1-.008,u1-u0,.020,deep,-deep/2,V(sp,rot=1)); ym=(y0+y1)/2
    sash(W_,u0+.018,u1-.018,ym-.02,y1-.018,-deep*.62-.020,nx=nx,ny=ny//2); sash(W_,u0+.018,u1-.018,y0,ym+.022,-deep*.62+.020,nx=nx,ny=ny//2)
plainwin(HEW,hE,nx=4,ny=6); [plainwin(HSW,h,nx=3,ny=4) for h in hS]
for W_,us in ((HNW,(.28,HX1-HX0+.28)),(HEW,(0,1.05))): bx(W_,(us[0]+us[1])/2,.085,us[1]-us[0],.17,.022,.011,V(PLA,base=.17),r=.004)
z=HZ0; zq=-1.80      # boards by the door, then the old brick of the landing; the well of the stair lies south of it
boards(HX0-.005,2.72,HZ0,HZ1,w=.125,sp=V(FLO,base=.085)); R.box((2.735,.004,(HZ0+HZ1)/2),(.045,.022,HZ1-HZ0),OAK,r=.004); R.flat((2.74,-.008,HZ0),(HX1-2.74,0,0),(0,0,zq-HZ0),MORT)
for i in range(int((HX1-2.76)/.108)+1):
    for j in range(-1,6):
        x=2.765+(i+.5)*.108; z0_,z1_=HZ0+(j+(.5 if i%2 else 0))*.228+.004,HZ0+(j+1+(.5 if i%2 else 0))*.228-.004; z0_,z1_=max(z0_,HZ0),min(z1_,zq)
        if z1_-z0_<.03 or x>HX1-.05: continue
        k=int(rf.integers(16)); cr=(k%4/4+.004,k//4/4+.008,(k%4+1)/4-.004,(k//4+1)/4-.008); R.box((x,-.011+rf.normal(0,.0012),(z0_+z1_)/2),(z1_-z0_,.022,.100),V(BRK,base=.135*rf.uniform(.75,1.2),crop=cr,gloss=.9,dull=.45),pi/2,r=.005,sides='YzZ')
R.box(((2.74+HX1)/2,-.10,zq+.02),(HX1-2.74,.21,.06),OAKX,r=.006)
for i in range(13): x=HX1-.15-.265*i; R.box((x,-.10-.185*i-.02,(zq+.05+HZ1)/2),(.30,.040,HZ1-zq-.06),OAKX,r=.008) if x>2.75 else None; R.box((x+.13,-.10-.185*i-.11,(zq+.05+HZ1)/2),(.020,.16,HZ1-zq-.06),OAKX,r=.003) if x>2.75 else None
R.wall((2.745,HZ1),(2.745,zq),-3.6,0,V(BRK,m='n_plaster',base=.2)) ; R.wall((HX1,zq),(HX1,HZ1),-3.6,0,PAINTW); R.wall((2.74,zq),(HX1,zq),-3.6,-.2,PAINTW)
def newel(x,z,h=1.12): R.box((x,h/2-.05,z),(.085,h,.085),OAK,r=.006); R.box((x,h-.03,z),(.11,.03,.11),OAK,r=.008); R.lathe(J.eased([(0,.115),(.022,.110),(.038,.085),(.040,.060),(.026,.032),(.018,.018),(.030,.008),(.032,0)],3),(x,h-.015,z),OAK,n=22)
newel(2.80,zq+.05); newel(HX1-.60,zq+.05); xs=np.arange(2.90,HX1-.66,.118); rl=np.array([(-.030,0),(-.032,.014),(-.022,.026),(-.012,.034),(.012,.034),(.022,.026),(.032,.014),(.030,0),(-.030,0)]); R.add(np.stack([np.stack([np.full(9,x),.905+rl[:,1],zq+.05+rl[:,0]],1) for x in (HX1-.62,2.82)]),OAKX); R.box(((2.82+HX1-.62)/2,.10,zq+.05),(HX1-.62-2.82,.045,.050),OAKX,r=.005)
for x in xs: R.lathe([(.010,.91),(.013,.80),(.017,.66),(.011,.60),(.017,.57),(.020,.45),(.012,.36),(.018,.33),(.018,.12)],(x,0,zq+.05),OAK,n=10)
# ceiling
w=.0865; z=HZ0
while z<HZ1: b=min(w,HZ1-z); R.add(np.array([[[HX0-.3,H+v,z+u],[HX1,H+v,z+u]] for u,v in [(b,.004),(b-.004,0),(b/2+.004,0),(b/2,.004),(b/2-.004,0),(.004,0),(0,.004)]]),V(CREAM,rot=1,base=CREAM['base']*rf.uniform(.84,1.05)),HX1-HX0+.3,b); z+=w
J.run(R,*HNW,H,J.CROWN*[.5,.5],OAKX,ends=(-1,-1)); J.run(R,*HEW,H,J.CROWN*[.5,.5],OAKX,ends=(-1,-1))
# the green door stands open into the hall
DL=((1.985,-1.985),(2.715,-1.945)); DB=(DL[1],DL[0]); L_=fr(*DL)[4]
def paneldoor(W_,w_,h_,sp,t=.042):
    spx=V(sp,rot=1); E_,N_=E3(W_); k=.112; W2=(tuple(np.array(W_[1])),tuple(np.array(W_[0])))
    for u in (k/2,w_-k/2): bx(W_,u,h_/2+.01,k,h_,t,-t/2,sp)
    for a_,b_ in ((.0,.20),(.86,1.02),(h_-.125,h_)): bx(W_,w_/2,(a_+b_)/2+.01,w_-2*k+.001,b_-a_,t,-t/2,spx)
    for lo,hi in ((.21,.87),(1.03,h_-.115)):
        for wl,zz in ((W_,0.),(W2,t)):
            e_,n__=E3(wl); o=pt(wl,k,hi,zz); J.ring(R,o,e_*(w_-2*k),[0,-(hi-lo),0],n__,np.array([(0,0),(.003,.004),(.010,.005),(.016,-.002),(.020,-.013),(.050,-.013),(.072,-.005),(.074,-.005)]),sp); i=.074; R.flat(o+e_*i-np.array([0,i,0])-n__*.005,e_*(w_-2*k-2*i),[0,-(hi-lo-2*i),0],sp)
paneldoor(DB,L_,2.02,GREEN); rose(DB,.058,1.0,0.); rose(DL,L_-.058,1.0,.042)
for y in (.25,1.0,1.8): R.tube([(1.978,y-.045,-1.992),(1.978,y+.045,-1.992)],.006,BRD,n=8)
# a rail of hooks, a grey coverall on it
bx(HNW,.62,1.745,.52,.085,.022,.012,OAKX); 
for q in (.42,.55,.68,.81): R.tube([pt(HNW,q,1.765,.022),pt(HNW,q,1.768,.060),pt(HNW,q,1.790,.085),pt(HNW,q,1.815,.088)],[.006,.006,.005,.007],BRD,n=8); R.tube([pt(HNW,q,1.735,.022),pt(HNW,q,1.715,.045),pt(HNW,q,1.725,.062)],[.005,.005,.006],BRD,n=8)
def coverall(u0,top=1.70,bot=.33):
    """heavy cloth hung by its collar: it falls in folds, its sleeves down its sides"""
    G=S('plain',.17,(.98,1.0,.92),res=420,weave=6,fn=lambda a,u,v,r:a*(1+.16*(cv2.resize(r.random((26,10)).astype('f'),(len(u),len(v)),interpolation=cv2.INTER_CUBIC)-.5)+.05*(r.random((len(v),len(u))).astype('f')-.5))[...,None],kind='cloth')
    n,m=34,49; t=np.linspace(0,1,n); o=np.linspace(0,2*pi,m); P=[]
    for q in t:
        y=top+(bot-top)*q; wd=np.interp(q,[0,.04,.10,.30,.50,1.],[.045,.14,.205,.215,.195,.225]); dp=np.interp(q,[0,.05,.3,1.],[.030,.045,.062,.070]); k=np.interp(q,[0,.1,1],[.0,.25,1.]); f=1+k*.20*np.sin(o*6+1.1+q*.7)+k*.11*np.sin(o*11+.3-q*1.3); P.append(np.stack([np.cos(o)*wd*(1+.3*(f-1)),np.full(m,y)+.012*np.cos(o*2)*k,.030+dp+np.sin(o)*dp*f],1))
    P=np.stack(P); e_,nn=E3(HNW); o0=pt(HNW,u0,0,0); W3=lambda A:o0+A[...,0:1]*e_+np.array([0,1.,0])*A[...,1:2]+nn*A[...,2:3]; R.add(W3(P)[:,::-1],G)
    for s in (-1,1):
        c=np.array([[s*.165,top-.085,.085],[s*.225,top-.20,.095],[s*.250,top-.42,.10],[s*.245,top-.62,.115],[s*.235,top-.74,.115]]); q=np.linspace(0,1,16); C=np.stack([np.interp(q,np.linspace(0,1,5),c[:,i]) for i in range(3)],1); r_=np.interp(q,[0,.3,.9,1.],[.062,.058,.050,.046])*(1+.07*np.sin(q*38)); R.tube(W3(C),r_,G,n=18)
    B=len(R.L); cl=np.linspace(-.5,pi+.5,15); R.add(W3(np.stack([np.stack([np.cos(cl)*a_,np.full(15,top+y_),.070+np.sin(cl)*b_],1) for a_,b_,y_ in ((.060,.040,.045),(.085,.060,.030),(.105,.078,-.030))])),V(G,base=.14)); [R.add(W3(np.stack([np.stack([np.array([s*.085-.050,s*.085+.050]),np.full(2,y_),np.full(2,.146+d_)],1) for y_,d_ in ((top-.28,.004),(top-.285,.008),(top-.40,.006))]))[:, ::-1 if 0 else 1],V(G,base=.19)) for s in (-1,1)]
coverall(.55); bar3((2.60,.01,-2.66),(2.50,1.28,-2.865),.0115,V(OAK,base=.09)); R.box((2.605,.035,-2.655),(.30,.07,.045),V(OAK,base=.08),yaw=.3,r=.008)
# ---- the warehouse
R.tag='ware'; GX0,GX1,GZ0,GZ1,GY,EA,RI=-7.,7.,-13.2,-3.30,-3.6,2.55,4.35; WRES=450; BC,BM=(1.25,.60,.42),(.96,.88,.76)
mk=cv2.resize(np.random.default_rng(3).random((9,12)).astype('f'),(64,48),interpolation=cv2.INTER_CUBIC)
def brickwork(marks=None,low=1.5,seed=0):
    """old brick, and the plaster that still holds over most of it"""
    def fn(a,u,v,r):
        h,w=a.shape[:2]; r=np.random.default_rng(seed); nz=lambda c,o=0:cv2.resize(r.random((int(v[-1]/c)+3,int(u[-1]/c)+3)).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC); U,V__=np.meshgrid(u,v); cy,bl=.0745,.222; j=np.floor(V__/cy); uu=U/bl+.5*(j%2); i=np.floor(uu); fy=V__/cy-j; fx=uu-i; hsh=lambda s:np.modf(np.abs(np.sin(i*12.9898+j*78.233+s)*43758.5453))[0]; e=np.minimum(np.minimum(fx,1-fx)*bl,np.minimum(fy,1-fy)*cy); m=np.clip((.0068-e)/.003,0,1)
        b=(.13+.13*hsh(0.)**1.3)[...,None]*np.array([1.34,.58,.38],'f')*(.88+.24*hsh(3.)[...,None]); b=b*(.82+.36*nz(.05))[...,None]; b=b*(1-m[...,None])+np.array([.20,.165,.125],'f')*m[...,None]*.8
        k=.52*nz(1.3)+.27*nz(.42)+.14*nz(.13)+.07*nz(.045)+.03*nz(.02)-.015; hi=np.clip((v[-1]-V__)/v[-1],0,1); k=k+.15*np.exp(-((hi-.92)/.26)**2)-.07*np.exp(-((hi-.25)/.22)**2); g=np.clip((k-.53)/.012,0,1); rim=np.clip((k-.505)/.02,0,1)*(1-g); pl=a*(.80+.42*nz(.6))[...,None]*(.94+.12*nz(.04))[...,None]; pl=pl*(1-.30*np.clip(nz(1.1)-.62,0,1)*2)[...,None]
        o=b*(1-g[...,None])+pl*g[...,None]; o*=(1-.45*rim)[...,None]; o*=(1-.35*np.exp(-hi*v[-1]/.35))[...,None]; o=np.ascontiguousarray(o.astype('f')); K=w/u[-1]
        for P_,c,t in (marks or []): L=np.zeros((h,w),'f'); q=(np.array(P_)*[K,K]).astype(np.int32); cv2.polylines(L,[q],False,1.,max(2,int(t*K)),cv2.LINE_AA); L=cv2.GaussianBlur(L,(0,0),1.)*np.clip(.35+1.0*nz(.03),0,1)*.75; o=o*(1-L[...,None])+np.array(c,'f')*L[...,None]
        return o
    return fn
def crown(x,y,s,c): return [([(x,y),(x-.08*s,y-.62*s),(x+.22*s,y-.34*s),(x+.45*s,y-.80*s),(x+.66*s,y-.36*s),(x+.98*s,y-.66*s),(x+.90*s,y),(x,y)],c,.035),([(x+.03*s,y-.12*s),(x+.88*s,y-.13*s)],c,.026)]
def star(x,y,s,c): a=np.arange(6)*4*pi/5-pi/2; return [(np.stack([x+s*np.cos(a),y+s*np.sin(a)],1).tolist(),c,.022)]
def curl(x,y,s,c,k=3): t=np.linspace(0,1,80); return [(np.stack([x+s*t*2.2+.22*s*np.sin(t*k*6.28+1.5),y+.26*s*np.cos(t*k*6.28)],1).tolist(),c,.022)]
WHT,GRN,PNK,BLU=(.48,.50,.52),(.10,.26,.15),(.42,.14,.20),(.20,.28,.40); PW=S('n_plaster',.27,(1.0,.97,.90),res=WRES); YT=EA-GY
mw=crown(1.2,4.6,1.35,BLU)+curl(1.0,5.1,.75,WHT,4)+star(3.3,4.5,.26,WHT)+curl(6.9,4.9,.7,GRN)+crown(7.6,4.55,.7,WHT)+curl(3.9,5.3,.5,WHT,5); mn=crown(5.1,4.85,.8,PNK)+curl(6.3,4.9,.6,PNK,4)+star(8.3,4.9,.22,GRN)+curl(9.6,4.8,.5,GRN,4); me=curl(.9,4.7,.8,PNK,4)+star(3.2,4.6,.3,BLU)+crown(4.0,5.0,.7,PNK)+curl(7.,5.,.5,WHT)
GN=((GX0,GZ0),(GX1,GZ0)); GE=((GX1,GZ0),(GX1,GZ1)); GS=((GX1,GZ1),(GX0,GZ1)); GW=((GX0,GZ1),(GX0,GZ0)); wy0,wy1=-1.45,1.05
hn=[(.75,2.35,wy0,wy1),(3.85,5.45,-.35,1.0),(6.15,8.55,wy0-.1,wy1),(9.2,10.6,-.1,1.05),(11.6,13.2,wy0,wy1)]; he=[(1.3,2.6,wy0,wy1),(4.2,5.9,wy0,wy1),(7.3,8.7,wy0,wy1)]; hw=[(1.0,2.5,wy0,wy1),(4.3,5.7,wy0,wy1),(7.4,8.6,wy0,wy1)]
for W_,hh,mm,sd in ((GN,hn,mn,1),(GE,he,me,2),(GW,hw,mw,3)):
    R.wall(*W_,GY,EA,V(PW,fn=brickwork(mm,seed=sd)),hh); E_,N_=E3(W_); nb=.34
    for h in hh:
        u0,u1,y0,y1=h; 
        for o_,r_,d_ in ((pt(W_,u0,y1,0),-N_*nb,[0,-(y1-y0),0]),(pt(W_,u1,y1,-nb),N_*nb,[0,-(y1-y0),0]),(pt(W_,u0,y0,0),E_*(u1-u0),-N_*nb),(pt(W_,u0,y1,-nb),E_*(u1-u0),N_*nb)): R.flat(o_,r_,d_,V(PW,base=.24,fn=brickwork(seed=sd+9)))
        bx(W_,(u0+u1)/2,y0-.045,u1-u0+.20,.09,nb+.10,-nb/2+.05,V(PLA,base=.20),r=.012); nx_,ny_=max(3,int(round((u1-u0)/.33))),max(3,int(round((y1-y0)/.38))); zz=-nb*.72
        for i in range(nx_+1): bx(W_,u0+(u1-u0)*i/nx_,(y0+y1)/2,.030 if i%nx_ else .05,y1-y0,.040,zz,IRON_,r=.004)
        for i in range(ny_+1): bx(W_,(u0+u1)/2,y0+(y1-y0)*i/ny_,u1-u0,.028 if i%ny_ else .05,.036,zz,IRON_,r=.004)
        R.flat(pt(W_,u0,y1,zz-.01),E_*(u1-u0),[0,-(y1-y0),0],V(GLA,res=120))
    L=fr(*W_)[4]
    for i,u in enumerate(({14.:(.12,3.1,5.8,8.85,11.1,13.88),}.get(round(L,1)) or (.12,3.4,6.55,L-.12))): 
        B=len(R.L); bx(W_,u,(GY+EA-.35)/2,.42,EA-.35-GY,.24,.12,V(PW,fn=brickwork(seed=20+i+sd*7)),r=.02,n=1); bx(W_,u,EA-.30,.54,.13,.32,.16,V(PLA,base=.23),r=.02); bx(W_,u,GY+.16,.50,.32,.30,.15,V(PLA,base=.20),r=.02)
R.wall(*GS,GY,RI,V(PW,fn=brickwork(seed=5)),[(GX1-XE-.2,GX1-XW+.2,-.3,H+.2)])
for s,(zz0,zz1) in ((1,(GZ0,(GZ0+GZ1)/2)),(-1,(GZ1,(GZ0+GZ1)/2))):                  # the roof's boards, dark with age, and the purlins under them
    d=np.array([0,RI-EA,zz1-zz0]); ld=np.linalg.norm(d); nn=np.cross([1.,0,0],d/ld)*(-1 if s>0 else 1); nn=nn if nn[1]<0 else -nn; n_=int(ld/.19)
    for i in range(n_):
        a_=np.array([GX0,EA+.02,zz0])+d*i/n_; b_=np.array([GX0,EA+.02,zz0])+d*(i+1)/n_; P=np.array([[a_,a_+[GX1-GX0,0,0]],[b_,b_+[GX1-GX0,0,0]]]); P=P if s<0 else P[::-1]; R.add(P,V(FLO,rot=1,base=.060*rf.uniform(.7,1.3),res=160),GX1-GX0,ld/n_,smooth=False)
    for k in (.05,.30,.55,.80): c=np.array([0,EA,zz0])+d*k+nn*.09; R.box(tuple(c),(GX1-GX0,.13,.11),V(FLO,rot=1,base=.075),r=.01,tilt=(0,0))
TW=V(FLO,base=.115,res=330); TWX=V(TW,rot=1)
def beam(p,q,w_,h_,sp=TW):
    p,q=np.array(p,float),np.array(q,float); d=q-p; L=np.linalg.norm(d); d/=L; s=np.cross(d,[0,1.,0]); s=s/np.linalg.norm(s) if np.linalg.norm(s)>.05 else np.array([1.,0,0]); up=np.cross(s,d); B=len(R.L); R.box((0,0,0),(w_,L,h_),sp,r=.012,n=1,rough=.003)
    for x in R.L[B:]: P=x['P']; x['P']=(p+q)/2+P[...,0:1]*s+P[...,1:2]*d+P[...,2:3]*(-up if 0 else np.cross(s,d))
zm=(GZ0+GZ1)/2
for x in (-5.55,-3.9+.0,-1.2,1.85,4.1,5.95):
    beam((x,EA-.16,GZ0+.02),(x,EA-.16,GZ1),.20,.26); beam((x,EA-.05,GZ0+.1),(x,RI-.18,zm),.17,.22); beam((x,EA-.05,GZ1-.1),(x,RI-.18,zm),.17,.22); beam((x,EA-.05,zm),(x,RI-.2,zm),.16,.16)
    for s,e_ in ((1,GZ0),(-1,GZ1)): beam((x,EA-.05,zm+(e_-zm)*.06),(x,EA+(RI-EA)*.48,zm+(e_-zm)*.48),.13,.15); beam((x,EA-.05,zm+(e_-zm)*.52),(x,EA+(RI-EA)*.46,zm+(e_-zm)*.52),.11,.12)
# its floor: wide boards, dust and sand over them
def dusty(a,u,v,r):
    h,w=a.shape[:2]; nz=lambda c:cv2.resize(r.random((int(v[-1]/c)+3,int(u[-1]/c)+3)).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC); V__=v[:,None]/.19; j=np.floor(V__); f=V__-j; t=np.random.default_rng(4).uniform(.75,1.22,400)[j.astype(int)%400]; g=np.clip((.035-np.minimum(f,1-f))/.02,0,1); k=np.clip(.55*nz(1.6)+.3*nz(.4)+.15*nz(.1)+.05,0,1)[...,None]**1.3; o=a*t[...,None]*(1-.75*g[...,None]); return (o*(1-.72*k)+np.array([.235,.185,.125],'f')*.72*k)*(.93+.14*nz(.03))[...,None]
R.flat((GX0,GY,GZ0),(GX1-GX0,0,0),(0,0,GZ1-GZ0),V(FLO,rot=1,base=.13,res=330,fn=dusty))
# two hoists on their chains, and the long beam that hangs crooked between them
def chain(x,z,y0,y1,s=.055):
    n=int((y1-y0)/(s*1.45)); o=np.linspace(0,2*pi,13)
    for i in range(n): y=y1-i*s*1.45; a_=(i%2)*pi/2; R.tube([(x+np.cos(a_)*s*.52*np.cos(t),y-s*np.sin(t),z+np.sin(a_)*s*.52*np.cos(t)) for t in o],s*.17,V(TIN,base=.07),n=5)
def hoist(x,z,y,foot):
    chain(x,z,y,RI-.9); R.lathe(J.eased([(0,.16),(.07,.15),(.105,.10),(.11,0),(.105,-.10),(.07,-.15),(0,-.16)],3),(x,y-.10,z),V(TIN,base=.09),n=20); R.box((x,y-.10,z),(.28,.20,.09),V(TIN,base=.08),r=.03,n=2); chain(x+.06,z,foot+.1,y-.22,.050); chain(x-.07,z+.02,foot-.9,y-.22,.030); R.tube([(x+.06,foot+.12,z),(x+.06,foot+.02,z),(x+.03,foot-.06,z),(x-.03,foot-.06,z),(x-.06,foot+.0,z)],[.016,.018,.020,.016,.007],V(TIN,base=.08),n=8)
hoist(-1.95,-8.2,.55,-.12); hoist(2.35,-8.2,.42,-.42); beam((-3.1,-.30,-8.15),(3.9,-.66,-8.3),.30,.27,V(TW,base=.135)); [R.tube([(x+.17*np.cos(t)*1.05,y+.20*np.sin(t),-8.2+.0*t) for t in np.linspace(0,2*pi,17)],.014,V(TIN,base=.07),n=6) for x,y in ((-1.89,-.36),(2.41,-.57))]
def ladder(x,z,yaw,h_=2.35):
    B=len(R.L); YW=V(FLO,base=.16,tint=np.array([1.1,.95,.65],'f'))
    for s in (-1,1): beam((s*.27,0,.42),(s*.15,h_,.02),.035,.075,YW); beam((s*.25,0,-.46),(s*.14,h_-.06,-.04),.030,.050,YW)
    for i in range(1,8): k=i/8; R.box((0,h_*k,.42-.40*k),(.54-.24*k,.022,.085),V(YW,rot=1),r=.004)
    for i in (1,3,5): k=i/7; R.box((0,h_*k,-.46+.42*k),(.48-.22*k,.030,.020),V(YW,rot=1),r=.004)
    R.box((0,h_+.01,.0),(.36,.030,.24),V(YW,rot=1),r=.006); [R.tube([(s*.22,h_*.42,.25),(s*.205,h_*.42,-.27)],.006,V(TIN,base=.12),n=6) for s in (-1,1)]; turn(R,B,yaw,(x,GY,z))
ladder(-3.35,-7.0,.5); ladder(2.95,-9.3,-.35)
# lumber stacked along the far wall, sacks, a crate, a spool, a radiator, pipe and boards leaning
for lay in range(4):
    for i in range(7): x=-5.0+rf.normal(0,.06); R.box((x+.02*lay,GY+.10+.055*lay,-12.3+.24*i+rf.normal(0,.01)),(3.4-.15*lay+rf.uniform(-.4,.4),.042,.20),V(TWX,base=.15*rf.uniform(.8,1.25)),yaw=rf.normal(0,.02),r=.004)
[R.box((x,GY+.04,-11.6),(.09,.08,1.9),TW,r=.005) for x in (-6.2,-5.,-3.8)]
def sack(x,y,z,yaw,s=1.): 
    B=len(R.L); R.box((0,.075*s,0),(.62*s,.135*s,.38*s),S('n_plaster',.25,(1.,.93,.80),res=420),r=.060*s,n=5,bulge=.022,rough=.008); [R.box((q*.315*s,.075*s,0),(.03,.10*s,.33*s),S('n_plaster',.22,(1.,.93,.80),res=420),r=.012,n=3,rough=.006) for q in (-1,1)]; turn(R,B,yaw,(x,GY+y,z))
for x,y,z,yw in ((-5.9,.0,-6.3,.1),(-5.3,0,-6.1,.4),(-5.75,0,-5.75,-.2),(-5.1,.0,-5.55,.1),(-5.6,.13,-6.05,.3),(-5.3,.13,-5.7,-.1),(-4.5,0,-6.3,1.2),(-3.9,.27+.0,-12.,.1),(-4.6,.27,-12.0,-.1),(-4.2,.40,-12.05,.05)): sack(x,y,z,yw)
for i in range(26): x,z=-4.35+rf.normal(0,.38),-8.4+rf.normal(0,.28); R.box((x,GY+.06+abs(rf.normal(0,.08)),z),(rf.uniform(.18,.5),rf.uniform(.05,.09),rf.uniform(.05,.10)),V(TWX,base=.09*rf.uniform(.6,1.4)),yaw=rf.uniform(0,3.1),tilt=(rf.normal(0,.2),rf.normal(0,.2)),r=.006)
B=len(R.L); [R.lathe([(0,y+.022),(.44,y+.022),(.45,y),(.44,y-.022),(0,y-.022)],(0,0,0),V(TW,base=.15),n=30) for y in (.03,.62)]; R.lathe([(.22,.6),(.20,.34),(.22,.05)],(0,0,0),S('plain',.04,(1.,.9,.8),res=200),n=24); [R.lathe([(.225,.10+k*.036+.017),(.243,.10+k*.036),(.225,.10+k*.036-.017)],(0,0,0),RUBB,n=24) for k in range(13)]; turn(R,B,0,(-.9,GY,-10.3))
def radiator(u,w_=1.25,h_=.86):
    n_=int(w_/.075); 
    for i in range(n_): x=u-w_/2+(i+.5)*w_/n_; bx(GN,x,GY+.10+h_/2,.060,h_,.17,.22,V(IRON_,base=.10),r=.026,n=2); bx(GN,x,GY+.10+h_/2,.064,h_-.16,.06,.22,RUBB,r=.01)
    [bx(GN,u+s*(w_/2-.08),GY+.05,.05,.10,.15,.22,V(IRON_,base=.09),r=.01) for s in (-1,1)]
radiator(4.65); radiator(9.9,1.0)
R.box((-1.9,GY+.33,-12.2),(1.0,.66,.72),V(TWX,base=.12),yaw=.1,r=.01); [R.box((-1.9+q,GY+.33,-11.83),(.10,.66,.03),V(TW,base=.14),yaw=.1,r=.005) for q in (-.42,0,.42)]
for i in range(9): x=6.72-.02*i; z=-6.2-.16*i; beam((6.05-.05*i,GY+.01,z),(x+.12,GY+2.3+.2*np.sin(i*2.1),z+.05),.14,.035,V(TW,base=.12*rf.uniform(.7,1.3)))
for i in range(5): R.box((6.55-.10*i,GY+.55,-4.5-.03*i),(.05,1.1-.06*i,1.25),V(OAK,base=.06+.01*i),r=.01,tilt=(0,.12))
R.box((6.2,GY+.30,-10.9),(.85,.60,.60),V(OAK,base=.055),yaw=1.45,r=.01); R.lathe(J.eased([(.37,.58),(.39,.57),(.385,.53),(.36,.50),(.33,.04),(.30,.0)],3),(4.9,GY,-12.35),V(TIN,base=.14),n=32); R.lathe([(.365,.575),(.33,.06),(0,.05)][::-1],(4.9,GY,-12.35),V(TIN,base=.08),n=28)
q=np.linspace(0,1,7); [R.lathe([(0,.42*(1-t_)**0+0) for t_ in ()] or [(0,.36),(.25,.28),(.55,.12),(.85,.02),(.95,0)],(x,GY,z),S('n_plaster',.30,(1.,.94,.82),res=260),n=26) for x,z in ((-.6,-12.1),(3.9,-5.2))]
# the old bar front he saved, a cloth over its end, a red tool case on it
B=len(R.L); BA=V(OAK,base=.055,tint=np.array([1.15,.9,.72],'f'),res=420); BF=((-2.05,.0),(2.05,.0)); panels_h=1.02; R.box((0,panels_h+.03,-.36),(4.3,.060,.80),V(BA,rot=1),r=.014,n=2); R.box((0,panels_h/2,-.37),(4.1,panels_h,.70),BA,r=.005,sides='xXzZ'); R.box((0,.07,-.33),(4.16,.14,.74),V(BA,rot=1),r=.008)
for i in range(7): x0,x1=-2.05+4.1*i/7+.055,-2.05+4.1*(i+1)/7-.055; J.ring(R,(x0,.90,-.018),(x1-x0,0,0),(0,-.70,0),(0,0,1),np.array([(0,0),(.004,.016),(.014,.018),(.022,.008),(.028,-.006),(.070,-.004),(.095,.008),(.098,.008)]),BA); R.flat((x0+.098,.802,-.010),(x1-x0-.196,0,0),(0,-.504,0),BA)
for i in range(8): x=-2.05+4.1*i/7; R.box((x,.55,-.006),(.075,.86,.030),BA,r=.008)
U_=np.linspace(.35,1.25,16); dr=np.array([(-.74,1.066),(-.40,1.068),(-.02,1.068),(.046,1.055),(.056,.98),(.055,.78),(.062,.55)]); CL=S('plain',.36,(1.,.92,.76),res=420,weave=6,kind='cloth',fn=lambda a,u,v,r:a*(1+.3*(cv2.resize(r.random((9,9)).astype('f'),(len(u),len(v)),interpolation=cv2.INTER_CUBIC)-.5))[...,None]); R.add(np.array([[[x+.02*np.sin(k*1.4),y+(.03*np.sin(x*7.) if k==6 else .003*np.sin(x*23+k)),z+(.016*np.sin(x*19.) if k>3 else 0)] for x in U_] for k,(z,y) in enumerate(dr)]),CL)
R.box((.72,1.19,-.36),(.66,.22,.30),S('plain',.16,(1.6,.34,.20),res=420,gloss=1.2,dull=.4,edge=-.5,edge_w=.01),yaw=.12,r=.018,n=2); R.tube([(.55,1.30,-.34),(.57,1.345,-.345),(.86,1.345,-.38),(.88,1.30,-.385)],.011,RUBB,n=7); R.box((.72,1.205,-.205),(.67,.012,.01),V(TIN,base=.2),yaw=.12,r=.002)
turn(R,B,-.42,(1.95,GY,-6.9))
# ---- the iron landing outside the front door, and the stair down to the yard
R.tag='out'; LX1,LX0,LZ0,LZ1=XW-.28,-3.05,-1.36,-.14; RUST=S('plain',.060,(1.35,.82,.58),res=300,gloss=1.2,dull=.5)
R.wall((XW-.29,ZS+.14),(XW-.29,GZ1),GY,RI-1.,V(PLA,base=.26),[(ZS+.14+.345,ZS+.14+1.155,-.02,2.06)]) if 0 else R.wall((XW-.29,GZ1),(XW-.29,ZS+.14),GY,H+.6,V(PLA,base=.26),[(-1.155-GZ1,-.345-GZ1,-.02,2.06)])
for x in np.arange(LX0,LX1+.001,.034): R.box((x,-.030,(LZ0+LZ1)/2),(.005,.030,LZ1-LZ0),RUST,r=.001,sides='xXYy')
for z in np.arange(LZ0,LZ1+.01,.105): R.box(((LX0+LX1)/2,-.030,z),(LX1-LX0,.022,.006),RUST,r=.001,sides='zZYy')
for a_,b_ in (((LX0,LZ0),(LX1,LZ0)),((LX0,LZ1),(LX1,LZ1)),((LX0,LZ0),(LX0,LZ1))): beam((a_[0],-.08,a_[1]),(b_[0],-.08,b_[1]),.045,.13,RUST)
def rail(p,q,n_=8,h_=.98):
    p,q=np.array(p,float),np.array(q,float); up=np.array([0,1.,0]); [R.tube([p+up*y,q+up*y],r_,RUST,n=8) for y,r_ in ((h_,.019),(.10,.011),(h_-.12,.009))]
    for i in range(n_+1): c=p+(q-p)*i/n_; R.tube([c+up*(.0 if i%n_==0 else .10),c+up*h_],.017 if i%n_==0 else .0075,RUST,n=7)
sx1=LX0-3.6*1.18; rail((LX1-.02,0,LZ0),(LX0,0,LZ0),10); rail((LX1-.02,0,LZ1),(LX0,0,LZ1),10); rail((LX0,0,LZ0),(sx1,GY,LZ0),26); rail((LX0,0,LZ1),(sx1,GY,LZ1),26)
for z in (LZ0,LZ1): beam((LX0,-.10,z),(sx1,GY-.02,z),.035,.20,RUST)
for i in range(1,19): k=i/19; R.box((LX0+(sx1-LX0)*k,GY*k-.02,(LZ0+LZ1)/2),(.27,.030,LZ1-LZ0-.05),RUST,r=.004)
[beam((LX0+.05,-.1,z),(LX0+.05,GY,z),.08,.08,RUST) for z in (LZ0+.03,LZ1-.03)]
# ---- the light: an hour before the sun goes, in from over the street; and the sky in every window
el=np.radians(19.); WAY=(-.34*np.cos(el),-np.sin(el),-.94*np.cos(el)); WAY=(.37*np.cos(el),-np.sin(el),-.93*np.cos(el)); R.suns=[dict(e=26.,c=(1,.70,.40),way=WAY)]; SKC=(1.,.90,.76)
mid=lambda W_,h,z:tuple(float(q) for q in pt(W_,(h[0]+h[1])/2,(h[2]+h[3])/2,z))
R.sky=[dict(at=mid(W_,h,-z_),size=(h[1]-h[0],h[3]-h[2]),face=tuple(float(q) for q in E3(W_)[1]),e=e_*2.6,c=SKC) for W_,h,z_,e_ in [(SW,HD,.42,1.7),(SW,HA,.60,1.5),(WW,(HWm[0]+.02,HWm[1]-.02,.90,2.0),.62,1.5),(HEW,hE,.25,2.0)]+[(HSW,h,.25,1.6) for h in hS]+[(W_,h,.42,2.4) for W_,hh in ((GN,hn),(GE,he),(GW,hw)) for h in hh]]
