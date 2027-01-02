"""St. Jude's Acadian Church on its Sunday, out of Andy's twelve paintings of it: the church itself, its porch, tower and nave. x east, z south (the street), metres; the porch's middle x 0. It stands in the real place round it
(../real/old_town, LOT=st_jude), in the room of that place's own church."""
import os,sys; sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),d) for d in ('.','../bung')]; from where import *
JUD=WORK+'/jude'; sys.path[:0]=[JUD,BUNG]
from frame import *
RES={'porch':.74,'front':.46,'high':.30,'side':.20,'roof':.16,'hall':.48,'nave':.26,'pews':.21,'altar':.34,'far':.28,'mort':.25,'fern':1.}; RS=.70; EXPO=1.06; GRADE=[.84,1.,1.20]; FLOOR=.05; GLOW=1.0; AROUND=((0.,2.4,-20.),(-7.5,.48,-37.5),(7.5,9.,-10.5))
R=Room(33); R.lights=[]; FL,EV,RG=.5,9.0,13.0; ZT,ZF,ZB=-6.4,-10.,-38.; TW=2.5; HT=12.5
STONE=S('j_stone',.40,(.98,1.02,.84),res=500,gloss=.25,dull=.62,weave=4); TRIM=S('j_trim',.46,(.96,1.03,.90),res=500,gloss=.3,dull=.58,weave=4); MORT=S('plain',1.0,(1.08,1.,.86),res=90); PLAST=S('j_plaster',.50,(1.0,1.,1.0),res=420,gloss=.12,dull=.7,weave=4); BOARD=S('n_oak',.075,(1.,.98,.95),res=520,gloss=1.2,dull=.42,weave=1); BOARDX=V(BOARD,rot=1)
PEW=S('j_pew',.060,(.84,1.03,1.05),res=560,gloss=2.4,dull=.28,edge=.9,edge_w=.005,weave=1); PEWX=V(PEW,rot=1); FLAG=S('j_trim',.24,(.98,1.,.86),res=460,gloss=1.3,dull=.36,weave=4); IRON=S('plain',.030,(1.02,1.,.96),res=420,gloss=2.6,dull=.30); LEAD=S('plain',.030,(1.,.98,.95),res=260,gloss=2.,dull=.4); TERRA=S('j_trim',.20,(1.55,.86,.55),res=520,gloss=.3,dull=.6,weave=4); SOIL=S('j_trim',.03,(1.1,.9,.7),res=300)
GREEN_=S('plain',.085,(.72,1.20,.30),res=300,kind='leaf',gloss=.8,dull=.45); GOLD=V(J.BRASS,base=.30,dull=.26); BRZ=V(J.BRASS,base=.085,dull=.40,gloss=9.); SLATE=S('plain',.085,(.97,1.,1.06),res=420,gloss=1.,dull=.45)
SF=((-TW,ZT),(TW,ZT)); WT=((-TW,ZF),(-TW,ZT)); ET=((TW,ZT),(TW,ZF)); GF=((-8.,ZF),(8.,ZF)); WN=((-8.,ZB),(-8.,ZF)); EN=((8.,ZF),(8.,ZB)); BK=((8.,ZB),(-8.,ZB))
UW=lambda z:z-ZB; UE=lambda z:ZF-z
# ---- the mouldings
HOOD=J.arc((.0,-.02),(.0,.060),(.030,.085),(.060,.060),(.075,.055),(.095,.090),(.150,.100),(.190,.070),(.200,.0)); HOODS=HOOD*[.62,.72]; REV=lambda d:[(0,-d),(0,-d*.5),(0,.0)]
CORN=J.arc((0,0),(.0,.02),(-.0,.20),(-.04,.21),(-.06,.17),(-.10,.15),(-.14,.10),(-.17,.09),(-.20,.05),(-.22,0)); STR=J.arc((.10,0),(.085,.08),(.03,.115),(-.02,.105),(-.05,.06),(-.085,.045),(-.10,0)); PLI=J.arc((.07,0),(.06,.030),(.02,.095),(-.03,.10),(-.06,.085),(-.075,.08))
def moulding(W_,u0,u1,y,prof,sp=TRIM,ends=(0,0),off=0.): a,b=along(W_,u0,u1); _,_,n,_,_=fr(*W_); J.run(R,tuple(np.array(a)+n*off),tuple(np.array(b)+n*off),y,prof,V(sp,rot=1),ends=ends)
def cap(W_,u0,u1,y,d,sp=TRIM,off=0.):       # the top of a ledge, falling a little to the front
    put(R,[[pt(W_,u0,y+.02,off-.02),pt(W_,u1,y+.02,off-.02)],[pt(W_,u0,y,off+d),pt(W_,u1,y,off+d)]],sp,(0,1,0))
def prism(W_,u,w,prof,sp,res=None):
    """something that stands out of a wall, w wide, its side view (out, y) from the top down: a buttress with its weathering"""
    sp=sp if res is None else V(sp,res=res); p=np.array(prof,float); E_,N_=E3(W_); r=.018; q=[]
    for i in range(len(p)): q.append(p[i]) if i in (0,len(p)-1) else q.extend([p[i]+(p[i-1]-p[i])/np.linalg.norm(p[i-1]-p[i])*r,p[i]+(p[i+1]-p[i])/np.linalg.norm(p[i+1]-p[i])*r])
    q=np.array(q); a,b=u-w/2,u+w/2; us=[a,a+.006,a+.018,b-.018,b-.006,b]; zs=[-.018,-.006,0,0,-.006,-.018]; s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]); put(R,[[pt(W_,uu,y,d+dz) for uu,dz in zip(us,zs)] for d,y in q],sp,N_,w=w,h=s[-1],U=(np.array(us)-a)/w,W=s/s[-1])
    ys=np.linspace(q[0,1],q[-1,1],max(3,int(abs(q[0,1]-q[-1,1])/.25)+2)); ys=np.unique(np.concatenate([ys,q[:,1]]))[::-1]; dd=np.interp(-ys,-q[:,1],q[:,0])
    for uu,sg in ((a,-1),(b,1)): P=np.array([[pt(W_,uu,y,-.05),pt(W_,uu,y,max(d-.018,-.05))] for y,d in zip(ys,dd)]); put(R,P,sp,E_*sg,w=max(dd)+.05,h=ys[0]-ys[-1],W=(ys[0]-ys)/(ys[0]-ys[-1]))
def buttress(W_,u,w,tiers,res=None): 
    """tiers: (top, how far out) from the ground up"""
    L=[(0,tiers[-1][0]+.42)]; 
    for i in range(len(tiers)-1,-1,-1): L+=[(tiers[i][1],tiers[i][0]),(tiers[i][1],tiers[i-1][0]+.40 if i else .0)]
    prism(W_,u,w,L,STONE,res)
    for y,d in tiers: moulding(W_,u-w/2-.012,u+w/2+.012,y+.006,PLI*[.8,.45],V(TRIM,res=res or TRIM['res']),ends=(1,1),off=d-.012)
# ---- the tower's front: the great door and the round window
R.tag='front'; DOOR=(0.,2.0,FL,3.3); ROSE=(9.6,.96); keep_f=lambda u,y:~inside(u-TW,y,DOOR,.02)&(np.hypot(u-TW,y-ROSE[0])>ROSE[1]+.02)
R.tag='porch'; blocks(R,SF,0,2*TW,1.02,5.10,STONE,keep_f,seed=6,mortar=None); R.tag='front'; blocks(R,SF,0,2*TW,5.10,7.86,STONE,keep_f,seed=61,h=.69); blocks(R,SF,0,2*TW,7.94,HT-.05,STONE,keep_f,seed=62,h=.64); R.tag='mort'; [blocks(R,SF,0,2*TW,a,b,STONE,lambda u,y:y<-9,mortar=MORT) for a,b in ()]
def joints(W_,u0,u1,y0,y1,keep=None):
    st=.12 if keep is None else .065 if R.tag in ('front','mort','porch','hall') else .11
    us,ys=np.linspace(u0,u1,max(2,int((u1-u0)/st))+1),np.linspace(y1,y0,max(2,int((y1-y0)/st))+1); Q,V_=np.meshgrid(us,ys); E_,N_=E3(W_); c=None
    if keep is not None: a,b=np.meshgrid((us[1:]+us[:-1])/2,(ys[1:]+ys[:-1])/2); c=~np.logical_and.reduce([keep(a+i*st*.52,b+j*st*.52) for i in (-1,0,1) for j in (-1,0,1)])
    R.add(pt(W_,0,0,0)+E_*Q[...,None]+np.array([0,1.,0])*V_[...,None]-N_*.011,MORT,u1-u0,y1-y0,U=(us-u0)/(u1-u0),W=(y1-ys)/(y1-y0),cut=c,smooth=False)
joints(SF,0,2*TW,-.1,HT,keep_f)
def framed(W_,o,prof=HOOD,deep=.24,sp=TRIM,foot=True,sill=True):
    p,n=outline(o); sweep(R,W_,p,n,prof,sp); sweep(R,W_,p,n,[(0,-deep),(0,-.02)],V(sp,base=sp['base']*.92))
    if sill: u,w,y0,_=o; bx(R,W_,u,y0-.07,w+2*prof[-1][0]+.10,.14,deep+.12,(.12-deep)/2,sp,r=.014,n=2)
R.tag='porch'; oD=(TW,2.0,FL,3.3); framed(SF,oD,HOOD*[1.25,1.25],.30,sill=False)
for s in (-1,1): bx(R,SF,TW+s*(1.0+.125),3.34,.36,.17,.20,.07,TRIM,r=.014); bx(R,SF,TW+s*(1.0+.125),.5+.13,.32,.26,.19,.07,TRIM,r=.014)
bx(R,SF,1.0,.5,1.2-.0,1.05,.30,.10,STONE,r=.02) if 0 else None
for s in (-1,1):
    a,b=(0,TW-1.20) if s<0 else (TW+1.20,2*TW); bx(R,SF,(a+b)/2,.44,b-a,1.1,.26,.06,STONE,r=.02,n=3); moulding(SF,a+(0 if s<0 else .05),b-(.05 if s<0 else 0),1.02,PLI,ends=(0,1) if s<0 else (1,0),off=.19); cap(SF,a,b,1.085,.20,off=0)
    buttress(SF,TW+s*2.2,.60,[(3.4,.42),(7.2,.27)])
moulding(SF,-.0,2*TW,7.90,STR,ends=(1,1)); [moulding(W_,0,3.6,7.90,STR,ends=e) for W_,e in ((WT,(0,1)),(ET,(1,0)))]
# the round window: a deep ring, eight spokes, a hub; the glass is his
R.tag='front'; ry,rr=ROSE; an=np.linspace(0,2*pi,49); E_,N_=E3(SF); ring_=lambda prof,sp:put(R,[[pt(SF,TW+(rr+o)*np.sin(a),ry+(rr+o)*np.cos(a),d) for a in an] for o,d in prof],sp,np.array([[N_*.6-(E_*np.sin(a)+np.array([0,1.,0])*np.cos(a))*(1 if o<.10 else -1) for a in an] for o,d in prof]))
ring_(HOOD*[1.35,1.2],TRIM); ring_([(0,-.26),(0,-.1),(0,0)],TRIM)
def tor(r,t,z,sp=TRIM): k=np.linspace(0,2*pi,9); R.add(np.array([[pt(SF,TW+(r+t*np.cos(q))*np.sin(a),ry+(r+t*np.cos(q))*np.cos(a),z+t*.9*np.sin(q)) for a in an] for q in k]),sp) ; P=R.L[-1]['P']; c=np.array(pt(SF,TW,ry,z)); n_=faces(P)[2].mean(0); n0=(faces(P)*(N_*1.)).sum(-1)[1:3].mean(); (R.L.pop(),R.add(P[:,::-1],sp)) if n0<0 else None
tor(rr-.02,.060,-.13); tor(.335,.058,-.12)
for i in range(8): a=i*pi/4+pi/8*0; d=np.array([np.sin(a),np.cos(a)]); beam(R,pt(SF,TW+d[0]*.37,ry+d[1]*.37,-.13),pt(SF,TW+d[0]*(rr-.05),ry+d[1]*(rr-.05),-.13),.085,.095,TRIM,r=.030,up=N_)
k=np.linspace(0,rr,4); gp=[[pt(SF,TW+q*np.sin(a),ry+q*np.cos(a),-.17) for a in an] for q in k]; gu=[[(rr+q*np.sin(a),rr-q*np.cos(a)) for a in an] for q in k]
def disc(z,sp,back): 
    P=np.array([[pt(SF,TW+q*np.sin(a),ry+q*np.cos(a),z) for a in an] for q in k]).reshape(-1,3); I=np.arange(4*49).reshape(4,49); F=np.concatenate([np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,3)]); n=np.cross(P[F[60,1]]-P[F[60,0]],P[F[60,2]]-P[F[60,0]]); F=F[:,::-1] if (n@N_<0)!=back else F; R.soup(P,np.array(gu).reshape(-1,2),F,sp,2*rr,2*rr,smooth=False)
disc(-.17,S('j_rose',.62,res=420,gloss=3.,dull=.12,weave=12),False)
# the tower's two sides and its back over the roof
oL=(UW(-7.78)-(ZF-ZB),1.6,2.3,5.1); oN=(-9.34-ZF,.62,2.25,4.15); oE=(1.8,.8,3.6,6.0); kW=lambda u,y:~inside(u,y,oL,.02)&~inside(u,y,oN,.02); kE=lambda u,y:~inside(u,y,oE,.02)
oL=(-7.78-ZF,1.6,2.3,5.1)
for W_,kp,sd in ((WT,kW,7),(ET,kE,8)):
    R.tag='front'; blocks(R,W_,0,3.6,1.02,7.86,STONE,kp,seed=sd); R.tag='high'; blocks(R,W_,0,3.6,7.94,HT-.05,STONE,None,seed=sd+40,h=.64); R.tag='front'; joints(W_,0,3.6,.9,HT,kp); bx(R,W_,1.8,.49,3.6,1.0,.26,.06,STONE,r=.02,n=5); moulding(W_,0,3.6,1.02,PLI,off=.19,ends=(0,1) if W_ is WT else (1,0)); cap(W_,0,3.6,1.085,.20)
R.tag='front'; framed(ET,oE,HOODS,.26); framed(WT,oL,HOOD,.30,sill=False); framed(WT,oN,HOODS*[.8,.8],.34)
R.tag='far'; skin(R,((TW,ZF+.02),(-TW,ZF+.02)),0,5,10.,HT,V(STONE,res=200)) 
WIN=S('j_win',1.9,res=420,kind='stain'); WINO=S('j_win',.13,(.9,.95,1.15),res=420,gloss=4.,dull=.10,kind='glow')
R.tag='front'; pane(R,ET,oE,-.24,WINO)
# the loft door, planked and strapped, and the small saint beside it
WOOD_=V(PEW,base=.075,tint=np.array([1.,.95,.9],'f'),gloss=1.4,dull=.36)
def planks(W_,u0,u1,y0,y1,z,n,sp,top=None,t=.05):
    for i in range(n):
        a,b=u0+(u1-u0)*i/n,u0+(u1-u0)*(i+1)/n; yt=y1 if top is None else min(y1,float(top((a+b)/2))); bx(R,W_,(a+b)/2,(y0+yt)/2,b-a-.005,yt-y0,t,z,V(sp,base=sp['base']*R.r.uniform(.8,1.2)),r=.007)
planks(WT,oL[0]-.78,oL[0]+.78,2.34,6.4,-.22,9,WOOD_,top=lambda u:5.1+np.sqrt(max(1.6**2-(abs(u-oL[0])+.8)**2,0)))
for y in (2.75,3.7,4.65): bx(R,WT,oL[0]-.02,y,1.40,.06,.012,-.19,IRON,r=.004)
bx(R,WT,oL[0],3.6,.028,2.9,.03,-.19,V(WOOD_,base=.05),r=.008); R.tube([pt(WT,oL[0]+.14+.05*np.cos(a),3.35+.06*np.sin(a),-.165) for a in np.linspace(0,2*pi,17)],.008,IRON,n=8)
def saint(at,yaw,h,sp,seed=1,fine=1.):
    """a draped figure cut in stone: the robe falls in folds, the hands are laid together, a veil over the head"""
    r=np.random.default_rng(seed); B=len(R.L); M_=int(48*fine)//2*2; t=np.linspace(0,1,int(44*fine)); a=np.linspace(0,2*pi,M_+1); yy=t*.845*h; rx=np.interp(t,[0,.06,.30,.55,.70,.80,.90,.96,1],[.155,.150,.125,.118,.122,.140,.138,.080,.050])*h; rz=rx*np.interp(t,[0,.5,.8,1],[.82,.74,.62,.8]); A,T_=np.meshgrid(a,t); f=.085*(1-T_)**.7*np.sin(9*A+2.2*np.sin(3*T_+A)+r.uniform(0,6))+.045*(1-T_*.6)*np.sin(17*A-4*T_+1.); f*=(.35+.65*np.clip(np.cos(A)+.6,0,1)); k=1+f
    R.add(np.stack([rx[:,None]*k*np.sin(A),np.repeat(yy[:,None],M_+1,1),rz[:,None]*k*np.cos(A)],2)[::-1],sp)
    v=np.linspace(0,pi,int(20*fine)); H_=np.stack([np.outer(np.sin(v),np.sin(a))*.058*h,np.repeat((.905*h+.072*h*np.cos(v))[:,None],M_+1,1),np.outer(np.sin(v),np.cos(a))*.066*h*(1+.0)],2); R.add(H_,sp)
    R.tube([(0,.90*h,.064*h),(0,.886*h,.071*h),(0,.878*h,.064*h)],[.004*h,.008*h,.006*h],sp,n=8)
    N2=int(32*fine)+1; vt=np.linspace(0,1,int(24*fine)); va=np.linspace(.62,2*pi-.62,N2); VR=np.interp(vt,[0,.10,.28,.42,.60,1],[.008,.060,.078,.088,.150,.150])*h; VY=np.interp(vt,[0,.10,.28,.42,.60,1],[.985,.972,.91,.855,.78,.36])*h; P=np.stack([VR[:,None]*np.sin(va)*(1+.05*np.sin(7*va)*vt[:,None]),np.repeat(VY[:,None],N2,1),VR[:,None]*np.cos(va)*.86*(1+.05*np.sin(7*va)*vt[:,None])],2); R.add(P,sp); R.add(P[:,::-1]*[.985,1,.985],sp)
    for s in (-1,1): R.tube([(s*.125*h,.755*h,.01*h),(s*.150*h,.66*h,.045*h),(s*.115*h,.585*h,.095*h),(s*.040*h,.625*h,.130*h)],[.042*h,.046*h,.044*h,.030*h],sp,n=12); R.tube([(s*.040*h,.620*h,.130*h),(s*.020*h,.665*h,.145*h),(s*.008*h,.715*h,.148*h),(s*.004*h,.735*h,.147*h)],[.022*h,.020*h,.014*h,.004*h],sp,n=8)
    R.lathe([(.0,.0),(.17*h,0),(.17*h,-.05*h),(.18*h,-.055*h),(.18*h,-.10*h)],(0,0,0),sp,n=8,turn=pi/8); turn(R,B,yaw,at)
STAT=V(TRIM,base=.50,res=360); p_=pt(WT,oN[0],2.42,-.16); R.add(np.array([[pt(WT,oN[0]+.30*np.sin(a),y,-.02-.30*np.cos(a)) for a in np.linspace(-pi/2,pi/2,13)][::1] for y in (4.75,2.25)]),V(TRIM,base=.34)); P=R.L.pop()['P']; put(R,P,V(TRIM,base=.34),E3(WT)[1]); saint(p_,-pi/2,1.45,STAT)
exec(open((os.path.dirname(os.path.abspath(sys.argv[0])) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),'outside.py')) else JUD)+'/outside.py').read())
exec(open((os.path.dirname(os.path.abspath(sys.argv[0])) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),'nave.py')) else JUD)+'/nave.py').read())
exec(open((os.path.dirname(os.path.abspath(sys.argv[0])) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),'yard.py')) else JUD)+'/yard.py').read())
for q in R.L: q['P']=q['P']-np.array([0,.02,0])
exec(open(BUNG+'/tail.py').read())
